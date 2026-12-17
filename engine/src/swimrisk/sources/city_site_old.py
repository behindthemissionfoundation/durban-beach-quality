"""Read lab results from saved copies of the city's old beach page (www.durban.gov.za/beachwater/, 2009).

The 2009 page has one table row per beach: the name in bold, then "Test Date: YYYY-MM-DD" and "E. coli = N", then
another "Test Date:" and "Enterococcus = N". Older and newer versions of the page either print no test dates (late
2008, 2010) or load their results with scripts that were not saved (2011-2016); they hold no results we can date, so
they give nothing here. Like the other readers, this one never runs scripts, refuses oversized pages and never
guesses a name or a date.
"""

from __future__ import annotations

import datetime as dt
import html
import re

from swimrisk.beaches import Register, UnknownBeachError
from swimrisk.domain import Indicator, Measurement
from swimrisk.sources.city_site import SiteResult, Skipped

MAX_BYTES = 5_000_000
_BEACH = '<span style="font-weight: bold;">'
_TEST = re.compile(
    r"Test Date:</b>\s*(?P<date>[^<]*?)\s*<br>.*?(?P<label>E\. ?coli|Enterococcus)\s*=\s*(?P<count>[^<]*?)\s*<br>",
    re.DOTALL,
)
_INDICATORS = {"E. coli": Indicator.ECOLI, "E.coli": Indicator.ECOLI, "Enterococcus": Indicator.ENTEROCOCCI}


def parse(page: bytes, register: Register) -> tuple[list[SiteResult], list[Skipped]]:
    """Every dated result on the page, plus what was left out and why. Pages without dated results give nothing."""
    if len(page) > MAX_BYTES:
        raise ValueError(f"page is {len(page)} bytes; refusing more than {MAX_BYTES}")
    text = page.decode("utf-8", errors="replace")
    found: list[SiteResult] = []
    skipped: list[Skipped] = []
    for chunk in text.split(_BEACH)[1:]:
        row = chunk.split("</tr>", 1)[0]
        tests = list(_TEST.finditer(row))
        if not tests:
            continue  # a heading or a row without dated results
        name = html.unescape(row.split("<br", 1)[0]).strip()
        try:
            beach_id = register.resolve(name)
        except UnknownBeachError:
            skipped.append(Skipped(beach_name=name, reason="unknown beach"))
            continue
        for test in tests:
            printed = test["count"].strip()
            try:
                day = dt.date.fromisoformat(test["date"])
                measurement = Measurement.parse(printed)
            except ValueError:
                skipped.append(Skipped(beach_name=name, reason=f"unreadable: {test['date']!r} {printed!r}"))
                continue
            found.append(
                SiteResult(
                    beach_id=beach_id,
                    indicator=_INDICATORS[test["label"]],
                    sample_date=day,
                    measurement=measurement,
                    printed=printed,
                )
            )
    return found, skipped
