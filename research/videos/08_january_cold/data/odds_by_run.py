"""How the odds moved from one day's forecast to the next, with the same dates in every run: a cold week (7 days, 5+ below normal) inside January 1-26 (the last full day the 22 December run reaches) and inside January 1-10."""
import json, os, datetime as dt, statistics as st
H = os.path.dirname(os.path.abspath(__file__)); D = dt.date; out = {}
F = {d: next((f for f in (f"{H}/full_month/gefs_cities_{d}.json", f"{H}/gefs_cities_{d}.json") if os.path.exists(f)), None) for d in ("20261222", "20261223", "20261224", "20261225", "20261226", "20261227", "20261228", "20261229")}; RUNS = [d for d in F if F[d]]      # the 22-24 December files that reach the end of January are in full_month/
def low(B, c, i, days):
    v = [B.get(f"{c}|{d}") for d in days]; v = [x[i] if x and len(x) == 31 else None for x in v]; w = [st.mean(v[k:k + 7]) for k in range(len(v) - 6) if None not in v[k:k + 7]]; return (min(w), len(w)) if w else (99, 0)
C = ("Halifax", "St. John's", "Vancouver", "Toronto", "Yellowknife", "Montreal", "Ottawa", "Winnipeg", "Whitehorse", "Edmonton", "Calgary", "Regina", "Saskatoon"); PR = ("Calgary", "Edmonton", "Saskatoon", "Regina")
for r in RUNS:
    B = json.load(open(F[r])); last = max(k.split("|")[1] for k, v in B.items() if len(v) == 31)
    A = [D(2027, 1, 1) + dt.timedelta(k) for k in range(26)]; E = A[:10]; o = {c: sum(low(B, c, i, A)[0] <= -5 for i in range(31)) for c in C}
    o["windows"] = low(B, "Saskatoon", 0, A)[1]; o["any of 13, Jan 1-10"] = sum(any(low(B, c, i, E)[0] <= -5 for c in C) for i in range(31)); o["any Alta/Sask city"] = sum(any(low(B, c, i, A)[0] <= -5 for c in PR) for i in range(31)); o["brutal Alta/Sask"] = sum(any(low(B, c, i, A)[0] <= -10 for c in PR) for i in range(31)); out[r] = o; print(r, "last full day", last, o)
json.dump(out, open(H + "/odds_by_run.json", "w"), indent=0)
