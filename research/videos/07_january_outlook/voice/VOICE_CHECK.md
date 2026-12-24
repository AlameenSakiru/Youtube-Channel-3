# Voiceover check: January outlook (24 Dec 2026)

**Source:** one recording, 9:13, MP3 128 kbps, 44.1 kHz stereo (uploaded as `This_is_Environment.mp3`). Cut into `01.mp3`–`09.mp3` in the silences between sections. The audio was copied, not re-encoded.

**Method:** transcribed offline with word timings (sherpa-onnx, NVIDIA Parakeet TDT 0.6b v2) and matched word by word against `NARRATION.txt`. Names were also checked by measuring the sound itself.

## Result
- **It is the current script, complete.** 1,463 of 1,491 words matched exactly (98.1%). All 18 differences are the transcriber's spelling or number format ("1998", "10", "Merrifield", "kilometers"). Nothing is missing, repeated or misread.
- **One word is wrong: "Regina".** The voice says "ree-JEE-na". The city is "reh-JY-na".
  - How we know: in the stressed vowel the two main resonances sit at about 260–370 Hz and 2,070–2,590 Hz. That is the narrator's own "ee" ("three", "see", "week"). In the narrator's own "eye" words ("five", "nine") the first one reaches 650–840 Hz.
  - **What we did:** the two words "Regina, three." (1.65 seconds) are cut from the video. Both cuts are in silence, and the join was checked by transcribing it again. Regina and its number still appear on the city board.
  - **To put it back:** generate just this line with the same voice: `Ruh-jie-nuh, three.` and upload it.
- **NOAA is right:** said as one word, "Noah", all five times.
- **Montréal is consistent** in all four places.

## Edits made in the video
- 1 dB quieter, because the recording touches 0 dBFS.
- Short pauses at 13 key lines (listed in `../video/build/timeline.py`).
- 0.42 seconds between "since nineteen fifty" and "four strong El Niño winters". Without it the line can be heard as "since 1954".

## Measurements
| | Result |
|---|---|
| Loudness of the recording | −14.3 LUFS |
| Loudness range | 2.5 LU, very even |
| Speed | 157 words a minute |
| Final mix in the video | −14.0 LUFS, peak −1.5 dBTP |
