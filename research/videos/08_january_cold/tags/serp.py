"""For each phrase: what does YouTube show for it in Canada (gl=CA)? One search page each, slowly; stops at once at a bot check. Usage: serp.py phrases.txt"""
import sys, os, json, time, urllib.parse
sys.path.insert(0, "/home/user/Youtube-Channel-3/scripts")
from yt_common import *
from search_scrape import parse_search
O = "serp.json"; D = json.load(open(O)) if os.path.exists(O) else {}; s = session(); s.headers["Accept-Language"] = "en-CA,en;q=0.9"
for q in open(sys.argv[1], encoding="utf8").read().split("\n"):
    q = q.strip()
    if not q or q in D: continue
    try: d = get_initial_data(s, "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(q) + "&gl=CA&hl=en")
    except BotCheck as e: print("BOT CHECK, stopping", flush=True); break
    except Exception as e: print("could not read", q, str(e)[:80], flush=True); continue
    corr = [txt(x) for k in ("correctedQuery", "originalQuery") for x in walk(d, k, [])] if d else []; t = json.dumps(d) if d else ""
    D[q] = dict(read=time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), corrected=[c for c in corr if c], videos=[{k: r[k] for k in ("title", "channel_name", "views", "age_days_lower", "length_sec", "video_id")} for r in (parse_search(d) if d else [])]); json.dump(D, open(O, "w"), ensure_ascii=False); polite_sleep()
print("DONE", len(D), flush=True)
