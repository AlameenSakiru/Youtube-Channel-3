"""Compare two snapshots of the niche channels: exact total-view growth, subscriber change, new uploads, fastest video."""
import os, sys, json, glob, csv, datetime, statistics
sys.path.insert(0, os.path.dirname(__file__))
from yt_common import parse_count
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
tag = sys.argv[1]
OLD = os.path.join(ROOT, "data/raw/channels"); NEW = os.path.join(ROOT, "data/raw", f"channels_{tag}")
OFF = {"Crime of slaves": "true crime", "Northern Crimes": "true crime", "RocaNews": "news", "PBS America": "big TV brand", "American Experience | PBS": "big TV brand",
       "Peter Santenello": "travel vlogger (on camera)", "Psalms Hour": "off-topic", "USAWatchDog Files": "off-topic", "Chopsticks and Trains": "on-camera vlog",
       "321 MPH": "off-topic", "Piston TV": "plane crash", "Harrison Faulkner": "on-camera", "Hayes Wild": "wildlife attacks", "wildanimalslegends": "off-topic",
       "Psalms Hour ": "off-topic", "Cuong Nguyen": "off-topic", "Medieval Mind Revealed": "off-topic"}
def t(s): return datetime.datetime.fromisoformat(s)
rows = []
for fn in sorted(glob.glob(os.path.join(NEW, "*.json"))):
    n = json.load(open(fn)); cid = n["channel_id"]
    op = os.path.join(OLD, cid + ".json")
    if not os.path.exists(op): continue
    o = json.load(open(op))
    hrs = (t(n["fetched_utc"]) - t(o["fetched_utc"])).total_seconds() / 3600
    tv0, tv1 = o.get("total_views"), n.get("total_views")
    s0 = parse_count(o.get("subs_text") or o.get("about_subs_text")); s1 = parse_count(n.get("subs_text") or n.get("about_subs_text"))
    ov = {v["video_id"]: v for v in o.get("videos", [])}
    newv = [v for v in n.get("videos", []) if v["video_id"] not in ov]
    grow = []
    for v in n.get("videos", []):
        if v["video_id"] in ov and v.get("views") is not None and ov[v["video_id"]].get("views") is not None:
            grow.append((v["views"] - ov[v["video_id"]]["views"], v))
    grow.sort(key=lambda x: -x[0])
    top = grow[0] if grow else None
    newbest = max(newv, key=lambda v: v.get("views") or 0) if newv else None
    gain = (tv1 - tv0) if (tv0 is not None and tv1 is not None) else None
    rows.append({"channel": n.get("name"), "url": f"https://www.youtube.com/channel/{cid}", "joined": n.get("joined_date"),
                 "hours_between": round(hrs, 1), "subs_dec2": s0, "subs_now": s1, "subs_change": (s1 - s0) if (s0 is not None and s1 is not None) else None,
                 "total_views_dec2": tv0, "total_views_now": tv1, "views_gained": gain,
                 "views_per_day": round(gain / hrs * 24) if gain is not None and hrs > 0 else None,
                 "growth_pct": round(100 * gain / tv0, 1) if gain is not None and tv0 else None,
                 "new_uploads": len(newv),
                 "best_new_upload": f"{newbest['title']} | {newbest.get('views_text')} views | {newbest.get('published_text')} | https://www.youtube.com/watch?v={newbest['video_id']}" if newbest else "",
                 "fastest_existing_video": f"{top[1]['title']} | +{top[0]:,} (approx; channel-page counts are rounded) | now {top[1].get('views_text')} | https://www.youtube.com/watch?v={top[1]['video_id']}" if top and top[0] > 0 else "",
                 "note": OFF.get((n.get('name') or '').strip(), "")})
rows.sort(key=lambda r: -(r["views_per_day"] or -1))
out = os.path.join(ROOT, "research/tables", f"growth_dec2_to_{tag}.csv")
with open(out, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
ok = [r for r in rows if r["views_per_day"] is not None]
print(f"channels compared: {len(rows)}; hours between snapshots: median {statistics.median(r['hours_between'] for r in rows):.0f}")
print(f"views/day: median {statistics.median(r['views_per_day'] for r in ok):,.0f}; total gained {sum(r['views_gained'] for r in ok):,}")
for thr in (100000, 50000, 10000, 1000, 100):
    print(f"  channels gaining >= {thr:,}/day: {sum(1 for r in ok if r['views_per_day'] >= thr)}")
print("  channels with zero or negative growth:", sum(1 for r in ok if r['views_gained'] <= 0))
print("  channels that uploaded since Dec 2:", sum(1 for r in rows if r['new_uploads'] > 0))
