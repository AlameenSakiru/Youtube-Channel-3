"""23 Dec 2026, late: which formats still work for NEW small channels? (1) today's numbers for the new channels that were winning on 2 Dec; (2) recent entrants in the same formats.
Channel /videos tabs and search pages only, one request at a time, stops on any bot check, resumable. Usage: crawl.py winners|entrants"""
import sys, os, json, csv, urllib.parse, datetime
sys.path.insert(0, "/home/user/Youtube-Channel-3/scripts")
from yt_common import *
from search_scrape import parse_search
from channel_scrape import parse_videos_tab
M="&sp=CAMSBAgEEAE%3D"; W="&sp=CAMSBAgDEAE%3D"
WANT=["Homeward Atlas","Life on Earth","Ultima Terra","End of the Road Canada","British Columbia Backstory","Canada’s Lost West","Rakesh Thakare","Unreal World","EDAN CANADA","Indiana, Look Closer","Borderless","Kenya Unmapped","Wild Meridian","The Hidden Region","The Geological Files","Land & Consequence"]
Q=["living in northern canada how people live","living in yukon documentary","living in british columbia 4k documentary","how people live canada arctic 4k","most isolated towns british columbia","weirdest towns alberta","company town british columbia rise and fall","scariest river canada","yukon river documentary","remote canada documentary","haida gwaii documentary","canadian rockies towns","nunavut documentary","northern british columbia"]
mode=sys.argv[1]; O=mode+".json"; out=json.load(open(O)) if os.path.exists(O) else {}
s=session()
try:
    if mode=="winners":
        ids={r["name"].strip():r["channel_id"] for r in csv.DictReader(open("/home/user/Youtube-Channel-3/data/processed/channels.csv"))}
        for n in WANT:
            if n in out: continue
            if n not in ids: print("no id",n); continue
            d=get_initial_data(s,f"https://www.youtube.com/channel/{ids[n]}/videos"); out[n]=parse_videos_tab(d) if d else {}; json.dump(out,open(O,"w")); print(n,"->",out[n].get("name"),out[n].get("subs_text"),len(out[n].get("videos",[])),flush=True); polite_sleep(2.4,3.8)
    else:
        for q in Q:
            for sp,v in ((M,"month"),):
                k=f"{q}|{v}"
                if k in out: continue
                d=get_initial_data(s,"https://www.youtube.com/results?search_query="+urllib.parse.quote_plus(q)+sp); out[k]=parse_search(d) if d else []; json.dump(out,open(O,"w")); print(k,len(out[k]),flush=True); polite_sleep(2.4,3.8)
except BotCheck as e: print("STOP bot check:",e,flush=True)
print("done",mode,len(out),datetime.datetime.now(datetime.UTC).isoformat(),flush=True)
