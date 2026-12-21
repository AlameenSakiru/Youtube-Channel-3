"""Copy the downloaded Wikimedia Commons photos into the repo and write photos.json (file + on-screen credit + licence data)."""
import json, os
from PIL import Image
from lib import REPO, SP
DL = SP + "/photos_dl"
META = json.load(open(SP + "/photo_meta.json"))
CAP = {
 "peel_ferry": "The Peel River ferry, September 2019",
 "ferry_disembark": "Driving off a Dempster Highway ferry, September 2019",
 "mack_summer": "The Mackenzie River at Tsiigehtchic, July 2022",
 "mack_bluff": "The Mackenzie River, September 2019",
 "tombstone": "The Dempster Highway in Tombstone Territorial Park, Yukon, June 2010",
 "richardson": "The Dempster Highway and the Richardson Mountains, September 2019",
 "arctic_circle2": "The Arctic Circle on the Dempster Highway, August 2022",
 "eagle_plains": "Eagle Plains Hotel, Yukon, July 2022",
 "wright_pass": "The Dempster Highway beyond Wright Pass, NWT, August 2013",
 "richardsons2": "The Dempster Highway in the Richardson Mountains, July 2020",
 "south_inuvik": "The Dempster Highway south of Inuvik, June 2015",
 "inuvik_skyline": "Inuvik, June 2015",
 "inuvik_evening": "Downtown Inuvik, June 2015",
 "inuvik_houses": "Inuvik, September 2019",
 "utilidor": "Inuvik, February 2025",
 "mcph_gas": "Fort McPherson, February 2025",
 "mcph_road": "Fort McPherson, February 2025",
 "mcph_aerial": "Fort McPherson and the Peel River from the air, March 2006",
 "peel_ice": "The frozen Peel River near Fort McPherson, February 2025",
 "dehcho": "The Deh Cho Bridge, Fort Providence, June 2016",
 "dehcho_bank": "The Deh Cho Bridge over the Mackenzie River, August 2019",
 "dehcho_build": "The Deh Cho Bridge under construction, July 2011",
 "merv": "The Mackenzie River at Fort Providence, June 2016",
 "border_sign": "Distance sign at the Yukon–NWT border, Dempster Highway, June 2010",
 "blackstone": "The Dempster Highway in the Blackstone Range, Yukon, August 2019",
 "eagle_plateau": "The Dempster Highway on the Eagle Plateau, Yukon, September 2019",
 "louis_cardinal": "The M.V. Louis Cardinal on the Mackenzie River, July 2020",
 "mack_ferry": "The Mackenzie River ferry, 2019",
 "mack_ferry2": "The Mackenzie River ferry crossing, 2019",
 "tsiig_ferry": "The ferry at Tsiigehtchic, June 2010",
 "tuk_ocean": "The Arctic Ocean at Tuktoyaktuk, end of the highway, July 2022",
 "tuk_sunset": "The Arctic Ocean at Tuktoyaktuk, 2019",
 "tuk_town": "Tuktoyaktuk, 2019",
 "tuk_horizon": "Tundra near Tuktoyaktuk, 2019",
 "tuk_beach": "The frozen Arctic Ocean at Tuktoyaktuk, April 2008",
 "ith1": "The Inuvik–Tuktoyaktuk Highway, February 2025",
 "ith3": "The Inuvik–Tuktoyaktuk Highway, February 2025",
 "ith5": "The Inuvik–Tuktoyaktuk Highway, February 2025",
 "ith7": "The Inuvik–Tuktoyaktuk Highway, February 2025",
 "ith_hills": "The Inuvik–Tuktoyaktuk Highway north of Inuvik, February 2021",
}
ARTIST = {"dvs from Vermont, USA": "dvs", "OhanaUnitedTalk page": "OhanaUnited", "Adam Jones, Ph.D.": "Adam Jones", "Alan Sim from Cambridge Bay, Canada": "Alan Sim"}
os.makedirs(REPO + "/photos", exist_ok=True)
out = {}
# downloaded and checked but not used in the final cut (not copied into the repo)
UNUSED = ['blackstone', 'ferry_disembark', 'mcph_aerial', 'mcph_gas', 'mcph_road', 'merv', 'south_inuvik', 'tuk_beach', 'tuk_horizon', 'tuk_sunset']
for key, cap in CAP.items():
    if key in UNUSED: continue
    src = f"{DL}/{key}.jpg"
    if not os.path.exists(src): print("not downloaded:", key); continue
    m = META[key]; art = ARTIST.get(m["artist"].strip(), m["artist"].strip()); lic = m["lic"]
    dst = f"{REPO}/photos/wm3_{key}.jpg"
    if not os.path.exists(dst):
        im = Image.open(src).convert("RGB")
        if im.width > 2400: im = im.resize((2400, round(im.height * 2400 / im.width)), Image.LANCZOS)
        im.save(dst, quality=90)
    out[key] = dict(file=os.path.basename(dst), credit=f"{cap} · {art}, {lic}", title=m["title"], page=m["page"], licence=lic, licence_url=m["lic_url"], artist=art)
json.dump(out, open(REPO + "/photos.json", "w"), indent=1, ensure_ascii=False)
print(len(out), "photos:", ", ".join(out)); print(sum(os.path.getsize(f"{REPO}/photos/{v['file']}") for v in out.values()) // 1024, "kB")
