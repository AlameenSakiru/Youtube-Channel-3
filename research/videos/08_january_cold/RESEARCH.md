# Video 5: Canada's January Forecast Just Lost Its Cold, Except in One Place — research

**Status, 28 December 2026:** script written and checked (`SCRIPT.md`, 66 checks in `data/check_script.py`, all good). Waiting for the voice recording. **Target:** publish 30 December.

## The story in one paragraph
On 24 December, 6 of NOAA's 31 forecasts still had a cold week somewhere in Canada between 1 and 10 January. By 26 December none did. Later in the month the country splits: in Alberta and Saskatchewan about half of the forecasts bring one cold week, everywhere else the odds are low, and in Halifax and St. John's they are zero. A brutal week shows up in only 3 of 31, so a deep freeze is **not** the forecast.

## Definitions
- **Forecast:** NOAA's GEFS model, 31 versions, run of 27 December 2026 unless another date is given. 13 cities. Each city is corrected with its own error over 10 to 22 December (model start value against Environment Canada).
- **Cold week:** seven days in a row averaging 5 °C or more below normal. **Brutal week:** 10 °C or more. **Normal:** 1991–2020, same dates.
- **"Moves with":** the weekly temperatures of the two places rise and fall together across the 31 versions (correlation 0.90 or higher, `data/near.txt`). Places below 0.90 are not named: Fort McMurray, Thunder Bay, Sudbury, Prince George, Saguenay, Fredericton.

## The numbers and where they come from
| Fact | Value | File |
|---|---|---|
| Cold week in any city, 1–10 January, by forecast date | 24 Dec: 6 · 25 Dec: 1 · 26 Dec: 0 · 27 Dec: 0 of 31 (21–23 Dec: 3, 4, 3) | `data/gefs_cities_*.json` |
| Cold week by 30 January, Alberta and Saskatchewan | 25 Dec: 14 · 26 Dec: 18 · 27 Dec: 18 of 31 | same |
| By city, 27 Dec | Saskatoon 16, Regina 15, Calgary 12, Edmonton 10, Whitehorse 8, Winnipeg 5, Ottawa 4, Montréal 3, Toronto 2, Yellowknife 2, Vancouver 1, Halifax 0, St. John's 0 | same |
| Start of the first cold week, Alberta and Saskatchewan | middle 13 January, from 5 to 24 January | same |
| Brutal week by the end of January | 3 of 31, starting 12, 13 and 16 January. Same forecast date in 2023: 14 of 31 | `data/other_checks.txt` |
| Coldest night in a cold (not brutal) late-January week, middle of past cases since 1951 | Calgary −25, Regina −32, Edmonton −34, Saskatoon −35 | `data/past_cold_weeks.csv` |
| December 1–27 | Montréal, Ottawa, Toronto and Yellowknife second-warmest since 1950 (one or two incomplete Decembers each). Halifax too, but its record only starts in 1961, so it is not named | `data/december_2026_so_far.csv` |
| Polar vortex breaks down by 30 January | 11 of 31 | `data/other_checks.txt` |
| Effect of past breakdowns on the Prairies | 0.7 °C colder than the same dates without one (36 cases) | `../07_january_outlook/data/vortex_test.txt` |
| −45.9 °C at Edmonton's airport, 12 January 2024 | Environment Canada daily file | `../07_january_outlook/data/eccc_2026/` |
| Warmest winter in Canada's records (2023–24) | CBC, March 2024 | `../07_january_outlook/sources/` |
| Environment Canada's winter outlook: Quebec over 90%, southern Alberta 50–70% | map of 30 November 2026 | `../07_january_outlook/RESEARCH.md` |
| Atlantic Canada and the freezing mark | Jennifer Smith, Environment Canada, in CBC, 8 December 2026 | `../07_january_outlook/sources/` |

## Before publishing
1. Run the newest forecast (`../07_january_outlook/data/gefs_cities.py YYYYMMDD 35`, then `data/cold_weeks.py`). If a spoken number has moved, record only that section again. If Alberta and Saskatchewan no longer stand out, change the title.
2. Repeat the title check on YouTube (it was not answering on 28 December; 8,658 stored titles, closest 0.43).
3. Use the newest numbers on the city boards and show the forecast date.

## Title, thumbnail and shape
- **Title test:** `research/channel_model_2026-12-27/out_title_words.txt`. "Canada" + "just" + "forecast": 30% of videos over 20,000 views, against 10% for all weather titles.
- **Thumbnail idea:** the whole map of Canada in warm colours, Alberta and Saskatchewan icy blue, one arrow, two words: ONLY HERE.
- **Shape:** `channel/SCRIPT_RULES.md`. The answer is in the first sentence, 7 places are named in the first 30 seconds, no lesson in the first two minutes, one reason to subscribe at about 2 minutes, and every picture moves.
- **Dropped idea:** "Canada's cold went to Siberia". Siberia is close to normal this December.
