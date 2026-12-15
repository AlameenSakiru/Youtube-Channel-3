"""Videos-tab-only snapshot of channels already measured on an earlier date, for per-video growth.
Usage: velocity_snapshot.py <outdir> <prev_dir1> [prev_dir2 ...]"""
import sys, os, json, glob, datetime
sys.path.insert(0, os.path.dirname(__file__))
from yt_common import *
from channel_scrape import parse_videos_tab
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
ids = []
for d in sys.argv[2:]:
    for f in glob.glob(os.path.join(d, "*.json")):
        cid = os.path.basename(f)[:-5]
        if cid not in ids: ids.append(cid)
s = session(); n = 0
for cid in ids:
    fn = os.path.join(out, cid + ".json")
    if os.path.exists(fn): continue
    try:
        d = get_initial_data(s, f"https://www.youtube.com/channel/{cid}/videos")
    except BotCheck as e:
        print("STOP", e); break
    except Exception as e:
        print("ERR", cid, e); polite_sleep(); continue
    rec = parse_videos_tab(d) if d else {"videos": []}
    rec.update({"channel_id": cid, "fetched_utc": datetime.datetime.now(datetime.UTC).isoformat()})
    json.dump(rec, open(fn, "w")); n += 1
    if n % 25 == 0: print(n, "/", len(ids), flush=True)
    polite_sleep(1.8, 3.4)
print("done", n, "of", len(ids))
