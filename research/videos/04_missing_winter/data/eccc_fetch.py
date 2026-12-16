"""Download Environment and Climate Change Canada daily climate CSVs (one file per station-year) for the
spliced long records of Yellowknife, Fort Simpson and Dawson. Polite: 1.5 s between requests; stops on any non-200."""
import requests, time, os, sys
SPLICE = {  # town: [(climate_id, first_year, last_year)]  (later stations take over from earlier ones)
 "yellowknife": [("2204100", 1942, 2012), ("2204101", 2013, 2026)],
 "fort_simpson": [("2202100", 1896, 1963), ("2202101", 1964, 2013), ("2202103", 2014, 2026)],
 "dawson": [("2100400", 1898, 1975), ("2100402", 1976, 2014), ("2100LRP", 2015, 2026)],
 # gap-fill stations at the same towns (used only on days the main station has no mean temperature)
 "fort_simpson_fill": [("2202102", 2003, 2026), ("2202104", 2018, 2026)],
 "dawson_fill": [("2100LRP", 1996, 2014)],
 "yellowknife_fill": [("2204108", 2022, 2026)],
}
s = requests.Session(); s.headers["User-Agent"] = "Mozilla/5.0 (research script)"
d = os.path.join(os.path.dirname(__file__), "eccc_daily")
for town, parts in SPLICE.items():
    for cid, a, b in parts:
        for y in range(a, b + 1):
            fn = os.path.join(d, f"{town.replace('_fill','')}_{cid}_{y}.csv")
            if os.path.exists(fn): continue
            r = s.get("https://climate.weather.gc.ca/climate_data/bulk_data_e.html",
                      params={"format": "csv", "climate_id": cid, "Year": y, "Month": 12, "Day": 1, "timeframe": 2, "submit": "Download Data"}, timeout=60)
            if r.status_code != 200: print("STOP", town, cid, y, r.status_code); sys.exit(1)
            open(fn, "wb").write(r.content)
            time.sleep(1.5)
        print(town, cid, "done", flush=True)
print("all done")
