"""Format test, failures included. Unit = channel. A hit = a video over 20,000 views, uploaded in the last 31 days."""
import json, re, collections, statistics as st
CA = re.compile(r"canad|british columbia|\bb\.?c\.?\b|alberta|calgary|edmonton|vancouver|prairie|manitoba|winnipeg|saskatch|regina|ontario|toronto|ottawa|qu[eé]bec|montr[eé]al|yukon|whitehorse|nunavut|northwest territor|newfoundland|labrador|nova scotia|halifax|new brunswick|\bp\.?e\.?i\b|maritime|hudson bay|lake superior|rockies|okanagan|coquihalla|sudbury|thunder bay|hamilton|massey|malahat|highway 401|prince rupert|churchill", re.I)
ROAD = re.compile(r"highway|freeway|expressway|\broads?\b|bridge|tunnel|ferry|ferries|railway|\brail\b|\btrains?\b|transit|skytrain|subway|traffic|\blrt\b|\bport\b|coquihalla|massey|malahat|\b401\b|\b407\b|\bqew\b|trans-canada|deerfoot|henday|sea-to-sky|interchange|overpass|\bcanal\b|seaway|airport", re.I)
WHY = re.compile(r"^(why|how|what)\b|\bwhy\b", re.I)
NEWS = re.compile(r"\b(news|cbc|ctv|global|chek|city ?news|weather network|bbc|nbc|cnn|cbs|fox|abc|tvo|national post|globe|government|cpac|parliament|radio-canada|noovo|tva|bloomberg|financial times|vox|times|official|podcast|weather|kids|cartoon|half as interesting|wendover|b1m)\b", re.I)
POL = re.compile(r"trump|carney|poilievre|\bmodi\b|\bindia\b|tariff|immigra|election|\bpoll\b|\bcpp\b|\boas\b|\btax\b|separat|51st|murder|killer|crime|hockey|leafs|canucks|oilers|flames|trucker|vlog|i (tried|took|rode|drove|walked|went|spent)|\bmy\b", re.I)
V = {}
for f in ("search_views.json", "search_rel.json", "format_rel.json"):
    for R in json.load(open(f)).values():
        for r in R or []: V.setdefault(r["video_id"], r)
def ok(r):
    t = r["title"] or ""; n = r["channel_name"] or ""
    return CA.search(t) and not NEWS.search(n) and not POL.search(t) and (r.get("length_sec") or 0) >= 240 and (r.get("age_days_lower") or 0) >= 1 and sum(ord(c) > 0x2FF and not 0x2000 <= ord(c) <= 0x2BFF and ord(c) < 0x1F000 for c in t) < 3
X = [r for r in V.values() if ok(r)]
def test(name, f):
    G = collections.defaultdict(list)
    for r in X:
        if f(r): G[r["channel_name"]].append(r)
    if not G: return print(name, "none")
    b = {c: max(r["views"] or 0 for r in R) for c, R in G.items()}; allv = [r["views"] or 0 for R in G.values() for r in R]
    print(f"{name:62} {len(G):4} channels | got a hit {sum(v >= 20000 for v in b.values()) / len(b):4.0%} | over 5,000 {sum(v >= 5000 for v in b.values()) / len(b):4.0%} | typical best {int(st.median(b.values())):>7,} | {len(allv):3} videos, typical {int(st.median(allv)):>7,}")
    return b
if __name__ == "__main__":
    L = lambda r: (r["length_sec"] or 0) / 60; T = lambda r: r["title"]
    print(len(V), "videos seen;", len(X), "independent, English, about Canada, 4+ minutes, 1+ day old")
    test("Everything about Canada (baseline)", lambda r: True)
    a = test("Roads, bridges, trains: all", lambda r: ROAD.search(T(r)))
    b = test("Roads...: 'why/how' title", lambda r: ROAD.search(T(r)) and WHY.search(T(r)))
    c = test("Roads...: 'why/how' title, 5 to 15 minutes", lambda r: ROAD.search(T(r)) and WHY.search(T(r)) and 5 <= L(r) <= 15)
    test("Roads...: other titles", lambda r: ROAD.search(T(r)) and not WHY.search(T(r)))
    d = test("Any place: title starts with Why, 5 to 15 minutes", lambda r: re.match(r"why\b", T(r), re.I) and 5 <= L(r) <= 15)
    test("Any place: title starts with Why, over 15 minutes", lambda r: re.match(r"why\b", T(r), re.I) and L(r) > 15)
    test("Any place: 'shocking / insane / no one expected' titles", lambda r: re.search(r"shock|insane|no one expected|stunned|nobody|unbelievable|collaps", T(r), re.I))
    test("Lists (10 towns, 15 places...)", lambda r: re.match(r"(top )?\d+ ", T(r)))
    for nm, g in (("Roads why/how, short", c), ("Any place, starts with Why, short", d)):
        print("\n" + nm); 
        for ch, v in sorted((g or {}).items(), key=lambda x: -x[1])[:40]: print(f"   {v:>9,}  {ch[:28]:28}", max((r for r in X if r["channel_name"] == ch and WHY.search(T(r))), key=lambda r: r["views"] or 0)["title"][:80])
