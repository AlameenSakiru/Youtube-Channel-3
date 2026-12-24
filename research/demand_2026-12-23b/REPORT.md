# What is working now for new small channels, and would it work for us? (23-24 Dec 2026)

**Answer: Canadian winter outlooks. The next video: El Niño has the winter, but January could change that.**
BC Ferries is parked. Its dossier stays in `research/videos/06_bc_ferries/`.

## The rule
A format passes only if several different small channels are getting hits now, late arrivals still win, and failures are counted. A "hit" is a video over 20,000 views.

## Every format through the same test
YouTube searches for "this month", sorted by relevance so that flops show up, news and official channels removed (`final_table.py`, `final_table.txt`).

| Format | Channels that tried | Got a hit |
|---|---|---|
| **Canadian winter outlooks** | 30 | **27%** |
| How people live in the Canadian North | 37 | 19% |
| Roads and bridges, BC and Alberta (BC Ferries' group) | 21 | 14% |
| Lists of towns | 28 | 14% |
| Wildlife and predators | 35 | 14% |
| City explainers | 15 | 13% |
| History of one town | 18 | 11% |

## New weather channels, followed one by one (`weather_channels.py`)
25 new small channels that post Canadian weather, most of them a month old or less:
- 9 have had a hit.
- 6 are past 1,000 subscribers.
- 9 look past 4,000 watch hours. **Estimate only:** views x length x 35% watched.
- **5 look past both** thresholds, within about a month.

| Channel | First listed upload | Subscribers | Videos | Best |
|---|---|---|---|---|
| Sleetly Canada | 1 month ago | 7,390 | 6 | 1,100,000 |
| Jet Stream Canada | 1 month ago | 2,350 | 18 | 281,000 |
| IsobarWeatherCanada | 1 month ago | 1,850 | 30 | 125,000 |
| Crazy Weather Canada | 2 weeks ago | 1,830 | 26 | 139,000 |
| Canada Weather Watch | 4 weeks ago | 1,200 | 26 | 182,000 |
| True Latitude | 1 month ago | 539 | 22 | 122,000 |

The failures are severe: a dozen channels have typical videos under 100 views.

## What separates winners from losers
| | Typical views | Over 20,000 |
|---|---|---|
| Videos about **the season** (98) | 3,000 | 23% |
| **Storm alerts** (137) | 151 | 4% |

- **Correction, 24 Dec:** the group below was drawn too loosely and flatters the idea. Counted strictly, "winter is late or pushed back" gave a hit to only 2 of 6 channels (`title_idea.py`).
- **The winning question** (`real_winter.py`): 25 videos from 9 new channels asking when real winter starts. Typical 13,000 views, 76% over 5,000, 28% over 20,000. Their other 318 videos: typical 239.
- **Whole-Canada titles win.** On six of these channels, titles naming Canada passed 20,000 views 36% of the time (78 videos). Western-only titles: 1 of 6.
- Winners are calm, map-led and use Environment Canada data. Losers use capitals, "ALERT" and strings of numbers.
- Length is not decisive. Most hits run 6 to 11 minutes.

## The closest comparison to us
Same El Niño, same month:
- Ours: about Canada's **North**, 17 minutes, **923 views** (our best).
- True Latitude (539 subscribers): "Here's What El Niño Has Done to **Canada** So Far", 8 minutes, **59,000**.

## Why not "Living in the Yukon"
It looked excellent at first: a 657-subscriber channel got 31,000 views in four days. Counting failures, only **4 of 31** small channels got a northern hit (`compare.py`). It also needs 30+ minutes: under 30 minutes, 1 of 28 videos passed 5,000 views; over 30, 46% did. Keep it as the second choice.

## Reasons to be careful
1. **No guarantee.** About three in four channels that tried outlooks this month did not get a hit.
2. The "real winter" pattern was chosen after seeing the winners, so expect lower numbers than 13,000.
3. **The window is closing slowly.** The better channels: 38% of videos over 20,000 in late November, about 25% in the last two weeks. The question expires when winter arrives.
4. These videos age fast. The winners post several a week (Sleetly managed with six in a month).
5. Search only shows channels YouTube already surfaces, so true odds are lower for every format.
6. Our name says West; the winning titles say Canada. Cover the West first inside a Canada-wide video.
7. People may rely on it. Use official forecasts, show the source and date, never invent a warning.

## The video
- **Title (changed 24 Dec):** ***Canada's Winter Belongs to El Niño. January Could Change That*** (61 characters). Unused: closest of 1,380 titles is 0.63 (`title_check3.py`).
- **Why it changed** (`title_form.py`, `title_idea.py`): across the new weather channels, titles that open with a question became hits 6% of the time; plain statements 15-16%. Titles of 50-62 characters did best. The first pick opened with a question and had 68.
- **The idea behind it:** two forces fighting over the winter. 4 of the 5 channels that tried it got a hit (11 videos). "The forecast just changed" is the best-tested idea: 6 of 13 channels, 41% of 39 videos.
- **Rejected:** "Canada's Winter Is Late..." (used three times: 35, 653 and 1,900 views) and "El Niño vs the Polar Vortex: Who..." (195 and 21 views).
- **Is it true?** Environment Canada, 8 Dec: "a warmer than normal winter across Canada", with El Niño "likely a main cause" of the very warm November (CBC, saved as `cbc-eccc-winter-forecast.html`). The January part is **not confirmed**: some models weaken the polar vortex in mid-January, others do not. NOAA's updated January outlook is expected 31 Dec. If the signal fades, change the title.
- **Length:** 7 to 9 minutes, about 1,300 words.
- **Our own evidence:** what January and February did across Canadian cities in past very strong El Niño winters (1982-83, 1997-98, 2015-16), from Environment Canada records.
- **To verify first:** Environment Canada's January and seasonal outlooks; NOAA's 10 Dec update (search result: 96% chance of a very strong El Niño, record odds cut to 25%); any mid-January polar vortex disruption, which so far comes only from a private forecaster.
- **Reuse:** El Niño facts from `research/videos/04_missing_winter/`, plus our map and chart tools.
- **Needs:** network access to Environment Canada and NOAA data.
