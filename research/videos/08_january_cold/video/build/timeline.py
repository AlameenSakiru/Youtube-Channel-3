"""Word timings and the final narration track from the real recording: short pauses added at key lines, nothing else changed. Replaces fake_timeline.py."""
import re, difflib, subprocess, wave, numpy as np
from base import *
from content import SECTIONS, NSEC
VOICE = "/home/user/Youtube-Channel-3/research/videos/08_january_cold/voice/"; SR = 48000; LEAD_IN, SEC_GAP, TAIL = .30, .45, 11.0
norm = lambda w: re.sub(r"[^a-z0-9']", "", w.lower().replace("\u2019", "'").replace("ñ", "n").replace("é", "e")); toks = lambda p: [n for n in (norm(w) for w in re.split(r"[\s\-\u2013\u2014]+", p)) if n]
_wt = json.load(open(VOICE + "word_timings.json")); words_all = [{"word": q, "start": a + (b - a) * i / len(k), "end": a + (b - a) * (i + 1) / len(k)} for w, a, b in _wt["words"] for k in [[z for z in re.split(r"[\-–]+", w) if norm(z)] or [w]] for i, q in enumerate(k)]; cuts = list(_wt["section_cuts"]); cuts[-1] = 1e9
def sec_words(s):
    a, b = cuts[s - 1], cuts[s]; W = [dict(w, start=w["start"] - a, end=w["end"] - a) for w in words_all if a <= w["start"] < b]
    for i, w in enumerate(W):
        nx = W[i + 1]["start"] if i + 1 < len(W) else w["start"] + .3; w["end"] = min(max(w["end"], w["start"] + .08), max(w["start"] + .08, nx - .01))
    return W
def load(s): raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{VOICE}{s:02d}.mp3", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout; return np.frombuffer(raw, dtype=np.int16).astype(np.float32) * 10 ** (-1 / 20)
# (section, phrase, seconds of silence added after it)
PAUSES = [(1, "lost its cold start", .20), (1, "two days later none did", .35), (1, "happened twice", .35), (1, "find your city on the way up", .20), (2, "remember that month", .20), (2, "the canal never opened", .30), (3, "one in two", .25), (3, "a coin flip", .35), (3, "the coin flip barely moved", .30), (3, "here's the twist", .30), (6, "that's january", .30), (7, "everything you don't need", .30), (7, "in reserve", .15), (7, "people switched things off", .25), (7, "stayed on", .30),
          (8, "before that night", .30), (8, "that was a loud warning", .30), (8, "this is a whisper", .50), (9, "one chance in four", .30), (9, "not once", .45), (10, "is winter over", .30), (10, "by any means", .35)]
def quiet(x, a, b, win=.08):
    a0, a1, w, h = int(a * SR), int(b * SR), int(win * SR), int(.01 * SR); best = None
    for q in range(a0, max(a0 + 1, a1 - w), h):
        en = float(np.mean(x[q:q + w] ** 2))
        if best is None or en <= best[0]: best = (en, q + w // 2)
    return best[1] / SR
L = {"sections": [], "paragraphs": [], "edits": [], "words": {}}; out = [np.zeros(int(LEAD_IN * SR), np.float32)]; t_out = LEAD_IN
for s in range(1, NSEC + 1):
    title, _, P = SECTIONS[s - 1]; W = sec_words(s); hyp = [norm(w["word"]) for w in W]; exp, own = [], []
    for j, p in enumerate(P): k = toks(p); exp += k; own += [j] * len(k)
    m = {a + k: b + k for a, b, z in difflib.SequenceMatcher(None, exp, hyp, autojunk=False).get_matching_blocks() for k in range(z)}; x = load(s); dur = len(x) / SR; ps, pe = [], []
    for j in range(len(P)): idx = [k for k in range(len(exp)) if own[k] == j and k in m]; ps.append(W[m[idx[0]]]["start"]); pe.append(W[m[idx[-1]]]["end"])
    ed = []
    for q, ph, sec in PAUSES:
        if q != s: continue
        pt = toks(ph); hit = [i for i in range(len(exp) - len(pt) + 1) if exp[i:i + len(pt)] == pt]; assert hit, (s, ph); k = hit[0] + len(pt) - 1
        while k not in m: k -= 1
        h = m[k]; c = quiet(x, W[h]["start"] + .12, W[h + 1]["start"] if h + 1 < len(W) else dur); ed.append((c, sec, ph))
    ed.sort(); parts, prev = [], 0.0
    for c, sec, ph in ed: parts += [x[int(prev * SR):int(c * SR)], np.zeros(int(sec * SR), np.float32)]; prev = c; L["edits"].append({"section": s, "secs": sec, "after": ph})
    parts.append(x[int(prev * SR):]); f = int(.006 * SR); r = np.linspace(0, 1, f, dtype=np.float32)
    for i, q in enumerate(parts):
        q = q.copy()
        if len(q) > 2 * f: q[:f] *= r if i else 1; q[-f:] *= r[::-1] if i < len(parts) - 1 else 1
        parts[i] = q
    seg = np.concatenate(parts); mp = lambda t: round(t_out + t + sum(z for c, z, _ in ed if c <= t), 3)
    for j in range(len(P)): L["paragraphs"].append({"id": f"{s}.{j}", "section": s, "start": mp(ps[j]), "end": mp(pe[j]), "text": P[j]})
    L["words"][str(s)] = [[w["word"], mp(w["start"]), mp(w["end"])] for w in W]; s0 = t_out; t_out += len(seg) / SR; L["sections"].append({"n": s, "title": title, "start": round(s0, 3), "end": round(t_out, 3)}); out.append(seg); g = SEC_GAP if s < NSEC else TAIL; out.append(np.zeros(int(g * SR), np.float32)); t_out += g
x = np.concatenate(out); L["total"] = round(len(x) / SR, 3)
with wave.open(SP5 + "/narration.wav", "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.clip(x, -32768, 32767).astype(np.int16).tobytes())
json.dump(L, open(SP5 + "/timeline.json", "w"), indent=0, ensure_ascii=False); print("total", f"{int(L['total'] // 60)}:{L['total'] % 60:04.1f}", [(q["title"], q["start"]) for q in L["sections"]])
