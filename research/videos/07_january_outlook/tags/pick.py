"""1) How much of YouTube's ranking is explained by words in the title? 2) Choose the best tags that fit in 500 characters."""
import json,re,math,itertools
D=json.load(open('serp.json')); S={o['q']:o for o in json.load(open('scores.json'))}
norm=lambda s:re.sub(r'[^a-z0-9 ]',' ',s.lower().replace('ñ','n').replace("'s",'').replace('’s','').replace('é','e')).split(); STOP={'the','a','for','will','how','what','of','on','to','means','is','it','be','in'}
stem=lambda w:{'canadian':'canada','canadians':'canada','forecasts':'forecast','winters':'winter'}.get(w,w)
def words(q): return {stem(w) for w in norm(q)}-STOP
a=[];b=[]
for q,r in D.items():
    w={x for x in words(q) if not x.isdigit()}
    for i,x in enumerate(r[:20]): t=words(x['title'] or ''); (a if i<5 else b).append(len(w&t)/max(1,len(w)))
print(f"words of the search found in the title: top 5 results {sum(a)/len(a):.0%}, results 6-20 {sum(b)/len(b):.0%}; all the words present: top 5 {sum(v>=.999 for v in a)/len(a):.0%}")
T="Canada's Winter Belongs to El Niño. January Could Change That"; have=words(T); print('words our title already has:',sorted(have&{'canada','winter','el','nino','january'}))
FIT=[('ice storm',.75),('coldest',.3),('ontario',.7),('quebec',.65),('montreal',.6),('bc',.5),('atlantic',.5),('manitoba',.85),('saskatchewan',.85),('polar vortex',.95)]
MUST=re.compile(r'canad|alberta|western|manitoba|saskat|ontario|quebec|atlantic|\bbc\b|ice storm 1998')
C=[]
for q,o in S.items():
    if not o['real'] or not MUST.search(q): continue
    fit=min([f for k,f in FIT if k in q] or [1]); topic=max(o['canada'],.5 if 'nino' in q and o['elnino']>.85 else 0); v=(1+math.log2(o['times']))/math.sqrt(o['best'])*topic*math.log10(10+(o['indmed'] or o['med']))*fit; C.append((v,q,words(q)))
C.sort(reverse=True); cost=lambda t:len(t)+(2 if ' ' in t else 0)+1; chosen=[]; used=0; seen=set(); pool=C[:]
while pool:
    best=None
    for v,q,w in pool:
        if used+cost(q)-1>498: continue
        new=len(w-seen)/len(w); same=any(w==c[2] for c in chosen); sc=v*(0.30+0.70*new)*(0.35 if same else 1)/cost(q)**.6
        if best is None or sc>best[0]: best=(sc,v,q,w)
    if not best: break
    chosen.append((best[1],best[2],best[3])); used+=cost(best[2]); seen|=best[3]; pool=[p for p in pool if p[1]!=best[2]]
print('\nranked by the data alone:',', '.join(q for v,q,w in C[:24])); print(f'\npicked to cover the most different searches ({used-1} characters):'); print(', '.join(q for v,q,w in chosen))
