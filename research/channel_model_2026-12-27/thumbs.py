"""Contact sheets of thumbnails with views and titles. Images stay in the temporary folder; they are other people's work and are not saved in the project."""
import json, os, time, requests, io, sys, textwrap
from PIL import Image, ImageDraw, ImageFont
T = "/tmp/claude-0/s/796822948610/scratchpad/thumbs/"; UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) DocumentaryResearch/1.0"}
F = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", s)
def get(i):
    p = T + i + ".jpg"
    if not os.path.exists(p):
        for n in ("maxresdefault", "hq720", "hqdefault"):
            r = requests.get(f"https://i.ytimg.com/vi/{i}/{n}.jpg", headers=UA, timeout=12); time.sleep(.25)
            if r.status_code == 200 and len(r.content) > 3000: open(p, "wb").write(r.content); break
        else: return Image.new("RGB", (1280, 720), "#444")
    im = Image.open(p).convert("RGB")
    if abs(im.width / im.height - 16 / 9) > .05: h = int(im.width * 9 / 16); im = im.crop((0, (im.height - h) // 2, im.width, (im.height + h) // 2))
    return im
def sheet(rows, out, cols=4, w=480):
    h = w * 9 // 16; H = h + 62; S = Image.new("RGB", (cols * (w + 10) + 10, ((len(rows) + cols - 1) // cols) * (H + 8) + 10), "#111"); d = ImageDraw.Draw(S)
    for k, (i, v, t, c) in enumerate(rows):
        x = 10 + k % cols * (w + 10); y = 10 + k // cols * (H + 8); S.paste(get(i).resize((w, h), Image.LANCZOS), (x, y)); d.text((x + 2, y + h + 3), f"{v:,}  {c[:24]}", font=F(16), fill="#ffd84d")
        for j, ln in enumerate(textwrap.wrap(t, 52)[:2]): d.text((x + 2, y + h + 23 + j * 17), ln, font=F(13), fill="white")
    S.save(T + out); print(out, S.size)
A = {}
for f in ("now_known.json", "now_new.json", "now_wx.json"):
    for v in json.load(open(f)).values():
        for x in v.get("videos", []):
            if x.get("views") is not None: A[x["video_id"]] = (x["views"], x["title"], v["name"].strip(), x["age_days_lower"], x["length_sec"] or 0)
if __name__ == "__main__":
    by = lambda n: [(i, a[0], a[1], a[2]) for i, a in A.items() if a[2] == n and a[4] >= 180]
    sheet(by("Sleetly Canada")[:7] + by("True West Canada")[:4], "s1_sleetly_ours.png")
    sheet(by("Northbound Geo")[:16], "s2_northbound.png")
