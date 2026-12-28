# Video 5: Canada's January Just Lost Its Cold Start. One Place Is a Coin Flip — research

**Status, 28 December 2026:** the channel owner asked for a video of more than ten minutes, so the five-minute script was replaced by a longer one with new research (`SCRIPT.md`, checks in `data/check_script.py`). The voice arrived on 28 December: 12:10 long, 99.5% of the words recognised, and every difference is only a spelling. All four "Regina" rhyme with China (checked on the sound itself against the narrator's own "nine" and "eighteen"). Loudness is even from part to part (−13.6 to −14.7 LUFS).

**Full rehearsal with a robot test voice, 28 December (that voice is never used in the video):** 11:13 long, 1920×1080, 30 pictures a second, −14.5 LUFS, no black gaps, words and pictures within 0.02 to 0.04 seconds of each other. Charts that stood empty for two or three seconds were filled afterwards. Rendering takes about 14 minutes.

**Finished file, 28 December:** `video/cold_start_1080p.mp4` (not in the repository, it is too large), 12:32, 1920×1080, −14.0 LUFS, peak −1.8 dBFS, no black gaps, words and pictures within 0.02 seconds. Sending limit in the chat: 400 MiB, so long videos need `-crf 19.6` or so.

**Newest data before publishing:** the 28 December forecast, which reaches 12 January so far, agrees with the title. The first ten days are milder than normal in all 13 cities (from +1.6 in Vancouver to +12.5 in Winnipeg); 1 of 31 versions has a cold week, in Whitehorse. Title checked again on YouTube: 245 results, none with "cold start", closest 0.54.

## The story in one paragraph
On 24 December, 6 of NOAA's 31 forecasts still brought a cold week to at least one of our 13 cities between 1 and 10 January. By 26 December none did: January lost its cold start. In 10 of the 31, no city gets a cold week all month, which has happened twice since 1951. The rest is a ladder, from zero in Halifax and St. John's to about half in Regina and Saskatoon. A brutal week shows up in only 3 of 31, so a deep freeze is **not** the forecast.

## New research for the longer version (28 December)
| Finding | Value | File |
|---|---|---|
| No cold week in any of the 13 cities, January 1–30 | 10 of 31 versions. In the station records since 1951: only 2001 and 2023, even if every missing day had been 25 °C below normal. A usual January: 8 of the 13 cities | `data/no_cold_at_all.py`, `data/check_2001_2023.py` |
| How often each city gets one in a usual January (1951–2026) | Halifax 45%, St. John's 19%, Vancouver 36%, Toronto 62%, Yellowknife 80%, Montréal 62%, Ottawa 62%, Winnipeg 81%, Whitehorse 79%, Edmonton 77%, Calgary 79%, Regina 79%, Saskatoon 82% | `data/usual_odds.py` |
| **Was this forecast right before?** Same model, same date (27 December), last six winters, 13 cities = 78 tests against airport thermometers | Under 1 in 4: 18 times, the cold week came 0 times. 14 to 17 of 31: 10 times, came 4. 25 or more: 20 times, came 16. The versions with no cold week anywhere: 0, 0, 2, 1, 4, 0 in the past six; 10 now | `data/track_record.py`, `data/track_table.txt` |
| Six forecasts in a row, 22 to 27 December, same dates in each | A cold week in Calgary, Edmonton, Regina or Saskatoon by 26 January: 18, 15, 17, 14, 16, 16 of 31. A cold start (1–10 January, any of 13 cities): 4, 3, 6, 1, 0, 0. A brutal Prairie week: 8, 7, 5, 4, 4, 3 | `data/odds_by_run.py` |
| **What the cold versions share** | In 17 of the 18 versions with a cold week in Alberta or Saskatchewan, air pressure over Yukon and the Northwest Territories is above the average of all versions on the fourth day of that week (+9 hPa on average; random draws never reach it). A strong high there (12 hPa or more, five days): 9 versions, 7 turn cold. January 2024 had it too: +19 to +22 hPa on 11–14 January | `data/what_flips_it.py` |
| Environment Canada on January 2024 | "an Arctic ridge of high pressure that was pulled down from the Northwest Territories" (Thomas Anderson, CBC, 13 January 2024) | `../07_january_outlook/sources/` |
| Edmonton's airport | December 2023: 6.5 °C above normal, 28 December +8.2. 5 January 2024 high −3.2; 12 January high −34.4, low −45.9; 30 January high +10.4 | `data/eccc_januaries.csv` |
| Rideau Canal Skateway | At least 30 cm of ice; never opened in winter 2022–23; 10 days in 2023–24 | `sources/cbc-2024-01-canal-opens.txt`, `sources/cbc-2024-02-canal-closes.txt` |
| December 2026 days | Ottawa +15.1 and Saskatoon −26.9 on 24 December; Montréal 15.8 on 15 December (as warm in December since 1951: 6 December 1951, 6 December 2001, 24 December 2015); Toronto above 0 °C every day from 1 to 27 December (lowest high: 0.1); Halifax 14.1 °C and 65.9 mm of rain on 25 December | `data/eccc_2026/` |
| Heating need in Winnipeg, 28 December to 3 January | 30% below normal (heating degree days under 18 °C) | `data/check_script.py` |
| January as a whole milder than normal | Winnipeg 31 of 31 versions, Saskatoon 22 | `data/more_facts.py` |

**Mistakes caught on the way:** (1) the "winter jacket" quote belongs to **Bill Merryfield**, not Jennifer Smith; the last January video has it wrong and needs the correction line in its description. The checker now looks at who is named before a quote. (2) "Saskatoon went from 4 to 16 of 31 in three days" compared a 16-day file with a 35-day file; with equal dates the number was steady (16, 15, 16, 11, 14, 15). (3) "Four other December days as warm in Montréal" was three; the fourth was before 1951.

## Correction: why the title changed (28 December)
The first title was "Canada's January Forecast Just Lost Its Cold, Except in One Place". It said more than the data. The change is real only for **the first ten days**. For the whole month the odds barely moved: a cold week in any of the 13 cities by 25 January showed up in 20, 17, 18, 15, 16 and 19 of 31 forecasts from 22 to 27 December, and in 13, 13, 11, 8, 7 and 12 of 31 outside Alberta and Saskatchewan. So the title now claims only the lost **cold start**.

## Checks made while building the maps (28 December)
- **Northeast B.C. is a coin flip too:** Fort Nelson 18 of 31, Fort St. John 15 (model error there is larger: spread 3.1 and 1.8 °C). The spoken lines stay true, because they are about "our thirteen cities", but the map shows that corner blue and the screen names it. By province, the average chance is highest in Saskatchewan (12.7 of 31) and Alberta (10.6), then B.C. (8.6), Yukon (6.2), Manitoba (6.1); everywhere else under 3.5.
- **78 more towns** have their own odds now (`data/other_places.py`, own 1991–2020 normal and own model error of 10–22 December). Some differ from the nearest big city: Prince Albert 11 against Saskatoon 16, Windsor 4 against Toronto 2. So the earlier idea of small print saying "like Calgary" was dropped.
- **"None of those forecasts starts one before January eleventh"** is true for Toronto, Ottawa and Montréal, and the script now names those three instead of "Ontario or Quebec". Of 15 Ontario and Quebec towns, one (Windsor) has one forecast that starts on 10 January.
- **How the maps are made:** the 31 forecasts on a 0.5° grid against ERA5 normals, minus a coast and mountain offset, then tied to 91 weather stations. On average the map misses a station's odds by 0.4 of 31. Nowhere does it show more than the nearest stations support (plus 2 of 31).
- **Halifax, 25 December 2026:** 65.9 mm of precipitation, high of 14.1 °C, after 12 cm of snow on the ground the day before (Environment Canada). The satellite pictures of that storm are in the video.

## Definitions
- **Forecast:** NOAA's GEFS model, 31 versions, run of 27 December 2026 unless another date is given. 13 cities. Each city is corrected with its own error over 10 to 22 December (model start value against Environment Canada).
- **Cold week:** seven days in a row averaging 5 °C or more below normal. **Brutal week:** 10 °C or more. **Normal:** 1991–2020, same dates.

## The numbers and where they come from
| Fact | Value | File |
|---|---|---|
| Cold week in any city, 1–10 January, by forecast date | 24 Dec: 6 · 25 Dec: 1 · 26 Dec: 0 · 27 Dec: 0 of 31 (21–23 Dec: 3, 4, 3) | `data/gefs_cities_*.json` |
| Cold week by 30 January, Alberta and Saskatchewan | 25 Dec: 14 · 26 Dec: 18 · 27 Dec: 18 of 31 | same |
| By city, 27 Dec | Saskatoon 16, Regina 15, Calgary 12, Edmonton 10, Whitehorse 8, Winnipeg 5, Ottawa 4, Montréal 3, Toronto 2, Yellowknife 2, Vancouver 1, Halifax 0, St. John's 0 | same |
| Start of the first cold week, Alberta and Saskatchewan | middle 13 January, from 5 to 24 January | same |
| Brutal week by the end of January | 3 of 31, starting 12, 13 and 16 January. Same forecast date in 2023: 14 of 31 | `data/other_checks.txt` |
| 1–10 January against normal, middle forecast | above normal in all 13 cities, from +1.2 (Vancouver) to +10.4 (Yellowknife); also in the forecasts of 25 and 26 December | `data/gefs_cities_*.json` |
| First start of a cold week in Ontario and Quebec | 11, 14, 15, 18 and 19 January (5 forecasts); 20 January in the two forecasts before | same |
| Coldest night in a cold (not brutal) late-January week, middle of past cases since 1951 | Calgary −25, Regina −32, Edmonton −34, Saskatoon −35 | `data/past_cold_weeks.csv` |
| December 1–27 | Montréal, Ottawa, Toronto and Yellowknife second-warmest since 1950 (one or two incomplete Decembers each). Halifax too, but its record only starts in 1961, so it is not named | `data/december_2026_so_far.csv` |
| Polar vortex breaks down by 30 January | 11 of 31 | `data/other_checks.txt` |
| Effect of past breakdowns on the Prairies | 0.7 °C colder than the same dates without one (36 cases) | `../07_january_outlook/data/vortex_test.txt` |
| −45.9 °C at Edmonton's airport, 12 January 2024 | Environment Canada daily file | `../07_january_outlook/data/eccc_2026/` |
| Emergency alert, 13 January 2024, 6:44 p.m.; as little as 10 MW in reserve; record demand of 12,384 MW on 11 January | CBC, January 2024 | `../07_january_outlook/sources/` |
| Strongest El Niño since the start of modern datasets in 1950 | World Meteorological Organization, in CBC, 3 December 2026 | `../07_january_outlook/sources/` |
| Western and central Canada usually milder in El Niño winters | CBC, 2026 | `../07_january_outlook/sources/` |
| Warmest winter in Canada's records (2023–24) | CBC, March 2024 | `../07_january_outlook/sources/` |
| Environment Canada's winter outlook: Quebec over 90%, southern Alberta 50–70% | map of 30 November 2026 | `../07_january_outlook/RESEARCH.md` |
| Atlantic Canada and the freezing mark | Jennifer Smith, Environment Canada, in CBC, 8 December 2026 (paraphrased there, not a direct quote) | `../07_january_outlook/sources/` |

## Before publishing
1. Run the newest forecast (`../07_january_outlook/data/gefs_cities.py YYYYMMDD 35`, then `data/cold_weeks.py`). If a spoken number has moved, record only that section again. If Alberta and Saskatchewan no longer stand out, change the title.
2. Repeat the title check on YouTube (it was not answering on 28 December; 8,658 stored titles, closest 0.43).
3. `echo YYYYMMDD > run.txt`, then `data_grid.py`, `data/other_places.py run`, `data_anom.py`, `data_charts.py`, `data_fields.py`, `make_description.py`: boards, maps and description take the newest numbers by themselves. The spoken odds are in `base.py` (`SPOKEN`).

## Title, thumbnail and shape
- **Title:** "Canada's January Just Lost Its Cold Start. One Place Is a Coin Flip" (67 characters). True: 6 of 31 down to 0 for 1 to 10 January; 18 of 31 for Alberta or Saskatchewan by 30 January, 17 of 31 for Regina or Saskatoon alone. Unused on YouTube on 28 December (8,667 titles, closest 0.31). It keeps the tested pattern: "Canada" + the season + "just", no number, no question, one part of the country teased.
- **Thumbnail used: the channel owner's own design** (flag + "JANUARY", "STILL COLD?", Alberta and Saskatchewan in blue with a snowflake). It reads better than ours at phone size and explains itself; the question is answered at 0:16. Not stored here.
- **Tags, hashtags and the first lines of the description:** `tags/TAGS_RESEARCH.md`. Our own test found no visible effect of tags; the title and the first lines carry the search, so the description now opens with what Canadians type.
- **Our spare thumbnail:** `video/thumbnail.jpg`, the whole map of Canada in warm colours, Alberta and Saskatchewan icy blue, one arrow, and "50/50". It adds to the title instead of repeating it. Second option with the words COIN FLIP: `video/thumbnail_option2.jpg`. Both made by `video/build/thumb.py`, map from Natural Earth (public domain). ("ONLY HERE" was dropped: Whitehorse has about one chance in four.)
- **Shape:** a climb from the lowest odds to the highest, so everyone waits for their city, the odds keep rising, and the cold story comes at the top. A night in Edmonton is promised at 0:35 and told at about 3:00.
- **Blind reads:** two readers gave the first two versions 4 out of 10 each. The second suggested the climb. A third compared three versions without being told which was which: the climb came first, the first version last. Its complaints were then fixed: odds are spoken as "one in fifteen" (a bare "two" sounds like degrees), "coin flip" now says what it is about, and the recap no longer clashes with the start dates. These are opinions, not audience data. The real test is how many viewers are still there at 1:15.
- **Wrong lines caught on the way:** "a strong El Niño doing what it usually does" (in our own data, strong El Niño winters often brought brutal early-January weeks to the Prairies), "the warmest New Year's week" for Winnipeg (it is the furthest above normal after Yellowknife, not the warmest), and "somewhere in Canada" (we measure 13 cities).
- **Dropped idea:** "Canada's cold went to Siberia". Siberia is close to normal this December.
