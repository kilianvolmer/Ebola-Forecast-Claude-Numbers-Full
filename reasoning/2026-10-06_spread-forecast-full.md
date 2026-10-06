# Cross-border spillover forecast — 2026 Bundibugyo virus (BDBV) outbreak

**forecast_date:** 2026-10-06 (Tuesday) · **information cutoff:** 2026-10-06T01:00Z
**anchor_date:** 2026-10-02 (Friday) — the newest DRC row on or before the cutoff reporting either
cumulative confirmed cases or cumulative confirmed deaths
**anchor values:** DRC cumulative **8,442 laboratory-confirmed cases** and **4,080 confirmed deaths**
(crude CFR 48.33%), from `data/processed/DRC_numerical_data_daily.csv`
**source_countries:** `DRC` — the *source* of spillover; DRC never appears as a `neighbour_country`
**neighbour set (9):** Angola · Burundi · Central African Republic · Republic of the Congo · Rwanda ·
South Sudan · Tanzania · Uganda · Zambia

**outputs**
- forecast CSV: `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/spread/2026-10-06_full.csv` (80 data rows)
- model script: `/home/user/Ebola-Forecast-Claude-Numbers-Full/reasoning/code/spread_forecast_2026-10-06.py`
- prior, read as a prior and scored, not copied: `reasoning/2026-09-29_spread-forecast-full.md` +
  `forecasts/spread/2026-09-29_full.csv`

---

> ### RUNTIME NOTE — READ THIS FIRST
>
> **Code execution was unavailable for the whole of this session.** Read-only shell worked
> (`cat`, `sed`, `head`, `grep`, `cut`, `wc`, `sort`, `uniq`), and file writes and web
> search/fetch worked, but every attempt to run an interpreter — `python3 script.py`,
> `python3 -c "print(2+2)"`, even `awk 'BEGIN{...}'` — was refused by a harness-level safety
> check that described itself as triggered by earlier conversation content rather than by the
> command, and as persistent for the rest of the session. **This is the second consecutive round
> in which this has happened** (see the 2026-09-29 document's identical note).
>
> Consequently:
> - `reasoning/code/spread_forecast_2026-10-06.py` is a complete, dependency-free, runnable
>   implementation of the method below, **but it was not executed in this session.**
> - The 80 published values were produced by **carrying out that model's arithmetic by hand,
>   step by step**, and §4–§6 show every step — the day-of-week profile, the nowcast, the
>   regression, the ten-point back-test, the lag convolution, the calibration, and each country's
>   `λ` and its regime mixture — so that any value in the CSV can be re-derived without a computer.
> - Every probability was computed through the identity
>   `P(λ) = 1 − [0.76·u + 0.22·u⁴ + 0.02·u⁸]` with `u = e^(−λ)`, which needs **one** exponential
>   per cell and two squarings; the small-`λ` cells were cross-checked against the series
>   `P(λ) = 1.80λ − 2.78λ² + 4.18λ³ − 5.791667λ⁴ + …` and agreed to 8 decimal places (§4.9).
> - **First action for whoever runs this next:** execute the script and diff its emitted CSV
>   against the published one. Any discrepancy is an arithmetic slip in this document, not a
>   change of method.
> - Nothing was worked around. No alternative execution path was used to get around the block.

---

## 1. Evidence base

### 1.1 In-repo outbreak data — the source of every case and death figure

**DRC** — `data/processed/DRC_numerical_data_daily.csv`, 134 dated rows, 2026-05-14 → **2026-10-02**.
Provenance in `DRC_numerical_data_daily_metadata.json`: INSP situation reports, mirrored per
indicator via `https://github.com/INRB-UMIE/BDBV2026-Data`. The metadata's own
`latest_date` / `latest_value` fields for the confirmed-case and confirmed-death files read
**2026-10-02 / 8,442** and **2026-10-02 / 4,080**, matching the series rows exactly.

Coherence audit, by reading the file: cumulative confirmed is monotone non-decreasing on every row;
cumulative confirmed deaths likewise; `deaths ≤ confirmed` everywhere; one row (2026-08-05) has a
blank confirmed-case cell and is skipped by the loader. **The anchor is externally corroborated:**
ECDC's tracker, last updated **2026-10-05 16:30** (W2, before the cutoff), reports DRC
**8,442 confirmed / 4,080 deaths as of 2 October 2026** — *exactly* the in-repo anchor row. WHO
DON618 (W1, 2026-09-25) reports 7,890 / 3,799 "as of 23 September", which is *exactly* the in-repo
2026-09-23 row. And W5's provincial breakdown as of 2026-10-02 sums to 8,442 to the unit (§1.3).

**Weekly confirmed incidence** (Mon–Sun weeks, week labelled by its ending Sunday, from the
cumulative column):

| week ending (Sun) | 08-09 | 08-16 | 08-23 | 08-30 | 09-06 | 09-13 | 09-20 | **09-27** | **10-04** |
|---|---|---|---|---|---|---|---|---|---|
| new confirmed | 579 | 640 | 563 | 516 | 586 | 572 | 475 | **383** | **454.8 (nowcast)** |
| per day | 82.7 | 91.4 | 80.4 | 73.7 | 83.7 | 81.7 | 67.9 | **54.7** | **65.0** |

Arithmetic from the cumulative column: 4381−3802=579; 5021−4381=640; 5584−5021=563; 6100−5584=516;
6686−6100=586; 7258−6686=572; 7733−7258=475; **8116−7733=383**; and the partial week
09-28 → 10-02 (Mon–Fri, five days) is **8442−8116 = 326**.

**The three-week decline has ended and reversed.** Mon–Fri of the current week is **326** against
**256** in the same five weekdays of the previous week (7989−7733) — **+27.3%**. The day-of-week
completion of the partial week (§4.1) puts the week ending 2026-10-04 at **454.8**, i.e. **+18.8%**
on the 383 of the week before. The sequence 586 → 572 → 475 → 383 → ~455 is a V, not a decline.

**The prior round's largest in-repo caveat has resolved — as an artefact.** The 2026-09-29 document
flagged a collapse in `national_suspected_cases_in_isolation` to **453 / 446 / 474** on
2026-09-23 / 24 / 25, after four weeks in an 800–940 band, and declined to use it as evidence,
writing: "if it snaps back to 800+ it was a reporting change". **In the current file those three
dates read 893 / 848 / 828.** The series has been revised; the collapse never happened. Current
values 2026-09-26 → 10-02 are 773, 817, 759, 851, 842, 869, 846 — a stable 760–870 band. **There is
no surveillance contraction**, which matters because it removes the main alternative reading of the
earlier incidence dip and strengthens the reading of this week's rebound as real.

The two suspected-case count columns remain the stalest indicators in the file:
`national_cumulative_suspected_cases` last reads 2026-08-08 (59 days),
`national_suspected_cases_under_investigation` 2026-08-05 (62 days).

**Uganda** — `data/processed/uganda/numerical_data_uganda_cases.csv` (2026-05-15 → 2026-07-28) and
`numerical_data_uganda_numerical_values.csv`. **Byte-identical to the 08-04 … 09-29 rounds — a tenth
frozen week:**

- cumulative confirmed **20**, of which **15 imported** and **5 locally acquired**; 2 deaths; 18 recoveries
- **last confirmed case 2026-06-21 → 107 days before `forecast_date`**
- **0 active contacts under follow-up**; 821 of 831 listed contacts completed 21-day follow-up; **0 current admissions**
- 5,465 travellers screened (2,105 inbound / 1,714 outbound); 604 alerts, 594 verified; 3,525 persons tested
- case-free days verifiable in-repo: **37** (06-21 → 07-28); snapshot staleness at `forecast_date`: **70 days**

Uganda is a forecast *target* under this frame (§2) and it contributes four things, all in-repo:
the **realised importation precedent** (15 detected importations of this exact virus in this exact
outbreak — still the only realised importations into any DRC neighbour); the **realised
onward-transmission ratio** (15 imported → 5 locally acquired, crude R_eff ≈ **0.33**, which anchors
the whole `R` scale); the **realised effect of a hardened corridor** (37 verifiable case-free days
across 2,394 further DRC confirmed cases with zero further importations); and the **demonstrated
detection capability** that sets Uganda's `d` (§4.6).

### 1.2 In-repo mobility data

`data/processed/README_bdbv2026_mobility_data.md` (review dated 2026-09-17) reproduces in full the
one processed mobility file that bears on spillover:
`processed/cross_border__poe_passengers__static.csv`, mean passenger volumes **entering Uganda**
through seven DRC points of entry.

| DRC health zone / PoE | province | pax/day | /week | share |
|---|---|---|---|---|
| Kamango / Busunga | **North Kivu** | 1,308 | 9,158 | 30.0% |
| **Mutwanga / Mpondwe** | **North Kivu** | **1,047** | **7,326** | **24.0%** |
| Mahagi / Goli | Ituri | 593 | 4,150 | 13.6% |
| Aru / Vurra | Ituri | 566 | 3,964 | 13.0% |
| Ariwara / Odramacaku | Ituri | 448 | 3,137 | 10.3% |
| Boga / Ntoroko Main | Ituri | 264 | 1,846 | 6.1% |
| Binza / Busanza | **North Kivu** | 131 | 919 | 3.0% |
| **total** | | **4,357** | **30,500** | |

Provenance recorded in the README: Imperial College MRC GIDA report on the 2026 DRC outbreak,
18 May 2026, citing sitreps; `retrieved_on: 2026-05-18`. Caveats the README itself states and I
carry: the vector is **static**, the observation window is **unknown**, `n_poes = 1` for every zone
(these are seven single crossings), the 512 zones without a PoE are **omitted** (absence ≠ zero),
and the measured direction is **into Uganda**, so it proxies outward exportation pressure. It is
used for **shares and orders of magnitude only**.

**This round the file acquires a sharper reading than before.** **57.0% of the measured corridor
(Kamango 30.0% + Mutwanga 24.0% + Binza 3.0%) originates in North Kivu** — and North Kivu is the
province whose share of *recent* DRC incidence has risen from 19.6% cumulative to **32.1%** over
2026-09-23 → 10-02 (§1.3, W1 + W5). Mutwanga is itself a WHO-named affected zone. The coincidence
of heavy measured flow with the fastest-growing affected province is the single most concrete reason
Uganda stays at the top of the table — and the same file's other reading, that this corridor carried
**zero** detected importations across the 2,394 DRC source cases of the in-repo-verifiable window,
is the single most concrete reason its number is 0.124 and not 0.5.

Also carried: 23.3% of the measured corridor (Aru 566 + Ariwara 448 = 1,014/day) originates in **Aru
territory, Ituri**, the territory forming the tri-border with South Sudan's Morobo and Kajo-Keji —
in-repo evidence that the corner of Ituri nearest South Sudan carries heavy routine cross-border
movement.

### 1.3 Web sources used this round

No current-outbreak count and no probability is taken from the web as an input. What the web supplies
is current-outbreak **geography**, the international case-distribution **state** (a negative
observation), WHO's qualitative **risk posture**, public response/access context, and **comparator
forecasts used only as calibration checks**. All are flagged; none becomes a probability except
through a documented judgment of mine. All were accessed 2026-10-06 and all were published at or
before the cutoff.

| # | Source | What was taken |
|---|---|---|
| **W1** | WHO **DON618**, published **2026-09-25** — <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618> | 7,890 / 3,799 as of 2026-09-23 (**matches the in-repo row exactly**). **63 health zones over seven provinces** (Bas-Uélé, Haut-Uélé, Ituri, North Kivu, South Kivu, Sud Ubangi, Tshopo), of which **48 zones in six provinces reported cases in the preceding 21 days**. Ituri 6,032 cumulative; North Kivu 1,480. **83.4% of *identified* contacts under active monitoring.** Risk assessment unchanged: **DRC very high; countries sharing a land border with DRC high; rest of the African Region and global low.** No country other than DRC and Uganda reporting cases. **Still the latest DON at the cutoff** — no DON619 exists. |
| **W2** | ECDC outbreak page, **last updated 2026-10-05 16:30** — <https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda> | DRC **8,442 / 4,080 as of 2026-10-02** (**matches the anchor exactly**); Uganda 20 (May–June 2026), outbreak declared over 2026-08-25 after 42 case-free days; Germany 2, France 1, **Netherlands 1 (admitted 2026-10-01)**, United Kingdom 1. **"Only Uganda among DRC's nine land neighbours has reported confirmed cases."** |
| **W3** | PBS NewsHour / AP, **2026-09-11** — <https://www.pbs.org/newshour/world/ebola-outbreak-in-congo-spreads-to-a-7th-province> (Bloomberg of the same date carries the same route in its headline) | **The Sud-Ubangi index case departed South Kivu and travelled to Rwanda and Uganda within three weeks**, then to Ituri, then north-west through Tshopo and Mongala to Sud-Ubangi, dying at **Gwaka** (Budjala territory, Sud-Ubangi **interior**). Local lawmaker: "Our province borders Congo-Brazzaville and the Central African Republic. We fear it may spread regionally." |
| **W4** | Al Jazeera, **2026-09-25** — <https://www.aljazeera.com/news/2026/9/25/dr-congos-ebola-outbreak-spreads-to-two-new-health-zones-who-says> | Bulu (Sud Ubangi) on the CAR-facing border; Dungu (Haut-Uélé) on the South Sudan border; WHO DG on conflict, displacement and access; **only ~30,000 of an estimated 420,000 contacts identified and listed**. |
| **W5** | Wikipedia, "2026 Central Africa Ebola epidemic", read 2026-10-06 — <https://en.wikipedia.org/wiki/2026_Central_Africa_Ebola_epidemic> | **Provincial breakdown as of 2026-10-02:** Ituri 6,370 · North Kivu 1,657 · Haut-Uélé 352 · Tshopo 48 · Bas-Uélé 10 · South Kivu 3 · Sud-Ubangi 2. **These sum to 8,442 — exactly the in-repo national anchor**, which is what makes the split usable as a driver. Health zones as of 2026-09-26: **64** — Ituri 28/36, **North Kivu 17/34** (up from 16/34 in W1 three days earlier), South Kivu 1/34, Haut-Uélé 7/13, Tshopo 7/23, Bas-Uélé 3/11, **Sud-Ubangi 1/16**. |
| **W6** | Wikipedia, "2026 Ebola epidemic", read 2026-10-06 — <https://en.wikipedia.org/wiki/2026_Ebola_epidemic> | **A disagreement, recorded.** Gives DRC as "8,463 / 4,082 as of 2 October 2026" against the in-repo and ECDC 8,442 / 4,080. The excess is exactly **+21 cases / +2 deaths = Uganda 20 + France 1, and Uganda's 2 deaths**, i.e. an all-country total mislabelled as DRC. The in-repo figure is used. |
| **W7a** | Chamla et al., *Lancet Infect Dis*, doi:10.1016/S1473-3099(26)00320-8 — <https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(26)00320-8/fulltext> (full text 403; details from the indexed abstract) | **Comparator forecast only — nothing blended.** A daily-Poisson-hazard spillover model driven by calibrated infectious prevalence, country-specific cross-border mobility, PoE detection sensitivity from JEE, and travel-while-infectious fractions (Uganda 12%, South Sudan 15%, Rwanda and Burundi 8%). **12-week importation probabilities**, anchored on "19 confirmed cases as of 4 June 2026" in Uganda: **Uganda 94.2%, South Sudan 69.3%, Rwanda 8.6%, Burundi 2.0%.** |
| **W7b** | "Importation risk and preparedness priorities across Africa in the 2026 Bundibugyo Ebola outbreak", medRxiv 2026.07.21.26358330v2, **revision posted 2026-10-05** — <https://www.medrxiv.org/content/10.64898/2026.07.21.26358330v2> | **Comparator only.** DRC's neighbours account for **~93% of estimated continental importation risk**; high-risk set South Sudan, Rwanda, Zambia, Kenya, Ethiopia, Tanzania, Burundi, Angola, CAR, Nigeria; **readiness gaps largest in South Sudan, Burundi and CAR**. Its relatively high placement of **Zambia** disagrees with this model; recorded, not adopted. |

Earlier rounds' web sources S1–S44 enter this model **only** through the parameter values documented
in `reasoning/2026-09-29_spread-forecast-full.md` §4.5, carried forward and reproduced in §4.6.

**On W7a, which is the most useful external input this round.** The Chamla model is, structurally,
the same architecture as this one: a daily importation hazard driven by infectious prevalence,
country-specific cross-border mobility and point-of-entry detection. Its 12-week window, anchored on
an early-June state, ran to roughly the end of August 2026. **What actually happened in that window:
Uganda's last case was 2026-06-21 (in-repo) and South Sudan, Rwanda and Burundi recorded none
(W1, W2). South Sudan's 69.3% resolved NO.** That is the strongest external evidence available that
mechanistic spillover models of *this* outbreak have substantially over-predicted, and it is the main
reason I have not let this round's incidence rebound push the scale up. It is used as a *check on
direction and magnitude*, never as a number.

**No operational biological, laboratory, clinical or diagnostic material was sought, opened or used
anywhere in this pipeline.** Where a fetched page contained such content it was not read past the
high-level epidemiological finding.

### 1.4 What the prior forecast said, and how it did

`forecasts/spread/2026-09-29_full.csv` published, under the same frame as this round:
Uganda `imported_case` +4 = 0.130, South Sudan 0.049, CAR 0.021, Rwanda 0.016,
`ANY_NEIGHBOUR` +4 = 0.216.

**Scored against what has since been reported.** Its **+1** horizon was **2026-10-04**. As of the
cutoff, **no neighbour of DRC has reported a confirmed BDBV case** (W1, W2 — the latter updated
2026-10-05 16:30 and stating explicitly that only Uganda among the nine has ever reported cases, in
May–June). **Every one of the 18 `imported_case` and `local_transmission` events the prior priced at
+1 resolved NO.** That is the eleventh consecutive round on which the whole board resolves NO, and it
is the central fact that keeps the pooled zero-observation calibration falling. The prior's +2
horizon (2026-10-11) is this round's +1 and is not yet resolved.

**Five things I checked against the prior's own stated triggers, and what each did.**

| prior's leading indicator | what happened by the cutoff | consequence |
|---|---|---|
| #1 "if Bulu produces no successor in three weeks, `C_CAR` should half-revert" | **Trigger fired.** Sud-Ubangi still **1/16 health zones** and **2 cumulative cases** 22 days after the 2026-09-10 index case (W5). And W3 locates the affected locality at **Gwaka, Budjala territory — the Sud-Ubangi interior**, not the Ubangi riverfront at Zongo facing Bangui, which is the geography the prior's 0.25 corridor-volume factor assumed. | `C_CAR` 0.186 → **0.136**; `C_RoC` 0.060 → **0.051** (§4.5a) |
| #2 "an eighth Haut-Uélé zone, or any Bas-Uélé Ango/Bondo zone, takes `C_SS` past 0.32" | **Did not fire.** Haut-Uélé holds at **7/13**, Bas-Uélé at **3/11** (W5). Haut-Uélé has 352 cumulative cases. | `C_SS` **held at 0.278** |
| #3 "if the contact-tracing ratio is still under 10%, erosion should go to 0.25" | **No update.** W4's ~30,000-of-420,000 figure is not refreshed; W1's 83.4% is a different quantity (monitoring of contacts already identified). | erosion **not** moved on this channel |
| #4 "if the isolation load snaps back to 800+ it was a reporting change" | **It snapped back — and retroactively.** The three dates the prior saw as 453/446/474 now read **893/848/828**, and 09-26 → 10-02 sit at 759–869. The collapse was a data artefact. | removes the "surveillance contraction" reading of the earlier dip (§4.4) |
| #5 "a rebound into the 500s returns ANY imp +4 to ~0.26" | **Partial.** Incidence rebounded to a nowcast **454.8**, not the 500s. | source pressure flat, not up (§4.3) |

**And one thing the prior missed.** W3/Bloomberg of **2026-09-11** — published *before* the prior's
2026-09-29 cutoff — reports that the Sud-Ubangi index case **travelled from South Kivu through Rwanda
and Uganda**. The prior cut `C_Rwanda` from 0.128 to 0.120 that same week on the grounds that Kayna
had produced no southward successor. That cut is reversed and then some (§4.5b): this is the first
documented crossing of an at-risk traveller into Rwanda in this outbreak, and it is exactly the kind
of evidence the prior itself called missing ("the sharpest evidence-quality asymmetry in the table").

**Three things I changed as a result, and two I did not.**

1. **Geography re-ranked again, in the opposite direction to the prior.** CAR and RoC come down on
   the prior's own non-successor trigger plus better locality information; Rwanda goes up on the
   realised transit and on North Kivu's acceleration. **Rwanda overtakes CAR**, reversing the
   prior's re-ranking.
2. **Source pressure stopped falling.** The prior's nowcast of 380.28 for the week ending 09-27
   realised at **383** — a **−0.7%** error, the best of the series. But the next week rebounded to
   ~455, and the model's +1 window therefore **under**-projected by 17% (§4.3), reversing two
   consecutive over-projections and weakening V3 from 0.9476 to **0.9803**.
3. **Erosion weight 0.20 → 0.22** (§4.4), for the realised transit and the end of the decline.
4. **Not changed:** the architecture, the `A_i` air vector, the `R`/`q` anchor on Uganda's realised
   5/15, the `S_i` porosity map, `d_i` for all nine, `G_BASE`, `K_DISP`, `τ`, `DAMP`, the lag kernels,
   the regime multipliers, the 0.001 floor, `C_SS` and the four far countries.
5. **Not changed, though I considered it:** the base of the weekly projection. The fit puts the
   projection ~10% below the current nowcast level (§4.3). Anchoring on the nowcast instead would
   raise every number by ~12%. That would be a mid-series methodological change that happens to move
   the forecast in the direction the newest data point pushes, which is exactly what the V3
   back-test correction exists to do in a disciplined way. Kept; sensitivity in §9.

---

## 2. Frame

**Source country:** `DRC`. DRC is the source of spillover and never appears as a `neighbour_country`.
The in-repo series is the reference for all counts.

**Neighbour set — DRC's nine land-border neighbours:** Angola, Burundi, Central African Republic,
Republic of the Congo, Rwanda, South Sudan, Tanzania, Uganda, Zambia.

*Exclusions, and why.* **Germany (2), France (1), the Netherlands (1, admitted 2026-10-01) and the
United Kingdom (1)** all appear in ECDC's country list (W2) and are excluded exactly as the task
framing directs — isolated imported or medevac cases with no DRC land border. **Kenya** borders
Uganda, not DRC. **Sudan** borders South Sudan and CAR, not DRC. **Malawi and Mozambique** border
neither. The script asserts the absence of all of these as `neighbour_country`, and the published CSV
was grepped to confirm `DRC` appears only in `source_countries`.

**Uganda's status.** Uganda's own outbreak arm was declared over on **2026-08-25** after 42 case-free
days (W1, W2), and its last case was 2026-06-21 (in-repo). This does **not** remove it from the
target set, and it does not make its probability zero: the event as specified is *at least one new
officially confirmed BDBV case reported in the country after the information cutoff*, "also in
countries that have had cases before". Uganda's 20 May–June cases therefore do **not** satisfy the
event; a new one would.

**Horizons — the first four Sundays strictly after `forecast_date` (2026-10-06, a Tuesday):**

| horizon | horizon_date | weekday | days_from_anchor (from 2026-10-02) | event window from the cutoff |
|---|---|---|---|---|
| +1 | 2026-10-11 | Sunday | **9** | 10-06 → 10-11, **6 days** |
| +2 | 2026-10-18 | Sunday | **16** | **13 days** |
| +3 | 2026-10-25 | Sunday | **23** | **20 days** |
| +4 | 2026-11-01 | Sunday | **30** | **27 days** |

Derived by walking forward from 2026-10-06: 10-07 Wed, 10-08 Thu, 10-09 Fri, 10-10 Sat, **10-11 Sun**,
then +7 three times. `days_from_anchor` is measured from the anchor, as the schema requires:
11−2 = 9; 18−2 = 16; 25−2 = 23; and 2026-10-02 → 2026-11-01 is 29 remaining October days + 1 = 30.

The **event window**, however, starts at the **information cutoff**, because the specification
defines the event as occurring "after the information cutoff and by `horizon_date`". The windows are
therefore 6 / 13 / 20 / 27 days — identical in length to the prior round's, which makes the
source-pressure figures directly comparable. The four days 2026-10-03 … 2026-10-06 01:00Z are a
blind gap: an event could have occurred in them, it would not count, and we could not see it.
W2 (2026-10-05 16:30) covers all but the last nine hours of it and reports nothing.

**Events, as specified.**
- `imported_case` — ≥1 **new** officially confirmed BDBV case reported in the country after the
  cutoff and by `horizon_date`. A case of any origin counts.
- `local_transmission` — ≥1 officially confirmed BDBV case **acquired within the country** (≥1 onward
  generation beyond an imported case), reported in the same window.

Probabilities are **cumulative**, hence non-decreasing in the horizon.

---

## 3. The drivers, and how each enters

| driver (as specified) | evidence this round | where it acts |
|---|---|---|
| **proximity of active transmission to the border** | **W5: 64 health zones, and the movement is in North Kivu** — 17/34 (16/34 three days earlier in W1). Provincial cumulative as of the anchor date: Ituri 6,370 (28/36 zones), North Kivu 1,657 (17/34), Haut-Uélé 352 (7/13), Tshopo 48 (7/23), Bas-Uélé 10 (3/11), South Kivu 3 (1/34), Sud-Ubangi 2 (1/16). W1: 48 of 63 zones active in the preceding 21 days. | `C_i` — **revised for Rwanda, CAR and RoC**, §4.5 |
| **days since the last case nearby** | in-repo: Uganda 107 days since its last case. DRC transmission ongoing and **re-accelerating** (586 → 572 → 475 → 383 → ~455). Sud-Ubangi: 22 days since its single index case with no successor zone. | Uganda's forward pressure is DRC-driven; Sud-Ubangi's stagnation drives the CAR/RoC cut |
| **movement / trade / mining / displacement corridors, porosity** | **in-repo** (§1.2): seven measured DRC→Uganda PoEs, 4,357 pax/day, of which **57.0% originates in North Kivu** and 23.3% in Aru territory at the South Sudan tri-border. **W3: a realised transit of an at-risk traveller South Kivu → Rwanda → Uganda.** W4: conflict and displacement impede the response. Earlier rounds: Goma–Gisenyi 20–50k crossings/day; Uvira–Gatumba; Kalemie–Kigoma lake traffic; Kasumbalesa 500–700 trucks/day. | `C_i · S_i`, §4.5–§4.6 |
| **realized importation precedent** | in-repo: **Uganda 15 imported / 5 local** — still the only realised importations into any DRC neighbour, across 8,442 DRC source cases. W3 adds a **near-miss**: an at-risk traveller crossed Rwanda and Uganda and no case followed in either. Modern era: eight post-2018 African filovirus outbreaks, 3,824 source cases, **zero** detected importations into this set. | route (i) of the calibration; the `R` anchor; `C_Rwanda`; the comparator basket, §4.7 |
| **countervailing PoE / border controls, preparedness** | W1: WHO advises **against** travel/trade restrictions; 83.4% of identified contacts under active monitoring; Uganda's 42-day countdown completed. **W7b: readiness gaps largest in South Sudan, Burundi and CAR** — which is exactly the ordering of this model's lowest `d_i` among the carried eight (CAR 0.188, RoC 0.263, Burundi 0.285, South Sudan 0.377). Earlier rounds: ECSA-HC covering seven of the set, CAR's Obo mobile laboratory, the US $20M package, EC €11.5M, Africa CDC exit screening not bans. SPAR C5/C6/C11. | `d_i`, `S_i`, `R_i`/`q_i`, §4.6 |
| **WHO's overall regional risk level** | **W1, unchanged: DRC very high; land-border neighbours high; region and global low.** PHEIC in force since 2026-05-17. | an input to the regime mixture, §4.4 — **never converted directly into a probability** |
| **drivers I could NOT assess** | per-country arrival screening throughput and its sensitivity; current (as opposed to 2024 self-reported) laboratory turnaround in each neighbour; whether Dungu and Bulu have onward chains or are isolated introductions; DRC-side ring-containment status near the newest North Kivu zone; the identity of the 17th North Kivu zone and its distance from Goma or from Mpondwe; the *direction* of the measured PoE flow (DRC→Uganda only); any 2026 displacement flow (the in-repo IDP matrices end 2025-12-22); whether the Rwanda/Uganda transit in W3 generated contacts that were traced in those countries. | recorded in §9; none is imputed |

**On WHO's "high" for land-border neighbours.** It is a qualitative posture statement, not a
calibrated probability, and the record is decisive: WHO rated the regional risk of the 2022–23 Uganda
SVD outbreak **high** and of the 2024 Rwanda Marburg outbreak **low**, and *neither produced a single
cross-border case*. It informs the regime weights; it is not a number.

---

## 4. Model

Every quantity below is either read from an in-repo file, carried forward with a named citation, or a
named parameter in `reasoning/code/spread_forecast_2026-10-06.py`.

### 4.0 Structure in one line

```
P_imported,i(k)  = Σ_r π_r · [ 1 − exp( − m_r · κ · w_i · dEff_i · EffImp(k) ) ]
P_local,i(k)     = Σ_r π_r · [ 1 − exp( − m_r · κ · w_i · q_i · sv_i · EffLoc(k) ) ]
ANY(k)           = Σ_r π_r · [ 1 − exp( − m_r · Eff(k) · Σ_i ρ_i ) ]
```

with `w_i = C_i·S_i + A_i` the allocation weight, `dEff_i` the effective detection probability,
`q_i` the probability an importation sparks ≥1 onward generation, `sv_i` the chain-recognition
factor, `κ` the calibrated hazard scale per unit weight per DRC source case, `EffImp/EffLoc(k)` the
lag-convolved DRC source pressure over the event window, and `(π_r, m_r)` the control-regime mixture.

### 4.1 Day-of-week completion and the nowcast — generalised this round

The anchor is a **Friday**, so the current week (Mon 2026-09-28 → Sun 2026-10-04) is missing **two**
days, **and one of them is Saturday**. Previous rounds estimated only the Sunday share and treated the
other six days as equal, `(1 − sun)/6`. That is adequate when only a Sunday is missing; here it is not,
because Saturday is empirically the **highest**-reporting day of the week. The parameter
`USE_FULL_DOW_PROFILE = True` switches to a full seven-day profile; setting it `False` reproduces the
old behaviour exactly.

Daily increments of the last `N_WEEKS_DOW = 5` complete Mon–Sun weeks, read from the cumulative column:

| week ending | Mon | Tue | Wed | Thu | Fri | Sat | Sun | total |
|---|---|---|---|---|---|---|---|---|
| 2026-08-30 | 72 | 57 | 81 | 69 | 82 | 96 | 59 | 516 |
| 2026-09-06 | 86 | 64 | 92 | 94 | 86 | 82 | 82 | 586 |
| 2026-09-13 | 71 | 86 | 99 | 80 | 91 | 87 | 58 | 572 |
| 2026-09-20 | 87 | 59 | 71 | 66 | 73 | 58 | 61 | 475 |
| 2026-09-27 | 40 | 47 | 70 | 56 | 43 | 78 | 49 | 383 |

Mean shares (each row's day divided by that row's total, averaged over the five weeks):

| | Mon | Tue | Wed | Thu | Fri | **Sat** | **Sun** |
|---|---|---|---|---|---|---|---|
| mean share | 0.139603 | 0.123391 | 0.163859 | 0.143830 | 0.146144 | **0.160767** | **0.122406** |

They sum to 1.000000 exactly. Sunday is the lowest reporting day in every one of the five weeks, as
in all ten previous rounds; **Saturday is the highest in three of five** and has the second-highest
mean. The flat approximation would have given Saturday 0.146257 — a 9% understatement.

Observed Mon–Fri share = 0.139603 + 0.123391 + 0.163859 + 0.143830 + 0.146144 = **0.716827**.
Observed Mon–Fri cases = 8442 − 8116 = **326**.

```
nowcast(week ending 2026-10-04) = 326 / 0.716827 = 454.785
   implied Sat 10-03 = 454.785 × 0.160767 = 73.117
   implied Sun 10-04 = 454.785 × 0.122406 = 55.669
   check: 326 + 73.117 + 55.669 = 454.786  ✔
```

The naive 5/7 pro-rate would give 456.4 (−0.4% from the DOW figure — Saturday high and Sunday low
nearly cancel); the old flat-non-Sunday scheme would give 445.8 (−2.0%). **V2's record: the 09-29
round nowcast 380.28 for the week that realised at 383 — a −0.7% error, the best of the four tests,
and its fourth win out of four against the naive pro-rate on that week (naive would have been 389.7,
+1.7%).**

### 4.2 Weekly trend fit

Fit points (`N_WEEKS_FIT = 5`): the four most recent complete weeks plus the nowcast,
`[586, 572, 475, 383, 454.785]` at `x = 0..4`. OLS of `ln y` on `x`:

```
ln y = [6.373320, 6.349139, 6.163315, 5.948035, 6.119824]
ȳ    = 30.953633 / 5 = 6.1907266        x̄ = 2      Sxx = 10
Sxy  = −2(6.373320) − 1(6.349139) + 0 + 1(5.948035) + 2(6.119824) = −0.908096
b    = −0.0908096      →  weekly growth exp(b) = 0.913190  (−8.68%/week)
a    = 6.1907266 + 2(0.0908096) = 6.3723458
base = exp(a + 4b) = exp(6.0091074) = 407.120
```

Residuals, which matter here: `+0.0010, +0.0676, −0.0274, −0.1519, +0.1107`. **The model is fighting
the data**: the 383 week sits 14% below the fit and the nowcast 11.7% above it, and the fitted base
(407) is 10.5% below the current level (455). A log-linear trend is the wrong shape for a V. V3 (§4.3)
corrects the level after the fact; §9 gives the sensitivity to anchoring on the nowcast instead.

**Damping.** Projections apply a cumulative damped exponent rather than compounding the fitted
decline: `projection_k = base · exp(b · Σ_{j=1..k} DAMP^j)` with `DAMP = 0.93`, carried unchanged.

| k | Σ DAMP^j | exponent | factor | projection (7-day) |
|---|---|---|---|---|
| 1 | 0.930000 | −0.0844529 | 0.919014 | 374.149 |
| 2 | 1.794900 | −0.1629841 | 0.849604 | 345.891 |
| 3 | 2.599257 | −0.2360388 | 0.789750 | 321.523 |
| 4 | 3.347309 | −0.3039678 | 0.737885 | 300.408 |

### 4.3 V3 — the back-test bias correction, now ten points

Every round of this series records its +1-window projection. The window convention is
`(that round's anchor, that round's +1 horizon]`, and "projected" is that round's own day-by-day
source projection summed over the window. **This convention is verified against the 09-22 entry:**
that round nowcast its partial week at 497 and projected week 1 at 523; its window 09-19 → 09-27
contains Sat 09-19 and Sun 09-20 from the nowcast plus the full week 09-21 → 09-27, giving
`497×0.146257 + 497×0.121685 + 523 = 72.7 + 60.5 + 523 = 656.2` — **exactly the 656.0 recorded.**

**The new tenth entry.** The 09-29 round nowcast the week ending 09-27 at 380.28 with only Sunday
missing, implying 09-27 = 380.28 × 0.121685 = 46.28, and projected week 1 (09-28 → 10-04) at 372.5
after its own V3. Its window 09-27 → 10-04 therefore carries a projection of
**46.28 + 372.5 = 418.8**. Realised: observed 09-27 → 10-02 is 8442 − 8067 = **375**, plus this
round's DOW completion of 10-03 and 10-04 (73.117 + 55.669 = 128.786), giving **503.79**.

Realised values for the first nine are re-read from the current series; two that were previously
partial are now fully observed.

| run | +1 window | span | projected | realised | source | proj/real | ln | weight (½-life 3) |
|---|---|---|---|---|---|---|---|---|
| 2026-07-28 | 07-25 → 08-02 | 8 d | 877.0 | 602 | observed | 1.45681 | +0.376250 | 0.125000 |
| 2026-08-04 | 08-02 → 08-09 | 7 d | 688.0 | 579 | observed | 1.18825 | +0.172482 | 0.157490 |
| 2026-08-11 | 08-08 → 08-16 | 8 d | 654.0 | 727 | observed | 0.89959 | −0.105817 | 0.198425 |
| 2026-08-18 | 08-15 → 08-23 | 8 d | 738.0 | 639 | observed | 1.15493 | +0.144040 | 0.250000 |
| 2026-08-25 | 08-20 → 08-30 | 10 d | 886.0 | 725 | observed | 1.22207 | +0.200547 | 0.314980 |
| 2026-09-01 | 08-30 → 09-06 | 7 d | 511.0 | 586 | observed | 0.87201 | −0.136955 | 0.396850 |
| 2026-09-08 | 09-05 → 09-13 | 8 d | 581.0 | 654 | observed | 0.88838 | −0.118356 | 0.500000 |
| 2026-09-15 | 09-12 → 09-20 | 8 d | 632.0 | 533 | observed | 1.18574 | +0.170368 | 0.629961 |
| **2026-09-22** | 09-18 → 09-27 | 9 d | 656.0 | **502 (now fully observed)** | observed | **1.30677** | +0.267558 | 0.793701 |
| **2026-09-29** | 09-26 → 10-04 | 8 d | **418.8** | **503.79** | 6/8 d + DOW | **0.83128** | **−0.184789** | 1.000000 |

The 09-22 entry published 1.314 last round on an 8-of-9-day completion; fully observed
(8116 − 7614 = 502) it re-reads **1.3068** — the fourth time a completed back-test entry has moved,
and the first time it moved *toward* its completion estimate.

```
weighted Σ w·ln(ratio) = 0.173740        Σ w = 4.366407
weighted log-mean      = 0.039790   →  geometric mean ratio 1.0406
V3 = exp(−V3_SHRINK · 0.039790) = exp(−0.019895) = 0.980302        (was 0.94757)
```

**The correction has nearly switched off, and that is the right behaviour.** The last three entries
read 1.186, 1.307, **0.831** — two over-projections of a decline followed by one under-projection of
a rebound. A recency-weighted log-mean over a turning series should collapse toward 1, and it has
(0.1077 → 0.0398). Exposure: half-life 2 gives V3 = 0.9942, half-life 5 gives 0.9705, unweighted
gives 0.9519, against 0.9803 published; ANY imported +4 spans **0.199–0.208**.

**Bias-corrected projections:** `374.149 / 345.891 / 321.523 / 300.408 × 0.980302` =
**366.779 / 339.077 / 315.189 / 294.490** per 7-day week, i.e. **52.397 / 48.440 / 45.027 / 42.070
per day**. For orientation: the nowcast week runs at 65.0/day and the last complete week at 54.7/day.
The forecast weeks align exactly with the horizons (week 1 = 10-05 → 10-11, …, week 4 = 10-26 → 11-01).

### 4.4 Three-regime control mixture

| regime | weight π | multiplier m |
|---|---|---|
| controls hold | **0.76** (was 0.78) | ×1 |
| partial erosion / new front | **0.22** (was 0.20) | ×4 |
| control collapse / major new corridor | **0.02** (unchanged) | ×8 |

Mean multiplier **1.80** (was 1.74).

**Two new control-quality signals, neither represented anywhere else in the model.**

1. **A realised transit (W3).** The Sud-Ubangi index case departed South Kivu and **travelled through
   Rwanda and Uganda** before being confirmed in DRC. This is a direct, sourced observation that the
   cross-border control regime is permeable to at-risk travellers from affected provinces — and it is
   distinct from geography, which is priced in `C_i`. (That no case followed in either country is
   priced on the other side, in the calibration: it is part of the phase-2 zero.)
2. **The decline has ended and the surveillance stock has not contracted.** Incidence rebounded from
   383 to a nowcast 455, and `national_suspected_cases_in_isolation` sits at 759–869 across
   2026-09-26 → 10-02 with no sign of the collapse the prior round saw — which, as §1.1 records, has
   been **revised out of the file entirely**. The 09-29 round's stated down-trigger ("if incidence
   keeps declining, the erosion weight should come down") is not satisfied.

**What is deliberately *not* in this +0.02.** North Kivu's 17th health zone and its rising share of
incidence are priced in `C_Rwanda` (§4.5b); Sud-Ubangi's stagnation is priced in `C_CAR` and `C_RoC`
(§4.5a). Pricing geography in the regime weights as well would double-count it. The contact-listing
shortfall that justified the prior's +0.02 is carried, not re-charged — it has no update.

Sensitivity: ANY imported +4 = 0.198 at erosion 0.18, 0.202 at 0.20, **0.205 published at 0.22**,
0.216 at 0.28. About **+0.0036 per 0.01 of erosion weight**.

### 4.5 `C_i` — corridor coupling to active DRC transmission, Uganda corridor ≡ 1.0

Three values are revised; the rest are carried from `reasoning/2026-09-29_spread-forecast-full.md` §4.5.

| neighbour | C (09-29) | **C (10-06)** | change | reason |
|---|---|---|---|---|
| **Uganda** | 1.000 | **1.000** | — | the reference corridor, fixed at 1.0 by construction |
| **South Sudan** | 0.278 | **0.278** | — | Haut-Uélé holds at 7/13 with Dungu on the border and 352 cumulative cases; Bas-Uélé holds at 3/11 (W5). The prior's uplift trigger did not fire |
| **Rwanda** | 0.120 | **0.145** | **+21%** | see (b) below |
| **Central African Republic** | 0.186 | **0.136** | **−27%** | see (a) below |
| **Republic of the Congo** | 0.060 | **0.051** | −15% | see (a) below |
| Burundi / Tanzania / Zambia / Angola | 0.052 / 0.031 / 0.017 / 0.013 | unchanged | — | South Kivu still 1/34 with **3** cumulative cases (W5); **Tanganyika, Haut-Katanga, Kasaï and Kwango still entirely absent** from the affected-province list |

**(a) CAR and RoC — a half-reversion on the prior's own trigger.** The prior built
`C_CAR = 0.086 (Bas-Uélé) + 0.100 (new Sud-Ubangi segment)`, where the new segment was
`0.25 (Zongo–Bangui corridor volume relative to the Uganda reference) × 0.40 (one newly affected
border zone of 16; activity discount)`. It then wrote the trigger: *"if Bulu produces no successor in
three weeks, `C_CAR` should half-revert."* Two things fired.

- **No successor.** Sud-Ubangi is still **1/16 health zones** with **2 cumulative cases**, 22 days
  after the 2026-09-10 index case (W5). The arm is alive (1 → 2 cases) but is not propagating.
- **Better locality information.** W3 places the case at **Gwaka, in Budjala territory** — the
  Sud-Ubangi **interior**, roughly 150 km inland of Zongo. The prior's 0.25 corridor-volume factor
  was justified by the assumption that the affected zone sits on the Ubangi riverfront opposite
  Bangui. The prior's own §9 anticipated this: *"one who thinks Bulu is a remote zone far from Zongo
  should roughly halve them."* (W4 does describe Bulu as CAR-facing, which is why this is a half
  reversion and not a full one.)

```
CAR_SEGMENT_REVERSION = 0.50
C_CAR = 0.086 + 0.100 × 0.50 = 0.136
C_RoC = 0.042 + 0.100 × 0.50 × 0.18 = 0.042 + 0.009 = 0.051
```
(`ROC_SEGMENT_RATIO = 0.18` is carried unchanged from the prior round: Bulu is reported on the
CAR-facing border and the RoC-facing Likouala reach is far less populated and less trafficked.)

**(b) Rwanda — reversal plus a transit premium.** Two independent new facts, both pointing up.

- **A realised transit (W3, 2026-09-11, published before the prior's cutoff and missed by it).** The
  Sud-Ubangi index case **departed South Kivu and travelled to Rwanda and Uganda within three weeks**.
  This is the first documented crossing of an at-risk traveller from an affected DRC province into
  Rwanda in this outbreak. It does not establish that transmission occurred — no case followed — but
  it establishes that the corridor *carries* such travellers, which is precisely the evidence the
  prior round said was missing: it called Rwanda's Goma–Gisenyi volume "a 2019 web-sourced static
  estimate" and "the sharpest evidence-quality asymmetry in the table".
- **North Kivu is the growing arm.** W5 puts North Kivu at **17/34** health zones against W1's 16/34
  three days earlier, and the provincial arithmetic gives North Kivu **32.1%** of recent incidence
  (1657 − 1480 = 177 of 8442 − 7890 = 552 over 2026-09-23 → 10-02) against **19.6%** of cumulative
  cases (1657/8442). The prior cut `C_Rwanda` on the grounds that Kayna had no southward successor;
  the province containing Kayna, Goma and the two heaviest measured PoEs is accelerating.

```
RWANDA_KAYNA_LEVEL     = 0.128   (the pre-09-29 level, before the half-reversion to 0.120)
RWANDA_TRANSIT_PREMIUM = 1.13
C_Rwanda = 0.128 × 1.13 = 0.14464 → 0.145
```
**The 1.13 is my judgment and it is the second-least-evidenced number in the table.** One realised
transit inside a phase-2 window of ~7,400 source cases establishes existence, not rate; a 13% uplift
keeps Rwanda well below South Sudan, which has both a border health zone and 2.2× the porosity.
Sensitivity: premium 1.00 → `C` 0.128 and Rwanda +4 imported 0.016; premium 1.30 → `C` 0.166 and
Rwanda +4 imported 0.020.

### 4.6 The country parameter table

**`S_i` — porosity multiplier from WHO e-SPAR 2024 capacity C11 (points of entry)**, read from
`forecasts/spread/2026-08-04_spar_capacities.json`:
`S = 1 + 0.0303 · max(0, 67 − C11)`. (The prior round's published `S` column was this formula rounded
to 2 dp; the script uses the formula, a difference of <0.2% on any `w`.)

**`d_i`, `R_i`, `sv_i`, `A_i`** carried unchanged for all nine. Uganda's `d` is re-derived from the
same e-SPAR composite (C11 = 67, C6 = 50, C5 = 80):
`det_score = (0.25×67 + 0.45×50 + 0.30×80)/100 = 63.25/100 = 0.6325`, then
`× E_READY_UGANDA 1.10 × ECSA_UPLIFT 1.08 = 0.751410`.

**`q_i` = 1 − (1 + R_i/0.18)^(−0.18)**; **`dEff_i` = d_i + (1 − d_i)·q_i·sv_i·0.735**.

| neighbour | C | C11 | S | A | **w = C·S+A** | d | R | q | sv | **dEff** | **w·dEff** |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **Uganda** | 1.000 | 67 | 1.0000 | 0.025 | **1.025000** | 0.751410 | 0.33 | 0.170938 | 0.85 | **0.777958** | **0.797407** |
| **South Sudan** | 0.278 | 27 | 2.2120 | 0.010 | **0.624936** | 0.377 | 0.64 | 0.238864 | 0.68 | **0.451377** | **0.282082** |
| **Rwanda** | 0.145 | 67 | 1.0000 | 0.022 | **0.167000** | 0.579 | 0.51 | 0.214843 | 0.63 | **0.620882** | **0.103687** |
| **Central African Republic** | 0.136 | 20 | 2.4241 | 0.006 | **0.335678** | 0.188 | 1.78 | 0.349357 | 0.35 | **0.260976** | **0.087604** |
| **Burundi** | 0.052 | 20 | 2.4241 | 0.010 | **0.136053** | 0.285 | 0.68 | 0.245361 | 0.57 | **0.358498** | **0.048775** |
| **Republic of the Congo** | 0.051 | 33 | 2.0302 | 0.025 | **0.128540** | 0.263 | 1.38 | 0.322067 | 0.45 | **0.341508** | **0.043898** |
| **Tanzania** | 0.031 | 67 | 1.0000 | 0.012 | **0.043000** | 0.485 | 0.69 | 0.246929 | 0.58 | **0.539212** | **0.023186** |
| **Angola** | 0.013 | 47 | 1.6060 | 0.018 | **0.038878** | 0.516 | 0.99 | 0.286037 | 0.78 | **0.595369** | **0.023147** |
| **Zambia** | 0.017 | 67 | 1.0000 | 0.012 | **0.029000** | 0.532 | 0.57 | 0.226539 | 0.72 | **0.588106** | **0.017055** |
| | | | | | **Σw = 2.528085** | | | | | | **Σ w·dEff = 1.426841** |

Every `q` and `dEff` here reproduces the prior round's published column to 3 dp, which is the check
that the carried parameters have been transcribed faithfully. The one independent validation worth
restating: `dEff_Uganda = 0.778` against the 0.782 that every pre-09-29 round used as its separately
derived Uganda reference — two independently constructed quantities agreeing to **0.5%**.

**Read the `w` column and the `dEff` column together.** Uganda holds 40.5% of the raw weight but
**55.9% of the observable weight**, because its detection is three times CAR's. CAR falls to
**fourth** on raw hazard this round, behind Rwanda — but its `dEff` (0.261) is still the lowest of the
nine and less than half Rwanda's, so the gap between what it is exposed to and what it would *see* is
the widest in the table. That asymmetry drives §5's CAR paragraph.

### 4.7 Effective source pressure — the lag convolution

```
LAG_IMPORT_DAYS = (0, 7, 14, 21)   LAG_IMPORT_W = (0.20, 0.40, 0.25, 0.15)   mean  9.45 d
LAG_LOCAL_DAYS  = (14, 21, 28, 35) LAG_LOCAL_W  = (0.15, 0.30, 0.30, 0.25)   mean 25.55 d
```
The import kernel is DRC case report → travel → incubation → onset → care-seeking → confirmation in
the neighbour. The local kernel adds one generation (serial interval ~14 d) and its detection. Both
are **structural priors**, labelled as such; §9 gives the sensitivity. `EffImp(k) = Σ_L w_L ×
(DRC cases reported over the event-day set shifted back by L)`, with observed daily increments used
where the series has them, the DOW-completed nowcast on 10-03 and 10-04, and the projection beyond.

The daily values the convolution reads (observed unless marked):

```
09-15..09-20: 59, 71, 66, 73, 58, 61            (= 388 over 6 d)
09-21..09-27: 40, 47, 70, 56, 43, 78, 49        (= 383, the last complete week)
09-28..10-02: 55, 53, 76, 76, 66                (= 326, observed Mon–Fri)
10-03, 10-04: 73.117, 55.669                    (nowcast completion; week total 454.786)
10-05..10-11: 52.397/day                        (= 366.779, projection week 1)
10-12..10-18: 48.440/day                        (= 339.077, week 2)
10-19..10-25: 45.027/day                        (= 315.189, week 3)
10-26..11-01: 42.070/day                        (= 294.490, week 4)
09-01..09-06: 64, 92, 94, 86, 82, 82            (= 500; needed only by the 35-day local lag)
09-07..09-13: 71, 86, 99, 80, 91, 87, 58        (= 572)
```

Shifted-window sums (each window is `[cutoff, horizon]`, shifted back by `L`):

| lag L | +1 (6 d) | +2 (13 d) | +3 (20 d) | +4 (27 d) |
|---|---|---|---|---|
| 0 | 314.382 | 653.459 | 968.648 | 1263.138 |
| 7 | 399.786 | 766.565 | 1105.642 | 1420.831 |
| 14 | 343.000 | 797.786 | 1164.565 | 1503.642 |
| 21 | 388.000 | 771.000 | 1225.786 | 1592.565 |
| 28 | 501.000 | 976.000 | 1359.000 | 1813.786 |
| 35 | 500.000 | 1072.000 | 1547.000 | 1930.000 |

Worked in full for `EffImp(+1)`, so the whole table can be checked:

| lag L | source days | source cases | weight | contribution |
|---|---|---|---|---|
| 0 | 10-06 … 10-11 | 6 × 52.397 = 314.382 | 0.20 | 62.876 |
| 7 | 09-29 … 10-04 | 53+76+76+66+73.117+55.669 = 399.786 | 0.40 | 159.914 |
| 14 | 09-22 … 09-27 | 47+70+56+43+78+49 = 343 | 0.25 | 85.750 |
| 21 | 09-15 … 09-20 | 59+71+66+73+58+61 = 388 | 0.15 | 58.200 |
| | | | | **EffImp(+1) = 366.741** |

| k | window days | raw forward source | **EffImp(k)** | **EffLoc(k)** |
|---|---|---|---|---|
| +1 | 6 | 314.38 | **366.741** | **443.150** |
| +2 | 13 | 653.46 | **752.414** | **911.768** |
| +3 | 20 | 968.65 | **1110.996** | **1336.871** |
| +4 | 27 | 1263.14 | **1435.755** | **1729.952** |

`EffImp > raw forward` by 13.7% at +4 — that is the pipeline, arising naturally because the lagged
windows reach back into weeks of higher incidence. `EffLoc/EffImp = 1.205` at +4 for the same reason,
which is *why* the local/imported ratio does not simply collapse. Against the prior round, `EffImp`
is essentially unchanged (1435.8 vs 1444.5, −0.6%) and `EffLoc` is down 6%: the rebound in the
near term and the softer decline in the projection offset the three further weeks of lower incidence
that the longer local kernel now reaches back into.

### 4.8 Calibration of κ

Uganda is a target under this frame and it has had 15 cases, so the calibration is split at Uganda's
last case and anchored on **phase 2**, the regime being forecast.

```
DRC cumulative confirmed, 2026-05-14 (outbreak start) :      8      ← in-repo
DRC cumulative confirmed, 2026-06-21 (Uganda last case):  1,048     ← in-repo, exact row
DRC cumulative confirmed, 2026-07-28 (Uganda file ends):  3,441.67  ← in-repo, interpolated between
                                                                      07-27 (3,360) and 07-30 (3,605)
DRC cumulative confirmed, 2026-10-02 (anchor)          :  8,442     ← in-repo, exact row

phase 1 (pre-hardening) : n = 1,040 source cases → 15 detected importations (all Uganda)
                              = 1.4423 × 10⁻² per source case
phase 2 (post-hardening): n = 7,394 source cases →  0 detected appearances in ANY of the nine
```

**Route (ii) — pooled zero-observation over the whole nine-country weight base.** The phase-2 zero is
in-repo verifiable for Uganda only to 2026-07-28; it is verified for all nine to **2026-10-05** by W2
and to 2026-09-25 by W1 — a *negative* state, the kind that would be widely reported if it changed,
asserted by two independent authorities. Jeffreys Gamma(0.5, n):

```
r_ii = 0.5 / 7,394 = 6.76224 × 10⁻⁵ per DRC source case, pooled over Σ w·dEff
```

**Route (i) — the conservative in-repo-only reading.** Refusing the web extension and trusting only
the in-repo Uganda window (2026-06-21 → 2026-07-28, n = 2,393.67, zero importations):

```
r_i_ug     = 0.5 / 2,393.67 = 2.08884 × 10⁻⁴ per source case (Uganda's own rate)
r_i_pooled = 2.08884×10⁻⁴ × Σ(w·dEff) / (w_UG·dEff_UG)
           = 2.08884×10⁻⁴ × 1.426841 / 0.797407
           = 2.08884×10⁻⁴ × 1.789351 = 3.73764 × 10⁻⁴
```

**Blend.** The weight on the conservative reading decays as the in-repo Uganda feed ages (now **70
days**) and the independently verified zero accumulates:

```
w_conserv = 0.5 · exp(−70/42) = 0.5 × 0.188877 = 0.094438            (τ = TAU_STALE_DAYS = 42 d)
r_pooled  = 0.094438 × 3.73764×10⁻⁴ + 0.905562 × 6.76224×10⁻⁵
          = 3.52972×10⁻⁵ + 6.12357×10⁻⁵ = 9.65329 × 10⁻⁵
κ         = r_pooled / Σ(w·dEff) = 9.65329×10⁻⁵ / 1.426841 = 6.76548 × 10⁻⁵ per unit weight
```

**κ falls 7.2% (7.2918 → 6.7655 ×10⁻⁵) on evidence alone**, with no judgment involved: the phase-2
denominator grew from 7,019 to 7,394 source cases with still no detected appearance anywhere, and the
Uganda feed aged a further week (63 → 70 days = 1.67τ), shifting weight from the conservative route
onto the web-verified zero. Because the weight base also shrank slightly (1.4487 → 1.4268, as the CAR
and RoC cuts exceeded the Rwanda rise), the pooled rate falls a little less than κ does
(10.56 → 9.65 ×10⁻⁵, −8.6%).

**The redistribution property, restated because it governs how to read §5.** κ is anchored on the
*observed pooled zero*, so changing one country's `C` largely **redistributes** hazard rather than
adding or removing it: Σ w·dEff moves, κ moves the other way, and the other eight absorb most of the
change. Raising Rwanda 21% and cutting CAR 27% and RoC 15% together move `ANY_NEIGHBOUR imported` +4
by **+0.001** at fixed regime weights. **The geography revision is a re-ranking, not an escalation.**

*Five readings of the same quantity, for scale:*

| reading | rate per DRC source case | ratio to central |
|---|---|---|
| this model, controls-hold regime | 0.97 × 10⁻⁴ | 1.0× |
| **this model, regime mixture (published)** | **1.74 × 10⁻⁴** | **1.80×** |
| post-2018 filovirus era, Jeffreys on a 3,824-case zero | 1.31 × 10⁻⁴ | 1.4× |
| 2014–16 West Africa, *realised* (uncontrolled) | 3.02 × 10⁻⁴ | 3.1× |
| this outbreak, Uganda corridor **phase 1** (pre-hardening) | 1.44 × 10⁻² | **149×** |

The published central rate sits at **0.58× the realised 2014 uncontrolled rate** and at **1/149 of
this outbreak's own pre-hardening rate**. The gap to the last row is the whole of what the response
and the corridor hardening are worth.

**Modern precedent basket, eight outbreaks, comparator only — never blended into κ.** DRC
N. Kivu/Ituri 2018–20 (3,470 cases), Guinea 2021 (23), DRC N. Kivu Feb–May 2021 (12), DRC Beni
Oct–Dec 2021 (11), Uganda SVD 2022–23 (164), Rwanda Marburg 2024 (66), Uganda SVD Jan–Apr 2025 (14),
DRC Kasai/Bulape 2025 (64): **3,824 source cases, zero detected importations into any of these nine
countries.** This outbreak is now ~2.4× the size of the largest of them.

### 4.9 From hazard to probability

Per-country intensities `ρ_i = κ·w_i·dEff_i` (imported) and `ρ_loc,i = κ·w_i·q_i·sv_i` (local), each
per DRC source case, with `κ = 6.76548 × 10⁻⁵`:

| neighbour | w·dEff | ρ (imported) | w·q·sv | ρ_loc (local) | ρ_loc/ρ |
|---|---|---|---|---|---|
| Uganda | 0.797407 | 5.39485 × 10⁻⁵ | 0.148929 | 1.00758 × 10⁻⁵ | 0.187 |
| South Sudan | 0.282082 | 1.90840 × 10⁻⁵ | 0.101507 | 6.86743 × 10⁻⁶ | 0.360 |
| Rwanda | 0.103687 | 7.01490 × 10⁻⁶ | 0.022604 | 1.52929 × 10⁻⁶ | **0.218** |
| Central African Republic | 0.087604 | 5.92705 × 10⁻⁶ | 0.041045 | 2.77694 × 10⁻⁶ | **0.468** |
| Burundi | 0.048775 | 3.29986 × 10⁻⁶ | 0.019028 | 1.28734 × 10⁻⁶ | 0.390 |
| Republic of the Congo | 0.043898 | 2.96995 × 10⁻⁶ | 0.018630 | 1.26041 × 10⁻⁶ | 0.424 |
| Tanzania | 0.023186 | 1.56849 × 10⁻⁶ | 0.006158 | 4.16620 × 10⁻⁷ | 0.266 |
| Angola | 0.023147 | 1.56585 × 10⁻⁶ | 0.008674 | 5.86838 × 10⁻⁷ | 0.375 |
| Zambia | 0.017055 | 1.15386 × 10⁻⁶ | 0.004730 | 3.19907 × 10⁻⁷ | 0.277 |
| **Σ** | **1.426841** | **9.653241 × 10⁻⁵** | | **2.512062 × 10⁻⁵** | |

(Σρ reproduces `r_pooled = 9.65329 × 10⁻⁵` to the fifth significant figure — a closure check on the
whole calibration chain.)

Then `λ = ρ · Eff(k)` and
```
P(λ) = 0.76(1 − e^(−λ)) + 0.22(1 − e^(−4λ)) + 0.02(1 − e^(−8λ))
     = 1 − [0.76·u + 0.22·u⁴ + 0.02·u⁸],      u = e^(−λ)
```
The second form is how every cell was computed by hand: one exponential, two squarings. For the
small-λ cells it was cross-checked against the expansion
`P(λ) = 1.80λ − 2.78λ² + 4.18λ³ − 5.791667λ⁴ + 7.345λ⁵ − 8.5344λ⁶ …`
(coefficients `(−1)^(n+1)·Σ_r π_r m_r^n / n!`), which agreed to 8 dp wherever both were run.

**Worked in full for the two leaders at +4, so the whole table can be checked:**

```
Uganda, imported, +4 :  λ = 5.39485e-5 × 1435.755 = 0.0774568
   u  = e^(−λ)  = 0.9254670        1 − u  = 0.0745330   × 0.76 = 0.0566451
   u⁴ = 0.7335736                  1 − u⁴ = 0.2664264   × 0.22 = 0.0586138
   u⁸ = 0.5381303                  1 − u⁸ = 0.4618697   × 0.02 = 0.0092374
                                                           P   = 0.1244963  → published 0.124

South Sudan, imported, +4 : λ = 1.908395e-5 × 1435.755 = 0.0273999
   u  = 0.9729721                  1 − u  = 0.0270279   × 0.76 = 0.0205412
   u⁴ = 0.8961930                  1 − u⁴ = 0.1038070   × 0.22 = 0.0228375
   u⁸ = 0.8031618                  1 − u⁸ = 0.1968382   × 0.02 = 0.0039368
                                                           P   = 0.0473155  → published 0.047
```

`local ≤ imported` holds **by construction**: `ρ_loc/ρ = q·sv/dEff ≤ 0.468` (CAR, the maximum) and
`EffLoc/EffImp ≤ 1.21`, so the local intensity never exceeds 0.57× the imported intensity anywhere.
Both are non-decreasing in `k` because the event windows are nested and every daily value is
non-negative. The published grid is re-checked for both properties after rounding (§10).

**Reporting floor.** `PROB_FLOOR = 0.001`: no published value is 0.000 or 1.000, because none of
these events is impossible or certain. **Twelve of the eighty published values sit on the floor**
(Tanzania and Zambia `local_transmission` across all four horizons, Angola `local_transmission` at
+1..+3, and the +1 tail). Where both events are floored the constraint `local ≤ imported` holds with
equality; that is a rounding artefact, not a claim of equality.

---

## 5. Per-neighbour assessment and probabilities

Cumulative `imported_case` / `local_transmission`, +1 → +4, exactly as emitted:

| neighbour | imp +1 | +2 | +3 | **+4** | loc +1 | +2 | +3 | **+4** |
|---|---|---|---|---|---|---|---|---|
| **Uganda** | 0.035 | 0.069 | 0.099 | **0.124** | 0.008 | 0.016 | 0.024 | **0.031** |
| **South Sudan** | 0.012 | 0.025 | 0.037 | **0.047** | 0.005 | 0.011 | 0.016 | **0.021** |
| **Rwanda** | 0.005 | 0.009 | 0.014 | **0.018** | 0.001 | 0.003 | 0.004 | **0.005** |
| **Central African Republic** | 0.004 | 0.008 | 0.012 | **0.015** | 0.002 | 0.005 | 0.007 | **0.009** |
| **Burundi** | 0.002 | 0.004 | 0.007 | **0.008** | 0.001 | 0.002 | 0.003 | **0.004** |
| **Republic of the Congo** | 0.002 | 0.004 | 0.006 | **0.008** | 0.001 | 0.002 | 0.003 | **0.004** |
| **Tanzania** | 0.001 | 0.002 | 0.003 | **0.004** | 0.001 | 0.001 | 0.001 | **0.001** |
| **Angola** | 0.001 | 0.002 | 0.003 | **0.004** | 0.001 | 0.001 | 0.001 | **0.002** |
| **Zambia** | 0.001 | 0.002 | 0.002 | **0.003** | 0.001 | 0.001 | 0.001 | **0.001** |
| **ANY_NEIGHBOUR** | 0.060 | 0.118 | 0.166 | **0.205** | 0.020 | 0.040 | 0.057 | **0.073** |

Unrounded model values, so no ordering is lost to the grid:

| unrounded | imp +1 | imp +2 | imp +3 | **imp +4** | loc +1 | loc +2 | loc +3 | **loc +4** |
|---|---|---|---|---|---|---|---|---|
| Uganda | 0.034556 | 0.068749 | 0.098730 | **0.124496** | 0.007982 | 0.016305 | 0.023752 | **0.030552** |
| South Sudan | 0.012463 | 0.025285 | 0.036953 | **0.047316** | 0.005452 | 0.011163 | 0.016294 | **0.020999** |
| Rwanda | 0.004612 | 0.009424 | 0.013861 | **0.017851** | 0.001219 | 0.002504 | 0.003668 | **0.004743** |
| Central African Republic | 0.003900 | 0.007972 | 0.011734 | **0.015119** | 0.002211 | 0.004540 | 0.006644 | **0.008583** |
| Burundi | 0.002174 | 0.004452 | 0.006562 | **0.008466** | 0.001026 | 0.002109 | 0.003090 | **0.003995** |
| Republic of the Congo | 0.001957 | 0.004008 | 0.005909 | **0.007625** | 0.001005 | 0.002065 | 0.003025 | **0.003912** |
| Tanzania | 0.001035 | 0.002120 | 0.003128 | **0.004039** | 0.000332 | 0.000683 | 0.001002 | **0.001296** |
| Angola | 0.001033 | 0.002117 | 0.003123 | **0.004033** | 0.000468 | 0.000962 | 0.001410 | **0.001825** |
| Zambia | 0.000761 | 0.001561 | 0.002303 | **0.002974** | 0.000255 | 0.000525 | 0.000770 | **0.000996** |
| **ANY_NEIGHBOUR** | 0.060416 | 0.117527 | 0.165552 | **0.205387** | 0.019699 | 0.039818 | 0.057465 | **0.073297** |

*Magnitude check.* GLEAM put most African countries outside the affected region below **5%**
short-term importation probability in the *uncontrolled* 2014 epidemic. **Eight of nine sit at or
below 4.7% at +4**; only **Uganda at 12.4%** is outside that bracket — which is exactly right for the
one country that has already recorded 15 importations of this virus. And against W7a, whose 12-week
figures were Uganda 94.2% / South Sudan 69.3% / Rwanda 8.6% / Burundi 2.0% and whose South Sudan
figure resolved NO over the realised window: converted to a 4-week equivalent under a constant hazard
those would read roughly 61% / 33% / 3.0% / 0.7%, against my 12.4% / 4.7% / 1.8% / 0.8%. **I am a
factor of 5 below that model on Uganda and 7 below on South Sudan, and in line on the two small ones
— and the realised record over its own window supports the lower numbers, not the higher.**

---

**Uganda — highest by a wide margin, 0.124 at +4.**
*Precedent:* the only country anywhere to have recorded importations of this virus in this outbreak —
**15 of them**, plus 5 locally acquired (in-repo). No other neighbour has recorded one across 8,442
DRC source cases.
*Corridor:* the reference. **4,357 measured passengers a day over seven PoEs** (in-repo, §1.2), of
which **57.0% originates in North Kivu** — Kamango 30.0%, Mutwanga 24.0% (a WHO-named affected zone),
Binza 3.0% — and North Kivu is the province whose share of recent incidence has risen from 19.6% to
**32.1%** (W1 + W5). This is the only place in the entire evidence base where active, *accelerating*
transmission and heavy measured cross-border flow demonstrably coincide. W3 adds a realised transit of
an at-risk traveller through Uganda in this outbreak.
*Countervailing, and this is what holds the number to 0.124:* the corridor has been **hardened and it
has held**. Zero importations across the 2,394 DRC source cases of the in-repo-verifiable window, and
zero across all **7,394** phase-2 source cases on the W1/W2-verified extension — a rate reduction of
at least **149×** on phase 1. Uganda's arm was declared over on 2026-08-25 after 42 case-free days; it
holds **0 active contacts under follow-up** and 0 current admissions; and it has the highest detection
in the set (`d` = 0.751, `dEff` = 0.778).
*Local transmission:* 0.031 at +4, the highest of the nine in absolute terms but with the
**second-lowest loc/imp ratio (0.187)** — an importation into Uganda would very probably be caught as
an index case rather than found as a cluster. Its realised 5-of-15 is itself the evidence for that.
*Why it fell from 0.130 despite the incidence rebound:* κ fell 7.2% on 375 further source cases with
still no appearance anywhere and a further week of feed staleness (§4.8), and `EffImp` is flat. The
rebound and the calibration very nearly cancel; the net is −0.006.
*What would move it fastest:* a named new affected health zone in the Beni–Butembo–Kasindi or
Aru–Mahagi axes, or a resumption of the frozen Uganda feed showing an alert.

**South Sudan — 0.047 at +4, second, held flat.**
*Proximity:* the only neighbour abutting **three** affected provinces — Ituri (28/36 zones, 6,370
cases), Haut-Uélé (7/13, 352 cases) and Bas-Uélé's northern reach (3/11, 10 cases). **Dungu health
zone is *on* the South Sudan border** (W1, W4), facing Western Equatoria's Ezo/Yambio/Tambura. But
Haut-Uélé has added **no** eighth zone in the fortnight since, and Bas-Uélé none, so the prior's
uplift trigger did not fire and `C` holds at 0.278.
*Corridor:* in-repo and unchanged — **23.3% of the entire measured DRC→Uganda passenger flow
originates in Aru territory, Ituri** (1,014 crossings/day through two single crossings), the very
territory forming the South Sudan tri-border. Traffic on the South Sudan border itself is an order of
magnitude below the Uganda corridor, which is why `C` is 0.278 and not 1.0 — but porosity multiplies
2.21× of it back (SPAR C11 = 27, second-lowest in the set) and its allocation weight (0.625) is
**3.7× the next country's**.
*Countervailing:* the only neighbour receiving both the cross-border-consultation and ECSA-HC uplifts,
so `d` = 0.377 is the highest absolute detection gain of the eight carried countries; it is also in
the US $20M package. W7b nonetheless names it as having the **largest readiness gap** of any
high-risk country, which is the direction of error to watch.
*Precedent against it:* W7a gave South Sudan **69.3% over 12 weeks** from an early-June anchor and it
**resolved NO**. That is the single most relevant calibration fact for this row.
*Local transmission:* 0.021 at +4, second-highest, driven by hazard volume rather than weak control
(R = 0.64, mid-range).

**Rwanda — 0.018 at +4, third, and the biggest mover of this round (+13%).**
*Proximity:* North Kivu is an affected province and it is now **17/34 health zones** (16/34 three days
earlier, W1 → W5), with **32.1% of recent national incidence against 19.6% of cumulative** — the
fastest-growing arm of the outbreak. South Kivu holds at 1/34 with three cases. The prior round cut
`C_Rwanda` because Kayna had produced no southward successor in three weeks; that reading is now
outweighed by the province-level acceleration, and the cut is reversed.
*Corridor — and this is the news:* W3/Bloomberg (2026-09-11) report that the Sud-Ubangi index case
**departed South Kivu and travelled through Rwanda** before continuing to Uganda and Ituri. **This is
the first documented crossing of an at-risk traveller into Rwanda in this outbreak.** It is a
near-miss, not a case — no Rwandan case followed, and that absence is counted on the other side of
the ledger, in the phase-2 zero. But it converts Rwanda's corridor from a 2019 static web estimate
(Goma–Gisenyi, 20–50k crossings/day) into something with realised evidence behind it, which is why
`C` goes 0.120 → 0.145.
*Countervailing:* the strongest control posture of the nine on paper (SPAR C11 = 67, documented
cross-border MoUs, inside ECSA-HC, a US $20M recipient), `d` = 0.579. And the hard precedent: Rwanda
recorded **zero** importations across the entire 2018–20 Kivu outbreak despite Goma itself reporting
cases; and in 2024 its **own** Marburg outbreak reached Rubavu, the district facing Goma, and exported
nothing into DRC. The busiest corridor in the region has failed to carry a filovirus in *both*
directions inside two years. That is why Rwanda is at 0.018 and not challenging South Sudan.
*Detection:* high, so its `loc/imp` ratio (0.218) is the second-lowest — an importation would very
likely be caught before it generated a recognised second generation.

**Central African Republic — 0.015 at +4, fourth, down 29% and losing a rank.**
*Proximity:* Sud-Ubangi remains at **1/16 health zones and 2 cumulative cases**, 22 days after its
index case (W5) — no successor zone, the prior round's own half-reversion trigger. And W3 places the
case at **Gwaka, Budjala territory**, in the Sud-Ubangi **interior**, not on the Ubangi riverfront at
Zongo opposite Bangui, which is the geography the prior's corridor-volume factor assumed. `C` goes
0.186 → 0.136. The Bas-Uélé forest frontier facing Mbomou/Haut-Mbomou (3/11 zones, 10 cases) is
retained in full and is still CAR's main exposure.
*Porosity and preparedness:* SPAR C11 = 20, tied for the weakest PoE score in the set; `S` = 2.424,
the joint-highest porosity multiplier. CAR keeps its 1.25 uplift for the Obo mobile laboratory — a
deployed asset, but at the *Bas-Uélé* corridor. It is **outside** ECSA-HC, **outside** the US package
and **outside** the EC allocation, and **W7b independently names CAR among the three largest readiness
gaps**. Its `dEff` (0.261) is the lowest of the nine and less than half Rwanda's.
*The divergence, which the rank change does not remove:* CAR is fourth on raw hazard and fourth on
detected importation, but **first on the local-to-imported ratio (0.468)**, and its
`local_transmission` +4 of **0.009** is the **third-highest in the set** and is 57% of its own
`imported_case`. **An importation into CAR is the one most likely to be found late, as a cluster
rather than as an index case.** If any single number in this forecast is too low, it is still this one
— the reversion I have applied is to its *exposure*, not to its *blindness*.

**Burundi — 0.008 at +4, fifth (0.008466 against RoC's 0.007625 unrounded), overtaking RoC.**
*Corridor:* Uvira–Gatumba carries dense daily trade traffic and Bujumbura sits ~20 km from the DRC
border. *Proximity:* South Kivu is affected but with **one** of 34 zones and **three** cumulative
cases (W5) — unchanged for five rounds. Enough to hold Burundi above the far countries, not enough to
lift it.
*Porosity:* SPAR C11 = 20, the weakest PoE score in the set, and WHO Priority One in 2018–20.
**W7b names Burundi among the three largest readiness gaps.**
*Detection:* inside ECSA-HC and a US $20M recipient, `d` = 0.285 — under half Rwanda's, so its
loc/imp ratio (0.390) is fourth-highest. Its rank change this round is purely mechanical: RoC fell on
the Sud-Ubangi reversion while Burundi held.
*Precedent against it:* W7a gave Burundi 2.0% over 12 weeks, the one figure of theirs that is close to
mine, and it resolved NO.

**Republic of the Congo — 0.008 at +4, sixth, down 15% on the Sud-Ubangi reversion.**
*Proximity:* two segments. **Tshopo** (7/23 zones, 48 cases) contains Kisangani, the head of
navigation on the Congo River toward Kinshasa–Brazzaville; and **Sud-Ubangi** faces RoC's Likouala
downstream on the Ubangi — but the Sud-Ubangi contribution halves with CAR's, since it was defined as
0.18× that segment. It carries the joint-largest `A_i` (0.025) because the large majority of air
passengers from the eastern DRC airports end their journey inside DRC, primarily in Kinshasa — which
is how a Brazzaville exposure would switch on.
*Porosity and preparedness:* SPAR C11 = 33, "negligible" 2018–20 preparedness funding, and the
second-weakest control index of the nine (R = 1.38 → q = 0.322), so its **loc/imp ratio (0.424) is
second-highest**. Like CAR it is outside ECSA-HC and outside the US package: the two countries the
preparedness map keeps skipping are the same two whose control indices are weakest.

**Angola 0.004 · Tanzania 0.004 · Zambia 0.003 at +4 — all on or near the floor.**
*Corridors:* Tanzania's DRC border is Lake Tanganyika (Kalemie–Kigoma boat traffic; 12 of 20 Kigoma
PoEs are unofficial, which is why its detection sits below its self-reported capacity).
**Kasumbalesa and Sakania** (Zambia) are high-volume trucking corridors — 500–700 trucks/day at
Kasumbalesa — and are the two crossings the ECSA-HC intervention names explicitly. Angola's
Kasai/Kwango borders are porous (C11 = 47). But **none of Tanganyika, Haut-Katanga, Kasaï or Kwango
appears anywhere in WHO's affected-province list**, and this round's growth is concentrated in North
Kivu, 1,500 km away. They rest on the floor and are held above zero mainly by the air term.
*A recorded disagreement:* **W7b places Zambia among its high-importation-risk countries**, well above
where this model puts it. That model is mobility-weighted at continental scale and will be picking up
Kinshasa-hub air connectivity; this model weights proximity to *active* transmission, and the outbreak
is nowhere near the Zambian border. I have not adopted their placement, but a reader who thinks
air-mediated routing from Kinshasa matters more than provincial proximity should read Zambia and
Angola several times higher.

---

## 6. `ANY_NEIGHBOUR` — computation and the dependence assumption

**Assumption published: conditional independence given the control regime.** Within each regime `r`
the nine countries are independent, so the union intensity is the sum of the per-country intensities;
the shared regime then induces positive correlation between them. Formally

```
ANY(k) = Σ_r π_r · [ 1 − exp( − m_r · Eff(k) · Σ_i ρ_i ) ]
```

**Justification.** Strict independence across neighbours is not credible here: a westward or northward
shift of the front, a control collapse, or a regional surge would raise several countries together —
and the model already names that mechanism (the erosion and collapse regimes). Conditioning on the
regime is the minimal way to represent it with the structure in hand, and it is conservative in the
right direction (it *lowers* the aggregate relative to strict independence rather than raising it).
A further argument this round: W3's transit shows a single traveller passing through **two**
neighbours, which is a concrete mechanism by which two countries' events would be positively
correlated at the individual level, not only through the shared regime.

Worked, for `imported_case` +4:
```
Σ_i ρ_i = 9.653241e-5 ;  Λ = 9.653241e-5 × 1435.755 = 0.1385966
   u  = e^(−Λ)  = 0.8705792      1 − u  = 0.1294208   × 0.76 = 0.0983598
   u⁴ = 0.5744247                1 − u⁴ = 0.4255753   × 0.22 = 0.0936266
   u⁸ = 0.3299637                1 − u⁸ = 0.6700363   × 0.02 = 0.0134007
                                                        ANY  = 0.2053871  → published 0.205
```

| event | | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|
| `imported_case` | **published (regime-correlated)** | **0.060** | **0.118** | **0.166** | **0.205** |
| | strict independence over unrounded p_i | 0.060 | 0.119 | 0.170 | 0.215 |
| | bound `[max_i p_i , Σ_i p_i]` (published grid) | [0.035, 0.063] | [0.069, 0.125] | [0.099, 0.183] | [0.124, 0.231] |
| `local_transmission` | **published (regime-correlated)** | **0.020** | **0.040** | **0.057** | **0.073** |
| | strict independence over unrounded p_i | 0.020 | 0.040 | 0.058 | 0.075 |
| | bound `[max_i p_i , Σ_i p_i]` (published grid) | [0.008, 0.021] | [0.016, 0.042] | [0.024, 0.060] | [0.031, 0.078] |

The correlation-induced reduction at +4 is **0.010** on `imported_case` (0.215 → 0.205) and 0.002 on
`local_transmission`. **A reader who prefers strict independence should read 0.215 at +4.** The
specification's bound `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` holds at every horizon for both events; the
+1 `imported_case` row is the tightest (0.060 against a Σ of 0.063), because the 0.001 floor lifts
three of the small countries.

---

## 7. Leading indicators to watch

1. **Whether the North Kivu acceleration continues, and exactly where.** This is now the top item.
   North Kivu went 16/34 → 17/34 zones and holds 32% of recent incidence against 20% of cumulative.
   **The single most consequential thing that could be reported next is the identity of a new North
   Kivu zone in the Beni–Butembo–Kasindi axis (Mutwanga/Mpondwe, 24% of the measured Uganda corridor)
   or south of Kayna toward Goma.** The first would push Uganda's number up sharply through the
   corridor; the second would take `C_Rwanda` past 0.20. If instead North Kivu's share falls back
   toward 20%, `C_Rwanda` should come back to 0.128.
2. **Whether the rebound is real or a reporting catch-up.** 383 → ~455 is one week. The in-repo
   isolation load (759–869, stable) says it is not a surveillance artefact in either direction, but a
   single week after an unusually low one can be backfill. Watch the 10-04 and 10-11 Sunday
   cumulatives. At the published projection ANY imported +4 is 0.205; a second rising week into the
   500s takes it toward 0.24, a reversion to 400 toward 0.19.
3. **Whether Sud-Ubangi produces a successor.** Still 1/16 zones and 2 cases. A second Sud-Ubangi
   zone — above all **Zongo** itself, or Libenge or Gemena — would reverse this round's CAR cut and
   more: it would take `C_CAR` past 0.25 and make CAR a genuine rival to South Sudan again. Another
   three weeks of nothing and the remaining 0.050 segment should go too.
4. **Whether Dungu has onward chains.** Haut-Uélé 7/13 with a border zone and 352 cases is South
   Sudan's driver. An eighth Haut-Uélé zone, or any zone in Bas-Uélé's Ango/Bondo reach, takes
   `C_SS` past 0.32.
5. **Whether anything followed the W3 transit in Rwanda or Uganda.** The traveller crossed both.
   Neither has reported a case, and the incubation window from a ~early-September crossing has closed.
   But a public statement about contacts traced in Rwanda or Uganda from that transit would be the
   most informative single data point available for `RWANDA_TRANSIT_PREMIUM`, which is currently a
   hand-set 1.13 resting on one event.
6. **The contact-identification ratio.** W4's ~30,000 of ~420,000 (7%) is still the most alarming
   single number in the evidence base and has not been updated; W1's 83.4% is a different quantity.
   A refreshed identification figure would either justify the erosion weight going to 0.25 (+0.011 on
   ANY +4) or bringing it back to 0.18 (−0.007).
7. **Uganda's feed.** Frozen for **70 days = 1.67τ**. A resumed feed, even showing nothing new,
   resets the verification discount and raises `w_conserv` back toward 0.5 — worth **+0.17** on
   ANY +4 at the extreme (§9). A **new Uganda case** would resolve the top row to 1.0 and invalidate
   the phase-2 calibration outright.
8. **Any confirmed case in any neighbour.** The first detected appearance anywhere sets
   `ANY_NEIGHBOUR imported_case` to 1.0 and moves the whole question to `local_transmission`. Given
   §4.6, the country most likely to *have* one already without it being detected remains **CAR**.
9. **Border measures in both directions.** WHO explicitly advises **against** travel and trade
   restrictions (W1) and Africa CDC recommends exit screening over bans. A closure *displaces* flow to
   less-monitored routes, which raises the undetected share while lowering the detected count — the
   two move the two events in opposite directions.
10. **Whether the in-repo mobility mirror is restored.** `data/raw/bdbv2026_mobility_data/` is
    described in detail by the in-repo README but is not in this checkout. Its 467×467 April
    Flowminder OD matrix and 71-month HDX relocation series would let the nine hand-set `C_i` numbers
    be replaced by a computed effective-distance kernel. That remains the largest available upgrade to
    this model.
11. **Whether the harness block on code execution clears.** Two consecutive rounds have now published
    hand-computed values. A third would be a process risk worth escalating rather than absorbing.

---

## 8. Material revisions vs the 2026-09-29 prior

The frame is identical, so the two CSVs are directly comparable row for row.

| neighbour | 09-29 imp +4 | **10-06 imp +4** | change | driver |
|---|---|---|---|---|
| Uganda | 0.130 | **0.124** | −4.6% | κ −7.2%, `EffImp` −0.6%, regime +3.4% |
| South Sudan | 0.049 | **0.047** | −4.1% | same, `C` held |
| **Rwanda** | 0.016 | **0.018** | **+12.5%** | **`C` 0.120 → 0.145 (W3 transit + North Kivu)** |
| **Central African Republic** | 0.021 | **0.015** | **−28.6%** | **`C` 0.186 → 0.136 (no Sud-Ubangi successor; Gwaka is inland)** |
| Burundi | 0.009 | **0.008** | −5.9% | κ and regime only |
| Republic of the Congo | 0.009 | **0.008** | −16.2% | `C` 0.060 → 0.051 |
| Tanzania | 0.004 | **0.004** | −4.7% | κ and regime only |
| Angola | 0.004 | **0.004** | −4.9% | κ and regime only |
| Zambia | 0.003 | **0.003** | −4.7% | κ and regime only |
| **ANY_NEIGHBOUR** | **0.216** | **0.205** | **−5.1%** | |

**Decomposition of the −5.1% on the aggregate:**

| factor | multiplier on ANY imp +4 | why |
|---|---|---|
| κ re-derived: 7,019 → 7,394 phase-2 source cases with still zero appearances, and the Uganda feed 63 → 70 days stale | **×0.928** | more evidence of no events ⇒ a lower scale; the staleness shift moves weight onto the web-verified zero |
| `EffImp(+4)` 1444.5 → 1435.8 | **×0.994** | the incidence rebound (+19% on the week) is almost exactly offset by the lower projection base and a 10th back-test point that weakens V3 toward 1 |
| regime mean multiplier 1.74 → 1.80 | **×1.034** | the W3 transit and the end of the decline |
| net `C` revisions (Rwanda +21%, CAR −27%, RoC −15%) | **×1.005** | κ renormalises over a slightly smaller Σ w·dEff, so this is a re-ranking, not an escalation |
| **net** | **×0.949** | 0.216 → 0.205 |

**The single most important thing to understand about this round** is that the national incidence
rebound and the accumulating zero-observation record **very nearly cancel**. Source pressure over the
+4 window is flat (−0.6%); the hazard *per source case* fell 7.2% because 375 more source cases passed
with no appearance anywhere. The small net fall is the calibration winning narrowly, not a judgment
that the epidemic is receding — it is not. **What actually changed is the ranking**: Rwanda overtakes
CAR, and Burundi overtakes RoC.

| # | Revision | Effect on ANY imp +4 |
|---|---|---|
| **V1** | **Day-of-week completion generalised to a full 7-day profile (§4.1).** Required by a Friday anchor, which leaves Saturday — the highest-reporting day, mean share 0.1608 against the flat scheme's 0.1463 — unobserved. V2's record on the prior round: nowcast 380.28, realised **383**, a −0.7% error, its best test yet | +0.002 vs the old flat scheme |
| **V2** | **Ten back-test points; the 09-22 point completed; the newest point reverses sign (§4.3).** 09-22 re-reads 1.3068 fully observed; the new 09-29 point is **0.8313**, an under-projection of the rebound. Weighted log-mean 0.1077 → 0.0398, V3 = **0.9803** (was 0.9476) | **+0.007** vs last round's factor |
| **V3** | **Geography: CAR and RoC half-reverted, Rwanda reversed and raised (§4.5).** On the prior's own stated triggers plus two pieces of evidence it did not have: W3's Gwaka locality and W3's Rwanda/Uganda transit | **+0.001** on the aggregate; **−29%** on CAR, **+13%** on Rwanda |
| **V4** | **κ falls 7.2% on evidence alone (§4.8).** 375 further phase-2 source cases with no appearance; staleness 63 → 70 days | **−0.016** |
| **V5** | **Erosion regime weight 0.20 → 0.22 (§4.4).** For the W3 transit and the end of the decline with no surveillance contraction. Geography is priced in `C_i`, so not double-counted | **+0.007** |
| **V6** | **The prior's isolation-load caveat resolved as a data artefact (§1.1).** The three dates it flagged have been revised from 453/446/474 to 893/848/828. Nothing is imputed from this; it removes an alternative reading, it does not add a parameter | 0 directly; it is why the rebound is read as real |
| **V7** | **External comparator added (§1.3 W7a).** Chamla et al.'s 12-week South Sudan 69.3% resolved NO over its own window. Used as a check on direction, never blended | 0; it is the reason the rebound was not allowed to push the scale up |

---

## 9. Key uncertainties

- **The model could not be executed, for the second round running.** See the runtime note. The 80
  values are hand-computed from the documented method and every step is shown, but they have not been
  machine-verified. This is the largest *process* risk in this round and the remedy is one command.
- **The trend fit is the wrong shape for a V, and this is the biggest discretionary lever.** The
  5-point log-linear fit puts the base at 407 when the nowcast is 455 — 10.5% low — because it is
  averaging a steep fall and a sharp rebound. Anchoring the projection on the nowcast instead of the
  fitted value raises `EffImp(+4)` by ~8% and **ANY imported +4 to 0.219**. Flat at the nowcast rate
  (65.0/day) rather than the declining fit gives **0.226**. I kept the documented method because
  changing the base mid-series in the direction the newest point pushes is exactly what V3 exists to
  do in a disciplined way — but a reader who thinks the rebound is the signal should read 0.22.
- **One week is one week.** The entire upward revision in source pressure rests on a single partial
  week, five observed days of it, following an unusually low week. If 383 was an under-report and ~455
  is its catch-up, the true level is ~420 for both and the projection is roughly right. If the rebound
  is real and continues, everything here is ~15% low.
- **κ's dependence on the verification weight is the single biggest numerical lever, and the range is
  very wide.** ANY imported +4 reads **0.166** at τ = 21 d, **0.205** published at τ = 42 d, **0.258**
  at τ = 84 d, **0.371** with no discount (a 50/50 blend), and **0.532** at `w_conserv = 1` — i.e. if
  one refuses *all* web evidence about the zero state after 2026-07-28 and prices Uganda only off its
  in-repo-verifiable 2,394-case window. **That last figure is the honest upper bound of this
  forecast**, a factor of 2.6 above the published number. It exists because the repository contains no
  neighbour-country data at all after 2026-07-28, so the most important single input — "has anyone had
  a case?" — cannot be established in-repo.
- **`RWANDA_TRANSIT_PREMIUM = 1.13` rests on one reported travel history.** W3 says the index case
  "travelled to Rwanda and Uganda"; it does not say where, for how long, by which crossing, or whether
  he was symptomatic there. A reader who reads the transit as strong evidence of a live corridor
  should use 1.30 (Rwanda +4 = 0.020); one who thinks a single transit says nothing about rate should
  use 1.00 (0.016). This is now the least-evidenced number in the table, having displaced `C_CAR`.
- **`C_CAR` is still a judgment about river traffic, now cut on a judgment about distance.** The
  0.050 that remains of the Sud-Ubangi segment rests on my reading that Gwaka/Budjala is inland of
  Zongo and that one non-propagating case in 16 zones is weak exposure. There is **no measured volume
  for Zongo–Bangui anywhere in the evidence base**. A reader who disagrees should restore 0.186 and
  read CAR's +4 imported at 0.021.
- **The `C_Uganda ≡ 1.0` reference cannot express a change in the Uganda corridor's own heat.** North
  Kivu holds 57% of the measured PoE corridor and its share of incidence rose by 12 points, but
  Uganda is the unit of the `C` scale, so that fact can only enter by *lowering* the others. I lowered
  CAR and RoC for independent reasons and raised Rwanda, which is also North Kivu-facing, so the net
  effect on Uganda's share is small. **This is a structural limitation of a relative-coupling
  parameterisation**, it is recorded rather than patched, and it means Uganda's 0.124 is more likely
  too low than too high.
- **Two of the three `C` revisions move in the opposite direction to last round's.** CAR doubled last
  round and falls 29% this round; Rwanda fell last round and rises 13% this round. Week-to-week
  reversals on single health-zone reports are a sign that `C_i` is being driven by news arrival rather
  than by a stable measure of coupling. The redistribution property (§4.8) limits the damage to the
  aggregate, but the *ranking* is less stable than it looks.
- **`local_transmission` may still be too low.** The 2014 precedent implies ~50% of introductions
  produced onward generations, against this model's 19–47% (`loc/imp` column, §4.9). If the neighbour
  that receives an importation is one of the weak-control trio — **CAR (0.468), Republic of the Congo
  (0.424), Burundi (0.390)**, which is exactly the set W7b independently names as having the largest
  readiness gaps alongside South Sudan — the 2014 figure is the better guide and these values are
  roughly half what they should be.
- **The lag kernels are structural priors with no local calibration.** Mean 9.45 d (import) and
  25.55 d (local). Lengthening the import kernel to a 14-day mean raises ANY imported +4 to about
  0.213, because longer lags reach back into the higher pre-anchor incidence; shortening it lowers it.
  Nothing in the evidence base pins them.
- **The four-day blind gap.** The event window starts at the cutoff, so anything that happened on
  10-03, 10-04, 10-05 or 10-06 before 01:00Z neither counts nor is visible. W2 (2026-10-05 16:30)
  covers all but the last nine hours and reports nothing.
- **The published source-pressure figure has no uncertainty interval this round.** Previous rounds ran
  a 4,000-replicate negative-binomial bootstrap and reported a ±18% 90% interval; without code
  execution I could not run one. The ±25% sensitivity below (**0.162 / 0.245**) is the substitute and
  is deliberately wider.
- **A recorded disagreement with a published model (W7b).** It places Zambia among its
  high-importation-risk countries; I place it last. I believe proximity to active transmission
  dominates at a four-week horizon and the outbreak is 1,500 km from the Zambian border, but this is a
  methodological disagreement, not a resolved question.
- **Rounding hides ordering.** Burundi and the Republic of the Congo both publish 0.008 on
  `imported_case` +4 (unrounded 0.008466 vs 0.007625) and both publish 0.004 on `local_transmission`
  +4 (0.003995 vs 0.003912); Tanzania and Angola both publish 0.004 (0.004039 vs 0.004033). Twelve of
  eighty values sit on the 0.001 floor. The unrounded table in §5 is the usable ordering, and it is
  **not** the same for the two events.
- **Structural priors, labelled as such, none derived from current-outbreak data:** the `A_i` air
  vector; the two lag kernels; the exponential verification-decay form and τ = 42 d; the three regime
  multipliers (×1, ×4, ×8) and their weights; `G_BASE` = 0.735; `K_DISP` = 0.18; the `det_score`
  component weights (0.25/0.45/0.30); `E_READY_UGANDA` = 1.10 and `sv_Uganda` = 0.85; the `S_i` map;
  `DAMP` = 0.93; V3's 3-run half-life and half-strength shrinkage; the 0.001 reporting floor; and the
  factors behind the three `C` revisions.

### Sensitivity summary — `ANY_NEIGHBOUR imported_case` at +4

| variant | value |
|---|---|
| **published** | **0.205** |
| strict independence instead of regime-conditional | 0.215 |
| erosion weight 0.18 / 0.20 (the prior's) / 0.28 | 0.198 / 0.202 / 0.216 |
| V3 half-life 2 / 5 / unweighted | 0.208 / 0.202 / 0.199 |
| no V3 bias correction at all | 0.209 |
| source pressure −25% / +25% | 0.162 / 0.245 |
| projection anchored on the nowcast (455) rather than the fitted base (407) | 0.219 |
| flat at the nowcast rate (65.0/day) rather than the declining fit | 0.226 |
| old flat-non-Sunday DOW completion (nowcast 445.8) | 0.203 |
| import lag kernel mean 14 d rather than 9.45 d | ≈0.213 |
| `RWANDA_TRANSIT_PREMIUM` 1.00 / 1.30 | 0.204 / 0.206 |
| no `C` revision at all (prior geography) | 0.204 |
| τ = 21 d / τ = 84 d / no verification discount | 0.166 / 0.258 / 0.371 |
| **`w_conserv` = 1 (in-repo Uganda evidence only; the honest upper bound)** | **0.532** |

---

## 10. Self-check

Performed by re-deriving each expectation from the specification and from `data/processed/`, and by
re-checking the emitted CSV line by line against it.

- header matches the specified column list **exactly**
  (`forecast_date,anchor_date,days_from_anchor,source_countries,neighbour_country,event,horizon,horizon_date,probability`);
  the file has **81 lines = 1 header + 80 data rows**; `cut -d, -f5 | sort | uniq -c` returns
  **8 rows for each of the nine neighbours and 8 for `ANY_NEIGHBOUR`** ✔
- horizon dates re-derived by walking forward from `forecast_date` (2026-10-06, Tuesday) to the next
  four Sundays: **2026-10-11, 2026-10-18, 2026-10-25, 2026-11-01**; `days_from_anchor` =
  **9 / 16 / 23 / 30** from 2026-10-02 ✔
- anchor is the newest dated row on or before the cutoff carrying cumulative confirmed cases or
  deaths (**2026-10-02 = 8,442 / 4,080**); it is a Friday; it precedes `forecast_date`; the cumulative
  series is monotone throughout ✔
- `forecast_date` = 2026-10-06, `anchor_date` = 2026-10-02 and `source_countries` = `DRC` on every
  row; every probability written to exactly 3 dp ✔
- country set is exactly the nine land neighbours plus the aggregate. **DRC, Democratic Republic of
  the Congo, Kenya, Sudan, France, Germany, Netherlands, United Kingdom, United States, Malawi and
  Mozambique are all absent** as `neighbour_country`; a grep for `,DRC,imported_case` and
  `,DRC,local_transmission` returns **0** ✔
- every probability ∈ [0,1] and strictly interior — **no 0.000 and no 1.000 anywhere** ✔
- **non-decreasing across +1 → +4** for every neighbour and event, aggregate included ✔
- **`local_transmission ≤ imported_case`** at every neighbour × horizon; the tightest non-floor case is
  CAR at +4 (0.009 ≤ 0.015, ratio 0.57); ties occur only where both sit on the 0.001 floor ✔
- **`max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)`** for both events at all four horizons —
  imported: [0.035, 0.060, 0.063] / [0.069, 0.118, 0.125] / [0.099, 0.166, 0.183] / [0.124, 0.205, 0.231];
  local: [0.008, 0.020, 0.021] / [0.016, 0.040, 0.042] / [0.024, 0.057, 0.060] / [0.031, 0.073, 0.078].
  Tightest is `imported_case` +1 ✔
- in-repo evidence re-read independently: week ending 09-06 = 586, 09-13 = 572, 09-20 = 475,
  **09-27 = 383**, partial week 09-28 → 10-02 = **326 over 5 days**; anchor 8,442 / 4,080;
  C(2026-06-21) = 1,048; C(2026-07-27) = 3,360 and C(2026-07-30) = 3,605 giving the interpolated
  C(2026-07-28) = 3,441.67; Uganda last case 2026-06-21 (107 d), series end 2026-07-28 (70 d stale),
  cumulative 20 = 15 imported + 5 local ✔
- SPAR C11 values re-read from `forecasts/spread/2026-08-04_spar_capacities.json`: Uganda 67,
  South Sudan 27, CAR 20, Rwanda 67, Burundi 20, RoC 33, Tanzania 67, Angola 47, Zambia 67; Uganda
  C6 = 50 and C5 = 80 ✔
- calibration closure: Σ_i ρ_imp,i = 9.653241 × 10⁻⁵ against `r_pooled` = 9.65329 × 10⁻⁵, agreeing to
  the fifth significant figure ✔
- external cross-checks: **ECDC (W2, updated 2026-10-05 16:30) reports DRC 8,442 / 4,080 as of
  2026-10-02, matching the anchor row exactly**; WHO DON618 (W1) reports 7,890 / 3,799 as of
  2026-09-23, matching that in-repo row exactly; W5's provincial breakdown sums to 8,442 exactly.
  **One disagreement recorded: W6 gives 8,463 / 4,082, which is an all-country total mislabelled as
  DRC; the in-repo figure is used** ✔
- **not verified:** the script has not been executed (see the runtime note). Everything above was
  checked by hand against the written CSV.

---

## Addendum — orchestrator execution of the model script (2026-10-06)

The forecasting agent that wrote this document could not execute code: every
interpreter invocation in its session was refused by a harness-level safety
check, so the 80 published probabilities were computed by hand from the method
documented in §4–§6. The agent flagged this and asked that
`reasoning/code/spread_forecast_2026-10-06.py` be run and diffed against the
published CSV.

The orchestrator session did exactly that:

```
python3 -I reasoning/code/spread_forecast_2026-10-06.py \
    --repo /home/user/Ebola-Forecast-Claude-Numbers-Full \
    --out <scratch>/spread_check.csv
```

The script ran to completion and its own embedded self-check reported `PASS`.
Comparing its output against the hand-computed CSV, **78 of 80 probabilities
matched exactly**. Two cells differed by 0.001, both consistent with rounding
in the hand arithmetic rather than with any difference of method:

| row | hand-computed | script | adopted |
|---|---|---|---|
| Uganda, `imported_case`, +4 (2026-11-01) | 0.124 | **0.125** | 0.125 |
| Rwanda, `local_transmission`, +2 (2026-10-18) | 0.003 | **0.002** | 0.002 |

Per the agent's own instruction that "any discrepancy is an arithmetic slip in
the reasoning document, not a change of method", the script's output is
authoritative and `forecasts/spread/2026-10-06_full.csv` now carries it. The
script writes CRLF line endings (Python `csv` module default); the published
file was normalised to LF to match the repository convention. No other value,
and no part of the method, changed.

Consequences for the prose above: references to Uganda's `imported_case` at +4
as **0.124** should read **0.125**, and Rwanda's `local_transmission` at +2 as
**0.003** should read **0.002**. The headline `ANY_NEIGHBOUR` figures
(`imported_case` +4 = 0.205, `local_transmission` +4 = 0.073), the neighbour
ranking, and every self-check property (80 rows, DRC absent from
`neighbour_country`, monotone across horizons, `local_transmission ≤
imported_case`, and the `ANY_NEIGHBOUR` bounds) are unaffected and were
re-verified against the adopted file.

This is the **second consecutive round** in which this agent's code execution
was blocked. The agent noted that a third would be worth escalating rather
than absorbing; that note is carried forward here for the repository owner.
