"""Within-channel test for ferry videos: do BC ferry videos beat these channels' own normal? /videos tab only, one at a time, stops on bot check."""
import sys, json, datetime
sys.path.insert(0, "/home/user/Youtube-Channel-3/scripts")
from yt_common import *
from channel_scrape import parse_videos_tab
ids={}
for f in ('rows.json','rows_title.json','rows_recheck.json'):
    for k,R in json.load(open(f)).items():
        for r in (R if isinstance(R,list) else []):
            if isinstance(r,dict) and r.get('channel_name') and r.get('channel_id'): ids[r['channel_name'].strip()]=r['channel_id']
want=[n for n in ('Carvolth Productions','History of British Columbia','Vancouver City Views','Rain City Infrastructure','BRIX | Calgary & Alberta','MegaBuilds','Old Concession','The Hidden Provinces') if n in ids]; print(want)
s=session(); out={}
try:
    for n in want:
        d=get_initial_data(s,f"https://www.youtube.com/channel/{ids[n]}/videos"); out[n]=parse_videos_tab(d) if d else {}; json.dump(out,open('channels3.json','w')); polite_sleep(2.4,3.6)
except BotCheck as e: print('STOP bot check',e)
print('done',len(out))
