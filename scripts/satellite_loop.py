"""Real satellite footage of storms over Canada, made by us from NOAA's open GOES-18 and GOES-19 data (public domain).
Usage: satellite_loop.py YYYYMMDDHH hours step out_folder [channel]      channel 9 = water vapour (default), 13 = infrared cloud"""
import sys, os, re, time, io, datetime as dt, urllib.request
from multiprocessing import Pool
import numpy as np, netCDF4, pyproj
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates, gaussian_filter
B = "/home/user/Youtube-Channel-3/research/videos/07_january_outlook/video/build"; sys.path.insert(0, B)
import maps as M
SAT = {"noaa-goes18": -137.0, "noaa-goes19": -75.2}
def key(b, t, ch):
    u = f"https://{b}.s3.amazonaws.com/?list-type=2&prefix=ABI-L2-CMIPF/{t:%Y}/{t:%j}/{t:%H}/OR_ABI-L2-CMIPF-M6C{ch:02d}&max-keys=3"
    k = re.findall(r"<Key>(.*?)</Key>", urllib.request.urlopen(u, timeout=15).read().decode()); return k[0] if k else None
def field(b, t, ch, cache):
    f = f"{cache}/{b}_{t:%Y%m%d%H}_{ch}.npz"
    if os.path.exists(f): return np.load(f)["v"]
    k = key(b, t, ch)
    if not k: return None
    d = urllib.request.urlopen(f"https://{b}.s3.amazonaws.com/{k}", timeout=40).read(); n = netCDF4.Dataset("x", memory=d); v = n["CMI"][:2600].filled(np.nan).astype(np.float32); x = n["x"][:].data; y = n["y"][:].data; p = n["goes_imager_projection"]
    lon0, H = float(p.longitude_of_projection_origin), float(p.perspective_point_height); lo, la = M.grid("canada", 2)
    X, Y = pyproj.Transformer.from_crs("+proj=longlat +datum=WGS84", f"+proj=geos +h={H} +lon_0={lon0} +sweep=x +a=6378137 +b=6356752.31414", always_xy=True).transform(lo, la)
    ok = np.isfinite(X); c = np.where(ok, (np.where(ok, X, 0) / H - x[0]) / (x[1] - x[0]), -9); r = np.where(ok, (np.where(ok, Y, 0) / H - y[0]) / (y[1] - y[0]), -9)
    o = map_coordinates(np.nan_to_num(v, nan=np.nanmean(v)), [r, c], order=1, mode="constant", cval=np.nan).astype(np.float32); np.savez_compressed(f, v=o); return o
def weight(b):
    lo, la = M.grid("canada", 2); L = np.radians(lo - SAT[b]); ang = np.degrees(np.arccos(np.clip(np.cos(np.radians(la)) * np.cos(L), -1, 1))); return np.clip((78 - ang) / 14, 0, 1)
RAMP = np.array([(255, 255, 255), (214, 238, 252), (150, 205, 240), (72, 140, 200), (26, 74, 128), (12, 34, 66), (6, 16, 34), (4, 10, 22)], float)
def colour(T, ch):
    lo, hi = (212, 262) if ch in (8, 9, 10) else (212, 285); x = np.clip((T - lo) / (hi - lo), 0, 1) * (len(RAMP) - 1); i = np.minimum(x.astype(int), len(RAMP) - 2); f = (x - i)[..., None]; return RAMP[i] * (1 - f) + RAMP[i + 1] * f
def frame(t, ch, cache):
    W = {b: weight(b) for b in SAT}; F = {b: field(b, t, ch, cache) for b in SAT}; num = den = 0
    for b in SAT:
        if F[b] is None: continue
        w = np.where(np.isfinite(F[b]), W[b] ** 2 + 1e-6, 0); num = num + np.nan_to_num(F[b]) * w; den = den + w
    return num / np.maximum(den, 1e-6), np.maximum.reduce([W[b] for b in SAT])
if __name__ == "__main__":
    t0 = dt.datetime.strptime(sys.argv[1], "%Y%m%d%H"); n = int(sys.argv[2]); step = int(sys.argv[3]); out = sys.argv[4]; ch = int(sys.argv[5]) if len(sys.argv) > 5 else 9; os.makedirs(out, exist_ok=True); s = time.time()
    M.grid("canada", 2); T = [t0 + dt.timedelta(hours=h) for h in range(0, n + 1, step)]
    with Pool(4) as ex: R = ex.starmap(frame, [(t, ch, out) for t in T])                    # separate processes: the file reader is not safe in threads
    np.savez_compressed(f"{out}/stack_{ch}.npz", v=np.stack([r[0] for r in R]).astype(np.float16), w=R[0][1].astype(np.float16)); print(len(R), "times,", round(time.time() - s), "s")
