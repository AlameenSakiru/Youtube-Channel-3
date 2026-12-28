# True West Canada — channel setup

> **Changed on 28 December 2026:** the channel is now about winter across Canada, so the banner, watermark, description and keywords below are out of date. Use `CHANNEL_PAGE_2026-12-28.md` and `branding/2026-12-28/`.

**Niche:** the real stories behind Western Canada's towns, mountains and prairies. Each video covers one specific place in Alberta, British Columbia, Saskatchewan, Manitoba or the Yukon, and occasionally elsewhere in Canada.

**Format:** 20–30 minute documentaries, AI narration from our own researched scripts, archive photos, maps and free stock footage.

**Schedule:** one video every 2–3 days.

The evidence behind this choice is in `../REPORT.md` and in the re-checks of 5, 11 and 13 Dec 2026:
- `research/tables/recheck_canada_vs_us_2026-12-13.csv`
- `research/tables/subniche_growth_2026-12-13.csv`

**Deadline:** reach 1,000 subscribers and 4,000 public watch hours and apply **before 31 Jan 2027**. From 1 Feb 2027 new channels need 8,000 hours.

---

## 1. Name and handle (checked 13 Dec 2026)

| | Choice | Check |
|---|---|---|
| **Channel name** | **True West Canada** | No channel with this exact name in YouTube's channel search |
| **Handle** | **@TrueWestCanada** | `youtube.com/@TrueWestCanada` returned "not found" |
| Backup name | Muskeg and Mountain (@MuskegAndMountain) | No exact or close match; handle returned "not found" |

A "not found" page means no channel uses that handle right now. YouTube can still hold some handles back, so confirm it when you claim it.

**Names to avoid:**
- "Forgotten…", "Lost West…", "…Files", "…Atlas", "Hidden…", "…Hometowns" are taken or overused by competitors.
- "Prairie to Pacific": its @handle is already taken.

---

## 2. Branding files (ready to upload, in `channel/branding/`)

| File | Use | YouTube spec |
|---|---|---|
| `profile_800x800.png` | Profile picture | ≥98×98, PNG/JPG, ≤4 MB, shown as a circle |
| `banner_2560x1440.png` | Banner | 2560×1440 recommended (min 2048×1152), ≤6 MB. All text is inside the 1546×423 area that shows on every device |
| `banner_safe_area_preview.png` | Preview only, **don't upload** | The red box shows the area visible on phones |
| `watermark_150x150.png` | Video watermark (acts as a subscribe button) | 150×150, ≤1 MB |
| `thumbnail_overlay_1280x720.png` | Thumbnail frame with a transparent photo area | Put a photo of the place underneath and edit the two text lines (the editable source is `src/make_html.py`) |
| `thumbnail_example_1280x720.png` | Shows the finished look | 1280×720, ≤2 MB |

**Colours:** night `#0F1C2E`, deep `#16283F`, glacier teal `#6EC3C9`, prairie gold `#E7A93A`, snow `#F3EFE6`.
**Font:** Inter Display Black for titles, Inter Medium for text. Free from Google Fonts.

---

## 3. Create the channel: step by step

1. **Use a dedicated Google account** for the channel, and **turn on 2-Step Verification** (myaccount.google.com → Security). The Partner Program requires it.
2. **Create the channel.** On youtube.com: profile picture → *Create a channel* → name **True West Canada**, handle **@TrueWestCanada**.
   - To let someone else help manage it later, create it as a Brand Account. *Settings → Add or manage your channels → Create a channel.*
3. **Verify your phone at youtube.com/verify.** This unlocks **videos longer than 15 minutes** (ours are 20–30) and **custom thumbnails**. Do this before the first upload.
4. **Get "advanced features" early.** The Partner Program requires them. In *Studio → Settings → Channel → Feature eligibility*, choose ID or video verification. Without it, YouTube may wait until the channel has some history, which could hold up your application in January.
5. **Branding:** *Studio → Customization → Profile.* Upload:
   - the picture (`profile_800x800.png`)
   - the banner (`banner_2560x1440.png`)
   - the watermark (`watermark_150x150.png`, display "End of video" or "Entire video")
6. **About text:** paste the description from section 4. Add a contact email: make a separate address, e.g. `truewestcanada.contact@…`.
7. **Settings → Channel → Basic info:**
   - **Country of residence:** your real country. It must match your payment and tax details later.
   - **Keywords:** from section 4.
8. **Settings → Channel → Advanced settings:** Audience = **"No, set this channel as not made for kids"**.
9. **Settings → Upload defaults:**
   - Visibility: Private (then schedule each video)
   - Category: **Education**
   - Video language: **English**
   - License: Standard YouTube License
   - Comments: *Hold potentially inappropriate comments for review*
   - Description: paste the template from section 5
   - Tags: from section 4
10. **Create the playlists in section 6** before the first upload, so every video goes into one.
11. **Turn on eligibility alerts:** *Studio → Earn → Get notified*. YouTube emails you when you reach 1,000 subscribers and 4,000 hours. **Apply that day** (accept the terms and link AdSense for YouTube).

---

## 4. About text, keywords and tags

**About (paste as is, ~800 characters):**

> True West Canada tells the real stories behind Western Canada's towns, mountains and prairies — from Alberta's badlands and British Columbia's mountain passes to the Saskatchewan prairie and the Yukon.
>
> Every documentary takes one place and answers one question: Why is it here? What happened? What is still there today? Each story is researched from archives, government records, maps and newspapers, and the sources are listed in every video description.
>
> New documentary every 2–3 days. Subscribe to explore Western Canada one place at a time.
>
> Narration is AI-generated from our own researched scripts. Archival images are used under public-domain or open licences, with credits in each description.

**Channel keywords:** `Western Canada` `Canada history` `Alberta history` `British Columbia history` `Saskatchewan history` `Yukon history` `Canadian geography` `Canadian towns` `Canada documentary` `Canadian Rockies` `Canadian prairies` `small town Canada`

**Default video tags** (add 3–5 specific ones per video, e.g. the town, the province, the subject): `Western Canada, Canada documentary, Canadian history, Canadian geography, Alberta, British Columbia`

---

## 5. Description template (upload default)

```
[PLACE, PROVINCE]: [one or two sentences on the story and the true hook].

In this documentary: [3 bullet-style lines on what the viewer learns].

Chapters
0:00 [Cold open / the question]
1:10 [Chapter]
...

Sources
- [Archive / book / government report, with link]
- [Newspaper article, with date]
- [Map or dataset]

Images and footage
- [Library and Archives Canada, item number] (public domain / licence)
- [Natural Resources Canada, Open Government Licence – Canada]
- [Pexels / Pixabay clip credits where used]

Narration: AI voice reading an original script researched and written for True West Canada.

More Western Canada stories: [playlist link]
#WesternCanada #[Province] #CanadianHistory
```

**AI disclosure:** when you upload, YouTube asks about "altered or synthetic content". Answer:
- **No** for AI narration of your own script over real photos, maps and stock footage.
- **Yes** if a video contains realistic AI-generated images or video of real places or events. Better still, avoid those altogether.

---

## 6. Playlists (series)

1. **Alberta Stories**
2. **British Columbia Stories**
3. **Saskatchewan & Manitoba Stories**
4. **The North — Yukon, NWT & Nunavut**
5. **Railways Through the Rockies**
6. **Canada's Strange Geography** (craters, icefields, badlands, salt lakes)

Every video goes into its province playlist plus at most one theme playlist. Point each video's end screen to the next video in the same playlist.

---

## 7. The first 10 videos (demand checked on YouTube, 13 Dec 2026)

- **Demand** is the views of the top existing long videos on the topic.
- **Competition** is the strong uploads (tens of thousands of views) from the last year.
- Raw data is in `data/processed/idea_check_canada_2026-12-13*.json`.
- **The facts in the titles come from my background knowledge. Verify every one against primary sources while scripting; that research is what keeps the channel "authentic" under YouTube's rules.**

| # | Publish | Working title (place first, one true hook) | Demand | Competition | Verify while scripting |
|---|---|---|---|---|---|
| 1 | Tue 15 Dec | *Rogers Pass: The Mountain Canada's Railway Had to Tunnel Under Twice* | top-10 median 27,368; best 226,274 | none strong in past year | Connaught Tunnel (1916, ~8 km) and Mount Macdonald Tunnel (1988, ~14.7 km): dates and lengths |
| 2 | Thu 17 Dec | *Haida Gwaii: Why These Remote B.C. Islands Are Called the Galápagos of the North* | median 21,155; best 1,028,512 | 42,537 (5 months ago) | Endemic subspecies, the glacial-refugium idea; treat Haida history respectfully, using Haida Nation and Parks Canada sources |
| 3 | Sat 19 Dec | *Bella Coola, B.C.: The Town That Built Its Own Highway When the Government Said No* | median 7,068; best 47,666 | **no uploads in past year** | 1953 "Freedom Road", the locals and bulldozers involved, the 18% grade on "The Hill" |
| 4 | Tue 22 Dec | *Dawson City, Yukon: The Gold Rush Town Slowly Sinking Into Thawing Permafrost* | median 14,352; best 695,420 | 33,649 (5 months ago) | Klondike dates, population then and now, permafrost damage to heritage buildings |
| 5 | Thu 24 Dec | *The Tunnels Under Moose Jaw, Saskatchewan — and the Al Capone Story That Won't Die* | median 3,964; best 41,094 | none strong (recent uploads under 1K views) | What the tunnels were really for; the Capone link is a **legend, so say so** |
| 6 | Sun 27 Dec | *Sudbury, Ontario Sits Inside the Scar of a 1.8-Billion-Year-Old Asteroid Strike* | median 42,192; best 1,001,326 | 45,332 (3 weeks ago); needs a fresh angle | Sudbury Basin age and size, nickel mining, Apollo astronaut geology training |
| 7 | Tue 29 Dec | *Kicking Horse Pass: Why Canada's Railway Tunnels in Circles Inside Two Mountains* | median 16,696; best 241,763 | 64,961 (4 months ago) | "Big Hill" grade (~4.5%), 1909 Spiral Tunnels, runaway-train history |
| 8 | Thu 31 Dec | *Drumheller, Alberta: Why a Prairie Town Sits in a Canyon Full of Dinosaurs* | best 84,651; 66,697 (2 weeks ago) | 2 recent; lead with the geology angle | Horseshoe Canyon Formation, glacial meltwater carving the valley, Royal Tyrrell Museum |
| 9 | Sun 3 Jan | *The Columbia Icefield: The Glacier Field That Feeds Three Oceans Is Retreating* | median 3,932; best 125,138 | none strong | Triple divide (Pacific, Atlantic via Hudson Bay, Arctic), Athabasca Glacier retreat figures from Parks Canada |
| 10 | Tue 5 Jan | *Medicine Hat, Alberta: The City Kipling Said Had "All Hell for a Basement"* | median 2,086; best 51,399 | none strong | Kipling's 1907 visit and quote, the natural gas history, the city-owned utility |

**Dropped after checking:**
- Okotoks Big Rock, prairie road "correction lines", Leduc No. 1, Writing-on-Stone, Spotted Lake, Lake Louise's colour: low search demand.
- Uranium City: covered by Canada's Lost West two weeks ago.
- Churchill Falls: low demand, and the old contract story is out of date because a new deal was announced.

**Backups:** Little Manitou Lake, "Saskatchewan's Dead Sea" (best 58,248, but a competitor posted on 12 Dec). Head-Smashed-In Buffalo Jump (320,115 two months ago; strong competitor and a sensitive subject).

**After video 10, keep the pace until 31 Jan:** Jan 7, 10, 12, 14, 17, 19, 21, 24, 26, 28, 31. That's about 21 videos by the deadline. Demand-check each new topic first with `python3 scripts/idea_check.py "<topic>"`.

---

## 8. How each video is made

- **Length:** 20–30 minutes, about 3,000–4,500 words of script at ~150 words per minute.
  - The Canada channels that are winning publish 17–32 minute videos.
  - Our earlier data showed 15–45 minute videos break out most.
- **Structure:**
  1. **Cold open (≤60 seconds):** state the question and pay off the title's promise early.
  2. **Map:** show where the place is.
  3. **4–6 chapters** telling the story in order.
  4. **"What's there today."**
  5. **Close with a tease** of the next place, plus the end screen.
- **Research:** 3–6 primary sources per video, listed in the description: provincial archives, Library and Archives Canada, Parks Canada, Natural Resources Canada, newspapers, books.
- **Free visuals:** always check each item's rights line, and log every credit in the description.
  - **Library and Archives Canada** (Collection Search): look for "copyright expired" or no restrictions.
  - **Provincial archives:** Provincial Archives of Alberta, BC Archives (Royal BC Museum), Provincial Archives of Saskatchewan, Yukon Archives. Terms vary by item.
  - **Natural Resources Canada / Statistics Canada maps and data:** Open Government Licence – Canada, with attribution.
  - **Satellite imagery:** NASA and USGS Landsat (public domain); Copernicus Sentinel (free with attribution).
  - **Wikimedia Commons:** follow each file's licence.
  - **Free stock B-roll:** Pexels, Pixabay, Mixkit. There's lots of Rockies, Banff, prairie and Vancouver footage.
  - **Never use other YouTubers' footage.**
- **Never show the wrong place as if it were the subject.** Label generic B-roll, for example "Rocky Mountains, illustrative".
- **AI voice:** use one consistent, natural voice from a service whose plan allows commercial use, and check your plan's terms. Don't clone a real person's voice.
- **Thumbnail:**
  - A real photo of the place.
  - 2–4 big words: place name plus a short hook.
  - The province pill and the brand tag.
  - No fake or AI-made scene of a real event.
- **Titles:**
  - Place first, then one *true* hook, 60–100 characters.
  - No "What…" openers, no "We drained…" or "Divers found…".
  - Vary the structure between videos.
- **Shorts:** after every 2–3 long videos, cut one 30–50 second Short from the most surprising fact, with a link to the full video.

---

## 9. What to watch each week

- **Within 10 days of upload:** did each video pass ~30K views? If none do after 6–8 uploads, change topics or titles, not the niche.
- **Subscribers per 100 views:** aim for 0.3 or more (that's what this niche typically gets).
- **Average view duration in Studio:** aim for 6+ minutes on a 25-minute video.
- **Re-measure competitors:**

  ```bash
  python3 scripts/resnapshot.py <date>
  ```

  ```bash
  python3 scripts/subniches.py channels_<earlier> channels_<later> channels_<latest>
  ```
