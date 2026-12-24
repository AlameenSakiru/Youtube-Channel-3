"""Within 40 days of a mid-winter vortex breakdown, how often did a Prairie city get a week 10+ below normal? Against the same dates in winters with no breakdown."""
import datetime as dt
from past_winters import coldest_week
from ssw_table import MID
P=['Calgary','Edmonton','Saskatoon','Regina']; ys={d.year if d.month<7 else d.year+1 for d,e in MID}
def wk(d):
    b=None
    for n in P:
        c=coldest_week(n,d,d+dt.timedelta(40)); b=min(b or (99,),(c[0],n,c[1])) if c else b
    return b
a=[wk(d) for d,_ in MID]; a=[x for x in a if x]; c=[]
for d,_ in MID:
    for y in range(1959,2026):
        if y not in ys:
            try: x=wk(d.replace(year=y if d.month<7 else y-1)); c+= [x] if x else []
            except ValueError: pass
A=sum(x[0]<=-10 for x in a); B=sum(x[0]<=-10 for x in c); print(f'after a breakdown {A} of {len(a)} = {A/len(a):.0%} | same dates, no breakdown {B} of {len(c)} = {B/len(c):.0%}')
