# Reporting-delay / backfill nowcast — 2026 Bundibugyo EVD outbreak (DRC)

**forecast_date:** 2026-12-08
**information cutoff:** 2026-12-08T01:00Z
**current_week_ending:** 2026-12-06 (the latest Sunday on or before forecast_date; cohort week Mon 2026-11-30 → Sun 2026-12-06)
**anchor_date:** 2026-12-05 — a **Saturday** — cumulative confirmed **12 758 cases / 6 332 deaths** (INSP sitrep N°205)
**Output CSV:** `forecasts/future_underreporting/2026-12-08_full.csv` — **18 rows, DRC only** (md5 `1cb9356df6d2ad1ee4354fc9cf5b2e98`)
**Code:** `reasoning/code/late_reporting_evidence_2026-12-08.py` (measures only) · `reasoning/code/late_reporting_nowcast_2026-12-08.py` (**produces every CSV value**) · `reasoning/code/late_reporting_selfcheck_2026-12-08.py` (**1389 checks, 0 failures**). Machine-readable outputs: `reasoning/code/_late_evidence_2026-12-08.json`, `reasoning/code/_late_params_2026-12-08.json`. Interpreter `/usr/bin/python3` with numpy 2.5.3 / scipy 1.18.1 (installed at run time; the repo image ships without them).
**Prior run:** `forecasts/future_underreporting/2026-12-01_full.csv` / `reasoning/2026-12-01_future-underreporting-full.md` — scored in §9 and used as a prior, not copied. No `prior_forecasts/` mount was provided, so the in-repo prior round was read directly.

> **What this is.** A nowcast of *recoverable* reporting delay for the **most recent reporting
> week's occurrence cohort**: of the cases (by symptom-onset date) and deaths (by date of death)
> occurring in **2026-11-30 → 2026-12-06** *that will eventually be reported as confirmed*, what
> fraction was **not** reported by the end of that week, and how that missing mass arrives as
> **late reports** over the four following weeks. It is **not** a four-week count forecast, and it
> **excludes** never-reported cases and deaths — those are the separate underreporting task.

---

## Headline — a quiet case channel, and the first clear death-attribution signal of the series

**1. The anchor is a Saturday, so the week is 6/7 and the horizon-0 bet returns.** Last week was the
first in the series where `anchor_date` equalled `current_week_ending`. This week the anchor falls
one day short: the cumulative counter spans Sun 2026-11-29 → **Sat 2026-12-05**, giving **6 of 7
days of cohort flow (392 cases / 250 deaths)**, and the report that closes the cohort week — dated
Sun 2026-12-06 — is **not** in the repository. `P_CUT` therefore returns to a mixture (§4.3). How
`current_week_ending` is set given a short week is spelled out in §2.

**2. The confirmation pipeline is quiet.** The congestion gauge, measured against the same
pre-episode week the `μ₁` baseline describes, now reads **0.984** across its three windows — within
2 % of neutral. The unfloored multiplier is **0.9937**, so the floor introduced last week is now
almost exactly non-binding and `μ₁` is **held** at 8.2 d (cases) / 5.9 d (deaths). Case dispersion
is the **lowest of nine** comparable blocks (CV 0.096) and the suspect pool drains smoothly
(1197 → 1019, largest one-day fall −77, against −963 two weeks ago).

**3. The death channel does something the case channel does not.**

| like-for-like Mon–Sat | wk to 2026-11-15 | wk to 2026-11-22 | wk to 2026-11-29 | **cohort wk to 2026-12-06** |
|---|---|---|---|---|
| cases | 386 | 389 | 432 | **392** (−1.7 % vs the previous four weeks' mean, 398.8) |
| deaths | 214 | 217 | 224 | **250** (**+17.4 %** vs the previous four weeks' mean, 213.0) |
| **death : case** | 0.554 | 0.558 | 0.519 | **0.638** — the **highest of ten** blocks, 0.058 above the previous maximum |

Mon–Fri d:c is **0.685**, outside the entire 0.444–0.620 Mon–Fri range. Cumulative-CFR drift is
**+0.000671/day**, 2.4× the next largest reading in the series table. At last week's d:c the
cohort's 392 cases imply 203.4 deaths; 250 were reported — an excess of **+46.6 in six days**. This
is the signal the death `w_slow` is raised on (§4.2).

**4. Net effect, on the same denominator and the same code: cases 0.923 → 0.922, deaths
0.905 → 0.908.** The case headline is effectively unchanged; the death headline rises, and its
very-late tail rises with it (`still₊₄` 0.079 → 0.083). The attribution block (§4.6) shows the whole
of the death move is `w_slow`.

---

## 1. Sources

### 1.1 Current-outbreak data — repository only

Every current-outbreak figure in this file traces to a file under `data/processed/` or
`forecasts/`. No current-outbreak count was taken from the web; the ECDC figures in §1.3 are
**corroborations** of the in-repo series, never inputs.

| File | What is used |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC daily cumulative confirmed cases / deaths / recovered / suspected-in-isolation, **2026-05-14 → 2026-12-05 (197 rows**, 6 more than the 2026-12-01 run). The cohort week is bounded on the left by **2026-11-29 (cases 12 366, deaths 6 082)** and runs to the anchor **2026-12-05 = 12 758 / 6 332**, i.e. **6 of 7 days of flow**, all as clean single-day increments. **2026-12-06 is absent — it is beyond the anchor, not a gap.** 2026-11-02 is **still absent**, as are confirmed values at 2026-10-07 / 10-08 |
| `data/processed/DRC_numerical_data_daily_metadata.json` | `github` block: the mirror reaches **2026-12-05** on all four live columns — level with the anchor, so **no cohort-week day is parser-only**. `insp_fallback`: **N°205 = 2026-12-05**, `https://insp.cd/sitrep-n205-mve-bdbv-05-12-2026/`, pdf `…/SitRep_N205_05-12-2026_corrige_VF.pdf` — **the anchor report is a corrected re-issue for a third consecutive week**. `insp_gap_fallbacks`: 22 entries, **no new entry** (last 2026-10-23). `github_parser_conflicts`: **11 entries, zero new since 2026-11-06** (fourth clean week). `national_cumulative_suspected_cases` / `…_under_investigation` still stop at **2026-08-04** |
| `data/processed/outdated_INSP_reports.csv` | Log of superseded INSP sitreps. **Still 5 entries — no new one, for a ninth consecutive week.** Most recent remains report_date 2026-10-01, N°140, i.e. **65 days** before the anchor |
| `forecasts/underreporting/2026-12-08_full.csv` | The sibling permanent-undercount estimator's 2026-12-08 output, which appeared between two executions of this run (the first execution fell back to its 2026-12-01 file, medians 0.447 / 0.289). **Used only for the legacy-basis reconciliation (§5) and one context line in the implied counts (§7); it enters no published value.** Same anchor (2026-12-05), so no staleness widening. DRC `underreporting_rate` medians **0.453** (cases), **0.284** (deaths). md5 `ad0e74336c707e8efe5411b631117689`. **The published CSV's md5 was `1cb9356df6d2ad1ee4354fc9cf5b2e98` both before and after that file appeared** — the mechanical proof that `w_never` enters nothing published |
| `forecasts/future_underreporting/2026-12-01_full.csv`, `reasoning/2026-12-01_future-underreporting-full.md`, `reasoning/code/_late_params_2026-12-01.json` | The prior round. Its documented cells and aggregates are the earlier **vintage** for the revision check (§3.8); its `μ₁` floor call, its `w_slow` calls, its carried weekend factors and its implied cohort size are scored in §9 |

Uganda is out of scope: the deliverable is **DRC only**.

**Data quality.** Across all 197 rows: **0 monotonicity violations** on cumulative cases, deaths and
recoveries; **0 ordering violations**. Publication coverage over the 42 days before the cohort
Sunday is **41 of 42** — the single gap is Monday 2026-11-02, not a weekend day. Feed staleness at
forecast_date is **3 days** (2 last run; 4, 3, 3, 3 in the four before that).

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
  recent data". §3.3 is the direct test of whether that illusion is present this week.
* **Charniga K, Park SW, Akhmetzhanov AR, et al. (2024).** *Best practices for estimating and
  reporting epidemiological delay distributions.* arXiv:2405.08841 — the reason the within-week
  growth `r` is carried explicitly rather than folded into the delay.
* **Beesley LJ, Osthus D, Del Valle SY (2022).** *Addressing delayed case reporting in infectious
  disease forecast modeling.* **PLoS Comput Biol** 18:e1010115 — its counsel against chasing short
  runs of movement in an indirectly identified parameter is why the Little's-law weight is still
  0.40 and why the weekend-factor rule is **not** rewritten mid-stream on one bad Sunday (§4.7).

**Magnitude benchmarks for a mature DRC EVD response** (carried, unchanged):

| Source | Verbatim estimate |
|---|---|
| Akhmetzhanov et al. (2019), **Epidemics** 27:123–131 | "The mean reporting delay was estimated at **11.6 days (95 % CI 11.3, 11.9)**" |
| Tariq et al. (2019), **Epidemics** 26:128–133 | mean delay fell to **3.3 weeks (95 % CI 2.7–4.2)** by Sept 2018; attacks on health workers "hindered epidemiological surveillance activities, leading to substantial reporting delays" |
| Mizumoto et al. (2019), **Euro Surveill** 24(42):1900588 | **11.02 d (CI 10.28–11.8)**, September 2019 |

Those three agree at **11.0 / 11.6 / 11.9 d**. All derive from **weekly** WHO sitreps and so carry
aggregation lag that INSP's **daily** publication does not. This run: **10.92 d (cases) / 12.83 d
(deaths)** at central parameters (Monte-Carlo medians 10.92 / 12.65), against 10.96 / 12.44 last
run. The case figure is inside the benchmark band; the death figure sits above it, which is the
intended consequence of the `w_slow` rise in §4.2.

### 1.3 Public qualitative context on this outbreak (web) — no figures taken as inputs

* **ECDC, dated update 3 December 2026** —
  <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-03> (retrieved
  2026-12-08). "As of 2 December 2026", DRC "has reported a total of **12 484 confirmed cases,
  including 6 162 related deaths** (from data up until 1 December)". That **matches the repository
  exactly** at 2026-12-01 (12 484 / 6 162). The update repeats that data are "**under continuous
  review and harmonisation**", that given "**the gaps in epidemiological information and limited
  follow-up of contacts**" it is "**likely that the outbreak in DRC is larger than currently
  reported**", and that community transmission is ongoing. **69 of 178 health zones** across eight
  provinces have been affected. **Contact follow-up has fallen to 81.2 %** of identified contacts,
  from **85.1 %** on 26 November — the first deterioration in this indicator since it began to be
  tracked here, and well short of the 95 % threshold.
* **ECDC index of dated updates** —
  <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026> (retrieved 2026-12-08). The
  **most recent update is 3 December**; data behind it stop at 1 December. ECDC's own lag is ~2 days,
  so the independent feed corroborates **cohort day 2 only**, and says nothing about days 3–7.
* **Africa CDC, reported 15 November 2026** —
  <https://www.aljazeera.com/news/2026/11/15/africa-cdc-says-ebola-outbreak-in-dr-congo-still-not-under-control>
  (carried from the 2026-12-01 run): the outbreak is "still not under control" six months in; most
  new cases arise **outside known contact lists** and many deaths occur **in the community** rather
  than in treatment centres; surveillance and contact tracing in Ituri are constrained by
  **insecurity and restricted access**.
* **WHO**: no WHO Disease Outbreak News later than **DON622 (23 October 2026)** was reachable at
  this cutoff, so the surveillance-performance indicators carried from it — national contact
  follow-up 79.7 % against a 95 % threshold, and most recent deaths occurring in communities
  (307 of 482 = **63.7 %**) — remain the most recent of their kind. A search for December-dated WHO
  material returned nothing newer than August 2026; the technical response content it surfaced is
  outside this task's scope and was not used.

**Agreement check.** Zero disagreements between the web sources and the repository this week: the
ECDC dated update reproduces the repository's cumulative pair exactly at 2026-12-01. The one
standing disagreement is historical and recorded in §3.7 (the 314-death harmonisation batch), where
the repository's value is the one used.

---

## 2. Frame — and how `current_week_ending` is set when the anchor is a Saturday

* **Country.** **DRC only.** Eight provinces, **69 of 178 health zones** (ECDC, 3 Dec 2026).
* **forecast_date** = **2026-12-08** (a Tuesday); information cutoff **2026-12-08T01:00Z**.
* **anchor_date** = **2026-12-05**, the latest date on or before the cutoff on which the DRC series
  reports a cumulative confirmed value. **anchor** = cases **12 758**, deaths **6 332** (same row,
  INSP N°205). The feed is **3 days** stale at forecast_date.
* **current_week_ending** = **2026-12-06**, by the task's definition: *the latest Sunday on or
  before `forecast_date`*. `forecast_date` is Tuesday 2026-12-08, so that Sunday is 2026-12-06.
  **The anchor does not enter this choice**, and the spec explicitly allows the week to extend past
  `anchor_date`. Last round the anchor happened to be a Sunday and the two coincided; this round the
  anchor is a **Saturday**, so the Mon–Sun week containing it is one day short of complete.
  **The week is not shortened or shifted back to 2026-11-29 to make it complete**, for three
  reasons: (a) the task defines `current_week_ending` from `forecast_date`, not from the anchor;
  (b) `horizon_week_ending` must equal `current_week_ending + 7k`, and the runtime contract fixes
  those at **2026-12-13 / 2026-12-20 / 2026-12-27 / 2027-01-03**, which are exactly
  2026-12-06 + 7, 14, 21, 28 — so `current_week_ending` **must** be 2026-12-06 for the horizon
  column to be consistent; (c) rolling back to 2026-11-29 would re-forecast a cohort already
  published last round. The self-check re-derives 2026-12-06 from the calendar and asserts the
  literal horizon dates against the contract.
* **The cohort** is cases with symptom onset, and deaths with date of death, in
  **Mon 2026-11-30 → Sun 2026-12-06**, restricted to those that will eventually be reported as
  confirmed.
* **Observability.** The cumulative counter spans Sun 2026-11-29 → Sat 2026-12-05, so **6 of 7 days
  of flow** are observed by differencing (**392 cases / 250 deaths**), every one a clean single-day
  increment. The cohort **Sunday is unobserved**. That has exactly two consequences, both handled
  explicitly and neither hidden: the **horizon-0 cut returns to a bet** (§4.3), and the
  **implied-count block must complete the week** with the Sunday factor (§4.7, §7). *The published
  fractions do not depend on the completion at all* — they are properties of the delay distribution,
  not of the observed flow.
* **Horizon 0** is the last sitrep published *within* the cohort week. If the Sunday report
  (N°206, dated 2026-12-06) exists, the cut is day 6; if it does not, day 5. §4.3 sets
  **P(day 6) = 0.975**.
* **Occurrence definition.** Cases = date of symptom onset; deaths = date of death. This is what
  makes horizon 0 large: a case with onset on Sun 2026-12-06 has essentially no chance of appearing
  in a report dated 2026-12-06.
* **Horizons.** +1 = **2026-12-13**, +2 = **2026-12-20**, +3 = **2026-12-27**, +4 = **2027-01-03** —
  verified in code as `current_week_ending` + 7k and against the runtime contract.

---

## 3. Evidence

All arithmetic below is produced by `reasoning/code/late_reporting_evidence_2026-12-08.py`, which
sets no parameter; it only measures. Section numbers match that script's output. Because the cohort
week is 6/7, **every block that would otherwise assume a complete week is computed on the Mon–Sat
sub-block on both sides of the comparison**, so no comparison mixes a 6-day block with a 7-day one.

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
| 2026-11-22 | 454 | 239 | 0.526 | 7 | 1950.7 (7) | 4.297 |
| 2026-11-29 | 480 | 250 | 0.521 | 7 | 1180.0 (7) | 2.458 |
| **2026-12-06 (cohort)** | **392** | **250** | **0.638** | **6 — PARTIAL (Mon–Sat)** | **1140.8 (6)** | **2.910** |

The cohort row is a **six-day** total and must not be compared with the seven-day rows above it.
The like-for-like comparisons are the two blocks below.

**Like-for-like Mon–Sat blocks** (the complete-block view this week — six single days on both sides):

| week ending | Mon–Sat cases | Mon–Sat deaths | d:c | Mon–Sat isolation mean (n) | gauge |
|---|---|---|---|---|---|
| 2026-10-04 | 428 | 190 | 0.444 | 831.8 (6) | 1.944 |
| 2026-10-11 | 375 | 188 | 0.501 | 962.8 (6) | 2.568 |
| 2026-10-18 | 389 | 180 | 0.463 | 913.8 (6) | 2.349 |
| 2026-10-25 | 412 | 239 | 0.580 | 1052.8 (6) | 2.555 |
| 2026-11-01 | 407 | 216 | 0.531 | 1011.7 (6) | 2.486 |
| 2026-11-08 | 388 | 197 | 0.508 | 1025.6 (5) | 2.643 |
| 2026-11-15 | 386 | 214 | 0.554 | 1263.7 (6) | 3.274 |
| 2026-11-22 | 389 | 217 | 0.558 | 1921.8 (6) | 4.940 |
| 2026-11-29 | 432 | 224 | 0.519 | 1177.7 (6) | 2.726 |
| **2026-12-06** | **392** | **250** | **0.638** | **1140.8 (6)** | **2.910** |

**Like-for-like Mon–Fri blocks** (five single days on both sides):

| week ending | Mon–Fri cases | Mon–Fri deaths | d:c | Mon–Fri isolation mean (n) | gauge |
|---|---|---|---|---|---|
| 2026-10-04 | 326 | 156 | 0.479 | 833.4 (5) | 2.556 |
| 2026-10-11 | 311 | 167 | 0.537 | 966.4 (5) | 3.107 |
| 2026-10-18 | 349 | 155 | 0.444 | 911.6 (5) | 2.612 |
| 2026-10-25 | 324 | 201 | 0.620 | 1061.8 (5) | 3.277 |
| 2026-11-01 | 354 | 171 | 0.483 | 1018.0 (5) | 2.876 |
| 2026-11-08 | 346 | 176 | 0.509 | 1029.5 (4) | 2.975 |
| 2026-11-15 | 326 | 178 | 0.546 | 1180.2 (5) | 3.620 |
| 2026-11-22 | 330 | 182 | 0.552 | 1864.6 (5) | 5.650 |
| 2026-11-29 | 368 | 193 | 0.524 | 1168.8 (5) | 3.176 |
| **2026-12-06** | **302** | **207** | **0.685** | **1165.2 (5)** | **3.858** |

Cohort-week increments — every observed day present, nothing merged:

| date | dow | cases | deaths | isolation | recovered |
|---|---|---|---|---|---|
| 2026-11-30 | Mon | +60 | +40 | 1197 | 3451 |
| 2026-12-01 | Tue | +58 | +40 | 1244 | 3474 |
| 2026-12-02 | Wed | +66 | **+47** | 1194 | 3512 |
| 2026-12-03 | Thu | +67 | **+49** | 1117 | 3543 |
| 2026-12-04 | Fri | +51 | +31 | 1074 | 3565 |
| 2026-12-05 | Sat **(anchor)** | **+90** | +43 | 1019 | 3596 |
| 2026-12-06 | Sun | **not yet reported** | — | — | — |
| **6-day total** | | **392** | **250** | mean **1140.8** | |

Case flow on the like-for-like Mon–Sat block is **−9.3 %** on the week (392 vs 432) but only
**−1.7 %** against the previous four Mon–Sat blocks' mean (398.8) — last week was the outlier, not
this one. Death flow is **+11.6 %** on the week (250 vs 224) and **+17.4 %** against the same
four-block mean (213.0). *Both measured on report dates, not occurrence dates.*

### 3.1b Weekend factors — re-estimated, and **used this week** for the Sunday completion only

Saturday factor = Sat increment ÷ that week's Mon–Fri mean; Sunday factor = Sun increment ÷ that
week's Mon–Sat mean.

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
| 2026-11-22 | +59 / +35 | 0.894 / 0.962 | +65 / +22 | 1.003 / 0.608 |
| 2026-11-29 | +64 / +31 | 0.870 / 0.803 | +48 / +26 | 0.667 / 0.696 |
| **2026-12-06** | **+90 / +43** | **1.490 / 1.039** | — | — |

Under the rule adopted on 2026-11-24, `1 + 0.75 × (median of all observations − 1)`:
Saturday **0.940 (cases) / 0.972 (deaths)** (n = 11), Sunday **0.985 / 0.910** (n = 10, unchanged —
no new Sunday has been observed). **Only the Sunday factors are used**, and only for the
implied-count completion in §7; the cohort Saturday is observed at +90 / +43.

**The Sunday rule is known to be biased high right now, and that is documented rather than patched
(§4.7).** The last five Sunday case factors are 0.958, 1.082, 0.870, 1.003, 0.667 and the last five
death factors 0.639, 0.944, 0.701, 0.608, 0.696 — **all five death factors below 1**, with the
all-observations median held up by an October regime (1.436, 1.367, 1.155, 1.074) that has not
recurred since 2026-10-25. Last-5 shrunk medians would be **0.968 / 0.772**.

### 3.1c Five views of the trend (parameter `r`)

The cohort week is 6/7, so the complete-block view is **Mon–Sat**, not the full week.

| view | cases | deaths |
|---|---|---|
| Mon–Sat like-for-like (392 / 432; 250 / 224) | **0.907** | 1.116 |
| Mon–Fri like-for-like (302 / 368; 207 / 193) | **0.821** | 1.073 |
| two weeks Mon–Sat (392 / 386; 250 / 217), per week | **1.004** | 1.073 |
| Mon–Sat vs the previous **four** Mon–Sat blocks' mean | **0.983** | 1.174 |
| four complete weeks on the previous four (1834 / 1929; 956 / 978), per week | **0.987** | 0.994 |

Case views span **0.821–1.004**, mean **0.940**. The two week-on-week views both measure against the
week ending 2026-11-29, whose throughput was itself inflated by catch-up of the congested week
(its trailing edge ran +27.4 %) — the mirror image of last week's problem. The three views with a
longer or wider base average **0.991**. `r` moves **1.04 → 0.97** (§4.4).

### 3.2 Day-of-week factors (increment ÷ that week's mean daily increment)

Computed on **complete** weeks before the cohort week. Two priors, because the congested week to
2026-11-22 contaminates the one that includes it:

| prior | Mon | Tue | Wed | Thu | Fri | Sat | Sun |
|---|---|---|---|---|---|---|---|
| cases, 8 weeks incl. wk to 11-22 | 0.995 | 1.010 | 1.086 | 0.977 | 0.898 | 1.032 | 1.002 |
| **cases, 7 weeks excl. wk to 11-22** | 0.978 | 0.914 | 1.094 | **1.022** | **0.940** | 1.050 | 1.002 |
| deaths, 8 weeks incl. wk to 11-22 | 1.019 | 1.040 | 1.029 | 0.974 | 0.944 | 1.105 | 0.888 |
| **deaths, 7 weeks excl. wk to 11-22** | 1.010 | 0.988 | 1.022 | **0.959** | **0.983** | 1.116 | 0.923 |

Both are quoted in §3.3; the clean prior (excluding the congested week) is the stricter test.

### 3.3 Dispersion and the trailing edge — no right-truncation deficit at the feed edge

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
| 2026-11-29 | [69, 66, 68, 87, 78] | 0.107 | [35, 37, 39, 35, 47] | 0.115 |
| **2026-12-06** | **[60, 58, 66, 67, 51]** | **0.096** | **[40, 40, 47, 49, 31]** | **0.153** |

The cohort-week case CV is the **lowest of the nine** comparable blocks. The death CV rises
0.115 → 0.153, which is mid-range (fourth of nine) and is driven by the Thu +49 / Fri +31 contrast.

**The trailing edge.** Computed on the observed **Mon–Sat** block, with the implied week mean taken
as `block total ÷ Σ(day-of-week factors Mon…Sat)` so the missing Sunday cannot contaminate the test:

| test | on the 8-week prior | on the clean 7-week prior |
|---|---|---|
| cases Thu+Fri | 59.0 vs 61.3 expected → **−3.7 %** | 59.0 vs 64.1 → **−8.0 %** |
| cases Fri alone | 51 vs 58.7 → **−13.1 %** | 51 vs 61.4 → **−17.0 %** |
| cases Sat (**the anchor day**) | 90 vs 67.4 → **+33.4 %** | 90 vs 68.6 → **+31.2 %** |
| deaths Thu+Fri | 40.0 vs 39.2 → **+2.0 %** | 40.0 vs 39.9 → **+0.2 %** |
| deaths Fri alone | 31 vs 38.6 → **−19.7 %** | 31 vs 40.4 → **−23.3 %** |
| deaths Sat (**the anchor day**) | 43 vs 45.2 → **−4.9 %** | 43 vs 45.9 → **−6.3 %** |

**There is no coherent right-truncation deficit this week.** Under Johnson et al.'s right-truncation
pattern the *last* observed days should run below expectation; here the last observed day — the
anchor Saturday — runs **+31 to +33 % above** it for cases and only −5 to −6 % for deaths, while the
deficit sits one day earlier (Friday). A weak Friday followed by a strong Saturday is the signature
of a **one-day shift within the reporting week**, not of an incomplete edge. This is the single most
important reason `μ₁` is held rather than raised (§4.1), and it is the opposite of what the week to
2026-11-22 showed (−35.2 % / −14.6 % on Thu+Fri).

### 3.4 Lumpy-backfill detector (ratio ≥ 2.0× trailing 7-day median **and** excess ≥ 30)

| | 4-week window | 8-week window | cohort-week largest single day |
|---|---|---|---|
| cases | 0 / 1768 = **0.0 %** | 0 / 3556 = **0.0 %** | 2026-12-05 **+90** vs median 60.0 → ratio **1.500 (fails)**, excess **+30 (passes)** → **no flag** |
| deaths | 0 / 978 = **0.0 %** | 0 / 1879 = **0.0 %** | 2026-12-03 +49 vs median 40.0 → ratio 1.225 (fails), excess +9 (fails) → no flag |

The Saturday +90 **passes the excess leg (exactly at the +30 threshold) while failing the ratio leg
(1.500 < 2.0)**. Seven days in the published case series have done that — 2026-07-06 (+36),
07-25 (+48), 07-27 (+30), 08-11 (+32), 10-03 (+36), 11-17 (+47) and now 12-05 (+30) — so this is a
recurring, benign pattern rather than a new one, and this instance has the **joint-smallest excess
of the seven**. It is carried as the reason the case `w_slow` is not cut *below* its pre-episode
baseline (§4.2), not as evidence of a dump. Last day actually flagged on **both** legs:
**2026-07-22** (cases +369 against a median of 63; deaths +236 against 34), **136 days** before the
anchor. The detector sees only what the pipeline **kept** — §3.7 documents one batch it is blind to
by construction.

### 3.5 The congestion gauge — quiet, and its windows disagree

Mon–Fri gauge path: 2.556, 3.107, 2.612, 3.277, 2.876, 2.975, 3.620, 5.650, 3.176, **3.858**.
Mon–Sat gauge path: 1.944, 2.568, 2.349, 2.555, 2.486, 2.643, 3.274, 4.940, 2.726, **2.910**.

Three like-for-like readings of the naive **Little's-law** waiting-time multiplier
(pool ratio ÷ throughput ratio), measured **against the pre-episode week ending 2026-11-15** —
the state that the 8.2 / 5.9 `μ₁` baseline describes:

| window | pool | confirmations | multiplier |
|---|---|---|---|
| Mon–Fri | 1180.2 → 1165.2 (**−1.3 %**) | 326 → 302 (**−7.4 %**) | **1.066** |
| Tue–Fri | 1312.5 → 1157.2 (−11.8 %) | 274 → 242 (−11.7 %) | **0.998** |
| Mon–Sat | 1263.7 → 1140.8 (−9.7 %) | 386 → 392 (+1.6 %) | **0.889** |

Mean of the three = **0.984**. *(The week-on-week readings against the week to 2026-11-29 are 1.068
(Mon–Sat) and 1.215 (Mon–Fri), both inflated because that week's throughput was itself catch-up.
They are carried in the upper tail of the `μ₁` band, not in its centre — §4.1.)*

**Pool behaviour is orderly.** The cohort-week pool runs 1197, 1244, 1194, 1117, 1074, 1019 —
a smooth **−14.9 %** drain across the week, CV 0.068, and the largest one-day fall inside the week
is **−77**. The three largest one-day falls in the whole series are −963 (2026-11-23), −483
(2026-11-13) and −315 (2026-11-09); none is in this week. The block movements that held `w_slow` up
two weeks ago are absent.

**What the gauge cannot settle.** (a) A falling pool *and* falling confirmations is equally
consistent with a draining backlog and with declining incidence; Little's law cannot separate them.
(b) The Mon–Fri and Mon–Sat windows disagree by 0.177 because of one day — the +90 Saturday — which
is exactly the day the §3.3 trailing-edge test flags as a within-week shift. (c) The pool counts
**suspects**; `national_suspected_cases_under_investigation`, the only in-repo gauge of testing /
case-finding volume, has had no value since **2026-08-05, now 122 days stale**, so the scale-up
confounder remains **entirely unobservable**.

### 3.6 Death-attribution signals — the week's one strong signal

* **(a) Mon–Sat death:case** 0.444, 0.501, 0.463, 0.580, 0.531, 0.508, 0.554, 0.558, 0.519,
  **0.638** — the **highest of the ten** blocks, **0.058 above** the previous maximum (0.580, week
  to 2026-10-25) and 0.119 above last week. **Mon–Fri d:c 0.685** is outside the entire 0.444–0.620
  Mon–Fri range.
* **(b) Implied excess.** At the previous week's Mon–Sat d:c (0.519) the cohort's 392 cases imply
  **203.4** deaths; **250** were reported → excess **+46.6** in six days. At the previous four
  weeks' mean d:c (0.535) the implied figure is 209.6 → excess **+40.4**.
* **(c) Cumulative apparent CFR** (anchored on the anchor weekday) 0.4830, 0.4824, 0.4858, 0.4875,
  0.4875, 0.4895, 0.4915, 0.4916, **0.4963**. Drift per day: −0.000086, +0.000486, +0.000243,
  +0.000000, +0.000286, +0.000286, +0.000014, **+0.000671** — the **largest of the eight readings**
  and 2.4× the next largest.
* **(d) Resolved-outcome CFR** deaths/(deaths+recovered): 0.6402 → 0.6400 → **0.6378** (−0.0022) —
  still easing.
* **(e) Unresolved share** 1 − (deaths+recovered)/cases: 0.2395 → 0.2323 → 0.2319 → **0.2218**
  (−0.0101) — the **largest weekly fall** in the table.
* **(f) Recoveries per day, Mon–Fri**: 23.6, 26.2, 21.0, **28.8** — the **highest of the ten**
  blocks.
* **(g) Death dispersion** inside the cohort week: CV 0.115 → **0.153** (fourth of nine).
* **(h) Sunday death factor** below 1 for a fifth consecutive week (§3.1b).

(a), (b), (c), (g) and (h) are the evidence for the `w_slow` rise. (d), (e) and (f) say the same
thing from the other side: **outcome ascertainment is catching up across the board** — deaths *and*
recoveries are being attached to already-confirmed cases faster than new cases are arriving. That
distinction is what fixes *which* parameter moves: the **weight** of the retrospective pathway, not
its **length** (§4.2).

### 3.7 Cadence, parser, provenance, re-issues

* Mirror reaches **2026-12-05**, level with the anchor; **no cohort-week day is parser-only**.
* **Sitrep numbering is daily and unbroken**: N°199 = 2026-11-29 → **N°205 = 2026-12-05**, six
  numbers for six days, each matching its date offset exactly — **58 consecutive daily reports**
  since N°148 = 2026-10-09.
* **Ten consecutive Sundays** before the cohort Sunday are present and ingested (2026-09-27 …
  2026-11-29), and **eleven consecutive Saturdays** including the anchor. Daily coverage over the
  42 days before the cohort Sunday is **41/42**, the one gap being Monday 2026-11-02.
* **The anchor report is a corrected re-issue, for a third consecutive week.**
  `insp_fallback.pdf_url` = `…/SitRep_N205_05-12-2026_corrige_VF.pdf` (previously N°190, N°199).
  INSP re-issues corrected daily reports, and that channel does **not** appear in
  `outdated_INSP_reports.csv` (still 5 entries, unchanged for a ninth week, last report_date 65 days
  before the anchor), so the repository's re-issue log understates revision activity.
* **github/parser conflicts**: 11 in all, **zero new since 2026-11-06** — a fourth clean week.
* **The 314-death harmonisation batch, thirty-six days on.** 2026-10-30 / N°169: parser **5372** −
  mirror **5058** = **314 deaths exactly**; the mirror value was retained. ECDC's dated update of
  3 November 2026 (carried from the 2026-11-17 run,
  <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-11-03>) states that,
  following data harmonisation, the 31 October situation report **added 314 deaths**, all from
  Ituri. **Has the published series absorbed it as a lump? No** — the largest single-day death
  increment anywhere after 2026-10-30 is **49** (2026-12-03), with 48, 47, 47, 46 behind it, and the
  dump detector is 0.0 %. But this week's **+40 to +47 excess spread over six ordinary days** is
  what the same mass looks like if it is delivered as a **drip** rather than a dump. The two
  readings cannot be separated on the permitted evidence; both are carried, the first in the
  `w_slow` mean and the second in its sd (§4.2).

### 3.8 Revision triangle against the 2026-12-01 vintage

**48 cells and aggregates** documented in the 2026-12-01 write-up (its §3.1, §3.1b, §3.5) were
re-checked against the current file — eight daily cumulative case values, eight daily cumulative
death values, seven recovery readings, seven isolation readings, nine weekly case totals, nine
weekly death totals.

* **restatements: 0**
* **back-fills: 0** (2026-10-07, 2026-10-08 and 2026-11-02 all still absent; 2026-11-02 is now
  34 days old and is a permanent resolution loss)
* **new absences at the leading edge: 0**

**Ninth consecutive clean vintage step.** This remains the single strongest argument *against* a
large `w_slow` on the case side, and it is why the case `w_slow` completes its unwind this week.

---

## 4. Model and parameters

Structure, per metric, over events that are **ever** reported:

> delay ~ (1 − w_slow) · Gamma(mean μ₁, CV c₁) + w_slow · Gamma(mean μ₂, CV c₂)

plus a report-availability grid (§4.3). Onset days within the week are weighted by the within-week
growth `r`. Every parameter is drawn — **400 000 Monte-Carlo draws, seed 20261208** — so the
published intervals are genuine delay uncertainty, not Poisson noise.

| | DRC cases | DRC deaths |
|---|---|---|
| μ₁ (median, 90 %) | **8.2 d (6.4–12.8)** ← 8.2 (6.5–12.5) | **5.9 d (4.6–9.2)** ← 5.9 (4.7–9.0) |
| c₁ | 0.65 *held* | 0.70 *held* |
| μ₂ (median, 90 %) | 24.0 d (15.0–36.0) *held* | 20.5 d (13.0–31.5) *held* |
| c₂ | 0.50 *held* | 0.55 *held* |
| **w_slow (mean, sd)** | **0.172 (0.092)** ← 0.175 (0.094) | **0.475 (0.152)** ← 0.448 (0.142) |
| report availability | daily; horizon-0 cut day **6 with P = 0.975, day 5 with P = 0.025**; lag U(0.5, 2.0) d | same |
| within-week growth r | **0.97 (0.86–1.09)** ← 1.04 (0.90–1.20) | same (shared, case-led) |
| **implied mean delay** | **10.92 d** (MC median 10.92, 90 % 7.71–15.72) ← 10.96 | **12.83 d** (MC median 12.65, 90 % 8.27–20.28) ← 12.44 |
| **denominator** | **eventually-reported cohort** (no `w_never` factor) | same |

### 4.1 μ₁ — held, and the floor is now almost non-binding

`MU1_MULT = max(FLOOR, 1 + LITTLE_WEIGHT × (LITTLE_RATIO − 1))` with
`LITTLE_RATIO = mean(1.066, 0.998, 0.889) = 0.984` (§3.5), `LITTLE_WEIGHT = 0.40` and
`FLOOR = 1.00`. The unfloored value is **0.9937**; the floor binds, so **MU1_MULT = 1.000** and
μ₁ stays at **8.2 d** (cases) and **5.9 d** (deaths).

**Four decisions, each named in the code:**

1. **The reading is still taken against the pre-episode week (2026-11-15)**, the state the 8.2 / 5.9
   baseline describes, not week on week. Measuring week on week would give 1.068 (Mon–Sat) or 1.215
   (Mon–Fri), both against a base whose throughput was itself catch-up — the mirror of the problem
   that made the 2026-11-24 run's 1.491 reading an artefact.
2. **The weight is held at 0.40** for a third run — symmetric in both directions, so it can neither
   ratchet the delay up nor talk it down.
3. **The floor is held at 1.00**, but this week it is worth almost nothing: floor-off would put
   μ₁ at 8.15 / 5.86 and move the headline by **−0.0008 (cases) / −0.0008 (deaths)** (§4.5). Holding
   it keeps the rule stable at negligible cost. *This is also the vindication of last week's floor
   call* — see §9.
4. **The band is widened**, 6.5–12.5 → **6.4–12.8** (cases) and 4.7–9.0 → **4.6–9.2** (deaths). Two
   reasons, both properly belonging to μ₁: the three gauge windows disagree by **0.177** this week
   against 0.060 last week, and the two week-on-week windows read 1.068 and 1.215. The lower tail
   carries the Mon–Sat window taken at full weight (8.2 × 0.889 = **7.29**) with margin; the upper
   tail carries the Mon–Fri week-on-week reading at full weight (8.2 × 1.215 = **9.96**) plus the
   deterioration in contact follow-up ECDC reported on 3 December (85.1 % → **81.2 %**), which if it
   persists lengthens detection.

**Why not raise μ₁ outright on the −9.3 % week-on-week throughput?** Because §3.3 says the week's
trailing edge is *not* truncated: the anchor Saturday runs **+31 to +33 %** above its day-of-week
expectation, the opposite sign to an incomplete edge, and the case dispersion is the lowest of nine
blocks. A pipeline that is slowing produces a thin, noisy trailing edge; this one produced a thick,
smooth one.

### 4.2 w_slow

**Cases 0.175 → 0.172 (−0.003), sd 0.094 → 0.092.** This completes the unwind of the 2026-11-24
dispersion-spike rise: 0.172 → 0.185 → 0.175 → **0.172**.

*For the last step down:* Mon–Fri case dispersion CV **0.096, the lowest of nine blocks**; dump
detector **0.0 %** at both 4 and 8 weeks on both metrics; **fourth** consecutive week with zero new
parser conflicts; **ninth** consecutive clean vintage step (48 cells, 0 restatements); ECDC's
3 December figures match the repository exactly at 2026-12-01; and the suspect pool now moves
smoothly (largest one-day fall inside the week **−77**, against the −963 that held `w_slow` up two
weeks ago).

*Against cutting below the baseline:* the cohort week's largest single day, **Sat 2026-12-05 +90**,
**passes the excess leg** of the dump test (+30 over a trailing median of 60) while failing the
ratio leg (1.500 < 2.0) — the seventh such day in the case series (§3.4), benign in company but not
nothing; and the anchor sitrep is a `corrigé` re-issue for a **third** consecutive week, a channel
invisible to `outdated_INSP_reports.csv`.

**Deaths: 0.448 → 0.475 (+0.027), sd 0.142 → 0.152.** This is the week's one substantive move, and
it is made on a signal that sits **outside** the observed range rather than inside it.

*The evidence (all §3.6):* Mon–Sat d:c **0.638**, highest of ten and 0.058 above the previous
maximum, with Mon–Fri d:c 0.685 outside the whole Mon–Fri range; Mon–Sat deaths **+17.4 %** against
the previous four blocks' mean while Mon–Sat cases are **−1.7 %** against theirs; an implied excess
of **+40 to +47 deaths in six days**; cumulative-CFR drift **+0.000671/day**, the largest of eight
readings; the **314-death Ituri batch still unabsorbed as a lump at 36 days**, which is what that
mass looks like delivered as a drip; and ECDC's 3 December report that contact follow-up has fallen
to **81.2 %** from 85.1 % — weaker follow-up means more deaths outside known chains, confirmed
post-mortem and attributed back retrospectively. The structural floor is unchanged: WHO DON622 put
most recent deaths in communities (63.7 %), and Africa CDC (15 Nov) notes most new cases arise
outside known contact lists.

*Why the weight and not the length.* The same week shows a broad **outcome-ascertainment catch-up**
— recoveries Mon–Fri 28.8/day (highest of ten), the unresolved share falling 0.2319 → 0.2218 (its
largest weekly fall) and the resolved-outcome CFR easing 0.6400 → 0.6378. A catch-up delivers
retrospective mass **sooner**, so μ₂ is **held** at 20.5 d rather than lengthened; what the evidence
moves is how much mass travels that pathway.

*Size.* +0.027 is about twice the typical step in this series (±0.010 to 0.013). It is taken because
the signal is outside the observed range, not inside it — but it is deliberately **not** taken to
the full implied excess: +46.6 on a 250-death six-day block is ~19 % of the block, which at face
value would justify `w_slow` near 0.55. §4.5 prices that alternative at 0.921 on the death headline
against the published 0.908.

*sd 0.142 → 0.152.* The permitted evidence cannot separate "retrospective attribution of **older**
deaths arriving now" from "a genuine rise in mortality among **this week's** confirmed cases". Both
produce a high d:c and a steep CFR drift; only the first belongs in `w_slow`. The extra width
carries that, and it also carries the unresolved question of whether the 314-death batch was a
one-off Ituri cleaning exercise or a recurring pathway.

**μ₂ and both c's are held for a fourth run.** This week's evidence bears on the *weight* of the
retrospective pathway and on nothing about its *length*, which stays unmeasurable on the permitted
evidence.

### 4.3 Report availability and the horizon-0 cut — the bet returns

Day 0 = Mon 2026-11-30. The report closing week +k has data cut `6 + 7k − L` with
`L ~ U(0.5, 2.0)` days, so for k ≥ 1 the cuts are ≈11.75, 18.75, 25.75, 32.75.

For **k = 0 the closing report is not observed**: `anchor_date` = 2026-12-05 is one day short of
`current_week_ending` = 2026-12-06, so whether a sitrep dated 2026-12-06 exists must be bet on.
**`P_CUT = {6: 0.975, 5: 0.025}`** — the highest probability this series has used, on four grounds:

* **ten consecutive Sundays** before the cohort Sunday are present and ingested, and eleven
  consecutive Saturdays;
* **sitrep numbering is daily and unbroken** — N°199 = 2026-11-29 → N°205 = 2026-12-05, six numbers
  for six days, i.e. 58 consecutive daily reports since N°148 = 2026-10-09;
* **daily coverage is 41/42** over the six weeks before the cohort Sunday, and the single gap
  (Monday 2026-11-02) is not a weekend day;
* the five earlier horizon-0 bets in this series (0.93, 0.96, 0.97, 0.975, 0.965) **all resolved
  correctly**.

The residual 0.025 is for a missed or late-ingested Sunday. §4.5 prices the exposure: a day-5 cut
would put the headline at **0.956 (cases) / 0.945 (deaths)** against the published 0.922 / 0.908, so
the whole bet is worth **+0.0009 / +0.0009** at P = 0.975 and **+0.0025 / +0.0026** at P = 0.93.

The publication lag `L ~ U(0.5, 2.0)` is **held**: it is INSP's *internal* data cut inside the
report, which the feed cannot show whatever its staleness.

### 4.4 Within-week growth `r`

`r` moves **1.04 → 0.97**, band **0.86–1.09**.

The five case views (§3.1c) split into two groups. The two week-on-week views (0.907 Mon–Sat, 0.821
Mon–Fri) both measure against the week ending 2026-11-29, whose throughput was inflated by catch-up
of the congested week; their average, 0.864, would be as much an artefact as last week's 1.115 was
in the other direction. The three views with a longer or wider base — two-week Mon–Sat 1.004,
Mon–Sat against the previous four blocks' mean 0.983, four-on-four 0.987 — average **0.991**.
`r = 0.97` sits between the two groups, leaning to the longer base. The band is 0.86–1.09 because
the five views span 0.821–1.004 and the upper tail must allow for the possibility that the week's
apparent case decline is itself an edge artefact.

**`r` is shared and case-led**, as in every earlier run. That matters more than usual this week: the
death views read 0.994–1.174, but reading the death report-date surge as *occurrence growth* would
double-count it against the `w_slow` rise in §4.2. It is counted once, as delay.

§4.5 shows the whole `r` band is worth **0.0055 (cases) / 0.0061 (deaths)** on the headline.

### 4.5 Sensitivity of the headline

All variants share one RNG stream, so their absolute level sits a little off the published medians;
**the differences are the meaningful part.**

| variant | cases | deaths |
|---|---|---|
| r = 0.86 | 0.9190 | 0.9053 |
| **r = 0.97 (published)** | **0.9218** | **0.9084** |
| r = 1.09 | 0.9245 | 0.9114 |
| cut = day 6 (Sunday report exists) | 0.9208 | 0.9076 |
| cut = day 5 (Sunday report missing) | 0.9558 | 0.9448 |
| **published 0.975 / 0.025 cut mixture** | **0.9217** | **0.9086** |
| a weaker 0.93 / 0.07 cut bet | 0.9233 | 0.9103 |
| last run's degenerate (observed) cut | 0.9208 | 0.9077 |

**The μ₁ rule** (`mu1_med = MU1_BASE × max(floor, 1 + w(0.984 − 1))`):

| weight / floor | multiplier | μ₁ cases / deaths | cases `unrep` / `still₊₄` | deaths `unrep` / `still₊₄` |
|---|---|---|---|---|
| w = 0.00, floor 1.00 (no move) | 1.0000 | 8.20 / 5.90 | 0.9218 / 0.0461 | 0.9084 / 0.0830 |
| **w = 0.40, floor 1.00 (published)** | **1.0000** | **8.20 / 5.90** | **0.9218 / 0.0461** | **0.9084 / 0.0830** |
| w = 0.40, **floor off** | 0.9937 | 8.15 / 5.86 | 0.9210 / 0.0459 | 0.9076 / 0.0830 |
| w = 1.00, floor off (full Little's law) | 0.9843 | 8.07 / 5.81 | 0.9197 / 0.0455 | 0.9067 / 0.0829 |
| the Mon–Fri window at full weight | 1.0664 | 8.74 / 6.29 | 0.9297 / 0.0489 | 0.9154 / 0.0835 |
| the Mon–Sat week-on-week reading at 0.40 | 1.0860 | 8.91 / 6.41 | 0.9319 / 0.0499 | 0.9174 / 0.0836 |

The honest range of the μ₁ call spans **0.920–0.932** on the case headline — a quarter of last
week's span, because the gauge is quiet. The published 90 % interval is **0.848–0.964**.

**The death `w_slow` move, priced:**

| w_slow (sd) | reading | deaths `unrep` | late +1 | `still₊₄` |
|---|---|---|---|---|
| 0.448 (0.142) | held at 2026-12-01 | 0.9037 | 0.388 | 0.0786 |
| **0.475 (0.152)** | **published** | **0.9085** | **0.376** | **0.0830** |
| 0.500 (0.152) | the d:c signal taken further | 0.9126 | 0.364 | 0.0879 |
| 0.550 (0.160) | the full implied excess (~19 % of the block) | 0.9214 | 0.341 | 0.0973 |

The published 90 % interval for deaths (**0.824–0.959**) contains every row of that table.

### 4.6 Attribution of the week-on-week move

Common RNG stream (seed + 13), everything on **this** run's denominator and code:

| variant | cases | deaths |
|---|---|---|
| published (this run) | 0.9218 | 0.9085 |
| `w_slow` held at 2026-12-01 | 0.9219 (+0.0002) | 0.9038 (**−0.0047**) |
| μ₁ **band** held at 2026-12-01 | 0.9218 (−0.0000) | 0.9084 (−0.0001) |
| 2026-12-01 params entirely | 0.9219 (+0.0001) | 0.9037 (−0.0048) |
| 2026-12-01 params + its r + its cut | 0.9227 (+0.0009) | 0.9046 (−0.0039) |

**On the case side nothing moved**; on the death side **essentially the whole move is `w_slow`**
(−0.0047 of a −0.0048 total parameter effect). Full like-for-like week on week:

| | 2026-12-01 (re-run here) | **2026-12-08** | move |
|---|---|---|---|
| cases `unreported_this_week` | 0.923 | **0.922** | −0.001 |
| cases `still_unreported_+4` | 0.046 | **0.046** | −0.000 |
| cases late +1 / +2 / +3 / +4 | 0.432 / 0.277 / 0.108 / 0.047 | **0.435 / 0.276 / 0.107 / 0.046** | essentially unchanged |
| deaths `unreported_this_week` | 0.905 | **0.908** | +0.004 |
| deaths `still_unreported_+4` | 0.079 | **0.083** | +0.004 |
| deaths late +1 / +2 / +3 / +4 | 0.388 / 0.223 / 0.122 / 0.072 | **0.376 / 0.224 / 0.127 / 0.075** | mass moves from +1 back into +3 / +4 |

That the 2026-12-01 line reproduces at **0.9227 / 0.9046** against its published **0.923 / 0.905**
is a regression check that this week's code is the same machine.

### 4.7 The weekend completion rule — a documented bias, not a patch

The Sunday factor is needed only to complete the cohort week for the **implied-count** block (§7).
The rule is unchanged: `1 + 0.75 × (median of all observations − 1)` → **0.985 (cases) / 0.910
(deaths)**.

It is **known to be biased high right now**. Scored on the last observed Sunday (2026-11-29) it
predicted 70.9 cases against 48 realised (**+47.8 %**) and 34.0 deaths against 26 (**+30.7 %**), and
the last five death Sunday factors are all below 1 while the all-observations median is held up by
an October regime that has not recurred since 2026-10-25. The last-5 shrunk medians would be
**0.968 / 0.772**.

**The rule is not rewritten mid-stream**, for two reasons: a rule changed on one week's miss has no
scored record, which is precisely the failure mode Beesley et al. warn against; and this quantity is
**context only** — it changes no published fraction. Both completions are reported in §7, together
with the full range implied by the observed factor span. If the next Sunday is also thin, the rule
should be re-based on a trailing window and that change can then be scored.

### 4.8 Resulting weekly PMF and the mapping to the published quantities

q_j = P(an occurrence-week event is *first* reported in report-week j), at central parameters,
**over events that are ever reported**:

| j (weeks after the occurrence week) | 0 | +1 | +2 | +3 | +4 | +5 | +6 | +7 |
|---|---|---|---|---|---|---|---|---|
| DRC **cases** q_j | **0.079** | 0.437 | 0.277 | 0.108 | 0.049 | 0.025 | 0.013 | 0.007 |
| *(2026-12-01 params, same denominator)* | *0.078* | *0.434* | *0.278* | *0.109* | *0.050* | *0.026* | | |
| DRC **deaths** q_j | **0.094** | 0.374 | 0.226 | 0.135 | 0.083 | 0.046 | 0.023 | 0.011 |
| *(2026-12-01 params, same denominator)* | *0.098* | *0.386* | *0.224* | *0.129* | *0.079* | *0.044* | | |

The case PMF is essentially unchanged. The death PMF moves mass out of q₀ and q₁ into q₃…q₇ — the
shape a heavier retrospective pathway produces.

**Mapping.** With C_k = the cumulative fraction of the week's **eventually-reported** events reported
by the end of week +k:

* `unreported_this_week` (horizon 0) = **1 − C₀**
* `late_report_fraction` (+k) = **C_k − C_{k−1}**
* `still_unreported_fraction` (+k) = **1 − C_k**

These identities hold **exactly on every one of the 400 000 sample paths** (the code cumulates C
pathwise with `np.maximum.accumulate`; the self-check re-derives the model independently on a fresh
seed, **including the horizon-0 cut mixture**, and measures the maximum pathwise error at
**< 1 × 10⁻⁹** on both metrics and both identities). The published columns are the **marginal
quantiles** of each quantity across those paths. Because C_k is non-decreasing in k pathwise, the
marginal quantiles inherit both required properties at *every* level — verified on all 19 quantile
columns (§11).

Monte-Carlo C_k medians:

| | C₀ | C₁ | C₂ | C₃ | C₄ |
|---|---|---|---|---|---|
| DRC cases | 0.078 | 0.515 | 0.794 | 0.905 | 0.954 |
| DRC deaths | 0.092 | 0.471 | 0.705 | 0.838 | 0.917 |

*Sanity.* Central-parameter q₀ = 0.079 (cases) against a realised median C₀ of 0.078; deaths 0.094
against 0.092.

**Why the medians satisfy the identities only approximately.** median(1 − C₀) and median(1 − C₄) are
exact, but the median of a sum of increments is not the sum of their medians. Cases:
median(C₄) − median(C₀) = 0.954 − 0.078 = **0.876** against the four published `late_report_fraction`
medians summing to 0.435 + 0.276 + 0.107 + 0.046 = **0.864** — a gap of **0.012**. Deaths:
0.917 − 0.092 = 0.825 against 0.376 + 0.224 + 0.127 + 0.075 = 0.802, a gap of **0.023**. Worst
per-horizon gaps: **0.012 (cases) / 0.023 (deaths)**, against the self-check tolerance of 0.025.

---

## 5. Reconciliation with the pre-2026-11-24 (legacy) basis

The published fractions are shares of the **eventually-reported** cohort. Runs before 2026-11-24
published shares of **all true** events. The two bases are related exactly by, for each sample path,

> C_k^legacy = (1 − w_never) · C_k^here

so `legacy still₊₄ = w_never + (1 − w_never) · still₊₄^here` and
`legacy late₊ₖ = (1 − w_never) · late₊ₖ^here`. With the sibling task's imported medians
(`w_never` = **0.453** cases / **0.284** deaths, same anchor 2026-12-05):

| | published here | **this run on the legacy basis** |
|---|---|---|
| cases `unreported_this_week` | **0.922** | 0.957 |
| cases `still_unreported_+4` | **0.046** | 0.478 |
| cases late +1 / +2 / +3 / +4 | **0.435 / 0.276 / 0.107 / 0.046** | 0.238 / 0.151 / 0.058 / 0.025 |
| deaths `unreported_this_week` | **0.908** | 0.934 |
| deaths `still_unreported_+4` | **0.083** | 0.344 |
| deaths late +1 / +2 / +3 / +4 | **0.376 / 0.224 / 0.127 / 0.075** | 0.270 / 0.160 / 0.091 / 0.054 |

The self-check asserts the denominator mechanically: `still₊₄` must be below 0.6 × the imported
`w_never`, or the factor is still present (§11, check H). `w_never` enters **no** published value —
it is read only for this table and for one context line in §7. That was observed directly during
this run: the sibling's 2026-12-08 file appeared between two executions (replacing its 2026-12-01
file, medians 0.447 / 0.289 → 0.453 / 0.284) and **the published CSV's md5 stayed
`1cb9356df6d2ad1ee4354fc9cf5b2e98`**.

---

## 6. The published numbers

Headline, as fractions of the cohort that will eventually be reported:

| metric | `unreported_this_week` | 50 % | 90 % |
|---|---|---|---|
| **cases** | **0.922** | 0.896–0.942 | **0.848–0.964** |
| **deaths** | **0.908** | 0.878–0.933 | **0.824–0.959** |

| metric | late +1 | late +2 | late +3 | late +4 | still +1 | still +2 | still +3 | still +4 |
|---|---|---|---|---|---|---|---|---|
| cases | 0.435 | 0.276 | 0.107 | 0.046 | 0.485 | 0.206 | 0.095 | **0.046** |
| deaths | 0.376 | 0.224 | 0.127 | 0.075 | 0.529 | 0.295 | 0.162 | **0.083** |

**Backfill speed.** Of the mass recoverable within four weeks, **82 %** (cases) and **75 %** (deaths)
arrives in the first two weeks — cases unchanged on last week (82 %), deaths slower (76 % → 75 %).
By the end of week +2 the cohort is **79 %** (cases) / **71 %** (deaths) complete; by +4,
**95 %** / **92 %**.

**Why deaths differ from cases.** Deaths have the *shorter* front end (μ₁ 5.9 d vs 8.2 d), because a
death in a treatment centre is confirmed through an already-known case — which is why
`unreported_this_week` is **lower** for deaths despite everything above. But they carry a far heavier
slow pathway (`w_slow` 0.475 vs 0.172), because community deaths are confirmed post-mortem and
attributed back retrospectively — so the very-late share is **higher** for deaths (0.083 vs 0.046),
the +3/+4 late fractions are higher, and the gap between the two metrics widened this week.

---

## 7. Implied counts (context only — the CSV carries fractions)

The report-date flow in week W is Σ_k N(W−k) · q_k, which under a geometric occurrence trajectory
with weekly factor r is N(W) · M with **M = Σ_k q_k r^(−k)** = **1.050** (cases) / **1.056**
(deaths) at r = 0.97. No `w_never` is needed, because both sides are on the eventually-reported
basis. **The cohort week is 6/7, so the week is completed with the Sunday factor (§4.7) before this
arithmetic.**

| | cases | deaths |
|---|---|---|
| observed report-date flow, Mon–Sat (6 days) | **392** | **250** |
| completed week at the published Sunday factor (0.985 / 0.910) | **456.4** | **287.9** |
| — at the last-5 Sunday factor (0.968 / 0.772) | 455.2 | 282.2 |
| — across the full observed factor span | 435.6 – 489.7 | 275.3 – 309.8 |
| ÷ M | **N ≈ 434** | **N ≈ 273** |
| reported on time (≤ 2026-12-06) | ≈ **34** | ≈ **25** |
| arriving late in +1 / +2 / +3 / +4 | ≈ **189 / 120 / 46 / 20** (total ≈ 375) | ≈ **103 / 61 / 35 / 21** (total ≈ 219) |
| still missing after +4 (very late) | ≈ **20** | ≈ **23** |

**This block is the most `r`-sensitive thing in the file and should be read loosely.** M is
Σ q_k r^(−k); at last run's r = 1.04 the same completed flows would give M ≈ 0.929 / 0.918 and
N ≈ 491 cases / 314 deaths. The published *fractions* are almost untouched by r (§4.5: the whole
band is worth 0.0055 on the headline); the implied *counts* are not.

*Context, not published:* dividing by (1 − `w_never`) from the sibling task would put the **true**
cohort at ≈794 cases / ≈381 deaths. That inflation is the other task's quantity and appears nowhere
in this CSV.

Implied cohort CFR on the eventually-reported basis: 273 / 434 = **0.629**, close to the report-date
Mon–Sat d:c of 0.638 (§3.6(a)) — as it must be, since both metrics share `r` and have nearly equal
M. **It is not an epidemiological CFR estimate**; it is a restatement of this week's report-date
ratio, and the whole argument of §4.2 is that a large part of that ratio is *delay*, not mortality.

---

## 8. What this is not

This is the **recoverable** delay among events that *will* be reported. It is a different quantity
from the **permanent undercount** (events never captured at all), which is the separate
`forecasts/underreporting/` deliverable, produced concurrently by an estimator this run does not see
the workings of. §5 is the bridge between the two. It is also not a count forecast: §7 is arithmetic
on the published fractions, not a prediction of next week's cumulative totals.

---

## 9. Scoring the 2026-12-01 forecast against what has since arrived

The data series now reaches 2026-12-05, so the previous cohort week (2026-11-23 → 2026-11-29) is
complete and six days of the following report week are observed.

| what it said | what happened | what changed here |
|---|---|---|
| **μ₁ returned to baseline 8.2 / 5.9, with the multiplier FLOORED at 1.00** rather than taken to its unfloored 0.935 | the gauge has come back to **0.984**, i.e. almost exactly the baseline the floor protected. Had the unfloored 0.935 been applied, μ₁ would have gone to 7.67 / 5.52 and would have had to be raised **+6.9 %** this week on no new information | **the floor was right, and it is held.** This week it is nearly non-binding (unfloored 0.9937, worth −0.0008 on the headline), which is the cheapest possible form of the same insurance |
| **Its reading of the congestion episode as "an episode, not a level shift"** | confirmed: Mon–Fri pool 1168.8 → 1165.2, dispersion CV 0.107 → 0.096, no block movement (largest one-day fall −77 vs −963) | the gauge is now carried with a **wider band** (6.4–12.8) because its three windows disagree by 0.177, not because its centre moved |
| **Case `w_slow` cut to 0.175, "but not all the way back to 0.172"** on the `corrigé` channel and the −963 pool fall | the `corrigé` channel persists (third week); the −963 has not recurred; but the Sat +90 is the first day to pass the dump test's **excess** leg | **−0.003 to 0.172** — the unwind completes. The near-miss on the dump test is why it stops there and not lower |
| **Death `w_slow` held at 0.448**, with the note that "nothing bears on the **weight** of the retrospective pathway" | this week something does: d:c **0.638**, outside the whole observed range; +40 to +47 excess deaths in six days; CFR drift ×2.4 | **+0.027 to 0.475**, sd 0.142 → 0.152 (§4.2). This is the first time in the series the death weight has moved on a direct measurement rather than on the standing 314-death argument |
| **Horizon-0 cut degenerate at day 6 (observed)** — the first run with no bet | the bet **returns** this week, the anchor being a Saturday | `P_CUT = {6: 0.975, 5: 0.025}`, the highest the series has used, on ten consecutive Sundays and 58 consecutive daily sitreps (§4.3) |
| **r raised to 1.04** on four views averaging 1.056 | the cohort week's Mon–Sat case flow came in at **392**, against the ≈499 its implied cohort and M predicted at r = 1.04 — an over-prediction of **+9.4 %** (+5.2 % at r = 1.00). r was set **too high** | **r cut to 0.97**, and §7 now states explicitly how `r`-sensitive the implied-count block is |
| **Its implied eventually-reported death cohort** N ≈ 272, implying ≈260 report-date deaths in the following week at r = 1.04 | realised (completed) **≈288** — an **under**-prediction of **−9.7 %**, the opposite sign to cases | that split — cases over-predicted, deaths under-predicted — is itself the d:c signal of §3.6, and it is what the `w_slow` rise encodes |
| **Weekend factors carried at Sat 0.930 / 0.965, Sun 0.985 / 0.910** (re-estimated but not used) | applied to the last observed Sunday they over-predict by **+47.8 % (cases) / +30.7 % (deaths)**; the realised Sat factors were 1.490 / 1.039, well above the carried 0.930 / 0.965 | the rule is **kept unchanged and its bias documented** (§4.7); both completions are reported in §7. Changing it on one miss would leave an unscored rule |
| **Its uncertainty #2**: "if the pool stays at ~1180 and throughput stays at ~480/week for another week, the floor should be reconsidered downward" | the pool stayed (1165.2 Mon–Fri) but throughput **did not** (302 Mon–Fri) | the condition was not met, so the floor stands. The gauge's own answer, 0.984, says the two moved together |

**What the data still cannot score.** The published quantities are defined on *occurrence* dates;
the series carries only *report* dates, so the 2026-12-01 cohort's actual fill-in profile by week of
onset is **not observable here** and never will be from this feed. What can be scored — and is,
above — are the report-date aggregates the forecast implied, the horizon-0 availability call, the
weekend factors, the direction of the gauge, and the floor decision.

---

## 10. Main uncertainties, and what the permitted evidence cannot settle

1. **Is the death signal delay, or mortality?** The whole `w_slow` rise rests on being able to read a
   d:c of 0.638 and a CFR drift of +0.000671/day as *retrospective attribution of older deaths*
   rather than as *more of this week's cases dying*. The permitted evidence cannot separate them:
   the series carries no date of death and no onset date, only report dates. The supporting evidence
   (recoveries at a series high, the unresolved share falling hardest in the table) says outcome
   **ascertainment** accelerated, which favours the delay reading — but it does not prove it. This is
   carried in the sd (0.152), and §4.5 prices the whole range 0.448–0.550 at 0.904–0.921 on the
   death headline.
2. **The 314-death batch is still unresolved in kind, at 36 days.** Whether it was a one-off
   whole-outbreak Ituri cleaning exercise (little bearing on this cohort) or a recurring pathway
   (full bearing) cannot be settled here. This week's +40 to +47 excess is consistent with it being
   delivered as a drip — and equally consistent with it never arriving and the excess being
   something else.
3. **One day drives the gauge's disagreement.** The Mon–Fri window reads 1.066 and the Mon–Sat
   window 0.889; the difference is the +90 Saturday. Whether that Saturday is a genuine surge, a
   within-week shift from a thin Friday, or a small batch is not determinable from a cumulative
   series. It is carried in the μ₁ band, not its centre.
4. **The testing / case-finding scale-up confounder is unobservable.**
   `national_suspected_cases_under_investigation` has been frozen since **2026-08-05, 122 days**, so
   a faster pipeline cannot be separated from a wider or narrower alert net. A falling suspect pool
   with falling confirmations is equally consistent with a draining backlog and with declining
   incidence.
5. **No reporting triangle exists.** The repository carries cumulative totals by *report* date, not a
   reference-date × report-date triangle. The delay distribution is **imposed from literature and
   in-repo congestion / lumpiness calibration**, not estimated by chain-ladder. Every μ and CV is an
   assumption disciplined by evidence, not a fit.
6. **The horizon-0 report is a bet again**, and it is the largest single exposure in the file: a
   day-5 cut would move the case headline from 0.922 to 0.956. P = 0.975 rests on cadence evidence,
   not on observation.
7. **Revision activity is partly invisible.** `outdated_INSP_reports.csv` has not moved in nine
   weeks, yet the anchor report's own PDF is a `corrigé` for the third week running. The
   repository's re-issue log understates corrections, and the dump detector sees only what the
   pipeline kept.
8. **Thin corroboration of the cohort week.** ECDC's latest dated update (3 December, data to
   1 December) matches the repository exactly at 2026-12-01, but that is **cohort day 2**; days 3–7
   have no independent confirmation at this cutoff.
9. **The completion rule is known to be biased high** and was deliberately not changed (§4.7). It
   affects only §7.
10. **Security and access**, which the 2018–19 literature identifies as a first-order driver of
    reporting delay, are not quantified in any in-repo file; only qualitative statements are
    available (Africa CDC, 15 November: surveillance and contact tracing in Ituri constrained by
    insecurity and restricted access; ECDC, 3 December: contact follow-up down to 81.2 %, "limited
    follow-up of contacts").

---

## 11. Self-check

`reasoning/code/late_reporting_selfcheck_2026-12-08.py` — **1389 checks, 0 failures**:

* **A** header matches the contract byte for byte **and matches the 2026-12-01 deliverable**;
  **18** data rows; **row ordering identical to 2026-12-01_full.csv**; DRC only; 9 rows per metric;
  one `unreported_this_week` and four each of the other two quantities per metric.
* **B** `forecast_date`, `anchor_date` and `current_week_ending` re-derived independently from
  `data/processed/DRC_numerical_data_daily.csv` and the calendar: 2026-12-08 / 2026-12-05 /
  2026-12-06, with anchor values 12 758 / 6 332; it asserts the anchor is a **Saturday**, that
  `anchor_date < current_week_ending`, that the cohort week is **6/7**, and that the missing day is
  the cohort Sunday.
* **C** horizon labels `0`, `+1`…`+4`, `horizon_week_ending = current_week_ending + 7k`, and a
  literal match against the runtime contract's 2026-12-13 / 12-20 / 12-27 / 2027-01-03.
* **D** every value is a 3-decimal fraction in [0, 1].
* **E** `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on every row.
* **F** `still_unreported` non-increasing in k **and** ≤ `unreported_this_week` at **all 19**
  quantile levels, both metrics.
* **G** the model is **re-implemented independently** inside the self-check on a fresh seed
  (120 000 draws) from the parameters in `_late_params_2026-12-08.json`, **including the horizon-0
  cut mixture**; the three identities hold exactly on those paths (max error < 1 × 10⁻⁹), the
  replicated medians reproduce every published median, and the medians satisfy the identities within
  tolerance 0.025 (worst gaps 0.012 cases / 0.023 deaths). It also asserts
  `P_CUT = {6: 0.975, 5: 0.025}` summing to 1, and that `mu1_med` really is `MU1_BASE ×` the floored
  Little's-law multiplier applied to the three recorded windows.
* **H** the denominator is the eventually-reported cohort: `still₊₄` (0.046 / 0.083) is far below the
  imported permanent undercount (0.453 / 0.284), so the `(1 − w_never)` factor is demonstrably
  absent.
* **I** the anchor values, the cohort-week report-date flow (392 / 250), its 6-day count, the
  cumulative-difference arithmetic behind it, and the completion arithmetic all match the repository
  series.

Every current-outbreak figure in this file traces to a file under `data/processed/` or
`forecasts/`; every web input carries a URL and a retrieval date in §1.3; and every CSV value is
produced by `reasoning/code/late_reporting_nowcast_2026-12-08.py` from the named parameters, not
typed in.
