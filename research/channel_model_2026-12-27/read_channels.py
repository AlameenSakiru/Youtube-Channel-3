"""Reads each candidate channel's own page as it is today: every recent long video, views, length, subscribers, join date and total views.
One request at a time, resumable, stops on a bot check. Usage: read_channels.py list.json out.json [about]"""
import sys, os, json, datetime
sys.path.insert(0, "/home/user/Youtube-Channel-3/scripts")
from yt_common import *
from channel_scrape import parse_videos_tab, parse_about
L = json.load(open(sys.argv[1])); O = sys.argv[2]; ABOUT = len(sys.argv) > 3
out = json.load(open(O)) if os.path.exists(O) else {}
s = session(); n = 0
try:
    for cid in [c for c in L if c]:
        if cid in out and (not ABOUT or "joined_date" in out[cid]): continue
        u = f"https://www.youtube.com/{cid}" if cid.startswith("@") else f"https://www.youtube.com/channel/{cid}"
        if cid not in out:
            d = get_initial_data(s, u + "/videos"); out[cid] = parse_videos_tab(d) if d else {"videos": []}
            out[cid]["fetched"] = datetime.datetime.now(datetime.UTC).isoformat(); polite_sleep(1.4, 2.4)
        if ABOUT:
            d2 = get_initial_data(s, u + "/about"); out[cid].update(parse_about(d2) if d2 else {"joined_date": None}); polite_sleep(1.4, 2.4)
        json.dump(out, open(O, "w"), ensure_ascii=False); n += 1
        if n % 10 == 0: print(n, out[cid].get("name"), flush=True)
except BotCheck as e: print("STOP bot check:", e, flush=True)
print("done", len(out), "of", len(L), flush=True)
