"""Demand crawl 22 Dec 2026: what is breaking out THIS week/month on small channels. Views-sorted search pages. Resumable. Stops on any bot check."""
import sys, os, json, urllib.parse, datetime
sys.path.insert(0, "/home/user/Youtube-Channel-3/scripts")
from yt_common import *
from search_scrape import parse_search
OUT = "search_rows.json"
VAR = {"week": "CAMSBAgDEAE=", "month": "CAMSBAgEEAE="}
Q = {
 "drained_drowned": ["we drained", "what's hidden at the bottom of the lake", "drowned town", "underwater town", "town under the lake", "town under a reservoir", "drained lake", "lake drained", "lake disappeared", "river disappeared", "lake came back", "reservoir low water reveals"],
 "canada_water": ["lake minnewanka", "sumas lake", "okanagan lake", "lake louise", "columbia river dam", "fraser river", "lake winnipeg", "great slave lake", "williston lake", "arrow lakes"],
 "rockies_west": ["banff", "canadian rockies documentary", "alberta documentary", "calgary history", "edmonton", "vancouver history", "vancouver island documentary", "british columbia hidden", "saskatchewan", "manitoba", "yukon", "alberta badlands"],
 "geology": ["geologists found", "geology of canada", "supervolcano", "cascadia earthquake", "ice age flood", "glacier melting reveals", "meteor crater", "volcano canada", "oldest rocks on earth", "ancient lake"],
 "odd_places": ["why nobody lives here", "border oddity", "canada us border strange", "town only accessible through", "why is there a", "forbidden island", "most isolated town", "canada's odd one out", "real reason canada", "hidden canada"],
 "engineering": ["canada megaproject", "abandoned megaproject", "dam documentary", "tunnel under mountain", "world's biggest mine canada", "diamond mine", "oil sands", "abandoned mine canada", "railway mountain canada", "impossible road"],
 "wildlife": ["canada predator", "wild boar canada", "grizzly canada documentary", "wolves canada", "animal invasion", "beaver dam"],
 "winter_now": ["el nino winter", "canada no snow", "canada winter 2026", "ski resort no snow", "polar vortex 2026", "banff winter"],
 "history_mystery": ["ghost town canada", "abandoned town canada", "lost gold canada", "klondike", "hudson's bay company", "forgotten canada history", "secret military base canada", "cold war canada"],
}
def main():
    rows = json.load(open(OUT)) if os.path.exists(OUT) else {}
    s = session(); jobs = [(g, q, v) for g, qs in Q.items() for q in qs for v in VAR]
    for i, (g, q, v) in enumerate(jobs):
        k = f"{g}|{q}|{v}"
        if k in rows: continue
        try:
            d = get_initial_data(s, "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(q) + "&sp=" + urllib.parse.quote(VAR[v]))
        except BotCheck as e:
            print("STOP", e); break
        except Exception as e:
            print("ERR", k, e); continue
        rows[k] = parse_search(d) if d else []
        if i % 10 == 0:
            json.dump(rows, open(OUT, "w")); print(i, "/", len(jobs), k, len(rows[k]), flush=True)
        polite_sleep(2.0, 4.0)
    json.dump(rows, open(OUT, "w")); print("done", len(rows), datetime.datetime.now(datetime.UTC).isoformat())
main()
