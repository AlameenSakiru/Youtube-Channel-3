"""Quick look at single visuals: vtest.py NAME time[,time...]"""
import sys,time,datetime as dt
from lib import *
import vis as V
D=dt.datetime
X={
 'outlook':(lambda:V.Outlook([(0,60,-97,7000),(9,57,-98,5800)],t_rev=0.6,t_leg=4.2,title="ENVIRONMENT CANADA’S WINTER OUTLOOK",sub="December to February"),9),
 'ocean':(lambda:V.Ocean([(0,8,-150,18200),(7,2,-140,12500)],[(0.2,0),(5,29)],title="EL NIÑO"),7),
 'four':(lambda:V.FourWinters(0.3,3.0,t_drop=5.0),12),
 'temp24':(lambda:V.TempMap('202401',[(0,56,-108,5200),(8,53.5,-112,2600)],[(0,D(2024,1,9)),(8,D(2024,1,12,14))],marks=[dict(lat=53.31,lon=-113.58,name='Edmonton',val='−45.9',sub='Jan 12, 2024',t=5,col=V.COLD,ring=True)]),8),
 'temp98':(lambda:V.TempMap('199801',[(0,55,-112,3600),(8,50,-84,3600)],[(0,D(1998,1,5)),(8,D(1998,1,9))],marks=[dict(lat=45.3,lon=-75.7,name='Ottawa',val='+5.4°',sub='warmer than normal',t=4,col=V.WARM,side='l')]),8),
 'jet':(lambda:V.Wind('jet',[(0,50,-105,8200),(7,54,-105,6400)],lo=110,hi=290,title="THE JET STREAM"),7),
 'pv':(lambda:V.Wind('pv',[(0,82,-95,15000),(8,86,-95,10500)],lo=80,hi=280,title="THE POLAR VORTEX"),8),
 'pvb':(lambda:V.Wind('pvb',[(0,82,-95,15000),(8,86,-95,10500)],lo=80,hi=280),8),
 'oni':(lambda:V.Oni(0.3,2.0),6),'brutal':(lambda:V.Brutal(),5),'odds':(lambda:V.Odds(),7),
 'daily98':(lambda:V.Daily('edm98','EDMONTON, WINTER 1997–98','Daily average temperature',0.3,legs=((4,0.34),(7,0.5),(10,1.0)),notes=((4,'1997-12-16',-22,'December: 7° warmer than normal',V.WARM,0,0,'mm'),)),11),
 'window':(lambda:V.Window(),12),'runs26':(lambda:V.Runs('run26','NOAA’S FORECAST OF DECEMBER 23, 2026',1),8),'runs23':(lambda:V.Runs('run23','THE SAME FORECAST ON DECEMBER 23, 2023',3),8),
 'back':(lambda:V.Backtest(),9),'vruns':(lambda:V.VortexRuns(),10),'breaks':(lambda:V.Breaks(),13),'two':(lambda:V.TwoVortex(),9),
 'board':(lambda:V.Board({n:0.6+0.5*i for i,n in enumerate(V.CD['board'])}),10),'reserve':(lambda:V.Reserve(),5),'same':(lambda:V.SameStart(),6),'dates':(lambda:V.Dates((0.4,2,4)),8),'title':(lambda:V.TitleCard(),3.6),'alert':(lambda:V.Card(None,extra=V.alert),6),
}
os.makedirs(SP+'/vt',exist_ok=True)
for a in sys.argv[1:]:
    n,ts=(a.split(':')+[''])[:2]; v,d=X[n][0](),X[n][1]
    for q in ([float(x) for x in ts.split(',')] if ts else [d*0.93]):
        t0=time.time(); im=v.frame(q,d); a1=time.time()-t0; t0=time.time(); im=v.frame(q+0.03,d); im.resize((960,540),Image.LANCZOS).save(f'{SP}/vt/{n}_{q:05.1f}.png'); print(n,q,'first',round(a1,2),'then',round(time.time()-t0,3),'s')
