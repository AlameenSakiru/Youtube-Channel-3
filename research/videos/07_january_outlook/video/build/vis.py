# Visual building blocks: every visual has frame(t, dur) -> RGB Image (W x H)
import math, random, json, os, bisect, datetime as dt
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from lib import *
import maps as MP
cv2.setNumThreads(1)

CD = json.load(open(HERE + "/chart_data.json"))
WARM, COLD, GREY, INK2, GRID, SURF = "#E0702F", "#3F9BD8", "#8E9BA8", "#B7C4CF", "#22384F", "#0F1C2E"   # warm/cold pair checked for colour-blind viewers
PLATE = (2304, 1296)

def ease(x):
    x = max(0.0, min(1.0, x)); return x*x*(3-2*x)
def out_back(x):
    x = max(0.0, min(1.0, x)); c = 1.4; return 1 + (c+1)*(x-1)**3 + c*(x-1)**2
def fade(t, t_in, d=0.45, t_out=None, d_out=0.35):
    a = ease((t - t_in)/d) if d > 0 else (1.0 if t >= t_in else 0.0)
    if t_out is not None: a *= 1 - ease((t - t_out)/d_out)
    return a
_cache = {}
def cached(key, fn):
    if key not in _cache: _cache[key] = fn()
    return _cache[key]
def with_alpha(tile, a):
    if a >= 0.999: return tile
    t = tile.copy(); t.putalpha(tile.getchannel("A").point(lambda v: int(v*a))); return t
def paste(img, tile, xy, a=1.0):
    if a <= 0.004: return
    t = with_alpha(tile, a); img.paste(t, (int(round(xy[0])), int(round(xy[1]))), t)
def cover(img, size):
    w, h = img.size; s = max(size[0]/w, size[1]/h); im = img.resize((max(size[0], round(w*s)), max(size[1], round(h*s))), Image.LANCZOS)
    x = (im.width - size[0])//2; y = (im.height - size[1])//2; return im.crop((x, y, x+size[0], y+size[1]))
def camera(plate, t, dur, z0=1.0, z1=1.08, c0=(.5, .5), c1=(.5, .5), fast=False):
    q = t/dur if dur > 0 else 0; e = 0.15*ease(q) + 0.85*q; z = z0 + (z1-z0)*e; cx = c0[0] + (c1[0]-c0[0])*e; cy = c0[1] + (c1[1]-c0[1])*e
    PW, PH = plate.size; vw, vh = PW/z, PW/z*9/16
    if vh > PH: vh = PH; vw = PH*16/9
    x0 = min(max(cx*PW - vw/2, 0), PW - vw); y0 = min(max(cy*PH - vh/2, 0), PH - vh)
    return plate.resize((W, H), Image.BILINEAR if fast else Image.BICUBIC, box=(x0, y0, x0+vw, y0+vh))
def text_tile(text, fnt, fill=CREAM, maxw=None, spacing=1.18, align="center", tracking=0, shadow=False, halo=None, hw=6):
    d = ImageDraw.Draw(Image.new("RGBA", (10, 10))); lines = wrap(d, text, fnt, maxw) if maxw else text.split("\n")
    asc, desc = fnt.getmetrics(); lh = int((asc+desc)*spacing); pad = 8 + (hw if halo else 0)
    wd = [(sum(d.textlength(c, font=fnt) for c in l) + tracking*max(0, len(l)-1)) if tracking else d.textlength(l, font=fnt) for l in lines]
    im = Image.new("RGBA", (int(max(wd)) + 2*pad, lh*len(lines) + 2*pad), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        x = pad + ((max(wd)-wd[i])/2 if align == "center" else (max(wd)-wd[i] if align == "right" else 0)); y = pad + i*lh
        for ch in (l if tracking else [l]):
            if shadow: dd.text((x+2, y+3), ch, font=fnt, fill=(0, 0, 0, 150))
            if halo: dd.text((x, y), ch, font=fnt, fill=halo, stroke_width=hw, stroke_fill=halo)
            dd.text((x, y), ch, font=fnt, fill=fill); x += d.textlength(ch, font=fnt) + tracking
    return im
def T(text, f, size, fill=CREAM, **kw):
    """A cached text tile."""
    return cached(("T", text, f, size, fill, tuple(sorted(kw.items()))), lambda: text_tile(text, font(f, size), fill, **kw))
def put(im, tile, x, y, a=1.0, anchor="mm"):
    paste(im, tile, (x - (tile.width/2 if anchor[0] == "m" else tile.width if anchor[0] == "r" else 0), y - (tile.height/2 if anchor[1] == "m" else tile.height if anchor[1] == "b" else 0)), a)
def boxed(text, f, size, fill=CREAM, bg=NAVY, pad=(22, 10), radius=12, alpha=235, maxw=None):
    def mk():
        tl = text_tile(text, font(f, size), fill, maxw=maxw); im = Image.new("RGBA", (tl.width + 2*pad[0], tl.height + 2*pad[1]), (0, 0, 0, 0))
        ImageDraw.Draw(im).rounded_rectangle((0, 0, im.width-1, im.height-1), radius=radius, fill=hexrgb(bg, alpha)); im.paste(tl, pad, tl); return im
    return cached(("box", text, f, size, fill, bg, pad, alpha, maxw), mk)
def pill(text, size, bg, fill="#FFFFFF"): return boxed(text, BLACK, size, fill, bg, pad=(16, 2), radius=16, alpha=255)

# ------------------------------------------------ smooth shapes (numpy + OpenCV), blended by mask
def rgb(h): return np.array(hexrgb(h)[:3], np.float32)
SH_, S_ = 4, 16
def _blend(a, m, col, alpha, box):
    x0, y0, x1, y1 = box; sub = a[y0:y1, x0:x1].astype(np.float32); k = (m[y0:y1, x0:x1].astype(np.float32) * (alpha/255.0))[..., None]; a[y0:y1, x0:x1] = (sub + (rgb(col) - sub)*k).astype(np.uint8)
def _clip(p, pad):
    x0 = int(max(0, math.floor(p[:, 0].min() - pad))); y0 = int(max(0, math.floor(p[:, 1].min() - pad))); return x0, y0, int(min(W, math.ceil(p[:, 0].max() + pad))), int(min(H, math.ceil(p[:, 1].max() + pad)))
def line(a, pts, col, w=4, alpha=1.0, dash=None):
    p = np.asarray(pts, np.float64)
    if len(p) < 2 or alpha <= 0.004: return
    b = _clip(p, w + 3)
    if b[2] <= b[0] or b[3] <= b[1]: return
    m = np.zeros((H, W), np.uint8)
    if dash:
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; q = 0.0
        while q < d[-1]:
            s = np.linspace(q, min(q+dash[0], d[-1]), 6); seg = np.c_[np.interp(s, d, p[:, 0]), np.interp(s, d, p[:, 1])]; cv2.polylines(m, [np.round(seg*S_).astype(np.int32)], False, 255, int(w), cv2.LINE_AA, SH_); q += dash[0] + dash[1]
    else: cv2.polylines(m, [np.round(p*S_).astype(np.int32)], False, 255, int(w), cv2.LINE_AA, SH_)
    _blend(a, m, col, alpha, b)
def poly(a, pts, col, alpha=1.0):
    p = np.asarray(pts, np.float64)
    if len(p) < 3 or alpha <= 0.004: return
    b = _clip(p, 2)
    if b[2] <= b[0] or b[3] <= b[1]: return
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.round(p*S_).astype(np.int32)], 255, cv2.LINE_AA, SH_); _blend(a, m, col, alpha, b)
def dot(a, x, y, r, col, alpha=1.0, ring=None, rw=3):
    if ring: dot(a, x, y, r + rw, ring, alpha)
    p = np.array([[x-r, y-r], [x+r, y+r]]); b = _clip(p, 3)
    if b[2] <= b[0] or b[3] <= b[1]: return
    m = np.zeros((H, W), np.uint8); cv2.circle(m, (int(round(x*S_)), int(round(y*S_))), int(round(r*S_)), 255, -1, cv2.LINE_AA, SH_); _blend(a, m, col, alpha, b)
def rect(a, x0, y0, x1, y1, col, alpha=1.0, r=0):
    if x1 - x0 < 0.5 or y1 - y0 < 0.5 or alpha <= 0.004: return
    r = min(r, (x1-x0)/2, (y1-y0)/2)
    if r <= 0.5: return poly(a, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, alpha)
    p = []
    for cx, cy, s in ((x1-r, y0+r, -90), (x1-r, y1-r, 0), (x0+r, y1-r, 90), (x0+r, y0+r, 180)):
        for k in range(9): g = math.radians(s + k*11.25); p.append((cx + r*math.cos(g), cy + r*math.sin(g)))
    poly(a, p, col, alpha)

# ------------------------------------------------ base classes
class Visual:
    lt = None; credit = None; lt_at = 0.5
    def frame(self, t, dur): raise NotImplementedError
class Photo(Visual):
    def __init__(self, key, z=(1.0, 1.1), c0=(.5, .5), c1=(.5, .5), credit=None, lt=None, dark=0.0, over=None, fit=None):
        self.fit = fit; self.key, self.z, self.c0, self.c1, self.lt, self.dark, self.over = key, z, c0, c1, lt, dark, over; self.credit = credit or PHOTO[key]["credit"]
    def frame(self, t, dur):
        if self.fit is not None:
            def mk():
                s = Image.open(PHOTO[self.key]["path"]).convert("RGB"); bg = Image.blend(cover(s, (PLATE[0]//4, PLATE[1]//4)).filter(ImageFilter.GaussianBlur(9)).resize(PLATE, Image.BICUBIC), Image.new("RGB", PLATE, NAVY), 0.5); k = PLATE[1]*0.94/s.height; f = s.resize((round(s.width*k), round(s.height*k)), Image.LANCZOS); bg.paste(f, (int(PLATE[0]*self.fit - f.width/2), (PLATE[1] - f.height)//2)); return bg
            im = camera(cached(("fit", self.key, self.fit), mk), t, dur, self.z[0], self.z[1], self.c0, self.c1)
            if self.over: self.over(im, t, dur)
            return im
        p = cached(("photo", self.key, self.dark), lambda: (lambda q: Image.blend(q, Image.new("RGB", PLATE, NAVY), self.dark) if self.dark else q)(cover(Image.open(PHOTO[self.key]["path"]).convert("RGB"), PLATE)))
        im = camera(p, t, dur, self.z[0], self.z[1], self.c0, self.c1)
        if self.over: self.over(im, t, dur)
        return im
def shade_bottom():
    def mk():
        g = np.zeros((H, W), np.uint8); y = np.arange(H); g[:] = (np.clip((y - 560)/520, 0, 1)**1.2*215).astype(np.uint8)[:, None]; im = Image.new("RGBA", (W, H), hexrgb("#070E18")); im.putalpha(Image.fromarray(g)); return im
    return cached("shade_b", mk)
def shade_left():
    def mk():
        g = np.zeros((H, W), np.uint8); x = np.arange(W); g[:] = (np.clip(1 - x/1250, 0, 1)**0.9*225).astype(np.uint8)[None, :]; im = Image.new("RGBA", (W, H), hexrgb("#070E18")); im.putalpha(Image.fromarray(g)); return im
    return cached("shade_l", mk)
def navy():
    """Chart background: dark navy with a faint outline of Canada."""
    def mk():
        g = np.linspace(0, 1, H)[:, None, None]; a = (rgb("#13243A")*(1-g) + rgb("#0B1626")*g)*np.ones((H, W, 1), np.float32); ln = np.asarray(Image.open(ASSETS + "/canada_lines.png").resize((W, H), Image.LANCZOS), np.float32)[..., None]/255; return (a + (rgb("#4F7BA0") - a)*ln*0.13).astype(np.uint8)
    return cached("navy", mk)
def blur_bg(key, dark=0.5):
    def mk():
        im = cover(Image.open(PHOTO[key]["path"]).convert("RGB"), (PLATE[0]//2, PLATE[1]//2)).filter(ImageFilter.GaussianBlur(3)).resize(PLATE, Image.BICUBIC); return Image.blend(im, Image.new("RGB", PLATE, "#0A1526"), dark)
    return cached(("blur", key, dark), mk)

# ------------------------------------------------ maps
def plate(name):
    """Plain dark map, full size."""
    def mk():
        o = lambda s: Image.open(f"{ASSETS}/{name}_{s}.png"); im = Image.new("RGB", (MP.MW, MP.MH), "#0A1524"); im.paste("#1A2E47", (0, 0), o("land"))
        if name != "pacific" and name != "polar": im.paste("#2A4668", (0, 0), o("ca"))
        ln = o("lines"); im.paste("#C9D6E0", (0, 0), ln.point(lambda v: int(v*0.62))); return im
    return cached(("plate", name), mk)
def lines_l(name): return cached(("lines", name), lambda: Image.open(f"{ASSETS}/{name}_lines.png"))
def shade_plate(name, ocean=0.52, us=0.80):
    """Multiplier that keeps the eye on the land: ocean darker than land, the rest of the continent a little darker than Canada."""
    def mk():
        im = Image.new("L", (MP.MW, MP.MH), int(255*ocean)); im.paste(int(255*us), (0, 0), Image.open(f"{ASSETS}/{name}_land.png")); im.paste(255, (0, 0), Image.open(f"{ASSETS}/{name}_ca.png")); return im.resize((MP.MW//2, MP.MH//2), Image.LANCZOS)
    return cached(("shade", name, ocean, us), mk)
class Geo(Visual):
    """A map with a moving camera. cams: [(time, lat, lon, width in km)]. Labels are drawn on the finished frame, so they stay sharp and never shrink."""
    def __init__(self, name, cams, marks=(), title=None, credit=None, lt=None, extra=None, sub=None, t_title=0.2):
        self.name, self.cams, self.marks, self.title, self.sub, self.credit, self.lt, self.extra, self.t_title = name, sorted(cams), list(marks), title, sub, credit, lt, extra, t_title
    def box(self, t):
        c = self.cams
        if t <= c[0][0]: q = c[0][1:]
        elif t >= c[-1][0]: q = c[-1][1:]
        else:
            i = next(k for k in range(len(c)-1) if c[k][0] <= t <= c[k+1][0]); A, B = c[i], c[i+1]; f = (t - A[0])/(B[0] - A[0]); f = 0.35*f + 0.65*ease(f); q = (A[1] + (B[1]-A[1])*f, A[2] + (B[2]-A[2])*f, math.exp(math.log(A[3]) + (math.log(B[3]) - math.log(A[3]))*f))
        s = MP.MW/MP.MAPS[self.name][3]; w = min(q[2]*1000*s, MP.MW); h = w*9/16; x, y = MP.topx(self.name, q[0], q[1]); x0 = min(max(float(x) - w/2, 0), MP.MW - w); y0 = min(max(float(y) - h/2, 0), MP.MH - h); return x0, y0, x0 + w, y0 + h
    def scr(self, lat, lon):
        x, y = MP.topx(self.name, lat, lon); b = self._b; return (x - b[0])/(b[2] - b[0])*W, (y - b[1])/(b[3] - b[1])*H
    def base(self, t, dur): return plate(self.name).resize((W, H), Image.BICUBIC, box=self._b)
    def frame(self, t, dur):
        self._b = self.box(t); im = self.base(t, dur)
        for m in self.marks: self.mark(im, m, t, dur)
        if self.title: header(im, self.title, self.sub, fade(t, self.t_title))
        if self.extra: self.extra(self, im, t, dur)
        return im
    def mark(self, im, m, t, dur):
        a = fade(t, m.get("t", 0), 0.35, m.get("out"))
        if a <= 0: return
        p = out_back((t - m.get("t", 0))/0.45); x, y = self.scr(m["lat"], m["lon"]); side = m.get("side", "r"); k = m.get("k", 1.0)
        if m.get("kind") == "text": return put(im, T(m["name"], m.get("font", BLACK), m.get("size", 44), m.get("fill", "#7F97AB"), tracking=m.get("tr", 4)), x, y, a*m.get("alpha", 1.0))
        arr = np.asarray(im).copy(); col = m.get("col", AMBER)
        if m.get("ring"):
            ph = (t*0.7) % 1.0; b = arr[max(0, int(y-90)):int(y+90), max(0, int(x-90)):int(x+90)]
            if b.size: cv2.circle(arr, (int(x*S_), int(y*S_)), int((14 + 48*ph)*S_), tuple(int(c*(1-ph)*a + 0) for c in rgb(col)) if False else tuple(int(v) for v in rgb(col)), max(1, int(5*(1-ph))), cv2.LINE_AA, SH_)
        dot(arr, x, y, 9*k*p, col, a, ring="#FFFFFF"); im.paste(Image.fromarray(arr))
        nm = T(m["name"], SEMI, int(34*k), CREAM, halo="#0A1524", hw=5) if m.get("name") else None; v = pill(m["val"], int(46*k), col) if m.get("val") else None; sb = T(m["sub"], SEMI, int(28*k), "#DCE5EC", halo="#0A1524", hw=5) if m.get("sub") else None
        els = [e for e in (nm, v, sb) if e is not None]; hh = sum(e.height for e in els) - 10*(len(els)-1); ww = max(e.width for e in els); g = 20*k; dx, dy = m.get("dx", 0), m.get("dy", 0)
        x0 = {"r": x + g, "l": x - g - ww, "t": x - ww/2, "b": x - ww/2}[side] + dx; y0 = {"r": y - hh/2, "l": y - hh/2, "t": y - g - hh, "b": y + g}[side] + dy + 14*(1 - min(1, p))
        for e in els: paste(im, e, (x0 + (ww - e.width if side == "l" else 0 if side == "r" else (ww - e.width)/2), y0), a); y0 += e.height - 10
def header(im, title, sub, a, x=70, y=48):
    if a <= 0: return
    w = [T(title, BLACK, 50, CREAM, align="left")] + ([T(sub, SEMI, 31, INK2, align="left")] if sub else []); bw = max(q.width for q in w) + 44; bh = sum(q.height for q in w) + (6 if sub else 14)
    def mk():
        b = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); d = ImageDraw.Draw(b); d.rounded_rectangle((0, 0, bw-1, bh-1), radius=12, fill=hexrgb("#0A1524", 205)); d.rectangle((0, 12, 7, bh-13), fill=hexrgb(AMBER)); return b
    paste(im, cached(("hdr", title, sub), mk), (x, y), a); yy = y + 5
    for q in w: paste(im, q, (x + 22, yy), a); yy += q.height - 6
def bar_legend(cols, labels, title, w=680, h=30, labw=None):
    """Stepped colour key: one block per class, labels at the block edges."""
    def mk():
        n = len(cols); im = Image.new("RGBA", (w + 100, 140), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, w + 99, 139), radius=12, fill=hexrgb("#0A1524", 220)); d.text((40, 12), title, font=font(SEMI, 30), fill=CREAM); bw = w/n
        for i, c in enumerate(cols): d.rectangle((40 + i*bw + (2 if i else 0), 60, 40 + (i+1)*bw - 1, 60 + h), fill=c)
        m = len(labels)
        for i, l in enumerate(labels): d.text((40 + i*w/(m-1), 98), l, font=font(SEMI, 28), fill=INK2, anchor="mt")
        return im
    return cached(("bl", tuple(cols), tuple(labels), title, w), mk)

# Environment Canada's outlook, redrawn: chance (%) of a warmer-than-normal December to February
OC = ["#F6D683", "#F2B552", "#EA8F3C", "#DC642C", "#C23B28", "#97172A"]
def outlook_plate():
    def mk():
        f = f"{ASSETS}/outlook_plate.png"
        if not os.path.exists(f):
            v = np.asarray(Image.fromarray(np.load(ASSETS + "/outlook.npy").astype(np.float32)).resize((MP.MW, MP.MH), Image.BICUBIC)); a = np.zeros((MP.MH, MP.MW, 3), np.uint8)
            for i, c in enumerate(OC): a[v >= (0 if i == 0 else 40 + 10*i)] = hexrgb(c)[:3]
            # soften the class edges by half a pixel so they do not look jagged
            im = Image.fromarray(a).filter(ImageFilter.GaussianBlur(1.2)); base = plate("canada").copy(); base.paste(im, (0, 0), Image.open(ASSETS + "/canada_ca.png")); base.paste("#FFF3E6", (0, 0), Image.open(ASSETS + "/canada_lines.png").point(lambda q: int(q*0.55))); base.save(f)
        return Image.open(f).convert("RGB")
    return cached("outlook_plate", mk)
class Outlook(Geo):
    def __init__(self, cams, t_rev=None, d_rev=3.6, t_leg=None, credit="Data: Environment and Climate Change Canada, seasonal outlook issued 30 Nov 2026 · redrawn by True West Canada · outlines: Natural Earth", **kw):
        super().__init__("canada", cams, credit=credit, **kw); self.t_rev, self.d_rev, self.t_leg = t_rev, d_rev, t_leg
    def base(self, t, dur):
        im = outlook_plate().resize((W, H), Image.BICUBIC, box=self._b)
        if self.t_rev is not None and t < self.t_rev + self.d_rev + 0.5:
            b = plate("canada").resize((W, H), Image.BICUBIC, box=self._b); x = np.linspace(self._b[0], self._b[2], W)/MP.MW; q = (t - self.t_rev)/self.d_rev; edge = 0.98 - q*1.0
            m = np.clip((x - edge)/0.10, 0, 1); m = (m*m*(3-2*m)*255).astype(np.uint8); im = Image.composite(im, b, Image.fromarray(np.broadcast_to(m, (H, W)).copy()))
        return im
    def frame(self, t, dur):
        im = super().frame(t, dur)
        if self.t_leg is not None: lg = bar_legend(OC, ["40", "50", "60", "70", "80", "90", "100%"], "Chance of a warmer-than-normal winter"); paste(im, lg, (70, H - 222), fade(t, self.t_leg))
        return im

# air temperature: warm and cold sides of 0 degrees, with violet for the deepest cold so that it stands out from ordinary winter cold
TP = [(-52, "#F3D9FF"), (-46, "#D58BEA"), (-40, "#9A4FD0"), (-34, "#5236B8"), (-27, "#2450A8"), (-18, "#3A86C8"), (-9, "#86BDE0"), (-2, "#CFE0E8"), (0, "#ECE7DC"), (3, "#F0D3A4"), (9, "#E9A35A"), (17, "#D26A2C"), (26, "#A93A1E")]
def lut(P, lo, hi, n=1024):
    def mk(): x = np.linspace(lo, hi, n); q = np.array([p[0] for p in P], float); c = np.array([hexrgb(p[1])[:3] for p in P], float); return np.stack([np.interp(x, q, c[:, k]) for k in range(3)], 1).astype(np.uint8)
    return cached(("lut", tuple(P), lo, hi), mk)
class TempMap(Geo):
    """Hourly air temperature (ERA5), from one time to another. clock: [(shot seconds, datetime)]"""
    CR = "Air temperature: ERA5 (Copernicus Climate Change Service / ECMWF), via NSF NCAR · map: True West Canada, Natural Earth"
    def __init__(self, ym, cams, clock, marks=(), stamp=True, leg=True, on="south", **kw):
        kw.setdefault("credit", self.CR); super().__init__(on, cams, marks=marks, **kw); self.ym, self.clock, self.stamp, self.leg = ym, clock, stamp, leg
    def when(self, t):
        c = self.clock
        if t <= c[0][0]: return c[0][1]
        if t >= c[-1][0]: return c[-1][1]
        i = next(k for k in range(len(c)-1) if c[k][0] <= t <= c[k+1][0]); return c[i][1] + (c[i+1][1] - c[i][1])*((t - c[i][0])/(c[i+1][0] - c[i][0]))
    def base(self, t, dur):
        A = cached(("t2m", self.ym, self.name), lambda: (np.load(f"{ASSETS}/t2m_{self.ym}_{self.name}.npy", mmap_mode="r"), open(f"{ASSETS}/t2m_{self.ym}_{self.name}.txt").read().split())); s, step = dt.datetime.fromisoformat(A[1][0]), int(A[1][1]); w = self.when(t); self._w = w
        q = min(max((w - s).total_seconds()/3600/step, 0), len(A[0]) - 1.001); i = int(q); f = q - i; b = [v/4 for v in self._b]; x0, y0, x1, y1 = int(b[0]), int(b[1]), min(960, int(b[2]) + 2), min(540, int(b[3]) + 2)
        v = A[0][i, y0:y1, x0:x1].astype(np.float32)*(1-f) + A[0][i+1, y0:y1, x0:x1].astype(np.float32)*f; L = lut(TP, -55, 30); c = L[np.clip((v + 55)/85*1023, 0, 1023).astype(np.int32)]
        im = Image.fromarray(c).resize((W, H), Image.BICUBIC, box=(b[0]-x0, b[1]-y0, b[2]-x0, b[3]-y0)); sh = shade_plate(self.name).resize((W, H), Image.BILINEAR, box=[q/2 for q in self._b]); im = ImageChops.multiply(im, Image.merge("RGB", (sh,)*3))
        im.paste("#101C2C", (0, 0), lines_l(self.name).resize((W, H), Image.BICUBIC, box=self._b).point(lambda q: int(q*0.75))); return im
    def frame(self, t, dur):
        im = super().frame(t, dur); a = fade(t, 0.15)
        if self.stamp:
            loc = self._w - dt.timedelta(hours=7); s = f"{loc:%b} {loc.day}, {loc.year}".upper(); w = boxed(s, BLACK, 54, CREAM, "#0A1524", pad=(26, 8), alpha=225); put(im, w, W - 70, 50, a, "rt")
        if self.leg:
            cols = ["#%02X%02X%02X" % tuple(lut(TP, -55, 30)[int((v + 55)/85*1023)]) for v in range(-48, 21, 4)]; paste(im, bar_legend(cols, ["−50", "−40", "−30", "−20", "−10", "0", "+10", "+20"], "Air temperature, °C", w=720), (70, H - 222), a)
        return im

SSTP = [(-5, "#7FC4F2"), (-2.5, "#2F6FB0"), (-0.6, "#16304A"), (0, "#122338"), (0.6, "#33302F"), (1.5, "#8A4A22"), (3, "#E0702F"), (4.5, "#F7A63F"), (6.5, "#FFE7A8")]
class Ocean(Geo):
    """Sea-surface temperature against normal (NOAA OISST). weeks: [(shot seconds, index of the week)]; -1 is 15 December 1997."""
    CR = "Sea-surface temperature compared with normal: NOAA OISST v2.1 (public domain) · map: True West Canada"
    def __init__(self, cams, weeks, stamp=True, leg=True, **kw): kw.setdefault("credit", self.CR); super().__init__("pacific", cams, **kw); self.weeks, self.stamp, self.leg = weeks, stamp, leg
    def base(self, t, dur):
        A = cached("sst", lambda: np.load(ASSETS + "/sst.npy", mmap_mode="r")); D = cached("sstd", lambda: open(ASSETS + "/sst.txt").read().split()); k = self.weeks
        q = k[0][1] if t <= k[0][0] else k[-1][1] if t >= k[-1][0] else float(np.interp(t, [x[0] for x in k], [x[1] for x in k])); q = q + len(D) if q < 0 else q; i = min(int(q), len(D)-1); j = min(i+1, len(D)-1) if q > i else i; f = q - i
        self._d = (dt.datetime.strptime(D[i], "%Y%m%d") + (dt.datetime.strptime(D[j], "%Y%m%d") - dt.datetime.strptime(D[i], "%Y%m%d"))*f)
        v = A[i].astype(np.float32)*(1-f) + A[j].astype(np.float32)*f; c = lut(SSTP, -5, 7)[np.clip((v + 5)/12*1023, 0, 1023).astype(np.int32)]; b = [x/4 for x in self._b]; im = Image.fromarray(c).resize((W, H), Image.BICUBIC, box=b)
        land = cached("pac_land", lambda: Image.open(ASSETS + "/pacific_land.png")).resize((W, H), Image.BILINEAR, box=self._b); im.paste("#2B3F55", (0, 0), land); im.paste("#8FA6B8", (0, 0), lines_l("pacific").resize((W, H), Image.BILINEAR, box=self._b).point(lambda q: int(q*0.55))); return im
    def frame(self, t, dur):
        im = super().frame(t, dur); a = fade(t, 0.15)
        if self.stamp: put(im, boxed(f"{self._d:%b} {self._d.day}, {self._d.year}".upper(), BLACK, 54, CREAM, "#0A1524", pad=(26, 8), alpha=225), W - 70, 50, a, "rt")
        if self.leg:
            cols = ["#%02X%02X%02X" % tuple(lut(SSTP, -5, 7)[int((v + 5)/12*1023)]) for v in np.arange(-3.75, 6.3, 0.5)]; paste(im, bar_legend(cols, ["−4", "−2", "Normal", "+2", "+4", "+6"], "Sea surface compared with normal, °C", w=680), (70, H - 222), a)
        return im

class Wind(Geo):
    """Real wind field drawn as moving streaks. key: jet (250 hPa), pv (10 hPa now), pvb (10 hPa in a run that breaks down)."""
    def __init__(self, key, cams, speed=1.0, n=2300, lo=60, hi=230, glow="#2FA7B8", hot="#DFFBFF", **kw):
        super().__init__({"jet": "na"}.get(key, "polar"), cams, **kw); self.key, self.speed, self.n, self.lo, self.hi, self.glow, self.hot = key, speed, n, lo, hi, glow, hot
    def field(self): return cached(("wind", self.key), lambda: {k: v for k, v in np.load(f"{ASSETS}/wind_{self.key}.npz").items()})
    def paths(self):
        def mk():
            from scipy.ndimage import map_coordinates as mc
            F = self.field(); r = np.random.default_rng(7); L = 84; m = self.n*3; x, y = r.uniform(0, 959, m), r.uniform(0, 539, m); s = mc(F["spd"]*3.6, [y, x], order=1); keep = np.argsort(-(np.clip((s - self.lo*0.5)/(self.hi - self.lo), 0.02, 1)*r.uniform(0.2, 1, m)))[:self.n]; x, y = x[keep], y[keep]; P = np.zeros((L, self.n, 2), np.float32); S = np.zeros((L, self.n), np.float32); h = 1.6*self.speed/30
            for k in range(L):
                P[k, :, 0], P[k, :, 1] = x*4, y*4; S[k] = mc(F["spd"]*3.6, [y, x], order=1, mode="nearest"); u = mc(F["px"], [y, x], order=1, mode="nearest"); v = mc(F["py"], [y, x], order=1, mode="nearest"); x = x + u*h/4; y = y + v*h/4
            return P, S, r.integers(0, L, self.n)
        return cached(("paths", self.key, self.speed, self.n), mk)
    def base(self, t, dur):
        im = plate(self.name).resize((W, H), Image.BICUBIC, box=self._b); F = self.field(); g = np.clip((F["spd"]*3.6 - self.lo)/(self.hi - self.lo), 0, 1); g = cached(("wg", self.key), lambda: Image.fromarray((g**1.1*205).astype(np.uint8))); im.paste(self.glow, (0, 0), g.resize((W, H), Image.BICUBIC, box=[v/4 for v in self._b]))
        P, S, ph = self.paths(); L = len(P); k = (int(t*30) + ph) % L; tail = 15; b = self._b; sc = W/(b[2] - b[0]); a = np.asarray(im).copy(); idx = np.arange(self.n); ok = k >= tail; idx = idx[ok]; seg = np.stack([P[k[idx] - j, idx] for j in range(tail, -1, -3)], 1); seg = (seg - np.array([b[0], b[1]], np.float32))*sc; s = S[k[idx], idx]
        vis = (seg[:, :, 0].max(1) > -20) & (seg[:, :, 0].min(1) < W + 20) & (seg[:, :, 1].max(1) > -20) & (seg[:, :, 1].min(1) < H + 20) & (np.hypot(*(seg[:, -1] - seg[:, 0]).T) < 420); seg, s, age = seg[vis], s[vis], (k[idx]/L)[vis]; m = np.zeros((H, W), np.uint8); lv = np.clip((s - self.lo*0.6)/(self.hi - self.lo*0.6), 0, 1)*np.clip(np.minimum(age, 1-age)*8, 0, 1)
        for q in range(1, 7):
            w = (lv > (q-1)/6) & (lv <= q/6)
            if w.any(): cv2.polylines(m, list(np.round(seg[w]*S_).astype(np.int32)), False, int(60 + 195*q/6), 2 if q < 3 else 4, cv2.LINE_AA, SH_)
        k3 = (m.astype(np.float32)/255)[..., None]; a = (a + (rgb(self.hot) - a)*k3*0.92).astype(np.uint8); return Image.fromarray(a)

# ------------------------------------------------ cards
class Card(Visual):
    """Words over a blurred photo. els: (tile, x, y, time in, anchor)"""
    def __init__(self, bg, els=(), dark=0.58, z=(1.04, 1.0), lt=None, extra=None): self.bg, self.els, self.dark, self.z, self.lt, self.extra = bg, list(els), dark, z, lt, extra; self.credit = ("Background: " + PHOTO[bg]["credit"]) if bg else None
    def frame(self, t, dur):
        im = camera(blur_bg(self.bg, self.dark), t, dur, self.z[0], self.z[1], fast=True) if self.bg else Image.fromarray(navy())
        for tile, x, y, t0, anc in self.els: put(im, tile, x, y + 18*(1 - ease((t - t0)/0.5)), fade(t, t0, 0.5), anc)
        if self.extra: self.extra(im, t, dur)
        return im
def QUOTE(text, who, role, bg, size=66, t=0.2, src=None, hl=None, t_who=None):
    q = text_tile("“" + text + "”", font(BOLD, size), CREAM, maxw=1480, spacing=1.2); h = q.height; cy = H/2 - 30; tw = t + 0.5 if t_who is None else t_who
    c = Card(bg, [(text_tile("“", font(BLACK, 230), AMBER), W/2, cy - h/2 - 60, t, "mm"), (q, W/2, cy + 20, t + 0.1, "mm"), (text_tile(who, font(BOLD, 42), TEAL), W/2, cy + h/2 + 75, tw, "mm"), (text_tile(role, font(MED, 33), INK2, maxw=1500), W/2, cy + h/2 + 128, tw + 0.15, "mm")]); return c
def BIG(num, cap, bg, t=(0.2, 0.7), size=280, color=AMBER, sub=None, kicker=None, dark=0.55):
    e = [(text_tile(num, font(BLACK, size), color), W/2, H/2 - 40, t[0], "mm"), (text_tile(cap, font(SEMI, 50), CREAM, maxw=1500), W/2, H/2 + size*0.55 + 20, t[1], "mm")]
    if kicker: e.append((text_tile(kicker.upper(), font(SEMI, 36), TEAL, tracking=4), W/2, H/2 - size*0.62 - 50, max(0, t[0]-0.1), "mm"))
    if sub: e.append((text_tile(sub, font(MED, 34), INK2, maxw=1500), W/2, H/2 + size*0.55 + 95, t[1] + 0.4, "mm"))
    return Card(bg, e, dark=dark)

# ------------------------------------------------ charts
class Plot(Visual):
    title = None; sub = None
    def frame(self, t, dur): a = navy().copy(); self.t = t; self.shapes(a, t, dur); im = Image.fromarray(a); self.text(im, ImageDraw.Draw(im), t, dur); (header(im, self.title, self.sub, fade(t, 0.1)) if self.title else None); return im
    def shapes(self, a, t, dur): pass
    def text(self, im, d, t, dur): pass
def fmt(v): return f"{'+' if v > 0 else '−' if v < 0 else ''}{abs(v):g}"

class FourWinters(Plot):
    """Prairie average (Calgary, Edmonton, Saskatoon, Regina), running 7 days against normal, December to February."""
    title = "SINCE 1950: FOUR STRONG EL NIÑO WINTERS STARTED THIS MILD"; sub = "Prairie temperature compared with normal, 7-day average, December to February"
    credit = "Data: Environment Canada airport records (Calgary, Edmonton, Saskatoon, Regina; no Edmonton data in 1957–58), via NOAA · normal 1991–2020 · analysis: True West Canada"
    C = {"1958": "#8E9BA8", "1998": "#A9DBF9", "2016": "#E9A23B", "2024": "#3F9BD8"}
    def __init__(self, t_start=0.4, t_stop=3.2, t_drop=None, t_hl=None): self.t0, self.t1, self.t2, self.hl = t_start, t_stop, t_drop, t_hl or {}
    X0, X1, Y0, Y1 = 170, 1640, 930, 250
    def X(self, k): return self.X0 + k/83*(self.X1 - self.X0)
    def Y(self, v): return self.Y0 - (v + 18)/32*(self.Y0 - self.Y1)
    def upto(self, t):      # how far the lines are drawn: December first, the rest after t_drop
        a = 22*ease((t - self.t0)/(self.t1 - self.t0)); return a if self.t2 is None or t < self.t2 else a + 61*min(1, max(0, (t - self.t2)/4.2))
    def shapes(self, a, t, dur):
        z = self.Y(0); rect(a, self.X0, self.Y1, self.X1, z, WARM, 0.06); rect(a, self.X0, z, self.X1, self.Y0, COLD, 0.07)
        for v in (10, 5, -5, -10, -15): line(a, [(self.X0, self.Y(v)), (self.X1, self.Y(v))], GRID, 2)
        line(a, [(self.X0, z), (self.X1, z)], "#C9D6E0", 3); line(a, [(self.X(31), self.Y1), (self.X(31), self.Y0)], "#5F788C", 2, dash=(10, 8)); q = self.upto(t); self.e = {}
        for w in ("1958", "2016", "1998", "2024"):
            v = CD["four"][w]; n = int(q); P = [(self.X(k), self.Y(v[k])) for k in range(n+1) if v[k] is not None]
            if n < 83 and v[n] is not None and v[n+1] is not None: P.append((self.X(q), self.Y(v[n] + (v[n+1]-v[n])*(q-n))))
            dim = 1.0
            if self.hl: dim = 1.0 if any(w == k and t >= s for k, s in self.hl.items()) else (0.35 if any(t >= s for s in self.hl.values()) else 1.0)
            line(a, P, self.C[w], 9 if dim == 1 and self.hl and any(t >= s for s in self.hl.values()) else 7, dim)
            if P and q > 0.2: dot(a, P[-1][0], P[-1][1], 10, self.C[w], dim, ring="#0F1C2E"); self.e[w] = P[-1]
    def text(self, im, d, t, dur):
        f = font(SEMI, 28)
        for v in (10, 5, 0, -5, -10, -15): d.text((self.X0 - 16, self.Y(v)), "Normal" if v == 0 else fmt(v) + "°", font=f, fill=INK2, anchor="rm")
        for k, s in ((0, "Dec 1"), (31, "Jan 1"), (62, "Feb 1"), (83, "Feb 22")): d.text((self.X(k), self.Y0 + 16), s, font=f, fill=INK2, anchor="mt")
        d.text((self.X0 + 16, self.Y1 + 12), "WARMER THAN NORMAL", font=font(BOLD, 24), fill="#E9A27A", anchor="lt"); d.text((self.X0 + 16, self.Y0 - 14), "COLDER THAN NORMAL", font=font(BOLD, 24), fill="#8CC4EA", anchor="lb")
        if self.t2 is None: return
        for w, k, s, side in (("1958", 72, "Feb 1958", "l"), ("1998", 37, "Jan 1998", "l"), ("2024", 41, "Jan 2024", "r"), ("2016", 74, "2016 stayed mild", "r")):
            tt = self.t2 + max(0, (k - 21)/61*4.2) + 0.15; x, y = self.X(k), self.Y(CD["four"][w][k]); a = fade(t, tt, 0.35)
            if a > 0: put(im, boxed(s, BOLD, 34, "#0F1C2E" if w == "2016" else "#FFFFFF", {"2016": "#E9A23B", "1958": "#5F788C"}.get(w, "#2C7FBD"), pad=(14, 2), alpha=255), *({"1958": (x, y + 16), "1998": (x - 30, y + 16), "2024": (x + 34, y - 8), "2016": (x, y - 26)}[w]), a, {"1958": "mt", "1998": "rt", "2024": "lt", "2016": "mb"}[w])

class Oni(Plot):
    title = "HOW STRONG IS THIS ONE?"; sub = "NOAA’s Oceanic Niño Index, highest 3-month value of each strong El Niño since 1950"
    credit = "Data: NOAA Climate Prediction Center, Oceanic Niño Index · 2026: September–November, still rising in NOAA’s December update"
    def __init__(self, t0=0.3, t_now=2.0): self.t0, self.t1 = t0, t_now
    def shapes(self, a, t, dur):
        self.K = list(CD["oni"]); X0, X1, Y0 = 190, 1760, 890; self.Y = lambda v: Y0 - v/3*590; self.X = lambda i: X0 + (i + .5)*(X1 - X0)/len(self.K)
        for v in (1, 2, 3): line(a, [(X0, self.Y(v)), (X1, self.Y(v))], GRID, 2)
        line(a, [(X0, Y0), (X1, Y0)], "#8FA6B8", 3)
        for i, k in enumerate(self.K):
            now = i == len(self.K)-1; t0 = self.t1 if now else self.t0 + i*0.1; p = ease((t - t0)/(1.3 if now else 0.6)); v = CD["oni"][k]*p; x = self.X(i)
            if p > 0: rect(a, x - 46, self.Y(v), x + 46, Y0 + 6, AMBER if now else "#6F8CA3", 1.0, r=8); rect(a, x - 46, Y0 - 1, x + 46, Y0 + 8, "#0F1C2E")
        line(a, [(X0, Y0), (X1, Y0)], "#8FA6B8", 3)
        if t > self.t1 + 1.0: y = self.Y(2.59); line(a, [(self.X(7) + 50, y), (self.X(9) + 60, y)], CREAM, 4, fade(t, self.t1 + 1.0)*0.9, dash=(14, 10))
    def text(self, im, d, t, dur):
        for v in (0, 1, 2, 3): d.text((172, self.Y(v)), str(v), font=font(SEMI, 28), fill=INK2, anchor="rm")
        for i, k in enumerate(self.K):
            now = i == len(self.K)-1; t0 = (self.t1 + 0.9) if now else self.t0 + i*0.1 + 0.3; y = int(k); s = "NOW" if now else f"{y-1}–{str(y)[2:]}"; put(im, T(s, BLACK if now else SEMI, 38 if now else 28, AMBER if now else INK2), self.X(i), 928, fade(t, self.t1 if now else self.t0 + i*0.1)); put(im, T(f"{CD['oni'][k]:.2f}", BLACK, 54 if now else 32, CREAM), self.X(i), self.Y(CD["oni"][k]) - 8, fade(t, t0), "mb")
        if t > self.t1 + 1.2: put(im, T("old record", SEMI, 30, INK2), self.X(8), self.Y(2.59) - 10, fade(t, self.t1 + 1.2), "mb")

class Brutal(Plot):
    """What the script means by a brutal week."""
    title = "WHAT WE MEAN BY A BRUTAL WEEK"; credit = "Illustration · definition: True West Canada"
    def __init__(self, t0=0.3, t_avg=2.0): self.t0, self.t1 = t0, t_avg
    V = (-8.5, -11, -13, -12, -10.5, -9.5, -8)
    def shapes(self, a, t, dur):
        z = 330; self.Y = lambda v: z - v*38
        line(a, [(330, z), (1640, z)], "#C9D6E0", 4)
        for i, v in enumerate(self.V):
            p = ease((t - self.t0 - i*0.16)/0.5); x = 470 + i*165
            if p > 0: rect(a, x - 52, z - 6, x + 52, self.Y(v*p), COLD, 1, r=10); rect(a, x - 52, z - 8, x + 52, z - 2, "#13243A")
        line(a, [(330, z), (1640, z)], "#C9D6E0", 4)
        if t > self.t1: y = self.Y(-10); line(a, [(330, y), (330 + 1310*ease((t - self.t1)/0.6), y)], AMBER, 6, dash=(22, 12))
    def text(self, im, d, t, dur):
        d.text((310, 330), "Normal", font=font(BOLD, 36), fill=CREAM, anchor="rm")
        for i in range(7): put(im, T(f"Day {i+1}", SEMI, 30, INK2), 470 + i*165, 282, fade(t, self.t0 + i*0.16), "mm")
        if t > self.t1: put(im, T("10 °C colder", BOLD, 36, AMBER), 310, self.Y(-10), fade(t, self.t1), "rm")
        put(im, T("7 days in a row that average at least 10 °C colder than normal", BOLD, 46, CREAM), W/2, 930, fade(t, self.t1 + 0.5))

class Odds(Plot):
    """One square per winter: did the Prairies get a brutal week after New Year?"""
    title = "WINTERS WITH A BRUTAL PRAIRIE WEEK AFTER NEW YEAR"; sub = "Every winter since 1950 · one square = one winter"
    credit = "Data: Environment Canada airport records (Calgary, Edmonton, Saskatoon, Regina), via NOAA · winters 1950–51 to 2025–26 · analysis: True West Canada"
    def __init__(self, t0=0.4, t1=3.0): self.t0, self.t1 = t0, t1
    def shapes(self, a, t, dur):
        n, N = CD["ordinary"]; s, g = 62, 12
        for i in range(N):
            p = ease((t - self.t0 - i*0.018)/0.3); x = 150 + (i % 14)*(s + g); y = 372 + (i//14)*(s + g)
            if p > 0: rect(a, x, y, x + s, y + s, COLD if i < n else "#31485F", p, r=9)
        S, G = 116, 18
        for i in range(9):
            p = ease((t - self.t1 - i*0.08)/0.3); x = 1330 + (i % 3)*(S + G); y = 372 + (i//3)*(S + G)
            if p > 0: rect(a, x, y, x + S, y + S, COLD if i < 5 else "#31485F", p, r=12)
        line(a, [(1255, 270), (1255, 880)], "#3A526A", 3)
    def text(self, im, d, t, dur):
        put(im, T("ORDINARY WINTERS", BLACK, 44, CREAM), 150, 300, fade(t, self.t0), "lm"); put(im, T("STRONG EL NIÑO", BLACK, 44, CREAM), 1330, 300, fade(t, self.t1), "lm")
        put(im, T("59 of 67", BLACK, 110, CREAM), 150, 850, fade(t, self.t0 + 1.4), "lm"); put(im, T("almost 9 in 10", SEMI, 42, INK2), 660, 866, fade(t, self.t0 + 1.6), "lm")
        put(im, T("5 of 9", BLACK, 110, AMBER), 1330, 850, fade(t, self.t1 + 0.8), "lm")
        for x, c, s in ((150, COLD, "had a brutal week"), (560, "#31485F", "did not")): d.rounded_rectangle((x, 955, x + 34, 989), radius=6, fill=c); d.text((x + 48, 972), s, font=font(SEMI, 30), fill=INK2, anchor="lm")

class Daily(Plot):
    """One city's daily average temperature against its normal: warm days filled orange, cold days blue."""
    credit = "Data: Environment Canada, Edmonton International Airport, via NOAA · daily average temperature · normal 1991–2020"
    def __init__(self, key, title, sub, t0=0.4, legs=((0, 1.0),), notes=(), lo=-44, hi=14, focus=None): self.key, self.title, self.sub, self.t0, self.legs, self.notes, self.lo, self.hi, self.focus = key, title, sub, t0, legs, notes, lo, hi, focus
    def upto(self, t):      # legs: (time, share of the winter drawn by then)
        L = [(self.t0, 0.0)] + list(self.legs)
        if t >= L[-1][0]: return L[-1][1]
        for (a, x), (b, y) in zip(L, L[1:]):
            if a <= t < b: return x + (y - x)*(t - a)/(b - a)
        return 0.0
    def shapes(self, a, t, dur):
        D = CD[self.key]; n = len(D); X0, X1, Y0, Y1 = 190, 1750, 930, 240; self.X = lambda k: X0 + k/(n-1)*(X1 - X0); self.Y = lambda v: Y0 - (v - self.lo)/(self.hi - self.lo)*(Y0 - Y1); self.D = D
        for v in range(-40, self.hi + 1, 10): line(a, [(X0, self.Y(v)), (X1, self.Y(v))], GRID, 2)
        q = self.upto(t)*(n-1); m = int(q); xs = [self.X(k) for k in range(m+1)]; T1 = [self.Y(D[k][1]) for k in range(m+1)]; N1 = [self.Y(x[2]) for x in D]
        if q > m and m+1 < n: xs.append(self.X(q)); T1.append(self.Y(D[m][1] + (D[m+1][1] - D[m][1])*(q-m)))
        if len(xs) > 1:      # fill between the two lines, split where they cross
            fx = np.linspace(xs[0], xs[-1], max(2, int((xs[-1]-xs[0])/2))); ty = np.interp(fx, xs, T1); ny = np.interp(fx, [self.X(k) for k in range(n)], N1)
            for c, u in ((WARM, np.minimum(ty, ny)), (COLD, np.maximum(ty, ny))): poly(a, list(zip(fx, u)) + list(zip(fx[::-1], ny[::-1])), c, 0.72)
        line(a, [(self.X(k), N1[k]) for k in range(n)], CREAM, 4, 0.9, dash=(16, 9))
        if len(xs) > 1: line(a, list(zip(xs, T1)), "#FFFFFF", 4); dot(a, xs[-1], T1[-1], 9, "#FFFFFF", 1)
        self.q = q
    def text(self, im, d, t, dur):
        for v in range(-40, self.hi + 1, 10): d.text((174, self.Y(v)), f"{fmt(v)}°", font=font(SEMI, 28), fill=INK2, anchor="rm")
        for k, x in enumerate(self.D):
            if x[0][8:] == "01": d.text((self.X(k), 948), dt.date.fromisoformat(x[0]).strftime("%b 1, %Y") if x[0][5:7] != "02" else "Feb 1", font=font(SEMI, 28), fill=INK2, anchor="mt")
        put(im, T("Normal", SEMI, 32, CREAM), self.X(len(self.D)-1) + 14, self.Y(self.D[-1][2]), 0.95, "lm")
        for (tt, day, val, text, bg, dx, dy, anc) in self.notes:
            k = next(i for i, x in enumerate(self.D) if x[0] == day); put(im, boxed(text, BLACK, 40, "#FFFFFF", bg, pad=(18, 4), alpha=255), self.X(k) + dx, self.Y(val) + dy, fade(t, tt, 0.35), anc)

class Window(Plot):
    """Nine strong El Nino winters, January and February: when the brutal week came, if it came."""
    title = "NINE STRONG EL NIÑO WINTERS"; sub = "The week the Prairies turned brutally cold, if it happened"
    credit = "Data: Environment Canada airport records (Calgary, Edmonton, Saskatoon, Regina), via NOAA · strong = NOAA index of 1.5 or more · analysis: True West Canada"
    def __init__(self, t_rows=0.3, t_weeks=2.5, t_band=6.0, t_note=None, step=0.12): self.t0, self.t1, self.t2, self.t3, self.step = t_rows, t_weeks, t_band, t_note, step
    def shapes(self, a, t, dur):
        self.X = lambda k: 420 + k/59*1360; self.Yr = lambda i: 292 + i*66; self.K = list(CD["weeks"]); b = fade(t, self.t2, 0.6)
        for i in range(9):
            p = fade(t, self.t0 + i*self.step, 0.3); q = ease((t - self.t0 - i*self.step)/0.45); rect(a, 420, self.Yr(i) - 22, 420 + 1360*q, self.Yr(i) + 22, "#1B3049", p, r=8)
        if b > 0: rect(a, self.X(0), 252, self.X(11), 292 + 8*66 + 34, AMBER, 0.20*b, r=6); line(a, [(self.X(11), 252), (self.X(11), 854)], AMBER, 4, b); line(a, [(self.X(0), 252), (self.X(0), 854)], AMBER, 4, b)
        line(a, [(self.X(31), 262), (self.X(31), 850)], "#5F788C", 2, dash=(10, 8)); j = 0
        for i, k in enumerate(self.K):
            v = CD["weeks"][k]
            if v[3]:
                d0 = dt.date.fromisoformat(v[2]); s = (d0 - dt.date(d0.year, 1, 1)).days; p = ease((t - self.t1 - j*0.45)/0.35); j += 1
                if p > 0: rect(a, self.X(s), self.Yr(i) - 24*p, self.X(s + 7), self.Yr(i) + 24*p, COLD, p, r=8)
    def text(self, im, d, t, dur):
        j = 0
        for i, k in enumerate(self.K):
            y = int(k); v = CD["weeks"][k]; hit = v[3]; p = fade(t, self.t0 + i*self.step, 0.3); put(im, T(f"{y-1}–{str(y)[2:]}", BOLD, 36, CREAM), 390, self.Yr(i), p, "rm")
            if hit:
                d0 = dt.date.fromisoformat(v[2]); s = (d0 - dt.date(d0.year, 1, 1)).days; put(im, T(f"{d0:%b} {d0.day} · {v[1]}, {abs(v[0]):.0f}° colder than normal", SEMI, 31, CREAM), self.X(s + 7) + 16 if s < 30 else self.X(s) - 16, self.Yr(i), fade(t, self.t1 + j*0.45 + 0.2), "lm" if s < 30 else "rm"); j += 1
            else: put(im, T("no brutal week", MED, 28, "#8299AC"), self.X(16), self.Yr(i), fade(t, self.t1 + 2.4), "lm")
        for k, s in ((0, "Jan 1"), (14, "Jan 15"), (31, "Feb 1"), (45, "Feb 15")): d.text((self.X(k), 872), s, font=font(SEMI, 28), fill=INK2, anchor="mt")
        if t > self.t2: put(im, boxed("Jan 1–11: four of the five", BLACK, 42, "#0F1C2E", AMBER, pad=(18, 4), alpha=255), self.X(0), 930, fade(t, self.t2 + 0.3), "lt")
        if self.t3 and t > self.t3: put(im, T("Only nine winters: a pattern, not a law", BOLD, 40, CREAM), 1780, 956, fade(t, self.t3), "rm")

class Runs(Plot):
    """NOAA's 31 model runs, one line each: the coldest Prairie city's 7-day average against normal."""
    credit = "Data: NOAA GEFS, 31 runs, corrected for each city’s recent error · coldest of Calgary, Edmonton, Saskatoon, Regina · analysis: True West Canada"
    def __init__(self, key, title, n, t_lines=0.4, d_lines=3.0, t_hit=4.0, sub="Each line is one run: the coldest Prairie city, 7-day average compared with normal"): self.key, self.title, self.n, self.t0, self.dl, self.t1, self.sub = key, title, n, t_lines, d_lines, t_hit, sub
    def shapes(self, a, t, dur):
        R = CD[self.key]; self.R = R; m = len(R["lines"][0]); X0, X1, Y0, Y1 = 190, 1330, 930, 250; self.X = lambda k: X0 + k/(m-1)*(X1 - X0); self.Y = lambda v: Y0 - (v + 15)/31*(Y0 - Y1)
        rect(a, X0, self.Y(-10), X1, Y0, COLD, 0.16)
        for v in (15, 10, 5, -5, -15): line(a, [(X0, self.Y(v)), (X1, self.Y(v))], GRID, 2)
        line(a, [(X0, self.Y(0)), (X1, self.Y(0))], "#C9D6E0", 3); line(a, [(X0, self.Y(-10)), (X1, self.Y(-10))], AMBER, 4, dash=(18, 10)); hit = t >= self.t1
        for i, L in enumerate(sorted(R["lines"], key=lambda L: min(L), reverse=True)):
            p = min(1, max(0, (t - self.t0 - i*0.03)/self.dl)); q = p*(m-1); k = int(q); P = [(self.X(j), self.Y(L[j])) for j in range(k+1)]
            if k < m-1: P.append((self.X(q), self.Y(L[k] + (L[k+1]-L[k])*(q-k))))
            cold = min(L) <= -10; line(a, P, "#5DB7F2" if cold and hit else "#9DB1C2", 8 if cold and hit else 3, 1.0 if cold and hit else (0.42 if hit else 0.62))
        for i in range(31):
            p = ease((t - self.t0 - i*0.03)/0.3); x, y = 1450 + (i % 6)*64, 430 + (i//6)*64; c = i < self.n and t >= self.t1 + i*0.15
            if p > 0: dot(a, x, y, 22 if not c else 24, "#5DB7F2" if c else "#3A526A", p)
    def text(self, im, d, t, dur):
        for v in (15, 10, 5, 0, -5, -10, -15): d.text((174, self.Y(v)), "Normal" if v == 0 else f"{fmt(v)}°", font=font(SEMI, 28), fill=AMBER if v == -10 else INK2, anchor="rm")
        s = dt.date.fromisoformat(self.R["start"]); m = len(self.R["lines"][0])
        for k in (0, 6, 12, 18): q = s + dt.timedelta(k); d.text((self.X(k), 946), f"{q:%b} {q.day}", font=font(SEMI, 28), fill=INK2, anchor="mt")
        d.text((self.X(m-1), 984), "week starting", font=font(MED, 25), fill="#8299AC", anchor="rt"); d.text((self.X(0) + 14, 916), "BRUTAL WEEK", font=font(BLACK, 32), fill="#8CC4EA", anchor="lb")
        put(im, T(f"{self.n} of 31", BLACK, 118, CREAM), 1610, 330, fade(t, self.t1 + 0.1)); put(im, T("runs show a brutal\nPrairie week by mid-January", SEMI, 36, INK2), 1610, 870, fade(t, self.t1 + 0.5))

class Backtest(Plot):
    title = "WHEN DID THE MODEL SEE IT COMING?"; sub = "Runs out of 31 with a brutal Prairie week by mid-January 2024, by the date of the forecast"
    credit = "Data: NOAA GEFS archive, winter 2023–24 · analysis: True West Canada"
    def __init__(self, t0=0.4, t_last=3.0, t_week=6.0, t_num=None): self.t0, self.t1, self.t2 = t0, t_last, t_week; self.tn = t_num or t_last + 0.3
    def shapes(self, a, t, dur):
        # one true time scale: 23 December to 14 January
        self.X = lambda d: 230 + (d - dt.date(2023, 12, 23)).days/22*1500; self.Y = lambda v: 860 - v/31*520
        for v in (10, 20, 31): line(a, [(190, self.Y(v)), (1790, self.Y(v))], GRID, 2)
        for i, (s, v) in enumerate(CD["bt"]):
            last = i == 4; t0 = self.t1 if last else self.t0 + i*0.45; p = ease((t - t0)/(max(0.6, self.tn - self.t1 + 0.5) if last else 0.6)); x = self.X(dt.date.fromisoformat(s))
            if p > 0: rect(a, x - 42, self.Y(v*p), x + 42, 866, "#5DB7F2" if last else "#6F8CA3", 1, r=8)
        rect(a, 185, 860, 1795, 868, "#13243A"); line(a, [(190, 860), (1790, 860)], "#8FA6B8", 3); x = self.X(dt.date(2024, 1, 12)); b = fade(t, self.t2)
        if b > 0: rect(a, x - 34, 330, x + 34 + 2*68, 860, COLD, 0.30*b, r=6); y = 300; x4 = self.X(dt.date(2024, 1, 4)); q = ease((t - self.t2)/0.8); xe = x4 + (x - 40 - x4)*q; line(a, [(x4, y), (xe, y)], AMBER, 7); (poly(a, [(xe + 22, y), (xe - 8, y - 17), (xe - 8, y + 17)], AMBER) if q > .9 else None)
    def text(self, im, d, t, dur):
        for v in (0, 10, 20, 31): d.text((174, self.Y(v)), str(v), font=font(SEMI, 28), fill=INK2, anchor="rm")
        for i, (s, v) in enumerate(CD["bt"]):
            last = i == 4; t0 = self.t1 if last else self.t0 + i*0.45; x = self.X(dt.date.fromisoformat(s)); q = dt.date.fromisoformat(s); put(im, T(str(v), BLACK, 84 if last else 52, CREAM), x, self.Y(v) - 4, fade(t, self.tn if last else t0 + 0.3), "mb"); put(im, T(f"{q:%b} {q.day}", BOLD, 34, CREAM if last else INK2), x, 906, fade(t, t0))
        if t > self.t2: x = self.X(dt.date(2024, 1, 12)); put(im, T("about one week", BLACK, 44, AMBER), (self.X(dt.date(2024, 1, 4)) + x)/2 - 10, 246, fade(t, self.t2 + 0.3)); put(im, T("−45.9\n−45.3\n−45.1", BLACK, 46, CREAM), x + 68, 470, fade(t, self.t2 + 0.4)); put(im, T("Edmonton,\nJan 12, 13, 14", BOLD, 30, CREAM), x + 68, 916, fade(t, self.t2 + 0.4))

class VortexRuns(Plot):
    title = "WILL THE POLAR VORTEX HOLD?"; sub = "31 NOAA model runs · average west wind around the Arctic at 60° north, 30 km up"
    credit = "Data: NOAA GEFS run of 23 Dec 2026, wind at 10 hPa · “breaks down” = the average wind reverses, the standard definition · analysis: True West Canada"
    def __init__(self, t0=0.4, t_mid=4.0, t_end=7.0): self.t0, self.t1, self.t2 = t0, t_mid, t_end
    def shapes(self, a, t, dur):
        V = CD["vortex"]; self.H = V["step"]; X0, X1, Y0, Y1 = 230, 1790, 930, 250; self.X = lambda h: X0 + h/816*(X1 - X0); self.Y = lambda v: Y0 - (v + 110)/350*(Y0 - Y1)
        rect(a, X0, self.Y(0), X1, Y0, COLD, 0.14)
        for v in (200, 100, -100): line(a, [(X0, self.Y(v)), (X1, self.Y(v))], GRID, 2)
        line(a, [(X0, self.Y(0)), (X1, self.Y(0))], AMBER, 4, dash=(18, 10)); mid = 24*21; end = 816
        lim = mid*ease((t - self.t0)/(self.t1 - self.t0 - 0.2)) if t < self.t1 else mid + (end - mid)*min(1, (t - self.t1)/(self.t2 - self.t1))
        for L in sorted(V["lines"], key=lambda L: min(x for x in L if x is not None), reverse=True):
            P = [(self.X(h), self.Y(v)) for h, v in zip(self.H, L) if v is not None and h <= lim]; k = next((i for i, h in enumerate(self.H) if h > lim), None)
            if k and L[k] is not None and L[k-1] is not None: f = (lim - self.H[k-1])/(self.H[k] - self.H[k-1]); P.append((self.X(lim), self.Y(L[k-1] + (L[k]-L[k-1])*f)))
            br = next((i for i, (h, v) in enumerate(zip(self.H, L)) if v is not None and v < 0 and h <= lim), None); line(a, P, "#5DB7F2" if br is not None else "#9DB1C2", 5 if br is not None else 3, 0.95 if br is not None else 0.6)
        self.broke = sum(any(v is not None and v < 0 and h <= lim for h, v in zip(self.H, L)) for L in V["lines"]); self.lim = lim
    def text(self, im, d, t, dur):
        for v in (200, 100, 0, -100): d.text((212, self.Y(v)), f"{fmt(v)}", font=font(SEMI, 28), fill=AMBER if v == 0 else INK2, anchor="rm")
        d.text((212, self.Y(200) - 34), "km/h", font=font(MED, 25), fill="#8299AC", anchor="rm")
        for k in (0, 9, 15, 21, 27, 34): q = dt.date(2026, 12, 23) + dt.timedelta(k); d.text((self.X(24*k), 946), f"{q:%b} {q.day}", font=font(SEMI, 28), fill=INK2, anchor="mt")
        d.text((250, self.Y(0) + 14), "BROKEN: the ring of wind has reversed", font=font(BOLD, 32), fill="#8CC4EA", anchor="lt")
        put(im, boxed(f"{self.broke} of 31 broken", BLACK, 60, "#0F1C2E" if self.broke else CREAM, "#5DB7F2" if self.broke else "#1B3049", pad=(22, 4), alpha=255), 1790, 226, fade(t, self.t0 + 0.6), "rt")

class Breaks(Plot):
    title = "DOES A BROKEN VORTEX FREEZE CANADA?"
    credit = "Data: NOAA Chemical Sciences Laboratory list of major breakdowns (ERA5), Dec–Feb 1958–2024; Environment Canada records via NOAA · analysis: True West Canada"
    def __init__(self, t_dots=0.3, t_pr=4.0, t_on=9.0, step=0.05, t_pr2=None, t_d=None, t_no=None): self.step = step; self.gap = {t_pr: (t_pr2 - t_pr) if t_pr2 else 0.5, t_on: 0.5}; self.td, self.tno = t_d, t_no; self.t0, self.t1, self.t2 = t_dots, t_pr, t_on; self.sub = "36 mid-winter breakdowns since 1958, and the six weeks after each one"
    def shapes(self, a, t, dur):
        X = lambda y: 210 + (y - 1957)/69*1500; self.X = X; line(a, [(210, 340), (1720, 340)], "#5F788C", 3)
        for i, s in enumerate(CD["breaks"]):
            q = dt.date.fromisoformat(s); p = ease((t - self.t0 - i*self.step)/0.3)
            if p > 0: dot(a, X(q.year + (q.timetuple().tm_yday/365)), 340, 13, "#5DB7F2", p, ring="#0F1C2E")
        self.Y = lambda v: 560 - v*150
        for cx, t0, vals in ((560, self.t1, (-0.6, -1.3)), (1360, self.t2, (-0.7, -0.7))):
            b = fade(t, t0); line(a, [(cx - 270, 560), (cx + 270, 560)], "#C9D6E0", 3, b)
            for k, v in enumerate(vals): p = ease((t - t0 - 0.2 - self.gap[t0]*k)/0.9); x = cx - 125 + k*250; (rect(a, x - 62, 562, x + 62, self.Y(v*p), ("#6F8CA3", "#5DB7F2")[k], 1, r=8) if p > 0.02 else None)
    def text(self, im, d, t, dur):
        n = min(36, max(0, int((t - self.t0)/self.step) + 1)); put(im, T(str(n), BLACK, 96, "#5DB7F2"), 1760, 200, fade(t, self.t0), "rm"); put(im, T("breakdowns", SEMI, 34, INK2), 1760, 268, fade(t, self.t0), "rm")
        for y in range(1960, 2021, 10): d.text((self.X(y), 372), str(y), font=font(SEMI, 27), fill=INK2, anchor="mt")
        for cx, t0, n, vals in ((560, self.t1, "PRAIRIES", (-0.6, -1.3)), (1360, self.t2, "ONTARIO AND QUEBEC", (-0.7, -0.7))):
            put(im, T(n, BLACK, 44, CREAM), cx, 482, fade(t, t0)); put(im, T("Normal", SEMI, 27, INK2), cx - 282, 560, fade(t, t0), "rm")
            for k, v in enumerate(vals): x = cx - 125 + k*250; put(im, T(f"{fmt(v)}°", BLACK, 58, CREAM), x, self.Y(v) + 4, fade(t, t0 + 0.7 + self.gap[t0]*k), "mt"); put(im, T(("Other\nwinters", "After a\nbreakdown")[k], SEMI, 32, INK2), x, 856, fade(t, t0 + 0.2 + self.gap[t0]*k), "mt")
        if self.td: put(im, T("0.7°\ncolder", BLACK, 58, AMBER), 960, 700, fade(t, self.td))
        if self.tno: put(im, T("no\ndifference", BLACK, 48, AMBER), 1770, 700, fade(t, self.tno))

class TwoVortex(Plot):
    title = "THE TWO JANUARIES AND THE VORTEX"; credit = "Data: NOAA CSL list of major breakdowns; Environment Canada records via NOAA · analysis: True West Canada"
    def __init__(self, t1=0.4, t2=3.2, t3=5.0): self.t1, self.t2, self.t3 = t1, t2, t3
    def shapes(self, a, t, dur):
        self.X = lambda d: 420 + (d - 1)/30*1330
        for y, t0, s in ((400, self.t1, 6), (720, self.t2, 11)):
            b = fade(t, t0); rect(a, 420, y - 40, 1750, y + 40, "#1B3049", b, r=10); p = ease((t - t0 - 0.3)/0.5); rect(a, self.X(s), y - 40*p, self.X(s + 7), y + 40*p, COLD, p, r=10)
        b = fade(t, self.t3); x = self.X(16)
        if b > 0: line(a, [(x, 640), (x, 800)], AMBER, 8, b)
    def text(self, im, d, t, dur):
        put(im, T("1998", BLACK, 72, CREAM), 380, 400, fade(t, self.t1), "rm"); put(im, T("2024", BLACK, 72, CREAM), 380, 720, fade(t, self.t2), "rm")
        put(im, T("brutal week", BOLD, 34, "#FFFFFF"), (self.X(6) + self.X(13))/2, 400, fade(t, self.t1 + 0.5)); put(im, T("brutal week", BOLD, 34, "#FFFFFF"), (self.X(11) + self.X(18))/2 - 40, 720, fade(t, self.t2 + 0.5))
        put(im, T("The vortex never broke that winter", BOLD, 40, CREAM), self.X(1), 490, fade(t, self.t1 + 0.9), "lm"); put(im, boxed("Vortex breaks: Jan 16", BLACK, 40, "#0F1C2E", AMBER, pad=(18, 4), alpha=255), self.X(16), 632, fade(t, self.t3 + 0.1), "mb"); put(im, T("Coldest nights: Jan 12, 13 and 14", BOLD, 40, CREAM), self.X(1), 832, fade(t, self.t3 + 0.6), "lm")
        for k in (1, 8, 15, 22, 31): d.text((self.X(k), 900), f"Jan {k}", font=font(SEMI, 28), fill=INK2, anchor="mt")

class Board(Plot):
    """The city board: nine squares per city, one per strong El Nino winter."""
    title = "DID THE BRUTAL WEEK REACH YOUR CITY?"; sub = "One square = one strong El Niño winter since 1950 · blue = brutal week · slash = no record"
    credit = "Data: Environment Canada airport records, via NOAA · a brutal week = 7 days averaging 10 °C or more below normal, January–February · analysis: True West Canada"
    N = {"Montreal": "Montréal"}
    def __init__(self, times): self.times = times
    def shapes(self, a, t, dur):
        s, g = 48, 16
        for i, (n, v) in enumerate(CD["board"].items()):
            y = 262 + i*67; p = fade(t, 0.3 + i*0.07, 0.3); on = t >= self.times[n]; q = ease((t - self.times[n])/0.35); rect(a, 260, y - 30, 1660, y + 30, "#24405C" if on and t < self.times[n] + 1.6 else "#16293F", p, r=10); o = sorted(v, key=lambda x: {True: 0, False: 1, None: 2}[x])
            for k, x in enumerate(o):
                X = 700 + k*(s + g); rect(a, X, y - s/2, X + s, y + s/2, "#2A4058", p, r=8)
                if x is True and on: rect(a, X, y - s/2, X + s, y + s/2, "#5DB7F2", ease((t - self.times[n] - k*0.07)/0.25), r=8)
                if x is None: rect(a, X, y - s/2, X + s, y + s/2, "#16293F", 0.85*p, r=8); line(a, [(X + 10, y + 14), (X + 38, y - 14)], "#4B657E", 3, p)
    def text(self, im, d, t, dur):
        for i, (n, v) in enumerate(CD["board"].items()):
            y = 262 + i*67; put(im, T(self.N.get(n, n), BOLD, 42, CREAM), 300, y, fade(t, 0.3 + i*0.07, 0.3), "lm"); c, m = sum(x is True for x in v), sum(x is not None for x in v); put(im, T(f"{c} of {m}" if c else "none", BLACK, 44, AMBER if c else INK2), 1620, y, fade(t, self.times[n], 0.3), "rm")

class Reserve(Plot):
    title = "ALBERTA’S POWER GRID, JANUARY 2024"; sub = "Megawatts"
    credit = "Data: Alberta Electric System Operator figures reported by CBC News, 13–14 Jan 2024"
    def __init__(self, t0=0.3, t1=2.0): self.t0, self.t1 = t0, t1
    def shapes(self, a, t, dur):
        p = ease((t - self.t0)/1.1); rect(a, 200, 380, 200 + 1520*p, 520, "#6F8CA3", 1, r=10); b = fade(t, self.t1); w = 1520*10/12384
        if b > 0: rect(a, 200, 690, 200 + max(3, w), 830, AMBER, b); ph = (t*0.8) % 1; dot(a, 201, 760, 20 + 60*ph, AMBER, 0.35*(1-ph)*b)
    def text(self, im, d, t, dur):
        put(im, T("Record demand, Thursday, January 11", BOLD, 40, CREAM), 200, 340, fade(t, self.t0), "lm"); put(im, T("12,384", BLACK, 96, "#FFFFFF"), 1690, 450, fade(t, self.t0 + 0.8), "rm")
        put(im, T("Lowest reserve, Saturday night, January 13", BOLD, 40, CREAM), 200, 650, fade(t, self.t1), "lm"); put(im, T("10", BLACK, 150, AMBER), 260, 760, fade(t, self.t1 + 0.2), "lm"); put(im, T("drawn to the same scale", MED, 32, INK2), 460, 790, fade(t, self.t1 + 0.6), "lm")

class SameStart(Plot):
    title = "THE START OF DECEMBER IN EDMONTON"; sub = "December 1–22, compared with normal"
    credit = "Data: Environment Canada, Edmonton International Airport · normal 1991–2020 · analysis: True West Canada"
    def __init__(self, t0=(0.4, 1.2, 2.4)): self.t0 = t0; r = CD["dec"]["Edmonton"]; self.V = (("1997", float(r["dec1_22_1997"]), "then −37.9"), ("2023", float(r["dec1_22_2023"]), "then −45.9"), ("2026", float(r["dec1_22_2026_anom"]), "then?"))
    def shapes(self, a, t, dur):
        line(a, [(260, 800), (1660, 800)], "#8FA6B8", 3)
        for i, (y, v, s) in enumerate(self.V): p = ease((t - self.t0[i])/0.8); x = 480 + i*480; (rect(a, x - 130, 800 - v*70*p, x + 130, 806, WARM if i < 2 else AMBER, 1, r=12) if p > 0 else None)
        rect(a, 255, 800, 1665, 809, "#13243A"); line(a, [(260, 800), (1660, 800)], "#8FA6B8", 3)
    def text(self, im, d, t, dur):
        for i, (y, v, s) in enumerate(self.V): x = 480 + i*480; put(im, T(f"+{v:.1f}°", BLACK, 104, CREAM), x, 800 - v*70 - 6, fade(t, self.t0[i] + 0.4), "mb"); put(im, T(y, BLACK, 60, CREAM), x, 846, fade(t, self.t0[i])); put(im, T(s, BOLD, 46, AMBER if i == 2 else "#8CC4EA"), x, 920, fade(t, self.t0[i] + 0.8))

class Dates(Plot):
    title = "THREE THINGS TO WATCH"; credit = "Dates: NOAA Climate Prediction Center; True West Canada analysis of past winters and NOAA’s 23 Dec 2026 model run"
    def __init__(self, times): self.times = times
    R = (("DEC", "31", "NOAA’s new January outlook", "Does the mild forecast hold?"), ("JAN", "1–11", "The old window", "Check your forecast every few days"), ("JAN", "15+", "The polar vortex", "Does the ring of wind break?"))
    def shapes(self, a, t, dur):
        for i in range(3):
            p = fade(t, 0.1 + i*0.12, 0.35); y = 330 + i*230; now = t >= self.times[i] and (i == 2 or t < self.times[i+1]); q = ease((t - self.times[i])/0.35) if now else 0; rect(a, 200, y - 92, 1720, y + 92, "#16293F", p, r=18); rect(a, 200, y - 92, 1720, y + 92, "#254566", q, r=18); rect(a, 200, y - 92, 480, y + 92, "#5F788C", p, r=18); rect(a, 200, y - 92, 480, y + 92, AMBER, q, r=18)
    def text(self, im, d, t, dur):
        for i, (m, n, h, s) in enumerate(self.R): p = fade(t, 0.1 + i*0.12, 0.35); y = 330 + i*230; put(im, T(m, BLACK, 40, "#0F1C2E"), 340, y - 52, p); put(im, T(n, BLACK, 92, "#0F1C2E"), 340, y + 22, p); put(im, T(h, BLACK, 58, CREAM), 540, y - 28, p, "lm"); put(im, T(s, SEMI, 38, INK2), 542, y + 40, p, "lm")

def alert(im, t, dur, t0=0.3, t1=1.6):
    """A drawn phone with the text of the public alert, as quoted by CBC."""
    a = fade(t, t0, 0.4)
    if a <= 0: return
    def mk():
        p = Image.new("RGBA", (640, 960), (0, 0, 0, 0)); d = ImageDraw.Draw(p); d.rounded_rectangle((0, 0, 639, 959), radius=70, fill="#05080D"); d.rounded_rectangle((16, 16, 623, 943), radius=58, fill="#101C2C"); d.rounded_rectangle((240, 34, 400, 62), radius=14, fill="#05080D")
        d.text((320, 200), "6:44", font=font(BLACK, 150), fill="#FFFFFF", anchor="mm"); d.text((320, 300), "p.m. · Saturday, January 13", font=font(SEMI, 34), fill="#C9D6E0", anchor="mm"); return p
    def card():
        w = 560; b = text_tile("Albertans are asked to immediately limit their electricity use to essential needs only.", font(SEMI, 34), "#FFFFFF", maxw=490, align="left", spacing=1.12); c = Image.new("RGBA", (w, b.height + 100), (0, 0, 0, 0)); d = ImageDraw.Draw(c); d.rounded_rectangle((0, 0, w-1, c.height-1), radius=30, fill="#B3261E"); d.text((34, 24), "EMERGENCY ALERT", font=font(BLACK, 38), fill="#FFFFFF"); c.paste(b, (26, 74), b); return c
    x = W - 820; sh = 5*math.sin(t*60)*max(0, 1 - abs(t - t1 - 0.3)/0.5) if t > t1 - 0.2 else 0; paste(im, cached("phone", mk), (x + sh, 70), a); b = fade(t, t1, 0.3)
    if b > 0: c = cached("alertc", card); paste(im, c, (x + 40 + sh, 400 + 30*(1 - out_back((t - t1)/0.4))), b)

class TitleCard(Visual):
    credit = None
    def frame(self, t, dur):
        self_ = cached("ttl_geo", lambda: Outlook([(0, 57, -97, 6400), (5, 56, -101, 5400)])); im = self_.frame(t, dur); im = Image.blend(im, Image.new("RGB", (W, H), "#070E18"), 0.62); a = T("WHO OWNS", BLACK, 130, CREAM, tracking=6, shadow=True); b = T("THIS WINTER?", BLACK, 200, AMBER, tracking=4, shadow=True)
        put(im, a, W/2, 400, fade(t, 0.25, 0.5)); put(im, b, W/2, 570, fade(t, 0.6, 0.5)); put(im, T("TRUE WEST CANADA", SEMI, 38, TEAL, tracking=9), W/2, 760, fade(t, 1.2, 0.5)); return im
class EndCard(Visual):
    credit = None
    def __init__(self, t_boxes): self.t0 = t_boxes
    def frame(self, t, dur):
        im = Image.blend(camera(blur_bg("end", 0.55), t, dur, 1.0, 1.06, fast=True), Image.new("RGB", (W, H), NAVY), 0.25); put(im, T("TRUE WEST CANADA", BLACK, 92, CREAM, tracking=5), W/2, 160, fade(t, 0.3)); put(im, T("Stories from Western Canada and the North", SEMI, 40, TEAL), W/2, 250, fade(t, 0.6)); a = fade(t, self.t0)
        if a > 0:
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); d.rounded_rectangle((180, 380, 1044, 866), radius=18, outline=(231, 169, 58, int(210*a)), width=4, fill=(8, 14, 24, int(150*a))); d.text((612, 623), "WATCH NEXT", font=font(BLACK, 46), fill=(243, 239, 230, int(255*a)), anchor="mm")
            d.ellipse((1270, 453, 1610, 793), outline=(231, 169, 58, int(210*a)), width=4, fill=(8, 14, 24, int(150*a))); d.text((1440, 623), "SUBSCRIBE", font=font(BLACK, 40), fill=(243, 239, 230, int(255*a)), anchor="mm"); im.paste(ov, (0, 0), ov)
        put(im, T("Where were you in January 1998, or January 2024?", BOLD, 42, CREAM), W/2, 960, fade(t, self.t0 + 1.2)); return im

# ------------------------------------------------ photos
PHOTO = {}
if os.path.exists(REPO + "/photos.json"):
    for _k, _v in json.load(open(REPO + "/photos.json")).items(): PHOTO[_k] = {"path": (REPO + "/photos/" + _v["file"]) if not _v["file"].startswith("/") else _v["file"], "credit": _v["credit"]}

# ------------------------------------------------ more charts and photo captions
class PrDec(Plot):
    """Every Prairie December since 1949 against normal."""
    title = "PRAIRIE DECEMBERS, 1949 TO 2025"; sub = "Average temperature compared with normal"
    credit = "Data: Environment Canada airport records (Calgary, Edmonton, Saskatoon, Regina), via NOAA · normal 1991–2020 · analysis: True West Canada"
    def __init__(self, t0=0.3, t_hl=2.5, t_rank=4.5): self.t0, self.t1, self.t2 = t0, t_hl, t_rank
    def shapes(self, a, t, dur):
        V = [(int(k), v) for k, v in CD["prdec"].items()]; X0, X1 = 190, 1780; self.X = lambda y: X0 + (y - 1948)/(2027 - 1948)*(X1 - X0); self.Y = lambda v: 590 - v*36
        for v in (5, -5, -10): line(a, [(X0, self.Y(v)), (X1, self.Y(v))], GRID, 2)
        for y, v in V:
            p = ease((t - self.t0 - (y - 1949)*0.018)/0.35); hl = y == 2023 and t >= self.t1; y0, y1 = sorted((self.Y(0), self.Y(v*p)))
            if p > 0: rect(a, self.X(y) - 7.5, y0, self.X(y) + 7.5, y1, AMBER if hl else (WARM if v > 0 else COLD), 1.0 if hl or t < self.t1 else 0.45, r=3)
        line(a, [(X0, self.Y(0)), (X1, self.Y(0))], "#C9D6E0", 3)
    def text(self, im, d, t, dur):
        for v in (5, 0, -5, -10): d.text((174, self.Y(v)), "Normal" if v == 0 else f"{fmt(v)}°", font=font(SEMI, 28), fill=INK2, anchor="rm")
        for y in range(1950, 2021, 10): d.text((self.X(y), 1000 - 24), str(y), font=font(SEMI, 28), fill=INK2, anchor="mt")
        put(im, boxed("December 2023: +7.1°", BLACK, 46, "#0F1C2E", AMBER, pad=(20, 4), alpha=255), self.X(2025), self.Y(7.1) - 18, fade(t, self.t1), "rb"); put(im, T("the mildest of them all", BOLD, 38, CREAM), self.X(2021), self.Y(7.1) + 36, fade(t, self.t2), "rm")
class CalJan(Plot):
    title = "JANUARY 2027"; credit = "The window: when four of five brutal Prairie weeks began in past strong El Niño winters · analysis: True West Canada"
    def __init__(self, t0=0.2, t_hl=1.2): self.t0, self.t1 = t0, t_hl
    def cell(self, k): q = k + 4; return 405 + (q % 7)*160, 300 + (q//7)*124      # 1 January 2027 is a Friday (Sunday first)
    def shapes(self, a, t, dur):
        for k in range(1, 32):
            x, y = self.cell(k); rect(a, x - 74, y - 56, x + 74, y + 56, "#1B3049", fade(t, self.t0 + k*0.012, 0.25), r=12)
            if k <= 14: rect(a, x - 74, y - 56, x + 74, y + 56, AMBER, ease((t - self.t1 - k*0.05)/0.25), r=12)
    def text(self, im, d, t, dur):
        for i, s in enumerate(("SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT")): put(im, T(s, SEMI, 28, INK2), 405 + i*160, 214, fade(t, self.t0))
        for k in range(1, 32): x, y = self.cell(k); on = k <= 14 and t > self.t1 + k*0.05 + 0.1; put(im, T(str(k), BLACK, 50, "#0F1C2E" if on else CREAM), x, y, fade(t, self.t0 + k*0.012, 0.25))
class HeatGrid(Plot):
    """Every day of December 1-22, 2026, in twelve cities: orange = warmer than normal, blue = colder."""
    title = "DECEMBER 2026, DAY BY DAY"; sub = "Each square is one day compared with normal"
    credit = "Data: Environment Canada daily airport records, December 1–22, 2026 · normal 1991–2020 · grey = no record · analysis: True West Canada"
    P = [(-14, "#2F7FC0"), (-6, "#3F9BD8"), (-0.01, "#A9CFE6"), (0.01, "#F3D3AE"), (5, "#E98B45"), (12, "#D4481F"), (20, "#A9231A")]
    def __init__(self, t0=0.3, d=5.0): self.t0, self.d = t0, d
    def shapes(self, a, t, dur):
        L = lut(self.P, -14, 20); q = (t - self.t0)/self.d*22
        for i, (n, row) in enumerate(CD["grid"].items()):
            for k, x in enumerate(row):
                p = ease((q - k - i*0.12)/0.9); X, Y = 420 + k*62, 208 + i*61
                rect(a, X, Y, X + 57, Y + 56, "#1B3049", 1.0, r=7)
                if p > 0: rect(a, X, Y, X + 57, Y + 56, "#4B5B6B" if x is None else "#%02X%02X%02X" % tuple(L[int(np.clip((x + 14)/34*1023, 0, 1023))]), p, r=7)
    def text(self, im, d, t, dur):
        for i, n in enumerate(CD["grid"]): put(im, T("Montréal" if n == "Montreal" else n, BOLD, 36, CREAM), 398, 208 + i*61 + 27, 1.0, "rm")
        for k in (0, 4, 9, 14, 19, 21): d.text((420 + k*62 + 28, 954), f"Dec {k+1}", font=font(SEMI, 27), fill=INK2, anchor="mt")
def caption(items, side="bottom"):
    """Large words over a photo. items: [(time, text, size, colour)] stacked; side: bottom or left."""
    def f(im, t, dur):
        a = fade(t, min(i[0] for i in items) - 0.15, 0.5)
        if a <= 0: return
        paste(im, shade_bottom() if side == "bottom" else shade_left(), (0, 0), a); tl = [T(s, BLACK, z, c, shadow=True, align="left") for _, s, z, c in items]; hh = sum(q.height - 14 for q in tl); y = (H - 130 - hh) if side == "bottom" else (H - hh)/2 - 10
        for (t0, s, z, c), q in zip(items, tl): paste(im, q, (90 - 24*(1 - ease((t - t0)/0.45)), y), fade(t, t0, 0.4)); y += q.height - 14
    return f
def qbox(text, who, t0, t1=None, x=90, y=None, w=1150, size=50):
    """A quotation in a panel over a moving map."""
    def f(g, im, t, dur):
        a = fade(t, t0, 0.45)
        if a <= 0: return
        def mk():
            q = text_tile("“" + text + "”", font(BOLD, size), CREAM, maxw=w - 90, align="left", spacing=1.16); n = text_tile(who, font(SEMI, 32), TEAL, maxw=w - 90, align="left"); b = Image.new("RGBA", (w, q.height + n.height + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(b); d.rounded_rectangle((0, 0, w-1, b.height-1), radius=16, fill=hexrgb("#0A1524", 232)); d.rectangle((0, 16, 8, b.height-17), fill=hexrgb(AMBER)); b.paste(q, (36, 14), q); b.paste(n, (38, q.height + 14), n); return b
        b = cached(("qb", text, who, w, size), mk); paste(im, b, (x, (H - 110 - b.height if y is None else y) + 24*(1 - a)), a)
    return f

class CityRow(Plot):
    """One city's first 22 days of December 2026, each day against normal."""
    credit = HeatGrid.credit
    def __init__(self, city, big, note, t_big=0.6, t_note=2.0): self.city, self.big, self.note, self.tb, self.tn = city, big, note, t_big, t_note; self.title = f"{city.upper()}, DECEMBER 1–22, 2026"; self.sub = "Each day compared with normal, °C"
    def shapes(self, a, t, dur):
        L = lut(HeatGrid.P, -14, 20)
        for k, x in enumerate(CD["grid"][self.city]):
            p = ease((t - 0.15 - k*0.045)/0.3); X, Y = 130 + (k % 11)*152, 232 + (k//11)*160
            if p > 0: rect(a, X, Y, X + 142, Y + 150, "#4B5B6B" if x is None else "#%02X%02X%02X" % tuple(L[int(np.clip((x + 14)/34*1023, 0, 1023))]), p, r=14)
    def text(self, im, d, t, dur):
        for k, x in enumerate(CD["grid"][self.city]):
            a = fade(t, 0.15 + k*0.045, 0.3); X, Y = 130 + (k % 11)*152 + 71, 232 + (k//11)*160; put(im, T(f"Dec {k+1}", SEMI, 26, "#0F1C2E"), X, Y + 28, a*0.8); put(im, T(f"{fmt(round(x))}°" if x is not None else "–", BLACK, 56, "#0F1C2E"), X, Y + 90, a)
        put(im, T(self.big, BLACK, 210, AMBER), 130, 740, fade(t, self.tb), "lm"); put(im, T(self.note, BOLD, 50, CREAM, align="left", spacing=1.3), 730, 740, fade(t, self.tn), "lm")
class Montage(Visual):
    """A few photos in quick succession under one caption."""
    def __init__(self, keys, step, over=None): self.keys, self.step, self.over = keys, step, over; self.credit = None
    def frame(self, t, dur):
        i = min(int(t/self.step), len(self.keys)-1); ph = Photo(self.keys[i], z=(1.03, 1.09)); im = ph.frame(t - i*self.step, self.step*1.3); self.credit = ph.credit
        if self.over: self.over(im, t, dur)
        return im
