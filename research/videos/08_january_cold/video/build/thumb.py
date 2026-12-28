"""Thumbnail: the whole map of Canada in warm colours, Alberta and Saskatchewan in icy blue, one arrow, two words. Map: Natural Earth (public domain). No photos, no AI images."""
import sys, json, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, "/home/user/Youtube-Channel-3/research/videos/07_january_outlook/video/build")
import maps as M
from lib import FD
OUT = sys.argv[1]; WORDS = sys.argv[2:] or ["COIN", "FLIP"]; SIZE = 232 if len(WORDS) > 1 else 300
# zoom: the wide map is 3840x2160 with room around Canada; crop so the country fills the frame
CROP = (330, 250, 3710, 250 + int(3380 * 9 / 16)); S = 1920 / (CROP[2] - CROP[0])
A = json.load(open(M.NE + "ne_50m_admin_1_states_provinces_lakes.geojson"))["features"]; C = json.load(open(M.NE + "ne_50m_admin_0_countries.geojson"))["features"]; LK = [f for f in json.load(open(M.NE + "ne_50m_lakes.geojson"))["features"] if (f["properties"].get("scalerank") or 9) <= 2]
ca = [f for f in A if f["properties"].get("admin") == "Canada"]; cold = [f for f in ca if f["properties"]["name"] in ("Alberta", "Saskatchewan")]; warm = [f for f in ca if f not in cold]; assert len(cold) == 2
def mask(fs, fn=M.polys, **k):
    m = Image.new("L", (M.MW, M.MH), 0); d = ImageDraw.Draw(m); (fn("canada", fs, d, 255) if fn is M.polys else fn("canada", fs, d, 255, k["w"])); return m.crop(CROP).resize((1920, 1080), Image.LANCZOS)
lake = np.asarray(mask(LK)) / 255.; Mw = np.asarray(mask(warm)) / 255. * (1 - lake); Mc = np.asarray(mask(cold)) / 255.; us = np.asarray(mask([f for f in C if f["properties"]["ADMIN"] in ("United States of America", "Greenland")])) / 255.; ln = np.asarray(mask(ca, M.lines, w=11)) / 255.
Y, X = np.mgrid[0:1080, 0:1920]; mix = lambda a, b, t: np.array(a)[None, None] * (1 - t[..., None]) + np.array(b)[None, None] * t[..., None]
bg = mix((22, 44, 78), (5, 11, 24), np.clip(np.hypot((X - 960) / 1200, (Y - 520) / 760), 0, 1)); im = bg * (1 - us[..., None]) + np.array((30, 47, 71)) * us[..., None]
over = lambda im, col, a: im * (1 - a[..., None]) + col * a[..., None]
rng = np.random.default_rng(3); n = sum(np.asarray(Image.fromarray((rng.random((max(2, 1080 // k), max(2, 1920 // k))) * 255).astype(np.uint8)).resize((1920, 1080), Image.BICUBIC)) / 255. * w for k, w in ((160, .5), (60, .3), (22, .2)))
heat = mix((255, 196, 46), (214, 30, 22), np.clip((X / 1920) * .75 + (1 - Y / 1080) * .15 + (n - .5) * .55 + .05, 0, 1)); im = over(im, heat, Mw)
glow = np.asarray(Image.fromarray((Mc * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(34))) / 255.; im = over(im, np.array((90, 215, 255.)), np.clip(glow * 1.25, 0, 1) * (1 - Mc) * .85)
v = np.abs(np.sin((X * .9 + Y * 1.3) / 46 + n * 9)) ** 9 * .55 + np.abs(np.sin((X * 1.2 - Y * .8) / 57 + n * 8)) ** 10 * .5; ice = mix((26, 128, 236), (190, 238, 255), np.clip((n - .28) * 1.25, 0, 1)); ice = ice + (255 - ice) * np.clip(v, 0, .8)[..., None]; im = over(im, ice, Mc)
im = over(im, np.array((255, 255, 255.)), ln * .92); I = Image.fromarray(im.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(I)
F = ImageFont.truetype(FD + "InterDisplay-Black.otf", SIZE)
def text(x, y, t, fill):
    sh = Image.new("RGBA", I.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((x + 8, y + 12), t, font=F, fill=(0, 0, 0, 190), stroke_width=20, stroke_fill=(0, 0, 0, 190)); sh = sh.filter(ImageFilter.GaussianBlur(10)); I.paste(sh, (0, 0), sh); ImageDraw.Draw(I).text((x, y), t, font=F, fill=fill, stroke_width=17, stroke_fill=(4, 9, 20))
top = F.getbbox(WORDS[0], anchor="ls")[1]; base = 1080 - 48; x = 48; spots = []
for k, w in enumerate(WORDS):
    text(x, base - F.getmetrics()[0], w, "white" if k == 0 and len(WORDS) > 1 else (255, 221, 51)); wd = ImageDraw.Draw(I).textlength(w, font=F); spots.append((x, x + wd)); x += wd + 58
d = ImageDraw.Draw(I)
# arrow: starts just above the words, curves up into the middle of the blue
cx = float(np.average(X[Mc > .5])); cy = float(np.average(Y[Mc > .5])); ytext = base + top
p0, p1, p2 = np.array((spots[0][0] + 150., ytext - 60.)), np.array((spots[0][0] + 170., cy + 60.)), np.array((cx - 118., cy + 28.))
t = np.linspace(0, 1, 60)[:, None]; P = (1 - t) ** 2 * p0 + 2 * t * (1 - t) * p1 + t ** 2 * p2; dv = P[-1] - P[-6]; dv = dv / np.hypot(*dv); q = np.array((-dv[1], dv[0])); tip = P[-1] + dv * 92; head = [tuple(tip), tuple(P[-1] + q * 78 - dv * 26), tuple(P[-1] - q * 78 - dv * 26)]
def stroke(w, c):
    for a in P: d.ellipse((a[0] - w / 2, a[1] - w / 2, a[0] + w / 2, a[1] + w / 2), fill=c)
    for a, b in zip(P[:-1], P[1:]): d.line((tuple(a), tuple(b)), fill=c, width=int(w))
stroke(74, (4, 9, 20)); d.line(head + [head[0], head[1]], fill=(4, 9, 20), width=34, joint="curve"); d.polygon(head, fill=(4, 9, 20)); stroke(42, (255, 255, 255)); d.polygon(head, fill=(255, 255, 255))
I.save(OUT, quality=93); print(OUT, I.size)
