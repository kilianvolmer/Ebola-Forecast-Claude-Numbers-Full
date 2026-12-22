# Reporting-delay / backfill nowcast — 2026 Bundibugyo EVD outbreak (DRC)

**forecast_date:** 2026-12-22
**information cutoff:** 2026-12-22T00:58Z
**current_week_ending:** 2026-12-20 (the latest Sunday on or before forecast_date; cohort week Mon 2026-12-14 → Sun 2026-12-20)
**anchor_date:** 2026-12-18 — a **Friday** — cumulative confirmed **13 566 cases / 6 800 deaths** (INSP sitrep N°218)
**Output CSV:** `forecasts/future_underreporting/2026-12-22_full.csv` — **18 rows, DRC only** (md5 `26d8ab0bb0165a7825a6152e3be40516`)
**Code:** `reasoning/code/late_reporting_evidence_2026-12-22.py` (measures only) · `reasoning/code/late_reporting_nowcast_2026-12-22.py` (**produces every CSV value**) · `reasoning/code/late_reporting_selfcheck_2026-12-22.py` (**1540 checks, 0 failures**). Machine-readable outputs: `reasoning/code/_late_evidence_2026-12-22.json`, `reasoning/code/_late_params_2026-12-22.json`. Interpreter `/usr/bin/python3` with numpy 2.5.3 / scipy 1.18.1.
**Prior run:** `forecasts/future_underreporting/2026-12-15_full.csv` / `reasoning/2026-12-15_future-underreporting-full.md` — scored in §9 and used as a prior, not copied. No `prior_forecasts/` mount was provided, so the in-repo prior round was read directly.

> **What this is.** A nowcast of *recoverable* reporting delay for the **most recent reporting
> week's occurrence cohort**: of the cases (by symptom-onset date) and deaths (by date of death)
> occurring in **2026-12-14 → 2026-12-20** *that will eventually be reported as confirmed*, what
> fraction was **not** reported by the end of that week, and how that missing mass arrives as
> **late reports** over the four following weeks. It is **not** a four-week count forecast, and it
> **excludes** never-reported cases and deaths — those are the separate underreporting task.

---

## Headline — a thinner feed edge, a new quantified surveillance signal, and a calendar

**1. The frame is thinner than in either of the last two weeks.** `anchor_date` = **Fri 2026-12-18**
is **two** days short of `current_week_ending` = Sun 2026-12-20, so the cumulative counter observes
only **5/7** cohort days (**288 cases / 165 deaths**). A **2026-12-19 row exists but its confirmed
columns are blank** — the first such row since 2026-10-08.

**2. A second in-repo route recovers cohort day 6.** The metadata file's `insp_fallback` block
records sitrep **N°219 of 2026-12-19** with parsed values **cases 71 / deaths 43**. Since N°206 the
grid cell the PDF parser reads carries the **day's new count**, so those are Saturday's increments;
across the 13 days where both routes exist they match the mirror's own daily increment on **12 of
13 days on both metrics** (§3.2). The cohort week is therefore **6/7 observed** at 359 / 208, with
the Saturday flagged as second-route throughout.

**3. The week's genuinely new quantitative input is ECDC's contact-follow-up series.** It reads
85.1 % (26 Nov) → 81.2 % (3 Dec) → 81.6 % (10 Dec) → **74.4 % (17 Dec)**. The 17 December value
covers the cohort week and is the lowest of the four. A contact under follow-up is detected fast; a
case arising outside follow-up is detected on presentation or post-mortem — the slow pathway. It is
priced as a named, conservative increment, **0.072 × 0.25 × 0.60 = +0.011** on `w_slow`, both
metrics (§4.2).

**4. The congestion gauge has reverted above 1, exactly as last week's analysis predicted.** The
same three windows against the same pre-episode baseline read **1.065 / 1.055 / 0.916 → 1.012**,
against 0.876 last week and 0.984 the week before. The 2026-12-15 run held the `μ₁` floor on the
argument that the sub-1 readings were a property of the elevated 2026-11-15 baseline pool, not of
the pipeline. **The floor no longer binds** (unfloored multiplier 1.0048) and `μ₁` is unchanged at
8.2 / 5.9 d — this time because the gauge says so, not because the floor says so (§4.1).

**5. The trailing-edge test has now flipped sign three weeks running and is retired as a parameter
driver.** Anchor-day deviation from its day-of-week expectation: **+33.4 % / +31.2 %** (12-08),
**−21.1 % / −40.3 %** (12-15), **+43.5 % / +13.3 %** (12-22), with the second-route Saturday at
+30.7 % / +39.7 %. A measurement whose sign changes every week at this amplitude is noise at weekly
frequency; from this run it is reported but not priced unless it persists two weeks in one
direction (§3.4, §9).

**6. A calendar term is added for the first time.** Horizons +1 (week ending 2026-12-27) and +2
(2027-01-03) contain Christmas and New Year. A small, explicitly-priced end-of-year slowdown of
**catch-up** reporting is applied to those two weeks only — it moves mass from +1/+2 into +3/+4 and
**does not touch the headline** (§4.5).

**7. Net effect, on the same denominator and the same code: cases 0.924 → 0.925, deaths
0.908 → 0.909.** The headline is almost unmoved; the *shape* moves more — case `late₊₁` 0.423 →
0.389 and `late₊₂` 0.273 → 0.288, deaths `late₊₁` 0.376 → 0.348 and `late₊₃` 0.127 → 0.141.

---

## 1. Sources

### 1.1 Current-outbreak data — repository only

Every current-outbreak figure in this file traces to a file under `data/processed/` or
`forecasts/`. No current-outbreak count was taken from the web; the ECDC figures in §1.3 are
**corroborations** of the in-repo series, never inputs.

| File | What is used |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` (md5 `b8ad99e5a54e0e5087caa4df34cb278f`) | DRC daily cumulative confirmed cases / deaths / recovered / suspects-in-isolation, **2026-05-14 → 2026-12-19 (211 rows**, 7 more than the 2026-12-15 run). The cohort week is bounded on the left by **2026-12-13 (cases 13 278, deaths 6 635)** and runs to the anchor **2026-12-18 = 13 566 / 6 800**, i.e. **5 of 7 days of flow** by differencing, all clean single-day increments. The **2026-12-19 row exists** but carries only recovered 3 849 and pool 909 — its confirmed columns are **blank**; **2026-12-20 is absent (beyond the anchor, not a gap)**. 2026-11-02 is still absent, as are confirmed values at 2026-10-07 / 10-08 |
| `data/processed/DRC_numerical_data_daily_metadata.json` (md5 `48f8d9127334f33db53a5ee8c2a7b113`) | `github` block: the mirror reaches **2026-12-18** on all four live columns — level with the anchor. **`insp_fallback`: date 2026-12-19, sitrep N°219**, `https://insp.cd/sitrep-n219-mve-bdbv-19-12-2026/`, pdf `…/SitRep_N219_19-12-2026_VF.pdf`, parsed values **cases 71 / deaths 43** — this is the **second-route Saturday** (§3.2). `insp_gap_fallbacks`: **22 → 23**, the new entry being 2026-12-19. `github_parser_conflicts`: **18 → 24**, six new (2026-12-13 … 2026-12-18), all the same N°206 layout change. `national_cumulative_suspected_cases` / `…_under_investigation` still stop at **2026-08-04 / 2026-08-05** |
| `data/processed/outdated_INSP_reports.csv` | Log of superseded INSP sitreps. **Still 5 entries — no new one, for an eleventh consecutive week.** Most recent remains report_date 2026-10-01, N°140, i.e. **78 days** before the anchor |
| `forecasts/underreporting/2026-12-15_full.csv` (md5 `136f94d7e3047c66e8912b8501170095`) | The sibling permanent-undercount estimator's most recent output at run time (the 2026-12-22 file did not yet exist; the code prefers it and falls back). **Used only for the legacy-basis reconciliation (§5) and one context line in §7; it enters no published value.** DRC `underreporting_rate` medians **0.452** (cases), **0.275** (deaths), anchor 2026-12-12, 6 days behind this anchor |
| `forecasts/future_underreporting/2026-12-15_full.csv`, `reasoning/2026-12-15_future-underreporting-full.md`, `reasoning/code/_late_params_2026-12-15.json` | The prior round. Its documented cells and aggregates are the earlier **vintage** for the revision check (§3.9); its floor call, its `w_slow` calls, its `r`, its weekend factors, its horizon-0 bet and its implied cohort sizes are scored in §9 |

Uganda is out of scope: the deliverable is **DRC only**.

**Data quality.** Across all 211 rows: **0 monotonicity violations** on cumulative cases, deaths and
recoveries; **0 ordering violations**. Row coverage over the 42 days before the cohort Sunday is
**42 of 42**; coverage *carrying confirmed values* is **41 of 42**, the one blank being
2026-12-19. Feed staleness at forecast_date is **4 days**, against 3 in each of the previous four runs — the
largest in that recent run, and the direct cause of the thinner frame.

**Weekly totals are differences of cumulative values at the week boundaries**, never sums of daily
increments, so interior gaps cost resolution, never mass.

### 1.2 Method and delay-shape literature (web, public, non-actionable)

Carried from earlier runs in this series; nothing newer at this cutoff bears on the parameters.

* **McGough SF, Johansson MA, Lipsitch M, Menzies NA (2020).** *Nowcasting by Bayesian Smoothing.*
  **PLoS Comput Biol** 16(4):e1007735 — the delay-probability vector β_d over a reporting triangle,
  with occurred-but-not-yet-reported estimated as N_t = Σ_d n_{t,d}. **This is the structure in §4**,
  with β_d supplied from literature + in-repo calibration rather than learned from a reference-time
  triangle (§10.7).
* **Tariq A, Yan P, Bleichrodt A, Chowell G (2025).** *Nowcast-It: A Practical Toolbox for Real-Time
  Adjustment of Reporting Delays in Epidemic Surveillance.* **Viruses** 17(12):1598,
  doi:10.3390/v17121598 — "real-time reports of current disease burden often substantially
  underestimate the number of cases"; on **weekly Ebola data from the DRC** it selected a
  **7-week** delay window. The published warrant for carrying mass out to +5 weeks and beyond.
* **Johnson KE, Tang ML, Tyszka E, et al.** *Baseline nowcasting methods for handling delays in
  epidemiological data.* **Wellcome Open Res** 10:614 (v2, 2026), doi:10.12688/wellcomeopenres.25027.2
  — right-truncation of primary events "can create a misleading impression of declining trends in
  recent data". §3.4 is the direct test; this week it does **not** fire at the daily edge, but the
  *weekly* level argument (§4.2) is the same warning applied to the whole cohort week.
* **Charniga K, Park SW, Akhmetzhanov AR, et al. (2024).** *Best practices for estimating and
  reporting epidemiological delay distributions.* arXiv:2405.08841 — the reason the within-week
  growth `r` is carried explicitly rather than folded into the delay.
* **Beesley LJ, Osthus D, Del Valle SY (2022).** *Addressing delayed case reporting in infectious
  disease forecast modeling.* **PLoS Comput Biol** 18:e1010115 — its counsel against chasing short
  runs of movement in an indirectly identified parameter is why the Little's-law weight is still
  0.40, why the weekend rule is kept again this week, and why the trailing-edge test is retired as
  a driver rather than re-signed every week (§3.4).

**Magnitude benchmarks for a mature DRC EVD response** (carried, unchanged):

| Source | Verbatim estimate |
|---|---|
| Akhmetzhanov et al. (2019), **Epidemics** 27:123–131 | "The mean reporting delay was estimated at **11.6 days (95 % CI 11.3, 11.9)**" |
| Tariq et al. (2019), **Epidemics** 26:128–133 | mean delay fell to **3.3 weeks (95 % CI 2.7–4.2)** by Sept 2018; attacks on health workers "hindered epidemiological surveillance activities, leading to substantial reporting delays" |
| Mizumoto et al. (2019), **Euro Surveill** 24(42):1900588 | **11.02 d (CI 10.28–11.8)**, September 2019 |

Those three agree at **11.0 / 11.6 / 11.9 d**. All derive from **weekly** WHO sitreps and so carry
aggregation lag that INSP's **daily** publication does not. This run: **11.49 d (cases) / 12.97 d
(deaths)** at central parameters (Monte-Carlo medians 11.43 / 12.77), against 11.31 / 12.84 last
run. The case figure sits just inside the benchmark band; the death figure sits above it, which is
the intended consequence of the death `w_slow` of 0.484 (§4.2).

**Note on the Tariq 2019 entry.** It is carried every week as a magnitude benchmark; for a third
week it is also the *mechanism* reference — attacks on health workers and insecurity producing
"substantial reporting delays" is precisely the event documented in §1.3.

### 1.3 Public qualitative context on this outbreak (web) — no figures taken as inputs

* **ECDC, dated update 17 December 2026** —
  <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-17> (retrieved
  2026-12-22). Data as of 16 December; case and death data **up to 15 December**: DRC has reported
  **13 392 confirmed cases, including 6 710 deaths**. That **matches the repository exactly** at
  2026-12-15 (13 392 / 6 710). Eight provinces; **69 of 178 health zones**. **Contact follow-up
  74.4 %** of identified case contacts in the affected provinces — down from 81.6 % on 10 December,
  81.2 % on 3 December and 85.1 % on 26 November, and the lowest of the four. Data are "**under
  continuous review and harmonisation**"; the "gaps in epidemiological information and limited
  follow-up of contacts" mean the outbreak is likely **larger than reported** in cases and affected
  areas; community transmission is ongoing. **This page is the source of the one new parameter
  this week** (§4.2) and of nothing else.
* **ECDC, dated update 10 December 2026** —
  <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-10> (retrieved
  2026-12-22). Re-read this week to fix the comparison point: **contact follow-up 81.6 %**;
  12 956 / 6 445 with data to 8 December; 69 of 178 health zones.
* **ECDC index of dated updates** —
  <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026> (retrieved 2026-12-22). The
  most recent update is **17 December**; data behind it stop at 15 December. ECDC's lag is ~2 days,
  so the independent feed corroborates **cohort day 2 only**; days 3–7 have no independent
  confirmation at this cutoff.
* **Al Jazeera, 18 December 2026** —
  <https://www.aljazeera.com/news/2026/12/18/who-chief-urges-end-to-conflict-complicating-congos-bid-to-beat-ebola>
  (retrieved 2026-12-22). At the population-health / response level: the WHO Director-General, in
  Kinshasa, called for "a pause in hostilities or a truce … in all affected areas"; **four of the
  eight affected provinces are experiencing violence**; **more than 130 attacks on health
  facilities since May**; **MSF reports its Ebola treatment centre in Beni hit by two arson attacks
  on 17 December** — a date **inside the cohort week**; at least **34 000 people displaced in
  November** by ADF violence, **more than 1 000 of them at high risk**; an **IRC survey of 334
  households across five areas of Beni found nearly 45 % had delayed or avoided seeking medical
  care**; Beni and Bunia are hotspots. IRC figures quoted on 18 December (more than 13 300 cases,
  more than 6 600 deaths) are **consistent with** the repository at 2026-12-16/17 and are **not
  used as inputs**.
* **Al Jazeera, 11 December 2026** (carried from the 2026-12-15 run) —
  <https://www.aljazeera.com/news/2026/12/11/dr-congo-ebola-cases-top-13000-as-insecurity-plagues-affected-areas>
  (re-checked 2026-12-22): fighting in Ituri cut **seven health zones** off from humanitarian aid
  for **about two weeks**, during which health workers could not monitor ~1 000 contacts or carry
  out **safe burials**; North Kivu now accounts for more than half of new cases. This is the
  foundation of the carried access increment. **Nothing at this cutoff reports those zones
  reconnected.**
* **Low-confidence context, used nowhere as a parameter.** Search-result summaries (pages **not
  opened**, figures **not re-verified**) report: a **WHO regional press release dated 15 December
  2026** saying security has "dramatically deteriorated" since November 2026 across North Kivu,
  Ituri and Haut-Uélé, with the Director-General asking the UN Security Council for a six-month
  truce; a WHO statement of **6 December** that violence is making containment "nearly impossible";
  and an ECDC line that **435 confirmed cases and 264 deaths** were added between the 10 and 17
  December updates. The last of these is noted only in the agreement check below. None of them
  moves a parameter: the access increment is **held, not raised**, and holding it needs only the
  absence of a restoration report, which the opened 18 December source supplies.

**Agreement check.** The ECDC dated update of 17 December reproduces the repository's cumulative
pair **exactly** at 2026-12-15. One sub-unit disagreement is visible and worth recording: a
search-result summary of the same ECDC page puts the increase since the 10 December update at
**+435 cases / +264 deaths**, where the repository's own cumulative difference 2026-12-08 →
2026-12-15 is **+436 / +265**. That single unit lines up exactly with the only dual-route mismatch
in the repository (2026-12-13, §3.2), where the sitrep's "new today" cell reads 67 / 36 and the
mirror's cumulative difference reads 68 / 37. **The repository's value is the one used**; the
discrepancy is 0.2 % of the week and is recorded, not adjusted for.

---

## 2. Frame

* **Country.** **DRC only.** Eight provinces, **69 of 178 health zones** (ECDC, 17 Dec 2026).
* **forecast_date** = **2026-12-22** (a Tuesday); information cutoff **2026-12-22T00:58Z**.
* **anchor_date** = **2026-12-18**, the latest date on or before the cutoff on which the DRC series
  reports a cumulative confirmed value. **anchor** = cases **13 566**, deaths **6 800** (same row,
  INSP N°218). The feed is **4 days** stale at forecast_date. The 2026-12-19 row carries
  recovered/isolation values but **no confirmed counts**, so it cannot be the anchor — verified in
  the self-check directly against the CSV.
* **current_week_ending** = **2026-12-20**, by the task's definition: *the latest Sunday on or
  before `forecast_date`*. forecast_date is Tuesday 2026-12-22, so that Sunday is 2026-12-20. **The
  anchor does not enter this choice**, and the spec explicitly allows the week to extend past
  `anchor_date`. The week is **not** rolled back to 2026-12-13 to make it complete: (a) the task
  defines `current_week_ending` from `forecast_date`; (b) `horizon_week_ending` must equal
  `current_week_ending + 7k`; (c) rolling back would re-forecast a cohort already published last
  round. The self-check re-derives 2026-12-20 from the calendar.
* **The cohort** is cases with symptom onset, and deaths with date of death, in
  **Mon 2026-12-14 → Sun 2026-12-20**, restricted to those that will eventually be reported as
  confirmed.
* **Observability.** The cumulative counter spans Sun 2026-12-13 → Fri 2026-12-18, so **5 of 7 days
  of flow** are observed by differencing (**288 cases / 165 deaths**), every one a clean single-day
  increment. The cohort **Saturday is observed only by the second route** (§3.2: +71 / +43) and the
  cohort **Sunday is unobserved**. Two consequences, both explicit: the **horizon-0 cut is a bet**
  (§4.4), and the **implied-count block must complete the week** (§4.6, §7). *The published
  fractions do not depend on the completion at all.*
* **Horizon 0** is the last sitrep published *within* the cohort week. If the Sunday report
  (N°220, dated 2026-12-20) exists, the cut is day 6; if not, day 5. §4.4 sets **P(day 6) = 0.98**.
* **Occurrence definition.** Cases = date of symptom onset; deaths = date of death. This is what
  makes horizon 0 large: a case with onset on Sun 2026-12-20 has essentially no chance of appearing
  in a report dated 2026-12-20.
* **Horizons.** +1 = **2026-12-27**, +2 = **2027-01-03**, +3 = **2027-01-10**, +4 = **2027-01-17** —
  verified in code as `current_week_ending` + 7k.

---

## 3. Evidence

All of §3 is produced by `reasoning/code/late_reporting_evidence_2026-12-22.py`, which sets no
parameter and writes `reasoning/code/_late_evidence_2026-12-22.json`.

### 3.1 Weekly report-date totals (differences of cumulative values)

| week ending | cases | deaths | d:c | mean pool | gauge = pool ÷ cases |
|---|---|---|---|---|---|
| 2026-10-04 | 487 | 224 | 0.460 | 841.0 | 1.727 |
| 2026-10-11 | 463 | 233 | 0.503 | 953.1 | 2.059 |
| 2026-10-18 | 486 | 221 | 0.455 | 917.1 | 1.887 |
| 2026-10-25 | 508 | 285 | 0.561 | 1052.8 | 2.073 |
| 2026-11-01 | 472 | 239 | 0.506 | 1004.4 | 2.128 |
| 2026-11-08 | 458 | 228 | 0.498 | 1015.7 | 2.218 |
| 2026-11-15 | 442 | 239 | 0.541 | 1323.3 | 2.994 |
| 2026-11-22 | 454 | 239 | 0.526 | 1950.7 | 4.297 |
| 2026-11-29 | 480 | 250 | 0.521 | 1180.0 | 2.458 |
| 2026-12-06 | 474 | 302 | 0.637 | 1116.4 | 2.355 |
| **2026-12-13** | **438** | **251** | **0.573** | 1069.7 | 2.442 |
| 2026-12-20 (cohort) | — (see below) | — | — | 1077.0 | — |

The row that matters most for scoring is the **now-complete** week ending 2026-12-13: **438 / 251**,
d:c **0.573**. Last week only its Mon–Sat block (370 / 214, d:c 0.578) was visible. The complete
week **confirms** that the early-December death spike has normalised: 0.637 → 0.573.

**Like-for-like blocks.** The cohort week is 5/7 in the CSV and 6/7 with the second route, so both
views are shown:

| | 11-15 | 11-22 | 11-29 | 12-06 | 12-13 | **12-20 (cohort)** |
|---|---|---|---|---|---|---|
| Mon–Fri cases | 326 | 330 | 368 | 302 | 318 | **288** (−12.6 % vs the previous four blocks' mean 329.5) |
| Mon–Fri deaths | 178 | 182 | 193 | 207 | 191 | **165** (−14.6 % vs their mean 193.3) |
| Mon–Fri d:c | 0.546 | 0.552 | 0.524 | 0.685 | 0.601 | **0.573** |
| Mon–Sat cases | 386 | 389 | 432 | 392 | 370 | **359**† (−9.3 % vs mean 395.8) |
| Mon–Sat deaths | 214 | 217 | 224 | 250 | 214 | **208**† (−8.1 % vs mean 226.3) |
| Mon–Sat d:c | 0.554 | 0.558 | 0.519 | 0.638 | 0.578 | **0.579**† |

† includes the **second-route Saturday** (+71 / +43).

**Cohort-week daily increments** (Mon 2026-12-14 → Sat 2026-12-19; Sunday unobserved):

| date | dow | cases | deaths | pool | recovered |
|---|---|---|---|---|---|
| 2026-12-14 | Mon | +68 | +43 | 1104 | 3760 |
| 2026-12-15 | Tue | +46 | +32 | 1135 | 3782 |
| 2026-12-16 | Wed | +53 | +31 | 1135 | 3790 |
| 2026-12-17 | Thu | +48 | +26 | 1143 | 3805 |
| **2026-12-18** | **Fri (anchor)** | **+73** | **+33** | 1036 | 3815 |
| 2026-12-19 | Sat | **+71**† | **+43**† | 909 | 3849 |
| 2026-12-20 | Sun | — | — | — | — |

### 3.2 The second route, and the one visible restatement

`github_parser_conflicts` went **18 → 24**: one new entry for each day 2026-12-13 … 2026-12-18.
Every one has the shape first documented last week — since N°206 the grid cell the parser reads
carries the **day's new count** rather than the cumulative total — and the evidence script
reconciles each against the mirror's own daily increment:

| date | sitrep | pdf | parser cases / deaths | mirror's daily increment |
|---|---|---|---|---|
| 2026-12-13 | N°213 | `SitRep_N213_13-12-2026_VF.pdf` | 67 / 36 | **68 / 37** ← the only mismatch |
| 2026-12-14 | N°214 | `SitRep_N214_14-12-2026_VF.pdf` | 68 / 43 | 68 / 43 |
| 2026-12-15 | N°215 | `SitRep_N215_15-12-2026_VF.pdf` | 46 / 32 | 46 / 32 |
| 2026-12-16 | N°216 | `SitRep_N216_16-12-2026_VF.pdf` | 53 / 31 | 53 / 31 |
| 2026-12-17 | N°217 | `SitRep_N217_17-12-2026-1.pdf` | 48 / 26 | 48 / 26 |
| 2026-12-18 | N°218 | `SitRep_N218_18-12-2026_VF.pdf` | 73 / 33 | 73 / 33 |

Over all **13** days where both routes exist (2026-12-06 … 2026-12-18), **12** match exactly on
both metrics; the total residual is **+1 case and +1 death** against parser sums of **807 / 467**,
i.e. **+0.12 % / +0.21 %**. That single unit is a **directly observed restatement**: on 2026-12-13
the cumulative total rose by one more than the day's "new" cell. It is the only same-instrument
revision visible anywhere in the series, and it is what the ECDC provincial sums also appear to
reflect (§1.3). **It says nothing about occurrence-date backfill** — both routes are report-date
quantities — but it does bound *visible* restatement of the published totals at about a tenth of a
percent over a fortnight, which is why the data-hygiene channels are treated as clean in §4.2.

**The second-route Saturday.** `insp_fallback` for 2026-12-19 records sitrep **N°219**
(`https://insp.cd/sitrep-n219-mve-bdbv-19-12-2026/`,
`…/SitRep_N219_19-12-2026_VF.pdf`) with values cases **71**, deaths **43**, recovered 3 849, pool
909. The recovered and pool values were ingested; the confirmed values were not, because under the
new layout they are daily increments and the combiner needs cumulative totals. Given the 12/13
exact-match record above, **71 / 43 is treated as Saturday's reported increment**, labelled
second-route everywhere it is used. It enters the trend views, the Mon–Sat blocks, the Mon–Sat
gauge and the implied-count completion. It does **not** enter any published fraction except through
`r`, which is drawn over a wide band in any case (§4.3, §4.7).

### 3.3 Day-of-week factors

Estimated on the complete weeks before the cohort week (weeks ending 2026-10-11 … 2026-12-13;
n = 8, and n = 7 excluding the congested week to 2026-11-22):

| | Mon | Tue | Wed | Thu | Fri | Sat | Sun |
|---|---|---|---|---|---|---|---|
| cases, all | 1.011 | 1.050 | 1.073 | 0.972 | **0.881** | 0.941 | 1.071 |
| cases, excl. 11-22 | 0.997 | 0.960 | 1.079 | 1.016 | **0.921** | 0.945 | 1.081 |
| deaths, all | 1.006 | 1.056 | 1.108 | 1.042 | **0.903** | 0.954 | 0.930 |
| deaths, excl. 11-22 | 0.995 | 1.006 | 1.111 | 1.036 | **0.936** | 0.943 | 0.971 |

There is **no weekend deficit at all** — Saturday ≈ 0.94, Sunday ≈ 1.07 for cases. That is the main
in-repo reason the end-of-year term (§4.5) is kept small.

### 3.4 Dispersion and the trailing edge — the test is retired as a driver

Mon–Fri dispersion (five single days, like-for-like):

| week ending | cases | CV | deaths | CV |
|---|---|---|---|---|
| 2026-11-15 | 52, 72, 83, 57, 62 | 0.170 | 33, 46, 38, 34, 27 | 0.176 |
| 2026-11-22 | 72, 109, 67, 43, 39 | 0.380 | 37, 48, 37, 37, 23 | 0.218 |
| 2026-11-29 | 69, 66, 68, 87, 78 | 0.107 | 35, 37, 39, 35, 47 | 0.115 |
| 2026-12-06 | 60, 58, 66, 67, 51 | 0.096 | 40, 40, 47, 49, 31 | 0.153 |
| 2026-12-13 | 48, 68, 81, 68, 53 | 0.186 | 32, 29, 50, 50, 30 | **0.253** |
| **2026-12-20** | 68, 46, 53, 48, 73 | **0.189** | 43, 32, 31, 26, 33 | **0.168** |

Case CV is essentially unchanged (0.186 → 0.189); **death CV falls sharply, 0.253 → 0.168** (3rd lowest
of the six blocks tabulated), i.e. the death-side irregularity that supported last week's argument has gone.

**Trailing edge** of the cohort block against its own day-of-week expectation (the implied week mean
is taken from the observed Mon–Fri block, so the missing days cannot contaminate it):

| metric | dow set | week mean | Thu+Fri | **Fri (= anchor)** | **Sat (second route)** |
|---|---|---|---|---|---|
| cases | all weeks | 57.75/d | exp 107.0, obs 121 → **+13.1 %** | exp 50.9, obs 73 → **+43.5 %** | exp 54.3, obs 71 → **+30.7 %** |
| cases | excl. congested | 57.91/d | exp 112.2, obs 121 → +7.9 % | exp 53.3, obs 73 → **+36.9 %** | exp 54.7, obs 71 → **+29.7 %** |
| deaths | all weeks | 32.26/d | exp 62.7, obs 59 → −6.0 % | exp 29.1, obs 33 → **+13.3 %** | exp 30.8, obs 43 → **+39.7 %** |
| deaths | excl. congested | 32.45/d | exp 64.0, obs 59 → −7.8 % | exp 30.4, obs 33 → **+8.6 %** | exp 30.6, obs 43 → **+40.5 %** |

**The sign has reversed again.** Anchor-day readings over three runs: **+33.4 % / +31.2 %**
(2026-12-08) → **−21.1 % / −40.3 %** (2026-12-15) → **+43.5 % / +13.3 %** (2026-12-22). Three
reversals at ±20–40 % amplitude, on a one-day sample, is noise. From this run the test is
**reported but not priced**: a reading moves a parameter only if it persists for two consecutive
weeks in the same direction. The practical consequence is that this week's thick edge is **not**
used to talk `w_slow` down, just as last week's thin edge should have carried less weight than it
did (§9).

### 3.5 Lumpy-backfill detector (ratio ≥ 2.0× trailing-7-day median **and** excess ≥ 30)

| metric | 4-week window | 8-week window | cohort's largest day |
|---|---|---|---|
| cases | 0 / 1804 = **0.00 %** | 0 / 3554 = **0.00 %** | Fri 2026-12-18 **+73** vs trailing median 53 → ratio 1.377 (fail), excess +20 (fail) → **no flag** |
| deaths | 0 / 1025 = **0.00 %** | 0 / 1925 = **0.00 %** | Mon 2026-12-14 **+43** vs median 32 → ratio 1.344 (fail), excess +11 (fail) → **no flag** |

Clean on both legs for a second consecutive week. The 314-death Ituri batch of 2026-10-30 remains
unabsorbed as a lump at **49 days**: the largest single-day death increment since is still 52
(2026-12-06).

### 3.6 The congestion gauge (Little's law, W = L/λ) — reverted above 1

Against the **pre-episode** week ending 2026-11-15, same three windows as every run since 2026-12-01:

| window | pool then → now | confirmations then → now | multiplier |
|---|---|---|---|
| Mon–Fri | 1180.2 → 1110.6 (−5.9 %) | 326 → 288 (−11.7 %) | **1.065** |
| Tue–Fri | 1312.5 → 1112.2 (−15.3 %) | 274 → 220 (−19.7 %) | **1.055** |
| Mon–Sat (second route) | 1263.7 → 1077.0 (−14.8 %) | 386 → 359 (−7.0 %) | **0.916** |

Mean **1.012** (last week 0.876; the week before 0.984). The same gauge against every available
baseline:

| baseline week | Mon–Fri | Mon–Sat (second route) |
|---|---|---|
| 2026-12-13 | 1.156 | 1.043 |
| 2026-12-06 | 0.999 | 1.031 |
| 2026-11-29 | 1.214 | 1.100 |
| 2026-11-22 (congested) | **0.682** | **0.607** |
| 2026-11-15 (pre-episode) | 1.065 | 0.916 |
| 2026-11-08 | 1.296 | 1.135 |
| 2026-11-01 | 1.341 | 1.207 |
| 2026-10-25 | 1.177 | 1.174 |
| 2026-10-18 | 1.476 | 1.277 |
| 2026-10-11 | 1.241 | 1.168 |
| 2026-10-04 | **1.508** | **1.544** |

The six clean pre-congestion baselines (2026-10-04 … 2026-11-08) average **1.340** (Mon–Fri) /
**1.251** (Mon–Sat). The spread across baselines, 0.607–1.544, is as wide as last week's: the gauge
still constrains **direction at best** (§10.6).

**The suspect pool inside the cohort week** is 1104 → 1135 → 1135 → 1143 → 1036 → 909, CV 0.077,
largest one-day fall **−127**. The two-day fall of −234 (−20.5 %) at the edge is the sharpest since
the post-congestion unwind of 2026-11-23. Only **9 days since 1 October** have carried a lower pool,
so 909 is low but not unprecedented. A falling pool with falling confirmations is ambiguous: it is
either a faster pipeline (fewer suspects waiting) or a **narrower alert net** (fewer suspects
registered at all, which is what blocked access and a burned treatment centre would produce).
`national_suspected_cases_under_investigation` has been frozen since 2026-08-05 — **135 days** — so
the two cannot be separated here (§10.5).

### 3.7 Death-attribution signals — the level signal has gone negative

| | 11-15 | 11-22 | 11-29 | 12-06 | 12-13 | **12-20** |
|---|---|---|---|---|---|---|
| Mon–Fri d:c | 0.546 | 0.552 | 0.524 | **0.685** | 0.601 | **0.573** |
| recoveries Mon–Fri /day | 23.6 | 26.2 | 21.0 | 28.8 | 20.6 | **17.2** |

Cumulative series anchored on the anchor weekday (Fridays):

| | 11-13 | 11-20 | 11-27 | 12-04 | 12-11 | **12-18** |
|---|---|---|---|---|---|---|
| cumulative CFR | 0.4889 | 0.4910 | 0.4917 | 0.4964 | 0.4997 | **0.5013** |
| CFR drift /day | +0.000209 | +0.000303 | +0.000098 | +0.000682 | +0.000464 | **+0.000222** |
| resolved-outcome CFR | 0.6432 | 0.6406 | 0.6401 | 0.6382 | 0.6390 | **0.6406** |
| unresolved share | 0.2399 | 0.2335 | 0.2319 | 0.2221 | 0.2180 | **0.2175** |

**Arithmetic on the excess.** At the *previous* week's Mon–Fri d:c (0.601) the cohort's 288 cases
imply 173.1 deaths; 165 were reported — a **deficit of −8.1**. At the previous four weeks' mean
Mon–Fri d:c (0.591) they imply 170.1 — a deficit of **−5.1**. The same two calculations gave
**+46.6 / +40.4** in the 2026-12-08 run and **−22.1 / +4.1** in the 2026-12-15 run. **The level signal that drove the
2026-12-08 increment is now fully spent and slightly negative.**

What has *not* reverted: outcome ascertainment is **slowing**. Recoveries have fallen 28.8 → 20.6 →
**17.2** per day over three weeks, the unresolved share has stopped falling (−0.0101, −0.0030,
**−0.0005**), and the resolved-outcome CFR has ticked back up (0.6382 → 0.6390 → **0.6406**). A
cohort whose outcomes are assigned more slowly is a cohort whose deaths are attributed more slowly.
That is the one in-repo death-side signal still pointing up.

### 3.8 Cadence, parser, provenance, re-issues

* Mirror latest date **2026-12-18** on all four live columns — level with the anchor.
* Anchor sitrep **N°218 (2026-12-18)**, pdf `SitRep_N218_18-12-2026_VF.pdf` — not a `corrigé`.
* **Sitrep numbering is daily and unbroken through the cohort Saturday**: N°214 = 12-14 … **N°219 =
  12-19**, six numbers for six days — the **72nd** consecutive daily report since N°148 =
  2026-10-09 (219 − 148 = 71 numbers over 71 days).
* `insp_gap_fallbacks` **22 → 23**, the new entry being 2026-12-19 — the mechanism that preserved
  the second-route Saturday.
* `outdated_INSP_reports.csv` **5 entries, unchanged for an eleventh week**, last report_date
  2026-10-01 (**78 days** before the anchor).
* **Twelve consecutive Sundays** before the cohort Sunday carry confirmed values; **eleven of the
  twelve Saturdays** do (the exception is 2026-12-19).
* One cohort-week **re-upload** (`SitRep_N217_17-12-2026-1.pdf`, no `_VF` suffix) and **no
  `corrigé`** inside the cohort week. The last `corrigé` was N°211 of 2026-12-11.
* Daily **row** coverage over the 42 days before the cohort Sunday: **42/42**; carrying confirmed
  values: **41/42**.

### 3.9 Revision triangle against the 2026-12-15 vintage

**48 cells** re-checked — cumulative cases, deaths, recoveries and pool for 2026-12-06 … 2026-12-12,
the ten weekly case and death totals the previous write-up tabulated, and the five Mon–Sat case and
death blocks — **0 restatements**. This is the **eleventh consecutive clean vintage step**. The
three historical gaps (2026-10-07, 2026-10-08, 2026-11-02) remain absent and were not back-filled.
The only restatement found anywhere this week is the +1/+1 of 2026-12-13, which is visible **only**
because two extraction routes exist (§3.2) — it is not a vintage-to-vintage change.

### 3.10 Trend views for the parameter `r`

| view | cases | deaths |
|---|---|---|
| Mon–Fri like-for-like | 288/318 = **0.906** | 165/191 = 0.864 |
| Mon–Sat like-for-like (second route) | 359/370 = **0.970** | 208/214 = 0.972 |
| two weeks, Mon–Fri | (288/302)^½ = **0.977** | 0.893 |
| Mon–Fri vs the previous four Mon–Fri blocks' mean | **0.874** | 0.854 |
| four complete weeks on the previous four, per week | **0.995** | 1.013 |
| **mean of the five** | **0.944** | 0.919 |

A sixth view exists only this week, because the second route completes six days: the cohort week
**completed** with the Sunday factor is ≈ **421** cases against **438** for the complete week ending
2026-12-13 — a ratio of **0.961**.

### 3.11 Holiday check (in-repo)

Two DRC public holidays fall inside the series and can be tested against their neighbouring days:

| holiday | date | cases on the day vs neighbours | deaths on the day vs neighbours |
|---|---|---|---|
| Independence Day† | Tue 2026-06-30 | 73 vs mean 40.7 → **+79.5 %** | 39 vs 18.0 → +116.7 % |
| Parents' Day | Sat 2026-08-01 | 74 vs 73.5 → **+0.7 %** | 36 vs 44.5 → −19.1 % |

† the three days *before* Independence Day are absent from the early series, so that row's
neighbour set is trailing-only and it is weak evidence on its own; Parents' Day has neighbours on
both sides.

**No holiday dip is detectable in either case**, and §3.3 shows no weekend deficit either. This is
the evidence that keeps the end-of-year term small (§4.5).

---

## 4. Model and parameters

Structure, per metric, over events that are **ever** reported:

> delay ~ (1 − w_slow) · Gamma(mean μ₁, CV c₁) + w_slow · Gamma(mean μ₂, CV c₂)

plus a report-availability grid (§4.4) and, new this week, an end-of-year term on the catch-up weeks
(§4.5). Onset days within the week are weighted by the within-week growth `r`. Every parameter is
drawn — **400 000 Monte-Carlo draws, seed 20261222** — so the published intervals are genuine delay
uncertainty, not Poisson noise.

| | DRC cases | DRC deaths |
|---|---|---|
| μ₁ (median, 90 %) | **8.2 d (6.4–12.8)** *held* | **5.9 d (4.6–9.2)** *held* |
| c₁ | 0.65 *held* | 0.70 *held* |
| μ₂ (median, 90 %) | 24.0 d (15.0–36.0) *held* | 20.5 d (13.0–31.5) *held* |
| c₂ | 0.50 *held* | 0.55 *held* |
| **w_slow (mean, sd)** | **0.208 (0.112)** ← 0.197 (0.108) | **0.484 (0.160)** ← 0.475 (0.160) |
| report availability | daily; horizon-0 cut day **6 with P = 0.98**, day 5 with P = 0.02; lag U(0.5, 2.0) d | same |
| **end-of-year term** | cut at **+1 and +2** reduced by **U(0, 1.0) d** | same |
| within-week growth r | **0.95 (0.85–1.05)** ← 0.96 (0.86–1.06) | same (shared, case-led) |
| **implied mean delay** | **11.49 d** (MC median 11.43, 90 % 7.93–16.94) ← 11.31 | **12.97 d** (MC median 12.77, 90 % 8.26–20.66) ← 12.84 |
| **denominator** | **eventually-reported cohort** (no `w_never` factor) | same |

### 4.1 μ₁ — held, and this time the gauge, not the floor, is what holds it

`MU1_MULT = max(FLOOR, 1 + LITTLE_WEIGHT × (LITTLE_RATIO − 1))` with
`LITTLE_RATIO = mean(1.065, 1.055, 0.916) = 1.0120`, `LITTLE_WEIGHT = 0.40`, `FLOOR = 1.00`.
Unfloored this gives **1.0048**; the floor does **not** bind, so **MU1_MULT = 1.0048** and
μ₁ = 8.2 × 1.0048 = 8.24 → **8.2 d** (cases), 5.9 × 1.0048 = 5.93 → **5.9 d** (deaths) at the one
decimal the series publishes.

**This is the first time in four runs that the floor is idle, and it vindicates the 2026-12-15
decision.** That run reconsidered the floor after a second sub-1 reading and held it, on the
argument that the sub-1 value was a property of the 2026-11-15 baseline (whose pool was already
elevated at 1263.7 Mon–Sat against ~1010–1050 in late October) rather than of the pipeline. One week
later the same gauge, same code, same baseline reads **1.012**. Had the floor been relaxed last week
to the unfloored 0.9505, μ₁ would have been cut to 7.79 d and would now have to be put back.

The weight stays at **0.40** (fifth run) and the **band is held** at 6.4–12.8 (cases) / 4.6–9.2
(deaths): it spans the most adverse single window at full weight (8.2 × 0.916 = **7.51**;
5.9 × 0.916 = 5.40) and the clean-baseline reading at full weight (8.2 × 1.340 = **10.99**;
5.9 × 1.340 = 7.91) with margin on both sides. §4.8 prices the whole μ₁ call at **0.925–0.954** on
the case headline.

### 4.2 w_slow — one new increment, one carried, one residual unwind

**(a) The contact-follow-up increment — new, and the week's only new parameter.**

```
CFU_DROP        = 0.816 - 0.744 = 0.072   ECDC 10 Dec -> 17 Dec, share of identified
                                          contacts under follow-up
CFU_PASSTHROUGH = 0.25                    share of that fall that converts into
                                          slow-pathway DETECTION of this week's cohort
CFU_CREDIBILITY = 0.60                    the series bounces; one week's fall can reverse
CFU_WSLOW_DELTA = 0.072 x 0.25 x 0.60 = 0.011
```

* **`CFU_DROP = 0.072`** is read off two dated ECDC pages (§1.3), 10 and 17 December. The 17
  December value, 74.4 %, is based on data to 15/16 December — i.e. it describes the cohort week.
* **`CFU_PASSTHROUGH = 0.25`.** The indicator is a share of **contacts**, not of cases. A full
  passthrough would say that every contact lost from follow-up becomes a case detected on the slow
  pathway, which cannot be right: most new cases already arise **outside** known contact lists
  (Africa CDC, 15 November 2026, carried), so the marginal effect on the *case* mix is a fraction of
  the headline move. A quarter is taken.
* **`CFU_CREDIBILITY = 0.60`.** The four-point series is 85.1 → 81.2 → 81.6 → 74.4: it has already
  reversed once. Three-fifths goes into the centre; the rest widens the sd.

**(b) The access / insecurity increment — carried unchanged at +0.025.** Its three factors
(`0.10 × 0.50 × 0.50`) are exactly those built on 2026-12-15. Holding rather than raising or
unwinding is the defensible call:

* *Not unwound*, because nothing at this cutoff reports the seven Ituri zones reconnected, and the
  opened 18 December source describes insecurity **spreading rather than easing**: four of eight
  affected provinces in violence, >130 attacks on health facilities since May, and an Ebola
  treatment centre in Beni burned **on 17 December, inside the cohort week**. Care-seeking
  avoidance is now measured at the population level (IRC: ~45 % of 334 Beni households delayed or
  avoided care).
* *Not raised*, because every element of it remains uncorroborated in the repository, which carries
  no sub-national breakdown, and because the 15 December WHO item that would most support a rise
  was **not opened** and is treated as low-confidence context (§1.3).

**Cases: 0.197 → 0.208 (+0.011), sd 0.108 → 0.112.** The sd carries `CFU_PASSTHROUGH`: at 0.10 the
increment would be +0.004, at 0.50 +0.022 (§4.8).

*Also for the rise, beyond the two increments:* the reported case flow is falling faster than the
d:c ratio or the suspect pool suggest it should (Mon–Fri 288, **−12.6 %** on the previous four
blocks, against a pool that is **up** 4.7 % week-on-week) — the Johnson et al. warning about a
"misleading impression of declining trends", applied at weekly rather than daily resolution.

*Against a larger rise — every data-hygiene channel is clean:* dump detector **0.0 %** at both 4 and
8 weeks on both metrics, with the cohort's largest day failing **both** legs; **eleventh**
consecutive clean vintage step (48 cells, 0 restatements); `outdated_INSP_reports.csv` unchanged for
an eleventh week; no `corrigé` in the cohort week; the dual-route reconciliation exact on 12 of 13
days with a total residual of +1/+1; and ECDC's 17 December update matching the repository exactly
at 2026-12-15. **The thick trailing edge is deliberately not counted here** (§3.4).

**(c) Deaths: 0.475 → 0.484 (+0.011 CFU, −0.002 residual d:c unwind), sd held at 0.160.**

The death weight decomposes as `0.448 (structural) + 0.027 (d:c spike, 2026-12-08) − 0.025 (first
unwind, 2026-12-15) + 0.025 (access) = 0.475`. Only **+0.002** of the spike-driven increment
survived into last week's value, and this week the level signal is **negative** (excess −5.1 against
the previous four blocks' mean d:c, after +40.4 and +4.1), so that residual is unwound in full.
Against it, the CFU increment applies at least as strongly to deaths as to cases: an unmonitored
contact who dies at home is confirmed post-mortem and attributed retrospectively.

* **Up legs:** the contact-follow-up collapse; safe burials halted in the cut-off zones (11 Dec);
  the Beni treatment-centre arson of 17 December and the measured care-avoidance behind it; 34 000
  displaced in November; the structural floor (WHO DON622: 63.7 % of recent deaths occurring in
  communities); and the one in-repo signal still pointing up — **outcome ascertainment is slowing**
  (recoveries 28.8 → 20.6 → 17.2/day; unresolved share −0.0101 → −0.0030 → −0.0005;
  resolved-outcome CFR 0.6382 → 0.6390 → 0.6406).
* **Down legs:** the d:c excess is now −5.1 / −8.1; Mon–Fri death dispersion CV 0.253 → **0.168** (3rd lowest of six);
  the CFR drift has halved (+0.000464 → +0.000222/day); and the death trailing edge is thick
  (though §3.4 declines to price it).

**sd held at 0.160.** Last week's width carried two opposing legs of similar size; this week it
carries `CFU_PASSTHROUGH` and the open question of whether the d:c normalisation is complete or
merely paused. §4.8 prices the death `w_slow` over 0.448–0.550 at **0.903–0.921** on the headline.

**μ₂ and both c's are held for a sixth run.** Neither the contact-follow-up fall nor the access
situation says anything about *how long* the slow pathway is, only how much mass travels it; that
ambiguity belongs in `w_slow`'s sd, not in μ₂.

### 4.3 Within-week growth `r`

`r` moves **0.96 → 0.95**, band **0.85–1.05** (from 0.86–1.06).

The five case views (§3.10) are 0.906, 0.970, 0.977, 0.874, 0.995 — mean **0.944** — and the
sixth, completed-week view is **0.961**. 0.95 sits between them. The band's upper tail still matters
more than the lower: if deteriorating access and contact follow-up are suppressing *reporting*, part
of the apparent decline is an artefact and the true `r` is nearer 1; 1.05 carries that. 0.85 carries
a decline steeper than any single view.

**`r` is shared and case-led**, as in every earlier run. The death views read 0.854–1.013 this week;
reading the death *report-date* movement as occurrence growth would double-count it against the
`w_slow` argument in §4.2. It is counted once, as delay.

§4.8 shows the whole `r` band is worth **0.0047 (cases) / 0.0053 (deaths)** on the headline.

### 4.4 Report availability and the horizon-0 cut

Day 0 = Mon 2026-12-14. The report closing week +k has data cut `6 + 7k − L − H_k` with
`L ~ U(0.5, 2.0)` days, so for k ≥ 1 the cuts are ≈11.75, 18.75, 25.75, 32.75 before the end-of-year
term.

For **k = 0 the closing report is not observed**: `anchor_date` = 2026-12-18 is two days short of
`current_week_ending` = 2026-12-20. **`P_CUT = {6: 0.98, 5: 0.02}` — held**, on four grounds:

* **sitrep numbering is daily and unbroken through the cohort Saturday** — N°214 = 12-14 →
  **N°219 = 12-19**, i.e. **72 consecutive daily reports** since N°148 = 2026-10-09. Crucially, the
  Saturday report **is** evidenced (via `insp_fallback`), so the gap in the CSV is an ingestion
  gap, not a publication gap;
* **twelve consecutive Sundays** before the cohort Sunday carry confirmed values;
* daily **row** coverage is 42/42 over the six weeks before the cohort Sunday;
* the **seven** earlier horizon-0 bets in this series (0.93, 0.96, 0.97, 0.975, 0.965, 0.975, 0.98)
  have **all** resolved correctly — including last week's: **N°213 dated 2026-12-13 exists** and is
  in the repository (§3.2).

It is **not raised above 0.98** despite that record, because 2026-12-19 showed for the first time
since 2026-10-08 that a published sitrep can fail to reach the series' confirmed columns. The
published quantity is what INSP **reports**, not what the mirror ingests — so that failure does not
by itself lower P(day 6) — but it is a reminder that the chain has more than one link.

§4.8 prices the exposure: a day-5 cut would put the headline at **0.958 (cases) / 0.946 (deaths)**
against the published 0.925 / 0.909, so the whole bet is worth **+0.0006 / +0.0008** against the
degenerate day-6 cut at P = 0.98, and **+0.0023 / +0.0028** at a weaker P = 0.93.

The publication lag `L ~ U(0.5, 2.0)` is **held**: it is INSP's *internal* data cut inside the
report, which the feed cannot show whatever its staleness.

### 4.5 The end-of-year term — new, small, and confined to the catch-up weeks

Horizon +1 (week ending **2026-12-27**) contains Christmas Day (Friday 25 December) and the weekend
after it; horizon +2 (ending **2027-01-03**) contains New Year's Day. Catch-up reporting — chasing,
confirming and entering events that occurred in the cohort week — plausibly slows across those two
weeks. It is implemented as a reduction of the **effective data cut at k = 1 and k = 2 only**:

```
HOLIDAY_SHIFT_DAYS ~ U(0, HOLIDAY_SHIFT_MAX),  HOLIDAY_SHIFT_MAX = 1.0 d
cut_k -> cut_k - HOLIDAY_SHIFT_DAYS   for k in {1, 2}
```

so the central effect is **half a day of lost catch-up in each holiday week**, and the cohort is
assumed to have caught up by +3. Mechanically this moves mass from +1/+2 into +3/+4 and leaves
horizon 0 **exactly** unchanged — confirmed in §4.8, where turning the term off changes
`unreported_this_week` by 0.0000 on both metrics while moving case `late₊₁` from 0.389 to 0.419.

It is kept small, and one-sided-small, for three reasons, all stated:

1. **No weekend deficit exists in this feed at all** (§3.3: Saturday 0.94, Sunday 1.07 for cases).
   INSP has published on every weekend day of the series.
2. **Neither testable DRC public holiday shows a dip** (§3.11).
3. **There is a counter-effect of unknown size.** ECDC describes the DRC data as "under continuous
   review and harmonisation", and end-of-year harmonisation exercises tend to **release** backlog
   rather than hold it — which would move mass the other way. The two effects are not separable
   here, which is why the term is capped at one day and drawn from zero.

This is a judgment call with no in-repo support; §4.8 prices it at 0 / 1.0 / 1.5 days.

### 4.6 The weekend completion rule — kept, with a stated trigger

The Sunday factor is needed only to complete the cohort week for the **implied-count** block (§7);
the Saturday factor is not needed at all this week, because the second route observes it. The rule
is unchanged: `1 + 0.75 × (median of all observations − 1)` → **1.033 (cases) / 0.912 (deaths)**,
from 1.002 / 0.958. (Observed Sunday medians 1.044 / 0.882 over n = 8; ranges 0.700–1.397 and
0.644–1.299.)

The rule has now **under-predicted the Sunday twice in a row** — by −21.5 % / −27.1 % on 2026-11-29
and by **−7.8 % / −7.2 %** on 2026-12-13 (realised factors 1.087 / 1.032). Following Beesley et al.,
a two-observation run is not re-based; the shrinkage toward 1 is what makes the rule robust to the
observed 0.70–1.40 spread. **But the trigger is now written down: a third consecutive
under-prediction in the same direction should move the shrink factor from 0.75 toward 1.0**, which
would have given 1.044 / 0.882 this week. §7 shows both.

### 4.7 Resulting weekly PMF and the mapping to the published quantities

q_j = P(an occurrence-week event is *first* reported in report-week j), at central parameters,
**over events that are ever reported**:

| j (weeks after the occurrence week) | 0 | +1 | +2 | +3 | +4 | +5 | +6 | +7 |
|---|---|---|---|---|---|---|---|---|
| DRC **cases** q_j | **0.076** | 0.391 | 0.290 | 0.127 | 0.055 | 0.030 | 0.016 | 0.008 |
| *(2026-12-15 params, same denominator)* | *0.077* | *0.425* | *0.274* | *0.113* | *0.053* | *0.028* | | |
| DRC **deaths** q_j | **0.093** | 0.347 | 0.236 | 0.149 | 0.084 | 0.047 | 0.024 | 0.011 |
| *(2026-12-15 params, same denominator)* | *0.094* | *0.374* | *0.225* | *0.135* | *0.083* | *0.046* | | |

Both PMFs move mass out of q₁ into q₂ and q₃ — that is the end-of-year term plus the heavier slow
pathway, in that order of size.

**Mapping.** With C_k = the cumulative fraction of the week's **eventually-reported** events reported
by the end of week +k:

* `unreported_this_week` (horizon 0) = **1 − C₀**
* `late_report_fraction` (+k) = **C_k − C_{k−1}**
* `still_unreported_fraction` (+k) = **1 − C_k**

These identities hold **exactly on every one of the 400 000 sample paths** (the code cumulates C
pathwise with `np.maximum.accumulate`; the self-check re-derives the model independently on a fresh
seed, **including the horizon-0 cut mixture and the end-of-year term**, and measures the maximum
pathwise error at **< 1 × 10⁻⁹** on both metrics and both identities). The published columns are the
**marginal quantiles** of each quantity across those paths. Because C_k is non-decreasing in k
pathwise, the marginal quantiles inherit both required properties at *every* level — verified on all
19 quantile columns (§11).

Monte-Carlo C_k medians:

| | C₀ | C₁ | C₂ | C₃ | C₄ |
|---|---|---|---|---|---|
| DRC cases | 0.075 | 0.466 | 0.761 | 0.891 | 0.946 |
| DRC deaths | 0.091 | 0.442 | 0.688 | 0.836 | 0.916 |

*Sanity.* Central-parameter q₀ = 0.076 (cases) against a realised median C₀ of 0.075; deaths 0.093
against 0.091.

**Why the medians satisfy the identities only approximately.** median(1 − C₀) and median(1 − C₄) are
exact, but the median of a sum of increments is not the sum of their medians. Cases:
median(C₄) − median(C₀) = 0.946 − 0.075 = **0.871** against the four published `late_report_fraction`
medians summing to 0.389 + 0.288 + 0.125 + 0.052 = **0.854** — a gap of **0.017**. Deaths:
0.916 − 0.091 = 0.825 against 0.348 + 0.234 + 0.141 + 0.077 = 0.800, a gap of **0.025**. Worst
per-horizon gaps, measured on the independent re-implementation: **0.0168 (cases) / 0.0255
(deaths)**, against the self-check tolerance of 0.030.

### 4.8 Sensitivity of the published quantities

All variants share one RNG stream, so their absolute level sits a little off the published medians;
**the differences are the meaningful part.**

| variant | cases `unrep` | deaths `unrep` |
|---|---|---|
| r = 0.85 | 0.9220 | 0.9066 |
| **r = 0.95 (published)** | **0.9245** | **0.9094** |
| r = 1.05 | 0.9267 | 0.9119 |
| cut = day 6 (Sunday report exists) | 0.9240 | 0.9087 |
| cut = day 5 (Sunday report missing) | 0.9576 | 0.9455 |
| **published 0.98 / 0.02 cut mixture** | **0.9246** | **0.9095** |
| a weaker 0.93 / 0.07 bet | 0.9263 | 0.9115 |

**The end-of-year term** (headline untouched; the shape is the whole effect):

| variant | cases `late₊₁` | deaths `late₊₁` | cases `unrep` | deaths `unrep` |
|---|---|---|---|---|
| term OFF | 0.419 | 0.372 | 0.9246 | 0.9095 |
| **published, U(0, 1.0) d** | **0.389** | **0.348** | **0.9246** | **0.9095** |
| term × 1.5, U(0, 1.5) d | 0.373 | 0.336 | 0.9246 | 0.9095 |

**The μ₁ rule, including the baseline question:**

| weight / floor | multiplier | μ₁ cases / deaths | cases `unrep` / `still₊₄` | deaths `unrep` / `still₊₄` |
|---|---|---|---|---|
| w = 0.00 (no move) | 1.0000 | 8.20 / 5.90 | 0.9245 / 0.0537 | 0.9095 / 0.0843 |
| **w = 0.40, floor 1.00 (published)** | **1.0048** | **8.24 / 5.93** | **0.9251 / 0.0539** | **0.9101 / 0.0844** |
| floor OFF — *identical this week* | 1.0048 | 8.24 / 5.93 | 0.9251 / 0.0539 | 0.9101 / 0.0844 |
| pre-episode baseline at full weight | 1.0120 | 8.30 / 5.97 | 0.9260 / 0.0542 | 0.9108 / 0.0844 |
| the most adverse single window (0.916) | 1.0048 | 8.24 / 5.93 | 0.9251 / 0.0539 | 0.9101 / 0.0844 |
| clean baselines at 0.40 weight | 1.1360 | 9.32 / 6.70 | 0.9391 / 0.0602 | 0.9229 / 0.0854 |
| **clean baselines at full weight** | 1.3400 | 10.99 / 7.91 | 0.9544 / 0.0744 | 0.9381 / 0.0884 |

The honest range of the μ₁ call spans **0.925–0.954** on the case headline. The published 90 %
interval is **0.852–0.965**, and it contains every row.

**The contact-follow-up increment (the new parameter), priced on both metrics:**

| passthrough | increment | cases w_slow → `unrep` / `still₊₄` | deaths w_slow → `unrep` / `still₊₄` |
|---|---|---|---|
| 0.00 (= last week's weights + the d:c unwind) | +0.0000 | 0.197 → 0.9236 / 0.0506 | 0.473 → 0.9075 / 0.0820 |
| 0.10 | +0.0043 | 0.201 → 0.9240 / 0.0519 | 0.477 → 0.9083 / 0.0829 |
| **0.25 (published)** | **+0.0108** | **0.208 → 0.9246 / 0.0537** | **0.484 → 0.9094 / 0.0842** |
| 0.50 | +0.0216 | 0.219 → 0.9255 / 0.0568 | 0.495 → 0.9112 / 0.0862 |
| 1.00 (every lost contact becomes a slow case) | +0.0432 | 0.240 → 0.9276 / 0.0631 | 0.516 → 0.9150 / 0.0906 |

**The carried access increment:**

| assumed share of national incidence in the constrained zones | increment | cases `unrep` | deaths `unrep` |
|---|---|---|---|
| 0 % (no access increment at all) | +0.000 | 0.183 → 0.9223 | 0.459 → 0.9053 |
| 5 % | +0.0125 | 0.196 → 0.9235 | 0.471 → 0.9074 |
| **10 % (published)** | **+0.025** | **0.208 → 0.9246** | **0.484 → 0.9096** |
| 20 % | +0.050 | 0.233 → 0.9269 | 0.509 → 0.9136 |
| 40 % | +0.100 | 0.283 → 0.9317 | 0.559 → 0.9224 |

**The death `w_slow`, over the range its legs span:**

| w_slow (sd) | reading | deaths `unrep` | late +1 | `still₊₄` |
|---|---|---|---|---|
| 0.448 (0.142) | pre-2026-12-08 structural level | 0.9030 | 0.364 | 0.0783 |
| 0.459 (0.160) | structural + CFU only, no access | 0.9052 | 0.360 | 0.0790 |
| 0.473 (0.160) | last week's 0.475 with the residual unwind, no CFU | 0.9076 | 0.353 | 0.0819 |
| **0.484 (0.160)** | **published** | **0.9095** | **0.348** | **0.0841** |
| 0.509 (0.160) | CFU at full passthrough | 0.9138 | 0.337 | 0.0890 |
| 0.550 (0.165) | the full d:c excess as measured in the 2026-12-08 run | 0.9210 | 0.318 | 0.0965 |

The published 90 % interval for deaths (**0.823–0.961**) contains every row.

### 4.9 Attribution of the week-on-week move

Common RNG stream (seed + 13), everything on **this** run's denominator and code:

| variant | cases | deaths |
|---|---|---|
| published (this run) | 0.9245 | 0.9094 |
| `w_slow` held at 2026-12-15 | 0.9234 (**−0.0011**) | 0.9078 (**−0.0016**) |
| μ₁ held at 2026-12-15 | 0.9245 (+0.0000) | 0.9094 (+0.0000) |
| 2026-12-15 params entirely | 0.9234 (−0.0011) | 0.9078 (−0.0016) |
| 2026-12-15 params + its r + its cut + no end-of-year term | 0.9237 (−0.0009) | 0.9082 (−0.0011) |

**The whole headline move on both metrics is the `w_slow` increment**; μ₁ is unchanged at one
decimal, and the end-of-year term is worth 0.0000 on the headline by construction. That the
2026-12-15 line reproduces at **0.9237 / 0.9082** against its published **0.924 / 0.908** is a
regression check that this week's code is the same machine.

Full like-for-like week on week:

| | 2026-12-15 (re-run here) | **2026-12-22** | move |
|---|---|---|---|
| cases `unreported_this_week` | 0.924 | **0.925** | +0.001 |
| cases `still_unreported_+4` | 0.051 | **0.054** | +0.003 |
| cases late +1 / +2 / +3 / +4 | 0.424 / 0.273 / 0.111 / 0.050 | **0.389 / 0.288 / 0.125 / 0.052** | mass shifts from +1 into +2/+3 |
| deaths `unreported_this_week` | 0.908 | **0.909** | +0.001 |
| deaths `still_unreported_+4` | 0.082 | **0.084** | +0.002 |
| deaths late +1 / +2 / +3 / +4 | 0.376 / 0.224 / 0.127 / 0.075 | **0.348 / 0.234 / 0.141 / 0.077** | same shift, larger at +3 |

---

## 5. Reconciliation with the pre-2026-11-24 (legacy) basis

The published fractions are shares of the **eventually-reported** cohort. Runs before 2026-11-24
published shares of **all true** events. The two bases are related exactly by, for each sample path,

> C_k^legacy = (1 − w_never) · C_k^here

so `legacy unreported = 1 − (1 − w_never)(1 − unreported^here)`,
`legacy still₊₄ = w_never + (1 − w_never) · still₊₄^here` and
`legacy late₊ₖ = (1 − w_never) · late₊ₖ^here`.

Importing the sibling estimator's `underreporting_rate` medians from
`forecasts/underreporting/2026-12-15_full.csv` (**0.452** cases, **0.275** deaths — the 2026-12-22
file did not exist when this ran):

| | cases | deaths |
|---|---|---|
| **published (eventually-reported basis)** | unreported **0.925**, still₊₄ **0.054**, late +1..+4 0.389 / 0.288 / 0.125 / 0.052 | unreported **0.909**, still₊₄ **0.084**, late 0.348 / 0.234 / 0.141 / 0.077 |
| the same run on the **legacy** basis | unreported 0.959, still₊₄ 0.481, late 0.213 / 0.158 / 0.068 / 0.028 | unreported 0.934, still₊₄ 0.336, late 0.253 / 0.170 / 0.102 / 0.055 |

`w_never` enters **nothing published**: it appears only in this table and in the one context line of
§7. The self-check verifies mechanically that `still₊₄` is less than half `w_never` on both metrics,
which it could not be if the `(1 − w_never)` factor had crept back in.

**Postscript — the sibling's 2026-12-22 file appeared after this run.**
`forecasts/underreporting/2026-12-22_full.csv` (md5 `a15f0a31799277a8e533f23a34c2afce`, same anchor
2026-12-18) was written by the concurrently running underreporting task **after** this nowcast had
executed, with DRC `underreporting_rate` medians **0.458** (cases, was 0.452) and **0.287**
(deaths, was 0.275). Recomputing the legacy table on those values changes it only in the third
decimal:

| | cases (w_never 0.458) | deaths (w_never 0.287) |
|---|---|---|
| legacy `unreported_this_week` | 0.959 | 0.935 |
| legacy `still_unreported_+4` | 0.487 | 0.347 |
| legacy late +1 / +2 / +3 / +4 | 0.211 / 0.156 / 0.068 / 0.028 | 0.248 / 0.167 / 0.101 / 0.055 |
| §7 context "true" cohort | ≈708 (was ≈700) | ≈304 (was ≈299) |

**The published CSV's md5 is `26d8ab0bb0165a7825a6152e3be40516` both before and after that file
appeared** — and re-running the nowcast reproduces it byte for byte — which is the mechanical proof
that `w_never` enters no published value. The run was deliberately not repeated against the newer
file, so §5 and §7 as computed carry the 2026-12-15 import and this postscript carries the
restatement.

---

## 6. The published numbers

Headline, as fractions of the cohort that will eventually be reported:

| metric | `unreported_this_week` | 50 % | 90 % |
|---|---|---|---|
| **cases** | **0.925** | 0.899–0.945 | **0.852–0.965** |
| **deaths** | **0.909** | 0.878–0.934 | **0.823–0.961** |

| metric | late +1 | late +2 | late +3 | late +4 | still +1 | still +2 | still +3 | still +4 |
|---|---|---|---|---|---|---|---|---|
| cases | 0.389 | 0.288 | 0.125 | 0.052 | 0.534 | 0.239 | 0.109 | **0.054** |
| deaths | 0.348 | 0.234 | 0.141 | 0.077 | 0.558 | 0.312 | 0.164 | **0.084** |

**Backfill speed.** Of the mass recoverable within four weeks, **79 %** (cases) and **73 %**
(deaths) arrives in the first two weeks — cases two points slower than last week (81 %), deaths two
points slower (75 %); the end-of-year term is most of that. By the end of week +2 the cohort is
**76 %** (cases) / **69 %** (deaths) complete; by +4, **95 %** / **92 %**.

**Why deaths differ from cases.** Deaths have the *shorter* front end (μ₁ 5.9 d vs 8.2 d), because a
death in a treatment centre is confirmed through an already-known case — which is why
`unreported_this_week` is **lower** for deaths. But they carry a far heavier slow pathway
(`w_slow` 0.484 vs 0.208), because community deaths are confirmed post-mortem and attributed back
retrospectively — so the very-late share is **higher** for deaths (0.084 vs 0.054), and the +3/+4
late fractions are higher. The gap between the two metrics is essentially unchanged this week,
because both took the same CFU increment.

---

## 7. Implied counts (context only — the CSV carries fractions)

The report-date flow in week W is Σ_k N(W−k) · q_k, which under a geometric occurrence trajectory
with weekly factor r is N(W) · M with **M = Σ_k q_k r^(−k)** = **1.097** (cases) / **1.106**
(deaths) at r = 0.95. No `w_never` is needed, because both sides are on the eventually-reported
basis. **The cohort week is 5/7 in the CSV**, so it is completed with the second-route Saturday
first (§3.2) and then with the Sunday factor (§4.6).

| | cases | deaths |
|---|---|---|
| observed report-date flow, Mon–Fri (5 days, cumulative difference) | **288** | **165** |
| + second-route Saturday (sitrep N°219) | **+71 → 359** | **+43 → 208** |
| completed week at the published Sunday factor (1.033 / 0.912) | **420.8** | **239.6** |
| — at the "last-5" Sunday factor (1.002 / 0.868) | 419.0 | 238.1 |
| — ignoring the second route entirely (Saturday scaled by its dow factor) | 401.2 | 227.1 |
| — across the full observed Sunday-factor span | 400.9 – 442.6 | 230.3 – 253.0 |
| ÷ M | **N ≈ 384** | **N ≈ 217** |
| reported on time (≤ 2026-12-20) | ≈ **29** | ≈ **20** |
| arriving late in +1 / +2 / +3 / +4 | ≈ **149 / 110 / 48 / 20** (total ≈ 328) | ≈ **75 / 51 / 30 / 17** (total ≈ 173) |
| still missing after +4 (very late) | ≈ **21** | ≈ **18** |

**This block is the most `r`-sensitive thing in the file and should be read loosely.** The published
*fractions* are almost untouched by `r` (§4.8: the whole band is worth 0.0047 on the headline); the
implied *counts* are not.

*Context, not published:* dividing by (1 − `w_never`) from the sibling task would put the **true**
cohort at ≈700 cases / ≈299 deaths. That inflation is the other task's quantity and appears nowhere
in this CSV.

Implied cohort CFR on the eventually-reported basis: 217 / 384 = **0.565**, close to the report-date
Mon–Sat d:c of 0.579 — as it must be, since both metrics share `r` and have nearly equal M. **It is
not an epidemiological CFR estimate**; it is a restatement of this week's report-date ratio.

---

## 8. What this is not

This is the **recoverable** delay among events that *will* be reported. It is a different quantity
from the **permanent undercount** (events never captured at all), which is the separate
`forecasts/underreporting/` deliverable, produced concurrently by an estimator this run does not see
the workings of. §5 is the bridge between the two. It is also not a count forecast: §7 is arithmetic
on the published fractions, not a prediction of next week's cumulative totals.

---

## 9. Scoring the 2026-12-15 forecast against what has since arrived

The data series now reaches 2026-12-18 (plus the second-route Saturday 2026-12-19), so the previous
cohort week (2026-12-07 → 2026-12-13) is **complete** and five days of the following report week are
observed in the CSV.

| what it said | what happened | what changed here |
|---|---|---|
| **It completed its 6/7 cohort week to 431.8 cases / 248.2 deaths** with Sunday factors 1.002 / 0.958 | the week ending 2026-12-13 is now complete at **438 / 251** — the completion **under**-predicted by **−1.4 % / −1.1 %**, the best of the series (previous weeks: −3.7 % / −4.7 %) | the Sunday factors are re-estimated on the enlarged sample to **1.033 / 0.912** (§4.6) |
| **It kept the Sunday rule** after one large under-prediction, citing Beesley | the realised Sunday 2026-12-13 was **+68 / +37**, factors **1.087 / 1.032**: the rule **under**-predicted again, by **−7.8 % / −7.2 %** — same direction, a third of the size | **kept again**, but the trigger is now explicit: a **third** consecutive same-direction miss moves the shrink factor from 0.75 toward 1.0 (§4.6). Affects only §7, never a published fraction |
| **r cut to 0.96** | its implied cohort N 403 × M 1.072 × r 0.96 predicted **414.7** cases of report-date flow this week; realised (completed with the second route) **420.8** → error **−1.4 %**, against +2.8 % and +9.4 % in the two runs before | **r cut again, to 0.95**, on five views averaging 0.944 and a sixth completed-week view at 0.961 (§4.3) |
| **μ₁ floor held at 1.00**, on the argument (§3.5b of that file) that the sub-1 gauge readings were an artefact of the elevated 2026-11-15 baseline pool rather than a real speed-up | **confirmed**: the same gauge, same baseline, same code now reads **1.012** (1.065 / 1.055 / 0.916), after 0.876 and 0.984. Had the floor been relaxed, μ₁ would have been cut to 7.79 d and would now have to be restored | the floor is **retained but idle**; μ₁ is set by the gauge for the first time since 2026-11-24 (§4.1). This is the clearest vindication of a documented call in the series so far |
| **Its trailing-edge test read −21.1 % / −40.3 %** and that truncation was cited (though not separately quantified) in support of raising case `w_slow` | **the sign reversed again**: +43.5 % / +13.3 % at the anchor, +30.7 % / +39.7 % at the second-route Saturday. Three runs, three sign changes | the test is **retired as a parameter driver** (§3.4): reported, but priced only if it persists two weeks in one direction. This is the main methodological change this week |
| **Death `w_slow` held at 0.475** as `+0.025 access − 0.025 d:c normalisation`, with the note that the normalisation might not be complete | **it was not complete.** The excess over the previous four weeks' mean d:c has gone +40.4 → +4.1 → **−5.1**, and death dispersion has normalised (CV 0.253 → 0.168) and the CFR drift halved | the **residual +0.002** of the 2026-12-08 spike increment is unwound in full (§4.2c); the weight still rises, but only because of the new CFU increment |
| **Case `w_slow` raised to 0.197** on the access blackout, with uncertainty #1 noting that "if the blackout ended before the cohort week began, the published increment is simply wrong by +0.025" | **not resolved either way.** No source at this cutoff reports the seven zones reconnected; the opened 18 December source reports insecurity spreading, >130 attacks since May, and an Ebola treatment centre burned on 17 December — inside the cohort week | the increment is **carried unchanged**, and §4.8 still prices the full 0 %–40 % range (0.922–0.932 cases) |
| **Horizon-0 bet P(day 6) = 0.98** | **resolved correctly**: N°213 dated 2026-12-13 exists and appears in the parser-conflict log. Seven for seven | **held at 0.98**, not raised, because 2026-12-19 showed a published sitrep can still fail to reach the series' confirmed columns (§4.4) |
| **Its uncertainty #4**: the testing / case-finding confounder is unobservable because `…_under_investigation` is frozen | still frozen, now **135 days** | unchanged, restated in §10.5 |
| **Its uncertainty #9**: the reporting format is changing mid-outbreak and "a format change is the kind of event that precedes a definitional change" | **half borne out.** No definitional change, but on 2026-12-19 the layout change finally cost the series a day of confirmed values, and on 2026-12-13 the two routes disagreed by +1/+1 for the first time | the second route is now used **deliberately** rather than merely reconciled (§3.2), which is what recovered cohort day 6 |

**What the data still cannot score.** The published quantities are defined on *occurrence* dates;
the series carries only *report* dates, so the 2026-12-15 cohort's actual fill-in profile by week of
onset is **not observable here** and never will be from this feed. What can be scored — and is,
above — are the report-date aggregates the forecast implied, the horizon-0 availability call, the
weekend factors, the completion arithmetic, the direction of the gauge, the floor decision, and the
trailing-edge call.

---

## 10. Main uncertainties, and what the permitted evidence cannot settle

1. **The contact-follow-up increment rests on two numbers from one source.** 81.6 % and 74.4 % are
   ECDC's, a week apart, and the series has already reversed once (81.2 → 81.6). The passthrough
   from "contacts under follow-up" to "share of this week's cases detected late" is **inferred, not
   measured**: no in-repo file carries contact-tracing performance at all. §4.8 prices the whole
   0 → 1 passthrough range at **0.924–0.928 (cases)** and **0.908–0.915 (deaths)**.
2. **The access increment is still uncorroborated in the repository, and its exposure window is
   unknown.** Its extent (seven zones), duration ("about two weeks"), end date (unstated) and share
   of national incidence (inferred) are all soft. §4.8 prices the full 0 %–40 % range at
   **0.922–0.932** (cases) and **0.905–0.922** (deaths). If access was in fact restored before
   2026-12-14, the published increment is wrong by +0.025.
3. **Where released mass lands in time is unknown.** μ₂ is held at 24.0 / 20.5 d: mass released by
   restored access or by a harmonisation exercise could arrive in +1/+2 as easily as in +3/+4. The
   published split between `late₊₁` and `still₊₄` is therefore less certain than the headline.
4. **The end-of-year term is a judgment call with no in-repo support.** Two testable DRC holidays
   show no dip and the feed has no weekend deficit, so the term is capped at one day and drawn from
   zero — but the counter-effect (end-of-year harmonisation releasing backlog *faster*) is equally
   unmeasured, and it points the other way. Turning the term off would move case `late₊₁` from 0.389
   to 0.419 and deaths from 0.348 to 0.372.
5. **The testing / case-finding scale-up confounder is unobservable.**
   `national_suspected_cases_under_investigation` has been frozen since **2026-08-05, 135 days**, so
   a faster pipeline cannot be separated from a wider or narrower alert net. This matters more than
   usual this week, because the suspect pool fell 20.5 % in two days at the feed edge (1143 → 909)
   and the two readings of that fall — faster pipeline, or fewer suspects registered — point in
   opposite directions for `μ₁`.
6. **The gauge does not identify a level.** The same measurement spans **0.607–1.544** across
   baselines this week. The floor converts that into one-sided conservatism; the honest reading is
   that the gauge constrains *direction at best*, which is why the μ₁ band is wide and why the whole
   μ₁ call is priced at 0.925–0.954 on the headline.
7. **No reporting triangle exists.** The repository carries cumulative totals by *report* date, not
   a reference-date × report-date triangle. The delay distribution is **imposed from literature and
   in-repo calibration**, not estimated by chain-ladder. Every μ and CV is an assumption disciplined
   by evidence, not a fit.
8. **The horizon-0 report is a bet**, and it remains the largest single exposure in the file: a
   day-5 cut would move the case headline from 0.925 to 0.958. P = 0.98 rests on cadence evidence
   — strengthened this week by N°219 — not on observation.
9. **Cohort day 6 is second-route.** 71 / 43 comes from the PDF parser's day-new cell, not from the
   cumulative series. The 12-of-13 exact-match record makes it reliable, but the one mismatch
   (2026-12-13) was on exactly this quantity. §7 shows the implied counts with and without it
   (420.8 vs 401.2 cases).
10. **The epicentre is moving and the calibration is not.** North Kivu accounts for more than half
    of new cases while the delay calibration was built on an Ituri-dominated outbreak; Beni and
    Bunia are now named hotspots. Province-level differences in reporting speed are invisible in a
    national cumulative series.
11. **Thin corroboration of the cohort week.** ECDC's latest dated update (17 December, data to
    15 December) matches the repository exactly, but that is **cohort day 2**; days 3–7 have no
    independent confirmation at this cutoff, and the feed itself is 4 days stale, against 3 days in each of the previous four runs.
12. **Security and access are not quantified in any in-repo file.** Only qualitative statements are
    available, and the 2018–19 literature (Tariq et al. 2019) identifies exactly this as a
    first-order driver of reporting delay.
13. **Is the death signal delay, or mortality?** The series carries no date of death and no onset
    date, so retrospective attribution of older deaths cannot be separated from more of this week's
    cases dying. Carried in the sd (0.160).

---

## 11. Self-check

`reasoning/code/late_reporting_selfcheck_2026-12-22.py` — **1540 checks, 0 failures**:

* **A** header matches the contract byte for byte **and matches the 2026-12-15 deliverable**;
  **18** data rows; **row ordering identical to 2026-12-15_full.csv**; DRC only; 9 rows per metric;
  one `unreported_this_week` and four each of the other two quantities per metric.
* **B** `forecast_date`, `anchor_date` and `current_week_ending` re-derived independently from
  `data/processed/DRC_numerical_data_daily.csv` and the calendar: 2026-12-22 / 2026-12-18 /
  2026-12-20, with anchor values 13 566 / 6 800; it asserts the anchor is a **Friday**, that
  `anchor_date < current_week_ending`, that the cohort week is **5/7 in the CSV**, that the
  2026-12-19 row **exists with blank confirmed columns and pool 909**, and that no 2026-12-20 row
  exists.
* **C** horizon labels `0`, `+1`…`+4` and `horizon_week_ending = current_week_ending + 7k`, checked
  literally against 2026-12-27 / 2027-01-03 / 01-10 / 01-17.
* **D** every value is a 3-decimal fraction in [0, 1].
* **E** `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on every row.
* **F** `still_unreported` non-increasing in k **and** ≤ `unreported_this_week` at **all 19**
  quantile levels, both metrics.
* **G** the model is re-implemented from `_late_params_2026-12-22.json` on a fresh seed (120 000
  draws), **including the horizon-0 cut mixture and the end-of-year term**: pathwise identities hold
  to < 1 × 10⁻⁹, C_k is monotone pathwise, every published quantile is reproduced to within 0.012,
  and the median identities hold within 0.030 (worst measured 0.0168 cases / 0.0255 deaths). It also
  re-derives `MU1_MULT` from the floor rule and the recorded readings, **asserts that the floor is
  not recorded as binding when it is not**, and re-derives both `w_slow` means from their named
  components (`0.197 + 0.011` and `0.475 + 0.011 − 0.002`), and the two increments from their own
  factors (`0.10 × 0.50 × 0.50` and `(0.816 − 0.744) × 0.25 × 0.60`).
* **H** `still₊₄` is less than half the imported `w_never` on both metrics — the mechanical proof
  that the eventually-reported denominator is in force.
* **I** every current-outbreak figure in the params file is re-derived from the repository: the
  anchor pair, the 288 / 165 Mon–Fri flow as an explicit cumulative difference, the second-route
  Saturday 71 / 43 read back out of the metadata `insp_fallback` block, and the completion
  arithmetic (`six + sun_factor × six / 6`) and `N = completed / M`.
* **J** the evidence and params files describe the same week and the same source-file md5s; the
  three recorded Little's-law readings are the measured ones; both clean-baseline gauge means are
  the measured ones; the vintage step is clean; the dump detector is zero; the dual-route
  reconciliation is 12 of 13 with residual +1/+1; `outdated_INSP_reports.csv` still has 5 entries;
  and the params file's recorded CSV md5 matches the file on disk.
