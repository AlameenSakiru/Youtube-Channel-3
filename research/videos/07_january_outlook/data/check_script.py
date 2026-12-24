"""Recomputes every number spoken in SCRIPT.md from the saved data and confirms every quote word for word. Exit code 1 if anything is off."""
import csv,io,json,re,os,sys,datetime as dt,statistics as st
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from past_winters import DATA,anom,coldest_week
from strong_el_ninos import EL,PEAK
from ssw_table import EV,MID
bad=0; N=open('../NARRATION.txt',encoding='utf8').read()
def ck(what,ok,got=''):
    global bad; bad+=not ok; print(('ok    ' if ok else 'WRONG ')+what+(f'  [{got}]' if got!='' else ''))
def says(t): 
    if t not in N: ck('narration contains: '+t[:60],False)
D=dt.date; mon=lambda n,y,m:st.mean(v[1] for v in anom(n,D(y,m,1),D(y,m,28 if m==2 else 31)))
P=['Calgary','Edmonton','Saskatoon','Regina']; JF=lambda n,w:coldest_week(n,D(w,1,1),D(w,2,28))
def worst(w): z=[(JF(n,w)[0],n,JF(n,w)[1]) for n in P if JF(n,w)]; return min(z) if len(z)>=3 else None
B={w:worst(w) for w in range(1951,2027)}; B={w:b for w,b in B.items() if b}; Y=[w for w in EL if B[w][0]<=-10]; O=[w for w in B if w not in EL]
ck('nine strong El Nino winters since 1950',len(EL)==9,EL); ck('five of nine had a brutal Prairie week',len(Y)==5,Y); ck('ordinary winters: almost nine in ten',round(sum(B[w][0]<=-10 for w in O)/len(O),2)==0.88,f"{sum(B[w][0]<=-10 for w in O)}/{len(O)}")
ck('four of the five began 1-11 January',sum(B[w][2].month==1 and B[w][2].day<=11 for w in Y)==4,[f'{B[w][2]:%b %d %Y}' for w in Y])
def start(y): z=[st.mean(v[1] for v in x) for n in P for x in [anom(n,D(y,12,1),D(y,12,22))] if len(x)>=19]; return st.mean(z)
W=[w for w in EL if start(w-1)>=3]; ck('four of them started 3+ degrees warm; one stayed mild',len(W)==4 and sum(B[w][0]>-10 for w in W)==1,{f'{w-1}-{str(w)[2:]}':round(start(w-1),1) for w in W})
ID={'Vancouver':'1108395','Calgary':'3031092','Edmonton':'3012216','Winnipeg':'5023227','Toronto':'6158731','Montreal':'7025251'}
def now(n):
    z=[]
    for q in csv.DictReader(io.StringIO(open(f'eccc_2026/{ID[n]}_2026.csv',encoding='utf-8-sig').read())):
        a,b,d=q.get('Max Temp (°C)'),q.get('Min Temp (°C)'),D.fromisoformat(q['Date/Time'])
        if a and b and D(2026,12,1)<=d<=D(2026,12,22): z.append((float(a)+float(b))/2-DATA[n][1][min(d.timetuple().tm_yday,365)])
    return st.mean(z)
def rank(n): h=[st.mean(v[1] for v in x) for y in range(1950,2026) for x in [anom(n,D(y,12,1),D(y,12,22))] if len(x)>=19]; return 1+sum(v>now(n) for v in h)
for n,v in (('Vancouver',1.4),('Calgary',4.7),('Edmonton',5.1),('Winnipeg',7.1),('Toronto',4.6),('Montreal',5.1)): ck(f'{n} 1-22 December {v:+}',round(now(n),1)==v,round(now(n),2))
for n,r in (('Winnipeg',2),('Toronto',2),('Montreal',3)): ck(f'{n} start of December ranks {r}',rank(n)==r,rank(n))
ck('ONI: 2026 already above every winter since 1950',PEAK[2027]>max(PEAK[w] for w in PEAK if w<2027),(PEAK[2027],max(PEAK[w] for w in PEAK if w<2027))); ck('1997-98 was the strongest at the time',PEAK[1998]>max(PEAK[w] for w in PEAK if w<1998),PEAK[1998])
ck('Edmonton December 1997 +7, February 1998 +4',round(mon('Edmonton',1997,12))==7 and round(mon('Edmonton',1998,2))==4,(round(mon('Edmonton',1997,12),1),round(mon('Edmonton',1998,2),1)))
c=JF('Calgary',1998); ck('Calgary 18 below normal, week of 6 January 1998',round(c[0])==-18 and c[1]==D(1998,1,6),(round(c[0],1),c[1].isoformat())); lo=lambda n:min(DATA[n][0][d][1] for d in DATA[n][0] if D(1998,1,1)<=d<=D(1998,1,31)); ck('lowest January 1998: Edmonton -37.9, Whitehorse -41.7',(lo('Edmonton'),lo('Whitehorse'))==(-37.9,-41.7),(lo('Edmonton'),lo('Whitehorse')))
e={n:round(st.mean(v[1] for v in anom(n,D(1998,1,5),D(1998,1,11))),1) for n in('Ottawa','Montreal')}; ck('Ottawa +5.4 and Montreal +4.5 in the ice storm week',e=={'Ottawa':5.4,'Montreal':4.5},e)
d23={y:st.mean(mon(n,y,12) for n in P) for y in range(1960,2026) if all(len(anom(n,D(y,12,1),D(y,12,31)))>=24 for n in P)}; ck('Prairie December 2023 +7 and the mildest on record here',round(d23[2023])==7 and max(d23,key=d23.get)==2023,(round(d23[2023],1),'since',min(d23)))
R={q['Date/Time']:q['Min Temp (°C)'] for q in csv.DictReader(io.StringIO(open('eccc_2026/3012216_2024.csv',encoding='utf-8-sig').read()))}; ck('Edmonton airport -45.9, -45.3, -45.1',[R[f'2024-01-{d}'] for d in(12,13,14)]==['-45.9','-45.3','-45.1'],[R[f'2024-01-{d}'] for d in(12,13,14)])
b=list(csv.DictReader(open('gefs_backtest_results.csv'))); k={r['model_run']:int(r['runs_with_prairie_week_10C_below_normal']) for r in b}; ck('model runs 1 of 31 now; 3, 8, 15, 11, 25 in 2023-24',[k[x] for x in('2026-12-23','2023-12-23','2023-12-28','2023-12-31','2024-01-02','2024-01-04')]==[1,3,8,15,11,25])
U=json.load(open('gefs_vortex_20261223.json')); t0=dt.datetime(2026,12,23); f=[min((t0+dt.timedelta(hours=int(h)) for h,v in m.items() if v<0),default=None) for m in U.values()]; ck('vortex: 31 runs, none broken before mid-January, 15 by 26 January',len(U)==31 and min(x for x in f if x)>=dt.datetime(2027,1,13) and sum(x is not None for x in f)==15,(f'{min(x for x in f if x):%b %d}',sum(x is not None for x in f))); ck('vortex wind about 155 km/h',150<=st.mean(m['0'] for m in U.values())*3.6<=160,round(st.mean(m['0'] for m in U.values())*3.6))
ck('36 mid-winter breakdowns, none in 1997-98, last on 16 January 2024',len(MID)==36 and not[1 for d,_ in EV if D(1997,11,1)<=d<=D(1998,4,1)] and MID[-1][0]==D(2024,1,16),len(MID)); v=open('vortex_test.txt').read(); g=lambda r:[float(x) for x in re.search(r+r'\s+after a breakdown ([+-][\d.]+).*?no breakdown ([+-][\d.]+)',v).groups()]; ck('after a breakdown: Prairies less than 1 degree colder, Ontario and Quebec no difference',0<g('Prairies')[1]-g('Prairies')[0]<1 and g('Ontario and Quebec')[0]==g('Ontario and Quebec')[1],(g('Prairies'),g('Ontario and Quebec')))
bd={n:(sum(JF(n,w)[0]<=-10 for w in EL if JF(n,w)),sum(1 for w in EL if JF(n,w))) for n in('Whitehorse','Calgary','Edmonton','Saskatoon','Regina','Winnipeg','Toronto','Ottawa','Montreal','Vancouver','Halifax')}; ck('city board',bd=={'Whitehorse':(5,9),'Calgary':(5,9),'Edmonton':(4,8),'Saskatoon':(4,9),'Regina':(3,9),'Winnipeg':(2,9),'Toronto':(1,9),'Ottawa':(1,9),'Montreal':(0,9),'Vancouver':(0,9),'Halifax':(0,8)},bd)
v16={n:min((DATA[n][0][d][1],d.isoformat()) for d in DATA[n][0] if D(2016,1,1)<=d<=D(2016,2,28)) for n in('Toronto','Ottawa','Montreal')}; ck("Valentine's weekend 2016 was the coldest of that winter in the East",v16=={'Toronto':(-26.3,'2016-02-13'),'Ottawa':(-29.6,'2016-02-14'),'Montreal':(-27.6,'2016-02-14')},v16); ck('the winter that stayed mild on the Prairies was 2015-16',[w for w in W if B[w][0]>-10]==[2016])
S=lambda f:re.sub(r'\s+',' ',open('../sources/'+f+'.txt',encoding='utf8',errors='replace').read()).replace('’',"'").replace('“','"').replace('”','"').replace('to to put','to put')
for f,q in (('cbc-2026-12-08-eccc-winter-forecast','has arrived unusually early'),('cbc-2026-12-08-eccc-winter-forecast','main cause of the extremely warm November'),('cbc-2026-12-08-eccc-winter-forecast','not an indication to put away the winter jacket by any means'),('cbc-2024-01-edmonton-cold-record','an Arctic ridge of high pressure that was pulled down from the Northwest Territories'),('cbc-2026-super-el-nino','the Godzilla El Niño meeting the frigid polar vortex'),('cpc-enso-disc','already rivals the strongest events'),('cpc-30day-disc','for Jan will be issued on Thu December 31 2026'),('cbc-2024-01-alberta-grid-recovers','6:44 p.m. MT'),('cbc-2024-01-alberta-grid-recovers','as little as 10 megawatts in reserve'),('cbc-2024-01-alberta-grid-recovers','"high risk" of rotating power outages'),('cbc-2024-01-alberta-grid-recovers','almost immediately after the alert'),('cbc-2024-03-warmest-winter','warmest on record in Canada'),('cbc-2024-03-warmest-winter','5.2 C warmer than the norm'),('cbc-2018-01-ice-storm-20-years','From Jan. 5 to 10, 1998'),('wp-1998-ice-storm','more than 4 million people without electricity'),('cbc-2026-12-08-eccc-winter-forecast',"wetter-than-normal winter along B.C.'s south coast"),('cbc-2026-12-08-eccc-winter-forecast','drier-than-normal conditions'),('cbc-2026-12-08-eccc-winter-forecast','more time spent closer to the freezing mark')): ck(f'source says: "{q[:70]}"',q in S(f),f)
for t in ('has arrived unusually early','an Arctic ridge of high pressure that was pulled down from the Northwest Territories','the Godzilla El Niño meeting the frigid polar vortex','not an indication to put away the winter jacket by any means'): says(t)
print('\nALL GOOD' if not bad else f'\n{bad} PROBLEM(S)'); sys.exit(bad>0)
