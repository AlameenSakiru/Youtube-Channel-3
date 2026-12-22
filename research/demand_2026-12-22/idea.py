"""All-time + this-month results for exact idea phrases. usage: idea.py out.json q1 q2 ..."""
import sys, json, urllib.parse
sys.path.insert(0, "/home/user/Youtube-Channel-3/scripts")
from yt_common import *; from search_scrape import parse_search
s=session(); out={}
for q in sys.argv[2:]:
    for v,sp in (("rel",""),("year","&sp=CAMSBAgFEAE%3D")):
        d=get_initial_data(s,"https://www.youtube.com/results?search_query="+urllib.parse.quote_plus(q)+sp); r=parse_search(d) if d else []
        out[q+"|"+v]=r; print(f"\n### {q} [{v}] {len(r)}")
        for x in r[:14]: print(f"{x['views'] or 0:>9,} {x['published_text'] or '':>9} {x['length_text'] or '':>7} | {(x['channel_name'] or '')[:22]:22} | {(x['title'] or '')[:105]}")
        polite_sleep(1.5,2.6)
json.dump(out,open(sys.argv[1],"w"),indent=0)
