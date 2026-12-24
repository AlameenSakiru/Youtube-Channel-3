"""Is the window closing? New small weather channels: results by upload week, by topic type and by length. Videos under 2 days old left out."""
import json,re,statistics as st
T=json.load(open('tabs_weather.json')); NEW=["Sleetly Canada","Jet Stream Canada","IsobarWeatherCanada","Crazy Weather Canada","Canada Weather Watch","Isobar Report","True Latitude","Canada Weather Now","Windchill Weather Canada","Canada Weather Forecast","alaiya","Canada Weather Today","Canada Weather","Cinaika Weather","Atlantic Weather Watch","Winter Alert Canada","Snowfall Science Lab","Canada Weather Daily"]
A=[dict(ch=n,**v) for n in NEW for v in T.get(n,{}).get('videos',[]) if v.get('views') is not None and (v.get('length_sec') or 0)>=180 and (v.get('age_days_lower') or 0)>=2]
GOOD={"Sleetly Canada","Jet Stream Canada","IsobarWeatherCanada","Crazy Weather Canada","Canada Weather Watch","Isobar Report","True Latitude"}
def s(n,z):
    a=[v['views'] for v in z]
    if len(a)<4: print(f'{n:44} only {len(a)}'); return
    print(f"{n:44} n={len(a):3} median {int(st.median(a)):>7,} | 5K+ {sum(b>=5e3 for b in a)/len(a):4.0%} | 20K+ {sum(b>=2e4 for b in a)/len(a):4.0%} | 50K+ {sum(b>=5e4 for b in a)}")
s('ALL 18 new weather channels',A)
print('\nby upload week (all 18)'); 
for a,b,n in ((2,7,'last week'),(8,14,'week before'),(15,22,'two to three weeks ago'),(23,45,'late November')): s('  '+n,[v for v in A if a<=v['age_days_lower']<=b])
print('\nby upload week (the 7 good ones)')
for a,b,n in ((2,7,'last week'),(8,14,'week before'),(15,22,'two to three weeks ago'),(23,45,'late November')): s('  '+n,[v for v in A if a<=v['age_days_lower']<=b and v['ch'] in GOOD])
SEAS=re.compile(r"winter\b.*(forecast|pushed|two|date|force|finally|warm|brutal|next|spring|real|missing|begin|start|mean)|january|february|el ni|vortex|2 weeks|december\b|real winter|christmas forecast|white christmas",re.I); ST=re.compile(r"storm|warning|alert|\d+ ?(cm|mm|km)|gust|blizzard|tonight|today",re.I)
print('\nby topic (all 18)'); s('  the season (winter, January, El Nino, vortex)',[v for v in A if SEAS.search(v['title']) and not ST.search(v['title'])]); s('  a storm or alert',[v for v in A if ST.search(v['title'])]); s('  January in the title',[v for v in A if re.search('january',v['title'],re.I)]); s('  El Nino in the title',[v for v in A if re.search('el ni',v['title'],re.I)]); s('  polar vortex in the title',[v for v in A if re.search('vortex',v['title'],re.I)])
print('\nby length (all 18)')
for a,b,n in ((180,420,'3-7 min'),(420,600,'7-10 min'),(600,780,'10-13 min'),(780,3000,'13+ min')): s('  '+n,[v for v in A if a<=v['length_sec']<b])
print('\nseason videos of the last 14 days, best first'); [print(f"  {v['views']:>8,} {v['published_text']:>8} {v['length_sec']//60:>3}m {v['ch'][:22]:22} {v['title'][:98]}") for v in sorted([v for v in A if v['age_days_lower']<=14 and SEAS.search(v['title'])],key=lambda v:-v['views'])[:22]]
