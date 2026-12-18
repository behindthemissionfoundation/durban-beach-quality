"""Rain inputs (swimrisk.weather) and Engine v2: no hour after the forecast time, no hindsight at forecast time."""

import datetime as dt
from zoneinfo import ZoneInfo

import pytest

from swimrisk import model, model_v2
from swimrisk.evaluation import bench
from swimrisk.weather import MissingWeatherError, Rain

UTC = dt.UTC
CELL = "-29.900_31.000"


def _hours(start: dt.datetime, end: dt.datetime, mm: float) -> dict[dt.datetime, float]:
    out = {}
    t = start
    while t <= end:
        out[t] = mm
        t += dt.timedelta(hours=1)
    return out


def _rain(forecast, reanalysis=None):
    return Rain({"beach": CELL}, {CELL: forecast}, {CELL: reanalysis or {}}, ZoneInfo("Africa/Johannesburg"))


def test_issue_time_is_six_in_the_morning_local():
    assert _rain({}).issue_time(dt.date(2024, 3, 5)) == dt.datetime(2024, 3, 5, 4, tzinfo=UTC)


def test_rain_counts_only_hours_up_to_the_forecast_time():
    record = _hours(dt.datetime(2024, 3, 1, tzinfo=UTC), dt.datetime(2024, 3, 9, tzinfo=UTC), 0.0)
    record[dt.datetime(2024, 3, 5, 4, tzinfo=UTC)] = 2.0  # the hour ending at 06:00 local: known in time
    record[dt.datetime(2024, 3, 4, 5, tzinfo=UTC)] = 3.0  # 23 hours before: inside the last 24 hours
    record[dt.datetime(2024, 3, 4, 4, tzinfo=UTC)] = 7.0  # 24 hours before: the next window
    rain = _rain(record)
    assert rain.rain("beach", dt.date(2024, 3, 5), 0, 24, hindsight_ok=False) == 5.0
    assert rain.rain("beach", dt.date(2024, 3, 5), 24, 72, hindsight_ok=False) == 7.0


def test_future_rain_changes_nothing():
    record = _hours(dt.datetime(2024, 3, 1, tzinfo=UTC), dt.datetime(2024, 3, 9, tzinfo=UTC), 1.0)
    before = _rain(dict(record)).rain("beach", dt.date(2024, 3, 5), 0, 24, hindsight_ok=False)
    for t in record:
        if t > dt.datetime(2024, 3, 5, 4, tzinfo=UTC):
            record[t] = 500.0
    assert _rain(record).rain("beach", dt.date(2024, 3, 5), 0, 24, hindsight_ok=False) == before


def test_hindsight_only_when_allowed():
    old = _hours(dt.datetime(2015, 1, 1, tzinfo=UTC), dt.datetime(2015, 1, 9, tzinfo=UTC), 1.0)
    rain = _rain({}, old)
    assert rain.rain("beach", dt.date(2015, 1, 5), 0, 24, hindsight_ok=True) == 24.0
    with pytest.raises(MissingWeatherError):
        rain.rain("beach", dt.date(2015, 1, 5), 0, 24, hindsight_ok=False)


def test_v2_keeps_v1_inputs_first():
    record = _hours(dt.datetime(2024, 1, 1, tzinfo=UTC), dt.datetime(2024, 3, 9, tzinfo=UTC), 0.5)
    k = bench.Knowledge(
        [bench.BeachDay(beach_id="beach", day=dt.date(2024, 2, 1), unsafe=True, public_by=dt.date(2024, 2, 4))]
    )
    x = model_v2.Featurizer(_rain(record), hindsight_ok=False)("beach", dt.date(2024, 3, 5), dt.date(2024, 3, 5), k)
    assert len(x) == len(model_v2.FEATURES)
    assert x[: len(model.FEATURES)] == model.features("beach", dt.date(2024, 3, 5), dt.date(2024, 3, 5), k)
