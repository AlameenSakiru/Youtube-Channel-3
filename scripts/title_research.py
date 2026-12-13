"""All-time most-viewed + relevance results for topic queries, to see which title wording wins."""
import sys, os, json, urllib.parse, datetime
sys.path.insert(0, os.path.dirname(__file__))
from yt_common import *
from search_scrape import parse_search
s = session(); out = {}
for q in sys.argv[2:]:
    for vn, sp in {"most_viewed": "CAMSAhAB", "relevance": "EgIQAQ%3D%3D"}.items():
        d = get_initial_data(s, "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(q) + "&sp=" + sp)
        out[f"{q} | {vn}"] = parse_search(d) if d else []
        polite_sleep()
json.dump({"fetched_utc": datetime.datetime.now(datetime.UTC).isoformat(), "results": out}, open(sys.argv[1], "w"), indent=1)
seen = {}
for k, rows in out.items():
    for r in rows:
        if (r.get("length_sec") or 0) >= 240: seen.setdefault(r["video_id"], r)
print(len(seen), "unique long videos")
for r in sorted(seen.values(), key=lambda r: -(r["views"] or 0))[:45]:
    print(f"{r['views'] or 0:>11,} | {(r['published_text'] or ''):>8} | {(r['length_text'] or ''):>8} | {(r['channel_name'] or '')[:20]:20} | {(r['title'] or '')[:95]}")
