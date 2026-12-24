# January outlook video: cut, credits and notes

**File:** `january_outlook_1080p.mp4` (1920×1080, 30 fps, H.264 + AAC). It is not in the repository, because GitHub's limit is 100 MB a file. `contact_sheet.jpg` shows frames from the finished file. Rebuild it with the scripts in `build/`.

**Title:** Canada's Winter Belongs to El Niño. January Could Change That
**Length:** 9:42 · 84 shots, each one starting on a spoken word (`../voice/word_timings.json`)
**Audio:** the narration in `../voice/`, plus a quiet original music bed made by `build/music.py` (D minor; no samples, nothing licensed). −14.0 LUFS, peak −1.5 dBTP.

## What was changed in the narration
- **"Regina, three." is cut** (1.65 s). The voice said "ree-JEE-na". Regina and its number are still on the city board. See `../voice/VOICE_CHECK.md`.
- Pauses were added at 13 key lines, and a short one between "nineteen fifty" and "four strong", which could be heard as "1954".

## The moving maps are real data
| What you see | Data | Licence |
|---|---|---|
| Winter outlook map | Environment and Climate Change Canada's seasonal outlook, issued 30 Nov 2026. The forecast classes were read from the published map (aligned to within about one pixel) and **redrawn**, not copied | ECCC data licence: commercial use allowed with credit |
| Cold air pouring south: 1–13 Jan 1998, 7–13 Jan 2024, 11–14 Feb 2016 | ERA5 hourly air temperature, Copernicus Climate Change Service / ECMWF, read from NSF NCAR's public copy | CC BY 4.0: free to use, including commercially, with credit |
| El Niño in the Pacific, June to 21 Dec 2026, and 15 Dec 1997 | NOAA OISST v2.1 satellite sea temperatures | U.S. public domain |
| Jet stream and polar vortex, 23 Dec 2026 | NOAA GEFS model, start of the 23 Dec run (250 and 10 hPa wind) | U.S. public domain |
| The broken vortex | One of the 15 NOAA runs that break down, for 26 Jan 2027. Labelled as a forecast | U.S. public domain |
| Map outlines | Natural Earth | Public domain |

Every chart is drawn from `build/chart_data.json`, which `build/prep_data.py` makes from the research data. It stops if any number differs from the narration.

**The thumbnail** (`thumbnail.jpg`) is the channel owner's own design, made from our first version (`thumbnail_first_version.jpg`): "JAN 2024", "−45.9°C", "AGAIN?" and an arrow to Edmonton. Checked on 24 December 2026:
- The map is the same real data as ours, enlarged 1.58 times: air temperature on 13 January 2024 (ERA5) over this winter's outlook colours. Every coastline in it matches the original, so nothing was redrawn.
- The dot covers Edmonton's airport, where −45.9 °C was recorded on 12 January 2024 (the dot's centre is about 35 km from it).
- It is honest: the label gives the date, and "AGAIN?" is a question the video answers ("only one of the thirty-one" runs shows it).
- 1920×1080, 248 kB, and clear of the corner where YouTube puts the video length.

**No AI images, no CBC images, no identifiable people.** The phone is a drawing. The words on it are the public alert, as quoted by CBC.

## Photos
All from Wikimedia Commons, all licensed for commercial use with credit (public domain, CC0, CC BY or CC BY-SA). The place and date are on screen every time.

**Rechecked photo by photo on 24 December 2026:** all 18 Flickr photos passed Commons' own licence review, and so did the Panoramio one. The other ten are the photographers' own uploads, NOAA, or a 500px photo imported under its Creative Commons licence. No page carries a deletion, copyright or permission warning.

**"Copyright free" is not quite the right word.** These are free to use *if the credits stay in the description*. The licences also ask for a note of what was changed and a link to each licence; both are in the description. Photos were cropped, darkened and given text, and licence plates in the Vancouver photo are blurred. Our versions of the CC BY-SA photos are shared under the same licences.
- The two photos of the January 1998 ice storm were taken on the **U.S. side** (NOAA, Portland, Maine office). The video says so on screen. No free photo of the Canadian side was found.
- Photos from other years stand in for some moments (for example Edmonton in 2017 for January 2024). Their dates are on screen.

- `wm4_ice98.jpg`: The January 1998 ice storm, photographed on the U.S. side, January 8, 1998 · J. Jensenius, NOAA, Public domain · [Commons page](https://commons.wikimedia.org/wiki/File:Ice_Storm_98_trees_line_Noaa6198.jpg)
- `wm4_skroad.jpg`: Highway 37, Saskatchewan, January 2010 · Qyd, CC BY-SA 3.0 · [Commons page](https://commons.wikimedia.org/wiki/File:SK_highway_37.JPG)
- `wm4_cgy16a.jpg`: Calgary, January 2016 · Daniel (Glasgow), CC BY 2.0 · [Commons page](https://commons.wikimedia.org/wiki/File:Calgary%2C_January_2016_%2812%29_%2824385743585%29.jpg)
- `wm4_trail.jpg`: Edmonton, January 2017 · IQRemix, CC BY-SA 2.0 · [Commons page](https://commons.wikimedia.org/wiki/File:Frosted_Trail_%2831651326914%29.jpg)
- `wm4_branch.jpg`: Ice from freezing rain, Quebec, December 2009 · Velatrix, CC0 · [Commons page](https://commons.wikimedia.org/wiki/File:Freezing_Rain_on_Tree_Branch.jpg)
- `wm4_cedar.jpg`: Freezing rain, Waterdown, Ontario, December 2013 · Laslovarga, CC BY-SA 3.0 · [Commons page](https://commons.wikimedia.org/wiki/File:Freezing_Rain_in_Canada_2013_9.JPG)
- `wm4_ice98b.jpg`: Ice thickness, the January 1998 ice storm, U.S. side, January 8, 1998 · J. Jensenius, NOAA, Public domain · [Commons page](https://commons.wikimedia.org/wiki/File:Ice_Storm_98_thickness_Noaa6195.jpg)
- `wm4_pylon.jpg`: Frozen power lines, Toronto, December 2013 · Peter Balcerzak, CC BY-SA 3.0 · [Commons page](https://commons.wikimedia.org/wiki/File:Frozen_Power_Lines_%28186013491%29.jpeg)
- `wm4_edmsky.jpg`: Edmonton, March 2017 · formulanone, CC BY-SA 2.0 · [Commons page](https://commons.wikimedia.org/wiki/File:Edmonton_Highrises_Snow_River_Valley_%2833828024595%29.jpg)
- `wm4_frost.jpg`: Edmonton, January 2017 · IQRemix, CC BY-SA 2.0 · [Commons page](https://commons.wikimedia.org/wiki/File:Edmonton_Winter_%2831651249494%29.jpg)
- `wm4_night.jpg`: High Level Bridge, Edmonton, February 2017 · IQRemix, CC BY-SA 2.0 · [Commons page](https://commons.wikimedia.org/wiki/File:Edmonton_High_Level_Bridge_%2832979070566%29.jpg)
- `wm4_lines_ab.jpg`: Power lines, Rocky View County, Alberta, May 2019 · TagaSanPedroAko, CC0 · [Commons page](https://commons.wikimedia.org/wiki/File:2019-05-30_Power_lines_and_grassland_along_Trans-Canada_Highway_west_in_Rocky_View_County_9754.jpg)
- `wm4_cgy16c.jpg`: Calgary, January 2016 · Daniel (Glasgow), CC BY 2.0 · [Commons page](https://commons.wikimedia.org/wiki/File:Calgary%2C_January_2016_%2810%29_%2823757536394%29.jpg)
- `wm4_sundogs.jpg`: Sun dogs, Regina, December 2009 · daryl_mitchell, CC BY-SA 2.0 · [Commons page](https://commons.wikimedia.org/wiki/File:Sundogs_%284214221604%29.jpg)
- `wm4_bench.jpg`: Edmonton, January 2017 · IQRemix, CC BY-SA 2.0 · [Commons page](https://commons.wikimedia.org/wiki/File:Frozen_View_%2831651252134%29.jpg)
- `wm4_sask.jpg`: Saskatchewan, February 2009 · BriYYZ, CC BY-SA 2.0 · [Commons page](https://commons.wikimedia.org/wiki/File:Saskatchewan_winter_%283285543549%29.jpg)
- `wm4_yukon2.jpg`: Robert Campbell Highway, Yukon, February 2014 · Susan Drury, CC BY 2.0 · [Commons page](https://commons.wikimedia.org/wiki/File:Mountain_Range_%2812514288555%29.jpg)
- `wm4_yukon.jpg`: Robert Campbell Highway, Yukon, February 2014 · Susan Drury, CC BY 2.0 · [Commons page](https://commons.wikimedia.org/wiki/File:Hills_in_the_Distance_%2812602282735%29.jpg)
- `wm4_regina.jpg`: Downtown Regina, November 2008 · Charles Phelps, CC BY 2.0 · [Commons page](https://commons.wikimedia.org/wiki/File:Dusk_skyline%2C_Regina%2C_SK.jpg)
- `wm4_vanbay.jpg`: Vancouver, February 2012 · La Citta Vita, CC BY-SA 2.0 · [Commons page](https://commons.wikimedia.org/wiki/File:Rainy_day_in_Vancouver_%287802512904%29.jpg)
- `wm4_toronto.jpg`: Queen Street East, Toronto, January 2026 · Dillan Payne, CC BY-SA 4.0 · [Commons page](https://commons.wikimedia.org/wiki/File:501_Queen_Streetcar_at_Greenwood_Avenue%2C_January_26_2026_%2801%29.jpg)
- `wm4_montreal.jpg`: Lachine Canal, Montréal, March 2012 · Artur Staszewski, CC BY-SA 2.0 · [Commons page](https://commons.wikimedia.org/wiki/File:Canal_Lachine_in_Winter_%286900581054%29.jpg)
- `wm4_cgy16b.jpg`: Calgary, January 2016 · Daniel (Glasgow), CC BY 2.0 · [Commons page](https://commons.wikimedia.org/wiki/File:Winter_in_Calgary_-_January_2016_%2850908344543%29.jpg)
- `wm4_vanrain.jpg`: Vancouver, October 2003 · Tom Harpel, CC BY 2.0 · [Commons page](https://commons.wikimedia.org/wiki/File:Vancouver_BC_rain.jpg)
- `wm4_chinook.jpg`: Chinook arch west of Calgary, Alberta, January 2011 · Jack Borno, CC BY-SA 3.0 · [Commons page](https://commons.wikimedia.org/wiki/File:Chinook_Arch_-_panoramio_%282%29.jpg)
- `wm4_atlantic.jpg`: Jeddore Harbour, Nova Scotia, January 2018 · NSEasternShoreChemist, CC BY-SA 4.0 · [Commons page](https://commons.wikimedia.org/wiki/File:Waves_in_Jeddore_Harbour_2018-01-05.jpg)
- `wm4_drift.jpg`: Saskatchewan, February 2009 · BriYYZ, CC BY-SA 2.0 · [Commons page](https://commons.wikimedia.org/wiki/File:Winter_%283272868600%29.jpg)
- `wm4_ottawa.jpg`: Rideau Canal, Ottawa, February 2009 · John B. Codrington, CC BY-SA 4.0 · [Commons page](https://commons.wikimedia.org/wiki/File:Ottawa_Rideau_Canal_Skating_Chateau_Laurier_Parliament.jpg)
- `wm4_end.jpg`: Edmonton, December 2013 · Dane-Photography.ca, CC BY-SA 3.0 · [Commons page](https://commons.wikimedia.org/wiki/File:Edmonton_SkyLine_Cityscape_2013_Winter.jpg)

## Checks run on the finished file (24 December 2026)
- **Format:** 1920×1080, 30 fps, 9:42. Loudness −14.0 LUFS, peak −1.4 dBFS. No black frames.
- **Words against picture:** speech recognition on the finished file heard the words where the storyboard expects them: median difference 0.02 s, 98–99% within 0.15 s.
- **Every shot looked at twice:** once in the middle and once just before it ends.
- **Numbers:** `data/check_script.py` (48 checks) and the assertions in `build/prep_data.py` all pass.

## Before publishing
0. Upload `captions_en.srt` under Subtitles in YouTube Studio. YouTube's automatic captions would hear "since 1950, four" as "since 1954".
1. Watch it once with sound. Nothing here can judge music level or tone the way an ear can.
2. The forecast lines are dated 23 December 2026 out loud, so they stay true. If NOAA's 31 December outlook changes the picture, a pinned comment is enough.
3. **ElevenLabs:** a monetised video needs a paid ElevenLabs plan for the voice.
4. **End screen:** the last 19 seconds leave room for a video tile (left) and a subscribe button (right).

## Rebuild
From `build/`: `prep_data.py`, `timeline.py`, `maps.py`, `fields.py`, `music.py 531.9`, `fetch_photos.py get`, `make_photos.py`, `render.py full 4`, `make_credits.py`. `render.py stills` gives one still per shot for checking. Large files go to the scratch folder set in `lib.py`; the ERA5, OISST and GEFS downloads are in `build/data_*.py`.
