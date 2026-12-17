"""Build data/samples.csv from the saved municipal web pages and PDFs in data/raw.

Also adds readings printed by Talbot (an independent laboratory) and by news sites, from
data/raw/secondary/readings.csv. `lab` says who took the sample: city or talbot.

One row per laboratory, beach, indicator and sampling date. Results below detection keep their "<"
in `value_raw`; `value` then holds the detection limit and `censored` is True.

Run: python -m sts.samples
"""
import datetime as dt
import json
import re

import pandas as pd
import pdfplumber

from sts import ROOT

RAW = ROOT / 'data' / 'raw'
OUT = ROOT / 'data' / 'samples.csv'
BEACHES = ROOT / 'data' / 'beaches.csv'

# Name on the PDF sheet -> name on beachwater.durban.gov.za.
PDF_NAMES = {
    'WESTBROOK': 'Westbrook', 'UMDLOTI MAIN': 'Umdloti Main', 'UMHLANGA MAIN': 'Umhlanga Rocks Main',
    'BRONZE BEACH': 'Umhlanga Rocks Bronze', 'WEDGE': 'Wedge', 'WEDGE BEACH': 'Wedge',
    'POINT': 'Point', 'POINT BEACH': 'Point', 'USHAKA': 'UShaka', 'USHAKA BEACH': 'UShaka', 'ADDINGTON': 'Addington',
    'ADDINGTON BEACH': 'Addington', 'SOUTH BEACH': 'South', 'NORTH BEACH': 'North',
    'BAY OF PLENTY': 'Bay Of Plenty', 'BATTERY BEACH': 'Battery', 'COUNTRY CLUB': 'Country Club',
    'THEKWINI BEACH': 'Thekwini', 'LAGUNA BEACH': 'Laguna', 'TOTI MAIN': 'Amanzimtoti Main',
    'TOTI MAIN BEACH': 'Amanzimtoti Main', 'ANSTEYS': 'Ansteys', "ANSTEY'S BEACH": 'Ansteys',
    'ANSTEYS BEACH': 'Ansteys', 'BRIGHTON': 'Brighton', 'BRIGHTON BEACH': 'Brighton', 'UMGABABA': 'Umgababa',
    'DOONSIDE BEACH': 'Doonside', 'DOONSIDE': 'Doonside', 'WINKLESPRUIT': 'Winklespruit Beach',
    'KARRIDENE BEACH': 'Karridene', 'KARRIDENE': 'Karridene', 'PIPELINE': 'Amanzimtoti Pipeline',
    'PIPELINE BEACH': 'Amanzimtoti Pipeline', 'REUNION': 'Reunion', 'REUNION BEACH': 'Reunion',
}
RENAMED = {'Winkelspruit': 'Winklespruit Beach'}      # the municipal page changed its spelling
# 'Warner-Baggies' always repeats the Warner result, so it is one sample listed twice.
REPEATS = {'Warner-Baggies'}
# Name in data/raw/secondary/readings.csv -> name on beachwater.durban.gov.za. Names not listed are left out:
# beaches outside eThekwini, and places that cannot be matched to one municipal beach.
SECONDARY = RAW / 'secondary' / 'readings.csv'
SECONDARY_NAMES = {
    'Point Beach': 'Point', 'Point': 'Point', 'uShaka Beach': 'UShaka', 'uShaka': 'UShaka', 'Addington': 'Addington',
    'South Beach': 'South', 'North Beach': 'North', 'Battery Beach': 'Battery', 'Country Club Beach': 'Country Club',
    'Country Club': 'Country Club', 'Wedge': 'Wedge', 'Bay of Plenty': 'Bay Of Plenty', 'Thekwini Beach': 'Thekwini',
    'Laguna Beach': 'Laguna', 'Sun Coast': 'Dunes - Suncoast', 'Westbrook': 'Westbrook', 'Westbrook Beach': 'Westbrook',
    'Westbrook Main Beach': 'Westbrook', 'Umdloti Main': 'Umdloti Main', 'Umdloti Beach': 'Umdloti Main',
    'Umdloti South': 'Umdloti South', 'Umdloti Tidal Area': 'Umdloti Tidal Area', 'La Mercy': 'La Mercy',
    'Umhlanga Main': 'Umhlanga Rocks Main', 'Umhlanga Main Beach': 'Umhlanga Rocks Main',
    'Umhlanga Beach': 'Umhlanga Rocks Main', 'Bronze Beach': 'Umhlanga Rocks Bronze',
    'Umhlanga Bronze Beach': 'Umhlanga Rocks Bronze', 'Umhlanga Rocks Bronze': 'Umhlanga Rocks Bronze',
    "Granny's Pool": 'Umhlanga Rocks Grannys Pool', 'Umhlanga Lighthouse': 'Umhlanga Rocks Lighthouse',
    'Ansteys': 'Ansteys', 'Brighton': 'Brighton', 'Reunion': 'Reunion', 'Umlaas': 'Umlaas', 'Umgababa': 'Umgababa',
    'Toti Main': 'Amanzimtoti Main', 'Pipeline': 'Amanzimtoti Pipeline', 'Doonside Beach': 'Doonside',
    'Warner Beach': 'Warner', 'Winklespruit': 'Winklespruit Beach', 'Karridene Beach': 'Karridene', 'Umkomaas': 'Umkomaas',
}
LABS = {'Talbot': 'talbot', 'eThekwini Municipality': 'city'}
INDICATORS = {'E.coli': 'ecoli', 'Enterococcus': 'enterococcus'}
PDF_ROW = re.compile(r'(\d{1,2}/\d{1,2}/\d{4})\s+(?:([A-Z][A-Z’\' ]*?)\s+)?([<>]?\s?\d[\d ]*)\s+(OPEN|CLOSED)')
MAX_AGE_DAYS = 45   # a date more than this long before publication is suspect


def parse_value(raw):
    """'<10' -> (10.0, True). '>2419' -> (2419.0, False): at least that much."""
    raw = re.sub(r'\s', '', str(raw))
    return float(raw.lstrip('<>')), raw.startswith('<')


def resolve_pdf_date(raw, published):
    """Sheets mix day-first and month-first dates. Return (date, how it was decided).

    Keep readings not later than publication; if both fit, take the one nearest to it.
    """
    a, b, y = (int(x) for x in raw.split('/'))
    options = {}
    for day, month, how in ((a, b, 'day-first'), (b, a, 'month-first')):
        try:
            options.setdefault(dt.date(y, month, day), how)
        except ValueError:
            pass
    options = {d: h for d, h in options.items() if d <= published}
    if not options:
        return None, 'no valid date'
    best = max(options)
    if (published - best).days > MAX_AGE_DAYS:
        return best, 'old: ' + options[best]
    return best, options[best]


def embedded_beaches(html):
    start = html.index('currentBeaches = ') + len('currentBeaches = ')
    return json.JSONDecoder().raw_decode(html[start:])[0]


def from_site(html, published, source):
    rows = []
    for b in embedded_beaches(html):
        name = b['BeachName'].strip()
        if name in REPEATS:
            continue
        for q in b['BeachQuality']:
            if q['TestType'] not in INDICATORS or not str(q['TestQuantity']).strip():
                continue
            rows.append(dict(sample_date=dt.datetime.strptime(q['TestDate'], '%Y/%m/%d').date(),
                             beach=RENAMED.get(name, name), indicator=INDICATORS[q['TestType']],
                             value_raw=str(q['TestQuantity']).strip(), published=published, source=source,
                             date_note='', status=''))
    return rows


def pdf_text(path):
    with pdfplumber.open(path) as pdf:
        return '\n'.join(p.extract_text() or '' for p in pdf.pages)


def join_wrapped_names(text):
    """A long name is printed above and below its row ('UMHLANGA', '26/11/2025 209 OPEN', 'MAIN'). Rejoin it."""
    lines = text.splitlines()
    for i in range(1, len(lines) - 1):
        name = f'{lines[i - 1].strip()} {lines[i + 1].strip()}'
        m = re.match(r'(\d{1,2}/\d{1,2}/\d{4}) ([<>]?\s?\d[\d ]* (?:OPEN|CLOSED).*)', lines[i])
        if m and name in PDF_NAMES:
            lines[i] = f'{m[1]} {name} {m[2]}'
    return '\n'.join(lines)


def from_pdf(text, published, source):
    rows = []
    text = join_wrapped_names(text)
    for raw_date, name, value, status in PDF_ROW.findall(text):
        beach = PDF_NAMES.get(re.sub(r'\s+', ' ', name.replace('’', "'")).strip())
        day, note = resolve_pdf_date(raw_date, published)
        if beach is None or day is None:
            print(f'  skipped row in {source}: {raw_date} {name!r} {value} ({note})')
            continue
        rows.append(dict(sample_date=day, beach=beach, indicator='ecoli', value_raw=value.replace(' ', ''),
                         published=published, source=source, date_note=f'{raw_date} read {note}', status=status))
    return rows


def from_secondary(path=SECONDARY):
    """Dated E. coli readings that were printed on a page or image. Search-engine snippets are not trusted."""
    r = pd.read_csv(path, dtype=str, keep_default_na=False)
    r = r[r.sampler.isin(LABS) & (r.source_type == 'page') & (r.indicator == 'E. coli') & (r.sample_date != '')
          & r.beach.isin(SECONDARY_NAMES) & ~r.note.str.contains('OUTSIDE|noticeboard', case=False)]
    return [dict(sample_date=dt.date.fromisoformat(x.sample_date), beach=SECONDARY_NAMES[x.beach], indicator='ecoli',
                 value_raw=x.value_raw.replace(',', '').replace(' ', ''), published=dt.date.fromisoformat(x.published_date),
                 source=x.source_url, date_note='', status='', lab=LABS[x.sampler]) for x in r.itertuples()]


def published_from_name(name):
    if m := re.search(r'(?:wayback|live)_(\d{4})(\d{2})(\d{2})', name):
        return dt.date(*map(int, m.groups()))
    m = re.search(r'(\d{4})-(\d{2})-(\d{2})-', name)
    return dt.date(*map(int, m.groups()))


def build():
    rows = []
    for path in sorted((RAW / 'site').glob('*.html')):
        rows += from_site(path.read_text(errors='replace'), published_from_name(path.name), path.name)
    for path in sorted((RAW / 'pdf').glob('*.pdf')):
        rows += from_pdf(pdf_text(path), published_from_name(path.name), path.name)
    rows = [dict(r, lab='city') for r in rows] + from_secondary()
    df = pd.DataFrame(rows)
    df['value'], df['censored'] = zip(*df.value_raw.map(parse_value))
    return df


def dedupe(df):
    """One row per laboratory, beach, indicator and sampling date: the earliest publication wins.

    `n_sources` counts how many saved copies show it, and `conflict` marks disagreeing values.
    """
    key = ['lab', 'beach', 'indicator', 'sample_date']
    df = df.sort_values(key + ['published'])
    g = df.groupby(key)
    out = g.first()
    out['n_sources'] = g.size()
    out['conflict'] = g.value.nunique() > 1
    out['all_values'] = g.value_raw.agg(lambda v: '|'.join(dict.fromkeys(v)))
    return out.reset_index()


def write_beaches():
    """Beach names and positions, from the newest saved copy of the municipal page."""
    newest = max((RAW / 'site').glob('*.html'), key=lambda p: published_from_name(p.name))
    rows = [dict(beach=b['BeachName'].strip(), lat=float(b['Latitude']), lon=float(b['Longitude']), position='municipal')
            for b in embedded_beaches(newest.read_text(errors='replace'))
            if b['BeachName'].strip() not in REPEATS]
    # Not on the municipal page; approximate positions read from a map.
    rows += [dict(beach='Point', lat=-29.8689, lon=31.0513, position='approximate'),
             dict(beach='Doonside', lat=-30.0690, lon=30.8760, position='approximate')]
    pd.DataFrame(rows).sort_values('lat', ascending=False).to_csv(BEACHES, index=False)


if __name__ == '__main__':
    raw = build()
    out = dedupe(raw)
    out.to_csv(OUT, index=False)
    write_beaches()
    e = out[out.indicator == 'ecoli']
    for lab, x in e.groupby('lab'):
        print(f'{lab}: {len(x)} E. coli, {(x.value >= 500).sum()} unsafe, {x.sample_date.min()} to {x.sample_date.max()}')
    print(f'{len(raw)} rows read, {len(out)} unique; E. coli {len(e)}, of which {(e.value >= 500).sum()} are 500 or more; '
          f'{e.sample_date.min()} to {e.sample_date.max()}; {int(e.conflict.sum())} conflicts')
