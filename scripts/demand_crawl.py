"""Demand crawl: views-sorted 'this week' and 'this month' results for many keywords; saves rows with views/day."""
import sys, os, json, urllib.parse, datetime
sys.path.insert(0, os.path.dirname(__file__))
from yt_common import *
from search_scrape import parse_search
OUT = sys.argv[1]
KW = {
 "canada_places": ["canada documentary", "british columbia documentary", "alberta towns", "alberta history", "saskatchewan towns", "manitoba history",
                   "yukon documentary", "northwest territories documentary", "nunavut documentary", "newfoundland documentary", "nova scotia history",
                   "ontario towns", "quebec history", "canadian history", "canada geography", "canadian rockies", "vancouver island history",
                   "northern canada", "canada ghost towns", "canada small towns", "canada most isolated towns", "living in canada 4k"],
 "canada_themes": ["canada winter documentary", "ice road canada", "canada abandoned places", "canada mysteries", "canada railway history",
                   "trans canada highway", "hudson bay documentary", "arctic canada documentary", "canada megaprojects", "canada economy explained",
                   "first nations history", "klondike gold rush", "alaska highway", "great lakes history", "canada vs usa"],
 "adjacent": ["alaska documentary", "american towns documentary", "appalachia documentary", "ghost towns america", "most isolated places on earth",
              "geography documentary", "4k documentary living in", "why nobody lives here", "is hiding something nobody talks about", "the real reason why",
              "history documentary", "engineering documentary", "railroad history", "abandoned places documentary", "winter survival documentary",
              "avalanche documentary", "dangerous roads", "remote towns documentary", "island documentary", "gold rush history"],
}
VAR = {"views_week": "CAMSBAgDEAE%3D", "views_month": "CAMSBAgEEAE%3D"}
s = session(); rows = []; n = 0
for group, kws in KW.items():
    for kw in kws:
        for vn, sp in VAR.items():
            try:
                d = get_initial_data(s, "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(kw) + "&sp=" + sp)
            except BotCheck as e:
                print("STOP", e); json.dump(rows, open(OUT, "w")); sys.exit(0)
            for r in (parse_search(d) if d else []):
                age = r.get("age_days_mid") or r.get("age_days_lower")
                r.update({"group": group, "keyword": kw, "variant": vn,
                          "views_per_day": round((r["views"] or 0) / max(age or 0.5, 0.5), 1) if r.get("views") is not None else None})
                rows.append(r)
            n += 1
            if n % 20 == 0: print(n, "pages", flush=True)
            polite_sleep()
json.dump({"fetched_utc": datetime.datetime.now(datetime.UTC).isoformat(), "rows": rows}, open(OUT, "w"))
print("done pages", n, "rows", len(rows))
