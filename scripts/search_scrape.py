"""Step 2a: read YouTube search result pages for every niche keyword x variant. Saves parsed raw rows."""
import sys, os, json, csv, urllib.parse, datetime
sys.path.insert(0, os.path.dirname(__file__))
from yt_common import *
from keywords import NICHES, VARIANTS

ROOT = os.path.join(os.path.dirname(__file__), "..")
RAW = os.path.join(ROOT, "data/raw/search")
LOG = os.path.join(ROOT, "data/raw/search_log.txt")

def parse_search(d):
    rows = []
    try:
        sections = d["contents"]["twoColumnSearchResultsRenderer"]["primaryContents"]["sectionListRenderer"]["contents"]
    except (KeyError, TypeError):
        return rows
    rank = 0
    for sec in sections:
        for item in sec.get("itemSectionRenderer", {}).get("contents", []):
            v = item.get("videoRenderer")
            if not v: continue
            rank += 1
            owner = (v.get("ownerText") or v.get("shortBylineText") or {}).get("runs", [{}])[0]
            be = owner.get("navigationEndpoint", {}).get("browseEndpoint", {})
            vc = txt(v.get("viewCountText"))
            pt = txt(v.get("publishedTimeText"))
            lt = txt(v.get("lengthText"))
            lo, mid = parse_age_days(pt)
            rows.append({
                "rank": rank, "video_id": v.get("videoId"), "title": txt(v.get("title")),
                "channel_name": owner.get("text"), "channel_id": be.get("browseId"),
                "channel_url": "https://www.youtube.com" + (be.get("canonicalBaseUrl") or ("/channel/" + str(be.get("browseId")))),
                "views_text": vc, "views": parse_count(vc), "published_text": pt,
                "age_days_lower": lo, "age_days_mid": mid, "length_text": lt, "length_sec": parse_duration(lt),
            })
    return rows

def main():
    s = session()
    jobs = [(n, k, vn, sp) for n, kws in NICHES.items() for k in kws for vn, sp in VARIANTS.items()]
    done = 0
    for niche, kw, vn, sp in jobs:
        fn = os.path.join(RAW, f"{niche}__{kw.replace(' ', '_').replace(chr(39), '')}__{vn}.json")
        if os.path.exists(fn):
            done += 1; continue
        url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(kw) + "&sp=" + urllib.parse.quote(sp)
        try:
            d = get_initial_data(s, url)
        except BotCheck as e:
            open(LOG, "a").write(f"{datetime.datetime.utcnow().isoformat()} STOP {e}\n"); print("STOP:", e); return
        rows = parse_search(d) if d else []
        json.dump({"niche": niche, "keyword": kw, "variant": vn, "url": url,
                   "fetched_utc": datetime.datetime.utcnow().isoformat(), "results": rows}, open(fn, "w"), indent=0)
        done += 1
        open(LOG, "a").write(f"{datetime.datetime.utcnow().isoformat()} ok {niche} | {kw} | {vn} | {len(rows)} results\n")
        if done % 10 == 0: print(done, "/", len(jobs), flush=True)
        polite_sleep()
    print("search pages done:", done)

if __name__ == "__main__":
    main()
