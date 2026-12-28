"""Narration split into the ten voiceover sections (same split as build_voiceover_doc.js)."""
import re
NARR = "/home/user/Youtube-Channel-3/research/videos/08_january_cold/NARRATION.txt"
TITLES = ["The answer", "The climb", "The steep part", "Your town", "What flips the coin", "If the coin lands on cold", "Back to Edmonton", "Could it happen again?", "Can you trust it?", "Our call"]
STARTS = ["Canada's January just lost its cold start.", "What counts is one cold week", "Winnipeg, one in six.", "Not on the ladder?", "So what decides it?", "So what if it lands on cold?", "Now, back to Edmonton", "Could it happen again this January?", "So, can you trust any of this?", "Nobody can tell you the exact weather"]
NSEC = len(TITLES)
_p = [x.strip() for x in re.split(r"\n\s*\n", open(NARR, encoding="utf-8").read()) if x.strip()]
_i = [next(k for k, x in enumerate(_p) if x.startswith(s)) for s in STARTS] + [len(_p)]
SECTIONS = [(TITLES[k], None, _p[_i[k]:_i[k+1]]) for k in range(NSEC)]
