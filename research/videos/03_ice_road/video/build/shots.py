import json, re
from lib import *
from vis import *

TL = json.load(open(SP + "/timeline.json"))
PARA = {p["id"]: p for p in TL["paragraphs"]}
SECT = {s["n"]: s for s in TL["sections"]}
TOTAL = TL["total"]
def _n(w): return re.sub(r"[^a-z0-9']", "", w.lower().replace("\u2019", "'"))
def _toks(p): return [x for x in (_n(w) for w in re.split(r"[\s\-\u2013\u2014]+", p)) if x]
import sys, difflib
sys.path.insert(0, SP.rsplit("/vid", 1)[0] + "/template")
from content import SECTIONS
ALIGN = {}
for s in range(1, 12):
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
    # nothing in the phrase matched: interpolate from neighbours
    lo = max([k for k in m if k < i], default=None); hi = min([k for k in m if k > i], default=None)
    return ws[m[lo]][2] if lo is not None else ws[m[hi]][1]

SHOTS = []
def add(t, fn): SHOTS.append((round(t, 3), fn))

# ================================================================ 1 cold open
add(0.0, lambda st: Map("north", "light", z=(1.0, 2.6), c0=(.5, .5), c1=(.405, .43),
        layers=[{"kind": "pin", "place": "Yellowknife", "big": True, "fs": 1.6, "size": 1.6, "t": 1.0, "d": 0.6}],
        lt="NORTHWEST TERRITORIES · CANADA"))
add(P("1.1"), lambda st: PH("nwtice", z=(1.0, 1.12), c0=(.45, .5), c1=(.55, .5)))
add(WT("1.1", "and for a few weeks"), lambda st: Map("region", "light", z=(1.0, 1.08), c0=(.55, .58), c1=(.55, .52),
        layers=[{"kind": "pin", "place": "Yellowknife"}, {"kind": "route", "t": 0.3, "d": 5.0, "upto": 0.7},
                {"kind": "pin", "place": "Diavik", "text": "Diamond mines", "t": 4.5, "d": 0.4}],
        lt="~400 KM OF ICE ROAD", note="road route approximate"))
add(P("1.2"), lambda st: CARD("ICE ROAD TRUCKERS", kicker="On TV in 2007", sub="Season 1 was filmed on this road", tsize=120))
add(P("1.3"), lambda st: PH("icelake", z=(1.0, 1.12), c0=(.5, .55), c1=(.5, .45), lt="WINTER 2026–27"))
add(WT("1.3", "for the first time since"), lambda st: BIG("1982", "First winter without the road since it was built", kicker="For the first time since", sub2="Source: CBC News"))
add(P("1.4"), lambda st: PH("run", z=(1.05, 1.15), c0=(.5, .55), c1=(.45, .5)))
add(WT("1.4", "a herd of caribou"), lambda st: BIG("−99%", "A caribou herd that has lost 99% of its numbers", kicker="Bathurst caribou herd"))
add(P("1.5"), lambda st: CARD("THE ICE ROAD THAT WON'T OPEN", kicker="True West Canada", tsize=118, sub="Why it's closing · who loses · what happens when it goes quiet"))

# ================================================================ 2 the road from the TV show
add(P("2.0"), lambda st: CARD("TIBBITT TO CONTWOYTO WINTER ROAD", kicker="Northwest Territories · Nunavut", tsize=96))
add(P("2.1"), lambda st: Map("yk", "light", z=(1.0, 1.08), c0=(.45, .55), c1=(.55, .5),
        layers=[{"kind": "pin", "place": "Yellowknife", "big": True}, {"kind": "hwy4", "t": 1.0, "d": 3.0, "color": "#5B7A94", "w": 0.8},
                {"kind": "pin", "place": "Tibbitt Lake", "big": True, "t": 3.6, "d": 0.5}],
        lt="TIBBITT LAKE · END OF HIGHWAY 4", note="highway line simplified"))
add(WT("2.1", "the ingraham trail"), lambda st: PH("trailend", z=(1.0, 1.06), c0=(.5, .42), c1=(.5, .47), lt="THE PAVEMENT ENDS · TIBBITT LAKE"))
add(WT("2.1", "the country to the north"), lambda st: PH("lakes", z=(1.0, 1.12), credit=PHOTO["lakes"]["credit"], lt="REACHED BY AIR ~10 MONTHS A YEAR"))
add(P("2.2"), lambda st: Map("ldg", "light", z=(1.0, 1.1), c0=(.5, .5), c1=(.45, .6),
        layers=[{"kind": "route", "upto": 0.7, "t": 0.5, "d": 5.0}], lt="~85% FROZEN LAKES · ~15% LAND", note="road route approximate"))
add(P("2.3"), lambda st: Map("region", "light", z=(1.0, 1.05), c0=(.55, .5), c1=(.55, .45),
        layers=[{"kind": "pin", "place": "Yellowknife"}, {"kind": "route", "t": 0.3, "d": 4.0},
                {"kind": "pin", "place": "Lupin", "text": "Lupin gold mine", "big": True, "t": 3.0, "d": 0.4},
                {"kind": "pin", "place": "Diavik", "text": "Diamond mines", "t": WT("2.3", "later when diamonds") - st, "d": 0.4}],
        lt="FIRST BUILT 1982 · FOR THE LUPIN GOLD MINE", note="road route approximate"))
add(P("2.4"), lambda st: STATS("2007: THE BUSIEST YEAR", [("73", "days open"), ("700+", "drivers registered"), ("10,922", "loads north")],
        times=[WT("2.4", "seventy-three") - st, WT("2.4", "more than seven hundred") - st, WT("2.4", "nearly eleven thousand") - st],
        foot="More than 330,000 tonnes of freight · Source: TCWR Joint Venture"))
add(P("2.5"), lambda st: PH("truck", z=(1.12, 1.0), c0=(.45, .55), c1=(.5, .5)))
add(P("2.6"), lambda st: CARD("ICE ROAD TRUCKERS", kicker="History channel · June 2007", sub="Season 1 followed drivers hauling to the diamond mines on this road", tsize=120))
add(WT("2.7", "so for the two thousand and eight"), lambda st: CARD("NO MEDIA CAMERAS IN OR ON THE TRUCKS", kicker="New rule for 2008", tsize=84))
add(P("2.7"), lambda st: CARD("“PORTRAYED THE ROAD NEGATIVELY”", kicker="The mining company's view, as reported at the time", tsize=84))
add(P("2.8"), lambda st: Map("north", "light", z=(1.0, 1.5), c0=(.5, .5), c1=(.32, .36),
        layers=[{"kind": "pin", "place": "Yellowknife", "fs": 1.4, "size": 1.4}, {"kind": "pin", "place": "Tuktoyaktuk", "big": True, "fs": 1.4, "size": 1.4, "t": 2.0, "d": 0.5, "color": TEAL}],
        lt="SEASON 2: THE ICE ROAD TO TUKTOYAKTUK"))
add(WT("2.8", "to tuktoyaktuk"), lambda st: PH("mackd", z=(1.0, 1.08), c0=(.55, .5), c1=(.5, .5)))
add(P("2.9"), lambda st: CARD("A MINIATURE MODEL", kicker="That famous crash-through-the-ice opening shot?", sub="Filmed in a studio", tsize=120))
add(P("2.10"), lambda st: PH("izembek", z=(1.0, 1.1), c0=(.45, .5), c1=(.55, .5)))

# ================================================================ 3 building the road
add(P("3.0"), lambda st: CARD("HOW DO YOU BUILD A ROAD ON A LAKE?", kicker="Chapter 2", tsize=96))
add(P("3.1"), lambda st: PH("lakesplane", z=(1.0, 1.12), lt="REBUILT FROM SCRATCH EVERY WINTER"))
add(P("3.2"), lambda st: Ice([WT("3.2", "scrape it off") - st, P("3.3") - st, P("3.4") - st]))
add(P("3.5"), lambda st: Map("ldg", "light", z=(1.25, 1.4), c0=(.5, .55), c1=(.47, .62),
        layers=[{"kind": "route", "upto": 0.7, "w": 1.6}], lt="ABOUT 50 M WIDE ON THE LAKES", note="road route approximate"))
add(P("3.6"), lambda st: PH("auroratrucks", z=(1.0, 1.06), c0=(.5, .95), c1=(.52, .9)))
add(WT("3.6", "they were dispatched"), lambda st: PH("dispatch", mode="contain", maxs=2.2, z=(1.0, 1.06)))
add(WT("3.6", "loaded trucks"), lambda st: Convoy())
add(P("3.7"), lambda st: STATS("SECURITY PATROLS 24 HOURS A DAY", [("DOME LAKE", "camp"), ("LOCKHART LAKE", "camp"), ("LAC DE GRAS", "camp")],
        times=[WT("3.7", "dome lake") - st, WT("3.7", "lockhart") - st, WT("3.7", "lac de gras") - st]))
add(P("3.8"), lambda st: BIG("$20M+", "a year to build and run the road", kicker="Cost"))
add(P("3.9"), lambda st: PH("dempster", z=(1.15, 1.02), c0=(.6, .55), c1=(.5, .5)))
add(P("3.10", lead=0.05), lambda st: CARD("DIAMONDS.", tsize=200, title_color=AMBER, at=(0, 0.0, 0)))

# ================================================================ 4 diamonds
add(P("4.0"), lambda st: Map("ldg", "dark", z=(1.0, 1.12), c0=(.5, .5), c1=(.52, .45),
        layers=[{"kind": "pin", "place": "Lac de Gras", "big": True, "t": WT("4.0", "lac de gras") - st, "d": 0.4}],
        lt="1991 · KIMBERLITE FOUND NEAR LAC DE GRAS"))
add(P("4.1"), lambda st: Map("ldg", "light", z=(1.0, 1.06),
        layers=[{"kind": "pin", "place": "Ekati", "big": True, "t": WT("4.1", "ekati") - st, "d": 0.4, "dx": -26},
                {"kind": "pin", "place": "Diavik", "big": True, "t": WT("4.1", "diavik") - st, "d": 0.4},
                {"kind": "pin", "place": "Gahcho Kué", "big": True, "t": WT("4.1", "later came") - st, "d": 0.4}],
        lt="EKATI 1998 · DIAVIK 2003 · GAHCHO KUÉ 2016", note="Gahcho Kué position approximate"))
add(P("4.2"), lambda st: PH("diavik", mode="contain", z=(1.0, 1.1), lt="DIAVIK · 150+ MILLION CARATS"))
add(P("4.3"), lambda st: BIG("187", "carats \u00b7 found at Diavik in 2015", kicker="The Diavik Foxfire diamond", at=(0.2, WT("4.3", "one hundred and eighty-seven") - st, 1.0 + WT("4.3", "one hundred and eighty-seven") - st)))
add(WT("4.3", "its meaning"), lambda st: CARD("\u201CCARIBOU CROSSING STONE\u201D", kicker="The meaning of its name in the Tł\u0131\u0328ch\u01eb language",
        sub="Remember that name", tsize=100, at=(0.1, WT("4.3", "caribou crossing stone") - st, WT("4.4", "remember") - st)))
add(P("4.5"), lambda st: Map("region", "light", z=(1.0, 1.06), c0=(.5, .55), c1=(.52, .5),
        layers=[{"kind": "pin", "place": "Yellowknife"}, {"kind": "route", "upto": 0.7}, {"kind": "pin", "place": "Diavik", "text": "Diavik"},
                {"kind": "pin", "place": "Ekati", "dx": -26}, {"kind": "pin", "place": "Gahcho Kué"}],
        lt="A YEAR OF SUPPLIES IN A FEW WEEKS", note="road route approximate"))
add(WT("4.5", "in two thousand and six"), lambda st: CARD("2006: THE ICE FROZE LATE AND THAWED EARLY", kicker="When the road falls short", sub="What Diavik couldn't truck in had to come in by air", tsize=80))

# ================================================================ 5 2026
add(P("5.0"), lambda st: PH("mackcross", z=(1.0, 1.08), c0=(.45, .5), c1=(.55, .5)))
add(P("5.1"), lambda st: Loads(WT("5.1", "three thousand two hundred") - st))
add(P("5.2"), lambda st: PH("diavik", mode="contain", z=(1.12, 1.0)))
add(P("5.3"), lambda st: Year2026([0.4, P("5.4") - st, P("5.5") - st, P("5.6") - st]))
add(WT("5.6", "in its own words"), lambda st: QUOTE("not planning a winter road program in 2027, based on information provided by participating mine operators.",
        "Tibbitt to Contwoyto Winter Road Joint Venture", "16 September 2026", size=58))
add(P("5.7"), lambda st: CARD("PLANNING EXPECTED TO RESUME FOR 2028", kicker="Camps shut down and maintained", tsize=92,
        sub="“could restart planning if future needs support a 2027 winter road” — the road's director"))
add(P("5.8"), lambda st: PH("endroad", z=(1.0, 1.1), c0=(.55, .5), c1=(.6, .45), lt="NO ROAD THIS WINTER · FIRST TIME SINCE 1982"))

# ================================================================ 6 what's lost
add(P("6.0"), lambda st: Map("region", "light", z=(1.08, 1.0), c0=(.55, .55), c1=(.5, .5),
        layers=[{"kind": "pin", "place": "Yellowknife"}, {"kind": "route", "upto": 0.7}], note="road route approximate"))
add(P("6.1"), lambda st: LIST("$20 MILLION+ A YEAR", ["Equipment operators", "Camp staff", "Mechanics", "Security patrols", "Truck drivers"],
        kicker="What the road paid for", times=[WT("6.1", "equipment operators") - st, WT("6.1", "camp staff") - st, WT("6.1", "mechanics") - st,
        WT("6.1", "security patrols") - st, WT("6.1", "the truck drivers") - st]))
add(WT("6.1", "for example"), lambda st: CARD("NUNA + DET'ON CHO", kicker="Built and maintained the north end of the road", tsize=110,
        sub="An Inuit-owned company and a Yellowknives Dene First Nation company"))
add(P("6.2"), lambda st: QUOTE("going to be another kick in the head, so to speak, to the Indigenous corporations.", "Marc Whitford", "President, North Slave Métis Alliance, to CBC News"))
add(P("6.3"), lambda st: QUOTE("This is not unexpected in the last couple of years. Anyone could see that coming. Sad as it is.", "Marc Whitford", "North Slave Métis Alliance, to CBC News"))
add(P("6.4"), lambda st: Map("yk", "dark", z=(1.0, 1.15), c0=(.5, .5), c1=(.34, .62),
        layers=[{"kind": "pin", "place": "Yellowknife", "big": True, "fs": 1.3}], lt="YELLOWKNIFE · SUPPLY BASE FOR THE MINES"))
add(P("6.5"), lambda st: Snow("calm"))
add(P("6.6"), lambda st: PH("herdsnow", z=(1.0, 1.12)))
add(P("6.7"), lambda st: CARD("SUBSCRIBE", kicker="True West Canada", sub="Stories of Western Canada and the North that most people never hear", tsize=130, title_color=AMBER))

# ================================================================ 7 the other travellers
add(P("7.0"), lambda st: PH("lichensnow", z=(1.0, 1.12), c0=(.4, .5), c1=(.5, .5)))
add(P("7.1"), lambda st: Map("region", "light", z=(1.0, 1.04),
        layers=[{"kind": "pin", "place": "Bathurst Inlet", "big": True, "t": WT("7.1", "bathurst inlet") - st, "d": 0.4},
                {"kind": "arrow", "a": (64.4, -109.4), "b": (66.45, -108.6), "bend": -0.12, "t": WT("7.1", "each spring") - st, "d": 1.6, "text": "Spring: north to calve", "tdx": 40},
                {"kind": "arrow", "a": (65.9, -110.0), "b": (63.0, -111.0), "bend": -0.15, "t": WT("7.1", "each fall") - st, "d": 1.6, "text": "Fall: south for winter", "tdx": -40, "anchor": "rm", "color": AMBER}],
        lt="BATHURST CARIBOU HERD", note="movements simplified"))
add(P("7.2"), lambda st: Map("region", "light", z=(1.0, 1.08), c0=(.55, .55), c1=(.55, .5),
        layers=[{"kind": "arrow", "a": (64.4, -109.4), "b": (66.45, -108.6), "bend": -0.12},
                {"kind": "arrow", "a": (65.9, -110.0), "b": (63.0, -111.0), "bend": -0.15, "color": "#9DB7C6"},
                {"kind": "route", "upto": 0.7, "t": 0.2, "d": 3.0, "w": 1.3}], note="road route approximate; movements simplified"))
add(P("7.3"), lambda st: Chart([0.3, WT("7.4", "a hundred and eighty-six") - st, WT("7.4", "a hundred and eighty-six") - st + 1.0,
        WT("7.4", "thirty-two thousand") - st, WT("7.4", "thirty-two thousand") - st + 1.2, WT("7.4", "twenty thousand") - st,
        WT("7.4", "twenty thousand") - st + 1.2, WT("7.4", "fewer than seven") - st - 0.8, WT("7.4", "fewer than seven") - st,
        WT("7.5", "three thousand six hundred") - st], WT("7.6", "from four hundred") - st))
add(P("7.7"), lambda st: CARD("NO HUNTING SINCE 2015", kicker="Inside a protected zone that moves with the herd", sub="Rules changed, plans written — and the herd kept falling", tsize=110))
add(P("7.8"), lambda st: PH("herd", z=(1.12, 1.0), c0=(.4, .5), c1=(.5, .5)))
add(WT("7.8", "it represents"), lambda st: QUOTE("It represents a profound cultural and ecological loss.", "Wildlife biologist", "North Slave Métis Alliance"))

# ================================================================ 8 a wall made of ice
add(P("8.0"), lambda st: Map("ldg", "dark", z=(1.0, 1.08), layers=[{"kind": "route", "upto": 0.7, "w": 1.3}], note="road route approximate"))
add(P("8.1"), lambda st: PH("inuvik", z=(1.0, 1.12), c0=(.5, .55), c1=(.5, .45)))
add(WT("8.2", "an almost complete"), lambda st: QUOTE("an almost complete impermeability of the winter ice roads that service the mines.",
        "University of Wyoming", "Announcing new Bathurst migration maps, December 2025", size=62))
add(P("8.2"), lambda st: CARD("NEW MIGRATION MAPS", kicker="December 2025", sub="State University of New York · University of Wyoming · decades of tracking data", tsize=110))
add(P("8.3"), lambda st: Map("ldg", "dark", z=(1.0, 1.1), c0=(.5, .5), c1=(.48, .55),
        layers=[{"kind": "route", "upto": 0.7, "w": 1.6}, {"kind": "dots", "t": 0.0, "d": 7.0}], lt="LIKE A WALL", note="road route approximate · dots illustrative"))
add(P("8.4"), lambda st: STATS("GUARDIANS ON THE ROAD", [("2020", "NSMA guardians start monitoring"), ("2024", "a camp on the road all season"), ("1", "crossing seen since 2024")],
        kicker="North Slave Métis Alliance", times=[WT("8.4", "since twenty twenty") - st, WT("8.4", "since twenty twenty-four") - st, WT("8.4", "only once") - st],
        foot="Orna Phelan, NSMA wildlife biologist, to Mongabay"))
add(P("8.5"), lambda st: QUOTE("From our perspective, it seems like big trucks and loud noises are dissuading the caribou from the road.", "Orna Phelan", "Wildlife biologist, North Slave Métis Alliance, to Mongabay"))
add(P("8.6"), lambda st: Snow("storm", lt="AN ACCIDENTAL EXPERIMENT"))
add(P("8.7"), lambda st: Storm([0.2, 0.9, WT("8.7", "for the caribou to get") - st]))
add(WT("8.7", "and then you see"), lambda st: QUOTE("And then you see three days later when the traffic starts back up, they get caught on the other side of the road, and they don't cross back over at all for the whole season.",
        "Orna Phelan", "North Slave Métis Alliance, to Mongabay", size=52))
add(P("8.8"), lambda st: PH("kobuk", z=(1.0, 1.1), c0=(.6, .5), c1=(.5, .5)))
add(WT("8.8", "they'll go days"), lambda st: QUOTE("They'll go days and days until they can finally find a calm spot, and there's no traffic, and then they'll cross.",
        "Allen Niptanatiak", "Chair, Kugluktuk hunters and trappers organization"))
add(WT("8.8", "and every one of those"), lambda st: PH("crater", z=(1.0, 1.1)))
add(P("8.9"), lambda st: CARD("INUKSUIT", kicker="Stone structures on the tundra", sub="Traditionally used by Inuit to funnel caribou where hunters wanted them", tsize=150))
add(WT("8.9", "it's been known"), lambda st: QUOTE("It's been known for thousands of years that caribou don't want to cross…", "Caribou researcher", "Université Laval"))
add(WT("8.9", "you can imagine"), lambda st: QUOTE("You can imagine a standard road with traffic is just that on steroids.", "Caribou researcher", "Université Laval"))
add(P("8.10"), lambda st: PH("trail", z=(1.0, 1.12), c0=(.45, .55), c1=(.55, .5)))
add(P("8.11"), lambda st: PH("sled", z=(1.0, 1.1), c0=(.45, .55), c1=(.55, .5)))
add(WT("8.11", "you fly in", lead=0.6), lambda st: COMPARE(("2–3", "“maybe maximum two or three caribou”", "Fly in, in the fall"),
        ("10–15", "“killing up to ten to fifteen caribou per trip”", "By winter road"), title="Tłı̨chǫ Grand Chief Jackson Lafferty, to CBC",
        times=(WT("8.11", "you fly in") - st, WT("8.11", "but on winter roads") - st)))
add(P("8.12"), lambda st: BIG("48", "caribou illegally wasted along the winter road", kicker="Winter 2024–25",
        sub2="including 22 pregnant cows · Source: GNWT", at=(0.2, WT("8.12", "forty-eight") - st, WT("8.12", "forty-eight") - st + 0.8)))
add(P("8.13"), lambda st: LIST("PROPOSED RESPONSES", ["Tłı̨chǫ Government: 5-year pause on winter hunting from 2027",
        "Tłı̨chǫ: voluntary no-shooting corridor, 3 km wide", "Yellowknives Dene: no hunting within 3 km of the road"],
        times=[WT("8.13", "has proposed") - st, WT("8.13", "voluntary") - st, WT("8.13", "the yellowknives") - st], size=44))

# ================================================================ 9 a winter without the road
add(P("9.0", lead=2.0), lambda st: Snow("calm", lt="WINTER 2026–27"))
add(P("9.1"), lambda st: Map("region", "light", z=(1.0, 1.05), c0=(.55, .5), c1=(.55, .5),
        layers=[{"kind": "pin", "place": "Yellowknife"}, {"kind": "route", "upto": 0.7, "ghost": 0.25}], lt="NO PLOUGHS · NO CONVOYS", note="road route approximate"))
add(P("9.2"), lambda st: PH("selawik", z=(1.0, 1.1), c0=(.6, .5), c1=(.5, .5), lt="A WINTER WITHOUT THE ROAD"))
add(P("9.3"), lambda st: QUOTE("It'll be good for caribou to replenish.", "Bobby Drygeese", "Yellowknives Dene First Nation, to CKLB", size=80))
add(P("9.4"), lambda st: PH("bull", z=(1.1, 1.0), c0=(.5, .5), c1=(.5, .55)))
add(P("9.5"), lambda st: CARD("A BREAK FROM HUNTERS", kicker="Marc Whitford, North Slave Métis Alliance", sub="Less road access will likely give the herds a break (to CKLB)", tsize=110))
add(P("9.6"), lambda st: Map("region", "light", z=(1.0, 1.06), c0=(.4, .6), c1=(.35, .6),
        layers=[{"kind": "pin", "place": "Whatì", "big": True}, {"kind": "route", "upto": 0.7, "ghost": 0.25}],
        lt="SHAUN MOOSENOSE, WHATÌ: PRESSURE MAY SHIFT TO OTHER HERDS", note="road route approximate"))
add(P("9.7"), lambda st: PH("lichen", z=(1.0, 1.12)))
add(WT("9.7", "hotter summers", lead=0.4), lambda st: LIST("NOT JUST THE ROAD", ["Rain on snow freezes into a crust over the lichen", "Hotter summers, more insects", "Poorer food"],
        times=[WT("9.7", "warmer winters") - st, WT("9.7", "hotter summers") - st, WT("9.7", "their food") - st]))
add(P("9.8"), lambda st: CARD("SOME CARIBOU MAY HAVE MOVED NEXT DOOR", kicker="More Bathurst cows now calve with the Beverly herd", tsize=88, sub="Source: GNWT biologists"))
add(P("9.9"), lambda st: QUOTE("even if there was no movement, we wouldn't expect the herd to be increasing.", "Allicia Kelly", "Biologist, to CBC News"))
add(WT("9.10", "what this specific"), lambda st: QUOTE("what this specific change means for barren-ground caribou herds and in particular the Bathurst is difficult to predict.",
        "GNWT spokesperson", "to CKLB", size=56))
add(P("9.10"), lambda st: CARD("LESS DISTURBANCE, POSSIBLY LESS HUNTING", kicker="Government of the Northwest Territories", tsize=88))
add(P("9.11"), lambda st: Snow("calm"))
add(P("9.12"), lambda st: PH("single", z=(1.0, 1.12), c0=(.5, .5), c1=(.45, .5)))
add(WT("9.12", "and the caribou get"), lambda st: PH("aurora3", z=(1.0, 1.08)))

# ================================================================ 10 what comes next
add(P("10.0"), lambda st: Map("region", "light", z=(1.0, 1.04), c0=(.55, .45), c1=(.55, .4),
        layers=[{"kind": "pin", "place": "Diavik", "text": "Diavik: road needed for clean-up in 2028"}, {"kind": "route", "upto": 0.7, "ghost": 0.35},
                {"kind": "corridor", "t": WT("10.0", "and a much bigger") - st, "d": 5.0},
                {"kind": "pin", "place": "Grays Bay", "big": True, "t": WT("10.0", "grays bay") - st, "d": 0.4, "color": TEAL}],
        lt="PROPOSED: ARCTIC ECONOMIC AND SECURITY CORRIDOR", note="corridor & road routes approximate"))
add(P("10.1"), lambda st: LIST("ITS BACKERS SAY", ["Economic opportunity for northern communities", "Access to minerals", "Indigenous-led development", "Federal government: on a fast track"],
        kicker="Tłı̨chǫ Government · Yellowknives Dene First Nation · GNWT",
        times=[WT("10.1", "economic opportunities") - st, WT("10.1", "access to minerals") - st, WT("10.1", "indigenous led") - st, WT("10.1", "the federal government") - st], size=46))
add(WT("10.1", "the company behind"), lambda st: QUOTE("informed every major caribou design decision, including the road alignment.", "The company behind the Nunavut end of the project", None))
add(P("10.2"), lambda st: Map("region", "light", z=(1.0, 1.1), c0=(.55, .4), c1=(.55, .3),
        layers=[{"kind": "arrow", "a": (64.4, -109.4), "b": (66.45, -108.6), "bend": -0.12, "t": 0.3, "d": 1.5},
                {"kind": "corridor"}, {"kind": "pin", "place": "Bathurst Inlet", "big": True, "text": "Calving grounds (Bathurst Inlet area)"}, {"kind": "pin", "place": "Grays Bay", "color": TEAL}],
        lt="AN ALL-SEASON ROAD DOESN'T MELT IN APRIL", note="corridor approximate; movements simplified"))
add(P("10.3"), lambda st: PH("planesnow", z=(1.0, 1.1), c0=(.5, .55), c1=(.5, .5)))
add(WT("10.3", "for the first time in decades"), lambda st: PH("aurora", z=(1.0, 1.08)))

# ================================================================ 11 caribou crossing
add(P("11.0"), lambda st: Map("region", "dark", z=(1.0, 1.06), c0=(.55, .55), c1=(.55, .5),
        layers=[{"kind": "pin", "place": "Yellowknife"}, {"kind": "route", "upto": 0.7, "t": 0.3, "d": 5.0}], note="road route approximate"))
add(P("11.1"), lambda st: CARD("\u201CCARIBOU CROSSING STONE\u201D", kicker="Diavik's famous diamond, named in the Tł\u0131\u0328ch\u01eb language", tsize=110, title_color=AMBER, at=(0.3, WT("11.1", "caribou crossing") - st, 0)))
add(P("11.2"), lambda st: PH("mbice", z=(1.0, 1.1), c0=(.5, .6), c1=(.5, .45)))
add(P("11.3", lead=1.2), lambda st: PH("swim", z=(1.1, 1.5), c0=(.5, .58), c1=(.48, .66)))
add(P("11.4", lead=0.6), lambda st: EndCard(WT("11.4", "subscribe") - st))

def build():
    SHOTS.sort(key=lambda x: x[0])
    out = []
    for i, (t, fn) in enumerate(SHOTS):
        end = SHOTS[i+1][0] if i+1 < len(SHOTS) else TOTAL
        v = fn(t); v._start = t; v._end = end
        out.append(v)
    return out

CHAPTERS = [(SECT[n]["start"], n, SECT[n]["title"]) for n in SECT]
