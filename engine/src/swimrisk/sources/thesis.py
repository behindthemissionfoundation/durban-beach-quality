"""Monthly water-quality ratings per beach, 2003-2013, from Johnson (2015), a UKZN MSc thesis (Appendix A).

The thesis rated each beach for each month from the city lab's fortnightly samples, using the South African coastal
guidelines (DEA 2012): Excellent, Good, Sufficient or Poor, from a percentile of that month's counts. With about two
samples a month, a "Poor" month means roughly that at least one sample that month was high (E. coli above about 500,
enterococci above about 185 per 100 mL). These are not individual results: they are monthly labels, kept apart from lab
results and used for long-run beach risk and to check that patterns hold over time.

Each table looks like this (text as the PDF reader gives it)::

    Table A-3: Westbrook - E.coli Microbiological Water Quality Rating
    2003 2004 2005 ...
    JAN E E E ...
    ...
    DEC E E E ...
    Annual E E E ...

A "-" means no rating that month; "F" (fair) is the same category as "S" (sufficient). A table that does not have
exactly this shape is left out whole, with the reason.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field

from swimrisk.archive import Archive
from swimrisk.beaches import Register, UnknownBeachError
from swimrisk.domain import Indicator
from swimrisk.sources import pdf_text

SOURCE = "thesis_johnson2015"
_TITLE = re.compile(
    r"^Table [A-Z0-9]+-\d+: (?P<name>.+?) [\u2013-] (?P<indicator>E\.coli|Enterococcus) "
    r"Microbiological Water Quality Rating\s*$"
)
_YEARS = re.compile(r"^(?:(?:19|20)\d\d ?)+$")
_MONTHS = ("JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC")
_CELL = re.compile(r"^[EGSFP-]$")
_FAIR = {"F": "S"}
_CONTENTS = re.compile(r"^[\s.]*\d+\s*$|\.{5,}")
_INDICATORS = {"E.coli": Indicator.ECOLI, "Enterococcus": Indicator.ENTEROCOCCI}


class Rating(StrEnum):
    """The guideline categories (DEA 2012)."""

    EXCELLENT = "E"
    GOOD = "G"
    SUFFICIENT = "S"  # the thesis also writes "F" (fair) for this category
    POOR = "P"


class MonthlyRating(BaseModel):
    """One beach, one indicator, one month."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    beach_id: str
    indicator: Indicator
    year: int = Field(ge=1990, le=2030)
    month: int = Field(ge=1, le=12)
    rating: Rating


class SkippedTable(BaseModel):
    """A table left out, with the reason."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    title: str
    reason: str


def _table(lines: list[str], start: int) -> tuple[list[int], list[list[str]]] | str:
    """The years and the 12 month rows after the title at ``start``, or the reason they could not be read."""
    if start + 13 >= len(lines) or not _YEARS.match(lines[start + 1].strip()):
        return "no row of years after the title"
    years = [int(y) for y in lines[start + 1].split()]
    if years != list(range(years[0], years[0] + len(years))):
        return f"years are not consecutive: {years}"
    rows: list[list[str]] = []
    for offset, month in enumerate(_MONTHS, start=2):
        cells = lines[start + offset].split()
        if not cells or cells[0] != month:
            return f"expected the {month} row, found {lines[start + offset]!r}"
        if len(cells) != len(years) + 1 or not all(_CELL.match(c) for c in cells[1:]):
            return f"{month} row does not have one rating per year: {lines[start + offset]!r}"
        rows.append(cells[1:])
    if not lines[start + 14].startswith("Annual"):
        return "no Annual row after DEC"
    return years, rows


def parse_text(text: str, register: Register) -> tuple[list[MonthlyRating], list[SkippedTable]]:
    """Every monthly rating in the thesis text, plus the tables left out and why."""
    lines = text.splitlines()
    found: list[MonthlyRating] = []
    skipped: list[SkippedTable] = []
    seen: dict[tuple[str, Indicator], tuple[list[int], list[list[str]]]] = {}
    for i, line in enumerate(lines):
        title = _TITLE.match(line.strip())
        if title is None:
            continue
        if i + 1 < len(lines) and _CONTENTS.search(lines[i + 1]):
            continue  # an entry in the list of tables, not a table
        indicator = _INDICATORS[title["indicator"]]
        try:
            beach_id = register.resolve(title["name"])
        except UnknownBeachError:
            skipped.append(SkippedTable(title=line.strip(), reason="beach not in register"))
            continue
        table = _table(lines, i)
        if isinstance(table, str):
            skipped.append(SkippedTable(title=line.strip(), reason=table))
            continue
        if (beach_id, indicator) in seen:
            if seen[beach_id, indicator] != table:
                skipped.append(SkippedTable(title=line.strip(), reason="disagrees with an earlier table"))
            continue  # the thesis repeats some tables (chapter 3 and Appendix A); an identical repeat adds nothing
        seen[beach_id, indicator] = table
        years, rows = table
        found += [
            MonthlyRating(
                beach_id=beach_id, indicator=indicator, year=year, month=month, rating=Rating(_FAIR.get(cell, cell))
            )
            for month, row in enumerate(rows, start=1)
            for year, cell in zip(years, row, strict=True)
            if cell != "-"
        ]
    return found, skipped


def gather(
    archive: Archive, register: Register, *, read_pdf: Callable[[Path], str] = pdf_text.extract_text
) -> tuple[list[tuple[str, MonthlyRating]], list[tuple[str, SkippedTable]]]:
    """Every monthly rating in the archive's thesis files, each with the file it came from."""
    found: list[tuple[str, MonthlyRating]] = []
    skipped: list[tuple[str, SkippedTable]] = []
    for entry in archive.entries:
        if entry.source != SOURCE:
            continue
        ratings, bad = parse_text(read_pdf(archive.root / entry.path), register)
        found += [(entry.path, r) for r in ratings]
        skipped += [(entry.path, s) for s in bad]
    return found, skipped
