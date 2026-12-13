"""Recent uploads for topics: this week + this month (relevance), long and short videos."""
import sys, os, json, urllib.parse, datetime
sys.path.insert(0, os.path.dirname(__file__))
from yt_common import *
from search_scrape import parse_search
s = session(); out = {}
VAR = {"this_week": "EgIIAw%3D%3D", "this_month": "EgIIBA%3D%3D"}
for q in sys.argv[2:]:
    for vn, sp in VAR.items():
        d = get_initial_data(s, "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(q) + "&sp=" + sp)
        rows = parse_search(d) if d else []
        out[f"{q} | {vn}"] = rows
        polite_sleep()
json.dump({"fetched_utc": datetime.datetime.now(datetime.UTC).isoformat(), "results": out}, open(sys.argv[1], "w"), indent=1)
seen = {}
for k, rows in out.items():
    for r in rows:
        seen.setdefault(r["video_id"], (k, r))
print(len(seen), "unique videos")
for vid, (k, r) in sorted(seen.items(), key=lambda x: (x[1][1]["age_days_lower"] or 999)):
    print(f"{(r['published_text'] or ''):>9} | {r['views'] or 0:>9,} views | {(r['length_text'] or ''):>8} | {(r['channel_name'] or '')[:22]:22} | {(r['title'] or '')[:85]} | [{k.split(' | ')[0]}]")
