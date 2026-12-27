"""What happens to copied titles? Finds near-identical titles on different channels and compares the first one with the later ones."""
import json, re, statistics as st, collections
STOP = {"the", "a", "an", "of", "to", "in", "on", "its", "it", "and", "is", "are", "that", "s", "this", "for", "with", "but", "at", "by", "be", "your", "you"}
def words(t): return frozenset(w for w in re.findall(r"[a-z0-9]+", t.lower().replace("ñ", "n").replace("’", "").replace("'", "")) if w not in STOP)
A = {}
for f in ("now_known.json", "now_new.json", "now_wx.json"):
    for v in json.load(open(f)).values():
        for x in v.get("videos", []):
            if x.get("views") is not None and x["age_days_lower"] is not None and x["age_days_lower"] <= 62 and (x["length_sec"] or 0) >= 180: A[x["video_id"]] = (x["title"], x["views"], x["age_days_lower"], v["name"].strip())
for f in ("search_views.json", "search_rel.json", "format_rel.json", "wx_search.json"):
    for R in json.load(open(f)).values():
        for r in R or []:
            if r.get("views") is not None and r["age_days_lower"] is not None and (r["length_sec"] or 0) >= 180: A.setdefault(r["video_id"], (r["title"], r["views"], r["age_days_lower"], (r["channel_name"] or "").strip()))
CA = re.compile(r"canad|alberta|ontario|qu[eé]bec|vancouver|toronto|calgary|edmonton|\bbc\b|british columbia|manitoba|saskatch", re.I)
V = [(i,) + a + (words(a[0]),) for i, a in A.items() if CA.search(a[0]) and len(words(a[0])) >= 5]; print(len(V), "videos about Canada checked for copies")
sim = lambda p, q: len(p & q) / len(p | q)
G = []; used = set()
for a in sorted(V, key=lambda v: -v[3]):                                   # oldest first
    if a[0] in used: continue
    g = [a] + [b for b in V if b[0] != a[0] and b[0] not in used and b[4] != a[4] and b[3] <= a[3] and sim(a[5], b[5]) >= .62]
    if len(g) > 1: G.append(g); used |= {x[0] for x in g}
pairs = [(g[0], b) for g in G for b in g[1:]]
if __name__ == "__main__":
    print(len(G), "titles were copied, by", len(pairs), "later videos on other channels")
    big = [(a, b) for a, b in pairs if a[2] >= 20000]; print(f"\nwhen the original passed 20,000 views ({len({a[0] for a, _ in big})} originals, typical {int(st.median({a[0]: a[2] for a, _ in big}.values())):,} views): {len(big)} copies, typical {int(st.median(b[2] for _, b in big)):,} views; copies over 20,000: {sum(b[2] >= 20000 for _, b in big)}; copies that beat the original: {sum(b[2] > a[2] for a, b in big)}")
    for g in sorted(G, key=lambda g: -g[0][2])[:16]:
        print(f"\n{g[0][2]:>9,}  FIRST ({g[0][3]:.0f}d) {g[0][4][:24]:24} {g[0][1][:88]}")
        for b in sorted(g[1:], key=lambda x: -x[2])[:5]: print(f"{b[2]:>9,}  copy  ({b[3]:.0f}d) {b[4][:24]:24} {b[1][:88]}")
