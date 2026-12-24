"""Look for the FAILURES: every small channel that posted a Canadian weather video this month (relevance-sorted searches), then each one's own tab. One request at a time; stops on a bot check; resumable."""
import sys, os, json, re, urllib.parse, datetime
sys.path.insert(0, "/home/user/Youtube-Channel-3/scripts")
from yt_common import *
from search_scrape import parse_search
from channel_scrape import parse_videos_tab
R="&sp=EgQIBBAB"
Q=["canada weather forecast this week","alberta snowstorm forecast","bc atmospheric river forecast","western canada storm forecast","polar vortex canada january 2027","canada winter forecast el nino 2026","prairies blizzard forecast saskatchewan manitoba","vancouver snow forecast december 2026"]
O="wx_search.json"; out=json.load(open(O)) if os.path.exists(O) else {}
OFF=re.compile(r"\b(news|cbc|ctv|global|chek|city ?news|weather network|bbc|nbc|cnn|cbs|fox|abc|news\d|kdka|wx ?news|government|environment canada|pelmorex|castanet|now or never|live)\b",re.I)
CA=re.compile(r"canad|british columbia|\bbc\b|b\.c\.|alberta|calgary|edmonton|vancouver|prairie|manitoba|saskatchewan|ontario|toronto|quebec|atlantic",re.I); WX=re.compile(r"weather|storm|snow|winter|polar vortex|forecast|cold|arctic|blizzard|atmospheric river|el ni|christmas|freez|warm|rain|wind|ice",re.I)
s=session()
try:
    for q in Q:
        if q in out: continue
        d=get_initial_data(s,"https://www.youtube.com/results?search_query="+urllib.parse.quote_plus(q)+R); out[q]=parse_search(d) if d else []; json.dump(out,open(O,"w")); print(q,len(out[q]),flush=True); polite_sleep(2.4,3.7)
    pool={}
    for src in (out,{k:v for k,v in json.load(open("formats.json")).items() if k.startswith("weather")}):
        for k,Rr in src.items():
            for r in Rr or []:
                if CA.search(r["title"]) and WX.search(r["title"]) and not OFF.search(r["channel_name"] or "") and (r.get("length_sec") or 0)>=180: pool.setdefault((r["channel_name"] or "").strip(),r["channel_id"])
    T="tabs_weather.json"; tb=json.load(open(T)); todo=[n for n in pool if n not in tb]; print(len(pool),"small/unknown weather posters;",len(todo),"still to read:",todo,flush=True)
    for n in todo[:26]:
        d=get_initial_data(s,f"https://www.youtube.com/channel/{pool[n]}/videos"); tb[n]=parse_videos_tab(d) if d else {}; json.dump(tb,open(T,"w")); print("  ",n,tb[n].get("subs_text"),len(tb[n].get("videos",[])),flush=True); polite_sleep(2.3,3.5)
except BotCheck as e: print("STOP bot check:",e,flush=True)
print("done",datetime.datetime.now(datetime.UTC).isoformat(),flush=True)
