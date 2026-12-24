"""NOAA's own list, by rule: winters whose Oceanic Nino Index (ONI) peaked at 1.5 or more, NOAA's line for a strong El Nino. Winter 1998 means 1997-98."""
import re,os
_f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','sources','cpc-oni-ascii.txt'); _b={}
for l in open(_f):
    if re.match(r'\s*[A-Z]{3}\s+\d{4}',l):
        r=l.split(); y=int(r[1]); w=y if r[0] in('DJF','JFM','FMA','MAM','AMJ','MJJ') else y+1; _b[w]=max(_b.get(w,-9),float(r[-1]))
PEAK=_b; EL=[w for w in sorted(_b) if _b[w]>=1.5 and w<2027]
