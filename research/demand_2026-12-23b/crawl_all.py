"""The fair test: search 'this month' sorted by RELEVANCE (not by views), so failed copies show up too. One request at a time; stops on a bot check; resumable."""
import sys, os, json, urllib.parse, datetime
sys.path.insert(0, "/home/user/Youtube-Channel-3/scripts")
from yt_common import *
from search_scrape import parse_search
R="&sp=EgQIBBAB"   # upload date: this month, type: video, sort: relevance
Q=["living in yukon how people live","living in northwest territories how people live","living in nunavut how people live","living in northern british columbia how people live","living in labrador how people live","living in newfoundland how people live 4k","living in remote alaska how people live 4k","how people live remote canada 4k documentary","living in the canadian rockies how people live","living in haida gwaii","living in inuvik tuktoyaktuk","living in northern ontario how people live","living in churchill manitoba","wild canada 4k nature documentary","4k nature documentary 2 hours"]
O="relevance.json"; out=json.load(open(O)) if os.path.exists(O) else {}
s=session()
try:
    for q in Q:
        if q in out: continue
        d=get_initial_data(s,"https://www.youtube.com/results?search_query="+urllib.parse.quote_plus(q)+R); out[q]=parse_search(d) if d else []; json.dump(out,open(O,"w")); print(q,len(out[q]),flush=True); polite_sleep(2.5,3.9)
except BotCheck as e: print("STOP bot check:",e,flush=True)
print("done",len(out),datetime.datetime.now(datetime.UTC).isoformat(),flush=True)
