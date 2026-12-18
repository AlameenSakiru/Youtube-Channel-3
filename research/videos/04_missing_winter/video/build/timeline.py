# Build paragraph/word timings and the final narration track with the pauses added.
import sys, os, json, re, difflib, subprocess, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import SP
from content import SECTIONS
VOICE = "/home/user/Youtube-Channel-3/research/videos/04_missing_winter/voice/"
SR = 48000
LEAD_IN = 1.0      # silence before the first word
SEC_GAP = 0.8      # extra silence between sections
TAIL = 12.0        # end card after the last word (room for YouTube end-screen elements)

norm = lambda w: re.sub(r"[^a-z0-9']", "", w.lower().replace("\u2019", "'").replace("ñ", "n"))
def toks(p): return [n for n in (norm(w) for w in re.split(r"[\s\-\u2013\u2014]+", p)) if n]

words_all = json.load(open(SP + "/asr/words.json"))
cuts = [float(l.split()[1]) for l in open(SP + "/asr/cuts.txt")] + [1e9]

def sec_words(s):
    a, b = cuts[s-1], cuts[s]
    return [dict(w, start=w["start"]-a, end=w["end"]-a) for w in words_all if a <= w["start"] < b]

def load(s):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{VOICE}{s:02d}.mp3", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32)

# (section, 'after'|'before', phrase, seconds, occurrence)
PAUSES = [
 (1, "after", "it looks like spring down here", 1.0, 0),
 (1, "after", "we found no warmer november", 1.2, 0),
 (3, "after", "it came early", 1.0, 0),
 (3, "after", "as part of its infrastructure", 1.0, 0),
 (4, "before", "stop", 0.7, 0),
 (4, "before", "so what happens when the freeze comes late", 1.0, 0),
 (5, "after", "it's going to be quite late", 1.0, 0),
 (6, "after", "and the north remembers it", 1.0, 0),
 (6, "after", "it loads the dice", 1.0, 0),
 (6, "before", "sound familiar", 0.8, 0),
 (10, "after", "make it home for christmas", 1.0, 0),
 (10, "after", "winter isn't cancelled", 1.0, 0),
 (10, "after", "it's late", 1.0, 0),
 (10, "after", "late has a cost", 2.0, 0),
]

timeline = {"sections": [], "paragraphs": [], "pauses": [], "words": {}}
out = [np.zeros(int(LEAD_IN*SR), np.float32)]
t_out = LEAD_IN
for s in range(1, 11):
    title, _, paras = SECTIONS[s-1]
    W = sec_words(s)
    hyp = [norm(w["word"]) for w in W]
    exp, owner = [], []
    for j, p in enumerate(paras):
        for t in toks(p): exp.append(t); owner.append(j)
    m = {}
    for a, b, size in difflib.SequenceMatcher(None, exp, hyp, autojunk=False).get_matching_blocks():
        for k in range(size): m[a+k] = b+k
    audio = load(s); dur = len(audio)/SR
    pstart, pend = [], []
    for j in range(len(paras)):
        idx = [k for k in range(len(exp)) if owner[k] == j and k in m]
        pstart.append(W[m[idx[0]]]["start"]); pend.append(W[m[idx[-1]]]["end"])
    ins = []
    for (ps, kind, phrase, secs, occ) in PAUSES:
        if ps != s: continue
        pt = toks(phrase)
        hits = [i for i in range(len(exp)-len(pt)+1) if exp[i:i+len(pt)] == pt]
        assert len(hits) > occ, (s, phrase)
        i = hits[occ]
        if kind == "after":
            k = i+len(pt)-1
            while k not in m: k -= 1
            h = m[k]; e = W[h]["end"]; nx = W[h+1]["start"] if h+1 < len(W) else dur
        else:
            k = i
            while k not in m: k += 1
            h = m[k]; nx = W[h]["start"]; e = W[h-1]["end"] if h > 0 else 0
        ins.append(((e+nx)/2, secs, f"{kind} '{phrase}'"))
    ins.sort()
    parts, prev = [], 0.0
    for (p, secs, why) in ins:
        parts.append(audio[int(prev*SR):int(p*SR)]); parts.append(np.zeros(int(secs*SR), np.float32))
        timeline["pauses"].append({"section": s, "at_out": round(t_out + p + sum(x[1] for x in ins if x[0] < p), 3), "secs": secs, "why": why})
        prev = p
    parts.append(audio[int(prev*SR):])
    seg = np.concatenate(parts)
    remap = lambda t: t_out + t + sum(x[1] for x in ins if x[0] <= t)
    sec_start = t_out
    for j in range(len(paras)):
        timeline["paragraphs"].append({"id": f"{s}.{j}", "section": s, "start": round(remap(pstart[j]), 3),
                                       "end": round(remap(pend[j]), 3), "text": paras[j]})
    timeline["words"][str(s)] = [[w["word"], round(remap(w["start"]), 3), round(remap(w["end"]), 3)] for w in W]
    t_out += len(seg)/SR
    timeline["sections"].append({"n": s, "title": title, "start": round(sec_start, 3), "end": round(t_out, 3)})
    out.append(seg)
    gap = SEC_GAP if s < 10 else TAIL
    out.append(np.zeros(int(gap*SR), np.float32)); t_out += gap

audio = np.concatenate(out)
timeline["total"] = round(len(audio)/SR, 3)
with wave.open(SP + "/narration.wav", "wb") as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
    wf.writeframes(np.clip(audio, -32768, 32767).astype(np.int16).tobytes())
json.dump(timeline, open(SP + "/timeline.json", "w"), indent=0, ensure_ascii=False)
print("total", timeline["total"], "s =", f"{int(timeline['total']//60)}:{timeline['total']%60:05.2f}")
for x in timeline["sections"]: print(x["n"], f"{int(x['start']//60)}:{x['start']%60:04.1f}", x["title"])
for p in timeline["pauses"]: print(p)
