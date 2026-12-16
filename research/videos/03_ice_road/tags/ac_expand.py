"""Tag research step 1: YouTube autocomplete (what people type), CA + US, seeds + a-z expansions."""
import json, time, random, requests, string, sys
s = requests.Session(); s.headers.update({"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Chrome/131.0 Safari/537.36"})
SEEDS = ["ice road", "ice roads", "ice road truckers", "ice road truckers season 1", "ice road canada", "ice road truckers canada",
 "winter road", "winter roads canada", "tibbitt to contwoyto", "tibbitt contwoyto winter road", "diavik", "diavik diamond mine",
 "ekati diamond mine", "gahcho kue", "diamond mine canada", "canadian diamond mine", "yellowknife", "yellowknife ice road",
 "northwest territories", "bathurst caribou", "caribou herd", "caribou migration", "caribou decline", "barren ground caribou",
 "arctic canada", "canadian arctic", "most dangerous road", "ice road closed", "ice road 2026", "ice road 2027", "lupin mine",
 "ice road trucking", "arctic road", "grays bay road", "caribou crossing", "ice road documentary", "how ice roads are built",
 "ice road melting", "ice roads climate change", "frozen lake road", "driving on frozen lake", "diamond mines", "caribou",
 "ice road truckers real", "ice road truckers filming location"]
ALPHA = ["ice road ", "ice road truckers ", "caribou ", "yellowknife ", "diamond mine ", "winter road "]
queries = SEEDS + [a + c for a in ALPHA for c in string.ascii_lowercase]
out = {}; n = 0
for q in queries:
    for gl in ("CA", "US"):
        try:
            r = s.get("https://suggestqueries.google.com/complete/search", params={"client": "firefox", "ds": "yt", "q": q, "hl": "en", "gl": gl}, timeout=20)
            if r.status_code != 200:
                print("STOP status", r.status_code, q); json.dump(out, open("autocomplete.json", "w"), indent=1); sys.exit(0)
            out[f"{q}|{gl}"] = r.json()[1]
        except Exception as e:
            print("ERR", q, e); out[f"{q}|{gl}"] = []
        n += 1
        time.sleep(random.uniform(0.8, 1.5))
json.dump(out, open("autocomplete.json", "w"), indent=1)
print("requests", n, "unique suggestions", len({x for v in out.values() for x in v}))
