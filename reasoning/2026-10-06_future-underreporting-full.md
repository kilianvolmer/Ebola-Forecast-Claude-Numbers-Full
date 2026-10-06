# Reporting-delay / backfill nowcast — 2026 Bundibugyo EVD outbreak (DRC)

**forecast_date:** 2026-10-06
**information cutoff:** 2026-10-06T01:00Z
**current_week_ending:** 2026-10-04 (the latest Sunday on or before forecast_date; cohort week Mon 2026-09-28 → Sun 2026-10-04)
**anchor_date:** 2026-10-02 — cumulative confirmed **8442 cases / 4080 deaths**
**Output CSV:** `forecasts/future_underreporting/2026-10-06_full.csv` — **18 rows, DRC only**
**Prior run:** `forecasts/future_underreporting/2026-09-29_full.csv` / `reasoning/2026-09-29_future-underreporting-full.md` — scored in §9, used as a prior, not copied.

> **What this is.** A nowcast of *recoverable* reporting delay for the **most recent reporting
> week's occurrence cohort**: of the cases (by symptom-onset date) and deaths (by date of death)
> occurring in **2026-09-28 → 2026-10-04** *that will eventually be reported as confirmed*, what
> fraction was **not** reported by the end of that week, and how that missing mass arrives as
> **late reports** over the four following weeks. It is **not** a four-week count forecast, and it
> **excludes** never-reported cases and deaths — those are the separate underreporting task, whose
> output is imported here as a single parameter and bridged in §8.

**Headline — almost every signal that argued for a longer, lumpier delay last week has reverted,
and the catch-up the last two runs predicted has arrived.** Five things moved together.
(i) **Report-date dispersion collapsed back to normal on both metrics**: raw CV of genuine daily
increments 0.261 → **0.169** (cases) and 0.397 → **0.185** (deaths); detrended 0.248 → **0.130** and
0.376 → **0.172**. Three of those four readings are now *below* the median of the eight complete
weeks before (§3.2). (ii) **The 2026-09-26 death near-dump did not start a run**: +49 on 09-26 was
followed by +23 on 09-27, and the five cohort-week days (30/28/36/24/38) peak at a ratio of 1.357 to
their trailing median (§3.3). (iii) **The congestion gauge reversed for the first time in four
weeks** — with the corrupted 09-23/24/25 isolation readings now *fixed in the feed*, stock ÷
confirmations runs 1.496 → 1.900 → 2.194 → **1.855**: the pending pool is flat (840 → 833) while
weekly confirmations rose 17% (§3.4). (iv) **The two-week report-date decline halted**: the
like-for-like Mon–Fri flow, which needs no completion assumption at all, is **326 vs 256 cases
(1.273)** and **156 vs 120 deaths (1.300)** (§3.1). (v) The death-attribution brakes strengthened:
apparent-CFR drift is **−0.000038/day**, the flattest reading in the series, and the
resolved-outcome CFR keeps falling (§3.5).

Against that, one genuinely new signal points the other way: the **retrospective channel is now
directly visible**. INSP re-issued a second sitrep in two weeks — **N°140 of 2026-10-01 superseded
by N°141 on 2026-10-05, inside the cohort week** — and this is the **first vintage step in this
series that is not clean**: three isolation cells were restated and six previously absent interior
cells were back-filled (§3.6, §3.7). ECDC states plainly that DRC confirmed case and death data are
"under continuous review and harmonisation" (§1.3).

Net: `w_slow` is **cut** on both metrics (cases 0.195 → **0.175**, deaths 0.415 → **0.390**) and μ₁
eased 0.3 / 0.2 d. Measured on this run's own machinery, that revision is worth **−0.004** (cases)
and **−0.007** (deaths) on `unreported_this_week` (§4.5). The published headline moves less than that
on cases — **0.955 → 0.954** — because the dedicated undercount estimator's same-date 2026-10-06
output raised the imported permanent fraction (cases 0.427 → **0.449**), which pushes `1 − C₀` back
up by +0.002. Deaths go **0.922 → 0.918** (their imported fraction barely moved, 0.271 → 0.273).
The one quantity that moved materially is `still_unreported_+4` on cases, **0.461 → 0.478**, and
**that rise is entirely imported**: the pipeline-beyond-+4 term this model owns *fell*, 0.036 →
**0.031** (§4.5, §8).

---

## 1. Sources

### 1.1 Current-outbreak data — repository only

Every current-outbreak figure in this file traces to a file under `data/processed/` or
`forecasts/`. No current-outbreak count was taken from the web (the ECDC cross-check in §1.3 is a
corroboration of the in-repo series, not an input).

| File | What is used |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC daily cumulative confirmed cases / deaths / recovered / suspected-in-isolation, **2026-05-14 → 2026-10-02 (134 rows**, 6 more than the 2026-09-29 run). Cohort-week opening boundary observed (cases **8116**, deaths **3924** at 2026-09-27); **closing boundary 2026-10-04 is NOT in the feed** — the last row is 2026-10-02 (cases **8442**, deaths **4080**). Recoveries now run to **2213 (10-02)** and isolation to **846 (10-02)**: both columns, dead or corrupted at the last run, are readable again |
| `data/processed/DRC_numerical_data_daily_metadata.json` | `github` block: the mirror's `latest_date` is **2026-10-02** on all four live columns — it has caught up from five days behind. `insp_fallback`: the direct scrape of **N°141 = 2026-10-01**, `https://insp.cd/sitrep-n141-mve-bdbv-01-10-2026/`, returning **no usable values**. `github_parser_conflicts`: **8 conflicts since 2026-09-20**, all resolved `github_retained` (§3.6). `national_cumulative_suspected_cases` / `…_under_investigation` still stop at **2026-08-04/05**, `…_suspected_deaths` at **2026-07-11** |
| `data/processed/outdated_INSP_reports.csv` | Log of superseded INSP sitreps. **A fifth entry appeared this week** (`moved_at 2026-10-05`): report_date **2026-10-01**, N°**140**, superseded by `2026-10-01_n141_INSP_report.pdf`. The second publisher-side re-issue in two weeks, after none in the previous eight |
| `forecasts/underreporting/2026-10-06_full.csv` | The dedicated **permanent-undercount** estimator's own 2026-10-06 output, imported verbatim as `w_never` (§4.2). It is **same-date and same-anchor (2026-10-02)** as this forecast, so no staleness widening applies. DRC `underreporting_rate` medians **0.449** (cases) and **0.273** (deaths). It appeared in the tree *while this run was in progress* (five other forecasting agents run concurrently here); the version used has md5 `d45592761b2b4bf4326a7e2b51984eb5`, and §9c records what the earlier 2026-09-29 input would have produced |
| `reasoning/2026-09-29_future-underreporting-full.md` | The prior run — its documented cumulative cells are the earlier **vintage** for the revision check (§3.7), its completion estimate and its congestion call are scored in §9, and its parameters are the starting point for §4 |

Uganda is out of scope: the deliverable is **DRC only** (§6).

**Data quality.** Across all 134 rows: **0 monotonicity violations** on cumulative cases, deaths and
recoveries; **0 ordering violations**; no calendar day without a row since 2026-08-01. Two things
changed for the better since the last run and one for the worse:

* **The `recovered` and `isolation` mis-parse of 09-23/24/25 has been corrected in the feed.** The
  last run saw `recovered` = 70 / 56 / 43 (rejected) and `isolation` = 453 / 446 / 474 (accepted,
  and judged an artefact). The GitHub mirror has since caught up and the feed now carries
  **1966 / 2001 / 2033** and **893 / 848 / 828**. The prior run's parser-artefact call is
  **confirmed by the data** (§9a).
* **The `deaths` cell on 2026-09-16, absent at the last run, is now present (3605).** Weekly totals
  in this file are nevertheless still taken as **differences of cumulative values at the week
  boundaries**, never as sums of daily increments; the evidence script prints the boundary dates it
  used for every week.
* **The direct INSP grid parser is now broken on the headline columns.** From **N°136 (2026-09-27)**
  onward the parser's `confirmed_deaths` field returns exactly *that day's new confirmed cases*
  (49, 55, 53, 76 against 8116−8067 = 49, 8171−8116 = 55, 8224−8171 = 53, 8300−8224 = 76), and on
  N°141 the parse degenerates entirely (4 / 2). Every confirmed-case and confirmed-death value for
  the **whole cohort week** therefore rests on the GitHub mirror alone, with no second in-repo
  source. §1.3 gives the only independent corroboration available.

### 1.2 Method and delay-shape literature (web, public, non-actionable)

Nowcasting / right-truncation method:

* **Tariq A, Yan P, Bleichrodt A, Chowell G (2025).** *Nowcast-It: A Practical Toolbox for Real-Time
  Adjustment of Reporting Delays in Epidemic Surveillance.* **Viruses** 17(12):1598,
  doi:10.3390/v17121598 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/> (carried from the
  2026-09-29 run). "real-time reports of current disease burden often substantially underestimate
  the number of cases"; on **weekly Ebola data from the DRC** they tested delay windows
  *m* = 3, 6, 7, 8, 9, 11 and selected **m = 7 weeks**. This is the published warrant for letting
  the delay parameters move each run **in either direction** rather than holding a fixed PMF — and
  this week it is the warrant for moving them *down*.
* **CDC (2026).** *Use of Nowcasting to Estimate Real-Time Transmission Trends During a Measles
  Outbreak — South Carolina, October 2025–March 2026.* **MMWR** 75(33) —
  <https://www.cdc.gov/mmwr/volumes/75/wr/mm7533a1.htm> (carried). "provisional counts were less
  complete at the end of the observation period" because of "reporting delays and backfilling"; on
  one date the provisional data held only **"25.7% of final counts"**. An independent contemporary
  demonstration that the *latest* point of a provisional series can be badly incomplete; their
  2–3-day onset→report median is a *fast*, routine-access system, i.e. a lower bound on what an
  insecure, geographically expanding DRC response can achieve.
* **Johnson KE, Tang ML, Tyszka E, et al.** *Baseline nowcasting methods for handling delays in
  epidemiological data.* **Wellcome Open Res** 10:614, doi:10.12688/wellcomeopenres.25027.2 —
  <https://pmc.ncbi.nlm.nih.gov/articles/PMC13005074/> (carried). "Reporting delays can create
  downward bias in the latest data." Its chain-ladder machinery is what §3.7 applies to the only
  triangle this repository contains.
* **McGough SF, Johansson MA, Lipsitch M, Menzies NA (2020).** *Nowcasting by Bayesian Smoothing.*
  **PLoS Comput Biol** 16(4):e1007735 (carried) — the delay-probability vector β_d over a reporting
  triangle, with occurred-but-not-yet-reported estimated as N_t = Σ_d n_{t,d}. **This is the
  structure adopted in §4**, with β_d supplied from literature + in-repo calibration rather than
  learned from a reference-time triangle (§10.1).
* **Charniga K, Park SW, Akhmetzhanov AR, et al. (2024).** *Best practices for estimating and
  reporting epidemiological delay distributions.* arXiv:2405.08841 (carried) — "delays are often
  right truncated when being estimated in real time"; and, the reason the within-week growth `r` is
  carried explicitly, "during a rapidly growing or declining outbreak, overrepresentation or
  underrepresentation, respectively, of recently infected cases in the data can lead to bias".
* **Beesley LJ, Osthus D, Del Valle SY (2022).** *Addressing delayed case reporting in infectious
  disease forecast modeling.* **PLoS Comput Biol** 18:e1010115 (carried) — "forecasting models may
  often underestimate the current and future disease burden". Its counsel against chasing short runs
  of movement in an indirectly identified parameter is why this week's cut is **partial** (0.195 →
  0.175, not → 0.160) even though the dispersion evidence fully reverted.

EVD reporting-delay magnitudes (carried from the 2026-09-29 run, where each was re-verified; none
moved and no new verification was attempted this week):

| Source | Verbatim estimate |
|---|---|
| Akhmetzhanov AR, Lee H, Jung SM, Kayano T, Yuan B, Nishiura H (2019), *Analyzing and forecasting the Ebola incidence in North Kivu, DRC, from 2018-19 in real time*, **Epidemics** 27:123–131, doi:10.1016/j.epidem.2019.05.002 | "The mean reporting delay was estimated at **11.6 days (95% CI: 11.3, 11.9)**." Also: "**It should be remembered that the latest count of cases is likely underestimated in real time**" |
| Tariq A, Roosa K, Mizumoto K, Chowell G (2019), *Assessing reporting delays and the effective reproduction number: The Ebola epidemic in DRC, May 2018-January 2019*, **Epidemics** 26:128–133, doi:10.1016/j.epidem.2019.01.003 | "The average reporting delay exhibited **81.1% decline** from a mean of 17.4 weeks … to **3.3 weeks (95% CI 2.7-4.2) in September, 2018**." And "**deliberate attacks on the health care workers has hindered epidemiological surveillance activities, leading to substantial reporting delays**" |
| Mizumoto K, Tariq A, Roosa K, Kong J, Yan P, Chowell G (2019), **Euro Surveill** 24(42):1900588, doi:10.2807/1560-7917.ES.2019.24.42.1900588 | **11.02 d (CI 10.28–11.8), September 2019** — carried as a corroborating magnitude only |

**The three mature-response DRC EVD benchmarks agree at 11.0 / 11.6 / 11.9 d.** All derive from
**weekly** WHO sitreps and so carry up to a week of aggregation lag that does not apply to INSP's
**daily** publication, which is why this file's case mean sits a little beneath the band. This run:
**10.39 d (cases) / 11.23 d (deaths)**, against 10.96 / 11.73 last run and 10.14 / 11.12 the run
before. The death mean is inside the band; the case mean is 0.6 d under it.

### 1.3 Public qualitative context on this outbreak (web) — no figures taken as inputs

* **ECDC, *Ebola disease outbreak in the Democratic Republic of the Congo and Uganda*,
  epidemiological update page, last updated 2026-10-05 16:30** —
  <https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda> (retrieved
  2026-10-06; published before this run's cutoff). Verbatim:
  * As of 3 October 2026, DRC has reported "**8 442 confirmed cases, including 4 080 related
    deaths (from data up until 2 October)**".
  * "**Data reported by DRC on confirmed cases and deaths are under continuous review and
    harmonisation.**"
  * "**64 of 167 health zones are currently affected across the seven provinces**", Ituri most
    heavily affected, then North Kivu, Haut-Uélé, Tshopo, Bas-Uélé, South Kivu, Sud Ubangi.

  Three uses. First, **independent corroboration of the in-repo anchor**: ECDC's 8 442 / 4 080 "from
  data up until 2 October" is **identical** to the in-repo series at 2026-10-02. That is the only
  external check available on a cohort week whose values rest on a single in-repo source (§1.1), and
  it passes exactly. No disagreement with the series to record. Second, the "continuous review and
  harmonisation" sentence is an explicit, publisher-adjacent statement that the leading edge of this
  series is provisional — one of the two reasons `w_slow` is not cut all the way back (§4). Third,
  geographic expansion continues but has **slowed**: 63 health zones at the 25 September WHO DON →
  **64** at 5 October, i.e. +1 in 10 days against +2 in the preceding 14. That is why μ₁ is allowed
  to fall at all rather than being held for expansion.

* **WHO, Disease Outbreak News, *Ebola disease caused by Bundibugyo virus — Democratic Republic of
  the Congo*, 2026-DON618, published 25 September 2026** —
  <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618> (carried from the
  2026-09-29 run; re-checked 2026-10-06 — the WHO outbreak situation page
  <https://www.who.int/emergencies/situations/ebola-outbreak---drc-2026> lists **nothing newer than
  25 September**, so DON618 is still the current DON at this cutoff). Verbatim, still load-bearing:
  "conflict, insecurity, displacement, and limited access to basic services continue to affect
  outbreak control"; these constraints "continue to hamper **surveillance, case finding, contact
  tracing** …"; "the aggregate national trend conceals substantial variation in transmission
  intensity across affected provinces and health zones".

* **CDC, *Notes from the Field: Characteristics and Monitoring of the 2026 Outbreak of Ebola Disease
  Caused by Bundibugyo Virus — Democratic Republic of the Congo, August 2026*, MMWR 75(35),
  published 10 September 2026** — <https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm> (retrieved
  2026-10-06; re-verified this run for the single parameter it supports). Verbatim, population-level
  surveillance findings only: "**More than one half (59%) of confirmed Ebola deaths are occurring
  outside an Ebola treatment unit (ETU)**" (target 0%); **alerts investigated within 24 hours 83%**
  (target >90%); **contact tracing completeness 82%** (target >95%); **new cases who were known
  contacts 15–20%** (target >90%); and "Current data were not available for several response
  indicators … underscoring ongoing data gaps in this complex public health response."

  Why this is in a delay forecast: the **59% community-death share** is the structural reason the
  death channel keeps a heavier lumpy weight than the case channel even in a quiet week — a death
  outside an ETU reaches the confirmed count through post-mortem confirmation and retrospective
  attribution, not through an already-open case record. The 83% / 82% / 15–20% indicators are the
  population-level evidence that detection is not instantaneous, consistent with a mean delay near
  10–11 d rather than near 3 d.

**Deliberately not used.** Searches surfaced material on this outbreak that mixes surveillance
context with operational and clinical content. Nothing of that kind was opened, summarised or used:
no laboratory, diagnostic, sample-handling, clinical-management, vaccination or protocol detail
appears anywhere in this file or in the code, and no parameter here derives from any such source.
Where a source mixed the two (the MMWR Notes from the Field above), only the high-level
population-surveillance findings listed were taken.

### 1.4 Scripts (in-repo, re-runnable)

| Script | What it does |
|---|---|
| `reasoning/code/late_reporting_evidence_2026-10-06.py` | All of §3 and §9: weekly totals by cumulative-boundary differencing, day-of-week factors and the completion of the partial week, dispersion (raw and detrended), the batch detector, the congestion gauge, death-attribution signals, cadence / parser / re-issue state, the vintage revision check, and the scoring of the 2026-09-29 run. Writes `reasoning/code/_late_evidence_2026-10-06.json`. **Sets no parameter — it only measures.** |
| `reasoning/code/late_reporting_nowcast_2026-10-06.py` | §4–§8: the delay PMF, the 400 000-draw Monte Carlo, the published quantiles, the sensitivity and revision-attribution blocks, the week-on-week decomposition and the implied counts. **Writes `forecasts/future_underreporting/2026-10-06_full.csv`** and `reasoning/code/_late_params_2026-10-06.json`. Every judgement call is a named constant with its evidence in the comment beside it. |
| `reasoning/code/late_reporting_selfcheck_2026-10-06.py` | §11: re-derives the frame from the series and verifies every requirement in the task spec against the written CSV. Exit 0 iff all pass. |

Run order: evidence → nowcast → selfcheck. Seed **20261006**, 400 000 draws; re-running reproduces
the CSV byte for byte given the same `forecasts/underreporting/2026-10-06_full.csv`
(md5 `d45592761b2b4bf4326a7e2b51984eb5`).

---

## 2. Frame

* **Country.** **DRC only.** Active transmission, **64 of 167 health zones across seven provinces**.
* **forecast_date** = **2026-10-06**; information cutoff **2026-10-06T01:00Z**.
* **anchor_date** = **2026-10-02**, the latest date on or before the cutoff on which the DRC series
  reports a cumulative confirmed value. **anchor** = cases **8442**, deaths **4080** (both from the
  same row). The feed is **4 days** stale at forecast_date (last run: 3).
* **current_week_ending** = **2026-10-04**, the latest Sunday on or before forecast_date (verified:
  2026-10-04 is a Sunday, 2026-10-06 is a Tuesday). The **cohort** is cases with symptom onset, and
  deaths with date of death, in **Mon 2026-09-28 → Sun 2026-10-04**, restricted to those that will
  eventually be reported as confirmed.
* **Observability.** The cohort week is **5/7 observed** — the feed stops at Fri 2026-10-02, so
  **Sat 10-03 and Sun 10-04 are missing**. Worse than last week's 6/7, and again the missing days
  are the *closing* ones. This is the single biggest driver of the interval width on horizon 0
  (§4.4, §10.3).
* **Horizon 0** is the last sitrep published *within* the cohort week. Sitrep cadence is an unbroken
  **1.000 reports/day** (N°59 = 2026-07-12 → N°139 = 2026-09-30: 81 numbers over 81 days; then N°140
  and N°141 both dated 2026-10-01 — the re-issue consumed a number — and a 2026-10-02 value from the
  mirror). Reports dated 10-03 and 10-04 are therefore expected to exist but are **not in the
  repository**; §4.1 encodes that as a 0.88 / 0.08 / 0.04 mixture over the horizon-0 data-cut day.
* **Occurrence definition.** Cases = date of symptom onset; deaths = date of death (McGough et al.
  2020). This is what makes horizon 0 large: a case with onset on Sun 2026-10-04 has essentially no
  chance of appearing in a report dated 2026-10-04.
* **Horizons.** +1 = **2026-10-11**, +2 = **2026-10-18**, +3 = **2026-10-25**, +4 = **2026-11-01** —
  verified as the first four Sundays strictly after forecast_date, and equal to
  `current_week_ending` + 7k.

---

## 3. Truncation and delay-shape evidence (arithmetic)

All of this section is produced by `late_reporting_evidence_2026-10-06.py`; the figures below are
its printed output.

### 3.1 Weekly report-date totals — the two-week decline has halted

Mon–Sun weeks labelled by their ending Sunday. Every total is a difference of **cumulative** values
at the week boundaries, so interior missing cells never drop a day.

| week ending | new confirmed cases | new confirmed deaths | d:c | days observed |
|---|---|---|---|---|
| 2026-08-09 | 579 | 304 | 0.525 | 7 |
| 2026-08-16 | 640 | 367 | 0.573 | 7 |
| 2026-08-23 | 563 | 302 | 0.536 | 7 |
| 2026-08-30 | 516 | 270 | 0.523 | 7 |
| 2026-09-06 | 586 | 276 | 0.471 | 7 |
| 2026-09-13 | 572 | 284 | 0.497 | 7 |
| 2026-09-20 | 475 | 222 | 0.467 | 7 |
| 2026-09-27 | 383 | 192 | 0.501 | 7 |
| **2026-10-04** | **326 observed (5 d) → 449.2 completed** | **156 → 222.1 completed** | **0.479** | **5** |

Week-on-week ratios: cases 0.976 → 0.830 → 0.806 → **1.173**; deaths 1.029 → 0.782 → 0.865 →
**1.157**.

**The turn-up does not depend on the completion.** Like-for-like **Mon–Fri only**, which uses no
day-of-week factor at all: cases **8442 − 8116 = 326** this week against **7989 − 7733 = 256** last
week = **1.273**; deaths **4080 − 3924 = 156** against **3852 − 3732 = 120** = **1.300**. The rise is
in the raw data.

**Completing the missing Saturday and Sunday.** Day-of-week factors over the eight complete weeks
ending 2026-09-27 (genuine consecutive-day increments only; overall mean 77.23 cases/day,
39.35 deaths/day):

| | Mon | Tue | Wed | Thu | Fri | Sat | Sun |
|---|---|---|---|---|---|---|---|
| cases, mean/day (factor) | 72.5 (0.939) | 79.0 (1.023) | 84.9 (1.099) | 73.1 (0.947) | 82.9 (1.073) | 80.5 (1.042) | 67.8 (0.877) |
| deaths, mean/day (factor) | 41.4 (1.052) | 41.1 (1.045) | 36.9 (0.937) | 35.6 (0.904) | 38.5 (0.978) | 41.6 (1.058) | 40.4 (1.026) |

Mon–Fri is **0.7258** of a case week and **0.7023** of a death week (against the naive 5/7 = 0.7143).
Completed: **326 / 0.7258 = 449.2 cases** and **156 / 0.7023 = 222.1 deaths** (flat scale-up 456.4 /
218.4 — within 1.6% and 1.7%). The completion feeds only the §3.4 denominator and the §7 implied
counts; **no published fraction depends on it.** Its calibration is scored in §9a: the prior run's
equivalent 6/7 completion was accurate to −0.3% / +3.2%.

Cohort-week daily increments — five genuine single-day observations for both metrics:

| date | cases | deaths |
|---|---|---|
| Mon 2026-09-28 | +55 | +30 |
| Tue 09-29 | +53 | +28 |
| Wed 09-30 | +76 | +36 |
| Thu 10-01 | +76 | +24 |
| Fri 10-02 | +66 | +38 |
| Sat 10-03, Sun 10-04 | *missing* | *missing* |

### 3.2 Dispersion — the spike has reverted on both metrics

Dispersion of *genuine* single-day increments, with a detrended version that removes the within-week
log-linear trend so a rising or falling week is not penalised:

| week ending | cases n | raw CV | slope | detrended CV | deaths n | raw CV | slope | detrended CV |
|---|---|---|---|---|---|---|---|---|
| 2026-08-09 | 5 | 0.112 | 1.011 | 0.114 | 5 | 0.202 | 0.993 | 0.207 |
| 2026-08-16 | 7 | 0.248 | 1.008 | 0.256 | 7 | 0.215 | 0.991 | 0.218 |
| 2026-08-23 | 7 | 0.180 | 0.939 | 0.129 | 7 | 0.162 | 0.966 | 0.140 |
| 2026-08-30 | 7 | 0.187 | 1.016 | 0.182 | 7 | 0.159 | 1.047 | 0.127 |
| 2026-09-06 | 7 | 0.117 | 1.010 | 0.119 | 7 | 0.295 | 1.012 | 0.311 |
| 2026-09-13 | 7 | 0.167 | 0.976 | 0.166 | 7 | 0.110 | 0.975 | 0.097 |
| 2026-09-20 | 7 | 0.151 | 0.962 | 0.116 | 7 | 0.150 | 0.980 | 0.151 |
| 2026-09-27 | 7 | **0.261** | 1.041 | **0.248** | 7 | **0.397** | 1.046 | **0.376** |
| **2026-10-04** | **5** | **0.169** | 1.075 | **0.130** | **5** | **0.185** | 1.032 | **0.172** |

(The 2026-09-27 row is now complete at 7 days; the prior run saw it at 6 days as 0.277 / 0.250 and
0.416 / 0.370. The seventh day did not change its character.)

Against the **median of the eight complete weeks before the cohort week**:

| | cohort week | 8-week median | |
|---|---|---|---|
| cases raw CV | 0.169 | 0.173 | **below** |
| cases detrended CV | 0.130 | 0.147 | **below** |
| deaths raw CV | 0.185 | 0.182 | at (+1.6%) |
| deaths detrended CV | 0.172 | 0.179 | **below** |

**Three of four readings are below the eight-week median and the fourth is on it.** Last week both
metrics were at series maxima on both measures. The whole of the 2026-09-29 `w_slow` rise rested on
that spike, and the spike has not persisted.

The within-week slope is still positive (+7.5%/day cases, +3.2%/day deaths), but on a week whose
*total* is up 17% rather than down 20% — a rising slope inside a rising week is ordinary growth, not
the dip-and-recover fingerprint of an interrupted stream that the last run read.

The standing caution applies in this direction too: a *report-date* dispersion statistic bounds the
**variance** of the daily reporting process, not its **mean**. It argues about `w_slow` and is close
to silent about a long routine μ₁ (§10.5).

### 3.3 How much of the missing mass is *demonstrably* lumpy

Detector: a genuine one-day increment above **2.0× the trailing 7-day median** *and* at least **30
events above it**.

* 4 weeks ending 2026-10-04: cases **0 / 1756 = 0.0%**; deaths **0 / 854 = 0.0%**
* 8 weeks ending 2026-10-04: cases **0 / 4061 = 0.0%**; deaths **0 / 2069 = 0.0%**
* Last flagged dump on either metric: **2026-07-22 — 74 days before the week end**

Cohort-week maxima, and what became of last week's near-dump:

| metric | largest cohort-week day | increment | trailing 7-day median | ratio | excess |
|---|---|---|---|---|---|
| cases | Wed 09-30 / Thu 10-01 | +76 | 55 | **1.382** | +21 |
| deaths | Fri 10-02 | +38 | 28 | **1.357** | +10 |

Last week's finding was a death day at **ratio 2.130** (+49 on 09-26 against a trailing median of 23,
excess 26), sitting *at* the data cut, which the prior run read as "a batch still in progress". **It
was not.** The very next day, 09-27, came in at **+23 (ratio 0.852)**, and the five cohort-week days
peak at 1.357. On the evidence now available the 09-26 lump was a one-day event that closed, not the
opening of a backlog discharge. That reading is the single largest input to the death `w_slow` cut in
§4.

Two cautions, both applied as brakes. (i) These figures remain **lower bounds** on the late share:
only *lumpy* backfill shows up in a report-date series, and diffuse late reports are
indistinguishable from on-time ones. (ii) n = 5 on both metrics this week — the detector's power is
lower still than on six or seven days, so "no dump detected" is weaker evidence than it looks.

### 3.4 The pipeline gauge — readable again, and it has turned

`national_suspected_cases_under_investigation` has had **no value since 2026-08-05** (14673) — now
**58 days** stale. The largest pipeline gauge remains unreadable, and with it the testing-scale-up
confounder (§10.8iii).

`national_suspected_cases_in_isolation` is, by contrast, **fully readable again** — the 09-23/24/25
corruption is fixed in the feed and every day of the last two weeks carries a value:

| date | 09-21 | 09-22 | 09-23 | 09-24 | 09-25 | 09-26 | 09-27 | 09-28 | 09-29 | 09-30 | 10-01 | 10-02 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| stock | 839 | 885 | 893 | 848 | 828 | 773 | 817 | 759 | 851 | 842 | 869 | 846 |

| week ending | isolation weekly mean | weekly confirmations | stock / confirmations |
|---|---|---|---|
| 2026-08-30 | 789.9 (n=7) | 516 | 1.531 |
| 2026-09-06 | 813.4 (n=7) | 586 | 1.388 |
| 2026-09-13 | 855.6 (n=7) | 572 | 1.496 |
| 2026-09-20 | 902.7 (n=7) | 475 | 1.900 |
| 2026-09-27 | 840.4 (n=7) | 383 | **2.194** |
| **2026-10-04** | **833.4 (n=5)** | **449.2 (completed)** | **1.855** |

**The congestion signal that drove the last two runs' lengthening has reversed.** The pending pool is
flat (840.4 → 833.4, −0.8%) while weekly confirmations rose 17%. That is the signature of a queue
**converting**, not of a queue growing — and it is the direct corroboration, arriving one week late,
of what the 2026-09-22 and 2026-09-29 runs predicted (§9a). Note also that this week's reading rests
on **n = 5 uncorrupted readings** plus a fully observed n = 7 week before it, against last run's
n = 2 — the gauge is materially better identified than it was.

### 3.5 Death-attribution signals — all three brakes strengthened

* **Apparent cumulative CFR drift is the flattest in the series.** 0.4836 (08-30) → 0.4825 (09-06)
  → 0.4836 (09-13) → 0.4826 (09-20) → 0.4835 (09-27) → **0.4833 (10-02, −0.000038/day)**. Six
  consecutive readings inside ±0.0006/day, and this is the smallest of them. Retrospective
  attribution of deaths onto *older* case cohorts is, on this measure, not happening.
* **The resolved-outcome CFR keeps falling and the unresolved share keeps easing** — and both are
  readable to the anchor again now that `recovered` is fixed: resolved CFR = deaths/(deaths+recovered)
  0.6595 (09-22) → 0.6527 (09-27) → **0.6483 (10-02)**; unresolved share of confirmed cases
  0.2673 → 0.2592 → **0.2546**. Falling resolved-CFR with a falling unresolved share is consistent
  with outcomes being *recorded faster*, not with a growing hidden stock of unattributed deaths.
* **The weekly d:c ratio is stable**: 0.497 / 0.467 / 0.501 / **0.479**; 4-week pooled over full
  weeks **0.4831**. The two channels are not diverging, which is why §4 moves them in the same
  direction.

These are why the death channel is cut rather than merely held, despite 59% of confirmed deaths
occurring outside an ETU (§1.3) keeping its structural floor above the case channel's.

### 3.6 Cadence, the broken parser, and a second re-issue in two weeks

* **Cadence unbroken**: N°59 = 2026-07-12 → N°139 = 2026-09-30, 81 numbers over 81 days =
  **1.000/day**; then **two numbers for one date** (N°140 and N°141, both 2026-10-01) and a
  2026-10-02 value from the mirror. Publication lag L (data cut before the nominal report date) kept
  at **U(0.5, 2.0) d**. With day 0 = Mon 2026-09-28 the cuts are ≈ **4.75 (or 3.75 / 2.75), 11.75,
  18.75, 25.75, 32.75**.
* **`outdated_INSP_reports.csv` gained its fifth entry**: report_date **2026-10-01 (N°140)**,
  `moved_at` 2026-10-05, superseded by `2026-10-01_n141_INSP_report.pdf`. This is the **second
  publisher-side re-issue in two weeks** (N°131 of 09-22 was superseded on 09-26), after **eight
  weeks with none**. Both corrections landed **4 days** after the original publication, and both fell
  *inside* the then-current cohort week. A publisher correcting its own output mid-cohort, twice
  running, is direct evidence that the week's first-pass numbers are provisional — and it is the main
  reason `w_slow` is not cut all the way back to its 2026-09-22 level.
* **The direct grid parser is broken on the headline columns** from N°136 (09-27) onward: eight
  GitHub/parser conflicts since 2026-09-20, every one resolved `github_retained`. On 09-27 … 09-30
  the parser's `confirmed_deaths` field returns that day's **new confirmed cases**; on N°141 it
  returns 4 and 2. The whole cohort week therefore rests on the GitHub mirror alone. The mirror has
  **caught up** (latest_date 2026-10-02 on all four live columns, against 2026-09-21 last run), and
  ECDC's independent 8 442 / 4 080 "from data up until 2 October" matches it exactly (§1.3) — so the
  values are corroborated even though the in-repo redundancy is gone.

### 3.7 The revision triangle — the first step in this series that is **not** clean

Comparing the current file against the cumulative cells documented in
`reasoning/2026-09-29_future-underreporting-full.md` (that run's vintage of the same file):

| check | result |
|---|---|
| cumulative confirmed **cases/deaths** at 2026-09-12 (7200/3475), 09-18 (7614/3676), 09-20 (7733/3732), 09-26 (8067/3901) | **all unchanged** |
| `recovered` 2026-09-22 (1951); `isolation` 2026-09-21 (839), 09-22 (885) | **unchanged** |
| `isolation` 2026-09-23 / 09-24 / 09-25 | **RESTATED 453 → 893, 446 → 848, 474 → 828** |
| cells absent or rejected in the prior vintage that now carry a value | **6**: deaths 09-16 = 3605; recovered 09-23/24/25 = 1966/2001/2033; isolation 09-26/09-27 = 773/817 |
| **restatements of cumulative confirmed cases or deaths** | **0** |

So: the **structural assumption still holds for the two metrics this forecast is about** — in this
feed a closed week's confirmed-case or confirmed-death report-date total does not grow
retrospectively, because the counter is cumulative and a late report enters as an increment on the
date it is *added*. But the broader claim previous runs made — that this feed simply does not
revise — is now **false**: three cells were restated and six back-filled in one weekly step. Those
revisions are the correction of a known parse fault rather than an epidemiological restatement, but
they establish that the leading edge of a vintage can be wrong and can be rewritten later, which is
evidence *for* a live retrospective channel. It is the second reason `w_slow` is cut only partially.

It also re-establishes the negative recorded in §10.1: the only triangle this repository contains is
indexed by data **vintage**, not by onset or death date, so the report-date series carries **no direct
information about occurrence-date completeness**. The delay PMF below is *constrained* by literature
shape plus §3 arithmetic; it is never *estimated*.

---

## 4. The delay PMF

Structure, per metric, over events that are **ever** reported:

> delay ~ (1 − w_slow) · Gamma(mean μ₁, CV c₁) + w_slow · Gamma(mean μ₂, CV c₂)

plus **w_never** = the fraction of TRUE events *never* captured (imported, §4.2), and a
report-availability grid (§4.1). Onset days within the week are weighted by the within-week growth
`r`. Every parameter is drawn — **400 000 Monte-Carlo draws, seed 20261006** — so the published
intervals are genuine delay uncertainty, not Poisson noise.

| | DRC cases | DRC deaths |
|---|---|---|
| μ₁ (median, 90%) | **7.5 d (5.8–10.2)** ← 7.8 (5.9–10.6) | **5.3 d (3.1–7.9)** ← 5.5 (3.2–8.2) |
| c₁ | 0.65 | 0.70 |
| μ₂ (median, 90%) | 24.0 d (15.0–36.0) *held* | 20.5 d (13.0–31.5) *held* |
| c₂ | 0.50 | 0.55 |
| **w_slow (mean, sd)** | **0.175 (0.082)** ← 0.195 (0.085) | **0.390 (0.108)** ← 0.415 (0.112) |
| w_never (mean, sd) — *imported, §4.2* | **0.449 (0.0933)** ← 0.427 (0.101) | **0.273 (0.0948)** ← 0.271 (0.092) |
| report availability | daily; horizon-0 cut day 6 / 5 / 4 w.p. 0.88 / 0.08 / 0.04; lag U(0.5, 2.0) d | same |
| within-week growth r | **1.00 (0.86–1.17)** ← 0.95 (0.80–1.12) | same |
| **implied mean delay** | **10.39 d** (MC median 10.34, 90% 7.61–14.65) ← 10.96 | **11.23 d** (MC median 11.23, 90% 7.46–17.27) ← 11.73 |

**Where each move comes from.**

* **Cases, `w_slow` 0.195 → 0.175 (sd 0.085 → 0.082).** The three inputs that drove last week's
  +0.035 have all reverted or failed to persist: (i) raw CV 0.261 → **0.169** and detrended 0.248 →
  **0.130**, both now *below* the eight-week medians of 0.173 / 0.147 (§3.2); (ii) the largest
  cohort-week day is **1.382×** its trailing median against a near-miss of 1.393 last week, and the
  detector is still at **0.0% over both 4 and 8 weeks** with the last flagged dump 74 days old
  (§3.3); (iii) the dip-and-recover within-week shape is gone — a +7.5%/day slope inside a week whose
  total is *up* 17% is ordinary growth. **Brake (why −0.020 and not −0.035 back to 0.160):** the
  second INSP re-issue in two weeks, inside the cohort week (§3.6), the first non-clean vintage step
  this series has recorded (§3.7), and ECDC's "continuous review and harmonisation" (§1.3). The
  retrospective channel is now directly visible for the first time, which is a reason to keep weight
  on it even in a quiet week. §4.5 measures that brake at **+0.001** on the case headline.
* **Cases, μ₁ 7.8 → 7.5 d (90% band 5.9–10.6 → 5.8–10.2).** The congestion gauge reversed:
  stock ÷ confirmations 1.900 → 2.194 → **1.855**, with a flat pool and 17% more confirmations, on
  n = 5 uncorrupted readings rather than n = 2 (§3.4). The band is narrowed only slightly, because
  the gauge is better identified than last week but still carries an unexplained history. **Brakes:**
  geographic expansion continues (63 → 64 health zones), and the cohort week is only 5/7 observed —
  so μ₁ returns to the 2026-09-22 level and no further.
* **Deaths, `w_slow` 0.415 → 0.390 (sd 0.112 → 0.108) — last week's rise mostly given back.**
  (i) Raw CV 0.397 → **0.185** and detrended 0.376 → **0.172**, i.e. from series maxima to the
  eight-week medians (0.182 / 0.179) in one step (§3.2); (ii) **the 09-26 near-dump did not start a
  run** — 09-27 came in at +23 (ratio 0.852) and the cohort week peaks at 1.357 (§3.3); (iii) both
  attribution brakes strengthened: apparent-CFR drift **−0.000038/day**, the flattest in the series,
  and the resolved-outcome CFR still falling with the unresolved share still easing (§3.5).
  **Brakes:** 59% of confirmed Ebola deaths occur outside an ETU (CDC MMWR, 10 Sep 2026) and reach
  the count through post-mortem confirmation, so the death channel has a structurally heavier lumpy
  weight than the case channel in every week; plus the same re-issue / restatement evidence. Net:
  back to the mid-September level (0.390 was exactly the 2026-09-15 value), not below it.
* **Deaths, μ₁ 5.5 → 5.3 d.** The same converting queue, the same brakes. Deaths keep both a bigger
  head and a fatter tail than cases (q₀ 0.124 vs 0.092; q₃₊ 0.216 vs 0.162) and their mean delay
  still exceeds the case delay, now by **0.84 d** (was 0.77).
* **r = 1.00 (90% 0.86–1.17), up from 0.95.** The report-date decline halted: weekly ratios 0.830,
  0.806, **1.173**, and like-for-like Mon–Fri 1.273 / 1.300 with no completion assumption (§3.1).
  How much of that is occurrence and how much is backlog discharge **cannot be separated from a
  report-date series**: the flat pending pool argues for discharge, the stable d:c ratio argues the
  two channels moved together. r = 1.00 is the agnostic midpoint — no longer declining, not yet
  assumed to be growing — with a band widened on both sides. §4.4 shows the headline moves by
  **≤0.004** across the whole band, so this is a soft judgement for the CSV and a hard one only for
  §7's levels.

### 4.1 Report-availability grid

Day 0 = Mon 2026-09-28. INSP publishes daily (§3.6). The report closing week +k has data cut
**6 + 7k − L**, L ~ U(0.5, 2.0) d, for k ≥ 1 ⇒ cuts ≈ 11.75, 18.75, 25.75, 32.75. For **k = 0** the
model states exactly what the repository does and does not contain: the cut is **6 − L** with
probability **0.88** (a report dated Sun 2026-10-04, implied by the unbroken 1.000/day cadence),
**5 − L** with probability **0.08** (the last within-week report is Saturday's) and **4 − L** with
probability **0.04** (publication stopped at Fri 2026-10-02, the last day actually in the feed).
Last run used 0.90 / 0.10 over two days; this run spreads a little more mass into the tail because
**two** closing days are unobserved rather than one. Later horizons are not slipped — a one-day
cadence hiccup is immaterial against a 7-day step.

### 4.2 `w_never` is imported, not fitted

Medians taken **verbatim** from `forecasts/underreporting/2026-10-06_full.csv`
(`quantity = underreporting_rate`): **DRC cases 0.449** (90% 0.285–0.592), **DRC deaths 0.273**
(90% 0.137–0.449). Normal-equivalent sd = (hi90 − lo90)/3.29 = **0.0933** and **0.0948**.

That file carries `forecast_date` 2026-10-06 and `anchor_date` **2026-10-02** — identical to this
run's anchor — so **no staleness widening is applied** and the §8 bridge is exact up to the
right-skew of the Beta draws. It appeared in the working tree while this run was in progress (five
other forecasting agents run concurrently here), so the version used is pinned by md5
`d45592761b2b4bf4326a7e2b51984eb5`; the script prefers a same-date file and falls back to the newest
with a 1.15-per-week sd inflation if none exists. §9c records what the earlier 2026-09-29 input
would have produced — it is the difference between the two numbers quoted in the headline.

Realised Monte-Carlo medians: **0.448 / 0.266** (just below the means because the Beta draws are
right-skewed).

**Direction, and why it matters so much here.** The permanent never-captured fraction for **cases**
rose again, **0.427 → 0.449** (it was 0.402 two runs ago): a third consecutive rise, on that
estimator's own evidence, which is not re-argued here. Deaths barely moved, 0.271 → 0.273. Because
`still_unreported_+4` is dominated by this term (§8), the case residual rises even though this
model's own pipeline term fell. The two forecasts are produced concurrently and neither sees the
other's output.

### 4.3 Resulting weekly PMF and the mapping to the published quantities

q_j = P(an occurrence-week event is *first* reported in report-week j), at central parameters
(r = 1.00, before the w_never factor):

| j (weeks after the occurrence week) | 0 | +1 | +2 | +3 | +4 | +5 |
|---|---|---|---|---|---|---|
| DRC **cases** q_j | **0.092** | 0.462 | 0.258 | 0.094 | 0.044 | 0.024 |
| *(2026-09-29 run)* | *0.085* | *0.441* | *0.264* | *0.104* | *0.050* | *0.027* |
| DRC **deaths** q_j | **0.124** | 0.426 | 0.200 | 0.110 | 0.068 | 0.038 |
| *(2026-09-29 run)* | *0.115* | *0.410* | *0.209* | *0.117* | *0.072* | *0.040* |

Both q₀ and both q₁ rise and both tails thin: the case tail q₃+q₄+q₅ falls **0.181 → 0.162** and the
death tail **0.229 → 0.216**. That is the shape a less lumpy, converting pipeline produces — the same
mass, delivered sooner.

**Mapping.** With C_k = the cumulative fraction of the week's **true** events reported by the end of
week +k (already including the (1 − w_never) factor):

* `unreported_this_week` (horizon 0) = **1 − C₀**
* `late_report_fraction` (+k) = **C_k − C_{k−1}**
* `still_unreported_fraction` (+k) = **1 − C_k**

These three identities hold **exactly on every one of the 400 000 sample paths**, by construction.
The published columns are the **marginal quantiles** of each quantity across those paths, which is
what the task asks for. Because C_k is non-decreasing in k pathwise, the marginal quantiles inherit
both required properties at *every* level: `still_unreported` is non-increasing in k, and
`still_unreported_+k ≤ unreported_this_week`. The self-check verifies this on all 19 quantile
columns (§11).

Monte-Carlo C_k medians:

| | C₀ | C₁ | C₂ | C₃ | C₄ |
|---|---|---|---|---|---|
| DRC cases | 0.046 | 0.301 | 0.444 | 0.497 | 0.522 |
| DRC deaths | 0.082 | 0.394 | 0.543 | 0.623 | 0.671 |

*Sanity.* The central-parameter product q₀ × (1 − w_never) = 0.092 × 0.551 = **0.0507** for cases
against a realised median of 0.046; the Monte-Carlo median sits lower because the horizon-0 cut is
one or two days earlier in 12% of draws and the w_never Beta is right-skewed. Deaths:
0.124 × 0.727 = 0.0902 against 0.082.

**Why the medians satisfy the identities only approximately.** Median(1 − C₀) = 1 − median(C₀) and
median(1 − C₄) = 1 − median(C₄) are exact, but the median of a sum of increments is not the sum of
their medians. For cases: median(C₄) − median(C₀) = 0.522 − 0.046 = **0.476**, whereas the four
published `late_report_fraction` medians sum to 0.253 + 0.139 + 0.050 + 0.022 = **0.464** — a gap of
**0.011** (unrounded). For deaths: 0.671 − 0.082 = **0.589** against 0.306 + 0.144 + 0.076 + 0.045 =
**0.571**, a gap of **0.018**. Both are 1–2% of the headline and are the Jensen-type quantile gap the
task anticipates; the self-check tolerance is 0.025, and the realised worst per-horizon gap is
0.011 / 0.018.

### 4.4 Sensitivity of the headline

| | r = 0.86 | **r = 1.00** | r = 1.17 |
|---|---|---|---|
| cases `unreported_this_week` | 0.952 | **0.954** | 0.956 |
| deaths `unreported_this_week` | 0.914 | **0.918** | 0.921 |

| | cut = day 6 certain | **published mixture (0.88/0.08/0.04)** | cut = day 5 | cut = day 4 (the feed's last day) |
|---|---|---|---|---|
| cases `unreported_this_week` | 0.951 | **0.954** | 0.972 | 0.987 |
| deaths `unreported_this_week` | 0.913 | **0.918** | 0.947 | 0.973 |

The whole plausible r band is worth **0.004**; the two missing closing days are worth up to
**0.036 / 0.060** between the extremes. As last run, **the single largest unresolved fact is which
sitreps actually closed the cohort week**, not any parameter argued above (§10.3).

### 4.5 What this week's revision is actually worth, and how the week-on-week change splits

Both blocks below are printed by `late_reporting_nowcast_2026-10-06.py`. All variants share one RNG
stream (seed 20261006 + 7), so their absolute level sits ~0.002 above the published medians, which
use the main run's stream; **the differences are the meaningful part.**

*(a) Attribution of the parameter revision* — `unreported_this_week`:

| variant | cases | Δ | deaths | Δ |
|---|---|---|---|---|
| **published** (w_slow 0.175/0.390, μ₁ 7.5/5.3) | 0.9537 | — | 0.9175 | — |
| `w_slow` cut fully to 0.155/0.365 (i.e. **without** the re-issue/restatement brake) | 0.9526 | **−0.0011** | 0.9144 | **−0.0031** |
| 2026-09-29 parameters held (w_slow 0.195/0.415, μ₁ 7.8/5.5) | 0.9575 | **+0.0038** | 0.9243 | **+0.0068** |
| `w_slow` held, μ₁ eased | 0.9547 | +0.0010 | 0.9209 | +0.0034 |
| `w_slow` eased, μ₁ held | 0.9565 | +0.0028 | 0.9211 | +0.0036 |

So the whole of this week's delay-parameter revision is worth **−0.004 (cases) / −0.007 (deaths)**,
split roughly 1:3 between `w_slow` and μ₁ on cases and about evenly on deaths; and the brake imposed
by the re-issue and restatement evidence is worth **+0.001 / +0.003**.

*(b) Week-on-week decomposition*, three points on this run's machinery:

| | cases: unrep / still_+4 / recoverable | deaths: unrep / still_+4 / recoverable |
|---|---|---|
| prior params + prior (2026-09-29) `w_never` | 0.9560 / 0.4604 / 0.4829 | 0.9241 / 0.3303 / 0.5754 |
| **new params** + prior `w_never` | 0.9521 / 0.4566 / 0.4822 | 0.9175 / 0.3260 / 0.5721 |
| new params + **new (2026-10-06) `w_never`** | 0.9537 / 0.4786 / 0.4645 | 0.9175 / 0.3287 / 0.5711 |

The first row reproduces the 2026-09-29 published medians (0.955 / 0.461 and 0.922 / 0.331) to within
0.001–0.002, which validates that the only differences between the two runs are the parameters, the
imported `w_never` and the small horizon-0 mixture change. Reading down the columns:

* **cases `unreported_this_week`**: parameters **−0.004**, imported `w_never` **+0.002** → net −0.002.
* **cases `still_+4`**: parameters **−0.004**, imported `w_never` **+0.022** → net +0.018. *Essentially
  the entire rise in the case four-week residual is another model's number moving*, which is also why
  the recoverable share fell (0.483 → 0.464, of which **−0.018 is `w_never`** and only −0.001 this
  model).
* **deaths**: parameters −0.007 / −0.004, imported `w_never` +0.000 / +0.003.

---

## 5. Results

| metric | `unreported_this_week` (median) | 50% | 90% | `late_report_fraction` +1 / +2 / +3 / +4 | `still_unreported_fraction` +1 / +2 / +3 / +4 |
|---|---|---|---|---|---|
| **DRC cases** | **0.954** | 0.938–0.967 | 0.910–0.982 | 0.253 / 0.139 / 0.050 / 0.022 | 0.699 / 0.556 / 0.503 / **0.478** |
| **DRC deaths** | **0.918** | 0.887–0.942 | 0.833–0.969 | 0.306 / 0.144 / 0.076 / 0.045 | 0.606 / 0.457 / 0.377 / **0.329** |

The **recoverable** share of the missing mass — Σ late(+1..+4) — is **0.464** of the true case cohort
and **0.571** of the true death cohort (was 0.482 / 0.573; the case fall is almost entirely the higher
imported permanent fraction, §4.5b). Of that recoverable mass, cases arrive **84% within two weeks**
(0.253 + 0.139 = 0.392 of 0.464) and deaths **79%** (0.450 of 0.571), against 83% / 77% last run.
**That speed-up — not the headline — is where this week's evidence shows up.**

**How to read the two headline numbers.** ~95% of the week's true cases and ~92% of its true deaths
were not in the sitrep that closed the week. That is *not* a claim that the surveillance system
missed them: about **0.45** of the case cohort and **0.27** of the death cohort is the imported
permanent never-captured fraction (a different model's output, §8), and most of the rest is simply
the ordinary onset → detection → confirmation → publication lag applied to events that in many cases
had not yet come to attention when the week closed. A cohort week that ends on a Sunday is also the
*worst* possible observation point for itself: half its onsets are less than four days old at the cut.

---

## 6. Scope note — why this file is DRC-only

The run contract for 2026-10-06 specifies **DRC only** and exactly 18 data rows, so the Uganda block
that earlier runs in this series carried is out of scope and no Uganda row is written. Nothing in the
underlying situation argues against that: on the last in-repo Uganda scrape the dashboard was frozen
at **2026-07-28** and the 42-day countdown from the last confirmed case completed **2026-08-02** —
eight weeks before this cohort week began. Other countries enter this pipeline only through the
separate spillover forecast.

---

## 7. Implied counts (context only — the CSV carries fractions)

Cohort-week report-date flow: **326 cases / 156 deaths over five observed days**, completed with the
day-of-week factors of §3.1 to **449.2 / 222.1**. Reports made *during* week W are
Σ_k N(W−k)·(1−w_never)·q_k, which under a geometric occurrence trajectory with weekly factor r is
N(W)·(1−w_never)·M with **M = Σ_k q_k r^(−k)** = **0.975** (cases) / **0.965** (deaths) at r = 1.00.
(M is just under 1 because the q vector is truncated at +5; carrying the ~2.6% beyond it would raise
M and lower N_true by about 3%.) Dividing by M and by the realised (1 − w_never) medians
(0.552 / 0.734):

* **DRC cases:** N_true(week 2026-09-28 → 10-04) ≈ **834**. Of these only ~**39** were in the week's
  own sitrep; ~**211** arrive by 10-11, ~**116** by 10-18, ~**42** by 10-25, ~**19** by 11-01 — about
  **388 late case reports attributable to this one week alone**, surfacing in the INSP sitreps of the
  four weeks to 2026-11-01 on top of those weeks' own on-time flow. ~**399** are still missing at +4,
  of which ~**374** permanently.
* **DRC deaths:** N_true ≈ **314**. ~**26** on time; late ~**96 / 45 / 24 / 14** = about **179 late
  death reports** over the four weeks; ~**103** still missing at +4, ~**83** permanently.
* **CFR cross-check on the implied cohorts:** 314 / 834 = **0.376** against the benchmark
  true-infection CFR p_bench = 0.390 carried from `reasoning/2026-09-15_underreporting-full.md` —
  a **−3.6%** gap (last run: +4.7% the other way). The two channels remain mutually consistent to
  within a few per cent; the sign flip is the higher imported case `w_never`, not a new
  inconsistency.
* **Softness — and it is worse than usual this week.** N_true jumped 626 → 834 (+33%) between runs:
  ~17 points of that is the risen report flow, ~9 points the lower M (r 0.95 → 1.00) and ~5 points
  the higher imported case `w_never`. The report flow itself rests on a 5/7 completion. Across
  r ∈ [0.86, 1.17] the implied case cohort spans roughly **730–960**. Treat all count arithmetic here
  as far softer than the CSV, and read it alongside the count-forecast and turning-point outputs; the
  CSV's fractions move by ≤0.004 over the same band (§4.4).

---

## 8. Recoverable delay vs permanent undercount — keep these separate

Everything above is **recoverable backfill**: cases and deaths that *will* be reported, just not yet.
It is a different quantity from the **permanent undercount** (events never captured at all), which is
estimated by the separate underreporting task. The bridge is `still_unreported_fraction` at **+4**:

| | still_unreported_+4 | = permanent (imported) | + pipeline beyond +4 |
|---|---|---|---|
| DRC cases | **0.478** (0.4786) | 0.448 (0.4476) | **0.031** |
| DRC deaths | **0.329** (0.3287) | 0.266 (0.2659) | **0.063** |

The permanent column is **not estimated here** — it is `forecasts/underreporting/2026-10-06_full.csv`
imported so the two forecasts join up (§4.2). In both cases `still_+4 > permanent`, as it must be:
the residual at four weeks is the permanent loss *plus* whatever is still in the pipeline. Because the
import is same-date and same-anchor, the bridge is **exact** this run up to the right-skew of the Beta
draws.

**This decomposition is the most important line in the file for reading the change since last week.**
`still_unreported_+4` on **cases rose 0.461 → 0.478**, but the part this model is responsible for —
the pipeline beyond +4 — **fell**, 0.036 → **0.031**, exactly the tail-thinning of §4.3. The whole of
the rise, and more, is the permanent column going 0.425 → **0.448** (§4.5b). On **deaths** both terms
fell slightly: 0.331 → 0.329, permanent 0.262 → 0.266, pipeline 0.067 → **0.063**. Anyone tracking
week-on-week change in the case `still_+4` should attribute **all** of it to the undercount file, not
to this one.

Two consequences for anyone combining the outputs:

1. **Do not add the two files' numbers together.** `still_unreported_+4` already *contains* the
   permanent undercount. The marginal information this file adds is the **0.464 / 0.571** recoverable
   share and its weekly shape.
2. **The recoverable share is not a stable quantity week to week** when the permanent fraction is
   moving: cases 0.482 → 0.464 this week is −0.018 of imported movement and −0.001 of pipeline.

---

## 9. Scoring the 2026-09-29 forecast, and what changed as a result

No `prior_forecasts/` mount was provided, so the prior was read directly from
`forecasts/future_underreporting/2026-09-29_full.csv` and
`reasoning/2026-09-29_future-underreporting-full.md`.

**(a) What is checkable.** The occurrence-date completeness the prior forecast asserted is *not*
directly observable (§10.1) — the feed is a cumulative report-date counter. Four things are
checkable, and all four were checked by `late_reporting_evidence_2026-10-06.py` (its §11 block):

| prior claim | what has since happened | verdict |
|---|---|---|
| Its cohort week (Mon 09-21 → Sun 09-27) was 6/7 observed and was completed by day-of-week factors to **381.7 cases / 198.2 deaths** | The week is now fully observed at **383 / 192** | **Errors −0.3% (cases) / +3.2% (deaths)** — the best completion in this series so far (the run before was +2.9% / +5.1%). The same machinery is reused in §3.1, now on 5/7 rather than 6/7 |
| The 09-23/24/25 isolation collapse (885 → 453) is "almost certainly a parser artefact", and the readings were **discarded** | The GitHub mirror has caught up; the feed now carries **893 / 848 / 828** for those days | **Confirmed by the data.** Discarding them was right, and the congestion ratio the prior run computed on the surviving n = 2 (2.259) is close to the value the full week now gives (2.194) |
| The congestion read: a pending pool on its plateau while output fell meant mass was shifting into later report weeks, i.e. a catch-up still to come. The 2026-09-29 run recorded this as "**not corroborated in the report-date level**" | The cohort week's flow rose **17% / 16%** week-on-week (like-for-like Mon–Fri **+27% / +30%**) with the pending pool flat | **Corroborated, one week late.** The catch-up the 09-22 and 09-29 runs argued for did arrive; the 09-29 run's "not corroborated" verdict was premature by exactly one vintage |
| Its §7 steady-state arithmetic, carried forward one week at r = 0.95, implies a report-date flow for the week ending 2026-10-04 of **381.7 × 0.95 = 362.6 cases / 188.3 deaths** | Observed (completed) **449.2 / 222.1** | **Under-predicted by 24% / 18%.** The miss is almost entirely the **r** choice, not the delay PMF: r = 0.95 assumed a continuing decline that reversed |

**(b) What I changed because of it.**

* **The prior run's own caveat was the most useful thing it handed me, and this week it cut the other
  way.** It flagged the 09-26 death lump as "a batch that is visible at the data cut is a batch that
  is, on the evidence, still in progress". It was not — 09-27 came in at +23 (§3.3). I now treat
  single-day lumps at a data cut as *weaker* evidence than the prior run did, and the death `w_slow`
  gives back most of the rise it caused.
* **The reversion of the dispersion spike is taken at face value but not over-read.** Both metrics
  went from series maxima to at-or-below the eight-week median in one step. Beesley et al. (2022)
  counsel against chasing short runs in an indirectly identified parameter, and that applies to a
  one-week *fall* as much as to a one-week rise — so `w_slow` moves −0.020 / −0.025, roughly
  two-thirds of the way back, not all the way.
* **The congestion read is kept but its sign is flipped**, and it now rests on n = 5 + n = 7
  uncorrupted readings rather than n = 2. μ₁ eases 0.3 / 0.2 d — the mirror image of the prior run's
  move, and no larger than it.
* **r was raised 0.95 → 1.00 and its band widened**, because the prior run's forward step
  under-predicted the realised report flow by 24% / 18% (row 4 above). It was *not* raised to the
  naive 1.17 the report-date ratio implies, because part of the turn-up is very likely backlog
  discharge rather than occurrence, and the two cannot be separated here (§10.4).
* **A new brake was added that no prior run had evidence for**: the retrospective channel is now
  directly visible (second re-issue in two weeks; the first non-clean vintage step). §4.5a measures
  it at +0.001 (cases) / +0.003 (deaths) on the headline — small, but it is the reason the cut is
  partial.
* **The horizon-0 mixture was widened** from two days (0.90/0.10) to three (0.88/0.08/0.04), because
  two closing days are unobserved rather than one.
* **The write-up now carries an explicit week-on-week decomposition (§4.5b)**, because last run's
  single biggest interpretive hazard was that most of the movement in `still_+4` came from the
  imported undercount rather than from this model. It did again this week, and now the split is
  computed rather than asserted.

**(c) Other material differences vs 2026-09-29:**

| quantity | 2026-09-29 | 2026-10-06 | driver |
|---|---|---|---|
| anchor / staleness | 2026-09-26 / 3 d | **2026-10-02 / 4 d** | 6 new sitrep-days |
| cohort observability | 6/7 | **5/7** (closing Sat *and* Sun absent) | the feed's weekday pattern |
| weekly flow, cases / deaths | 475 → 383 | 383 → **449.2 completed** / 192 → **222.1** | the two-week decline halted |
| case CV (raw / detrended) | 0.261 / 0.248 (series max) | **0.169 / 0.130** | both below the 8-week median |
| death CV (raw / detrended) | 0.397 / 0.376 (series max) | **0.185 / 0.172** | back to the 8-week median |
| lumpy backfill measured | 0.0% at 4 and 8 wk; a 2.130× death near-dump at the cut | **0.0% at 4 and 8 wk**; max cohort-week ratio 1.382 / 1.357 | the near-dump did not start a run |
| isolation stock / confirmations | 1.926 → 2.259 (n = 2, corrupted neighbours) | **2.194 → 1.855** (n = 7 then n = 5, all clean) | the queue is converting |
| vintage step | 0 restatements (3rd clean step) | **3 restatements + 6 back-fills**, 0 on confirmed cases/deaths | the parse fault was corrected |
| sitrep re-issues | 1 (N°131, first in 8 weeks) | **2 in two weeks** (N°140 → N°141, inside the cohort week) | publisher-side correction is now routine |
| parser state | mis-assigning `recovered`/`isolation` | **mis-assigning `confirmed_deaths` too**; cohort week rests on the mirror alone | INSP grid template change |
| external corroboration | WHO DON 25 Sep, figures matched at 09-23 | **ECDC 2026-10-05: 8 442 / 4 080 "data up until 2 October" — exact match** | the only check on a single-source week |
| health zones affected | 63 (WHO, 25 Sep) | **64** (ECDC, 5 Oct) | expansion continues but has slowed |
| r | 0.95 (0.80–1.12) | **1.00 (0.86–1.17)** | the decline halted; the prior forward step missed low by 24% / 18% |
| cases w_slow / μ₁ | 0.195 / 7.8 | **0.175 / 7.5** | §4 |
| deaths w_slow / μ₁ | 0.415 / 5.5 | **0.390 / 5.3** | §4 |
| implied mean delay, cases / deaths | 11.0 / 11.7 d | **10.4 / 11.2 d** | deaths inside the 11.0–11.9 d DRC benchmark band, cases 0.6 d under it |
| horizon-0 cut mixture | day 6 / 5 at 0.90 / 0.10 | **day 6 / 5 / 4 at 0.88 / 0.08 / 0.04** | two unobserved closing days |
| w_never, cases / deaths | 0.427 / 0.271 (same-date 2026-09-29 file) | **0.449 / 0.273** (same-date 2026-10-06 file, md5 `d4559276…`) | the dedicated estimator's own third consecutive rise on cases |
| cases `unreported_this_week` | 0.955 (90% 0.911–0.980) | **0.954 (90% 0.910–0.982)** | params −0.004, imported w_never +0.002 (§4.5b) |
| deaths `unreported_this_week` | 0.922 (90% 0.841–0.968) | **0.918 (90% 0.833–0.969)** | params −0.007, imported w_never +0.000 |
| cases / deaths `still_+4` | 0.461 / 0.331 | **0.478 / 0.329** | cases: **all** imported (pipeline-beyond-+4 0.036 → 0.031); deaths: both terms down |
| recoverable share, cases / deaths | 0.482 / 0.573 (83% / 77% within 2 wk) | **0.464 / 0.571 (84% / 79% within 2 wk)** | a smaller share of a cohort with a bigger permanent tail, delivered sooner |
| new sources | CDC MMWR 75(33); WHO DON618 | **ECDC epidemiological update (5 Oct 2026); CDC MMWR 75(35) Notes from the Field (10 Sep 2026)** | anchor corroboration; the 59% community-death share behind the death channel's floor |
| draws / seed | 400k / 20260929 | 400k / **20261006** | — |

---

## 10. Main uncertainties

1. **Still no reference-time reporting triangle.** The only triangle this repository contains is
   indexed by data **vintage**, not by onset or death date, and its development factors on the two
   metrics that matter are exactly 1.000 because the counter is cumulative (§3.7). So it
   simultaneously establishes the structural assumption and proves that the report-date series
   carries **no direct information about occurrence-date completeness**. The delay PMF can be
   *constrained*, never *estimated*. This remains the single largest source of uncertainty and is why
   the 90% interval on DRC cases spans 0.910–0.982.
2. **The cohort week is only 5/7 observed and both missing days are the closing ones.** Everything
   resting on the week's total — the flow ratio, both CVs, the congestion denominator — rests on five
   days plus a completion, and the detector's power on five days is low, so "no dump detected" is
   weaker than it looks. The completion itself is well grounded (DOW and flat scale-ups differ by
   1.6% / 1.7%, and last run's 6/7 version proved accurate to −0.3% / +3.2%), but the 17% turn-up
   should be treated as provisional for at least one more vintage.
3. **The horizon-0 report is two days beyond the feed.** The cadence is an unbroken 1.000/day, so
   reports dated 10-03 and 10-04 almost certainly exist; "almost certainly" is encoded as
   0.88 / 0.08 / 0.04. At the extremes the case headline is **0.951** (the Sunday report exists) or
   **0.987** (publication stopped where the feed stops), and the death headline 0.913 or 0.973
   (§4.4). One or two missing daily sitreps are worth about ten times this week's whole parameter
   revision (§4.5a), and two more days of feed would settle it.
4. **The turn-up cannot be decomposed.** A 17% rise in report-date flow with a flat pending pool is
   consistent with (a) a backlog discharging — occurrence flat, delivery faster — and with (b) genuine
   re-acceleration of incidence. The stable d:c ratio and the proportional rise in deaths are mildly
   against a pure confirmation-only backlog, but a report-date series cannot separate the two, and
   they imply opposite things for a *delay* forecast: (a) argues the pipeline is now shorter,
   (b) argues nothing about the pipeline at all. I split the difference by moving μ₁ only 0.2–0.3 d
   and setting r = 1.00 rather than 1.17. A reader who reads it purely as (b) should hold μ₁ at last
   week's 7.8 / 5.5, which adds **+0.003 / +0.004** to the headlines (§4.5a).
5. **Dispersion is not the same as lateness, and that cuts both ways now.** The whole `w_slow` cut
   rests on report-date *variance* statistics, which bound the variability of the reporting process
   and are strictly silent on its mean. A week that is smooth because the backlog genuinely cleared
   and a week that is smooth because reporting was mechanically regular look identical in this feed.
   A reader who discounts the reversion should hold `w_slow` at 0.195 / 0.415, which adds
   **+0.001 / +0.003** to the headlines (§4.5a).
6. **Most of `still_+4` is another model's number, and on cases it moved a lot this week.** ~0.45 of
   the case cohort and ~0.27 of the death cohort in `still_unreported_+4` is the dedicated undercount
   estimator's output, not this model's (§4.2, §8). Its case median has now risen in three
   consecutive runs (0.402 → 0.427 → 0.449), and **the entire rise in this file's case `still_+4` is
   that movement** — the pipeline term this model owns fell. The import is same-date and same-anchor,
   so there is no staleness caveat this run, but the two estimates were produced concurrently and
   neither saw the other's output; if that file is revised after this run, this file's `still_+4`
   should be read as conditional on the version named by md5 in §4.2.
7. **The cohort week rests on a single in-repo source.** The direct INSP grid parser is
   mis-assigning the confirmed-death column from N°136 onward (§3.6), so every confirmed-case and
   confirmed-death value for 2026-09-28 → 10-02 comes from the GitHub mirror alone. ECDC's 2026-10-05
   figures match it exactly, which is reassuring but is itself downstream of the same national
   reporting. If the mirror stalls again — it was five days behind only one run ago — the next
   vintage could be much thinner.
8. **What the permitted evidence does not let me assess at all.**
   (i) **Onset-to-report gaps directly** — there is no line list and no onset-date series anywhere in
   the repository, so the whole delay *shape* is literature-constrained rather than measured.
   (ii) **Sub-national heterogeneity** — WHO states plainly that "the aggregate national trend
   conceals substantial variation … across affected provinces and health zones", and the newly
   affected peripheral zones (now 64) almost certainly have much longer delays than Ituri or North
   Kivu, but the repository holds only national aggregates, so this file forecasts a single national
   mixture and cannot decompose it. (iii) **Testing scale-up** —
   `national_suspected_cases_under_investigation`, the only gauge of testing volume, has been dead for
   **58 days**, so the confounder that would both accelerate catch-up *and* surface older backlog is
   entirely unobservable. This matters more than usual this week: a testing scale-up is one of the
   readings of the 17% turn-up, and it is precisely the one I cannot test. (iv) **What the two
   re-issues changed** — the repository logs that N°131 and N°140 were superseded but not what either
   version said.

---

## 11. Self-check

Run: `python3 reasoning/code/late_reporting_selfcheck_2026-10-06.py` — **all checks pass** (exit 0).

* header byte-identical to the required schema; **18 data rows**; `country` = DRC only;
  `forecast_date` = 2026-10-06 on every row
* `anchor_date` = **2026-10-02** and `current_week_ending` = **2026-10-04** re-derived from
  `data/processed/DRC_numerical_data_daily.csv`, not taken from the CSV, and matched against it
* `horizon_week_ending` = `current_week_ending` + 7k on every row, and the +1..+4 values are the four
  Sundays strictly after forecast_date (2026-10-11 / 10-18 / 10-25 / 11-01); the 2 × (1 + 4 + 4) grid
  is exactly complete
* every fraction ∈ [0, 1] and printed to exactly 3 dp
* `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all 18 rows
* `still_unreported` non-increasing in k, and ≤ `unreported_this_week`, **at every one of the 19
  quantile levels** (guaranteed pathwise by construction, verified numerically)
* median coherence: |Σ late(+1..+4) + still_+4 − unreported| = **0.011** (cases) / **0.018**
  (deaths), and the worst per-horizon `still_+k = unreported − Σ_{j≤k} late_+j` gap is **0.011** /
  **0.018** — within the 0.025 tolerance, with the exact arithmetic of the gap given in §4.3
* every current-outbreak figure traces to `data/processed/` or `forecasts/`; every web input is cited
  with a URL and a retrieval or publication date in §1.2–1.3, and every one was published at or
  before the 2026-10-06T01:00Z cutoff
