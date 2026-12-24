"""Renders the 10-second pieces whose photos are already final, while the rest are still downloading."""
import json,os,re,sys
from lib import *
P=json.load(open(REPO+'/photos.json')); src=open('fetch_photos.py').read(); ns={}; exec(src[src.index('WANT = {'):src.index('_x = os.path')],ns)
prev=lambda t:SP+'/prev/'+re.sub(r'[^A-Za-z0-9]+','_',t)[:80]+'.jpg'
for k,t in ns['WANT'].items():
    if k not in P: f=prev(t); P[k]={'file':f if os.path.exists(f) else prev('Saskatchewan winter (3285543549).jpg'),'credit':'PLACEHOLDER '+t}
json.dump(P,open(REPO+'/photos.json','w'),indent=1,ensure_ascii=False)
import render as R
def used(v):
    ks=[getattr(v,'key',None) if type(v).__name__=='Photo' else None, getattr(v,'bg',None)]+list(getattr(v,'keys',[]) or []); ks+=['end'] if type(v).__name__=='EndCard' else []; return [k for k in ks if k]
bad=[(v._start-0.5,v._end+0.1) for v in R.SH if any(P[k]['credit'].startswith('PLACEHOLDER') for k in used(v))]; n=(R.NFR+299)//300
ok=[i for i in range(n) if not any(a<(i+1)*10 and b>i*10 for a,b in bad) and not os.path.exists(f'{SP}/parts/part{i:03d}.mp4')]; print(n,'pieces; ready now',len(ok),ok,flush=True)
if 'go' in sys.argv:
    from multiprocessing import Process
    os.makedirs(SP+'/parts',exist_ok=True); J=[(i,i*300,min(R.NFR,(i+1)*300)) for i in ok]; Q=[Process(target=R.worker,args=(k,J[k::4],SP+'/parts')) for k in range(4)]; [q.start() for q in Q]; [q.join() for q in Q]; print('PREPASS DONE',flush=True)
