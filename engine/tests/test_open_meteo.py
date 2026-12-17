import datetime as dt
import json

import httpx
import pytest

from swimrisk.archive import Archive, ArchiveError
from swimrisk.beaches import register
from swimrisk.inputs import inputs, load_inputs
from swimrisk.sources import open_meteo as om

NOW = dt.datetime(2026, 12, 17, 8, tzinfo=dt.UTC)
DS = inputs().datasets


def _reply(ds, start, days, *, value=1.0):
    step = ds.step
    if step == "hourly":
        times = [
            (dt.datetime.combine(start, dt.time()) + dt.timedelta(hours=h)).isoformat(timespec="minutes")
            for h in range(24 * days)
        ]
    else:
        times = [(start + dt.timedelta(days=d)).isoformat() for d in range(days)]
    block = {"time": times, **{v: [value] * len(times) for v in ds.variables}}
    return json.dumps({"latitude": -29.9, "longitude": 31.0, step: block, f"{step}_units": {"precipitation": "mm"}})


def test_config_loads_and_every_dataset_is_https():
    cfg = inputs()
    assert {"weather_forecast", "weather_reanalysis", "marine", "marine_reanalysis", "river"} <= set(cfg.datasets)
    assert len(cfg.rivers) == 8
    assert cfg.datasets["weather_forecast"].hindsight is False


def test_config_rejects_plain_http(tmp_path):
    p = tmp_path / "i.toml"
    p.write_text(
        'rivers = []\n[datasets.x]\nurl = "http://a.org"\nstep = "daily"\nvariables = ["a"]\n'
        "first_date = 2020-01-01\nhindsight = true\n"
    )
    with pytest.raises(ValueError, match="https"):
        load_inputs(p)


def test_points():
    weather = om.points_for("weather_forecast", inputs(), register())
    assert len(weather) == len(set(weather)) >= 8
    assert all(round(p.lat, 1) == p.lat for p in weather)
    assert om.points_for("river", inputs(), register())[0] == om.Point(-29.825, 30.975)


def test_plan_marks_only_settled_years_complete():
    ds = DS["weather_forecast"]
    chunks = om.plan("weather_forecast", ds, [om.Point(-29.9, 31.0)], dt.date(2026, 12, 16))
    assert [c.start.year for c in chunks] == [2022, 2023, 2024, 2025, 2026]
    assert all(c.complete for c in chunks[:4])
    assert not chunks[4].complete
    jan = om.plan("weather_forecast", ds, [om.Point(-29.9, 31.0)], dt.date(2026, 1, 20))
    assert not jan[-2].complete  # 2025 is not yet 30 days past, so late corrections may still come
    assert chunks[-1].end == dt.date(2026, 12, 16)
    assert chunks[-1].rel == "open_meteo/weather_forecast/-29.900_31.000/2026-to-2026-12-16.json"
    assert chunks[0].rel.endswith("/2022.json")


def test_params_fix_units_and_time_zone():
    ds = DS["weather_forecast"]
    c = om.plan("weather_forecast", ds, [om.Point(-29.9, 31.0)], dt.date(2022, 3, 1))[0]
    p = om.params(c, ds)
    assert p["timezone"] == "GMT" and p["wind_speed_unit"] == "ms" and p["precipitation_unit"] == "mm"
    assert "wind_speed_unit" not in om.params(c, DS["river"])
    assert "models" not in p
    assert om.params(c, DS["marine_reanalysis"])["models"] == "era5_ocean"


def test_parse_hourly_and_daily():
    s = om.parse(_reply(DS["marine"], dt.date(2022, 1, 1), 2).encode(), DS["marine"])
    assert len(s.times) == 48 and s.times[0].tzinfo is dt.UTC
    assert s.values["wave_height"][0] == 1.0
    r = om.parse(_reply(DS["river"], dt.date(2022, 1, 1), 3).encode(), DS["river"])
    assert r.times[-1] == dt.datetime(2022, 1, 3, tzinfo=dt.UTC)


@pytest.mark.parametrize(
    ("content", "error", "match"),
    [
        (b"not json", om.OpenMeteoError, "JSON"),
        (b"[1]", om.OpenMeteoError, "object"),
        (b'{"error": true, "reason": "Daily API request limit exceeded."}', om.RateLimitedError, "limit"),
        (b'{"error": true, "reason": "Parameter bad"}', om.OpenMeteoError, "bad"),
        (b'{"daily": {}}', om.OpenMeteoError, "no daily"),
        (b'{"daily": {"time": ["2022-01-01", "2022-01-03"], "river_discharge": [1, 2]}}', om.OpenMeteoError, "spaced"),
        (b'{"daily": {"time": ["2022-01-01"], "river_discharge": []}}', om.OpenMeteoError, "length"),
        (b'{"daily": {"time": ["2022-01-01"], "river_discharge": ["x"]}}', om.OpenMeteoError, "number"),
        (b'{"daily": {"time": ["2022-01-01"], "river_discharge": [true]}}', om.OpenMeteoError, "number"),
    ],
)
def test_parse_rejects_bad_replies(content, error, match):
    with pytest.raises(error, match=match):
        om.parse(content, DS["river"])


def test_parse_keeps_missing_values_as_none():
    s = om.parse(b'{"daily": {"time": ["2022-01-01"], "river_discharge": [null]}}', DS["river"])
    assert s.values["river_discharge"] == (None,)


def _client(handler):
    return httpx.Client(transport=httpx.MockTransport(handler))


def test_run_stores_then_replaces_partial_year(tmp_path):
    ds = DS["river"]
    pt = [om.Point(-29.825, 30.975)]
    archive = Archive(tmp_path, refetchable=True)
    calls = []

    def handler(request):
        calls.append(request.url)
        start = dt.date.fromisoformat(request.url.params["start_date"])
        end = dt.date.fromisoformat(request.url.params["end_date"])
        return httpx.Response(200, text=_reply(ds, start, (end - start).days + 1))

    chunks = om.plan("river", ds, pt, dt.date(2008, 6, 1))
    assert om.run(archive, _client(handler), DS, chunks, now=NOW, max_requests=10) == (1, False)
    assert [e.path for e in archive.entries] == ["open_meteo/river/-29.825_30.975/2008-to-2008-06-01.json"]
    assert om.run(archive, _client(handler), DS, chunks, now=NOW, max_requests=10) == (0, False)  # nothing new
    later = om.plan("river", ds, pt, dt.date(2009, 2, 1))
    assert om.run(archive, _client(handler), DS, later, now=NOW, max_requests=10) == (2, False)
    assert [e.path for e in Archive(tmp_path).entries] == [
        "open_meteo/river/-29.825_30.975/2008.json",
        "open_meteo/river/-29.825_30.975/2009-to-2009-02-01.json",
    ]
    assert archive.verify() == []
    assert len(calls) == 3


def test_run_stops_cleanly_when_rate_limited(tmp_path):
    archive = Archive(tmp_path, refetchable=True)
    chunks = om.plan("river", DS["river"], [om.Point(-29.825, 30.975)], dt.date(2010, 6, 1))
    limited = _client(lambda r: httpx.Response(429, text="slow down"))
    assert om.run(archive, limited, DS, chunks, now=NOW, max_requests=10) == (0, True)
    json_limit = _client(lambda r: httpx.Response(400, json={"error": True, "reason": "Daily API request limit"}))
    assert om.run(archive, json_limit, DS, chunks, now=NOW, max_requests=10) == (0, True)
    assert archive.entries == []


def test_run_respects_max_requests_and_never_stores_errors(tmp_path):
    ds = DS["river"]
    archive = Archive(tmp_path, refetchable=True)
    chunks = om.plan("river", ds, [om.Point(-29.825, 30.975)], dt.date(2012, 6, 1))
    ok = _client(lambda r: httpx.Response(200, text=_reply(ds, dt.date(2008, 1, 1), 2)))
    assert om.run(archive, ok, DS, chunks, now=NOW, max_requests=2) == (2, False)
    bad = _client(lambda r: httpx.Response(500, json={"error": True, "reason": "server broke"}))
    with pytest.raises(om.OpenMeteoError, match="broke"):
        om.run(archive, bad, DS, chunks, now=NOW, max_requests=2)
    odd = _client(lambda r: httpx.Response(503, text=_reply(ds, dt.date(2008, 1, 1), 2)))
    with pytest.raises(om.OpenMeteoError, match="HTTP 503"):
        om.run(archive, odd, DS, chunks, now=NOW, max_requests=2)
    assert len(archive.entries) == 2


def test_raw_archive_never_discards(tmp_path):
    a = Archive(tmp_path)
    a.store(b"x", "pdf/x.pdf", "city_pdf", url="u", retrieved_at=NOW)
    with pytest.raises(ArchiveError, match="never deleted"):
        a.discard("pdf/x.pdf")
    cache = Archive(tmp_path / "c", refetchable=True)
    with pytest.raises(ArchiveError, match="not listed"):
        cache.discard("nope")


def test_run_waits_out_the_minute_limit_and_paces_itself(tmp_path):
    ds = DS["river"]
    archive = Archive(tmp_path, refetchable=True)
    chunks = om.plan("river", ds, [om.Point(-29.825, 30.975)], dt.date(2009, 6, 1))
    replies = iter(
        [
            httpx.Response(429, text="Minutely API request limit exceeded"),
            httpx.Response(200, text=_reply(ds, dt.date(2008, 1, 1), 2)),
            httpx.Response(200, text=_reply(ds, dt.date(2009, 1, 1), 2)),
        ]
    )
    waits = []
    client = _client(lambda r: next(replies))
    assert om.run(archive, client, DS, chunks, now=NOW, max_requests=5, pause=2, sleep=waits.append) == (2, False)
    assert waits == [om.MINUTE_WAIT, 2]


def test_run_gives_up_after_repeated_minute_limits(tmp_path):
    archive = Archive(tmp_path, refetchable=True)
    chunks = om.plan("river", DS["river"], [om.Point(-29.825, 30.975)], dt.date(2008, 6, 1))
    waits = []
    client = _client(lambda r: httpx.Response(429, text="Minutely API request limit exceeded"))
    assert om.run(archive, client, DS, chunks, now=NOW, max_requests=5, sleep=waits.append) == (0, True)
    assert len(waits) == om.MINUTE_RETRIES
