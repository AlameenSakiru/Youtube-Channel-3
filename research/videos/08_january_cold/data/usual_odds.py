"""How often does each city get a cold week (7 days, 5+ below the 1991-2020 normal) in January 1-30? Station records since 1951, and the last 30 and 36 winters alone."""
import sys, os, json, datetime as dt, statistics as st
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, "/home/user/Youtube-Channel-3/research/videos/07_january_outlook/data")
from past_winters import DATA
D = dt.date; nor = lambda c, d: DATA[c][1][min(d.timetuple().tm_yday, 365)]; now = json.load(open(H + "/gefs_cities_20261227.json")); J27 = [D(2027, 1, 1) + dt.timedelta(k) for k in range(30)]; out = {}
EL = (1958, 1966, 1973, 1983, 1992, 1998, 2010, 2016, 2024)
for c in ("Halifax", "St. John's", "Vancouver", "Toronto", "Yellowknife", "Montreal", "Ottawa", "Winnipeg", "Whitehorse", "Edmonton", "Calgary", "Regina", "Saskatoon"):
    T = DATA[c][0]; R = {}
    for y in range(1951, 2027):
        v = [(sum(T[d]) / 2 - nor(c, d)) if d in T else None for d in (D(y, 1, 1) + dt.timedelta(k) for k in range(30))]; w = [st.mean(v[k:k + 7]) for k in range(24) if None not in v[k:k + 7]]
        if len(w) >= 18 or (w and min(w) <= -5): R[y] = min(w)
    f = lambda Y: (sum(R[y] <= -5 for y in Y if y in R), sum(y in R for y in Y)); a, b, e = f(range(1951, 2027)), f(range(1991, 2021)), f(EL); r = f(range(2007, 2027)); n = sum(min(st.mean([now[f"{c}|{d}"][i] for d in J27][k:k + 7]) for k in range(24)) <= -5 for i in range(31)); out[c] = dict(all=a, n30=b, last20=r, el=e, now=n, last=max((y for y in R if R[y] <= -5), default=None))
    print(f"{c:12} 1951-2026 {a[0]:2}/{a[1]} = {a[0] / a[1]:.0%} | 1991-2020 {b[0]:2}/{b[1]} = {b[0] / b[1]:.0%} | last 20 {r[0]}/{r[1]} = {r[0] / r[1]:.0%} | strong El Nino {e[0]}/{e[1]} | this year {n}/31 = {n / 31:.0%} | last one: January {out[c]['last']}")
json.dump(out, open(H + "/usual_odds.json", "w"), indent=0)
