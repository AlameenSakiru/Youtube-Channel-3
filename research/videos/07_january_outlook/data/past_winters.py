"""What January and February did across Canada in past El Nino winters. Daily airport records (Environment Canada data, via NOAA GHCN-Daily).
Normals: 1991-2020, smoothed. Writes past_winters.csv and recent.csv."""
import csv,os,sys,datetime as dt,collections,statistics as st
import lzma
HERE=os.path.dirname(os.path.abspath(__file__)); RAW=collections.defaultdict(dict)
for r in csv.DictReader(lzma.open(os.path.join(HERE,'stations_tmax_tmin.csv.xz'),'rt')): RAW[r['station']][r['date']]=(float(r['tmax_c']),float(r['tmin_c']))
C=[('Vancouver',['1108447','1108395']),('Whitehorse',['2101300','2101303']),('Yellowknife',['2204100','2204101']),('Calgary',['3031093','3031092']),('Edmonton',['3012205','3012216']),('Saskatoon',['4057120','4057152','4057165']),('Regina',['4016560','4016566','4016699']),('Winnipeg',['5023222','5023227','502S001','5023262']),('Toronto',['6158733','6158731']),('Ottawa',['6106000','6106001']),('Montreal',['7025250','7025251']),('Halifax',['8202250','8202251']),("St. John's",['8403506','8403505']),('Iqaluit',['2402590','2402596','2402592'])]
def load(ids):
    T=collections.defaultdict(dict)
    for i in ids:                                   # earlier ids in the list win when two stations overlap
        for d,v in RAW[i].items():
            if d not in T: T[d]=v
    return {dt.date(int(d[:4]),int(d[4:6]),int(d[6:])):v for d,v in T.items()}
def normals(T):
    by=collections.defaultdict(list)
    for d,(a,b) in T.items():
        if 1991<=d.year<=2020: by[min(d.timetuple().tm_yday,365)].append((a+b)/2)
    m={k:st.mean(v) for k,v in by.items()}; return {k:st.mean(m[(k-1+j)%365+1] for j in range(-15,16) if (k-1+j)%365+1 in m) for k in range(1,366)}
DATA={}
for n,ids in C: T=load(ids); DATA[n]=(T,normals(T))
def anom(n,a,b):
    T,N=DATA[n]; x=[]; d=a
    while d<=b:
        if d in T: x.append((d,sum(T[d])/2-N[min(d.timetuple().tm_yday,365)],T[d][1]))
        d+=dt.timedelta(1)
    return x
def coldest_week(n,a,b):
    x=anom(n,a,b); best=None
    for i in range(len(x)-6):
        if (x[i+6][0]-x[i][0]).days==6:
            m=st.mean(v[1] for v in x[i:i+7]); 
            if best is None or m<best[0]: best=(m,x[i][0])
    return best
W={1973:'1972-73',1983:'1982-83',1998:'1997-98',2016:'2015-16',2024:'2023-24'}
if __name__=='__main__':
    out=[]
    for y,l in W.items():
        print(f'\n{l}: Dec / Jan / Feb against normal | coldest 7 days in Jan-Feb against normal (start) | lowest temperature in Jan-Feb')
        for n,_ in C:
            m=[anom(n,dt.date(y-1,12,1),dt.date(y-1,12,31)),anom(n,dt.date(y,1,1),dt.date(y,1,31)),anom(n,dt.date(y,2,1),dt.date(y,2,28))]
            if min(map(len,m))<25: print(f'   {n:12} not enough data',[len(q) for q in m]); continue
            a=[st.mean(v[1] for v in q) for q in m]; c=coldest_week(n,dt.date(y,1,1),dt.date(y,2,28)); lo=min(m[1]+m[2],key=lambda v:v[2])
            print(f'   {n:12} {a[0]:+5.1f} {a[1]:+5.1f} {a[2]:+5.1f} | {c[0]:+6.1f} ({c[1]:%b %d}) | {lo[2]:6.1f} on {lo[0]:%b %d}'); out.append([l,n,*[round(v,1) for v in a],round(c[0],1),c[1].isoformat(),lo[2],lo[0].isoformat()])
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'past_winters.csv'),'w',newline='') as h: w=csv.writer(h); w.writerow(['winter','city','dec_anom','jan_anom','feb_anom','coldest_week_anom','coldest_week_start','lowest_temp','lowest_date']); w.writerows(out)
