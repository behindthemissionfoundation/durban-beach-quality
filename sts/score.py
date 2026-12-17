"""Score CWQM, simple rules and a first statistical model on samples none of them had seen.

Every prediction for a sampling date uses only results at least `publication_lag_days` older than it, and the
statistical model is refitted for every date on those older results alone.

Run: python -m sts.score
"""
import json

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

from sts import ROOT, SETTINGS, features

CFG = SETTINGS['scoring']
OUT = ROOT / 'outputs'
UNSAFE = SETTINGS['thresholds']['unsafe']
MISS_COST = SETTINGS['decision']['miss_cost']
CUT = 1 / (1 + MISS_COST)


def design(s):
    """Inputs of the first model. Chosen before scoring and not tuned."""
    logit = np.log(s.beach_rate.clip(.005, .995) / (1 - s.beach_rate.clip(.005, .995)))
    return np.column_stack([logit, np.log1p(s.rain24), np.log1p(s.rain72 - s.rain24),
                            np.log10(s.last_value.fillna(100).clip(lower=10))])


def walk_forward(s, start):
    """Probability of unsafe for each sample from `start` on, fitting only on results public by then."""
    lag = pd.Timedelta(days=CFG['publication_lag_days'])
    p = pd.Series(np.nan, index=s.index)
    ready = s[['beach_rate', 'rain24', 'rain72']].notna().all(axis=1)
    for day, rows in s[(s.sample_date >= start) & ready].groupby('sample_date'):
        train = s[(s.sample_date <= day - lag) & ready]
        if train.unsafe.sum() < 10:
            continue
        m = LogisticRegression(C=1.0, max_iter=1000).fit(design(train), train.unsafe)
        p[rows.index] = m.predict_proba(design(rows))[:, 1]
    return p


def rates(unsafe, warned):
    unsafe, warned = np.asarray(unsafe, bool), np.asarray(warned, bool)
    n_bad, n_ok = unsafe.sum(), (~unsafe).sum()
    missed, false = (unsafe & ~warned).sum(), (~unsafe & warned).sum()
    return dict(n=len(unsafe), unsafe=int(n_bad), missed=int(missed), false_alarms=int(false),
                missed_rate=missed / n_bad if n_bad else np.nan, false_alarm_rate=false / n_ok if n_ok else np.nan,
                cost=(MISS_COST * missed + false) / len(unsafe) * 100)


def intervals(d, name, rng):
    """95% ranges from resampling whole weeks, because samples from one week share weather and spills."""
    bad, warned = d.unsafe.astype(bool), d[name].astype(bool)
    counts = pd.DataFrame(dict(bad=bad, ok=~bad, missed=bad & ~warned, false=~bad & warned)).groupby(
        d.sample_date.dt.to_period('W')).sum().to_numpy()
    pick = rng.integers(len(counts), size=(CFG['bootstrap_rounds'], len(counts)))
    n_bad, n_ok, missed, false = counts[pick].sum(axis=1).T
    with np.errstate(invalid='ignore', divide='ignore'):
        draws = np.column_stack([missed / n_bad, false / n_ok, (MISS_COST * missed + false) / (n_bad + n_ok) * 100])
    lo, hi = np.nanpercentile(draws, [2.5, 97.5], axis=0)
    return {f'{k}_{e}': float(v[i]) for e, v in (('lo', lo), ('hi', hi))
            for i, k in enumerate(('missed_rate', 'false_alarm_rate', 'cost'))}


def table(d, methods, rng):
    rows = []
    for name in methods:
        use = d[d[name].notna()].astype({name: bool})
        if use.empty:
            continue
        rows.append(dict(method=name, **rates(use.unsafe, use[name]), **intervals(use, name, rng)))
    return pd.DataFrame(rows)


def predictions():
    s = features.add_history(features.add_rain(features.samples()))
    s['always good'] = False
    s['always warn'] = True
    s['repeat last sample'] = (s.last_value >= UNSAFE).where(s.last_value.notna())
    for hours, mm in CFG['rain_rule_mm'].items():
        s[f'rain {hours} h'] = (s[f'rain{hours}'] >= mm).where(s[f'rain{hours}'].notna())
    s['beach history'] = (s.beach_rate >= CUT).where(s.beach_rate.notna())
    s['p_model'] = walk_forward(s, CFG['test_start'])
    s['first model'] = (s.p_model >= CUT).where(s.p_model.notna())
    parts = sorted(OUT.glob('cwqm_replay*.csv'))
    if parts:
        c = pd.concat([pd.read_csv(f, parse_dates=['sample_date']) for f in parts])
        c = c.pivot(index=['sample_date', 'beach'], columns='version', values='at_sample_hour').add_prefix('cwqm_')
        s = s.merge(c.reset_index(), on=['sample_date', 'beach'], how='left')
        for v, label in (('none', 'CWQM, no samples'), ('lagged', 'CWQM'), ('latest', 'CWQM, all earlier samples')):
            s[label] = (s[f'cwqm_{v}'] >= UNSAFE).where(s[f'cwqm_{v}'].notna())
    return s


def auc(d, col):
    d = d[d[col].notna()]
    return float(roc_auc_score(d.unsafe, d[col])) if d.unsafe.nunique() == 2 else None


def main():
    rng = np.random.default_rng(CFG['seed'])
    s = predictions()
    s.to_csv(OUT / 'predictions.csv', index=False)
    simple = ['always good', 'always warn', 'repeat last sample', *(f'rain {h} h' for h in CFG['rain_rule_mm']), 'beach history',
              'first model']
    test = s[(s.sample_date >= CFG['test_start']) & s[simple].notna().all(axis=1)]
    all_beaches = table(test, simple, rng)
    result = dict(all_beaches=all_beaches.to_dict('records'))
    for lab, d in test.groupby('lab'):
        result[f'all_beaches_{lab}'] = table(d, simple, rng).to_dict('records')
    result['ranking_all'] = {c: auc(test, c) for c in ('rain24', 'rain48', 'rain72', 'rain168', 'last_value', 'beach_rate', 'p_model')}
    base = test.unsafe.mean()
    result['brier'] = dict(model=float(((test.p_model - test.unsafe) ** 2).mean()),
                           beach_history=float(((test.beach_rate - test.unsafe) ** 2).mean()), constant=float(base * (1 - base)))
    print('All beaches, from', CFG['test_start']); print(all_beaches.round(2).to_string(index=False))
    if 'CWQM' in s:
        six = s[s.CWQM.notna()]
        cw = ['CWQM', 'CWQM, no samples', 'CWQM, all earlier samples']
        # Every method on exactly the same samples.
        same = six[(six.sample_date >= CFG['test_start']) & six[simple].notna().all(axis=1)]
        everything = six[six[[m for m in simple if m != 'first model']].notna().all(axis=1)]
        for key, d, methods in (('six_beaches', same, cw + simple),
                                ('six_beaches_whole_period', everything, cw + [m for m in simple if m != 'first model'])):
            t = table(d, methods, rng)
            result[key] = t.to_dict('records')
            result['ranking_' + key] = {c: auc(d, c) for c in ('cwqm_lagged', 'cwqm_none', 'cwqm_latest', 'rain24', 'rain72', 'beach_rate', 'p_model')}
            print('\n' + key); print(t.round(2).to_string(index=False)); print(result['ranking_' + key])
    print(result['ranking_all'], result['brier'])
    (OUT / 'scores.json').write_text(json.dumps(result, indent=1, default=float))


if __name__ == '__main__':
    main()
