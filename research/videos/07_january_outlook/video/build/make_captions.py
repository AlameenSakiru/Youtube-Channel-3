"""Subtitles for YouTube with the exact words of the script, timed from the recording. (YouTube's automatic captions would hear "since 1954" and spell names wrongly.)"""
import json, re, difflib
from lib import *
from content import SECTIONS, NSEC
TRIM = 1.1; T = json.load(open(SP + "/timeline.json")); n = lambda w: re.sub(r"[^a-z0-9']", "", w.lower().replace("’", "'").replace("ñ", "n").replace("é", "e")); cues = []
NUM = [("nineteen ninety-eight", "1998"), ("nineteen ninety-seven", "1997"), ("nineteen fifty-eight", "1958"), ("nineteen fifty,", "1950,"), ("nineteen fifty.", "1950."), ("twenty twenty-four", "2024"), ("twenty twenty-three", "2023"), ("twenty sixteen", "2016"), ("minus forty-five point nine", "−45.9"), ("minus forty-five point three", "−45.3"), ("minus forty-five point one", "−45.1"), ("minus forty-five", "−45"), ("minus forty-two", "−42"), ("minus thirty-eight", "−38"), ("minus twenty-eight", "−28"), ("minus twenty-six", "−26"), ("minus thirty", "−30"),
       ("January thirteenth", "January 13"), ("January sixteenth", "January 16"), ("January fourth", "January 4"), ("December twenty-third", "December 23"), ("December thirty-first", "December 31"), ("a hundred and fifty-five kilometres", "155 kilometres"), ("six forty-four", "6:44"), ("ninety per cent", "90 per cent"), ("twenty-five of its thirty-one runs", "25 of its 31 runs"), ("the twenty-sixth", "the 26th"), ("three out of thirty-one", "3 out of 31"), ("one of the thirty-one", "one of the 31"), ("twenty-two days", "22 days"), ("thirty-six mid-winter", "36 mid-winter")]
for s in range(1, NSEC + 1):
    paras = SECTIONS[s-1][2]; W = T["words"][str(s)]; raw = [(w, j) for j, p in enumerate(paras) for w in p.split()]; exp = [(n(t), i) for i, (w, j) in enumerate(raw) for t in re.split(r"[-–]", w) if n(t)]; hyp = [n(w[0]) for w in W]; at = {}
    for a, b, k in difflib.SequenceMatcher(None, [e[0] for e in exp], hyp, autojunk=False).get_matching_blocks():
        for q in range(k): i = exp[a+q][1]; at.setdefault(i, [W[b+q][1], W[b+q][2]]); at[i][1] = W[b+q][2]
    keep = [i for i in range(len(raw))]
    if s == 7: keep = [i for i in keep if not (raw[i][0].startswith("Regina,") or (raw[i-1][0].startswith("Regina,")))]      # cut from the narration
    cur = []
    def flush():
        global cur
        if not cur: return
        k = [i for i in cur if i in at]; cues.append([at[k[0]][0], at[k[-1]][1], " ".join(raw[i][0] for i in cur)]); cur = []
    for z, i in enumerate(keep):
        cur.append(i); txt = " ".join(raw[q][0] for q in cur); last = z+1 == len(keep) or raw[keep[z+1]][1] != raw[i][1]; w = raw[i][0]
        if last or re.search(r"[.?!][\"”]?$", w) or (len(txt) > 58 and re.search(r"[,;:][\"”]?$", w)) or (len(txt) > 74 and not last): flush()
for i in range(len(cues)-1):      # never split a number between two captions
    while re.search(r"\b(nineteen|twenty|minus|December|January)$", cues[i][2]):
        k = cues[i][2].rsplit(" ", 1); cues[i][2] = k[0]; cues[i+1][2] = k[1] + " " + cues[i+1][2]; d = 0.35; cues[i][1] -= d; cues[i+1][0] -= d
i = 1
while i < len(cues):      # a leftover word or two joins the caption before it
    if len(cues[i][2]) < 16 and not re.search(r"[.?!][\"”]?$", cues[i-1][2]): cues[i-1][1] = cues[i][1]; cues[i-1][2] += " " + cues[i][2]; del cues[i]
    else: i += 1
def num(t):
    for a, b in NUM: t = t.replace(a, b)
    return t
f = lambda x: f"{int(x//3600):02d}:{int(x%3600//60):02d}:{int(x%60):02d},{int(round((x%1)*1000)) % 1000:03d}"; out = []
for i, (a, b, t) in enumerate(cues):
    a = max(0, a - TRIM - 0.05); nx = cues[i+1][0] - TRIM - 0.08 if i+1 < len(cues) else b + 2; b = min(max(b - TRIM + 0.35, a + 1.0), nx); t = num(t); ws = t.split()
    if len(t) > 44:      # two balanced lines
        k = min(range(1, len(ws)), key=lambda q: abs(len(" ".join(ws[:q])) - len(" ".join(ws[q:])))); t = " ".join(ws[:k]) + "\n" + " ".join(ws[k:])
    out.append(f"{i+1}\n{f(a)} --> {f(b)}\n{t}\n")
open(REPO + "/captions_en.srt", "w", encoding="utf8").write("\n".join(out)); L = [c[2] for c in cues]; print(len(cues), "captions; longest", max(len(x) for x in L), "characters; first and last:", out[0].strip().replace("\n", " | "), "||", out[-1].strip().replace("\n", " | "))
