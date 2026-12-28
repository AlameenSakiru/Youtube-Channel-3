"""Final photo set: sized copies in video/photos, plus photos.json with place, date, author, licence and page of every one. All from Wikimedia Commons; only CC0, CC BY, CC BY-SA and public domain are accepted."""
import json, re, os
from PIL import Image, ImageOps
from base import SP5, VID
M = json.load(open(SP5 + "/cm/meta.json")); os.makedirs(VID + "/photos", exist_ok=True); W = json.load(open(SP5 + "/cm/want.json"))
# key on screen: (download, caption, author as shown, extra)
P = {"halifax": ("halifax", "MacKay Bridge, Halifax, January 2026", "Quintin Soloviev", {"pan": [.05, .55]}), "stjohns": ("stjohns3", "The Battery, St. John’s, October 2013", "Maciej", {"pan": [.3, .75]}), "rink": ("rink", "Nathan Phillips Square, Toronto, December 2015", "Self_Same_Self", {}),
     "tostreet": ("uniave", "University Avenue, Toronto, February 2019", "Paf", {}), "yellowknife": ("yellowknife", "Yellowknife, December 2017", "Mike Tidd", {}), "montreal": ("kondiaronk", "Mount Royal, Montréal, December 2022", "Wilfredo Rodríguez", {"pan": [.15, .75]}), "winnipeg": ("winnipeg", "Winnipeg, January 2014", "Robert Linsdell", {}),
     "whitehorse": ("whitehorse", "Whitehorse at 40 below, January 2012", "Anthony DeLorenzo", {}), "commute": ("whitehorse2", "Whitehorse at 40 below, January 2012", "Anthony DeLorenzo", {}), "edmonton": ("edmonton", "Edmonton, February 2025", "Joli Rumi", {}), "regina": ("regina5", "Regina, January 2010", "Daniel Paquet", {"pan": [.7, .2]}),
     "saskatoon": ("saskatoon", "Saskatoon, January 2008", "Thomas Kelley", {"box": [.27, 0, .72, 1], "pan": [0, 1]}), "heater": ("parked", "Whitehorse, March 2012", "Anthony DeLorenzo", {}), "prairie": ("roadregina", "Road to Regina, January 2007", "Daniel Paquet", {}), "again": ("whiteout", "Edmonton, January 2011", "Kurt Bauschardt", {}), "valley": ("monotone", "Edmonton, November 2019", "Kurayba", {}),
     "halifax2": ("halifax2", "MacKay Bridge, Halifax, January 2026", "Quintin Soloviev", {}), "stjohns4": ("stjohns4", "The Battery, St. John’s, April 2010", "Joanna Poe", {}), "uniave": ("uniave", "University Avenue, Toronto, February 2019", "Paf", {}), "yellowknife2": ("yellowknife2", "Yellowknife, December 2017", "Mike Tidd", {}), "winnipeg2": ("winnipeg2", "The Forks, Winnipeg, February 2014", "Robert Linsdell", {}),
     "icefog": ("icefog", "Ice fog, Whitehorse, January 2012", "Anthony DeLorenzo", {}), "calgary": ("calgary", "Calgary, December 24, 2016", "Daniel (Glasgow)", {}), "regina6": ("regina6", "Regina, January 2010", "Daniel Paquet", {})}      # second pictures for the longer version
out = {}
for k, (d, cap, by, ex) in P.items():
    m = M[W[d]]; lic = m["lic"]; assert re.match(r"^(CC0|CC BY(-SA)? \d\.\d|Public domain)$", lic), (k, lic); assert not m["restr"], (k, m["restr"])
    im = ImageOps.exif_transpose(Image.open(f"{SP5}/photos_dl/{d}.jpg")).convert("RGB")
    if k != "saskatoon" and im.width > 2560: im = im.resize((2560, round(im.height * 2560 / im.width)), Image.LANCZOS)
    f = f"wm5_{k}.jpg"; im.save(f"{VID}/photos/{f}", quality=88, optimize=True); out[k] = dict(file=f, credit=f"{cap} · {by}, {lic}", caption=cap, artist=by, title=W[d], page=m["page"], lic=lic, lic_url=m["lic_url"], date=m["date"], **ex); print(k, im.size, os.path.getsize(f"{VID}/photos/{f}") // 1024, "kB |", out[k]["credit"])
json.dump(out, open(VID + "/photos.json", "w"), indent=1, ensure_ascii=False)
