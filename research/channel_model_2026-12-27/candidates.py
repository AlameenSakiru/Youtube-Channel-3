"""Independent channels with long English videos about Canada in this month's searches, not measured before. Politics, news, kids, money and foreign-language channels are left out."""
import json, re, collections, os, sys
CA = re.compile(r"canad|british columbia|\bb\.?c\.?\b|alberta|calgary|edmonton|vancouver|prairie|manitoba|winnipeg|saskatch|regina|ontario|toronto|ottawa|qu[eé]bec|montr[eé]al|yukon|whitehorse|nunavut|northwest territor|newfoundland|\blabrador\b(?!.*(kids|cartoon|police|sheriff))|nova scotia|halifax|new brunswick|maritime|hudson bay|great lakes|rockies|klondike|dempster|lake superior|okanagan|sudbury|niagara", re.I)
OFF = re.compile(r"\b(news|cbc|ctv|global|chek|city ?news|weather network|bbc|nbc|cnn|cbs|fox|abc|tvo|national post|globe and mail|government|cpac|sportsnet|tsn|nhl|parliament|radio-canada|noovo|tva|bloomberg|financial times|vox|ndtv|times|kids|cartoon|labrador|official|ministry|army|forces|university|national geographic|nfb|discovery|reuters|dw|aljazeera|firstpost|wion|podcast)\b", re.I)
POL = re.compile(r"trump|carney|poilievre|\bmodi\b|india|tariff|immigra|election|liberal|conservative|\bpoll\b|\bcpp\b|\boas\b|\btax|tfsa|rrsp|pension|refugee|separat|51st|police|murder|killer|crime|gang|shorts|asmr|prank|challenge|reaction|react to|hunting|fishing|trucker|truck driver|vlog|recipe|hockey|soccer|football", re.I)
V = {}
for f in ("search_views.json", "search_rel.json"):
    if os.path.exists(f):
        for q, R in json.load(open(f)).items():
            for r in R or []: V.setdefault(r["video_id"], r)
known = set(); C = collections.defaultdict(list)
for f in ("now_known.json",):
    for v in json.load(open(f)).values(): known.add((v.get("name") or "").strip())
for r in V.values():
    t = r["title"] or ""; n = (r["channel_name"] or "").strip()
    if (r.get("length_sec") or 0) < 240 or not CA.search(t) or OFF.search(n) or POL.search(t) or n in known: continue
    if sum(ord(c) > 0x2FF and not 0x2000 <= ord(c) <= 0x2BFF and ord(c) < 0x1F000 for c in t) > 2: continue
    if re.search(r"\b(el|la|los|las|de|que|por|como|una|para|les|des|une|und|der|die|das|il|di|che|não|você|são)\b", t.lower()) and not re.search(r"\b(the|why|how|is|in|of|to|a|and)\b", t.lower()): continue
    C[r["channel_id"]].append(r)
rank = sorted(C, key=lambda c: -max(r["views"] or 0 for r in C[c])); json.dump(rank, open("new_ids.json", "w"))
print(len(V), "videos;", len(rank), "new independent channels to read"); print("; ".join((C[c][0]["channel_name"] or "")[:26] for c in rank[:150]))
