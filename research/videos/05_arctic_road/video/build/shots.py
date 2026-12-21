import json, re, difflib
from lib import *
from vis import *
from content import SECTIONS, NSEC

TL = json.load(open(SP + "/timeline.json"))
PARA = {p["id"]: p for p in TL["paragraphs"]}
SECT = {s["n"]: s for s in TL["sections"]}
TOTAL = TL["total"]
def _n(w): return re.sub(r"[^a-z0-9']", "", w.lower().replace("\u2019", "'").replace("ñ", "n"))
def _toks(p): return [x for x in (_n(w) for w in re.split(r"[\s\-\u2013\u2014\u2026]+", p)) if x]
ALIGN = {}
for s in range(1, NSEC + 1):
    exp, own = [], []
    for j, p in enumerate(SECTIONS[s-1][2]):
        for t in _toks(p): exp.append(t); own.append(j)
    ws = TL["words"][str(s)]
    hyp = [_n(w[0]) for w in ws]
    sm = difflib.SequenceMatcher(None, exp, hyp, autojunk=False)
    m = {}
    for a_, b_, k in sm.get_matching_blocks():
        for q in range(k): m[a_+q] = b_+q
    ALIGN[s] = (exp, own, ws, m)

def P(pid, lead=0.25):
    return max(0.0, PARA[pid]["start"] - lead)
def WT(pid, phrase, occ=0, edge="start", lead=0.12):
    s, j = map(int, pid.split("."))
    exp, own, ws, m = ALIGN[s]
    toks = _toks(phrase)
    hits = [i for i in range(len(exp)-len(toks)+1) if own[i] == j and exp[i:i+len(toks)] == toks]
    if len(hits) <= occ: raise KeyError(f"{pid}: '{phrase}' not in script text")
    i = hits[occ]
    rng = range(i, i+len(toks)) if edge == "start" else range(i+len(toks)-1, i-1, -1)
    for k in rng:
        if k in m:
            w = ws[m[k]]
            return (w[1] - lead - 0.3*(k-i)) if edge == "start" else w[2]
    lo = max([k for k in m if k < i], default=None); hi = min([k for k in m if k > i], default=None)
    return ws[m[lo]][2] if lo is not None else ws[m[hi]][1]

SHOTS = []
def add(t, fn): SHOTS.append((round(t, 3), fn))
def rel(t_abs, st): return max(0.0, t_abs - st)
C = lambda name, place: mc(name, *PLACES[place])
def pins(names, t=None, **kw):
    out = []
    for i, n in enumerate(names):
        L = {"kind": "pin", "place": n, **kw}
        if t is not None: L.update(t=t[i] if isinstance(t, (list, tuple)) else t, d=0.4)
        out.append(L)
    return out

# ---- reusable map layers
FIX_PEEL = PEEL_X
RIV8 = [{"kind": "river", "name": "Peel", "w": 10, "fix": FIX_PEEL, "color": RIVER_C}, {"kind": "river", "name": "Arctic Red", "w": 8, "color": RIVER_C}]
RIVR = [{"kind": "river", "name": "Peel", "w": 6}, {"kind": "river", "name": "Mackenzie", "w": 8}, {"kind": "river", "name": "Arctic Red", "w": 5}, {"kind": "river", "name": "Yukon", "w": 6}]
def marks(t=None, text=False, size=1.0, **kw):
    a = {"kind": "mark", "ll": PEEL_X, "size": size, "live": True, **kw}; b = {"kind": "mark", "ll": MACK_X, "size": size, "live": True, **kw}
    if text: a.update(text="PEEL RIVER", sub="km 74 · no bridge", dx=-44, dy=-10); b.update(text="MACKENZIE RIVER", sub="km 144 · no bridge", dx=44, dy=40)
    if t is not None: a.update(t=t[0], d=0.5); b.update(t=t[1], d=0.5)
    return [a, b]
DEMP = {"kind": "line", "pts": "dempster", "w": 9}
ITH = {"kind": "line", "pts": "hwy10", "w": 9, "color": NEW_C}
H8 = {"kind": "line", "pts": "hwy8", "w": 11}
def lab(name, lat, lon, text, size=46, color="#7C93A6", **kw): return {"kind": "label", "lat": lat, "lon": lon, "text": text, "font": BLACK, "size": size, "color": color, **kw}
LAB_R = [lab("route", 64.9, -144.8, "ALASKA", 40), lab("route", 64.6, -135.4, "YUKON", 50), lab("route", 65.2, -127.6, "NORTHWEST TERRITORIES", 44),
         lab("route", 70.35, -137.5, "ARCTIC OCEAN", 46, color="#9DB7C9")]
LAB_8 = [lab("nwt8", 67.3, -136.8, "YUKON", 40), lab("nwt8", 67.75, -132.25, "NORTHWEST TERRITORIES", 34),
         {"kind": "label", "lat": 67.93, "lon": -134.02, "text": "Mackenzie River", "font": ITAL, "size": 34, "color": "#3E7F99"},
         {"kind": "label", "lat": 67.18, "lon": -134.72, "text": "Peel River", "font": ITAL, "size": 34, "color": "#3E7F99"},
         {"kind": "label", "lat": 67.2, "lon": -133.45, "text": "Arctic Red River", "font": ITAL, "size": 30, "color": "#3E7F99"}]
CROSS_C = mc("nwt8", 67.42, -134.35)

# ================================================================ 1 two gaps in the road (cold open)
add(0.0, lambda st: Map("wide", "light", z=(1.25, 2.3), c0=(.46, .40), c1=mc("wide", 66.7, -135.5),
        layers=[{"kind": "line", "pts": "route", "w": 6, "t": 0.9, "d": 3.2, "head": True},
                lab("wide", 63.3, -136.5, "YUKON", 34), lab("wide", 64.3, -122.5, "NORTHWEST TERRITORIES", 34), lab("wide", 64.8, -150.5, "ALASKA", 34),
                lab("wide", 72.6, -137.0, "ARCTIC OCEAN", 36, color="#9DB7C9")] + marks(t=(rel(WT("1.0", "is cut off"), st),)*2, size=0.55)))
add(P("1.1"), lambda st: Map("nwt8", "light", z=(1.25, 1.5), c0=CROSS_C, c1=CROSS_C,
        layers=RIV8 + [H8] + LAB_8[2:] + marks(text=True) + pins(["Fort McPherson"], dx=-24, dy=-30, fs=0.9) + pins(["Tsiigehtchic"], dx=24, dy=-28, fs=0.9),
        lt="TWO RIVERS · NO BRIDGE"))
add(P("1.2"), lambda st: PH("peel_ferry", z=(1.0, 1.1), c0=(.5, .5), c1=(.6, .45), lt="SUMMER: A FERRY"))
add(WT("1.2", "in winter"), lambda st: PH("icecross", z=(1.0, 1.1), c0=(.5, .5), c1=(.5, .55), lt="WINTER: A ROAD ON THE ICE"))
add(WT("1.2", "and in between"), lambda st: BIG("about a month", "each autumn and each spring, you can't do either", kicker="In between", size=170, bg="photo:peel_ice"))
add(P("1.3"), lambda st: Map("route", "light", z=(1.7, 2.0), c0=mc("route", 67.6, -134.4), c1=mc("route", 68.75, -133.6),
        layers=RIVR + [DEMP, {**ITH, "t": rel(WT("1.3", "in twenty seventeen"), st), "d": 3.0}] + marks(size=0.7) +
               pins(["Inuvik"], dx=-26) + pins(["Tuktoyaktuk"], t=[rel(WT("1.3", "to the arctic coast"), st)], big=True, dx=26) + [LAB_R[3]],
        lt="INUVIK–TUKTOYAKTUK HIGHWAY · OPENED 2017"))
add(WT("1.3", "a hundred and thirty-eight"), lambda st: STATS(None, [("138 km", "of gravel"), ("4 years", "to build"), ("$299 million", "approved budget")],
        kicker="Inuvik–Tuktoyaktuk Highway", bg="photo:ith5",
        times=[0.3, rel(WT("1.3", "four years"), st), rel(WT("1.3", "two hundred and ninety-nine"), st)]))
add(WT("1.3", "that highway is open"), lambda st: PH("ith_hills", z=(1.0, 1.1), c0=(.5, .55), c1=(.5, .5), lt="THE NEW HIGHWAY: OPEN ALL YEAR"))
add(WT("1.3", "the road you need"), lambda st: Map("nwt8", "light", z=(1.5, 1.35), c0=CROSS_C, c1=CROSS_C,
        layers=RIV8 + [H8] + LAB_8[2:] + marks(text=True) + pins(["Fort McPherson"], dx=-24, dy=-30, fs=0.9) + pins(["Tsiigehtchic"], dx=24, dy=-28, fs=0.9),
        lt="THE ROAD YOU NEED TO REACH IT: NOT"))
def _exact(st):
    L = RIVR + [DEMP, ITH] + pins(["Inuvik"], dx=-26) + pins(["Tuktoyaktuk"], dx=26)
    L += [{"kind": "label", "lat": 69.05, "lon": -131.2, "text": "Inuvik–Tuktoyaktuk Highway: open all year", "font": BOLD, "size": 30, "color": "#1E7F5C", "stroke": 7, "anchor": "lm",
           "t": rel(WT("1.4", "not the new highway"), st), "d": 0.4},
          {"kind": "label", "lat": 65.6, "lon": -136.9, "text": "Dempster Highway: stays open", "font": BOLD, "size": 30, "color": "#1E7F5C", "stroke": 7, "anchor": "lm",
           "t": rel(WT("1.4", "not the dempster highway"), st), "d": 0.4}]
    L += [{**mk, "t": rel(WT("1.4", "two river crossings"), st), "d": 0.5, "size": 0.75} for mk in marks()]
    L += [{"kind": "label", "lat": 67.25, "lon": -132.9, "text": "What closes: two river crossings", "font": BLACK, "size": 34, "color": GAP_C, "stroke": 8, "anchor": "lm",
           "t": rel(WT("1.4", "two river crossings"), st), "d": 0.4}]
    return Map("route", "light", z=(1.3, 1.45), c0=mc("route", 66.9, -133.6), c1=mc("route", 67.1, -133.4), layers=L, lt="WHAT CLOSES: TWO RIVER CROSSINGS ON THE DEMPSTER HIGHWAY")
add(P("1.4"), _exact)
add(WT("1.4", "and with them"), lambda st: BIG("≈ 5,000", "people whose only road south crosses these rivers", kicker="Fort McPherson · Tsiigehtchic · Inuvik · Tuktoyaktuk",
        sub2="4,859 in the 2021 census", size=210, bg="photo:inuvik_skyline"))
add(P("1.5"), lambda st: FerryChart(t_dots=0.2, sweep=2.2, t_2026=rel(WT("1.5", "than in any normal year"), st)))
add(WT("1.5", "and on the twenty-first"), lambda st: Bars("21 DECEMBER 2026", "More than six weeks after the Mackenzie ferry stopped", [
        ("Mackenzie ice crossing\nposted limit (GNWT)", 10000, "10,000 kg", TEAL, 0.4),
        ("Loaded freight truck\ntrucking company, to CBC", 40000, "about 40,000 kg", AMBER, rel(WT("1.5", "the ice there still"), st))], 56000,
        credit="Sources: GNWT DriveNWT road map, read 21 Dec 2026 · freight weight: CBC, 2017"))
add(P("1.6"), lambda st: LIST("Three questions", ["Why is there still no bridge?", "What does the gap cost?", "Why is it moving?"], bg="photo:icecross", size=56,
        times=[0.3, rel(WT("1.6", "what does the gap cost"), st), rel(WT("1.6", "and why is it moving"), st)]))
add(WT("1.6", "this is the story", lead=0.5), lambda st: PH("icecross", z=(1.06, 1.12), c0=(.5, .5), c1=(.5, .5), dark=0.25))
add(SECT[1]["end"] + 0.15, lambda st: TitleCard())

# ================================================================ 2 the road
def _counter(total, t0, d, label):
    def ov(im, t, dur):
        p = max(0.0, min(1.0, (t - t0) / d)); km = int(round(total * p / 5.0) * 5) if p < 1 else total
        tile = text_tile(f"{km} km", font(BLACK, 110), NAVY); lab_ = cached(("cnt", label), lambda: text_tile(label, font(SEMI, 30), "#40607A", tracking=3))
        bw = max(470, lab_.width + 72)
        box = Image.new("RGBA", (bw, 200), (0, 0, 0, 0)); ImageDraw.Draw(box).rounded_rectangle((0, 0, bw - 1, 199), radius=18, fill=(255, 255, 255, 232))
        box.paste(lab_, (36, 22), lab_); box.paste(tile, (30, 62), tile)
        paste(im, box, (90, 150), fade(t, max(0, t0 - 0.4)))
    return ov
add(P("2.0"), lambda st: Map("route", "light", z=(1.0, 1.08), c0=(.5, .56), c1=(.5, .5),
        layers=RIVR + LAB_R + [{"kind": "line", "pts": "dempster", "w": 9, "t": 1.4, "d": 9.6, "lin": True, "head": True}] +
               pins(["Dawson City"], dx=-26) +
               pins(["Inuvik"], t=[rel(WT("2.0", "to inuvik"), st)], big=True, dx=26),
        overlay=_counter(737, 1.4, 9.6, "DEMPSTER HIGHWAY · ABOUT"), lt="DEMPSTER HIGHWAY · YUKON HIGHWAY 5 / NWT HIGHWAY 8"))
add(P("2.1"), lambda st: PH("tombstone", z=(1.0, 1.1), c0=(.5, .5), c1=(.55, .5), lt="TOMBSTONE TERRITORIAL PARK, YUKON"))
add(WT("2.1", "and the arctic circle"), lambda st: PH("arctic_circle2", z=(1.0, 1.1), c0=(.5, .5), c1=(.55, .45), lt="THE ARCTIC CIRCLE · 66° 33′ N"))
add(WT("2.1", "no other highway"), lambda st: PH("richardson", z=(1.0, 1.1), c0=(.5, .55), c1=(.5, .5), lt="THE RICHARDSON MOUNTAINS"))
add(WT("2.1", "the first services"), lambda st: PH("eagle_plains", z=(1.0, 1.08), c0=(.5, .5), c1=(.5, .45), lt="EAGLE PLAINS · KM 369 · THE ONLY HOTEL ON THE ROUTE"))
add(P("2.2"), lambda st: PH("eagle_plateau", z=(1.0, 1.1), c0=(.5, .6), c1=(.5, .5), lt="A GRAVEL ROAD"))
add(P("2.3"), lambda st: CrossSection(t_pad=rel(WT("2.3", "they built up"), st), t_label=rel(WT("2.3", "between one point two"), st),
        t_heat=rel(WT("2.3", "which keeps the heat"), st)))
YR = lambda y: (y - 1957.5) / (1980.5 - 1957.5)
add(P("2.4"), lambda st: Events("BUILDING THE DEMPSTER", "Twenty years, with an eight-year stop", [
        (YR(1959), "JAN 1959", "Work begins at Dawson", 0.4, AMBER, "up"),
        (YR(1962), "1962", "Stops, with 115 km built", rel(WT("2.4", "it stopped three years later"), st), RED, "down"),
        (YR(1970), "1970", "Work starts again", rel(WT("2.4", "it started again"), st), AMBER, "up"),
        (YR(1978), "1978", "Last section finished", rel(WT("2.4", "the last section"), st), AMBER, "down"),
        (YR(1979.6), "AUG 1979", "Officially opened", rel(WT("2.4", "officially opened"), st), TEAL, "up")],
        spans=[(YR(1959), YR(1962), AMBER, 0.8, None, False), (YR(1962), YR(1970), DIM, rel(WT("2.4", "it stopped three years later"), st) + 0.4, None, True),
               (YR(1970), YR(1978), AMBER, rel(WT("2.4", "it started again"), st) + 0.3, None, False)],
        ticks=[(YR(y), str(y)) for y in (1960, 1965, 1970, 1975, 1980)], foot="The cost: $132 million", t_foot=rel(WT("2.4", "the cost"), st),
        credit="Source: Wikipedia, Dempster Highway"))
add(P("2.5"), lambda st: PH("richardsons2", z=(1.0, 1.1), c0=(.5, .5), c1=(.45, .5), lt="NAMED FOR WILLIAM DEMPSTER, NORTH-WEST MOUNTED POLICE · WINTER PATROL, 1911"))
TUK_C0, TUK_C1 = mc("route", 68.75, -133.9), mc("route", 68.95, -133.5)
add(P("2.6"), lambda st: Map("route", "light", z=(2.1, 2.3), c0=TUK_C0, c1=TUK_C1,
        layers=RIVR + [DEMP, LAB_R[3]] + pins(["Inuvik"], big=True, dx=-26) + pins(["Tuktoyaktuk"], t=[rel(WT("2.6", "to tuktoyaktuk"), st)], dx=26) +
               [{"kind": "arrow", "a": PLACES["Inuvik"], "b": PLACES["Tuktoyaktuk"], "bend": 0.16, "color": "#7FA7B6", "w": 8, "dash": (20, 14), "head": False,
                 "text": "winter only: an ice road (shown schematically)", "tsize": 28, "tdx": -30, "anchor": "rm", "tcolor": "#40607A",
                 "t": rel(WT("2.6", "or you waited for winter"), st), "d": 1.5}],
        lt="FOR ALMOST 40 YEARS, THE ROAD ENDED AT INUVIK"))
add(WT("2.6", "and drove an ice road"), lambda st: PH("mackd", z=(1.0, 1.1), c0=(.5, .5), c1=(.5, .45), lt="THE ICE ROAD TO TUKTOYAKTUK (2008)"))
add(P("2.7"), lambda st: Map("route", "light", z=(2.3, 2.1), c0=TUK_C1, c1=TUK_C0,
        layers=RIVR + [DEMP, LAB_R[3], {**ITH, "t": 0.5, "d": 3.2}] + pins(["Inuvik"], big=True, dx=-26) + pins(["Tuktoyaktuk"], big=True, dx=26),
        lt="INUVIK–TUKTOYAKTUK HIGHWAY · 138 KM · OPENED 15 NOVEMBER 2017"))
add(WT("2.7", "like the dempster"), lambda st: PH("ith3", z=(1.0, 1.1), c0=(.5, .55), c1=(.5, .5), lt="BUILT UP, NOT DUG IN"))
add(WT("2.7", "the territorial government says"), lambda st: LIST("How it was built", ["Fabric between the ground and the road, along the entire route",
        "Most of the building done in winter, to protect the permafrost"], kicker="Government of the Northwest Territories", size=44, bg="photo:ith5",
        times=[rel(WT("2.7", "fabric was laid"), st), rel(WT("2.7", "and that most of the building"), st)]))
add(WT("2.7", "it calls this"), lambda st: PH("tuk_ocean", z=(1.0, 1.1), c0=(.5, .5), c1=(.6, .55), lt="GNWT: “THE FIRST IN CANADA TO REACH THE ARCTIC OCEAN”"))
add(P("2.8"), lambda st: Map("route", "light", z=(1.0, 1.06), c0=(.5, .5), c1=(.5, .5),
        layers=RIVR + LAB_R + [{"kind": "line", "pts": "route", "w": 9, "t": 0.3, "d": 4.5, "lin": True, "head": True}, {**ITH, "t": 4.8, "d": 0.5}] +
               pins(["Dawson City"], dx=-26) + pins(["Inuvik"], dx=-26) + pins(["Tuktoyaktuk"], dx=26) +
               marks(t=(rel(WT("2.8", "most of the year"), st),)*2, size=0.8),
        overlay=_counter(875, 0.3, 4.5, "TO THE ARCTIC OCEAN · ABOUT"), lt="ABOUT 875 KM TO THE ARCTIC OCEAN"))

# ================================================================ 3 two rivers
add(P("3.0"), lambda st: PH("border_sign", z=(1.0, 1.1), c0=(.5, .5), c1=(.5, .45), lt="THE YUKON–NWT BORDER (PHOTO: 2010)"))
add(WT("3.0", "it reaches the peel river") - 1.3, lambda st: Map("nwt8", "light", z=(1.0, 1.12), c0=(.5, .52), c1=(.52, .5),
        layers=RIV8 + LAB_8 + [{**H8, "t": 0.2, "d": 4.5, "lin": True, "head": True}] +
               [{"kind": "pin", "place": "Border", "text": "Yukon–NWT border · km 0", "dx": 24, "dy": -34, "fs": 0.8, "size": 0.8}] +
               pins(["Fort McPherson"], dx=-24, dy=-30, fs=0.9) + pins(["Tsiigehtchic"], dx=24, dy=-28, fs=0.9) + pins(["Inuvik"], dx=-26, big=True) +
               [{"kind": "mark", "ll": PEEL_X, "live": True, "t": rel(WT("3.0", "it reaches the peel river"), st), "d": 0.5, "text": "PEEL RIVER · KM 74", "dx": -44, "dy": 44},
                {"kind": "mark", "ll": MACK_X, "live": True, "t": rel(WT("3.0", "the mackenzie"), st), "d": 0.5, "text": "MACKENZIE RIVER · KM 144", "dx": 44, "dy": 44}],
        lt="NWT HIGHWAY 8: THE DEMPSTER, BORDER TO INUVIK"))
add(P("3.1"), lambda st: PH("mack_ferry2", z=(1.0, 1.1), c0=(.5, .5), c1=(.55, .45), lt="NO BRIDGES · TWO FERRIES, RUN BY THE TERRITORIAL GOVERNMENT · FREE"))
add(P("3.2"), lambda st: PH("peel_ferry", z=(1.08, 1.0), c0=(.6, .45), c1=(.5, .5), lt="PEEL RIVER, NEAR FORT McPHERSON"))
add(WT("3.2", "it's the abraham francis"), lambda st: STATS("M.V. Abraham Francis", [("Cable ferry", "Peel River"), ("600 m", "crossing"), ("5 min", "to cross")],
        kicker="Peel River · Dempster Highway km 74", bg="photo:peel_ferry",
        times=[rel(WT("3.2", "a cable ferry"), st), rel(WT("3.2", "about six hundred metres"), st), rel(WT("3.2", "in five minutes"), st)]))
add(P("3.3"), lambda st: PH("louis_cardinal", z=(1.0, 1.08), c0=(.5, .5), c1=(.55, .5), lt="M.V. LOUIS CARDINAL · MACKENZIE RIVER · BUILT 1972"))
add(WT("3.3", "its crossing is about"), lambda st: STATS("M.V. Louis Cardinal", [("900 m", "crossing"), ("8 min", "to cross"), ("3 stops", "not just back and forth")],
        kicker="Mackenzie River · Dempster Highway km 144", bg="photo:mack_ferry",
        times=[0.3, rel(WT("3.3", "and takes eight minutes"), st), rel(WT("3.3", "it makes three stops"), st)]))
add(WT("3.3", "the two ends of the highway", lead=0.5), lambda st: Ferry3(times=(0.3, rel(WT("3.3", "and the community of tsiigehtchic"), st), rel(WT("3.3", "and the community of tsiigehtchic"), st) + 1.6)))
add(WT("3.3", "which sits where"), lambda st: PH("mack_summer", z=(1.0, 1.1), c0=(.5, .5), c1=(.6, .45), lt="TSIIGEHTCHIC · WHERE THE ARCTIC RED RIVER JOINS THE MACKENZIE"))
add(P("3.4"), lambda st: PH("icecross", z=(1.0, 1.1), c0=(.5, .55), c1=(.45, .5), lt="WINTER: THE ICE CROSSING AT TSIIGEHTCHIC"))
add(WT("3.4", "according to cbc news"), lambda st: LIST("Building an ice crossing", ["Ice augers", "Ice-making and flooding machines"], kicker="According to CBC News", size=54,
        bg="photo:nwtice", times=[rel(WT("3.4", "they use ice augers"), st), rel(WT("3.4", "and ice-making"), st)]))
add(WT("3.4", "the government posts"), lambda st: PH("mackcross", z=(1.0, 1.1), c0=(.5, .5), c1=(.5, .45), lt="A POSTED WEIGHT LIMIT, RAISED AS THE ICE THICKENS"))
add(P("3.5"), lambda st: YearRing(times=(rel(WT("3.5", "a ferry in summer"), st), rel(WT("3.5", "ice in winter"), st), rel(WT("3.5", "the trouble is"), st))))

# ================================================================ 4 the gap
add(P("4.0"), lambda st: RiverGap("autumn", t_text=rel(WT("4.0", "too much ice"), st), t_text2=rel(WT("4.0", "and not nearly enough"), st)))
add(WT("4.0", "cbc described it", lead=0.4), lambda st: QUOTE("where the ice is too thin for trucks and too thick for ferries.", "CBC Radio, March 2022", size=68, bg="photo:peel_ice", at=0.8))
add(P("4.1"), lambda st: RiverGap("spring", t_text=rel(WT("4.1", "the ice crossing closes"), st), t_text2=rel(WT("4.1", "weeks before"), st)))
add(P("4.2"), lambda st: CARD("How long does that last?", tsize=110, bg="photo:tsiig_ferry"))
add(WT("4.2", "the territorial government publishes"), lambda st: DateTable(t_note=rel(WT("4.2", "so we counted"), st)))
DA = lambda m, d_: ((__import__("datetime").date(2024, m, d_) - __import__("datetime").date(2024, 10, 20)).days) / 48.0
DS = lambda m, d_: ((__import__("datetime").date(2024, m, d_) - __import__("datetime").date(2024, 4, 28)).days) / 45.0
add(P("4.3"), lambda st: CARD("Every year from 1993", kicker="What we measured", sub="The stretch when you could not drive the whole route", tsize=110, bg="photo:tsiig_ferry"))
add(WT("4.3", "in autumn that's", lead=0.5), lambda st: Events("HOW WE COUNTED: AUTUMN", "Example: autumn 2024 · dates from the Government of the Northwest Territories", [
        (DA(10, 27), "27 OCT", "Mackenzie ferry: last day", rel(WT("4.3", "from the day the first ferry stopped"), st), TEAL, "up"),
        (DA(11, 5), "5 NOV", "Peel ferry: last day", rel(WT("4.3", "from the day the first ferry stopped"), st) + 0.9, DIM, "down"),
        (DA(11, 25), "25 NOV", "Peel ice crossing opens", rel(WT("4.3", "to the day the last ice crossing opened"), st) - 0.2, DIM, "down"),
        (DA(11, 30), "30 NOV", "Mackenzie ice crossing opens", rel(WT("4.3", "to the day the last ice crossing opened"), st) + 0.7, ICE, "up")],
        spans=[(DA(10, 27), DA(11, 30), RED, rel(WT("4.3", "to the day the last ice crossing opened"), st) + 1.2, "34 days: you could not drive the whole route", False)],
        ticks=[(DA(10, 20), "20 Oct"), (DA(11, 1), "1 Nov"), (DA(11, 15), "15 Nov"), (DA(12, 1), "1 Dec")],
        credit="Data: Government of the Northwest Territories, ferry and ice-crossing open/close dates · count: True West Canada"))
add(WT("4.3", "in spring from the day"), lambda st: Events("HOW WE COUNTED: SPRING", "Example: spring 2024 · dates from the Government of the Northwest Territories", [
        (DS(5, 6), "6 MAY", "Mackenzie ice crossing closes", 0.4, ICE, "up"),
        (DS(5, 10), "10 MAY", "Peel ice crossing closes", 1.0, DIM, "down"),
        (DS(6, 3), "3 JUNE", "Mackenzie ferry starts", rel(WT("4.3", "to the day the last ferry started"), st) - 1.1, DIM, "down"),
        (DS(6, 4), "4 JUNE", "Peel ferry starts", rel(WT("4.3", "to the day the last ferry started"), st) - 0.5, TEAL, "up")],
        spans=[(DS(5, 6), DS(6, 4), RED, rel(WT("4.3", "to the day the last ferry started"), st) + 0.0, "29 days", False)],
        ticks=[(DS(5, 1), "1 May"), (DS(5, 15), "15 May"), (DS(6, 1), "1 June")],
        credit="Data: Government of the Northwest Territories, ferry and ice-crossing open/close dates · count: True West Canada"))
add(P("4.4"), lambda st: GapChart("autumn", t_bars=0.3, t_med=rel(WT("4.5", "in autumn the typical gap"), st)))
add(WT("4.5", "in spring"), lambda st: GapChart("spring", t_bars=-9, t_med=0.25))
add(WT("4.5", "about a month twice a year"), lambda st: COMPARE(("30 days", "autumn", "Typical gap"), ("29 days", "spring", "Typical gap"),
        title="About a month, twice a year", foot="Roughly two months out of every twelve · our count from GNWT's published dates", times=(0.2, 0.5), bg="photo:peel_ice"))
add(P("4.6"), lambda st: GapChart("autumn", t_bars=-9, t_med=0.0, hl={1997: "1997: 44 days"}, t_hl=rel(WT("4.6", "in the autumn of nineteen ninety-seven"), st)))
add(WT("4.6", "in the spring of two thousand and four"), lambda st: GapChart("spring", t_bars=-9, t_med=0.0, hl={2004: "2004: 53 days"}, t_hl=0.5))
add(P("4.7"), lambda st: PH("mackcross", z=(1.1, 1.0), c0=(.5, .45), c1=(.5, .5), lt="COUNTED FROM THE FIRST DAY A LIGHT VEHICLE IS ALLOWED ON THE ICE"))

# ================================================================ 5 cars and trucks
add(P("5.0"), lambda st: PH("peel_ice", z=(1.0, 1.1), c0=(.5, .5), c1=(.55, .5), lt="THE FROZEN PEEL RIVER"))
add(WT("5.0", "in november twenty twenty-five"), lambda st: Bars("WHAT THE ICE HAS TO CARRY", "Posted limit when a crossing opens, against a loaded freight truck", [
        ("Opening limit\nPeel crossing, Nov 2025 (CBC)", 5000, "5,000 kg", TEAL, rel(WT("5.0", "under five thousand"), st)),
        ("Loaded freight truck\ntrucking company, to CBC", 40000, "about 40,000 kg", AMBER, rel(WT("5.1", "around forty thousand"), st))], 50000,
        foot="5,000 kg: cars and pickups", t_foot=rel(WT("5.0", "that's cars and pickups"), st), credit="Sources: CBC News, November 2025 and December 2017"))
add(WT("5.1", "so the trucks wait"), lambda st: PH("truck", z=(1.0, 1.1), c0=(.5, .5), c1=(.5, .45), lt="SO THE TRUCKS WAIT, WHILE THE ICE THICKENS"))
D17 = lambda m, d_: ((__import__("datetime").date(2017, m, d_) - __import__("datetime").date(2017, 10, 28)).days) / 56.0
add(P("5.2"), lambda st: Events("AUTUMN 2017: CARS, THEN TRUCKS", "Mackenzie River crossing", [
        (D17(11, 4), "4 NOV", "Ferry's last day (GNWT)", 0.6, TEAL, "up"),
        (D17(11, 18), "18 NOV", "Ice crossing opens (GNWT)", rel(WT("5.2", "opening on the eighteenth"), st), ICE, "down"),
        (D17(12, 14), "MID-DECEMBER", "First freight across · limit 19,000 kg (CBC)", rel(WT("5.2", "until the middle of december"), st), AMBER, "up")],
        spans=[(D17(11, 4), D17(11, 18), RED, rel(WT("5.2", "opening on the eighteenth"), st) + 0.5, "no crossing", False),
               (D17(11, 18), D17(12, 14), AMBER, rel(WT("5.2", "until the middle of december"), st) + 0.4, "light vehicles only", True)],
        ticks=[(D17(11, 1), "1 Nov"), (D17(11, 15), "15 Nov"), (D17(12, 1), "1 Dec"), (D17(12, 15), "15 Dec")],
        foot="19,000 kg: less than half a normal load", t_foot=rel(WT("5.2", "less than half"), st),
        credit="Sources: GNWT historical dates · CBC News, 18 December 2017"))
add(P("5.3"), lambda st: QUOTE("During the nine weeks of winter freeze and about six weeks of spring thaw, groceries must be driven to Yellowknife and then flown into Inuvik.",
        "CBC Radio, March 2022", size=56, bg="photo:inuvik_skyline", at=rel(WT("5.3", "during the nine weeks", lead=0.5), st)))
add(WT("5.3", "groceries must be driven"), lambda st: Map("supply", "light", z=(1.0, 1.06), c0=(.5, .5), c1=(.5, .5),
        layers=[{"kind": "path", "via": (PLACES["Edmonton"], (56.2, -117.3), (58.5, -117.15), (60.0, -116.9), (60.75, -116.0), (61.1, -117.5), PLACES["Fort Providence"], (62.2, -116.5), PLACES["Yellowknife"]),
                 "color": ROAD_C, "w": 8, "t": 0.2, "d": 1.8},
                {"kind": "arrow", "a": PLACES["Yellowknife"], "b": PLACES["Inuvik"], "bend": -0.12, "color": NEW_C, "w": 9, "dash": (22, 14), "text": "by air", "tdx": 30,
                 "t": rel(WT("5.3", "and then flown"), st), "d": 1.6},
                {"kind": "line", "pts": "route", "w": 5}] + marks(size=0.5) +
               pins(["Edmonton"], dx=26) + pins(["Yellowknife"], dx=26, big=True) + pins(["Inuvik"], dx=-26, big=True),
        lt="FREEZE-UP AND THAW: BY ROAD TO YELLOWKNIFE, THEN BY AIR (CBC, 2022)", note="Edmonton–Yellowknife route simplified"))
add(P("5.4", lead=0.15), lambda st: BIG("15 weeks", "a year: nine weeks of freeze-up, about six of thaw", kicker="For grocery freight (CBC, 2022)", size=230, bg="photo:inuvik_skyline"))
def _pop(st):
    T = [rel(WT("5.5", "fort mcpherson"), st), rel(WT("5.5", "tsiigehtchic"), st), rel(WT("5.5", "beyond both rivers is inuvik"), st), rel(WT("5.5", "tuktoyaktuk"), st)]
    L = RIVR + [DEMP, ITH, LAB_R[3]] + marks(size=0.7)
    L += [{"kind": "pin", "place": "Fort McPherson", "big": True, "dx": -26, "dy": -26, "sub": "647", "t": T[0], "d": 0.4},
          {"kind": "pin", "place": "Tsiigehtchic", "big": True, "dx": 26, "dy": 40, "sub": "138", "t": T[1], "d": 0.4},
          {"kind": "pin", "place": "Inuvik", "big": True, "dx": 26, "sub": "3,137", "t": T[2], "d": 0.4},
          {"kind": "pin", "place": "Tuktoyaktuk", "big": True, "dx": 26, "sub": "937", "t": T[3], "d": 0.4}]
    return Map("route", "light", z=(1.9, 2.0), c0=mc("route", 68.0, -133.6), c1=mc("route", 68.1, -133.4), layers=L, lt="WHO'S ON THE FAR SIDE · POPULATION, 2021 CENSUS")
add(P("5.5"), _pop)
add(WT("5.5", "close to five thousand"), lambda st: BIG("4,859", "people in the four communities", kicker="2021 census", sub2="Fort McPherson 647 · Tsiigehtchic 138 · Inuvik 3,137 · Tuktoyaktuk 937",
        size=230, bg="photo:tuk_town"))
add(P("5.6"), lambda st: PH("inuvik_skyline", z=(1.0, 1.1), c0=(.45, .5), c1=(.55, .5), lt="INUVIK HAS AN AIRPORT, WITH REGULAR FLIGHTS"))
add(WT("5.6", "they're cut off by road"), lambda st: PH("inuvik_evening", z=(1.0, 1.1), c0=(.5, .5), c1=(.45, .5), lt="CUT OFF BY ROAD"))
_dv = [DEMPSTER[i] for i in range(0, len(DEMPSTER), 40)] + [DEMPSTER[-1]]
add(P("5.7"), lambda st: Map("west", "light", z=(1.0, 1.04), c0=(.5, .5), c1=(.5, .48),
        layers=[{"kind": "path", "via": tuple([PLACES["San Joaquin Valley"], (41.0, -120.5), (46.0, -117.0), (50.5, -114.2), PLACES["Edmonton"], (55.8, -120.2), (58.8, -122.7), (60.1, -128.7),
                                           PLACES["Whitehorse"], (62.8, -136.5)] + _dv),
                 "color": "#F08A24", "w": 10, "t": 0.5, "d": 6.3, "lin": True, "dot": 15},
                {"kind": "label", "lat": 36.0, "lon": -117.6, "text": "San Joaquin Valley, California", "font": BOLD, "size": 40, "color": NAVY, "stroke": 8, "anchor": "lm"}] +
               pins(["Edmonton"], dx=26) + pins(["Whitehorse"], dx=-26) + pins(["Dawson City"], dx=-26) + pins(["Inuvik"], dx=26, big=True),
        lt="AN ORANGE'S JOURNEY: MORE THAN 6,000 KM · ABOUT 8 DAYS (CBC, 2022)", note="route simplified"))
add(WT("5.7", "in inuvik a single orange"), lambda st: BIG("up to $3", "for a single orange in Inuvik", kicker="CBC, March 2022", size=230, bg="photo:inuvik_houses"))
add(P("5.8"), lambda st: COMPARE(("$186", "in Edmonton", "The same basket"), ("$337", "in Inuvik", "The same basket"), title="A basket of groceries, 2022",
        foot="81% more · NWT Bureau of Statistics, via CBC · 2022 prices",
        times=(rel(WT("5.8", "a hundred and eighty-six"), st), rel(WT("5.8", "three hundred and thirty-seven"), st)), bg="photo:inuvik_evening"))
add(P("5.9"), lambda st: PH("wright_pass", z=(1.0, 1.1), c0=(.5, .5), c1=(.5, .55), lt="THE NORTH WEST COMPANY RUNS GROCERY STORES IN THE REGION"))
add(WT("5.9", "but the most problematic", lead=0.9), lambda st: QUOTE("…but the most problematic is the river crossings.", "Justin Jones, The North West Company, to CBC (2022)", size=76, bg="photo:mack_ferry"))
add(P("5.10"), lambda st: PH("inuvik_houses", z=(1.0, 1.1), c0=(.5, .5), c1=(.55, .5), lt="RUTH WRIGHT, ELDER, INUVIK · TO CBC, 2022"))
add(WT("5.10", "if they came up here", lead=0.6), lambda st: QUOTE("If they came up here, they would just collapse.", "Ruth Wright, elder in Inuvik, to CBC", size=84, bg="photo:inuvik_houses"))
add(P("5.11"), lambda st: PH("mack_ferry", z=(1.0, 1.1), c0=(.5, .5), c1=(.5, .45), lt="OCTOBER 2026: THE GOVERNMENT'S ADVISORY"))
add(WT("5.11", "residents were encouraged"), lambda st: QUOTE("…winter roads and ice roads will likely not open until December or early January…", "GNWT advisory, as carried by My North Now, October 2026",
        role="Residents were encouraged to bring in essential goods before the ferries closed", size=62, bg="photo:mack_ferry", at=rel(WT("5.11", "because winter roads"), st)))

# ================================================================ 6 the years they nearly closed the gap
add(P("6.0"), lambda st: GapChart("autumn", t_bars=-9, ext="focus", t_ext=rel(WT("6.0", "for four years"), st)))
add(P("6.1"), lambda st: PH("utilidor", z=(1.0, 1.1), c0=(.5, .5), c1=(.55, .5), lt="INUVIK, 2013: A SHORTAGE OF NATURAL GAS FROM NEARBY WELLS (CBC)"))
add(WT("6.1", "up the dempster"), lambda st: Map("nwt8", "light", z=(1.2, 1.4), c0=mc("nwt8", 67.5, -134.6), c1=mc("nwt8", 67.6, -134.3),
        layers=RIV8 + LAB_8[2:] + [H8] + marks(text=True) + pins(["Fort McPherson"], dx=-24, dy=-30, fs=0.9) + pins(["Tsiigehtchic"], dx=24, dy=-28, fs=0.9) + pins(["Inuvik"], dx=-26, big=True),
        lt="FUEL BY TRUCK: UP THE DEMPSTER, ACROSS BOTH RIVERS"))
add(P("6.2"), lambda st: PH("peel_ferry", z=(1.0, 1.1), c0=(.5, .5), c1=(.6, .5), lt="NOVEMBER 2013: THE FERRIES KEEP RUNNING (PHOTO: SEPTEMBER 2019)"))
add(WT("6.2", "on the peel cbc reported"), lambda st: LIST("On the Peel, November 2013", ["A backhoe kept the channel open", "The ferry ran 24 hours a day"], kicker="CBC News", size=54,
        bg="photo:peel_ferry", times=[rel(WT("6.2", "it used a backhoe"), st), rel(WT("6.2", "and ran the ferry"), st)]))
add(P("6.3"), lambda st: PH("tsiig_ferry", z=(1.0, 1.1), c0=(.5, .5), c1=(.45, .45), lt="GURDEV JAGPAL · REGIONAL SUPERINTENDENT OF TRANSPORTATION, 2013"))
add(WT("6.3", "there's not much choice", lead=0.6), lambda st: QUOTE("There's not much choice. We have to do it because of Inuvik's gas problems for the town and other issues.", "Gurdev Jagpal",
        role="Regional superintendent of transportation, GNWT · to CBC, November 2013", size=60, bg="photo:tsiig_ferry"))
add(WT("6.3", "he said the longer season"), lambda st: CARD("The new norm", kicker="What Jagpal said the longer ferry season would be", tsize=130, title_color=AMBER, bg="photo:tsiig_ferry"))
add(P("6.4"), lambda st: FerryChart(t_dots=-9, t_ext=rel(WT("6.4", "from twenty thirteen"), st)))
add(WT("6.4", "and the autumn gap on the route"), lambda st: GapChart("autumn", t_bars=-9, ext="focus", t_ext=0.0,
        t_nums=[rel(WT("6.4", "four days"), st), rel(WT("6.4", "then one day"), st), rel(WT("6.4", "then seven"), st), rel(WT("6.4", "then seven again"), st)]))
add(P("6.5", lead=0.15), lambda st: BIG("2017", "the government went back to the old schedule", kicker="Then it stopped", size=250, bg="photo:mack_ferry2", at=(0.15, 1.6, 2.6)))
add(WT("6.5", "the regional superintendent by then"), lambda st: PH("louis_cardinal", z=(1.08, 1.0), c0=(.55, .5), c1=(.5, .5), lt="MERLE CARPENTER · REGIONAL SUPERINTENDENT, 2017"))
add(WT("6.5", "told cbc the") - 0.5, lambda st: QUOTE("cost was prohibitive", "Merle Carpenter", role="Regional superintendent, GNWT · to CBC, December 2017", size=110,
        bg="photo:mack_ferry2", at=0.15))
add(WT("6.5", "about a million dollars") + 0.35, lambda st: STATS("Why it was dropped", [("≈ $1 million", "to keep the ferries going for less than a month"),
        ("60%", "of that time, the Yukon side of the highway was closed anyway")], kicker="Merle Carpenter, to CBC", bg="photo:mack_ferry2",
        times=[0.1, rel(WT("6.5", "and for sixty percent"), st)]))
add(P("6.6"), lambda st: Events("NOW LOOK AT THE TIMING", "November and December 2017", [
        (D17(11, 4), "EARLY NOVEMBER", "The ferries stop", rel(WT("6.6", "the ferries stopped"), st), RED, "up"),
        (D17(11, 15), "15 NOVEMBER", "The $299 million highway to the Arctic Ocean opens", rel(WT("6.6", "on the fifteenth of november"), st), AMBER, "down"),
        (D17(12, 14), "MID-DECEMBER", "Grocery stores are flying goods in (CBC)", rel(WT("6.6", "and by the middle of december"), st), TEAL, "up")],
        ticks=[(D17(11, 1), "1 Nov"), (D17(11, 15), "15 Nov"), (D17(12, 1), "1 Dec"), (D17(12, 15), "15 Dec")],
        credit="Sources: GNWT · CBC News, November and December 2017"))
add(P("6.7"), lambda st: PH("tuk_town", z=(1.0, 1.1), c0=(.5, .5), c1=(.55, .5), lt="TUKTOYAKTUK: NOW A DRIVE FROM THE STORE IN INUVIK"))
add(P("6.8"), lambda st: CARD("The new road worked.", sub="It just led to a town that, for those weeks, the trucks couldn't reach.", tsize=110, bg="photo:ith1",
        at=(0.2, 0.3, rel(WT("6.8", "it just led"), st))))

# ================================================================ 7 why not a bridge?
add(P("7.0"), lambda st: CARD("Why not just build two bridges?", tsize=100, bg="photo:mack_bluff"))
def _study(st):
    c = Card(bg="photo:mack_bluff")
    c.add(uid(), lambda: text_tile("GOVERNMENT OF THE NORTHWEST TERRITORIES · DEPARTMENT OF TRANSPORTATION", font(SEMI, 30), TEAL, tracking=3), W/2, 300, 0.2)
    c.add(uid(), lambda: text_tile("Structural Alternatives Study", font(BLACK, 104), CREAM), W/2, 440, 0.4)
    c.add(uid(), lambda: text_tile("Peel and Mackenzie River · March 2003", font(BOLD, 52), AMBER), W/2, 570, 0.7)
    c.add(uid(), lambda: text_tile("Rough, early-stage prices for bridges, in 2002 dollars", font(SEMI, 42), CREAM), W/2, 720, rel(WT("7.1", "it included rough"), st))
    c.credit = "Our own title card of the study (not a scan) · background: " + PHOTO["mack_bluff"]["credit"]
    return c
add(WT("7.1", "in march two thousand and three"), _study)
add(P("7.2"), lambda st: Map("nwt8", "light", z=(1.25, 1.4), c0=CROSS_C, c1=CROSS_C,
        layers=RIV8 + [H8] + LAB_8[2:] + pins(["Fort McPherson"], dx=-24, dy=-30, fs=0.9) + pins(["Tsiigehtchic"], dx=24, dy=-28, fs=0.9) +
               [{"kind": "mark", "ll": PEEL_X, "live": True, "color": "#C98A12", "tcolor": NAVY, "text": "PEEL: $50 MILLION", "sub": "single-lane steel bridge, 480 m", "dx": -66, "dy": -40,
                 "t": rel(WT("7.2", "fifty million"), st) - 0.4, "d": 0.5},
                {"kind": "mark", "ll": MACK_X, "live": True, "color": "#C98A12", "tcolor": NAVY, "text": "MACKENZIE: $80 MILLION", "sub": "about a kilometre of bridge", "dx": 44, "dy": 44,
                 "t": rel(WT("7.2", "eighty million"), st) - 0.4, "d": 0.5}],
        lt="2003 GNWT STUDY · ROUGH BRIDGE PRICES · 2002 DOLLARS"))
add(P("7.3"), lambda st: QUOTE("…is not considered viable due to the extreme costs of construction.", "GNWT Department of Transportation, Structural Alternatives Study, March 2003",
        size=70, bg="photo:mack_bluff", at=rel(WT("7.3", "is not considered viable", lead=0.5), st)))
add(P("7.4"), lambda st: BIG("$20,000", "per ferry landing, per year, to maintain", kicker="For comparison · the same study", size=230, bg="photo:tsiig_ferry"))
add(P("7.5"), lambda st: CARD("The last public estimate we could find", sub="More than twenty years old. We won't guess what the bridges would cost today.", tsize=84, maxw=1600, bg="photo:mack_summer"))
add(P("7.6"), lambda st: Map("wide", "light", z=(1.5, 2.1), c0=mc("wide", 65.0, -126.5), c1=mc("wide", 62.3, -119.0),
        layers=[{"kind": "line", "pts": "route", "w": 5}] + marks(size=0.5, pulse=False) + pins(["Inuvik"], dx=-26) + pins(["Yellowknife"], dx=26) +
               pins(["Fort Providence"], dx=-26, big=True, t=[rel(WT("7.6", "far to the south"), st)]), lt="ONE CLUE, FAR TO THE SOUTH"))
add(WT("7.6", "at fort providence") + 1.0, lambda st: Map("south", "light", z=(1.15, 1.6), c0=mc("south", 61.7, -116.4), c1=C("south", "Deh Cho Bridge"),
        layers=[{"kind": "path", "via": ((60.0, -116.9), (60.75, -116.0), (61.1, -117.5), PLACES["Deh Cho Bridge"], PLACES["Fort Providence"], (61.9, -117.0), (62.55, -116.2), (62.75, -115.6), PLACES["Yellowknife"]),
                 "color": ROAD_C, "w": 8},
                {"kind": "mark", "ll": PLACES["Deh Cho Bridge"], "live": True, "color": NEW_C, "text": "DEH CHO BRIDGE", "tcolor": NAVY, "dx": -44, "dy": 46, "size": 0.9, "t": 1.0, "d": 0.5},
                {"kind": "label", "lat": 61.55, "lon": -118.9, "text": "Mackenzie River", "font": ITAL, "size": 34, "color": "#3E7F99"},
                {"kind": "label", "lat": 61.5, "lon": -114.6, "text": "Great Slave Lake", "font": ITAL, "size": 38, "color": "#3E7F99"}] +
               pins(["Fort Providence"], dx=26, dy=-20) + pins(["Yellowknife"], dx=26, big=True) + pins(["Hay River"], dx=26),
        lt="FORT PROVIDENCE · ON THE HIGHWAY TO YELLOWKNIFE", note="highway simplified"))
add(WT("7.6", "a ferry and an ice crossing"), lambda st: PH("dehcho_build", z=(1.0, 1.1), c0=(.5, .5), c1=(.5, .45), lt="THE MACKENZIE AT FORT PROVIDENCE, JULY 2011: BRIDGE UNDER CONSTRUCTION"))
add(WT("7.6", "around the time of that study"), lambda st: BIG("$55 million", "estimated cost of the Deh Cho Bridge", kicker="Around 2002–03", size=200, bg="photo:dehcho"))
add(WT("7.6", "it opened in november"), lambda st: PH("dehcho_bank", z=(1.0, 1.1), c0=(.5, .5), c1=(.55, .45), lt="DEH CHO BRIDGE · OPENED 30 NOVEMBER 2012 · TWO YEARS LATE"))
add(WT("7.6", "the final construction budget"), lambda st: COMPARE(("$55M", "estimate, 2002–03", "Estimate"), ("$202M", "final construction budget", "Final"), title="Deh Cho Bridge",
        foot="Source: Wikipedia, Deh Cho Bridge", times=(0.15, 0.5), bg="photo:dehcho_bank"))
add(P("7.7"), lambda st: BIG("3.7×", "the first number, for one bridge", kicker="More than three and a half times", sub2="$202 million ÷ $55 million", size=250, bg="photo:dehcho_bank"))
add(WT("7.7", "the dempster would need two"), lambda st: Map("nwt8", "light", z=(1.3, 1.45), c0=CROSS_C, c1=CROSS_C,
        layers=RIV8 + [H8] + LAB_8[2:] + marks(text=True) + pins(["Fort McPherson"], dx=-24, dy=-30, fs=0.9) + pins(["Tsiigehtchic"], dx=24, dy=-28, fs=0.9),
        lt="THE DEMPSTER WOULD NEED TWO"))

# ================================================================ 8 the gap is moving
add(P("8.0"), lambda st: CARD("The gap stays.", sub="But it isn't staying where it was.", tsize=120, bg="photo:peel_ice", at=(0.2, 0.3, rel(WT("8.0", "but it isn't"), st))))
add(P("8.1"), lambda st: FerryChart(t_dots=0.3, sweep=3.4, t_m1=rel(WT("8.1", "in the nineteen eighties"), st) + 1.2, t_m2=rel(WT("8.1", "over the last ten seasons"), st) + 0.8))
add(WT("8.1", "on the peel the last run"), lambda st: FerryChart(river="peel", t_dots=0.1, sweep=1.6, t_m1=rel(WT("8.1", "from about the twenty-fifth"), st), t_m2=rel(WT("8.1", "to the sixth of november"), st),
        m_labels=("1980s: about 25 Oct", "Last ten seasons: 6 Nov"), note=("Almost two weeks longer", rel(WT("8.1", "the ferries now run"), st)),
        title="THE PEEL FERRY'S LAST DAY, EVERY YEAR", sub="M.V. Abraham Francis, 1977–2026 · hollow dots: the extended seasons of 2013–2016"))
add(P("8.2"), lambda st: FerryChart(t_dots=-9, t_m1=0.0, t_m2=0.0, t_ice=0.5, t_i1=rel(WT("8.2", "in the first ten years"), st) + 1.5, t_i2=rel(WT("8.2", "lately"), st) + 0.3,
        title="THE FERRY'S LAST DAY, AND THE ICE CROSSING'S FIRST", sub="Mackenzie River, Dempster Highway km 144 · hollow marks: the extended seasons of 2013–2016"))
add(P("8.3"), lambda st: FerryChart(t_dots=-9, t_m1=0.0, t_m2=0.0, t_ice=-9, t_i1=0.0, t_i2=0.0, t_band=0.6,
        title="THE GAP HASN'T CLOSED. IT HAS SLID LATER.", sub="Mackenzie River, Dempster Highway km 144 · red: days with neither ferry nor ice crossing"))
add(WT("8.3", "the spring side"), lambda st: GapChart("spring", t_bars=-9, t_med=0.3))
add(P("8.4"), lambda st: PH("icecross", z=(1.0, 1.1), c0=(.5, .5), c1=(.55, .5), lt="JASON MacNEIL · REGIONAL SUPERINTENDENT · TO CBC, NOVEMBER 2025"))
add(WT("8.4", "our opening and closings", lead=0.6), lambda st: QUOTE("Our opening and closings are being pushed back farther and farther.", "Jason MacNeil", role="Regional superintendent, GNWT · to CBC, November 2025",
        size=72, bg="photo:icecross"))
add(P("8.5"), lambda st: CARD("Autumn 2026", kicker="Which brings us to this year", sub="The strongest El Niño on record (World Meteorological Organization)", tsize=150, bg="wide",
        at=(0.2, 0.5, rel(WT("8.5", "the strongest el nino"), st))))
add(WT("8.5", "environment canada says"), lambda st: CARD("“unusually early”", kicker="Environment Canada, on when the warmth reached the country", tsize=130, title_color=AMBER, bg="wide"))
add(P("8.6"), lambda st: FerryChart(t_dots=-9, t_2026=rel(WT("8.6", "until the seventh of november"), st)))
add(WT("8.6", "on the peel the abraham francis"), lambda st: STATS("2026: the ferries' last day", [("7 Nov", "Mackenzie · M.V. Louis Cardinal"), ("12 Nov", "Peel · M.V. Abraham Francis")],
        kicker="Government of the Northwest Territories dates", bg="photo:louis_cardinal", times=[0.2, 0.5],
        foot="The latest closings on record, leaving out the extended seasons of 2013–2016 · records from 1979 (Mackenzie) and 1977 (Peel)"))
add(P("8.7"), lambda st: StatusBoard(times=(rel(WT("8.7", "by the ninth of december"), st), rel(WT("8.7", "on the seventeenth"), st), rel(WT("8.8", "and on the twenty-first"), st)),
        t_freight=rel(WT("8.7", "enough for freight"), st)))
add(WT("8.8", "forty-four days", lead=0.4), lambda st: Map("nwt8", "light", z=(1.3, 1.42), c0=CROSS_C, c1=CROSS_C,
        layers=RIV8 + [H8] + LAB_8[2:] + pins(["Fort McPherson"], dx=-24, dy=-30, fs=0.9) + pins(["Tsiigehtchic"], dx=24, dy=-28, fs=0.9) +
               [{"kind": "mark", "ll": PEEL_X, "live": True, "color": "#1E9E78", "tcolor": "#1E7F5C", "text": "PEEL: 45,000 kg", "sub": "a loaded freight truck can cross", "dx": -66, "dy": -40,
                 "t": rel(WT("8.8", "could cross the first river"), st), "d": 0.5},
                {"kind": "mark", "ll": MACK_X, "live": True, "text": "MACKENZIE: 10,000 kg", "sub": "a loaded freight truck can't", "dx": 44, "dy": 44, "t": rel(WT("8.8", "but not the second"), st), "d": 0.5}],
        lt="21 DECEMBER 2026 · 44 DAYS AFTER THE MACKENZIE FERRY STOPPED"))
add(P("8.9"), lambda st: PH("peel_ferry", z=(1.1, 1.0), c0=(.6, .5), c1=(.5, .5), lt="THE PEEL RIVER FERRY (PHOTO: SEPTEMBER 2019)"))
add(WT("8.9", "on the first weekend"), lambda st: LIST("First weekend of July 2026", ["A cable broke on the Peel River ferry", "The vessel came loose from its landing; quickly recovered",
        "Officials: the river was too high to run it safely", "Travellers stranded on both sides for days"], kicker="CBC News · Yukon News", size=44, bg="photo:peel_ferry",
        times=[rel(WT("8.9", "a cable broke"), st), rel(WT("8.9", "and the vessel came loose"), st), rel(WT("8.9", "but officials said"), st), rel(WT("8.9", "and travellers were stranded"), st)]))
add(P("8.10"), lambda st: PH("eagle_plains", z=(1.0, 1.1), c0=(.5, .5), c1=(.5, .45), lt="EAGLE PLAINS HOTEL (PHOTO: JULY 2022)"))
add(WT("8.10", "a territorial official"), lambda st: QUOTE("There's not much we can do. It's just nature.", "Allan Hamilton", role="NWT Department of Infrastructure · to CBC, July 2026", size=84,
        bg="photo:eagle_plains", at=rel(WT("8.10", "there's not much we can do", lead=0.5), st)))
add(P("8.11"), lambda st: BIG("9 July", "the Peel ferry was back in service", kicker="2026", size=230, bg="photo:peel_ferry"))

# ================================================================ 9 the date and the rivers
add(P("9.0"), lambda st: Map("route", "light", z=(1.04, 1.0), c0=(.5, .52), c1=(.5, .5),
        layers=RIVR + LAB_R + [DEMP, ITH] + marks(size=0.8) + pins(["Dawson City"], dx=-26) + pins(["Inuvik"], dx=-26) + pins(["Tuktoyaktuk"], dx=26, big=True),
        lt="$299 MILLION TO REACH THE ARCTIC OCEAN BY ROAD"))
add(WT("9.0", "and it did"), lambda st: PH("tuk_ocean", z=(1.0, 1.1), c0=(.55, .5), c1=(.6, .55)))
add(P("9.1"), lambda st: Map("nwt8", "light", z=(1.2, 1.4), c0=CROSS_C, c1=CROSS_C,
        layers=RIV8 + [H8] + LAB_8[2:] + marks(text=True) + pins(["Fort McPherson"], dx=-24, dy=-30, fs=0.9) + pins(["Tsiigehtchic"], dx=24, dy=-28, fs=0.9),
        lt="THE ROAD TO THAT ROAD: TWO RIVERS, NO BRIDGES"))
add(WT("9.1", "by ferry"), lambda st: PH("mack_ferry2", z=(1.0, 1.08), c0=(.5, .5), c1=(.55, .45), lt="BY FERRY, WHEN THE WATER'S OPEN"))
add(WT("9.1", "by ice"), lambda st: PH("icecross", z=(1.0, 1.08), c0=(.5, .5), c1=(.5, .55), lt="BY ICE, WHEN IT'S FROZEN"))
add(WT("9.1", "and twice a year"), lambda st: CARD("Not at all.", kicker="Twice a year, for about a month", tsize=170, title_color=AMBER, bg="photo:peel_ice",
        at=(0.2, rel(WT("9.1", "not at all"), st), 9)))
add(P("9.2"), lambda st: LIST("Why the gap is still there", ["2003: a study found the bridges too expensive",
        "2013–2016: an experiment nearly eliminated the gap, then was dropped", "Now: the whole calendar is sliding later into the winter"],
        size=40, maxw=1580, bg="photo:mack_bluff", times=[0.3, rel(WT("9.2", "a four-year experiment"), st), rel(WT("9.2", "and now the whole calendar"), st)]))
def _final(st):
    c = Card(bg="photo:icecross")
    c.add(uid(), lambda: text_tile("Before you drive to the Arctic Ocean, check two things:", font(BOLD, 52), CREAM, maxw=1600), W/2, H/2 - 190, rel(WT("9.3", "check two things first"), st))
    c.add(uid(), lambda: text_tile("The date.", font(BLACK, 150), AMBER), W/2, H/2 - 20, rel(WT("9.3", "the date"), st))
    c.add(uid(), lambda: text_tile("And the rivers.", font(BLACK, 150), CREAM), W/2, H/2 + 160, rel(WT("9.3", "and the rivers"), st))
    return c
add(P("9.3"), _final)
add(P("9.4"), lambda st: PH("ith7", z=(1.0, 1.08), c0=(.5, .5), c1=(.5, .45), lt="WATCH NEXT: WHAT THIS WINTER IS DOING TO THE NORTH'S ICE ROADS"))
add(PARA["9.4"]["end"] + 0.4, lambda st: EndCard(1.2))

def build():
    SHOTS.sort(key=lambda x: x[0])
    out = []
    for i, (t, fn) in enumerate(SHOTS):
        end = SHOTS[i+1][0] if i+1 < len(SHOTS) else TOTAL
        v = fn(t); v._start = t; v._end = end
        out.append(v)
    return out

CHAPTERS = [(SECT[n]["start"], n, SECT[n]["title"]) for n in SECT]
