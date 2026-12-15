# Ice road video: draft cut, credits and notes

**File:** `ice_road_draft_1080p.mp4` (1920×1080, 30 fps, H.264 + AAC). It is **not committed**, because it is over GitHub's 100 MB file limit. Rebuild it with the scripts in `build/` (see the end of this file).
**Length:** 20:34. This is the narration from `voice/01–11.mp3` with these pauses added:

- 1.5 s after "nobody is building it"
- 1.5 s before "Diamonds."
- 1 s after the first "caribou crossing stone"
- 1 s after each falling herd number
- 1.5 s after "3,609 adult caribou"
- 1 s after "Impermeability."
- 2 s before chapter 08
- 1 s, 2 s and 2 s around the closing lines
- 0.8 s between chapters
- 1 s lead-in and a 3 s tail

It has 106 shots, each one timed to the narration's words by speech alignment.

## What is in the draft

| Kind | Count | Notes |
|---|---|---|
| Maps (drawn by us) | 21 | Coastlines and lakes are from GSHHG (via Basemap). Place points come from saved Wikipedia pages (Yellowknife, Tibbitt Lake, Diavik, Ekati, Lupin). Gahcho Kué, Grays Bay, Whatì, Kugluktuk and Tuktoyaktuk are approximate. **The road line and the corridor line are approximate and are labelled that way on screen.** Caribou movement arrows are labelled "simplified". |
| Text, number and quote cards | 48 | Every number and quote comes from RESEARCH.md (the [V]/[R] facts). Quotes are word-for-word from the cited outlet. |
| Charts and diagrams | 6 | The Bathurst decline chart uses the GNWT survey series. Also: loads in 2007 vs 2026, the ice cross-section (74 cm / 100 cm), the convoy diagram, the 2026 timeline and the storm sequence. Diagrams are labelled "Illustration". |
| Photos | 21 shots from 8 images | All are free to use. They are listed below and credited on screen. |
| Snow and ice ambience | 9 | Generated graphics, labelled "Illustration". There is no AI imagery and nothing that looks like a real photo. |

No *Ice Road Truckers* footage or images are used. The show is only named as a fact.

## Photo credits (also shown on screen)

Paste this into the YouTube description:

```
Images
- Caribou, Western Arctic herd, Alaska (illustrative): NPS / Jared Hughey (U.S. National Park Service, public domain)
- Caribou in spring, Alaska (illustrative): NPS / Kyle Joly (U.S. National Park Service)
- Diavik mine, Lac de Gras: NASA/METI/AIST/Japan Space Systems and U.S./Japan ASTER Science Team (NASA, PIA21536)
- Nunavut lake country: NASA/GSFC/METI/ERSDAC/JAROS and U.S./Japan ASTER Science Team (NASA, PIA13963)
- Mackenzie River Delta: NASA/GSFC/METI/ERSDAC/JAROS and U.S./Japan ASTER Science Team (NASA, PIA10620)
- Aurora over Canada from the ISS: NASA (iss072e709711); NASA / Jonny Kim (iss073e0780439)
- Ice road crossing at Tsiigehtchic, NWT: OhanaUnited, CC BY-SA 4.0, via Wikimedia Commons
  https://commons.wikimedia.org/wiki/File:Dempster_Highway_ice_road_crossing_at_Tsiigehtchic.jpg
Maps: True West Canada; coastlines and lakes from GSHHG. Road and corridor lines are approximate.
NASA images do not imply NASA endorsement.
```

Notes on the credits:
- The Kyle Joly photo comes from an NPS Arctic Network page that credits him by name. He is an NPS biologist, but the page does not say outright that the photo is public domain. Credit it as shown, and swap it out if you want zero doubt.
- The two NPS caribou photos are from **Alaska** (the Western Arctic herd), **not the Bathurst herd**. Both are labelled "illustrative" on screen.
- The Tsiigehtchic photo shows **a different ice road** (the Dempster crossing of the Mackenzie River). It is labelled that way on screen.

## YouTube chapters (paste into the description)

```
0:00 The road that won't open
0:59 The road from the TV show
3:14 How you build a road on a lake
5:10 Diamonds under the tundra
6:44 The year it ran out
8:46 What's lost
10:10 The other travellers
12:13 A wall made of ice
15:53 A winter without the road
18:27 What comes next
19:42 Caribou crossing
```

## What would make it better (if you can get them)

1. **Real winter-road footage or photos.** The best options are the road operator (jvtcwinterroad.ca), GNWT Infrastructure, or the NSMA guardians, with permission. The shots to replace first are the three Tsiigehtchic photo shots (1.1, 2.5, 8.10) and the "Snow" ambience shots.
2. **Bathurst caribou photos.** GNWT ECC sometimes grants use. Replace the "herd" and "run" photos.
3. **Music.** There is no music bed yet. Add a quiet ambient track at about −28 LUFS under the voice. The voice is about −14 LUFS.
4. **Wikimedia Commons photos** (Ingraham Trail, Yellowknife dispatch, ice road trucks; see `commons_images.json`). Wikimedia rate-limited every download attempt from this session (HTTP 429), so we stopped and did not retry. They can be downloaded by hand from a normal browser, and their licences are already logged.

## Rebuilding

The `build/` folder has the scripts:

- `timeline.py`: aligns the narration to the script and builds `narration.wav` with the pauses.
- `maps.py`: draws the base maps.
- `lib.py` / `vis.py`: graphics.
- `shots.py`: the shot list, one entry per paragraph, timed to the words.
- `render.py`: renders in parallel and muxes the audio.

To swap a picture, change its entry in `PHOTO` in `vis.py`, or change a shot in `shots.py`. Then run `python3 render.py full 4`. The paths in `lib.py` point to the session's scratch folder, so edit `SP` and `REPO` at the top before rebuilding.
