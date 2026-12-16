import sys, os, subprocess, time, bisect
from multiprocessing import Process
from PIL import Image, ImageDraw
from lib import *
import vis
from vis import fade, ease, cached, text_tile, paste
import shots as S

XF = 0.5  # crossfade seconds
SH = S.build()
STARTS = [v._start for v in SH]
TOTAL = S.TOTAL
NFR = int(round(TOTAL * FPS))

def lt_tile(text):
    def mk():
        f = font(SEMI, 34); d = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
        tw = int(d.textlength(text, font=f) + 3*len(text))
        im = Image.new("RGBA", (tw + 70, 74), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
        dd.rounded_rectangle((0, 0, im.width-1, 73), radius=8, fill=hexrgb(NAVY, 225))
        dd.rectangle((0, 0, 8, 73), fill=hexrgb(AMBER))
        x = 34
        for ch in text:
            dd.text((x, 37), ch, font=f, fill=hexrgb(CREAM), anchor="lm"); x += d.textlength(ch, font=f) + 3
        return im
    return cached(("lt", text), mk)

def credit_tile(text):
    def mk():
        f = font(REG, 21); d = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
        tw = int(d.textlength(text, font=f)) + 24
        im = Image.new("RGBA", (tw, 34), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
        dd.rounded_rectangle((0, 0, tw-1, 33), radius=6, fill=(8, 14, 24, 120))
        dd.text((12, 17), text, font=f, fill=(243, 239, 230, 215), anchor="lm")
        return im
    return cached(("cr", text), mk)

def chap_tile(n, title):
    def mk():
        f1 = font(BLACK, 30); f2 = font(SEMI, 30)
        a = f"{n-1:02d}"; b = title.upper()
        d = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
        w = int(d.textlength(a, font=f1) + 24 + d.textlength(b, font=f2) + len(b)*2) + 40
        im = Image.new("RGBA", (w, 56), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
        dd.rounded_rectangle((0, 0, w-1, 55), radius=8, fill=hexrgb(NAVY, 200))
        dd.text((20, 28), a, font=f1, fill=hexrgb(AMBER), anchor="lm")
        x = 20 + d.textlength(a, font=f1) + 24
        for ch in b:
            dd.text((x, 28), ch, font=f2, fill=hexrgb(CREAM), anchor="lm"); x += d.textlength(ch, font=f2) + 2
        return im
    return cached(("ch", n), mk)

def shot_frame(i, T):
    v = SH[i]; t = max(0.0, T - v._start); dur = v._end - v._start
    im = v.frame(t, dur)
    if im.mode != "RGB": im = im.convert("RGB")
    if getattr(v, "lt", None):
        a = fade(t, v.lt_at, 0.5, max(v.lt_at + 2.0, dur - 0.6), d_out=0.4)
        if a > 0:
            tile = lt_tile(v.lt); paste(im, tile, (80 - 30*(1-a), H - 190), a)
    cr = getattr(v, "credit", None)
    if cr:
        tile = credit_tile(cr); paste(im, tile, (W - tile.width - 24, H - 52), 1.0)
    return im

def frame_at(T):
    i = bisect.bisect_right(STARTS, T) - 1
    im = shot_frame(i, T)
    if i + 1 < len(SH):
        nxt = SH[i+1]._start
        if T > nxt - XF:
            b = ease((T - (nxt - XF)) / XF)
            im = Image.blend(im, shot_frame(i+1, T), b)
    # chapter tag (not on chapter 1)
    for (cs, n, title) in S.CHAPTERS:
        if n > 1 and cs - 0.2 <= T < cs + 5.0:
            a = fade(T, cs, 0.5, cs + 4.4)
            paste(im, chap_tile(n, title), (60, 50), a)
    # fade from / to black
    if T < 0.6: im = Image.blend(Image.new("RGB", (W, H)), im, ease(T/0.6))
    if T > TOTAL - 1.2: im = Image.blend(im, Image.new("RGB", (W, H)), ease((T - (TOTAL - 1.2))/1.2))
    return im

def worker(k, f0, f1, outdir):
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-g", "60", "-threads", "1", f"{outdir}/part{k:02d}.mp4"]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0 = time.time()
    for f in range(f0, f1):
        p.stdin.write(frame_at(f / FPS).tobytes())
        if (f - f0) % 900 == 0:
            print(f"[w{k}] {f-f0}/{f1-f0} frames, {time.time()-t0:.0f}s", flush=True)
    p.stdin.close(); p.wait()
    print(f"[w{k}] done {time.time()-t0:.0f}s", flush=True)

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "full"
    if mode == "stills":
        os.makedirs(SP + "/stills", exist_ok=True)
        ts = [float(x) for x in sys.argv[2:]] or [v._start + 0.6*(v._end - v._start) for v in SH]
        for T in ts:
            frame_at(T).resize((960, 540)).save(f"{SP}/stills/f_{T:08.2f}.jpg", quality=85)
        print(len(ts), "stills"); sys.exit()
    nproc = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    outdir = SP + "/parts"; os.makedirs(outdir, exist_ok=True)
    # split into chunks on 2-second boundaries
    edges = [round(NFR * k / nproc / 60) * 60 for k in range(nproc)] + [NFR]
    procs = [Process(target=worker, args=(k, edges[k], edges[k+1], outdir)) for k in range(nproc)]
    for p in procs: p.start()
    for p in procs: p.join()
    with open(outdir + "/list.txt", "w") as f:
        for k in range(nproc): f.write(f"file 'part{k:02d}.mp4'\n")
    out = REPO + "/ice_road_draft_1080p.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", outdir + "/list.txt", "-i", SP + "/narration.wav",
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "pan=stereo|c0=c0|c1=c0,loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=-14.06:measured_TP=-0.10:measured_LRA=2.60:measured_thresh=-24.43:offset=0.03:linear=true,aresample=48000",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-movflags", "+faststart", "-shortest", out], check=True)
    print("wrote", out)
