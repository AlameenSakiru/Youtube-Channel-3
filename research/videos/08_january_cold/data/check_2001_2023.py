"""The two Januarys (2001 and 2023) without a cold week in any of the 13 cities: coldest 7 days of every city, days on record, and what a missing day could change (every missing day is also set to 25 degrees below normal: does a cold week appear?)."""
import csv, os, sys, collections, datetime as dt, statistics as st
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, "/home/user/Youtube-Channel-3/research/videos/07_january_outlook/data")
from past_winters import DATA
E = collections.defaultdict(dict)
for q in csv.DictReader(open(H + "/eccc_januaries.csv", encoding="utf8")): E[q["city"]][dt.date.fromisoformat(q["date"])] = (float(q["high_c"]) + float(q["low_c"])) / 2
for y in (2001, 2023):
    for c in ("Halifax", "St. John's", "Vancouver", "Toronto", "Yellowknife", "Montreal", "Ottawa", "Winnipeg", "Whitehorse", "Edmonton", "Calgary", "Regina", "Saskatoon"):
        v = []
        for k in range(30): d = dt.date(y, 1, 1) + dt.timedelta(k); t = E[c].get(d); t = t if t is not None else (sum(DATA[c][0][d]) / 2 if d in DATA[c][0] else None); v.append(None if t is None else t - DATA[c][1][d.timetuple().tm_yday])
        w = [st.mean(v[k:k + 7]) for k in range(24) if None not in v[k:k + 7]]; x = [-25 if q is None else q for q in v]; z = min(st.mean(x[k:k + 7]) for k in range(24)); miss = [k + 1 for k, q in enumerate(v) if q is None]
        print(y, f"{c:12} coldest 7 days {min(w):+.1f} against normal | {30 - len(miss)} of 30 days, missing {miss} | even if each missing day had been 25 below normal: {z:+.1f}")
