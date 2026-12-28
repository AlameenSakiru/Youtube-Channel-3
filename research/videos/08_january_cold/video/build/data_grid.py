"""Forecast maps: 2 m temperature of all 31 GEFS runs on a 0.5 degree grid over Canada (NOAA, public domain). data_grid.py RUNDATE FIRSTDAY LASTDAY
Daily value = mean of the 12 and 00 UTC fields, the same as the city numbers. Output: SP/grid/raw_RUNDATE.npz, array [run, day, lat, lon] in deg C."""
import sys, time, urllib.request, datetime as dt, numpy as np
from concurrent.futures import ThreadPoolExecutor
import eccodes as ec
SP = "/tmp/claude-0/s/796822948610/scratchpad/vid5"; UA = "DocumentaryResearch/1.0 (one-off data lookup for a documentary; polite, low volume)"
RUN, A, B = sys.argv[1], dt.date.fromisoformat(sys.argv[2]), dt.date.fromisoformat(sys.argv[3])
J0, J1, I0, I1 = 10, 105, 420, 648      # lat 85..38 N, lon 210..324 E on the 0.5 degree grid
def get(u, rg=None):
    for a in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA, **({"Range": rg} if rg else {})}), timeout=25).read()
        except Exception as e: err = e; time.sleep(.5 * (a + 1))
    raise err
def fld(m, h):
    b = f"https://noaa-gefs-pds.s3.amazonaws.com/gefs.{RUN}/00/atmos/pgrb2ap5/{m}.t00z.pgrb2a.0p50.f{h:03d}"
    L = get(b + ".idx").decode().split("\n"); i = next(k for k, l in enumerate(L) if ":TMP:2 m above ground:" in l); a = int(L[i].split(":")[1]); e = int(L[i + 1].split(":")[1]) - 1
    g = ec.codes_new_from_message(get(b, f"bytes={a}-{e}")); v = ec.codes_get_values(g).reshape(361, 720)[J0:J1, I0:I1].astype(np.float32) - 273.15; ec.codes_release(g); return v
t0 = time.time(); r0 = dt.datetime.strptime(RUN, "%Y%m%d"); days = [A + dt.timedelta(k) for k in range((B - A).days + 1)]; M = ["gec00"] + [f"gep{i:02d}" for i in range(1, 31)]
hrs = lambda d: [int((dt.datetime(d.year, d.month, d.day, 12) - r0).total_seconds() // 3600) + q for q in (0, 12)]
T = np.full((31, len(days), 2, J1 - J0, I1 - I0), np.nan, np.float32); J = [(i, k, q, m, h) for i, m in enumerate(M) for k, d in enumerate(days) for q, h in enumerate(hrs(d))]
def one(j):
    i, k, q, m, h = j
    try: T[i, k, q] = fld(m, h); return 1
    except Exception as e: return 0
with ThreadPoolExecutor(24) as ex: n = sum(ex.map(one, J))
np.savez(f"{SP}/grid/raw_{RUN}.npz", t=T.astype(np.float16), lat=90 - .5 * np.arange(J0, J1), lon=.5 * np.arange(I0, I1), start=A.isoformat()); print(RUN, n, "of", len(J), "fields,", round(time.time() - t0), "s, missing", int(np.isnan(T).sum()))
