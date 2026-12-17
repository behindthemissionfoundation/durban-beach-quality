import datetime as dt

import pytest

from swimrisk.beaches import register
from swimrisk.corrections import corrections, load_corrections
from swimrisk.settings import RAW_DIR
from swimrisk.sources import city_pdf, pdf_text


def test_every_correction_matches_a_real_printed_row_and_is_applied():
    for c in corrections().sheet_date:
        path = RAW_DIR / c.sheet
        text = city_pdf.join_wrapped_names(pdf_text.extract_text(path), register())
        rows = {" ".join(m) for m in city_pdf.ROW.findall(text)}
        assert c.row in rows, c.sheet
        results, _ = city_pdf.parse_text(
            pdf_text.extract_text(path), city_pdf.published_on(path.name), register(), {c.row: c.sample_date}
        )
        fixed = [r for r in results if r.date_note.endswith("corrected (config/corrections.toml)")]
        assert [r.sample_date for r in fixed] == [c.sample_date]


def test_rejects_a_row_corrected_twice_and_short_reasons(tmp_path):
    entry = 'sheet = "pdf/a.pdf"\nrow = "01/01/2024 X 1 OPEN"\nsample_date = 2024-01-01\nreason = "{r}"\n'
    p = tmp_path / "c.toml"
    p.write_text(
        "[[sheet_date]]\n"
        + entry.format(r="a long enough reason here") * 1
        + "[[sheet_date]]\n"
        + entry.format(r="a long enough reason here")
    )
    with pytest.raises(ValueError, match="twice"):
        load_corrections(p)
    p.write_text("[[sheet_date]]\n" + entry.format(r="short"))
    with pytest.raises(ValueError):
        load_corrections(p)
    p.write_text("")
    assert load_corrections(p).for_sheet("pdf/a.pdf") == {}


def test_mixed_case_sheets_and_printed_date():
    text = "16 FEBRUARY 2024\n06/02/2024 Bronze Beach 97 Open\n08/02/2024 Toti Main 990 Closed\n"
    assert city_pdf.printed_date(text) == dt.date(2024, 2, 16)
    assert city_pdf.printed_date("no date here") is None
    assert city_pdf.printed_date("16 FEBRUARY 2024\n17 FEBRUARY 2024") is None
    results, skipped = city_pdf.parse_text(text, dt.date(2024, 2, 16), register())
    assert skipped == []
    assert [(r.beach_id, r.status) for r in results] == [
        (register().resolve("Bronze Beach"), "OPEN"),
        (register().resolve("Toti Main"), "CLOSED"),
    ]


def test_an_old_date_follows_the_sheets_usual_order():
    # 03/02/2025 on a May sheet: both readings are old; the sheet writes day-first, so 3 February, not 2 March.
    text = "20/05/2025 WEDGE 10 OPEN\n21/05/2025 NORTH BEACH 20 OPEN\n03/02/2025 POINT 393 OPEN\n"
    results, _ = city_pdf.parse_text(text, dt.date(2025, 5, 22), register())
    point = next(r for r in results if r.beach_id == register().resolve("Point"))
    assert point.sample_date == dt.date(2025, 2, 3)
    assert point.date_note == "03/02/2025 read old: day-first, as the rest of the sheet"
