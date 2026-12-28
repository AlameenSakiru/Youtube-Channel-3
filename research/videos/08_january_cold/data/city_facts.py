"""Facts for each of the 13 cities: the forecast week by week (NOAA GEFS run of 27 December 2026, middle of 31), December so far, snow on the ground, what a cold week would mean there, and Edmonton in January 2024."""
import json, csv, io, sys, datetime as dt, statistics as st, os
H = os.path.dirname(os.path.abspath(__file__)); O7 = "/home/user/Youtube-Channel-3/research/videos/07_january_outlook/data"; sys.path.insert(0, O7)
from past_winters import DATA
D = dt.date; B = json.load(open(H + "/gefs_cities_20261227.json")); C = list(dict.fromkeys(k.split("|")[0] for k in B)); nor = lambda c, d: DATA[c][1][min(d.timetuple().tm_yday, 365)]
W = [("Dec28-Jan3", D(2026, 12, 28)), ("Jan4-10", D(2027, 1, 4)), ("Jan11-17", D(2027, 1, 11)), ("Jan18-24", D(2027, 1, 18)), ("Jan24-30", D(2027, 1, 24))]
print("middle forecast, average temperature (against normal), week by week")
for c in C:
    r = []
    for n, a in W: dd = [a + dt.timedelta(k) for k in range(7)]; v = [st.mean(B[f"{c}|{d}"][i] for d in dd) for i in range(31)]; N = st.mean(nor(c, d) for d in dd); r.append(f"{n} {st.median(v) + N:+.1f} ({st.median(v):+.1f})")
    print(f"{c:12} " + " | ".join(r))
ID = {"Vancouver": "1108395", "Whitehorse": "2101303", "Yellowknife": "2204101", "Calgary": "3031092", "Edmonton": "3012216", "Saskatoon": "4057152", "Regina": "4016566", "Winnipeg": "5023227", "Toronto": "6158731", "Ottawa": "6106001", "Montreal": "7025251", "Halifax": "8202251", "St. John's": "8403505"}
print("\nDecember 2026 at the airport (Environment Canada): highest, lowest, days above freezing (max), days with 1+ mm, total mm, last snow-on-ground readings")
for c in C:
    R = [q for q in csv.DictReader(io.StringIO(open(f"{H}/eccc_2026/{ID[c]}_2026.csv", encoding="utf-8-sig").read())) if q["Date/Time"] >= "2026-12-01" and q["Max Temp (°C)"]]
    f = lambda k: [(float(q[k]), q["Date/Time"][8:]) for q in R if q.get(k)]; p = f("Total Precip (mm)"); s = [(q["Date/Time"][8:], q["Snow on Grnd (cm)"]) for q in R if q.get("Snow on Grnd (cm)")]
    print(f"{c:12} high {max(f('Max Temp (°C)'))} low {min(f('Min Temp (°C)'))} | above 0: {sum(v > 0 for v, _ in f('Max Temp (°C)'))} of {len(R)} days | wet days {sum(v >= 1 for v, _ in p)} | {sum(v for v, _ in p):.0f} mm | snow {s[-4:]}")
print("\ncoldest night in the coldest January week, in Januarys whose coldest week was 5 to 10 below normal (a cold week, not a brutal one), since 1951")
for c in C:
    T = DATA[c][0]; L = []
    for y in range(1951, 2027):
        dd = [D(y, 1, 1) + dt.timedelta(k) for k in range(31)]; v = [(sum(T[d]) / 2 - nor(c, d)) if d in T else None for d in dd]; w = [(st.mean(v[k:k + 7]), k) for k in range(25) if None not in v[k:k + 7]]
        if w and -10 < min(w)[0] <= -5: k = min(w)[1]; L.append(min(T[d][1] for d in dd[k:k + 7]))
    print(f"{c:12} {st.median(L):6.1f}  from {len(L)} Januarys")
print("\nEdmonton International Airport, December 2023 to February 2024 (Environment Canada, via NOAA)")
T = DATA["Edmonton"][0]; a = [sum(T[d]) / 2 - nor("Edmonton", d) for d in (D(2023, 12, 1) + dt.timedelta(k) for k in range(31)) if d in T]; print("December 2023 against normal", round(st.mean(a), 1), "from", len(a), "days; 24-26 December (high, low):", [T.get(D(2023, 12, k)) for k in (24, 25, 26)])
for d in [D(2024, 1, k) for k in range(5, 32)] + [D(2024, 2, k) for k in (1, 2)]: print(f"{d:%b %d}", T.get(d), end="; ")
print()
