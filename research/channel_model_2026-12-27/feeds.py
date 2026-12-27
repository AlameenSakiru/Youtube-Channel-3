"""Exact publish times, full descriptions, views and likes for each channel's latest 15 videos, from YouTube's own public feeds."""
import json, re, sys, time, glob, requests, xml.etree.ElementTree as ET, os
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) DocumentaryResearch/1.0"}
ids = {}
for f in ("search_views.json", "search_rel.json", "format_rel.json", "wx_search.json", "../demand_2026-12-23b/wx_search.json", "../demand_2026-12-23b/formats.json", "../demand_2026-12-23b/entrants.json", "../demand_2026-12-22/search_rows.json", "../demand_2026-12-23/rows.json"):
    if os.path.exists(f):
        for R in json.load(open(f)).values():
            for r in R or []:
                if isinstance(r, dict) and r.get("channel_id"): ids.setdefault((r["channel_name"] or "").strip(), r["channel_id"])
O = "feeds.json"; D = json.load(open(O)) if os.path.exists(O) else {}
ns = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015", "m": "http://search.yahoo.com/mrss/"}
for n in sys.argv[1].split("|"):
    if n in D: continue
    c = ids.get(n)
    if not c: print("no id for", n); continue
    r = requests.get("https://www.youtube.com/feeds/videos.xml?channel_id=" + c, headers=UA, timeout=15)
    if r.status_code != 200: print(n, r.status_code); time.sleep(1.5); continue
    E = []
    for e in ET.fromstring(r.content).findall("a:entry", ns):
        g = e.find("m:group", ns); st = g.find("m:community/m:statistics", ns); sr = g.find("m:community/m:starRating", ns)
        E.append(dict(id=e.find("yt:videoId", ns).text, title=e.find("a:title", ns).text, published=e.find("a:published", ns).text, updated=e.find("a:updated", ns).text, views=int(st.get("views")) if st is not None else None, likes=int(sr.get("count")) if sr is not None else None, description=(g.find("m:description", ns).text or "")))
    D[n] = dict(channel_id=c, videos=E); json.dump(D, open(O, "w"), ensure_ascii=False, indent=0); time.sleep(1.1)
print(len(D), "feeds:", {k: len(v["videos"]) for k, v in D.items()})
