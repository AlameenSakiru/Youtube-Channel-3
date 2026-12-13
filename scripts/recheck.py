"""Fresh Canada-vs-US places sample. Usage: recheck.py search | scrape | analyze   (folder data/raw/recheck_<tag>)"""
import os, sys, json, glob, re, urllib.parse, datetime, statistics, collections, csv
sys.path.insert(0, os.path.dirname(__file__))
from yt_common import *
from search_scrape import parse_search
from channel_scrape import scrape_channel
from titles import US, CA
TAG = "2026-12-13"
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BASE = os.path.join(ROOT, "data/raw", f"recheck_{TAG}"); SD = os.path.join(BASE, "search"); CD = os.path.join(BASE, "channels")
os.makedirs(SD, exist_ok=True); os.makedirs(CD, exist_ok=True)
KW = {"canada": ["canada towns documentary", "canadian city history", "british columbia towns", "ontario towns documentary", "saskatchewan history",
                 "alberta towns", "newfoundland documentary", "northern canada documentary", "quebec history documentary", "nova scotia towns",
                 "manitoba history", "canada geography"],
      "us": ["american town history", "us state geography", "why nobody lives here america", "small town america documentary", "ohio history documentary",
             "michigan towns", "appalachia towns documentary", "texas towns documentary", "american geography explained", "abandoned towns america",
             "montana towns", "midwest towns documentary"]}
VAR = {"views_month": "CAMSBAgEEAE=", "rel_month": "EgQIBBAB"}
CAN = re.compile(r"\b(canada|canadian|canadians|" + CA + r"|toronto|vancouver|edmonton|calgary|montreal|winnipeg|ottawa|victoria|halifax|regina|saskatoon|hamilton|sudbury|yukon|nunavut)\b", re.I)
USA = re.compile(r"\b(" + US + r"|america|american|americans|u\.s\.|usa|united states|appalachia\w*|ozarks?|midwest|chicago|detroit|new york|los angeles|route 66)\b", re.I)

def search():
    s = session()
    for side, kws in KW.items():
        for kw in kws:
            for vn, sp in VAR.items():
                fn = os.path.join(SD, f"{side}__{kw.replace(' ', '_')}__{vn}.json")
                if os.path.exists(fn): continue
                url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(kw) + "&sp=" + urllib.parse.quote(sp)
                try: d = get_initial_data(s, url)
                except BotCheck as e: print("STOP", e); return
                json.dump({"side": side, "keyword": kw, "variant": vn, "fetched_utc": datetime.datetime.now(datetime.UTC).isoformat(),
                           "results": parse_search(d) if d else []}, open(fn, "w"), indent=0)
                polite_sleep()
    print("search done")

def scrape(cap_per_side=70):
    old = set(os.path.basename(f)[:-5] for f in glob.glob(os.path.join(ROOT, "data/raw/channels/*.json")))
    pick = collections.OrderedDict()
    for side in KW:
        seen = collections.OrderedDict()
        for fn in sorted(glob.glob(os.path.join(SD, f"{side}__*.json"))):
            for r in json.load(open(fn))["results"]:
                if r.get("channel_id") and (r.get("length_sec") or 0) >= 480: seen.setdefault(r["channel_id"], side)
        for cid in list(seen)[:cap_per_side]: pick.setdefault(cid, side)
    s = session(); n = 0
    for cid, side in pick.items():
        fn = os.path.join(CD, cid + ".json")
        if os.path.exists(fn): continue
        try: rec = scrape_channel(s, cid)
        except BotCheck as e: print("STOP", e); return
        except Exception as e: print("ERR", cid, e); polite_sleep(); continue
        rec["found_side"] = side; rec["was_in_dec2_sample"] = cid in old
        json.dump(rec, open(fn, "w"), indent=0); n += 1
        if n % 20 == 0: print(n, "/", len(pick), flush=True)
        polite_sleep(1.6, 3.2)
    print("scrape done", n, "of", len(pick))

def analyze():
    from analyze import wilson
    rows = []
    for fn in glob.glob(os.path.join(CD, "*.json")):
        c = json.load(open(fn)); vs = c.get("videos", [])
        if len(vs) < 2: continue
        tl = [v["title"] or "" for v in vs]
        can = sum(bool(CAN.search(t)) for t in tl) / len(tl); usa = sum(bool(USA.search(t)) for t in tl) / len(tl)
        topic = "Canada places" if can >= 0.4 and can >= usa else ("US places" if usa >= 0.4 else None)
        if not topic: continue
        ages = [v["age_days_mid"] for v in vs if v.get("age_days_mid") is not None]
        first = max(ages) if (ages and len(vs) < 30) else None
        joined = c.get("joined_date")
        jage = (datetime.date(2026, 12, 13) - datetime.date.fromisoformat(joined)).days if joined else None
        new = (jage is not None and jage <= 92) or (first is not None and first <= 92 and (parse_count(c.get("videos_text") or "") or 999) <= 100)
        views = [v.get("views") or 0 for v in vs]
        recent = [v for v in vs if (v.get("age_days_mid") or 9999) <= 182.6]
        subs = parse_count(c.get("subs_text") or c.get("about_subs_text") or "")
        rows.append({"topic": topic, "channel": c.get("name"), "url": f"https://www.youtube.com/channel/{c['channel_id']}", "joined": joined,
                     "new": new, "age_days": first if first is not None else jage, "subs": subs, "total_views": c.get("total_views"),
                     "long_videos": len(vs), "max_views": max(views), "median_views": statistics.median(views),
                     "small_active": subs is not None and subs < 20000 and sum(1 for v in recent if (v.get("length_sec") or 0) > 480) >= 3,
                     "hit50_6mo": max([v.get("views") or 0 for v in recent] or [0]) >= 50000,
                     "best_title": max(vs, key=lambda v: v.get("views") or 0)["title"], "in_dec2_sample": c.get("was_in_dec2_sample")})
    out = os.path.join(ROOT, "research/tables", f"recheck_canada_vs_us_{TAG}.csv")
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    print(f"classified channels: {len(rows)}  ->  {out}\n")
    for topic in ("Canada places", "US places"):
        R = [r for r in rows if r["topic"] == topic]; N = [r for r in R if r["new"] and r["long_videos"] <= 30]
        N30 = [r for r in N if r["age_days"] is not None and r["age_days"] >= 30]
        sm = [r for r in R if r["small_active"]]; sh = [r for r in sm if r["hit50_6mo"]]
        def rate(k, n): lo, hi = wilson(k, n); return f"{k}/{n} = {100*k/max(1,n):.0f}% (CI {100*lo:.0f}-{100*hi:.0f}%)"
        print(f"== {topic}: {len(R)} channels")
        print("  small active channels with a 50K+ video (6 mo):", rate(len(sh), len(sm)))
        print("  new channels with a hit (>30K):              ", rate(sum(r['max_views'] > 30000 for r in N), len(N)))
        print("  new channels struggling (no hit, median<1K): ", rate(sum(r['max_views'] <= 30000 and r['median_views'] < 1000 for r in N), len(N)))
        print("  new channels 30+ days old with a hit:        ", rate(sum(r['max_views'] > 30000 for r in N30), len(N30)))
        print("  new channels with 1,000+ subs:               ", rate(sum((r['subs'] or 0) >= 1000 for r in N), len(N)))
        print("  median of new channels' best video:          ", f"{statistics.median([r['max_views'] for r in N]) if N else 0:,.0f}")
if __name__ == "__main__":
    {"search": search, "scrape": scrape, "analyze": analyze}[sys.argv[1]]()
