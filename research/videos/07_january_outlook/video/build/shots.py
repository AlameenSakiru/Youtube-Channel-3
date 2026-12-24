"""The storyboard: every shot starts on a spoken word."""
import json, re, difflib, datetime as dt
from lib import *
from vis import *
import vis as V
from content import SECTIONS, NSEC
TL = json.load(open(SP + "/timeline.json")); PARA = {p["id"]: p for p in TL["paragraphs"]}; SECT = {s["n"]: s for s in TL["sections"]}; TOTAL = TL["total"]
def _n(w): return re.sub(r"[^a-z0-9']", "", w.lower().replace("\u2019", "'").replace("ñ", "n").replace("é", "e"))
def _toks(p): return [x for x in (_n(w) for w in re.split(r"[\s\-\u2013\u2014\u2026]+", p)) if x]
ALIGN = {}
for s in range(1, NSEC + 1):
    exp, own = [], []
    for j, p in enumerate(SECTIONS[s-1][2]):
        for t in _toks(p): exp.append(t); own.append(j)
    ws = TL["words"][str(s)]; m = {}
    for a_, b_, k in difflib.SequenceMatcher(None, exp, [_n(w[0]) for w in ws], autojunk=False).get_matching_blocks():
        for q in range(k): m[a_+q] = b_+q
    ALIGN[s] = (exp, own, ws, m)
def P(pid, lead=0.25): return max(0.0, PARA[pid]["start"] - lead)
def WT(pid, phrase, occ=0, lead=0.12):
    s, j = map(int, pid.split(".")); exp, own, ws, m = ALIGN[s]; toks = _toks(phrase); hits = [i for i in range(len(exp)-len(toks)+1) if own[i] == j and exp[i:i+len(toks)] == toks]
    if len(hits) <= occ: raise KeyError(f"{pid}: '{phrase}' not in the narration")
    i = hits[occ]
    for k in range(i, i+len(toks)):
        if k in m: return ws[m[k]][1] - lead - 0.3*(k-i)
    return ws[m[max(k for k in m if k < i)]][2]
SHOTS = []
def add(t, fn): SHOTS.append((round(t, 3), fn))
D = dt.datetime
def chip(name, val=None, t=0, **kw):
    L = {"Vancouver": (49.2, -123.1), "Whitehorse": (60.72, -135.06), "Yellowknife": (62.45, -114.37), "Calgary": (51.05, -114.07), "Edmonton": (53.31, -113.58), "Saskatoon": (52.13, -106.67), "Regina": (50.45, -104.6), "Winnipeg": (49.9, -97.14), "Toronto": (43.67, -79.63), "Ottawa": (45.32, -75.67), "Montréal": (45.47, -73.74), "Halifax": (44.88, -63.5), "St. John’s": (47.6, -52.75), "Iqaluit": (63.75, -68.5)}[name]
    v = None if val is None else (val if isinstance(val, str) else f"{'+' if val > 0 else '−'}{abs(val):.1f}°"); col = kw.pop("col", None) or (V.COLD if (v or "").startswith("−") else V.WARM); return dict(lat=L[0], lon=L[1], name=name, val=v, t=t, col=col, **kw)
dec = lambda c: float(CD["dec"][c]["dec1_22_2026_anom"]); nov = lambda c: float(CD["dec"][c]["nov_2026_anom"])
CR_DEC = "Data: Environment Canada airport records, December 1–22, 2026, against the 1991–2020 normal for the same dates · analysis: True West Canada"
CAP = [("Whitehorse", "r"), ("Vancouver", "l"), ("Calgary", "l"), ("Edmonton", "t"), ("Regina", "b"), ("Winnipeg", "r"), ("Toronto", "l"), ("Montréal", "t"), ("Halifax", "r"), ("Yellowknife", "r"), ("Iqaluit", "r")]
def allcity(f, t0, step=0.09, names=None): return [chip(n, f({"Montréal": "Montreal"}.get(n, n)), t0 + i*step, side=s, k=0.9) for i, (n, s) in enumerate(CAP) if names is None or n in names]

# ================================================================ 1 almost all red (cold open)
add(0.0, lambda st: Outlook([(0, 61, -96, 7000), (P("1.1") - st + 2, 58, -97, 6100)], t_rev=-0.2, d_rev=3.6, t_leg=WT("1.0", "red means warmer") - st, title="ENVIRONMENT CANADA’S WINTER OUTLOOK", sub="December to February · issued November 30, 2026"))
add(WT("1.1", "one of the strongest"), lambda st: Ocean([(0, 12, -158, 18200), (6.0, 3, -135, 13500)], [(0.1, 0), (3.6, 29)], title="EL NIÑO, GROWING SINCE JUNE"))
add(WT("1.1", "and so far"), lambda st: Geo("canada", [(0, 59, -97, 6700), (5, 58, -97, 6300)], marks=allcity(dec, 0.15), title="DECEMBER SO FAR", sub="December 1–22, 2026, compared with normal", credit=CR_DEC))
add(P("1.2"), lambda st: FourWinters(0.3, 3.4, t_drop=WT("1.2", "only one of them") - st))
add(WT("1.3", "and if you lived"), lambda st: PH("ice98", z=(1.02, 1.12), c0=(.5, .5), c1=(.55, .45), over=caption([(WT("1.3", "january nineteen") - st, "JANUARY 1998", 120, CREAM)])))
add(WT("1.3", "or january twenty"), lambda st: TempMap("202401", [(0, 58, -114, 4400), (5, 54.6, -113.5, 2700)], [(0, D(2024, 1, 10, 12)), (5, D(2024, 1, 13, 15))], leg=False, on="west", extra=lambda g, im, t, dur: caption([(0.15, "JANUARY 2024", 120, CREAM)])(im, t, dur)))
add(P("1.4"), lambda st: Card("skroad", [(T("1", BLACK, 110, AMBER), 330, 330, 0.2 + max(0, WT("1.4", "the official forecast") - st), "mm"), (T("What the official forecast says", BOLD, 66, CREAM), 420, 330, 0.2 + max(0, WT("1.4", "the official forecast") - st), "lm"),
    (T("2", BLACK, 110, AMBER), 330, 540, WT("1.4", "what it can't see") - st, "mm"), (T("What it can’t see yet", BOLD, 66, CREAM), 420, 540, WT("1.4", "what it can't see") - st, "lm"),
    (T("3", BLACK, 110, AMBER), 330, 750, WT("1.4", "how much warning") - st, "mm"), (T("How much warning you’d get", BOLD, 66, CREAM), 420, 750, WT("1.4", "how much warning") - st, "lm")]))
add(SECT[1]["end"] + 0.05, lambda st: TitleCard())

# ================================================================ 2 El Nino's winter
add(P("2.0", 0.45), lambda st: Ocean([(0, 2, -130, 9000), (9, 1, -125, 6800)], [(0, 29)], leg=False, title="HOW TIGHT IS ITS GRIP?", extra=qbox("already rivals the strongest events", "NOAA, El Niño update, December 10, 2026", WT("2.0", "already rivals") - st, size=62, w=1250)))
add(WT("2.0", "by its traditional"), lambda st: Oni(0.2, WT("2.0", "already passed") - st))
add(P("2.1"), lambda st: Ocean([(0, 10, -160, 18200), (5.5, 6, -150, 16500)], [(0, 29)], stamp=False, marks=[dict(kind="text", lat=8.5, lon=-128, name="WARM WATER", size=56, t=WT("2.1", "a huge stretch") - st, fill="#FFFFFF")]))
add(WT("2.1", "it shifts the jet stream"), lambda st: Wind("jet", [(0, 50, -106, 8300), (7, 53, -106, 6900)], lo=110, hi=290, title="THE JET STREAM", sub="The real wind about 10 km up, December 23, 2026", credit="Wind at 250 hPa: NOAA GEFS analysis, 23 Dec 2026 (public domain) · map: True West Canada, Natural Earth"))
add(WT("2.1", "for most of canada"), lambda st: PH("cgy16a", z=(1.0, 1.08), lt="CALGARY, JANUARY 2016 · ANOTHER STRONG EL NIÑO"))
add(P("2.2"), lambda st: HeatGrid(0.2, WT("2.2", "vancouver was") - st - 1.6))
add(WT("2.2", "vancouver was", lead=0.5), lambda st: Geo("south", [(0, 53.5, -113, 4500), (WT("2.2", "winnipeg was") - st, 53, -110, 3500)], title="DECEMBER 1–22, 2026", sub="Compared with normal for the same dates", credit=CR_DEC, marks=[
    chip("Vancouver", dec("Vancouver"), WT("2.2", "vancouver was") - st, side="r", dy=6), chip("Calgary", dec("Calgary"), WT("2.2", "calgary and") - st, side="b"), chip("Edmonton", dec("Edmonton"), WT("2.2", "edmonton about") - st, side="t")]))
add(WT("2.2", "winnipeg was"), lambda st: CityRow("Winnipeg", "+7.1°", "22 of 22 days warmer than normal\n2nd-mildest start to December since 1950", WT("2.2", "seven degrees") - st, WT("2.2", "its second mildest") - st))
add(WT("2.2", "toronto's was"), lambda st: Geo("south", [(0, 47.2, -80, 2700), (6, 45.6, -78, 2150)], title="DECEMBER 1–22, 2026", sub="Compared with normal for the same dates", credit=CR_DEC, marks=[
    chip("Toronto", dec("Toronto"), 0.2, side="l", sub="2nd-mildest since 1950", k=1.15), chip("Montréal", dec("Montreal"), WT("2.2", "montreal's was") - st, side="r", sub="3rd-mildest since 1950", k=1.15)]))
add(P("2.3"), lambda st: PH("cgy16c", z=(1.0, 1.08), lt="BILL MERRYFIELD · RESEARCH SCIENTIST, ENVIRONMENT CANADA"))
add(WT("2.3", "has arrived", lead=0.4), lambda st: QUOTE("has arrived unusually early", "Bill Merryfield, on El Niño’s warming influence", "Research scientist, Environment Canada · CBC News, December 8, 2026", "cgy16c", size=92, t=0.25, t_who=0.5))
add(WT("2.3", "a main cause"), lambda st: Geo("canada", [(0, 59, -97, 6700), (6, 58.5, -97, 6400)], marks=allcity(nov, 0.2, 0.12), title="NOVEMBER 2026", sub="Compared with normal", credit="Data: Environment Canada airport records, November 2026, against the 1991–2020 normal · analysis: True West Canada"))
add(P("2.4"), lambda st: PH("regina", z=(1.0, 1.09), over=caption([(WT("2.4", "picture a brutal") - st, "PICTURE A BRUTAL WEEK", 110, CREAM)])))
add(WT("2.4", "seven days in a row", lead=0.45), lambda st: Brutal(0.35, WT("2.4", "at least ten degrees") - st))
add(WT("2.4", "in an ordinary winter"), lambda st: Odds(0.3, WT("2.4", "in a strong el nino") - st))
add(P("2.5"), lambda st: PH("trail", z=(1.0, 1.09), dark=0.35, over=caption([(WT("2.5", "real protection") - st, "REAL PROTECTION.", 120, CREAM), (WT("2.5", "it just isn't") - st, "NOT A GUARANTEE.", 120, AMBER)])))

# ================================================================ 3 January 1998
add(P("3.0", 0.4), lambda st: Ocean([(0, 6, -145, 15500), (6, 3, -132, 12000)], [(0, -1)], title="THE EL NIÑO OF 1997", sub="The strongest on record at the time", leg=False))
_e98 = lambda *a, **k: Daily("edm98", "EDMONTON, WINTER 1997–98", "Daily average temperature", *a, **k)
add(WT("3.0", "in december edmonton"), lambda st: _e98(0.1, legs=((WT("3.0", "it looked as if") - st, 0.33),), notes=((WT("3.0", "seven degrees") - st, "1997-12-15", -22, "December: +7°", V.WARM, 0, 0, "mm"),)))
add(P("3.1"), lambda st: TempMap("199801", [(0, 59, -118, 4500), (P("3.2") - st, 56.2, -119, 3700)], [(0, D(1998, 1, 1, 6)), (P("3.2") - st, D(1998, 1, 6))], on="west"))
add(P("3.2"), lambda st: TempMap("199801", [(0, 56.2, -119, 3700), (4, 54.6, -118, 3000), (6.5, 54.8, -119, 2950), (10, 55.7, -122.5, 3000)], [(0, D(1998, 1, 6)), (10.5, D(1998, 1, 13))], leg=False, on="west", marks=[
    chip("Calgary", "−18°", WT("3.2", "eighteen degrees") - st, side="l", sub="against normal, for a week"), chip("Edmonton", "−37.9", WT("3.2", "minus thirty eight") - st, side="r", dy=-34, sub="lowest, January 12"), chip("Whitehorse", "−41.7", WT("3.2", "minus forty two") - st, side="r", sub="lowest, January 9")]))
add(P("3.3"), lambda st: TempMap("199801", [(0, 54, -106, 3600), (WT("3.3", "ottawa and") - st, 46.0, -78.5, 2300), (8.4, 45.6, -77, 1900)], [(0, D(1998, 1, 5, 12)), (8.4, D(1998, 1, 8, 18))], marks=[
    chip("Ottawa", "+5.4°", WT("3.3", "ottawa and") - st, side="l", sub="warmer than normal"), chip("Montréal", "+4.5°", WT("3.3", "montreal were") - st, side="r", sub="warmer than normal")]))
add(WT("3.3", "just mild enough"), lambda st: PH("branch", z=(1.0, 1.10), c1=(.55, .5)))
add(WT("3.3", "just cold enough"), lambda st: PH("cedar", z=(1.06, 1.14)))
add(P("3.4"), lambda st: PH("ice98b", fit=0.70, z=(1.0, 1.05), over=caption([(0.25, "THE ICE STORM", 100, CREAM), (0.5, "JANUARY 1998", 100, AMBER), (1.0, "Photo: the same storm, across the border", 36, "#DCE5EC")], "left")))
add(WT("3.4", "millions of people"), lambda st: PH("pylon", z=(1.0, 1.12), c1=(.6, .4), dark=0.12, over=caption([(0.25, "MILLIONS WITHOUT POWER", 110, CREAM)])))
add(P("3.5"), lambda st: Geo("canada", [(0, 56, -98, 6900), (7, 54, -98, 6000)], title="JANUARY 5–11, 1998", sub="Compared with normal", credit="Data: Environment Canada airport records, via NOAA · normal 1991–2020 · analysis: True West Canada", marks=
    [chip(n, CD["split"][n], WT("3.5", "deep cold") - st + i*0.14, side=s) for i, (n, s) in enumerate((("Edmonton", "t"), ("Calgary", "b"), ("Saskatoon", "r")))] + [chip(n, CD["split"][n.replace("é", "e")], WT("3.5", "the ice storm") - st + i*0.14, side=s, dx=x) for i, (n, s, x) in enumerate((("Ottawa", "t", -62), ("Montréal", "r", 0), ("Toronto", "l", 0)))]))
add(P("3.6", -0.45), lambda st: _e98(0.0, legs=((0.9, 0.72), (WT("3.6", "as if january") - st, 1.0)), notes=((0.9, "1998-01-10", -40, "January: −6°", V.COLD, 0, 0, "mm"), (WT("3.6", "four degrees") - st, "1998-02-14", 6.5, "February: +4°", V.WARM, 0, 0, "mm"))))

# ================================================================ 4 January 2024
add(P("4.0", 0.4), lambda st: PH("edmsky", z=(1.0, 1.10), c0=(.45, .5), c1=(.55, .5), lt="EDMONTON"))
add(WT("4.0", "in december twenty"), lambda st: PrDec(0.2, WT("4.0", "seven degrees") - st, WT("4.0", "the mildest") - st))
add(P("4.1"), lambda st: TempMap("202401", [(0, 61, -115, 4500), (WT("4.1", "an environment canada") - st, 58.5, -114, 4000), (13.8, 53.2, -113, 3100)], [(0, D(2024, 1, 7)), (WT("4.1", "an environment canada") - st, D(2024, 1, 9)), (13.8, D(2024, 1, 12, 12))], leg=False, on="west", title="THE DOOR OPENS", extra=qbox("an Arctic ridge of high pressure that was pulled down from the Northwest Territories", "Thomas Anderson, Environment Canada, to CBC News", WT("4.1", "an arctic ridge") - st)))
add(P("4.2"), lambda st: PH("frost", z=(1.0, 1.12), c1=(.5, .55), dark=0.18, over=caption([(0.3, "EDMONTON INTERNATIONAL AIRPORT", 44, "#DCE5EC"), (WT("4.2", "minus forty five point nine") - st, "−45.9", 190, CREAM), (WT("4.2", "minus forty five point three") - st, "−45.3", 190, CREAM), (WT("4.2", "minus forty five point one") - st, "−45.1", 190, CREAM), (0.6, "January 12, 13 and 14, 2024", 44, "#DCE5EC")], "left")))
add(P("4.3"), lambda st: Card("night", extra=lambda im, t, dur: (V.alert(im, t, dur, 0.2, WT("4.3", "an emergency alert") - st), put(im, T("SATURDAY,\nJANUARY 13", BLACK, 104, CREAM, align="left"), 120, 460, fade(t, 0.4), "lm"), put(im, T("Alberta", BLACK, 104, AMBER), 120, 690, fade(t, WT("4.3", "across alberta") - st), "lm"), put(im, T("Drawn phone · words of the public alert, as quoted by CBC News", MED, 28, INK2), 126, 960, fade(t, WT("4.3", "an emergency alert") - st + 0.3), "lm")), dark=0.55))
add(WT("4.3", "rolling blackouts"), lambda st: PH("lines_ab", z=(1.0, 1.12), c1=(.45, .45), over=caption([(0.2, "HIGH RISK OF ROTATING OUTAGES", 100, CREAM), (WT("4.3", "turn off everything") - st, "“ESSENTIAL NEEDS ONLY”", 84, AMBER)])))
add(WT("4.3", "at one point"), lambda st: Reserve(0.2, WT("4.3", "as little as") - st))
add(WT("4.3", "demand dropped"), lambda st: PH("night", z=(1.0, 1.10), over=caption([(WT("4.3", "the lights stayed") - st, "THE LIGHTS STAYED ON", 110, CREAM)])))
_e24 = lambda *a, **k: Daily("edm24", "EDMONTON, WINTER 2023–24", "Daily average temperature", *a, **k)
add(P("4.4"), lambda st: _e24(0.1, legs=((WT("4.4", "it was the warmest") - st - 0.7, 1.0),)))
add(WT("4.4", "it was the warmest"), lambda st: BIG("+5.2 °C", "Winter 2023–24: the warmest on record in Canada", "cgy16c", t=(WT("4.4", "more than five") - st, 0.2), sub="Compared with average · Environment Canada, reported by CBC News"))
add(WT("4.4", "a record warm winter"), lambda st: _e24(0.0, legs=((0.05, 1.0),), notes=((WT("4.4", "minus forty five") - st, "2024-01-13", -36, "Overnight low: −45.9", "#7A3FC0", 70, 0, "lm"),)))

# ================================================================ 5 the January window
add(P("5.0", 0.35), lambda st: PH("sundogs", z=(1.0, 1.09), dark=0.1, over=caption([(0.35, "JUST BAD LUCK?", 130, CREAM)])))
_win = lambda a, b, c, n=None: Window(a, b, c, n)
add(WT("5.0", "we checked every"), lambda st: Window(0.2, WT("5.0", "five of them") - st, WT("5.0", "and in four") - st + 0.6, step=(WT("5.0", "there have been nine") - st + 0.7)/9))
add(P("5.1"), lambda st: Window(-9, -9, -9, 0.3))
add(WT("5.1", "but it does tell you"), lambda st: CalJan(0.1, WT("5.1", "the first two weeks") - st))
add(P("5.2"), lambda st: Runs("run26", "NOAA’S FORECAST FROM DECEMBER 23, 2026", 1, WT("5.2", "noaa runs") - st, 4.5, WT("5.2", "only one") - st))
add(P("5.3"), lambda st: PH("end", z=(1.0, 1.08)))
add(P("5.4", 0.4), lambda st: Runs("run23", "THE SAME FORECAST FROM DECEMBER 23, 2023", 3, 0.5, 4.0, WT("5.4", "three out of") - st))
add(WT("5.4", "twenty days later"), lambda st: PH("bench", z=(1.10, 1.0), dark=0.38, over=caption([(0.15, "20 DAYS LATER", 80, CREAM), (WT("5.4", "minus forty five") - st, "−45.9", 260, AMBER)])))
add(P("5.5"), lambda st: Backtest(0.3, WT("5.5", "january fourth") - st, WT("5.5", "that was one week") - st, WT("5.5", "twenty five of its") - st))
add(P("5.6"), lambda st: PH("sask", z=(1.0, 1.10), over=caption([(WT("5.6", "a quiet forecast") - st, "A QUIET FORECAST", 110, CREAM), (WT("5.6", "doesn't promise") - st, "IS NOT A QUIET JANUARY", 110, AMBER)])))
add(WT("5.6", "if it comes"), lambda st: BIG("1 WEEK", "about how much warning you’d get", "skroad", t=(0.5, 0.9), size=250))

# ================================================================ 6 the polar vortex
_cv = "Wind at 10 hPa, about 30 km up: NOAA GEFS analysis, 23 Dec 2026 (public domain) · map: True West Canada, Natural Earth"
add(P("6.0", 0.4), lambda st: Wind("pv", [(0, 74, -95, 9500), (WT("6.0", "the polar vortex") - st + 1.5, 86, -100, 14800), (12.5, 87, -100, 13200)], lo=80, hi=280, title="THE POLAR VORTEX", sub="The real wind about 30 km up, December 23, 2026", t_title=WT("6.0", "the polar vortex") - st, credit=_cv, marks=[dict(lat=89.9, lon=-95, name="North Pole", t=WT("6.0", "above the arctic") - st, col=AMBER, side="r"), dict(kind="text", lat=78, lon=60, name="COLDEST AIR", size=54, t=WT("6.0", "the coldest air") - st, fill="#FFFFFF")]))
add(P("6.1"), lambda st: PH("yukon2", z=(1.0, 1.08), lt="DAVID PHILLIPS · ENVIRONMENT CANADA’S LONGTIME CLIMATOLOGIST"))
add(WT("6.1", "the godzilla", lead=0.4), lambda st: QUOTE("the Godzilla El Niño meeting the frigid polar vortex", "David Phillips", "Environment Canada’s longtime climatologist, to CBC News", "yukon2", size=84, t=0.25, t_who=0.6))
add(P("6.2"), lambda st: Wind("pv", [(0, 86, -100, 13000), (6, 80, -120, 9000)], lo=80, hi=280, title="DECEMBER 23, 2026", credit=_cv, extra=lambda g, im, t, dur: put(im, boxed("155 km/h", BLACK, 150, CREAM, "#0A1524", pad=(44, 6), alpha=225), W/2, H - 240, fade(t, WT("6.2", "a hundred and fifty") - st))))
add(WT("6.2", "none of noaa's"), lambda st: VortexRuns(0.2, WT("6.2", "but by the") - st, WT("6.2", "fifteen of them") - st))
add(P("6.3"), lambda st: Wind("pvb", [(0, 82, -95, 14500), (6.5, 78, -95, 12000)], lo=80, hi=270, title="A BROKEN VORTEX", sub="One of the 15 runs that break it, for January 26, 2027", credit="Wind at 10 hPa in one NOAA GEFS run (member 26) started 23 Dec 2026 (public domain) · a forecast, not an observation · map: True West Canada", extra=lambda g, im, t, dur: put(im, boxed("Does Canada freeze when it breaks?", BLACK, 70, CREAM, "#0A1524", pad=(36, 8), alpha=228), W/2, H - 190, fade(t, WT("6.3", "when the vortex breaks") - st))))
add(P("6.4"), lambda st: Breaks(0.3, WT("6.4", "on the prairies") - st, WT("6.4", "in ontario") - st, step=(WT("6.4", "on the prairies") - st - 1.0)/36, t_pr2=WT("6.4", "the six weeks that followed") - st + 0.5, t_d=WT("6.4", "less than one degree") - st, t_no=WT("6.4", "there was no difference") - st))
add(P("6.5"), lambda st: TwoVortex(0.3, WT("6.5", "in twenty twenty") - st, WT("6.5", "on january sixteenth") - st))
add(P("6.6"), lambda st: PH("yukon", z=(1.0, 1.09), dark=0.15, over=caption([(WT("6.6", "worth watching") - st, "WORTH WATCHING", 110, CREAM), (WT("6.6", "it isn't worth") - st, "NOT WORTH PANICKING OVER", 110, AMBER)])))

# ================================================================ 7 your city
add(P("7.0", 0.4), lambda st: Montage(["regina", "vanbay", "toronto", "montreal"], 0.70, over=caption([(0.4, "WHAT ARE THE ODDS", 110, CREAM), (WT("7.0", "where you live") - st, "WHERE YOU LIVE?", 110, AMBER)])))
def _bt(st):
    w = lambda x, o=0: WT("7.1", x, o) - st; r = w("saskatoon four"); return Board({"Whitehorse": w("whitehorse"), "Calgary": w("calgary"), "Edmonton": w("edmonton"), "Saskatoon": r, "Regina": r + 1.15, "Winnipeg": w("winnipeg"), "Toronto": w("toronto"), "Ottawa": w("ottawa"), "Montreal": w("montreal"), "Vancouver": w("vancouver"), "Halifax": w("halifax")})
add(WT("7.0", "here's how many"), _bt)
add(P("7.2"), lambda st: PH("cgy16b", z=(1.0, 1.08), lt="CALGARY, JANUARY 2016"))
add(WT("7.2", "that year the cold"), lambda st: TempMap("201602", [(0, 56, -90, 4600), (WT("7.2", "toronto fell") - st, 46.4, -79, 2300), (12, 45.3, -77.5, 1800)], [(0, D(2016, 2, 11)), (WT("7.2", "toronto fell") - st, D(2016, 2, 13, 13)), (12, D(2016, 2, 14, 13))], leg=False, marks=[
    chip("Toronto", "−26.3", WT("7.2", "minus twenty six") - st, side="l", sub="February 13"), chip("Montréal", "−27.6", WT("7.2", "minus twenty eight") - st, side="r", sub="February 14"), chip("Ottawa", "−29.6", WT("7.2", "minus thirty") - st, side="t", sub="February 14")]))
add(P("7.3"), lambda st: Outlook([(0, 60, -96, 6900), (WT("7.3", "above ninety") - st, 53.5, -74, 3500), (WT("7.3", "in southern alberta") - st - 0.4, 53.5, -74, 3400), (WT("7.3", "fifty to seventy") - st, 51.8, -112, 2300), (17.5, 51.6, -112, 1950)], t_leg=0.5, title="CHANCE OF A WARMER WINTER", marks=[
    dict(kind="text", lat=52.6, lon=-72.5, name="OVER 90%", size=110, t=WT("7.3", "above ninety") - st, out=WT("7.3", "in southern alberta") - st, fill="#FFFFFF"), dict(lat=50.7, lon=-113.2, name="Southern Alberta", val="50–70%", t=WT("7.3", "fifty to seventy") - st, side="r", col="#0F1C2E", k=1.35)]))
add(P("7.4"), lambda st: PH("vanrain", z=(1.0, 1.10), over=caption([(WT("7.4", "a wetter winter") - st, "B.C. SOUTH COAST", 60, AMBER), (WT("7.4", "a wetter winter") - st + 0.2, "WETTER", 130, CREAM), (WT("7.4", "with more rain") - st, "More rain than snow at low elevations", 56, CREAM)])))
add(WT("7.4", "drier weather in"), lambda st: PH("chinook", z=(1.0, 1.10), c1=(.55, .55), dark=0.30, over=caption([(0.2, "ALBERTA, PARTS OF SASKATCHEWAN AND MANITOBA", 56, AMBER), (0.35, "DRIER", 130, CREAM), (WT("7.4", "with more thaws") - st, "With more thaws", 56, CREAM)])))
add(WT("7.4", "and in atlantic canada"), lambda st: PH("atlantic", z=(1.0, 1.10), over=caption([(0.2, "ATLANTIC CANADA", 60, AMBER), (WT("7.4", "more time near") - st, "NEAR FREEZING", 130, CREAM), (WT("7.4", "which can mean") - st, "Snow, rain or freezing rain", 56, CREAM)])))

# ================================================================ 8 what to watch
add(P("8.0", 0.4), lambda st: Dates((WT("8.0", "on december thirty") - st, WT("8.0", "from new year's") - st, WT("8.0", "and after the middle") - st)))
add(WT("8.0", "check your forecast"), lambda st: PH("drift", z=(1.0, 1.09), dark=0.2, over=caption([(WT("8.0", "a week is about") - st, "ABOUT A WEEK’S NOTICE", 110, CREAM)])))
add(WT("8.0", "and after the middle"), lambda st: Dates((-9, -9, 0.1)))

# ================================================================ 9 who owns this winter
add(P("9.0", 0.4), lambda st: Outlook([(0, 60, -97, 6900), (7.2, 56, -103, 4900)], t_leg=None, extra=lambda g, im, t, dur: put(im, boxed("El Niño does.", BLACK, 120, AMBER, "#0A1524", pad=(44, 8), alpha=228), W/2, H - 230, fade(t, WT("9.0", "el nino does") - st))))
add(P("9.1"), lambda st: TempMap("202401", [(0, 58, -113, 4300), (5.5, 54.6, -113.5, 2900)], [(0, D(2024, 1, 9, 12)), (5.5, D(2024, 1, 13, 15))], leg=False, on="west"))
add(WT("9.1", "and both times"), lambda st: SameStart((0.25, 0.9, 1.9)))
add(WT("9.2", "the mild forecast"), lambda st: QUOTE("not an indication to put away the winter jacket by any means", "Jennifer Smith, Environment Canada", "On the mild outlook · CBC News, December 8, 2026", "ottawa", size=80, t=WT("9.2", "not an indication") - st, t_who=0.3))
add(P("9.3"), lambda st: PH("ice98", z=(1.0, 1.10), over=caption([(0.3, "WHERE WERE YOU IN", 84, CREAM), (WT("9.3", "january nineteen") - st, "JANUARY 1998?", 130, AMBER)])))
add(WT("9.3", "or january twenty"), lambda st: PH("frost", z=(1.0, 1.10), dark=0.38, over=caption([(0.1, "OR JANUARY 2024?", 130, AMBER)])))
add(WT("9.3", "and after new year"), lambda st: EndCard(0.6))

def PH(key, **kw): return Photo(key, **kw)
def build():
    out = []; S = sorted(SHOTS, key=lambda x: x[0])
    for i, (t, fn) in enumerate(S):
        v = fn(t); v._start = t; v._end = S[i+1][0] if i+1 < len(S) else TOTAL; out.append(v)
    return out
if __name__ == "__main__":
    L = build(); print(len(L), "shots; total", TOTAL, "; shortest", sorted(round(v._end - v._start, 1) for v in L)[:6], "longest", sorted((round(v._end - v._start, 1) for v in L), reverse=True)[:8])
    for i, v in enumerate(L): print(f"{i:02d} {v._start:7.2f} {v._end - v._start:5.1f}s {type(v).__name__} {getattr(v, 'key', '') or ''}")
