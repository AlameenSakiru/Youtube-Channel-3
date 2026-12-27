"""Every family of Canada video through the same test. Only relevance-sorted searches (this month), so failures are included. Unit = channel."""
import json, re, collections, statistics as st
import format_result as F
V = {}
for f in ("search_rel.json", "format_rel.json"):
    for R in json.load(open(f)).values():
        for r in R or []: V.setdefault(r["video_id"], r)
X = [r for r in V.values() if F.ok(r) or (F.CA.search(r["title"] or "") and re.search(r"weather|forecast|winter|snow|storm|vortex|el ni", r["title"], re.I) and not re.search(r"\b(news|cbc|ctv|global|city ?news|weather network|government|podcast)\b", r["channel_name"] or "", re.I) and (r.get("length_sec") or 0) >= 240 and (r.get("age_days_lower") or 0) >= 1)]
FAM = [("Weather and winter outlooks", r"weather|forecast|winter (is|just|could|was|won|belongs|hasn|might|will|forecast)|snow ?storm|polar vortex|el ni|blizzard|arctic (air|blast)|cold snap|january|christmas (week|forecast)"),
 ("Hidden geology: lakes, craters, drained, beneath", r"beneath|under(neath|ground|water)?\b|drained|buried|crater|volcan|geolog|bottom of|sank|sinkhole|fault|seafloor|hidden (mountain|cave|gorge|lake|river)|ancient|hudson bay|niagara|great lakes|lake superior|earthquake|escarpment|glacier|ice age"),
 ("Roads, bridges, trains, ports", F.ROAD.pattern),
 ("Megaprojects and industry", r"mega|billion|built|build|engineer|mine\b|mining|oil ?sands|refiner|nuclear|reactor|factory|shipyard|technology|breakthrough|invent"),
 ("Wildlife", r"wolf|wolves|bear|moose|caribou|cougar|orca|salmon|bison|wildlife|animal|beaver|coyote|geese|elk|whale|seal|species|predator|horses"),
 ("Town and place lists", r"^(top )?\d+ |most (isolated|dangerous|hated|beautiful|remote)|weirdest|best (small )?towns"),
 ("Living there, remote life", r"living in|life in|how people (live|survive)|remote|isolated|off.?grid|nobody (wants to )?lives?|why (no one|nobody)|empty|population"),
 ("History, abandoned, what happened to", r"history|forgotten|abandoned|ghost town|rise and fall|what happened|17\d\d|18\d\d|19\d\d|lost|vanished|disappear|old\b|before"),
 ("Military", r"navy|army|warship|submarine|fighter|gripen|f-35|soldier|military|defen[cs]e|arctic patrol")]
if __name__ == "__main__":
    print(len(X), "videos by independents about Canada, relevance-sorted"); rows = []
    for name, p in FAM:
        P = re.compile(p, re.I); G = collections.defaultdict(list)
        for r in X:
            if P.search(r["title"]): G[r["channel_name"]].append(r["views"] or 0)
        b = [max(v) for v in G.values()]; a = [x for v in G.values() for x in v]; m2 = [v for v in G.values() if len(v) >= 2]
        rows.append((sum(x >= 20000 for x in b) / len(b), name, len(b), sum(x >= 5000 for x in b) / len(b), int(st.median(b)), len(a), int(st.median(a)), sum(x >= 100000 for x in b)))
    for r in sorted(rows, reverse=True): print(f"{r[1]:50} {r[2]:4} channels | hit (20K+) {r[0]:4.0%} | 5K+ {r[3]:4.0%} | typical best {r[4]:>6,} | {r[5]:4} videos, typical {r[6]:>6,} | channels with 100K+: {r[7]}")
