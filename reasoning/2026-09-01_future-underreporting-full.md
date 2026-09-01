# Reporting-delay / backfill nowcast — 2026 Bundibugyo EVD outbreak (DRC, Uganda)

**forecast_date:** 2026-09-01
**current_week_ending:** 2026-08-29 (MMWR-style epi week, Sun 2026-08-23 → Sat 2026-08-29)
**anchor_date:** DRC 2026-08-30 · Uganda 2026-07-28
**Output CSV:** `forecasts/future_underreporting/2026-09-01_full.csv` (36 rows = 18 per country)
**Prior run:** `reasoning/2026-08-25_future-underreporting-full.md` /
`forecasts/future_underreporting/2026-08-25_full.csv` — used as a prior, revisions itemised in §9.

> **What this is.** A nowcast of *recoverable* reporting delay for the **most recent week's
> occurrence cohort**: of the cases (deaths) that truly occurred in the week ending
> **2026-08-29**, what fraction was **not** in that week's report, and how that missing mass
> arrives as **late reports** over the following four weeks. It is **not** a four-week count
> forecast, and it is **not** the permanent undercount — see §8.

---

## 1. Sources

### 1.1 Outbreak data — repository only (no current-outbreak figures taken from the web)

| File | Content used | Provenance |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC daily cumulative confirmed cases / confirmed deaths / recovered / suspected / suspected-in-isolation / suspected-under-investigation, 2026-05-14 → **2026-08-30** (100 rows, 8 more than last run). Cohort-week boundary values after repair: cases **5514 (08-22) → 6022.5 (08-29, interpolated)**, deaths **2642 → 2911**, recoveries **1200 → 1366** | INSP DRC sitreps, mirrored at `https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/` |
| `data/processed/DRC_numerical_data_daily_metadata.json` | GitHub mirror `latest_date` **2026-08-28** for cases (5945), deaths (2862), recoveries (1327) and isolation (896) — the mirror now lags the primary source by 2 days (it lagged by 2 days last run too, but has since **caught up over the previous week's leading edge**, §1.1 note). `insp_fallback` / `insp_gap_fallbacks` record the direct INSP grid scrapes filling 08-23…08-30: **N°101 = 08-23**, **N°105 = 08-27**, **N°107 = 08-29** (`https://insp.cd/sitrep-n107-mvebdb-29-08-2026/`, the horizon-0 report), **N°108 = 08-30** (`https://insp.cd/sitrep-n108-mvebdb-30-08-2026/`, the anchor) | same |
| `data/processed/outdated_INSP_reports.csv` | Log of INSP sitreps superseded by revised re-issues. **Still 3 entries, latest `moved_at` 2026-07-28** — unchanged for a **fifth** consecutive week, i.e. no retrospective restatement of an already-published date | same |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new / cumulative confirmed cases, 2026-05-15 → **2026-07-28** (66 rows, **unchanged for a fifth run**); cumulative **20**; last day with a new case **2026-06-21** | Uganda MoH EVD dashboard |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Still only **two** snapshots (2026-07-21, 2026-07-28); cases 20, deaths 2, recoveries 18, admissions 0, active contacts 0, contacts listed 831, 21-day follow-up completed 821, imported 15, **local 5**, alerts 604 / verified 594, persons tested 3525. **No field moved this week** — last run's `total_persons_tested` revision (2482 → 3525) did **not** repeat (§3.7) | same |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | `dashboard_as_of_date` = **2026-07-28** (unchanged), `dashboard_updated_relative` = **"Updated 35 days ago"** (was 28), `case_series_end` = 2026-07-28, `case_series_rows` = 66 | same |

#### Data-quality decisions — mechanical column re-identification, six repairs

The leading-edge scrape quality has not improved. `insp_gap_fallbacks` shows which rows came from a
**direct INSP grid scrape** rather than the curated mirror, and it is exactly those rows that carry
mis-assigned columns. This run the adjudication is **fully mechanised** rather than argued case by
case (section 0 of `scripts/late_reporting_evidence_2026-09-01.py`): each published number on a
defective row is tested against every metric's monotonicity bracket built from the *unambiguous*
mirror rows (a row is unambiguous if cases > deaths > recovered and all three are present, 77 rows);
where more than one metric admits a value, the injective assignment minimising the implied
daily-rate anomaly against the trailing median is chosen. The resulting series has **zero
monotonicity violations**.

| date | published as | admissible metric(s) | assigned | note |
|---|---|---|---|---|
| 2026-08-06 | 5 / 53 / 3 / 4 / 2 | — | **row dropped** | two to three orders of magnitude below 08-04 (3973/1801/776) and 08-08 (4209/1916/828); a per-24 h or per-zone cell of SitRep N°84 |
| 2026-08-12 / 13 / 14 | cases ok; "deaths" 634 / 749 / 777; "recovered" 2184 / 2214 / 2272 | 634/749/777 → none; 2184/2214/2272 → deaths only | **deaths ← the "recovered" value**; recoveries missing | carried; bracket [2128 (08-11), 2325 (08-15)] |
| 2026-08-18 | cases 5208; "recovered" 2476 | 2476 → deaths only | **deaths ← 2476**; recoveries missing | carried; bracket [2420, 2516] |
| 2026-08-21 | "cases" 2606; "recovered" 5458 | 2606 → deaths; 5458 → cases | **cases ← 5458, deaths ← 2606** | carried |
| 2026-08-23 (N°101) | "cases" 2680; "recovered" 1215 | 2680 → deaths; 1215 → recovered | **deaths ← 2680, recoveries ← 1215**; **cases not captured** | NEW |
| 2026-08-27 (N°105) | "cases" 2824; "recovered" 1318 | 2824 → deaths; 1318 → recovered | **deaths ← 2824, recoveries ← 1318**; **cases not captured** | NEW |
| 2026-08-29 (N°107) | "cases" 2911; "recovered" 1366 | 2911 → deaths or recovered; 1366 → recovered | **deaths ← 2911, recoveries ← 1366**; **cases not captured** | NEW. 2911 as a recovery count would mean +1584 recoveries in one day against a trailing ~25/day; the rate test resolves it to deaths (+49) |
| 2026-08-30 (N°108) | "cases" 39; "recovered" 6100 | 39 → none; 6100 → cases (deaths excluded by rate: +3189 in two days) | **cases ← 6100**; 39 discarded | NEW. 5945 (08-28) → 6100 (08-30) = +155 over two days = 77.5/day, in line with the 72–78/day trailing rate |

**The one materially good piece of news, and a genuine backfill observation.** Last run's
adjudication concluded that SitRep N°100 (2026-08-22, the then-anchor) carried **no usable
cumulative case value**, so the week ending 08-22 was completed from six days at 85.5/day → **598**.
That value has now **arrived in the mirror**: the 2026-08-22 row today reads
`5514 / 2642 / 1200 / iso 808`, a clean four-field mirror row. Consequences:

* The week ending **2026-08-22** re-reads as **5514 − 4945 = 569 cases**, not 598 — a **−4.9%
  revision of last week's cohort total**, and the corresponding day (Sat 08-22) was **+56**, well
  below that week's 81.3/day mean.
* The cohort week's **opening** case boundary is therefore **observed**, not inferred. Only the
  **closing** boundary (08-29) is missing, and because 08-30 *was* captured the week total is
  **bracketed** rather than extrapolated (§3.1) — a strictly better position than last run.
* This is a **data-availability** backfill (the mirror filling a hole), not an epidemiological
  reporting delay, and it is treated as such throughout: it is used to correct the weekly history
  and as evidence about the *feed*, never as an estimate of case-report delay.

A byte-level comparison against the values written down in §1.1 of the 2026-08-25 file
(`scripts/late_reporting_evidence_2026-09-01.py`, section G) confirms that **no previously published
value changed**: 08-15 through 08-21 are identical, and the only difference anywhere is the
08-22 case cell moving from *absent* to *5514*. Together with `outdated_INSP_reports.csv` unchanged
for a fifth week, this again confirms the structural assumption behind the model: in this feed
backfill arrives as **positive increments on later dates**, never as a restatement of an
already-published date.

**One further in-repo input, for the permanent tail only.** The dedicated permanent-undercount
estimator's newest output, `forecasts/underreporting/2026-09-01_full.csv`
(`quantity = underreporting_rate`). Unlike last run this file is **same-date** (DRC anchor
2026-08-28, two days before this run's DRC anchor; Uganda 2026-07-28, the same frozen dashboard
stamp), so the §8 bridge is exact and **no staleness inflation is applied**.

| | permanent never-captured fraction | 50% | 90% |
|---|---|---|---|
| DRC cases | **0.400** | 0.325–0.474 | 0.213–0.574 |
| DRC deaths | **0.246** | 0.188–0.310 | 0.121–0.412 |
| Uganda cases | **0.101** | 0.054–0.166 | 0.016–0.291 |
| Uganda deaths | **0.079** | 0.037–0.147 | 0.010–0.298 |

These are adopted verbatim as this model's `w_never` (Beta sd matched as (hi90 − lo90)/3.29). The
same file supplies the reporting rates used in the CFR cross-check of §5d, **ρ_c = 0.600** and
**ρ_d = 0.754**. The benchmark **p_bench = Beta(mean 0.400, sd 0.065)** (pooled CFR of the two prior
Bundibugyo-virus outbreaks) and the delay-adjusted CFR among ascertained cases
**p_obs = 0.513 [90% 0.425–0.600]** are carried from `reasoning/2026-08-25_underreporting-full.md`,
because no 2026-09-01 write-up of the undercount estimator exists in the repo at run time.

### 1.2 Method and delay-shape literature (web)

Nowcasting / right-truncation method:

* **Tariq A, Yan P, Bleichrodt A, Chowell G (2025).** *Nowcast-It: A Practical Toolbox for
  Real-Time Adjustment of Reporting Delays in Epidemic Surveillance.* **Viruses** 17(12):1598.
  doi:10.3390/v17121598 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/>
  (**re-verified 2026-09-01**). Reverse-time-hazard estimation on a right-truncated reporting
  triangle: the conditional probability `1 − ĝ_x = #{X ≤ x−1} / #{X ≤ x}`, forming a telescoping
  product that yields the adjustment factor. Non-stationarity is handled with a delay window *m* =
  *"the most recent 'm' weeks (according to week of reporting) that we believe the reporting
  practice has been reasonably stable."* Windows tried: **7, 9 and 11 weeks, and 3, 6 and 8 weeks**;
  for the **3 March 2019 DRC-Ebola** data **m = 7** was optimal (**MAE 1.66, MSE 15.13, 95% PI
  coverage 95.34%**). This is why §5a fits **7-, 9- and 12-week** windows rather than the whole
  epidemic, and why the delay parameters are allowed to move each run.
* **baselinenowcast / epinowcast** — <https://www.epinowcast.org/posts/2025-08-17-baselinenowcast/>
  (**re-verified 2026-09-01**). Chain-ladder estimation of the delay PMF from a reporting triangle
  whose *"rows are 'reference times', e.g. symptom onset date or date of hospital admissions and
  columns are reporting delays"*, where *"the cases from the most recent time will be incomplete
  because cases reported with longer delays have yet to be observed, i.e. these events are
  'right-truncated'"*. Motivates the explicit separation of a **delay** component from an
  **ascertainment** component used in §4.
* **Charniga K, Park SW, Akhmetzhanov AR, Cori A, Dushoff J, Funk S, Gostic KM, Linton NM, Lison A,
  Overton CE, Pulliam JRC, Ward T, Cauchemez S, Abbott S (2024).** *Best practices for estimating
  and reporting epidemiological delay distributions of infectious diseases using public health
  surveillance and healthcare data.* **arXiv:2405.08841** — <https://arxiv.org/abs/2405.08841>
  (**re-verified 2026-09-01**). *"delays are often right truncated when being estimated in real time
  (not all events that have occurred have been observed yet)"*, and dynamical bias: *"during a
  rapidly growing or declining outbreak, overrepresentation or underrepresentation, respectively, of
  recently infected cases in the data can lead to bias in estimates."* The declining half of that
  clause remains the relevant one, and is why the within-week growth `r` is carried explicitly
  through the PMF rather than assumed 1.
* **Beesley LJ, Osthus D, Del Valle SY (2022).** *Addressing delayed case reporting in infectious
  disease forecast modeling.* **PLoS Comput Biol** 18:e1010115. doi:10.1371/journal.pcbi.1010115 —
  <https://pmc.ncbi.nlm.nih.gov/articles/PMC9200328/> (**NEW this run**, retrieved 2026-09-01;
  citation and abstract verified via the Europe PMC REST API). Verbatim: *"the reporting delay
  mechanism sometimes changed substantially between seasons for individual states"*, and real-time
  counts can even **exceed** the eventual validation counts (*"cases currently reported that were
  eventually excluded"*). This is the methodological warrant for the central judgement of this run:
  a three-week run of shortening in the case delay is **not** a trend to extrapolate, and the
  weight prior `w2` is **widened**, not narrowed.
* **Tang J, Rumack A, Wilder B, Rosenfeld R (2025).** *Real-time forecasting of data revisions in
  epidemic surveillance streams.* **PLoS Comput Biol** 21(11):e1013709.
  doi:10.1371/journal.pcbi.1013709 (**citation and abstract re-verified 2026-09-01** via Europe
  PMC). Revision ("backfill") forecasts are most accurate *"particularly in early reporting
  stages"* — external support for a fast 1–2-week catch-up plus a thinner multi-week tail. *The
  numeric target lag L = 14 d for confirmed-case streams quoted in earlier runs comes from the full
  text and was **not** re-verified this run; it is mentioned qualitatively only and no parameter
  depends on it.*
* Höhle M, an der Heiden M (2014). *Bayesian nowcasting during the STEC O104:H4 outbreak in
  Germany, 2011.* **Biometrics** 70(4):993–1002. doi:10.1111/biom.12194. *(carried)*
* McGough SF, Johansson MA, Lipsitch M, Menzies NA (2020). *Nowcasting by Bayesian Smoothing.*
  **PLoS Comput Biol** 16(4):e1007735. doi:10.1371/journal.pcbi.1007735. Delay-probability vector
  β_d over a reporting triangle; occurred-but-not-yet-reported estimated as N_t = Σ_d n_{t,d}.
  **This is the structure adopted here**, with the β_d supplied from literature + in-repo
  calibration rather than learned from a triangle (the repo holds no triangle — §10.1). *(carried)*
* Günther F, Bender A, Katz K, Küchenhoff H, Höhle M (2021). *Nowcasting the COVID-19 pandemic in
  Bavaria.* **Biometrical Journal** 63(3):490–502. doi:10.1002/bimj.202000112. *(carried)*

EVD reporting-delay magnitudes:

| Source | Estimate | Status |
|---|---|---|
| Akhmetzhanov AR, Lee H, Jung SM, Kayano T, Yuan B, Nishiura H (2019), *Analyzing and forecasting the Ebola incidence in North Kivu, DRC, from 2018–19 in real time*, **Epidemics** 27:123–131, doi:10.1016/j.epidem.2019.05.002, PMID 31080016 | Verbatim from the abstract: *"The mean reporting delay was estimated at **11.6 days (95% CI: 11.3, 11.9)** and the standard deviation was estimated to have changed from 26 November 2019 from **8.5-6.0 days**."* | **re-verified 2026-09-01** via the Europe PMC REST API (ScienceDirect returns 403 to automated fetches) |
| Tariq A, Roosa K, Mizumoto K, Chowell G (2019), *Assessing reporting delays and the effective reproduction number: the Ebola epidemic in DRC, May 2018–January 2019*, **Epidemics** 26:128–133, doi:10.1016/j.epidem.2019.01.003, PMID 30880169 | Verbatim: *"The average reporting delay exhibited **81.1% decline** from a mean of **17.4 weeks (95% CI 13-24.1)** in May, 2018 to **3.3 weeks (95% CI 2.7-4.2)** in September, 2018"* | **re-verified 2026-09-01** via Europe PMC. **The "1.7 wk over the last 4 epidemic weeks" figure carried by earlier runs is NOT in the abstract and could not be re-verified; it is dropped and nothing depends on it.** |
| Mizumoto K, Tariq A, Roosa K, Kong J, Yan P, Chowell G (2019), **Euro Surveill** 24(42):1900588, doi:10.2807/1560-7917.ES.2019.24.42.1900588 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC6807257/> | *"decline in the reporting delay from an average of **25.7 (CI: 17.4–36.04) days in February 2019** to **11.02 (CI: 10.28–11.8) days in September 2019"* | carried, verified verbatim 2026-08-18 |
| WHO Ebola Response Team (2014), **NEJM** 371:1481–95, doi:10.1056/NEJMoa1411100 | Onset→hospitalisation 5.3 → 4.3 d; hospitalisation→death 4.2 ± 6.4 d ⇒ onset→death **≈ 9 d** (τ in §5d) | carried |
| Keita M et al. (2021), **Emerg Infect Dis** 27(12):2988–98, doi:10.3201/eid2712.210290 | DRC EWARS: 194,768 alerts → 801 confirmed cases; **52,240 community deaths** among alerts — the community-death pathway motivating the death mixture's fat slow component | carried |
| Dalziel BD et al. (2018), **PLoS NTD** 12(1):e0006161, doi:10.1371/journal.pntd.0006161 | Sierra Leone 2014–16 district reporting rates 0.27–0.68 (Oct 2014) → ≥0.83 everywhere by Mar 2015; non-swabbed community deaths the main *permanent* loss | carried |

**Three mature-response DRC EVD benchmarks agree: 11.0 d, 11.6 d, 11.9 d.** All come from **weekly**
WHO sitreps and therefore carry up to a week of aggregation lag that does not apply to INSP's
**daily** publication, which is why the case mean delay adopted below sits ~1–2 d beneath that band.

**Deliberately not used.** Searches for EVD delay methods again surfaced items describing the
**current** outbreak (WHO Disease Outbreak News items, and a Nature news piece on a detection gap in
DRC). **None was opened and no figure or parameter in this file comes from them**; all outbreak
arithmetic traces to `data/processed/`. The unattributable *"mean reporting delay … 6.4 days"*
snippet flagged in the 2026-08-25 run remains unused.

### 1.3 Scripts (all date-labelled 2026-09-01)

* `scripts/late_reporting_evidence_2026-09-01.py` — mechanical column re-identification, repaired
  daily series, MMWR weekly aggregates, within-week dispersion, dump detection, pipeline stocks,
  CFR trajectories, sitrep cadence, revision check against the prior write-up, Uganda cadence.
* `scripts/late_reporting_calibration_2026-09-01.py` — convolution fits (7/9/12-week windows),
  NNLS Tikhonov deconvolution, log-linear daily regression, CFR triangulation (five flow variants +
  a minimax solve for r), r- and cohort-size sensitivity, **genuine-vs-smeared smoothness
  diagnostic**, PMF printout vs last run.
* `scripts/late_reporting_nowcast_2026-09-01.py` — the Monte-Carlo delay model that writes the CSV
  (400,000 draws, seed 20260901); imports `w_never` from the newest same-date-or-earlier
  permanent-undercount file and flags staleness.
* `scripts/late_reporting_selfcheck_2026-09-01.py` — CSV coherence / ordering / row-count / bridge
  checks (**all 36 rows pass**).

---

## 2. Frame

* **Affected countries.**
  * **DRC** — active transmission; the reported flow fell for a second consecutive week (§3.1).
  * **Uganda** — retained per scope and for continuity, but it **fails an active-transmission test
    decisively**: no confirmed case since **2026-06-21** (**72 days** at forecast_date), the last
    **four complete observed epi weeks** all zero (ending 07-04 → 07-25) plus a zero 3-day partial
    to 07-28 and **four further complete weeks with no data at all** (ending 08-08 → 08-29), 0
    active contacts, 0 current admissions, 821/831 contacts through 21-day follow-up, 18/20
    recovered — and the **42-day (two-incubation-period) countdown from the last case completed
    2026-08-02, thirty days ago and three full weeks before this cohort week began.** Its rows are
    therefore explicitly a *conditional-on-occurrence* delay profile ("*if* a case/death occurred in
    the week ending 2026-08-29, what share would be missing"), not a claim that Ugandan events are
    being hidden. Uganda was never a medevac-only importation — **5 of its 20 cases were local** —
    so it is not excluded on that ground; it is flagged, not dropped.
  * No third country appears anywhere in `data/processed/`, and there is no imported/medevac-only
    case in the repo to exclude.
* **Current week.** MMWR-style Sun–Sat week **2026-08-23 → 2026-08-29**. 2026-08-29 is a Saturday,
  so this is the most recent *complete* epi week; the DRC feed reaches one day beyond it.
* **Anchor.** DRC **2026-08-30** (SitRep N°108 — the latest data used; its case value brackets the
  cohort week's closing boundary); Uganda **2026-07-28**. At forecast_date the DRC feed is 2 days
  stale and the Uganda feed **35 days** stale; neither gap is filled from the web.
* **The horizon-0 report.** For DRC this is **SitRep N°107 dated 2026-08-29** — the last report
  published *within* the cohort week (`insp_gap_fallbacks.report_number = 107`). Note the anchor is
  one day later than the horizon-0 report: horizon 0 is defined by what the week's own report
  contained, not by everything known today. For Uganda **no report was published inside the cohort
  week at all**: the dashboard's as-of date is 2026-07-28, **twenty-six days before the week
  begins** (§6). That single fact drives Uganda's result.
* **Occurrence definition.** Cases = **date of symptom onset**; deaths = **date of death**. This is
  the standard nowcasting convention (McGough et al. 2020) and is what makes horizon 0 large: a
  case with onset on Sat 2026-08-29 has essentially no chance of being in the report dated
  2026-08-29.
* **Horizons.** +1 = 2026-09-05, +2 = 2026-09-12, +3 = 2026-09-19, +4 = 2026-09-26.

---

## 3. Truncation and delay-shape evidence (arithmetic)

### 3.1 Weekly report-date totals, DRC (MMWR Sun–Sat)

| week ending | new confirmed cases | new confirmed deaths | deaths/cases | new recoveries | detected batch excess |
|---|---|---|---|---|---|
| 2026-06-27 | 271 | 106 | 0.391 | 78 | — |
| 2026-07-04 | 287 | 146 | 0.509 | 76 | +38 c (06-30) |
| 2026-07-11 | 365 | 196 | 0.537 | 64 | +40 d (07-06) |
| 2026-07-18 | 418 | 228 | 0.545 | 148 | — |
| 2026-07-25 | 856 | 475 | 0.555 | 105 | **+298 c / +204 d (07-22)** |
| 2026-08-01 | 548 | 252 | 0.460 | 137 | none |
| 2026-08-08 | 461 | 259 | 0.562 | 120 | none |
| 2026-08-15 | 736 | 409 | 0.556 | 212 | +113 c / +66 d (08-09), +38 d (08-11) |
| 2026-08-22 | **569** *(was 598 last run)* | 317 | 0.557 | 160 | none |
| **2026-08-29** | **508.5** (bracket 431–586) | **269** | **0.529** | 166 | **none — for either metric** |

**The flow fell for a second week, and less steeply than the naive read of a week ago.** Per-day
cases 105.1 → **81.3** → **72.6** (this week's ratio **0.894**); per-day deaths 58.4 → 45.3 →
**38.4** (ratio **0.849**). Last run's per-day comparison (105.1 → 85.5, ratio 0.813) was inflated
by the six-day completion; on the now-observed 08-22 boundary the true ratio was **0.774**, and this
week's is milder than either.

Per-day increments inside the cohort week:

| date | cases | deaths |
|---|---|---|
| Sun 2026-08-23 | — (no case value; bridged 08-22→08-24 at **71.0/d**) | +38 |
| Mon 08-24 | +142 over 2 d = 71.0/d | +35 |
| Tue 08-25 | **+57** *(genuine single-day)* | +40 |
| Wed 08-26 | **+81** *(genuine single-day)* | +31 |
| Thu 08-27 | — (bridged 08-26→08-28 at **75.5/d**) | +38 |
| Fri 08-28 | +151 over 2 d = 75.5/d | +38 |
| Sat 08-29 | — (bridged 08-28→08-30 at **77.5/d**) | **+49** |

Cohort-week case total: the opening boundary **5514 (08-22)** is observed; the closing boundary
(08-29) is not, but **08-30 = 6100** is, so the total is **bracketed**:
[5945 − 5514, 6100 − 5514] = **[431, 586]**, with linear interpolation putting 08-29 at
**6022.5** → **508.5**. The **death** total needs no completion at all: **2911 − 2642 = 269** across
the full seven days, both boundaries observed.

### 3.2 Smoothness — the case-side signal has evaporated; the death-side one is real

Last run's single strongest argument for shortening the case delay was the cohort week's daily
dispersion (CV 0.098, *"the smoothest week in the entire series"*). Two things have happened to it.

**(i) The measurement it rested on was incomplete.** That CV was computed over **six** days because
08-22's case value was missing. The value has now arrived: **+56 on Sat 08-22**, the week's lowest
day. The completed seven-day series for the week ending 08-22 is 76, 84, 103, 82, 85, 83, **56** →
**CV 0.171**, not 0.098. Still the second-lowest week in the series, but not extraordinary.

**(ii) This week the case series cannot support the statistic at all.** Separating *genuine*
single-day observations from days smeared across multi-day gaps
(`scripts/late_reporting_calibration_2026-09-01.py`, section f):

| week ending | cases: genuine single-day obs | mean | sd | CV | deaths: genuine | mean | sd | CV |
|---|---|---|---|---|---|---|---|---|
| 2026-08-08 | 3/7 | 75.0 | 22.6 | 0.302 | 3/7 | 48.0 | 3.5 | 0.072 |
| 2026-08-15 | 7/7 | 105.1 | 36.6 | 0.348 | 7/7 | 58.4 | 19.7 | 0.337 |
| 2026-08-22 | 7/7 | 81.3 | 13.9 | **0.171** | 5/7 | 44.4 | 8.0 | 0.181 |
| **2026-08-29** | **2/7** | 69.0 | 17.0 | *(0.246, n = 2 — not a statistic)* | **7/7** | 38.4 | 5.5 | **0.143** |

The cohort week has only **two** genuine single-day case observations (08-25 +57, 08-26 +81); the
other five sit behind 2- and 3-day gaps, so the apparent CV of 0.107 in the evenly-split series is
an **artefact of the splitting**, not a measurement. **The death channel is the opposite**: all
seven days are genuine, CV **0.143**, no batch. So this week smoothness supports the death-side
read and says nothing about cases. That asymmetry is the single most consequential input to §4.

### 3.3 How much of the missing mass is *demonstrably* recoverable

Identifiable one-day batch excess as a share of reported flow (detector: a per-day increment above
2.0× the trailing 7-day median **and** at least 30 events above it; note this detector is
re-implemented this run and its history is therefore internally consistent but not numerically
comparable with the 2026-08-25 figures):

* 4 weeks ending **2026-08-29**: cases **113 / 2274 = 5.0%**; deaths **104 / 1254 = 8.3%**
* 4 weeks ending 2026-08-22: cases 113 / 2314 = 4.9%; deaths 104 / 1237 = 8.4%

Both are flat, and both are carried entirely by the **2026-08-09** catch-up. **Last case dump
2026-08-09 (20 days before the week end); last death dump 2026-08-11 (18 days).** No dump inside
the cohort week for either metric.

**Two cautions, both applied as brakes in §4.** (i) These are **lower bounds** on the late share:
only *lumpy* backfill is visible in a report-date series; diffuse late reports are
indistinguishable from on-time ones. (ii) **The case detector again has low power inside the cohort
week** — 08-23, 08-27 and 08-29 carry no case value, so only four of seven days could fire. The
death channel, which *is* complete for the week, genuinely shows no dump. Furthermore, the death
batches have historically fallen roughly fortnightly (07-06, 07-22, 08-09, 08-11); **18 days without
one is longer than that spacing**, so a fresh one is arguably overdue and would argue the death tail
back out.

### 3.4 Pipeline pressure — the meter is still broken, and the stock is at a series high

`national_suspected_cases_under_investigation` has **no value after 2026-08-05** — now **27 days**
stale at forecast_date and 24 days before the week end. The last readings were 13988 (08-01) →
14300 (08-03) → 13393 (08-04) → **14673 (08-05)**; the pending pool was last seen at 14673, ~29× the
cohort week's ~509 confirmations.

`national_suspected_cases_in_isolation` **is** published through the cohort week and it has turned:
808 (08-22) → 792 (08-24) → 770 (08-25) → 843 (08-26) → **896 (08-28)**. **896 is the highest value
in the entire series.** Cohort-week mean **825** against **791** the week before, and against a
*falling* confirmation flow: the stock/weekly-confirmations ratio rose from 791/569 = **1.39** to
825/509 = **1.62**. A growing pool of suspected cases held in isolation while confirmations fall is
exactly the shape of **right-truncation pressure** — cases in the pipeline that have not yet
converted into confirmations. This is the run's principal *anti*-shortening signal on the case side,
and it is used qualitatively (to lengthen μ₂ slightly and widen w₂), never quantitatively.

### 3.5 Death-attribution signals — the deceleration continued

* **Apparent-CFR drift decelerated for a second week**: 0.4552 (08-08) → 0.4702 (08-15) =
  **+0.00214/day**; → 0.4791 (08-22) = **+0.00128/day**; → 0.4834 (08-29) = **+0.00060/day**.
  Retrospective attribution onto older cohorts is arriving progressively more slowly.
* **The weekly death:case ratio fell** 0.557 → **0.529**.
* **Resolved-outcome CFR fell for a fifth week**: 0.6983 (08-08) → 0.6909 (08-15) → 0.6877 (08-22)
  → **0.6806** (08-29), with +166 recoveries against +269 deaths. **1745 of 6022** confirmed cases
  were still unresolved on 08-29 (29%).
* **The one counter-signal:** the **4-week pooled** death:case ratio **rose** 0.5346 → **0.5513**.
  This is a window-composition effect — the low-ratio week ending 08-01 (0.460) dropped out of the
  window and was replaced by 0.529 — not new attribution pressure. It is nevertheless why the death
  parameters move only marginally.

Net: the death `w_slow` is cut **0.42 → 0.41**, μ₁ and μ₂ held (5.0 / 20.5). Implied mean delay
11.5 → **11.4 d** at central parameters (Monte-Carlo median **11.3 d**). Deaths still carry a **bigger head and a fatter tail** than cases (q₀ 0.130 vs
0.100; q₃₊ 0.255 vs 0.174) — retrospective attribution has slowed further, not stopped.

### 3.6 Cadence, and revisions

* Sitrep numbering: **N°59 = 07-12 → N°108 = 08-30, 49 report numbers across 49 days = exactly
  1.00 sitreps/day.** Inside the cohort week: N°101 = 08-23, N°105 = 08-27, N°107 = 08-29.
  The horizon-0 report is **N°107 = 2026-08-29**.
* Publication lag L (data cut before the nominal report date) kept at **U(0.5, 2.0) d**.
* `outdated_INSP_reports.csv` is **unchanged for a fifth week** ⇒ no sitrep was re-issued in
  revised form.
* **Direct revision check (no git used this run).** Every DRC value written down in §1.1 of the
  2026-08-25 file is re-read from today's data file and compared
  (`scripts/late_reporting_evidence_2026-09-01.py`, section G): **08-15 through 08-21 identical**;
  the only change anywhere is **08-22 cases: absent → 5514**. So (a) no already-published value was
  restated, and (b) the feed *does* backfill previously-empty cells at the leading edge within about
  a week — a fact about the mirror, catalogued and used as such.

### 3.7 Uganda — the stall lengthened and the one positive signal did not repeat

Published figures unmoved: cumulative 20 cases / 2 deaths, 18 recoveries, 0 admissions, 0 active
contacts, dashboard as-of 2026-07-28 for a **fifth** scrape, `dashboard_updated_relative` now
**"Updated 35 days ago"** (was 28), case series still 66 rows.

Last run the `total_persons_tested` field of the already-published 2026-07-28 snapshot was revised
**2482 → 3525** — the first retrospective revision ever seen in that feed — and that single positive
signal was the stated reason the responsiveness prior *s* was held at 0.45. **It did not repeat.**
Today the field still reads 3525 and no case, death, recovery, contact or alert field moved. So the
evidence that the page is actively maintained is now one isolated event five weeks old, against a
date stamp frozen for 35 days. `s` is cut **0.45 → 0.42** — a small cut, because the substantive
argument for residual responsiveness (a resurgent Ugandan case would be a high-salience event
announced through faster channels than this dashboard) is unchanged.

---

## 4. The delay PMF

Structure (per country × metric), over events that are **ever** reported:

> delay ~ (1 − w_slow) · Gamma(mean μ₁, CV c₁) + w_slow · Gamma(mean μ₂, CV c₂)

plus **w_never** = fraction of TRUE events *never* captured, and a report-availability grid (§4.1).
Onset days within the week are weighted by the within-week growth r. Every parameter is drawn —
400,000 Monte-Carlo draws, seed 20260901 — so intervals reflect genuine delay uncertainty, not
Poisson noise.

| | DRC cases | DRC deaths | Uganda cases | Uganda deaths |
|---|---|---|---|---|
| μ₁ (median, 90%) | 7.2 d (5.3–10.2) | 5.0 d (3.0–7.5) | 5.0 d (3.5–8.0) | 6.0 d (4.0–9.0) |
| c₁ | 0.65 | 0.70 | 0.60 | 0.60 |
| μ₂ (median, 90%) | **24.0 d (15.0–36.0)** | 20.5 d (13.0–31.5) | 16 d (10–26) | 18 d (11–28) |
| c₂ | 0.50 | 0.55 | 0.60 | 0.60 |
| w_slow (mean, sd) | **0.170 (0.075)** | **0.41 (0.10)** | 0.10 (0.05) | 0.32 (0.10) |
| w_never (mean, sd) — *imported, §1.1* | 0.400 (0.110) | 0.246 (0.088) | 0.101 (0.084) | 0.079 (0.088) |
| report availability | daily, lag U(0.5, 2.0) d | daily, lag U(0.5, 2.0) d | stalled renewal, §4.1 | stalled renewal, §4.1 |
| within-week growth r | **0.955 (0.84–1.10)** | **0.955 (0.84–1.10)** | 0.955 (0.83–1.13) | 0.955 (0.83–1.13) |
| **implied mean delay** | **10.1 d (90% 7.2–14.3)** | **11.3 d (90% 7.6–17.4)** | 6.2 d (4.2–8.9) | 9.9 d (6.8–14.7) |

**Where the numbers come from.**

* **DRC cases: μ₁ held at 7.2 d, μ₂ 23.5 → 24.0, w_slow 0.165 → 0.170 (sd 0.070 → 0.075).** Implied
  mean 9.9 → **10.1 d** — the **first lengthening of the case channel after three consecutive
  shortenings**, and a deliberately small one. The reasons, in order of weight:
  1. **The evidence behind the last cut has weakened on inspection.** The "smoothest week in the
     series, CV 0.098" was a six-day statistic; the missing seventh day has arrived at +56 and the
     completed CV is **0.171** (§3.2 i). And this week's case series supports **two** genuine
     single-day observations out of seven, so no smoothness claim can be made at all (§3.2 ii).
  2. **A new countervailing signal.** Suspected cases in isolation reached a **series high of 896**
     on 08-28 with the stock/confirmations ratio up from 1.39 to 1.62 against a falling
     confirmation flow (§3.4) — pipeline pressure, i.e. right truncation.
  3. **Beesley et al. (2022):** delay mechanisms *"changed substantially between seasons"*; a
     three-run monotone drift in a parameter estimated indirectly is a reason to widen, not to
     extrapolate. Hence `w2`'s sd is **widened** to 0.075.
  The brake on lengthening further: the case-batch share is still low (5.0%, carried entirely by
  08-09, 20 days before the week end), and 10.1 d already sits **0.9–1.8 d below** the three
  mature-response DRC EVD benchmarks (11.0 / 11.6 / 11.9 d). The justification for sitting below
  them is unchanged: all three come from **weekly** WHO sitreps, whereas INSP publishes **daily**.
* **DRC deaths: w_slow 0.42 → 0.41, μ₁ and μ₂ held (11.5 → 11.4 d).** A very small further
  shortening (central-parameter mean 11.5 → 11.4 d, Monte-Carlo median 11.3 d) driven by the
  continued deceleration of the apparent-CFR drift (+0.00214 → +0.00128 →
  **+0.00060**/day), the weekly death:case ratio (0.557 → 0.529), a fifth consecutive fall in the
  resolved-outcome CFR (0.6877 → 0.6806) and a genuinely smooth, dump-free, fully observed
  seven-day death series (CV 0.143). The brakes: the 4-week pooled ratio rose on window composition
  (§3.5), and a death batch is arguably overdue (§3.3). Deaths retain both a bigger head and a
  fatter tail than cases, and their implied mean delay still **exceeds** the case delay, now by
  **1.2 d** (was 1.6 d) — the metric-specific difference in backfill is measured, not assumed, and
  it narrowed this week because the two channels moved in opposite directions.
* **r = 0.955 (0.84–1.10)** — down from 0.97, and this week the readings **spread** rather than
  agree:

  | reading | value |
  |---|---|
  | naive per-day report-flow ratio, cases / deaths | 0.894 / 0.849 |
  | 7 / 9 / 12-week full-series convolution fits, cases | 0.832 / 0.767 / 0.847 |
  | same, deaths | 0.840 / 0.758 / 0.775 |
  | 7 / 9 / 12-week de-dumped convolution fits, cases | 0.894 / 0.852 / 0.934 |
  | same, deaths | 0.945 / 0.891 / 0.901 |
  | fast-component-only, de-dumped (7 / 9 wk), cases / deaths | 0.907, 0.870 / 0.964, 0.923 |
  | NNLS Tikhonov deconvolution, cases and deaths | **1.04–1.06**, invariant across λ ∈ [0.001, 0.15] |
  | log-linear regression on daily per-day increments, cases (21 / 28 / 35 d) | 0.853 / 1.003 / 1.002 |
  | same, deaths | 0.826 / 0.977 / 1.023 |
  | **CFR triangulation, current week** | **0.965** (residual 0.09%) |
  | **CFR triangulation, 4-week pooled** | **0.940** (residual 0.12%) |
  | CFR triangulation at the case brackets 431 / 586 | 0.865 / 1.065 |

  Unlike last run the two main CFR variants **disagree** (0.965 vs 0.940), so r is set at the
  **minimax point between them, 0.952–0.955** depending on which ρ pair is used, with a worst-case
  residual of **2.2% of p_bench** (against 0.26% when they agreed a week ago). **r = 0.955** is
  published; the 90% interval is widened to **0.84–1.10** to span the deconvolution above and the
  short-window convolutions below. §5e shows the published fractions move by ~0.004 across
  r ∈ [0.85, 1.05], so this is a far softer judgement for the CSV than for the implied counts.
* **w_never is imported, not fitted** — medians verbatim from the **same-date**
  `forecasts/underreporting/2026-09-01_full.csv`, Beta sd = (hi90 − lo90)/3.29 with **no staleness
  inflation** (§1.1), so the §8 bridge is exact up to Beta-draw skew.

### 4.1 Report availability grids

Day 0 = Sun 2026-08-23.

* **DRC** — a sitrep every calendar day (§3.6). The report at the end of week +k has data cut
  **6 + 7k − L**, L ~ U(0.5, 2.0) d. Cuts ≈ 4.75, 11.75, 18.75, 25.75, 32.75.
* **Uganda — stalled renewal, truncation tightened again.** A renewal process of refreshes from the
  last observed one (2026-07-28 = **day −26** on this week's clock), gap G ~ Gamma(mean μ_G,
  CV 0.5). The observed stall has extended 14 → 21 → 28 → **35 days**, so the first gap is
  conditioned on **G₁ > 35 d** (was 28) and the quiescent gap prior lengthened to
  μ_G ~ lognormal(**median 22 d**, 90% **13–37 d**) (was 20 d, 12–34 d) so that the prior is not in
  tension with its own truncation. A **responsiveness** s ~ Beta(mean **0.42**, sd 0.28) — cut from
  0.45, §3.7 — interpolates each cut between that stalled grid (s = 0) and a fully current week-end
  report (s = 1), `cut_k = (1 − s)(last_refresh_≤k − U(0.25,1.5)) + s(6 + 7k − U(1,3))`.

### 4.2 Resulting weekly PMF

q_j = P(an occurrence-week event is *first* reported in report-week j), at central parameters
(r = 0.955, before the w_never factor):

| j (weeks after occurrence week) | 0 | +1 | +2 | +3 | +4 | +5 |
|---|---|---|---|---|---|---|
| DRC **cases** q_j | 0.100 | 0.477 | 0.248 | 0.087 | 0.042 | 0.023 |
| DRC **deaths** q_j | 0.130 | 0.420 | 0.192 | 0.111 | 0.070 | 0.040 |

(2026-08-25 for comparison: cases 0.100 / 0.480 / 0.250 / 0.087 / 0.040 / 0.022; deaths 0.127 /
0.415 / 0.193 / 0.114 / 0.072 / 0.041. Case tail q₃₊ 0.169 → **0.174**; death tail 0.261 →
**0.255**.)

**Mapping to the reported quantities.** With C_k = median cumulative fraction of the week's
**true** events reported by the end of week +k (already including the (1 − w_never) factor):

* `unreported_this_week` (horizon 0) = 1 − C₀
* `late_report_fraction` (+k) = C_k − C_{k−1}
* `still_unreported_fraction` (+k) = 1 − C_k

Reading all three off the *same* median cumulative curve makes both coherence identities exact at
3 dp and forces `still_unreported` to be non-increasing. Monte-Carlo C_k medians:

| | C₀ | C₁ | C₂ | C₃ | C₄ |
|---|---|---|---|---|---|
| DRC cases | 0.059 | 0.342 | 0.491 | 0.545 | 0.571 |
| DRC deaths | 0.099 | 0.412 | 0.559 | 0.642 | 0.693 |
| Uganda cases | **0.006 †** | **0.008 ‡** | 0.748 | 0.845 | 0.882 |
| Uganda deaths | **0.006 †** | **0.008 ‡** | 0.601 | 0.754 | 0.835 |

(DRC cases C₀ = 0.059 reproduces the central-parameter q₀ × (1 − w_never) = 0.100 × 0.600 = 0.0600;
DRC deaths 0.130 × 0.754 = 0.0980.)

**† The Uganda C₀ floor.** Uganda's Monte-Carlo median C₀ is exactly **0.000** — no dashboard
refresh occurred inside the cohort week, and the median draw has none — which would place
`unreported_this_week` at the 1.000 extreme. C₀ is floored at **0.006** and every downstream median
is read off the *floored* curve, so the coherence identities stay exact while the published median
is 0.994 rather than 1.000. The identical 0.994 for Uganda cases and deaths is this floor, not a
coincidence. Its published interval (0.994–0.995) is **deliberately near-degenerate**: the
underlying fact — that the last Uganda publication is stamped 26 days before the cohort week even
starts — is directly observed, not modelled, and the raw Monte-Carlo 90% band on
`unreported_this_week` is itself only 0.997–1.000 wide before clipping.

**‡ A new minimum-step rule.** Uganda's median first refresh now falls at ≈ **day 14**, just past
the end of week +1 (day 13), so the raw median `late_report_fraction` at +1 would be exactly
**0.000** — a boundary artefact of reading medians off a step-like curve, and a 0.00 extreme.
C_k is therefore required to rise by at least **0.002** per step, which keeps every
`late_report_fraction` strictly positive and leaves both coherence identities exact. For DRC every
step is an order of magnitude larger, so the rule is inert there.

Intervals are the Monte-Carlo marginal quantiles (5 / 25 / 75 / 95%), widened only where needed to
bracket the coherent median, and clipped into (0.002, 0.995) to avoid 0.00/1.00 extremes.

---

## 5. Calibration checks (`scripts/late_reporting_calibration_2026-09-01.py`)

**(a) Convolution fit — recovering the occurrence growth rate.** A log-quadratic weekly occurrence
curve N_w = exp(a + bw + cw²) convolved with the candidate PMF, Gauss-Newton least squares over a
moving window (Tariq/Yan/Bleichrodt/Chowell 2025; their DRC-Ebola window was m = 7), with the PMF's
internal r iterated to self-consistency:

| fit | 7 wk | 9 wk | 12 wk |
|---|---|---|---|
| cases, full series — terminal growth (residual on the last week) | 0.832 (−6) | 0.767 (+12) | 0.847 (−23) |
| cases, de-dumped | 0.894 (−15) | 0.852 (−5) | 0.934 (−34) |
| deaths, full series | 0.840 (−15) | 0.758 (−4) | 0.775 (−8) |
| deaths, de-dumped | 0.945 (−18) | 0.891 (−12) | 0.901 (−15) |
| cases, de-dumped, fast component only | 0.907 (−15) | 0.870 (−4) | — |
| deaths, de-dumped, fast component only | 0.964 (−18) | 0.923 (−12) | — |

Residuals remain small (−34 to +12 against weekly flows of 269–509, i.e. within ±7%), so the
PMF-plus-trend specification still tracks the observed flow; but the **terminal growth readings have
fallen and spread**, from a 0.90–0.91 cluster a week ago to 0.77–0.95 now. The short-window full-
series fits read lowest because the 07-22 dump week still drags the quadratic; the de-dumped
versions read 0.85–0.95.

**(b) Regularised deconvolution.** Non-negative least squares on a second-difference
Tikhonov-augmented system (re-implemented this run as a proper NNLS solve — the projected-gradient
version used previously had not converged) gives terminal weekly occurrence growth **1.04–1.06 for
both cases and deaths**, essentially invariant across λ ∈ {0.001 … 0.15} (N_last 656–734 cases,
346–394 deaths); the de-dumped variants agree. As in previous runs, the λ-invariance is read as the
penalty pinning the terminal slope to the trend rather than as independent information — which is
why the deconvolution's ~1.05 does not outvote the CFR triangulation.

**(c) Log-linear regression on daily per-day increments.** Cases 0.853 (21 d) / 1.003 (28 d) /
1.002 (35 d); deaths 0.826 / 0.977 / 1.023. The 21-day windows, which sit almost entirely inside
the declining stretch, read lowest.

**(d) CFR consistency pins the death PMF against the case PMF.** In steady state with weekly growth
r, the reported death:case ratio is CFR_asc · r^(−τ) · M_d/M_c, where M = Σ_j q_j r^(−j) and
τ = 9/7 weeks (WHO ERT 2014). CFR_asc is anchored in-repo three ways: **p_obs = 0.513
[90% 0.425–0.600]**; **p_bench · ρ_d/ρ_c = 0.400 × 0.754/0.600 = 0.503**; and the resolved-outcome
CFR **0.6806**, an *upper bound only* (recoveries backfill more slowly than deaths — on 08-29,
**1745 of 6022** confirmed cases were still unresolved).

Solving N_true(deaths)/N_true(cases) = p_bench · r^(−τ) for r on each flow variant:

| variant | reported d:c | best r | residual gap |
|---|---|---|---|
| current week (508.5 c / 269 d) | 0.5290 | **0.965** | 0.09% |
| current week, de-dumped (no dump this week) | 0.5290 | **0.965** | 0.09% |
| 4-week pooled, 08-08…08-29 | 0.5513 | **0.940** | 0.12% |
| lower case bracket (431) | 0.6241 | 0.865 | 0.37% |
| upper case bracket (586) | 0.4590 | 1.065 | 0.09% |

**The tension that closed last week has partly reopened**, but for a benign reason: the 4-week
window now excludes the low-ratio week ending 08-01 and so reads a higher pooled d:c. The minimax r
over the two main variants is **0.952** (worst residual 2.23%) under this run's ρ pair and **0.955**
(2.20%) under last run's; **0.955 is published**. At r = 1 exactly the check collapses to the
**PMF-independent** identity (reported d/c) · (ρ_c/ρ_d) / p_bench − 1, which reads **+5.2%** (current
week) and **+9.7%** (4-week pooled). The case brackets alone move the optimum from 0.865 to 1.065 —
a reminder that a missing week-boundary case value, not the delay model, is the dominant
uncertainty in r this week.

**(e) Sensitivity of the published fractions to r, and to the cohort-week case total:**

| r | C₀ cases | C₁ cases | C₀ deaths | C₁ deaths | M_c | M_d | N_true cases | N_true deaths |
|---|---|---|---|---|---|---|---|---|
| 0.85 | 0.062 | 0.348 | 0.101 | 0.417 | 1.339 | 1.391 | 633 | 256 |
| 0.90 | 0.061 | 0.347 | 0.099 | 0.416 | 1.200 | 1.227 | 706 | 291 |
| 0.95 | 0.060 | 0.346 | 0.098 | 0.415 | 1.089 | 1.099 | 778 | 325 |
| **0.955** | **0.060** | **0.346** | **0.098** | **0.415** | 1.079 | 1.088 | **785** | **328** |
| 1.00 | 0.059 | 0.345 | 0.097 | 0.414 | 0.998 | 0.997 | 850 | 358 |
| 1.05 | 0.058 | 0.344 | 0.095 | 0.413 | 0.921 | 0.913 | 920 | 391 |

C₀ moves by **0.004** across r ∈ [0.85, 1.05] while N_true moves by ~45%. And across the full case
bracket [431, 586] the implied N_true(cases) spans **666 → 905** while the C_k are **unchanged**
(the cohort size rescales, the delay profile does not). **The published fractions are robust to
both; the implied counts of §7 are not.**

**(f) Own-week share of the current report.** At r = 0.955 the steady-state share of a report week's
total belonging to its *own* occurrence week is q₀/M = 0.093 for cases and 0.119 for deaths. So of
the ~509 cases reported in the week ending 2026-08-29, only ~**47** are current-cohort and ~**462**
are late reports of earlier weeks; of the 269 deaths, ~**32** are current-cohort. This is
`unreported_this_week ≈ 0.94` seen from the other side, and it is why a *falling* report-date series
is only weak evidence that the current cohort is small.

---

## 6. Uganda specifics — five weeks frozen, and the one positive signal did not repeat

Uganda's *epidemiological* delay is short: cases would arise among traced contacts (831 listed, 821
through 21-day follow-up, 3525 persons tested, 594/604 alerts verified), so onset→confirmation is
~5 d. The binding constraint is the **publication cut-off**, and it has got worse again.

The dashboard's as-of date has now been **2026-07-28 for five consecutive scrapes** (repo syncs
dated 07-28, 08-11, 08-18, 08-25 and 09-01), with `dashboard_updated_relative` moving 7 d → 10 d →
21 d → 28 d → **"Updated 35 days ago"**, a case series still ending 2026-07-28 with the same 66
rows. Last week's single counter-signal — the retrospective revision of `total_persons_tested` from
2482 to 3525 — **did not repeat**; the field is unchanged and every case/death/recovery field is
untouched (§3.7).

1. **`unreported_this_week` → ~1.** The last Uganda publication is as-of 2026-07-28, **twenty-six
   days before the cohort week even starts**. No report was published inside the week ending
   2026-08-29, so *by construction* none of that week's occurrences could appear in it. The
   published **0.994** is the floor of §4.2, and its 0.994–0.995 interval is intentionally tight
   because the underlying fact is observed rather than modelled — this is the one place in the file
   where a near-degenerate interval is the honest answer.
2. **The +1/+2 split has moved fully past the week boundary.** Last run the median first refresh sat
   at day 14.8 on a clock where week +1 ended at day 13, and the median late split was (0.058,
   0.692). This run the last refresh sits at day −26 and G₁ is truncated at 35 d, putting the median
   first refresh at ≈ **day 14** again — but now with essentially no median mass inside week +1 at
   all, so `late_+1` falls to the **0.002 minimum step** and `late_+2` rises to **0.740** (cases) /
   **0.593** (deaths). **Read this as "the first refresh is now, at the median, all but certain to
   land in week +2", not as a change in evidence**: the 90% intervals barely moved (cases late_+1
   still spans 0.002–0.767) and that width is the honest representation.
3. `still_unreported_+4` edges up 0.116 → **0.118** (cases) and 0.158 → **0.165** (deaths).

**Caveat on the cohort.** Last case 2026-06-21 — **72 days** ago; four complete zero epi weeks
observed and four more with no data; 0 active contacts; 0 admissions; 18/20 recovered; the **42-day
countdown completed 2026-08-02**, three weeks before this cohort week began. The true Uganda cohort
for this week is almost certainly **zero**, so these rows are a conditional profile with implied
late counts ≈ 0. The lengthening stall remains at least as consistent with a dashboard being wound
down after an outbreak has ended as with a surveillance failure — which is why the *quiescent* gap
prior was lengthened again while the **responsiveness** prior s was cut only modestly (0.45 → 0.42).

---

## 7. Results and implied counts

| country | metric | unreported_this_week (median) | 50% | 90% | late +1 / +2 / +3 / +4 | still +1 / +2 / +3 / +4 |
|---|---|---|---|---|---|---|
| DRC | cases | **0.941** | 0.918–0.959 | 0.878–0.978 | 0.283 / 0.149 / 0.054 / 0.026 | 0.658 / 0.509 / 0.455 / **0.429** |
| DRC | deaths | **0.901** | 0.869–0.929 | 0.814–0.959 | 0.313 / 0.147 / 0.083 / 0.051 | 0.588 / 0.441 / 0.358 / **0.307** |
| Uganda | cases | **0.994** | 0.994–0.995 | 0.994–0.995 | 0.002 / 0.740 / 0.097 / 0.037 | 0.992 / 0.252 / 0.155 / **0.118** |
| Uganda | deaths | **0.994** | 0.994–0.995 | 0.994–0.995 | 0.002 / 0.593 / 0.153 / 0.081 | 0.992 / 0.399 / 0.246 / **0.165** |

The **recoverable** share of the missing mass — Σ late(+1..+4) — is **0.512** (DRC cases),
**0.594** (DRC deaths), **0.876** (Uganda cases) and **0.829** (Uganda deaths) of the week's true
cohort. For DRC cases slightly over half of what is missing today comes back within four weeks; for
DRC deaths ~66% does; for Uganda the recoverable share dominates because its residual is almost
entirely the (small) permanent tail plus publication risk.

Coherence holds exactly for all four: Σ late(+1..+4) + still(+4) = unreported_this_week, and
still(+k) = unreported − Σ_{j≤k} late(+j), with still non-increasing
(`scripts/late_reporting_selfcheck_2026-09-01.py`: all 36 rows pass).

### Implied counts (context only — the CSV carries fractions)

Cohort-week report-date flow: **~509 cases** (opening boundary 5514 observed; closing boundary
bracketed [431, 586] and interpolated to 508.5) and **269 deaths** (both boundaries observed). No
batch dump was detected in this week for either metric, so there is no de-dumped variant. Dividing
by M (r = 0.955: M_c = 1.079, M_d = 1.088) and by (1 − w_never):

* **DRC cases:** N_true(week ending 2026-08-29) ≈ **781** (508.5 / 1.079 / 0.604). Of these only
  ~**46** were in the 2026-08-29 sitrep N°107; ~**221** arrive by 09-05, ~**116** by 09-12, ~**42**
  by 09-19, ~**20** by 09-26; ~**335** still missing at +4, of which ~**309** permanently. So
  roughly **400 late case reports attributable to this one week alone** will surface in the INSP
  sitreps for the weeks ending 09-05 → 09-26, on top of those weeks' own on-time flow. Across the
  case bracket [431, 586] this cohort spans **666–905**, so treat the level as soft.
* **DRC deaths:** N_true ≈ **325** (269 / 1.088 / 0.762). ~**32** on time; late
  ~**102 / 48 / 27 / 17** = about **193 late death reports** over the four weeks; ~**100** still
  missing at +4, ~**77** permanently.
  Cross-check on the true cohort: 325/781 = **0.416** against 0.400 · 0.955^(−9/7) = **0.424** — a
  1.9% gap, i.e. the §5d minimax residual. (The resolved-outcome 0.681 of §3.5 is the CFR among
  **ascertained** cases and must not be applied to the true cohort.)
* **Week-on-week level.** Under *this* single spec the previous week's cohort re-reads as
  569/1.079/0.604 ≈ **873** cases and 317/1.088/0.762 ≈ **382** deaths, so the crude cohort ratio is
  **0.89** (cases) / **0.85** (deaths). The fitted occurrence curve says 0.85–0.95, and the CFR
  triangulation 0.94–0.965. Treat all count arithmetic here as far softer than the CSV.
* **Uganda:** cohort ≈ 0 for both metrics; implied late counts ≈ 0.

**How fast each backfills.** Against the *recoverable* mass, **DRC cases recover 84% of it within
two weeks** (0.283 + 0.149 = 0.432 of 0.512) — a fast 1–2-week lab catch-up riding on a thin
3–4-week retrospective tail, consistent with Tang et al.'s finding that revision dynamics are
sharpest in the early reporting stages — but 0.429 of the cohort is still missing at +4, most of it
permanently. **DRC deaths recover 77% by +2** (0.460 of 0.594) and carry visibly more mass at +3/+4
(0.083 / 0.051 vs 0.054 / 0.026 for cases), yet leave a *smaller* residual (0.307), because fewer
deaths than cases are permanently lost. Uganda's median profile puts nearly all of its recoverable
mass in a single week (+2), because that is when the stalled dashboard is most likely to refresh;
its horizon-0 is the highest of the four and its late-report intervals by far the widest.

---

## 8. Recoverable delay vs permanent undercount — keep these separate

Everything above is **recoverable backfill**: cases and deaths that *will* be reported, just not
yet. It is a different quantity from the **permanent undercount** (events never captured at all),
which is estimated separately.

The bridge is `still_unreported_fraction` at **+4**, and it decomposes cleanly (permanent column =
the realised Monte-Carlo median of the imported w_never):

| | still_unreported_+4 | = permanent (imported) | + pipeline beyond +4 |
|---|---|---|---|
| DRC cases | **0.429** | 0.396 | 0.033 |
| DRC deaths | **0.307** | 0.238 | 0.069 |
| Uganda cases | **0.118** | 0.079 | 0.039 |
| Uganda deaths | **0.165** | 0.048 | 0.117 |

The permanent column is **not estimated here** — it is the dedicated undercount estimator's
in-repo output (§1.1, `forecasts/underreporting/2026-09-01_full.csv`, DRC anchor 2026-08-28),
imported so the two forecasts join up. In every case `still_unreported_+4 > permanent`, as it must
be: the residual at four weeks is the permanent loss *plus* whatever is still in the pipeline. The
pipeline-beyond-+4 term is essentially unchanged for both DRC metrics (cases 0.030 → **0.033**,
deaths 0.069 → **0.069**).

Two consequences for whoever combines these outputs:

1. **Do not add the two files' numbers together.** `still_unreported_+4` already *contains* the
   permanent undercount; the marginal information this file adds over the undercount estimator is
   the 0.512 / 0.594 recoverable share and its weekly shape.
2. **The permanent input is same-date this run** (unlike 2026-08-25, where it lagged by a week), so
   no staleness inflation was applied and the bridge is exact up to Beta-draw skew.

---

## 9. Material revisions vs the 2026-08-25 run

| quantity | 2026-08-25 | 2026-09-01 | driver |
|---|---|---|---|
| current_week_ending | 2026-08-22 | **2026-08-29** | grid advanced one week |
| anchor (DRC / Uganda) | 08-22 / 07-28 | **08-30 / 07-28** | 8 new DRC sitrep-days; **no** new Uganda snapshot |
| data repairs | drop 08-06; 08-12…08-14, 08-18, 08-21, 08-22 | **same set, plus four new**: 08-23, 08-27, 08-29 (cases not captured; deaths & recoveries recovered from the mis-assigned columns) and 08-30 (cases ← the "recovered" cell, 39 discarded) | leading-edge grid scrapes; adjudication now **mechanised** (bracket + rate-plausibility) rather than argued row by row |
| **previous week's case total** | 598 (six days × 7/6) | **569** (both boundaries now observed) | **the 2026-08-22 case value arrived in the mirror (5514)**; last week's completion over-estimated by 5.1%, and Sat 08-22 was the week's lowest day (+56) |
| current-week case total | — | **508.5**, bracketed [431, 586] | opening boundary observed, closing boundary bracketed by 08-30 rather than extrapolated |
| current-week death total | 317 (7 d) | **269** (7 d, both boundaries observed) | — |
| within-week growth r | 0.97 (0.85–1.12) | **0.955 (0.84–1.10)** | CFR variants no longer agree (0.965 current week vs 0.940 pooled) → minimax; convolution readings fell to 0.77–0.95; interval widened |
| DRC cases w_slow / μ₁ / μ₂ | 0.165 / 7.2 / 23.5 | **0.170 / 7.2 / 24.0** (w₂ sd 0.070 → **0.075**) | **first lengthening after three cuts**: the six-day CV 0.098 that justified the last cut re-reads as **0.171** on the completed week; only **2/7** genuine single-day case observations this week; isolation stock at a **series high 896** with stock/confirmations up 1.39 → 1.62; Beesley et al. on non-stationary delay mechanisms |
| DRC deaths w_slow / μ₂ | 0.42 / 20.5 | **0.41 / 20.5** | apparent-CFR drift +0.00128 → **+0.00060**/day; weekly d:c 0.557 → 0.529; resolved CFR 0.6877 → 0.6806; fully observed dump-free week (CV 0.143). Brakes: 4-week pooled d:c rose 0.5346 → 0.5513 on window composition; a death batch is overdue (18 d vs ~fortnightly) |
| implied mean delay, cases / deaths (Monte-Carlo medians) | 9.9 / 11.5 d | **10.1 / 11.3 d** | the two channels moved in **opposite** directions; the death−case gap narrowed 1.6 → 1.2 d |
| deconvolution | 1.06, λ-invariant (projected gradient) | **1.04–1.06, λ-invariant (proper NNLS)** | solver replaced; the earlier implementation had not converged (it returned 0.48–1.61 across λ before the fix) |
| Uganda cut-off model | G₁ > 28 d, gap median 20 d, last refresh day −19, s = 0.45 | **G₁ > 35 d, gap median 22 d, last refresh day −26, s = 0.42** | fifth frozen scrape, "Updated 35 days ago"; last run's `total_persons_tested` revision did **not** repeat |
| w_never source | `underreporting/2026-08-18_full.csv` (one run stale, sd ×1.10) | **`underreporting/2026-09-01_full.csv` (SAME DATE, no inflation)** | the undercount estimator has a same-date output this run; DRC cases 0.413 → **0.400**, deaths 0.260 → **0.246** |
| DRC cases unreported_this_week | 0.942 | **0.941** | longer case delay pushes it up, a smaller permanent tail (0.413 → 0.400) pushes it down; near cancellation |
| DRC deaths unreported_this_week | 0.905 | **0.901** | shorter death delay and a smaller permanent tail both push down |
| Uganda cases / deaths unreported | 0.994 / 0.994 | **0.994 / 0.994** | still no report inside the cohort week (floor) |
| DRC cases / deaths still_+4 | 0.439 / 0.320 | **0.429 / 0.307** | smaller imported permanent tail |
| recoverable share, DRC cases / deaths | 0.503 / 0.585 | **0.512 / 0.594** | slightly more of the missing mass is recoverable, because less of it is permanent |
| Uganda late +1 / +2 (cases) | 0.058 / 0.692 | **0.002 / 0.740** | the median first refresh is now wholly past the week-+1 boundary — a boundary effect, §6 |
| new machinery | — | mechanical column adjudication; genuine-vs-smeared smoothness diagnostic; minimax r; MIN_STEP rule | §1.1, §3.2, §5d, §4.2‡ |
| Monte-Carlo draws / seed | 400k / 20260825 | 400k / **20260901** | — |
| new source | Charniga et al. 2024 | **Beesley LJ, Osthus D, Del Valle SY (2022)**, PLoS Comput Biol 18:e1010115 | delay mechanisms change substantially between periods — the warrant for not extrapolating the case-delay trend |

**The substantive change this week is a correction, not a new signal.** Last run's case-delay cut
rested on a smoothness statistic computed over an incomplete week; the missing day has arrived and
weakened it, and this week's case series is too gappy to compute the statistic at all. Combined with
a suspected-case stock at a series high, that is enough to pause and slightly reverse the case-side
shortening. The death channel, which *is* fully observed this week, continued to shorten on four
independent signals. Net effect on the headline is small (case horizon-0 −0.001, death −0.004),
because a smaller imported permanent tail offsets the longer case delay.

---

## 10. Main uncertainties

1. **No reporting triangle.** The repo has report-date cumulative totals only — no line list, no
   onset dates, no revision history. The delay PMF therefore cannot be *estimated*, only
   constrained (literature shape + §3 arithmetic + §5 checks). This remains the single largest
   source of uncertainty and is why the 90% interval on DRC cases spans 0.878–0.978.
2. **Three of the cohort week's seven days carry no case value.** 08-23, 08-27 and 08-29 were
   scraped without a usable cumulative case count. The closing boundary is *bracketed* by 08-30
   (better than last run's extrapolation), but the bracket is wide: the week total lies in
   [431, 586] and the implied cohort in [666, 905]. This has **no effect on the published
   fractions** (§5e) but it dominates the implied counts, and it dominates r as well — the CFR
   triangulation optimum moves from 0.865 to 1.065 across that bracket alone.
3. **The case-side delay is now the least directly evidenced component.** With only 2/7 genuine
   single-day observations, neither the smoothness diagnostic nor the dump detector has power inside
   the cohort week for cases. The lengthening adopted here rests on the *correction* of last week's
   statistic plus the isolation-stock signal, both indirect. If the isolation rise is instead a
   reporting artefact (the field is choppy: 808 → 792 → 770 → 843 → 896), the case delay is closer
   to last week's 9.9 d and horizon-0 is overstated by ~0.002.
4. **Scrape quality at the leading edge is not improving.** Four more dates needed repair this run
   and three lost the case metric entirely. Every repair is forced by a monotonicity bracket plus a
   rate-plausibility test, and none touches a value used as a *week boundary* except 08-30 (which
   is used only to bracket, not to set, the closing boundary). But the repairs rest on brackets, not
   labels: they establish which *metric* each number is, and would not catch a value that is wrong
   but still monotone.
5. **Is the turn-down real, and how steep?** The report-date flow fell 11% per day for cases and 15%
   for deaths this week. The readings on occurrence growth now span 0.77 to 1.06, much wider than
   last week's near-consensus. Because N_true = R/M(r), the *level* of the implied cohort is
   sensitive to r in a way the *fractions* are not (§5e: N_true 633 → 920 across r ∈ [0.85, 1.05]
   while C₀ moves 0.004). **Treat the count arithmetic of §7 as far softer than the CSV**, and read
   it alongside the count-forecast and turning-point outputs.
6. **Death attribution remains the weakest-identified component**, though it is the better-observed
   of the two this week: w_slow = 0.41 is pinned by the CFR cross-check (§5d), by the absence of a
   death batch in a fully observed week and by the decelerating apparent-CFR drift — not by any
   direct observation of community-death swabbing in this outbreak. Eighteen days without a death
   batch is longer than this series' roughly fortnightly spacing (07-06, 07-22, 08-09, 08-11), so a
   fresh one would not be surprising and would argue the tail back out.
7. **Testing scale-up cuts both ways — and its meter has been dark for 27 days.** The investigation
   queue has not been published since 2026-08-05, so the strongest confounder (scale-up
   accelerating catch-up while simultaneously surfacing older backlog) cannot be tracked. The
   isolation stock, the only pipeline series that *is* published through the cohort week, is at a
   series high — which is consistent with either reading. Both mixture components are kept wide
   rather than picking a side.
8. **Uganda is conditional, and its channel's date stamp is five weeks frozen.** With a
   near-certainly-empty cohort (72 days since the last case; the 42-day countdown completed 30 days
   ago), its rows describe what *would* happen to an event that occurred, not an event believed to
   have occurred. Its horizon-0 interval is deliberately near-degenerate (§4.2 †) and its
   late-report intervals deliberately very wide; the +1/+2 median split is a boundary artefact
   (§6.2) and should not be read as a six-fold change in evidence.
9. **The permanent tail is imported, not estimated here.** It is same-date this run, which removes
   last week's staleness caveat, but any revision to `forecasts/underreporting/2026-09-01_full.csv`
   propagates directly into horizon-0 and every `still_unreported_+k` in this file.
