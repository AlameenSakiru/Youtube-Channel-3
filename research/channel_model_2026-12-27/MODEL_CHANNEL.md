# Which channel should True West Canada model? (27 December 2026)

**Pick: Sleetly Canada.** Copy its method, never its titles. Beat it on proof, sources and real satellite footage.

## What was checked
- 230 YouTube searches of this month's uploads (3,000+ videos), and the own pages of 286 channels.
- Failures were counted, not just winners.
- A "hit" is a video over 20,000 views. Watch hours are **estimates**: views x length x 35% watched.

## The finalists

| Channel | Age | Videos | Subscribers | Typical video, last 31 days | Hits | Verdict |
|---|---|---|---|---|---|---|
| **Sleetly Canada** (winter, all of Canada) | Created 15 Nov 2026 | 7 | 8,290 | 109,500 | 5 of 6 | **Model this** |
| Northbound Geo (roads, bridges) | Account from 2007, first video 3 weeks ago | 14 | 2,220 | 22,000 | 64% | Best runner-up. Relies on other people's footage |
| Hidden Canada (geology) | Account from 2007 | 94 | 14,700 | 24,000 | 52% | Good, but hit or miss (3,300 to 203,000) and needs 22 minutes |
| Everything Ontario (lists) | Created 25 Oct 2026 | 13 | 3,410 | 37,500 | 67% | "12 Most Hated Towns" lists: the template style YouTube warns about |
| The Hidden Provinces ("we drained...") | Account from 2019 | 81 | 16,500 | 34,000 | 72% | Fading: its two newest got about 1,500 |
| Canada Decision (trade fights) | 2 weeks | 20 | 2,540 | 125,000 | 72% | Politics. Not for us |

## Why Sleetly Canada
1. **New, small and fast.** 1.77 million views in 40 days. Its first video got 1.1 million. +900 subscribers in the last four days.
2. **Few videos, more work in each.** About one a week, 10 to 17 minutes.
3. **Best odds of any type.** Share of channels that got a hit this month: winter weather 39%, military 33% (only 12 channels), lists 27%, megaprojects 21%, geology 18%, roads 13% (`out_families.txt`).
4. **Our own numbers agree.** Weather: 1,298 and 924 views. Roads: 465 and 240.
5. **We already have the tools:** official records since 1950, NOAA's model runs, maps.
6. **The gap is Canada.** "Sleetly USA" (same name and wording, perhaps the same owner) has 29 short videos and 59 subscribers.

## Why not Northbound Geo
- Its frames carry labels like "VIDEO: CBC NEWS" and "THE CANADIAN PRESS", and its descriptions credit about 20 other channels. Copyright claims and a refused monetisation review are real risks.
- 26 channels made short "why/how" videos on Canadian roads this month. Only Northbound Geo got a hit. Near-copies of its titles got 6 and 11 views.

## What to copy from Sleetly
1. One big question about the **whole country**, about once a week.
2. Something that **just changed**, published the same day or the day after.
3. **Region by region**, so every viewer gets their part.
4. A look back at **how the last forecast did**.
5. Thumbnails: the whole map of Canada, bold flat colours, one to three words, one arrow. (Flops use this too. It is the entry ticket, not the secret.)
6. A different kind of picture every few seconds. **Today its videos look better than ours.**

## What we do better
1. **Real satellite footage** made from NOAA's public-domain data (`scripts/satellite_loop.py`, `scripts/satellite_clip.py`; sample made 27 Dec).
2. **Real odds:** "3 of NOAA's 31 runs", city by city.
3. **Sources** on screen and in the description. Sleetly's descriptions list none for its forecasts or footage.
4. **Honest titles.** They cost nothing (next section).

## Title rules from 574 videos on 34 weather channels (`out_titles_test.txt`, `out_titles_robust.txt`)
| Title | Against the channel's normal | Over 20,000 views |
|---|---|---|
| Something just changed ("just", "about to", "finally") | 1.60x, better in 18 of 23 channels | 22% (others 6%) |
| Scary word in capitals | 1.00x, better in 6 of 14 channels | 14% (others 10%) |
| Has a number | 0.97x | 3% (others 17%) |
| Question | 0.90x | 6% (others 12%) |

**Best recipe:** Canada + the season + something that just changed, no number, no question. Calm versions: 32% over 20,000 views (41 videos). Versions with capitals or emoji: 27% (11 videos). All videos: 10%.

## Never copy a title (`out_copies.txt`)
57 originals that passed 20,000 views were copied 84 times. Originals: typically 83,000 views. **Copies: typically 608.** Only 5 copies beat the original.

## The monetisation warning
**Foundry** (Canadian, 63 researched documentaries, about 9,000 subscribers) says YouTube demonetised it for "Generic or Repetitive Content" and rejected its appeal without an example. YouTube's rule targets work that looks made from a template. So: fewer videos, a different shape each time, our own analysis on screen, sources listed, no daily uploads.

## Honest odds
- Of 38 new Canadian weather channels, 16 (42%) had a hit and 8 (21%) look past 1,000 subscribers and 4,000 hours.
- The first hit usually comes early: 9 of 35 channels had it in their first three videos. After three misses, 6 of 26 ever got one.
- We have four videos and no hit. **My estimate: about 1 in 4 for a hit in January, 1 in 10 at best for both marks by 31 January.**
- 1,000 subscribers takes roughly 200,000 to 335,000 views at these channels' rates.
- **Missing 31 January is not the end.** From 1 February new channels need 8,000 hours instead of 4,000, but 7 of the 8 weather channels past 1,000 subscribers earned about 8,000 or more hours per 1,000 subscribers. Subscribers are the real hurdle.
- It is seasonal. Interest will fade by March, then spring floods and wildfire season are the natural next subjects.

## Plan to 31 January
| When | What |
|---|---|
| 31 Dec | NOAA updates its January outlook. Final December station numbers come in |
| **1-2 Jan** | **Video 1 on the new model:** how December really finished, and what just changed for January |
| About weekly | Only when something really changes. NOAA's runs checked daily |
| 14 Jan | NOAA's El Niño update |
| 31 Jan | February outlook |

**Stop rule:** three videos. These videos earn nearly everything in three days (typically only +12% after that), so if none passes 5,000 views in its first three days, change the plan.

**What the data shows today (to be redone on 31 Dec):**
- 1-26 December: all 14 cities warmer than normal. Montréal, Ottawa and Toronto second-warmest since 1950, behind 2015.
- NOAA run of 26 Dec: a brutal Prairie week in 0 of 31 runs by 16 January, 3 of 31 by 24 January.

**Idea tested and dropped:** "Canada's cold went to Siberia". Station normals against NOAA's daily starting temperatures show Siberia close to normal this December.

## Limits
- The videos themselves were not watched. This rests on titles, thumbnails, three frames from inside each video, descriptions and view counts.
- Search only shows channels YouTube already surfaces, so true odds are lower.
- Views belong to other channels. They show where the audience is, not what ours will get.
- Thumbnails and frames were studied but not saved here. They are other people's work.

## Files
`discover.py`, `format_test.py`, `wx_more.py` (searches) · `read_channels.py`, `feeds.py`, `ages.py` (channel pages) · `measure.py`, `momentum.py`, `families.py`, `format_result.py`, `wx_census.py`, `titles_test.py`, `titles_robust.py`, `copies.py` (analysis; results in `out_*.txt`) · `thumbs.py`, `frames.py` (thumbnails and frames, temporary folder only). Email addresses in other channels' descriptions were removed from the saved data.

Sources on YouTube's rule: [YouTube Help, monetization policies](https://support.google.com/youtube/answer/1311392?hl=en) and [TechCrunch, 20 July 2026](https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/), both read as search summaries only. Foundry's account is from its own video description, 22 December 2026.
