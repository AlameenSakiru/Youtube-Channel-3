"""Build geo.json: the route, the rivers and the reference roads used by the maps.
Sources: Natural Earth 1:10m roads and rivers (public domain; downloaded from github.com/nvkelso/natural-earth-vector)
and the GNWT DriveNWT road map feed saved in ../../sources/drivenwt-2026-12-21-jsondata.json.
usage: python3 -I make_geo.py <folder with the Natural Earth shapefiles>"""
import json, sys, os, math, shapefile
HERE = os.path.dirname(os.path.abspath(__file__))
NE = sys.argv[1]
SRC = HERE + "/../../sources/drivenwt-2026-12-21-jsondata.json"

def dec(s):
    out = []; i = 0; lat = lng = 0
    while i < len(s):
        for k in range(2):
            sh = res = 0
            while True:
                b = ord(s[i]) - 63; i += 1; res |= (b & 0x1f) << sh; sh += 5
                if b < 0x20: break
            dv = ~(res >> 1) if res & 1 else res >> 1
            if k == 0: lat += dv
            else: lng += dv
        out.append((round(lat / 1e5, 5), round(lng / 1e5, 5)))
    return out
d = json.load(open(SRC)); pts = dec(d["CoordsEncoded"])
dn = {}; pos = 0
for iss in d["Issues"]:
    for g in iss["Geometry"]:
        n = g["NumPoints"]; name = g["MarkerInfo"]["LocationName"]
        dn.setdefault(name.split(" (")[0], []).append(pts[pos:pos + n]); pos += n
def one(prefix):
    k = [x for x in dn if x.startswith(prefix)]
    assert len(k) == 1, (prefix, k); return dn[k[0]][0]
def km(a, b):
    la = math.radians((a[0] + b[0]) / 2)
    return math.hypot((a[0] - b[0]) * 111.2, (a[1] - b[1]) * 111.2 * math.cos(la))
def length(p): return sum(km(a, b) for a, b in zip(p, p[1:]))
def orient(p, start):   # make the line begin nearest `start`
    return p if km(p[0], start) <= km(p[-1], start) else p[::-1]

geo = {"_sources": {"natural_earth": "Natural Earth 1:10m roads / rivers, public domain (naturalearthdata.com)",
                    "drivenwt": "GNWT DriveNWT road map feed, read 21 Dec 2026 05:41 UTC"}}
BORDER = (67.05, -136.20)
h8 = [orient(one("Highway 8: Yukon/NWT Border - Peel River"), BORDER)]
h8.append(orient(one("Highway 8: Peel River - Fort McPherson"), h8[-1][-1]))
h8.append(orient(one("Highway 8: Fort McPherson - Tsiigehtchic/Ferry"), h8[-1][-1]))
h8.append(orient(one("Highway 8: Tsiigehtchic/Ferry - Inuvik Airport"), h8[-1][-1]))
h8.append(orient(one("Highway 8: Inuvik Airport - Inuvik"), h8[-1][-1]))
for seg in h8: print("hwy8 seg", len(seg), seg[0], seg[-1], round(length(seg), 1), "km")
geo["hwy8_segments"] = h8
geo["hwy10"] = orient(one("Highway 10: Inuvik - Tuktoyaktuk"), (68.36, -133.72))
print("hwy10", len(geo["hwy10"]), geo["hwy10"][0], geo["hwy10"][-1], round(length(geo["hwy10"]), 1), "km")
geo["points"] = {k: dn[k][0][0] for k in ("Peel River Crossing", "Mackenzie River Ice Crossing", "Fort McPherson", "Tsiigehtchic",
                                           "Tsiigehtchic Main Ice Crossing", "Tsiigehtchic Temporary Ice Crossing")}
print(geo["points"])

def read(name, box):
    r = shapefile.Reader(f"{NE}/{name}", encoding="latin1"); f = [x[0] for x in r.fields[1:]]
    for i, sh in enumerate(r.iterShapes()):
        if not sh.points: continue
        bb = sh.bbox
        if bb[2] < box[0] or bb[0] > box[2] or bb[3] < box[1] or bb[1] > box[3]: continue
        rec = dict(zip(f, r.record(i))); parts = list(sh.parts) + [len(sh.points)]
        for a, b in zip(parts, parts[1:]): yield rec, [(round(y, 5), round(x, 5)) for x, y in sh.points[a:b]]
# Dempster Highway in the Yukon (Yukon Highway 5)
y5 = [p for rec, p in read("ne_10m_roads_north_america", (-141, 63.5, -135, 67.5)) if rec["number"] == "5" and rec["state"] == "Yukon"]
assert len(y5) == 1; geo["yukon5"] = orient(y5[0], (63.99, -138.75))
print("yukon5", len(geo["yukon5"]), geo["yukon5"][0], geo["yukon5"][-1], round(length(geo["yukon5"]), 1), "km")
# rivers
riv = {}
for name in ("ne_10m_rivers_lake_centerlines", "ne_10m_rivers_north_america"):
    for rec, p in read(name, (-142, 60, -110, 70.5)):
        n = rec.get("name") or ""
        if n in ("Peel", "Mackenzie", "Arctic Red", "Yukon", "Klondike", "Ogilvie", "Blackstone", "Eagle", "Porcupine", "Liard", "Slave"):
            riv.setdefault(n, []).append(p)
geo["rivers"] = riv; print({k: (len(v), sum(len(x) for x in v)) for k, v in riv.items()})
# reference roads for the wide maps (Natural Earth 1:10m world roads: Klondike, Alaska and Mackenzie highways etc.)
ref = []
for rec, p in read("ne_10m_roads", (-142, 48, -108, 70)):
    if rec["type"] in ("Major Highway", "Secondary Highway", "Beltway", "Bypass") and rec["sov_a3"] in ("CAN", "USA", "US1") and len(p) > 1:
        if max(x[0] for x in p) < 48.5: continue
        ref.append({"name": str(rec["name"] or ""), "type": rec["type"], "pts": p[::2] if len(p) > 40 else p})
geo["ref_roads"] = ref; print("ref roads", len(ref))
json.dump(geo, open(HERE + "/geo.json", "w"), separators=(",", ":"))
print("geo.json", os.path.getsize(HERE + "/geo.json") // 1024, "kB")
