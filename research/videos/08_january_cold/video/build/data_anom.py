"""Turns the raw forecast grids into difference from normal, tied to the city numbers. data_anom.py RUNDATE
Normal on the grid: ERA5 1990-2019 (WeatherBench 2 climatology, same hours). Each city keeps its own corrected value from data/gefs_cities_*.json;
the difference between grid and station (13 cities and about 80 more, data/other_places.py) is spread smoothly over the map, so map and spoken odds agree. Run the newest forecast first."""
import sys, json, glob, datetime as dt, numpy as np
from scipy.ndimage import map_coordinates
SP = "/tmp/claude-0/s/796822948610/scratchpad/vid5"; H = "/home/user/Youtube-Channel-3/research/videos/08_january_cold/data"; WX = "/tmp/claude-0/s/796822948610/scratchpad/wxnow/data"
P = {"Vancouver": (49.19, -123.18), "Whitehorse": (60.71, -135.07), "Yellowknife": (62.46, -114.44), "Calgary": (51.11, -114.02), "Edmonton": (53.31, -113.58), "Saskatoon": (52.17, -106.70), "Regina": (50.43, -104.67), "Winnipeg": (49.92, -97.23), "Toronto": (43.68, -79.63), "Ottawa": (45.32, -75.67), "Montreal": (45.47, -73.74), "Halifax": (44.88, -63.51), "St. John's": (47.62, -52.74)}
RUN = sys.argv[1]; z = np.load(f"{SP}/grid/raw_{RUN}.npz"); T = z["t"].astype(np.float32); la, lo = z["lat"], z["lon"]; d0 = dt.date.fromisoformat(str(z["start"])); days = [d0 + dt.timedelta(k) for k in range(T.shape[1])]
C = np.load(SP + "/clim/clim_t2m.npz"); cla, clo = C["lat"], C["lon"]; LA, LO = np.meshgrid(la, lo, indexing="ij"); ri, rj = (LA - cla[0]) / (cla[1] - cla[0]), (LO - clo[0]) / (clo[1] - clo[0])
def clim(d, h):
    k = min(d.timetuple().tm_yday, 365) - 1; a, b = ("d360", k - 360) if k >= 360 else ("d30", k - 30) if k >= 30 else ("d0", k); return map_coordinates(C[a][b, h // 6], [ri, rj], order=1) - 273.15
N = np.stack([(clim(d, 12) + clim(d + dt.timedelta(1), 0)) / 2 for d in days]); an = T.mean(2) - N[None]
# coast and mountains: the forecast grid and the normal see them at different heights. That offset is small in size (under about 400 km) and the same in every run,
# so it is measured in the average of the whole newest forecast and taken out. Large-scale warmth and cold are left alone.
from scipy.ndimage import gaussian_filter
if len(days) > 30: m0 = an.mean((0, 1)); np.save(f"{SP}/grid/offset.npy", m0 - gaussian_filter(m0, (6, 10), mode="nearest"))
off = np.load(f"{SP}/grid/offset.npy"); an = an - off[None, None]; print("terrain and coast offset: from", round(float(off.min()), 1), "to", round(float(off.max()), 1))
f = f"{WX}/full/t2m_{RUN}.json"; import os
J = json.load(open(f if os.path.exists(f) else f"{WX}/t2m_{RUN}.json")); at = lambda F, c: map_coordinates(F, [[(P[c][0] - la[0]) / (la[1] - la[0])], [((P[c][1] % 360) - lo[0]) / (lo[1] - lo[0])]], order=1)[0]
R = 6371.; X = lambda p, q: np.stack([R * np.cos(np.radians(p)) * np.cos(np.radians(q)), R * np.cos(np.radians(p)) * np.sin(np.radians(q)), R * np.sin(np.radians(p))], -1)
if len(days) > 30:      # newest forecast: measure the correction at 13 cities and about 80 other weather stations, and spread it smoothly between them (300 km)
    jd = [k for k, d in enumerate(days) if dt.date(2027, 1, 1) <= d <= dt.date(2027, 1, 30)]; mg = an[:, jd].mean((0, 1)); S = {c: (*P[c], float(np.mean([np.mean(J[f"{c}|{days[k]}"]) for k in jd]))) for c in P}
    S.update({n: (v["lat"], v["lon"], v["mean"]) for n, v in json.load(open(f"{H}/other_places_{RUN}.json")).items()}); q = lambda la0, lo0: map_coordinates(mg, [[(la0 - la[0]) / (la[1] - la[0])], [((lo0 % 360) - lo[0]) / (lo[1] - lo[0])]], order=1)[0]
    v = np.array([q(a, o) - m for a, o, m in S.values()]); pc = np.array([X(a, o) for a, o, m in S.values()]); print(len(S), "stations; grid minus station, deg C:", {n: round(float(x), 1) for n, x in zip(S, v) if abs(x) > 2.5})
    m = v.mean(); L = 300.; K = 6. * np.exp(-((pc[:, None] - pc[None]) ** 2).sum(-1) / (2 * L * L)); w = np.linalg.solve(K + .06 * np.eye(len(v)), v - m); G = X(LA, LO); B = m + sum(w[i] * 6. * np.exp(-((G - pc[i]) ** 2).sum(-1) / (2 * L * L)) for i in range(len(v))); np.save(f"{SP}/grid/corr.npy", B.astype(np.float32))
B = np.load(f"{SP}/grid/corr.npy"); print("correction on the map from", round(float(B.min()), 1), "to", round(float(B.max()), 1))
an = an - B[None, None]
wk = lambda a: np.stack([a[:, k:k + 7].mean(1) for k in range(a.shape[1] - 6)], 1)
jan = [k for k, d in enumerate(days) if dt.date(2027, 1, 1) <= d <= dt.date(2027, 1, 30)]; W = wk(an[:, jan]); cold = (W.min(1) <= -5)          # any week in the January days of this file
print("share of runs with a cold week, map at the city / city file:", {c: (round(float(at(cold.mean(0), c)) * 31, 1), sum(min(np.mean([J[f"{c}|{days[j]}"][i] for j in jan[k:k + 7]]) for k in range(len(jan) - 6)) <= -5 for i in range(31))) for c in P})
if len(days) > 30:
    O = json.load(open(f"{H}/other_places_{RUN}.json")); e = [(float(map_coordinates(cold.mean(0), [[(v["lat"] - la[0]) / (la[1] - la[0])], [((v["lon"] % 360) - lo[0]) / (lo[1] - lo[0])]], order=1)[0]) * 31 - v["cold"], n) for n, v in O.items()]; print("other stations, map minus station (of 31): average miss", round(float(np.mean([abs(x) for x, _ in e])), 1), "worst", [(n, round(x, 1)) for x, n in sorted(e, key=lambda t: -abs(t[0]))[:6]])
np.savez(f"{SP}/grid/anom_{RUN}.npz", an=an.astype(np.float16), prob=cold.mean(0).astype(np.float32), lat=la, lon=lo, start=d0.isoformat(), normal=(N + 0).astype(np.float32), corr=B.astype(np.float32)); print("saved", an.shape)
