"""Collects every number the video's charts draw into chart_data.json, straight from the research data. Stops if a number differs from the narration."""
import sys, os, json, csv, datetime as dt, statistics as st
R = "/home/user/Youtube-Channel-3/research/videos/07_january_outlook/data"; sys.path.insert(0, R); HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(R)
from past_winters import DATA, anom, coldest_week
from strong_el_ninos import EL, PEAK
from ssw_table import MID, EV
D = dt.date; P4 = ["Calgary", "Edmonton", "Saskatoon", "Regina"]; out = {}
# 1. the four strong El Nino winters that started 3+ degrees warm: Prairie average, running 7 days
F = {}
for w in (1958, 1998, 2016, 2024):
    A = {n: {x[0]: x[1] for x in anom(n, D(w-1, 12, 1), D(w, 2, 28))} for n in P4}; v = []
    for k in range(84):
        d = [D(w-1, 12, 1) + dt.timedelta(k+j) for j in range(7)]; z = [st.mean(A[n][q] for q in d) for n in P4 if all(q in A[n] for q in d)]
        v.append(round(st.mean(z), 2) if len(z) >= 3 else None)
    F[w] = v
assert min(F[2016][31:]) > -5 and max(min(F[w][31:]) for w in (1958, 1998, 2024)) < -9; out["four"] = F
# 2. Edmonton day by day
def daily(n, a, b):
    T, N = DATA[n]; r = []; d = a
    while d <= b:
        if d in T: r.append([d.isoformat(), round(sum(T[d])/2, 2), round(N[min(d.timetuple().tm_yday, 365)], 2), T[d][1]])
        d += dt.timedelta(1)
    return r
out["edm98"] = daily("Edmonton", D(1997, 12, 1), D(1998, 2, 28)); out["edm24"] = daily("Edmonton", D(2023, 12, 1), D(2024, 2, 29))
m = lambda k, mo: st.mean(x[1]-x[2] for x in out[k] if int(x[0][5:7]) == mo); assert round(m("edm98", 12)) == 7 and round(m("edm98", 2)) == 4, (m("edm98", 12), m("edm98", 2)); out["edm_month"] = {k: {mo: round(m(k, mo), 1) for mo in (12, 1, 2)} for k in ("edm98", "edm24")}
assert min(x[3] for x in out["edm24"]) == -45.9 and min(x[3] for x in out["edm98"]) == -37.9
# 3. El Nino strength
out["oni"] = {w: PEAK[w] for w in EL + [2027]}; assert PEAK[2027] > max(PEAK[w] for w in EL)
# 4. December so far, and November
c = {r["city"]: r for r in csv.DictReader(open("december_2026.csv"))}; out["dec_cols"] = list(next(iter(c.values()))); out["dec"] = c
# 5. brutal weeks: winters and dates
JF = lambda n, w: coldest_week(n, D(w, 1, 1), D(w, 2, 28)); B = {}
for w in range(1951, 2027):
    z = [(JF(n, w)[0], n, JF(n, w)[1]) for n in P4 if JF(n, w)]
    if len(z) >= 3: B[w] = min(z)
o = [w for w in B if w not in EL]; out["ordinary"] = [sum(B[w][0] <= -10 for w in o), len(o)]; out["weeks"] = {w: [round(B[w][0], 1), B[w][1], B[w][2].isoformat(), B[w][0] <= -10] for w in EL}; assert out["ordinary"] == [59, 67] and sum(v[3] for v in out["weeks"].values()) == 5
b = {}
for n in ("Whitehorse", "Calgary", "Edmonton", "Saskatoon", "Regina", "Winnipeg", "Toronto", "Ottawa", "Montreal", "Vancouver", "Halifax"): z = [(w, JF(n, w)) for w in EL]; b[n] = [None if x is None else bool(x[0] <= -10) for w, x in z]
out["board"] = b; assert {n: (sum(x is True for x in v), sum(x is not None for x in v)) for n, v in b.items()} == {"Whitehorse": (5, 9), "Calgary": (5, 9), "Edmonton": (4, 8), "Saskatoon": (4, 9), "Regina": (3, 9), "Winnipeg": (2, 9), "Toronto": (1, 9), "Ottawa": (1, 9), "Montreal": (0, 9), "Vancouver": (0, 9), "Halifax": (0, 8)}
# 6. model runs
for k, f, n in (("run26", "members_20261223.json", 1), ("run23", "members_20231223.json", 3)):
    M = json.load(open(f)); assert len(M) == 31 and sum(min(v.values()) <= -10 for v in M.values()) == n; out[k] = {"start": list(M["gec00"])[0], "lines": [list(v.values()) for v in M.values()]}
k = {r["model_run"]: int(r["runs_with_prairie_week_10C_below_normal"]) for r in csv.DictReader(open("gefs_backtest_results.csv"))}; out["bt"] = [[d, k[d]] for d in ("2023-12-23", "2023-12-28", "2023-12-31", "2024-01-02", "2024-01-04")]; assert [x[1] for x in out["bt"]] == [3, 8, 15, 11, 25]
# 7. polar vortex
U = json.load(open("gefs_vortex_20261223.json")); out["vortex"] = {"start": "2026-12-23", "step": sorted(int(h) for h in U["gec00"]), "lines": [[round(v[str(h)]*3.6, 1) if str(h) in v else None for h in sorted(int(h) for h in U["gec00"])] for v in U.values()]}
assert sum(min(x for x in l if x is not None) < 0 for l in out["vortex"]["lines"]) == 15; out["breaks"] = [d.isoformat() for d, e in MID]; assert len(MID) == 36
# 8. the split week and the same dates in three Decembers
out["split"] = {n: round(st.mean(v[1] for v in anom(n, D(1998, 1, 5), D(1998, 1, 11))), 1) for n in ("Calgary", "Edmonton", "Saskatoon", "Regina", "Winnipeg", "Toronto", "Ottawa", "Montreal", "Whitehorse", "Vancouver", "Halifax") if len(anom(n, D(1998, 1, 5), D(1998, 1, 11))) >= 6}
out["prdec"] = {y: round(st.mean(z), 1) for y in range(1949, 2026) for z in [[st.mean(v[1] for v in x) for n in P4 for x in [anom(n, D(y, 12, 1), D(y, 12, 31))] if len(x) >= 24]] if len(z) >= 3}; assert max(out["prdec"], key=out["prdec"].get) == 2023 and round(out["prdec"][2023]) == 7
# 9. every day of December 1-22, 2026, city by city, against normal (Environment Canada daily files)
import io
from december_now import S as ECID
g = {}
for n in ("Whitehorse", "Yellowknife", "Vancouver", "Calgary", "Edmonton", "Saskatoon", "Regina", "Winnipeg", "Toronto", "Ottawa", "Montreal", "Halifax"):
    r = {q["Date/Time"]: q for q in csv.DictReader(io.StringIO(open(f"eccc_2026/{ECID[n]}_2026.csv", encoding="utf-8-sig").read()))}; row = []
    for k in range(1, 23):
        q = r.get(f"2026-12-{k:02d}", {}); a, b = q.get("Max Temp (°C)"), q.get("Min Temp (°C)"); row.append(round((float(a)+float(b))/2 - DATA[n][1][D(2026, 12, k).timetuple().tm_yday], 1) if a and b else None)
    g[n] = row; z = [x for x in row if x is not None]; assert abs(st.mean(z) - float(c[n]["dec1_22_2026_anom"])) < 0.06, (n, st.mean(z), c[n])
out["grid"] = g; print("grid", {n: (sum(x > 0 for x in v if x is not None), sum(x is not None for x in v)) for n, v in g.items()})
json.dump(out, open(HERE + "/chart_data.json", "w"), indent=0); print({k: (len(v) if hasattr(v, "__len__") else v) for k, v in out.items()}); print(out["dec_cols"]); print("split", out["split"]); print("month", out["edm_month"]); print("weeks", out["weeks"]); print("oni", out["oni"])
