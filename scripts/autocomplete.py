"""YouTube search autocomplete (what people type). Usage: autocomplete.py out.json seed1 seed2 ..."""
import sys, json, time, random, requests
s = requests.Session(); s.headers.update({"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Chrome/131.0 Safari/537.36"})
out = {}
for seed in sys.argv[2:]:
    for gl in ("CA", "US"):
        try:
            r = s.get("https://suggestqueries.google.com/complete/search", params={"client": "firefox", "ds": "yt", "q": seed, "hl": "en", "gl": gl}, timeout=20)
            sug = r.json()[1] if r.status_code == 200 else []
        except Exception as e:
            sug = []; print("ERR", seed, e)
        out[f"{seed}|{gl}"] = sug
        time.sleep(random.uniform(0.8, 1.6))
json.dump(out, open(sys.argv[1], "w"), indent=1)
for k, v in out.items():
    print(f"{k}: " + " ; ".join(v[:10]))
