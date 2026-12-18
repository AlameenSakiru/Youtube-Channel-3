import json, re
from lib import *
from vis import *

TL = json.load(open(SP + "/timeline.json"))
PARA = {p["id"]: p for p in TL["paragraphs"]}
SECT = {s["n"]: s for s in TL["sections"]}
TOTAL = TL["total"]
def _n(w): return re.sub(r"[^a-z0-9']", "", w.lower().replace("\u2019", "'"))
def _toks(p): return [x for x in (_n(w) for w in re.split(r"[\s\-\u2013\u2014\u2026]+", p)) if x]
import difflib
from content import SECTIONS
ALIGN = {}
for s in range(1, 11):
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
MISSING = []
def PHX(key, fallback, alt=None, **kw):
    if key in PHOTO: return PH(key, **kw)
    if fallback in PHOTO:
        MISSING.append((key, "used " + fallback)); kw["lt"] = kw.pop("fallback_lt", None); return PH(fallback, **kw)
    kw.pop("fallback_lt", None)
    MISSING.append((key, fallback))
    if alt: return alt()
    return CARD(f"[photo missing: {key}]", lt=kw.get("lt"))
def rel(t_abs, st): return max(0.0, t_abs - st)

C = lambda name, place: mc(name, *PLACES[place])
HWY = {"kind": "roads", "group": "hwy"}
MVWR_STATUS = {"kind": "roads", "group": "mvwr", "status": True}
LEG_STATUS = [("line", HWY_C, "All-season highway"), ("dash", OPEN_C, "Winter road: open (5,000 kg max)"), ("dash", CLOSED_C, "Winter road: closed"),
              ("dot", CLOSED_C, "Ice crossing: closed")]
def pins(names, t=None, **kw):
    out = []
    for i, n in enumerate(names):
        L = {"kind": "pin", "place": n, **kw}
        if t is not None: L.update(t=t[i] if isinstance(t, (list, tuple)) else t, d=0.4)
        out.append(L)
    return out

# ================================================================ 1 a kayak in November
add(0.0, lambda st: PHX("gsl_summer", "lakesplane", z=(1.0, 1.10), c0=(.5, .55), c1=(.55, .5), lt="GREAT SLAVE LAKE · YELLOWKNIFE (IN SUMMER)"))
add(P("1.1"), lambda st: QUOTE("because we get snow, lots of snow.", "A Yellowknife resident who sets fishing nets, to CBC News", size=64, bg="photo:gsl_summer"))
add(P("1.2"), lambda st: QUOTE("it looks like spring down here.", "Same resident, November 2026", size=84, bg="photo:gsl_boats"))
add(P("1.3"), lambda st: Map("nwt", "light", z=(1.0, 1.35), c0=(.5, .5), c1=C("nwt", "Fort Simpson"),
        layers=pins(["Yellowknife"]) + pins(["Fort Simpson"], t=[1.2], big=True, fs=1.3, size=1.5), lt="FORT SIMPSON, NORTHWEST TERRITORIES"))
add(WT("1.3", "the average temperature for november"), lambda st: COMPARE(("−6.7°", "average, November 2026", "This year"),
        ("−14.5°", "normal (1991–2020 average)", "Normal"), title="Fort Simpson · November",
        foot="Data: Environment and Climate Change Canada", times=(0.3, rel(WT("1.3", "the normal is"), st)), bg="photo:fs_liard"))
add(P("1.4"), lambda st: NovChart(t_sweep=0.6, sweep=6.5, t_2026=rel(WT("1.4", "we found no warmer"), st)))
add(P("1.5"), lambda st: Map("pacific", "light", z=(1.0, 1.08), c0=(.55, .55), c1=(.6, .6),
        layers=[{"kind": "blob", "lon0": 170, "lon1": 278, "lat": 7, "t": 2.0, "d": 3.0, "text": "Warmer-than-usual water (illustration)"}],
        lt="THE PACIFIC OCEAN", credit="Map: True West Canada · coastline: GSHHG via Basemap · warm patch is an illustration, not data"))
add(WT("1.5", "and up north"), lambda st: PH("mackcross", z=(1.0, 1.1), c0=(.5, .5), c1=(.45, .5)))

# ================================================================ 2 a warm ocean, very far away
PAC_CREDIT = "Map: True West Canada · coastline: GSHHG via Basemap · illustration, not data"
add(P("2.0"), lambda st: Map("pacific", "light", z=(1.25, 1.35), c0=(.62, .66), c1=(.66, .66),
        layers=[{"kind": "label", "lat": 1.5, "lon": -100, "text": "EQUATOR", "size": 34, "color": "#8FA6B8"},
                {"kind": "blob", "lon0": 170, "lon1": 278, "lat": 7, "t": rel(WT("2.0", "warms up more than usual"), st), "d": 3.0}],
        lt="EL NIÑO", credit=PAC_CREDIT))
add(P("2.1"), lambda st: Map("pacific", "light", z=(1.0, 1.04), c0=(.5, .5), c1=(.52, .48),
        layers=[{"kind": "blob", "lon0": 170, "lon1": 278, "lat": 7, "text": "Warmer-than-usual water"},
                {"kind": "wave", "a": (40, 150), "b": (55, -100), "amp": 110, "waves": 1.5, "text": "Jet stream", "ti": 20,
                 "t": rel(WT("2.1", "it shifts the jet stream"), st), "d": 3.5}],
        credit=PAC_CREDIT))
add(P("2.2"), lambda st: Map("north", "light", z=(1.0, 1.06), c0=(.45, .5), c1=(.42, .5),
        layers=[{"kind": "label", "lat": 63.0, "lon": -135.5, "text": "YUKON", "font": BLACK, "size": 64, "color": AMBER, "stroke": 8,
                 "t": rel(WT("2.2", "the yukon normally"), st), "d": 0.5},
                {"kind": "label", "lat": 64.0, "lon": -119.0, "text": "NORTHWEST TERRITORIES", "font": BLACK, "size": 56, "color": NAVY, "stroke": 8,
                 "t": rel(WT("2.2", "the northwest territories"), st), "d": 0.5},
                {"kind": "label", "lat": 66.5, "lon": -96.0, "text": "NUNAVUT", "font": BLACK, "size": 56, "color": NAVY, "stroke": 8,
                 "t": rel(WT("2.2", "and even nunavut"), st), "d": 0.5}],
        lt="AN EL NIÑO WINTER: USUALLY MILDER, ESPECIALLY IN THE WEST"))
add(P("2.3"), lambda st: Map("pacific", "light", z=(1.1, 1.18), c0=(.6, .6), c1=(.63, .62),
        layers=[{"kind": "blob", "lon0": 170, "lon1": 278, "lat": 7}],
        lt="WMO: EL NIÑO DECLARED UNDERWAY, EARLY JUNE 2026", credit=PAC_CREDIT))
add(WT("2.3", "by december"), lambda st: QUOTE("the strongest El Niño since the start of modern datasets in 1950", "Celeste Saulo", role="Secretary-General, World Meteorological Organization", size=66, bg="lmap:pacific"))
add(WT("2.3", "and she added"), lambda st: QUOTE("we are running out of superlatives for this event.", "Celeste Saulo, WMO", size=70, bg="lmap:pacific"))
def _names(st):
    c = Card(bg="lmap:pacific")
    for i, (w, x) in enumerate((("“SUPER”", W/2 - 520), ("“GODZILLA”", W/2), ("“MEGA”", W/2 + 520))):
        tt = rel(WT("2.4", ["super", "godzilla", "even mega"][i]), st)
        c.add(uid(), (lambda w=w: text_tile(w, font(BLACK, 92), CREAM)), x, H/2 - 60, tt)
    c.add(uid(), lambda: text_tile("None of these are official categories", font(SEMI, 48), AMBER), W/2, H/2 + 110, rel(WT("2.4", "to be clear"), st))
    return c
add(P("2.4"), _names)
add(WT("2.4", "in the united states"), lambda st: CARD("VERY STRONG", kicker="Top category on NOAA's official scale", sub="This El Niño: very strong", tsize=150, title_color=AMBER, bg="lmap:pacific"))
add(P("2.5"), lambda st: BIG("+2.05 °C", "Global average, November 2026, above pre-industrial levels", kicker="Warmest November on record",
                             sub2="First month on record past 2 °C · figures reported by CBC News", size=200, bg="lmap:pacific"))
add(P("2.6"), lambda st: PH("aurora", z=(1.0, 1.1), c0=(.5, .5), c1=(.5, .45), lt="NORMALLY: EL NIÑO WARMTH REACHES THE NORTH IN LATE DECEMBER"))
def _eccc(st):
    c = Card(bg="photo:aurora")
    c.add(uid(), lambda: text_tile("ENVIRONMENT CANADA", font(SEMI, 34), TEAL, tracking=4), W/2, 250, 0.2)
    c.add(uid(), lambda: text_tile("“exceptional strength and early development”", font(BOLD, 58), CREAM, maxw=1600), W/2, 400, 0.4)
    c.add(uid(), lambda: text_tile("→ the warmth arrived “unusually early”", font(BLACK, 66), AMBER, maxw=1600), W/2, 560, rel(WT("2.6", "the warmth arrived"), st))
    c.add(uid(), lambda: text_tile("likely “a main cause of the extremely warm November”", font(SEMI, 48), CREAM, maxw=1600), W/2, 720,
          rel(WT("2.6", "its scientists think"), st))
    return c
add(WT("2.6", "this year environment canada says"), _eccc)

# ================================================================ 3 the numbers up North
add(P("3.0"), lambda st: Map("north", "light", z=(1.0, 1.12), c0=(.45, .5), c1=(.38, .48),
        layers=pins(["Fort Simpson"], t=[2.5], big=True, fs=1.3, size=1.5, dx=-26) + pins(["Yellowknife", "Dawson City"], t=[3.0, 3.5], big=True, fs=1.3, size=1.5),
        lt="ENVIRONMENT CANADA DAILY RECORDS, THREE TOWNS"))
add(P("3.1"), lambda st: Towns([0.5, rel(P("3.2"), st), rel(P("3.3"), st)]))
add(P("3.4"), lambda st: Map("north", "light", z=(1.5, 1.6), c0=mc("north", 62.5, -124.0), c1=mc("north", 62.5, -123.0),
        layers=pins(["Mayo", "Faro"], t=[rel(WT("3.4", "mayo"), st), rel(WT("3.4", "faro"), st)], big=True, fs=1.2, size=1.4) +
               pins(["Fort Smith"], t=[rel(WT("3.4", "fort smith"), st)], big=True, fs=1.2, size=1.4) +
               pins(["Dawson City", "Yellowknife"], color="#8FA6B8") + pins(["Fort Simpson"], color="#8FA6B8", dx=-26),
        lt="RECORD-WARM NOVEMBERS: MAYO, FARO, FORT SMITH"))
add(P("3.5"), lambda st: NovChart(t_sweep=0.0, sweep=0.01, t_2026=0.0, t_1997=rel(WT("3.5", "than in nineteen ninety-seven"), st)))
add(P("3.6"), lambda st: PHX("yk_bay_march", "icelake", z=(1.0, 1.1), c0=(.5, .55), c1=(.5, .5), lt="WINTER HASN'T BEEN CANCELLED"))
add(WT("3.6", "snow is still"), lambda st: STATS("Snow on the ground, 15 December", [("23 cm", "Yellowknife"), ("26 cm", "Fort Simpson")],
        kicker="Environment Canada daily records", foot=None, times=[0.5, 1.0], bg="photo:yk_bay_march"))
add(WT("3.6", "and in mid-december"), lambda st: BIG("−13° to −21°", "Yellowknife's daily average, 11–15 December", kicker="The cold came back",
                                                       sub2="Environment Canada daily records", size=170, bg="photo:yk_bay_march"))
add(P("3.7"), lambda st: PH("endroad", z=(1.0, 1.1), c0=(.5, .5), c1=(.55, .5), lt="UP NORTH, TIMING IS EVERYTHING"))
add(WT("3.7", "because a big part"), lambda st: PH("dempster", z=(1.0, 1.12), c0=(.5, .5), c1=(.55, .48), lt="WINTER AS INFRASTRUCTURE"))

# ================================================================ 4 a country built on frozen water
NWT_PINS = ["Yellowknife", "Hay River", "Fort Simpson", "Fort Providence"]
add(P("4.0"), lambda st: Map("nwt", "light", z=(1.0, 1.0), c0=(.5, .5), c1=(.5, .5),
        layers=[{**HWY, "t": 0.6, "d": 4.0}] + pins(NWT_PINS) + pins(["Wrigley"], t=[rel(WT("4.0", "just stop"), st)], big=True, size=1.5, fs=1.3),
        lt="ALL-SEASON HIGHWAYS, NORTHWEST TERRITORIES"))
add(P("4.1"), lambda st: PH("mack_hwy", z=(1.0, 1.1), c0=(.5, .55), c1=(.55, .5), lt="THE MACKENZIE HIGHWAY (NWT HIGHWAY 1)"))
add(WT("4.1", "ends at a small"), lambda st: Map("nwt", "light", z=(1.0, 1.45), c0=(.5, .5), c1=(.38, .38),
        layers=[HWY] + pins(NWT_PINS) + pins(["Wrigley"], big=True, size=1.5, fs=1.3) +
               pins(["Tulita", "Norman Wells", "Fort Good Hope"], t=[rel(WT("4.1", "tulita"), st), rel(WT("4.1", "norman wells"), st),
                                                                    rel(WT("4.1", "fort good hope"), st)], fs=1.2),
        lt="HIGHWAY 1 ENDS AT WRIGLEY"))
add(P("4.2"), lambda st: Map("sahtu", "light", z=(1.0, 1.05), c0=(.5, .5), c1=(.5, .48),
        layers=[HWY, {"kind": "roads", "group": "mvwr", "color": AMBER, "t": 0.5, "d": 5.0}] + pins(["Wrigley", "Tulita", "Norman Wells", "Délı̨nę"]),
        lt="THE MACKENZIE VALLEY WINTER ROAD"))
add(WT("4.2", "where it meets a river"), lambda st: PH("mackcross", z=(1.05, 1.15), c0=(.5, .5), c1=(.5, .45), lt="AN ICE CROSSING ON THE MACKENZIE (TSIIGEHTCHIC)"))
add(P("4.3"), lambda st: PH("pad_road", z=(1.0, 1.1), c0=(.5, .5), c1=(.45, .5), lt="A WINTER ROAD"))
add(WT("4.3", "deliver bulk fuel", lead=0.8), lambda st: LIST("What the winter road carries", [
        "Bulk fuel for four communities, January to April",
        "Shopping trips to Yellowknife and Hay River",
        "Students driving home for Christmas"], kicker="A lifeline", size=46, bg="photo:nwtice",
        times=[rel(WT("4.3", "deliver bulk fuel"), st), rel(WT("4.3", "residents drive out"), st), rel(WT("4.3", "students who study"), st)]))
add(P("4.4"), lambda st: PHX("fs_mack", "delta", z=(1.0, 1.1), c0=(.45, .5), c1=(.55, .5), lt="2024: THE MACKENZIE RAN SO LOW, SUMMER BARGES TO THE SAHTU WERE CANCELLED"))
add(WT("4.4", "according to cbc"), lambda st: STATS("Winter road resupply, early 2025", [("9.6M L", "of fuel"), ("231", "fuel trucks"), ("8", "communities")],
        kicker="GNWT figures via CBC", times=[rel(WT("4.4", "nine point six million"), st), rel(WT("4.4", "two hundred and thirty-one"), st),
                                              rel(WT("4.4", "eight communities"), st)], bg="photo:truckpark"))
add(WT("4.4", "the department said"), lambda st: BIG("4×", "the usual amount of fuel up the Mackenzie Valley winter road", kicker="More than",
                                                      sub2="2024–25 season · GNWT via CBC", size=260, bg="photo:truckpark"))
add(P("4.5"), lambda st: PH("truck", z=(1.0, 1.12), c0=(.5, .5), c1=(.5, .45)))
add(P("4.6", lead=0.4), lambda st: PH("westarm", z=(1.0, 1.12), c0=(.5, .5), c1=(.5, .55), lt="SO WHAT HAPPENS WHEN THE FREEZE COMES LATE?"))

# ================================================================ 5 December, crossing by crossing
add(P("5.0"), lambda st: Map("nwt", "light", z=(1.2, 2.2), c0=mc("nwt", 62.0, -121.6), c1=mc("nwt", 61.8, -121.3),
        layers=[HWY] + pins(["Fort Simpson"], big=True, fs=1.1) +
               [{"kind": "crossing", "name": "Liard", "state": "open", "text": "Liard River ice crossing", "dx": -40, "dy": 30, "fs": 0.9,
                 "t": rel(WT("5.0", "ice crossing"), st), "d": 0.5}],
        lt="LIARD RIVER ICE CROSSING · USUALLY OPENS AROUND 4 DEC (CBC)"))
add(WT("5.0", "cbc reports"), lambda st: PHX("fs_liard", "dempster", z=(1.0, 1.1), c0=(.5, .5), c1=(.55, .5), lt="THE LIARD RIVER AT FORT SIMPSON"))
add(P("5.1"), lambda st: LiardChart(t_bars=rel(WT("5.1", "we checked"), st), t_2026=0.4, t_hl=rel(WT("5.1", "only two opened later"), st)))
add(P("5.2"), lambda st: PHX("norman_wells", "delta", z=(1.0, 1.1), c0=(.5, .5), c1=(.5, .45), lt="NORMAN WELLS, SAHTU REGION"))
add(WT("5.2", "between wrigley"), lambda st: Map("sahtu", "light", z=(1.0, 1.06), c0=(.5, .5), c1=(.48, .45),
        layers=[HWY, {"kind": "roads", "group": "mvwr", "color": AMBER}] + pins(["Wrigley", "Tulita", "Norman Wells", "Délı̨nę"]) +
               pins(["Fort Good Hope"], dx=-26) ,
        lt="WRIGLEY TO FORT GOOD HOPE · USUALLY OPENS 16–21 DEC (CBC)"))
add(WT("5.2", "currently we are"), lambda st: QUOTE("Currently, we are already behind the average opening dates.", "Henry Thompson",
        role="Regional highways manager, GNWT, to CBC · “no start this delayed in five to ten years”", size=66, bg="photo:norman_wells"))
def _swing(st):
    c = Card(bg="lmap:sahtu")
    c.add(uid(), lambda: text_tile("THE SWINGS", font(SEMI, 36), TEAL, tracking=4), W/2, 280, 0.2)
    for i, (txt, x, ph) in enumerate((("−18°", W/2 - 480, "minus eighteen"), ("−6°", W/2, "to minus six"), ("−18°", W/2 + 480, "and back"))):
        c.add(uid(), (lambda txt=txt, i=i: text_tile(txt, font(BLACK, 170), AMBER if i == 1 else CREAM)), x, H/2 - 20, rel(WT("5.3", ph), st))
    c.add(uid(), lambda: text_tile("→", font(BLACK, 110), "#4A6A88"), W/2 - 240, H/2 - 20, rel(WT("5.3", "to minus six"), st))
    c.add(uid(), lambda: text_tile("→", font(BLACK, 110), "#4A6A88"), W/2 + 240, H/2 - 20, rel(WT("5.3", "and back"), st))
    c.add(uid(), lambda: text_tile("within days · Henry Thompson, GNWT, to CBC", font(SEMI, 44), CREAM), W/2, H/2 + 170, rel(WT("5.3", "within days"), st))
    c.add(uid(), lambda: text_tile("Swings like that make it impossible to predict when the road will open", font(BOLD, 44), AMBER, maxw=1500), W/2, H/2 + 280,
          rel(WT("5.3", "swings like that"), st))
    return c
add(P("5.3"), _swing)
add(P("5.4"), lambda st: Map("sahtu", "light", z=(1.0, 1.06), c0=(.5, .55), c1=(.5, .5),
        layers=[HWY, MVWR_STATUS] + pins(["Wrigley", "Tulita", "Norman Wells", "Délı̨nę"]) +
               [{"kind": "crossing", "name": "Tulita", "state": "closed", "size": 0.9}],
        legend=(LEG_STATUS, 0.5), lt="16 DEC: WRIGLEY–TULITA OPENS, 2 DAYS BEHIND ITS 5-YEAR AVERAGE"))
add(WT("5.4", "but it opened to light"), lambda st: PH("auroratrucks", z=(1.0, 1.1), c0=(.5, .55), c1=(.5, .5), lt="LIMIT ON THE OPEN STRETCH: 5,000 KG · NOT ENOUGH FOR A FUEL TRUCK"))
add(WT("5.4", "and it doesn't connect"), lambda st: Map("nwt", "light", z=(1.5, 1.7), c0=mc("nwt", 62.6, -122.6), c1=mc("nwt", 62.5, -122.5),
        layers=[HWY, MVWR_STATUS] + pins(["Fort Simpson", "Wrigley"], fs=1.0) +
               [{"kind": "crossing", "name": "N'Dulee", "state": "closed", "text": "N'Dulee ice crossing", "sub": "usually opens ~13 Dec · closed on 17 Dec",
                 "dx": 40, "fs": 1.0, "t": rel(WT("5.4", "the ice crossing over"), st), "d": 0.5},
                {"kind": "crossing", "name": "Liard", "state": "open", "size": 0.8}],
        legend=(LEG_STATUS[:2] + [("dot", OPEN_C, "Ice crossing: open"), ("dot", CLOSED_C, "Ice crossing: closed")], 0.4),
        lt="THE GAP: NO LINK TO THE SOUTH YET"))
add(WT("5.4", "and the department told"), lambda st: Map("sahtu", "light", z=(1.5, 1.75), c0=mc("sahtu", 64.95, -125.0), c1=mc("sahtu", 64.95, -124.8),
        layers=[HWY, MVWR_STATUS] + pins(["Tulita", "Délı̨nę", "Norman Wells"]) +
               [{"kind": "crossing", "name": "Tulita", "state": "closed", "text": "Tulita crossing", "dx": -40, "dy": 40, "sub": None}],
        legend=(LEG_STATUS, 0.3), lt="TULITA & DÉLĮNĘ CROSSINGS: WORK NOT STARTED (GNWT, VIA CBC)"))
add(P("5.5"), lambda st: Map("sahtu", "light", z=(1.6, 1.8), c0=C("sahtu", "Tulita"), c1=C("sahtu", "Tulita"),
        layers=[MVWR_STATUS] + pins(["Tulita"], big=True, fs=1.0, size=1.3) + pins(["Délı̨nę", "Norman Wells"]) +
               [{"kind": "label", "lat": 64.72, "lon": -125.2, "text": "Open water on the Mackenzie & Great Bear rivers", "font": BOLD, "size": 40,
                 "color": NAVY, "stroke": 8, "t": rel(WT("5.5", "still open water"), st), "d": 0.5}],
        lt="TULITA · GORDON YAKELEYA, RESIDENT, TO CBC"))
add(WT("5.5", "buying food"), lambda st: QUOTE("Buying food in Tulita is more expensive. I don't know what we're going to do. It's going to be quite late.",
                                               "Gordon Yakeleya, Tulita resident, to CBC", size=58, bg="lmap:sahtu"))
add(P("5.6"), lambda st: LIST("If the winter road season is too short", ["Missed fuel deliveries move to the summer barge season",
                                                                              "Flying fuel in: only a last resort"], kicker="GNWT", bg="photo:fs_mack",
                              times=[rel(WT("5.6", "missed deliveries"), st), rel(WT("5.6", "and flying fuel"), st)]))
add(P("5.7"), lambda st: CARD("Snare & Bluefish hydro: “The water levels there are low”", kicker="Northwest Territories Power Corporation, to CBC",
                              sub="They supply much of the North Slave region, north of Yellowknife", tsize=74, maxw=1600, bg="photo:dettah"))
add(WT("5.7", "with lower water"), lambda st: QUOTE("With lower water levels, it means we can't generate as much electricity using hydro and the backup source is diesel, which obviously is more expensive.",
                                                     "NWT Power Corporation spokesperson, to CBC", size=54, bg="photo:dettah"))
add(P("5.8"), lambda st: Snow("calm", lt="THE HIDDEN PART: WATER IN THE SNOW"))
add(WT("5.8", "as of early december"), lambda st: CARD("“well below normal”", kicker="Water in the snowpack · early December",
                                                       sub="Most of the Mackenzie River basin · GNWT water bulletin, via CBC", tsize=110, title_color=AMBER, maxw=1600, bg="photo:yk_bay_march"))
add(WT("5.8", "in tulita yakeleya"), lambda st: COMPARE(("~15 cm", "snow in Tulita now", "This year"), ("30+ cm", "usually", "Normally"),
                                                        title="Snow in Tulita", foot="Gordon Yakeleya, to CBC", times=(0.3, 1.6), bg="lmap:sahtu"))
add(P("5.9"), lambda st: PHX("fs_mack", "delta", z=(1.0, 1.1), c0=(.5, .5), c1=(.48, .52), lt="LOWER RIVERS IN SPRING AND SUMMER?"))
add(P("5.10"), lambda st: Map("west", "light", z=(1.6, 1.75), c0=mc("west", 60.2, -109.0), c1=mc("west", 60.2, -109.0),
        layers=pins(["Fort Smith"], big=True, size=1.4, fs=1.1, sub="Slave River: still open water (Nov)", subc=CLOSED_C) + pins(["Hay River"]),
        lt="FORT SMITH · RICHARD MERCREDI, TRAPPER, TO CBC"))
add(WT("5.10", "he's been trapping"), lambda st: PHX("slaveview", "trail", z=(1.0, 1.1), c0=(.5, .5), c1=(.52, .48)))

# ================================================================ 6 we've been here before
add(P("6.0"), lambda st: PHX("gsl_across", "houseboats_ice", z=(1.0, 1.1), c0=(.5, .5), c1=(.55, .5), lt="THE LAST STRONG EL NIÑO: WINTER 2023–24"))
add(P("6.1"), lambda st: Map("north", "light", z=(1.3, 1.5), c0=C("north", "Dawson City"), c1=C("north", "Dawson City"),
        layers=pins(["Dawson City"], big=True, fs=1.1, size=1.4, sub="and West Dawson, across the river", subc=CLOSED_C) + pins(["Whitehorse"]),
        lt="DAWSON CITY, YUKON"))
add(WT("6.1", "in winter"), lambda st: PHX("dawson_river", "trail", z=(1.0, 1.1), c0=(.5, .5), c1=(.55, .5), lt="THE YUKON RIVER AT DAWSON"))
add(P("6.2"), lambda st: CARD("No ice bridge", kicker="West Dawson · winter 2023–24", sub="Open water stayed where the bridge should go", tsize=130, bg="photo:dawson_river"))
add(WT("6.2", "the territory's highways"), lambda st: QUOTE("…and we just didn't get it this year.", "Yukon highways director, to CBC",
        role="Crews need about ten days of ice coverage at the site just to begin", size=72, bg="photo:dawson_river"))
add(P("6.3"), lambda st: BIG("~10 days", "of food left, one West Dawson resident told CBC", kicker="November 2023",
                             sub2="Some people walked across the river ice on an unofficial trail", size=210, bg="photo:dawson_rivers"))
add(WT("6.3", "and some people"), lambda st: PHX("dawson_rivers", "dawson_river", z=(1.0, 1.1), c0=(.5, .5), c1=(.55, .5), lt="THE YUKON RIVER AT DAWSON CITY"))
add(P("6.4"), lambda st: PHX("houseboats_ice", "icelake", z=(1.0, 1.1), c0=(.45, .5), c1=(.55, .5), lt="YELLOWKNIFE BAY, NEAR THE DETTAH ICE ROAD"))
add(WT("6.4", "on january second"), lambda st: COMPARE(("18–25 cm", "ice measured, 2 Jan 2024", "Measured"), ("~33 cm", "needed to start building", "Needed"),
                                                       title="Dettah ice road", foot="Source: CBC", times=(0.3, rel(WT("6.4", "well short"), st)), bg="photo:houseboats_ice"))
add(WT("6.4", "then a deep cold"), lambda st: BIG("25 Jan", "construction finally began (2024)", kicker="Dettah ice road: latest opening on record",
                                                  sub2="Cold snap: ice-measuring instruments stopped working properly below −35 °C · CBC", size=210, bg="photo:yk_bay_march"))
add(P("6.5"), lambda st: PH("stroll", z=(1.0, 1.1), c0=(.5, .6), c1=(.5, .5), lt="WE CHECKED 31 WINTERS OF GNWT OPENING DATES"))
add(P("6.6"), lambda st: PH("sst9798", mode="fit", z=(1.0, 1.04), lt="THE SUPER EL NIÑO OF 1997–98"))
add(WT("6.6", "the mackenzie valley roads"), lambda st: Map("nwt", "light", z=(1.0, 1.3), c0=(.5, .5), c1=(.42, .4),
        layers=[HWY, {"kind": "roads", "group": "mvwr", "color": AMBER, "t": 0.3, "d": 2.5}] + pins(["Wrigley", "Tulita", "Norman Wells", "Fort Good Hope"]),
        lt="1997–98: MACKENZIE VALLEY ROADS OPENED 3–7 WEEKS LATER THAN USUAL"))
add(WT("6.6", "in twenty twenty-three"), lambda st: LIST("2023–24: latest openings in 31 years", ["Dettah ice road", "Liard River crossing",
        "Diamond-mine ice road (Tibbitt to Contwoyto)"], kicker="Mackenzie roads were on time, but…", bg="photo:houseboats_ice",
        times=[rel(WT("6.6", "the dettah ice road"), st), rel(WT("6.6", "the liard crossing"), st), rel(WT("6.6", "the diamond-mine"), st)]))
add(P("6.7"), lambda st: CARD("Every strong El Niño delayed some roads.", sub="Just never quite the same ones.", tsize=84, maxw=1780, bg="photo:mackcross"))
add(P("6.8"), lambda st: Map("sahtu", "light", z=(1.3, 1.45), c0=mc("sahtu", 64.95, -125.4), c1=mc("sahtu", 64.95, -125.2),
        layers=[HWY, {"kind": "roads", "group": "mvwr", "color": AMBER}] + pins(["Tulita", "Norman Wells"], big=True, fs=1.1, size=1.3) +
               [{"kind": "label", "lat": 64.62, "lon": -125.3, "text": "Its 5 latest openings: all 5 in El Niño winters", "font": BLACK, "size": 46,
                 "color": NAVY, "stroke": 8, "t": rel(WT("6.8", "all five came"), st), "d": 0.5}],
        lt="TULITA–NORMAN WELLS WINTER ROAD · McGILL STUDY (2010), EARLY 1980s–2007"))
add(P("6.9"), lambda st: COMPARE(("5 of 5", "latest openings in El Niño winters", "Latest"), ("3 of 5", "earliest openings in El Niño winters too", "Earliest"),
                                  title="The honest part", foot="Only ~25 years of data: too small a sample to prove much, the researchers said",
                                  times=(0.3, 0.8), bg="lmap:sahtu"))
add(WT("6.9", "doesn't decide the outcome"), lambda st: CARD("El Niño doesn't decide the outcome.", sub="It loads the dice.", tsize=84, maxw=1500,
                                                     at=(0.2, 0.3, rel(WT("6.9", "it loads the dice"), st)), bg="photo:mackd"))
add(P("6.10"), lambda st: BIG("0 days", "with an average temperature below −30 °C in Norman Wells", kicker="1 November to mid-December 1997",
                              sub2="McGill study, 2010", size=230, bg="photo:norman_wells"))
add(WT("6.10", "the researchers also found"), lambda st: Map("pacific", "light", z=(1.0, 1.06), c0=(.5, .45), c1=(.5, .42),
        layers=[{"kind": "arrow", "a": (21.0, -157.0), "b": (60.0, -126.0), "bend": -0.25, "color": AMBER, "w": 16,
                 "text": "“Pineapple express”: warm, wet air", "tdx": 40, "t": 0.8, "d": 2.5},
                {"kind": "label", "lat": 17.0, "lon": -157.0, "text": "near Hawaii", "font": SEMI, "size": 40, "color": CREAM}],
        credit=PAC_CREDIT))
add(P("6.11"), lambda st: Snow("storm", lt="WARM AIR · WILD SWINGS · ICE THAT WON'T SETTLE"))

# ================================================================ 7 beyond the North: the West
add(P("7.0"), lambda st: Map("west", "light", z=(1.0, 1.05), c0=(.5, .55), c1=(.52, .58),
        layers=pins(["Edmonton", "Calgary", "Lethbridge", "Vancouver", "Whitehorse", "Yellowknife"]) +
               [{"kind": "label", "lat": 56.0, "lon": -121.0, "text": "Outlook: warmer than normal", "font": BLACK, "size": 76, "color": CLOSED_C, "stroke": 10,
                 "t": rel(WT("7.0", "warmer than normal"), st), "d": 0.6}],
        lt="ENVIRONMENT CANADA WINTER OUTLOOK"))
add(P("7.1"), lambda st: BIG("40–60%", "less precipitation than normal, January to March", kicker="Alberta forecast", size=220, bg="photo:iss_alberta"))
add(WT("7.1", "by spring"), lambda st: BIG("~90%", "below normal, in places: water in the snowpack near the mountains, by spring", kicker="Could be", size=220, bg="photo:iss_alberta"))
ALTA = lambda: Map("west", "light", z=(1.6, 1.8), c0=C("west", "Calgary"), c1=C("west", "Calgary"), layers=pins(["Edmonton", "Calgary", "Lethbridge"], big=True), lt="ALBERTA")
BCC = lambda: Map("west", "light", z=(1.6, 1.8), c0=C("west", "Vancouver"), c1=C("west", "Vancouver"), layers=pins(["Vancouver"], big=True), lt="B.C.'S SOUTH COAST: WETTER, BUT WARMER")
add(P("7.2"), lambda st: PHX("lethbridge_feb", "iss_alberta", alt=ALTA, z=(1.0, 1.1), c0=(.5, .5), c1=(.5, .45), lt="ALBERTA"))
add(WT("7.2", "nobody's ever"), lambda st: QUOTE("Nobody's ever lost a crop in December.", "An Alberta irrigation leader, to CBC", size=80, bg="photo:lethbridge_feb"))
add(P("7.3"), lambda st: PHX("vancouver_coast", "grouse_view", alt=BCC, z=(1.0, 1.1), c0=(.5, .5), c1=(.55, .5), lt="B.C.'S SOUTH COAST: WETTER, BUT WARMER"))
add(WT("7.3", "that means"), lambda st: PHX("grouse_view", "vancouver_coast", alt=BCC, z=(1.0, 1.1), c0=(.5, .5), c1=(.48, .5), lt="LESS RELIABLE SNOWPACK"))
add(P("7.4"), lambda st: LIST("A winter short on snow can mean…", ["Spring drought", "An earlier start to wildfire season"],
                              kicker="David Phillips, Environment Canada", size=56, bg="photo:smoke_nwt",
                              times=[rel(WT("7.4", "spring drought"), st), rel(WT("7.4", "and an earlier"), st)]))

# ================================================================ 8 the slow push underneath
add(P("8.0"), lambda st: Map("pacific", "light", z=(1.18, 1.06), c0=(.63, .62), c1=(.6, .58),
        layers=[{"kind": "blob", "lon0": 170, "lon1": 278, "lat": 7}],
        lt="WMO: PEAKING AROUND NOW, FADING THROUGH SPRING 2027", credit=PAC_CREDIT))
add(WT("8.0", "often a la"), lambda st: CARD("Often, a La Niña follows", sub="which tends to swing things the other way", tsize=100, bg="lmap:pacific"))
add(P("8.1"), lambda st: BIG("up to 4×", "the global average: climate impacts being seen in the North", kicker="GNWT climate official, to CBC", size=220, bg="photo:inuvik"))
add(WT("8.1", "in the yukon"), lambda st: BIG("+6 °C", "rise in the Yukon's average winter temperatures since the mid-1900s",
                                              kicker="Bill Merryfield, Environment Canada", size=230, bg="photo:dawson_rivers"))
add(P("8.2"), lambda st: CARD("Is climate change making strong El\u00a0Niños more common?", kicker="Scientists are careful here",
                              sub="Still unclear · Canada's own climate report: low confidence", tsize=80, maxw=1500, bg="lmap:north"))
add(WT("8.2", "lands on top"), lambda st: BIG("“double whammy”", "each El Niño now lands on top of a warmer baseline", kicker="David Phillips, Environment Canada",
                                                  size=150, bg="lmap:north"))
add(P("8.3"), lambda st: PH("mackd", z=(1.0, 1.1), c0=(.5, .5), c1=(.5, .46), lt="A PREVIEW?"))
add(WT("8.3", "the territorial government has"), lambda st: PH("mbice", z=(1.0, 1.1), c0=(.5, .5), c1=(.5, .45),
        lt="GNWT: A WARMER-THAN-NORMAL WINTER COULD SHORTEN THE ROAD SEASON"))
add(P("8.4"), lambda st: Map("nwt", "light", z=(1.0, 1.3), c0=(.5, .5), c1=(.42, .4),
        layers=[HWY, {"kind": "roads", "group": "mvwr", "color": AMBER}] + pins(["Wrigley", "Tulita", "Norman Wells", "Fort Good Hope", "Fort Simpson"]) +
               [{"kind": "label", "lat": 64.0, "lon": -127.6, "text": "Wanted: an all-weather road", "font": BOLD, "size": 50, "color": NAVY, "stroke": 8,
                 "t": 0.8, "d": 0.6}],
        lt="THE SAHTU REGION"))
add(WT("8.4", "ottawa has"), lambda st: BIG("$3.1 billion", "committed by Ottawa to the Mackenzie Valley Highway", kicker="Federal commitment",
                                            sub2="Still years away", size=190, bg="photo:mack_hwy"))

# ================================================================ 9 what to watch
add(P("9.0"), lambda st: PHX("yk_bay_march", "icelake", z=(1.08, 1.0), c0=(.5, .5), c1=(.5, .55), lt="LAST WINTER: ONE OF THE COLDEST THIS CENTURY IN THE NWT"))
add(WT("9.0", "once the freeze"), lambda st: PH("nwtice", z=(1.0, 1.12), c0=(.5, .5), c1=(.55, .48), lt="FLOODING THE ICE TO THICKEN IT FASTER"))
add(P("9.1"), lambda st: LIST("What to watch", [
        "N'Dulee crossing opens: the road joins the highway",
        "Weight limit goes up: heavy trucks can roll",
        "Tulita and Délı̨nę crossings get built",
        "Fuel trucks get their full Jan–Apr window"], kicker="This winter", size=46, bg="photo:mackcross",
        times=[rel(WT("9.1", "the day the crossing"), st), rel(WT("9.1", "the day the weight"), st), rel(WT("9.1", "whether the tulita"), st),
               rel(WT("9.1", "and whether the fuel"), st)]))

# ================================================================ 10 winter is late
add(P("10.0"), lambda st: PHX("gsl_boats", "gsl_summer", z=(1.0, 1.1), c0=(.5, .5), c1=(.55, .5), lt="OPEN WATER, YELLOWKNIFE BAY (IN SUMMER)"))
add(WT("10.0", "it's a road"), lambda st: Map("sahtu", "light", z=(1.0, 1.08), c0=(.5, .5), c1=(.5, .48),
        layers=[HWY, MVWR_STATUS] + pins(["Wrigley", "Tulita", "Norman Wells", "Délı̨nę"]) + [{"kind": "crossing", "name": "Tulita", "state": "closed", "size": 0.9}],
        legend=(LEG_STATUS, 0.3)))
add(WT("10.0", "a family"), lambda st: PHX("late_april", "houseboats_ice", z=(1.0, 1.08), c0=(.5, .5), c1=(.45, .5)))
def _final(st):
    c = Card(bg="photo:late_april")
    c.add(uid(), lambda: text_tile("Winter isn't cancelled.", font(BLACK, 96), CREAM), W/2, H/2 - 150, 0.2)
    c.add(uid(), lambda: text_tile("It's late.", font(BLACK, 120), AMBER), W/2, H/2, rel(WT("10.1", "it's late"), st))
    c.add(uid(), lambda: text_tile("And in the North, late has a cost.", font(BOLD, 64), CREAM), W/2, H/2 + 160, rel(WT("10.1", "and in the north"), st))
    return c
add(P("10.1", lead=0.6), _final)
add(P("10.2"), lambda st: PHX("truckpark", "truck", z=(1.0, 1.12), c0=(.5, .5), c1=(.45, .5), lt="WATCH NEXT: THE ICE ROAD THAT WON'T OPEN THIS WINTER"))
add(WT("10.2", "it isn't opening"), lambda st: EndCard(1.5))

def build():
    SHOTS.sort(key=lambda x: x[0])
    out = []
    for i, (t, fn) in enumerate(SHOTS):
        end = SHOTS[i+1][0] if i+1 < len(SHOTS) else TOTAL
        v = fn(t); v._start = t; v._end = end
        out.append(v)
    return out

CHAPTERS = [(SECT[n]["start"], n, SECT[n]["title"]) for n in SECT]
