"""The winning question, on NEW small channels only (under 20K subscribers, first listed upload within ~3 months). Videos 2-45 days old, failures included."""
import json,re,statistics as st
T=json.load(open('tabs_weather.json'))
NEW=["Sleetly Canada","Jet Stream Canada","IsobarWeatherCanada","Crazy Weather Canada","Canada Weather Watch","Isobar Report","True Latitude","Canada Weather Now","Windchill Weather Canada","Canada Weather Forecast","alaiya","Canada Weather Today","Canada Weather","Cinaika Weather","Atlantic Weather Watch","Winter Alert Canada","Snowfall Science Lab","Canada Weather Daily","Earthscape Origins"]
A=[dict(ch=n,**v) for n in NEW for v in T.get(n,{}).get('videos',[]) if v.get('views') is not None and (v.get('length_sec') or 0)>=180 and 2<=(v.get('age_days_lower') or 0)<=45]
Q=re.compile(r"(real winter|pushed back|has a date|got a date|finally (out|freeze|start|has)|winter actually start|missing winter|warmest winter|when does|when will|winter next|winter returns|running late|winter is late|locked behind)",re.I); C=re.compile(r"canad|ontario|toronto|ottawa|alberta|b\.?c\.?\b|prairie|quebec|vancouver|calgary",re.I)
z=[v for v in A if Q.search(v['title']) and C.search(v['title'])]; o=[v for v in A if v not in z]
def s(n,z):
    a=[v['views'] for v in z]; print(f"{n:38} n={len(a):3} channels={len({v['ch'] for v in z}):2} median {int(st.median(a)):>6,} | 5K+ {sum(b>=5e3 for b in a)/len(a):4.0%} | 20K+ {sum(b>=2e4 for b in a)/len(a):4.0%}")
s('"when does real winter start" videos',z); s('all their other videos',o)
ch={}
for v in z: ch.setdefault(v['ch'],[]).append(v['views'])
print('channels that asked it:',len(ch),'| with a 20K+ hit on it:',sum(max(v)>=2e4 for v in ch.values()),'| with 5K+:',sum(max(v)>=5e3 for v in ch.values()))
for v in sorted(z,key=lambda v:-v['views']): print(f"   {v['views']:>8,} {v['published_text']:>8} {v['length_sec']//60:>3}m {v['ch'][:22]:22} {v['title'][:92]}")
