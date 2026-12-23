"""Honest odds: what happened to every 8+ min video, 2-75 days old, on the four tiny channels closest to ours (163 to 2,110 subscribers)."""
import json,re,statistics as st
A=json.load(open('channels.json')); B=json.load(open('channels3.json'))
C={'Northbound Geo':A['Northbound Geo'],'WashoutLine':A['WashoutLine'],'Canada Recharted':A['Canada Recharted'],'Old Concession':B['Old Concession']}
R=[]
for n,x in C.items():
    V=[v for v in x['videos'] if v.get('views') is not None and (v['length_sec'] or 0)>=480 and 2<=(v['age_days_lower'] or 0)<=75]; R+=[dict(ch=n,**v) for v in V]
def s(n,z):
    v=[x['views'] for x in z]; print(f"{n:46} n={len(v):3} median {int(st.median(v)):>6,} | 1K+ {sum(a>=1e3 for a in v)/len(v):4.0%} | 5K+ {sum(a>=5e3 for a in v)/len(v):4.0%} | 20K+ {sum(a>=2e4 for a in v)/len(v):4.0%} | 50K+ {sum(a>=5e4 for a in v)/len(v):4.0%}")
for n in C: s(n+' ('+str(C[n].get('subs_text'))+')',[x for x in R if x['ch']==n])
s('ALL FOUR',R)
s('8 to 12 min',[x for x in R if x['length_sec']<=12.99*60]); s('13 to 30 min',[x for x in R if x['length_sec']>12.99*60])
s('title starts with Why',[x for x in R if re.match('why',x['title'],re.I)]); s('other titles',[x for x in R if not re.match('why',x['title'],re.I)])
s('Why + 8 to 12 min',[x for x in R if re.match('why',x['title'],re.I) and x['length_sec']<=12.99*60])
s('without Northbound Geo',[x for x in R if x['ch']!='Northbound Geo'])
T=A['True West Canada']['videos']; print('ours:',[(v['views'],v['title'][:50]) for v in T])
print('\nCheck: does "Why" still win without Northbound Geo?')
N=[x for x in R if x['ch']!='Northbound Geo']; s('Why, other three channels',[x for x in N if re.match('why',x['title'],re.I)]); s('not Why, other three channels',[x for x in N if not re.match('why',x['title'],re.I)])
