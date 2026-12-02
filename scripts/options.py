"""Pool metrics for the three candidate options (channels de-duplicated across their niches)."""
import os, sys, csv, collections, statistics, json
sys.path.insert(0, os.path.dirname(__file__))
from analyze import rd, num, wilson, med, q, wcsv, md_table, pct, T, f0, f2
OPTIONS = {
 "2b Naval + military history": ["maritime_ships", "military_history"],
 "1 North American places (US + Canada + Great Lakes)": ["us_places", "canada_places", "great_lakes"],
 "2 Maritime & naval history": ["maritime_ships"],
 "3 Water & wild places (rivers, lakes, coasts, remote regions)": ["rivers_lakes_oceans", "world_geography"],
 "(compare) Railroads + old machines": ["railroads", "old_trades_machines"],
 "(compare) Sleep history": ["sleep_history"],
 "(compare) Engineering / megaprojects": ["engineering", "roads_infrastructure"],
}
S = rd("search_results.csv"); C = {c["channel_id"]: c for c in rd("channels.csv")}
V = collections.defaultdict(list)
for v in rd("videos.csv"): V[v["channel_id"]].append(v)
rel = collections.defaultdict(set); anyn = collections.defaultdict(set)
for r in S:
    anyn[r["niche"]].add(r["channel_id"])
    if r["variant"] == "rel_month": rel[r["niche"]].add(r["channel_id"])
def chinfo(cid):
    c = C[cid]; vs = V[cid]
    subs = num(c["subs"]); tv = num(c["total_views_about"]); age = num(c["channel_age_est_days"]); j = num(c["joined_age_days"]); hdr = num(c["videos_total_header"])
    new = (j is not None and j <= 92) or (age is not None and age <= 92 and hdr is not None and hdr <= 100 and (subs or 0) < 1e6)
    rec = [v for v in vs if num(v["age_days_mid"]) is not None and num(v["age_days_mid"]) <= 182.6]
    nlong = sum(1 for v in rec if (num(v["length_sec"]) or 0) > 480)
    best = max([num(v["views"]) or 0 for v in rec] or [0]); mx = max([num(v["views"]) or 0 for v in vs] or [0])
    medv = statistics.median([num(v["views"]) or 0 for v in vs]) if vs else 0
    return dict(subs=subs, tv=tv, new=new, nlong=nlong, best=best, mx=mx, med=medv, n=len(vs), age=age if age is not None else j)
rows = []
for name, ns in OPTIONS.items():
    rset = set().union(*(rel[n] for n in ns)) & set(C); aset = set().union(*(anyn[n] for n in ns)) & set(C)
    R = [chinfo(c) for c in rset]; A = [chinfo(c) for c in aset]
    small = [x for x in R if x["subs"] is not None and x["subs"] < 20000 and x["nlong"] >= 3]
    hits = [x for x in small if x["best"] >= 50000]; lo, hi = wilson(len(hits), len(small))
    new = [x for x in R if x["new"] and 0 < x["n"] <= 30]
    new30 = [x for x in new if x["age"] is not None and x["age"] >= 30]
    nh = [x for x in new30 if x["mx"] > 30000]; ns_ = [x for x in new30 if x["mx"] <= 30000 and x["med"] < 1000]
    conv = [100 * x["subs"] / x["tv"] for x in A if x["subs"] and x["tv"] and x["tv"] >= 20000 and x["subs"] < 100000]
    rows.append({"option": name, "relevance_channels": len(R), "small_active": len(small), "small_hit_50k": len(hits),
                 "breakout_share": len(hits)/len(small) if small else None, "ci_low": lo, "ci_high": hi,
                 "new_30d_plus": len(new30), "new30_hit_share": len(nh)/len(new30) if new30 else None,
                 "new30_struggling_share": len(ns_)/len(new30) if new30 else None,
                 "subs_per_100_views_median_lt100k": med(conv), "n_conv": len(conv),
                 "views_for_1000_subs": 1000 / (med(conv) / 100) if conv else None})
wcsv("step9_option_scoreboard.csv", rows)
txt = "## Step 9 - Option scoreboard (pooled, channels de-duplicated)\n\n" + md_table(rows, ["option", "relevance_channels", "small_active", "small_hit_50k", "breakout_share", "ci_low", "ci_high", "new_30d_plus", "new30_hit_share", "new30_struggling_share", "subs_per_100_views_median_lt100k", "n_conv", "views_for_1000_subs"],
    {"breakout_share": pct, "ci_low": pct, "ci_high": pct, "new30_hit_share": pct, "new30_struggling_share": pct, "subs_per_100_views_median_lt100k": f2, "views_for_1000_subs": f0})
open(os.path.join(T, "step9_options.md"), "w").write(txt); print(txt)
