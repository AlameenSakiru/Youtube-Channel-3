"""One rule for every format: videos found by relevance-sorted 'this month' searches, 2-35 days old, 3+ minutes, matching the format; official, news and TV channels removed. What share of the CHANNELS that tried got a 20K+ video?"""
import json,re,statistics as st
F=json.load(open('formats.json')); R=json.load(open('relevance.json')); W=json.load(open('wx_search.json'))
OFF=re.compile(r"\b(news|cbc|ctv|global|chek|city ?news|citytv|aptn|bbc|nbc|cnn|cbs|abc|fox|nfb|vox|network|government|parks canada|tourism|official|meateater|castanet|national post|tv)\b",re.I)
def pool(src,keys,pat,lo=180,no=None):
    s={}
    for k,X in src.items():
        if keys and not any(k.startswith(a) for a in keys): continue
        for r in X or []:
            if r.get('views') is None or not 2<=(r.get('age_days_lower') or 0)<=35 or (r.get('length_sec') or 0)<lo or OFF.search(r['channel_name'] or ''): continue
            if re.search(pat,r['title'],re.I) and not(no and re.search(no,r['title'],re.I)): s[r['video_id']]=r
    return list(s.values())
CA=r"canad|british columbia|\bbc\b|b\.c\.|alberta|yukon|calgary|edmonton|vancouver|prairie|manitoba|saskatchewan|ontario|toronto|quebec|atlantic"
SE=r"(?=.*(canad|\bbc\b|alberta|prairie|ontario|toronto|vancouver|calgary))(?=.*(winter|january|el ni|vortex|christmas forecast|white christmas|forecast))"
G=[('Canadian weather, all types',pool({**F,**W},['weather',*W],r"(?=.*("+CA+r"))(?=.*(weather|storm|snow|winter|vortex|forecast|el ni|cold|blizzard|river|freez|christmas))")),
   ('   season outlooks only',pool({**F,**W},['weather',*W],SE,180,r"\d+ ?(cm|mm|km)|alert|warning|tonight")),
   ('How people live, Canadian North',pool(R,None,r"(?=.*(nunavut|yukon|northwest terr|yellowknife|labrador|nunavik|baffin|arviat|iqaluit|tuktoyaktuk|inuvik|dawson))(?=.*(liv|life|people|surviv|\| 4k))",600)),
   ('Roads and bridges, BC/Alberta (BC Ferries group)',pool(F,['roads'],r'highway|road|bridge|tunnel|coquihalla|sea.to.sky|subway|railway')),
   ('Lists of towns',pool(F,['town_lists'],r'town|ghost|places')),('History of one town',pool(F,['town_history'],r'town|mine|coal|village|rise and fall',480,r'^\W*\d+ ')),
   ('City explainers',pool(F,['city'],r'calgary|vancouver|edmonton|victoria')),('Wildlife and predators',pool(F,['wildlife'],r'wild|grizzl|wol(f|ves)|bear|predator|cougar|lynx|moose',480))]
print(f"{'format':50} videos channels  median   5K+  20K+ | channels with a 20K+ video")
for n,z in G:
    a=[r['views'] for r in z]; ch={}
    for r in z: ch.setdefault(r['channel_name'],[]).append(r['views'])
    h=sum(max(v)>=2e4 for v in ch.values()); print(f"{n:50} {len(a):5} {len(ch):7} {int(st.median(a)):>8,} {sum(b>=5e3 for b in a)/len(a):5.0%} {sum(b>=2e4 for b in a)/len(a):5.0%} | {h} of {len(ch)} = {h/len(ch):.0%}")
