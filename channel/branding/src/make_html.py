"""Generate branding HTML (inline SVG) for True West Canada. Rendered to PNG by render.js."""
import math, random, os
OUT = os.path.dirname(os.path.abspath(__file__))
NIGHT, DEEP, GLACIER, GOLD, SNOW = "#0F1C2E", "#16283F", "#6EC3C9", "#E7A93A", "#F3EFE6"

def contours(w, h, n=28, seed=7, opacity=0.14, stroke=2):
    rnd = random.Random(seed); paths = []
    for i in range(n):
        y0 = h * (i + 0.5) / n
        a1, a2 = rnd.uniform(10, 38), rnd.uniform(6, 22)
        f1, f2 = rnd.uniform(1.2, 2.6), rnd.uniform(3.0, 5.5)
        p1, p2 = rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)
        pts = []
        for k in range(0, 121):
            x = w * k / 120
            y = y0 + a1 * math.sin(f1 * 6.283 * x / w + p1) + a2 * math.sin(f2 * 6.283 * x / w + p2)
            pts.append(f"{x:.1f},{y:.1f}")
        paths.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{GLACIER}" stroke-opacity="{opacity}" stroke-width="{stroke}"/>')
    return "\n".join(paths)

def ridge(w, base, peaks, color, opacity=1.0, flat_from=None):
    """Mountain silhouette: peaks = list of (x_frac, height_px); flat prairie after flat_from (x frac)."""
    pts = [(0, base)]
    for xf, hgt in peaks:
        pts.append((xf * w, base - hgt))
    if flat_from is not None:
        pts.append((flat_from * w, base)); pts.append((w, base))
    else:
        pts.append((w, base))
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + f" L{w},{base+2000} L0,{base+2000} Z"
    return f'<path d="{d}" fill="{color}" fill-opacity="{opacity}"/>'

FONT = "font-family:'Inter Display','Inter',sans-serif"

def page(w, h, body, bg=NIGHT, transparent=False):
    bgcss = "transparent" if transparent else bg
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
html,body{{margin:0;padding:0;width:{w}px;height:{h}px;overflow:hidden;background:{bgcss}}}
svg{{display:block}}</style></head><body>{body}</body></html>"""

def emblem(size, with_bg=True):
    s = size; c = s / 2
    back = ridge(s, s*0.66, [(0.08, s*0.10), (0.20, s*0.30), (0.30, s*0.18), (0.42, s*0.36), (0.54, s*0.16), (0.62, s*0.06)], GLACIER, 0.45, flat_from=0.70)
    front = ridge(s, s*0.70, [(0.04, s*0.06), (0.16, s*0.22), (0.26, s*0.12), (0.36, s*0.28), (0.47, s*0.10), (0.56, s*0.03)], GLACIER, 1.0, flat_from=0.62)
    sun = f'<circle cx="{s*0.70:.1f}" cy="{s*0.47:.1f}" r="{s*0.11:.1f}" fill="{GOLD}"/>'
    horizon = f'<rect x="0" y="{s*0.70:.1f}" width="{s}" height="{s*0.012:.1f}" fill="{GOLD}"/>'
    ground = f'<rect x="0" y="{s*0.712:.1f}" width="{s}" height="{s*0.3:.1f}" fill="{DEEP}"/>'
    rows = "".join(f'<rect x="{s*0.62:.1f}" y="{s*(0.74+0.045*i):.1f}" width="{s*0.38:.1f}" height="{s*0.006:.1f}" fill="{GOLD}" fill-opacity="{0.55-0.1*i:.2f}"/>' for i in range(4))
    inner = (contours(s, s*0.66, n=10, seed=3, opacity=0.18, stroke=s/260) if with_bg else "") + sun + back + front + ground + horizon + rows
    clip = f'<clipPath id="cl"><circle cx="{c}" cy="{c}" r="{c}"/></clipPath>'
    bg = f'<circle cx="{c}" cy="{c}" r="{c}" fill="{NIGHT}"/>' if with_bg else ""
    ring = f'<circle cx="{c}" cy="{c}" r="{c - s*0.012:.1f}" fill="none" stroke="{GOLD}" stroke-width="{s*0.024:.1f}"/>'
    return f'<svg width="{s}" height="{s}" viewBox="0 0 {s} {s}"><defs>{clip}</defs>{bg}<g clip-path="url(#cl)">{inner}</g>{ring}</svg>'

# ---- profile picture 800x800
open(os.path.join(OUT, "profile.html"), "w").write(page(800, 800, emblem(800), transparent=True))
# ---- watermark 150x150 (transparent corners)
open(os.path.join(OUT, "watermark.html"), "w").write(page(150, 150, emblem(150), transparent=True))

# ---- banner 2560x1440, safe area 1546x423 centred at (507,508)
W, H = 2560, 1440
mtn_back = ridge(W, 1180, [(0.02, 120), (0.08, 260), (0.13, 170), (0.19, 330), (0.25, 190), (0.31, 280), (0.37, 150), (0.42, 80)], GLACIER, 0.30, flat_from=0.47)
mtn_front = ridge(W, 1215, [(0.01, 60), (0.06, 200), (0.11, 120), (0.16, 250), (0.22, 140), (0.28, 210), (0.33, 90), (0.38, 40)], GLACIER, 0.85, flat_from=0.42)
ground = f'<rect x="0" y="1215" width="{W}" height="300" fill="{DEEP}"/><rect x="0" y="1213" width="{W}" height="6" fill="{GOLD}"/>'
rows = "".join(f'<rect x="{W*0.45:.0f}" y="{1240+30*i}" width="{W*0.55:.0f}" height="4" fill="{GOLD}" fill-opacity="{0.45-0.08*i:.2f}"/>' for i in range(5))
sun = f'<circle cx="{W*0.83:.0f}" cy="1060" r="110" fill="{GOLD}" fill-opacity="0.9"/>'
text = f'''
<text x="{W/2}" y="648" text-anchor="middle" style="{FONT};font-weight:900;font-size:118px;letter-spacing:5px" fill="{SNOW}">TRUE WEST <tspan fill="{GOLD}">CANADA</tspan></text>
<text x="{W/2}" y="728" text-anchor="middle" style="{FONT};font-weight:500;font-size:44px" fill="{SNOW}" fill-opacity="0.88">The real stories behind Western Canada's towns, mountains and prairies</text>
<text x="{W/2}" y="805" text-anchor="middle" style="{FONT};font-weight:700;font-size:34px;letter-spacing:7px" fill="{GLACIER}">NEW DOCUMENTARY EVERY 2–3 DAYS</text>'''
svg = f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="{NIGHT}"/>{contours(W, 1180, n=34, seed=11, opacity=0.12, stroke=2.5)}{sun}{mtn_back}{mtn_front}{ground}{rows}{text}</svg>'
open(os.path.join(OUT, "banner.html"), "w").write(page(W, H, svg))
# banner preview with safe-area guide
guide = f'<rect x="507" y="508" width="1546" height="423" fill="none" stroke="#ff3b3b" stroke-width="4" stroke-dasharray="18 12"/>'
open(os.path.join(OUT, "banner_guide.html"), "w").write(page(W, H, svg.replace("</svg>", guide + "</svg>")))

# ---- thumbnail overlay 1280x720 (transparent photo area) + example
TW, TH = 1280, 720
def thumb(line1, line2, region, photo_bg=None):
    grad = f'''<defs><linearGradient id="g" x1="0" x2="1" y1="0" y2="0">
<stop offset="0" stop-color="{NIGHT}" stop-opacity="0.92"/><stop offset="0.48" stop-color="{NIGHT}" stop-opacity="0.70"/><stop offset="0.72" stop-color="{NIGHT}" stop-opacity="0"/></linearGradient></defs>'''
    bg = photo_bg or ""
    tag = f'<rect x="40" y="36" rx="22" ry="22" width="250" height="52" fill="{GOLD}"/><text x="165" y="72" text-anchor="middle" style="{FONT};font-weight:900;font-size:26px;letter-spacing:4px" fill="{NIGHT}">TRUE WEST</text>'
    l1 = f'<text x="52" y="350" style="{FONT};font-weight:900;font-size:128px;letter-spacing:1px" fill="{SNOW}" stroke="{NIGHT}" stroke-width="3" paint-order="stroke">{line1}</text>'
    l2 = f'<text x="56" y="470" style="{FONT};font-weight:900;font-size:86px" fill="{GOLD}" stroke="{NIGHT}" stroke-width="3" paint-order="stroke">{line2}</text>'
    pin = f'<g transform="translate(52,600)"><rect rx="24" ry="24" width="{70+21*len(region)}" height="56" fill="{NIGHT}" fill-opacity="0.85" stroke="{GLACIER}" stroke-width="3"/><circle cx="30" cy="28" r="9" fill="{GLACIER}"/><text x="50" y="38" style="{FONT};font-weight:700;font-size:28px;letter-spacing:3px" fill="{SNOW}">{region}</text></g>'
    return f'<svg width="{TW}" height="{TH}" viewBox="0 0 {TW} {TH}">{grad}{bg}<rect width="{TW}" height="{TH}" fill="url(#g)"/>{tag}{l1}{l2}{pin}</svg>'
open(os.path.join(OUT, "thumb_overlay.html"), "w").write(page(TW, TH, thumb("PLACE NAME", "ONE TRUE HOOK", "PROVINCE"), transparent=True))
demo_bg = (f'<rect width="{TW}" height="{TH}" fill="{DEEP}"/>' + contours(TW, TH, n=16, seed=5, opacity=0.25, stroke=2)
           + ridge(TW, 640, [(0.30, 120), (0.42, 330), (0.52, 200), (0.63, 420), (0.74, 260), (0.86, 380), (0.97, 180)], GLACIER, 0.55)
           + ridge(TW, 700, [(0.35, 60), (0.48, 210), (0.60, 120), (0.71, 300), (0.83, 170), (0.95, 260)], "#2E6F78", 1.0))
open(os.path.join(OUT, "thumb_example.html"), "w").write(page(TW, TH, thumb("ROGERS PASS", "TUNNELLED TWICE", "BRITISH COLUMBIA", demo_bg)))
print("html written")
