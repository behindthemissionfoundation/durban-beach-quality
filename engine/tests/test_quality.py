import datetime as dt

from typer.testing import CliRunner

from swimrisk import cli, quality
from swimrisk.archive import Archive
from swimrisk.beaches import register
from swimrisk.domain import Indicator, Measurement
from swimrisk.results import Copy, Left, Result

TODAY = dt.date(2026, 12, 17)


def _result(beach, day, printed, *, conflict=False, indicator=Indicator.ECOLI):
    return Result(
        lab="city",
        beach_id=beach,
        indicator=indicator,
        sample_date=day,
        measurement=Measurement.parse(printed),
        printed=printed,
        public_by=day,
        first_seen="x",
        n_copies=1,
        conflict=conflict,
        all_printed=(printed, "<10") if conflict else (printed,),
    )


def test_report_sections(tmp_path):
    north = register().resolve("North Beach")
    results = [
        _result(north, dt.date(2026, 12, 10), "600"),
        _result(north, dt.date(2025, 1, 1), "10", conflict=True),
        _result(north, dt.date(2026, 12, 10), "900", indicator=Indicator.ENTEROCOCCI),
    ]
    left = [
        Left(where="a", what="b", reason="lab not checked: DUT"),
        Left(where="a", what="c", reason="no sample date"),
    ]
    cache = Archive(tmp_path, refetchable=True)
    now = dt.datetime(2026, 12, 17, tzinfo=dt.UTC)
    cache.store(b"{}", "open_meteo/river/-29.825_30.975/2008.json", "open_meteo", url="u", retrieved_at=now)
    cache.store(
        b"{}", "open_meteo/river/-29.825_30.975/2026-to-2026-12-16.json", "open_meteo", url="u", retrieved_at=now
    )
    md = quality.report(results, [], left, register(), cache=cache, unsafe=500, today=TODAY)
    assert "| city | ecoli | 2 | 2025-01-01 | 2026-12-10 | 1 (50%) |" in md
    assert "| city | enterococci | 1 | 2026-12-10 | 2026-12-10 | - |" in md
    assert "| North | 1 | 1 | 2026-12-10 |" in md
    assert "never ⚠" in md
    assert "10 / <10" in md
    assert "| lab not checked | 1 |" in md
    assert "| river | 2 | 2008 to 2026 | 2026-12-16 |" in md
    assert "None." in md
    assert "Not included" in quality.report(results, [], left, register(), cache=None, unsafe=500, today=TODAY)
    assert "None downloaded" in quality.report(
        [], [], [], register(), cache=Archive(tmp_path / "e"), unsafe=500, today=TODAY
    )


def test_cli_writes_the_report(tmp_path):
    out = tmp_path / "q.md"
    r = CliRunner().invoke(cli.app, ["report", "quality", "--out", str(out)])
    assert r.exit_code == 0, r.output
    assert out.read_text().startswith("# Data-quality report")


def test_dates_to_review_lists_old_and_corrected_rows():
    def copy(note):
        return Copy(
            lab="city",
            beach_id="point",
            indicator=Indicator.ECOLI,
            sample_date=dt.date(2025, 2, 3),
            measurement=Measurement.parse("393"),
            printed="393",
            public_by=dt.date(2025, 2, 6),
            where="pdf/x.pdf",
            date_note=note,
        )

    md = quality.report(
        [],
        [copy("03/02/2024 read corrected (config/corrections.toml)"), copy("x read day-first")],
        [],
        register(),
        cache=None,
        unsafe=500,
        today=TODAY,
    )
    assert "corrected (config/corrections.toml) | pdf/x.pdf |" in md
    assert "x read day-first" not in md
