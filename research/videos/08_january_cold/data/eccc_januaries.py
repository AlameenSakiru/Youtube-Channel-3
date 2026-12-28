"""Environment Canada's own daily files for the 13 airports, January 2021 to January 2026 (and St. John's back to 2012), one polite request a second. Writes eccc_januaries.csv (city, date, high, low)."""
import csv, io, os, sys, time, urllib.request
H = os.path.dirname(os.path.abspath(__file__)); K = "/tmp/claude-0/s/796822948610/scratchpad/vid5/st"
ID = {"Vancouver": "1108395", "Whitehorse": "2101303", "Yellowknife": "2204101", "Calgary": "3031092", "Edmonton": "3012216", "Saskatoon": "4057152", "Regina": "4016566", "Winnipeg": "5023227", "Toronto": "6158731", "Ottawa": "6106001", "Montreal": "7025251", "Halifax": "8202251", "St. John's": "8403505"}
JOB = [(c, y) for c in ID for y in range(2021, 2027)] + [("St. John's", y) for y in range(2012, 2021)] + [("Edmonton", 2020)]
out = []
for c, y in JOB:
    f = f"{K}/ecj_{ID[c]}_{y}.csv"; old = f"{H}/eccc_2026/{ID[c]}_2026.csv"
    if y == 2026 and os.path.exists(old): f = old
    if not os.path.exists(f):
        u = f"https://climate.weather.gc.ca/climate_data/bulk_data_e.html?format=csv&climate_id={ID[c]}&Year={y}&Month=1&Day=1&timeframe=2&submit=Download+Data"
        try: b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "DocumentaryResearch/1.0 (one-off data lookup for a documentary; polite, low volume)"}), timeout=25).read().decode("utf-8-sig", "replace")
        except Exception as e: print(c, y, str(e)[:60], flush=True); time.sleep(2); continue
        open(f, "w", encoding="utf8").write(b); time.sleep(.9)
    for q in csv.DictReader(io.StringIO(open(f, encoding="utf-8-sig").read())):
        d = q["Date/Time"]
        if (d[5:7] == "01" or (c == "Edmonton" and (d[:7] in ("2023-12", "2024-02")))) and q.get("Max Temp (°C)") and q.get("Min Temp (°C)"): out.append([c, d, q["Max Temp (°C)"], q["Min Temp (°C)"]])
w = csv.writer(open(H + "/eccc_januaries.csv", "w", newline="", encoding="utf8")); w.writerow(["city", "date", "high_c", "low_c"]); w.writerows(sorted(set(map(tuple, out)))); print("rows", len(out), "files", len(JOB))
