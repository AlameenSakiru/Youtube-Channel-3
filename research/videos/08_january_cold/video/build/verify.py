"""Checks on the finished MP4. verify.py format | picture | sync i/n"""
import sys, re, subprocess, difflib, numpy as np
from base import *
F = VID + "/cold_start_1080p.mp4"; run = lambda c: subprocess.run(c, capture_output=True, text=True); mode = sys.argv[1]; T = json.load(open(SP5 + "/timeline.json"))
if mode == "format":
    print(run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,width,height,r_frame_rate,nb_frames,sample_rate:format=duration,size", "-of", "default=nw=1", F]).stdout); e = run(["ffmpeg", "-hide_banner", "-nostats", "-i", F, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr; print(re.findall(r"I:\s+[-\d.]+ LUFS", e)[-1], "|", re.findall(r"Peak:\s+[-\d.]+ dBFS", e)[-1])
if mode == "picture":
    e = run(["ffmpeg", "-hide_banner", "-nostats", "-i", F, "-an", "-vf", "scale=320:-1,blackdetect=d=0.4:pix_th=0.06,freezedetect=n=0.0006:d=2.5", "-f", "null", "-"]).stderr; print("black:", re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", e)); print("picture standing still for 2.5 s or more:", list(zip(re.findall(r"freeze_start: ([\d.]+)", e), re.findall(r"freeze_duration: ([\d.]+)", e))))
if mode == "sync":
    import sherpa_onnx, soundfile as sf
    a, b = map(int, sys.argv[2].split("/")); M = "/tmp/claude-0/s/796822948610/scratchpad/voice/model/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8/"; r = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=M + "encoder.int8.onnx", decoder=M + "decoder.int8.onnx", joiner=M + "joiner.int8.onnx", tokens=M + "tokens.txt", num_threads=2, model_type="nemo_transducer")
    w = f"{SP5}/v{a}.wav"; run(["ffmpeg", "-v", "error", "-y", "-i", F, "-vn", "-ac", "1", "-ar", "16000", w]); x, sr = sf.read(w, dtype="float32"); n = lambda s: re.sub(r"[^a-z0-9']", "", s.lower().replace("ñ", "n").replace("é", "e")); D, tot = [], 0
    for p in T["paragraphs"][a::b]:
        W = [q for q in T["words"][str(p["section"])] if p["start"] - .01 <= q[1] <= p["end"] + .01]; t0 = max(0, p["start"] - .3); st = r.create_stream(); st.accept_waveform(sr, x[int(t0 * sr):int((p["end"] + .5) * sr)]); r.decode_stream(st); H = []
        for tok, t in zip(st.result.tokens, st.result.timestamps):
            if tok.startswith(" ") or not H: H.append([tok.strip(), t0 + t])
            else: H[-1][0] += tok
        A, B = [n(q[0]) for q in W], [n(q[0]) for q in H]; tot += len(A)
        for i, j, k in difflib.SequenceMatcher(None, A, B, autojunk=False).get_matching_blocks(): D += [H[j + q][1] - W[i + q][1] for q in range(k)]
    D = np.abs(np.array(D)); print(f"paragraphs {a + 1}, every {b}: {len(D)} of {tot} words heard again under the music; median difference {np.median(D):.2f} s, within 0.2 s {np.mean(D < .2):.1%}, largest {D.max():.2f} s")
