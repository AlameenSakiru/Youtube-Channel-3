"""Tag research step 1 (video 2): YouTube autocomplete, CA + US, seeds + a-z expansions. Stops on any non-200."""
import json, time, random, string, sys
sys.path.insert(0, "/home/user/Youtube-Channel-3/scripts")
from yt_common import session
s = session()
SEEDS = ["el nino", "el nino canada", "el nino winter", "el nino winter canada", "el nino 2026", "el nino 2027", "el nino 2026 2027",
 "super el nino", "super el nino 2026", "strongest el nino", "strongest el nino on record", "record el nino", "godzilla el nino",
 "mega el nino", "el nino explained", "what is el nino", "el nino vs la nina", "la nina 2027", "el nino 1997", "el nino 2023",
 "el nino arctic", "el nino north", "warm november", "warmest november on record", "warmest november", "canada warm winter",
 "warm winter canada", "no snow canada", "canada winter 2026", "canada winter forecast", "winter forecast canada 2026",
 "environment canada winter outlook", "northwest territories", "northwest territories weather", "yellowknife", "yellowknife weather",
 "fort simpson", "norman wells", "tulita", "mackenzie river", "mackenzie valley winter road", "mackenzie valley highway",
 "winter road", "winter roads", "ice road canada", "ice road", "ice crossing", "ice bridge", "dawson city ice bridge",
 "arctic warming", "canadian arctic", "canada north", "climate change canada", "climate change arctic", "alberta drought",
 "alberta snowpack", "bc snowpack", "pineapple express", "jet stream", "canada weather", "winter is late", "where is winter"]
ALPHA = ["el nino ", "el nino canada ", "winter road ", "yellowknife ", "northwest territories ", "super el nino "]
queries = SEEDS + [a + c for a in ALPHA for c in string.ascii_lowercase]
out = {}; n = 0
for q in queries:
    for gl in ("CA", "US"):
        r = s.get("https://suggestqueries.google.com/complete/search", params={"client": "firefox", "ds": "yt", "q": q, "hl": "en", "gl": gl}, timeout=20)
        if r.status_code != 200:
            print("STOP status", r.status_code, q, r.headers.get("Retry-After")); json.dump(out, open("autocomplete.json", "w"), indent=1); sys.exit(0)
        out[f"{q}|{gl}"] = r.json()[1]; n += 1
        time.sleep(random.uniform(0.8, 1.5))
json.dump(out, open("autocomplete.json", "w"), indent=1)
print("requests", n, "unique suggestions", len({x for v in out.values() for x in v}))
