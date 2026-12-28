# Video 4: Canada's Winter Belongs to El Niño. January Could Change That — research dossier

**Researched:** 24 Dec 2026. **Why this topic:** `research/demand_2026-12-23b/REPORT.md`.
**Script:** `SCRIPT.md` (1,451 words, about 8.9 minutes). **For ElevenLabs:** `January_Outlook_Voiceover_Script.docx`.

**Labels**
- **[V]** official page or data saved in `sources/`.
- **[D]** our own calculation. `data/check_script.py` recomputes every spoken number and confirms every quote (48 checks, all pass).
- **[R]** reported by CBC. **[W]** Wikipedia.

**Definitions, used everywhere**
- **Normal:** the 1991–2020 average for the same dates, airport stations.
- **Strong El Niño:** NOAA's Oceanic Niño Index of 1.5 or more. Nine past winters since 1950: 1957–58, 1965–66, 1972–73, 1982–83, 1991–92, 1997–98, 2009–10, 2015–16, 2023–24.
- **Brutal week:** seven days in a row averaging 10 °C or more below normal, in January or February.
- **Prairies:** Calgary, Edmonton, Saskatoon, Regina.

---

## 1. The story in one paragraph

Environment Canada expects a warm winter almost everywhere, because one of the strongest El Niños ever measured is in charge. That is the right bet. But four strong El Niño winters have started about this mild on the Prairies, and only one stayed mild. In January 1998 and January 2024, the West had a week 18 to 19 degrees colder than normal in the middle of a warm winter. When it has happened, it has usually begun between 1 and 11 January. NOAA's model shows little sign of it now. It showed little sign of it at this date in 2023 either.

---

## 2. What the official forecasts say

| Fact | Label | Source |
|---|---|---|
| Environment Canada's December to February map: over 90% odds of warmer than normal across Quebec. Southern Alberta 50–70% | [V] | `eccc_s123pfe1t_cal_comb.gif`, produced 30 Nov 2026 |
| "The big picture is a warmer than normal winter across Canada" (Jennifer Smith). El Niño was "likely a main cause of the extremely warm November" (Bill Merryfield) | [R] | `cbc-2026-12-08-eccc-winter-forecast` |
| "Not an indication to put away the winter jacket by any means" (**Bill Merryfield**. The published video wrongly says Jennifer Smith at 9:07; correction line added to `DESCRIPTION.md` on 28 December) | [R] | same |
| NOAA, 10 Dec: this El Niño "already rivals the strongest events" and should peak in the next month or two. Next update 14 Jan 2027 | [V] | `cpc-enso-disc` |
| Traditional index (ONI) for Sep–Nov 2026: **2.73**, above every winter since 1950 (previous high 2.59, 2015–16) | [V] | `cpc-oni-ascii.txt` |
| NOAA's newer official index (RONI) is 2.15, still below 1982–83, 1997–98 and 2015–16. **So say "by its traditional index"** | [V] | `cpc-roni` |
| NOAA updates its January outlook on **31 December** | [V] | `cpc-30day-disc` |

---

## 3. December so far [D]

First 22 days of December against normal, from Environment Canada's daily files (`data/december_2026.csv`):

| City | 2026 | 1997 | 2023 | 2026 rank since 1950 |
|---|---|---|---|---|
| Vancouver | +1.4 | +0.6 | +2.4 | 19th |
| Calgary | +4.7 | +1.9 | +6.6 | 5th |
| Edmonton | +5.1 | +5.2 | +5.7 | 7th |
| Regina | +5.6 | +5.5 | +7.1 | 4th |
| Winnipeg | +7.1 | +7.4 | +6.3 | 2nd |
| Toronto | +4.6 | +0.4 | +2.9 | 2nd |
| Montréal | +5.1 | −1.5 | +2.0 | 3rd |

---

## 4. The two Januaries

| | January 1998 | January 2024 |
|---|---|---|
| December before (Edmonton) | +7.0 | +6.5 |
| Worst week | Calgary 18.0 below normal, from 6 Jan | Edmonton 19.4 below normal, from 11 Jan |
| Lowest | Edmonton −37.9, Whitehorse −41.7 | Edmonton airport **−45.9, −45.3, −45.1** on 12, 13, 14 Jan [V] |
| February after (Edmonton) | +4.1 | +3.3 |
| Elsewhere | Same week: Ottawa +5.4, Montréal +4.5, and the ice storm of 5–10 Jan [R]. More than 4 million without power [W]; Hydro-Québec says over 3 million. The script says "millions" | Alberta emergency alert, Sat 13 Jan, 6:44 pm. As little as 10 MW in reserve [R] |
| The whole winter | | Warmest on record in Canada, 5.2 °C above average [R] |

The 2024 cold was "an Arctic ridge of high pressure that was pulled down from the Northwest Territories" (Thomas Anderson, Environment Canada) [R].

---

## 5. The pattern [D]

- **Ordinary winters:** 59 of 67 brought the Prairies a brutal week (88%). **Strong El Niño winters:** 5 of 9.
- **When it began:** 1 Jan 1966, 3 Jan 1973, 6 Jan 1998, 11 Jan 2024, and 9 Feb 1958.
- **Started 3 °C+ warm (Dec 1–22):** 1957–58, 1997–98, 2015–16, 2023–24. Only 2015–16 stayed mild. That year the East got it: Toronto −26.3 on 13 Feb, Ottawa −29.6 and Montréal −27.6 on 14 Feb.
- **By city,** strong El Niño winters with a brutal week: Whitehorse 5, Calgary 5, Edmonton 4 of 8, Saskatoon 4, Regina 3, Winnipeg 2, Toronto 1, Ottawa 1, Montréal 0, Vancouver 0, Halifax 0 of 8.

**Does it survive other choices?** Yes. At 8 °C or 12 °C below normal it is still 5 of 9. Since 1981 it is 2 of 6, against 88% of other winters. Against the colder normals of their own time, the 1958, 1966 and 1973 weeks still count.

---

## 6. What NOAA's model shows [D]

We read NOAA's 31-run model (GEFS) directly from its public archive.

**Runs with a brutal Prairie week by 16 January:**

| Run | Runs out of 31 |
|---|---|
| **23 Dec 2026** | **1** |
| 23 Dec 2023 | 3 |
| 28 Dec 2023 | 8 |
| 31 Dec 2023 | 15 |
| 2 Jan 2024 | 11 |
| 4 Jan 2024 | 25 (one week before the worst cold) |

**Polar vortex, 23 Dec 2026 run:** about 155 km/h now. No run breaks it down before mid-January; **15 of 31** do by 26 January.

**Does a broken vortex freeze Canada?** NOAA lists 36 breakdowns between December and February since 1958. Over the following six weeks the Prairies averaged 0.7 °C colder than on the same dates in other winters, a gap that chance could explain about 1 time in 11. Ontario and Quebec: no difference. A brutal Prairie week followed 58% of the time, against 66% without a breakdown. There was none in 1997–98. In 2024 it came on 16 January, after the worst cold.

---

## 7. Keep it honest

- **A deep freeze is not forecast.** The script says so: 1 run in 31.
- Nine winters is a small sample. The script says so.
- Do not say 1998 and 2024 *started most like* this one. On the same dates, 1957–58 and 2015–16 were as close.
- Model forecasts three weeks out are weak. That is the point of section 4.
- Environment Canada's map image may not be free for commercial use. **Redraw it** from the numbers and credit the source.
- No death counts from the ice storm.

**Corrected while researching**
- "40 vortex breakdowns" was a double count. It is 36.
- The first draft used our own cut-off for "strong". It now uses NOAA's.

---

## 8. For the next update

The narration was recorded on 24 December 2026. The steps below are for a follow-up video or a pinned comment after 31 December.


1. `bash data/refresh.sh YYYYMMDD` with the newest complete NOAA run.
2. If the 1-of-31 or 15-of-31 numbers move, update sections 4 and 5 of the script and rebuild.
3. After 31 December, read NOAA's new January outlook and Environment Canada's new map first. If lasting cold is already forecast, the title still works but the opening should say so.
4. `python3 data/check_script.py` must end with ALL GOOD.

**Not reachable:** `www.canada.ca` did not answer automated requests, so the 8 December announcement is quoted through CBC. NOAA's polar vortex blog was archived in June 2025.
