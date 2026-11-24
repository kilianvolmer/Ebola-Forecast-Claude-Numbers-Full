# Reporting-delay / backfill nowcast — 2026 Bundibugyo EVD outbreak (DRC)

**forecast_date:** 2026-11-24
**information cutoff:** 2026-11-24T01:00Z
**current_week_ending:** 2026-11-22 (the latest Sunday on or before forecast_date; cohort week Mon 2026-11-16 → Sun 2026-11-22)
**anchor_date:** 2026-11-20 — cumulative confirmed **11762 cases / 5775 deaths** (INSP sitrep N°190)
**Output CSV:** `forecasts/future_underreporting/2026-11-24_full.csv` — **18 rows, DRC only** (md5 `430234111fc4ac29c31226bdc1118420`)
**Code:** `reasoning/code/late_reporting_evidence_2026-11-24.py` (measures only) · `reasoning/code/late_reporting_nowcast_2026-11-24.py` (produces every CSV value) · `reasoning/code/late_reporting_selfcheck_2026-11-24.py` (1090 checks, 0 failures). Machine-readable outputs: `reasoning/code/_late_evidence_2026-11-24.json`, `reasoning/code/_late_params_2026-11-24.json`. Interpreter `/usr/bin/python3.13` (numpy 2.5.3, scipy 1.18.1).
**Prior run:** `forecasts/future_underreporting/2026-11-17_full.csv` / `reasoning/2026-11-17_future-underreporting-full.md` — scored in §9, used as a prior, not copied. No `prior_forecasts/` mount was provided, so the in-repo prior round was read directly.

> **What this is.** A nowcast of *recoverable* reporting delay for the **most recent reporting
> week's occurrence cohort**: of the cases (by symptom-onset date) and deaths (by date of death)
> occurring in **2026-11-16 → 2026-11-22** *that will eventually be reported as confirmed*, what
> fraction was **not** reported by the end of that week, and how that missing mass arrives as
> **late reports** over the four following weeks. It is **not** a four-week count forecast, and it
> **excludes** never-reported cases and deaths — those are the separate underreporting task.

---

## Headline — two changes, one of them structural

**1. The denominator is corrected.** The task defines the cohort as the events *that will
eventually be reported as confirmed*, and defines `still_unreported_+4` as "the share arriving
after four weeks (**very late reports, not never-reported ones**)". The 2026-11-17 run — and the
runs before it — multiplied every published fraction by `(1 − w_never)`, the permanent-undercount
estimate imported from the sibling task, so its numbers were shares of **all true events**. On that
basis its `still_+4` of **0.471** (cases) was ≈93 % permanent undercount and only ≈0.032 genuine
very-late reporting, i.e. it was mostly the *other* task's quantity. **This run drops the
`(1 − w_never)` factor from every published value.** §5 reconciles the two bases exactly, so the
18-run series remains comparable; the CSV md5 is unchanged when `w_never` changes, which is the
mechanical proof that it enters nothing published.

**2. The congestion signal is confirmed and is larger.** Last week's first numerator-led move in
the congestion gauge was taken at about one-eighth weight because *every direct measure of the
confirmation channel improved at the same time*. This week the gauge moves again, further, and the
confirmation channel's own measures move **with** it:

| like-for-like Mon–Fri | wk to 2026-11-15 | **cohort wk to 2026-11-22** | |
|---|---|---|---|
| suspected-in-isolation pool (mean) | 1180.2 | **1864.6** | **+58.0 %** |
| confirmations | 326 | **330** | +1.2 % |
| congestion gauge (pool ÷ confirmations) | 3.620 | **5.650** | **+56.1 %** |
| Mon–Fri case dispersion (CV of 5 single days) | 0.190 | **0.425** | highest of 7 blocks |
| Thu+Fri cases per day vs the day-of-week expectation | 59.5 vs 69.0 | **41.0 vs 63.3** | **−35.2 %** |

The pool set a new series maximum again (**2079** on 2026-11-19, against 1681), **+81 % in two
weeks**, on confirmations that are flat Mon–Fri and *falling* Tue–Fri (274 → 258, −5.8 %). `μ₁`
therefore moves at **0.40** of the Little's-law reading rather than last week's ≈1/8 (§4.1).

**3. The feed itself slipped a day.** `anchor_date` is **2026-11-20, a Friday** — only the second
Friday anchor of the series (the first since 2026-10-06) — ending a run of **seven consecutive
ingested Saturdays**. Only **5 of 7** cohort days are observed, the completion now needs **two**
imputed days, and the anchor sitrep's PDF is itself a **`corrigé`** (corrected re-issue).

Net, on the like-for-like denominator: **cases 0.922 → 0.944**, **deaths 0.905 → 0.925**.

---

## 1. Sources

### 1.1 Current-outbreak data — repository only

Every current-outbreak figure in this file traces to a file under `data/processed/` or
`forecasts/`. No current-outbreak count was taken from the web; the ECDC figures in §1.3 are
**corroborations** of the in-repo series, never inputs.

| File | What is used |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC daily cumulative confirmed cases / deaths / recovered / suspected-in-isolation, **2026-05-14 → 2026-11-20 (182 rows**, 6 more than the 2026-11-17 run). The cohort week is bounded on the left by **2026-11-15 (cases 11432, deaths 5593)** and runs to **2026-11-20 = 11762 / 5775**, i.e. **5 of 7 days of flow**. All five Mon–Fri days have rows, so both metrics resolve into **5 single-day increments and no merged blocks**. 2026-11-02 is **still absent**, as are confirmed values at 2026-10-07 / 10-08 |
| `data/processed/DRC_numerical_data_daily_metadata.json` | `github` block: the mirror reaches **2026-11-20** on all four live columns — level with the anchor, so **no cohort-week day is parser-only**. `insp_fallback`: the direct scrape of **N°190 = 2026-11-20**, `https://insp.cd/sitrep-n190-mve-bdbv-20-11-2026/`, pdf `…/SitRep_N190_20-11-2026_corrige_VF-1.pdf` — **the anchor report is a corrected re-issue** — which returned no values. `insp_gap_fallbacks`: 22 entries, **no new entry**. `github_parser_conflicts`: **11 entries, zero new since 2026-11-06** (second clean week); the **2026-10-30 / N°169** entry is re-examined in §3.7. `national_cumulative_suspected_cases` / `…_under_investigation` still stop at **2026-08-04** |
| `data/processed/outdated_INSP_reports.csv` | Log of superseded INSP sitreps. **Still 5 entries — no new one, for a seventh consecutive week.** Most recent remains report_date 2026-10-01, N°140, `moved_at 2026-10-05`, i.e. **46 days** before the anchor |
| `forecasts/underreporting/2026-11-24_full.csv` | The sibling permanent-undercount estimator's 2026-11-24 output. **Used only for the legacy-basis reconciliation (§5) and one context line in the implied counts (§7); it enters no published value.** Same anchor (2026-11-20), so no staleness widening. DRC `underreporting_rate` medians **0.448** (cases), **0.287** (deaths). md5 `6188b9ab0f27800c06051a0bf8b87388` |
| `forecasts/future_underreporting/2026-11-17_full.csv`, `reasoning/2026-11-17_future-underreporting-full.md` | The prior round. Its documented cells and aggregates are the earlier **vintage** for the revision check (§3.8); its step prediction, horizon-0 bet, Sunday-factor rule, `μ₁` move, death `w_slow` move and standing uncertainties are scored in §9 |

Uganda is out of scope: the deliverable is **DRC only**.

**Data quality.** Across all 182 rows: **0 monotonicity violations** on cumulative cases, deaths
and recoveries; **0 ordering violations**. Publication coverage over 2026-10-19 → 2026-11-20 is
**32 of 33** calendar days on both metrics — the single gap is 2026-11-02. Feed staleness at
forecast_date is **4 days** (3 days in each of the last four runs).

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
  recent data". That is exactly the reading risk of the cohort week's Thu/Fri collapse (§3.3).
* **Charniga K, Park SW, Akhmetzhanov AR, et al. (2024).** *Best practices for estimating and
  reporting epidemiological delay distributions.* arXiv:2405.08841 — the reason the within-week
  growth `r` is carried explicitly.
* **Beesley LJ, Osthus D, Del Valle SY (2022).** *Addressing delayed case reporting in infectious
  disease forecast modeling.* **PLoS Comput Biol** 18:e1010115 — its counsel against chasing short
  runs of movement in an indirectly identified parameter is why the Little's-law weight is **0.40,
  not 1.0**, and why the band's upper tail carries the full reading instead (§4.1).

**Magnitude benchmarks for a mature DRC EVD response** (carried, unchanged):

| Source | Verbatim estimate |
|---|---|
| Akhmetzhanov et al. (2019), **Epidemics** 27:123–131 | "The mean reporting delay was estimated at **11.6 days (95 % CI 11.3, 11.9)**" |
| Tariq et al. (2019), **Epidemics** 26:128–133 | mean delay fell to **3.3 weeks (95 % CI 2.7–4.2)** by Sept 2018; attacks on health workers "hindered epidemiological surveillance activities, leading to substantial reporting delays" |
| Mizumoto et al. (2019), **Euro Surveill** 24(42):1900588 | **11.02 d (CI 10.28–11.8)**, September 2019 |

Those three agree at **11.0 / 11.6 / 11.9 d**. All derive from **weekly** WHO sitreps and so carry
aggregation lag that INSP's **daily** publication does not. This run: **12.43 d (cases) / 13.10 d
(deaths)** at central parameters (Monte-Carlo medians 12.54 / 13.09), against 10.92 / 12.44 last
run. **Both now sit above the benchmark band.** That is the deliberate consequence of the
congestion evidence in §3.5: the benchmarks describe a *mature, functioning* response, and the
pending-suspect pool has doubled in two weeks against flat confirmations.

### 1.3 Public qualitative context on this outbreak (web) — no figures taken as inputs

* **ECDC, dated update 19 November 2026** —
  <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-11-19> (retrieved
  2026-11-24). DRC **11 504 confirmed cases / 5 630 deaths, data up to 16 November**. This
  **matches the repository exactly** at 2026-11-16 (11504 / 5630). It is the **only cohort-week day
  with any external corroboration at this cutoff.** The update repeats that "Data reported by DRC on
  confirmed cases and deaths are **under continuous review and harmonisation**", notes "**gaps in
  epidemiological information and limited follow-up of contacts**", concludes the outbreak is
  **likely larger than reported**, and puts contact follow-up at **81.6 %** of identified contacts
  across the eight affected provinces (**68 of 178 health zones**).
* **ECDC, dated update 16 November 2026** —
  <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-11-16> (retrieved
  2026-11-24). **11 376 / 5 568, data up to 14 November** — again an exact match to the repository.
  Contact follow-up **83.1 %**.
* **ECDC index of dated updates** —
  <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026> (retrieved 2026-11-24). The
  **most recent update is 19 November**; a 23 November page returns HTTP 404. ECDC's own lag is
  ~3 days, so the independent feed says nothing about cohort days 2–7.
* **Africa CDC, reported 15 November 2026** —
  <https://www.aljazeera.com/amp/news/2026/11/15/africa-cdc-says-ebola-outbreak-in-dr-congo-still-not-under-control>
  (retrieved 2026-11-24): the outbreak is "still serious" and "not under control".
* **WHO AFRO**: no external situation report later than the one covering data to 2026-08-23 was
  reachable at this cutoff, so the surveillance-performance indicators carried from **WHO DON622
  (23 October 2026)** — national contact follow-up 79.7 % against a 95 % threshold, and most recent
  deaths occurring in communities (307 of 482 = 63.7 %) — remain the most recent of their kind,
  now partly superseded by ECDC's 81.6 % / 83.1 %.

**Agreement check.** Zero disagreements between the web sources and the repository this week: both
ECDC dated updates reproduce the repository's cumulative pair exactly. The one standing
disagreement is historical and recorded in §3.7 (the 314-death harmonisation batch), where the
repository's value is the one used.

---

## 2. Frame

* **Country.** **DRC only.** Eight provinces, 68 of 178 health zones (ECDC, 19 Nov 2026).
* **forecast_date** = **2026-11-24** (a Tuesday); information cutoff **2026-11-24T01:00Z**.
* **anchor_date** = **2026-11-20**, the latest date on or before the cutoff on which the DRC series
  reports a cumulative confirmed value. **anchor** = cases **11762**, deaths **5775** (same row,
  INSP N°190). The feed is **4 days** stale at forecast_date.
* **current_week_ending** = **2026-11-22**, the latest Sunday on or before forecast_date (verified
  in code). The **cohort** is cases with symptom onset, and deaths with date of death, in
  **Mon 2026-11-16 → Sun 2026-11-22**, restricted to those that will eventually be reported as
  confirmed.
* **Observability.** `anchor_date` is **two days before** `current_week_ending` — the weakest
  observation position since the 2026-10-06 run. The cumulative counter spans Sun 2026-11-15 →
  Fri 2026-11-20, so **5 of 7 days of flow** are observed by differencing (**330 cases / 182
  deaths**), all five as clean single-day increments. **Saturday 2026-11-21 and Sunday 2026-11-22
  are both unobserved**, so the horizon-0 data-cut day is a mixture (§4.3) and the implied-count
  arithmetic needs a **two-day** completion (§3.1b).
* **Horizon 0** is the last sitrep published *within* the cohort week — expected to be **N°192
  dated 2026-11-22**, which is not in the repository, and neither is N°191 (2026-11-21). §4.3 sets
  the cut day to **6 with probability 0.965** and **5 with probability 0.035**.
* **Occurrence definition.** Cases = date of symptom onset; deaths = date of death. This is what
  makes horizon 0 large: a case with onset on Sun 2026-11-22 has essentially no chance of appearing
  in a report dated 2026-11-22.
* **Horizons.** +1 = **2026-11-29**, +2 = **2026-12-06**, +3 = **2026-12-13**, +4 = **2026-12-20** —
  verified in code as `current_week_ending` + 7k and as the first four Sundays strictly after
  forecast_date.

---

## 3. Evidence

All arithmetic below is produced by `reasoning/code/late_reporting_evidence_2026-11-24.py`, which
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
| **2026-11-15** | **442** | **239** | **0.541** | **7** (now complete) | **1323.3 (7)** | **2.994** |
| **2026-11-22** | **330** | **182** | **0.552** | **5** (partial) | **1864.6 (5)** | — |

**The week ending 2026-11-15 is the scoring line.** The 2026-11-17 run observed it as 386 / 214
over six days and *completed* it to **457.4 / 251.4**. It is now complete at **442 / 239** — the run
overshot by **+3.5 % / +5.2 %** (§9).

Because the cohort week is 5/7, **the headline comparison in this file is the like-for-like Mon–Fri
block**, which uses no imputed day on either side:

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
| **2026-11-22** | **330** | **182** | **0.552** | **1864.6 (5)** | **5.650** |

Cohort-week increments — every observed day present, nothing merged:

| date | dow | cases | deaths | isolation | recovered |
|---|---|---|---|---|---|
| 2026-11-16 | Mon | +72 | +37 | 1743 | 3142 |
| 2026-11-17 | Tue | **+109** | +48 | 1743 | 3148 |
| 2026-11-18 | Wed | +67 | +37 | 1722 | 3190 |
| 2026-11-19 | Thu | **+43** | +37 | **2079** | 3215 |
| 2026-11-20 | Fri | **+39** | +23 | 2036 | 3240 |
| **5-day total** | | **330** | **182** | mean **1864.6** | |

Case flow is **flat** (330 / 5 = 66.0 per day against 326 / 5 = 65.2, **+1.2 %**); death flow is
**+2.2 %** (36.4 vs 35.6 per day). *Both measured on report dates, not occurrence dates.*

### 3.1b Completing the cohort week now needs **two** days

The CSV carries **fractions** and does not depend on this; the completion enters only the
implied-count arithmetic (§7) and one of the four trend views below.

Saturday factor = Sat increment ÷ that week's Mon–Fri mean; Sunday factor = Sun increment ÷ that
week's Mon–Sat mean (the earlier runs' definition). Eight observations each:

| week ending | Sat cases / deaths | Sat factor c / d | Sun cases / deaths | Sun factor c / d |
|---|---|---|---|---|
| 2026-09-27 | +78 / +49 | 1.523 / 2.042 | +49 / +23 | 0.880 / 0.817 |
| 2026-10-04 | +102 / +34 | 1.564 / 1.090 | +59 / +34 | 0.827 / 1.074 |
| 2026-10-11 | +64 / +21 | 1.029 / 0.629 | +88 / +45 | 1.408 / 1.436 |
| 2026-10-18 | +40 / +25 | 0.573 / 0.806 | +97 / +41 | 1.496 / 1.367 |
| 2026-10-25 | +88 / +38 | 1.358 / 0.945 | +96 / +46 | 1.398 / 1.155 |
| 2026-11-01 | +53 / +45 | 0.749 / 1.316 | +65 / +23 | 0.958 / 0.639 |
| 2026-11-08 | +42 / +21 | 0.607 / 0.597 | +70 / +31 | 1.082 / 0.944 |
| **2026-11-15** | **+60 / +36** | **0.920 / 1.011** | **+56 / +25** | **0.870 / 0.701** |

**Scoring the rule, and changing it.** The 2026-11-17 run used the shrunk **mean** (Sunday 1.11 /
1.05) and the realised eighth reading was **0.870 / 0.701** — a miss of **+27.5 % / +49.8 %**,
because the mean is dragged by three mid-October outliers (1.408 / 1.496 / 1.398). A **leave-one-out
back-test** of the two rules across all four factor sets gives mean absolute error **31.9 %** (mean
rule) vs **31.5 %** (median rule) — near-tied, with the median marginally ahead and far more robust.
**This run switches to `1 + 0.75 × (median − 1)`**: Saturday **0.981 / 0.984**, Sunday **1.015 /
1.007**. The change is immaterial to the CSV and matters only to §7.

| | low (observed minima) | **central** | high (observed maxima) |
|---|---|---|---|
| completed cases | 418.5 | **461.5** | 541.2 |
| completed deaths | 225.4 | **254.4** | 317.7 |

(461.5 = 330 + 0.981 × 66.0 + 1.015 × (394.7 / 6); 254.4 = 182 + 0.984 × 36.4 + 1.007 × (217.8 / 6).)

### 3.1c Four views of the trend (parameter `r`)

| view | cases | deaths |
|---|---|---|
| one week, completed (461.5 / 442, 254.4 / 239) | 1.044 | 1.064 |
| like-for-like Mon–Fri (330 / 326, 182 / 178) | **1.012** | 1.022 |
| two weeks Mon–Fri (330 / 346, 182 / 176), per week | **0.977** | 1.017 |
| four weeks on the previous four, rate-matched, per week | **0.985** | 0.998 |

Case views span **0.977–1.044**, mean **1.005**, so **`r` moves 0.99 → 1.00** (90 % 0.87–1.14). As
in every earlier run `r` is **shared and case-led**: reading the death report-date moves as
occurrence growth would double-count them against `w_slow`. §4.5 shows the whole plausible band is
worth **0.0046 (cases) / 0.0058 (deaths)** on the headline.

### 3.2 Day-of-week factors (increment ÷ that week's mean daily increment)

| | Mon | Tue | Wed | Thu | Fri | Sat | Sun |
|---|---|---|---|---|---|---|---|
| cases | 0.968 | 0.912 | 1.111 | **0.976** | **0.941** | 1.003 | 1.089 |
| deaths | 0.999 | 0.956 | 1.006 | **0.981** | **0.948** | 1.028 | 1.005 |

Thursday and Friday are **ordinary** days in this series (mean factor 0.959 for cases, 0.965 for
deaths). That is what makes the cohort week's trailing edge diagnostic rather than seasonal.

### 3.3 Dispersion — the confirmation channel's own measures now move with the gauge

Like-for-like Mon–Fri sub-block, five single days on both sides:

| week ending | cases | CV | deaths | CV |
|---|---|---|---|---|
| 2026-09-27 | [40, 47, 70, 56, 43] | 0.237 | [27, 20, 20, 34, 19] | 0.268 |
| 2026-10-04 | [55, 53, 76, 76, 66] | 0.169 | [30, 28, 36, 24, 38] | 0.185 |
| 2026-10-18 | [78, 68, 65, 71, 67] | 0.073 | [29, 31, 37, 32, 26] | 0.131 |
| 2026-10-25 | [85, 67, 61, 51, 60] | 0.195 | [44, 41, 40, 30, 46] | 0.154 |
| 2026-11-01 | [81, 52, 81, 77, 63] | 0.182 | [41, 32, 32, 34, 32] | 0.114 |
| 2026-11-15 | [52, 72, 83, 57, 62] | 0.190 | [33, 46, 38, 34, 27] | 0.197 |
| **2026-11-22** | **[72, 109, 67, 43, 39]** | **0.425** | **[37, 48, 37, 37, 23]** | **0.244** |

The cohort-week case CV is the **highest of the seven comparable blocks** (median of the earlier
six 0.186), +124 % on the week. The death CV is 6th of 7.

**The trailing-edge shortfall.** Applying §3.2's day-of-week factors — estimated on the *earlier*
weeks — to the cohort week's own mean:

* **cases**: expected Thu+Fri = 0.959 × 66.0 = **63.3/day**; observed **41.0/day** → **−35.2 %**
* **deaths**: expected Thu+Fri = 0.965 × 36.4 = **35.1/day**; observed **30.0/day** → **−14.6 %**

The previous week showed nothing of the kind (Thu+Fri 59.5/day vs Mon–Wed 69.0/day). This is the
right-truncation signature Johnson et al. warn about: the most recent days of a feed look like a
decline when they are in fact incomplete.

### 3.4 Lumpy-backfill detector (ratio ≥ 2.0× trailing 7-day median **and** excess ≥ 30)

| | 4-week window | 8-week window | cohort-week largest single day |
|---|---|---|---|
| cases | 0 / 1750 = **0.0 %** | 0 / 3451 = **0.0 %** | 2026-11-17 **+109** vs median 62.0 → ratio **1.758**, excess **+47** → **no flag** |
| deaths | 0 / 900 = **0.0 %** | 0 / 1741 = **0.0 %** | 2026-11-17 +48 vs median 36.0 → ratio 1.333, excess +12 → no flag |

Last flagged dump anywhere in the published series: **2026-07-22**, 121 days before the anchor. The
detector sees only what the pipeline **kept** — §3.7 documents one batch it is blind to by
construction, which is why `w_slow` is not allowed to fall to zero on a clean detector alone.

### 3.5 The congestion gauge — second consecutive numerator-led move, and larger

Mon–Fri gauge path: 3.354, 2.556, 3.107, 2.612, 3.277, 2.876, 2.975, **3.620 → 5.650**.

Three like-for-like readings of the naive **Little's-law** waiting-time multiplier
(pool ratio ÷ throughput ratio):

| window | pool | confirmations | multiplier |
|---|---|---|---|
| Mon–Fri, week on week | 1180.2 → 1864.6 (**+58.0 %**) | 326 → 330 (+1.2 %) | **1.561** |
| Tue–Fri (drops the anomalous 651 of 2026-11-09) | 1312.5 → 1895.0 (+44.4 %) | 274 → 258 (**−5.8 %**) | **1.533** |
| two weeks, per week | 1029.5 → 1864.6 | 346 → 330 | **1.378** |

Mean of the three = **1.491**. Series maximum isolation stock **2079** (2026-11-19) against a
previous maximum of 1681; the cohort-week readings are also far better determined than last week's
(CV **0.095** against **0.319**).

**What the gauge cannot settle.** (a) The pool counts **suspects**, most of whom are never
confirmed; a widening alert net inflates it without lengthening the delay for true cases, and
`national_suspected_cases_under_investigation` — the only in-repo gauge of testing / case-finding
volume — has had no value since **2026-08-04, now 108 days stale**, so the scale-up confounder is
**entirely unobservable**. (b) One repeated consecutive reading inside the cohort week (1743, 1743)
is consistent with a carried-forward cell, so the pool mean is partly stale. (c) The trailing-edge
shortfall is measured on exactly the two days nearest the feed edge, so part of it is the feed's
*own* right-truncation rather than the confirmation channel's.

### 3.6 Death-attribution signals

* **(a) Mon–Fri death:case** 0.469, 0.479, 0.537, 0.444, 0.620, 0.483, 0.509, 0.546, **0.552**.
  Two-week pooled **0.549**; the five pre-episode Mon–Fri weeks span 0.444–0.620 (mean 0.510). The
  ratio **holds at the top of its range** rather than retracing.
* **(b) Cumulative apparent CFR** 0.4832, 0.4818, 0.4858, 0.4867, 0.4872, 0.4892, **0.4910**. Drift
  per day: −0.000207, +0.000572, +0.000132, +0.000066, +0.000296, **+0.000349** — positive for a
  **sixth consecutive reading** and **accelerating**.
* **(c) Resolved-outcome CFR** deaths/(deaths+recovered): 0.6447 → 0.6427 → **0.6406**
  (**−0.00213** over the cohort week) — *improving*.
* **(d) Unresolved share** 1 − (deaths+recovered)/cases: 0.2443 → 0.2388 → **0.2335**
  (**−0.00525**) — *improving*.
* **(e) Recoveries per day, Mon–Fri**: 20.6, 26.6, 19.2, 23.8, 17.0, 23.6, **26.2** — best since
  2026-10-18.
* **(f) Death dispersion** inside the cohort week: CV **0.244** against 0.197.

(c), (d) and (e) are genuine counter-evidence: **outcome ascertainment did not deteriorate**. They
are why the death `w_slow` is **held** rather than raised (§4.2).

### 3.7 Cadence, parser, provenance, re-issues

* Mirror reaches **2026-11-20**, level with the anchor; **no cohort-week day is parser-only**.
* **Sitrep numbering is daily and unbroken on every recorded point** from N°148 = 2026-10-09 to
  N°190 = 2026-11-20 — **43 consecutive daily reports**, each number matching its date offset
  exactly. The report that would close the cohort week is **N°192 dated 2026-11-22**; the two
  unobserved days are **N°191** and **N°192**.
* **Six consecutive Sundays confirmed published and ingested**: 2026-10-11, 10-18, 10-25, 11-01,
  11-08 and **11-15** (the 2026-11-17 run's horizon-0 bet, at P = 0.975 — **correct, fourth in a
  row** after 0.93, 0.96, 0.97).
* **Saturdays ingested in the last eight weeks**: Y Y Y Y Y Y Y **N**. 2026-11-21 is absent — the
  first break in that run, and the reason the anchor is a Friday.
* **The anchor report is a corrected re-issue.** `insp_fallback.pdf_url` =
  `…/SitRep_N190_20-11-2026_corrige_VF-1.pdf`. INSP re-issues corrected daily reports, and that
  channel does **not** appear in `outdated_INSP_reports.csv` (still 5 entries, last moved 46 days
  before the anchor), so the repository's re-issue log understates revision activity.
* **github/parser conflicts**: 11 in all, **zero new since 2026-11-06** — a second clean week.
* **The 314-death harmonisation batch, three weeks on.** 2026-10-30 / N°169: parser **5372** −
  mirror **5058** = **314 deaths exactly**; the mirror value was retained. ECDC's dated update of
  3 November 2026
  (<https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-11-03>, carried from the
  2026-11-17 run) states that, following data harmonisation, the 31 October situation report
  **added 314 deaths**, all from Ituri, and that the 1 and 2 November reports did not reflect them.
  **Has the published series absorbed it? No.** The largest single-day death increment anywhere
  after 2026-10-30 is **48**. **21 days on**, 314 deaths — **1.31 weeks of national death flow**
  (complete week to 2026-11-15 = 239) — remain pending and outside the series.

### 3.8 Revision triangle against the 2026-11-17 vintage

54 cells and aggregates documented in the 2026-11-17 write-up (its §3.1, 3.1b, 3.3, 3.5) were
re-checked against the current file — seven daily cumulative pairs, seven weekly totals, seven
Mon–Sat totals, six isolation readings, six recovery readings.

* **restatements: 0**
* **back-fills: 0** (2026-10-07, 2026-10-08 and 2026-11-02 all still absent; 2026-11-02 is now
  18 days old and is a permanent resolution loss)
* **new absences at the leading edge: 0** (2026-11-21 is not an absence — it is simply beyond the
  feed)

**Seventh consecutive clean vintage step.** This is the single strongest argument *against* a large
`w_slow`, and it is why the case `w_slow` rises by only +0.013 and the death `w_slow` not at all.

---

## 4. Model and parameters

Structure, per metric, over events that are **ever** reported:

> delay ~ (1 − w_slow) · Gamma(mean μ₁, CV c₁) + w_slow · Gamma(mean μ₂, CV c₂)

plus a report-availability grid (§4.3). Onset days within the week are weighted by the within-week
growth `r`. Every parameter is drawn — **400 000 Monte-Carlo draws, seed 20261124** — so the
published intervals are genuine delay uncertainty, not Poisson noise.

| | DRC cases | DRC deaths |
|---|---|---|
| μ₁ (median, 90 %) | **9.8 d (6.4–14.6)** ← 8.2 (5.9–11.4) | **7.1 d (4.3–10.8)** ← 5.9 (3.4–8.9) |
| c₁ | 0.65 *held* | 0.70 *held* |
| μ₂ (median, 90 %) | 24.0 d (15.0–36.0) *held* | 20.5 d (13.0–31.5) *held* |
| c₂ | 0.50 *held* | 0.55 *held* |
| **w_slow (mean, sd)** | **0.185 (0.098)** ← 0.172 (0.090) | **0.448 (0.142)** *held* |
| report availability | daily; horizon-0 cut day **6 w.p. 0.965, 5 w.p. 0.035**; lag U(0.5, 2.0) d | same |
| within-week growth r | **1.00 (0.87–1.14)** ← 0.99 (0.86–1.13) | same (shared) |
| **implied mean delay** | **12.43 d** (MC median 12.54, 90 % 8.62–18.06) ← 10.92 | **13.10 d** (MC median 13.09, 90 % 8.72–20.17) ← 12.44 |
| **denominator** | **eventually-reported cohort** (no `w_never` factor) | same |

### 4.1 μ₁ — one multiplier, measured, applied to both metrics

`MU1_MULT = 1 + LITTLE_WEIGHT × (LITTLE_RATIO − 1)` with `LITTLE_RATIO = mean(1.561, 1.533, 1.378)
= 1.491` (§3.5) and `LITTLE_WEIGHT = 0.40`, giving **×1.196**. Hence μ₁ = 8.2 × 1.196 = **9.8 d**
(cases) and 5.9 × 1.196 = **7.1 d** (deaths). The pool gauge is a property of the shared pipeline,
so the same multiplier applies to both.

**Why the weight rises from last week's ≈1/8 to 0.40.** The three things that justified the small
weight have each changed:

1. **Second consecutive week, same direction, larger magnitude** — the pool is +81 % in two weeks,
   at a new series maximum, on flat-to-falling confirmations.
2. **Last week every direct measure of the confirmation channel improved**, which is precisely why
   the move was held small. **This week they move with the gauge**: case dispersion CV 0.190 →
   **0.425** (highest of seven blocks) and the trailing edge is **−35.2 %** against its own
   day-of-week expectation. That test now points the other way.
3. **The pool itself is far better measured** (CV 0.095 against 0.319), so the Little's-law reading
   is no longer built on an erratic weekly mean.

**Why not more.** The three brakes in §3.5 survive intact — the pool counts suspects, the testing
scale-up is unobservable at 108 days stale, one reading looks carried-forward, and part of the
trailing-edge shortfall is the feed's own truncation. Beesley et al. (2022) counsel against chasing
an indirectly identified parameter; **0.40 of the reading, with the band's upper tail opened to
carry the full reading, is that counsel here.** The band widens in *both* directions in log terms:
cases lo/med 0.720 → **0.653**, hi/med 1.390 → **1.490** (8.2 × 1.561 = 12.8 d sits comfortably
inside 14.6); deaths lo/med 0.576 → **0.606**, hi/med 1.508 → **1.521**.

§4.5 prices the whole weight range: at weight 0 the case headline would be 0.924, at weight 1.0
it would be 0.962. **The published 90 % interval (0.876–0.977) spans both**, so the judgement call
is inside the published uncertainty rather than hidden beneath it.

### 4.2 w_slow

**Cases 0.172 → 0.185 (+0.013), sd 0.090 → 0.098.**

*For:* case dispersion CV **0.425**, the highest of the seven comparable blocks and +124 % on the
week; the cohort-week maximum day (+109, Tue 2026-11-17) has ratio **1.758** and excess **+47**
against its trailing 7-day median of 62 — below the 2.0 dump flag but the largest single-day ratio
a cohort week has shown in this series; the **anchor sitrep is itself a `corrigé` re-issue** and
that channel is invisible to `outdated_INSP_reports.csv`; ECDC (19 Nov) still reports continuous
review and harmonisation.

*Against a larger rise:* the detector is **0.0 %** at both 4 and 8 weeks on both metrics; **zero**
new parser conflicts for a second week; **seventh consecutive clean vintage step** (0 restatements
in 54 cells); ECDC's 19 November figures match the repository exactly at 2026-11-16. And —
decisively — **most of the dispersion signal is already priced into μ₁.** The gauge and the
dispersion share one cause; the gauge is a *level* statistic and goes to μ₁, the dispersion is a
*shape* statistic and gets only a modest share here. Double-counting would move the headline twice
on one observation. The sd rises because the `corrigé` anchor and the still-pending 314 batch both
show the feed can carry or withdraw batches the detector cannot see.

**Deaths: held at 0.448, sd held at 0.142.** Last week's large move (0.404 → 0.448) was made on a
documented, quantified retrospective batch. This week **confirms** it and adds nothing new in kind,
so the disciplined action is a hold.

*Confirming:* the 314-death Ituri batch is **still unabsorbed at 21 days** (§3.7) — 1.31 weeks of
national death flow pending outside the series; Mon–Fri d:c **holds at 0.552** (two-week pooled
0.549) at the top of its range; the cumulative-CFR drift is positive for a **sixth** consecutive
reading and accelerating (+0.000296 → **+0.000349**/day); death dispersion 0.197 → **0.244**; the
structural floor is unchanged — ECDC's 19 November update puts contact follow-up at **81.6 %**
against a 95 % threshold with "gaps in epidemiological information and limited follow-up of
contacts", and WHO DON622 put most recent deaths in communities (63.7 %). Deaths reaching the count
by post-mortem confirmation and retrospective attribution keep a heavier slow pathway than case
confirmation in any week.

*Against any extension:* outcome ascertainment **improved** again (resolved-outcome CFR −0.00213,
unresolved share −0.00525, recoveries up to 26.2/day); no new batch, no new conflict, detector
0.0 %, seventh clean vintage step; and the death channel is the **less** disrupted of the two this
week (−14.6 % trailing-edge shortfall against −35.2 %), i.e. the case channel is moving toward the
death channel's slowness, not the other way round. The sd is held because the two readings of the
batch remain inseparable on the permitted evidence — a one-off whole-outbreak Ituri cleaning
exercise (little bearing on *this* week's cohort) versus a recurring pathway (full bearing) — and
21 days of non-absorption does not separate them.

**μ₂ and both c's are held.** This week's evidence bears on the *weight* of the retrospective
pathway and on the *length* of the routine one, not on the length of the retrospective one, which
stays unmeasurable on the permitted evidence.

### 4.3 Report availability and the horizon-0 cut

Day 0 = Mon 2026-11-16. The report closing week +k has data cut `6 + 7k − L` with `L ~ U(0.5, 2.0)`
days, so for k ≥ 1 the cuts are ≈11.75, 18.75, 25.75, 32.75.

For k = 0 the closing report (**N°192 dated 2026-11-22**) is unobserved, and so is N°191.

*For a day-6 cut:* **43 consecutive daily reports** implied by unbroken numbering N°148 → N°190;
**six** consecutive Sundays confirmed published *and* ingested; the last four runs made this bet at
P = 0.93, 0.96, 0.97, 0.975 and **all four resolved correctly**.

*Against, and why P falls from 0.975 to 0.965:* **two** unobserved days instead of one; the feed
itself slipped (second Friday anchor of the series, ending seven straight ingested Saturdays); ECDC
— the one independent dated feed — has published nothing after 19 November (data to 16 November),
so cohort days 2–7 have no external corroboration either; and 2026-11-02 (N°172) demonstrably
existed and **never** reached this repository.

**`P_CUT = {6: 0.965, 5: 0.035}`**, lag `U(0.5, 2.0)` held. §4.5 shows the whole cut question is
worth **0.0003 / 0.0003** on the headline relative to last run's mixture, and **0.0259 / 0.0314**
between a certain day-6 and a certain day-5 cut. Later horizons are not slipped: a one-day cadence
hiccup is immaterial against a 7-day step.

### 4.4 Resulting weekly PMF and the mapping to the published quantities

q_j = P(an occurrence-week event is *first* reported in report-week j), at central parameters
(r = 1.00, horizon-0 cut at its mixture expectation), **over events that are ever reported**:

| j (weeks after the occurrence week) | 0 | +1 | +2 | +3 | +4 | +5 | +6 | +7 |
|---|---|---|---|---|---|---|---|---|
| DRC **cases** q_j | **0.057** | 0.370 | 0.302 | 0.144 | 0.066 | 0.032 | 0.015 | 0.007 |
| *(2026-11-17 params, same denominator)* | *0.079* | *0.436* | *0.277* | *0.109* | *0.049* | *0.025* | | |
| DRC **deaths** q_j | **0.076** | 0.360 | 0.253 | 0.144 | 0.082 | 0.044 | 0.022 | 0.010 |
| *(2026-11-17 params, same denominator)* | *0.098* | *0.387* | *0.224* | *0.129* | *0.078* | *0.044* | | |

Both q₀ and both q₁ fall and both tails thicken — the shape a slower pipeline produces: the same
mass, delivered later.

**Mapping.** With C_k = the cumulative fraction of the week's **eventually-reported** events
reported by the end of week +k:

* `unreported_this_week` (horizon 0) = **1 − C₀**
* `late_report_fraction` (+k) = **C_k − C_{k−1}**
* `still_unreported_fraction` (+k) = **1 − C_k**

These identities hold **exactly on every one of the 400 000 sample paths** (the code cumulates C
pathwise with `np.maximum.accumulate`; the self-check measures the maximum pathwise error at
**1.1 × 10⁻¹⁶** on both metrics and both identities). The published columns are the **marginal
quantiles** of each quantity across those paths. Because C_k is non-decreasing in k pathwise, the
marginal quantiles inherit both required properties at *every* level — verified on all 19 quantile
columns (§11).

Monte-Carlo C_k medians:

| | C₀ | C₁ | C₂ | C₃ | C₄ |
|---|---|---|---|---|---|
| DRC cases | 0.056 | 0.426 | 0.728 | 0.872 | 0.939 |
| DRC deaths | 0.075 | 0.436 | 0.692 | 0.837 | 0.918 |

*Sanity.* Central-parameter q₀ = 0.057 (cases) against a realised median C₀ of 0.056; deaths 0.076
against 0.075.

**Why the medians satisfy the identities only approximately.** median(1 − C₀) and median(1 − C₄) are
exact, but the median of a sum of increments is not the sum of their medians. Cases:
median(C₄) − median(C₀) = 0.939 − 0.056 = **0.883** against the four published `late_report_fraction`
medians summing to 0.369 + 0.295 + 0.142 + 0.064 = **0.870** — a gap of **0.013**. Deaths: 0.918 −
0.075 = 0.843 against 0.358 + 0.248 + 0.138 + 0.078 = 0.822, a gap of **0.021**. Worst per-horizon
gaps: **0.013 / 0.021**, against the self-check tolerance of 0.025.

### 4.5 Sensitivity of the headline

All variants share one RNG stream, so their absolute level sits a little off the published medians;
**the differences are the meaningful part.**

| variant | cases | deaths |
|---|---|---|
| r = 0.87 | 0.9416 | 0.9225 |
| **r = 1.00 (published)** | **0.9440** | **0.9255** |
| r = 1.14 | 0.9462 | 0.9283 |
| cut = day 6 with certainty | 0.9430 | 0.9244 |
| cut = day 5 with certainty | 0.9689 | 0.9558 |
| published 0.965 / 0.035 cut mixture | 0.9439 | 0.9254 |
| last run's 0.975 / 0.025 mixture | 0.9436 | 0.9251 |

The whole `r` band is worth **0.0046 / 0.0058**; the whole cut question **0.0259 / 0.0314** between
the two extreme certainties, and only **0.0003 / 0.0003** between this run's mixture and last run's.

**The week's main judgement call, priced:**

| Little's-law weight | μ₁ cases / deaths | cases `unrep` / `still₊₄` | deaths `unrep` / `still₊₄` |
|---|---|---|---|
| 0.000 (no move at all) | 8.20 / 5.90 | 0.9240 / 0.0505 | 0.9056 / 0.0796 |
| 0.125 (last run's weight) | 8.70 / 6.26 | 0.9311 / 0.0533 | 0.9123 / 0.0802 |
| 0.250 | 9.21 / 6.62 | 0.9375 / 0.0566 | 0.9184 / 0.0810 |
| **0.400 (published)** | **9.81 / 7.06** | **0.9440 / 0.0611** | **0.9249 / 0.0822** |
| 0.600 | 10.61 / 7.64 | 0.9512 / 0.0682 | 0.9325 / 0.0843 |
| 1.000 (full Little's law) | 12.22 / 8.79 | 0.9622 / 0.0857 | 0.9443 / 0.0898 |

### 4.6 Attribution of the week-on-week move

Common RNG stream (seed + 13), everything on **this** run's denominator:

| variant | cases | deaths |
|---|---|---|
| published (this run) | 0.9439 | 0.9254 |
| μ₁ held at 2026-11-17 | 0.9240 (**−0.0200**) | 0.9056 (**−0.0198**) |
| w_slow held at 2026-11-17 | 0.9431 (−0.0009) | 0.9254 (0.0000) |
| 2026-11-17 params entirely | 0.9227 (−0.0212) | 0.9056 (−0.0199) |
| 2026-11-17 params + its r + its cut | 0.9221 (−0.0218) | 0.9049 (−0.0205) |

**Essentially the whole move is μ₁**, i.e. the congestion evidence of §3.5 and §3.3. Full
like-for-like week on week:

| | 2026-11-17 (re-expressed) | **2026-11-24** | move |
|---|---|---|---|
| cases `unreported_this_week` | 0.922 | **0.944** | +0.022 |
| cases `still_unreported_+4` | 0.046 | **0.061** | +0.015 |
| cases late +1 / +2 / +3 / +4 | 0.435 / 0.276 / 0.107 / 0.046 | **0.369 / 0.295 / 0.142 / 0.064** | mass moves from +1 into +2…+4 |
| deaths `unreported_this_week` | 0.905 | **0.925** | +0.020 |
| deaths `still_unreported_+4` | 0.080 | **0.082** | +0.003 |
| deaths late +1 / +2 / +3 / +4 | 0.382 / 0.222 / 0.124 / 0.073 | **0.358 / 0.248 / 0.138 / 0.078** | same shift, smaller |

---

## 5. The denominator change, reconciled with the 17-run series

The published fractions are shares of the **eventually-reported** cohort. The earlier runs published
shares of **all true** events. The two bases are related exactly by, for each sample path,

> C_k^legacy = (1 − w_never) · C_k^here

so `legacy still₊₄ = w_never + (1 − w_never) · still₊₄^here` and `legacy late₊ₖ =
(1 − w_never) · late₊ₖ^here`. With the sibling task's 2026-11-24 medians (`w_never` = 0.448 cases /
0.287 deaths):

| | published here | **this run on the legacy basis** | 2026-11-17 published (legacy) |
|---|---|---|---|
| cases `unreported_this_week` | **0.944** | 0.969 | 0.957 |
| cases `still_unreported_+4` | **0.061** | 0.482 | 0.471 |
| cases late +1 / +2 / +3 / +4 | **0.369 / 0.295 / 0.142 / 0.064** | 0.204 / 0.163 / 0.078 / 0.035 | 0.239 / 0.151 / 0.058 / 0.025 |
| deaths `unreported_this_week` | **0.925** | 0.947 | 0.933 |
| deaths `still_unreported_+4` | **0.082** | 0.346 | 0.348 |
| deaths late +1 / +2 / +3 / +4 | **0.358 / 0.248 / 0.138 / 0.078** | 0.255 / 0.177 / 0.099 / 0.056 | 0.270 / 0.157 / 0.088 / 0.051 |

**Independent cross-check.** The 2026-11-17 run's own §8 bridge decomposed its `still₊₄` into
"permanent (imported) + pipeline-beyond-+4" = 0.439 + **0.032** (cases) and 0.277 + **0.071**
(deaths). Dividing those pipeline parts by its (1 − w_never) gives **0.057 / 0.099** on *this*
denominator, against this run's **0.061 / 0.082**. (Approximate rather than an identity, because
its bridge was taken at medians of a right-skewed Beta; the exact like-for-like comparison is §4.6,
which gives 0.046 / 0.080.) Both routes agree that the genuine very-late share is **a few per
cent**, not the ~0.47 the legacy column reported.

The self-check asserts this mechanically: `still₊₄` must be below 0.6 × the imported `w_never`, or
the factor is still present (§11, check H). It also holds that the CSV's md5 is unchanged when the
imported `w_never` file changes — observed during this run, when the sibling's 2026-11-24 file
appeared between two executions and the md5 stayed `430234111fc4ac29c31226bdc1118420`.

---

## 6. The published numbers

Headline, as fractions of the cohort that will eventually be reported:

| metric | `unreported_this_week` | 50 % | 90 % |
|---|---|---|---|
| **cases** | **0.944** | 0.921–0.961 | **0.876–0.977** |
| **deaths** | **0.925** | 0.896–0.947 | **0.841–0.969** |

| metric | late +1 | late +2 | late +3 | late +4 | still +1 | still +2 | still +3 | still +4 |
|---|---|---|---|---|---|---|---|---|
| cases | 0.369 | 0.295 | 0.142 | 0.064 | 0.574 | 0.272 | 0.128 | **0.061** |
| deaths | 0.358 | 0.248 | 0.138 | 0.078 | 0.564 | 0.308 | 0.163 | **0.082** |

**Backfill speed.** Of the mass recoverable within four weeks, **76 %** (cases) and **74 %**
(deaths) arrives in the first two weeks. By the end of week +2 the cohort is **73 %** (cases) /
**69 %** (deaths) complete; by +4, **94 %** / **92 %**.

**Why deaths differ from cases.** Deaths have the *shorter* front end (μ₁ 7.1 d vs 9.8 d), because a
death in a treatment centre is confirmed through an already-known case, so `unreported_this_week` is
**lower** for deaths. But they carry a far heavier slow pathway (`w_slow` 0.448 vs 0.185), because
community deaths are confirmed post-mortem and attributed back retrospectively — so the very-late
share is **higher** for deaths (0.082 vs 0.061) and the +3/+4 late fractions are higher too. The
314-death Ituri batch (§3.7) is that pathway, documented and quantified.

---

## 7. Implied counts (context only — the CSV carries fractions)

The report-date flow in week W is Σ_k N(W−k) · q_k, which under a geometric occurrence trajectory
with weekly factor r is N(W) · M with **M = Σ_k q_k r^(−k)** = **0.994** (cases) / **0.992**
(deaths) at r = 1.00. No `w_never` is needed, because both sides are on the eventually-reported
basis.

| | cases | deaths |
|---|---|---|
| observed report-date flow, Mon–Fri | **330** | **182** |
| completed to 7 days (§3.1b) | **461.5** (418.5–541.2) | **254.4** (225.4–317.7) |
| ÷ M | **N ≈ 464** | **N ≈ 256** |
| reported on time (≤ 2026-11-22) | ≈ **26** | ≈ **19** |
| arriving late in +1 / +2 / +3 / +4 | ≈ **171 / 137 / 66 / 30** (total ≈ 404) | ≈ **92 / 64 / 35 / 20** (total ≈ 211) |
| still missing after +4 (very late) | ≈ **28** | ≈ **21** |

*Context, not published:* dividing by (1 − `w_never`) from the sibling task would put the **true**
cohort at ≈841 cases / ≈360 deaths. That inflation is the other task's quantity and appears nowhere
in this CSV.

Implied cohort CFR on the eventually-reported basis: 256 / 464 = **0.552**, which is just the
report-date Mon–Fri d:c of §3.6(a) — as it must be, since both metrics share `r` and have nearly
equal M. It is not an epidemiological CFR estimate.

---

## 8. What this is not

This is the **recoverable** delay among events that *will* be reported. It is a different quantity
from the **permanent undercount** (events never captured at all), which is
`forecasts/underreporting/2026-11-24_full.csv` and is produced concurrently by a separate estimator
that this run does not see the workings of. §5 is the bridge between the two. It is also not a
count forecast: §7 is arithmetic on the published fractions, not a prediction of next week's
cumulative totals.

---

## 9. Scoring the 2026-11-17 forecast

| what it said | what happened | what changed here |
|---|---|---|
| **Step prediction** for the week ending 2026-11-15: **457.4 cases / 251.4 deaths** | now complete at **442 / 239** — overshoot **+3.5 % / +5.2 %** (2026-11-10 run: +0.5 % / +1.7 %; 2026-11-03: +6.4 % / +10.3 %) | the completion rule is re-examined and changed (below) |
| **Sunday factors 1.11 / 1.05** (shrunk mean) | realised eighth reading **0.870 / 0.701** — miss **+27.5 % / +49.8 %** | **switched to the shrunk median** (Sat 0.981 / 0.984, Sun 1.015 / 1.007) after a leave-one-out back-test: 31.5 % vs 31.9 % mean absolute error. Near-tied but robust, and immaterial to the CSV |
| **Horizon-0 bet** P(N°185 dated 2026-11-15 exists) = **0.975** | the series carries 2026-11-15 at 11432 / 5593 → **CORRECT, fourth in a row** | the bet is kept but trimmed to **0.965**, because this week it rests on **two** unobserved days and the feed slipped to a Friday anchor |
| **μ₁ moved only ≈1/8** of a 1.40 Little's-law reading, because every direct confirmation-channel measure improved | the gauge moved **again and further** (Mon–Fri 3.620 → **5.650**) and this time the confirmation channel moves **with** it (case CV 0.190 → **0.425**; trailing edge **−35.2 %**) | **the cautious weight was too small.** Weight raised to **0.40**; μ₁ 8.2 → **9.8** / 5.9 → **7.1** |
| **Death `w_slow` raised to 0.448** on the documented 314-death batch | the batch is **still unabsorbed at 21 days**; Mon–Fri d:c **held** at 0.552 vs 0.546; CFR drift positive for a sixth reading | **the move is confirmed, not extended** — `w_slow` and its sd both **held** |
| **Case `w_slow` 0.172**, sd 0.090 | dispersion jumped to the highest of seven blocks; the anchor sitrep is a `corrigé`; but detector 0.0 %, zero new conflicts, seventh clean vintage step | **+0.013 to 0.185**, sd to 0.098 — deliberately small, because most of the dispersion signal is already in μ₁ |
| **"The ingest chain is in its best state of the series"** | **partly reversed**: first Friday anchor since 2026-10-06, 5/7 cohort days, seven-Saturday run broken, anchor report a `corrigé` | `P_CUT` trimmed; the completion now needs two days |
| **2026-11-02 would it arrive?** | it did **not** — 18 days on | permanent resolution loss, recorded |
| **The published denominator** | not an uncertainty it raised — but it conflicts with the task definition | **corrected (§5)**, with a full reconciliation so the series stays comparable |

---

## 10. Main uncertainties, and what the permitted evidence cannot settle

1. **The suspect-pool confounder — the dominant one.** The congestion gauge drives essentially the
   whole week-on-week move (§4.6), and it cannot distinguish *a slower confirmation pipeline* from
   *a wider alert net finding more suspects*. `national_suspected_cases_under_investigation` — the
   only in-repo gauge of testing volume — has been frozen since **2026-08-04, 108 days**. **The
   testing / case-finding scale-up confounder is unobservable**, and §4.5 shows that the honest
   range of that call spans 0.924–0.962 on the case headline.
2. **No reporting triangle exists.** The repository carries cumulative totals by *report* date, not
   a reference-date × report-date triangle. The delay distribution is therefore **imposed from
   literature and in-repo congestion/lumpiness calibration**, not estimated by chain-ladder from
   the data. Every μ and CV is an assumption disciplined by evidence, not a fit.
3. **Five of seven cohort days.** Saturday 2026-11-21 and Sunday 2026-11-22 are unobserved, and the
   horizon-0 report is two days beyond the feed. The trailing-edge shortfall that drives μ₁ is
   measured on exactly the two days nearest the feed edge, so part of it is the feed's own
   truncation rather than the confirmation channel's — which is still evidence of delay, but makes
   its magnitude poorly identified.
4. **The 314-death batch is unresolved in kind.** Whether it was a one-off whole-outbreak Ituri
   cleaning exercise (little bearing on this cohort) or a recurring pathway (full bearing) cannot be
   settled on the permitted evidence. It is carried in the death `w_slow` **sd** (0.142), not the
   mean.
5. **Revision activity is partly invisible.** `outdated_INSP_reports.csv` has not moved in seven
   weeks, yet the anchor report's own PDF is a `corrigé`. The repository's re-issue log understates
   corrections, and the dump detector sees only what the pipeline kept.
6. **No independent corroboration of cohort days 2–7.** ECDC's latest dated update (19 November,
   data to 16 November) matches the repository exactly at 2026-11-16, and there is nothing after it
   at this cutoff.
7. **Onset-date vs report-date.** The series reports only report dates; no onset or date-of-death
   distribution is published, so the occurrence-to-report delay is never directly observed here. The
   `r` parameter is the only correction for within-week occurrence trend, and it is case-led.
8. **Security and access**, which the 2018–19 literature identifies as a first-order driver of
   reporting delay, are not quantified in any in-repo file; only qualitative statements (Africa CDC,
   15 November: "not under control"; ECDC: "limited follow-up of contacts") are available.

---

## 11. Self-check

`reasoning/code/late_reporting_selfcheck_2026-11-24.py` — **1090 checks, 0 failures**:

* **A** header matches the contract byte for byte; **18** data rows; DRC only; 9 rows per metric;
  one `unreported_this_week` and four each of the other two quantities per metric.
* **B** `forecast_date`, `anchor_date` and `current_week_ending` re-derived independently from
  `data/processed/DRC_numerical_data_daily.csv` and the calendar: 2026-11-24 / 2026-11-20 /
  2026-11-22.
* **C** horizon labels `0`, `+1`…`+4` and `horizon_week_ending = current_week_ending + 7k`.
* **D** every value is a 3-decimal fraction in [0, 1].
* **E** `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on every row.
* **F** `still_unreported` non-increasing in k **and** ≤ `unreported_this_week` at **all 19**
  quantile levels, both metrics.
* **G** the three identities hold **exactly** on the sample paths — maximum pathwise error
  **1.1 × 10⁻¹⁶** — and at the medians within tolerance 0.025 (worst gaps 0.013 cases / 0.021
  deaths).
* **H** the denominator is the eventually-reported cohort: `still₊₄` (0.061 / 0.082) is far below
  the imported permanent undercount (0.448 / 0.287), so the `(1 − w_never)` factor is demonstrably
  absent.

Every current-outbreak figure in this file traces to a file under `data/processed/` or
`forecasts/`; every web input carries a URL and a retrieval date in §1.3; and every CSV value is
produced by `reasoning/code/late_reporting_nowcast_2026-11-24.py` from the named parameters, not
typed in.
