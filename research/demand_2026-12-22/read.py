"""Read crawl rows: English long videos <=31 days old, ranked; first pass before channel sizes."""
import json, re, collections, sys
R=json.load(open('search_rows.json')); V={}
for k,rows in R.items():
    g,q,v=k.split('|')
    for r in rows:
        if not r.get('views') or (r.get('length_sec') or 0)<480: continue
        x=V.setdefault(r['video_id'],{**r,'q':set(),'g':set()}); x['q'].add(q); x['g'].add(g)
asc=lambda t: sum(ord(c)<128 for c in t)/max(1,len(t))>.93
L=[x for x in V.values() if asc(x['title'] or '') and (x['age_days_lower'] or 99)<=31]
if __name__=='__main__':
    print(len(V),'long videos',len(L),'english-ish'); 
    for g in sorted({g for x in L for g in x['g']}):
        z=sorted([x for x in L if g in x['g']],key=lambda x:-x['views'])
        print(f"\n## {g} n={len(z)}")
        for x in z[:int(sys.argv[1]) if len(sys.argv)>1 else 28]: print(f"{x['views']:>9,} {x['published_text']:>9} {x['length_text']:>8} | {(x['channel_name'] or '')[:24]:24} | {x['title'][:115]} [{sorted(x['q'])[0]}]")
