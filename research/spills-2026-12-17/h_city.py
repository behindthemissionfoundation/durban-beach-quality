"""eThekwini press statements/news: re-fetch the pages (found by earlier helper's crawl, psall/) that mention sewage terms."""
import json, sys, os, re, glob, html
sys.path.insert(0, os.path.dirname(__file__))
from lib import fetch, BASE, retrieved_at

KW = re.compile(r'sewage|sewer|pump ?station|wastewater|waste water|effluent|e\.? ?coli|beach(es)? (are |is |were |remain )?(temporarily )?clos|closed (to|for) swim|water quality', re.I)
OUT = os.path.join(BASE, 'work', 'city.jsonl')
out = open(OUT, 'w')


def body_text(s):
    s = re.sub(r'(?is)<(script|style|nav|header|footer)[^>]*>.*?</\1>', ' ', s)
    m = re.search(r'(?is)Date:\s*\d\d/\d\d/\d{4}(.*)', s)
    seg = m.group(1) if m else s
    t = re.sub(r'(?s)<[^>]+>', ' ', seg)
    t = html.unescape(re.sub(r'\s+', ' ', t)).strip()
    return t[:12000]


n = 0
for f in sorted(glob.glob('/tmp/claude-0/s/088910594330/scratchpad/spills/psall/*.html')):
    s0 = open(f, errors='ignore').read()
    if not KW.search(re.sub(r'(?s)<[^>]+>', ' ', s0)):
        continue
    kind, slug = os.path.basename(f)[:-5].split('__', 1)
    url = f'https://www.durban.gov.za/{kind}/{slug}'
    st, data, ct = fetch(url, delay=1.5)
    s = data.decode('utf8', 'ignore') if st == 200 else s0
    m = re.search(r'Date:\s*(\d\d)/(\d\d)/(\d{4})', s)
    date = f'{m.group(3)}-{m.group(1)}-{m.group(2)}' if m else None
    tm = re.search(r'(?is)<title>(.*?)</title>', s)
    title = html.unescape(tm.group(1)).split('|')[0].strip() if tm else slug
    txt = body_text(s)
    if not KW.search(txt):
        continue
    n += 1
    out.write(json.dumps({'outlet': 'eThekwini Municipality', 'kind': kind, 'link': url, 'date': date, 'title': title,
                          'content': txt, 'fetch_status': st, 'retrieved_at': retrieved_at(url)}) + '\n')
    out.flush()
print('city pages kept', n)
