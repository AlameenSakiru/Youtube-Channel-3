"""Winter video title: has anyone used it? Local titles collected today plus three fresh searches (relevance, this month and all time). Stops on a bot check."""
import sys,json,re,difflib,urllib.parse
sys.path.insert(0,"/home/user/Youtube-Channel-3/scripts")
from yt_common import *
from search_scrape import parse_search
C=["When Does Canada's Real Winter Start? What El Niño Means for January","El Niño Delayed Canada's Winter. So When Does the Real Cold Start?","Canada's Real Winter Is Late. What Every Strong El Niño Did in January","When Does Canada's Real Winter Start? The January Outlook, Explained"]
T={}
for f in ('tabs_weather.json',):
    for n,x in json.load(open(f)).items():
        for v in x.get('videos',[]) or []: T[v['title']]=(n,v.get('views'),v.get('published_text'))
for f in ('formats.json','wx_search.json','relevance.json'):
    for k,R in json.load(open(f)).items():
        for r in R or []: T.setdefault(r['title'],(r['channel_name'],r.get('views'),r.get('published_text')))
s=session(); fresh={}
try:
    for q,sp in (("when does canada's real winter start","&sp=EgQIBBAB"),("when does canada's real winter start el nino january",""),("canada january 2027 forecast el nino","&sp=EgQIAxAB")):
        d=get_initial_data(s,"https://www.youtube.com/results?search_query="+urllib.parse.quote_plus(q)+sp); R=parse_search(d) if d else []; fresh[q+sp]=R
        for r in R: T.setdefault(r['title'],(r['channel_name'],r.get('views'),r.get('published_text')))
        polite_sleep(2.4,3.6)
except BotCheck as e: print('STOP bot check',e)
json.dump(fresh,open('title_check.json','w')); print(len(T),'titles compared')
nz=lambda t:re.sub(r"[^a-z0-9 ]"," ",t.lower().replace("ñ","n").replace("'","").replace("’",""))
for c in C:
    z=sorted(((difflib.SequenceMatcher(None,nz(c),nz(t)).ratio(),t,m) for t,m in T.items()),key=lambda x:-x[0])[:3]; print(f"\n{len(c)} chars | {c}"); [print(f"    {a:.2f} {t[:95]} | {m[0]} | {m[1]} | {m[2]}") for a,t,m in z]
print('\nfresh this week on January + El Nino:'); 
for r in sorted(list(fresh.values())[-1],key=lambda r:-(r.get('views') or 0))[:8]: print(f"  {r.get('views') or 0:>8,} {r.get('published_text')} {r.get('length_text')} {r['channel_name'][:22]} | {r['title'][:95]}")
