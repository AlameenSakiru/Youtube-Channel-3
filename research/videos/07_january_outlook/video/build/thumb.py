"""The thumbnail. East: Environment Canada's outlook for this winter. West: the real air temperature on 13 January 2024 (ERA5), the last strong El Nino winter, when Edmonton's airport reached -45.9."""
import sys, datetime as dt, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageChops
from lib import *
import vis as V
def big(im, text, xy, size, fill, sw=14, anchor="la", stroke="#070E18"):
    ImageDraw.Draw(im).text(xy, text, font=font(BLACK, size), fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=stroke)
def warm(center, width):
    g = V.Outlook([(0, center[0], center[1], width)]); return g.frame(5, 5), g
def A(c=(51.0, -101), w=5000):      # red Canada with the real January 2024 cold pouring into the West
    r, g = warm(c, w)
    geo = V.Geo("canada", [(0, c[0], c[1], w)]); geo._b = geo.box(0)
    # the cold field redrawn on the same map and frame as the outlook
    from maps import grid; from scipy.ndimage import map_coordinates
    lon, lat = grid("canada", 2); b = [v/2 for v in geo._b]; lo = np.asarray(Image.fromarray(lon).resize((W, H), Image.BILINEAR, box=b)); la = np.asarray(Image.fromarray(lat).resize((W, H), Image.BILINEAR, box=b))
    z = np.load(SP + "/era5/t2m_202401.npz"); s = dt.datetime.fromisoformat(str(z["start"])); i = int((dt.datetime(2024, 1, 13, 15) - s).total_seconds()//3600); T = z["t"][i].astype(np.float32); lo = np.where(lo < 0, lo + 360, lo); v = map_coordinates(T, [(la - z["lat"][0])/-0.25, (lo - z["lon"][0])/0.25], order=1, mode="nearest")
    L = V.lut(V.TP, -55, 30); col = Image.fromarray(L[np.clip((v + 55)/85*1023, 0, 1023).astype(np.int32)]); m = np.clip((-15 - v)/9, 0, 1); x = np.linspace(0, 1, W)[None, :]; m = m*np.clip((0.60 - x)/0.10, 0, 1); ca = np.asarray(Image.open(ASSETS + "/canada_ca.png").resize((W, H), Image.BICUBIC, box=geo._b), np.float32)/255
    m = Image.fromarray((m*ca*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14)); m = ImageChops.multiply(m, Image.fromarray((ca*255).astype(np.uint8))); im = Image.composite(col, r, m); ln = Image.open(ASSETS + "/canada_lines.png").resize((W, H), Image.BICUBIC, box=geo._b); im.paste("#FFFFFF", (0, 0), ln.point(lambda q: int(q*0.75))); im = ImageEnhance.Color(im).enhance(1.15); return im
def vign(im, y0=560):
    g = np.clip((np.arange(H) - y0)/300, 0, 1)[:, None]*0.72*np.ones((H, W)); return Image.composite(Image.new("RGB", (W, H), "#050B14"), im, Image.fromarray((g*255).astype(np.uint8)))
if __name__ == "__main__":
    x = vign(A()); big(x, "LAST TIME:", (62, 612), 156, "#FFFFFF", 16); big(x, "−45.9°", (48, 732), 320, "#FFD23F", 20); x.convert("RGB").save(REPO + "/thumbnail_first_version.jpg", quality=93); print("thumbnail", os.path.getsize(REPO + "/thumbnail_first_version.jpg")//1024, "kB")
