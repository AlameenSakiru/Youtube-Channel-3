"""Narration split into the nine voiceover sections (same split as build_voiceover_doc.js)."""
import re
NARR = "/home/user/Youtube-Channel-3/research/videos/05_arctic_road/NARRATION.txt"
TITLES = ["Two gaps in the road", "The road", "Two rivers", "The gap", "Cars and trucks", "The years they nearly closed the gap",
          "Why not a bridge?", "The gap is moving", "The date and the rivers"]
STARTS = ["Twice a year, Canada's only road", "The Dempster Highway starts", "Seventy-four kilometres after", "Every autumn, there comes",
          "When an ice crossing first opens", "Here's the strange part.", "So why not just build two bridges?", "So the gap stays.",
          "Canada spent two hundred"]
NSEC = len(TITLES)
_p = [x.strip() for x in re.split(r"\n\s*\n", open(NARR, encoding="utf-8").read()) if x.strip()]
_i = [next(k for k, x in enumerate(_p) if x.startswith(s)) for s in STARTS] + [len(_p)]
SECTIONS = [(TITLES[k], None, _p[_i[k]:_i[k+1]]) for k in range(NSEC)]
