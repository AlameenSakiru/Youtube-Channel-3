"""Like for like, small channels only (under 3,000 subscribers): northern-life videos vs Canadian season-weather videos. Failures included. Videos 2-45 days old."""
import json,re,statistics as st
def subs(t):
    m=re.match(r'([\d.]+)\s*(thousand|million)?',t or ''); return float(m[1])*({'thousand':1e3,'million':1e6}.get(m[2],1)) if m else 0
L={}
for f in ('winners.json','tabs.json','tabs_life.json'):
    for n,x in json.load(open(f)).items():
        if x.get('videos'): L[n]=x
N=re.compile(r"nunavut|baffin|arviat|iqaluit|yukon|whitehorse|dawson|northwest terr|yellowknife|inuvik|tuktoyaktuk|labrador|nunavik|canadian arctic|newfoundland|manitoba|churchill|cape breton|fogo\b|ramea|atlin|haida|northern british columbia",re.I)
P=re.compile(r"\bliv(ing|e|es) |how (people|life)|real life|surviv|\| 4k|travel documentary|YUKON",re.I)
V=[dict(ch=n,subs=subs(x.get('subs_text')),**v) for n,x in L.items() for v in x['videos'] if v.get('views') is not None and 2<=(v.get('age_days_lower') or 0)<=45]
def s(n,z):
    a=[v['views'] for v in z]
    if len(a)<4: print(f'{n:58} only {len(a)}'); return
    print(f"{n:58} n={len(a):3} channels={len({v['ch'] for v in z}):3} median {int(st.median(a)):>7,} | 5K+ {sum(b>=5e3 for b in a)/len(a):4.0%} | 20K+ {sum(b>=2e4 for b in a)/len(a):4.0%}")
S=[v for v in V if v['subs']<3000 and N.search(v['title']) and P.search(v['title']) and (v['length_sec'] or 0)>=600]
s('NORTHERN LIFE, channels under 3K subs, all lengths',S); s('   30+ minutes',[v for v in S if v['length_sec']>=1800]); s('   under 30 minutes',[v for v in S if v['length_sec']<1800]); s('   Yukon',[v for v in S if re.search('yukon|dawson',v['title'],re.I)]); s('   Nunavut',[v for v in S if re.search('nunavut|arviat|iqaluit|baffin',v['title'],re.I)])
ch={}
for v in S: ch.setdefault(v['ch'],[]).append(v)
print(f"   channels with a 20K+ northern video: {sum(max(x['views'] for x in z)>=2e4 for z in ch.values())}/{len(ch)}; past 1,000 subs: {sum(z[0]['subs']>=1000 for z in ch.values())}/{len(ch)}")
for n,z in sorted(ch.items(),key=lambda kv:-max(v['views'] for v in kv[1]))[:30]: 
    allv=[v['views'] for v in V if v['ch']==n]; print(f"      {n[:26]:26} {int(z[0]['subs']):>6,} subs | northern: {', '.join(f'{v['views']:,}' for v in sorted(z,key=lambda v:-v['views'])[:5])} | its usual {int(st.median(allv)):,}")
