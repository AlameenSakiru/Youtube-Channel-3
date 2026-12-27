"""Who is winning this month with videos about Canada? Search pages only, one request at a time, resumable, stops on a bot check.
Usage: discover.py views|rel"""
import sys, os, json, urllib.parse, datetime
sys.path.insert(0, "/home/user/Youtube-Channel-3/scripts")
from yt_common import *
from search_scrape import parse_search
MODE = sys.argv[1]
SP = {"views": "CAMSBAgEEAE=", "rel": "EgQIBBAB"}[MODE]          # this month, videos only: most viewed / most relevant
Q = """canada winter|canada weather|el nino canada|polar vortex canada|canada january forecast|alberta weather|british columbia weather|ontario winter
why canada|canada explained|canada geography|canada map|canada documentary|canada documentary 2026|nobody lives in canada|canada empty|canadian provinces|canada population
northern canada|canada arctic|living in yukon|nunavut life|northwest territories|churchill manitoba|remote towns canada|life in remote canada|canadian wilderness|labrador
canada megaproject|canada infrastructure|canada highway|canada railway|canada bridge|canada tunnel|canada dam|canada port|canada icebreaker|bc ferries
british columbia documentary|alberta documentary|saskatchewan documentary|manitoba documentary|newfoundland documentary|nova scotia documentary|quebec documentary|ontario documentary|vancouver island|canadian rockies|canadian prairies|calgary|edmonton|winnipeg|vancouver explained|toronto explained
canadian history|canada history documentary|canada forgotten history|abandoned canada|ghost towns canada|canadian small towns|canadian towns|canada mystery place|canada discovery|canada found
canada wildlife|canada wolves|canada bears|canada salmon|canada volcano|canada earthquake|canada river|canada lake|canada island|canada ocean
canada vs usa|canada ranked|canada cities ranked|places to live in canada|canada farming|canada oil sands|canada mining|canada water|canada nature documentary|canadian engineering""".replace("\n", "|").split("|")
O = f"search_{MODE}.json"; out = json.load(open(O)) if os.path.exists(O) else {}
s = session(); n = 0
try:
    for q in Q:
        if q in out: continue
        d = get_initial_data(s, "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(q) + "&sp=" + urllib.parse.quote(SP))
        out[q] = parse_search(d) if d else []; json.dump(out, open(O, "w"), ensure_ascii=False); n += 1
        if n % 10 == 0: print(n, q, len(out[q]), flush=True)
        polite_sleep(1.6, 2.8)
except BotCheck as e: print("STOP bot check:", e, flush=True)
print("done", len(out), "of", len(Q), datetime.datetime.now(datetime.UTC).isoformat(), flush=True)
