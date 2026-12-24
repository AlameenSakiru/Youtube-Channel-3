"""How many of NOAA's 31 model runs show a Prairie week 10+ C below normal? Works for old and new runs. Usage: gefs_backtest.py RUNDATE LASTDAY (e.g. 20261223 20270117).
Each city is corrected with its own recent error: model start values against observations over the 13 days before the run. Daily value = mean of the 00 and 12 UTC readings."""
import sys,json,time,urllib.request,datetime as dt,statistics as st,csv,io
from concurrent.futures import ThreadPoolExecutor
import eccodes as ec
import os
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
D=sys.argv[1]; LAST=int(sys.argv[2])
P={'Vancouver':(49.19,-123.18),'Whitehorse':(60.71,-135.07),'Yellowknife':(62.46,-114.44),'Calgary':(51.11,-114.02),'Edmonton':(53.31,-113.58),'Saskatoon':(52.17,-106.70),'Regina':(50.43,-104.67),'Winnipeg':(49.92,-97.23),'Toronto':(43.68,-79.63),'Ottawa':(45.32,-75.67),'Montreal':(45.47,-73.74),'Halifax':(44.88,-63.51),"St. John's":(47.62,-52.74)}
def get(u,rg=None):
    for a in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers={'Range':rg} if rg else {}),timeout=20).read()
        except Exception as e: err=e; time.sleep(0.4)
    raise err
def fld(day,run,m,h):
    b=f'https://noaa-gefs-pds.s3.amazonaws.com/gefs.{day}/{run}/atmos/pgrb2ap5/{m}.t{run}z.pgrb2a.0p50.f{h:03d}'
    try:
        L=get(b+'.idx').decode().split('\n'); i=next(k for k,l in enumerate(L) if ':TMP:2 m above ground:' in l); a=int(L[i].split(':')[1]); e=int(L[i+1].split(':')[1])-1
        g=ec.codes_new_from_message(get(b,f'bytes={a}-{e}')); v=ec.codes_get_values(g); ec.codes_release(g); o={}
        for c,(la,lo) in P.items():
            y=(90-la)/0.5; x=((lo%360))/0.5; y0,x0=int(y),int(x); fy,fx=y-y0,x-x0; q=lambda r,s:float(v[r*720+(s%720)])
            o[c]=(q(y0,x0)*(1-fy)*(1-fx)+q(y0,x0+1)*(1-fy)*fx+q(y0+1,x0)*fy*(1-fx)+q(y0+1,x0+1)*fy*fx)-273.15
        return o
    except Exception as ex: return None
from past_winters import DATA
END=dt.datetime.strptime(sys.argv[2],'%Y%m%d'); d0=dt.datetime.strptime(D,'%Y%m%d'); LAST=(END-d0).days
P={k:v for k,v in P.items() if k in('Calgary','Edmonton','Saskatoon','Regina')}
NOW={}
for c,i in {'Calgary':'3031092','Edmonton':'3012216','Saskatoon':'4057152','Regina':'4016566'}.items():      # 2026 comes from Environment Canada's own files
    for q in csv.DictReader(io.StringIO(open(f'{HERE}/eccc_2026/{i}_2026.csv',encoding='utf-8-sig').read())):
        if q.get('Max Temp (°C)') and q.get('Min Temp (°C)'): NOW[c,q['Date/Time']]=(float(q['Max Temp (°C)'])+float(q['Min Temp (°C)']))/2
def obs(c,d):
    if (c,d.isoformat()) in NOW: return NOW[c,d.isoformat()]
    t=DATA[c][0].get(d); return sum(t)/2 if t else None
t=time.time(); days=[d0.date()-dt.timedelta(k) for k in range(13,0,-1)]
jobs=[(d,((d if r=='12' else d+dt.timedelta(1)).strftime('%Y%m%d'),r,'gec00',0)) for d in days for r in('12','00')]
with ThreadPoolExecutor(28) as ex: cal=list(ex.map(lambda x:(x[0],fld(*x[1])),jobs))
bias={}
for c in P:
    e=[st.mean(v)-obs(c,d) for d in days for v in [[o[c] for dd,o in cal if dd==d and o]] if len(v)==2 and obs(c,d) is not None]; bias[c]=st.mean(e) if e else 0
M=['gec00']+[f'gep{i:02d}' for i in range(1,31)]; J=[(m,h) for m in M for h in range(12,LAST*24+13,12)]
with ThreadPoolExecutor(32) as ex: R=list(ex.map(lambda x:(x,fld(D,'00',*x)),J))
V={}
for (m,h),o in R:
    if o:
        vt=d0+dt.timedelta(hours=h); day=(vt if vt.hour==12 else vt-dt.timedelta(hours=12)).date()
        for c in P: V.setdefault((c,m,day),[]).append(o[c]-bias[c])
W={}
for (c,m,day),v in V.items():
    if len(v)==2: W[c,m,day]=st.mean(v)-DATA[c][1][min(day.timetuple().tm_yday,365)]
ds=sorted({k[2] for k in W}); r={}
for thr in (-5,-8,-10):
    r[thr]=[m for m in M if any(all((c,m,d) in W for d in ds[i:i+7]) and st.mean(W[c,m,d] for d in ds[i:i+7])<=thr for c in P for i in range(len(ds)-6))]
wk=sorted(min(st.mean(W[c,m,d] for d in ds[i:i+7]) for c in P for i in range(len(ds)-6) if all((c,m,d) in W for d in ds[i:i+7])) for m in M)
print(f"run of {d0:%d %b %Y}, days to {ds[-1]:%d %b}: runs with a Prairie week 10+ below normal {len(r[-10])}/31, 8+ {len(r[-8])}/31, 5+ {len(r[-5])}/31 | coldest week in the middle run {st.median(wk):+.1f}, in the coldest run {wk[0]:+.1f} | bias used {({k:round(v,1) for k,v in bias.items()})} | {sum(o is not None for _,o in R)}/{len(R)} fields {time.time()-t:.0f}s")
# every run's coldest Prairie city, 7-day average against normal, by the day the week starts (used for the video's 31-line chart)
O={m:{ds[i].isoformat():round(min(st.mean(W[c,m,d] for d in ds[i:i+7]) for c in P if all((c,m,d) in W for d in ds[i:i+7])),2) for i in range(len(ds)-6) if any(all((c,m,d) in W for d in ds[i:i+7]) for c in P)} for m in M}
json.dump(O,open(f'{HERE}/members_{D}.json','w'))
