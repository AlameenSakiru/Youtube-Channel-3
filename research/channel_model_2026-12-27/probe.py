import sys,json,urllib.parse
sys.path.insert(0,'/home/user/Youtube-Channel-3/scripts')
from yt_common import *
from channel_scrape import parse_videos_tab, parse_about
s=session()
def chans(q):
    d=get_initial_data(s,'https://www.youtube.com/results?search_query='+urllib.parse.quote_plus(q)+'&sp=EgIQAg%3D%3D',tries=1); r=[]
    for c in walk(d,'channelRenderer',[]): r.append((txt(c.get('title')),txt(c.get('subscriberCountText')),txt(c.get('videoCountText')),(c.get('navigationEndpoint',{}).get('browseEndpoint',{}).get('canonicalBaseUrl'))))
    return r
for q in sys.argv[1].split('|'): print(q,'->'); [print('    ',x) for x in chans(q)[:7]]; polite_sleep(1.2,2)
