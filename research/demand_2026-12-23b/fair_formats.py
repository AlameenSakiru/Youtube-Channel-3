"""Fair odds for every format: relevance-sorted 'this month' searches, failures included, 2-35 days old, news/official/vlog channels removed by rule, title must match the format."""
import json,re,statistics as st
F=json.load(open('formats.json')); REL=json.load(open('relevance.json'))
NEWS=re.compile(r"\b(news|cbc|ctv|global|chek|city ?news|aptn|bbc|nbc|cnn|nfb|network|government|parks canada|tourism|official|meateater|weather channel)\b",re.I)
def sec(t):
    p=[int(x) for x in (t or '0:0').split(':')]; return p[0]*60+p[1] if len(p)==2 else p[0]*3600+p[1]*60+p[2]
def pool(keys,src,pat,lo=480,not_=None):
    s={}
    for k,R in src.items():
        if any(k.startswith(x) for x in keys):
            for r in R or []:
                if r.get('views') is None or not (2<=(r.get('age_days_lower') or 0)<=35) or (r.get('length_sec') or 0)<lo or NEWS.search(r['channel_name'] or ''): continue
                if re.search(pat,r['title'],re.I) and not (not_ and re.search(not_,r['title'],re.I)): s[r['video_id']]=r
    return list(s.values())
def show(n,z,k=5):
    a=[r['views'] for r in z]
    if len(a)<4: print(f'{n:40} only {len(a)}'); return
    print(f"{n:40} n={len(a):3} channels={len({r['channel_name'] for r in z}):3} median {int(st.median(a)):>7,} | 1K+ {sum(b>=1e3 for b in a)/len(a):4.0%} | 5K+ {sum(b>=5e3 for b in a)/len(a):4.0%} | 20K+ {sum(b>=2e4 for b in a)/len(a):4.0%}")
    for r in sorted(z,key=lambda r:-r['views'])[:k]: print(f"        {r['views']:>8,} {r['published_text']:>7} {r['length_text']:>8} {r['channel_name'][:22]:22} {r['title'][:92]}")
CA=r"canad|british columbia|\bbc\b|b\.c\.|alberta|yukon|calgary|edmonton|vancouver|prairie|manitoba|saskatchewan"
show('Winter weather forecasts, Canada',pool(['weather'],F,CA+r'|winter|snow|storm',300))
show('Lists of towns (BC/Alberta/Canada)',pool(['town_lists'],F,r'town|ghost|places'))
show('One town/company-town history',pool(['town_history'],F,r'town|mine|coal|company|village|rise and fall',480,r'^\W*\d+ '))
show('Canadian wildlife / predators',pool(['wildlife'],F,r'wild|grizzl|wol(f|ves)|bear|predator|cougar|lynx|moose'))
show('BC/Alberta roads and highways',pool(['roads'],F,r'highway|road|bridge|tunnel|coquihalla|sea.to.sky'))
show('City geography explainers',pool(['city'],F,r'calgary|vancouver|edmonton|victoria'))
show('2-hour "WILD ___" nature films',pool(['wild canada','4k nature'],REL,r'wild|nature|documentary',3600))
