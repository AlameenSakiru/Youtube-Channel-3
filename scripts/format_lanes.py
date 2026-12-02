"""Step 6 (format view): classify channels into content-format lanes by their own titles (>=30% of titles match),
then count new channels with hits vs struggling, and small-channel breakout rates, per lane."""
import os, sys, re, csv, collections, statistics
sys.path.insert(0, os.path.dirname(__file__))
from analyze import rd, num, wilson, med, wcsv, md_table, pct, T, f0
LANES = collections.OrderedDict([
 ("Living in [place] / how people live", r"^\W*living in\b|\bhow people live\b|\blife in (the )?[A-Z]"),
 ("[Place] is hiding / nobody talks about", r"\b(is|are) hiding\b|\bhiding something\b|\b(nobody|no one) talks about\b|\bmost (people|americans|canadians|kenyans) (never|don.t)\b"),
 ("4K place/nature documentary", r"\b4K\b"),
 ("'We drained' / fabricated discovery", r"\bdrain(ed|ing)\b|\bdivers? (found|reached|entered)\b|\b(drone|robot) explored\b"),
 ("Great Lakes", r"\b(great lakes?|lake (superior|michigan|huron|erie|ontario)|edmund fitzgerald|mackinac)\b"),
 ("Naval / warships", r"\b(navy|naval|aircraft carrier|carriers?|destroyers?|battleships?|submarines?|warships?|frigates?|cruisers?|u-boats?)\b"),
 ("Ships / shipwrecks / ocean liners", r"\b(ship|ships|shipwrecks?|wrecks?|sank|sinking|ocean liners?|lighthouses?|freighters?|steamships?|titanic)\b"),
 ("Railroads / locomotives", r"\b(railroads?|railways?|locomotives?|trains?|rail)\b"),
 ("Sleep history", r"\b(sleep|fall asleep|asleep|bedtime|sleepy)\b"),
 ("Megaprojects / engineering", r"\b(megaprojects?|mega projects?|engineering|engineers?|construction|biggest machines?)\b"),
 ("Geology / 'geologists found'", r"\b(geolog\w*)\b"),
 ("Abandoned / ghost towns / forgotten", r"\b(abandoned|ghost towns?|forgotten|lost towns?)\b"),
 ("City/state 'Why X is…' explainers", r"^\W*why\b.*\b(city|cities|town|state|province|country|edmonton|calgary|toronto|detroit|chicago)\b"),
 ("Old machines / factories / how it was made", r"\b(factory|factories|machines?|how .* (was|were) made|tractors?|bulldozers?|restoration)\b"),
])
KIDS = re.compile(r"\b(hindi|cartoon|cartoons|toon|kids|nursery|rhymes|urdu|bangla|story for kids|moral story)\b", re.I)
LRE = {k: re.compile(v, re.I) for k, v in LANES.items()}

def main():
    C = rd("channels.csv"); V = rd("videos.csv")
    vids = collections.defaultdict(list)
    for v in V: vids[v["channel_id"]].append(v)
    rows, members = [], collections.defaultdict(list)
    for c in C:
        vs = vids[c["channel_id"]]
        if len(vs) < 2: continue
        if sum(bool(KIDS.search(v["title"] or "")) for v in vs) / len(vs) >= 0.3: continue
        age = num(c["channel_age_est_days"]); j = num(c["joined_age_days"]); hdr = num(c["videos_total_header"]); subs = num(c["subs"])
        new = (j is not None and j <= 92) or (age is not None and age <= 92 and hdr is not None and hdr <= 100 and (subs or 0) < 1e6)
        agebest = age if age is not None else j
        views = [num(v["views"]) or 0 for v in vs]
        info = {"name": c["name"], "url": c["url"], "subs": subs, "new": new, "age": agebest, "n": len(vs),
                "max": max(views), "median": statistics.median(views), "titles": [v["title"] or "" for v in vs]}
        for lane, rx in LRE.items():
            share = sum(bool(rx.search(t)) for t in info["titles"]) / len(vs)
            if share >= 0.30: members[lane].append(info)
    for lane in LANES:
        m = members[lane]
        new = [x for x in m if x["new"] and x["n"] <= 30]
        new30 = [x for x in new if x["age"] is not None and x["age"] >= 30]
        hit = [x for x in new if x["max"] > 30000]; strug = [x for x in new if x["max"] <= 30000 and x["median"] < 1000]
        hit30 = [x for x in new30 if x["max"] > 30000]; strug30 = [x for x in new30 if x["max"] <= 30000 and x["median"] < 1000]
        small = [x for x in m if x["subs"] is not None and x["subs"] < 20000]
        sh = [x for x in small if x["max"] >= 50000]
        rows.append({"lane": lane, "channels": len(m), "new_channels": len(new), "new_with_hit_30k": len(hit), "new_struggling": len(strug),
                     "new_hit_share": len(hit)/len(new) if new else None, "new_struggling_share": len(strug)/len(new) if new else None,
                     "new_30d_plus": len(new30), "new30_hit_share": len(hit30)/len(new30) if new30 else None,
                     "new30_struggling_share": len(strug30)/len(new30) if new30 else None,
                     "small_lt20k": len(small), "small_with_50k_video": len(sh), "small_50k_share": len(sh)/len(small) if small else None,
                     "examples_new_hits": "; ".join(f"{x['name']} ({int(x['max']):,})" for x in sorted(hit, key=lambda x: -x["max"])[:5])})
    rows.sort(key=lambda r: -(r["new30_hit_share"] or 0))
    wcsv("step6b_format_lanes.csv", rows)
    txt = ("## Step 6B - Format lanes (channel assigned when >=30% of its titles match the format). New = first long upload <=~3 months (<=30 long videos). "
           "Hit = a video >30K views; struggling = no hit and median <1,000. 'new30' = new channels at least ~30 days old (fairer test).\n\n" +
           md_table(rows, ["lane", "channels", "new_channels", "new_with_hit_30k", "new_struggling", "new_hit_share", "new_30d_plus", "new30_hit_share", "new30_struggling_share", "small_lt20k", "small_50k_share", "examples_new_hits"],
                    {"new_hit_share": pct, "new30_hit_share": pct, "new30_struggling_share": pct, "small_50k_share": pct}))
    open(os.path.join(T, "step6b_format_lanes.md"), "w").write(txt); print(txt)
if __name__ == "__main__":
    main()
