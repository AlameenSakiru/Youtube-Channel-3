import sys,json,os
sys.path.insert(0,'/home/user/Youtube-Channel-3/scripts')
from yt_common import *
from channel_scrape import parse_about
O='ages.json'; D=json.load(open(O)) if os.path.exists(O) else {}; s=session()
for h in sys.argv[1].split():
    if h in D: continue
    try: d=get_initial_data(s,f'https://www.youtube.com/{h}/about',tries=1)
    except BotCheck as e: print('STOP',e); break
    except Exception as e: print(h,'failed',str(e)[:80]); continue
    a=parse_about(d) if d else {}; D[h]={k:a.get(k) for k in('joined_date','total_views','about_subs_text','about_videos_text','country')}; json.dump(D,open(O,'w')); print(h,D[h],flush=True); polite_sleep(1.0,1.8)
