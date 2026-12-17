import json, sys, urllib.parse, os
sys.path.insert(0, os.path.dirname(__file__))
from lib import fetch_json, BASE, retrieved_at

TITLES = ['berea-mail', 'highway-mail', 'north-coast-courier', 'north-glen-news', 'south-coast-herald',
          'south-coast-sun', 'southlands-sun']
TERMS = ['sewage', 'sewer', 'effluent', 'e coli', 'pump station', 'wastewater', 'beach closed', 'beaches closed',
         'water quality beach', 'spillage', 'river pollution', 'faecal', 'raw sewage']
MAIN_TERMS = ['sewage durban', 'sewage ethekwini', 'sewage kzn', 'sewer ethekwini', 'beaches closed durban',
              'e coli durban', 'pump station ethekwini', 'umgeni pollution', 'sewage ballito', 'sewage south coast',
              'sewage umhlanga', 'sewage amanzimtoti', 'beach e coli kzn', 'wastewater ethekwini', 'sewage kwadukuza']
OUT = os.path.join(BASE, 'work', 'citizen_posts.jsonl')
os.makedirs(os.path.dirname(OUT), exist_ok=True)
seen = set()
if os.path.exists(OUT):
    for l in open(OUT):
        seen.add(json.loads(l)['link'])
out = open(OUT, 'a')
stats = {}


def run(site_prefix, outlet, terms):
    for t in terms:
        for page in range(1, 15):
            q = urllib.parse.urlencode({'search': t, 'after': '2015-01-01T00:00:00', 'per_page': 100, 'page': page,
                                        '_fields': 'id,date,link,title,excerpt,content'})
            url = f'https://www.citizen.co.za/{site_prefix}wp-json/wp/v2/posts?{q}'
            s, d = fetch_json(url, delay=1.2)
            if s != 200 or not isinstance(d, list) or not d:
                break
            for p in d:
                stats[(outlet, t)] = stats.get((outlet, t), 0) + 1
                if p['link'] in seen:
                    continue
                seen.add(p['link'])
                out.write(json.dumps({'outlet': outlet, 'term': t, 'date': p['date'], 'link': p['link'],
                                      'title': p['title']['rendered'], 'excerpt': p['excerpt']['rendered'],
                                      'content': p.get('content', {}).get('rendered', ''), 'api_url': url,
                                      'retrieved_at': retrieved_at(url)}) + '\n')
                out.flush()
            if len(d) < 100:
                break
        print(outlet, t, stats.get((outlet, t), 0), flush=True)


for ti in TITLES:
    run(ti + '/', ti, TERMS)
run('', 'citizen.co.za', MAIN_TERMS)
json.dump({f'{a}|{b}': c for (a, b), c in stats.items()}, open(os.path.join(BASE, 'work', 'citizen_stats.json'), 'w'), indent=1)
