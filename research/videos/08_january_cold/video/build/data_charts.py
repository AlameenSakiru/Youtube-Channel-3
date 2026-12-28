"""Numbers for the charts, straight from the forecast files. Writes assets/charts.json."""
import datetime as dt, statistics as st
from base import *
D = dt.date; WX = "/tmp/claude-0/s/796822948610/scratchpad/wxnow/data"; J1 = D(2027, 1, 1); sys.path.insert(0, "/home/user/Youtube-Channel-3/research/videos/07_january_outlook/data")
from past_winters import DATA
def load(r): f = f"{WX}/full/t2m_{r}.json"; return json.load(open(f if os.path.exists(f) else f"{WX}/t2m_{r}.json"))
def weeks(R, c, i, days): v = [R[f"{c}|{d}"][i] for d in days]; return [st.mean(v[k:k + 7]) for k in range(len(v) - 6)]
out = {"run": RUN}; B = load(RUN); JD = [J1 + dt.timedelta(k) for k in range(30)]; N = lambda c, d: DATA[c][1][min(d.timetuple().tm_yday, 365)]
out["cold"] = {c: sum(min(weeks(B, c, i, JD)) <= -5 for i in range(31)) for c in CITY}
# how the odds moved: same window (to 25 January, the last day every forecast reaches)
runs = [r for r in ("20261222", "20261223", "20261224", "20261225", "20261226", RUN) if os.path.exists(f"{WX}/full/t2m_{r}.json") or os.path.exists(f"{WX}/t2m_{r}.json")]; W = [J1 + dt.timedelta(k) for k in range(25)]
out["moves"] = {c: [sum(min(weeks(load(r), c, i, W)) <= -5 for i in range(31)) for r in runs] for c in ("Saskatoon", "Regina", "Calgary", "Whitehorse", "Winnipeg", "Ottawa", "Toronto")}; out["move_runs"] = runs
ny = [D(2026, 12, 28) + dt.timedelta(k) for k in range(7)]; out["ny"] = {c: round(st.median(st.mean(B[f"{c}|{d}"][i] for d in ny) for i in range(31)), 1) for c in CITY}; out["ny_abs"] = {c: (round(st.median(st.mean(B[f"{c}|{d}"][i] + N(c, d) for d in ny) for i in range(31)), 1), round(st.mean(N(c, d) for d in ny), 1)) for c in CITY}
days = sorted(D.fromisoformat(k.split("|")[1]) for k in B if k.startswith("Saskatoon|")); days = [d for d in days if d <= D(2027, 1, 30)]
out["plume"] = {c: {"days": [d.isoformat() for d in days], "lines": [[round(B[f"{c}|{d}"][i] + N(c, d), 2) for d in days] for i in range(31)], "normal": [round(N(c, d), 2) for d in days]} for c in ("Saskatoon", "Vancouver", "Toronto")}
P4 = ("Calgary", "Edmonton", "Saskatoon", "Regina"); first = lambda cs, lim: sorted(min(k + 1 for c in cs for k, m in enumerate(weeks(B, c, i, JD)) if m <= lim) for i in range(31) if any(min(weeks(B, c, i, JD)) <= lim for c in cs)); out["start_prairies"] = first(P4, -5); out["start_east"] = first(("Toronto", "Ottawa", "Montreal"), -5); out["brutal"] = first(P4 + ("Winnipeg",), -10)
json.dump(out, open(A5 + "/charts.json", "w")); print({k: v for k, v in out.items() if k != "plume"})
