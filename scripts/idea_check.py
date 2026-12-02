"""Demand/competition check for video ideas: top relevance results for each topic (views, age, channel)."""
import sys, os, json, urllib.parse, statistics
sys.path.insert(0, os.path.dirname(__file__))
from yt_common import *
from search_scrape import parse_search
s = session(); out = {}
for topic in sys.argv[1:]:
    d = get_initial_data(s, "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(topic))
    rows = [r for r in parse_search(d) if (r.get("length_sec") or 0) >= 240][:10]
    out[topic] = rows
    v = [r["views"] or 0 for r in rows]
    recent = [r for r in rows if (r["age_days_mid"] or 9999) <= 365]
    print(f"\n### {topic}: top-10 long results median views {statistics.median(v) if v else 0:,.0f}; max {max(v) if v else 0:,}; uploaded <1 yr: {len(recent)}")
    for r in rows[:5]:
        print(f"   {r['views'] or 0:>10,} | {r['published_text']:>9} | {r['length_text']:>8} | {(r['channel_name'] or '')[:22]:22} | {(r['title'] or '')[:70]}")
    polite_sleep()
json.dump(out, open(os.path.join(os.path.dirname(__file__), "..", "data/processed/idea_check.json"), "w"), indent=1)
