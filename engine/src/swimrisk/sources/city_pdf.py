"""Read lab results from the city's weekly results sheets (PDF).

Lessons applied (docs/LESSONS.md): rows read as ``date [NAME] value OPEN|CLOSED`` (L9); long names wrap above and below
their row (L10); sheet names and curly apostrophes differ from the page (L11); dates mix day-first and month-first and
are settled with the publication date (L8); sheets give E. coli only.
"""

from __future__ import annotations

import datetime as dt
import re
from typing import Literal

from pydantic import BaseModel, ConfigDict

from swimrisk.beaches import Register, UnknownBeachError, normalise
from swimrisk.domain import Indicator, Measurement

ROW = re.compile(r"(\d{1,2}/\d{1,2}/\d{4})\s+(?:([A-Z][A-Z\u2019' ]*?)\s+)?([<>]?\s?\d[\d ]*)\s+(OPEN|CLOSED)")
_BARE_ROW = re.compile(r"(\d{1,2}/\d{1,2}/\d{4}) ([<>]?\s?\d[\d ]* (?:OPEN|CLOSED).*)")
_PUBLISHED = re.compile(r"(?<!\d)(\d{4}-\d{2}-\d{2})-")
MAX_AGE_DAYS = 45  # lesson L8: a reading this long before publication is suspect


class SheetResult(BaseModel):
    """One row of a results sheet."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    beach_id: str
    indicator: Indicator = Indicator.ECOLI
    sample_date: dt.date
    measurement: Measurement
    printed: str
    status: Literal["OPEN", "CLOSED"]
    date_note: str


class Skipped(BaseModel):
    """A row that could not be read, with the reason."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    row: str
    reason: str


def published_on(archive_path: str) -> dt.date:
    """Publication date: the first YYYY-MM-DD in an archived sheet's name (``<host>_YYYY-MM-DD-<name>.pdf``; L13)."""
    m = _PUBLISHED.search(archive_path)
    if m is None:
        raise ValueError(f"no publication date in {archive_path!r}")
    return dt.date.fromisoformat(m.group(1))


def resolve_date(printed: str, published: dt.date) -> tuple[dt.date | None, str]:
    """Settle a day-first/month-first date with the publication date (lesson L8). Returns (date, how it was decided).

    A sample cannot be taken after publication; if both readings fit, the one nearer publication wins; a result more
    than MAX_AGE_DAYS before publication is kept but marked "old".
    """
    a, b, year = (int(x) for x in printed.split("/"))
    options: dict[dt.date, str] = {}
    for day, month, how in ((a, b, "day-first"), (b, a, "month-first")):
        try:
            options.setdefault(dt.date(year, month, day), how)
        except ValueError:
            continue
    fitting = {d: h for d, h in options.items() if d <= published}
    if not fitting:
        return None, "no valid date"
    best = max(fitting)
    note = fitting[best]
    return best, (f"old: {note}" if (published - best).days > MAX_AGE_DAYS else note)


def join_wrapped_names(text: str, register: Register) -> str:
    """Rejoin names printed above and below their row: 'UMHLANGA' / '26/11/2025 209 OPEN' / 'MAIN' (lesson L10)."""
    lines = text.splitlines()
    for i in range(1, len(lines) - 1):
        name = f"{lines[i - 1].strip()} {lines[i + 1].strip()}"
        m = _BARE_ROW.match(lines[i])
        if m and _known(name, register):
            lines[i] = f"{m[1]} {name} {m[2]}"
    return "\n".join(lines)


def _known(name: str, register: Register) -> bool:
    try:
        register.resolve(name)
    except UnknownBeachError:
        return False
    return True


def parse_text(text: str, published: dt.date, register: Register) -> tuple[list[SheetResult], list[Skipped]]:
    """Every result row in a sheet's text."""
    results: list[SheetResult] = []
    skipped: list[Skipped] = []
    for raw_date, name, printed, status in ROW.findall(join_wrapped_names(text, register)):
        row = f"{raw_date} {name} {printed} {status}"
        try:
            beach_id = register.resolve(normalise(name))
        except UnknownBeachError:
            skipped.append(Skipped(row=row, reason="beach not in register"))
            continue
        day, how = resolve_date(raw_date, published)
        if day is None:
            skipped.append(Skipped(row=row, reason=how))
            continue
        value = printed.replace(" ", "")
        results.append(
            SheetResult(
                beach_id=beach_id,
                sample_date=day,
                measurement=Measurement.parse(value),
                printed=value,
                status="OPEN" if status == "OPEN" else "CLOSED",
                date_note=f"{raw_date} read {how}",
            )
        )
    return results, skipped
