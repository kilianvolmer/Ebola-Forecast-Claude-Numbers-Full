# 2026 Bundibugyo virus disease outbreak — DR Congo — complete forecast set

**forecast_date 2026-12-15 · information cutoff 2026-12-15T00:00Z · anchor 2026-12-12
(cases 13,210 / deaths 6,598)**

Five deliverables, one shared frame, one pass:

| deliverable | file | rows |
|---|---|---|
| 3.1 Numbers | `forecasts/all/numbers/2026-12-15_full.csv` | 16 |
| 3.2 Turning points | `forecasts/all/turning_points/2026-12-15_full.csv` | 40 |
| 3.3 Spillover | `forecasts/all/spread/2026-12-15_full.csv` | 80 |
| 3.4 Underreporting | `forecasts/all/underreporting/2026-12-15_full.csv` | 6 |
| 3.5 Late reporting | `forecasts/all/future_underreporting/2026-12-15_full.csv` | 18 |

## 0. Headline

**The two metrics have come back together.** On the model's weekly grid (weeks ending on the
anchor's weekday, Saturday) the last five weekly levels are **456 · 445 · 497 · 440 · 452** for
confirmed cases and **245 · 242 · 246 · 276 · 266** for confirmed deaths. Cases rose **2.7%**
in the anchor week, deaths fell **3.6%** — the smallest pair of week-on-week moves in six weeks,
after a round in which they moved 24 percentage points apart in opposite directions. The seven
growth estimators now read **ĝ_cases = 0.99550 (−0.45%/week, 2 of 7 above 1, Rt proxy 0.9901)**
and **ĝ_deaths = 1.01727 (+1.73%/week, 5 of 7 above 1, Rt proxy 1.0384)**. The reported weekly
D/C fell from its series high of 0.62727 to **266/452 = 0.58850**, but the *blended* `DC_NOW` is
**0.59066**, marginally **higher** than last round's 0.58769, because every deaths estimator is
elevated while the case estimators are flat.

**The anchor is a Saturday again**, so the frame repeats last round's shape: `days_from_anchor`
8/15/22/29, an **eight-day `+1` block** (2026-12-13 … 12-20) containing two Sundays, with
metric-specific exposures of **1.14734 weeks for cases** and **1.13598 for deaths**, and a
`current_week_ending` (2026-12-13) one day beyond the anchor.

**Last round's `+1`, scored on 7 of its 8 days with a day-of-week rescale**: cases 452 observed
→ full-block equivalent **518.6** against a published median of 514, log error **+0.0089**,
z **+0.05** — the most accurate `+1` case call of the series. Deaths 266 observed → **302.2**
against 276, log error **+0.0906**, z **+0.40**. Realised regimes under that round's own rules:
**cases `continued_trend`** (its modal call at 0.31, **rank 1 of 4 for a second consecutive
round**) and **deaths `continued_trend`** (0.20, rank 2 of 4) — the modal deaths call of
`peak_decline` at 0.52 did **not** happen. Cumulatively at 2026-12-12 the series reads
13,210 / 6,598 against that round's 2026-12-13 medians of 13,272 / 6,608, i.e. both tracking
just under the median with one day still to come.

**The central path is a slowly declining case curve from ≈ 446 to ≈ 431 reported confirmed
cases a week, and a death curve that reverts only partway, from 266 to ≈ 233**, taking
cumulative cases to **15,051** and cumulative deaths to **7,616** by 2027-01-10 (90% intervals
14,547–15,788 and 7,258–8,164).

**Six things changed this round, and each one is a named parameter:**

1. **The deaths machinery is pushed the OTHER way (§3.3).** `dc_target` 0.518 → **0.535**,
   φ 0.38 → **0.55**. Three independent reasons: the AR(1) on ln(D/C) **flipped sign to
   persistent** (β = **+0.1807** against −0.2261 last round); the backward-looking cluster has
   drifted up **≈ +0.010 per round for three rounds** (12-week mean 0.50302 → 0.51464 →
   **0.52413**), so a target set at today's cluster is systematically low one week out; and the
   model's `+1` death median has been **below** the outturn in three consecutive rounds
   (log errors +0.0399, +0.2298, +0.0906; mean +0.0402 over the last eight rounds against
   +0.0059 over all nineteen). Last round's "throughput artifact" reading was tested and only
   **partly** held: resolutions and recoveries did fall straight back (466 → 391, 190 → 125),
   but the **death share of resolutions rose to 0.680, a series high**.
2. **`LEVEL_LOGSD` 0.085 → 0.075 and `TGT_CAL_C` 0.93 → 0.88 (§4.1, §4.4).** The two spreads
   that bought last round's widening have both roughly halved: the four blend estimators span
   **4.2%** (440–458.5) against 12.2%, and the seven weekly grids span **8.4%** (452–490)
   against 15.9%.
3. **`W_BLOC` 0.08 → 0.05 (§3.5).** The provincial composition is unchanged and now **twenty
   days stale**; it has agreed in sign with the national series in two of six rounds.
4. **`P_REPORT_SHOCK` 0.14 → 0.12 (§3.4).** The anchor week's throughput burst reversed exactly
   as the model read it, the isolation census went on easing and the confirmation **yield rose
   12%**.
5. **Underreporting: `R_CASES_MED` 0.618 → 0.575 and `R_LOGIT_SD` 0.650 → 0.720 (§7).** This is
   the largest revision in this deliverable's history and it rests on **four external
   under-ascertainment estimates that entered the evidence base for the first time this round**
   (Epiforecasts 3.0–10.2× at 13 June; Imperial 1.2–2.4× at 16 May; Epistorm 1.16× [0.4–2.7];
   Africa CDC "30–40% of cases detected" in August), **every one of them above** the model's
   standing 1.62×.
6. **Late reporting: the case live arm is sped 8.2 → 7.8 d and `SHARED_LOGSD` cut 0.24 → 0.22
   (§8).** The three pipeline signals that cancelled last round now **agree**, and reported
   incidence is no longer changing abruptly.

**The single largest named risk this round is one-sided and it is on the case level.** The
adopted Saturday grid is the **lowest of all seven** weekly alignments: re-running the whole
level read on the other six gives a `+1` central path **+2.8% to +5.9%** above the adopted one,
with none below (§4.6). Last round the adopted grid sat in the middle of a two-sided ±4% range.
That asymmetry is why `TGT_CAL_C` is cut only to 0.88 and not to the ≈ 0.75 the calibration
record would license.

---

## 1. Sources

### 1.1 Outbreak data — in-repo (EVERY current-outbreak count traces to these files)

| # | file | what is taken from it |
|---|---|---|
| 1 | `data/processed/DRC_numerical_data_daily.csv` | the **only** source of DRC national confirmed case and death counts. 204 rows, 2026-05-14 … **2026-12-12**. Anchor row 2026-12-12: cases **13,210**, deaths **6,598**, recovered **3,721**, suspects in isolation **1,082**. Every weekly level, growth estimator, ratio and threshold below is computed from this file. |
| 2 | `data/processed/DRC_numerical_data_daily_metadata.json` | provenance: the mirrored GitHub series `INRB-UMIE/BDBV2026-Data` (`insp_sitrep__national_cumulative_*__daily.csv`) ends **2026-12-12 at 13,210 / 6,598 / 3,721**, identical to the combined file. Publication lag **three days** against a 2026-12-15T00:00Z cutoff. |
| 3 | `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda's May–July 2026 cases in this outbreak: cumulative **20**, **9** report-days carrying a new confirmed case, last new case **2026-06-21** (DRC at **1,048** confirmed cases that day). Drives λ_U in §6.1. |
| 4 | `data/processed/uganda/numerical_data_uganda_numerical_values.csv` + metadata | Uganda dashboard, **static since 2026-07-28** (20 cumulative, 2 deaths, 15 imported / 5 local, 2,105 inbound / 1,714 outbound travellers, 5,465 screened). Corridor-volume order of magnitude only. |
| 5 | `data/processed/README_bdbv2026_mobility_data.md` | the seven DRC→Uganda points of entry and their pre-restriction passenger volumes (~4,357 mean daily); the only in-repo corridor measurement, and only for Uganda. |
| 6 | `data/processed/outdated_INSP_reports.csv` | the record of superseded sitreps; confirms no superseding event touches the last four weeks. |
| 7 | `reasoning/2026-12-08_all-forecast-full.md` | the previous round (a **prior**, scored in §2.4, not copied). Also the **in-repo record of the ECDC 2026-11-26 provincial split** used by the bloc mechanism and the spillover corridor weights (§3.5, §6.2), and of the carried epidemiological parameters (onset-to-death ≈ 9.3 d; generation interval 15.4 d sd 9.3; secondary-case confirmation 5 d sd 3; provincial cumulative CFRs). |
| 8 | `forecasts/all/{numbers,turning_points,spread,underreporting,future_underreporting}/*_full.csv` | **all 20 previously published rounds**, scored against what the series has since recorded (§2.4). |

**No current-outbreak data was fetched from the web this round**, per the pipeline runtime
contract. The provincial composition is therefore carried from file 7 and is **twenty days
stale** relative to the anchor; §3.5, §4.6 and §6.5 state exactly what that costs.

### 1.2 Web sources (accessed 2026-12-15 unless marked carried; all methodological, qualitative or historical)

All are population-level surveillance, risk-assessment, forecasting-method, scenario-analysis
or historical-analogue material. **No operational biological, laboratory, clinical, diagnostic,
specimen-handling, dosing or other protocol-like content was sought, opened, stored or used**;
where a page contains such content it was not read for it and none of it enters any number
below.

**NEW THIS ROUND (four sources, and they moved three parameters):**

| # | source (URL, access date) | what is used |
|---|---|---|
| 9 | **ECDC**, *Overview of available modelling evidence to inform the scale and potential spread of Bundibugyo virus in the current Ebola disease outbreak*, **17 June 2026** — https://www.ecdc.europa.eu/sites/default/files/documents/modelling-evidence-bundibugyo-virus.pdf (accessed 2026-12-15) | **The decisive new input for §7.** Three independent under-ascertainment estimates: **Epiforecasts**, 13 June — 2,321–8,011 infections (90% CrI) against **782 laboratory-confirmed** cases, i.e. **3.0–10.2×**, with CFR **0.28–0.61** (90% CrI) and R0 1.29–3.06; **MRC GIDA / Imperial College**, 16 May — **1.2–2.4×**; **Epistorm** (Northeastern / US CDC), ~16 May — **1.16× (90% CrI 0.4–2.7)**. Also: **Epistorm estimated the relative importation risk highest for Rwanda, Tanzania and Kenya, together ≈54% of the relative risk** (used in §6.2). ECDC's own caveat is used too: "multiple epidemic trajectories remain compatible with the available surveillance data, limiting confidence in estimates of outbreak size and future trends." |
| 10 | **US CDC Center for Forecasting and Outbreak Analytics**, *Scenario assessment: 2026 Ebola disease outbreak caused by Bundibugyo virus in the DRC*, published **2026-11-02**, indicators as of 2026-10-30 — https://www.cdc.gov/cfa-qualitative-assessments/php/data-research/eboladrc2026-scenarioassessment.html (accessed 2026-12-15) | **Africa CDC estimated in August that 30–40% of cases were detected** (i.e. **2.5–3.3×**); the page states the **current** detected proportion is **unknown**. Also: Scenario C (very large sustained outbreak) judged most likely as of 2026-11-02 with several indicators consistent with Scenario B and none with Scenario A; "reported cases have stabilised over recent weeks, but this may reflect reporting lags or lower reporting rather than true control"; 67% of deaths in the community as of 2026-09-10; 15–20% of cases arising from known contacts as of 2026-07-12 against a 90% target; moderate confidence, significant data gaps. |
| 11 | **van Zandvoort, Procter, Azam, Sherratt & Davies (CMMID / LSHTM)**, *Epidemiology and Risk Profile of Ebola Cases Outside Africa, 1976–May 2026*, **8 June 2026** — https://cmmid.github.io/topics/ebola-bvd/reports/2026-06-08-exportation-risk/exportation_risk.pdf (accessed 2026-12-15) | **Direct validation of §6's functional form.** On the 2014–2016 West African epidemic the rate of exported cases showed **no significant deviation from linear scaling with the time-varying number of source cases (estimated scaling 0.98, 95% CI 0.60–1.36, P = 0.86)** — which is exactly the proportional-to-cumulative-reported-cases hazard used here. Also: export risk **per source case fell 4.6%/week (1.7–7.4%)** and was **73% lower after the peak** than before (0.46 vs 1.7 per 1,000 source cases); crude overall risk **0.81** Ebola cases outside Africa per 1,000 reported African cases, **0.17** excluding medevacs; "transmission to non-neighbouring countries within Africa is historically rare… neighbouring countries immediately bordering the outbreak are at highest risk." |
| 12 | **ECDC**, *Ebola disease caused by Bundibugyo virus — multi-country*, event update **2026-12-10** (DRC data to 2026-12-08) — https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-10 (accessed 2026-12-15) | **Qualitative only.** Community transmission ongoing across eight DRC provinces; DRC data "under continuous review and harmonisation"; **"gaps in epidemiological information and limited follow-up of contacts"** — a *downgrade* of the 85.1% contact-follow-up figure of 2026-11-26 to qualitative language; **"it is likely that the outbreak in DRC is larger than currently reported"**; **Nigeria declared Ebola-free on 2026-12-07** after 42 days; exit screening in affected countries "reduces risk but cannot fully prevent case exports", with ECDC having assessed exit screening at Kinshasa and Entebbe; **no border closures described**; EU/EEA risk low / very low. |

**Reconciliation note, and a data-discipline statement about source 12.** A search result
incidentally showed that ECDC's 2026-12-10 update reports DRC national figures to 2026-12-08 of
**12,956 confirmed cases and 6,445 deaths** — **exactly** the repo's 2026-12-08 row, for both
metrics. That is a clean reconciliation and **no disagreement with the series was found
anywhere this round**. Per the pipeline runtime contract, **no current-outbreak figure from
that page (national or provincial) is used as a model input**; the bloc composition remains the
carried 2026-11-25 split, and only the qualitative statements above enter.

**CARRIED (not re-fetched; recorded in the in-repo file 7 with their original URLs and dates):**

| # | source | what is used |
|---|---|---|
| 13 | **Goldwasser, Hu, Bilinski, McDonald & Tibshirani**, medRxiv **2024.12.27.24319518** — https://www.medrxiv.org/content/10.1101/2024.12.27.24319518.full.pdf; and **Goldwasser et al.**, arXiv **2510.16180** — https://arxiv.org/abs/2510.16180v1 | ratio estimators of severity from aggregate counts carry **large and predictable statistical bias, worst when the inputs are moving**. Still the reason the reported D/C is not taken as a level (§3.3). |
| 14 | **Beesley, Osthus & Del Valle**, *PLoS Comput Biol* **18(6): e1010115 (2022)** — https://pmc.ncbi.nlm.nih.gov/articles/PMC9200328 | delayed case reporting makes forecasts **underestimate** burden; where correction is infeasible, **down-weight the most recent data and run sensitivity analyses** — the justification for the level blend and the seven-grid sweep (§3.2, §4.6). |
| 15 | **ECDC**, event update **2026-11-26** (data to 2026-11-25) — https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-11-26 | **carried via source 7.** Provincial cumulative cases/deaths: Ituri **8,140 / 3,843**; Nord-Kivu **3,181 / 1,779**; Haut-Uélé **561 / 240**; Tshopo **111 / 35**; Bas-Uélé **13 / 4**; Nord Ubangi **10 / 1**; Sud-Kivu **3 / 1**; Sud Ubangi **2 / 1** — summing to the repo's 2026-11-24 row (12,021 / 5,904) **to the unit**. 69 of 178 health zones. Contact follow-up **85.1%**. |
| 16 | **Al Jazeera / Reuters**, Africa CDC, **2026-11-15** — https://www.aljazeera.com/news/2026/11/15/africa-cdc-says-ebola-outbreak-in-dr-congo-still-not-under-control | **>80%** of new cases arise outside known contact lists; **>65%** of deaths occur in the community; only **$1.3bn of $2.9bn** pledged released; health workers unpaid for months. |
| 17 | **Daily Sabah / AFP**, **2026-10-30** — https://www.dailysabah.com/world/africa/africa-battles-ebola-surge-as-ministers-reject-border-closures | 40+ African health ministers agreed to **keep borders open**; Africa CDC's ten at-risk countries, **South Sudan singled out**. |
| 18 | **Gavi VaccinesWork**, **2026-11-10** — https://www.gavi.org/vaccineswork/can-two-new-vaccines-help-turn-tide-against-ebola-caused-bundibugyo-virus · **Al Jazeera**, **2026-10-24** — https://www.aljazeera.com/news/2026/10/24/who-announces-start-of-ebola-vaccine-clinical-trial-in-dr-congo | **population-level finding only**: there is **no licensed vaccine targeting Bundibugyo virus**; a trial began enrolling in **Bunia (Ituri) on 2026-10-23**; further candidates expected after national approvals; **results expected early 2027**. Used **only** for the intervention assessment in §4.5; no design, clinical or protocol detail was taken. A 2026-12-15 search indicated that a further candidate's trial arm began dosing in Bunia in early December and that results remain expected in early 2027 — the timing, not any protocol detail, is what §4.5 uses. |
| 19 | **WHO**, DON618 **2026-09-25** — https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618 · DON622 — https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON622 | risk **very high** in DRC, **high** for land-border neighbours; **Dungu** (Haut-Uélé, South Sudan border) named; **Nord-Kivu carries the highest CFR of this outbreak (59.7%)**; community-death share 63.7% at DON622. |
| 20 | **CEPI**, *Ebola Bundibugyo* — https://cepi.net/ebola-bundibugyo · **CDC EID 32(10)** 2007 Uganda reanalysis — https://wwwnc.cdc.gov/eid/article/32/10/26-1175 · **Preprints.org 202606.0743v1** — https://www.preprints.org/manuscript/202606.0743/v1 | WHO's BDBV CFR band **≈30–50%**; adjusting for case under-ascertainment moved the 2007 Uganda CFR **31% → 25%**; per-outbreak CFR points (2007 Uganda ≈32–34%, 2012 DRC ≈34% confirmed / ≈47% broad). Anchors the §7 level band. |
| 21 | **Höhle & an der Heiden** right-truncation nowcasting (R `surveillance`) — https://rdrr.io/pkg/surveillance/man/nowcast.html · **medRxiv 2025.11.25.25340977** — https://www.medrxiv.org/content/10.1101/2025.11.25.25340977v1.full-text · **Nowcast-It** medRxiv 2025.08.19.25333998 · **Akhmetzhanov et al.**, *Epidemics* (2019) — https://doaj.org/article/a7cb0281165d4128b8416fae98a9242c | the right-truncation arithmetic of §8, its three-component mixture shape (a fast reporting-delay component and a slower date-reassignment one; rural low-density regions backfill more slowly), and the standing warning that nowcasts of this family **fail when reported incidence changes abruptly**. |

**Data-discipline statement.** Every national current-outbreak figure in this round comes from
sources 1–2; Uganda's from 3–4. The only web-sourced current-outbreak quantity used as a model
input is the **provincial split** (source 15), reconciled to the repo to the unit and
**carried, not refetched**. Sources 9–11, 13–14 and 21 are methods, published scenario
analyses or historical calibration; 12 and 16–20 are qualitative or parametric background.

### 1.3 Scripts (stdlib only, no numpy; run with `python3 -I`)

| script | what it does |
|---|---|
| `reasoning/code/all_forecast_evidence_2026-12-15.py` | evidence pass: data-quality screen, both weekly alignments and the full seven-grid sweep, DOW profile and block exposures, level estimators and the blend backtest over every daily origin, seven growth estimators per metric, D/C AR(1), isolation / yield / resolution accounting, the phase-split (α) regression, the unconditional and phase-conditional post-peak blend bias, the full published `+1` calibration record including the partial score of 2026-12-08, and the regime classification of that round's realised `+1` block under its own rules. |
| `reasoning/code/all_forecast_full_2026-12-15.py` | **produces all five CSVs.** Every judgment call is a named constant with a comment. Seed 20261215. |
| `reasoning/code/all_forecast_validate_2026-12-15.py` | re-reads the five published CSVs and checks every structural requirement, including re-deriving all **32** turning-point boundary probabilities from the published Numbers quantiles by linear interpolation, with the model constants recomputed from `data/processed/` rather than taken from the generator. |
| `reasoning/code/all_forecast_trace_2026-12-15.py` | re-derives every cross-deliverable number in §9 from the published CSVs, plus clean one-parameter sweeps and the seven-grid counterfactual. |

---

## 2. Shared frame (identical in every CSV that carries the field)

### 2.1 Dates

| field | value | derivation |
|---|---|---|
| `forecast_date` | **2026-12-15** | pipeline runtime contract (a Tuesday) |
| information cutoff | **2026-12-15T00:00Z** | pipeline runtime contract |
| `anchor_date` | **2026-12-12** (**Saturday**) | latest date ≤ cutoff on which the DRC series reports either cumulative confirmed metric |
| `horizon_date` +1…+4 | **2026-12-20 · 2026-12-27 · 2027-01-03 · 2027-01-10** | the first four Sundays strictly after `forecast_date` |
| `days_from_anchor` | **8 · 15 · 22 · 29** | 2026-12-12 → each horizon |
| `current_week_ending` | **2026-12-13** | latest Sunday ≤ `forecast_date`; cohort week **2026-12-07 … 12-13** |
| `horizon_week_ending` | = `current_week_ending` + 7k | 12-20 · 12-27 · 01-03 · 01-10, equal to `horizon_date` at the same `+k` ✓ |

**The Saturday anchor, and what it costs.** Three consequences, all live:

* **The `+1` block is eight days** (2026-12-13 … 12-20) and contains **two Sundays**. Sunday is
  **above** average for cases (DOW multiplier **1.0314**) and **below** average for deaths
  (**0.9518**), so the block's exposure is **1.14734 weeks (cases)** and **1.13598 weeks
  (deaths)** — on opposite sides of 8/7 = 1.14286. Every `+1` quantity below is a
  weekly-equivalent level times that factor, and the two metrics use **different** factors.
* **The model's weekly grid is Saturday-ending.** The trailing week is 2026-12-06 … 12-12
  (452 cases / 266 deaths), *not* the calendar week. The last **complete** Mon–Sun week ends
  2026-12-06 at **474 / 302**; the current Mon–Sun week 2026-12-07 … 12-13 is one day short
  (6 observed days: 370 cases / 214 deaths, DOW-scaled weekly-equivalents 433.9 and 247.7).
* **The grid choice moves the level by 8.4%, and this round it does so ONE-SIDEDLY** — the
  adopted Saturday grid is the lowest of the seven (§4.6). Handled by (i) a blend that does not
  follow m7, (ii) a full seven-grid counterfactual, (iii) a branch test checked on all seven
  grids in §5.2, and (iv) `TGT_CAL_C` cut only to 0.88.

The `+1` block contains **no** unreported days before its start: the anchor is 2026-12-12 and
the block opens 2026-12-13.

Intervals throughout: median plus the central 10% … 90% intervals, `loX`/`hiX` = the
(50 − X/2)th / (50 + X/2)th percentiles, ascending everywhere.

### 2.2 Country and neighbour set

Forecast country: **DRC** only. Spillover neighbour set = DRC's nine land-border neighbours:
**Angola, Burundi, Central African Republic, Republic of the Congo, Rwanda, South Sudan,
Tanzania, Uganda, Zambia**, plus `ANY_NEIGHBOUR`. **Kenya (9 cases), Nigeria (1, declared
Ebola-free 2026-12-07)** and the European medevac destinations have recorded cases in this
outbreak but do **not** border DRC, so they are not in the set; they enter only as calibration
evidence for the export hazard (§6.1) and for `q_i` (§6.3).

### 2.3 Anchors

| country | metric | anchor | source row |
|---|---|---|---|
| DRC | cases | **13,210** | `DRC_numerical_data_daily.csv`, 2026-12-12 |
| DRC | deaths | **6,598** | same row |

(Same row: recovered 3,721; suspects in isolation 1,082.) Both cumulative series are **strictly
monotone with zero violations across all 204 observed rows**. No label repair is applied.

### 2.4 Scoring the published record — and what changed as a result

**(a) The 2026-12-08 round, scored on 7 of its 8 `+1` days.** Its `+1` block was
2026-12-06 … 12-13 from anchor 2026-12-05 (12,758 / 6,332). The data reach 2026-12-12, so seven
days are observed and the eighth (Sunday 12-13) is not. Each metric's observed total is scaled
to the full block by **its own** DOW exposure (cases 8.0314 / 7.0000, deaths 7.9519 / 7.0000):

| prior `+1` | published median | observed (7 d) | DOW-scaled to 8 d | log error | published log-sd | z | 90% interval | inside? |
|---|---|---|---|---|---|---|---|---|
| cases | 514 | 452 | **518.6** | **+0.0089** | 0.1698 | **+0.05** | [389, 680] | ✓ |
| deaths | 276 | 266 | **302.2** | **+0.0906** | 0.2280 | **+0.40** | [188, 398] | ✓ |

Under that round's own branch rules (L₀ = 453.575 / 266.5625, ĝ = 0.97838 branch A /
1.03101 branch B, c = ln(W/L₀) on the full-block weekly equivalent):

* **cases → `continued_trend`** (c = −0.00348, between a peak bar of −0.11186 and a continued
  bar of +0.01814). That round published `continued_trend` = **0.31**, its **modal** regime —
  **the second consecutive round in which the realised case regime was ranked first.**
* **deaths → `continued_trend`** (c = −0.00211, above the branch-B continued bar of −0.00946
  and far above the peak bar of −0.07232). That round published 0.20, **rank 2 of 4**; its
  **modal** call was `peak_decline` at **0.52**, and that did **not** happen — weekly deaths
  came in at 266, just above the 248 bar.

**(b) The full calibration record** (evidence script, section 10), 19 rounds whose `+1` block is
fully observed, plus the partial above:

| sample | mean log err | RMS log err | **RMS(z)** | 90% coverage |
|---|---|---|---|---|
| **cases, all 19 full** | −0.0040 | 0.1780 | **0.713** | **18/19** |
| **deaths, all 19 full** | +0.0059 | 0.1963 | **0.732** | **19/19** |
| cases, last 5 | −0.0173 | — | **0.310** | 5/5 |
| deaths, last 5 | **+0.0204** | — | **0.597** | 5/5 |
| deaths, last 8 | **+0.0402** | — | 0.617 | 8/8 |

**37 of 38 full `+1` intervals, and 39 of 40 counting the partial, have contained the outturn**
where ~36 were expected; the single exceedance remains 2026-09-29/cases (z = +1.97). Both
metrics remain **over-dispersed**; the **deaths side has a recent BIAS** (mean log error +0.040
over the last eight rounds against +0.006 over all nineteen) that is **not** a width problem and
is fixed in the ρ machinery, not in the interval target.

**What changed as a result — six changes, and nothing else changed for its own sake.**

1. **`dc_target` 0.518 → 0.535 and φ 0.38 → 0.55** (§3.3). This is the direct response to the
   deaths bias and to the AR(1) sign flip.
2. **`LEVEL_LOGSD` 0.085 → 0.075** and **`TGT_CAL_C` 0.93 → 0.88** (§4.1, §4.4), because the
   level evidence tightened.
3. **`W_BLOC` 0.08 → 0.05** (§3.5), because the provincial input is unchanged and staler.
4. **`P_REPORT_SHOCK` 0.14 → 0.12** (§3.4), because the pipeline proved stable.
5. **`R_CASES_MED` 0.618 → 0.575, `R_LOGIT_SD` 0.650 → 0.720, `DELTA_SD` 0.295 → 0.310** (§7),
   on the four newly-found external under-ascertainment estimates.
6. **Late reporting: case live arm 8.2 → 7.8 d; death in-care arm 0.320 → 0.315;
   `SHARED_LOGSD` 0.24 → 0.22** (§8).

**Retained because they scored well, and re-tested this round:** **α = 0** — the measured ĝ is
never used as a forward rate (§3.6); `POSTPEAK_SHRINK = 0.50`; `W_COND = 0.50`;
`LEVEL_W = 0.60/0.13/0.10/0.17`; `TGT_CAL_D = 1.00`; deaths as `cases × a mean-reverting
reported D/C`; the two-sided reporting-shock mixture; `P_DEATH_REVISION = 0.05` with the 50–320
band; `SHRINK_FRAC = 0.75`; the derived `OBS_LOGSD`; the derived peak-week rule.

**Scoring the other three deliverables.**
*Spillover.* The 2026-12-08 round gave `ANY_NEIGHBOUR` `imported_case` by 2026-12-13 = **0.118**
and Uganda 0.066 at `+1`. **No new confirmed BDBV case in any DRC land-border neighbour** is
recorded in the repo or in any source consulted: Uganda stays at 20 cumulative with its last new
case 2026-06-21 and its outbreak declared over; Kenya's chain is closed and **Nigeria was
declared Ebola-free on 2026-12-07** (source 12). A non-event at p = 0.12 is nearly
uninformative, so nothing is revised on it; λ_U nevertheless falls **mechanically** because 452
more DRC cases accrued with zero events (§6.1). Source 11 newly **validates the functional
form** of the whole mechanism (§6.1) and source 9 newly informs two corridor weights (§6.2).
*Underreporting.* For the first time it is **indirectly scoreable against external estimates**,
and the model loses: all four external figures (§1.2 sources 9, 10) sit above it. §7 acts on
this. *Late reporting.* Still not directly scoreable — no onset-dated line list, serosurvey or
capture–recapture study exists. One indirect read: the repo's cumulative series **does not
revise** — the 2026-12-05 row still reads 12,758 / 6,332, identical to what last round anchored
on — so sitrep-level backfill over the last cohort week was again **0.0%**. Across the last
seven measurable cohort weeks it has read +6%, −1.4%, +0.2%, n/a, 0.0%, 0.0%, **0.0%**, centred
on zero. That is a check on the *sitrep* delay, not the *onset* delay §8 models.

---

## 3. Epidemiological read of the data

### 3.1 Data-quality screen (all from `all_forecast_evidence_2026-12-15.py`)

* **Monotonicity: clean.** Zero violations in either cumulative series across all 204 rows.
* **Gaps.** Over the last 90 days exactly one calendar day has no row: **2026-11-02 (Monday)**,
  now six weeks behind. **2026-10-07 and 2026-10-08** still carry blank cases/deaths cells.
  **The last 40 days (11-03 … 12-12) are complete with no blanks.** No weekly total used below
  depends on any of this: every Saturday-ending week is a difference of two **observed**
  cumulative values (12-12, 12-05, 11-28, 11-21, 11-14, 11-07, 10-31, 10-24, 10-17, 10-10 are
  all present).
* **Spikes: none.** No single-day case increment in the last 60 days exceeds 3× its trailing-14
  median.
* **The suspect-isolation census has gone on easing.** Weekly mean **1,148.4 → 1,050.9**; the
  anchor-day value is **1,082**. Daily values 12-06 … 12-12: 970 · 1,013 · 1,073 · 1,082 ·
  1,053 · 1,083 · 1,082 — flat, not draining further.
* **Resolution throughput came straight back off its record.** Deaths plus recoveries in the
  anchor week = 266 + 125 = **391**, against 466 the week before and 387, 424, 388, 336 in the
  four before that. Recoveries fell 190 → **125**. But the **death share of resolutions rose
  0.592 → 0.680, the highest in the series** — fewer patients left the pipeline, and an
  unusually large share of those who did had died.
* **The confirmation yield ROSE.** Confirmations per isolation-day **0.0547 → 0.0614** (+12%),
  with the implied mean residence time falling **18.3 → 16.3 days** (29.7 three weeks ago).
* **Within-week shape of the anchor week.** Daily increments 2026-12-06 … 12-12 are
  **82 · 48 · 68 · 81 · 68 · 53 · 52** for cases and **52 · 32 · 29 · 50 · 50 · 30 · 23** for
  deaths. The largest case day is the **first** (Sunday, 82) and the smallest is the **last**
  (Saturday, 52) — the mirror image of last round, and the arithmetic reason the adopted
  Saturday grid now reads the **lowest** of the seven.
* **Disagreement with the series: none found.** ECDC's 2026-12-10 update reports DRC figures to
  2026-12-08 of 12,956 / 6,445 — the repo's 2026-12-08 row exactly, for both metrics.

### 3.2 Weekly series — two grids, and the one-sided grid risk

**Model grid (weeks ending Saturday, i.e. ending on the anchor's weekday):**

| w/e (Sat) | cases | deaths | D/C | mean suspects in isolation | confirmations / isolation-day | recoveries | resolutions | death share of resolutions |
|---|---|---|---|---|---|---|---|---|
| 2026-08-15 | **651** (peak) | **365** | 0.5607 | — | — | — | — | — |
| 2026-10-17 | 477 | 225 | 0.4717 | — | — | — | — | — |
| 2026-10-24 | 509 | 280 | 0.5501 | — | — | — | — | — |
| 2026-10-31 | 503 | 262 | 0.5209 | 1,011.7 | 0.0710 | 154 | 416 | 0.630 |
| 2026-11-07 | 453 | 220 | 0.4857 | 1,014.8 | 0.0638 | 116 | 336 | 0.655 |
| 2026-11-14 | 456 | 245 | 0.5373 | 1,221.1 | 0.0533 | 143 | 388 | 0.631 |
| 2026-11-21 | 445 | 242 | 0.5438 | 1,887.4 | 0.0337 | 182 | 424 | 0.571 |
| 2026-11-28 | 497 | 246 | 0.4950 | 1,312.9 | 0.0541 | 141 | 387 | 0.636 |
| 2026-12-05 | 440 | 276 | 0.6273 | 1,148.4 | 0.0547 | 190 | 466 | 0.592 |
| **2026-12-12** | **452** | **266** | **0.58850** | **1,050.9** | **0.0614** | **125** | **391** | **0.680** |

**Calendar grid (Mon–Sun), for comparison:** 458 · 442 · 454 · 480 · **474** (w/e 12-06, the last
complete week; deaths 239 · 239 · 250 · **302**), then a **partial** 2026-12-07 … 12-12 of
**370 cases / 214 deaths over six days** — DOW-scaled weekly-equivalents **433.9** and **247.7**.

**The seven-grid sweep (evidence script, section 5):**

| weeks ending | last week, cases | ĝ cases | est. > 1 | branch | last week, deaths | ĝ deaths | branch |
|---|---|---|---|---|---|---|---|
| Sun 2026-12-06 | 474 | 1.00444 | 4/7 | A | 302 | 1.06338 | B |
| Mon 2026-12-07 | 462 | 0.99703 | 4/7 | A | 294 | 1.05297 | B |
| Tue 2026-12-08 | 472 | 0.99736 | 2/7 | A | 283 | 1.03851 | B |
| Wed 2026-12-09 | 487 | 1.00919 | 4/7 | **B** | 286 | 1.03911 | B |
| Thu 2026-12-10 | 488 | 1.01511 | 5/7 | **B** | 287 | 1.03604 | B |
| Fri 2026-12-11 | **490** | **1.02418** | 4/7 | **B** | 286 | 1.03797 | B |
| **Sat 2026-12-12 (adopted)** | **452** | **0.99550** | 2/7 | **A** | **266** | **1.01727** | **B** |

Three readings, all used:

1. **The case *level* is read low, one-sidedly.** The trailing week spans **452 to 490 (8.4%)**,
   and the adopted Saturday grid is the **minimum** of the seven. Last round the span was 15.9%
   but the adopted grid sat in the middle; this round the span is half as wide but entirely on
   one side. §4.6 quantifies it: every alternative grid raises the `+1` central path, by
   **+2.8% to +5.9%**.
2. **The case *branch* is the fragile one this round.** Three of seven grids (Wed, Thu, Fri) put
   ĝ_cases above the branch cut of 1.00811 and would take branch B; the adopted grid is A with a
   margin of **+1.27%**. Last round all seven agreed on A. §5.4 says what that would change.
3. **The death branch is unanimous.** All seven grids give ĝ_deaths above the cut, so deaths take
   **branch B** for a second round — stronger than last round's 6 of 7. The deaths trailing week
   spans **266 to 302 (13.5%)**, wider than the case side's, which is why `TGT_CAL_D` is held.

Source 14's prescription for exactly this situation — where delayed reporting cannot be corrected
directly, **down-weight the most recent data and run sensitivity analyses** — is what §4.1 and
§4.6 implement. Source 10 makes the same point in words about this outbreak: "reported cases
have stabilised over recent weeks, but this may reflect reporting lags or lower reporting rather
than true control."

### 3.3 The deaths ratio — the central judgment of the round, reversed in direction

The anchor week's reported D/C is **266/452 = 0.58850**, down from the series high of 0.62727.
The blended **`DC_NOW` = L0_deaths / L0_cases = 266.355 / 450.945 = 0.59066** — marginally
**above** last round's 0.58769, because all four deaths estimators are elevated (m7 266,
prev7 276, m14 271, m28 257.5) while the case estimators are flat.

**The backward-looking estimates, and they have all risen again:**

| estimate | last round | **this round** |
|---|---|---|
| AR(1) long run on the 14 anchor-aligned ln(D/C) | 0.50989 (β = −0.2261) | **0.51957 (β = +0.1807)** |
| 12-week mean of the weekly D/C | 0.51464 | **0.52413** |
| 12-week ratio-of-sums | 0.51403 | **0.52347** |
| composition-implied (source 15, carried, 20 d stale) | 0.51179 | 0.51179 |
| last four weeks' mean | 0.55084 | **0.56364** |
| anchor week | 0.62727 | **0.58850** |

**Three reasons to revert LESS hard than last round, each a measurement:**

1. **The AR(1) flipped sign.** β = **+0.1807** (persistent) against **−0.2261** (anti-persistent)
   last round. Last round's φ = 0.38 was argued *down* from 0.45 precisely because β was
   negative; the symmetric decision now that it is positive is to argue φ *up*. With 13
   transition pairs the standard error on β is ≈ 0.27, so this pins the **sign**, not the
   magnitude — which is why `DC_PHI_SD` stays wide at 0.25. The single most recent realised
   transition is more informative about magnitude: against a 0.524 base the log excursion went
   ln(0.6273/0.524) = 0.1803 → ln(0.5885/0.524) = 0.1164, i.e. **65% persisted one week**.
   **φ = 0.55 sits between the AR(1)'s 0.18 and that single transition's 0.65.**
2. **The cluster is drifting up ≈ +0.010 per round.** 12-week mean 0.50302 → 0.51464 → 0.52413;
   ratio-of-sums 0.51403 → 0.52347; AR long run 0.50989 → 0.51957. A target set at **today's**
   cluster is systematically below the ratio that prints next week if the drift continues.
   **`dc_target` = 0.535 is that cluster extrapolated one round forward**, which is the right
   construction for a one- to four-week-ahead forecast.
3. **The model has been low on deaths three rounds running**, by +0.0399, +0.2298 and +0.0906 in
   log — exactly the signature of a ρ that reverts too fast.

**The throughput reading was tested and only partly held.** Last round attributed the D/C spike
to a care-pipeline throughput burst. Resolutions and recoveries did fall straight back
(466 → 391, 190 → 125), which is the burst reversing as predicted. **But the death share of
resolutions rose 0.592 → 0.680, a series high.** Fewer people left the pipeline and more of them
had died; that part is not a throughput artifact.

**Still not taken as a level.** Sources 13 establish that ratio estimators of severity from
aggregate counts carry large, predictable bias, worst when the inputs are moving. The lag
correction (deaths lag cases ≈ 9.3 d = 1.329 weeks, ĝ_cases = 0.99550) gives
0.59066 × 0.99550^1.329 = **0.58713** — still 15% above the carried composition-implied 0.51179.

**Adopted:** `ρ_k = dc_target + (DC_NOW − dc_target)·φ^k` with **DC_NOW = 0.59066**,
**dc_target ~ N(0.535, 0.045)** and **φ ~ N(0.55, 0.25)** clipped to [0,1], times
`LogNormal(0, 0.060)` per block, clipped to [0.25, 0.85]. Central
ρ = **0.56561 / 0.55184 / 0.54426 / 0.54009**.

&nbsp;&nbsp;ρ₁ = 0.535 + (0.59066 − 0.535) × 0.55 = 0.535 + 0.055661 × 0.55 = 0.535 + 0.030614 =
**0.565614** ✓ (and ρ₄ = 0.535 + 0.055661 × 0.55⁴ = 0.535 + 0.005093 = **0.540093** ✓)

§4.6 sweeps the whole span: from last round's (0.518, 0.38) to no reversion at all the `+1`
death median moves **−3.5% to +4.4%**, a 7.9% span — the honest width of this judgment, and
narrower than last round's 10.0% because `DC_NOW` is now closer to the target.

### 3.4 Confirmation yield, the isolation census, and the throughput reversal

| | w/e 11-21 | w/e 11-28 | w/e 12-05 | **w/e 12-12** |
|---|---|---|---|---|
| mean suspects in isolation | 1,887.4 | 1,312.9 | 1,148.4 | **1,050.9** |
| confirmations per isolation-day | 0.0337 | 0.0541 | 0.0547 | **0.0614** |
| implied mean residence time (d) | 29.7 | 18.5 | 18.3 | **16.3** |
| resolutions (deaths + recoveries) | 424 | 387 | 466 | **391** |
| recoveries | 182 | 141 | 190 | **125** |
| death share of resolutions | 0.571 | 0.636 | 0.592 | **0.680** |

The pipeline is **stable, shortening, and more productive per unit of pending pool**: the yield
is back toward its October range (0.064–0.083 then, 0.0614 now) after six weeks below it. The
implications are taken consistently across the five deliverables:

* **§3.3 / §4:** the throughput burst reversed, so the part of the D/C spike attributed to it is
  gone; what remains (a record death share of resolutions) is read as partly a level, so ρ
  reverts **less**.
* **§4:** `P_REPORT_SHOCK` is **cut 0.14 → 0.12** — a pipeline that produces a one-week
  excursion and gives it straight back is a stable pipeline. It is not cut further because the
  Friday grid still reads the trailing week 8% above the Saturday grid.
* **§7:** more confirmations out of a smaller pending pool is partly more cases *found*, which
  pushes the case reporting rate up — but that is outweighed this round by the external
  evidence (§7.2), and ECDC's 2026-12-10 downgrade of the contact-follow-up language pulls the
  same way as the external evidence.
* **§8:** the shortened residence time, the risen yield and the risen confirmations now **all
  three** point to a faster case pipeline, so the case delay mixture's live arm is **sped**
  8.2 → 7.8 d where last round it was held; the death in-care arm is cut back 0.320 → 0.315
  because the record resolutions that justified the raise reversed.

### 3.5 Bloc composition — carried, twenty days stale, down-weighted again

| | Ituri | Nord-Kivu | Haut-Uélé + other five | total |
|---|---|---|---|---|
| **cases** increment 11-08…11-16 (9 d) | +297 | +228 | +59 | **584** = repo ✓ |
| **cases** increment 11-17…11-24 (8 d) | **+229** | **+256** | **+32** | **517** = repo ✓ |

Blocs: **I** = Ituri, **N** = Nord-Kivu, **O** = Haut-Uélé + the other five. Each window is
converted to a weekly equivalent with the same DOW profile used everywhere else, and the growth
ratio is raised to the reciprocal of the exposure-weighted separation of the two window
centroids (**1.2156 weeks** on this round's DOW profile) — all computed in the script. The
measured weekly bloc ratios are **Ituri 0.8865 · Nord-Kivu 1.2076 · other 0.6637**, with shares
**0.4429 / 0.4952 / 0.0619**, giving an unshrunk share-weighted national implied growth of
**1.03172 (+3.2%/week)**.

**`W_BLOC` is cut 0.08 → 0.05**, for the same two reasons as last round, both now stronger:

1. **The input is unchanged and twenty days stale.** No provincial update was fetched (pipeline
   contract), so the mechanism carries no information at all about 2026-11-26 … 2026-12-12.
2. **It disagrees in sign again.** The national series reads **−0.45%/week**. Across six rounds
   the mechanism has read +0.5%, −8.7%, +1.9%, +2.8%, +3.1%, **+3.2%** against a national series
   of +0.7%, +1.8%, −2.7%, +0.5%, −2.2%, **−0.45%** — agreeing in sign **two times in six**.

It is not cut to zero because the composition is the only provincial information that exists and
it still drives the spillover corridor weights, which must stay consistent with it. Adopted:
`SHRINK_MAIN = 0.20`, `SHRINK_OTHER = 0.10` → **g_Ituri = 0.97729**, **g_NKivu = 1.04153**,
**g_other = 0.96637**, AR(1) memory 0.72, per-bloc innovation sds 0.085 / 0.105 / 0.170,
symmetric regime-shock mixture. The composite is `R_k` = 1.008425 / 1.018003 / 1.028761 /
1.040729, so `R_k^0.05` = **1.000420 / 1.000893 / 1.001419 / 1.001998** — between **+0.04% and
+0.20%** across the horizons. §4.6 shows the whole span `W_BLOC` = 0 → 0.20 moves the `+4` weekly
level by **0.80%** and the `+1` by **0.17%**: immaterial, which is the point of the cut.

### 3.6 Why α = 0 is retained — and the phase-conditional drift

`phase_reg` (evidence script, section 8) regresses the **realised** forward per-week log growth
on **ln ĝ** at the origin, over post-peak daily origins:

| k | fitted slope (cases) | R² | n | decline bin (ĝ<0.98) realised/wk | **flat bin (0.98–1.02)** | growth bin (ĝ>1.02) |
|---|---|---|---|---|---|---|
| 1 | **−2.153** | **0.320** | 112 | 1.0566 (43) | **0.9638 (61)** | 0.8342 (8) |
| 2 | −1.488 | 0.420 | 105 | 1.0407 (41) | **0.9613 (56)** | 0.9201 (8) |
| 3 | −0.857 | 0.344 | 98 | 1.0162 (39) | **0.9679 (51)** | 0.9637 (8) |
| 4 | −0.528 | 0.262 | 91 | 1.0007 (36) | **0.9746 (47)** | 0.9692 (8) |

(Deaths: slopes −0.815 / −0.680 / −0.351 / −0.362, R² 0.07–0.11, **flat bin** 1.0156 / 1.0110 /
1.0058 / 1.0049.)

**Both metrics now sit in the FLAT bin** — ĝ_cases = 0.99550 and ĝ_deaths = 1.01727 — the first
round in which they share a bin, and **six of the seven weekly grids** put ĝ_cases in that same
bin (only the Friday grid, 1.02418, is outside). The flat bin's realised forward case growth has
been **−3.6%/week at k = 1**. **α = 0 is retained for a seventh round**: the measured ĝ is used
only as the turning-point reference regime, never as a forward rate.

**The drift, and why `W_COND` barely matters this round.** The phase-conditional and
unconditional post-peak blend biases now **agree in sign**, where last round they pointed in
opposite directions:

| | k=1 | k=2 | k=3 | k=4 | n |
|---|---|---|---|---|---|
| unconditional, cases (anchor-weekday origins) | −0.02954 | −0.04556 | −0.05457 | −0.07443 | 17/16/15/14 |
| **conditional on the FLAT bin, cases** | **−0.03380** | **−0.07696** | **−0.09424** | **−0.09797** | 61/56/51/47 |

Blended at **`W_COND` = 0.50 (held)**: −0.03167 / −0.06126 / −0.07441 / −0.08620, smoothed to a
drift linear in k by least squares through the origin (β = −0.024074 per k) and **halved**
(`POSTPEAK_SHRINK = 0.50`, held, for the hindsight selection on "post-peak" — the bias is
measured over a window in which the epidemic genuinely declined, so applying it forward assumes
that decline continues and only half of it is taken):

&nbsp;&nbsp;**`PP_DRIFT` = −0.01204 / −0.02407 / −0.03611 / −0.04815**, multipliers
**0.98804 / 0.97621 / 0.96453 / 0.95299** — about **−1.20%/week**, against last round's
−0.61%/week. §4.6 shows the whole span `W_COND` = 0 → 1 moves the `+4` weekly level by only
**1.87%** (against 3.2% last round), which is why the parameter is held rather than moved.

**A consistency check on the deaths side, and it is a flag.** The deaths flat-bin conditional
bias of **+0.00993** at k = 1 and the unconditional **−0.02502** blend (at `W_COND` = 0.50, then
halved) to a central weekly deaths level of 266.355 × exp(−0.003773) = **265.4**. The adopted
ρ-based path reaches **252.1** at `+1`, i.e. **−5.0%** against the deaths-direct blend's −0.4%.
**The adopted deaths path is therefore MORE aggressive downward than the deaths-side level
evidence**, which is the opposite of last round. This is stated plainly as a named upward risk
in §4.3; it is not acted on further because the architecture is `deaths = cases × ρ` and
switching the deaths level to its own blend would break the §9.2 ascertainment link.

### 3.7 Level estimators, adopted regime ĝ, Rt proxy

**Level** (all on the Saturday grid):

| estimator | window | cases | deaths | weight |
|---|---|---|---|---|
| `m7` | 2026-12-06…12-12 | **452.0** | **266.0** | **0.60** |
| `prev7` | 2026-11-29…12-05 | **440.0** | **276.0** | 0.13 |
| `m14` | 2026-11-29…12-12 ÷ 2 | **446.0** | **271.0** | 0.10 |
| `m28` | 2026-11-15…12-12 ÷ 4 | **458.5** | **257.5** | 0.17 |
| `cohort` (Mon 12-07 … Sat 12-12, DOW-scaled) | cross-check | 433.94 | 247.68 | — |
| `monsun` (last complete Mon–Sun, w/e 12-06) | cross-check | 474.0 | 302.0 | — |

0.60×452.0 + 0.13×440.0 + 0.10×446.0 + 0.17×458.5 = 271.2 + 57.2 + 44.6 + 77.945 =
**L0_cases = 450.945**
0.60×266.0 + 0.13×276.0 + 0.10×271.0 + 0.17×257.5 = 159.6 + 35.88 + 27.1 + 43.775 =
**L0_deaths = 266.355**
**DC_NOW = 266.355 / 450.945 = 0.59066**, and `L0_deaths = L0_cases × DC_NOW` by construction.

**The weights are HELD at 0.60/0.13/0.10/0.17** for a seventh consecutive round. The blend
backtest over every daily post-peak origin reproduces the same ordering:

| blend | cases k=1 bias/RMS | cases k=4 | deaths k=1 | deaths k=4 |
|---|---|---|---|---|
| 0.50/0.15/0.13/0.22 | −0.0301 / 0.1183 | −0.0792 / 0.1520 | −0.0228 / 0.1303 | −0.0588 / 0.2081 |
| 0.55/0.13/0.12/0.20 | −0.0291 / 0.1181 | −0.0779 / 0.1518 | −0.0219 / 0.1294 | −0.0574 / 0.2078 |
| **0.60/0.13/0.10/0.17 (adopted)** | **−0.0279 / 0.1184** | −0.0766 / 0.1520 | **−0.0209 / 0.1290** | −0.0559 / 0.2078 |
| 0.70/0.10/0.05/0.15 | −0.0262 / 0.1185 | −0.0745 / 0.1521 | −0.0194 / **0.1280** | −0.0535 / **0.2075** |
| m7 only | **−0.0184** / **0.1248** | **−0.0655** / 0.1575 | **−0.0124** / 0.1300 | **−0.0432** / 0.2110 |
| m28 only | −0.0478 / 0.1210 | −0.0987 / 0.1553 | −0.0390 / 0.1463 | −0.0804 / 0.2131 |

m7-heavier blends still have the smaller |bias| at every k for both metrics, and m7-only still
has the **largest** k = 1 RMS (0.1248 against 0.1184). Unlike last round, m7 is no longer the
lowest of the four estimators, so the specific reason for not moving further toward m7 has
weakened — but the Friday grid still reads the trailing week at 490 against the Saturday grid's
452, so source 14's prescription still applies and the weights are held rather than moved on one
round's evidence.

**Growth.** Seven estimators per metric, each on that metric's own non-overlapping Saturday
series:

| estimator | cases | deaths |
|---|---|---|
| 7-on-7 ratio | **1.02727** | **0.96377** |
| 2-week vs previous 2-week | 0.97310 | 1.05386 |
| 3-week vs previous 3-week | 1.00846 | 1.03676 |
| 4-week vs previous 4-week | 0.98851 | 1.00572 |
| post-peak average (from w/e 2026-08-15, 17 weeks) | 0.97883 | 0.98160 |
| log-linear regression, last 4 weekly levels | 0.99254 | 1.04067 |
| log-linear regression, last 6 weekly levels | 0.99978 | 1.03851 |
| **mean — adopted ĝ** | **0.99550** | **1.01727** |

* **Cases: ĝ = 0.99550/week (−0.45%)**, against 0.97838 last round. Daily r = −0.000644.
  **Rt proxy** at a 15.4-day generation interval = 0.99550^(15.4/7) = **0.9901**. Halving time
  **154 weeks** — essentially flat. **Two of seven estimators above 1**, and the split is the
  mirror of last round's: the 7-on-7 ratio is now **above** 1 (1.027) while the 2-week ratio is
  **below** (0.973), i.e. the one-week read is up and the two-week block is down — the signature
  of a single swing week in either direction, not a trend.
* **Deaths: ĝ = 1.01727/week (+1.73%). Rt proxy = 1.0384.** Doubling time 40.5 weeks. **Five of
  seven estimators above 1** (against six last round), and the 7-on-7 ratio has flipped to 0.964.
* **Alignment: see the seven-grid table in §3.2.** Cases take branch A on four of seven grids;
  deaths take branch B on all seven.

---

## 4. Deliverable 3.1 — Numbers

`forecasts/all/numbers/2026-12-15_full.csv` — **16 rows** (2 metrics × 2 types × 4 horizons).

### 4.1 Construction (four passes, 120,000 published paths, seed 20261215)

1. **Level.** `L0_cases = 450.945` from §3.7. Each path draws a shared level factor
   `LogNormal(0, LEVEL_LOGSD)` with **`LEVEL_LOGSD` cut 0.085 → 0.075**: the four blend
   estimators now span **4.2%** (440–458.5) against 12.2% last round, and the seven weekly grids
   span **8.4%** (452–490) against 15.9%. The raise of last round is partly given back; it is
   not returned all the way to 0.070 because the Mon–Sun cross-checks still span 434–474 and the
   publication lag is three days.
2. **Bloc shares.** `s_Ituri ~ N(0.4429, 0.040)`, `s_other ~ N(0.0619, 0.018)`, Nord-Kivu the
   remainder, renormalised — the carried composition of §3.5.
3. **Bloc growth.** Attractors 0.97729 / 1.04153 / 0.96637, AR(1) memory 0.72, per-bloc
   innovation sds 0.085 / 0.105 / 0.170.
4. **Regime shocks**, per bloc, persistent from a uniformly chosen week: **exactly symmetric** —
   up 0.09 / 0.09 / 0.10 against down 0.09 / 0.09 / 0.10 (up mean +0.28 sd 0.14; down mean −0.25
   sd 0.12).
5. **Blend** toward flat persistence, geometric, **`W_BLOC = 0.05`**, times the
   phase-conditional drift `exp(PP_DRIFT_k)` of §3.6.
6. **Structural model error:** a widening random walk on the national log level, week-k step
   sd = **0.100·√k**. Symmetric in log, hence median-neutral.
7. **Reporting artifacts:** **12%** of blocks get a multiplicative shock — half a backlog
   release (×1.12–1.50), half a reporting gap (×0.68–0.92) — with 45% of the excess borrowed
   back from the next block.
8. **Deaths** = the path's reported case level × the mean-reverting reported D/C of §3.3:
   `dc_target ~ N(0.535, 0.045)`, `φ ~ N(0.55, 0.25)` clipped to [0,1],
   `ρ_k = dc_target + (0.59066 − dc_target)·φ^k`, times `LogNormal(0, 0.060)` per block, clipped
   to [0.25, 0.85].
9. **Observation noise — derived from the series, not typed.**
   `OBS_LOGSD = max(floor, sqrt( OBS_SHARE · WOW_SD² / 2 − 1/L0 ))` with `OBS_SHARE = 0.70`,
   `WOW_SD` the sd of the last ten week-on-week log changes on the model grid (**0.0825** cases,
   **0.1087** deaths), and floors 0.020 / 0.030. Both land **at their floors** this round
   (raw values 0.0128 and 0.0195), because week-to-week variability has fallen. The predictive
   spread is therefore dominated by **level and regime uncertainty**, which is the honest
   description of where this forecast's uncertainty lives.
10. **Exposure.** Each block's Poisson intensity is the weekly-equivalent level ×
    `EXPC/EXPD ÷ 7`, i.e. ×**1.14734 (cases)** and ×**1.13598 (deaths)** at `+1` and ×1.000 at
    `+2..+4`. Weekly-equivalents for the regime test are the exact inverse.
11. `cumulative = anchor + cumulative sum of new` **on every path**; quantiles are read off the
    path distribution, never added.
12. **Bulk administrative death revision:** probability **0.05** per block, shift
    **±Uniform(50, 320)**, floored at 0, two-sided. Held.

**Four passes.** *Pass 1* (30,000) measures the model's natural width for **cases** and sets
either `widen` or a median-preserving `shrink`. *Pass 1b* (30,000, case adjustment applied) does
the same for **deaths**. *Pass 2* (50,000, both applied) sets `align`, a pure multiplicative
shift so the published median equals the documented central mechanism path. *Pass 3* (120,000)
is published.

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| target log-sd, cases | 0.1584 | 0.2256 | 0.2927 | 0.3599 |
| intrinsic log-sd, cases | 0.1568 | 0.2200 | 0.2810 | 0.3478 |
| adjustment, cases | widen 0.0224 | widen 0.0497 | widen 0.0822 | widen 0.0928 |
| target log-sd, deaths | 0.2280 | 0.3087 | 0.3893 | 0.4700 |
| intrinsic log-sd, deaths | 0.2130 | 0.2769 | 0.3444 | 0.4055 |
| adjustment, deaths | widen 0.0814 | widen 0.1363 | widen 0.1815 | widen 0.2376 |
| `align_c` | 0.9989 | 1.0014 | 0.9990 | 0.9991 |
| `align_d` | 0.9990 | 0.9951 | 0.9929 | 0.9864 |

No `shrink` was needed this round for either metric — the model's intrinsic width is below target
at every horizon, because `OBS_LOGSD` fell to its floors and `LEVEL_LOGSD` was cut. All
adjustment factors and both align vectors are computed by the script from the pilots, not typed.

**The documented central mechanism path, with arithmetic.**
`R_k = 0.4429·0.97729^k + 0.4952·1.04153^k + 0.0619·0.96637^k` = **1.008425 / 1.018003 /
1.028761 / 1.040729**; blended at `W_BLOC = 0.05`, `R_k^0.05` = 1.000420 / 1.000893 / 1.001419 /
1.001998; times `exp(PP_DRIFT_k)` = 0.988032 / 0.976215 / 0.964533 / 0.952991; times
`L0_cases = 450.945`:

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| combined multiplier | 0.988450 | 0.977085 | 0.965902 | 0.954897 |
| **central weekly-equivalent cases** | **445.74** | **440.61** | **435.57** | **430.61** |
| × exposure (1.14734 / 1 / 1 / 1) → **central NEW cases** | **511.4** | **440.6** | **435.6** | **430.6** |
| ρ (reported D/C, weekly) | 0.56561 | 0.55184 | 0.54426 | 0.54009 |
| **central weekly-equivalent deaths** | **252.11** | **243.15** | **237.06** | **232.57** |
| × exposure (1.13598 / 1 / 1 / 1) → **central NEW deaths** | **286.4** | **243.1** | **237.1** | **232.6** |

### 4.2 Published medians and the arithmetic behind them

| metric | type | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|
| cases | new | **511** | **441** | **435** | **432** |
| cases | cumulative | **13,721** | **14,167** | **14,610** | **15,051** |
| deaths | new | **286** | **243** | **237** | **232** |
| deaths | cumulative | **6,884** | **7,132** | **7,376** | **7,616** |

* **Against the level — and mind the eight-day block.** The `+1` case median of **511** is an
  **eight-day** total; its weekly equivalent is 511 / 1.14734 = **445.4**, i.e. **−1.2%** on
  `L0_cases` = 450.945 and **−1.5%** on the anchor week's 452. At `+2..+4` the medians *are*
  weekly levels: 441 / 435 / 432, i.e. **−2.2% / −3.5% / −4.2%** on L0. **A slowly declining
  case path, ≈ −1.15%/week over four weeks**, against a measured current regime of −0.45%/week
  that α = 0 deliberately does not extrapolate and a flat-bin phase read of −3.6%/week of which
  the drift takes half.
* **Deaths revert only partway.** The `+1` death median of **286** is an eight-day total; weekly
  equivalent 286 / 1.13598 = **251.8**, i.e. **−5.5%** on `L0_deaths` = 266.355 and **−5.3%** on
  the anchor week's 266. By `+4` the weekly level is 232, **−12.8%** on the anchor week. Last
  round the equivalent `+1` figure was −11.0%; halving that reversion is the round's headline
  deaths change.
* `+1` cumulative = 13,210 + 511 = **13,721** ✓; deaths 6,598 + 286 = **6,884** ✓. **The identity
  holds at all 19 quantiles for both metrics by construction** (cases lo90 13,210 + 393 = 13,603
  ✓; hi90 13,210 + 668 = 13,878 ✓; deaths lo90 6,598 + 195 = 6,793 ✓; hi90 6,598 + 415 = 7,013 ✓)
  — enforced in the script and re-verified by the validator.
* Median cumulative at `+4` = **15,051** against 13,210 + (511 + 441 + 435 + 432) = 15,029: the
  median of the sum exceeds the sum of medians by 22 cases = **1.2% of the increment**, as it
  must for a right-skewed, positively-correlated path distribution. Deaths:
  6,598 + (286 + 243 + 237 + 232) = **7,596** against the published **7,616**, i.e. **+20 deaths
  = +2.0%** of the increment — the same effect, slightly larger because the deaths distribution
  is the more skewed of the two.
* **Sanity check on the `+1` block with no model at all.** "Repeat the trailing week, scaled by
  exposure" gives 452 × 1.14734 = **518.6** cases; the published median is **511**, **−1.5%**
  below it. For deaths "repeat" gives 266 × 1.13598 = **302.2** against the published **286**,
  **−5.4%** below it. **These two are the most consequential judgments of the round**, and both
  are far smaller in magnitude than last round's (+2.4% and −11.0%). Both are comfortably inside
  the published 90% bands ([393, 668] and [195, 415]).
* **Cumulative robustness.** A flat 450.945/week with no drift and no bloc term gives cumulative
  13,210 + 450.945 × (1.14734 + 3) = **15,080** at `+4`, against the published **15,051** — a
  **0.19%** difference. **The cumulative case forecast is essentially insensitive to the
  within-window shape.**
* **Reported death-to-case ratio of the published medians:** `+1` **0.5597** (which is
  ρ₁ scaled by the two metrics' different exposures, 0.565614 × 1.13598 / 1.14734 = 0.56001 ✓),
  `+2` 0.5510, `+3` 0.5448, `+4` **0.5370** — a monotone, partial reversion from 0.59066 toward
  the 12-week 0.52347, by construction. The **cumulative reported CFR** moves from 0.49947 at the
  anchor to **0.50601** at `+4`.

### 4.3 Risks to the central path, named

* **Upward on cases — and this is the larger risk this round, because it is ONE-SIDED.** The
  adopted Saturday grid is the **minimum** of the seven weekly alignments; re-running the level
  read on the other six raises the `+1` central path by **+2.8% to +5.9%**, with none below
  (§4.6). The last complete Mon–Sun week reads 474, the Friday-ending week 490. Source 14 says
  delayed reporting biases forecasts **down**, and source 10 says the apparent stabilisation
  "may reflect reporting lags or lower reporting rather than true control". If the Wednesday
  grid is the right read, the `+4` median of 432 is roughly 6% low — placing the outturn near the
  published hi10–hi20 (**451–473**).
* **Downward on cases.** Seventeen weeks past the peak with a post-peak average of 0.979/week;
  the 2-week ratio is 0.973; five of seven estimators are below 1; the flat-bin phase statistic
  (R² 0.32, n = 61) says a read like today's has been followed by **−3.6%/week**, three times
  the drift actually applied.
* **Upward on deaths — and the model's own deaths-side evidence says so.** §3.6 shows the
  deaths-direct level blend implies a `+1` weekly level of **265.4** against the adopted
  **252.1**, i.e. the ρ route is 5.0% more aggressive downward than the deaths blend. If the
  reported D/C is a level rather than an excursion — Nord-Kivu at a 0.559 cumulative CFR and
  still gaining share at the last measurement would be the mechanism — weekly deaths stay near
  260–270 and the `+4` median of 232 is ~15% low, placing the outturn near the published
  hi40–hi50 (**295–317**). This is the single largest named risk in the set.
* **Downward on deaths.** Every backward-looking estimate of the ratio sits at 0.512–0.524; the
  7-on-7 deaths ratio has flipped to 0.964; the 7-on-7 and post-peak estimators are the two
  below 1.
* **Ambiguous in sign.** Everything that degrades access degrades *both* transmission control
  and case ascertainment: it pushes true incidence up and reported incidence down. The funding
  shortfall and unpaid health workers (source 16), and ECDC's "gaps in epidemiological
  information and limited follow-up of contacts" (source 12), are the clearest current examples.
  Priced as variance (bloc log-sds 0.085–0.170, the 12% two-sided reporting-shock mixture), never
  as a signed effect.
* **Specific to deaths, second item.** Whether another **bulk register revision** lands inside
  the window — `P_DEATH_REVISION = 0.05`, observed magnitude 314 records.

### 4.4 Interval width, and why it grows the way it does

Implied predictive log-sd of weekly-equivalent `new` (90% range ÷ 3.28971, log scale), measured
on the published ensemble, with the calibration target in brackets:

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases | **0.1613** (0.1584) | **0.2259** (0.2256) | **0.2931** (0.2927) | **0.3589** (0.3599) |
| deaths | **0.2296** (0.2280) | **0.3134** (0.3087) | **0.3913** (0.3893) | **0.4741** (0.4700) |

The targets are a **linear function of `days_from_anchor`** — the 2026-11-24 round's slope and
intercept, evaluated at 8/15/22/29 — times a metric-specific factor: **cases ×0.88 (cut from
0.93)**, **deaths ×1.00 (held)**. They grow **linearly in time**, not as √horizon, because
forecast calibration degrades roughly linearly and because the structural uncertainty here is
about *which regime the curve is in* — a question that does not resolve by averaging.

**Why the case factor was cut and the deaths factor held.** The case side remains clearly
over-dispersed (19-round RMS(z) **0.713**, last five **0.310**) and the specific new uncertainty
that held the factor at 0.93 last round — a 15.9% spread of the trailing-week level across
weekly grids — has **halved to 8.4%**. It is **not** cut to the ≈ 0.75 the last-five record
would license, because (i) the 19-round RMS(z) of 0.713, not the last five, is the relevant base
rate for tail events, and (ii) **three of the seven weekly grids would flip the case branch this
round**, a new fragility of a different kind, and the grid asymmetry means the central path could
be 6% low. The deaths factor is held because the deaths problem this round is **bias, not
width** — fixed in §3.3 — and because the deaths trailing-week level spans 266 to 302 (13.5%),
wider than the case side's, while last-five deaths RMS(z) of 0.597 is the highest of the recent
record.

The `+4` 90% interval for new cases is **[238, 775]** around 432, a factor of **3.26** (last
round 3.53); for deaths **[103, 490]** around 232, a factor of **4.76** (last round 4.80). The
deaths band is the wider of the two and visibly fat-tailed on both sides, because of the
bulk-revision mixture and the uncalibrated target. **Cumulative intervals widen far less in
relative terms** because the anchor dominates: the `+4` cumulative 90% range is
**14,547–15,788** for cases (−3.3% / +4.9% around 15,051) and **7,258–8,164** for deaths
(−4.7% / +7.2% around 7,616).

### 4.5 Ascertainment and intervention assumptions

**These are forecasts of *reported confirmed* counts, and ascertainment is assumed stable in
expectation over 2026-12-13 … 2027-01-10**, with deliberately two-sided uncertainty around that.
The evidence this round is mildly favourable rather than ambiguous: the confirmation yield rose
12% out of a smaller pending pool, the residence time shortened again, and confirmations rose —
all pointing to slightly better case-finding. Against that, ECDC's 2026-12-10 update replaces the
85.1% contact-follow-up measurement with the qualitative "gaps in epidemiological information and
limited follow-up of contacts". **No signed drift is imposed**; the two directions are priced
against each other through the **12% two-sided** reporting-shock mixture. Note that this is a
statement about *change over the window*; the *level* of ascertainment is §7's subject, and §7
moves sharply this round without any implication for §4, because a level shift that is constant
over the window cancels out of a forecast of reported counts. §9.2 states this explicitly.

The one place ascertainment is *not* assumed flat is the reported D/C ratio, where the model
carries a state in which the death net has permanently widened (step 8) — and §7 keeps the death
reporting rate well above the case rate accordingly, which is what makes the reported
death-to-case relationship consistent with the two metrics having different ascertainment.

**Intervention effects assessed, not assumed.**
*Pharmaceutical — assessed as present but immaterial inside the window.* There is **no licensed
vaccine or specific treatment for Bundibugyo virus** (sources 12, 16, 18, 20). A trial began
enrolling in **Bunia (Ituri) on 2026-10-23** (source 18) and a further candidate's arm began
dosing there in early December, with **results expected in early 2027**. By `+4` the trial is
about eleven weeks into enrolment. Any population-level effect on *reported* counts would have to
pass through an enrolment ramp, an immunity lag, the incubation period and an ~14-day
onset-to-report delay before it could touch the curve, against ~450 confirmed cases a week
nationally and 69 affected health zones. **Median effect on all 16 published numbers: zero.** It
is one reason the lower tail is left generous rather than trimmed. *(No operational, clinical or
protocol detail is used or needed for this assessment, and none was sought.)*
*Non-pharmaceutical — yes, and mostly at the border.* The measures on record are DRC's own exit
measures (Bunia commercial flights suspended since 2026-06-06; a 21-day international-travel
restriction on anyone who has been in an affected province; ECDC has assessed exit screening at
Kinshasa and Entebbe, source 12), Uganda's entry screening and temporary travel bans (ECDC
2026-11-09, now five weeks stale), and the African health ministers' 2026-10-30 decision to
**keep borders open** while strengthening cross-border surveillance (source 17). These affect
§6, not §4; the DRC exit measures have been in force throughout the window that sets λ_U, so
they are embedded in the observed zero-event record rather than applied again. ECDC's own
assessment is that exit screening "reduces risk but cannot fully prevent case exports", and
CMMID's companion airport-screening analysis concludes syndromic screening would miss most
infected travellers — both reasons the posture multipliers are mild adjustments, not switches.
Inside DRC, movement restrictions also *reduce case-finding*, a second reason not to treat them
as an unambiguous downward force on reported counts.

### 4.6 Sensitivity of the central path to the mechanism choices

From `all_forecast_trace_2026-12-15.py` (mechanism arithmetic only, so each row isolates the
choice). Weekly-equivalent cases at `+1…+4`:

| variant | weekly cases +1…+4 | `+1` vs adopted | `+4` vs adopted |
|---|---|---|---|
| **adopted** (`W_BLOC` 0.05, `W_COND` 0.50, L0 blend 450.945) | **445.7 / 440.6 / 435.6 / 430.6** | — | — |
| `W_BLOC = 0` (no provincial mechanism at all) | 445.5 / 440.2 / 435.0 / 429.7 | −0.04% | −0.20% |
| `W_BLOC = 0.08` (last round's value) | 445.8 / 440.8 / 435.9 / 431.1 | +0.03% | +0.12% |
| `W_BLOC = 0.20` | 446.3 / 441.8 / 437.4 / 433.2 | +0.13% | +0.60% |
| `POSTPEAK_SHRINK = 0` (no drift at all) | 451.1 / 451.3 / 451.6 / 451.8 | +1.21% | +4.93% |
| `POSTPEAK_SHRINK = 1.0` | 440.4 / 430.1 / 420.1 / 410.4 | −1.20% | −4.70% |
| `W_COND = 0` (unconditional drift only) | 446.8 / 442.7 / 438.6 / 434.6 | +0.23% | +0.94% |
| `W_COND = 1.0` (conditional drift only) | 444.7 / 438.6 / 432.5 / 426.6 | −0.23% | −0.93% |
| L0 = m7 (452) | 446.8 / 441.6 / 436.6 / 431.6 | +0.23% | +0.23% |
| L0 = prev7 (440) | 434.9 / 429.9 / 425.0 / 420.2 | −2.43% | −2.43% |
| L0 = m28 (458.5) | 453.2 / 448.0 / 442.9 / 437.8 | +1.68% | +1.68% |
| L0 = last complete Mon–Sun (474) | 468.5 / 463.1 / 457.8 / 452.6 | +5.11% | +5.11% |
| L0 = cohort Mon–Sat (433.9) | 428.9 / 424.0 / 419.1 / 414.4 | −3.77% | −3.77% |
| L0 = Friday-grid m7 (490) | 484.3 / 478.8 / 473.3 / 467.9 | **+8.66%** | **+8.66%** |

**And the weekly-grid counterfactual — the dominant, and this round ONE-SIDED, sensitivity.**
Re-running the whole level read on each of the seven grids:

| weeks ending | m7 | blended L0 | D/C | `+1` weekly cases | vs adopted | `+1` weekly deaths |
|---|---|---|---|---|---|---|
| **Sat 12-12 (adopted)** | 452 | **450.9** | **0.5907** | **445.7** | — | **252.1** |
| Fri 12-11 | 490 | 471.3 | 0.5893 | 465.9 | **+4.5%** | 263.2 |
| Thu 12-10 | 488 | 475.2 | 0.5916 | 469.8 | **+5.4%** | 265.9 |
| Wed 12-09 | 487 | 477.7 | 0.5805 | 472.2 | **+5.9%** | 264.4 |
| Tue 12-08 | 472 | 468.4 | 0.5837 | 463.0 | +3.9% | 260.1 |
| Mon 12-07 | 462 | 463.5 | 0.6056 | 458.2 | +2.8% | 262.9 |
| Sun 12-06 | 474 | 473.1 | 0.6025 | 467.7 | +4.9% | 267.6 |

**Two conclusions.** (i) **The blend is still doing its job on magnitude**: m7 swings 452–490
(8.4%) and the blended L0 swings 450.9–477.7 (5.9%). (ii) **But the adopted grid is the extreme
of the range, not its centre** — every alternative is higher, by +2.8% to +5.9%, which is about
a third of a `+1` predictive log-sd. This is the honest statement of the round's largest
one-sided risk, it is named in §4.3, and it is the reason `TGT_CAL_C` was cut only to 0.88. The
deaths path is again more stable across grids (252.1–267.6, a 6.1% span) *because* the ρ
reversion absorbs most of the D/C variation.

The deaths-side equivalent, holding the central case path fixed:

| `dc_target` / `φ` | ρ at +1…+4 | weekly deaths +1…+4 | `+1` vs adopted |
|---|---|---|---|
| 0.518 / 0.38 (last round's pair) | 0.5456 / 0.5285 / 0.5220 / 0.5195 | 243.2 / 232.9 / 227.4 / 223.7 | **−3.54%** |
| 0.524 / 0.38 (today's 12-week mean, fast reversion) | 0.5493 / 0.5336 / 0.5277 / 0.5254 | 244.9 / 235.1 / 229.8 / 226.2 | −2.88% |
| 0.528 / 0.50 | 0.5593 / 0.5437 / 0.5358 / 0.5319 | 249.3 / 239.5 / 233.4 / 229.0 | −1.11% |
| **0.535 / 0.55 (adopted)** | **0.5656 / 0.5518 / 0.5443 / 0.5401** | **252.1 / 243.1 / 237.1 / 232.6** | — |
| 0.535 / 0.38 | 0.5562 / 0.5430 / 0.5381 / 0.5362 | 247.9 / 239.3 / 234.4 / 230.9 | −1.67% |
| 0.545 / 0.65 | 0.5747 / 0.5643 / 0.5575 / 0.5532 | 256.2 / 248.6 / 242.8 / 238.2 | +1.60% |
| no reversion at all (ρ ≡ 0.59066) | 0.5907 × 4 | 263.3 / 260.3 / 257.3 / 254.3 | **+4.43%** |

The full span is **7.9%** on the `+1` death median — narrower than last round's 10.0%, because
`DC_NOW` is now closer to the target. That span is the honest size of the §3.3 judgment, and it
is about a third of a `+1` deaths predictive log-sd (0.230).

---

## 5. Deliverable 3.2 — Turning points

`forecasts/all/turning_points/2026-12-15_full.csv` — **40 rows** (2 metrics × 5 events × 4
horizons).

### 5.1 Current dynamics of *new* reported counts (each metric from its own series)

* **New confirmed cases — a flat curve that took back last week's fall.** Weekly levels on the
  model grid: 651 (peak, w/e 08-15) → … → 503 → 453 → 456 → 445 → 497 → 440 → **452**. The last
  week is **+2.7%** on the week before, **−30.6%** on the peak and **+0.2%** on `L0`. Seven
  growth estimators average **ĝ = 0.99550/week (−0.45%)**, with **two above 1** — and the split
  has inverted since last round: the 7-on-7 ratio is now **1.027** while the 2-week ratio is
  **0.973**, i.e. the one-week read is up and the two-week block is down, which is the signature
  of week-to-week swing rather than trend. Daily r = −0.000644; **Rt proxy 0.9901** at a 15.4-day
  generation interval; halving time 154 weeks. **Read: an essentially flat curve, oscillating in
  a 440–500 band for seven weeks, with an 8.4% weekly-grid spread that is entirely on the upside
  of the adopted read.**
* **New confirmed deaths — still read as growing, but by half as much.** Weekly levels 365 (peak)
  → … → 220 → 245 → 242 → 246 → 276 → **266**. The 7-on-7 ratio is now **0.9638** (it was 1.1220),
  the 2-week ratio 1.0539, the 3-week 1.0368, the 4-level regression 1.0407; the post-peak average
  (0.9816) and the 7-on-7 are the two below 1. Seven estimators average **ĝ = 1.01727/week
  (+1.73%)**, against 1.03101 last round; **Rt proxy 1.0384**; doubling time 40.5 weeks. **Read:
  the November–December rise in reported deaths is still there on the longer windows but the
  one-week read has turned over, and the week's record death share of resolutions (0.680) says
  that the rise is at least partly about who leaves the care pipeline, not only how many enter
  it.**

### 5.2 Operationalisation

For each path and horizon k: `W_k = new_k × 7 / dowsum_k` (the weekly-equivalent level — this
round `dowsum_1 = 8.0314` for cases and `7.9519` for deaths, and 7 exactly at `+2..+4`),
`c_k = ln(W_k / L₀)` the **net endpoint** change against the adopted current level, and
`m_k = k · ln ĝ` the current-regime projection. Constants, unchanged from every previous round:
`P = ln 1.075 = 0.072321`, `b = 0.090`/week, `u = 0.040`. Reference levels: **L₀_cases =
450.945** and **L₀_deaths = 266.355** (§3.7).

**Branch selection.** The branch is chosen by whether branch A is non-degenerate at all four
horizons — i.e. whether its `plateau` band `(min(m_k + u, P), P]` is non-empty for k = 1…4,
which requires `ln ĝ ≤ (P − u)/4 = 0.008080`, i.e. **ĝ ≤ 1.00811**.

* **Cases: ĝ = 0.99550 → branch A**, with a margin of **+1.27%**, but **only four of seven weekly
  grids agree** (Wed 1.00919, Thu 1.01511, Fri 1.02418 would take branch B). This is the most
  fragile branch call of the series, and §5.4 says what would change.
* **Deaths: ĝ = 1.01727 → branch B**, with a margin of **−0.90%**, and **all seven grids agree** —
  a stronger call than last round's 6 of 7.

| regime | **branch A** rule on `c_k` (cases) | **branch B** rule on `c_k` (deaths) |
|---|---|---|
| `reacceleration` | `c_k > P` | `c_k ≥ m_k + b·k` |
| `peak_decline` | not reaccel. and `c_k ≤ m_k − b·k` | `c_k < −P` |
| `continued_trend` | not reaccel., not peak, and `c_k ≤ min(m_k + u, P)` | not peak, not reaccel., and `c_k ≥ max(m_k − u, −P)` |
| `plateau` | everything else | everything else |

**Thresholds, expressed directly as counts on the published `new` scale** (so they can be read
straight off the Numbers CSV; `+1` carries the eight-day exposure factor, `+2..+4` do not):

| metric | | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|
| cases (A) | `peak_decline` if new < | **470.7** | **373.3** | **339.6** | **309.0** |
| cases (A) | `continued_trend` / `plateau` boundary | **536.1** | **465.1** | **463.0** | **461.0** |
| cases (A) | `plateau` / `reacceleration` boundary | **556.2** | **484.8** | **484.8** | **484.8** |
| deaths (B) | `peak_decline` if new < | **281.5** | **247.8** | **247.8** | **247.8** |
| deaths (B) | `plateau` / `continued_trend` boundary | **295.7** | **264.8** | **269.4** | **274.1** |
| deaths (B) | `continued_trend` / `reacceleration` boundary | **336.8** | **330.0** | **367.3** | **408.8** |

### 5.3 Published probabilities, and how each follows from the Numbers distribution

Every probability is the **weight of Numbers paths falling in that regime** — the same 120,000
paths, classified one by one. No path is classified from the median.

| metric | horizon | continued_trend | any_substantial_change | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|
| cases | +1 | **0.33** | 0.67 | 0.09 | 0.29 | 0.29 |
| cases | +2 | **0.37** | 0.63 | 0.07 | 0.23 | 0.33 |
| cases | +3 | **0.38** | 0.62 | 0.06 | 0.20 | 0.36 |
| cases | +4 | **0.40** | 0.60 | 0.05 | 0.18 | 0.37 |
| deaths | +1 | 0.22 | **0.78** | 0.09 | **0.47** | 0.22 |
| deaths | +2 | 0.23 | **0.77** | 0.09 | **0.53** | 0.15 |
| deaths | +3 | 0.24 | 0.76 | 0.09 | **0.55** | 0.12 |
| deaths | +4 | 0.25 | 0.75 | 0.09 | **0.55** | 0.11 |

*(Values are path fractions rounded to 2 dp, with the largest regime absorbing the ≤0.01
rounding residual so the four sum to exactly 1 and `any_substantial_change` = plateau +
peak_decline + reacceleration exactly.)*

**Worked trace for cases at `+1`, readable straight off the Numbers CSV.** L₀ = 450.945,
exposure factor 1.14734, ĝ = 0.99550 so `m₁ = −0.004510`; branch A.
* `peak_decline` needs `c₁ ≤ m₁ − b = −0.094510`, i.e. weekly ≤ 450.945 × 0.909819 = 410.28, i.e.
  new₁ ≤ 410.28 × 1.14734 = **470.7**. The CSV has lo50 = 462 (25th pct) and lo40 = 473 (30th),
  so F(470.7) ≈ 0.250 + 0.05 × (470.7 − 462)/(473 − 462) = **0.290** → published **0.29** ✓.
* `continued_trend`'s upper bar is `c₁ = min(m₁ + u, P) = +0.035490`, weekly 467.23, new₁ =
  **536.1**. The CSV has hi20 = 531 (60th) and hi30 = 541 (65th), so
  F ≈ 0.600 + 0.05 × (536.1 − 531)/(541 − 531) = **0.626**, and continued ≈ 0.626 − 0.290 =
  **0.336** → published **0.33** ✓.
* `plateau`'s upper bar is `c₁ = P = 0.072321`, weekly 484.77, new₁ = **556.2**. The CSV has
  hi40 = 553 (70th) and hi50 = 566 (75th), so
  F ≈ 0.700 + 0.05 × (556.2 − 553)/(566 − 553) = **0.712**, and plateau ≈ 0.712 − 0.626 =
  **0.086** → published **0.09** ✓.
* `reacceleration` = 1 − 0.712 = **0.288** → published **0.29** ✓.

**Worked trace for deaths at `+2` (branch B, a whole week so no exposure factor).**
L₀ = 266.355, ĝ = 1.01727 so `m₂ = +0.034244`; `b·2 = 0.180`.
* `peak_decline` needs `c₂ < −P = −0.072321`, i.e. new₂ < 266.355 × 0.930233 = **247.8**. The CSV
  has median = 243 (50th) and hi10 = 252 (55th), so
  F ≈ 0.500 + 0.05 × (247.8 − 243)/(252 − 243) = **0.527** → published **0.53** ✓.
* `plateau`'s upper bar (= `continued_trend`'s lower bar) is `c₂ = max(m₂ − u, −P) = −0.005756`,
  new₂ = **264.8**. The CSV has hi20 = 262 (60th) and hi30 = 272 (65th), so
  F ≈ 0.600 + 0.05 × (264.8 − 262)/(272 − 262) = **0.614**, and plateau ≈ 0.614 − 0.527 =
  **0.087** → published **0.09** ✓.
* `reacceleration`'s bar is `c₂ = m₂ + 0.180 = +0.214244`, new₂ = **330.0**. The CSV has
  hi70 = 330 (85th), so F ≈ **0.850**, and reaccel = 1 − 0.850 = **0.150** → published
  **0.15** ✓; `continued_trend` ≈ 0.850 − 0.614 = **0.236** → published **0.23** ✓.

`all_forecast_validate_2026-12-15.py` re-derives **all 32** of these boundary probabilities from
the published Numbers quantiles alone, by linear interpolation of the empirical CDF, with every
model constant (L₀, ĝ, the peak week, the exposures) **recomputed from `data/processed/`** rather
than taken from the generator, and requires each within 0.05 of the published value: **all 32
pass, largest gap 0.0059**.

### 5.4 Why the shape is what it is, and what is fragile about it

* **Cases: `continued_trend` is the modal regime at every horizon (0.33 → 0.40), for the first
  time in several rounds.** The reason is arithmetic: with ĝ ≈ 1 the `continued_trend` band is at
  its widest — from 309 to 461 new cases a week at `+4`, a 49%-wide window — and the central path
  (432 at `+4`) sits comfortably inside it. Last round ĝ = 0.978 narrowed that band from above
  and pushed mass into `plateau`; this round `plateau` collapses back to a 0.05–0.09 sliver
  because `continued_trend` and `plateau` nearly coincide when ĝ ≈ 1 and `continued_trend`
  absorbs the overlap.
* **Cases: `reacceleration` rises 0.29 → 0.37, and that is a statement about the bar, not a
  prediction of a rebound.** Under branch A `reacceleration` is a **fixed absolute bar** — the
  path ends more than 7.5% above `L₀`, i.e. **484.8 new cases a week at every horizon from +2**.
  That bar is only **2.3% above the last complete Mon–Sun week (474)** and **2.5% below the
  w/e 11-28 level (497)**. In other words, "reacceleration" this round means little more than
  "the curve returns to the top of the band it has occupied for seven weeks", which the series
  did as recently as w/e 11-28. Read that way, 0.29–0.37 is unremarkable.
* **Cases: `peak_decline` falls 0.29 → 0.18 because its bar compounds.** With ĝ = 0.9955 the bar
  is −0.45% −9.0% = −9.4%/week compounding: 470.7 new cases at `+1` but only **309** at `+4`, a
  level the series has not seen in this outbreak. Reaching it requires the decline to *start* and
  stay steep, and the model puts 0.18 on that.
* **Deaths: `peak_decline` is the modal regime at 0.47–0.55, and this needs reading carefully.**
  Under branch B `peak_decline` means "ends more than 7.5% **below the current level**", i.e.
  **below 247.8 deaths a week**. Four of the last six weekly death levels (220, 245, 242, 246)
  are at or below that bar; only 276 and 266 are above. So the published 0.55 is **P(weekly
  deaths return to the range they occupied through November)**. At `+1` the bar is 281.5 new
  deaths over eight days against a median of 286, which is why the `+1` probability (0.47) is the
  lowest of the four and is **below 0.5**: the central path sits just *above* the bar.
* **Deaths: `reacceleration` falls 0.22 → 0.11 because its bar compounds upward.** It requires
  +1.73% +9.0% = +10.7%/week compounding: 336.8 new deaths at `+1` rising to **408.8** at `+4`, a
  level never recorded in this outbreak (the peak week was 365).
* **What is fragile.** (i) **The CASE branch — the fragile one this round.** Three of seven grids
  (Wed, Thu, Fri) give ĝ_cases above 1.00811 and would take branch B, under which `peak_decline`
  would become the fixed bar (below 419 cases/week) and `reacceleration` the compounding one;
  `peak_decline` at `+4` would roughly double and `reacceleration` would roughly halve. Four of
  seven support A, which is why it is adopted on the mechanical rule, but the reader should know.
  (ii) **`L₀` itself**: on the Wednesday grid L₀_cases = 477.7 rather than 450.9, which would
  move every case bar up 5.9% and shift roughly 0.06 of probability from `reacceleration` into
  `peak_decline` at `+1`. (iii) The regimes are defined on the **reported** series, so the
  reporting artifacts of §3.1 and §3.4 can change them: a backlog release inside a horizon block
  pushes paths into `reacceleration`, a publication gap into `peak_decline`. With
  `P_REPORT_SHOCK` at 0.12 this is a meaningful but not dominant share of
  `any_substantial_change`. (iv) **Last round's deaths modal call of `peak_decline` (0.52) did
  not happen** — weekly deaths came in at 266 against a 248 bar. The bar is in the same place
  this round, and the central path is now **above** it at `+1`, which is the model's own
  correction to that miss.

---

## 6. Deliverable 3.3 — Spillover

`forecasts/all/spread/2026-12-15_full.csv` — **80 rows** (9 neighbours + `ANY_NEIGHBOUR`, each
2 events × 4 horizons).

### 6.1 Mechanism — and it is externally validated this round

Importation into neighbour *i* is a Poisson process whose intensity is proportional to the
**same path's** cumulative reported DRC confirmed cases:

&nbsp;&nbsp;`Λ_imp,i(k) = λ_U · ξ · w_i · posture_i · Σ_{j≤k} new_j`

**The functional form is newly validated.** CMMID (source 11) tested exactly this
proportionality on the 2014–2016 West African epidemic and found **no significant deviation from
linear scaling with the time-varying number of source cases (estimated scaling exponent 0.98,
95% CI 0.60–1.36, P = 0.86)**. That is a direct, independent check on the central modelling
choice of this deliverable, and it is the first one the evidence base has contained.

* `λ_U` — the export hazard **per reported DRC case** on the Uganda corridor, re-estimated
  mechanically from the repo. Uganda recorded new confirmed cases on **9 distinct report days**
  over the first **1,048** DRC confirmed cases (to 2026-06-21) and **zero** over the following
  **12,162** (to the anchor 13,210). The early regime — no border screening, outbreak not yet
  characterised — is down-weighted (×0.03) rather than discarded. Two corridor transits that
  produced **no confirmed Uganda case** are each counted as **half an event**: the Kenya index
  case, which travelled from DRC **via Uganda**, and the Nigeria case of 2026-10-20, a traveller
  **from Uganda**. `λ_U ~ Gamma(a, rate b)` with `a = 0.5 + 0.03×9 + 0.5 + 0.5 = 1.77` and
  `b = 12,162 + 0.03×1,048 = 12,193.44`, mean **1.45160 × 10⁻⁴ per reported DRC case** —
  **−3.7%** on last round's 1.50748 × 10⁻⁴, entirely from 452 more DRC cases accruing with zero
  events.
  **No separate forward decay is added**, although CMMID finds the export risk per source case
  fell 4.6%/week (1.7–7.4%) over the 2014–2016 epidemic and was 73% lower after the peak. The
  Gamma posterior already produces a decay of the same order mechanically (−3.7% this round), and
  adding both would double-count. As a cross-check: applying CMMID's 73% post-peak reduction to
  this outbreak's whole-corridor crude rate (9 event-days / 13,210 cases = 6.81 × 10⁻⁴) gives
  1.84 × 10⁻⁴, i.e. **+27%** on the adopted λ_U — 0.24 log-units, well inside ξ's spread
  (log-sd 0.35, so 0.68 sd). The adopted λ_U is therefore not implausibly low on external
  evidence, and the direct observation (zero events in 12,162 reported cases) is the stronger
  evidence anyway.
* `ξ ~ LogNormal(−½·0.35², 0.35)`, mean-preserving — a **shared** export-intensity factor.
* `posture_i` — a forward multiplier for the border measures on record: **Uganda 0.92** (raised
  from 0.90), **South Sudan 1.08** (held), **Rwanda 1.05** (held), all others 1.00. Uganda's
  continued small decay is the same reasoning as the last two rounds: the original 0.85 rested on
  ECDC's **2026-11-09** statement that Uganda "maintains entry screening and temporary travel
  bans to and from DRC"; that statement is now five weeks old, ECDC's 2026-12-10 update describes
  exit screening at Kinshasa and Entebbe but says nothing about Uganda's entry measures, Uganda's
  own outbreak has been declared over, and the 2026-10-30 ministerial agreed to keep borders
  open. Silence is not evidence of removal, so the step stays +0.02/round rather than jumping
  to 1.00.

**Dependence assumption for ANY_NEIGHBOUR, stated and justified.** Neighbours are
*conditionally independent given* (a) the shared DRC reported-incidence path drawn from the
Numbers ensemble and (b) the shared export-intensity factor ξ. Both are genuine common drivers —
one national epidemic, one national export environment — so the marginals are **positively
dependent**, and ANY is read directly off the joint simulation (the fraction of paths on which
at least one neighbour records the event), never from a product formula. After rounding, ANY is
clamped into `[max_i p_i, min(1, Σ_i p_i)]` of the published per-neighbour values; **the clamp
was not binding at any horizon for either event** (raw ANY imported 0.114 / 0.198 / 0.266 / 0.326
against bounds [0.064, 0.123] / [0.115, 0.225] / [0.159, 0.320] / [0.201, 0.410]).

### 6.2 Corridor weights, and how the DRC trajectory near each border enters

Each `w_i` combines (1) the share of **currently active** DRC transmission in provinces adjacent
to *i*, (2) movement-corridor intensity, and (3) the neighbour's ability to detect and officially
confirm a case. **Seven of nine are HELD**, because the incidence shares that set them (Nord-Kivu
49.5% · Ituri 44.3% · Haut-Uélé 5.6% · other 0.6%) come from source 15 and **could not be
refreshed**. **Two are raised**, on a second and independent line of evidence that entered the
base this round.

| neighbour | adjacent DRC provinces (share of *current* incidence) | corridor | `w_i` | `posture` | `q_i` | imported by +4 |
|---|---|---|---|---|---|---|
| **Uganda** | Ituri (44.3%) **and** Nord-Kivu (49.5%) — **93.8% of the active epidemic**; the Kasindi–Mpondwe axis carried the Kenya case out of DRC | 7 PoEs, ~4,357 mean daily passengers (repo, pre-restriction), now restricted to screened essential travellers | **1.000** | **0.92** ↑ | 0.22 | **0.201** |
| **South Sudan** | Ituri's Aru/Aba northern tip; Haut-Uélé (5.6%, 8 of 13 health zones) including Dungu on the border | substantial informal and displacement movement; Kampala tripartite surveillance initiative; IOM PoE support | **0.255** | **1.08** | 0.55 | **0.069** |
| **Rwanda** | Nord-Kivu (Goma–Rubavu) and Sud-Kivu (3 cases). Nord-Kivu is the largest bloc at the last measurement | very high volume; Kigali is a major air hub; but the active Nord-Kivu caseload is Beni/Butembo/Mandima, ~250–350 km north of Goma | **0.195** ↑ | 1.05 | 0.26 | **0.054** |
| **Central African Republic** | Bas-Uélé (13), Nord Ubangi (10), Sud Ubangi (2) — all static at the last measurement | Zongo–Bangui is a major crossing | **0.120** | 1.00 | 0.55 | 0.031 |
| **Burundi** | Sud-Kivu — Uvira–Gatumba; Sud-Kivu static at 3 cases | busy crossing, very small adjacent incidence | **0.062** | 1.00 | 0.45 | 0.017 |
| **Republic of the Congo** | Sud-Ubangi / Nord-Ubangi / Équateur river borders | river crossings; Kinshasa–Brazzaville | **0.055** | 1.00 | 0.47 | 0.015 |
| **Tanzania** | Lake Tanganyika ferries from Sud-Kivu / Tanganyika | low by land and far from active zones, but Dar es Salaam is a major air hub | **0.040** ↑ | 1.00 | 0.34 | 0.010 |
| **Zambia** | Haut-Katanga (Kasumbalesa) — no cases | very high trade volume but ~1,500 km from the epidemic | **0.028** | 1.00 | 0.36 | 0.007 |
| **Angola** | Kongo Central / Kwango / Lualaba — no cases | far | **0.022** | 1.00 | 0.38 | 0.006 |

**Why Rwanda and Tanzania moved.** ECDC's modelling overview (source 9) reports that **Epistorm
estimated the relative importation risk highest for Rwanda, Tanzania and Kenya, together ≈54% of
the relative risk**. That is an air-travel-flow model, so it ranks hubs (Kigali, Dar es Salaam,
Nairobi) above pure land adjacency — and its air channel has since been borne out twice, by
Kenya (9 cases) and by Nigeria (1 case, from Uganda). The moves are deliberately small (+5% on
Rwanda, +18% on Tanzania, both small weights) because the **land-border channel is the one the
within-Africa record supports** — CMMID (source 11): "transmission to non-neighbouring countries
within Africa is historically rare… neighbouring countries immediately bordering the outbreak are
at highest risk", with only one of the six African countries affected in 2014–2016 not sharing a
land border with another affected country — and because the Epistorm analysis is from June.

**How §4 and §5 enter each neighbour's number.** The hazard is proportional to the *same* path's
cumulative reported incidence, so the spillover block inherits the Numbers distribution exactly:
the median cumulative DRC reported cases over the four blocks are **511 / 957 / 1,400 / 1,841**,
which is the Numbers CSV's median cumulative minus the anchor (13,721 − 13,210 = 511;
14,167 − 13,210 = 957; 14,610 − 13,210 = 1,400; 15,051 − 13,210 = 1,841) **to the unit**. The
`+4` exposure is **−1.9%** on last round's 1,877, which with λ_U's −3.7% and Uganda's posture
+2.2% is the whole of this round's movement.

### 6.3 Local transmission

Local transmission requires an importation, then `Bernoulli(q_i)`, then a full generation: the
secondary case is confirmed at `t_import + Gamma(mean 15.4 d, sd 9.3 d) + Gamma(mean 5 d,
sd 3 d)`. This is computed exactly, not by a first-event approximation:
`Λ_loc,i(k) = λ_U ξ w_i posture_i q_i Σ_j new_j · A_{j,k}`, with `A_{j,k}` the precomputed daily
convolution of the two gammas against block j's day-of-week profile
(A = [[0.0088, 0.1466, 0.4458, 0.7118], [0, 0.0048, 0.1263, 0.4235], [0, 0, 0.0048, 0.1263],
[0, 0, 0, 0.0048]]). This makes `local_transmission ≤ imported_case` true by construction and
puts essentially zero probability inside the `+1` block for every neighbour.

**All `q_i` are unchanged.** No neighbour event has occurred on which to re-estimate; Kenya's
chain is recorded closed and **Nigeria was declared Ebola-free on 2026-12-07** (source 12).
`q_Uganda = 0.22` remains the lowest of any neighbour (crossings limited to screened essential
travellers, transit barred for anyone with recent DRC travel, 21-day quarantine for returning
citizens), and the same measures *raise* the chance an importation itself is confirmed, which is
carried by `posture` on the importation arm — the two effects pull in opposite directions on the
two events, and the file shows it.

### 6.4 Published ANY_NEIGHBOUR and the bounds

| event | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| imported_case | **0.114** | **0.198** | **0.266** | **0.326** |
| local_transmission | **0.000** | **0.000** | **0.003** | **0.008** |

Bound check at `+4` for `imported_case`: `max_i p_i = 0.201` (Uganda) ≤ **0.326** ≤
`Σ_i p_i = 0.201 + 0.069 + 0.054 + 0.031 + 0.017 + 0.015 + 0.010 + 0.007 + 0.006 = 0.410` ✓.
For `local_transmission` at `+4`: 0.006 ≤ **0.008** ≤ 0.008 ✓. All 20 series are non-decreasing
across `+1…+4` and `local ≤ imported` at all 40 cells — checked by the validator on the rounded,
published values.

**Movement from last round.** ANY imported at `+4` **0.339 → 0.326**; Uganda 0.212 → **0.201**;
South Sudan 0.075 → **0.069**; Rwanda 0.054 → **0.054** (the +5% weight exactly offsets the
exposure and λ_U falls); CAR 0.033 → 0.031; Burundi 0.017 → 0.017; RoC 0.016 → 0.015; Tanzania
0.010 → 0.010; Zambia 0.008 → 0.007; Angola 0.006 → 0.006. ANY local at `+4` 0.009 → 0.008.
**The whole table drifts down by 3–5%**, which is the correct result: two effects compound in the
same direction this round — λ_U **−3.7%** (452 more DRC cases, no events) and four-week exposure
**−1.9%** (a declining case path against last round's flat one) — partly offset by the Uganda
posture **+2.2%** and the two raised weights.

### 6.5 Drivers I could not assess

(i) **The provincial composition itself — still the largest unassessed driver.** The weights rest
on data to 2026-11-25 and the anchor is 2026-12-12; twenty days in which the two national metrics
re-converged is more than enough for the provincial mix to have moved, and the case/death
divergence of the last two rounds could in principle be a composition story (Nord-Kivu's higher
CFR gaining further share), which would raise Rwanda and Uganda together. Nothing in the repo can
test it, and the pipeline contract forbids fetching it. (ii) Crossing volumes for any border
other than Uganda's — the repo carries PoE data only for the seven DRC→Uganda points, and even
that predates the restriction, so the 0.92 posture is a judgment, not a measurement.
(iii) Screening *coverage* or alert-system *performance* in any neighbour — the Uganda dashboard
has been static since 2026-07-28. (iv) The current displacement picture — the repo's IDP matrices
predate this outbreak; WHO and Africa CDC both name conflict and displacement as drivers, and
this is the gap most likely to make these numbers too low, particularly for South Sudan.
(v) Whether Uganda's restriction **redirects** movement to informal routes, including routes
toward Rwanda and South Sudan. (vi) Whether enforcement matches announcement anywhere.
(vii) **Province-level incidence *inside* Nord-Kivu** — whether its share is in the
Beni/Butembo north (Uganda's border) or has moved south toward Goma (Rwanda's). Rwanda's weight
of 0.195 assumes the former; if it is the latter, Rwanda's probabilities are materially too low.
(viii) **The absolute calibration of the Epistorm ranking** — source 9 reports relative risk
only, so it can reorder the weights but cannot scale them.

---

## 7. Deliverable 3.4 — Underreporting (present-state nowcast, keyed to 2026-12-12)

`forecasts/all/underreporting/2026-12-15_full.csv` — **6 rows** (3 quantities × 2 metrics).

### 7.1 The quantity

The share of **true** cases (by symptom onset) and **true** deaths (by date of death) occurring
up to 2026-12-12 that is **never** reported as confirmed. Reports that are merely pending are
*not* underreporting — they belong to §8. There are no horizons.

### 7.2 Signals triangulated — and four external estimates enter for the first time

| signal | reading | direction |
|---|---|---|
| **EXTERNAL MODEL ESTIMATES — NEW, and the decisive input** | **Epiforecasts** (via ECDC 2026-06-17): 2,321–8,011 infections (90% CrI) against **782 laboratory-confirmed** cases at 13 June → **3.0–10.2×**. **Imperial / MRC GIDA**: **1.2–2.4×** at 16 May. **Epistorm**: **1.16× (90% CrI 0.4–2.7)** at ~16 May. **Africa CDC**, August: **30–40% of cases detected** → **2.5–3.3×** (via US CDC CFA, 2026-11-02). **Every one of the four sits above the model's standing 1.62×**, and they disagree with each other by nearly an order of magnitude. | **DOWN on r_C, hard** |
| **Weighting of those estimates** | The quantity is **cumulative to the anchor**; **46.8%** of the reported cumulative count accrued before 1 September (6,186 / 13,210) and **79.2%** before 1 November (10,467 / 13,210), so the June–September phase — exactly when all four estimates were made — **dominates** it. Against that, all four are early-phase, the response has matured since, and ECDC's own caveat is that "multiple epidemic trajectories remain compatible with the available surveillance data". US CDC adds that the **current** detected proportion is **unknown**. | median moves **part** of the way; dispersion carries the rest |
| **Confirmation yield — IMPROVED, and this is the in-repo counterweight** | confirmations rose 440 → 452 while the isolation census eased 1,148.4 → 1,050.9 and the yield rose **0.0547 → 0.0614** per isolation-day (+12%), with mean residence time 18.3 → 16.3 d. More cases found per unit of pending pool — the exact reverse of last round's signal. | **up (cases)** |
| **Contact-tracing follow-up — the measurement was WITHDRAWN** | 85.1% (ECDC 2026-11-26) is now 18 days old; ECDC's 2026-12-10 update replaces it with **"gaps in epidemiological information and limited follow-up of contacts"**. A series-high number replaced by qualitative language describing follow-up as *limited* is a downgrade, not a hold. | **down (cases)** |
| **A record death share of resolutions** | 266 confirmed deaths on 391 resolutions = **0.680**, the highest in the series. The death net is catching at least as much as before. | **up (deaths)** — why `r_D` is held |
| **Share of new cases arising OUTSIDE known contact lists** | **more than 80%** (source 16, 2026-11-15); US CDC records **15–20% of cases from known contacts** as of 2026-07-12 against a 90% target. Unchanged, not relaxed. | **DOWN (cases)**, and now corroborated by a second source |
| **Community-death share** | **more than 65%** (source 16); US CDC: **67%** as of 2026-09-10. Consistent across sources, not relaxed. | down (deaths, small) |
| **Response financing and workforce** | only **$1.3bn of $2.9bn** pledged released; health workers unpaid for months (source 16). Unresolved. | down, qualitative |
| **Reported D/C vs its composition-implied value — the gap NARROWED but is still wide** | the anchor week's reported 0.58850 against a provincially-weighted **0.51179** (§3.3): a gap of **0.0767**, against 0.1155 last round. A reported ratio above what the geography implies is, at the margin, evidence that **cases** are the under-ascertained metric. | **widens the r_C vs r_D gap** |
| **Observed vs expected CFR** | reported cumulative CFR 6,598/13,210 = **0.49947** — at the very top of the BDBV historical band of **0.30–0.50** (source 20). A reported CFR pinned at the band's ceiling is itself evidence that cases are missing. | pins the *ratio* r_C/r_D |
| **External calibration of the level** | source 20's reanalysis of the 2007 Uganda BDBV outbreak found that correcting for under-ascertainment moved the CFR from 31% to 25% — a materially incomplete case count even in a 131-case outbreak with a concentrated response. This outbreak is seven months old across **eight provinces and 69 of 178 health zones**. Epiforecasts' own CFR interval is **0.28–0.61**. | anchors the level band |
| **Explicit external statement** | ECDC (source 12, 2026-12-10): "it is likely that the outbreak in DRC is larger than currently reported". WHO (source 19): conflict, insecurity, displacement and limited access hamper surveillance, case finding and contact tracing. | down, qualitative |
| **Test positivity** | WHO reported test positivity among new samples down to **12% in epi week 45** — what good testing coverage relative to true incidence looks like, and a reason not to follow the external estimates all the way down. | up, qualitative |
| **Suspected cases never tested** | **could not be assessed** — `national_cumulative_suspected_cases` ends 2026-08-04 and `..._under_investigation` ends 2026-07-11. | |
| **Serosurvey / capture–recapture / burial-registry comparison** | **could not be assessed** — none exists in-repo or in any source consulted. | |
| **Province-specific reporting rates** | **could not be assessed** — no provincial denominator of suspected cases, contacts or deaths is published. | |

### 7.3 One distribution, three monotone transforms

The case reporting rate is a logit-normal, `r_C = expit(logit(0.575) + 0.720·z)` with z ~ N(0,1);
the death reporting rate is the **comonotone** transform `r_D = expit(logit(0.575) + 0.720·z + δ)`
with `δ ~ N(0.754109, 0.310)` — the *same* z, so the two are coupled, and δ carries the evidence
that deaths are better ascertained than cases (δ_median = logit(0.742) − logit(0.575) =
1.056390 − 0.302281 = **0.754109**; the script computes it from the two medians rather than
taking it as a free parameter). Draws are **antithetic in both variates**, so the empirical
medians are *exactly* 0.575 and 0.742 with no Monte-Carlo error, and the two derived quantities
are computed from the **rounded, published** reporting rate so the file is self-consistent as
written. `underreporting_rate = 1 − r` and `underreporting_factor = 1/r` are monotone
**decreasing** transforms of the same draw, so medians map to medians and the interval bounds
swap sides. 400,000 draws.

| metric | quantity | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| cases | reporting_rate | 0.293 | 0.455 | **0.575** | 0.687 | 0.816 |
| cases | underreporting_rate | 0.184 | 0.313 | **0.425** | 0.545 | 0.707 |
| cases | underreporting_factor | 1.23 | 1.46 | **1.74** | 2.20 | 3.41 |
| deaths | reporting_rate | 0.442 | 0.629 | **0.742** | 0.830 | 0.912 |
| deaths | underreporting_rate | 0.088 | 0.170 | **0.258** | 0.371 | 0.558 |
| deaths | underreporting_factor | 1.10 | 1.20 | **1.35** | 1.59 | 2.26 |

Transform checks: 1 − 0.816 = 0.184 ✓; 1 − 0.293 = 0.707 ✓; 1/0.816 = 1.2255 → 1.23 ✓;
1/0.293 = 3.4130 → 3.41 ✓; 1/0.575 = 1.7391 → 1.74 ✓; deaths 1 − 0.912 = 0.088 ✓,
1 − 0.442 = 0.558 ✓, 1/0.442 = 2.2624 → 2.26 ✓, 1/0.742 = 1.3477 → 1.35 ✓. The validator
re-checks all **76** transform pairs against the published 3-dp rates; all pass.

**Internal consistency on the level, and it IMPROVES.** `r_C/r_D = 0.575/0.742 = 0.77493`, so the
implied **true** cumulative CFR is 0.49947 × 0.77493 = **0.38704** — nearer the middle of the
BDBV historical 0.30–0.50 band than last round's 0.41340, inside Epiforecasts' own 0.28–0.61
interval, and between the 2007 Uganda adjusted figure (0.25) and the 2012 DRC broad-definition
0.47. **The flow check.** The medians imply true current flows of 450.945/0.575 = **784
cases/week** and 266.355/0.742 = **359 deaths/week**, a flow CFR of **0.4577**. That figure
inherits the anchor's D/C of 0.5907, which §3.3 argues is substantially an excursion;
substituting the 12-week ratio-of-sums of 0.52347 gives **0.52347 × 0.77493 = 0.4057**, against
last round's 0.4281. **The cumulative check (0.38704) is the one that carries weight.**

**Movement from the prior, and what it does and does not mean.** Cases **0.618 → 0.575** (factor
1.62 → 1.74); deaths **0.742 held**; dispersion `R_LOGIT_SD` **0.650 → 0.720**; `DELTA_SD`
**0.295 → 0.310**. The widened dispersion puts the case `underreporting_factor` 90% interval at
**1.23–3.41**, which now **overlaps** the Africa CDC 2.5–3.3× range instead of lying entirely
below every external estimate — the whole point of the widening. **This is a revision of a
*level*, and it does not move §4 at all**: §4 forecasts reported counts, which depend on
*changes* in ascertainment over the window, not its level (§9.2). It is not taken further than
0.575 because the four external estimates are all early-phase and mutually inconsistent by nearly
an order of magnitude, because the one in-repo ascertainment proxy improved this round, and
because test positivity of 12% in epi week 45 is inconsistent with a reporting rate as low as
0.30–0.40 *now*.

---

## 8. Deliverable 3.5 — Late reporting (cohort week 2026-12-07 … 2026-12-13)

`forecasts/all/future_underreporting/2026-12-15_full.csv` — **18 rows** (9 per metric).

### 8.1 The quantity and the construction

The cohort is cases **by symptom onset** and deaths **by date of death** in
**2026-12-07 … 12-13**, restricted to those that **will eventually be reported as confirmed** (so
the delay CDF integrates to 1; never-reported events live in §7). `current_week_ending` =
**2026-12-13**, which is **one day beyond the anchor**: the cohort days carry ages **6 … 0**
measured from `current_week_ending` (the quantity is defined as "not yet reported *by*
`current_week_ending`"), but **the cohort's last day is not itself observed in the series** and
its contribution is projected from the metric's own trend. Cohort days are weighted by each
metric's own trend (**−0.0644%/day** for cases from ĝ = 0.99550, **+0.2446%/day** for deaths from
ĝ = 1.01727), giving mean cohort ages of **3.003 days (cases)** and **2.990 days (deaths)**.

Delay distributions are three-component gamma mixtures. The three-component shape and the heavy
slow tail follow the structure source 21 finds empirically for reporting backfill; the
right-truncation arithmetic is the standard one of Höhle & an der Heiden, evaluating each cohort
day's survival function at its age.

**Cases (onset → confirmed report), mean 14.03 days (was 14.25) — the live arm is SPED:**

| weight | mean | sd | what it is |
|---|---|---|---|
| **0.545** | **7.8 d** ↓ | 4.6 | live case-finding: onset → alert → sample → sitrep. **Sped 8.2 → 7.8 d.** Last round this arm was *held* because its signals cancelled; this round all three agree. The isolation census eased again (weekly mean 1,148.4 → 1,050.9) and the implied mean residence time fell **18.3 → 16.3 days** (29.7 three weeks ago); the yield rose **0.0547 → 0.0614** (+12%); and confirmations themselves **rose** 440 → 452, which resolves last round's ambiguity in favour of a faster pipeline. The arm is sped **4.9%**, less than the 11% the residence time moved, because residence time conflates delay with ascertainment. |
| **0.330** | 12.6 d | 5.5 | detection at or after death: onset → death (~9.3 d) + ~3 d to confirm and publish. 49.9% of confirmed cases have died and >65% of deaths are community deaths, so ≈ 0.499 × 0.65 = **32%** of confirmed cases are plausibly first detected at or after death; the weight sits just above that because the contact-tracing finding shifts cases from the live arm into this one. **Held.** |
| **0.125** | 45 d | 30 | retrospective case-finding and reconciliation. **Held**; ECDC still records DRC data as "under continuous review and harmonisation" (source 12, 2026-12-10) and the funding/payroll disruption is unresolved. |

**Deaths (date of death → confirmed-death report), mean 6.21 days** (was 6.19) — one move back:

| weight | mean | sd | what it is |
|---|---|---|---|
| **0.315** ↓ | 2.0 d | 1.3 | death in care of an already-confirmed case. **Cut back 0.320 → 0.315.** Last round's raise was bought by a one-week record of 466 resolutions and 190 recoveries; both reversed immediately (391 and 125), so half the move is given back. It is not fully reversed because the **death share of resolutions rose to 0.680, the highest in the series** — of the patients who did leave the pipeline, an unusually large share died, and those are in-care deaths, which report fastest. |
| **0.630** ↑ | 5.8 d | 3.4 | community death requiring post-mortem confirmation. Mean held at 5.8 d because the ">65% community" figure is unchanged and is corroborated by US CDC's 67% as of 2026-09-10. |
| **0.055** | 35 d | 25 | retrospective reconciliation. Held; the documented +314 Ituri harmonisation of 2026-10-31 remains the reason this component exists. |

**Cross-check against the generic surveillance benchmark** (50% of reports by ~6 days, 90% by
~13): the case mixture reaches 50% at day **9.6** and 90% at day **25.2**; deaths at **3.9** and
**10.9**. Slower than the European reference for cases — the expected direction for a rural,
access-constrained, partly post-mortem detection system.

**Uncertainty:** a shared lognormal factor on all component scales (**log-sd 0.22, cut from
0.24**), a per-component factor (log-sd 0.12), and a Dirichlet (concentration 50) on the mixture
weights. The cut has two reasons and one reason not to go further: (i) source 21's standing
warning — nowcasts of this family fail precisely when reported incidence changes abruptly —
applied last round to weekly cases going 445 → 497 → 440 and deaths 242 → 246 → 276; this round
the moves are **+2.7% and −3.6%**, the smallest pair in six weeks; (ii) the case mixture's
signals no longer conflict; (iii) but the cohort week's last day is still beyond the anchor,
which is why the cut is back to 0.22 and no further. **60,000 scenarios.** On **every scenario**
the identities hold exactly — the script records a maximum absolute error of **1.25 × 10⁻¹⁶**,
machine epsilon:

&nbsp;&nbsp;`unreported_this_week = Σ_k late_report_+k + still_unreported_+4` and
`still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j`,

because all three are computed from the same mixture survival function
`still_+k = Σ_a w_a Σ_j w_j (1 − F_j(age_a + 7k))`. Quantiles are then taken across scenarios, so
the identities hold only approximately for the **medians**, while at every quantile level
`still_unreported` is non-increasing in k and ≤ `unreported_this_week` (enforced in the script and
verified at all 19 levels by the validator).

### 8.2 Published medians

| metric | unreported_this_week | late +1 | late +2 | late +3 | late +4 | still +1 | still +2 | still +3 | still +4 |
|---|---|---|---|---|---|---|---|---|---|
| cases | **0.903** | 0.415 | 0.270 | 0.093 | 0.031 | 0.485 | 0.206 | 0.112 | **0.078** |
| deaths | **0.640** | 0.493 | 0.088 | 0.015 | 0.007 | 0.137 | 0.047 | 0.030 | **0.022** |

Median identity check: cases 0.415 + 0.270 + 0.093 + 0.031 + 0.078 = **0.887** against 0.903
(1.6 pp apart); deaths 0.493 + 0.088 + 0.015 + 0.007 + 0.022 = **0.625** against 0.640 (1.5 pp).
Both gaps are the expected difference between medians-of-sums and sums-of-medians and are far
smaller than the quantile spreads (the `+1` case late-report 90% interval alone is 0.257–0.540).
The gaps are slightly smaller than last round's 1.8/1.7 pp, which is the direct arithmetic
consequence of the narrowed `SHARED_LOGSD`.

### 8.3 Reading, and the signals that could not be assessed

* **Right-truncation is very large for cases and moderate for deaths.** **90.3%** of the cases
  with onset in the cohort week have not yet been confirmed (91.5% last round, the fall tracking
  the sped live arm); **64.0%** of its deaths. The difference is structural: the case cohort's
  clock starts at *symptom onset* and must run through care-seeking, alerting and confirmation,
  whereas the death cohort's clock starts at *death*, by which point ~32% of events belong to
  already-confirmed cases in care and need only to be recorded.
* **Delay shape: fast catch-up with a persistent tail.** 41.5% of the case cohort's eventual
  reports arrive in the first following week and a further 27.0% in the second; **7.8% arrives
  after four weeks**.
* **Metric difference, stated explicitly:** deaths backfill about **3.5× faster** than cases at
  `+1` (still_+1 0.137 vs 0.485), and the gap persists at every quantile. It has narrowed
  marginally from last round's 3.7× because the case live arm was sped while the death in-care
  arm was cut back.
* **One indirect validation, and it is neutral.** The repo's cumulative series does not revise:
  the 2026-12-05 row still reads 12,758 / 6,332, so sitrep-level daily backfill over the last
  cohort week was again **0.0%**. Across seven measurable cohort weeks it has read +6%, −1.4%,
  +0.2%, n/a, 0.0%, 0.0%, 0.0% — centred on zero. That is a check on the *sitrep* delay, not the
  *onset* delay this deliverable models.
* **Could not be assessed:** (i) the *trend* in the delay distribution — no line list with onset
  dates exists, and the confirmation-yield series confounds delay with ascertainment, which is
  why the live arm was sped by less than half the residence-time move; (ii) any direct
  onset-to-report distribution for this outbreak — the components are assembled from the
  published onset-to-death parameter, the in-care/community death split and a generic
  surveillance benchmark; (iii) whether bulk register revisions like the +314 are net *additions*
  of previously unconfirmed community deaths, in which case the death cohort's backfill is
  lumpier than a smooth gamma mixture can represent — **still the single largest unresolved
  question in this deliverable**; (iv) **whether the anchor week's case level is incidence or
  reporting.** The adopted Saturday grid reads 452 and the Wednesday-to-Friday grids read
  487–490; if the higher reads are right, part of the cohort week's eventual reports are arriving
  *faster* than the mixture says and `unreported_this_week` is overstated. This is why the
  `unreported_this_week` 90% interval is left at 0.800–0.967 for cases rather than narrowed;
  (v) province-level delay differences, since no provincial timeliness measure is published;
  (vi) **the cohort's last day (2026-12-13) is not observed**, so its contribution is projected
  from the metric's own trend.

---

## 9. Cross-deliverable coherence

### 9.1 Numbers ↔ turning points

The regime probabilities are **not** a separate model. The same 120,000 paths that produce the
Numbers quantiles are classified one by one into the four regimes on the weekly endpoint
`c_k = ln(W_k/L₀)` (§5.2); no path is classified from the median.
`all_forecast_validate_2026-12-15.py` re-derives **all 32** boundary probabilities from the
**published Numbers quantiles alone**, by linear interpolation of the empirical CDF at the three
regime bars, with every constant recomputed from `data/processed/`, and requires each within 0.05
of the published turning-point value: **all 32 pass, largest gap 0.0059**. Traces in §5.3 for
cases at `+1` and deaths at `+2`. Anyone with the Numbers CSV can reconstruct the turning-point
CSV to two decimals.

The link carries this round's two dynamic changes without any adjustment being made for them:

* **Cases.** Because ĝ_cases moved 0.97838 → 0.99550, the `peak_decline` bar moved **up** (to 309
  new cases/week at `+4`, from 290) while the `continued_trend` band **widened from above** (its
  `+4` upper bar is 461.0, now *above* the published median of 432 where last round it was
  below). Mass therefore flows out of `plateau` and back into `continued_trend`, which becomes
  modal at every horizon for the first time in several rounds. **Nothing was tuned to produce
  that; it is the arithmetic of the same distribution against moved bars.**
* **Deaths.** The branch-B `peak_decline` bar is unchanged at 247.8 weekly deaths, but the
  published deaths medians have risen (251.8 / 243.1 / 237.1 / 232.6 weekly against last round's
  245.6 / 236.9 / 232.9 / 230.6), so the `+1` median now sits **above** the bar and the `+1`
  probability drops from 0.52 to **0.47**. The Numbers distribution and the turning-point table
  are saying the same thing in two vocabularies: *weekly deaths drift back toward their November
  range, but not immediately* — which is exactly the correction demanded by last round's missed
  modal call.

### 9.2 Numbers ↔ underreporting

The Numbers forecast **reported confirmed** counts; ascertainment enters them only through
*changes* in reporting over the window. **Stable ascertainment in expectation is assumed**
(§4.5), with two-sided uncertainty through the 12% reporting-shock mixture.

**This is why §7's large level revision does not move §4 at all, and that is not an inconsistency
but the definition of the two quantities.** §7 says the cumulative *level* of case
under-ascertainment is probably worse than previously carried (factor 1.62 → 1.74). §4 would move
only if ascertainment were expected to *change* between 2026-12-13 and 2027-01-10. The evidence
on change is mildly favourable (yield +12%, residence time −11%, confirmations +2.7%) and mildly
unfavourable (ECDC's contact-follow-up downgrade), so no signed drift is imposed.

**Keeping the reported death-to-case relationship consistent with the two metrics' different
ascertainment.** §7 puts the case reporting rate at 0.575 and the death rate at 0.742, a ratio of
**0.77493**. Applying that ratio to the published reported D/C of the medians gives the implied
**true** CFR at each horizon:

| | anchor | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|
| reported D/C of the medians | 0.49947 (cumulative) | 0.5597 | 0.5510 | 0.5448 | 0.5370 |
| × 0.77493 → implied **true** CFR | **0.3870** | 0.4337 | 0.4270 | 0.4222 | **0.4162** |

All five sit inside the BDBV historical 0.30–0.50 band and inside Epiforecasts' 0.28–0.61
interval, and the flow figures **decline** across the window toward the cumulative one — the
arithmetic signature of the model treating the current ratio as a partial excursion rather than a
new level. The cumulative reported CFR moves 0.49947 → **0.50601** over the window, a +1.3% drift
that is the mechanical consequence of the first block's deaths being large relative to its cases.
Note that the implied true CFR is now **lower** at every horizon than last round's (0.4134–0.4472)
even though the deaths path is **higher** — because §7's revision cut `r_C/r_D` from 0.8329 to
0.7749. The two changes are independent and pull the CFR check in opposite directions; the net is
a more comfortable position inside the band.

### 9.3 Late reporting ↔ underreporting

The two **partition** the missing reports: §7 covers reports that **never** arrive, §8 the delay
among reports that **do**. The implied share of the cohort week's **true** events reported by `+k`
is `reporting_rate × (1 − still_unreported_+k)` (assuming the cohort's ascertainment matches §7's):

| metric | +1 | +2 | +3 | +4 | ceiling (= r) | never reported |
|---|---|---|---|---|---|---|
| cases | 0.296 | 0.457 | 0.511 | **0.530** | 0.575 | 0.425 |
| deaths | 0.640 | 0.707 | 0.720 | **0.726** | 0.742 | 0.258 |

**Plausibility check.** Four weeks after the cohort week, **53.0%** of its true cases and **72.6%**
of its true deaths are reported as confirmed, against ceilings of 57.5% and 74.2%. Both are below
their ceiling by the right amount — the residual (4.5 pp of cases, 1.6 pp of deaths) is exactly
the slow tail of §8's retrospective component, and it is larger for cases than for deaths, as it
must be given a 45-day retrospective arm at weight 0.125 against a 35-day one at weight 0.055.
The case figure says that **a month after the fact, 47.0% of the week's true infections are still
not in the confirmed count — 42.5 points of which never will be and 4.5 points of which are still
in the pipeline.** That is a stronger claim than last round's (then 43.0% / 38.2 / 4.8), and the
strengthening is entirely §7's revision — it now rests on four external model estimates
(sources 9, 10) as well as the ECDC statement that the outbreak is likely larger than reported,
the Africa CDC finding that >80% of cases arise outside contact lists, and the 2007 Uganda
reanalysis. There is still no direct measurement, because none exists.

### 9.4 Late reporting ↔ numbers

Late reports arriving within the horizon intervals **are** part of the reported counts in §4 — they
are not a correction to be applied afterwards. The two are kept consistent in both directions:

* **The backlog assumption is shared.** §3.4 reads the pipeline as *stable, shortening and more
  productive*: the November backlog discharged, the December throughput burst reversed, the yield
  recovered. §8 therefore **speeds** the case delay mixture's live arm, and §4 **cuts**
  `P_REPORT_SHOCK` 0.14 → 0.12. Both say the same thing: there is no large pending volume waiting
  to be released inside the window, and the week-to-week administrative lumpiness has eased but
  not vanished.
* **Reading the recent moves in light of §8.** The series shows a 2.7% one-week *rise* in cases on
  the model grid after an 11.5% fall. §8 says the natural weekly arrival is ~41.5% of a cohort in
  its first following week, so a cohort that backfilled 3 percentage points *faster* than normal
  adds ~13 cases to the anchor week — more than the 12-case rise itself. **A rise of this size is
  fully inside what a small shift in the delay distribution can produce, which is precisely why
  the central path does not extrapolate it**: the `+1` median is 1.5% *below* a naive repeat of
  the anchor week. The two-week block (892) is **5.3% below** the two before it (942), which is
  the same reading from the other direction.
* **Reading the deaths fall the same way.** Symmetrically, §8's death mixture backfills 49% of a
  cohort in the first following week, so a week whose in-care arm discharged a record number of
  events prints high and then gives part of it back — which is what 276 → 266 is. §3.3's
  *partial* ρ reversion is the §4 expression of "part, not all", and §8's half-reversal of the
  in-care weight is the §8 expression. **The two are the same assumption.**
* **No double counting.** §4 forecasts the *reported* series as published, which already contains
  whatever late reports arrive in each block; §8 describes the composition of those arrivals for
  one specific cohort. Neither is added to the other anywhere.

### 9.5 Spillover ↔ the rest

* **Same anchor, same paths.** The spillover exposure is the *same* 120,000 Numbers paths: the
  median cumulative new DRC reported cases over the four blocks are **511 / 957 / 1,400 / 1,841** —
  equal, to the unit, to the Numbers CSV's median cumulative minus the anchor (§6.2).
* **How the DRC trajectory near each border enters.** The corridor weights are set by the §3.5
  composition, which could not be refreshed, so seven of nine did not move; the two that did moved
  on an air-travel ranking (source 9), not on the national trajectory. The national trajectory
  enters every neighbour through the shared exposure, which fell **−1.9%** because the case path
  is now declining rather than flat. That, plus λ_U's mechanical −3.7%, is why the whole table
  drifts down 3–5% (Uganda 0.212 → 0.201, ANY 0.339 → 0.326).
* **How §5 enters, quantified on the ensemble.** The turning-point regimes are exactly the
  exposure distribution sliced up. Classified at `+4` on the same paths:

  | regime at +4 (cases) | share of paths | median 4-week cumulative new cases | Uganda imported by +4, conditional |
  |---|---|---|---|
  | `reacceleration` | 0.374 | **2,176** | **0.232** |
  | `plateau` | 0.054 | 1,914 | 0.202 |
  | `continued_trend` | 0.396 | 1,732 | 0.190 |
  | `peak_decline` | 0.176 | **1,453** | **0.159** |
  | **all paths** | 1.000 | **1,841** | **0.201** |

  **`ANY_NEIGHBOUR`'s 0.326 at `+4` is an average over that whole regime distribution, not a point
  forecast conditioned on the central path**, and the spread of Uganda's conditional probability
  (0.159 to 0.232) is the direct spillover expression of the §5 regime uncertainty.
* **Deaths do not enter spillover, and that is deliberate.** The export hazard is per reported
  *case*. The death-side divergence of the last two rounds therefore has no direct effect on §6,
  which is correct: who dies in the care pipeline does not export infection. It would matter only
  if the divergence were a composition story (Nord-Kivu gaining share), which would raise Rwanda
  and Uganda — and that is listed as the largest unassessed driver in §6.5.
* **Consistency with the ascertainment story — and §7's revision changes nothing here.** §7 now
  says roughly 43% of true DRC cases are never reported (up from 38%). The export hazard λ_U is
  estimated **per reported case**, so it already absorbs that factor: if true incidence is 1.74×
  reported rather than 1.62×, the per-*true*-case export hazard is correspondingly smaller, and
  the product — which is what the model actually uses — is unchanged. **The spillover numbers do
  not need to be scaled up for underreporting, and they do not move when §7 moves.**

---

## 10. Self-check

`all_forecast_validate_2026-12-15.py` re-reads the five published CSVs and reports
**ALL CHECKS PASS**. Specifically:

| check | result |
|---|---|
| Numbers: header exact, **16 rows**, all 19 quantiles ascending in every row, non-negative integers | ✓ |
| Numbers: cumulative ≥ anchor at every quantile and non-decreasing across `+1…+4` | ✓ |
| Numbers: `+1` cumulative = anchor + `+1` new at **all 19** quantiles, both metrics | ✓ |
| Turning points: header exact, **40 rows**, probabilities 2 dp in [0,1] | ✓ |
| Turning points: `continued_trend + any_substantial_change = 1` and `any = plateau + peak_decline + reacceleration`, all 8 metric×horizon cells | ✓ |
| Turning points: all **32** boundary probabilities re-derived from the published Numbers quantiles with constants recomputed from `data/processed/`, largest gap **0.0059** | ✓ |
| Spillover: header exact, **80 rows**, 3 dp, neighbour set exactly the nine land-border neighbours + `ANY_NEIGHBOUR` | ✓ |
| Spillover: non-decreasing across `+1…+4` (all 20 series), `local ≤ imported` (all 40 cells), `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` (all 8 cells) | ✓ |
| Underreporting: header exact, **6 rows**, rates 3 dp, factor 2 dp, ordering ascending, rates in (0,1] | ✓ |
| Underreporting: all **76** transform pairs (`1 − r` and `1/r` with bounds swapped) agree with the published rates | ✓ |
| Late reporting: header exact, **18 rows**, fractions 3 dp in [0,1], ordering ascending, `horizon_week_ending` = `horizon_date` at every `+k` | ✓ |
| Late reporting: identities exact on **every** scenario (max abs error 1.25 × 10⁻¹⁶); `still_unreported` non-increasing in k and ≤ `unreported_this_week` at all 19 quantile levels | ✓ |
| Shared frame: (`forecast_date`, `anchor_date`, `days_from_anchor`, `horizon_date`) identical across Numbers, Turning points and Spillover; `forecast_date`/`anchor_date` identical in the other two | ✓ |
| Every current-outbreak figure traces to an in-repo file; every web input cited with URL and access date; **no current-outbreak data fetched this round**, and the one current-outbreak figure a web page incidentally showed (ECDC 2026-12-10: 12,956 / 6,445 to 2026-12-08) is recorded as a reconciliation only and used nowhere as an input | ✓ |
