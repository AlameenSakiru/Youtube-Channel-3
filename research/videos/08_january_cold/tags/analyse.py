"""One line per phrase: do Canadians type it, does YouTube answer with videos like ours, how recent are they, and what do small independent channels get there?"""
import json, re, time, statistics as st
def load(p):
    for _ in range(20):
        try: return json.load(open(p))
        except ValueError: time.sleep(.2)      # the collector is just writing it
    raise SystemExit(p + " is damaged")
S = load("suggestions.json"); D = load("serp.json")
CA = re.compile(r"canad|alberta|ontario|qu[eé]bec|manitoba|saskat|edmonton|calgary|winnipeg|regina|toronto|ottawa|montr[eé]al|vancouver|\bb\.?c\b|british columbia|yukon|whitehorse|yellowknife|atlantic|prairie|maritime|nova scotia|halifax|newfoundland|lethbridge|red deer|medicine hat", re.I)
W = re.compile(r"el ni|la ni|winter|vortex|cold|freez|frozen|arctic|forecast|ice storm|snow|weather|warm|mild|temperature|blizzard|chill|storm|[-−–]\s?[2-5]\d\b", re.I)
NEWS = re.compile(r"ctv|cbc|global news|city ?news|weather network|news|météo|environment canada|the national|tvo|cp24|accuweather|fox|abc|nbc|cbs|ryan hall|max velocity", re.I)
pos = {}
for q, v in S.items():
    for i, p in enumerate(v): pos.setdefault(p.lower().strip(), []).append((i + 1, len(q.split()), q))
def demand(p):      # how often and how high YouTube offers it; a place under a short, broad seed counts more than under a long one
    return sum((11 - i) / 10 / n ** .5 for i, n, q in pos.get(p.lower(), []) if q.strip().lower() != p.lower())
def about(x): t = x["title"] or ""; return bool(W.search(t) and (CA.search(t) or CA.search(x["channel_name"] or "")))
def row(q):
    r = D[q]["videos"]; new = [x for x in r if x["age_days_lower"] is not None and x["age_days_lower"] <= 31]; ind = [x for x in new if not NEWS.search(x["channel_name"] or "") and about(x)]
    return dict(q=q, n=len(r), typed=q.lower() in pos, best=min((i for i, n, s in pos.get(q.lower(), [])), default=None), demand=round(demand(q), 2), fit=sum(map(about, r)) / max(1, len(r)), new=len(new), newmed=int(st.median([x["views"] or 0 for x in new])) if new else 0, ind=len(ind), indmed=int(st.median([x["views"] or 0 for x in ind])) if ind else 0, ours=next((i + 1 for i, x in enumerate(r) if "true west" in (x["channel_name"] or "").lower()), None))
if __name__ == "__main__":
    R = [row(q) for q in D if D[q]["videos"]]; json.dump(R, open("scores.json", "w"), indent=0)
    print(f"{'phrase':34}typed (best place) demand | fits us | last month: videos, typical views | small channels: videos, typical | ours")
    for o in sorted(R, key=lambda o: (-(o["typed"]), -o["demand"])): print(f"{o['q']:34}{('yes #' + str(o['best'])) if o['typed'] else 'no':8}{o['demand']:7.1f} | {o['fit']:4.0%} | {o['new']:2} {o['newmed']:>8,} | {o['ind']:2} {o['indmed']:>8,} | {o['ours'] or ''}")
