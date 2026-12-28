"""How often does a whole January (1-30) pass without a cold week (7 days, 5+ below normal) in any of the 13 cities? Station records since 1951; missing days are filled from Environment Canada for 2021-2026."""
import sys, os, csv, json, collections, datetime as dt, statistics as st
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, "/home/user/Youtube-Channel-3/research/videos/07_january_outlook/data")
from past_winters import DATA
D = dt.date; nor = lambda c, d: DATA[c][1][min(d.timetuple().tm_yday, 365)]; E = collections.defaultdict(dict)
C = ("Halifax", "St. John's", "Vancouver", "Toronto", "Yellowknife", "Montreal", "Ottawa", "Winnipeg", "Whitehorse", "Edmonton", "Calgary", "Regina", "Saskatoon")
for q in csv.DictReader(open(H + "/eccc_januaries.csv", encoding="utf8")): E[q["city"]][D.fromisoformat(q["date"])] = (float(q["high_c"]) + float(q["low_c"])) / 2
R = {}
for y in range(1951, 2027):
    hit = []; short = []
    for c in C:
        v = []
        for k in range(30): d = D(y, 1, 1) + dt.timedelta(k); t = E[c].get(d); t = t if t is not None else (sum(DATA[c][0][d]) / 2 if d in DATA[c][0] else None); v.append(None if t is None else t - nor(c, d))
        w = [st.mean(v[k:k + 7]) for k in range(24) if None not in v[k:k + 7]]
        if w and min(w) <= -5: hit.append((c, round(min(w), 1)))
        elif len(w) < 20: short.append((c, len(w)))
    R[y] = (hit, short)
print("Januarys without a cold week in any of the 13 cities (cities whose records are too short to be sure in brackets):", [(y, s) for y, (h, s) in R.items() if not h])
print("Januarys with a cold week in only one or two of them:", [(y, h, s) for y, (h, s) in R.items() if 0 < len(h) <= 2])
print("number of cities with one, by year:", {y: len(h) for y, (h, s) in R.items()}); print("middle:", st.median(len(h) for h, s in R.values()))
for a, b in ((1951, 1990), (1991, 2020), (2007, 2026)): v = [len(R[y][0]) for y in range(a, b + 1)]; print(a, b, "average number of the 13 cities with a cold week", round(st.mean(v), 1), "years with none", sum(x == 0 for x in v))
B = json.load(open(f"{H}/gefs_cities_20261227.json")); J = [D(2027, 1, 1) + dt.timedelta(k) for k in range(30)]
n = [sum(min(st.mean([B[f"{c}|{d}"][i] for d in J][k:k + 7]) for k in range(24)) <= -5 for c in C) for i in range(31)]; print("this year, number of cities with one in each of the 31 versions:", sorted(n), "none at all in", sum(x == 0 for x in n), "average", round(st.mean(n), 1))
json.dump({y: [h, s] for y, (h, s) in R.items()}, open(H + "/no_cold_at_all.json", "w"), ensure_ascii=False, indent=0)
