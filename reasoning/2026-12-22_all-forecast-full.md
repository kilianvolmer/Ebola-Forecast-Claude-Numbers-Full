# 2026 Bundibugyo virus disease outbreak — DR Congo — complete forecast set

**forecast_date 2026-12-22 · information cutoff 2026-12-22T00:58Z · anchor 2026-12-18
(cases 13,566 / deaths 6,800)**

Five deliverables, one shared frame, one pass:

| deliverable | file | rows |
|---|---|---|
| 3.1 Numbers | `forecasts/all/numbers/2026-12-22_full.csv` | 16 |
| 3.2 Turning points | `forecasts/all/turning_points/2026-12-22_full.csv` | 40 |
| 3.3 Spillover | `forecasts/all/spread/2026-12-22_full.csv` | 80 |
| 3.4 Underreporting | `forecasts/all/underreporting/2026-12-22_full.csv` | 6 |
| 3.5 Late reporting | `forecasts/all/future_underreporting/2026-12-22_full.csv` | 18 |

---

## 0. Headline

**One week printed a steep fall in both metrics, and almost nothing else agrees with it.**
On the model's weekly grid (weeks ending on the anchor's weekday, **Friday**) the last five
weekly levels are **446 · 492 · 414 · 490 · 408** for confirmed cases and
**243 · 250 · 264 · 286 · 225** for confirmed deaths. The anchor week fell **−16.7%** on cases
and **−21.3%** on deaths, the largest paired weekly fall of the outbreak — but the 14-day mean
(449) and the 28-day mean (451) are both flat, the week before it rose **+18.4%**, and the
three-week provincial increment published by ECDC shows the national series essentially flat
(**+0.49%/week**) over 2026-11-17 … 12-15. The seven growth estimators now read
**ĝ_cases = 0.96167 (−3.83%/week, 0 of 7 above 1, Rt proxy 0.9176)** and
**ĝ_deaths = 0.96922 (−3.08%/week, 3 of 7 above 1, Rt proxy 0.9335)** — the first round in which
**both metrics sit in the DECLINE bin** and the first in which **both take turning-point
branch A**.

**The anchor is a Friday**, so `days_from_anchor` is **9/16/23/30**, the `+1` block is a
**NINE-day** block (2026-12-19 … 12-27) carrying metric-specific exposures of **1.29186 weeks
for cases** and **1.27182 for deaths**, and `current_week_ending` (2026-12-20) is **two days
beyond the anchor**. **The `+1` block contains Christmas and the `+2` block contains New Year** —
the first time this calendar question has been live in this series, and the round's one new
mechanism.

**Last round's `+1`, scored on 6 of its 8 days with a day-of-week rescale**: cases 356 observed
→ full-block equivalent **477.1** against a published median of 511, log error **−0.0686**,
z **−0.43**; deaths 202 observed → **265.3** against 286, log error **−0.0751**, z **−0.33**.
Both over-predicted, for the first time since 2026-11-03 and the first time last round's raised
deaths machinery was tested. **Realised regimes under that round's own rules: cases
`continued_trend`** (its modal call at 0.33, **rank 1 of 4 for a third consecutive round**) and
**deaths `peak_decline`** (its modal call at 0.47, rank 1 of 4) — **the first round of the
series in which the published modal regime was correct for both metrics.**

**The central path is a case curve that does not continue falling: a weekly-equivalent 417
reported confirmed cases in the `+1` holiday block, 433 in the New Year week as deferred reports
arrive, then 427 and 422 a week; deaths roughly flat at a weekly-equivalent 229 · 234 · 229 ·
226.** That takes cumulative cases to
**15,410** and cumulative deaths to **7,800** by 2027-01-17 (90% intervals 14,902–16,151 and
7,440–8,353).

**Eight things changed this round, and each one is a named parameter:**

1. **A new mechanism — holiday reporting displacement (§3.8).** `HOL_MU1 = −0.025`
   (sd 0.058), `HOL_MU2 = −0.008` (sd 0.038), `HOL_BORROW = 0.75`, count-conserving and shared
   between cases and deaths. It is deliberately small and two-sided, because the **in-repo
   natural experiment is weak and contradictory**: on DRC's Independence Day (2026-06-30) the
   daily confirmed count was **1.73×** its ±7-day mean; on Parents' Day (2026-08-01) it was
   **0.905×**.
2. **The provincial composition was refreshed, and it has flipped (§3.5).** ECDC 2026-12-17
   gives the split at 2026-12-15; on the 21-day increment **Nord-Kivu now supplies 58.4% of new
   cases and Ituri 37.0%**, where a month ago it was 49.5% / 44.3%. `W_BLOC` 0.05 → **0.10**
   because the input is three days stale instead of twenty.
3. **`LEVEL_LOGSD` 0.075 → 0.095 (§4.1).** The four blend estimators now span **20.1%**
   (408–490, against 4.2% last round) and the seven weekly grids span **18.0%** (388–458,
   against 8.4%).
4. **`DC_PHI` 0.55 → 0.48, `DC_TARGET` held at 0.535 (§3.3).** The ratio has come more than
   half-way back on its own (DC_NOW 0.59066 → **0.56103**), the AR(1) slope weakened
   (+0.1807 → **+0.1390**), the single realised transition persisted **37%** against 65%, and
   last round's death median over-predicted. The refreshed composition now **supports** the
   target (composition-implied D/C 0.5118 → **0.5289**).
5. **`P_REPORT_SHOCK` 0.12 → 0.14 (§3.1, §4.1).** The **2026-12-19 row carries no confirmed
   counts at all** — the sitrep exists, the extraction failed — and that day is the first day
   of the `+1` block.
6. **Underreporting: `R_CASES_MED` 0.575 → 0.560 (§7).** Contact follow-up **measured** down
   from 85.1% (ECDC 2026-11-26) to **74.4%** (ECDC 2026-12-17), and the in-repo confirmation
   yield fell **21.6%** while the isolation census rose.
7. **Late reporting: the case live arm is slowed 7.8 → 8.6 d, `SHARED_LOGSD` 0.22 → 0.26, and a
   new holiday arrival lag (§8).** All three in-repo pipeline signals reversed and now say
   **slower**; two of the cohort's seven days are beyond the anchor.
8. **Spillover corridor weights re-derived on the refreshed composition (§6).** Rwanda
   0.195 → 0.205, Burundi 0.062 → 0.066, South Sudan 0.255 → 0.240, CAR 0.120 → 0.115; Uganda
   posture 0.90 → 0.94.

**The single largest named risk this round is the level, and it is two-sided but wide.** The
blended `L0_cases` of 430.07 sits 5.4% above the trailing week (408) and 4.6% below the 28-day
mean (451); re-running the whole level read on the other six weekly grids moves the `+1` central
path from **−3.4% to +6.8%** (§4.6). That is why `LEVEL_LOGSD` was raised rather than the width
target, which the calibration record says is already generous.

---

## 1. Sources

### 1.1 Outbreak data — in-repo (EVERY current-outbreak count traces to these files)

| # | file | what is taken from it |
|---|---|---|
| 1 | `data/processed/DRC_numerical_data_daily.csv` | the **only** source of DRC national confirmed case and death counts. 211 rows, 2026-05-14 … **2026-12-19**. Anchor row 2026-12-18: cases **13,566**, deaths **6,800**, recovered **3,815**, suspects in isolation **1,036**. The 2026-12-19 row carries recovered **3,849** and isolation **909** but **blank** confirmed case and death cells. Every weekly level, growth estimator, ratio and threshold below is computed from this file. |
| 2 | `data/processed/DRC_numerical_data_daily_metadata.json` | provenance: the mirrored GitHub series `INRB-UMIE/BDBV2026-Data` (`insp_sitrep__national_cumulative_*__daily.csv`) ends **2026-12-18 at 13,566 / 6,800 / 3,815**, identical to the combined file. Also the record of the **2026-12-19 INSP fallback** (sitrep N219, `https://insp.cd/sitrep-n219-mve-bdbv-19-12-2026/`), whose confirmed-count extraction produced "71" and "43" — values that cannot be cumulative and that are **not used as a datum anywhere** (§3.1). Publication lag **four days** against a 2026-12-22T00:58Z cutoff. |
| 3 | `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda's May–July 2026 cases in this outbreak: cumulative **20**, **9** report-days carrying a new confirmed case, last new case **2026-06-21** (DRC at **1,048** confirmed cases that day). Drives λ_U in §6.1. |
| 4 | `data/processed/uganda/numerical_data_uganda_numerical_values.csv` + metadata | Uganda dashboard, **static since 2026-07-28** (20 cumulative, 2 deaths, 15 imported / 5 local, 2,105 inbound / 1,714 outbound travellers, 5,465 screened). Corridor-volume order of magnitude only. |
| 5 | `data/processed/README_bdbv2026_mobility_data.md` | the seven DRC→Uganda points of entry and their pre-restriction passenger volumes (~4,357 mean daily); the only in-repo corridor measurement, and only for Uganda. |
| 6 | `data/processed/outdated_INSP_reports.csv` | the record of superseded sitreps; confirms no superseding event touches the last four weeks. |
| 7 | `reasoning/2026-12-15_all-forecast-full.md` | the previous round (a **prior**, scored in §2.4, not copied). Also the in-repo record of the **ECDC 2026-11-26 provincial split** (now superseded by the 2026-12-17 one, but still supplying the *back* window of the bloc growth measurement) and of the carried epidemiological parameters (onset-to-death ≈ 9.3 d; generation interval 15.4 d sd 9.3; secondary-case confirmation 5 d sd 3). |
| 8 | `forecasts/all/{numbers,turning_points,spread,underreporting,future_underreporting}/*_full.csv` | **all 21 previously published rounds**, scored against what the series has since recorded (§2.4). |

### 1.2 Web sources (accessed 2026-12-22 unless marked carried)

All are population-level surveillance, risk-assessment, forecasting-method, scenario-analysis or
historical-analogue material. **No operational biological, laboratory, clinical, diagnostic,
specimen-handling, dosing or other protocol-like content was sought, opened, stored or used**;
where a page contains such content it was not read for it and none of it enters any number below.

**NEW THIS ROUND (three sources; one of them moved four parameters):**

| # | source (URL, access date) | what is used |
|---|---|---|
| 9 | **ECDC**, *Ebola disease caused by Bundibugyo virus — multi-country*, event update **2026-12-17** (DRC data to 2026-12-15) — https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-17 (accessed 2026-12-22) | **The decisive new input of the round.** (a) The **eight-province split at 2026-12-15**: Ituri 8,647 / 4,137 (28 of 36 health zones), Nord-Kivu 3,982 / 2,273 (18 of 34), Haut-Uélé 613 / 254 (8 of 13), Tshopo 121 / 38 (7 of 23), Bas-Uélé 13 / 4, Nord Ubangi 11 / 2, Sud-Kivu 3 / 1, Sud Ubangi 2 / 1 — summing to **13,392 / 6,710**, the repo's 2026-12-15 row **exactly, for both metrics**. Drives §3.5, §3.3 and §6.2. (b) **Contact follow-up 74.4%**, against 85.1% on 2026-11-26 — drives §7. (c) **69 of 178 health zones affected, unchanged** from the 2026-11-26 update — drives §6.2. (d) Qualitative: community transmission ongoing; "gaps in epidemiological information and limited contact follow-up mean the outbreak is likely larger than reported, in cases and affected areas"; DRC data "under continuous review and harmonisation"; Uganda **20** cases (unchanged), Kenya **9**, Nigeria one case and **declared Ebola-free on 2026-12-07**; exit screening assessed at Kinshasa and Entebbe with a follow-up mission being prepared, and it "cannot fully prevent case exportation"; the effectiveness of entry screening is "not proven"; EU/EEA risk low / very low. |
| 10 | **US CDC, Forecasting and Outbreak Analytics**, *Practical Modeling Concepts for Public Health*, video 4 — https://cdc.gov/forecast-outbreak-analytics/media/pdfs/2026/06/Practical-Modeling-Concepts-for-Public-Health-Video-4.pdf (accessed 2026-12-22) | **Methods only.** Weekend and **holiday reporting-delay adjustments are possible**, but unexpected disruptions are harder to adjust for. This is the authority for modelling a calendar effect explicitly (§3.8, §8); it supplies **no magnitude**, which is why the magnitude comes from the in-repo natural experiment instead. |
| 11 | **CEPI / Gavi / Latin Times / Healio** reporting on the **Tumaini** trial, late Nov – early Dec 2026 — https://www.gavi.org/vaccineswork/can-two-new-vaccines-help-turn-tide-against-ebola-caused-bundibugyo-virus · https://www.latintimes.com/oxford-bundibugyo-ebola-vaccine-trial-congo-602094 · https://www.healio.com/news/infectious-disease/20261202/vaccine-targeting-rare-ebola-virus-joins-trial-in-drc-as-deaths-top-6k (accessed 2026-12-22) | **Population-level timing only**, for the intervention assessment in §4.5: there is **no licensed vaccine for Bundibugyo virus**; the Tumaini trial began vaccinating in **Bunia (Ituri) on 2026-10-23** with an existing Zaire-Ebola vaccine to test cross-protection, a **BDBV-specific candidate joined on 2026-11-30**, a third candidate was recommended but had not entered as of early December, the design is **ring vaccination of contacts** (and contacts of contacts), and **results are expected in early 2027**. No design, clinical or protocol detail was sought or used. |

**CARRIED (not re-fetched; recorded with their original URLs and dates in the in-repo file 7):**

| # | source | what is used |
|---|---|---|
| 12 | **ECDC**, *Overview of available modelling evidence … Bundibugyo virus*, **17 June 2026** — https://www.ecdc.europa.eu/sites/default/files/documents/modelling-evidence-bundibugyo-virus.pdf | Three under-ascertainment estimates — **Epiforecasts** 13 Jun: 2,321–8,011 infections (90% CrI) against 782 confirmed, i.e. **3.0–10.2×**, CFR 0.28–0.61, R0 1.29–3.06; **MRC GIDA / Imperial** 16 May: **1.2–2.4×**; **Epistorm** ~16 May: **1.16× (0.4–2.7)**. Also Epistorm's **relative importation risk highest for Rwanda, Tanzania and Kenya** (~54% of relative risk), used in §6.2. ECDC's caveat that "multiple epidemic trajectories remain compatible with the available surveillance data". |
| 13 | **US CDC CFA**, *Scenario assessment: 2026 Ebola disease outbreak caused by Bundibugyo virus in the DRC*, **2026-11-02** — https://www.cdc.gov/cfa-qualitative-assessments/php/data-research/eboladrc2026-scenarioassessment.html | **Africa CDC estimated in August that 30–40% of cases were detected** (2.5–3.3×); the current detected proportion is **unknown**. Scenario C (very large sustained outbreak) judged most likely; "reported cases have stabilised over recent weeks, but this may reflect reporting lags or lower reporting rather than true control"; 67% of deaths in the community at 2026-09-10; 15–20% of cases from known contacts at 2026-07-12 against a 90% target. |
| 14 | **van Zandvoort, Procter, Azam, Sherratt & Davies (CMMID / LSHTM)**, *Epidemiology and Risk Profile of Ebola Cases Outside Africa, 1976–May 2026*, **8 June 2026** — https://cmmid.github.io/topics/ebola-bvd/reports/2026-06-08-exportation-risk/exportation_risk.pdf | On the 2014–16 West African epidemic, exported-case rate showed **no significant deviation from linear scaling with source cases** (exponent 0.98, 95% CI 0.60–1.36) — direct validation of §6.1's functional form. Export risk per source case fell **4.6%/week (1.7–7.4%)** and was **73% lower after the peak**. "Transmission to non-neighbouring countries within Africa is historically rare… neighbouring countries immediately bordering the outbreak are at highest risk." |
| 15 | **Goldwasser, Hu, Bilinski, McDonald & Tibshirani**, medRxiv **2024.12.27.24319518**; **Goldwasser et al.**, arXiv **2510.16180** | ratio estimators of severity from aggregate counts carry **large and predictable bias, worst when the inputs are moving** — the reason the reported D/C is not taken as a level (§3.3). |
| 16 | **Beesley, Osthus & Del Valle**, *PLoS Comput Biol* **18(6): e1010115 (2022)** — https://pmc.ncbi.nlm.nih.gov/articles/PMC9200328 | delayed case reporting makes forecasts **underestimate** burden; where correction is infeasible, **down-weight the most recent data and run sensitivity analyses** — the justification for the level blend and the seven-grid sweep. |
| 17 | **Höhle & an der Heiden** right-truncation nowcasting; **medRxiv 2025.11.25.25340977**; **Nowcast-It** medRxiv 2025.08.19.25333998; **Akhmetzhanov et al.**, *Epidemics* (2019) | the right-truncation arithmetic of §8, its three-component mixture shape, and the standing warning that nowcasts of this family **fail when reported incidence changes abruptly**. |
| 18 | **Al Jazeera / Reuters**, Africa CDC, **2026-11-15**; **Daily Sabah / AFP**, **2026-10-30**; **WHO** DON618 / DON622; **CEPI** *Ebola Bundibugyo*; **CDC EID 32(10)** 2007 Uganda reanalysis; **Preprints.org 202606.0743v1** | **>80%** of new cases outside known contact lists and **>65%** of deaths in the community; **$1.3bn of $2.9bn** pledged released; 40+ African health ministers agreed to **keep borders open**, South Sudan singled out among ten at-risk countries; WHO risk **very high** in DRC and **high** for land neighbours, **Dungu** (Haut-Uélé, South Sudan border) named, Nord-Kivu carrying this outbreak's highest CFR; BDBV CFR band **≈30–50%**, 2007 Uganda CFR 31% → **25%** after adjusting for under-ascertainment, 2012 DRC ≈34% confirmed / ≈47% broad. |

**Data-discipline statement.** Every national current-outbreak figure in this round comes from
sources 1–2; Uganda's from 3–4. The only web-sourced current-outbreak quantity used as a model
input is the **provincial split** (source 9), and it is a decomposition of an in-repo national
total: its eight case figures sum to 13,392 and its eight death figures to 6,710, which is the
repo's 2026-12-15 row to the unit. **No disagreement with the series was found anywhere this
round.** Sources 10, 12, 14–17 are methods, published scenario analyses or historical analogues;
sources 11, 13 and 18 are qualitative response and risk context.

### 1.3 Scripts (stdlib only, no numpy; run with `python3 -I`)

| script | what it does |
|---|---|
| `reasoning/code/all_forecast_evidence_2026-12-22.py` | the evidence pass: data-quality screen, weekly series on all seven alignments, DOW profile and block exposures, level estimators + blend backtest over every daily post-peak origin, seven growth estimators per metric, D/C AR(1), isolation/yield/resolution accounting, phase-split regression, the full published `+1` calibration record including the partial score of 2026-12-15, and the realised regime of that round under its own rules. Writes `_all_forecast_evidence_2026-12-22.json`. |
| `reasoning/code/all_forecast_full_2026-12-22.py` | **the generator.** Produces all five CSVs from one 120,000-path ensemble plus the spillover and nowcast layers. Every judgment call is a named constant with its evidence in the comment above it. |
| `reasoning/code/all_forecast_validate_2026-12-22.py` | the independent validator: re-reads the five published CSVs and re-checks every structural requirement, **including re-deriving all 32 turning-point boundary probabilities from the published Numbers quantiles alone** by linear interpolation of the empirical CDF. |
| `reasoning/code/all_forecast_trace_2026-12-22.py` | the sensitivity/trace pass: reproduces the central mechanism arithmetic and runs clean one-parameter sweeps (no Monte Carlo, so each row isolates one choice), plus the cross-deliverable reconciliation arithmetic of §9. |

---

## 2. Shared frame (identical in every CSV that carries the field)

### 2.1 Dates

* `forecast_date` = **2026-12-22** (pipeline runtime contract; a Tuesday).
* Information cutoff = **2026-12-22T00:58Z**. Nothing published after it is used.
* `anchor_date` = **2026-12-18** — the latest date on or before the cutoff on which the DRC
  series reports a cumulative confirmed case or death count. **Verified directly from the
  file**: the 2026-12-19 row exists but its `national_cumulative_confirmed_cases` and
  `national_cumulative_confirmed_deaths` cells are empty, so 2026-12-18 is the anchor. It is a
  **Friday**.
* Horizons `+1..+4` = the first four Sundays strictly after `forecast_date`:
  **2026-12-27, 2027-01-03, 2027-01-10, 2027-01-17**.
* `days_from_anchor` = **9, 16, 23, 30**.
* Blocks: `+1` = 2026-12-19 … 12-27 (**9 days**), `+2` = 12-28 … 01-03, `+3` = 01-04 … 01-10,
  `+4` = 01-11 … 01-17.
* `current_week_ending` = the latest Sunday on or before `forecast_date` = **2026-12-20**, i.e.
  **two days beyond the anchor**. `horizon_week_ending` = 2026-12-27, 2027-01-03, 2027-01-10,
  2027-01-17 — the same dates as `horizon_date` at each `+k`, as required.
* **Exposure.** The `+1` block is nine days, so it is *not* 9/7 = 1.28571 weeks of reporting
  exposure: on the EWMA day-of-week profile (half-life 28 d, 112-day window) it carries
  **1.29186 weeks for cases** and **1.27182 for deaths**, because the block contains two
  Saturdays and two Sundays and those days are weak for deaths (Sat 0.928, Sun 0.975) but
  average-to-strong for cases (Sat 0.996, Sun 1.047). Blocks `+2..+4` are exactly 1.000 weeks
  for both metrics. DOW multipliers: cases Mon 0.9879, Tue 0.9900, Wed 1.0606, Thu 0.9648,
  Fri 0.9536, Sat 0.9958, Sun 1.0473; deaths Mon 1.0428, Tue 1.0042, Wed 1.0794, Thu 1.0407,
  Fri 0.9303, Sat 0.9278, Sun 0.9749.

### 2.2 Country and neighbour set

`country` / `source_countries` = **DRC** throughout. Neighbour set for 3.3 = DRC's nine land
border neighbours: **Angola, Burundi, Central African Republic, Republic of the Congo, Rwanda,
South Sudan, Tanzania, Uganda, Zambia**, plus **ANY_NEIGHBOUR**. Kenya (9 cases) and Nigeria
(1 medevac case, declared Ebola-free 2026-12-07) are **not** in the set — they do not border DRC
— but both enter §6.1 as evidence in the exportation-hazard numerator.

### 2.3 Anchors

| metric | anchor value at 2026-12-18 |
|---|---|
| cumulative confirmed **cases** | **13,566** |
| cumulative confirmed **deaths** | **6,800** |
| (context) cumulative recovered | 3,815 |
| (context) suspects in isolation | 1,036 |

Reported cumulative CFR at the anchor = 6,800 / 13,566 = **0.50125**.

### 2.4 Scoring the published record — and what changed as a result

**The 2026-12-15 round's `+1` block** was 2026-12-13 … 12-20 (eight days). The series now reaches
2026-12-18, i.e. **six of the eight days**. Rescaling the observed part up to the full block
exposure with that metric's own DOW profile:

| metric | published `+1` median | observed 12-13…12-18 | DOW-rescaled full block | log error | published sd | z | inside 90%? |
|---|---|---|---|---|---|---|---|
| cases | 511 | 356 | **477.1** | **−0.0686** | 0.1613 | **−0.43** | yes [393, 668] |
| deaths | 286 | 202 | **265.3** | **−0.0751** | 0.2296 | **−0.33** | yes [195, 415] |

**Cumulative tracking.** At 2026-12-18 the series reads **13,566 / 6,800** against that round's
2026-12-20 medians of **13,721 / 6,884** — both tracking just below the median with two days
still to run.

**Realised regimes under that round's own rules** (its `L0_cases` 450.945, `L0_deaths` 266.355,
ĝ_cases 0.99550 branch A, ĝ_deaths 1.01727 branch B):

* **cases**: full block 477.13 → weekly-equivalent **415.04**, c = ln(415.04/450.945) =
  **−0.08297**; branch A bars were peak ≤ −0.09451, cont ≤ +0.03549, reac > +0.07232 →
  **`continued_trend`**, which was that round's **modal** call at 0.33 (rank 1 of 4), for a
  **third consecutive round**.
* **deaths**: full block 265.30 → weekly-equivalent **232.86**, c = **−0.13438**; branch B bars
  were peak < −0.07232, cont ≥ −0.02288, reac ≥ +0.10712 → **`peak_decline`**, which was that
  round's **modal** call at 0.47 (rank 1 of 4).

**This is the first round in the series in which the published modal regime was correct for both
metrics.**

**The full `+1` record, 20 fully-observed rounds:**

| metric | mean log err | RMS log err | RMS(z) | cover 90% | last 5 RMS(z) | last 8 RMS(z) |
|---|---|---|---|---|---|---|
| cases | **−0.0032** | 0.1736 | **0.695** | 19/20 | **0.195** | 0.263 |
| deaths | **+0.0103** | 0.1925 | **0.719** | 20/20 | **0.542** | 0.629 |

**What I changed as a result.**

1. **The deaths machinery over-shot, so `DC_PHI` is cut 0.55 → 0.48 and `DC_TARGET` is held.**
   Last round raised both to fix three consecutive under-predictions (+0.0399, +0.2298, +0.0933);
   the fix worked and slightly over-corrected (−0.0751). Because `DC_NOW` has also fallen to
   0.56103, the whole parameter now matters much less: the trace sweep moves the `+1` death
   median by **−0.9% to +2.5%** across the defensible range, against 7.9% last round.
2. **The case level call was accurate, but the data since are a sawtooth, so the estimator
   weights are HELD and `LEVEL_LOGSD` is raised instead.** The blend backtest ordering is
   unchanged for an eighth round (m7-heavier = smaller |bias|, larger RMS), so there is no
   evidence to move the weights; what has changed is how far apart the estimators are, and that
   is a variance statement, not a location statement.
3. **The width targets are HELD, not cut.** The last-five case RMS(z) of 0.195 would license
   cutting `TGT_CAL_C` well below 0.88. It is not cut, because the two spreads that width exists
   to cover both roughly doubled this round and the `+1` block spans Christmas. The structural
   response is to move uncertainty into the perfectly-correlated `LEVEL_LOGSD` term and the new
   holiday mechanism — which is what actually widened the published intervals (+12% at `+1` for
   cases).
4. **The turning-point machinery is unchanged**, because for the first time it got both modal
   calls right. The regime *labels* nonetheless move a long way this round, for a mechanical
   reason documented in §5.4: the deaths reference regime flipped from +1.73%/week (branch B) to
   −3.08%/week (branch A).

---

## 3. Epidemiological read of the data

### 3.1 Data-quality screen (all from `all_forecast_evidence_2026-12-22.py`)

* **Monotonicity: clean.** Zero violations in either cumulative series across all 211 rows.
* **Gaps.** Over the last 90 days exactly one calendar day has no row: **2026-11-02 (Monday)**,
  now seven weeks behind. **2026-10-07, 2026-10-08 and 2026-12-19** carry rows with blank
  confirmed cells. Every Friday-ending weekly total used below is a difference of two
  **observed** cumulative values (12-18, 12-11, 12-04, 11-27, 11-20, 11-13, 11-06, 10-30, 10-23,
  10-16 are all present), so no weekly estimator depends on any gap allocation.
* **The 2026-12-19 row, and what is and is not taken from it.** Sitrep N219 of 2026-12-19 exists
  and the pipeline parsed recovered (3,849) and suspects in isolation (909) from it, but the
  confirmed-count extraction returned **"71" and "43"**, which cannot be cumulative national
  values and were rejected. The **identical failure mode** occurred on 2026-10-07 and 10-08
  (values "4" and "2"), and on those days the figures were not the day's increments either — so
  although 71 / 43 would be plausible daily increments at the current run-rate, **they are not
  used as a datum anywhere in this round**, and the anchor stays at 2026-12-18. What *is* used
  is the **fact** of the failure: an unreadable confirmed-count cell on the first day of the
  `+1` block, which is one of three reasons `P_REPORT_SHOCK` is raised and one of three reasons
  `SHARED_LOGSD` is raised.
* **Spikes: none.** No single-day case increment in the last 60 days exceeds 3× its trailing-14
  median.
* **The suspect-isolation census ROSE.** Weekly mean **1,041.9 → 1,105.3**; the anchor-day value
  is 1,036. This is the first weekly rise in five weeks.
* **Resolution throughput collapsed.** Deaths plus recoveries in the anchor week = 225 + 100 =
  **325**, against 436, 442, 397, 414, 380 in the five before. Recoveries fell **150 → 100**, the
  lowest of the series. The **death share of resolutions rose 0.656 → 0.692, a series high** —
  but that share is deaths / (deaths + recoveries) and is pushed up by the collapse in
  recoveries, so it is not by itself evidence about in-care deaths.
* **The confirmation yield FELL.** Confirmations per isolation-day **0.0672 → 0.0527** (−21.6%),
  with the implied mean residence time rising **14.9 → 19.0 days**.
* **Within-week shape of the anchor week.** Daily increments 2026-12-12 … 12-18 are
  **52 · 68 · 68 · 46 · 53 · 48 · 73** for cases and **23 · 37 · 43 · 32 · 31 · 26 · 33** for
  deaths. The largest case day is the **last** (Friday, 73), which is why the Friday grid reads
  *higher* than the Thursday grid (408 against 388) despite being a week later.
* **Disagreement with the series: none found.** ECDC's 2026-12-17 update reports DRC figures to
  2026-12-15 of **13,392 / 6,710** — the repo's 2026-12-15 row exactly — and its eight provincial
  figures sum to those two totals to the unit.

### 3.2 Weekly series — the grid question, and it is the central question of the round

**Model grid (weeks ending Friday, i.e. ending on the anchor's weekday):**

| w/e (Fri) | cases | deaths | D/C |
|---|---|---|---|
| 2026-08-14 (peak) | **634** | **356** | 0.5615 |
| 2026-10-16 | 501 | 221 | 0.4411 |
| 2026-10-23 | 461 | 267 | 0.5792 |
| 2026-10-30 | 538 | 255 | 0.4740 |
| 2026-11-06 | 464 | 244 | 0.5259 |
| 2026-11-13 | 438 | 230 | 0.5251 |
| 2026-11-20 | 446 | 243 | 0.5448 |
| 2026-11-27 | 492 | 250 | 0.5081 |
| 2026-12-04 | 414 | 264 | 0.6377 |
| 2026-12-11 | 490 | 286 | 0.5837 |
| **2026-12-18** | **408** | **225** | **0.5515** |

**Calendar grid (Mon–Sun):** cases 458 · 442 · 454 · 480 · 474 · **438** (w/e 12-13, the last
complete week); deaths 228 · 239 · 239 · 250 · 302 · **251**. Then a **partial** 2026-12-14 …
12-18 of **288 cases / 165 deaths over five days** — DOW-scaled weekly-equivalents **406.7** and
**226.6**.

**The seven-grid sweep:**

| weeks ending | last week, cases | ĝ cases | est. > 1 | branch | last week, deaths | ĝ deaths | branch |
|---|---|---|---|---|---|---|---|
| Sat 2026-12-12 | 452 | 0.99574 | 2/7 | A | 266 | 1.01750 | **B** |
| Sun 2026-12-13 | 438 | 0.98357 | 2/7 | A | 251 | 1.00012 | A |
| Mon 2026-12-14 | **458** | 0.99803 | 3/7 | A | 262 | 1.01239 | **B** |
| Tue 2026-12-15 | 436 | 0.98976 | 3/7 | A | 265 | **1.01881** | **B** |
| Wed 2026-12-16 | 408 | 0.97176 | 3/7 | A | 246 | 0.99666 | A |
| Thu 2026-12-17 | **388** | **0.95303** | 0/7 | A | **222** | 0.97098 | A |
| **Fri 2026-12-18 (adopted)** | **408** | **0.96167** | **0/7** | **A** | **225** | **0.96922** | **A** |

Three readings, all used:

1. **The case *level* read is the fragile thing this round, and it is two-sided.** The trailing
   week spans **388 to 458 (18.0%)**, against 8.4% last round, and the adopted Friday grid at 408
   is the **second lowest**. Re-running the whole level read on each grid (§4.6) moves the `+1`
   central path from **−3.4% (Thu) to +6.8% (Mon)**, with a mean across the other six of
   **+2.5%** above the adopted path. That is a mild one-sided tilt upward inside a wide
   two-sided band — quite unlike last round's strictly one-sided +2.8% … +5.9%.
2. **The case *branch* is unanimous.** All seven grids put ĝ_cases below the branch cut of
   1.00811; the highest is the Monday grid's 0.99803. The case branch has never been this
   robust — three of seven would have flipped it last round.
3. **The deaths branch flipped, and that flip is the fragile call.** Deaths take branch **A** on
   four of seven grids (Sun, Wed, Thu, Fri) and **B** on three (Sat 1.01750, Mon 1.01239,
   Tue 1.01881). Last round all seven said B. §5.4 says exactly what that costs.

Source 16's prescription for this situation — where delayed reporting cannot be corrected
directly, **down-weight the most recent data and run sensitivity analyses** — is what §4.1 and
§4.6 implement. Source 13 makes the same point in words about this outbreak.

### 3.3 The deaths ratio — it has come more than half-way back by itself

The anchor week's reported D/C is **225/408 = 0.55147**, down from 0.58850. The blended
**`DC_NOW` = L0_deaths / L0_cases = 241.2925 / 430.070 = 0.56103**, against 0.59066 last round.

**The backward-looking estimates, and the drift has slowed:**

| estimate | two rounds ago | last round | **this round** |
|---|---|---|---|
| AR(1) long run on the 14 anchor-aligned ln(D/C) | 0.50989 | 0.51957 (β = +0.1807) | **0.52475 (β = +0.1390)** |
| 12-week mean of the weekly D/C | 0.51464 | 0.52413 | **0.53102** |
| 12-week ratio-of-sums | 0.51403 | 0.52347 | **0.52860** |
| composition-implied (source 9, **refreshed**) | 0.51179 | 0.51179 | **0.52886** |
| last four weeks' mean | 0.55084 | 0.56364 | **0.57024** |
| anchor week | 0.62727 | 0.58850 | **0.55147** |

**Why `DC_TARGET` is HELD at 0.535 and `DC_PHI` is cut 0.55 → 0.48.**

1. **The composition now supports the target instead of contradicting it.** With the refreshed
   split, Nord-Kivu (cumulative CFR 2,273/3,982 = **0.5708**) supplies **58.4%** of new cases and
   Ituri (4,137/8,647 = **0.4784**) only 37.0%. Share-weighting the provincial cumulative CFRs
   gives **0.52886**, against 0.51179 from the stale November split. `DC_TARGET` = 0.535 is now
   only **1.2%** above the composition read, where last round it was 4.5% above. The directly
   measured increment ratio over the same window is **806/1,371 = 0.5879**.
2. **The backward cluster still drifts up, but by less** (+0.005 … +0.007 per round, against
   +0.010), so extrapolating it one round forward still lands at ≈ 0.535.
3. **The AR(1) weakened** (β +0.1807 → **+0.1390**; long run 0.52475; residual sd 0.1040). With
   13 transition pairs the standard error on β is ≈ 0.27, so this pins the **sign**, not the
   magnitude — hence `DC_PHI_SD` stays at 0.25.
4. **The single realised transition says less persistence.** Against a ≈ 0.531 base the log
   excursion went ln(0.5885/0.531) = 0.1028 → ln(0.55147/0.531) = 0.0378, i.e. **37% persisted**
   one week, against 65% the round before.
5. **The model's death bias flipped** (−0.0751 at `+1`, after +0.0399, +0.2298, +0.0933).

**Still not taken as a level.** Source 15 establishes that ratio estimators from aggregate counts
carry large, predictable bias, worst when the inputs are moving — and both inputs moved hard this
week (−16.7% and −21.3%). The lag correction (deaths lag cases ≈ 9.3 d = 1.329 weeks,
ĝ_cases 0.96167) gives 0.56103 × 0.96167^1.329 = **0.54267**, now only **2.6%** above the
composition-implied 0.52886 — the closest these two readings have ever been.

**Adopted:** `ρ_k = dc_target + (DC_NOW − dc_target)·φ^k` with **DC_NOW = 0.56103**,
**dc_target ~ N(0.535, 0.045)** and **φ ~ N(0.48, 0.25)** clipped to [0,1], times
`LogNormal(0, 0.060)` per block, clipped to [0.25, 0.85].

&nbsp;&nbsp;ρ₁ = 0.535 + (0.56103 − 0.535) × 0.48 = 0.535 + 0.026030 × 0.48 = 0.535 + 0.012494 =
**0.547494** ✓ (and ρ₄ = 0.535 + 0.026030 × 0.48⁴ = 0.535 + 0.001382 = **0.536382** ✓)

Central ρ = **0.54751 / 0.54100 / 0.53788 / 0.53638**. §4.6 sweeps the whole defensible span:
from (0.52860, 0.48) to no reversion at all the `+1` death median moves **−0.6% to +2.5%**, a
**3.1%** span — the honest size of this judgment, and less than half last round's 7.9%, because
`DC_NOW` is now close to the target.

### 3.4 Confirmation yield, the isolation census, and the throughput collapse

| | w/e 11-27 | w/e 12-04 | w/e 12-11 | **w/e 12-18** |
|---|---|---|---|---|
| mean suspects in isolation | 1,453.7 | 1,177.4 | 1,041.9 | **1,105.3** |
| confirmations / isolation-day | 0.0483 | 0.0502 | 0.0672 | **0.0527** |
| implied mean residence time (d) | 21.1 | 19.9 | 14.9 | **19.0** |
| resolutions (deaths + recoveries) | 397 | 442 | 436 | **325** |
| recoveries | 147 | 178 | 150 | **100** |
| death share of resolutions | 0.630 | 0.597 | 0.656 | **0.692** |

The pipeline is **slower and less productive per unit of pending pool** — the exact reverse of
last round. The implications are taken consistently across the five deliverables:

* **§3.3 / §4:** fewer confirmations with the pool rising is a *reporting* story at least as much
  as an epidemic one, which is part of why the level is not read down to m7.
* **§4:** `P_REPORT_SHOCK` is **raised 0.12 → 0.14**.
* **§7:** fewer confirmations out of a *larger* pending pool is fewer cases *found*, which pushes
  the case reporting rate **down** — and this agrees for once with the external evidence
  (contact follow-up 85.1% → 74.4%). Both pull the same way, so `R_CASES_MED` moves.
* **§8:** the lengthened residence time, the fallen yield and the fallen confirmations now **all
  three** point to a slower case pipeline, so the case delay mixture's live arm is **slowed**
  7.8 → 8.6 d. The death in-care arm is cut 0.315 → 0.305 because resolutions collapsed.

### 3.5 Bloc composition — refreshed, and Nord-Kivu has overtaken Ituri

Blocs: **I** = Ituri, **N** = Nord-Kivu, **O** = Haut-Uélé + the other five.

| window | days | Ituri | Nord-Kivu | other | total | repo check |
|---|---|---|---|---|---|---|
| **A** 2026-11-17 … 11-24 (carried) | 8 | +229 | +256 | +32 | **517** | = 12,021 − 11,504 ✓ |
| **B** 2026-11-25 … 12-15 (**new**) | 21 | **+507** | **+801** | **+63** | **1,371** | = 13,392 − 12,021 ✓ |

Deaths on window B: Ituri +294, Nord-Kivu +494, other +18 = **806** = 6,710 − 5,904 ✓.

Each window is converted to a weekly equivalent with the same DOW profile used everywhere else,
and the growth ratio is raised to the reciprocal of the exposure-weighted separation of the two
window centroids (**2.0706 weeks**) — all computed in the script. The measured weekly bloc ratios
are **Ituri 0.9205 · Nord-Kivu 1.0878 · other 0.8698**, with shares **0.3698 / 0.5842 / 0.0460**,
giving an unshrunk share-weighted national implied growth of **1.01594 (+1.59%/week)**.

**`W_BLOC` is doubled 0.05 → 0.10**, because one of its two reasons for being cut has gone:

1. **Staleness — gone.** The input is now **three** days stale, not twenty, and rests on a 21-day
   measurement window rather than an 8-day one.
2. **Sign disagreement — remains, but is now explicable.** The mechanism reads +1.59%/week
   against a national ĝ of −3.83%/week. But over the **same two windows** the national series
   itself grew **+0.49%/week** (window A 452.4/wk → window B 457.0/wk): the −3.83% comes almost
   entirely from the single week 2026-12-12 … 12-18, which is *after* window B ends. The
   mechanism is not contradicting the series; it is measuring a period the series agrees was
   flat. Across seven rounds it has read +0.5%, −8.7%, +1.9%, +2.8%, +3.1%, +3.2%, **+1.6%**
   against a national series of +0.7%, +1.8%, −2.7%, +0.5%, −2.2%, −0.45%, **−3.8%**.

Adopted: `SHRINK_MAIN = 0.20`, `SHRINK_OTHER = 0.10` → **g_Ituri = 0.98410**,
**g_NKivu = 1.01757**, **g_other = 0.98698**, AR(1) memory 0.72, per-bloc innovation sds
0.085 / 0.105 / 0.170, symmetric regime-shock mixture, share sds cut 0.040 → **0.035** (Ituri) and
0.018 → **0.015** (other) because the window is 21 days instead of 8. The composite is
`R_k` = 1.003786 / 1.007854 / 1.012205 / 1.016841, so `R_k^0.10` = **1.000378 / 1.000783 /
1.001214 / 1.001671** — between **+0.04% and +0.17%** across the horizons. §4.6 shows the whole
span `W_BLOC` = 0 → 0.20 moves the `+4` weekly level by **0.34%**: immaterial to Numbers, which
is the point. Its real job is to supply the spillover corridor weights (§6.2), which must stay
consistent with whatever Numbers assumes about geography.

### 3.6 Why α = 0 is retained — and the phase-conditional drift goes nearly flat

`phase_reg` regresses the **realised** forward per-week log growth on **ln ĝ** at the origin, over
post-peak daily origins:

| k | fitted slope (cases) | R² | n | **decline bin (ĝ<0.98)** realised/wk | flat bin | growth bin |
|---|---|---|---|---|---|---|
| 1 | **−2.182** | **0.346** | 119 | **1.0625 (41)** | 0.9574 (67) | 0.8517 (11) |
| 2 | −1.433 | 0.424 | 112 | **1.0450 (40)** | 0.9604 (62) | 0.9204 (10) |
| 3 | −0.817 | 0.342 | 105 | **1.0197 (39)** | 0.9673 (56) | 0.9626 (10) |
| 4 | −0.505 | 0.261 | 98 | **1.0026 (36)** | 0.9735 (52) | 0.9698 (10) |

(Deaths: slopes −1.037 / −0.748 / −0.404 / −0.378, R² 0.09–0.15, **decline bin** 1.0129 / 1.0056 /
0.9948 / 0.9930.)

**Both metrics now sit in the DECLINE bin** — ĝ_cases = 0.96167 and ĝ_deaths = 0.96922 — and so do
**all seven** weekly grids for cases. In this series, a reading like today's has been followed by
**+6.25%/week at k = 1**. **α = 0 is retained for an eighth round**: the measured ĝ is used only
as the turning-point reference regime, never as a forward rate. Extrapolating −3.83%/week forward
would put the `+4` weekly level at 430.07 × 0.96167⁴ = 367.8; the phase statistic, on 41 matched
historical origins, says the honest expectation is roughly flat.

**The drift.** The phase-conditional and unconditional post-peak blend biases now **disagree in
sign** again:

| | k=1 | k=2 | k=3 | k=4 | n |
|---|---|---|---|---|---|
| unconditional, cases (anchor-weekday origins) | −0.03173 | −0.04925 | −0.05957 | −0.07605 | 18/17/16/15 |
| **conditional on the DECLINE bin, cases** | **+0.01193** | **+0.04377** | **+0.01466** | **−0.03516** | 41/40/39/36 |

Blended at **`W_COND` = 0.50 (held for a ninth round)**: −0.00990 / −0.00274 / −0.02245 /
−0.05560, smoothed to a drift linear in k by least squares through the origin
(β = **−0.010172** per k) and **halved** (`POSTPEAK_SHRINK` = 0.50, held, for the hindsight
selection on "post-peak"):

&nbsp;&nbsp;**`PP_DRIFT` = −0.00509 / −0.01017 / −0.01526 / −0.02034**, multipliers
**0.99493 / 0.98988 / 0.98486 / 0.97986** — about **−0.51%/week**, against last round's
−1.20%/week. §4.6 shows the whole span `W_COND` = 0 → 1 moves the `+4` weekly level by **4.1%**,
wider than last round's 1.87% because the two inputs now disagree. `W_COND` is nonetheless held:
it is the parameter with the strongest claim to being moved and the weakest claim to being moved
**on one round's evidence**, since moving it to 1.0 hands the forecast to a 41-observation bin
selected by today's reading.

**A consistency check on the deaths side.** The deaths decline-bin conditional bias (−0.02929 at
k = 1) and the unconditional (−0.03086) blend and halve to a deaths-direct central weekly level of
241.2925 × exp(−0.008433) = **239.27** pre-holiday (the deaths-direct linear drift is
β = −0.016865/k, halved to −0.008433 at k = 1), **233.36** post-holiday, against the adopted
ρ-based **228.57** — the ρ route is **2.0%** more aggressive downward than the deaths-side level
evidence, against 5.0% last round. Named as a risk in §4.3; not acted on further, because the architecture
is `deaths = cases × ρ` and switching would break the §9.2 ascertainment link.

### 3.7 Level estimators, adopted regime ĝ, Rt proxy

**Level** (all on the Friday grid):

| estimator | window | cases | deaths | weight |
|---|---|---|---|---|
| `m7` | 2026-12-12…12-18 | **408.0** | **225.0** | **0.60** |
| `prev7` | 2026-12-05…12-11 | **490.0** | **286.0** | 0.13 |
| `m14` | 2026-12-05…12-18 ÷ 2 | **449.0** | **255.5** | 0.10 |
| `m28` | 2026-11-21…12-18 ÷ 4 | **451.0** | **256.25** | 0.17 |
| `cohort` (Mon 12-14 … Fri 12-18, DOW-scaled) | cross-check | 406.70 | 226.59 | — |
| `monsun` (last complete Mon–Sun, w/e 12-13) | cross-check | 438.0 | 251.0 | — |

0.60×408.0 + 0.13×490.0 + 0.10×449.0 + 0.17×451.0 = 244.80 + 63.70 + 44.90 + 76.67 =
**L0_cases = 430.070**
0.60×225.0 + 0.13×286.0 + 0.10×255.5 + 0.17×256.25 = 135.00 + 37.18 + 25.55 + 43.5625 =
**L0_deaths = 241.2925**
**DC_NOW = 241.2925 / 430.070 = 0.56103**, and `L0_deaths = L0_cases × DC_NOW` by construction.

**The weights are HELD at 0.60/0.13/0.10/0.17** for an eighth consecutive round. The blend
backtest over every daily post-peak origin reproduces the same ordering:

| blend | cases k=1 bias/RMS | cases k=4 | deaths k=1 | deaths k=4 |
|---|---|---|---|---|
| 0.50/0.15/0.13/0.22 | −0.0337 / 0.1181 | −0.0798 / 0.1493 | −0.0278 / 0.1305 | −0.0552 / 0.2018 |
| 0.55/0.13/0.12/0.20 | −0.0329 / **0.1180** | −0.0787 / **0.1492** | −0.0272 / 0.1299 | −0.0539 / 0.2015 |
| **0.60/0.13/0.10/0.17 (adopted)** | **−0.0319 / 0.1184** | −0.0775 / 0.1494 | **−0.0265 / 0.1296** | −0.0526 / 0.2015 |
| 0.70/0.10/0.05/0.15 | −0.0305 / 0.1188 | −0.0757 / 0.1495 | −0.0256 / **0.1291** | −0.0506 / **0.2013** |
| m7 only | **−0.0239** / **0.1256** | **−0.0677** / 0.1550 | **−0.0206** / 0.1326 | **−0.0415** / 0.2048 |
| m28 only | −0.0498 / 0.1198 | −0.0996 / 0.1534 | −0.0396 / 0.1435 | −0.0765 / 0.2065 |

m7-heavier blends still have the smaller |bias| at every k for both metrics, and m7-only still has
the **largest** k = 1 RMS (0.1256 against 0.1184). Holding the weights puts `L0_cases` at **5.4%
above** the trailing week and **4.6% below** the 28-day mean — which is where to stand when the
single most recent week is the outlier of a sawtooth.

**Growth.** Seven estimators per metric, each on that metric's own non-overlapping Friday series:

| estimator | cases | deaths |
|---|---|---|
| 7-on-7 ratio | **0.8327** | **0.7867** |
| 2-week vs previous 2-week | 0.9956 | 0.9971 |
| 3-week vs previous 3-week | 0.9842 | 1.0234 |
| 4-week vs previous 4-week | 0.9889 | 1.0134 |
| post-peak average (from w/e 2026-08-14, 21 weeks) | 0.9758 | 0.9748 |
| log-linear regression, last 4 weekly levels | 0.9615 | 0.9767 |
| log-linear regression, last 6 weekly levels | 0.9930 | 1.0125 |
| **mean — adopted ĝ** | **0.96167** | **0.96922** |

* **Cases: ĝ = 0.96167/week (−3.83%)**, against 0.99550 last round. Daily r = −0.005583.
  **Rt proxy** at a 15.4-day generation interval = 0.96167^(15.4/7) = **0.9176**. Descriptive
  halving time **17.7 weeks**. **0 of 7 estimators above 1** — the first clean sweep of the
  series — but the single most extreme estimator is the 7-on-7 ratio at **0.8327**, which is one
  week against one week, and the 2-, 3- and 4-week block ratios are all within 1.6% of 1.
* **Deaths: ĝ = 0.96922/week (−3.08%). Rt proxy = 0.9335.** **3 of 7 estimators above 1**
  (w3 1.0234, w4 1.0134, reg6 1.0125), so the decline read for deaths rests on the two
  shortest-window estimators and the post-peak average.
* **Alignment: see §3.2.** Cases take branch A on all seven grids; deaths on four of seven.

### 3.8 The holiday mechanism — new, named, and deliberately small

The `+1` block (2026-12-19 … 12-27) contains **Christmas** — Dec 24, 25, 26 and 27 are four of its
nine days — and the `+2` block (12-28 … 01-03) contains **New Year**. Reported counts come from a
daily sitrep pipeline, and calendar effects on such pipelines are a recognised nowcasting problem
(source 10: weekend and holiday reporting-delay adjustments are possible, but unexpected
disruptions are harder to adjust for). Source 10 gives **no magnitude**.

**The in-repo natural experiment is weak and contradictory, and that is why this is small.**
Three DRC public holidays fall inside the series:

| holiday | date | cases that day | ±7-day mean | ratio | deaths | ratio |
|---|---|---|---|---|---|---|
| Liberation Day | 2026-05-17 | 1.7 (interpolated) | 10.6 | — | 0.0 | — |
| **Independence Day** | 2026-06-30 | **73** | 42.3 | **1.73** | 39 | **1.92** |
| **Parents' Day** | 2026-08-01 | **74** | 81.8 | **0.905** | 36 | **0.884** |

One holiday up (confounded by the fact that the series was growing fast at the time, which biases
a centred mean downward), one down about 10%, one unusable. The honest encoding is a **small,
two-sided multiplicative shift with a slightly negative mean**, not a signed dip.

**Adopted.** `h_k = exp(N(HOL_MU_k, HOL_SD_k))` multiplies the block's Poisson intensity;
whatever is displaced, `(1 − h_k) × λ_k`, is carried into the **next** block at `HOL_BORROW`, in
**count space**, so the mechanism conserves reports rather than destroying them. The **same draws
are used for cases and deaths**, because a sitrep-pipeline calendar effect hits both columns of
the same table — which keeps the reported D/C stable through the holiday instead of inventing a
spurious severity signal.

* `HOL_MU1, HOL_SD1 = −0.025, 0.058` (`+1`, Christmas): median **−2.5%**, 90% range −12% … +7%.
* `HOL_MU2, HOL_SD2 = −0.008, 0.038` (`+2`, New Year net of Christmas catch-up).
* `HOL_BORROW = 0.75`, against the generic reporting shock's 0.45, because a public holiday is
  the clearest case of pure deferral.

**Central arithmetic (cases, in block counts):**

| | `+1` | `+2` | `+3` | `+4` |
|---|---|---|---|---|
| pre-holiday block count | 553.0 | 426.1 | 424.1 | 422.1 |
| × h | 553.0 × 0.97531 = 539.3 | 426.1 × 0.99203 = 422.7 | — | — |
| + carry from the previous block | — | + 0.75 × 553.0 × 0.02469 = **+10.2** | + 0.75 × 426.1 × 0.00797 = **+2.5** | — |
| **post-holiday block count** | **539.3** | **432.9** | **426.6** | **422.1** |

and for deaths **298.1 → 290.7**, **230.5 → 234.2**, **228.1 → 229.5**, **226.4 → 226.4**. The net
effect on the published medians is **−2.5% at `+1`, +1.6% at `+2`, +0.6% at `+3`, 0 at `+4`**.

---

## 4. Deliverable 3.1 — Numbers

`forecasts/all/numbers/2026-12-22_full.csv` — **16 rows** (2 metrics × 2 types × 4 horizons).

### 4.1 Construction (four passes, 120,000 published paths, seed 20261222)

1. **Level.** `L0_cases = 430.070` from §3.7. Each path draws a shared level factor
   `LogNormal(0, LEVEL_LOGSD)` with **`LEVEL_LOGSD` raised 0.075 → 0.095**. This term is
   **perfectly correlated across the four horizons**, where the artificial `widen` term is only
   0.60-correlated and the observation noise is independent — which is exactly the right home for
   this round's uncertainty, because the question is *which level the series is at*, and that
   error does not average out over horizons. It is also what makes the **cumulative** intervals
   widen correctly.
2. **Bloc shares.** `s_Ituri ~ N(0.36980, 0.035)`, `s_other ~ N(0.04595, 0.015)`, Nord-Kivu the
   remainder, renormalised — the refreshed composition of §3.5.
3. **Bloc growth.** Attractors 0.98410 / 1.01757 / 0.98698, AR(1) memory 0.72, per-bloc
   innovation sds 0.085 / 0.105 / 0.170.
4. **Regime shocks**, per bloc, persistent from a uniformly chosen week: **exactly symmetric** —
   up 0.09 / 0.09 / 0.10 against down 0.09 / 0.09 / 0.10 (up mean +0.28 sd 0.14; down mean −0.25
   sd 0.12).
5. **Blend** toward flat persistence, geometric, **`W_BLOC = 0.10`**, times the phase-conditional
   drift `exp(PP_DRIFT_k)` of §3.6.
6. **Structural model error:** a widening random walk on the national log level, week-k step
   sd = **0.100·√k**. Symmetric in log, hence median-neutral.
7. **Reporting artifacts:** **14%** of blocks get a multiplicative shock — half a backlog release
   (×1.12–1.50), half a reporting gap (×0.68–0.92) — with 45% of the excess borrowed back from
   the next block. Raised 0.12 → 0.14 for the three reasons in §3.1/§3.2.
8. **Holiday displacement (new):** §3.8, applied to the Poisson intensities, count-conserving,
   shared between metrics.
9. **Deaths** = the path's reported case level × the mean-reverting reported D/C of §3.3:
   `dc_target ~ N(0.535, 0.045)`, `φ ~ N(0.48, 0.25)` clipped to [0,1],
   `ρ_k = dc_target + (0.56103 − dc_target)·φ^k`, times `LogNormal(0, 0.060)` per block, clipped
   to [0.25, 0.85].
10. **Observation noise — derived from the series, not typed.**
    `OBS_LOGSD = max(floor, sqrt( OBS_SHARE · WOW_SD² / 2 − 1/L0 ))` with `OBS_SHARE = 0.70`,
    `WOW_SD` the sd of the last ten week-on-week log changes on the model grid (**0.1330** cases,
    **0.1143** deaths), and floors 0.020 / 0.030. **Cases now land at 0.0622, above the floor for
    the first time in several rounds** — the sawtooth is real week-to-week reporting noise, and
    the model now says so. Deaths land on the 0.030 floor.
11. **Exposure.** Each block's Poisson intensity is the weekly-equivalent level ×
    `EXPC/EXPD ÷ 7`, i.e. ×**1.29186 (cases)** and ×**1.27182 (deaths)** at `+1` and ×1.000 at
    `+2..+4`. Weekly-equivalents for the regime test are the exact inverse.
12. `cumulative = anchor + cumulative sum of new` **on every path**; quantiles are read off the
    path distribution, never added.
13. **Bulk administrative death revision:** probability **0.05** per block, shift
    **±Uniform(50, 320)**, floored at 0, two-sided. Held.

**Four passes.** *Pass 1* (30,000) measures the model's natural width for **cases** and sets
either `widen` or a median-preserving `shrink`. *Pass 1b* (30,000, case adjustment applied) does
the same for **deaths**. *Pass 2* (50,000, both applied) sets `align`, a pure multiplicative shift
so the published median equals the documented central mechanism path. *Pass 3* (120,000) is
published.

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| target log-sd, cases | 0.1680 | 0.2352 | 0.3023 | 0.3695 |
| intrinsic log-sd, cases | **0.1924** | **0.2437** | 0.2989 | 0.3568 |
| adjustment, cases | **shrink 0.9048** | **shrink 0.9738** | widen 0.0456 | widen 0.0961 |
| target log-sd, deaths | 0.2395 | 0.3202 | 0.4009 | 0.4815 |
| intrinsic log-sd, deaths | 0.2174 | 0.2841 | 0.3464 | 0.4118 |
| adjustment, deaths | widen 0.1005 | widen 0.1478 | widen 0.2018 | widen 0.2495 |
| `align_c` | 1.0025 | 0.9998 | 0.9991 | 0.9956 |
| `align_d` | 0.9965 | 0.9967 | 0.9943 | 0.9931 |

**This is the first round in which the case side needed a `shrink` rather than a `widen` at the
near horizons** — the raised `LEVEL_LOGSD` and `P_REPORT_SHOCK` plus the holiday term push the
model's intrinsic `+1` width (0.1924) **above** the target (0.1680). `SHRINK_FRAC = 0.75` means
only three-quarters of that excess is removed, so the published `+1` case log-sd is **0.1804**,
7.4% wider than target. That is deliberate and documented: when the mechanism says the world is
wider than the calibration target, the mechanism is allowed to win part of the argument.

**The documented central mechanism path, with arithmetic.**
`R_k = 0.36980·0.98410^k + 0.58425·1.01757^k + 0.04595·0.98698^k` = **1.003786 / 1.007854 /
1.012205 / 1.016841**; blended at `W_BLOC = 0.10`, `R_k^0.10` = 1.000378 / 1.000783 / 1.001214 /
1.001671; times `exp(PP_DRIFT_k)` = 0.994926 / 0.989880 / 0.984858 / 0.979862; times
`L0_cases = 430.070`:

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| combined multiplier | 0.995303 | 0.990654 | 0.986053 | 0.981499 |
| **pre-holiday weekly-equivalent cases** | **428.05** | **426.05** | **424.07** | **422.11** |
| × exposure → pre-holiday block counts | 553.0 | 426.1 | 424.1 | 422.1 |
| **post-holiday block counts → central NEW cases** | **539.3** | **432.9** | **426.6** | **422.1** |
| **post-holiday weekly-equivalent cases** | **417.48** | **432.90** | **426.62** | **422.11** |
| ρ (reported D/C, weekly) | 0.54751 | 0.54100 | 0.53788 | 0.53638 |
| pre-holiday weekly-equivalent deaths | 234.36 | 230.49 | 228.10 | 226.41 |
| **post-holiday → central NEW deaths** | **290.7** | **234.2** | **229.5** | **226.4** |
| **post-holiday weekly-equivalent deaths** | **228.57** | **234.18** | **229.48** | **226.41** |

### 4.2 Published medians and the arithmetic behind them

| metric | type | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|
| cases | new | **538** | **431** | **427** | **422** |
| cases | cumulative | **14,104** | **14,543** | **14,977** | **15,410** |
| deaths | new | **290** | **234** | **229** | **226** |
| deaths | cumulative | **7,090** | **7,329** | **7,565** | **7,800** |

* **Mind the nine-day block.** The `+1` case median of **538** is a **nine-day** total; its weekly
  equivalent is 538 / 1.29186 = **416.5**, i.e. **−3.2%** on `L0_cases` = 430.07 and **+2.1%** on
  the anchor week's 408. At `+2..+4` the medians *are* weekly levels: 431 / 427 / 422, i.e.
  **+0.2% / −0.7% / −1.9%** on L0 and **+5.6% / +4.7% / +3.4%** on the anchor week.
  **The shape is a holiday dip and recovery laid over a nearly flat epidemiological path** — the
  pre-holiday path is 428.1 → 426.1 → 424.1 → 422.1, a steady −0.51%/week, against a measured
  current regime of −3.83%/week that α = 0 deliberately does not extrapolate and a decline-bin
  phase read of **+6.25%/week** of which the blend takes half the opposite way.
* **Deaths are flat.** The `+1` death median of **290** is a nine-day total; weekly equivalent
  290 / 1.27182 = **228.0**, i.e. **−5.5%** on `L0_deaths` = 241.29 but **+1.3%** on the anchor
  week's 225. By `+4` the central weekly level is 226.4, **−6.2%** on L0 and **+0.6%** on the
  anchor week (the published median of 226 rounds these to −6.3% and +0.4%).
* `+1` cumulative = 13,566 + 538 = **14,104** ✓; deaths 6,800 + 290 = **7,090** ✓. **The identity
  holds at all 19 quantiles for both metrics by construction** (cases lo90 13,566 + 401 = 13,967
  ✓; hi90 13,566 + 726 = 14,292 ✓; deaths lo90 6,800 + 192 = 6,992 ✓; hi90 6,800 + 431 = 7,231 ✓)
  — enforced in the script and re-verified by the independent validator.
* Median cumulative at `+4` = **15,410** against 13,566 + (538 + 431 + 427 + 422) = 15,384: the
  median of the sum exceeds the sum of medians by 26 cases = **1.4% of the increment**, as it must
  for a right-skewed, positively-correlated path distribution. Deaths:
  6,800 + (290 + 234 + 229 + 226) = **7,779** against the published **7,800**, i.e. **+21 deaths =
  +2.1%** of the increment — the same effect, slightly larger because the deaths distribution is
  the more skewed.
* **Sanity check on the `+1` block with no model at all.** "Repeat the trailing week, scaled by
  exposure" gives 408 × 1.29186 = **527.1** cases; the published median is **538**, **+2.1%**
  above it. For deaths "repeat" gives 225 × 1.27182 = **286.2** against the published **290**,
  **+1.3%** above. **Both of this round's headline judgments are small**, because the level blend
  pushing *up* (L0 5.4% above m7) and the holiday pushing *down* (−2.5%) nearly cancel at `+1`.
  Both are comfortably inside the published 90% bands ([401, 726] and [192, 431]).
* **Cumulative robustness.** A flat 430.07/week with no drift, no bloc term and no holiday gives
  13,566 + 430.07 × (1.29186 + 3) = **15,412** at `+4`, against the published **15,410** — a
  **0.01%** difference. **The cumulative case forecast is essentially insensitive to the
  within-window shape**, which is the single most reassuring thing about this round given how
  uncertain the within-window shape is.
* **Reported death-to-case ratio of the published medians:** `+1` **0.5390** (which is ρ₁ scaled
  by the two metrics' different exposures, 0.547494 × 1.27182 / 1.29186 = 0.53900 ✓), `+2` 0.5429,
  `+3` 0.5363, `+4` **0.5355** — a partial reversion from 0.56103 toward the 12-week 0.52860, by
  construction. The **cumulative reported CFR** moves from 0.50125 at the anchor to **0.50616** at
  `+4`.

### 4.3 Risks to the central path, named

* **Upward on cases, and it is the larger of the two sides.** The adopted Friday grid is the
  second-lowest of seven; re-running the level read on the other six gives a `+1` central path
  from **−3.4% to +6.8%**, with a mean of **+2.5%**. The last complete Mon–Sun week reads 438, the
  Monday-ending week 458, the 28-day mean 451. Source 16 says delayed reporting biases forecasts
  **down**, and source 13 says the apparent stabilisation "may reflect reporting lags or lower
  reporting rather than true control". If the Monday grid is the right read, the `+4` median of
  422 is roughly 6.5% low (449) — placing the outturn near the published hi10–hi20
  (**442–463**).
* **Upward on cases, second item — the holiday could go the other way.** DRC's Independence Day
  print was **1.73×** its surrounding mean. If the holiday effect is zero or positive rather than
  −2.5%, the `+1` median of 538 is 2.5–7% low.
* **Downward on cases.** Twenty-one weeks past the peak; 0 of 7 growth estimators above 1; the
  7-on-7 ratio is 0.8327; the Thursday grid reads the trailing week at 388 and ĝ at 0.95303; the
  confirmation yield fell 21.6% and resolutions collapsed 25%, which is what a genuinely shrinking
  caseload also looks like.
* **Upward on deaths — and the model's own deaths-side evidence says so, though by less than last
  round.** §3.6 shows the deaths-direct level blend implies a `+1` weekly level of **233.6**
  post-holiday against the adopted **228.6**, i.e. the ρ route is 2.1% more aggressive downward.
  If the reported D/C is a level rather than an excursion — Nord-Kivu at a 0.571 cumulative CFR
  and now supplying 58% of new cases is the mechanism, and it is a **stronger** mechanism than it
  was a month ago — weekly deaths stay near 240–250 and the `+4` median of 226 is 6–11% low,
  placing the outturn near the published hi10–hi20 (**240–255**).
* **Downward on deaths.** Every backward-looking estimate of the ratio sits at 0.525–0.531; the
  7-on-7 deaths ratio is 0.7867; the anchor week's 225 is the lowest weekly death count since
  mid-September.
* **Ambiguous in sign.** Everything that degrades access degrades *both* transmission control and
  case ascertainment: it pushes true incidence up and reported incidence down. Contact follow-up
  at 74.4% (down 10.7 points), the funding shortfall and unpaid health workers (source 18) are the
  clearest current examples. Priced as variance (bloc log-sds 0.085–0.170, the 14% two-sided
  reporting-shock mixture, the two-sided holiday term), never as a signed effect.
* **Specific to deaths.** Whether another **bulk register revision** lands inside the window —
  `P_DEATH_REVISION = 0.05`, observed magnitude 314 records.

### 4.4 Interval width, and why it grows the way it does

Implied predictive log-sd of weekly-equivalent `new` (90% range ÷ 3.28971, log scale), measured on
the published ensemble, with the calibration target in brackets:

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases | **0.1804** (0.1680) | **0.2403** (0.2352) | **0.3021** (0.3023) | **0.3698** (0.3695) |
| deaths | **0.2458** (0.2395) | **0.3255** (0.3202) | **0.4058** (0.4009) | **0.4880** (0.4815) |

The targets are a **linear function of `days_from_anchor`** — the 2026-11-24 round's slope and
intercept, evaluated at 9/16/23/30 — times a metric-specific factor: **cases ×0.88 (held)**,
**deaths ×1.00 (held)**. They grow **linearly in time**, not as √horizon, because forecast
calibration degrades roughly linearly and because the structural uncertainty here is about *which
regime the curve is in* — a question that does not resolve by averaging. Note that the
`days_from_anchor` are one day longer than last round's, which by itself widens every target.

**Why both factors are held.** The record would license cutting the case factor (20-round RMS(z)
0.695, last five **0.195**, the lowest of the series). It is not cut because (i) the 20-round
figure, not the last five, is the relevant base rate for tail events; (ii) the two spreads width
exists to cover have both roughly doubled (blend estimators 4.2% → **20.1%**, weekly grids 8.4% →
**18.0%**); and (iii) the `+1` block spans Christmas with no in-series precedent to calibrate
against. The deaths factor is held because the deaths trailing week spans 222–266 across grids
(19.8%) and last-five deaths RMS(z) of 0.542 remains the higher of the two metrics.

The `+4` 90% interval for new cases is **[229, 773]** around 422, a factor of **3.38** (last round
3.26); for deaths **[98, 488]** around 226, a factor of **4.98** (last round 4.76). The deaths band
is the wider and is visibly fat-tailed on both sides, because of the bulk-revision mixture and the
uncalibrated target. **Cumulative intervals widen far less in relative terms** because the anchor
dominates: the `+4` cumulative 90% range is **14,902–16,151** for cases (−3.3% / +4.8% around
15,410) and **7,440–8,353** for deaths (−4.6% / +7.1% around 7,800).

### 4.5 Ascertainment and intervention assumptions

**These are forecasts of *reported confirmed* counts, and ascertainment is assumed stable in
expectation over 2026-12-19 … 2027-01-17**, with deliberately two-sided uncertainty around that.
The evidence this round is mildly unfavourable rather than ambiguous: the confirmation yield fell
21.6% out of a *larger* pending pool, the residence time lengthened, confirmations fell, and ECDC
measured contact follow-up down 10.7 points. **No signed drift is imposed** on the forecast of
reported counts, because a *level* shift in ascertainment that is constant over the window cancels
out of a forecast of reported counts; what would not cancel is a *change* over the window, and the
two directions are priced against each other through the **14% two-sided** reporting-shock mixture
plus the two-sided holiday term. The *level* of ascertainment is §7's subject, and §7 moves this
round without any implication for §4. §9.2 states this explicitly.

The one place ascertainment is *not* assumed flat is the reported D/C ratio, where the model
carries a state in which the death net has permanently widened (step 9) — and §7 keeps the death
reporting rate well above the case rate accordingly, which is what makes the reported
death-to-case relationship consistent with the two metrics having different ascertainment.

**Intervention effects assessed, not assumed.**

*Pharmaceutical — assessed as present and now better characterised, but still immaterial inside
the window.* There is **no licensed vaccine or specific treatment for Bundibugyo virus** (sources
9, 11, 18). The **Tumaini** trial began vaccinating in **Bunia (Ituri)** on **2026-10-23** with an
existing Zaire-Ebola vaccine to test cross-protection; a **BDBV-specific candidate joined on
2026-11-30**; a third was recommended but had not entered as of early December; the design is
**ring vaccination of contacts** and contacts of contacts; **results are expected in early 2027**
(source 11). By `+4` the first arm is about twelve weeks into enrolment and the BDBV-specific arm
about seven. Three things bound its effect on *reported* counts in this window: it is a trial, not
a campaign; a ring design reaches only identified contacts, and ECDC measures contact follow-up at
**74.4%** while Africa CDC reports **>80% of new cases arising outside known contact lists**
(source 18), so the reachable fraction of transmission is small; and any effect must pass through
an enrolment ramp, an immunity lag, the incubation period and an ≈14-day onset-to-report delay
before it could touch the curve, against ~430 confirmed cases a week nationally across 69 health
zones. **Median effect on all 16 published numbers: zero.** It is one reason the lower tail is
left generous rather than trimmed, and it is a genuine candidate to bend the curve *beyond* this
window. *(No operational, clinical or protocol detail is used or needed for this assessment, and
none was sought.)*

*Non-pharmaceutical — yes, and mostly at the border.* The measures on record are DRC's own exit
measures (Bunia commercial flights suspended since 2026-06-06; a 21-day international-travel
restriction on anyone who has been in an affected province; ECDC has assessed exit screening at
Kinshasa and Entebbe and is preparing a follow-up mission, source 9), Uganda's entry screening and
temporary travel bans (ECDC 2026-11-09, now six weeks stale), and the African health ministers'
2026-10-30 decision to **keep borders open** while strengthening cross-border surveillance
(source 18). These affect §6, not §4; the DRC exit measures have been in force throughout the
window that sets λ_U, so they are embedded in the observed zero-event record rather than applied
again. ECDC's own assessment is that exit screening "cannot fully prevent case exportation" and
that the effectiveness of entry screening is "not proven" — both reasons the posture multipliers
are mild adjustments, not switches. Inside DRC, movement restrictions also *reduce case-finding*,
a second reason not to treat them as an unambiguous downward force on reported counts.

*A third, genuinely new one: the geographic frontier has stopped moving.* ECDC reports **69 of 178
health zones** affected at 2026-12-15, **identical** to 2026-11-26. Three weeks with no new health
zone, while the internal composition shifted hard toward Nord-Kivu, is the clearest containment
signal in the evidence base this round. It is used in §6, and it is one reason the case path is
not pushed above the level blend despite the upward grid tilt.

### 4.6 Sensitivity of the central path to the mechanism choices

From `all_forecast_trace_2026-12-22.py` (mechanism arithmetic only, so each row isolates the
choice). Weekly-equivalent cases at `+1…+4`:

| variant | weekly cases +1…+4 | `+1` vs adopted | `+4` vs adopted |
|---|---|---|---|
| **adopted** (`W_BLOC` 0.10, `W_COND` 0.50, holiday on, L0 430.07) | **417.5 / 432.9 / 426.6 / 422.1** | — | — |
| **holiday mechanism OFF** | 428.0 / 426.1 / 424.1 / 422.1 | **+2.53%** | 0.00% |
| `W_BLOC = 0` (no provincial mechanism at all) | 417.3 / 432.6 / 426.1 / 421.4 | −0.04% | −0.17% |
| `W_BLOC = 0.05` (last round's value) | 417.4 / 432.7 / 426.4 / 421.8 | −0.02% | −0.08% |
| `W_BLOC = 0.20` | 417.6 / 433.2 / 427.1 / 422.8 | +0.04% | +0.17% |
| `POSTPEAK_SHRINK = 0` (no drift at all) | 419.6 / 437.3 / 433.2 / 430.8 | +0.51% | +2.06% |
| `POSTPEAK_SHRINK = 1.0` | 415.4 / 428.6 / 420.2 / 413.6 | −0.51% | −2.01% |
| `W_COND = 0` (unconditional drift only) | 415.3 / 428.5 / 420.1 / 413.5 | −0.51% | −2.03% |
| `W_COND = 1.0` (conditional drift only) | 419.6 / 437.3 / 433.2 / 430.9 | +0.51% | +2.07% |
| L0 = m7 (408) | 396.1 / 410.7 / 404.7 / 400.5 | −5.13% | −5.13% |
| L0 = prev7 (490) | 475.7 / 493.2 / 486.1 / 480.9 | **+13.93%** | +13.93% |
| L0 = m14 (449) | 435.9 / 452.0 / 445.4 / 440.7 | +4.40% | +4.40% |
| L0 = m28 (451) | 437.8 / 454.0 / 447.4 / 442.7 | +4.87% | +4.87% |
| L0 = last complete Mon–Sun (438) | 425.2 / 440.9 / 434.5 / 429.9 | +1.84% | +1.84% |
| L0 = cohort Mon–Fri (406.7) | 394.8 / 409.4 / 403.4 / 399.2 | −5.43% | −5.43% |
| L0 = Thursday-grid m7 (388) | 376.6 / 390.5 / 384.9 / 380.8 | **−9.78%** | −9.78% |
| L0 = Monday-grid m7 (458) | 444.6 / 461.0 / 454.3 / 449.5 | +6.49% | +6.49% |

**And the weekly-grid counterfactual — the dominant sensitivity, and this round TWO-SIDED.**
Re-running the whole level read on each of the seven grids:

| weeks ending | m7 | blended L0 | D/C | `+1` weekly cases | vs adopted | `+1` weekly deaths |
|---|---|---|---|---|---|---|
| **Fri 12-18 (adopted)** | 408 | **430.1** | **0.5611** | **417.5** | — | **228.6** |
| Thu 12-17 | 388 | 415.3 | 0.5758 | 403.1 | **−3.4%** | 223.6 |
| Wed 12-16 | 408 | 427.9 | 0.5959 | 415.3 | −0.5% | 234.4 |
| Tue 12-15 | 436 | 444.0 | 0.6015 | 431.0 | +3.2% | 244.3 |
| Mon 12-14 | 458 | 459.1 | 0.5832 | 445.7 | **+6.8%** | 248.8 |
| Sun 12-13 | 438 | 448.5 | 0.5837 | 435.3 | +4.3% | 243.1 |
| Sat 12-12 | 452 | 450.9 | 0.5907 | 437.7 | +4.9% | 245.9 |

**Three conclusions.** (i) **The blend is doing its job on magnitude**: m7 swings 388–458 (18.0%)
and the blended L0 swings 415.3–459.1 (10.5%). (ii) **The adopted grid is low in the range but not
at its edge**, and the band is genuinely two-sided (−3.4% to +6.8%), unlike last round's strictly
one-sided +2.8% … +5.9%; the mean of the six alternatives is +2.5%. (iii) **The deaths path is
again more stable across grids** (223.6–248.8, an 11.3% span against the D/C's own 0.5611–0.6015)
*because* the ρ reversion absorbs most of the D/C variation.

The deaths-side equivalent, holding the central case path fixed:

| `dc_target` / `φ` | ρ at +1…+4 | weekly deaths +1…+4 | `+1` vs adopted |
|---|---|---|---|
| 0.52860 / 0.48 (12-week ratio-of-sums as target) | 0.5442 / 0.5361 / 0.5322 / 0.5303 | 227.2 / 232.1 / 227.1 / 223.9 | **−0.61%** |
| 0.53102 / 0.48 (12-week mean) | 0.5454 / 0.5379 / 0.5343 / 0.5326 | 227.7 / 232.9 / 228.0 / 224.8 | −0.38% |
| **0.535 / 0.48 (adopted)** | **0.5475 / 0.5410 / 0.5379 / 0.5364** | **228.6 / 234.2 / 229.5 / 226.4** | — |
| 0.535 / 0.55 (last round's φ) | 0.5493 / 0.5429 / 0.5393 / 0.5374 | 229.3 / 235.0 / 230.1 / 226.8 | +0.33% |
| 0.535 / 0.30 | 0.5428 / 0.5373 / 0.5357 / 0.5352 | 226.6 / 232.6 / 228.5 / 225.9 | −0.86% |
| 0.545 / 0.65 | 0.5554 / 0.5518 / 0.5494 / 0.5479 | 231.9 / 238.8 / 234.4 / 231.3 | +1.45% |
| no reversion at all (ρ ≡ 0.56103) | 0.5611 × 4 | 234.2 / 242.8 / 239.4 / 236.8 | **+2.47%** |

The full span is **3.1%** on the `+1` death median — against last round's 7.9% — because `DC_NOW`
is now close to the target. **The deaths ratio has stopped being the central judgment of this
forecast; the case level has taken its place.**

---

## 5. Deliverable 3.2 — Turning points

`forecasts/all/turning_points/2026-12-22_full.csv` — **40 rows** (2 metrics × 5 events × 4
horizons). Probabilities to 2 dp, `continued_trend + any_substantial_change = 1` and
`any_substantial_change = plateau + peak_decline + reacceleration` exactly.

### 5.1 Current dynamics of *new* reported counts (each metric from its own series)

**All of this is about the curve of NEW reported confirmed counts, never the cumulative series.**

* **Cases.** Weekly new confirmed cases on the model grid, last nine weeks: **461 · 538 · 464 ·
  438 · 446 · 492 · 414 · 490 · 408**. The anchor week fell **−16.7%**. The seven growth
  estimators average **ĝ_cases = 0.96167 (−3.83%/week)** with **0 of 7 above 1**; the extreme is
  the 7-on-7 ratio at 0.8327 and the 2-, 3- and 4-week block ratios are 0.9956, 0.9842 and 0.9889.
  **Rt proxy = 0.96167^(15.4/7) = 0.9176.** Descriptive halving time 17.7 weeks. The level blend
  reads **L0 = 430.07**, which is 5.4% above the trailing week.
* **Deaths.** Weekly new confirmed deaths: **267 · 255 · 244 · 230 · 243 · 250 · 264 · 286 ·
  225**. The anchor week fell **−21.3%**. **ĝ_deaths = 0.96922 (−3.08%/week)** with **3 of 7 above
  1** (w3 1.0234, w4 1.0134, reg6 1.0125) — the decline read rests on the 7-on-7 ratio (0.7867),
  the 4-week regression (0.9767) and the post-peak average (0.9748). **Rt proxy = 0.9335.** The
  level blend reads **L0_deaths = 241.29**.
* **The two metrics have converged on direction for the first time in six rounds**, which is why
  both take the same branch and why the reported D/C barely moved (0.59066 → 0.56103) despite both
  series falling hard.

### 5.2 Operationalisation

Regimes are classified **on each path** by the *net* change at the end of `+k` against the level
now, not by the extreme touched; up-then-down is a plateau by construction, because only the
endpoint is read.

Let `c = ln(W_k / L0)` where `W_k` is the path's weekly-equivalent new count at `+k` (the block
count ÷ that block's exposure), `m_k = k·ln(ĝ)`, `P = ln(1.075) = 0.072321` (the half-width of
"net near-zero change"), `TREND_TOL = 0.040`, `STEEPER_MRG = 0.090` per week. The branch is **A**
(reference regime is a decline or near-flat) if `ln(ĝ) ≤ (P − TREND_TOL)/4 = 0.008080`, i.e.
ĝ ≤ 1.00811, else **B**.

**This round both metrics take branch A** (ĝ_cases 0.96167, ĝ_deaths 0.96922). Under branch A:

* `reacceleration` if `c > P` (more than +7.5% above today's level);
* `peak_decline` if `c ≤ m_k − 0.090k` (a decline materially steeper than the current one);
* `continued_trend` if `c ≤ min(m_k + 0.040, P)` (and above the peak bar);
* `plateau` otherwise (net near-zero change: flatter than the current decline, but not a rise).

Because the regimes are defined **on the reported series**, a reporting artifact can move a path
between them — and this round that is not hypothetical: the holiday displacement pushes `+1`
reported counts down (into `peak_decline` territory) and `+2` up (into `plateau`/`reacceleration`
territory). That is deliberate and it is the correct reading of the deliverable's definition.

### 5.3 Published probabilities, and how each follows from the Numbers distribution

**Every probability below is the share of the same 120,000 published Numbers paths that lands in
that regime.** No regime probability is typed; the independent validator re-derives all 32
boundary probabilities from the published Numbers quantiles alone and matches to within **0.0073**.

**Thresholds (weekly-equivalent, and as NEW counts at that block's exposure):**

| metric | +k | peak_decline ≤ | continued_trend ≤ | reacceleration > | published median NEW |
|---|---|---|---|---|---|
| cases | +1 | 378.0 (**488.3**) | 430.5 (**556.1**) | 462.3 (**597.3**) | 538 |
| cases | +2 | 332.2 (332.2) | 414.0 (414.0) | 462.3 (462.3) | 431 |
| cases | +3 | 292.0 (292.0) | 398.1 (398.1) | 462.3 (462.3) | 427 |
| cases | +4 | 256.6 (256.6) | 382.8 (382.8) | 462.3 (462.3) | 422 |
| deaths | +1 | 213.7 (**271.8**) | 243.4 (**309.6**) | 259.4 (**329.9**) | 290 |
| deaths | +2 | 189.3 (189.3) | 235.9 (235.9) | 259.4 (259.4) | 234 |
| deaths | +3 | 167.7 (167.7) | 228.7 (228.7) | 259.4 (259.4) | 229 |
| deaths | +4 | 148.6 (148.6) | 221.6 (221.6) | 259.4 (259.4) | 226 |

**Published probabilities:**

| metric | +k | continued_trend | any_substantial_change | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|
| cases | +1 | **0.29** | 0.71 | 0.15 | **0.29** | 0.27 |
| cases | +2 | **0.29** | 0.71 | 0.19 | 0.14 | **0.38** |
| cases | +3 | 0.31 | 0.69 | 0.20 | 0.10 | **0.39** |
| cases | +4 | 0.31 | 0.69 | 0.20 | 0.09 | **0.40** |
| deaths | +1 | 0.23 | 0.77 | 0.10 | **0.39** | 0.28 |
| deaths | +2 | 0.26 | 0.74 | 0.13 | 0.25 | **0.36** |
| deaths | +3 | 0.28 | 0.72 | 0.13 | 0.21 | **0.38** |
| deaths | +4 | 0.29 | 0.71 | 0.13 | 0.19 | **0.39** |

**Worked example, cases at `+4`.** The published `+4` weekly-equivalent distribution has median
422.1 and log-sd 0.3698. `ln(382.84/430.07) = −0.11634` and `ln(256.63/430.07) = −0.51634`; the
path median sits at `ln(422.11/430.07) = −0.01868`. So
P(continued_trend) = Φ((−0.11634 + 0.01868)/0.3698) − Φ((−0.51634 + 0.01868)/0.3698) =
Φ(−0.264) − Φ(−1.345) = 0.396 − 0.089 = **0.307 → 0.31 ✓**;
P(plateau) = Φ((0.07232 + 0.01868)/0.3698) − 0.396 = Φ(0.246) − 0.396 = 0.597 − 0.396 =
**0.201 → 0.20 ✓**; P(reacceleration) = 1 − 0.597 = **0.403 → 0.40 ✓**; P(peak_decline) =
**0.089 → 0.09 ✓**.

**Worked example, cases at `+1`, which is the holiday block.** The `+1` thresholds in NEW counts
are peak ≤ **488.3**, cont ≤ **556.1**, reac > **597.3** — the exposure factor 1.29186 inflates all
three. The published median NEW is 538, and lo40 is 492: so P(new ≤ 488) ≈ **0.29**, which is the
`peak_decline` probability. **A substantial part of that 0.29 is the holiday dip, not an epidemic
turn** — a reported `+1` block of 480 would be read by this definition as a materially steeper
decline even if the underlying curve were flat. That is stated here rather than engineered away,
because the deliverable's regimes are explicitly defined on the reported series.

### 5.4 Why the shape is what it is, and what is fragile about it

* **The big change from last round is the deaths branch flip, and it is mechanical.** Last round
  ĝ_deaths = 1.01727 put deaths in branch **B**, where `continued_trend` meant "keeps growing at
  +1.7%/week" and `peak_decline` meant "falls more than 7.5% net" — and the model, which forecast a
  reverting D/C, naturally piled 0.47–0.55 onto `peak_decline`. This round ĝ_deaths = 0.96922 puts
  deaths in branch **A**, where `continued_trend` means "keeps falling at −3.1%/week" and
  `peak_decline` means "falls *much* faster than that". **The same forward view of deaths — flat
  at ~226–234 — is now labelled `plateau`/`reacceleration` instead of `peak_decline`.** Deaths
  `peak_decline` at `+4` therefore collapses 0.55 → **0.19** and `reacceleration` rises 0.11 →
  **0.39**. No view changed; the reference regime did.
* **`reacceleration` is the modal label at `+2..+4` for both metrics, and it should be read
  carefully.** It means the weekly reported count ends more than **7.5% above the current blend
  level** — i.e. above **462** cases or **259** deaths a week. Both of those are levels this series
  printed within the last four weeks (490 cases in w/e 12-11, 492 in w/e 11-27; 286 deaths in
  w/e 12-11, 264 in w/e 12-04). Against a sawtoothing series with a `+4` predictive log-sd of 0.37,
  a ~0.40 probability of ending above a bar the series cleared twice this month is not an
  aggressive call.
* **`continued_trend` is deliberately hard to hit this round**, because ĝ is steep. Continuing at
  −3.83%/week for four weeks means **383** cases a week; the model's central path is 422. The gap
  between "what the measured regime says" and "what the model forecasts" is the whole content of
  α = 0, and it shows up here as a `continued_trend` probability stuck near 0.30 rather than the
  0.40 it reached last round.
* **What is fragile.** (i) **The deaths branch**: three of seven weekly grids would put deaths back
  in branch B, which would roughly restore last round's shape (high `peak_decline`, low
  `reacceleration`). The case branch, by contrast, is unanimous across all seven grids. (ii) **The
  `+1` holiday contamination** described above. (iii) **L0 itself**: every bar is a multiple of
  L0, so the Thursday-grid L0 of 415.3 would shift all four case bars down 3.4% and move roughly
  3–4 points of probability from `peak_decline` toward `reacceleration`.

---

## 6. Deliverable 3.3 — Spillover

`forecasts/all/spread/2026-12-22_full.csv` — **80 rows** (9 neighbours + `ANY_NEIGHBOUR`, each
2 events × 4 horizons), probabilities to 3 dp, cumulative and non-decreasing in `+k`,
`local_transmission ≤ imported_case` everywhere.

### 6.1 Mechanism

**Events.** `imported_case` = ≥1 **new officially confirmed BDBV case of any origin** reported in
that country **after the information cutoff and by `horizon_date`** — including in countries that
have had cases before (so Uganda's 20 cases and Kenya's 9 do not pre-satisfy it; a *new* confirmed
case is required). `local_transmission` = ≥1 confirmed case **acquired within the country** in the
same window.

**Hazard.** For neighbour *i*, the importation hazard by `+k` is
`Λ_i(k) = λ_U · ξ · w_i · posture_i · C_k`, where `C_k` is **the same path's cumulative new
reported DRC confirmed cases** through `+k` — so the spillover deliverable is driven by the
*identical* ensemble as Numbers, path by path (median exposure **538 / 977 / 1,411 / 1,844**, equal
to the Numbers CSV median cumulative minus the anchor). `P(imported by +k) = 1 − exp(−Λ_i(k))`.

**This functional form is externally validated.** Source 14 tested exactly this proportionality on
the 2014–16 West African epidemic and found **no significant deviation from linear scaling with the
time-varying number of source cases** (exponent 0.98, 95% CI 0.60–1.36, P = 0.86).

**λ_U, the per-source-case export rate**, is a Gamma posterior built only from what has actually
happened: `a = PRIOR_A + EARLY_DISCOUNT × UG_EVENT_DAYS + KENYA_TRANSIT_W + NIGERIA_TRANSIT_W =
0.5 + 0.03×9 + 0.5 + 0.5 = 1.770`; `b = (13,566 − 1,048) + 0.03×1,048 = 12,549.44` source-case
exposures. Mean **λ_U = 1.4104e−4 per reported DRC case**, down **2.8%** from last round's
1.4516e−4 purely because 356 more DRC cases accrued with **zero** neighbour events (ECDC 2026-12-17
confirms Uganda still 20, Kenya still 9, Nigeria declared Ebola-free on 2026-12-07). Source 14
finds the export risk per source case fell **4.6%/week** over the West African epidemic and was
**73% lower after the peak**; the Gamma posterior already produces a decay of that order
mechanically, so **no separate forward decay term is added** — adding both would double-count.
`ξ ~ LogNormal(0, 0.35²)` is a shared over-dispersion factor, which is also the **dependence
assumption** for `ANY_NEIGHBOUR` (see §6.4).

### 6.2 Corridor weights, and how the DRC trajectory near each border enters

| neighbour | `w_i` | change | posture | reasoning |
|---|---|---|---|---|
| Uganda | **1.000** | held | **0.94** (was 0.90) | Reference corridor. Borders **both** main blocs (Ituri and Nord-Kivu), so the composition shift leaves it unchanged. Seven in-repo points of entry, ~4,357 mean daily pre-restriction passengers (source 5). The only neighbour with a cases record in this outbreak (20, last new case 2026-06-21). Posture decayed a fourth time: ECDC 2026-12-17 again describes only *exit* screening at Kinshasa and Entebbe and says nothing about Uganda's entry measures, which are now six weeks stale; silence is not evidence of removal, so it does not jump to 1.00. |
| South Sudan | **0.240** | **↓ from 0.255** | 1.08 | Faces Ituri's north and Haut-Uélé (Dungu is named in WHO DON618). Those blocs' share of new cases fell from ~50% to **41.6%**, hence the cut. Posture > 1 retained: Africa CDC singled South Sudan out among ten at-risk countries (source 18), and its surveillance capacity is the weakest on the frontier. |
| Rwanda | **0.205** | **↑ from 0.195** | 1.05 | Borders **Nord-Kivu**, now **58.4%** of new cases (was 49.5%). Also carries Epistorm's air-hub ranking (source 12: Rwanda, Tanzania and Kenya together ≈54% of relative importation risk). Posture > 1 for the Goma–Gisenyi crossing volume. |
| Central African Republic | **0.115** | **↓ from 0.120** | 1.00 | Faces Bas-Uélé and Nord Ubangi, which added **1 case in three weeks**. |
| Burundi | **0.066** | **↑ from 0.062** | 1.00 | Second-order beneficiary of the Nord-Kivu/Sud-Kivu axis. |
| Republic of the Congo | 0.055 | held | 1.00 | No active transmission on that frontier; river/Kinshasa corridor only. |
| Tanzania | 0.040 | held | 1.00 | Epistorm air-hub ranking, but Nord-Kivu does **not** border Tanzania — Sud-Kivu does, with 3 cumulative cases. |
| Zambia | 0.028 | held | 1.00 | Remote from all active blocs. |
| Angola | 0.022 | held | 1.00 | Remote from all active blocs. |

**How the DRC trajectory (3.1, 3.2) enters each neighbour.** Two channels, and both are explicit.
(i) **Level**: every neighbour's hazard is proportional to the *same path's* cumulative new DRC
cases, so a path on which DRC reaccelerates raises every neighbour's probability together. The
regime-conditional table makes this visible — median four-week cumulative new DRC cases and
Uganda's conditional importation probability by regime:

| cases regime at `+4` | share of paths | median 4-week cumulative new DRC cases | P(Uganda imported by `+4` | regime) |
|---|---|---|---|---|
| `peak_decline` | 0.091 | 1,396 | **0.163** |
| `continued_trend` | 0.305 | 1,630 | 0.180 |
| `plateau` | 0.203 | 1,830 | 0.201 |
| `reacceleration` | 0.401 | 2,154 | **0.229** |
| **all paths** | 1.000 | **1,844** | **0.202** |

(ii) **Geography**: `w_i` is re-derived from the bloc composition that §3.5 feeds into Numbers, so
the two deliverables cannot disagree about where the outbreak is. This round that channel moved for
the first time in a month, and it moved *against* South Sudan and *toward* Rwanda.

**The countervailing measurement.** ECDC reports **69 of 178 health zones** affected at
2026-12-15 — **identical** to 2026-11-26. Three weeks with no new health zone, while the internal
composition shifted hard, is a genuine containment signal at the frontier. It is why no weight is
raised by more than 5%, and why `ANY_NEIGHBOUR` ends up essentially unchanged despite a longer `+1`
block and a larger case exposure.

### 6.3 Local transmission

`P(local | imported)` is modelled as `Q_i` × the share of that country's imported-case hazard that
has had time to generate and confirm a secondary case by `+k`. The delay from an index case's
confirmation in DRC to a *confirmed secondary* case abroad is drawn as
Gamma(mean 15.4 d, sd 9.3) + Gamma(mean 5 d, sd 3) — the generation interval plus
secondary-case confirmation. The resulting `A[j][k]` matrix (share of block-*j* importations that
could show local transmission by `+k`) has first row **[0.014, 0.165, 0.464, 0.724]**: an
importation seeded in the `+1` block has only a **1.4%** chance of producing a *confirmed* local
case by the end of that same block.

`Q_i` (onward-transmission probability given an importation, reflecting preparedness): Uganda
**0.22** (the only neighbour with a demonstrated record — 15 imported, 5 local, i.e. secondary
transmission did occur, but it was contained in six weeks), Rwanda 0.26, Tanzania 0.34, Zambia
0.36, Angola 0.38, Burundi 0.45, Republic of the Congo 0.47, CAR **0.55**, South Sudan **0.55**.

The product of a small importation probability and a small, slow conditional transmission
probability is why **every published local-transmission probability is ≤ 0.006**.

### 6.4 Published probabilities, ANY_NEIGHBOUR and the bounds

**imported_case** (cumulative, non-decreasing):

| neighbour | +1 | +2 | +3 | +4 | last round `+4` |
|---|---|---|---|---|---|
| Uganda | 0.068 | 0.116 | 0.161 | **0.202** | 0.201 |
| South Sudan | 0.019 | 0.035 | 0.050 | **0.065** | 0.069 |
| Rwanda | 0.018 | 0.030 | 0.043 | **0.054** | 0.054 |
| Central African Republic | 0.009 | 0.016 | 0.023 | **0.030** | 0.031 |
| Burundi | 0.005 | 0.010 | 0.013 | **0.017** | 0.017 |
| Republic of the Congo | 0.004 | 0.007 | 0.010 | **0.014** | 0.015 |
| Tanzania | 0.003 | 0.006 | 0.008 | **0.011** | 0.010 |
| Zambia | 0.002 | 0.004 | 0.005 | **0.007** | 0.007 |
| Angola | 0.002 | 0.003 | 0.004 | **0.006** | 0.006 |
| **ANY_NEIGHBOUR** | **0.121** | **0.199** | **0.266** | **0.323** | 0.326 |

**local_transmission**: Uganda 0.000 / 0.001 / 0.003 / **0.006**; South Sudan 0.000 / 0.000 /
0.001 / **0.001**; Rwanda 0.000 / 0.000 / 0.000 / **0.001**; every other neighbour **0.000** at all
four horizons; **ANY_NEIGHBOUR 0.000 / 0.001 / 0.003 / 0.008**.

**The dependence assumption, stated and justified.** Neighbours are **positively dependent**, for
two explicit reasons: they share the **same DRC trajectory** (the same simulated path supplies
`C_k` to all nine) and the **same over-dispersion draw** `ξ ~ LogNormal(0, 0.35²)`, which
represents common unmodelled factors (a surge in cross-border movement, a shared harvest/holiday
travel season, a common change in screening posture). Given those two shared factors the
country-specific events are conditionally independent. Positive dependence makes
`P(≥1)` **smaller** than the independence product would give, which is why `ANY` sits strictly
below the sum.

**Bounds check** (`max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)`):

| event | +k | max_i | **ANY** | Σ_i | holds? |
|---|---|---|---|---|---|
| imported | +1 | 0.068 | **0.121** | 0.130 | ✓ |
| imported | +2 | 0.116 | **0.199** | 0.227 | ✓ |
| imported | +3 | 0.161 | **0.266** | 0.317 | ✓ |
| imported | +4 | 0.202 | **0.323** | 0.406 | ✓ |
| local | +4 | 0.006 | **0.008** | 0.008 | ✓ |

### 6.5 Drivers I could not assess

* **Cross-border movement volumes for eight of the nine neighbours.** The repo measures only the
  DRC→Uganda corridor (source 5). Every other `w_i` rests on adjacency to the active blocs plus the
  two published rankings (Epistorm's air-travel model, source 12; CMMID's land-adjacency finding,
  source 14). This is the largest single unassessed driver in this deliverable.
* **Neighbour-side surveillance sensitivity.** `imported_case` is a *reported* event. A neighbour
  with weak detection has a lower *reported* probability for the same true risk. `Q_i` conflates
  onward-transmission potential with detection capacity, and the two cannot be separated from the
  available data.
* **Current border posture for seven of nine neighbours.** Only Uganda (entry screening, six weeks
  stale), South Sudan (singled out as at-risk) and the general "keep borders open" decision are on
  record. The posture multipliers for the other six are 1.00 by default, not by measurement.
* **Sub-provincial location within Nord-Kivu.** The composition is provincial. Nord-Kivu's
  frontier-facing health zones (Goma, Rutshuru, Beni) matter far more for Rwanda and Uganda than its
  interior ones, and the data do not resolve this. With Nord-Kivu now 58% of new cases, this is a
  materially larger gap than it was a month ago.
* **Holiday cross-border travel.** The `+1` and `+2` blocks span a period of elevated family travel
  in the region. The holiday mechanism of §3.8 prices its effect on *reporting*, not on *movement*;
  the movement effect would push spillover probabilities **up** and is not in the model.

---

## 7. Deliverable 3.4 — Underreporting (present-state nowcast, keyed to 2026-12-18)

`forecasts/all/underreporting/2026-12-22_full.csv` — **6 rows** (3 quantities × 2 metrics), no
horizon columns.

### 7.1 The quantity

The share of **true** cases (by symptom onset) and **true** deaths (by date of death) **up to the
anchor** that is **never** reported as confirmed. Reports still pending are **not** underreporting;
they belong to §8. So this is a *cumulative, ever-reported* quantity, and roughly **45%** of the
reported cumulative count accrued before 1 September (6,100 / 13,566) and **77%** before
1 November (10,467 / 13,566) — which caps how fast it can move.

### 7.2 Signals triangulated

**What moved it this round (one signal, and it is a measurement, not a wording change).**
ECDC's 2026-12-17 update reports **74.4%** of identified case contacts under follow-up. The last
numeric value was **85.1%** (2026-11-26); the 2026-12-10 update replaced the number with the
qualitative "gaps in epidemiological information and limited follow-up of contacts", which last
round was read as a soft downgrade. **It was not soft: contact follow-up has fallen 10.7
percentage points in three weeks, a 12.6% relative fall.** Cases found through contact follow-up
are found fastest and most completely, and this is the only quantitative ascertainment indicator
published for this outbreak.

**In-repo signals agree this round** (they disagreed last round): the confirmation yield fell
**0.0672 → 0.0527** per isolation-day (−21.6%) while the isolation census **rose** 1,041.9 →
1,105.3; confirmations fell 490 → 408; resolutions collapsed 436 → 325 and recoveries 150 → 100.

**External estimates, unchanged and still an order of magnitude apart** (sources 12, 13):
Epiforecasts **3.0–10.2×** (13 Jun), Imperial **1.2–2.4×** (16 May), Epistorm **1.16× (0.4–2.7)**
(~16 May), Africa CDC **"30–40% of cases detected"** in August (**2.5–3.3×**), with the current
detected proportion described as **unknown**.

**Counterweights, unchanged and unresolved:** >80% of new cases arise outside known contact lists
and >65% of deaths are community deaths (source 18); $1.3bn of $2.9bn pledged released; ECDC
2026-12-17 repeats that the outbreak "is likely larger than reported, in cases and affected areas".

**Signals I could not assess:** the suspected-case columns are frozen (`suspected_cases` last
updated 2026-08-04, `suspected_deaths` 2026-07-11), so **suspected cases never tested** cannot be
measured from the repo at all; no community-death share has been published since the 67%/
>65% figures of September–November; no care-seeking or access survey is available; and no
province-level ascertainment estimate exists, so the fact that ascertainment almost certainly
differs between Ituri and Nord-Kivu is priced only as dispersion.

**How big a move is justified.** 0.575 → **0.560** is a factor of 1.74 → **1.79**, a 2.9% move —
the right order for a 12.6% relative deterioration in one indicator over a period covering ~10% of
the cumulative count. **`R_LOGIT_SD` is NOT widened again** (held at 0.720): the external estimates
are unchanged and the published 90% interval on `underreporting_factor` already spans **1.24–3.56**,
overlapping three of the four. **`R_DEATHS_MED` is HELD at 0.742**: the death share of resolutions
rose to a series high and the reported D/C fell only because cases fell, so the death net is
catching at least as much as before. `DELTA_SD` held at 0.310.

### 7.3 One distribution, three monotone transforms

One reporting-rate distribution is drawn on the logit scale with **antithetic pairs** (both driving
variates in ±z pairs), so the empirical distribution is exactly symmetric about
`logit(R_CASES_MED)` for cases and about `logit(R_CASES_MED) + DELTA_M` for deaths, and the
published medians are **exactly** 0.560 and 0.742 with no Monte-Carlo error:

* `r_cases = expit( logit(0.560) + 0.720·z )`
* `r_deaths = expit( logit(0.560) + DELTA_M + 0.310·w )`, `DELTA_M = logit(0.742) − logit(0.560) =
  1.056390 − 0.241162 = 0.815228`

The two derived quantities are computed **from the rounded, published reporting rate**, so a reader
can take any published `reporting_rate` and reproduce the mirrored `underreporting_rate` and
`underreporting_factor` to the last digit:

| metric | quantity | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| cases | reporting_rate | 0.281 | 0.439 | **0.560** | 0.674 | 0.806 |
| cases | underreporting_rate | 0.194 | 0.326 | **0.440** | 0.561 | 0.719 |
| cases | underreporting_factor | 1.24 | 1.48 | **1.79** | 2.28 | 3.56 |
| deaths | reporting_rate | 0.442 | 0.629 | **0.742** | 0.830 | 0.912 |
| deaths | underreporting_rate | 0.088 | 0.170 | **0.258** | 0.371 | 0.558 |
| deaths | underreporting_factor | 1.10 | 1.20 | **1.35** | 1.59 | 2.26 |

**Coherence of the transforms** (bounds swap sides, medians map to medians):
`underreporting_rate` lo90 = 1 − `reporting_rate` hi90 = 1 − 0.806 = **0.194** ✓;
`underreporting_factor` lo90 = 1 / 0.806 = **1.24** ✓; median 1 / 0.560 = 1.7857 → **1.79** ✓;
hi90 = 1 / 0.281 = 3.559 → **3.56** ✓. Deaths: 1 − 0.912 = **0.088** ✓, 1/0.912 = **1.10** ✓,
1/0.742 = 1.3477 → **1.35** ✓, 1/0.442 = 2.262 → **2.26** ✓.

**Level check.** `r_C / r_D = 0.560 / 0.742 = 0.75472`, so the implied **true** cumulative CFR is
6,800 / 13,566 × 0.75472 = 0.50125 × 0.75472 = **0.37830** — inside the BDBV historical band
(0.30–0.50; source 18), inside Epiforecasts' own CFR interval of 0.28–0.61 (source 12), and between
the 2007 Uganda under-ascertainment-adjusted figure (0.25) and the 2012 DRC broad-definition one
(0.47). It moves only **0.0012** from last round, which is what a coherent small revision should do.

---

## 8. Deliverable 3.5 — Late reporting (cohort week 2026-12-14 … 2026-12-20)

`forecasts/all/future_underreporting/2026-12-22_full.csv` — **18 rows** (9 per metric).

### 8.1 The quantity and the construction

The cohort is cases **by symptom onset** and deaths **by date of death** in the 7 days ending
`current_week_ending` = **2026-12-20**, restricted to those that **will eventually be reported as
confirmed** — the recoverable delay only. Never-reported cases and deaths belong to §7.

**Frame note.** `current_week_ending` is **two days beyond the anchor** (last round it was one), so
the cohort's last two days (2026-12-19 and 12-20) are **not observed** in the series — and 12-19 is
a day on which a sitrep exists whose confirmed-count cells could not be extracted at all (§3.1).
Their contribution is projected from each metric's own trend (ĝ_cases → −0.5555%/day,
ĝ_deaths → −0.4472%/day), giving mean cohort ages of **3.022 d** (cases) and **3.018 d** (deaths)
measured from `current_week_ending`.

**Delay mixtures**, each a three-component Gamma mixture:

| | component | weight | mean (d) | sd (d) | change |
|---|---|---|---|---|---|
| **cases** | live case-finding: onset → alert → sample → sitrep | 0.545 | **8.6** | 4.6 | **slowed from 7.8** |
| | detection at or after death | 0.330 | 12.6 | 5.5 | held |
| | retrospective case-finding / reconciliation | 0.125 | 45.0 | 30.0 | held |
| **deaths** | death in care of an already-confirmed case | **0.305** | 2.0 | 1.3 | **cut from 0.315** |
| | community death needing post-mortem confirmation | **0.640** | 5.8 | 3.4 | **raised from 0.630** |
| | retrospective reconciliation | 0.055 | 35.0 | 25.0 | held |

The case mixture has mean **14.47 d**, reaches 50% at day **10.1** and 90% at day **25.3**; the
death mixture has mean **6.25 d**, 50% at day **4.0** and 90% at day **10.9**.

**Why the case live arm is slowed 7.8 → 8.6 d.** All three in-repo pipeline signals reversed and
now agree: the isolation census rose (implied residence time 14.9 → **19.0 d**), the confirmation
yield fell **21.6%**, and confirmations themselves fell 490 → 408. The arm is slowed by **10.3%**,
much less than the 27% the residence time moved, because residence time conflates delay with
ascertainment and one week of a sawtoothing series should not move a delay distribution by a
quarter.

**Why the death in-care weight is cut.** Resolutions collapsed 436 → **325** and recoveries 150 →
**100**: far fewer people left the care pipeline at all, so fewer of the week's deaths can have
been in-care deaths. The counter-signal — death share of resolutions at a series-high 0.692 — is
pushed up by the collapse in recoveries, so the move is kept to one percentage point.

**`SHARED_LOGSD` raised 0.22 → 0.26**, the widest it has been, for three new reasons: two of the
cohort's seven days are beyond the anchor (one of them unextractable); the standing warning that
nowcasts of this family fail when reported incidence changes abruptly is live again (weekly cases
414 → 490 → 408, deaths 264 → 286 → 225, against +2.7%/−3.6% last round); and the case-pipeline
signals reversed direction between rounds, which is itself evidence that the delay distribution is
less stable than a point estimate implies. `COMP_LOGSD` 0.12 and `DIR_CONC` 50.0 held.

**New: the holiday arrival lag.** The cohort's reports arrive during 2026-12-21 … 12-27 (the `+1`
week, containing Christmas) and 12-28 … 01-03 (the `+2` week, containing New Year). A calendar
slowdown does not change *whether* a report arrives, only *when*, so it is implemented as a **lag
on the evaluation time of the survival function**, not as a change to the delay mixture:
`still_unreported` at `+k` is evaluated at `7k − HOL_LAG_k` days instead of `7k`, with
`HOL_LAG_1 ~ max(0, min(5, N(1.8, 1.5)))` days for cases and `N(1.2, 1.2)` for deaths,
`HOL_LAG_2 = 0.35 × HOL_LAG_1`, `HOL_LAG_3 = HOL_LAG_4 = 0`. Cases get the larger lag because the
case pipeline is the laboratory-dependent one; deaths, dominated by community deaths confirmed
locally, get about two-thirds of it. **This construction keeps every scenario-level identity
exact** — it is still one monotone survival curve read at four increasing times — and keeps
`still_unreported` non-increasing in k, while `HOL_LAG_4 = 0` means the four-week figure is
unaffected, which is right: a holiday defers reports by days, not by a month.

**Identities.** On every one of the 60,000 scenarios,
`unreported_this_week = Σ_k late_report_+k + still_unreported_+4` and
`still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j`. Measured maximum absolute
error over sampled scenarios: **1.25e−16** (floating-point only). Quantiles are then read off the
scenario distribution, so the identities hold only **approximately** for the published medians —
0.926 against 0.280 + 0.375 + 0.118 + 0.032 + 0.078 = 0.883 (gap **0.043**) for cases, and 0.639
against 0.618 (gap **0.021**) for deaths. That gap is the medians-of-sums vs sums-of-medians
artefact and is expected. At **every** quantile level, `still_unreported` is non-increasing in k
and ≤ `unreported_this_week` — enforced in the script and re-verified by the validator.

### 8.2 Published medians

| metric | quantity | horizon | median | change vs last round |
|---|---|---|---|---|
| cases | unreported_this_week | 0 | **0.926** | 0.903 → 0.926 |
| cases | late_report_fraction | +1 | **0.280** | 0.415 → 0.280 |
| cases | late_report_fraction | +2 | **0.375** | 0.270 → 0.375 |
| cases | late_report_fraction | +3 | **0.118** | 0.093 → 0.118 |
| cases | late_report_fraction | +4 | **0.032** | 0.031 → 0.032 |
| cases | still_unreported_fraction | +1 | **0.642** | 0.485 → 0.642 |
| cases | still_unreported_fraction | +2 | **0.231** | 0.206 → 0.231 |
| cases | still_unreported_fraction | +3 | **0.113** | 0.112 → 0.113 |
| cases | still_unreported_fraction | +4 | **0.078** | 0.078 → 0.078 |
| deaths | unreported_this_week | 0 | **0.639** | 0.640 → 0.639 |
| deaths | late_report_fraction | +1 | **0.439** | 0.493 → 0.439 |
| deaths | late_report_fraction | +2 | **0.132** | 0.088 → 0.132 |
| deaths | late_report_fraction | +3 | **0.018** | 0.015 → 0.018 |
| deaths | late_report_fraction | +4 | **0.007** | 0.007 → 0.007 |
| deaths | still_unreported_fraction | +1 | **0.185** | 0.137 → 0.185 |
| deaths | still_unreported_fraction | +2 | **0.050** | 0.047 → 0.050 |
| deaths | still_unreported_fraction | +3 | **0.030** | 0.030 → 0.030 |
| deaths | still_unreported_fraction | +4 | **0.022** | 0.022 → 0.022 |

### 8.3 Reading, and the signals that could not be assessed

* **The holiday lag is visible and is exactly where it should be.** For cases, `late_report_+1`
  falls 0.415 → **0.280** and `late_report_+2` rises 0.270 → **0.375**; `still_unreported_+1` rises
  0.485 → **0.642**. By `+3` and `+4` the two rounds are identical to the third decimal
  (0.113 / 0.078 against 0.112 / 0.078), because `HOL_LAG_3 = HOL_LAG_4 = 0`. **The deferral is a
  within-window redistribution, not a change in how much is ultimately recovered** — which is the
  whole claim being made about a calendar effect.
* **Deaths move the same way but by much less** (`late_report_+1` 0.493 → 0.439), because the death
  pipeline is faster (50% by day 4.0) and less laboratory-dependent, so a two-day lag bites less.
* **Right-truncation magnitude.** With a cohort mean age of 3.0 days and a case mixture that
  reaches 50% only at day 10.1, **92.6%** of the cohort's eventually-reported cases were not yet
  reported at `current_week_ending`. For deaths, with 50% by day 4.0, it is **63.9%**. This is why
  the most recent week of the reported case series is always an underestimate of its own cohort,
  and it is the single largest reason not to read the 408 of w/e 12-18 as a level (§9.4).
* **Signals I could not assess.** (i) **No line-list, so no direct delay measurement** — the repo
  publishes cumulative national counts only; every delay parameter is inferred from the isolation
  census, the confirmation yield and the resolution accounting. (ii) **No distinction between a
  *reporting* delay and a *date-reassignment* delay** — when a case is later re-dated to its true
  onset, that changes the cohort retrospectively, and the 45-day retrospective arm is a crude
  stand-in. (iii) **No provincial delay split**, though rural low-density zones are known to
  backfill more slowly (source 17), and Nord-Kivu's share of new cases just rose 9 points. (iv) **No
  measurement at all of this pipeline's actual behaviour over a Christmas period** — there has never
  been one in this series — so the holiday lag rests on a two-point in-repo holiday experiment and a
  general methodological statement (source 10). This is the weakest-evidenced parameter in the whole
  set, and it is sized accordingly (median 1.8 days for cases).

---

## 9. Cross-deliverable coherence

### 9.1 Numbers ↔ turning points

**Mechanically identical inputs.** The regime probabilities are not modelled separately: each of
the **same 120,000 published paths** is classified by its weekly-equivalent new count at `+k`
against `L0` and the branch rule, and the path weights are summed. The median is never classified
on its own. The independent validator reconstructs all 32 boundary probabilities **from the
published Numbers quantiles alone**, by linear interpolation of the empirical CDF, and matches to
within **0.0073** — which is the strongest possible statement that the two files are the same
object.

**And the reconciliation is visible in the numbers.** The `+1` case `peak_decline` bar is
**488.3 new cases**; the published `+1` row puts `lo50` (the 25th percentile) at **479** and
`lo40` (the 30th) at **492**, so linear interpolation of the published CDF at 488.3 gives
0.25 + 0.05 × (488.3 − 479)/(492 − 479) = **0.286 → 0.29** ✓ — exactly the published
`peak_decline` probability, read straight off the row
`2026-12-22,…,cases,new,+1,…,401,430,449,465,479,492,…`.

**The holiday mechanism is in both.** It depresses `+1` reported counts and lifts `+2`, so it moves
probability toward `peak_decline` at `+1` (0.29) and toward `plateau`/`reacceleration` at `+2`
(0.19 / 0.38). §5.3 says so explicitly rather than hiding it, because the deliverable's regimes are
defined on the **reported** series.

### 9.2 Numbers ↔ underreporting

**The numbers forecast *reported* counts, so ascertainment enters them only through *changes* in
reporting over the window.** §4.5 states the assumption: **ascertainment is stable in expectation**
over 2026-12-19 … 2027-01-17, with two-sided uncertainty (the 14% reporting-shock mixture and the
holiday term). §7's *level* revision — the case reporting rate from 0.575 to 0.560 — therefore has
**no effect on any of the 16 Numbers rows**, because a level shift constant over the window cancels
out of a forecast of reported counts. That is the correct relationship, and it is why the two
deliverables can move in apparently different directions without contradiction.

**The reported death-to-case relationship is kept consistent with the two metrics' different
ascertainment.** The model's ρ governs the **reported** D/C; §7 says deaths are ascertained far
better than cases (r_D = 0.742 against r_C = 0.560, ratio 0.75472). Combining them:

| | reported D/C of the published medians | implied **true** CFR (× 0.75472) |
|---|---|---|
| anchor (cumulative) | 0.50125 | **0.37830** |
| `+1` | 290 / 538 = 0.5390 | 0.4068 |
| `+2` | 234 / 431 = 0.5429 | 0.4098 |
| `+3` | 229 / 427 = 0.5363 | 0.4048 |
| `+4` | 226 / 422 = 0.5355 | 0.4042 |
| cumulative at `+4` | 7,800 / 15,410 = 0.50616 | 0.38201 |

Every implied true CFR sits inside the BDBV band of 0.30–0.50 and inside Epiforecasts' 0.28–0.61.
**Implied true weekly flows at the anchor**: cases 430.07 / 0.560 = **768/week**, deaths
241.29 / 0.742 = **325/week**, flow CFR **0.4234**; using the 12-week ratio-of-sums D/C of 0.52860
instead of the elevated current ratio gives **0.3989**. Both are above the cumulative 0.3783,
consistent with a reported D/C that is currently above its own 12-week mean, and both remain inside
the historical band — so the three deliverables do not require an implausible severity anywhere.

### 9.3 Late reporting ↔ underreporting

**The two partition the missing reports**: §7 covers reports that **never** arrive, §8 the delay
among reports that **do**. The product gives the share of the cohort's **true** cases and deaths
reported by `+k`, assuming the cohort's ascertainment matches §7's cumulative rate:

| metric | `r` (§7 median) | `+1` | `+2` | `+3` | `+4` | ceiling (`r`) | never reported |
|---|---|---|---|---|---|---|---|
| cases | 0.560 | **0.200** | **0.431** | **0.497** | **0.516** | 0.560 | 0.440 |
| deaths | 0.742 | **0.605** | **0.705** | **0.720** | **0.726** | 0.742 | 0.258 |

Arithmetic: cases `+1` = 0.560 × (1 − 0.642) = 0.560 × 0.358 = **0.2005** ✓; `+4` = 0.560 ×
(1 − 0.078) = 0.560 × 0.922 = **0.5163** ✓. Deaths `+1` = 0.742 × (1 − 0.185) = **0.6047** ✓;
`+4` = 0.742 × 0.978 = **0.7257** ✓.

**Is it plausible?** Yes, and the holiday makes the `+1` figure notably worse than last round's
(0.575 × (1 − 0.485) = 0.296 → **0.200** for cases), which is the intended reading: **four weeks after a cohort week that
begins immediately before Christmas, only about half of its true cases and about three-quarters of
its true deaths will ever have been reported as confirmed, and only a fifth of its true cases will
have been reported within one week.** Both curves rise steeply then flatten well below 1, with the
flattening level set by §7 and the shape by §8 — which is exactly the partition the two
deliverables are supposed to express. The case curve's `+3`→`+4` gain is only 0.019, i.e. the
45-day retrospective arm, while the death curve is essentially complete by `+2`.

### 9.4 Late reporting ↔ numbers

**The two must assume the same backlog arrival, and they do.** §8 says **92.6%** of the cohort week
2026-12-14 … 12-20 was not yet reported at `current_week_ending`, and that **28.0%** of it arrives
during the week ending 2026-12-27 — which is inside the Numbers `+1` block (2026-12-19 … 12-27).
Those late arrivals are **part of** the `+1` reported count: the Numbers model forecasts the
**reported** series, which is onset-cohorts smeared by exactly this delay distribution, so no
separate backlog term is added. Adding one would double-count.

**Reading the recent dip in light of §8 — this is the round where it matters most.** The anchor
week reads **408** confirmed cases, 16.7% below the week before. §8 says the most recent week of a
reported series is systematically short of its own cohort, and the Friday-grid m7 is the estimator
most exposed to that. This is one of the three reasons the level blend holds m7 at 0.60 rather than
going further toward it, and the reason `L0_cases` is placed at **430.07**, 5.4% above the trailing
week. **The arithmetic cross-check**: if the 408 week were short by the same proportion as every
other recent week, it would not be short *relative* to them — so what §8 licenses is not a level
correction but a refusal to over-weight the newest week, which is what the blend does.

**The holiday assumption is identical in both.** §3.8 defers **2.5%** of the `+1` block's reported
counts into `+2` with 75% recovery; §8 defers the cohort's arrivals by a median **1.8 days** at
`+1` with 35% of that persisting into `+2` and none by `+3`. Both say the same thing — the
Christmas week under-reports and the New Year week catches up — and both are count-conserving. The
`+2` consequences line up: Numbers lifts the `+2` weekly-equivalent from 426.1 to **432.9**
(+1.6%), and §8 lifts `late_report_+2` from 0.270 to **0.375**.

### 9.5 Spillover ↔ the rest

* **Same anchor, same ensemble.** The spillover hazard is driven by the *same* simulated paths as
  Numbers: the median cumulative new DRC cases over the four blocks is **538 / 977 / 1,411 /
  1,844**, equal to the Numbers CSV median cumulative minus the anchor **to the unit**.
* **Same hotspot read.** The corridor weights are re-derived from the **same** provincial
  composition that §3.5 feeds into the Numbers bloc mechanism (Nord-Kivu 58.4%, Ituri 37.0%, other
  4.6% of new cases). Numbers and Spillover therefore cannot disagree about where the outbreak is.
  This round that mattered: the same measurement that raised the Nord-Kivu bloc's weight in Numbers
  (and, through its higher provincial CFR, supported `DC_TARGET` in §3.3) raised Rwanda's and
  Burundi's corridor weights and cut South Sudan's and CAR's.
* **The DRC trajectory enters each neighbour explicitly**, and §6.2 publishes the conditional
  table: Uganda's `+4` importation probability runs **0.163** on `peak_decline` paths, **0.180** on
  `continued_trend`, **0.201** on `plateau` and **0.229** on `reacceleration`, against **0.202**
  unconditionally — a 40% spread across the regimes of §5, driven entirely by the cumulative-case
  exposure those regimes imply.
* **Containment at the frontier is read the same way everywhere.** ECDC's unchanged **69 of 178**
  health zones is used in §6.2 to cap the weight moves, and in §4.5 as one of the three
  intervention findings; it is not used as a signed downward force on reported counts, because
  geographic stability and incidence are different quantities.
* **Underreporting enters spillover only through the denominator, and consistently.** λ_U is
  calibrated per **reported** DRC case and applied to **reported** DRC cases, so §7's ascertainment
  level cancels on both sides. If the true case count is 1.79× the reported one (§7), then the true
  per-*infection* export rate is 1.79× smaller than λ_U — but the published probabilities, which are
  about *reported* events in neighbours, are unchanged. Stated here so the two cannot be read as
  inconsistent.

---

## 10. Self-check

| check | result |
|---|---|
| **Numbers** 16 rows, header exact | ✓ |
| intervals ascending at all 19 levels, non-negative integers | ✓ |
| `+1` cumulative = anchor + `+1` new at **all 19** quantiles, both metrics | ✓ (13,566 + 401 = 13,967 … 13,566 + 726 = 14,292; 6,800 + 192 = 6,992 … 6,800 + 431 = 7,231) |
| cumulative ≥ anchor and non-decreasing across horizons at every quantile | ✓ |
| **Turning points** 40 rows, header exact, 2 dp | ✓ |
| `continued_trend + any_substantial_change = 1` at all 8 metric×horizon cells | ✓ |
| `any_substantial_change = plateau + peak_decline + reacceleration` | ✓ |
| probabilities re-derived from the published **Numbers** quantiles alone | ✓ max gap **0.0073** over all 32 boundaries |
| regimes defined on **new** cases / **new** deaths, each from its own series | ✓ (§5.1) |
| non-monotone across horizons where the mechanism implies it | ✓ (cases `peak_decline` 0.29 → 0.14 → 0.10 → 0.09) |
| **Spillover** 80 rows, header exact, 3 dp | ✓ |
| non-decreasing in `+k`, `local ≤ imported` everywhere | ✓ |
| `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` at all 8 event×horizon cells | ✓ (§6.4) |
| dependence assumption stated and justified | ✓ (§6.4: shared DRC path + shared ξ) |
| **Underreporting** 6 rows, header exact, no horizon columns, rates 3 dp / factor 2 dp | ✓ |
| coherent monotone transforms, bounds swapped, medians map to medians | ✓ (§7.3) |
| **Late reporting** 18 rows, header exact, 3 dp, fractions ∈ [0,1] | ✓ |
| scenario identities exact | ✓ max abs error **1.25e−16** |
| `still_unreported` non-increasing in k and ≤ `unreported_this_week` at **every** quantile | ✓ |
| **shared-frame columns identical across all five CSVs** | ✓ `forecast_date` 2026-12-22, `anchor_date` 2026-12-18, `days_from_anchor` 9/16/23/30, `horizon_date` 2026-12-27 / 2027-01-03 / 2027-01-10 / 2027-01-17, `current_week_ending` 2026-12-20, `horizon_week_ending` = `horizon_date` |
| every current-outbreak national figure traces to an in-repo file | ✓ sources 1–4 |
| every web input cited with URL and date | ✓ §1.2 |
| every CSV value traceable to the method | ✓ §4.1/§4.2 (Numbers), §5.2/§5.3 (turning points), §6.1–§6.4 (spillover), §7.3 (underreporting), §8.1/§8.2 (late reporting) |

**Validator**: `python3 -I reasoning/code/all_forecast_validate_2026-12-22.py` → **ALL CHECKS
PASS** (547 individual assertions).
