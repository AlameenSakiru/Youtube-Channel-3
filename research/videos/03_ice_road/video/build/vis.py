# Visual building blocks: every visual has frame(t, dur) -> RGB Image (W x H)
import math, random, re, json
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
    widths = [d.textlength(l, font=fnt) + tracking*max(0, len(l)-1) for l in lines]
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
            src = Image.open(PHOTOS + "/" + PHOTO[self.key]["file"]).convert("RGB")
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
class Map(Visual):
    """layers: list of dicts {kind, ...}. Static layers are baked; layers with 't' animate."""
    def __init__(self, name, style="light", z=(1.0, 1.06), c0=(.5, .5), c1=(.5, .5), layers=(), lt=None, credit=None, note=None):
        self.name, self.style, self.z, self.c0, self.c1 = name, style, z, c0, c1
        self.layers = list(layers); self.lt = lt; self.note = note
        self.credit = credit or "Map: True West Canada · coastline & lakes: GSHHG via Basemap" + (f" · {note}" if note else "")
    def base(self):
        return cached(("map", self.name, self.style), lambda: Image.open(f"{ASSETS}/map_{self.name}_{self.style}.png").convert("RGB"))
    def baked(self):
        key = ("mapb", id(self))
        def mk():
            im = self.base().copy(); d = ImageDraw.Draw(im)
            for L in self.layers:
                if L.get("t") is None: self.draw_layer(d, im, L, 1.0)
            return im
        return cached(key, mk)
    def draw_layer(self, d, im, L, p):
        k = L["kind"]; S = 1.5  # plate px per screen px
        dark = self.style == "dark"
        if k in ("route", "corridor", "hwy4"):
            pts = {"route": ROUTE, "corridor": CORRIDOR}.get(k)
            if k == "hwy4": pts = [(62.4536, -114.37), (62.53, -114.27), (62.57, -114.05), (62.55, -113.75), (62.56, -113.55), (62.55389, -113.35)]
            P = smooth([topx(self.name, a, b) for a, b in pts], 400)
            n = max(2, int(len(P)*p*L.get("upto", 1.0)))
            P = P[:n]
            if k == "corridor":
                for i in range(0, len(P)-1, 6):
                    d.line(P[i:i+4], fill=hexrgb("#FFFFFF" if dark else NAVY), width=int(9*L.get("w", 1)), joint="curve")
            else:
                col = L.get("color", AMBER)
                op = L.get("ghost", 1.0)
                if op < 1:
                    col = tuple(int(a*op + b*(1-op)) for a, b in zip(hexrgb(col)[:3], hexrgb(LAND if not dark else NAVY)[:3]))
                d.line(P, fill=hexrgb(NAVY if not dark else "#0B1522") if op >= 1 else col, width=int(16*L.get("w", 1)), joint="curve")
                d.line(P, fill=col, width=int(9*L.get("w", 1)), joint="curve")
        elif k == "pin":
            x, y = topx(self.name, *PLACES[L["place"]]); a = p
            r = 13*L.get("size", 1)
            col = L.get("color", AMBER)
            d.ellipse((x-r-5, y-r-5, x+r+5, y+r+5), fill=hexrgb(NAVY if not dark else CREAM))
            d.ellipse((x-r, y-r, x+r, y+r), fill=hexrgb(col))
            if L.get("label", True):
                txt = L.get("text", L["place"]); f = font(SEMI if not L.get("big") else BOLD, int((48 if L.get("big") else 40)*L.get("fs", 1)))
                dx, dy = L.get("dx", -26 if (L["place"] == "Yellowknife" and self.name == "region") else 26), L.get("dy", -26)
                anc = "ls" if dx >= 0 else "rs"
                d.text((x+dx, y-dy*-1 if False else y+dy+14), txt, font=f, fill=hexrgb(CREAM if dark else NAVY), anchor=anc,
                       stroke_width=7, stroke_fill=hexrgb("#0B1522" if dark else LAND))
        elif k == "label":
            x, y = topx(self.name, L["lat"], L["lon"]); f = font(L.get("font", MED), L.get("size", 40))
            d.text((x, y), L["text"], font=f, fill=hexrgb(L.get("color", "#40607A" if not dark else "#8FB3C9")), anchor="mm",
                   stroke_width=L.get("stroke", 0), stroke_fill=hexrgb(LAND if not dark else NAVY))
        elif k == "arrow":
            A = topx(self.name, *L["a"]); B = topx(self.name, *L["b"]); C = L.get("bend", 0.15)
            mx, my = (A[0]+B[0])/2, (A[1]+B[1])/2; nx, ny = -(B[1]-A[1]), (B[0]-A[0])
            ctrl = (mx + nx*C, my + ny*C)
            pts = [((1-s)**2*A[0] + 2*(1-s)*s*ctrl[0] + s*s*B[0], (1-s)**2*A[1] + 2*(1-s)*s*ctrl[1] + s*s*B[1]) for s in [i/60 for i in range(61)]]
            n = max(2, int(len(pts)*p)); pts = pts[:n]
            col = hexrgb(L.get("color", TEAL))
            d.line(pts, fill=col, width=14, joint="curve")
            if p >= 0.98:
                (x1, y1), (x2, y2) = pts[-4], pts[-1]; ang = math.atan2(y2-y1, x2-x1)
                hl = 46
                d.polygon([(x2+math.cos(ang)*14, y2+math.sin(ang)*14), (x2 - hl*math.cos(ang-0.5), y2 - hl*math.sin(ang-0.5)),
                           (x2 - hl*math.cos(ang+0.5), y2 - hl*math.sin(ang+0.5))], fill=col)
            if L.get("text") and p > 0.6:
                tx, ty = pts[len(pts)//2]
                d.text((tx + L.get("tdx", 30), ty + L.get("tdy", 0)), L["text"], font=font(SEMI, 38), fill=col, anchor=L.get("anchor", "lm"),
                       stroke_width=7, stroke_fill=hexrgb(LAND if not dark else NAVY))
        elif k == "box":
            (a1, o1), (a2, o2) = L["sw"], L["ne"]
            pts = [topx(self.name, a1, o1), topx(self.name, a1, o2), topx(self.name, a2, o2), topx(self.name, a2, o1)]
            d.polygon(pts, outline=hexrgb(AMBER), width=8)
        elif k == "dots":
            self.draw_dots(d, L, p)
    def draw_dots(self, d, L, p):
        # illustrative caribou dots drifting toward the route, stalling beside it
        rnd = random.Random(7)
        P = smooth([topx(self.name, a, b) for a, b in ROUTE], 400)
        sel = P[120:330]
        for i in range(70):
            q = sel[rnd.randrange(len(sel))]
            off = rnd.uniform(140, 520); ang = rnd.uniform(-0.5, 0.5)
            sx, sy = q[0] + off*math.cos(ang), q[1] - off*0.25 + rnd.uniform(-60, 60)
            stop = rnd.uniform(26, 60)
            dist = off - stop
            prog = min(1.0, p*rnd.uniform(0.8, 1.25))
            x = sx - dist*prog*math.cos(ang); y = sy + (q[1]-sy)*prog*0.9
            drift = max(0.0, p - 0.7)*rnd.uniform(-90, 90)
            y += drift
            r = 7
            d.ellipse((x-r, y-r, x+r, y+r), fill=hexrgb(CREAM if self.style == "dark" else NAVY))
    def frame(self, t, dur):
        anim = [L for L in self.layers if L.get("t") is not None]
        if not anim:
            return camera(self.baked(), t, dur, self.z[0], self.z[1], self.c0, self.c1)
        im = self.baked().copy(); d = ImageDraw.Draw(im)
        for L in anim:
            p = ease((t - L["t"]) / L.get("d", 2.5)) if L.get("d", 2.5) > 0 else float(t >= L["t"])
            if L.get("kind") == "dots": p = max(0.0, min(1.0, (t - L["t"])/L.get("d", 6)))
            if p > 0: self.draw_layer(d, im, L, p)
        return camera(im, t, dur, self.z[0], self.z[1], self.c0, self.c1)

# ---------------------------------------------------------------- card backgrounds
def card_bg(kind="region"):
    def mk():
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
    bgkind = "region"
    def __init__(self, lt=None, bg="region", z=(1.04, 1.0), c0=(.48, .52), c1=(.52, .48)):
        self.lt = lt; self.bgkind = bg; self.z = z; self.c0, self.c1 = c0, c1; self.els = []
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

def CARD(title, kicker=None, sub=None, lt=None, bg="region", tsize=96, title_color=CREAM, at=(0.2, 0.45, 1.0), maxw=1500):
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

def BIG(num, caption=None, kicker=None, lt=None, bg="region", color=AMBER, size=230, at=(0.15, 0.3, 0.8), sub2=None):
    c = Card(lt=lt, bg=bg)
    if kicker: c.add(uid(), lambda: text_tile(kicker.upper(), font(SEMI, 34), TEAL, tracking=4), W/2, H/2 - 190, at[0])
    c.add(uid(), lambda: text_tile(num, font(BLACK, size), color), W/2, H/2 - 30, at[1])
    if caption: c.add(uid(), lambda: text_tile(caption, font(SEMI, 46), CREAM, maxw=1400), W/2, H/2 + 135, at[2])
    if sub2: c.add(uid(), lambda: text_tile(sub2, font(MED, 34), "#AFC0CD", maxw=1400), W/2, H/2 + 215, at[2] + 0.6)
    return c

def QUOTE(text, who, role=None, lt=None, bg="region", size=60, at=0.25, credit=None):
    c = Card(lt=lt, bg=bg); c.credit = credit
    qt = lambda: text_tile("“" + text + "”", font(BOLD, size), CREAM, maxw=1420, align="center", spacing=1.22)
    h = cached(("tile", "q" + text), qt).height
    c.add(uid(), lambda: text_tile("“", font(BLACK, 200), AMBER), W/2, H/2 - h/2 - 70, at)
    c.add("q" + text, qt, W/2, H/2 + 10, at + 0.15)
    who_t = "— " + who
    c.add(uid(), lambda: text_tile(who_t, font(SEMI, 38), TEAL, maxw=1400), W/2, H/2 + h/2 + 60, at + 0.9)
    if role: c.add(uid(), lambda: text_tile(role, font(MED, 32), "#AFC0CD", maxw=1400), W/2, H/2 + h/2 + 112, at + 1.1)
    return c

def STATS(title, items, kicker=None, lt=None, bg="region", times=None, foot=None):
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

def LIST(title, items, kicker=None, lt=None, bg="region", times=None, size=50):
    c = Card(lt=lt, bg=bg)
    if kicker: c.add(uid(), lambda: text_tile(kicker.upper(), font(SEMI, 34), TEAL, tracking=4), 230, 250, 0.1, anchor="lm")
    c.add(uid(), lambda: text_tile(title, font(BLACK, 80), CREAM, maxw=1500, align="left"), 222, 330, 0.25, anchor="lm")
    for i, it in enumerate(items):
        t0 = times[i] if times else 0.8 + i*0.7
        y = 470 + i*(size*1.9)
        c.add(uid(), lambda: text_tile("■", font(BLACK, 34), AMBER), 236, y, t0, anchor="lm")
        c.add(uid(), (lambda s=it: text_tile(s, font(SEMI, size), CREAM, maxw=1400, align="left")), 280, y, t0, anchor="lm")
    return c

def COMPARE(left, right, title=None, foot=None, lt=None, times=(0.5, 2.0)):
    c = Card(lt=lt)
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
        im = card_bg("region").resize((W, H), Image.LANCZOS)
        return Image.blend(im, Image.new("RGB", (W, H), NAVY), 0.55)
    return cached("navybg", mk)

class Chart(Visual):
    """Bathurst caribou, GNWT survey series."""
    DATA = [(1986, 470000, "mid-1980s"), (2003, 186000, "2003"), (2006, 128000, None), (2009, 32000, "2009"), (2012, 35000, None),
            (2015, 20000, "2015"), (2018, 8200, None), (2021, 6240, None), (2022, 6851, "2022"), (2025, 3609, "2025")]
    credit = "Data: Government of the Northwest Territories, Bathurst herd surveys"
    def __init__(self, times, pct_t, lt=None):
        self.times = times; self.pct_t = pct_t; self.lt = lt   # times: list of reveal times aligned to DATA
    def frame(self, t, dur):
        im = navy_bg().copy(); d = ImageDraw.Draw(im)
        X0, X1, Y0, Y1 = 250, 1720, 900, 330
        xm = lambda yr: X0 + (yr-1984)/(2026-1984)*(X1-X0)
        ym = lambda v: Y0 - v/500000*(Y0-Y1)
        d.text((X0-10, 120), "BATHURST CARIBOU HERD", font=font(BLACK, 54), fill=CREAM)
        d.text((X0-8, 190), "Estimated number of caribou, government surveys", font=font(MED, 30), fill="#AFC0CD")
        for v in (0, 100000, 200000, 300000, 400000, 500000):
            y = ym(v); d.line((X0, y, X1, y), fill=(255, 255, 255, 30) if False else "#24405E", width=2)
            d.text((X0-20, y), f"{v//1000}k" if v else "0", font=font(MED, 28), fill="#8FA6B8", anchor="rm")
        for yr in (1985, 1995, 2005, 2015, 2025):
            d.text((xm(yr), Y0+38), str(yr), font=font(MED, 28), fill="#8FA6B8", anchor="mm")
        pts = []
        for (yr, v, lab), tt in zip(self.DATA, self.times):
            if t < tt: break
            pts.append((xm(yr), ym(v), v, lab, tt))
        # line
        for i in range(1, len(pts)):
            a = pts[i-1]; b = pts[i]; p = ease((t - b[4])/0.6)
            ex, ey = a[0] + (b[0]-a[0])*p, a[1] + (b[1]-a[1])*p
            d.line((a[0], a[1], ex, ey), fill=AMBER, width=8)
        for i, (x, y, v, lab, tt) in enumerate(pts):
            if i > 0 and t < tt + 0.6: continue
            d.ellipse((x-11, y-11, x+11, y+11), fill=AMBER, outline=NAVY, width=3)
            if lab:
                txt = f"{v:,}" if v != 470000 else "~470,000"
                last = (i == len(pts)-1)
                f = font(BLACK if last else SEMI, 44 if last else 34)
                ly = y - 34 if v > 100000 else y - 40 - (0 if i % 2 else 42)
                d.text((x, ly), txt, font=f, fill=CREAM, anchor="ms", stroke_width=5, stroke_fill=NAVY)
                d.text((x, ly + 2 + (f.size)), "", font=f)
        if t >= self.pct_t:
            a = fade(t, self.pct_t, 0.5)
            tile = cached("pct99", lambda: text_tile("−99%", font(BLACK, 200), AMBER))
            paste(im, tile, (1150, 380), a)
            t2 = cached("pct99s", lambda: text_tile("since the mid-1980s", font(SEMI, 40), CREAM))
            paste(im, t2, (1150 + tile.width/2 - t2.width/2, 620), a)
        return im

class Loads(Visual):
    credit = "Source: Tibbitt to Contwoyto Winter Road Joint Venture; GNWT"
    def __init__(self, t2): self.t2 = t2; self.lt = None
    def frame(self, t, dur):
        im = navy_bg().copy(); d = ImageDraw.Draw(im)
        d.text((W/2, 170), "LOADS NORTH ON THE ICE ROAD", font=font(BLACK, 62), fill=CREAM, anchor="mm")
        base = 860; maxh = 520
        for i, (lab, v, t0, txt) in enumerate([("2007", 10922, 0.4, "10,922"), ("2026", 3200, self.t2, "~3,200")]):
            x = W/2 - 330 + i*660; p = ease((t-t0)/1.2)
            if p <= 0: continue
            h = maxh*v/10922*p
            d.rounded_rectangle((x-150, base-h, x+150, base), radius=10, fill=AMBER if i == 0 else TEAL)
            d.text((x, base+50), lab, font=font(BLACK, 56), fill=CREAM, anchor="mm")
            if p > 0.95: d.text((x, base-h-50), txt, font=font(BLACK, 76), fill=CREAM, anchor="mm")
        if t > self.t2 + 1.6:
            a = fade(t, self.t2+1.6); tile = cached("lt3", lambda: text_tile("less than a third of the record", font(SEMI, 40), "#C9D3DC"))
            paste(im, tile, (W/2 + 330 - tile.width/2, 950), a)
        return im

class Ice(Visual):
    """Cross-section of lake ice; stages appear at given times."""
    credit = "Illustration · figures: Tibbitt to Contwoyto Winter Road Joint Venture"
    def __init__(self, stage_times, lt=None): self.st = stage_times; self.lt = lt
    def frame(self, t, dur):
        im = navy_bg().copy(); d = ImageDraw.Draw(im, "RGBA")
        s = sum(1 for x in self.st if t >= x)  # stage count
        top = 430
        d.rectangle((0, 300, W, top), fill=(30, 52, 78, 255))  # air
        # ice thickness grows with stage
        thick = {0: 120, 1: 150, 2: 210, 3: 300}.get(min(s, 3), 300)
        if s >= 1: thick = 120 + (210-120)*ease((t - self.st[0])/4.0)
        if s >= 3: thick = 210 + 90*ease((t - self.st[2])/2.0)
        d.rectangle((0, top, W, top+thick), fill=(205, 228, 238, 255))
        d.rectangle((0, top+thick, W, 1000), fill=(22, 50, 80, 255))
        d.text((60, top+thick+40), "LAKE WATER", font=font(SEMI, 34), fill="#7FA7C0")
        d.text((60, top+18), "ICE", font=font(SEMI, 34), fill=NAVY)
        # snow blanket stage 0, scraped in stage 1
        snow_a = 1.0 if s == 0 else max(0.0, 1 - (t - self.st[0])/1.2)
        if snow_a > 0:
            d.rectangle((0, top-70, W*(1 if s == 0 else 1), top), fill=(250, 252, 255, int(255*snow_a)))
            d.text((60, top-55), "SNOW = INSULATION", font=font(BLACK, 38), fill=(15, 28, 46, int(255*snow_a)))
        if s >= 1:
            a = fade(t, self.st[0] + 1.0)
            tile = cached("ice1", lambda: text_tile("Clear the snow → the cold gets in → the ice grows faster", font(SEMI, 40), CREAM))
            paste(im, tile, (W/2 - tile.width/2, 200), a if s < 2 else max(0, 1-ease((t-self.st[1])/0.4)))
        if s >= 2:
            # radar vehicle on top + scan
            a = fade(t, self.st[1]); x = 300 + ((t - self.st[1])*140) % (W-500)
            d.rounded_rectangle((x-90, top-70, x+90, top-10), radius=12, fill=(231, 169, 58, int(255*a)))
            d.rounded_rectangle((x-150, top-40, x-100, top-12), radius=6, fill=(110, 195, 201, int(255*a)))
            for k in range(5):
                yy = top + 10 + k*thick/5
                d.arc((x-160-k*14, yy-20, x-90+k*14, yy+20), 20, 160, fill=(110, 195, 201, int(200*a)), width=3)
            tile = cached("ice2", lambda: text_tile("Ground-penetrating radar measures the ice", font(SEMI, 40), CREAM))
            paste(im, tile, (W/2 - tile.width/2, 200), a if s < 3 else max(0, 1-ease((t-self.st[2])/0.4)))
        if s >= 3:
            a = fade(t, self.st[2])
            for k, (cm, lab) in enumerate([(74, "74 cm (29 in): road can open"), (100, "100 cm (39 in): full-weight loads")]):
                yy = top + 300*cm/100; aa = fade(t, self.st[2] + 0.4 + k*1.8)
                if aa <= 0: continue
                d.line((W-820, yy, W-80, yy), fill=(231, 169, 58, int(255*aa)), width=6)
                f = font(BLACK, 38); tw = d.textlength(lab, font=f)
                bx0 = W-820; by1 = yy - 10
                ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
                od.rounded_rectangle((bx0, by1-58, bx0+tw+40, by1), radius=8, fill=(15, 28, 46, int(235*aa)))
                od.text((bx0+20, by1-29), lab, font=f, fill=(243, 239, 230, int(255*aa)), anchor="lm")
                im.paste(ov, (0, 0), ov); d = ImageDraw.Draw(im, "RGBA")
        return im

class Convoy(Visual):
    credit = "Illustration · figures: Tibbitt to Contwoyto Winter Road Joint Venture"
    def __init__(self, lt=None): self.lt = lt
    def frame(self, t, dur):
        im = navy_bg().copy(); d = ImageDraw.Draw(im)
        d.rectangle((0, 520, W, 700), fill="#CFE3EC")
        for x in range(0, W, 120): d.line((x+((t*60) % 120)*0, 610, x+60, 610), fill="#A9C6D3", width=4)
        speed = 150
        for g in range(4):
            for k in range(4):
                x = -300 + (t*speed) - g*1100 - k*170
                if -200 < x < W+200:
                    y = 585 if g % 2 == 0 else 585
                    d.rounded_rectangle((x, y, x+120, y+50), radius=8, fill=AMBER)
                    d.rounded_rectangle((x+120, y+8, x+155, y+50), radius=6, fill="#F3EFE6")
        d.text((W/2, 300), "CONVOYS OF 4", font=font(BLACK, 110), fill=CREAM, anchor="mm")
        d.text((W/2, 400), "dispatched every 20 minutes", font=font(SEMI, 48), fill=TEAL, anchor="mm")
        d.text((W/2, 820), "Loaded trucks: around 25 km/h on the ice", font=font(SEMI, 46), fill=CREAM, anchor="mm")
        return im

class Year2026(Visual):
    credit = "Sources: Rio Tinto/Diavik via CBC & CKLB; GNWT; CBC; TCWR Joint Venture"
    EV = [(3.0, "26 MAR", "Diavik: final day of production"), (6.5, "14 JUL", "Ekati placed in receivership"),
          (8.5, "SEP", "Gahcho Kué: closure moved up to 2028"), (8.55, "16 SEP", "Ice road: no 2027 season")]
    def __init__(self, times, lt=None): self.times = times; self.lt = lt
    def frame(self, t, dur):
        im = navy_bg().copy(); d = ImageDraw.Draw(im)
        d.text((W/2, 170), "2026: THE YEAR IT RAN OUT", font=font(BLACK, 70), fill=CREAM, anchor="mm")
        X0, X1, Y = 200, 1720, 540
        d.line((X0, Y, X1, Y), fill="#4A6A88", width=6)
        for m, lab in enumerate("JFMAMJJASOND"):
            x = X0 + (m+0.5)/12*(X1-X0); d.text((x, Y+44), lab, font=font(SEMI, 30), fill="#8FA6B8", anchor="mm")
        # layout: (month position, side, stem length)
        LAY = [(2.5, "up", 110), (6.0, "down", 110), (8.0, "up", 110), (8.5, "down", 300)]
        for i, ((mo, date, txt), tt) in enumerate(zip(self.EV, self.times)):
            if tt is None or t < tt: continue
            a = fade(t, tt); pos, side, ln = LAY[i]
            x = X0 + pos/12*(X1-X0)
            col = (231, 169, 58) if i != 3 else (110, 195, 201)
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
            od.ellipse((x-16, Y-16, x+16, Y+16), fill=col + (int(255*a),))
            if side == "up":
                yy = Y - ln
                od.line((x, Y, x, yy), fill=col + (int(255*a),), width=3)
                od.text((x, yy - 14), txt, font=font(SEMI, 32), fill=(201, 211, 220, int(255*a)), anchor="ms")
                od.text((x, yy - 62), date, font=font(BLACK, 46), fill=(243, 239, 230, int(255*a)), anchor="ms")
            else:
                yy = Y + ln
                od.line((x, Y, x, yy), fill=col + (int(255*a),), width=3)
                od.text((x, yy + 12), date, font=font(BLACK, 46), fill=(243, 239, 230, int(255*a)), anchor="mt")
                od.text((x, yy + 70), txt, font=font(SEMI, 32), fill=(201, 211, 220, int(255*a)), anchor="mt")
            im.paste(ov, (0, 0), ov)
        return im

class Storm(Visual):
    credit = "Source: North Slave Métis Alliance via Mongabay"
    def __init__(self, times, lt=None): self.times = times; self.lt = lt
    def frame(self, t, dur):
        im = navy_bg().copy()
        steps = [("STORM CLOSES THE ROAD", AMBER), ("24 HOURS OF ZERO DISTURBANCE", CREAM), ("CARIBOU START TO MOVE", TEAL)]
        for i, ((txt, col), tt) in enumerate(zip(steps, self.times)):
            a = fade(t, tt)
            if a <= 0: continue
            tile = cached(("storm", i), lambda txt=txt, col=col: text_tile(txt, font(BLACK, 70), col))
            paste(im, tile, (W/2 - tile.width/2, 260 + i*210 - tile.height/2 + 20*(1-a)), a)
            if i < 2 and t > self.times[i+1] - 0.2:
                d = ImageDraw.Draw(im); d.text((W/2, 260 + i*210 + 105), "↓", font=font(BLACK, 60), fill="#4A6A88", anchor="mm")
        return im

class EndCard(Visual):
    credit = None
    def __init__(self, t_sub): self.t_sub = t_sub; self.lt = None
    def frame(self, t, dur):
        im = camera(card_bg("north"), t, dur, 1.0, 1.05, fast=True)
        im = Image.blend(im, Image.new("RGB", (W, H), NAVY), 0.25)
        a = fade(t, 0.3)
        tile = cached("endt", lambda: text_tile("TRUE WEST CANADA", font(BLACK, 130), CREAM, tracking=6))
        paste(im, tile, (W/2 - tile.width/2, 360), a)
        t2 = cached("ends", lambda: text_tile("Stories from Western Canada and the North", font(SEMI, 46), TEAL))
        paste(im, t2, (W/2 - t2.width/2, 540), fade(t, 0.9))
        if t > self.t_sub:
            b = fade(t, self.t_sub)
            bt = cached("endb", lambda: text_tile("  SUBSCRIBE  ", font(BLACK, 54), NAVY))
            box = Image.new("RGBA", (bt.width + 40, bt.height + 30), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
            bd.rounded_rectangle((0, 0, box.width-1, box.height-1), radius=18, fill=hexrgb(AMBER)); box.paste(bt, (20, 15), bt)
            paste(im, box, (W/2 - box.width/2, 690), b)
            t3 = cached("endc", lambda: text_tile("Live up north? Tell us what this winter looks like without the road.", font(MED, 38), "#C9D3DC"))
            paste(im, t3, (W/2 - t3.width/2, 860), fade(t, self.t_sub + 2.5))
        return im

# ---------------------------------------------------------------- photo registry
PHOTO = {
 "herd":    {"file": "nps_gaar-caribou-jared-hughey-2016.jpg", "credit": "Caribou, Western Arctic herd, Alaska (illustrative) · NPS / Jared Hughey"},
 "run":     {"file": "nps_2013-cover-photo.jpg", "credit": "Caribou in spring, Alaska (illustrative) · NPS / Kyle Joly"},
 "diavik":  {"file": "nasa_PIA21536.jpg", "credit": "Diavik mine, Lac de Gras, from NASA's Terra satellite (false colour) · NASA/METI/AIST/Japan Space Systems, U.S./Japan ASTER Science Team"},
 "lakes":   {"file": "nasa_PIA13963.jpg", "credit": "Lake country in Nunavut from NASA's Terra satellite (false colour) · NASA/GSFC/METI/ERSDAC/JAROS, U.S./Japan ASTER Science Team"},
 "delta":   {"file": "nasa_PIA10620.jpg", "credit": "Mackenzie River Delta, NWT, in summer, from NASA's Terra satellite · NASA/GSFC/METI/ERSDAC/JAROS, U.S./Japan ASTER Science Team"},
 "aurora":  {"file": "nasa_iss072e709711.jpg", "credit": "Aurora over Canada, from the International Space Station · NASA"},
 "aurora2": {"file": "nasa_iss073e0780439.jpg", "credit": "Aurora over Canada, from the International Space Station · NASA / Jonny Kim"},
 "dempster":{"file": "wm_Dempster_Highway_ice_road_crossing_at_Tsiigehtchic.jpg", "credit": "An ice road crossing at Tsiigehtchic, NWT (a different ice road) · OhanaUnited, CC BY-SA 4.0"},
 "nwtice":  {"file": "wm_NWT_Ice_Road__Unsplash_.jpg", "credit": "Ice on a Northwest Territories ice road · Shannon McInnes (CC0)"},
 "truck":   {"file": "wm_Truck_shot_Ice_Road.jpg", "credit": "A truck on an ice road at night, 2013 · MJ Preston, CC BY-SA 3.0"},
 "auroratrucks": {"file": "wm_Northern_lights_on_the_ice_road.jpg", "credit": "Northern lights over trucks on an ice road · SenileSlayer15, CC BY-SA 4.0"},
 "dispatch":{"file": "wm_Dispatch_point_Yellowknife.jpg", "credit": "Ice road dispatch point, Yellowknife, 2009 · Marke Clinger, CC BY 2.0"},
 "endroad": {"file": "wm_End_of_The_Road___Yellowknife__Canada__5325754204_.jpg", "credit": "End of the road, Ingraham Trail, near Yellowknife, in winter · TravelingOtter, CC BY-SA 2.0"},
 "trailend":{"file": "wm_IngrahamTrailEnd_DSC00733.jpg", "credit": "End of the Ingraham Trail (Highway 4), in summer · DrReload, CC BY-SA 4.0"},
 "mackcross":{"file": "wm_Ice_road_across_the_Mackenzie__at_Tsiigehtchic__Northwest_Te.jpg", "credit": "Ice road across the Mackenzie River at Tsiigehtchic, NWT (a different ice road) · Ian Mackenzie, CC BY 2.0"},
 "mackd":   {"file": "wm_Mackenzie_River_ice_road__d.jpg", "credit": "Ice road sign for Aklavik and Tuktoyaktuk, Mackenzie River, 2008 · Ian Mackenzie, CC BY 2.0"},
}
import json as _json
for _k, _v in _json.load(open(REPO + "/fws_photos.json")).items():
    PHOTO[_k] = {"file": _v["file"], "credit": _v["credit"]}
def PH(key, **kw):
    kw.setdefault("credit", PHOTO[key]["credit"]); return Photo(key, **kw)
