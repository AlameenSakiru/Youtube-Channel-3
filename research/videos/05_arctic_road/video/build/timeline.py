# Build paragraph/word timings and the final narration track with the pauses added.
import sys, os, json, re, difflib, subprocess, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import SP
from content import SECTIONS, NSEC
VOICE = "/home/user/Youtube-Channel-3/research/videos/05_arctic_road/voice/"
SR = 48000
LEAD_IN = 2.6      # black, then the map, before the first word
SEC_GAP = 0.8      # extra silence between sections
TAIL = 12.0        # end card after the last word (room for YouTube end-screen elements)

norm = lambda w: re.sub(r"[^a-z0-9']", "", w.lower().replace("\u2019", "'").replace("ñ", "n"))
def toks(p): return [n for n in (norm(w) for w in re.split(r"[\s\-\u2013\u2014]+", p)) if n]

# word timings for the whole recording (sherpa-onnx Parakeet), and the cut points used for 01.mp3-09.mp3
_wt = json.load(open(VOICE + "word_timings.json"))
words_all = [{"word": w, "start": a, "end": b} for w, a, b in _wt["words"]]
cuts = list(_wt["section_cuts"]); cuts[-1] = 1e9

def sec_words(s):
    a, b = cuts[s-1], cuts[s]
    W = [dict(w, start=w["start"]-a, end=w["end"]-a) for w in words_all if a <= w["start"] < b]
    for i, w in enumerate(W):      # the recogniser gives some words zero length: give them a sensible end
        if w["end"] <= w["start"]:
            nx = W[i+1]["start"] if i+1 < len(W) else w["start"] + 0.3
            w["end"] = min(w["start"] + 0.35, max(w["start"] + 0.08, nx - 0.02))
    return W

def load(s):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{VOICE}{s:02d}.mp3", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) * 10 ** (-1 / 20)   # voice down 1 dB: the recording peaks at 0.0 dBFS

# (section, 'after'|'before', phrase, seconds, occurrence)
PAUSES = [
 (1, "after", "is cut off", 1.0, 0),
 (1, "after", "you can't do either", 0.5, 0),
 (1, "after", "the road you need to reach it is not", 1.0, 0),
 (1, "before", "this is the story of a road", 0.5, 0),
 (5, "after", "fifteen weeks a year", 1.0, 0),
 (6, "after", "then it stopped", 1.0, 0),
 (8, "after", "but not the second", 1.0, 0),
 (9, "after", "and it did", 1.0, 0),
 (9, "after", "not at all", 1.0, 0),
 (9, "after", "check two things first", 0.7, 0),
 (9, "after", "the date", 1.0, 0),
 (9, "after", "and the rivers", 2.0, 0),
]
# the title card sits between section 1 and section 2
GAP_AFTER = {1: 3.6}

timeline = {"sections": [], "paragraphs": [], "pauses": [], "words": {}}
out = [np.zeros(int(LEAD_IN*SR), np.float32)]
t_out = LEAD_IN
for s in range(1, NSEC + 1):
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
        # put the cut in the quietest 80 ms between the two words (the recogniser's word ends are not exact)
        lo = (W[h]["start"] + 0.12) if kind == "after" else (W[h-1]["start"] + 0.12 if h > 0 else 0.0)
        a0, a1 = int(lo*SR), int(nx*SR); win = int(0.08*SR); hop = int(0.01*SR)
        best = None
        for q in range(a0, max(a0+1, a1-win), hop):
            en = float(np.mean(audio[q:q+win]**2))
            if best is None or en <= best[0]: best = (en, q + win//2)
        cut = best[1]/SR if best else (e+nx)/2
        ins.append((cut, secs, f"{kind} '{phrase}' (level at cut {10*np.log10(best[0]/32768**2 + 1e-12):.0f} dBFS)" if best else f"{kind} '{phrase}'"))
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
    gap = GAP_AFTER.get(s, SEC_GAP) if s < NSEC else TAIL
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
