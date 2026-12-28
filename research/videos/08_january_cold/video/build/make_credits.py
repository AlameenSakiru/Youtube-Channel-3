"""CREDITS.md: every photo, clip and data set in the video, with its page and licence."""
from base import *
import shots as S, vis as V
used = []
for v in S.build():
    for k in ([v.key] if isinstance(getattr(v, "key", None), str) and v.key in V.PHOTO else []) + (list(v.k) if type(v).__name__ == "Pair" else []): used += [k] if k not in used else []
OLD_J = json.load(open("/home/user/Youtube-Channel-3/research/videos/07_january_outlook/video/photos.json")); L = []
for k in used:
    m = V.PHOTO[k]; o = m if "page" in m else OLD_J.get(k, m)
    if "clip" in m and "page" not in m: L.append(f"- {m['credit']}"); continue
    u = o.get("lic_url") or o.get("licence_url") or ""; o.setdefault("lic", o.get("licence") or m["credit"].rsplit(", ", 1)[-1]); L.append(f"- {o['caption']} · {o['artist']}, " + (f"[{o['lic']}]({u})" if u else o.get("lic", "")) + f" · [Commons page]({o['page']})")
open(VID + "/CREDITS.md", "w", encoding="utf8").write("# Pictures and data in the cold-start video\n\nAll photos and clips are free to use, also on a channel that earns money, as long as the credit stays in the description.\n\n## Photos and clips\n" + "\n".join(L) + """

## Data and maps
- Forecasts and winds: NOAA GEFS (public domain)
- Satellite pictures: NOAA GOES-18 and GOES-19 (public domain)
- Sea temperature: NOAA OISST v2.1 (public domain)
- Station records: Environment and Climate Change Canada, and NOAA GHCN-Daily
- Normals on the maps and the January 2024 temperatures: ERA5, Copernicus Climate Change Service / ECMWF, CC BY 4.0
- Map outlines: Natural Earth (public domain)
- Alberta alert and grid figures: CBC News, January 2024 (facts and one short quotation of the public alert)

## Sound
- Music and effects: made for this video by `build/music.py` from sine waves and noise. No samples.
- Voice: the channel's ElevenLabs narrator.
"""); print(len(L), "entries"); print("\n".join(L[:4]))
