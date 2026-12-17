"""Build outputs/report.html: the evidence and the recommendation, on one page that opens offline.

Run: python -m sts.report   (after sts.score)
"""
import html
import json

import pandas as pd

from sts import ROOT, SETTINGS, features, score

LABELS = {
    'CWQM': 'CWQM (existing model)', 'CWQM, no samples': 'CWQM without any lab results',
    'CWQM, all earlier samples': 'CWQM given every earlier result', 'always good': 'Always say Good', 'always warn': 'Always warn',
    'repeat last sample': 'Repeat the last public result', 'beach history': "Beach's own track record",
    'first model': 'First statistical model',
    **{f'rain {h} h': f'Rain rule: {mm} mm or more in {h} h' for h, mm in SETTINGS['scoring']['rain_rule_mm'].items()}}

CSS = """
:root{--ink:#14213d;--body:#262f3d;--soft:#566072;--rule:#d5dae2;--page:#fff;--mark:#2a78d6;--whisk:#8a94a6;--track:#eef1f5}
*{box-sizing:border-box}body{margin:0;background:var(--page);color:var(--body);font:17px/1.55 Arial,Helvetica,sans-serif}
main{max-width:920px;margin:0 auto;padding:40px 20px 72px}h1,h2,h3{color:var(--ink);line-height:1.2;text-wrap:balance}
h1{font-size:34px;margin:0 0 12px}h2{font-size:23px;margin:44px 0 10px;padding-top:20px;border-top:1px solid var(--rule)}
h3{font-size:17px;margin:24px 0 6px}p,li{max-width:70ch}.soft{color:var(--soft);font-size:15px}
.lead{font-size:20px;line-height:1.45}.wrap{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:15px;font-variant-numeric:tabular-nums}
th,td{text-align:right;padding:7px 10px;border-bottom:1px solid var(--rule);vertical-align:top}th:first-child,td:first-child{text-align:left}
th{color:var(--ink)}.facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:20px;margin:26px 0;padding:0}
.facts div{border-top:2px solid var(--ink);padding-top:8px}.facts b{display:block;font-size:30px;color:var(--ink)}
.plot{display:grid;grid-template-columns:minmax(150px,250px) 1fr 1fr;gap:10px 22px;align-items:center;font-size:15px}
.plot .h{font-weight:bold;color:var(--ink);align-self:end}.bar{position:relative;height:24px;background:var(--track)}
.bar i{position:absolute;top:11px;height:2px;background:var(--whisk)}.bar s{position:absolute;top:6px;width:12px;height:12px;margin-left:-6px;border-radius:50%;background:var(--mark);box-shadow:0 0 0 2px var(--page)}
.val{display:grid;grid-template-columns:1fr 48px;gap:8px;align-items:center}.val span{text-align:right;font-variant-numeric:tabular-nums}
@media(max-width:620px){h1{font-size:27px}.plot{grid-template-columns:1fr 1fr;gap:4px 14px}.plot>.n{grid-column:1/-1;margin-top:10px}.plot>.h.n{display:none}}
"""


def pct(x):
    return 'n/a' if pd.isna(x) else f'{100 * x:.0f}%'


def mark(r, key):
    v, lo, hi = (100 * r[k] for k in (key, key + '_lo', key + '_hi'))
    tip = f'{v:.0f}%, likely range {lo:.0f}% to {hi:.0f}%'
    return (f'<div class="val" title="{tip}"><div class="bar" role="img" aria-label="{tip}"><i style="left:{lo:.1f}%;width:{hi - lo:.1f}%"></i>'
            f'<s style="left:{v:.1f}%"></s></div><span>{v:.0f}%</span></div>')


def plot(rows, names):
    by = {r['method']: r for r in rows}
    out = ['<div class="plot"><div class="h n">Method</div><div class="h">Unsafe days missed</div><div class="h">False alarms on safe days</div>']
    for n in names:
        out.append(f'<div class="n">{html.escape(LABELS[n])}</div>{mark(by[n], "missed_rate")}{mark(by[n], "false_alarm_rate")}')
    return ''.join(out) + '</div>'


def counts_table(rows, names):
    by = {r['method']: r for r in rows}
    body = ''.join(
        f'<tr><td>{html.escape(LABELS[n])}</td><td>{by[n]["missed"]:.0f} of {by[n]["unsafe"]:.0f}</td>'
        f'<td>{pct(by[n]["missed_rate_lo"])} to {pct(by[n]["missed_rate_hi"])}</td>'
        f'<td>{by[n]["false_alarms"]:.0f} of {by[n]["n"] - by[n]["unsafe"]:.0f}</td>'
        f'<td>{pct(by[n]["false_alarm_rate_lo"])} to {pct(by[n]["false_alarm_rate_hi"])}</td><td>{by[n]["cost"]:.0f}</td></tr>' for n in names)
    return ('<div class="wrap"><table><thead><tr><th>Method</th><th>Unsafe days missed</th><th>Likely range</th><th>False alarms</th>'
            f'<th>Likely range</th><th>Penalty per 100 days</th></tr></thead><tbody>{body}</tbody></table></div>')


def beach_table(s, p):
    test = p[(p.sample_date >= SETTINGS['scoring']['test_start']) & p['first model'].notna()].astype({'first model': bool})
    order = pd.read_csv(ROOT / 'data/beaches.csv').beach
    rows = []
    for b in order:
        a, t = s[s.beach == b], test[test.beach == b]
        if a.empty:
            continue
        r = score.rates(t.unsafe, t['first model'])
        rows.append(f'<tr><td>{html.escape(b)}{" *" if b in features.CWQM_BEACHES else ""}</td><td>{len(a)}</td><td>{int(a.unsafe.sum())}</td>'
                    f'<td>{a.sample_date.max():%d %b %Y}</td><td>{a.value_raw.iloc[-1]}</td>'
                    f'<td>{r["missed"]} of {r["unsafe"]}</td><td>{r["false_alarms"]} of {r["n"] - r["unsafe"]}</td></tr>')
    return ('<div class="wrap"><table><thead><tr><th>Beach, north to south</th><th>Samples</th><th>Unsafe (500 or more)</th><th>Latest sample</th>'
            f'<th>Latest result</th><th>First model: missed</th><th>First model: false alarms</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>')


def main():
    r = json.loads((ROOT / 'outputs/scores.json').read_text())
    s = features.samples()
    p = pd.read_csv(ROOT / 'outputs/predictions.csv', parse_dates=['sample_date'], low_memory=False)
    text = (ROOT / 'docs/recommendation.html').read_text()
    rain = [f'rain {h} h' for h in SETTINGS['scoring']['rain_rule_mm']]
    simple = ['always good', 'always warn', 'repeat last sample', *rain, 'beach history']
    six, whole, every = r['six_beaches'], r['six_beaches_whole_period'], r['all_beaches']
    by = {m['method']: m for m in six}
    auc = r['ranking_six_beaches']
    key = {f'{k}_{f}': f'{by[m][f]:.0f}' for k, m in (('CW', 'CWQM'), ('BH', 'beach history'), ('FM', 'first model'))
           for f in ('missed', 'false_alarms', 'cost', 'cost_lo', 'cost_hi')}
    fill = dict(
        N=f'{len(s):,}', BAD=str(int(s.unsafe.sum())), BEACHES=str(s.beach.nunique()), DAYS=str(s.sample_date.nunique()),
        FIRST=f'{s.sample_date.min():%-d %B %Y}', LAST=f'{s.sample_date.max():%-d %B %Y}',
        TEST_START=f"{pd.Timestamp(SETTINGS['scoring']['test_start']):%-d %B %Y}", LAG=str(SETTINGS['scoring']['publication_lag_days']),
        MISS_COST=str(SETTINGS['decision']['miss_cost']),
        SIX_N=str(six[0]['n']), SIX_BAD=str(six[0]['unsafe']), SIX_OK=str(six[0]['n'] - six[0]['unsafe']),
        WHOLE_N=str(whole[0]['n']), TEST_N=f"{every[0]['n']:,}", TEST_BAD=str(every[0]['unsafe']),
        AUC_CW=f"{auc['cwqm_lagged']:.2f}", AUC_BH=f"{auc['beach_rate']:.2f}", AUC_FM=f"{auc['p_model']:.2f}",
        AUC_RAIN=f"{max(auc['rain24'], auc['rain72']):.2f}", **key,
        PLOT_SIX=plot(six, ['CWQM', *simple, 'first model']),
        TABLE_SIX=counts_table(six, ['CWQM', 'CWQM, no samples', 'CWQM, all earlier samples', *simple, 'first model']),
        TABLE_WHOLE=counts_table(whole, ['CWQM', *simple]),
        PLOT_ALL=plot(every, [*simple, 'first model']), TABLE_ALL=counts_table(every, [*simple, 'first model']), BEACH_TABLE=beach_table(s, p))
    for k, v in fill.items():
        text = text.replace('{{' + k + '}}', v)
    if '{{' in text:
        raise ValueError('Unfilled placeholder in docs/recommendation.html')
    (ROOT / 'outputs/report.html').write_text(
        '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>Can we predict Durban\'s beach water quality?</title><style>{CSS}</style></head><body><main>{text}</main></body></html>')
    print('Wrote outputs/report.html')


if __name__ == '__main__':
    main()
