"""Shared helpers for polite reading of public YouTube pages (ytInitialData)."""
import re, json, time, random, requests, datetime

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
SNAPSHOT_DATE = datetime.date(2026, 12, 2)

class BotCheck(Exception):
    pass

def session():
    s = requests.Session()
    s.headers.update({"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"})
    s.cookies.set("SOCS", "CAI", domain=".youtube.com")  # standard cookie-consent choice (reject non-essential)
    return s

def polite_sleep(lo=1.8, hi=3.6):
    time.sleep(random.uniform(lo, hi))

def get_initial_data(s, url, tries=3):
    last = None
    for i in range(tries):
        try:
            r = s.get(url, timeout=40)
        except requests.RequestException as e:
            if "/sorry/" in str(e) or "google.com/sorry" in str(e):
                raise BotCheck(f"Redirected to Google's bot check at {url}")
            last = e; time.sleep(5 * (i + 1)); continue
        if r.status_code == 429 or "unusual traffic" in r.text or "/sorry/" in r.url or "google.com/sorry" in r.text[:5000]:
            raise BotCheck(f"Bot check / rate limit at {url} (status {r.status_code})")
        if r.status_code == 404:
            return None
        m = re.search(r'var ytInitialData = (\{.*?\});</script>', r.text, re.S)
        if not m:
            if "consent.youtube.com" in r.url:
                raise BotCheck("Consent wall: " + r.url)
            last = f"no ytInitialData (status {r.status_code})"; time.sleep(5 * (i + 1)); continue
        return json.loads(m.group(1))
    raise RuntimeError(f"Failed {url}: {last}")

def walk(o, key, out):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == key:
                out.append(v)
            walk(v, key, out)
    elif isinstance(o, list):
        for x in o:
            walk(x, key, out)
    return out

def find_first(o, key):
    r = walk(o, key, [])
    return r[0] if r else None

def txt(o):
    if o is None: return None
    if isinstance(o, str): return o
    if "simpleText" in o: return o["simpleText"]
    if "runs" in o: return "".join(r.get("text", "") for r in o["runs"])
    if "content" in o: return o["content"]
    return None

_MULT = {"K": 1e3, "M": 1e6, "B": 1e9}
def parse_count(s):
    """'2,893,480 views' -> 2893480 ; '2.3K' -> 2300 ; 'No views' -> 0 ; '3.66 thousand' -> 3660"""
    if s is None: return None
    s = s.strip()
    if s.lower().startswith("no "): return 0
    m = re.search(r'([\d.,]+)\s*(thousand|million|billion|[KMB])?\b', s, re.I)
    if not m: return None
    num = m.group(1).replace(",", "")
    try: v = float(num)
    except ValueError: return None
    unit = (m.group(2) or "").lower()
    mult = {"thousand": 1e3, "million": 1e6, "billion": 1e9, "k": 1e3, "m": 1e6, "b": 1e9}.get(unit, 1)
    return int(round(v * mult))

def count_is_exact(s):
    return s is not None and not re.search(r'\d\s*(K|M|B|thousand|million|billion)\b', s, re.I)

_UNITS = [("second", 1/86400), ("minute", 1/1440), ("hour", 1/24), ("day", 1), ("week", 7), ("month", 30.44), ("year", 365.25)]
_SHORT = {"s": 1/86400, "m": 1/1440, "min": 1/1440, "h": 1/24, "d": 1, "w": 7, "mo": 30.44, "y": 365.25}
def parse_age_days(s):
    """Relative upload time -> (lower_bound_days, mid_estimate_days). YouTube floors these values."""
    if not s: return (None, None)
    t = s.lower().replace("streamed", "").replace("premiered", "").strip()
    m = re.search(r'(\d+)\s*(second|minute|hour|day|week|month|year)s?\s+ago', t)
    if m:
        n = int(m.group(1)); unit = dict(_UNITS)[m.group(2)]
    else:
        m = re.search(r'(\d+)\s*(mo|min|s|m|h|d|w|y)\s+ago', t)
        if not m: return (None, None)
        n = int(m.group(1)); unit = _SHORT[m.group(2)]
    lo = n * unit
    mid = (n + 0.5) * unit if unit >= 7 else lo
    return (round(lo, 3), round(mid, 3))

def parse_duration(s):
    if not s: return None
    parts = s.strip().split(":")
    try:
        parts = [int(p) for p in parts]
    except ValueError:
        return None
    sec = 0
    for p in parts: sec = sec * 60 + p
    return sec
