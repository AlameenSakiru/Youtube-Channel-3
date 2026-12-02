## Step 1 — What pays (real earnings, not advertiser bids)

**Source used:** AIR Media-Tech's YouTube Studio data from 300 monetized channels, covering 3,595 monetized channel-months from May 2025 to May 2026. The channels range from 10K to 50M subscribers across 13 niches. All figures are medians and come from Studio exports, not advertiser estimates. Pages last updated 1 Jul 2026 and 1 Oct 2026. Raw copies are in `research/sources/air-*.html|txt`, and the table is in `data/processed/step1_rpm_by_niche_AIR2026.csv`.

I searched for an independent second dataset with the same quality: Studio data, broken down by category, with sample sizes. I found none.
- vidIQ's 2026 niche research reports advertiser **CPM** and its own model estimates, not creator RPM.
- The many "RPM by niche" blogs either re-publish AIR's numbers or cite no sample.

So **this table rests on one vendor's sample of its own client channels.** Treat it as the best available evidence, not a census.

| Niche (AIR's categories) | Median RPM | Middle half (P25–P75) | Share of views that show an ad | Channels in sample | Small sample? |
|---|---|---|---|---|---|
| **Education & Science** | **$10.22** | $2.31 – $19.50 | 77% (highest) | ≥10 (exact count not published) | no |
| Transport | $5.69 | $3.17 – $9.81 | n/p | **7** | **yes (<10)** |
| Lifestyle | $2.98 | $1.77 – $5.24 | 61% | ≥10 | no |
| News & Politics | $2.60 | $1.79 – $3.62 | 53% | **3** | **yes** |
| Entertainment | $2.43 | $0.88 – $5.02 | 55% | 40 | no |
| Crafting & Handmade | $2.39 | $1.00 – $3.90 | n/p | ≥10 | no |
| Gadgets & Tech | $2.33 | $0.70 – $3.71 | 34% | ≥10 | no |
| Music | $2.28 | $1.35 – $4.16 | n/p | 45 | no |
| Food & Cooking | $2.25 | $1.50 – $3.11 | 54% | **6** | **yes** |
| Gaming | $2.05 | $0.70 – $3.62 | n/p | ≥10 | no |
| Business & Finance | $2.01 | $0.73 – $5.17 | n/p | **3** | **yes** |
| Health & Sport | $1.23 | $0.72 – $1.53 | 44% | ≥10 | no |
| Kids & Teens | $0.33 | $0.16 – $0.88 | 32% | ≥10 | no |
| *All 300 channels* | *$2.30* | | *53%* | *300* | |

"n/p" means not published.

**Other real-data findings from the same studies that matter for you:**
- **Audience country moves pay more than niche does.** AIR's advertiser CPM by country (3,000+ channels, June 2025): US $14.67, Australia $13.30, Canada $9.93, UK $8.91, against India $0.74. These are CPMs, not RPMs, but the ranking carries over. Small channels watched mostly from the US earned **$3.46 per 1,000 views** and about $106 a month, nearly 3x what small channels with other audiences earned (297-channel study below).
- **Shorts pay 3–14% of long-form RPM** (274 channels). US Shorts RPM is $0.33. Shorts watch time does **not** count toward the 4,000-hour threshold.
- **Length and ad slots:** mid-roll ads need 8+ minutes. Transport, at $5.69, beats higher-CPM niches mainly because its long videos carry 2.55 ads per monetized view. AIR's 18,080-channel length study puts the revenue sweet spot at **15–30 minutes** where the content can hold it.
- **First months after approval:** across 297 channels under 10K subscribers that grew without outside help, the median channel earned **$88 in its first full month and $32 in its sixth**. 71% earned less in month 6 than month 2, because most channels get approved off one breakout video and then fall back.
- **Channel size barely changes RPM:** channels with 10K–100K subscribers earned $2.14, and those with 100K–10M earned $2.04.

**Conclusion for Step 1:** long-form, educational or documentary-style content watched by US, Canadian, UK and Australian audiences is the best-paying combination. That's AIR's "Education & Science", at $10.22, plus long formats that carry several mid-rolls. Two caveats:
1. Education's spread is the widest of any niche ($2.31–$19.50). Landing near the median isn't guaranteed.
2. AIR doesn't say whether history and documentary channels sit in "Education & Science" or "Entertainment" ($2.43). A sensational-mystery style may get classified, and paid, more like Entertainment.

For planning I use a range of **$4–$10 RPM** for a well-made, US-heavy history or geography documentary channel. That range is my estimate, built from these medians, not a measured figure.

### The rule change that matters more than RPM right now
YouTube's own help page ([answer 12843009](https://support.google.com/youtube/answer/12843009), read 2 Dec 2026) says:
> "Starting Feb. 1, 2027, YPP entry thresholds for new creators are changing to **8,000 qualified watch hours** in the last 365 days, or 20M qualified Shorts views in the last 90 days, in addition to still needing 1k subscribers."

Today the bar is 1,000 subscribers plus 4,000 public long-form watch hours. **A new channel has about 60 days, until 31 Jan 2027, to qualify under the 4,000-hour rule.** After that it needs twice the watch time. The page doesn't say whether a channel that applied before February 1 but is still waiting for review keeps the old threshold. The overview page ([answer 72851](https://support.google.com/youtube/answer/72851)) says counts may drop below the bar while an application waits for review, which suggests applying as early as possible.

The lower fan-funding tier stays the same: 500 subscribers plus 3,000 hours, or 3M Shorts views in 90 days.
