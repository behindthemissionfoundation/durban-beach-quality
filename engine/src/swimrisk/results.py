"""Gather every copy of every lab result from the raw files, then merge copies into one result each (lesson L17).

A result is identified by lab, beach, indicator and sampling date. The same result is usually shown by many saved
pages and sheets. ``public_by`` is the earliest date we can prove it was public (the publication date of a sheet, the
capture date of a page, or the article date for other labs). The engine may only use a result from that date on
(docs/STANDARDS.md 1.3), so the earliest copy wins. Copies that disagree are kept and flagged, never silently dropped.
"""

from __future__ import annotations

import datetime as dt
import re
from collections.abc import Callable, Iterable
from itertools import groupby
from pathlib import Path

from pydantic import BaseModel, ConfigDict

from swimrisk.archive import Archive, Entry
from swimrisk.beaches import Register
from swimrisk.corrections import Corrections, corrections
from swimrisk.domain import Indicator, Measurement
from swimrisk.sources import city_pdf, city_site, city_site_old, pdf_text, secondary

SECONDARY_FILE = "secondary/readings.csv"
_NAME_DAY = re.compile(r"_(\d{8})(?:\d{6})?\.html$")


class Copy(BaseModel):
    """One lab result as shown in one place."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    lab: str
    beach_id: str
    indicator: Indicator
    sample_date: dt.date
    measurement: Measurement
    printed: str
    public_by: dt.date
    where: str  # archive path, or the article's address for other labs
    status: str | None = None  # OPEN/CLOSED, where the sheet says
    date_note: str | None = None

    @property
    def key(self) -> tuple[str, str, str, dt.date]:
        """What makes two copies the same result."""
        return (self.lab, self.beach_id, self.indicator.value, self.sample_date)


class Left(BaseModel):
    """A row the readers left out, with the reason."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    where: str
    what: str
    reason: str


class Result(BaseModel):
    """One lab result after merging its copies."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    lab: str
    beach_id: str
    indicator: Indicator
    sample_date: dt.date
    measurement: Measurement
    printed: str
    public_by: dt.date
    first_seen: str
    n_copies: int
    conflict: bool
    all_printed: tuple[str, ...]


def page_day(entry: Entry) -> dt.date:
    """When a saved results page was public: its capture time, else the date in its name."""
    if entry.retrieved_at is not None:
        return entry.retrieved_at.astimezone(dt.UTC).date()
    m = _NAME_DAY.search(entry.path)
    if m is None:
        raise ValueError(f"no date for {entry.path}")
    return dt.datetime.strptime(m.group(1), "%Y%m%d").replace(tzinfo=dt.UTC).date()


def gather(
    archive: Archive,
    register: Register,
    *,
    read_pdf: Callable[[Path], str] = pdf_text.extract_text,
    only: Callable[[Entry], bool] = lambda _: True,
    fixes: Corrections | None = None,
) -> tuple[list[Copy], list[Left]]:
    """Every copy of every result in the archive's city pages (current and 2009), city sheets and other-lab readings."""
    fixes = corrections() if fixes is None else fixes
    copies: list[Copy] = []
    left: list[Left] = []
    for entry in archive.entries:
        if not only(entry):
            continue
        path = archive.root / entry.path
        if entry.source == "city_site" and entry.path.startswith("site/"):
            day = page_day(entry)
            found, skipped = city_site.parse(path.read_bytes(), register)
            copies += [
                Copy(lab="city", public_by=day, where=entry.path, **r.model_dump(include=_COMMON)) for r in found
            ]
            left += [Left(where=entry.path, what=s.beach_name, reason=s.reason) for s in skipped]
        elif entry.source == "city_site_old" and entry.path.startswith("site_old/"):
            day = page_day(entry)
            found_old, skipped_old = city_site_old.parse(path.read_bytes(), register)
            copies += [
                Copy(lab="city", public_by=day, where=entry.path, **r.model_dump(include=_COMMON)) for r in found_old
            ]
            left += [Left(where=entry.path, what=s.beach_name, reason=s.reason) for s in skipped_old]
        elif entry.source == "city_pdf" and entry.path.startswith("pdf/"):
            day = city_pdf.published_on(entry.path)
            rows, bad = city_pdf.parse_text(read_pdf(path), day, register, fixes.for_sheet(entry.path))
            copies += [
                Copy(
                    lab="city",
                    public_by=day,
                    where=entry.path,
                    status=r.status,
                    date_note=r.date_note,
                    **r.model_dump(include=_COMMON),
                )
                for r in rows
            ]
            left += [Left(where=entry.path, what=s.row, reason=s.reason) for s in bad]
        elif entry.path == SECONDARY_FILE:
            found2, skipped2 = secondary.parse(path.read_bytes(), register)
            copies += [
                Copy(lab=r.lab, public_by=r.published, where=r.source_url, **r.model_dump(include=_COMMON))
                for r in found2
            ]
            left += [Left(where=f"{entry.path}:{s.line}", what=s.beach_name, reason=s.reason) for s in skipped2]
    return copies, left


_COMMON = {"beach_id", "indicator", "sample_date", "measurement", "printed"}


def merge(copies: Iterable[Copy]) -> list[Result]:
    """One result per lab, beach, indicator and sampling date. The earliest public copy wins (ties: by place)."""
    ordered = sorted(copies, key=lambda c: (c.key, c.public_by, c.where))
    results = []
    for key, group in groupby(ordered, key=lambda c: c.key):
        same = list(group)
        first = same[0]
        results.append(
            Result(
                lab=key[0],
                beach_id=key[1],
                indicator=first.indicator,
                sample_date=key[3],
                measurement=first.measurement,
                printed=first.printed,
                public_by=first.public_by,
                first_seen=first.where,
                n_copies=len(same),
                conflict=len({c.measurement for c in same}) > 1,
                all_printed=tuple(dict.fromkeys(c.printed for c in same)),
            )
        )
    return results
