"""Finish the census of independent channels posting Canadian weather this month: a few more searches, then each unread channel's own page."""
import sys, os, json, re, urllib.parse
sys.path.insert(0, "/home/user/Youtube-Channel-3/scripts")
from yt_common import *
from search_scrape import parse_search
from channel_scrape import parse_videos_tab
CA = re.compile(r"canad|british columbia|\bb\.?c\.?\b|alberta|calgary|edmonton|vancouver|prairie|manitoba|saskatchewan|ontario|toronto|qu[eé]bec|atlantic|maritimes", re.I)
WX = re.compile(r"weather|storm|snow|winter|polar vortex|forecast|cold|arctic air|blizzard|atmospheric river|el ni|freez|january|warm", re.I)
OFF = re.compile(r"\b(news|cbc|ctv|global|chek|city ?news|weather network|bbc|nbc|cnn|cbs|fox weather|abc|government|environment canada|pelmorex|castanet|météomedia|radio-canada|live)\b", re.I)
Q = ["canada winter forecast january 2027", "canada polar vortex january", "canada el nino winter forecast", "canada weather update", "canada arctic blast forecast", "canada january cold forecast", "ontario winter forecast january", "prairies winter forecast january", "bc winter forecast january", "canada winter just changed", "canada february forecast 2027", "canada spring forecast 2027"]
s = session(); O = "wx_search.json"; out = json.load(open(O)) if os.path.exists(O) else {}
try:
    for q in Q:
        if q in out: continue
        
        try: d = get_initial_data(s, "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(q) + "&sp=EgQIBBAB", tries=2)
        except RuntimeError as e: print("skipped", q, flush=True); continue
        out[q] = parse_search(d) if d else []; json.dump(out, open(O, "w"), ensure_ascii=False); polite_sleep(2.2, 3.4)
    pool = {}
    for f in ("search_views.json", "search_rel.json", "format_rel.json", O):
        for R in json.load(open(f)).values():
            for r in R or []:
                if r.get("channel_id") and CA.search(r["title"] or "") and WX.search(r["title"] or "") and not OFF.search(r["channel_name"] or "") and (r.get("length_sec") or 0) >= 180: pool.setdefault(r["channel_id"], r["channel_name"])
    have = {(v.get("name") or "").strip() for f in ("now_known.json", "now_new.json") for v in json.load(open(f)).values()}
    T = "now_wx.json"; tb = json.load(open(T)) if os.path.exists(T) else {}; todo = [c for c, n in pool.items() if (n or "").strip() not in have and c not in tb]; print(len(pool), "weather posters;", len(todo), "still to read", flush=True)
    for i, c in enumerate(todo[:80]):
        d = get_initial_data(s, f"https://www.youtube.com/channel/{c}/videos"); tb[c] = parse_videos_tab(d) if d else {}; json.dump(tb, open(T, "w"), ensure_ascii=False); polite_sleep(1.6, 2.6)
        if i % 10 == 9: print(i + 1, flush=True)
except BotCheck as e: print("STOP bot check:", e, flush=True)
print("done", flush=True)
