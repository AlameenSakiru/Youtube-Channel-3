"""Demand crawl: views-sorted 'this week' and 'this month' results for many keywords; saves rows with views/day."""
import sys, os, json, urllib.parse, datetime
sys.path.insert(0, "/home/user/Youtube-Channel-3/scripts")
from yt_common import *
from search_scrape import parse_search
OUT = sys.argv[1]
KW = {
 "west_north_places": ["yukon winter", "whitehorse yukon", "dawson city", "yellowknife winter", "inuvik", "tuktoyaktuk", "churchill manitoba",
   "haida gwaii", "bella coola", "prince rupert", "fort mcmurray", "banff winter", "jasper national park", "drumheller", "rocky mountains documentary",
   "okanagan", "kootenay", "northern british columbia", "saskatchewan history", "canadian prairies", "rankin inlet", "iqaluit", "nunavik"],
 "west_north_themes": ["minus 40 canada", "coldest place in canada", "winter road", "inuit", "permafrost", "northern lights canada", "polar bears churchill",
   "caribou migration", "wolves canada", "grizzly bear canada", "avalanche canada", "via rail canadian", "canadian pacific railway", "canada mining",
   "canada gold mine", "oil sands", "canada dam", "canada bridge", "canada tunnel", "canada wildfire", "canada storm", "abandoned mine canada",
   "shipwreck canada", "hudson's bay company", "fur trade", "canada history documentary", "canada explained", "why canada", "canadian geography",
   "dinosaur alberta", "canada megaproject", "arctic sovereignty", "northwest passage"],
 "adjacent2": ["alaska winter", "alaska history", "greenland", "iceland documentary", "siberia documentary", "norway arctic", "montana history",
   "remote cabin winter", "off grid canada", "svalbard", "faroe islands", "antarctica documentary", "deadliest roads", "trucking documentary"],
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
