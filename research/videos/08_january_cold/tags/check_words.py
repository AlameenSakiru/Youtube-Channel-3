"""Which typed words does each part of our text carry? Weighted by how high YouTube offers each different phrase (every phrase counts once)."""
import json, re, sys
from analyse import pos, CA, W
md = open("../DESCRIPTION.md", encoding="utf8").read() if len(sys.argv) < 2 else open(sys.argv[1], encoding="utf8").read(); b = re.findall(r"```\n([\s\S]*?)\n```", md); n = lambda x: {w[:-1] if w in ("forecasts", "winters", "temperatures") else w for w in re.sub(r"[^a-z0-9 ]", " ", x.lower().replace("ñ", "n").replace("é", "e").replace("’s", "").replace("'s", "")).split()}
BAD = re.compile(r"cold case|cold war|cold fusion|cold kings|intake|jacket|boots|outfit|tire|games|olympic|driving|camping|walk|market|vlog|song|lyrics|stone cold|coldplay|gear|clothing|news today|today|live|movie|hockey|classic|club|tour|activities|food|circle|vortex band|be like|4k|asmr|music|sound|funny|hindi|punjabi|july|june|may\b|august|september|october|november|summer|fall|spring|1998|1997")
P = {p: (11 - min(i for i, _, _ in v)) / 10 for p, v in pos.items() if CA.search(p) and W.search(p) and not BAD.search(p)}; C = {}
for p, w in P.items():
    for x in n(p) - {"in", "the", "of", "is", "and", "on", "to", "for", "will", "how", "a"}: C[x] = C.get(x, 0) + w
t, l, d, g = n(b[0]), n(b[1][:300]), n(b[1]), n(b[2]); print(len(P), "different Canadian winter-weather searches"); print(f"{'word':14}{'weight':>7}  title  first lines  description  tags")
for w, c in sorted(C.items(), key=lambda x: -x[1])[:26]: print(f"{w:14}{c:7.1f}  {'yes' if w in t else ' - ':5}  {'yes' if w in l else ' - ':11}  {'yes' if w in d else ' - ':11}  {'yes' if w in g else ' - '}")
s = sum(C.values()); print("share of all typed words carried by the title + first lines:", f"{sum(c for w, c in C.items() if w in t | l) / s:.0%}")
