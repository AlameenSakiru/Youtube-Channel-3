"""Full recent upload lists (videos tab) for small Canada-focused channels seen in the crawl: same channel, different topics."""
import sys, json, os, collections
sys.path.insert(0,"/home/user/Youtube-Channel-3/scripts")
from yt_common import *; from channel_scrape import parse_videos_tab
import glob
names=set("""Forgotten Canada|Canadian Geography|Canada Recharted|Alberta Hometowns|Hidden Canada|Northbound Geo|Gord’s Secret Canada|Everything Map|Canada’s Lost West|Canada's Lost West|Canada Unfolded|Hayes Wild|The red Atlas|WashoutLine|Living in Alberta Now|Mortar & Iron|Canada Uncovered By K|Maple Chronicles|Earth Watcher|Lost Canadian Towns|Unseen Canada|The Hidden Provinces|British Columbia Backs|Canada Through Time|End of the Road Canada|British Columbia Fieldnotes|Odd Atlas Files|Okeanos History|Alberta Views|North of Nowhere""".split('|'))
ids={}
import csv
for r in csv.DictReader(open('/home/user/Youtube-Channel-3/data/processed/channels.csv')):
    for n in names:
        if r['name'].startswith(n): ids[r['channel_id']]=r['name']
for f in ('search_rows.json','idea_minnewanka.json','idea_a.json','../demand_2026-12-15/videos_dedup.json'):
    d=json.load(open(f)); it=d.values() if isinstance(d,dict) else [d]
    for rows in it:
        for r in (rows if isinstance(rows,list) else [rows]):
            if not isinstance(r,dict): continue
            nm=r.get('channel_name') or ''
            for n in names:
                if nm.startswith(n) and r.get('channel_id'): ids[r['channel_id']]=nm
print(len(ids),sorted(ids.values()),flush=True)
out=json.load(open('channels.json')) if os.path.exists('channels.json') else {}
s=session()
for cid in ids:
    if cid in out: continue
    try: d=get_initial_data(s,f"https://www.youtube.com/channel/{cid}/videos")
    except BotCheck as e: print('STOP',e); break
    if d: out[cid]=parse_videos_tab(d); json.dump(out,open('channels.json','w'))
    polite_sleep(2.2,3.8)
print('done',len(out))
