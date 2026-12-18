# Visual building blocks: every visual has frame(t, dur) -> RGB Image (W x H)
import math, random, re, json, os
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from lib import *

PLATE = (2304, 1296)
def ease(x):
    x = max(0.0, min(1.0, x)); return x*x*(3-2*x)
def fade(t, t_in, d=0.5, t_out=None, dur=None, d_out=0.4):
    a = ease((t - t_in)/d) if d > 0 else (1.0 if t >= t_in else 0.0)
    if t_out is not None: a *= 1 - ease((t - t_out)/d_out)
    return a

_cache = {}
def cached(key, fn):
    if key not in _cache: _cache[key] = fn()
    return _cache[key]

def with_alpha(tile, a):
    if a >= 0.999: return tile
    t = tile.copy(); al = t.getchannel("A").point(lambda v: int(v*a)); t.putalpha(al); return t

def paste(img, tile, xy, a=1.0):
    if a <= 0.001: return
    t = with_alpha(tile, a)
    img.paste(t, (int(xy[0]), int(xy[1])), t)

def camera(plate, t, dur, z0=1.0, z1=1.08, c0=(.5, .5), c1=(.5, .5), fast=False):
    e = ease(t/dur) if dur > 0 else 0
    e = 0.15*e + 0.85*(t/dur if dur > 0 else 0)  # mostly linear, soft ends
    z = z0 + (z1-z0)*e
    cx = c0[0] + (c1[0]-c0[0])*e; cy = c0[1] + (c1[1]-c0[1])*e
    PW, PH = plate.size
    vw, vh = PW/z, PW/z*9/16
    if vh > PH: vh = PH; vw = PH*16/9/1.0
    x0 = min(max(cx*PW - vw/2, 0), PW - vw); y0 = min(max(cy*PH - vh/2, 0), PH - vh)
    return plate.resize((W, H), Image.BILINEAR if fast else Image.BICUBIC, box=(x0, y0, x0+vw, y0+vh))

def cover(img, size):
    w, h = img.size; s = max(size[0]/w, size[1]/h)
    im = img.resize((max(size[0], round(w*s)), max(size[1], round(h*s))), Image.LANCZOS)
    x = (im.width - size[0])//2; y = (im.height - size[1])//2
    return im.crop((x, y, x+size[0], y+size[1]))

def text_tile(text, fnt, fill=CREAM, maxw=None, spacing=1.18, align="center", tracking=0, shadow=False):
    d = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    lines = wrap(d, text, fnt, maxw) if maxw else text.split("\n")
    asc, desc = fnt.getmetrics(); lh = int((asc+desc)*spacing)
    widths = [(sum(d.textlength(ch, font=fnt) for ch in l) + tracking*max(0, len(l)-1)) if tracking else d.textlength(l, font=fnt) for l in lines]
    tw = int(max(widths)) + 16; th = lh*len(lines) + 16
    im = Image.new("RGBA", (tw, th), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        x = 8 + (tw-16-widths[i])/2 if align == "center" else 8
        y = 8 + i*lh
        if tracking:
            for ch in l:
                if shadow: dd.text((x+2, y+3), ch, font=fnt, fill=(0, 0, 0, 140))
                dd.text((x, y), ch, font=fnt, fill=fill); x += d.textlength(ch, font=fnt) + tracking
        else:
            if shadow: dd.text((x+2, y+3), l, font=fnt, fill=(0, 0, 0, 140))
            dd.text((x, y), l, font=fnt, fill=fill)
    return im

# ---------------------------------------------------------------- base classes
class Visual:
    lt = None; credit = None; lt_at = 0.6
    def frame(self, t, dur): raise NotImplementedError

class Photo(Visual):
    def __init__(self, key, z=(1.0, 1.1), c0=(.5, .5), c1=(.5, .5), mode="cover", credit=None, lt=None, dark=0.0, maxs=None):
        self.key, self.z, self.c0, self.c1, self.mode, self.credit, self.lt, self.dark, self.maxs = key, z, c0, c1, mode, credit, lt, dark, maxs
    def plate(self):
        def mk():
            _f = PHOTO[self.key]["file"]; src = Image.open(_f if _f.startswith("/") else PHOTOS + "/" + _f).convert("RGB")
            if self.mode == "cover":
                p = cover(src, PLATE)
            else:
                bg = cover(src, (PLATE[0]//4, PLATE[1]//4)).filter(ImageFilter.GaussianBlur(10)).resize(PLATE, Image.BICUBIC)
                bg = Image.blend(bg, Image.new("RGB", PLATE, NAVY), 0.55)
                s = PLATE[1]*0.92/src.height
                if getattr(self, "maxs", None): s = min(s, self.maxs)
                fg = src.resize((round(src.width*s), round(src.height*s)), Image.LANCZOS)
                bg.paste(fg, ((PLATE[0]-fg.width)//2, (PLATE[1]-fg.height)//2)); p = bg
            if self.dark: p = Image.blend(p, Image.new("RGB", PLATE, NAVY), self.dark)
            return p
        return cached(("photo", self.key, self.mode, self.dark), mk)
    def frame(self, t, dur):
        return camera(self.plate(), t, dur, self.z[0], self.z[1], self.c0, self.c1)

# ---------------------------------------------------------------- maps
OPEN_C, CLOSED_C, HWY_C = "#2E9AA3", "#D9822B", "#5A6B7A"
def _road_group(r):
    n, st = r["name"], r["status"]
    if r["id"].endswith("8131"): return None
    if "Mackenzie Valley Winter Road" in n or n.startswith("Délı̨nę Access Road") or n.startswith("Highway 1 from km 938"): return "mvwr"
    if "All Season" in st and (n.startswith("Highway") or "Access Road" in n): return "hwy"
    return None
ROADGROUPS = {}
for _r in ROADS:
    g = _road_group(_r)
    if g: ROADGROUPS.setdefault(g, []).append(_r)
CROSSINGS = {"Liard": (61.74217, -121.21797), "N'Dulee": (62.13969, -122.5343), "Tulita": (64.88993, -125.61031)}

def dashed(d, pts, fill, width, dash=22, gap=14):
    on, rem, cur = True, dash, [pts[0]]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1-x0, y1-y0); pos = 0.0
        while L - pos > rem:
            pos += rem; f = pos / L; p = (x0 + (x1-x0)*f, y0 + (y1-y0)*f)
            if on: cur.append(p); d.line(cur, fill=fill, width=width, joint="curve")
            cur = [p]; on = not on; rem = dash if on else gap
        rem -= (L - pos); cur.append((x1, y1))
    if on and len(cur) > 1: d.line(cur, fill=fill, width=width, joint="curve")

def mc(name, lat, lon):
    x, y = topx(name, lat, lon); return (x / MAP_PX[0], y / MAP_PX[1])

class Map(Visual):
    """layers: list of dicts {kind, ...}. Static layers are baked; layers with 't' animate (p: 0..1)."""
    def __init__(self, name, style="light", z=(1.0, 1.06), c0=(.5, .5), c1=(.5, .5), layers=(), lt=None, credit=None, note=None, legend=None):
        self.name, self.style, self.z, self.c0, self.c1 = name, style, z, c0, c1
        self.layers = list(layers); self.lt = lt; self.note = note; self.legend = legend
        roads = any(L["kind"] in ("roads", "crossing") for L in self.layers)
        self.credit = credit or ("Map: True West Canada · coastline, lakes & rivers: GSHHG via Basemap"
                                 + (" · roads & crossings: GNWT DriveNWT, 17 Dec 2026" if roads else "") + (f" · {note}" if note else ""))
    def base(self):
        return cached(("map", self.name, self.style), lambda: Image.open(f"{ASSETS}/map_{self.name}_{self.style}.png").convert("RGB"))
    def baked(self):
        def mk():
            im = self.base().copy(); d = ImageDraw.Draw(im, "RGBA")
            for L in sorted([L for L in self.layers if L.get("t") is None], key=lambda L: L.get("zo", 0)):
                self.draw_layer(d, im, L, 1.0)
            return im
        return cached(("mapb", id(self)), mk)
    def P(self, lat, lon): return topx(self.name, lat, lon)
    def draw_layer(self, d, im, L, p):
        k = L["kind"]; dark = self.style == "dark"
        halo = hexrgb("#0B1522" if dark else LAND)
        ink = hexrgb(CREAM if dark else NAVY)
        if k == "roads":
            for r in ROADGROUPS[L["group"]]:
                pts = [self.P(a, b) for a, b in r["pts"]]
                n = max(2, int(len(pts) * p)); pts = pts[:n]
                if L["group"] == "hwy":
                    d.line(pts, fill=hexrgb("#FFFFFF" if not dark else "#0B1522"), width=int(15*L.get("w", 1)), joint="curve")
                    d.line(pts, fill=hexrgb(L.get("color", HWY_C)), width=int(8*L.get("w", 1)), joint="curve")
                else:
                    if L.get("status"):
                        col = OPEN_C if r["status"].startswith("Open") else CLOSED_C
                    else:
                        col = L.get("color", AMBER)
                    d.line(pts, fill=hexrgb("#FFFFFF" if not dark else "#0B1522", 200), width=int(16*L.get("w", 1)), joint="curve")
                    dashed(d, pts, hexrgb(col), int(9*L.get("w", 1)))
        elif k == "crossing":
            x, y = self.P(*CROSSINGS[L["name"]]); r = 22*L.get("size", 1)
            col = {"open": OPEN_C, "closed": CLOSED_C}.get(L.get("state"), AMBER)
            rr = r*(0.6 + 0.4*p)
            d.ellipse((x-rr-7, y-rr-7, x+rr+7, y+rr+7), fill=hexrgb("#FFFFFF"))
            d.ellipse((x-rr, y-rr, x+rr, y+rr), fill=hexrgb(col))
            if L.get("state") == "closed" and p > 0.5:
                q = rr*0.5; d.line((x-q, y-q, x+q, y+q), fill=hexrgb("#FFFFFF"), width=6); d.line((x-q, y+q, x+q, y-q), fill=hexrgb("#FFFFFF"), width=6)
            if L.get("text"):
                f = font(BOLD, int(40*L.get("fs", 1))); dx, dy = L.get("dx", 34), L.get("dy", 0)
                d.text((x+dx, y+dy), L["text"], font=f, fill=hexrgb(col if not L.get("ink") else NAVY), anchor="lm" if dx >= 0 else "rm",
                       stroke_width=8, stroke_fill=halo)
                if L.get("sub"):
                    d.text((x+dx, y+dy+46), L["sub"], font=font(SEMI, int(32*L.get("fs", 1))), fill=ink, anchor="lm" if dx >= 0 else "rm",
                           stroke_width=7, stroke_fill=halo)
        elif k == "pin":
            ll = L.get("ll") or PLACES[L["place"]]
            x, y = self.P(*ll); r = 12*L.get("size", 1)*(0.5 + 0.5*p)
            col = L.get("color", AMBER)
            d.ellipse((x-r-5, y-r-5, x+r+5, y+r+5), fill=ink if not dark else hexrgb(CREAM))
            d.ellipse((x-r, y-r, x+r, y+r), fill=hexrgb(col))
            if L.get("label", True):
                txt = L.get("text", L.get("place", "")); f = font(BOLD if L.get("big") else SEMI, int((48 if L.get("big") else 40)*L.get("fs", 1)))
                dx, dy = L.get("dx", 26), L.get("dy", -12)
                d.text((x+dx, y+dy), txt, font=f, fill=ink + (0,) if False else ink, anchor="ls" if dx >= 0 else "rs", stroke_width=7, stroke_fill=halo)
                if L.get("sub"):
                    d.text((x+dx, y+dy+44*L.get("fs", 1)), L["sub"], font=font(BLACK, int(44*L.get("fs", 1))), fill=hexrgb(L.get("subc", AMBER)),
                           anchor="ls" if dx >= 0 else "rs", stroke_width=8, stroke_fill=halo)
        elif k == "label":
            x, y = self.P(L["lat"], L["lon"]); f = font(L.get("font", MED), L.get("size", 40))
            d.text((x, y), L["text"], font=f, fill=hexrgb(L.get("color", "#40607A" if not dark else "#8FB3C9")), anchor=L.get("anchor", "mm"),
                   stroke_width=L.get("stroke", 0), stroke_fill=halo)
        elif k == "arrow":
            A = self.P(*L["a"]); B = self.P(*L["b"]); C = L.get("bend", 0.15)
            mx, my = (A[0]+B[0])/2, (A[1]+B[1])/2; nx, ny = -(B[1]-A[1]), (B[0]-A[0])
            ctrl = (mx + nx*C, my + ny*C)
            pts = [((1-s)**2*A[0] + 2*(1-s)*s*ctrl[0] + s*s*B[0], (1-s)**2*A[1] + 2*(1-s)*s*ctrl[1] + s*s*B[1]) for s in [i/60 for i in range(61)]]
            n = max(2, int(len(pts)*p)); pts = pts[:n]
            col = hexrgb(L.get("color", TEAL))
            d.line(pts, fill=col, width=L.get("w", 14), joint="curve")
            if p >= 0.98:
                (x1, y1), (x2, y2) = pts[-4], pts[-1]; ang = math.atan2(y2-y1, x2-x1); hl = 46
                d.polygon([(x2+math.cos(ang)*14, y2+math.sin(ang)*14), (x2 - hl*math.cos(ang-0.5), y2 - hl*math.sin(ang-0.5)),
                           (x2 - hl*math.cos(ang+0.5), y2 - hl*math.sin(ang+0.5))], fill=col)
            if L.get("text") and p > 0.6:
                tx, ty = pts[len(pts)//2]
                d.text((tx + L.get("tdx", 30), ty + L.get("tdy", 0)), L["text"], font=font(SEMI, 40), fill=col, anchor=L.get("anchor", "lm"),
                       stroke_width=7, stroke_fill=halo)
        elif k == "wave":   # jet-stream style wavy arrow (illustration)
            A = self.P(*L["a"]); B = self.P(*L["b"]); amp = L.get("amp", 90); nw = L.get("waves", 2.0)
            pts = []
            for i in range(121):
                s_ = i/120; x = A[0] + (B[0]-A[0])*s_; y = A[1] + (B[1]-A[1])*s_ - amp*math.sin(s_*math.pi*2*nw + L.get("ph", 0))
                pts.append((x, y))
            n = max(2, int(len(pts)*p)); pts = pts[:n]; col = hexrgb(L.get("color", CREAM))
            d.line(pts, fill=col, width=16, joint="curve")
            if p >= 0.98:
                (x1, y1), (x2, y2) = pts[-3], pts[-1]; ang = math.atan2(y2-y1, x2-x1); hl = 50
                d.polygon([(x2+math.cos(ang)*16, y2+math.sin(ang)*16), (x2 - hl*math.cos(ang-0.5), y2 - hl*math.sin(ang-0.5)),
                           (x2 - hl*math.cos(ang+0.5), y2 - hl*math.sin(ang+0.5))], fill=col)
            if L.get("text") and p > 0.5:
                tx, ty = pts[min(len(pts)-1, L.get("ti", 30))]
                d.text((tx, ty - 50), L["text"], font=font(BOLD, 44), fill=col, anchor="mm", stroke_width=8, stroke_fill=hexrgb(NAVY2))
        elif k == "blob":   # warm-water patch (illustration)
            key = ("blob", self.name, L["lon0"], L["lon1"])
            def mk():
                ov = Image.new("L", MAP_PX, 0); od = ImageDraw.Draw(ov)
                x0, y0 = self.P(L.get("lat", 6), L["lon0"]); x1, y1 = self.P(-L.get("lat", 6), L["lon1"])
                od.ellipse((x0, y0, x1, y1), fill=255)
                # thicker toward South America
                xa, ya = self.P(L.get("lat", 6)*1.4, L["lon1"] - 30); xb, yb = self.P(-L.get("lat", 6)*1.4, L["lon1"] + 2)
                od.ellipse((xa, ya, xb, yb), fill=255)
                ov = ov.filter(ImageFilter.GaussianBlur(40))
                base = self.base().convert("RGB"); r, g, bb = [ch.point(lambda v: v) for ch in base.split()]
                nv = hexrgb(NAVY2 if self.style == "light" else "#0B1522")
                sea = Image.eval(ImageChops.difference(base, Image.new("RGB", base.size, nv[:3])).convert("L"), lambda v: 255 if v < 12 else 0)
                return ImageChops.multiply(ov, sea.filter(ImageFilter.GaussianBlur(2)))
            mask = cached(key, mk).point(lambda v: int(v*0.85*p))
            im.paste(Image.new("RGB", MAP_PX, "#E2603A"), (0, 0), mask)
            if L.get("text") and p > 0.6:
                x, y = self.P(-L.get("lat", 6) - 7, (L["lon0"] + L["lon1"])/2)
                d.text((x, y), L["text"], font=font(BOLD, 46), fill=hexrgb(CREAM), anchor="mm", stroke_width=8, stroke_fill=hexrgb(NAVY2))
        elif k == "legend":
            x0, y0 = L.get("xy", (90, 90)); items = L["items"]
            w = L.get("w", 760); h = 40 + 64*len(items)
            d.rounded_rectangle((x0, y0, x0+w, y0+h), radius=16, fill=hexrgb("#FFFFFF" if not dark else NAVY, 230))
            for i, (kind, col, txt) in enumerate(items):
                yy = y0 + 52 + i*64
                if kind == "line": d.line((x0+30, yy, x0+110, yy), fill=hexrgb(col), width=9)
                elif kind == "dash": dashed(d, [(x0+30, yy), (x0+110, yy)], hexrgb(col), 9, dash=18, gap=10)
                else:
                    d.ellipse((x0+52, yy-18, x0+88, yy+18), fill=hexrgb(col))
                d.text((x0+135, yy), txt, font=font(SEMI, 38), fill=ink, anchor="lm")
    def frame(self, t, dur):
        out = self.frame0(t, dur)
        if self.legend:
            items, t0 = self.legend
            a = fade(t, t0)
            if a > 0: paste(out, legend_tile(tuple(items), self.style), (W - 40 - legend_tile(tuple(items), self.style).width, 40), a)
        return out
    def frame0(self, t, dur):
        anim = [L for L in self.layers if L.get("t") is not None]
        if not anim:
            return camera(self.baked(), t, dur, self.z[0], self.z[1], self.c0, self.c1)
        im = self.baked().copy(); d = ImageDraw.Draw(im, "RGBA")
        for L in sorted(anim, key=lambda L: L.get("zo", 0)):
            dd = L.get("d", 2.5)
            p = ease((t - L["t"]) / dd) if dd > 0 else float(t >= L["t"])
            if L.get("until") is not None: p *= 1 - ease((t - L["until"]) / 0.5)
            if p > 0: self.draw_layer(d, im, L, p)
        return camera(im, t, dur, self.z[0], self.z[1], self.c0, self.c1)

def legend_tile(items, style="light"):
    def mk():
        dark = style == "dark"; f = font(SEMI, 28)
        dm = ImageDraw.Draw(Image.new("RGB", (4, 4)))
        w = int(max(dm.textlength(x[2], font=f) for x in items)) + 130; h = 30 + 50*len(items)
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w-1, h-1), radius=12, fill=hexrgb("#FFFFFF" if not dark else NAVY, 235))
        ink = hexrgb(CREAM if dark else NAVY)
        for i, (kind, col, txt) in enumerate(items):
            yy = 40 + i*50
            if kind == "line": d.line((22, yy, 82, yy), fill=hexrgb(col), width=7)
            elif kind == "dash": dashed(d, [(22, yy), (84, yy)], hexrgb(col), 7, dash=14, gap=8)
            else: d.ellipse((38, yy-14, 66, yy+14), fill=hexrgb(col))
            d.text((102, yy), txt, font=f, fill=ink, anchor="lm")
        return im
    return cached(("legend", items, style), mk)

# ---------------------------------------------------------------- card backgrounds
def card_bg(kind="nwt"):
    def mk():
        if kind.startswith("photo:") or kind.startswith("lmap:"):
            if kind.startswith("photo:"):
                _f = PHOTO[kind[6:]]["file"]; src = Image.open(_f if _f.startswith("/") else PHOTOS + "/" + _f).convert("RGB")
                im = cover(src, (PLATE[0]//3, PLATE[1]//3)).filter(ImageFilter.GaussianBlur(4)).resize(PLATE, Image.BICUBIC)
                lo, hi = 0.30, 0.70
            else:
                im = Image.open(f"{ASSETS}/map_{kind[5:]}_light.png").convert("RGB").resize(PLATE, Image.LANCZOS)
                lo, hi = 0.62, 0.80
            # scrim: darker behind the centred text, lighter toward the edges
            m = Image.new("L", (64, 36), 0); dm = ImageDraw.Draw(m)
            for i in range(18):
                v = int(255*(lo + (hi - lo)*(i/17)**1.3)); dm.ellipse((i*1.4 - 14, i*0.85 - 6, 78 - i*1.4, 42 - i*0.85), fill=v)
            m = m.filter(ImageFilter.GaussianBlur(4)).resize(PLATE, Image.BICUBIC)
            return Image.composite(Image.new("RGB", PLATE, "#0A1420"), im, m)
        else:
            im = Image.open(f"{ASSETS}/map_{kind}_dark.png").convert("RGB").resize(PLATE, Image.LANCZOS)
            im = Image.blend(im, Image.new("RGB", PLATE, NAVY), 0.12)
        # vignette
        v = Image.new("L", PLATE, 0); dv = ImageDraw.Draw(v)
        for i in range(40):
            a = int(255*(i/40)**2*0.45); dv.rectangle((i*14, i*8, PLATE[0]-i*14, PLATE[1]-i*8), outline=255-a)
        v = v.filter(ImageFilter.GaussianBlur(60))
        return Image.composite(im, Image.new("RGB", PLATE, "#070E18"), v)
    return cached(("cardbg", kind), mk)

class Card(Visual):
    """elements: list of (tile_fn, (x, y) center, t_in, t_out or None)"""
    bgkind = "nwt"
    def __init__(self, lt=None, bg="nwt", z=(1.04, 1.0), c0=(.48, .52), c1=(.52, .48)):
        self.lt = lt; self.bgkind = bg; self.z = z; self.c0, self.c1 = c0, c1; self.els = []
        if bg.startswith("photo:"): self.credit = "Background: " + PHOTO[bg[6:]]["credit"]
    def add(self, key, fn, cx, cy, t_in=0.3, t_out=None, rise=18, anchor="mm"):
        self.els.append((key, fn, cx, cy, t_in, t_out, rise, anchor)); return self
    def frame(self, t, dur):
        im = camera(card_bg(self.bgkind), t, dur, self.z[0], self.z[1], self.c0, self.c1, fast=True)
        for key, fn, cx, cy, t_in, t_out, rise, anchor in self.els:
            a = fade(t, t_in, 0.55, t_out)
            if a <= 0: continue
            tile = cached(("tile", key), fn)
            y = cy + rise*(1-ease((t-t_in)/0.55))
            x0 = cx - tile.width/2 if anchor[0] == "m" else (cx if anchor[0] == "l" else cx - tile.width)
            y0 = y - tile.height/2 if anchor[1] == "m" else (y if anchor[1] == "t" else y - tile.height)
            paste(im, tile, (x0, y0), a)
        self.extra(im, t, dur)
        return im
    def extra(self, im, t, dur): pass

_uid = [0]
def uid(): _uid[0] += 1; return f"u{_uid[0]}"

def CARD(title, kicker=None, sub=None, lt=None, bg="nwt", tsize=96, title_color=CREAM, at=(0.2, 0.45, 1.0), maxw=1500):
    c = Card(lt=lt, bg=bg)
    tt = lambda: text_tile(title, font(BLACK, tsize), title_color, maxw=maxw)
    th = cached(("tile", "pre" + title + str(tsize)), tt).height
    k = kicker and (lambda: text_tile(kicker.upper(), font(SEMI, 34), TEAL, tracking=4))
    s = sub and (lambda: text_tile(sub, font(MED, 40), "#C9D3DC", maxw=1400))
    cy = H/2 - (40 if sub else 0)
    if kicker: c.add(uid(), k, W/2, cy - th/2 - 45, at[0])
    c.add("pre" + title + str(tsize), tt, W/2, cy, at[1])
    if sub: c.add(uid(), s, W/2, cy + th/2 + 55, at[2])
    return c

def BIG(num, caption=None, kicker=None, lt=None, bg="nwt", color=AMBER, size=230, at=(0.15, 0.3, 0.8), sub2=None):
    c = Card(lt=lt, bg=bg)
    if kicker: c.add(uid(), lambda: text_tile(kicker.upper(), font(SEMI, 34), TEAL, tracking=4), W/2, H/2 - 190, at[0])
    c.add(uid(), lambda: text_tile(num, font(BLACK, size), color), W/2, H/2 - 30, at[1])
    if caption: c.add(uid(), lambda: text_tile(caption, font(SEMI, 46), CREAM, maxw=1400), W/2, H/2 + 135, at[2])
    if sub2: c.add(uid(), lambda: text_tile(sub2, font(MED, 34), "#AFC0CD", maxw=1400), W/2, H/2 + 215, at[2] + 0.6)
    return c

def QUOTE(text, who, role=None, lt=None, bg="nwt", size=60, at=0.25, credit=None):
    c = Card(lt=lt, bg=bg); c.credit = credit or c.credit
    qt = lambda: text_tile("“" + text + "”", font(BOLD, size), CREAM, maxw=1420, align="center", spacing=1.22)
    h = cached(("tile", "q" + text), qt).height
    c.add(uid(), lambda: text_tile("“", font(BLACK, 200), AMBER), W/2, H/2 - h/2 - 70, at)
    c.add("q" + text, qt, W/2, H/2 + 10, at + 0.15)
    who_t = "— " + who
    c.add(uid(), lambda: text_tile(who_t, font(SEMI, 38), TEAL, maxw=1400), W/2, H/2 + h/2 + 60, at + 0.9)
    if role: c.add(uid(), lambda: text_tile(role, font(MED, 32), "#AFC0CD", maxw=1400), W/2, H/2 + h/2 + 112, at + 1.1)
    return c

def STATS(title, items, kicker=None, lt=None, bg="nwt", times=None, foot=None):
    c = Card(lt=lt, bg=bg)
    n = len(items); colw = min(600, 1760/n)
    if kicker: c.add(uid(), lambda: text_tile(kicker.upper(), font(SEMI, 34), TEAL, tracking=4), W/2, 250, 0.1)
    if title: c.add(uid(), lambda: text_tile(title, font(BLACK, 84), CREAM, maxw=1600), W/2, 340, 0.25)
    for i, (big, small) in enumerate(items):
        cx = W/2 + (i - (n-1)/2)*colw; t0 = times[i] if times else 0.7 + i*0.6
        def bigtile(b=big, cw=colw):
            sz = 120 if n <= 3 else 96
            while sz > 40 and ImageDraw.Draw(Image.new("RGB", (4, 4))).textlength(b, font=font(BLACK, sz)) > cw - 50: sz -= 4
            return text_tile(b, font(BLACK, sz), AMBER)
        c.add(uid(), bigtile, cx, 560, t0)
        c.add(uid(), (lambda s=small: text_tile(s, font(SEMI, 36), CREAM, maxw=colw-40)), cx, 680, t0 + 0.2, anchor="mt")
    if foot: c.add(uid(), lambda: text_tile(foot, font(MED, 32), "#AFC0CD", maxw=1500), W/2, 900, (times[-1] if times else 0.7+n*0.6) + 0.6)
    return c

def LIST(title, items, kicker=None, lt=None, bg="nwt", times=None, size=50):
    c = Card(lt=lt, bg=bg)
    if kicker: c.add(uid(), lambda: text_tile(kicker.upper(), font(SEMI, 34), TEAL, tracking=4), 230, 250, 0.1, anchor="lm")
    c.add(uid(), lambda: text_tile(title, font(BLACK, 80), CREAM, maxw=1500, align="left"), 222, 330, 0.25, anchor="lm")
    for i, it in enumerate(items):
        t0 = times[i] if times else 0.8 + i*0.7
        y = 470 + i*(size*1.9)
        c.add(uid(), lambda: text_tile("■", font(BLACK, 34), AMBER), 236, y, t0, anchor="lm")
        c.add(uid(), (lambda s=it: text_tile(s, font(SEMI, size), CREAM, maxw=1400, align="left")), 280, y, t0, anchor="lm")
    return c

def COMPARE(left, right, title=None, foot=None, lt=None, times=(0.5, 2.0), bg="nwt"):
    c = Card(lt=lt, bg=bg)
    if title: c.add(uid(), lambda: text_tile(title.upper(), font(SEMI, 36), TEAL, tracking=4), W/2, 230, 0.1)
    for (big, small, kick), cx, t0 in ((left, W/2-430, times[0]), (right, W/2+430, times[1])):
        c.add(uid(), (lambda k=kick: text_tile(k.upper(), font(SEMI, 34), "#AFC0CD", tracking=3)), cx, 380, t0)
        c.add(uid(), (lambda b=big: text_tile(b, font(BLACK, 170), AMBER)), cx, 530, t0 + 0.15)
        c.add(uid(), (lambda s=small: text_tile(s, font(SEMI, 42), CREAM, maxw=700)), cx, 680, t0 + 0.3, anchor="mt")
    if foot: c.add(uid(), lambda: text_tile(foot, font(MED, 32), "#AFC0CD", maxw=1500), W/2, 930, times[1] + 0.8)
    class C2(Card): pass
    def extra(im, t, dur):
        a = fade(t, times[0]+0.3)
        if a > 0:
            d = ImageDraw.Draw(im); d.line((W/2, 360, W/2, 820), fill=(110, 195, 201), width=3)
    c.extra = extra
    return c

# ---------------------------------------------------------------- snow / ice ambience
class Snow(Visual):
    def __init__(self, mode="calm", lt=None, n=None, text=None, credit=None):
        self.mode, self.lt, self.text = mode, lt, text
        self.credit = credit or "Illustration"
        self.n = n or {"calm": 260, "storm": 900, "night": 160}[mode]
    def plate(self):
        def mk():
            im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
            hz = int(H*0.56)
            top = {"calm": ((14, 28, 46), (58, 96, 120)), "storm": ((40, 56, 72), (120, 140, 156)), "night": ((6, 12, 22), (22, 44, 66))}[self.mode]
            for y in range(hz):
                f = (y/hz)**1.4; d.line((0, y, W, y), fill=tuple(int(top[0][i]+(top[1][i]-top[0][i])*f) for i in range(3)))
            ice = {"calm": ((170, 196, 210), (225, 234, 240)), "storm": ((165, 180, 192), (210, 220, 228)), "night": ((40, 62, 86), (70, 96, 120))}[self.mode]
            for y in range(hz, H):
                f = ((y-hz)/(H-hz))**0.8; d.line((0, y, W, y), fill=tuple(int(ice[0][i]+(ice[1][i]-ice[0][i])*f) for i in range(3)))
            rnd = random.Random(3)
            # faint wind streaks on the ice
            for i in range(220):
                y = rnd.uniform(hz+6, H); L = rnd.uniform(80, 520)*(y-hz)/(H-hz); x = rnd.uniform(-200, W)
                c = tuple(min(255, v+rnd.randint(4, 14)) for v in ice[1])
                d.line((x, y, x+L, y+rnd.uniform(-2, 2)), fill=c, width=1+int(2*(y-hz)/(H-hz)))
            # distant low shoreline
            pts = [(0, hz)]
            for x in range(0, W+40, 40): pts.append((x, hz - 6 - 10*abs(math.sin(x/233.0)) - 6*abs(math.sin(x/71.0))))
            pts.append((W, hz)); d.polygon(pts, fill=tuple(max(0, v-18) for v in top[1]))
            return im.filter(ImageFilter.GaussianBlur(0.6))
        return cached(("snow", self.mode), mk)
    def frame(self, t, dur):
        im = self.plate().copy()
        # slow push
        s = 1 + 0.04*(t/max(dur, 1));
        if s > 1.001:
            vw, vh = W/s, H/s; x0, y0 = (W-vw)/2, (H-vh)/2
            im = im.resize((W, H), Image.BILINEAR, box=(x0, y0, x0+vw, y0+vh))
        d = ImageDraw.Draw(im, "RGBA"); rnd = random.Random(11)
        speed = {"calm": 1.0, "storm": 4.0, "night": 0.7}[self.mode]
        for i in range(self.n):
            x0, y0 = rnd.uniform(0, W), rnd.uniform(0, H); depth = rnd.uniform(0.3, 1.0)
            vx = (60 + 240*speed)*depth*(1 if self.mode == "storm" else 0.35); vy = (40 + 30*speed)*depth
            x = (x0 + vx*t + 25*math.sin(t*0.8 + i)) % (W+40) - 20; y = (y0 + vy*t) % (H+40) - 20
            r = 1.2 + 2.8*depth; a = int(120 + 120*depth)
            if self.mode == "storm":
                d.line((x, y, x - vx*0.03, y - vy*0.03), fill=(240, 245, 250, int(a*0.8)), width=max(1, int(r)))
            else:
                d.ellipse((x-r, y-r, x+r, y+r), fill=(245, 248, 252, a))
        return im

# ---------------------------------------------------------------- charts and diagrams (screen-space)
def navy_bg():
    def mk():
        im = card_bg("nwt").resize((W, H), Image.LANCZOS)
        return Image.blend(im, Image.new("RGB", (W, H), NAVY), 0.55)
    return cached("navybg", mk)

def boxed(text, fnt, fill=CREAM, bg=NAVY, pad=(18, 10)):
    tl = text_tile(text, fnt, fill)
    im = Image.new("RGBA", (tl.width + 2*pad[0], tl.height + 2*pad[1]), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, im.width-1, im.height-1), radius=10, fill=hexrgb(bg, 235))
    im.paste(tl, pad, tl); return im

class Chart0(Visual):
    """Shared helpers for screen-space charts."""
    def axes_title(self, d, title, sub, y=110):
        d.text((200, y), title, font=font(BLACK, 54), fill=CREAM)
        if sub: d.text((202, y + 72), sub, font=font(MED, 30), fill="#AFC0CD")

DATA = "/home/user/Youtube-Channel-3/research/videos/04_missing_winter/data/"
_seasons = json.load(open(DATA + "eccc_seasons.json"))
FS_NOV = [(r["year"], r["nov_mean"]) for r in _seasons["fort_simpson"] if r["nov_mean"] is not None]

class NovChart(Chart0):
    """Fort Simpson: every November on record (ECCC daily data), 2026 highlighted."""
    credit = "Data: Environment and Climate Change Canada daily records (Fort Simpson stations) · analysis: True West Canada"
    def __init__(self, t_sweep=0.6, sweep=4.0, t_2026=None, t_1997=None, lt=None):
        self.t_sweep, self.sweep, self.t_2026, self.t_1997, self.lt = t_sweep, sweep, t_2026, t_1997, lt
    def frame(self, t, dur):
        im = navy_bg().copy(); d = ImageDraw.Draw(im, "RGBA")
        X0, X1, Y0, Y1 = 230, 1700, 930, 300
        xm = lambda yr: X0 + (yr - 1895) / (2028 - 1895) * (X1 - X0)
        ym = lambda v: Y0 - (v + 28) / 24 * (Y0 - Y1)
        self.axes_title(d, "FORT SIMPSON: EVERY NOVEMBER ON RECORD", "Average November temperature, °C · one dot per November with at least 90% of days recorded, 1897–2026")
        for v in (-25, -20, -15, -10, -5):
            y = ym(v); d.line((X0, y, X1, y), fill="#24405E", width=2)
            d.text((X0 - 18, y), f"−{abs(v)}°", font=font(MED, 28), fill="#8FA6B8", anchor="rm")
        for yr in (1900, 1925, 1950, 1975, 2000, 2025):
            d.text((xm(yr), Y0 + 36), str(yr), font=font(MED, 28), fill="#8FA6B8", anchor="mm")
        # 1991-2020 normal
        yN = ym(-14.5); dashed(d, [(X0, yN), (X1, yN)], (110, 195, 201, 220), 3, dash=14, gap=10)
        d.text((X1 + 14, yN), "normal\n−14.5°", font=font(SEMI, 26), fill=TEAL, anchor="lm")
        last = self.t_sweep + self.sweep
        for yr, v in FS_NOV:
            ty = self.t_sweep + (yr - 1897) / (2026 - 1897) * self.sweep
            if yr == 2026 and self.t_2026 is not None: ty = self.t_2026
            if t < ty: continue
            x, y = xm(yr), ym(v); r = 8
            col = (175, 192, 205, 230)
            if yr == 2026: col = hexrgb(AMBER); r = 15
            if yr == 1997 and self.t_1997 is not None and t >= self.t_1997: col = hexrgb(CREAM); r = 12
            d.ellipse((x - r, y - r, x + r, y + r), fill=col)
        if self.t_2026 is not None and t >= self.t_2026:
            a = fade(t, self.t_2026 + 0.2)
            tile = cached("nov26", lambda: text_tile("2026: −6.7°", font(BLACK, 64), AMBER))
            paste(im, tile, (xm(2026) - tile.width + 10, ym(-6.74) - tile.height - 18), a)
            t2 = cached("nov26b", lambda: boxed("warmest of 118 Novembers", font(SEMI, 34), CREAM))
            paste(im, t2, (xm(2026) - t2.width - 30, ym(-6.74) - t2.height/2 + 4), fade(t, self.t_2026 + 0.9))
        if self.t_1997 is not None and t >= self.t_1997:
            a = fade(t, self.t_1997)
            x, y = xm(1997), ym(-11.15)
            tile = cached("nov97", lambda: boxed("1997, strong El Niño: −11.2°", font(BOLD, 36), CREAM))
            paste(im, tile, (x - tile.width / 2, y + 30), a)
        return im

TOWNS = [("FORT SIMPSON", -6.74, -14.5, "Warmest of 118 Novembers"), ("YELLOWKNIFE", -6.16, -12.6, "2nd-warmest of 84"),
         ("DAWSON CITY", -8.44, -17.5, "4th-warmest of 126")]
class Towns(Chart0):
    credit = "Data: Environment and Climate Change Canada daily records · normal = 1991–2020 average · analysis: True West Canada"
    def __init__(self, times, lt=None): self.times, self.lt = times, lt
    def frame(self, t, dur):
        im = navy_bg().copy(); d = ImageDraw.Draw(im, "RGBA")
        self.axes_title(d, "NOVEMBER 2026 VS. NORMAL", "Average November temperature, °C")
        X0, X1 = 560, 1480
        xm = lambda v: X0 + (v + 20) / 20 * (X1 - X0)
        for v in (-20, -15, -10, -5, 0):
            d.line((xm(v), 300, xm(v), 900), fill="#1E3752", width=2)
            d.text((xm(v), 935), f"−{abs(v)}°" if v else "0°", font=font(MED, 28), fill="#8FA6B8", anchor="mm")
        for i, ((name, v, nrm, rank), t0) in enumerate(zip(TOWNS, self.times)):
            if t < t0: continue
            a = fade(t, t0); y = 380 + i * 200
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
            A = int(255 * a)
            od.text((X0 - 40, y), name, font=font(BLACK, 44), fill=(243, 239, 230, A), anchor="rm")
            xn, xv = xm(nrm), xm(v)
            p = ease((t - t0 - 0.4) / 1.0)
            od.line((xn, y, xn + (xv - xn) * p, y), fill=(231, 169, 58, A), width=10)
            od.ellipse((xn - 14, y - 14, xn + 14, y + 14), fill=(110, 195, 201, A))
            od.text((xn, y + 32), f"normal {nrm:.1f}°".replace("-", "−"), font=font(SEMI, 28), fill=(110, 195, 201, A), anchor="mt")
            if p > 0.95:
                od.ellipse((xv - 19, y - 19, xv + 19, y + 19), fill=(231, 169, 58, A))
                od.text((xv, y - 34), f"{v:.1f}°".replace("-", "−"), font=font(BLACK, 46), fill=(231, 169, 58, A), anchor="mb")
                od.text((X1 + 40, y), f"+{v - nrm:.1f}°", font=font(BLACK, 52), fill=(243, 239, 230, A), anchor="lm")
                od.text((X1 + 40, y + 44), rank, font=font(SEMI, 28), fill=(175, 192, 205, A), anchor="lm")
            im.paste(ov, (0, 0), ov)
        return im

_liard = json.load(open(DATA + "gnwt_winter_road_dates.json"))["Liard River Crossing at Fort Simpson"]
import datetime as _dt
LIARD = []
for _s, _v in sorted(_liard.items()):
    if "Open" in _v:
        _y0 = int(_s[:4]); LIARD.append((_y0, (_dt.date.fromisoformat(_v["Open"]) - _dt.date(_y0, 10, 31)).days))
class LiardChart(Chart0):
    credit = "Data: GNWT winter road open/close dates, 1993/94–2023/24 · 2026: CBC & DriveNWT · analysis: True West Canada"
    def __init__(self, t_bars=0.5, t_2026=3.0, t_hl=None, lt=None):
        self.t_bars, self.t_2026, self.t_hl, self.lt = t_bars, t_2026, t_hl, lt
    def frame(self, t, dur):
        im = navy_bg().copy(); d = ImageDraw.Draw(im, "RGBA")
        self.axes_title(d, "WHEN THE LIARD RIVER ICE CROSSING OPENED", "Fort Simpson · opening date each winter (one season, 2016/17, has no opening date on file)")
        X0, X1, Y0, Y1 = 260, 1700, 900, 330
        xm = lambda y0: X0 + (y0 - 1991.6) / (2027.5 - 1991.6) * (X1 - X0)
        ym = lambda days: Y0 - (days - 10) / (62 - 10) * (Y0 - Y1)
        for days, lab in ((15, "Nov 15"), (31, "Dec 1"), (45, "Dec 15"), (62, "Jan 1")):
            y = ym(days); d.line((X0, y, X1, y), fill="#1E3752", width=2)
            d.text((X0 - 18, y), lab, font=font(MED, 28), fill="#8FA6B8", anchor="rm")
        for y0 in (1995, 2000, 2005, 2010, 2015, 2020, 2026):
            d.text((xm(y0), Y0 + 36), f"{y0}/{(y0 + 1) % 100:02d}", font=font(MED, 26), fill="#8FA6B8", anchor="mm")
        bw = (X1 - X0) / 35 * 0.62
        hl = self.t_hl is not None and t >= self.t_hl
        for i, (y0, days) in enumerate(LIARD):
            tt = self.t_bars + i * 0.06
            if t < tt: continue
            p = ease((t - tt) / 0.5); x = xm(y0); top = Y0 - (Y0 - ym(days)) * p
            late = days > 42
            col = (175, 192, 205, 255) if not (hl and late) else hexrgb(CREAM)
            if hl and not late: col = (95, 120, 140, 255)
            d.rectangle((x - bw / 2, top, x + bw / 2, Y0), fill=col)
            if hl and late and p > 0.9:
                lab = {1993: "Dec 14", 2023: "Dec 29"}.get(y0, "")
                d.text((x, top - 14), lab, font=font(BOLD, 32), fill=CREAM, anchor="mb")
        if t >= self.t_2026:
            p = ease((t - self.t_2026) / 0.6); x = xm(2026); top = Y0 - (Y0 - ym(42)) * p
            d.rectangle((x - bw / 2, top, x + bw / 2, Y0), fill=hexrgb(AMBER))
            if p > 0.9:
                d.line((x, top - 8, x, Y1 - 52), fill=AMBER, width=3)
                d.text((x + bw / 2, Y1 - 60), "2026: weekend of Dec 12", font=font(BLACK, 38), fill=AMBER, anchor="rb")
        if hl:
            a = fade(t, self.t_hl + 0.4)
            tile = cached("liardhl", lambda: text_tile("Only 2 of 30 seasons opened later", font(BLACK, 46), CREAM))
            paste(im, tile, (X0 + 60, Y1 - 20), a)
        return im

class EndCard(Visual):
    credit = None
    def __init__(self, t_sub, lt=None): self.t_sub = t_sub; self.lt = None
    def frame(self, t, dur):
        im = camera(card_bg("north"), t, dur, 1.0, 1.05, fast=True)
        im = Image.blend(im, Image.new("RGB", (W, H), NAVY), 0.3)
        tile = cached("endt", lambda: text_tile("TRUE WEST CANADA", font(BLACK, 96), CREAM, tracking=5))
        paste(im, tile, (W/2 - tile.width/2, 110), fade(t, 0.3))
        t2 = cached("ends", lambda: text_tile("Stories from Western Canada and the North", font(SEMI, 40), TEAL))
        paste(im, t2, (W/2 - t2.width/2, 250), fade(t, 0.7))
        # space for YouTube end-screen elements: video (left) and subscribe (right)
        a = fade(t, self.t_sub)
        if a > 0:
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
            od.rounded_rectangle((180, 380, 180 + 864, 380 + 486), radius=18, outline=(231, 169, 58, int(200*a)), width=4, fill=(8, 14, 24, int(150*a)))
            od.text((180 + 432, 380 + 210), "WATCH NEXT", font=font(SEMI, 34), fill=(110, 195, 201, int(255*a)), anchor="mm")
            od.text((180 + 432, 380 + 270), "The ice road that won't open this winter", font=font(BOLD, 40), fill=(243, 239, 230, int(255*a)), anchor="mm")
            cx, cy = 1440, 623
            od.ellipse((cx - 170, cy - 170, cx + 170, cy + 170), outline=(231, 169, 58, int(200*a)), width=4, fill=(8, 14, 24, int(150*a)))
            od.text((cx, cy), "SUBSCRIBE", font=font(BLACK, 40), fill=(243, 239, 230, int(255*a)), anchor="mm")
            im.paste(ov, (0, 0), ov)
        t3 = cached("endc", lambda: text_tile("Live up North? Tell us in the comments when your road opened.", font(MED, 34), "#C9D3DC"))
        paste(im, t3, (W/2 - t3.width/2, 950), fade(t, self.t_sub + 2.0))
        return im

# ---------------------------------------------------------------- photo registry
V1 = "/home/user/Youtube-Channel-3/research/videos/03_ice_road/video/photos/"
PHOTO = {
 "dempster":  {"file": V1 + "wm_Dempster_Highway_ice_road_crossing_at_Tsiigehtchic.jpg", "credit": "An ice crossing on the Mackenzie at Tsiigehtchic, NWT · OhanaUnited, CC BY-SA 4.0"},
 "nwtice":    {"file": V1 + "wm_NWT_Ice_Road__Unsplash_.jpg", "credit": "Ice on a Northwest Territories ice road · Shannon McInnes (CC0)"},
 "truck":     {"file": V1 + "wm_Truck_shot_Ice_Road.jpg", "credit": "A truck on an ice road at night, 2013 · MJ Preston, CC BY-SA 3.0"},
 "auroratrucks": {"file": V1 + "wm_Northern_lights_on_the_ice_road.jpg", "credit": "Northern lights over trucks on an ice road · SenileSlayer15, CC BY-SA 4.0"},
 "mackcross": {"file": V1 + "wm_Ice_road_across_the_Mackenzie__at_Tsiigehtchic__Northwest_Te.jpg", "credit": "Ice road across the Mackenzie River at Tsiigehtchic, NWT · Ian Mackenzie, CC BY 2.0"},
 "mackd":     {"file": V1 + "wm_Mackenzie_River_ice_road__d.jpg", "credit": "Ice road sign for Aklavik and Tuktoyaktuk, Mackenzie River, 2008 · Ian Mackenzie, CC BY 2.0"},
 "delta":     {"file": V1 + "nasa_PIA10620.jpg", "credit": "Mackenzie River Delta, NWT, from NASA's Terra satellite · NASA/GSFC/METI/ERSDAC/JAROS, U.S./Japan ASTER Science Team"},
 "aurora":    {"file": V1 + "nasa_iss072e709711.jpg", "credit": "Aurora over Canada, from the International Space Station · NASA"},
 "endroad":   {"file": V1 + "wm_End_of_The_Road___Yellowknife__Canada__5325754204_.jpg", "credit": "End of the road, Ingraham Trail, near Yellowknife, in winter · TravelingOtter, CC BY-SA 2.0"},
 "stroll":    {"file": V1 + "wm_Taking_a_stroll_on_the_ice_road__it_really_is_ice_.jpg", "credit": "Walking on an ice road, Northwest Territories · US Mission Canada, CC BY 2.0"},
 "westarm":   {"file": V1 + "wm_Ice_Road_to_West_Arm_Cambridge_Bay.jpg", "credit": "Ice road to West Arm, Cambridge Bay, Nunavut · CambridgeBayWeather, CC BY-SA 3.0"},
}
for _k, _v in json.load(open("/home/user/Youtube-Channel-3/research/videos/03_ice_road/video/fws_photos.json")).items():
    PHOTO[_k] = {"file": V1 + _v["file"], "credit": _v["credit"]}
if os.path.exists(REPO + "/photos.json"):
    for _k, _v in json.load(open(REPO + "/photos.json")).items():
        PHOTO[_k] = {"file": _v["file"], "credit": _v["credit"]}
def PH(key, **kw):
    kw.setdefault("credit", PHOTO[key]["credit"]); return Photo(key, **kw)
