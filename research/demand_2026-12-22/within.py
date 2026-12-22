"""Within-channel test: each video vs its own channel's median, small Canada channels (<20K subs), uploads 2-75 days old, >=8 min."""
import json,re,statistics as st
d=json.load(open('channels.json')); R=[]
def subs(t):
    m=re.match(r'([\d.]+)\s*(thousand)?',t or '0'); return float(m[1])*(1000 if m[2] else 1)
for c,x in d.items():
    vs=[v for v in x['videos'] if v['views'] is not None and (v['length_sec'] or 0)>=480 and 2<=(v['age_days_lower'] or 0)<=75]
    if len(vs)<6 or x['name'].startswith(('Okeanos','Odd Atlas','Hayes','Earth Watcher','The red')): continue
    m=max(200,st.median(v['views'] for v in vs))
    for v in vs: R.append(dict(ch=x['name'].strip(),t=v['title'],v=v['views'],r=v['views']/m,age=v['age_days_lower']))
G={
 'BC+AB big/busy place':r"Vancouver|Surrey|Victoria|Okanagan|Kelowna|Coquihalla|Fraser Valley|Calgary|Edmonton|Sea.to.Sky|Trans-Canada|Shuswap|Harrison Lake|Kamloops",
 'BC/AB province-wide':r"\bBC\b|British Columbia|Alberta",
 'SK/MB':r"Saskatchewan|Manitoba|Winnipeg|Regina|Saskatoon|Prairie",
 'Ontario/Quebec':r"Ontario|Toronto|Ottawa|Hamilton|Detroit|Erie|Huron|Montreal|Quebec|Québec|Superior|Windsor|St\.? ?Clair|Niagara|Simcoe",
 'Atlantic':r"Newfoundland|Nova Scotia|New Brunswick|Halifax|Fundy|Labrador|Charlottetown",
 'Far North/remote':r"Yukon|Arctic|Nunavut|Northwest Territories|Mackenzie|Alaska Highway|Ice Road|Slims|Telegraph Creek",
}
def show(name,z):
    if len(z)<4: return
    v=[x['v'] for x in z]; print(f"{name:34} n={len(z):3} chans={len({x['ch'] for x in z}):2} median {int(st.median(v)):>7,} | >=20K {sum(a>=2e4 for a in v)/len(v):4.0%} >=50K {sum(a>=5e4 for a in v)/len(v):4.0%} | median x own channel {st.median(x['r'] for x in z):.2f}")
print(len(R),'videos',len({x['ch'] for x in R}),'channels'); show('ALL',R)
used=set()
for g,p in G.items():
    z=[x for x in R if re.search(p,x['t'],re.I) and id(x) not in used]; used|={id(x) for x in z}; show(g,z)
show('no Canadian place named',[x for x in R if id(x) not in used])
print('\nformat')
F={"Why ... Can't / Trapped / Cut Off":r"\bwhy\b.*(can't|cannot|trapped|cut off|won't|never got)", "Why X is Odd One Out/Opposite":r"odd one out|opposite","Hiding / Drained / no longer makes sense":r"hiding|drained|no longer makes sense|sitting on|buried under","N towns / list":r"^(top )?\d+ ","Why Nobody Wants to Live":r"nobody wants|no one wants|nobody lives|no one lives","The Family That Owns":r"family that owns","Roads/bridges/tunnels/rail":r"highway|road|bridge|tunnel|trans-canada|coquihalla|sea-to-sky|lanes|railway|trains?\b|\bLRT\b","Dams/mines/builds":r"\bdam\b|mine\b|mines\b|built","How Canada ...":r"^how (canada|bc)"}
for g,p in F.items(): show(g,[x for x in R if re.search(p,x['t'],re.I)])
print('\nroads x place'); road=[x for x in R if re.search(F["Roads/bridges/tunnels/rail"],x['t'],re.I)]
for x in sorted(road,key=lambda x:-x['v']): print(f"{x['v']:>8,} {x['r']:6.1f}x {x['ch'][:18]:18} {x['t'][:110]}")
