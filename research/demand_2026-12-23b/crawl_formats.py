"""Same fair test (this month, sorted by relevance, failures included) for the other formats we could honestly make; then channel tabs of the 'how people live' winners to see how new they are."""
import sys, os, json, urllib.parse, datetime
sys.path.insert(0, "/home/user/Youtube-Channel-3/scripts")
from yt_common import *
from search_scrape import parse_search
from channel_scrape import parse_videos_tab
R="&sp=EgQIBBAB"
Q={"weather":["canada winter storm forecast","alberta bc weather forecast snowstorm","western canada winter forecast january 2027","environment canada snowfall warning explained"],
   "town_lists":["isolated towns in british columbia most canadians don't know","weirdest towns in alberta","ghost towns british columbia"],
   "town_history":["rise and fall company town british columbia","alberta coal town history documentary","canadian ghost town history documentary"],
   "wildlife":["canada wildlife predator documentary","grizzly wolves canada documentary","wild british columbia documentary"],
   "roads":["why bc highway can't","british columbia highway documentary","alberta highway problem"],
   "city":["why calgary is different canada geography","why vancouver geography explained"]}
O="formats.json"; out=json.load(open(O)) if os.path.exists(O) else {}
s=session()
try:
    for g,qs in Q.items():
        for q in qs:
            k=g+"|"+q
            if k in out: continue
            d=get_initial_data(s,"https://www.youtube.com/results?search_query="+urllib.parse.quote_plus(q)+R); out[k]=parse_search(d) if d else []; json.dump(out,open(O,"w")); print(k,len(out[k]),flush=True); polite_sleep(2.4,3.8)
    ids={}
    for f in ("relevance.json","entrants.json"):
        for k,Rr in json.load(open(f)).items():
            for r in Rr or []: ids.setdefault((r["channel_name"] or "").strip(),r["channel_id"])
    T="tabs.json"; tb=json.load(open(T)) if os.path.exists(T) else {}
    for n in ["SUPERVIVENCIА","Lugares Ocultos","Unreal Planet 探索","Hidden Odyssey","Planet 신비","TalaTrip","Discover Wildlife","Epic Odyssey","Farlands","Inspire Travel","Impossible Travel","Homeland Journeys","Where Few Live"]:
        if n in tb or n not in ids: 
            if n not in ids: print("no id",n)
            continue
        d=get_initial_data(s,f"https://www.youtube.com/channel/{ids[n]}/videos"); tb[n]=parse_videos_tab(d) if d else {}; json.dump(tb,open(T,"w")); print(n,tb[n].get("subs_text"),len(tb[n].get("videos",[])),flush=True); polite_sleep(2.4,3.8)
except BotCheck as e: print("STOP bot check:",e,flush=True)
print("done",len(out),datetime.datetime.now(datetime.UTC).isoformat(),flush=True)
