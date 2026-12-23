"""Re-check, 23 Dec 2026 evening: try to beat BC Ferries with alternatives not tested before. Search pages and one channel tab only, one at a time, stops on any bot check. Resumable."""
import sys, os, json, urllib.parse, datetime
sys.path.insert(0, "/home/user/Youtube-Channel-3/scripts")
from yt_common import *
from search_scrape import parse_search
from channel_scrape import parse_videos_tab
M="&sp=CAMSBAgEEAE%3D"; W="&sp=CAMSBAgDEAE%3D"; Y="&sp=CAMSBAgFEAE%3D"
Q=[("bc ferries",W,"week"),("massey tunnel",M,"month"),("pattullo bridge",M,"month"),("surrey langley skytrain",M,"month"),("deerfoot trail calgary",M,"month"),("edmonton lrt",M,"month"),("site c dam",M,"month"),("lions gate bridge",M,"month"),
   ("cascadia earthquake vancouver",M,"month"),("kicking horse canyon",M,"month"),("why banff",M,"month"),("whistler bc",M,"month"),("fraser river",M,"month"),("port mann bridge",M,"month"),("okanagan lake bridge",M,"month"),("calgary green line",M,"month"),
   ("why canada can't build",M,"month"),("jasper alberta",M,"month"),("prince rupert",M,"month"),("fort mcmurray",M,"month"),("why vancouver island",Y,"year"),("ferry fleet breaking down",Y,"year"),("washington state ferries",Y,"year")]
O="rows_recheck.json"; out=json.load(open(O)) if os.path.exists(O) else {}
s=session()
try:
    if "NORTHBOUND" not in out:
        d=get_initial_data(s,"https://www.youtube.com/channel/UCgSNHZF2n8A2zbkThPLY00A/videos"); out["NORTHBOUND"]=parse_videos_tab(d) if d else {}; json.dump(out,open(O,"w")); polite_sleep(2.6,4)
    for q,sp,v in Q:
        k=f"{q}|{v}"
        if k in out: continue
        d=get_initial_data(s,"https://www.youtube.com/results?search_query="+urllib.parse.quote_plus(q)+sp); out[k]=parse_search(d) if d else []; json.dump(out,open(O,"w")); print(k,len(out[k]),flush=True); polite_sleep(2.6,4.2)
except BotCheck as e: print("STOP bot check:",e,flush=True)
print("done",len(out),datetime.datetime.now(datetime.UTC).isoformat(),flush=True)
