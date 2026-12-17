"""Show what each caution level (miss_cost) would have meant on real past samples. Writes outputs/caution_examples.html.

Uses the first model's walk-forward predictions in outputs/predictions.csv (run sts.score first). Nothing here is tuned.
Run: python -m sts.caution
"""
import html

import pandas as pd

from sts import ROOT, SETTINGS

CHOICES = [2, 5, 10]
BEACHES = ['North', 'UShaka', 'Umhlanga Rocks Main', 'Umdloti Main', 'Westbrook', 'Winklespruit Beach']
CSS = """body{margin:0;font:16px/1.5 Arial,Helvetica,sans-serif;color:#262f3d}main{max-width:980px;margin:0 auto;padding:32px 18px 64px}
h1,h2{color:#14213d;line-height:1.2}h1{font-size:30px}h2{font-size:21px;margin-top:40px;border-top:1px solid #d5dae2;padding-top:18px}
p,li{max-width:72ch}.soft{color:#566072;font-size:14px}table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}
th,td{padding:7px 9px;border-bottom:1px solid #d5dae2;text-align:right}th:first-child,td:first-child{text-align:left}th{color:#14213d}
.strip{display:flex;flex-wrap:wrap;gap:3px;margin:4px 0 12px}.strip span{width:15px;height:22px;border-radius:2px;box-sizing:border-box}
.w{background:#c9d3e0;border:1px solid #c9d3e0}.n{background:#fff;border:1px solid #c9d3e0}.bad{outline:2px solid #b3261e;outline-offset:1px}
.row{display:grid;grid-template-columns:120px 1fr;gap:10px;align-items:center}.key span{display:inline-block;width:15px;height:15px;vertical-align:middle;margin:0 4px 0 12px;border-radius:2px}"""


def main():
    p = pd.read_csv(ROOT / 'outputs/predictions.csv', parse_dates=['sample_date'], low_memory=False)
    t = p[(p.sample_date >= SETTINGS['scoring']['test_start']) & p.p_model.notna()].copy()
    bad = t.unsafe.astype(bool)
    rows = []
    for c in CHOICES:
        w = t.p_model >= 1 / (1 + c)
        rows.append(f'<tr><td><b>{c}</b> (warn above {100 / (1 + c):.0f}% chance)</td><td>{w.mean():.0%}</td>'
                    f'<td>{int((bad & ~w).sum())} of {int(bad.sum())} ({(bad & ~w).sum() / bad.sum():.0%})</td>'
                    f'<td>{int((~bad & w).sum())} of {int((~bad).sum())} ({(~bad & w).sum() / (~bad).sum():.0%})</td></tr>')
    beach_rows, strips = [], []
    for b in BEACHES:
        d = t[t.beach == b].sort_values('sample_date')
        if d.empty:
            continue
        db = d.unsafe.astype(bool)
        cells = [f'<td>{html.escape(b)}</td><td>{len(d)}</td><td>{int(db.sum())}</td>']
        for c in CHOICES:
            w = d.p_model >= 1 / (1 + c)
            cells.append(f'<td>{(w.mean()):.0%} · missed {int((db & ~w).sum())}</td>')
        beach_rows.append('<tr>' + ''.join(cells) + '</tr>')
        last = d.tail(40)
        s = [f'<h3>{html.escape(b)}: last {len(last)} samples, {last.sample_date.min():%b %Y} to {last.sample_date.max():%b %Y}</h3>']
        for c in CHOICES:
            w = last.p_model >= 1 / (1 + c)
            boxes = ''.join(f'<span class="{"w" if wi else "n"}{" bad" if bi else ""}" title="{dt:%d %b %Y}: E. coli {v}, '
                            f'chance {pr:.0%}, {"warned" if wi else "no warning"}"></span>'
                            for wi, bi, dt, v, pr in zip(w, last.unsafe, last.sample_date, last.value_raw, last.p_model))
            s.append(f'<div class="row"><div>Caution {c}</div><div class="strip">{boxes}</div></div>')
        strips.append(''.join(s))
    body = f"""<p class="soft">For Andrew · draft · not swim advice</p>
<h1>How cautious should the ratings be?</h1>
<p>Every forecast has to trade two mistakes: <b>missing an unsafe day</b> (telling people the water is fine when it is not)
and a <b>false alarm</b> (telling people to stay out when the water was fine). The caution level says how many false alarms
you would accept to avoid one missed unsafe day. Below is what three choices would have meant on {len(t):,} real lab
samples from {t.sample_date.min():%B %Y} to {t.sample_date.max():%B %Y}, judged with only the information available at the time.</p>
<p class="soft">These use our first statistical model. A better engine will shift the numbers, but the trade-off will stay:
any forecast that catches more unsafe days raises more false alarms.</p>
<h2>All beaches</h2>
<table><thead><tr><th>Caution level</th><th>Days with a warning</th><th>Unsafe days missed</th><th>False alarms on safe days</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table>
<h2>Selected beaches</h2>
<table><thead><tr><th>Beach</th><th>Samples</th><th>Unsafe</th>{''.join(f'<th>Caution {c}: days warned</th>' for c in CHOICES)}</tr></thead>
<tbody>{''.join(beach_rows)}</tbody></table>
<h2>Real days, one square per lab sample</h2>
<p class="key">Shaded = warning given<span class="w"></span> · White = no warning<span class="n"></span> · Red outline = the lab
found it unsafe<span class="n bad"></span>. A red outline on a white square is a missed unsafe day. Hover over a square for the
date and result.</p>
{''.join(strips)}"""
    (ROOT / 'outputs/caution_examples.html').write_text(
        f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>How cautious should the ratings be?</title><style>{CSS}</style></head><body><main>{body}</main></body></html>')
    print('Wrote outputs/caution_examples.html')


if __name__ == '__main__':
    main()
