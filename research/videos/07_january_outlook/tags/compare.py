"""Old tags against new tags: how many real Canadian searches does each list cover, and how many tags bring up almost nothing recent?"""
import json,re,statistics as st
from overlap import D,S,OK,ov,top
OLD="canada winter forecast, canada winter forecast 2026-2027, winter forecast 2026 2027 canada, canada winter outlook, el nino canada, el nino 2026 canada winter, super el nino 2026 canada, super el nino canada, el nino western canada, el nino alberta, el nino ontario, el nino atlantic canada, polar vortex canada, polar vortex 2026 canada, alberta winter forecast 2026, january in canada, ice storm 1998, quebec ice storm 1998, edmonton extreme cold".split(', ')
NEW="el nino canada, canada winter forecast, canada winter forecast 2027, el nino 2026 canada winter, el nino alberta, how will el nino affect canada, canada winter weather forecast, winter prediction canada, polar vortex 2026 canada, super el nino 2026 canada, super el nino canada, el nino weather canada, warm winter canada, el nino western canada, el nino update canada, polar vortex canada, alberta winter forecast, el nino ontario, el nino quebec, el nino bc".split(', ')
sug={p.lower() for v in json.load(open('suggestions.json')).values() for p in v}; cost=lambda T:sum(len(t)+(2 if ' ' in t else 0) for t in T)+len(T)-1
T2={q:[x['video_id'] for x in r[:12]] for q,r in D.items()}
def share(a,b): return len(set(T2[a])&set(T2[b]))/min(len(T2[a]),len(T2[b]))
for n,T in (('OLD',OLD),('NEW',NEW)):
    have=[t for t in T if t in T2]; cov=[q for q in OK if any(share(q,t)>=.5 for t in have)]; med=[S[t]['indmed'] for t in have]
    print(f"{n}: {len(T)} tags, {cost(T)} characters | covers {len(cov)} of {len(OK)} real Canadian searches | typical views of recent independent videos across its tags: {int(st.median(med)):,} | tags with under 1,000: {[t for t in have if S[t]['indmed']<1000]}")
    print('   not a search YouTube suggests:',[t for t in T if t not in sug],'| not looked up:',[t for t in T if t not in T2]); print('   real searches still not covered:',[q for q in OK if q not in cov])
