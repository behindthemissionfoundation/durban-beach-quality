"""One row per E. coli sample with only what could have been known that morning."""
import numpy as np
import pandas as pd

from sts import ROOT, SETTINGS, weather

CWQM_BEACHES = ['Point', 'UShaka', 'South', 'North', 'Battery', 'Country Club']
TZ = 'Africa/Johannesburg'
RAIN_WINDOWS = (24, 48, 72, 168)


def samples():
    s = pd.read_csv(ROOT / 'data/samples.csv', parse_dates=['sample_date', 'published'])
    s = s[s.indicator == 'ecoli'].merge(pd.read_csv(ROOT / 'data/beaches.csv')[['beach', 'lat', 'lon']], on='beach',
                                        how='left', validate='many_to_one')
    if s.lat.isna().any():
        raise ValueError(f'No position for {sorted(s[s.lat.isna()].beach.unique())}')
    s['unsafe'] = s.value >= SETTINGS['thresholds']['unsafe']
    return s.sort_values(['sample_date', 'beach']).reset_index(drop=True)


def rain_before(wx, when, hours):
    """Rain (mm) in the `hours` before `when`, or NaN if any hour is missing."""
    w = wx.rain[(wx.index > when - pd.Timedelta(hours=hours)) & (wx.index <= when)]
    return w.sum() if len(w) == hours and w.notna().all() else np.nan


def add_rain(s, hour=None):
    hour = SETTINGS['scoring']['sample_hour'] if hour is None else hour
    s = s.copy()
    for k in RAIN_WINDOWS:
        s[f'rain{k}'] = np.nan
    files = pd.Series([weather.path(weather.point(a, o)).name for a, o in zip(s.lat, s.lon)], index=s.index)
    for name, g in s.groupby(files):
        wx = weather.load(name)
        for day, rows in g.groupby('sample_date'):
            when = (day + pd.Timedelta(hours=hour)).tz_localize(TZ).tz_convert('UTC')
            for k in RAIN_WINDOWS:
                s.loc[rows.index, f'rain{k}'] = rain_before(wx, when, k)
    return s


def add_history(s, lag_days=None):
    """Last public result and past unsafe rate at the same beach, using only results `lag_days` old or older."""
    lag = pd.Timedelta(days=SETTINGS['scoring']['publication_lag_days'] if lag_days is None else lag_days)
    s = s.copy()
    s['last_value'] = np.nan
    s['beach_rate'] = np.nan
    for day, rows in s.groupby('sample_date'):
        known = s[s.sample_date <= day - lag]
        if known.empty:
            continue
        overall = known.unsafe.mean()
        g = known.groupby('beach')
        last, n, bad = g.value.last(), g.size(), g.unsafe.sum()
        for i, b in rows.beach.items():
            s.loc[i, 'last_value'] = last.get(b, np.nan)
            # Shrink towards the all-beach rate as if every beach had 5 extra average samples.
            s.loc[i, 'beach_rate'] = (bad.get(b, 0) + 5 * overall) / (n.get(b, 0) + 5)
    return s
