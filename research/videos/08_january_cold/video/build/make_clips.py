"""Turns the downloaded clips (Wikimedia Commons, CC BY / CC BY-SA) into numbered pictures at 30 a second and adds them to clips.json. Only the seconds used are unpacked. Skips clips that are not there, so the photo stays in their place."""
import subprocess, shutil, glob
from base import *
M = json.load(open(SP5 + "/cm/meta.json")); C = json.load(open(SP5 + "/clips.json"))
# key: (download, Commons file, start second, seconds, filter, caption, author, extra)
K = {"tostreet": ("tostreet", "TTC 509 Harbourfront Streetcar on Queen's Quay (March 2025) 001.webm", 0, 8, "scale=1920:1080", "Queen’s Quay, Toronto, March 2025", "Sky’s Trains", {}),
     "montreal": ("montreal", "Montreal snow removal 2022.webm", 1, 9, "scale=1080:1920,crop=1080:1576:0:200", "Snow removal, Montréal, January 2022", "Siliconred", {}),
     "mtltraffic": ("mtltraffic", "Freezy Traffic.webm", 2, 9, "scale=1920:1080", "Winter traffic, Montréal, March 2017", "LIFEOFVIDS", {}),
     "deice": ("deice", "De-icing.ogv", 4, 9, "scale=1920:1080", "De-icing, Calgary airport, March 2017", "Pierre5018", {})}
for k, (d, t, a, n, vf, cap, by, ex) in K.items():
    f = f"{SP5}/photos_dl/{d}.vid"; C.pop(k, None)
    if not os.path.exists(f) or os.path.getsize(f) < 2e5: print(k, "not here, the photo stays"); continue
    m = M[t]; assert m["lic"].startswith(("CC BY", "CC0")) and "NC" not in m["lic"] and "ND" not in m["lic"]; o = f"{SP5}/clips/{k}"; shutil.rmtree(o, ignore_errors=True); os.makedirs(o)
    subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-i", f, "-t", str(n), "-an", "-vf", f"fps=30,{vf}", "-q:v", "3", "-start_number", "0", o + "/%05d.jpg"], check=True); L = len(glob.glob(o + "/*.jpg")); C[k] = dict(clip=o, n=L, fps=30, path=f"{o}/{L // 2:05d}.jpg", credit=f"{cap} · {by}, {m['lic']}", caption=cap, artist=by, title=t, page=m["page"], lic=m["lic"], lic_url=m["lic_url"], **ex); print(k, L, "pictures |", C[k]["credit"])
json.dump(C, open(SP5 + "/clips.json", "w"), indent=1, ensure_ascii=False)
