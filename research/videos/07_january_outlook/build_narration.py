"""Builds NARRATION.txt from SCRIPT.md: keeps only the read-aloud paragraphs.
Run from this folder: python3 build_narration.py"""
import re, sys
lines = open("SCRIPT.md", encoding="utf8").read().split("\n")
start = next(i for i, l in enumerate(lines) if l.startswith("## 0."))
end = next(i for i, l in enumerate(lines) if l.startswith("## Fact-check log"))
out, sections = [], []
for l in lines[start:end]:
    t = l.strip()
    if t.startswith("## "):
        sections.append([t, 0]); continue
    if not t or t == "---" or t == "/" or t.startswith("**VISUAL") or t.startswith("**ON-SCREEN"):
        continue
    t = t.replace("⏱ ", "")                 # re-check mark
    t = re.sub(r"\s*/\s*$", "", t)          # pause mark at the end of a paragraph
    t = re.sub(r"\s+/\s+", " ", t)          # pause mark inside a paragraph
    if re.search(r"[0-9…/()\[\]*`$%]", t):
        sys.exit("Unspoken character left in: " + t[:90])
    out.append(t); sections[-1][1] += len(t.split())
open("NARRATION.txt", "w", encoding="utf8").write("\n\n".join(out) + "\n")
total = sum(n for _, n in sections)
for name, n in sections: print(f"{n:5d}  {name}")
print(f"{total:5d}  total words, about {total/163:.1f} minutes at 163 words a minute (the Dempster narrator)")
