"""Writes the photo lists (description and notes) from photos.json, for the photos the storyboard really uses. Run after make_photos.py."""
import json, collections, re
from lib import *
import render as R
P = json.load(open(REPO + "/photos.json")); used = []
for v in R.SH:
    for k in [getattr(v, "key", None) if type(v).__name__ == "Photo" else None, getattr(v, "bg", None), "end" if type(v).__name__ == "EndCard" else None] + list(getattr(v, "keys", []) or []):
        if k and k not in used: used.append(k)
assert not [k for k in used if "PLACEHOLDER" in P[k]["credit"]], "placeholder photo in the cut"
g = collections.OrderedDict()
for k in used: q = P[k]; g.setdefault((q["artist"], q["licence"].replace("Public domain", "public domain")), []); (g[(q["artist"], q["licence"].replace("Public domain", "public domain"))].append(q["caption"]) if q["caption"] not in g[(q["artist"], q["licence"].replace("Public domain", "public domain"))] else None)
L = "\n".join(f"- {a}, {l}: " + "; ".join(c) for (a, l), c in g.items())
L = L.replace("The January 1998 ice storm, photographed on the U.S. side, January 8, 1998; Ice thickness, the January 1998 ice storm, U.S. side, January 8, 1998", "The ice storm, U.S. side, January 8, 1998 (two photos)")
d = open(REPO + "/../DESCRIPTION.md", encoding="utf8").read()
if "@@PHOTOS@@" in d: d = d.replace("@@PHOTOS@@", "Wikimedia Commons. Places and dates are also on screen.\n" + L)
else: d = re.sub(r"(?s)(Photos\n)(?:All from )?Wikimedia Commons.*?(\n\nMusic:)", lambda m: m[1] + "Wikimedia Commons. Places and dates are also on screen.\n" + L + m[2], d)
open(REPO + "/../DESCRIPTION.md", "w", encoding="utf8").write(d); box = re.search(r"(?s)Paste everything inside the box\.\n\n```\n(.*?)\n```", d)[1]; print("description", len(box), "characters (limit 5,000);", len(used), "photos used;", "not used:", [k for k in P if k not in used])
open(SP + "/photo_list.md", "w").write("\n".join(f"- `{P[k]['file']}`: {P[k]['caption']} · {P[k]['artist']}, {P[k]['licence']} · [Commons page]({P[k]['page']})" for k in used))
