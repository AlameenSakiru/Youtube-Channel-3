# Tag research: video 2, missing winter (18 Dec 2026)

## Paste into the YouTube Studio tag box (24 tags, 496 of 500 characters)

```
el nino canada, super el nino 2026, strongest el nino on record, el nino canada winter, el nino 2026 canada winter, canada warm winter 2026, el nino winter canada, super el nino canada, el nino 2026 2027, el nino weather canada, canada winter forecast 2026, el niño, super el nino, el nino 2026, el nino alberta, el nino arctic, warm winter canada, no snow canada, northwest territories, yellowknife, mackenzie valley winter road, winter road, ice road canada, fort simpson
```

496 counts the way YouTube does when it's strict: quotes around each multi-word tag, plus the commas. It stays under 500 either way.

## How much tags matter

YouTube Help says tags "play a minimal role in your video's discovery" except for words that are often misspelled. The title, thumbnail and description matter more. Of the 35 competitor videos we read, 3 use no tags at all. So the title (which already has "Strongest El Niño on Record", "Canada's North" and "1897") and the description do most of the work. These tags are a small extra.

## Method (all data in this folder)

1. **What people type:** YouTube autocomplete for Canada and the US: 62 seed phrases plus a–z expansions of 6 stems. That's 436 requests and 1,561 unique suggestions (`autocomplete.json`, relevant ones scored in `ac_relevant.json`). Score = sum over lists of (10 − position)/10.
2. **What ranks:** the YouTube search page (top ~20 videos) for 48 candidate phrases: views, upload age and whether each title is on topic (`serp.json`, `serp_summary.json`). "Recent" means uploaded in the last month.
3. **What competitors tag:** creator tags from the watch pages of the biggest on-topic results (`video_tags.json`).

**A bot check stopped step 3.** After 35 watch pages, YouTube started redirecting to its "unusual traffic" page. The script didn't recognise that redirect at first, so it tried about 20 more pages, which all failed. We then stopped and did not retry or work around it. The script now stops at the first such redirect. Steps 1 and 2 finished with no blocks.

## The key findings

1. **This is a live, crowded news topic.** For "el nino canada", 17 of the top 20 results were uploaded in the last month. Weather channels posted on it in the last few days (Sleetly Canada 1 day ago, Canada Weather Watch 14 hours ago, True Latitude, Jet Stream Canada), alongside Global News and CBC. The giants (StarTalk 5.6M, Ryan Hall 3.0M, Astrum 2.5M) own the broad phrases like "el nino explained" and "godzilla el nino", so we don't chase them.
2. **Nobody covers the North.** Of 91 El Niño videos from the last month in these results, none is about Canada's territories or winter roads. The few that say "Arctic" mean Arctic cold air reaching the south, and "Northwest" means the US Pacific Northwest. Low-competition phrases that match our angle exactly: "el nino arctic" (typical 4,700), "mackenzie valley winter road" (5,100), "el nino alberta" (3,700, but the 2nd most-typed El Niño phrase).
3. **"El Niño" spelling.** Six competitors tag both "el nino" and "el niño". This is the one case where YouTube says tags help, so we include the ñ spelling.

## Evidence for each chosen tag

AC = autocomplete score (0 = not typed). Recent = on-topic videos in the top 20 uploaded in the last month, and their median views.

| Tag | AC | Recent /20 | Recent median views | Why |
|---|---|---|---|---|
| el nino canada | 40.4 | 17/20 | 24,008 | Top typed phrase for this topic. 17 of the top 20 results are from the last month. |
| super el nino 2026 | 3.8 | 13/20 | 25,212 | What the coverage calls this event. 13 recent results. |
| strongest el nino on record | 3.5 | 6/20 | 9,644 | Our title phrase. Top completion for "strongest el nino on". |
| el nino canada winter | 4.4 | 15/20 | 30,010 | 15 recent results, typical 30,000 views. |
| el nino 2026 canada winter | 4.8 | 12/20 | 26,376 | Typed (best position 3). |
| canada warm winter 2026 | 0 | 16/20 | 44,333 | Not typed yet, but 16 of the top 20 are from the last month (typical 44,000 views). |
| el nino winter canada | 3.6 | 12/20 | 40,075 | 12 recent results, typical 40,000 views. |
| super el nino canada | 2.2 | 13/20 | 23,779 | 13 recent results. |
| el nino 2026 2027 | 2.0 | 14/20 | 21,894 | 14 recent results. Matches "fading through spring 2027". |
| el nino weather canada | 4.5 | 14/20 | 37,592 | Typed. 14 recent results, typical 38,000 views. |
| canada winter forecast 2026 | 5.2 | 14/20 | 75,634 | Strongest recent phrase (14 recent, typical 76,000). The video covers Environment Canada's winter outlook. |
| el niño | 0 | n/a | n/a | Spelling with ñ. 6 competitors tag it. YouTube says tags help most with spelling variants. |
| super el nino | 5.0 | 13/20 | 17,675 | Used by 6 competitors. |
| el nino 2026 | 3.9 | 13/20 | 10,924 | Used by 5 competitors. 13 recent results. |
| el nino alberta | 22.4 | 9/20 | 3,684 | 2nd most-typed El Niño phrase. Low competition (recent typical 3,700). The video has an Alberta section. |
| el nino arctic | 2.0 | 11/20 | 4,746 | 11 recent results, typical 4,700. Exactly our angle. |
| warm winter canada | 2.0 | 12/20 | 21,105 | 12 recent results. |
| no snow canada | 2.0 | 11/20 | 16,416 | 11 recent results. |
| northwest territories | 39.9 | 2/20 | 31,489 | Most-typed place name (score 39.9). |
| yellowknife | 19.5 | 5/20 | 16,203 | Typed (score 19.5). All 20 results are on topic. |
| mackenzie valley winter road | 0 | 9/20 | 5,089 | The road in the story. Low competition (9 recent, typical 5,100). |
| winter road | 14.6 | 1/20 | 1,224,820 | Typed (score 14.6). The official name for these roads. |
| ice road canada | 3.0 | 1/20 | 118,857 | Typed. Links to the ice road video. |
| fort simpson | 2.0 | 2/20 | 157 | The town with the record November. Tiny but exact. |

## Considered and left out

| Phrase | Why not |
|---|---|
| el nino explained, el nino and la nina, super el nino explained | Owned by giant explainer channels (medians 335,000–910,000). Our video isn't a general explainer. |
| godzilla el nino | The video only mentions the nickname to say it's not official. 4 recent results, median 575,000. |
| el nino western canada | Close duplicate. Cut to stay under 500 characters. |
| la nina 2027 | Mentioned in passing only. Tiny views (median 1,200). |
| canadian arctic, arctic warming, climate change arctic | Broad, and no or few recent results. Chapter 8 covers this only briefly. |
| tulita, norman wells, yellowknife weather, warmest november on record | Exact but tiny (median under 500). Kept "fort simpson" as the one exact town tag. |
| Cast names, other weather events (tornadoes, hurricanes) | Not in the video. YouTube's spam policy covers misleading tags. |
