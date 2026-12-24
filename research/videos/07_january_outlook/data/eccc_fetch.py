"""Environment Canada's own daily records: 2026 for 14 airports (to bring December up to date), plus January 1998 and 2024 checks for Edmonton and Calgary. One request a second."""
import subprocess,time,csv,io,sys,os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'eccc_2026')); FRESH='--fresh' in sys.argv
UA='DocumentaryResearch/1.0 (one-off data lookup for a documentary; polite, low volume)'
S={'Vancouver':'1108395','Whitehorse':'2101303','Yellowknife':'2204101','Calgary':'3031092','Edmonton':'3012216','Saskatoon':'4057152','Regina':'4016566','Winnipeg':'5023227','Toronto':'6158731','Ottawa':'6106001','Montreal':'7025251','Halifax':'8202251',"St. John's":'8403505','Iqaluit':'2402596'}
J=[(n,i,2026) for n,i in S.items()]+[('Edmonton','3012216',2024),('Calgary','3031092',2024),('Edmonton','3012205',1998),('Calgary','3031093',1998)]
for n,i,y in J:
    f=f'{i}_{y}.csv'
    if (FRESH and y==2026) or not os.path.exists(f) or os.path.getsize(f)<3000:
        r=subprocess.run(['curl','-sS','-m','20','-A',UA,'-o',f,'-w','%{http_code}',f'https://climate.weather.gc.ca/climate_data/bulk_data_e.html?format=csv&climate_id={i}&Year={y}&Month=12&Day=1&timeframe=2&submit=Download+Data'],capture_output=True,text=True); 
        if r.stdout!='200': print(n,y,'HTTP',r.stdout,r.stderr[:80]); continue
        time.sleep(0.8)
    R=list(csv.DictReader(io.StringIO(open(f,encoding='utf-8-sig').read()))); k=[c for c in R[0] if c.startswith('Min Temp (')][0]; m=[c for c in R[0] if c.startswith('Mean Temp (')][0]
    V=[r for r in R if r[k]]; 
    if y==2026: print(f"{n:12} {R[0]['Station Name']:32} last day with data {V[-1]['Date/Time'] if V else None}")
    else:
        lo=sorted(((float(r[k]),r['Date/Time']) for r in V if r['Date/Time'][5:7]=='01'))[:4]; print(n,y,R[0]['Station Name'],'coldest January nights:',lo)
