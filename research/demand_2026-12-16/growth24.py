"""Exact view growth since yesterday's crawl (baseline: exact counts on search pages, 2026-12-15 ~01:10 UTC).
Reads each watch page once: exact viewCount + publish date. Stops on any bot check."""
import sys, json, re, time, datetime, os
sys.path.insert(0, "/home/user/Youtube-Channel-3/scripts")
from yt_common import session, polite_sleep
BASE_T = datetime.datetime(2026, 12, 15, 1, 12, tzinfo=datetime.UTC)  # midpoint-ish of the ~8 min crawl that ended 01:17:36
can = json.load(open("../demand_2026-12-15/canada_videos.json"))
allv = json.load(open("../demand_2026-12-15/videos_dedup.json"))
canids = {v["video_id"] for v in can}
adj = sorted([v for v in allv if v["video_id"] not in canids and v.get("views_per_day")], key=lambda v: -v["views_per_day"])[:200]
todo = [dict(v, set="canada") for v in can] + [dict(v, set="adjacent") for v in adj]
out = json.load(open("growth24.json")) if os.path.exists("growth24.json") else {}
s = session(); n = 0
for v in todo:
    vid = v["video_id"]
    if vid in out or not v.get("views_text") or not re.match(r"^[\d,]+ views?$", v["views_text"].strip()):
        continue  # need an exact baseline count
    try:
        r = s.get("https://www.youtube.com/watch?v=" + vid, timeout=40)
    except Exception as e:
        if "/sorry/" in str(e):
            print("STOP: redirected to Google's bot check"); break
        print("ERR", vid, e); time.sleep(5); continue
    if r.status_code == 429 or "unusual traffic" in r.text or "/sorry/" in r.url:
        print("STOP: bot check / rate limit"); break
    now = datetime.datetime.now(datetime.UTC)
    m = re.search(r'"videoDetails":\{.*?"viewCount":"(\d+)"', r.text, re.S)
    pub = re.search(r'"publishDate":"([^"]+)"', r.text)
    up = re.search(r'"uploadDate":"([^"]+)"', r.text)
    out[vid] = {"set": v["set"], "title": v["title"], "channel": v["channel_name"], "channel_id": v.get("channel_id"),
                "length_sec": v.get("length_sec"), "keyword": v.get("keyword"), "base_views": v["views"], "base_t": BASE_T.isoformat(),
                "now_views": int(m.group(1)) if m else None, "now_t": now.isoformat(),
                "publish": pub.group(1) if pub else None, "upload": up.group(1) if up else None}
    n += 1
    if n % 25 == 0:
        json.dump(out, open("growth24.json", "w"))
        print(n, "read", flush=True)
    polite_sleep(1.6, 3.0)
json.dump(out, open("growth24.json", "w"))
print("done", len(out))
