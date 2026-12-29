# 2026 Bundibugyo virus disease outbreak — DR Congo — complete forecast set

**forecast_date 2026-12-29 · information cutoff 2026-12-29T01:14Z · anchor 2026-12-25
(cases 14,001 / deaths 7,066)**

Five deliverables, one shared frame, one pass:

| deliverable | file | rows |
|---|---|---|
| 3.1 Numbers | `forecasts/all/numbers/2026-12-29_full.csv` | 16 |
| 3.2 Turning points | `forecasts/all/turning_points/2026-12-29_full.csv` | 40 |
| 3.3 Spillover | `forecasts/all/spread/2026-12-29_full.csv` | 80 |
| 3.4 Underreporting | `forecasts/all/underreporting/2026-12-29_full.csv` | 6 |
| 3.5 Late reporting | `forecasts/all/future_underreporting/2026-12-29_full.csv` | 18 |

---

## 0. Headline

**Last week's steep fall was the artifact the previous round said it was, and the holiday is no
longer a guess — it is measured.**

On the model's weekly grid (weeks ending on the anchor's weekday, **Friday**) the last six
weekly levels are **446 · 492 · 414 · 490 · 408 · 435** for confirmed cases and
**243 · 250 · 264 · 286 · 225 · 266** for confirmed deaths. The anchor week rose **+6.6%** on
cases and **+18.2%** on deaths, recovering most of last round's −16.7% / −21.3%. The four level
estimators now span **7.0%** (408–436.75, against 20.1% last round) and the seven weekly grids
span **9.7%** (413–453, against 18.0%). The seven growth estimators read
**ĝ_cases = 0.99664 (−0.34%/week, 1 of 7 above 1, Rt proxy 0.9926)** and
**ĝ_deaths = 1.01770 (+1.77%/week, 4 of 7 above 1, Rt proxy 1.0393)** — both back in the
**FLAT** bin, with **cases in turning-point branch A and deaths back in branch B**.

**The anchor is a Friday again** (2026-12-25), so `days_from_anchor` is **9/16/23/30**, the `+1`
block is a **NINE-day** block (2026-12-26 … 2027-01-03) carrying metric-specific exposures of
**1.29818 weeks for cases** and **1.27575 for deaths**, and `current_week_ending` (2026-12-27)
is **two days beyond the anchor**. **The `+1` block contains New Year's Day** and begins with
the two post-Christmas days whose sitreps did not parse.

**THE ROUND'S ONE DECISIVE NEW FACT.** Last round the 2026-12-19 INSP sitrep grid produced
`"71"` and `"43"` for the confirmed-count columns; those values were rejected as un-usable and
used nowhere. **The series has since filled that row: 13,566 → 13,637 cases and 6,800 → 6,843
deaths, i.e. realised daily increments of exactly 71 and exactly 43, on both metrics.** The
December failure mode returns the day's *new* confirmed counts. The identical extraction on
**2026-12-26 gives 47/34** and on **2026-12-27 gives 59/26** — **106 cases and 60 deaths across
the two post-Christmas days, against DOW-profile expectations of 128.35 and 71.04 (ratios 0.826
and 0.845)**. Those two days are *not* used as an anchor or as a datum in any estimator; they
are used for one thing, to **measure the holiday reporting dip** (§3.8).

**Scoring last round on the better reading.** The 2026-12-22 round's `+1` block (12-19 … 12-27)
is seven-ninths observed in the series. Scored the standard way (DOW-rescaling the 7 observed
days) it reads cases 564.7 against a median of 538 (log error **+0.0484**, z +0.27) and deaths
339.3 against 290 (**+0.1571**, z +0.64). **Scored with the grid-provisional two days** it reads
cases **541.0** against 538 (log error **+0.0056**, z **+0.03**) and deaths **326.0** against
290 (**+0.1170**, z +0.48). Its published `+1` **cumulative** median for 2026-12-27 was
**14,104 / 7,090**; the series plus the grid-provisional days gives **14,107 / 7,126** — a log
error of **+0.0002** on cases. **Realised regimes under that round's own rules, grid-provisional
reading: cases `continued_trend`** (its modal call, 0.29, rank 1 of 4) and **deaths `plateau`**
(0.10, rank 4 of 4). The case machinery is calibrated; the **death machinery is not, and the
miss is entirely the D/C ratio** — that round's ρ₁ was 0.54749 against a realised block ratio of
about 0.60.

**The central path is a case curve that is flat-to-very-slightly-declining, dented by the New
Year holiday, and a death curve that stays high because the ratio did not revert: a
weekly-equivalent 402 reported confirmed cases in the `+1` holiday block, 443 in the following
week as deferred reports arrive, then 415 and 410 a week; deaths 237 · 259 · 241 · 238.** That
takes cumulative cases to **15,817** and cumulative deaths to **8,128** by 2027-01-24 (90%
intervals 15,335–16,511 and 7,748–8,715).

**Eight things changed this round, each a named parameter:**

1. **The holiday mechanism is measured, not assumed (§3.8).** `HOL_MU1` −0.025 → **−0.057**
   (sd 0.058 held), `HOL_MU2` −0.008 → **0.000** (sd 0.038 → 0.028), `HOL_BORROW` 0.75 held.
   The magnitude now comes from the two measured post-Christmas days mixed at
   `P_GRID_VALID = 0.65` with the previous round's assumption.
2. **`DC_TARGET` 0.535 → 0.578 and `DC_PHI` 0.48 → 0.58 (§3.3).** The ratio did not revert; the
   anchor-aligned ratio-of-sums reads 0.53715 (12 wk), 0.55980 (8 wk), **0.59588 (4 wk)**, a
   monotone climb, and the deaths-minus-cases post-peak blend bias says ρ itself has risen
   +2.7%/+5.4%/+6.4%/+7.5% post-peak. Four under-predictions of deaths in five rounds.
3. **`LEVEL_LOGSD` 0.095 → 0.080 (§4.1).** Both spreads that forced last round's rise halved.
4. **Bloc growth is now a three-window weighted regression (§3.5).** A third ECDC decomposition
   is available and the newest window is only six days long. Ituri **−9.2%/wk**, Nord-Kivu
   **+7.1%/wk**, other **−20.8%/wk**; shares from the 27-day window (I 0.357 / N 0.605 /
   O 0.037), `S_ITURI_SD` 0.035 → 0.045.
5. **`TGT_CAL_C` 0.88 → 0.85 (§4.4).** 21 fully-observed rounds at cases RMS(z) 0.679, coverage
   20/21, last five 0.177. `TGT_CAL_D` held at 1.00 — the deaths problem is location, not width.
6. **`P_REPORT_SHOCK` 0.14 → 0.15 (§3.1).** Two consecutive rows (12-26, 12-27) carry no
   confirmed counts, and both are inside the `+1` block.
7. **Underreporting: `R_CASES_MED` 0.560 → 0.570 (§7).** Contact follow-up recovered 74.4% →
   **78.6%**; the confirmation yield rose 0.0527 → **0.0690** per isolation-day while the
   isolation census fell 1,105 → **900**.
8. **Late reporting: the case live arm is speeded 8.6 → 7.9 d, `SHARED_LOGSD` 0.26 → 0.24, the
   holiday arrival lag trimmed, death in-care weight 0.305 → 0.315 (§8).** And **spillover
   corridor weights** re-derived: Rwanda 0.205 → 0.215, Burundi 0.066 → 0.070, South Sudan
   0.240 → 0.225, CAR 0.115 → 0.108; Uganda posture 0.94 → 0.97 (§6).

**The single largest named risk is the deaths location call.** Raising `DC_TARGET` by 0.043 in
one round is the biggest ratio move of the series. The trace sweep (§4.6) shows the defensible
(target, φ) range moves the `+1` death median by **−3.3% to +1.5%**; the published number sits
at the top of that band on purpose, because that is where five rounds of calibration point.

---

## 1. Sources

### 1.1 Outbreak data — in-repo (EVERY current-outbreak count traces to these files)

| # | file | what is taken from it |
|---|---|---|
| 1 | `data/processed/DRC_numerical_data_daily.csv` | the **only** source of DRC national confirmed case and death counts. 219 rows, 2026-05-14 … **2026-12-27**. Anchor row 2026-12-25: cases **14,001**, deaths **7,066**, recovered **3,945**, suspects in isolation **846**. The 2026-12-26 row carries isolation 229 and the 2026-12-27 row recovered 3,963 / isolation 900, but **both have blank confirmed case and death cells**. Every weekly level, growth estimator, ratio and threshold below is computed from this file. |
| 2 | `data/processed/DRC_numerical_data_daily_metadata.json` | provenance: the mirrored GitHub series `INRB-UMIE/BDBV2026-Data` (`insp_sitrep__national_cumulative_*__daily.csv`) ends **2026-12-25 at 14,001 / 7,066 / 3,945**, identical to the combined file. Also the record of the **INSP fallbacks** for sitreps N226 (2026-12-26, `https://insp.cd/sitrep-n226-...`) and **N227** (2026-12-27, `https://insp.cd/sitrep-n227-mve-bdbv-27-12-2026/`), whose confirmed-count extractions produced `"47"/"34"` and `"59"/"26"`, and the earlier N219 (2026-12-19) record of `"71"/"43"` whose validation is the round's key fact (§3.1). Publication lag **four days** against a 2026-12-29T01:14Z cutoff. |
| 3 | `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda's May–July 2026 cases in this outbreak: cumulative **20**, **9** report-days carrying a new confirmed case, last new case **2026-06-21** (DRC at **1,048** confirmed cases that day). Drives λ_U in §6.1. |
| 4 | `data/processed/uganda/numerical_data_uganda_numerical_values.csv` + metadata | Uganda dashboard, **static since 2026-07-28** (20 cumulative, 2 deaths, 15 imported / 5 local, 2,105 inbound / 1,714 outbound travellers, 5,465 screened). Corridor-volume order of magnitude only. |
| 5 | `data/processed/README_bdbv2026_mobility_data.md` | the seven DRC→Uganda points of entry and their pre-restriction passenger volumes (~4,357 mean daily); the only in-repo corridor measurement, and only for Uganda. |
| 6 | `data/processed/outdated_INSP_reports.csv` | the record of superseded sitreps; confirms no superseding event touches the last four weeks. |
| 7 | `reasoning/2026-12-22_all-forecast-full.md` | the previous round (a **prior**, scored in §2.4, not copied). Also the in-repo record of the carried provincial windows (W1 2026-11-17…11-24 = I+229/N+256/O+32; W2 2026-11-25…12-15 = I+507/N+801/O+63) and of the carried epidemiological parameters (onset-to-death ≈ 9.3 d; generation interval 15.4 d sd 9.3; secondary-case confirmation 5 d sd 3). |
| 8 | `forecasts/all/{numbers,turning_points,spread,underreporting,future_underreporting}/*_full.csv` | **all 22 previously published rounds**, scored against what the series has since recorded (§2.4). *(No `prior_forecasts/` mount exists in this working tree; the in-repo published set is the prior.)* |

### 1.2 Web sources (accessed 2026-12-29 unless marked carried)

All are population-level surveillance, risk-assessment, forecasting-method, scenario-analysis or
historical-analogue material. **No operational biological, laboratory, clinical, diagnostic,
specimen-handling, dosing or other protocol-like content was sought, opened, stored or used**;
where a page contains such content it was not read for it and none of it enters any number below.

**NEW THIS ROUND:**

| # | source (URL, access date) | what is used |
|---|---|---|
| 9 | **ECDC**, *Ebola disease caused by Bundibugyo virus — multi-country*, event update **2026-12-23** (DRC data to 2026-12-21) — https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-23 (accessed 2026-12-29) | **The decisive new input of the round.** (a) The **eight-province split at 2026-12-21**: Ituri 8,761 / 4,193 (28 of 36 health zones), Nord-Kivu 4,233 / 2,423 (18 of 34), Haut-Uélé 615 / 255 (8 of 13), Tshopo 121 / 38 (7 of 23), Bas-Uélé 13 / 4 (4 of 11), Nord Ubangi 11 / 2 (2 of 11), Sud-Kivu 3 / 1 (1 of 34), Sud Ubangi 2 / 1 (1 of 16) — summing to **13,759 / 6,917**, the repo's 2026-12-21 row **exactly, for both metrics**. Drives §3.5, §3.3 and §6.2. (b) **Contact follow-up 78.6%**, against 74.4% on 2026-12-17 — drives §7. (c) **69 of 178 health zones affected, unchanged** for a third consecutive update — drives §6.2. (d) Qualitative: community transmission ongoing; gaps in information and limited contact follow-up mean the outbreak "is likely larger than reported"; DRC data still under review; Uganda **20** cases, Kenya **9** (2 deaths) and **declared Ebola-free on 2026-12-23**, Nigeria 1 imported case and Ebola-free since 2026-12-07; exit screening "cannot fully prevent case exportation" and the effectiveness of entry screening "is not proven"; EU/EEA risk low (travellers to affected areas) / very low (general population). Next planned ECDC update **2027-01-07** — i.e. there will be no refresh before this round's `+1`. |
| 10 | **Reuters / AP / CTV and others**, Kenya declares end of its Ebola outbreak, **2026-12-23** — https://www.ctvnews.ca/world/article/kenya-declares-end-of-ebola-outbreak-after-42-day-countdown/ (accessed 2026-12-29) | Population-level: Kenya's outbreak (9 cases, 2 deaths) declared over after 42 days with no new case; enhanced surveillance continues 90 days; the health minister called on all countries **to lift remaining Ebola-related travel and entry restrictions**. Used in §6.2 (Uganda posture decay) and §6.1 (Kenya stays in the exportation numerator as historical evidence; it is **not** a neighbour). |
| 11 | **US CDC MMWR 75(22):285–289**, *Modeled Scenario Projections for the Ebola Disease Outbreak Caused by Bundibugyo Virus, 2026*, published **2026-06-11** — https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm (accessed 2026-12-29) | **Existing published forecast / scenario analysis**, used as context for §4.5 only. A branching-process model calibrated to three assumed cumulative death counts at 2026-05-24 and projected under four isolation levels (20/50/70/95%) to 2026-08-22: at 20% isolation, 65–76% of simulations reached ≥20,000 cases; at 70%, 94% stayed under 10,000. Confirms that **isolation coverage, not a pharmaceutical intervention, is the lever this outbreak's trajectory responds to**, and that the authors themselves flag under-ascertainment of the calibration counts. No design, clinical or protocol detail was sought or used. |

**CARRIED (not re-fetched; recorded with their original URLs and dates in the in-repo file 7):**

| # | source | what is used |
|---|---|---|
| 12 | **ECDC**, *Overview of available modelling evidence … Bundibugyo virus*, **17 June 2026** — https://www.ecdc.europa.eu/sites/default/files/documents/modelling-evidence-bundibugyo-virus.pdf | Three under-ascertainment estimates — **Epiforecasts** 13 Jun: 2,321–8,011 infections (90% CrI) against 782 confirmed, i.e. **3.0–10.2×**, CFR 0.28–0.61, R0 1.29–3.06; **MRC GIDA / Imperial** 16 May: **1.2–2.4×**; **Epistorm** ~16 May: **1.16× (0.4–2.7)**. Also Epistorm's **relative importation risk highest for Rwanda, Tanzania and Kenya**, used in §6.2. ECDC's caveat that "multiple epidemic trajectories remain compatible with the available surveillance data". |
| 13 | **US CDC CFA**, *Scenario assessment: 2026 Ebola disease outbreak caused by Bundibugyo virus in the DRC*, **2026-11-02** — https://www.cdc.gov/cfa-qualitative-assessments/php/data-research/eboladrc2026-scenarioassessment.html | **Africa CDC estimated in August that 30–40% of cases were detected** (2.5–3.3×); the current detected proportion is **unknown**. Scenario C (very large sustained outbreak) judged most likely; "reported cases have stabilised over recent weeks, but this may reflect reporting lags or lower reporting rather than true control"; 67% of deaths in the community at 2026-09-10; 15–20% of cases from known contacts at 2026-07-12 against a 90% target. |
| 14 | **van Zandvoort, Procter, Azam, Sherratt & Davies (CMMID / LSHTM)**, *Epidemiology and Risk Profile of Ebola Cases Outside Africa, 1976–May 2026*, **8 June 2026** — https://cmmid.github.io/topics/ebola-bvd/reports/2026-06-08-exportation-risk/exportation_risk.pdf | On the 2014–16 West African epidemic, exported-case rate showed **no significant deviation from linear scaling with source cases** (exponent 0.98, 95% CI 0.60–1.36) — direct validation of §6.1's functional form. Export risk per source case fell **4.6%/week (1.7–7.4%)** and was **73% lower after the peak**. "Transmission to non-neighbouring countries within Africa is historically rare… neighbouring countries immediately bordering the outbreak are at highest risk." |
| 15 | **Goldwasser, Hu, Bilinski, McDonald & Tibshirani**, medRxiv **2024.12.27.24319518**; **Goldwasser et al.**, arXiv **2510.16180** | ratio estimators of severity from aggregate counts carry **large and predictable bias, worst when the inputs are moving** — the reason the reported D/C is not taken as a level (§3.3). |
| 16 | **Beesley, Osthus & Del Valle**, *PLoS Comput Biol* **18(6): e1010115 (2022)** — https://pmc.ncbi.nlm.nih.gov/articles/PMC9200328 | delayed case reporting makes forecasts **underestimate** burden; where correction is infeasible, **down-weight the most recent data and run sensitivity analyses** — the justification for the level blend and the seven-grid sweep. |
| 17 | **Höhle & an der Heiden** right-truncation nowcasting; **medRxiv 2025.11.25.25340977**; **Nowcast-It** medRxiv 2025.08.19.25333998; **Akhmetzhanov et al.**, *Epidemics* (2019) | the right-truncation arithmetic of §8, its three-component mixture shape, and the standing warning that nowcasts of this family **fail when reported incidence changes abruptly**. |
| 18 | **US CDC, Forecasting and Outbreak Analytics**, *Practical Modeling Concepts for Public Health*, video 4 — https://cdc.gov/forecast-outbreak-analytics/media/pdfs/2026/06/Practical-Modeling-Concepts-for-Public-Health-Video-4.pdf | **Methods only.** Weekend and **holiday reporting-delay adjustments are possible**, but unexpected disruptions are harder to adjust for. The authority for modelling a calendar effect explicitly (§3.8, §8); it supplies **no magnitude**, which is why the magnitude is measured in-repo. |
| 19 | **CEPI / Gavi / Al Jazeera / Healio / Contagion Live** on the **Tumaini** trial, late Nov – early Dec 2026 — https://www.gavi.org/vaccineswork/can-two-new-vaccines-help-turn-tide-against-ebola-caused-bundibugyo-virus · https://www.aljazeera.com/news/2026/12/3/new-ebola-vaccine-now-being-tested-in-drc-is-it-a-silver-bullet · https://www.contagionlive.com/view/moderna-joins-bundibugyo-ebola-vaccine-trial-in-drc | **Population-level timing only**, for the intervention assessment in §4.5: there is **no licensed vaccine for Bundibugyo virus**; the Tumaini ring-vaccination platform trial began in **Bunia (Ituri) on 2026-10-23**, a BDBV-specific candidate joined on **2026-11-30** and a third on **2026-12-07**, and results are expected in **early 2027**. No design, clinical or protocol detail was sought or used. |
| 20 | **Al Jazeera / Reuters**, Africa CDC, **2026-11-15**; **Daily Sabah / AFP**, **2026-10-30**; **WHO** DON618 / DON622; **CEPI** *Ebola Bundibugyo*; **CDC EID 32(10)** 2007 Uganda reanalysis; **Preprints.org 202606.0743v1** | **>80%** of new cases outside known contact lists and **>65%** of deaths in the community; **$1.3bn of $2.9bn** pledged released; 40+ African health ministers agreed to **keep borders open**, South Sudan singled out among ten at-risk countries; WHO risk **very high** in DRC and **high** for land neighbours, **Dungu** (Haut-Uélé, South Sudan border) named, Nord-Kivu carrying this outbreak's highest CFR; BDBV CFR band **≈30–50%**, 2007 Uganda CFR 31% → **25%** after adjusting for under-ascertainment, 2012 DRC ≈34% confirmed / ≈47% broad. |

**Data-discipline statement.** Every national current-outbreak figure in this round comes from
sources 1–2; Uganda's from 3–4. The only web-sourced current-outbreak quantity used as a model
input is the **provincial split** (source 9), and it is a decomposition of an in-repo national
total: its eight case figures sum to 13,759 and its eight death figures to 6,917, which is the
repo's 2026-12-21 row to the unit. The ECDC headline ("13,759 confirmed cases including 6,917
related deaths, data to 2026-12-21") also matches the repo exactly. **No disagreement with the
series was found anywhere this round.** Sources 11, 12, 14–18 are methods, published scenario
analyses or historical analogues; sources 10, 13, 19 and 20 are qualitative response and risk
context.

### 1.3 Scripts (stdlib only, no numpy; run with `python3 -I`)

| script | what it does |
|---|---|
| `reasoning/code/all_forecast_evidence_2026-12-29.py` | the evidence pass: data-quality screen, weekly series on all seven alignments, DOW profile and block exposures, level estimators + blend backtest over every daily post-peak origin, seven growth estimators per metric, D/C AR(1), isolation/yield/resolution accounting, phase-split regression, the full published `+1` calibration record, and the realised regime of the 2026-12-22 round under its own rules. Writes `_all_forecast_evidence_2026-12-29.json`. |
| `reasoning/code/all_forecast_diag_2026-12-29.py` | this round's new diagnostics: the grid-provisional reads and the 2026-12-19 validation, the three-window provincial bloc regression, the D/C level read, the holiday-displacement arithmetic, and the spreads that set `LEVEL_LOGSD`. Writes `_all_forecast_diag_2026-12-29.json`. |
| `reasoning/code/all_forecast_score_2026-12-29.py` | scores the 2026-12-22 round's `+1` block **both ways** (DOW-rescale of 7 of 9 days; and with the grid-provisional two days) and classifies the realised regime under that round's own rules under both readings. |
| `reasoning/code/all_forecast_full_2026-12-29.py` | **the generator.** Produces all five CSVs from one 120,000-path ensemble plus the spillover and nowcast layers. Every judgment call is a named constant with its evidence in the comment above it. |
| `reasoning/code/all_forecast_validate_2026-12-29.py` | the independent validator: re-reads the five published CSVs and re-checks every structural requirement, **including re-deriving all 32 turning-point boundary probabilities from the published Numbers quantiles alone** by linear interpolation of the empirical CDF. Largest gap over all 32: **0.0086**. |
| `reasoning/code/all_forecast_trace_2026-12-29.py` | the sensitivity/trace pass: reproduces the central mechanism arithmetic and runs clean one-parameter sweeps (no Monte Carlo, so each row isolates one choice), plus the cross-deliverable reconciliation arithmetic of §9. |

---

## 2. Shared frame (identical in every CSV that carries the field)

### 2.1 Dates

* `forecast_date` = **2026-12-29** (pipeline runtime contract; a Tuesday).
* Information cutoff = **2026-12-29T01:14Z**. Nothing published after it is used.
* `anchor_date` = **2026-12-25** — the latest date on or before the cutoff on which the DRC
  series reports a cumulative confirmed case or death count. **Verified directly from the
  file**: the 2026-12-26 and 2026-12-27 rows exist but their
  `national_cumulative_confirmed_cases` and `national_cumulative_confirmed_deaths` cells are
  empty, so 2026-12-25 is the anchor. It is a **Friday**.
* Horizons `+1..+4` = the first four Sundays strictly after `forecast_date`:
  **2027-01-03, 2027-01-10, 2027-01-17, 2027-01-24**.
* `days_from_anchor` = **9, 16, 23, 30**.
* Blocks: `+1` = 2026-12-26 … 2027-01-03 (**9 days**), `+2` = 01-04 … 01-10,
  `+3` = 01-11 … 01-17, `+4` = 01-18 … 01-24.
* `current_week_ending` = the latest Sunday on or before `forecast_date` = **2026-12-27**, i.e.
  **two days beyond the anchor**. `horizon_week_ending` = 2027-01-03, 01-10, 01-17, 01-24 — the
  same dates as `horizon_date` at each `+k`, as required.
* **Exposure.** The `+1` block is nine days, so it is *not* 9/7 = 1.28571 weeks of reporting
  exposure: on the EWMA day-of-week profile (half-life 28 d, 112-day window) it carries
  **1.29818 weeks for cases** and **1.27575 for deaths**, because the block contains two
  Saturdays and two Sundays, and those days are weak for deaths (Sat 0.9606, Sun 0.9697) but
  strong for cases (Sat 1.0174, Sun 1.0699). Blocks `+2..+4` are exactly 1.000 weeks for both
  metrics. DOW multipliers: cases Mon 0.9573, Tue 1.0125, Wed 1.0103, Thu 0.9914, Fri 0.9412,
  Sat 1.0174, Sun 1.0699; deaths Mon 1.0302, Tue 1.0055, Wed 0.9779, Thu 1.0811, Fri 0.9751,
  Sat 0.9606, Sun 0.9697.

### 2.2 Country and neighbour set

`country` / `source_countries` = **DRC** throughout. Neighbour set for 3.3 = DRC's nine land
border neighbours: **Angola, Burundi, Central African Republic, Republic of the Congo, Rwanda,
South Sudan, Tanzania, Uganda, Zambia**, plus **ANY_NEIGHBOUR**. Kenya (9 cases, declared
Ebola-free 2026-12-23) and Nigeria (1 imported case, Ebola-free 2026-12-07) are **not** in the
set — they do not border DRC — but both enter §6.1 as evidence in the exportation-hazard
numerator.

### 2.3 Anchors

| metric | anchor value at 2026-12-25 |
|---|---|
| cumulative confirmed **cases** | **14,001** |
| cumulative confirmed **deaths** | **7,066** |
| (context) cumulative recovered | 3,945 |
| (context) suspects in isolation | 846 |

Reported cumulative CFR at the anchor = 7,066 / 14,001 = **0.50468**.

### 2.4 Scoring the published record — and what changed as a result

**The 2026-12-22 round's `+1` block** was 2026-12-19 … 12-27 (nine days). The series reaches
2026-12-25, i.e. **seven of the nine days**, and this round has grid-provisional reads for the
other two (§3.1). `all_forecast_score_2026-12-29.py` scores it both ways:

| metric | published `+1` median | observed 12-19…12-25 | (a) DOW-rescaled full block | (b) with grid-provisional 12-26/27 | log err (a) / (b) | z (a) / (b) | inside 90%? |
|---|---|---|---|---|---|---|---|
| cases | 538 | 435 | **564.7** | **541.0** | +0.0484 / **+0.0056** | +0.27 / **+0.03** | yes [401, 726] |
| deaths | 290 | 266 | **339.3** | **326.0** | +0.1571 / **+0.1170** | +0.64 / **+0.48** | yes [192, 431] |

**Cumulative tracking.** That round's `+1` cumulative medians for 2026-12-27 were **14,104** and
**7,090** (90% [13,967–14,292] and [6,992–7,231]). The series at 2026-12-25 reads 14,001 / 7,066;
adding the grid-provisional two days gives **14,107 / 7,126** — log errors of **+0.0002** and
**+0.0051**, both comfortably inside.

**Realised regimes under that round's own rules** (its `L0_cases` 430.07, `L0_deaths` 241.29,
ĝ_cases 0.96167 branch A, ĝ_deaths 0.96922 branch A):

* **cases**, grid-provisional reading: block 541.0 → weekly-equivalent **416.74**,
  c = ln(416.74/430.07) = **−0.03149**; branch A bars were peak ≤ −0.12908, cont ≤ +0.00092,
  reac > +0.07232 → **`continued_trend`**, that round's **modal** call at 0.29 (rank 1 of 4).
  (Under the DOW-rescale reading it would have been `plateau`, 0.15, rank 4 — the difference is
  entirely the holiday dip, which the DOW rescale cannot see.)
* **deaths**, grid-provisional reading: block 326.0 → weekly-equivalent **255.54**,
  c = **+0.05737**; bars peak ≤ −0.12126, cont ≤ +0.00874, reac > +0.07232 → **`plateau`**,
  that round's weakest call at 0.10 (rank 4 of 4). (DOW-rescale reading: `reacceleration`,
  0.28, rank 2.)

**The full `+1` record, 21 fully-observed rounds** (`all_forecast_evidence_2026-12-29.py` §10):

| metric | mean log err | RMS log err | RMS(z) | cover 90% | last 5 RMS(z) | last 8 RMS(z) |
|---|---|---|---|---|---|---|
| cases | **−0.0042** | 0.1695 | **0.679** | 20/21 | **0.177** | 0.257 |
| deaths | **+0.0090** | 0.1879 | **0.702** | 21/21 | **0.543** | 0.504 |

Deaths' last five log errors: +0.0000, +0.0399, +0.2298, +0.0933, −0.0176 (mean **+0.0691**);
cases': −0.0194, +0.0632, +0.0192, +0.0116, −0.0238 (mean **+0.0102**).

**What I changed as a result.**

1. **The deaths bias is a ρ bias, so `DC_TARGET` and `DC_PHI` are both raised, hard.** The
   2026-12-22 miss decomposes cleanly: that round's case path scored +0.0056 (essentially
   perfect) while its ρ₁ of 0.54749 faced a realised block ratio of about 0.60 — **all of the
   11.7% death miss is ρ**. The same decomposition holds for 2026-12-01 (+0.2298) and
   2026-12-08 (+0.0933). §3.3 replaces the backward-looking 12-week attractor with the
   **measured 27-day increment ratio (0.58285)** shrunk slightly, and slows the reversion.
2. **The case level call was right twice running, and the data are no longer a sawtooth, so the
   estimator weights are HELD and `LEVEL_LOGSD` is CUT.** The blend backtest ordering is
   unchanged for a ninth round (m7-heavier = smaller |bias|, larger RMS), so there is no evidence
   to move the weights; what has changed is that the estimators have closed up, and that is a
   variance statement, so it goes into `LEVEL_LOGSD` (0.095 → 0.080), not into the location.
3. **The case width target is cut for the first time in six rounds, by 3 points only.** 21
   rounds at RMS(z) 0.679 with 20/21 coverage, and five consecutive rounds at 0.177, say the
   case interval is persistently generous. It is cut to 0.85 rather than to the ~0.70 the record
   would license, because the `+1` block spans New Year and starts with two unparsed days.
4. **The turning-point machinery is unchanged**, but the grid-provisional scoring changes how
   last round is read: the case modal call was **right** (rank 1 of 4) rather than wrong. The
   deaths modal call was wrong under either reading. The regime *labels* move a long way again,
   for the mechanical reason documented in §5.4: both reference regimes moved, and deaths
   crossed the branch cut back into branch B.
5. **A new, reusable datum type is admitted, with a cap on its confidence.** The grid-provisional
   reads are used for one purpose only — measuring the holiday dip — at `P_GRID_VALID = 0.65`,
   because the October counter-example (`"4"/"2"` on 2026-10-07/08, against a realised ~62/day)
   shows the extraction is not always the day's increment.

---

## 3. Epidemiological read of the data

### 3.1 Data-quality screen (all from `all_forecast_evidence_2026-12-29.py` and `..._diag_...`)

* **Monotonicity: clean.** Zero violations in either cumulative series across all 219 rows.
* **Missing days (last 90):** only 2026-11-02. **Blank confirmed-count cells:** 2026-10-07,
  2026-10-08, **2026-12-26, 2026-12-27**.
* **Case spikes > 3× the trailing-14 median in the last 60 days: none.**
* **The two blank December rows, and the 2026-12-19 validation.** This is the round's one new
  piece of in-repo evidence and it is worth stating precisely:

  | date | sitrep | grid extraction (cases / deaths) | what the series later recorded |
  |---|---|---|---|
  | 2026-10-07 | N146 | 4 / 2 | row still blank; 10-06 → 10-09 implies **~62 cases/day** — the extraction was **neither** cumulative nor the increment |
  | 2026-10-08 | N147 | 4 / 2 | as above |
  | 2026-12-19 | N219 | **71 / 43** | row filled: 13,566 → **13,637** and 6,800 → **6,843**, i.e. increments of **exactly 71 and exactly 43** |
  | 2026-12-26 | N226 | 47 / 34 | still blank |
  | 2026-12-27 | N227 | 59 / 26 | still blank |

  The 2026-12-19 match is on **both** metrics simultaneously and is therefore not plausibly
  coincidence. The October rows cap the confidence: `P_GRID_VALID = 0.65`. A second caution is
  that the 2026-12-26 row's isolation cell reads **229** against 846 the day before and 900 the
  day after — that row's parse is visibly degraded.
* **Publication lag four days** (anchor 2026-12-25, cutoff 2026-12-29T01:14Z), tied with last
  round for the longest of the series, and the two days closest to the anchor are the blank ones.
  This, plus the within-week spread, is why `P_REPORT_SHOCK` goes 0.14 → **0.15**.

### 3.2 Weekly series — the sawtooth resolved

Model alignment (Friday-ending weeks, derived from the anchor), last 13 weeks:

| w/e | cases | deaths | D/C |
|---|---|---|---|
| 2026-10-02 | 453 | 228 | 0.5033 |
| 2026-10-09 | 472 | 235 | 0.4979 |
| 2026-10-16 | 501 | 221 | 0.4411 |
| 2026-10-23 | 461 | 267 | 0.5792 |
| 2026-10-30 | 538 | 255 | 0.4740 |
| 2026-11-06 | 464 | 244 | 0.5259 |
| 2026-11-13 | 438 | 230 | 0.5251 |
| 2026-11-20 | 446 | 243 | 0.5448 |
| 2026-11-27 | 492 | 250 | 0.5081 |
| 2026-12-04 | 414 | 264 | 0.6377 |
| 2026-12-11 | 490 | 286 | 0.5837 |
| 2026-12-18 | 408 | 225 | 0.5515 |
| **2026-12-25** | **435** | **266** | **0.6115** |

Last round's central question was whether the −16.7% week was a trend or an outlier. **It was an
outlier**: the series came back to 435, which is 0.4% below the 28-day mean (436.75) and 3.2%
above the 14-day mean (421.5). Mon–Sun weeks read cases **442, 454, 480, 474, 438, 431** and
deaths **239, 239, 250, 302, 251, 244** — flat on cases with a visible deaths bump in the week
ending 2026-12-06.

**The seven weekly grids** (trailing week, each weekday as the week-ending day):
cases **413 (Mon), 427 (Sat), 430 (Wed), 431 (Sun), 435 (Fri, adopted), 436 (Tue), 453 (Thu)** —
a span of 9.7%; deaths **233, 239, 244, 245, 245, 254, 266** — a span of 14.2%. Both roughly
half of last round's. The adopted Friday grid sits in the middle of the case distribution.

### 3.3 The deaths ratio — the round's biggest correction

| reading | value |
|---|---|
| anchor week 266/435 | **0.61149** |
| blended `DC_NOW` = L0_deaths/L0_cases = 257.6425/430.4375 | **0.59856** |
| lag-corrected: `DC_NOW` × ĝ_cases^(9.3/7) | **0.59589** |
| 4-week anchor-aligned mean | 0.59608 |
| 4-week ratio-of-sums (1,041/1,747) | 0.59588 |
| 8-week ratio-of-sums (2,008/3,587) | 0.55980 |
| 12-week ratio-of-sums | 0.53715 |
| 12-week mean | 0.54004 |
| AR(1) long-run (β = +0.1251, resid sd 0.1070, 13 pairs) | 0.53614 |
| **measured increment ratio 2026-12-16…12-21** (207/367) | **0.56403** |
| **measured increment ratio 2026-11-25…12-21** (1,013/1,738) | **0.58285** |
| composition-implied on 27-day shares (cumulative provincial CFRs) | 0.53220 |
| composition-implied on 6-day shares | 0.54229 |

Five things point the same way:

**(a) The recent cluster is a step, not noise.** The four anchor-aligned weeks to 2026-12-25
average **0.59608**; the four before them average **0.52599**. A +13.3% step sustained for a
month.

**(b) The composition explains it and keeps explaining it.** Nord-Kivu's cumulative CFR is
2,423/4,233 = **0.5724** against Ituri's 4,193/8,761 = **0.4786**, and Nord-Kivu's share of new
cases has gone 49.5% → 58.4% → **68.4%**.

**(c) The directly measured increment ratios are far above the backward cluster** — 0.564 over
the freshest six days, 0.583 over the reconciled month.

**(d) The lag correction no longer pulls ρ down.** With ĝ_cases = 0.99664 the correction is
worth only −0.0027, against −0.0184 last round.

**(e) The decisive diagnostic: ρ has been drifting UP through the whole post-peak period, and the
model's structure has been fighting it.** Deaths here are cases × ρ, so the model's implied death
drift is the *case* post-peak blend drift plus whatever ρ does. The series' own post-peak blend
bias for **deaths**, conditional on the flat bin, is **+0.00617 / +0.02183 / +0.01877 / +0.01970**
at k = 1..4, against the **case** figures of −0.04214 / −0.07940 / −0.09416 / −0.09983. The
difference — what the data say ρ itself has done post-peak — is **+2.7% / +5.4% / +6.4% / +7.5%**.
Mean-reverting ρ *downward* has been the wrong sign for five rounds.

**Adopted: `DC_TARGET_M` 0.535 → 0.578 (sd 0.045 held), `DC_PHI_M` 0.48 → 0.58 (sd 0.25 held),
`DC_NOISE_SD` 0.060 held.** The target is the measured 27-day increment ratio (0.58285) shrunk
very slightly toward the backward cluster. It sits **below** the 4-week reads (0.596) and the
lag-corrected current value, and **above** the composition read and the 12-week cluster.

*Why not the composition read.* It is built from provincial **cumulative** CFRs, which are
structurally below the current **flow** CFR in both provinces (Nord-Kivu's measured flow CFR on
2026-12-16…12-21 is 150/251 = 0.598 against a cumulative 0.5724; Ituri's is 56/114 = 0.491
against 0.4786). As a forward attractor it is biased low.

*Why not flat at `DC_NOW`.* Pinning ρ at 0.59856 would hand the forecast to a one-month window at
a series high. The adopted path still reverts, just slowly:
ρ_k = 0.578 + (0.59856 − 0.578)·0.58^k = **0.58993 / 0.58492 / 0.58201 / 0.58033**, a −3.0% move
over four weeks against last round's −4.4% in one.

### 3.4 Confirmation yield, the isolation census, and resolutions

Anchor-aligned weeks (`all_forecast_evidence_2026-12-29.py` §7):

| w/e | isolation mean | confirmations / isolation-day | recoveries | resolutions (deaths + rec) | death share |
|---|---|---|---|---|---|
| 2026-11-20 | 1,812.1 | 0.0352 | 171 | 414 | 0.587 |
| 2026-11-27 | 1,453.7 | 0.0483 | 147 | 397 | 0.630 |
| 2026-12-04 | 1,177.4 | 0.0502 | 178 | 442 | 0.597 |
| 2026-12-11 | 1,041.9 | 0.0672 | 150 | 436 | 0.656 |
| 2026-12-18 | 1,105.3 | 0.0527 | 100 | 325 | 0.692 |
| **2026-12-25** | **900.4** | **0.0690** | **130** | **396** | **0.672** |

Every signal reversed last round's direction: the isolation census fell 18.5%, the yield rose
30.9%, confirmations rose 408 → 435, recoveries 100 → 130, resolutions 325 → 396. Implied mean
residence time in the suspect pool = 7 × 900.4 / 435 = **14.5 days**, down from 19.0. This drives
§7 (ascertainment up) and §8 (delay faster).

### 3.5 Bloc composition — three windows, and Nord-Kivu keeps taking share

Four ECDC decompositions, every one of which reconciles to the in-repo national row **to the
unit** (`all_forecast_diag_2026-12-29.py` §B):

| data date | Ituri | Nord-Kivu | other | sum | repo row |
|---|---|---|---|---|---|
| 2026-11-16 | 7,911 | 2,925 | 668 | 11,504 | 11,504 ✓ |
| 2026-11-24 | 8,140 | 3,181 | 700 | 12,021 | 12,021 ✓ |
| 2026-12-15 | 8,647 | 3,982 | 763 | 13,392 | 13,392 ✓ |
| **2026-12-21** | **8,761** | **4,233** | **765** | **13,759** | **13,759 ✓** |

(The 11-16 and 11-24 rows are reconstructed backwards from the 12-15 snapshot using the window
increments recorded in the previous round's file; all four sums then check out.)

| window | days | DOW exposure | Ituri | N-Kivu | other | total | shares |
|---|---|---|---|---|---|---|---|
| W1 2026-11-17…11-24 | 8 | 1.1446 wk | 229 | 256 | 32 | 517 | 0.443 / 0.495 / 0.062 |
| W2 2026-11-25…12-15 | 21 | 3.0000 wk | 507 | 801 | 63 | 1,371 | 0.370 / 0.584 / 0.046 |
| W3 2026-12-16…12-21 | 6 | 0.8554 wk | 114 | 251 | 2 | 367 | **0.311 / 0.684 / 0.005** |

Weekly rates: Ituri **200.1 → 169.0 → 133.3**, Nord-Kivu **223.7 → 267.0 → 293.4**, other
**28.0 → 21.0 → 2.3**.

**Three windows, not two.** With a third decomposition the bloc growth is now a **weighted
log-linear regression** of each bloc's weekly rate on its DOW-weighted centroid, with Poisson
(count) weights, rather than a two-window ratio. That matters because W3 is only six days long: a
two-window ratio would hand the whole measurement to 367 cases and would read Ituri −11.6%/wk and
other −68%/wk. The regression gives

* `MEAS_G` Ituri **0.90775** (−9.2%/wk), Nord-Kivu **1.07080** (+7.1%/wk), other **0.79225**
  (−20.8%/wk);
* after `SHRINK_MAIN = 0.20` / `SHRINK_OTHER = 0.10`: `G_ITURI` **0.98155**, `G_NKIVU`
  **1.01416**, `G_OTHER` **0.97923`.

**Shares come from the 27-day window** (W2+W3 = 1,738 cases): `S_ITURI_M` **0.35731**,
Nord-Kivu 0.60529, `S_OTHER_M` **0.03740**. A six-day window gives "other" two cases, which is a
rounding error, not a share. `S_ITURI_SD` is raised 0.035 → **0.045** because W3 alone reads 0.311.

**No sign disagreement this round.** The share-weighted national implied growth is
0.35731×0.90775 + 0.60529×1.07080 + 0.03740×0.79225 = **1.00213**, i.e. **+0.21%/week** unshrunk
(+0.12%/wk after shrinkage), against a national ĝ of −0.34%/week. Across eight rounds this
mechanism has read +0.5%, −8.7%, +1.9%, +2.8%, +3.1%, +3.2%, +1.7%, +0.1% against a national
series of +0.7%, +1.8%, −2.7%, +0.5%, −2.2%, −0.45%, −3.8%, −0.34%. `W_BLOC` is **held at 0.10**.

### 3.6 Why α = 0 is retained, and the drift steepens

`α = 0` (the measured ĝ is never used as a forward rate, only as the turning-point reference) is
retained for a ninth round. The phase-split regression
(`all_forecast_evidence_2026-12-29.py` §8) is as strong as ever — cases slope **−2.223**,
R² 0.355 at k = 1 over 126 post-peak daily origins; −0.512 / R² 0.268 at k = 4 — and says that in
this series a weak growth read has been followed by a rebound and a strong one by a fall.

**What is different from last round.** Both metrics have moved from the **DECLINE** bin back to
the **FLAT** bin (ĝ_cases 0.96167 → 0.99664, ĝ_deaths 0.96922 → 1.01770). The flat bin's realised
forward case growth has been **−4.1%** at k = 1 (n = 71), −7.6% at k = 2, −9.0% at k = 3, −9.5%
at k = 4, where the unconditional post-peak blend bias reads −0.02946 / −0.05097 / −0.05590 /
−0.07723 (n = 19/18/17/16 anchor-weekday origins). **This round the two AGREE in sign**, for the
first time in three rounds, which is why `W_COND` matters less than usual:

* blended at `W_COND = 0.50`: **−0.03580 / −0.06518 / −0.07503 / −0.08853**;
* least-squares drift linear in k through the origin: **β = −0.024846 per k**;
* halved by `POSTPEAK_SHRINK = 0.50`: `PP_DRIFT` = **−0.01242 / −0.02485 / −0.03727 / −0.04969**,
  i.e. **−1.24%/week**, against −0.51%/week last round.

`W_COND` is **held at 0.50** for a tenth round; the trace sweep shows the full span 0 → 1 moves
the `+4` central weekly level by only **+0.92% to −0.91%** (§4.6), the narrowest it has ever been,
precisely because the two readings now agree.

### 3.7 Level estimators, adopted regime ĝ, Rt proxy

| estimator | cases | deaths |
|---|---|---|
| m7 (trailing 7 d) | 435.00 | 266.00 |
| prev7 | 408.00 | 225.00 |
| m14 | 421.50 | 245.50 |
| m28 | 436.75 | 260.25 |
| (cross-check) cohort Mon–Fri, DOW-scaled | 416.06 | 258.20 |
| (cross-check) last complete Mon–Sun | 431.00 | 244.00 |

`LEVEL_W` = m7 0.60 / prev7 0.13 / m14 0.10 / m28 0.17 (**held**, ninth round). Blend backtest
over every daily post-peak origin reproduces the same ordering for a ninth round — m7-heavier
blends carry the smaller |bias| at every horizon for both metrics (cases k = 1: 0.50-blend
−0.0332, 0.60 −0.0310, 0.70 −0.0293, m7-only −0.0219) while m7-only still has the largest k = 1
RMS (0.1235 against 0.1159).

**L0_cases = 0.60×435 + 0.13×408 + 0.10×421.5 + 0.17×436.75 = 261 + 53.04 + 42.15 + 74.2475 =
430.4375.**
**L0_deaths = 0.60×266 + 0.13×225 + 0.10×245.5 + 0.17×260.25 = 159.6 + 29.25 + 24.55 + 44.2425 =
257.6425.** `DC_NOW` = 257.6425/430.4375 = **0.59856**.

**Growth, seven estimators per metric, each from its own series:**

| estimator | cases | deaths |
|---|---|---|
| r7_7 | 1.0662 | 1.1822 |
| w2 | 0.9657 | 0.9448 |
| w3 | 0.9953 | 1.0087 |
| w4 | 0.9871 | 1.0186 |
| postpeak | 0.9804 | 0.9848 |
| reg4 | 0.9965 | 0.9785 |
| reg6 | 0.9853 | 1.0062 |
| **mean ĝ** | **0.99664** | **1.01770** |
| above 1 | 1 of 7 | 4 of 7 |
| Rt proxy (GI 15.4 d) | **0.9926** | **1.0393** |

Cases: −0.34%/week — effectively flat (a notional halving time of ~206 weeks). Deaths:
+1.77%/week — a notional doubling time of ~39 weeks. **The deaths reading is fragile**: it is
carried almost entirely by r7_7 = 266/225 = 1.1822, a bounce off the lowest week in six; the
Mon-, Tue-, Wed-, Sat- and Sun-grids all read ĝ_deaths below 1.

**Branch cut** = exp((ln 1.075 − 0.040)/4) = **1.00811**. ĝ_cases 0.99664 ≤ cut → **branch A**
(margin +1.15%); ĝ_deaths 1.01770 > cut → **branch B** (margin −0.94%). Deaths crosses back into
branch B after one round in A, and it crosses by less than 1% — the fragility is explicit in §5.4.

### 3.8 The holiday mechanism — measured this round

The `+1` block is 2026-12-26 … 2027-01-03. Blocks `+2..+4` (from 2027-01-04) contain no public
holiday.

**The measurement.** Expected counts over Sat 12-26 + Sun 12-27 at the anchor level, on each
metric's own DOW profile:

* cases: (430.4375/7) × (1.0174 + 1.0699) = 61.491 × 2.0873 = **128.35**
* deaths: (257.6425/7) × (0.9606 + 0.9697) = 36.806 × 1.9303 = **71.04**

Grid-provisional observed: **106 cases** (ratio **0.8259**, Poisson z −1.97) and **60 deaths**
(ratio **0.8445**, z −1.31). Both metrics dip by nearly the same amount, which is what a
sitrep-pipeline calendar effect should look like and is why the holiday draw stays **shared**
between cases and deaths.

**From two days to a nine-day block.** Applying 0.826 to the two measured days, **1.000** to the
four working days 12-28 … 12-31 (justified: the previous round's `+1` ran at full rate over
12-19 … 12-25, printing 435 against an L0 of 430.07), **0.850** to New Year's Day and **0.930**
to the 2–3 January weekend, and weighting by the case DOW profile:

| date | day | DOW weight | multiplier | class |
|---|---|---|---|---|
| 2026-12-26 | Sat | 1.0174 | 0.826 | measured |
| 2026-12-27 | Sun | 1.0699 | 0.826 | measured |
| 2026-12-28 | Mon | 0.9573 | 1.000 | working day |
| 2026-12-29 | Tue | 1.0125 | 1.000 | working day |
| 2026-12-30 | Wed | 1.0103 | 1.000 | working day |
| 2026-12-31 | Thu | 0.9914 | 1.000 | working day |
| 2027-01-01 | Fri | 0.9412 | 0.850 | New Year's Day |
| 2027-01-02 | Sat | 1.0174 | 0.930 | Jan weekend |
| 2027-01-03 | Sun | 1.0699 | 0.930 | Jan weekend |

(2.0873×0.826 + 3.9715×1.000 + 0.9412×0.850 + 2.0873×0.930) / 9.0873 = 8.4368/9.0873 =
**0.92842**, so ln h₁ = **−0.07427**.

**Mixing with the previous round's assumption at `P_GRID_VALID = 0.65`:**
`HOL_MU1` = 0.65 × (−0.07427) + 0.35 × (−0.025) = **−0.05703**. `HOL_SD1` is **held at 0.058**,
which puts the 90% range of the `+1` multiplier at about **−14% … +4%** — it still admits no dip
at all, which is what a 0.65 confidence requires. `HOL_MU2` = **0.000** (sd 0.028): the `+2`
block has no holiday; what it has is the catch-up, and the catch-up is produced mechanically by
`HOL_BORROW = 0.75` (count-conserving: what is displaced out of a block is carried into the next
at 75%, the remaining 25% being what spills past `+4` or never arrives).

---

## 4. Deliverable 3.1 — Numbers

`forecasts/all/numbers/2026-12-29_full.csv` — 16 rows, header exactly as specified.

### 4.1 Construction (four passes, 120,000 published paths, seed 20261229)

Per path, for k = 1..4:

1. **Level.** `base_c = L0_CASES × exp(LEVEL_LOGSD·z)`, one z per path, **perfectly correlated
   across horizons**. `LEVEL_LOGSD` **0.095 → 0.080** (§3.2 spreads halved; not back to 0.075
   because of the four-day lag and two blank rows).
2. **Bloc multiplier.** Three blocs with attractors `G_ITURI/G_NKIVU/G_OTHER`, lognormal
   dispersion (0.085 / 0.105 / 0.170), an AR(1) memory of 0.72 on the shocks, and per-bloc
   regime shocks (P(up) = P(down) = 0.09–0.10, magnitudes N(0.28, 0.14) / N(0.25, 0.12), ramped
   at 0.25/quarter). Entered at `W_BLOC = 0.10` as `R^0.10`.
3. **Post-peak drift.** `exp(PP_DRIFT[k])` from §3.6.
4. **Structural random walk.** `STRUCT_STEP = 0.100 × √k`.
5. **Administrative reporting shock.** With probability `P_REPORT_SHOCK = 0.15`, a backlog
   U(1.12, 1.50) or a gap U(0.68, 0.92), with 45% of the displacement borrowed back next block.
6. **Deaths.** `ρ_k = DC_TARGET + (DC_NOW − DC_TARGET)·φ^k`, with `DC_TARGET ~ N(0.578, 0.045)`
   truncated to [0.30, 0.70], `φ ~ N(0.58, 0.25)` truncated to [0, 1], multiplicative noise
   `exp(N(0, 0.060))`, and ρ clipped to [0.25, 0.85]. Plus a 5% chance per block of a bulk
   administrative revision of ±U(50, 320) deaths (last seen 2026-10-31, +314 Ituri).
7. **Exposure and observation noise.** Weekly level × `EXPC[k]/7` (cases) or `EXPD[k]/7`
   (deaths), times `exp(N(0, OBS_LOGSD) − ½σ²)` with `OBS_LOGSD_C = 0.0624`,
   `OBS_LOGSD_D = 0.0389` (both derived from the 10-week week-on-week log-change sd of 0.1333 /
   0.1241, net of Poisson).
8. **Holiday displacement.** `λ_k ← λ_k·h_k + carry`, `carry = 0.75·λ_k·(1 − h_k)`, with the
   **same** h draws for cases and deaths.
9. **Poisson draw**, then the width-calibration passes (widen / shrink to `TGT_LOGSD_*`) and a
   final `align` pass that pins each metric's published median to the documented central path.

**Central path arithmetic** (reproduced independently in `all_forecast_trace_2026-12-29.py` §A):

| k | R_central | R^0.10 | exp(PP_DRIFT) | combined | pre-holiday weekly cases | ρ | pre-holiday weekly deaths |
|---|---|---|---|---|---|---|---|
| 1 | 1.001202 | 1.000120 | 0.987773 | 0.987773 | **425.17** | 0.58992 | **250.82** |
| 2 | 1.002664 | 1.000266 | 0.975460 | 0.975720 | **419.99** | 0.58492 | **245.66** |
| 3 | 1.004384 | 1.000437 | 0.963420 | 0.963839 | **414.87** | 0.58201 | **241.46** |
| 4 | 1.006361 | 1.000634 | 0.951520 | 0.952127 | **409.83** | 0.58033 | **237.84** |

Converted to block counts, displaced across the holiday, converted back:

* cases pre-holiday block counts **552.0 / 420.0 / 414.9 / 409.8** → post **521.4 / 442.9 /
  414.9 / 409.8**; weekly-equivalent **401.62 / 442.92 / 414.87 / 409.83**;
* deaths pre-holiday **320.0 / 245.7 / 241.5 / 237.8** → post **302.3 / 259.0 / 241.5 / 237.8**;
  weekly-equivalent **236.92 / 258.95 / 241.46 / 237.84**.

The `+1` carry is 0.75 × 552.0 × 0.05541 = **22.9 cases** and 0.75 × 320.0 × 0.05541 = **13.3
deaths**, which is the entire `+2` bump (420.0 → 442.9 and 245.7 → 259.0).

### 4.2 Published medians and the arithmetic behind them

| metric | type | +1 (2027-01-03) | +2 (01-10) | +3 (01-17) | +4 (01-24) |
|---|---|---|---|---|---|
| cases | new | **522** | **443** | **415** | **411** |
| cases | cumulative | **14,523** | **14,973** | **15,396** | **15,817** |
| deaths | new | **302** | **259** | **242** | **238** |
| deaths | cumulative | **7,368** | **7,632** | **7,881** | **8,128** |

* `+1` cumulative cases = 14,001 + 522 = **14,523** ✓ (and this identity holds at **every one of
  the 19 quantile levels**, by construction, as the validator confirms).
* `+1` cumulative deaths = 7,066 + 302 = **7,368** ✓.
* Later cumulative medians are **medians of the path sums**, not sums of medians, which is why
  14,973 ≠ 14,523 + 443 exactly (it is 14,523 + 450) and 7,881 ≠ 7,632 + 242 exactly (it is
  7,632 + 249). Quantiles do not add; only the `+1` identity is exact.

**A direct consistency check against the two grid-provisional days.** The `+1` block's first two
days are already provisionally observed at 106 cases / 60 deaths. The published median implies
522 − 106 = **416 cases** and 302 − 60 = **242 deaths** over 2026-12-28 … 2027-01-03 — which is
exactly **1.000 weeks** of exposure on both metrics' DOW profiles. Against L0_cases 430.44 and
L0_deaths 257.64 that is **0.967** and **0.939** — a New-Year week running a little below the
anchor level, which is what the mechanism says and what the two measured days imply.

### 4.3 Risks to the central path, named

1. **The holiday magnitude rests on a two-day measurement whose provenance is 65% trusted.** If
   the grid reads are wrong, the `+1` case median is ~5.9% low (the trace's "holiday off" row
   gives 425.2 weekly-equivalent against 401.6). This is the largest single-parameter sensitivity
   in the round.
2. **The deaths location call.** `DC_TARGET` moved +0.043 in one round. The trace's (target, φ)
   sweep spans +1 death medians from 229.2 (composition read, φ 0.58) to 240.4 (flat at
   `DC_NOW`), i.e. **−3.3% to +1.5%** around the published 236.9.
3. **ĝ_deaths is a one-week bounce.** 4 of 7 estimators above 1, but r7_7 = 1.1822 does most of
   the work and five of the seven weekly grids put ĝ_deaths below 1. This is a turning-point
   risk (§5.4), not a Numbers risk, because α = 0.
4. **No ECDC refresh before `+1`.** The next planned update is 2027-01-07, after `horizon_date`
   `+1`. The provincial composition will be five to twelve days staler through the `+1` and `+2`
   blocks than it is now.
5. **A third consecutive extraction failure.** Two consecutive blank rows is unprecedented in
   this series; if the New Year sitreps also fail to parse, the `+1` block could be reported
   late in bulk, which `P_REPORT_SHOCK` = 0.15 prices but does not pin down.

### 4.4 Interval width, and why it grows the way it does

Targets are linear in `days_from_anchor`:
`TGT_LOGSD_C = 0.85 × (0.180 + (0.229/21)(d − 8))` and
`TGT_LOGSD_D = 1.00 × (0.228 + (0.242/21)(d − 8))` at d = 9/16/23/30, giving
cases **0.1623 / 0.2272 / 0.2920 / 0.3569** and deaths **0.2395 / 0.3202 / 0.4009 / 0.4815**.
After the widen/shrink pass (`SHRINK_FRAC = 0.75`, so shrinking is deliberately partial) the
**published** predictive log-sds are

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases | 0.1745 | 0.2292 | 0.2967 | 0.3597 |
| deaths | 0.2458 | 0.3243 | 0.4034 | 0.4869 |

**Why width grows with horizon.** Three sources compound at different rates: the perfectly
correlated level term (constant in k), the structural random walk (√k), and the bloc/ρ dispersion
(roughly linear in k). The predictive log-sd of weekly-equivalent new cases therefore widens
from **0.175** at `+1` to **0.360** at `+4`. The **cumulative** interval widens more slowly in relative terms because the anchor
(14,001) is a certainty: the `+4` cumulative 90% interval is 15,335–16,511, i.e. −3.0% / +4.4%
around the median, against −45% / +80% on `new`.

**Why cases narrow and deaths do not.** `TGT_CAL_C` 0.88 → 0.85 on 21 rounds of RMS(z) 0.679 and
five at 0.177; `TGT_CAL_D` held at 1.00 because the deaths problem is **location**, not width —
narrowing an interval while moving its centre by 9% would compound the risk if the move is wrong.
Note also that `LEVEL_LOGSD` fell in the same pass, so the case `+1` interval is barely narrower
than last round's (0.1745 against 0.1804) while being **reshaped**: less perfectly-correlated
level uncertainty, relatively more week-to-week noise.

### 4.5 Ascertainment and intervention assumptions

**Ascertainment is assumed stable over the four-week window.** The Numbers deliverable forecasts
*reported* counts, so §7's reporting rates enter only through *changes* in reporting. The
evidence for stability-with-slight-improvement is §3.4 (yield up 31%, census down 18.5%,
resolutions up) and ECDC's contact follow-up 74.4% → 78.6%. No multiplicative ascertainment trend
is applied, for three reasons: the indicator has oscillated (85.1 → 74.4 → 78.6) rather than
trended; the implied change over four weeks would be within the `P_REPORT_SHOCK` mixture anyway;
and the cumulative reporting rate of §7 moves only ~2% for a 5.6% change in one weekly indicator.

**Interventions, assessed rather than assumed.** There is **no licensed vaccine or specific
treatment for Bundibugyo virus** (ECDC 2026-12-23). The Tumaini ring-vaccination platform trial
has been vaccinating in Bunia since 2026-10-23, with a BDBV-specific candidate from 2026-11-30
and a third from 2026-12-07, and results are expected in early 2027 (source 19). **A ring-design
trial enrolling contacts of confirmed cases cannot plausibly bend the national reported curve
inside a four-week window**: its enrolment is a small fraction of a case load of ~435/week, it
is concentrated in one Ituri city while 68% of new cases are now in Nord-Kivu, and no efficacy
readout exists. **No pharmaceutical intervention effect is therefore included.** The
non-pharmaceutical effects that the evidence does support — isolation coverage, contact tracing,
safe burial — are already inside the fitted `PP_DRIFT` and the bloc attractors, and CDC's own
modelled scenarios (source 11) confirm that isolation coverage is the lever this outbreak's
trajectory responds to. If a vaccine effect did begin within the window it would push the curve
**below** the central path, which the `peak_decline` mass in §5 covers.

### 4.6 Sensitivity of the central path to the mechanism choices

From `all_forecast_trace_2026-12-29.py` §B (clean one-parameter sweeps on the central arithmetic,
no Monte Carlo), expressed as % change in the `+1` and `+4` weekly-equivalent case level:

| variant | +1 | +4 |
|---|---|---|
| **ADOPTED** | — | — |
| holiday mechanism OFF | **+5.87%** | 0.00% |
| `W_BLOC` 0 → 0.20 | −0.01% … +0.01% | −0.06% … +0.06% |
| `POSTPEAK_SHRINK` 0 → 1.0 | +1.25% … −1.23% | +5.09% … −4.85% |
| `W_COND` 0 → 1.0 | +0.23% … −0.23% | +0.92% … −0.91% |
| `L0` = m7 (435) | +1.06% | +1.06% |
| `L0` = prev7 (408) | −5.21% | −5.21% |
| `L0` = m28 (436.75) | +1.47% | +1.47% |
| `L0` = Mon-grid m7 (413) | −4.05% | −4.05% |
| `L0` = Thu-grid m7 (453) | **+5.24%** | +5.24% |

**Re-running the whole level read on the other six weekly grids** moves the `+1` central path
only **−0.7% to +2.1%** (§C of the trace), against −3.4% to +6.8% last round — the direct
consequence of the grids closing up, and the reason `LEVEL_LOGSD` could be cut.

Deaths-side sweep (case path held fixed), `+1` weekly-equivalent deaths:

| (target, φ) | ρ path | +1 weekly deaths | vs adopted |
|---|---|---|---|
| (0.53220, 0.58) composition, 27-d | 0.571 / 0.555 / 0.545 / 0.540 | 229.2 | −3.26% |
| (0.53715, 0.58) 12-wk ratio-of-sums | 0.573 / 0.558 / 0.549 / 0.544 | 230.0 | −2.91% |
| (0.56403, 0.58) 6-day increment | 0.584 / 0.576 / 0.571 / 0.568 | 234.6 | −0.99% |
| **(0.578, 0.58) ADOPTED** | **0.590 / 0.585 / 0.582 / 0.580** | **236.9** | **0.00%** |
| (0.578, 0.30) | 0.584 / 0.580 / 0.579 / 0.578 | 234.6 | −0.98% |
| (0.578, 0.80) | 0.594 / 0.591 / 0.589 / 0.586 | 238.7 | +0.77% |
| (0.58285, 0.58) 27-day increment | 0.592 / 0.588 / 0.586 / 0.585 | 237.7 | +0.35% |
| (0.59588, 0.58) 4-wk ratio-of-sums | 0.597 / 0.597 / 0.596 / 0.596 | 239.9 | +1.27% |
| (`DC_NOW`, 1.0) no reversion at all | flat 0.5986 | 240.4 | +1.46% |

The whole defensible range spans **−3.3% to +1.5%** on the `+1` death median — much tighter than
last round's 7.9%, because `DC_NOW` is now close to the attractor.

---

## 5. Deliverable 3.2 — Turning points

`forecasts/all/turning_points/2026-12-29_full.csv` — 40 rows.

### 5.1 Current dynamics of *new* reported counts (each metric from its own series)

**Cases.** Weekly new confirmed cases on the model grid: 446 · 492 · 414 · 490 · 408 · **435**.
ĝ_cases = **0.99664** (−0.34%/week), 1 of 7 estimators above 1, Rt proxy **0.9926**; notional
halving time ~206 weeks, i.e. **flat**. 14-day mean 421.5, 28-day mean 436.75 — both within 3.5%
of the trailing week. The curve of new cases has had no sustained direction for eleven weeks: the
last eleven weekly values range 408–538 with no trend and a standard deviation of 40 (8.6%).

**Deaths.** Weekly new confirmed deaths: 243 · 250 · 264 · 286 · 225 · **266**.
ĝ_deaths = **1.01770** (+1.77%/week), 4 of 7 above 1, Rt proxy **1.0393**; notional doubling time
~39 weeks. **This reading is fragile and the fragility matters**: r7_7 = 266/225 = 1.1822 is
doing most of the work, w2 = 0.9448 points the other way, and on five of the seven weekly grids
ĝ_deaths is below 1 (0.97677 to 0.99177). Deaths crossed the branch cut (1.00811) by only 0.95%.

**The two metrics are reading different things.** Cases are flat; deaths are rising because the
reported D/C has risen for a month (§3.3), not because case incidence has risen. That is the core
fact that the regime labels below encode.

### 5.2 Operationalisation

Regimes are defined on **weekly-equivalent new reported counts** W_k relative to the anchor level
L0, via c = ln(W_k / L0), with m_k = k·ln ĝ the reference regime at `+k`:

* `PLATEAU_P` = ln 1.075 = **0.072321** (half-width of "net near-zero change", ±7.5%);
* `STEEPER_MRG` = **0.090** per week ("materially different rate");
* `TREND_TOL` = **0.040** per week (tolerance around the reference);
* branch cut = (PLATEAU_P − TREND_TOL)/4 = **0.008081**, i.e. ĝ ≤ **1.00811** → branch A.

**Branch A** (current regime flat-or-falling): `reacceleration` if c > PLATEAU_P; `peak_decline`
if c ≤ m_k − 0.090k; `continued_trend` if c ≤ min(m_k + 0.040k, PLATEAU_P); else `plateau`.
**Branch B** (current regime rising): `peak_decline` if c < −PLATEAU_P; `reacceleration` if
c ≥ m_k + 0.090k; `continued_trend` if c ≥ max(m_k − 0.040k, −PLATEAU_P); else `plateau`.

Cases → **branch A**, deaths → **branch B**. Every path in the **same 120,000-path ensemble that
produced the Numbers CSV** is classified, and the path weights summed. Nothing is classified from
the median.

### 5.3 Published probabilities, and how each follows from the Numbers distribution

Thresholds, expressed both as weekly-equivalents and as the `new` counts that appear in the
Numbers CSV (so a reader can read the probabilities off the published quantiles):

**Cases (branch A, L0 = 430.44, ln ĝ = −0.00337):**

| horizon | peak bar | cont bar | reac bar | as NEW counts (peak / cont / reac) | published median NEW |
|---|---|---|---|---|---|
| +1 | 392.07 | 446.50 | 462.72 | **509.0** / 579.6 / 600.7 | 522 |
| +2 | 357.12 | 445.00 | 462.72 | 357.1 / 445.0 / 462.7 | 443 |
| +3 | 325.29 | 443.50 | 462.72 | 325.3 / 443.5 / 462.7 | 415 |
| +4 | 296.29 | 442.01 | 462.72 | 296.3 / 442.0 / 462.7 | 411 |

| horizon | continued_trend | any_substantial_change | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|
| +1 | 0.30 | 0.70 | 0.06 | **0.44** | 0.20 |
| +2 | 0.33 | 0.67 | 0.07 | 0.17 | **0.43** |
| +3 | 0.38 | 0.62 | 0.06 | 0.20 | 0.36 |
| +4 | **0.40** | 0.60 | 0.05 | 0.18 | 0.37 |

*Worked example, cases `+1`.* The peak bar as a `new` count is 392.07 × 1.29818 = **509.0**. The
published `+1` new-case quantiles bracket it: lo20 = 500 (p = 0.30) and lo10 = 511 (p = 0.45).
Linear interpolation gives P(new ≤ 509) ≈ 0.30 + 0.15 × (509−500)/(511−500) = **0.423**; the
ensemble (which uses un-rounded weekly values) gives **0.438**, published 0.44. The validator
re-derives all 32 such boundary probabilities from the published quantiles alone; the **largest
gap over all 32 is 0.0086**.

**Deaths (branch B, L0 = 257.64, ln ĝ = +0.01754):**

| horizon | peak bar | cont bar | reac bar | as NEW counts | published median NEW |
|---|---|---|---|---|---|
| +1 | 239.67 | 251.92 | 286.89 | **305.8** / 321.4 / 366.0 | 302 |
| +2 | 239.67 | 256.38 | 319.47 | 239.7 / 256.4 / 319.5 | 259 |
| +3 | 239.67 | 260.92 | 355.74 | 239.7 / 260.9 / 355.7 | 242 |
| +4 | 239.67 | 265.53 | 396.13 | 239.7 / 265.5 / 396.1 | 238 |

| horizon | continued_trend | any_substantial_change | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|
| +1 | 0.19 | 0.81 | 0.09 | **0.52** | 0.20 |
| +2 | 0.27 | 0.73 | 0.09 | **0.40** | 0.24 |
| +3 | 0.26 | 0.74 | 0.09 | **0.49** | 0.16 |
| +4 | 0.27 | 0.73 | 0.09 | **0.50** | 0.14 |

*Worked example, deaths `+1`.* The peak bar as a `new` count is 239.67 × 1.27575 = **305.8**. The
published `+1` new-death quantiles are median 302 (p = 0.50) and hi10 311 (p = 0.55), so
P(new ≤ 305.8) ≈ 0.50 + 0.05 × (305.8−302)/(311−302) = **0.521**; the ensemble gives 0.520,
published 0.52.

Every row satisfies `continued_trend + any_substantial_change = 1` and
`any = plateau + peak_decline + reacceleration` exactly to two decimals (the generator rounds the
four mutually exclusive regimes, repairs the residual on the largest, then derives `any` and
`continued_trend` from the repaired three).

### 5.4 Why the shape is what it is, and what is fragile about it

**The cases `+1` peak_decline of 0.44 is a reporting-artifact call, and it is meant to be.** The
spec defines regimes on the **reported** series and states explicitly that reporting artifacts can
change them. The `+1` block's central weekly-equivalent is 401.62 against L0 430.44 — a −6.9%
net change, of which −5.5% is the measured holiday dip and −1.2% the post-peak drift. The peak bar
is at −9.3%. So the median sits just 2.4% above the bar and 44% of the distribution falls below
it. **Without the holiday mechanism the same calculation gives P(peak_decline at +1) ≈ 0.32**
(central 425.2, z = ln(392.07/425.2)/0.1745 = −0.46). The 12-point difference is the price of
one New Year.

**It unwinds immediately.** At `+2` the holiday is gone and the deferred reports arrive, so the
central weekly-equivalent jumps to 442.92 — above the `cont` bar of 445.00 only marginally, which
is why `reacceleration` becomes the modal case call at 0.43 and `peak_decline` collapses to 0.17.
Probabilities are **point-in-time, not cumulative**, so this non-monotonicity is correct and
required: a dip at `+1` followed by catch-up at `+2` *is* the story.

**The deaths peak_decline of 0.52 / 0.40 / 0.49 / 0.50 is a statement about the reference regime,
not about catastrophe.** Branch B puts the peak bar at a flat −7.0% from L0_deaths = 257.64, i.e.
at **239.67 weekly-equivalent**. The central deaths path is 236.9 / 259.0 / 241.5 / 237.8, so it
straddles that bar at three of four horizons. In plain terms: **the model does not believe the
+18.2% deaths week represents a rising regime**; it believes ĝ_deaths = 1.0177 is a bounce off
the lowest week in six and that deaths will run roughly flat at 235–260 a week. Unconditionally,
5 of the last 13 weeks printed below 240, so a ~50% call is not an extreme one.

**What is fragile.** (i) ĝ_deaths crossed the branch cut by 0.95%; had it stayed in branch A the
deaths bars would be *relative* to a falling reference and `continued_trend` would absorb most of
the current `peak_decline` mass. (ii) `P_GRID_VALID` drives the cases `+1` split. (iii) The
`plateau` band is narrow for cases (between `cont` 446.50 and `reac` 462.72, only 3.6% wide at
`+1`), which is why cases' plateau probabilities are 0.05–0.07 throughout — an artefact of ĝ
being near 1, not a claim that plateaus are unlikely.

---

## 6. Deliverable 3.3 — Spillover

`forecasts/all/spread/2026-12-29_full.csv` — 80 rows (9 neighbours + ANY_NEIGHBOUR, 2 events,
4 horizons).

### 6.1 Mechanism

Importation hazard for neighbour *i* over the window to `+k`:

  Λ_imp(i, k) = λ_U · ξ · W_i · POSTURE_i · C_k

where **C_k is the same path's cumulative new reported DRC cases** — so the spillover layer rides
the Numbers ensemble directly, and `P(imported) = 1 − exp(−Λ)`. The linear-in-source-cases form is
not assumed: CMMID (source 14) tested exactly that proportionality on the 2014–16 West African
epidemic and found no significant deviation (scaling exponent 0.98, 95% CI 0.60–1.36).

**λ_U**, the per-source-case exportation rate, is a Gamma posterior:
`a = PRIOR_A + EARLY_DISCOUNT × UG_EVENT_DAYS + KENYA_TRANSIT_W + NIGERIA_TRANSIT_W`
= 0.5 + 0.03×9 + 0.5 + 0.5 = **1.770**;
`b = (ANCHOR_CASES − UG_EARLY_CASES) + EARLY_DISCOUNT × UG_EARLY_CASES`
= (14,001 − 1,048) + 0.03×1,048 = **12,984.44**.
Mean λ_U = **1.3632 × 10⁻⁴ per reported DRC case**, down **3.3%** from last round's 1.4104 × 10⁻⁴
purely because 435 more DRC cases accrued with **zero** neighbour events. That mechanical decay is
the same order as CMMID's historical −4.6%/week in export risk per source case, so no separate
forward decay term is added — adding both would double-count. `ξ ~ lognormal(0, 0.35)` is a
shared overdispersion factor, drawn once per path.

**Local transmission** uses the same hazard times `Q_I` (the chance an imported case seeds a
confirmed local case) and a delay-convolution matrix **A[j][k]** = the probability that a case
imported during block *j* produces a *confirmed* local case by `+k`, built from
generation interval Gamma(15.4, 9.3) + confirmation Gamma(5.0, 3.0). `A` = [[0.014, 0.166, 0.464,
0.724], [0, 0.005, 0.124, 0.420], [0, 0, 0.005, 0.124], [0, 0, 0, 0.005]]. Local transmission is
conditioned on importation on the same path, which is what enforces `local ≤ imported` pathwise.

### 6.2 Corridor weights, and how the DRC trajectory near each border enters

| neighbour | W_i (was) | POSTURE | reason |
|---|---|---|---|
| Uganda | **1.000** (1.000) | **0.97** (0.94) | reference corridor; borders **both** active blocs (Nord-Kivu and Ituri); 7 points of entry, ~4,357 pre-restriction mean daily passengers (in-repo source 5); the only neighbour with importation precedent in this outbreak (20 cases, last new case 2026-06-21) |
| South Sudan | **0.225** (0.240) | 1.08 | Ituri's northern frontier and Haut-/Bas-Uélé; **the northern bloc supplied 2 of 367 new cases in the freshest window**, so relative pressure falls again; posture held for the standing WHO "high" risk and Africa CDC's singling-out |
| Rwanda | **0.215** (0.205) | 1.05 | Nord-Kivu's frontier, Goma–Butembo–Beni axis; Nord-Kivu now **68.4%** of new cases; Epistorm ranks Rwanda near the top on relative importation risk |
| CAR | **0.108** (0.115) | 1.00 | Bas-Uélé / Nord Ubangi frontier; same northern-bloc collapse |
| Burundi | **0.070** (0.066) | 1.00 | south of the Kivus; rises with Nord-Kivu |
| Rep. of the Congo | 0.055 | 1.00 | held; distant from both active blocs |
| Tanzania | 0.040 | 1.00 | held; Epistorm air-hub ranking. Nord-Kivu does **not** border Tanzania — Sud-Kivu does, and Sud-Kivu has 3 cumulative cases |
| Zambia | 0.028 | 1.00 | held |
| Angola | 0.022 | 1.00 | held |

**How the DRC trajectory (3.1, 3.2) enters each neighbour's number.** Two channels, both explicit:
(i) **level** — the hazard is proportional to that path's cumulative new reported DRC cases, whose
median over the four blocks is **522 / 972 / 1,395 / 1,816**; (ii) **geography** — `W_i` is
re-derived each round from the bloc composition that the Numbers model itself uses (§3.5), so a
forecast in which Nord-Kivu grows and Ituri shrinks is a forecast in which Rwanda's and Burundi's
weights rise and South Sudan's and CAR's fall. The coupling is visible in the regime-conditional
table at the end of §9.5: Uganda's P(imported by `+4`) is **0.157** on `peak_decline` paths,
**0.185** on `continued_trend`, **0.200** on `plateau` and **0.225** on `reacceleration`.

**The countervailing measurement, now three updates old.** ECDC reports **69 of 178 health zones
affected** on 2026-11-26, 2026-12-17 **and** 2026-12-23. The outbreak's geographic extent has not
expanded in a month even as its internal composition shifted hard. That is a genuine containment
signal at the frontier, and it is why no weight moves more than 6% and why `ANY_NEIGHBOUR` comes
out essentially flat (0.113 / 0.194 / 0.258 / 0.312 against last round's 0.121 / 0.199 / 0.266 /
0.323) despite a larger cumulative case exposure.

### 6.3 Local transmission

`Q_I` (held): Uganda 0.22, South Sudan 0.55, CAR 0.55, Rep. of the Congo 0.47, Burundi 0.45,
Zambia 0.36, Tanzania 0.34, Angola 0.38, Rwanda 0.26. Uganda and Rwanda are low because both have
demonstrated capacity to contain an imported case (Uganda's own outbreak was declared over on
2026-08-27 after 20 cases; Kenya, a non-neighbour, contained 9 cases and was declared Ebola-free
on 2026-12-23 — a second, fresh data point that importation into a prepared system need not
become an outbreak). South Sudan and CAR are high because of weaker surveillance and health
systems in the border regions.

The published local-transmission numbers are therefore very small: **ANY_NEIGHBOUR local
transmission 0.000 / 0.001 / 0.003 / 0.006**. Importation must happen first, and then the
generation-plus-confirmation delay (mean 20.4 d) has to fit inside the window — which is why
`A[0][0]` is only 0.014.

### 6.4 Published probabilities, ANY_NEIGHBOUR and the bounds

| neighbour | imported +1 / +2 / +3 / +4 | local +1 / +2 / +3 / +4 |
|---|---|---|
| Uganda | 0.064 / 0.115 / 0.157 / **0.195** | 0.000 / 0.001 / 0.002 / 0.005 |
| South Sudan | 0.018 / 0.032 / 0.045 / 0.057 | 0.000 / 0.000 / 0.001 / 0.001 |
| Rwanda | 0.016 / 0.029 / 0.041 / 0.052 | 0.000 / 0.000 / 0.000 / 0.000 |
| CAR | 0.008 / 0.015 / 0.021 / 0.028 | 0.000 / 0.000 / 0.000 / 0.000 |
| Burundi | 0.005 / 0.010 / 0.014 / 0.018 | 0.000 / 0.000 / 0.000 / 0.000 |
| Rep. of the Congo | 0.003 / 0.007 / 0.010 / 0.013 | 0.000 × 4 |
| Tanzania | 0.003 / 0.005 / 0.007 / 0.010 | 0.000 × 4 |
| Zambia | 0.002 / 0.004 / 0.005 / 0.007 | 0.000 × 4 |
| Angola | 0.002 / 0.003 / 0.004 / 0.006 | 0.000 × 4 |
| **ANY_NEIGHBOUR** | **0.113 / 0.194 / 0.258 / 0.312** | **0.000 / 0.001 / 0.003 / 0.006** |

**Dependence assumption for ANY_NEIGHBOUR, stated and justified.** Neighbour events are **not**
independent: they share (a) the same DRC trajectory C_k (the same simulated path), and (b) a
shared overdispersion factor ξ ~ lognormal(0, 0.35) representing round-level uncertainty in the
exportation rate itself (border posture, travel volume, surveillance sensitivity). Conditional on
(C_k, λ_U, ξ) the nine neighbours are independent. This is a **positive-dependence** structure, so
`ANY` sits strictly below the independence/sum bound. The published values satisfy the required
bounds at every horizon:

| event | horizon | max_i p_i | published ANY | Σ_i p_i |
|---|---|---|---|---|
| imported | +1 | 0.064 | **0.113** | 0.121 |
| imported | +2 | 0.115 | **0.194** | 0.220 |
| imported | +3 | 0.157 | **0.258** | 0.304 |
| imported | +4 | 0.195 | **0.312** | 0.386 |
| local | +1 | 0.000 | **0.000** | 0.000 |
| local | +2 | 0.001 | **0.001** | 0.001 |
| local | +3 | 0.002 | **0.003** | 0.003 |
| local | +4 | 0.005 | **0.006** | 0.006 |

The `imported` ANY sits well inside its bounds at every horizon (0.113 against [0.064, 0.121];
0.312 against [0.195, 0.386]) — the gap below the sum is exactly the positive dependence induced
by the shared path and the shared ξ. On `local_transmission` the probabilities are so small that
the bounds are nearly tight at three decimals; the generator's raw ensemble value at `+4` was
0.008, **above** the Σ bound of 0.006, and the clip `min(max(raw, max_i), Σ_i)` pulled it back to
0.006, which is what the published file carries. (That the raw value could exceed the sum is a
rounding artefact: the nine neighbour probabilities are rounded to three decimals *before* the
bound is formed, and seven of the nine round to 0.000.)

All 80 rows are non-decreasing in k and `local ≤ imported` everywhere.

### 6.5 Drivers I could not assess

* **Current cross-border passenger volumes.** The only in-repo measurement is pre-restriction and
  Uganda-only (source 5); nothing published this round updates it for any neighbour.
* **Which entry measures are actually in force at each border today.** ECDC 2026-12-23 describes
  only exit screening in affected countries. Uganda's November entry-screening statement is now
  seven weeks old; Kenya's 2026-12-23 call to lift remaining restrictions points toward relaxation
  but is not a measurement. This is the whole content of the `POSTURE` decay, and it is a judgment.
* **Health-zone-level proximity of active transmission to each specific border crossing.** ECDC
  publishes affected-health-zone *counts*, not names or coordinates, so "Nord-Kivu is growing"
  cannot be resolved to "Bunagana is at risk".
* **Sub-national surveillance sensitivity in the neighbours**, which is what `Q_I` encodes; no
  neighbour has published a testing or alert-investigation denominator this round (South Sudan's
  "23 alerts investigated" figure is from July).
* **Informal and unofficial border crossings**, which the published literature says are numerous
  and porous on the Uganda–DRC frontier but which no source quantifies.

---

## 7. Deliverable 3.4 — Underreporting (present-state nowcast, keyed to 2026-12-25)

`forecasts/all/underreporting/2026-12-29_full.csv` — 6 rows, no horizon columns.

### 7.1 The quantity

The share of **true** cases (by symptom onset) and deaths (by date of death) **up to the anchor**
that is **never** reported as confirmed. Reports still pending are **not** underreporting — they
belong to §8. `reporting_rate` = ever-reported ÷ true.

### 7.2 Signals triangulated

| signal | reading | direction |
|---|---|---|
| **Contact follow-up** (ECDC): 85.1% (11-26) → 74.4% (12-17) → **78.6% (12-23)** | recovered 4.2 pp of the 10.7 pp lost, i.e. **39% of the fall**, in six days | ascertainment **up** |
| **Confirmation yield** (in-repo): 0.0672 → 0.0527 → **0.0690** per isolation-day | +30.9% this week | **up** |
| **Isolation census** (in-repo): 1,041.9 → 1,105.3 → **900.4** | −18.5%: fewer pending, more confirmed | **up** |
| **Confirmations** (in-repo): 490 → 408 → **435** | +6.6% | **up** |
| **Resolutions / recoveries** (in-repo): 436/150 → 325/100 → **396/130** | pipeline moving again | **up** |
| **Death share of resolutions**: 0.656 → 0.692 → **0.672** | eased from a series high | deaths ~flat |
| **Observed-vs-expected CFR**: reported cumulative CFR 0.50468 against a BDBV band of ≈0.30–0.50 | reported CFR at/above the top of the band ⇒ **cases under-ascertained relative to deaths** | the central structural signal |
| **Community-death share** (Africa CDC 2026-11-15): **>65%** of deaths in the community; CDC CFA 67% at 2026-09-10 | unchanged | caps `R_DEATHS_MED` |
| **Cases outside contact lists** (Africa CDC): **>80%** | unchanged | caps `R_CASES_MED` |
| **External estimates** (carried): Epiforecasts **3.0–10.2×**; Imperial **1.2–2.4×**; Epistorm **1.16× (0.4–2.7)**; Africa CDC Aug **2.5–3.3×** | unchanged | sets the dispersion |

**Could not assess:** suspected cases never tested (the national suspected-case series froze at
2026-08-04); testing capacity or turnaround; sub-national ascertainment heterogeneity (ECDC
publishes provincial *counts*, not denominators); care-seeking and access barriers quantitatively
(security and access are described qualitatively — "instability one of the greatest obstacles to
the Ebola response" — but never measured); and the deaths side has **no new metric at all** this
round, which is exactly why `R_DEATHS_MED` is held.

### 7.3 One distribution, three monotone transforms

A single logit-normal reporting-rate distribution is drawn, with **antithetic pairs** so that the
empirical distribution is exactly symmetric on the logit scale and the published medians are
exactly `R_CASES_MED` and `R_DEATHS_MED` with no Monte-Carlo error:

* `R_CASES_MED` 0.560 → **0.570**; `R_LOGIT_SD` **0.720** (held);
* `R_DEATHS_MED` **0.742** (held); `DELTA_M = logit(0.742) − logit(0.570)`,
  `DELTA_SD` **0.310** (held);
* 400,000 antithetic draws.

**How big a move is justified.** The quantity is **cumulative to the anchor**: **44.2%** of the
reported cumulative count accrued before 1 September (6,186 of 14,001) and **74.8%** before
1 November (10,467), so one week of
improvement can only move the cumulative rate a little. 0.560 → 0.570 is a factor of
**1.79 → 1.75**, a **1.8%** move — the right order for a 5.6% relative recovery in one indicator
over a period covering ~3% of the cumulative count. It deliberately recovers **less** than last
round's 0.575 → 0.560 gave away, because the November level of contact follow-up (85.1%) has not
been regained.

**Published rows:**

| metric | quantity | lo90 | median | hi90 |
|---|---|---|---|---|
| cases | reporting_rate | 0.289 | **0.570** | 0.812 |
| cases | underreporting_rate | 0.188 | **0.430** | 0.711 |
| cases | underreporting_factor | 1.23 | **1.75** | 3.46 |
| deaths | reporting_rate | 0.443 | **0.742** | 0.912 |
| deaths | underreporting_rate | 0.088 | **0.258** | 0.557 |
| deaths | underreporting_factor | 1.10 | **1.35** | 2.26 |

The three quantities are **monotone transforms of the one distribution, computed from the
rounded, published `reporting_rate`**, so a reader can reproduce the other two to the last digit:
`underreporting_rate`(lo90) = 1 − `reporting_rate`(hi90) = 1 − 0.812 = 0.188 ✓;
`underreporting_factor`(lo90) = 1/`reporting_rate`(hi90) = 1/0.812 = 1.23 ✓; medians map to
medians (1 − 0.570 = 0.430 ✓, 1/0.570 = 1.754 → 1.75 ✓).

**Level check.** r_C/r_D = 0.570/0.742 = **0.76819**, so the implied **true cumulative CFR** is
0.50468 × 0.76819 = **0.38769** — inside the BDBV historical band (0.30–0.50), inside
Epiforecasts' own CFR interval (0.28–0.61), and between the 2007 Uganda
under-ascertainment-adjusted figure (0.25) and the 2012 DRC broad-definition one (0.47). It moves
+0.0094 from last round, which is what a coherent small revision should do. The published factor
interval (1.23–3.46 for cases) overlaps Imperial (1.2–2.4), Epistorm (0.4–2.7) and Africa CDC
(2.5–3.3), and reaches the bottom of Epiforecasts' 3.0–10.2.

---

## 8. Deliverable 3.5 — Late reporting (cohort week 2026-12-21 … 2026-12-27)

`forecasts/all/future_underreporting/2026-12-29_full.csv` — 18 rows.

### 8.1 The quantity and the construction

For the cohort of cases (by onset) and deaths (by date of death) occurring in the **7 days ending
2026-12-27** that will **eventually** be reported as confirmed — the recoverable delay only.
Never-reported cases belong to §7.

**Frame note.** `current_week_ending` (2026-12-27) is **two days beyond the anchor** (2026-12-25),
and this round **both** of those days are rows whose confirmed counts could not be extracted. The
cohort's last two days are therefore projected from the metric's own trend (cohort day weights
from ĝ: cases −0.048%/day, deaths +0.251%/day; mean cohort age 3.00 d for both metrics). This is
reason (iii) for keeping `SHARED_LOGSD` above its two-rounds-ago value.

**Delay mixtures.**

Cases (`CASE_MIX`), onset → confirmed-in-sitrep:
* **0.545** live case-finding, Gamma mean **7.9** d, sd 4.6 — *speeded from 8.6*;
* **0.330** detection at or after death, mean 12.6 d, sd 5.5 (held);
* **0.125** retrospective case-finding / reconciliation, mean 45 d, sd 30 (held).
Mixture mean **14.09 d**; 50% reached at day **9.6**, 90% at day **25.2**.

Deaths (`DEATH_MIX`), death → confirmed-in-sitrep:
* **0.315** death in care of an already-confirmed case, mean 2.0 d, sd 1.3 — *restored from 0.305*;
* **0.630** community death needing post-mortem confirmation, mean 5.8 d, sd 3.4 — *from 0.640*;
* **0.055** retrospective reconciliation, mean 35 d, sd 25 (held).
Mixture mean **6.21 d**; 50% at day **3.9**, 90% at day **10.9**.

**Why the case live arm is speeded 8.6 → 7.9 d.** All three in-repo pipeline signals reversed and
now point the same way: the isolation census fell 1,105.3 → 900.4 and implied residence time
7 × 900.4/435 = **14.5 d** (from 19.0); the yield rose 0.0527 → 0.0690 (+30.9%); confirmations rose
408 → 435. The arm moves **8.1%**, far less than the 24% the residence time moved, because
residence time conflates delay with ascertainment and because one week of a series that has
sawtoothed all month should not move a delay distribution by a quarter. 7.9 d sits **between** the
7.8 of two rounds ago and the 8.6 of last round — the honest position when a signal has flipped
twice in three weeks.

**Scenario machinery.** 60,000 scenarios. Per scenario: a shared speed factor
`exp(N(0, SHARED_LOGSD))` with `SHARED_LOGSD` **0.26 → 0.24**; per-component jitter
`COMP_LOGSD = 0.12`; Dirichlet weights with `DIR_CONC = 50`; a **holiday arrival lag**
`hl ~ N(1.5, 1.3)` (cases) / `N(1.0, 1.0)` (deaths) truncated to [0, 5], applied as
`lags = [hl, 0.30·hl, 0, 0]`. The lag shifts the *evaluation time* of the survival function
(`still_unreported` at `+k` is read at `7k − lag_k` days), so every scenario-level identity stays
**exact** — it is one monotone survival curve read at four increasing times. The validator reports
a maximum identity error of **1.18 × 10⁻¹⁶** over the sampled scenarios.

**Why the lag is trimmed.** Last round the `+1` reporting week contained Christmas *and* the `+2`
week contained New Year. This round the cohort's reports arrive during 2026-12-28 … 2027-01-03
(one holiday, New Year's Day) and 2027-01-04 … 01-10 (none). Hence 1.8 → 1.5 and 1.2 → 1.0, decay
0.35 → 0.30.

### 8.2 Published medians

| metric | unreported_this_week (h0) | late +1 | late +2 | late +3 | late +4 | still +1 | still +2 | still +3 | still +4 |
|---|---|---|---|---|---|---|---|---|---|
| cases | **0.906** | 0.315 | 0.344 | 0.105 | 0.031 | **0.587** | 0.219 | 0.112 | **0.078** |
| deaths | **0.639** | 0.451 | 0.124 | 0.017 | 0.007 | **0.175** | 0.049 | 0.030 | **0.022** |

**Reading.** 90.6% of the cohort's eventually-reported **cases** had not yet been reported by
2026-12-27 — unsurprising, since the cohort's mean age at that date is 3.0 days against a case
delay whose median is 9.6 days. A further 31.5% arrives in the week ending 2027-01-03 and 34.4% in
the week ending 01-10; **7.8% is still outstanding four weeks out**, carried by the 12.5%
retrospective arm. For **deaths** the picture is much faster: 63.9% outstanding at the cohort week's
end, 45.1% arriving in the first week, and only **2.2%** still outstanding at `+4`.

**The identities hold on every scenario and approximately on the medians**, as specified:
cases 0.315 + 0.344 + 0.105 + 0.031 + 0.078 = **0.873** against `unreported_this_week` 0.906
(gap 0.033); deaths 0.451 + 0.124 + 0.017 + 0.007 + 0.022 = **0.621** against 0.639 (gap 0.018).
The gaps are the expected medians-of-sums vs sums-of-medians discrepancy and are small. At **every
one of the 19 quantile levels**, `still_unreported` is non-increasing in k and ≤
`unreported_this_week` (validator: all 8 checks pass).

### 8.3 Signals that could not be assessed

* **No line-list or onset-date data exist anywhere in the repo or in any published source for this
  outbreak.** The entire delay distribution is reconstructed from aggregate pipeline proxies
  (isolation census, yield, resolutions) plus the literature's mixture shape. This is the single
  largest unquantified uncertainty in this deliverable and is the reason `SHARED_LOGSD` is as
  large as 0.24.
* **Laboratory turnaround and testing capacity**: never published for this outbreak.
* **Whether the two unparsed days (12-26, 12-27) will be back-filled at all**, and if so whether as
  separate days or folded into a later cumulative jump. A fold-in would show up as a backlog spike
  in §3.1's reporting-shock mixture rather than here.
* **Whether the retrospective arm is a true tail or a series of discrete reconciliation events.**
  The only observed event of that kind (+314 Ituri deaths on 2026-10-31) was discrete, which is why
  `P_DEATH_REVISION` exists in §4 *as well as* the 5.5% retrospective arm here.
* **Metric differences beyond the mixture**: deaths are faster because 31.5% are in-care deaths of
  already-confirmed cases that need no new confirmation step; cases are slower because the live arm
  requires an alert, a sample and a sitrep entry. That difference is modelled, not measured.

---

## 9. Cross-deliverable coherence

### 9.1 Numbers ↔ turning points

The regime probabilities are **not** a separate model. The same 120,000 paths that produce the
Numbers quantiles are each classified into one of four regimes and the path weights summed; no
classification uses the median. The validator re-derives **all 32 boundary probabilities from the
published Numbers quantiles alone**, by linear interpolation of the empirical CDF, and the
**largest discrepancy over all 32 is 0.0086** — the residual is interpolation error on a 19-point
grid, not a modelling difference.

The qualitative link runs both ways and is visible in the published files:

* The Numbers `+1` case median (522) sits **2.6% above** the `peak_decline` bar expressed as a new
  count (509.0), which is exactly why `peak_decline` is 0.44 at `+1` and only 0.17 at `+2`.
* The Numbers `+2` case median (443) sits **just below** the `cont` bar (445.0) and below `reac`
  (462.7), which is why `+2` splits 0.33 / 0.43 between `continued_trend` and `reacceleration`.
* The Numbers deaths medians (302 / 259 / 242 / 238) straddle the flat branch-B peak bar of 305.8 /
  239.7 / 239.7 / 239.7, which is why deaths `peak_decline` is ~0.5 at `+1`, `+3` and `+4` and
  0.40 at `+2` (the one horizon where the holiday catch-up lifts the median to 259).

### 9.2 Numbers ↔ underreporting

**The Numbers forecast *reported* counts.** Ascertainment enters only through *changes* in
reporting over the window, and §4.5 states the assumption explicitly: **stable ascertainment**,
with the week's improvement treated as noise within `P_REPORT_SHOCK` rather than as a trend.

**The reported death-to-case relationship is kept consistent with the different ascertainment of
the two metrics.** r_C = 0.570 and r_D = 0.742, so r_C/r_D = 0.76819:

| | reported D/C of the medians | × r_C/r_D ⇒ implied TRUE CFR |
|---|---|---|
| anchor (cumulative) | 7,066/14,001 = 0.50468 | **0.38769** |
| +1 | 302/522 = 0.5785 | 0.4444 |
| +2 | 259/443 = 0.5847 | 0.4491 |
| +3 | 242/415 = 0.5831 | 0.4480 |
| +4 | 238/411 = 0.5791 | 0.4448 |

Cumulative reported CFR drifts 0.50468 → **0.51388** by `+4`, which is the arithmetic consequence
of forecasting a flow D/C of ~0.58 onto a stock at 0.505.

**The one real tension, stated.** The implied **flow** true CFR at the anchor is
(L0_deaths/r_D)/(L0_cases/r_C) = (257.64/0.742)/(430.44/0.570) = 347/755 = **0.4598** — at the top
of the BDBV historical band (0.30–0.50), though inside Epiforecasts' 0.28–0.61. Computed instead on
the 12-week ratio-of-sums D/C of 0.53715 it is **0.4126**, comfortably inside. The gap is the same
fact §3.3 is about: the *recent* reported D/C is high. Two readings are compatible with the
evidence and this set does not choose between them — (a) the composition shift toward Nord-Kivu has
genuinely raised the flow CFR, or (b) case ascertainment has fallen *more recently* than the
cumulative `R_CASES_MED` of 0.570 reflects. Reading (b) would mean the true flow CFR is lower and
the current case reporting rate is below 0.570 — which is precisely why `R_LOGIT_SD` is **not**
narrowed, and why the published `underreporting_factor` interval reaches 3.46.

### 9.3 Late reporting ↔ underreporting

The two **partition** the missing reports: §7 covers reports that never arrive, §8 the delay among
reports that do. The implied share of the cohort's **true** cases/deaths reported by `+k` is
`reporting_rate × (1 − still_unreported_+k)` (assuming the cohort's ascertainment matches §7's
cumulative rate):

| metric | +1 | +2 | +3 | +4 | ceiling (= r) | never reported |
|---|---|---|---|---|---|---|
| cases | **0.236** | 0.445 | 0.506 | **0.526** | 0.570 | 0.430 |
| deaths | **0.612** | 0.706 | 0.720 | **0.725** | 0.742 | 0.258 |

**Is this plausible?** Yes, and it is the right shape. For cases: by four weeks after the cohort
week, 52.6% of the week's true cases have been reported as confirmed, 4.4 points short of the
0.570 ceiling (the retrospective arm is still arriving), and 43.0% will never be reported. For
deaths: 61.2% reported within one week — which is what a 63% community-death share with a 5.8-day
post-mortem confirmation delay should give — rising to 72.5% at `+4` against a 74.2% ceiling. The
cases-vs-deaths ordering is preserved at every horizon, as it must be, since deaths are both better
ascertained *and* faster.

**The caveat is stated rather than buried:** the cohort's ascertainment need not equal the
cumulative rate. If recent-week case ascertainment is below 0.570 (reading (b) in §9.2), every
figure in the cases row is proportionally lower.

### 9.4 Late reporting ↔ numbers

Late reports arriving **within** the horizon intervals are part of the reported counts in 3.1, and
the two deliverables are kept consistent in three specific ways:

1. **The backlog arrival assumption is shared.** §4's `HOL_MU1 = −0.057` with `HOL_BORROW = 0.75`
   defers 0.75 × 552.0 × 0.05541 = **22.9 cases** and 0.75 × 320.0 × 0.05541 = **13.3 deaths** out
   of the `+1` block into `+2`. §8's holiday arrival lag shifts this cohort's survival curve by
   ~1.5 days (cases) / 1.0 day (deaths) across the same calendar weeks. These are the **same
   physical event seen from two sides** — a sitrep pipeline that runs slower over New Year — and
   they are of the same order: a 1.5-day shift on a curve whose `+1` arrival fraction is 0.315
   moves a similar fraction of the cohort as the 5.5% block deferral.
2. **The recent dip is read in light of §8, not as epidemiology.** The 2026-12-26/27 shortfall
   (106 against 128.35 expected) is modelled as *deferral*, not as fewer cases: 75% of it comes
   back in `+2`. That is why the `+2` central weekly-equivalent (442.92) is **above** the
   pre-holiday path (419.99) rather than below it, and why `reacceleration` is the modal case call
   at `+2`.
3. **No double-counting.** §8's fractions are of the *cohort by onset date*; §4's displacement is
   of the *reported block count*. They are different denominators over overlapping weeks, and
   neither feeds the other numerically — they are required only to tell the same story, which they
   do: slower reporting over the turn of the year, recovered within two weeks.

### 9.5 Spillover ↔ the rest

**Same anchor, same hotspot read, same ensemble.** The spillover layer draws its exposure from the
Numbers paths directly: the median cumulative new DRC cases over the four blocks is
**522 / 972 / 1,395 / 1,816**, which equals the Numbers CSV's median cumulative minus the anchor to
the unit (14,523 − 14,001 = 522; 14,973 − 14,001 = 972; 15,396 − 14,001 = 1,395; 15,817 − 14,001 =
1,816). The corridor weights `W_i` are re-derived from the **same** provincial composition that
feeds the Numbers bloc model (§3.5), so the geography of the forecast and the geography of the
spillover risk cannot diverge.

**How the DRC trajectory near each border enters each neighbour's probability.** Nord-Kivu
(+7.1%/week, now 68.4% of new cases) borders **Uganda and Rwanda**; Ituri (−9.2%/week) borders
**Uganda** and, to its north, **South Sudan**; Haut-/Bas-Uélé (−20.8%/week, 2 of 367 new cases)
face **South Sudan and CAR**. Hence Rwanda and Burundi up, South Sudan and CAR down, Uganda held at
the reference because it borders both active blocs. The turning-point regimes feed through the
shared paths:

| cases regime at +4 | share | median 4-week cumulative new DRC cases | Uganda P(imported by +4 \| regime) |
|---|---|---|---|
| continued_trend | 0.400 | 1,720 | 0.185 |
| plateau | 0.047 | 1,884 | 0.200 |
| peak_decline | 0.183 | 1,461 | **0.157** |
| reacceleration | 0.370 | 2,125 | **0.225** |
| **all paths** | 1.000 | **1,816** | **0.195** |

A `reacceleration` path carries **43% more** of a Uganda importation hazard than a `peak_decline`
path, which is the coupling working as intended.

**Consistency with underreporting.** The hazard is proportional to **reported** DRC cases, and
λ_U was estimated against **reported** cases too, so the under-ascertainment of §7 cancels to first
order in the product λ_U × C_k. It does **not** cancel if ascertainment changed between the
estimation window (Uganda's May–July events, DRC at ~1,048 reported cases) and now. That residual
is one of the things `ξ ~ lognormal(0, 0.35)` is there to absorb, and it is a stated limitation
rather than a corrected quantity.

---

## 10. Self-check

**Paths written**

* `forecasts/all/numbers/2026-12-29_full.csv` — **16** rows
* `forecasts/all/turning_points/2026-12-29_full.csv` — **40** rows
* `forecasts/all/spread/2026-12-29_full.csv` — **80** rows
* `forecasts/all/underreporting/2026-12-29_full.csv` — **6** rows
* `forecasts/all/future_underreporting/2026-12-29_full.csv` — **18** rows

**Checks (all run by `reasoning/code/all_forecast_validate_2026-12-29.py`; result: ALL CHECKS
PASS)**

1. **Headers** match the specification exactly in all five files.
2. **Interval ordering** `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` holds in every row of
   Numbers, Underreporting and Late reporting.
3. **Numbers**: 16 rows; `country` = DRC; metrics × types × horizons complete; all values
   non-negative integers; `+1` cumulative = anchor + `+1` new **at all 19 quantile levels**;
   cumulative ≥ anchor and non-decreasing across horizons at every level.
4. **Turning points**: 40 rows; `continued_trend + any_substantial_change = 1` and
   `any = plateau + peak_decline + reacceleration` at all 8 metric × horizon cells; probabilities
   in [0, 1] to exactly 2 dp; regimes computed on **new** counts, each metric from its own series;
   all 32 boundary probabilities re-derivable from the published Numbers quantiles (largest gap
   **0.0086**); non-monotonicity across horizons present and intended.
5. **Spillover**: 80 rows; non-decreasing in k for all 20 series; `local ≤ imported` everywhere;
   `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` at all 8 event × horizon cells; 3 dp everywhere.
6. **Underreporting**: 6 rows; `underreporting_rate` = 1 − `reporting_rate` with bounds swapped;
   `underreporting_factor` = 1/`reporting_rate` with bounds swapped; medians map to medians; rates
   3 dp, factor 2 dp.
7. **Late reporting**: 18 rows; identities exact on every scenario (max abs error
   **1.18 × 10⁻¹⁶**); `still_unreported` non-increasing in k at all 19 quantile levels for both
   metrics and ≤ `unreported_this_week`; fractions in [0, 1] to 3 dp; `horizon_week_ending` =
   `horizon_date` at every `+k`.
8. **Shared frame**: `forecast_date` (2026-12-29), `anchor_date` (2026-12-25), `days_from_anchor`
   (9/16/23/30) and `horizon_date` (2027-01-03/10/17/24) are byte-identical across Numbers,
   Turning points and Spillover; `forecast_date`/`anchor_date` identical in Underreporting and Late
   reporting; `current_week_ending` = 2026-12-27.
9. **Every Step-4 relationship** holds or is explained in §9, with its arithmetic.
10. **Traceability**: every published value is produced by
    `reasoning/code/all_forecast_full_2026-12-29.py` from named constants, each with its evidence
    in the comment above it; the central arithmetic and all sweeps are reproduced independently in
    `all_forecast_trace_2026-12-29.py`; the prior-round scoring in
    `all_forecast_score_2026-12-29.py`; the data reads in `all_forecast_evidence_2026-12-29.py` and
    `all_forecast_diag_2026-12-29.py`.
11. **Data discipline**: every current-outbreak national count traces to
    `data/processed/DRC_numerical_data_daily.csv` (+ its metadata JSON for the grid-provisional
    provenance) and Uganda's to `data/processed/uganda/`; the single web-sourced current-outbreak
    input (the ECDC provincial decomposition, source 9) reconciles to the in-repo 2026-12-21 row to
    the unit on both metrics; every web input carries a URL and an access date in §1.2; no
    disagreement with the series was found.
12. **Safety boundary**: all sources used are population-level surveillance, risk-assessment,
    forecasting-method, scenario-analysis or historical-analogue material. No laboratory, sample
    handling, diagnostic, clinical, dosing, regimen or other protocol-like content was sought,
    opened, stored, summarised or used, and none enters any number in this set.
