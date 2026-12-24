"""Generate a quiet ambient pad bed (original, synthesized here, no samples) and mix it under the narration.
Output: SP/final_audio.wav  (stereo 48 kHz, -14 LUFS integrated, true peak <= -1.5 dBTP)."""
import numpy as np, subprocess, json, sys, wave
from scipy.signal import butter, sosfilt, oaconvolve
from lib import SP

SR = 24000
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", SP + "/narration.wav"]))
N = int(dur * SR) + SR
rng = np.random.default_rng(29)

def hz(n):  # MIDI note -> Hz
    return 440.0 * 2 ** ((n - 69) / 12)
# D minor loop (the earlier videos used other keys): Dm  Bb  F  C  Dm  Gm  Bb  Asus4
CH = [[38, 50, 57, 62, 65], [46, 53, 58, 62, 65], [41, 53, 57, 60, 65], [36, 48, 55, 60, 64],
      [38, 50, 57, 62, 65], [43, 50, 55, 58, 62], [46, 53, 58, 62, 65], [45, 52, 57, 62, 64]]
CL, XF = 12.0, 4.5   # chord length, crossfade

def note(f, n, ph):
    t = np.arange(n) / SR
    out = np.zeros((2, n), np.float32)
    for h, g in ((1, 1.0), (2, 0.22), (3, 0.06)):
        for c, det in ((0, 0.9985), (1, 1.0015)):
            out[c] += g * np.sin(2*np.pi*f*h*det*t + ph[c] + h).astype(np.float32)
    lfo = 1 + 0.18*np.sin(2*np.pi*rng.uniform(0.04, 0.09)*t + rng.uniform(0, 6.28))
    return out * lfo.astype(np.float32)

SKIP = 'mixonly' in sys.argv      # reuse the music already made
if not SKIP:
    L = np.zeros((2, N), np.float32)
    seg = int((CL + XF) * SR); k = 0
    env = np.ones(seg, np.float32); r = int(XF * SR)
    env[:r] = np.sin(np.linspace(0, np.pi/2, r))**2; env[-r:] = np.cos(np.linspace(0, np.pi/2, r))**2
    t0 = 0.0
    while t0 < dur + CL:
        s0 = int(t0 * SR); chord = CH[k % len(CH)]
        n = min(seg, N - s0)
        if n <= 0: break
        acc = np.zeros((2, n), np.float32)
        for i, m in enumerate(chord):
            acc += (0.9 if i == 0 else 0.6) * note(hz(m), n, rng.uniform(0, 6.28, 2))[:, :n]
        L[:, s0:s0+n] += acc * env[:n]
        t0 += CL; k += 1
    # sparse, soft plucked notes from the same chords, one or two octaves up: a little movement without a beat
    PL = np.zeros((2, N), np.float32); t0 = 3.0; k = 0
    while t0 < dur - 8:
        chord = CH[int(t0 // CL) % len(CH)]; f = hz(int(rng.choice(chord[1:])) + 12*int(rng.integers(1, 3))); n = min(int(3.2*SR), N - int(t0*SR)); tt = np.arange(n)/SR
        e = np.exp(-tt/0.85)*(1 - np.exp(-tt/0.012)); w = (np.sin(2*np.pi*f*tt) + 0.25*np.sin(4*np.pi*f*tt + 0.4)).astype(np.float32)*e; p = rng.uniform(0.25, 0.75); s0 = int(t0*SR); PL[0, s0:s0+n] += w*(1-p); PL[1, s0:s0+n] += w*p
        t0 += float(rng.choice([1.5, 1.5, 3.0, 4.5])); k += 1
    L += 0.42*PL
    # sub drone on D1
    t = np.arange(N) / SR
    L += 0.5 * np.sin(2*np.pi*hz(26)*t).astype(np.float32) * (1 + 0.1*np.sin(2*np.pi*0.03*t)).astype(np.float32)
    # soft lowpass so the pad stays under the voice
    sos = butter(2, 1500, "low", fs=SR, output="sos")
    L = sosfilt(sos, L, axis=1).astype(np.float32)
    # simple stereo reverb: decaying-noise impulse response
    ir_n = int(3.5 * SR); dec = np.exp(-np.arange(ir_n) / (0.9 * SR)).astype(np.float32)
    IR = np.stack([rng.standard_normal(ir_n).astype(np.float32) * dec for _ in range(2)])
    IR /= np.sqrt((IR**2).sum(axis=1, keepdims=True))
    wet = np.stack([oaconvolve(L[c], IR[c])[:N] for c in range(2)]).astype(np.float32)
    M = 0.55 * L + 0.45 * wet
    # global shape: fade in, gentle lift in the final chapter, fade out with the picture
    g = np.ones(N, np.float32)
    fi = int(6 * SR); g[:fi] = np.linspace(0, 1, fi)**2
    end_ch = float(sys.argv[1]) if len(sys.argv) > 1 else dur - 60
    a = int(end_ch * SR); g[a:] *= np.linspace(1, 1.4, N - a)
    fo0 = int((dur - 4.0) * SR); g[fo0:] *= np.linspace(1, 0, N - fo0)**2
    M *= g
    M /= np.abs(M).max() + 1e-9; M *= 0.5
    with wave.open(SP + "/music_raw.wav", "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((M.T * 32767).astype(np.int16).tobytes())
    print("music written", dur)

# --- mix: music at about -27 LUFS, ducked under the voice, then normalise the whole mix to -14 LUFS
def run(cmd): return subprocess.run(cmd, capture_output=True, text=True)
fc = ("[0:a]pan=stereo|c0=c0|c1=c0,asplit=2[v][sc];"
      "[1:a]aresample=48000,loudnorm=I=-26.5:TP=-6:LRA=7[m];"
      "[m][sc]sidechaincompress=threshold=0.05:ratio=2.5:attack=150:release=1500:makeup=1[md];"
      "[v][md]amix=inputs=2:normalize=0:duration=first[mix]")
r = run(["ffmpeg", "-v", "error", "-y", "-i", SP + "/narration.wav", "-i", SP + "/music_raw.wav", "-filter_complex", fc,
         "-map", "[mix]", "-ar", "48000", "-c:a", "pcm_s24le", SP + "/mix_pre.wav"]); assert r.returncode == 0, r.stderr
r = run(["ffmpeg", "-nostats", "-i", SP + "/mix_pre.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"])
js = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}")+1])
af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}"
      f":measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true,aresample=48000")
r = run(["ffmpeg", "-v", "error", "-y", "-i", SP + "/mix_pre.wav", "-af", af, "-c:a", "pcm_s16le", SP + "/final_audio.wav"]); assert r.returncode == 0, r.stderr
print("final_audio.wav written", js["input_i"], js["input_tp"])
