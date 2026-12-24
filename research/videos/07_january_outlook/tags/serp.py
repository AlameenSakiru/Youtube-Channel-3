"""For each phrase: what does YouTube actually show for it? One search page each, slowly; stops at once if YouTube shows a bot check."""
import sys,os,json,urllib.parse
sys.path.insert(0,'/home/user/Youtube-Channel-3/scripts')
from yt_common import *
from search_scrape import parse_search
O='serp.json'; D=json.load(open(O)) if os.path.exists(O) else {}; s=session()
for q in open(sys.argv[1],encoding='utf8').read().split('\n'):
    q=q.strip()
    if not q or q in D: continue
    try: d=get_initial_data(s,'https://www.youtube.com/results?search_query='+urllib.parse.quote_plus(q))
    except BotCheck as e: print('BOT CHECK, stopping',flush=True); break
    D[q]=[{k:r[k] for k in('title','channel_name','views','age_days_lower','length_sec','video_id')} for r in (parse_search(d) if d else [])]; json.dump(D,open(O,'w'),ensure_ascii=False); polite_sleep()
print('DONE',len(D),flush=True)
