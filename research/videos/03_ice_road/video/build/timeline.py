# Build paragraph timings + final narration track with inserted pauses.
import sys, json, re, difflib, subprocess, wave
import numpy as np
SP = "/tmp/claude-0/-home-user-Youtube-Channel-3/c54fad70-9cbd-556a-b20a-774bd8b753e1/scratchpad"
sys.path.insert(0, SP + "/template")
from content import SECTIONS
VOICE = "/home/user/Youtube-Channel-3/research/videos/03_ice_road/voice/"
SR = 48000
LEAD_IN = 1.0      # silence before first word of the video
SEC_GAP = 0.8      # extra silence between sections
TAIL = 3.0         # silence after the last word (end card)

norm = lambda w: re.sub(r"[^a-z0-9']", "", w.lower().replace("’", "'"))
def toks(p): return [n for n in (norm(w) for w in re.split(r"[\s\-–—]+", p)) if n]

words_all = json.load(open(SP + "/asr/words.json"))
words11 = json.load(open(SP + "/asr/words11.json"))
cuts = [0.0, 55.815, 190.605, 304.02, 395.91, 517.29, 600.36, 717.72, 935.07, 1086.75, 1e9]

def sec_words(s):  # s = 1..11, times local to the section file
    if s == 11: return words11
    a, b = cuts[s-1], cuts[s]
    return [dict(w, start=w["start"]-a, end=w["end"]-a) for w in words_all if a <= w["start"] < b]

def load(s):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{VOICE}{s:02d}.mp3", "-ac", "1", "-ar", str(SR),
                          "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32)

# pauses: (section, kind, phrase, seconds); kind 'after' or 'before'
PAUSES = [
 (1, "after", "nobody is building it", 1.5),
 (3, "before", "diamonds", 1.5),          # last paragraph "Diamonds."
 (4, "after", "caribou crossing stone", 1.0),
 (7, "after", "a hundred and eighty-six thousand", 1.0),
 (7, "after", "nine thirty-two thousand", 1.0),
 (7, "after", "fifteen twenty thousand", 1.0),
 (7, "after", "fewer than seven thousand", 1.0),
 (7, "after", "six hundred and nine adult caribou", 1.5),
 (8, "after", "impermeability in other", 1.0),   # handled: after first token
 (9, "start", "", 2.0),
 (11, "after", "caribou crossing stone", 1.0),
 (11, "before", "maybe out there", 2.0),
 (11, "after", "finally get to cross", 2.0),
]

timeline = {"sections": [], "paragraphs": [], "pauses": []}
out = [np.zeros(int(LEAD_IN*SR), np.float32)]
t_out = LEAD_IN
for s in range(1, 12):
    title, _, paras = SECTIONS[s-1]
    W = sec_words(s)
    hyp = [norm(w["word"]) for w in W]
    exp, owner = [], []
    for j, p in enumerate(paras):
        for t in toks(p): exp.append(t); owner.append(j)
    sm = difflib.SequenceMatcher(None, exp, hyp, autojunk=False)
    m = {}
    for a, b, size in sm.get_matching_blocks():
        for k in range(size): m[a+k] = b+k
    audio = load(s)
    dur = len(audio)/SR
    # paragraph start/end in local time
    pstart, pend = [], []
    for j in range(len(paras)):
        idx = [k for k in range(len(exp)) if owner[k] == j and k in m]
        pstart.append(W[m[idx[0]]]["start"]); pend.append(W[m[idx[-1]]]["end"])
    # local insertion points
    ins = []
    for (ps, kind, phrase, secs) in PAUSES:
        if ps != s: continue
        if kind == "start": ins.append((0.0, secs, "start")); continue
        pt = toks(phrase)
        if phrase.startswith("impermeability"): pt = ["impermeability"]
        # find phrase in exp
        hits = [i for i in range(len(exp)-len(pt)+1) if exp[i:i+len(pt)] == pt]
        if s == 3 and phrase == "diamonds": hits = [hits[-1]]
        if s == 8: hits = [hits[1]]
        assert hits, (s, phrase)
        i = hits[0]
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
    # splice
    def remap(t):  # local -> output time
        return t_out + t + sum(sec for (p, sec, _) in ins if p <= t + 1e-6 and not (p == 0 and t == 0 and False))
    prev = 0.0
    seg_parts = []
    for (p, secs, why) in ins:
        seg_parts.append(audio[int(prev*SR):int(p*SR)])
        seg_parts.append(np.zeros(int(secs*SR), np.float32))
        timeline["pauses"].append({"section": s, "at_out": round(t_out + p + sum(x[1] for x in ins if x[0] < p), 3), "secs": secs, "why": why})
        prev = p
    seg_parts.append(audio[int(prev*SR):])
    seg = np.concatenate(seg_parts)
    def remap(t):
        return t_out + t + sum(x[1] for x in ins if x[0] <= t)
    sec_start_out = t_out
    for j in range(len(paras)):
        timeline["paragraphs"].append({"id": f"{s}.{j}", "section": s, "start": round(remap(pstart[j]), 3),
                                       "end": round(remap(pend[j]), 3), "text": paras[j]})
    # word-level times too (for on-screen number reveals)
    timeline.setdefault("words", {})[str(s)] = [[w["word"], round(remap(w["start"]), 3), round(remap(w["end"]), 3)] for w in W]
    t_out += len(seg)/SR
    timeline["sections"].append({"n": s, "title": title, "start": round(sec_start_out, 3), "end": round(t_out, 3)})
    out.append(seg)
    gap = SEC_GAP if s < 11 else TAIL
    out.append(np.zeros(int(gap*SR), np.float32)); t_out += gap

audio = np.concatenate(out)
timeline["total"] = round(len(audio)/SR, 3)
with wave.open(SP + "/vid/narration.wav", "wb") as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
    wf.writeframes(np.clip(audio, -32768, 32767).astype(np.int16).tobytes())
json.dump(timeline, open(SP + "/vid/timeline.json", "w"), indent=0, ensure_ascii=False)
print("total", timeline["total"], "s =", f"{int(timeline['total']//60)}:{timeline['total']%60:05.2f}")
for x in timeline["sections"]: print(x["n"], f"{int(x['start']//60)}:{x['start']%60:04.1f}", x["title"])
for p in timeline["pauses"]: print(p)
