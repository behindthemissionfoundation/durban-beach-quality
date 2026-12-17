"""The other-labs reader must agree exactly with the prototype (golden file), and fail safely."""

import collections
import csv
from pathlib import Path

import pytest

from swimrisk.beaches import register
from swimrisk.domain import Indicator, Measurement
from swimrisk.settings import RAW_DIR
from swimrisk.sources import secondary

GOLDEN = Path(__file__).parent / "golden" / "secondary_legacy.csv"
HEADER = ",".join(secondary.COLUMNS)


def test_matches_the_prototype():
    expected = collections.Counter()
    with GOLDEN.open() as f:
        for r in csv.DictReader(f):
            m = Measurement.parse(r["printed"])
            expected[
                (register().resolve(r["beach_name"]), r["sample_date"], m, r["lab"], r["published"], r["source"])
            ] += 1
    results, skipped = secondary.parse((RAW_DIR / "secondary" / "readings.csv").read_bytes(), register())
    got = collections.Counter(
        (x.beach_id, x.sample_date.isoformat(), x.measurement, x.lab, x.published.isoformat(), x.source_url)
        for x in results
        if x.indicator is Indicator.ECOLI
    )
    # Differences from the prototype, on purpose: 3 Talbot rows dated 2026-06-26 are recorded as published a day
    # earlier (a copying slip, L33); the new reader leaves them out instead of trusting them.
    only_prototype = expected - got
    assert got - expected == collections.Counter()
    assert sum(only_prototype.values()) == 3
    assert {k[1] for k in only_prototype} == {"2026-06-26"}
    assert sum(expected.values()) == 883
    reasons = collections.Counter(s.reason.split(":")[0] for s in skipped)
    assert reasons["lab not checked"] == 123
    assert reasons["sampled after it was published"] == 3
    assert len(results) + len(skipped) == 1161


def _file(*rows):
    return "\n".join([HEADER, *rows]).encode()


GOOD = '2023-01-05,5 Jan,2023-01-09,North Beach,E. coli,"1,200",Talbot,page,https://x.org/a,'


def test_reads_a_good_row():
    (r,), skipped = secondary.parse(_file(GOOD), register())
    assert skipped == []
    assert r.beach_id == register().resolve("North Beach")
    assert r.measurement.value == 1200 and r.lab == "talbot"


@pytest.mark.parametrize(
    ("row", "reason"),
    [
        (GOOD.replace("Talbot", "DUT IWWT"), "lab not checked: DUT IWWT"),
        (GOOD.replace(",page,", ",snippet,"), "search snippet, not the page itself (L15)"),
        (GOOD + "OUTSIDE eThekwini", "beach outside eThekwini"),
        (GOOD + "seen on noticeboard", "noticeboard photo (L15)"),
        (GOOD.replace("2023-01-05", "", 1), "no sample date"),
        (GOOD.replace("E. coli", "Coliforms"), "unknown indicator: Coliforms"),
        (GOOD.replace("North Beach", "Nowhere Beach"), "beach not in register"),
        (GOOD.replace('"1,200"', "lots"), "unreadable"),
        (GOOD.replace("2023-01-09", "2023-01-01"), "sampled after it was published"),
    ],
)
def test_leaves_out_rows_with_a_reason(row, reason):
    results, (s,) = secondary.parse(_file(row), register())
    assert results == []
    assert s.reason.startswith(reason) and s.line == 2


@pytest.mark.parametrize(
    ("content", "match"),
    [
        (b"a,b\n1,2", "columns"),
        (_file("1,2,3"), "fields"),
        (_file(GOOD + ",extra"), "fields"),
        (b"x" * (secondary.MAX_BYTES + 1), "large"),
    ],
)
def test_refuses_badly_shaped_files(content, match):
    with pytest.raises(secondary.SecondaryFormatError, match=match):
        secondary.parse(content, register())
