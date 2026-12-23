"""23 Dec 2026: competition + demand check for BC Ferries and every serious rival topic; re-measure evidence channels.
Search pages and channel /videos tabs only (no watch pages). One polite worker. Stops on any bot check. Resumable."""
import sys, os, json, urllib.parse, datetime
sys.path.insert(0, "/home/user/Youtube-Channel-3/scripts")
from yt_common import *
from search_scrape import parse_search
from channel_scrape import parse_videos_tab
OUT="rows.json"; CH="channels.json"
rows=json.load(open(OUT)) if os.path.exists(OUT) else {}
ch=json.load(open(CH)) if os.path.exists(CH) else {}
SP={"rel":"","year":"&sp=CAMSBAgFEAE%3D","month":"&sp=CAMSBAgEEAE%3D","week":"&sp=CAMSBAgDEAE%3D"}
CHANS={"True West Canada":"@TrueWestCanada","Northbound Geo":"channel/UCgSNHZF2n8A2zbkThPLY00A","WashoutLine":"channel/UC5SSP-9UYY2nI9fREDq-HfQ","Canada Recharted":"channel/UC3I3Cc2x4fKta3MlVTacixg"}
Q=[("bc ferries","month"),("bc ferries","year"),("why bc ferries","rel"),("bc ferries breaking down","rel"),("bc ferries problems explained","rel"),("queen of new westminster ferry","rel"),("bc ferries fast ferries fiasco","rel"),("bc ferries china ships","rel"),
   ("calgary water main break","month"),("why calgary water main","rel"),("deerfoot trail","year"),("calgary edmonton train","year"),("trans canada highway british columbia","month"),("highway 1 fraser valley","year"),("malahat highway","year"),
   ("why vancouver","month"),("why bc","month"),("why calgary","month"),("why edmonton","month"),("why alberta","month"),("skytrain vancouver","month"),("coquihalla","month"),("vancouver bridge","month"),("vancouver airport","month"),
   ("victoria bc","month"),("nanaimo","month"),("port of vancouver","year"),("winnipeg","month"),("saskatoon","month"),("kelowna","month")]
s=session()
try:
    for n,u in CHANS.items():
        if n in ch: continue
        d=get_initial_data(s,f"https://www.youtube.com/{u}/videos")
        if d: ch[n]={**parse_videos_tab(d),"fetched":datetime.datetime.now(datetime.UTC).isoformat()}; json.dump(ch,open(CH,"w"))
        polite_sleep(2.5,4.2)
    for q,v in Q:
        k=f"{q}|{v}"
        if k in rows: continue
        d=get_initial_data(s,"https://www.youtube.com/results?search_query="+urllib.parse.quote_plus(q)+SP[v])
        rows[k]=parse_search(d) if d else []; json.dump(rows,open(OUT,"w")); print(k,len(rows[k]),flush=True)
        polite_sleep(2.6,4.4)
except BotCheck as e: print("STOP bot check:",e,flush=True)
print("done",len(rows),len(ch),datetime.datetime.now(datetime.UTC).isoformat(),flush=True)
