"""Which of the 13 cities does each extra place move with, week by week, in NOAA's 31 forecasts? (correlation of weekly temperatures across runs, 4-30 January)"""
import re,json,datetime as dt,statistics as st,numpy as np
from concurrent.futures import ThreadPoolExecutor
src=open('gefs_cities.py').read(); pre=src.split("from past_winters import DATA")[0]; pre=re.sub(r"D=sys.argv\[1\]; LAST=int\(sys.argv\[2\]\)","D='20261227'; LAST=35",pre); exec(pre)
E={'Victoria':(48.65,-123.43),'Nanaimo':(49.05,-123.87),'Kelowna':(49.96,-119.38),'Kamloops':(50.70,-120.44),'Prince George':(53.89,-122.68),'Red Deer':(52.18,-113.89),'Lethbridge':(49.63,-112.80),'Medicine Hat':(50.02,-110.72),'Fort McMurray':(56.65,-111.22),'Grande Prairie':(55.18,-118.89),'Prince Albert':(53.22,-105.67),'Moose Jaw':(50.33,-105.56),'Brandon':(49.91,-99.95),'Thunder Bay':(48.37,-89.33),'Sudbury':(46.63,-80.80),'Hamilton':(43.17,-79.93),'London':(43.03,-81.15),'Windsor':(42.28,-82.96),'Kingston':(44.23,-76.60),'Quebec City':(46.79,-71.38),'Sherbrooke':(45.43,-71.68),'Saguenay':(48.33,-71.00),'Moncton':(46.11,-64.68),'Fredericton':(45.87,-66.54),'Saint John':(45.32,-65.89),'Charlottetown':(46.29,-63.13),'Sydney':(46.16,-60.05)}
base=list(P); P.update(E); M=['gec00']+[f'gep{i:02d}' for i in range(1,31)]; J=[(m,h) for m in M for h in range(8*24,LAST*24+1,12)]
with ThreadPoolExecutor(32) as ex: R=list(ex.map(lambda x:(x,fld(D,'00',*x)),J))
d0=dt.datetime(2026,12,27); X={}
for (m,h),o in R:
    if o: X.setdefault((m,((d0+dt.timedelta(hours=h)).date()-dt.date(2027,1,4)).days//7),[]).append(o)
W=sorted({k[1] for k in X if 0<=k[1]<=3}); V={c:np.array([[np.mean([o[c] for o in X[m,w]]) for w in W] for m in M]) for c in P}; A={c:(v-v.mean(0)).ravel() for c,v in V.items()}
print(sum(o is not None for _,o in R),'of',len(R),'fields')
for c in E:
    r=sorted(((float(np.corrcoef(A[c],A[b])[0,1]),float(np.mean(abs(A[c]-A[b]))),b) for b in base),reverse=True)[:2]; print(f"{c:15} moves with {r[0][2]:11} {r[0][0]:.2f} (typical gap {r[0][1]:.1f} degrees) | then {r[1][2]} {r[1][0]:.2f}")
