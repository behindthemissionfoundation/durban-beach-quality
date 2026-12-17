"""Read lab results from a saved copy of the city's results page (https://beachwater.durban.gov.za/).

The page embeds its data as ``currentBeaches = [...]`` (lesson L1). This module only reads text: it never runs the
page's scripts, and it refuses pages that are too large or shaped differently from what is expected
(docs/STANDARDS.md 4.2).
"""

from __future__ import annotations

import datetime as dt
import json

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from swimrisk.beaches import Register, UnknownBeachError
from swimrisk.domain import Indicator, Measurement

MARKER = "currentBeaches = "
MAX_BYTES = 20_000_000
INDICATORS = {"E.coli": Indicator.ECOLI, "Enterococcus": Indicator.ENTEROCOCCI}


class PageFormatError(ValueError):
    """The page is not shaped like a results page."""


class _Test(BaseModel):
    model_config = ConfigDict(extra="ignore")
    TestType: str
    TestDate: str
    TestQuantity: str | int | None = None


class _Beach(BaseModel):
    model_config = ConfigDict(extra="ignore")
    BeachName: str
    Latitude: float | str | None = None
    Longitude: float | str | None = None
    BeachQuality: list[_Test] = Field(default_factory=list)


class SiteResult(BaseModel):
    """One lab result as shown on the page."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    beach_id: str
    indicator: Indicator
    sample_date: dt.date
    measurement: Measurement
    printed: str


class Skipped(BaseModel):
    """A row that could not be read, with the reason (kept for the data-quality report)."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    beach_name: str
    reason: str


def embedded_beaches(html: str) -> list[_Beach]:
    """The page's beach list, checked against the expected shape."""
    start = html.find(MARKER)
    if start < 0:
        raise PageFormatError("no currentBeaches data in page")
    try:
        data, _ = json.JSONDecoder().raw_decode(html, start + len(MARKER))
    except json.JSONDecodeError as exc:
        raise PageFormatError(f"currentBeaches is not valid JSON: {exc}") from exc
    if not isinstance(data, list):
        raise PageFormatError("currentBeaches is not a list")
    try:
        return [_Beach.model_validate(b) for b in data]
    except ValidationError as exc:
        raise PageFormatError(f"unexpected beach entry: {exc}") from exc


def parse(content: bytes, register: Register) -> tuple[list[SiteResult], list[Skipped]]:
    """All E. coli and enterococci results on a saved page, and the rows that were skipped with reasons."""
    if len(content) > MAX_BYTES:
        raise PageFormatError(f"page is {len(content)} bytes; refusing more than {MAX_BYTES}")
    results: list[SiteResult] = []
    skipped: list[Skipped] = []
    for b in embedded_beaches(content.decode("utf-8", errors="replace")):
        name = b.BeachName.strip()
        if register.is_duplicate(name):
            continue  # lesson L3: a copy of another beach's result
        try:
            beach_id = register.resolve(name)
        except UnknownBeachError:
            skipped.append(Skipped(beach_name=name, reason="beach not in register"))
            continue
        for t in b.BeachQuality:
            indicator = INDICATORS.get(t.TestType)
            printed = "" if t.TestQuantity is None else str(t.TestQuantity).strip()
            if indicator is None or not printed:  # lesson L2: empty means no result
                continue
            try:
                day = dt.datetime.strptime(t.TestDate.strip(), "%Y/%m/%d").date()  # noqa: DTZ007 (a date, no time)
                m = Measurement.parse(printed)
            except ValueError as exc:
                skipped.append(Skipped(beach_name=name, reason=f"unreadable {t.TestType} row: {exc}"))
                continue
            results.append(
                SiteResult(beach_id=beach_id, indicator=indicator, sample_date=day, measurement=m, printed=printed)
            )
    return results, skipped
