## Files in this repo

| Path | What it is |
|---|---|
| `REPORT.md` | This report |
| `data/processed/step1_rpm_by_niche_AIR2026.csv` | Step 1 RPM table with sample sizes and source URL |
| `data/processed/search_results.csv` | All 8,989 search-page rows (niche, keyword, page type, rank, title, channel, exact views, age, length) |
| `data/processed/channels.csv` | 1,117 measured channels (subs, total views, joined date, age estimates, video counts, median/max views) |
| `data/processed/videos.csv` | 26,180 videos (latest ≤30 long-form per channel: title, views, exact-flag, age, length, link) |
| `data/raw/search/*.json`, `data/raw/channels/*.json` | Raw parsed page data, one file per page or channel; request logs in `data/raw/*_log.txt` |
| `research/tables/` | Every step's output table (CSV + markdown) |
| `research/sources/` | Saved copies of the AIR studies, YouTube policy and YPP pages, and TechCrunch |
| `scripts/` | `search_scrape.py`, `channel_scrape.py` (collection), `build_tables.py`, `analyze.py`, `titles.py`, `format_lanes.py`, `options.py` (analysis), `name_check.py`, `idea_check.py`, `build_report.py` |

**Reproduce the analysis:** run `python3 scripts/build_tables.py && python3 scripts/analyze.py`, then `python3 scripts/titles.py <niches> <tag>`, then `python3 scripts/format_lanes.py && python3 scripts/options.py`, then `python3 scripts/build_report.py`.
