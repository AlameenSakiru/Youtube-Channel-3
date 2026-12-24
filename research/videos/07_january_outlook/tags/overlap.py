"""Which phrases are really the same search? Two phrases that bring up mostly the same videos need only one tag."""
import json
D=json.load(open('serp.json')); S={o['q']:o for o in json.load(open('scores.json'))}
import re
OK=[q for q,o in S.items() if o['real'] and (o['canada']>=.45)]; top={q:[x['video_id'] for x in D[q][:12]] for q in OK}
ov=lambda a,b:len(set(top[a])&set(top[b]))/min(len(top[a]),len(top[b]))
if __name__=='__main__':
    G=[]
    for q in sorted(OK,key=lambda q:-S[q]['times']):
        for g in G:
            if ov(q,g[0])>=.5: g.append(q); break
        else: G.append([q])
    print(len(OK),'real Canadian searches fall into',len(G),'groups that share at least half of their top 12 results')
    for g in G: print('-',g[0],'|',', '.join(f'{q} ({ov(q,g[0]):.0%})' for q in g[1:]))
