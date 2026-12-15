# Voiceover check — ice road (15 Dec 2026)

**Source:** one long recording, 19:21, MP3 128 kbps, 44.1 kHz.
- Cut into `01.mp3`–`10.mp3` at the silent gaps between sections.
- Audio was copied, not re-encoded, so there's no quality loss.

**Method:**
- The recording was transcribed offline (Vosk) with word timings.
- The transcript was matched against the voiceover script.
- Overall: 91% of words matched exactly. Sections 1–10 matched 93–97%.
- Most differences are the transcriber mishearing ("crews" → "cruise", "carats" → "carrots"), not the voice.
- This check can't hear pronunciation. It can only show where something *may* be wrong. Listen to the spots below.

## Section 11 — added 15 Dec
`11.mp3` was recorded separately: 0:44 long, −14.6 LUFS, peak −0.3 dB.
- **Words:** all 129 are there, with nothing skipped.
- **"Tłı̨chǫ" (at 0:12.6):** transcribed as "tweets oh". Listen to check it sounds like "TLEE-chon".
- **Pace:** 177 words/min, the fastest section. The close should be the slowest part of the video. In the edit, add:
  - **1 s** after "caribou crossing stone." (0:15.5)
  - **2 s** before "Maybe, out there in the dark…" (0:26.0)
  - **2 s** after "…finally get to cross." (0:30.6), before the subscribe ask
  These three pauses bring the close to about 0:49.

## Listen to these spots (about 2 minutes in total)
| What | Where |
|---|---|
| Tłı̨chǫ (Diavik diamond name) | 04.mp3 at 1:04 |
| Tłı̨chǫ (Grand Chief Lafferty) | 08.mp3 at 2:37 |
| Tłı̨chǫ (Government proposal) | 08.mp3 at 3:20 |
| Tłı̨chǫ (Whatì) | 09.mp3 at 0:59 |
| Tłı̨chǫ (corridor backers) | 10.mp3 at 0:22 |
| Contwoyto (first mention) | 02.mp3 at 0:03 |
| Contwoyto (Lupin) | 02.mp3 at 0:46 |
| Niptanatiak / Kugluktuk | 08.mp3 at 1:43 |
| inuksuit | 08.mp3 at 2:07 |
| CKLB (three times) | 09.mp3 at 0:11, 0:23, 1:02 |
| Possibly dropped "ice" ("how thick the ice is") | 03.mp3 at 0:40 |
| Possibly dropped "travel" ("Some animals travel more than…") | 07.mp3 at 0:24 |

**"Tłı̨chǫ"** was transcribed five different ways ("twist your", "twitch her", "to a your", "to show", "tuco"). That suggests the voice isn't saying it the same way each time. If it doesn't sound like "TLEE-chon":
- type **Tlee-chon** in the script; and
- regenerate only the paragraphs that contain it.

## Measurements
| | Result | Target | Verdict |
|---|---|---|---|
| Loudness | −14.0 LUFS | YouTube −14 | ✅ |
| Peak | −0.16 dBFS | below −1 dB | ⚠️ close to the top. Lower the voice track by 1 dB in the editor |
| Loudness range | 2.3 LU | — | very even (normal for an AI voice) |
| Background noise | none | — | ✅ clean |
| Speed | 170 words/min | ~150 planned | ⚠️ a little fast for a calm documentary (see below) |
| Longest pause | 0.94 s | 1–2 s at key lines | ⚠️ the "pause" directions weren't applied |

## Section lengths
| File | Length |
|---|---|
| 01 | 0:56 |
| 02 | 2:15 |
| 03 | 1:53 |
| 04 | 1:32 |
| 05 | 2:01 |
| 06 | 1:23 |
| 07 | 1:57 |
| 08 | 3:37 |
| 09 | 2:32 |
| 10 | 1:14 |
| 11 | 0:44 |

**Total:** 20:05 before added pauses (about 20:30 with the pauses below).

## Fix pace and pauses in the edit (no need to regenerate)
Add silence by hand at these points:
- **1.5 s** after "But this winter, nobody is building it." (01)
- **1.5 s** before "Diamonds." at the end of 03
- **1 s** after "caribou crossing stone." (04)
- **1 s** after each number in the decline (07)
- **1.5 s** after "three thousand six hundred and nine adult caribou." (07)
- **1 s** after "Impermeability." (08)
- **2 s** of silence at the start of 09
- **2 s** before the final line in 11

Pace: those pauses alone bring the effective speed close to 160 a minute. If it still feels rushed, regenerate at speed 0.93–0.95. Use that one speed for every section, including 11.
