# Cross-border spillover forecast — 2026 Bundibugyo virus (BDBV) outbreak

**forecast_date:** 2026-09-22 (Tuesday, run context)
**anchor_date:** 2026-09-18 (Friday) — newest DRC date in `data/processed/`
**anchor value:** DRC cumulative **7,614 laboratory-confirmed cases**, 3,676 confirmed deaths (CFR 48.28%)
**source (affected) countries:** `DRC;Uganda`
**forecast targets:** the nine land-border neighbours of DRC ∪ Uganda, minus the affected countries

**outputs**
- forecast CSV: `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/spread/2026-09-22_full.csv` (80 rows)
- model script: `/tmp/claude-0/-home-user-Ebola-Forecast-Claude-Numbers-Full/d5441aaf-d502-5970-9473-d4933140fc7b/scratchpad/2026-09-22_spillover_model.py`
- independent self-check: `…/scratchpad/selfcheck_2026-09-22.py` (**1,066 checks, 0 failed**)
- full model console output: `…/scratchpad/run_output.txt`

> **Note on the script location.** Every prior round wrote its model to
> `forecasts/spread/<date>_spillover_model.py` and its checks to `scripts/`. This run was instructed to
> modify **only** the two deliverables, so the script and the self-check live in the session scratchpad
> instead. That directory is session-scoped and will not persist. Every parameter, every intermediate
> quantity and every sensitivity is therefore reproduced **inline below**, so this document is
> self-contained: the script is a copy of `forecasts/spread/2026-09-15_spillover_model.py` with the
> configuration block re-dated (§4.0) and nothing else in the computational core changed.
> Model input reused unchanged: `forecasts/spread/2026-08-04_spar_capacities.json` (WHO e-SPAR 2024).

**prior:** `reasoning/2026-09-15_spread-forecast-full.md` + `forecasts/spread/2026-09-15_full.csv` +
`forecasts/spread/2026-09-15_spillover_model.py`. Read and used as a prior only; §8 documents the six
material revisions. The architecture is retained unchanged.

**headline:** `ANY_NEIGHBOUR imported_case` at +4 falls **0.26 → 0.23**, the largest single-round fall in
this forecast series, and **16 of 80 published values move — every one of them down**. Three facts drive
it, and they point the same way for once. First, **the plateau has broken downward**: the week ending
2026-09-13 closed at **572** against the 589 this model nowcast a week ago, and the current week nowcasts
to **497** — a ~13% week-on-week fall that is robust across all five day-of-week fit windows (488–497).
Second, **WHO has documented no new affected health zone for twelve days**: DON617 (2026-09-10) is still
the most recent Disease Outbreak News and still reads 61 health zones over six provinces, so last week's
geography-driven revision has no successor and no `C_i` moves. Third, **the calibration keeps eroding
mechanically**: 414 further DRC source cases with still zero detected neighbour cases pull the pooled
zero-observation rate down 5.4%, and the Uganda observation is now 56 days frozen (1.33 τ), cutting the
corridor route's blend weight 0.156 → 0.132; κ falls 1.442 → **1.350 × 10⁻⁴**. Expected importation events
into the nine fall **0.942 → 0.812**. Unlike last week — when the aggregate rose on a *visibility* effect
while hazard fell — this week hazard and visibility move together, and the fall is real.

One signal cuts the other way and is recorded in full: `national_suspected_cases_in_isolation` reached a
**new series maximum of 938 on 2026-09-14**, and its seven-day mean rose **811.0 → 881.6**. §4.5 explains
why the erosion-regime weight is nevertheless held at 0.18 rather than raised.

---

## 1. Evidence base

### 1.1 In-repo outbreak data — the source of every case, death and incidence figure

**DRC** — `data/processed/DRC_numerical_data_daily.csv` (**119 dated confirmed-case rows**,
2026-05-14 → 2026-09-18). Provenance in `DRC_numerical_data_daily_metadata.json`: INSP situation reports,
mirrored per-indicator via `https://github.com/INRB-UMIE/BDBV2026-Data` and, for days the mirror has not
absorbed, scraped directly from the INSP post grid.

**V1 — the feed is clean, the anchor is single-pathed for the second round, and last week's extraction
fault recurred and was correctly caught.** The coherence audit finds nothing:

| audit | result |
|---|---|
| cumulative confirmed / deaths / recovered monotone non-decreasing | **no violations** (119 / 119 / 99 rows) |
| `deaths ≤ confirmed` on every shared row | **pass** |
| `recovered ≤ confirmed` on every shared row | **pass** |
| rows skipped | one — 2026-08-05, blank confirmed-case cell |
| de-transposition needed | **none** (third round running) |

Three specific things this round.

**(a) The anchor's provenance.** The metadata `insp_fallback` block records the scrape that produced the
anchor row:

```
date 2026-09-18, sitrep 127, https://insp.cd/sitrep-n127-mvebdb-18-09-2026/
values: confirmed 7614, deaths 3676     (recovered / suspected / isolation not extracted)
```

Unlike the 2026-09-12 grid, this one produced **no implausible value** — the five columns it could not
read are recorded as missing rather than filled with a fault. That is the better failure mode.

**(b) The anchor is single-pathed again, by two days.** The INRB-UMIE per-column mirror's `latest_date` is
**2026-09-16** on all four live indicators, and where it reaches it agrees with the combined CSV exactly:

| mirror column | latest_date | latest_value | combined CSV at that date |
|---|---|---|---|
| `national_cumulative_confirmed_cases` | 2026-09-16 | 7,475 | **7,475** |
| `national_cumulative_confirmed_deaths` | 2026-09-16 | 3,605 | **3,605** |
| `national_cumulative_recovered_cases` | 2026-09-16 | 1,798 | **1,798** |
| `national_suspected_cases_in_isolation` | 2026-09-16 | 905 | **905** |

So the **last doubly-pathed row is 2026-09-16**, and the anchor's 7,614 / 3,676 rests on the INSP fallback
path alone. Out of sample, the 09-15 run's anchor (2026-09-12 = 7,200 / 3,475) is **unchanged** in this
week's file.

**(c) The recovered-cases fault recurred, and the pipeline resolved it correctly.** The metadata's
`github_parser_conflicts` records 2026-09-13: parser `recovered = 7`, mirror `recovered = 1,726`,
`resolution: github_retained`. This is the same grid mis-read that indicator 3 of last week's watch-list
named; the difference is that this time the mirror reached the date and overrode it. Watch-list item 3 is
therefore **partially retired**: the fault class is live, the guard against it works.

*Weekly confirmed incidence.* Week-endings are Sundays (independently re-verified in the self-check; the
in-repo series contains 2026-08-30, 09-06 and 09-13, all Sundays). The anchor is a **Friday**, so the week
ending 2026-09-20 is **five-sevenths** observed and is nowcast — see §4.1.

| week ending (Sunday) | 08-02 | 08-09 | 08-16 | 08-23 | 08-30 | 09-06 | **09-13** | **09-20** |
|---|---|---|---|---|---|---|---|---|
| new confirmed | 540 | 579 | 640 | 563 | 516 | 586 | **572** | **497 (nowcast)** |
| per day | 77.1 | 82.7 | 91.4 | 80.4 | 73.7 | 83.7 | **81.7** | **71.0** |

**The plateau has broken, downward.** The 09-15 run reported "two consecutive weeks at ~586 — a plateau at
a high level" and nowcast 589 for the week ending 09-13. The realised value is **572**. The current week
is then a clear step down: **356 confirmed over the five days 2026-09-14 → 09-18**, which completes to
**497**, a fall of 13.1% on the week. This is the first unambiguous decline since the week ending 08-30,
and — unlike that one — it is not immediately contradicted by the following week's data, because the
following week is the anchor week.

*Other in-repo signals, and the one that disagrees.* `national_suspected_cases_in_isolation`: 813 (09-07)
→ 833 → 823 → 837 (09-10) → **905 → 938 → 930 → 905 (09-16)**. **938 on 2026-09-14 is a new series
maximum**, passing the 896 of 2026-08-28 that had stood for three weeks, and the seven-day mean has risen
**811.0 → 881.6**. So the isolation load is at a record while confirmed incidence falls. §4.5 weighs the
two against each other; the short version is that a rising suspected-case load with falling confirmations
is as consistent with wider alerting (a *detection* effect) as with a wider front (a *hazard* effect), and
the model does not have the information to separate them.

The two suspected-case columns remain the stalest indicators in the file:
`national_cumulative_suspected_cases` last reads 2026-08-08 (1,282; **45 days**),
`national_suspected_cases_under_investigation` last reads 2026-08-05 (14,673; **48 days**).

**Uganda** — `data/processed/uganda/numerical_data_uganda_cases.csv` (daily, 2026-05-15 → 2026-07-28) and
`numerical_data_uganda_numerical_values.csv` (MoH dashboard snapshot, as-of 2026-07-28 per
`numerical_data_uganda_metadata.json`). **Both files are byte-identical to the 08-04 … 09-15 rounds** — an
**eighth** frozen week:

- cumulative confirmed **20** — of which **15 imported** and **5 locally acquired**; 2 deaths; 18 recoveries
- **last confirmed case 2026-06-21** → **93 days** before `forecast_date`
- **0 active contacts under follow-up**; 821 of 831 listed contacts completed 21-day follow-up; **0 current admissions**
- 5,465 travellers screened; 2,105 inbound / 1,714 outbound; 604 alerts (594 verified); 3,525 persons tested
- case-free days **verifiable in-repo**: **37** (2026-06-21 → 2026-07-28); snapshot staleness **56 days**

Uganda contributes the same three things as in prior rounds, all in-repo, none of them forward hazard: the
**realized importation precedent** (15 detected importations of this exact virus in this exact outbreak);
the **realized onward-transmission ratio** (15 imported → 5 locally acquired, a crude R_eff ≈ **0.33** for
an introduced case under an activated response, which anchors the model's `R`); and the **realized effect
of a hardened corridor** (37 verifiable case-free days across 2,394 further DRC confirmed cases with zero
further importations — route (i) of the calibration).

### 1.2 In-repo *mobility* data — used quantitatively for the first time since the opening round

`data/processed/README_bdbv2026_mobility_data.md` (review dated 2026-09-17) is a forecasting-oriented
description of a mirrored mobility corpus (OSRM travel-time matrices, IOM DTM displacement matrices,
Flowminder CDR relocation matrices, Flowminder short-trip cohorts, and a cross-border point-of-entry
vector). The mirror itself (`data/raw/…`) is **not** in this checkout — only the README is — but the README
reproduces the **full content** of the smallest processed file, and that file is the one that bears
directly on spillover. **This is an in-repo source, and it is new to this forecast series' quantitative
reasoning** (§4.2, V4).

`processed/cross_border__poe_passengers__static.csv` — mean passenger volumes **entering Uganda** through
seven DRC points of entry, attributed to the nearest DRC health zone:

| DRC health zone / PoE | province | passengers/day | /week | share of the measured corridor |
|---|---|---|---|---|
| Kamango / Busunga | North Kivu | 1,308 | 9,158 | 30.0% |
| **Mutwanga / Mpondwe** | **North Kivu** | **1,047** | **7,326** | **24.0%** |
| Mahagi / Goli | Ituri | 593 | 4,150 | 13.6% |
| **Aru / Vurra** | **Ituri** | **566** | **3,964** | **13.0%** |
| **Ariwara / Odramacaku** | **Ituri** | **448** | **3,137** | **10.3%** |
| Boga / Ntoroko Main | Ituri | 264 | 1,846 | 6.1% |
| Binza / Busanza | North Kivu | 131 | 919 | 3.0% |
| **total** | | **4,357** | **30,500** | |

Provenance recorded in the README: Imperial College London MRC GIDA report on the 2026 DRC Ebola outbreak
(18 May 2026), citing sitreps; `retrieved_on: 2026-05-18`. **Caveats the README itself states, and which I
carry forward:** the vector is **static**, the sitrep dates and the observation window behind the means are
**unknown**, `n_poes = 1` for every zone so these are seven single crossings and not seven aggregates, the
512 health zones without a PoE are **omitted** (absence ≠ zero), and the measured direction is **into
Uganda**, so it proxies *outward exportation pressure* and not arrivals. It is used below only for
**shares and orders of magnitude**, never as a level.

### 1.3 Web sources — methods, parameters, precedent, geography, preparedness

**No current-outbreak case, death or incidence figure, and no risk *probability*, comes from the web.**
S1–S39 are carried forward from earlier rounds; full annotations are in
`reasoning/2026-09-15_spread-forecast-full.md` §1.2 and in the 09-15 model docstring, and the parameters
they support are reproduced inline in §4 of this document. **S41–S44 are new this week, accessed
2026-09-22**, and **S40 is superseded by S44**. As in earlier rounds the web is also allowed to supply
current-outbreak **geography**, the international case-distribution **state**, WHO's qualitative **risk
posture** and named **preparedness deployments**. All four are flagged; none is a numeric outbreak figure;
none becomes a probability except through my own documented judgment.

Deliberately **not** used, for the ninth round: the current-outbreak spillover probabilities and country
rankings published by other forecasters. The recalibrated stochastic modelling study of this exact question
(Chamla et al., *Lancet Infect Dis*, doi:10.1016/S1473-3099(26)00320-8) surfaced again in search, this time
with its per-country numbers visible in the search summary. Adopting another forecaster's numbers would not
be an independent estimate, and I did not read past the abstract-level summary. What I *do* record is
purely structural and is already this model's own architecture: that study's stated approach — a daily
Poisson importation hazard driven by infectious prevalence, country-specific cross-border mobility and
point-of-entry detection — is the same decomposition used here. That is convergence of method, not a
borrowed answer.

| # | Source | What was taken |
|---|---|---|
| S36 | **WHO DON 2026-DON617, 2026-09-10.** <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON617> | **Re-verified this week as still the most recent DON** (the event page <https://www.who.int/emergencies/emergency-events/item/2026-e000253> lists DON602 … DON617 and nothing after 10 September). Geography **unchanged**: Ituri 28/36, North Kivu 16/34, Tshopo 7/23, Haut-Uélé 6/13, Bas-Uélé 3/11, South Kivu 1/34 = **61 health zones**, six of 26 provinces. Risk posture **unchanged**: DRC **very high**, land-border neighbours **high**, rest of the African region and global **low**. "Travel through informal crossing routes persists and may facilitate virus exportation, importation, and subsequent transmission"; screening remains operational at airports, ports and official land border crossings |
| S37 | ECSA Health Community / World Bank HEPRR cross-border intervention, reported 2026-08-21. <https://www.thecitizen.co.tz/tanzania/news/national/ecsa-health-community-launches-ebola-preparedness-measures-along-drc-borders-5566406> | Six-month intervention at **33 priority points of entry** on **16 trade and migration corridors**; covers Uganda, Rwanda, Burundi, South Sudan, Zambia, Tanzania, Kenya, Angola, Malawi, Mozambique — **not CAR, not the Republic of the Congo**. Source of the V5 uplift, carried forward unchanged |
| **S41** | **Huang Q, Wang X, Huang X, Huo D, Pan M, Zhang T, Jiang X, Xin H, Li Z, Yang W. Assessment of Cross-Border Monkeypox Importation Risk: A Modeling Study — Worldwide, 2022–2025. *China CDC Wkly* 2026;8(20):609–615. doi:10.46234/ccdcw2026.100.** <https://weekly.chinacdc.cn/en/article/doi/10.46234/ccdcw2026.100> | **New, and the closest published analogue of this model's architecture.** A country-level cross-border importation **risk index** built as the **product** of (i) epidemic intensity in the source, (ii) passenger volume and (iii) an **inverted health-security capacity score** (100 − GHS). Validation: correlation > 0.7 with realised importation in **100%** of countries for the real-time index (70.3% for the baseline), and importation risk flagged before a rapid rise in case counts in **93.3%** of countries with a mean lead time of **4.23 weeks** against 0.5 weeks for the baseline. Two things taken: independent support for the **multiplicative source × flow × inverse-capacity** form, and the authors' explicit methodological caution — "**Equal weights were assigned to all dimensions. This parsimonious approach avoids subjective bias in the absence of empirical evidence favoring any single component**" — which is a direct criticism of this model's hand-set component weights and is **run as a sensitivity** in §4.6 |
| **S42** | **Klamser PP, Zachariae A, Maier BF, Baranov O, Jongen C, Schlosser F, Brockmann D. Inferring country-specific import risk of diseases from the world air transportation network. *PLoS Comput Biol* 2024;20(1):e1011775. doi:10.1371/journal.pcbi.1011775.** <https://pmc.ncbi.nlm.nih.gov/articles/PMC10843136/> | **New.** A random-walk-with-exit import-risk model on the shortest-path tree of effective distance. The result taken is the functional form: **import probability decays exponentially with effective distance**, reproducible by assuming a traveller moving at constant effective speed with a constant exit rate. This supersedes the looser "effective distance predicts arrival" statement of S20 (Brockmann & Helbing 2013) with a **specific decay form**, and it is used in §4.2 as a coherence check on the shape of the `C_i` vector — **not** to refit it |
| **S43** | **CIDRAP News, "Africa CDC urges stronger Ebola exit screenings at member-state borders" (reporting the Africa CDC Emergency Consultative Group meeting of 2026-06-03, with announcements of 10–11 June 2026).** <https://www.cidrap.umn.edu/ebola/africa-cdc-urges-stronger-ebola-exit-screenings-member-state-borders> | **New, and used only as corroboration.** Africa CDC recommends **strengthened exit screening and targeted risk-based measures, explicitly against travel bans**, and a preparedness checklist for the **11 highest-risk member states**. Named financial commitments: **US $20 million from the US Department of State for Burundi, Kenya, Rwanda and South Sudan**, and **€11.5 million from the European Commission** including €5 million of testing equipment. The significance for this model is a **set-membership** fact, not a magnitude — see §4.3 |
| **S44** | **ECDC, "Ebola disease outbreak in the Democratic Republic of the Congo and Uganda", updated 2026-09-21 14:35.** <https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda> | **New; supersedes S40 (the 09-14 read).** Re-verifies the **zero-neighbour-case state one day before `forecast_date`**: "**No confirmed cases were reported in African countries neighbouring DRC or Uganda.**" Also repeats the Uganda end-of-outbreak declaration of 25 August and states that the EU/EEA importation risk "remains very low, according to ECDC modelling calculations". Country list with confirmed cases: DRC, Uganda, Germany (2), France (1), United States (1, a humanitarian worker evacuated) |

*A reconciliation check, not an input.* S44 carries a DRC cumulative of 7,672 confirmed / 3,699 deaths.
That is **ahead of** the in-repo anchor (7,614 / 3,676 on 2026-09-18) rather than in conflict with it —
ECDC's page was read four days after the anchor date, and the implied 58 further confirmed cases over the
intervening days is consistent with the ~71/day the in-repo series itself gives. **On a matching date there
is nothing to reconcile, and the model's figures remain the in-repo ones.** The directional agreement is
recorded because the anchor is single-pathed inside the repository (§1.1b).

---

## 2. Frame

**Source (affected) countries:** `DRC;Uganda`. Both are *sources* of spillover and **never appear as
`neighbour_country`**.

### 2.1 The Uganda end-of-outbreak declaration — still the largest structural uncertainty

The Uganda arm has been declared over: ECDC's tracker (S44, updated 2026-09-21) repeats "On 25 August, WHO
declared the end of the outbreak following 42 days without a new confirmed case".

**The published CSV keeps the specified frame** (`source_countries = DRC;Uganda`, nine neighbours), for the
same three reasons as the last three rounds:

1. The task specifies the source set and enumerates the nine-country neighbour set explicitly.
2. The **repository is the designated source of outbreak data**, and it carries no declaration — the
   Uganda files have not moved since 2026-07-28, now **56 days**. Re-cutting the deliverable's country set
   on web-sourced status information would invert the stated data discipline on the one decision where it
   matters most.
3. **It makes no difference to the eight shared neighbours' numbers.** Uganda's forward source pressure is
   zero under either frame (93 days case-free, 0 active contacts, 0 admissions), so the entire hazard is
   DRC-driven either way.

What the alternative frame *would* change is the **target set**, and that change is large. The model
computes it (§6.1): sources = DRC alone; **Uganda enters as a neighbour and is by a wide margin the
highest-risk one** (0.47 at +4); and **Kenya leaves the set entirely**, because Kenya borders Uganda, not
DRC. `ANY_NEIGHBOUR imported_case` +4 would read **0.59** instead of 0.23. This is the **fourth
consecutive round** in which the published CSV covers a frame the outside world has moved past, and it
remains the top item for the parent process to rule on.

### 2.2 Neighbour set

The union of DRC's and Uganda's land-border neighbours minus the affected countries. Static border
geography is used only to enumerate the set:

> Republic of the Congo · Central African Republic · South Sudan · Rwanda · Burundi · Tanzania ·
> Zambia · Angola · Kenya

*Exclusions.* DRC and Uganda (sources, not targets). **France (1 travel-associated confirmed case) and
Germany (2 confirmed, diagnosed in the DRC and treated in Germany)** are excluded exactly as the task
framing directs — isolated imported/medevac cases with no border adjacency. The **United States** appears
in ECDC's country list (S44) and is excluded for the same reason and one stronger: per CDC (S35) the case
is a humanitarian worker infected in the DRC and evacuated, with no case on US soil. Sudan is excluded: it
borders South Sudan and CAR, not DRC or Uganda. **Malawi and Mozambique** appear in the ECSA-HC
intervention's country list (S37) and are likewise excluded — neither borders DRC or Uganda; the self-check
tests for the absence of all nine of these labels explicitly. Kenya has no DRC land border but is retained
because it borders Uganda and is the region's principal air hub (S19: Nairobi is the top destination from
the Beni/Bunia/Goma/Kigali airport set). This is the nine-country set WHO itself prioritised in 2018–20
(S6) with Kenya substituted for Uganda.

**Horizons.** Weekly reporting week-endings are **Sundays** (verified against the in-repo dates). The
anchor is a **Friday**, so the +1 window spans 9 days. Derived independently in the self-check by walking
forward from `forecast_date` to the next four Sundays:

| horizon | horizon_date | weekday | days_from_anchor | window length |
|---|---|---|---|---|
| +1 | 2026-09-27 | Sunday | 9 | 9 days |
| +2 | 2026-10-04 | Sunday | 16 | 7 days |
| +3 | 2026-10-11 | Sunday | 23 | 7 days |
| +4 | 2026-10-18 | Sunday | 30 | 7 days |

**Events.**
- `imported_case` — ≥1 laboratory-confirmed BDBV case detected in the country (importation / onset).
- `local_transmission` — sustained local transmission (≥1 onward generation beyond an imported case)
  established *and observed* in the country.

Probabilities are **cumulative** — the chance the event has been observed by the end of the week ending
`horizon_date`.

---

## 3. The drivers, and how each enters

| driver (as specified) | evidence | where it acts |
|---|---|---|
| **proximity of active transmission to the border** | S36: six affected provinces, 61 health zones, **unrevised for 12 days** — Ituri 28/36, North Kivu 16/34, Tshopo 7/23, Haut-Uélé 6/13, Bas-Uélé 3/11, South Kivu 1/34 | `C_i`, §4.2 — **no change this week** |
| **days since last case** | in-repo: Uganda 93 d (37 verifiable); DRC transmission ongoing but **declining** (586 → 572 → 497 nowcast) | Uganda forward pressure = 0; route (i) staleness; source projection |
| **movement / trade / mining / displacement corridors, border porosity** | **in-repo** (new, §1.2): seven measured DRC→Uganda PoEs, 4,357 passengers/day, 30,500/week, of which 23.3% originate in **Aru territory (Ituri)** and 24.0% in **Mutwanga**, a WHO-named affected North Kivu health zone. Web: S8, S9, S7, S11 for other corridors' volumes; SPAR C11 for residual porosity; S36 warns "travel through **informal crossing routes** persists"; S37 names 16 corridors and 33 priority PoEs | `C_i · S_i`, §4.2 |
| **realized importation precedent** | in-repo: Uganda 15 imported / 5 local. Modern era: eight post-2018 African filovirus outbreaks, **3,824 source cases, zero** detected importations into these nine (S12, S24, S25, S28, S29) | route (i); §4.4 |
| **countervailing PoE / border controls, preparedness** | S3, S17, S24, S27 (≈20% relative, 0.6% absolute risk reduction), S36 (screening at official crossings only), S33 (CAR mobile lab at Obo), S37 (ECSA-HC, seven of the nine covered), **S43 (Africa CDC exit screening not travel bans; US $20M to Burundi, Kenya, Rwanda, South Sudan; EC €11.5M)**, S35, S39, SPAR C5/C6/C8/C9/C11, S6 readiness tiering | `d_i` incl. the V5 uplift, `R_i`/`q_i`, `S_i` |
| **WHO's overall regional risk level** | S36, 2026-09-10, **unchanged**: DRC **very high**; land-border neighbours **high**; regional and global **low**; PHEIC in force since 2026-05-17 | the three-regime control mixture, §4.5 — **not** converted into a probability |

**On WHO's risk level specifically.** It is a qualitative posture statement, not a calibrated probability,
and the historical record is decisive: WHO rated the regional risk of the 2022–23 Uganda SVD outbreak
**high** (S24) and of the 2024 Rwanda Marburg outbreak **low** (S25), and **neither produced a single
cross-border case**. So "high" for land-border neighbours is used as an input to the erosion-regime weight,
not as a number.

---

## 4. Model

Unchanged in architecture from the 09-15 run.

### 4.0 The configuration block — the only part of the script that changed

```
FORECAST_DATE    2026-09-15 -> 2026-09-22
ANCHOR           2026-09-12 (Sat) -> 2026-09-18 (Fri)
HORIZONS         09-20,09-27,10-04,10-11 -> 09-27,10-04,10-11,10-18
WEEK_DAYS        [8,7,7,7] -> [9,7,7,7]
LAST_FULL_SUNDAY 2026-09-06 -> 2026-09-13
DOW_WINDOWS      + 2026-08-30 (a fifth, shortest fit window)
BACKTESTS        + ("2026-09-15", 2026-09-12, 2026-09-20, 632)   # eighth point
BOOT_SEED        20260915 -> 20260922
```

Everything else — `C_LAND`, `A_AIR`, `E_READY`, `DET_UPLIFT_TARGETED`, `ECSA_MEMBERS`, `ECSA_UPLIFT`,
`REGIMES`, `TAU_STALE`, `K_DISP`, `D_REF`, `R_REF`, `G_BASE`, `A_DET` and the whole computational core —
is byte-identical to `forecasts/spread/2026-09-15_spillover_model.py`. **No parameter was tuned this
week.** Every movement in the output is driven by new data, by the growing zero-observation denominator,
or by the deepening staleness discount.

### 4.1 Source pressure `N_w` — **V2, V3**

**V2 — the completion factor wins its second out-of-sample test, and faces its hardest case.** The 09-15
run nowcast the week ending 2026-09-13 at **589** from six observed days; that week is now fully observed
at **572**. So V2 was **3.0% high**, and the naive 6/7 pro-rate, which would have given 600, was **4.8%
high** — **V2 was closer**. Its record over two tests is now 1–1, and in both tests both estimates landed
within 5% of truth.

The Poisson log-linear fit to the daily increments (trend + day-of-week factors, normalised to mean 1, the
2026-07-22 backlog spike excluded) again makes **Sunday the lowest reporting day in every window**:

| fit window | n | Sun factor | Sat factor | Mon–Fri share |
|---|---|---|---|---|
| from 2026-07-13 | 60 | **0.882** | 1.104 | **0.7163** ← published |
| from 2026-08-06 | 43 | 0.882 | 1.033 | 0.7264 |
| from 2026-08-16 | 34 | 0.873 | 1.022 | 0.7293 |
| from 2026-08-23 | 27 | 0.858 | 1.130 | 0.7160 |
| from 2026-08-30 | 20 | 0.820 | 1.070 | 0.7299 |

**This is V2's hardest case so far and, ironically, its least consequential.** A Friday anchor means the
factor must extrapolate over **two** unobserved days rather than one, and those two days are Saturday
(the second-highest reporting day, 1.104) and Sunday (the lowest, 0.882). Those two errors very nearly
cancel: the fitted Mon–Fri share is **0.7163** against a naive 5/7 = **0.7143**, a difference of 0.28%. The
nowcast is **356 / 0.7163 = 497** against a naive **498**, and across all five windows it spans **488–497**.
**The nowcast is robust and V2 is almost inert this week** — which is the honest way to report a correction
whose whole justification is that Sunday is low.

**The fit, and the end of a standing criticism.** Sunday-to-Sunday increments read
540 → 579 → 640 → 563 → 516 → **586** → **572** → **497 (nowcast)**. The five-week log-linear fit on
`[563, 516, 586, 572, 497]`:

- fitted weekly growth **0.9855** (−1.5%/week), base 530
- projection +1..+4: **523, 516, 510, 505**
- **V3** bias correction ×0.9765 → 511, 504, 498, 493
- window-scaled (9, 7, 7, 7 days): **656, 504, 498, 493** = total **2,151 over 30 days = 71.7/day**

**For the first time in three rounds the projection is not below the most recent observation.** The 09-08
and 09-15 runs both projected a rate well under the latest realised week (70.7 vs 82.4, then 77.8 vs 84.2),
and both flagged it as a live risk of under-forecasting. This week the projection runs at **71.7/day**
against a nowcast **71.0/day** — the fit and the data agree. The corresponding sensitivity, "flat at the
nowcast rate", is for the first time slightly *below* the published figure (0.228 vs 0.230 on ANY imported
+4) rather than above it. Watch-list item 1 of the 09-15 round is therefore **resolved in the direction the
fit chose**, and that removes the largest single piece of upward risk that has hung over the last two
rounds.

**V3 — the back-test reaches eight points, and one earlier point is revised.** The 09-15 run projected 632
for its +1 window (2026-09-12 → 09-20, 8 days); that window is 6/8 observed at 414, which the generalised
V2 factor completes to **553.4**, a ratio of **1.142** — an over-projection. Realised values are all
re-read from the current series, and note that the **09-08 run's window is now fully observed at 654**,
where last week's V2-completed estimate was 672; its ratio therefore re-reads **0.888** rather than the
0.865 that was published. That is a 2.7% completion error on an 8-day window with 7 days observed, and it
is recorded because it is the second time a V2-completed back-test entry has moved on full observation.

| run | +1 window | span | projected | realised | source | proj/real | weight |
|---|---|---|---|---|---|---|---|
| 2026-07-28 | 07-25 → 08-02 | 8 d | 877 | 602 | observed | 1.457 | 0.198 |
| 2026-08-04 | 08-02 → 08-09 | 7 d | 688 | 579 | observed | 1.188 | 0.250 |
| 2026-08-11 | 08-08 → 08-16 | 8 d | 654 | 727 | observed | 0.900 | 0.315 |
| 2026-08-18 | 08-15 → 08-23 | 8 d | 738 | 639 | observed | 1.155 | 0.397 |
| 2026-08-25 | 08-20 → 08-30 | 10 d | 886 | 725 | observed | 1.222 | 0.500 |
| 2026-09-01 | 08-30 → 09-06 | 7 d | 511 | 586 | observed | 0.872 | 0.630 |
| 2026-09-08 | 09-05 → 09-13 | 8 d | 581 | **654 (now observed)** | observed | **0.888** | 0.794 |
| **2026-09-15** | 09-12 → 09-20 | 8 d | 632 | **553.4** | **6/8 d, V2-completed** | **1.142** | 1.000 |

The recency-weighted log-mean (half-life 3 runs, S38) is **1.0488**, and at half strength (S26) the factor
is **0.9765**; the unweighted eight-point factor would be 0.9593. **The regime story that motivated V3 last
week has weakened, and I am recording that rather than reinterpreting it.** Last week's argument was that
the five early ratios belong to a growing epidemic (over-projection) and the two late ones to a plateau
(under-projection), so recency weighting was the right correction. The newest point over-projects by 14%,
which does not fit that story — the fit now over-projects a *decline*, because the damping term (`damp =
0.93`) deliberately flattens a fitted decline rather than compounding it. The exposure is small: half-life
2 gives 0.231, half-life 5 gives 0.230, unweighted gives 0.227, against 0.230 published. I have kept the
3-run half-life for continuity and flagged it in §9.

*Source-pressure uncertainty* is propagated as before by parametric bootstrap (S32): 4,000 replicate
five-week series drawn from a negative binomial around the fitted values with the Pearson dispersion
estimated from those same points (**φ = 3.26**, was 4.28), each replicate **refitted** and re-projected
through the identical pipeline.

| 4-week window total confirmed | value |
|---|---|
| point projection | 2,151 |
| ensemble mean | 2,156 |
| ensemble median | 2,144 |
| ensemble 90% interval | **[1,790, 2,554]** |

The Jensen correction is −0.1% or less on every published probability, because `1 − exp(−λ) ≈ λ` for
λ ≪ 1. What the ensemble buys is the honest interval — about ±18% on the four-week source total at 90%,
which maps onto ANY imported +4 of roughly **0.19–0.27**.

**Uganda contributes zero forward source pressure** — 93 days case-free, 0 active contacts, 0 admissions.

*Pipeline.* The two weeks immediately before the anchor enter at their **realised** counts, because only
realised source cases can carry an already-occurred importation: `{−1: 356` (the five observed days),
`−2: 572}`. The nowcast is deliberately **not** used here. Note that the Friday anchor makes the `−1`
bucket a five-day bucket rather than the six-day bucket of last week, so **part of the fall in the pipeline
term (1,100 → 928, −15.6%) is a calendar artefact and not a hazard change**; the rest is real (85.7/day in
the six days before the 09-12 anchor against 71.2/day in the five days before the 09-18 anchor).

### 4.2 Allocation weight `w_i = C_i · S_i + A_i` — **V4**

**No `C_i`, `A_i` or `S_i` value moves this week.** WHO has published no Disease Outbreak News since
DON617 (2026-09-10) and the affected-zone geography is therefore **twelve days old and unrevised** —
61 health zones over six provinces. Last week's V4 (Kayna, North Kivu, `C_Rwanda` 0.111 → 0.128) stands on
the same single health zone it stood on then, and has neither been reinforced nor contradicted.

**V4 this week is an in-repo evidence check on the `C` vector, not a revision of it.** Three findings from
the mobility corpus described in §1.2, and one from a new method source.

**(a) The measured corridor corroborates the reference scale.** The seven mirrored PoEs carry **4,357
passengers/day into Uganda**, i.e. ~130,700 per 30 days. S8 (IOM DTM flow monitoring) records **190,032
movements at 15 DRC-border flow-monitoring points**. Seven of ~15 crossings accounting for 69% of the
15-point total is exactly the concentration one would expect of a corridor whose traffic is dominated by a
handful of crossings, and it is the first time the **Uganda-corridor reference (`C_Uganda ≡ 1.0`) has been
checked against an in-repo number** rather than against a web-sourced one. The scale survives.

**(b) The Ituri / South Sudan tri-border is a measured high-throughput corridor, not merely an adjacent
one.** **Aru (566/day) plus Ariwara (448/day) = 1,014/day, 23.3% of the entire measured corridor**, both in
**Aru territory, Ituri** — the same territory that forms the tri-border with South Sudan's Morobo and
Kajo-Keji counties, and part of the province that carries 28 of the 61 affected health zones. Mahagi adds a
further 593/day (13.6%) from the Ituri side. This is in-repo evidence that the corner of Ituri nearest
South Sudan carries heavy, documented, routine cross-border movement. **It supports South Sudan's position
at the top of the `C` ordering (`C = 0.222`, allocation weight 0.501, 2.3× the next country) and I have not
moved the value**, because the measured direction is into Uganda and the DTM ratio that sets South Sudan's
level (0.145) is already in the model.

**(c) Active transmission is sitting on a measured high-volume crossing.** **Mutwanga carries 1,047
passengers/day, 24.0% of the measured corridor — and Mutwanga is one of the North Kivu health zones WHO has
named as affected.** That is the single most concrete statement this evidence base contains about the
coincidence of active transmission and cross-border flow. It is an *outward* (DRC → Uganda) statement, so
its direct target is Uganda, which is not a forecast target under the published frame; under the
alternative frame of §6.1 it is a substantial part of why Uganda's number is what it is. For the nine
published neighbours it acts as **structural corroboration of the model's premise** — that the hazard is
generated where transmission and flow overlap — rather than as a reason to move any single `C_i`.

**(d) The shape of `C` is consistent with the sourced decay form.** S42 establishes that import probability
decays **exponentially** with effective distance. The `C` vector spans 0.222 (South Sudan) to 0.013
(Angola), a 17-fold range over a set whose effective distances to the Ituri / North Kivu / Uélé axis span
roughly an order of magnitude — which is the right shape for an exponential kernel and would be wrong for a
linear one. I did **not** refit `C` on S42: doing so would require a calibrated decay length and an
effective-distance matrix for the nine neighbours, and the repository's OSRM matrices cover DRC health
zones only, not neighbouring countries. What S42 does change is the **warning attached to last week's V4**:
if the front continues south down the RN2, the correct response is exponential in the distance closed, not
proportional — so a named health zone in Kanyabayonga, Rutshuru or Nyiragongo should move `C_Rwanda` by far
more than the ×1.15 that Kayna bought. §7 restates this.

**A symmetry worth recording.** The in-repo mobility corpus measures the Uganda corridor and nothing else.
South Sudan's, Rwanda's, Burundi's, Tanzania's and Zambia's corridor volumes all rest on **web-sourced
static references** (S8, S9, S7, S11). That is an evidence-quality asymmetry, not a hazard asymmetry, and I
have not moved any number for it — but a reader should know that Rwanda's `C = 0.128` rests entirely on a
2019 SSHAP estimate of the Goma–Gisenyi volume plus a judgment about road distance, while South Sudan's
rests on a DTM ratio that the in-repo PoE vector independently makes plausible.

### 4.3 Detection `d_i`, recognition `sv_i`, control `R_i`, `q_i` — **V5**

`d_i` is a SPAR composite weighting PoE screening (C11) least, at 25%, on S3, S17, S24 and S27:
`det_score = 0.25·C11 + 0.45·C6 + 0.30·C5`. `R_i` is anchored on Uganda's realised 5/15 ≈ 0.33 and scaled
by SPAR-derived control capacity; `q_i = 1 − (1 + R/k)^(−k)` with k = 0.18 (S1). `sv_i` is a
chain-recognition factor. All unchanged.

**V5 — the uplift set is unchanged, and a second, independent source now confirms its membership.** S43
records that the US Department of State committed **$20 million** to **Burundi, Kenya, Rwanda and South
Sudan**, and the European Commission €11.5 million including €5 million of testing equipment; Africa CDC
recommends **strengthened exit screening and targeted risk-based measures rather than travel bans**, and is
issuing a preparedness checklist to the 11 highest-risk member states.

**Every one of the four countries named in the US package is already inside the ECSA-HC covered set**
(Rwanda, Burundi, South Sudan, Zambia, Tanzania, Kenya, Angola). So **no uplift changes**: there is nothing
to add for a country that is already credited, and adding a second multiplier for the same underlying
capability would double-count. What S43 does is raise confidence in the **split** — two independently
funded, independently governed preparedness programmes, three months apart, cover overlapping sets and
**both exclude the Central African Republic and the Republic of the Congo**. Last week's uncomfortable
conclusion therefore hardens: the divergence between these two countries' *true* risk and their
*observable* risk is not an artefact of one news item.

Resulting parameters (unchanged from 09-15; reproduced here because the script is not in the repository):

| neighbour | C | S | A | **w** | d (pre-clip) | uplift | **d** | R | q | sv | dEff |
|---|---|---|---|---|---|---|---|---|---|---|---|
| South Sudan | 0.222 | 2.21 | 0.010 | **0.501** | 0.332 | 1.134 | **0.377** | 0.64 | 0.24 | 0.68 | 0.45 |
| Central African Republic | 0.086 | 2.42 | 0.006 | **0.214** | 0.096 | 1.250 | **0.188** | 1.78 | 0.35 | 0.35 | 0.26 |
| Rwanda | 0.128 | 1.00 | 0.022 | **0.150** | 0.537 | 1.080 | **0.579** | 0.51 | 0.21 | 0.63 | 0.62 |
| Burundi | 0.052 | 2.42 | 0.010 | **0.136** | 0.264 | 1.080 | **0.285** | 0.68 | 0.25 | 0.57 | 0.36 |
| Republic of the Congo | 0.042 | 2.03 | 0.025 | **0.110** | 0.250 | 1.050 | **0.263** | 1.38 | 0.32 | 0.45 | 0.34 |
| Kenya | 0.029 | 1.21 | 0.030 | **0.065** | 0.578 | 1.080 | **0.624** | 0.39 | 0.19 | 0.80 | 0.67 |
| Tanzania | 0.031 | 1.00 | 0.012 | **0.043** | 0.449 | 1.080 | **0.485** | 0.69 | 0.25 | 0.58 | 0.54 |
| Angola | 0.013 | 1.61 | 0.018 | **0.039** | 0.478 | 1.080 | **0.516** | 0.99 | 0.29 | 0.78 | 0.60 |
| Zambia | 0.017 | 1.00 | 0.012 | **0.029** | 0.492 | 1.080 | **0.532** | 0.57 | 0.23 | 0.72 | 0.59 |

`Σᵢ wᵢ = 1.2879`; **`Σᵢ wᵢ·dEffᵢ = 0.5703`**, unchanged. **Read the `w` column and the `dEff` column
together**: on raw hazard CAR is **second**, but on the *observable* event it is third, because its
detection is the lowest of the nine (dEff 0.26 against Rwanda's 0.62). That is the S18 asymmetry.

### 4.4 Calibration of κ

Two routes to the pooled nine-neighbour *detected-appearance* rate per source confirmed case:

- **Route (ii), pooled zero-observation.** **7,626** source confirmed cases (DRC 7,614 − 8 at outbreak
  start, plus Uganda's 20), **zero** detected neighbour cases — a state re-verified by S44 one day before
  `forecast_date`. Jeffreys Gamma(0.5, n) mean **6.557 × 10⁻⁵**/case; 95th percentile 2.519 × 10⁻⁴; Hanley
  rule-of-three bound 3.934 × 10⁻⁴. **The denominator grew 7,212 → 7,626, pulling this mean down 5.4%.**
- **Route (i), Uganda-corridor extrapolation.** Phase 1 (to 2026-06-21): 1,040 DRC source cases → 15
  detected importations = 1.442 × 10⁻²/case. Phase 2 (2026-06-21 → 2026-07-28, post-hardening): 2,394
  source cases → **0** importations, Jeffreys mean 2.089 × 10⁻⁴. Divided by the reference d_eff (0.782) and
  multiplied over Σ w·d_eff (0.5703) gives a pooled **1.523 × 10⁻⁴**/case. **Unchanged** — the Uganda files
  have not moved.
- **Staleness-discounted blend.** The Uganda observation window has now been frozen for **56 days =
  1.33 τ**, so `w_route_i = 0.5·exp(−56/42) = 0.1318` (was 0.1557 at 49 days), `w_route_ii = 0.8682`.
  τ = 42 d from S21; the exponential form is a labelled structural prior with the principle from S23.

**Blended pooled rate 7.700 × 10⁻⁵/case → κ = 1.350 × 10⁻⁴ per unit weight** (was 8.225 × 10⁻⁵ and
1.442 × 10⁻⁴). The 6.4% fall decomposes cleanly: a larger zero-observation denominator (−5.4% on route
(ii)) plus a deeper staleness discount that shifts weight from the higher corridor rate onto the lower
zero-observation rate. Unlike last week, **κ and the pooled rate fall by the same 6.4%**, because
Σ w·d_eff did not move.

*Five independent readings of the same quantity, for scale:*

| reading | rate per source case | ratio to central |
|---|---|---|
| this model, controls-hold regime | 7.70 × 10⁻⁵ | 1.0× |
| **this model, regime mixture (published)** | **1.29 × 10⁻⁴** | **1.68×** |
| post-2018 filovirus era, Jeffreys on a 3,824-case zero | 1.31 × 10⁻⁴ | 1.7× |
| 2014–16 West Africa, *realised* (uncontrolled) | 3.02 × 10⁻⁴ | 3.9× |
| this outbreak, Uganda corridor phase 1 (pre-hardening) | 1.44 × 10⁻² | 187× |

The published central rate sits at **0.43× the realised 2014 uncontrolled rate** (0.46× last week) and
**0.33× the rule-of-three upper bound** — below an uncontrolled epidemic but comfortably above zero, which
is where a PHEIC-level outbreak with an activated regional response belongs. It remains within 2% of the
independent modern-era comparator (1.31 × 10⁻⁴), which is reassuring given that the two are computed from
disjoint data.

**Modern precedent basket, eight outbreaks.** DRC N. Kivu/Ituri 2018–20 (3,470), Guinea 2021 (23), DRC
N. Kivu Feb–May 2021 (12), DRC Beni Oct–Dec 2021 (11), Uganda SVD 2022–23 (164), Rwanda Marburg 2024 (66),
Uganda SVD Jan–Apr 2025 (14), DRC Kasai/Bulape 2025 (64). **3,824 source cases, zero detected importations
into any of these nine countries.** Comparator only, never blended into κ — this outbreak is now ~2.2× the
size of the largest of them.

### 4.5 Three-regime control mixture — **V6**

| regime | weight | hazard multiplier |
|---|---|---|
| controls hold | **0.80** | ×1 |
| partial erosion / new front | **0.18** | ×4 |
| control collapse / major new corridor | **0.02** | ×8 |

Mean multiplier **1.68**. **Held, and this is a deliberate decision against a trigger the prior round set
for itself.**

The 09-15 run wrote: *"A sustained run back above 880 **alongside the plateau** would justify pushing the
erosion weight past 0.20; a fall into the 600s would justify reversing V6."* The isolation load has done
exactly the first half: the seven-day mean is **881.6**, four consecutive readings sit at 905 / 938 / 930 /
905, and **938 is a new series maximum**. Taken alone that is the escalation condition.

**But the trigger was a conjunction, and the other half failed.** The plateau did not hold — confirmed
incidence went 586 → 572 → ~497. A rising suspected-case load alongside a *falling* confirmed count is a
materially different signal from a rising load alongside a flat one: it is at least as consistent with
**wider alerting and more aggressive investigation** (which raises `d`, the probability an importation is
seen, and lowers nothing) as with a **widening front** (which raises the hazard). The model cannot separate
the two from a single national column, and the second piece of evidence breaks the tie: **WHO has recorded
no new affected health zone for twelve days**. Geographic expansion is the driver most directly tied to
cross-border risk, it is the criterion on which last week's increase to 0.18 was justified, and it has
stopped.

Against a *decrease*: the isolation record is real and is the only forward-looking in-repo indicator
pointing up; WHO's risk posture for land-border neighbours is unchanged at **high**; and one week of
decline after a two-week plateau is not a trend. On balance, hold. It remains the model's largest single
lever: §4.6 puts ANY +4 at 0.220 (w = 0.15) to 0.255 (w = 0.25).

*Not double-counted.* The 414 further source cases with zero neighbour cases belong in κ, where they are
already counted, and are deliberately **not** used again here.

### 4.6 From hazard to the two events, and sensitivity

Per importation event: prompt detection and confirmation with probability `d_i`; the event sparks ≥1 onward
generation with probability `q_i`; a sparked chain is recognised within D weeks with probability `g_i(D)`.
Summing over forecast weeks w ≥ 0 and pipeline weeks w ∈ {−1, −2} (the latter conditioned on having escaped
surfacing by the anchor), inside each (regime, bootstrap replicate) cell:

`P_imported(k|r,e) = 1 − exp(−Σ_w m_w(e)·μ_r·F_i(w,k))`, `P_local(k|r,e) = 1 − exp(−Σ_w m_w(e)·μ_r·L_i(w,k))`

with `L ≤ F` by construction in both branches, so `local ≤ imported` and both are non-decreasing in k
inside every cell and therefore after averaging.

Expected importation *events* into the nine over the window: **0.483** under "controls hold" (forward
0.374 + pipeline 0.109), **0.812** under the regime mixture — against 0.561 / 0.942 last week, a fall of
**13.8%**.

**Sensitivity on `ANY_NEIGHBOUR imported_case` +4** (unrounded independence aggregate, so that differences
below the 2-dp reporting grid are visible):

| variant | ANY imp +4 |
|---|---|
| **published (ensemble)** | **0.2304** |
| point projection, no ensemble | 0.2303 |
| erosion weight 0.15 | 0.2197 |
| erosion weight 0.17 | 0.2269 |
| erosion weight 0.20 | 0.2376 |
| erosion weight 0.25 | 0.2551 |
| V3 unweighted (eight points) | 0.2274 |
| V3 half-life 2 runs / 5 runs | 0.2312 / 0.2295 |
| no detection uplift of any kind | 0.2263 |
| V5 ECSA-HC off (1.00) | 0.2278 |
| V5 ECSA-HC at 1.15 | 0.2327 |
| **equal-weight detection composite (S41)** | **0.2303** |
| source pressure −25% / +25% | 0.1792 / 0.2780 |
| **flat at the nowcast rate (71.0/day)** | **0.2281** |
| τ = 21 d / τ = 84 d / no staleness discount | 0.2085 / 0.2577 / 0.3076 |

**The S41 equal-weight test deserves its own paragraph, because it is the first external challenge to a
weighting this model has always set by hand.** Replacing `det_score = 0.25·C11 + 0.45·C6 + 0.30·C5` with a
plain average of the three SPAR capacities — the "parsimonious approach [that] avoids subjective bias"
S41 recommends — moves the aggregate by **0.0001**. It does, however, **redistribute**:

| neighbour | published +4 imp | equal-weight +4 imp | change |
|---|---|---|---|
| South Sudan | 0.0973 | 0.0925 | −5% |
| **Rwanda** | 0.0424 | **0.0469** | **+11%** |
| Central African Republic | 0.0255 | 0.0256 | +0% |
| Burundi | 0.0224 | 0.0218 | −3% |
| Kenya | 0.0202 | 0.0208 | +3% |
| Republic of the Congo | 0.0174 | 0.0176 | +1% |
| Tanzania / Angola / Zambia | 0.0108 / 0.0108 / 0.0080 | 0.0114 / 0.0100 / 0.0083 | ±6% |

No rank changes, and the gap between the two leaders narrows rather than closes (South Sudan stays 2.0×
Rwanda instead of 2.3×). **The hand-set weights are therefore load-bearing for the ranking to within about
10% and irrelevant to the aggregate**, which is the most useful thing to know about them and was not known
before this week. I have kept the published weighting, because the 0.25 on C11 is not arbitrary — it
encodes four independent findings that PoE screening under-performs (S3, S17, S24, S27) — but the finding
is recorded in §9 as a live uncertainty.

---

## 5. Per-neighbour assessment and probabilities

Cumulative `imported_case` / `local_transmission`, +1 → +4 (as emitted):

| neighbour | imp +1 | +2 | +3 | **+4** | loc +1 | +2 | +3 | **+4** |
|---|---|---|---|---|---|---|---|---|
| **South Sudan** | 0.02 | 0.05 | 0.08 | **0.10** | 0.01 | 0.01 | 0.02 | **0.02** |
| **Rwanda** | 0.01 | 0.02 | 0.03 | **0.04** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Central African Republic** | 0.01 | 0.01 | 0.02 | **0.03** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Burundi** | 0.01 | 0.01 | 0.02 | **0.02** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Kenya** | 0.01 | 0.01 | 0.02 | **0.02** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Republic of the Congo** | 0.01 | 0.01 | 0.01 | **0.02** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Tanzania** | 0.01 | 0.01 | 0.01 | **0.01** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Angola** | 0.01 | 0.01 | 0.01 | **0.01** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Zambia** | 0.01 | 0.01 | 0.01 | **0.01** | 0.01 | 0.01 | 0.01 | **0.01** |
| **ANY_NEIGHBOUR** | 0.06 | 0.13 | 0.18 | **0.23** | 0.01 | 0.02 | 0.04 | **0.05** |

Because these are rare events, most values collapse onto the 0.01 floor at 2 dp. The unrounded model
values are documented so the ranking is not lost:

| unrounded, +4 | imported_case | local_transmission | loc/imp |
|---|---|---|---|
| South Sudan | 0.0973 | 0.0233 | 0.239 |
| Rwanda | 0.0424 | 0.0055 | 0.129 |
| Central African Republic | 0.0255 | 0.0081 | **0.317** |
| Burundi | 0.0224 | 0.0057 | 0.254 |
| Kenya | 0.0202 | 0.0026 | 0.128 |
| Republic of the Congo | 0.0174 | 0.0048 | 0.278 |
| Tanzania | 0.0108 | 0.0017 | 0.159 |
| Angola | 0.0108 | 0.0024 | 0.223 |
| Zambia | 0.0080 | 0.0013 | 0.164 |

*Magnitude check against S15.* GLEAM put most African countries outside the affected region below **5%**
short-term importation probability in the uncontrolled 2014 epidemic. **All nine** sit at or below 4.3% at
+4 except South Sudan (0.10) — the country with two affected provinces on its border, the analogue of the
countries GLEAM did *not* place in that bracket. Last week eight of nine were inside the bracket; this week
it is eight of nine with Rwanda now comfortably inside rather than at its edge.

**South Sudan — highest, 0.10 by +4 (was 0.11).**
*Proximity:* the only neighbour abutting **two** of the six affected provinces — Ituri, which carries 28 of
the 61 affected health zones, and Haut-Uélé (S36). Ituri's Aru territory faces Morobo/Kajo-Keji;
Haut-Uélé faces Ezo/Yambio/Tambura.
*Corridor — strengthened in evidence this week, unchanged in value:* the in-repo PoE vector (§1.2) shows
**23.3% of the entire measured DRC→Uganda passenger flow originating in Aru territory, Ituri** — 1,014
crossings a day through two single crossings in the very territory that forms the South Sudan tri-border.
Traffic on the South Sudan border itself is an order of magnitude below the Uganda corridor (S8 ratio
0.145, and DRC-side roads are worse), which is why `C` = 0.222 rather than 1.0 — but porosity multiplies
2.21× of that back: SPAR C11 = 27 is the second-lowest PoE score in the set, and S6 places South Sudan in
WHO's Priority One tier. Its allocation weight (0.501) is **2.3× the next country's** and has been the
largest in every round of this series.
*Countervailing:* the only neighbour receiving **both** uplifts — the cross-border consultation (S33) and
the ECSA-HC programme (S37) — so `d` = 0.377, the highest absolute detection gain of the nine. It is also
one of the four countries in the US $20M package (S43) and one of the two whose arrivals CDC restricts to
designated US airports (S35): three separate authorities rank it alongside Uganda as the corridor to watch.
*Local transmission:* the only neighbour clearing the floor at 2 dp (0.02, down from 0.03), driven by
hazard volume rather than weak control (R = 0.64, mid-range).
*Movement this week:* **0.11 → 0.10**, and its `local_transmission` +4 drops a step, 0.03 → 0.02. Nothing
about South Sudan changed; the fall is entirely the −14% in expected events. Its share of the total hazard
is unchanged at 39%.

**Rwanda — 0.04 by +4 (was 0.05), and still second.**
*Proximity:* North Kivu is an affected province with 16 of 34 health zones; the southernmost zone WHO has
named is **Kayna**, in Lubero territory on the RN2, roughly 210 road-km from Goma. **That was last week's
news and it is still the newest news** — no DON has been published since, so the front has neither advanced
nor retreated in the record. `C` stays at 0.128.
*Corridor:* by raw volume still the region's largest cross-border flow (20,000–50,000 crossings/day at
Goma–Gisenyi, S9). South Kivu contributes one health zone. **Note the evidence asymmetry of §4.2:** this is
a 2019 web-sourced static estimate, and the in-repo mobility corpus — which measures only the Uganda
corridor — says nothing about it in either direction.
*Countervailing:* Rwanda's control posture is among the strongest of the nine (SPAR C11 = 67, readiness
multiplier 1.05 from its documented cross-border MoUs), it is inside the ECSA-HC programme, and it is one
of the four recipients of the US $20M package (S43), so `d` = 0.579 — the highest but one.
*Precedent:* Rwanda recorded **zero** importations across the entire 2018–20 Kivu outbreak (S12) despite
Goma itself reporting cases; and in 2024 its **own** Marburg outbreak reached **Rubavu**, the district
facing Goma, and exported **nothing** into DRC (S25). The busiest corridor in the region has failed to carry
a filovirus in *both* directions inside two years. That precedent is why Rwanda is at 0.04 rather than
challenging South Sudan.
*Detection:* high, so an importation would very likely be *caught* — its `imported_case` is second-highest
while `local_transmission` sits at the floor (loc/imp 0.129, joint-lowest with Kenya).
*One thing that would change this:* the S41 equal-weight variant lifts Rwanda 11% — the largest move of
the nine — because Rwanda's advantage is concentrated in the SPAR capacity this model down-weights. Rwanda
is the neighbour whose rank is most sensitive to a weighting choice rather than to evidence.

**Central African Republic — 0.03 by +4 (unchanged at 2 dp, and now the only value that did not fall).**
*Proximity:* **Bas-Uélé** (3 of 11 health zones affected) borders CAR's Mbomou / Haut-Mbomou prefectures.
Its allocation weight (0.214) is **second of the nine**, above Rwanda's 0.150.
*Porosity and preparedness:* SPAR C11 = 20, tied for the weakest PoE score in the set, and S6 records
"negligible" preparedness funding to CAR in 2018–20; `S` = 2.42, the joint-highest porosity multiplier. CAR
keeps its 1.25 uplift for the **Obo mobile laboratory** (S33) — the largest single-country uplift in the
model, and a deployed physical asset at exactly the right corridor. But it is **not** in the ECSA-HC
programme (S37), **not** in the US package (S43), and **not** in the EC allocation as reported. Its dEff
(0.26) is less than half Rwanda's (0.62).
*Why it is the one +4 value that held, and what that does not mean:* **CAR's 0.03 held purely as a
rounding artefact.** Its unrounded value fell from 0.0294 to 0.0255 — a **13.3% fall, the second-largest of
the nine** — and both numbers round to 0.03. The hazard fell essentially uniformly across the whole set
this week (−12.1% to −13.6%, table below), so no country was more resilient than any other; the difference
between CAR holding and Burundi stepping down is which side of a 2-dp boundary each started on. What CAR's
position *does* reflect is unchanged from last week: **CAR remains the clearest case where the true risk
and the observable risk diverge** — second on hazard, third on detected importation, and the **highest local-to-imported ratio of
the nine (0.317)**. An importation into CAR is still the one most likely to be found late, as a cluster
rather than as an index case, and two independent preparedness programmes have now passed it by.

**Burundi — 0.02 by +4 (was 0.03).**
*Corridor:* the Uvira–Gatumba crossing carries dense daily trade traffic and Bujumbura sits ~20 km from
the DRC border.
*Proximity:* South Kivu is an affected province, but with **one** of 34 health zones, unnamed. Enough to
keep Burundi above the far countries, not enough to lift it further.
*Porosity:* SPAR C11 = 20, the weakest PoE score in the set, and WHO Priority One in 2018–20 (S6), giving
it the fourth-highest allocation weight (0.136).
*Detection:* inside the ECSA-HC programme and a recipient of the US $20M package (S43), so `d` = 0.285 —
still less than half Rwanda's, and its loc/imp ratio (0.254) is third-highest. It sits fourth on both
hazard and `imported_case`. Its step down from 0.03 to 0.02 is a rounding crossing (0.0258 → 0.0224), not a
re-assessment.

**Kenya — 0.02 by +4 (unchanged).**
*Corridor:* no DRC land border. Its land route is Uganda-mediated and that route is now formally closed —
Uganda is 93 days case-free with 0 contacts under follow-up and its outbreak declared over. What remains is
essentially the Nairobi air hub, and S19 confirms Nairobi as the single most frequent destination from the
Beni/Bunia/Goma/Kigali airport set — which is why Kenya carries the largest `A_i` (0.030), **46% of its
total weight**. Because its weight is air-dominated and the air term is a fixed structural prior, Kenya is
the neighbour least affected by a fall in land-corridor hazard, which is why it held at 0.02 while Burundi
did not.
*Countervailing:* the highest detection of the nine (`d` = 0.624) and the strongest control (R = 0.39), so
it is the clearest case where the probability of *detecting* an importation far exceeds the probability of
a chain (loc/imp = 0.128, lowest of the nine). Also a recipient of the US $20M package (S43).
*One thing to watch:* CDC's ban on commercial boarding to US destinations for anyone in the DRC within 21
days (S35) could, per S10's displacement logic, push routings through regional hubs — Nairobi first among
them. Speculative; no parameter moves for it.

**Republic of the Congo — 0.02 by +4 (unchanged at 2 dp; +3 falls 0.02 → 0.01).**
*Proximity:* **Tshopo** (7 of 23 health zones) contains Kisangani, the head of navigation on the Congo
River and the corridor toward Kinshasa–Brazzaville. S19's finding that 72.4% of air passengers from the
eastern DRC airports end their journey **inside the DRC, primarily in Kinshasa**, is how that exposure
would switch on; it carries the second-largest `A_i` (0.025) for the same reason.
*Porosity and preparedness:* SPAR C11 = 33 and "negligible" 2018–20 preparedness funding (S6); its control
index is the second-weakest of the nine (R = 1.38 → q = 0.32), so its loc/imp ratio (0.278) is
second-highest. It took part in the CAR cross-border consultation (S33) and keeps the token 1.05 uplift —
but, like CAR, it is **outside** the ECSA-HC programme and outside the US package. It is the second of the
two countries the preparedness map has now twice skipped.

**Tanzania — 0.01 / Angola — 0.01 / Zambia — 0.01 by +4 (all unchanged).**
*Corridors:* Tanzania's DRC border is Lake Tanganyika (Kalemie–Kigoma boat traffic); S7 is why its
detection sits below its self-reported capacity — 12 of 20 Kigoma PoEs are unofficial. **Kasumbalesa and
Sakania** (Zambia) are high-volume trucking corridors — 500–700 trucks/day at Kasumbalesa (S11), and they
are the two crossings the ECSA-HC intervention names explicitly (S37) — and Angola's Kasai/Kwango borders
are porous (SPAR C11 = 47). But **none of Tanganyika, Haut-Katanga, Kasai or Kwango appears in WHO's
affected-province list**, and the outbreak's geographic centre of gravity remains the Ituri / North Kivu /
Uélé axis. All three rest on the floor and are held above zero mainly by the air term. That ECSA-HC's named
crossings are on the *least*-exposed border in this set remains worth noting: the programme is built around
trade volume, and trade volume is not where this outbreak's risk currently is.

---

## 6. `ANY_NEIGHBOUR`

`ANY = 1 − ∏ᵢ(1 − pᵢ)` evaluated on the **unrounded** per-country probabilities, then clamped into
`[maxᵢ pᵢ, Σᵢ pᵢ]` of the published 2-dp values.

| event | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| `imported_case` (published) | 0.06 | 0.13 | 0.18 | **0.23** |
| unrounded independence | 0.0620 | 0.1266 | 0.1805 | 0.2304 |
| bounds `[max, Σ]` | [0.02, 0.10] | [0.05, 0.14] | [0.08, 0.21] | [0.10, 0.26] |
| `local_transmission` (published) | 0.01 | 0.02 | 0.04 | **0.05** |
| unrounded independence | 0.0083 | 0.0213 | 0.0374 | 0.0543 |
| bounds `[max, Σ]` | [0.01, 0.09] | [0.01, 0.09] | [0.02, 0.10] | [0.02, 0.10] |

**The independence assumption, stated.** Approximate independence across neighbours is what the task
specifies. It is not literally true — a regional surge, a control collapse, or a westward shift of the
front would raise several countries together. The model quantifies exactly that: aggregating *within* each
control regime and then mixing (the regime-correlated counterpart) gives, for `imported_case`,
**0.0609 / 0.1222 / 0.1719 / 0.2168** against the independence values above, so the correlation-induced
overstatement at +4 is about **0.014** — just large enough to cross the 2-dp grid. **A reader who prefers
the correlated treatment should read 0.22 rather than 0.23 at +4.** For `local_transmission` the two are
indistinguishable at 2 dp (0.0534 vs 0.0543).

Note also that `ANY` cannot be reproduced from the *published* column: with eight or nine of nine values
resting on the 0.01 rounding floor, naive independence over the published figures reads 0.096 for
`local_transmission` +4 against a true 0.054. The floor is an artefact of two-decimal reporting, not a
probability. The independent self-check therefore tests the specification's `max ≤ ANY ≤ Σ` bound as a hard
constraint, **plus** a floor-free lower bound (independence over only the countries clearing the floor).

### 6.1 The alternative frame (§2.1), computed but not published

If Uganda is reclassified out of the source set on its end-of-outbreak declaration, sources = DRC alone,
Uganda enters as a neighbour at the reference corridor (`C` = 1.0) and **Kenya leaves the set** (it borders
Uganda, not DRC). κ is deliberately *not* re-derived over the enlarged target set — doing so would spread a
rate calibrated on the nine countries' zero count across a weight base that nearly doubles, mechanically
diluting the other eight. Instead the eight shared neighbours keep their published values and Uganda is
priced off route (i)'s **own** direct estimate (κ_UG = 2.670 × 10⁻⁴, from Uganda's realised phase-2 record
of zero importations across 2,394 DRC source cases); Uganda also receives the ECSA-HC uplift.

| alt-frame neighbour | imp +1 | +2 | +3 | **+4** |
|---|---|---|---|---|
| **Uganda** | 0.17 | 0.30 | 0.40 | **0.47** |
| South Sudan | 0.02 | 0.05 | 0.08 | 0.10 |
| Rwanda | 0.01 | 0.02 | 0.03 | 0.04 |
| Central African Republic | 0.01 | 0.01 | 0.02 | 0.03 |
| *(others unchanged; Kenya removed)* | | | | |
| **ANY_NEIGHBOUR (alt), imported** | 0.22 | 0.39 | 0.50 | **0.59** |
| **ANY_NEIGHBOUR (alt), local** | 0.02 | 0.05 | 0.09 | **0.13** |

**Read Uganda's 0.47 with care** — it is the most extrapolated number produced anywhere in this run. It
applies a Jeffreys-mean rate estimated from a *zero* count over 2,394 source cases forward across a window
carrying ~2,150 source cases, and multiplies by the 1.68 regime factor. The maximum-likelihood reading of
the same evidence is 0, and the declaration itself is direct evidence that the corridor has stopped
carrying the virus. It is published here as a scenario precisely because it is not robust enough to publish
as a forecast — but it establishes the order of magnitude of what the frame decision is worth: the
aggregate more than doubles, 0.23 → 0.59.

The in-repo PoE evidence of §1.2 is worth reading against this number in **both** directions. It says the
DRC→Uganda corridor carries 4,357 measured crossings a day and that a WHO-named affected health zone
(Mutwanga) sits on 24% of it — which is why Uganda would be top of the alternative table by a wide margin.
It equally says that this corridor carried **zero** detected importations across the **2,394** DRC source
cases of the in-repo-verifiable window (2026-06-21 → 2026-07-28), and that no neighbour of either source
country has recorded a case across the **7,626** source cases of the outbreak to date (S36, S44). That is
the strongest single piece of evidence in this document that a heavily used corridor under an activated
response can be held — and it is why route (i), not route (ii), is the part of the calibration that the
frozen Uganda feed is costing us.

---

## 7. Leading indicators to watch

1. **Whether the decline is real.** This replaces "whether the plateau breaks" and it is the top item. The
   week ending 09-13 realised 572 and the week ending 09-20 nowcasts to **497**, but that nowcast rests on
   five of seven days and the two missing days include **Saturday, the second-highest reporting day
   (multiplier 1.104)**. The value to watch is the **2026-09-20 Sunday cumulative**, which closes this
   run's nowcast, and then the 09-27 cumulative, which closes the +1 window. If the decline is real and
   continues at −13%/week, ANY imported +4 falls toward 0.19 next round; if 497 proves to be a reporting
   artefact and the true value is nearer 570, it returns to ~0.25.
2. **Whether WHO publishes a DON at all.** Twelve days without one is the longest gap in this outbreak's
   DON sequence since June (DON612 → DON613 was 14 days). The next DON is the single most informative
   document for this forecast, and its *absence* is itself weakly informative: DONs in this series have
   been published on geographic expansion. Watch for **Kanyabayonga, Rutshuru or Nyiragongo** (would move
   Rwanda sharply — and per S42 the correct response is exponential in the distance closed, so a zone
   inside the Goma catchment should move `C_Rwanda` far more than Kayna's ×1.15), **Bas-Uélé beyond three
   zones** (CAR), **Tanganyika** (Tanzania, Zambia) or **South Kivu beyond one zone** (Burundi, Rwanda).
3. **The isolation load, now the strongest contrary indicator.** 938 on 2026-09-14 is a new series maximum
   and the seven-day mean is 881.6. If it stays above 880 **while confirmed incidence also turns back up**,
   the conjunction the 09-15 round specified is satisfied and the erosion weight should go past 0.20
   (the §4.6 sensitivity gives **+0.0035 on ANY +4 per 0.01 of erosion weight**, i.e. 0.2197 at 0.15 and
   0.2551 at 0.25). If it falls back into the 700s while incidence keeps
   declining, the erosion weight should come down.
4. **The two suspected-case columns, the only badly stale in-repo indicators.**
   `national_cumulative_suspected_cases` last reads 2026-08-08 (45 days) and
   `…_under_investigation` 2026-08-05 (48 days). Their return is the cleanest in-repo read on whether
   geographic reach is still widening, and would let indicator 3 be interpreted rather than merely noted.
5. **Whether the mirror catches up.** The anchor has been single-pathed for two rounds running. The mirror
   did, however, reach 2026-09-16 and override the recurring `recovered = 7` parser fault, so the guard
   works. A third consecutive single-pathed anchor, or a fault that the mirror fails to reach, would
   justify widening the source-pressure interval.
6. **Uganda's status in the repository.** The dashboard has been frozen for eight weeks and the staleness
   discount has passed 1.33 τ. A resumed feed, even showing nothing new, resets the discount and raises the
   blend back toward 50/50 — worth **+0.08** on ANY +4 at the extreme (τ sensitivity: 0.308 with no
   discount). A **new Uganda case** would reverse the declaration and invalidate the §4.4 phase-2
   calibration outright.
7. **Any confirmed case in a neighbour.** The first detected importation anywhere sets `ANY_NEIGHBOUR
   imported_case` to 1.0 and moves the whole question to `local_transmission`. Given §4.3, the country most
   likely to *have* one without it yet being detected remains CAR.
8. **Per-country preparedness assessments.** S37's intervention includes **baseline readiness assessments**
   per country and S43 records an Africa CDC **preparedness checklist** for the 11 highest-risk member
   states. If either is published, it would replace the uniform 1.08 and the hand-set `E_READY` vector with
   sourced, per-country inputs — the single most valuable thing that could arrive for this model's weakest
   parameters, and the one that would settle the S41 weighting question of §4.6.
9. **Border-measure changes, in both directions.** Per S10 a closure *displaces* flow to less-monitored
   routes; per S27 the whole apparatus of travel restriction bought only ~20% relative risk reduction in
   2014; and per S43 Africa CDC explicitly recommends **against** travel bans in favour of exit screening.
   Two live items: CDC's commercial-boarding ban for anyone in the DRC within 21 days (S35), whose
   displacement effect would land on regional hubs — Nairobi first; and any hardening on the South Sudan
   and Uélé corridors, which can raise the undetected share while lowering the detected count.
10. **Whether the in-repo mobility mirror is restored.** `data/raw/bdbv2026_mobility_data/` is described in
    detail by the in-repo README but is not present in this checkout. If it returns, the 467 × 467 April
    Flowminder OD matrix and the 71-month HDX relocation series would allow the `C_i` vector — currently
    nine hand-set numbers — to be replaced by a computed effective-distance kernel of the S42 form. That is
    the largest available upgrade to this model.

---

## 8. Material revisions vs the 2026-09-15 prior

`ANY_NEIGHBOUR imported_case` at +4 goes **0.26 → 0.23**; +3 0.20 → 0.18; +2 0.14 → 0.13; +1 0.07 → 0.06.
`local_transmission` +4 goes 0.06 → 0.05. **South Sudan 0.11 → 0.10** (and its `local_transmission` +4
0.03 → 0.02), **Rwanda 0.05 → 0.04**, **Burundi 0.03 → 0.02**, Republic of the Congo's +3 0.02 → 0.01; CAR,
Kenya, Tanzania, Zambia and Angola are unchanged at +4. **Sixteen of eighty published values moved, and
every one of them fell.** The ranking is unchanged in every position.

The fall is **almost exactly uniform across the nine**, which is what one expects when the change is in the
common hazard scale (κ and source pressure) rather than in any country's own drivers:

| neighbour | unrounded imp +4, 09-15 | 09-22 | change |
|---|---|---|---|
| South Sudan | 0.1107 | 0.0973 | −12.1% |
| Rwanda | 0.0485 | 0.0424 | −12.6% |
| Kenya | 0.0231 | 0.0202 | −12.6% |
| Angola | 0.0124 | 0.0108 | −12.9% |
| Republic of the Congo | 0.0200 | 0.0174 | −13.0% |
| Zambia | 0.0092 | 0.0080 | −13.0% |
| Burundi | 0.0258 | 0.0224 | −13.2% |
| Central African Republic | 0.0294 | 0.0255 | −13.3% |
| Tanzania | 0.0125 | 0.0108 | −13.6% |

Which of these crossed a 2-dp boundary (South Sudan, Rwanda, Burundi, the Republic of the Congo at +3) and
which did not (CAR, Kenya, Tanzania, Zambia, Angola) is a **rounding** fact, not an epidemiological one.

**The single most important thing to understand about this round** is that, unlike last week, **hazard and
visibility moved in the same direction**. Expected importation events into the nine went **0.942 → 0.812**
(−13.8%) while Σᵢ wᵢ·dEffᵢ held at **0.5703** — no detection parameter changed. Last week's rise was a
visibility effect with hazard falling underneath it; this week there is no such offset, and the fall in the
published numbers is the fall in the hazard.

| # | Revision | Effect on ANY imp +4 |
|---|---|---|
| **V1** | **The feed is clean and the guard worked (§1.1).** No coherence violations over 119 rows, no de-transposition for the third round, and the anchor sitrep (no. 127) produced no implausible value. The `recovered = 7` parser fault **recurred** on 2026-09-13 and was **correctly overridden** by the mirror (`github_retained`, 1,726). The anchor remains **single-pathed**: the mirror reaches 2026-09-16 and agrees exactly there on all four indicators | 0 on the numbers; **partially retires** watch-list item 3 |
| **V2** | **The completion factor wins its second out-of-sample test and is nearly inert (§4.1), warrant S31.** The 09-15 nowcast of 589 against a realised **572** (V2 +3.0%, naive 6/7 +4.8%) — V2 closer; record 1–1. Sunday is the lowest day in all **five** fit windows. With a **Friday** anchor the factor extrapolates over Saturday (1.104) and Sunday (0.882), whose errors nearly cancel: the fitted Mon–Fri share 0.7163 against a naive 0.7143, and the nowcast 497 against 498 | **−0.0002** vs the naive pro-rate |
| **V3** | **Eight back-test points, and the regime story weakens (§4.1), warrants S26, S38, S23.** The 09-15 run **over**-projected (632 vs 553.4, ratio 1.142), which does not fit last week's "plateau under-projects" narrative; and the 09-08 point re-reads at **0.888** rather than the published 0.865 now that its window is fully observed. Recency-weighted log-mean 1.013 → **1.049**, half-strength factor 0.994 → **0.977** | **+0.003** vs the unweighted method |
| **V4** | **In-repo mobility data enters the reasoning (§1.2, §4.2); no `C_i` moves.** WHO has published no DON since 2026-09-10, so the 61-zone geography is unrevised and last week's `C_Rwanda` revision has no successor. In its place, `data/processed/README_bdbv2026_mobility_data.md` supplies an **in-repo** cross-border PoE vector: 4,357 passengers/day over seven crossings, **23.3% from Aru territory, Ituri** (the South Sudan tri-border) and **24.0% from Mutwanga**, a WHO-named affected North Kivu health zone. It corroborates the reference scale against S8 (69% of the DTM 15-point total) and the `C` ordering. S42 supplies the **exponential** decay form that `C` should follow in effective distance | **0** on the numbers; changes the *evidence basis* for South Sudan's rank and the *warning* attached to Rwanda's |
| **V5** | **The uplift set is unchanged and independently confirmed (§4.3), source S43.** All four countries in the US $20M package (Burundi, Kenya, Rwanda, South Sudan) are already inside the ECSA-HC covered set, so **nothing is added** — but two independently funded programmes three months apart now both exclude **CAR and the Republic of the Congo**. Separately, S41's equal-weight test on the detection composite moves the aggregate by **0.0001** while moving Rwanda **+11%** | **0**; hardens the CAR / RoC divergence argument |
| **V6** | **Erosion regime weight HELD at 0.18 (§4.5).** The prior's escalation trigger was a conjunction — "a sustained run back above 880 **alongside the plateau**" — and only the first half occurred. The isolation load set a new series maximum (938) with a 7-day mean of 881.6, but confirmed incidence **fell** and WHO has recorded **no new health zone in twelve days**, which is the criterion on which last week's increase was justified | **0** |

Working underneath all of this: **the calibration fell 6.4%** (8.23 → 7.70 × 10⁻⁵/case). The
zero-observation denominator grew 7,212 → **7,626**, pulling route (ii)'s mean down 5.4%; and the staleness
discount deepened to 1.33 τ (w_route_i 0.156 → **0.132**). Because Σ w·d_eff did not move this week, κ fell
by exactly the same 6.4%, to **1.350 × 10⁻⁴**. Together with the source-pressure fall (2,257 → 2,151
forward, 1,100 → 928 pipeline) this is the whole of the −0.03 on the headline.

Five things did **not** change: the neighbour set (§2.2), the entire country-parameter table (§4.3), the
`A_i` air vector and its ~11% share, the `R`/`q` anchor on Uganda's realised 5/15, and the regime weights.

---

## 9. Key uncertainties

- **The nowcast that drives the headline rests on five of seven days, and the two missing days are not
  symmetric.** The week ending 2026-09-20 is estimated at 497 from 356 observed over Mon–Fri. The two
  unobserved days are Saturday (fitted multiplier 1.104, the second-highest of the week) and Sunday
  (0.882, the lowest). The estimate is stable across all five fit windows (488–497) and the naive 5/7
  pro-rate agrees (498), so the *method* is not the risk — the risk is that one atypical Saturday moves the
  week by 5–8%. This is the largest single source of error in this round's headline, and it did not exist
  in rounds with a Saturday or Sunday anchor.
- **One week of decline is one week.** The weekly series has already produced 640 → 563 → 516 → 586, i.e. a
  two-week fall followed by a 14% rebound. Treating 572 → 497 as a turn is exactly the kind of inference
  that sequence punishes. The model does not treat it as a turn — the damped log-linear fit projects
  −1.5%/week, not −13% — but the published numbers still fall 12% at +4, because the *level* fell.
- **V3's regime story has weakened and I have kept its parameter anyway.** Last week's argument for the
  3-run half-life was that recent ratios under-project because the epidemic plateaued. The newest ratio
  **over**-projects by 14%. The correction is now doing the opposite of what its justification predicts,
  and the justification should probably be retired even though the parameter's exposure is small
  (0.227–0.231 across half-lives 2, 3, 5 and unweighted). S26's warning — that recalibration on few points
  overfits — applies with more force this week than last.
- **The frame (§2.1) remains the largest structural uncertainty, and this is the fourth round it has been
  live.** Under the alternative frame the correct target set is **Uganda plus eight** (Kenya drops out),
  Uganda is the highest-risk member by a wide margin, and the aggregate more than doubles to ~0.59 at +4.
  **Nothing in the published CSV covers that scenario.**
- **The hand-set detection weights are load-bearing for the ranking (§4.6), and S41 says so.** The
  equal-weight variant the China CDC Weekly study recommends leaves the aggregate unchanged to four decimal
  places but moves Rwanda +11% and South Sudan −5%. The 0.25 weight on PoE screening is defensible — it
  encodes S3, S17, S24 and S27 — but "defensible" is not "estimated", and no per-country evidence exists
  that would let it be fitted.
- **`C_Rwanda` still rests on last week's single health zone and on a road distance.** Kayna has not been
  followed by another named zone in twelve days. If Kayna was an isolated introduction with no southward
  chain, `C_Rwanda` should come back to 0.111; if it was the leading edge of a southward wave, S42's
  exponential form says +15% was far too small. The evidence has not moved either way, and the value has
  not moved either — which means the uncertainty is now a round older without being resolved.
- **The isolation-load signal is uninterpretable with the data in hand.** A record suspected-case load
  alongside falling confirmations is consistent with a widening front (raises hazard) and with wider
  alerting (raises detection). The two have opposite implications for the published probabilities and the
  in-repo evidence base cannot distinguish them, because the suspected-case *count* columns that would help
  have been frozen for 45–48 days.
- **`local_transmission` may still be too low.** The 2014 precedent implies ~50% of introductions produced
  onward generations against this model's 13–32%; S17's 0-of-2 in a prepared Uganda implies less. If the
  neighbour that receives an importation is one of the weak-control pair (CAR at loc/imp 0.317, Republic of
  the Congo at 0.278), the 2014 figure is the better guide and these values are roughly half what they
  should be. S18's "susceptible to substantial outbreaks but at lower risk of introductions" is a direct
  warning that the small number here belongs to the importation step, not to the consequence.
- **Rounding destroys most of the `local_transmission` ranking** — eight of nine values sit on the 0.01
  floor at 2 dp, and Burundi and Kenya are tied at 0.02 on `imported_case` +4 where the unrounded values
  differ by 11%. The unrounded table in §5 is the usable ordering, and it is **not** the `imported_case`
  ordering.
- **The in-repo PoE vector is static, undated and one-directional.** The README states that the sitrep
  dates and the observation window behind the means are **unknown**, that each row is a **single** crossing
  rather than an aggregate, that the 512 zones without a PoE are omitted (absence ≠ zero), and that the
  measured direction is **into Uganda**. It is used only for shares and orders of magnitude, and it would
  be wrong to read the 4,357/day as a current volume.
- **τ = 42 d and the exponential staleness form remain a labelled structural prior, and the range is
  wide.** The discount has passed 1.33 τ and its influence keeps shrinking, but the defensible span is
  ANY +4 = **0.209** (τ = 21 d), through **0.230** published (τ = 42 d), to **0.308** (no discount, the
  50/50 blend).
- **The zero-neighbour-case state is verified from two authorities but is still a web-sourced input.** The
  repository contains no neighbour-country data at all, so route (ii)'s zero numerator cannot be
  established in-repo. S36 (WHO, 2026-09-10) and S44 (ECDC, 2026-09-21) agree, and the state is a
  *negative* one that would be widely reported if it changed — but it is not an in-repo datum.
- **The anchor row is single-pathed for the second round** (§1.1b). The two values used (7,614 / 3,676) are
  coherent with the series and directionally consistent with S44's later read, and the mirror agrees
  exactly two days earlier, so the risk is low — but it is not zero.
- **Structural priors, labelled as such:** the `A_i` air vector and its ~11% share; the exponential
  staleness form and τ; the three regime multipliers (×1, ×4, ×8) and their weights; the V5 uplift
  magnitudes (1.25 / 1.08 / 1.05); last week's `C_Rwanda` split; V3's 3-run half-life and half-strength
  shrinkage; the 0.93 damping factor and 1.45 growth cap; the `E_READY` readiness multipliers; the
  `det_score` component weights (0.25 / 0.45 / 0.30); `G_BASE` / `A_DET`; and the 0.01 reporting floor.
  None of these is derived from current-outbreak data.

---

## 10. Self-check

`…/scratchpad/selfcheck_2026-09-22.py` re-derives every expectation from the specification and from
`data/processed/` **without importing the model**, so a shared bug cannot pass unnoticed. **1,066 checks
passed, 0 failed:**

- header matches the specified column list exactly; **80 rows**; **8 rows per neighbour + 8 `ANY_NEIGHBOUR`**
- horizon dates independently re-derived by walking forward from `forecast_date` to the next four Sundays
  (2026-09-27, 10-04, 10-11, 10-18); `days_from_anchor` = **9/16/23/30**, each re-checked against the anchor
- anchor is the newest dated confirmed-case row in `DRC_numerical_data_daily.csv` (2026-09-18 = 7,614), is
  a **Friday**, precedes `forecast_date`, and the cumulative series is monotone over all 119 rows
- `forecast_date`, `anchor_date` and `source_countries` correct on every row; every probability written to
  exactly 2 dp
- country set is exactly the nine neighbours plus the aggregate; **DRC, Democratic Republic of the Congo,
  Uganda, France, Germany, United States, Sudan, Malawi and Mozambique all confirmed absent** as
  `neighbour_country`
- every probability ∈ [0,1] and strictly interior — no 0.00 and no 1.00 anywhere
- non-decreasing across +1 → +4 for every neighbour and event, aggregate included
- `local_transmission ≤ imported_case` at every neighbour × horizon
- `maxᵢ pᵢ ≤ ANY ≤ Σᵢ pᵢ` for both events at all four horizons, plus a floor-free independence lower bound
- **schema parity with the published prior**: header, `neighbour_country` ordering, `event` ordering and
  `horizon` ordering all match `forecasts/spread/2026-09-15_full.csv` row-for-row
- in-repo evidence re-read independently: week ending 2026-09-06 = 586, week ending 2026-09-13 = **572**,
  partial week 09-13 → anchor = **356**; Uganda last case 2026-06-21 (93 d), series end 2026-07-28 (56 d
  stale), cumulative 20

The model script additionally runs its own internal self-check on the emitted rows (row count, interiority,
monotonicity, `local ≤ imported`, `ANY` bounds, 8 rows per country) — **PASS**.
