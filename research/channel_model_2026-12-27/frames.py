"""Three real frames from inside each video (YouTube publishes them at 1/4, 1/2 and 3/4 of the length). Temporary folder only."""
import requests, time, os, sys, io
from PIL import Image, ImageDraw
import thumbs as T
def fr(i, k):
    p = f"{T.T}{i}_f{k}.jpg"
    if not os.path.exists(p):
        for n in (f"maxres{k}", f"hq720_{k}", f"hq{k}"):
            r = requests.get(f"https://i.ytimg.com/vi/{i}/{n}.jpg", headers=T.UA, timeout=12); time.sleep(.15)
            if r.status_code == 200 and len(r.content) > 2500: open(p, "wb").write(r.content); break
        else: return Image.new("RGB", (640, 360), "#333")
    im = Image.open(p).convert("RGB")
    if abs(im.width / im.height - 16 / 9) > .05: h = int(im.width * 9 / 16); im = im.crop((0, (im.height - h) // 2, im.width, (im.height + h) // 2))
    return im
def sheet(ids, out, w=420, per=2):
    h = w * 9 // 16; cw = 3 * (w // 1) // 1; W = w * 3 // 2; tw, th = W // 3 * 1, 0
    fw = 318; fh = fw * 9 // 16; H = fh + 24; S = Image.new("RGB", (per * (3 * fw + 14) + 10, ((len(ids) + per - 1) // per) * (H + 6) + 8), "#111"); d = ImageDraw.Draw(S)
    for n, i in enumerate(ids):
        x = 8 + n % per * (3 * fw + 14); y = 6 + n // per * (H + 6); a = T.A[i]
        for k in (1, 2, 3): S.paste(fr(i, k).resize((fw, fh), Image.LANCZOS), (x + (k - 1) * fw, y))
        d.text((x + 2, y + fh + 3), f"{a[0]:,}  {a[2][:20]}: {a[1][:78]}", font=T.F(14), fill="#ffd84d")
    S.save(T.T + out); print(out, S.size)
if __name__ == "__main__":
    by = lambda n, k: [i for i, a in T.A.items() if a[2] == n and a[4] >= 180][:k]
    if sys.argv[1] == "a": sheet(by("Sleetly Canada", 7) + by("True West Canada", 1), "f1_sleetly.png")
    if sys.argv[1] == "b": sheet([i for i, a in T.A.items() if a[2] == "Northbound Geo"][3:11], "f2_northbound.png")
    if sys.argv[1] == "c": sheet([i for n in ("Jet Stream Canada", "Kyle's Forecasts", "Canada Weather Update", "True Latitude", "IsobarWeatherCanada", "Canada Weather Watch", "Crazy Weather Canada", "Hidden Canada") for i in sorted(by(n, 30), key=lambda i: -T.A[i][0])[:1]], "f3_others.png")
