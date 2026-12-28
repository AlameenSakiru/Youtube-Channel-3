"""Data for the scenes of the longer version. Writes assets/long.json, assets/month_min.npy (each version's coldest 7-day average) and assets/flip_*.npy (the cold versions lined up on the day their cold arrives, averaged). Run after data_anom.py and data_charts.py."""
import csv, io, datetime as dt, statistics as st, numpy as np
from scipy.ndimage import map_coordinates, gaussian_filter
from base import *
import data_fields as F5
D = dt.date; sys.path.insert(0, "/home/user/Youtube-Channel-3/research/videos/07_january_outlook/data")
from past_winters import DATA
B = json.load(open(f"{DATA5}/gefs_cities_{RUN}.json")); J = [D(2027, 1, 1) + dt.timedelta(k) for k in range(30)]; an = lambda c, i, d: B[f"{c}|{d}"][i]; nor = lambda c, d: DATA[c][1][min(d.timetuple().tm_yday, 365)]; low = lambda c, i: min((st.mean(an(c, i, d) for d in J[k:k + 7]), k) for k in range(24)); PR = ("Calgary", "Edmonton", "Saskatoon", "Regina")
out = {}; NONE = json.load(open(DATA5 + "/no_cold_at_all.json")); out["years"] = {y: len(h) for y, (h, s) in NONE.items()}
out["none_versions"] = [i for i in range(31) if all(low(c, i)[0] > -5 for c in CITY)]; U = json.load(open(DATA5 + "/usual_odds.json")); out["usual"] = {c: U[c]["all"][0] / U[c]["all"][1] for c in CITY}
R = {q["Date/Time"]: q for q in csv.DictReader(io.StringIO(open(DATA5 + "/eccc_2026/6158731_2026.csv", encoding="utf-8-sig").read()))}; out["tor_highs"] = [float(R[f"2026-12-{k:02d}"]["Max Temp (°C)"]) for k in range(1, 28)]
out["month_mean"] = {c: sorted(round(st.mean(an(c, i, d) for d in J), 2) for i in range(31)) for c in ("Winnipeg", "Saskatoon")}
wm = lambda c, i: max(st.mean(an(c, i, d) + nor(c, d) for d in J[k:k + 7]) for k in range(24)); out["above0"] = {c: [i for i in range(31) if wm(c, i) > 0] for c in ("Toronto", "Calgary")}; out["coldv"] = {c: [i for i in range(31) if low(c, i)[0] <= -5] for c in ("Toronto", "Calgary")}
Q = json.load(open(DATA5 + "/odds_by_run.json")); out["six"] = {k: [Q[d][k] for d in sorted(Q)] for k in ("any of 13, Jan 1-10", "any Alta/Sask city", "brutal Alta/Sask")}; out["six_runs"] = sorted(Q)
E = {q["date"]: (float(q["high_c"]), float(q["low_c"])) for q in csv.DictReader(open(DATA5 + "/eccc_januaries.csv", encoding="utf8")) if q["city"] == "Edmonton" and "2023-12-20" <= q["date"] <= "2024-02-03"}; out["edm"] = [[d, *E[d]] for d in sorted(E)]
O = json.load(open(f"{DATA5}/other_places_{RUN}.json")); out["towns"] = {k: [v["lat"], v["lon"], v["cold"]] for k, v in O.items()}
out["track"] = json.load(open(DATA5 + "/track_table.json")); out["none_past"] = {str(y): sum(min(q.values()) > -5 for q in json.load(open(f"{DATA5}/track_versions_{y}.json")).values()) for y in range(2021, 2027)}
ny = [D(2026, 12, 28) + dt.timedelta(k) for k in range(7)]; out["heat"] = [sum(18 - nor("Winnipeg", d) for d in ny), st.median(sum(18 - nor("Winnipeg", d) - an("Winnipeg", i, d) for d in ny) for i in range(31))]
json.dump(out, open(A5 + "/long.json", "w"), ensure_ascii=False); print({k: v for k, v in out.items() if k not in ("towns", "track", "edm", "years", "month_mean")})
# each version's coldest week, for the wall of 31 small maps
a, la, lo, d0, p = F5.load(RUN); k0 = (J[0] - d0).days; w = F5.run(a[:, k0:k0 + 30], 7).min(1); lon, lat = MP.grid("canada", 4); lon, lat = lon[::4, ::4], lat[::4, ::4]; Y, X = (lat - la[0]) / (la[1] - la[0]), (np.mod(lon, 360) - lo[0]) / (lo[1] - lo[0]); np.save(A5 + "/month_min.npy", np.stack([map_coordinates(w[i], [Y, X], order=1, mode="nearest") for i in range(31)]).astype(np.float16)); print("month_min", w.shape)
# the cold versions lined up on the first day of their cold week: temperature against normal, and pressure against the average of all versions on the same date
S = {i: min(k for c in PR for k in range(24) if st.mean(an(c, i, d) for d in J[k:k + 7]) <= -5) for i in range(31) if any(low(c, i)[0] <= -5 for c in PR)}; Z = np.load(f"{SP5}/grid/PRMSL_{RUN}.npz")["a"] / 100; Z = Z - Z.mean(0); OFF = (J[0] - dt.date.fromisoformat(f"{RUN[:4]}-{RUN[4:6]}-{RUN[6:]}")).days - 4; plat, plon = 80 - np.arange(121) * .5, 150 + np.arange(341) * .5      # day index of Z: 0 = 31 December (day 4 of the run)
L = range(-3, 7); TT, PP = [], []
for g in L:
    TT.append(np.mean([a[i, k0 + s + g] for i, s in S.items() if 0 <= k0 + s + g < a.shape[1]], 0)); PP.append(np.mean([Z[i, s + OFF + g] for i, s in S.items() if 0 <= s + OFF + g < 32], 0))
TT, PP = np.stack(TT), np.stack([gaussian_filter(q, 2.0) for q in PP]); print("cold versions", len(S), "lined up; pressure at its highest", [(g, round(float(q.max()), 1), (float(plat[np.unravel_index(q.argmax(), q.shape)[0]]), float(plon[np.unravel_index(q.argmax(), q.shape)[1]]))) for g, q in zip(L, PP)])
TT = np.stack([gaussian_filter(q, .7) for q in TT]); np.save(A5 + "/flip_t.npy", np.stack([F5.onto(q, la, lo, "canada", 4) for q in TT]).astype(np.float16)); glon, glat = MP.grid("canada", 4); np.save(A5 + "/flip_p.npy", np.stack([map_coordinates(q, [(80 - glat) / .5, (np.mod(glon, 360) - 150) / .5], order=1, mode="nearest") for q in PP]).astype(np.float16)); json.dump(dict(lags=list(L), n=len(S)), open(A5 + "/flip.json", "w"))
