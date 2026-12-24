"""Base maps drawn from Natural Earth (public domain): land, lakes, provinces, coast. One pixel grid per map, plus the lon/lat of every pixel for laying real data on top."""
import json, os, sys, time
import numpy as np, pyproj
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates
from lib import *
NE = SP + "/ne/"
MW, MH = 3840, 2160
# name: (projection string, centre x offset m, centre y offset m, width m)
MAPS = {
 "canada":  ("+proj=lcc +lat_1=49 +lat_2=77 +lat_0=60.6 +lon_0=-96 +R=6371000", 0, -260e3, 7000e3),
 "south":   ("+proj=lcc +lat_1=49 +lat_2=65 +lat_0=54.6 +lon_0=-97 +R=6371000", 0, 0, 5600e3),
 "west":    ("+proj=lcc +lat_1=50 +lat_2=65 +lat_0=56.5 +lon_0=-118 +R=6371000", 0, 0, 4600e3),
 "na":      ("+proj=lcc +lat_1=35 +lat_2=65 +lat_0=47 +lon_0=-103 +R=6371000", 0, 0, 9400e3),
 "polar":   ("+proj=stere +lat_0=90 +lat_ts=60 +lon_0=-95 +R=6371000", 0, -700e3, 17000e3),
 "pacific": ("+proj=eqc +lon_0=205 +lat_ts=0 +R=6371000", 0, 700e3, 18200e3),
}
_T = {}
def tr(name):
    if name not in _T:
        p, ox, oy, w = MAPS[name]; _T[name] = (pyproj.Transformer.from_crs("+proj=longlat +R=6371000", p, always_xy=True), ox, oy, w)
    return _T[name]
def topx(name, lat, lon):
    """Pixel position on the full-size map."""
    t, ox, oy, w = tr(name); x, y = t.transform(lon, lat); s = MW / w
    return (np.asarray(x) - ox) * s + MW / 2, MH / 2 - (np.asarray(y) - oy) * s
def grid(name, k=2):
    """lon, lat of every k-th pixel."""
    f = f"{ASSETS}/grid_{name}_{k}.npz"
    if not os.path.exists(f):
        t, ox, oy, w = tr(name); s = MW / w; xs = (np.arange(0, MW, k) + k/2 - MW/2) / s + ox; ys = (MH/2 - np.arange(0, MH, k) - k/2) / s + oy
        X, Y = np.meshgrid(xs, ys); lo, la = t.transform(X, Y, direction="INVERSE"); np.savez(f, lon=lo.astype(np.float32), lat=la.astype(np.float32))
    z = np.load(f); return z["lon"], z["lat"]
def rings(g):
    if g is None: return
    for poly in ([g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]): yield poly
def _px(name, ring):
    r = np.asarray(ring, float); lon, lat = r[:, 0], r[:, 1]
    if name == "pacific": lon = np.where(lon < 25, lon + 360, lon)      # cut the world at 25 E, off this map
    # add points along long straight edges so that borders like the 49th parallel follow the curve
    d = np.hypot(np.diff(lon), np.diff(lat)); L, A = [], []
    for i in range(len(d)):
        n = max(1, int(d[i] / 0.5)) if d[i] < 60 else 1; f = np.arange(n) / n; L.append(lon[i] + (lon[i+1]-lon[i])*f); A.append(lat[i] + (lat[i+1]-lat[i])*f)
    L.append(lon[-1:]); A.append(lat[-1:]); return topx(name, np.concatenate(A), np.concatenate(L))
def polys(name, feats, d, fill):
    for ft in feats:
        for poly in rings(ft["geometry"]):
            for k, ring in enumerate(poly):
                if name == "pacific" and np.ptp([q[0] + 360 if q[0] < 25 else q[0] for q in ring]) > 180: continue      # crosses the cut line, far off this map
                x, y = _px(name, ring); ok = np.isfinite(x) & np.isfinite(y); p = list(zip(x[ok], y[ok]))
                if len(p) > 2 and (np.ptp(x[ok]) < MW*3): d.polygon(p, fill=fill if k == 0 else 0)
def lines(name, feats, d, fill, w):
    for ft in feats:
        for poly in rings(ft["geometry"]):
            for ring in poly:
                if name == "pacific" and np.ptp([q[0] + 360 if q[0] < 25 else q[0] for q in ring]) > 180: continue
                x, y = _px(name, ring); jump = np.r_[False, np.hypot(np.diff(x), np.diff(y)) > 500]; seg = []
                for a, b, j in zip(x, y, jump):
                    if j or not (np.isfinite(a) and np.isfinite(b)):
                        if len(seg) > 1: d.line(seg, fill=fill, width=w, joint="curve")
                        seg = []
                        if not np.isfinite(a): continue
                    seg.append((a, b))
                if len(seg) > 1: d.line(seg, fill=fill, width=w, joint="curve")
def build(name):
    t0 = time.time(); C = json.load(open(NE + "ne_50m_admin_0_countries.geojson"))["features"]; A = json.load(open(NE + "ne_50m_admin_1_states_provinces_lakes.geojson"))["features"]; K = json.load(open(NE + "ne_50m_lakes.geojson"))["features"]
    if name in ("canada", "south", "west", "na"):
        def near(f): b = f.get("bbox") or [min(q[0] for p in rings(f["geometry"]) for q in p[0]), 0, 0, max(q[1] for p in rings(f["geometry"]) for q in p[0])]; return b[0] < -20 or b[3] > 60
        C = [f for f in C if f["properties"]["ADMIN"] in ("Canada", "United States of America", "Greenland", "Mexico", "Iceland", "Cuba", "The Bahamas", "Russia")]
    big = [f for f in K if f["properties"].get("scalerank") is not None and f["properties"]["scalerank"] <= 3] if name != "pacific" else []
    def mask(fs, minus=()):
        m = Image.new("L", (MW, MH), 0); d = ImageDraw.Draw(m); polys(name, fs, d, 255)
        for f in minus: polys(name, [f], d, 0)
        return m
    land = mask(C, big); land.save(f"{ASSETS}/{name}_land.png")
    ca = [f for f in C if f["properties"]["ADMIN"] == "Canada"]; mask(ca, big).save(f"{ASSETS}/{name}_ca.png")
    ln = Image.new("L", (MW, MH), 0); d = ImageDraw.Draw(ln)
    if name != "pacific":
        prov = [f for f in A if f["properties"].get("admin") in ("Canada", "United States of America")]; lines(name, [f for f in prov if f["properties"]["admin"] != "Canada"], d, 60, 2); lines(name, [f for f in prov if f["properties"]["admin"] == "Canada"], d, 120, 3)
        lines(name, big, d, 130, 2)
    if name == "polar": ln = Image.new("L", (MW, MH), 0); d = ImageDraw.Draw(ln); C = json.load(open(NE + "ne_50m_land.geojson"))["features"]
    lines(name, C, d, 215, 4 if name != "pacific" else 3); ln.save(f"{ASSETS}/{name}_lines.png"); return name, round(time.time() - t0, 1)
if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(4) as p:
        for r in p.imap_unordered(build, sys.argv[1:] or list(MAPS)): print(r, flush=True)
    for n in (sys.argv[1:] or list(MAPS)): grid(n)
