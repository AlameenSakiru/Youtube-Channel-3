"""Turns the hourly satellite stack into a smooth clip with Canada's borders, cities and a clock. Motion between the hourly pictures follows the clouds (optical flow); every hourly picture itself is real.
Usage: satellite_clip.py stack.npz YYYYMMDDHH out.mp4 seconds"""
import sys, os, subprocess, datetime as dt, time
import numpy as np, cv2
from multiprocessing import Pool
from PIL import Image, ImageDraw
sys.path.insert(0, "/home/user/Youtube-Channel-3/scripts")
import satellite_loop as S
from lib import *
import maps as M
cv2.setNumThreads(1)
STACK, T0, OUT, SEC = sys.argv[1], dt.datetime.strptime(sys.argv[2], "%Y%m%d%H"), sys.argv[3], float(sys.argv[4])
Z = np.load(STACK); V = Z["v"].astype(np.float32); WT = Z["w"].astype(np.float32); N = len(V); FPS = 30; F = int(SEC * FPS)
to8 = lambda a: (np.clip((a - 208) / (258 - 208), 0, 1) * 255).astype(np.uint8)
L = np.asarray(Image.open(M.ASSETS + "/canada_lines.png").resize((1920, 1080), Image.LANCZOS)).astype(np.float32) / 255; CA = np.asarray(Image.open(M.ASSETS + "/canada_ca.png").resize((1920, 1080), Image.LANCZOS)).astype(np.float32) / 255
YY, XX = np.mgrid[0:1080, 0:1920].astype(np.float32)
def flow(k):
    a, b = (cv2.resize(to8(V[i]), (960, 540), interpolation=cv2.INTER_AREA) for i in (k, k + 1)); d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); f = d.calc(a, b, None); g = d.calc(b, a, None)
    return [cv2.GaussianBlur(cv2.resize(q, (1920, 1080)) * 2, (0, 0), 6) for q in (f, g)]
CITY = [("Vancouver", 49.25, -123.1, "l"), ("Edmonton", 53.55, -113.5, "r"), ("Winnipeg", 49.9, -97.1, "r"), ("Toronto", 43.65, -79.4, "l"), ("Montréal", 45.5, -73.6, "r"), ("Halifax", 44.65, -63.6, "r"), ("Whitehorse", 60.72, -135.05, "r"), ("Iqaluit", 63.75, -68.5, "r")]
def label():
    im = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = font(BOLD, 27)
    for n, la, lo, side in CITY:
        x, y = (float(q) / 2 for q in M.topx("canada", la, lo)); d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(255, 211, 61), outline=(4, 12, 28), width=2); w = d.textlength(n, font=f); d.text((x + 13 if side == "r" else x - 13 - w, y - 17), n, font=f, fill="white", stroke_width=4, stroke_fill=(4, 12, 28))
    return im
def part(job):
    k0, k1, name = job; p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-pix_fmt", "yuv420p", name], stdin=subprocess.PIPE)
    lab = label(); LA = np.asarray(lab).astype(np.float32); la = LA[..., 3:] / 255; last = None; fb, fs = font(BLACK, 54), font(MED, 23)
    for i in range(k0, k1):
        t = i / max(1, F - 1) * (N - 1); k = min(int(t), N - 2); u = t - k
        if last != k: fw = flow(k); last = k
        a = cv2.remap(V[k], XX - u * fw[0][..., 0], YY - u * fw[0][..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); b = cv2.remap(V[k + 1], XX - (1 - u) * fw[1][..., 0], YY - (1 - u) * fw[1][..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        T = a * (1 - u) + b * u; im = S.colour(T, 9); w = np.clip(WT * 1.6, 0, 1)[..., None]; im = im * w + np.array((6, 14, 30)) * (1 - w); m = CA[..., None]; im = im * m + im * np.array((0.40, 0.55, 0.80)) * (1 - m); g = L[..., None]; im = im * (1 - g * .9) + np.array((255, 214, 80)) * g * .9
        im = im * (1 - la) + LA[..., :3] * la; q = Image.fromarray(im.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(q); c = T0 + dt.timedelta(hours=t) - dt.timedelta(hours=5)
        s1 = f"{c:%A, %B} {c.day}"; s2 = f"{c.hour % 12 or 12} {'AM' if c.hour < 12 else 'PM'} Eastern"; d.text((58, 44), s1, font=fb, fill="white", stroke_width=6, stroke_fill=(4, 12, 28)); d.text((60, 112), s2, font=font(BOLD, 38), fill=(255, 211, 61), stroke_width=5, stroke_fill=(4, 12, 28)); d.text((58, 1032), "Real satellite images, one an hour, motion smoothed between them. NOAA GOES-18 and GOES-19 (public domain). Map: Natural Earth", font=fs, fill=(225, 235, 245), stroke_width=3, stroke_fill=(4, 12, 28))
        p.stdin.write(q.tobytes())
    p.stdin.close(); p.wait(); return name
if __name__ == "__main__":
    s = time.time(); n = 4; e = [F * j // n for j in range(n + 1)]; J = [(e[j], e[j + 1], f"{OUT}.p{j}.mp4") for j in range(n)]
    with Pool(n) as q: parts = q.map(part, J)
    open(OUT + ".txt", "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in parts)); subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", OUT + ".txt", "-c", "copy", "-movflags", "+faststart", OUT], check=True); [os.remove(p) for p in parts]; print(OUT, os.path.getsize(OUT) // 1000, "kB", round(time.time() - s), "s")
