"""Renders the video. render.py stills [end|TIME ...] | full [processes] [from-to,...] | join | silent"""
import sys, os, subprocess, time, bisect
from multiprocessing import Process
from PIL import Image, ImageDraw
from base import *
import vis
from vis import fade, ease, cached, paste, T, INK2
import shots as S
from scenes import ladder
import scenes2
XF, PUSH = .22, .30
SH = S.build(); STARTS = [v._start for v in SH]; TOTAL = S.TOTAL; NFR = int(round(TOTAL * FPS)); OUT = VID + "/cold_start_1080p.mp4"
def credit_tile(text):
    def mk():
        f = font(REG, 21); d = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
        while d.textlength(text, font=f) > 1840 and f.size > 14: f = font(REG, f.size - 1)
        tw = int(d.textlength(text, font=f)) + 24; im = Image.new("RGBA", (tw, 34), (0, 0, 0, 0)); dd = ImageDraw.Draw(im); dd.rounded_rectangle((0, 0, tw-1, 33), radius=6, fill=(8, 14, 24, 150)); dd.text((12, 17), text, font=f, fill=(243, 239, 230, 225), anchor="lm"); return im
    return cached(("cr", text), mk)
def ladder_on(Tm): return S.LADDER_ON[0] - .1 <= Tm < S.LADDER_ON[1] and not any(a <= Tm < b for a, b in S.LADDER_OFF)
def shot_frame(i, Tm):
    v = SH[i]; t = max(0.0, Tm - v._start); dur = v._end - v._start; im = v.frame(t, dur)
    if im.mode != "RGB": im = im.convert("RGB")
    if type(v).__name__ in ("Boards", "Moves", "Rank", "Flat", "CalDots", "ColdWeek", "Grid5", "Waves", "Rings", "LadderBig", "NoneWall", "Years", "Eight", "Highs", "Heat", "Months", "Fork", "SixRuns", "UsualNow", "Nine", "EdmLine", "Up404", "Fading", "Card78", "Report", "Mild8", "NoneBars"): im = vis.camera(im, t, dur, 1.0, 1.045)      # charts never stand still
    if getattr(v, "credit", None): tile = credit_tile(v.credit); paste(im, tile, ((20 if type(v).__name__ in ("Rung", "RungU", "Pair") else W - tile.width - 20), H - 40), 1.0)
    return im
def frame_at(Tm):
    i = bisect.bisect_right(STARTS, Tm) - 1; im = shot_frame(i, Tm)
    if i + 1 < len(SH):
        push = getattr(SH[i+1], "trans", None) == "push"; d = PUSH if push else XF; q = (Tm - (SH[i+1]._start - d)) / d
        if q > 0:
            nx = shot_frame(i+1, Tm)
            if push: o = int(H * ease(q)); c = Image.new("RGB", (W, H)); c.paste(im, (0, o)); c.paste(nx, (0, o - H)); im = c      # we climb: the next city comes in from above
            else: im = Image.blend(im, nx, ease(q))
    v = SH[bisect.bisect_right(STARTS, Tm + PUSH) - 1]
    if ladder_on(Tm) and type(v).__name__ in ("Rung", "RungU", "Pair"): ladder(im, Tm, S.STOPS, S.LADDER_ON[0] - .4, 1e9)
    if Tm > TOTAL - 1.0: im = Image.blend(im, Image.new("RGB", (W, H)), ease((Tm - (TOTAL - 1.0)) / 1.0))
    return im
P5 = 300
def worker(k, jobs, outdir):
    t0 = time.time()
    for n, f0, f1 in jobs:
        fn = f"{outdir}/part{n:03d}.mp4"; p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-g", "60", "-threads", "1", fn + ".tmp.mp4"], stdin=subprocess.PIPE)
        for f in range(f0, f1): p.stdin.write(frame_at(f / FPS).tobytes())
        p.stdin.close(); assert p.wait() == 0; os.replace(fn + ".tmp.mp4", fn); print(f"[w{k}] piece {n} done, {time.time()-t0:.0f}s", flush=True)
def final(audio=SP5 + "/final_audio.wav", out=OUT):
    outdir = SP5 + "/parts"; n = (NFR + P5 - 1)//P5; open(outdir + "/list.txt", "w").write("".join(f"file 'part{k:03d}.mp4'\n" for k in range(n))); a = ["-i", audio, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest"] if audio else []
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", outdir + "/list.txt", *a, "-c:v", "copy", "-movflags", "+faststart", out], check=True); print("wrote", out, round(os.path.getsize(out) / 1e6, 1), "MB")
if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "full"
    if mode == "stills":
        d = f"{SP5}/{os.environ.get('STILLS', 'stills')}"; os.makedirs(d, exist_ok=True); end = "end" in sys.argv; part = next((a[4:] for a in sys.argv if a.startswith("part")), None); ts = [(None, float(x)) for x in sys.argv[2:] if x.replace(".", "").isdigit()] or [(i, (v._end - PUSH - .25) if end else v._start + .6 * (v._end - v._start)) for i, v in enumerate(SH)]
        if part: a, b = map(int, part.split("/")); ts = ts[a::b]
        for i, Tm in ts: frame_at(Tm).resize((960, 540), Image.LANCZOS).save(f"{d}/{'e' if end else 'm'}_{(i if i is not None else 0):02d}_{Tm:06.1f}.jpg", quality=88)
        print(len(ts), "stills"); sys.exit()
    if mode == "join": final(); sys.exit()
    if mode == "silent": final(None, SP5 + "/preview_silent.mp4"); sys.exit()
    nproc = int(sys.argv[2]) if len(sys.argv) > 2 else 4; outdir = SP5 + "/parts"; os.makedirs(outdir, exist_ok=True); J = [(n, n*P5, min(NFR, (n+1)*P5)) for n in range((NFR + P5 - 1)//P5)]
    if len(sys.argv) > 3: J = [j for j in J if any(a*FPS < j[2] and b*FPS > j[1] for a, b in (map(float, x.split("-")) for x in sys.argv[3].split(",")))]
    procs = [Process(target=worker, args=(k, J[k::nproc], outdir)) for k in range(nproc)]; [p.start() for p in procs]; [p.join() for p in procs]; assert all(p.exitcode == 0 for p in procs)
