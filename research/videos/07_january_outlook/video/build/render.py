"""Renders the video. render.py stills [end|TIME ...] | full [processes]"""
import sys, os, subprocess, time, bisect
from multiprocessing import Process
from PIL import Image, ImageDraw
from lib import *
import vis
from vis import fade, ease, cached, paste, T, INK2
import shots as S
XF = 0.35
TRIM = 33      # frames cut from the start (1.1 s of silence)
SH = S.build(); STARTS = [v._start for v in SH]; TOTAL = S.TOTAL; NFR = int(round(TOTAL * FPS))
def lt_tile(text):
    def mk():
        f = font(SEMI, 36); d = ImageDraw.Draw(Image.new("RGBA", (10, 10))); tw = int(d.textlength(text, font=f) + 3*len(text)); im = Image.new("RGBA", (tw + 70, 78), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
        dd.rounded_rectangle((0, 0, im.width-1, 77), radius=8, fill=hexrgb(NAVY, 228)); dd.rectangle((0, 0, 8, 77), fill=hexrgb(AMBER)); x = 34
        for ch in text: dd.text((x, 39), ch, font=f, fill=hexrgb(CREAM), anchor="lm"); x += d.textlength(ch, font=f) + 3
        return im
    return cached(("lt", text), mk)
def credit_tile(text):
    def mk():
        f = font(REG, 21); d = ImageDraw.Draw(Image.new("RGBA", (10, 10))); tw = int(d.textlength(text, font=f)) + 24; im = Image.new("RGBA", (tw, 34), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
        dd.rounded_rectangle((0, 0, tw-1, 33), radius=6, fill=(8, 14, 24, 130)); dd.text((12, 17), text, font=f, fill=(243, 239, 230, 215), anchor="lm"); return im
    return cached(("cr", text), mk)
def shot_frame(i, Tm):
    v = SH[i]; t = max(0.0, Tm - v._start); dur = v._end - v._start; im = v.frame(t, dur)
    if im.mode != "RGB": im = im.convert("RGB")
    if getattr(v, "lt", None):
        a = fade(t, v.lt_at, 0.45, max(v.lt_at + 1.4, dur - 0.5), d_out=0.35); tile = lt_tile(v.lt); paste(im, tile, (80 - 30*(1-a), H - 190), a)
    if getattr(v, "credit", None): tile = credit_tile(v.credit); paste(im, tile, (W - tile.width - 24, H - 44), 1.0)
    return im
def frame_at(Tm):
    i = bisect.bisect_right(STARTS, Tm) - 1; im = shot_frame(i, Tm)
    if i + 1 < len(SH) and Tm > SH[i+1]._start - XF: im = Image.blend(im, shot_frame(i+1, Tm), ease((Tm - (SH[i+1]._start - XF)) / XF))
    if Tm < 0.5: im = Image.blend(Image.new("RGB", (W, H)), im, ease(Tm/0.5))
    if Tm > TOTAL - 1.2: im = Image.blend(im, Image.new("RGB", (W, H)), ease((Tm - (TOTAL - 1.2))/1.2))
    return im
def worker(k, jobs, outdir):
    """Each job is a short piece; the pieces are shared out so that all processes finish together."""
    t0 = time.time()
    for n, f0, f1 in jobs:
        fn = f"{outdir}/part{n:03d}.mp4"
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-g", "60", "-threads", "1", fn + ".tmp.mp4"], stdin=subprocess.PIPE)
        for f in range(f0, f1): p.stdin.write(frame_at(f / FPS).tobytes())
        p.stdin.close(); assert p.wait() == 0; os.replace(fn + ".tmp.mp4", fn); print(f"[w{k}] piece {n} done, {time.time()-t0:.0f}s", flush=True)
def final():
    outdir = SP + "/parts"; P = 300; n = (NFR + P - 1)//P
    with open(outdir + "/list.txt", "w") as f: f.write("".join(f"file 'part{k:03d}.mp4'\n" for k in range(n)))
    out = REPO + "/january_outlook_1080p.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", outdir + "/list.txt", "-ss", f"{TRIM/FPS:.4f}", "-i", SP + "/final_audio.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest", out], check=True); print("wrote", out)
if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "full"
    if mode == "stills":
        os.makedirs(SP + "/stills", exist_ok=True); end = "end" in sys.argv; part = next((a[4:] for a in sys.argv if a.startswith("part")), None); ts = [(None, float(x)) for x in sys.argv[2:] if x.replace(".", "").isdigit()] or [(i, (v._end - XF - 0.35) if end else v._start + 0.6*(v._end - v._start)) for i, v in enumerate(SH)]
        if part: a, b = map(int, part.split("/")); ts = ts[a::b]
        for i, Tm in ts: frame_at(Tm).resize((960, 540), Image.LANCZOS).save(f"{SP}/{os.environ.get("STILLS", "stills")}/{'e' if end else 'm'}_{(i if i is not None else 0):02d}_{Tm:06.1f}.jpg", quality=88)
        print(len(ts), "stills"); sys.exit()
    if mode == "join": final(); sys.exit()
    nproc = int(sys.argv[2]) if len(sys.argv) > 2 else 4; outdir = SP + "/parts"; os.makedirs(outdir, exist_ok=True); P = 300; J = [(n, n*P if n else TRIM, min(NFR, (n+1)*P)) for n in range((NFR + P - 1)//P)]
    if len(sys.argv) > 3: J = [j for j in J if any(a*FPS < j[2] and b*FPS > j[1] for a, b in (map(float, x.split("-")) for x in sys.argv[3].split(",")))]      # only the pieces that contain these times
    procs = [Process(target=worker, args=(k, J[k::nproc], outdir)) for k in range(nproc)]; [p.start() for p in procs]; [p.join() for p in procs]; assert all(p.exitcode == 0 for p in procs); final()
