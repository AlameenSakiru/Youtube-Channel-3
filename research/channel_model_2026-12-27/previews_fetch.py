"""YouTube's own 3-second moving previews: how much do the pictures move, winners against us? Temporary folder only."""
import sys,re,json,os,time,requests,html
sys.path.insert(0,'/home/user/Youtube-Channel-3/scripts')
from yt_common import *
from channel_scrape import parse_videos_tab
CH=sys.argv[1].split('|'); s=session(); M=json.load(open('meta.json')) if os.path.exists('meta.json') else {}
for h in CH:
    r=s.get('https://www.youtube.com/'+h+'/videos',timeout=25); t=r.text; m=re.search(r'var ytInitialData = (\{.*?\});</script>',t,re.S)
    if not m: print(h,'no data',r.status_code); continue
    v=parse_videos_tab(json.loads(m.group(1))); U={}
    for u in re.findall(r'https:\\?/\\?/i\.ytimg\.com\\?/an_webp\\?/[^"]+',t): u=u.replace('\\/','/').encode().decode('unicode_escape') if '\\u' in u else u.replace('\\/','/'); U.setdefault(u.split('/an_webp/')[1].split('/')[0],u)
    L=[x for x in v['videos'] if x['video_id'] in U and (x['length_sec'] or 0)>=180]; L.sort(key=lambda x:-(x['views'] or 0)); L=L[:int(sys.argv[2])]; n=0
    for x in L:
        p=x['video_id']+'.webp'
        if not os.path.exists(p):
            q=requests.get(U[x['video_id']],headers={'User-Agent':UA},timeout=15); time.sleep(.2)
            if q.status_code==200 and len(q.content)>3000: open(p,'wb').write(q.content)
            else: print('  preview failed',q.status_code); continue
        M[x['video_id']]=dict(ch=v['name'].strip(),views=x['views'],title=x['title']); n+=1
    print(h,n,'previews',flush=True); json.dump(M,open('meta.json','w'),ensure_ascii=False); polite_sleep(1.2,2.0)
