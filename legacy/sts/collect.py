"""Save today's copy of the municipal results page and any new results PDF, before the city replaces them.

The city keeps only the newest PDF online, so this should run at least weekly. It only reads public pages.

Run: python -m sts.collect   (then python -m sts.samples to rebuild the table)
"""
import datetime as dt
import re

import requests

from sts import ROOT

SITE = 'https://beachwater.durban.gov.za/'
FOLDER = 'https://www.durban.gov.za/pages/government/documents?d=Beaches_Pools'
SHEET = re.compile(r'href="(https?://[^"]+/uploads/0000/\d+/(\d{4})/(\d{2})/(\d{2})/([^"/]*beach[^"/]*\.pdf))"', re.I)


def get(url):
    r = requests.get(url, timeout=90)
    r.raise_for_status()
    return r


def sheets(html):
    """{file name to save: address} for each results PDF linked on the page."""
    return {f'www.durban.gov.za_{y}-{m}-{d}-{name}': url for url, y, m, d, name in SHEET.findall(html)}


def main():
    failed = []
    try:
        html = get(SITE).text
        if 'currentBeaches = ' not in html:
            raise ValueError('page layout changed: no beach data found')
        (ROOT / f'data/raw/site/live_{dt.date.today():%Y%m%d}.html').write_text(html)
        print('Saved the results page')
    except Exception as exc:
        failed.append(f'results page: {exc}')
    try:
        found = sheets(get(FOLDER).text)
        if not found:
            raise ValueError('no results PDF linked')
        for name, url in found.items():
            f = ROOT / 'data/raw/pdf' / name
            if not f.exists():
                body = get(url).content
                if not body.startswith(b'%PDF'):
                    raise ValueError(f'{url} is not a PDF')
                f.write_bytes(body)
                print('Saved', name)
    except Exception as exc:
        failed.append(f'PDF: {exc}')
    if failed:
        raise SystemExit('FAILED: ' + '; '.join(failed))


if __name__ == '__main__':
    main()
