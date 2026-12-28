"""Real satellite pictures from NOAA's GOES-19 (public domain) on this video's own map. data_sat.py fetch MAP START(YYYYmmddHHMM) HOURS STEP_MIN | clip MAP NAME SECONDS [i/n]
Infrared, channel 13. Every picture is real; the motion between two pictures follows the clouds (optical flow)."""
import re, time, datetime as dt, urllib.request, numpy as np, cv2, pyproj
from multiprocessing import Pool
from PIL import Image, ImageDraw
from base import *
MP.MAPS["atl"] = ("+proj=lcc +lat_1=40 +lat_2=52 +lat_0=45.2 +lon_0=-61.5 +R=6371000", 0, 0, 3300e3)
B = "noaa-goes19"; mode, name = sys.argv[1], sys.argv[2]; DIR = f"{SP5}/sat_{name}"; os.makedirs(DIR, exist_ok=True)
def one(t):
    f = f"{DIR}/{t:%Y%m%d%H%M}.npy"
    if os.path.exists(f): return 1
    try:
        import netCDF4
        u = f"https://{B}.s3.amazonaws.com/?list-type=2&prefix=ABI-L2-CMIPF/{t:%Y}/{t:%j}/{t:%H}/OR_ABI-L2-CMIPF-M6C13_G19_s{t:%Y%j%H}&max-keys=8"; k = [q for q in re.findall(r"<Key>(.*?)</Key>", urllib.request.urlopen(u, timeout=15).read().decode()) if int(re.search(r"_s\d{9}(\d\d)", q).group(1)) // 10 == t.minute // 10][0]
        d = urllib.request.urlopen(f"https://{B}.s3.amazonaws.com/{k}", timeout=40).read(); n = netCDF4.Dataset("x", memory=d); x, y, p = n["x"][:].data, n["y"][:].data, n["goes_imager_projection"]; lon0, h = float(p.longitude_of_projection_origin), float(p.perspective_point_height)
        T, ox, oy, w = MP.tr(name); s = 1920 / w; X, Y = np.meshgrid((np.arange(1920) + .5 - 960) / s + ox, (540 - np.arange(1080) - .5) / s + oy); lo, la = T.transform(X, Y, direction="INVERSE"); gx, gy = pyproj.Transformer.from_crs("+proj=longlat +datum=WGS84", f"+proj=geos +h={h} +lon_0={lon0} +sweep=x +a=6378137 +b=6356752.31414", always_xy=True).transform(lo, la); c, r = (gx / h - x[0]) / (x[1] - x[0]), (gy / h - y[0]) / (y[1] - y[0]); r0, r1 = int(np.nanmin(r)) - 3, int(np.nanmax(r)) + 4; v = n["CMI"][r0:r1].filled(np.nan).astype(np.float32)
        np.save(f, cv2.remap(np.nan_to_num(v, nan=260), c.astype(np.float32), (r - r0).astype(np.float32), cv2.INTER_CUBIC).astype(np.float16)); return 1
    except Exception as e: print(t, str(e)[:80], flush=True); return 0
if mode == "fetch":
    t0 = dt.datetime.strptime(sys.argv[3], "%Y%m%d%H%M"); n = int(float(sys.argv[4]) * 60 // int(sys.argv[5])); s = time.time()
    with Pool(8) as ex: r = ex.map(one, [t0 + dt.timedelta(minutes=int(sys.argv[5]) * k) for k in range(n + 1)], chunksize=1)
    print(sum(r), "of", n + 1, "pictures in", round(time.time() - s), "s")
def ground():
    f = f"{DIR}/ground.npz"
    if not os.path.exists(f):
        C = json.load(open(MP.NE + "ne_50m_admin_0_countries.geojson"))["features"]; A = json.load(open(MP.NE + "ne_50m_admin_1_states_provinces_lakes.geojson"))["features"]; C = [q for q in C if q["properties"]["ADMIN"] in ("Canada", "United States of America", "Greenland", "France")]; pr = [q for q in A if q["properties"].get("admin") in ("Canada", "United States of America")]
        def m(fs, w=0): im = Image.new("L", (MP.MW, MP.MH), 0); d = ImageDraw.Draw(im); (MP.lines(name, fs, d, 255, w) if w else MP.polys(name, fs, d, 255)); return np.asarray(im.resize((1920, 1080), Image.LANCZOS))
        np.savez_compressed(f, land=m(C), ca=m([q for q in C if q["properties"]["ADMIN"] == "Canada"]), ln=np.maximum(m(C, 5), (m(pr, 3) * .6).astype(np.uint8)))
    z = np.load(f); return {k: z[k].astype(np.float32)[..., None] / 255 for k in z.files}
def frames(job):
    out, F, a, b = job; import glob; cv2.setNumThreads(1); L = sorted(q for q in glob.glob(DIR + "/2*.npy")); N = len(L); G = ground(); base = np.array(hexrgb("#0B2038")[:3], np.float32) * (1 - G["land"]) + (np.array(hexrgb("#24465F")[:3], np.float32) * (1 - G["ca"]) + np.array(hexrgb("#3A6A4E")[:3], np.float32) * G["ca"]) * G["land"]; YY, XX = np.mgrid[0:1080, 0:1920].astype(np.float32); last = None; V = {}
    get = lambda i: V.setdefault(i, np.load(L[i]).astype(np.float32)); t8 = lambda q: (np.clip((290 - q) / 80, 0, 1) * 255).astype(np.uint8)
    for k in range(a, b):
        q = k / max(1, F - 1) * (N - 1); i = min(int(q), N - 2); u = q - i
        if last != i: A, B_ = get(i), get(i + 1); dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); s8 = [cv2.resize(t8(z), (960, 540), interpolation=cv2.INTER_AREA) for z in (A, B_)]; f1, f2 = [cv2.GaussianBlur(cv2.resize(dis.calc(*p, None), (1920, 1080)) * 2, (0, 0), 5) for p in ((s8[0], s8[1]), (s8[1], s8[0]))]; last = i; [V.pop(z) for z in list(V) if z < i]
        T = cv2.remap(A, XX - u * f1[..., 0], YY - u * f1[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) * (1 - u) + cv2.remap(B_, XX - (1 - u) * f2[..., 0], YY - (1 - u) * f2[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) * u
        c = np.clip((272 - T) / 46, 0, 1)[..., None]; c = c * c * (3 - 2 * c); cloud = np.stack([np.interp(T, (203, 211, 219, 228, 240, 262), z) for z in ((84, 128, 206, 255, 214, 176), (150, 188, 232, 255, 224, 192), (226, 246, 252, 255, 236, 212))], -1).astype(np.float32); im = base * (1 - c * .96) + cloud * c * .96; im = im * (1 - G["ln"] * .75) + np.array((255, 221, 51), np.float32) * G["ln"] * .75; Image.fromarray(im.clip(0, 255).astype(np.uint8)).save(f"{out}/{k:05d}.jpg", quality=91)
if mode == "clip":
    out = f"{SP5}/clips/{sys.argv[3]}"; os.makedirs(out, exist_ok=True); F = int(float(sys.argv[4]) * 30); ground(); s = time.time(); e = [F * j // 4 for j in range(5)]
    with Pool(4) as ex: ex.map(frames, [(out, F, e[j], e[j + 1]) for j in range(4)])
    print(out, F, "frames in", round(time.time() - s), "s")
