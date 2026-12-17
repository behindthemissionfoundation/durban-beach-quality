"""The thesis reader: exact tables only, nothing guessed.

The full-file numbers below were cross-checked on 2026-12-17 against a second PDF reader (pdftotext -layout): all 9,361
ratings matched.
"""

from collections import Counter

from swimrisk.archive import Archive
from swimrisk.beaches import register
from swimrisk.domain import Indicator
from swimrisk.sources import thesis
from swimrisk.sources.thesis import Rating

YEARS = "2003 2004 2005"
MONTHS = ("JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC")


def table(name="Westbrook", indicator="E.coli", rows=None, number=3):
    rows = rows or {m: "E E E" for m in MONTHS}
    body = "\n".join(f"{m} {rows[m]}" for m in MONTHS)
    return (
        f"Table A-{number}: {name} \u2013 {indicator} Microbiological Water Quality Rating\n"
        f"{YEARS}\n{body}\nAnnual E E E\nSome text after the table.\n"
    )


def test_reads_every_cell_and_leaves_gaps_empty():
    rows = {m: "E E E" for m in MONTHS} | {"FEB": "P - G", "JUL": "E F S"}
    found, skipped = thesis.parse_text(table(rows=rows), register())
    assert skipped == []
    assert len(found) == 12 * 3 - 1
    got = {(r.year, r.month): r.rating for r in found}
    assert got[2003, 2] is Rating.POOR
    assert (2004, 2) not in got
    assert got[2005, 2] is Rating.GOOD
    assert got[2004, 7] is got[2005, 7] is Rating.SUFFICIENT  # "F" (fair) and "S" are the same category
    assert {r.beach_id for r in found} == {"westbrook"}
    assert {r.indicator for r in found} == {Indicator.ECOLI}


def test_odd_apostrophes_and_enterococcus():
    found, _ = thesis.parse_text(table(name="Vetch\u201fs", indicator="Enterococcus"), register())
    assert {(r.beach_id, r.indicator) for r in found} == {("vetches", Indicator.ENTEROCOCCI)}


def test_a_table_with_a_bad_row_is_left_out_whole():
    rows = {m: "E E E" for m in MONTHS} | {"JUL": "E E"}
    found, skipped = thesis.parse_text(table(rows=rows), register())
    assert found == []
    assert skipped[0].reason.startswith("JUL row does not have one rating per year")


def test_other_shapes_are_left_out_with_a_reason():
    no_years = table().replace(f"{YEARS}\n", "Generally good.\n")
    gap = table().replace(f"{YEARS}\n", "2003 2005 2006\n")
    swapped = table().replace("JAN E E E\nFEB", "FEB E E E\nJAN")
    no_annual = table().replace("Annual E E E", "Average E E E")
    reasons = [thesis.parse_text(t, register())[1][0].reason for t in (no_years, gap, swapped, no_annual)]
    assert reasons[0] == "no row of years after the title"
    assert reasons[1].startswith("years are not consecutive")
    assert reasons[2].startswith("expected the JAN row")
    assert reasons[3] == "no Annual row after DEC"


def test_unknown_beach_and_contents_entries():
    contents = "Table A-3: Westbrook \u2013 E.coli Microbiological Water Quality Rating\n.......... 91\n"
    found, skipped = thesis.parse_text(contents + table(name="Nowhere"), register())
    assert found == []
    assert [s.reason for s in skipped] == ["beach not in register"]


def test_repeated_tables_count_once_and_disagreements_are_reported():
    once, _ = thesis.parse_text(table(), register())
    twice, skipped = thesis.parse_text(table() + table(number=9), register())
    assert twice == once
    assert skipped == []
    other = table(rows={m: "P P P" for m in MONTHS}, number=9)
    found, skipped = thesis.parse_text(table() + other, register())
    assert found == once
    assert [s.reason for s in skipped] == ["disagrees with an earlier table"]


def test_the_archived_thesis():
    found, skipped = thesis.gather(Archive(), register())
    ratings = {(r.beach_id, r.indicator, r.year, r.month): r.rating for _, r in found}
    assert len(found) == len(ratings) == 9361
    assert len({b for b, *_ in ratings}) == 41
    assert {r.year for _, r in found} == set(range(2003, 2014))
    # Spot checks against the printed tables (Appendix A).
    assert ratings["westbrook", Indicator.ECOLI, 2009, 2] is Rating.POOR
    assert ratings["westbrook", Indicator.ENTEROCOCCI, 2004, 1] is Rating.POOR
    assert ("thekwini", Indicator.ECOLI, 2008, 1) not in ratings  # printed "-"
    assert ratings["vetches", Indicator.ECOLI, 2011, 7] is Rating.SUFFICIENT  # printed "F"
    assert Counter(r.rating for _, r in found)[Rating.POOR] == 1757
    # Warner Baggies was its own sampling site then; today the city repeats Warner's result under that name (L3).
    assert sorted(s.title.split(":")[1].split("\u2013")[0].strip() for _, s in skipped) == ["Warner Baggies"] * 2


def test_gather_reads_only_thesis_files(tmp_path):
    (tmp_path / "thesis").mkdir()
    (tmp_path / "thesis" / "t.pdf").write_bytes(b"%PDF-1.4 stand-in")
    (tmp_path / "other.pdf").write_bytes(b"%PDF-1.4 other")
    archive = Archive(tmp_path)
    archive.register("thesis/t.pdf", thesis.SOURCE)
    archive.register("other.pdf", "city_docs")
    read = {tmp_path / "thesis" / "t.pdf": table()}
    found, skipped = thesis.gather(archive, register(), read_pdf=lambda p: read[p])
    assert {path for path, _ in found} == {"thesis/t.pdf"}
    assert skipped == []
