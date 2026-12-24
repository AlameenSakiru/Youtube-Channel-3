"""Scores each phrase: is it a real search, and does YouTube answer it with videos like ours?"""
import json,re,statistics as st
S=json.load(open('suggestions.json')); D=json.load(open('serp.json')); pos={}
for q,v in S.items():
    for i,p in enumerate(v): pos.setdefault(p.lower(),[]).append(i+1)
CA=re.compile(r'canad|alberta|ontario|quebec|qu[eé]bec|manitoba|saskat|edmonton|calgary|winnipeg|regina|toronto|ottawa|montr[eé]al|vancouver|\bb\.?c\b|british columbia|yukon|atlantic|prairie|maritime|nova scotia|halifax',re.I)
W=re.compile(r'el ni|winter|vortex|cold|freez|frozen|arctic|forecast|january|ice storm|snow|weather|\-4\d',re.I)
NEWS=re.compile(r'ctv|cbc|global news|citynews|weather network|news|météo|environment canada|the national|tvo',re.I); out=[]
for q,r in D.items():
    if not r: continue
    ca=[x for x in r if CA.search(x['title'] or '') and W.search(x['title'] or '')]; en=[x for x in r if re.search(r'el ni|la ni',x['title'] or '',re.I)]; new=[x for x in r if (x['age_days_lower'] if x['age_days_lower'] is not None else 999)<=31]; ind=[x for x in new if not NEWS.search(x['channel_name'] or '')]
    p=pos.get(q.lower()); out.append(dict(q=q,n=len(r),real=bool(p),best=min(p) if p else None,times=len(p) if p else 0,canada=len(ca)/len(r),elnino=len(en)/len(r),new=len(new),med=int(st.median([x['views'] or 0 for x in new])) if new else 0,ind=len(ind),indmed=int(st.median([x['views'] or 0 for x in ind])) if ind else 0,top=max((x['views'] or 0 for x in ind),default=0)))
json.dump(out,open('scores.json','w'),indent=0)
if __name__=='__main__':
    print(f"{'phrase':40} typed? | Canada+weather | El Nino | last 31 days: videos, typical views | independents: videos, typical, best")
    for o in sorted(out,key=lambda o:(-o['real'],-o['canada'])): print(f"{o['q']:40} {('yes #'+str(o['best'])+' x'+str(o['times'])) if o['real'] else 'no':8} | {o['canada']:4.0%} | {o['elnino']:4.0%} | {o['new']:2} {o['med']:>8,} | {o['ind']:2} {o['indmed']:>8,} {o['top']:>10,}")
