import os, json, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SP = "/tmp/claude-0/-home-user-Youtube-Channel-3/c54fad70-9cbd-556a-b20a-774bd8b753e1/scratchpad/vid"
REPO = "/home/user/Youtube-Channel-3/research/videos/03_ice_road/video"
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
    words, lines, cur = text.split(), [], ""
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
MAPS = {
 # name: (lat_0, lon_0, width_m, height_m, resolution, area_thresh)
 "north":  (61.0, -106.0, 5200e3, 2925e3, "i", 300),
 "region": (65.35, -111.6, 1300e3, 731.25e3, "f", 4),
 "yk":     (62.56, -113.85, 170e3, 95.625e3, "f", 0.3),
 "ldg":    (64.25, -110.2, 440e3, 247.5e3, "f", 1),
}
MAP_PX = (2880, 1620)
_proj = {}
def proj(name):
    if name not in _proj:
        from mpl_toolkits.basemap import Basemap
        la, lo, w, h, _, _ = MAPS[name]
        _proj[name] = Basemap(projection="lcc", lat_0=la, lon_0=lo, lat_1=62, lat_2=68, width=w, height=h, resolution=None)
    return _proj[name]
def topx(name, lat, lon):
    m = proj(name); la, lo, w, h, _, _ = MAPS[name]
    x, y = m(lon, lat)
    return (x / w * MAP_PX[0], (1 - y / h) * MAP_PX[1])

PLACES = {  # verified from saved Wikipedia pages unless marked approx
 "Yellowknife": (62.45361, -114.37), "Tibbitt Lake": (62.55389, -113.35),
 "Diavik": (64.49611, -110.27333), "Ekati": (64.71361, -110.61944), "Lupin": (65.76361, -111.22083),
 "Gahcho Kué": (63.43, -109.20),          # approx
 "Lac de Gras": (64.50, -110.45),         # lake centre, approx
 "Contwoyto Lake": (65.62, -110.75),      # approx label point
 "Bathurst Inlet": (66.75, -107.75),      # approx label point
 "Grays Bay": (67.85, -110.85),           # approx
 "Kugluktuk": (67.83, -115.10),           # approx
 "Whatì": (63.14, -117.27),               # approx
 "Tuktoyaktuk": (69.44, -133.03),         # approx
}
# schematic winter-road route (approximate, for illustration)
ROUTE = [(62.55389, -113.35), (62.85, -112.85), (63.25, -112.15), (63.75, -111.45), (64.20, -110.85),
         (64.49, -110.40), (64.85, -110.75), (65.25, -111.05), (65.76361, -111.22083)]
CORRIDOR = [(62.55389, -113.35), (63.4, -112.0), (64.49, -110.40), (65.2, -110.9), (65.76361, -111.22083),
            (66.5, -111.2), (67.2, -111.0), (67.85, -110.85)]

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
