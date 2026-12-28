"""Writes DESCRIPTION.md: title, description (odds, chapters, sources, photo credits all taken from the video's own data) and tags. Stops if YouTube's limits are passed."""
import re, collections, datetime as dt
from base import *
import scenes as S5, shots as S, vis as V
TITLE = "Canada's January Just Lost Its Cold Start. One Place Is a Coin Flip"
O = {**{k: v["cold"] for k, v in json.load(open(f"{DATA5}/other_places_{RUN}.json")).items()}, **S5.CH5["cold"]}; d = dt.datetime.strptime(RUN, "%Y%m%d"); run = f"{d:%B} {d.day}"; end = "January 30"
reg = {"B.C.": 0, "Alberta": 1, "Saskatchewan and Manitoba": 2, "Ontario": 3, "Quebec and Atlantic": 4, "The North": 5}
towns = "\n".join(f"{n}: " + " · ".join(f"{NICE.get(c, c)} {O[c]}" for c in S5.REG[i][1]) for n, i in reg.items())
T = {x["n"]: x["start"] for x in S.TL["sections"]}; ch = [(0, "The cold start is gone")] + [(T[k] - .2, n) for k, n in ((2, "The climb: Halifax to Ottawa"), (3, "Winnipeg to Saskatoon"), (4, "78 more towns"), (5, "What flips the coin"), (6, "If it lands on cold"), (7, "Edmonton, January 2024"), (8, "Could it happen again?"), (9, "Can you trust this forecast?"), (10, "January in one breath"))]; chap = "\n".join(f"{int(max(0, t)) // 60}:{int(max(0, t)) % 60:02d} {n}" for t, n in ch)
used = []
for v in S.build():
    for k in ([v.key] if isinstance(getattr(v, "key", None), str) and getattr(v, "key") in V.PHOTO else []) + list(getattr(v, "k", ()) if type(v).__name__ == "Pair" else ()) + ([v.bg] if type(v).__name__ == "Card" and v.bg else []): used += [k] if k not in used else []
by = collections.OrderedDict()
for k in used:
    m = V.PHOTO[k]
    if "clip" in m and "lic" not in m: continue      # our own satellite clips; borrowed clips need their credit like photos do
    cap, rest = m["credit"].split(" · ", 1); a, lic = rest.rsplit(", ", 1); by.setdefault((a, lic), []); by[(a, lic)] += [cap] if cap not in by[(a, lic)] else []
MON = "January|February|March|April|May|June|July|August|September|October|November|December"; short = lambda c: re.sub(rf",? (?:{MON})(?: \d+,)? (\d{{4}})$", r" \1", c)      # the exact month is on screen and in CREDITS.md
photos = "\n".join(f"- {a}, {lic}: {'; '.join(dict.fromkeys(short(x) for x in c))}" for (a, lic), c in by.items()); lics = sorted({l for _, l in by}); U = {"CC BY 2.0": "by/2.0", "CC BY 4.0": "by/4.0", "CC BY 3.0": "by/3.0", "CC BY-SA 2.0": "by-sa/2.0", "CC BY-SA 3.0": "by-sa/3.0", "CC BY-SA 4.0": "by-sa/4.0"}; lic = " · ".join((["creativecommons.org/licenses/" + "/".join(U[l].split("/"))] if i == 0 else ["/" + U[l]])[0] for i, l in enumerate([l for l in lics if l in U])) + (" · creativecommons.org/publicdomain/zero/1.0" if "CC0" in lics else "")
DESC = f"""Canada's winter weather forecast for January 2027, city by city. The cold start is gone in this El Niño winter. Will real cold still reach Alberta, Saskatchewan, Ontario or your town? The odds of one cold week climb from zero in Halifax to a coin flip in Saskatchewan. Find your city on the way up.

Subscribe to see your city's odds move: https://www.youtube.com/@TrueWestCanada?sub_confirmation=1

A deep freeze is not the forecast. These are odds, not promises. For today's forecast and warnings: weather.gc.ca

YOUR TOWN: how many of the 31 forecasts bring one cold week by {end} (forecast of {run})
{towns}
0 = none. 15 or 16 = a coin flip.

Chapters
{chap}

How we counted: a cold week = seven days in a row averaging at least 5 °C below the 1991–2020 normal, January 1–30. Forecast = NOAA's GEFS model, 31 runs, corrected with each town's own recent error. The test: the last six winters, against airport thermometers.

Sources
- NOAA: GEFS forecasts, December 2020 to 2026; GOES-18 and GOES-19 satellites; OISST; GHCN-Daily
- Environment and Climate Change Canada: daily climate records
- CBC News: December 3 and 8, 2026 (El Niño; Jennifer Smith and Bill Merryfield, Environment Canada); January 12–21, February 25 and March 2024 (Alberta's grid, Thomas Anderson, Rideau Canal, warmest winter)
- Normals on the maps, January 1998 and 2024: ERA5, Copernicus Climate Change Service / ECMWF, CC BY 4.0. Neither the European Commission nor ECMWF is responsible for any use of it.
- Maps: Natural Earth

Photos and clips (Wikimedia Commons; place and date on screen)
{photos}
Changes: cropped, darkened, text added. Our versions of CC BY-SA photos are shared under the same licences.
Licences: {lic}

Music and sounds: original.

#CanadaWeather #CanadaWinter #AlbertaWeather"""
TAGS = "canada weather in january, canada winter forecast 2027, canada winter weather forecast, canada winter prediction, canada warm winter, alberta winter forecast, saskatchewan winter 2026, saskatchewan weather forecast, manitoba winter forecast, ontario winter forecast 2027, quebec winter forecast, bc winter forecast, western canada weather forecast, toronto winter forecast, ottawa winter predictions, canada polar vortex, el nino canada, el nino western canada, el nino alberta"; TL = sum(len(t) + 3 for t in TAGS.split(", ")) - 1      # YouTube also counts the quotation marks around tags with spaces
assert len(TITLE) <= 100 and "<" not in DESC and ">" not in DESC; print("title", len(TITLE), "| description", len(DESC), "of 5000 | tags", len(TAGS), "of 500"); B = len(DESC.encode("utf8")); print("bytes", B); assert max(len(DESC), B) <= 5000 and TL <= 500; print("tags with quotation marks", TL)      # Studio counts characters, YouTube's programming interface counts bytes: stay under both
open("/home/user/Youtube-Channel-3/research/videos/08_january_cold/DESCRIPTION.md", "w").write(f"""# Video 5: YouTube title, description and tags

Made by `video/build/make_description.py` from the video's own data (forecast of {run}). Run it again after every change, so odds, chapters and credits always match the video.

**Title ({len(TITLE)} characters):**

```
{TITLE}
```

## Description ({len(DESC)} of 5,000 characters)

```
{DESC}
```

## Tags ({len(TAGS)} of 500 characters)

```
{TAGS}
```

Every tag is a search that YouTube itself suggests in Canada, and YouTube answers it with Canadian winter weather. How they were chosen: `tags/TAGS_RESEARCH.md` (28 December 2026).
"""); print(chap); print(photos)
