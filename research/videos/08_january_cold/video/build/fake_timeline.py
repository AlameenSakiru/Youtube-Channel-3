"""Stand-in word timings (157 words a minute, the narrator's measured speed) so that the scenes can be built before the recording exists. timeline.py replaces it."""
import re, json
from base import *
from content import SECTIONS, NSEC
syl = lambda w: max(1, len(re.findall(r"[aeiouyé]+", w.lower().rstrip("e")))); T = 0.35; out = {"sections": [], "paragraphs": [], "words": {}, "edits": []}; n = 0
for s in range(1, NSEC + 1):
    title, _, P = SECTIONS[s - 1]; s0 = T; W = []
    for j, p in enumerate(P):
        p0 = T
        for w in p.split():
            d = .13 + .115 * syl(re.sub(r"[^\w]", "", w)); W.append([w, round(T, 3), round(T + d * .94, 3)]); T += d; n += 1
            if w[-1] in ".?!": T += .42
            elif w[-1] in ",:;": T += .2
        out["paragraphs"].append({"id": f"{s}.{j}", "section": s, "start": round(p0, 3), "end": round(T - .3, 3), "text": p}); T += .28
    out["words"][str(s)] = W; out["sections"].append({"n": s, "title": title, "start": round(s0, 3), "end": round(T, 3)}); T += .45
out["total"] = round(T + 11, 3); json.dump(out, open(SP5 + "/timeline.json", "w"), indent=0, ensure_ascii=False); print("spoken", round(T / 60, 2), "min, words", n, "=", round(n / T * 60), "a minute; total", round(out["total"], 1), "s"); [print(x["n"], round(x["start"], 1), x["title"]) for x in out["sections"]]
