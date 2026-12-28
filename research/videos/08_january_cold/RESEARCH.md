# Video 5: Canada's January Just Lost Its Cold Start. One Place Is a Coin Flip — research

**Status, 28 December 2026:** script rewritten after three blind reads, and checked (`SCRIPT.md`, 59 checks in `data/check_script.py`, all good). The new title was approved on 28 December. Waiting for the voice recording; the pictures, music, description and captions are built (`video/build/`). **Target:** publish 30 December.

## The story in one paragraph
On 24 December, 6 of NOAA's 31 forecasts still brought a cold week to at least one of our 13 cities between 1 and 10 January. By 26 December none did: January lost its cold start. The rest of the month is a ladder, from zero in Halifax and St. John's to about half in Regina and Saskatoon. A brutal week shows up in only 3 of 31, so a deep freeze is **not** the forecast.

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
| Atlantic Canada and the freezing mark | Jennifer Smith, Environment Canada, in CBC, 8 December 2026 | `../07_january_outlook/sources/` |

## Before publishing
1. Run the newest forecast (`../07_january_outlook/data/gefs_cities.py YYYYMMDD 35`, then `data/cold_weeks.py`). If a spoken number has moved, record only that section again. If Alberta and Saskatchewan no longer stand out, change the title.
2. Repeat the title check on YouTube (it was not answering on 28 December; 8,658 stored titles, closest 0.43).
3. `echo YYYYMMDD > run.txt`, then `data_grid.py`, `data/other_places.py run`, `data_anom.py`, `data_charts.py`, `data_fields.py`, `make_description.py`: boards, maps and description take the newest numbers by themselves. The spoken odds are in `base.py` (`SPOKEN`).

## Title, thumbnail and shape
- **Title:** "Canada's January Just Lost Its Cold Start. One Place Is a Coin Flip" (67 characters). True: 6 of 31 down to 0 for 1 to 10 January; 18 of 31 for Alberta or Saskatchewan by 30 January, 17 of 31 for Regina or Saskatoon alone. Unused on YouTube on 28 December (8,667 titles, closest 0.31). It keeps the tested pattern: "Canada" + the season + "just", no number, no question, one part of the country teased.
- **Thumbnail:** `video/thumbnail.jpg`, the whole map of Canada in warm colours, Alberta and Saskatchewan icy blue, one arrow, and "50/50". It adds to the title instead of repeating it. Second option with the words COIN FLIP: `video/thumbnail_option2.jpg`. Both made by `video/build/thumb.py`, map from Natural Earth (public domain). ("ONLY HERE" was dropped: Whitehorse has about one chance in four.)
- **Shape:** a climb from the lowest odds to the highest, so everyone waits for their city, the odds keep rising, and the cold story comes at the top. A night in Edmonton is promised at 0:35 and told at about 3:00.
- **Blind reads:** two readers gave the first two versions 4 out of 10 each. The second suggested the climb. A third compared three versions without being told which was which: the climb came first, the first version last. Its complaints were then fixed: odds are spoken as "one in fifteen" (a bare "two" sounds like degrees), "coin flip" now says what it is about, and the recap no longer clashes with the start dates. These are opinions, not audience data. The real test is how many viewers are still there at 1:15.
- **Wrong lines caught on the way:** "a strong El Niño doing what it usually does" (in our own data, strong El Niño winters often brought brutal early-January weeks to the Prairies), "the warmest New Year's week" for Winnipeg (it is the furthest above normal after Yellowknife, not the warmest), and "somewhere in Canada" (we measure 13 cities).
- **Dropped idea:** "Canada's cold went to Siberia". Siberia is close to normal this December.
