import json, collections, os, sys
B = '/tmp/claude-0/s/088910594330/scratchpad/spills2'
r = [json.loads(l) for l in open(os.path.join(B, 'reports.jsonl'))]
st = json.load(open(os.path.join(B, 'work', 'extract_stats.json')))
print('TOTAL reports', len(r))
print('by year', sorted(collections.Counter((x['published'] or '?')[:4] for x in r).items()))
print('by source_type', collections.Counter(x['source_type'] for x in r).most_common())
print('by event_type', collections.Counter(x['event_type'] for x in r).most_common())
print('with event_date', sum(1 for x in r if x['event_date']), 'status', collections.Counter(x['status'] for x in r))
g = collections.defaultdict(list)
for x in r:
    o = x['outlet']
    if '(via Google News)' in o:
        o = 'Google News RSS (all outlets)'
    g[o].append(x['published'] or '')
print('\n| Outlet | reports | first | last |')
print('|---|---|---|---|')
for o, ds in sorted(g.items(), key=lambda kv: -len(kv[1])):
    ds = sorted(d for d in ds if d)
    print(f'| {o} | {len(ds)} | {ds[0] if ds else ""} | {ds[-1] if ds else ""} |')
gn = collections.Counter(x['outlet'].replace(' (via Google News)', '') for x in r if 'Google News' in x['outlet'])
print('\nGoogle News outlets:', gn.most_common(25))
print('\nharvested docs vs accepted (extract_stats):')
for k, (a, b) in sorted(st.items(), key=lambda kv: -kv[1][0]):
    if not k.startswith('GoogleNews:'):
        print(f'  {k}: {a} docs -> {b}')
ga = sum(v[0] for k, v in st.items() if k.startswith('GoogleNews:')); gb = sum(v[1] for k, v in st.items() if k.startswith('GoogleNews:'))
print(f'  GoogleNews: {ga} items -> {gb}')
# area coverage by year
areas = {'North (KwaDukuza/Ballito/Tongaat/Umdloti/Umhlanga)': ['ballito', 'kwadukuza', 'salt rock', 'sheffield', 'zinkwazi', 'blythedale', 'tongaat', 'umdloti', 'mdloti', 'umhlanga', 'ohlanga', 'la lucia', 'zimbali', 'umhlali', 'thompson'],
         'Central Durban (uMngeni..harbour)': ['umgeni', 'mngeni', 'blue lagoon', 'durban north', 'beachwood', 'golden mile', 'north beach', 'south beach', 'country club', 'battery', 'point', 'harbour', 'ushaka', 'addington', 'umbilo', 'glenwood', 'berea', 'margaret mncadi', 'mahatma gandhi', 'durban cbd', 'sea cow', 'briardene', 'kennedy road'],
         'South Durban (Bluff..Isipingo)': ['bluff', 'wentworth', 'merebank', 'isipingo', 'prospecton', 'umlazi', 'mlazi', 'umbogintwini', 'mbokodweni', 'treasure beach', 'ansteys', 'brighton', 'garvies', 'reunion', 'umhlatuzana', 'chatsworth', 'lamontville', 'montclair'],
         'Toti..Umkomaas': ['amanzimtoti', 'toti', 'doonside', 'warner', 'winklespruit', 'illovo', 'kingsburgh', 'umkomaas', 'karridene', 'umgababa', 'athlone park', 'pipeline', 'craigieburn', 'clansthal'],
         'Ugu (Scottburgh..Port Edward)': ['scottburgh', 'pennington', 'park rynie', 'hibberdene', 'port shepstone', 'shelly', 'uvongo', 'margate', 'ramsgate', 'southbroom', 'port edward', 'ugu', 'umzumbe', 'mzimkhulu', 'umzimkulu', 'umdoni', 'umzinto', 'ray nkonyeni'],
         'Inland eThekwini (Pinetown/Westville/KwaMashu/Phoenix..)': ['pinetown', 'westville', 'kwamashu', 'phoenix', 'verulam', 'inanda', 'hillcrest', 'kloof', 'new germany', 'queensburgh', 'palmiet', 'ntuzuma', 'newlands', 'clermont', 'hammarsdale', 'mpumalanga']}
tab = collections.defaultdict(collections.Counter)
for x in r:
    t = ((x['place_text'] or '') + ' ' + (x['waterbody'] or '') + ' ' + x['title']).lower()
    for a, ks in areas.items():
        if any(k in t for k in ks):
            tab[a][(x['published'] or '?')[:4]] += 1
yrs = [str(y) for y in range(2015, 2027)]
print('\n| Area | ' + ' | '.join(yrs) + ' |')
print('|---|' + '---|' * len(yrs))
for a in areas:
    print(f'| {a} | ' + ' | '.join(str(tab[a][y]) for y in yrs) + ' |')
