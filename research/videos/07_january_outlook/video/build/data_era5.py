"""Hourly 2 m air temperature (ERA5) over North America for the two January cold waves. Reads only the needed pieces of the public files."""
import h5py,sys,zlib,numpy as np,urllib.request,concurrent.futures as cf,datetime as dt,os
from data_era5_reader import R,UA
ym,l,d0,d1=sys.argv[1:5]; d0,d1=int(d0),int(d1); U=f'https://nsf-ncar-era5.s3.amazonaws.com/e5.oper.an.sfc/{ym}/e5.oper.an.sfc.128_167_2t.ll025sc.{l}.nc'
r=R(U); h=h5py.File(r,'r'); v=h['VAR_2T']; C=v.chunks; t0,t1=(d0-1)*24,d1*24; Y0,Y1,X0,X1=20,236,700,1280     # lat 85..31 N, lon 175 E..320 E (40 W)
want={}
for i in range(v.id.get_num_chunks()):
    q=v.id.get_chunk_info(i); a,b,c=q.chunk_offset
    if a<t1 and a+C[0]>t0 and b<Y1 and b+C[1]>Y0 and c<X1 and c+C[2]>X0: want[(a,b,c)]=(q.byte_offset,q.size,q.filter_mask)
out=np.full((t1-t0,Y1-Y0,X1-X0),np.nan,np.float32); print(ym,len(want),'pieces',round(sum(x[1] for x in want.values())/1e6),'MB',flush=True)
def g(k):
    o,n,m=want[k]
    for _ in range(4):
        try: b=urllib.request.urlopen(urllib.request.Request(U,headers={'User-Agent':UA,'Range':f'bytes={o}-{o+n-1}'}),timeout=60).read(); break
        except Exception as e: err=e
    else: raise err
    b=np.frombuffer(zlib.decompress(b),np.uint8).reshape(4,-1).T.tobytes(); return k,np.frombuffer(b,'<f4').reshape(C)
with cf.ThreadPoolExecutor(6) as ex:
    for (a,b,c),z in ex.map(g,want):
        ta,tb=max(a,t0),min(a+C[0],t1); ya,yb=max(b,Y0),min(b+C[1],Y1); xa,xb=max(c,X0),min(c+C[2],X1)
        out[ta-t0:tb-t0,ya-Y0:yb-Y0,xa-X0:xb-X0]=z[ta-a:tb-a,ya-b:yb-b,xa-c:xb-c]
out-=273.15; print('missing',int(np.isnan(out).sum()),'range',out.min(),out.max()); np.savez_compressed(f'era5/t2m_{ym}.npz',t=out.astype(np.float16),lat=90-0.25*np.arange(Y0,Y1),lon=0.25*np.arange(X0,X1),start=f'{ym[:4]}-{ym[4:]}-{d0:02d}T00')
sys.stdout.flush(); os._exit(0)
