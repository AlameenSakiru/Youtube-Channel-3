"""Run on every script before it goes to the voice: does the video open on what the thumbnail and title promise?
Usage: opening_check.py NARRATION.txt "words the thumbnail promises, as spoken (regular expression)" """
import re, sys
WPS = 2.5                                                     # about 150 spoken words a minute
def at(t, i): s = len(t[:i].split()) / WPS; return s, f"{int(s // 60)}:{int(s % 60):02d}"
def check(path, promise):
    t = open(path, encoding="utf8").read(); total = len(t.split()) / WPS; bad = []; first30 = " ".join(t.split()[:int(30 * WPS)])
    m = re.search(promise, t, re.I); s = at(t, m.start()) if m else (9e9, "never")
    print(f"{path}: {total / 60:.1f} minutes"); print(f"  the thumbnail's promise is first said at {s[1]}")
    if s[0] > 5: bad.append(f"say the thumbnail's promise in the first sentence (now {s[1]})")
    if re.search(r"\b(this is the story|in this video|here's what|first,|today we|let's (start|begin)|before we)\b", first30, re.I): bad.append("the first 30 seconds announce the video instead of starting it")
    G = r"\b(alberta|prairies|the west|b\.?c\.?|british columbia|manitoba|saskatchewan|ontario|qu[eé]bec|atlantic|maritimes|toronto|ottawa|calgary|edmonton|vancouver|montr[eé]al|winnipeg|regina|saskatoon|halifax|whitehorse|yellowknife)\b"; first75 = " ".join(t.split()[:int(75 * WPS)]); n = len({x.lower() for x in re.findall(G, first75, re.I)})
    if n < 4: bad.append(f"only {n} cities or regions named in the first 75 seconds (aim for 4 or more)")
    two = " ".join(t.split()[:int(120 * WPS)]); L = re.findall(r"[^.?!]*\b(?:is a (?:huge|giant|ring|stretch|pattern|river)|it's a ring|every few years|the river of|picture a|that's el ni)[^.?!]*[.?!]", two, re.I)
    if L: bad.append(f"a lesson in the first two minutes: \"{L[0].strip()[:90]}\"")
    u = [at(t, x.start())[0] for x in re.finditer(r"\bsubscribe", t, re.I)]
    if not u or min(u) > total * .4: bad.append("the reason to subscribe comes too late: " + (f"{int(min(u) // 60)}:{int(min(u) % 60):02d}" if u else "never") + f" of {int(total // 60)}:{int(total % 60):02d}")
    print("  " + ("PASS" if not bad else "FIX:\n   - " + "\n   - ".join(bad))); return not bad
if __name__ == "__main__": sys.exit(0 if check(sys.argv[1], sys.argv[2]) else 1)
