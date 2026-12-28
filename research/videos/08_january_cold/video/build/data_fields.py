"""Puts the forecast on the video's map pixels. Every array is real NOAA GEFS output (public domain), corrected with the city errors (data_anom.py).
 chance_*   share of the 31 runs with a cold week, on the 'canada' and 'south' maps
 small_*    each of the 31 runs: 7-day average against normal, day by day, for the wall of small maps
 mid        the middle run, 5-day average against normal, day by day, for the map that runs forward
 cold       one run that brings the Prairies a cold week: 5-day average against normal, day by day"""
import datetime as dt, numpy as np
from scipy.ndimage import map_coordinates, gaussian_filter
from base import *
D = dt.date; J1 = D(2027, 1, 1)
def load(r): z = np.load(f"{SP5}/grid/anom_{r}.npz"); return z["an"].astype(np.float32), z["lat"], z["lon"], D.fromisoformat(str(z["start"])), z["prob"]
def onto(F, la, lo, name, k, order=1):
    lon, lat = MP.grid(name, k); return map_coordinates(F, [(lat - la[0]) / (la[1] - la[0]), (np.mod(lon, 360) - lo[0]) / (lo[1] - lo[0])], order=order, mode="nearest").astype(np.float32)
run = lambda a, n: np.stack([a[:, k:k + n].mean(1) for k in range(a.shape[1] - n + 1)], 1)      # running n-day averages
if __name__ == "__main__":
    for r, tag in (("20261224", "first24"), ("20261226", "first26"), (RUN, "month")):
        an, la, lo, d0, p = load(r); p = gaussian_filter(p, .6)
        if tag == "month":      # nowhere may the map claim more than the nearest weather stations support (plus 2 of 31): keeps empty mountains from looking colder than any station
            O = json.load(open(f"{DATA5}/other_places_{RUN}.json")); B = json.load(open(A5 + "/charts.json"))["cold"]; S = [(*CITY[c], n / 31) for c, n in B.items()] + [(v["lat"], v["lon"], v["cold"] / 31) for v in O.values()]; LA, LO = np.meshgrid(la, lo, indexing="ij"); X = lambda a, o: np.stack([np.cos(np.radians(a)) * np.cos(np.radians(o)), np.cos(np.radians(a)) * np.sin(np.radians(o)), np.sin(np.radians(a))], -1) * 6371; G = X(LA, LO); w = np.stack([np.exp(-((G - X(a, o)) ** 2).sum(-1) / (2 * 130. ** 2)) for a, o, _ in S]) + 1e-30; cap = (w * np.array([q for *_, q in S])[:, None, None]).sum(0) / w.sum(0) + 2 / 31; print("cells held back:", int((p > cap).sum()), "of", p.size); p = gaussian_filter(np.minimum(p, cap), .5)
        for name in ("canada", "south"): np.save(f"{A5}/chance_{tag}_{name}.npy", onto(p, la, lo, name, 4 if name == "canada" else 4).astype(np.float16))
        print(tag, "largest share", round(float(p.max()), 2))
    from base import CITY
    at = lambda F, c, la, lo: map_coordinates(F, [[(CITY[c][0] - la[0]) / (la[1] - la[0])], [((CITY[c][1] % 360) - lo[0]) / (lo[1] - lo[0])]], order=1)[0]
    for r, tag in (("20261224", "small24"), ("20261226", "small26")):
        an, la, lo, d0, p = load(r); w = run(an, 7); lon, lat = MP.grid("canada", 4); lon, lat = lon[::4, ::4], lat[::4, ::4]; Y, X = (lat - la[0]) / (la[1] - la[0]), (np.mod(lon, 360) - lo[0]) / (lo[1] - lo[0])
        np.save(f"{A5}/{tag}.npy", np.stack([[map_coordinates(w[i, k], [Y, X], order=1, mode="nearest") for k in range(w.shape[1])] for i in range(31)]).astype(np.float16)); J = json.load(open(f"/tmp/claude-0/s/796822948610/scratchpad/wxnow/data/full/t2m_{r}.json" if os.path.exists(f"/tmp/claude-0/s/796822948610/scratchpad/wxnow/data/full/t2m_{r}.json") else f"/tmp/claude-0/s/796822948610/scratchpad/wxnow/data/t2m_{r}.json"))
        hit = {i: [c for c in CITY if min(np.mean([J[f"{c}|{J1 + dt.timedelta(k + j)}"][i] for j in range(7)]) for k in range(4)) <= -5] for i in range(31)}; hit = {i: v for i, v in hit.items() if v}; json.dump(hit, open(f"{A5}/{tag}.json", "w")); print(tag, len(hit), "runs with a cold week in a city:", hit)
    an, la, lo, d0, p = load(RUN); s = run(an, 5); med = np.median(s, 0); np.save(A5 + "/mid.npy", np.stack([onto(med[k], la, lo, "canada", 4) for k in range(len(med))]).astype(np.float16)); json.dump(dict(start=(d0 + dt.timedelta(2)).isoformat(), n=len(med)), open(A5 + "/mid.json", "w")); print("middle run", med.shape)
    # the run that shows "the coin lands on cold": a cold (not brutal) week in both Saskatchewan cities, as close as possible to the middle of all cold runs
    J = json.load(open(f"/tmp/claude-0/s/796822948610/scratchpad/wxnow/data/t2m_{RUN}.json")); wk = lambda c, i: min((np.mean([J[f"{c}|{J1 + dt.timedelta(k + j)}"][i] for j in range(7)]), k) for k in range(24)); T = {i: {c: wk(c, i) for c in ("Regina", "Saskatoon", "Calgary", "Edmonton")} for i in range(31)}
    good = [i for i in T if all(-10 < T[i][c][0] <= -5 for c in T[i])]; mid = float(np.median([T[i]["Regina"][1] for i in T if T[i]["Regina"][0] <= -5 or T[i]["Saskatoon"][0] <= -5])); pick = min(good, key=lambda i: (abs(T[i]["Regina"][1] - 11.5), i)); print("runs with a cold but not brutal week in all four cities:", good, "| shown:", pick, {c: (round(float(v), 1), f"from Jan {k + 1}") for c, (v, k) in T[pick].items()})
    z = np.load(f"{SP5}/grid/raw_{RUN}.npz"); off, corr = np.load(SP5 + "/grid/offset.npy"), np.load(SP5 + "/grid/corr.npy"); F = z["t"][pick].astype(np.float32) - off - corr; F = F.reshape(-1, *F.shape[2:]); s0 = dt.datetime.combine(d0, dt.time(12)); k0 = int((dt.datetime(2027, 1, 4, 12) - s0).total_seconds() // 43200); k1 = k0 + 34
    worst = [i for i in T if min(T[i][c][0] for c in T[i]) <= -10]; bad = min(worst, key=lambda i: (abs(min(T[i].values())[1] - 13), i)); print("brutal runs (Alberta, Saskatchewan):", {i: round(float(min(T[i].values())[0]), 1) for i in worst}, "| shown:", bad); Fb = z["t"][bad].astype(np.float32) - off - corr; Fb = Fb.reshape(-1, *Fb.shape[2:]); np.save(f"{ASSETS}/t2m_run5b_west.npy", np.stack([onto(Fb[k], la, lo, "west", 4) for k in range(k0, k1)]).astype(np.float16)); open(f"{ASSETS}/t2m_run5b_west.txt", "w").write(f"{(s0 + dt.timedelta(hours=12 * k0)).isoformat()} 12")
    for name in ("west", "south"): np.save(f"{ASSETS}/t2m_run5_{name}.npy", np.stack([onto(F[k], la, lo, name, 4) for k in range(k0, k1)]).astype(np.float16)); open(f"{ASSETS}/t2m_run5_{name}.txt", "w").write(f"{(s0 + dt.timedelta(hours=12 * k0)).isoformat()} 12")
    json.dump(dict(run=pick), open(A5 + "/coldrun.json", "w"))
