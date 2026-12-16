# Tag research: ice road video (16 Dec 2026)

## Paste into the YouTube Studio tag box (23 tags, 494 of 500 characters)

```
ice road truckers, tibbitt to contwoyto winter road, ice road truckers season 1, ice road truckers yellowknife, ice road truckers canada, yellowknife ice road, ice road canada, ice road closed, ice road 2027, winter road, diavik diamond mine, ekati diamond mine, gahcho kue mine, diamond mine canada, bathurst caribou, caribou migration, caribou herd, yellowknife, northwest territories, canadian arctic, how ice roads are built, ice road documentary, tibbett to contwoyto
```

## First: how much tags matter (YouTube's own words)

From YouTube Help, "Add tags to your YouTube videos" (support.google.com/youtube/answer/146402), read 16 Dec 2026:
- "Your video's title, thumbnail, and description are more important pieces of metadata for your video's discovery."
- "Tags can be useful if the content of your video is commonly misspelled. Otherwise, tags play a minimal role in your video's discovery."
- "Adding excessive tags to your video description is against our policies on spam, deceptive practices, and scams."

What we measured agrees. Of the 60 top-ranking videos whose tags we read, **11 use no tags at all**. They include the biggest video on this story: BuildWitt's "Inside the Arctic Diamond Mine That's Closing Forever", at **640,725 views** in about 6 months.

**So tags are a small lever.** The title and description already carry the key phrases (Ice Road Truckers, Tibbitt to Contwoyto Winter Road, Yellowknife, Diavik, Ekati, Bathurst caribou). That matters more than any tag.

## Method (all data in this folder)

1. **What people type:** YouTube autocomplete for Canada and the US, read through the public suggest endpoint. We used 45 seed phrases plus a–z expansions of 6 stems: 402 requests and 1,389 unique suggestions (`autocomplete.json`). We added a spelling and long-tail check: 22 phrases × 2 countries (`autocomplete_spelling.json`). The score is the sum of (10 − position)/10 over every list a suggestion appeared in. It's a relative popularity signal, **not a search volume**.
2. **What ranks:** the YouTube search page (top ~20 videos) for 48 candidate phrases: views, upload age, and whether each title is on our topic (`serp.json`, `serp_summary.json`).
3. **What competitors tag:** the creator tags from the watch pages of the 60 biggest on-topic results (`video_tags.json`).

We read pages one at a time with pauses between requests. There were no bot checks or blocks.

## The key findings

**1. The story already has proven demand.** Two other channels covered the same news recently:
| Video | Channel | Views | Age |
|---|---|---|---|
| The World's Longest Ice Road Won't Be Built This Winter — For the First Time Since 1982 | Machines at the Edge | 247,414 | ~1 month |
| The Road From Ice Road Truckers Won't Be Built This Winter. The Diamond Mines Are Closing | WashoutLine | 118,774 | ~3 weeks |

The WashoutLine video ranks **#1** for "ice road closed" and "ice road 2027", and in the top 7 for "ice road canada", "ice road truckers canada" and "ice road yellowknife". Both videos focus on engineering and the mines. **Neither is about the caribou**, so our angle is different.

**2. Bare "ice road" is crowded by a movie.** The autocomplete for "ice road" is full of the Liam Neeson film (*The Ice Road*, "ice road vengeance", "ice road jason statham", "ice road hindi"). Only 10 of the top 20 results for "ice road" are on our topic. We kept the longer, specific phrases instead.

**3. Many "ice road truckers" searches are about the cast.** Examples are "lisa kelly", "where are they now", "todd" and "darrell ward". Competitors tag these names. **We don't**, because the video doesn't cover them, and YouTube's spam policy covers misleading metadata.

**4. The caribou side is a small niche.** "bathurst caribou" isn't in autocomplete. All 20 of its top results are on topic, with a median of only 392 views. It's cheap to include and matches our unique angle. "caribou migration" (score 3.9) and "caribou herd" (3.1) are the caribou phrases people actually type.

**5. Misspellings: the one case where YouTube says tags help.** CBC News North titled a video "Tibbett to Contwoyto" (misspelt). Autocomplete for "tibbett" doesn't lead to the road, so this is a guess at best. It's one cheap tag. "yellow knife" is auto-corrected by YouTube, so it isn't needed.

## Evidence for each chosen tag

AC = autocomplete score. Median views and on-topic counts are for the top ~20 search results.

| Tag | AC | Median views, top 20 | On topic /20 | Why |
|---|---|---|---|---|
| ice road truckers | 6.2 | 245,940 | 14 | The most-used tag on competitor videos (16 of 36). This is the show's season-1 road. |
| tibbitt to contwoyto winter road | 4.0 | 8,740 | 12 | Exact road name. Low competition. Both competitors use it. |
| ice road truckers season 1 | 7.7 | 305,509 | 13 | The video explains that season 1 was filmed here. |
| ice road truckers yellowknife | 4.7 | 168,469 | 17 | Exact match. |
| ice road truckers canada | 5.7 | 336,039 | 16 | Exact match. |
| yellowknife ice road | 4.6 | n/a | n/a | People type it (best position #1). |
| ice road canada | 6.7 | 385,683 | 17 | Strong typed phrase. |
| ice road closed | 0 | 52,742 | 13 | Not typed yet, but the competitor ranks #1 with it. Matches our title. |
| ice road 2027 | 0 | 281,762 | 15 | Same as above. |
| winter road | 14.9 | 361,747 | 13 | Very commonly typed. Mixed with songs and cycling, but it's the official name. |
| diavik diamond mine | 4.0 | 17,975 | 16 | 5 results about the closure. |
| ekati diamond mine | 2.0 | 5,073 | 19 | In the story. |
| gahcho kue mine | n/a | n/a | n/a | The autocomplete form of the name. |
| diamond mine canada | 2.8 | 31,319 | 17 | Typed. 5 closure stories rank here. |
| bathurst caribou | 0 | 392 | 20 | Our unique angle. Tiny but fully on topic. |
| caribou migration | 3.9 | 28,198 | 17 | Typed. Only 1 top result from the last year. |
| caribou herd | 3.1 | 71,147 | 18 | Typed. |
| yellowknife | 17.8 | 26,157 | 20 | The most-typed place name. |
| northwest territories | 2.0 | 65,480 | 17 | Place. |
| canadian arctic | 2.0 | 209,984 | 19 | Broad, on topic. |
| how ice roads are built | 2.0 | 114,879 | 14 | Chapter 2 of the video. |
| ice road documentary | 4.3 | 312,993 | 14 | Format match. |
| tibbett to contwoyto | n/a | n/a | n/a | Misspelling (CBC used it). |

## Considered and left out

| Phrase | Why not |
|---|---|
| ice road (alone) | Movie-dominated; "ice road canada" and similar cover it better. |
| Cast names (lisa kelly, hugh rowland, todd dewey, darrell ward, ...) | Not in the video, so it would be misleading metadata. |
| ice road truckers full episodes / history channel | Misleading. We're not the show. |
| most dangerous road | 0 of 17 top results on topic. |
| ice roads in canada | Duplicate of "ice road canada". Cut to fit the 500-character box. |
| barren ground caribou | Low demand (median 5,980). Cut for space. |
| true west canada | Nobody searches the channel name yet. Cut for space. |

## Limits

- **No search volumes.** Autocomplete shows that people type a phrase and gives a rough rank, not how many people. Google Trends was not used.
- **One snapshot.** The search results are from one session on 16 Dec 2026 and are personalised and location-dependent.
- **No measured effect for tags.** We can't measure how much any tag changes ranking. YouTube says the effect is minimal.
