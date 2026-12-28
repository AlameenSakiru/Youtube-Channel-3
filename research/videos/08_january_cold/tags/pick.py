"""Chooses the tags. Every tag must be (1) typed by Canadians: YouTube itself offers it, (2) answered by YouTube with Canadian winter weather (at least 75% of the first page), (3) something this video really shows. Then: the sooner YouTube offers it, the more often small new videos get onto its first page, and the less it repeats another tag, the better. Three ways of weighing are tried; tags that all three choose are the safest."""
import json, re, sys, os
from analyse import D, row, pos, load
from winnable import small
L = load("letters.json")
NOTOURS = re.compile(r"today|snow|storm|network|environment canada|coldest|how cold|2023|2024|2025|live|news|vlog|alert|warning|long range|almanac|atlantic|nova scotia|prairie weather|^winter in canada|^canada weather$|^(edmonton|calgary|winnipeg|regina|saskatoon|toronto|quebec|bc|ontario|manitoba|alberta|saskatchewan) weather$|^(edmonton|winnipeg|regina|saskatoon) winter$|canada weather$")      # wants today's weather, snow, a tour, or something the video does not give
UNIT = re.compile(r"^(canada|canadian|alberta|saskatchewan|manitoba|ontario|quebec|bc|british columbia|toronto|montreal|ottawa|vancouver|edmonton|calgary|winnipeg|western canada|eastern canada|el nino|polar vortex|winter|super el nino|cold|southern ontario)\b ?")
def first(q): m = UNIT.match(q); return len(m.group(0)) if m else 0
top = {q: [x["video_id"] for x in o["videos"][:12]] for q, o in D.items()}; sim = lambda a, b: len(set(top[a]) & set(top[b])) / max(1, min(len(top[a]), len(top[b])))
cost = lambda t: len(t) + (2 if " " in t else 0) + 1      # quotation marks around tags with spaces, and commas, count too
length = lambda T: sum(map(cost, T)) - 1
C = {}
for q in D:
    if not D[q]["videos"] or NOTOURS.search(q) or not L.get(q): continue
    o = row(q)
    if o["typed"] and o["fit"] >= .75: C[q] = dict(o, small=len(small(q)), letters=L[q], beyond=max(1, L[q] - first(q)))
WAYS = {"popular first": lambda c: 3 / c["beyond"] ** .5 * (1 + .15 * c["small"]), "open doors first": lambda c: 1 / c["beyond"] ** .25 * (1 + .8 * c["small"]), "audience first": lambda c: 1 / c["beyond"] ** .4 * (1 + .3 * c["small"]) * (1 + min(c["indmed"], 1e5) / 5e4)}
CAP = [(re.compile("el nino"), 3), (re.compile("polar vortex"), 1)]      # small parts of the video get few tags
room = lambda T, q: all(not r.search(q) or sum(bool(r.search(t)) for t in T) < n for r, n in CAP)
def search(way, limit=500):
    V = {q: way(c) * c["fit"] for q, c in C.items()}; total = lambda T: sum(v * max([sim(q, t) if sim(q, t) >= .34 else 0 for t in T] + [0]) for q, v in V.items()); T = []
    while True:
        base = total(T); opt = [x for x in (((total(T + [q]) - base) / cost(q) ** .8, q) for q in C if q not in T and room(T, q) and length(T + [q]) <= limit) if x[0] > 1e-9]
        if not opt: return T
        T.append(max(opt)[1])
if __name__ == "__main__":
    print(len(C), "searches pass all three tests"); R = {n: search(w) for n, w in WAYS.items()}; import collections; K = collections.Counter(t for T in R.values() for t in T)
    for n, T in R.items(): print(f"\n{n}: {len(T)} tags, {length(T)} characters\n  " + ", ".join(T))
    print("\nchosen by all three:", ", ".join(q for q, k in K.items() if k == 3)); print("by two:", ", ".join(q for q, k in K.items() if k == 2)); print()
    for q, c in sorted(C.items(), key=lambda x: (-K[x[0]], x[1]["beyond"])): print(f"{q:36} ways {K[q]} | letters {c['letters']:2} (beyond first word {c['beyond']:2}) | fits {c['fit']:4.0%} | small new in first ten {c['small']} | small channels typical {c['indmed']:>7,}")
