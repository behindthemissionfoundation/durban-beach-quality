"""Merging copies (lesson L17): agrees with the prototype except where the new rules are deliberately stricter."""

import csv
import datetime as dt
from pathlib import Path

import pytest

from swimrisk.archive import Archive, Entry
from swimrisk.beaches import register
from swimrisk.domain import Indicator, Measurement
from swimrisk.results import Copy, gather, merge, page_day

GOLDEN = Path(__file__).parent / "golden" / "samples_legacy.csv"
D = dt.date


def _key(lab, beach, indicator, day):
    return (lab, register().resolve(beach), indicator, day)


@pytest.fixture(scope="module")
def prototype_files():
    copies, left = gather(Archive(), register(), only=lambda e: e.note == "collected by the prototype")
    return merge(copies), left


def test_matches_the_prototype_except_where_stricter(prototype_files):
    results, _ = prototype_files
    names = {"ecoli": "ecoli", "enterococcus": "enterococci"}
    expected = {}
    with GOLDEN.open() as f:
        for r in csv.DictReader(f):
            k = _key(r["lab"], r["beach"], names[r["indicator"]], r["sample_date"])
            expected[k] = (
                Measurement.parse(r["value_raw"]),
                r["published"],
                int(r["n_sources"]),
                r["conflict"] == "True",
            )
    got = {
        (r.lab, r.beach_id, r.indicator.value, r.sample_date.isoformat()): (
            r.measurement,
            r.public_by.isoformat(),
            r.n_copies,
            r.conflict,
        )
        for r in results
    }
    # 1. Talbot rows published "before" sampling are left out (L33).
    assert set(expected) - set(got) == {
        _key("talbot", b, "ecoli", "2026-06-26")
        for b in ("Umdloti Main", "Umhlanga Rocks Bronze", "Umhlanga Rocks Main")
    }
    # 2. City enterococci results reprinted in a news article are now kept.
    assert set(got) - set(expected) == {_key("city", "Umlaas", "enterococci", "2025-11-11")}
    differ = {k for k in set(got) & set(expected) if got[k] != expected[k]}
    # 3. "10" and "<10" for the same result are now a disagreement (L20), not the same number.
    newly_conflicting = {k for k in differ if got[k][3] and not expected[k][3]}
    assert newly_conflicting == {
        _key("city", "Karridene", "ecoli", "2026-12-08"),
        _key("city", "Umgababa", "ecoli", "2026-09-30"),
        _key("city", "Westbrook", "ecoli", "2026-11-30"),
    }
    # 2 again: the news copies add to the count of copies, nothing else.
    for k in differ - newly_conflicting:
        assert got[k][:2] == expected[k][:2] and got[k][2] == expected[k][2] + 1
    assert len(differ) == 5
    assert len(results) == 3012


def test_reads_everything_in_the_archive():
    copies, _ = gather(Archive(), register())
    results = merge(copies)
    city_ecoli = [r for r in results if r.lab == "city" and r.indicator is Indicator.ECOLI]
    assert min(r.sample_date for r in city_ecoli) <= D(2019, 4, 30)  # the 2019 pages from the archive search
    assert all(r.public_by >= r.sample_date for r in results)


JAN_10 = D(2024, 1, 10)


def _copy(where, day, printed="20", public_by=JAN_10):
    return Copy(
        lab="city",
        beach_id="north",
        indicator=Indicator.ECOLI,
        sample_date=day,
        measurement=Measurement.parse(printed),
        printed=printed,
        public_by=public_by,
        where=where,
    )


def test_merge_keeps_the_earliest_public_copy_and_flags_disagreement():
    day = D(2024, 1, 8)
    (r,) = merge(
        [
            _copy("b", day, "30", public_by=D(2024, 1, 12)),
            _copy("a", day, "20", public_by=D(2024, 1, 10)),
            _copy("c", day, "20", public_by=D(2024, 1, 10)),
        ]
    )
    assert (r.printed, r.public_by, r.first_seen, r.n_copies, r.conflict) == ("20", D(2024, 1, 10), "a", 3, True)
    assert r.all_printed == ("20", "30")
    assert len(merge([_copy("a", day), _copy("a", D(2024, 1, 9))])) == 2


def test_page_day():
    def entry(path, when=None):
        return Entry(path=path, sha256="0" * 64, bytes=1, source="city_site", retrieved_at=when)

    assert page_day(entry("site/live_20261217.html")) == D(2026, 12, 17)
    assert page_day(entry("site/x.html", dt.datetime(2020, 1, 1, 23, tzinfo=dt.UTC))) == D(2020, 1, 1)
    with pytest.raises(ValueError, match="no date"):
        page_day(entry("site/x.html"))
