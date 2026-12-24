"""NOAA GEFS 2 m temperature for Canadian cities, 31 members, corrected with each city's own recent error (model start value against Environment Canada, 10-22 Dec). Daily value = mean of the 00 and 12 UTC readings."""
import sys,json,time,urllib.request,datetime as dt,statistics as st,csv,io
from concurrent.futures import ThreadPoolExecutor
import eccodes as ec
sys.path.insert(0,'/home/user/Youtube-Channel-3/research/videos/07_january_outlook/data')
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
ID={'Vancouver':'1108395','Whitehorse':'2101303','Yellowknife':'2204101','Calgary':'3031092','Edmonton':'3012216','Saskatoon':'4057152','Regina':'4016566','Winnipeg':'5023227','Toronto':'6158731','Ottawa':'6106001','Montreal':'7025251','Halifax':'8202251',"St. John's":'8403505'}
OB={}
for c,i in ID.items():
    for q in csv.DictReader(io.StringIO(open(f'/home/user/Youtube-Channel-3/research/videos/07_january_outlook/data/eccc_2026/{i}_2026.csv',encoding='utf-8-sig').read())):
        if q.get('Max Temp (°C)') and q.get('Min Temp (°C)'): OB[c,q['Date/Time']]=(float(q['Max Temp (°C)'])+float(q['Min Temp (°C)']))/2
t=time.time(); days=[dt.date(2026,12,10)+dt.timedelta(k) for k in range(13)]
with ThreadPoolExecutor(28) as ex: cal=list(ex.map(lambda x:(x[0],fld(*x[1])),[(d,((d if r=='12' else d+dt.timedelta(1)).strftime('%Y%m%d'),r,'gec00',0)) for d in days for r in('12','00') if (d if r=='12' else d+dt.timedelta(1))<=dt.date(2026,12,23)]))
bias={}
for c in P:
    e=[]
    for d in days:
        v=[o[c] for dd,o in cal if dd==d and o]; 
        if len(v)==2 and (c,d.isoformat()) in OB: e.append(st.mean(v)-OB[c,d.isoformat()])
    bias[c]=(st.mean(e),st.pstdev(e),len(e))
print('model minus observed, 10-22 Dec:',{c:f'{b[0]:+.1f} (spread {b[1]:.1f}, {b[2]} days)' for c,b in bias.items()})
M=['gec00']+[f'gep{i:02d}' for i in range(1,31)]; d0=dt.datetime.strptime(D,'%Y%m%d'); J=[(m,h) for m in M for h in range(12,LAST*24+1,12)]
with ThreadPoolExecutor(32) as ex: R=list(ex.map(lambda x:(x,fld(D,'00',*x)),J))
V={}
for (m,h),o in R:
    if o:
        vt=d0+dt.timedelta(hours=h); day=(vt if vt.hour==12 else vt-dt.timedelta(hours=12)).date()
        for c in P: V.setdefault((c,m,day),[]).append(o[c]-bias[c][0])
out={}
for (c,m,day),v in V.items():
    if len(v)==2: out.setdefault((c,day),[]).append(st.mean(v)-DATA[c][1][min(day.timetuple().tm_yday,365)])
json.dump({f'{c}|{d}':v for (c,d),v in out.items()},open(f't2m_{D}.json','w')); print('fields',sum(o is not None for _,o in R),'of',len(R),'in',round(time.time()-t),'s')
ds=sorted({d for c,d in out}); print('\n5-day averages against normal: middle run (10%..90% of runs)')
for i in range(0,len(ds)-4,5):
    w=ds[i:i+5]; r=[]
    for c in P:
        n=min(len(out[c,d]) for d in w); q=sorted(st.mean(out[c,d][k] for d in w) for k in range(n)); r.append(f'{c[:9]} {st.median(q):+.0f} ({q[int(n*.1)]:+.0f}..{q[int(n*.9)]:+.0f})')
    print(f'{w[0]:%b %d}-{w[-1]:%b %d}: '+' | '.join(r))
