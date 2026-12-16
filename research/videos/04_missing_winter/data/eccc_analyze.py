"""Rank autumn 2026 against each town's spliced daily record.
Metrics per season (year Y): mean of daily mean temperature 1 Nov - 30 Nov, and 1 Oct - 15 Dec;
snow on the ground on 15 Dec. A season counts only if >= 90% of its days have a mean temperature."""
import csv, glob, os, json, statistics as st, collections
D = os.path.join(os.path.dirname(__file__), "eccc_daily")  # run: tar -xJf eccc_daily.tar.xz (or eccc_fetch.py) first
rows = collections.defaultdict(dict)  # town -> date -> (mean, snow_on_ground, station)
PRIMARY_FIRST = True
MAIN = {"2204100","2204101","2202100","2202101","2202103","2100400","2100402"}
files = sorted(glob.glob(os.path.join(D, "*.csv")), key=lambda f: (0 if f.split("_")[-2] in MAIN else 1, f))  # main stations first, fills after
for fn in files:
    town = os.path.basename(fn).split("_")[0] if not os.path.basename(fn).startswith("fort_simpson") else "fort_simpson"
    for r in csv.DictReader(open(fn, encoding="utf-8-sig")):
        t = r.get("Mean Temp (°C)", ""); s = r.get("Snow on Grnd (cm)", "")
        if t == "" and s == "": continue
        old = rows[town].get(r["Date/Time"])
        new = (float(t) if t else None, float(s) if s else None, r["Climate ID"])
        if old is None or (old[0] is None and new[0] is not None and PRIMARY_FIRST): rows[town][r["Date/Time"]] = new
def window(town, y, a, b):
    import datetime
    d0 = datetime.date(y, *a); d1 = datetime.date(y, *b); n = (d1 - d0).days + 1
    v = [rows[town].get(str(d0 + datetime.timedelta(i)), (None,))[0] for i in range(n)]
    v = [x for x in v if x is not None]
    return (st.mean(v), len(v), n) if len(v) >= 0.9 * n else None
out = {}
for town in rows:
    years = sorted({int(k[:4]) for k in rows[town]})
    res = []
    for y in years:
        nov = window(town, y, (11, 1), (11, 30)); aut = window(town, y, (10, 1), (12, 15))
        sog = rows[town].get(f"{y}-12-15", (None, None))[1]
        res.append({"year": y, "nov_mean": round(nov[0], 2) if nov else None, "oct1_dec15_mean": round(aut[0], 2) if aut else None, "snow_on_ground_dec15_cm": sog})
    out[town] = res
    for key in ["nov_mean", "oct1_dec15_mean"]:
        valid = [r for r in res if r[key] is not None]
        ranked = sorted(valid, key=lambda r: -r[key])
        y26 = next((r for r in valid if r["year"] == 2026), None)
        norm = [r[key] for r in valid if 1991 <= r["year"] <= 2020]
        if y26:
            rank = ranked.index(y26) + 1
            print(f"{town:13} {key:16} 2026={y26[key]:6.1f}  1991-2020 avg={st.mean(norm):6.1f} (n={len(norm)})  rank {rank} warmest of {len(valid)} seasons ({valid[0]['year']}-{valid[-1]['year']})  top5: " +
                  ", ".join(f"{r['year']}:{r[key]:.1f}" for r in ranked[:5]))
    sg = [(r["year"], r["snow_on_ground_dec15_cm"]) for r in res if r["snow_on_ground_dec15_cm"] is not None]
    if sg: print(f"{town:13} snow on ground 15 Dec, last 12 yrs: {sg[-12:]}")
json.dump(out, open(os.path.join(os.path.dirname(__file__), "eccc_seasons.json"), "w"), indent=0)
