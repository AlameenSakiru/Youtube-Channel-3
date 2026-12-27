import sys,json
sys.path.insert(0,'/home/user/Youtube-Channel-3/scripts')
from yt_common import *
from channel_scrape import parse_videos_tab, parse_about
s=session(); out={}
for h in sys.argv[1:]:
    d=get_initial_data(s,f'https://www.youtube.com/{h}/videos',tries=1); v=parse_videos_tab(d) if d else {}; polite_sleep(1.2,2); a=get_initial_data(s,f'https://www.youtube.com/{h}/about',tries=1); v.update(parse_about(a) if a else {}); out[h]=v; polite_sleep(1.2,2)
    print(f"\n=== {v.get('name')} {h} | {v.get('subs_text')} subs | {v.get('videos_text')} videos | joined {v.get('joined_date')} | {v.get('total_views') or 0:,} views in all | {v.get('country')}"); print((v.get('description') or '')[:900])
    for x in v.get('videos',[]): print(f"   {x['views'] or 0:>9,} | {x['published_text']:>10} | {x['length_text'] or '':>7} | {x['title'][:105]}")
json.dump(out,open('leader.json','w'),ensure_ascii=False,indent=0)
