"""Which kinds of title win among independent Canadian weather channels? Each video is compared with its own channel's typical video, so big channels don't decide the answer."""
import json, re, statistics as st
import wx_census as W
VLOG = {"IJ Annie's Vlog", "0a11remotehomestead", "Life in Canada by Lusy", "Citymotionview", "Northern Front", "True West Canada"}
R = []; chans = set()
for h, (v, L) in W.C.items():
    n = v["name"].strip()
    if n in VLOG: continue
    A = [x for x in L if x["age_days_lower"] >= 2 and W.WX.search(x["title"])]
    if len(A) < 5: continue
    m = st.median(x["views"] for x in A) or 1; chans.add(n)
    for x in A: R.append((x["title"], x["views"], x["views"] / max(m, 1), n))
print(len(R), "videos from", len(chans), "weather channels with 5+ videos\n")
F = [("Whole country: 'Canada' in the title", r"\bcanada"), ("Only one region or city named", None), ("About the season (winter, January, El Nino, vortex)", W.SEASON.pattern), ("Storm alert, warning, 'don't travel'", W.ALERT.pattern),
 ("Hype word in capitals (INSANE, DANGEROUS...)", "CAPS"), ("No capitals, no emoji: calm title", "CALM"), ("Something just changed ('just', 'about to')", r"\bjust\b|about to|finally|update"), ("Question title", r"\?"), ("Has a number", r"\d"), ("Emoji or warning sign", "EMOJI"), ("Compares with a past year (1998, 2010...)", r"\b(19\d\d|20[01]\d|202[0-5])\b|years?\b.*(ago|record)|record")]
caps = lambda t: any(len(w) >= 4 and w.isupper() and w not in ("NOAA",) for w in re.findall(r"[A-Za-z']+", t)); emoji = lambda t: any(ord(c) > 0x2190 for c in t)
def test(name, p):
    if p is None: f = lambda t: not re.search(r"\bcanada", t, re.I)
    elif p == "CAPS": f = caps
    elif p == "CALM": f = lambda t: not caps(t) and not emoji(t)
    elif p == "EMOJI": f = emoji
    else: f = lambda t: bool(re.search(p, t, re.I))
    a = [r for r in R if f(r[0])]; b = [r for r in R if not f(r[0])]
    q = lambda S: f"{len(S):3} videos, typical {int(st.median(r[1] for r in S)):>6,}, 20K+ {sum(r[1] >= 20000 for r in S) / len(S):4.0%}, against own channel {st.median(r[2] for r in S):4.2f}x"
    if a and b: print(f"{name:52} YES {q(a)}\n{'':52} no  {q(b)}")
for n, p in F: test(n, p)
