"""What each hashtag page on YouTube holds (Canada): how many videos and channels use it, and whether the first ones are about Canadian weather."""
import sys, json, re
sys.path.insert(0, "/home/user/Youtube-Channel-3/scripts")
from yt_common import *
from analyse import CA, W
s = session(); s.headers["Accept-Language"] = "en-CA,en;q=0.9"; out = {}
for h in ("canadaweather", "canadawinter", "alberta", "saskatchewan", "winterforecast", "weatherforecast", "elnino", "polarvortex", "january", "albertaweather", "prairies", "canadianwinter"):
    try: d = get_initial_data(s, "https://www.youtube.com/hashtag/" + h + "?gl=CA&hl=en", tries=1)
    except BotCheck: print("BOT CHECK, stopping"); break
    except Exception as e: print(h, "could not be read:", str(e)[:90]); continue
    t = json.dumps(d, ensure_ascii=False); i = re.search(r"([\d.,]+[KMB]? videos?)[^\"]{0,6}([\d.,]+[KMB]? channels?)", t); n = re.search(r'"([\d.,]+[KMB]?) videos?"', t)
    T = [txt(v.get("title")) for v in walk(d, "videoRenderer", [])][:20]; T = [x for x in T if x]; ca = sum(bool(CA.search(x)) for x in T); wx = sum(bool(CA.search(x) and W.search(x)) for x in T); out[h] = dict(info=i.group(0) if i else (n.group(0) if n else None), titles=T, canadian=ca, canadian_weather=wx); print(f"#{h:16} {out[h]['info']} | first {len(T)} videos: {ca} Canadian, {wx} Canadian weather | e.g. {T[:2]}", flush=True); polite_sleep(1.8, 3)
json.dump(out, open("hashtags.json", "w"), ensure_ascii=False, indent=0); print("DONE", flush=True)
