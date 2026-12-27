# Tags for the January outlook video: what we checked (24 December 2026)

**Result:** 20 tags, 480 of 500 characters (in `DESCRIPTION.md`), and the hashtags `#CanadaWeather #CanadaWinter #ElNino`.

## How
1. Collected 881 phrases from YouTube's own search suggestions for Canada (`suggest.py`, `suggestions.json`).
2. Looked at what YouTube shows for 80 of them (`serp.py`, `serp.json`; table in `table.txt`): are the results about Canadian winter weather, how recent are they, and what do independent channels get there?
3. Compared the results. Phrases that bring up mostly the same videos are really one search and need only one tag (`overlap.py`): 51 real Canadian searches fall into 33 groups.
4. Compared the old and new lists (`compare.py`) and checked eight hashtag pages (`hashtags.py`).

## Old list against new list
| | Old | New |
|---|---|---|
| Real Canadian searches covered (of 51) | 32 | 36 |
| Typical views of recent independent videos across the tags | 8,869 | 32,218 |
| Tags where recent independent videos typically get under 1,000 views, or there are none | 6 | 0 |

The views belong to other channels. They show where the audience is, not what this video will get.

## Dropped
- `edmonton extreme cold`, `ice storm 1998`, `quebec ice storm 1998`: almost no recent videos; YouTube shows old ones.
- `el nino atlantic canada`: recent independent videos typically get about 600 views, and the video gives the region one sentence.
- `january in canada`: a real search, but it brings up travel tours, shopping and benefits news, not weather.
- `canada winter forecast 2026-2027`, `winter forecast 2026 2027 canada`, `canada winter outlook`, `alberta winter forecast 2026`: real searches, but another tag already brings up mostly the same videos.

## Also learned
- **The title carries the search, not the tags.** In the top five results, 82% of the searched words are in the title. The same few videos show up for nearly everything: one Global News video for 23 of the 80 phrases.
- **Keep the title.** Among 57 recent independent videos on Canada and winter or El Niño, those without "forecast" in the title typically had 13,161 views, those with it 691. Within the same channel it helped in 2 of 6 cases. Small numbers, but no reason to add the word.
- **Misspellings don't need tags.** "elnino canada" already finds the right videos (95% of the results mention El Niño, 90% Canada).
- **Hashtags:** the first 20 videos under #CanadaWeather are mostly Canadian forecasts (16 of 20 Canadian). #WinterForecast is mixed with American ones (8 of 20), so it was replaced. #ElNino is worldwide.

## Limits
- YouTube doesn't publish search volumes. "Suggested often and high up" is a stand-in.
- Rival videos' tags were not checked. YouTube doesn't display them, but they are in each video page's code (we read them for videos 3 and 4).
- YouTube's help page on tags could not be opened from here; that it ranks title, thumbnail and description above tags comes from a search summary of that page.
