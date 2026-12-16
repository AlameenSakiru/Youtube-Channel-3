"""YouTube autocomplete (suggestqueries, ds=yt) for video-2 seed phrases, Canada and US."""
import requests, json, time
SEEDS = ["el nino", "el nino canada", "el nino winter", "super el nino", "godzilla el nino", "strongest el nino",
 "el nino 2026", "el nino 2027", "canada winter", "canada winter 2026", "canada winter forecast", "warm winter",
 "no snow", "no snow canada", "where is winter", "why is it so warm", "why is canada so warm", "winter is late",
 "ice road", "ice roads", "ice road canada", "winter road", "ice road closed", "ice bridge", "dawson city ice bridge",
 "yellowknife winter", "northwest territories", "yukon winter", "arctic warming", "canada arctic", "polar vortex",
 "mackenzie river", "winter like 1998", "ice storm 1998", "canada winter 1998"]
s = requests.Session(); s.headers["User-Agent"] = "Mozilla/5.0"
out = {}
for gl in ["CA", "US"]:
    for q in SEEDS:
        r = s.get("https://suggestqueries.google.com/complete/search", params={"client": "firefox", "ds": "yt", "gl": gl, "hl": "en", "q": q}, timeout=20)
        if r.status_code != 200: print("STOP", r.status_code); break
        out[f"{gl}|{q}"] = r.json()[1]
        time.sleep(1.2)
json.dump(out, open("autocomplete_v2.json", "w"), indent=1)
for k, v in out.items(): print(k, "→", " · ".join(v[:10]))
