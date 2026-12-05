"""Select channels in the chosen niche: >=50% of their long-video titles name a North American place."""
import os, sys, csv, re, json, collections
sys.path.insert(0, os.path.dirname(__file__))
from titles import US, CA
NA = re.compile(r"\b(" + US + "|" + CA + r"|America|American|Americans|U\.S\.|USA|United States|Canada|Canadian|Great Lakes?|Lake (Superior|Michigan|Huron|Erie|Ontario)|Mississippi|Missouri|Appalachia\w*|Ozarks?|Yellowstone|Niagara|Chicago|Detroit|Toronto|Vancouver|Edmonton|Calgary|Montreal|Hudson Bay|Rockies|Rocky Mountains|Grand Canyon|Death Valley|Mojave|Hawaii\w*|Los Angeles|New York|Boston|Seattle|Florida|Texas|Alaska\w*|Yukon|Klondike|Mackinac|Duluth|Cleveland|Pittsburgh|Route 66|Smoky Mountains|Newfoundland|Labrador|Nunavut|Victoria|Winnipeg|Ottawa|Quebec)\b")
KIDS = re.compile(r"\b(hindi|cartoon|cartoons|toon|kids|nursery|rhymes|urdu|bangla)\b", re.I)
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
C = list(csv.DictReader(open(os.path.join(ROOT, "data/processed/channels.csv"))))
V = collections.defaultdict(list)
for v in csv.DictReader(open(os.path.join(ROOT, "data/processed/videos.csv"))): V[v["channel_id"]].append(v["title"] or "")
out = []
for c in C:
    tl = V[c["channel_id"]]
    if len(tl) < 3: continue
    if sum(bool(KIDS.search(t)) for t in tl) / len(tl) >= 0.3: continue
    share = sum(bool(NA.search(t)) for t in tl) / len(tl)
    if share >= 0.5:
        out.append({"channel_id": c["channel_id"], "name": c["name"], "na_share": round(share, 2), "subs": c["subs"]})
json.dump(out, open(os.path.join(ROOT, "data/processed/niche_channels.json"), "w"), indent=1)
print(len(out), "niche channels")
