"""What do the forecast versions that turn cold have in common? NOAA GEFS run of 27 December 2026.
fetch HGT|PRMSL     downloads one field a day (00 UTC) for all 31 versions, days 4-35    |   test     compares the versions just before their Saskatoon cold week with all versions on the same date"""
import sys, os, json, time, urllib.request, datetime as dt, statistics as st, numpy as np
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); SP = "/tmp/claude-0/s/796822948610/scratchpad/vid5/grid"; RUN = os.environ.get("RUN", "20261227"); r0 = dt.datetime.strptime(RUN, "%Y%m%d"); OFF = (dt.datetime(2027, 1, 1) - r0).days - 4;      # OFF: where January 1 stands in the downloaded days
M = ["gec00"] + [f"gep{i:02d}" for i in range(1, 31)]; DAYS = list(range(4, 36))
LA = slice(20, 141); LO = slice(300, 641)      # 80N to 20N, 150E to 40W at half a degree
if sys.argv[1] == "fetch":
    import eccodes as ec
    key = {"HGT": ":HGT:500 mb:", "PRMSL": ":PRMSL:mean sea level:"}[sys.argv[2]]; t0 = time.time()
    def get(u, rg=None):
        for a in range(4):
            try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "DocumentaryResearch/1.0 (one-off data lookup for a documentary; polite, low volume)", **({"Range": rg} if rg else {})}), timeout=20).read()
            except Exception as e: err = e; time.sleep(.4 * (a + 1))
        raise err
    def f(q):
        m, d = q; b = f"https://noaa-gefs-pds.s3.amazonaws.com/gefs.{RUN}/00/atmos/pgrb2ap5/{m}.t00z.pgrb2a.0p50.f{d * 24:03d}"
        try:
            L = get(b + ".idx").decode().split("\n"); i = next(k for k, l in enumerate(L) if key in l); a = int(L[i].split(":")[1]); e = int(L[i + 1].split(":")[1]) - 1 if i + 1 < len(L) and L[i + 1] else ""; g = ec.codes_new_from_message(get(b, f"bytes={a}-{e}")); v = ec.codes_get_values(g).reshape(361, 720); ec.codes_release(g); v = np.concatenate([v, v], 1); return v[LA, LO].astype(np.float32)
        except Exception as x: return np.full((121, 341), np.nan, np.float32)
    J = [(m, d) for m in M for d in DAYS]
    with ThreadPoolExecutor(26) as ex: R = list(ex.map(f, J))
    A = np.stack(R).reshape(31, len(DAYS), 121, 341); np.savez_compressed(f"{SP}/{sys.argv[2]}_{RUN}.npz", a=A); print(sys.argv[2], A.shape, "missing", int(np.isnan(A[:, :, 0, 0]).sum()), round(time.time() - t0), "s")
if sys.argv[1] == "test":
    B = json.load(open(f"{H}/gefs_cities_{RUN}.json")); Z = {k: np.load(f"{SP}/{k}_{RUN}.npz")["a"] for k in ("HGT", "PRMSL")}; Z["PRMSL"] = Z["PRMSL"] / 100; lat = 80 - np.arange(121) * .5; lon = 150 + np.arange(341) * .5
    J = [dt.date(2027, 1, 1) + dt.timedelta(k) for k in range(30)]; rng = np.random.default_rng(1)
    def start(cs, i):
        w = []
        for c in cs: v = [B[f"{c}|{d}"][i] for d in J]; w += [(k, st.mean(v[k:k + 7])) for k in range(24) if st.mean(v[k:k + 7]) <= -5]
        return min(w)[0] if w else None
    box = {"Alaska + Yukon (60-70N, 165-130W)": (60, 70, 195, 230), "Gulf of Alaska (50-60N, 160-135W)": (50, 60, 200, 225), "Yukon + NWT (60-69N, 141-110W)": (60, 69, 219, 250), "Prairies (49-56N, 118-98W)": (49, 56, 242, 262), "Hudson Bay (52-62N, 95-78W)": (52, 62, 265, 282), "Great Lakes (42-50N, 92-75W)": (42, 50, 268, 285)}
    def cut(F, b): a, z, w, e = box[b]; y = (lat >= a) & (lat <= z); x = (lon >= w) & (lon <= e); W = np.cos(np.radians(lat[y]))[:, None]; return (F[..., y, :][..., x] * W).sum((-1, -2)) / (W.sum() * x.sum())
    for name, cs in (("Saskatoon", ("Saskatoon",)), ("any Alberta or Saskatchewan city", ("Calgary", "Edmonton", "Saskatoon", "Regina"))):
        S = {i: start(cs, i) for i in range(31)}; S = {i: s for i, s in S.items() if s is not None}; print(f"\n{name}: {len(S)} versions with a cold week; first days", sorted(J[s].day for s in S.values()))
        for k, u in (("HGT", "m, 500 hPa height"), ("PRMSL", "hPa, sea-level pressure")):
            print(f"  {k} ({u}) in that version, against all 31 versions on the same date; average, how many versions above, and the share of random draws that reach it")
            for b in box:
                q = cut(Z[k], b); q = q - q.mean(0); r = []      # version, day index (day 4 = 31 December)
                for lag in (-5, -3, -1, 1, 3, 5):
                    v = [q[i, s + OFF + lag] for i, s in S.items() if 0 <= s + OFF + lag < 32]; ids = [s + OFF + lag for s in S.values() if 0 <= s + OFF + lag < 32]; rnd = np.array([np.mean([q[rng.integers(31), t] for t in ids]) for _ in range(400)]); m = np.mean(v); r.append(f"{lag:+d}d {m:+6.1f} ({sum(x > 0 for x in v)}/{len(v)}, {np.mean(np.abs(rnd) >= abs(m)):.2f})")
                print(f"    {b:36}", " | ".join(r))
if sys.argv[1] == "mild":
    B = json.load(open(f"{H}/gefs_cities_{RUN}.json")); lat = 80 - np.arange(121) * .5; lon = 150 + np.arange(341) * .5; J = [dt.date(2027, 1, 1) + dt.timedelta(k) for k in range(30)]
    cold = {i for i in range(31) if any(st.mean([B[f"{c}|{d}"][i] for d in J][k:k + 7]) <= -5 for c in ("Calgary", "Edmonton", "Saskatoon", "Regina") for k in range(24))}
    for f, nm, (a, z, w, e), sc, lim in (("HGT", "500 hPa height, Alaska + Yukon", (60, 70, 195, 230), 1, (100, 150, 200)), ("PRMSL", "sea-level pressure, Yukon + NWT", (60, 69, 219, 250), 100, (8, 12, 16)), ("PRMSL", "sea-level pressure, Alaska + Yukon", (60, 70, 195, 230), 100, (8, 12, 16))):
        Z = np.load(f"{SP}/{f}_{RUN}.npz")["a"] / sc; y = (lat >= a) & (lat <= z); x = (lon >= w) & (lon <= e); W = np.cos(np.radians(lat[y]))[:, None]; q = (Z[:, :, y][:, :, :, x] * W).sum((-1, -2)) / (W.sum() * x.sum()); q = q - q.mean(0); s = q[:, OFF:OFF + 27]      # 1-27 January
        m5 = np.stack([s[:, k:k + 5].mean(1) for k in range(s.shape[1] - 4)], 1).max(1)
        print(nm, "| strongest 5 days in January, against the average of all versions on those dates: cold versions", sorted(round(float(m5[i])) for i in cold), "| mild versions", sorted(round(float(m5[i])) for i in range(31) if i not in cold))
        for l in lim: h = [i for i in range(31) if m5[i] >= l]; o = [i for i in range(31) if m5[i] < l]; print(f"    {l}+ above for 5 days: {len(h)} versions, {sum(i in cold for i in h)} of them turn cold | never: {len(o)} versions, {sum(i in cold for i in o)} turn cold")
if sys.argv[1] == "jan2024":
    import eccodes as ec
    def get(u, rg=None):
        for a in range(4):
            try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "DocumentaryResearch/1.0 (one-off data lookup for a documentary; polite, low volume)", **({"Range": rg} if rg else {})}), timeout=20).read()
            except Exception as e: err = e; time.sleep(.4 * (a + 1))
        raise err
    def f(q):
        d, key = q; b = f"https://noaa-gefs-pds.s3.amazonaws.com/gefs.{d:%Y%m%d}/00/atmos/pgrb2ap5/gec00.t00z.pgrb2a.0p50.f000"
        try: L = get(b + ".idx").decode().split("\n"); i = next(k for k, l in enumerate(L) if key in l); a = int(L[i].split(":")[1]); e = int(L[i + 1].split(":")[1]) - 1 if i + 1 < len(L) and L[i + 1] else ""; g = ec.codes_new_from_message(get(b, f"bytes={a}-{e}")); v = ec.codes_get_values(g).reshape(361, 720); ec.codes_release(g); return np.concatenate([v, v], 1)[LA, LO].astype(np.float32)
        except Exception as x: return np.full((121, 341), np.nan, np.float32)
    DD = [dt.date(y, 1, 1) + dt.timedelta(k) for y in range(2021, 2027) for k in range(31)]; t0 = time.time()
    with ThreadPoolExecutor(26) as ex: R = {k: np.stack(list(ex.map(f, [(d, key) for d in DD]))).reshape(6, 31, 121, 341) for k, key in (("HGT", ":HGT:500 mb:"), ("PRMSL", ":PRMSL:mean sea level:"))}
    np.savez_compressed(f"{SP}/jan_analyses.npz", **R); lat = 80 - np.arange(121) * .5; lon = 150 + np.arange(341) * .5; print("missing", {k: int(np.isnan(v[:, :, 0, 0]).sum()) for k, v in R.items()}, round(time.time() - t0), "s")
    for k, nm, (a, z, w, e), sc in (("HGT", "500 hPa height, Alaska + Yukon", (60, 70, 195, 230), 1), ("PRMSL", "sea-level pressure, Yukon + NWT", (60, 69, 219, 250), 100), ("PRMSL", "sea-level pressure, Alaska + Yukon", (60, 70, 195, 230), 100)):
        y = (lat >= a) & (lat <= z); x = (lon >= w) & (lon <= e); W = np.cos(np.radians(lat[y]))[:, None]; q = (R[k][:, :, y][:, :, :, x] / sc * W).sum((-1, -2)) / (W.sum() * x.sum()); q = q - np.nanmean(q); m = np.stack([q[:, i:i + 5].mean(1) for i in range(27)], 1)
        print(nm, "| January 2024, day by day against the average January day of 2021-2026:", [f"{i + 1}: {v:+.0f}" for i, v in enumerate(q[3])][4:22], "| strongest 5 days in each January 2021-2026:", {2021 + i: (int(np.nanargmax(m[i])) + 1, round(float(np.nanmax(m[i])))) for i in range(6)}, "| rank of 10-14 January 2024 among all 5-day spells:", int((m >= m[3, 9]).sum()), "of", int((~np.isnan(m)).sum()))
