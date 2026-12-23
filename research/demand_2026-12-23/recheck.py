"""Head-to-head: recent narrated-length videos (5-60 min) per topic, news channels and vlogs excluded by rule, not by hand. Views per topic, and how many already exist."""
import json,re,statistics as st
d=json.load(open('rows_recheck.json')); old=json.load(open('rows.json')); d={**{k:v for k,v in old.items()},**d}
NEWS=re.compile(r"\b(news|cbc|ctv|global|chek|citynews|city ?tv|city of|government|bc today|6 ?pm|tv\b|radio|podcast|stream|live\b|weather|storm|wx|1130|bnn|cpac|cnn|nbc|abc|cbs|fox|king ?5|komo|kiro|khq|press|times|post|herald|sun\b|tsn|sportsnet)",re.I)
TOP={'BC Ferries':r'bc ferr|b\.c\. ferr|ferry|ferries','Massey Tunnel':r'massey|tunnel','Pattullo / new Fraser bridge':r'pattullo|stal','SkyTrain':r'skytrain','Deerfoot Trail':r'deerfoot','Edmonton LRT':r'\blrt\b|valley line','Site C dam':r'site c','Lions Gate Bridge':r"lions? gate",'Cascadia earthquake':r'cascadia|big one|megathrust|earthquake','Kicking Horse / Trans-Canada':r'kicking horse|trans.canada','Banff':r'banff','Whistler':r'whistler','Fraser River':r'fraser','Port Mann':r'port mann','Okanagan bridge':r'okanagan|kelowna','Calgary Green Line':r'green line','Canada can\'t build':r"can'?t build|cannot build|can.t.*build",'Jasper':r'jasper','Prince Rupert':r'prince rupert','Fort McMurray':r'fort mc','Coquihalla':r'coquihalla','Calgary water main':r'water main','Malahat':r'malahat'}
seen={}
for k,R in d.items():
    if not isinstance(R,list): continue
    for r in R:
        if isinstance(r,dict) and r.get('video_id'): seen[r['video_id']]=r
V=[r for r in seen.values() if r.get('views') is not None and r.get('length_sec') and 300<=r['length_sec']<=3600 and (r.get('age_days_lower') is not None and r['age_days_lower']<=45) and not NEWS.search(r['channel_name'] or '')]
print(len(seen),'videos seen,',len(V),'recent, 5-60 min, not news')
out=[]
for n,p in TOP.items():
    z=[r for r in V if re.search(p,r['title'],re.I)]
    if not z: out.append((n,0,0,0,0,[])); continue
    v=sorted((r['views'] for r in z),reverse=True); out.append((n,len(z),int(st.median(v)),sum(a>=20000 for a in v),v[0],sorted(z,key=lambda r:-r['views'])[:4]))
print(f"{'topic':30} made  median  >=20K     best")
for n,c,m,h,b,z in sorted(out,key=lambda x:-x[4]):
    print(f"{n:30} {c:4} {m:>7,} {h:>5} {b:>9,}"); 
    for r in z: print(f"        {r['views']:>8,} {r['published_text']:>8} {r['length_text']:>6} {r['channel_name'][:24]:24} {r['title'][:84]}")
