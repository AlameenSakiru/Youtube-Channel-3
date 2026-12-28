"""How popular is a search? The fewer letters you must type before YouTube (Canada) offers it, the more people search it. Binary search over the length of the prefix, one request a second, answers cached. Usage: letters.py phrases.txt"""
import urllib.request, urllib.parse, json, time, sys, os
UA = "Mozilla/5.0 (X11; Linux x86_64) DocumentaryResearch/1.0"; C = json.load(open("prefix_cache.json")) if os.path.exists("prefix_cache.json") else {}; O = json.load(open("letters.json")) if os.path.exists("letters.json") else {}
def ask(p):
    if p not in C:
        for k in range(3):
            try: C[p] = [x.lower() for x in json.loads(urllib.request.urlopen(urllib.request.Request("https://suggestqueries.google.com/complete/search?" + urllib.parse.urlencode({"client": "firefox", "ds": "yt", "hl": "en", "gl": "ca", "q": p}), headers={"User-Agent": UA}), timeout=15).read().decode("utf8", "replace"))[1]]; break
            except Exception as e: print("retry", p, str(e)[:60], flush=True); time.sleep(8)
        else: raise SystemExit("stopped")
        time.sleep(1.0)
    return C[p]
for q in [l.strip().lower() for l in open(sys.argv[1], encoding="utf8") if l.strip()]:
    if q in O: continue
    if q not in ask(q): O[q] = None; continue            # YouTube does not offer it even when typed in full
    lo, hi = 1, len(q)
    while lo < hi:
        m = (lo + hi) // 2
        if q in ask(q[:m]): hi = m
        else: lo = m + 1
    O[q] = lo; json.dump(O, open("letters.json", "w"), ensure_ascii=False, indent=0); json.dump(C, open("prefix_cache.json", "w"), ensure_ascii=False)
json.dump(O, open("letters.json", "w"), ensure_ascii=False, indent=0); json.dump(C, open("prefix_cache.json", "w"), ensure_ascii=False); print("DONE", len(O), "phrases,", len(C), "requests", flush=True)
