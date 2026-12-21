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
ROAD_C, NEW_C, GAP_C, RIVER_C, RIVER_HI = "#3D4B59", "#E7A93A", "#D9432B", "#8FC1D2", "#3E8FB0"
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

LINES = {"dempster": DEMPSTER, "yukon5": YUKON5, "hwy8": [p for s in HWY8 for p in s], "hwy10": HWY10, "route": ROUTE,
         "hwy8_a": HWY8[0], "hwy8_b": HWY8[1] + HWY8[2], "hwy8_c": HWY8[3] + HWY8[4]}
def line_px(name, key):
    """Pixel points and cumulative pixel length of a named line (or a tuple of lat/lon points) on a map."""
    def mk():
        ll = LINES[key] if isinstance(key, str) else list(key)
        pts = [topx(name, a, b) for a, b in ll]
        out = [pts[0]]
        for p in pts[1:]:
            if math.hypot(p[0]-out[-1][0], p[1]-out[-1][1]) >= 1.5: out.append(p)
        if len(out) < 2: out.append(pts[-1])
        cum = [0.0]
        for a, b in zip(out, out[1:]): cum.append(cum[-1] + math.hypot(b[0]-a[0], b[1]-a[1]))
        return out, cum
    return cached(("linepx", name, key if isinstance(key, str) else tuple(key)), mk)
def part(pts, cum, p):
    """The first fraction p of a line, by length."""
    if p >= 0.999: return pts
    target = cum[-1] * p
    import bisect
    i = bisect.bisect_right(cum, target)
    if i >= len(pts): return pts
    f = (target - cum[i-1]) / max(cum[i] - cum[i-1], 1e-9)
    return pts[:i] + [(pts[i-1][0] + (pts[i][0]-pts[i-1][0])*f, pts[i-1][1] + (pts[i][1]-pts[i-1][1])*f)]

# Natural Earth river lines are a few km off at this scale; on the close-up map the Peel is moved so it passes through the
# real crossing point (from the government road feed), with the correction fading out over about 40 km.
def river_px(name, river, fix=None):
    def mk():
        out = []
        for seg in GEO["rivers"][river]:
            seg = [tuple(x) for x in seg]
            if fix:
                best = min(seg, key=lambda q: (q[0]-fix[0])**2 + ((q[1]-fix[1])*0.38)**2)
                dlat, dlon = fix[0]-best[0], fix[1]-best[1]
                if abs(dlat) < 0.08 and abs(dlon) < 0.2:
                    seg = [(a + dlat*math.exp(-(((a-best[0])*111)**2 + ((b-best[1])*43)**2) / (2*40**2)),
                            b + dlon*math.exp(-(((a-best[0])*111)**2 + ((b-best[1])*43)**2) / (2*40**2))) for a, b in seg]
            px = [topx(name, a, b) for a, b in seg]
            if any(-400 < x < MAP_PX[0]+400 and -400 < y < MAP_PX[1]+400 for x, y in px): out.append(px)
        return out
    return cached(("riverpx", name, river, fix), mk)

class Map(Visual):
    """layers: list of dicts {kind, ...}. Static layers are baked; layers with 't' animate (p: 0..1)."""
    def __init__(self, name, style="light", z=(1.0, 1.06), c0=(.5, .5), c1=(.5, .5), layers=(), lt=None, credit=None, note=None, legend=None, overlay=None):
        self.name, self.style, self.z, self.c0, self.c1 = name, style, z, c0, c1
        self.layers = list(layers); self.lt = lt; self.note = note; self.legend = legend; self.overlay = overlay
        kinds = {L["kind"] for L in self.layers}
        self.credit = credit or ("Map: True West Canada · coast & lakes: GSHHG · roads: GNWT DriveNWT, Natural Earth"
                                 + (" · rivers: Natural Earth (simplified)" if "river" in kinds else "") + (f" · {note}" if note else ""))
        self._t = 0.0
    def base(self):
        return cached(("map", self.name, self.style), lambda: Image.open(f"{ASSETS}/map_{self.name}_{self.style}.png").convert("RGB"))
    def baked(self):
        def mk():
            im = self.base().copy(); d = ImageDraw.Draw(im, "RGBA")
            for L in sorted([L for L in self.layers if L.get("t") is None and not L.get("live")], key=lambda L: L.get("zo", 0)):
                self.draw_layer(d, im, L, 1.0)
            return im
        return cached(("mapb", id(self)), mk)
    def P(self, lat, lon): return topx(self.name, lat, lon)
    def draw_layer(self, d, im, L, p):
        k = L["kind"]; dark = self.style == "dark"
        halo = hexrgb("#0B1522" if dark else LAND)
        ink = hexrgb(CREAM if dark else NAVY)
        if k == "line":
            pts, cum = line_px(self.name, L["pts"]); pts = part(pts, cum, p)
            if len(pts) < 2: return
            w = L.get("w", 9); col = hexrgb(L.get("color", ROAD_C), int(255*L.get("alpha", 1.0)))
            if L.get("casing", True):
                d.line(pts, fill=hexrgb("#FFFFFF" if not dark else "#0B1522", int(235*L.get("alpha", 1.0))), width=w + 8, joint="curve")
            if L.get("dash"): dashed(d, pts, col, w, dash=L["dash"][0], gap=L["dash"][1])
            else: d.line(pts, fill=col, width=w, joint="curve")
            if L.get("head") and p < 0.999:
                x, y = pts[-1]; r = w*1.1
                d.ellipse((x-r-4, y-r-4, x+r+4, y+r+4), fill=hexrgb("#FFFFFF")); d.ellipse((x-r, y-r, x+r, y+r), fill=col)
        elif k == "river":
            col = hexrgb(L.get("color", RIVER_C), int(255*p))
            for px in river_px(self.name, L["name"], L.get("fix")):
                if len(px) > 1: d.line(px, fill=col, width=L.get("w", 8), joint="curve")
        elif k == "mark":       # a river crossing: red ring that pulses
            x, y = self.P(*L["ll"]); s = L.get("size", 1.0)
            col = hexrgb(L.get("color", GAP_C))
            if L.get("pulse", True):
                ph = (self._t * 0.8) % 1.0
                rr = (26 + 46*ph)*s; a = int(190*(1-ph)*min(1, p))
                d.ellipse((x-rr, y-rr, x+rr, y+rr), outline=col[:3] + (a,), width=max(3, int(7*s)))
            r = 20*s*(0.5 + 0.5*p)
            d.ellipse((x-r-6*s, y-r-6*s, x+r+6*s, y+r+6*s), fill=hexrgb("#FFFFFF", int(255*min(1, p*1.5))))
            d.ellipse((x-r, y-r, x+r, y+r), fill=col[:3] + (int(255*min(1, p*1.5)),))
            if L.get("text") and p > 0.3:
                f = font(BLACK, int(44*L.get("fs", 1))); dx, dy = L.get("dx", 40), L.get("dy", 0)
                d.text((x+dx, y+dy), L["text"], font=f, fill=hexrgb(L.get("tcolor", GAP_C)), anchor="lm" if dx >= 0 else "rm", stroke_width=9, stroke_fill=halo)
                if L.get("sub"):
                    d.text((x+dx, y+dy+48*L.get("fs", 1)), L["sub"], font=font(SEMI, int(34*L.get("fs", 1))), fill=ink, anchor="lm" if dx >= 0 else "rm",
                           stroke_width=8, stroke_fill=halo)
        elif k == "pin":
            ll = L.get("ll") or PLACES[L["place"]]
            x, y = self.P(*ll); r = 12*L.get("size", 1)*(0.5 + 0.5*p)
            col = L.get("color", AMBER)
            d.ellipse((x-r-5, y-r-5, x+r+5, y+r+5), fill=ink if not dark else hexrgb(CREAM))
            d.ellipse((x-r, y-r, x+r, y+r), fill=hexrgb(col))
            if L.get("label", True):
                txt = L.get("text", L.get("place", "")); f = font(BOLD if L.get("big") else SEMI, int((48 if L.get("big") else 40)*L.get("fs", 1)))
                dx, dy = L.get("dx", 26), L.get("dy", -12)
                d.text((x+dx, y+dy), txt, font=f, fill=ink, anchor="ls" if dx >= 0 else "rs", stroke_width=7, stroke_fill=halo)
                if L.get("sub"):
                    d.text((x+dx, y+dy+44*L.get("fs", 1)), L["sub"], font=font(BLACK, int(44*L.get("fs", 1))), fill=hexrgb(L.get("subc", AMBER)),
                           anchor="ls" if dx >= 0 else "rs", stroke_width=8, stroke_fill=halo)
        elif k == "label":
            x, y = self.P(L["lat"], L["lon"]); f = font(L.get("font", MED), L.get("size", 40))
            fill = hexrgb(L.get("color", "#40607A" if not dark else "#8FB3C9"), int(255*min(1, p)))
            if L.get("rot"):
                tl = text_tile(L["text"], f, fill=fill[:3] + (255,)); tl = tl.rotate(L["rot"], expand=True, resample=Image.BICUBIC)
                im.paste(tl, (int(x - tl.width/2), int(y - tl.height/2)), with_alpha(tl, p))
            else:
                d.text((x, y), L["text"], font=f, fill=fill, anchor=L.get("anchor", "mm"), stroke_width=L.get("stroke", 0), stroke_fill=halo)
        elif k == "arrow":
            A = self.P(*L["a"]); B = self.P(*L["b"]); C = L.get("bend", 0.15)
            mx, my = (A[0]+B[0])/2, (A[1]+B[1])/2; nx, ny = -(B[1]-A[1]), (B[0]-A[0])
            ctrl = (mx + nx*C, my + ny*C)
            pts = [((1-s)**2*A[0] + 2*(1-s)*s*ctrl[0] + s*s*B[0], (1-s)**2*A[1] + 2*(1-s)*s*ctrl[1] + s*s*B[1]) for s in [i/60 for i in range(61)]]
            n = max(2, int(len(pts)*p)); pts = pts[:n]
            col = hexrgb(L.get("color", TEAL))
            if L.get("dash"): dashed(d, pts, col, L.get("w", 14), dash=L["dash"][0], gap=L["dash"][1])
            else: d.line(pts, fill=col, width=L.get("w", 14), joint="curve")
            if p >= 0.98 and L.get("head", True):
                (x1, y1), (x2, y2) = pts[-4], pts[-1]; ang = math.atan2(y2-y1, x2-x1); hl = L.get("hl", 46)
                d.polygon([(x2+math.cos(ang)*14, y2+math.sin(ang)*14), (x2 - hl*math.cos(ang-0.5), y2 - hl*math.sin(ang-0.5)),
                           (x2 - hl*math.cos(ang+0.5), y2 - hl*math.sin(ang+0.5))], fill=col)
            if L.get("text") and p > 0.6:
                tx, ty = pts[len(pts)//2]
                d.text((tx + L.get("tdx", 30), ty + L.get("tdy", 0)), L["text"], font=font(SEMI, L.get("tsize", 40)), fill=hexrgb(L.get("tcolor", L.get("color", TEAL))),
                       anchor=L.get("anchor", "lm"), stroke_width=7, stroke_fill=halo)
        elif k == "path":      # smooth schematic path through lat/lon points (e.g. a freight route), drawn by length
            def mk():
                px = smooth([self.P(*q) for q in L["via"]], n=240)
                cum = [0.0]
                for a, b in zip(px, px[1:]): cum.append(cum[-1] + math.hypot(b[0]-a[0], b[1]-a[1]))
                return px, cum
            px, cum = cached(("path", self.name, tuple(L["via"])), mk); pts = part(px, cum, p)
            if len(pts) < 2: return
            col = hexrgb(L.get("color", AMBER)); w = L.get("w", 12)
            d.line(pts, fill=hexrgb("#FFFFFF", 235), width=w + 8, joint="curve")
            if L.get("dash"): dashed(d, pts, col, w, dash=L["dash"][0], gap=L["dash"][1])
            else: d.line(pts, fill=col, width=w, joint="curve")
            if L.get("dot"):
                x, y = pts[-1]; r = L["dot"]
                d.ellipse((x-r-6, y-r-6, x+r+6, y+r+6), fill=hexrgb("#FFFFFF")); d.ellipse((x-r, y-r, x+r, y+r), fill=hexrgb(L.get("dotc", "#F08A24")))
    def frame(self, t, dur):
        out = self.frame0(t, dur)
        if self.legend:
            items, t0 = self.legend
            a = fade(t, t0)
            if a > 0: paste(out, legend_tile(tuple(items), self.style), (W - 40 - legend_tile(tuple(items), self.style).width, 40), a)
        if self.overlay: self.overlay(out, t, dur)
        return out
    def frame0(self, t, dur):
        self._t = t
        anim = [L for L in self.layers if L.get("t") is not None or L.get("live")]
        if not anim:
            return camera(self.baked(), t, dur, self.z[0], self.z[1], self.c0, self.c1)
        im = self.baked().copy(); d = ImageDraw.Draw(im, "RGBA")
        for L in sorted(anim, key=lambda L: L.get("zo", 0)):
            dd = L.get("d", 2.5); t0 = L.get("t") or 0.0
            p = ease((t - t0) / dd) if dd > 0 else float(t >= t0)
            if L.get("lin"): p = max(0.0, min(1.0, (t - t0) / dd))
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
def card_bg(kind="route"):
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
    bgkind = "route"
    def __init__(self, lt=None, bg="route", z=(1.04, 1.0), c0=(.48, .52), c1=(.52, .48)):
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

def CARD(title, kicker=None, sub=None, lt=None, bg="route", tsize=96, title_color=CREAM, at=(0.2, 0.45, 1.0), maxw=1500):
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

def BIG(num, caption=None, kicker=None, lt=None, bg="route", color=AMBER, size=230, at=(0.15, 0.3, 0.8), sub2=None):
    c = Card(lt=lt, bg=bg)
    if kicker: c.add(uid(), lambda: text_tile(kicker.upper(), font(SEMI, 34), TEAL, tracking=4), W/2, H/2 - 190, at[0])
    c.add(uid(), lambda: text_tile(num, font(BLACK, size), color), W/2, H/2 - 30, at[1])
    if caption: c.add(uid(), lambda: text_tile(caption, font(SEMI, 46), CREAM, maxw=1400), W/2, H/2 + 135, at[2])
    if sub2: c.add(uid(), lambda: text_tile(sub2, font(MED, 34), "#AFC0CD", maxw=1400), W/2, H/2 + 215, at[2] + 0.6)
    return c

def QUOTE(text, who, role=None, lt=None, bg="route", size=60, at=0.25, credit=None):
    c = Card(lt=lt, bg=bg); c.credit = credit or c.credit
    qt = lambda: text_tile("“" + text + "”", font(BOLD, size), CREAM, maxw=1420, align="center", spacing=1.22)
    h = cached(("tile", "q" + text), qt).height
    c.add(uid(), lambda: text_tile("“", font(BLACK, 200), AMBER), W/2, H/2 - h/2 - 70, at)
    c.add("q" + text, qt, W/2, H/2 + 10, at + 0.15)
    who_t = "— " + who
    c.add(uid(), lambda: text_tile(who_t, font(SEMI, 38), TEAL, maxw=1400), W/2, H/2 + h/2 + 60, at + 0.9)
    if role: c.add(uid(), lambda: text_tile(role, font(MED, 32), "#AFC0CD", maxw=1400), W/2, H/2 + h/2 + 112, at + 1.1)
    return c

def STATS(title, items, kicker=None, lt=None, bg="route", times=None, foot=None):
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

def LIST(title, items, kicker=None, lt=None, bg="route", times=None, size=50, maxw=1400):
    c = Card(lt=lt, bg=bg)
    if kicker: c.add(uid(), lambda: text_tile(kicker.upper(), font(SEMI, 34), TEAL, tracking=4), 230, 250, 0.1, anchor="lm")
    c.add(uid(), lambda: text_tile(title, font(BLACK, 80), CREAM, maxw=1500, align="left"), 222, 330, 0.25, anchor="lm")
    for i, it in enumerate(items):
        t0 = times[i] if times else 0.8 + i*0.7
        y = 470 + i*(size*1.9)
        c.add(uid(), lambda: text_tile("■", font(BLACK, 34), AMBER), 236, y, t0, anchor="lm")
        c.add(uid(), (lambda s=it: text_tile(s, font(SEMI, size), CREAM, maxw=maxw, align="left")), 280, y, t0, anchor="lm")
    return c

def COMPARE(left, right, title=None, foot=None, lt=None, times=(0.5, 2.0), bg="route"):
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

# ---------------------------------------------------------------- charts and diagrams (screen-space)
RED = "#E8563C"; GREY = "#AFC0CD"; DIM = "#5F788C"; GRID = "#1E3752"; AXIS = "#8FA6B8"; ICE = "#CFE6F2"
def navy_bg():
    def mk():
        im = card_bg("route").resize((W, H), Image.LANCZOS)
        return Image.blend(im, Image.new("RGB", (W, H), NAVY), 0.6)
    return cached("navybg", mk)

def boxed(text, fnt, fill=CREAM, bg=NAVY, pad=(18, 10)):
    tl = text_tile(text, fnt, fill)
    im = Image.new("RGBA", (tl.width + 2*pad[0], tl.height + 2*pad[1]), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, im.width-1, im.height-1), radius=10, fill=hexrgb(bg, 235))
    im.paste(tl, pad, tl); return im

class Chart0(Visual):
    """Shared helpers for screen-space charts."""
    def axes_title(self, d, title, sub, y=110, x=200):
        d.text((x, y), title, font=font(BLACK, 54), fill=CREAM)
        if sub: d.text((x + 2, y + 72), sub, font=font(MED, 30), fill=GREY)
    def layer(self):
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); return ov, ImageDraw.Draw(ov)

import csv, datetime as _dt, statistics as _st
DATA = "/home/user/Youtube-Channel-3/research/videos/05_arctic_road/data/"
ROWS = list(csv.DictReader(open(DATA + "closure_gaps.csv")))
def _day(s):   # day of the year, counted from 1 October of a common year (the same day-of-year method as data/closure_analysis.py,
    # so the medians match the dossier; in a leap year a date sits one day later than its calendar date)
    return _dt.date.fromisoformat(s).timetuple().tm_yday - 274
def daylabel(n):
    dt = _dt.date(2023, 10, 1) + _dt.timedelta(days=int(round(n))); return f"{dt.day} {dt.strftime('%b')}"
AUT = [(int(r["year"]), int(r["route_autumn_gap_days"]), r["extended_ferry_season"] == "True") for r in ROWS if r["route_autumn_gap_days"]]
SPR = [(int(r["year"]), int(r["route_spring_gap_days"]), False) for r in ROWS if r["route_spring_gap_days"]]
MED_AUT = _st.median([g for y, g, e in AUT if not e]); MED_SPR = _st.median([g for y, g, e in SPR])
assert (MED_AUT, MED_SPR) == (30, 29), (MED_AUT, MED_SPR)     # the numbers narrated
FERRY = {k: [(int(r["year"]), _day(r[f"{k}_ferry_close"]), r["extended_ferry_season"] == "True") for r in ROWS if r[f"{k}_ferry_close"]] for k in ("mackenzie", "peel")}
ICEOPEN = {k: [(int(r["year"]), _day(r[f"{k}_ice_open_autumn"]), r["extended_ferry_season"] == "True") for r in ROWS if r[f"{k}_ice_open_autumn"]] for k in ("mackenzie", "peel")}
def _med(series, y0, y1): return _st.median([d for y, d, e in series if y0 <= y <= y1])
# period medians as narrated (script fact-check item 25): 20 Oct, 2 Nov, 20 Nov, 1 Dec; Peel 25 Oct and 6 Nov
assert [daylabel(x) for x in (_med(FERRY["mackenzie"], 1980, 1989), _med(FERRY["mackenzie"], 2017, 2026), _med(ICEOPEN["mackenzie"], 1993, 2002),
                              _med(ICEOPEN["mackenzie"], 2017, 2025))] == ["20 Oct", "2 Nov", "20 Nov", "1 Dec"]
# Peel ferry: day-of-year medians 23.5 (24-25 Oct) and 36.5 (6-7 Nov); narrated as "about the twenty-fifth of October" and "the sixth of November"
print("medians (day of year):", {k: daylabel(math.floor(v + 0.5)) for k, v in (("mack ferry 1980s", _med(FERRY["mackenzie"], 1980, 1989)), ("mack ferry 2017-26", _med(FERRY["mackenzie"], 2017, 2026)),
      ("mack ice 1993-2002", _med(ICEOPEN["mackenzie"], 1993, 2002)), ("mack ice 2017-25", _med(ICEOPEN["mackenzie"], 2017, 2025)))}) if __name__ == "__main__" else None

class GapChart(Chart0):
    """Days each year when the route could not be driven end to end (our count from GNWT's published dates)."""
    credit = "Data: Government of the Northwest Territories, ferry and ice-crossing open/close dates · count: True West Canada"
    def __init__(self, season="autumn", t_bars=0.4, t_med=None, hl=None, t_hl=None, ext="aside", t_ext=None, lt=None, t_nums=None):
        self.season, self.t_bars, self.t_med, self.hl, self.t_hl, self.ext, self.t_ext, self.lt, self.t_nums = season, t_bars, t_med, hl or {}, t_hl, ext, t_ext, lt, t_nums
    def frame(self, t, dur):
        im = navy_bg().copy(); d = ImageDraw.Draw(im, "RGBA")
        aut = self.season == "autumn"; rows = AUT if aut else SPR; med = MED_AUT if aut else MED_SPR
        self.axes_title(d, "THE AUTUMN GAP, YEAR BY YEAR" if aut else "THE SPRING GAP, YEAR BY YEAR",
                        ("Days from the first ferry's last run to the last ice crossing's opening, 1993–2025" if aut else
                         "Days from the first ice crossing's closing to the last ferry's first run, 1994–2026"))
        X0, X1, Y0, Y1 = 250, 1720, 900, 330
        xm = lambda yr: X0 + (yr - 1992.2) / (2026.8 - 1992.2) * (X1 - X0)
        ym = lambda v: Y0 - v / 56 * (Y0 - Y1)
        for v in (0, 10, 20, 30, 40, 50):
            y = ym(v); d.line((X0, y, X1, y), fill=GRID, width=2)
            d.text((X0 - 18, y), f"{v}", font=font(MED, 28), fill=AXIS, anchor="rm")
        d.text((X0 - 18, Y1 - 44), "days", font=font(MED, 26), fill=AXIS, anchor="rm")
        for yr in (1995, 2000, 2005, 2010, 2015, 2020, 2025):
            d.text((xm(yr), Y0 + 36), str(yr), font=font(MED, 28), fill=AXIS, anchor="mm")
        bw = (X1 - X0) / 34.6 * 0.66
        hl_on = self.t_hl is not None and t >= self.t_hl
        ext_on = self.t_ext is not None and t >= self.t_ext
        for i, (yr, g, e) in enumerate(rows):
            tt = self.t_bars + i * 0.05
            if t < tt: continue
            p = ease((t - tt) / 0.45); x = xm(yr); top = Y0 - (Y0 - ym(g)) * p
            col = (190, 204, 214, 255)
            if e and self.ext == "aside": col = (95, 120, 140, 255)
            if self.ext == "focus":
                col = hexrgb(AMBER) if e else ((95, 120, 140, 255) if ext_on else col)
            if hl_on: col = hexrgb(AMBER) if yr in self.hl else (95, 120, 140, 255)
            d.rectangle((x - bw/2, min(top, Y0 - 3), x + bw/2, Y0), fill=col)
            if self.ext == "focus" and e and ext_on and p > 0.9 and self.t_nums and t >= self.t_nums[yr - 2013]:
                d.text((x, top - 12), str(g), font=font(BLACK, 46), fill=AMBER, anchor="mb")
            if hl_on and yr in self.hl and p > 0.9:
                tile = cached(("gaphl", self.season, yr), lambda: boxed(self.hl[yr], font(BLACK, 40), AMBER))
                paste(im, tile, (min(max(x - tile.width/2, X0), X1 - tile.width), top - tile.height - 12), fade(t, self.t_hl, 0.4))
        if self.ext == "aside" and aut and t > self.t_bars + 1.4:
            a = fade(t, self.t_bars + 1.4)
            xa, xb = xm(2012.5), xm(2016.5)
            ov, od = self.layer()
            od.line((xa, ym(13), xa, ym(16), xb, ym(16), xb, ym(13)), fill=(175, 192, 205, int(255*a)), width=3)
            im.paste(ov, (0, 0), ov)
            tile = cached("gapaside", lambda: text_tile("set aside", font(SEMI, 27), "#C9D6E0"))
            paste(im, tile, ((xa + xb)/2 - tile.width/2, ym(16) - tile.height - 6), a)
        if self.ext == "focus" and ext_on:
            a = fade(t, self.t_ext + 0.3)
            txt = "2013–2016: 4, 1, 7 and 7 days" if self.t_nums else "2013–2016: the gap almost disappeared"
            tile = cached(("gapext", txt), lambda: boxed(txt, font(BLACK, 44), AMBER))
            paste(im, tile, (xm(2014.5) - tile.width/2 - 60, ym(54)), fade(t, self.t_nums[-1] + 0.6) if self.t_nums else a)
        if self.t_med is not None and t >= self.t_med:
            p = ease((t - self.t_med) / 0.8); y = ym(med)
            dashed(d, [(X0, y), (X0 + (X1 - X0) * p, y)], hexrgb(TEAL), 4, dash=16, gap=10)
            a = fade(t, self.t_med + 0.5)
            tile = cached(("gapmed", self.season), lambda: boxed(f"Typical: {int(med)} days", font(BLACK, 48), TEAL))
            paste(im, tile, (X1 - tile.width - 10, ym(50) - tile.height - 8), a)
        return im

class FerryChart(Chart0):
    """Mackenzie ferry's last day each year, and (optionally) the day its ice crossing opened."""
    credit = "Data: Government of the Northwest Territories, ferry and ice-crossing open/close dates · medians (by day of year): True West Canada"
    def __init__(self, t_dots=0.4, sweep=3.0, t_m1=None, t_m2=None, t_ice=None, t_i1=None, t_i2=None, t_2026=None, t_band=None, lt=None, title=None, sub=None, t_ext=None, river="mackenzie", m_labels=None, note=None):
        self.river, self.m_labels, self.note = river, m_labels or ("1980s: 20 Oct", "Last ten seasons: 2 Nov"), note
        self.t_ext = t_ext; self.t_dots, self.sweep, self.t_m1, self.t_m2, self.t_ice, self.t_i1, self.t_i2, self.t_2026, self.t_band, self.lt = t_dots, sweep, t_m1, t_m2, t_ice, t_i1, t_i2, t_2026, t_band, lt
        self.title = title or "THE MACKENZIE FERRY'S LAST DAY, EVERY YEAR"
        self.sub = sub or "M.V. Louis Cardinal, 1979–2026 · hollow dots: the extended seasons of 2013–2016"
    def frame(self, t, dur):
        im = navy_bg().copy(); d = ImageDraw.Draw(im, "RGBA")
        self.axes_title(d, self.title, self.sub)
        X0, X1, Y0, Y1 = 270, 1640, 930, 300
        xm = lambda yr: X0 + (yr - 1977.5) / (2027.5 - 1977.5) * (X1 - X0)
        ym = lambda v: Y0 - (v - 0) / 80 * (Y0 - Y1)        # 1 Oct at the bottom, 20 Dec at the top
        for v, lab in ((0, "1 Oct"), (14, "15 Oct"), (31, "1 Nov"), (45, "15 Nov"), (61, "1 Dec"), (75, "15 Dec")):
            y = ym(v); d.line((X0, y, X1, y), fill=GRID, width=2)
            d.text((X0 - 18, y), lab, font=font(MED, 28), fill=AXIS, anchor="rm")
        for yr in (1980, 1990, 2000, 2010, 2020):
            d.text((xm(yr), Y0 + 36), str(yr), font=font(MED, 28), fill=AXIS, anchor="mm")
        ferry = FERRY[self.river]; ice = ICEOPEN[self.river]
        # the gap band between the two dates
        if self.t_band is not None and t >= self.t_band:
            a = fade(t, self.t_band, 0.8); fd = {y: v for y, v, e in ferry}
            ov, od = self.layer()
            for y, v, e in ice:
                if y in fd and not e and v > fd[y]:
                    od.line((xm(y), ym(fd[y]) - 9, xm(y), ym(v) + 9), fill=(232, 86, 60, int(150*a)), width=8)
            im.paste(ov, (0, 0), ov)
        for y, v, e in ferry:
            ty = self.t_dots + (y - 1979) / 47 * self.sweep
            if y == 2026 and self.t_2026 is not None: ty = max(ty, self.t_2026)
            if t < ty: continue
            x, yy = xm(y), ym(v); r = 9
            if y == 2026 and self.t_2026 is not None:
                r = 16; d.ellipse((x-r-5, yy-r-5, x+r+5, yy+r+5), fill=hexrgb(CREAM)); d.ellipse((x-r, yy-r, x+r, yy+r), fill=hexrgb(AMBER))
            elif e: d.ellipse((x-r, yy-r, x+r, yy+r), outline=hexrgb(TEAL), width=3)
            else: d.ellipse((x-r, yy-r, x+r, yy+r), fill=hexrgb(TEAL))
        if self.t_ice is not None:
            for y, v, e in ice:
                ty = self.t_ice + (y - 1993) / 32 * 1.6
                if t < ty: continue
                x, yy = xm(y), ym(v); r = 9
                if e: d.rectangle((x-r, yy-r, x+r, yy+r), outline=hexrgb(ICE), width=3)
                else: d.rectangle((x-r, yy-r, x+r, yy+r), fill=hexrgb(ICE))
        def median(series, y0, y1, t0, text, col, key, above=True):
            if t0 is None or t < t0: return
            v = _med(series, y0, y1); p = ease((t - t0) / 0.6); xa, xb = xm(y0 - 0.5), xm(y1 + 0.5)
            d.line((xa, ym(v), xa + (xb - xa) * p, ym(v)), fill=hexrgb(col), width=7)
            tile = cached(("fmed", key, text), lambda: boxed(text, font(BLACK, 38), col))
            paste(im, tile, (min(max((xa + xb)/2 - tile.width/2, X0 + 6), W - tile.width - 30), ym(v) - tile.height - 16 if above else ym(v) + 16), fade(t, t0 + 0.3))
        median(ferry, 1980, 1989, self.t_m1, self.m_labels[0], TEAL, "m1", above=False)
        median(ferry, 2017, 2026, self.t_m2, self.m_labels[1], TEAL, "m2", above=False)
        if self.note and t >= self.note[1]:
            tile = cached(("fnote", self.note[0]), lambda: boxed(self.note[0], font(BLACK, 50), AMBER, pad=(26, 14)))
            paste(im, tile, (xm(1981), ym(72)), fade(t, self.note[1]))
        median(ice, 1993, 2002, self.t_i1, "1993–2002: 20 Nov", ICE, "i1")
        median(ice, 2017, 2025, self.t_i2, "2017–2025: 1 Dec", ICE, "i2")
        if self.t_ext is not None and t >= self.t_ext:
            a = fade(t, self.t_ext); ov, od = self.layer()
            xa, xb = xm(2012.3), xm(2016.7); ya, yb = ym(78), ym(60)
            od.rounded_rectangle((xa, ya, xb, yb), radius=14, outline=(231, 169, 58, int(255*a)), width=4); im.paste(ov, (0, 0), ov)
            tile = cached("fext", lambda: boxed("2013–2016: ferries ran into December", font(BLACK, 40), AMBER))
            paste(im, tile, (xa - tile.width - 20, ya - 6), a)
        if self.t_2026 is not None and t >= self.t_2026:
            v = dict((y, v) for y, v, e in ferry)[2026]
            tile = cached("f2026", lambda: boxed("2026: 7 Nov", font(BLACK, 46), AMBER))
            paste(im, tile, (xm(2026) - tile.width + 30, ym(v) - tile.height - 30), fade(t, self.t_2026 + 0.2))
        # legend
        lx, ly = X1 + 40, 420
        d.ellipse((lx, ly - 9, lx + 18, ly + 9), fill=hexrgb(TEAL)); d.text((lx + 30, ly), "Ferry: last day", font=font(SEMI, 26), fill=CREAM, anchor="lm")
        if self.t_ice is not None and t >= self.t_ice:
            d.rectangle((lx, ly + 41, lx + 18, ly + 59), fill=hexrgb(ICE)); d.text((lx + 30, ly + 50), "Ice crossing:", font=font(SEMI, 26), fill=CREAM, anchor="lm")
            d.text((lx + 30, ly + 84), "first day open", font=font(SEMI, 26), fill=CREAM, anchor="lm")
        if self.t_band is not None and t >= self.t_band:
            d.line((lx + 9, ly + 122, lx + 9, ly + 158), fill=hexrgb(RED), width=8); d.text((lx + 30, ly + 140), "The gap", font=font(SEMI, 26), fill=CREAM, anchor="lm")
        return im

class Bars(Chart0):
    """Horizontal bars against one scale (kg). rows: (label, value, text, color, t_in). marker: (value, text, t_in)."""
    def __init__(self, title, sub, rows, vmax, marker=None, credit=None, lt=None, unit="kg", foot=None, t_foot=None):
        self.title, self.sub, self.rows, self.vmax, self.marker, self.credit, self.lt, self.unit, self.foot, self.t_foot = title, sub, rows, vmax, marker, credit, lt, unit, foot, t_foot
    def frame(self, t, dur):
        im = navy_bg().copy(); d = ImageDraw.Draw(im, "RGBA")
        self.axes_title(d, self.title, self.sub)
        X0, X1 = 640, 1640; n = len(self.rows); top = 360; step = min(190, (880 - top) / max(n, 1))
        xm = lambda v: X0 + v / self.vmax * (X1 - X0)
        d.line((X0, top - 50, X0, top + step*n - 30), fill=AXIS, width=3)
        for i, (label, val, text, col, t0) in enumerate(self.rows):
            if t < t0: continue
            a = fade(t, t0, 0.4); y = top + i*step + step*0.28; p = ease((t - t0 - 0.2) / 0.9)
            ov, od = self.layer(); A = int(255*a)
            lines = label.split("\n")
            for k, ln in enumerate(lines):
                od.text((X0 - 34, y + (k - (len(lines)-1)/2)*44), ln, font=font(BOLD if k == 0 else SEMI, 38 if k == 0 else 30), fill=hexrgb(CREAM if k == 0 else GREY, A), anchor="rm")
            od.rounded_rectangle((X0, y - 34, max(X0 + 8, X0 + (xm(val) - X0)*p), y + 34), radius=8, fill=hexrgb(col, A))
            if p > 0.9: od.text((xm(val) + 24, y), text, font=font(BLACK, 54), fill=hexrgb(col, A), anchor="lm")
            im.paste(ov, (0, 0), ov)
        if self.marker and t >= self.marker[2]:
            v, text, t0 = self.marker; p = ease((t - t0) / 0.6); x = xm(v)
            dashed(d, [(x, top - 60), (x, top - 60 + (step*n + 40)*p)], hexrgb(RED), 5, dash=16, gap=10)
            tile = cached(("barmark", text), lambda: boxed(text, font(BOLD, 32), RED))
            paste(im, tile, (min(x - tile.width/2, W - tile.width - 40), top - 60 - tile.height - 8), fade(t, t0 + 0.2))
        if self.foot and t >= (self.t_foot or 0):
            tile = cached(("barfoot", self.foot), lambda: text_tile(self.foot, font(SEMI, 40), CREAM, maxw=1500))
            paste(im, tile, (W/2 - tile.width/2, 930 - tile.height/2), fade(t, self.t_foot or 0))
        return im

class Events(Chart0):
    """A dated timeline. items: (x 0..1, date text, text, t_in, color, 'up'|'down'). spans: (x0, x1, color, t_in, label, dashed)."""
    def __init__(self, title, sub, items, spans=(), ticks=(), credit=None, lt=None, y=600, foot=None, t_foot=None):
        self.title, self.sub, self.items, self.spans, self.ticks, self.credit, self.lt, self.y, self.foot, self.t_foot = title, sub, items, spans, ticks, credit, lt, y, foot, t_foot
    def frame(self, t, dur):
        im = navy_bg().copy(); d = ImageDraw.Draw(im, "RGBA")
        self.axes_title(d, self.title, self.sub)
        X0, X1, Y = 240, 1680, self.y
        xm = lambda f: X0 + f*(X1 - X0)
        d.line((X0, Y, X1, Y), fill="#35557A", width=6)
        for f, lab in self.ticks:
            d.line((xm(f), Y - 12, xm(f), Y + 12), fill=AXIS, width=3); d.text((xm(f), Y + 34), lab, font=font(MED, 26), fill=AXIS, anchor="mt")
        for (f0, f1, col, t0, label, dash) in self.spans:
            if t < t0: continue
            p = ease((t - t0) / 0.9); xa, xb = xm(f0), xm(f0) + (xm(f1) - xm(f0))*p
            if dash: dashed(d, [(xa, Y), (xb, Y)], hexrgb(col), 12, dash=18, gap=12)
            else: d.line((xa, Y, xb, Y), fill=hexrgb(col), width=14)
            if label and p > 0.8:
                d.text(((xm(f0) + xm(f1))/2, Y - 30), label, font=font(SEMI, 30), fill=hexrgb(col), anchor="mb")
        for (f, date, text, t0, col, side) in self.items:
            if t < t0: continue
            a = fade(t, t0, 0.45); x = xm(f); up = side == "up"; A = int(255*a)
            ov, od = self.layer()
            y1 = Y - 150 if up else Y + 150
            od.line((x, Y, x, y1), fill=hexrgb(col, A), width=4)
            od.ellipse((x - 16, Y - 16, x + 16, Y + 16), fill=hexrgb(NAVY, A)); od.ellipse((x - 11, Y - 11, x + 11, Y + 11), fill=hexrgb(col, A))
            im.paste(ov, (0, 0), ov)
            tile = cached(("ev", date, text), lambda: self._tile(date, text, col))
            tx = min(max(x - tile.width/2, 60), W - tile.width - 60)
            paste(im, tile, (tx, (y1 - tile.height - 6) if up else (y1 + 6) + 12*(1 - a)), a)
        if self.foot and t >= (self.t_foot or 0):
            tile = cached(("evfoot", self.foot), lambda: text_tile(self.foot, font(BOLD, 44), AMBER, maxw=1600))
            paste(im, tile, (W/2 - tile.width/2, 960 - tile.height/2), fade(t, self.t_foot or 0))
        return im
    def _tile(self, date, text, col):
        a = text_tile(date, font(BLACK, 44), col); b = text_tile(text, font(SEMI, 32), CREAM, maxw=430)
        w = max(a.width, b.width) + 36; h = a.height + b.height + 16
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle((0, 0, w-1, h-1), radius=12, fill=hexrgb(NAVY, 235))
        im.paste(a, ((w - a.width)//2, 6), a); im.paste(b, ((w - b.width)//2, a.height + 4), b); return im

class CrossSection(Chart0):
    """Why the road is built up: a gravel pad keeps the road's heat away from the permafrost. Illustration, not to scale."""
    credit = "Illustration, not to scale · gravel pad 1.2–2.4 m thick: Wikipedia, Dempster Highway"
    def __init__(self, t_pad=1.0, t_heat=3.0, t_label=5.0, lt=None): self.t_pad, self.t_heat, self.t_label, self.lt = t_pad, t_heat, t_label, lt
    def frame(self, t, dur):
        def mk():
            im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
            for y in range(0, 620): d.line((0, y, W, y), fill=tuple(int(a + (b - a)*(y/620)**1.3) for a, b in zip((16, 30, 48), (74, 110, 134))))
            d.rectangle((0, 620, W, 700), fill=(92, 104, 84))          # thin active layer / tundra
            d.rectangle((0, 700, W, H), fill=(70, 100, 128))           # permafrost
            rnd = random.Random(5)
            for i in range(260):
                x, y = rnd.uniform(0, W), rnd.uniform(720, H); L = rnd.uniform(20, 90)
                d.line((x, y, x + L, y + rnd.uniform(-6, 6)), fill=(150, 190, 214), width=2)
            return im
        im = cached("xsec_bg", mk).copy(); d = ImageDraw.Draw(im, "RGBA")
        p = ease((t - self.t_pad) / 1.6); top = 620 - 190*p
        if p > 0:
            d.polygon([(330, 620), (1590, 620), (1400, top), (520, top)], fill=(134, 124, 112))
            rnd = random.Random(9)
            for i in range(int(700*p)):
                x = rnd.uniform(360, 1560); y = rnd.uniform(top + 6, 616); f = (620 - y) / 190
                if 330 + 190*f < x < 1590 - 190*f: d.ellipse((x-4, y-3, x+4, y+3), fill=(110, 100, 90) if i % 2 else (160, 150, 136))
            d.rectangle((520, top - 12, 1400, top), fill=(60, 62, 66))
        d.text((W/2, 1000), "PERMAFROST · frozen all year", font=font(BOLD, 44), fill=hexrgb(ICE), anchor="mm")
        if t >= self.t_heat and p > 0.95:
            for i, x in enumerate((700, 960, 1220)):
                q = ((t - self.t_heat) * 0.45 + i * 0.33) % 1.0; a = int(255 * min(1, (t - self.t_heat)) * (1 - q)**0.5)
                y0 = top + 6; y1 = y0 + 120 * q
                d.line((x, y0, x, y1), fill=(232, 110, 60, a), width=10)
                d.polygon([(x - 20, y1), (x + 20, y1), (x, y1 + 26)], fill=(232, 110, 60, a))
            d.text((W/2, top - 60), "heat from the road", font=font(SEMI, 34), fill=(240, 150, 100, int(255*fade(t, self.t_heat))), anchor="mm")
        if t >= self.t_label:
            a = fade(t, self.t_label)
            tile = cached("xsec_l", lambda: boxed("GRAVEL PAD · 1.2 to 2.4 m thick", font(BLACK, 50), AMBER))
            paste(im, tile, (W/2 - tile.width/2, 240), a)
            ov, od = self.layer()
            od.line((1480, 620, 1480, 430), fill=(231, 169, 58, int(255*a)), width=5)
            od.line((1462, 620, 1498, 620), fill=(231, 169, 58, int(255*a)), width=5); od.line((1462, 430, 1498, 430), fill=(231, 169, 58, int(255*a)), width=5)
            im.paste(ov, (0, 0), ov)
        return im

class YearRing(Chart0):
    """One year at the two crossings: ferry, gap, ice, gap. Typical dates from GNWT's published averages."""
    credit = "Typical dates: GNWT averages (ferries 3 June–2 Nov; ice crossings 3 Dec–7 May, both crossings open) · illustration"
    SPANS = (("ferry", (6, 3), (11, 2), TEAL), ("gap", (11, 2), (12, 3), RED), ("ice", (12, 3), (5, 7), ICE), ("gap", (5, 7), (6, 3), RED))
    def __init__(self, times=(0.5, 2.0, 3.5), lt=None): self.times, self.lt = times, lt
    def frame(self, t, dur):
        im = navy_bg().copy(); d = ImageDraw.Draw(im, "RGBA")
        cx, cy, R, w = 640, 560, 330, 74
        doy = lambda m, dd: (_dt.date(2023, m, dd) - _dt.date(2023, 1, 1)).days
        ang = lambda n: -90 + n / 365 * 360
        d.ellipse((cx-R-w/2, cy-R-w/2, cx+R+w/2, cy+R+w/2), outline="#22384F", width=w)
        for m, nm in enumerate("JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()):
            a = math.radians(ang(doy(m+1, 15))); d.text((cx + (R + 86)*math.cos(a), cy + (R + 86)*math.sin(a)), nm, font=font(SEMI, 28), fill=AXIS, anchor="mm")
            a0 = math.radians(ang(doy(m+1, 1))); d.line((cx + (R-w/2)*math.cos(a0), cy + (R-w/2)*math.sin(a0), cx + (R+w/2)*math.cos(a0), cy + (R+w/2)*math.sin(a0)), fill=NAVY, width=3)
        t_of = {"ferry": self.times[0], "ice": self.times[1], "gap": self.times[2]}
        for kind, a, b, col in self.SPANS:
            t0 = t_of[kind]
            if t < t0: continue
            p = ease((t - t0) / 1.0); s, e = doy(*a), doy(*b)
            if e < s: e += 365
            if kind == "gap" and (t - t0) > 1.0: wv = w + 10*abs(math.sin((t - t0)*2.2))
            else: wv = w
            d.arc((cx-R-wv/2, cy-R-wv/2, cx+R+wv/2, cy+R+wv/2), ang(s), ang(s + (e - s)*p), fill=hexrgb(col), width=int(wv))
        items = (("FERRY", "June to early November", TEAL, self.times[0]), ("ICE CROSSING", "December to early May", ICE, self.times[1]),
                 ("NEITHER", "About a month, twice a year", RED, self.times[2]))
        for i, (a_, b_, col, t0) in enumerate(items):
            if t < t0: continue
            al = fade(t, t0); y = 330 + i*200
            ta = cached(("ring", a_), lambda: text_tile(a_, font(BLACK, 76), col)); tb = cached(("ringb", b_), lambda: text_tile(b_, font(SEMI, 40), CREAM))
            paste(im, ta, (1130, y), al); paste(im, tb, (1134, y + 92), al)
        d.text((cx, cy - 22), "ONE YEAR", font=font(BLACK, 52), fill=CREAM, anchor="mm"); d.text((cx, cy + 36), "at the two rivers", font=font(SEMI, 32), fill=GREY, anchor="mm")
        return im

class RiverGap(Chart0):
    """Freeze-up / break-up: too much ice for a ferry, too little for a car. Illustration."""
    credit = "Illustration"
    def __init__(self, mode="autumn", t_text=1.0, t_text2=3.0, lt=None): self.mode, self.t_text, self.t_text2, self.lt = mode, t_text, t_text2, lt
    def frame(self, t, dur):
        aut = self.mode == "autumn"
        def mk():
            im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
            sky = ((34, 48, 70), (150, 160, 172)) if aut else ((60, 92, 128), (178, 200, 214))
            for y in range(0, 600): d.line((0, y, W, y), fill=tuple(int(a + (b - a)*(y/600)**1.2) for a, b in zip(*sky)))
            pts = [(0, 600)]
            for x in range(0, W + 40, 40): pts.append((x, 560 - 26*abs(math.sin(x/310.0)) - 12*abs(math.sin(x/97.0))))
            pts.append((W, 600)); d.polygon(pts, fill=(52, 66, 74) if aut else (70, 86, 80))
            for y in range(600, H): d.line((0, y, W, y), fill=tuple(int(a + (b - a)*((y-600)/480)) for a, b in zip((44, 78, 108), (22, 44, 70))))
            d.polygon([(0, 640), (300, 640), (420, 760), (520, H), (0, H)], fill=(84, 78, 66))       # near bank, left
            d.polygon([(W, 640), (W-300, 640), (W-420, 760), (W-520, H), (W, H)], fill=(84, 78, 66))
            return im
        im = cached(("rivergap", self.mode), mk).copy(); d = ImageDraw.Draw(im, "RGBA")
        rnd = random.Random(21 if aut else 22)
        for i in range(46 if aut else 34):      # ice pans drifting downstream
            y = rnd.uniform(650, 1040); depth = (y - 600) / 480; sp = 16 + 44*depth
            x = (rnd.uniform(0, W) + sp*t) % (W + 300) - 150; w_ = rnd.uniform(60, 190)*(0.5 + depth); h_ = w_*rnd.uniform(0.16, 0.26)
            if 300 + (y-640)*0.9 < x < W - 300 - (y-640)*0.9 or y > 900:
                if not (x < 520 - (H - y)*0.2 or x > W - 520 + (H - y)*0.2):
                    c = (226, 236, 242, 235) if aut else (196, 208, 214, 225)
                    d.ellipse((x - w_/2, y - h_/2, x + w_/2, y + h_/2), fill=c)
        # ferry tied up at the left bank
        fx, fy = 330, 640
        d.polygon([(fx - 150, fy - 6), (fx + 170, fy - 6), (fx + 140, fy + 34), (fx - 120, fy + 34)], fill=(200, 70, 50, 255))
        d.rectangle((fx - 60, fy - 70, fx + 40, fy - 6), fill=(236, 232, 222, 255)); d.rectangle((fx - 46, fy - 58, fx + 26, fy - 34), fill=(60, 80, 100, 255))
        d.rectangle((fx - 150, fy - 16, fx + 170, fy - 6), fill=(60, 62, 66, 255))
        # a car waiting on the right bank
        cx_, cy_ = W - 250, 632
        d.rounded_rectangle((cx_ - 70, cy_ - 30, cx_ + 70, cy_), radius=8, fill=(231, 169, 58, 255)); d.rounded_rectangle((cx_ - 40, cy_ - 56, cx_ + 34, cy_ - 28), radius=8, fill=(231, 169, 58, 255))
        d.rectangle((cx_ - 30, cy_ - 50, cx_ + 24, cy_ - 32), fill=(40, 60, 80, 255))
        for wx in (cx_ - 42, cx_ + 42): d.ellipse((wx - 14, cy_ - 12, wx + 14, cy_ + 16), fill=(20, 24, 30, 255))
        head = "FREEZE-UP" if aut else "BREAK-UP"
        t1 = cached(("rg1", head), lambda: text_tile(head, font(BLACK, 110), CREAM, tracking=4, shadow=True))
        paste(im, t1, (W/2 - t1.width/2, 120), fade(t, 0.3))
        a_ = "Too much ice for a ferry" if aut else "The ice crossing closes first"
        b_ = "Not nearly enough to hold a car" if aut else "Weeks before a ferry can sail"
        t2 = cached(("rg2", a_), lambda: boxed(a_, font(BOLD, 52), CREAM)); t3 = cached(("rg3", b_), lambda: boxed(b_, font(BOLD, 52), AMBER))
        paste(im, t2, (W/2 - t2.width/2, 290), fade(t, self.t_text)); paste(im, t3, (W/2 - t3.width/2, 390), fade(t, self.t_text2))
        return im

class DateTable(Chart0):
    """Our own typeset table of GNWT's published dates (not a screenshot)."""
    credit = "Source: Government of the Northwest Territories, historical open and close dates · our own table, not a screenshot"
    def __init__(self, t_note=None, lt=None): self.t_note, self.lt = t_note, lt
    def frame(self, t, dur):
        im = navy_bg().copy(); d = ImageDraw.Draw(im, "RGBA")
        self.axes_title(d, "WHEN EACH CROSSING OPENED AND CLOSED", "Government of the Northwest Territories · historical open and close dates · autumn columns shown", y=90)
        cols = [("YEAR", 300), ("MACKENZIE FERRY\nlast day", 620), ("PEEL FERRY\nlast day", 940), ("PEEL ICE CROSSING\nfirst day", 1260), ("MACKENZIE ICE CROSSING\nfirst day", 1600)]
        for name, x in cols:
            a, b = (name.split("\n") + [""])[:2]
            d.text((x, 262), a, font=font(BLACK, 26), fill=TEAL, anchor="mm"); d.text((x, 296), b, font=font(MED, 24), fill=GREY, anchor="mm")
        d.line((180, 326, 1740, 326), fill=AXIS, width=2)
        rows = [r for r in ROWS if r["mackenzie_ice_open_autumn"] and r["peel_ice_open_autumn"]]
        fmt = lambda s: (lambda dt: f"{dt.day} {dt.strftime('%b')}")(_dt.date.fromisoformat(s)) if s else "–"
        rh = 58; off = max(0.0, t - 0.8) * 46
        ov, od = self.layer()
        for i, r in enumerate(rows):
            y = 366 + i*rh - off
            if y < 345 or y > 990: continue
            a = int(255 * min(1, (y - 345)/40, (990 - y)/60))
            ext = r["extended_ferry_season"] == "True"
            if i % 2 == 0: od.rectangle((180, y - rh/2 + 3, 1740, y + rh/2 - 3), fill=(30, 55, 82, int(a*0.55)))
            vals = [r["year"], fmt(r["mackenzie_ferry_close"]), fmt(r["peel_ferry_close"]), fmt(r["peel_ice_open_autumn"]), fmt(r["mackenzie_ice_open_autumn"])]
            for (name, x), v in zip(cols, vals):
                od.text((x, y), v, font=font(BLACK if name == "YEAR" else SEMI, 34), fill=hexrgb(AMBER if (ext and name != "YEAR") else CREAM, a), anchor="mm")
        im.paste(ov, (0, 0), ov)
        if self.t_note is not None and t >= self.t_note:
            a = fade(t, self.t_note); ov, od = self.layer()
            od.rectangle((0, 330, W, 1010), fill=(8, 18, 32, int(190*a))); od.rectangle((0, 545, W, 735), fill=(8, 18, 32, int(250*a))); im.paste(ov, (0, 0), ov)
            tile = cached("dt_note", lambda: text_tile("So we counted.", font(BLACK, 120), AMBER))
            paste(im, tile, (W/2 - tile.width/2, 640 - tile.height/2), a)
        return im

class Ferry3(Chart0):
    """The Louis Cardinal's three stops at Tsiigehtchic. Schematic: positions from the road map feed, rivers drawn by hand."""
    credit = "Schematic · landings and community from GNWT DriveNWT and Wikipedia coordinates · rivers drawn simplified"
    def __init__(self, times=(0.6, 1.6, 2.6), lt=None): self.times, self.lt = times, lt
    def frame(self, t, dur):
        S_, N_, T_ = HWY8[2][-1], HWY8[3][0], PLACES["Tsiigehtchic"]
        c = ((S_[0] + N_[0] + T_[0])/3, (S_[1] + N_[1] + T_[1])/3); k = 330.0     # px per km
        P = lambda ll: (W/2 - 60 + (ll[1] - c[1])*111.2*math.cos(math.radians(c[0]))*k, H/2 + 40 - (ll[0] - c[0])*111.2*k)
        s, n, tt = P(S_), P(N_), P(T_)
        def mk():
            im = Image.new("RGB", (W, H), hexrgb(LAND)[:3]); d = ImageDraw.Draw(im)
            # the Mackenzie: a broad band between the two highway landings; the Arctic Red: joining from the south between the south landing and Tsiigehtchic
            mid = ((s[0] + n[0])/2, (s[1] + n[1])/2); half = math.hypot(n[0]-s[0], n[1]-s[1])/2 - 26
            ux, uy = (n[0]-s[0]), (n[1]-s[1]); L = math.hypot(ux, uy); ux, uy = ux/L, uy/L; vx, vy = -uy, ux
            band = [(mid[0] + vx*q + ux*half*sg, mid[1] + vy*q + uy*half*sg) for sg, qs in ((1, (-1600, 1600)), (-1, (1600, -1600))) for q in qs]
            d.polygon(band, fill=hexrgb(LAKE)[:3])
            j = ((s[0] + tt[0])/2 + 30, (s[1] + tt[1])/2 - 10)
            d.line([(j[0] - 20, j[1] - 150), j, (j[0] + 50, j[1] + 260), (j[0] - 40, H + 60)], fill=hexrgb(LAKE)[:3], width=96, joint="curve")
            return im
        im = cached("ferry3bg", mk).copy(); d = ImageDraw.Draw(im, "RGBA")
        ink = hexrgb(NAVY); halo = hexrgb(LAND)
        d.text((W - 150, 250), "MACKENZIE RIVER", font=font(BLACK, 46), fill="#3E7F99", anchor="rm")
        d.text((s[0] + 150, H - 120), "ARCTIC RED RIVER", font=font(BLACK, 36), fill="#3E7F99", anchor="lm")
        # roads leading away from the two highway landings
        d.line([s, (s[0] - 500, s[1] + 130), (-40, s[1] + 330)], fill=hexrgb("#FFFFFF"), width=26, joint="curve"); d.line([s, (s[0] - 500, s[1] + 130), (-40, s[1] + 330)], fill=hexrgb(ROAD_C), width=14, joint="curve")
        d.line([n, (n[0] + 200, n[1] - 300), (n[0] + 420, -40)], fill=hexrgb("#FFFFFF"), width=26, joint="curve"); d.line([n, (n[0] + 200, n[1] - 300), (n[0] + 420, -40)], fill=hexrgb(ROAD_C), width=14, joint="curve")
        d.text((180, s[1] + 180), "← to Fort McPherson", font=font(SEMI, 34), fill=ink, anchor="lm", stroke_width=6, stroke_fill=halo)
        d.text((n[0] + 300, 120), "to Inuvik →", font=font(SEMI, 34), fill=ink, anchor="lm", stroke_width=6, stroke_fill=halo)
        stops = ((s, "DEMPSTER HIGHWAY", "south landing", -34, "rm"), (n, "DEMPSTER HIGHWAY", "north landing", -34, "rm"), (tt, "TSIIGEHTCHIC", "the community", 36, "lm"))
        legs = [(s, n), (n, tt), (tt, s)]
        for i, (a, b) in enumerate(legs):
            if t >= self.times[i]:
                p = ease((t - self.times[i]) / 0.9)
                dashed(d, [a, (a[0] + (b[0]-a[0])*p, a[1] + (b[1]-a[1])*p)], hexrgb(GAP_C), 9, dash=20, gap=12)
        for (pt, a_, b_, dx, anc) in stops:
            d.ellipse((pt[0]-24, pt[1]-24, pt[0]+24, pt[1]+24), fill=hexrgb("#FFFFFF")); d.ellipse((pt[0]-17, pt[1]-17, pt[0]+17, pt[1]+17), fill=hexrgb(AMBER))
            d.text((pt[0] + dx, pt[1] - 18), a_, font=font(BLACK, 40), fill=ink, anchor=anc, stroke_width=8, stroke_fill=halo)
            d.text((pt[0] + dx, pt[1] + 24), b_, font=font(SEMI, 30), fill=ink, anchor=anc, stroke_width=7, stroke_fill=halo)
        if t >= self.times[0]:      # the ferry going round its three stops
            q = ((t - self.times[0]) / 3.2) % 3.0; i = int(q); f = ease(q - i); a, b = legs[i]
            x, y = a[0] + (b[0]-a[0])*f, a[1] + (b[1]-a[1])*f
            d.rounded_rectangle((x - 30, y - 15, x + 30, y + 15), radius=8, fill=hexrgb("#FFFFFF")); d.rounded_rectangle((x - 24, y - 10, x + 24, y + 10), radius=6, fill=hexrgb(GAP_C))
        return im

class StatusBoard(Chart0):
    """Posted weight limits on the two ice crossings, December 2026 (GNWT DriveNWT), against a loaded freight truck."""
    credit = "Source: GNWT DriveNWT road map, read 17 and 21 Dec 2026 · freight weight: trucking company, to CBC (2017)"
    ROWSB = (("9 DEC", None, 5000), ("17 DEC", 45000, 10000), ("21 DEC", 45000, 10000))
    def __init__(self, times, t_freight=0.8, t_foot=None, lt=None): self.times, self.t_freight, self.t_foot, self.lt = times, t_freight, t_foot, lt
    def frame(self, t, dur):
        im = navy_bg().copy(); d = ImageDraw.Draw(im, "RGBA")
        self.axes_title(d, "ICE CROSSING WEIGHT LIMITS, DECEMBER 2026", "Posted maximum weight, kilograms", y=90)
        X0, X1 = 520, 1560; vmax = 48000
        xm = lambda v: X0 + v / vmax * (X1 - X0)
        d.line((X0, 290, X0, 900), fill=AXIS, width=3)
        for v in (0, 10000, 20000, 30000, 40000):
            d.text((xm(v), 930), f"{v:,}", font=font(MED, 26), fill=AXIS, anchor="mm"); d.line((xm(v), 290, xm(v), 900), fill=GRID, width=2)
        for i, ((date, peel, mack), t0) in enumerate(zip(self.ROWSB, self.times)):
            if t < t0: continue
            a = fade(t, t0, 0.4); y = 380 + i*190; A = int(255*a); p = ease((t - t0 - 0.15) / 0.8)
            ov, od = self.layer()
            od.text((X0 - 250, y), date, font=font(BLACK, 56), fill=hexrgb(CREAM, A), anchor="lm")
            for k, (nm, v, col) in enumerate((("Peel", peel, TEAL), ("Mackenzie", mack, AMBER))):
                yy = y - 36 + k*72
                if v is None:
                    od.text((X0 + 20, yy), "Peel: not in our records for this date", font=font(MED, 28), fill=hexrgb(DIM, A), anchor="lm"); continue
                od.rounded_rectangle((X0, yy - 24, max(X0 + 8, X0 + (xm(v) - X0)*p), yy + 24), radius=7, fill=hexrgb(col, A))
                if p > 0.9: od.text((xm(v) + 18, yy), f"{nm}: {v:,} kg", font=font(BLACK, 38), fill=hexrgb(col, A), anchor="lm")
            im.paste(ov, (0, 0), ov)
        if t >= self.t_freight:
            x = xm(40000); p = ease((t - self.t_freight) / 0.6)
            dashed(d, [(x, 280), (x, 280 + 620*p)], hexrgb(RED), 5, dash=16, gap=10)
            tile = cached("sb_fr", lambda: boxed("Loaded freight truck: about 40,000 kg", font(BOLD, 32), RED))
            paste(im, tile, (x - tile.width + 60, 280 - tile.height - 6), fade(t, self.t_freight + 0.2))
        if self.t_foot is not None and t >= self.t_foot:
            tile = cached("sb_foot", lambda: boxed("44 days after the Mackenzie ferry stopped: freight can cross the Peel, not the Mackenzie", font(BOLD, 36), CREAM))
            paste(im, tile, (W/2 - tile.width/2, 975), fade(t, self.t_foot))
        return im

class TitleCard(Visual):
    credit = None
    def __init__(self, bg="photo:icecross"): self.bg = bg
    def frame(self, t, dur):
        im = camera(card_bg(self.bg), t, dur, 1.0, 1.06, fast=True)
        im = Image.blend(im, Image.new("RGB", (W, H), "#070E18"), 0.25)
        a = cached("ttl_a", lambda: text_tile("THE ROAD WITH", font(BLACK, 120), CREAM, tracking=6, shadow=True))
        b = cached("ttl_b", lambda: text_tile("TWO GAPS", font(BLACK, 230), AMBER, tracking=8, shadow=True))
        c = cached("ttl_c", lambda: text_tile("TRUE WEST CANADA", font(SEMI, 36), TEAL, tracking=8))
        paste(im, a, (W/2 - a.width/2, 300), fade(t, 0.3, 0.6)); paste(im, b, (W/2 - b.width/2, 430), fade(t, 0.8, 0.6))
        paste(im, c, (W/2 - c.width/2, 760), fade(t, 1.6, 0.6))
        return im

class EndCard(Visual):
    credit = None
    def __init__(self, t_sub, lt=None): self.t_sub = t_sub; self.lt = None
    def frame(self, t, dur):
        im = camera(card_bg("wide"), t, dur, 1.0, 1.05, fast=True)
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
            od.text((180 + 432, 380 + 262), "Strongest El Niño on record:", font=font(BOLD, 40), fill=(243, 239, 230, int(255*a)), anchor="mm")
            od.text((180 + 432, 380 + 314), "the North's warm winter", font=font(BOLD, 40), fill=(243, 239, 230, int(255*a)), anchor="mm")
            cx, cy = 1440, 623
            od.ellipse((cx - 170, cy - 170, cx + 170, cy + 170), outline=(231, 169, 58, int(200*a)), width=4, fill=(8, 14, 24, int(150*a)))
            od.text((cx, cy), "SUBSCRIBE", font=font(BLACK, 40), fill=(243, 239, 230, int(255*a)), anchor="mm")
            im.paste(ov, (0, 0), ov)
        t3 = cached("endc", lambda: text_tile("Driven the Dempster? Tell us in the comments what the crossings were like.", font(MED, 34), "#C9D3DC"))
        paste(im, t3, (W/2 - t3.width/2, 950), fade(t, self.t_sub + 2.0))
        return im

# ---------------------------------------------------------------- photo registry
V1 = "/home/user/Youtube-Channel-3/research/videos/03_ice_road/video/photos/"
PHOTO = {
 "icecross":  {"file": V1 + "wm_Dempster_Highway_ice_road_crossing_at_Tsiigehtchic.jpg", "credit": "The Dempster's ice crossing at Tsiigehtchic, February 2025 · OhanaUnited, CC BY-SA 4.0"},
 "mackcross": {"file": V1 + "wm_Ice_road_across_the_Mackenzie__at_Tsiigehtchic__Northwest_Te.jpg", "credit": "Ice road across the Mackenzie River at Tsiigehtchic, NWT · Ian Mackenzie, CC BY 2.0"},
 "nwtice":    {"file": V1 + "wm_NWT_Ice_Road__Unsplash_.jpg", "credit": "Ice on a Northwest Territories ice road, April 2017 (a different road) · Shannon McInnes (CC0)"},
 "truck":     {"file": V1 + "wm_Truck_shot_Ice_Road.jpg", "credit": "A truck on a different NWT ice road, at night, March 2013 · MJ Preston, CC BY-SA 3.0"},
 "mackd":     {"file": V1 + "wm_Mackenzie_River_ice_road__d.jpg", "credit": "Ice road sign for Aklavik and Tuktoyaktuk, Mackenzie River, April 2008 · Ian Mackenzie, CC BY 2.0"},
 "tukpano":   {"file": V1 + "wm_Tuktoyaktuk_Panorama.jpg", "credit": "Tuktoyaktuk, March 2010 · Dlogic, CC BY 3.0"},
 "stroll":    {"file": V1 + "wm_Taking_a_stroll_on_the_ice_road__it_really_is_ice_.jpg", "credit": "Walking on an ice road, Northwest Territories · US Mission Canada, CC BY 2.0"},
}
if os.path.exists(REPO + "/photos.json"):
    for _k, _v in json.load(open(REPO + "/photos.json")).items():
        PHOTO[_k] = {"file": _v["file"], "credit": _v["credit"]}
def PH(key, **kw):
    kw.setdefault("credit", PHOTO[key]["credit"]); return Photo(key, **kw)
