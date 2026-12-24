"""Fair test: every El Nino winter since 1950 with NOAA index (RONI) of 1.4 or more, chosen by rule, against all other winters. Prairie/West cities first."""
import datetime as dt,statistics as st,re,sys
from past_winters import DATA,anom,coldest_week,C
from strong_el_ninos import EL,PEAK as pk
print('strong El Nino winters (NOAA ONI 1.5+):',[f'{w-1}-{str(w)[2:]} ({pk[w]})' for w in EL])
WEST=['Vancouver','Whitehorse','Calgary','Edmonton','Saskatoon','Regina','Winnipeg']; EAST=['Toronto','Ottawa','Montreal','Halifax']
def month(n,y,m):
    a=dt.date(y,m,1); b=dt.date(y,m,28 if m==2 else 31); x=anom(n,a,b); return st.mean(v[1] for v in x) if len(x)>=24 else None
R={}
for n in WEST+EAST:
    for w in range(1951,2027):
        d,j,f=month(n,w-1,12),month(n,w,1),month(n,w,2); c=coldest_week(n,dt.date(w,1,1),dt.date(w,2,28)) if None not in(j,f) else None
        if c: R[n,w]=(d,j,f,c[0],c[1])
print('\ncity       | El Nino winters: Dec Jan Feb | other winters: Dec Jan Feb | coldest week (median) El Nino vs others | week 10+ below normal: El Nino vs others')
for n in WEST+EAST:
    e=[R[n,w] for w in EL if (n,w) in R and R[n,w][0] is not None]; o=[v for (c,w),v in R.items() if c==n and w not in EL and v[0] is not None]
    g=lambda z,i:st.mean(v[i] for v in z); p=lambda z:sum(v[3]<=-10 for v in z)
    print(f"{n:10} | {g(e,0):+5.1f} {g(e,1):+5.1f} {g(e,2):+5.1f} (n={len(e)}) | {g(o,0):+5.1f} {g(o,1):+5.1f} {g(o,2):+5.1f} (n={len(o)}) | {st.median(v[3] for v in e):6.1f} vs {st.median(v[3] for v in o):6.1f} | {p(e)}/{len(e)} vs {p(o)}/{len(o)} = {p(o)/len(o):.0%}")
print('\neach El Nino winter, Prairie cities: Dec anomaly average | Jan average | Feb average | worst city week')
P=['Calgary','Edmonton','Saskatoon','Regina']
for w in EL:
    z=[(n,R[n,w]) for n in P if (n,w) in R and R[n,w][0] is not None]
    if not z: print(w,'no data'); continue
    b=min(z,key=lambda q:q[1][3]); print(f"  {w-1}-{str(w)[2:]}: Dec {st.mean(q[1][0] for q in z):+5.1f} | Jan {st.mean(q[1][1] for q in z):+5.1f} | Feb {st.mean(q[1][2] for q in z):+5.1f} | {b[0]} {b[1][3]:+.1f} week of {b[1][4]:%b %d}")
print('\nALL winters since 1950 with a mild Prairie December (+3 or more): what January and its worst week did')
k=0; h=0
for w in range(1951,2027):
    z=[(n,R[n,w]) for n in P if (n,w) in R and R[n,w][0] is not None]
    if len(z)<3: continue
    D=st.mean(q[1][0] for q in z)
    if D>=3:
        b=min(z,key=lambda q:q[1][3]); k+=1; h+=b[1][3]<=-10; print(f"  {w-1}-{str(w)[2:]} {'EL NINO' if w in EL else '       '} Dec {D:+5.1f} | Jan {st.mean(q[1][1] for q in z):+5.1f} | worst week {b[0]} {b[1][3]:+.1f}, {b[1][4]:%b %d}")
print(k,'mild Decembers;',h,'were followed by a week 10+ below normal in Jan-Feb')
print('\n2026 so far'); 
for n,_ in C:
    x=anom(n,dt.date(2026,11,1),dt.date(2026,11,30)); y=anom(n,dt.date(2026,12,1),dt.date(2026,12,31)); print(f"  {n:12} Nov {st.mean(v[1] for v in x):+5.1f} ({len(x)} days) | Dec 1-{y[-1][0].day if y else '?'} {st.mean(v[1] for v in y):+5.1f} ({len(y)} days)" if x and y else f'  {n} missing')
