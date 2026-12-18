import os, json, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SP = "/tmp/claude-0/-home-user-Youtube-Channel-3/c54fad70-9cbd-556a-b20a-774bd8b753e1/scratchpad/vid2"
REPO = "/home/user/Youtube-Channel-3/research/videos/04_missing_winter/video"
PHOTOS = REPO + "/photos"
ASSETS = SP + "/assets"
os.makedirs(ASSETS, exist_ok=True)
W, H = 1920, 1080
FPS = 30
NAVY, NAVY2, TEAL, AMBER, CREAM = "#0F1C2E", "#16283F", "#6EC3C9", "#E7A93A", "#F3EFE6"
LAND, LAKE = "#E4EAEE", "#A9D0DC"
FD = "/usr/share/fonts/opentype/inter/"
_fc = {}
def font(name, size):
    k = (name, size)
    if k not in _fc: _fc[k] = ImageFont.truetype(FD + name + ".otf", size)
    return _fc[k]
BLACK = "InterDisplay-Black"; XB = "InterDisplay-ExtraBold"; BOLD = "InterDisplay-Bold"
SEMI = "Inter-SemiBold"; MED = "Inter-Medium"; REG = "Inter-Regular"; ITAL = "InterDisplay-MediumItalic"

def hexrgb(h, a=255):
    h = h.lstrip("#"); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

def wrap(draw, text, fnt, maxw):
    words, lines, cur = text.replace("\n", " ").split(" "), [], ""  # split on plain spaces only, so a no-break space keeps words together
    words = [w for w in words if w]
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def halo_text(d, xy, text, fnt, fill, halo=None, hw=4, anchor="la"):
    if halo:
        d.text(xy, text, font=fnt, fill=halo, anchor=anchor, stroke_width=hw, stroke_fill=halo)
    d.text(xy, text, font=fnt, fill=fill, anchor=anchor)

# ---------------- maps ----------------
# name: Basemap keyword args + (resolution, area_thresh, extras)
MAPS = {
 "north":   dict(projection="lcc", lat_0=61.0, lon_0=-106.0, lat_1=62, lat_2=68, width=5200e3, height=2925e3, _res="i", _at=300, _ext=("countries",)),
 "pacific": dict(projection="cyl", llcrnrlon=120, urcrnrlon=300, llcrnrlat=-30, urcrnrlat=71.25, _res="l", _at=2000, _ext=("countries", "equator")),
 "west":    dict(projection="lcc", lat_0=57.0, lon_0=-124.0, lat_1=50, lat_2=66, width=3200e3, height=1800e3, _res="i", _at=150, _ext=("countries", "states")),
 "nwt":     dict(projection="lcc", lat_0=63.3, lon_0=-120.0, lat_1=62, lat_2=68, width=1500e3, height=843.75e3, _res="f", _at=8, _ext=("rivers",)),
 "sahtu":   dict(projection="lcc", lat_0=64.15, lon_0=-125.0, lat_1=62, lat_2=68, width=560e3, height=315e3, _res="f", _at=1, _ext=("rivers",)),
}
MAP_PX = (2880, 1620)
_proj = {}
def proj(name):
    if name not in _proj:
        from mpl_toolkits.basemap import Basemap
        kw = {k: v for k, v in MAPS[name].items() if not k.startswith("_")}
        _proj[name] = Basemap(resolution=None, **kw)
    return _proj[name]
def topx(name, lat, lon):
    m = proj(name)
    if MAPS[name]["projection"] == "cyl" and lon < 0: lon += 360
    x, y = m(lon, lat)
    return ((x - m.llcrnrx) / (m.urcrnrx - m.llcrnrx) * MAP_PX[0], (1 - (y - m.llcrnry) / (m.urcrnry - m.llcrnry)) * MAP_PX[1])

import json as _j
_SRC = "/home/user/Youtube-Channel-3/research/videos/04_missing_winter/sources/"
PLACES = {k: tuple(v) for k, v in _j.load(open(_SRC + "drivenwt-2026-12-17-communities.json")).items()} if os.path.exists(_SRC + "drivenwt-2026-12-17-communities.json") else {}
ROADS = _j.load(open(_SRC + "drivenwt-2026-12-17-road-geometry.json"))
def smooth(pts, n=200):
    # Catmull-Rom through pixel points
    P = [pts[0]] + pts + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i-1], P[i], P[i+1], P[i+2]
        for k in range(n // (len(pts)-1)):
            t = k / (n // (len(pts)-1)); t2, t3 = t*t, t*t*t
            out.append(tuple(0.5*((2*p1[j]) + (-p0[j]+p2[j])*t + (2*p0[j]-5*p1[j]+4*p2[j]-p3[j])*t2 + (-p0[j]+3*p1[j]-3*p2[j]+p3[j])*t3) for j in (0, 1)))
    out.append(pts[-1])
    return out
for _k, _v in _j.load(open(_SRC + "wikipedia-2026-12-18-place-coords.json")).items():
    if not _k.startswith("_") and _k not in PLACES: PLACES[_k] = tuple(_v)
