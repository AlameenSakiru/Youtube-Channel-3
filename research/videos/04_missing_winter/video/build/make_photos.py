"""Copy downloaded Wikimedia Commons photos into the repo and write photos.json (file + on-screen credit + licence data)."""
import json, os, shutil, sys
from lib import REPO, SP
DL = SP.rsplit("/vid2", 1)[0] + "/v2/photos_dl"
META = json.load(open(SP.rsplit("/vid2", 1)[0] + "/v2/meta_all.json"))
CAP = {
 "gsl_summer": "Great Slave Lake at Yellowknife, June 2016",
 "gsl_boats": "Boats in Yellowknife Bay, June 2015",
 "gsl_across": "Houseboats on Great Slave Lake, February 2013",
 "houseboats_ice": "Houseboats frozen into Yellowknife Bay, March 2012",
 "late_april": "Yellowknife Bay, 28 April 2012",
 "yk_bay_march": "Yellowknife Bay, March 2023",
 "dawson_river": "Dawson City from the Yukon River, August 2009",
 "dawson_rivers": "Dawson City and the Yukon River from Midnight Dome, August 2005",
 "slaveview": "The Slave River, December 2006",
 "fortchip_south": "Fort Chipewyan winter road, Alberta, February 2020 (a different winter road)",
 "fortchip_junction": "Junction on the Fort Chipewyan winter road, Alberta, February 2020",
 "pad_road": "Fort Chipewyan winter road, Alberta, February 2020 (a different winter road)",
 "fs_liard": "Liard River ferry crossing at Fort Simpson, in fall 2011",
 "fs_mack": "The Mackenzie River from Fort Simpson, July 2010",
 "lethbridge_feb": "High Level Bridge, Lethbridge, Alberta, February 2013",
 "vancouver_coast": "Vancouver and the Coast Mountains, April 2014",
 "grouse_view": "West Vancouver from Grouse Mountain, April 2018",
 "norman_wells": "Norman Wells, NWT, from the air, September 2019",
 "smoke_nwt": "Smoke from Northwest Territories forest fires, July 2014",
 "iss_alberta": "Alberta from the International Space Station, December 2002",
 "truckpark": "Truck park at Lockhart Lake on an ice road, March 2013",
 "mack_hwy": "The Mackenzie Highway (NWT Highway 1), McNallie Creek",
 "dettah": "Great Slave Lake looking toward Yellowknife, June 2011",
 "sst9798": "Sea-surface temperature anomaly, 25 Dec 1997, during the 1997–98 El Niño (NASA/JPL graphic)",
}
ARTIST = {"dawson_rivers": "Derek Ramsey", "iss_alberta": "NASA", "fs_liard": "Fort Simpson Chamber of Commerce",
          "fs_mack": "Fort Simpson Chamber of Commerce", "dawson_river": "Arthur Chapman", "tulita_dvs": "dvs"}
os.makedirs(REPO + "/photos", exist_ok=True)
out = {}
for f in sorted(os.listdir(DL)):
    if not f.startswith("wm2_") or os.path.getsize(os.path.join(DL, f)) == 0: continue
    key = f[4:].rsplit(".", 1)[0]
    if key not in CAP: continue
    m = META[key]; art = ARTIST.get(key, m["artist"]).strip()
    lic = m["lic"] if m["lic"] != "Public domain" else "public domain"
    dst = REPO + "/photos/" + f
    if not os.path.exists(dst):
        from PIL import Image
        im = Image.open(os.path.join(DL, f)); im = im.convert("RGB")
        if im.width > 2400: im = im.resize((2400, round(im.height * 2400 / im.width)), Image.LANCZOS)
        dst = os.path.splitext(dst)[0] + ".jpg"; im.save(dst, quality=90)
    out[key] = dict(file=os.path.basename(os.path.splitext(dst)[0] + ".jpg"), credit=f"{CAP[key]} · {art}, {lic}" if lic != "public domain" else f"{CAP[key]} · {art} (public domain)",
                    title=m["title"], page=m["page"], licence=m["lic"], licence_url=m["lic_url"], artist=art)
json.dump(out, open(REPO + "/photos.json", "w"), indent=1, ensure_ascii=False)
print(len(out), "photos:", ", ".join(out))
