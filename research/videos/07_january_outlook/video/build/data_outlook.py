"""Line up Environment Canada's outlook image with real coordinates (polar stereographic fit against coastlines and borders), then read the forecast class at every point of a 0.25 degree grid."""
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt as edt
from scipy.optimize import minimize
from mpl_toolkits.basemap import Basemap
im=np.array(Image.open('eccc.png').convert('RGB')).astype(int); H,W=im.shape[:2]
blk=(im.sum(2)<120); m=np.zeros_like(blk); m[50:478,3:660]=True; blk&=m; dist=np.minimum(edt(~blk),12)
b=Basemap(projection='cyl',llcrnrlat=40,urcrnrlat=84,llcrnrlon=-142,urcrnrlon=-50,resolution='l',area_thresh=3000)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; plt.figure(); b.drawstates(); b.drawcountries()
P=[np.array(s) for s in b.coastsegs]+[np.array(s) for s in b.statesegs]+[np.array(s) for s in b.cntrysegs]
P=np.concatenate([p for p in P if len(p)>8]); P=P[(P[:,1]>49.2)&(P[:,1]<72)&(P[:,0]>-139)&(P[:,0]<-62)]; P=P[::3]; print('points',len(P))
def proj(lon,lat,p):
    l0,k,x0,y0=p; r=k*np.tan(np.pi/4-np.radians(lat)/2); t=np.radians(lon-l0); return x0+r*np.sin(t),y0+r*np.cos(t)
# first guess from province corners
C=[(-110,60,214,316),(-110,49,216,440),(-120,60,148,302),(-101.36,49,279,437)]
f0=lambda p:sum((proj(a,b_,p)[0]-x)**2+(proj(a,b_,p)[1]-y)**2 for a,b_,x,y in C); g=minimize(f0,[-110,1000,214,60],method='Nelder-Mead',options=dict(maxiter=8000,maxfev=8000,xatol=1e-4,fatol=1e-6)); print('corners',g.x.round(2),'rms',round((g.fun/8)**.5,2))
def f(p):
    x,y=proj(P[:,0],P[:,1],p); i=np.clip(y.round().astype(int),0,H-1); j=np.clip(x.round().astype(int),0,W-1); return dist[i,j].mean()
q=minimize(f,g.x,method='Nelder-Mead',options=dict(maxiter=4000,maxfev=4000,initial_simplex=[g.x]+[g.x+d for d in np.diag([1.5,15,4,4])])); print('fit',q.x.round(3),'mean distance to a drawn line (px)',round(q.fun,2),'was',round(f(g.x),2))
CL={(243,205,0):45,(232,156,54):55,(217,121,38):65,(225,91,20):75,(202,35,43):85,(167,18,24):95,(153,146,171):0}
K=np.full((H,W),-1); 
for c,v in CL.items(): K[(abs(im-np.array(c)).sum(2)<14)]=v
K[:48]=-1; K[478:]=-1; ok=K>=0; d,(iy,ix)=edt(~ok,return_indices=True); F=K[iy,ix]; F[d>3]=-1
lat=np.arange(84,40.9,-0.25); lon=np.arange(-142,-48.9,0.25); LO,LA=np.meshgrid(lon,lat); x,y=proj(LO,LA,q.x); i=np.clip(y.round().astype(int),0,H-1); j=np.clip(x.round().astype(int),0,W-1); G=F[i,j]; G[(x<0)|(y<0)|(x>=W)|(y>=H)]=-1
np.savez_compressed('eccc_grid.npz',g=G.astype(np.int16),lat=lat,lon=lon)
for n,la,lo in (('Calgary',51.1,-114),('Edmonton',53.3,-113.6),('Lethbridge',49.6,-112.8),('Medicine Hat',50,-110.7),('Regina',50.4,-104.7),('Saskatoon',52.2,-106.7),('Winnipeg',49.9,-97.2),('Toronto',43.7,-79.6),('Ottawa',45.3,-75.7),('Montreal',45.5,-73.7),('Quebec City',46.8,-71.4),('Halifax',44.9,-63.5),("St. John's",47.6,-52.7),('Vancouver',49.2,-123.2),('Whitehorse',60.7,-135.1),('Yellowknife',62.5,-114.4),('Iqaluit',63.8,-68.6)):
    print(n,G[abs(lat-la).argmin(),abs(lon-lo).argmin()],end=' | ')
