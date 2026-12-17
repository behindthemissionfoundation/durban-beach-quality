"""The daily collector: save the city's beach page and any new results sheet, exactly as received.

The city shows only its latest results and replaces its sheet each week, so anything not saved on the day is lost
(docs/research/fresh-avenues-2026-12-17.md). Run once or twice a day on the server (docs/DEPLOYMENT.md).

Rules (docs/STANDARDS.md 4): public pages only, no forms or logins; a plain, honest user agent with no personal
details; size limits; no redirects to other sites; files are never overwritten. A page or sheet that is not shaped as
expected is not stored, and the run reports a problem so that someone looks.
"""

from __future__ import annotations

import datetime as dt
import re
from collections.abc import Callable
from urllib.parse import urljoin, urlsplit

import httpx
import structlog
from pydantic import BaseModel, ConfigDict

from swimrisk.archive import Archive
from swimrisk.sources import city_site

log = structlog.get_logger()

USER_AGENT = "swimrisk/0.1 (beach water-quality research; collects public results once a day)"
SITE_URL = "https://beachwater.durban.gov.za/"
SHEETS_URL = "https://www.durban.gov.za/pages/government/documents?d=Beaches_Pools"
MAX_PAGE_BYTES = 5_000_000
MAX_PDF_BYTES = 20_000_000
NOTE = "collected by swimrisk collect"
_HREF = re.compile(r"""href\s*=\s*["']([^"']+\.pdf)["']""", re.IGNORECASE)
_SHEET = re.compile(
    r"^https://(?:www\.)?durban\.gov\.za/uploads/\d+/\d+/(?P<y>\d{4})/(?P<m>\d{2})/(?P<d>\d{2})/"
    r"(?P<name>[a-z0-9][a-z0-9._-]*\.pdf)$",
    re.IGNORECASE,
)
_ABOUT_BEACHES = re.compile(r"beach|pool|water-?quality|e-?coli", re.IGNORECASE)


class CollectError(Exception):
    """Something was fetched but not as expected; nothing was stored for it."""


class Outcome(BaseModel):
    """What one run did."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    stored: tuple[str, ...] = ()
    unchanged: tuple[str, ...] = ()
    problems: tuple[str, ...] = ()


def _get(client: httpx.Client, url: str, limit: int) -> bytes:
    """Download a public URL, refusing redirects, errors and oversized replies."""
    with client.stream("GET", url) as response:
        if response.status_code != httpx.codes.OK:
            raise CollectError(f"{url}: HTTP {response.status_code}")
        body = bytearray()
        for chunk in response.iter_bytes():
            body += chunk
            if len(body) > limit:
                raise CollectError(f"{url}: more than {limit} bytes")
    return bytes(body)


def _latest(archive: Archive, prefix: str) -> str | None:
    paths = [e.path for e in archive.entries if e.path.startswith(prefix)]
    return max(paths) if paths else None


def collect_site(client: httpx.Client, archive: Archive, now: dt.datetime) -> tuple[str | None, bool]:
    """Save the results page if it changed since the last saved copy. Returns (path, stored)."""
    page = _get(client, SITE_URL, MAX_PAGE_BYTES)
    if city_site.MARKER.encode() not in page:
        raise CollectError(f"{SITE_URL}: no {city_site.MARKER.strip()!r} in the page; has the site changed?")
    last = _latest(archive, "site/live_")
    if last is not None and (archive.root / last).read_bytes() == page:
        return last, False
    rel = f"site/live_{now.astimezone(dt.UTC):%Y%m%d%H%M%S}.html"
    archive.store(page, rel, "city_site", url=SITE_URL, retrieved_at=now, note=NOTE)
    return rel, True


def sheet_links(listing: bytes) -> list[tuple[str, str]]:
    """(url, archive path) for each results sheet linked from the city's documents page, oldest first."""
    found: dict[str, str] = {}
    for href in _HREF.findall(listing.decode("utf-8", errors="replace")):
        url = urljoin(SHEETS_URL, href.strip())
        m = _SHEET.match(url)
        if m is None or not _ABOUT_BEACHES.search(m["name"]):
            continue
        host = urlsplit(url).hostname or ""
        found[url] = f"pdf/{host}_{m['y']}-{m['m']}-{m['d']}-{m['name'].lower()}"
    return sorted(found.items(), key=lambda item: item[1])


def collect_sheets(client: httpx.Client, archive: Archive, now: dt.datetime) -> tuple[list[str], list[str]]:
    """Save every linked sheet not already held. Returns (stored paths, problems)."""
    listing = _get(client, SHEETS_URL, MAX_PAGE_BYTES)
    links = sheet_links(listing)
    if not links:
        raise CollectError(f"{SHEETS_URL}: no results sheets linked; has the page changed?")
    held = {e.url for e in archive.entries if e.url}
    stored: list[str] = []
    problems: list[str] = []
    for url, rel in links:
        if url in held or archive.get(rel) is not None:
            continue
        try:
            pdf = _get(client, url, MAX_PDF_BYTES)
            if not pdf[:1024].lstrip().startswith(b"%PDF"):
                raise CollectError(f"{url}: not a PDF")
            archive.store(pdf, rel, "city_pdf", url=url, retrieved_at=now, note=NOTE)
            stored.append(rel)
        except (CollectError, httpx.HTTPError) as exc:
            problems.append(str(exc))
    return stored, problems


def run(
    archive: Archive,
    client: httpx.Client,
    *,
    now: Callable[[], dt.datetime] = lambda: dt.datetime.now(dt.UTC),
) -> Outcome:
    """Collect the page and the sheets. Saves the manifest after each part, so a failure keeps what was stored."""
    stored: list[str] = []
    unchanged: list[str] = []
    problems: list[str] = []
    try:
        rel, new = collect_site(client, archive, now())
        if rel is not None:
            (stored if new else unchanged).append(rel)
    except (CollectError, httpx.HTTPError) as exc:
        problems.append(f"results page: {exc}")
    archive.save()
    try:
        new_sheets, sheet_problems = collect_sheets(client, archive, now())
        stored += new_sheets
        problems += sheet_problems
    except (CollectError, httpx.HTTPError) as exc:
        problems.append(f"sheets: {exc}")
    archive.save()
    outcome = Outcome(stored=tuple(stored), unchanged=tuple(unchanged), problems=tuple(problems))
    log.info("collect.done", stored=len(stored), unchanged=len(unchanged), problems=len(problems))
    return outcome
