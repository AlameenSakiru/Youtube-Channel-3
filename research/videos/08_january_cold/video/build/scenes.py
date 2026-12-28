"""New scenes for the cold-start video. Each has frame(t, dur) -> 1920x1080 picture. Maps show real NOAA forecast data (data_fields.py)."""
import math, json, datetime as dt
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from base import *
import vis as V
from vis import (ease, out_back, fade, cached, paste, cover, camera, text_tile, T, put, boxed, line, poly, dot, rect, rgb, lut, bar_legend, Visual, Photo, Geo, TempMap, Ocean, Wind, Plot, PHOTO, caption, navy, header, alert, blur_bg, shade_bottom, shade_left, INK2, GRID, S_, SH_, _blend, _clip)
D = dt.date
DARK, SLATE = "#0A1524", "#1C2C42"
# chance of a cold week: warm = unlikely, pale = one in four, blue = even odds
CP = [(0, "#E2501E"), (.07, "#EC7430"), (.16, "#F5B470"), (.25, "#F3EBDD"), (.33, "#A5D3F2"), (.43, "#4BA6F0"), (.55, "#1C7CE6"), (.7, "#0F4FA8")]
# temperature against normal: neutral at 0, blue from 5 below
AP = [(-14, "#0F4FA8"), (-8, "#2384E8"), (-5, "#4BA6F0"), (-4.4, "#A5D3F2"), (-2, "#DDE6E6"), (0, "#F3EBDD"), (2.5, "#F5C48A"), (6, "#EC7430"), (10, "#D9461C"), (16, "#A92A14")]

def masks():
    """Canada, its provinces' borders and the two provinces, on the full-size 'canada' map."""
    def mk():
        f = A5 + "/m5.npz"
        if not os.path.exists(f):
            A = json.load(open(MP.NE + "ne_50m_admin_1_states_provinces_lakes.geojson"))["features"]; ca = [x for x in A if x["properties"].get("admin") == "Canada"]; two = [x for x in ca if x["properties"]["name"] in ("Alberta", "Saskatchewan")]; assert len(two) == 2
            K = [x for x in json.load(open(MP.NE + "ne_50m_lakes.geojson"))["features"] if (x["properties"].get("scalerank") or 9) <= 2]
            def m(fs, w=0):
                im = Image.new("L", (MP.MW, MP.MH), 0); d = ImageDraw.Draw(im); (MP.lines("canada", fs, d, 255, w) if w else MP.polys("canada", fs, d, 255)); return np.asarray(im)
            lk = m(K); np.savez_compressed(f, ca=np.where(lk > 0, 0, m(ca)), two=m(two), ln=m(ca, 7), ln2=m(two, 9), land=np.asarray(Image.open(ASSETS + "/canada_land.png")))
        z = np.load(f); return {k: z[k] for k in z.files}
    return cached("masks5", mk)
def compose(col, lines=.88):
    """Colours inside Canada, dark sea, slate neighbours, white borders."""
    M = masks(); a = np.empty((MP.MH, MP.MW, 3), np.uint8); a[:] = hexrgb(DARK)[:3]; a[M["land"] > 127] = hexrgb(SLATE)[:3]; k = (M["ca"].astype(np.float32) / 255)[..., None]; a = a * (1 - k) + col * k; g = (M["ln"].astype(np.float32) / 255 * lines)[..., None]; return Image.fromarray((a * (1 - g) + 255 * g).astype(np.uint8))
def chance_plate(tag):
    def mk():
        f = f"{A5}/plate_{tag}.png"
        if not os.path.exists(f): v = cv2.resize(np.load(f"{A5}/chance_{tag}_canada.npy").astype(np.float32), (MP.MW, MP.MH), interpolation=cv2.INTER_CUBIC); compose(lut(CP, 0, .7)[np.clip(v / .7 * 1023, 0, 1023).astype(np.int32)]).save(f)
        return Image.open(f).convert("RGB")
    return cached(("cplate", tag), mk)
def any_plate(tag):
    """Where at least two of the 31 runs have a cold week in the first ten days. tag None: the plain warm map."""
    def mk():
        f = f"{A5}/plate_any_{tag}.png"
        if not os.path.exists(f):
            v = np.zeros((MP.MH, MP.MW), np.float32) if tag is None else cv2.GaussianBlur(cv2.resize(np.load(f"{A5}/chance_{tag}_canada.npy").astype(np.float32) * 31, (MP.MW, MP.MH), interpolation=cv2.INTER_LINEAR), (0, 0), 9); n = noise5(); warm = lut([(0, "#F08A2E"), (1, "#D63F1A")], 0, 1)[(np.clip(n * 1.1 - .05, 0, 1) * 1023).astype(np.int32)].astype(np.float32); ice = ice5(); k = np.clip((v - 1.2) / .5, 0, 1)[..., None]; k = k * k * (3 - 2 * k); compose((warm * (1 - k) + ice * k)).save(f)
        return Image.open(f).convert("RGB")
    return cached(("aplate", tag), mk)
def noise5():
    def mk():
        r = np.random.default_rng(3); n = sum(cv2.resize(r.random((max(2, MP.MH // k), max(2, MP.MW // k))).astype(np.float32), (MP.MW, MP.MH), interpolation=cv2.INTER_CUBIC) * w for k, w in ((320, .5), (120, .3), (44, .2))); return np.clip((n - .2) / .6, 0, 1)
    return cached("noise5", mk)
def ice5():
    """The cracked-ice look of the thumbnail."""
    def mk():
        n = noise5(); Y, X = np.mgrid[0:MP.MH, 0:MP.MW].astype(np.float32); X, Y = X / 2, Y / 2; m = n * .6 + .2; v = np.abs(np.sin((X * .9 + Y * 1.3) / 46 + m * 9)) ** 9 * .55 + np.abs(np.sin((X * 1.2 - Y * .8) / 57 + m * 8)) ** 10 * .5
        c = lut([(0, "#1A80EC"), (1, "#BEEEFF")], 0, 1)[(np.clip((n - .1) * 1.1, 0, 1) * 1023).astype(np.int32)].astype(np.float32); return c + (255 - c) * np.clip(v, 0, .8)[..., None]
    return cached("ice5", mk)
class Map5(Geo):
    """A map with a moving camera over a finished plate (or a cross-fade between two)."""
    def __init__(self, plate_fn, cams, plate2=None, t_mix=(0, 1), melt=False, **kw):
        super().__init__("canada", cams, **kw); self.p1, self.p2, self.tm, self.melt = plate_fn, plate2, t_mix, melt
    def base(self, t, dur):
        im = self.p1().resize((W, H), Image.BICUBIC, box=self._b)
        if self.p2 is not None and t > self.tm[0]:
            q = min(1, (t - self.tm[0]) / self.tm[1]); im2 = self.p2().resize((W, H), Image.BICUBIC, box=self._b)
            if q >= 1: return im2
            if self.melt:
                n = cached("noise_s", lambda: Image.fromarray((noise5()[::4, ::4] * 255).astype(np.uint8))).resize((W, H), Image.BILINEAR, box=[v / 4 for v in self._b]); n = np.asarray(n, np.float32) / 255; m = np.clip((q * 1.35 - n) / .3, 0, 1)
            else: m = np.full((H, W), ease(q), np.float32)
            im = Image.composite(im2, im, Image.fromarray((m * 255).astype(np.uint8)))
        return im
def city_xy(g, c): return g.scr(*CITY[c])
def big_text(im, s, x, y, size, col, a, anchor="lm", hw=9): put(im, T(s, BLACK, size, col, halo="#04090F", hw=hw), x, y, a, anchor)

# ---------------------------------------------------------------- the opening
class Opening(Map5):
    """The cold patches melt off the map while the first ten days of January turn warm."""
    credit = "Blue: where at least two of NOAA’s 31 forecasts of Dec 24, 2026 had a cold week in January 1–10 · analysis: True West Canada · map: Natural Earth"
    def __init__(self, t_lost, **kw):
        super().__init__(lambda: any_plate("first24"), [(0, 60.5, -96, 6900), (6, 58.5, -99, 6100)], plate2=lambda: any_plate("first26"), t_mix=(max(.25, t_lost - .5), 1.15), melt=True, **kw); self.tl = t_lost
    def frame(self, t, dur):
        im = super().frame(t, dur); paste(im, shade_bottom(), (0, 0), .8)
        w = T("COLD START", BLACK, 170, ICE2, halo="#04090F", hw=11); put(im, w, 70, 150, 1, "lm"); p = ease((t - self.tl) / .35)
        if p > 0: a = np.asarray(im).copy(); line(a, [(66, 158), (66 + (w.width - 4) * p, 158)], "#04090F", 34); line(a, [(66, 158), (66 + (w.width - 4) * p, 158)], HOT, 22); im.paste(Image.fromarray(a))
        strip(im, t, self.tl - .15, None); return im
def strip(im, t, t_warm, t_flip, y=930):
    """January as 31 tiles: the first ten turn from cold to warm, the rest stay undecided."""
    a = np.asarray(im).copy(); x0, w = 92, 56
    for k in range(31):
        x = x0 + k * w
        if k < 10: p = ease((t - t_warm - k * .055) / .3); c = ICE if p < .5 else HOT; sq = abs(2 * p - 1) if 0 < p < 1 else 1
        else:
            p = 0 if t_flip is None else max(0, t - t_flip - (k - 10) * .03); sq = abs(math.cos(p * 5.2 + k * .5)) if t_flip is not None and p > 0 else 1; c = "#33465E" if t_flip is None or p <= 0 else (ICE if math.cos(p * 5.2 + k * .5) > 0 else HOT)
        rect(a, x + 2, y - 27 * max(.08, sq), x + w - 3, y + 27 * max(.08, sq), c, 1, r=8)
    im.paste(Image.fromarray(a))
    for k in range(31): put(im, T(str(k + 1), BLACK, 28, "#FFFFFF"), x0 + k * w + w / 2, y, 1)
    put(im, T("JANUARY", BLACK, 34, CREAM, tracking=6, halo="#04090F", hw=5), x0, y - 58, 1, "lm")
class CoinFlip(Visual):
    """Alberta and Saskatchewan turn over like a coin: warm on one side, ice on the other."""
    credit = "Drawing: True West Canada · map: Natural Earth (public domain)"
    def __init__(self, t_coin, t_names, dur_spin=4.2): self.tc, self.tn, self.ds = t_coin, t_names, dur_spin; self.box = (240, 300, 240 + 2560, 300 + 1440)
    def parts(self):
        def mk():
            M = masks(); b = self.box; S = (PL := (2304, 1296)); cr = lambda q: q[b[1]:b[3], b[0]:b[2]]; bg = Image.fromarray(np.asarray(any_plate(None))[b[1]:b[3], b[0]:b[2]]).resize(S, Image.LANCZOS); m = Image.fromarray(cr(M["two"])).resize(S, Image.LANCZOS); bx = m.getbbox(); bx = (bx[0] - 6, bx[1] - 6, bx[2] + 6, bx[3] + 6)
            hole = Image.new("RGB", S, "#06101E"); bg.paste(hole, (0, 0), m.point(lambda v: int(v * .78))); ln = Image.fromarray(cr(M["ln2"])).resize(S, Image.LANCZOS); n = noise5(); warm = lut([(0, "#FFB23C"), (1, "#E0531C")], 0, 1)[(np.clip(n, 0, 1) * 1023).astype(np.int32)]
            def side(c): im = Image.fromarray(np.clip(cr(c), 0, 255).astype(np.uint8)).resize(S, Image.LANCZOS); im.paste("#FFFFFF", (0, 0), ln.point(lambda v: int(v * .95))); im.putalpha(ImageChops.lighter(m, ln)); return im.crop(bx)
            return bg, side(warm.astype(np.float32)), side(ice5()), bx
        return cached("coinparts", mk)
    def frame(self, t, dur):
        bg, A, B, bx = self.parts(); im = bg.copy(); q = max(0, t - self.tc); th = 0 if q <= 0 else (3 * math.pi) * (1 - (1 - min(1, q / self.ds)) ** 2.1); c = math.cos(th); side = A if c >= 0 else B; k = max(.012, abs(c)); w = max(3, int(A.width * k)); lift = min(1, q / .4) * (1 - .75 * max(0, min(1, (q - self.ds + .5) / .5)))
        tile = side.resize((w, A.height), Image.BILINEAR); sh = Image.new("RGBA", tile.size, (0, 0, 0, 0)); sh.putalpha(tile.getchannel("A").point(lambda v: int(v * .55 * lift))); cx = (bx[0] + bx[2]) / 2
        if lift > 0: im.paste((2, 6, 12), (int(cx - w / 2 + 26 * lift), int(bx[1] + 34 * lift)), sh.getchannel("A").filter(ImageFilter.GaussianBlur(12)))
        if side is B:      # icy glow
            g = Image.new("L", (tile.width + 160, tile.height + 160), 0); g.paste(tile.getchannel("A"), (80, 80)); g = g.resize((g.width // 4, g.height // 4)).filter(ImageFilter.GaussianBlur(11)).resize(g.size, Image.BILINEAR).point(lambda v: int(v * .75)); im.paste("#7FD6FF", (int(cx - w / 2) - 80, bx[1] - 80 - int(18 * lift)), g)
        lit = .62 + .38 * abs(c); tl = tile if lit > .99 else Image.merge("RGBA", (*[ch.point(lambda v: int(v * lit)) for ch in tile.split()[:3]], tile.getchannel("A"))); im.paste(tl, (int(cx - w / 2), int(bx[1] - 18 * lift)), tl)
        im = camera(im, t, dur, 1.0, 1.10, (.48, .52), (.50, .56)); paste(im, shade_left(), (0, 0), .75 * fade(t, .1))
        big_text(im, "COIN", 70, 170, 190, "#FFFFFF", fade(t, self.tc - .1, .2)); big_text(im, "FLIP", 70, 350, 190, YEL, fade(t, self.tc + .12, .2)); a = fade(t, self.tn, .3); put(im, T("ALBERTA +\nSASKATCHEWAN", BLACK, 84, ICE2, align="left", spacing=1.02, halo="#04090F", hw=7), 70, 900, a, "lm"); put(im, T("and the northeast corner of B.C.", BOLD, 44, CREAM, halo="#04090F", hw=6), 74, 1022, fade(t, self.tn + .9, .3), "lm"); return im
class Wall(Visual):
    """All 31 forecasts as small maps: the coldest 7-day average so far in January 1-10. Six carry a cold week in one of our cities on 24 December, none on 26 December."""
    credit = "31 runs of NOAA’s GEFS model (public domain): 7-day average compared with normal, January 1–10, 2027 · dots: our 13 cities · analysis: True West Canada"
    CW, CH, GX, GY, X0, Y0 = 224, 145, 8, 8, 36, 140; CROP = (470, 130, 3570, 2130)
    def __init__(self, t_in, t_six, t_two, step=.045): self.ti, self.t6, self.t2, self.step = t_in, t_six, t_two, step
    def tiles(self, tag):
        def mk():
            v = np.load(f"{A5}/{tag}.npy").astype(np.float32); L = lut(AP, -14, 16); M = masks(); s = (self.CW, self.CH); C = self.CROP; cr = lambda q: q[C[1]:C[3], C[0]:C[2]]; ca = cv2.resize(cr(M["ca"]), s, interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255; land = cv2.resize(cr(M["land"]), s, interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255; ln = cv2.resize(cr(M["ln"]), s, interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255; base = rgb("#101F34") * (1 - land) + rgb("#1A2B42") * land; out = []
            for i in range(31):
                r = []
                for k in range(v.shape[1]): g = v[i, k]; z = MP.MW / g.shape[1]; f = cv2.warpAffine(g, np.array([[z / (C[2] - C[0]) * s[0], 0, -C[0] / (C[2] - C[0]) * s[0]], [0, z / (C[3] - C[1]) * s[1], -C[1] / (C[3] - C[1]) * s[1]]], np.float32), s, flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); c = L[np.clip((f + 14) / 30 * 1023, 0, 1023).astype(np.int32)]; a = base * (1 - ca) + c * ca; r.append((a * (1 - ln * .35) + 255 * ln * .35))
                out.append(np.stack(r).astype(np.uint8))
            return out, {int(k): c for k, c in json.load(open(f"{A5}/{tag}.json")).items()}
        return cached(("wall", tag), mk)
    def cell(self, i): c, r = i % 8, i // 8; return self.X0 + c * (self.CW + self.GX) + (0 if r < 3 else (self.CW + self.GX) / 2), self.Y0 + r * (self.CH + self.GY)
    def frame(self, t, dur):
        im = Image.fromarray(navy()); A, HA = self.tiles("small24"); B, HB = self.tiles("small26"); a = np.asarray(im).copy(); hl = ease((t - self.t6) / .4) * (1 - ease((t - self.t2 + .15) / .3)); lab = []
        for i in range(31):
            p = out_back((t - self.ti - i * self.step) / .35)
            if t < self.ti + i * self.step: continue
            f = (t - self.t2 - i * .018) / .4; S, hit = (A, HA) if f < .5 else (B, HB); sq = abs(1 - 2 * min(1, max(0, f))) if 0 < f < 1 else 1; q = (t * .9 + i * .37) % 6; q = q if q <= 3 else 6 - q; k = min(int(q), 2); u = q - k; c = cv2.addWeighted(S[i][k], 1 - u, S[i][k + 1], u, 0)
            x, y = self.cell(i); on = i in HA and f < .5; z = p * (1 + (.12 * hl if on else -.05 * hl)); w, h = max(2, int(self.CW * z)), max(2, int(self.CH * z * max(.04, sq))); c = cv2.resize(c, (w, h), interpolation=cv2.INTER_AREA if z < 1 else cv2.INTER_LINEAR)
            if hl > 0 and not on: c = (c * (1 - .55 * hl)).astype(np.uint8)
            cx, cy = int(x + self.CW / 2 - w / 2), int(y + self.CH / 2 - h / 2); lab.append((on, cx, cy, w, h, c, i))
        for on, cx, cy, w, h, c, i in sorted(lab, key=lambda q: q[0]):
            if on and hl > .02: b = int(6 * hl) + 1; cv2.rectangle(a, (cx - b, cy - b), (cx + w + b - 1, cy + h + b - 1), tuple(int(v) for v in rgb(ICE)), -1)
            y1, x1 = min(H, cy + h), min(W, cx + w); a[max(0, cy):y1, max(0, cx):x1] = c[max(0, -cy):y1 - cy, max(0, -cx):x1 - cx]
            if on and hl > .3:
                for n in HA[i]: X, Y = MP.topx("canada", *CITY[n]); C = self.CROP; dot(a, cx + (float(X) - C[0]) / (C[2] - C[0]) * w, cy + (float(Y) - C[1]) / (C[3] - C[1]) * h, 7, "#FFFFFF", hl, ring="#04090F", rw=3)
        im = Image.fromarray(a); late = t >= self.t2; put(im, T("NOAA’S 31 FORECASTS", BLACK, 72, CREAM), 30, 66, fade(t, .05, .25), "lm"); d = "DECEMBER 26" if late else "DECEMBER 24"; tag = boxed(d, BLACK, 58, "#0F1C2E", YEL, pad=(24, 4), radius=14, alpha=255); put(im, tag, W - 34, 66, fade(t, self.t6 - 1.0 if not late else self.t2, .2), "rm")
        n, col = ("0", HOT) if late else ("6", ICE); s = ease((t - (self.t2 if late else self.t6)) / .3); put(im, T(n, BLACK, 250, col), 250, 900, s, "rm"); put(im, T("of 31 bring a cold week", BLACK, 76, CREAM), 285, 868, s, "lm"); put(im, T("to one of our 13 cities, January 1–10", BOLD, 44, INK2), 288, 944, s, "lm"); return im

# ---------------------------------------------------------------- the climb
CH5 = json.load(open(A5 + "/charts.json")) if os.path.exists(A5 + "/charts.json") else {}
RUN_D = dt.datetime.strptime(RUN, "%Y%m%d"); RUN_TXT = f"{RUN_D:%b} {RUN_D.day}".upper()
GEFS_CR = f"31 runs of NOAA’s GEFS model from {RUN_D:%b} {RUN_D.day}, 2026 (public domain), corrected with each city’s recent error · normal 1991–2020 · analysis: True West Canada"
LEGEND = lambda: bar_legend(["#%02X%02X%02X" % tuple(lut(CP, 0, .7)[int(v / .7 * 1023)]) for v in np.linspace(.01, .55, 12)], ["0", "1 in 4", "1 in 2"], "Chance of a cold week, January 1–30", w=620)
class Split(Map5):
    """The real chance map for the rest of January, with two cities at zero and two at half. Their names come later."""
    credit = GEFS_CR
    def __init__(self, t_zero, t_half, cams=None, **kw): super().__init__(lambda: chance_plate("month"), cams or [(0, 58.5, -97, 6500), (6, 55, -92, 5700)], **kw); self.tz, self.th = t_zero, t_half
    def frame(self, t, dur):
        im = super().frame(t, dur); a = np.asarray(im).copy(); M = [("Halifax", self.tz, "0 of 31", "#FFFFFF"), ("St. John's", self.tz + .35, "0 of 31", "#FFFFFF"), ("Regina", self.th, "half", YEL), ("Saskatoon", self.th + .35, "half", YEL)]
        for c, t0, s, col in M:
            if t < t0: continue
            x, y = city_xy(self, c); p = out_back((t - t0) / .4); ph = ((t - t0) * .8) % 1; m = np.zeros((H, W), np.uint8); cv2.circle(m, (int(x * S_), int(y * S_)), int((18 + 60 * ph) * S_), int(255 * (1 - ph)), 5, cv2.LINE_AA, SH_); _blend(a, m, col, 1, (0, 0, W, H)); dot(a, x, y, 15 * p, col, 1, ring="#04090F", rw=5)
        im = Image.fromarray(a)
        for (c, t0, s, col), (dx, dy, an) in zip(M, ((-6, 62, "mm"), (-10, -58, "rm"), (0, 66, "mm"), (-4, -60, "mm"))): x, y = city_xy(self, c); big_text(im, s, x + dx, y + dy, 58, col, fade(t, t0, .2), an, 7)
        paste(im, LEGEND(), (64, H - 210), fade(t, .2)); x, y = self.scr(58.0, -121.5); put(im, T("northeast B.C. and the\nMackenzie Valley, too", BOLD, 34, "#FFFFFF", halo="#04090F", hw=5, spacing=1.05), x, y, fade(t, .5) * (1 - fade(t, self.th - .4))); return im
def dots31(a, x, y, n, t, t0, r=17, gap=46, cols=16, col=None, step=.009, off="#FFFFFF", alpha=1.0):
    """31 dots, one per forecast; the cold ones are blue and come last."""
    for k in range(31):
        p = out_back((t - t0 - k * step) / .25)
        if t < t0 + k * step: continue
        cx, cy = x + (k % cols) * gap, y + (k // cols) * gap; on = k < n; q = out_back((t - t0 - .35 - k * .03) / .28) if on and t > t0 + .35 + k * .03 else 0
        dot(a, cx, cy, r * .82 * min(1.1, p), off, .26 * alpha)
        if q > 0: dot(a, cx, cy, r * q, col or ICE, alpha, ring="#FFFFFF", rw=2)
class Rung(Photo):
    """One city: its real picture, its odds and its 31 dots."""
    def __init__(self, city, key, t_odds=.4, z=(1.0, 1.12), c0=(.5, .5), c1=(.5, .5), zero=False, **kw): super().__init__(key, z=z, c0=c0, c1=c1, **kw); self.city, self.to, self.zero = city, t_odds, zero; self.trans = "push"
    def frame(self, t, dur):
        im = super().frame(t, dur); paste(im, shade_bottom(), (0, 0), 1); paste(im, shade_left(), (0, 0), .85); n = CH5["cold"][self.city]; a = np.asarray(im).copy(); dots31(a, 96, 946, n, t, self.to, r=16, gap=47); im = Image.fromarray(a)
        nm = NICE.get(self.city, self.city).upper(); big_text(im, nm, 76, 586, 132 if len(nm) < 11 else 108, "#FFFFFF", fade(t, .08, .22)); s = SPOKEN[self.city]; big_text(im, "ZERO" if s == "0" else s, 74, 756, 200 if len(s) < 9 else 168, YEL, fade(t, self.to, .18)); put(im, T(f"chance of a cold week · {n} of 31 forecasts", BOLD, 38, CREAM, halo="#04090F", hw=5), 82, 876, fade(t, self.to + .25, .25), "lm"); return im
def ladder(im, T_, stops, t0, t1, final=False):
    """The ladder on the right: where we are, which cities are done, how many are still to come. stops: {city: time}."""
    a0 = fade(T_, t0, .4) * (1 - ease((T_ - t1) / .4))
    if a0 <= 0: return
    x0, w, h, g, yb = 1516, 360, 58, 70, 998; order = LADDER; cur = max([i for i, c in enumerate(order) if T_ >= stops[c]], default=-1); arr = np.asarray(im).copy(); rect(arr, x0 - 26, yb - 12 * g - h / 2 - 26, x0 + w + 26, yb + h / 2 + 22, "#04090F", .62 * a0, r=26)
    for x in (x0 - 9, x0 + w + 9): line(arr, [(x, yb + h / 2 + 6), (x, yb - 12 * g - h / 2 - 8)], "#8FA6B8", 6, a0)
    ymark = None
    for i, c in enumerate(order):
        y = yb - i * g; on = i == cur; p = ease((T_ - stops[c]) / .3) if T_ >= stops[c] else 0
        if p > 0: rect(arr, x0, y - h / 2, x0 + w, y + h / 2, YEL if on else "#21405F", a0 * (p if on else .92), r=12)
        else: rect(arr, x0, y - h / 2, x0 + w, y + h / 2, "#142740", .85 * a0, r=12)
    im.paste(Image.fromarray(arr)); put(im, boxed(f"NOAA FORECAST OF {RUN_TXT}", BLACK, 27, CREAM, "#04090F", pad=(16, 6), radius=10, alpha=205), x0 + w / 2, 62, a0)
    for i, c in enumerate(order):
        y = yb - i * g; on = i == cur
        if T_ >= stops[c]: put(im, T(NICE.get(c, c), BLACK, 33, "#0F1C2E" if on else CREAM), x0 + 18, y, a0, "lm"); put(im, T(SPOKEN[c].replace("over ", ">"), BLACK, 31, "#0F1C2E" if on else ICE2), x0 + w - 16, y, a0, "rm")
        else: put(im, T("?", BLACK, 36, "#7F97AB"), x0 + w / 2, y, a0 * .9)
class Tower(Visual):
    """The whole ladder, names still hidden: from zero at the bottom to fifty-fifty at the top."""
    credit = GEFS_CR
    def __init__(self, t_up=.3, d_up=2.6, t_find=3.0): self.tu, self.du, self.tf = t_up, d_up, t_find
    def tall(self):
        def mk():
            h = 13 * 176 + 420; a = np.zeros((h, W, 3), np.uint8); g = np.linspace(0, 1, h)[:, None, None]; a[:] = (rgb("#123A66") * (1 - g) + rgb("#1A1420") * g).astype(np.uint8); return a
        return cached("tall", mk).copy()
    def frame(self, t, dur):
        a = self.tall(); h = a.shape[0]; q = ease((t - self.tu) / self.du); y0 = int((h - H) * (1 - q)); f = a[y0:y0 + H].copy()
        for x in (250, 1670): line(f, [(x, 0), (x, H)], "#7F97AB", 14)
        for i, c in enumerate(LADDER):
            y = h - 230 - i * 176 - y0
            if not -120 < y < H + 120: continue
            n = CH5["cold"][c]; rect(f, 262, y - 70, 1658, y + 70, "#0B1A2C", .78, r=18)
            for k in range(31): x = 720 + k * 29.5; dot(f, x, y, 10.5 if k >= n else 13, ICE if k < n else "#FFFFFF", 1 if k < n else .22)
        im = Image.fromarray(f)
        for i, c in enumerate(LADDER):
            y = h - 230 - i * 176 - y0
            if -120 < y < H + 120: put(im, T("? ? ?", BLACK, 66, CREAM), 470, y)
        b = h - 60 - y0; put(im, T("ZERO", BLACK, 100, CREAM), W / 2, b, 1) if b < H + 80 else None; tp = 110 - y0
        if tp > -80: put(im, T("FIFTY-FIFTY", BLACK, 110, YEL, halo="#04090F", hw=8), W / 2, tp, 1)
        a2 = fade(t, self.tf, .25)
        if a2 > 0: put(im, boxed("WHERE IS YOUR CITY?", BLACK, 96, "#0F1C2E", YEL, pad=(40, 14), radius=20, alpha=255), W / 2, H - 170, a2)
        return im
class Flicker(Photo):
    """City lights that flicker block by block and nearly go out."""
    def __init__(self, key, t0=.5, d=1.6, back=False, **kw): super().__init__(key, **kw); self.t0, self.d, self.back = t0, d, back
    def frame(self, t, dur):
        im = super().frame(t, dur); r = np.random.default_rng(5); q = (t - self.t0) / self.d
        if q > 0:
            n = 9; g = np.ones(n)
            for k in range(n):
                s = r.uniform(0, .55); f = .5 + .5 * math.sin((t + k) * 31) * math.sin((t * 1.7 + k) * 19); on = 1 - ease((q - s) / .22); g[k] = max(.1, on if q > s + .22 or q < s else .25 + .75 * f)
            if self.back: b = ease((q - 1.0) / .35); g = g * (1 - b) + b
            m = np.interp(np.linspace(0, n - 1, W), np.arange(n), g); m = (cv2.GaussianBlur(np.tile(m, (4, 1)).astype(np.float32), (0, 0), 24)[0] * 255).astype(np.uint8); im = ImageChops.multiply(im, Image.merge("RGB", (Image.fromarray(np.broadcast_to(m, (H, W)).copy()),) * 3))
        if self.after: self.after(im, t, dur)
        return im
    after = None
class ColdWeek(Plot):
    """What counts: seven days, at least five degrees below normal."""
    credit = "Definition used in this video: seven days in a row that average at least 5 °C below the 1991–2020 normal"
    def __init__(self, t0=.2, t7=1.6, t5=2.2): self.t0, self.t7, self.t5 = t0, t7, t5
    V = (-4.2, -5.6, -7.4, -6.6, -5.2, -4.4, -4.6)
    def shapes(self, a, t, dur):
        z = 380; self.Y = lambda v: z - v * 62; line(a, [(330, z), (1700, z)], CREAM, 6)
        for i, v in enumerate(self.V):
            p = out_back((t - self.t7 - i * .09) / .4) if t > self.t7 + i * .09 else 0; x = 480 + i * 178; o = fade(t, self.t0 + .35 + i * .12, .25)
            if o > 0: rect(a, x - 68, z + 4, x + 68, self.Y(-5), "#8FB8E0", .20 * o, r=14)
            if p > 0: rect(a, x - 68, z + 4, x + 68, self.Y(v * p), ICE, 1, r=14); rect(a, x - 68, z - 2, x + 68, z + 16, ICE, 1)
        if t > self.t5: y = self.Y(-5); line(a, [(330, y), (330 + 1370 * ease((t - self.t5) / .5), y)], YEL, 9, dash=(30, 16))
    def text(self, im, d, t, dur):
        big_text(im, "ONE COLD WEEK", W / 2, 150, 150, "#FFFFFF", fade(t, self.t0, .25), "mm"); put(im, T("before the end of January", BOLD, 50, INK2), W / 2, 254, fade(t, self.t0 + .3, .25)); put(im, T("NORMAL", BLACK, 44, CREAM), 312, 380, 1, "rm")
        for i in range(7): put(im, T(f"DAY {i + 1}", BLACK, 34, CREAM), 480 + i * 178, 336, fade(t, self.t0 + .35 + i * .12, .2))
        put(im, T("−5 °C", BLACK, 78, YEL), 312, self.Y(-5), fade(t, self.t5, .2), "rm"); put(im, T("7 days · at least 5 °C below normal", BLACK, 66, CREAM), W / 2, 960, fade(t, self.t5 + .3, .25))
class Thermos(Visual):
    """Two or more thermometers over a soft photo: [(label, value, colour, time)]."""
    def __init__(self, key, items, title=None, sub=None, lo=-36, hi=8, note=None, t_note=None, dark=.62, credit=None): self.key, self.items, self.title, self.sub, self.lo, self.hi, self.note, self.tn = key, items, title, sub, lo, hi, note, t_note; self.dark = dark; self.credit = credit or GEFS_CR
    def frame(self, t, dur):
        im = camera(blur_bg(self.key, self.dark), t, dur, 1.0, 1.08, fast=True); a = np.asarray(im).copy(); n = len(self.items); gap = min(640, 1640 / n); x0 = W / 2 - gap * (n - 1) / 2; yb, yt = (830, 300) if n < 3 else (840, 440); Y = lambda v: yb - (v - self.lo) / (self.hi - self.lo) * (yb - yt); N = []
        for i, (lab, v, col, t0) in enumerate(self.items):
            x = x0 + i * gap - (60 if n < 3 else 0); p = ease((t - t0) / .9); cur = self.hi - 4 + (v - self.hi + 4) * p; al = fade(t, t0 - .15, .25)
            rect(a, x - 40, yt - 34, x + 40, yb + 40, "#F3EFE6", .95 * al, r=40); dot(a, x, yb + 62, 66, "#F3EFE6", .95 * al); rect(a, x - 26, yt - 18, x + 26, yb + 40, "#20344C", al, r=26); dot(a, x, yb + 62, 50, col, al); rect(a, x - 26, Y(cur), x + 26, yb + 60, col, al, r=8)
            for g in range(int(math.ceil(self.lo / 10) * 10), self.hi + 1, 10): line(a, [(x + 50, Y(g)), (x + 78, Y(g))], CREAM, 4, .8 * al)
            N.append((x, cur, lab, col, al, Y(cur)))
        im = Image.fromarray(a)
        for x, cur, lab, col, al, y in N: s = f"{'−' if round(cur) < 0 else ''}{abs(round(cur))}°"; (big_text(im, s, x + 92, y, 128, "#FFFFFF", al, "lm", 8) if n < 3 else big_text(im, s, x + 8, 320, 128, "#FFFFFF", al, "mm", 8)); put(im, T(lab, BLACK, 46, CREAM, halo="#04090F", hw=6), x + (40 if n < 3 else 0), 1000, al)
        if self.title: big_text(im, self.title, W / 2, 110, 104, "#FFFFFF", fade(t, .05, .25), "mm")
        if self.sub: put(im, T(self.sub, BOLD, 44, CREAM, halo="#04090F", hw=5), W / 2, 196, fade(t, .2, .25))
        if self.note: put(im, boxed(self.note, BLACK, 54, "#0F1C2E", YEL, pad=(24, 8), radius=16, alpha=255), W / 2 - 60, 400, fade(t, self.tn, .2))
        return im
class Flat(Plot):
    """Vancouver: all 31 forecasts stay in a narrow band around five degrees."""
    credit = GEFS_CR
    def __init__(self, city, title, t0=.1, d=2.2, lo=-14, hi=14, tag=None): self.city, self.ttl, self.t0, self.d, self.lo, self.hi, self.tag = city, title, t0, d, lo, hi, tag
    def shapes(self, a, t, dur):
        P = CH5["plume"][self.city]; n = len(P["days"]); X = lambda k: 210 + k / (n - 1) * 1560; self.X, self.Y = X, lambda v: 880 - (v - self.lo) / (self.hi - self.lo) * 620; q = ease((t - self.t0) / self.d) * (n - 1); m = int(q) + 1
        for v in range(int(math.ceil(self.lo / 10) * 10), self.hi + 1, 10): line(a, [(210, self.Y(v)), (1770, self.Y(v))], "#8FA6B8" if v == 0 else GRID, 4 if v == 0 else 2)
        k = np.arange(min(m + 1, n)); sm = lambda l: np.convolve(np.pad(l, 1, mode="edge"), (.25, .5, .25), "valid")
        for l in P["lines"]:
            y = sm(np.array(l)); pts = [(X(j), self.Y(y[j])) for j in k if j <= q] + ([(X(q), self.Y(np.interp(q, np.arange(n), y)))] if q < n - 1 else [])
            if len(pts) > 1: line(a, pts, HOT, 4, .42)
        md = sm(np.median(np.array(P["lines"]), 0)); pts = [(X(j), self.Y(md[j])) for j in k if j <= q]
        if len(pts) > 1: line(a, pts, "#FFFFFF", 11)
    def text(self, im, d, t, dur):
        P = CH5["plume"][self.city]
        for v in range(int(math.ceil(self.lo / 10) * 10), self.hi + 1, 10): d.text((190, self.Y(v)), f"{'−' if v < 0 else ''}{abs(v)}°", font=font(BOLD, 36), fill=INK2, anchor="rm")
        for k in range(0, len(P["days"]), 7): e = D.fromisoformat(P["days"][k]); d.text((self.X(k), 906), f"{e:%b} {e.day}", font=font(BOLD, 34), fill=INK2, anchor="mt")
        big_text(im, self.ttl, 90, 120, 104, "#FFFFFF", fade(t, .05, .25)); put(im, T("each line is one of the 31 forecasts · white: the middle one", BOLD, 40, INK2), 94, 206, fade(t, .3, .3), "lm")
        if self.tag: put(im, boxed(self.tag[0], BLACK, 84, "#0F1C2E", YEL, pad=(34, 10), radius=18, alpha=255), self.tag[2], self.tag[3], fade(t, self.tag[1], .2))
class Moves(Plot):
    """How the odds moved, forecast by forecast."""
    credit = "Runs of NOAA’s GEFS model with a cold week by January 25, out of 31, for the forecasts of Dec 22 to 27, 2026 · analysis: True West Canada"
    C = (("Saskatoon", "#7CC7FF"), ("Calgary", "#FFB23C"), ("Whitehorse", "#B9A7FF"), ("Winnipeg", "#FF7A45"), ("Ottawa", "#6EE0C0"))
    def __init__(self, t0=.2, d=2.6, t_sub=None): self.t0, self.d, self.ts = t0, d, t_sub
    def shapes(self, a, t, dur):
        R = CH5["move_runs"]; n = len(R); self.X = lambda k: 250 + k * (1130 / (n - 1)); self.Y = lambda v: 900 - v * 38; q = ease((t - self.t0) / self.d) * (n - 1); self.q = q
        for v in (0, 5, 10, 15): line(a, [(250, self.Y(v)), (1380, self.Y(v))], GRID, 3)
        for c, col in self.C:
            y = CH5["moves"][c]; pts = [(self.X(k), self.Y(y[k])) for k in range(n) if k <= q] + ([(self.X(q), self.Y(np.interp(q, range(n), y)))] if q < n - 1 else [])
            if len(pts) > 1: line(a, pts, col, 11)
            for x, yy in pts[:-1] if q < n - 1 else pts: dot(a, x, yy, 11, col, ring="#0F1C2E", rw=4)
    def text(self, im, d, t, dur):
        R = CH5["move_runs"]; n = len(R)
        for k, r in enumerate(R): d.text((self.X(k), 930), f"Dec {int(r[6:])}", font=font(BOLD, 36), fill=INK2, anchor="mt")
        for v in (0, 5, 10, 15): d.text((226, self.Y(v)), str(v), font=font(BOLD, 36), fill=INK2, anchor="rm")
        big_text(im, "THE ODDS KEEP MOVING", 90, 116, 104, "#FFFFFF", fade(t, .05, .25)); put(im, T("forecasts out of 31 with a cold week, by the day they were made", BOLD, 40, INK2), 94, 202, fade(t, .3, .3), "lm"); L = sorted(((float(np.interp(self.q, range(n), CH5["moves"][c])), c, col) for c, col in self.C)); y0 = 1e9
        for v, c, col in L: y = min(self.Y(v), y0 - 58); y0 = y; put(im, T(c, BLACK, 48, col), self.X(self.q) + 34, y, fade(t, self.t0 + .3, .3), "lm")
        if self.ts is not None and t > self.ts:
            p = out_back((t - self.ts) / .4); z = 1 + .03 * math.sin((t - self.ts) * 7) * max(0, 1 - (t - self.ts) / 2.5); b = boxed("SUBSCRIBE", BLACK, 120, "#FFFFFF", "#E02020", pad=(56, 14), radius=30, alpha=255); b = b.resize((max(2, int(b.width * p * z)), max(2, int(b.height * p * z))), Image.BILINEAR); im.paste(Image.new("RGB", (W, H), "#07101C"), (0, 0), Image.new("L", (W, H), int(120 * min(1, (t - self.ts) / .3)))); put(im, b, W / 2, 520); big_text(im, "and watch your city climb or drop", W / 2, 660, 72, "#FFFFFF", fade(t, self.ts + .5, .25), "mm")
class Rank(Plot):
    """New Year's week against normal, city by city."""
    credit = GEFS_CR
    def __init__(self, t0=.2, hl="Winnipeg", t_hl=1.5, t_top=2.6): self.t0, self.hl, self.th, self.tt = t0, hl, t_hl, t_top
    def shapes(self, a, t, dur):
        self.R = sorted(CH5["ny"].items(), key=lambda q: -q[1])[:8]; on = ease((t - self.th) / .3)
        for i, (c, v) in enumerate(self.R):
            p = ease((t - self.t0 - i * .06) / .6); y = 300 + i * 88; h = c == self.hl or (c == "Yellowknife" and t > self.tt); rect(a, 560, y - 32, 560 + v * 84 * p, y + 32, YEL if h and on > .5 else HOT, 1 if h or on < .5 else .45, r=10)
    def text(self, im, d, t, dur):
        for i, (c, v) in enumerate(self.R): p = fade(t, self.t0 + i * .06, .25); y = 300 + i * 88; put(im, T(NICE.get(c, c), BLACK, 48, CREAM), 536, y, p, "rm"); put(im, T(f"+{v:.0f}°", BLACK, 54, CREAM), 580 + v * 84 * ease((t - self.t0 - i * .06) / .6), y, p, "lm")
        big_text(im, "NEW YEAR’S WEEK", 90, 110, 104, "#FFFFFF", fade(t, .05, .25)); put(im, T("degrees above normal, December 28 to January 3", BOLD, 40, INK2), 94, 196, fade(t, .3, .3), "lm")
class CalDots(Plot):
    """January as a calendar; each dot is one forecast's first day of the cold week."""
    credit = GEFS_CR
    def __init__(self, key, title, sub, t0=.1, t_dots=.6, step=.09, clear=0, band=None, t_band=None): self.key, self.ttl, self.sb, self.t0, self.td, self.step, self.clear, self.band, self.tb = key, title, sub, t0, t_dots, step, clear, band, t_band
    def cell(self, k): q = k + 4; return 330 + (q % 7) * 210, 330 + (q // 7) * 126
    def shapes(self, a, t, dur):
        for k in range(1, 32):
            x, y = self.cell(k); al = fade(t, self.t0 + k * .01, .2); rect(a, x - 98, y - 56, x + 98, y + 56, "#1B3049", al, r=14)
            if k <= self.clear: rect(a, x - 98, y - 56, x + 98, y + 56, HOT, .8 * ease((t - self.t0 - .3 - k * .04) / .25), r=14)
            if self.band and self.band[0] <= k <= self.band[1]: rect(a, x - 98, y - 56, x + 98, y + 56, "#1C5FA8", ease((t - self.tb) / .35), r=14)
        cnt = {}
        for j, k in enumerate(sorted(CH5[self.key])):
            i = cnt.get(k, 0); cnt[k] = i + 1; tt = self.td + j * self.step
            if t > tt: x, y = self.cell(k); p = out_back((t - tt) / .3); dot(a, x - 8 + i * 36, y + 18 - 260 * (1 - min(1, p)), 15, ICE2, 1, ring="#0F1C2E", rw=3)
    def text(self, im, d, t, dur):
        for i, s in enumerate(("SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT")): put(im, T(s, BOLD, 30, INK2), 330 + i * 210, 246, fade(t, self.t0, .2))
        for k in range(1, 32): x, y = self.cell(k); put(im, T(str(k), BLACK, 46, CREAM), x - 82, y - 18, fade(t, self.t0 + k * .01, .2), "lm")
        big_text(im, self.ttl, 90, 96, 88, "#FFFFFF", fade(t, .05, .25)); put(im, T(self.sb, BOLD, 40, INK2), 94, 176, fade(t, .25, .3), "lm")

# ---------------------------------------------------------------- if the coin lands on cold
def coin_face(cold):
    def mk():
        n = 760; im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); Y, X = np.mgrid[0:n, 0:n].astype(np.float32); d = np.hypot(X - n / 2, Y - n / 2); g = np.clip(1 - (np.hypot(X - n * .36, Y - n * .32) / (n * .78)), 0, 1); c0, c1 = (rgb("#0F63C8"), rgb("#8FD6FF")) if cold else (rgb("#C93F12"), rgb("#FFBE4A")); a = c0 * (1 - g[..., None]) + c1 * g[..., None]; ring = (d > n * .43) & (d < n * .455); a[ring] = 255; al = np.clip((n / 2 - 3 - d), 0, 1.5) / 1.5 * 255; im = Image.fromarray(np.dstack([a, al]).clip(0, 255).astype(np.uint8), "RGBA"); w = T("COLD" if cold else "MILD", BLACK, 210, "#FFFFFF"); im.paste(w, (n // 2 - w.width // 2, n // 2 - w.height // 2), w); return im
    return cached(("coin", cold), mk)
def coin(im, x, y, r, th, a=1.0):
    """A coin turning on its upright axis. th: angle; cold side faces us when the cosine is positive."""
    c = math.cos(th); k = max(.03, abs(c)); f = coin_face(c > 0).resize((max(4, int(2 * r * k)), int(2 * r)), Image.BILINEAR); e = int(r * .13 * math.sin(abs(th % math.pi)) + 2)
    edge = Image.new("RGBA", f.size, hexrgb("#7FA9C9" if c > 0 else "#8A3414")); edge.putalpha(f.getchannel("A")); im.paste((0, 0, 0), (int(x - f.width / 2 + 22), int(y - r + 34)), f.getchannel("A").filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * .5 * a)))
    for q in range(e, 0, -3): im.paste(edge, (int(x - f.width / 2 + q), int(y - r)), edge)
    paste(im, f, (x - f.width / 2, y - r), a)
class Pair(Visual):
    """Two cities side by side, next to the ladder. t: when each name and each number appears; a coin can turn between them."""
    def __init__(self, cities, keys, t_names, t_odds, t_coin=None): self.c, self.k, self.tn, self.to, self.tc = cities, keys, t_names, t_odds, t_coin; self.credit = "  |  ".join(dict.fromkeys(PHOTO[k]["credit"] for k in keys)); self.trans = "push"
    @staticmethod
    def tall(m):
        q = Image.open(m["path"]).convert("RGB")
        if "box" in m: a, b, c, d = m["box"]; q = q.crop((int(a * q.width), int(b * q.height), int(c * q.width), int(d * q.height)))
        z = max(1240 / q.height, 1100 / q.width); q = q.resize((round(q.width * z), round(q.height * z)), Image.LANCZOS); return q.crop((0, (q.height - 1240) // 2, q.width, (q.height - 1240) // 2 + 1240))
    def half(self, k, t, dur, i):
        m = PHOTO[k]
        if "clip" in m: n = m["n"]; f = int((m.get("t0", 0) + t) * m.get("fps", 30)); f = f if f < n else max(0, 2 * n - 2 - f); im = Image.open(f"{m['clip']}/{f:05d}.jpg").convert("RGB"); w = im.height * 740 / 1080; x0 = (im.width - w) * m.get("cx", .5); return im.resize((740, 1080), Image.BILINEAR, box=(x0, 0, x0 + w, im.height))
        h = cached(("half", k), lambda: self.tall(m)); q = t / max(dur, .1); z = 1.02 + .10 * q; vh = 1240 / z; vw = vh * 740 / 1080; a, b = (.25, .75) if i == 0 else (.75, .25); a, b = m.get("pan", (a, b)); x0 = (h.width - vw) * (a + (b - a) * q); y0 = (1240 - vh) / 2; return h.resize((740, 1080), Image.BILINEAR, box=(x0, y0, x0 + vw, y0 + vh))
    def frame(self, t, dur):
        im = Image.new("RGB", (W, H), "#0B1626"); [im.paste(self.half(k, t, dur, i), (i * 740, 0)) for i, k in enumerate(self.k)]; dim = 1 - fade(t, self.tn[1] - .1, .25)
        if dim > .02: im.paste("#04090F", (744, 0, 1480, H), Image.new("L", (736, H), int(130 * dim)))
        paste(im, shade_bottom(), (0, 0), 1); a = np.asarray(im).copy(); rect(a, 1480, 0, W, H, "#0B1626", 1); rect(a, 736, 0, 744, H, "#FFFFFF", .9)
        for i, c in enumerate(self.c): dots31(a, 66 + i * 740, 962, CH5["cold"][c], t, self.to[i] + .1, r=13, gap=38)
        im = Image.fromarray(a)
        for i, c in enumerate(self.c): n = NICE.get(c, c).upper(); x = 50 + i * 740; s_ = SPOKEN[c]; big_text(im, n, x, 700, 104 if len(n) < 11 else 92, "#FFFFFF", fade(t, self.tn[i] - .1, .18)); big_text(im, "ZERO" if s_ == "0" else s_, x, 840, 170, YEL, fade(t, self.to[i], .16))
        if self.tc is not None and t > self.tc - .1: p = out_back((t - self.tc + .1) / .45); coin(im, 740, 320, 225 * p, (t - self.tc) * 5.0)
        return im
class CoinLand(Visual):
    """The coin comes down on the cold side."""
    credit = None
    def __init__(self, key, t_land=1.4, text="WHAT IF IT LANDS ON COLD?", t_text=.2): self.key, self.tl, self.text, self.tt = key, t_land, text, t_text; self.credit = "Background: " + PHOTO[key]["credit"]
    def frame(self, t, dur):
        im = camera(blur_bg(self.key, .5), t, dur, 1.0, 1.1, fast=True); q = min(1, t / self.tl); th = 6 * math.pi * (1 - q) ** 1.5; y = 500 - 330 * math.sin(math.pi * min(1, q * 1.02)) * (1 - q * .2); r = 300; big_text(im, self.text, W / 2, 965, 112, "#FFFFFF", fade(t, self.tt, .25), "mm")
        if q >= 1: b = min(1, (t - self.tl) / .5); g = Image.new("L", (W // 4, H // 4), 0); ImageDraw.Draw(g).ellipse(((W / 2 - 420) / 4, (y - 420) / 4, (W / 2 + 420) / 4, (y + 420) / 4), fill=int(170 * (1 - .4 * b))); im.paste("#7FD6FF", (0, 0), g.filter(ImageFilter.GaussianBlur(16)).resize((W, H), Image.BILINEAR))
        coin(im, W / 2, y, r * (1 + .06 * max(0, 1 - abs(t - self.tl - .1) / .16)), th); return im

# ---------------------------------------------------------------- the night in Edmonton
class Grid5(Plot):
    """Ten megawatts against twelve thousand, drawn to the same scale."""
    credit = "Alberta Electric System Operator figures reported by CBC News, January 13–14, 2024"
    def __init__(self, t_ten=.4, t_big=2.4): self.t1, self.t2 = t_ten, t_big
    def shapes(self, a, t, dur):
        b = fade(t, self.t1, .2); w = 1600 * 10 / 12384; q = min(1, max(0, t - .1) / max(.3, self.t1 - .1)); left = 1000 * (1 - q) ** 1.6
        if t < self.t1 + .2: rect(a, 160, 300, 160 + max(5, left), 500, YEL if q > .75 else "#E9A23B", fade(t, 0, .15)); rect(a, 160, 300, 1160, 303, "#8FA6B8", .5); rect(a, 160, 497, 1160, 500, "#8FA6B8", .5)
        if b > 0: ph = (t * .9) % 1; rect(a, 160, 300, 160 + max(5, w), 500, YEL, b); dot(a, 163, 400, 20 + 90 * ph, YEL, .4 * (1 - ph) * b)
        p = ease((t - self.t2) / 1.0); rect(a, 160, 690, 160 + 1600 * p, 890, "#5F86A8", 1, r=6) if p > 0 else None
    def text(self, im, d, t, dur):
        big_text(im, "10 megawatts", 250, 372, 150, YEL, fade(t, self.t1, .2)); put(im, T("left in reserve, Saturday night, January 13, 2024", BOLD, 46, CREAM), 256, 478, fade(t, self.t1 + .3, .25), "lm"); put(im, T("record use, Thursday, January 11", BOLD, 46, CREAM), 160, 640, fade(t, self.t2, .25), "lm"); big_text(im, "12,384 megawatts", 200, 790, 130, "#FFFFFF", fade(t, self.t2 + .4, .25)); put(im, T("both bars drawn to the same scale", BOLD, 38, INK2), 160, 950, fade(t, self.t2 + .8, .25), "lm"); big_text(im, "ALBERTA’S POWER GRID", 156, 120, 96, "#FFFFFF", fade(t, 0, .15)); put(im, T("power left in reserve", BOLD, 46, INK2), 160, 226, fade(t, .1, .2), "lm")
VIO = "#B184FF"
class Boards(Plot):
    """The same forecast on the same date, three years apart: how many of the 31 had a brutal Prairie week."""
    credit = "NOAA GEFS runs of Dec 27, 2026 and Dec 27, 2023 (public domain): a week 10 °C or more below normal in a Prairie city by the end of January · analysis: True West Canada"
    def __init__(self, t_now=.4, t_then=3.0, t_wait=None): self.t1, self.t2 = t_now, t_then; self.tw = {self.t1: max(0, t_now - .3), self.t2: max(0, (t_wait if t_wait is not None else t_then) - .1)}
    def shapes(self, a, t, dur):
        for i, (n, t0) in enumerate(((3, self.t1), (14, self.t2))):
            x = 90 + i * 910; tw = self.tw[t0]; al = fade(t, tw, .25); rect(a, x, 250, x + 830, 950, "#16293F", al, r=24)
            for k in range(31):
                p = out_back((t - tw - k * .012) / .25) if t > tw + k * .012 else 0; cx, cy = x + 74 + (k % 8) * 97.5, 330 + (k // 8) * 88; on = k < n; q = out_back((t - t0 - .5 - k * .05) / .3) if on and t > t0 + .5 + k * .05 else 0
                if p > 0: dot(a, cx, cy, 25 * min(1.1, p), "#FFFFFF", .16)
                if q > 0: dot(a, cx, cy, 31 * q, VIO, 1, ring="#FFFFFF", rw=3)
    def text(self, im, d, t, dur):
        big_text(im, "A BRUTAL PRAIRIE WEEK", W / 2, 88, 92, "#FFFFFF", fade(t, .05, .2), "mm"); put(im, T("10 °C or more below normal, by the end of January", BOLD, 42, INK2), W / 2, 164, fade(t, .2, .25))
        for i, (n, t0, l) in enumerate(((3, self.t1, "FORECAST OF DEC 27, 2026"), (14, self.t2, "FORECAST OF DEC 27, 2023"))): x = 90 + i * 910; al = fade(t, self.tw[t0], .25); put(im, boxed(l, BLACK, 40, "#0F1C2E", CREAM if i == 0 else YEL, pad=(20, 4), radius=12, alpha=255), x + 415, 250, al); big_text(im, f"{n} of 31", x + 415, 790, 200, "#FFFFFF", fade(t, t0 + .5, .2), "mm"); put(im, T(("about 1 in 10", "nearly half")[i], BLACK, 56, YEL), x + 415, 904, fade(t, t0 + 1.3, .2))
class Waves(Plot):
    """A loud warning and a whisper, as sound: the height of the bars follows 14 and 3."""
    credit = "Drawing: bar heights follow 14 and 3 forecasts out of 31"
    def __init__(self, t1=.1, t2=1.6): self.t1, self.t2 = t1, t2
    def shapes(self, a, t, dur):
        for (x0, amp, t0, col) in ((120, 14, self.t1, VIO), (1040, 3, self.t2, ICE2)):
            al = fade(t, t0, .2)
            for k in range(26): e = math.exp(-((k - 12.5) / 8.5) ** 2); h = amp * 23 * e * (.45 + .55 * abs(math.sin(t * 9 + k * 1.7) * math.sin(t * 5.3 + k * .9))) + 5; x = x0 + k * 30; rect(a, x, 500 - h, x + 19, 500 + h, col, al, r=9)
    def text(self, im, d, t, dur): big_text(im, "THEN: A LOUD WARNING", 505, 930, 76, "#FFFFFF", fade(t, self.t1, .2), "mm"); big_text(im, "NOW: A WHISPER", 1425, 930, 76, "#FFFFFF", fade(t, self.t2, .2), "mm")
class Rings(Plot):
    """The polar vortex in the 31 forecasts: 11 rings break before the end of January."""
    credit = "Wind at 10 hPa, 60° N, in 31 runs of NOAA’s GEFS from Dec 27, 2026 (public domain): the wind ring reverses in 11 by January 30 · analysis: True West Canada"
    def __init__(self, t0=.2, t_break=1.2): self.t0, self.tb = t0, t_break
    def shapes(self, a, t, dur):
        r = np.random.default_rng(11); br = set(r.choice(31, 11, replace=False).tolist()); m = np.zeros((H, W), np.uint8); m2 = np.zeros((H, W), np.uint8); self.n = 0
        for k in range(31):
            if t < self.t0 + k * .015: continue
            cx, cy = 200 + (k % 8) * 217 + (108 if k // 8 == 3 else 0), 330 + (k // 8) * 172; q = ease((t - self.tb - (sorted(br).index(k) * .11 if k in br else 0)) / .35) if k in br else 0; self.n += q > .5; an = (t * 160 + k * 40) % 360
            for s, off in ((0, -1), (180, 1)): cv2.ellipse(m2 if q > .02 else m, (int((cx + off * 30 * q) * S_), int((cy + off * 13 * q) * S_)), (62 * S_, 62 * S_), 0, an + s + 16 * q + 4, an + s + 180 - 38 * q - (4 if q < .02 else 0), 255, 13, cv2.LINE_AA, SH_)
        _blend(a, m, "#6EC3C9", .95, (0, 0, W, H)); _blend(a, m2, YEL, 1, (0, 0, W, H))
    def text(self, im, d, t, dur): big_text(im, "THE POLAR VORTEX BREAKS IN", 90, 96, 84, "#FFFFFF", fade(t, .05, .2)); big_text(im, f"{self.n} of 31", W - 90, 96, 110, YEL, fade(t, self.tb, .2), "rm"); put(im, T("each ring is one forecast, to the end of January", BOLD, 42, INK2), 94, 180, fade(t, .3, .3), "lm")

# ---------------------------------------------------------------- our call
class MidMap(Geo):
    """The middle of the 31 forecasts, running forward: five-day average against normal."""
    credit = GEFS_CR
    def __init__(self, cams, t0, t1, d0=None, d1=None, leg=True, **kw): super().__init__("canada", cams, **kw); self.leg = leg; self.t0, self.t1, self.d0, self.d1 = t0, t1, d0, d1
    def base(self, t, dur):
        A = cached("midA", lambda: np.load(A5 + "/mid.npy").astype(np.float32)); I = cached("midI", lambda: json.load(open(A5 + "/mid.json"))); s = D.fromisoformat(I["start"]); a, b = [(d - s).days if d else e for d, e in ((self.d0, 0), (self.d1, I["n"] - 1))]; q = a + (b - a) * min(1, max(0, (t - self.t0) / (self.t1 - self.t0))); q = min(max(q, 0), I["n"] - 1.001); i = int(q); f = q - i; v = A[i] * (1 - f) + A[i + 1] * f; self._d = s + dt.timedelta(days=q); c = lut(AP, -14, 16)[np.clip((v + 14) / 30 * 1023, 0, 1023).astype(np.int32)]; bx = [z / 4 for z in self._b]; im = Image.fromarray(c).resize((W, H), Image.BICUBIC, box=bx)
        M = cached("maskI", lambda: {k: Image.fromarray(v) for k, v in masks().items() if k in ("ca", "land", "ln")}); bg = Image.new("RGB", (W, H), DARK); bg.paste(SLATE, (0, 0), M["land"].resize((W, H), Image.BILINEAR, box=self._b)); bg.paste(im, (0, 0), M["ca"].resize((W, H), Image.BILINEAR, box=self._b)); bg.paste("#FFFFFF", (0, 0), M["ln"].resize((W, H), Image.BILINEAR, box=self._b).point(lambda z: int(z * .85))); return bg
    def frame(self, t, dur):
        im = super().frame(t, dur); e = self._d; put(im, boxed(f"{e:%b} {e.day}".upper(), BLACK, 92, "#0F1C2E", YEL, pad=(34, 8), radius=18, alpha=255), W - 60, 60, fade(t, .1, .25), "rt"); cols = ["#%02X%02X%02X" % tuple(lut(AP, -14, 16)[int((v + 14) / 30 * 1023)]) for v in np.arange(-9, 11.1, 2)]; (paste(im, bar_legend(cols, ["−10", "−5", "Normal", "+5", "+10"], "Degrees from normal, middle forecast", w=620), (64, H - 210), fade(t, .2)) if self.leg else None); return im
REG = (("B.C.", ("Vancouver", "Victoria", "Abbotsford", "Nanaimo", "Whistler", "Kelowna", "Kamloops", "Penticton", "Cranbrook", "Prince George", "Terrace", "Dawson Creek", "Fort St. John", "Fort Nelson")),
       ("ALBERTA", ("Calgary", "Edmonton", "Red Deer", "Lethbridge", "Medicine Hat", "Grande Prairie", "Fort McMurray", "Lloydminster", "High Level", "Banff", "Jasper")),
       ("SASK. · MANITOBA", ("Saskatoon", "Regina", "Moose Jaw", "Prince Albert", "Swift Current", "Yorkton", "Estevan", "La Ronge", "Winnipeg", "Brandon", "The Pas", "Thompson", "Churchill")),
       ("ONTARIO", ("Toronto", "Ottawa", "Hamilton", "London", "Windsor", "Kingston", "Sudbury", "North Bay", "Sault Ste. Marie", "Timmins", "Thunder Bay", "Kenora", "Red Lake", "Moosonee")),
       ("QUEBEC · ATLANTIC", ("Montreal", "Quebec City", "Sherbrooke", "Trois-Rivières", "Saguenay", "Halifax", "Sydney", "Moncton", "Saint John", "Fredericton", "Charlottetown", "St. John's", "Gander", "Goose Bay")),
       ("THE NORTH", ("Whitehorse", "Dawson City", "Watson Lake", "Old Crow", "Yellowknife", "Hay River", "Fort Simpson", "Norman Wells", "Inuvik", "Cambridge Bay", "Rankin Inlet", "Iqaluit")))
def odds_all():
    def mk(): O = json.load(open(f"{DATA5}/other_places_{RUN}.json")); return {**{k: v["cold"] for k, v in O.items()}, **CH5["cold"]}
    return cached("oddsall", mk)
class Everyone(Plot):
    """Every place we worked out, by region: forecasts out of 31 with a cold week."""
    credit = GEFS_CR
    def __init__(self, t0=.2, d=1.6, title="FIND YOUR TOWN", t_q=None, q=None): self.t0, self.d, self.ttl, self.tq, self.q = t0, d, title, t_q, q
    CW6, X6 = 309, 33
    def shapes(self, a, t, dur):
        O = odds_all()
        for i, (h, L) in enumerate(REG):
            x = self.X6 + i * self.CW6; rect(a, x, 170, x + self.CW6 - 14, 222, "#254566", fade(t, self.t0 + i * .1, .2), r=10)
            for j, c in enumerate(L):
                p = fade(t, self.t0 + .1 + i * .1 + j * self.d / 20, .2); y = 256 + j * 48; n = O[c]; col = "#%02X%02X%02X" % tuple(lut(CP, 0, .7)[int(min(.69, n / 31) / .7 * 1023)]); rect(a, x + 229, y - 20, x + 295, y + 20, col, p, r=10)
    def text(self, im, d, t, dur):
        O = odds_all(); big_text(im, self.ttl, 34, 84, 96, "#FFFFFF", fade(t, .05, .2)); put(im, T(f"NOAA, {RUN_TXT.title()}: forecasts out of 31 with a cold week by January 30", BOLD, 31, INK2), W - 34, 58, fade(t, .2, .3), "rm"); put(im, T("0 = none · 15 or 16 = a coin flip", BOLD, 36, INK2), W - 34, 110, fade(t, .4, .3), "rm")
        for i, (h, L) in enumerate(REG):
            x = self.X6 + i * self.CW6; put(im, T(h, BLACK, 29, CREAM), x + (self.CW6 - 14) / 2, 196, fade(t, self.t0 + i * .1, .2))
            for j, c in enumerate(L):
                p = fade(t, self.t0 + .1 + i * .1 + j * self.d / 20, .2); y = 256 + j * 48; n = O[c]; put(im, T(NICE.get(c, c), BOLD, 32, CREAM), x + 4, y, p, "lm"); put(im, T(str(n), BLACK, 34, "#0F1C2E" if 3 < n < 11 else "#FFFFFF"), x + 262, y, p)
        if self.q: put(im, boxed(self.q, BLACK, 78, "#0F1C2E", YEL, pad=(34, 10), radius=18, alpha=255), W / 2, H - 112, fade(t, self.tq, .25))
class DatePage(Visual):
    """A calendar page drops in."""
    def __init__(self, key, mon, day, text, t0=.3, t_text=1.0): self.key, self.m, self.d_, self.text, self.t0, self.tt = key, mon, day, text, t0, t_text; self.credit = "Background: " + PHOTO[key]["credit"]
    def frame(self, t, dur):
        im = camera(blur_bg(self.key, .5), t, dur, 1.0, 1.08, fast=True)
        def mk():
            p = Image.new("RGBA", (560, 600), (0, 0, 0, 0)); d = ImageDraw.Draw(p); d.rounded_rectangle((0, 0, 559, 599), radius=36, fill="#F7F4EC"); d.rounded_rectangle((0, 0, 559, 190), radius=36, fill="#D8421B"); d.rectangle((0, 120, 559, 190), fill="#D8421B"); d.text((280, 98), self.m, font=font(BLACK, 84), fill="#FFFFFF", anchor="mm"); d.text((280, 392), self.d_, font=font(BLACK, 340), fill="#0F1C2E", anchor="mm"); return p
        p = out_back((t - self.t0) / .45) if t > self.t0 else 0
        if p > 0: paste(im, cached(("page", self.m, self.d_), mk), (180, 240 - 700 * (1 - min(1, p)) + 24 * max(0, p - 1)), 1)
        q = text_tile(self.text, font(BLACK, 96), "#FFFFFF", maxw=980, align="left", spacing=1.08, halo="#04090F", hw=7); put(im, q, 820, H / 2, fade(t, self.tt, .3), "lm"); return im
class End5(Map5):
    """End screen: the real chance map behind room for one video and the subscribe button."""
    credit = GEFS_CR
    def __init__(self, t0=.4): super().__init__(lambda: chance_plate("month"), [(0, 57, -97, 6600), (12, 55, -101, 5600)]); self.t0 = t0
    def frame(self, t, dur):
        im = Image.blend(super().frame(t, dur), Image.new("RGB", (W, H), "#07101C"), .55); a = fade(t, self.t0); big_text(im, "TRUE WEST CANADA", W / 2, 130, 104, "#FFFFFF", fade(t, .1), "mm")
        if a > 0:
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); d.rounded_rectangle((160, 300, 1064, 808), radius=18, outline=(255, 221, 51, int(230 * a)), width=6, fill=(8, 14, 24, int(150 * a))); d.text((612, 554), "WATCH NEXT", font=font(BLACK, 56), fill=(255, 255, 255, int(255 * a)), anchor="mm"); d.ellipse((1280, 374, 1640, 734), outline=(255, 221, 51, int(230 * a)), width=6, fill=(8, 14, 24, int(150 * a))); d.text((1460, 554), "SUBSCRIBE", font=font(BLACK, 46), fill=(255, 255, 255, int(255 * a)), anchor="mm"); im.paste(ov, (0, 0), ov)
        put(im, T("The odds move. We’ll climb this map again.", BLACK, 60, CREAM, halo="#04090F", hw=6), W / 2, 930, fade(t, self.t0 + .5)); return im

# ---------------------------------------------------------------- photos, clips and small helpers
if os.path.exists(VID + "/photos.json"):
    for _k, _v in json.load(open(VID + "/photos.json")).items(): PHOTO[_k] = {**_v, "path": VID + "/photos/" + _v["file"]}
if os.path.exists(SP5 + "/clips.json"): PHOTO.update(json.load(open(SP5 + "/clips.json")))
_photo_frame = Photo.frame
def _media_frame(self, t, dur):
    """Photos move by camera; clips play."""
    m = PHOTO[self.key]
    if "clip" not in m: return _photo_frame(self, t, dur)
    k = int((m.get("t0", 0) + t * m.get("speed", 1)) * m.get("fps", 30)); n = m["n"]; k = k if k < n else max(0, 2 * n - 2 - k); im = Image.open(f"{m['clip']}/{k:05d}.jpg").convert("RGB")
    if im.size != (W, H): im = cover(im, (W, H))
    if self.z != (1.0, 1.0): im = camera(im, t, dur, self.z[0], self.z[1], self.c0, self.c1)
    if self.dark: im = Image.blend(im, Image.new("RGB", (W, H), NAVY), self.dark)
    if self.over: self.over(im, t, dur)
    return im
Photo.frame = _media_frame
def words(items, x=80, y=None, anchor="lm", shade=True):
    """Big words over a picture: [(time, text, size, colour)], one under the other."""
    def f(im, t, dur):
        if shade: paste(im, shade_bottom(), (0, 0), 1); paste(im, shade_left(), (0, 0), .6)
        yy = y if y is not None else H - 70 - sum(int(z * 1.12) for _, _, z, _ in items)
        for t0, s, z, c in items: p = out_back((t - t0) / .3) if t > t0 else 0; big_text(im, s, x - 30 * (1 - min(1, p)), yy + z * .56, z, c, fade(t, t0, .16), anchor, max(6, int(z * .055))); yy += int(z * 1.12)
    return f
class LadderBig(Visual):
    """The ladder in the middle of the screen: seven names known, six still hidden."""
    credit = GEFS_CR
    def __init__(self, known=7, t_known=.1, t_left=1.0, pill=None, t_pill=0): self.k, self.t1, self.t2, self.pill, self.tp = known, t_known, t_left, pill, t_pill
    def frame(self, t, dur):
        a = navy().copy(); x0, w, h, g, yb = 560, 800, 62, 73, 1000; z = 1
        for x in (x0 - 16, x0 + w + 16): line(a, [(x, yb + 44), (x, yb - 12 * g - 44)], "#8FA6B8", 10)
        for i, c in enumerate(LADDER):
            y = yb - i * g; kn = i < self.k; p = ease((t - self.t1 - i * .03) / .2); b = .5 + .5 * math.sin(t * 6 - i) if not kn and t > self.t2 else 0; rect(a, x0, y - h / 2, x0 + w, y + h / 2, "#21405F" if kn else "#142740", p, r=14)
            if b: rect(a, x0, y - h / 2, x0 + w, y + h / 2, YEL, .28 * b, r=14)
        im = Image.fromarray(a)
        for i, c in enumerate(LADDER):
            y = yb - i * g; p = fade(t, self.t1 + i * .03, .2)
            if i < self.k: put(im, T(NICE.get(c, c), BLACK, 42, CREAM), x0 + 28, y, p, "lm"); put(im, T(SPOKEN[c], BLACK, 40, ICE2), x0 + w - 28, y, p, "rm")
            else: put(im, T("?", BLACK, 46, YEL if t > self.t2 else "#7F97AB"), x0 + w / 2, y, p)
        big_text(im, f"{self.k}", 270, 700, 260, "#FFFFFF", fade(t, self.t1, .2), "mm"); put(im, T("DOWN", BLACK, 70, CREAM), 270, 860, fade(t, self.t1, .2)); big_text(im, f"{13 - self.k}", 1650, 300, 260, YEL, fade(t, self.t2, .2), "mm"); put(im, T("TO GO", BLACK, 70, CREAM), 1650, 460, fade(t, self.t2, .2))
        return im
class Recap(Map5):
    """The chance map again, with the odds of the four Prairie cities."""
    credit = GEFS_CR
    def __init__(self, t_most, t_third, t_half, cams=None): super().__init__(lambda: chance_plate("month"), cams or [(0, 59, -97, 6700), (2.6, 58, -98, 6300), (6, 53.2, -106, 3300)]); self.a, self.b, self.c = t_most, t_third, t_half
    def frame(self, t, dur):
        im = super().frame(t, dur); q = 1 - fade(t, self.b - .5, .3)
        for s, la, lo, z in (("LONG ODDS", 53.5, -84, 120), ("LONG ODDS", 65.5, -108, 90)): x, y = self.scr(la, lo); big_text(im, s, x, y, z, "#FFFFFF", fade(t, self.a, .2) * q, "mm")
        for c, t0, s, dx, an, dy in (("Calgary", self.b, "1 in 3", -30, "rm", 46), ("Edmonton", self.b + .2, "1 in 3", -30, "rm", -46), ("Regina", self.c, "1 in 2", 30, "lm", 46), ("Saskatoon", self.c + .2, "1 in 2", 30, "lm", -46)):
            if t < t0: continue
            x, y = city_xy(self, c); a = np.asarray(im).copy(); dot(a, x, y, 14 * out_back((t - t0) / .3), YEL if s == "1 in 2" else "#FFFFFF", 1, ring="#04090F", rw=5); im = Image.fromarray(a); al = fade(t, t0, .15); big_text(im, s, x + dx, y + dy - 26, 88, YEL if s == "1 in 2" else "#FFFFFF", al, an, 8); put(im, T(NICE.get(c, c), BLACK, 44, CREAM, halo="#04090F", hw=6), x + dx, y + dy + 38, al, an)
        return im
class Small(Visual):
    """A very small number, shown as large as it is."""
    def __init__(self, key, t0=.3, t_note=1.2): self.key, self.t0, self.tn = key, t0, t_note; self.credit = "36 breakdowns of the polar vortex since the 1950s and Prairie airport records (NOAA, Environment Canada) · analysis: True West Canada"
    def frame(self, t, dur): im = camera(blur_bg(self.key, .5), t, dur, 1.0, 1.1, fast=True); big_text(im, "AFTER 36 PAST BREAKDOWNS", W / 2, 230, 100, "#FFFFFF", fade(t, .05, .2), "mm"); big_text(im, "LESS THAN 1 °C", W / 2, 440, 210, YEL, fade(t, self.t0, .2), "mm"); big_text(im, "colder on the Prairies", W / 2, 640, 96, "#FFFFFF", fade(t, self.t0 + .3, .2), "mm"); put(im, T("average of the six weeks that followed, against the same dates without one", BOLD, 40, CREAM, halo="#04090F", hw=5), W / 2, 770, fade(t, self.tn, .3)); return im
class TagMap(TempMap):
    """One of the 31 forecasts, with its label."""
    def __init__(self, tag, *a, **k): super().__init__(*a, **k); self.tag = tag
    def frame(self, t, dur): im = super().frame(t, dur); put(im, boxed(self.tag, BLACK, 60, "#0F1C2E", YEL, pad=(26, 6), radius=14, alpha=255), 64, 54, fade(t, .1, .2), "lt"); return im
class Phone(Visual):
    """The public alert of 13 January 2024 on a drawn phone."""
    def __init__(self, key, t_day, t_alert): self.key, self.td, self.ta = key, t_day, t_alert; self.credit = "Drawn phone, words of the alert as quoted by CBC News  ·  background: " + PHOTO[key]["credit"]
    def frame(self, t, dur): im = camera(blur_bg(self.key, .42), t, dur, 1.0, 1.08, fast=True); alert(im, t, dur, .1, self.ta); big_text(im, "SATURDAY,", 90, 400, 120, "#FFFFFF", fade(t, self.td, .2)); big_text(im, "JANUARY 13", 90, 540, 120, "#FFFFFF", fade(t, self.td + .1, .2)); big_text(im, "6:44 PM", 90, 720, 170, YEL, fade(t, self.td + .5, .2)); return im

class Storm(Photo):
    """The Christmas Day storm over Nova Scotia, real satellite pictures, with Halifax marked."""
    def __init__(self, t_near, t_kinds, **k): super().__init__("storm", z=(1.0, 1.0), **k); self.tn, self.tk = t_near, t_kinds
    def frame(self, t, dur):
        im = super().frame(t, dur); paste(im, shade_bottom(), (0, 0), 1); x, y = 1920 * (.5 + self.pos()[0]), 1080 * (.5 + self.pos()[1]); a = np.asarray(im).copy(); ph = (t * .8) % 1; m = np.zeros((H, W), np.uint8); cv2.circle(m, (int(x * S_), int(y * S_)), int((16 + 60 * ph) * S_), int(255 * (1 - ph)), 6, cv2.LINE_AA, SH_); _blend(a, m, YEL, 1, (0, 0, W, H)); dot(a, x, y, 14, YEL, 1, ring="#04090F", rw=5); im = Image.fromarray(a); put(im, T("HALIFAX", BLACK, 54, "#FFFFFF", halo="#04090F", hw=7), x + 34, y, fade(t, .1), "lm")
        put(im, boxed("CHRISTMAS DAY 2026 · 66 mm, up to +14 °C", BLACK, 50, "#0F1C2E", YEL, pad=(24, 6), radius=14, alpha=255), 60, 54, fade(t, .5, .2), "lt"); big_text(im, "CLOSER TO FREEZING", 60, 860, 104, "#FFFFFF", fade(t, self.tn, .2)); big_text(im, "SNOW · RAIN · FREEZING RAIN", 60, 974, 84, YEL, fade(t, self.tk, .2)); return im
    def pos(self): return cached("hfxpos", lambda: (lambda x, y: (float(x) / 3840 - .5, float(y) / 2160 - .5))(*MP.topx("atl", 44.88, -63.51)))
MP.MAPS["atl"] = ("+proj=lcc +lat_1=40 +lat_2=52 +lat_0=45.2 +lon_0=-61.5 +R=6371000", 0, 0, 3300e3)
class Sky(Photo):
    """Real satellite pictures of Canada over Christmas."""
    def __init__(self, t_txt, **k): super().__init__("sky", z=(1.0, 1.05), **k); self.tt = t_txt
    def frame(self, t, dur): im = super().frame(t, dur); paste(im, shade_left(), (0, 0), .8); big_text(im, "NOAA", 80, 440, 260, "#FFFFFF", fade(t, .05, .2)); big_text(im, "the American weather agency", 88, 610, 72, YEL, fade(t, self.tt, .2)); return im

class Quote5(Photo):
    """Who says it first, then the words as they are spoken."""
    def __init__(self, key, who, role, text, t_from, t_to, **k): super().__init__(key, dark=.5, **k); self.w, self.r_, self.x, self.a, self.b = who, role, text.split(), t_from, t_to
    def frame(self, t, dur):
        im = super().frame(t, dur); big_text(im, self.w, 110, 190, 120, "#FFFFFF", fade(t, .05, .2)); put(im, T(self.r_, BOLD, 46, YEL, halo="#04090F", hw=5), 114, 290, fade(t, .3, .25), "lm"); f = font(BLACK, 108); d = ImageDraw.Draw(im); x, y, n = 110, 460, len(self.x); sp = d.textlength(" ", font=f)
        for i, w in enumerate(self.x):
            s_ = ("“" if i == 0 else "") + w + ("”" if i == n - 1 else ""); L = d.textlength(s_, font=f)
            if x + L > 1810: x, y = 110, y + 138
            al = fade(t, self.a + (self.b - self.a) * i / n, .14)
            if al > 0: put(im, T(s_, BLACK, 108, "#FFFFFF", halo="#04090F", hw=7), x - 15, y, al, "lm")
            x += L + sp
        return im
class Pano(Visual):
    """A slow pan along a very wide photo."""
    def __init__(self, key, a, b, over=None): self.key, self.a, self.b, self.over = key, a, b, over; self.credit = PHOTO[key]["credit"]
    def frame(self, t, dur):
        q = cached(("pano", self.key), lambda: (lambda z: z.resize((round(z.width * 1130 / z.height), 1130), Image.LANCZOS))(Image.open(PHOTO[self.key]["path"]).convert("RGB"))); e = t / max(dur, .1); vw = 1130 * 16 / 9; x0 = (q.width - vw) * (self.a + (self.b - self.a) * e); im = q.resize((W, H), Image.BILINEAR, box=(x0, 0, x0 + vw, 1130))
        if self.over: self.over(im, t, dur)
        return im
