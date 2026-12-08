# 2026 Bundibugyo virus disease outbreak — DR Congo — complete forecast set

**forecast_date 2026-12-08 · information cutoff 2026-12-08T01:00Z · anchor 2026-12-05
(cases 12,758 / deaths 6,332)**

Five deliverables, one shared frame, one pass:

| deliverable | file | rows |
|---|---|---|
| 3.1 Numbers | `forecasts/all/numbers/2026-12-08_full.csv` | 16 |
| 3.2 Turning points | `forecasts/all/turning_points/2026-12-08_full.csv` | 40 |
| 3.3 Spillover | `forecasts/all/spread/2026-12-08_full.csv` | 80 |
| 3.4 Underreporting | `forecasts/all/underreporting/2026-12-08_full.csv` | 6 |
| 3.5 Late reporting | `forecasts/all/future_underreporting/2026-12-08_full.csv` | 18 |

## 0. Headline

**The two metrics have come apart.** On the model's own weekly grid (weeks ending on the
anchor's weekday, Saturday) the last five weekly levels are **453 · 456 · 445 · 497 · 440**
for confirmed cases and **220 · 245 · 242 · 246 · 276** for confirmed deaths. Cases fell
**11.5%** in the anchor week; deaths rose **12.2%**. The seven growth estimators now read
**ĝ_cases = 0.97838 (−2.16%/week, 2 of 7 above 1, Rt proxy 0.953)** and
**ĝ_deaths = 1.03101 (+3.10%/week, 6 of 7 above 1, Rt proxy 1.070)**. The reported
death-to-case ratio of the anchor week is **276/440 = 0.62727 — a series high by a wide
margin** (previous high 0.5734), and the blended current ratio `DC_NOW` is **0.58769** against
0.52187 last round.

**The anchor is a Saturday**, so `days_from_anchor` is **8/15/22/29**, the `+1` block
(2026-12-06 … 12-13) is **eight days and contains two Sundays**, and the day-of-week correction
is live again: the `+1` exposure is **1.14053 weeks for cases** and **1.12365 for deaths**, not
8/7 = 1.1429. The current Mon–Sun week is one day short of the data, and §3.2 shows that the
weekly grid is, this round, the single largest source of disagreement in the whole evidence
base: the trailing-week case level reads **414 (Fri-ending) … 440 (Sat, adopted) … 480
(Sun-ending)**, a **15.9%** span.

**Last round's `+1`, scored on 6 of its 7 days with a day-of-week rescale**: cases
392 observed → weekly-equivalent **456.1** against a published median of 465, log error
**−0.019**, z **−0.12**, and the realised regime was **`continued_trend` — that round's modal
call, the first time in four rounds the realised regime was ranked first**. Deaths 250 observed
→ weekly-equivalent **285.3** against 240, log error **+0.173**, z **+0.85**, realised regime
**`reacceleration`**, ranked third. The case machinery is working; **the deaths machinery
over-tightened**, and that is acted on below.

**The central path is a flat case curve at ≈ 444–451 reported confirmed cases a week and a
death curve that reverts from 276 toward ≈ 231**, taking cumulative cases to **14,635** and
cumulative deaths to **7,326** by 2027-01-03 (90% intervals 14,100–15,436 and 6,977–7,859).

Five things are new this round, and each changed a parameter:

1. **The peak-week rule is derived instead of counted (§3.2).** Every previous round used "the
   argmax of the last 16 anchor-aligned weeks", a count chosen to exclude the week holding the
   2026-07-22 bulk reconciliation. With a Saturday anchor that window starts 2026-08-22 and
   would silently have excluded the real mid-August peak too, moving `PEAK_WE` to 2026-09-12
   and corrupting both the `postpeak` growth estimator and the post-peak bias. The count is
   replaced by the rule it stood for — every anchor-aligned week whose **start** is after the
   bulk day — giving 19 weeks and **`PEAK_WE` = 2026-08-15 (651 cases / 365 deaths)**, the
   Saturday analogue of the 2026-08-16 peak week every previous round used.
2. **The post-peak drift is now PHASE-CONDITIONAL (§3.6).** The phase regression is far
   stronger than in any previous round (slope **−2.181, R² 0.333, n = 105** at k = 1 for cases)
   and ĝ_cases now sits in its **decline** bin, whose realised forward growth has been
   **+5.4%/week at k = 1**. The unconditional post-peak blend bias says −3.1% at k = 1; the
   **same statistic restricted to decline-bin origins says +0.5%** (n = 41). The two are
   blended at `W_COND = 0.50` — not 1.00, because ĝ_cases is only 0.17% below the bin edge and
   the Thu-ending grid puts it inside the flat bin — then smoothed to a drift linear in k and
   halved as before. **`PP_DRIFT` = −0.00615 / −0.01230 / −0.01845 / −0.02460**, i.e. about
   **−0.61%/week against last round's −1.1%/week**.
3. **The deaths interval target is un-calibrated (`TGT_CAL_D` 0.93 → 1.00) while the case one
   is held at 0.93 (§4.4).** The deaths z of +0.85 lifts the last-five deaths RMS(z) from 0.341
   to **0.495**; the metrics now disagree about direction and take **different turning-point
   branches**; and whether the D/C step is artifact or level is genuinely open. The case side
   is still clearly over-dispersed (last-five RMS(z) **0.309**) and is left at 0.93.
4. **The death-to-case machinery is re-tuned in three places (§3.3):** `dc_target`
   0.513 → **0.518** (toward the composition-implied 0.51179 and the risen 12-week mean of
   0.51464, **not** toward the anchor week), `dc_target` sd 0.032 → **0.042**, and
   φ 0.45 → **0.38**, because the AR(1) on ln(D/C) is measurably **more** anti-persistent than
   last round (**β = −0.2261** against −0.1466) and because an excursion read as an artifact
   should decay faster than one read as a level shift.
5. **`W_BLOC` cut 0.12 → 0.08 and `LEVEL_LOGSD` raised 0.070 → 0.085.** The provincial
   composition could not be refreshed (no current-outbreak data was fetched this round), so the
   bloc mechanism carries **no new information at all** and once again disagrees in sign with
   the national series; the four level estimators span **12.2%**, the widest on record.

**Deaths take turning-point branch B for the first time in the series** (§5.2). That is not a
tuning choice: ĝ_deaths = 1.03101 is above the mechanical branch cut of 1.00811, and six of the
seven weekly grids agree. It changes what the regime labels mean for deaths, and §5.4 says so
in plain terms.

---

## 1. Sources

### 1.1 Outbreak data — in-repo (EVERY current-outbreak count traces to these files)

| # | file | what is taken from it |
|---|---|---|
| 1 | `data/processed/DRC_numerical_data_daily.csv` | the **only** source of DRC national confirmed case and death counts. 197 rows, 2026-05-14 … **2026-12-05**. Anchor row 2026-12-05: cases **12,758**, deaths **6,332**, recovered **3,596**, suspects in isolation **1,019**. Every weekly level, growth estimator, ratio and threshold below is computed from this file. |
| 2 | `data/processed/DRC_numerical_data_daily_metadata.json` | provenance: the mirrored GitHub series `INRB-UMIE/BDBV2026-Data` (`insp_sitrep__national_cumulative_*__daily.csv`) ends **2026-12-05 at 12,758 / 6,332 / 3,596**, identical to the combined file. Publication lag **three days** against a 2026-12-08T01:00Z cutoff. |
| 3 | `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda's May–July 2026 cases in this outbreak: cumulative **20**, **9** report-days carrying a new confirmed case, last new case **2026-06-21** (DRC at **1,048** confirmed cases that day). Drives λ_U in §6.1. |
| 4 | `data/processed/uganda/numerical_data_uganda_numerical_values.csv` + metadata | Uganda dashboard, **static since 2026-07-28** (20 cumulative, 2 deaths, 15 imported / 5 local, 2,105 inbound / 1,714 outbound travellers, 5,465 screened). Corridor-volume order of magnitude only. |
| 5 | `data/processed/README_bdbv2026_mobility_data.md` | the seven DRC→Uganda points of entry and their pre-restriction passenger volumes (~4,357 mean daily); the only in-repo corridor measurement, and only for Uganda. |
| 6 | `data/processed/outdated_INSP_reports.csv` | the record of superseded sitreps; confirms no superseding event touches the last four weeks. |
| 7 | `reasoning/2026-12-01_all-forecast-full.md` | the previous round (a **prior**, scored in §2.4, not copied). Also the **in-repo record of the ECDC 2026-11-26 provincial split** used by the bloc mechanism and the spillover corridor weights (§3.5, §6.2), and of the carried epidemiological parameters (onset-to-death ≈ 9.3 d; generation interval 15.4 d sd 9.3; secondary-case confirmation 5 d sd 3; provincial cumulative CFRs). |
| 8 | `forecasts/all/{numbers,turning_points,spread,underreporting,future_underreporting}/*_full.csv` | **all 19 previously published rounds**, scored against what the series has since recorded (§2.4). |

**No current-outbreak data was fetched from the web this round.** The provincial composition is
therefore carried from file 7 and is **eleven days stale** relative to the anchor; §3.5, §4.6
and §6.5 state exactly what that costs.

### 1.2 Web sources (accessed 2026-12-08; all methodological or carried background)

All are population-level surveillance, risk-assessment, forecasting-method or
historical-analogue material. **No operational biological, laboratory, clinical, diagnostic,
specimen-handling, dosing or other protocol-like content was sought, opened, stored or used**;
where a page contains such content it was not read for it and none of it enters any number
below.

| # | source (URL, date) | what is used |
|---|---|---|
| 9 | **Goldwasser, Hu, Bilinski, McDonald & Tibshirani**, *Challenges in Estimating Time-Varying Epidemic Severity Rates from Aggregate Data*, medRxiv **2024.12.27.24319518** — https://www.medrxiv.org/content/10.1101/2024.12.27.24319518.full.pdf | **NEW this round and the most directly relevant method input.** Standard **ratio estimators** of severity computed from aggregate counts (reported deaths ÷ reported cases) carry **substantial statistical bias**, and the bias is **largest exactly when the inputs are moving** — which is the situation of the anchor week. Supports reading the D/C spike as partly estimator artifact and reverting it strongly (§3.3). |
| 10 | **Goldwasser et al.**, *Estimating Time-Varying Epidemic Severity Rates with Adaptive Deconvolution*, arXiv **2510.16180** (Oct 2025) — https://arxiv.org/abs/2510.16180v1 | corroborates #9: ratio-based severity estimators are subject to **large and predictable** statistical biases; a deconvolution estimator that models the rate directly does better. Used qualitatively, to justify not treating 0.627 as a level. |
| 11 | **Beesley, Osthus & Del Valle**, *Addressing delayed case reporting in infectious disease forecast modeling*, **PLoS Computational Biology 18(6): e1010115 (2022)** — https://pmc.ncbi.nlm.nih.gov/articles/PMC9200328 | **NEW this round.** Delayed case reporting makes forecasts **underestimate** current and future burden; correction methods (rescaling, mean-model offsets, imputation) improve both accuracy and interval coverage; **where correction is not feasible, down-weight or exclude the most recent data and run sensitivity analyses**. This is the direct justification for keeping `prev7`/`m14`/`m28` weight on the blend rather than following m7 to 440, and for the seven-grid sweep in §3.2. |
| 12 | **ECDC**, *Ebola disease caused by Bundibugyo virus — multi-country*, event update **2026-11-26** (data to 2026-11-25) — https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-11-26 | **carried via source 7, not re-fetched.** Provincial cumulative cases/deaths and health zones: Ituri **8,140 / 3,843**; Nord-Kivu **3,181 / 1,779**; Haut-Uélé **561 / 240**; Tshopo **111 / 35**; Bas-Uélé **13 / 4**; Nord Ubangi **10 / 1**; Sud-Kivu **3 / 1**; Sud Ubangi **2 / 1**. Those eight case figures sum to **12,021** and the eight death figures to **5,904** — the repo's 2026-11-24 row exactly, for both metrics. 69 of 178 health zones. **Contact follow-up 85.1%.** "It is likely that the outbreak in DRC is larger than currently reported." Data "under continuous review and harmonisation". Uganda's outbreak ended; Kenya 9 / 2 and Nigeria 1 both closed chains. **No travel bans or border closures described.** |
| 13 | **Al Jazeera / Reuters**, Africa CDC: DR Congo Ebola outbreak "still not under control", **2026-11-15** — https://www.aljazeera.com/news/2026/11/15/africa-cdc-says-ebola-outbreak-in-dr-congo-still-not-under-control | carried: **>80% of new cases arise outside known contact lists**; **>65% of deaths occur in the community**; only **$1.3bn of $2.9bn** pledged released; health workers unpaid for months. Unchanged and not refreshed, so not relaxed. |
| 14 | **Daily Sabah / AFP**, *Africa battles Ebola surge as ministers reject border closures*, **2026-10-30** — https://www.dailysabah.com/world/africa/africa-battles-ebola-surge-as-ministers-reject-border-closures | carried: 40+ African health ministers agreed to **keep borders open**; Africa CDC's ten at-risk countries, **South Sudan singled out**. |
| 15 | **Gavi VaccinesWork**, **2026-11-10** — https://www.gavi.org/vaccineswork/can-two-new-vaccines-help-turn-tide-against-ebola-caused-bundibugyo-virus · **Al Jazeera**, **2026-10-24** — https://www.aljazeera.com/news/2026/10/24/who-announces-start-of-ebola-vaccine-clinical-trial-in-dr-congo | **population-level finding only**, carried: there is **no licensed vaccine targeting Bundibugyo virus**; a trial began enrolling in **Bunia (Ituri) on 2026-10-23**; two further candidates expected after national approvals; **results expected early 2027**. Used **only** for the intervention assessment in §4.5. No design, clinical or protocol detail was taken. |
| 16 | **WHO**, DON618 **2026-09-25** — https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618 · DON622 — https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON622 | carried: risk **very high** in DRC, **high** for land-border neighbours; **Dungu** (Haut-Uélé, South Sudan border) named; **Nord-Kivu carries the highest CFR of this outbreak (59.7%)**; community-death share 63.7% at DON622. |
| 17 | **CEPI**, *Ebola Bundibugyo* — https://cepi.net/ebola-bundibugyo · **CDC EID 32(10)** 2007 Uganda reanalysis — https://wwwnc.cdc.gov/eid/article/32/10/26-1175 · **Preprints.org 202606.0743v1** — https://www.preprints.org/manuscript/202606.0743/v1 | carried: WHO's BDBV CFR band **≈30–50%**; adjusting for case under-ascertainment moved the 2007 Uganda CFR **31% → 25%**; per-outbreak CFR points (2007 Uganda ≈32–34%, 2012 DRC ≈34% confirmed / ≈47% broad). Anchors the §7 level band. |
| 18 | **Höhle & an der Heiden** right-truncation nowcasting via the R `surveillance` docs — https://rdrr.io/pkg/surveillance/man/nowcast.html · **medRxiv 2025.11.25.25340977** (backfill is a mixture of a fast reporting-delay component and a slower date-reassignment one; rural low-density regions backfill more slowly) — https://www.medrxiv.org/content/10.1101/2025.11.25.25340977v1.full-text · **Nowcast-It** medRxiv 2025.08.19.25333998 and **Akhmetzhanov et al.**, *Epidemics* (2019) — https://doaj.org/article/a7cb0281165d4128b8416fae98a9242c | carried: the right-truncation arithmetic of §8, its three-component mixture shape, and the standing warning that nowcasts of this family **fail when reported incidence changes abruptly** — which is why `SHARED_LOGSD` is widened this round. |

**Data-discipline statement.** Every national current-outbreak figure in this round comes from
sources 1–2; Uganda's from 3–4. The only web-sourced current-outbreak quantity is the
provincial split (source 12), reconciled to the repo to the unit and **carried, not refetched**.
Sources 9–11 and 18 are methods; 13–17 are carried qualitative/parametric background.

### 1.3 Scripts (stdlib only, no numpy; run with `python3 -I`)

| script | what it does |
|---|---|
| `reasoning/code/all_forecast_evidence_2026-12-08.py` | evidence pass: data-quality screen, both weekly alignments and the full seven-grid sweep, DOW profile and block exposures, level estimators and the blend backtest over every daily origin, seven growth estimators per metric, D/C AR(1), isolation / yield / resolution accounting, the phase-split (α) regression, the **unconditional and phase-conditional** post-peak blend bias, the full published `+1` calibration record including the partial score of 2026-12-01, and the regime classification of that round's realised `+1` block under its own rules. |
| `reasoning/code/all_forecast_full_2026-12-08.py` | **produces all five CSVs.** Every judgment call is a named constant with a comment. Seed 20261208. |
| `reasoning/code/all_forecast_validate_2026-12-08.py` | re-reads the five published CSVs and checks every structural requirement, including re-deriving all **32** turning-point boundary probabilities from the published Numbers quantiles by linear interpolation, with the model constants recomputed from `data/processed/` rather than taken from the generator. |
| `reasoning/code/all_forecast_trace_2026-12-08.py` | re-derives every cross-deliverable number in §9 from the published CSVs, plus clean one-parameter sweeps and the seven-grid counterfactual. |

---

## 2. Shared frame (identical in every CSV that carries the field)

### 2.1 Dates

| field | value | derivation |
|---|---|---|
| `forecast_date` | **2026-12-08** | pipeline runtime contract (a Tuesday) |
| information cutoff | **2026-12-08T01:00Z** | pipeline runtime contract |
| `anchor_date` | **2026-12-05** (**Saturday**) | latest date ≤ cutoff on which the DRC series reports either cumulative confirmed metric |
| `horizon_date` +1…+4 | **2026-12-13 · 2026-12-20 · 2026-12-27 · 2027-01-03** | the first four Sundays strictly after `forecast_date` |
| `days_from_anchor` | **8 · 15 · 22 · 29** | 2026-12-05 → each horizon |
| `current_week_ending` | **2026-12-06** | latest Sunday ≤ `forecast_date`; cohort week **2026-11-30 … 12-06** |
| `horizon_week_ending` | = `current_week_ending` + 7k | 12-13 · 12-20 · 12-27 · 01-03, equal to `horizon_date` at the same `+k` ✓ |

**The Saturday anchor, and what it costs — stated explicitly, because last round flagged weekly
alignment as the thinnest branch margin on record.** Three distinct consequences:

* **The `+1` block is eight days** (2026-12-06 … 12-13) and contains **two Sundays**. Sunday is
  the weakest reporting day for deaths (DOW multiplier **0.8656**) and below average for cases
  (**0.9837**), so the block's exposure is **1.14053 weeks (cases)** and **1.12365 weeks
  (deaths)** — not 8/7 = 1.14286. The DOW correction is therefore **live**, where last round it
  was an identity. Every `+1` quantity below is a weekly-equivalent level times that factor,
  and the two metrics use **different** factors.
* **The model's weekly grid is Saturday-ending.** The trailing week is 2026-11-29 … 12-05
  (440 cases / 276 deaths), *not* the calendar week. The last **complete** Mon–Sun week ends
  2026-11-29 at 480 / 250; the current Mon–Sun week 2026-11-30 … 12-06 is **one day short**
  (6 observed days: 392 cases / 250 deaths, weekly-equivalents 456.1 and 285.3).
* **The grid choice moves the level by up to 15.9%** (§3.2). This is handled by (i) a blend that
  does not follow m7, (ii) a raised `LEVEL_LOGSD`, (iii) a full seven-grid counterfactual
  reported in §4.6, and (iv) a branch test checked on **all seven** grids in §5.2.

The `+1` block contains **no** unreported days before its start: the anchor is 2026-12-05 and
the block opens 2026-12-06.

Intervals throughout: median plus the central 10% … 90% intervals, `loX`/`hiX` = the
(50 − X/2)th / (50 + X/2)th percentiles, ascending everywhere.

### 2.2 Country and neighbour set

Forecast country: **DRC** only. Spillover neighbour set = DRC's nine land-border neighbours:
**Angola, Burundi, Central African Republic, Republic of the Congo, Rwanda, South Sudan,
Tanzania, Uganda, Zambia**, plus `ANY_NEIGHBOUR`. **Kenya (9 cases), Nigeria (1)** and the
European medevac destinations have recorded cases in this outbreak but do **not** border DRC,
so they are not in the set; they enter only as calibration evidence for the export hazard
(§6.1) and for `q_i` (§6.3).

### 2.3 Anchors

| country | metric | anchor | source row |
|---|---|---|---|
| DRC | cases | **12,758** | `DRC_numerical_data_daily.csv`, 2026-12-05 |
| DRC | deaths | **6,332** | same row |

(Same row: recovered 3,596; suspects in isolation 1,019.) Both cumulative series are **strictly
monotone with zero violations across all 197 observed rows**. No label repair is applied.

### 2.4 Scoring the published record — and what changed as a result

**(a) The 2026-12-01 round, scored on 6 of its 7 `+1` days.** Its `+1` block was
2026-11-30 … 12-06 from anchor 2026-11-29 (12,366 / 6,082). The data reach 2026-12-05, so six
days are observed and the seventh (Sunday 12-06) is not. Each metric's observed total is scaled
to the full block by **its own** DOW exposure — cases 7.0000 / 6.0163, deaths 7.0000 / 6.1344:

| prior `+1` | published median | observed (6 d) | DOW-scaled to 7 d | log error | published log-sd | z | 90% interval | inside? |
|---|---|---|---|---|---|---|---|---|
| cases | 465 | 392 | **456.1** | **−0.0193** | 0.1623 | **−0.12** | [357, 609] | ✓ |
| deaths | 240 | 250 | **285.3** | **+0.1728** | 0.2035 | **+0.85** | [171, 334] | ✓ |

Cumulative: at 2026-12-05 the series reads **12,758 / 6,332** against that round's `+1`
(2026-12-06) medians of 12,831 and 6,322 — i.e. **cases are tracking just under the median and
deaths just over it, with one day still to come**. The round was **very accurate on cases and
materially low on deaths**, and the overshoot came from the ratio, not from cases: the realised
block D/C is 250/392 = **0.638** against the adopted ρ₁ of 0.51699.

Under that round's own branch-A rules (L₀ = 471.66 / 246.15, ĝ = 1.00491 / 1.00549,
exposure 1.000):

* **cases → `continued_trend`** (c = −0.0336 against a peak bar of −0.0851 and a continued bar
  of +0.0449). That round published `continued_trend` = **0.33**, its **modal** regime.
  **This is the first time in four rounds that the realised regime was the top-ranked one.**
* **deaths → `reacceleration`** (c = +0.1475, above P = +0.0723). That round published
  `reacceleration` = **0.29**, ranked third (joint second on the value).

**(b) The full calibration record** (evidence script, section 10), 18 rounds whose `+1` block is
fully observed, plus the partial above:

| sample | mean log err | RMS log err | **RMS(z)** | 90% coverage |
|---|---|---|---|---|
| **cases, all 18 full** | −0.0053 | 0.1829 | **0.732** | **17/18** |
| **deaths, all 18 full** | −0.0065 | 0.1943 | **0.703** | **18/18** |
| cases, last 5 (incl. the partial) | −0.013 | — | **0.309** | 5/5 |
| deaths, last 5 (incl. the partial) | +0.000 | — | **0.495** | 5/5 |

**35 of 36 full `+1` intervals, and 37 of 38 counting the partial, have contained the outturn**
where ~34 were expected; the single exceedance remains 2026-09-29/cases (z = +1.97). The model
is essentially **unbiased** at `+1` on both metrics, so **no drift correction is warranted** —
but the **case** side remains clearly over-dispersed while the **death** side has just taken its
largest z since 2026-10-20.

**Six changes follow, and nothing else changed for its own sake.**

1. **The peak-week rule is derived rather than counted** (§3.2, headline item 1). This is a
   correctness fix forced by the Saturday anchor, not a tuning choice.
2. **`PP_DRIFT` becomes phase-conditional** with `W_COND = 0.50` and a linear-in-k smoothing
   (§3.6). Effect: the drift halves, from ≈ −1.1%/week to ≈ −0.61%/week.
3. **`TGT_CAL` becomes metric-specific**: cases **0.93 held**, deaths **0.93 → 1.00** (§4.4).
4. **The D/C machinery is re-tuned**: `dc_target` 0.513 → **0.518**, its sd 0.032 → **0.042**,
   φ 0.45 → **0.38**, `DC_NOISE_SD` 0.055 → **0.060** (§3.3).
5. **`W_BLOC` 0.12 → 0.08** (stale and sign-disagreeing, §3.5) and **`LEVEL_LOGSD`
   0.070 → 0.085** (estimator span 12.2%, grid span 15.9%, §4.1).
6. **Underreporting**: cases 0.622 → **0.618**, deaths 0.740 → **0.742**, dispersion
   0.630 → **0.650** (§7). **Late reporting**: case mixture **held** (its two signals cancel),
   death in-care arm 0.310 → **0.320**, `SHARED_LOGSD` 0.22 → **0.24** (§8).

**Retained because they scored well, and re-tested this round:** **α = 0** — the measured ĝ is
never used as a forward rate (§3.6); `POSTPEAK_SHRINK = 0.50`; `LEVEL_W = 0.60/0.13/0.10/0.17`;
deaths as `cases × a mean-reverting reported D/C`; the two-sided reporting-shock mixture at
`P_REPORT_SHOCK = 0.14`; `P_DEATH_REVISION = 0.05` with the 50–320 band; `SHRINK_FRAC = 0.75`;
the derived `OBS_LOGSD`.

**Scoring the other three deliverables.**
*Spillover.* The 2026-12-01 round gave `ANY_NEIGHBOUR` `imported_case` by 2026-12-06 = **0.111**
and Uganda 0.058 at `+1`. **No new confirmed BDBV case in any DRC land-border neighbour** is
recorded in the repo or in any carried source: Uganda stays at 20 cumulative with its last new
case 2026-06-21 and its outbreak declared over; Kenya's and Nigeria's chains are closed. A
non-event at p = 0.11 is nearly uninformative, so nothing is revised on it; λ_U nevertheless
falls **mechanically** because 392 more DRC cases accrued with zero events (§6.1).
*Underreporting and late reporting.* **Not directly scoreable** — no onset-dated line list,
serosurvey or capture–recapture study exists. One indirect read: the repo's cumulative series
**does not revise** — the 2026-11-29 row still reads 12,366 / 6,082, identical to what last
round anchored on — so sitrep-level backfill over the last cohort week was again **0.0%**.
Across the last six measurable cohort weeks it has read +6%, −1.4%, +0.2%, n/a, 0.0%, **0.0%**,
centred on zero. That is a check on the *sitrep* delay, not the *onset* delay §8 models.

---

## 3. Epidemiological read of the data

### 3.1 Data-quality screen (all from `all_forecast_evidence_2026-12-08.py`)

* **Monotonicity: clean.** Zero violations in either cumulative series across all 197 rows.
* **Gaps.** Over the last 90 days exactly one calendar day has no row: **2026-11-02 (Monday)**,
  now five weeks behind. **2026-10-07 and 2026-10-08** still carry blank cases/deaths cells.
  **The last 33 days (11-03 … 12-05) are complete with no blanks.** No weekly total used below
  depends on any of this: every Saturday-ending week is a difference of two **observed**
  cumulative values (12-05, 11-28, 11-21, 11-14, 11-07, 10-31, 10-24, 10-17, 10-10 are all
  present).
* **Spikes: none.** No single-day case increment in the last 60 days exceeds 3× its trailing-14
  median.
* **The suspect-isolation census has gone on draining.** Weekly mean **1,312.9 → 1,148.4**; the
  anchor-day value of **1,019** is the lowest since early October. Daily values 11-29 … 12-05:
  1,194 · 1,197 · 1,244 · 1,194 · 1,117 · 1,074 · **1,019** — all distinct, monotonically down
  over the last four days.
* **Resolution throughput is at an outbreak record.** Deaths plus recoveries in the anchor week
  = 276 + 190 = **466**, against 387, 424, 388, 336, 416 in the five weeks before; **recoveries
  of 190 are themselves a record**. The death share of resolutions **fell** 0.636 → **0.592**
  even though reported deaths rose — i.e. the whole care pipeline discharged faster, in both
  directions, at the same time as new confirmations fell.
* **Within-week shape of the anchor week.** Daily increments 2026-11-29 … 12-05 are
  **48 · 60 · 58 · 66 · 67 · 51 · 90** for cases and **26 · 40 · 40 · 47 · 49 · 31 · 43** for
  deaths. The largest case day is the **last** one (Saturday, 90) — the single most
  right-truncation-sensitive observation in the file, and the reason the alternative grids in
  §3.2 disagree so sharply.
* **Disagreement with the series: none found.** No source consulted this round contains a DRC
  national count at or after 2026-11-25, so there is nothing to disagree with; the last
  reconciliation (ECDC 2026-11-26 against the repo's 2026-11-24 row, exact for both metrics)
  stands.

### 3.2 Weekly series — two grids, and why the grid is the story

**Model grid (weeks ending Saturday, i.e. ending on the anchor's weekday):**

| w/e (Sat) | cases | deaths | D/C | mean suspects in isolation | confirmations / isolation-day | recoveries | resolutions | death share of resolutions |
|---|---|---|---|---|---|---|---|---|
| 2026-08-15 | **651** (peak) | **365** | 0.5607 | — | — | — | — | — |
| 2026-10-10 | 434 | 222 | 0.5115 | — | — | — | — | — |
| 2026-10-17 | 477 | 225 | 0.4717 | — | — | — | — | — |
| 2026-10-24 | 509 | 280 | 0.5501 | — | — | — | — | — |
| 2026-10-31 | 503 | 262 | 0.5209 | 1,011.7 | 0.0710 | 154 | 416 | 0.630 |
| 2026-11-07 | 453 | 220 | 0.4857 | 1,014.8 | 0.0638 | 116 | 336 | 0.655 |
| 2026-11-14 | 456 | 245 | 0.5373 | 1,221.1 | 0.0533 | 143 | 388 | 0.631 |
| 2026-11-21 | 445 | 242 | 0.5438 | 1,887.4 | 0.0337 | 182 | 424 | 0.571 |
| 2026-11-28 | 497 | 246 | 0.4950 | 1,312.9 | 0.0541 | 141 | 387 | 0.636 |
| **2026-12-05** | **440** | **276** | **0.62727** | **1,148.4** | **0.0547** | **190** | **466** | **0.592** |

**Calendar grid (Mon–Sun), for comparison:** … 458 · 442 · 454 · **480** (w/e 11-29, the last
complete week), then a **partial** 2026-11-30 … 12-05 of **392 cases / 250 deaths over six
days** — weekly-equivalents **456.1** and **285.3**.

**The seven-grid sweep (evidence script, section 5) is the key diagnostic of this round:**

| weeks ending | last week, cases | ĝ cases | est. > 1 | branch | last week, deaths | ĝ deaths | branch |
|---|---|---|---|---|---|---|---|
| Sun 2026-11-29 | **480** | 1.00478 | 3/7 | A | 250 | 1.00557 | **A** |
| Mon 2026-11-30 | 471 | 1.00298 | 3/7 | A | 255 | 1.01341 | B |
| Tue 2026-12-01 | 463 | 1.00296 | 1/7 | A | 258 | 1.01677 | B |
| Wed 2026-12-02 | 461 | 0.99907 | 1/7 | A | 266 | 1.02443 | B |
| Thu 2026-12-03 | 441 | 0.98042 | 0/7 | A | 280 | 1.04120 | B |
| Fri 2026-12-04 | **414** | 0.96336 | 1/7 | A | 264 | 1.02067 | B |
| **Sat 2026-12-05 (adopted)** | **440** | **0.97838** | 2/7 | **A** | **276** | **1.03101** | **B** |

Three readings follow, and all three are used:

1. **The case direction is robust in sign-of-branch but not in magnitude.** Every one of the
   seven grids gives ĝ_cases **below** the branch cut of 1.00811, so cases take **branch A** on
   every alignment — a far stronger position than last round, when one alternative grid would
   have flipped the branch. But ĝ_cases itself spans **0.963 to 1.005** and the trailing-week
   level spans **414 to 480 (15.9%)**. The *level*, not the branch, is what the grid choice
   moves.
2. **The death direction is robust too, the other way.** Six of seven grids give ĝ_deaths above
   the cut, so deaths take **branch B**; only the Sunday grid (1.00557) would keep them on
   branch A. The deaths trailing week spans 250 to 280 (12%).
3. **The divergence is not a grid artifact.** On *every* grid, deaths are read as growing and
   cases as flat-to-falling. That is why the model treats the divergence as real enough to
   re-tune the D/C machinery, while treating the *size* of the anchor week's D/C as largely
   artifact.

Source 11's prescription for exactly this situation — where delayed reporting cannot be
corrected directly, **down-weight the most recent data and run sensitivity analyses** — is what
§2.1, §4.1 and §4.6 implement.

### 3.3 The deaths ratio — the central judgment of the round

The anchor week's reported D/C is **276/440 = 0.62727**, a series high (previous high 0.5734 in
the Mon–Sun peak week). The blended **`DC_NOW` = L0_deaths / L0_cases = 266.562 / 453.575 =
0.58769**, against 0.52187 last round.

**Every backward-looking estimate sits far below it, and they agree with each other:**

| estimate | value |
|---|---|
| AR(1) long run on the 14 anchor-aligned ln(D/C) (β = **−0.2261**, residual sd 0.0882) | **0.50989** |
| 12-week mean of the weekly D/C | **0.51464** |
| 12-week ratio-of-sums | **0.51403** |
| composition-implied (source 12, carried; see below) | **0.51179** |
| last four weeks' mean | 0.55084 |
| **anchor week** | **0.62727** |

**Composition-implied, with arithmetic.** Provincial cumulative CFRs from source 12 are Ituri
3,843/8,140 = 0.47211, Nord-Kivu 1,779/3,181 = 0.55926, Haut-Uélé 240/561 = 0.42781, the other
five 42/139 = 0.30216. Weighting by the carried incidence shares:

&nbsp;&nbsp;0.44294 × 0.47211 + 0.49516 × 0.55926 + 0.05609 × 0.42781 + 0.00580 × 0.30216
= 0.209117 + 0.276925 + 0.023996 + 0.001753 = **0.511791**

**Lag correction, and note that it now runs the OTHER way from last round.** Deaths lag cases by
≈ 9.3 d = 1.329 weeks, so the reported contemporaneous ratio is CFR × ĝ^(−1.329); inverting,
the cohort CFR implied by the anchor week is

&nbsp;&nbsp;0.58769 × 0.97838^1.329 = 0.58769 × 0.97137 = **0.57086**

— still **12% above** anything the geography can explain. Last round the case curve was rising
and this correction *reduced* the implied ratio; this round the case curve is falling and it
*still* cannot close the gap.

**So where does 0.627 come from?** The adopted reading is **timing and throughput, not severity**:

* the same week recorded **466 resolutions and 190 recoveries, both outbreak records**, while
  the isolation census fell to 1,019. A week in which the care pipeline discharges an unusual
  number of patients records an unusual number of **deaths** without any change in severity,
  while new confirmations fall;
* sources 9 and 10 establish the general point directly: **ratio estimators of severity computed
  from aggregate counts carry large and predictable statistical bias, worst when the inputs are
  moving** — and here the numerator rose 12% while the denominator fell 11.5% in the same week;
* the AR(1) is **more** anti-persistent than last round (β = −0.2261 against −0.1466), i.e. in
  this series a high D/C week has been followed by a low one, more reliably than before.

**But not entirely artifact.** The composition-implied ratio has risen to 0.51179 and Nord-Kivu
— the highest-CFR bloc (source 16: 59.7%) — was still gaining share at the last measurement;
the 12-week mean has itself risen (0.50302 → 0.51464).

**Adopted:** `ρ_k = dc_target + (DC_NOW − dc_target)·φ^k` with **DC_NOW = 0.58769**,
**dc_target ~ N(0.518, 0.042)** and **φ ~ N(0.38, 0.25)** clipped to [0,1], times
`LogNormal(0, 0.060)` per block, clipped to [0.25, 0.85]. Central
ρ = **0.54448 / 0.52806 / 0.52182 / 0.51945** — a strong but not complete reversion from 0.588,
landing just above the composition-implied 0.51179 and the 12-week 0.51403 by `+4`.

&nbsp;&nbsp;ρ₁ = 0.518 + (0.58769 − 0.518) × 0.38 = 0.518 + 0.06969 × 0.38 = 0.518 + 0.02648 =
**0.54448** ✓ (and ρ₄ = 0.518 + 0.06969 × 0.38⁴ = 0.518 + 0.00145 = **0.51945** ✓)

§4.6 sweeps the whole span: from `dc_target` = 0.500 to no reversion at all the `+1` death
median moves **−2.05% to +7.94%**, which is the honest width of this judgment.

### 3.4 Confirmation yield, the isolation census, and the throughput burst

| | w/e 11-14 | w/e 11-21 | w/e 11-28 | **w/e 12-05** |
|---|---|---|---|---|
| mean suspects in isolation | 1,221.1 | 1,887.4 | 1,312.9 | **1,148.4** |
| confirmations per isolation-day | 0.0533 | 0.0337 | 0.0541 | **0.0547** |
| implied mean residence time (d) | 18.7 | 29.7 | 18.5 | **18.3** |
| resolutions (deaths + recoveries) | 388 | 424 | 387 | **466** |
| recoveries | 143 | 182 | 141 | **190** |

The pipeline has **stabilised at a shortened residence time** — the backlog that built up over
2026-11-09 … 11-22 discharged two weeks ago and has not rebuilt — but the yield is still well
below October's 0.064–0.083. The anchor week adds something new: a **throughput burst** on the
resolution side with no corresponding rise in confirmations.

The implications are taken consistently across the five deliverables:

* **§3.3 / §4:** the burst is the mechanical explanation of the D/C spike, so ρ reverts strongly.
* **§4:** `P_REPORT_SHOCK` is **held at 0.14** — the pipeline is stable (a reason to cut) but a
  week in which throughput jumps while the two metrics move in opposite directions is exactly
  the lumpiness this mixture prices (a reason to raise), and the publication lag is three days
  rather than two. They cancel.
* **§7:** fewer confirmations out of a smaller pending pool is partly fewer cases *found*, so
  the case reporting rate is marked down slightly; the record death and resolution counts say
  the death net is, if anything, catching more.
* **§8:** the record in-care throughput raises the death mixture's **in-care** arm 0.310 → 0.320;
  the case mixture is **held**, because its two signals (a stable short residence time, versus
  an 11% fall in confirmations) point in opposite directions and cannot be separated with the
  data in the repo. The ambiguity is priced as variance instead.

### 3.5 Bloc composition — carried, stale, and down-weighted

| | Ituri | Nord-Kivu | Haut-Uélé + other five | total |
|---|---|---|---|---|
| **cases** increment 11-08…11-16 (9 d) | +297 | +228 | +59 | **584** = repo ✓ |
| **cases** increment 11-17…11-24 (8 d) | **+229** | **+256** | **+32** | **517** = repo ✓ |

Blocs: **I** = Ituri, **N** = Nord-Kivu, **O** = Haut-Uélé + the other five. Each window is
converted to a weekly equivalent with the same DOW profile used everywhere else, and the growth
ratio is raised to the reciprocal of the exposure-weighted separation of the two window
centroids (**1.2149 weeks** on this round's DOW profile) — all computed in the script. The
measured weekly bloc ratios are **Ituri 0.8862 · Nord-Kivu 1.2075 · other 0.6634**, with shares
**0.4429 / 0.4952 / 0.0619**, giving an unshrunk share-weighted national implied growth of
**1.03147 (+3.1%/week)**.

**`W_BLOC` is cut 0.12 → 0.08.** Two reasons, both specific to this round:

1. **The input is unchanged.** No provincial update was fetched, so the mechanism carries
   literally no information about the eleven days between 2026-11-25 and the anchor. Its
   implied +3.1%/week is a restatement of last round's +2.8%.
2. **It disagrees in sign again.** The national series has moved to **−2.2%/week**. Across five
   rounds the mechanism has read +0.5%, −8.7%, +1.9%, +2.8%, +3.1% against a national series of
   +0.7%, +1.8%, −2.7%, +0.5%, −2.2% — agreeing in sign **two times in five**. Last round the
   weight was explicitly *held* because the mechanism agreed in sign; the symmetric decision now
   that it does not, and is stale besides, is to cut.

It is not cut to zero because the composition is the only provincial information that exists at
all, and it still drives the spillover corridor weights, which must stay consistent with it.
Adopted: `SHRINK_MAIN = 0.20`, `SHRINK_OTHER = 0.10` → **g_Ituri = 0.97723**, **g_NKivu =
1.04149**, **g_other = 0.96634**, AR(1) memory 0.72, per-bloc innovation sds 0.085 / 0.105 /
0.170, symmetric regime-shock mixture. The resulting composite is
`R_k` = 1.008378 / 1.017909 / 1.028619 / 1.040539, so `R_k^0.08` = **1.000668 / 1.001421 /
1.002260 / 1.003184** — between **+0.07% and +0.32%** across the horizons. §4.6 shows the whole
span from `W_BLOC` = 0 to 0.20 moves the `+1` median by **0.17%** and the `+4` weekly level by
**0.80%**: immaterial, which is the point of the cut.

### 3.6 Why α = 0 is retained — and the phase-conditional drift

`phase_reg` (evidence script, section 8) regresses the **realised** forward per-week log growth
on **ln ĝ** at the origin, over post-peak daily origins:

| k | fitted slope (cases) | R² | n | decline bin (ĝ<0.98) realised/wk | flat bin (0.98–1.02) | growth bin (ĝ>1.02) |
|---|---|---|---|---|---|---|
| 1 | **−2.181** | **0.333** | 105 | **1.0543** (41) | 0.9578 (56) | 0.8342 (8) |
| 2 | −1.488 | 0.424 | 98 | 1.0385 (39) | 0.9571 (51) | 0.9201 (8) |
| 3 | −0.866 | 0.355 | 91 | 1.0159 (36) | 0.9653 (47) | 0.9637 (8) |
| 4 | −0.528 | 0.279 | 84 | 0.9992 (33) | 0.9712 (43) | 0.9692 (8) |

(Deaths: slopes −1.012 / −0.722 / −0.400 / −0.408, R² 0.10–0.14, with the growth bin at
0.8786 / 0.9220 / 0.9566 / 0.9586.)

The relationship is **far stronger than in any previous round** — R² 0.33 at k = 1 against 0.019
last round, because the origin set is now restricted to genuinely post-peak origins. In this
series a weak growth read has been followed by a **rebound** and a strong one by a **fall**.
**ĝ_cases = 0.97838 sits in the DECLINE bin, whose realised forward growth has been +5.4%/week
at k = 1; ĝ_deaths = 1.03101 sits in the GROWTH bin, whose realised forward growth has been
−12.1%/week at k = 1.** Extrapolating either ĝ would be wrong, and in opposite directions. **α = 0
is retained for a sixth round**: the measured ĝ is used only as the turning-point reference
regime, never as a forward rate.

**What is new: the drift is now conditioned on the phase.** Previous rounds applied the
**unconditional** post-peak bias of the level blend. This round that figure and the phase
evidence point in opposite directions, so the same statistic is measured **restricted to origins
in today's bin**:

| | k=1 | k=2 | k=3 | k=4 | n |
|---|---|---|---|---|---|
| unconditional, cases (anchor-weekday origins) | −0.03117 | −0.04434 | −0.05875 | −0.07888 | 16/15/14/13 |
| **conditional on the DECLINE bin, cases** | **+0.00467** | **+0.03309** | **+0.00252** | **−0.05122** | 41/39/36/33 |
| conditional on the GROWTH bin, deaths | −0.10251 | −0.13294 | −0.10298 | −0.13931 | 14 |

Blended at **`W_COND` = 0.50** — *not* 1.00, because ĝ_cases is only 0.17% below the 0.98 bin
edge and the Thu-ending grid puts it at 0.98042, inside the flat bin — gives
−0.01325 / −0.00562 / −0.02811 / −0.06505. That is visibly noisy and non-monotone in k (the
k = 2 conditional figure of +0.033 is an obvious outlier at n = 39), so it is **smoothed to a
drift linear in k by least squares through the origin**: β = −0.012301 per k. Finally **halved**
(`POSTPEAK_SHRINK = 0.50`, unchanged, for the hindsight selection on "post-peak"):

&nbsp;&nbsp;**`PP_DRIFT` = −0.00615 / −0.01230 / −0.01845 / −0.02460**, multipliers
**0.99387 / 0.98777 / 0.98172 / 0.97570** — about **−0.61%/week**, against last round's
−1.1%/week.

**A consistency check on the deaths side.** The deaths growth-bin conditional bias of −0.1025 at
k = 1 implies a central weekly deaths level of 266.562 × 0.903 = **240.7**. The adopted path
reaches 245.6 by a completely different route (the ρ reversion of §3.3), i.e. **−7.9%** against
the conditional evidence's −10.3% and the unconditional −2.6%. Two independent mechanisms land
within 2% of each other; the adopted one is the less aggressive of the two.

### 3.7 Level estimators, adopted regime ĝ, Rt proxy

**Level** (all on the Saturday grid):

| estimator | window | cases | deaths | weight |
|---|---|---|---|---|
| `m7` | 2026-11-29…12-05 | **440.0** | **276.0** | **0.60** |
| `prev7` | 2026-11-22…11-28 | **497.0** | **246.0** | 0.13 |
| `m14` | 2026-11-22…12-05 ÷ 2 | **468.5** | **261.0** | 0.10 |
| `m28` | 2026-11-08…12-05 ÷ 4 | **459.5** | **252.25** | 0.17 |
| `cohort` (Mon 11-30 … Sat 12-05, DOW-scaled) | cross-check | 456.09 | 285.27 | — |
| `monsun` (last complete Mon–Sun) | cross-check | 480.0 | 250.0 | — |

0.60×440.0 + 0.13×497.0 + 0.10×468.5 + 0.17×459.5 = 264.0 + 64.61 + 46.85 + 78.115 =
**L0_cases = 453.575**
0.60×276.0 + 0.13×246.0 + 0.10×261.0 + 0.17×252.25 = 165.6 + 31.98 + 26.10 + 42.8825 =
**L0_deaths = 266.5625**
**DC_NOW = 266.5625 / 453.575 = 0.58769**, and `L0_deaths = L0_cases × DC_NOW` by construction.

**The weights are HELD at 0.60/0.13/0.10/0.17.** The blend backtest over every daily post-peak
origin reproduces the same ordering for a **sixth** consecutive round:

| blend | cases k=1 | cases k=4 | deaths k=1 | deaths k=4 |
|---|---|---|---|---|
| 0.50/0.15/0.13/0.22 | −0.0352 / 0.1210 | −0.0886 / 0.1576 | −0.0323 / 0.1301 | −0.0789 / 0.2095 |
| 0.55/0.13/0.12/0.20 | −0.0341 / 0.1208 | −0.0874 / 0.1573 | −0.0310 / 0.1293 | −0.0774 / 0.2090 |
| **0.60/0.13/0.10/0.17 (adopted)** | **−0.0329** / 0.1210 | **−0.0861** / 0.1575 | **−0.0297** / 0.1291 | **−0.0760** / 0.2089 |
| 0.70/0.10/0.05/0.15 | −0.0311 / **0.1208** | −0.0841 / 0.1575 | −0.0276 / **0.1283** | −0.0735 / **0.2083** |
| m7 only | **−0.0229** / 0.1273 | **−0.0754** / 0.1628 | **−0.0185** / 0.1314 | **−0.0632** / 0.2112 |
| m28 only | −0.0538 / 0.1241 | −0.1063 / 0.1613 | −0.0520 / 0.1450 | −0.0989 / 0.2173 |

m7-heavier blends still have the smaller |bias| at every k for both metrics, and m7-only still
has the **largest** k = 1 RMS. The weights are **not** moved further toward m7 this round for a
specific reason: m7 is now the **lowest** of the four estimators (440 against prev7 497), and a
one-day shift of the grid moves it from 414 to 480. Source 11's prescription applies exactly.

**Growth.** Seven estimators per metric, each on that metric's own non-overlapping Saturday
series:

| estimator | cases | deaths |
|---|---|---|
| 7-on-7 ratio | **0.88531** | **1.12195** |
| 2-week vs previous 2-week | 1.01983 | 1.03530 |
| 3-week vs previous 3-week | 0.99290 | 1.01666 |
| 4-week vs previous 4-week | 0.98634 | 1.00546 |
| post-peak average (from w/e 2026-08-15, 16 weeks) | 0.97583 | 0.98274 |
| log-linear regression, last 4 weekly levels | 1.00034 | 1.03807 |
| log-linear regression, last 6 weekly levels | 0.98816 | 1.01682 |
| **mean — adopted ĝ** | **0.97838** | **1.03101** |

* **Cases: ĝ = 0.97838/week (−2.16%)**, against 1.00491 last round. Daily r = −0.00312.
  **Rt proxy** at a 15.4-day generation interval = 0.97838^(15.4/7) = **0.9530**. Halving time
  **31.7 weeks** — a slow decline, not a collapse. **Two of seven estimators above 1.**
* **Deaths: ĝ = 1.03101/week (+3.10%). Rt proxy = 1.0695.** Doubling time 22.7 weeks. **Six of
  seven estimators above 1**, and the pattern is systematic: every estimator except the
  post-peak average is above 1.
* **Alignment: see the seven-grid table in §3.2.** Cases take branch A on all seven grids;
  deaths take branch B on six of seven.

---

## 4. Deliverable 3.1 — Numbers

`forecasts/all/numbers/2026-12-08_full.csv` — **16 rows** (2 metrics × 2 types × 4 horizons).

### 4.1 Construction (four passes, 120,000 published paths, seed 20261208)

1. **Level.** `L0_cases = 453.575` from §3.7. Each path draws a shared level factor
   `LogNormal(0, LEVEL_LOGSD)` with **`LEVEL_LOGSD` raised 0.070 → 0.085**: the four estimators
   span **12.2%** (440–497) against 5.7% last round, and across the seven weekly grids the
   trailing-week level spans **15.9%** (414–480). Both are genuine level uncertainty and neither
   existed last round. The raise is smaller than the spread would license because the published
   width is governed by the calibration target in §4.4, not by the intrinsic spread.
2. **Bloc shares.** `s_Ituri ~ N(0.4429, 0.040)`, `s_other ~ N(0.0619, 0.018)`, Nord-Kivu the
   remainder, renormalised — the carried composition of §3.5.
3. **Bloc growth.** Attractors 0.97723 / 1.04149 / 0.96634, AR(1) memory 0.72, per-bloc
   innovation sds 0.085 / 0.105 / 0.170.
4. **Regime shocks**, per bloc, persistent from a uniformly chosen week: **exactly symmetric** —
   up 0.09 / 0.09 / 0.10 against down 0.09 / 0.09 / 0.10 (up mean +0.28 sd 0.14; down mean −0.25
   sd 0.12).
5. **Blend** toward flat persistence, geometric, **`W_BLOC = 0.08`**, times the
   phase-conditional drift `exp(PP_DRIFT_k)` of §3.6.
6. **Structural model error:** a widening random walk on the national log level, week-k step
   sd = **0.100·√k**. Symmetric in log, hence median-neutral.
7. **Reporting artifacts:** **14%** of blocks get a multiplicative shock — half a backlog
   release (×1.12–1.50), half a reporting gap (×0.68–0.92) — with 45% of the excess borrowed
   back from the next block. **Held** (§3.4).
8. **Deaths** = the path's reported case level × the mean-reverting reported D/C of §3.3:
   `dc_target ~ N(0.518, 0.042)`, `φ ~ N(0.38, 0.25)` clipped to [0,1],
   `ρ_k = dc_target + (0.58769 − dc_target)·φ^k`, times `LogNormal(0, 0.060)` per block, clipped
   to [0.25, 0.85].
9. **Observation noise — derived from the series, not typed.**
   `OBS_LOGSD = max(floor, sqrt( OBS_SHARE · WOW_SD² / 2 − 1/L0 ))` with `OBS_SHARE = 0.70`,
   `WOW_SD` the sd of the last ten week-on-week log changes on the model grid (**0.1029** cases,
   **0.1070** deaths), and floors 0.020 / 0.030. Gives **OBS_LOGSD_C = 0.0387** and
   **OBS_LOGSD_D = 0.0300 (at the floor)**. The predictive spread is therefore dominated by
   **level and regime uncertainty**, which is the honest description of where this forecast's
   uncertainty lives.
10. **Exposure.** Each block's Poisson intensity is the weekly-equivalent level ×
    `EXPC/EXPD ÷ 7`, i.e. ×**1.14053 (cases)** and ×**1.12365 (deaths)** at `+1` and ×1.000 at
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
| target log-sd, cases | 0.1674 | 0.2384 | 0.3094 | 0.3804 |
| intrinsic log-sd, cases | 0.1724 | 0.2304 | 0.2889 | 0.3517 |
| adjustment, cases | **shrink 0.9781** | widen 0.0614 | widen 0.1108 | widen 0.1449 |
| target log-sd, deaths | 0.2280 | 0.3087 | 0.3893 | 0.4700 |
| intrinsic log-sd, deaths | 0.2209 | 0.2892 | 0.3537 | 0.4274 |
| adjustment, deaths | widen 0.0564 | widen 0.1080 | widen 0.1627 | widen 0.1954 |
| `align_c` | 0.9990 | 1.0015 | 0.9984 | 0.9954 |
| `align_d` | 1.0009 | 0.9940 | 0.9884 | 0.9901 |

All adjustment factors and both align vectors are computed by the script from the pilots, not
typed in.

**The documented central mechanism path, with arithmetic.**
`R_k = 0.4429·0.97723^k + 0.4952·1.04149^k + 0.0619·0.96634^k` = **1.008378 / 1.017909 /
1.028619 / 1.040539**; blended at `W_BLOC = 0.08`, `R_k^0.08` = 1.000668 / 1.001421 / 1.002260 /
1.003184; times `exp(PP_DRIFT_k)` = 0.993868 / 0.987773 / 0.981717 / 0.975697; times
`L0_cases = 453.575`:

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| combined multiplier | 0.994532 | 0.989178 | 0.983937 | 0.978806 |
| **central weekly-equivalent cases** | **451.09** | **448.67** | **446.29** | **443.96** |
| × exposure (1.14053 / 1 / 1 / 1) → **central NEW cases** | **514.5** | **448.7** | **446.3** | **444.0** |
| ρ (reported D/C, weekly) | 0.54448 | 0.52806 | 0.52182 | 0.51945 |
| **central weekly-equivalent deaths** | **245.61** | **236.92** | **232.88** | **230.62** |
| × exposure (1.12365 / 1 / 1 / 1) → **central NEW deaths** | **276.0** | **236.9** | **232.9** | **230.6** |

### 4.2 Published medians and the arithmetic behind them

| metric | type | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|
| cases | new | **514** | **448** | **446** | **444** |
| cases | cumulative | **13,272** | **13,726** | **14,181** | **14,635** |
| deaths | new | **276** | **237** | **232** | **229** |
| deaths | cumulative | **6,608** | **6,849** | **7,088** | **7,326** |

* **Against the level — and mind the eight-day block.** The `+1` case median of **514** is an
  **eight-day** total; its weekly equivalent is 514 / 1.14053 = **450.7**, i.e. **−0.63%** on
  `L0_cases` = 453.575 and **+2.4%** on the anchor week's 440. At `+2..+4` the medians *are*
  weekly levels: 448 / 446 / 444, i.e. **−1.2% / −1.7% / −2.1%** on L0. **An essentially flat
  case path, ≈ −0.55%/week over four weeks**, against a measured current regime of −2.16%/week
  that α = 0 deliberately does not extrapolate and a decline-bin phase read that points the
  other way.
* **Deaths revert.** The `+1` death median of **276** is an eight-day total; weekly equivalent
  276 / 1.12365 = **245.6**, i.e. **−7.9%** on `L0_deaths` = 266.56 and **−11.0%** on the anchor
  week's 276. By `+4` the weekly level is 229, **−17%** on the anchor week. The coincidence that
  the `+1` eight-day median equals the anchor week's seven-day total (both 276) is exactly that
  — a lower weekly rate spread over one more day.
* `+1` cumulative = 12,758 + 514 = **13,272** ✓; deaths 6,332 + 276 = **6,608** ✓. **The
  identity holds at all 19 quantiles for both metrics by construction** (cases lo90
  12,758 + 389 = 13,147 ✓; hi90 12,758 + 680 = 13,438 ✓; deaths lo90 6,332 + 188 = 6,520 ✓;
  hi90 6,332 + 398 = 6,730 ✓) — enforced in the script and re-verified by the validator.
* Median cumulative at `+4` = **14,635** against 12,758 + (514 + 448 + 446 + 444) = 14,610: the
  median of the sum exceeds the sum of medians by 25 cases = **1.3% of the increment**, as it
  must for a right-skewed, positively-correlated path distribution. Deaths: 6,332 + (276 + 237 + 232 + 229) =
  6,332 + 974 = **7,306** against the published **7,326**, i.e. **+20 deaths = +2.1%** of the
  increment — the same effect, slightly larger because the deaths distribution is the more
  skewed of the two.
* **Sanity check on the `+1` block with no model at all.** "Repeat the trailing week, scaled by
  exposure" gives 440 × 1.14053 = **501.8** cases; the published median is **514**, **+2.4%
  above** it — because the blended L0 (453.575) sits above m7 (440). For deaths "repeat" gives
  276 × 1.12365 = **310.1** against the published **276**, **−11.0% below** it. **These two are
  the most consequential judgments of the round**: the case level is pulled *up* off a
  right-truncation-sensitive low week, and the death level is pulled *down* off a
  throughput-inflated high one. Both are comfortably inside the published 90% bands
  ([389, 680] and [188, 398]).
* **Cumulative robustness.** A flat 453.575/week with no drift and no bloc term gives cumulative
  12,758 + 453.575 × (1.14053 + 3) = **14,636** at `+4`, against the published **14,635** — a
  **0.007%** difference. **The cumulative case forecast is essentially insensitive to the
  within-window shape.**
* **Reported death-to-case ratio of the published medians:** `+1` **0.5370** (which is
  ρ₁ = 0.54448 scaled by the two metrics' different exposures, 0.54448 × 1.12365 / 1.14053 =
  0.53643 ✓), `+2` 0.5290, `+3` 0.5202, `+4` **0.5158** — a monotone, partial reversion from
  0.58769 toward the composition-implied 0.51179, by construction. The **cumulative reported
  CFR** moves from 0.49632 at the anchor to **0.50058** at `+4`.

### 4.3 Risks to the central path, named

* **Upward on cases — and this is the larger risk this round.** The decline-bin phase statistic
  is the strongest empirical relationship in the whole evidence base (R² 0.33), and it says a
  read like today's has been followed by **+5.4%/week**. The Sunday grid reads the trailing week
  at 480, not 440, and ĝ at 1.005, not 0.978. The 90-case Saturday is the file's most
  right-truncation-sensitive observation, and source 11 says delayed reporting biases forecasts
  **down**. If the Sunday grid is the right read, the `+4` median of 444 is roughly 6% low —
  which would place the outturn near the published hi20–hi30 (**488–513**).
* **Downward on cases.** Sixteen weeks past the peak with a post-peak average of 0.976/week; the
  7-on-7 ratio is 0.885; five of seven estimators are below 1; the Friday grid reads the
  trailing week at 414 and ĝ at 0.963; WHO's Director-General said on 2026-11-15 that
  transmission is slowing in several early epicentres.
* **Upward on deaths — the specific risk of this round.** The model calls the D/C spike an
  artifact and reverts it hard (−11% on the anchor week at `+1`). If the 0.627 is instead a
  level — Nord-Kivu at a 0.559 cumulative CFR and still gaining share would be the mechanism —
  then weekly deaths stay near 270–280 and the `+4` median of 229 is ~20% low, placing the
  outturn near the published hi50–hi60 (**313–337**). This is the single largest named risk in
  the set, and it is why `TGT_CAL_D` was raised to 1.00 rather than held.
* **Downward on deaths.** The AR(1) is anti-persistent at β = −0.2261; every backward-looking
  estimate of the ratio sits at 0.510–0.515; the growth-bin conditional blend bias is −10.3% at
  k = 1, i.e. *more* aggressive than the adopted path.
* **Ambiguous in sign.** Everything that degrades access degrades *both* transmission control
  and case ascertainment: it pushes true incidence up and reported incidence down. The funding
  shortfall and unpaid health workers (source 13) are the clearest current example. Priced as
  variance (bloc log-sds 0.085–0.170, the 14% two-sided reporting-shock mixture), never as a
  signed effect.
* **Specific to deaths, second item.** Whether another **bulk register revision** lands inside
  the window — `P_DEATH_REVISION = 0.05`, observed magnitude 314 records.

### 4.4 Interval width, and why it grows the way it does

Implied predictive log-sd of weekly-equivalent `new` (90% range ÷ 3.28971, log scale), measured
on the published ensemble, with the calibration target in brackets:

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases | **0.1698** (0.1674) | **0.2390** (0.2384) | **0.3107** (0.3094) | **0.3838** (0.3804) |
| deaths | **0.2280** (0.2280) | **0.3114** (0.3087) | **0.3980** (0.3893) | **0.4770** (0.4700) |

The targets are a **linear function of `days_from_anchor`** — the 2026-11-24 round's slope and
intercept, evaluated at 8/15/22/29 — times a factor that is **metric-specific for the first
time**: **cases ×0.93 (held)**, **deaths ×1.00 (raised from 0.93)**. They grow **linearly in
time**, not as √horizon, because forecast calibration degrades roughly linearly and because the
structural uncertainty here is about *which regime the curve is in* — a question that does not
resolve by averaging.

**Why the deaths target was un-calibrated.** Three reasons, all from §2.4: (i) the realised
2026-12-01 deaths z of **+0.85** is the largest since 2026-10-20 and lifts the last-five deaths
RMS(z) from 0.341 to **0.495**, against the case side's 0.309; (ii) the two metrics now take
**different turning-point branches** — the first time in the series — so the single national
regime assumption that the deaths band inherits is weaker than it was; (iii) the reported D/C is
0.07 above **every** backward-looking estimate of it, and whether that is artifact or level is a
genuinely open two-sided question whose resolution would move the deaths path by ±10%. The case
target is **held** at 0.93 rather than cut toward the ~0.75 the record would license, because
the 15.9% weekly-grid spread is genuine new uncertainty the historical record does not contain:
**the grid fragility is the reason the case factor is held, not a reason to raise it.**

The `+4` 90% interval for new cases is **[234, 827]** around 444, a factor of **3.53** (last
round 3.37); for deaths **[101, 485]** around 229, a factor of **4.80** (last round 4.04). The
deaths band is the wider of the two and visibly fat-tailed on both sides, because of the
bulk-revision mixture and now the raised target. **Cumulative intervals widen far less in
relative terms** because the anchor dominates: the `+4` cumulative 90% range is
**14,100–15,436** for cases (−3.7% / +5.5% around 14,635) and **6,977–7,859** for deaths
(−4.8% / +7.3% around 7,326).

### 4.5 Ascertainment and intervention assumptions

**These are forecasts of *reported confirmed* counts, and ascertainment is assumed stable in
expectation over 2026-12-06 … 2027-01-03**, with deliberately two-sided uncertainty around that.
The evidence this round is ambiguous rather than favourable: the confirmation pipeline is stable
at a shortened residence time and the death net is catching a record number of events, both of
which point up; the one measurable ascertainment input (contact follow-up, 85.1%) **could not be
refreshed** and is now eleven days old, and confirmations fell 11% out of a draining pool, which
points down. No signed drift is imposed; the two directions are priced against each other
through the **14% two-sided** reporting-shock mixture. The consequence for interpretation is
stated in §9.2.

The one place ascertainment is *not* assumed flat is the reported D/C ratio, where the model
carries a state in which the death net has permanently widened (step 8) — and §7 keeps the death
reporting rate above the case rate accordingly, which is what makes the reported death-to-case
relationship consistent with the two metrics having different ascertainment.

**Intervention effects assessed, not assumed.**
*Pharmaceutical — assessed as present but immaterial inside the window.* There is **no licensed
vaccine or specific treatment for Bundibugyo virus** (sources 12, 13, 15, 17). A trial began
enrolling in **Bunia (Ituri) on 2026-10-23** (source 15) and two further candidates are expected
after national approvals, with **results expected in early 2027**. By `+4` the trial is about
ten weeks into enrolment. Any population-level effect on *reported* counts would have to pass
through an enrolment ramp, an immunity lag, the incubation period and an ~14-day onset-to-report
delay before it could touch the curve, against ~450 confirmed cases a week nationally and 69
affected health zones. **Median effect on all 16 published numbers: zero.** It is one reason the
lower tail is left generous rather than trimmed. *(No operational, clinical or protocol detail is
used or needed for this assessment, and none was sought.)*
*Non-pharmaceutical — yes, and mostly at the border.* The measures on record are DRC's own exit
measures (Bunia commercial flights suspended since 2026-06-06; a 21-day international-travel
restriction on anyone who has been in an affected province), Uganda's entry screening and
temporary travel bans (ECDC 2026-11-09, now a month stale), and the African health ministers'
2026-10-30 decision to **keep borders open** while strengthening cross-border surveillance
(source 14). These affect §6, not §4; the DRC exit measures have been in force throughout the
window that sets λ_U, so they are embedded in the observed zero-event record rather than applied
again. Inside DRC, movement restrictions also *reduce case-finding*, a second reason not to treat
them as an unambiguous downward force on reported counts.

### 4.6 Sensitivity of the central path to the mechanism choices

From `all_forecast_trace_2026-12-08.py` (mechanism arithmetic only, so each row isolates the
choice). Weekly-equivalent cases at `+1…+4`:

| variant | weekly cases +1…+4 | `+1` vs adopted | `+4` vs adopted |
|---|---|---|---|
| **adopted** (`W_BLOC` 0.08, `W_COND` 0.50, L0 blend 453.575) | **451.1 / 448.7 / 446.3 / 444.0** | — | — |
| `W_BLOC = 0` (no provincial mechanism at all) | 450.8 / 448.0 / 445.3 / 442.6 | −0.07% | −0.32% |
| `W_BLOC = 0.12` (last round's value) | 451.2 / 449.0 / 446.8 / 444.7 | +0.03% | +0.16% |
| `W_BLOC = 0.20` | 451.5 / 449.6 / 447.8 / 446.1 | +0.10% | +0.48% |
| `POSTPEAK_SHRINK = 0` (no drift at all) | 453.9 / 454.2 / 454.6 / 455.0 | +0.62% | +2.49% |
| `POSTPEAK_SHRINK = 1.0` | 448.3 / 443.2 / 438.1 / 433.2 | −0.61% | −2.43% |
| `W_COND = 0` (unconditional drift only, every previous round's rule) | 449.3 / 445.1 / 440.9 / 436.8 | −0.40% | −1.60% |
| `W_COND = 1.0` (conditional drift only) | 452.9 / 452.3 / 451.7 / 451.2 | +0.41% | +1.63% |
| L0 = m7 (440) | 437.6 / 435.2 / 432.9 / 430.7 | −2.99% | −2.99% |
| L0 = prev7 (497) | 494.3 / 491.6 / 489.0 / 486.5 | **+9.57%** | **+9.57%** |
| L0 = m28 (459.5) | 457.0 / 454.5 / 452.1 / 449.8 | +1.31% | +1.31% |
| L0 = last complete Mon–Sun (480) | 477.4 / 474.8 / 472.3 / 469.8 | +5.83% | +5.83% |

**And the weekly-grid counterfactual — the dominant sensitivity of this round.** Re-running the
whole level read on each of the seven grids:

| weeks ending | m7 | blended L0 | D/C | `+1` weekly cases | vs adopted | `+1` weekly deaths |
|---|---|---|---|---|---|---|
| **Sat 12-05 (adopted)** | 440 | **453.6** | **0.5877** | **451.1** | — | **245.6** |
| Fri 12-04 | 414 | 433.7 | 0.5961 | 431.4 | **−4.4%** | 236.2 |
| Thu 12-03 | 441 | 445.3 | 0.5947 | 442.8 | −1.8% | 242.3 |
| Wed 12-02 | 461 | 450.2 | 0.5677 | 447.7 | −0.8% | 240.4 |
| Tue 12-01 | 463 | 451.6 | 0.5522 | 449.1 | −0.4% | 238.5 |
| Mon 11-30 | 471 | 464.9 | 0.5360 | 462.4 | +2.5% | 242.7 |
| Sun 11-29 | 480 | 471.7 | 0.5219 | 469.1 | **+4.0%** | 243.7 |

**Two conclusions.** (i) **The blend is doing its job**: although m7 swings 414–480 (15.9%), the
*blended* L0 swings only 433.7–471.7 (8.8%) and the resulting `+1` central path only −4.4% to
+4.0%, which is **a quarter of a `+1` predictive log-sd**. The adopted Saturday grid sits almost
exactly in the middle of that range. (ii) **The deaths path is even more stable across grids**
(236.2–245.6, a 4.0% span) *because* the ρ reversion absorbs most of the D/C variation: grids
with a lower D/C have a higher case level and vice versa. The weekly grid is the loudest feature
of the evidence and one of the quieter ones in the published numbers — which is the intended
design.

The deaths-side equivalent, holding the central case path fixed:

| `dc_target` / `φ` | ρ at +1…+4 | weekly deaths +1…+4 | `+1` vs adopted |
|---|---|---|---|
| 0.500 / 0.38 | 0.5333 / 0.5127 / 0.5048 / 0.5018 | 240.6 / 230.0 / 225.3 / 222.8 | −2.05% |
| 0.513 / 0.45 (last round's pair) | 0.5466 / 0.5281 / 0.5198 / 0.5161 | 246.6 / 237.0 / 232.0 / 229.1 | +0.39% |
| **0.518 / 0.38 (adopted)** | **0.5445 / 0.5281 / 0.5218 / 0.5195** | **245.6 / 236.9 / 232.9 / 230.6** | — |
| 0.525 / 0.38 | 0.5488 / 0.5341 / 0.5284 / 0.5263 | 247.6 / 239.6 / 235.8 / 233.7 | +0.80% |
| 0.518 / 0.60 (slower reversion) | 0.5598 / 0.5431 / 0.5331 / 0.5270 | 252.5 / 243.7 / 237.9 / 234.0 | +2.82% |
| no reversion at all (ρ ≡ 0.58769) | 0.5877 × 4 | 265.1 / 263.7 / 262.3 / 260.9 | **+7.94%** |

The full span is **10.0%** on the `+1` death median — four times last round's 2.3% span, because
`DC_NOW` is now far from the target. That span is the honest size of the §3.3 judgment, and it
is about half a `+1` deaths predictive log-sd (0.228).

---

## 5. Deliverable 3.2 — Turning points

`forecasts/all/turning_points/2026-12-08_full.csv` — **40 rows** (2 metrics × 5 events × 4
horizons).

### 5.1 Current dynamics of *new* reported counts (each metric from its own series)

* **New confirmed cases — a flat-to-declining curve that gave back last week's rise.** Weekly
  levels on the model grid: 651 (peak, w/e 08-15) → … → 434 → 477 → 509 → 503 → 453 → 456 → 445
  → **497** → **440**. The last week is **−11.5%** on the week before, **−32.4%** on the peak and
  **−3.0%** on `L0`. Seven growth estimators average **ĝ = 0.97838/week (−2.16%)**, with **two
  above 1** — and the split is systematic: the 7-on-7 ratio is 0.885 while the 2-week ratio is
  1.020, i.e. the two-week block is *up* and the one-week read is sharply *down*, which is the
  signature of a single swing week rather than a trend. Daily r = −0.00312; **Rt proxy 0.9530**
  at a 15.4-day generation interval; halving time 31.7 weeks. **Read: a slow decline, with the
  one-week read far steeper than anything the longer windows support, and a 15.9% weekly-grid
  spread that says the size of the fall is not robust — though its sign-of-branch is.**
* **New confirmed deaths — rising on every grid.** Weekly levels 365 (peak) → … → 222 → 225 →
  280 → 262 → 220 → 245 → 242 → 246 → **276**. The 7-on-7 ratio is **1.1220**, the 2-week ratio
  1.0353, the 4-week 1.0055, the 4-level regression 1.0381; only the post-peak average (0.9827)
  is below 1. Seven estimators average **ĝ = 1.03101/week (+3.10%)**; **Rt proxy 1.0695**;
  doubling time 22.7 weeks. **Read: a genuine upward move in reported deaths, happening at the
  same time as a record 466 resolutions and a record 190 recoveries — i.e. the death curve and
  the care-pipeline throughput moved together, which is why §3.3 reads most of the accompanying
  D/C spike as timing rather than severity.**

### 5.2 Operationalisation

For each path and horizon k: `W_k = new_k × 7 / dowsum_k` (the weekly-equivalent level — this
round `dowsum_1 = 7.9837` for cases and `7.8656` for deaths, and 7 exactly at `+2..+4`),
`c_k = ln(W_k / L₀)` the **net endpoint** change against the adopted current level, and
`m_k = k · ln ĝ` the current-regime projection. Constants, unchanged from every previous round:
`P = ln 1.075 = 0.072321`, `b = 0.090`/week, `u = 0.040`. Reference levels: **L₀_cases =
453.575** and **L₀_deaths = 266.562** (§3.7).

**Branch selection.** The branch is chosen by whether branch A is non-degenerate at all four
horizons — i.e. whether its `plateau` band `(min(m_k + u, P), P]` is non-empty for k = 1…4,
which requires `ln ĝ ≤ (P − u)/4 = 0.008080`, i.e. **ĝ ≤ 1.00811**.

* **Cases: ĝ = 0.97838 → branch A**, with a margin of **3.04%**, and **all seven weekly grids
  agree** (the closest, the Sunday grid, is still 0.33% inside). This is a far more robust branch
  call than last round's 0.32%.
* **Deaths: ĝ = 1.03101 → branch B**, the **first use of branch B in the series**, with a margin
  of **2.22%** on the other side. **Six of seven grids agree**; only the Sunday grid (1.00557)
  would keep deaths on branch A. The branch is a mechanical consequence of the rule, not a
  choice, and §5.4 explains what it does to the labels.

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
| cases (A) | `peak_decline` if new < | **462.6** | **362.7** | **324.3** | **290.0** |
| cases (A) | `continued_trend` / `plateau` boundary | **526.8** | **451.9** | **442.1** | **432.6** |
| cases (A) | `plateau` / `reacceleration` boundary | **556.1** | **487.6** | **487.6** | **487.6** |
| deaths (B) | `peak_decline` if new < | **278.6** | **248.0** | **248.0** | **248.0** |
| deaths (B) | `plateau` / `continued_trend` boundary | **296.7** | **272.2** | **280.7** | **289.4** |
| deaths (B) | `continued_trend` / `reacceleration` boundary | **337.9** | **339.2** | **382.7** | **431.7** |

### 5.3 Published probabilities, and how each follows from the Numbers distribution

Every probability is the **weight of Numbers paths falling in that regime** — the same 120,000
paths, classified one by one. No path is classified from the median.

| metric | horizon | continued_trend | any_substantial_change | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|
| cases | +1 | **0.31** | 0.69 | 0.13 | 0.25 | **0.31** |
| cases | +2 | 0.33 | 0.67 | 0.13 | 0.18 | **0.36** |
| cases | +3 | 0.34 | 0.66 | 0.12 | 0.15 | **0.39** |
| cases | +4 | 0.34 | 0.66 | 0.12 | 0.13 | **0.41** |
| deaths | +1 | 0.20 | **0.80** | 0.12 | **0.52** | 0.16 |
| deaths | +2 | 0.20 | **0.80** | 0.12 | **0.57** | 0.11 |
| deaths | +3 | 0.21 | 0.79 | 0.12 | **0.57** | 0.10 |
| deaths | +4 | 0.22 | 0.78 | 0.13 | **0.57** | 0.08 |

*(Values are path fractions rounded to 2 dp, with the largest regime absorbing the ≤0.01
rounding residual so the four sum to exactly 1 and `any_substantial_change` = plateau +
peak_decline + reacceleration exactly.)*

**Worked trace for cases at `+1`, readable straight off the Numbers CSV.** L₀ = 453.575,
exposure factor 1.14053, ĝ = 0.97838 so `m₁ = −0.021857`; branch A.
* `peak_decline` needs `c₁ ≤ m₁ − b = −0.111857`, i.e. weekly ≤ 453.575 × 0.894174 = 405.57, i.e.
  new₁ ≤ 405.57 × 1.14053 = **462.6**. The CSV has lo50 = 462 (25th pct) and lo40 = 473 (30th),
  so F(462.6) ≈ 0.250 + 0.05 × (462.6 − 462)/(473 − 462) = **0.253** → published **0.25** ✓.
* `continued_trend`'s upper bar is `c₁ = min(m₁ + u, P) = +0.018143`, weekly 461.88, new₁ =
  **526.8**. The CSV has hi10 = 524 (55th) and hi20 = 535 (60th), so
  F ≈ 0.550 + 0.05 × (526.8 − 524)/(535 − 524) = **0.563**, and continued ≈ 0.563 − 0.253 =
  **0.310** → published **0.31** ✓ (the ensemble's own path fraction is 0.307).
* `plateau`'s upper bar is `c₁ = P = 0.072321`, weekly 487.59, new₁ = **556.1**. The CSV has
  hi40 = 558 (70th) and hi30 = 546 (65th), so
  F ≈ 0.650 + 0.05 × (556.1 − 546)/(558 − 546) = **0.692**, and plateau ≈ 0.692 − 0.563 =
  **0.129** → published **0.13** ✓.
* `reacceleration` = 1 − 0.692 = **0.308** → published **0.31** ✓.

**Worked trace for deaths at `+2` (branch B, a whole week so no exposure factor).**
L₀ = 266.562, ĝ = 1.03101 so `m₂ = +0.061076`; `b·2 = 0.180`.
* `peak_decline` needs `c₂ < −P = −0.072321`, i.e. new₂ < 266.562 × 0.930233 = **248.0**. The CSV
  has hi10 = 245 (55th) and hi20 = 255 (60th), so
  F ≈ 0.550 + 0.05 × (248.0 − 245)/(255 − 245) = **0.565** → published **0.57** ✓ (the ensemble's
  own fraction is 0.561).
* `plateau`'s upper bar (= `continued_trend`'s lower bar) is `c₂ = max(m₂ − u, −P) = +0.021076`,
  new₂ = **272.2**. The CSV has hi40 = 276 (70th) and hi30 = 265 (65th), so
  F ≈ 0.650 + 0.05 × (272.2 − 265)/(276 − 265) = **0.683**, and plateau ≈ 0.683 − 0.565 =
  **0.118** → published **0.12** ✓.
* `reacceleration`'s bar is `c₂ = m₂ + 0.180 = +0.241076`, new₂ = **339.2**. The CSV has
  hi80 = 346 (90th) and hi70 = 321 (85th), so
  F ≈ 0.850 + 0.05 × (339.2 − 321)/(346 − 321) = **0.886**, and reaccel = 1 − 0.886 = **0.114**
  → published **0.11** ✓; `continued_trend` ≈ 0.886 − 0.683 = **0.203** → published **0.20** ✓.

`all_forecast_validate_2026-12-08.py` re-derives **all 32** of these boundary probabilities from
the published Numbers quantiles alone, by linear interpolation of the empirical CDF, with every
model constant (L₀, ĝ, the peak week, the exposures) **recomputed from `data/processed/`** rather
than taken from the generator, and requires each within 0.05 of the published value: **all 32
pass, largest gap 0.0091**.

### 5.4 Why the shape is what it is, and what is fragile about it

* **Cases: `reacceleration` is the modal regime from `+2`, and that is a statement about the
  bar, not a claim that a rebound is likely.** Under branch A `reacceleration` is a **fixed
  absolute bar** — the path ends more than 7.5% above `L₀`, i.e. **487.6 new cases a week at
  every horizon**. That bar is **below `prev7` (497)** and only **1.6% above the last complete
  Mon–Sun week (480)**. In other words, "reacceleration" this round means no more than
  "the curve goes back to where it was a fortnight ago", which the series did twice in the last
  six weeks. Read it that way, and 0.31–0.41 is unremarkable.
* **Cases: `peak_decline` falls steadily (0.25 → 0.13) because its bar compounds.** With
  ĝ = 0.978 the bar is −2.2% −9.0% = −11.2%/week compounding: 462.6 new cases at `+1` but only
  **290** at `+4`, a level the series has not seen in this outbreak. Reaching it requires the
  decline to *accelerate* sharply and stay accelerated, and the model puts 0.13 on that.
* **Cases: `plateau` is now a real regime (0.12–0.13), where last round it was a sliver
  (0.01–0.07).** The reason is arithmetic: when ĝ ≈ 1, `continued_trend` and `plateau` collapse
  onto each other and `continued_trend` absorbs the overlap. With ĝ = 0.978 they separate, and
  the band between the continued bar (432.6 at `+4`) and the reacceleration bar (487.6) is a
  **12.7%-wide** window of genuinely "flat" outcomes. **The central path itself sits in that
  window at `+4` (444 against a continued bar of 432.6)** — i.e. the model's own median says the
  measured −2.2%/week will *not* continue, which is exactly what §3.6 argues.
* **Deaths: `peak_decline` is the modal regime at 0.52–0.57, and this needs reading carefully.**
  Under branch B `peak_decline` means "ends more than 7.5% **below the current level**", i.e.
  **below 248 deaths a week**. Four of the last five weekly death levels (220, 245, 242, 246)
  are at or below that bar; only the anchor week's 276 is above. So the published 0.57 is
  **P(weekly deaths return to the range they occupied through November)** — a modest claim
  wearing a dramatic label, forced by the fact that ĝ_deaths reads the November level as a
  *growth* regime. At `+1` the bar is 278.6 new deaths over eight days against a median of 276,
  which is why the `+1` probability (0.52) is the lowest of the four: the central path sits
  almost exactly on the bar.
* **Deaths: `reacceleration` falls 0.16 → 0.08 because its bar compounds upward.** It requires
  +3.1% +9.0% = +12.1%/week compounding: 337.9 new deaths at `+1` rising to **431.7** at `+4`, a
  level never recorded in this outbreak (the peak week was 365).
* **What is fragile.** (i) **The deaths branch.** On the Sunday grid ĝ_deaths = 1.00557 would
  take branch A, under which `peak_decline` would become the compounding bar and
  `reacceleration` the fixed one — materially changing the deaths table. Six of seven grids
  support branch B, which is why it is adopted, but the reader should know. (ii) **`L₀` itself**:
  on the Sunday grid L₀_cases = 471.7 rather than 453.6, which would move every case bar up 4.0%
  and shift roughly 0.04 of probability from `reacceleration` into `peak_decline` at `+1`.
  (iii) The regimes are defined on the **reported** series, so the reporting artifacts of §3.1
  and §3.4 can change them: a backlog release inside a horizon block pushes paths into
  `reacceleration`, a publication gap into `peak_decline`. With `P_REPORT_SHOCK` at 0.14 this is
  a meaningful but not dominant share of `any_substantial_change`.

---

## 6. Deliverable 3.3 — Spillover

`forecasts/all/spread/2026-12-08_full.csv` — **80 rows** (9 neighbours + `ANY_NEIGHBOUR`, each
2 events × 4 horizons).

### 6.1 Mechanism

Importation into neighbour *i* is a Poisson process whose intensity is proportional to the
**same path's** cumulative reported DRC confirmed cases:

&nbsp;&nbsp;`Λ_imp,i(k) = λ_U · ξ · w_i · posture_i · Σ_{j≤k} new_j`

* `λ_U` — the export hazard **per reported DRC case** on the Uganda corridor, re-estimated
  mechanically from the repo. Uganda recorded new confirmed cases on **9 distinct report days**
  over the first **1,048** DRC confirmed cases (to 2026-06-21) and **zero** over the following
  **11,710** (to the anchor 12,758). The early regime — no border screening, outbreak not yet
  characterised — is down-weighted (×0.03) rather than discarded. Two corridor transits that
  produced **no confirmed Uganda case** are each counted as **half an event**: the Kenya index
  case, which travelled from DRC **via Uganda**, and the Nigeria case of 2026-10-20, a traveller
  **from Uganda**. `λ_U ~ Gamma(a, rate b)` with `a = 0.5 + 0.03×9 + 0.5 + 0.5 = 1.77` and
  `b = 11,710 + 0.03×1,048 = 11,741.44`, mean **1.50748 × 10⁻⁴ per reported DRC case** —
  **−3.3%** on last round's 1.55955 × 10⁻⁴, entirely from 392 more DRC cases accruing with zero
  events.
* `ξ ~ LogNormal(−½·0.35², 0.35)`, mean-preserving — a **shared** export-intensity factor.
* `posture_i` — a forward multiplier for the border measures on record: **Uganda 0.90** (raised
  from 0.88), **South Sudan 1.08** (held), **Rwanda 1.05** (held), all others 1.00. Uganda's
  continued small decay is the same reasoning as last round's 0.85 → 0.88: the 0.85 rested on
  ECDC's **2026-11-09** statement that Uganda "maintains entry screening and temporary travel
  bans to and from DRC", that statement is now a month old and could not be refreshed, Uganda's
  own outbreak has been declared over, and the 2026-10-30 ministerial agreed to keep borders
  open. Silence is not evidence of removal, so the step stays +0.02/round rather than jumping to
  1.00.

**Dependence assumption for ANY_NEIGHBOUR, stated and justified.** Neighbours are
*conditionally independent given* (a) the shared DRC reported-incidence path drawn from the
Numbers ensemble and (b) the shared export-intensity factor ξ. Both are genuine common drivers —
one national epidemic, one national export environment — so the marginals are **positively
dependent**, and ANY is read directly off the joint simulation (the fraction of paths on which
at least one neighbour records the event), never from a product formula. After rounding, ANY is
clamped into `[max_i p_i, min(1, Σ_i p_i)]` of the published per-neighbour values; **the clamp
was not binding at any horizon for either event** (raw ANY imported 0.118 / 0.203 / 0.276 / 0.339
against bounds [0.066, 0.129] / [0.119, 0.233] / [0.167, 0.333] / [0.212, 0.431]).

### 6.2 Corridor weights, and how the DRC trajectory near each border enters

Each `w_i` combines (1) the share of **currently active** DRC transmission in provinces adjacent
to *i*, (2) movement-corridor intensity, and (3) the neighbour's ability to detect and officially
confirm a case. **Every weight is HELD at last round's value**, because the incidence shares that
set them (Nord-Kivu 49.5% · Ituri 44.3% · Haut-Uélé 5.6% · other 0.6%) come from source 12 and
**could not be refreshed**. There is no evidence on which to move any weight; moving them on the
national trajectory alone would double-count, because the national trajectory already enters
every neighbour through the shared exposure.

| neighbour | adjacent DRC provinces (share of *current* incidence) | corridor | `w_i` | `posture` | `q_i` | imported by +4 |
|---|---|---|---|---|---|---|
| **Uganda** | Ituri (44.3%) **and** Nord-Kivu (49.5%) — **93.8% of the active epidemic**; the Kasindi–Mpondwe axis carried the Kenya case out of DRC | 7 PoEs, ~4,357 mean daily passengers (repo, pre-restriction), now restricted to screened essential travellers | **1.000** | **0.90** ↑ | 0.22 | **0.212** |
| **South Sudan** | Ituri's Aru/Aba northern tip; Haut-Uélé (5.6%, 8 of 13 health zones) including Dungu on the border | substantial informal and displacement movement; Kampala tripartite surveillance initiative; IOM PoE support | **0.255** | **1.08** | 0.55 | **0.075** |
| **Rwanda** | Nord-Kivu (Goma–Rubavu) and Sud-Kivu (3 cases). Nord-Kivu is the largest bloc at the last measurement | very high volume; but the active Nord-Kivu caseload is Beni/Butembo/Mandima, ~250–350 km north of Goma | **0.185** | 1.05 | 0.26 | **0.054** |
| **Central African Republic** | Bas-Uélé (13), Nord Ubangi (10), Sud Ubangi (2) — all static at the last measurement | Zongo–Bangui is a major crossing | **0.120** | 1.00 | 0.55 | 0.033 |
| **Burundi** | Sud-Kivu — Uvira–Gatumba; Sud-Kivu static at 3 cases | busy crossing, very small adjacent incidence | **0.062** | 1.00 | 0.45 | 0.017 |
| **Republic of the Congo** | Sud-Ubangi / Nord-Ubangi / Équateur river borders | river crossings; Kinshasa–Brazzaville | **0.055** | 1.00 | 0.47 | 0.016 |
| **Tanzania** | Lake Tanganyika ferries from Sud-Kivu / Tanganyika | low, far from active zones | **0.034** | 1.00 | 0.34 | 0.010 |
| **Zambia** | Haut-Katanga (Kasumbalesa) — no cases | very high trade volume but ~1,500 km from the epidemic | **0.028** | 1.00 | 0.36 | 0.008 |
| **Angola** | Kongo Central / Kwango / Lualaba — no cases | far | **0.022** | 1.00 | 0.38 | 0.006 |

**How §4 and §5 enter each neighbour's number.** The hazard is proportional to the *same* path's
cumulative reported incidence, so the spillover block inherits the Numbers distribution exactly:
the median cumulative DRC reported cases over the four blocks are **514 / 968 / 1,423 / 1,877**,
which is the Numbers CSV's median cumulative minus the anchor (13,272 − 12,758 = 514;
13,726 − 12,758 = 968; 14,181 − 12,758 = 1,423; 14,635 − 12,758 = 1,877) **to the unit**. The
`+4` exposure is **+0.5%** on last round's 1,868, because the flat case path and the eight-day
`+1` block almost exactly offset each other. Conversely, the `reacceleration` mass in §5 is what
populates the upper tail: on the 40.2% of paths that end `+4` above 487.6 cases/week the median four-week
cumulative exposure is 2,213 and Uganda's conditional importation probability is 0.26.

### 6.3 Local transmission

Local transmission requires an importation, then `Bernoulli(q_i)`, then a full generation: the
secondary case is confirmed at `t_import + Gamma(mean 15.4 d, sd 9.3 d) + Gamma(mean 5 d,
sd 3 d)`. This is computed exactly, not by a first-event approximation:
`Λ_loc,i(k) = λ_U ξ w_i posture_i q_i Σ_j new_j · A_{j,k}`, with `A_{j,k}` the precomputed daily
convolution of the two gammas against block j's day-of-week profile
(A = [[0.0086, 0.1442, 0.4417, 0.7081], [0, 0.0049, 0.1250, 0.4206], [0, 0, 0.0049, 0.1250],
[0, 0, 0, 0.0049]]). This makes `local_transmission ≤ imported_case` true by construction and
puts essentially zero probability inside the `+1` block for every neighbour. The first cell is
0.0086 against last round's 0.0051 purely because the `+1` block is eight days rather than seven,
so there is slightly more time for a generation to complete inside it.

**All `q_i` are unchanged.** No neighbour event has occurred on which to re-estimate; the Kenya
and Nigeria chains are both recorded closed. `q_Uganda = 0.22` remains the lowest of any
neighbour (crossings limited to screened essential travellers, transit barred for anyone with
recent DRC travel, 21-day quarantine for returning citizens), and the same measures *raise* the
chance an importation itself is confirmed, which is carried by `posture` on the importation arm —
the two effects pull in opposite directions on the two events, and the file shows it.

### 6.4 Published ANY_NEIGHBOUR and the bounds

| event | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| imported_case | **0.118** | **0.203** | **0.276** | **0.339** |
| local_transmission | **0.000** | **0.000** | **0.003** | **0.009** |

Bound check at `+4` for `imported_case`: `max_i p_i = 0.212` (Uganda) ≤ **0.339** ≤
`Σ_i p_i = 0.212 + 0.075 + 0.054 + 0.033 + 0.017 + 0.016 + 0.010 + 0.008 + 0.006 = 0.431` ✓.
For `local_transmission` at `+4`: 0.006 ≤ **0.009** ≤ 0.009 ✓. All 20 series are non-decreasing
across `+1…+4` and `local ≤ imported` at all 40 cells — checked by the validator on the rounded,
published values.

**Movement from last round.** ANY imported at `+4` **0.345 → 0.339**; Uganda 0.216 → **0.212**;
South Sudan 0.074 → **0.075**; Rwanda 0.056 → **0.054**; CAR 0.035 → **0.033**; Burundi
0.019 → 0.017; RoC 0.015 → 0.016; Tanzania 0.010 → 0.010; Zambia 0.008 → 0.008; Angola
0.006 → 0.006. ANY local at `+4` 0.009 → 0.009. **Nothing moved materially, and that is the
correct result**: three effects nearly cancel — λ_U **−3.3%** (more DRC cases, no events), the
Uganda posture **+2.3%**, and four-week exposure **+0.5%** — while the corridor weights, which
are what redistributed risk in each of the last two rounds, could not be refreshed and so did not
move.

### 6.5 Drivers I could not assess

(i) **The provincial composition itself — the largest unassessed driver this round.** The weights
rest on data to 2026-11-25 and the anchor is 2026-12-05; eleven days in which the national curve
fell 11% and the death curve rose 12% is more than enough for the provincial mix to have moved,
and the whole case/death divergence could in principle be a composition story (Nord-Kivu's higher
CFR gaining further share), which would raise Rwanda and Uganda together. Nothing in the repo can
test it. (ii) Crossing volumes for any border other than Uganda's — the repo carries PoE data only
for the seven DRC→Uganda points, and even that predates the restriction, so the 0.90 posture is a
judgment, not a measurement. (iii) Screening *coverage* or alert-system *performance* in any
neighbour — the Uganda dashboard has been static since 2026-07-28. (iv) The current displacement
picture — the repo's IDP matrices predate this outbreak; WHO and Africa CDC both name conflict
and displacement as drivers, and this is the gap most likely to make these numbers too low,
particularly for South Sudan. (v) Whether Uganda's restriction **redirects** movement to informal
routes, including routes toward Rwanda and South Sudan. (vi) Whether enforcement matches
announcement anywhere. (vii) **Province-level incidence *inside* Nord-Kivu** — whether its share
is in the Beni/Butembo north (Uganda's border) or has moved south toward Goma (Rwanda's).
Rwanda's weight of 0.185 assumes the former; if it is the latter, Rwanda's probabilities are
materially too low.

---

## 7. Deliverable 3.4 — Underreporting (present-state nowcast, keyed to 2026-12-05)

`forecasts/all/underreporting/2026-12-08_full.csv` — **6 rows** (3 quantities × 2 metrics).

### 7.1 The quantity

The share of **true** cases (by symptom onset) and **true** deaths (by date of death) occurring
up to 2026-12-05 that is **never** reported as confirmed. Reports that are merely pending are
*not* underreporting — they belong to §8. There are no horizons.

### 7.2 Signals triangulated

| signal | reading | direction |
|---|---|---|
| **Contact-tracing follow-up — HIGH but now STALE** | **85.1%** of identified case contacts under follow-up (source 12, data to 2026-11-25), against 81.6% (11-19), 69.8% (11-09), 84% (11-03), 83.4% (09-23). **Eleven days old and not refreshable this round.** A series-high reading that cannot be confirmed as current is weaker evidence than it was a week ago. | up, but **decayed** |
| **Confirmations fell 11% out of a draining pool** | weekly confirmations 497 → 440 while the isolation census fell 1,312.9 → 1,148.4 (anchor-day value 1,019, lowest since early October) and the yield was flat at 0.0541 → 0.0547. Fewer confirmations out of a smaller pending pool is at least partly fewer cases **found**, not only fewer occurring. | **DOWN (cases)** |
| **A record death and resolution count** | 276 confirmed deaths, 466 resolutions and 190 recoveries, all outbreak records. The death net is, if anything, catching more. | **up (deaths)** |
| **Share of new cases arising OUTSIDE known contact lists** | **more than 80%** (source 13, 2026-11-15). Unchanged, not refreshed, not relaxed. Following the listed contacts well is not the same as listing the right contacts. | **DOWN (cases)**, the main counterweight |
| **Community-death share** | **more than 65%** (source 13), up from 63.7% (source 16). Not refreshed; not relaxed. | down (deaths, small) |
| **Response financing and workforce** | only **$1.3bn of $2.9bn** pledged released; health workers unpaid for months (source 13). Unresolved. | down, qualitative |
| **Reported D/C vs its composition-implied value — THE GAP HAS WIDENED SHARPLY** | the anchor week's reported 0.62727 against a provincially-weighted **0.51179** (§3.3): a gap of **0.1155**, against 0.0090 last round. Most of that is read as a timing artifact, but a reported ratio far above what the geography implies is, at the margin, evidence that **cases** are the under-ascertained metric. | **widens the r_C vs r_D gap** |
| **Observed vs expected CFR** | reported cumulative CFR 6,332/12,758 = **0.49632** against a BDBV historical band of **0.30–0.50** (source 17). | pins the *ratio* r_C/r_D, not the level |
| **External calibration of the level** | source 17's reanalysis of the 2007 Uganda BDBV outbreak found that correcting for under-ascertainment moved the CFR from 31% to 25% — a materially incomplete case count even in a 131-case outbreak with a concentrated response. This outbreak is seven months old across **eight provinces and 69 of 178 health zones**. | anchors the level band |
| **Explicit external statement** | ECDC (source 12): "it is likely that the outbreak in DRC is larger than currently reported". WHO (source 16): conflict, insecurity, displacement and limited access hamper surveillance, case finding and contact tracing. | down, qualitative |
| **Suspected cases never tested** | **could not be assessed** — `national_cumulative_suspected_cases` ends 2026-08-04 and `..._under_investigation` ends 2026-07-11. | |
| **Serosurvey / capture–recapture / burial-registry comparison** | **could not be assessed** — none exists in-repo or in any source consulted. | |
| **Province-specific reporting rates** | **could not be assessed** — no provincial denominator of suspected cases, contacts or deaths is published. | |

### 7.3 One distribution, three monotone transforms

The case reporting rate is a logit-normal, `r_C = expit(logit(0.618) + 0.650·z)` with z ~ N(0,1);
the death reporting rate is the **comonotone** transform `r_D = expit(logit(0.618) + 0.650·z + δ)`
with `δ ~ N(0.57532, 0.295)` — the *same* z, so the two are coupled, and δ carries the evidence
that deaths are better ascertained than cases (δ_median = logit(0.742) − logit(0.618) =
1.056390 − 0.481068 = **0.575322**; the script computes it from the two medians rather than taking
it as a free parameter). Draws are **antithetic in both variates**, so the empirical medians are
*exactly* 0.618 and 0.742 with no Monte-Carlo error, and the two derived quantities are computed
from the **rounded, published** reporting rate so the file is self-consistent as written.
`underreporting_rate = 1 − r` and `underreporting_factor = 1/r` are monotone **decreasing**
transforms of the same draw, so medians map to medians and the interval bounds swap sides.
400,000 draws.

| metric | quantity | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| cases | reporting_rate | 0.357 | 0.511 | **0.618** | 0.715 | 0.825 |
| cases | underreporting_rate | 0.175 | 0.285 | **0.382** | 0.489 | 0.643 |
| cases | underreporting_factor | 1.21 | 1.40 | **1.62** | 1.96 | 2.80 |
| deaths | reporting_rate | 0.471 | 0.640 | **0.742** | 0.823 | 0.903 |
| deaths | underreporting_rate | 0.097 | 0.177 | **0.258** | 0.360 | 0.529 |
| deaths | underreporting_factor | 1.11 | 1.22 | **1.35** | 1.56 | 2.12 |

Transform checks: 1 − 0.825 = 0.175 ✓; 1 − 0.357 = 0.643 ✓; 1/0.825 = 1.2121 → 1.21 ✓;
1/0.357 = 2.8011 → 2.80 ✓; 1/0.618 = 1.6181 → 1.62 ✓; deaths 1 − 0.903 = 0.097 ✓,
1 − 0.471 = 0.529 ✓, 1/0.471 = 2.1231 → 2.12 ✓, 1/0.742 = 1.3477 → 1.35 ✓. The validator
re-checks all **76** transform pairs against the published 3-dp rates; all pass.

**Internal consistency on the level.** `r_C/r_D = 0.618/0.742 = 0.8329`, so the implied **true**
cumulative CFR is 0.49632 × 0.8329 = **0.4134** — comfortably inside the BDBV historical 0.30–0.50
band and between the 2007 Uganda adjusted figure (0.25–0.31) and the 2012 DRC broad-definition
0.47. **The flow check needs a caveat this round.** The medians imply true current flows of
453.575/0.618 = **734 cases/week** and 266.562/0.742 = **359 deaths/week**, a flow CFR of
**0.4895** — uncomfortably near the top of the historical band. But that figure inherits the
anchor week's D/C of 0.588, which §3.3 argues is substantially a ratio-estimator artifact
(sources 9, 10); substituting the 12-week ratio-of-sums of 0.51403 gives **0.51403 × 0.8329 =
0.4281**, in line with last round's 0.4387. **The high flow CFR is therefore a restatement of the
D/C anomaly, not independent evidence about ascertainment**, and the cumulative check (0.4134) is
the one that carries weight.

**Movement from the prior.** Cases **0.622 → 0.618**; deaths **0.740 → 0.742**; dispersion
`R_LOGIT_SD` **0.630 → 0.650**. The case rate falls on the stale follow-up reading and the 11%
drop in confirmations out of a draining pool; the death rate rises marginally on the record death
and resolution counts; so the ratio `r_C/r_D` falls 0.8405 → **0.8329**, which is the intended
response to the D/C gap widening (if the reported ratio is far above what the geography implies,
cases are the metric being missed). **The dispersion widens**, reversing last round's narrowing,
because the one measurable ascertainment input is now stale *and* the two metrics have diverged.
It is not widened beyond 0.650 because the level evidence itself has not changed — and no direct
measurement of ascertainment exists at all: no serosurvey, no capture–recapture study, no
onset-dated line list.

---

## 8. Deliverable 3.5 — Late reporting (cohort week 2026-11-30 … 2026-12-06)

`forecasts/all/future_underreporting/2026-12-08_full.csv` — **18 rows** (9 per metric).

### 8.1 The quantity and the construction

The cohort is cases **by symptom onset** and deaths **by date of death** in
**2026-11-30 … 12-06**, restricted to those that **will eventually be reported as confirmed** (so
the delay CDF integrates to 1; never-reported events live in §7). `current_week_ending` =
**2026-12-06**, which is **one day beyond the anchor**: the cohort days carry ages **6 … 0**
measured from `current_week_ending` (the quantity is defined as "not yet reported *by*
`current_week_ending`"), exactly as in every previous round, but **the cohort's last day is not
itself observed in the series**. That is one of three reasons the shared uncertainty is widened
below. Cohort days are weighted by each metric's own trend (**−0.312%/day** for cases from
ĝ = 0.97838, **+0.436%/day** for deaths from ĝ = 1.03101), giving mean cohort ages of **3.012
days (cases)** and **2.983 days (deaths)** — the first round in which the two differ in direction,
because the two curves are moving opposite ways.

Delay distributions are three-component gamma mixtures. The three-component shape and the heavy
slow tail follow the structure source 18 finds empirically for reporting backfill; the
right-truncation arithmetic is the standard one of Höhle & an der Heiden, evaluating each cohort
day's survival function at its age.

**Cases (onset → confirmed report), mean 14.25 days — HELD, because the two signals cancel:**

| weight | mean | sd | what it is |
|---|---|---|---|
| **0.545** | **8.2 d** | 4.6 | live case-finding: onset → alert → sample → sitrep. **Held.** The pipeline argument for speeding it up is intact — the suspect pool went on draining (weekly mean 1,312.9 → 1,148.4, implied mean residence time 18.5 → **18.3 days**, against 29.7 two weeks ago) and the yield was flat at 0.0541 → 0.0547. But confirmations themselves **fell 11%**, and a smaller pool feeding fewer confirmations is equally consistent with case-finding having **slowed**. Neither reading can be separated with the data in the repo, so the weights and means are held and the ambiguity is priced as variance instead. |
| **0.330** | 12.6 d | 5.5 | detection at or after death: onset → death (~9.3 d) + ~3 d to confirm and publish. 49.6% of confirmed cases have died and >65% of deaths are community deaths, so ≈ 0.496 × 0.65 = **32%** of confirmed cases are plausibly first detected at or after death; the weight sits just above that because the contact-tracing finding shifts cases from the live arm into this one. |
| **0.125** | 45 d | 30 | retrospective case-finding and reconciliation. Held; ECDC still records DRC data as "under continuous review and harmonisation" and the funding/payroll disruption is unresolved. |

**Deaths (date of death → confirmed-death report), mean 6.19 days** (was 6.23) — one move:

| weight | mean | sd | what it is |
|---|---|---|---|
| **0.320** ↑ | 2.0 d | 1.3 | death in care of an already-confirmed case. Raised 0.310 → 0.320 because the anchor week recorded **466 resolutions and 190 recoveries, both outbreak records** — direct evidence that an unusually large number of that week's deaths occurred among patients already in the care pipeline, which is the fastest-reporting arm. |
| **0.625** ↓ | 5.8 d | 3.4 | community death requiring post-mortem confirmation. Mean held at 5.8 d because the ">65% community" figure is unchanged. |
| **0.055** | 35 d | 25 | retrospective reconciliation. Held; the documented +314 Ituri harmonisation of 2026-10-31 remains the reason this component exists. |

**Cross-check against the generic surveillance benchmark** (50% of reports by ~6 days, 90% by
~13): the case mixture reaches 50% at day **9.8** and 90% at day **25.2**; deaths at **3.9** and
**10.9**. Slower than the European reference for cases — the expected direction for a rural,
access-constrained, partly post-mortem detection system.

**Uncertainty:** a shared lognormal factor on all component scales (**log-sd 0.24, raised from
0.22**), a per-component factor (log-sd 0.12), and a Dirichlet (concentration 50) on the mixture
weights. The raise has three named reasons: (i) source 18's standing warning — nowcasts of this
family fail precisely when reported incidence changes abruptly — has never applied more directly,
since reported weekly cases went 445 → 497 → 440 while deaths went 242 → 246 → 276; (ii) the case
mixture's two signals point in opposite directions (above); (iii) the cohort week's last day is
beyond the anchor and so is itself projected. **60,000 scenarios.** On **every scenario** the
identities hold exactly — the script records a maximum absolute error of **1.25 × 10⁻¹⁶**, machine
epsilon:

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
| cases | **0.915** | 0.412 | 0.280 | 0.096 | 0.031 | 0.499 | 0.209 | 0.112 | **0.078** |
| deaths | **0.639** | 0.491 | 0.087 | 0.015 | 0.007 | 0.136 | 0.047 | 0.030 | **0.022** |

Median identity check: cases 0.412 + 0.280 + 0.096 + 0.031 + 0.078 = **0.897** against 0.915
(1.8 pp apart); deaths 0.491 + 0.087 + 0.015 + 0.007 + 0.022 = **0.622** against 0.639 (1.7 pp).
Both gaps are the expected difference between medians-of-sums and sums-of-medians and are far
smaller than the quantile spreads (the `+1` case late-report 90% interval alone is 0.236–0.552).
The gaps are slightly larger than last round's 1.5 pp, which is the direct arithmetic consequence
of the widened `SHARED_LOGSD`.

### 8.3 Reading, and the signals that could not be assessed

* **Right-truncation is very large for cases and moderate for deaths.** **91.5%** of the cases
  with onset in the cohort week have not yet been confirmed; **63.9%** of its deaths. The
  difference is structural: the case cohort's clock starts at *symptom onset* and must run
  through care-seeking, alerting and confirmation, whereas the death cohort's clock starts at
  *death*, by which point ~32% of events belong to already-confirmed cases in care and need only
  to be recorded.
* **Delay shape: fast catch-up with a persistent tail.** 41.2% of the case cohort's eventual
  reports arrive in the first following week and a further 28.0% in the second; **7.8% arrives
  after four weeks**.
* **Metric difference, stated explicitly:** deaths backfill about **3.7× faster** than cases at
  `+1` (still_+1 0.136 vs 0.499), and the gap persists at every quantile. It has widened
  marginally from last round's 3.6× because the death in-care arm was raised while the case
  mixture was held.
* **One indirect validation, and it is neutral.** The repo's cumulative series does not revise:
  the 2026-11-29 row still reads 12,366 / 6,082, so sitrep-level daily backfill over the last
  cohort week was again **0.0%**. Across six measurable cohort weeks it has read +6%, −1.4%,
  +0.2%, n/a, 0.0%, 0.0% — centred on zero. That is a check on the *sitrep* delay, not the
  *onset* delay this deliverable models.
* **Could not be assessed:** (i) the *trend* in the delay distribution — no line list with onset
  dates exists, and the confirmation-yield series confounds delay with ascertainment, which is
  precisely why the case mixture was **held** rather than moved this round; (ii) any direct
  onset-to-report distribution for this outbreak — the components are assembled from the
  published onset-to-death parameter, the in-care/community death split and a generic
  surveillance benchmark; (iii) whether bulk register revisions like the +314 are net *additions*
  of previously-unconfirmed community deaths, in which case the death cohort's backfill is
  lumpier than a smooth gamma mixture can represent — **still the single largest unresolved
  question in this deliverable**; (iv) **whether the anchor week's case fall is incidence or
  reporting.** If it is reporting, part of the cohort week's eventual reports are *delayed beyond*
  the normal pattern and `unreported_this_week` is understated; if it is incidence, the figure is
  right. This is the mirror image of last round's "is the rise catch-up?" question and it is why
  the `unreported_this_week` 90% interval is left at 0.806–0.976 for cases rather than narrowed;
  (v) province-level delay differences, since no provincial timeliness measure is published;
  (vi) **the cohort's last day (2026-12-06) is not observed**, so its contribution to the cohort
  is projected from the metric's own trend rather than measured.

---

## 9. Cross-deliverable coherence

### 9.1 Numbers ↔ turning points

The regime probabilities are **not** a separate model. The same 120,000 paths that produce the
Numbers quantiles are classified one by one into the four regimes on the weekly endpoint
`c_k = ln(W_k/L₀)` (§5.2); no path is classified from the median.
`all_forecast_validate_2026-12-08.py` re-derives **all 32** boundary probabilities from the
**published Numbers quantiles alone**, by linear interpolation of the empirical CDF at the three
regime bars, with every constant recomputed from `data/processed/`, and requires each within 0.05
of the published turning-point value: **all 32 pass, largest gap 0.0091**. Traces in §5.3 for
cases at `+1` and deaths at `+2`. Anyone with the Numbers CSV can reconstruct the turning-point
CSV to two decimals.

The link carries this round's two dynamic changes without any adjustment being made for them:

* **Cases.** Because ĝ_cases flipped to 0.97838, the `peak_decline` bar moved **down** (to 290
  new cases/week at `+4`, from 336 last round) while the `continued_trend` band **narrowed from
  above** (its `+4` upper bar is 432.6, *below* the published median of 444). Mass therefore flows
  out of `continued_trend` and into `plateau`, which rises from a 0.01–0.07 sliver to a real
  0.12–0.13 regime. **Nothing was tuned to produce that; it is the arithmetic of the same
  distribution against moved bars**, and it is the turning-point expression of the §3.6 claim
  that the measured decline will not continue.
* **Deaths.** The branch flip to B is what makes `peak_decline` modal. The published deaths
  medians (245.6 / 236.9 / 232.9 / 230.6 weekly) sit **below** the branch-B peak bar of 248.0 at
  every horizon, so the Numbers distribution and the turning-point table are saying the same
  thing in two vocabularies: *weekly deaths revert to their November range*.

### 9.2 Numbers ↔ underreporting

The Numbers forecast **reported confirmed** counts; ascertainment enters them only through
*changes* in reporting over the window. **Stable ascertainment in expectation is assumed** (§4.5),
with two-sided uncertainty through the 14% reporting-shock mixture. The evidence this round is
genuinely ambiguous rather than favourable (a stable short pipeline and a record death net
against a stale follow-up reading and an 11% drop in confirmations), so no signed drift is
imposed.

**Keeping the reported death-to-case relationship consistent with the two metrics' different
ascertainment.** §7 puts the case reporting rate at 0.618 and the death rate at 0.742, a ratio of
**0.8329**. Applying that ratio to the published reported D/C of the medians gives the implied
**true** CFR at each horizon:

| | anchor | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|
| reported D/C of the medians | 0.49632 (cumulative) | 0.5370 | 0.5290 | 0.5202 | 0.5158 |
| × 0.8329 → implied **true** CFR | **0.4134** | 0.4472 | 0.4406 | 0.4332 | **0.4296** |

All five sit inside the BDBV historical 0.30–0.50 band, and the flow figures **decline** across
the window toward the cumulative one — which is the arithmetic signature of the model treating
the anchor week's ratio as an excursion rather than a new level. The cumulative reported CFR
moves 0.49632 → **0.50058** over the window, a +0.9% drift that is entirely the mechanical
consequence of the first block's deaths being large relative to its cases.

### 9.3 Late reporting ↔ underreporting

The two **partition** the missing reports: §7 covers reports that **never** arrive, §8 the delay
among reports that **do**. The implied share of the cohort week's **true** events reported by `+k`
is `reporting_rate × (1 − still_unreported_+k)` (assuming the cohort's ascertainment matches §7's):

| metric | +1 | +2 | +3 | +4 | ceiling (= r) | never reported |
|---|---|---|---|---|---|---|
| cases | 0.309 | 0.489 | 0.549 | **0.570** | 0.618 | 0.382 |
| deaths | 0.641 | 0.707 | 0.720 | **0.726** | 0.742 | 0.258 |

**Plausibility check.** Four weeks after the cohort week, **57.0%** of its true cases and **72.6%**
of its true deaths are reported as confirmed, against ceilings of 61.8% and 74.2%. Both are below
their ceiling by the right amount — the residual (4.8 pp of cases, 1.6 pp of deaths) is exactly the
slow tail of §8's retrospective component, and it is larger for cases than for deaths, as it must
be given a 45-day retrospective arm at weight 0.125 against a 35-day one at weight 0.055. The case
figure says that **a month after the fact, roughly four in ten of the week's true infections are
still not in the confirmed count**, of which about three in ten never will be and one in ten is
still in the pipeline. That is a strong claim, and it rests on the ECDC statement that the outbreak
is likely larger than reported (source 12), the Africa CDC finding that >80% of cases arise outside
contact lists (source 13) and the 2007 Uganda reanalysis (source 17) — not on any direct
measurement, because none exists.

### 9.4 Late reporting ↔ numbers

Late reports arriving within the horizon intervals **are** part of the reported counts in §4 — they
are not a correction to be applied afterwards. The two are kept consistent in both directions:

* **The backlog assumption is shared.** §3.4 reads the pipeline as *stable at a shortened residence
  time*: the November backlog discharged two weeks ago and has not rebuilt. §8 therefore **holds**
  the case delay mixture rather than speeding it further, and §4 **holds** `P_REPORT_SHOCK` at 0.14
  rather than cutting it. Both say the same thing: there is no large pending volume waiting to be
  released inside the window, but the week-to-week administrative lumpiness that produced a record
  466 resolutions has not gone away.
* **Reading the recent fall in light of §8.** The series shows an 11.5% one-week *fall* in cases on
  the model grid. §8 says the natural weekly arrival is ~41% of a cohort in its first following
  week. A one-week drop of 57 cases is well inside what a modest shift in the delay distribution
  can produce on its own: if the previous week's cohort backfilled 5 percentage points *slower*
  than normal, that alone removes ~22 cases from the anchor week, and the two-week block (937) is
  actually **+4.0%** on the two before it (901). **That is precisely why the central path does not
  extrapolate the fall** — the `+1` median is 2.4% *above* a naive repeat of the anchor week — and
  it is the §8-based form of the argument made from the grid sweep in §3.2.
* **Reading the deaths rise the same way.** Symmetrically, §8's death mixture backfills 49% of a
  cohort in the first following week, so a week in which the in-care arm discharged a record number
  of events will print high and then give it back. §3.3's strong ρ reversion is the §4 expression
  of that, and §8's raised in-care weight is the §8 expression. **The two are the same assumption.**
* **No double counting.** §4 forecasts the *reported* series as published, which already contains
  whatever late reports arrive in each block; §8 describes the composition of those arrivals for one
  specific cohort. Neither is added to the other anywhere.

### 9.5 Spillover ↔ the rest

* **Same anchor, same paths.** The spillover exposure is the *same* 120,000 Numbers paths: the
  median cumulative new DRC reported cases over the four blocks are **514 / 968 / 1,423 / 1,877** —
  equal, to the unit, to the Numbers CSV's median cumulative minus the anchor (§6.2).
* **How the DRC trajectory near each border enters.** The corridor weights are set by the §3.5
  composition, which could not be refreshed, so **none moved**; the whole of this round's change in
  the spillover numbers comes from the national trajectory via the shared exposure and from λ_U's
  mechanical fall. That is why the table barely moves (Uganda 0.216 → 0.212, ANY 0.345 → 0.339)
  despite a large change in the national *shape*: the four-week cumulative exposure is what the
  hazard sees, and it moved only +0.5% (1,868 → 1,877) because the flat case path and the extra
  `+1` day offset each other almost exactly.
* **How §5 enters.** The turning-point `reacceleration` mass is exactly the upper tail of the
  exposure distribution: on the 40.2% of paths that end `+4` above 487.6 cases/week the **median
  four-week exposure is 2,213** reported cases and Uganda's conditional importation probability is
  **0.26**, against 0.212 unconditionally and a 1,877 median over all paths. The `peak_decline`
  paths (13.3%) carry a median four-week exposure of **1,435** and Uganda **0.18**. **ANY_NEIGHBOUR's 0.339 at `+4` is an average over that whole
  regime distribution, not a point forecast conditioned on the central path.**
* **Deaths do not enter spillover, and that is deliberate.** The export hazard is per reported
  *case*. This round's death-side divergence therefore has no direct effect on §6, which is correct:
  a throughput burst in the care pipeline does not export infection. It would matter only if the
  divergence were a composition story (Nord-Kivu gaining share), which would raise Rwanda and
  Uganda — and that is listed as the largest unassessed driver in §6.5.
* **Consistency with the ascertainment story.** §7 says roughly 38% of true DRC cases are never
  reported. The export hazard λ_U is estimated **per reported case**, so it already absorbs that
  factor: if true incidence is 1.62× reported, the per-*true*-case export hazard is 1/1.62 of λ_U,
  and the product — which is what the model actually uses — is unchanged. The spillover numbers do
  **not** need to be scaled up for underreporting.

---

## 10. Self-check

`all_forecast_validate_2026-12-08.py` re-reads the five published CSVs and reports
**ALL CHECKS PASS**. Specifically:

| check | result |
|---|---|
| Numbers: header exact, **16 rows**, all 19 quantiles ascending in every row, non-negative integers | ✓ |
| Numbers: cumulative ≥ anchor at every quantile and non-decreasing across `+1…+4` | ✓ |
| Numbers: `+1` cumulative = anchor + `+1` new at **all 19** quantiles, both metrics | ✓ |
| Turning points: header exact, **40 rows**, probabilities 2 dp in [0,1] | ✓ |
| Turning points: `continued_trend + any_substantial_change = 1` and `any = plateau + peak_decline + reacceleration`, all 8 metric×horizon cells | ✓ |
| Turning points: all **32** boundary probabilities re-derived from the published Numbers quantiles with constants recomputed from `data/processed/`, largest gap **0.0091** | ✓ |
| Spillover: header exact, **80 rows**, 3 dp, neighbour set exactly the nine land-border neighbours + `ANY_NEIGHBOUR` | ✓ |
| Spillover: non-decreasing across `+1…+4` (all 20 series), `local ≤ imported` (all 40 cells), `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` (all 8 cells) | ✓ |
| Underreporting: header exact, **6 rows**, rates 3 dp, factor 2 dp, ordering ascending, rates in (0,1] | ✓ |
| Underreporting: all **76** transform pairs (`1 − r` and `1/r` with bounds swapped) agree with the published rates | ✓ |
| Late reporting: header exact, **18 rows**, fractions 3 dp in [0,1], ordering ascending, `horizon_week_ending` = `horizon_date` at every `+k` | ✓ |
| Late reporting: identities exact on **every** scenario (max abs error 1.25 × 10⁻¹⁶); `still_unreported` non-increasing in k and ≤ `unreported_this_week` at all 19 quantile levels | ✓ |
| Shared frame: (`forecast_date`, `anchor_date`, `days_from_anchor`, `horizon_date`) identical across Numbers, Turning points and Spillover; `forecast_date`/`anchor_date` identical in the other two | ✓ |
| Every current-outbreak figure traces to an in-repo file; every web input cited with URL and date; no current-outbreak data fetched this round | ✓ |
