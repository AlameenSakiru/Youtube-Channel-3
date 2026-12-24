"""Wikimedia Commons photos for this video: licence data in one API request, then one full-size file every few seconds. Only PD, CC0, CC BY and CC BY-SA are accepted."""
import json, os, re, sys, time, html, urllib.parse, urllib.request
from lib import SP
DL = SP + "/photos_dl"; os.makedirs(DL, exist_ok=True); UA = "DocumentaryResearch/1.0 (one-off photo lookup for a documentary; polite, low volume)"; META = SP + "/photo_meta.json"
WANT = {
 "ice98": "Ice Storm 98 trees line Noaa6198.jpg", "ice98b": "Ice Storm 98 thickness Noaa6195.jpg", "branch": "Freezing Rain on Tree Branch.jpg", "cedar": "Freezing Rain in Canada 2013 9.JPG", "lamp": "Freezing Rain in Canada 2013 92.JPG",
 "pylon": "Frozen Power Lines (186013491).jpeg", "edmsky": "Edmonton Highrises Snow River Valley (33828024595).jpg", "frost": "Edmonton Winter (31651249494).jpg", "trail": "Frosted Trail (31651326914).jpg", "night": "Edmonton High Level Bridge (32979070566).jpg",
 "cgy16a": "Calgary, January 2016 (12) (24385743585).jpg", "cgy16b": "Winter in Calgary - January 2016 (50908344543).jpg", "cgy16c": "Calgary, January 2016 (10) (23757536394).jpg", "chinook": "Chinook Arch - panoramio (2).jpg", "sask": "Saskatchewan winter (3285543549).jpg",
 "skroad": "SK highway 37.JPG", "regina": "Dusk skyline, Regina, SK.jpg", "sundogs": "Sundogs (4214221604).jpg", "vanrain": "Vancouver BC rain.jpg", "vanbay": "Rainy day in Vancouver (7802512904).jpg", "toronto": "501 Queen Streetcar at Greenwood Avenue, January 26 2026 (01).jpg",
 "montreal": "Canal Lachine in Winter (6900581054).jpg", "ottawa": "Ottawa Rideau Canal Skating Chateau Laurier Parliament.jpg", "lines_ab": "2019-05-30 Power lines and grassland along Trans-Canada Highway west in Rocky View County 9754.jpg", "atlantic": "Waves in Jeddore Harbour 2018-01-05.jpg",
 "yukon": "Hills in the Distance (12602282735).jpg", "yukon2": "Mountain Range (12514288555).jpg", "drift": "Winter (3272868600).jpg", "end": "Edmonton SkyLine Cityscape 2013 Winter.jpg", "bench": "Frozen View (31651252134).jpg",
}
_x = os.path.dirname(os.path.abspath(__file__)) + "/photos_extra.json"
if os.path.exists(_x): WANT.update(json.load(open(_x)))
strip = lambda s: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()
def get(u, tries=5):
    for k in range(tries):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=90).read()
        except urllib.error.HTTPError as e:
            if e.code != 429: print("   HTTP", e.code, u[-90:], flush=True); return None
            print("   busy, waiting", 30*(k+1), flush=True); time.sleep(30*(k+1))
        except Exception as e: print("  ", e, flush=True); time.sleep(10)
meta = json.load(open(META)) if os.path.exists(META) else {}
LIC = (("cc-by-sa-4", "CC BY-SA 4.0"), ("cc-by-sa-3", "CC BY-SA 3.0"), ("cc-by-sa-2.5", "CC BY-SA 2.5"), ("cc-by-sa-2", "CC BY-SA 2.0"), ("cc-by-4", "CC BY 4.0"), ("cc-by-3", "CC BY 3.0"), ("cc-by-2.5", "CC BY 2.5"), ("cc-by-2", "CC BY 2.0"), ("cc-zero", "CC0"), ("cc0", "CC0"), ("pd-usgov", "Public domain"), ("pd-self", "Public domain"), ("pd-author", "Public domain"), ("{{pd", "Public domain"))
URL = {"CC BY-SA 4.0": "by-sa/4.0", "CC BY-SA 3.0": "by-sa/3.0", "CC BY-SA 2.5": "by-sa/2.5", "CC BY-SA 2.0": "by-sa/2.0", "CC BY 4.0": "by/4.0", "CC BY 3.0": "by/3.0", "CC BY 2.5": "by/2.5", "CC BY 2.0": "by/2.0"}
def page(title):
    """Licence, author and date from the file page's own text."""
    b = get("https://commons.wikimedia.org/w/index.php?" + urllib.parse.urlencode({"title": "File:" + title, "action": "raw"}))
    if not b: return None
    t = b.decode("utf8", "replace"); low = t.lower(); lic = next((n for p, n in LIC if p in low), "")
    if re.search(r"cc-by-nc|cc-by-nd|by-nc-|{{delete|{{copyvio|no permission", low): lic = "NO: " + lic
    def fld(k):
        m = re.search(r"\|\s*%s\s*=\s*(.*?)(?=\n\s*\||\n\}\})" % k, t, re.S | re.I); v = m.group(1) if m else ""; v = re.sub(r"\[https?://\S+\s+([^\]]+)\]", r"\1", v); v = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]+)\]\]", r"\1", v); v = re.sub(r"\{\{[a-z]{2}\|(?:1=)?", "", v); return strip(re.sub(r"\{\{[^{}]*\}\}", "", v).replace("}}", ""))
    return dict(title="File:" + title, page="https://commons.wikimedia.org/wiki/File:" + urllib.parse.quote(title.replace(" ", "_")), lic=lic, lic_url=("https://creativecommons.org/licenses/" + URL[lic]) if lic in URL else "", artist=fld("author") or fld("photographer") or fld("artist"), date=fld("date"), desc=fld("description")[:260], src=fld("source")[:200], raw=t[:3000])
for k in WANT:
    if k not in meta and "get" in sys.argv:
        m = page(WANT[k]); time.sleep(5)
        if m: meta[k] = m
    m = meta.get(k)
    if not m: print("MISSING", k); continue
    ok = re.match(r"^(CC0|CC BY(-SA)? \d|Public domain|PDM)", m["lic"]) and "NC" not in m["lic"] and "ND" not in m["lic"]; m["ok"] = bool(ok)
    print(("ok " if ok else "NO "), k, "|", m["lic"], "|", m["artist"][:40], "|", m["date"][:22], "|", m["desc"][:100], flush=True)
json.dump(meta, open(META, "w"), indent=1, ensure_ascii=False)
if "get" in sys.argv:
    for k in WANT:
        f = f"{DL}/{k}.jpg"; m = meta.get(k)
        if not m or not m.get("ok") or os.path.exists(f): continue
        for w in (2400, 1600, 1024, 700):      # a file smaller than the size asked for is refused, so step down
            b = get("https://commons.wikimedia.org/w/thumb.php?" + urllib.parse.urlencode({"f": WANT[k].replace(" ", "_"), "w": w})); time.sleep(4)
            if b and b[:2] == b"\xff\xd8": break
        if b and b[:2] == b"\xff\xd8": open(f, "wb").write(b); print("got", k, w, len(b)//1024, "kB", flush=True)
        else: print("FAILED", k, (b or b"")[:80], flush=True)
        time.sleep(4)
    print("DONE", flush=True)
