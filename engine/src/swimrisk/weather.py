"""Rain that had fallen before the forecast was made, per beach, from the archived weather (config/inputs.toml).

Plain words: the forecast is made at 06:00 South African time (docs/EVALUATION.md, section 2). This module adds up the
rain recorded at the beach's weather cell in a window of hours before that moment, and never looks at a later hour.

Two records exist:

- ``weather_forecast``: the first hours of each past forecast run, joined up (from 2022). Close to what a live system
  knew at the time, so it may be used at forecast time.
- ``weather_reanalysis``: ERA5, corrected after the fact (from 2008). Hindsight: it may be used to train on years
  before 2022, never as an input to a scored or live forecast. ``rain(..., hindsight_ok=False)`` enforces this.

Open-Meteo's hourly precipitation at time T is the rain in the hour that ends at T, so it is known at T.
"""

from __future__ import annotations

import datetime as dt
from collections import defaultdict
from collections.abc import Iterable
from pathlib import PurePosixPath
from zoneinfo import ZoneInfo

from swimrisk.archive import Archive
from swimrisk.beaches import Register
from swimrisk.inputs import Inputs
from swimrisk.sources import open_meteo

FORECAST = "weather_forecast"
REANALYSIS = "weather_reanalysis"
ISSUE_HOUR = 6  # local time the forecast is made (docs/EVALUATION.md, section 2)
HOUR = dt.timedelta(hours=1)


class MissingWeatherError(Exception):
    """An hour of rain needed for a forecast-time input is not in the archive."""


Hourly = dict[dt.datetime, float]


def _year_copies(cache: Archive, dataset: str) -> dict[str, dict[str, list[str]]]:
    """For each point folder, the archived copies of each year: {point: {year: [paths]}}."""
    out: dict[str, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
    prefix = f"{open_meteo.SOURCE}/{dataset}/"
    for entry in cache.entries:
        if entry.path.startswith(prefix):
            path = PurePosixPath(entry.path)
            out[path.parent.name][path.name[:4]].append(entry.path)
    return out


def load_hourly(cache: Archive, cfg: Inputs, dataset: str) -> dict[str, Hourly]:
    """Hourly rain (mm) per point folder. Where a year has several copies, the one reaching furthest is used."""
    ds = cfg.datasets[dataset]
    out: dict[str, Hourly] = {}
    for point, years in _year_copies(cache, dataset).items():
        rain: Hourly = {}
        for paths in years.values():
            series = [open_meteo.parse((cache.root / p).read_bytes(), ds) for p in paths]
            best = max(series, key=lambda s: (s.times[-1], len(s.times)))
            for t, v in zip(best.times, best.values["precipitation"], strict=True):
                if v is not None:
                    rain[t] = v
        out[point] = rain
    return out


class Rain:
    """Rain before the forecast time at each beach's weather cell."""

    def __init__(
        self,
        cells: dict[str, str],
        forecast: dict[str, Hourly],
        reanalysis: dict[str, Hourly],
        zone: ZoneInfo,
    ) -> None:
        """``cells``: beach id to point folder. ``forecast``/``reanalysis``: hourly rain per point folder."""
        self._cells = cells
        self._forecast = forecast
        self._reanalysis = reanalysis
        self._zone = zone

    @classmethod
    def load(cls, cache: Archive, cfg: Inputs, register: Register, zone: ZoneInfo) -> Rain:
        """Read both rain records from the weather cache (data/cache)."""
        cells = {b.id: open_meteo.Point(round(b.lat, 1), round(b.lon, 1)).key for b in register.beach}
        return cls(cells, load_hourly(cache, cfg, FORECAST), load_hourly(cache, cfg, REANALYSIS), zone)

    def issue_time(self, issue: dt.date) -> dt.datetime:
        """The moment a forecast issued on ``issue`` is made, in UTC."""
        return dt.datetime.combine(issue, dt.time(ISSUE_HOUR), self._zone).astimezone(dt.UTC)

    def _hours(self, issue: dt.date, start: int, end: int) -> Iterable[dt.datetime]:
        """Hourly time stamps from ``end`` to ``start`` hours before the forecast time (``start`` < ``end``)."""
        made = self.issue_time(issue).replace(minute=0, second=0, microsecond=0)
        return (made - h * HOUR for h in range(start, end))

    def rain(self, beach: str, issue: dt.date, start: int, end: int, *, hindsight_ok: bool) -> float:
        """Millimetres of rain from ``end`` to ``start`` hours before the forecast issued on ``issue``.

        Uses the forecast-time record. Only with ``hindsight_ok`` (training on years it does not cover) may it fall back
        to the reanalysis. Raises MissingWeatherError when an hour is missing from what may be used.
        """
        cell = self._cells[beach]
        hours = list(self._hours(issue, start, end))
        record = self._forecast.get(cell, {})
        if all(t in record for t in hours):
            return sum(record[t] for t in hours)
        if hindsight_ok:
            backup = self._reanalysis.get(cell, {})
            if all(t in backup for t in hours):
                return sum(backup[t] for t in hours)
        raise MissingWeatherError(f"no rain record for {beach} ({cell}) {end}-{start} h before {issue}")
