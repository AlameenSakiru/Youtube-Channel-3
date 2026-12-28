# Tags for the cold-start video: what we checked (28 December 2026)

**Result:** 19 tags, 497 of 500 characters counted YouTube's strict way (in `../DESCRIPTION.md`), hashtags `#CanadaWeather #CanadaWinter #AlbertaWeather`, and a new first paragraph for the description. The paragraph matters more than the tags.

## What we did
1. Collected 1,872 phrases that YouTube offers in Canada while people type (`suggest.py`, 546 starting points: every subject, month, province and city in the video, plus misspellings).
2. Read YouTube's first page, set to Canada, for 183 of them (`serp.py`, `serp.json`; tables in `table.txt` and `winnable.txt`).
3. Measured how few letters you must type before YouTube offers the phrase (`letters.py`): the fewer, the more people search it.
4. Chose the tags with three ways of weighing popularity, open doors and audience (`pick.py`), then checked each by hand against what the video shows.

## Do tags work? A test on our own January video
| El Niño searches | January video on the first page |
|---|---|
| that were its tags | 3 of 12 |
| that were not its tags | 7 of 25 |

The same rate, so the tags made no visible difference. It was 2nd for "el nino canada january", which was never a tag: those words are in its title. YouTube's own help says title, thumbnail and description matter more. (Small test, one video, three days after upload.)

## So the description was fixed first
The most typed words in 646 Canadian winter-weather searches are *Canada, winter, weather, forecast*. The old title and first lines carried 25% of all typed words, the new ones 60% (`check_words.py`). In the three rival channels with enough videos to compare, those whose first lines say "winter forecast" or "weather forecast" typically had about twice the views of the channel's other videos (2, 2 and 11 videos; a hint, not proof).

## Old tags against new
| | Old | New |
|---|---|---|
| Useful Canadian searches covered (of 55) | 24 | 27 |
| Tags where small, new videos get onto the first ten results | 10 of 19 | 15 of 19 |
| Tags that bring up the wrong videos | 2 | 0 |

Wrong ones: `january 2027 weather` and `weather forecast january 2027` bring up weather videos about the United States, Britain and Pakistan (0 and 1 of 20 are Canadian).

## Where the doors are open
Number of recent videos under 5,000 views from small channels in the first ten results:
- 6: saskatchewan winter 2026
- 4: canada weather in january, canada polar vortex
- 3: alberta winter forecast, manitoba winter forecast, ottawa winter predictions
- 0: canada winter forecast (all sizes of that phrase): owned by big videos

## Also learned
- **#Alberta was a bad hashtag:** its first 20 videos are about land and retirement, none about weather. #AlbertaWeather has 557 videos and 19 of the first 20 are Canadian weather.
- **Misspellings need no tags:** YouTube corrects *winipeg*, *saskatchewen*, *canda* and *elnino* by itself.
- **City searches** ("edmonton weather") want today's weather, so they were left out, except where people type a winter forecast (Toronto, Ottawa).
- El Niño (three tags) and the polar vortex (one) are small parts of the video, so they get few tags.

## Limits
- YouTube publishes no search volumes; letters needed is a stand-in.
- Results were read without an account, so real viewers see a more personal page.
- Rival videos' tags were not read.
