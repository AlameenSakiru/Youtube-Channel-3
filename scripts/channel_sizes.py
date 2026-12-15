"""Fetch subs + joined info (videos tab header + about) for channels behind top Canada videos not already known."""
import sys, os, json, glob
sys.path.insert(0, os.path.dirname(__file__))
from yt_common import *
from channel_scrape import parse_videos_tab
vids = json.load(open(sys.argv[1])); out = sys.argv[2]
known = {}
for d in ["data/raw/velocity_2026-12-15", "data/raw/channels_2026-12-13", "data/raw/recheck_2026-12-13/channels", "data/raw/channels"]:
    for f in glob.glob(os.path.join(d, "*.json")):
        cid = os.path.basename(f)[:-5]
        if cid in known: continue
        j = json.load(open(f)); known[cid] = {"subs": parse_count(j.get("subs_text") or j.get("about_subs_text") or ""), "name": j.get("name"),
                                              "n_videos": len(j.get("videos", [])), "oldest_age": max([v.get("age_days_mid") or 0 for v in j.get("videos", [])] or [0])}
top = sorted(vids, key=lambda v: -v["views_per_day"])[:160]
need = [v["channel_id"] for v in top if v.get("channel_id") and v["channel_id"] not in known]
need = list(dict.fromkeys(need))
print("known", sum(1 for v in top if v.get("channel_id") in known), "need", len(need), flush=True)
s = session()
for cid in need:
    try:
        d = get_initial_data(s, f"https://www.youtube.com/channel/{cid}/videos")
    except BotCheck as e:
        print("STOP", e); break
    except Exception as e:
        print("ERR", cid, e); continue
    r = parse_videos_tab(d) if d else {"videos": []}
    known[cid] = {"subs": parse_count(r.get("subs_text") or ""), "name": r.get("name"), "n_videos": len(r.get("videos", [])),
                  "oldest_age": max([v.get("age_days_mid") or 0 for v in r.get("videos", [])] or [0])}
    polite_sleep(1.6, 3.0)
json.dump(known, open(out, "w"))
print("done")
