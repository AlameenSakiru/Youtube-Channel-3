## Step 2 — The channel sample

**How YouTube was read.** No YouTube Data API key was available, so I read the **public pages** your brief allows: search result pages, channel `/videos` tabs and channel `/about` pages. Their data is embedded in each page as `ytInitialData`.
- About 3,200 page requests over roughly 75 minutes, with randomized 1.2–3.6 second pauses.
- One or two polite workers at a time.
- YouTube never showed a bot check or rate-limit page.
- One attempt to call YouTube's internal API was blocked by my safety tooling and **not** retried. Everything below comes from ordinary public pages.

| What | Count |
|---|---|
| Niche keywords | **150** (30 niches × 5 keywords; full list in `scripts/keywords.py`) |
| Search/topic pages read | **450** (each keyword × 3 views: *most viewed, past year*; *most viewed, past month*; *relevance, past month*) |
| Search result rows saved | 8,989 (6,860 unique videos, **4,335 unique channels seen**) |
| Channels measured in depth | **1,117** (header + latest 30 long-form videos + About page) |
| Videos recorded (views, age, length, title) | **26,180** |
| Excluded from analysis | 25 (non-English, kids/cartoon, or no long videos) → **1,092 channels analysed** |

**What was recorded per channel** (`data/processed/channels.csv`):
- name, link and handle
- subscribers (YouTube's rounded figure)
- total video count (including Shorts)
- **exact total channel views and exact "Joined" date** from the About page
- country, when shown

For each of the latest 30 long-form videos (`data/processed/videos.csv`): title, views, upload age, length.

**Accuracy notes**
- **Views:** search pages give exact counts. Channel pages round to 3 significant figures (e.g. "2.3K"), so a 2,300 can really be 2,250–2,349. 2,178 videos have exact counts (`views_exact=True`).
- **Upload ages** come from YouTube's floored labels ("3mo ago" means 3.0–3.99 months). I use the midpoint, so ages are **estimates**.
- **Channel age** is estimated two ways: (a) the oldest listed long video, which equals the first long upload when the channel has fewer than 30 long videos; (b) the exact *Joined* date. A channel counts as "new" if (a) is about 3 months or less, or it joined in the last 92 days. Old accounts with a recent first upload are flagged `repurposed_account`.
- **Shorts** don't appear on the `/videos` tab. That's fine here, because Shorts watch time doesn't count toward the 4,000 hours.
- **Raw data** is saved per page and per channel in `data/raw/search/*.json` and `data/raw/channels/*.json`, with request logs in `data/raw/*_log.txt`.

---
