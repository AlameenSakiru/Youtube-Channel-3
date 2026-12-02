"""Flatten raw JSON into CSVs: search_results.csv, channels.csv, videos.csv"""
import os, sys, json, glob, csv, statistics, datetime
sys.path.insert(0, os.path.dirname(__file__))
from yt_common import SNAPSHOT_DATE, parse_count
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
P = os.path.join(ROOT, "data/processed")

def main():
    # search results
    srows = []
    exact = {}
    for fn in sorted(glob.glob(os.path.join(ROOT, "data/raw/search/*.json"))):
        j = json.load(open(fn))
        for r in j["results"]:
            srows.append({"niche": j["niche"], "keyword": j["keyword"], "variant": j["variant"], **r})
            if r.get("video_id") and r.get("views") is not None:
                exact[r["video_id"]] = r["views"]
    with open(os.path.join(P, "search_results.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(srows[0].keys())); w.writeheader(); w.writerows(srows)
    pages = len(glob.glob(os.path.join(ROOT, "data/raw/search/*.json")))
    kws = len(set((r["niche"], r["keyword"]) for r in srows))
    print(f"search pages={pages} keywords={kws} result rows={len(srows)} unique videos={len(set(r['video_id'] for r in srows))} unique channels={len(set(r['channel_id'] for r in srows))}")

    crow, vrow = [], []
    for fn in sorted(glob.glob(os.path.join(ROOT, "data/raw/channels/*.json"))):
        c = json.load(open(fn))
        vids = c.get("videos", [])
        for v in vids:
            ex = exact.get(v["video_id"])
            vrow.append({"channel_id": c["channel_id"], "channel_name": c.get("name"), "video_id": v["video_id"],
                         "url": f"https://www.youtube.com/watch?v={v['video_id']}", "title": v.get("title"),
                         "views": ex if ex is not None else v.get("views"), "views_exact": ex is not None,
                         "views_text_channel_page": v.get("views_text"), "published_text": v.get("published_text"),
                         "age_days_lower": v.get("age_days_lower"), "age_days_mid": v.get("age_days_mid"),
                         "length_sec": v.get("length_sec"), "length_text": v.get("length_text")})
        views = [ (exact.get(v["video_id"]) or v.get("views") or 0) for v in vids if v.get("views") is not None]
        ages = [v["age_days_mid"] for v in vids if v.get("age_days_mid") is not None]
        subs = parse_count(c.get("subs_text")) if c.get("subs_text") else parse_count(c.get("about_subs_text"))
        joined_age = None
        if c.get("joined_date"):
            joined_age = (SNAPSHOT_DATE - datetime.date.fromisoformat(c["joined_date"])).days
        oldest = max(ages) if ages else None
        all_visible = len(vids) < 30
        crow.append({
            "channel_id": c["channel_id"], "name": c.get("name"), "handle": c.get("handle"),
            "url": f"https://www.youtube.com/channel/{c['channel_id']}",
            "niches": "|".join(c.get("niches", [])), "primary_niche": (c.get("niches") or [None])[0],
            "found_via": "|".join(sorted(set(s.split(":")[-1] for s in c.get("sources", [])))),
            "subs": subs, "subs_text": c.get("subs_text") or c.get("about_subs_text"),
            "videos_total_header": parse_count(c.get("videos_text") or c.get("about_videos_text")),
            "long_videos_listed": len(vids), "all_long_videos_listed": all_visible,
            "total_views_about": c.get("total_views"), "visible_views_sum": sum(views) if views else 0,
            "joined_date": c.get("joined_date"), "joined_age_days": joined_age,
            "oldest_listed_age_days_est": oldest,
            "channel_age_est_days": oldest if all_visible else None,  # first long-form upload age (estimate)
            "channel_age_is_lower_bound": not all_visible,
            "median_views_listed": statistics.median(views) if views else None,
            "max_views_listed": max(views) if views else None,
            "country": c.get("country"), "family_safe": c.get("family_safe"),
        })
    for name, rows in (("channels.csv", crow), ("videos.csv", vrow)):
        if rows:
            with open(os.path.join(P, name), "w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    print(f"channels={len(crow)} channel videos={len(vrow)}")

if __name__ == "__main__":
    main()
