"""Word timings and the final narration track: pauses added at key lines, and two mispronounced words ("Regina, three.") taken out."""
import sys, os, json, re, difflib, subprocess, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import SP
from content import SECTIONS, NSEC
VOICE = "/home/user/Youtube-Channel-3/research/videos/07_january_outlook/voice/"
SR = 48000
LEAD_IN, SEC_GAP, TAIL = 1.6, 0.75, 13.0
GAP_AFTER = {1: 3.6}      # the title card sits between section 1 and section 2
norm = lambda w: re.sub(r"[^a-z0-9']", "", w.lower().replace("\u2019", "'").replace("ñ", "n").replace("é", "e"))
def toks(p): return [n for n in (norm(w) for w in re.split(r"[\s\-\u2013\u2014]+", p)) if n]
_wt = json.load(open(VOICE + "word_timings.json"))
words_all = [{"word": w, "start": a, "end": b} for w, a, b in _wt["words"]]
cuts = list(_wt["section_cuts"]); cuts[-1] = 1e9
def sec_words(s):
    a, b = cuts[s-1], cuts[s]
    W = [dict(w, start=w["start"]-a, end=w["end"]-a) for w in words_all if a <= w["start"] < b]
    for i, w in enumerate(W):
        if w["end"] <= w["start"]:
            nx = W[i+1]["start"] if i+1 < len(W) else w["start"] + 0.3
            w["end"] = min(w["start"] + 0.35, max(w["start"] + 0.08, nx - 0.02))
    return W
def load(s):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{VOICE}{s:02d}.mp3", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) * 10 ** (-1 / 20)      # down 1 dB: the recording touches 0 dBFS
# (section, 'after'|'before', phrase, seconds, occurrence)
PAUSES = [
 (1, "after", "canada's winter belongs to it", 0.45, 0),
 (1, "after", "only one of them stayed that way", 0.9, 0),
 (3, "after", "winter had been cancelled", 0.5, 0),
 (3, "after", "the ice storm in the east", 0.7, 0),
 (4, "after", "the door opened", 0.45, 0),
 (4, "after", "minus forty-five point one", 0.6, 0),
 (5, "after", "and it might be", 0.6, 0),
 (5, "after", "three out of thirty-one", 0.5, 0),
 (5, "after", "edmonton was at minus forty-five point nine", 0.9, 0),
 (6, "after", "we checked that too", 0.35, 0),
 (7, "after", "vancouver and halifax none", 0.4, 0),
 (9, "after", "so who owns this winter", 0.5, 0),
 (9, "after", "by any means", 0.8, 0),
]
AT = [(1, 20.095, 0.42, "between 'nineteen fifty' and 'four strong', which otherwise sounds like 1954")]      # exact times in the section file, where two words touch
REMOVE = [(7, "regina three")]      # said "ree-JEE-na" (measured, see voice/VOICE_CHECK.md); the city stays on screen
def quiet(audio, a, b, win=0.08):
    """Middle of the quietest 80 ms between two times."""
    a0, a1, w, hop = int(a*SR), int(b*SR), int(win*SR), int(0.01*SR); best = None
    for q in range(a0, max(a0+1, a1-w), hop):
        en = float(np.mean(audio[q:q+w]**2))
        if best is None or en <= best[0]: best = (en, q + w//2)
    return best[1]/SR, 10*np.log10(best[0]/32768**2 + 1e-12)
TLN = {"sections": [], "paragraphs": [], "edits": [], "words": {}}
out = [np.zeros(int(LEAD_IN*SR), np.float32)]; t_out = LEAD_IN
for s in range(1, NSEC + 1):
    title, _, paras = SECTIONS[s-1]; W = sec_words(s); hyp = [norm(w["word"]) for w in W]; exp, owner = [], []
    for j, p in enumerate(paras):
        for t in toks(p): exp.append(t); owner.append(j)
    m = {}
    for a, b, size in difflib.SequenceMatcher(None, exp, hyp, autojunk=False).get_matching_blocks():
        for k in range(size): m[a+k] = b+k
    audio = load(s); dur = len(audio)/SR; pstart, pend = [], []
    for j in range(len(paras)):
        idx = [k for k in range(len(exp)) if owner[k] == j and k in m]; pstart.append(W[m[idx[0]]]["start"]); pend.append(W[m[idx[-1]]]["end"])
    ed = []      # (from, to, silence to insert, note)
    def find(phrase, occ=0):
        pt = toks(phrase); hits = [i for i in range(len(exp)-len(pt)+1) if exp[i:i+len(pt)] == pt]; assert len(hits) > occ, (s, phrase); return hits[occ], len(pt)
    for ps, kind, phrase, secs, occ in PAUSES:
        if ps != s: continue
        i, n = find(phrase, occ)
        if kind == "after":
            k = i+n-1
            while k not in m: k -= 1
            h = m[k]; lo = W[h]["start"] + 0.12; hi = W[h+1]["start"] if h+1 < len(W) else dur
        else:
            k = i
            while k not in m: k += 1
            h = m[k]; lo = W[h-1]["start"] + 0.12 if h else 0.0; hi = W[h]["start"]
        c, lev = quiet(audio, lo, hi); ed.append((c, c, secs, f"{kind} '{phrase}' (level at cut {lev:.0f} dBFS)"))
    for ps, at, secs, why in AT:
        if ps == s: ed.append((at, at, secs, why))
    gone = set()
    for ps, phrase in REMOVE:
        if ps != s: continue
        i, n = find(phrase); h0, h1 = m[i], m[i+n-1]
        c0, l0 = quiet(audio, W[h0-1]["start"] + 0.12, W[h0]["start"]); c1, l1 = quiet(audio, W[h1]["start"] + 0.12, W[h1+1]["start"])
        ed.append((c0, c1, 0.0, f"removed '{phrase}' ({c1-c0:.2f} s; levels at cuts {l0:.0f} and {l1:.0f} dBFS)")); gone |= set(range(h0, h1+1))
    ed.sort(); parts, prev = [], 0.0
    for a, b, secs, why in ed:
        parts += [audio[int(prev*SR):int(a*SR)], np.zeros(int(secs*SR), np.float32)]; TLN["edits"].append({"section": s, "secs": secs, "why": why}); prev = b
    parts.append(audio[int(prev*SR):])
    # 4 ms fades at every join so that no cut can click
    f = int(0.008*SR); ramp = np.linspace(0, 1, f, dtype=np.float32); fixed = []
    for q, x in enumerate(parts):
        x = x.copy()
        if len(x) > 2*f:
            if q > 0: x[:f] *= ramp
            if q < len(parts)-1: x[-f:] *= ramp[::-1]
        fixed.append(x)
    seg = np.concatenate(fixed)
    def remap(t): return t_out + (min(t, next((a for a, b, *_ in ed if a < t < b), t))) + sum(x[2] - (x[1]-x[0]) for x in ed if x[1] <= t)
    s0 = t_out
    for j in range(len(paras)):
        TLN["paragraphs"].append({"id": f"{s}.{j}", "section": s, "start": round(remap(pstart[j]), 3), "end": round(remap(pend[j]), 3), "text": paras[j]})
    TLN["words"][str(s)] = [[w["word"], round(remap(w["start"]), 3), round(remap(w["end"]), 3)] for i, w in enumerate(W) if i not in gone]
    t_out += len(seg)/SR; TLN["sections"].append({"n": s, "title": title, "start": round(s0, 3), "end": round(t_out, 3)}); out.append(seg)
    gap = GAP_AFTER.get(s, SEC_GAP) if s < NSEC else TAIL
    out.append(np.zeros(int(gap*SR), np.float32)); t_out += gap
audio = np.concatenate(out); TLN["total"] = round(len(audio)/SR, 3)
with wave.open(SP + "/narration.wav", "wb") as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes(np.clip(audio, -32768, 32767).astype(np.int16).tobytes())
json.dump(TLN, open(SP + "/timeline.json", "w"), indent=0, ensure_ascii=False)
print("total", f"{int(TLN['total']//60)}:{TLN['total']%60:05.2f}")
for x in TLN["sections"]: print(x["n"], f"{int(x['start']//60)}:{x['start']%60:04.1f}", x["title"])
for p in TLN["edits"]: print(p)
