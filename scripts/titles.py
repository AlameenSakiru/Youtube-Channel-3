"""Step 7: which title features go with breakouts (views >= 3x the channel's own median).
Usage: python3 titles.py niche1,niche2,...   (promising niches; small channels < SMALL subs)"""
import os, sys, csv, re, math, statistics, collections, json
sys.path.insert(0, os.path.dirname(__file__))
from analyze import rd, num, wilson, med, wcsv, md_table, pct, pct1, T, f0
SMALL = 50000; MIN_AGE = 7; MIN_VIDS = 6

PLACE_WORDS = r"(Lake|Lakes|River|Mount|Mt\.|Island|Islands|Bay|Sea|Ocean|Gulf|Strait|Straits|Canyon|Valley|Desert|Falls|County|City|Town|Village|Mountains?|Peninsula|Harbor|Harbour|Province|State)"
US = "Alabama|Alaska|Arizona|Arkansas|California|Colorado|Connecticut|Delaware|Florida|Georgia|Hawaii|Idaho|Illinois|Indiana|Iowa|Kansas|Kentucky|Louisiana|Maine|Maryland|Massachusetts|Michigan|Minnesota|Mississippi|Missouri|Montana|Nebraska|Nevada|New Hampshire|New Jersey|New Mexico|New York|North Carolina|North Dakota|Ohio|Oklahoma|Oregon|Pennsylvania|Rhode Island|South Carolina|South Dakota|Tennessee|Texas|Utah|Vermont|Virginia|Washington|West Virginia|Wisconsin|Wyoming"
CA = "Ontario|Quebec|Québec|Manitoba|Saskatchewan|Alberta|British Columbia|Nova Scotia|New Brunswick|Newfoundland|Labrador|Yukon|Nunavut|Northwest Territories|Prince Edward Island"
WORLD = "America|Canada|Australia|England|Britain|Scotland|Wales|Ireland|London|Chicago|Detroit|Toronto|Cleveland|Duluth|Milwaukee|Buffalo|Mackinac|Superior|Huron|Erie|Ontario|Michigan|Appalachia|Appalachian|Alaska|Hudson|Mississippi|Arctic|Antarctica|Sahara|Siberia|Greenland|Iceland|Japan|China|Russia|Egypt|Rome|Mexico|Texas|Florida|California|Pacific|Atlantic|Nevada|Yellowstone|Niagara|Outback|Tasmania|Sydney|Melbourne"
PLACE_START = re.compile(r"^(The\s+)?((" + US + "|" + CA + "|" + WORLD + r")\b|[A-Z][a-z]+(\s[A-Z][a-z]+)?\s" + PLACE_WORDS + r"\b|" + PLACE_WORDS + r"\s(of\s)?[A-Z][a-z]+|Great Lakes)")
FEATURES = collections.OrderedDict([
 ("hiding / nobody talks about", re.compile(r"\b(hid(e|es|ing|den)|nobody talks about|no one talks about|no one is talking about|nobody is talking about)\b", re.I)),
 ("  - 'hiding/hidden' only", re.compile(r"\bhid(e|es|ing|den)\b", re.I)),
 ("  - 'nobody/no one talks about'", re.compile(r"\b(nobody|no one)( is)? talk(s|ing)? about\b", re.I)),
 ("still", re.compile(r"\bstill\b", re.I)),
 ("danger words", re.compile(r"\b(dead(ly|liest)|danger(ous)?|kill(ed|s|er|ers|ing)?|death(s)?|died|dies|fatal|lethal|doomed|disaster(s)?|deathtrap)\b", re.I)),
 ("most/biggest/last/first/only", re.compile(r"\b(most|biggest|last|first|only)\b", re.I)),
 ("other superlatives (-est)", re.compile(r"\b(largest|longest|deepest|oldest|greatest|worst|strangest|richest|poorest|tallest|smallest|weirdest|loneliest|coldest|darkest|fastest|highest)\b", re.I)),
 ("never / nobody / no one", re.compile(r"\b(never|nobody|no one)\b", re.I)),
 ("starts with Why", re.compile(r"^\W*why\b", re.I)),
 ("starts with How", re.compile(r"^\W*how\b", re.I)),
 ("starts with What", re.compile(r"^\W*what\b", re.I)),
 ("year in title", re.compile(r"\b(1[0-9]\d\d|20[0-2]\d)\b")),
 ("hype words", re.compile(r"\b(terrify(ing)?|terrified|shocking|shocked|horrify(ing)?|horrific|insane|creepy|scary|disturbing|chilling|unbelievable|mind[- ]?blowing|crazy|bizarre|haunting|eerie|nightmare)\b", re.I)),
 ("two sentences", re.compile(r"[a-z0-9\)'\"”’][.!?]\s+[A-Z0-9“\"]")),
 ("question mark", re.compile(r"\?")),
 ("ellipsis ...", re.compile(r"\.\.\.|…")),
 ("number at start", re.compile(r"^\W*\d")),
 ("contains a number", re.compile(r"\d")),
 ("colon / pipe / dash split", re.compile(r"[:|]|\s[-–—]\s")),
 ("ALL-CAPS word", re.compile(r"\b[A-Z]{4,}\b")),
 ("first person (We/I/My)", re.compile(r"\b(we|i|my|our)\b", re.I)),
 ("'you/your'", re.compile(r"\b(you|your)\b", re.I)),
 ("fabricated premise (drained / divers found / drone explored / just emerged)", re.compile(r"\b(drain(ed|ing)?|divers? (found|reached|entered|discovered|went)|drone (explored|went|found)|robot (explored|found)|just (emerged|discovered|found|surfaced))\b", re.I)),
 ("place name first (first 1-3 words)", None),
 ("length < 50 chars", None), ("length 50-90 chars", None), ("length > 90 chars", None),
])

def has(feat, t):
    if feat == "place name first (first 1-3 words)": return bool(PLACE_START.match(t.strip()))
    if feat == "length < 50 chars": return len(t) < 50
    if feat == "length 50-90 chars": return 50 <= len(t) <= 90
    if feat == "length > 90 chars": return len(t) > 90
    return bool(FEATURES[feat].search(t))

def main(niches, tag):
    C = rd("channels.csv"); V = rd("videos.csv"); S = rd("search_results.csv")
    mem = collections.defaultdict(set)
    for r in S: mem[r["channel_id"]].add(r["niche"])
    small = {c["channel_id"]: c for c in C if num(c["subs"]) is not None and num(c["subs"]) < SMALL and mem[c["channel_id"]] & set(niches)}
    byc = collections.defaultdict(list)
    for v in V:
        if v["channel_id"] in small and num(v["age_days_mid"]) is not None and num(v["age_days_mid"]) >= MIN_AGE and num(v["views"]) is not None and v["title"]:
            byc[v["channel_id"]].append(v)
    KIDS = re.compile(r"\b(hindi|cartoon|cartoons|toon|kids|nursery|rhymes|urdu|bangla|story for kids|moral story)\b", re.I)
    rows = []
    for cid, vs in byc.items():
        if len(vs) < MIN_VIDS: continue
        if sum(bool(KIDS.search(v["title"])) for v in vs) / len(vs) >= 0.3: continue
        m = statistics.median(num(v["views"]) for v in vs)
        for v in vs:
            rows.append({"channel_id": cid, "channel": small[cid]["name"], "niches": "|".join(sorted(mem[cid] & set(niches))),
                         "title": v["title"], "views": num(v["views"]), "channel_median": m,
                         "ratio": num(v["views"]) / m if m else None, "breakout": m > 0 and num(v["views"]) >= 3 * m, "url": v["url"]})
    n = len(rows); base = sum(r["breakout"] for r in rows) / n if n else 0
    out = []
    for feat in FEATURES:
        with_f = [r for r in rows if has(feat, r["title"])]
        without = [r for r in rows if not has(feat, r["title"])]
        k = sum(r["breakout"] for r in with_f); lo, hi = wilson(k, len(with_f))
        # within-channel comparison: average (rate with feature - rate without) over channels that have both
        diffs = []
        for cid in set(r["channel_id"] for r in with_f):
            a = [r for r in with_f if r["channel_id"] == cid]; b = [r for r in without if r["channel_id"] == cid]
            if len(a) >= 2 and len(b) >= 2:
                diffs.append(sum(x["breakout"] for x in a)/len(a) - sum(x["breakout"] for x in b)/len(b))
        out.append({"feature": feat, "titles_with_feature": len(with_f), "channels_using": len(set(r["channel_id"] for r in with_f)),
                    "breakout_rate": k/len(with_f) if with_f else None, "ci95_low": lo, "ci95_high": hi,
                    "lift_vs_baseline": (k/len(with_f))/base if with_f and base else None,
                    "rate_without_feature": (sum(r["breakout"] for r in without)/len(without)) if without else None,
                    "median_views_ratio": med([r["ratio"] for r in with_f]),
                    "within_channel_diff_pp": 100*statistics.mean(diffs) if diffs else None, "channels_in_within_test": len(diffs)})
    wcsv(f"step7_title_features_{tag}.csv", out)
    wcsv(f"step7_titles_{tag}.csv", rows)
    fmt = {"breakout_rate": pct, "ci95_low": pct, "ci95_high": pct, "rate_without_feature": pct,
           "lift_vs_baseline": lambda v: "" if v is None else f"{v:.2f}x", "median_views_ratio": lambda v: "" if v is None else f"{v:.2f}",
           "within_channel_diff_pp": lambda v: "" if v is None else f"{v:+.1f}"}
    txt = f"## Step 7 - Title features ({tag}): {n} titles from {len(set(r['channel_id'] for r in rows))} small channels (<{SMALL:,} subs); baseline breakout rate {100*base:.1f}% (breakout = views >= 3x channel median; videos younger than {MIN_AGE} days excluded)\n\n"
    txt += md_table(out, ["feature", "titles_with_feature", "channels_using", "breakout_rate", "ci95_low", "ci95_high", "lift_vs_baseline", "rate_without_feature", "within_channel_diff_pp", "channels_in_within_test"], fmt)
    top = sorted([r for r in rows if r["breakout"]], key=lambda r: -r["views"])[:40]
    txt += "\n\n### Biggest breakouts (word for word)\n\n" + md_table(top, ["title", "channel", "views", "channel_median", "ratio"], {"views": f0, "channel_median": f0, "ratio": lambda v: f"{v:.1f}x"})
    open(os.path.join(T, f"step7_{tag}.md"), "w").write(txt)
    print(txt[:12000])


def fabrication_by_niche():
    """Per niche: of hit videos (50K+) from channels < 50K subs, how many titles use a fabricated premise / hype words."""
    from keywords import NICHES
    C = rd("channels.csv"); V = rd("videos.csv"); S = rd("search_results.csv")
    mem = collections.defaultdict(set)
    for r in S: mem[r["channel_id"]].add(r["niche"])
    subs = {c["channel_id"]: num(c["subs"]) for c in C}
    KIDS = re.compile(r"\b(hindi|cartoon|cartoons|toon|kids|nursery|rhymes|urdu|bangla|story for kids|moral story)\b", re.I)
    byc = collections.defaultdict(list)
    for v in V: byc[v["channel_id"]].append(v["title"] or "")
    kids = {c for c, tl in byc.items() if tl and sum(bool(KIDS.search(t)) for t in tl) / len(tl) >= 0.3}
    fab = FEATURES["fabricated premise (drained / divers found / drone explored / just emerged)"]
    hype = FEATURES["hype words"]
    out = []
    for n in NICHES:
        hits = [v for v in V if v["channel_id"] not in kids and n in mem[v["channel_id"]] and subs.get(v["channel_id"]) is not None and subs[v["channel_id"]] < 50000 and (num(v["views"]) or 0) >= 50000]
        if not hits: out.append({"niche": n, "hit_videos": 0}); continue
        out.append({"niche": n, "hit_videos": len(hits), "hit_channels": len(set(v["channel_id"] for v in hits)),
                    "fabricated_premise_share": sum(bool(fab.search(v["title"] or "")) for v in hits) / len(hits),
                    "hype_word_share": sum(bool(hype.search(v["title"] or "")) for v in hits) / len(hits),
                    "examples_fabricated": " || ".join((v["title"] or "") for v in hits if fab.search(v["title"] or ""))[:400]})
    out.sort(key=lambda r: -(r.get("hit_videos") or 0))
    wcsv("step8_fabricated_premise_by_niche.csv", out, ["niche", "hit_videos", "hit_channels", "fabricated_premise_share", "hype_word_share", "examples_fabricated"])
    txt = "## Step 8b - How much do small-channel hits (50K+) rely on fabricated premises / hype? (channels < 50K subs)\n\n" + md_table(out, ["niche", "hit_videos", "hit_channels", "fabricated_premise_share", "hype_word_share"], {"fabricated_premise_share": pct, "hype_word_share": pct})
    open(os.path.join(T, "step8b_fabrication.md"), "w").write(txt); print(txt)

if __name__ == "__main__":
    if sys.argv[1] == "fabrication": fabrication_by_niche()
    else:
        niches = sys.argv[1].split(","); tag = sys.argv[2] if len(sys.argv) > 2 else "promising"
        main(niches, tag)
