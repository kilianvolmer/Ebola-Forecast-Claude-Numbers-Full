# Reporting-delay / backfill nowcast — 2026 Bundibugyo EVD outbreak (DRC)

**forecast_date:** 2026-12-01
**information cutoff:** 2026-12-01T01:00Z
**current_week_ending:** 2026-11-29 (the latest Sunday on or before forecast_date; cohort week Mon 2026-11-23 → Sun 2026-11-29)
**anchor_date:** 2026-11-29 — cumulative confirmed **12366 cases / 6082 deaths** (INSP sitrep N°199)
**Output CSV:** `forecasts/future_underreporting/2026-12-01_full.csv` — **18 rows, DRC only** (md5 `84444b48c21d15527643873d495d33e6`)
**Code:** `reasoning/code/late_reporting_evidence_2026-12-01.py` (measures only) · `reasoning/code/late_reporting_nowcast_2026-12-01.py` (produces every CSV value) · `reasoning/code/late_reporting_selfcheck_2026-12-01.py` (**1369 checks, 0 failures**). Machine-readable outputs: `reasoning/code/_late_evidence_2026-12-01.json`, `reasoning/code/_late_params_2026-12-01.json`. Interpreter `/usr/bin/python3` with numpy 2.4.6 / scipy 1.17.1 (installed at run time; the repo image ships without them).
**Prior run:** `forecasts/future_underreporting/2026-11-24_full.csv` / `reasoning/2026-11-24_future-underreporting-full.md` — scored in §9 and used as a prior, not copied. No `prior_forecasts/` mount was provided, so the in-repo prior round was read directly.

> **What this is.** A nowcast of *recoverable* reporting delay for the **most recent reporting
> week's occurrence cohort**: of the cases (by symptom-onset date) and deaths (by date of death)
> occurring in **2026-11-23 → 2026-11-29** *that will eventually be reported as confirmed*, what
> fraction was **not** reported by the end of that week, and how that missing mass arrives as
> **late reports** over the four following weeks. It is **not** a four-week count forecast, and it
> **excludes** never-reported cases and deaths — those are the separate underreporting task.

---

## Headline — the congestion episode cleared, and the week is fully observed

**1. Last week's move reverses.** The 2026-11-24 run raised `μ₁` by ×1.196 on a suspect-pool
congestion episode. That episode has ended inside the cohort week, and **every** measure that drove
the rise has reversed:

| like-for-like Mon–Fri | wk to 2026-11-15 (pre-episode) | wk to 2026-11-22 (congested) | **cohort wk to 2026-11-29** |
|---|---|---|---|
| suspected-in-isolation pool (mean) | 1180.2 | 1864.6 | **1168.8** (−37.3 % on the week) |
| confirmations | 326 | 330 | **368** (+11.5 % on the week, **+12.9 %** on the pre-episode week) |
| congestion gauge (pool ÷ confirmations) | 3.620 | 5.650 | **3.176** |
| Mon–Fri case dispersion (CV of 5 single days) | 0.170 | **0.380** (highest of 8) | **0.107** (**lowest of 8**) |
| Thu+Fri cases/day vs the day-of-week expectation | — | **−35.2 %** | **+27.4 %** |
| Thu+Fri deaths/day vs the day-of-week expectation | — | −14.6 % | **+22.0 %** |

The pool fell **2124 → 1161 in one day** on 2026-11-23 (−963, the largest one-day fall anywhere in
the series) and has sat at 1092–1248 ever since (cohort-week CV **0.039**). The case channel did not
spike on that day (+69, an ordinary Monday), so the pool emptied without a confirmation surge.

**2. The cohort week is observed 7/7, and the horizon-0 report is in hand.** `anchor_date`
**equals** `current_week_ending` for the first time in this series: the row for 2026-11-29 carries
12366 / 6082, and the metadata names **sitrep N°199 dated 2026-11-29** as the anchor report. The
last five runs had to *bet* on whether the week-closing report existed (P = 0.93, 0.96, 0.97, 0.975,
0.965 — all five resolved correctly); this week there is nothing to bet on. `P_CUT` is degenerate at
day 6, no day of the cohort week is imputed, and the implied-count arithmetic uses the raw observed
flow (480 cases / 250 deaths).

**3. Net effect, on the same denominator and the same code: cases 0.944 → 0.923, deaths
0.925 → 0.905**, i.e. the headline returns to roughly its pre-episode level. The attribution block
(§4.6) shows the move is **almost entirely `μ₁`**.

---

## 1. Sources

### 1.1 Current-outbreak data — repository only

Every current-outbreak figure in this file traces to a file under `data/processed/` or
`forecasts/`. No current-outbreak count was taken from the web; the ECDC figures in §1.3 are
**corroborations** of the in-repo series, never inputs.

| File | What is used |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC daily cumulative confirmed cases / deaths / recovered / suspected-in-isolation, **2026-05-14 → 2026-11-29 (191 rows**, 9 more than the 2026-11-24 run). The cohort week is bounded on the left by **2026-11-22 (cases 11886, deaths 5832)** and runs to **2026-11-29 = 12366 / 6082**, i.e. **7 of 7 days of flow**, all as clean single-day increments. 2026-11-02 is **still absent**, as are confirmed values at 2026-10-07 / 10-08 |
| `data/processed/DRC_numerical_data_daily_metadata.json` | `github` block: the mirror reaches **2026-11-29** on all four live columns — level with the anchor, so **no cohort-week day is parser-only**. `insp_fallback`: **N°199 = 2026-11-29**, `https://insp.cd/sitrep-n199-mve-bdbv-29-11-2026/`, pdf `…/SitRep_N199_29-11-2026_corrige_VF.pdf` — **the anchor report is a corrected re-issue for a second consecutive week**. `insp_gap_fallbacks`: 22 entries, **no new entry** (last 2026-10-23). `github_parser_conflicts`: **11 entries, zero new since 2026-11-06** (third clean week). `national_cumulative_suspected_cases` / `…_under_investigation` still stop at **2026-08-04** |
| `data/processed/outdated_INSP_reports.csv` | Log of superseded INSP sitreps. **Still 5 entries — no new one, for an eighth consecutive week.** Most recent remains report_date 2026-10-01, N°140, i.e. **59 days** before the anchor |
| `forecasts/underreporting/2026-12-01_full.csv` | The sibling permanent-undercount estimator's 2026-12-01 output, which appeared between two executions of this run. **Used only for the legacy-basis reconciliation (§5) and one context line in the implied counts (§7); it enters no published value.** Same anchor (2026-11-29), so no staleness widening. DRC `underreporting_rate` medians **0.447** (cases), **0.289** (deaths). md5 `2745e26fa7f64fe6157a55bbb83d94e0`. **The published CSV's md5 was `84444b48c21d15527643873d495d33e6` both before and after that file appeared** — the mechanical proof that `w_never` enters nothing published |
| `forecasts/future_underreporting/2026-11-24_full.csv`, `reasoning/2026-11-24_future-underreporting-full.md` | The prior round. Its documented cells and aggregates are the earlier **vintage** for the revision check (§3.8); its completion call, weekend-factor rule, horizon-0 bet, `μ₁` move and `w_slow` calls are scored in §9 |

Uganda is out of scope: the deliverable is **DRC only**.

**Data quality.** Across all 191 rows: **0 monotonicity violations** on cumulative cases, deaths and
recoveries; **0 ordering violations**. Publication coverage over 2026-10-19 → 2026-11-29 is
**41 of 42** calendar days on both metrics — the single gap is 2026-11-02. Feed staleness at
forecast_date is **2 days** (4 days last run, 3 days in the four before that) — the shortest of the
series.

**Weekly totals are differences of cumulative values at the week boundaries**, never sums of daily
increments, so interior gaps cost resolution, never mass.

### 1.2 Method and delay-shape literature (web, public, non-actionable)

Carried from earlier runs in this series; nothing newer at this cutoff bears on the parameters.

* **McGough SF, Johansson MA, Lipsitch M, Menzies NA (2020).** *Nowcasting by Bayesian Smoothing.*
  **PLoS Comput Biol** 16(4):e1007735 — the delay-probability vector β_d over a reporting triangle,
  with occurred-but-not-yet-reported estimated as N_t = Σ_d n_{t,d}. **This is the structure in §4**,
  with β_d supplied from literature + in-repo calibration rather than learned from a reference-time
  triangle (§10).
* **Tariq A, Yan P, Bleichrodt A, Chowell G (2025).** *Nowcast-It: A Practical Toolbox for Real-Time
  Adjustment of Reporting Delays in Epidemic Surveillance.* **Viruses** 17(12):1598,
  doi:10.3390/v17121598 — "real-time reports of current disease burden often substantially
  underestimate the number of cases"; on **weekly Ebola data from the DRC** it selected a
  **7-week** delay window. The published warrant for carrying mass out to +5 weeks and beyond.
* **Johnson KE, Tang ML, Tyszka E, et al.** *Baseline nowcasting methods for handling delays in
  epidemiological data.* **Wellcome Open Res** 10:614 (v2, 2026), doi:10.12688/wellcomeopenres.25027.2
  — right-truncation of primary events "can create a misleading impression of declining trends in
  recent data". The week to 2026-11-22 was exactly that illusion, and §3.3 shows it being repaid.
* **Charniga K, Park SW, Akhmetzhanov AR, et al. (2024).** *Best practices for estimating and
  reporting epidemiological delay distributions.* arXiv:2405.08841 — the reason the within-week
  growth `r` is carried explicitly.
* **Beesley LJ, Osthus D, Del Valle SY (2022).** *Addressing delayed case reporting in infectious
  disease forecast modeling.* **PLoS Comput Biol** 18:e1010115 — its counsel against chasing short
  runs of movement in an indirectly identified parameter is why the Little's-law weight stayed at
  0.40 **and** why the multiplier is floored this week rather than driven below its baseline on one
  week's reading (§4.1).

**Magnitude benchmarks for a mature DRC EVD response** (carried, unchanged):

| Source | Verbatim estimate |
|---|---|
| Akhmetzhanov et al. (2019), **Epidemics** 27:123–131 | "The mean reporting delay was estimated at **11.6 days (95 % CI 11.3, 11.9)**" |
| Tariq et al. (2019), **Epidemics** 26:128–133 | mean delay fell to **3.3 weeks (95 % CI 2.7–4.2)** by Sept 2018; attacks on health workers "hindered epidemiological surveillance activities, leading to substantial reporting delays" |
| Mizumoto et al. (2019), **Euro Surveill** 24(42):1900588 | **11.02 d (CI 10.28–11.8)**, September 2019 |

Those three agree at **11.0 / 11.6 / 11.9 d**. All derive from **weekly** WHO sitreps and so carry
aggregation lag that INSP's **daily** publication does not. This run: **10.96 d (cases) / 12.44 d
(deaths)** at central parameters (Monte-Carlo medians 10.94 / 12.27), against 12.43 / 13.10 last
run. **Both are back inside the benchmark band**, which is one of the reasons the multiplier is
floored at 1.0 rather than taken below it (§4.1).

### 1.3 Public qualitative context on this outbreak (web) — no figures taken as inputs

* **ECDC, dated update 26 November 2026** —
  <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-11-26> (retrieved
  2026-12-01). DRC **12 021 confirmed cases / 5 904 deaths, data up to 24 November**. This
  **matches the repository exactly** at 2026-11-24 (12021 / 5904). The update repeats that data are
  "**under continuous review and harmonisation**", that given "**gaps in epidemiological information
  and limited follow-up of contacts**" the outbreak is **likely larger than reported**, and that
  community transmission is ongoing. Contact follow-up is **85.1 %** of identified contacts — its
  best reading of the three available (83.1 % on 16 Nov, 81.6 % on 19 Nov) but still short of the
  95 % threshold. **69 of 178 health zones** across eight provinces have reported cases (68 on
  19 Nov).
* **ECDC index of dated updates** —
  <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026> (retrieved 2026-12-01). The
  **most recent update is 26 November**; a 30 November page returns HTTP 404. ECDC's own lag is
  ~2 days, so the independent feed corroborates cohort day 2 only, and says nothing about days 3–7.
* **Africa CDC, reported 15 November 2026** —
  <https://www.aljazeera.com/news/2026/11/15/africa-cdc-says-ebola-outbreak-in-dr-congo-still-not-under-control>
  (retrieved 2026-12-01): the outbreak is "still not under control" six months in; most new cases
  arise **outside known contact lists** and many deaths occur **in the community** rather than in
  treatment centres; surveillance and contact tracing in Ituri are constrained by **insecurity and
  restricted access**. The page's only remark on testing capacity is attached to a **June 2026**
  photo caption and is **not** a current assessment, so it is not used.
* **WHO AFRO / DON**: no WHO Disease Outbreak News later than **DON622 (23 October 2026)** was
  reachable at this cutoff, so the surveillance-performance indicators carried from it — national
  contact follow-up 79.7 % against a 95 % threshold, and most recent deaths occurring in communities
  (307 of 482 = **63.7 %**) — remain the most recent of their kind, now partly superseded by ECDC's
  85.1 %.

**Agreement check.** Zero disagreements between the web sources and the repository this week: the
ECDC dated update reproduces the repository's cumulative pair exactly at 2026-11-24. The one
standing disagreement is historical and recorded in §3.7 (the 314-death harmonisation batch), where
the repository's value is the one used.

---

## 2. Frame

* **Country.** **DRC only.** Eight provinces, **69 of 178 health zones** (ECDC, 26 Nov 2026).
* **forecast_date** = **2026-12-01** (a Tuesday); information cutoff **2026-12-01T01:00Z**.
* **anchor_date** = **2026-11-29**, the latest date on or before the cutoff on which the DRC series
  reports a cumulative confirmed value. **anchor** = cases **12366**, deaths **6082** (same row,
  INSP N°199). The feed is **2 days** stale at forecast_date.
* **current_week_ending** = **2026-11-29**, the latest Sunday on or before forecast_date (verified
  in code). The **cohort** is cases with symptom onset, and deaths with date of death, in
  **Mon 2026-11-23 → Sun 2026-11-29**, restricted to those that will eventually be reported as
  confirmed.
* **Observability.** `anchor_date` **equals** `current_week_ending` — the strongest observation
  position of the series. The cumulative counter spans Sun 2026-11-22 → Sun 2026-11-29, so **7 of 7
  days of flow** are observed by differencing (**480 cases / 250 deaths**), every one a clean
  single-day increment. **No day is imputed anywhere in this run.**
* **Horizon 0** is the last sitrep published *within* the cohort week: **N°199 dated 2026-11-29**,
  which **is** the anchor row. §4.3 therefore sets the cut day to **6 with probability 1**.
* **Occurrence definition.** Cases = date of symptom onset; deaths = date of death. This is what
  makes horizon 0 large: a case with onset on Sun 2026-11-29 has essentially no chance of appearing
  in a report dated 2026-11-29.
* **Horizons.** +1 = **2026-12-06**, +2 = **2026-12-13**, +3 = **2026-12-20**, +4 = **2026-12-27** —
  verified in code as `current_week_ending` + 7k and against the runtime contract.

---

## 3. Evidence

All arithmetic below is produced by `reasoning/code/late_reporting_evidence_2026-12-01.py`, which
sets no parameter; it only measures. Section numbers match that script's output.

### 3.1 Weekly report-date totals

| week ending | new confirmed cases | new confirmed deaths | d:c | days | isolation mean (n) | gauge |
|---|---|---|---|---|---|---|
| 2026-10-04 | 487 | 224 | 0.460 | 7 | 841.0 (7) | 1.727 |
| 2026-10-11 | 463 | 233 | 0.503 | 7 | 953.1 (7) | 2.059 |
| 2026-10-18 | 486 | 221 | 0.455 | 7 | 917.1 (7) | 1.887 |
| 2026-10-25 | 508 | 285 | 0.561 | 7 | 1052.8 (6) | 2.073 |
| 2026-11-01 | 472 | 239 | 0.506 | 7 | 1004.4 (7) | 2.128 |
| 2026-11-08 | 458 | 228 | 0.498 | 7 | 1015.7 (6) | 2.218 |
| 2026-11-15 | 442 | 239 | 0.541 | 7 | 1323.3 (7) | 2.994 |
| **2026-11-22** | **454** | **239** | **0.526** | **7** (now complete) | **1950.7 (7)** | **4.297** |
| **2026-11-29 (cohort)** | **480** | **250** | **0.521** | **7** | **1180.0 (7)** | **2.458** |

**The week ending 2026-11-22 is the scoring line.** The 2026-11-24 run observed it as 330 / 182 over
five days and *completed* it to **461.5 / 254.4**. It is now complete at **454 / 239** — the run
overshot by **+1.7 % (cases) / +6.4 % (deaths)** (§9).

Like-for-like Mon–Fri blocks, which carry no imputed day on either side:

| week ending | Mon–Fri cases | Mon–Fri deaths | d:c | Mon–Fri isolation mean (n) | **Mon–Fri gauge** |
|---|---|---|---|---|---|
| 2026-09-27 | 256 | 120 | 0.469 | 858.6 (5) | 3.354 |
| 2026-10-04 | 326 | 156 | 0.479 | 833.4 (5) | 2.556 |
| 2026-10-11 | 311 | 167 | 0.537 | 966.4 (5) | 3.107 |
| 2026-10-18 | 349 | 155 | 0.444 | 911.6 (5) | 2.612 |
| 2026-10-25 | 324 | 201 | 0.620 | 1061.8 (5) | 3.277 |
| 2026-11-01 | 354 | 171 | 0.483 | 1018.0 (5) | 2.876 |
| 2026-11-08 | 346 | 176 | 0.509 | 1029.5 (4) | 2.975 |
| 2026-11-15 | 326 | 178 | 0.546 | 1180.2 (5) | 3.620 |
| 2026-11-22 | 330 | 182 | 0.552 | 1864.6 (5) | **5.650** |
| **2026-11-29** | **368** | **193** | **0.524** | **1168.8 (5)** | **3.176** |

Cohort-week increments — every day present, nothing merged:

| date | dow | cases | deaths | isolation | recovered |
|---|---|---|---|---|---|
| 2026-11-23 | Mon | +69 | +35 | **1161** (−963 on the day) | 3307 |
| 2026-11-24 | Tue | +66 | +37 | 1092 | 3332 |
| 2026-11-25 | Wed | +68 | +39 | 1248 | 3349 |
| 2026-11-26 | Thu | **+87** | +35 | 1183 | 3363 |
| 2026-11-27 | Fri | **+78** | **+47** | 1160 | 3387 |
| 2026-11-28 | Sat | +64 | +31 | 1222 | 3406 |
| 2026-11-29 | Sun | +48 | +26 | 1194 | 3421 |
| **7-day total** | | **480** | **250** | mean **1180.0** | |

Case flow is **+5.7 %** on the complete week (480 vs 454) and **+11.5 %** Mon–Fri (368 vs 330);
death flow is **+4.6 %** / **+6.0 %**. *Both measured on report dates, not occurrence dates.*

### 3.1b Weekend factors — re-estimated, and **not used** this run

The cohort week is 7/7, so no completion is needed; the factors are re-estimated only to score the
prior run (§9) and to carry forward. Saturday factor = Sat increment ÷ that week's Mon–Fri mean;
Sunday factor = Sun increment ÷ that week's Mon–Sat mean.

| week ending | Sat c / d | Sat factor c / d | Sun c / d | Sun factor c / d |
|---|---|---|---|---|
| 2026-09-27 | +78 / +49 | 1.523 / 2.042 | +49 / +23 | 0.880 / 0.817 |
| 2026-10-04 | +102 / +34 | 1.564 / 1.090 | +59 / +34 | 0.827 / 1.074 |
| 2026-10-11 | +64 / +21 | 1.029 / 0.629 | +88 / +45 | 1.408 / 1.436 |
| 2026-10-18 | +40 / +25 | 0.573 / 0.806 | +97 / +41 | 1.496 / 1.367 |
| 2026-10-25 | +88 / +38 | 1.358 / 0.945 | +96 / +46 | 1.398 / 1.155 |
| 2026-11-01 | +53 / +45 | 0.749 / 1.316 | +65 / +23 | 0.958 / 0.639 |
| 2026-11-08 | +42 / +21 | 0.607 / 0.597 | +70 / +31 | 1.082 / 0.944 |
| 2026-11-15 | +60 / +36 | 0.920 / 1.011 | +56 / +25 | 0.870 / 0.701 |
| **2026-11-22** | **+59 / +35** | **0.894 / 0.962** | **+65 / +22** | **1.003 / 0.608** |
| **2026-11-29** | **+64 / +31** | **0.870 / 0.803** | **+48 / +26** | **0.667 / 0.696** |

Ten observations each. Under the shrunk-median rule adopted last run, `1 + 0.75 × (median − 1)`:
Saturday **0.930 (cases) / 0.965 (deaths)**, Sunday **0.985 / 0.910** — both Sunday factors now
below 1, where the 2026-11-24 run had them at 1.015 / 1.007. The death Sunday factor has been below
1 for **five consecutive weeks** (0.639, 0.944, 0.701, 0.608, 0.696): **weekend
death reporting is systematically thin**, which is carried as support for the death slow pathway in
§4.2 rather than as a change to any factor used here.

### 3.1c Four views of the trend (parameter `r`)

Both weeks are now complete, so no view uses an imputed day.

| view | cases | deaths |
|---|---|---|
| one week, complete (480 / 454, 250 / 239) | **1.057** | 1.046 |
| like-for-like Mon–Fri (368 / 330, 193 / 182) | **1.115** | 1.060 |
| two weeks Mon–Fri (368 / 326, 193 / 178), per week | **1.062** | 1.041 |
| four weeks on the previous four (1834 / 1929, 956 / 978), per week | **0.987** | 0.994 |

Case views span **0.987–1.115**, mean **1.056**. `r` moves **1.00 → 1.04**, i.e. **below** the mean
of the views, because the Mon–Fri jump is partly report-date **catch-up** of the congested week
rather than occurrence growth, and the longest view is flat to falling. The band widens to
0.90–1.20 because the views disagree more than usual. §4.5 shows the whole band is worth
**0.0066 (cases) / 0.0078 (deaths)** on the headline.

### 3.2 Day-of-week factors (increment ÷ that week's mean daily increment)

Two priors are computed, because the congested week to 2026-11-22 contaminates the one that includes
it:

| prior | Mon | Tue | Wed | Thu | Fri | Sat | Sun |
|---|---|---|---|---|---|---|---|
| cases, 7 weeks incl. wk to 11-22 | 0.993 | 1.017 | 1.100 | 0.936 | 0.863 | 1.047 | 1.045 |
| **cases, 6 weeks excl. wk to 11-22** | 0.974 | 0.906 | 1.111 | **0.981** | **0.907** | 1.069 | 1.052 |
| deaths, 7 weeks incl. wk to 11-22 | 1.025 | 1.040 | 1.020 | 0.974 | 0.891 | 1.139 | 0.911 |
| **deaths, 6 weeks excl. wk to 11-22** | 1.015 | 0.980 | 1.010 | **0.955** | **0.927** | 1.158 | 0.956 |

The **clean** prior (excluding the congested week) is the one quoted below; using the contaminated
one would flatter the cohort week's trailing edge.

### 3.3 Dispersion and the trailing edge — the right-truncation of the week to 11-22 is repaid

Like-for-like Mon–Fri sub-block, five single days on both sides:

| week ending | cases | CV | deaths | CV |
|---|---|---|---|---|
| 2026-09-27 | [40, 47, 70, 56, 43] | 0.212 | [27, 20, 20, 34, 19] | 0.240 |
| 2026-10-04 | [55, 53, 76, 76, 66] | 0.151 | [30, 28, 36, 24, 38] | 0.165 |
| 2026-10-18 | [78, 68, 65, 71, 67] | 0.065 | [29, 31, 37, 32, 26] | 0.117 |
| 2026-10-25 | [85, 67, 61, 51, 60] | 0.175 | [44, 41, 40, 30, 46] | 0.138 |
| 2026-11-01 | [81, 52, 81, 77, 63] | 0.162 | [41, 32, 32, 34, 32] | 0.102 |
| 2026-11-15 | [52, 72, 83, 57, 62] | 0.170 | [33, 46, 38, 34, 27] | 0.176 |
| 2026-11-22 | [72, 109, 67, 43, 39] | **0.380** | [37, 48, 37, 37, 23] | 0.218 |
| **2026-11-29** | **[69, 66, 68, 87, 78]** | **0.107** | **[35, 37, 39, 35, 47]** | **0.115** |

The cohort-week case CV is the **lowest** of the eight comparable blocks (it was the highest last
week), and the death CV is the second lowest.

**The trailing edge, against the clean day-of-week prior.** Cohort-week mean 68.57 cases/day,
35.71 deaths/day:

* **cases**: expected Thu+Fri = (0.981 + 0.907)/2 × 68.57 = **64.7/day**; observed (87 + 78)/2 =
  **82.5/day** → **+27.4 %** (on the contaminated prior, +33.8 %)
* **deaths**: expected Thu+Fri = (0.955 + 0.927)/2 × 35.71 = **33.6/day**; observed (35 + 47)/2 =
  **41.0/day** → **+22.0 %** (contaminated prior, +23.1 %)

The week before showed **−35.2 % / −14.6 %** on the same test. This is Johnson et al.'s
right-truncation illusion followed by its repayment: the late days of the week to 11-22 were
incomplete, and the mass arrived in the cohort week.

*The symmetric caveat:* Sat+Sun of the cohort week run **−21.9 % (cases) / −22.1 % (deaths)** below
the same expectation. Part of that is a genuine shift — the last three weekends have all been thin
(§3.1b) — and part is the *cohort week's own* trailing edge. Because the week-closing report is
observed rather than inferred, this does not bias the horizon-0 cut; it is carried in the `μ₁` band.

### 3.4 Lumpy-backfill detector (ratio ≥ 2.0× trailing 7-day median **and** excess ≥ 30)

| | 4-week window | 8-week window | cohort-week largest single day |
|---|---|---|---|
| cases | 0 / 1698 = **0.0 %** | 0 / 3441 = **0.0 %** | 2026-11-26 **+87** vs median 65.0 → ratio **1.338**, excess **+22** → **no flag** |
| deaths | 0 / 884 = **0.0 %** | 0 / 1752 = **0.0 %** | 2026-11-27 +47 vs median 35.0 → ratio 1.343, excess +12 → no flag |

Last flagged dump anywhere in the published series: **2026-07-22**, 130 days before the anchor. The
detector sees only what the pipeline **kept** — §3.7 documents one batch it is blind to by
construction, which is why `w_slow` is not allowed to fall to zero on a clean detector alone.

### 3.5 The congestion gauge — the episode has cleared

Mon–Fri gauge path: 3.354, 2.556, 3.107, 2.612, 3.277, 2.876, 2.975, 3.620, **5.650 → 3.176**.

Three like-for-like readings of the naive **Little's-law** waiting-time multiplier
(pool ratio ÷ throughput ratio), measured **against the pre-episode week ending 2026-11-15** —
the state that the 8.2 / 5.9 `μ₁` baseline describes:

| window | pool | confirmations | multiplier |
|---|---|---|---|
| Mon–Fri | 1180.2 → 1168.8 (**−1.0 %**) | 326 → 368 (**+12.9 %**) | **0.877** |
| Tue–Fri | 1312.5 → 1170.8 (−10.8 %) | 274 → 299 (+9.1 %) | **0.817** |
| full week | 1323.3 → 1180.0 (−10.8 %) | 442 → 480 (+8.6 %) | **0.821** |

Mean of the three = **0.838**. *(The week-on-week reading against the congested week itself would be
**0.562** — a violent whipsaw produced by using the anomaly as the base. §4.1 explains why the
cumulative reading against the pre-episode week is the right like-for-like question.)*

**What the gauge cannot settle.** (a) Part of the throughput rise is **mechanical catch-up** of the
congested week's deficit (the +27.4 % trailing edge of §3.3), not a faster steady state; catch-up
inflates the denominator and depresses the gauge. (b) The pool's **one-day fall of −963** on
2026-11-23 is the largest in the series and is unexplained by any confirmation or recovery spike
that day (+69 cases, +25 recoveries), so the pool **level** is not safely comparable across the
break — it may be mass de-isolation after negative results, or an administrative reset. (c) The pool
counts **suspects**; `national_suspected_cases_under_investigation`, the only in-repo gauge of
testing / case-finding volume, has had no value since **2026-08-05, now 116 days stale** (the github mirror for that column stops a day earlier, at 2026-08-04), so the
scale-up confounder remains **entirely unobservable**.

### 3.6 Death-attribution signals

* **(a) Mon–Fri death:case** 0.469, 0.479, 0.537, 0.444, 0.620, 0.483, 0.509, 0.546, 0.552,
  **0.524** — **retraces** from the top of its range into the middle of the observed 0.444–0.620
  span. Last four weeks mean 0.533, still above the first six weeks' 0.502.
* **(b) Cumulative apparent CFR** 0.4822, 0.4832, 0.4818, 0.4858, 0.4867, 0.4872, 0.4892, 0.4907,
  **0.4918**. Drift per day: +0.000143, −0.000200, +0.000571, +0.000129, +0.000071, +0.000286,
  +0.000214, **+0.000157** — still positive for a seventh consecutive reading, but **decelerating**
  for a second.
* **(c) Resolved-outcome CFR** deaths/(deaths+recovered): 0.6427 → 0.6399 → **0.6400** (+0.0001) —
  flat after a long improving run.
* **(d) Unresolved share** 1 − (deaths+recovered)/cases: 0.2388 → 0.2332 → **0.2315** (−0.00172) —
  still improving.
* **(e) Recoveries per day, Mon–Fri**: 23.6, 26.2, **21.0** — down on the week.
* **(f) Death dispersion** inside the cohort week: CV 0.218 → **0.115**.
* **(g) Sunday death factor** below 1 for a fifth consecutive week (§3.1b).

(a), (b) and (f) are counter-evidence against any *rise* in the death slow pathway; (g) and the
pending batch of §3.7 are why it is not cut. §4.2 holds it.

### 3.7 Cadence, parser, provenance, re-issues

* Mirror reaches **2026-11-29**, level with the anchor; **no cohort-week day is parser-only**.
* **Sitrep numbering is daily and unbroken**: N°190 = 2026-11-20 → **N°199 = 2026-11-29**, nine
  numbers for nine days, each matching its date offset exactly — **52 consecutive daily reports**
  since N°148 = 2026-10-09.
* **Eight consecutive Sundays confirmed published and ingested**, now including **2026-11-29**
  itself, and **eight consecutive Saturdays** (the 2026-11-21 gap of last week's write-up was a feed
  edge, not an absence; the row is present now). The horizon-0 question is **observed, not bet**.
* **The anchor report is a corrected re-issue, for a second consecutive week.**
  `insp_fallback.pdf_url` = `…/SitRep_N199_29-11-2026_corrige_VF.pdf` (last week:
  `…_N190_20-11-2026_corrige_VF-1.pdf`). INSP re-issues corrected daily reports, and that channel
  does **not** appear in `outdated_INSP_reports.csv` (still 5 entries, unchanged for an eighth week,
  last report_date 59 days before the anchor), so the repository's re-issue log understates revision
  activity.
* **github/parser conflicts**: 11 in all, **zero new since 2026-11-06** — a third clean week.
* **The 314-death harmonisation batch, thirty days on.** 2026-10-30 / N°169: parser **5372** −
  mirror **5058** = **314 deaths exactly**; the mirror value was retained. ECDC's dated update of
  3 November 2026 (carried from the 2026-11-17 run,
  <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-11-03>) states that,
  following data harmonisation, the 31 October situation report **added 314 deaths**, all from
  Ituri. **Has the published series absorbed it? No.** The largest single-day death increment
  anywhere after 2026-10-30 is still **48** (2026-11-17); this cohort week's largest is 47.
  **Thirty days on**, 314 deaths — **1.26 weeks of national death flow** (cohort week = 250) —
  remain pending and outside the series.

### 3.8 Revision triangle against the 2026-11-24 vintage

**36 cells and aggregates** documented in the 2026-11-24 write-up (its §3.1, §3.1b, §3.5) were
re-checked against the current file — six daily cumulative case pairs, six daily cumulative death
pairs, five recovery readings, five isolation readings, seven weekly case totals, seven weekly death
totals.

* **restatements: 0**
* **back-fills: 0** (2026-10-07, 2026-10-08 and 2026-11-02 all still absent; 2026-11-02 is now
  27 days old and is a permanent resolution loss)
* **new absences at the leading edge: 0**

**Eighth consecutive clean vintage step.** This is the single strongest argument *against* a large
`w_slow`, and it is why the case `w_slow` is cut this week and the death `w_slow` is not raised.

---

## 4. Model and parameters

Structure, per metric, over events that are **ever** reported:

> delay ~ (1 − w_slow) · Gamma(mean μ₁, CV c₁) + w_slow · Gamma(mean μ₂, CV c₂)

plus a report-availability grid (§4.3). Onset days within the week are weighted by the within-week
growth `r`. Every parameter is drawn — **400 000 Monte-Carlo draws, seed 20261201** — so the
published intervals are genuine delay uncertainty, not Poisson noise.

| | DRC cases | DRC deaths |
|---|---|---|
| μ₁ (median, 90 %) | **8.2 d (6.5–12.5)** ← 9.8 (6.4–14.6) | **5.9 d (4.7–9.0)** ← 7.1 (4.3–10.8) |
| c₁ | 0.65 *held* | 0.70 *held* |
| μ₂ (median, 90 %) | 24.0 d (15.0–36.0) *held* | 20.5 d (13.0–31.5) *held* |
| c₂ | 0.50 *held* | 0.55 *held* |
| **w_slow (mean, sd)** | **0.175 (0.094)** ← 0.185 (0.098) | **0.448 (0.142)** *held* |
| report availability | daily; horizon-0 cut day **6 with probability 1 (observed)**; lag U(0.5, 2.0) d | same |
| within-week growth r | **1.04 (0.90–1.20)** ← 1.00 (0.87–1.14) | same (shared) |
| **implied mean delay** | **10.96 d** (MC median 10.94, 90 % 7.80–15.73) ← 12.43 | **12.44 d** (MC median 12.27, 90 % 8.14–19.49) ← 13.10 |
| **denominator** | **eventually-reported cohort** (no `w_never` factor) | same |

### 4.1 μ₁ — one measured multiplier, applied to both metrics, floored

`MU1_MULT = max(FLOOR, 1 + LITTLE_WEIGHT × (LITTLE_RATIO − 1))` with
`LITTLE_RATIO = mean(0.877, 0.817, 0.821) = 0.838` (§3.5), `LITTLE_WEIGHT = 0.40` and
`FLOOR = 1.00`. The unfloored value is **0.935**; the floor binds, so **MU1_MULT = 1.000** and
μ₁ returns to its pre-episode baseline, **8.2 d** (cases) and **5.9 d** (deaths).

**Three decisions, each named in the code:**

1. **The reading is taken against the pre-episode week (2026-11-15), not week on week.** The
   2026-11-24 run measured week on week and got 1.491. Measuring week on week again would give
   **0.562**, because the base would be the anomaly itself — a 44 % swing in a parameter from one
   week to the next on one statistic. The baseline 8.2 / 5.9 describes the pipeline *as of the week
   ending 2026-11-15*, so the like-for-like question is "where is the pipeline now relative to
   **that** state?" — which is what the three windows in §3.5 answer.

2. **The weight is held at 0.40**, the same value used on the upward reading. Using a smaller weight
   downward than upward would be a ratchet that can only ever lengthen the delay.

3. **The multiplier is floored at 1.00** — the one genuinely new judgement call. Unfloored it would
   put μ₁ at 7.67 d (cases) / 5.52 d (deaths), i.e. **faster than the pipeline has ever been
   calibrated in this series**, with an implied mean case delay of ~10.3 d, below the published
   benchmark band (11.0 / 11.6 / 11.9 d; §1.2). The floor refuses that on one week's reading
   because of the three brakes in §3.5: **catch-up inflates the throughput denominator**, the
   **−963 one-day pool fall** makes the pool level incomparable across the break, and **nothing
   structural improved** (ECDC, 26 Nov: continuous review and harmonisation, gaps in epidemiological
   information, limited follow-up of contacts, outbreak likely larger than reported; testing volume
   unobservable at 116 days stale).

**The floor is priced, not hidden.** §4.5 shows floor-off is worth **−0.0089 (cases) / −0.0081
(deaths)** on the headline, and the published 90 % interval (0.854–0.962 for cases) comfortably spans
both. The lower tail of the μ₁ band carries the full unfloored reading: 8.2 × 0.838 = **6.87 d** sits
inside the published 6.5–12.5. The upper tail carries "the episode never really cleared":
8.2 × 1.491 = **12.2 d**, also inside.

**Why the band narrows relative to last week** (6.4–14.6 → 6.5–12.5 for cases; 4.3–10.8 → 4.7–9.0 for
deaths): the cohort week is observed **7/7** with the week-closing report in hand, the dispersion is
the lowest of eight blocks, and there is no imputed day anywhere. Last week's extra width was bought
by two unobserved days and an erratic gauge; neither applies now.

### 4.2 w_slow

**Cases 0.185 → 0.175 (−0.010), sd 0.098 → 0.094.**

*For the cut:* the 2026-11-24 rise of +0.013 was made on a dispersion spike (CV 0.380, highest of
eight blocks); the CV is now **0.107, the lowest of eight**. The dump detector is **0.0 %** at both
4 and 8 weeks on both metrics, and the cohort week's largest single day (+87, Thu 2026-11-26) has
ratio 1.338 / excess +22, well under the 2.0 / 30 flag. **Third** consecutive week with zero new
parser conflicts; **eighth** consecutive clean vintage step (36 cells, 0 restatements); ECDC's
26 November figures match the repository exactly at 2026-11-24.

*Against going all the way back to 0.172:* the anchor sitrep is a **`corrigé` re-issue for a second
consecutive week** (N°190, then N°199), and that channel is invisible to
`outdated_INSP_reports.csv` (unchanged for eight weeks); and the **−963 one-day pool fall** shows the
pipeline moves large blocks that the published cumulative series never exposes — which is exactly
what `w_slow` is for. The sd falls only to 0.094 for the same reason.

**Deaths: held at 0.448, sd held at 0.142 — a second consecutive hold.**

*Confirming:* the 314-death Ituri batch is **still unabsorbed at 30 days** (§3.7) — 1.26 weeks of
national death flow pending outside the series; the **Sunday death factor is below 1 for a fifth
consecutive week** (§3.1b), so death attribution leans on later report days; the structural floor is
unchanged — ECDC's 26 November update puts contact follow-up at **85.1 %** against a 95 % threshold
with "gaps in epidemiological information and limited follow-up of contacts", Africa CDC (15 Nov)
notes most new cases arise outside known contact lists and many deaths occur in the community, and
WHO DON622 put most recent deaths in communities (63.7 %). Community deaths are confirmed post-mortem
and attributed back retrospectively, so deaths keep a heavier slow pathway than case confirmation in
any week.

*Against any rise (why the mean does not move up):* Mon–Fri d:c **retraces** 0.552 → **0.524**, back
into the middle of its 0.444–0.620 range; the cumulative-CFR drift **decelerates** for a second
reading (+0.000286 → +0.000214 → **+0.000157**/day); death dispersion falls 0.218 → **0.115**; the
unresolved share keeps improving (0.2332 → 0.2315).

*Why not a cut either:* every one of those four counter-signals bears on the **routine** channel — and
the routine channel is already cut hard this week, from μ₁ 7.1 to 5.9. Nothing bears on the **weight**
of the retrospective pathway, whose one hard, quantified piece of evidence (314 deaths pending) is
unchanged. The sd is held because the two readings of that batch remain inseparable on the permitted
evidence — a one-off whole-outbreak Ituri cleaning exercise (little bearing on *this* week's cohort)
versus a recurring pathway (full bearing) — and thirty days of non-absorption still does not separate
them.

**μ₂ and both c's are held for a third run.** This week's evidence bears on the *length* of the
routine pathway and on nothing about the length of the retrospective one, which stays unmeasurable
on the permitted evidence.

### 4.3 Report availability and the horizon-0 cut

Day 0 = Mon 2026-11-23. The report closing week +k has data cut `6 + 7k − L` with `L ~ U(0.5, 2.0)`
days, so for k ≥ 1 the cuts are ≈11.75, 18.75, 25.75, 32.75.

For **k = 0 the closing report is observed**: `anchor_date` = `current_week_ending` = 2026-11-29, the
series carries that row at 12366 / 6082, the metadata names **sitrep N°199 dated 2026-11-29**, and
the mirror reaches 2026-11-29 on all four live columns. **`P_CUT = {6: 1.0}`** — no bet. The last
five runs bet on this at P = 0.93, 0.96, 0.97, 0.975, 0.965 and all five resolved correctly; this
week the question is simply answered by the data.

The publication lag `L ~ U(0.5, 2.0)` is **held**: it is INSP's *internal* data cut inside the
report, which the feed cannot show whatever its staleness. §4.5 prices a counterfactual day-5 cut at
**+0.034 / +0.039** on the headline — a large number, which is exactly why having the report observed
matters.

### 4.4 Resulting weekly PMF and the mapping to the published quantities

q_j = P(an occurrence-week event is *first* reported in report-week j), at central parameters,
**over events that are ever reported**:

| j (weeks after the occurrence week) | 0 | +1 | +2 | +3 | +4 | +5 | +6 | +7 |
|---|---|---|---|---|---|---|---|---|
| DRC **cases** q_j | **0.078** | 0.434 | 0.278 | 0.109 | 0.050 | 0.026 | 0.013 | 0.007 |
| *(2026-11-24 params, same denominator)* | *0.057* | *0.370* | *0.302* | *0.144* | *0.066* | *0.032* | | |
| DRC **deaths** q_j | **0.098** | 0.386 | 0.224 | 0.129 | 0.079 | 0.044 | 0.022 | 0.010 |
| *(2026-11-24 params, same denominator)* | *0.076* | *0.360* | *0.253* | *0.144* | *0.082* | *0.044* | | |

Both q₀ and both q₁ rise and both tails thin — the shape a faster pipeline produces: the same mass,
delivered sooner.

**Mapping.** With C_k = the cumulative fraction of the week's **eventually-reported** events reported
by the end of week +k:

* `unreported_this_week` (horizon 0) = **1 − C₀**
* `late_report_fraction` (+k) = **C_k − C_{k−1}**
* `still_unreported_fraction` (+k) = **1 − C_k**

These identities hold **exactly on every one of the 400 000 sample paths** (the code cumulates C
pathwise with `np.maximum.accumulate`; the self-check re-derives the model independently on a fresh
seed and measures the maximum pathwise error at **< 1 × 10⁻⁹** on both metrics and both identities).
The published columns are the **marginal quantiles** of each quantity across those paths. Because
C_k is non-decreasing in k pathwise, the marginal quantiles inherit both required properties at
*every* level — verified on all 19 quantile columns (§11).

Monte-Carlo C_k medians:

| | C₀ | C₁ | C₂ | C₃ | C₄ |
|---|---|---|---|---|---|
| DRC cases | 0.077 | 0.511 | 0.792 | 0.904 | 0.954 |
| DRC deaths | 0.095 | 0.487 | 0.719 | 0.847 | 0.921 |

*Sanity.* Central-parameter q₀ = 0.078 (cases) against a realised median C₀ of 0.077; deaths 0.098
against 0.095.

**Why the medians satisfy the identities only approximately.** median(1 − C₀) and median(1 − C₄) are
exact, but the median of a sum of increments is not the sum of their medians. Cases:
median(C₄) − median(C₀) = 0.954 − 0.077 = **0.877** against the four published `late_report_fraction`
medians summing to 0.433 + 0.277 + 0.108 + 0.047 = **0.865** — a gap of **0.012**. Deaths:
0.921 − 0.095 = 0.826 against 0.389 + 0.223 + 0.121 + 0.071 = 0.804, a gap of **0.022**. Worst
per-horizon gaps: **0.013 (cases) / 0.022 (deaths)**, against the self-check tolerance of 0.025.

### 4.5 Sensitivity of the headline

All variants share one RNG stream, so their absolute level sits a little off the published medians;
**the differences are the meaningful part.**

| variant | cases | deaths |
|---|---|---|
| r = 0.90 | 0.9194 | 0.9005 |
| **r = 1.04 (published)** | **0.9227** | **0.9045** |
| r = 1.20 | 0.9260 | 0.9083 |
| **cut = day 6 (published — observed)** | **0.9227** | **0.9045** |
| cut = day 5 (counterfactual) | 0.9570 | 0.9430 |
| last run's 0.965 / 0.035 cut mixture | 0.9239 | 0.9058 |

The whole `r` band is worth **0.0066 / 0.0078**; having the horizon-0 report observed rather than
guessed removes a **0.034 / 0.039** exposure (day 6 vs day 5) and a **0.0012 / 0.0013** exposure
relative to last run's mixture.

**The week's main judgement call, priced** (`mu1_med = MU1_BASE × max(floor, 1 + w(0.838 − 1))`):

| weight / floor | multiplier | μ₁ cases / deaths | cases `unrep` / `still₊₄` | deaths `unrep` / `still₊₄` |
|---|---|---|---|---|
| w = 0.00, floor 1.00 (no move) | 1.000 | 8.20 / 5.90 | 0.9228 / 0.0464 | 0.9044 / 0.0789 |
| **w = 0.40, floor 1.00 (published)** | **1.000** | **8.20 / 5.90** | **0.9228 / 0.0464** | **0.9044 / 0.0789** |
| w = 0.40, **floor off** | 0.935 | 7.67 / 5.52 | 0.9139 / 0.0442 | 0.8963 / 0.0786 |
| w = 0.70, floor off | 0.887 | 7.27 / 5.23 | 0.9062 / 0.0429 | 0.8895 / 0.0784 |
| w = 1.00, floor off (full Little's law) | 0.838 | 6.87 / 4.95 | 0.8976 / 0.0419 | 0.8822 / 0.0783 |
| last week's multiplier held ("episode never cleared") | 1.196 | 9.81 / 7.06 | 0.9430 / 0.0564 | 0.9240 / 0.0806 |

The honest range of this call spans **0.898–0.943** on the case headline. The published 90 %
interval is **0.854–0.962**, which contains all of it.

### 4.6 Attribution of the week-on-week move

Common RNG stream (seed + 13), everything on **this** run's denominator and code:

| variant | cases | deaths |
|---|---|---|
| published (this run) | 0.9228 | 0.9047 |
| μ₁ held at 2026-11-24 | 0.9431 (**+0.0203**) | 0.9253 (**+0.0206**) |
| w_slow held at 2026-11-24 | 0.9238 (+0.0009) | 0.9046 (−0.0000) |
| 2026-11-24 params entirely | 0.9437 (+0.0209) | 0.9252 (+0.0206) |
| 2026-11-24 params + its r + its cut | 0.9440 (+0.0212) | 0.9254 (+0.0208) |

**Essentially the whole move is μ₁**, i.e. the clearing of the congestion episode (§3.5 and §3.3).
Full like-for-like week on week:

| | 2026-11-24 (re-run here) | **2026-12-01** | move |
|---|---|---|---|
| cases `unreported_this_week` | 0.944 | **0.923** | −0.021 |
| cases `still_unreported_+4` | 0.061 | **0.046** | −0.015 |
| cases late +1 / +2 / +3 / +4 | 0.369 / 0.295 / 0.142 / 0.064 | **0.433 / 0.277 / 0.108 / 0.047** | mass moves from +2…+4 forward into +1 |
| deaths `unreported_this_week` | 0.925 | **0.905** | −0.021 |
| deaths `still_unreported_+4` | 0.082 | **0.079** | −0.004 |
| deaths late +1 / +2 / +3 / +4 | 0.358 / 0.248 / 0.138 / 0.078 | **0.389 / 0.223 / 0.121 / 0.071** | same shift, smaller |

That the 2026-11-24 line reproduces at **0.9440 / 0.9254** against its published 0.944 / 0.925 is a
regression check that this week's code is the same machine.

---

## 5. Reconciliation with the pre-2026-11-24 (legacy) basis

The published fractions are shares of the **eventually-reported** cohort. Runs before 2026-11-24
published shares of **all true** events. The two bases are related exactly by, for each sample path,

> C_k^legacy = (1 − w_never) · C_k^here

so `legacy still₊₄ = w_never + (1 − w_never) · still₊₄^here` and
`legacy late₊ₖ = (1 − w_never) · late₊ₖ^here`. With the sibling task's imported medians
(`w_never` = 0.447 cases / 0.289 deaths):

| | published here | **this run on the legacy basis** |
|---|---|---|
| cases `unreported_this_week` | **0.923** | 0.957 |
| cases `still_unreported_+4` | **0.046** | 0.473 |
| cases late +1 / +2 / +3 / +4 | **0.433 / 0.277 / 0.108 / 0.047** | 0.239 / 0.153 / 0.060 / 0.026 |
| deaths `unreported_this_week` | **0.905** | 0.932 |
| deaths `still_unreported_+4` | **0.079** | 0.345 |
| deaths late +1 / +2 / +3 / +4 | **0.389 / 0.223 / 0.121 / 0.071** | 0.276 / 0.158 / 0.086 / 0.051 |

The self-check asserts the denominator mechanically: `still₊₄` must be below 0.6 × the imported
`w_never`, or the factor is still present (§11, check H). `w_never` enters **no** published value —
it is read only for this table and for one context line in §7. That was observed directly during
this run: the sibling's 2026-12-01 file appeared between two executions (replacing the 2026-11-24
file, medians 0.448 / 0.287 → 0.447 / 0.289) and **the published CSV's md5 stayed
`84444b48c21d15527643873d495d33e6`**.

---

## 6. The published numbers

Headline, as fractions of the cohort that will eventually be reported:

| metric | `unreported_this_week` | 50 % | 90 % |
|---|---|---|---|
| **cases** | **0.923** | 0.898–0.942 | **0.854–0.962** |
| **deaths** | **0.905** | 0.875–0.928 | **0.825–0.954** |

| metric | late +1 | late +2 | late +3 | late +4 | still +1 | still +2 | still +3 | still +4 |
|---|---|---|---|---|---|---|---|---|
| cases | 0.433 | 0.277 | 0.108 | 0.047 | 0.489 | 0.208 | 0.096 | **0.046** |
| deaths | 0.389 | 0.223 | 0.121 | 0.071 | 0.513 | 0.281 | 0.153 | **0.079** |

**Backfill speed.** Of the mass recoverable within four weeks, **82 %** (cases) and **76 %** (deaths)
arrives in the first two weeks — faster than last week's 76 % / 74 %. By the end of week +2 the
cohort is **79 %** (cases) / **72 %** (deaths) complete; by +4, **95 %** / **92 %**.

**Why deaths differ from cases.** Deaths have the *shorter* front end (μ₁ 5.9 d vs 8.2 d), because a
death in a treatment centre is confirmed through an already-known case, so `unreported_this_week` is
**lower** for deaths. But they carry a far heavier slow pathway (`w_slow` 0.448 vs 0.175), because
community deaths are confirmed post-mortem and attributed back retrospectively — so the very-late
share is **higher** for deaths (0.079 vs 0.046) and the +3/+4 late fractions are higher too. The
314-death Ituri batch (§3.7) is that pathway, documented, quantified and still pending at 30 days.

---

## 7. Implied counts (context only — the CSV carries fractions)

The report-date flow in week W is Σ_k N(W−k) · q_k, which under a geometric occurrence trajectory
with weekly factor r is N(W) · M with **M = Σ_k q_k r^(−k)** = **0.928** (cases) / **0.919**
(deaths) at r = 1.04. No `w_never` is needed, because both sides are on the eventually-reported
basis. **No imputation enters this table: the cohort week is observed 7/7.**

| | cases | deaths |
|---|---|---|
| observed report-date flow, full 7 days | **480** | **250** |
| ÷ M | **N ≈ 517** | **N ≈ 272** |
| reported on time (≤ 2026-11-29) | ≈ **40** | ≈ **26** |
| arriving late in +1 / +2 / +3 / +4 | ≈ **224 / 143 / 56 / 24** (total ≈ 447) | ≈ **106 / 60 / 33 / 19** (total ≈ 219) |
| still missing after +4 (very late) | ≈ **24** | ≈ **21** |

*Context, not published:* dividing by (1 − `w_never`) from the sibling task would put the **true**
cohort at ≈935 cases / ≈382 deaths. That inflation is the other task's quantity and appears nowhere
in this CSV.

Implied cohort CFR on the eventually-reported basis: 272 / 517 = **0.526**, close to the report-date
full-week d:c of 0.521 (§3.6(a)) — as it must be, since both metrics share `r` and have nearly equal
M. It is not an epidemiological CFR estimate.

---

## 8. What this is not

This is the **recoverable** delay among events that *will* be reported. It is a different quantity
from the **permanent undercount** (events never captured at all), which is the separate
`forecasts/underreporting/` deliverable, produced concurrently by an estimator this run does not see
the workings of. §5 is the bridge between the two. It is also not a count forecast: §7 is arithmetic
on the published fractions, not a prediction of next week's cumulative totals.

---

## 9. Scoring the 2026-11-24 forecast against what has since arrived

The data series now reaches 2026-11-29, so the previous cohort week (2026-11-16 → 2026-11-22) is
complete and the following report week is fully observed.

| what it said | what happened | what changed here |
|---|---|---|
| **Completion** of the week to 2026-11-22 from 5 observed days: **461.5 cases / 254.4 deaths** | complete at **454 / 239** — **+1.7 % / +6.4 %** | the switch from the shrunk **mean** to the shrunk **median** (made last run) **worked for cases**: the error fell from +3.5 % to +1.7 %. Deaths overshot for a fourth run (+10.3 %, +1.7 %, +5.2 %, **+6.4 %**) — the cause is isolated below |
| **Weekend factors** Sat 0.981 / 0.984, Sun 1.015 / 1.007 | realised Sat **0.894 / 0.962**, Sun **1.003 / 0.608** | the Saturday and the *case* Sunday calls were good (−8.9 %, −2.2 %, −1.2 %); the **death Sunday** call missed by **+65.6 %**. That is now a **four-week run** of sub-1 death Sunday factors, so the rule's median is refreshed to **0.880 → shrunk 0.910** (from 1.007) and the persistent weekend thinness of death reporting is carried as support for the death slow pathway (§4.2). Not used this week (7/7 observed) |
| **Horizon-0 bet** P(a report dated 2026-11-22 exists) = **0.965** | the series carries 2026-11-22 at 11886 / 5832 → **CORRECT, fifth in a row** (0.93, 0.96, 0.97, 0.975, 0.965) | the bet is **retired this week** — the week-closing report is observed, so `P_CUT` is degenerate (§4.3) |
| **μ₁ raised ×1.196** (weight 0.40 of a 1.491 Little's-law reading) on the pool congestion | the pool **collapsed** inside the next week (Mon–Fri 1864.6 → 1168.8), confirmations **rose** 330 → 368, dispersion fell 0.380 → 0.107, and the trailing edge flipped from **−35.2 %** to **+27.4 %** | **the rise was an episode, not a level shift.** μ₁ is returned to baseline, **9.8 → 8.2 / 7.1 → 5.9**, by the same rule at the same weight measured against the pre-episode week (§4.1) |
| **Case `w_slow` raised +0.013 to 0.185** on the dispersion spike | the dispersion spike is gone — CV 0.107, the lowest of eight blocks; detector 0.0 %; third clean conflict week; eighth clean vintage step | **−0.010 to 0.175**, sd 0.098 → 0.094 — most of the rise unwinds, but not all: the anchor is a `corrigé` for a second week and the −963 pool fall shows invisible block movements |
| **Death `w_slow` held at 0.448** on the 314-death batch | the batch is **still unabsorbed at 30 days**; but Mon–Fri d:c retraced 0.552 → 0.524 and the CFR drift decelerated again | **held again** — the counter-evidence is about the routine channel (already cut via μ₁), not the retrospective pathway's weight |
| **Its implied eventually-reported cohort** N ≈ 464 cases / 256 deaths for the week to 11-22, implying a report-date flow of ≈461.5 / 254.4 in the following week at r = 1.00 | realised **480 / 250** | cases **−3.8 %** (the model under-predicted, consistent with r having been set too low at 1.00), deaths **+1.7 %**. `r` raised to **1.04** |
| **"The whole move is μ₁"** (its §4.6) | this week's attribution says the same thing in reverse (§4.6) | the gauge is the dominant lever in both directions, which is exactly why its weight is symmetric and its floor is explicit |
| **Its uncertainty #3**: "part of the trailing-edge shortfall is the feed's own right-truncation rather than the confirmation channel's" | **vindicated**: Thu/Fri of the week to 11-22 were observed at the feed edge and the following week repaid them with interest | this is the strongest argument for the floor of §4.1 — gauge movements measured at the feed edge are partly artefact in **both** directions |

**What the data still cannot score.** The published quantities are defined on *occurrence* dates;
the series carries only *report* dates, so the 2026-11-24 cohort's actual fill-in profile by week of
onset is **not observable here** and never will be from this feed. What can be scored — and is,
above — are the report-date aggregates the forecast implied, the weekend-completion call, the
horizon-0 availability bet, and the direction of the gauge.

---

## 10. Main uncertainties, and what the permitted evidence cannot settle

1. **Was the congestion episode real, and is it really over?** The gauge drives essentially the whole
   week-on-week move in both directions (§4.6). It cannot distinguish *a slower/faster confirmation
   pipeline* from *a wider/narrower alert net*, and the **−963 one-day pool fall** on 2026-11-23 is
   unexplained by anything else in the series. `national_suspected_cases_under_investigation` — the
   only in-repo gauge of testing / case-finding volume — has been frozen since **2026-08-05, 116
   days**, so **the testing / case-finding scale-up confounder is unobservable**. §4.5 shows the
   honest range of this call spans 0.898–0.943 on the case headline.
2. **One week of reversal after two weeks of build.** The floor of §4.1 is a deliberate refusal to
   take a one-week reading to its conclusion. If the pool stays at ~1180 and throughput stays at
   ~480/week for another week, the floor should be reconsidered downward; if the pool climbs again,
   the episode was a level shift after all.
3. **No reporting triangle exists.** The repository carries cumulative totals by *report* date, not a
   reference-date × report-date triangle. The delay distribution is **imposed from literature and
   in-repo congestion/lumpiness calibration**, not estimated by chain-ladder. Every μ and CV is an
   assumption disciplined by evidence, not a fit.
4. **The 314-death batch is unresolved in kind.** Whether it was a one-off whole-outbreak Ituri
   cleaning exercise (little bearing on this cohort) or a recurring pathway (full bearing) cannot be
   settled on the permitted evidence. It is carried in the death `w_slow` **sd** (0.142), not the
   mean.
5. **Revision activity is partly invisible.** `outdated_INSP_reports.csv` has not moved in eight
   weeks, yet the anchor report's own PDF is a `corrigé` for the second week running. The
   repository's re-issue log understates corrections, and the dump detector sees only what the
   pipeline kept.
6. **Thin corroboration of the cohort week.** ECDC's latest dated update (26 November, data to
   24 November) matches the repository exactly at 2026-11-24, but that is **cohort day 2**; days 3–7
   have no independent confirmation at this cutoff.
7. **Onset-date vs report-date.** The series reports only report dates; no onset or date-of-death
   distribution is published, so the occurrence-to-report delay is never directly observed here. `r`
   is the only correction for within-week occurrence trend, and it is case-led — and this week the
   four views of `r` disagree more than usual (0.987–1.115).
8. **Security and access**, which the 2018–19 literature identifies as a first-order driver of
   reporting delay, are not quantified in any in-repo file; only qualitative statements (Africa CDC,
   15 November: "not under control", surveillance and contact tracing in Ituri constrained by
   insecurity and restricted access; ECDC, 26 November: "limited follow-up of contacts") are
   available.

---

## 11. Self-check

`reasoning/code/late_reporting_selfcheck_2026-12-01.py` — **1369 checks, 0 failures**:

* **A** header matches the contract byte for byte; **18** data rows; DRC only; 9 rows per metric;
  one `unreported_this_week` and four each of the other two quantities per metric.
* **B** `forecast_date`, `anchor_date` and `current_week_ending` re-derived independently from
  `data/processed/DRC_numerical_data_daily.csv` and the calendar: 2026-12-01 / 2026-11-29 /
  2026-11-29, with anchor values 12366 / 6082.
* **C** horizon labels `0`, `+1`…`+4`, `horizon_week_ending = current_week_ending + 7k`, and a
  literal match against the runtime contract's 2026-12-06 / 12-13 / 12-20 / 12-27.
* **D** every value is a 3-decimal fraction in [0, 1].
* **E** `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on every row.
* **F** `still_unreported` non-increasing in k **and** ≤ `unreported_this_week` at **all 19**
  quantile levels, both metrics.
* **G** the model is **re-implemented independently** inside the self-check on a fresh seed
  (120 000 draws) from the parameters in `_late_params_2026-12-01.json`; the three identities hold
  exactly on those paths (max error < 1 × 10⁻⁹), the replicated medians reproduce every published
  median, and the medians satisfy the identities within tolerance 0.025 (worst gaps 0.013 cases /
  0.022 deaths). It also asserts `P_CUT = {6: 1.0}` and that the cohort week is 7/7.
* **H** the denominator is the eventually-reported cohort: `still₊₄` (0.046 / 0.079) is far below the
  imported permanent undercount (0.447 / 0.289), so the `(1 − w_never)` factor is demonstrably
  absent.
* **I** the anchor values, the cohort-week report-date flow (480 / 250) and its 7/7 day count all
  match the repository series.

Every current-outbreak figure in this file traces to a file under `data/processed/` or
`forecasts/`; every web input carries a URL and a retrieval date in §1.3; and every CSV value is
produced by `reasoning/code/late_reporting_nowcast_2026-12-01.py` from the named parameters, not
typed in.
