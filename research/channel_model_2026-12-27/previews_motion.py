import json,os,sys,numpy as np,cv2,statistics as st
from PIL import Image,ImageSequence,ImageDraw,ImageFont
M=json.load(open('meta.json')); R=[]
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',13)
def fr(p):
    im=Image.open(p); o=[];d=[]
    for f in ImageSequence.Iterator(im): o.append(np.asarray(f.convert('RGB').resize((320,180)))); d.append(f.info.get('duration',0))
    return o,sum(d)
for i,m in M.items():
    p=i+'.webp'
    if not os.path.exists(p): continue
    o,d=fr(p); g=[cv2.cvtColor(x,cv2.COLOR_RGB2GRAY) for x in o]; diff=[float(np.abs(a.astype(int)-b.astype(int)).mean()) for a,b in zip(g,g[1:])]; cut=[k for k,x in enumerate(diff) if x>22]
    fl=[]
    for k in range(0,len(g)-1,max(1,len(g)//10)):
        if k in cut: continue
        w=cv2.calcOpticalFlowFarneback(g[k],g[k+1],None,.5,3,21,3,5,1.2,0); fl.append(float(np.percentile(np.hypot(w[...,0],w[...,1]),90)))
    R.append((m['ch'],i,m['views'],len(o),d,st.median([x for k,x in enumerate(diff) if k not in cut] or [0]),len(cut),st.median(fl or [0]),m['title']))
json.dump(R,open('motion.json','w')); print('frames per preview',sorted({r[3] for r in R}),'length ms',sorted({r[4] for r in R})[:5])
for c in dict.fromkeys(r[0] for r in R):
    a=[r for r in R if r[0]==c]; print(f"{c:22} {len(a)} previews | picture change per frame {st.median(r[5] for r in a):5.2f} | movement {st.median(r[7] for r in a):5.2f} px | cuts in 3 s {sum(r[6] for r in a)/len(a):.1f}")
def sheet(chs,out,cols=2,k=6):
    A=[r for c in chs for r in R if r[0]==c]; w,h=158,89; S=Image.new('RGB',(cols*(k*w+12)+8,((len(A)+cols-1)//cols)*(h+22)+8),'#111'); d=ImageDraw.Draw(S)
    for n,r in enumerate(A):
        o,_=fr(r[1]+'.webp'); x=6+n%cols*(k*w+12); y=6+n//cols*(h+22)
        for j in range(k): S.paste(Image.fromarray(o[min(len(o)-1,j*(len(o)-1)//(k-1))]).resize((w,h)),(x+j*w,y))
        d.text((x+2,y+h+3),f"{r[2]:,} {r[0][:15]}: {r[8][:70]}",font=F,fill='#ffd84d')
    S.save(out); print(out,S.size)
sheet(['True West Canada','Sleetly Canada'],'p1.png'); sheet(['Northbound Geo','Jet Stream Canada'],'p2.png'); sheet(["Hidden Canada",'True Latitude','Canada Weather Watch'],'p3.png')
