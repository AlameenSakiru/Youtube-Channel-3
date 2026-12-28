"""Canada from space over Christmas Eve 2026: hourly GOES-18 and GOES-19 water vapour pictures (public domain, scripts/satellite_loop.py), motion smoothed between them. data_sky.py STACK FIRSTHOUR LASTHOUR SECONDS"""
import time, numpy as np, cv2
from multiprocessing import Pool
from PIL import Image
from base import *
sys.path.insert(0, "/home/user/Youtube-Channel-3/scripts")
import satellite_loop as SL
STACK, H0, H1, SEC = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]); F = int(SEC * 30); OUT = SP5 + "/clips/sky"; os.makedirs(OUT, exist_ok=True); cv2.setNumThreads(1)
def go(job):
    a0, b0 = job; Z = np.load(STACK); V = Z["v"][H0:H1 + 1].astype(np.float32); w = np.clip(Z["w"].astype(np.float32) * 1.6, 0, 1)[..., None]; N = len(V); L = np.asarray(Image.open(ASSETS + "/canada_lines.png").resize((1920, 1080), Image.LANCZOS)).astype(np.float32)[..., None] / 255; CA = np.asarray(Image.open(ASSETS + "/canada_ca.png").resize((1920, 1080), Image.LANCZOS)).astype(np.float32)[..., None] / 255; Y, X = np.mgrid[0:1080, 0:1920].astype(np.float32); last = None; t8 = lambda q: (np.clip((q - 208) / 50, 0, 1) * 255).astype(np.uint8)
    for k in range(a0, b0):
        q = k / (F - 1) * (N - 1); i = min(int(q), N - 2); u = q - i
        if last != i: s = [cv2.resize(t8(V[j]), (960, 540), interpolation=cv2.INTER_AREA) for j in (i, i + 1)]; D = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); f1, f2 = [cv2.GaussianBlur(cv2.resize(D.calc(*p, None), (1920, 1080)) * 2, (0, 0), 6) for p in ((s[0], s[1]), (s[1], s[0]))]; last = i
        T = cv2.remap(V[i], X - u * f1[..., 0], Y - u * f1[..., 1], 1, borderMode=cv2.BORDER_REPLICATE) * (1 - u) + cv2.remap(V[i + 1], X - (1 - u) * f2[..., 0], Y - (1 - u) * f2[..., 1], 1, borderMode=cv2.BORDER_REPLICATE) * u; im = SL.colour(T, 9); im = im * w + np.array((6, 14, 30)) * (1 - w); im = im * CA + im * np.array((.40, .55, .80)) * (1 - CA); im = im * (1 - L * .9) + np.array((255, 214, 80)) * L * .9; Image.fromarray(im.clip(0, 255).astype(np.uint8)).save(f"{OUT}/{k:05d}.jpg", quality=90)
if __name__ == "__main__":
    s = time.time(); e = [F * j // 4 for j in range(5)]
    with Pool(4) as p: p.map(go, [(e[j], e[j + 1]) for j in range(4)])
    print(F, "frames", round(time.time() - s), "s")
