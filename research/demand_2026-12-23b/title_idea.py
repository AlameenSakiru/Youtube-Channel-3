"""What does the winning statement SAY? New small Canadian weather channels, season videos only (no storm numbers), 2-45 days old. Each idea: how many channels tried it, how many got a 20K+ video."""
import json,re,statistics as st
T=json.load(open('tabs_weather.json'))
NEW=["Sleetly Canada","Jet Stream Canada","IsobarWeatherCanada","Crazy Weather Canada","Canada Weather Watch","Isobar Report","True Latitude","Canada Weather Now","Windchill Weather Canada","Canada Weather Forecast","alaiya","Canada Weather Today","Canada Weather","Cinaika Weather","Atlantic Weather Watch","Winter Alert Canada","Snowfall Science Lab","Canada Weather Daily"]
S=re.compile(r"winter|snow|cold|freeze|vortex|el ni|january|forecast|weather",re.I); X=re.compile(r"\d+ ?(cm|mm|km)|alert|warning|tonight",re.I)
A=[]
for n in NEW:
    V=[v for v in T.get(n,{}).get('videos',[]) if v.get('views') is not None and (v.get('length_sec') or 0)>=180 and 2<=(v.get('age_days_lower') or 0)<=45]
    if len(V)<3: continue
    m=max(50,st.median(v['views'] for v in V)); A+=[dict(ch=n,rel=v['views']/m,**v) for v in V if S.search(v['title']) and not X.search(v['title'])]
print(len(A),'season videos from',len({v['ch'] for v in A}),'channels')
I=[('two forces fighting (El Nino against the vortex or cold)',r"two forces|two ways| vs\.? |versus|\bwin\??$|fighting|isn.t done|lost ground|locked behind|broken polar vortex|one way back"),
   ('the polar vortex is doing something',r"vortex"),('El Nino is doing something',r"el ni"),
   ('the forecast just changed',r"just (got|changed|took|turned|shifted|flipped|split|came|became)|flipped|about to|u-turn|updated"),
   ('winter pushed back, late, missing',r"pushed back|is late|running late|missing|held back|so late|too warm|never started"),
   ('one bad week, a hidden danger',r"brutal|hide|hiding|catch|danger|hidden"),('January',r"january")]
for n,p in I:
    z=[v for v in A if re.search(p,v['title'],re.I)]; ch={}
    for v in z: ch.setdefault(v['ch'],[]).append(v['views'])
    a=[v['views'] for v in z]; print(f"\n{n}\n   videos {len(a)} | median {int(st.median(a)):,} | 20K+ {sum(b>=2e4 for b in a)/len(a):.0%} | channels {len(ch)}, with a hit {sum(max(x)>=2e4 for x in ch.values())} | vs own normal {st.median(v['rel'] for v in z):.1f}x")
    for v in sorted(z,key=lambda v:-v['views'])[:6]: print(f"      {v['views']:>9,} {v['published_text']:>8} {v['ch'][:20]:20} {v['title'][:92]}")
