"""Wind fields from NOAA's GEFS, 23 Dec 2026 00 UTC: jet stream (250 hPa) and polar vortex (10 hPa) now, and the vortex in one run that breaks down by 26 January."""
import json,urllib.request,numpy as np,eccodes as ec,concurrent.futures as cf
UA='DocumentaryResearch/1.0 (one-off data lookup for a documentary; polite, low volume)'; B='https://noaa-gefs-pds.s3.amazonaws.com/gefs.20261223/00/atmos/pgrb2ap5/'
U=json.load(open('/home/user/Youtube-Channel-3/research/videos/07_january_outlook/data/gefs_vortex_20261223.json')); print(list(U)[:4],list(U['c00'])[:3] if 'c00' in U else '')
low=sorted((min((v,int(h)) for h,v in m.items() if int(h)<=816),k) for k,m in U.items())[:4]; print('weakest by 26 Jan:',low)
def rd(u,rng=None): h={'User-Agent':UA}; h.update({'Range':rng} if rng else {}); return urllib.request.urlopen(urllib.request.Request(u,headers=h),timeout=40).read()
def field(mem,step,var,lev):
    f=f'{B}{mem}.t00z.pgrb2a.0p50.f{step:03d}'; L=rd(f+'.idx').decode().splitlines(); i=next(k for k,l in enumerate(L) if f':{var}:{lev} mb:' in l); a=int(L[i].split(':')[1]); b=int(L[i+1].split(':')[1])-1 if i+1<len(L) else ''
    g=ec.codes_new_from_message(rd(f,f'bytes={a}-{b}')); v=ec.codes_get_values(g).reshape(ec.codes_get(g,'Nj'),ec.codes_get(g,'Ni')); ec.codes_release(g); return v.astype(np.float32)
m=low[0][1]; s=low[0][0][1]
J={'u250':('gec00',0,'UGRD',250),'v250':('gec00',0,'VGRD',250),'u10':('gec00',0,'UGRD',10),'v10':('gec00',0,'VGRD',10),'bu10':(m,s,'UGRD',10),'bv10':(m,s,'VGRD',10),'z10':('gec00',0,'HGT',10),'bz10':(m,s,'HGT',10),'z500':('gec00',0,'HGT',500)}
with cf.ThreadPoolExecutor(3) as ex: out=dict(zip(J,ex.map(lambda a:field(*a),J.values())))
np.savez_compressed('gefs/fields.npz',member=m,step=s,**out); print(m,s,{k:(v.shape,round(float(abs(v).max()))) for k,v in out.items()})
