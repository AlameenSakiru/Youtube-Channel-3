"""More facts for the longer script, from the NOAA run of 27 December 2026 (31 versions, each city corrected with its own recent error): thaw weeks, the coldest and the mildest versions, the last week of January."""
import json, sys, os, datetime as dt, statistics as st
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, "/home/user/Youtube-Channel-3/research/videos/07_january_outlook/data")
from past_winters import DATA
R = sys.argv[1] if len(sys.argv) > 1 else "20261227"; B = json.load(open(f"{H}/gefs_cities_{R}.json")); D = dt.date; J = [D(2027, 1, 1) + dt.timedelta(k) for k in range(30)]; nor = lambda c, d: DATA[c][1][min(d.timetuple().tm_yday, 365)]
C = ("Halifax", "St. John's", "Vancouver", "Toronto", "Yellowknife", "Montreal", "Ottawa", "Winnipeg", "Whitehorse", "Edmonton", "Calgary", "Regina", "Saskatoon"); PR = ("Calgary", "Edmonton", "Saskatoon", "Regina")
W = lambda c, i, f: [(st.mean(f(c, i, d) for d in J[k:k + 7]), J[k]) for k in range(24)]; an = lambda c, i, d: B[f"{c}|{d}"][i]; ab = lambda c, i, d: B[f"{c}|{d}"][i] + nor(c, d)
print("versions of 31 with: a week 5+ above normal | a week that averages above 0 C | the same after January 10 | middle January average against normal")
for c in C: print(f"{c:12} {sum(max(W(c, i, an))[0] >= 5 for i in range(31)):3} {sum(max(W(c, i, ab))[0] > 0 for i in range(31)):4} {sum(max(w for w in W(c, i, ab) if w[1] >= D(2027, 1, 11))[0] > 0 for i in range(31)):4}   {st.median(st.mean(an(c, i, d) for d in J) for i in range(31)):+.1f}   versions whose January is milder than normal: {sum(st.mean(an(c, i, d) for d in J) > 0 for i in range(31))}")
print("\nlast week, January 24-30, middle forecast against normal:", {c: round(st.median(st.mean(an(c, i, d) for d in J[23:30]) for i in range(31)), 1) for c in C})
print("\nbrutal versions (a Prairie week 10+ below normal):")
for i in range(31):
    q = min((W(c, i, an) and min(W(c, i, an)) + (c,)) for c in PR)
    if q[0] <= -10: c, k = q[2], q[1]; print(f"  version {i}: {c} from {k:%b %d}, {q[0]:+.1f} against normal, averaging {st.mean(ab(c, i, k + dt.timedelta(n)) for n in range(7)):.0f} C; other cities' coldest weeks", {x: (round(min(W(x, i, an))[0], 1), f"{min(W(x, i, an))[1]:%b %d}") for x in C if x != c})
m = max(range(31), key=lambda i: min(min(W(c, i, an))[0] for c in PR)); print("mildest version for the Prairies:", m, {c: (round(min(W(c, m, an))[0], 1), round(st.mean(an(c, m, d) for d in J), 1), round(max(ab(c, m, d) for d in J), 1)) for c in PR})
print("\nevery cold week by region: versions with one in", {n: sum(any(min(W(c, i, an))[0] <= -5 for c in g) for i in range(31)) for n, g in (("none of the 13 cities", ()), ("Ontario + Quebec", ("Toronto", "Ottawa", "Montreal")), ("the four Alberta and Saskatchewan cities", PR), ("any of 13", C))})
