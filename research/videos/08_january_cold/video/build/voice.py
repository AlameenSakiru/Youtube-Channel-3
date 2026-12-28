"""Takes the narrator's recording (one long MP3, or one file per section), checks every word against NARRATION.txt and cuts it into the sections of content.py.
voice.py FILE.mp3      Writes voice/01.mp3 and so on, voice/word_timings.json and a report. Transcription is done on this machine (sherpa-onnx, NVIDIA Parakeet TDT 0.6b v2)."""
import sys, os, re, json, subprocess, difflib, glob, numpy as np
from base import *
from content import SECTIONS, NSEC
VOICE = "/home/user/Youtube-Channel-3/research/videos/08_january_cold/voice/"; os.makedirs(VOICE, exist_ok=True); M = "/tmp/claude-0/s/796822948610/scratchpad/voice/model/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8/"; T = SP5 + "/voice"; os.makedirs(T, exist_ok=True)
SRC = sys.argv[1:]
if len(SRC) > 1:      # several files: join them in order
    open(T + "/l.txt", "w").write("".join(f"file '{os.path.abspath(f)}'\n" for f in sorted(SRC))); subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", T + "/l.txt", "-c:a", "libmp3lame", "-q:a", "2", T + "/joined.mp3"], check=True); F = T + "/joined.mp3"
else: F = SRC[0]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", F, "-ac", "1", "-ar", "16000", T + "/full.wav"], check=True); e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", T + "/full.wav", "-af", "silencedetect=noise=-38dB:d=0.12", "-f", "null", "-"], capture_output=True, text=True).stderr; sil = [(float(b) - float(d), float(b)) for b, d in re.findall(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)", e)]
import sherpa_onnx, soundfile as sf
rec = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=M + "encoder.int8.onnx", decoder=M + "decoder.int8.onnx", joiner=M + "joiner.int8.onnx", tokens=M + "tokens.txt", num_threads=4, model_type="nemo_transducer"); a, sr = sf.read(T + "/full.wav", dtype="float32"); DUR = len(a) / sr; cuts = [0.0]
for s, b in sil:
    if b - s >= .25 and (s + b) / 2 - cuts[-1] >= 14: cuts.append((s + b) / 2)
cuts.append(DUR); W = []
for s, b in zip(cuts, cuts[1:]):
    st = rec.create_stream(); st.accept_waveform(sr, a[int(s * sr):int(b * sr)]); rec.decode_stream(st); cur = None
    for tok, t in zip(st.result.tokens, st.result.timestamps):
        if tok.startswith(" ") or cur is None:
            if cur: W.append(cur)
            cur = [tok.strip(), s + t, s + t + .06]
        else: cur[0] += tok; cur[2] = s + t + .06
    if cur: W.append(cur)
ONE = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split(); TEN = "x x twenty thirty forty fifty sixty seventy eighty ninety".split(); ORD = {"one": "first", "two": "second", "three": "third", "five": "fifth", "eight": "eighth", "nine": "ninth", "twelve": "twelfth"}
def num(n): return [ONE[n]] if n < 20 else [TEN[n // 10]] + ([ONE[n % 10]] if n % 10 else []) if n < 100 else [ONE[n // 100], "hundred"] + (num(n % 100) if n % 100 else []) if n < 1000 else num(n // 1000) + ["thousand"] + (num(n % 1000) if n % 1000 else [])
def spell(w):
    """The transcriber writes 31, 11th, 45.9, 6:44, 12,000 or 50-50; the script writes words."""
    q = w.strip(".,?!;:\"”“'").replace("−", "-").replace("%", "").replace("°", "")
    if not re.search(r"\d", q): return [w]
    if re.fullmatch(r"20\d\d", q): return ["twenty"] + num(int(q[2:]))
    if re.fullmatch(r"19[1-9]\d", q): return ["nineteen"] + num(int(q[2:]))
    m = re.fullmatch(r"(\d+)(?:st|nd|rd|th)", q)
    if m: k = num(int(m[1])); return k[:-1] + [ORD.get(k[-1], k[-1][:-1] + "ieth" if k[-1].endswith("y") else k[-1] + "th")]
    m = re.fullmatch(r"(\d{1,2})[:.](\d\d)", q)
    if m: return num(int(m[1])) + num(int(m[2]))
    m = re.fullmatch(r"-?(\d+)\.(\d)", q)
    if m: return (["minus"] if q[0] == "-" else []) + num(int(m[1])) + ["point"] + num(int(m[2]))
    out = []
    for z in re.split(r"[-–/]", q):
        z = z.replace(",", "")
        if z.isdigit() and int(z) < 10 ** 6: out += num(int(z))
        elif z: out.append(z)
    return out or [w]
W = [[q, a0 + (b0 - a0) * i / len(k), a0 + (b0 - a0) * (i + 1) / len(k)] for j, (w, a0, b0) in enumerate(W) for k in [spell(w)] for b0 in [max(b0, min(a0 + .19 * len(k), W[j + 1][1] if j + 1 < len(W) else a0 + .6))] for i, q in enumerate(k)]
norm = lambda w: re.sub(r"[^a-z0-9']", "", w.lower().replace("ñ", "n").replace("é", "e").replace("’", "'")); paras = [(k, p) for k in range(NSEC) for p in SECTIONS[k][2]]
sw = [(norm(r), i, r) for i, (k, p) in enumerate(paras) for r in re.split(r"[\s\-–]+", p) if norm(r)]; aw = [(norm(q), s, b, w) for w, s, b in W for q in re.split(r"[\-–]+", w) if norm(q)]; ops = difflib.SequenceMatcher(None, [x[0] for x in sw], [x[0] for x in aw], autojunk=False).get_opcodes(); s2a = {i1 + k: j1 + k for t, i1, i2, j1, j2 in ops if t == "equal" for k in range(i2 - i1)}
print(f"length {int(DUR // 60)}:{DUR % 60:04.1f} | script words {len(sw)}, heard {len(aw)}, matched {len(s2a)} = {len(s2a) / len(sw):.1%} | {len(sw) / DUR * 60:.0f} words a minute"); print("DIFFERENT (script -> heard):")
for t, i1, i2, j1, j2 in ops:
    if t != "equal": ts = aw[min(j1, len(aw) - 1)][1]; print(f"  {int(ts // 60)}:{ts % 60:04.1f} {' '.join(x[2] for x in sw[i1:i2])!r} -> {' '.join(x[3] for x in aw[j1:j2])!r}")
first = {}; [first.setdefault(paras[i][0], n) for n, (_, i, _) in enumerate(sw)]
def st_(i):
    while i not in s2a: i += 1
    return aw[s2a[i]][1]
def en_(i):
    while i not in s2a: i -= 1
    return aw[s2a[i]][2]
C = [0.0]
for k in range(1, NSEC): ws, pe = st_(first[k]), en_(first[k] - 1); c = [(s, b) for s, b in sil if s >= pe - .6 and b <= ws + .6] or [(pe, ws)]; s, b = max(c, key=lambda x: x[1] - x[0]); C.append((s + b) / 2)
C.append(DUR)
for k in range(NSEC): subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{C[k]:.3f}", "-to", f"{C[k + 1]:.3f}", "-i", F, "-c", "copy", f"{VOICE}{k + 1:02d}.mp3"], check=True); print(f"{k + 1:02d} {SECTIONS[k][0]:28s} {C[k + 1] - C[k]:6.1f} s")
json.dump({"source": os.path.basename(SRC[0]), "words": W, "section_cuts": C}, open(VOICE + "word_timings.json", "w"))
# Regina must rhyme with China: compare the first resonance of its stressed vowel with the narrator's own "eye" and "ee" words
from scipy.signal import resample_poly, lfilter
x = resample_poly(a, 11, 16); fs = 11000
def lpcf(q, o):
    q = lfilter([1, -.97], [1], q) * np.hamming(len(q)); r = np.correlate(q, q, "full")[len(q) - 1:len(q) + o]
    if r[0] < 1e-8: return None
    R = np.array([[r[abs(i - j)] for j in range(o)] for i in range(o)]); c = np.linalg.solve(R + 1e-8 * r[0] * np.eye(o), r[1:o + 1]); z = np.roots(np.r_[1, -c]); z = z[z.imag > .01]; f = np.angle(z) * fs / 2 / np.pi; b = -np.log(abs(z)) * fs / np.pi; f = sorted(v for v, w in zip(f, b) if w < 400 and v > 200); return f[:2] if len(f) >= 2 else None
def f1(i):
    s, b = W[i][1], min(W[i + 1][1] if i + 1 < len(W) else W[i][2] + .3, W[i][1] + .8); o = []
    for t in np.arange(s, b, .01):
        q = x[int(t * fs):int((t + .03) * fs)]
        if len(q) < 300 or 20 * np.log10(np.sqrt(np.mean(q ** 2)) + 1e-9) < -26: continue
        c = [v for k in (10, 11, 12, 13) for v in [lpcf(q, k)] if v]
        if len(c) >= 3: o.append(float(np.median([v[0] for v in c])))
    return round(max(o)) if o else None
idx = lambda *w: [i for i, q in enumerate(W) if norm(q[0]) in w]; print("highest first resonance (Hz) | eye words:", [f1(i) for i in idx("five", "nine", "times", "night", "like", "why")[:8]], "| ee words:", [f1(i) for i in idx("three", "week", "see", "degrees")[:8]], "| Regina and what stands in its place:", [(W[i][0], f1(i), f"{W[i][1]:.1f}s") for i, q in enumerate(W) if norm(q[0]).startswith(("reg", "raj", "rej", "reji"))])
print("NOAA heard as:", [q[0] for q in W if norm(q[0]).startswith("noa")], "| Montréal:", [q[0] for q in W if norm(q[0]).startswith("mont")])
