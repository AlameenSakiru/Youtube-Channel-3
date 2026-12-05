"""Re-measure the niche channels (videos tab + about page) into a dated folder for growth comparison."""
import os, sys, json, datetime, csv
sys.path.insert(0, os.path.dirname(__file__))
from yt_common import BotCheck, session, polite_sleep
from channel_scrape import scrape_channel
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
tag = sys.argv[1]
OUT = os.path.join(ROOT, "data/raw", f"channels_{tag}"); os.makedirs(OUT, exist_ok=True)
ids = [x["channel_id"] for x in json.load(open(os.path.join(ROOT, "data/processed/niche_channels.json")))]
extra = ["Sargasso Films", "The Color Line Files", "The Hidden Region", "The Keeper's Logbook", "Untamed Planet", "Final Berth"]
for c in csv.DictReader(open(os.path.join(ROOT, "data/processed/channels.csv"))):
    if c["name"].strip() in extra and c["channel_id"] not in ids: ids.append(c["channel_id"])
s = session(); n = 0
for cid in ids:
    fn = os.path.join(OUT, cid + ".json")
    if os.path.exists(fn): continue
    try:
        rec = scrape_channel(s, cid)
    except BotCheck as e:
        print("STOP", e); break
    except Exception as e:
        print("ERR", cid, e); polite_sleep(); continue
    json.dump(rec, open(fn, "w"), indent=0); n += 1
    if n % 20 == 0: print(n, "/", len(ids), flush=True)
    polite_sleep(1.6, 3.2)
print("done", n, "of", len(ids))
