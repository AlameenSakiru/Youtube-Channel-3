"""Check whether candidate channel names already exist (YouTube search, channel filter). Usage: python3 name_check.py "Name 1" "Name 2" ..."""
import sys, os, json, urllib.parse
sys.path.insert(0, os.path.dirname(__file__))
from yt_common import *
s = session(); out = {}
for name in sys.argv[1:]:
    d = get_initial_data(s, "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(name) + "&sp=EgIQAg%3D%3D")
    hits = []
    for c in walk(d, "channelRenderer", [])[:6]:
        hits.append({"title": txt(c.get("title")), "subs": txt(c.get("videoCountText")) or txt(c.get("subscriberCountText")), "handle": txt(c.get("subscriberCountText"))})
    exact = [h for h in hits if (h["title"] or "").strip().lower() == name.lower()]
    out[name] = {"exact_match_exists": bool(exact), "top_results": hits}
    print(f"{name!r}: exact={bool(exact)} | " + " ; ".join(f"{h['title']} ({h['subs']}, {h['handle']})" for h in hits[:4]))
    polite_sleep()
json.dump(out, open(os.path.join(os.path.dirname(__file__), "..", "data/processed/name_check.json"), "a"), indent=1)
