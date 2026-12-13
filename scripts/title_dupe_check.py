"""For each candidate title, search YouTube and show the closest existing titles (word-overlap similarity)."""
import sys, os, re, json, urllib.parse
sys.path.insert(0, os.path.dirname(__file__))
from yt_common import *
from search_scrape import parse_search
def words(t): return set(w for w in re.findall(r"[a-z0-9']+", t.lower()) if w not in {"the","a","an","of","to","in","on","its","it","and","when","so","that","with","for","is","was","b","c"})
s = session(); report = {}
for cand in sys.argv[2:]:
    d = get_initial_data(s, "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(cand))
    rows = parse_search(d) if d else []
    cw = words(cand); scored = []
    for r in rows:
        tw = words(r["title"] or ""); sim = len(cw & tw) / max(1, len(cw | tw))
        scored.append((round(sim, 2), r["views"] or 0, r["published_text"], r["title"]))
    scored.sort(reverse=True); report[cand] = scored[:5]
    print(f"\n### {cand}  ({len(cand)} chars)")
    for sim, v, p, t in scored[:4]: print(f"   sim {sim:.2f} | {v:>9,} | {p or '':>8} | {t[:90]}")
    polite_sleep()
json.dump(report, open(sys.argv[1], "w"), indent=1)
