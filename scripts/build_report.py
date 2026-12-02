"""Assemble REPORT.md from hand-written sections + measured tables (research/tables/*.csv)."""
import os, csv, json
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
T = os.path.join(ROOT, "research/tables"); D = os.path.join(ROOT, "research/drafts")
def rd(p):
    with open(p) as f: return list(csv.DictReader(f))
def fnum(x):
    try: return float(x)
    except (TypeError, ValueError): return None
def pct(x): v = fnum(x); return "" if v is None else f"{100*v:.0f}%"
def i0(x): v = fnum(x); return "" if v is None else f"{v:,.0f}"
def f2(x): v = fnum(x); return "" if v is None else f"{v:.2f}"
NICE = {"great_lakes": "Great Lakes", "us_places": "US places & regions", "canada_places": "Canada places", "uk_aus_places": "UK & Australia places",
        "world_geography": "World geography", "rivers_lakes_oceans": "Rivers, lakes & oceans", "maritime_ships": "Maritime & ships", "railroads": "Railroads",
        "roads_infrastructure": "Roads, bridges, dams, canals", "old_trades_machines": "Old trades & machines", "industry_mining": "Industry & mining",
        "engineering": "Engineering & megaprojects", "disasters": "Disasters", "nostalgia": "Nostalgia", "ghost_towns_abandoned": "Ghost towns & abandoned",
        "history_general": "General history", "ancient_archaeology": "Ancient & archaeology", "military_history": "Military history", "aviation": "Aviation",
        "science": "Science", "space": "Space", "nature_earth": "Nature & earth science", "mysteries": "Mysteries", "sleep_history": "History for sleep",
        "economics_geopolitics": "Economics & geopolitics", "food_history": "Food history", "architecture_cities": "Architecture & cities",
        "true_crime": "True crime (excluded)", "finance": "Finance (excluded)", "ai_tools": "AI tools (excluded)"}
def table(rows, cols):
    out = ["| " + " | ".join(h for h, _, _ in cols) + " |", "|" + "|".join("---" for _ in cols) + "|"]
    for r in rows: out.append("| " + " | ".join(f(r.get(k)).replace("|", "\\|").replace("\n", " ") for _, k, f in cols) + " |")
    return "\n".join(out)
ident = lambda x: "" if x is None else str(x)
nice = lambda x: NICE.get(x, x)
parts = []
P = parts.append

# ---------------------------------------------------------------- header + verdict
P(open(os.path.join(D, "head.md")).read())
P(open(os.path.join(D, "step1.md")).read())
# ---------------------------------------------------------------- step 2
P(open(os.path.join(D, "step2.md")).read())
# ---------------------------------------------------------------- step 3
r3 = rd(os.path.join(T, "step3a_breakouts_by_niche_base_sample.csv"))
for r in r3: r["ci"] = f"{pct(r['ci95_low'])}–{pct(r['ci95_high'])}" if r.get("small_active") not in ("0", None) else ""
P("## Step 3 — Where small channels break out\n\n"
  "**Definitions (from your brief):** a *small active* channel has fewer than 20,000 subscribers and at least 3 videos longer than 8 minutes in the last ~6 months. A *breakout* means it had a video with 50,000+ views in that window. Ages come from YouTube's \"3 weeks ago\"-style labels, so they are estimates.\n\n"
  "**3A — All 30 niches, same sampling rule everywhere.** Each niche gets the same first-pass sample: the top 20 channels from its views-sorted pages plus 12 from its relevance pages. The best crowding signal is the **top-list share**: of the 8+ minute videos on a niche's \"most viewed this year / this month\" pages, the share made by small channels versus 100K+ channels. *Sorted by top-list share of small channels.*\n\n")
P(table(r3, [("Niche", "niche", nice), ("Small active", "small_active", ident), ("…with a 50K+ video", "small_with_50k", ident),
             ("Breakout share", "breakout_share", pct), ("95% CI", "ci", ident), ("Top-list videos (n)", "toplist_long_videos_known", ident),
             ("Top-list share: small (<20K)", "toplist_share_small_channels", pct), ("Top-list share: new (<3 mo)", "toplist_share_new_channels", pct),
             ("Top-list share: 100K+ subs", "toplist_share_100k_plus", pct), ("Small sample (<10)?", "small_sample", lambda x: "yes" if x == "True" else "")]))
r3b = rd(os.path.join(T, "step3b_breakouts_deep_lanes_relevance.csv"))
for r in r3b: r["ci"] = f"{pct(r['ci95_low'])}–{pct(r['ci95_high'])}"
P("\n**3B — The 15 deepest-sampled lanes, measured the less biased way.** This counts every measured channel that appeared on the lane's *relevance-sorted, past-month* pages. Those pages show whoever uploaded recently, not just winners, and up to 30 extra such channels per lane were added. The views-sorted pages in 3A only show channels that already won, so 3A breakout shares are inflated. Treat 3B as the more realistic odds.\n\n")
P(table(r3b, [("Lane", "niche", nice), ("Channels found on relevance pages", "channels_from_relevance_pages", ident), ("Small active", "small_active", ident),
              ("…with a 50K+ video", "small_with_50k", ident), ("Breakout share", "breakout_share", pct),
              ("95% CI", "ci", ident), ("…with a 100K+ video", "small_with_100k", ident), ("100K share", "share_100k", pct)]))
P("\n\n" + open(os.path.join(D, "step3_read.md")).read())
# ---------------------------------------------------------------- step 4
NOTES = {"Punchmade": "excluded niche (true crime/mystery)", "Cold Case Unmasked": "excluded niche (true crime)", "Kush Finance": "excluded niche / off-topic (housework tips)",
         "Hadalogy": "disaster/tragedy (you asked to avoid)", "Piston TV": "plane crash (tragedy)", "The Merciless": "brutality theme ('off-putting' risk)",
         "The Concourse": "⚠ fabricated premise ('We Drained')", "Lie of the Land": "⚠ fabricated premise ('We Drained')", "Great Lakes Files": "⚠ top video uses 'We Drained' premise",
         "The Sealed Record": "rumor-based titles ('Divers swear…')", "Crossroads Cinema": "fiction drama, keyword noise", "Thinkdots": "fiction", "Sam Survives": "fiction survival",
         "Love Songs Melody": "music compilations", "Sirji Documentary": "Hindi-language", "History Stories by Gajini Bhargav": "Indian-audience", "Sans Boussole": "partly French",
         "昭和ルーティン": "Japan nostalgia stories (English titles)", "Abandoned Places": "hype-heavy list videos", "The Backstory": "politics-adjacent", "Explained Like You´re Five": "politics",
         "BBC Earth Oceans": "uses BBC branding — reuse risk", "Strong Information": "mixed topics"}
r4 = [r for r in rd(os.path.join(T, "step4_young_channels_with_hits.csv"))][:45]
for r in r4:
    nm = r["channel"].strip()
    r["chan"] = f"[{nm}]({r['url']})"
    t = r["top1"].split(" | ")
    r["best"] = f"[{' | '.join(t[:-2])}]({t[-1]}) — {t[-2]}" if len(t) >= 3 else r["top1"]
    r["age"] = (str(int(float(r["first_long_upload_age_days_est"]))) if r["first_long_upload_age_days_est"] else "30+ videos") + (" (repurposed)" if r.get("repurposed_account") == "True" else "")
    r["note"] = NOTES.get(nm, "")
    r["nich"] = ", ".join(nice(x) for x in r["niches"].split("|")[:3])
t4 = table(r4, [("Channel", "chan", ident), ("Found in", "nich", ident), ("Age (days, est.)", "age", ident), ("Joined", "joined_date", ident), ("Long videos", "long_videos", ident),
                ("Subs", "subs", i0), ("Best video", "best", ident), ("Note", "note", ident)])
P(open(os.path.join(D, "step4.md")).read().replace("{{STEP4_TABLE}}", t4))
# ---------------------------------------------------------------- step 5
r5 = rd(os.path.join(T, "step5_subs_per_100_views.csv"))
P("## Step 5 — Subscribers per 100 views\n\nSubscribers ÷ total channel views × 100. Total views are the exact figure from each channel's About page. Only channels with 20K+ total views are included. Subscriber counts are YouTube's rounded figures. *Estimates; small n in some rows.*\n\n")
P(table(r5, [("Niche", "niche", nice), ("Channels", "n", ident), ("Median subs / 100 views", "median_subs_per_100_views", f2), ("P25", "p25", f2), ("P75", "p75", f2),
             ("Channels <100K subs", "n_small_lt100k", ident), ("Median (<100K)", "median_small", f2), ("New channels", "n_new", ident), ("Median (new)", "median_new", f2),
             ("Views needed for 1,000 subs at the new-channel median", "views_per_1000_subs_at_median_new", i0)]))
P("\n\n" + open(os.path.join(D, "step5_read.md")).read())
# ---------------------------------------------------------------- step 6
r6 = [r for r in rd(os.path.join(T, "step6_lane_crowding.csv")) if r["niche"] in ("great_lakes","canada_places","maritime_ships","rivers_lakes_oceans","railroads","old_trades_machines","roads_infrastructure","us_places","uk_aus_places","world_geography","engineering","industry_mining","sleep_history","disasters","ghost_towns_abandoned")]
P("## Step 6 — How crowded each lane is right now\n\n**New channel** = first long-form upload about 3 months ago or less (or joined in the last 92 days), with 30 or fewer long videos. **Hit** = a video over 30,000 views. **Struggling** = no hit and a median video under 1,000 views. Shown for the 15 lanes sampled deeply from their relevance pages.\n\n")
P(table(r6, [("Lane (keyword niche)", "niche", nice), ("New channels", "new_channels", ident), ("With a hit", "with_hit_30k", ident), ("Struggling", "struggling", ident),
             ("In between", "in_between", ident), ("Hit share", "hit_share", pct), ("Struggling share", "struggling_share", pct)]))
r6b = rd(os.path.join(T, "step6b_format_lanes.csv"))
P("\n\n**6B — Lanes by format.** A channel is assigned to a format when 30% or more of its own titles use it. *New30* = new channels at least ~30 days old, the fairer test because a 5-day-old channel can't be called struggling yet. Samples are small, so read these as directions.\n\n")
P(table(r6b, [("Format lane", "lane", ident), ("Channels", "channels", ident), ("New", "new_channels", ident), ("New with hit", "new_with_hit_30k", ident),
              ("New30", "new_30d_plus", ident), ("New30 hit share", "new30_hit_share", pct), ("New30 struggling", "new30_struggling_share", pct),
              ("Small (<20K) with 50K+ video", "small_50k_share", pct), ("Examples of new hits", "examples_new_hits", ident)]))
P("\n\n" + open(os.path.join(D, "step6_read.md")).read())
# ---------------------------------------------------------------- step 7
pr = {r["feature"]: r for r in rd(os.path.join(T, "step7_title_features_promising.csv"))}
pl = {r["feature"]: r for r in rd(os.path.join(T, "step7_title_features_places.csv"))}
rows7 = []
for k in pr:
    a, b = pr[k], pl.get(k, {})
    rows7.append({"f": k, "pn": a["titles_with_feature"], "pr": a["breakout_rate"], "pl": a["lift_vs_baseline"], "pw": a["within_channel_diff_pp"],
                  "ln": b.get("titles_with_feature"), "lr": b.get("breakout_rate"), "ll": b.get("lift_vs_baseline"), "lw": b.get("within_channel_diff_pp")})
P(open(os.path.join(D, "step7_head.md")).read())
lift = lambda x: "" if fnum(x) is None else f"{fnum(x):.2f}x"
pp = lambda x: "" if fnum(x) is None else f"{fnum(x):+.1f}"
P(table(rows7, [("Title feature", "f", ident), ("Promising: titles", "pn", ident), ("breakout rate", "pr", pct), ("lift", "pl", lift), ("within-channel (pp)", "pw", pp),
                ("Places: titles", "ln", ident), ("breakout rate", "lr", pct), ("lift", "ll", lift), ("within-channel (pp)", "lw", pp)]))
P("\n\n" + open(os.path.join(D, "step7_read.md")).read())
# ---------------------------------------------------------------- step 8
P(open(os.path.join(D, "step8.md")).read())
r8 = rd(os.path.join(T, "step8_fabricated_premise_by_niche.csv"))
P("\n**Measured: how much do small-channel hits depend on fabricated premises or hype?** This covers videos with 50K+ views from channels under 50K subscribers. A fabricated premise is a title like \"We drained…\", \"divers found/entered…\", \"drone/robot explored…\" or \"just emerged/discovered\". Hype words are terrifying, shocking, horrifying, creepy, insane and similar.\n\n")
P(table(r8[:20], [("Niche", "niche", nice), ("Hit videos", "hit_videos", ident), ("Hit channels", "hit_channels", ident), ("Fabricated-premise titles", "fabricated_premise_share", pct), ("Hype-word titles", "hype_word_share", pct)]))
P("\n\n" + open(os.path.join(D, "step8_read.md")).read())
# ---------------------------------------------------------------- step 9
r9 = rd(os.path.join(T, "step9_option_scoreboard.csv"))
LBL = {"2b Naval + military history": "**2. Naval & military history** (maritime + military lanes)",
       "1 North American places (US + Canada + Great Lakes)": "1. North American places — all channels found via US, Canada and Great Lakes keywords",
       "2 Maritime & naval history": "(subset of 2) Maritime & ships lane only",
       "3 Water & wild places (rivers, lakes, coasts, remote regions)": "**3. Water & wild places** (rivers/lakes/oceans + world geography lanes)"}
for r in r9: r["option"] = LBL.get(r["option"], r["option"])
r9.insert(0, {"option": "**1. North American places — channels whose titles are mostly North American** (refined; ≥50% of titles name a N. American place; drawn from the places + water lanes)",
              "small_active": "51", "breakout_share": str(17/51), "new_30d_plus": "26", "new30_hit_share": str(6/26), "new30_struggling_share": str(19/26),
              "subs_per_100_views_median_lt100k": "0.37", "views_for_1000_subs": "270000"})
P(open(os.path.join(D, "step9_head.md")).read())
P(table(r9, [("Option (pooled lanes, channels counted once)", "option", ident), ("Small active (relevance pages)", "small_active", ident), ("Breakout share", "breakout_share", pct),
             ("New30 channels", "new_30d_plus", ident), ("New30 hit share", "new30_hit_share", pct), ("New30 struggling", "new30_struggling_share", pct),
             ("Subs / 100 views (median, <100K)", "subs_per_100_views_median_lt100k", f2), ("Views for 1,000 subs", "views_for_1000_subs", i0)]))
P("\n\n" + open(os.path.join(D, "step9.md")).read())
P(open(os.path.join(D, "limits.md")).read())
P(open(os.path.join(D, "files.md")).read())
txt = "\n".join(parts)
# render CI ranges for 3A/3B rows
for r in r3:
    pass
open(os.path.join(ROOT, "REPORT.md"), "w").write(txt)
print("REPORT.md written,", len(txt), "chars")
