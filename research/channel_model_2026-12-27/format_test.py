"""Who has tried short "why" map explainers about Canadian places and roads this month? Relevance-sorted so that flops show up. Resumable; stops on a bot check."""
import sys, os, json, urllib.parse
sys.path.insert(0, "/home/user/Youtube-Channel-3/scripts")
from yt_common import *
from search_scrape import parse_search
Q = """why vancouver can't|why vancouver traffic bridge|massey tunnel replacement|why toronto can't fix|highway 401 why|why calgary can't|deerfoot trail calgary|why edmonton can't|why winnipeg has no freeway|why montreal can't|why ottawa can't|why halifax bridge
coquihalla highway closure explained|kicking horse canyon highway|trans canada highway why|why canada only has one road|nipigon bridge trans canada|rogers pass avalanche highway|why bc highway|alberta highway why|sea to sky highway why|vancouver island highway malahat
why no bridge vancouver island|why no bridge newfoundland|bc ferries why|quebec third link tunnel|confederation bridge why|canada high speed rail why|skytrain why vancouver|calgary green line why
why canada is empty|why is northern ontario empty|why nobody lives in british columbia|why alberta is empty|why saskatchewan|why manitoba|why quebec is empty|why yukon is empty|why labrador is empty|why nova scotia
canada geography explained why|hudson bay why|why prince rupert|why churchill manitoba|why thunder bay|why victoria is capital|why vancouver is not|why canada built|why canada can't build|canada bridge replacement why""".replace("\n", "|").split("|")
O = "format_rel.json"; out = json.load(open(O)) if os.path.exists(O) else {}; s = session(); n = 0
try:
    for q in Q:
        if q in out: continue
        d = get_initial_data(s, "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(q) + "&sp=EgQIBBAB")
        out[q] = parse_search(d) if d else []; json.dump(out, open(O, "w"), ensure_ascii=False); n += 1
        if n % 10 == 0: print(n, q, flush=True)
        polite_sleep(1.6, 2.8)
except BotCheck as e: print("STOP bot check:", e, flush=True)
print("done", len(out), "of", len(Q), flush=True)
