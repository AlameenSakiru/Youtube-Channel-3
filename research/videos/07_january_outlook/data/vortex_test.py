"""Does a broken polar vortex make Canada colder? Mean temperature against normal in days 5-45 after each of the Dec-Feb breakdowns in NOAA's table, against the same dates in winters without one. West and East, and El Nino breakdowns alone."""
import datetime as dt,statistics as st,random,io,contextlib
from past_winters import anom
from ssw_table import MID as ev
ys={d.year if d.month<7 else d.year+1 for d,e in ev}; G={'Prairies':['Calgary','Edmonton','Saskatoon','Regina','Winnipeg'],'Vancouver':['Vancouver'],'Ontario and Quebec':['Toronto','Ottawa','Montreal'],'Whitehorse':['Whitehorse'],'Halifax':['Halifax']}
def m(c,d):
    z=[]
    for n in c:
        x=anom(n,d+dt.timedelta(5),d+dt.timedelta(45)); 
        if len(x)>=30: z.append(st.mean(v[1] for v in x))
    return st.mean(z) if z else None
random.seed(1)
for g,c in G.items():
    a=[(d,e,m(c,d)) for d,e in ev]; a=[x for x in a if x[2] is not None]; b=[]
    for d,e in ev:
        for y in range(1959,2026):
            if y not in ys:
                try: v=m(c,d.replace(year=y if d.month<7 else y-1))
                except ValueError: v=None
                if v is not None: b.append(v)
    A=[x[2] for x in a]; mu=st.mean(A); s=[st.mean(random.sample(b,len(A))) for _ in range(4000)]; p=sum(q<=mu for q in s)/len(s); el=[x[2] for x in a if x[1].startswith('E')]
    print(f"{g:20} after a breakdown {mu:+.1f} (n={len(A)}) | same dates, no breakdown {st.mean(b):+.1f} | chance of a gap this cold by luck {p:.0%} | colder than normal after: {sum(q<0 for q in A)}/{len(A)} vs {sum(q<0 for q in b)/len(b):.0%} | El Nino breakdowns {st.mean(el):+.1f} (n={len(el)})")
