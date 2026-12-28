"""How often was this forecast right? The same NOAA GEFS forecast on 27 December of past winters: odds of a cold week (7 days, 5+ below normal) in January 1-30 for 13 cities, against what the thermometers then measured.
track_record.py YEAR      writes track_YEAR.json     |  track_record.py table
Each city is corrected with its own recent error (model start value against the station, 13 days before the run), as in this year's forecast."""
import sys, os, json, time, urllib.request, datetime as dt, statistics as st
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, "/home/user/Youtube-Channel-3/research/videos/07_january_outlook/data")
from past_winters import DATA
P = {"Vancouver": (49.19, -123.18), "Whitehorse": (60.71, -135.07), "Yellowknife": (62.46, -114.44), "Calgary": (51.11, -114.02), "Edmonton": (53.31, -113.58), "Saskatoon": (52.17, -106.70), "Regina": (50.43, -104.67), "Winnipeg": (49.92, -97.23), "Toronto": (43.68, -79.63), "Ottawa": (45.32, -75.67), "Montreal": (45.47, -73.74), "Halifax": (44.88, -63.51), "St. John's": (47.62, -52.74)}
D = dt.date; nor = lambda c, d: DATA[c][1][min(d.timetuple().tm_yday, 365)]
import csv, collections
EC = collections.defaultdict(dict)
for q in csv.DictReader(open(H + "/eccc_januaries.csv", encoding="utf8")): EC[q["city"]][D.fromisoformat(q["date"])] = (float(q["high_c"]) + float(q["low_c"])) / 2      # Environment Canada's own daily files
def actual(c, y):
    J = [D(y, 1, 1) + dt.timedelta(k) for k in range(30)]; v = []
    for d in J: t = EC[c].get(d); t = t if t is not None else (sum(DATA[c][0][d]) / 2 if d in DATA[c][0] else None); v.append(None if t is None else t - nor(c, d))
    w = [(st.mean(v[k:k + 7]), J[k].day) for k in range(24) if None not in v[k:k + 7]]; return (round(min(w)[0], 1), min(w)[1], len(w), sum(x is not None for x in v)) if w else None
if sys.argv[1] != "table":
    import eccodes as ec
    Y = int(sys.argv[1]); r0 = dt.datetime(Y - 1, 12, 27); t0 = time.time()
    def get(u, rg=None):
        for a in range(4):
            try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "DocumentaryResearch/1.0 (one-off data lookup for a documentary; polite, low volume)", **({"Range": rg} if rg else {})}), timeout=20).read()
            except Exception as e: err = e; time.sleep(.4 * (a + 1))
        raise err
    def fld(day, run, m, h):
        b = f"https://noaa-gefs-pds.s3.amazonaws.com/gefs.{day}/{run}/atmos/pgrb2ap5/{m}.t{run}z.pgrb2a.0p50.f{h:03d}"
        try:
            L = get(b + ".idx").decode().split("\n"); i = next(k for k, l in enumerate(L) if ":TMP:2 m above ground:" in l); a = int(L[i].split(":")[1]); e = int(L[i + 1].split(":")[1]) - 1; g = ec.codes_new_from_message(get(b, f"bytes={a}-{e}")); v = ec.codes_get_values(g); ec.codes_release(g); o = {}
            for c, (la, lo) in P.items(): y = (90 - la) / .5; x = (lo % 360) / .5; y0, x0 = int(y), int(x); fy, fx = y - y0, x - x0; q = lambda r, s: float(v[r * 720 + (s % 720)]); o[c] = (q(y0, x0) * (1 - fy) * (1 - fx) + q(y0, x0 + 1) * (1 - fy) * fx + q(y0 + 1, x0) * fy * (1 - fx) + q(y0 + 1, x0 + 1) * fy * fx) - 273.15
            return o
        except Exception: return None
    days = [r0.date() - dt.timedelta(k) for k in range(13, 0, -1)]
    with ThreadPoolExecutor(26) as ex: cal = list(ex.map(lambda x: (x[0], fld(*x[1])), [(d, ((d if r == "12" else d + dt.timedelta(1)).strftime("%Y%m%d"), r, "gec00", 0)) for d in days for r in ("12", "00")]))
    bias = {}
    for c in P: e = [st.mean(v) - sum(DATA[c][0][d]) / 2 for d in days for v in [[o[c] for dd, o in cal if dd == d and o]] if len(v) == 2 and d in DATA[c][0]]; bias[c] = (st.mean(e), len(e)) if len(e) >= 5 else (0, len(e))
    M = ["gec00"] + [f"gep{i:02d}" for i in range(1, 31)]; hrs = [h for h in range(12, 35 * 24 + 1, 12) if D(Y, 1, 1) <= (r0 + dt.timedelta(hours=h - 12)).date() <= D(Y, 1, 30)]
    with ThreadPoolExecutor(26) as ex: R = list(ex.map(lambda x: (x, fld(f"{r0:%Y%m%d}", "00", *x)), [(m, h) for m in M for h in hrs]))
    V = {}
    for (m, h), o in R:
        if o: vt = r0 + dt.timedelta(hours=h); d = (vt if vt.hour == 12 else vt - dt.timedelta(hours=12)).date(); [V.setdefault((c, m, d), []).append(o[c] - bias[c][0]) for c in P]
    J = [D(Y, 1, 1) + dt.timedelta(k) for k in range(30)]; out = {}; LOW = {}
    for c in P:
        n = k5 = 0
        for m in M:
            v = [st.mean(V[c, m, d]) - nor(c, d) if len(V.get((c, m, d), [])) == 2 else None for d in J]; w = [st.mean(v[k:k + 7]) for k in range(24) if None not in v[k:k + 7]]
            if len(w) >= 20: n += 1; k5 += min(w) <= -5; LOW.setdefault(m, {})[c] = round(min(w), 2)
        out[c] = dict(odds=k5, runs=n, actual=actual(c, Y), bias=round(bias[c][0], 1), bias_days=bias[c][1])
    json.dump(LOW, open(f"{H}/track_versions_{Y}.json", "w"), indent=0, ensure_ascii=False); print(Y, "versions without a cold week in any of the 13 cities:", sum(min(v.values()) > -5 for v in LOW.values()), "of", len(LOW), "| versions with a Prairie week 10+ below:", sum(min(v.get(c, 9) for c in ("Calgary", "Edmonton", "Saskatoon", "Regina")) <= -10 for v in LOW.values()))
    json.dump(out, open(f"{H}/track_{Y}.json", "w"), indent=0, ensure_ascii=False); print(Y, sum(o is not None for _, o in R), "of", len(R), "fields", round(time.time() - t0), "s", {c: (q["odds"], q["actual"][0] if q["actual"] else None) for c, q in out.items()})

else:
    C = ["Halifax", "St. John's", "Vancouver", "Toronto", "Yellowknife", "Montreal", "Ottawa", "Winnipeg", "Whitehorse", "Edmonton", "Calgary", "Regina", "Saskatoon"]; Y = (2021, 2022, 2023, 2024, 2025, 2026); T = {y: json.load(open(f"{H}/track_{y}.json")) for y in Y}; P = []
    print("forecast of 27 December (versions of 31 with a cold week in January 1-30) -> coldest 7 days measured, against normal")
    for c in C:
        r = []
        for y in Y: q = T[y][c]; a = actual(c, y); P.append((q["odds"] / q["runs"], a[0] <= -5, y, c, a[0], a[3], q["odds"])); r.append(f"{y}: {q['odds']:2} -> {a[0]:+5.1f}{'*' if a[0] <= -5 else ' '}({a[3]}d)")
        print(f"{c:12}", " | ".join(r))
    print(len(P), "city-Januarys, shortest record", min(p[5] for p in P), "of 30 days")
    for n, a, b in (("under 1 in 10", 0, .1), ("1 in 10 to 1 in 4", .1, .25), ("under 1 in 4 (0-7 of 31)", 0, .25), ("1 in 4 to under 45% (8-13)", .25, .45), ("about a coin flip, 45-55% (14-17)", .45, .56), ("13-18 of 31", .41, .59), ("under half (0-15)", 0, .5), ("18-24 of 31", .57, .79), ("25-31 of 31", .8, 1.01), ("half or more (16-31)", .5, 1.01)):
        q = [p for p in P if a <= p[0] < b]; print(f"{n:36} {len(q):3} times, average forecast {st.mean(p[0] for p in q):.0%}, the cold week came {sum(p[1] for p in q):2} times = {sum(p[1] for p in q) / len(q):.0%}")
    print("cold weeks that came although fewer than half the versions had one:", [(p[2], p[3], p[6], p[4]) for p in P if p[1] and p[0] < .5]); print("no cold week although 25 or more had one:", [(p[2], p[3], p[6], p[4]) for p in P if not p[1] and p[6] >= 25]); print("score (0 is perfect, always saying the average is %.3f): %.3f" % (st.pvariance([p[1] for p in P]), st.mean((p[0] - p[1]) ** 2 for p in P)))
    json.dump([dict(year=p[2], city=p[3], odds=p[6], coldest=p[4], came=p[1]) for p in P], open(H + "/track_table.json", "w"), indent=0)
