"""Shared setup: reuses the map and drawing library of the January outlook video, with this video's own working folder."""
import sys, os, json
OLD = "/home/user/Youtube-Channel-3/research/videos/07_january_outlook/video/build"
if OLD not in sys.path: sys.path.append(OLD)      # this folder first, the old library second
from lib import *                      # fonts, colours, W, H, FPS, ASSETS (base maps)
import maps as MP
SP5 = "/tmp/claude-0/s/796822948610/scratchpad/vid5"; A5 = SP5 + "/assets"; VID = "/home/user/Youtube-Channel-3/research/videos/08_january_cold/video"; DATA5 = "/home/user/Youtube-Channel-3/research/videos/08_january_cold/data"
RUN = open(SP5 + "/run.txt").read().strip() if os.path.exists(SP5 + "/run.txt") else "20261227"
CITY = {"Halifax": (44.88, -63.51), "St. John's": (47.62, -52.74), "Vancouver": (49.19, -123.18), "Toronto": (43.68, -79.63), "Yellowknife": (62.46, -114.44), "Montreal": (45.47, -73.74), "Ottawa": (45.32, -75.67), "Winnipeg": (49.92, -97.23), "Whitehorse": (60.71, -135.07), "Edmonton": (53.31, -113.58), "Calgary": (51.11, -114.02), "Regina": (50.43, -104.67), "Saskatoon": (52.17, -106.70)}
LADDER = list(CITY)                    # from the lowest odds to the highest, as spoken
NICE = {"Montreal": "Montréal", "St. John's": "St. John’s"}
SPOKEN = {"Halifax": "0", "St. John's": "0", "Vancouver": "1 in 30", "Toronto": "1 in 15", "Yellowknife": "1 in 15", "Montreal": "1 in 10", "Ottawa": "1 in 8", "Winnipeg": "1 in 6", "Whitehorse": "1 in 4", "Edmonton": "1 in 3", "Calgary": "over 1 in 3", "Regina": "1 in 2", "Saskatoon": "1 in 2"}
HOT, ICE, ICE2, YEL = "#EE6A24", "#3FA0F0", "#C9ECFF", "#FFDD33"      # the thumbnail's colours: warm orange, icy blue, yellow
