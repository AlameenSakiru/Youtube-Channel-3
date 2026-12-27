import re, statistics as st, collections, io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import titles_test as T
R = T.R; J = re.compile(r"\bjust\b|about to|finally|update", re.I); S = T.W.SEASON; C = re.compile(r"\bcanada", re.I); NUM = re.compile(r"\d"); Q = re.compile(r"\?")
G = collections.defaultdict(list)
for t, v, x, n in R: G[n].append((t, v))
print(len(R), "videos,", len(G), "channels")
def sign(name, f, lo=2):
    w = l = 0; det = []
    for n, L in G.items():
        a = [v for t, v in L if f(t)]; b = [v for t, v in L if not f(t)]
        if len(a) >= lo and len(b) >= lo: A, B = st.median(a), st.median(b); w += A > B; l += A < B; det.append((n, int(A), len(a), int(B), len(b)))
    print(f"{name:58} better in {w} of {w + l} channels"); return det
d = sign("'Something just changed'", lambda t: J.search(t)); sign("Hype word in capitals", T.caps); sign("Season topic", lambda t: S.search(t)); sign("'Canada' in the title", lambda t: C.search(t)); sign("No number", lambda t: not NUM.search(t)); sign("Not a question", lambda t: not Q.search(t))
sign("Season + 'Canada' + 'just changed'", lambda t: S.search(t) and C.search(t) and J.search(t))
print("\nchannel by channel, 'something just changed' against its other videos:"); [print(f"   {n[:26]:27} {a:>8,} ({k:2}) against {b:>8,} ({m:2})") for n, a, k, b, m in sorted(d, key=lambda x: -x[1])[:16]]
def rate(name, f):
    a = [(v, n) for t, v, x, n in R if f(t)]; print(f"{name:62} {len(a):3} videos, {len({n for _, n in a}):2} channels | typical {int(st.median(v for v, _ in a)) if a else 0:>7,} | 20K+ {sum(v >= 20000 for v, _ in a) / max(1, len(a)):4.0%} | 100K+ {sum(v >= 100000 for v, _ in a) / max(1, len(a)):4.0%}")
print(); rate("All", lambda t: True); rate("Season + Canada", lambda t: S.search(t) and C.search(t)); rate("Season + Canada + just changed", lambda t: S.search(t) and C.search(t) and J.search(t)); rate("  ...and no number, no question", lambda t: S.search(t) and C.search(t) and J.search(t) and not NUM.search(t) and not Q.search(t)); rate("  ...and calm (no capitals, no emoji)", lambda t: S.search(t) and C.search(t) and J.search(t) and not NUM.search(t) and not Q.search(t) and not T.caps(t) and not T.emoji(t)); rate("  ...and with capitals or emoji", lambda t: S.search(t) and C.search(t) and J.search(t) and not NUM.search(t) and not Q.search(t) and (T.caps(t) or T.emoji(t))); rate("Season + Canada, nothing 'just changed'", lambda t: S.search(t) and C.search(t) and not J.search(t))
