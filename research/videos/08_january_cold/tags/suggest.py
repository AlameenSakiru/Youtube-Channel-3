"""What people in Canada type into YouTube: YouTube's own search suggestions (gl=ca). One request a second. Usage: suggest.py seeds.txt"""
import urllib.request, urllib.parse, json, time, sys, os
UA = "Mozilla/5.0 (X11; Linux x86_64) DocumentaryResearch/1.0"; OUT = "suggestions.json"; D = json.load(open(OUT)) if os.path.exists(OUT) else {}
S = [s.rstrip("\n") for s in open(sys.argv[1], encoding="utf8") if s.strip()]; bad = 0
for n, q in enumerate(S):
    if q in D: continue
    for k in range(3):
        try:
            r = json.loads(urllib.request.urlopen(urllib.request.Request("https://suggestqueries.google.com/complete/search?" + urllib.parse.urlencode({"client": "firefox", "ds": "yt", "hl": "en", "gl": "ca", "q": q}), headers={"User-Agent": UA}), timeout=15).read().decode("utf8", "replace")); D[q] = r[1]; bad = 0; break
        except Exception as e: print("retry", q, str(e)[:80], flush=True); bad += 1; time.sleep(8)
    if bad >= 6: print("too many failures, stopping", flush=True); break
    time.sleep(1.0)
    if n % 20 == 0: json.dump(D, open(OUT, "w"), ensure_ascii=False, indent=0)
json.dump(D, open(OUT, "w"), ensure_ascii=False, indent=0); print("DONE", len(D), "seeds", flush=True)
