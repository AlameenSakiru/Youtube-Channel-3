"""Writes DESCRIPTION.md: title, description (odds, chapters, sources, photo credits all taken from the video's own data) and tags. Stops if YouTube's limits are passed."""
import re, collections, datetime as dt
from base import *
import scenes as S5, shots as S, vis as V
TITLE = "Canada's January Just Lost Its Cold Start. One Place Is a Coin Flip"
O = {**{k: v["cold"] for k, v in json.load(open(f"{DATA5}/other_places_{RUN}.json")).items()}, **S5.CH5["cold"]}; d = dt.datetime.strptime(RUN, "%Y%m%d"); run = f"{d:%B} {d.day}"; end = "January 30"
reg = {"B.C.": 0, "Alberta": 1, "Saskatchewan and Manitoba": 2, "Ontario": 3, "Quebec and Atlantic": 4, "The North": 5}
towns = "\n".join(f"{n}: " + " · ".join(f"{NICE.get(c, c)} {O[c]}" for c in S5.REG[i][1]) for n, i in reg.items())
T = {x["n"]: x["start"] for x in S.TL["sections"]}; ch = [(0, "The cold start is gone"), (T[2] - .2, "Find your city: from zero to fifty-fifty"), (T[3] - .2, "If the coin lands on cold"), (T[4] - .2, "Edmonton, January 2024"), (T[5] - .2, "January in one breath")]; chap = "\n".join(f"{int(max(0, t)) // 60}:{int(max(0, t)) % 60:02d} {n}" for t, n in ch)
used = []
for v in S.build():
    for k in ([v.key] if isinstance(getattr(v, "key", None), str) and getattr(v, "key") in V.PHOTO else []) + list(getattr(v, "k", ()) if type(v).__name__ == "Pair" else ()) + ([v.bg] if type(v).__name__ == "Card" and v.bg else []): used += [k] if k not in used else []
by = collections.OrderedDict()
for k in used:
    m = V.PHOTO[k]
    if "clip" in m and "lic" not in m: continue      # our own satellite clips; borrowed clips need their credit like photos do
    cap, rest = m["credit"].split(" · ", 1); a, lic = rest.rsplit(", ", 1); by.setdefault((a, lic), []); by[(a, lic)] += [cap] if cap not in by[(a, lic)] else []
photos = "\n".join(f"- {a}, {lic}: {'; '.join(c)}" for (a, lic), c in by.items()); lics = sorted({l for _, l in by}); U = {"CC BY 2.0": "by/2.0", "CC BY 4.0": "by/4.0", "CC BY 3.0": "by/3.0", "CC BY-SA 2.0": "by-sa/2.0", "CC BY-SA 3.0": "by-sa/3.0", "CC BY-SA 4.0": "by-sa/4.0"}; lic = " · ".join((["creativecommons.org/licenses/" + "/".join(U[l].split("/"))] if i == 0 else ["/" + U[l]])[0] for i, l in enumerate([l for l in lics if l in U])) + (" · creativecommons.org/publicdomain/zero/1.0" if "CC0" in lics else "")
DESC = f"""Canada's January just lost its cold start. On Christmas Eve, 6 of NOAA's 31 forecasts still brought a cold week to one of our 13 cities by January 10. Two days later: none. After that the odds climb, from zero in Halifax to a coin flip in Saskatchewan. Find your city on the way up.

A deep freeze is not the forecast. These are odds, not promises. For today's forecast and warnings: weather.gc.ca

YOUR TOWN: how many of the 31 forecasts bring one cold week by {end} (forecast of {run})
{towns}
0 = none. 15 or 16 = a coin flip.

Chapters
{chap}

Where is your city on the list? And do you want the cold to show up, or stay away?

How we counted: a cold week = seven days in a row averaging at least 5 °C below the 1991–2020 normal. Forecast = NOAA's GEFS model, 31 runs, corrected with each town's own recent error. Forecasts this far ahead are only odds, and they move with every new run.

Sources
- NOAA: GEFS forecasts of December 24, 26 and {d.day}, 2026 and December 27, 2023; GOES-18 and GOES-19 satellites; OISST sea temperature; GHCN-Daily
- Environment and Climate Change Canada: daily climate records; Jennifer Smith's comments in CBC News, December 8, 2026
- World Meteorological Organization, in CBC News, December 3, 2026 (El Niño); CBC News, January and March 2024 (Alberta's grid alert, warmest winter)
- Normals on the maps and January 2024 temperatures: ERA5, Copernicus Climate Change Service / ECMWF, CC BY 4.0. Contains modified Copernicus Climate Change Service information 2026. Neither the European Commission nor ECMWF is responsible for any use of it.
- Map outlines: Natural Earth

Photos and clips (Wikimedia Commons; places and dates are also on screen)
{photos}
Changes: cropped, darkened, text added. Our versions of CC BY-SA photos are shared under the same licences.
Licences: {lic}

Music and sounds: original, made for this channel.

#CanadaWeather #CanadaWinter #Alberta"""
TAGS = "canada winter forecast, canada winter forecast 2027, canada weather in january, january 2027 weather, weather forecast january 2027, canada winter weather forecast, canada winter prediction, alberta winter forecast, saskatchewan winter, saskatchewan weather forecast, manitoba winter forecast, ontario winter forecast 2027, bc winter forecast, polar vortex canada, polar vortex 2026 canada, el nino canada 2027, el nino canada winter, canada warm winter, cold weather in canada"
assert len(TITLE) <= 100 and "<" not in DESC and ">" not in DESC; print("title", len(TITLE), "| description", len(DESC), "of 5000 | tags", len(TAGS), "of 500"); assert len(DESC) <= 5000 and len(TAGS) <= 500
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

Every tag is a search that YouTube itself suggests in Canada (checked 28 December 2026).
"""); print(chap); print(photos)
