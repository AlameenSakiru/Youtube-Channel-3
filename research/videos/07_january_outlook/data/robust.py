"""Stress tests: other thresholds, only since 1980, a moving normal instead of 1991-2020, and whether a vortex breakdown really brings Prairie cold."""
import datetime as dt,statistics as st,re
from past_winters import DATA,anom,coldest_week
from strong_el_ninos import EL
P=['Calgary','Edmonton','Saskatoon','Regina']
CW={(n,w):coldest_week(n,dt.date(w,1,1),dt.date(w,2,28)) for n in P for w in range(1951,2027)}
def worst(w):
    z=[(CW[n,w][0],n,CW[n,w][1]) for n in P if CW.get((n,w))]; return min(z) if len(z)>=3 else None
B={w:worst(w) for w in range(1951,2027)}; B={w:b for w,b in B.items() if b}
print('threshold | any Prairie city had such a week: El Nino winters vs others')
for t in (-8,-10,-12,-15):
    e=[b for w,b in B.items() if w in EL]; o=[b for w,b in B.items() if w not in EL]; print(f"  {t}: {sum(b[0]<=t for b in e)}/{len(e)} vs {sum(b[0]<=t for b in o)}/{len(o)} = {sum(b[0]<=t for b in o)/len(o):.0%}")
e=[w for w in B if w in EL and w>=1981]; o=[w for w in B if w not in EL and w>=1981]; print('since 1981, -10:',sum(B[w][0]<=-10 for w in e),'/',len(e),'vs',sum(B[w][0]<=-10 for w in o),'/',len(o),f"= {sum(B[w][0]<=-10 for w in o)/len(o):.0%}")
print('\nEl Nino winters that did get one, start of the worst week:',[(f'{w-1}-{str(w)[2:]}',B[w][1],round(B[w][0],1),B[w][2].strftime('%b %d')) for w in EL if B[w][0]<=-10])
o10=[B[w][2] for w in B if w not in EL and B[w][0]<=-10]; print('other winters: share whose worst week began Jan 1-15:',sum(d.month==1 and d.day<=15 for d in o10),'of',len(o10))
# earlier baseline: recompute 1965-66, 1972-73 against 1951-1980 normals
def norm(n,a,b):
    import collections
    T=DATA[n][0]; by=collections.defaultdict(list)
    for d,(x,y) in T.items():
        if a<=d.year<=b: by[min(d.timetuple().tm_yday,365)].append((x+y)/2)
    m={k:st.mean(v) for k,v in by.items()}; return {k:st.mean(m[(k-1+j)%365+1] for j in range(-15,16) if (k-1+j)%365+1 in m) for k in range(1,366)}
print('\nagainst the normals of their own time (1951-1980):')
for n in ('Calgary','Saskatoon','Regina'):
    N=norm(n,1951,1980); T=DATA[n][0]
    for w in (1958,1966,1973):
        best=None; D=[dt.date(w,1,1)+dt.timedelta(k) for k in range(59)]
        for i in range(len(D)-6):
            z=D[i:i+7]
            if all(d in T for d in z):
                m=st.mean(sum(T[d])/2-N[min(d.timetuple().tm_yday,365)] for d in z); best=min(best or (99,),(m,z[0]))
        print('  ',n,f'{w-1}-{str(w)[2:]}',round(best[0],1),best[1].strftime('%b %d'))
