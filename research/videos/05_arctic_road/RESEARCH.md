# Video 3: Dempster Highway — the road to the Arctic Ocean that is cut off twice a year — research dossier

**Researched:** 20–21 Dec 2026.
**Final title (confirmed 21 Dec after script review, 84 characters):** *Dempster Highway: Why Canada's Only Road to the Arctic Ocean Is Cut Off Twice a Year*
**Source files:** everything cited is saved in `sources/`. Our own analysis of the government's dates is in `data/`. Demand and competition evidence is in `TITLE_RESEARCH.md` and the dated JSON files beside it.

**Labels in this file:**
- **[V]** = verified on a primary or first-hand page saved in `sources/` (Government of the Northwest Territories, "GNWT").
- **[D]** = our own arithmetic on GNWT's published opening and closing dates (`data/closure_analysis.py` → `data/closure_gaps.csv`). Reproducible.
- **[R]** = reported by one news outlet (CBC unless stated). Narrate it as "CBC reported…".
- **[W]** = Wikipedia only. Background; narrate with care.

**Not reachable and not worked around:**
- GNWT's 2014 and 2017 news releases on the Inuvik–Tuktoyaktuk Highway budget (one timed out, one now redirects to the newsroom index).
- thecanadianencyclopedia.ca (redirects to a host that is not allowed).
- Wikimedia Commons rate-limited half of the photo categories (HTTP 429). We stopped and will retry at build time.

---

## 1. Why this video, why now

| Signal | Evidence | File |
|---|---|---|
| **Proven demand for the road** | Top-10 long videos for *road to the arctic ocean canada*: median 300,380 views, best 1,042,269. *canada arctic highway documentary*: median 702,160, best 3,437,452. *dempster highway winter*: median 62,238, best 1,352,297 | `idea_check_2026-12-20.json` |
| **People are typing it** | Autocomplete: *dempster highway to tuktoyaktuk · dempster highway winter · dempster highway 2026 · dempster highway to the arctic ocean · road to arctic ocean · driving to the arctic ocean · inuvik winter · inuvik grocery store* | `autocomplete_2026-12-20.json` |
| **The angle is empty** | 13 narrated explainers about this road went up in the last month. Two passed 17,000 views; eleven are under 1,400. **None is about the two closures.** Nobody types "dempster closure" either, so the title leads with the place and the curiosity, not the mechanism | `recent_2026-12-20.json` |
| **It is happening now** | Both ferries ran later in 2026 than in any normal year on record (7 and 12 Nov). On 21 Dec the Peel ice crossing was open to 45,000 kg but the Mackenzie only to 10,000 kg. A loaded freight truck is about 40,000 kg | `data/closure_gaps.csv`, `sources/drivenwt-2026-12-21-highway8-status.txt` |
| **It follows our last video** | Video 2 (El Niño and the North) is our most-viewed upload. This is the same winter seen from one road | channel page, 20 Dec |

**Title duplicate check (20 Dec, this exact wording):** closest existing title scores 0.38 and shares only place words. No duplicate. `title_dupe_check_2026-12-20_b.json`.

⚠️ **Before publishing, re-run** `scripts/recent_check.py` and `scripts/title_dupe_check.py` on the final title.

---

## 2. The story in one paragraph

In November 2017 Canada opened a $299 million all-season highway from Inuvik to Tuktoyaktuk, on the Arctic Ocean. It is the first public highway in Canada to reach that ocean, and it is open all year. But to get to it you have to drive the Dempster Highway, and the Dempster has two gaps in it: the Peel River and the Mackenzie River.
- **There are no bridges.** In summer a free government ferry carries vehicles across each river. In winter the government builds a road across the ice.
- **Twice a year neither works.** In autumn the ferries stop before the ice can carry a car. In spring the ice road closes before the ferries can sail.
- **For a car, each gap lasts about a month** (median 30 days in autumn, 29 in spring, by our count from the government's own dates). For a loaded freight truck it is longer: CBC puts it at about nine weeks in winter and six in spring.
- **About 4,900 people live beyond the first river.** During the gaps their groceries go by truck to Yellowknife and then by air.
- **The government priced the bridges in 2003:** $50 million for the Peel, $80 million for the Mackenzie, and concluded the option was "not considered viable due to the extreme costs of construction".
- **The gap is not getting longer, but it is moving.** Ferries now stop about two weeks later than in the 1980s, and the ice opens about two weeks later too. In 2026 the ferries ran later than in any normal year in the record.

---

## 3. Verified fact sheet

### 3.1 The route

| Fact | Label | Source |
|---|---|---|
| The Dempster Highway is Yukon Highway 5 and Northwest Territories Highway 8. It runs from the Klondike Highway, 40 km east of Dawson City, to Inuvik | [W] | `sources/wp-dempster-highway.txt` |
| Length: about 737 km (Wikipedia gives 736 in the text and 737.5 in the table). Yukon 465 km, NWT about 271 km | [W] | same |
| It crosses the Peel River at NWT km 74 and the Mackenzie River at km 144 | [V] | DriveNWT snapshot, 17 Dec 2026 |
| Unpaved gravel, built on a gravel pad 1.2 to 2.4 m thick to insulate the permafrost | [W] | `sources/wp-dempster-highway.txt` |
| Construction began at Dawson in January 1959 and stopped in 1962 after 115 km of roadbed. It resumed in 1970. The last section was finished in 1978 at a cost of $132 million. Official opening: **18 August 1979** at Flat Creek, Yukon | [W] | same |
| GNWT's own study says: "Operation of the crossings began in 1978, with the opening of the Dempster Highway" | [V] | `sources/mvlwb-2010-peel-ferry-structural-alternatives.txt` (GNWT Dept. of Transportation, March 2003) |
| GNWT's ferry record starts in 1977 for the Peel and 1979 for the Mackenzie | [V] | `sources/gnwt-ferries-historical-dates-dec2026.xlsx` |
| Named for Corporal (later Inspector) William Dempster of the North-West Mounted Police, who in March 1911 found the bodies of the "Lost Patrol" (Inspector Fitzgerald and three men, who died on the Fort McPherson–Dawson winter patrol). **Keep to one sentence: the channel avoids tragedy** | [W] | `sources/wp-dempster-highway.txt` |
| Eagle Plains (Yukon km 369) is the first place with services and has the only hotel on the highway | [W] | same |
| **Inuvik–Tuktoyaktuk Highway (NWT Highway 10):** 138 km, opened **15 November 2017**, "the first in Canada to reach the Arctic Ocean". "Goods can now be shipped year-round to Tuktoyaktuk" | [V] | `sources/gnwt-ith.txt` |
| Cost: $299 million approved budget ($200 million federal, $99 million GNWT). CBC rounds to $300 million and says it took about four years to build | [R] | `sources/cbc-2017-ith-worth-it.txt`, `sources/cbc-2017-11-15-ith-opening.txt` |
| Before 2017 Tuktoyaktuk was reached by an ice road for about four months a year, otherwise by air. That ice road closed for good on 29 April 2017 | [R]/[W] | `sources/cbc-2017-ith-worth-it.txt`, `sources/wp-tuktoyaktuk-winter-road.txt` |
| Dawson junction to the Arctic Ocean is about 737 + 138 = **875 km** of road | [D] from [W]+[V] | |

### 3.2 Who lives beyond the rivers (2021 census, via Wikipedia) [W]

| Community | People | Where |
|---|---|---|
| Fort McPherson (Teetł'it Zheh) | 647 | Between the two rivers. Cut off from the south by the Peel and from Inuvik by the Mackenzie |
| Tsiigehtchic | 138 | At the meeting of the Arctic Red and Mackenzie rivers. The Mackenzie ferry makes a three-point run to reach it. No permanent airport |
| Inuvik | 3,137 | Beyond both rivers. Regional centre, has an airport |
| Tuktoyaktuk | 937 | On the Arctic Ocean, 138 km past Inuvik |
| **Total** | **4,859** | Say "about 4,900 people" |

Files: `sources/wp-fort-mcpherson.txt`, `wp-tsiigehtchic.txt`, `wp-inuvik.txt`, `wp-tuktoyaktuk.txt`.
Aklavik is also supplied through Inuvik, but only by an ice road in winter. Leave it out of the total.

### 3.3 The two crossings [V]

Source: GNWT ferries page (updated 28 Oct 2026) and winter-roads page (updated 17 Dec 2026), saved 21 Dec. `sources/gnwt-ferries-2026-12-21.txt`, `sources/gnwt-winter-roads-2026-12-21.txt`.

| | Peel River (km 74, near Fort McPherson) | Mackenzie River (km 144, at Tsiigehtchic) |
|---|---|---|
| Ferry | M.V. Abraham Francis, a **cable ferry** | M.V. Louis Cardinal |
| Crossing | 600 m, 5 minutes | 900 m, 8 minutes |
| Maximum load | 66,000 kg | 140,000 kg |
| Built | 1981 | 1972, refurbished 1987 |
| Ferry average opening | 3 June | 1 June |
| Ferry average closing | 2 November | 2 November |
| Ice crossing, 5-year average opening | 25 November | 3 December |
| Ice crossing, 5-year average closing | 9 May | 7 May |

- "There is no cost for ferry crossings." [V]
- The last ferry normally leaves the Peel's south shore at 12:45 a.m. [R] `sources/cbc-2026-07-peel-ferry-back-in-service.txt`
- GNWT's averages by themselves give the gap: 2 Nov → 3 Dec is **31 days** in autumn; 9 May → 3 June is **25 days** in spring. [D] from [V]

### 3.4 How long the road is cut: our analysis of GNWT's dates [D]

Sources: the two GNWT workbooks downloaded 21 Dec 2026.
- Ferries: *Historical Open and Close Dates*, "Updated: October 2026", Louis Cardinal 1979–2026, Abraham Francis 1977–2026.
- Ice crossings: seasons 1993/94 to 2025/26.

Method (`data/closure_analysis.py`):
- **Autumn gap** = from the day the first of the two ferries stops to the day the last of the two ice crossings opens.
- **Spring gap** = from the day the first ice crossing closes to the day the last ferry starts.
- In both gaps a car cannot drive the full route from the Yukon to Inuvik.
- GNWT's "opening" date is the first day the ice crossing opens to light vehicles. Check: CBC reported the Peel crossing opening on 27 Nov 2025 "for vehicles weighing less than 5,000 kilograms"; the workbook's date is 27 Nov 2025.
- The years 2013–2016 are set aside. GNWT ran the ferries into December in those years (section 3.6).

| | Autumn | Spring |
|---|---|---|
| Years counted | 29 (1993–2025, less 2013–2016) | 1994–2026 |
| **Median gap, whole route** | **30 days** | **29 days** |
| Mean | 30.0 | 29.8 |
| Shortest | 14 days (2017) | 19 days (2008) |
| Longest | 44 days (1997) | 53 days (2004) |
| 2017 onwards, median | 32 days | 31 days |
| Mackenzie alone, median | 27 days | 27 days |
| Peel alone, median | 18 days | 25 days |
| Most recent | 32 days (2025) | 29 days (2026) |

**Safe narration:** "about a month in autumn and about a month in spring: roughly two months of every year."

**The cycle has moved later, not grown longer** (medians by period):

| | 1980s | 1990s | 2000s | 2017–2026 |
|---|---|---|---|---|
| Mackenzie ferry stops | 20 Oct | 24 Oct | 25 Oct | **2 Nov** |
| Peel ferry stops | 25 Oct | 22 Oct | 27 Oct | **6 Nov** |

| | 1993–2002 | 2003–2012 | 2017–2025 |
|---|---|---|---|
| Mackenzie ice crossing opens | 20 Nov | 23 Nov | **1 Dec** |
| Peel ice crossing opens | 19 Nov | 8 Nov | 25 Nov |

- Ice crossings still close around 6–10 May and ferries still start in early June. The spring side has not moved.
- GNWT's regional superintendent, Jason MacNeil, said the same thing in his own words: "Our opening and closings are being pushed back farther and farther." [R] CBC, 28 Nov 2025.
- **2026:** the Louis Cardinal stopped on **7 Nov** and the Abraham Francis on **12 Nov**. Both are the latest ferry closings in the record outside the four extended years 2013–2016. [D]
- ⚠️ GNWT revised some dates between its January 2025 workbook and this one (example: Mackenzie ice opening 2017/18 moved from 30 Nov to 18 Nov). We use the December 2026 workbook throughout. Rows 2019–2023 in the ferry sheet carry a wrong year inside the date cells; the script takes the year from the row label.

### 3.5 Cars versus freight: why the cut feels longer than a month

| Fact | Label | Source |
|---|---|---|
| "During the nine weeks of winter freeze and about six weeks of spring thaw, groceries must be driven to Yellowknife and then flown into Inuvik." | [R] | CBC, 16 Mar 2022, `sources/cbc-2022-orange-journey-inuvik.txt` |
| Ice crossings open at a low weight limit and are raised as the ice thickens. Peel, 27 Nov 2025: under 5,000 kg | [R] | CBC, 28 Nov 2025 |
| Freight normally weighs about 40,000 kg, "typically an upper limit for ice crossings" (Rob Eskens, Manitoulin Transport) | [R] | CBC, 18 Dec 2017, `sources/cbc-2017-ferry-delays-beaufort-delta.txt` |
| **2017:** ferries stopped in the first week of November. Trucks could not carry freight across the Mackenzie until about 14 Dec, when the limits were 35,000 kg (Peel) and 19,000 kg (Mackenzie). GNWT's workbook has the same crossing "open" on 18 Nov | [R]+[V] | same; workbook |
| **17 Dec 2026, about 11:40 UTC (first snapshot):** Mackenzie River Ice Crossing (Highway 8, km 144) open at **5,000 kg**, last updated 9 Dec 23:16 UTC. Peel River Crossing (km 74) open at **10,000 kg**, last updated 11 Dec. Tsiigehtchic main ice crossing closed; Tsiigehtchic temporary crossing open at 15,000 kg | [V] | `../04_missing_winter/sources/drivenwt-2026-12-17-winter-status.txt` |
| **17 Dec 2026, later the same day:** both limits raised. Peel to **45,000 kg** (22:38 UTC). Mackenzie to **10,000 kg** (22:41 UTC) | [V] | `sources/drivenwt-2026-12-21-highway8-status.txt` |
| **21 Dec 2026, 05:41 UTC (live feed):** unchanged since 17 Dec. Peel 45,000 kg; **Mackenzie 10,000 kg**; Tsiigehtchic main closed, temporary 15,000 kg. That is 44 days after the Mackenzie ferry stopped, and a 40,000 kg truck can cross the Peel but not the Mackenzie | [V] | same; `sources/drivenwt-2026-12-21-jsondata.json` |
| The Mackenzie crossing and Tsiigehtchic's access are separate things. GNWT lists "Mackenzie River Ice Crossing at Tsiigehtchic" and "Tsiigehtchic Winter Access Road" separately; CBC (18 Dec 2017) gives "access to Tsiigehtchic" and "the Mackenzie River crossing" separate weight limits | [V]+[R] | `sources/gnwt-winter-roads-2026-12-21.txt`, `sources/cbc-2017-ferry-delays-beaufort-delta.txt` |
| GNWT's own advisory, 21 Oct 2026: ferries "typically close between October 30 and November 3"; residents should bring in essentials; winter and ice roads "will likely not open until December or early January" | [R] | My North Now, `sources/mynorthnow-2026-10-ferries-to-close.txt` |
| How the ice is built: crews use ice augers, "ice-making and flooding machines" | [R] | CBC, 28 Nov 2025 |

**What the gap costs (CBC, 16 Mar 2022):**
- An orange in Inuvik cost $1.95 to $3.
- A grocery basket that cost $186 in Edmonton cost 81% more in Inuvik: $337 (Jeff Barichello, NWT Bureau of Statistics).
- Groceries travel about 6,000 km and about eight days to reach Inuvik.
- Justin Jones, North West Company: "the most problematic is the river crossings".
- CBC adds that 121 isolated northern communities are eligible for the federal Nutrition North Canada subsidy. The article does not say in so many words that Inuvik is one of them, so do not say it.
- ⚠️ These are March 2022 prices. Say "in 2022".

### 3.6 The four years the government nearly closed the gap, and why it stopped [R]

- **By 2013:** the natural gas wells near Inuvik were running short, and the town began trucking fuel up the Dempster. (CBC, 21 Nov 2013: "A shortage of natural gas being produced from wells near the town is forcing the community to truck in fuel from the south.")
- **November 2013:** GNWT extended the ferry season. On the Peel, a backhoe kept a channel open through the ice and the ferry ran 24 hours a day. Gurdev Jagpal, regional superintendent: "There's not much choice. We have to do it because of Inuvik's gas problems." He said it "will be the new norm". `sources/cbc-2013-dempster-ferries-extend-season.txt`
- **2013–2016:** ferries ran until early or mid December. Our count of the autumn gap in those years: **4, 1, 7 and 7 days.** [D]
- **Autumn 2017:** GNWT dropped it. "Cost was prohibitive": about **$1 million for less than a month**, and the Yukon side of the Dempster was closed 60% of the time anyway (Merle Carpenter, regional superintendent). `sources/cbc-2017-ferry-delays-beaufort-delta.txt`
- **The irony for the script:** the ferries stopped in the first week of November 2017. The $299 million highway to the ocean opened on 15 November 2017. By mid-December Inuvik's Northmart was flying groceries in, and it was also serving new shoppers driving down from Tuktoyaktuk on the new road.

### 3.7 Why there is no bridge [V]

Source: GNWT Department of Transportation, *Structural Alternatives Study* for the ferry landings, March 2003 (filed on the Mackenzie Valley Land and Water Board registry). `sources/mvlwb-2010-peel-ferry-structural-alternatives.pdf` and `.txt`.

| Bridge (conceptual, 2002 dollars) | Cost |
|---|---|
| Peel River: 480 m steel truss (a 1987 federal design, $30 million in 1987 dollars) | **$50 million** |
| Mackenzie River: about 1,000 m, multi-span | **$80 million** |
| Arctic Red River (Tsiigehtchic access) | $30 million |
| Other | $3 million |
| **Total** | **$163 million** |

- The study's verdict: "The bridge option negates the maintenance and operation of winter bridges, however, this option is not considered viable due to the extreme costs of construction."
- For scale, the same study puts landing maintenance at $20,000 per landing, $100,000 a year for all five.
- ⚠️ The study is inconsistent on the Arctic Red bridge ($30 million in the summary, about $15 million in an appendix, and a table that prints $166,000,000). **Quote only the Peel and Mackenzie figures.**
- ⚠️ These are 2002 dollars and concept-level estimates. Do not inflate them ourselves.

**The one time the NWT did bridge the Mackenzie [W]:** the Deh Cho Bridge at Fort Providence, on the highway to Yellowknife. It replaced the Merv Hardie ferry and an ice crossing.
- Early estimate (2002–03): $55 million. By 2007: $165 million. Final construction budget: **$202 million.** Opened 30 November 2012, two years late. 1,045 m long.
- Commercial trucks heading north pay a toll.
- Fair line: "the one bridge the territory did build over this river cost nearly four times its first estimate." `sources/wp-deh-cho-bridge.txt`

### 3.8 Summer is not safe either: July 2026 [R]

- On the first weekend of July 2026 a cable broke on the M.V. Abraham Francis and the ferry came loose from its landing. It was recovered quickly, but the Peel was too high to run it.
- Travellers were stranded on both sides. The Eagle Plains Hotel and campground filled; the hotel opened its lobby and stopped charging for campsites. Some who had driven up to reach the Arctic Ocean turned back.
- Allan Hamilton, GNWT: "There's not much we can do. It's just nature."
- Back in service Thursday **9 July 2026**.
- Files: `sources/cbc-2026-07-peel-ferry-floats-free.txt`, `cbc-2026-07-peel-ferry-high-water.txt`, `cbc-2026-07-peel-ferry-back-in-service.txt`, `yukonnews-2026-07-06-peel-ferry.txt`.
- ⚠️ CBC says "Saturday" in one story and "Sunday" in a caption. Say "the first weekend of July".

---

## 4. Timeline

| Date | Event | Label |
|---|---|---|
| 1910–11 | The Lost Patrol; Corporal Dempster finds it in March 1911 | [W] |
| Jan 1959 | Road construction begins at Dawson; stops in 1962 after 115 km | [W] |
| 1970 | Construction resumes | [W] |
| 1972 | M.V. Louis Cardinal built | [V] |
| 1977 | First recorded Peel ferry season | [V] |
| 1978–79 | Last section finished; official opening 18 Aug 1979 | [W] |
| 1987 | Federal design for a Peel bridge: $30 million | [V] |
| Mar 2003 | GNWT study: bridges "not considered viable due to the extreme costs" | [V] |
| 30 Nov 2012 | Deh Cho Bridge opens at Fort Providence, $202 million | [W] |
| Nov 2013 | Extended ferry season begins, because Inuvik now trucks in fuel | [R] |
| 2013–2016 | Autumn gap cut to between 1 and 7 days | [D] |
| 29 Apr 2017 | Tuktoyaktuk ice road closes for good | [W] |
| Early Nov 2017 | Extended ferry season dropped: about $1 million a year | [R] |
| 15 Nov 2017 | Inuvik–Tuktoyaktuk Highway opens | [V] |
| Mid-Dec 2017 | First freight crosses the Mackenzie; Inuvik stores fly goods in | [R] |
| 27 Nov 2025 | Peel ice crossing opens at 5,000 kg after a record-warm autumn | [R] |
| July 2026 | Peel ferry cable breaks; crossing shut about a week in high season | [R] |
| 7 and 12 Nov 2026 | Ferries stop: latest in any normal year on record | [D] |
| 9 Dec 2026 | Mackenzie ice crossing posted open at 5,000 kg | [V] |
| 17 Dec 2026 | Peel raised to 45,000 kg; Mackenzie raised to 10,000 kg | [V] |
| 21 Dec 2026 | Mackenzie still at 10,000 kg: no freight across it, 44 days after the ferry stopped | [V] |

---

## 5. Story outline (about 15–17 minutes)

1. **Cold open (0:00–1:35).** Start with the two rivers and no bridge. Then what lies beyond them: the $299 million highway to the ocean, open all year. This year the gap came later than ever. **Say in the first minute exactly what closes:** two river crossings on the Dempster, not the whole highway and not the new road to Tuktoyaktuk.
2. **The road (1:00–3:30).** Map: Dawson → Eagle Plains → Arctic Circle → Peel → Fort McPherson → Mackenzie → Inuvik → Tuktoyaktuk. 875 km. Gravel on permafrost. Twenty years to build. One sentence on the name.
3. **The two rivers (3:30–5:30).** No bridges. Two free ferries: a cable ferry on the Peel, the Louis Cardinal's three-point run at Tsiigehtchic. In winter, a road built on ice.
4. **The gap (5:30–8:00).** Why neither works in freeze-up and break-up. Our chart of 30 years of GNWT dates: a month in autumn, a month in spring. The longest (44 and 53 days) and the shortest.
5. **Cars versus trucks (8:00–10:00).** A car needs 5,000 kg of ice. A grocery truck needs 40,000. CBC's nine weeks and six weeks. Where the food goes: Yellowknife, then a plane. The 2022 orange and the $337 basket.
6. **The years it was nearly fixed (10:00–12:00).** Inuvik's gas runs short, fuel comes by truck, backhoes keep the ferry channel open, the gap drops to days. Then the bill: $1 million for under a month. Dropped in the same month the $299 million highway opened.
7. **Why not a bridge (12:00–13:45).** The 2003 numbers. The verdict in the government's words. The Deh Cho Bridge: $55 million on paper, $202 million built.
8. **It is moving (13:45–15:30).** Ferries stop two weeks later than in the 1980s; the ice comes two weeks later. The gap slides into December. 2026: latest ferries on record; 21 December, freight across the Peel but not the Mackenzie. July 2026: even summer can break it.
9. **Close (15:30–16:30).** Canada built a road to the Arctic Ocean. Whether you can reach it still depends on two rivers and the weather. Tie back to video 2.

---

## 6. Visual plan (all licence-clean)

**Maps and charts (we build them):**
- Route map with the two crossings marked and distances. Zoom map of the Peel, Arctic Red and Mackenzie around Fort McPherson and Tsiigehtchic.
- "The year on the Dempster" calendar ring: ferry / gap / ice / gap.
- Bar chart of the autumn and spring gap, 1993–2026, with 2013–2016 highlighted.
- Line chart of ferry closing dates, 1979–2026.
- Weight ladder: car, pickup, fuel truck, freight truck against the posted ice limits.
- Bridge cost cards: 2003 estimates; Deh Cho estimate versus final.
- Freight route map: Edmonton → Yellowknife → flight to Inuvik.

**Photos found on Wikimedia Commons (21 Dec, `commons_images_2026-12-21.json`):**

| File | Licence | Shows |
|---|---|---|
| Dempster Highway ice road crossing at Tsiigehtchic.jpg (Feb 2025) | CC BY-SA 4.0 | **The ice crossing itself** |
| 2022-07-30-MacKenzie-Tsiigehtchic-05283.jpg | CC BY-SA 4.0 | Mackenzie at Tsiigehtchic in summer |
| Peel River ferry (48680947101).jpg (Sept 2019) | CC BY 2.0 | **The Peel cable ferry** |
| Disembarking the ferry (48680606348).jpg; Bald eagles entertain us as we wait for the ferry | CC BY 2.0 | Ferry landing |
| Bluff along Mackenzie River (48680607223).jpg | CC BY 2.0 | Mackenzie River |
| Dempster Highway in Tombstone Territorial Park.jpg; Dempster Highway beyond Wright Pass; DempsterRichardsons.jpg; Dempster Highway S of Inuvik, NT.jpg | CC BY-SA | The road |
| Crossing the Arctic Circle in Canada; 2022-08-01-ArcticCircle 0416.jpg | CC BY 2.0 / BY-SA 4.0 | Arctic Circle sign |
| EaglePlainsHotel.jpg (July 2022) | CC BY-SA 4.0 | Eagle Plains |
| Fort McPherson set by OhanaUnited (Feb 2025): Tetlit Service Co-operative gas station, Hamlet Office, Peel River Inn | CC BY-SA 4.0 | Fort McPherson in winter |
| Inuvik skyline.jpg; Late evening sun over downtown Inuvik; Inuvik utilidor 1 and 2 | CC BY-SA | Inuvik |
| NWT Ice Road (Unsplash).jpg | CC0 | Generic ice road (**label the place on screen**) |
| Deh Cho Bridge 01–20 (June 2016); An early dawn over Deh Cho Bridge.jpg (Feb 2013); Merv Hardie ferry 01–03 | CC BY-SA 2.0 / 4.0 | The one Mackenzie bridge, and the ferry it replaced |
| Tuktoyaktuk Panorama.jpg (March 2010) | CC BY 3.0 | Tuktoyaktuk in winter |

- **Still to find at build time:** the Arctic Ocean sign at Tuktoyaktuk, the Inuvik–Tuktoyaktuk Highway, the M.V. Louis Cardinal, a grocery shelf. The Commons categories for Tsiigehtchic, Tuktoyaktuk, the highway and NWT ferries returned HTTP 429 today.
- Channel rules apply: real photos only, no AI imagery, and any photo from a different place or season is labelled on screen.
- **Thumbnail idea:** the ice-crossing photo or a ferry at a half-frozen river, with two or three words (for example "NO BRIDGE"). Not "$299 MILLION / STILL CUT OFF": the $299 million road is not the part that closes.

---

## 7. Don't-say list

- ❌ "The $299 million highway closes." It does not. The Inuvik–Tuktoyaktuk Highway is open all year.
- ❌ "The Dempster Highway closes twice a year" without saying where. The road stays maintained; the **two river crossings** close. (The road itself also closes for storms, which is a different thing.)
- ❌ "Cut off for two months" about people. Inuvik has an airport with scheduled flights. Say "cut off **by road**".
- ❌ "Six to eight weeks" as our own number. Ours is about 30 days for light vehicles. The "nine weeks" and "six weeks" belong to CBC and are about grocery freight.
- ❌ "The gap is getting longer." Our data shows it moving later, not growing. The median is 30 days across the whole record and 32 since 2017, which is too small a difference to claim.
- ❌ "Climate change closed the road." Say what the record shows (later ferries, later ice) and quote GNWT and Environment Canada for the cause.
- ❌ "On 17 December the Mackenzie crossing was still closed." Wrong. It was open at 5,000 kg that morning and raised to 10,000 kg that afternoon. The closed record is "Tsiigehtchic Main Ice Crossing", which GNWT and CBC both treat as separate from the Mackenzie crossing.
- ❌ "On 17 December the limits were 5,000 and 10,000 kg" without the hour. They changed that day. Use the three dated steps: 9 Dec, 17 Dec, 21 Dec.
- ❌ "The government closed the gap" in 2013–2016. It nearly did: 4, 1, 7 and 7 days remained.
- ❌ A present-day bridge price. We have only 2002 dollars.
- ❌ "$30 million" for the Arctic Red bridge, or the $163 million total as a hard number. The study contradicts itself there.
- ❌ "The only road to the Arctic Ocean" worldwide. Alaska's Dalton Highway reaches Prudhoe Bay. Say "**Canada's** only public highway to the Arctic Ocean".
- ❌ "Opened in 1978" and "opened in 1979" in the same script. Say "finished in 1978 and officially opened in August 1979".
- ❌ The ferry "drifted six kilometres". That was in a search summary, not in any page we saved.
- ❌ 2022 grocery prices as today's prices.
- ❌ Dwelling on the Lost Patrol. One sentence for the name.

---

## 8. To verify before recording

1. **The Mackenzie crossing's weight limit on recording day.** Checked live on 21 Dec: 10,000 kg. The feed is at drivenwt.ca (now allowed in this environment). The first day each crossing opened this winter is still unknown; GNWT will add it to the workbook after the season.
2. **Spring freight:** whether weight limits are cut before the ice crossings close (likely, unsourced). Until then, credit "six weeks" to CBC.
3. **Inuvik's gas shortage, 2012–13:** we have one CBC line. A second source would let us tell it in more detail.
4. **Is there any newer bridge study?** We found only the 2003 one. Say "the last public estimate we could find".
5. **Traffic counts** on the Dempster (GNWT highway traffic report). Not found yet. Without it, do not say how many vehicles use the crossings.
6. **Mackenzie Valley Highway** as a possible second route north (federal "project of national interest", found by web search only, no page saved). Optional closing line; leave out unless sourced.
7. **Tsiigehtchic during the gap:** no permanent airport [W]. How people and supplies move then is unsourced. Do not describe it.
8. **Population figures** are from Wikipedia quoting the 2021 census. Fine for "about 4,900"; check against Statistics Canada if a single town's number is spoken.
9. Re-run the duplicate and recent-upload checks on publishing day.

---

## 9. Sources (all in `sources/` unless a path is given)

**Government of the Northwest Territories**
- Ferries page, updated 28 Oct 2026 — `gnwt-ferries-2026-12-21.txt`
- Winter roads page, updated 17 Dec 2026 — `gnwt-winter-roads-2026-12-21.txt`
- Ferry historical dates workbook, updated Oct 2026 — `gnwt-ferries-historical-dates-dec2026.xlsx`
- Winter roads and ice crossings historical dates workbook — `gnwt-winter-roads-historical-dates-dec2026.xlsx`
- Inuvik–Tuktoyaktuk Highway project page — `gnwt-ith.txt`
- Dept. of Transportation, *Structural Alternatives Study*, March 2003 — `mvlwb-2010-peel-ferry-structural-alternatives.pdf`
- DriveNWT status snapshot, 17 Dec 2026 — `../04_missing_winter/sources/drivenwt-2026-12-17-winter-status.txt`
- DriveNWT live feed, 21 Dec 2026 — `drivenwt-2026-12-21-jsondata.json`, extract in `drivenwt-2026-12-21-highway8-status.txt`

**CBC North**
- 21 Nov 2013, *Dempster Highway ferries extend season* — `cbc-2013-dempster-ferries-extend-season.txt`
- Nov 2017, *As Inuvik-Tuktoyaktuk Highway opens, will the $300M price tag be worth it?* — `cbc-2017-ith-worth-it.txt`
- 15 Nov 2017, *Historic drive to Tuktoyaktuk marks the opening of the North's newest highway* — `cbc-2017-11-15-ith-opening.txt`
- 18 Dec 2017, *Change in ferry operations, warm weather lead to shipping delays in Mackenzie Delta* — `cbc-2017-ferry-delays-beaufort-delta.txt`
- 10 Oct 2018, *Peel River, Mackenzie River ferries may close before end of October* — `cbc-2018-peel-mackenzie-ferry-closed.txt`
- 16 Mar 2022, the orange's journey to Inuvik — `cbc-2022-orange-journey-inuvik.txt`
- 28 Nov 2025, *Ice crossings on Peel and Mackenzie Rivers affected by above-average fall temperatures* — `cbc-ice-crossings-peel-mackenzie-delayed.txt`
- July 2026, three stories on the Peel ferry — `cbc-2026-07-peel-ferry-floats-free.txt`, `-high-water.txt`, `-back-in-service.txt`

**Other**
- Yukon News, 6 July 2026 — `yukonnews-2026-07-06-peel-ferry.txt`
- My North Now, 21 Oct 2026 (GNWT ferry advisory) — `mynorthnow-2026-10-ferries-to-close.txt`
- Visit Inuvik travel information (older averages) — `visitinuvik-travel-information.txt`
- Wikipedia: Dempster Highway, Inuvik–Tuktoyaktuk Highway, Inuvik, Tuktoyaktuk, Fort McPherson, Tsiigehtchic, Deh Cho Bridge, Tuktoyaktuk Winter Road, Peel River — `wp-*.txt`
