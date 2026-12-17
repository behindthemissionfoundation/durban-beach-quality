"""PMG (Parliamentary Monitoring Group) public API: written questions & replies and committee meetings."""
import json, sys, os, urllib.parse, re, html
sys.path.insert(0, os.path.dirname(__file__))
from lib import fetch_json, BASE, retrieved_at

QS = ['eThekwini sewage', 'Durban sewage', 'eThekwini wastewater treatment', 'eThekwini pump stations',
      'Durban beaches E. coli', 'uMngeni River sewage', 'eThekwini sewer spills', 'KwaDukuza sewage', 'Ugu sewage',
      'Durban beaches closed', 'eThekwini Green Drop', 'Northern Wastewater Treatment Works', 'Isipingo sewage',
      'Amanzimtoti sewage', 'Umhlanga sewage']
TYPES = ['minister_question', 'committee_meeting']
OUT = os.path.join(BASE, 'work', 'pmg.jsonl')
out = open(OUT, 'w')
seen = set()
for q in QS:
    for ty in TYPES:
        for page in range(0, 3):
            url = 'https://api.pmg.org.za/search/?' + urllib.parse.urlencode({'q': q, 'type': ty, 'page': page})
            s, d = fetch_json(url, delay=2)
            if s != 200 or not d or not d.get('results'):
                break
            for r in d['results']:
                src = r.get('_source', {})
                key = r.get('_id')
                if key in seen:
                    continue
                seen.add(key)
                api = src.get('api_url') or ''
                api = api.replace('http://', 'https://')
                full = None
                if api:
                    s2, full = fetch_json(api, delay=2)
                out.write(json.dumps({'q': q, 'type': ty, 'id': key, 'date': src.get('date'), 'title': src.get('title'),
                                      'url': src.get('url'), 'api_url': api, 'search_url': url,
                                      'highlight': r.get('highlight'), 'full': full,
                                      'retrieved_at': retrieved_at(api or url)}) + '\n')
                out.flush()
            if page + 1 >= d.get('pages', 0):
                break
        print(q, ty, len(seen), flush=True)
