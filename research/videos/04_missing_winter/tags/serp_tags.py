"""Tag research steps 2-3.
2) For each candidate query: read the YouTube search page (top ~20 videos): views, age, title.
3) For the top on-topic videos found: read the watch page and pull the creator's tags (videoDetails.keywords).
Stops on any bot check / rate limit. Usage: serp_tags.py queries.txt"""
import sys, os, json, re, urllib.parse, datetime, time, random
sys.path.insert(0, "/home/user/Youtube-Channel-3/scripts")
from yt_common import session, get_initial_data, BotCheck, polite_sleep
from search_scrape import parse_search

qs = [l.strip() for l in open(sys.argv[1]) if l.strip()]
s = session()
serp = json.load(open("serp.json")) if os.path.exists("serp.json") else {}
for q in qs:
    if q in serp: continue
    url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(q)
    try:
        d = get_initial_data(s, url)
    except BotCheck as e:
        print("STOP:", e); json.dump(serp, open("serp.json", "w"), indent=0); sys.exit(0)
    serp[q] = {"fetched_utc": datetime.datetime.utcnow().isoformat(), "results": parse_search(d) if d else []}
    json.dump(serp, open("serp.json", "w"), indent=0)
    print("serp", q, len(serp[q]["results"]), flush=True)
    polite_sleep()

# --- step 3: creator tags of top on-topic videos
TOPIC = re.compile(r"el ni|la ni|winter road|ice road|ice bridge|yellowknife|northwest territor|mackenzie|norman wells|tulita|fort simpson|arctic|warm winter|no snow|canada.{0,30}winter|winter.{0,30}canada", re.I)
vids = {}
for q, v in serp.items():
    for r in v["results"][:10]:
        if r["video_id"] and TOPIC.search(r["title"] or "") and (r["views"] or 0) >= 20000:
            vids.setdefault(r["video_id"], r)
tags = json.load(open("video_tags.json")) if os.path.exists("video_tags.json") else {}
top = sorted(vids.values(), key=lambda r: -(r["views"] or 0))[:60]
for r in top:
    vid = r["video_id"]
    if vid in tags: continue
    try:
        resp = s.get("https://www.youtube.com/watch?v=" + vid, timeout=40)
    except Exception as e:
        if "/sorry/" in str(e):
            print("STOP: redirected to the unusual-traffic check"); break
        print("ERR", vid, e); continue
    if resp.status_code == 429 or "unusual traffic" in resp.text or "/sorry/" in resp.url:
        print("STOP: bot check on watch page"); break
    m = re.search(r'"keywords":(\[[^\]]*\])', resp.text)
    kw = json.loads(m.group(1)) if m else []
    tags[vid] = {"title": r["title"], "channel": r["channel_name"], "views": r["views"], "age": r["published_text"], "tags": kw}
    json.dump(tags, open("video_tags.json", "w"), indent=0)
    print("tags", vid, len(kw), (r["title"] or "")[:60], flush=True)
    polite_sleep()
print("done", len(serp), "serps,", len(tags), "videos with tag data")
