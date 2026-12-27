"""Scores each channel on its long videos from the last 31 days: typical views, how often it hits, views a day, and growth since our earlier readings."""
import json, re, sys, os, statistics as st, datetime
sys.path.insert(0, "/home/user/Youtube-Channel-3/scripts")
from yt_common import parse_count
CA = re.compile(r"canad|british columbia|\bb\.?c\.?\b|alberta|calgary|edmonton|vancouver|prairie|manitoba|winnipeg|saskatch|regina|ontario|toronto|ottawa|qu[eé]bec|montr[eé]al|yukon|whitehorse|nunavut|northwest territor|newfoundland|labrador|nova scotia|halifax|new brunswick|maritime|hudson bay|great lakes|rockies|klondike|dempster|lake superior|okanagan|coquihalla|sudbury|hamilton|niagara", re.I)
OLD = json.load(open("earlier_snapshots.json"))
def load():
    ch = {}
    for f in ("now_known.json", "now_new.json"):
        if os.path.exists(f):
            for k, v in json.load(open(f)).items():
                if v.get("videos"): ch[v.get("handle") or k] = v
    return ch
def score(h, v):
    L = [x for x in v["videos"] if (x.get("length_sec") or 0) >= 180 and x.get("views") is not None and x.get("age_days_lower") is not None]
    rec = [x for x in L if x["age_days_lower"] <= 31]; ripe = [x for x in rec if x["age_days_lower"] >= 2]
    if not rec: return None
    vs = sorted(x["views"] for x in (ripe or rec)); subs = parse_count(v.get("subs_text")) or 0
    o = dict(handle=h, name=v["name"], subs=subs, total=parse_count(v.get("videos_text")) or len(L), first=max(x["age_days_lower"] for x in L), canada=sum(bool(CA.search(x["title"])) for x in rec) / len(rec),
             n=len(rec), ripe=len(ripe), median=int(st.median(vs)), best=max(vs), over5=sum(x >= 5000 for x in vs) / len(vs), over20=sum(x >= 20000 for x in vs) / len(vs), hits=sum(x >= 20000 for x in vs),
             month=sum(x["views"] for x in rec), length=int(st.median([x["length_sec"] for x in rec]) / 60 + .5), hours=int(sum(x["views"] * x["length_sec"] for x in rec) / 3600 * .35))
    old = OLD.get(h)
    if old:
        e = min(old, key=lambda s: s["src"]); d = (datetime.datetime(2026, 12, 27, 12) - datetime.datetime.fromisoformat(e["src"][:19] if len(e["src"]) > 10 else e["src"] + "T12:00:00")).total_seconds() / 86400
        o.update(since=round(d, 1), subs_then=e["subs"], subs_gain=subs - (e["subs"] or 0))
        now = {x["video_id"]: x["views"] for x in L}; o["gain_views"] = sum(max(0, (now[i] or 0) - (e["views"].get(i) or 0)) for i in now if i in e["views"] or True)
    return o
if __name__ == "__main__":
    R = [r for r in (score(h, v) for h, v in load().items()) if r and r["canada"] >= .4]
    json.dump(R, open("scores.json", "w"), indent=0)
    R.sort(key=lambda r: -r["median"]); print(len(R), "channels mostly about Canada, active in the last 31 days")
    print(f"{'channel':28}{'subs':>9}{'videos':>7}{'first':>7}{'in 31d':>7}{'typical':>9}{'best':>10}{'5K+':>6}{'20K+':>6}{'min':>5}{'~hours':>8}  growth since earlier reading")
    for r in R[:int(sys.argv[1]) if len(sys.argv) > 1 else 60]:
        g = f"+{r['subs_gain']:,} subs in {r['since']:.0f}d" if r.get("since") else ""
        print(f"{r['name'][:27]:28}{r['subs']:>9,}{r['total']:>7}{r['first']:>6.0f}d{r['n']:>7}{r['median']:>9,}{r['best']:>10,}{r['over5']:>6.0%}{r['over20']:>6.0%}{r['length']:>5}{r['hours']:>8,}  {g}")
