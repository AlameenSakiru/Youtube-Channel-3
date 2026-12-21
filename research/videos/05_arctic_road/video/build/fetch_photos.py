"""Download the Wikimedia Commons photos used in the video (politely: one request every few seconds) and record licence data.
usage: fetch_photos.py get            download everything in WANT
       fetch_photos.py search "text"  list candidate files with licences (for finding new photos)
       fetch_photos.py cat "Category" list files in a category"""
import json, os, sys, time, re, html, urllib.parse, urllib.request
SP = "/tmp/claude-0/s/796822948610/scratchpad/vid3"
DL = SP + "/photos_dl"; os.makedirs(DL, exist_ok=True)
API = "https://commons.wikimedia.org/w/api.php"
UA = "DocumentaryResearch/1.0 (one-off photo lookup for a documentary; polite, low volume)"
OK_LIC = ("CC BY", "CC0", "Public domain", "PDM", "CC BY-SA", "No restrictions")
WANT = {
 "peel_ferry": "Peel River ferry (48680947101).jpg",
 "ferry_disembark": "Disembarking the ferry (48680606348).jpg",
 "mack_summer": "2022-07-30-MacKenzie-Tsiigehtchic-05283.jpg",
 "mack_bluff": "Bluff along Mackenzie River (48680607223).jpg",
 "tombstone": "Dempster Highway in Tombstone Territorial Park.jpg",
 "richardson": "Clouds rolling over the Richardson Mountains (48681116947).jpg",
 "arctic_circle": "Crossing the Arctic Circle in Canada (48681115402).jpg",
 "arctic_circle2": "2022-08-01-ArcticCircle 0416.jpg",
 "eagle_plains": "EaglePlainsHotel.jpg",
 "wright_pass": "Dempster Highway beyond Wright Pass - Northwest Territories - Canada.jpg",
 "richardsons2": "DempsterRichardsons.jpg",
 "south_inuvik": "Dempster Highway S of Inuvik, NT.jpg",
 "inuvik_skyline": "Inuvik skyline.jpg",
 "inuvik_evening": "Late evening sun over downtown Inuvik, NT.jpg",
 "inuvik_pano": "Inuvik panorama from cemetery.jpg",
 "inuvik_houses": "Scenes around town - colorful houses (48681154192).jpg",
 "utilidor": "Inuvik utilidor 1.jpg",
 "mcph_gas": "Tetlit Service Co-operative gas station.jpg",
 "mcph_road": "Tetlit Gwich'In Road.jpg",
 "mcph_aerial": "Fort McPherson aerial view 2006.jpg",
 "peel_ice": "Peel River along Aklavik-Fort McPherson ice road near Chuu Nididzin Njik.jpg",
 "dehcho": "Deh Cho Bridge 04.jpg",
 "dehcho_bank": "Deh Cho Bridge from the right bank.jpg",
 "dehcho_build": "20110703 0325 Mackenzie River, bridge & ferry, Yellowknife 2011 (6285103927).jpg",
 "merv": "Merv Hardie ferry 01 (27815501366).jpg",
 "border_sign": "Distance sign on the NW Territories side of the border, Dempster Highway.jpg",
 "blackstone": "Blackstone Range (48680933721).jpg",
 "eagle_plateau": "Colorful views along the Eagle Plateau (48680602783).jpg",
}
if os.path.exists(os.path.dirname(os.path.abspath(__file__)) + "/photos_extra.json"):
    WANT.update(json.load(open(os.path.dirname(os.path.abspath(__file__)) + "/photos_extra.json")))

def api(**kw):
    kw.update(format="json", formatversion="2")
    for attempt in range(4):
        try:
            req = urllib.request.Request(API + "?" + urllib.parse.urlencode(kw), headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r: return json.load(r)
        except Exception as e:
            print("  retry after", e, file=sys.stderr); time.sleep(20 * (attempt + 1))
    raise SystemExit("Commons API not answering; stop and try later")
def strip(s): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s or ""))).strip()
def info(titles):
    d = api(action="query", titles="|".join("File:" + t for t in titles), prop="imageinfo", iiprop="url|size|extmetadata", iiurlwidth="2400")
    out = {}
    for p in d["query"]["pages"]:
        if "imageinfo" not in p: continue
        ii = p["imageinfo"][0]; em = ii.get("extmetadata", {})
        out[p["title"][5:]] = dict(title=p["title"], page=ii["descriptionurl"], url=ii.get("thumburl") or ii["url"], w=ii["width"], h=ii["height"],
            lic=strip(em.get("LicenseShortName", {}).get("value")), lic_url=em.get("LicenseUrl", {}).get("value", ""),
            artist=strip(em.get("Artist", {}).get("value")), date=strip(em.get("DateTimeOriginal", {}).get("value")),
            desc=strip(em.get("ImageDescription", {}).get("value"))[:300])
    return out
def show(titles):
    for i in range(0, len(titles), 20):
        for t, m in info(titles[i:i+20]).items():
            ok = any(m["lic"].startswith(x) for x in OK_LIC) and "NC" not in m["lic"] and "ND" not in m["lic"]
            print(("OK  " if ok else "NO  ") + f"{t} | {m['lic']} | {m['artist'][:28]} | {m['date'][:10]} | {m['w']}x{m['h']} | {m['desc'][:110]}")
        time.sleep(4)
# The Commons API rate-limits shared networks hard (HTTP 429), so by default this script avoids it:
# licence data comes from ../../commons_images_2026-12-21.json (read from the API on 21 Dec) or from the file page's
# wikitext, and the image itself from thumb.php on commons.wikimedia.org.
def get(url, binary=False):
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=120) as r:
                data = r.read(); return data if binary else data.decode("utf-8", "replace")
        except Exception as e:
            print("  retry after", e, file=sys.stderr); time.sleep(15 * (attempt + 1))
    return None
LIC_URL = {"CC BY-SA 4.0": "https://creativecommons.org/licenses/by-sa/4.0", "CC BY-SA 3.0": "https://creativecommons.org/licenses/by-sa/3.0",
           "CC BY-SA 2.0": "https://creativecommons.org/licenses/by-sa/2.0", "CC BY 2.0": "https://creativecommons.org/licenses/by/2.0",
           "CC BY 3.0": "https://creativecommons.org/licenses/by/3.0", "CC BY 4.0": "https://creativecommons.org/licenses/by/4.0",
           "CC BY 2.5": "https://creativecommons.org/licenses/by/2.5", "CC BY-SA 2.5": "https://creativecommons.org/licenses/by-sa/2.5",
           "CC0": "https://creativecommons.org/publicdomain/zero/1.0/", "Public domain": ""}
def wikitext_meta(title):
    """Licence, author and date from the file page's wikitext (no API)."""
    t = get("https://commons.wikimedia.org/w/index.php?" + urllib.parse.urlencode({"title": "File:" + title, "action": "raw"}))
    if t is None: return None
    low = t.lower(); lic = None
    for pat, name in ((r"cc-by-sa-4\.0", "CC BY-SA 4.0"), (r"cc-by-sa-3\.0", "CC BY-SA 3.0"), (r"cc-by-sa-2\.5", "CC BY-SA 2.5"), (r"cc-by-sa-2\.0", "CC BY-SA 2.0"),
                      (r"cc-by-4\.0", "CC BY 4.0"), (r"cc-by-3\.0", "CC BY 3.0"), (r"cc-by-2\.5", "CC BY 2.5"), (r"cc-by-2\.0", "CC BY 2.0"),
                      (r"cc-zero|cc0", "CC0"), (r"\{\{pd-|\{\{pd\b", "Public domain")):
        if re.search(pat, low): lic = name; break
    if re.search(r"cc-by-nc|cc-by-nd|-nc-|-nd-", low): lic = None
    def field(k):
        m = re.search(r"\|\s*%s\s*=\s*(.*?)(?=\n\s*\||\n\}\})" % k, t, re.S | re.I)
        if not m: return ""
        v = m.group(1)
        v = re.sub(r"\[https?://\S+\s+([^\]]+)\]", r"\1", v); v = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]+)\]\]", r"\1", v)
        v = re.sub(r"\{\{[a-z]{2}\|(?:1=)?", "", v); v = re.sub(r"\{\{[^{}]*\}\}", "", v).replace("}}", "")
        return strip(v)
    return dict(title="File:" + title, page="https://commons.wikimedia.org/wiki/File:" + urllib.parse.quote(title.replace(" ", "_")),
                lic=lic or "", lic_url=LIC_URL.get(lic or "", ""), artist=field("author") or field("photographer"), date=field("date"),
                desc=field("description")[:300], raw_len=len(t))
KNOWN = {}
_kj = os.path.dirname(os.path.abspath(__file__)) + "/../../commons_images_2026-12-21.json"
if os.path.exists(_kj):
    for _c, _l in json.load(open(_kj)).items():
        for x in _l:
            KNOWN[x["file"][5:]] = dict(title=x["file"], page=x["page"], lic=x["license"], lic_url=LIC_URL.get(x["license"], ""),
                                        artist=x["artist"].replace("Talk page", "").strip(), date=x["date"], w=x["w"], h=x["h"])
mode = sys.argv[1]
if mode == "look":       # licence check for named files, from wikitext
    for t in sys.argv[2:]:
        m = wikitext_meta(t); print(t, "->", m and {k: m[k] for k in ("lic", "artist", "date", "desc")}); time.sleep(4)
elif mode == "htmlsearch":   # search without the API
    for q in sys.argv[2:]:
        h = get("https://commons.wikimedia.org/w/index.php?" + urllib.parse.urlencode({"search": q, "title": "Special:Search", "ns6": "1", "fulltext": "1", "limit": "40"}))
        print("##", q)
        for t in dict.fromkeys(re.findall(r'title="File:([^"]+\.(?:jpe?g|JPE?G|png))"', h or "")): print("  ", html.unescape(t))
        time.sleep(5)
elif mode == "htmlcat":
    for c in sys.argv[2:]:
        h = get("https://commons.wikimedia.org/wiki/Category:" + urllib.parse.quote(c.replace(" ", "_")))
        print("##", c)
        for t in dict.fromkeys(re.findall(r'title="File:([^"]+\.(?:jpe?g|JPE?G|png))"', h or "")): print("  ", html.unescape(t))
        time.sleep(5)
elif mode == "get":
    meta = json.load(open(SP + "/photo_meta.json")) if os.path.exists(SP + "/photo_meta.json") else {}
    for key, title in WANT.items():
        dst = f"{DL}/{key}.jpg"
        if key in meta and os.path.exists(dst) and os.path.getsize(dst) > 20000: continue
        m = KNOWN.get(title) or wikitext_meta(title)
        if not m: print("MISSING", key, title); time.sleep(4); continue
        ok = any(m["lic"].startswith(x) for x in OK_LIC) and "NC" not in m["lic"] and "ND" not in m["lic"]
        if not ok: print("LICENCE NOT OK", key, repr(m["lic"])); continue
        w = min(2400, m.get("w") or 2400)
        data = get("https://commons.wikimedia.org/w/thumb.php?" + urllib.parse.urlencode({"f": title.replace(" ", "_"), "w": str(w)}), binary=True)
        if (not data or data[:2] != b"\xff\xd8") and w == 2400:   # smaller original: ask for the file at its own size
            time.sleep(4); data = get("https://commons.wikimedia.org/w/thumb.php?" + urllib.parse.urlencode({"f": title.replace(" ", "_"), "w": "1280"}), binary=True)
        if not data or data[:2] != b"\xff\xd8": print("FAILED", key); time.sleep(10); continue
        open(dst, "wb").write(data); meta[key] = m
        json.dump(meta, open(SP + "/photo_meta.json", "w"), indent=1, ensure_ascii=False)
        print("ok", key, len(data), m["lic"], "|", m["artist"][:30], "|", m["date"][:10], flush=True); time.sleep(5)
elif mode == "search":
    for q in sys.argv[2:]:
        print("##", q)
        d = api(action="query", list="search", srsearch=q, srnamespace="6", srlimit="25")
        show([x["title"][5:] for x in d["query"]["search"] if x["title"].lower().endswith((".jpg", ".jpeg", ".png"))]); time.sleep(4)
elif mode == "cat":
    for c in sys.argv[2:]:
        print("##", c)
        d = api(action="query", list="categorymembers", cmtitle="Category:" + c, cmtype="file", cmlimit="60")
        show([x["title"][5:] for x in d["query"]["categorymembers"] if x["title"].lower().endswith((".jpg", ".jpeg", ".png"))]); time.sleep(4)
elif mode == "apiget":
    meta = json.load(open(SP + "/photo_meta.json")) if os.path.exists(SP + "/photo_meta.json") else {}
    for key, title in WANT.items():
        dst = f"{DL}/{key}.jpg"
        if key in meta and os.path.exists(dst) and os.path.getsize(dst) > 20000: continue
        m = info([title]).get(title.replace("_", " "))
        if not m: print("MISSING", key, title); time.sleep(4); continue
        ok = any(m["lic"].startswith(x) for x in OK_LIC) and "NC" not in m["lic"] and "ND" not in m["lic"]
        if not ok: print("LICENCE NOT OK", key, m["lic"]); continue
        time.sleep(4)
        req = urllib.request.Request(m["url"], headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=120) as r: data = r.read()
        except Exception as e:
            print("FAILED", key, e); time.sleep(30); continue
        open(dst, "wb").write(data); meta[key] = m
        json.dump(meta, open(SP + "/photo_meta.json", "w"), indent=1, ensure_ascii=False)
        print("ok", key, len(data), m["lic"], "|", m["artist"][:30], "|", m["date"][:10]); time.sleep(5)
