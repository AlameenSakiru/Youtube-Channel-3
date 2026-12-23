"""23 Dec 2026, second pass: has anyone used the 'ferry that fell over in 1980' hook, or our candidate titles? Search pages only; stops on any bot check."""
import sys, json, urllib.parse, datetime
sys.path.insert(0, "/home/user/Youtube-Channel-3/scripts")
from yt_common import *
from search_scrape import parse_search
Q=[("queen of coquitlam ferry 1980 dry dock","rel",""),("bc ferry fell over dry dock","rel",""),("bc ferries still sailing 1964 ferry","rel",""),("bc ferries","week","&sp=CAMSBAgDEAE%3D"),("vancouver island ferry","month","&sp=CAMSBAgEEAE%3D"),("bc ferries spare ship","rel","")]
s=session(); out={}
try:
    for q,v,sp in Q:
        d=get_initial_data(s,"https://www.youtube.com/results?search_query="+urllib.parse.quote_plus(q)+sp); out[f"{q}|{v}"]=parse_search(d) if d else []
        json.dump(out,open("rows_title.json","w")); polite_sleep(2.6,4.2)
except BotCheck as e: print("STOP bot check:",e)
for k,R in out.items():
    print("==",k,len(R))
    for r in R[:9]: print("  ",r.get("views"),"|",r.get("published_text"),"|",r.get("length_text") or r.get("duration_text"),"|",r["channel_name"],"|",r["title"][:95])
