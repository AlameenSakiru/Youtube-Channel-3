"""Narration split into the nine voiceover sections (same split as build_voiceover_doc.js)."""
import re
NARR = "/home/user/Youtube-Channel-3/research/videos/07_january_outlook/NARRATION.txt"
TITLES = ["Almost all red", "El Niño's winter", "January 1998", "January 2024", "The January window", "The polar vortex", "Your city", "What to watch", "Who owns this winter?"]
STARTS = ["This is Environment Canada's outlook", "First, how tight", "Take the winter that began", "Twenty-six years later", "So are those two just bad luck?",
          "There's one more player", "So what are the odds where you live?", "So, three things to watch.", "So who owns this winter?"]
NSEC = len(TITLES)
_p = [x.strip() for x in re.split(r"\n\s*\n", open(NARR, encoding="utf-8").read()) if x.strip()]
_i = [next(k for k, x in enumerate(_p) if x.startswith(s)) for s in STARTS] + [len(_p)]
SECTIONS = [(TITLES[k], None, _p[_i[k]:_i[k+1]]) for k in range(NSEC)]
