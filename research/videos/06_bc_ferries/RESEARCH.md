# Video 4: Why BC Ferries Keeps Breaking Down — research dossier

**Researched:** 22–23 Dec 2026.
**Title:** *Why BC Ferries Keeps Breaking Down* (34 characters)
**Thumbnail:** the real 1980 photo of a BC ferry lying on her side, text **STILL SAILING** (`thumbnail/mock_A_still_sailing.jpg`)
**Length:** 10–11 minutes, about 1,700 words (your narrator ran at 163 words a minute on the Dempster video).
**Publish:** as soon as it is ready. Ferry news is on the air this week.

**Labels**
- **[V]** verified in a primary document saved in `sources/primary/`. `data/verify_quotes.py` checks 35 key quotes and prints the PDF page (35 of 35 found, `data/quote_locations.csv`).
- **[D]** our own arithmetic on those documents (`data/build_data.py`). It reproduces both published yearly totals exactly.
- **[R]** reported by a news outlet. Narrate as "CBC reported…".
- **[S]** seen only in search-result excerpts, page not opened. Confirm before it goes in the script.
- **[W]** Wikipedia only.

---

## 1. The story in one paragraph

BC Ferries has 11 big ships and, in summer, 11 jobs for them. There is no spare. So when one breaks, a whole route empties out. Six of the 11 are 45 or older, but age is not the full answer: the company's own chart shows most of its 50-year-old ships miss about as few days as its 18-year-old ones. The missing piece is the twelfth ship. An expert complained about it on television in **1990**. The company asked for it in 2024. The regulator agreed it would help, and refused it as too expensive for now. In September 2026 the company's new long-term plan **dropped it altogether**.

---

## 2. The opening (this is what earns the click)

> A BC ferry lies on her side in a dry dock in 1980. A support beam had failed. The engine room flooded and a small fire broke out. **On 23 December 2026 she left Nanaimo for Vancouver at 9:01 in the morning. One minute late.**

| Fact | Label | Source |
|---|---|---|
| 1980: the *Queen of Coquitlam* "crashed onto its side when a support beam failed. As a result, the engine room and the drydock were flooded, a small fire broke out and the ship leaned heavily against the dock wall" | [V] | BC Ferries application, Dec 2024, PDF p. 124 |
| Date 19 Oct 1980, about $3 million damage | [W] | `wp-c-class.txt` |
| No injuries reported in anything we found | [S] | search, 23 Dec |
| 23 Dec 2026: sailed Duke Point 9:00 (actual 9:01, arrived 10:56), Tsawwassen 11:30 (11:33), Duke Point 2:00 (2:00) | [V] | BC Ferries live departures page, saved 3:58 pm that day |
| She is due to retire in September 2030 | [V] | BC Ferries project page |

The photo caption and Wikipedia blame a leak; the company says a support beam. **Use the company's version.**

---

## 3. What we found in the numbers

### Ship breakdowns only (docks, weather and crew excluded) [D]

| Three months ending | Sailings cancelled because a ship broke | Of which the four busiest routes |
|---|---|---|
| Jun 2025 | 79 | 38 |
| Sep 2025 | 84 | 44 |
| Dec 2025 | 55 | 6 |
| Mar 2026 | 191 | 126 |
| **Year to March 2026** | **409** | **214** |
| **Jun 2026 (three months)** | **718** | **298** |

- **Three months of 2026 lost more sailings to broken ships than the whole year before.** About eight a day, up from about one.
- BC Ferries' annual report had just celebrated technical cancellations being "down 42%" [V, annual report p. 20]. The next quarter erased it.
- Including dock faults: 820 against 99 a year earlier. July to September: 253 against 94. Six months: **1,073 against 193** [V, company reports].
- **Who has reported this:** the ferry workers' union published the six-month jump on 7 Dec 2026 [S]. We found no news story on it, and nobody making the "three months beat a year" comparison.

### Longer view

| | 2017 | 2022 | 2024 | 2025 |
|---|---|---|---|---|
| Tsawwassen–Swartz Bay sailings cancelled for mechanical reasons (fiscal years) [R, CBC 14 May 2026; 2025 also V] | 0 | 47 | 151 | **535** |

All causes, whole system [V]: 1,511 (FY2020), 1,994, 2,099, 2,886, 2,331, 2,809 (FY2025), 1,432 (FY2026).

### What broke in spring 2026
- **Easter Sunday, 5 April:** the *Queen of Surrey* (1981) came back from her refit and lasted about 40 minutes before a steering panel fault [S, Global News].
- The *Spirit of Vancouver Island* (1994) was out with a generator fault the same weekend [V, BC Ferries release].
- **A tire** wrapped around the propeller of the Thetis–Penelakut ferry: three days with no regular ferry [S, CHEK].
- The *Island Discovery* (built 2019) lost propulsion near Texada [R, CBC]. The Denman cable ferry (2015) had a cable fault [S, CHEK].

So it was not only old ships, and some of it was bad luck. **Say so.**

---

## 4. The 1964 ship: *Queen of New Westminster*

| Fact | Label | Source |
|---|---|---|
| Built in Victoria, in service 1964. One of seven sisters; the other six are gone (five scrapped, one laid up) | [V]/[W] | application App. B; `wp-v-class.txt` |
| **1973:** cut in half and stretched with a 25-metre midsection | [V] | application p. 133 |
| **1991:** raised, a new 3-metre-high car deck added, new engines | [V] | same |
| **2008:** rebuilt "to keep it in service until at least 2021" | [V] | p. 134 |
| **2023:** life extended again "to delay retirement" | [V] | p. 134 |
| **3 Sept 2024:** a propeller broke off near Tsawwassen. About 4,500 kg, found on the seabed; about 800 litres of oil lost | [R] | CBC, Sept 2024 |
| Cause: the propeller shaft failed from structural fatigue. Out nearly 200 days, back 14 March 2025. $5.5 M in unplanned repairs plus an estimated $8.5 M in lost revenue | [V] | BC Ferries release, 13 Mar 2025 |
| **2026:** gearbox trouble 20 March (one-hour delay); pitch control 24 March (four sailings cancelled); propulsion 15 Sept (two sailings cancelled) | [S] | Mission City Record, Times Colonist, CHEK |
| On the schedule on 23 Dec 2026: eight sailings, the last two cancelled for wind | [V] | live departures page |
| Due to retire October 2030, aged 66 | [V] | project page |

**Best chart in the file (company filing, p. 21):** days of service lost per year by ship, 2018–2026. The 1964 ship sits alone at about **17**. Every other ship, including the 50-year-olds, is at about **3 or fewer**. Be fair: most of that 17 is the one lost propeller.

---

## 5. The twist: it is the missing spare

| When | What happened | Label |
|---|---|---|
| **1990** | A UBC expert on CBC: "They don't even have the backups, if one were to break down." | [R] CBC, 11 May 2026 |
| **Previous plan** (for 2024–28) | Seven new ships, taking the big fleet from 11 to 12 | [V] filing p. 96 |
| **Dec 2024** | "The Company's 11 major vessels are fully utilized throughout the peak season without any backup available in the event of an unplanned outage." It asks for five ships now, one of them the extra | [V] application p. 43 |
| **Mar 2025** | The regulator approves four. The Commissioner **agrees** a relief ship "would improve resiliency… and reduce the risk of lengthy service disruptions", but says it would be "underutilized except for peak season" and "unreasonably expensive". The regulator's own consultants called it "a valuable 'insurance policy'" | [V] Order 25-01 pp. 18, 20; consultants p. 34 |
| At that point | Every option on the table still reached 12 ships by 2037 | [V] Order p. 12 |
| **Easter 2026** | BC Ferries: "This is exactly the kind of situation where having more backup capacity would make a difference." | [V] release |
| **May 2026** | Head of fleet maintenance: "Right now, we do not have any redundancy in our system." | [R] CBC |
| **30 Sept 2026** | The new plan has "only 6 ships being proposed". The twelfth ship is gone, and so is the berth meant for it | [V] filing p. 96 |

The same filing says it cut or delayed **more than $3 billion**. The public copy has a table listing the cuts. **Every row is blank, redacted** (p. 140). Great shot.

BC Ferries' website still says it wants the extra ship later. Mention that.

---

## 6. Why the replacements are late

| Fact | Label |
|---|---|
| 1958 strikes led the province to start its own ferries in 1960. It built 12 big ships in the first 21 years, and only five that lasted in the 45 years since | [R] CBC |
| **The fast ferries:** three ships announced in 1994 at $210 M, about $460 M in the end, sold at auction in 2003 for about $19 M | [R] CBC |
| **They are being scrapped in Egypt now** (Shippax and Baird Maritime, Oct 2026). The 1964 ship outlived them | [S] |
| Newest big ship: 2008 | [V] |
| In 2018 the first replacement was due in **2024**. The project was paused in the pandemic. In 2024 the old ship lost her propeller instead | [R] CBC; [V] project page |
| Four ships ordered May 2025 from China Merchants Industry Weihai: up to 2,100 people and 360 vehicles each. First in 2029, all four by 2031 | [V] company report, 24 Nov 2026 |
| Two Canadian yards qualified, none submitted a bid | [R] CBC |
| The price has not been disclosed. A $1 B federal-bank loan covers part of the ships and the charging equipment | [R] CBC |
| **The new BC government has ordered a review.** Premier Lorne Doerkson's letter to the transport minister, 24 Nov 2026: "Review current fleet renewal contracts and launch a BC Ferries Fleet Renewal Strategy to direct ferry and vessel-production work to B.C." It also orders "an independent review" of BC Ferries' costs, executive pay and governance, and a "Passenger Charter of Rights with clear standards for reliability". **It cancels nothing and does not name China. Say it that way** | [V] `mandate_letter_2026-11-24.pdf` |
| Used ships? The company looked and found none that fit without major spending | [V] Easter release |

### Money [V, filing pp. 6–7]
- Debt could go from about $2 billion to over $4 billion by 2032.
- In 2022 the regulator forecast fares rising **9.2% a year** (about 42% over four years). The province put in $500 million and the cap became 3.2%. That money ends **31 March 2028**.
- Fares already cover 63% of revenue.

---

## 7. Structure

| Time | Beat | Picture |
|---|---|---|
| 0:00 | The ferry that fell over in 1980 and sailed this week. 50 years old, and not even the oldest | 1980 photo, live schedule |
| 0:45 | The "strong year", then the worst spring: 718 against 409. The 40-minute repair, the tire | Bar chart, map of routes |
| 2:15 | The 1964 ship: cut, stretched, raised. Six sisters gone. The propeller on the seabed | 1971 against 2018 photo, animated hull |
| 4:00 | **Turn:** the company's own chart says age is not the answer | Dot chart |
| 4:45 | 11 ships, 11 jobs, no spare. 1990 quote. Asked, refused, dropped. The blank table | Fleet board with 11 ships |
| 6:30 | Why so late: fast ferries, 2018 plan, pandemic | Fast ferry photos |
| 8:00 | The new ships, the review, the bill | Timeline to 2031 |
| 9:30 | What changes and when. Comments to the regulator are open until **28 Feb 2027** [V]. End on the 9:00 sailing | Schedule again |

**Question for the comments:** "What is the longest you have waited for a ferry?"

---

## 8. Keep it fair

- Even in the bad quarter **98.2% of sailings ran**. Say it.
- **Do not** say the refused ship caused the 2026 cancellations. It would not have arrived before 2029.
- **Do not** say "second-oldest fleet in the world" without the limit. The comparison (Clarksons, July 2026) covers 24 large Western and Australasian operators; only Washington State's fleet is older.
- 820 includes docks. **718 is ships.** Some of the 718 was debris, not age.
- Do not state a price for the new ships. CBC's $1.6 B estimate was disputed by the company.
- CBC says 10 big ships; the company's filings say **11**. Use 11.
- 26 Nov 2026: the 1964 ship's cancellations were **wind**, not a breakdown.
- Leave out the fatal accidents (1970, 1985, 1992). Channel rule.
- The election and the China contract: what was decided and when, no side taken.
- Newer ships fail too: the *Coastal Renaissance* (2007) was out seven months in 2023–24 [S].

---

## 9. Photos

36 usable photos: public domain, CC0, CC BY, CC BY-SA, and one attribution-only licence. All allow commercial use: `photos/shortlist.csv` (author, licence, date, required label), `photos/contact_sheet.jpg`.

- The thumbnail photo is by Commons user Jimpilch, "own work", CC BY-SA 4.0, 1800 × 1200. Credit it in the description.
- ⚠️ **That is this user's only upload, so nobody can confirm from Commons that they took it.** The scan marks and the caption fit someone who was there, but that is not proof. Reverse image search first. If it appears elsewhere under another name, drop it from the video **and** the thumbnail.
- **Backup thumbnail:** `thumbnail/backup_built_in_1964.jpg`, from Ryan Sharpe's 2018 photo (a regular Commons photographer with camera data).
- The propeller close-ups show a **newer BC Ferries ship being built in Germany**. Label them.
- Two fast-ferry photos carry conflicting dates. No year on screen for those.
- No CBC pictures, no AI images.

---

## 10. Why this one, and what could still go wrong

**For it**
- 461 videos from 21 small Canadian channels: busy BC and Alberta places have a median of 9,950 views; the Far North, our subject so far, 584.
- The closest channel to ours (about 2,100 subscribers) got 243K in 7 days on a BC highway and 65K on an old Vancouver tunnel. It has not covered ferries.
- Explainers on BC Ferries: CBC 72.6K (7 months), History of British Columbia 103K (1 year). No recent documentary from a small channel. An explainer on why there is no bridge to Vancouver Island got 33.7K in its first month (The Hidden Provinces).
- Nobody has used the 1980 photo or this angle. Of 2,943 titles collected, the closest is a three-year-old rant, "Why BC Ferries is RABBISH!!!" (3,927 views).

**Against it**
- A breakout cannot be promised. Of new channels whose first three videos stayed under 2,000 views, about 5% later passed 50K.
- That rival publishes every one or two days and could cover ferries at any time.
- Ferry news fades after the holidays.

**Second title to test:** *Why BC Ferries Has No Spare Ship*.

### Reconfirmed, 23 Dec evening (tried to beat it, could not)

23 new searches, 866 videos (`../../demand_2026-12-23/recheck.py`). Recent, 5–60 minutes, news channels removed:

| Topic | Best recent result | Why it loses |
|---|---|---|
| Coquihalla Highway | 243K in 7 days | Northbound Geo has just done it |
| Bridge to Vancouver Island | 1.28M in a month (MegaBuilds) | Copies since got 3 to 716 views; one reached 33K |
| Okanagan / Kelowna | 116K | Crowded: 17 recent videos |
| Vancouver tunnel | 66K, then 16K | Four recent videos, two from the same rival |
| Deerfoot Trail, Calgary | 49K | One good video three weeks ago; the rest got 284 to 497. No strong story |
| **BC Ferries** | **None in 45 days** | Open, but **unproven**: no small channel has a recent hit on it |

- **Honest odds.** 82 videos from the four tiny channels closest to ours (163 to 2,110 subscribers): half got under 4,700 views, 23% passed 20K, 11% passed 50K (`odds.py`). Our own three have 143, 456 and 923, so ours may do worse.
- **Same story, two titles.** On the Vancouver tunnel: a 19-minute video with a long money-and-dates title got 809 views; a 10-minute "Why Vancouver Can't Replace a 67-Year-Old Tunnel" got 66K. One pair is not proof, but it fits our title and length.
- **"Why" titles held up without that rival:** in the other three channels 47% of them passed 20K, against 12% of other titles (15 and 59 videos). Caution: 14 of the 15 come from one channel, Canada Recharted.
- **Use the bridge audience.** Spend 15 seconds on "why not a bridge?" (strait up to 365 m deep, soft seabed up to 450 m thick [W]) and name Vancouver Island in the description.
- Nobody types "why bc ferries". This video has to win on the thumbnail, not on search.
- Northbound Geo's newest upload (about an hour before the check) is on an Ontario highway, not ferries.

---

## 11. Before publishing

1. Open the live departures page: is the *Queen of Coquitlam* still sailing that day? If not, change the opening and the thumbnail.
2. **Must do:** reverse image search on the 1980 photo (see section 9). Use the backup thumbnail if there is any doubt.
3. Check that the four ship contracts are still in place, and whether either review has reported.
4. Re-run the title check and look for new ferry videos.
5. Re-run `python3 data/verify_quotes.py`.
