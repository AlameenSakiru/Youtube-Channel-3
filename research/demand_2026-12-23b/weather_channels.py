"""Channel-level odds: every small channel (under 20K subscribers) found posting Canadian weather this month whose listed videos are mostly weather. New = oldest listed upload about 3 months ago or less."""
import json,re,statistics as st
T=json.load(open('tabs_weather.json')); WX=re.compile(r"weather|storm|snow|winter|vortex|forecast|cold|arctic|blizzard|atmospheric|el ni|la ni|freez|warm|rain|wind|ice\b|flood|tornado|hurricane|thunder|heat|smoke|wildfire",re.I)
def subs(t):
    m=re.match(r'([\d.]+)\s*(thousand|million)?',t or ''); return float(m[1])*({'thousand':1e3,'million':1e6}.get(m[2],1)) if m else 0
rows=[]
for n,x in T.items():
    V=[v for v in x.get('videos',[]) if v.get('views') is not None and (v.get('length_sec') or 0)>=180]
    if len(V)<3: continue
    share=sum(bool(WX.search(v['title'])) for v in V)/len(V); old=max((v.get('age_days_lower') or 0) for v in V); s=subs(x.get('subs_text'))
    a=[v['views'] for v in V if (v.get('age_days_lower') or 0)>=2]
    if (share<0.6 and n!="Sleetly Canada") or s>=20000 or not a: continue
    hrs=sum(v['views']*(v['length_sec'] or 0)*0.35 for v in V)/3600
    rows.append((n,s,len(V),old,int(st.median(a)),max(a),sum(b>=5e3 for b in a)/len(a),sum(b>=2e4 for b in a),hrs,x.get('videos_text')))
rows.sort(key=lambda r:-r[1]); new=[r for r in rows if r[3]<=95 and r[2]<30 or (r[3]<=35)]
print(f"{'channel':34} {'subs':>7} vids oldest median     best  5K+  20K+ ~hours new?")
for r in rows: print(f"{r[0][:34]:34} {int(r[1]):>7,} {r[2]:>4} {r[3]:>5.0f}d {r[4]:>7,} {r[5]:>9,} {r[6]:4.0%} {r[7]:>4} {r[8]:>8,.0f} {'NEW' if r in new else ''}")
if new:
    k=len(new); print(f"\nNEW small weather channels: {k} | with a 20K+ video {sum(r[5]>=2e4 for r in new)}/{k} | past 1,000 subs {sum(r[1]>=1000 for r in new)}/{k} | past ~4,000 watch hours (estimate) {sum(r[8]>=4000 for r in new)}/{k} | both {sum(r[1]>=1000 and r[8]>=4000 for r in new)}/{k}")
