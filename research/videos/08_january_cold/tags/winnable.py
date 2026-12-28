"""Where does YouTube already show small, new videos on its first page? Counts, for each search, how many of the first ten results are recent videos about Canadian weather from small channels with under 5,000 views."""
import json
from analyse import D, NEWS, about, row
def small(q): return [x for x in D[q]["videos"][:10] if about(x) and not NEWS.search(x["channel_name"] or "") and (x["age_days_lower"] if x["age_days_lower"] is not None else 999) <= 31 and (x["views"] or 0) < 5000]
def best(q): return max((x["views"] or 0 for x in D[q]["videos"][:10]), default=0)
if __name__ == "__main__":
    R = [(len(small(q)), row(q)) for q in D if D[q]["videos"]]
    print(f"{'search':34}typed | small new videos in the first ten | fits | typical of small channels | ours")
    for n, o in sorted(R, key=lambda x: (-bool(x[1]['ours']), -x[0], -x[1]["fit"])): print(f"{o['q']:34}{('#' + str(o['best'])) if o['typed'] else ' no':5} | {n:2} | {o['fit']:4.0%} | {o['indmed']:>8,} | {o['ours'] or ''}")
