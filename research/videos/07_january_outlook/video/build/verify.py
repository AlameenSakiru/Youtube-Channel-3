"""Checks on the finished MP4: format, loudness, black or frozen stretches, and whether the words are heard where the storyboard expects them. verify.py [format|sync]"""
import sys, json, re, subprocess, difflib, numpy as np
from lib import *
F = REPO + "/january_outlook_1080p.mp4"; T = json.load(open(SP + "/timeline.json")); mode = sys.argv[1]
run = lambda c: subprocess.run(c, capture_output=True, text=True)
if mode == "format":
    print(run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,width,height,r_frame_rate,nb_frames,sample_rate:format=duration,size", "-of", "default=nw=1", F]).stdout); e = run(["ffmpeg", "-hide_banner", "-nostats", "-i", F, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr; print(re.findall(r"I:\s+[-\d.]+ LUFS", e)[-1], "|", re.findall(r"Peak:\s+[-\d.]+ dBFS", e)[-1])
if mode == "picture":
    e = run(["ffmpeg", "-hide_banner", "-nostats", "-i", F, "-an", "-vf", "scale=320:-1,blackdetect=d=0.4:pix_th=0.06,freezedetect=n=0.0006:d=4", "-f", "null", "-"]).stderr; print("black:", re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", e)); print("still picture for 4 s or more:", list(zip(re.findall(r"freeze_start: ([\d.]+)", e), re.findall(r"freeze_duration: ([\d.]+)", e))))
if mode == "sync":
    import sherpa_onnx, soundfile as sf
    a, b = map(int, sys.argv[2].split("/")); M = "/tmp/claude-0/s/796822948610/scratchpad/voice/model/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8/"; r = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=M+"encoder.int8.onnx", decoder=M+"decoder.int8.onnx", joiner=M+"joiner.int8.onnx", tokens=M+"tokens.txt", num_threads=2, model_type="nemo_transducer")
    w = f"{SP}/v{a}.wav"; run(["ffmpeg", "-v", "error", "-y", "-i", F, "-vn", "-ac", "1", "-ar", "16000", w]); x, sr = sf.read(w, dtype="float32"); n = lambda s: re.sub(r"[^a-z0-9']", "", s.lower().replace("ñ", "n").replace("é", "e")); D = []; miss = 0; tot = 0
    for s in T["sections"][a::b]:
        W = T["words"][str(s["n"])]; P = [p for p in T["paragraphs"] if p["section"] == s["n"]]; H = []
        for p in P:
            t0 = max(0, p["start"] - 0.3); st = r.create_stream(); st.accept_waveform(sr, x[max(0, int((t0 - 1.1)*sr)):int((p["end"] - 0.6)*sr)]); r.decode_stream(st); cur = None
            for tok, t in zip(st.result.tokens, st.result.timestamps):
                if tok.startswith(" ") or cur is None: cur = [tok.strip(), max(t0, 1.1) + t]; H.append(cur)
                else: cur[0] += tok
        A, B = [n(q[0]) for q in W], [n(q[0]) for q in H]; tot += len(A)
        for i, j, k in difflib.SequenceMatcher(None, A, B, autojunk=False).get_matching_blocks():
            for q in range(k): D.append(H[j+q][1] - W[i+q][1])
    D = np.abs(np.array(D)); print(f"sections {a+1}, every {b}: {len(D)} of {tot} words heard again; median difference {np.median(D):.2f} s, within 0.15 s {np.mean(D < .15):.1%}, largest {D.max():.2f} s")
