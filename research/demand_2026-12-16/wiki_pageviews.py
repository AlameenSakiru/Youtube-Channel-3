"""Daily English-Wikipedia pageviews (users only) for candidate topics, 1 Oct - 15 Dec 2026, from the Wikimedia REST API."""
import requests, json, time, urllib.parse, statistics as st
ARTS = ["Alaska_Highway","Dawson_City","Rogers_Pass_(British_Columbia)","Churchill,_Manitoba","Hudson's_Bay_Company","Drumheller","Bella_Coola,_British_Columbia",
 "Tibbitt_to_Contwoyto_Winter_Road","Ice_road","Ice_Road_Truckers","Yukon","Northwest_Territories","Nunavut","Shoal_Lake_Aqueduct",
 "Klondike_Gold_Rush","White_Pass_and_Yukon_Route","Moose_Jaw","Grande_Cache","Lake_Superior","Tumbler_Ridge","Haida_Gwaii","Yellowknife",
 "Whitehorse","Kicking_Horse_Pass","SS_Edmund_Fitzgerald","Diavik_Diamond_Mine","Ekati_Diamond_Mine","Mackenzie_Highway","Dempster_Highway",
 "Inuvik","Rankin_Inlet","Iqaluit","Banff_National_Park","Canadian_Pacific_Railway","Northwest_Passage","Franklin's_lost_expedition",
 "Klondike,_Yukon","Fort_McMurray","Prince_Rupert,_British_Columbia","Tuktoyaktuk","Great_Bear_Lake","Great_Slave_Lake","Hudson_Bay",
 "Caribou","Polar_bear","Aurora","Canadian_Rockies","Vancouver_Island","Trans-Canada_Highway","Coquihalla_Highway"]
s = requests.Session(); s.headers["User-Agent"] = "TrueWestResearch/1.0 (pageview research script)"
import os
out = json.load(open("wiki_pageviews.json")) if os.path.exists("wiki_pageviews.json") else {}
for a in ARTS:
    if a in out: continue
    u = ("https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/"
         + urllib.parse.quote(a, safe="") + "/daily/20261001/20261215")
    r = s.get(u, timeout=30)
    if r.status_code == 429:
        wait = min(int(r.headers.get("Retry-After", "60") or 60), 300); print("429, waiting", wait, flush=True); time.sleep(wait)
        r = s.get(u, timeout=30)
        if r.status_code == 429: print("STOP 429 again"); break
    if r.status_code != 200: print("miss", a, r.status_code); continue
    out[a] = {i["timestamp"][:8]: i["views"] for i in r.json()["items"]}
    time.sleep(3)
json.dump(out, open("wiki_pageviews.json", "w"), indent=0)
rows = []
for a, d in out.items():
    v = [d[k] for k in sorted(d)]
    if len(v) < 60: continue
    oct_ = st.mean(v[:31]); last14 = st.mean(v[-14:]); last3 = st.mean(v[-3:])
    rows.append((a, round(last14), round(oct_), last14 / oct_, round(last3)))
rows.sort(key=lambda r: -r[1])
print(f"{'article':35} {'avg/day 2-15 Dec':>16} {'avg/day Oct':>11} {'change':>7} {'13-15 Dec':>9}")
for r in rows: print(f"{r[0]:35} {r[1]:>16,} {r[2]:>11,} {r[3]:>6.2f}x {r[4]:>9,}")
