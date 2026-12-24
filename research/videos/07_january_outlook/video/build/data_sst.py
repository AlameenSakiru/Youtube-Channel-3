# NOAA OISST v2.1 daily sea-surface temperature anomaly (US government, public domain), one file a week, 1 June to 21 December 2026
import datetime as dt,os,urllib.request,concurrent.futures as cf
UA='DocumentaryResearch/1.0 (one-off data lookup for a documentary; polite, low volume)'; B='https://noaa-cdr-sea-surface-temp-optimum-interpolation-pds.s3.amazonaws.com/data/v2.1/avhrr/'
D=[dt.date(2026,12,21)-dt.timedelta(7*k) for k in range(30)][::-1]
def g(d):
    f=f'sst/{d:%Y%m%d}.nc'
    if os.path.exists(f) and os.path.getsize(f)>1e6: return d,'have'
    for suf in ('','_preliminary'):
        try:
            b=urllib.request.urlopen(urllib.request.Request(f'{B}{d:%Y%m}/oisst-avhrr-v02r01.{d:%Y%m%d}{suf}.nc',headers={'User-Agent':UA}),timeout=40).read(); open(f,'wb').write(b); return d,len(b)
        except Exception as e: err=e
    return d,str(err)
with cf.ThreadPoolExecutor(4) as ex:
    r=list(ex.map(g,D)); print(len(r),[f'{d}:{v}' for d,v in r if isinstance(v,str) and v!='have'],r[-1])
