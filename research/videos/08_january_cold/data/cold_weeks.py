"""How many of NOAA's 31 forecast runs give each city at least one cold week in January? Usage: cold_weeks.py gefs_cities_YYYYMMDD.json
The file comes from ../../07_january_outlook/data/gefs_cities.py YYYYMMDD 35 (degrees against the 1991-2020 normal, each city corrected with its own recent error)."""
import json, sys, datetime as dt, statistics as st
B = json.load(open(sys.argv[1])); C = list(dict.fromkeys(k.split("|")[0] for k in B)); D = [dt.date(2027, 1, 1) + dt.timedelta(k) for k in range(30)]
def low(c, i, days=D):
    v = [B.get(f"{c}|{d}") for d in days]; v = [x[i] if x and len(x) == 31 else None for x in v]; return min((st.mean(v[k:k+7]), days[k]) for k in range(len(v) - 6) if None not in v[k:k+7])
R = {c: [low(c, i) for i in range(31)] for c in C}; print("January 1-30: runs of 31 with at least one week 5+ / 8+ / 10+ degrees colder than normal, and the middle start date")
for c in C: s = sorted(d for v, d in R[c] if v <= -5); print(f"{c:12} {sum(v <= -5 for v, _ in R[c]):3} {sum(v <= -8 for v, _ in R[c]):3} {sum(v <= -10 for v, _ in R[c]):3}  {s[len(s)//2].strftime('%b %d') if s else '-'}")
for n, g in (("Alberta + Saskatchewan", ("Calgary", "Edmonton", "Saskatoon", "Regina")), ("Winnipeg", ("Winnipeg",)), ("Ontario + Quebec", ("Toronto", "Ottawa", "Montreal")), ("Atlantic", ("Halifax", "St. John's")), ("Vancouver", ("Vancouver",)), ("Whitehorse, Yellowknife", ("Whitehorse", "Yellowknife"))): print(f"  {n:26} any city 5+ below: {sum(any(R[c][i][0] <= -5 for c in g) for i in range(31)):2} of 31")
E1 = [dt.date(2027, 1, 1) + dt.timedelta(k) for k in range(10)]; print("January 1-10, any city with a week 5+ below:", sum(any(low(c, i, E1)[0] <= -5 for c in C) for i in range(31)), "of 31")
