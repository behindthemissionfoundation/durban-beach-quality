"""The 2009 city page reader: dated results only, nothing guessed."""

import datetime as dt
from collections import Counter

import pytest

from swimrisk.archive import Archive
from swimrisk.beaches import register
from swimrisk.domain import Indicator, Measurement
from swimrisk.settings import RAW_DIR
from swimrisk.sources import city_site_old

ROW = """<tr><td><span style="font-weight: bold;">{name}<br>
<img src='x.jpeg' alt='{name}'/><br /><td><div>Lifeguards<br /></div></td><td>
<div style="text-align: left;"><b>Test Date:</b>     {d1}<br></div><br>
            E. coli =      {e}<br><br><br>
<div style="text-align: left;"><b>Test Date:</b>     {d2}<br></div><br>
            Enterococcus =      {n}<br></td></tr>"""


def page(*rows):
    return ('<html><span style="font-weight: bold;">City Beaches<br></span>' + "".join(rows) + "</html>").encode()


def test_reads_both_indicators_with_their_own_dates():
    found, skipped = city_site_old.parse(
        page(ROW.format(name="Battery Beach", d1="2009-02-02", e="0", d2="2009-02-03", n="260")), register()
    )
    assert skipped == []
    assert [(r.beach_id, r.indicator, r.sample_date, r.measurement, r.printed) for r in found] == [
        ("battery", Indicator.ECOLI, dt.date(2009, 2, 2), Measurement(value=0), "0"),
        ("battery", Indicator.ENTEROCOCCI, dt.date(2009, 2, 3), Measurement(value=260), "260"),
    ]


def test_html_names_unknown_beaches_and_bad_values():
    found, skipped = city_site_old.parse(
        page(
            ROW.format(name="Umhlanga Rocks Granny&#39;s Pool beach", d1="2009-02-02", e="20", d2="2009-02-02", n="0"),
            ROW.format(name="Beach at Central WWTW", d1="2009-02-02", e="0", d2="2009-02-02", n="0"),
            ROW.format(name="Battery Beach", d1="2009-02-31", e="10", d2="2009-02-02", n="TBA"),
        ),
        register(),
    )
    assert {r.beach_id for r in found} == {"umhlanga-rocks-grannys-pool"}
    assert [s.reason for s in skipped] == [
        "unknown beach",
        "unreadable: '2009-02-31' '10'",
        "unreadable: '2009-02-02' 'TBA'",
    ]


def test_pages_without_dates_give_nothing_and_huge_pages_are_refused():
    assert city_site_old.parse(b'<html><span style="font-weight: bold;">x<br>E.coli = 40<br></html>', register()) == (
        [],
        [],
    )
    with pytest.raises(ValueError, match="refusing"):
        city_site_old.parse(b"x" * (city_site_old.MAX_BYTES + 1), register())


def test_the_archived_pages():
    entries = [e for e in Archive().entries if e.path.startswith("site_old/")]
    per_file = {}
    for e in entries:
        found, skipped = city_site_old.parse((RAW_DIR / e.path).read_bytes(), register())
        if found or skipped:
            per_file[e.path] = (Counter(r.indicator for r in found), sorted({s.beach_name for s in skipped}))
    # Only the three 2009 captures print test dates; 42 beaches each, both indicators.
    assert len(per_file) == 3
    for counts, skipped in per_file.values():
        assert counts == {Indicator.ECOLI: 42, Indicator.ENTEROCOCCI: 42}
        # Central WWTW is not a bathing beach in the register; Warner Baggies was a separate site then (L40).
        assert skipped == ["Beach at Central WWTW", "Warner baggies Beach"]
