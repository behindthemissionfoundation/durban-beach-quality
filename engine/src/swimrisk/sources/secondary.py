"""Read results from other labs (mainly Talbot) that were copied by hand from news articles and images.

The file is ``data/raw/secondary/readings.csv``; every row names the page it came from. Rules (lessons L14-L16):
- keep the lab apart from the city's (``lab``);
- trust only rows printed on a page or image: search-engine snippets, noticeboards and beaches outside eThekwini are
  left out, as are labs whose results we cannot check (for now: DUT IWWT and an unverified North Coast publisher);
- every row left out is kept with its reason, for the data-quality report.
"""

from __future__ import annotations

import csv
import datetime as dt
import io

from pydantic import BaseModel, ConfigDict

from swimrisk.beaches import Register, UnknownBeachError
from swimrisk.domain import Indicator, Measurement

MAX_BYTES = 20_000_000
COLUMNS = (
    "sample_date",
    "date_raw",
    "published_date",
    "beach",
    "indicator",
    "value_raw",
    "sampler",
    "source_type",
    "source_url",
    "note",
)
LABS = {"Talbot": "talbot", "eThekwini Municipality": "city"}
INDICATORS = {"E. coli": Indicator.ECOLI, "Enterococcus": Indicator.ENTEROCOCCI}
_LEFT_OUT_NOTES = {"outside": "beach outside eThekwini", "noticeboard": "noticeboard photo (L15)"}


class SecondaryFormatError(ValueError):
    """The file is not shaped like the readings file."""


class SecondaryResult(BaseModel):
    """One result from another lab, with where it was printed."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    beach_id: str
    indicator: Indicator
    sample_date: dt.date
    measurement: Measurement
    printed: str
    lab: str
    published: dt.date
    source_url: str


class Skipped(BaseModel):
    """A row left out, with the reason."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    line: int
    beach_name: str
    reason: str


def _reason_to_skip(row: dict[str, str], register: Register) -> str | None:  # noqa: PLR0911 - one rule each
    if row["sampler"] not in LABS:
        return f"lab not checked: {row['sampler']}"
    if row["source_type"] != "page":
        return "search snippet, not the page itself (L15)"
    note = row["note"].casefold()
    for word, reason in _LEFT_OUT_NOTES.items():
        if word in note:
            return reason
    if not row["sample_date"]:
        return "no sample date"
    if row["indicator"] not in INDICATORS:
        return f"unknown indicator: {row['indicator']}"
    try:
        register.resolve(row["beach"])
    except UnknownBeachError:
        return "beach not in register"
    return None


def parse(content: bytes, register: Register) -> tuple[list[SecondaryResult], list[Skipped]]:
    """Every trusted result in the readings file, and every row left out."""
    if len(content) > MAX_BYTES:
        raise SecondaryFormatError("file too large")
    reader = csv.DictReader(io.StringIO(content.decode("utf-8")))
    if tuple(reader.fieldnames or ()) != COLUMNS:
        raise SecondaryFormatError(f"unexpected columns: {reader.fieldnames}")
    results: list[SecondaryResult] = []
    skipped: list[Skipped] = []
    for line, row in enumerate(reader, start=2):
        if None in row or any(v is None for v in row.values()):
            raise SecondaryFormatError(f"line {line}: wrong number of fields")
        reason = _reason_to_skip(row, register)
        if reason is None:
            try:
                sample = dt.date.fromisoformat(row["sample_date"])
                published = dt.date.fromisoformat(row["published_date"])
                measurement = Measurement.parse(row["value_raw"])
            except ValueError as exc:
                reason = f"unreadable: {exc}"
            else:
                if sample > published:
                    reason = "sampled after it was published"
        if reason is not None:
            skipped.append(Skipped(line=line, beach_name=row["beach"], reason=reason))
            continue
        results.append(
            SecondaryResult(
                beach_id=register.resolve(row["beach"]),
                indicator=INDICATORS[row["indicator"]],
                sample_date=sample,
                measurement=measurement,
                printed=row["value_raw"],
                lab=LABS[row["sampler"]],
                published=published,
                source_url=row["source_url"],
            )
        )
    return results, skipped
