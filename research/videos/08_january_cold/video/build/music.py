"""Music and small sounds for the cold-start video: all made here from sine waves and noise, no samples, no licences needed. Mixed quietly under the voice.
music.py            writes SP5/final_audio.wav (stereo 48 kHz, -14 LUFS, true peak under -2 dB)
Sounds: a soft pulse that gets livelier as we climb the map, a tick for every city, a chime when an odd appears at the top, a coin, wind for the cold parts."""
import subprocess, json, re, sys, wave, numpy as np
from scipy.signal import butter, sosfilt
from base import *
SR = 48000; TL = json.load(open(SP5 + "/timeline.json")); DUR = TL["total"]; N = int(DUR * SR) + SR; rng = np.random.default_rng(8)
hz = lambda n: 440.0 * 2 ** ((n - 69) / 12)
def env(n, a, d, r=.0): t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / d)
def tone(f, n, h=((1, 1), (2, .3), (3, .12))): t = np.arange(n) / SR; return sum(g * np.sin(2 * np.pi * f * k * t) for k, g in h)
def put_(L, x, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i < 0 or i >= N: return
    n = min(len(x), N - i); L[0, i:i+n] += x[:n] * g * min(1, 1 - pan); L[1, i:i+n] += x[:n] * g * min(1, 1 + pan)
lp = lambda x, f: sosfilt(butter(2, f / (SR / 2), output="sos"), x); hp = lambda x, f: sosfilt(butter(2, f / (SR / 2), "high", output="sos"), x)
def shimmer(freq, d=1.2): n = int(d * SR); return tone(freq, n, ((1, 1), (2.76, .35), (5.4, .12))) * env(n, .003, d / 4.5)
def tick(): n = int(.05 * SR); return hp(rng.standard_normal(n), 2500) * env(n, .001, .008) * .5 + tone(1250, n) * env(n, .001, .012) * .35
def whoosh(d=.45): n = int(d * SR); t = np.linspace(0, 1, n); x = rng.standard_normal(n); y = lp(x, 900) * np.sin(np.pi * t) ** 2 + hp(lp(x, 4500), 1200) * np.sin(np.pi * t) ** 4 * .4; return y * .8
def coin_(): n = int(.9 * SR); return (tone(2093, n, ((1, 1), (1.503, .7), (2.62, .3))) * env(n, .001, .16)) * .7
def wind(d): n = int(d * SR); x = lp(rng.standard_normal(n), 520); x = hp(x, 90); t = np.arange(n) / SR; m = .55 + .45 * np.sin(2 * np.pi * .13 * t + 1) * np.sin(2 * np.pi * .31 * t); f = np.minimum(1, np.minimum(t / 1.2, (d - t) / 1.4)); return x * m * np.clip(f, 0, 1) * 2.2
def thud(): n = int(.7 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * (52 * t + 26 * np.exp(-t * 18) / 18 * 3)) * env(n, .004, .16)
if __name__ == "__main__":
    import shots as S
    sec = {x["n"]: x for x in TL["sections"]}; L = np.zeros((2, N), np.float64); BPM = 100; beat = 60 / BPM; bar = 4 * beat
    # chords per part: open and light for the climb, darker for Edmonton (Am F C G / Dm Bb F C / C G Am F)
    A = [[45, 57, 60, 64], [41, 57, 60, 65], [48, 55, 60, 64], [43, 55, 59, 62]]; B = [[38, 53, 57, 62], [46, 53, 58, 62], [41, 53, 57, 60], [36, 52, 55, 60]]; C = [[48, 55, 60, 64], [43, 55, 59, 62], [45, 57, 60, 64], [41, 57, 60, 65]]
    dark = (S.P("7.0"), sec[7]["end"]); n = int(bar * 1.35 * SR); k = 0; t = 0.0
    while t < DUR - .5:
        ch = (B if dark[0] <= t < dark[1] else C if t >= dark[1] else A)[k % 4]; e = np.ones(n); a = int(.5 * SR); e[:a] = np.linspace(0, 1, a) ** 1.5; e[-a:] = np.linspace(1, 0, a) ** 1.5; m = min(n, N - int(t * SR))
        for j, nt in enumerate(ch): x = sum(np.sin(2 * np.pi * hz(nt) * det * np.arange(n) / SR + rng.uniform(0, 6)) for det in (.9988, 1.0012)) * e * (.10 if j else .16); put_(L, lp(x, 1400), t, 1.0, (-.35, -.1, .2, .4)[j])
        # pulse: eighth notes, a little stronger as we climb
        climb = np.clip((t - S.P("2.1")) / (S.WT("3.4", "a coin flip") - S.P("2.1")), 0, 1) if S.P("2.0") <= t < S.P("4.0") else .35
        quiet = .35 if dark[0] <= t < dark[1] else 1.0
        for q in range(8):
            nt = ch[1 + (q * 2 + q // 3) % 3] + (12 if q % 4 == 2 else 0); m2 = int(.28 * SR); x = tone(hz(nt), m2, ((1, 1), (2, .25))) * env(m2, .004, .07); put_(L, x, t + q * beat / 2, (.05 + .06 * climb) * quiet, -.25 if q % 2 else .25)
        if quiet == 1.0:
            for q in range(4): put_(L, thud(), t + q * beat, (.05 + .05 * climb) if q % 2 == 0 else .02)
        t += bar; k += 1
    F = np.zeros((2, N), np.float64)      # the sounds
    STARTS = sorted(S.STOPS.items(), key=lambda q: q[1])
    for i, (c, ts) in enumerate(STARTS): put_(F, tick(), ts, .5); put_(F, shimmer(hz(60 + [0, 2, 4, 5, 7, 9, 11, 12, 14, 16, 17, 19, 24][i]), 1.0), ts + .02, .11)
    for v in S.build():
        nm = type(v).__name__
        if getattr(v, "trans", None) == "push": put_(F, whoosh(), v._start - .32, .16)
        if nm in ("CoinFlip",): [put_(F, coin_(), v._start + v.tc + q, .10 / (1 + i * .25)) for i, q in enumerate((0, .45, .95, 1.6, 2.5))]
        if nm == "CoinLand": put_(F, coin_(), v._start + v.tl, .22); put_(F, thud(), v._start + v.tl, .35)
        if nm == "Wall": [put_(F, tick(), v._start + v.ti + i * v.step, .16, rng.uniform(-.5, .5)) for i in range(31)]; put_(F, shimmer(hz(76)), v._start + v.t6, .10); put_(F, thud(), v._start + v.t2, .3)
        if nm == "NoneWall": [put_(F, shimmer(hz(64 + [0, 3, 5, 7, 10][i % 5]), .6), v._start + v.t10 + i * .05, .04, rng.uniform(-.5, .5)) for i in range(10)]
        if nm == "Years" and v.t0 >= 0: put_(F, shimmer(hz(69), 1.6), v._start + v.th, .12)
        if nm == "Report": [put_(F, tick(), v._start + q, .3) for q in v.tr]; put_(F, thud(), v._start + v.tr[2], .4); put_(F, shimmer(hz(76), 1.6), v._start + v.tr[2] + .05, .10)
        if nm == "Mild8": [put_(F, tick(), v._start + q, .35) for q in v.ts]
        if nm == "Fading": [put_(F, thud(), v._start + q, .10) for q in v.ts]
        if nm == "HighMap" and v.th is not None and v.th > 0: put_(F, thud(), v._start + v.th, .35)
        if nm == "Boards": put_(F, shimmer(hz(57), 1.5), v._start + v.t1 + .5, .12); put_(F, thud(), v._start + v.t2 + .5, .4)
    for a, b, g in ((S.WT("3.1", "in january of"), S.P("3.2"), .10), (S.WT("6.0", "in past januarys"), S.WT("6.0", "if you live there"), .10), (S.P("7.1"), S.P("7.2"), .16), (S.WT("8.0", "somewhere on the prairies"), S.WT("8.0", "shows up in"), .10)): put_(F, wind(b - a + 1.2), a - .3, g)
    m, f = L / np.abs(L).max(), F
    def wav(p, x): w = wave.open(p, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x.T, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    wav(SP5 + "/bed.wav", m * .5); wav(SP5 + "/fx.wav", f * .9); print("music and sounds:", round(DUR, 1), "s")
    if "mix" in sys.argv:
        # the voice is first brought to one level; the bed sits about 16 dB under it and drops a little more whenever the voice speaks
        lufs = lambda f: float(re.findall(r"I:\s+([-\d.]+) LUFS", subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", f, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1]); v, b = lufs(SP5 + "/narration.wav"), lufs(SP5 + "/bed.wav"); gv, gb = -16 - v, -32 - b
        flt = f"[0:a]volume={gv:.2f}dB,aformat=channel_layouts=stereo,asplit=2[v][k];[1:a]volume={gb:.2f}dB[b];[2:a]volume=-9dB[f];[b][k]sidechaincompress=threshold=0.03:ratio=3:attack=30:release=350[bd];[v][bd][f]amix=inputs=3:normalize=0,alimiter=limit=0.9[o]"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SP5 + "/narration.wav", "-i", SP5 + "/bed.wav", "-i", SP5 + "/fx.wav", "-filter_complex", flt, "-map", "[o]", "-ar", "48000", SP5 + "/mix_pre.wav"], check=True); print("voice", v, "LUFS, bed", b)
        r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", SP5 + "/mix_pre.wav", "-af", "loudnorm=I=-14:TP=-2.0:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr; j = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SP5 + "/mix_pre.wav", "-af", f"loudnorm=I=-14:TP=-2.0:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true", "-ar", "48000", SP5 + "/final_audio.wav"], check=True); print("mixed, input", j["input_i"], "LUFS")
