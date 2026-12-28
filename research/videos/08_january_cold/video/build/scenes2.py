"""Scenes added for the longer version (more than ten minutes). Same look as scenes.py: blue = cold, orange = mild, yellow = the thing to read. Numbers come from assets/long.json (data_long.py)."""
from scenes import *
import scenes as S1
from scenes import _blend
L5 = json.load(open(A5 + "/long.json")) if os.path.exists(A5 + "/long.json") else {}
VER = f"31 versions of NOAA’s GEFS forecast from {RUN_D:%b} {RUN_D.day}, 2026 (public domain), corrected with each city’s recent error · analysis: True West Canada"
REC = "Airport records since 1951: Environment Canada, via NOAA · a cold week = 7 days at least 5 °C below the 1991–2020 normal, January 1–30 · analysis: True West Canada"
def pop(t, t0, d=.35): return out_back((t - t0) / d) if t > t0 else 0
def head(im, t, a, b=None, t0=.05, size=100, y=110): big_text(im, a, 90, y, size, "#FFFFFF", fade(t, t0, .25)); (put(im, T(b, BOLD, 40, INK2), 94, y + 88, fade(t, t0 + .2, .3), "lm") if b else None)
def tag(im, s, x, y, a, size=60, anchor="mm", fill="#0F1C2E", bg=YEL): put(im, boxed(s, BLACK, size, fill, bg, pad=(int(size * .45), int(size * .12)), radius=16, alpha=255), x, y, a, anchor)

# ---------------------------------------------------------------- the answer
class NoneWall(Wall):
    """All 31 versions over the whole month: each small map shows the coldest seven days of January 1-30. Ten never bring a cold week to any of the 13 cities."""
    credit = "31 versions of NOAA’s GEFS forecast of Dec 27, 2026 (public domain): coldest 7-day average of January 1–30 against normal · dots: our 13 cities · analysis: True West Canada"
    def __init__(self, t_ten, t_names): self.t10, self.tn = t_ten, t_names
    def tiles1(self):
        def mk():
            v = np.load(A5 + "/month_min.npy").astype(np.float32); L = lut(AP, -14, 16); M = masks(); s = (self.CW, self.CH); C = self.CROP; cr = lambda q: q[C[1]:C[3], C[0]:C[2]]; sm = lambda k: cv2.resize(cr(M[k]), s, interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255; ca, land, ln = sm("ca"), sm("land"), sm("ln"); base = rgb("#101F34") * (1 - land) + rgb("#1A2B42") * land; out = []
            for i in range(31): g = v[i]; z = MP.MW / g.shape[1]; f = cv2.warpAffine(g, np.array([[z / (C[2] - C[0]) * s[0], 0, -C[0] / (C[2] - C[0]) * s[0]], [0, z / (C[3] - C[1]) * s[1], -C[1] / (C[3] - C[1]) * s[1]]], np.float32), s, flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); c = L[np.clip((f + 14) / 30 * 1023, 0, 1023).astype(np.int32)]; a = base * (1 - ca) + c * ca; out.append((a * (1 - ln * .35) + 255 * ln * .35).astype(np.uint8))
            return out
        return cached("wallmonth", mk)
    def frame(self, t, dur):
        im = Image.fromarray(navy()); A = self.tiles1(); a = np.asarray(im).copy(); hl = ease((t - self.t10) / .45); ten = L5["none_versions"]; C = self.CROP
        for i in sorted(range(31), key=lambda i: i in ten):
            p = out_back((t + .3 - i * .012) / .35) if t + .3 > i * .012 else 0; on = i in ten; j = ten.index(i) if on else 0; k = pop(t, self.t10 + j * .05, .3) if on else 0; z = max(.02, p) * (1 + (.13 * min(1.1, k) if on else -.06 * hl)); x, y = self.cell(i); w, h = max(2, int(self.CW * z)), max(2, int(self.CH * z)); c = cv2.resize(A[i], (w, h), interpolation=cv2.INTER_LINEAR if z > 1 else cv2.INTER_AREA)
            if not on and hl > 0: c = (c * (1 - .62 * hl)).astype(np.uint8)
            cx, cy = int(x + self.CW / 2 - w / 2), int(y + self.CH / 2 - h / 2)
            if on and k > 0: b = 7; cv2.rectangle(a, (max(0, cx - b), max(0, cy - b)), (cx + w + b - 1, cy + h + b - 1), tuple(int(v) for v in rgb(YEL)), -1)
            x0, y0 = max(0, cx), max(0, cy); y1, x1 = min(H, cy + h), min(W, cx + w); a[y0:y1, x0:x1] = c[y0 - cy:y1 - cy, x0 - cx:x1 - cx]
            if on and k > .6:
                for n in CITY: X, Y = MP.topx("canada", *CITY[n]); dot(a, cx + (float(X) - C[0]) / (C[2] - C[0]) * w, cy + (float(Y) - C[1]) / (C[3] - C[1]) * h, 6, "#FFFFFF", 1, ring="#04090F", rw=2)
        im = Image.fromarray(a); put(im, T("THE WHOLE MONTH", BLACK, 72, CREAM), 30, 66, fade(t, .05, .2), "lm"); tag(im, "JANUARY 1–30", W - 34, 66, fade(t, .1, .2), 58, "rm")
        s = ease((t - self.t10) / .3); put(im, T("10", BLACK, 250, HOT), 330, 900, s, "rm"); put(im, T("of 31: no cold week", BLACK, 76, CREAM), 365, 868, s, "lm"); put(im, T("in any of our 13 cities, all January", BOLD, 44, INK2), 368, 944, s, "lm")
        for k, (n, t0) in enumerate(zip(("TORONTO", "WINNIPEG", "SASKATOON"), self.tn)): tag(im, f"{n}: NONE", W - 40, 838 + k * 78, fade(t, t0, .15), 46, "rm", "#FFFFFF", "#C9430F")
        return im
class Years(Plot):
    """Every January since 1951: how many of the 13 cities had a cold week."""
    credit = REC
    def __init__(self, t0, t_hl, t_mid=None): self.t0, self.th, self.tm = t0, t_hl, t_mid
    def shapes(self, a, t, dur):
        Y = L5["years"]; self.X = lambda y: 150 + (y - 1951) * 21.6; self.V = lambda v: 890 - v * 44; hl = ease((t - self.th) / .3) if self.th is not None else 0
        for v in (0, 5, 10): line(a, [(140, self.V(v)), (1800, self.V(v))], GRID, 2)
        for y, v in Y.items():
            y = int(y); p = ease((t - self.t0 - (y - 1951) * .011) / .3); rect(a, self.X(y) - 8, self.V(v * p), self.X(y) + 8, self.V(0), ICE, (1 - .62 * hl), r=5) if v and p > 0 else None
            if v == 0 and t > self.t0 + .9: q = pop(t, self.th if self.th is not None else 1e9); dot(a, self.X(y), self.V(0), 9 + 9 * q, YEL if q > 0 else HOT, 1, ring="#0F1C2E", rw=4); (line(a, [(self.X(y), self.V(0) - 20), (self.X(y), self.V(13.2) + 60)], YEL, 5, q) if q > 0 else None)
        if self.tm is not None and t > self.tm: line(a, [(140, self.V(8)), (140 + 1660 * ease((t - self.tm) / .6), self.V(8))], YEL, 8, dash=(26, 14))
    def text(self, im, d, t, dur):
        for v in (0, 5, 10): d.text((118, self.V(v)), str(v), font=font(BOLD, 36), fill=INK2, anchor="rm")
        for y in (1951, 1960, 1970, 1980, 1990, 2000, 2010, 2020): d.text((self.X(y), 912), str(y), font=font(BOLD, 34), fill=INK2, anchor="mt")
        head(im, t, "76 JANUARYS, 13 CITIES", "how many of the 13 cities had a cold week, January by January, 1951 to 2026")
        if self.th is not None:
            for y in (2001, 2023): tag(im, str(y), self.X(y), self.V(13.2) + 30, fade(t, self.th + (.15 if y == 2023 else 0), .15), 62)
            big_text(im, "NONE: TWICE", 590, 326, 124, YEL, fade(t, self.th + .3, .2), "mm")
class SixWinters(Visual):
    """Six calendar pages, still face down: the test that comes at the end."""
    def __init__(self, key, t_q): self.key, self.tq = key, t_q; self.credit = "Background: " + PHOTO[key]["credit"]
    def frame(self, t, dur):
        im = camera(blur_bg(self.key, .55), t, dur, 1.0, 1.08, fast=True)
        def mk(y): p = Image.new("RGBA", (250, 280), (0, 0, 0, 0)); d = ImageDraw.Draw(p); d.rounded_rectangle((0, 0, 249, 279), radius=22, fill="#F7F4EC"); d.rounded_rectangle((0, 0, 249, 92), radius=22, fill="#D8421B"); d.rectangle((0, 60, 249, 92), fill="#D8421B"); d.text((125, 46), "JANUARY", font=font(BLACK, 40), fill="#FFFFFF", anchor="mm"); d.text((125, 184), str(y), font=font(BLACK, 88), fill="#0F1C2E", anchor="mm"); return p
        for k in range(6):
            p = pop(t, .1 + k * .12, .4)
            if p > 0: paste(im, cached(("wp", k), lambda k=k: mk(2021 + k)), (128 + k * 280, 250 - 340 * (1 - min(1, p)) + 18 * max(0, p - 1)), 1)
        big_text(im, "CAN YOU TRUST IT?", W / 2, 730, 170, YEL, fade(t, self.tq, .2), "mm"); put(im, T("the same forecast, checked against six real winters", BOLD, 50, CREAM, halo="#04090F", hw=5), W / 2, 870, fade(t, min(1.0, self.tq + .3), .25)); return im

# ---------------------------------------------------------------- the climb
class Eight(Plot):
    """A usual January: 8 of the 13 cities."""
    credit = REC + " · middle of 1951–2026"
    def __init__(self, t0, t8): self.t0, self.t8 = t0, t8
    def shapes(self, a, t, dur):
        for k in range(13):
            p = pop(t, self.t0 + k * .03, .3); x = 240 + k * 120; q = pop(t, self.t8 + k * .06, .3) if k < 8 else 0
            if p > 0: dot(a, x, 520, 46 * min(1.1, p), "#FFFFFF", .18)
            if q > 0: dot(a, x, 520, 50 * q, ICE, 1, ring="#FFFFFF", rw=4)
    def text(self, im, d, t, dur): big_text(im, "A USUAL JANUARY", W / 2, 250, 130, "#FFFFFF", fade(t, .05, .2), "mm"); big_text(im, "8 of 13", W / 2, 720, 210, YEL, fade(t, self.t8 + .2, .2), "mm"); put(im, T("cities get a cold week", BLACK, 64, CREAM), W / 2, 870, fade(t, self.t8 + .4, .2))
class RungU(Rung):
    """A rung with the usual odds next to this January's."""
    def __init__(self, city, key, usual=None, t_us=1e9, **kw): super().__init__(city, key, **kw); self.us, self.tu = usual, t_us
    def frame(self, t, dur):
        im = super().frame(t, dur)
        if self.us and t > self.tu:
            a = np.asarray(im).copy(); al = fade(t, self.tu, .2); rect(a, 960, 632, 1452, 852, "#04090F", .66 * al, r=26); im = Image.fromarray(a); put(im, T("USUAL JANUARY", BLACK, 40, CREAM), 1206, 680, al); big_text(im, self.us, 1206, 772, 118, ICE2, al, "mm", 7)
        return im
class Highs(Plot):
    """Toronto: the highest temperature of every day in December so far."""
    credit = "Environment Canada, Toronto Pearson airport: highest temperature of the day, December 1–27, 2026"
    def __init__(self, t0, d, t_tag): self.t0, self.d, self.tt = t0, d, t_tag
    def shapes(self, a, t, dur):
        V = L5["tor_highs"]; self.X = lambda k: 236 + k * 57; self.Y = lambda v: 820 - v * 33
        for v in (5, 10, 15): line(a, [(200, self.Y(v)), (1760, self.Y(v))], GRID, 2)
        for k, v in enumerate(V): p = out_back((t - self.t0 - k * self.d / 27) / .3) if t > self.t0 + k * self.d / 27 else 0; rect(a, self.X(k) - 22, self.Y(max(v, .35) * p), self.X(k) + 22, self.Y(0), HOT, 1, r=6) if p > 0 else None
        line(a, [(200, self.Y(0)), (1760, self.Y(0))], ICE2, 8)
    def text(self, im, d, t, dur):
        V = L5["tor_highs"]; head(im, t, "TORONTO, DECEMBER 1 TO 27", "highest temperature of each day")
        for v in (5, 10, 15): d.text((184, self.Y(v)), f"{v}°", font=font(BOLD, 36), fill=INK2, anchor="rm")
        put(im, T("0 °C", BLACK, 44, ICE2), 184, self.Y(0), 1, "rm")
        for k in (0, 6, 13, 20, 26): put(im, T(f"Dec {k + 1}", BOLD, 34, INK2), self.X(k), 862, fade(t, .2, .2))
        k = V.index(max(V)); put(im, T(f"{V[k]:.1f}°".replace(".", "."), BLACK, 46, CREAM), self.X(k), self.Y(V[k]) - 34, fade(t, self.t0 + self.d * k / 27 + .3, .2)); tag(im, "EVERY DAY ABOVE FREEZING", W / 2 + 60, 966, fade(t, self.tt, .2), 70)
class Count(Visual):
    """A number out of 31, as dots over a soft picture."""
    def __init__(self, key, n, big, small, t0, col=HOT, head_=None, credit=None, t_txt=None): self.key, self.n, self.b, self.s, self.t0, self.col, self.h, self.tx = key, n, big, small, t0, col, head_, t_txt if t_txt is not None else t0 + .2; self.credit = credit or VER
    def frame(self, t, dur):
        im = camera(blur_bg(self.key, .58), t, dur, 1.0, 1.08, fast=True); a = np.asarray(im).copy()
        for k in range(31):
            p = pop(t, .03 + k * .008, .25); x, y = 218 + (k % 16) * 99 + (49 if k >= 16 else 0), 500 + (k // 16) * 104; q = pop(t, self.t0 + k * .035, .28) if k < self.n else 0
            if p > 0: dot(a, x, y, 34 * min(1.1, p), "#FFFFFF", .22)
            if q > 0: dot(a, x, y, 40 * q, self.col, 1, ring="#FFFFFF", rw=4)
        im = Image.fromarray(a); (big_text(im, self.h, W / 2, 270, 110, "#FFFFFF", fade(t, .05, .2), "mm") if self.h else None); big_text(im, self.b, W / 2, 770, 180, YEL, fade(t, self.tx, .2), "mm"); put(im, T(self.s, BLACK, 58, CREAM, halo="#04090F", hw=6), W / 2, 906, fade(t, self.tx + .2, .2)); return im
class WarmDays(Visual):
    """Montreal's 15.8 degrees and the only three other December days since 1951 that were as warm."""
    def __init__(self, key, t_val, t_three): self.key, self.tv, self.t3 = key, t_val, t_three; self.credit = "Montréal airport, days in December at or above 15.8 °C since 1951: Environment Canada, via NOAA  ·  background: " + PHOTO[key]["credit"]
    def frame(self, t, dur):
        im = camera(blur_bg(self.key, .5), t, dur, 1.0, 1.08, fast=True); put(im, T("MONTRÉAL, DECEMBER 15, 2026", BLACK, 60, CREAM, halo="#04090F", hw=6), W / 2, 190, fade(t, .05, .2)); big_text(im, "+15.8 °C", W / 2, 370, 260, YEL, fade(t, self.tv, .2), "mm"); put(im, T("as warm in December, since 1951:", BLACK, 54, CREAM, halo="#04090F", hw=6), W / 2, 600, fade(t, self.t3, .2))
        for k, s in enumerate(("DEC 6, 1951", "DEC 6, 2001", "DEC 24, 2015")): p = pop(t, self.t3 + .15 + k * .18, .3); tag(im, s, 420 + k * 540, 740, min(1, p), 66, "mm", "#FFFFFF", "#24507C")
        return im
class Ice(Visual):
    """Thirty centimetres of ice, with a ruler."""
    def __init__(self, key, t_ice, t30): self.key, self.ti, self.t3 = key, t_ice, t30; self.credit = "Ice thickness the canal needs before it opens: CBC News, January 2024  ·  background: " + PHOTO[key]["credit"]
    def frame(self, t, dur):
        im = camera(blur_bg(self.key, .52), t, dur, 1.0, 1.08, fast=True); a = np.asarray(im).copy(); p = ease((t - self.ti) / .9); top = 360; h = int(430 * p)
        if h > 8:
            g = np.linspace(0, 1, h)[:, None, None]; s = (rgb("#EAF8FF") * (1 - g) + rgb("#5FB2EA") * g) * np.ones((h, 1160, 1), np.float32); r = np.random.default_rng(4)
            for _ in range(26): x0, y0 = r.integers(0, 1160), r.integers(0, h); cv2.line(s, (int(x0), int(y0)), (int(x0 + r.integers(-120, 120)), int(y0 + r.integers(-60, 60))), (255, 255, 255), 2, cv2.LINE_AA)
            a[top:top + h, 700:1860] = (a[top:top + h, 700:1860] * .10 + s * .90).astype(np.uint8); w = a[top + h:top + h + 170, 700:1860].astype(np.float32); a[top + h:top + h + 170, 700:1860] = (w * .35 + rgb("#0C2F57") * .65).astype(np.uint8)
            line(a, [(620, top), (620, top + h)], YEL, 12); line(a, [(580, top), (660, top)], YEL, 12); line(a, [(580, top + h), (660, top + h)], YEL, 12)
            for k in range(1, 6): line(a, [(602, top + h * k / 6), (638, top + h * k / 6)], YEL, 6)
        im = Image.fromarray(a); big_text(im, "30 cm", 548, top + 215, 160, YEL, fade(t, self.t3, .2), "rm"); big_text(im, "THE CANAL NEEDS ICE", 90, 130, 110, "#FFFFFF", fade(t, .05, .2)); put(im, T("at least 30 centimetres before anyone skates", BOLD, 44, CREAM, halo="#04090F", hw=5), 94, 232, fade(t, .3, .2), "lm"); return im
class Seasons(Photo):
    """The skateway's last two mild winters."""
    def __init__(self, key, t_a, t_b, **k): super().__init__(key, dark=.35, **k); self.a_, self.b_ = t_a, t_b; self.credit = "Rideau Canal Skateway: CBC News, February 25, 2024  ·  " + PHOTO[key]["credit"]
    def frame(self, t, dur):
        im = super().frame(t, dur); a = np.asarray(im).copy(); al = [fade(t, self.a_, .2), fade(t, self.b_, .2)]
        for i in (0, 1): rect(a, 120 + i * 870, 330, 930 + i * 870, 830, "#081420", .78 * al[i], r=34)
        im = Image.fromarray(a)
        for i, (w, n, s) in enumerate((("WINTER 2022–23", "0", "DAYS: NEVER OPENED"), ("WINTER 2023–24", "10", "DAYS OF SKATING"))): x = 525 + i * 870; put(im, T(w, BLACK, 58, CREAM), x, 400, al[i]); big_text(im, n, x, 570, 290, YEL, al[i], "mm"); put(im, T(s, BLACK, 58, "#FFFFFF"), x, 760, al[i])
        big_text(im, "RIDEAU CANAL SKATEWAY", W / 2, 190, 110, "#FFFFFF", fade(t, .05, .2), "mm"); return im
class Heat(Plot):
    """Winnipeg's heating need this New Year's week against a normal one."""
    credit = "Heating degree days (how far each day stays below 18 °C), December 28 to January 3: middle NOAA forecast against the 1991–2020 normal · analysis: True West Canada"
    def __init__(self, t0, t_n): self.t0, self.tn = t0, t_n
    def shapes(self, a, t, dur):
        n, f = L5["heat"]; self.w = 1500 * f / n; rect(a, 150, 330, 150 + 1500 * ease((t - .1) / .5), 500, ICE, 1, r=14); p = ease((t - self.t0) / .7); rect(a, 150, 620, 150 + self.w * p, 790, HOT, 1, r=14); (rect(a, 150 + self.w, 620, 1650, 790, "#FFFFFF", .10 * p, r=14) if p > .95 else None)
    def text(self, im, d, t, dur): head(im, t, "HEATING IN WINNIPEG", "New Year’s week, December 28 to January 3"); put(im, T("A NORMAL WEEK", BLACK, 56, "#0F1C2E"), 190, 415, fade(t, .4, .2), "lm"); put(im, T("THIS WEEK", BLACK, 56, "#0F1C2E"), 190, 705, fade(t, self.t0 + .3, .2), "lm"); big_text(im, "−30%", 1780, 706, 150, YEL, fade(t, self.tn, .2), "rm"); put(im, T("about 30 per cent less heating", BLACK, 58, CREAM), 150, 890, fade(t, self.tn + .2, .2), "lm")
class Months(Plot):
    """All 31 versions of January as a whole, against normal."""
    credit = VER + " · average of January 1–30"
    def __init__(self, city, t0, tag_, t_tag, d=1.1): self.c, self.t0, self.s, self.tt, self.d = city, t0, tag_, t_tag, d
    def shapes(self, a, t, dur):
        V = L5["month_mean"][self.c][::-1]; self.V = V; k = 300 / max(abs(v) for v in V); self.Y = lambda v: 640 - v * k; self.X = lambda i: 290 + i * 48.5
        for i, v in enumerate(V): p = ease((t - self.t0 - i * self.d / 31) / .3); rect(a, self.X(i) - 19, min(self.Y(0), self.Y(v * p)), self.X(i) + 19, max(self.Y(0), self.Y(v * p)), HOT if v > 0 else ICE, 1, r=6) if p > 0 else None
        line(a, [(250, self.Y(0)), (1790, self.Y(0))], CREAM, 6)
    def text(self, im, d, t, dur): head(im, t, f"{NICE.get(self.c, self.c).upper()}: JANUARY AS A WHOLE", "each bar is one version of the forecast, against a normal January", size=92); put(im, T("NORMAL", BLACK, 36, CREAM), 236, self.Y(0), 1, "rm"); put(im, T(f"+{max(self.V):.0f}°", BLACK, 44, CREAM), self.X(0), self.Y(max(self.V)) - 32, fade(t, self.t0 + .4, .2)); tag(im, self.s, W / 2, 940, fade(t, self.tt, .2), 78)
class Fork(Plot):
    """Calgary: the same 31 versions twice. Twelve with a cold week, twelve with a week above freezing (three have both)."""
    credit = VER + " · the same dot in both rows is the same version"
    def __init__(self, t_cold, t_warm): self.a_, self.b_ = t_cold, t_warm
    def shapes(self, a, t, dur):
        for r, (S_t, t0, col, y) in enumerate(((L5["coldv"]["Calgary"], self.a_, ICE, 400), (L5["above0"]["Calgary"], self.b_, HOT, 740))):
            for k in range(31):
                x = 180 + k * 52; p = pop(t, .05 + k * .008, .25); j = S_t.index(k) if k in S_t else -1; q = pop(t, t0 + j * .05, .28) if j >= 0 else 0
                if p > 0: dot(a, x, y, 19 * min(1.1, p), "#FFFFFF", .20)
                if q > 0: dot(a, x, y, 24 * q, col, 1, ring="#FFFFFF", rw=3)
    def text(self, im, d, t, dur):
        head(im, t, "CALGARY COULD GO EITHER WAY", "31 versions of the same January")
        for y, n, s, t0, col in ((500, 12, "bring a cold week", self.a_, ICE2), (840, 12, "bring a week that averages above 0 °C", self.b_, "#FFB27A")): al = fade(t, t0, .2); big_text(im, str(n), 160, y + 10, 130, "#FFFFFF", al); put(im, T(s, BLACK, 60, col), 350, y + 12, al, "lm")
class SplitDay(Photo):
    """Christmas Eve from space, with the two temperatures of the same day."""
    def __init__(self, t_cold, t_warm, **k): super().__init__("sky", z=(1.0, 1.0), **k); self.a_, self.b_ = t_cold, t_warm; self.credit = "Highest and lowest temperature of December 24, 2026 at both airports: Environment Canada  ·  " + PHOTO["sky"]["credit"].split("motion")[0].rstrip(", ") + " (public domain)"
    def frame(self, t, dur):
        im = super().frame(t, dur); paste(im, shade_bottom(), (0, 0), .8); a = np.asarray(im).copy(); P = []
        for c, t0, col in (("Saskatoon", self.a_, ICE), ("Ottawa", self.b_, HOT)):
            X, Y = MP.topx("canada", *CITY[c]); x, y = float(X) / 2, float(Y) / 2; P.append((x, y)); p = pop(t, t0); ph = (t * .8) % 1
            if p > 0: m = np.zeros((H, W), np.uint8); cv2.circle(m, (int(x * S_), int(y * S_)), int((16 + 60 * ph) * S_), int(255 * (1 - ph)), 6, cv2.LINE_AA, SH_); _blend(a, m, col, 1, (0, 0, W, H)); dot(a, x, y, 17 * p, col, 1, ring="#FFFFFF", rw=5)
        im = Image.fromarray(a); tag(im, "CHRISTMAS EVE 2026", 60, 80, fade(t, .1, .2), 64, "lm")
        for (x, y), c, s, t0, col, an, dx in ((P[0], "SASKATOON", "−27 °C", self.a_, ICE2, "rm", -34), (P[1], "OTTAWA", "+15 °C", self.b_, "#FFB27A", "lm", 34)): al = fade(t, t0, .2); big_text(im, s, x + dx, y - 20, 136, "#FFFFFF", al, an); put(im, T(c, BLACK, 52, col, halo="#04090F", hw=6), x + dx, y + 76, al, an)
        return im
class SixRuns(Plot):
    """Six forecasts in a row: the cold start falls apart, the coin flip stays."""
    credit = "NOAA GEFS forecasts of Dec 22 to 27, 2026 (public domain), 31 versions each: a cold week in Calgary, Edmonton, Regina or Saskatoon by January 26, and in any of 13 cities in January 1–10 · analysis: True West Canada"
    def __init__(self, ts, t_low, rings=()): self.ts, self.tl, self.rings = ts, t_low, rings      # rings: [(time, which forecast)] to point at one number
    def shapes(self, a, t, dur):
        self.X = lambda k: 330 + k * 236; self.Y = lambda v: 890 - v * 27; A, B = L5["six"]["any Alta/Sask city"], L5["six"]["any of 13, Jan 1-10"]; self.A, self.B = A, B
        for v in (0, 10, 20): line(a, [(230, self.Y(v)), (1620, self.Y(v))], GRID, 2)
        line(a, [(230, self.Y(15.5)), (1620, self.Y(15.5))], YEL, 6, dash=(22, 14))
        for V, col, T0 in ((B, HOT, [self.tl + k * .16 for k in range(6)]), (A, ICE, self.ts)):
            pts = [(self.X(k), self.Y(v)) for k, v in enumerate(V)]
            for k in range(1, 6):
                p = ease((t - T0[k]) / .25)
                if p > 0: line(a, [pts[k - 1], (pts[k - 1][0] + (pts[k][0] - pts[k - 1][0]) * p, pts[k - 1][1] + (pts[k][1] - pts[k - 1][1]) * p)], col, 12)
            for k, q in enumerate(pts): z = pop(t, T0[k], .3); dot(a, *q, 25 * z, col, 1, ring="#0F1C2E", rw=5) if z > 0 else None
        for tr, k in self.rings:
            if t > tr: m = np.zeros((H, W), np.uint8); cv2.circle(m, (int(self.X(k) * S_), int((self.Y(A[k]) - 66) * S_)), int(62 * min(1.1, pop(t, tr, .35)) * S_), 255, 9, cv2.LINE_AA, SH_); _blend(a, m, YEL, 1, (0, 0, W, H))
    def text(self, im, d, t, dur):
        head(im, t, "SIX FORECASTS IN A ROW", "versions out of 31 with a cold week, by the day the forecast was made")
        for k in range(6): put(im, T(f"Dec {22 + k}", BOLD, 40, INK2), self.X(k), 946, 1)
        for v in (0, 10, 20): d.text((210, self.Y(v)), str(v), font=font(BOLD, 36), fill=INK2, anchor="rm")
        put(im, T("HALF", BLACK, 40, YEL), 1640, self.Y(15.5), 1, "lm")
        for k in range(6): big_text(im, str(self.A[k]), self.X(k), self.Y(self.A[k]) - 66, 72, "#FFFFFF", fade(t, self.ts[k], .15), "mm", 6); put(im, T(str(self.B[k]), BLACK, 50, "#FFB27A"), self.X(k), self.Y(self.B[k]) - 52, fade(t, self.tl + k * .16, .15))
        put(im, T("Alberta or Saskatchewan, by late January", BLACK, 44, ICE2), 290, self.Y(22.6), fade(t, self.ts[0], .2), "lm"); put(im, T("a cold start, January 1–10,\nin any of 13 cities", BLACK, 42, "#FFB27A", align="left", spacing=1.05), 1090, self.Y(6.0), fade(t, self.tl + .5, .2), "lm")
class UsualNow(Plot):
    """Saskatoon: a usual January against this one."""
    credit = REC + " · this January: NOAA GEFS, Dec 27, 2026"
    def __init__(self, t_now, t_usual): self.a_, self.b_ = t_now, t_usual
    def shapes(self, a, t, dur):
        for y, n, t0 in ((420, 8, self.b_), (740, 5, self.a_)):
            for k in range(10):
                p = pop(t, .05 + k * .02, .25); q = pop(t, t0 + k * .06, .28) if k < n else 0; x = 690 + k * 118
                if p > 0: dot(a, x, y, 40 * min(1.1, p), "#FFFFFF", .18)
                if q > 0: dot(a, x, y, 46 * q, ICE, 1, ring="#FFFFFF", rw=4)
    def text(self, im, d, t, dur):
        head(im, t, "SASKATOON, 10 JANUARYS", "how many bring a cold week")
        for y, a_, b_, t0 in ((420, "USUALLY", "8 in 10", self.b_), (740, "THIS YEAR", "5 in 10", self.a_)): al = fade(t, t0, .2); put(im, T(a_, BLACK, 48, CREAM), 90, y - 62, al, "lm"); big_text(im, b_, 90, y + 26, 120, YEL, al)

# ---------------------------------------------------------------- your town, and what flips the coin
class Towns(Map5):
    """78 more places, each with its own number. Then the camera goes to the highest one."""
    credit = VER
    def __init__(self, t0, named, cams, t_fort=None, t_18=None, t_nan=None, head_=None): super().__init__(lambda: any_dark(), cams); self.t0, self.nm, self.tf, self.t18, self.tn, self.h = t0, named, t_fort, t_18, t_nan, head_
    def frame(self, t, dur):
        im = super().frame(t, dur); a = np.asarray(im).copy(); O = sorted(L5["towns"].items(), key=lambda q: q[1][1]); C = lut(CP, 0, .7)
        for i, (c, (la, lo, n)) in enumerate(O):
            p = pop(t, self.t0 + i * .012, .3); x, y = self.scr(la, lo)
            if p > 0 and -30 < x < W + 30 and -30 < y < H + 30: dot(a, x, y, 15 * min(1.15, p), "#%02X%02X%02X" % tuple(C[int(min(.69, n / 31) / .7 * 1023)]), 1, ring="#04090F", rw=4)
        for c, t0, *_ in self.nm + ([("Fort Nelson", self.tf)] if self.tf is not None else []) + ([("Nanaimo", self.tn)] if self.tn is not None else []):
            if t > t0: x, y = self.scr(*L5["towns"][c.split(",")[0]][:2]); ph = ((t - t0) * .8) % 1; m = np.zeros((H, W), np.uint8); cv2.circle(m, (int(x * S_), int(y * S_)), int((16 + 56 * ph) * S_), int(255 * (1 - ph)), 6, cv2.LINE_AA, SH_); _blend(a, m, YEL, 1, (0, 0, W, H))
        im = Image.fromarray(a); (head(im, t, *self.h) if self.h else None)
        for c, t0, s, dx, dy, an in self.nm: x, y = self.scr(*L5["towns"][c.split(",")[0]][:2]); al = fade(t, t0, .2); big_text(im, s, x + dx, y + dy, 88, YEL, al, an, 8); put(im, T(c, BLACK, 46, "#FFFFFF", halo="#04090F", hw=6), x + dx, y + dy + 62, al, an)
        if self.tf is not None: x, y = self.scr(*L5["towns"]["Fort Nelson"][:2]); al = fade(t, self.tf, .2); big_text(im, "FORT NELSON, B.C.", x + 50, y - 24, 80, "#FFFFFF", al, "lm", 8); big_text(im, "18 of 31", x + 50, y + 74, 130, YEL, fade(t, self.t18, .2), "lm")
        if self.tn is not None: x, y = self.scr(*L5["towns"]["Nanaimo"][:2]); al = fade(t, self.tn, .2); big_text(im, "NANAIMO, B.C.  0", x + 46, y + 6, 80, "#FFFFFF", al, "lm", 8)
        return im
def any_dark():
    """The plain dark map: Canada in slate, borders in pale blue."""
    def mk(): M = masks(); a = np.empty((MP.MH, MP.MW, 3), np.uint8); a[:] = hexrgb(DARK)[:3]; a[M["land"] > 127] = hexrgb("#152438")[:3]; k = (M["ca"].astype(np.float32) / 255)[..., None]; a = a * (1 - k) + rgb("#2C4A6B") * k; g = (M["ln"].astype(np.float32) / 255 * .55)[..., None]; return Image.fromarray((a * (1 - g) + rgb("#C9D6E0") * g).astype(np.uint8))
    return cached("anydark", mk)
class HighMap(Geo):
    """The cold versions lined up on the day their cold arrives, then averaged: temperature in colour, air pressure as white lines, with the H where the pressure is highest."""
    credit = "Average of the 18 versions of NOAA’s GEFS forecast of Dec 27, 2026 with a cold week in Alberta or Saskatchewan (public domain): temperature against normal; pressure against all 31 versions · analysis: True West Canada"
    def __init__(self, t0, t1, cams, t_h=None, t_wind=None, note=None, l0=-3, l1=4): super().__init__("canada", cams); self.t0, self.t1, self.th, self.tw, self.note, self.l0, self.l1 = t0, t1, t_h, t_wind, note, l0, l1
    def at(self, t):
        F = cached("flipT", lambda: np.load(A5 + "/flip_t.npy").astype(np.float32)); Q = cached("flipP", lambda: np.load(A5 + "/flip_p.npy").astype(np.float32)); I = cached("flipI", lambda: json.load(open(A5 + "/flip.json"))); q = self.l0 + (self.l1 - self.l0) * min(1, max(0, (t - self.t0) / (self.t1 - self.t0))) - I["lags"][0]; q = min(len(F) - 1.001, max(0, q)); i = int(q); f = q - i; self.day = I["lags"][0] + q; return F[i] * (1 - f) + F[i + 1] * f, Q[i] * (1 - f) + Q[i + 1] * f
    def base(self, t, dur):
        v, p = self.at(t); c = lut(AP, -14, 16)[np.clip((v + 14) / 30 * 1023, 0, 1023).astype(np.int32)]; bx = [z / 4 for z in self._b]; im = Image.fromarray(c).resize((W, H), Image.BICUBIC, box=bx); M = cached("maskI", lambda: {k: Image.fromarray(v_) for k, v_ in masks().items() if k in ("ca", "land", "ln")}); bg = Image.new("RGB", (W, H), DARK); bg.paste(SLATE, (0, 0), M["land"].resize((W, H), Image.BILINEAR, box=self._b)); bg.paste(im, (0, 0), M["ca"].resize((W, H), Image.BILINEAR, box=self._b)); bg.paste("#FFFFFF", (0, 0), M["ln"].resize((W, H), Image.BILINEAR, box=self._b).point(lambda z: int(z * .6)))
        P = np.asarray(Image.fromarray(p).resize((W // 2, H // 2), Image.BICUBIC, box=bx)); a = np.asarray(bg).copy(); k = np.clip((P - 3) / 9, 0, 1)[..., None]; k = cv2.resize(k.astype(np.float32), (W, H))[..., None]; a = (a * (1 - .30 * k) + rgb("#FFFFFF") * .30 * k).astype(np.uint8)
        for lv in (4, 6, 8, 10, 12):
            cs, _ = cv2.findContours((P > lv).astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
            for c_ in cs:
                if len(c_) > 60: q = c_[:, 0, :].astype(np.float32) * 2; q = np.stack([np.convolve(np.pad(q[:, j], 12, mode="wrap"), np.ones(25) / 25, "valid") for j in (0, 1)], 1); inside = (q[:, 0] > 4) & (q[:, 0] < W - 6) & (q[:, 1] > 4) & (q[:, 1] < H - 6); cv2.polylines(a, [np.round(q * S_).astype(np.int32)], True, (255, 255, 255), 4, cv2.LINE_AA, SH_) if inside.mean() > .97 else [line(a, q[s_], "#FFFFFF", 4) for s_ in np.split(np.arange(len(q)), np.where(np.diff(inside.astype(int)) != 0)[0] + 1) if inside[s_[0]] and len(s_) > 4]
        self.P = p; return Image.fromarray(a)
    def high(self):
        """Where the averaged pressure is highest between Alaska and the Northwest Territories."""
        lon, lat = cached("ll4", lambda: MP.grid("canada", 4)); m = (lat > 54) & (lat < 69) & (np.mod(lon, 360) > 200) & (np.mod(lon, 360) < 245); w = np.where(m, np.clip(self.P, 0, None), 0) ** 6; return float((lat * w).sum() / w.sum()), float((np.mod(lon, 360) * w).sum() / w.sum()) - 360, float(self.P[m].max())
    def frame(self, t, dur):
        im = super().frame(t, dur); la, lo, v = self.high(); x, y = self.scr(la, lo)
        if self.tw is not None and t > self.tw:
            a = np.asarray(im).copy(); al = fade(t, self.tw, .3)
            for j, (rx, ry) in enumerate(((250, 215), (400, 345))):
                for k in range(4 if j == 0 else 6):
                    n = 4 if j == 0 else 6; g0 = (t - self.tw) * (75 - 20 * j) + k * 360 / n; pts = [(x + rx * math.cos(math.radians(g0 + s)), y + ry * math.sin(math.radians(g0 + s))) for s in np.linspace(0, 40, 14)]; line(a, pts, YEL, 11, al); (x1, y1), (x2, y2) = pts[-3], pts[-1]; an = math.atan2(y2 - y1, x2 - x1); poly(a, [(x2 + 26 * math.cos(an), y2 + 26 * math.sin(an)), (x2 + 22 * math.cos(an + 2.3), y2 + 22 * math.sin(an + 2.3)), (x2 + 22 * math.cos(an - 2.3), y2 + 22 * math.sin(an - 2.3))], YEL, al)
            im = Image.fromarray(a)
        if self.th is not None and t > self.th: p = pop(t, self.th, .4); sz = max(4, int(240 * min(1.1, p))); big_text(im, "H", x, y, sz, "#FFFFFF", 1, "mm", 14)
        d = round(self.day); s = "THE DAY THE COLD WEEK STARTS" if d == 0 else (f"{-d} DAY{'S' if d < -1 else ''} BEFORE" if d < 0 else f"DAY {d + 1} OF THE COLD WEEK"); tag(im, s, 60, 980, fade(t, .1, .2), 58, "lm")
        if self.note: self.note(self, im, t)
        return im
class Nine(Plot):
    """Nine versions with a strong high for five days; seven of them turn cold."""
    credit = "Air pressure over Yukon and the Northwest Territories 12 hPa or more above the average of all 31 versions for five days in a row · " + VER
    def __init__(self, t9, t7): self.t9, self.t7 = t9, t7
    def shapes(self, a, t, dur):
        for k in range(9):
            p = pop(t, self.t9 + k * .06, .3); q = pop(t, self.t7 + k * .08, .3) if k < 7 else 0; x = 300 + k * 165
            if p > 0: dot(a, x, 520, 64 * min(1.1, p), "#FFFFFF", .85)
            if q > 0: dot(a, x, 520, 68 * q, ICE, 1, ring="#FFFFFF", rw=6)
    def text(self, im, d, t, dur):
        big_text(im, "A STRONG HIGH THAT STAYS", W / 2, 230, 120, "#FFFFFF", fade(t, .05, .2), "mm"); put(im, T("9 of the 31 versions", BLACK, 60, CREAM), W / 2, 344, fade(t, self.t9, .2)); big_text(im, "7 TURN COLD", W / 2, 760, 190, YEL, fade(t, self.t7 + .2, .2), "mm")
        for k in range(9): (big_text(im, "H", 300 + k * 165, 520, 80, "#0F1C2E" if t < self.t7 + k * .08 or k >= 7 else "#FFFFFF", fade(t, self.t9 + k * .06, .2), "mm", 1) if t > self.t9 + k * .06 else None)

# ---------------------------------------------------------------- Edmonton, and could it happen again
class EdmLine(Plot):
    """Edmonton's airport, day by day: from the highest to the lowest temperature."""
    credit = "Environment Canada, Edmonton International Airport: highest and lowest temperature of each day, December 20, 2023 to February 3, 2024"
    def __init__(self, legs, notes=(), title="EDMONTON’S AIRPORT, 2023–24", start=None): self.legs, self.notes, self.ttl, self.st = legs, notes, title, start
    def shapes(self, a, t, dur):
        E = L5["edm"]; n = len(E); self.X = lambda k: 236 + k * 33.6; self.Y = lambda v: 330 + (14 - v) * 9.6; ix = lambda s: next(i for i, e in enumerate(E) if e[0] == s); self.ix = ix; P = [(0, ix(self.st) if self.st else 0)] + [(tt, ix(s)) for tt, s in self.legs]; q = P[-1][1]
        for (t0, a0), (t1, a1) in zip(P, P[1:]):
            if t < t1: q = a0 + (a1 - a0) * max(0, (t - t0) / max(.01, t1 - t0)); break
        for v in (10, 0, -10, -20, -30, -40): line(a, [(200, self.Y(v)), (1780, self.Y(v))], "#8FA6B8" if v == 0 else GRID, 4 if v == 0 else 2)
        for k, (d, h_, l_) in enumerate(E):
            p = min(1, max(0, q - k + 1))
            if p <= 0: break
            m = (h_ + l_) / 2; c = lut([(-42, "#8E5BD0"), (-32, "#2384E8"), (-18, "#7CC0F4"), (-8, "#F3EBDD"), (0, "#F5B470"), (6, "#E2501E")], -45, 12)[int(np.clip((m + 45) / 57, 0, 1) * 1023)]; hh = (h_ - l_) * p / 2; rect(a, self.X(k) - 12, self.Y(m + hh), self.X(k) + 12, self.Y(m - hh), "#%02X%02X%02X" % tuple(int(v) for v in c), 1, r=10)
        self.q = q
    def text(self, im, d, t, dur):
        E = L5["edm"]; head(im, t, self.ttl, "each bar runs from the day’s low to the day’s high")
        for v in (10, 0, -10, -20, -30, -40): d.text((182, self.Y(v)), f"{'+' if v > 0 else '−' if v < 0 else ''}{abs(v)}°", font=font(BOLD, 34), fill=INK2, anchor="rm")
        for s, l in (("2023-12-25", "Dec 25"), ("2024-01-05", "Jan 5"), ("2024-01-12", "Jan 12"), ("2024-01-20", "Jan 20"), ("2024-01-30", "Jan 30")): put(im, T(l, BOLD, 34, INK2), self.X(self.ix(s)), 966, .95)
        for t0, day, val, s, dx, dy, an, bg, fg in self.notes:
            if t > t0: k = self.ix(day); tag(im, s, self.X(k) + dx, self.Y(val) + dy, fade(t, t0, .2), 54, an, fg, bg)
class Up404(Plot):
    """The reserve climbs back: 10 to 404 megawatts within about an hour."""
    credit = "Alberta Electric System Operator figures reported by CBC News, January 13–14, 2024: 10 megawatts at the lowest, 404 at about 7:45 p.m."
    def __init__(self, t0, t1): self.t0, self.t1 = t0, t1
    def shapes(self, a, t, dur): p = ease((t - self.t0) / max(.4, self.t1 - self.t0)); self.v = 10 + 394 * p; rect(a, 160, 470, 1760, 640, "#FFFFFF", .08, r=16); rect(a, 160, 470, 160 + 1600 * self.v / 404, 640, YEL, 1, r=16)
    def text(self, im, d, t, dur): head(im, t, "ALBERTA’S POWER IN RESERVE", "Saturday night, January 13, 2024"); big_text(im, f"{self.v:.0f} megawatts", 160, 780, 170, "#FFFFFF", 1); put(im, T("from 6:44 PM", BOLD, 46, INK2), 160, 420, .95, "lm"); put(im, T("to about 7:45 PM", BOLD, 46, INK2), 1760, 420, fade(t, self.t1 - .3, .3), "rm")
class Fading(Plot):
    """The brutal version, forecast by forecast: 8, 7, 5, 4, 4, 3."""
    credit = "NOAA GEFS forecasts of Dec 22 to 27, 2026 (public domain), 31 versions each: a week 10 °C or more below normal in Calgary, Edmonton, Regina or Saskatoon by January 26 · analysis: True West Canada"
    def __init__(self, ts, t_tag): self.ts, self.tt = ts, t_tag
    def shapes(self, a, t, dur):
        V = L5["six"]["brutal Alta/Sask"]; self.X = lambda k: 330 + k * 254; self.V = V
        for k, v in enumerate(V): p = pop(t, self.ts[k], .4); rect(a, self.X(k) - 86, 880 - 60 * 8, self.X(k) + 86, 880, "#FFFFFF", .07 * fade(t, .1 + k * .08, .2), r=16); (rect(a, self.X(k) - 86, 880 - 60 * v * min(1.06, p), self.X(k) + 86, 880, VIO, 1 if k in (0, 5) else .72, r=16) if p > 0 else None)
        line(a, [(200, 880), (1760, 880)], CREAM, 6)
    def text(self, im, d, t, dur):
        head(im, t, "THE BRUTAL VERSION IS FADING", "versions out of 31 with a Prairie week 10 °C or more below normal")
        for k, v in enumerate(self.V): put(im, T(f"Dec {22 + k}", BOLD, 42, INK2), self.X(k), 930, 1); big_text(im, str(v), self.X(k), 880 - 60 * v - 62, 130, "#FFFFFF", fade(t, self.ts[k], .15), "mm", 7)

# ---------------------------------------------------------------- can you trust it
class Card78(Plot):
    """The test sheet: 13 cities by 6 winters, each square coloured by what the forecast said on 27 December."""
    credit = "NOAA GEFS forecasts of December 27, 2020 to 2025 (public domain), 31 versions each, against airport records (Environment Canada): a cold week in January 1–30 · analysis: True West Canada"
    def __init__(self, t0, d, t78): self.t0, self.d, self.t7 = t0, d, t78
    def shapes(self, a, t, dur):
        C = lut(CP, 0, .7); K = {(q["city"], q["year"]): q for q in L5["track"]}; self.X = lambda j: 610 + j * 150; self.Y = lambda i: 262 + i * 57
        for i, c in enumerate(LADDER):
            for j in range(6):
                p = pop(t, self.t0 + (j * 13 + i) * self.d / 78, .25)
                if p > 0: q = K[c, 2021 + j]; w, h = 68 * min(1.05, p), 24 * min(1.05, p); rect(a, self.X(j) - w, self.Y(i) - h, self.X(j) + w, self.Y(i) + h, "#%02X%02X%02X" % tuple(C[int(min(.69, q["odds"] / 31 * .7) / .7 * 1023)]), 1, r=10)
    def text(self, im, d, t, dur):
        head(im, t, "THE SAME FORECAST, SIX WINTERS", "made on December 27: how many of the 31 versions had a cold week", size=92, y=80); K = {(q["city"], q["year"]): q for q in L5["track"]}
        for j in range(6): put(im, T(str(2021 + j), BLACK, 40, CREAM), self.X(j), 214, fade(t, self.t0 + j * self.d / 6, .2))
        for i, c in enumerate(LADDER):
            put(im, T(NICE.get(c, c), BOLD, 38, CREAM), 516, self.Y(i), fade(t, self.t0 + i * .02, .2), "rm")
            for j in range(6): q = K[c, 2021 + j]; put(im, T(str(q["odds"]), BLACK, 34, "#0F1C2E" if 3 < q["odds"] < 16 else "#FFFFFF"), self.X(j), self.Y(i), fade(t, self.t0 + (j * 13 + i) * self.d / 78 + .05, .15))
        big_text(im, "78", 1680, 520, 260, YEL, fade(t, self.t7, .2), "mm"); put(im, T("TESTS", BLACK, 80, CREAM), 1680, 690, fade(t, self.t7 + .1, .2))
class Report(Plot):
    """What really happened, for three kinds of forecast."""
    credit = Card78.credit
    G = (("A COIN FLIP", "14 to 17 of 31", 10, 4), ("ALMOST EVERY VERSION", "25 or more of 31", 20, 16), ("LESS THAN 1 IN 4", "7 or fewer of 31", 18, 0))
    def __init__(self, ts, tr, t_zero): self.ts, self.tr, self.tz = ts, tr, t_zero
    def shapes(self, a, t, dur):
        for r, (_, _, n, k_) in enumerate(self.G):
            y = 350 + r * 240
            for k in range(n):
                p = pop(t, self.ts[r] + k * .02, .25); q = pop(t, self.tr[r] + k * .05, .28) if k < k_ else 0; x = 610 + (k % 10) * 62; yy = y + (k // 10) * 66 - (33 if n > 10 else 0)
                if p > 0: dot(a, x, yy, 25 * min(1.1, p), "#FFFFFF" if r < 2 or t < self.tz else HOT, .20 if r < 2 or t < self.tz else .9)
                if q > 0: dot(a, x, yy, 30 * q, ICE, 1, ring="#FFFFFF", rw=3)
    def text(self, im, d, t, dur):
        head(im, t, "WHAT THE THERMOMETERS SAID", "each dot is one city in one January · blue: the cold week came", size=92, y=80)
        for r, (a_, b_, n, k_) in enumerate(self.G): y = 350 + r * 240; al = fade(t, self.ts[r], .2); put(im, T(a_, BLACK, 50, CREAM), 90, y - 26, al, "lm") if len(a_) < 14 else put(im, T(a_.replace("ALMOST EVERY ", "ALMOST EVERY\n").replace("LESS THAN 1", "LESS THAN\n1"), BLACK, 50, CREAM, align="left", spacing=1.0), 90, y - 30, al, "lm"); put(im, T(b_, BOLD, 36, INK2), 92, y + (30 if len(a_) < 14 else 48), al, "lm"); big_text(im, f"{k_} of {n}", 1810, y, 140 if r < 2 else 168, YEL if r == 2 else "#FFFFFF", fade(t, self.tr[r] + (.2 if r < 2 else 0), .2), "rm")
class Mild8(Visual):
    """The eight cities below one in four, one after the other, on the ladder."""
    credit = VER
    def __init__(self, ts, t_note=None): self.ts, self.tn = ts, t_note
    def frame(self, t, dur):
        a = navy().copy(); x0, w, h, g, yb = 130, 900, 62, 73, 1000
        for x in (x0 - 16, x0 + w + 16): line(a, [(x, yb + 44), (x, yb - 12 * g - 44)], "#8FA6B8", 10)
        for i, c in enumerate(LADDER):
            y = yb - i * g; rect(a, x0, y - h / 2, x0 + w, y + h / 2, "#21405F", 1, r=14); p = ease((t - self.ts[i]) / .2) if i < 8 else 0
            if p > 0: rect(a, x0, y - h / 2, x0 + w, y + h / 2, HOT, p, r=14)
        im = Image.fromarray(a)
        for i, c in enumerate(LADDER): y = yb - i * g; put(im, T(NICE.get(c, c), BLACK, 42, "#FFFFFF" if i < 8 else "#8FA6B8"), x0 + 28, y, 1, "lm"); put(im, T(SPOKEN[c], BLACK, 40, "#FFFFFF" if i < 8 else "#8FA6B8"), x0 + w - 28, y, 1, "rm")
        n = sum(t >= q for q in self.ts); big_text(im, str(min(8, n)), 1490, 400, 330, YEL, 1 if n else 0, "mm"); put(im, T("of our 13 cities", BLACK, 66, CREAM), 1490, 600, fade(t, self.ts[0], .2)); put(im, T("LESS THAN 1 IN 4", BLACK, 78, "#FFFFFF"), 1490, 710, fade(t, self.ts[0], .2)); put(im, T("18 past tests like this: 0 cold weeks", BOLD, 42, INK2), 1490, 800, fade(t, self.ts[2], .3)); return im
class NoneBars(Plot):
    """How often the forecast of 27 December said: no cold week in any of the 13 cities."""
    credit = "NOAA GEFS forecasts of December 27, 2020 to 2026 (public domain), 31 versions each: no cold week in any of 13 cities in January 1–30 · analysis: True West Canada"
    def __init__(self, t0, t_four, t_ten, t_23=1e9): self.t0, self.t4, self.t10, self.t23 = t0, t_four, t_ten, t_23
    def shapes(self, a, t, dur):
        V = [(y, L5["none_past"][str(y)]) for y in range(2021, 2027)] + [(2027, len(L5["none_versions"]))]; self.V = V; self.X = lambda k: 300 + k * 220
        for k, (y, v) in enumerate(V): p = pop(t, self.t10 if k == 6 else self.t0 + k * .12, .4); rect(a, self.X(k) - 74, 860 - 49 * max(v, .12) * min(1.06, p), self.X(k) + 74, 860, HOT if k == 6 else (YEL if k == 2 and t > self.t23 else "#7F97AB"), 1, r=12) if p > 0 else None
        line(a, [(190, 860), (1740, 860)], CREAM, 6); (line(a, [(190, 860 - 49 * 4), (190 + 1550 * ease((t - self.t4) / .5), 860 - 49 * 4)], YEL, 6, dash=(22, 14)) if t > self.t4 else None)
    def text(self, im, d, t, dur):
        head(im, t, "NO COLD WEEK IN ANY OF 13 CITIES", "versions out of 31, in the forecast of December 27", size=92)
        for k, (y, v) in enumerate(self.V): put(im, T(f"Jan {y}", BLACK if k == 6 else BOLD, 42, YEL if k == 6 or (k == 2 and t > self.t23) else INK2), self.X(k), 912, 1); big_text(im, str(v), self.X(k), 860 - 49 * max(v, .12) - (74 if k == 6 else 54), 170 if k == 6 else 90, YEL if k == 6 else "#FFFFFF", fade(t, self.t10 if k == 6 else self.t0 + k * .12, .2), "mm", 7)
        put(im, T("the year it really happened", BOLD, 40, YEL), self.X(2) + 40, 860 - 49 * 2 - 168, fade(t, self.t23, .2))

# ---------------------------------------------------------------- variants of older scenes
class Storm2(Storm):
    """The Christmas Day storm with Halifax's two numbers as they are spoken."""
    def __init__(self, t_deg, t_mm, **k): Photo.__init__(self, "storm", z=(1.0, 1.0), **k); self.ta, self.tb = t_deg, t_mm
    def frame(self, t, dur):
        im = Photo.frame(self, t, dur); paste(im, shade_bottom(), (0, 0), 1); x, y = 1920 * (.5 + self.pos()[0]), 1080 * (.5 + self.pos()[1]); a = np.asarray(im).copy(); ph = (t * .8) % 1; m = np.zeros((H, W), np.uint8); cv2.circle(m, (int(x * S_), int(y * S_)), int((16 + 60 * ph) * S_), int(255 * (1 - ph)), 6, cv2.LINE_AA, SH_); _blend(a, m, YEL, 1, (0, 0, W, H)); dot(a, x, y, 14, YEL, 1, ring="#04090F", rw=5); im = Image.fromarray(a); put(im, T("HALIFAX", BLACK, 54, "#FFFFFF", halo="#04090F", hw=7), x + 34, y, fade(t, .1), "lm")
        tag(im, "CHRISTMAS DAY 2026", 60, 84, fade(t, .1, .2), 60, "lm"); big_text(im, "+14 °C", 60, 830, 190, "#FFFFFF", fade(t, self.ta, .2)); big_text(im, "66 mm of rain", 60, 980, 130, YEL, fade(t, self.tb, .2)); return im
class TempSay(TempMap):
    """A moving temperature map with words over it."""
    def __init__(self, *a, say=None, **k): super().__init__(*a, **k); self.say = say
    def frame(self, t, dur): im = super().frame(t, dur); (self.say(im, t, dur) if self.say else None); return im
class CoinNote:
    """A small coin in the corner of a map that turns to its cold side."""
    def __init__(self, t_turn): self.t = t_turn
    def __call__(self, g, im, t): p = pop(t, .15, .4); q = ease((t - self.t) / .9); (coin(im, 1610, 800, 190 * min(1.05, p), math.pi * (1 + q * 1.0) if q < 1 else 2 * math.pi) if p > 0 else None)
