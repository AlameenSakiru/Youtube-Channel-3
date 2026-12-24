"""NOAA GEFS (31 members): zonal-mean west wind at 60N, 10 hPa. Below zero = the polar vortex has broken down (standard definition of a major sudden warming). Reads only the one field it needs from NOAA's public files."""
import sys,json,re,time,urllib.request,datetime as dt,statistics as st,os
from concurrent.futures import ThreadPoolExecutor
import eccodes as ec
D=sys.argv[1]; STEP=int(sys.argv[2]) if len(sys.argv)>2 else 48
B=f'https://noaa-gefs-pds.s3.amazonaws.com/gefs.{D}/00/atmos/pgrb2ap5/'
def get(u,rg=None):
    for a in range(3):
        try:
            q=urllib.request.Request(u,headers={'Range':rg} if rg else {}); return urllib.request.urlopen(q,timeout=20).read()
        except Exception as e: err=e; time.sleep(0.5)
    raise err
def one(x):
    m,h=x; f=f'{m}.t00z.pgrb2a.0p50.f{h:03d}'
    try:
        L=get(B+f+'.idx').decode().split('\n'); i=next(k for k,l in enumerate(L) if ':UGRD:10 mb:' in l); a=int(L[i].split(':')[1]); b=int(L[i+1].split(':')[1])-1
        g=ec.codes_new_from_message(get(B+f,f'bytes={a}-{b}')); v=ec.codes_get_values(g); ni=ec.codes_get(g,'Ni'); la=ec.codes_get(g,'latitudeOfFirstGridPointInDegrees'); dj=ec.codes_get(g,'jDirectionIncrementInDegrees'); ec.codes_release(g)
        r=int(round((la-60)/dj)); return m,h,float(v[r*ni:(r+1)*ni].mean())
    except Exception as e: return m,h,None
M=['gec00']+[f'gep{i:02d}' for i in range(1,31)]; H=list(range(0,841,STEP)); t=time.time()
with ThreadPoolExecutor(24) as ex: R=list(ex.map(one,[(m,h) for m in M for h in H]))
U={m:{h:v for mm,h,v in R if mm==m and v is not None} for m in M}; json.dump(U,open(f'pv_{D}.json','w')); print('read',sum(v is not None for *_,v in R),'of',len(R),'fields in',round(time.time()-t),'s')
d0=dt.datetime.strptime(D,'%Y%m%d')
for h in H:
    a=[U[m][h] for m in M if h in U[m]]
    if a: print(f"{(d0+dt.timedelta(hours=h)):%b %d} members {len(a)} | mean {st.mean(a):5.1f} m/s | lowest {min(a):6.1f} | highest {max(a):5.1f} | below zero now: {sum(x<0 for x in a)} | ever so far: {sum(any(U[m].get(k,9)<0 for k in H if k<=h) for m in M)}")
