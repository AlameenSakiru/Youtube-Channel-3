"""Would the word "forecast" in the title help? Recent videos by independent channels with Canada and winter or El Nino in the title."""
import json,re,statistics as st
D=json.load(open('serp.json')); NEWS=re.compile(r'ctv|cbc|global news|citynews|weather network|news|météo|the national|tvo|ryan hall',re.I); V={}
for r in D.values():
    for x in r:
        t=x['title'] or ''
        if x['age_days_lower'] is not None and x['age_days_lower']<=31 and (x['length_sec'] or 0)>180 and not NEWS.search(x['channel_name'] or '') and re.search('canad',t,re.I) and re.search(r'winter|el ni',t,re.I): V[x['video_id']]=x
X=list(V.values()); w=[x for x in X if re.search('forecast',x['title'],re.I)]; o=[x for x in X if x not in w]; m=lambda a:int(st.median([x['views'] or 0 for x in a])); print(len(X),'videos |','with "forecast":',len(w),'typical',f'{m(w):,}','| without:',len(o),'typical',f'{m(o):,}')
C={x['channel_name'] for x in w}&{x['channel_name'] for x in o}; print('same channel, better with "forecast":',sum(m([x for x in w if x['channel_name']==c])>m([x for x in o if x['channel_name']==c]) for c in C),'of',len(C))
