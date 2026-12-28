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
    if not re.search(r"\b(alberta|prairies|the west|b\.?c\.?|british columbia|ontario|qu[eé]bec|atlantic|maritimes|toronto|calgary|edmonton|vancouver|montr[eé]al|winnipeg|halifax)\b", first30, re.I): bad.append("no region or city in the first 30 seconds: viewers can't see it is about them")
    u = [at(t, x.start())[0] for x in re.finditer(r"\bsubscribe", t, re.I)]
    if not u or min(u) > total * .4: bad.append("the reason to subscribe comes too late: " + (f"{int(min(u) // 60)}:{int(min(u) % 60):02d}" if u else "never") + f" of {int(total // 60)}:{int(total % 60):02d}")
    print("  " + ("PASS" if not bad else "FIX:\n   - " + "\n   - ".join(bad))); return not bad
if __name__ == "__main__": sys.exit(0 if check(sys.argv[1], sys.argv[2]) else 1)
