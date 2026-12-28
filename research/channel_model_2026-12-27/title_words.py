"""Which words work in 'Canada + something just changed' titles? Weather channels only, each video against its own channel's typical video. Failures included."""
import io, contextlib, re, statistics as st, json
with contextlib.redirect_stdout(io.StringIO()):
    import titles_test as T
R = T.R; J = re.compile(r"\bjust\b|about to|finally", re.I); C = re.compile(r"\bcanada", re.I)
def row(n, f, base=None):
    a = [r for r in R if f(r[0])]
    if len(a) < 4: return print(f"{n:58} only {len(a)} videos")
    print(f"{n:58} {len(a):3} videos, {len({r[3] for r in a}):2} channels | typical {int(st.median(r[1] for r in a)):>6,} | 20K+ {sum(r[1] >= 20000 for r in a) / len(a):4.0%} | against own channel {st.median(r[2] for r in a):4.2f}x")
S = lambda *p: (lambda t: all(re.search(q, t, re.I) for q in p))
print("ALL WEATHER TITLES"); row("everything", lambda t: True)
print("\nCanada + just/about to/finally"); K = lambda t: bool(C.search(t) and J.search(t)); row("all of them", K)
for w in ("winter", "january", "forecast", "cold", "polar vortex", r"el ni", "christmas", "storm"): row(f"  with '{w}'", lambda t, w=w: K(t) and re.search(w, t, re.I))
row("  'winter', no 'forecast'", lambda t: K(t) and S("winter")(t) and not S("forecast")(t)); row("  'forecast', no 'winter'", lambda t: K(t) and S("forecast")(t) and not S("winter")(t)); row("  'winter' + 'forecast'", lambda t: K(t) and S("winter", "forecast")(t))
print("\nHow the second half works (all weather titles)")
for n, p in (("teases one part of the country (one, half, where it, only)", r"\bone (place|part|region|province)|\bhalf\b|where it|\bonly\b|not everyone|except"), ("promises an explanation (how, why, here's what)", r"here'?s (how|what|why)|\bwhy\b|\bhow\b"), ("ends with three dots", r"(\.\.\.|…)\s*$"), ("two sentences", r"[.…] [A-Z]")): row(n, lambda t, p=p: re.search(p, t, 0 if "[A-Z]" in p else re.I))
print("\nLength of title");
for a, b in ((0, 45), (46, 60), (61, 75), (76, 120)): row(f"{a}-{b} characters", lambda t, a=a, b=b: a <= len(t) <= b)
print("\nJanuary titles, best and worst:")
A = sorted((r for r in R if re.search("january", r[0], re.I)), key=lambda r: -r[1]); [print(f"   {r[1]:>7,} | {r[3][:20]:20} | {r[0][:92]}") for r in A[:9] + A[-5:]]

print("\nWords inside 'Canada + just' titles, 4+ videos from 3+ channels (against own channel, share over 20,000):")
A = [r for r in R if K(r[0])]; W = {}
for r in A:
    for w in set(re.findall(r"[a-z']+", r[0].lower().replace("’", "'"))) - {"canada's", "canada", "just", "the", "a", "is", "to", "in", "of", "and", "it", "for", "on", "this", "has", "s", "it's", "got"}: W.setdefault(w, []).append(r)
for w, a in sorted(W.items(), key=lambda x: -st.median(r[2] for r in x[1])):
    if len(a) >= 4 and len({r[3] for r in a}) >= 3: print(f"   {w:12} {len(a):2} videos {len({r[3] for r in a}):2} channels | {st.median(r[2] for r in a):6.2f}x | 20K+ {sum(r[1] >= 20000 for r in a) / len(a):4.0%} | typical {int(st.median(r[1] for r in a)):>7,}")
print("\n'polar vortex' ones, by age:"); [print(f"   {r[1]:>7,} | {r[3][:20]:20} | {r[0][:84]}") for r in sorted((r for r in A if re.search("vortex", r[0], re.I)), key=lambda r: -r[1])]
