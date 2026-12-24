"""Same fair count for 'how people live in the Canadian North': tabs of the small or unknown channels that tried it this month. One request at a time; stops on a bot check; resumable."""
import sys, os, json, re, datetime
sys.path.insert(0, "/home/user/Youtube-Channel-3/scripts")
from yt_common import *
from channel_scrape import parse_videos_tab
Z=json.load(open('canada_living_attempts.json')); N=re.compile(r'nunavut|baffin|arviat|iqaluit|yukon|whitehorse|dawson|northwest terr|yellowknife|inuvik|tuktoyaktuk|labrador|nunavik',re.I)
SKIP={'MeatEater','RocketQuiz','The Rojas Family Diaries'}
have=set(json.load(open('tabs.json')))|set(json.load(open('winners.json')))
pool={}
for r in Z:
    if N.search(r['title']) and r['channel_name'].strip() not in SKIP|have: pool.setdefault(r['channel_name'].strip(),r['channel_id'])
T='tabs_life.json'; tb=json.load(open(T)) if os.path.exists(T) else {}; s=session(); print(len(pool),'to read',flush=True)
try:
    for n,i in list(pool.items())[:30]:
        if n in tb: continue
        d=get_initial_data(s,f"https://www.youtube.com/channel/{i}/videos"); tb[n]=parse_videos_tab(d) if d else {}; json.dump(tb,open(T,'w')); print(n,tb[n].get('subs_text'),len(tb[n].get('videos',[])),flush=True); polite_sleep(2.3,3.5)
except BotCheck as e: print('STOP bot check',e,flush=True)
print('done',len(tb),flush=True)
