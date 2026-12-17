"""Replay CWQM for each past sampling date, hiding the sample being tested and anything not yet public.

CWQM itself is not part of this repository. Point --cwqm at a *copy* of it: this script overwrites the
copy's forcing and observation files. It calls only model.run(), never main.py, so nothing is published.

For every sampling date the model gets 60 days of weather up to that morning, as in its live setup, and
three versions are scored:
  none   no lab samples at all
  lagged samples at least `publication_lag_days` old (what could really have been known)
  latest every sample from earlier days (kinder to CWQM than real life)

Run with CWQM's own Python: python -m sts.replay_cwqm --cwqm /path/to/copy
If a run was interrupted, add --resume: dates already in outputs/cwqm_replay*.csv are skipped and the new
results go to a new file, so finished work is never overwritten.
"""
import argparse
import contextlib
import io
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from sts import ROOT, SETTINGS

NAMES = {'Point': 'point', 'UShaka': 'ushaka', 'South': 'south', 'North': 'north', 'Battery': 'pirates',
         'Country Club': 'country club'}
OUT = ROOT / 'outputs' / 'cwqm_replay.csv'
TZ = 'Africa/Johannesburg'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cwqm', required=True)
    ap.add_argument('--shard', default='0/1', help='e.g. 1/3: every third date, starting at the second')
    ap.add_argument('--resume', action='store_true', help='skip dates already in outputs/cwqm_replay*.csv')
    ap.add_argument('--dates', help='only these dates, comma separated (for checks)')
    ap.add_argument('--out', help='output file (default outputs/cwqm_replay[_shard].csv, or a new part with --resume)')
    args = ap.parse_args()
    shard, shards = map(int, args.shard.split('/'))
    cfg = SETTINGS['scoring']
    wx = pd.read_csv(ROOT / 'data/weather/cwqm.csv', parse_dates=['time'])
    wx.index = wx.time.dt.tz_localize('UTC').dt.tz_convert(TZ)
    wx['rain'] = wx.rain.fillna(0)                      # as CWQM's own weather reader does
    wx[['wind', 'wind_dir']] = wx[['wind', 'wind_dir']].ffill()
    s = pd.read_csv(ROOT / 'data/samples.csv', parse_dates=['sample_date'])
    s = s[(s.indicator == 'ecoli') & s.beach.isin(NAMES)]
    # Two laboratories may sample a beach on one day. CWQM takes one number an hour, so give it their geometric mean.
    s = s.groupby(['sample_date', 'beach']).value.agg(lambda v: np.exp(np.log(v).mean())).reset_index()
    os.chdir(args.cwqm)
    sys.path.insert(0, args.cwqm)
    import model
    import utils
    from pretreatment import read_grid, read_obs_params
    lab, cx, cy, _, _ = read_grid('param_files/cells.csv')
    names, ox, oy = read_obs_params('observations/obLocs.csv')
    cell = {n: utils.findCellID(lab, x, y, cx, cy) - 1 for n, x, y in zip(names, ox, oy)}
    days = sorted(s.sample_date.unique())
    if args.dates:
        days = [d for d in days if str(pd.Timestamp(d).date()) in args.dates.split(',')]
    if args.resume:
        done = set(pd.concat([pd.read_csv(f).sample_date for f in OUT.parent.glob('cwqm_replay*.csv')] or [pd.Series()]))
        days = [d for d in days if str(pd.Timestamp(d).date()) not in done]
    out = Path(args.out).resolve() if args.out else OUT.with_stem(f'{OUT.stem}_{"resume_" if args.resume else ""}{shard}') \
        if shards > 1 or args.resume else OUT
    if out.exists() and not args.out:
        sys.exit(f'{out} exists: move it away or pass --out')
    print(len(days[shard::shards]), 'dates to run', flush=True)
    rows = []
    for day in days[shard::shards]:
        day = pd.Timestamp(day)
        end = (day + pd.Timedelta(hours=12)).tz_localize(TZ)
        w = wx[end - pd.Timedelta(days=60):end]
        if len(w) < 1441 or w.wind.isna().any():
            print(day.date(), 'skipped: weather missing')
            continue
        stamp = pd.DataFrame({k: getattr(w.index, k) for k in ('year', 'month', 'day', 'hour')})
        stamp.assign(wind_speed=w.wind.values, direction=w.wind_dir.values, rain=w.rain.values).to_csv(
            'forcing/weather.csv', index=False)
        flow = utils.umgeniFlows(pd.DataFrame({'datetime': w.index, 'rain': w.rain.values})).flow.values
        stamp.assign(flow=flow).to_csv('forcing/umgeni_flow.csv')      # index kept: CWQM expects this layout
        for version, lag in (('none', None), ('lagged', cfg['publication_lag_days']), ('latest', 1)):
            obs = pd.DataFrame(-9.0, index=w.index, columns=list(names))
            if lag is not None:
                for r in s[s.sample_date <= day - pd.Timedelta(days=lag)].itertuples():
                    t = (r.sample_date + pd.Timedelta(hours=12)).tz_localize(TZ)
                    if t in obs.index[1:]:      # CWQM crashes if a sample falls on its very first hour
                        obs.at[t, NAMES[r.beach]] = r.value
            pd.concat([stamp, obs.reset_index(drop=True)], axis=1).to_csv('observations/observations.csv', index=False)
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                x = model.run()['X'][1:]
            used = int((obs > 0).sum().sum())
            for r in s[s.sample_date == day].itertuples():
                series = x[:, cell[NAMES[r.beach]]]
                rows.append(dict(sample_date=day.date(), beach=r.beach, version=version, samples_used=used,
                                 at_sample_hour=series[-1 - (12 - cfg['sample_hour'])], at_noon=series[-1],
                                 day_max=np.max(series[-13:])))
        print(day.date(), 'done', flush=True)
        pd.DataFrame(rows).to_csv(out, index=False)


if __name__ == '__main__':
    main()
