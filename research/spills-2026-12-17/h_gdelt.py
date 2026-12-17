import json, sys, os, urllib.parse, datetime
sys.path.insert(0, os.path.dirname(__file__))
from lib import fetch, BASE, retrieved_at

QUERIES_ALL = [
    '(sewage OR sewer OR "pump station" OR effluent) (Durban OR eThekwini)',
    '(sewage OR sewer OR "E. coli" OR "beaches closed") (Umhlanga OR Ballito OR Amanzimtoti OR uMngeni OR Umgeni OR Isipingo OR Tongaat OR Umdloti OR KwaDukuza OR "South Coast" OR Margate OR Scottburgh)',
    '("beach closed" OR "beaches closed" OR "water quality") (Durban OR eThekwini)',
]
QUERIES = QUERIES_ALL[:1]
OUT = os.path.join(BASE, 'work', 'gdelt.jsonl')
seen = set()
if os.path.exists(OUT):
    for l in open(OUT):
        seen.add(json.loads(l)['url'])
out = open(OUT, 'a')
start = datetime.date(2017, 1, 1)
end = datetime.date(2026, 12, 17)
wins = []
d = start
while d < end:
    m = d.month + 6
    nd = datetime.date(d.year + (m - 1) // 12, (m - 1) % 12 + 1, 1)
    wins.append((d, min(nd, end)))
    d = nd
log = []
for qi, q in enumerate(QUERIES):
    for a, b in wins:
        params = {'query': q, 'mode': 'artlist', 'format': 'json', 'maxrecords': 250,
                  'startdatetime': a.strftime('%Y%m%d000000'), 'enddatetime': b.strftime('%Y%m%d000000'), 'sort': 'datedesc'}
        url = 'https://api.gdeltproject.org/api/v2/doc/doc?' + urllib.parse.urlencode(params)
        import time
        for attempt in range(2):
            s, data, ct = fetch(url, delay=30, timeout=90, use_cache=(attempt == 0))
            if not data.startswith(b'Please limit') and s != -1:
                break
            time.sleep(60)
        n = 0
        try:
            j = json.loads(data) if data.strip() else {}
        except Exception:
            j = None
        if j is None:
            log.append((qi, str(a), s, 'nonjson', data[:120].decode('utf8', 'ignore')))
            print(qi, a, s, 'nonjson', data[:100], flush=True)
            continue
        for art in j.get('articles', []):
            n += 1
            if art['url'] in seen:
                continue
            seen.add(art['url'])
            art['query'] = qi
            art['api_url'] = url
            art['retrieved_at'] = retrieved_at(url)
            out.write(json.dumps(art) + '\n')
        out.flush()
        log.append((qi, str(a), s, n))
        print(qi, a, s, n, flush=True)
json.dump(log, open(os.path.join(BASE, 'work', 'gdelt_log.json'), 'w'))
