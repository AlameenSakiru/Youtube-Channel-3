"""Does the ORDER matter? New small Canadian weather channels: question first vs fact first, in views and against each channel's own normal. Videos 2-45 days old, failures included."""
import json,re,statistics as st
T=json.load(open('tabs_weather.json'))
NEW=["Sleetly Canada","Jet Stream Canada","IsobarWeatherCanada","Crazy Weather Canada","Canada Weather Watch","Isobar Report","True Latitude","Canada Weather Now","Windchill Weather Canada","Canada Weather Forecast","alaiya","Canada Weather Today","Canada Weather","Cinaika Weather","Atlantic Weather Watch","Winter Alert Canada","Snowfall Science Lab","Canada Weather Daily"]
GOOD=NEW[:7]; A=[]
for n in NEW:
    V=[v for v in T.get(n,{}).get('videos',[]) if v.get('views') is not None and (v.get('length_sec') or 0)>=180 and 2<=(v.get('age_days_lower') or 0)<=45]
    if len(V)<3: continue
    m=max(50,st.median(v['views'] for v in V)); A+=[dict(ch=n,rel=v['views']/m,**v) for v in V]
QW=r"^\W*(when|will|could|is|are|does|do|did|why|how|what|where|which|can|should|has|have)\b"
def form(t):
    first=re.match(QW,t,re.I) is not None; q='?' in t; two=re.search(r"(\.\.\.|…|\. |— |\? )\s*\S",t) is not None
    if first: return 'question first'
    if q: return 'fact first, then a question'
    return 'fact first, then a second fact' if two else 'one plain statement'
def s(n,z):
    a=[v['views'] for v in z]
    if len(a)<3: print(f"   {n:34} only {len(a)}"); return
    print(f"   {n:34} n={len(a):3} channels={len({v['ch'] for v in z}):2} median {int(st.median(a)):>7,} | 20K+ {sum(b>=2e4 for b in a)/len(a):4.0%} | vs own normal {st.median(v['rel'] for v in z):.2f}x")
F=['question first','fact first, then a question','fact first, then a second fact','one plain statement']
print('ALL new weather channels'); [s(f,[v for v in A if form(v['title'])==f]) for f in F]
print('the 7 good channels only'); [s(f,[v for v in A if form(v['title'])==f and v['ch'] in GOOD]) for f in F]
S=re.compile(r"winter|snow|cold|freeze|vortex|el ni|january",re.I); X=re.compile(r"\d+ ?(cm|mm|km)|alert|warning|tonight",re.I)
z=[v for v in A if v['ch'] in GOOD and S.search(v['title']) and not X.search(v['title'])]; print('the 7 good channels, season videos only'); [s(f,[v for v in z if form(v['title'])==f]) for f in F]
print('\nquestion first, season (best to worst)'); [print(f"   {v['views']:>9,} {v['rel']:5.1f}x {v['ch'][:20]:20} {v['title'][:92]}") for v in sorted([v for v in z if form(v['title'])=='question first'],key=lambda v:-v['views'])]
print('\nfact first, then a question, season (top 14)'); [print(f"   {v['views']:>9,} {v['rel']:5.1f}x {v['ch'][:20]:20} {v['title'][:92]}") for v in sorted([v for v in z if form(v['title'])=='fact first, then a question'],key=lambda v:-v['views'])[:14]]
print('\nstarts with "Canada\'s"'); s("starts with Canada's",[v for v in z if re.match(r"\W*canada.s",v['title'],re.I)]); s("does not",[v for v in z if not re.match(r"\W*canada.s",v['title'],re.I)])
for a,b in ((0,50),(50,62),(62,75),(75,200)): s(f'{a}-{b} characters',[v for v in z if a<=len(v['title'])<b])
