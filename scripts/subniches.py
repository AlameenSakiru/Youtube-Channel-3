"""Group niche channels into sub-niches by their own titles and compare growth across snapshots."""
import os, sys, json, glob, re, csv, datetime, statistics, collections
sys.path.insert(0, os.path.dirname(__file__))
from yt_common import parse_count
from titles import US, CA
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
A, B, C = sys.argv[1], sys.argv[2], sys.argv[3]   # e.g. channels channels_2026-12-05 channels_2026-12-11
def load(folder):
    return {os.path.basename(f)[:-5]: json.load(open(f)) for f in glob.glob(os.path.join(ROOT, "data/raw", folder, "*.json"))}
s0, s1, s2 = load(A), load(B), load(C)
OFF = {"Crime of slaves", "Northern Crimes", "RocaNews", "PBS America", "American Experience | PBS", "Peter Santenello", "Psalms Hour", "USAWatchDog Files",
       "Chopsticks and Trains", "321 MPH", "Piston TV", "Harrison Faulkner", "Hayes Wild", "wildanimalslegends", "Cuong Nguyen", "Medieval Mind Revealed",
       "California Reports", "More Mansa", "DONNIE LAWS Appalachia", "Ruin Road", "Northern Scavenger", "IT'S HISTORY", "From Here to There", "Destination Adventure"}
RX = collections.OrderedDict([
 ("Great Lakes", re.compile(r"\b(great lakes?|lake (superior|michigan|huron|erie|ontario)|edmund fitzgerald|mackinac)\b", re.I)),
 ("Naval / ships", re.compile(r"\b(navy|naval|uss|hms|battleships?|carriers?|destroyers?|submarines?|warships?|shipwrecks?|ships?|lighthouses?)\b", re.I)),
 ("'Living in [place]' travel films", re.compile(r"^\W*(real )?life in\b|\bliving (in|on)\b|\bhow people live\b", re.I)),
 ("Canada places", re.compile(r"\b(canada|canadian|canadians|" + CA + r"|toronto|vancouver|edmonton|calgary|montreal|winnipeg|ottawa|victoria|surrey|halifax|regina|saskatoon)\b", re.I)),
 ("Appalachia / folklore", re.compile(r"\b(appalachia\w*|ozarks?|clan|bloodline|legend|creature|dogman|wendigo|haunted|demonic)\b", re.I)),
 ("'Real reason' history & geopolitics", re.compile(r"\breal reason\b|\bnever (tried|became|conquered)\b|\bwhy (did|didn.t)\b", re.I)),
])
THRESH = {"Great Lakes": .3, "Naval / ships": .3, "'Living in [place]' travel films": .3, "Canada places": .4, "Appalachia / folklore": .3, "'Real reason' history & geopolitics": .3}
def group(rec):
    tl = [v["title"] or "" for v in rec.get("videos", [])]
    if not tl: return None
    for g, rx in RX.items():
        if sum(bool(rx.search(t)) for t in tl) / len(tl) >= THRESH[g]: return g
    return "US places & regions (geography, towns, 'why/hiding')"
def T(r): return datetime.datetime.fromisoformat(r["fetched_utc"])
rows = []
for cid, r2 in s2.items():
    if cid not in s1 or cid not in s0: continue
    r0, r1 = s0[cid], s1[cid]
    name = (r2.get("name") or "").strip()
    if name in OFF: continue
    g = group(r1)
    if g is None: continue
    tv = [r.get("total_views") for r in (r0, r1, r2)]
    if None in tv: continue
    h01 = (T(r1) - T(r0)).total_seconds() / 3600; h12 = (T(r2) - T(r1)).total_seconds() / 3600
    sub = [parse_count(r.get("subs_text") or r.get("about_subs_text")) for r in (r0, r1, r2)]
    new_uploads = len({v["video_id"] for v in r2.get("videos", [])} - {v["video_id"] for v in r1.get("videos", [])})
    joined = r2.get("joined_date") or ""
    rows.append({"group": g, "channel": name, "url": f"https://www.youtube.com/channel/{cid}", "joined": joined, "young": joined >= "2026-01-01",
                 "subs_dec2": sub[0], "subs_dec5": sub[1], "subs_now": sub[2], "views_now": tv[2],
                 "per_day_dec2_5": round((tv[1] - tv[0]) / h01 * 24) if h01 else None, "per_day_dec5_now": round((tv[2] - tv[1]) / h12 * 24) if h12 else None,
                 "gain_dec2_now": tv[2] - tv[0], "uploads_since_dec5": new_uploads})
out = os.path.join(ROOT, "research/tables", f"subniche_growth_{C.replace('channels_', '')}.csv")
with open(out, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print(f"{len(rows)} on-topic channels; file {out}\n")
print(f"{'sub-niche':52} {'all':>4} {'2026':>5} | 2026 channels, views/day Dec5->now: {'>=10K':>6} {'1-10K':>6} {'<100':>5} {'median':>7} | median all")
for g in list(RX) + ["US places & regions (geography, towns, 'why/hiding')"]:
    R = [r for r in rows if r["group"] == g]; Y = [r for r in R if r["young"]]
    if not R: continue
    yv = [r["per_day_dec5_now"] for r in Y]
    print(f"{g[:52]:52} {len(R):>4} {len(Y):>5} | {'':36}{sum(v >= 10000 for v in yv):>6} {sum(1000 <= v < 10000 for v in yv):>6} {sum(v < 100 for v in yv):>5} {statistics.median(yv) if yv else 0:>7,.0f} | {statistics.median(r['per_day_dec5_now'] for r in R):,.0f}")
