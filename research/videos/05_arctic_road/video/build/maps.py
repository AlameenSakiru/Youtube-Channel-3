import sys, time
from multiprocessing import Pool
from lib import *
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

def render(name):
    from mpl_toolkits.basemap import Basemap
    spec = MAPS[name]; ext = spec.get("_ext", ())
    kw = {k: v for k, v in spec.items() if not k.startswith("_")}
    t = time.time()
    fig = plt.figure(figsize=(16, 9), dpi=180); ax = fig.add_axes([0, 0, 1, 1])
    m = Basemap(resolution=spec["_res"], area_thresh=spec["_at"], ax=ax, **kw)
    out = []
    for style in ("light", "dark"):
        ax.cla()
        if style == "light":
            m.drawmapboundary(fill_color=NAVY2, linewidth=0); m.fillcontinents(color=LAND, lake_color=LAKE)
            m.drawcoastlines(color="#7FA7B6", linewidth=0.4)
        else:
            m.drawmapboundary(fill_color="#0B1522", linewidth=0); m.fillcontinents(color=NAVY, lake_color="#1D3550")
        if "countries" in ext:
            m.drawcountries(color="#8A99A6" if style == "light" else "#24405E", linewidth=1.2)
        if "states" in ext:
            m.drawstates(color="#A3B1BC" if style == "light" else "#1E3752", linewidth=0.8)
        if "rivers" in ext:
            m.drawrivers(color=LAKE if style == "light" else "#1D3550", linewidth=1.6)
        if "equator" in ext:
            m.drawparallels([0], color="#8A99A6" if style == "light" else "#24405E", linewidth=1.0, dashes=[4, 4], labels=[0, 0, 0, 0])
        ax.set_xlim(m.llcrnrx, m.urcrnrx); ax.set_ylim(m.llcrnry, m.urcrnry); ax.axis("off")
        fn = f"{ASSETS}/map_{name}_{style}.png"
        fig.savefig(fn, dpi=180); out.append(fn)
    plt.close(fig)
    return name, round(time.time() - t, 1), out

if __name__ == "__main__":
    names = sys.argv[1:] or list(MAPS)
    with Pool(min(4, len(names))) as p:
        for r in p.imap_unordered(render, names): print(r, flush=True)
