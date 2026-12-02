"""Step 2b: for selected channels read the public /videos tab (latest 30 long-form uploads) and /about page.
Usage: python3 channel_scrape.py select   -> writes data/processed/channel_queue.json
       python3 channel_scrape.py run      -> scrapes the queue (resumable)
       python3 channel_scrape.py test <channel_id>
"""
import sys, os, json, glob, re, datetime, collections, time
sys.path.insert(0, os.path.dirname(__file__))
from yt_common import *
from keywords import NICHES

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RAWS = os.path.join(ROOT, "data/raw/search")
RAWC = os.path.join(ROOT, "data/raw/channels")
QUEUE = os.path.join(ROOT, "data/processed/channel_queue.json")
LOG = os.path.join(ROOT, "data/raw/channel_log.txt")

def parse_videos_tab(d):
    out = {"name": None, "handle": None, "subs_text": None, "videos_text": None, "description": None,
           "family_safe": None, "keywords": None, "videos": []}
    md = find_first(d, "channelMetadataRenderer") or {}
    out["name"] = md.get("title"); out["description"] = md.get("description")
    out["family_safe"] = md.get("isFamilySafe"); out["keywords"] = md.get("keywords")
    out["vanity_url"] = md.get("vanityChannelUrl")
    ph = find_first(d, "pageHeaderViewModel") or {}
    for row in (ph.get("metadata", {}).get("contentMetadataViewModel", {}).get("metadataRows", []) or []):
        for part in row.get("metadataParts", []) or []:
            c = (part.get("text") or {}).get("content") or ""
            lab = part.get("accessibilityLabel") or ""
            if c.startswith("@"): out["handle"] = c
            for s in (lab, c):
                m = re.search(r'([\d.,]+\s*(?:thousand|million|billion|[KMB])?)\s*subscribers?', s, re.I)
                if m and not out["subs_text"]: out["subs_text"] = m.group(1)
                m = re.search(r'([\d.,]+\s*(?:thousand|million|billion|[KMB])?)\s*videos?', s, re.I)
                if m and not out["videos_text"]: out["videos_text"] = m.group(1)
    for lv in walk(d, "lockupViewModel", []):
        if lv.get("contentType") != "LOCKUP_CONTENT_TYPE_VIDEO": continue
        meta = lv.get("metadata", {}).get("lockupMetadataViewModel", {})
        title = (meta.get("title") or {}).get("content")
        views_t = time_t = None
        for row in meta.get("metadata", {}).get("contentMetadataViewModel", {}).get("metadataRows", []) or []:
            for part in row.get("metadataParts", []) or []:
                c = (part.get("text") or {}).get("content") or ""
                if "ago" in c: time_t = c
                elif re.search(r'\d', c) and re.search(r'views?|^[\d.,]+[KMB]?$', c.strip()): views_t = c
                elif c.lower().startswith("no views"): views_t = c
        dur = None
        for b in walk(lv.get("contentImage", {}), "thumbnailBadgeViewModel", []):
            t = b.get("text") or ""
            if re.match(r'^\d+(:\d\d)+$', t): dur = t
            elif t and not dur: dur = t
        lo, mid = parse_age_days(time_t)
        out["videos"].append({"video_id": lv.get("contentId"), "title": title, "views_text": views_t,
            "views": parse_count(views_t), "published_text": time_t, "age_days_lower": lo, "age_days_mid": mid,
            "length_text": dur, "length_sec": parse_duration(dur)})
    return out

def parse_about(d):
    a = find_first(d, "aboutChannelViewModel") or {}
    j = txt(a.get("joinedDateText")) if isinstance(a.get("joinedDateText"), dict) else a.get("joinedDateText")
    joined = None
    if j:
        m = re.search(r'Joined\s+(\w{3})\w*\s+(\d+),\s+(\d{4})', j)
        if m:
            try: joined = datetime.datetime.strptime(f"{m.group(1)} {m.group(2)} {m.group(3)}", "%b %d %Y").date().isoformat()
            except ValueError: pass
    return {"joined_text": j, "joined_date": joined, "total_views_text": a.get("viewCountText"),
            "total_views": parse_count(a.get("viewCountText")), "about_subs_text": a.get("subscriberCountText"),
            "about_videos_text": a.get("videoCountText"), "country": a.get("country"),
            "canonical_url": a.get("canonicalChannelUrl")}

def scrape_channel(s, cid):
    d = get_initial_data(s, f"https://www.youtube.com/channel/{cid}/videos")
    vt = parse_videos_tab(d) if d else {"videos": []}
    polite_sleep(1.2, 2.4)
    d2 = get_initial_data(s, f"https://www.youtube.com/channel/{cid}/about")
    ab = parse_about(d2) if d2 else {}
    return {"channel_id": cid, "fetched_utc": datetime.datetime.now(datetime.UTC).isoformat(), **vt, **ab}

def select():
    per_niche = collections.defaultdict(lambda: {"views": collections.OrderedDict(), "rel": collections.OrderedDict()})
    for fn in sorted(glob.glob(os.path.join(RAWS, "*.json"))):
        j = json.load(open(fn))
        bucket = "rel" if j["variant"] == "rel_month" else "views"
        for r in j["results"]:
            cid = r.get("channel_id")
            if not cid: continue
            L = r.get("length_sec") or 0
            score = (1 if L >= 480 else 0)
            od = per_niche[j["niche"]][bucket]
            prev = od.get(cid, (0, 999, 0))
            od[cid] = (max(prev[0], score), min(prev[1], r["rank"]), prev[2] + 1)
    queue = collections.OrderedDict()
    if os.path.exists(QUEUE):
        queue.update(json.load(open(QUEUE), object_pairs_hook=collections.OrderedDict))
    files_per_niche = collections.Counter(os.path.basename(f).split("__")[0] for f in glob.glob(os.path.join(RAWS, "*.json")))
    for niche in NICHES:
        if files_per_niche[niche] < 15: continue   # wait until all 5 keywords x 3 variants are in
        if any(niche in q["niches"] for q in queue.values()): continue  # already selected
        pn = per_niche[niche]
        # views-sorted pages: channels with a long (8+ min) video first, by appearances then best rank
        v = sorted(pn["views"].items(), key=lambda kv: (-kv[1][0], -kv[1][2], kv[1][1]))
        r = sorted(pn["rel"].items(), key=lambda kv: (-kv[1][0], -kv[1][2], kv[1][1]))
        picked = 0
        for cid, sc in v:
            if picked >= 20: break
            if sc[0] == 0: continue
            queue.setdefault(cid, {"niches": [], "sources": []})
            if niche not in queue[cid]["niches"]: queue[cid]["niches"].append(niche)
            queue[cid]["sources"].append(f"{niche}:views"); picked += 1
        picked = 0
        for cid, sc in r:
            if picked >= 12: break
            if sc[0] == 0: continue
            queue.setdefault(cid, {"niches": [], "sources": []})
            if niche not in queue[cid]["niches"]: queue[cid]["niches"].append(niche)
            queue[cid]["sources"].append(f"{niche}:rel"); picked += 1
    json.dump(queue, open(QUEUE, "w"), indent=0)
    print("queued channels:", len(queue))

def run(loop=False):
    s = session(); n = 0
    while True:
        select(); queue = json.load(open(QUEUE))
        todo = [c for c in queue if not os.path.exists(os.path.join(RAWC, c + ".json")) and c not in FAILED]
        if REVERSE: todo = todo[::-1]
        if not todo:
            if loop and len(set(os.path.basename(f).split("__")[0] for f in glob.glob(os.path.join(RAWS, "*.json")))) < len(NICHES) or (loop and not os.path.exists(os.path.join(ROOT, "data/raw/search_done.flag"))):
                time.sleep(60); continue
            break
        for cid in todo:
            if os.path.exists(os.path.join(RAWC, cid + ".json")): continue
            if _scrape_one(s, cid, queue) == "STOP": return
            n += 1
            if n % 25 == 0: print(n, flush=True)
    print("done", n)

FAILED = set()
REVERSE = "--reverse" in sys.argv
def _scrape_one(s, cid, queue):
    if True:
        fn = os.path.join(RAWC, cid + ".json")
        try:
            rec = scrape_channel(s, cid)
        except BotCheck as e:
            open(LOG, "a").write(f"{datetime.datetime.now(datetime.UTC).isoformat()} STOP {e}\n"); print("STOP", e); return "STOP"
        except Exception as e:
            FAILED.add(cid)
            open(LOG, "a").write(f"{datetime.datetime.now(datetime.UTC).isoformat()} ERR {cid} {e}\n"); polite_sleep(); return "ERR"
        rec.update(queue[cid])
        json.dump(rec, open(fn, "w"), indent=0)
        open(LOG, "a").write(f"{datetime.datetime.now(datetime.UTC).isoformat()} ok {cid} {rec.get('name')} subs={rec.get('subs_text')} vids={len(rec.get('videos', []))} joined={rec.get('joined_date')}\n")
        polite_sleep(1.6, 3.2)
        return "ok"

def extra(niches, cap=45):
    """Queue additional channels for chosen lanes: every channel in the lane's relevance/past-month pages with an 8+ min video."""
    queue = json.load(open(QUEUE), object_pairs_hook=collections.OrderedDict)
    added = 0
    for niche in niches:
        seen = collections.OrderedDict()
        for fn in sorted(glob.glob(os.path.join(RAWS, f"{niche}__*__rel_month.json"))):
            for r in json.load(open(fn))["results"]:
                if r.get("channel_id") and (r.get("length_sec") or 0) >= 480: seen.setdefault(r["channel_id"], 0); seen[r["channel_id"]] += 1
        k = 0
        for cid in seen:
            if k >= cap: break
            if cid in queue:
                if f"{niche}:rel" not in queue[cid]["sources"]: queue[cid]["sources"].append(f"{niche}:rel")
                if niche not in queue[cid]["niches"]: queue[cid]["niches"].append(niche)
                continue
            queue[cid] = {"niches": [niche], "sources": [f"{niche}:rel", "extra"]}; k += 1; added += 1
    json.dump(queue, open(QUEUE, "w"), indent=0)
    print("extra added:", added, "queue now", len(queue))

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "select": select()
    elif cmd == "run": run(loop="--loop" in sys.argv)
    elif cmd == "extra": extra(sys.argv[2].split(","), int(sys.argv[3]) if len(sys.argv) > 3 else 45)
    elif cmd == "test":
        r = scrape_channel(session(), sys.argv[2])
        vids = r.pop("videos"); r.pop("description", None)
        print(json.dumps(r, indent=1)); print(len(vids)); [print(v) for v in vids[:4]]; print(vids[-1] if vids else None)
