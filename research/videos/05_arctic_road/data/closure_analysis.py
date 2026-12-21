"""How long is the Dempster route to Inuvik cut each autumn and spring?

Reads the two GNWT workbooks saved in ../sources/ (ferries, Oct 2026; ice crossings, Dec 2026)
and writes closure_gaps.json and closure_gaps.csv next to this file.

Autumn gap at a crossing = ferry's last day -> ice crossing's first day (light vehicles).
Spring gap at a crossing = ice crossing's last day -> ferry's first day.
Route gap = both crossings are needed to drive between the Yukon and Inuvik, so the route is
cut from the first of the two to stop until the last of the two to start.
"""
import openpyxl, json, csv, datetime as dt, os, statistics as st
H = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(H, "..", "sources")

def d(c, year):
    """GNWT's ferry sheet carries the wrong year (2024) on the 2019-2023 rows; keep month/day, use the row's year."""
    if not hasattr(c, "month"): return None
    return dt.date(year, c.month, c.day)

# ferries: columns C..G = Lafferty, Johnny Berens, Louis Cardinal (Mackenzie), Abraham Francis (Peel), Merv Hardie
ws = openpyxl.load_workbook(os.path.join(S, "gnwt-ferries-historical-dates-dec2026.xlsx"), data_only=True).active
ferry = {}; year = None; extended = set()
for r in ws.iter_rows(min_row=5, values_only=True):
    if r[0] is not None:
        lab = str(r[0]).strip()
        if lab[:4].isdigit():
            year = int(lab[:4])
            if "*" in lab: extended.add(year)   # GNWT marks 2013-2015; 2016 is added below
        else: year = None
    if year is None or r[1] is None: continue
    kind = "open" if str(r[1]).lower().startswith("open") else "close"
    ferry.setdefault(year, {})[kind] = {"mackenzie": d(r[4], year), "peel": d(r[5], year)}
    # extended ferry season (ferries kept running into December while the ice crossings were built): 2013-2016
    if kind == "close" and any(v and v.month == 12 for v in ferry[year][kind].values()): extended.add(year)

# ice crossings: column 20 = Mackenzie at Tsiigehtchic, 21 = Peel; season label like 2025/26
ws = openpyxl.load_workbook(os.path.join(S, "gnwt-winter-roads-historical-dates-dec2026.xlsx"), data_only=True).active
ice = {}; season = None
for r in ws.iter_rows(min_row=3, values_only=True):
    if r[0] is not None:
        lab = str(r[0]).strip(); season = int(lab[:4]) if lab[:4].isdigit() and "/" in lab else None
    if season is None or r[1] is None: continue
    kind = "open" if str(r[1]).lower().startswith("open") else "close"
    def fix(c):
        if not hasattr(c, "month"): return None
        y = season if (kind == "open" and c.month >= 9) else season + 1
        return dt.date(y, c.month, c.day)
    ice.setdefault(season, {})[kind] = {"mackenzie": fix(r[20]), "peel": fix(r[21])}

rows = []
for y in sorted(set(ferry) | set(ice) | {s + 1 for s in ice}):
    f = ferry.get(y, {}); row = {"year": y, "extended_ferry_season": y in extended}
    for x in ("mackenzie", "peel"):
        fc = f.get("close", {}).get(x); fo = f.get("open", {}).get(x)
        io = ice.get(y, {}).get("open", {}).get(x)          # ice crossing that opens in autumn of year y
        ic = ice.get(y - 1, {}).get("close", {}).get(x)     # ice crossing that closes in spring of year y
        row[f"{x}_ferry_open"] = fo; row[f"{x}_ferry_close"] = fc; row[f"{x}_ice_close_spring"] = ic; row[f"{x}_ice_open_autumn"] = io
        row[f"{x}_spring_gap_days"] = (fo - ic).days if fo and ic else None
        row[f"{x}_autumn_gap_days"] = (io - fc).days if io and fc else None
    a = [row[f"{x}_ferry_close"] for x in ("mackenzie", "peel")]; b = [row[f"{x}_ice_open_autumn"] for x in ("mackenzie", "peel")]
    row["route_autumn_gap_days"] = (max(b) - min(a)).days if all(a) and all(b) else None
    a = [row[f"{x}_ice_close_spring"] for x in ("mackenzie", "peel")]; b = [row[f"{x}_ferry_open"] for x in ("mackenzie", "peel")]
    row["route_spring_gap_days"] = (max(b) - min(a)).days if all(a) and all(b) else None
    rows.append(row)

ser = lambda o: o.isoformat() if isinstance(o, dt.date) else o
json.dump([{k: ser(v) for k, v in r.items()} for r in rows], open(os.path.join(H, "closure_gaps.json"), "w"), indent=1)
with open(os.path.join(H, "closure_gaps.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); [w.writerow({k: ser(v) for k, v in r.items()}) for r in rows]

if __name__ == "__main__":
    doy = lambda x: x.timetuple().tm_yday
    md = lambda n: (dt.date(2001, 1, 1) + dt.timedelta(days=round(n) - 1)).strftime("%d %b")
    print("year  ext | Mack: ferry close -> ice open (gap) | Peel: ferry close -> ice open (gap) | route autumn | route spring")
    for r in rows:
        if r["year"] < 1993: continue
        g = lambda k: "" if r[k] is None else (r[k].strftime("%d %b") if isinstance(r[k], dt.date) else str(r[k]))
        print(f'{r["year"]} {"*" if r["extended_ferry_season"] else " "} | {g("mackenzie_ferry_close"):>6} -> {g("mackenzie_ice_open_autumn"):>6} ({g("mackenzie_autumn_gap_days"):>3}) | {g("peel_ferry_close"):>6} -> {g("peel_ice_open_autumn"):>6} ({g("peel_autumn_gap_days"):>3}) | {g("route_autumn_gap_days"):>4} | {g("route_spring_gap_days"):>4}'
              f' | spring Mack ice {g("mackenzie_ice_close_spring"):>6} -> ferry {g("mackenzie_ferry_open"):>6} ({g("mackenzie_spring_gap_days")}); Peel {g("peel_ice_close_spring"):>6} -> {g("peel_ferry_open"):>6} ({g("peel_spring_gap_days")})')
    def summ(key, cond, label):
        v = [r[key] for r in rows if r[key] is not None and cond(r)]
        print(f"{label}: n={len(v)} median={st.median(v) if v else None} mean={st.mean(v):.1f} min={min(v)} max={max(v)}")
    normal = lambda r: not r["extended_ferry_season"]
    for k in ("route_autumn_gap_days", "route_spring_gap_days", "mackenzie_autumn_gap_days", "peel_autumn_gap_days", "mackenzie_spring_gap_days", "peel_spring_gap_days"):
        summ(k, normal, k + " (all years without extended ferry)")
        summ(k, lambda r: normal(r) and r["year"] >= 2017, k + " (2017-2025)")
    for x in ("mackenzie", "peel"):
        for per, lo, hi in (("1980s", 1980, 1989), ("1990s", 1990, 1999), ("2000s", 2000, 2009), ("2017-2026", 2017, 2026)):
            v = [doy(r[f"{x}_ferry_close"]) for r in rows if lo <= r["year"] <= hi and r[f"{x}_ferry_close"] and normal(r)]
            o = [doy(r[f"{x}_ferry_open"]) for r in rows if lo <= r["year"] <= hi and r[f"{x}_ferry_open"]]
            print(f"{x} ferry {per}: median close {md(st.median(v))} (n={len(v)}), median open {md(st.median(o))}")
        for per, lo, hi in (("1993-2002", 1993, 2002), ("2003-2012", 2003, 2012), ("2017-2025", 2017, 2025)):
            v = [doy(r[f"{x}_ice_open_autumn"]) for r in rows if lo <= r["year"] <= hi and r[f"{x}_ice_open_autumn"]]
            c = [doy(r[f"{x}_ice_close_spring"]) for r in rows if lo <= r["year"] <= hi and r[f"{x}_ice_close_spring"]]
            print(f"{x} ice crossing {per}: median open {md(st.median(v))} (n={len(v)}), median close {md(st.median(c))} (n={len(c)})")
    for x in ("mackenzie", "peel"):
        best = sorted([(doy(r[f"{x}_ferry_close"]), r["year"], r["extended_ferry_season"]) for r in rows if r[f"{x}_ferry_close"]], reverse=True)[:8]
        print(x, "latest ferry closes:", [(md(a), y, "ext" if e else "") for a, y, e in best])
