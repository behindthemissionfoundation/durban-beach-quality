"""Hourly rain and wind for each beach from Open-Meteo, cached in data/weather.

Beaches share a weather point when they round to the same 0.1 degree cell. Times are stored in UTC.
The "historical forecast" series joins the first hours of successive forecasts, so it is close to what a live
system would have had for the recent past. It is model output, not measurement.

Run: python -m sts.weather
"""
import datetime as dt
import time

import pandas as pd
import requests

from sts import ROOT, SETTINGS
from sts.samples import BEACHES

DIR = ROOT / 'data' / 'weather'
VARS = {'precipitation': 'rain', 'wind_speed_10m': 'wind', 'wind_direction_10m': 'wind_dir'}


def point(lat, lon):
    return round(lat, 1), round(lon, 1)


def path(p):
    return DIR / f'{p[0]:.1f}_{p[1]:.1f}.csv'


def fetch(p, start, end):
    params = dict(latitude=p[0], longitude=p[1], start_date=start, end_date=end, hourly=','.join(VARS),
                  wind_speed_unit='ms', precipitation_unit='mm', timezone='GMT')
    r = requests.get(SETTINGS['weather']['source'], params=params, timeout=120)
    r.raise_for_status()
    h = r.json()['hourly']
    df = pd.DataFrame({'time': h['time'], **{new: h[old] for old, new in VARS.items()}})
    return df


def load(name):
    """Hourly table from a file in data/weather, indexed by UTC time. Missing hours stay missing (NaN)."""
    df = pd.read_csv(DIR / name, parse_dates=['time'])
    return df.set_index(df.time.dt.tz_localize('UTC')).drop(columns='time')


if __name__ == '__main__':
    end = (dt.date.today() - dt.timedelta(days=1)).isoformat()
    b = pd.read_csv(BEACHES)
    for p in sorted({point(*x) for x in zip(b.lat, b.lon)} | {(-29.87, 31.04)}):
        # (-29.87, 31.04) is the single point CWQM uses.
        f = DIR / ('cwqm.csv' if p == (-29.87, 31.04) else path(p).name)
        df = fetch(p, SETTINGS['weather']['start'], end)
        df.to_csv(f, index=False)
        print(f.name, len(df), 'hours, missing rain', int(df.rain.isna().sum()), 'missing wind', int(df.wind.isna().sum()),
              'first rain hour', df.time[df.rain.notna()].min(), 'mm/yr', round(df.rain.sum() / len(df) * 8760))
        time.sleep(2)
