"""Read lab results from the city's weekly results sheets (PDF).

Lessons applied (docs/LESSONS.md): rows read as ``date [NAME] value OPEN|CLOSED`` (L9); long names wrap above and below
their row (L10); sheet names and curly apostrophes differ from the page (L11); dates mix day-first and month-first and
are settled with the publication date (L8); sheets give E. coli only.
"""

from __future__ import annotations

import contextlib
import datetime as dt
import re
from collections import Counter
from collections.abc import Mapping
from typing import Literal

from pydantic import BaseModel, ConfigDict

from swimrisk.beaches import Register, UnknownBeachError, normalise
from swimrisk.domain import Indicator, Measurement

# Sheets before mid-2024 print names and status in mixed case ("Bronze Beach 97 Open"; lesson L37).
ROW = re.compile(
    r"(\d{1,2}/\d{1,2}/\d{4})\s+(?:([A-Za-z][A-Za-z\u2019' ]*?)\s+)?([<>]?\s?\d[\d ]*)\s+(OPEN|CLOSED|Open|Closed)\b"
)
_BARE_ROW = re.compile(r"(\d{1,2}/\d{1,2}/\d{4}) ([<>]?\s?\d[\d ]* (?:OPEN|CLOSED|Open|Closed)\b.*)")
_MONTHS = "JANUARY|FEBRUARY|MARCH|APRIL|MAY|JUNE|JULY|AUGUST|SEPTEMBER|OCTOBER|NOVEMBER|DECEMBER"
_SHEET_DATE = re.compile(rf"^\s*(\d{{1,2}}) ({_MONTHS}) (\d{{4}})\s*$", re.MULTILINE)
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


def printed_date(text: str) -> dt.date | None:
    """The date a sheet prints for itself ("06 FEBRUARY 2025"), if exactly one is given (lesson L37)."""
    found = {
        dt.datetime.strptime(f"{d} {m} {y}", "%d %B %Y").date()  # noqa: DTZ007 - a date, no time
        for d, m, y in _SHEET_DATE.findall(text)
    }
    return found.pop() if len(found) == 1 else None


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


def _options(printed: str, published: dt.date) -> dict[str, dt.date]:
    """Every valid reading of a printed date that is not after publication: {"day-first": date, ...}."""
    a, b, year = (int(x) for x in printed.split("/"))
    found: dict[str, dt.date] = {}
    for day, month, how in ((a, b, "day-first"), (b, a, "month-first")):
        with contextlib.suppress(ValueError):
            d = dt.date(year, month, day)
            if d <= published:
                found[how] = d
    return found


def parse_text(
    text: str,
    published: dt.date,
    register: Register,
    corrections: Mapping[str, dt.date] | None = None,
) -> tuple[list[SheetResult], list[Skipped]]:
    """Every result row in a sheet's text.

    ``corrections`` maps a row, exactly as printed (``"03/02/2024 POINT 393 OPEN"``), to its corrected sampling date;
    each comes from config/corrections.toml with a written reason (docs/STANDARDS.md 2.5).
    A date that is old whichever way it is read follows the order the rest of the sheet uses (lesson L38).
    """
    fixes = corrections or {}
    rows = []
    skipped: list[Skipped] = []
    for raw_date, name, printed, status in ROW.findall(join_wrapped_names(text, register)):
        row = f"{raw_date} {name} {printed} {status}"
        try:
            beach_id = register.resolve(normalise(name))
        except UnknownBeachError:
            skipped.append(Skipped(row=row, reason="beach not in register"))
            continue
        rows.append((row, raw_date, beach_id, printed, status, *resolve_date(raw_date, published)))
    usual = Counter(how for *_, day, how in rows if day is not None and not how.startswith("old"))
    order = usual.most_common(1)[0][0] if usual else None
    results: list[SheetResult] = []
    for row, raw_date, beach_id, printed, status, first_day, first_how in rows:
        day, how = first_day, first_how
        if row in fixes:
            day, how = fixes[row], "corrected (config/corrections.toml)"
        elif how.startswith("old") and order is not None:
            alternative = _options(raw_date, published).get(order)
            if alternative is not None and alternative != day:
                day, how = alternative, f"old: {order}, as the rest of the sheet"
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
                status="OPEN" if status.upper() == "OPEN" else "CLOSED",
                date_note=f"{raw_date} read {how}",
            )
        )
    return results, skipped
