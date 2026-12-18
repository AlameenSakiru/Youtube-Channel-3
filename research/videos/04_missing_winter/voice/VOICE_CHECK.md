# Voiceover check: missing winter (18 Dec 2026)

**Source:** one long recording, 16:55, MP3 128 kbps, 44.1 kHz (uploaded as `In_the_middle_of_Nov.mp3`).
- Cut into `01.mp3`–`10.mp3` at the gaps between sections. All nine cuts fall in silence between words.
- The audio was copied, not re-encoded, so there's no quality loss.

**Method:**
- Transcribed offline (Vosk, `vosk-model-en-us-0.22-lgraph`) with word timings.
- The transcript was matched against `NARRATION.txt`.
- This check can't hear pronunciation. It only shows where something *may* be wrong.

## Result
- **It's the current script.** The 16 Dec road update in section 05 ("Then, on Wednesday, December sixteenth…") and the new "things to watch" in section 09 are both in the recording.
- **Words:** 94.3% of the 2,702 script words matched exactly; sections matched 90.6–98.1%. No paragraph is missing.
- Four runs of 3+ words didn't match. All four are the transcriber mishearing, not missing words:
  - "In Tulita, Yakeleya" → "into lita yucca leah"
  - "Dettah set its" → "data said it's"
  - "B.C.'s south coast" → "b c's southcoast"
  - "many of the lakes" → "me cause". Transcribed again on its own, it came out correctly ("many of the lakes he crosses"), so it's most likely fine.

## Listen to these spots (about 1 minute in total)
`listen_spots.mp3` (0:44) plays these seven moments in this order, with a short gap between each.

| What | Where | Heard as | Should sound like |
|---|---|---|---|
| Deline | 05.mp3 at 1:45 | "d'alene" | DEH-lee-neh (three syllables) |
| Deline | 09.mp3 at 0:34 | "d'alene" | DEH-lee-neh |
| Liard | 05.mp3 at 0:06 | "layered" | LEE-ard |
| Liard | 06.mp3 at 1:40 | "layered" | LEE-ard |
| "many of the lakes he crosses" | 05.mp3 at 3:39 | "me cause he crosses" (clear when re-checked) | clear words |
| Mackenzie | 04.mp3 at 1:33 | "mckay nz" | muh-KEN-zee |
| Yakeleya | 05.mp3 at 1:52 and 3:16 | "yea cola", "yucca leah" | our guide was yak-uh-LAY-uh (unverified) |

Sounded right as transcribed: El Niño (19 times), Tulita ("to lita", 9 times), Wrigley, Sahtu ("saw to", "satu"), Faro ("pharaoh"), Mayo, Dettah ("data"), Mercredi, Merryfield, Nunavut, La Niña.

If Deline or Liard comes out wrong, type **Deh-lee-neh** or **Lee-ard** and regenerate only that paragraph (05 and 09 for Deline; 05 and 06 for Liard).

## Measurements
| | Result | Target | Verdict |
|---|---|---|---|
| Loudness | −14.3 LUFS | YouTube −14 | ✅ |
| True peak | −0.0 dBFS | below −1 dB | ⚠️ at the top. The voice track will be lowered 1 dB in the edit |
| Loudness range | 2.3 LU | — | very even (normal for an AI voice) |
| Speed | 160 words/min | ~150 planned | ✅ calmer than video 1 (170) |
| Longest pause | 0.77 s | 1–2 s at key lines | ⚠️ the pause directions weren't applied; added in the edit (below) |

## Section lengths and pace
| File | Section | Length | Pace (wpm) |
|---|---|---|---|
| 01 | A kayak in November | 0:58 | 167 |
| 02 | A warm ocean, very far away | 2:11 | 153 |
| 03 | The numbers up North | 1:34 | 150 |
| 04 | A country built on frozen water | 1:45 | 167 |
| 05 | December, crossing by crossing | 3:50 | 158 |
| 06 | We've been here before | 3:00 | 159 |
| 07 | Beyond the North: the West | 0:57 | 158 |
| 08 | The slow push underneath | 1:26 | 165 |
| 09 | What to watch | 0:40 | 179 |
| 10 | Winter is late | 0:35 | 182 |

## Pauses to add in the edit (section 10, the close)
The close is the fastest part, but it should be the slowest. In the edit, add:
- **1 s** after "…make it home for Christmas." (10.mp3 at 17.1 s)
- **1 s** after "Winter isn't cancelled." (18.8 s)
- **1 s** after "It's late." (19.9 s)
- **2 s** after "…late has a cost." (22.2 s), before the pointer to the ice road video

These bring the close to about 0:40.
