"""Generic WordPress REST search harvester. usage: h_wp.py <outlet> <api_base e.g. https://x/wp-json/wp/v2/> [geo]
geo=1 adds place words to terms (for non-local outlets)."""
import json, sys, urllib.parse, os
sys.path.insert(0, os.path.dirname(__file__))
from lib import fetch_json, BASE, retrieved_at

outlet, api = sys.argv[1], sys.argv[2]
geo = len(sys.argv) > 3 and sys.argv[3] == '1'
TERMS = ['sewage', 'sewer', 'effluent', 'e coli', 'pump station', 'wastewater', 'beaches closed', 'beach closed',
         'spillage', 'raw sewage', 'faecal']
if geo:
    TERMS = [f'{t} {g}' for t in ['sewage', 'sewer', 'e coli', 'pump station', 'beaches closed', 'effluent', 'wastewater']
             for g in ['durban', 'ethekwini', 'umhlanga', 'ballito', 'amanzimtoti', 'umgeni', 'south coast', 'kwadukuza', 'umdloti', 'isipingo']]
OUT = os.path.join(BASE, 'work', 'wp_posts.jsonl')
seen = set()
if os.path.exists(OUT):
    for l in open(OUT):
        seen.add(json.loads(l)['link'])
out = open(OUT, 'a')
tot = 0
for t in TERMS:
    n = 0
    for page in range(1, 15):
        q = urllib.parse.urlencode({'search': t, 'after': '2015-01-01T00:00:00', 'per_page': 100, 'page': page,
                                    '_fields': 'id,date,link,title,excerpt,content'})
        url = f'{api}posts?{q}'
        s, d = fetch_json(url, delay=1.5)
        if s != 200 or not isinstance(d, list) or not d:
            if s not in (200, 400):
                print('status', s, url, flush=True)
            break
        for p in d:
            n += 1
            if p['link'] in seen:
                continue
            seen.add(p['link'])
            out.write(json.dumps({'outlet': outlet, 'term': t, 'date': p['date'], 'link': p['link'],
                                  'title': p['title']['rendered'], 'excerpt': p.get('excerpt', {}).get('rendered', ''),
                                  'content': p.get('content', {}).get('rendered', ''), 'api_url': url,
                                  'retrieved_at': retrieved_at(url)}) + '\n')
        out.flush()
        if len(d) < 100:
            break
    tot += n
    print(outlet, t, n, flush=True)
print('TOTAL', outlet, tot)
