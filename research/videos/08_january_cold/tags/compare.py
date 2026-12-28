"""Old tags, the numbers' own picks and the final list side by side."""
import re, json
from pick import C, WAYS, search, sim, length, D, row
from winnable import small
from analyse import pos, CA, W
OLD = "canada winter forecast, canada winter forecast 2027, canada weather in january, january 2027 weather, weather forecast january 2027, canada winter weather forecast, canada winter prediction, alberta winter forecast, saskatchewan winter, saskatchewan weather forecast, manitoba winter forecast, ontario winter forecast 2027, bc winter forecast, polar vortex canada, polar vortex 2026 canada, el nino canada 2027, el nino canada winter, canada warm winter, cold weather in canada".split(", ")
B = "canada weather in january, canada winter forecast 2027, canada winter weather forecast, canada winter prediction, canada warm winter, alberta winter forecast, saskatchewan winter 2026, saskatchewan weather forecast, manitoba winter forecast, ontario winter forecast 2027, quebec winter forecast, bc winter forecast, western canada weather forecast, toronto winter forecast, ottawa winter predictions, canada polar vortex, el nino canada, el nino western canada, el nino alberta".split(", ")
def value(T, way): return sum(way(c) * c["fit"] * max([sim(q, t) if sim(q, t) >= .34 else 0 for t in T] + [0]) for q, c in C.items())
def cover(T): return sum(any(sim(q, t) >= .5 for t in T) for q in C)
if __name__ == "__main__":
    best = {n: value(search(w), w) for n, w in WAYS.items()}; print(len(C), "useful searches")
    for n, T in (("OLD", OLD), ("NEW", B)):
        bad = [t for t in T if row(t)["fit"] < .75 or not row(t)["typed"]]; doors = sum(len(small(t)) > 0 for t in T)
        print(f"{n}: {len(T)} tags, {length(T)} characters | covers {cover(T)} of {len(C)} | small new videos on the first page for {doors} of {len(T)} tags | not Canadian weather or not typed: {bad} | share of the best possible score: " + ", ".join(f"{k} {value(T, w) / best[k]:.0%}" for k, w in WAYS.items()))
        words = {x for t in T for x in t.split()}; print("   words:", len(words))
