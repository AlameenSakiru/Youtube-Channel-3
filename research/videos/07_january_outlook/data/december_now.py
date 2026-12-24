"""December 2026 so far (Environment Canada daily files) against the 1991-2020 normal, next to the same 22 days of December 1997 and 2023. Also the last few days."""
import csv,io,os,datetime as dt,statistics as st
from past_winters import DATA
S={'Vancouver':'1108395','Whitehorse':'2101303','Yellowknife':'2204101','Calgary':'3031092','Edmonton':'3012216','Saskatoon':'4057152','Regina':'4016566','Winnipeg':'5023227','Toronto':'6158731','Ottawa':'6106001','Montreal':'7025251','Halifax':'8202251',"St. John's":'8403505','Iqaluit':'2402596'}
out=[]
print('city          Nov 2026 | Dec 1-22: 2026   1997   2023 | rank of Dec 1-22 2026 since 1950 | last 5 days | lowest in Dec 2026')
for n,i in S.items():
    T,N=DATA[n]; r=lambda d:min(d.timetuple().tm_yday,365)
    R=list(csv.DictReader(io.StringIO(open(f'eccc_2026/{i}_2026.csv',encoding='utf-8-sig').read()))); X={}
    for q in R:
        a,b=q.get('Max Temp (°C)'),q.get('Min Temp (°C)')
        if a and b: X[dt.date.fromisoformat(q['Date/Time'])]=(float(a),float(b))
    an=lambda Z,a,b:[sum(Z[d])/2-N[r(d)] for d in (a+dt.timedelta(k) for k in range((b-a).days+1)) if d in Z]
    nov=an(X,dt.date(2026,11,1),dt.date(2026,11,30)); dec=an(X,dt.date(2026,12,1),dt.date(2026,12,22)); last=an(X,dt.date(2026,12,18),dt.date(2026,12,22))
    h={y:an(T,dt.date(y,12,1),dt.date(y,12,22)) for y in range(1950,2026)}; h={y:st.mean(v) for y,v in h.items() if len(v)>=19}
    m=st.mean(dec); rank=1+sum(v>m for v in h.values()); lo=min((v[1],d) for d,v in X.items() if d>=dt.date(2026,12,1))
    print(f"{n:12} {st.mean(nov):+5.1f} ({len(nov)}) | {m:+5.1f} ({len(dec)} days)  {h.get(1997,float('nan')):+5.1f}  {h.get(2023,float('nan')):+5.1f} | {rank} of {len(h)+1} | {st.mean(last):+5.1f} | {lo[0]} on {lo[1]:%b %d}"); out.append([n,round(st.mean(nov),1),round(m,1),len(dec),round(h.get(1997,float('nan')),1),round(h.get(2023,float('nan')),1),rank,len(h)+1])
    if n in('Calgary','Edmonton'):      # does the NOAA copy match Environment Canada's own numbers?
        c=[abs(sum(X[d])/2-sum(T[d])/2) for d in X if d in T]; print(f'      check: NOAA copy against Environment Canada, {len(c)} days in 2026, largest difference {max(c):.1f}')
with open('december_2026.csv','w',newline='') as f: w=csv.writer(f); w.writerow(['city','nov_2026_anom','dec1_22_2026_anom','days','dec1_22_1997','dec1_22_2023','rank_warmest','of']); w.writerows(out)
