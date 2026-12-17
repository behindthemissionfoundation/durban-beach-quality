"""Turn harvested documents (work/*.jsonl) into spills2/reports.jsonl (one line per public report)."""
import json, os, re, sys, html, hashlib, datetime, glob
from email.utils import parsedate_to_datetime
sys.path.insert(0, os.path.dirname(__file__))
from gazetteer import places, in_area, waterbodies, in_area_strict, strong_places, UPSTREAM
from lib import BASE

W = os.path.join(BASE, 'work')

# ---------- text helpers ----------
def clean(s):
    s = s or ''
    s = re.sub(r'(?is)<p[^>]*>\s*(?:<[^>]+>\s*)*(?:ALSO\s+READ|READ\s+MORE|READ\s+ALSO|RELATED|LISTEN|WATCH\s+NOW|Follow\s+us)[^\n]*?</p>', ' ', s)
    s = re.sub(r'(?is)<(script|style|figure|figcaption)[^>]*>.*?</\1>', ' ', s)
    s = re.sub(r'(?i)<br\s*/?>|</p>|</h\d>|</li>', '\n', s)
    s = re.sub(r'(?s)<[^>]+>', ' ', s)
    s = html.unescape(s)
    s = re.sub(r'[ \t\r\f\v\xa0]+', ' ', s)
    s = re.sub(r'\n\s*', '\n', s)
    return s.strip()


def sentences(t):
    out = []
    for para in t.split('\n'):
        for s in re.split(r'(?<=[.!?])\s+(?=[A-Z0-9"“‘\'])', para):
            s = s.strip()
            if len(s) > 25 and not re.match(r'(?i)(also read|read more|read also|related|listen|subscribe|follow us|join our|for more)', s):
                out.append(s)
    return out

# ---------- event vocabulary ----------
SEW = r'(?:raw\s+|untreated\s+|partially\s+treated\s+)?(?:sewage|sewer(?:age)?|effluent|faecal|fecal|wastewater|waste\s+water|human\s+waste|excrement|faeces|feces)'
P_SPILL = re.compile(SEW + r'[^.]{0,80}?(?:spill|spillage|leak|overflow|flow(?:s|ing|ed)?\s+(?:into|onto|down|through|in)|pour|gush|seep|discharg|run(?:s|ning)?\s+(?:into|down|through|in)|burst|block|surg|flood|pollut|contaminat|dump|stream)'
                     r'|(?:spill|spillage|leak|overflow|burst|blocked|blockage)[^.]{0,40}?' + SEW
                     + r'|' + SEW + r'\s+(?:spill|spillage|leak|overflow|crisis|problem|pollution|contamination|seepage)', re.I)
P_PUMP = re.compile(r'pump\s*-?\s*stations?|pumpstations?|pumping\s+stations?|lift\s+stations?', re.I)
P_PUMP_FAIL = re.compile(r'(?:pump\s*-?\s*stations?|pumpstations?|pumping\s+stations?)[^.]{0,120}?(?:fail|vandal|stolen|theft|broke|break|down|not\s+working|power\s+(?:failure|outage|cut)|load.?shedding|overflow|flood|damag|out\s+of\s+(?:service|order)|malfunction|trip|collaps|tamper|cable)'
                         r'|(?:fail|vandal|stolen|theft|damag|malfunction|power\s+(?:failure|outage))[^.]{0,80}?(?:pump\s*-?\s*stations?|pumpstations?|pumping\s+stations?)', re.I)
P_WWTW = re.compile(r'(?:wastewater|waste\s+water|sewage|sewerage)\s+(?:treatment\s+)?(?:works|plant|facility)|WWTW|treatment\s+works', re.I)
P_WWTW_FAIL = re.compile(r'(?:(?:wastewater|waste\s+water|sewage|sewerage)\s+(?:treatment\s+)?(?:works|plant)|WWTW|treatment\s+works)[^.]{0,140}?(?:fail|non-?compli|not\s+function|dysfunction|discharg|spill|overflow|broke|damag|collaps|untreated|pollut|bypass|offline|out\s+of\s+(?:service|action))', re.I)
P_CLOSE = re.compile(r'beach(?:es)?[^.]{0,60}?(?:(?:were|was|are|is|been|remain|remains|temporarily|have\s+been|had\s+been)\s+(?:temporarily\s+|officially\s+|now\s+)?(?:closed|shut)|clos(?:ure|ures|ing))'
                     r'|(?:closed|closure\s+of|closes?|shut)\s+(?:the\s+)?(?:\w+\s+){0,3}beach(?:es)?|no[- ]swimming|swimming\s+(?:is\s+)?(?:prohibited|banned|not\s+(?:allowed|permitted|advised))|(?:avoid|refrain\s+from)\s+(?:swimming|contact)|unsafe\s+for\s+swimming|not\s+safe\s+(?:for|to)\s+swim|beach(?:es)?[^.]{0,40}reopen', re.I)
P_ECOLI = re.compile(r'e\.?\s?coli|enterococc|faecal\s+coliform|bacteria\s+levels|bacterial\s+(?:count|level)|water\s+quality', re.I)
P_RIVER = re.compile(r'(?:river|estuary|lagoon|stream|canal|harbour|bay|wetland|dam)[^.]{0,80}?(?:pollut|contaminat|fish\s+kill|dead\s+fish|foam|discolou|stink|stench|smell|black\s+water|brown\s+water)'
                     r'|(?:pollut|contaminat|fish\s+kill|dead\s+fish|discolou)[^.]{0,60}?(?:river|estuary|lagoon|stream|canal|harbour)', re.I)
P_ANY = re.compile(r'sewage|sewer|effluent|faecal|fecal|faeces|feces|\bpoo\b|bacteri|contaminat|wastewater|waste\s+water|e\.?\s?coli|treatment\s+works|WWTW|water\s+quality|pollut', re.I)
RESOLVED = re.compile(r'\b(?:has|have|had|was|were)\s+been\s+(?:repaired|fixed|resolved|restored|cleared|unblocked|stopped|contained|reopened|re-opened)|\b(?:reopened|re-opened|repairs\s+(?:were|have\s+been)\s+completed|back\s+in\s+operation|fully\s+functional\s+again|now\s+open|lifted)', re.I)
ONGOING = re.compile(r'\b(?:ongoing|continues?\s+to|continuing|still\s+(?:flowing|spilling|leaking|closed|running|pouring)|remain(?:s|ed)?\s+closed|for\s+(?:weeks|months|years|days)|persist|recurring|again)\b', re.I)
SPEECH = re.compile(r'\b(?:said|says|told|added|according\s+to|claimed|alleged)\b|[“”"]', re.I)
OFFICIAL = re.compile(r'municipalit|city|spokes|department|councillor|mayor|official|metro|ethekwini|minister|MEC|DWS|DFFE|EDTEA|statement|lifeguard|authority', re.I)
GENERIC = re.compile(r'manifesto|candidate|ward councillor candidate|budget speech|IDP|election|voting|vote for|recipe|horoscope', re.I)


def score_sentence(s):
    sc = 0
    types = []
    if P_SPILL.search(s): sc += 3; types.append('spill')
    sewctx = re.search(r'sewage|sewer|wastewater|waste\s+water|effluent|overflow|spill|outflow|outfall|discharg', s, re.I)
    if P_PUMP_FAIL.search(s) and sewctx: sc += 3; types.append('pump_station_failure')
    elif P_PUMP.search(s) and sewctx: sc += 1; types.append('pump_station_failure')
    if P_WWTW_FAIL.search(s): sc += 2; types.append('wwtw_failure')
    if P_CLOSE.search(s) and (P_ECOLI.search(s) or re.search(r'sewage|sewer|pollut|contamin|water\s+quality|bacteria|spill', s, re.I)): sc += 3; types.append('beach_closure')
    elif P_CLOSE.search(s): sc += 1; types.append('beach_closure')
    if P_RIVER.search(s): sc += 1; types.append('river_pollution')
    if P_ECOLI.search(s) and re.search(r'beach|river|sea|estuary|lagoon|swim', s, re.I): sc += 1; types.append('other')
    if re.search(r'\boverflow', s, re.I) and re.search(r'sewage|sewer|manhole|pump', s, re.I):
        types.insert(0, 'overflow')
    return sc, types

# ---------- dates ----------
MONTHS = {m: i for i, m in enumerate(['january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september',
                                      'october', 'november', 'december'], 1)}
MON_ABBR = {k[:3]: v for k, v in MONTHS.items()}
WD = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
P_DATE1 = re.compile(r'\b(\d{1,2})(?:st|nd|rd|th)?\s+(January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)\.?(?:,?\s+(\d{4}))?\b', re.I)
P_DATE2 = re.compile(r'\b(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2})(?:st|nd|rd|th)?(?:,?\s+(\d{4}))?\b', re.I)
P_REL = re.compile(r'\b(yesterday|this\s+morning|today|last\s+night|on\s+(?:last\s+)?(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)|(?:last|this\s+past)\s+(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)|over\s+the\s+weekend|last\s+weekend)\b', re.I)


def mk(y, m, d):
    try:
        return datetime.date(y, m, d)
    except ValueError:
        return None


def find_event_date(text, pub):
    """text: event-relevant sentences joined; pub: date. Returns (iso or None, phrase)."""
    if not pub:
        return None, None
    best = None
    for m in P_DATE1.finditer(text):
        mon = m.group(2).lower()
        mo = MONTHS.get(mon) or MON_ABBR.get(mon[:3])
        y = int(m.group(3)) if m.group(3) else pub.year
        d = mk(y, mo, int(m.group(1)))
        if d and not m.group(3) and d > pub + datetime.timedelta(days=3):
            d = mk(y - 1, mo, int(m.group(1)))
        if d and (pub - datetime.timedelta(days=60)) <= d <= pub + datetime.timedelta(days=1):
            best = best or (d, m.group(0))
    for m in P_DATE2.finditer(text):
        mo = MONTHS[m.group(1).lower()]
        y = int(m.group(3)) if m.group(3) else pub.year
        d = mk(y, mo, int(m.group(2)))
        if d and not m.group(3) and d > pub + datetime.timedelta(days=3):
            d = mk(y - 1, mo, int(m.group(2)))
        if d and (pub - datetime.timedelta(days=60)) <= d <= pub + datetime.timedelta(days=1):
            best = best or (d, m.group(0))
    if best:
        return best[0].isoformat(), best[1]
    m = P_REL.search(text)
    if m:
        p = m.group(0).lower()
        if 'yesterday' in p or 'last night' in p:
            d = pub - datetime.timedelta(days=1)
        elif 'today' in p or 'this morning' in p:
            d = pub
        elif 'weekend' in p:
            k = (pub.weekday() - 5) % 7
            d = pub - datetime.timedelta(days=k if k else 7)
        else:
            wd = WD.index((m.group(2) or m.group(3)).lower())
            k = (pub.weekday() - wd) % 7
            d = pub - datetime.timedelta(days=k if k else 7)
        return d.isoformat(), m.group(0)
    return None, None


def parse_pub(s):
    if not s:
        return None
    try:
        return datetime.date.fromisoformat(s[:10])
    except Exception:
        pass
    try:
        return parsedate_to_datetime(s).date()
    except Exception:
        return None

# ---------- outlets ----------
SRC_TYPE = {
    'berea-mail': ('news', 'Berea Mail (Caxton)'), 'highway-mail': ('news', 'Highway Mail (Caxton)'),
    'north-coast-courier': ('news', 'North Coast Courier (Caxton)'), 'north-glen-news': ('news', 'Northglen News (Caxton)'),
    'south-coast-herald': ('news', 'South Coast Herald (Caxton)'), 'south-coast-sun': ('news', 'South Coast Sun (Caxton)'),
    'southlands-sun': ('news', 'Southlands Sun (Caxton)'), 'citizen.co.za': ('news', 'The Citizen'),
    'the-witness': ('news', 'The Witness'), 'rising-sun-newspapers': ('news', 'Rising Sun Newspapers'),
    'groundwork': ('community', 'groundWork'), 'wessa': ('community', 'WESSA'), 'actionsa': ('party', 'ActionSA'),
    'da-party': ('party', 'Democratic Alliance'), 'umngeni-uthukela-water': ('other', 'uMngeni-uThukela Water'),
    'ugu-district-municipality': ('city', 'Ugu District Municipality'), 'groundup': ('news', 'GroundUp'),
    'sanews': ('news', 'SAnews (GCIS)'), 'daily-maverick': ('news', 'Daily Maverick'),
    'east-coast-radio': ('news', 'East Coast Radio'), 'wavescape': ('community', 'Wavescape'),
    'eThekwini Municipality': ('city', 'eThekwini Municipality'),
    'kzn-legislature': ('parliament', 'KZN Provincial Legislature'), 'sdcea': ('community', 'South Durban Community Environmental Alliance'),
}
PARTY_NAMES = re.compile(r'\b(?:DA|Democratic Alliance|ActionSA|IFP|EFF|ANC|MK Party|uMkhonto weSizwe|Freedom Front|FF Plus|ACDP|ATM|NFP|Patriotic Alliance|Al Jama-ah|Minority Front|Abantu|BOSA|Rise Mzansi)\b')
LOCAL_OUTLETS = re.compile(r'Berea Mail|Highway Mail|North Coast Courier|Northglen|South Coast Herald|South Coast Sun|Southlands Sun|'
                           r'Rising Sun|Witness|IOL|Daily News|Mercury|Independent on Saturday|Post|Isolezwe|East Coast Radio|'
                           r'ECR|Gagasi|Ilanga|Zululand Observer|Ballito|Umhlanga|Durban|KZN|eThekwini|Tabletalk|Ugu|uMhlanga', re.I)


OTHERPLACE = re.compile(r'Cape Town|Joburg|Johannesburg|Tshwane|Gauteng|Vaal|Hartbeespoort|Eastern Cape|Gqeberha|Nelson Mandela Bay|Western Cape|Free State|Limpopo|Mpumalanga Province|North West|Emfuleni|Bloemfontein|Knysna|Hermanus|Pretoria|Ekurhuleni|Rustenburg|Polokwane|Kimberley|Makhanda|East London|Buffalo City|Msunduzi|Pietermaritzburg|Maritzburg|Hammanskraal|Mossel Bay|Graaff-Reinet|Kariega|Komani|Mthatha|Newcastle|Ladysmith|Richards Bay|Howick|Hilton|Mooi River|Estcourt|Vryheid|Ulundi|Empangeni|uMhlathuze|Mandeni|\\bUK\\b|Thames|England|Sydney|Mumbai', re.I)


ROLE = re.compile(r'(?:councillor|cllr|mayor|spokesperson|spokesman|spokeswoman|minister|MEC|manager|director|head|chairperson|chair|official|MP|MPL|CEO|deputy|commissioner|judge|justice|premier|president|leader)\.?[,\s]*$', re.I)
NONNAME = re.compile(r'^(?:The|This|That|These|Those|A|An|On|In|At|By|For|From|With|And|But|Or|If|When|While|After|Before|Since|During|According|Residents?|Municipality|City|Council|Water|Sanitation|Department|Durban|North|South|East|West|Beach|River|Road|Street|Drive|Avenue|Park|Estate|Mail|News|Sun|Herald|Courier|Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday|January|February|March|April|May|June|July|August|September|October|November|December|Blue|Flag|Lagoon|Main|Golden|Mile|Sea|Outfall|Works|Treatment|Pump|Station|Harbour|Port|Point|Bay|Rock|Rocks|Ridge|Hill|Hills|Valley|Lake|Canal|Estuary|National|Provincial|Metro|Police|Sharks|Board|Surf|Lifesaving|Club|Ratepayers|Association|Conservancy|Alliance|Forum|Trust|Foundation|Group|Party|Democratic|African|Congress|Inkatha|Freedom|Front|Economic|Fighters|ActionSA|Green|Drop|Scorpions|Talbot|Laboratories|Adopt|Wastewater|Ward|Pipeline|Doonside|Toti|Amanzimtoti|Umhlanga|Ballito|Isipingo|Bluff|Westville|Pinetown|Glenwood|Umbilo|Umgeni|Mngeni|KwaZulu|Natal|Ugu|Ethekwini|EThekwini|Prince|Mhlangana|Mahatma|Gandhi|Margaret|Mncadi|Kennedy|Ohlanga|Kingsburgh|Northern|Central|Southern|High|Court|Supreme|Constitutional|Human|Rights|Commission|Public|Protector|Auditor|General|Executive|Committee|Mayoral|Exco|Mpac|Upl|Transnet|Sapref|Engen|Old|New|Mount|Mt|St|Saint)$')
_NAME = re.compile(r"\b([A-Z][a-z]+(?:-[A-Z][a-z]+)?)\s+((?:(?:van|de|du|der|le)\s+)?[A-Z][a-z]+(?:-[A-Z][a-z]+)?)\b")


def likely_names(s):
    out = []
    for m in _NAME.finditer(s):
        a, b = m.group(1), m.group(2).split()[-1]
        if NONNAME.match(a) or NONNAME.match(b):
            continue
        if places(m.group(0)):
            continue
        pre = s[max(0, m.start() - 40):m.start()]
        out.append((m.start(), m.end(), bool(ROLE.search(pre))))
    return out


def redact(s):
    for a, b, official in sorted(likely_names(s), reverse=True):
        if not official:
            s = s[:a] + '[name removed]' + s[b:]
    return s


def norm_title(t):
    return re.sub(r'[^a-z0-9]+', ' ', (t or '').lower()).strip()


reports = []


def add(src_type, outlet, url, pub, title, text, retrieved, require_area=True, title_only=False, extra=None, strict=False, local=False):
    title = clean(title)
    text = clean(text)
    full = title + '\n' + text
    if GENERIC.search(title):
        return False
    if OTHERPLACE.search(title) and not in_area_strict(title):
        return False
    if not P_ANY.search(full):
        return False
    if require_area and not (in_area(full[:25000]) or (local and places(full[:25000]))):
        return False
    tsc, ttypes = score_sentence(title)
    if tsc == 0 and re.search(r'e\.?\s?coli|faeces|feces|water[- ]quality', title, re.I):
        tsc, ttypes = 1, ['beach_closure'] if re.search(r'beach', title, re.I) else ['other']
    if tsc <= 1 and re.search(r'beach(?:es)?\b.*\b(?:clos|shut)', title, re.I) and re.search(r'e\.?\s?coli|sewage|faec|faeces|pollut|contamin|water quality|bacteri|spill', full[:6000], re.I):
        tsc, ttypes = 3, ['beach_closure']
    sents = sentences(text) if not title_only else []
    scored = []
    for i, s in enumerate(sents[:300]):
        sc, ty = score_sentence(s)
        if sc > 0:
            scored.append((sc, i, s, ty))
    if strict:
        # keep only sentences naming an unambiguous in-area place, or title in-area
        title_in = in_area_strict(title)
        if not title_in:
            scored = [x for x in scored if in_area_strict(x[2])]
            if not scored:
                return False
        sp = strong_places(full[:25000])
        if UPSTREAM.search(full[:25000]) and not title_in and len(sp) < 2:
            return False
    pubd0 = parse_pub(pub)
    if not pubd0 or pubd0.year < 2015:
        return False
    strong = [x for x in scored if x[0] >= 3]
    if title_only:
        if tsc < 1 and not re.search(r'sewage|sewer|effluent|faecal|fecal|e\.?\s?coli|wastewater|poo\b|polluted|pollution', title, re.I):
            return False
    else:
        tkw = re.search(r'sewage|sewer|effluent|faecal|fecal|e\.?\s?coli|wastewater|pump\s*-?\s*station|beach(?:es)?\b.*\b(?:clos|reopen|re-open|shut)|water[- ]quality|pollut|stink|spill|contaminat', title, re.I)
        if not ((tsc >= 1 or tkw) and scored) and len(strong) < 2 and not (strong and strong[0][1] < 6) and tsc < 3 and not (local and tkw and re.search(r'sewage|sewer|e\.?\s?coli|effluent|faec', title, re.I)):
            return False
    # pick quote: best scoring, early, prefer non-speech or official speech, must be in-area if possible
    def qkey(x):
        sc, i, s, ty = x
        pen = 0
        if SPEECH.search(s) and not OFFICIAL.search(s):
            pen += 3
        if places(s):
            pen -= 1
        if any(not o for _, _, o in likely_names(s)):
            pen += 2
        return (-(sc - pen), i)
    quote = None
    qtypes = []
    if scored:
        best = sorted(scored, key=qkey)[0]
        quote, qtypes = best[2], best[3]
    if not quote:
        quote = title
        qtypes = ttypes
    if src_type not in ('city', 'parliament'):
        quote = redact(quote)
    if len(quote) > 300:
        q = quote[:300]
        quote = q[:q.rfind(' ')] + ' …' if ' ' in q else q
    types = ttypes + qtypes + [t for x in sorted(scored, key=qkey)[:5] for t in x[3]]
    order = ['spill', 'overflow', 'pump_station_failure', 'wwtw_failure', 'beach_closure', 'river_pollution', 'other']
    et = 'other'
    if types:
        from collections import Counter
        c = Counter(types)
        # title/quote types dominate
        prim = ttypes or qtypes
        prim = [t for t in prim if t != 'other'] or [t for t in types if t != 'other'] or prim
        if prim:
            et = sorted(prim, key=lambda t: (-c[t], order.index(t)))[0]
        else:
            et = sorted(c, key=lambda t: (-c[t], order.index(t)))[0]
    if 'overflow' in (ttypes + qtypes) and et == 'spill':
        et = 'overflow'
    pubd = parse_pub(pub)
    ev_text = ' '.join([title] + [x[2] for x in sorted(scored, key=lambda x: x[1])[:6]])
    ed, edt = find_event_date(ev_text, pubd)
    loc_src = title + ' ' + ' '.join(x[2] for x in sorted(scored, key=qkey)[:3])
    pl = places(loc_src) or places(full[:5000])[:6]
    wb = waterbodies(loc_src) or waterbodies(full[:5000])[:4]
    st_text = ' '.join([title] + [x[2] for x in scored[:15]])
    status = 'resolved' if RESOLVED.search(st_text) else ('ongoing' if ONGOING.search(st_text) else 'unknown')
    st = src_type
    if st == 'news' and outlet in ('The Witness',) and False:
        pass
    rid = hashlib.sha1(url.encode()).hexdigest()[:12]
    rec = {'id': rid, 'source_type': st, 'outlet': outlet, 'url': url, 'published': pubd.isoformat() if pubd else None,
           'title': title, 'quote': quote, 'event_date': ed, 'event_date_text': edt,
           'place_text': '; '.join(pl[:6]) if pl else None, 'waterbody': '; '.join(wb[:4]) if wb else None,
           'event_type': et, 'status': status, 'retrieved_at': retrieved}
    if extra:
        rec.update(extra)
    reports.append(rec)
    return True


def load(fn):
    p = os.path.join(W, fn)
    if not os.path.exists(p):
        return []
    out = []
    for l in open(p):
        try:
            out.append(json.loads(l))
        except Exception:
            pass
    return out


stats = {}
def bump(k, ok):
    a = stats.setdefault(k, [0, 0]); a[0] += 1; a[1] += bool(ok)

# Citizen + WP
for d in load('citizen_posts.jsonl') + load('wp_posts.jsonl'):
    st, outlet = SRC_TYPE.get(d['outlet'], ('news', d['outlet']))
    strict = d['outlet'] in ('citizen.co.za', 'the-witness', 'groundwork', 'wessa', 'actionsa', 'umngeni-uthukela-water', 'network-news', 'kzn-legislature')
    local = d['outlet'] in ('berea-mail', 'highway-mail', 'north-coast-courier', 'north-glen-news', 'south-coast-herald', 'south-coast-sun', 'southlands-sun', 'rising-sun-newspapers', 'sdcea', 'ugu-district-municipality')
    ok = add(st, outlet, d['link'], d['date'], d['title'], d.get('content') or d.get('excerpt'), d['retrieved_at'], strict=strict, local=local)
    bump(outlet, ok)
# city
for d in load('city.jsonl'):
    d['content'] = re.sub(r'^\s*Share\s+', '', d['content'])
    d['content'] = re.sub(r'^(?:\|\s*By\s*\{[^}]*\}\s*Share\s+)', '', d['content'])
    d['content'] = re.sub(r'(?:ETHEKWINI|eThekwini)\s+NEWSFLASH\s+(?:FOR\s+IMMEDIATE\s+RELEASE|PUBLIC\s+NOTICE|MEDIA\s+ADVISORY)?\s*[A-Z0-9 ,\'’:\-&]+?\s(?=[A-Z][a-z])', '', d['content'])
    d['content'] = re.split(r'\bLog In Remember me\b', d['content'])[0]
    t = d['title']
    if not t or 'corporate website' in t.lower():
        t = d['link'].rstrip('/').split('/')[-1].replace('-', ' ').capitalize()
    ok = add('city', 'eThekwini Municipality', d['link'], d['date'], t, d['content'], d['retrieved_at'])
    bump('eThekwini Municipality', ok)
# sitemap articles: dates from the sitemaps themselves when the page lacks one
import csv as _csv
SMDATE = {}
for row in _csv.DictReader(open(os.path.join(BASE, 'raw', 'index.csv'))):
    if re.search(r'(ecr\.co\.za|da\.org\.za)/.*\.xml', row['url']):
        try:
            x = open(os.path.join(BASE, 'raw', row['sha256']), errors='ignore').read()
        except Exception:
            continue
        for m in re.finditer(r'<url>(.*?)</url>', x, re.S):
            u = re.search(r'<loc>\s*([^<\s]+)', m.group(1))
            dd = re.search(r'<news:publication_date>\s*([0-9T:\-+.Z]+)|<lastmod>\s*([0-9T:\-+.Z]+)', m.group(1))
            if u and dd:
                SMDATE[html.unescape(u.group(1))] = dd.group(1) or dd.group(2)
for d in load('sitemap_articles.jsonl'):
    if not d.get('date'):
        d['date'] = SMDATE.get(d['link'])
    st, outlet = SRC_TYPE.get(d['outlet'], ('news', d['outlet']))
    c = d['content']
    cut = [c.find(k) for k in ('Write a letter in response', 'Most popular', 'Related articles', 'Support independent journalism',
                               'You may also be interested in', 'More from', 'Read more about', 'Trending', 'Comments - share your knowledge')
           if c.find(k) > 300]
    if cut:
        c = c[:min(cut)]
    m = re.search(r'Skip to main content.*?Add GroundUp on Google', c)
    if m:
        c = c[m.end():]
    d['content'] = c
    ok = add(st, outlet, d['link'], d['date'], d['title'], d['content'], d['retrieved_at'], strict=d['outlet'] not in ('east-coast-radio', 'wavescape'))
    bump(outlet, ok)
# PMG
for d in load('pmg.jsonl'):
    f = d.get('full') or {}
    parts = []
    for k in ('title', 'intro', 'question', 'answer', 'summary', 'body'):
        if isinstance(f.get(k), str):
            parts.append(f[k])
    if isinstance(f.get('events'), list):
        pass
    txt = '\n'.join(parts)
    if not txt and d.get('highlight'):
        txt = ' '.join(sum(d['highlight'].values(), []))
    url = d.get('url') or f.get('url') or d.get('api_url')
    if url and 'api.pmg.org.za/committee-question/' in url:
        url = 'https://pmg.org.za/committee-question/' + url.rstrip('/').split('/')[-1] + '/'
    elif url and 'api.pmg.org.za/committee-meeting/' in url:
        url = 'https://pmg.org.za/committee-meeting/' + url.rstrip('/').split('/')[-1] + '/'
    title = d.get('title') or f.get('title') or ('Written question ' + str(f.get('written_number') or f.get('question_number') or ''))
    # restrict to in-area sentences only for parliament: require strong place
    ok = add('parliament', 'Parliament (via PMG)', url, d.get('date') or f.get('date'), title, txt, d['retrieved_at'], strict=True)
    bump('PMG', ok)
for d in load('other.jsonl'):
    ok = add(d['source_type'], d['outlet'], d['link'], d['date'], d['title'], d['content'], d['retrieved_at'])
    bump(d['outlet'], ok)
# Google News (title-only metadata)
OTHERPLACE = re.compile(r'Cape Town|Joburg|Johannesburg|Tshwane|Gauteng|Vaal|Hartbeespoort|Eastern Cape|Gqeberha|Nelson Mandela Bay|Western Cape|Free State|Limpopo|Mpumalanga|North West|Emfuleni|Bloemfontein|Knysna|Hermanus|Pretoria|Ekurhuleni|Rustenburg|Polokwane|Kimberley|Makhanda|East London|Buffalo City|Msunduzi|Pietermaritzburg|Hammanskraal|Mossel Bay|UK|Thames|England|Sydney|Mumbai', re.I)
gn_seen = set()
for d in load('gnews.jsonl'):
    t = d.get('title') or ''
    src = d.get('source') or ''
    tt = re.sub(r'\s+-\s+' + re.escape(src) + r'$', '', t) if src else t
    if OTHERPLACE.search(tt) and not re.search(r'Durban|eThekwini|KZN|KwaZulu', tt):
        bump('GoogleNews:' + src, False); continue
    if not (in_area_strict(tt) or re.search(r'Durban|eThekwini', tt) or (re.search(r'Berea Mail|Highway Mail|North Coast Courier|Northglen|South Coast Herald|South Coast Sun|Southlands Sun|Rising Sun|East Coast Radio|ECR|Gagasi', src, re.I) and not OTHERPLACE.search(tt))):
        bump('GoogleNews:' + src, False); continue
    key = (norm_title(tt), src.lower())
    if key in gn_seen:
        continue
    gn_seen.add(key)
    ok = add('news', src + ' (via Google News)', d['link'], d.get('pubDate'), tt, '', d['retrieved_at'],
             require_area=False, title_only=True, extra={'source_url': d.get('source_url')})
    bump('GoogleNews:' + src, ok)

# ---------- party tagging for party-authored press releases republished elsewhere ----------
for r in reports:
    if r['source_type'] == 'news' and re.match(r'^(?:DA|ActionSA|IFP|EFF|MK|ANC)\b', r['title'] or ''):
        r['party_mentioned_in_title'] = True

# ---------- dedupe exact URLs; drop Google News items that duplicate a fetched article title ----------
by_url = {}
for r in reports:
    u = r['url'].split('?')[0].rstrip('/') if 'news.google.com' not in r['url'] else r['url']
    if u in by_url:
        continue
    by_url[u] = r
final = list(by_url.values())
full_titles = {norm_title(r['title']) for r in final if 'Google News' not in r['outlet']}
final = [r for r in final if not ('Google News' in r['outlet'] and norm_title(r['title']) in full_titles)]
final.sort(key=lambda r: (r['published'] or '', r['outlet']))
with open(os.path.join(BASE, 'reports.jsonl'), 'w') as f:
    for r in final:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
json.dump(stats, open(os.path.join(W, 'extract_stats.json'), 'w'), indent=1)
print('reports', len(final))
