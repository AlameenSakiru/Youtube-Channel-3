"""Every independent channel posting Canadian weather this month, as measured today. What do the winners do that the others don't?"""
import json, re, statistics as st, collections
WX = re.compile(r"weather|storm|snow|winter|vortex|forecast|\bcold|arctic|blizzard|atmospheric|el ni|freez|warm|warning|flood|christmas|january|\brain|wind|deep freeze|thaw|cm\b|°c", re.I)
CA = re.compile(r"canad|british columbia|\bb\.?c\.?\b|alberta|calgary|edmonton|vancouver|prairie|manitoba|winnipeg|saskatch|ontario|toronto|ottawa|qu[eé]bec|montr[eé]al|atlantic|maritimes|newfoundland|nova scotia|halifax|province", re.I)
C = {}
for f in ("now_known.json", "now_new.json", "now_wx.json"):
    for k, v in json.load(open(f)).items():
        if not v.get("videos"): continue
        L = [x for x in v["videos"] if (x.get("length_sec") or 0) >= 180 and x["views"] is not None and x["age_days_lower"] is not None and x["age_days_lower"] <= 31]
        w = [x for x in L if WX.search(x["title"])]
        if len(L) >= 3 and len(w) / len(L) >= .6 and sum(bool(CA.search(x["title"])) for x in L) / len(L) >= .4: C[v.get("handle") or k] = (v, L)
from measure import parse_count
SEASON = re.compile(r"winter|el ni|vortex|january|february|season|christmas (forecast|week)|spring", re.I); ALERT = re.compile(r"alert|warning|storm|blizzard|\bcm\b|squall|power out|don'?t (drive|travel|go)|flood|tonight|today|hours", re.I)
if __name__ == "__main__":
    rows = []
    for h, (v, L) in C.items():
        ripe = [x for x in L if x["age_days_lower"] >= 2] or L; vs = [x["views"] for x in ripe]; subs = parse_count(v.get("subs_text")) or 0
        rows.append((st.median(vs), v["name"].strip(), subs, len(L), max(vs), sum(x >= 20000 for x in vs), len(vs), sum(bool(SEASON.search(x["title"])) for x in L) / len(L), st.median(x["length_sec"] for x in L) / 60, sum(x["views"] * x["length_sec"] for x in L) / 3600 * .35))
    rows.sort(reverse=True); small = [r for r in rows if r[2] < 20000]
    print(len(rows), "weather channels about Canada;", sum(r[5] > 0 for r in rows), "had a 20,000+ video this month;", sum(r[2] >= 1000 for r in small), "of", len(small), "small ones have 1,000+ subscribers;", sum(r[2] >= 1000 and r[9] >= 4000 for r in small), "look past both monetisation marks")
    for r in rows[:40]: print(f"{r[1][:28]:29}{r[2]:>8,} subs | {r[3]:>2} videos in 31d | typical {int(r[0]):>8,} | best {r[4]:>9,} | 20K+ {r[5]:>2}/{r[6]:<2} | season topics {r[7]:4.0%} | {r[8]:4.1f} min | ~{int(r[9]):>7,} h")
