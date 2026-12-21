import os, json, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SP = "/tmp/claude-0/s/796822948610/scratchpad/vid3"
REPO = "/home/user/Youtube-Channel-3/research/videos/05_arctic_road/video"
HERE = os.path.dirname(os.path.abspath(__file__))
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
 "wide":  dict(projection="lcc", lat_0=63.2, lon_0=-126.0, lat_1=60, lat_2=68, width=4200e3, height=2362.5e3, _res="i", _at=300, _ext=("countries", "states")),
 "route": dict(projection="lcc", lat_0=66.75, lon_0=-135.6, lat_1=64, lat_2=69, width=1700e3, height=956.25e3, _res="h", _at=20, _ext=("countries", "states", "rivers")),
 "nwt8":  dict(projection="lcc", lat_0=67.70, lon_0=-134.95, lat_1=67, lat_2=68.5, width=320e3, height=180e3, _res="f", _at=1, _ext=("states",)),
 "west":  dict(projection="lcc", lat_0=48.5, lon_0=-122.0, lat_1=40, lat_2=62, width=9000e3, height=5062.5e3, _res="l", _at=2000, _ext=("countries","states")),
 "supply": dict(projection="lcc", lat_0=59.9, lon_0=-123.0, lat_1=55, lat_2=66, width=4400e3, height=2475e3, _res="i", _at=300, _ext=("countries","states")),
 "south": dict(projection="lcc", lat_0=61.7, lon_0=-116.6, lat_1=60, lat_2=63, width=900e3, height=506.25e3, _res="h", _at=10, _ext=("states", "rivers")),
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

GEO = json.load(open(HERE + "/geo.json"))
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

# ---------------- route and places ----------------
def _km(a, b):
    la = math.radians((a[0] + b[0]) / 2)
    return math.hypot((a[0] - b[0]) * 111.2, (a[1] - b[1]) * 111.2 * math.cos(la))
def cumkm(p):
    out = [0.0]
    for a, b in zip(p, p[1:]): out.append(out[-1] + _km(a, b))
    return out
def at_km(p, km):
    c = cumkm(p)
    for i in range(1, len(c)):
        if c[i] >= km:
            f = (km - c[i-1]) / max(c[i] - c[i-1], 1e-9)
            return (p[i-1][0] + (p[i][0]-p[i-1][0])*f, p[i-1][1] + (p[i][1]-p[i-1][1])*f)
    return p[-1]
YUKON5 = [tuple(x) for x in GEO["yukon5"]]                     # Dempster Highway, Yukon part (Natural Earth)
HWY8 = [[tuple(x) for x in seg] for seg in GEO["hwy8_segments"]]  # Dempster Highway, NWT part, in five pieces (DriveNWT)
HWY10 = [tuple(x) for x in GEO["hwy10"]]                       # Inuvik-Tuktoyaktuk Highway (DriveNWT)
DEMPSTER = YUKON5 + [p for seg in HWY8 for p in seg]
ROUTE = DEMPSTER + HWY10
PEEL_X = tuple(GEO["points"]["Peel River Crossing"])            # Highway 8, km 74
MACK_X = tuple(GEO["points"]["Mackenzie River Ice Crossing"])   # Highway 8, km 144
_yk = cumkm(YUKON5)[-1]
PLACES = {
 # communities: Wikipedia coordinates (saved pages in ../../sources and in video 2's sources)
 "Dawson City": (64.06, -139.43194), "Inuvik": (68.36083, -133.72972), "Tuktoyaktuk": (69.45083, -133.03583),
 "Fort McPherson": (67.43528, -134.8825), "Tsiigehtchic": (67.44056, -133.74528), "Fort Providence": (61.35438, -117.64875),
 "Yellowknife": (62.45167, -114.3738), "Edmonton": (53.53444, -113.49028), "Whitehorse": (60.72417, -135.05611), "Hay River": (60.82207, -115.78751),
 "Deh Cho Bridge": (61.2625, -117.525),
 # points on the road, placed on the Natural Earth line
 "Junction": YUKON5[0],                              # Klondike Highway junction, km 0
 "Eagle Plains": at_km(YUKON5, 369 / 465 * _yk),     # Yukon km 369 of 465 (Wikipedia), scaled to the line's length
 "Border": YUKON5[-1],
 "Peel": PEEL_X, "Mackenzie": MACK_X,
 # the San Joaquin Valley between Fresno and Bakersfield, where CBC says the oranges are picked
 "San Joaquin Valley": (36.0, -119.4),
}
# the Arctic Circle (66.5636 N) where the road crosses it
for _a, _b in zip(YUKON5, YUKON5[1:]):
    if (_a[0] - 66.5636) * (_b[0] - 66.5636) <= 0 and _a[0] > 66:
        PLACES["Arctic Circle"] = ((_a[0] + _b[0]) / 2, (_a[1] + _b[1]) / 2)
