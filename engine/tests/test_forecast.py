"""Today's forecast file: grades, risk words, staleness and the city status."""

import datetime as dt
import json

import pytest
from typer.testing import CliRunner

from swimrisk import cli, forecast
from swimrisk.beaches import register
from swimrisk.domain import Indicator, Measurement
from swimrisk.evaluation import bench
from swimrisk.results import Copy, merge
from swimrisk.settings import load_settings

D = dt.date
S = load_settings()


def _copy(beach, day, printed, status=None):
    return Copy(
        lab="city",
        beach_id=beach,
        indicator=Indicator.ECOLI,
        sample_date=day,
        measurement=Measurement.parse(printed),
        printed=printed,
        public_by=day + dt.timedelta(days=2),
        where="x",
        status=status,
    )


def _copies():
    out = []
    for week in range(80):
        day = D(2025, 6, 2) + dt.timedelta(weeks=week)
        out.append(_copy("north", day, "900" if week % 3 == 0 else "20", "OPEN"))
        out.append(_copy("south", day, "10"))
    out.append(_copy("umlaas", D(2026, 1, 5), "5000"))  # one old result only
    return out


@pytest.mark.parametrize(
    ("counts", "expected"),
    [
        ([10] * 12, forecast.Grade.EXCELLENT),
        ([10] * 9, forecast.Grade.NOT_ENOUGH),
        ([150, 250] * 6, forecast.Grade.GOOD),
        ([100, 400] * 6, forecast.Grade.SUFFICIENT),
        ([10, 2000] * 6, forecast.Grade.POOR),
    ],
)
def test_grade(counts, expected):
    assert forecast.grade(counts, S) is expected


def test_risk_words():
    assert forecast.risk(None, 0.2) is forecast.Risk.UNKNOWN
    assert forecast.risk(0.1, 0.2) is forecast.Risk.LOWER
    assert forecast.risk(0.3, 0.2) is forecast.Risk.CAUTION
    assert forecast.risk(0.5, 0.2) is forecast.Risk.HIGH


def test_make():
    copies = _copies()
    results = merge(copies)
    days, _ = bench.targets(results, 500)
    now = dt.datetime(2026, 12, 20, 6, tzinfo=dt.UTC)
    made = forecast.make(results, copies, days, register(), S, now)
    by = {b.id: b for b in made.beaches}
    assert made.issue_date == D(2026, 12, 20) and len(by) == len(register().beach)
    north, south = by["north"], by["south"]
    assert len(north.days) == S.forecast.horizon_days + 1
    assert north.days[0].chance > south.days[0].chance
    assert north.city_status == "OPEN" and south.city_status is None
    assert south.grade is forecast.Grade.EXCELLENT
    assert north.recent_tests[0].date == north.last_test.date
    assert by["umlaas"].days[0].risk is forecast.Risk.UNKNOWN  # last test far too old
    assert by["westbrook"].last_test is None


def test_forecast_command(tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "gather", lambda *_: (_copies(), None))
    out = tmp_path / "f.json"
    r = CliRunner().invoke(cli.app, ["forecast", "--out", str(out)])
    assert r.exit_code == 0, r.output
    assert json.loads(out.read_text())["schema_version"] == forecast.SCHEMA
