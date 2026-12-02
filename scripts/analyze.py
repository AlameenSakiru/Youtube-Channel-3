"""Steps 3-7 analysis. Reads data/processed/*.csv, writes research/tables/*.csv and research/tables/summary.md"""
import os, sys, csv, re, json, math, statistics, collections
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
P = os.path.join(ROOT, "data/processed"); T = os.path.join(ROOT, "research/tables")
sys.path.insert(0, os.path.dirname(__file__))
from keywords import NICHES, EXCLUDED_FINAL

SIX_MO = 182.6; NEW_DAYS = 92
def rd(name):
    with open(os.path.join(P, name)) as f: return list(csv.DictReader(f))
def num(x):
    try: return float(x)
    except (TypeError, ValueError): return None
def wilson(k, n, z=1.96):
    if n == 0: return (0, 0)
    p = k / n; d = 1 + z*z/n; c = p + z*z/(2*n); h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))
    return ((c - h)/d, (c + h)/d)
def med(xs):
    xs = [x for x in xs if x is not None]
    return statistics.median(xs) if xs else None
def q(xs, p):
    xs = sorted(x for x in xs if x is not None)
    if not xs: return None
    k = (len(xs)-1)*p; f = math.floor(k); c = math.ceil(k)
    return xs[f] + (xs[c]-xs[f])*(k-f)
def wcsv(name, rows, fields=None):
    if not rows: return
    fields = fields or list(rows[0].keys())
    with open(os.path.join(T, name), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore"); w.writeheader(); w.writerows(rows)
def md_table(rows, fields, fmt=None):
    fmt = fmt or {}
    out = ["| " + " | ".join(fields) + " |", "|" + "|".join("---" for _ in fields) + "|"]
    for r in rows:
        out.append("| " + " | ".join(fmt.get(k, lambda v: "" if v is None else str(v))(r.get(k)) for k in fields) + " |")
    return "\n".join(out)
pct = lambda v: "" if v is None else f"{100*v:.0f}%"
pct1 = lambda v: "" if v is None else f"{100*v:.1f}%"
f2 = lambda v: "" if v is None else f"{v:.2f}"
f0 = lambda v: "" if v is None else f"{v:,.0f}"

def base_selection(S):
    """Re-create the first-pass channel selection (same rule for every niche): top 20 channels with an 8+ min video
    from the views-sorted pages (by appearances, then best rank) + top 12 from the relevance/past-month pages."""
    per = collections.defaultdict(lambda: {"views": collections.OrderedDict(), "rel": collections.OrderedDict()})
    for r in S:
        b = "rel" if r["variant"] == "rel_month" else "views"
        L = num(r["length_sec"]) or 0; od = per[r["niche"]][b]; cid = r["channel_id"]
        if not cid: continue
        prev = od.get(cid, (0, 999, 0)); od[cid] = (max(prev[0], 1 if L >= 480 else 0), min(prev[1], int(r["rank"])), prev[2] + 1)
    sel = {}
    for n in NICHES:
        out = set()
        for b, cap in (("views", 20), ("rel", 12)):
            k = 0
            for cid, sc in sorted(per[n][b].items(), key=lambda kv: (-kv[1][0], -kv[1][2], kv[1][1])):
                if k >= cap: break
                if sc[0] == 0: continue
                out.add(cid); k += 1
        sel[n] = out
    return sel

DEEP = ["great_lakes", "canada_places", "maritime_ships", "rivers_lakes_oceans", "railroads", "old_trades_machines", "roads_infrastructure",
        "us_places", "uk_aus_places", "world_geography", "engineering", "industry_mining", "sleep_history", "disasters", "ghost_towns_abandoned"]

def main():
    S = rd("search_results.csv"); C = rd("channels.csv"); V = rd("videos.csv")
    # ---- niche membership from search pages
    mem = collections.defaultdict(set); via = collections.defaultdict(lambda: collections.defaultdict(set))
    for r in S:
        mem[r["channel_id"]].add(r["niche"]); via[r["channel_id"]][r["niche"]].add(r["variant"])
    vids = collections.defaultdict(list)
    for v in V:
        v["views"] = num(v["views"]); v["age"] = num(v["age_days_mid"]); v["len"] = num(v["length_sec"])
        vids[v["channel_id"]].append(v)
    EN = re.compile(r"\b(the|of|and|in|to|is|why|how|what|was|this|that|it|you|for|with|from|on|inside|after|before|where|who|they|their|its)\b", re.I)
    FOREIGN = re.compile(r"\b(de|la|el|los|las|que|en|del|por|para|una|le|les|des|et|du|une|est|um|uma|não|com|der|die|und|das|ist|mit|ein|eine)\b", re.I)
    def non_latin(t):
        letters = [ch_ for ch_ in t if ch_.isalpha()]
        return bool(letters) and sum(1 for ch_ in letters if ord(ch_) > 0x024F) / len(letters) > 0.3
    def is_english(tl):
        if not tl: return False
        if sum(non_latin(t) for t in tl) / len(tl) >= 0.4: return False
        en = sum(len(EN.findall(t)) for t in tl); fo = sum(len(FOREIGN.findall(t)) for t in tl)
        return not (fo > en and fo >= 3)
    ch = {}; non_en = 0
    for c in C:
        cid = c["channel_id"]
        c["subs"] = num(c["subs"]); c["tv"] = num(c["total_views_about"]); c["age"] = num(c["channel_age_est_days"])
        c["jage"] = num(c["joined_age_days"]); c["vids"] = vids[cid]; c["niches_all"] = mem[cid]
        tl = [v["title"] or "" for v in c["vids"]]
        KIDS = re.compile(r"\b(hindi|cartoon|cartoons|toon|kids|nursery|rhymes|urdu|bangla|story for kids|moral story)\b", re.I)
        c["english"] = is_english(tl) and not (tl and sum(bool(KIDS.search(t)) for t in tl) / len(tl) >= 0.3)
        if not c["english"]:
            non_en += 1; continue
        vs = c["vids"]
        recent_long = [v for v in vs if v["age"] is not None and v["age"] <= SIX_MO and (v["len"] or 0) > 480]
        c["n_recent_long"] = len(recent_long)
        c["best_recent"] = max([v["views"] or 0 for v in vs if v["age"] is not None and v["age"] <= SIX_MO] or [0])
        c["hit50_6mo"] = c["best_recent"] >= 50000
        c["max_views"] = max([v["views"] or 0 for v in vs] or [0])
        c["median_views"] = med([v["views"] for v in vs])
        # new channel: first long-form upload <= ~3 months ago (all long videos visible), or joined <= 92 days ago
        hdr = num(c["videos_total_header"])
        c["repurposed"] = False
        if c["jage"] is not None and c["jage"] <= NEW_DAYS:
            c["is_new"] = True
        elif c["age"] is not None and c["age"] <= NEW_DAYS and hdr is not None and hdr <= 100 and (c["subs"] or 0) < 1000000:
            c["is_new"] = True; c["repurposed"] = c["jage"] is not None and c["jage"] > 365   # old account, recent first long upload
        else:
            c["is_new"] = False
        c["age_best"] = c["age"] if c["age"] is not None else (c["jage"] if c["jage"] is not None and c["jage"] <= NEW_DAYS else None)
        ch[cid] = c
    summary = []
    # ================= STEP 2 sample description
    pages = len(set((r["niche"], r["keyword"], r["variant"]) for r in S)); kws = len(set((r["niche"], r["keyword"]) for r in S))
    summary.append(f"## Sample\n\n- Search/topic pages read: **{pages}** ({kws} keywords x 3 views)\n- Result rows: {len(S):,}; unique videos {len(set(r['video_id'] for r in S)):,}; unique channels seen {len(set(r['channel_id'] for r in S)):,}\n- Channels measured in depth (header + latest 30 long videos + about page): **{len(C):,}**; videos recorded: **{len(V):,}**\n- Excluded as non-English, kids/cartoon, or no long videos listed (target audience is US/CA/UK/AU): {non_en}; English channels analysed: **{len(ch):,}**\n")
    # ================= STEP 3 breakouts by niche
    base = base_selection(S)
    def stats(members):
        small = [c for c in members if c["subs"] is not None and c["subs"] < 20000 and c["n_recent_long"] >= 3]
        hits = [c for c in small if c["hit50_6mo"]]
        lo, hi = wilson(len(hits), len(small))
        return small, hits, lo, hi
    rows3 = []
    for n in NICHES:
        members = [ch[c] for c in base[n] if c in ch]
        small, hits, lo, hi = stats(members)
        sr = [r for r in S if r["niche"] == n and r["variant"] in ("views_year", "views_month") and (num(r["length_sec"]) or 0) > 480]
        known = [r for r in sr if r["channel_id"] in ch and ch[r["channel_id"]]["subs"] is not None]
        rows3.append({"niche": n, "excluded_by_user": n in EXCLUDED_FINAL, "channels_in_base_sample": len(members),
            "small_active": len(small), "small_with_50k": len(hits), "breakout_share": (len(hits)/len(small)) if small else None,
            "ci95_low": lo, "ci95_high": hi,
            "toplist_long_videos_known": len(known), "toplist_coverage": len(known)/len(sr) if sr else None,
            "toplist_share_small_channels": (sum(1 for r in known if ch[r["channel_id"]]["subs"] < 20000) / len(known)) if known else None,
            "toplist_share_new_channels": (sum(1 for r in known if ch[r["channel_id"]]["is_new"]) / len(known)) if known else None,
            "toplist_share_100k_plus": (sum(1 for r in known if ch[r["channel_id"]]["subs"] >= 100000) / len(known)) if known else None,
            "small_sample": len(small) < 10})
    rows3.sort(key=lambda r: (r["toplist_share_small_channels"] is None, -(r["toplist_share_small_channels"] or 0)))
    wcsv("step3a_breakouts_by_niche_base_sample.csv", rows3)
    summary.append("## Step 3A - All 30 niches, identical first-pass sample. Small = <20K subs with 3+ videos >8 min in last ~6 months; hit = a 50K+ video in that window. 'Top-list share' = share of the 8+ min videos on the niche's views-sorted pages (past year + past month) made by channels of that kind. Sorted by top-list share of small channels.\n\n" + md_table(rows3,
        ["niche", "small_active", "small_with_50k", "breakout_share", "ci95_low", "ci95_high", "toplist_long_videos_known", "toplist_share_small_channels", "toplist_share_new_channels", "toplist_share_100k_plus", "small_sample"],
        {"breakout_share": pct, "ci95_low": pct, "ci95_high": pct, "toplist_share_small_channels": pct, "toplist_share_new_channels": pct, "toplist_share_100k_plus": pct}) + "\n")
    rows3b = []
    for n in DEEP:
        members = [c for c in ch.values() if "rel_month" in via[c["channel_id"]][n]]
        small, hits, lo, hi = stats(members)
        hits100 = [c for c in small if c["best_recent"] >= 100000]
        rows3b.append({"niche": n, "channels_from_relevance_pages": len(members), "small_active": len(small), "small_with_50k": len(hits),
                       "breakout_share": (len(hits)/len(small)) if small else None, "ci95_low": lo, "ci95_high": hi,
                       "small_with_100k": len(hits100), "share_100k": (len(hits100)/len(small)) if small else None})
    rows3b.sort(key=lambda r: -(r["breakout_share"] or 0))
    wcsv("step3b_breakouts_deep_lanes_relevance.csv", rows3b)
    summary.append("## Step 3B - 15 deep lanes: every measured channel that appeared on the lane's RELEVANCE / past-month pages (less winner-biased than views-sorted pages)\n\n" + md_table(rows3b,
        ["niche", "channels_from_relevance_pages", "small_active", "small_with_50k", "breakout_share", "ci95_low", "ci95_high", "small_with_100k", "share_100k"],
        {"breakout_share": pct, "ci95_low": pct, "ci95_high": pct, "share_100k": pct}) + "\n")
    # ================= STEP 4 young channels with hits
    rows4 = []
    for c in ch.values():
        if not c["is_new"] or c["max_views"] < 50000: continue
        top = sorted(c["vids"], key=lambda v: -(v["views"] or 0))[:3]
        rows4.append({"channel": c["name"], "url": c["url"], "niches": "|".join(sorted(c["niches_all"])), "repurposed_account": c["repurposed"],
            "first_long_upload_age_days_est": c["age"], "joined_date": c["joined_date"], "long_videos": len(c["vids"]),
            "subs": c["subs"], "total_views": c["tv"], "max_views": c["max_views"],
            **{f"top{i+1}": (f"{t['title']} | {int(t['views']):,} views | {t['url']}" if i < len(top) else "") for i, t in enumerate(top)}})
    rows4.sort(key=lambda r: -r["max_views"])
    # ---- 14-day / 3-month feasibility among ALL new channels measured (assumed average view = 30% / 45% of length)
    feas = []
    for c in ch.values():
        if not c["is_new"] or not c["vids"]: continue
        wh = lambda share, cap=900: sum((v["views"] or 0) * min((v["len"] or 0) * share, cap) for v in c["vids"]) / 3600
        feas.append({"channel": c["name"], "url": c["url"], "niches": "|".join(sorted(c["niches_all"])), "age_days_est": c["age_best"],
                     "joined_date": c["joined_date"], "long_videos": len(c["vids"]), "subs": c["subs"], "total_views": c["tv"],
                     "est_watch_hours_at_30pct": round(wh(0.30)), "est_watch_hours_at_45pct": round(wh(0.45, 1800)),
                     "subs_ge_1000": (c["subs"] or 0) >= 1000, "hours_ge_4000_at_30pct": wh(0.30) >= 4000,
                     "both_at_30pct": (c["subs"] or 0) >= 1000 and wh(0.30) >= 4000, "hours_ge_8000_at_30pct": wh(0.30) >= 8000})
    feas.sort(key=lambda r: -r["est_watch_hours_at_30pct"])
    wcsv("step4b_new_channel_feasibility.csv", feas)
    nf = len(feas)
    yng = [r for r in feas if r["age_days_est"] is not None and r["age_days_est"] <= 31]
    summary.append(f"## Step 4b - Did new channels reach YPP? ({nf} channels under ~3 months; watch hours ESTIMATED as views x min(30% of length, 15 min) - an assumption, not measured; optimistic column = min(45%, 30 min))\n\n"
        f"- 1,000+ subs: {sum(r['subs_ge_1000'] for r in feas)} of {nf}\n- 4,000+ est. hours (30%): {sum(r['hours_ge_4000_at_30pct'] for r in feas)} of {nf}\n"
        f"- Both (likely YPP-eligible already): {sum(r['both_at_30pct'] for r in feas)} of {nf}\n- 8,000+ est. hours: {sum(r['hours_ge_8000_at_30pct'] for r in feas)} of {nf}\n"
        f"- Of channels whose first long video is <= ~1 month old: {len(yng)}, of which both thresholds: {sum(r['both_at_30pct'] for r in yng)}\n\n"
        + md_table(feas[:40], ["channel", "niches", "age_days_est", "long_videos", "subs", "total_views", "est_watch_hours_at_30pct", "est_watch_hours_at_45pct", "both_at_30pct"], {"subs": f0, "total_views": f0, "est_watch_hours_at_30pct": f0, "est_watch_hours_at_45pct": f0}) + "\n")
    wcsv("step4_young_channels_with_hits.csv", rows4, ["channel","url","niches","repurposed_account","first_long_upload_age_days_est","joined_date","long_videos","subs","total_views","max_views","top1","top2","top3"])
    summary.append(f"## Step 4 - Channels under ~3 months old with a 50K+ video: {len(rows4)} found ({sum(1 for r in rows4 if r['max_views']>=100000)} with 100K+)\n\n" + md_table(rows4[:60],
        ["channel", "niches", "first_long_upload_age_days_est", "joined_date", "long_videos", "subs", "total_views", "max_views", "top1"], {"subs": f0, "total_views": f0, "max_views": f0}) + "\n")
    # ================= STEP 5 subscribers per 100 views
    rows5 = []
    for n in NICHES:
        mem_c = [c for c in ch.values() if n in c["niches_all"] and c["subs"] and c["tv"] and c["tv"] >= 20000]
        r_all = [100*c["subs"]/c["tv"] for c in mem_c]
        r_small = [100*c["subs"]/c["tv"] for c in mem_c if c["subs"] < 100000]
        r_new = [100*c["subs"]/c["tv"] for c in mem_c if c["is_new"]]
        rows5.append({"niche": n, "n": len(r_all), "median_subs_per_100_views": med(r_all), "p25": q(r_all, .25), "p75": q(r_all, .75),
                      "n_small_lt100k": len(r_small), "median_small": med(r_small), "n_new": len(r_new), "median_new": med(r_new),
                      "views_per_1000_subs_at_median_new": (1000/ (med(r_new)/100)) if med(r_new) else None})
    rows5.sort(key=lambda r: -(r["median_subs_per_100_views"] or 0))
    wcsv("step5_subs_per_100_views.csv", rows5)
    summary.append("## Step 5 - Subscribers per 100 views (subs / total channel views x 100; channels with 20K+ total views)\n\n" + md_table(rows5,
        ["niche", "n", "median_subs_per_100_views", "p25", "p75", "n_small_lt100k", "median_small", "n_new", "median_new", "views_per_1000_subs_at_median_new"],
        {"median_subs_per_100_views": f2, "p25": f2, "p75": f2, "median_small": f2, "median_new": f2, "views_per_1000_subs_at_median_new": f0}) + "\n")
    # ================= STEP 6 lane crowding (new channels)
    rows6 = []
    for n in NICHES:
        new = [c for c in ch.values() if n in c["niches_all"] and c["is_new"] and len(c["vids"]) <= 30 and c["vids"]]
        hit = [c for c in new if c["max_views"] > 30000]
        strug = [c for c in new if c["max_views"] <= 30000 and (c["median_views"] or 0) < 1000]
        mid = len(new) - len(hit) - len(strug)
        rows6.append({"niche": n, "new_channels": len(new), "with_hit_30k": len(hit), "struggling": len(strug), "in_between": mid,
                      "hit_share": len(hit)/len(new) if new else None, "struggling_share": len(strug)/len(new) if new else None,
                      "new_via_relevance": sum(1 for c in new if "rel_month" in via[c["channel_id"]][n])})
    rows6.sort(key=lambda r: -(r["new_channels"]))
    wcsv("step6_lane_crowding.csv", rows6)
    summary.append("## Step 6 - New channels (<~3 months, <=30 long videos): hit = a video >30K views; struggling = no hit and median < 1,000 views\n\n" + md_table(rows6,
        ["niche", "new_channels", "with_hit_30k", "struggling", "in_between", "hit_share", "struggling_share", "new_via_relevance"], {"hit_share": pct, "struggling_share": pct}) + "\n")
    json.dump({"generated": True}, open(os.path.join(T, "_ok.json"), "w"))
    open(os.path.join(T, "summary.md"), "w").write("\n".join(summary))
    print("\n".join(summary)[:20000])

if __name__ == "__main__":
    main()
