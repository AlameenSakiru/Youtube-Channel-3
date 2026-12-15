"""Per-video growth between an earlier snapshot (two possible folders) and the velocity snapshot."""
import sys, os, json, glob, datetime, re, csv
sys.path.insert(0, os.path.dirname(__file__))
from yt_common import parse_count
new_dir = sys.argv[1]; old_dirs = sys.argv[2:-1]; out = sys.argv[-1]
def T(s): return datetime.datetime.fromisoformat(s)
rows = []
for f in glob.glob(os.path.join(new_dir, "*.json")):
    n = json.load(open(f)); cid = n["channel_id"]
    o = None
    for d in old_dirs:
        p = os.path.join(d, cid + ".json")
        if os.path.exists(p): o = json.load(open(p)); break
    if not o: continue
    hrs = (T(n["fetched_utc"]) - T(o["fetched_utc"])).total_seconds() / 3600
    ov = {v["video_id"]: v for v in o.get("videos", [])}
    subs_new = parse_count(n.get("subs_text") or ""); subs_old = parse_count(o.get("subs_text") or o.get("about_subs_text") or "")
    for v in n.get("videos", []):
        old = ov.get(v["video_id"])
        new_views = v.get("views") or 0
        if old and old.get("views") is not None:
            gain = new_views - old["views"]; basis = "growth"
        elif v.get("age_days_mid") is not None and v["age_days_mid"] <= hrs / 24 + 1:
            gain = new_views; basis = "new_upload"
        else:
            continue
        rows.append({"channel": n.get("name"), "channel_id": cid, "subs_now": subs_new, "subs_prev": subs_old, "title": v["title"],
                     "url": f"https://www.youtube.com/watch?v={v['video_id']}", "views_now": new_views, "gain": gain, "hours": round(hrs, 1),
                     "gain_per_day": round(gain / hrs * 24) if hrs else None, "age": v.get("published_text"), "length": v.get("length_text"), "basis": basis})
rows.sort(key=lambda r: -(r["gain_per_day"] or 0))
with open(out, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print(len(rows), "videos with growth data")
for r in rows[:70]:
    print(f"{r['gain_per_day']:>7,}/d | now {r['views_now']:>9,} | {str(r['age']):>7} | {str(r['length']):>8} | subs {r['subs_now'] or 0:>8,.0f} | {(r['channel'] or '')[:22]:22} | {r['title'][:80]} [{r['basis'][0]}]")
