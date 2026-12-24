"""Same dates only (Dec 1-22), Prairie average of Calgary, Edmonton, Saskatoon, Regina against the 1991-2020 normal. Which strong El Nino winters began like 2026? And what followed?"""
import datetime as dt,statistics as st,csv,io
from past_winters import DATA,anom,coldest_week
P={'Calgary':'3031092','Edmonton':'3012216','Saskatoon':'4057152','Regina':'4016566'}
from strong_el_ninos import EL
def now(n,i):
    N=DATA[n][1]; z=[]
    for q in csv.DictReader(io.StringIO(open(f'eccc_2026/{i}_2026.csv',encoding='utf-8-sig').read())):
        a,b,d=q.get('Max Temp (°C)'),q.get('Min Temp (°C)'),dt.date.fromisoformat(q['Date/Time'])
        if a and b and dt.date(2026,12,1)<=d<=dt.date(2026,12,22): z.append((float(a)+float(b))/2-N[min(d.timetuple().tm_yday,365)])
    return st.mean(z)
v26=st.mean(now(n,i) for n,i in P.items()); print(f'2026-27: Dec 1-22 {v26:+.1f}')
def start(y):
    z=[st.mean(v[1] for v in x) for n in P for x in [anom(n,dt.date(y,12,1),dt.date(y,12,22))] if len(x)>=19]; return st.mean(z) if len(z)>=3 else None
def after(w):
    b=None
    for n in P:
        c=coldest_week(n,dt.date(w,1,1),dt.date(w,2,28)); b=min(b or (99,),(c[0],n,c[1])) if c else b
    return b
print('\nstrong El Nino winters by how warm Dec 1-22 was'); 
for w in sorted(EL,key=lambda w:-start(w-1)): b=after(w); print(f"  {w-1}-{str(w)[2:]} start {start(w-1):+.1f} | then worst week {b[1]} {b[0]:+.1f} from {b[2]:%b %d}")
S=[(start(w-1),w,after(w)) for w in range(1951,2027) if start(w-1) is not None]; W=[x for x in S if x[0]>=3]; print(f'\nall winters with a start of +3 or more: {len(W)}; followed by a week 10+ below normal: {sum(x[2][0]<=-10 for x in W)}'); print('  ',[(f'{w-1}-{str(w)[2:]}',round(a,1),round(b[0],1)) for a,w,b in sorted(W,reverse=True)]); print('rank of 2026 start among',len(S)+1,':',1+sum(a>v26 for a,_,_ in S))
print('\nEastern cities: which strong El Nino winters had a week 10+ below normal in Jan-Feb')
for n in ('Toronto','Ottawa','Montreal','Halifax','Vancouver','Winnipeg','Whitehorse'):
    print('  ',n,[(f'{w-1}-{str(w)[2:]}',round(c[0],1),c[1].strftime('%b %d')) for w in EL for c in [coldest_week(n,dt.date(w,1,1),dt.date(w,2,28))] if c and c[0]<=-10])
print('\nNew Brunswick to Alberta, week of Jan 5-11 1998 against normal:',{n:round(st.mean(v[1] for v in anom(n,dt.date(1998,1,5),dt.date(1998,1,11))),1) for n in DATA})
