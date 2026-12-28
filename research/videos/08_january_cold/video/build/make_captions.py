"""English captions from the script's own words and the real word timings: at most two lines of 42 characters, never over 6 seconds."""
import re, difflib
from base import *
from content import SECTIONS, NSEC
import shots as S
NUM = [("minus forty-five point nine", "−45.9"), ("minus twenty-four", "−24"), ("minus twenty-five", "−25"), ("minus thirty-two", "−32"), ("minus thirty-four", "−34"), ("minus thirty-five", "−35"), ("minus eleven", "−11"), ("minus fifteen", "−15"), ("minus eight", "−8"), ("minus twenty-seven", "−27"), ("minus twenty-nine", "−29"), ("nineteen fifty-one", "1951"), ("nineteen thirty-seven", "1937"), ("nineteen ninety-eight", "1998"), ("twenty fourteen", "2014"), ("twenty twenty-three", "2023"), ("December twenty-second", "December 22"), ("December twenty-seventh", "December 27"), ("December third,", "December 3,"), ("December fifteenth", "December 15"), ("January fifth", "January 5"), ("January thirteenth", "January 13"), ("January thirtieth", "January 30"), ("sixty-six millimetres", "66 millimetres"), ("thirty centimetres", "30 centimetres"), ("thirty per cent", "30 per cent"), ("seventy-eight", "78"), ("Fifty-six degrees", "56 degrees"), ("above four hundred", "above 400"), ("first of December to the twenty-seventh", "first of December to the 27th"), ("minus three", "−3"), ("minus eight or nine", "−8 or −9"), ("thirty-one", "31"), ("twenty twenty-four", "2024"), ("January twelfth, 2024", "January 12, 2024"), ("Saint John's", "St. John's"), ("six forty-four", "6:44"), ("December thirty-first", "December 31"), ("more than twelve thousand", "more than 12,000"), ("January eleventh", "January 11"), ("fifty-fifty", "50–50")]
W = []      # every script word with its time
for s in range(1, NSEC + 1):
    exp, own, ws, m = S.ALIGN[s]; q = 0
    for j, p in enumerate(SECTIONS[s - 1][2]):
        for w in p.split():
            k = len(S._toks(w)); ids = range(q, q + k); q += k; t = [m[i] for i in ids if i in m]; W.append([w, ws[t[0]][1] if t else None, ws[t[-1]][2] if t else None, f"{s}.{j}"])
for i, w in enumerate(W):      # words the transcriber wrote differently: between their neighbours
    if w[1] is None: a = next((W[k][2] for k in range(i - 1, -1, -1) if W[k][2] is not None), 0); b = next((W[k][1] for k in range(i + 1, len(W)) if W[k][1] is not None), a + .3); w[1], w[2] = a, max(a + .05, b)
C, cur = [], []
def flush():
    global cur
    if cur: C.append(cur); cur = []
for i, w in enumerate(W):
    if cur and (w[3] != cur[0][3] or w[2] - cur[0][1] > 5.2 or len(" ".join(x[0] for x in cur + [w])) > 78): flush()
    cur.append(w)
    if re.search(r"[.?!]”?\"?$", w[0]) and (len(" ".join(x[0] for x in cur)) > 26 or i + 1 == len(W) or W[i + 1][3] != w[3]): flush()
flush(); tx = lambda c: " ".join(x[0] for x in c); i = 1
while i < len(C):      # a short leftover shares the words of the caption before it
    if len(tx(C[i])) < 26 and not re.search(r"[.?!]”?\"?$", C[i - 1][-1][0]) and C[i][0][3] == C[i - 1][0][3]:
        J = C[i - 1] + C[i]; k = min(range(2, len(J) - 1), key=lambda q: abs(len(tx(J[:q])) - len(tx(J[q:]))) + (0 if J[q - 1][0][-1] in ",;:" else 7)); C[i - 1], C[i] = J[:k], J[k:]
    i += 1
f = lambda t: f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(round(t % 1 * 1000)) % 1000:03d}"; out = []
for i, c in enumerate(C):
    t = " ".join(x[0] for x in c)
    for a, b in sorted(NUM, key=lambda q: -len(q[0])): t = t.replace(a, b).replace(a[0].upper() + a[1:], b)
    if len(t) > 42: k = min((j for j, ch in enumerate(t) if ch == " "), key=lambda j: abs(j - len(t) / 2) + (0 if t[j - 1] in ",.;:?!" else 4)); t = t[:k] + "\n" + t[k + 1:]
    a, b = c[0][1], c[-1][2] + .25; b = min(b, C[i + 1][0][1] - .04) if i + 1 < len(C) else b; out.append(f"{len(out) + 1}\n{f(a)} --> {f(max(b, a + .6))}\n{t}\n")
open(VID + "/captions_en.srt", "w", encoding="utf8").write("\n".join(out)); L = [len(q) for o in out for q in o.split("\n")[2:] if q]; print(len(out), "captions, longest line", max(L)); print("\n".join(out[:4]))
