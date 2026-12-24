import os, json, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SP = "/tmp/claude-0/s/796822948610/scratchpad/vid4"
REPO = "/home/user/Youtube-Channel-3/research/videos/07_january_outlook/video"
HERE = os.path.dirname(os.path.abspath(__file__))
PHOTOS = REPO + "/photos"
ASSETS = SP + "/assets"
os.makedirs(ASSETS, exist_ok=True)
W, H = 1920, 1080
FPS = 30
NAVY, NAVY2, TEAL, AMBER, CREAM = "#0F1C2E", "#16283F", "#6EC3C9", "#E7A93A", "#F3EFE6"
LAND, LAKE = "#E4EAEE", "#A9D0DC"
FD = "/usr/share/fonts/opentype/inter/"
_fc = {}
def font(name, size):
    k = (name, size)
    if k not in _fc: _fc[k] = ImageFont.truetype(FD + name + ".otf", size)
    return _fc[k]
BLACK = "InterDisplay-Black"; XB = "InterDisplay-ExtraBold"; BOLD = "InterDisplay-Bold"
SEMI = "Inter-SemiBold"; MED = "Inter-Medium"; REG = "Inter-Regular"; ITAL = "InterDisplay-MediumItalic"

def hexrgb(h, a=255):
    h = h.lstrip("#"); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

def wrap(draw, text, fnt, maxw):
    words, lines, cur = text.replace("\n", " ").split(" "), [], ""  # split on plain spaces only, so a no-break space keeps words together
    words = [w for w in words if w]
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def halo_text(d, xy, text, fnt, fill, halo=None, hw=4, anchor="la"):
    if halo:
        d.text(xy, text, font=fnt, fill=halo, anchor=anchor, stroke_width=hw, stroke_fill=halo)
    d.text(xy, text, font=fnt, fill=fill, anchor=anchor)
