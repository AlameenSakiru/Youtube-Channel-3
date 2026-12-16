# What people are watching right now — demand report 2 (16 Dec 2026)

This report follows the 15 Dec report (`../demand_2026-12-15/DEMAND_REPORT.md`). That report ranked videos by **lifetime** views ÷ age. This one measures **current** speed: the exact views each video gained over the last two days.

## What was measured, and what stopped
| Source | What | Size | Status |
|---|---|---|---|
| **Measured growth** (`growth24.json`, `growth_ranked.csv`) | Exact view count from each watch page, compared with the exact count on 15 Dec 01:12 UTC; window **45.4 hours** | **174 Canada videos**, covering 10 of 39 keywords | ⚠️ **Partial**: YouTube redirected to its "unusual traffic" bot check after 175 videos, so the crawl was stopped. 396 Canada videos and the 200 adjacent videos were not measured |
| Autocomplete re-run (`autocomplete_rerun.json`) | The same 118 suggestion lists, one day later | 118 lists, 56 new suggestions | Done (suggestqueries, not YouTube pages) |
| CBC regional news (`cbc_north.xml`, `cbc_bc.xml`, `cbc_calgary.xml`) | Today's headlines for North, BC and Alberta | 60 headlines | Done |
| Google Year in Search 2026 (Canada) and YouTube Canada 2026 recap | Published year-end lists | Web search | Done |
| **Wikipedia pageviews** (`wiki_pageviews.json`, `wiki_pageviews.py`) | Daily English-Wikipedia views (users only), 1 Oct – 15 Dec | 50 articles | Done after network access was approved (rate-limited; Retry-After honoured) |
| Google Trends | Rising searches | — | Access approved at the end; not pulled in this pass |
| New keyword crawl (`crawl2.py`, 70 keywords) | Views-sorted week and month searches | — | ❌ **Not run**: YouTube had just bot-checked us |

**Measured keywords:**
- canada documentary
- yukon documentary
- british columbia documentary
- alberta towns
- alberta history
- saskatchewan towns
- manitoba history
- nunavut documentary
- northwest territories documentary
- newfoundland documentary (6 of 23 videos)

**Not measured:** Ontario, Quebec, Maritimes, megaprojects, Rockies, rail, Great Lakes, ice road, winter and other theme keywords. Anything said about those comes from yesterday's lifetime averages, not today's measurement.

**Caveats:**
- **Sample:** 174 videos.
- **Count sources differ:** the base counts come from search pages and the new counts from watch pages. Both are exact counts, but they come from different places, so a few may lag. No video showed a negative change.

---

## 1. The big correction: lifetime averages overstate current demand 5–10×
For every video, measured views per day now ÷ the lifetime average views per day as of 15 Dec:

| Video age | Videos | Median ratio (now ÷ lifetime) |
|---|---|---|
| 0–2 days | 6 | 0.97 |
| 3–7 days | 58 | **0.19** |
| 8–14 days | 36 | **0.15** |
| 15–31 days | 56 | **0.10** |

**What this means:** a video that is a week old typically earns **about one fifth** of its lifetime average each day. A month-old video earns about one tenth. Most views arrive in the first 2–3 days.

**Example:** yesterday's #1, *How Canadian Farmers Trap MILLIONS of Wild Boars*, showed 186,345/day at 1 day old. Its measured speed over the last 45 h is **13,651/day**.

**Rule for us:** judge a topic by what a video does **after day 3**, and by videos that **speed up**, not by the launch spike.

## 2. Fastest-growing Canada videos right now (measured views/day, 15→16 Dec)
| Views/day now | Total | Age | Length | Video | Channel | Note |
|---|---|---|---|---|---|---|
| 28,896 | 117,748 | 2 d | 22 m | Tagalog crime story | Tagalog Crime Stories | crime, non-English: excluded |
| 18,834 | 506,999 | 23 d | 18 m | *Canada: Dating Pangarap…* (Tagalog: housing/homelessness) | Mr. Saliksik | non-English, social issue |
| 17,909 | 853,474 | 13 d | 23 m | Why is Canada so unique? (Hindi) | Bhagat Travel | non-English travel |
| 17,855 | 36,751 | 2 d | 41 m | Canada's New Trackless Train Will Change How Cities Move Forever | Canada Ahead (+2) | hype channel; **3.0× faster than its lifetime average** |
| 17,777 | 34,002 | 2 d | 66 m | We Were Filming a Documentary in the Yukon. Something Is Hunting Us. | Insomnia Stories | **fiction horror story**; 29× speed-up |
| **13,651** | 212,157 | 3 d | 17 m | How Canadian Farmers Trap MILLIONS of Wild Boars | WILD FARM LIFE | wildlife/farming |
| 12,681 | 83,374 | 8 d | 30 m | Growing Up Lebanese in Canada | Anthony Rahayel | immigrant culture |
| 10,007 | 138,314 | 6 d | 115 m | YUKON SALVAJE (Spanish nature doc) | Secretos Salvaje TV | non-English |
| **7,914** | 77,474 | 8 d | 31 m | WILD YUKON: The Great Migration Through Predator Territory | дикая планета | **Yukon nature** |
| **5,399** | 44,340 | 4 d | 26 m | Forgotten Saskatchewan – Ghost Towns of the Southwest | Chris Attrell | prairie ghost towns |
| **4,851** | 38,913 | 5 d | 21 m | Top 15 Snobbiest Towns in Alberta | Canada Unfolded (631 subs) | town list |
| **4,293** | 51,436 | 7 d | 26 m | Before Washington: The West in 1825 — Life at Fort Vancouver | John Horse Documentary | **fur-trade West history** |
| **3,803** | 55,927 | 12 d | 3 h 52 m | YUKON THE LAST GREAT WILDERNESS OF CANADA | Unseen Ocean Depths | Yukon long-form |
| 3,617 | 31,132 | 8 d | 115 m | Living in NUNAVUT: How People Survive… | Lugares Ocultos | North |
| **3,544** | 26,465 | 8 d | 32 m | This Alberta Coal Town Voted 1,065 to 32 to Stop Being a Town: Grande Cache | Canada's Lost West | **one-town story; still speeding up (1.08×)** |
| 3,276 | 43,066 | 9 d | 30 m | How Canadian Army Snipers… Survive 72 Hours in a Snow Hide | Inside the Ranks Canada | winter/military |
| 3,270 | 56,542 | 7 d | 47 m | YUKON: North America's Most Isolated Land | Nations Uncovered | Yukon |
| 3,203 | 46,359 | 7 d | 16 m | The Canadians Sleeping in Bus Shelters Just to Survive the Night | ordinary canadians | social issue |
| 3,141 | 135,039 | 16 d | 28 m | 11 Weirdest and Most Isolated Towns in Interior British Columbia | End of the Road Canada | BC isolated towns |
| **2,530** | 11,419 | 18 d | 37 m | **How Canada Sent a Lake 97 Miles to Winnipeg Without a Single Pump** | Mortar & Iron | **engineering; 6.7× speed-up at 18 days** |
| 2,136 | 37,304 | 5 d | 44 m | The Insane Engineering Behind The Yukon's 'Impossible' Railway | Spark | Yukon engineering |

Full list of 174: `growth_ranked.csv`.

### Videos that are speeding up (now faster than their lifetime average)
This is the clearest signal that YouTube has started recommending a video.

| Speed-up | Age | Video |
|---|---|---|
| 29.1× | 2 d | We Were Filming a Documentary in the Yukon. Something Is Hunting Us. (fiction) |
| **6.7×** | 18 d | **How Canada Sent a Lake 97 Miles to Winnipeg Without a Single Pump** (Shoal Lake aqueduct) |
| 3.0× | 2 d | Canada's New Trackless Train… |
| 1.55× | 5 d | Canada's Most Extreme Province: Life in Remote British Columbia |
| 1.44× | 7 d | Why This Alberta Town Keeps Growing While Others Are Disappearing |
| 1.35× | 3 d | 10 Alberta Redneck Towns |
| 1.08× | 8 d | This Alberta Coal Town Voted… to Stop Being a Town (Grande Cache) |

**Read:**
- An **engineering "how Canada did X"** story about a single structure (Shoal Lake) took off late, at 18 days, on a small channel.
- **Single-town stories with a surprising fact** (Grande Cache, the growing Alberta town) are holding their speed better than generic lists.

## 3. Demand by keyword, measured (views per day across all measured videos)
| Keyword | Videos | Total views/day | Median views/day per video |
|---|---|---|---|
| canada documentary | 15 | 115,452 | 3,276 (mostly non-English and crime) |
| **yukon documentary** | 17 | **51,468** | **898** |
| saskatchewan towns | 23 | 26,604 | 48 |
| alberta towns | 24 | 17,708 | 170 |
| **british columbia documentary** | 18 | 13,437 | **254** |
| manitoba history | 26 | 7,769 | 74 |
| alberta history | 23 | 4,199 | 54 |
| nunavut documentary | 12 | 3,723 | 20 |
| northwest territories documentary | 10 | 1,446 | **3** |
| newfoundland documentary (partial) | 6 | 396 | 37 |

**Read:**
- **Yukon is the strongest Western/North place keyword right now.** It sits at about 3.5× the median of the next-best (BC) and has three different kinds of winners: nature, long-form wilderness, and engineering (the White Pass railway).
- **"Northwest territories documentary" is nearly dead as a search** (median 3 views/day). Our ice-road video should therefore be found through *ice road truckers*, *ice road closed*, *diamond mine* and *caribou*, **not** through "NWT". That's already how its tags and title are built.
- Prairie "towns" searches have a few big hits and a long tail near zero. Medians of 48–170/day confirm yesterday's verdict: easy, but capped.

## 4. What changed in autocomplete since yesterday (Canada and US, 118 lists)
- **Churn:** 56 new suggestions, most of them reshuffles.
- **Relevant new entries:**
  - *canada geography documentary*
  - *british columbia documentary*
  - *dangerous roads documentary*
  - *nunavut vlog*
  - *nunavut grocery prices*
  - *living in alaska*
  - *lake superior storm waves*
  - *rogers pass glacier national park*
  - *ice road rage*
- **Read:** dangerous roads, Nunavut cost of living, Great Lakes winter storms, and Rogers Pass are rising in what people type. These are on top of yesterday's ice-road, Bella Coola, Alaska Highway, Churchill and Dawson City phrases, which are all still present.

## 5. Outside signals (today's news and year-end lists)
**CBC North, 15–16 Dec:**
- *Mild weather delays Mackenzie Valley winter road construction ahead of holidays*
- *N.W.T. government expects to see less snowfall than normal this winter*. Low snowpack in the Mackenzie basin and lower water for the Snare and Bluefish hydro systems.
- *Nunavut's warm snap last winter among the top 10 weather events of 2026*
- *Military delivers generators in Rankin Inlet as Nunavut extends state of emergency*
- *Yukoners call for feds to reverse … preventing medevacs at night in Dawson City*

**CBC BC:**
- *Decision nears on proposed Smithers coal mine that poses risk to local caribou*
- *Major projects bill becomes law*

**CBC Calgary:**
- *'Pit bull' dinosaur's face revealed by new fossils* (an Alberta dinosaur find, which ties to Drumheller)
- *Wildfires, record-breaking rainfall and heat waves: The top 10 weather events of 2026*

**Google Year in Search 2026, Canada** (fastest-rising, not highest-volume):
- News: World Cup, Winter Olympics, Iran war, hantavirus, US midterms, Alberta referendum, **Tumbler Ridge** (BC), Venezuela, **Artemis II**.
- Our niche barely appears. Tumbler Ridge is a BC place in the list; check what drove it before touching it, because it may be a tragedy, and we don't make tragedy content.

**YouTube Canada 2026 recap:** YouTube is the #1 streaming platform in Canada (Numeris, Sep 2025 – May 2026). The year-end lists are music, sport and creators; they say nothing about documentaries.

**Read:**
- **A warm, low-snow northern winter is the live news story this week**, and it connects directly to our ice-road video.
- Yesterday's report also found *The Truth About Canada's Delayed Winter* growing about 11K/day on a 1,850-subscriber channel.

## 5b. Wikipedia pageviews: what people look up (independent of YouTube)
Average daily views on English Wikipedia, 2–15 Dec vs October.
- **Baseline:** across all 50 articles the median change is **0.91×**. December is quieter, so ~0.9× counts as flat.
- **Undercounts:** redirects are not counted. For example, *Caribou* mostly lands on *Reindeer*, and *Coquihalla Highway* on the BC Highway 5 article, so those rows are too low.

| Article | Views/day, 2–15 Dec | October | Change | Read |
|---|---|---|---|---|
| SS Edmund Fitzgerald | 2,632 | 3,733 | 0.71× | Still the biggest; November anniversary fading |
| Polar bear | 2,505 | 2,384 | 1.05× | Seasonal (Churchill) |
| Aurora | 2,150 | 1,994 | 1.08× | Seasonal |
| Nunavut | 1,941 | 2,072 | 0.94× | Large, steady |
| Franklin's lost expedition | 1,367 | 1,558 | 0.88× | Large, steady |
| **Northwest Territories** | 1,168 | 1,315 | 0.89× | **Doubled 13–15 Dec (1,810 / 2,041 / 1,589 vs ~1,000)**; cause not identified |
| Yukon | 1,146 | 1,485 | 0.77× | |
| Hudson's Bay Company | 970 | 1,123 | 0.86× | Largest of our queue topics |
| Lake Superior | 852 | 1,093 | 0.78× | |
| Northwest Passage | 754 | 753 | 1.00× | Jumped to 1,224 on 14 Dec, same days as NWT |
| **Tumbler Ridge** | 632 | 201 | 3.15× | Spike of 2,759 on 9 Dec (the day Google's Year in Search came out), now fading. Check the cause before touching |
| Klondike Gold Rush | 524 | 536 | 0.98× | Steady |
| Churchill, Manitoba | 408 | 417 | 0.98× | Steady; beats Dawson City and the Alaska Highway |
| **Inuvik** | 301 | 270 | 1.11× | 849 on 14 Dec, same days as NWT |
| Rankin Inlet | 288 | 140 | 2.05× | Spike in early Dec (state of emergency), back to ~140 |
| Dawson City | 259 | 295 | 0.88× | |
| Ice Road Truckers | 232 | 287 | 0.81× | |
| Alaska Highway | 179 | 248 | 0.72× | Falling more than baseline |
| Moose Jaw | 176 | 213 | 0.83× | |
| Bella Coola | 96 | 98 | 0.98× | Small but steady |
| Drumheller | 87 | 113 | 0.77× | |
| Ice road | 68 | 65 | 1.05× | |
| Rogers Pass (BC) | 49 | 54 | 0.91× | Small |
| Mackenzie Highway | 38 | 20 | 1.92× | Small but rising (the winter road extends it) |
| Tibbitt to Contwoyto Winter Road | 25 | 32 | 0.78× | Small: people search the TV show, not the road's name |

**Read:**
- **The Northwest Territories / Arctic cluster spiked 13–15 Dec** (NWT, Inuvik, Northwest Passage together). I could not find what caused it; no news story turned up for those dates, so I'm not attributing it. It is still a live interest signal right before our ice-road upload.
- **Topic sizes on Wikipedia confirm the queue order is sound.** HBC (970/day) and Churchill (408) are bigger general-interest topics than Dawson City (259), the Alaska Highway (179) or Rogers Pass (49).
  - Wikipedia interest isn't YouTube demand: the Alaska Highway videos still have a median of 253K.
  - But it backs keeping **Churchill** and **HBC** high, and Rogers Pass lower.
- **The big evergreen magnets in our region are Arctic and North:** Edmund Fitzgerald, polar bears, aurora, Nunavut, Franklin.
  - Franklin's lost expedition (1,367/day) is not in our queue and is a candidate.
  - Check YouTube competition first; it is heavily covered.

---

## 6. What this means for us
1. **Publish the ice-road video now.**
   - Its story is still in today's news: Mackenzie Valley road delayed, NWT low snow.
   - Same-story competitors are 3–4 weeks old, and per §1 they are already earning only 10–20% of their launch speed.
   - It should be found through *ice road truckers / ice road closed / diamond mine / caribou*, not "NWT".
2. **Make video 2 the follow-up while the season is live: the North's missing winter.**
   - Mackenzie Valley winter road delayed; NWT less snow; low water at the Snare and Bluefish hydro systems; Nunavut warm snap in the top 10 weather events.
   - Most of the research and graphics carry over from video 1 (winter roads, maps, ice data).
   - It matches the "The Truth About Canada's Delayed Winter" pattern that worked for a tiny channel.
3. **Then go Yukon.** It is the strongest measured place keyword.
   - The Alaska Highway's Canadian side (yesterday's #3, median 253K on existing videos) and Dawson City (sinking permafrost, plus today's medevac news) both fit.
   - Skip the White Pass railway: Spark covered it 5 days ago.
4. **Engineering "how Canada did X" stories about one structure** have the best late-pickup evidence (Shoal Lake, 6.7×). Rogers Pass, now rising in autocomplete, fits this format.
   - Don't copy Shoal Lake itself; Mortar & Iron owns it.
5. **Avoid:**
   - Fiction "something is hunting us" stories.
   - Hype "new train / road will change everything" channels.
   - Crime and social-issue content.
   - Generic "N towns" lists.
   - Anything resting on "northwest territories" as a search term.

### Updated video queue
| # | Video | Evidence |
|---|---|---|
| 1 | **Ice road** (done, publish) | In today's news; competitors decaying |
| 2 | **The North's Missing Winter: Why Canada's Ice Roads, Rivers and Power Are Running Late** (working title; verify each fact) | CBC 16 Dec (Mackenzie road, NWT snow, hydro); the "delayed winter" pattern worked on a small channel |
| 3 | **The Alaska Highway's Canadian Side** (Yukon/BC, 1942) | Yukon is the strongest measured keyword; median 253K on existing videos |
| 4 | **Dawson City: the Gold Rush Town Sinking Into Permafrost** | Yukon; "dawson city winter" autocomplete; in the news |
| 5 | **Rogers Pass** as a "how Canada beat the avalanches" engineering story | Rising autocomplete (*rogers pass glacier national park*); engineering speed-up evidence |
| 6 | **Bella Coola Hill** | Autocomplete matches; *dangerous roads documentary* is new in autocomplete |
| 7 | **Churchill, Manitoba** (only by train) | Documentary gap (15 Dec) |
| 8 | **Drumheller** (with the new dinosaur fossil as a hook) | CBC Calgary 16 Dec; autocomplete |
| 9 | **Hudson's Bay Company** | Autocomplete; Fort Vancouver 1825 is growing 4.3K/day |

## 7. Next measurements
- **Day 3 tracking:** once YouTube access is safe again (not today), re-measure the same 174 videos once.
- **Google Trends** (now allowed) for rising searches in Canada and the US on the queue topics. Pageviews are in §5b.
- **Re-check the Wikipedia articles weekly**, to see whether the NWT spike repeats.
