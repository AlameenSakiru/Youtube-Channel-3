"""Copies the downloaded Commons photos into the repo and writes photos.json (file, on-screen credit, licence data)."""
import json, os
from PIL import Image
from lib import REPO, SP
DL = SP + "/photos_dl"; META = json.load(open(SP + "/photo_meta.json"))
CAP = {      # key: (caption, name to credit)
 "ice98": ("The January 1998 ice storm, photographed on the U.S. side, January 8, 1998", "J. Jensenius, NOAA"), "ice98b": ("Ice thickness, the January 1998 ice storm, U.S. side, January 8, 1998", "J. Jensenius, NOAA"),
 "branch": ("Ice from freezing rain, Quebec, December 2009", "Velatrix"), "cedar": ("Freezing rain, Waterdown, Ontario, December 2013", "Laslovarga"), "pylon": ("Frozen power lines, Toronto, December 2013", "Peter Balcerzak"),
 "edmsky": ("Edmonton, March 2017", "formulanone"), "frost": ("Edmonton, January 2017", "IQRemix"), "trail": ("Edmonton, January 2017", "IQRemix"), "bench": ("Edmonton, January 2017", "IQRemix"), "night": ("High Level Bridge, Edmonton, February 2017", "IQRemix"),
 "cgy16a": ("Calgary, January 2016", "Daniel (Glasgow)"), "cgy16b": ("Calgary, January 2016", "Daniel (Glasgow)"), "cgy16c": ("Calgary, January 2016", "Daniel (Glasgow)"), "chinook": ("Chinook arch west of Calgary, Alberta, January 2011", "Jack Borno"),
 "sask": ("Saskatchewan, February 2009", "BriYYZ"), "drift": ("Saskatchewan, February 2009", "BriYYZ"), "skroad": ("Highway 37, Saskatchewan, January 2010", "Qyd"), "regina": ("Downtown Regina, November 2008", "Charles Phelps"), "sundogs": ("Sun dogs, Regina, December 2009", "daryl_mitchell"),
 "vanrain": ("Vancouver, October 2003", "Tom Harpel"), "vanbay": ("Vancouver, February 2012", "La Citta Vita"), "toronto": ("Queen Street East, Toronto, January 2026", "Dillan Payne"), "montreal": ("Lachine Canal, Montréal, March 2012", "Artur Staszewski"), "ottawa": ("Rideau Canal, Ottawa, February 2009", "John B. Codrington"),
 "lines_ab": ("Power lines, Rocky View County, Alberta, May 2019", "TagaSanPedroAko"), "atlantic": ("Jeddore Harbour, Nova Scotia, January 2018", "NSEasternShoreChemist"), "yukon": ("Robert Campbell Highway, Yukon, February 2014", "Susan Drury"), "yukon2": ("Robert Campbell Highway, Yukon, February 2014", "Susan Drury"),
 "end": ("Edmonton, December 2013", "Dane-Photography.ca"),
}
os.makedirs(REPO + "/photos", exist_ok=True); out = {}; miss = []
for k, (cap, who) in CAP.items():
    s = f"{DL}/{k}.jpg"
    if not os.path.exists(s): miss.append(k); continue
    m = META[k]; assert m["ok"], k; d = f"{REPO}/photos/wm4_{k}.jpg"; im = Image.open(s).convert("RGB")
    if im.width > 2400: im = im.resize((2400, round(im.height*2400/im.width)), Image.LANCZOS)
    if not os.path.exists(d): im.save(d, quality=90)
    out[k] = dict(file=os.path.basename(d), credit=f"{cap} · {who}, {m['lic'].lower() if m['lic'] == 'Public domain' else m['lic']}", caption=cap, artist=who, title=m["title"], page=m["page"], licence=m["lic"], licence_url=m["lic_url"], width=im.width, height=im.height)
json.dump(out, open(REPO + "/photos.json", "w"), indent=1, ensure_ascii=False); print(len(out), "photos", sum(os.path.getsize(f"{REPO}/photos/{v['file']}") for v in out.values())//1024, "kB; missing:", miss); print({k: (v["width"], v["height"]) for k, v in out.items()})
