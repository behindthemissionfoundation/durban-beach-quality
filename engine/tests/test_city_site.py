"""The new page reader must agree exactly with the prototype on every saved page (golden file), and fail safely."""

import csv
import json
from pathlib import Path

import pytest

from swimrisk.archive import Archive
from swimrisk.beaches import register
from swimrisk.settings import RAW_DIR
from swimrisk.sources import city_site

GOLDEN = Path(__file__).parent / "golden" / "city_site_legacy.csv"


def test_matches_the_prototype_on_every_saved_page():
    expected: dict[str, set[tuple[str, str, str, str]]] = {}
    with GOLDEN.open() as f:
        for r in csv.DictReader(f):
            beach = register().resolve(r["beach_name"])
            ind = {"ecoli": "ecoli", "enterococcus": "enterococci"}[r["indicator"]]
            expected.setdefault(r["file"], set()).add((beach, ind, r["sample_date"], r["printed"]))
    pages = _files("site", prototype=True)
    assert len(pages) == len(expected) == 27
    for page in pages:
        results, skipped = city_site.parse(page.read_bytes(), register())
        got = {(x.beach_id, x.indicator.value, x.sample_date.isoformat(), x.printed) for x in results}
        assert got == expected[page.name], page.name
        assert skipped == [], page.name


def _files(folder, *, prototype):
    """Raw files in a folder, split by whether the prototype collected them (the golden file covers only those)."""
    listed = [e for e in Archive().entries if e.path.startswith(f"{folder}/")]
    return sorted(RAW_DIR / e.path for e in listed if (e.note == "collected by the prototype") == prototype)


def test_reads_every_page_found_later():
    later = _files("site", prototype=False)
    assert later  # the 2019-2020 pages from the archive search
    for page in later:
        results, skipped = city_site.parse(page.read_bytes(), register())
        assert results, page.name
        assert skipped == [], page.name


def _page(beaches) -> bytes:
    return f"<script>var currentBeaches = {json.dumps(beaches)};</script>".encode()


def _beach(name, tests):
    return {"BeachName": name, "Latitude": "-29.9", "Longitude": "31.0", "BeachQuality": tests}


def test_reads_limits_and_ignores_empty_and_duplicate_rows():
    page = _page(
        [
            _beach(
                "North",
                [
                    {"TestType": "E.coli", "TestDate": "2026/12/01", "TestQuantity": "<10"},
                    {"TestType": "Enterococcus", "TestDate": "2026/12/01", "TestQuantity": ""},
                    {"TestType": "pH", "TestDate": "2026/12/01", "TestQuantity": "7"},
                ],
            ),
            _beach("Warner-Baggies", [{"TestType": "E.coli", "TestDate": "2026/12/01", "TestQuantity": "50"}]),
        ]
    )
    results, skipped = city_site.parse(page, register())
    assert [(r.beach_id, str(r.measurement)) for r in results] == [("north", "<10")]
    assert skipped == []


def test_unknown_beaches_and_bad_rows_are_skipped_with_reasons():
    page = _page(
        [
            _beach("Atlantis", [{"TestType": "E.coli", "TestDate": "2026/12/01", "TestQuantity": "5"}]),
            _beach(
                "North",
                [
                    {"TestType": "E.coli", "TestDate": "01-12-2026", "TestQuantity": "5"},
                    {"TestType": "E.coli", "TestDate": "2026/12/01", "TestQuantity": "lots"},
                ],
            ),
        ]
    )
    results, skipped = city_site.parse(page, register())
    assert results == []
    assert [s.reason.split(":")[0] for s in skipped] == [
        "beach not in register",
        "unreadable E.coli row",
        "unreadable E.coli row",
    ]


@pytest.mark.parametrize(
    "content",
    [
        b"<html>no data</html>",
        b"currentBeaches = {not json",
        b'currentBeaches = {"a": 1}',
        b'currentBeaches = [{"no": "name"}]',
    ],
)
def test_pages_of_the_wrong_shape_are_refused(content):
    with pytest.raises(city_site.PageFormatError):
        city_site.parse(content, register())


def test_oversized_pages_are_refused(monkeypatch):
    monkeypatch.setattr(city_site, "MAX_BYTES", 10)
    with pytest.raises(city_site.PageFormatError):
        city_site.parse(_page([]), register())
