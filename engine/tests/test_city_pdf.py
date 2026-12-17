"""The new sheet reader must agree exactly with the prototype on every saved sheet (golden file), and fail safely."""

import csv
import datetime as dt
from pathlib import Path

import pytest

from swimrisk.archive import Archive
from swimrisk.beaches import register
from swimrisk.settings import RAW_DIR
from swimrisk.sources import city_pdf, pdf_text

GOLDEN = Path(__file__).parent / "golden" / "city_pdf_legacy.csv"
D = dt.date


def test_matches_the_prototype_on_every_saved_sheet():
    expected: dict[str, set[tuple[str, ...]]] = {}
    with GOLDEN.open() as f:
        for r in csv.DictReader(f):
            row = (register().resolve(r["beach_name"]), r["sample_date"], r["printed"], r["status"], r["date_note"])
            expected.setdefault(r["file"], set()).add(row)
    sheets = _files("pdf", prototype=True)
    assert len(sheets) == 22
    for sheet in sheets:
        results, skipped = city_pdf.parse_text(
            pdf_text.extract_text(sheet), city_pdf.published_on(sheet.name), register()
        )
        got = {(x.beach_id, x.sample_date.isoformat(), x.printed, x.status, x.date_note) for x in results}
        assert got == expected.get(sheet.name, set()), sheet.name
        assert skipped == [], sheet.name


def _files(folder, *, prototype):
    """Raw files in a folder, split by whether the prototype collected them (the golden file covers only those)."""
    listed = [e for e in Archive().entries if e.path.startswith(f"{folder}/")]
    return sorted(RAW_DIR / e.path for e in listed if (e.note == "collected by the prototype") == prototype)


def test_reads_every_sheet_found_later():
    later = _files("pdf", prototype=False)
    assert later
    for sheet in later:
        results, skipped = city_pdf.parse_text(
            pdf_text.extract_text(sheet), city_pdf.published_on(sheet.name), register()
        )
        assert results, sheet.name
        # One known unreadable date: "0/04/2024 Winklespruit" on the 9 May 2024 sheet (no day printed).
        assert all(s.reason == "no valid date" for s in skipped), sheet.name


@pytest.mark.parametrize(
    ("printed", "published", "expected"),
    [
        ("03/12/2025", D(2025, 12, 10), (D(2025, 12, 3), "day-first")),  # 12 March would also fit, but is further away
        ("12/03/2025", D(2025, 12, 10), (D(2025, 12, 3), "month-first")),
        ("25/11/2025", D(2025, 12, 1), (D(2025, 11, 25), "day-first")),  # 25th month impossible
        ("15/12/2025", D(2025, 12, 10), (None, "no valid date")),  # after publication
        ("01/09/2025", D(2025, 12, 10), (D(2025, 9, 1), "old: day-first")),
        ("31/02/2025", D(2025, 12, 10), (None, "no valid date")),
    ],
)
def test_dates_are_settled_by_publication(printed, published, expected):  # lesson L8
    assert city_pdf.resolve_date(printed, published) == expected


def test_wrapped_names_and_curly_apostrophes():  # lessons L10, L11
    text = "UMHLANGA\n26/11/2025 209 OPEN\nMAIN\n26/11/2025 ANSTEY\u2019S BEACH < 10 OPEN\n26/11/2025 NOWHERE 5 CLOSED"
    results, skipped = city_pdf.parse_text(text, D(2025, 12, 1), register())
    assert [(r.beach_id, r.printed) for r in results] == [("umhlanga-rocks-main", "209"), ("ansteys", "<10")]
    assert [s.reason for s in skipped] == ["beach not in register"]


def test_rows_dated_after_publication_are_skipped():
    _, skipped = city_pdf.parse_text("20/12/2025 NORTH BEACH 5 OPEN", D(2025, 12, 10), register())
    assert [s.reason for s in skipped] == ["no valid date"]


def test_publication_date_from_archive_name():
    assert city_pdf.published_on("pdf/www.durban.gov.za_2026-12-10-beachresults.pdf") == D(2026, 12, 10)
    assert city_pdf.published_on("visitdurban.travel_18-2025-12-05-beaches.pdf") == D(2025, 12, 5)
    with pytest.raises(ValueError):
        city_pdf.published_on("pdf/random.pdf")


def test_non_pdfs_oversized_and_broken_files_are_refused(tmp_path, monkeypatch):
    fake = tmp_path / "fake.pdf"
    fake.write_bytes(b"<html>not a pdf</html>")
    with pytest.raises(pdf_text.PdfError, match="not a PDF"):
        pdf_text.extract_text(fake)
    broken = tmp_path / "broken.pdf"
    broken.write_bytes(b"%PDF-1.7\n garbage")
    with pytest.raises(pdf_text.PdfError, match="reader failed"):
        pdf_text.extract_text(broken)
    monkeypatch.setattr(pdf_text, "MAX_BYTES", 5)
    with pytest.raises(pdf_text.PdfError, match="refusing"):
        pdf_text.extract_text(broken)


def test_slow_reading_is_stopped():
    sheet = next((RAW_DIR / "pdf").glob("*.pdf"))
    with pytest.raises(pdf_text.PdfError, match="longer than"):
        pdf_text.extract_text(sheet, timeout=0.001)
