"""Fair odds for the 'how people live in [place]' format: every such video found by the RELEVANCE searches plus the entrant searches, 2-35 days old, 10+ minutes, news removed."""
import json,re,statistics as st,collections
seen={}
for f in ('relevance.json','entrants.json'):
    for k,R in json.load(open(f)).items():
        for r in R or []:
            if r.get('video_id'): r=dict(r); r['src']=f; seen.setdefault(r['video_id'],r)
NEWS=re.compile(r"\b(news|cbc|ctv|global|chek|city ?news|aptn|tv\b|weather|bbc|nbc|cnn|nfb)",re.I)
P=re.compile(r"\bliv(ing|e|es) (in|on)\b|how (people|life|do people|do humans|\d|canadians)|real life|(people|humans) (still )?(live|stay|survive)|NUNAVUT|YUKON \||why .* stay",re.I)
PL=[('Nunavut / Baffin / Arviat',r'nunavut|baffin|arviat|iqaluit'),('Yukon',r'yukon|whitehorse|dawson'),('Northwest Territories',r'northwest terr|yellowknife|inuvik|tuktoyaktuk'),('Newfoundland',r'newfoundland'),('Labrador / Nunavik',r'labrador|nunavik'),('Churchill / Manitoba',r'churchill|manitoba'),('British Columbia / Vancouver Is. / Haida Gwaii',r'british columbia|vancouver island|haida|\bbc\b'),('Alberta / Rockies',r'alberta|rockies|banff|jasper'),('Ontario',r'ontario'),('Canada in general',r'canad'),('Alaska',r'alaska|nome|utqia|unalaska|kodiak|barrow|whittier')]
Z=[r for r in seen.values() if r.get('views') is not None and (r.get('length_sec') or 0)>=600 and 2<=(r.get('age_days_lower') or 0)<=35 and P.search(r['title']) and not NEWS.search(r['channel_name'] or '')]
used=set(); print(len(Z),'videos from',len({r['channel_name'] for r in Z}),'channels')
def s(n,z):
    a=sorted((r['views'] for r in z),reverse=True)
    if not a: print(f'{n:48} none'); return
    print(f"{n:48} n={len(a):3} channels={len({r['channel_name'] for r in z}):3} median {int(st.median(a)):>6,} | 1K+ {sum(b>=1e3 for b in a)/len(a):4.0%} | 5K+ {sum(b>=5e3 for b in a)/len(a):4.0%} | 20K+ {sum(b>=2e4 for b in a)/len(a):4.0%} | top: {', '.join(f'{b:,}' for b in a[:4])}")
CAN=[]
for n,p in PL:
    z=[r for r in Z if r['video_id'] not in used and re.search(p,r['title'],re.I)]; used|={r['video_id'] for r in z}; s(n,z); CAN+=z if n!='Alaska' else []
s('ALL CANADA',CAN); s('   remote North only (Nunavut, Yukon, NWT, Lab.)',[r for r in CAN if re.search(PL[0][1]+'|'+PL[1][1]+'|'+PL[2][1]+'|'+PL[4][1],r['title'],re.I)])
json.dump([{k:r[k] for k in ('views','title','channel_name','channel_id','published_text','age_days_lower','length_text')} for r in CAN],open('canada_living_attempts.json','w'),indent=0,ensure_ascii=False)
