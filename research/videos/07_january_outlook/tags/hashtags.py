"""What each hashtag page on YouTube holds: how many videos use it, and whether the first ones are Canadian winter videos."""
import sys,json,re
sys.path.insert(0,'/home/user/Youtube-Channel-3/scripts')
from yt_common import *
s=session(); out={}
for h in ('elnino','canadaweather','canadawinter','winterforecast','superelnino','polarvortex','canada','canadianwinter'):
    try: d=get_initial_data(s,'https://www.youtube.com/hashtag/'+h,tries=1)
    except BotCheck: print('BOT CHECK, stopping'); break
    except Exception as e: print(h,'could not be read:',str(e)[:90]); continue
    t=json.dumps(d,ensure_ascii=False); n=re.search(r'"([\d.,]+[KMB]?) videos?"',t); c=re.search(r'"([\d.,]+[KMB]?) channels?"',t); i=re.search(r'([\d.,]+[KMB]? videos?)[^"]{0,6}([\d.,]+[KMB]? channels?)',t)
    T=[txt(v.get('title')) for v in walk(d,'videoRenderer',[])][:20]; T=[x for x in T if x]; ca=sum(bool(re.search('canad|alberta|ontario|toronto|calgary|edmonton|prairie',x,re.I)) for x in T); out[h]=dict(info=(i.group(0) if i else (n.group(0) if n else None)),titles=T,canadian=ca); print(f"#{h:16} {out[h]['info']} | first {len(T)} videos: {ca} Canadian | e.g. {T[:2]}",flush=True); polite_sleep(1.5,2.5)
json.dump(out,open('hashtags.json','w'),ensure_ascii=False,indent=0)
