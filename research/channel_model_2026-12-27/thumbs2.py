import io, contextlib, sys, random
import thumbs as T
with contextlib.redirect_stdout(io.StringIO()):
    import titles_test as X
W = X.W; V = X.VLOG | {"Sleetly Canada"}
rows = []
for h, (v, L) in W.C.items():
    n = v["name"].strip()
    if n in V: continue
    for x in L:
        if x["age_days_lower"] >= 2 and W.SEASON.search(x["title"]) and W.re.search("canad", x["title"], W.re.I): rows.append((x["video_id"], x["views"], x["title"], n))
rows.sort(key=lambda r: -r[1]); print(len(rows), "season + Canada videos (without Sleetly)")
hi = [r for r in rows if r[1] >= 20000][:28]; lo = [r for r in rows if r[1] < 1000]; random.seed(4); lo = random.sample(lo, 28)
if sys.argv[1] == "hi": T.sheet(hi, "s3_high.png", cols=7, w=270)
else: T.sheet(lo, "s4_low.png", cols=7, w=270)
