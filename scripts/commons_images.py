"""List files (with licence) in Wikimedia Commons categories, politely. Usage: commons_images.py out.json "Category:A" "Category:B" ..."""
import requests, json, time, html, re, sys
UA = {"User-Agent": "TrueWestCanadaResearch/1.0 (https://github.com/AlameenSakiru/Youtube-Channel-3; one-off documentary research)"}
API = "https://commons.wikimedia.org/w/api.php"
time.sleep(60)  # back off after an earlier 429 before sending anything
out = {}
for c in sys.argv[2:]:
    for attempt in range(3):
        r = requests.get(API, params={"action": "query", "generator": "categorymembers", "gcmtitle": c, "gcmtype": "file", "gcmlimit": 25,
                                      "prop": "imageinfo", "iiprop": "url|extmetadata|size", "format": "json", "maxlag": 5}, headers=UA, timeout=40)
        if r.status_code == 200: break
        print(c, "HTTP", r.status_code, flush=True); time.sleep(60 * (attempt + 1))
    if r.status_code != 200: continue
    items = []
    for p in (r.json().get("query", {}).get("pages", {}) or {}).values():
        ii = (p.get("imageinfo") or [{}])[0]; m = ii.get("extmetadata", {})
        g = lambda k: re.sub("<[^>]+>", "", html.unescape(m.get(k, {}).get("value", "")))[:150].strip()
        items.append({"file": p["title"], "page": ii.get("descriptionurl"), "license": g("LicenseShortName"), "artist": g("Artist"),
                      "date": g("DateTimeOriginal"), "w": ii.get("width"), "h": ii.get("height")})
    out[c] = items; print(c, len(items), flush=True)
    json.dump(out, open(sys.argv[1], "w"), indent=1)  # save after every category
    time.sleep(8)
json.dump(out, open(sys.argv[1], "w"), indent=1)
print("done")
