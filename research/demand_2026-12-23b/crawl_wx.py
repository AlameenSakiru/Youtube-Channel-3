"""How new and how consistent are the small Canadian weather channels? Channel tabs only, one at a time, stops on a bot check."""
import sys, os, json, datetime
sys.path.insert(0, "/home/user/Youtube-Channel-3/scripts")
from yt_common import *
from channel_scrape import parse_videos_tab
ids={}
for f in ("formats.json",):
    for k,R in json.load(open(f)).items():
        if k.startswith("weather"):
            for r in R or []: ids.setdefault((r["channel_name"] or "").strip(),r["channel_id"])
W=["Canada Weather Watch","Sleetly Canada","Isobar Report","Jet Stream Canada","Crazy Weather Canada","IsobarWeatherCanada","Kyle's Forecasts","Canada Weather Now","Windchill Weather Canada","Raz Xtra","Cinaika Weather"]+[n for n in ids if n.startswith("Canada Weather Update")]
T="tabs_weather.json"; tb=json.load(open(T)) if os.path.exists(T) else {}
s=session()
try:
    for n in W:
        if n in tb or n not in ids:
            if n not in ids: print("no id",n)
            continue
        d=get_initial_data(s,f"https://www.youtube.com/channel/{ids[n]}/videos"); tb[n]=parse_videos_tab(d) if d else {}; json.dump(tb,open(T,"w")); print(n,tb[n].get("subs_text"),len(tb[n].get("videos",[])),flush=True); polite_sleep(2.4,3.7)
except BotCheck as e: print("STOP bot check:",e,flush=True)
print("done",len(tb),flush=True)
