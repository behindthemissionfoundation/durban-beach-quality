"""Sitemap slug filter + article fetch. usage: h_sitemap.py <outlet> <sitemap_or_index_url> [md]
md: fetch article as URL.rstrip('/') + '.md' (Daily Maverick's documented markdown endpoint)."""
import json, sys, os, re, html
sys.path.insert(0, os.path.dirname(__file__))
from lib import fetch, BASE, retrieved_at

outlet, root = sys.argv[1], sys.argv[2]
md = len(sys.argv) > 3 and sys.argv[3] == 'md'
SEW = re.compile(r'sewage|sewer|effluent|e-coli|ecoli|pump-?station|wastewater|waste-water|faecal|fecal|poo-|'
                 r'beach(es)?-(are-)?(closed|closure|shut|reopen)|clos(e|es|ed|ure)-beach|polluted|pollution|spill|toxic-river|river-of', re.I)
KZN = re.compile(r'durban|ethekwini|kzn|kwazulu|umgeni|umngeni|umhlanga|ballito|amanzimtoti|toti|isipingo|bluff|tongaat|'
                 r'umdloti|kwadukuza|south-coast|ugu|margate|scottburgh|umkomaas|pinetown|chatsworth|phoenix|verulam|'
                 r'umlazi|wentworth|umbilo|umhlatuzana|mngeni|zinkwazi|salt-rock|richards-bay|port-shepstone|uvongo|'
                 r'westville|hillcrest|kloof|umbogintwini|winklespruit|warner|beachwood|la-lucia|merebank|prospecton|'
                 r'mhlanga|mdloti|kingsburgh|pennington|ramsgate|shelly|hibberdene|blythedale|sheffield|zimbali|msunduzi|pietermaritzburg', re.I)
OTHER = re.compile(r'cape-town|joburg|johannesburg|tshwane|gauteng|vaal|hartbeespoort|eastern-cape|gqeberha|nelson-mandela|'
                   r'port-elizabeth|western-cape|free-state|limpopo|mpumalanga|north-west|emfuleni|bloemfontein|mangaung|'
                   r'east-london|buffalo-city|knysna|hermanus|mossel|pretoria|ekurhuleni|rustenburg|polokwane|mahikeng|'
                   r'kimberley|makhanda|stellenbosch|plett|london|uk-|thames|sydney|delhi|ganges|kenya|lagos|zimbabwe|harare|'
                   r'mozambique|namibia|brazil|india|usa|america|britain|england|scotland|wales|ireland|china|australia', re.I)
OUT = os.path.join(BASE, 'work', 'sitemap_articles.jsonl')
seen = set()
if os.path.exists(OUT):
    for l in open(OUT):
        seen.add(json.loads(l)['link'])
out = open(OUT, 'a')


def locs(url, depth=0):
    s, d, ct = fetch(url, delay=2)
    if s != 200:
        print('sitemap fail', s, url, flush=True)
        return []
    txt = d.decode('utf8', 'ignore')
    items = re.findall(r'<loc>\s*([^<\s]+)\s*</loc>', txt)
    items = [html.unescape(i) for i in items]
    if '<sitemapindex' in txt and depth < 2:
        allu = []
        for u in items:
            if re.search(r'(shop|author|section|category|tag|video|cartoon|crossword|page-sitemap)', u):
                continue
            allu += locs(u, depth + 1)
        return allu
    return items


urls = locs(root)
print(outlet, 'urls in sitemaps', len(urls), flush=True)
cand = []
for u in urls:
    slug = u.rstrip('/').split('/')[-1]
    if SEW.search(slug) and (KZN.search(slug) or not OTHER.search(slug)):
        cand.append(u)
print(outlet, 'candidates', len(cand), flush=True)
nk = 0
for u in cand:
    if u in seen:
        continue
    fu = u.rstrip('/') + '.md' if md else u
    s, d, ct = fetch(fu, delay=2.5)
    if s != 200:
        print('art fail', s, fu, flush=True)
        continue
    t = d.decode('utf8', 'ignore')
    if not md:
        title = re.search(r'(?is)<title>(.*?)</title>', t)
        title = html.unescape(title.group(1)).strip() if title else ''
        date = re.search(r'"datePublished"\s*:\s*"([^"]+)"', t) or re.search(r'article:published_time"\s*content="([^"]+)"', t)
        date = date.group(1) if date else None
        body = re.sub(r'(?is)<(script|style|nav|header|footer|aside)[^>]*>.*?</\1>', ' ', t)
        body = html.unescape(re.sub(r'\s+', ' ', re.sub(r'(?s)<[^>]+>', ' ', body)))
    else:
        title = re.search(r'(?m)^(?:title:\s*"?|# )(.+?)"?$', t)
        title = title.group(1).strip() if title else ''
        date = re.search(r'(?m)^(?:published|date|publishedAt|published_at)[^:]*:\s*"?([0-9T:\-+.Z ]{10,})', t)
        date = date.group(1).strip() if date else None
        if not date:
            m = re.search(r'/article/(\d{4}-\d\d-\d\d)-', u)
            date = m.group(1) if m else None
        body = t
    kzn = bool(KZN.search(body[:20000]))
    seen.add(u)
    nk += kzn
    out.write(json.dumps({'outlet': outlet, 'link': u, 'fetched_url': fu, 'date': date, 'title': title, 'kzn': kzn,
                          'content': body[:30000], 'retrieved_at': retrieved_at(fu)}) + '\n')
    out.flush()
print(outlet, 'fetched; kzn-mentioning', nk, flush=True)
