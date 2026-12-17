import json, sys, os, urllib.parse, datetime, re
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(__file__))
from lib import fetch, BASE, retrieved_at

QUERIES = [
    'sewage Durban', 'sewage eThekwini', 'sewer spill Durban', '"pump station" sewage Durban',
    'beaches closed Durban', 'E. coli beach Durban', 'sewage Umhlanga', 'sewage Ballito OR KwaDukuza',
    'sewage Amanzimtoti OR Isipingo OR Umkomaas', 'sewage uMngeni OR Umgeni river', 'sewage "south coast" KZN',
    'sewage Tongaat OR Umdloti OR Verulam', 'sewage Bluff OR Wentworth OR Durban harbour', 'beach closed E. coli KZN',
]
if len(sys.argv) > 1:
    QUERIES = sys.argv[1:]
OUT = os.path.join(BASE, 'work', 'gnews.jsonl')
seen = set()
if os.path.exists(OUT):
    for l in open(OUT):
        seen.add(json.loads(l)['link'])
out = open(OUT, 'a')
wins = []
for y in range(2015, 2027):
    for h in (1, 7):
        a = datetime.date(y, h, 1)
        b = datetime.date(y, h + 6, 1) if h == 1 else datetime.date(y + 1, 1, 1)
        wins.append((a, b))
log = []
for q in QUERIES:
    for a, b in wins:
        if a > datetime.date(2026, 12, 17):
            continue
        qq = f'{q} after:{a} before:{b}'
        url = 'https://news.google.com/rss/search?' + urllib.parse.urlencode({'q': qq, 'hl': 'en-ZA', 'gl': 'ZA', 'ceid': 'ZA:en'})
        import time
        for attempt in range(3):
            s, data, ct = fetch(url, delay=5)
            if s == 200:
                break
            time.sleep(60 * (attempt + 1))
        n = 0
        try:
            root = ET.fromstring(data)
        except Exception:
            print('bad', q, a, s, data[:100], flush=True)
            log.append((q, str(a), s, 'bad'))
            continue
        for it in root.iter('item'):
            n += 1
            link = it.findtext('link')
            if link in seen:
                continue
            seen.add(link)
            src = it.find('source')
            out.write(json.dumps({'title': it.findtext('title'), 'link': link, 'pubDate': it.findtext('pubDate'),
                                  'source': src.text if src is not None else None,
                                  'source_url': src.get('url') if src is not None else None,
                                  'description': it.findtext('description'), 'query': qq, 'api_url': url,
                                  'retrieved_at': retrieved_at(url)}) + '\n')
        out.flush()
        log.append((q, str(a), s, n))
        print(q, a, s, n, flush=True)
json.dump(log, open(os.path.join(BASE, 'work', 'gnews_log%s.json' % ('2' if len(sys.argv) > 1 else '')), 'w'))
