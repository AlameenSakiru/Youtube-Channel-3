import urllib.request,urllib.parse,json,time,sys,os
OUT=sys.argv[1]; D=json.load(open(OUT)) if os.path.exists(OUT) else {}
for q in sys.argv[2].split('|'):
    if q in D: continue
    try: D[q]=json.loads(urllib.request.urlopen(urllib.request.Request('https://suggestqueries.google.com/complete/search?'+urllib.parse.urlencode({'client':'firefox','ds':'yt','hl':'en','gl':'ca','q':q}),headers={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) DocumentaryResearch/1.0'}),timeout=12).read().decode('utf8','replace'))[1]
    except Exception as e: print(q,'failed',str(e)[:60])
    time.sleep(.8)
json.dump(D,open(OUT,'w'),ensure_ascii=False,indent=0)
for q in sys.argv[2].split('|'): print(f"{q:28}-> {len(D.get(q,[]))}: {', '.join(D.get(q,[])[:7])}")
