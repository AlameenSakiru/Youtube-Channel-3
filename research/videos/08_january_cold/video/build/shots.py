"""The storyboard: every shot starts on a spoken word."""
import json, re, difflib, datetime as dt
from base import *
from scenes2 import *
import scenes as S5, vis as V
from content import SECTIONS, NSEC
TL = json.load(open(SP5 + "/timeline.json")); PARA = {p["id"]: p for p in TL["paragraphs"]}; SECT = {s["n"]: s for s in TL["sections"]}; TOTAL = TL["total"]
def _n(w): return re.sub(r"[^a-z0-9']", "", w.lower().replace("\u2019", "'").replace("ñ", "n").replace("é", "e"))
def _toks(p): return [x for x in (_n(w) for w in re.split(r"[\s\-\u2013\u2014\u2026]+", p)) if x]
ALIGN = {}
for s in range(1, NSEC + 1):
    exp, own = [], []
    for j, p in enumerate(SECTIONS[s-1][2]):
        for t in _toks(p): exp.append(t); own.append(j)
    ws = []      # a hyphenated word counts as its parts
    for w, a, b in TL["words"][str(s)]:
        k = _toks(w); ws += [[x, a + (b - a) * i / len(k), a + (b - a) * (i + 1) / len(k)] for i, x in enumerate(k)]
    m = {}
    for a_, b_, k in difflib.SequenceMatcher(None, exp, [w[0] for w in ws], autojunk=False).get_matching_blocks():
        for q in range(k): m[a_+q] = b_+q
    ALIGN[s] = (exp, own, ws, m)
def P(pid, lead=.18): return max(0.0, PARA[pid]["start"] - lead)
def WT(pid, phrase, occ=0, lead=.10):
    s, j = map(int, pid.split(".")); exp, own, ws, m = ALIGN[s]; toks = _toks(phrase); hits = [i for i in range(len(exp)-len(toks)+1) if own[i] == j and exp[i:i+len(toks)] == toks]
    if len(hits) <= occ: raise KeyError(f"{pid}: '{phrase}' not in the narration")
    i = hits[occ]
    for k in range(i, i+len(toks)):
        if k in m: return ws[m[k]][1] - lead - .3*(k-i)
    return ws[m[max(k for k in m if k < i)]][2]
SHOTS = []
def add(t, fn): SHOTS.append((round(t, 3), fn))
D_ = dt.datetime
_alt = {"halifax": "atlantic", "stjohns": "atlantic", "vancouver": "vanbay", "tostreet": "toronto", "rink": "toronto", "yellowknife": "yukon", "winnipeg": "sask", "whitehorse": "yukon2", "edmonton": "edmsky", "saskatoon": "bench", "heater": "frost", "storm": "vanrain", "jacket": "ottawa", "mild": "cgy16b", "prairie": "skroad", "again": "trail"}
K = lambda k: k if k in PHOTO else _alt[k]
def PH(key, **kw): return Photo(K(key), **kw)
def W_(st, *items, **k): return words([(max(.05, t - st) if t > 5 else t, *r) for t, *r in items], **k)      # times are spoken moments of the whole video
STOPS = {}      # when each city lights up on the ladder
def rung(city, pid, phrase, key, odds=None, occ=0, at=None, usual=None, t_us=None, **kw):
    t = at if at is not None else WT(pid, phrase, occ); STOPS[city] = t + .12; add(t, lambda st: RungU(city, K(key), t_odds=(odds - st) if odds is not None else .55, usual=usual, t_us=(t_us - st) if t_us is not None else ((odds - st) if odds is not None else .55) + .9, **kw))
def pair(at, pid, a, b, ka, kb, ta, tb, oa, ob, coin=None):
    STOPS[a], STOPS[b] = ta + .05, tb + .05; add(at, lambda st: Pair((a, b), (K(ka), K(kb)), (ta - st, tb - st), (oa - st, ob - st), (coin - st) if coin else None))
NOT_ = "One of NOAA’s 31 GEFS runs of Dec 27, 2026 (public domain): not a prediction, one possibility · map: True West Canada, Natural Earth"
WH = "#FFFFFF"

# ================================================================ 1 the answer
add(0.0, lambda st: Opening(WT("1.0", "lost its cold start")))
add(WT("1.0", "on christmas eve"), lambda st: Wall(-.6, WT("1.0", "a chance of one") - st, WT("1.0", "it was gone") - st))
add(WT("1.0", "now the first ten"), lambda st: MidMap([(0, 60, -96, 6900), (6, 58, -97, 6200)], .1, 4.2, D(2027, 1, 1), D(2027, 1, 10), leg=False, extra=lambda g, im, t, dur: (big_text(im, "MILDER THAN NORMAL", W / 2, H - 200, 140, WH, fade(t, WT("1.0", "milder than") - st, .2), "mm"), big_text(im, "in all 13 cities, January 1–10", W / 2, H - 88, 64, YEL, fade(t, WT("1.0", "in every city") - st, .2), "mm"))))
add(P("1.1"), lambda st: CoinFlip(max(.2, WT("1.1", "real cold") - st), WT("1.1", "alberta and") - st))
add(WT("1.1", "for most of canada"), lambda st: Split(WT("1.1", "the odds are") - st, 99))
add(P("1.2"), lambda st: Sky(WT("1.2", "the american") - st))
add(WT("1.2", "runs thirty one"), lambda st: NoneWall(WT("1.2", "in ten of them") - st, [WT("1.2", w) - st for w in ("toronto", "winnipeg", "saskatoon")]))
add(WT("1.2", "since nineteen fifty"), lambda st: Years(.0, WT("1.2", "happened twice") - st))
add(P("1.3"), lambda st: Tower(.1, max(2.2, WT("1.3", "find your city") - st), WT("1.3", "find your city") - st))
add(WT("1.3", "not one of our"), lambda st: Towns(.1, [], [(0, 58, -96, 6600), (5, 57, -97, 5900)], head_=("NOT ONE OF THE 13?", "78 more places, each with its own number")))
add(WT("1.3", "and near the top"), lambda st: Flicker("night", max(.6, WT("1.3", "nearly turned out") - st), 1.3, z=(1.0, 1.10)))
# ================================================================ 2 the climb
add(P("2.0"), lambda st: ColdWeek(.1, WT("2.0", "seven days") - st, WT("2.0", "at least five") - st))
add(WT("2.0", "in a usual january"), lambda st: Eight(.05, WT("2.0", "eight of our") - st))
pair(P("2.1"), "2.1", "Halifax", "St. John's", "halifax", "stjohns", WT("2.1", "halifax and"), WT("2.1", "saint john's"), WT("2.1", "zero"), WT("2.1", "zero") + .12)
add(WT("2.1", "on christmas day"), lambda st: Storm2(WT("2.1", "fourteen degrees") - st, WT("2.1", "sixty six") - st))
add(WT("2.1", "can you trust"), lambda st: SixWinters("bench", .15))
add(WT("2.1", "and saint john's hasn't"), lambda st: PH("stjohns4", z=(1.0, 1.12), over=W_(st, (.1, "ST. JOHN’S: LAST COLD WEEK", 84, WH), (WT("2.1", "in january since"), "IN JANUARY, 2014", 150, YEL))))
add(WT("2.1", "environment canada says"), lambda st: PH("halifax2", z=(1.0, 1.10), over=W_(st, (WT("2.1", "closer to the freezing"), "CLOSER TO FREEZING", 130, WH), (WT("2.1", "snow rain"), "SNOW · RAIN · FREEZING RAIN", 96, YEL))))
rung("Vancouver", "2.2", "vancouver", "vancouver", at=P("2.2"), odds=WT("2.2", "one chance"), usual="4 in 10")
add(WT("2.2", "it stays near"), lambda st: Flat("Vancouver", "VANCOUVER HARDLY MOVES", .05, 2.0, tag=("about 5°, week after week", WT("2.2", "week after") - st, 1250, 800)))
add(WT("2.2", "the last time"), lambda st: PH("vanrain", z=(1.0, 1.12), over=W_(st, (.1, "THE LAST COLD WEEK", 90, WH), (WT("2.2", "twenty twenty"), "JANUARY 2024", 150, WH), (WT("2.2", "remember that"), "REMEMBER THAT MONTH", 100, YEL))))
rung("Toronto", "2.3", "toronto", "toronto", at=P("2.3"), odds=WT("2.3", "one in fifteen"), usual="6 in 10", t_us=WT("2.3", "it's six"))
add(WT("2.3", "this season toronto"), lambda st: PH("tostreet", z=(1.0, 1.0), over=W_(st, (WT("2.3", "without a trace"), "NO TRACE OF SNOW BY DEC 3", 104, WH), (WT("2.3", "it had never waited"), "never so late since 1937", 84, YEL))))
add(WT("2.3", "and from the first"), lambda st: Highs(.1, 2.0, WT("2.3", "every single day") - st))
add(WT("2.3", "in two versions out"), lambda st: Count("uniave", 21, "21 of 31", "January brings a week that averages above 0 °C", .25, head_="A WEEK ABOVE FREEZING", t_txt=.3))
add(WT("2.3", "that's not rink"), lambda st: PH("rink", z=(1.02, 1.12), over=words([(.15, "NOT RINK WEATHER", 150, YEL)])))
rung("Yellowknife", "2.4", "yellowknife", "yellowknife", at=P("2.4"), odds=WT("2.4", "one in fifteen"), usual="8 in 10", t_us=WT("2.4", "eight in ten"))
add(WT("2.4", "it should be averaging"), lambda st: Thermos(K("yellowknife2"), [("NORMAL", -24, ICE, WT("2.4", "minus twenty four") - st - .3), ("NOW", -11, HOT, WT("2.4", "it's closer") - st)], "YELLOWKNIFE", "average for the week of December 28 to January 3", note="13° above normal", t_note=WT("2.4", "minus eleven") - st + .2))
rung("Montreal", "2.5", "montreal", "montreal", at=P("2.5"), odds=WT("2.5", "one in ten"), usual="6 in 10")
add(WT("2.5", "on december fifteenth"), lambda st: WarmDays("montreal", WT("2.5", "sixteen degrees") - st, WT("2.5", "only three") - st))
rung("Ottawa", "2.6", "ottawa", "ottawa", at=P("2.6"), odds=WT("2.6", "one in eight"), usual="6 in 10")
add(WT("2.6", "and in ottawa"), lambda st: PH("ottawa", z=(1.12, 1.0), over=W_(st, (WT("2.6", "will the canal"), "WILL THE CANAL OPEN?", 140, YEL))))
add(WT("2.6", "the rideau canal"), lambda st: Ice("ottawa", .1, WT("2.6", "thirty centimetres") - st))
add(WT("2.6", "remember those two"), lambda st: Years(-3, .1))
add(WT("2.6", "that winter"), lambda st: Seasons("ottawa", WT("2.6", "never opened") - st, WT("2.6", "in twenty twenty four") - st, z=(1.0, 1.08)))
def _east(st):
    c = lambda la, lo, n, v, s, t, side, **k: dict(lat=la, lon=lo, name=n, val=v, sub=s, t=t, side=side, col=HOT, k=1.45, **k); a = WT("2.7", "minus three") - st
    e = WT("2.7", "and if a cold week") - st; return MidMap([(0, 48.5, -80, 3300), (e, 46.3, -76.5, 1900)], 0, e - .3, D(2027, 1, 1), D(2027, 1, 10), marks=[c(45.47, -73.74, "Montréal", "−3°", "normal: −8°", a + .3, "r"), c(45.32, -75.67, "Ottawa", "−3°", "normal: −9°", a + .5, "l")])
add(P("2.7"), _east)
add(WT("2.7", "and if a cold week"), lambda st: PH(K("mtltraffic") if "mtltraffic" in PHOTO else "montreal", z=(1.0, 1.0), over=W_(st, (.1, "IF A COLD WEEK", 130, WH), (.35, "REACHES THE EAST…", 130, YEL))))
add(WT("2.7", "it comes later"), lambda st: CalDots("start_east", "TORONTO, OTTAWA, MONTRÉAL", "the day a cold week starts, in the forecasts that have one", .0, .9, .12, clear=10))
add(P("2.8"), lambda st: LadderBig(7, .05, WT("2.8", "six to go") - st))
add(WT("2.8", "these odds move"), lambda st: Moves(.0, 2.1, WT("2.8", "subscribe") - st))
# ================================================================ 3 the steep part
rung("Winnipeg", "3.0", "winnipeg", "winnipeg", at=P("3.0"), odds=WT("3.0", "one in six"), usual="8 in 10", t_us=WT("3.0", "eight in ten"))
add(WT("3.0", "this new year's"), lambda st: Rank(.1, "Winnipeg", WT("3.0", "ten degrees") - st, WT("3.0", "only yellowknife") - st))
add(WT("3.0", "that's about thirty"), lambda st: Heat(.25, WT("3.0", "thirty per cent") - st + .2))
add(WT("3.0", "and in all thirty"), lambda st: Months("Winnipeg", .1, "ALL 31 ABOVE NORMAL", WT("3.0", "every single one") - st))
add(P("3.1"), lambda st: Ocean([(0, 12, -158, 18200), (6, 3, -138, 13800)], [(0.1, 0), (4.0, 29)], title="THE STRONGEST EL NIÑO SINCE 1950", sub="World Meteorological Organization, December 2026", leg=False))
add(WT("3.1", "that usually keeps"), lambda st: PH("mild", z=(1.02, 1.12), over=W_(st, (.1, "USUALLY MILDER", 140, YEL), (WT("3.1", "western and central"), "in western and central Canada", 78, WH))))
add(WT("3.1", "in january of"), lambda st: TempSay("199801", [(0, 55, -116, 4200), (5.5, 52.6, -114.5, 2500)], [(0, D_(1998, 1, 4)), (6.0, D_(1998, 1, 12))], leg=False, on="west", title="JANUARY 1998", sub="Another giant El Niño", say=lambda im, t, dur: (big_text(im, "CALGARY: A WEEK", 60, 880, 90, WH, fade(t, WT("3.1", "calgary had") - st, .2)), big_text(im, "18° BELOW NORMAL", 60, 986, 124, YEL, fade(t, WT("3.1", "eighteen degrees") - st, .2)))))
add(P("3.2"), lambda st: LadderBig(8, -1, .1))
rung("Whitehorse", "3.2", "whitehorse", "whitehorse", odds=WT("3.2", "one in four"), usual="8 in 10"); rung("Edmonton", "3.2", "edmonton one", "edmonton", odds=WT("3.2", "one in three"), usual="8 in 10")
rung("Calgary", "3.3", "calgary", "calgary", at=P("3.3"), odds=WT("3.3", "a little over"), usual="8 in 10")
add(WT("3.3", "and look how"), lambda st: Fork(WT("3.3", "twelve versions") - st, WT("3.3", "twelve bring") - st))
pair(P("3.4"), "3.4", "Regina", "Saskatoon", "regina", "saskatoon", WT("3.4", "regina"), WT("3.4", "saskatoon"), WT("3.4", "one in two"), WT("3.4", "one in two") + .12, WT("3.4", "a coin flip"))
add(WT("3.4", "if the cold comes"), lambda st: CalDots("start_prairies", "IF IT COMES, WHEN?", "first day of the cold week, in the 18 versions that bring one to Alberta or Saskatchewan", -.2, .1, .05, band=(11, 18), t_band=WT("3.4", "around the middle") - st))
add(P("3.5"), lambda st: SplitDay(WT("3.5", "minus twenty seven") - st, WT("3.5", "while ottawa") - st))
add(WT("3.5", "this new year's"), lambda st: Thermos(K("saskatoon"), [("THIS WEEK", -8, HOT, WT("3.5", "about minus eight") - st - .4), ("NORMAL", -15, ICE, WT("3.5", "normal is") - st)], "SASKATOON", "average for the week of December 28 to January 3", lo=-26, hi=6))
add(P("3.6"), lambda st: PH("regina6", z=(1.0, 1.10), over=W_(st, (.1, "JUST ONE", 140, WH), (.3, "ODD FORECAST?", 140, YEL))))
add(WT("3.6", "we checked six"), lambda st: SixRuns([WT("3.6", "every time") - st + q * .42 for q in range(6)], WT("3.6", "and the cold start") - st, [(WT("3.6", "more than eighteen") - st + .2, 0), (WT("3.6", "fewer than fourteen") - st + .2, 3)]))
add(P("3.7"), lambda st: Pano("saskatoon", .22, .60, over=W_(st, (WT("3.7", "for saskatoon"), "A COIN FLIP IS", 120, WH), (WT("3.7", "good news"), "GOOD NEWS", 170, YEL))))
add(WT("3.7", "since nineteen fifty"), lambda st: UsualNow(.25, WT("3.7", "four januarys") - st))
add(WT("3.7", "and a cold week isn't"), lambda st: Months("Saskatoon", .1, "22 OF 31 ABOVE NORMAL", WT("3.7", "in about seven") - st, d=1.8))
LADDER_ON = (P("2.1"), WT("3.4", "if the cold comes")); LADDER_OFF = [(P("2.8") - .2, P("3.0"))]
# ================================================================ 4 your town
add(P("4.0"), lambda st: Towns(-2 if WT("1.3", "not one of our") < st else .15, [("Quebec City", WT("4.0", "one in ten") - st, "1 in 10", -30, -118, "rm"), ("London, Ont.", WT("4.0", "one in fifteen") - st, "1 in 15", -34, -20, "rm"), ("Kelowna", WT("4.0", "one in thirty") - st, "1 in 30", -34, 34, "rm"), ("Moncton", WT("4.0", "zero") - st, "zero", 30, 34, "lm")], [(0, 58, -96, 6500), (WT("4.0", "quebec city") - st, 55.5, -94, 6200), (WT("4.0", "the full board") - st, 55, -94, 6000)], head_=("78 MORE PLACES", "the same test, each with its own number")))
add(P("4.1"), lambda st: Towns(-3, [], [(0, 57, -98, 6200), (WT("4.1", "it's fort nelson") - st + .2, 55.2, -118, 3300), (WT("4.1", "nanaimo") - st + .6, 54.2, -120.5, 2650)], t_fort=WT("4.1", "fort nelson") - st, t_18=WT("4.1", "eighteen of") - st, t_nan=WT("4.1", "nanaimo") - st))
# ================================================================ 5 what flips the coin
add(P("5.0"), lambda st: PH("chinook", z=(1.0, 1.08), over=words([(.05, "SO WHAT DECIDES IT?", 140, YEL)])))
add(WT("5.0", "we took every version"), lambda st: Count("skroad", 18, "18 of 31", "turn cold in Alberta or Saskatchewan", WT("5.0", "every version") - st, col=ICE, head_="WHAT DO THEY SHARE?"))
add(WT("5.0", "in all but one"), lambda st: HighMap(.2, max(3.4, WT("5.0", "northwest territories") - st), [(0, 58, -108, 5600), (6, 60, -113, 4900)], t_h=WT("5.0", "high pressure builds") - st, note=lambda g, im, t: tag(im, "17 of 18", W - 60, 90, fade(t, .1, .2), 90, "rm")))
add(P("5.1"), lambda st: HighMap(-2, -1, [(0, 60, -113, 4900), (6, 58.5, -113, 4500)], t_h=-1, t_wind=.1, l1=5, note=lambda g, im, t: (put(im, T("ARCTIC AIR, HEADING SOUTH", BLACK, 64, WH, halo="#04090F", hw=8), W - 60, 90, fade(t, WT("5.1", "the wind blows south") - st, .2), "rm"))))
add(P("5.2"), lambda st: PH("icefog", z=(1.0, 1.10), over=words([(.1, "NOT A GUARANTEE", 140, WH)])))
add(WT("5.2", "in nine of the"), lambda st: Nine(.1, WT("5.2", "seven of those") - st))
add(WT("5.2", "so if you see"), lambda st: HighMap(0, 5, [(0, 61, -120, 5000), (6, 61.5, -122, 4300)], t_h=WT("5.2", "a big h") - st, l0=2, l1=5, note=CoinNote(WT("5.2", "leaning toward cold") - st - .3)))
# ================================================================ 6 if the coin lands on cold
add(P("6.0"), lambda st: CoinLand("commute", WT("6.0", "cold") - st + .25))
add(WT("6.0", "in past januarys"), lambda st: TagMap("ONE OF THE 31 FORECASTS", "run5", [(0, 57.5, -113, 4500), (4, 53, -109, 3000)], [(0, D_(2027, 1, 9)), (3.6, D_(2027, 1, 16))], on="west", leg=False, credit=NOT_))
add(WT("6.0", "calgary a night"), lambda st: Thermos("frost", [("CALGARY", -25, ICE, .1), ("REGINA", -32, ICE, WT("6.0", "regina") - st), ("EDMONTON", -34, ICE, WT("6.0", "edmonton") - st), ("SASKATOON", -35, ICE, WT("6.0", "saskatoon") - st)], "THE COLDEST NIGHT", "usual low in a cold January week like that, since 1951", lo=-44, hi=0, dark=.5, credit="Middle of 16 to 25 past cold (not brutal) January weeks at each airport since 1951 · Environment Canada records, via NOAA · analysis: True West Canada"))
add(WT("6.0", "if you live there"), lambda st: PH("prairie", z=(1.0, 1.10), over=W_(st, (WT("6.0", "not a disaster"), "NOT A DISASTER.", 120, WH), (WT("6.0", "that's january"), "THAT’S JANUARY.", 150, YEL))))
add(WT("6.0", "just check"), lambda st: PH("heater", z=(1.0, 1.12), over=words([(.15, "CHECK THE BLOCK HEATER", 120, YEL)])))
# ================================================================ 7 back to Edmonton
PEA, PUR = "#F5B470", "#8E5BD0"
add(P("7.0"), lambda st: PH("edmsky", z=(1.0, 1.12), over=W_(st, (.1, "BACK TO EDMONTON", 130, WH), (WT("7.0", "january of"), "JANUARY 2024", 150, YEL))))
add(WT("7.0", "that december"), lambda st: EdmLine([(WT("7.0", "eight above") - st, "2023-12-28")], [(WT("7.0", "more than six") - st, "2023-12-20", 10, "December: 6½° above normal", 420, -26, "lm", PEA, "#0F1C2E"), (WT("7.0", "eight above") - st, "2023-12-28", 8.2, "December 28: +8", 60, 104, "lm", YEL, "#0F1C2E")]))
add(P("7.1"), lambda st: TempSay("202401", [(0, 62, -118, 4600), (WT("7.1", "on january fifth") - st, 56.5, -115, 3300)], [(0, D_(2024, 1, 8)), (WT("7.1", "on january fifth") - st, D_(2024, 1, 11, 12))], leg=False, on="west", title="THE HIGH ARRIVES", sub="Real temperatures, hour by hour", say=lambda im, t, dur: (big_text(im, "“AN ARCTIC RIDGE", 60, 838, 96, WH, fade(t, WT("7.1", "an arctic ridge") - st, .2)), big_text(im, "OF HIGH PRESSURE”", 60, 938, 96, WH, fade(t, WT("7.1", "an arctic ridge") - st + .3, .2)), put(im, T("Environment Canada, in CBC News, January 13, 2024", BOLD, 38, YEL, halo="#04090F", hw=5), 64, 1016, fade(t, WT("7.1", "an arctic ridge") - st + .5, .2), "lm"))))
add(WT("7.1", "on january fifth"), lambda st: EdmLine([(WT("7.1", "minus three") - st, "2024-01-05"), (WT("7.1", "one week later") - st + .1, "2024-01-05"), (WT("7.1", "minus thirty four") - st, "2024-01-12")], [(WT("7.1", "minus three") - st, "2024-01-05", -3.2, "January 5: −3", 0, -110, "mm", PEA, "#0F1C2E"), (WT("7.1", "minus thirty four") - st, "2024-01-12", -34.4, "January 12, warmest: −34", 40, -14, "lm", YEL, "#0F1C2E")], start="2023-12-28"))
add(WT("7.1", "the coldest was"), lambda st: PH("frost", z=(1.0, 1.12), dark=.15, over=W_(st, (WT("7.1", "minus forty five"), "−45.9 °C", 260, WH), (.1, "EDMONTON INTERNATIONAL AIRPORT, JANUARY 12, 2024", 46, CREAM))))
add(WT("7.1", "the same cold reached"), lambda st: TempSay("202401", [(0, 53.5, -117, 2700), (3, 50.6, -121.5, 1700)], [(0, D_(2024, 1, 12, 6)), (3.4, D_(2024, 1, 13, 14))], leg=False, on="west", say=lambda im, t, dur: big_text(im, "VANCOUVER TOO", 60, 960, 150, YEL, fade(t, WT("7.1", "vancouver") - st - .3, .2))))
add(WT("7.1", "and all of this"), lambda st: V.Daily("edm24", "THE WARMEST WINTER IN CANADA’S RECORDS", "Edmonton, day by day, 2023–24 (daily average)", t0=.0, legs=((WT("7.1", "canada's records") - st + .3, 1.0),), notes=((.9, "2024-01-13", -38, "January 12: −45.9 overnight", "#7A3FC0", 60, 0, "lm"),)))
add(P("7.2"), lambda st: Phone("night", .1, WT("7.2", "an emergency alert") - st))
add(WT("7.2", "that night"), lambda st: Grid5(WT("7.2", "ten megawatts") - st, WT("7.2", "more than twelve") - st))
def _lights(st): f = Flicker("night", .1, 1.0, back=True, z=(1.10, 1.0)); f.after = words([(.2, "PEOPLE SWITCHED THINGS OFF", 102, WH)]); return f
add(P("7.3"), _lights)
add(WT("7.3", "within about an"), lambda st: Up404(.2, WT("7.3", "four hundred") - st + .2))
add(WT("7.3", "and the lights stayed"), lambda st: PH("night", z=(1.0, 1.08), over=words([(.1, "THE LIGHTS STAYED ON", 150, YEL)])))
add(P("7.4"), lambda st: EdmLine([(WT("7.4", "ten above") - st, "2024-01-30")], [(WT("7.4", "ten above") - st, "2024-01-30", 10.4, "January 30: +10", -40, -30, "rm", YEL, "#0F1C2E"), (WT("7.4", "fifty six") - st, "2024-01-17", -42, "56° warmer in 18 days", 60, 0, "lm", WH, "#0F1C2E")], start="2024-01-13"))
# ================================================================ 8 could it happen again
add(P("8.0"), lambda st: PH("again", z=(1.0, 1.10), over=W_(st, (.1, "COULD IT HAPPEN AGAIN?", 130, WH), (WT("8.0", "it could"), "IT COULD.", 130, YEL))))
add(WT("8.0", "somewhere on the prairies"), lambda st: TagMap("ONE OF THE THREE BRUTAL ONES", "run5b", [(0, 57.5, -113, 4500), (4.5, 53, -109, 3000)], [(0, D_(2027, 1, 10)), (4.4, D_(2027, 1, 17))], on="west", leg=False, credit=NOT_))
add(WT("8.0", "shows up in"), lambda st: Count("drift", 3, "3 of 31", "about 1 in 10", WT("8.0", "three of the") - st, col=VIO, head_="A BRUTAL PRAIRIE WEEK"))
add(WT("8.0", "in one of them"), lambda st: PH("sask", z=(1.0, 1.10), dark=.1, over=W_(st, (WT("8.0", "saskatoon averages"), "SASKATOON, JANUARY 13–19", 76, WH), (WT("8.0", "minus twenty nine"), "−29 °C ON AVERAGE", 150, YEL), (WT("8.0", "that's one version"), "ONE VERSION, NOT THE FORECAST", 90, CREAM))))
def _fade(st):
    a, b = WT("8.1", "it has slipped") - st, WT("8.1", "down to three") - st + .25; return Fading([WT("8.1", "eight versions") - st] + [a + (b - a) * k / 4 for k in range(5)], 9)
add(P("8.1"), _fade)
add(WT("8.1", "before that night"), lambda st: Boards(.0, WT("8.1", "in fourteen") - st - .4, .4))
add(WT("8.1", "that was a loud"), lambda st: Waves(.05, WT("8.1", "this is a whisper") - st))
add(P("8.2"), lambda st: Wind("pv", [(0, 80, -98, 12500), (6, 86, -100, 9800)], lo=80, hi=280, title="THE POLAR VORTEX", sub="The real wind about 30 km up, December 23, 2026", credit="Wind at 10 hPa: NOAA GEFS analysis, 23 Dec 2026 (public domain) · map: True West Canada, Natural Earth"))
add(WT("8.2", "in eleven"), lambda st: Rings(.0, .35))
add(WT("8.2", "but after past"), lambda st: Small("sundogs", WT("8.2", "less than one") - st, WT("8.2", "than in winters") - st))
# ================================================================ 9 can you trust it
add(P("9.0"), lambda st: SixWinters("trail", .3))
add(WT("9.0", "start with why"), lambda st: PH("sky", z=(1.0, 1.05), over=W_(st, (WT("9.0", "thirty one"), "WHY 31?", 190, YEL), (WT("9.0", "nobody can measure"), "NOBODY CAN MEASURE THE WHOLE SKY", 84, WH))))
add(WT("9.0", "so noaa starts"), lambda st: Flat("Saskatoon", "31 STARTS, ALMOST THE SAME", .1, max(2.5, WT("9.0", "when they agree") - st), lo=-38, hi=10))
add(WT("9.0", "when they agree"), lambda st: Flat("Vancouver", "WHEN THEY AGREE", -4, 1, tag=("A SIGNAL", WT("9.0", "a signal") - st, 1400, 800)))
add(WT("9.0", "when they split"), lambda st: Flat("Saskatoon", "WHEN THEY SPLIT", -4, 1, lo=-38, hi=10, tag=("A COIN FLIP", WT("9.0", "a coin flip") - st, 1400, 330)))
add(P("9.1"), lambda st: Card78(WT("9.1", "we took") - st, max(2.2, WT("9.1", "thirteen cities") - WT("9.1", "we took")), WT("9.1", "seventy eight") - st))
add(P("9.2"), lambda st: Report((.05, WT("9.2", "when almost") - st, WT("9.2", "and eighteen times") - st), (WT("9.2", "four times") - st, WT("9.2", "sixteen times") - st, WT("9.2", "zero times") - st), WT("9.2", "less than one") - st))
add(P("9.3"), lambda st: PH("valley", z=(1.0, 1.10), over=W_(st, (.1, "A SMALL TEST.", 130, WH), (WT("9.3", "it's not a promise"), "NOT A PROMISE.", 130, YEL))))
add(WT("9.3", "but this year"), lambda st: Mild8([WT("9.3", w) - st for w in ("halifax", "saint john's", "vancouver", "toronto", "yellowknife", "montreal", "ottawa and", "winnipeg")]))
add(P("9.4"), lambda st: Years(-3, .1))
add(WT("9.4", "on this date"), lambda st: NoneBars(WT("9.4", "on this date") - st, WT("9.4", "more than four") - st, WT("9.4", "it's ten") - st, WT("9.4", "of twenty twenty three") - st))
# ================================================================ 10 our call
add(P("10.0"), lambda st: PH("skroad", z=(1.0, 1.10), over=W_(st, (WT("10.0", "three weeks out"), "THREE WEEKS OUT?", 110, CREAM), (WT("10.0", "these are odds"), "ODDS,", 150, YEL), (WT("10.0", "and not promises"), "NOT PROMISES", 150, WH))))
add(P("10.1"), lambda st: MidMap([(0, 60, -96, 6900), (7, 58, -97, 6200)], .1, WT("10.1", "after that") - st, D(2027, 1, 1), D(2027, 1, 10), leg=False, extra=lambda g, im, t, dur: big_text(im, "MILDER, COAST TO COAST", W / 2, H - 120, 130, WH, fade(t, WT("10.1", "milder than") - st, .2), "mm")))
add(WT("10.1", "after that"), lambda st: Recap(WT("10.1", "long odds") - st, WT("10.1", "about one in three") - st, WT("10.1", "a coin flip") - st))
add(P("10.2"), lambda st: PH("winnipeg2", z=(1.0, 1.08), over=W_(st, (.05, "IS WINTER OVER?", 150, WH), (WT("10.2", "no"), "NO.", 150, YEL))))
add(WT("10.2", "bill merryfield"), lambda st: Quote5("winnipeg2", "BILL MERRYFIELD", "Research scientist, Environment Canada · CBC News, December 8, 2026", "not an indication to put away the winter jacket by any means", WT("10.2", "not an indication") - st, WT("10.2", "any means") - st + .3, z=(1.08, 1.0)))
add(P("10.3"), lambda st: DatePage("sundogs", "DECEMBER", "31", "NOAA updates its January outlook", .1, .6))
add(WT("10.3", "if the odds move"), lambda st: LadderBig(13, -1, 99))
add(P("10.4"), lambda st: Everyone(.05, 1.2, q="COLD: BRING IT, OR STAY AWAY?", t_q=WT("10.4", "do you want") - st))
add(PARA["10.4"]["end"] + 2.6, lambda st: End5(.3))
def build():
    out = []; S = sorted(SHOTS, key=lambda x: x[0])
    for i, (t, fn) in enumerate(S): v = fn(t); v._start = t; v._end = S[i+1][0] if i+1 < len(S) else TOTAL; out.append(v)
    return out
if __name__ == "__main__":
    L = build(); d = [v._end - v._start for v in L]; print(len(L), "shots; total", TOTAL, "; average", round(sum(d)/len(d), 1), "shortest", sorted(round(x, 1) for x in d)[:6], "longest", sorted((round(x, 1) for x in d), reverse=True)[:8])
    for i, v in enumerate(L): print(f"{i:02d} {v._start:7.2f} {v._end - v._start:5.1f}s {type(v).__name__} {getattr(v, 'key', '') or ''} {getattr(v, 'city', '') or ''}")
