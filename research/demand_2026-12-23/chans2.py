"""Within-channel test for the BC Ferries topic: channels that cover many BC/transport subjects."""
import sys, json, os, datetime
sys.path.insert(0,"/home/user/Youtube-Channel-3/scripts")
from yt_common import *; from channel_scrape import parse_videos_tab
r=json.load(open('rows.json')); first=json.load(open('/tmp/claude-0/s/796822948610/scratchpad/first.json'))
want=["History of British Columbi","Carvolth Productions","Flight Across Canada","Structures Unchained","Next Build","Old Concession","Rain City Infrastructu","JustFerries","BRIX"]
ids={}
for rows in list(r.values())+list(first.values()):
    for x in rows:
        for w in want:
            if (x.get('channel_name') or '').startswith(w) and x.get('channel_id'): ids[w]=x['channel_id']
print(ids,flush=True)
out=json.load(open('channels2.json')) if os.path.exists('channels2.json') else {}
s=session()
for w,c in ids.items():
    if w in out: continue
    try: d=get_initial_data(s,f"https://www.youtube.com/channel/{c}/videos")
    except BotCheck as e: print('STOP',e); break
    if d: out[w]=parse_videos_tab(d); json.dump(out,open('channels2.json','w'))
    polite_sleep(2.5,4)
print('done',len(out))
