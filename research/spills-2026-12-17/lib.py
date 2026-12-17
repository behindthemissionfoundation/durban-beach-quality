"""Shared fetch helper: polite, cached, every response saved under raw/<sha256> with index.csv."""
import csv, hashlib, os, time, json, datetime, urllib.request, urllib.error, threading

BASE = '/tmp/claude-0/s/088910594330/scratchpad/spills2'
RAW = os.path.join(BASE, 'raw')
IDX = os.path.join(RAW, 'index.csv')
UA = 'BeachWaterResearch/0.1 (non-commercial public-health research)'
_lock = threading.Lock()
_last = {}
_urlmap = None


def _load_map():
    global _urlmap
    if _urlmap is None:
        _urlmap = {}
        if os.path.exists(IDX):
            for r in csv.DictReader(open(IDX)):
                _urlmap[r['url']] = r
    return _urlmap


def now():
    return datetime.datetime.utcnow().replace(microsecond=0).isoformat() + 'Z'


def fetch(url, delay=1.5, timeout=40, use_cache=True, headers=None):
    """Return (status, bytes, content_type). Cached by URL via index.csv."""
    m = _load_map()
    if use_cache and url in m:
        r = m[url]
        p = os.path.join(RAW, r['sha256'])
        if os.path.exists(p) and str(r.get('status')) == '200':
            return int(r.get('status') or 200), open(p, 'rb').read(), r['content_type']
    host = url.split('/')[2]
    with _lock:
        t = _last.get(host, 0)
        w = delay - (time.time() - t)
        if w > 0:
            time.sleep(w)
        _last[host] = time.time()
    h = {'User-Agent': UA, 'Accept': '*/*'}
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            status, data, ct = resp.status, resp.read(), resp.headers.get('Content-Type', '')
    except urllib.error.HTTPError as e:
        try:
            data = e.read()
        except Exception:
            data = b''
        status, ct = e.code, e.headers.get('Content-Type', '') if e.headers else ''
    except Exception as e:
        return -1, str(e).encode(), 'error'
    sha = hashlib.sha256(data).hexdigest()
    p = os.path.join(RAW, sha)
    if not os.path.exists(p):
        open(p, 'wb').write(data)
    with _lock:
        new = not os.path.exists(IDX)
        with open(IDX, 'a', newline='') as f:
            wr = csv.writer(f)
            if new:
                wr.writerow(['sha256', 'url', 'retrieved_at', 'content_type', 'status'])
            row = [sha, url, now(), ct, status]
            wr.writerow(row)
        m[url] = dict(zip(['sha256', 'url', 'retrieved_at', 'content_type', 'status'], [str(x) for x in row]))
    return status, data, ct


def retrieved_at(url):
    r = _load_map().get(url)
    return r['retrieved_at'] if r else now()


def fetch_json(url, **kw):
    s, d, ct = fetch(url, **kw)
    try:
        return s, json.loads(d)
    except Exception:
        return s, None
