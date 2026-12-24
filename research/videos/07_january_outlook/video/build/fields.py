"""Puts real gridded data on the video's maps. Writes small arrays that the renderer reads.
 outlook  Environment Canada's December-February odds (classes read from its published map, see eccc_fit.py)
 t2m_*    ERA5 hourly air temperature, every 2 hours, January 1998, January 2024, February 2016
 sst      NOAA OISST sea-surface temperature difference from normal, weekly, June to 21 December 2026, plus 15 December 1997
 wind_*   NOAA GEFS winds: 250 hPa (jet stream) and 10 hPa (polar vortex) on 23 December 2026; 10 hPa on 26 January in one model run that breaks down"""
import sys, numpy as np, datetime as dt, glob, os
from scipy.ndimage import map_coordinates, gaussian_filter
from lib import *
from maps import grid, MAPS
def samp(F, lat0, dlat, lon0, dlon, lat, lon, order=1, wrap=False, cval=np.nan):
    i = (lat - lat0) / dlat; j = (lon - lon0) / dlon
    if wrap: n = F.shape[1]; F = np.concatenate([F, F[:, :1]], 1); j = np.mod(j, n)
    return map_coordinates(F, [i, j], order=order, mode="nearest" if wrap else "constant", cval=cval)
def outlook():
    z = np.load(SP + "/eccc_grid.npz"); g = z["g"].astype(np.float32); la, lo = z["lat"], z["lon"]; bad = g < 40
    from scipy.ndimage import distance_transform_edt as edt
    _, (iy, ix) = edt(bad, return_indices=True); g = gaussian_filter(g[iy, ix], 1.3)       # fill outside the forecast area, soften the 0.25 degree steps
    lon, lat = grid("canada", 2); f = samp(g, la[0], la[1]-la[0], lo[0], lo[1]-lo[0], lat, lon, cval=95.0); np.save(ASSETS + "/outlook.npy", f.astype(np.float16)); print("outlook", f.shape)
def t2m(ym, name, step=2):
    z = np.load(f"{SP}/era5/t2m_{ym}.npz"); T = z["t"]; lon, lat = grid(name, 4); lon = np.where(lon < 0, lon + 360, lon); la, lo = z["lat"], z["lon"]; idx = list(range(0, T.shape[0], step)); out = np.zeros((len(idx),) + lat.shape, np.float16)
    for k, i in enumerate(idx): out[k] = samp(T[i].astype(np.float32), la[0], la[1]-la[0], lo[0], lo[1]-lo[0], np.clip(lat, la[-1], la[0]), np.clip(lon, lo[0], lo[-1]))
    np.save(f"{ASSETS}/t2m_{ym}_{name}.npy", out); open(f"{ASSETS}/t2m_{ym}_{name}.txt", "w").write(f"{z['start']} {step}"); print("t2m", ym, name, out.shape, float(out.min()), float(out.max()))
def sst():
    import h5py
    lon, lat = grid("pacific", 4); lon = np.mod(lon, 360); F = sorted(glob.glob(SP + "/sst/2026*.nc")) + [SP + "/sst/19971215.nc"]; out = []
    for f in F:
        h = h5py.File(f, "r"); v = h["anom"]; a = v[0, 0].astype(np.float32); a[a == v.attrs["_FillValue"]] = np.nan; a = a * float(np.ravel(v.attrs["scale_factor"])[0]) + float(np.ravel(v.attrs["add_offset"])[0])
        m = np.isnan(a); w = gaussian_filter((~m).astype(np.float32), 1.6); a = gaussian_filter(np.where(m, 0, a), 1.6) / np.maximum(w, 1e-3); a[w < 0.05] = 0      # fill the land edge so colours reach the coast
        out.append(samp(a, -89.875, 0.25, 0.125, 0.25, lat, lon, wrap=True).astype(np.float16))
    np.save(ASSETS + "/sst.npy", np.array(out)); open(ASSETS + "/sst.txt", "w").write(" ".join(os.path.basename(f)[:8] for f in F)); print("sst", len(out), "max", float(np.nanmax(out[-2])))
def wind():
    z = np.load(SP + "/gefs/fields.npz")
    for key, u, v, name in (("jet", "u250", "v250", "na"), ("pv", "u10", "v10", "polar"), ("pvb", "bu10", "bv10", "polar")):
        lon, lat = grid(name, 4); lo = np.mod(lon, 360); U = samp(z[u], 90, -0.5, 0, 0.5, lat, lo, wrap=True); V = samp(z[v], 90, -0.5, 0, 0.5, lat, lo, wrap=True)
        # direction of east and north on the map at every pixel, so that wind can be drawn as movement in pixels
        from maps import topx
        x0, y0 = topx(name, lat, lon); e = 0.05; xe, ye = topx(name, lat, lon + e); s = np.sign(89.9 - lat); xn, yn = topx(name, np.minimum(lat + e, 89.99), lon); c = np.cos(np.radians(np.minimum(lat, 89.9)))
        km = 111.195 * e; ex, ey = (xe - x0) / (km * c), (ye - y0) / (km * c); nx, ny = (xn - x0) / km, (yn - y0) / km       # map pixels (3840 wide) per km
        np.savez(f"{ASSETS}/wind_{key}.npz", spd=np.hypot(U, V).astype(np.float32), px=((U*ex + V*nx)*3.6).astype(np.float32), py=((U*ey + V*ny)*3.6).astype(np.float32)); print(key, "max km/h", round(float(np.hypot(U, V).max()*3.6)), "run", str(z["member"]), int(z["step"]))
if __name__ == "__main__":
    J = {"outlook": outlook, "a": lambda: t2m("199801", "south"), "b": lambda: t2m("202401", "south"), "c": lambda: t2m("201602", "south"), "d": lambda: t2m("199801", "west"), "e": lambda: t2m("202401", "west"), "sst": sst, "wind": wind}
    for k in sys.argv[1:] or J: J[k]()
