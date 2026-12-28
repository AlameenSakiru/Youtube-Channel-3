"""Is the "one place" really only Alberta and Saskatchewan? The same cold-week odds for 80 more towns, each with its own normal (GHCN-Daily, 1991-2020) and its own recent model error.
other_places.py fetch | eccc 0 | eccc 1 | run RUNDATE      Forecast grids come from video/build/data_grid.py"""
import sys, os, csv, io, json, time, collections, datetime as dt, statistics as st, urllib.request, numpy as np
from concurrent.futures import ThreadPoolExecutor
SP = "/tmp/claude-0/s/796822948610/scratchpad/vid5"; UA = "DocumentaryResearch/1.0 (one-off data lookup for a documentary; polite, low volume)"
S = {"Prince George": ["01096450", "01096453", "01096439"], "Fort St. John": ["01183000", "01183002"], "Fort Nelson": ["01192940", "01192946"], "Dawson Creek": ["01182285", "01182289"], "Smithers": ["01077500", "01077501"], "Terrace": ["01068130", "01068134"], "Dease Lake": ["01192340", "01192341"], "Quesnel": ["01096630", "01096601", "01096631"], "Williams Lake": ["01098940", "01098941"], "Kamloops": ["01163780", "01163842", "01163781"], "Cranbrook": ["01152102", "01152105"], "Penticton": ["01126150", "01126146"],
     "Grande Prairie": ["03072920", "03072921"], "Fort McMurray": ["03062693", "03062696", "03062697"], "High Level": ["03073146", "03073148", "03073140"], "La Ronge": ["04064150", "04064149", "04064155"], "The Pas": ["05052880", "05052890"], "Thompson": ["05062922", "05062918"], "Churchill": ["05060600", "05060595", "05060605"], "Watson Lake": ["02101200", "02101204"], "Fort Simpson": ["02202115", "02202101", "02202102"], "Hay River": ["02202400", "02202402"], "Inuvik": ["02202570", "02202571"], "Thunder Bay": ["06048261", "06048268"], "Timmins": ["06078285", "06078286"],
     "Victoria": ["01018620", "01018621"], "Nanaimo": ["01025370", "01025365"], "Abbotsford": ["01100030", "01100031"], "Kelowna": ["01123970", "01123939"], "Red Deer": ["03025480", "03025484"], "Lethbridge": ["03033880", "03033875"], "Medicine Hat": ["03034480", "03034485", "03034479"], "Lloydminster": ["03013961", "03013959"], "Prince Albert": ["04056240", "04056243"], "Moose Jaw": ["04015320", "04015322"], "Swift Current": ["04028040", "04028038"], "Yorkton": ["04019080", "04019075"], "Brandon": ["05010480", "05010490"], "Kenora": ["06034075", "06034073"],
     "Sault Ste. Marie": ["06057592", "06057591"], "Sudbury": ["06068150", "06068153"], "North Bay": ["06085700", "06085680"], "Hamilton": ["06153194", "06153193"], "London": ["06144475", "06144478", "06144473"], "Windsor": ["06139525", "06139530"], "Kingston": ["06104146", "06104142", "06104152"], "Quebec City": ["0701S001", "07016293"], "Sherbrooke": ["07028124", "07028123"], "Saguenay": ["07060400"], "Trois-Rivières": ["07018562"], "Sept-Îles": ["07047910", "07047914"],
     "Moncton": ["08103200", "08103201"], "Fredericton": ["08101500", "08101505"], "Saint John": ["08104900", "08104901"], "Charlottetown": ["08300300", "08300301"], "Sydney": ["08205700", "08205701", "08205702"], "Gander": ["08401700", "08401703"], "Deer Lake": ["08401501", "08401502"], "Goose Bay": ["08501900"], "Iqaluit": ["02402590", "02402592"],
     "Estevan": ["04012400", "04012410"], "Banff": ["03050519"], "Jasper": ["03053536"], "Whistler": ["01048898", "01100875"], "Castlegar": ["01141455"], "Revelstoke": ["01176749", "01176745"], "Red Lake": ["06016975", "06016971"], "Moosonee": ["06075425", "06075420"], "Big Trout Lake": ["06010739", "06010740"], "Chibougamau": ["07091399", "07091404", "07091409"], "Kuujjuaq": ["07113534", "07113535"], "Inukjuak": ["07103283", "0710S005"], "Wabush": ["08504175", "08504177"],
     "Dawson City": ["02100402", "02100LRP", "02100407"], "Mayo": ["02100700", "02100701"], "Old Crow": ["02100800", "02100805", "02100807"], "Norman Wells": ["02202800", "02202801"], "Cambridge Bay": ["02400600", "02400601"], "Baker Lake": ["02300500", "02300503"], "Rankin Inlet": ["02303401", "02303405"], "Resolute": ["02403500", "02403498"]}
POS = {l[3:11]: (float(l[12:20]), float(l[21:30])) for l in open(SP + "/st/stations.txt") if l.startswith("CAN")}
def dl(i):
    f = f"{SP}/st/{i}.tsv"
    if os.path.exists(f): return
    try: b = urllib.request.urlopen(urllib.request.Request(f"https://noaa-ghcn-pds.s3.amazonaws.com/csv/by_station/CAN{i}.csv", headers={"User-Agent": UA}), timeout=50).read().decode()
    except Exception as e: print(i, str(e)[:60]); return
    D = collections.defaultdict(dict)
    for r in csv.reader(io.StringIO(b)):
        if len(r) > 5 and r[2] in ("TMAX", "TMIN") and r[1] >= "1991" and not r[5]: D[r[1]][r[2]] = int(r[3]) / 10
    open(f, "w").write("".join(f"{d}\t{v['TMAX']}\t{v['TMIN']}\n" for d, v in sorted(D.items()) if len(v) == 2))
if sys.argv[1] == "fetch":
    with ThreadPoolExecutor(8) as ex: list(ex.map(dl, [i for v in S.values() for i in v]))
    for n, v in list(S.items())[60:]: print(n, [(i, sum(1 for _ in open(f"{SP}/st/{i}.tsv")) if os.path.exists(f"{SP}/st/{i}.tsv") else None, (open(f"{SP}/st/{i}.tsv").read().split("\n")[-2:] or [""])[0][:8] if os.path.exists(f"{SP}/st/{i}.tsv") else None) for i in v])
    sys.exit()
def eccc(n):
    """Environment Canada's own daily file for December 2026 (newest station first), one request a second."""
    for i in reversed(S[n]):
        f = f"{SP}/st/ec_{i}.csv"
        if not os.path.exists(f):
            try: b = urllib.request.urlopen(urllib.request.Request(f"https://climate.weather.gc.ca/climate_data/bulk_data_e.html?format=csv&climate_id={i[1:]}&Year=2026&Month=12&Day=1&timeframe=2&submit=Download+Data", headers={"User-Agent": UA}), timeout=20).read().decode("utf-8-sig", "replace")
            except Exception as e: print(n, i, str(e)[:60]); b = ""
            open(f, "w").write(b); time.sleep(.8)
        r = {dt.date.fromisoformat(q["Date/Time"]): (float(q["Max Temp (°C)"]) + float(q["Min Temp (°C)"])) / 2 for q in csv.DictReader(io.StringIO(open(f).read())) if q.get("Max Temp (°C)") and q.get("Min Temp (°C)")}
        r = {d: v for d, v in r.items() if d >= dt.date(2026, 12, 10)}
        if len(r) >= 8: return r
    return {}
if sys.argv[1] == "eccc":
    for n in list(S)[int(sys.argv[2])::2]: r = eccc(n); print(n, len(r), end="; ", flush=True)
    sys.exit()
RUN = sys.argv[2]; import eccodes as ec
def get(u, rg=None):
    for a in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA, **({"Range": rg} if rg else {})}), timeout=25).read()
        except Exception as e: err = e; time.sleep(.5)
    raise err
def f0(day, run):
    b = f"https://noaa-gefs-pds.s3.amazonaws.com/gefs.{day}/{run}/atmos/pgrb2ap5/gec00.t{run}z.pgrb2a.0p50.f000"; L = get(b + ".idx").decode().split("\n"); i = next(k for k, l in enumerate(L) if ":TMP:2 m above ground:" in l); a, e = int(L[i].split(":")[1]), int(L[i + 1].split(":")[1]) - 1
    g = ec.codes_new_from_message(get(b, f"bytes={a}-{e}")); v = ec.codes_get_values(g).reshape(361, 720) - 273.15; ec.codes_release(g); return v
def at(F, la, lo, la0=90., lo0=0.):
    y, x = (la0 - la) / .5, ((lo % 360) - lo0) / .5; i, j = int(y), int(x); a, b = y - i, x - j; return F[..., i, j] * (1 - a) * (1 - b) + F[..., i, j + 1] * (1 - a) * b + F[..., i + 1, j] * a * (1 - b) + F[..., i + 1, j + 1] * a * b
KEEP = {}; days = [dt.date(2026, 12, 10) + dt.timedelta(k) for k in range(13)]
with ThreadPoolExecutor(13) as ex: A = dict(zip([(d, h) for d in days for h in (12, 0)], ex.map(lambda q: f0((q[0] if q[1] else q[0] + dt.timedelta(1)).strftime("%Y%m%d"), "12" if q[1] else "00"), [(d, h) for d in days for h in (12, 0)])))
z = np.load(f"{SP}/grid/raw_{RUN}.npz"); T = z["t"].astype(np.float32).mean(2); d0 = dt.date.fromisoformat(str(z["start"])); D = [d0 + dt.timedelta(k) for k in range(T.shape[1])]; J = [k for k, d in enumerate(D) if dt.date(2027, 1, 1) <= d <= dt.date(2027, 1, 30)]; out = []
for n, ids in S.items():
    O = {}
    for i in ids:
        if os.path.exists(f"{SP}/st/{i}.tsv"):
            for l in open(f"{SP}/st/{i}.tsv"): d, a, b = l.split("\t"); O.setdefault(dt.date(int(d[:4]), int(d[4:6]), int(d[6:])), (float(a) + float(b)) / 2)
    O.update(eccc(n)); by = collections.defaultdict(list); [by[min(d.timetuple().tm_yday, 365)].append(v) for d, v in O.items() if d.year <= 2020]; m = {k: st.mean(v) for k, v in by.items()}; N = {k: st.mean(m[(k - 1 + j) % 365 + 1] for j in range(-15, 16) if (k - 1 + j) % 365 + 1 in m) for k in range(1, 366)}; yrs = len({d.year for d in O if d.year <= 2020 and d.month == 1})
    la, lo = POS[ids[-1]]; e = [(at(A[d, 12], la, lo) + at(A[d, 0], la, lo)) / 2 - O[d] for d in days if d in O]
    if len(e) < 6: print(f"{n:15} only {len(e)} days of December readings, left out"); continue
    v = at(T, la, lo, float(z["lat"][0]), float(z["lon"][0]))[:, J] - st.mean(e) - np.array([N[D[k].timetuple().tm_yday] for k in J]); w = np.stack([v[:, k:k + 7].mean(1) for k in range(v.shape[1] - 6)], 1).min(1); c, br = int((w <= -5).sum()), int((w <= -10).sum()); ten = float(np.median(v[:, :10], 0).mean()); first = float(np.stack([v[:, k:k + 7].mean(1) for k in range(4)], 1).min(1).__le__(-5).sum())
    out.append((c, n)); KEEP[n] = dict(mean=round(float(v.mean()), 2), cold=c, brutal=br, first10=int(first), lat=la, lon=lo, ten=round(ten, 1), error=round(st.mean(e), 1), days=len(e), normal_years=yrs, start=[int(np.argmax(np.stack([v[i, k:k + 7].mean() for k in range(v.shape[1] - 6)]) <= -5)) + 1 for i in range(31) if w[i] <= -5]); print(f"{n:15} cold week {c:2} of 31 | brutal {br} | cold week inside 1-10 Jan: {first:.0f} | 1-10 Jan {ten:+.1f} | model error {st.mean(e):+.1f} (spread {st.pstdev(e):.1f}, {len(e)} days) | normals from {yrs} years")
print("highest:", sorted(out, reverse=True)[:12])
json.dump(KEEP, open(f"other_places_{RUN}.json", "w"), indent=0, ensure_ascii=False)
