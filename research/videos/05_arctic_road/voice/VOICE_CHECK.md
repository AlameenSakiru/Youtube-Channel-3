# Voiceover check: Dempster Highway (21 Dec 2026)

**Source:** one long recording, 15:34, MP3 128 kbps, 44.1 kHz stereo (uploaded as `Twice_a_year__Canada.mp3`).
- Cut into `01.mp3`–`09.mp3` at the gaps between sections. All eight cuts fall in silence between words.
- The audio was copied, not re-encoded, so there's no quality loss.

**Method:**
- Transcribed offline with word timings (sherpa-onnx, NVIDIA Parakeet TDT 0.6b v2 English model, downloaded from the project's GitHub releases). Videos 1 and 2 used Vosk; its model host is not allowed in this environment.
- The transcript was matched word by word against `NARRATION.txt`.
- This check can't hear pronunciation. It only shows where something *may* be wrong.

## Result
- **It's the current script.** The new opening ("Twice a year, Canada's only road to the Arctic Ocean is cut off"), the 9, 17 and 21 December crossing status in section 08 and "nearly eliminated the gap" in section 09 are all in the recording.
- **Words:** 98.0% of the script's words matched exactly (2,535 of 2,587, counting hyphenated words as separate words). No sentence is missing or repeated.
- Every one of the 37 differences is the transcriber's spelling or number format, not a reading error:
  - American spellings: "kilometers", "meters", "travelers", "per cent", "Northwest".
  - Numbers written as digits: "2025", "5,000", "40,000", "2003", "20th".
  - Names: "Tzigchik", "Tzigetchik", "Gerdev", "Daecho", "McNeill", "Lewis", "Alan".
  - Three tiny wording slips that don't change the meaning: "a hundred fifteen kilometres" (no "and", 02.mp3), "one hundred and thirty-two million" for "a hundred and…" (02.mp3), "two hundred ninety-nine million" (no "and", 09.mp3).
  - "the government's dates" was heard as "the government states" (08.mp3 at 0:05). Most likely the transcriber; it's in the listening clip.

## Listen to these spots (about 45 seconds in total)
`listen_spots.mp3` (0:43) plays these ten moments in this order, with a short gap between each.

| # | What | Where | Heard as | Should sound like |
|---|---|---|---|---|
| 1 | Tsiigehtchic | 03.mp3 at 0:43 | "Tzigchik" | TSEE-getch-ik (three syllables) |
| 2 | Tsiigehtchic | 05.mp3 at 1:09 | "Tzigetchik" | TSEE-getch-ik |
| 3 | Louis Cardinal | 03.mp3 at 0:30 | "Louis" | our guide was LOO-ee (unverified) |
| 4 | Louis Cardinal | 08.mp3 at 1:16 | "Lewis" | the same as #3: check the two match |
| 5 | Gurdev Jagpal | 06.mp3 at 0:35 | "Gerdev Jagpal" | gur-DEV JAG-pal |
| 6 | Deh Cho | 07.mp3 at 1:06 | "Daecho" | DEH-cho |
| 7 | "the government's dates" | 08.mp3 at 0:05 | "the government states" | clear words |
| 8 | MacNeil | 08.mp3 at 0:55 | "McNeill" | mik-NEEL |
| 9 | Tuktoyaktuk | 02.mp3 at 1:25 | "Tuktoyaktuk" | tuk-toy-AK-tuk |
| 10 | Inuvik | 02.mp3 at 0:10 | "Inuvik" | ih-NOO-vik |

- **The one that matters is Tsiigehtchic.** The first one (#1) came out as two syllables to the transcriber. If it sounds wrong, type **Tsee-getch-ik** and regenerate only that paragraph (the fourth paragraph of block 03, and the "Who's on the far side?" paragraph of block 05).
- Spots 9 and 10 are there as a quick reassurance: the transcriber spelled Tuktoyaktuk (3 times) and Inuvik (12 times) correctly every time, which usually means they were said clearly.
- Sounded right as transcribed: Mackenzie (14 times), Dempster (9), Peel (9), Fort McPherson, Klondike, Yukon, permafrost, augers, backhoe, Carpenter, Hamilton, Ruth Wright, El Niño, Fort Providence, Abraham Francis.

## Measurements
| | Result | Target | Verdict |
|---|---|---|---|
| Loudness | −13.7 LUFS | YouTube −14 | ✅ |
| True peak | 0.0 dBFS | below −1 dB | ⚠️ at the top. The voice track will be lowered 1 dB in the edit |
| Loudness range | 2.5 LU | — | very even (normal for an AI voice) |
| Speed | 163 words/min | ~150 planned | ✅ close to video 2 (160) |
| Longest pause | 0.93 s | 1–2 s at key lines | ⚠️ the pause directions weren't applied; added in the edit (below) |

## Section lengths and pace
| File | Section | Length | Pace (wpm) |
|---|---|---|---|
| 01 | Two gaps in the road | 1:21 | 172 |
| 02 | The road | 2:05 | 162 |
| 03 | Two rivers | 1:12 | 159 |
| 04 | The gap | 1:21 | 170 |
| 05 | Cars and trucks | 2:50 | 154 |
| 06 | The years they nearly closed the gap | 1:57 | 165 |
| 07 | Why not a bridge? | 1:23 | 163 |
| 08 | The gap is moving | 2:38 | 163 |
| 09 | The date and the rivers | 0:47 | 180 |

## Pauses to add in the edit
The opening and the close are the fastest parts and should be the slowest. The recording's own pauses at these lines are 0.3–0.5 s. In the edit, add:

**Section 01 (the opening)**
- **1 s** after "…is cut off." (01.mp3 at 4.6 s)
- **0.5 s** after "…you can't do either." (20.3 s)
- **1 s** after "The road you need to reach it is not." (41.2 s)

**Middle sections**
- **1 s** after "Fifteen weeks a year." (05.mp3 at 1:02.2)
- **1 s** after "Then it stopped." (06.mp3 at 1:02.4)
- **1 s** after "…but not the second." (08.mp3 at 2:02.7)

**Section 09 (the close)**
- **1 s** after "And it did." (09.mp3 at 6.2 s)
- **1 s** after "…not at all." (18.4 s)
- **0.7 s** after "…check two things first." (36.6 s)
- **1 s** after "The date." (37.5 s)
- **2 s** after "And the rivers." (38.8 s), before the pointer to the El Niño video

These add about 11 seconds. With about 1.5 s between sections, the voice track runs about 15:55.

## Verdict
Usable as recorded, pending a listen to `listen_spots.mp3`. Nothing needs re-recording unless Tsiigehtchic sounds wrong to you.
