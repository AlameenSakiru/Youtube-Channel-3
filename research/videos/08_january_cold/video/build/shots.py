"""The storyboard: every shot starts on a spoken word."""
import json, re, difflib, datetime as dt
from base import *
from scenes import *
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
_alt = {"halifax": "atlantic", "stjohns": "atlantic", "vancouver": "vanbay", "tostreet": "toronto", "rink": "toronto", "yellowknife": "yukon", "winnipeg": "sask", "whitehorse": "yukon2", "edmonton": "edmsky", "calgary": "cgy16a", "saskatoon": "bench", "heater": "frost", "storm": "vanrain", "jacket": "ottawa", "mild": "cgy16b", "prairie": "skroad", "again": "trail"}
K = lambda k: k if k in PHOTO else _alt[k]
def PH(key, **kw): return Photo(K(key), **kw)
STOPS = {}      # when each city lights up on the ladder
def rung(city, pid, phrase, key, odds=None, occ=0, at=None, **kw):
    t = at if at is not None else WT(pid, phrase, occ); STOPS[city] = t + .12; add(t, lambda st: Rung(city, K(key), t_odds=(odds - st) if odds is not None else .55, **kw))

# ================================================================ 1 the answer
add(0.0, lambda st: Opening(WT("1.0", "lost its cold start")))
add(WT("1.0", "and after that"), lambda st: CoinFlip(max(.2, WT("1.0", "real cold") - st), WT("1.0", "alberta and") - st))
add(P("1.1"), lambda st: Sky(WT("1.1", "the american") - st))
add(WT("1.1", "runs the same"), lambda st: Wall(-.35, WT("1.1", "six of them") - st, WT("1.1", "two days later") - st + .35))
add(P("1.2"), lambda st: Split(WT("1.2", "in two cities") - st, WT("1.2", "half of them") - st))
add(WT("1.2", "so let's climb it"), lambda st: Tower(.25, WT("1.2", "find your city") - st - .2, WT("1.2", "find your city") - st))
add(WT("1.2", "and near the top"), lambda st: Flicker("night", max(.6, WT("1.2", "nearly turned out") - st), 1.3, z=(1.0, 1.10)))
# ================================================================ 2 the climb
add(P("2.0"), lambda st: ColdWeek(.1, WT("2.0", "seven days") - st, WT("2.0", "at least five") - st))
def pair(at, pid, a, b, ka, kb, ta, tb, oa, ob, coin=None):
    STOPS[a], STOPS[b] = ta + .05, tb + .05; add(at, lambda st: Pair((a, b), (K(ka), K(kb)), (ta - st, tb - st), (oa - st, ob - st), (coin - st) if coin else None))
pair(P("2.1"), "2.1", "Halifax", "St. John's", "halifax", "stjohns", WT("2.1", "halifax and"), WT("2.1", "saint john's"), WT("2.1", "zero"), WT("2.1", "zero") + .12)
add(WT("2.1", "environment canada says"), lambda st: Storm(WT("2.1", "closer to the freezing") - st, WT("2.1", "snow rain") - st))
rung("Vancouver", "2.2", "vancouver", "vancouver", at=P("2.2"), odds=WT("2.2", "one chance"))
add(WT("2.2", "it stays near"), lambda st: Flat("Vancouver", "VANCOUVER HARDLY MOVES", .05, 2.0, tag=("about 5°, week after week", WT("2.2", "week after") - st, 1250, 800)))
rung("Toronto", "2.3", "toronto", "toronto", at=P("2.3"), odds=WT("2.3", "one in fifteen"))
add(WT("2.3", "it should average"), lambda st: PH("tostreet", z=(1.0, 1.0), over=words([(WT("2.3", "right around") - st, "THIS WEEK: ABOUT 0 °C", 140, "#FFFFFF"), (WT("2.3", "right around") - st + .7, "right around freezing", 70, YEL)])))
add(WT("2.3", "and about one degree"), lambda st: MidMap([(0, 46.5, -81, 2700), (4, 44.2, -79.6, 1500)], 0, 5, D(2027, 1, 4), D(2027, 1, 10), marks=[dict(lat=43.68, lon=-79.63, name="Toronto, January 4–10", val="+1 °C", sub="average of day and night · normal: −4°", t=.25, side="r", dy=70, col=HOT, k=1.6)]))
add(WT("2.3", "that's not rink"), lambda st: PH("rink", z=(1.02, 1.12), over=words([(.15, "NOT RINK WEATHER", 150, YEL)])))
rung("Yellowknife", "2.4", "yellowknife", "yellowknife", at=P("2.4"), odds=WT("2.4", "the same"))
add(WT("2.4", "it should be averaging"), lambda st: Thermos(K("yellowknife"), [("NORMAL", -24, ICE, WT("2.4", "minus twenty four") - st - .3), ("NOW", -11, HOT, WT("2.4", "it's closer") - st)], "YELLOWKNIFE", "average for the week of December 28 to January 3", note="13° above normal", t_note=WT("2.4", "minus eleven") - st + .2))
pair(P("2.5"), "2.5", "Montreal", "Ottawa", "montreal", "ottawa", WT("2.5", "montreal"), WT("2.5", "ottawa one"), WT("2.5", "one in ten"), WT("2.5", "one in eight"))
def _east(st):
    c = lambda la, lo, n, v, s, t, side, **k: dict(lat=la, lon=lo, name=n, val=v, sub=s, t=t, side=side, col=HOT, k=1.45, **k); a, b = WT("2.5", "both should") - st, WT("2.5", "normal is minus") - st
    return MidMap([(0, 48.5, -80, 3300), (4, 46.3, -76.5, 1900)], 0, 6, D(2027, 1, 1), D(2027, 1, 10), marks=[c(45.47, -73.74, "Montréal", "−3°", "normal: −8°", a + .3, "r"), c(45.32, -75.67, "Ottawa", "−3°", "normal: −9°", a + .5, "l")])
add(WT("2.5", "both should"), _east)
if "mtltraffic" in PHOTO:
    add(WT("2.5", "and if a cold week"), lambda st: PH("mtltraffic", z=(1.0, 1.0), over=words([(.1, "IF A COLD WEEK", 130, "#FFFFFF"), (.35, "REACHES THE EAST…", 130, YEL)])))
    add(WT("2.5", "it comes later"), lambda st: CalDots("start_east", "TORONTO, OTTAWA, MONTRÉAL", "the day a cold week starts, in the forecasts that have one", .0, .9, .12, clear=10))
else: add(WT("2.5", "and if a cold week"), lambda st: CalDots("start_east", "TORONTO, OTTAWA, MONTRÉAL", "the day a cold week starts, in the forecasts that have one", .05, WT("2.5", "it comes later") - st, .12, clear=10))
add(P("2.6"), lambda st: LadderBig(7, .05, WT("2.6", "six to go") - st))
add(WT("2.6", "these odds move"), lambda st: Moves(.0, 2.1, WT("2.6", "subscribe") - st))
rung("Winnipeg", "2.7", "winnipeg", "winnipeg", at=P("2.7"), odds=WT("2.7", "one in six"))
add(WT("2.7", "this new year's"), lambda st: Rank(.1, "Winnipeg", WT("2.7", "ten degrees") - st, WT("2.7", "only yellowknife") - st))
add(WT("2.7", "this is the winter"), lambda st: Ocean([(0, 12, -158, 18200), (5, 3, -138, 13800)], [(0.1, 0), (3.0, 29)], title="THE STRONGEST EL NIÑO SINCE 1950", sub="World Meteorological Organization, December 2026", leg=False))
add(WT("2.7", "and that usually"), lambda st: PH("mild", z=(1.02, 1.12), over=words([(.1, "USUALLY MILDER", 140, YEL), (WT("2.7", "western and central") - st, "in western and central Canada", 78, "#FFFFFF")])))
rung("Whitehorse", "2.8", "whitehorse", "whitehorse", at=P("2.8"), odds=WT("2.8", "one in four")); rung("Edmonton", "2.8", "edmonton one", "edmonton", odds=WT("2.8", "one in three")); rung("Calgary", "2.8", "calgary", "deice" if "deice" in PHOTO else "calgary", odds=WT("2.8", "a little over"))
pair(P("2.9"), "2.9", "Regina", "Saskatoon", "regina", "saskatoon", WT("2.9", "regina"), WT("2.9", "saskatoon"), WT("2.9", "one in two"), WT("2.9", "one in two") + .12, WT("2.9", "a coin flip"))
add(WT("2.9", "you wouldn't guess"), lambda st: Pano("saskatoon", .22, .60, over=words([(.1, "YOU WOULDN’T", 130, "#FFFFFF"), (.25, "GUESS IT TODAY", 130, YEL)])))
add(WT("2.9", "this new year's"), lambda st: Thermos(K("saskatoon"), [("THIS WEEK", -8, HOT, .15), ("NORMAL", -15, ICE, WT("2.9", "normal is") - st)], "SASKATOON", "average for the week of December 28 to January 3", lo=-26, hi=6))
LADDER_ON = (P("2.1"), WT("2.9", "you wouldn't guess")); LADDER_OFF = [(WT("2.6", "seven cities") - .2, P("2.7"))]
# ================================================================ 3 if the coin lands on cold
add(P("3.0"), lambda st: CoinLand("commute", WT("3.0", "cold") - st + .25))
add(WT("3.0", "in past januarys"), lambda st: TagMap("ONE OF THE 31 FORECASTS", "run5", [(0, 57.5, -113, 4500), (4, 53, -109, 3000)], [(0, D_(2027, 1, 9)), (3.6, D_(2027, 1, 16))], on="west", leg=False, credit="One of NOAA’s 31 GEFS runs of Dec 27, 2026 (public domain): not a prediction, one possibility · map: True West Canada, Natural Earth"))
add(WT("3.0", "calgary a night"), lambda st: Thermos("frost", [("CALGARY", -25, ICE, .1), ("REGINA", -32, ICE, WT("3.0", "regina") - st), ("EDMONTON", -34, ICE, WT("3.0", "edmonton") - st), ("SASKATOON", -35, ICE, WT("3.0", "saskatoon") - st)], "THE COLDEST NIGHT", "usual low in a cold January week like that, since 1951", lo=-44, hi=0, dark=.5, credit="Middle of 16 to 25 past cold (not brutal) January weeks at each airport since 1951 · Environment Canada records, via NOAA · analysis: True West Canada"))
add(WT("3.0", "if you live there"), lambda st: PH("prairie", z=(1.0, 1.10), over=words([(WT("3.0", "not a disaster") - st, "NOT A DISASTER.", 120, "#FFFFFF"), (WT("3.0", "that's january") - st, "THAT’S JANUARY.", 150, YEL)])))
add(WT("3.0", "just check"), lambda st: PH("heater", z=(1.0, 1.12), over=words([(.15, "CHECK THE BLOCK HEATER", 120, YEL)])))
add(P("3.1"), lambda st: CalDots("start_prairies", "IF IT COMES, WHEN?", "first day of the cold week, in the 18 forecasts that bring one to Alberta or Saskatchewan", .05, .3, .06, band=(11, 18), t_band=WT("3.1", "around the middle") - st))
# ================================================================ 4 back to Edmonton
add(P("4.0"), lambda st: TempMap("202401", [(0, 60, -115, 4400), (4.4, 54.2, -113.2, 2500)], [(0, D_(2024, 1, 8)), (4.4, D_(2024, 1, 12, 15))], leg=False, on="west", title="BACK TO JANUARY 2024", sub="The real cold, hour by hour"))
add(WT("4.0", "the airport hit"), lambda st: PH("frost", z=(1.0, 1.12), dark=.15, over=words([(WT("4.0", "minus forty five") - st, "−45.9 °C", 260, "#FFFFFF"), (.1, "EDMONTON INTERNATIONAL AIRPORT, JANUARY 12, 2024", 46, CREAM)])))
add(WT("4.0", "in the middle of"), lambda st: V.Daily("edm24", "THE WARMEST WINTER IN CANADA’S RECORDS", "Edmonton, day by day, 2023–24 (daily average)", t0=.0, legs=((WT("4.0", "canada's records") - st + .3, 1.0),), notes=((.9, "2024-01-13", -38, "January 12: −45.9 overnight", "#7A3FC0", 60, 0, "lm"),)))
add(P("4.1"), lambda st: Phone("night", .1, WT("4.1", "an emergency alert") - st))
add(WT("4.1", "that night"), lambda st: Grid5(WT("4.1", "ten megawatts") - st, WT("4.1", "more than twelve") - st))
add(WT("4.1", "people switched"), lambda st: _lights(st))
def _lights(st): f = Flicker("night", .1, 1.0, back=True, z=(1.10, 1.0)); f.after = words([(WT("4.1", "and the lights stayed") - st, "THE LIGHTS STAYED ON", 150, YEL)]); return f
add(P("4.2"), lambda st: PH("again", z=(1.0, 1.10), over=words([(.1, "COULD IT HAPPEN AGAIN?", 130, "#FFFFFF"), (WT("4.2", "it could") - st, "IT COULD.", 130, YEL)])))
add(WT("4.2", "somewhere on the prairies"), lambda st: TagMap("ONE OF THE THREE BRUTAL ONES", "run5b", [(0, 57.5, -113, 4500), (4.5, 53, -109, 3000)], [(0, D_(2027, 1, 10)), (4.4, D_(2027, 1, 17))], on="west", leg=False, credit="One of NOAA’s 31 GEFS runs of Dec 27, 2026 (public domain): not a prediction, one possibility · map: True West Canada, Natural Earth"))
add(WT("4.2", "shows up in"), lambda st: Boards(WT("4.2", "three of the") - st - .3, WT("4.2", "in fourteen") - st - .4, WT("4.2", "but more than") - st))
add(WT("4.2", "that was a loud"), lambda st: Waves(.05, WT("4.2", "this is a whisper") - st))
add(P("4.3"), lambda st: Wind("pv", [(0, 80, -98, 12500), (6, 86, -100, 9800)], lo=80, hi=280, title="THE POLAR VORTEX", sub="The real wind about 30 km up, December 23, 2026", credit="Wind at 10 hPa: NOAA GEFS analysis, 23 Dec 2026 (public domain) · map: True West Canada, Natural Earth"))
add(WT("4.3", "in eleven"), lambda st: Rings(.0, .35))
add(WT("4.3", "but after past"), lambda st: Small("sundogs", WT("4.3", "less than one") - st, WT("4.3", "than in winters") - st))
# ================================================================ 5 our call
add(P("5.0"), lambda st: Flat("Saskatoon", "31 FORECASTS FOR SASKATOON", .1, 3.0, lo=-38, hi=10, tag=("ODDS, NOT PROMISES", WT("5.0", "odds") - st, 640, 330)))
add(P("5.1"), lambda st: MidMap([(0, 60, -96, 6900), (7, 58, -97, 6200)], .1, WT("5.1", "after that") - st, D(2027, 1, 1), D(2027, 1, 10), leg=False, extra=lambda g, im, t, dur: big_text(im, "MILDER, COAST TO COAST", W / 2, H - 120, 130, "#FFFFFF", fade(t, WT("5.1", "milder than") - st, .2), "mm")))
add(WT("5.1", "after that"), lambda st: Recap(WT("5.1", "long odds") - st, WT("5.1", "about one in three") - st, WT("5.1", "a coin flip") - st))
add(P("5.2"), lambda st: PH("jacket", z=(1.0, 1.08), over=words([(.05, "IS WINTER OVER?", 150, "#FFFFFF"), (WT("5.2", "no") - st, "NO.", 150, YEL)])))
add(WT("5.2", "jennifer smith"), lambda st: Quote5(K("jacket"), "JENNIFER SMITH", "Environment Canada, on the mild winter outlook · CBC News, December 8, 2026", "not an indication to put away the winter jacket by any means", WT("5.2", "not an indication") - st, WT("5.2", "any means") - st + .3, z=(1.08, 1.0)))
add(P("5.3"), lambda st: DatePage("sundogs", "DECEMBER", "31", "NOAA updates its January outlook", .1, .6))
add(WT("5.3", "if the odds move"), lambda st: Everyone(.05, .9, q="COLD: BRING IT, OR STAY AWAY?", t_q=WT("5.4", "do you want") - st))
add(PARA["5.4"]["end"] + 1.6, lambda st: End5(.3))
def build():
    out = []; S = sorted(SHOTS, key=lambda x: x[0])
    for i, (t, fn) in enumerate(S): v = fn(t); v._start = t; v._end = S[i+1][0] if i+1 < len(S) else TOTAL; out.append(v)
    return out
if __name__ == "__main__":
    L = build(); d = [v._end - v._start for v in L]; print(len(L), "shots; total", TOTAL, "; average", round(sum(d)/len(d), 1), "shortest", sorted(round(x, 1) for x in d)[:6], "longest", sorted((round(x, 1) for x in d), reverse=True)[:8])
    for i, v in enumerate(L): print(f"{i:02d} {v._start:7.2f} {v._end - v._start:5.1f}s {type(v).__name__} {getattr(v, 'key', '') or ''} {getattr(v, 'city', '') or ''}")
