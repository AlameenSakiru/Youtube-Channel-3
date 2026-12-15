import sys, time
from multiprocessing import Pool
from lib import *
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

def render(name, dark=False):
    from mpl_toolkits.basemap import Basemap
    la, lo, w, h, res, at = MAPS[name]
    t = time.time()
    fig = plt.figure(figsize=(16, 9), dpi=180); ax = fig.add_axes([0, 0, 1, 1])
    m = Basemap(projection="lcc", lat_0=la, lon_0=lo, lat_1=62, lat_2=68, width=w, height=h, resolution=res, area_thresh=at, ax=ax)
    out = []
    for style in ("light", "dark"):
        ax.cla()
        if style == "light":
            m.drawmapboundary(fill_color=NAVY2, linewidth=0); m.fillcontinents(color=LAND, lake_color=LAKE)
            m.drawcoastlines(color="#7FA7B6", linewidth=0.4)
        else:
            m.drawmapboundary(fill_color="#0B1522", linewidth=0); m.fillcontinents(color=NAVY, lake_color="#1D3550")
        if name == "north":
            m.drawcountries(color="#8A99A6" if style == "light" else "#24405E", linewidth=1.2)
        ax.set_xlim(0, w); ax.set_ylim(0, h); ax.axis("off")
        fn = f"{ASSETS}/map_{name}_{style}.png"
        fig.savefig(fn, dpi=180); out.append(fn)
    plt.close(fig)
    return name, round(time.time() - t, 1), out

if __name__ == "__main__":
    with Pool(4) as p:
        for r in p.imap_unordered(render, list(MAPS)): print(r, flush=True)
