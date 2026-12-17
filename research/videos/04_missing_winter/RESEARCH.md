# Video 2: Canada's missing winter (super El Niño and the North) — research dossier

**Researched:** 16 Dec 2026.
**Source files:** everything cited is saved in `sources/`. Our own climate analysis is in `data/`, and the demand evidence is in `demand/`.

**Labels in this file:**
- **[V]** = verified on a primary or first-hand page saved in `sources/`.
- **[D]** = our own analysis of Environment and Climate Change Canada (ECCC) daily data (`data/`). Reproducible with `data/eccc_fetch.py` and `data/eccc_analyze.py`.
- **[R]** = reported by one news outlet (CBC). Narrate it as "according to…" / "CBC reported…".
- **[W]** = Wikipedia only. Background; narrate with care.

**Not reachable and not worked around:**
- yukon.ca (HTTP 403).
- Springer, the publisher of the 2025 winter-road climate study (bot-check page).
- StatsNWT: its server sends a broken certificate chain, and we don't disable TLS checks.
- NRCan's 2016 report (empty reply).
- GNWT's new site gnwt.ca, which replaced inf.gov.nt.ca (not allowed by this environment yet).

---

## 1. Why this video, why now (demand evidence)

| Signal | Evidence | File |
|---|---|---|
| **People are typing it** | YouTube autocomplete (CA and US): *el nino canada winter · el nino 2026 canada winter · super el nino 2026 canada · el nino western canada · super el nino alberta · el nino bc canada · strongest el nino on record · strongest el nino in 70 years · el nino winter 97*. **"no snow in canada" is the #1 completion for "no snow" in Canada.** Also *where is winter canada* and *canada winter forecast 2026-2027* | `demand/autocomplete_v2.json` |
| **Google Trends, Canada, past 90 days** | "el nino" hit its 90-day high in the week of 2 Dec. "no snow" rose from ~0 to 3–4 since late November. On the same scale, "el nino" is about as searched as "yellowknife". *Relative index; the second request got HTTP 429 and we stopped.* | `demand/trends_ca.json` |
| **Wikipedia** | *2026–2027 El Niño event*: 4,030 views/day in December, up from 2,037 in November; last 7 days 5,114/day. *El Niño*: 324/day in November → 742 in December (last 7 days 985) | `demand/wiki_pageviews_v2.json` |
| **Proven on YouTube in our niche** | *Is Canada About To Face Another Winter Like 1998?* (Sleetly): **1.09M views in 3 weeks**. *The Truth About Canada's Delayed Winter* (Canadian Geography, **1,850 subscribers**): 31K views in 4 days, gaining ~11K/day on 13–15 Dec | `../../demand_2026-12-15/canada_videos.json`, `video_velocity.csv` |
| **The news peg is today** | CBC North, 16 Dec: *Mild weather delays Mackenzie Valley winter road construction*; *N.W.T. government expects to see less snowfall than normal this winter* | `sources/cbc-2026-12-16-*` |

**Competition (from the 15 Dec crawl; no YouTube pages were loaded today after the bot check):**
- Existing videos are national or southern: Sleetly's "1998" angle is the ice storm, and Canadian Geography's is a general "delayed winter" piece.
- We found **no video on what the El Niño is doing to the North:** ice roads, ice bridges, hydro, trappers, resupply. That's our lane (True West Canada: West and North).
- ⚠️ **Before publishing, re-run** `scripts/recent_check.py` and `scripts/title_dupe_check.py` on the final title, once YouTube access is safe again.

---

## 2. The story in one paragraph
In 2026 the Pacific produced what the World Meteorological Organization calls "the strongest El Niño since the start of modern datasets in 1950".
- **It arrived early.** Its warmth reached Canada in November instead of late December.
- **In the North, records fell.** Fort Simpson, N.W.T., had its warmest November in a record going back to 1897. Its average was −6.7 °C, against a normal of −14.5 °C. Our own ranking of ECCC data puts its 1 Oct–15 Dec period at the warmest of 118 seasons since 1897. Yellowknife's is the second-warmest in 84 years.
- **The North runs on frozen water.** Ice roads, ice bridges and frozen lakes are how fuel, groceries, Christmas travellers and trappers move, and they're running late:
  - The Liard River ice crossing opened about a week late.
  - The Mackenzie Valley winter road is behind its average opening. Update 16–17 Dec: the Tulı́t'a–Wrigley stretch opened 16 Dec to light vehicles only; the N'Dulee crossing linking it to the south was still closed.
  - On the snowpack, the government says the snow water equivalent is "well below normal" across most of the Mackenzie basin.
  - The power utility is worried about low water behind the Snare and Bluefish hydro dams, with diesel as the expensive backup.
- **This has happened before, in strong El Niño winters:**
  - Dawson City never got its ice bridge in 2023–24.
  - Yellowknife's Dettah ice road set its latest opening on record in January 2024.
  - A 2010 study of the Tulita–Norman Wells winter road found that all five of its latest openings fell in El Niño winters.
- **The twist:** climate change is the slow push underneath. The North is warming up to four times faster than the global average (GNWT), and the projections point to shorter ice-road seasons. So this El Niño is a preview of more ordinary winters ahead.

---

## 3. Verified fact sheet

### 3.1 The El Niño
| Fact | Source |
|---|---|
| WMO: "It is the strongest El Niño since the start of modern datasets in 1950… we are running out of superlatives" (Secretary-General Celeste Saulo) | [R] CBC climate, `cbc-2026-el-nino-wmo-2027-warmest` |
| WMO: "near-100 per cent certainty" it lasts to March 2027; 80% chance through May; peak expected Dec–Jan | [R] same |
| Onset declared by the WMO on 2 June 2026; classed "very strong" (a "super El Niño") | [W] `wp-2026---2027-el-ni--o-event` |
| NOAA classifies it "very strong" by its RONI index, on par with 1997–98 and 2015–16. **"Mega" and "Godzilla" are not official categories** | [R] CBC `cbc-2026-super-el-nino` |
| ONI three-month average already above the strongest past El Niños at 2.5 °C; Niño 3.4 daily values above 3 °C in late October; NOAA (12 Nov) gave ~60% odds of it beating every El Niño since 1950 | [R] same |
| What an El Niño is: unusually warm surface water in the central and eastern tropical Pacific, which changes weather patterns around the world; recurs every 2–7 years | [R] CBC/ECCC `cbc-2026-eccc-winter-forecast` |
| ECCC (Merryfield): its "exceptional strength and early development" brought its warming "unusually early", likely "a main cause of the extremely warm November just experienced across Canada, with December shaping up similarly" | [R] same |
| Normally, El Niño's influence on the North is felt starting in **late December**; this year it came early | [R] CBC North `cbc-2026-12-territories-warm-november` |
| November 2026 was the warmest November on record globally, **2.05 °C above pre-industrial**: the first month ever over 2 °C. Canada was a hotspot, with parts about 5 °C above normal | [R] CBC `cbc-2026-warmest-november-ever` |
| Climate change link: Canada's Changing Climate Report 2026 has medium confidence that El Niño-related swings have been larger since 1950, but **low confidence that this is due to humans**. Warming makes El Niño's effects worse ("double whammy", David Phillips) | [R] CBC `cbc-2026-super-el-nino` |

### 3.2 The North this autumn: records (our analysis of ECCC data) [D]
Rankings use each town's spliced daily record (`data/eccc_ranking.txt`, `data/chart_autumn_temps.csv`).

| Town | November 2026 mean | Normal (1991–2020) | Rank | 1 Oct–15 Dec 2026 mean | Normal | Rank |
|---|---|---|---|---|---|---|
| **Fort Simpson, NWT** | **−6.7 °C** | −14.5 °C | **warmest of 118 Novembers since 1897** | **−5.5 °C** | −10.3 °C | **warmest of 118** |
| **Yellowknife, NWT** | −6.2 °C | −12.6 °C | 2nd of 84 (after 1983) | −4.8 °C | −9.5 °C | **2nd of 83** (after 1998) |
| Dawson, Yukon | −8.4 °C | −17.5 °C | 4th of 126 | −6.9 °C | −12.9 °C | 5th of 125 |

- **Cross-check:** ECCC told CBC that Fort Simpson's November averaged −6.8 °C against a normal of −14.5 °C. That matches ours within 0.1 °C. CBC/ECCC also list record-warm Novembers at **Mayo and Faro (Yukon), and Fort Smith and Fort Simpson (NWT)** [R].
- **Warmer than past super El Niños:** Fort Simpson's November averaged −11.2 °C in 1997 and −10.1 °C in 2023; this year it was −6.7 °C. That fits the "unusually early arrival".
- **Method caveats:**
  - Each record joins several stations at the same town (the old town site, then the airport); a station is used only on days the earlier one has no data.
  - A season counts only if ≥90% of its days have data.
  - 1991–2020 normals are our own averages from the same files, not ECCC's official normals. They agree with the official Fort Simpson normal (−14.5 °C).
  - Seasons missing since 1940: Yellowknife 1945 and 1993; Fort Simpson 1963 and 1979; Dawson 1953 and 1979.
- **Snow on the ground (careful):** on 15 Dec it was **23 cm at Yellowknife and 26 cm at Fort Simpson, close to recent years** [D]. So **don't say "no snow" for those towns.**
  - The low-snow story is the basin-wide **snow water equivalent** ("well below normal", GNWT bulletin via CBC) and specific places: Tulita reported **~15 cm instead of 30+** [R]; Dawson's Andrew Robinson said "hardly any snow" [R].

### 3.3 What it is doing on the ground (December 2026)
| Fact | Source |
|---|---|
| **Liard River ice crossing** opened the weekend of 12–13 Dec, **about a week later than its usual 4 Dec** | [R] CBC 16 Dec `cbc-2026-12-16-mackenzie-winter-road-delay` |
| **Mackenzie Valley winter road:** the segments between Wrigley and Fort Good Hope typically open **16–21 Dec** (5-year average); "we are already behind the average opening dates" (Henry Thompson, GNWT Infrastructure). The region **hasn't seen a start this delayed in 5–10 years** | [R] same |
| Temperatures swinging from **−18 °C to −6 °C and back within days** make the opening impossible to predict | [R] same |
| **Ndulee crossing closed; work on the Tulı́t'a and Délı̨nę ice crossings had not started** because river conditions are unsafe | [R] same |
| **Update, 16 Dec (CBC, article updated 22:32 UTC):** "the department opened the winter road from Tulı́t'a and sections leading south on Wednesday, the Ndulee ice crossing remains closed" | [R] same |
| **DriveNWT, 17 Dec:** Wrigley – Délı̨nę Junction (221.6 km) and Délı̨nę Junction – Tulita (21.1 km) open, **weight maximum 5,000 kg**; N'Dulee crossing (Hwy 1 km 552) closed; Tulita Mackenzie crossing, Tulita – Norman Wells, Norman Wells – Fort Good Hope and the Délı̨nę access road closed; Liard crossing open at 5,000 kg | [V] `sources/drivenwt-2026-12-17-*` |
| **GNWT 5-year average openings:** Wrigley to Tulita 14 Dec; N'Dulee crossing 13 Dec; Liard crossing 2 Dec; Tulita to Norman Wells 21 Dec; Norman Wells to Fort Good Hope 20 Dec; Délı̨nę road 6 Jan (page updated 19 Nov 2025) | [V] `sources/gnwt-winter-roads-2026-12-17.html` |
| **Dawson:** 511 Yukon lists the Yukon River Ice Bridge "Closed For Season", unchanged since 16 Apr 2026, so it hadn't opened as of 17 Dec | [V] `sources/511yukon-2026-12-17-ferryterminals.json` |
| Tulı́t'a resident Gordon Yakeleya: open water on the Mackenzie and Great Bear rivers; Christmas travel and January bulk grocery runs on hold; snowpack ~15 cm instead of 30+ | [R] same |
| GNWT fuel services resupply **4 Mackenzie Valley communities** by winter road, January–April. If the window is cut, missed deliveries move to the summer barge, and **airlifting is "a last resort"** | [R] same |
| **Last time this mattered:** low water cancelled the 2024 summer barges to the Sahtu, so in early 2025 the winter road carried **9.6+ million litres** of fuel to 8 communities: 7.3M L diesel, 2.1M L gasoline, 200K L jet fuel, on **231 fuel trucks**; "more than four times the usual amount" | [R] CBC 2025 `cbc-2025-winter-road-resupply-numbers` |
| Ottawa has committed **$3.1 billion** to the Mackenzie Valley Highway, but it is years from done | [R] CBC 16 Dec |
| **Snowpack:** GNWT's water bulletin says the snow water equivalent as of 3 Dec is "well below normal" across most of the Mackenzie River basin. Warmer and less snow is expected through January, particularly in the Sahtu, Dehcho and South Slave | [R] CBC `cbc-2026-12-16-nwt-less-snow` (the bulletin itself is on gnwt.ca, not reachable here) |
| Fort Smith, Hay River, Fort Simpson and Norman Wells set **record temperature highs** in November; Fort Liard, Fort Simpson and Yellowknife had well-below-average November snowfall | [R] same |
| **Hydro:** NTPC says water feeding the **Snare and Bluefish** hydro systems, which "keep the lights on for much of the North Slave" (CBC's wording; we haven't separately verified which towns), is low; "the backup source is diesel, which obviously is more expensive" (Doug Prendergast) | [R] same |
| Risk carries into spring: lower water and flows at breakup; "the risk of ice jams doesn't go away just because water levels are low" (Benjamin Fisher, GNWT hydrologist) | [R] same |
| **November:** Yellowknife's Stephen Purcell **kayaked onto Great Slave Lake to set gillnets**, which he had never done in November. Lakes and rivers from Yellowknife to Fort Smith were still open | [R] CBC `cbc-2026-11-mild-fishers-trappers` |
| **Trappers:** Richard Mercredi (Fort Smith): the Slave River was still open and he couldn't reach his cabin; "never seen temperatures this warm, this late"; possibly lower-quality furs | [R] same |
| GNWT Infrastructure: "Warmer-than-normal temperatures could result in a shorter operating season"; more ice monitoring and inspections | [R] same |
| ECCC forecast: the territory could be up to **6 °C warmer than normal** this winter; Merryfield: "shorter-than-normal season" for winter transportation | [R] `cbc-2026-12-territories-warm-november`, `cbc-2026-eccc-winter-forecast` |
| ECCC (Markovic): "more than 90 per cent confident that it will be warmer than normal" in the territories | [R] `cbc-2026-el-nino-warmer-winter-nwt` |
| Not every day is mild: Yellowknife's daily means were **−13 °C to −21 °C on 10–15 Dec** [D]. ECCC: "Cold snaps are still very much part of the picture" | [D] ECCC daily file; [R] CBC |

### 3.4 Western Canada (for one short section)
| Fact | Source |
|---|---|
| Alberta: ECCC forecasts Jan–Mar precipitation **40–60% below normal**. Snow water equivalent could be **>50% below normal** in parts of southeastern Alberta and **~90% below** near the mountains, Mar–May | [R] CBC Calgary `cbc-2026-12-16-alberta-low-precip` |
| Irrigators aren't worried yet: "Nobody's ever lost a crop in December" (Richard Phillips); reservoirs are strong after three good years | [R] same |
| BC south coast: wetter than normal, with more rain than snow at low elevations and "less reliable snowpack"; affects mountain-pass travel and ski seasons | [R] `cbc-2026-eccc-winter-forecast` |
| Phillips (ECCC): less snow could mean spring drought risk and **an earlier wildfire season** | [R] `cbc-2026-super-el-nino` |
| Winnipeg's November was its **2nd-warmest in 150 years** | [R] headline in `cbc-2026-eccc-winter-forecast` (link text only; don't narrate without the article) |

### 3.5 Precedents: the El Niño winters before
| Fact | Source |
|---|---|
| **2023–24** (a "strong" El Niño, 5th most powerful on record [W]): **Dawson City never got its ice bridge.** Open water stayed at the crossing because of "temperature fluctuations and an upstream ice jam". Crews need **about 10 days of ice coverage** to start building | [V/R] CBC 2024 `cbc-2024-no-dawson-ice-bridge`; [W] `wp-2023---2024-el-ni--o-event` |
| In Nov 2023, West Dawson resident George Filipovic had **about 10 days of food left**; people walked an unsanctioned trail across the river | [R] CBC `cbc-2023-12-west-dawson-supplies` |
| An earlier $120,000 Yukon experiment spraying water on the river to build ice "didn't work" | [R] CBC 2024 |
| **Jan 2024:** Yellowknife's **Dettah ice road** set its **latest opening on record**; construction began 25 Jan (the previous record was 11 Jan, in 2000, 2019 and 2020). The cause was a very warm December, then cold below −35 °C that stopped the ice-measuring instruments. On 2 Jan the ice was only 18–25 cm, against the 33–34 cm needed to start | [R] CBC `cbc-2024-01-dettah-latest-opening`, `cbc-2024-01-dettah-good-pace` |
| **The science:** Knowland, Gyakum and Lin (2010), *Arctic* 63(2):227–239, studied the Tulita–Norman Wells winter road (average opening 7 Jan, 1982–83 to 2006–07). **All five extreme late openings (1982–83, 1986–87, 1994–95, 1997–98, 2002–03) were El Niño winters.** But **three of the five extreme early openings were also El Niño seasons**, so El Niño raises the odds; it doesn't decide the outcome | [V] `sources/arctic-2010-norman-wells-winter-road.pdf` (abstract and Table 1) |
| In 1997–98 (the previous record super El Niño), there was **not a single day below −30 °C at Norman Wells** from 1 Nov to 15 Dec; the road opened 23 Jan 1998 | [V] same paper |
| Last winter (2025–26) was the opposite: one of the coldest this century in the NWT; Yellowknife's Dec–Feb averaged **−26.9 °C** (19th-coldest in 84 years); the Dettah ice road opened 21 Dec and closed 11 days late | [R] CBC `cbc-2026-cold-winter-roads-open-longer` |
| **Jan 2026, Nunavut:** temperatures "more than 30 degrees above normal"; 8 °C and rain in Pangnirtung on 4 Jan; people dug clams in January. It's on ECCC's **top 10 weather events of 2026**, and a January record was set at the northernmost station (1.8 °C) | [R] CBC `cbc-2026-eastern-arctic-warm-wet-weird`, `cbc-2026-12-15-top10-weather-2026` |

### 3.5b The government's own record: opening dates 1993/94–2023/24 [V]+[D]
Source: GNWT workbook *NWT Winter Roads, Ice Roads, and Ice Crossings – Historical Open and Close Dates* (last updated 31 Jan 2025; seasons 1993/94–2023/24), `sources/gnwt-winter-roads-open-close-dates.xlsx`. Parsed in `data/gnwt_winter_road_dates.json`. The deltas below are our own arithmetic against each road's 31-season median.

| Road / crossing | Median opening | 1997–98 (super El Niño) | 2015–16 (very strong) | 2023–24 (strong) |
|---|---|---|---|---|
| Wrigley–Tulı́t'a winter road | 20 Dec | **+48 days** | −2 | 0 |
| Tulı́t'a–Norman Wells | 23 Dec | **+30** (latest on record) | −2 | −4 |
| Norman Wells–Fort Good Hope | 22 Dec | +22 | −2 | −4 |
| Sambaa K'e winter road | 21 Dec | **+32** (latest) | 0 | −2 |
| Aklavik ice road | 22 Dec | **+35** (latest) | −11 | +21 |
| Mackenzie crossing at Camsell Bend | 14 Dec | **+29** (latest) | +2 | +5 |
| **Liard River crossing at Fort Simpson** | 27 Nov | 0 | +13 | **+32 (latest: 29 Dec 2023)** |
| **Dettah ice road** (Yellowknife) | 21 Dec | −3 | +12 | **+38 (latest)** |
| **Tibbitt–Contwoyto** (diamond-mine road) | 30 Jan | −11 | +10 | **+13 (latest)** |

**Read (narrate carefully):**
- **Every strong El Niño winter delayed some roads, but not the same ones.**
  - In 1997–98 the Mackenzie Valley roads were 3–7 weeks late.
  - In 2023–24 the Mackenzie Valley roads opened on time, while the Liard crossing, the Dettah ice road and the diamond-mine road all set their latest openings in 31 seasons.
- **This year's Liard crossing** opened the weekend of 12–13 Dec (CBC). That is later than 28 of the 30 seasons with a recorded opening. Only two seasons opened later: 2023–24 (29 Dec) and 1993–94 (14 Dec).
  - The workbook does not include 2024–25 or 2025–26, so say "**one of the latest openings since the 1990s**", not "the latest ever".
- CBC's "usual opening of Dec. 4" is GNWT's recent average. The 31-season median is 27 Nov.
- **Note:** in 2023–24 the *Mackenzie Valley* road was not late. The late openings that year were Dettah, Liard, Aklavik and the Tibbitt–Contwoyto road.

### 3.6 The long trend (climate change)
| Fact | Source |
|---|---|
| "We're seeing impacts up to four times more than the global average in the North" (Cory Doll, GNWT ECC); shorter ice-road seasons named as a northern impact | [R] CBC `cbc-2026-el-nino-warmer-winter-nwt` |
| Yukon winter temperatures have risen **more than 6 °C since the mid-1900s**; Yukon is "one of the fastest-warming regions… in the entire world" (Merryfield, ECCC) | [R] CBC `cbc-2026-12-territories-warm-november` |
| Federal report: the territories can expect warming of 5–10 °C (CBC's wording; no scenario or date given, so **don't narrate the number** without the report) | [R] same article as Doll |
| Projections (not verified here; abstracts only via search): a 2026 *Cold Regions Science and Technology* study of the Tibbitt–Contwoyto road says its viable period will be "limited between 2040 and 2060"; a 2025 *Climatic Change* study projects 2–21 fewer operating days by 2095, depending on the scenario. A conference study of NWT records found **6 of 10 roads showed lengthening, not shortening, seasons**, so the history is mixed | ⚠️ Unverified. Mention only as "studies project…" after reading the full papers; we did not get past the publishers' pages |

---

## 4. Story outline (about 14–16 minutes)
1. **Cold open (0:00–0:45):** Yellowknife man kayaking on Great Slave Lake in November to set nets. "Up here, that's not supposed to be possible." Then: Fort Simpson's warmest November since 1897.
2. **What's going on (0:45–3:30):** the strongest El Niño since 1950, explained simply with a map of the warm Pacific (NASA imagery). How the jet stream carries the warmth north. Why it arrived early. Myth-check: "Godzilla" and "mega" aren't official.
3. **Why the North needs winter (3:30–6:00):** frozen water as infrastructure. Ice roads, ice bridges, the Mackenzie Valley winter road, fuel resupply. The 2025 numbers: 9.6M litres and 231 trucks.
4. **This December, place by place (6:00–10:00):**
   - The Liard crossing a week late.
   - The Mackenzie road with no date; Tulı́t'a and Délı̨nę crossings not started; Christmas travel on hold.
   - Snare/Bluefish hydro and diesel.
   - Trappers and open rivers.
   - Dawson: in the snowpack and temperature data so far; ice bridge status unknown (verify before narrating).
5. **We've seen this before (10:00–12:30):** the 2023–24 Dawson ice bridge that never came; the Dettah record; the 2010 study (all five late openings were El Niño years, with the honest caveat); 1997–98 at Norman Wells.
6. **Western Canada (12:30–13:30):** Alberta's dry outlook, BC's rain-not-snow, an earlier wildfire risk.
7. **The bigger picture (13:30–15:00):** El Niño fades by spring (and La Niña may follow), but the North is warming up to 4× faster. Ice-road seasons are already shifting. The $3.1B highway. What to watch in January.
8. **Close:** return to the kayak, and the question of what counts as "normal" winter.

## 5. Visual plan (all licence-clean)
- **Our own charts from ECCC data:**
  - Fort Simpson November mean, 1897–2026, with 2026 highlighted.
  - Yellowknife's autumn ranking.
  - The three-town table.
- **NASA El Niño SST imagery** (images-api.nasa.gov; public domain). Check each image's credit line.
- **Maps** (our own, as in video 1): the Mackenzie Valley winter road; Liard, Ndulee, Tulı́t'a and Délı̨nę crossings; Dawson; the Snare system.
- **Wikimedia Commons photos:** the Mackenzie River, Fort Simpson, Dawson City and the Yukon River in winter, the Dettah ice road, Snare hydro (search with the existing `scripts/commons_images.py`). CBC photos **cannot** be used.

## 6. Title options (≤100 characters; built on autocomplete phrases)
1. **Super El Niño 2026: Why Canada's Winter Is Missing, and Why the North Feels It First** (85). Hits *super el nino 2026*, *canada winter*.
2. **The Strongest El Niño on Record Is Here. Canada's North Just Had Its Warmest November Since 1897** (96). Specific record plus *strongest el nino on record*.
3. **Where Is Winter? The Super El Niño Is Delaying Canada's Ice Roads** (65). *where is winter canada*, *ice roads*.

**Recommendation:** #2 for the evidence-led True West style, or #1 for search. Run the duplicate check first.
- **Thumbnail:** open water and an empty ice-road sign, with the text "WHERE'S WINTER?". Or a red-hot Pacific map with a snowless Yellowknife.

## 7. Don't-say list
- Don't say "**no snow**" in Yellowknife or Fort Simpson: snow on the ground on 15 Dec was near recent years.
- Don't say El Niño "**causes**" late ice roads every time: the 2010 study shows it raises the odds, and 3 of the 5 earliest openings were also El Niño years.
- Don't say climate change is making El Niños stronger: ECCC's report gives that **low confidence**.
- Don't call "Godzilla" or "mega" El Niño official terms.
- Don't link the **Rankin Inlet** blackouts to warmth: CBC reports generator failures.
- Don't narrate the projection numbers (2040–2060, 2–21 days) until the full papers are read.
- Dawson's 2026–27 ice bridge status is **unknown** (yukon.ca blocked; no news found). Check it the day before recording.

## 8. To verify before recording
- [x] The Mackenzie Valley winter road and Tulı́t'a/Délı̨nę crossing status. Checked 17 Dec on DriveNWT and CBC: Tulita–Wrigley opened 16 Dec (light vehicles); N'Dulee, Tulita and Délı̨nę crossings closed. **Check again on recording day.**
- [x] Dawson ice bridge 2026–27 status. 511 Yukon, 17 Dec: "Closed For Season" (not yet opened).
- [ ] Re-run `data/eccc_fetch.py` and `data/eccc_analyze.py` to update the ranks through the latest date.
- [ ] Read the GNWT December water bulletin directly (gnwt.ca is now allowed; the bulletin URL wasn't found yet).
- [ ] Ask GNWT/StatsNWT for the 2024–25 and 2025–26 rows of the open/close workbook.
- [ ] YouTube competition and title-duplicate check (when it's safe to load YouTube again).
