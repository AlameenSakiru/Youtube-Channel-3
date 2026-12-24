import sys,json,re,difflib,urllib.parse
sys.path.insert(0,"/home/user/Youtube-Channel-3/scripts")
from yt_common import *
from search_scrape import parse_search
C=["Canada's Real Winter Is Late. Here's When It Could Start","El Niño Is Holding Back Canada's Winter. Here's How Long","Canada's Real Winter Hasn't Started. El Niño Is Why"]
T={}
for n,x in json.load(open('tabs_weather.json')).items():
    for v in x.get('videos',[]) or []: T[v['title']]=(n,v.get('views'),v.get('published_text'))
for f in ('formats.json','wx_search.json','relevance.json','title_check.json'):
    for k,R in json.load(open(f)).items():
        for r in R or []: T.setdefault(r['title'],(r['channel_name'],r.get('views'),r.get('published_text')))
s=session(); fr={}
try:
    for q in ("canada's real winter is late here's when it could start","el nino is holding back canada's winter"):
        d=get_initial_data(s,"https://www.youtube.com/results?search_query="+urllib.parse.quote_plus(q)); fr[q]=parse_search(d) if d else []
        for r in fr[q]: T.setdefault(r['title'],(r['channel_name'],r.get('views'),r.get('published_text')))
        polite_sleep(2.4,3.4)
except BotCheck as e: print('STOP bot check',e)
json.dump(fr,open('title_check2.json','w')); nz=lambda t:re.sub(r"[^a-z0-9 ]"," ",t.lower().replace("ñ","n").replace("'","").replace("’",""))
print(len(T),'titles compared')
for c in C:
    z=sorted(((difflib.SequenceMatcher(None,nz(c),nz(t)).ratio(),t,m) for t,m in T.items()),key=lambda x:-x[0])[:4]; print(f"\n{len(c)} chars | {c}"); [print(f"    {a:.2f} {t[:92]} | {m[0]} | {m[1]} | {m[2]}") for a,t,m in z]
