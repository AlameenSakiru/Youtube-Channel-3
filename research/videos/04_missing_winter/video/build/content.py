"""Narration split into the 10 voiceover sections (same split as build_voiceover_doc.js)."""
import re
NARR = "/home/user/Youtube-Channel-3/research/videos/04_missing_winter/NARRATION.txt"
TITLES = ["A kayak in November", "A warm ocean, very far away", "The numbers up North", "A country built on frozen water",
          "December, crossing by crossing", "We've been here before", "Beyond the North: the West", "The slow push underneath",
          "What to watch", "Winter is late"]
STARTS = ["In the middle of November", "Every few years", "So how warm, exactly?", "Look at a road map", "Start at Fort Simpson",
          "None of this is entirely new.", "It isn't only the territories.", "Here's the good news.", "So what happens next?",
          "A man setting nets from a kayak"]
_p = [x.strip() for x in re.split(r"\n\s*\n", open(NARR, encoding="utf-8").read()) if x.strip()]
_p = [x.replace("just… stop.", "just stop.") for x in _p]
_i = [next(k for k, x in enumerate(_p) if x.startswith(s)) for s in STARTS] + [len(_p)]
SECTIONS = [(TITLES[k], None, _p[_i[k]:_i[k+1]]) for k in range(10)]
