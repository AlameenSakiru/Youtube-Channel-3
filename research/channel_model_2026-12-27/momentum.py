"""Who is doing well right now? Views on videos uploaded in the last 10 days, against the same channel's earlier videos."""
import json, statistics as st
from measure import load, score, CA
rows = []
for h, v in load().items():
    L = [x for x in v["videos"] if (x.get("length_sec") or 0) >= 180 and x["views"] is not None and x["age_days_lower"] is not None]; new = [x for x in L if 1 <= x["age_days_lower"] <= 10]; old = [x for x in L if 10 < x["age_days_lower"] <= 31]
    s = score(h, v)
    if not s or s["canada"] < .4 or len(new) < 2: continue
    rows.append((sum(x["views"] for x in new), v["name"].strip(), s, len(new), int(st.median([x["views"] for x in new])), sum(x["views"] >= 20000 for x in new), int(st.median([x["views"] for x in old])) if old else None, h))
rows.sort(reverse=True)
if __name__ == "__main__":
    print(f"{'channel':27}{'subs':>8}{'10-day views':>13}{'videos':>7}{'typical':>9}{'20K+':>5}{'before':>9}{'min':>5}  handle")
    for t, n, s, k, m, hit, o, h in rows[:46]: print(f"{n[:26]:27}{s['subs']:>8,}{t:>13,}{k:>7}{m:>9,}{hit:>5}{(f'{o:,}' if o is not None else '-'):>9}{s['length']:>5}  {h}")
