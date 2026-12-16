"""Google Trends interest over time (Canada, past 90 days) for a few terms, via the public Trends web endpoints.
Stops on 429 / non-200 (no retries around limits)."""
import requests, json, time, sys
s = requests.Session(); s.headers["User-Agent"] = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"
r0 = s.get("https://trends.google.com/trends/?geo=CA", timeout=30); print("home", r0.status_code)
def explore(terms, geo, timeframe):
    req = {"comparisonItem": [{"keyword": t, "geo": geo, "time": timeframe} for t in terms], "category": 0, "property": ""}
    r = s.get("https://trends.google.com/trends/api/explore", params={"hl": "en-US", "tz": "0", "req": json.dumps(req)}, timeout=30)
    print("explore", r.status_code)
    if r.status_code != 200: sys.exit("STOP")
    w = json.loads(r.text[5:])["widgets"]; ts = [x for x in w if x["id"] == "TIMESERIES"][0]
    time.sleep(3)
    r = s.get("https://trends.google.com/trends/api/widgetdata/multiline", params={"hl": "en-US", "tz": "0", "req": json.dumps(ts["request"]), "token": ts["token"]}, timeout=30)
    print("multiline", r.status_code)
    if r.status_code != 200: sys.exit("STOP")
    return json.loads(r.text[5:])["default"]["timelineData"]
out = {}
for name, terms, geo in [("ca_elnino_vs_winter", ["el nino", "no snow", "winter forecast", "polar vortex", "ice road"], "CA"),
                         ("ca_north", ["yellowknife", "whitehorse", "dawson city", "ice road", "el nino"], "CA")]:
    out[name] = {"terms": terms, "data": explore(terms, geo, "today 3-m")}
    json.dump(out, open("trends_ca.json", "w"), indent=0)
    time.sleep(8)
print("ok")
