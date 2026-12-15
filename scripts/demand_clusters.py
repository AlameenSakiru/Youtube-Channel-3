import json, re, statistics, csv, sys
V = json.load(open("research/demand_2026-12-15/canada_videos.json"))
S = json.load(open("research/demand_2026-12-15/channel_sizes.json"))
TH = {
 "Remote / isolated towns": r"isolated|remote|nearest road|end of the road|no road|fly-in|middle of nowhere|cut off|only (reach|accessible)",
 "Living in / how people live": r"\bliving in\b|how people live|\blife in\b|real life|daily life|day in the life",
 "Winter / cold / snow / storms": r"winter|snow|\bice\b|icy|cold|frozen|blizzard|storm|freez|−\d|-\d\d°|°c",
 "North / Arctic": r"arctic|nunavut|yukon|northwest territories|\bnorth(ern)?\b|inuit|polar|klondike|dawson|churchill",
 "Town lists (N towns…)": r"\b\d{1,2}\b[^|]{0,40}\btowns?\b|towns you|towns where|towns that",
 "Ghost / abandoned / forgotten": r"ghost|abandon|forgotten|vanish|\blost\b|left behind|dying",
 "Why / real reason / explained": r"^\W*why\b|real reason|explained|^\W*how\b",
 "Mystery / hidden / secret": r"myster|hiding|hidden|secret|strange|nobody|shouldn.t exist|impossible",
 "Engineering / infrastructure": r"build|built|bridge|tunnel|megaproject|railway|railroad|highway|\broad\b|project|dam\b|pipeline|construction",
 "History (dated / war / century)": r"\b1[0-9]{3}\b|history|historic|\bwar\b|century|empire|colonial",
 "Great Lakes / water": r"great lakes?|lake (superior|michigan|huron|erie|ontario)|shipwreck|freighter",
 "Economy / politics / news": r"econom|dollar|\boil\b|tariff|51st|trade|housing|carney|trudeau|politic|government|referendum|crash|deal",
 "Moving / retiring / money towns": r"moving to|retire|\brich\b|snob|cheap|afford|expensive|millionaire",
 "Wildlife / outdoors": r"\bbear|moose|wolf|wolves|boar|whale|caribou|hunt|fishing|camping|backpacking",
}
TH = {k: re.compile(v, re.I) for k, v in TH.items()}
rows = []
for name, rx in TH.items():
    m = [v for v in V if rx.search(v["title"] or "")]
    if not m: continue
    vpd = [v["views_per_day"] for v in m]
    known = [v for v in m if v.get("channel_id") in S and S[v["channel_id"]]["subs"] is not None]
    small = [v for v in known if S[v["channel_id"]]["subs"] < 50000]
    best_small = sorted(small, key=lambda v: -v["views_per_day"])[:3]
    rows.append({"theme": name, "videos": len(m), "median_vpd": statistics.median(vpd), "p75_vpd": sorted(vpd)[int(len(vpd)*0.75)],
                 "total_vpd": sum(vpd), "known_size": len(known), "small_lt50k": len(small),
                 "small_share_of_vpd": (sum(v["views_per_day"] for v in small) / sum(v["views_per_day"] for v in known)) if known else None,
                 "best_small": " || ".join(f"{v['title'][:70]} ({S[v['channel_id']]['name']}, {S[v['channel_id']]['subs']:,} subs, {v['views']:,} views, {v['published_text']})" for v in best_small)})
rows.sort(key=lambda r: -r["median_vpd"])
with open("research/demand_2026-12-15/theme_clusters.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
for r in rows:
    ss = "" if r["small_share_of_vpd"] is None else f"{100*r['small_share_of_vpd']:.0f}%"
    print(f"{r['theme']:34} n={r['videos']:>3} median {r['median_vpd']:>7,.0f}/d  p75 {r['p75_vpd']:>8,.0f}/d  total {r['total_vpd']:>9,.0f}/d | small(<50K) {r['small_lt50k']:>2}/{r['known_size']:<3} share {ss:>4}")
    print("      ", r["best_small"][:330])
