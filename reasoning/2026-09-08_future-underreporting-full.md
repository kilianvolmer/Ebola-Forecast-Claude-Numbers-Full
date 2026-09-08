# Reporting-delay / backfill nowcast — 2026 Bundibugyo EVD outbreak (DRC, Uganda)

**forecast_date:** 2026-09-08
**current_week_ending:** 2026-09-05 (MMWR-style epi week, Sun 2026-08-30 → Sat 2026-09-05)
**anchor_date:** DRC 2026-09-05 · Uganda 2026-07-28
**Output CSV:** `forecasts/future_underreporting/2026-09-08_full.csv` (36 rows = 18 per country)
**Prior run:** `reasoning/2026-09-01_future-underreporting-full.md` /
`forecasts/future_underreporting/2026-09-01_full.csv` — used as a prior, revisions itemised in §9.

> **What this is.** A nowcast of *recoverable* reporting delay for the **most recent week's
> occurrence cohort**: of the cases (deaths) that truly occurred in the week ending
> **2026-09-05**, what fraction was **not** in that week's report, and how that missing mass
> arrives as **late reports** over the following four weeks. It is **not** a four-week count
> forecast, and it is **not** the permanent undercount — see §8.

**Headline.** The medians barely moved this week; the *evidence* moved a great deal. For the first
time since the week ending 2026-08-15 the cohort week is **completely observed** — both week
boundaries plus all seven interior days, for **both** metrics, with **no column repairs needed
anywhere in the series**. Two of the previous run's three largest stated uncertainties are therefore
retired, and one of its key measurements (a lumpy August case backfill) has been **withdrawn by the
data itself**.

---

## 1. Sources

### 1.1 Outbreak data — repository only (no current-outbreak figures taken from the web)

| File | Content used | Provenance |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC daily cumulative confirmed cases / confirmed deaths / recovered / suspected / suspected-in-isolation / suspected-under-investigation, 2026-05-14 → **2026-09-05** (**107 rows**, 7 more than last run). Cohort-week boundary values, both **observed**: cases **6041 (08-29) → 6604 (09-05)**, deaths **2911 → 3175**, recoveries **1366 → 1548** | INSP DRC sitreps, mirrored at `https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/` |
| `data/processed/DRC_numerical_data_daily_metadata.json` | GitHub mirror `latest_date` **2026-09-05** for cases (6604), deaths (3175), recoveries (1548) and isolation (851) — the mirror has **caught up to the primary source** (it lagged by 2 days in each of the two previous runs). `insp_fallback` records the direct INSP grid scrape for **2026-09-05 = SitRep N°114** (<https://insp.cd/sitrep-n114-mvebdb-06-09-2026/>, PDF `SitRep_MVEBDB_114_05_09_2026.pdf`) — simultaneously this run's **anchor** and its **horizon-0 report**. `national_cumulative_suspected_cases` and `..._under_investigation` still stop at **2026-08-04**, `..._suspected_deaths` at **2026-07-11** | same |
| `data/processed/outdated_INSP_reports.csv` | Log of INSP sitreps superseded by revised re-issues. **Still 3 entries, latest `moved_at` 2026-07-28** — unchanged for a **sixth** consecutive week, i.e. no INSP sitrep has been re-issued in revised form | same |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new / cumulative confirmed cases, 2026-05-15 → **2026-07-28** (66 rows, **unchanged for a sixth run**); cumulative **20**; last day with a new case **2026-06-21** | Uganda MoH EVD dashboard |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Still only **two** snapshots (2026-07-21, 2026-07-28); cases 20, deaths 2, recoveries 18, admissions 0, active contacts 0, contacts listed 831, 21-day follow-up completed 821, imported 15, **local 5**, alerts 604 / verified 594, persons tested 3525. **Not one field moved this week** | same |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | `dashboard_as_of_date` = **2026-07-28** (unchanged), `dashboard_updated_relative` = **"Updated 42 days ago"** (was 35), `case_series_end` = 2026-07-28, `case_series_rows` = 66 | same |
| **git history of** `data/processed/DRC_numerical_data_daily.csv` | **Seven weekly vintages** of the same file (the "Sync processed from kilianvolmer/Ebola-Data-Claude" commits, as-of 2026-07-28 / 08-04 / 08-11 / 08-18 / 08-25 / 09-01 / 09-08). Used as a **revision triangle** — §3.7 | same file, earlier states |

#### Data-quality: no repairs were needed this run

Every previous run in this series had to re-identify mis-assigned columns on leading-edge grid
scrapes (values published under `cases` that were actually deaths, and so on). **This run does
not.** `scripts/late_reporting_evidence_2026-09-08.py` §0 finds, over the whole 107-row series:

* **0 monotonicity violations** on cumulative cases, deaths and recoveries;
* **0 violations of `cases > deaths > recovered`** on any row where the relevant pair is present;
* daily-cell coverage from 2026-08-01 onward of **35/36** days for cases, **35/36** for deaths and
  **30/36** for recoveries (the one missing case/death day is 2026-08-05);
* the 8 calendar days with no row at all (05-15, 05-16, 06-12, 06-26, 06-28, 07-16, 07-28, 07-29)
  are all **before August** and none is a week boundary used here.

The three cells that forced the previous run's most consequential judgements have all been repaired
upstream: **2026-08-06** now reads `4120 / 1887` (it was `5 / 53`, and the 2026-09-01 run **dropped
the row**); **2026-08-21 / 08-23 / 08-27 / 08-29 / 08-30** now carry correctly assigned case values
(5458 / 5584 / 5863 / 6041 / 6100). The calibration script therefore reads
`data/processed/DRC_numerical_data_daily.csv` **directly**, with an assertion block that halts the
run if the monotonicity/ordering claim above is ever false.

One consequence is a genuine restatement of *history* rather than of the leading edge, and it is
treated as such throughout (§3.7): the **2026-08-08** cell moved **4209 → 4294** cases and
**1916 → 1960** deaths, which shifts 85 cases and 44 deaths from the week ending 08-15 into the week
ending 08-08 without changing their sum.

**One further in-repo input, for the permanent tail only.** The dedicated permanent-undercount
estimator's newest output, `forecasts/underreporting/2026-09-08_full.csv`
(`quantity = underreporting_rate`). It is **same-date**, and its DRC `anchor_date` (**2026-09-05**)
is *exactly* this run's DRC anchor; Uganda is on the same frozen 2026-07-28 dashboard stamp. The
§8 bridge is therefore exact and **no staleness inflation is applied**.

| | permanent never-captured fraction | 50% | 90% |
|---|---|---|---|
| DRC cases | **0.403** | 0.328–0.476 | 0.217–0.578 |
| DRC deaths | **0.239** | 0.182–0.304 | 0.115–0.406 |
| Uganda cases | **0.101** | 0.054–0.166 | 0.016–0.291 |
| Uganda deaths | **0.079** | 0.037–0.147 | 0.010–0.298 |

These are adopted verbatim as this model's `w_never` (Beta sd matched as (hi90 − lo90)/3.29). The
same file supplies the reporting rates used in the CFR cross-check of §5d, **ρ_c = 0.597** and
**ρ_d = 0.761**. The benchmark **p_bench = Beta(mean 0.400, sd 0.065)** (pooled CFR of the two prior
Bundibugyo-virus outbreaks) and the delay-adjusted CFR among ascertained cases
**p_obs = 0.511 [90% 0.424–0.597]** are carried from `reasoning/2026-09-01_underreporting-full.md`,
because no 2026-09-08 write-up of the undercount estimator exists in the repo at run time. Note the
carried pair is *consistent* with the same-date rates: ρ_d/ρ_c = 0.761/0.597 = **1.275** against
p_obs/p_bench = 0.511/0.400 = **1.278**.

### 1.2 Method and delay-shape literature (web)

Nowcasting / right-truncation method:

* **Tariq A, Yan P, Bleichrodt A, Chowell G (2025).** *Nowcast-It: A Practical Toolbox for
  Real-Time Adjustment of Reporting Delays in Epidemic Surveillance.* **Viruses** 17(12):1598.
  doi:10.3390/v17121598 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/>
  (**re-verified 2026-09-08**). Reverse-time-hazard estimation on a right-truncated reporting
  triangle, the estimator being "the empirical conditional probability (Pr^(X=x|X≤x))".
  Non-stationarity is handled by a delay window *m*, "choosing the most recent '*m*' weeks
  (according to week of reporting) that we believe the reporting practice has been reasonably
  stable." For the **3 March 2019 DRC-Ebola** data **m = 7** was selected (**MAE 1.66, MSE 15.13,
  95% PI 95.34%**), ahead of m = 9 (1.87 / 30.49) and m = 11 (2.26 / 46.56). This is why §5a fits
  **7-, 9- and 12-week** windows rather than the whole epidemic, and why the delay parameters are
  allowed to move each run.
* **Johnson KE, Tang ML, Tyszka E, et al. (2026).** *Baseline nowcasting methods for handling
  delays in epidemiological data.* **Wellcome Open Res** 10:614.
  doi:10.12688/wellcomeopenres.25027.2 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC13005074/>
  (**NEW this run**, retrieved 2026-09-08; this is the peer-reviewed version of the
  `baselinenowcast` write-up earlier runs cited as a blog post). Verbatim: the format "where each
  reference time is a row and each reporting delay is a column, this data is known as the
  'reporting triangle' because the observations form a triangle with the bottom right elements not
  yet observed"; if the unobserved part is simply omitted, "then our case counts will be
  systematically downward biased". The chain-ladder step, verbatim: "First compute the ratio between
  the first delay and the second delay for all reference times when both delays are fully
  observed… Divide the partially observed row of the first delay column by the ratio to impute the
  missing component." And on data requirements: "The empirical delay distribution can be estimated
  directly from a complete reporting matrix with N rows (reference times) by dividing the sum of
  each column (delays) by the total count." **This is the warrant for §3.7** — and, equally, for
  §10.1: the triangle the repository *does* contain is indexed by **vintage**, not by reference
  time, so the delay PMF still cannot be estimated from it.
  Supporting package documentation: <https://baselinenowcast.epinowcast.org/reference/reporting_triangle-class.html>
  (rows "Reference dates", columns "Delays (0, 1, 2, …)", entries "Incident cases at each reference
  date and delay"), retrieved 2026-09-08.
* **Charniga K, Park SW, Akhmetzhanov AR, Cori A, Dushoff J, Funk S, Gostic KM, Linton NM, Lison A,
  Overton CE, Pulliam JRC, Ward T, Cauchemez S, Abbott S (2024).** *Best practices for estimating
  and reporting epidemiological delay distributions of infectious diseases using public health
  surveillance and healthcare data.* **arXiv:2405.08841** — <https://arxiv.org/abs/2405.08841>
  (carried). "delays are often right truncated when being estimated in real time (not all events
  that have occurred have been observed yet)", and dynamical bias: "during a rapidly growing or
  declining outbreak, overrepresentation or underrepresentation, respectively, of recently infected
  cases in the data can lead to bias in estimates." Why the within-week growth `r` is carried
  explicitly through the PMF rather than assumed 1.
* **Beesley LJ, Osthus D, Del Valle SY (2022).** *Addressing delayed case reporting in infectious
  disease forecast modeling.* **PLoS Comput Biol** 18:e1010115. doi:10.1371/journal.pcbi.1010115,
  PMID 35658007 (**abstract re-verified 2026-09-08** via the Europe PMC REST API). Verbatim from the
  abstract: "Due to delays in case reporting, however, forecasting models may often underestimate
  the current and future disease burden", and among the fallbacks when the reporting error is not
  well known, "Provided alternatives include excluding recently-reported data and performing
  sensitivity analysis." *The earlier runs' quote "the reporting delay mechanism sometimes changed
  substantially between seasons for individual states" is from the full text and was not re-verified
  this run; the argument it supported — do not extrapolate a multi-week drift in an indirectly
  identified parameter — is retained on the abstract's weaker but sufficient basis, and is why the
  death-side `w2` prior is **widened** this run.*
* **Tang J, Rumack A, Wilder B, Rosenfeld R (2025).** *Real-time forecasting of data revisions in
  epidemic surveillance streams.* **PLoS Comput Biol** 21(11):e1013709.
  doi:10.1371/journal.pcbi.1013709, PMID 41264651 (**abstract re-verified 2026-09-08** via Europe
  PMC). Verbatim: "Epidemic data streams undergo frequent revisions due to reporting delays
  ('backfill') and other factors", and Delphi-RF "delivers accurate revision forecasts, particularly
  in early reporting stages" — external support for a fast 1–2-week catch-up plus a thinner
  multi-week tail. *The numeric target lag L = 14 d for confirmed-case streams quoted in earlier
  runs comes from the full text and is not re-verified; no parameter depends on it.*
* Höhle M, an der Heiden M (2014). *Bayesian nowcasting during the STEC O104:H4 outbreak in
  Germany, 2011.* **Biometrics** 70(4):993–1002. doi:10.1111/biom.12194. *(carried)*
* McGough SF, Johansson MA, Lipsitch M, Menzies NA (2020). *Nowcasting by Bayesian Smoothing.*
  **PLoS Comput Biol** 16(4):e1007735. doi:10.1371/journal.pcbi.1007735. Delay-probability vector
  β_d over a reporting triangle; occurred-but-not-yet-reported estimated as N_t = Σ_d n_{t,d}.
  **This is the structure adopted here**, with the β_d supplied from literature + in-repo
  calibration rather than learned from a reference-time triangle (§10.1). *(carried)*
* Günther F, Bender A, Katz K, Küchenhoff H, Höhle M (2021). *Nowcasting the COVID-19 pandemic in
  Bavaria.* **Biometrical Journal** 63(3):490–502. doi:10.1002/bimj.202000112. *(carried)*

EVD reporting-delay magnitudes:

| Source | Estimate | Status |
|---|---|---|
| Akhmetzhanov AR, Lee H, Jung SM, Kayano T, Yuan B, Nishiura H (2019), *Analyzing and forecasting the Ebola incidence in North Kivu, DRC, from 2018–19 in real time*, **Epidemics** 27:123–131, doi:10.1016/j.epidem.2019.05.002, PMID 31080016 | Verbatim: "The mean reporting delay was estimated at **11.6 days (95% CI: 11.3, 11.9)** and the standard deviation was estimated to have changed from 26 November 2019 from **8.5-6.0 days**." Also, and directly on point for horizon 0: "It should be remembered that the latest count of cases is likely underestimated in real time" | **re-verified verbatim 2026-09-08** via the Europe PMC REST API (ScienceDirect returns 403 to automated fetches) |
| Tariq A, Roosa K, Mizumoto K, Chowell G (2019), *Assessing reporting delays and the effective reproduction number: the Ebola epidemic in DRC, May 2018–January 2019*, **Epidemics** 26:128–133, doi:10.1016/j.epidem.2019.01.003, PMID 30880169 | Verbatim: "The average reporting delay exhibited **81.1% decline** from a mean of **17.4 weeks (95% CI 13-24.1)** in May, 2018 to **3.3 weeks (95% CI 2.7-4.2)** in September, 2018" | **re-verified verbatim 2026-09-08** via Europe PMC |
| Mizumoto K, Tariq A, Roosa K, Kong J, Yan P, Chowell G (2019), **Euro Surveill** 24(42):1900588, doi:10.2807/1560-7917.ES.2019.24.42.1900588 | "decline in the reporting delay from an average of 25.7 (CI: 17.4–36.04) days in February 2019 to **11.02 (CI: 10.28–11.8) days in September 2019**" | carried; the citation was re-verified 2026-09-08 but **this figure is in the full text, not the abstract, and was not re-verified this run** — it is used only as one of three corroborating magnitudes |
| WHO Ebola Response Team (2014), **NEJM** 371:1481–95, doi:10.1056/NEJMoa1411100 | Onset→hospitalisation 5.3 → 4.3 d; hospitalisation→death 4.2 ± 6.4 d ⇒ onset→death **≈ 9 d** (τ in §5d) | citation re-verified 2026-09-08; the two component delays are **full-text** figures, not re-verified. τ enters only the CFR cross-check, and §5d shows the optimum for `r` is far more sensitive to the flow variant than to τ |
| Keita M et al. (2021), **Emerg Infect Dis** 27(12):2988–98, doi:10.3201/eid2712.210290 | Verbatim (**re-verified 2026-09-08**): "194,768 alerts were received, of which 30,728 (15.8%) were validated as suspected cases. From these, 801 confirmed and 3 probable cases were detected", with "nearly all (97%) of alerts investigated within 2 hours of notification" | the 97%-in-2-hours figure is direct support for a **short routine (component-1) pathway** in a mature DRC EVD response; the community-death pathway motivating the death mixture's fat slow component is a full-text feature and is not quoted numerically here |
| Dalziel BD et al. (2018), **PLoS NTD** 12(1):e0006161, doi:10.1371/journal.pntd.0006161 | Sierra Leone 2014–16 district reporting rates 0.27–0.68 (Oct 2014) → ≥0.83 everywhere by Mar 2015; non-swabbed community deaths the main *permanent* loss | carried |

**Three mature-response DRC EVD benchmarks agree: 11.0 d, 11.6 d, 11.9 d.** All come from **weekly**
WHO sitreps and therefore carry up to a week of aggregation lag that does not apply to INSP's
**daily** publication, which is why the case mean delay adopted below sits ~1–2 d beneath that band.
That gap is also the brake on shortening the case channel any further (§4).

**Deliberately not used.** Searches for EVD delay methods again surfaced items describing the
**current** outbreak. **None was opened and no figure or parameter in this file comes from them**;
all outbreak arithmetic traces to `data/processed/` (and, for §3.7, to earlier git states of one of
those files).

### 1.3 Scripts (all date-labelled 2026-09-08)

* `scripts/late_reporting_evidence_2026-09-08.py` — series validation (monotonicity, ordering,
  coverage, calendar gaps), MMWR weekly aggregates, cohort-week per-day increments, genuine
  single-day dispersion, dump detection with the recoverable lower bound, pipeline stocks, CFR
  trajectories, sitrep cadence, revision check against the prior write-up, Uganda cadence.
* `scripts/late_reporting_triangle_2026-09-08.py` — **new this run**: builds the revision triangle
  from the seven git vintages of the daily file, and reports restatements, back-fills, chain-ladder
  weekly development factors and leading-edge cell completeness per vintage (§3.7).
* `scripts/late_reporting_calibration_2026-09-08.py` — convolution fits (7/9/12-week windows, full
  and de-dumped, full-PMF and fast-component-only), NNLS Tikhonov deconvolution, log-linear daily
  regression, CFR triangulation over five flow variants plus a minimax solve for `r`,
  r-sensitivity, smoothness diagnostic, PMF printout vs last run.
* `scripts/late_reporting_nowcast_2026-09-08.py` — the Monte-Carlo delay model that writes the CSV
  (400,000 draws, seed 20260908); imports `w_never` from the newest same-date-or-earlier
  permanent-undercount file and flags staleness.
* `scripts/late_reporting_selfcheck_2026-09-08.py` — CSV coherence / ordering / row-count / horizon-grid
  / bridge checks (**all 36 rows pass**).

---

## 2. Frame

* **Affected countries.**
  * **DRC** — active transmission; the reported case flow **turned back up** this week after two
    declining weeks, while the death flow stayed roughly flat (§3.1).
  * **Uganda** — retained per scope and for continuity, but it **fails an active-transmission test
    decisively**: no confirmed case since **2026-06-21** (**79 days** at forecast_date), the last
    **four complete observed epi weeks** all zero (ending 07-04 → 07-25) plus a zero 3-day partial
    to 07-28 and **five further complete weeks with no data at all** (ending 08-08 → 09-05), 0
    active contacts, 0 current admissions, 821/831 contacts through 21-day follow-up, 18/20
    recovered — and the **42-day (two-incubation-period) countdown from the last case completed
    2026-08-02, thirty-seven days ago and four full weeks before this cohort week began.** Its rows
    are therefore explicitly a *conditional-on-occurrence* delay profile ("*if* a case/death
    occurred in the week ending 2026-09-05, what share would be missing"), not a claim that Ugandan
    events are being hidden. Uganda was never a medevac-only importation — **5 of its 20 cases were
    local** — so it is not excluded on that ground; it is flagged, not dropped.
  * No third country appears anywhere in `data/processed/`, and there is no imported/medevac-only
    case in the repo to exclude.
* **Current week.** MMWR-style Sun–Sat week **2026-08-30 → 2026-09-05**. 2026-09-05 is a Saturday
  and is also the last date in the DRC feed, so this is the most recent *complete* epi week and it
  closes exactly at the leading edge.
* **Anchor.** DRC **2026-09-05** (SitRep N°114 — the latest data used); Uganda **2026-07-28**. At
  forecast_date the DRC feed is **3 days** stale and the Uganda feed **42 days** stale; neither gap
  is filled from the web.
* **The horizon-0 report.** For DRC this is **SitRep N°114 dated 2026-09-05** — the last report
  published *within* the cohort week, which this run is also the anchor (unlike 2026-09-01, where
  the anchor sat one day past the horizon-0 report). For Uganda **no report was published inside the
  cohort week at all**: the dashboard's as-of date is 2026-07-28, **thirty-three days before the
  week begins** (§6). That single fact drives Uganda's result.
* **Occurrence definition.** Cases = **date of symptom onset**; deaths = **date of death**. This is
  the standard nowcasting convention (McGough et al. 2020) and is what makes horizon 0 large: a
  case with onset on Sat 2026-09-05 has essentially no chance of being in the report dated
  2026-09-05.
* **Horizons.** +1 = 2026-09-12, +2 = 2026-09-19, +3 = 2026-09-26, +4 = 2026-10-03.

---

## 3. Truncation and delay-shape evidence (arithmetic)

### 3.1 Weekly report-date totals, DRC (MMWR Sun–Sat)

All boundaries in this table are **observed** — no interpolation, no completion, no bracket.

| week ending | new confirmed cases | new confirmed deaths | deaths/cases | new recoveries | detected batch excess |
|---|---|---|---|---|---|
| 2026-06-27 | 271 | 106 | 0.391 | 78 | — |
| 2026-07-04 | 287 | 146 | 0.509 | 76 | — |
| 2026-07-11 | 365 | 196 | 0.537 | 64 | +40 d (07-06) |
| 2026-07-18 | 418 | 228 | 0.545 | 148 | — |
| 2026-07-25 | 856 | 475 | 0.555 | 105 | **+306 c / +202 d (07-22)** |
| 2026-08-01 | 548 | 252 | 0.460 | 137 | none |
| 2026-08-08 | **546** *(was 461 last run)* | **303** *(was 259)* | 0.555 | 120 | none |
| 2026-08-15 | **651** *(was 736)* | **365** *(was 409)* | 0.561 | 212 | none |
| 2026-08-22 | 569 | 317 | 0.557 | 160 | none |
| 2026-08-29 | **527** *(was 508.5, bracket 431–586)* | 269 | 0.510 | 166 | none |
| **2026-09-05** | **563** | **264** | **0.469** | 182 | **none — for either metric** |

**The case flow turned back up; the death flow did not.** Per-day cases 81.3 → 75.3 → **80.4**
(this week's ratio **1.068**); per-day deaths 45.3 → 38.4 → **37.7** (ratio **0.981**). Over the six
weeks 08-01 → 09-05 the case flow is a **plateau** (548, 546, 651, 569, 527, 563; mean 567) while
deaths peaked at 08-15 and have declined since (252, 303, 365, 317, 269, 264). That divergence is
the main reason `r` is harder to pin this week than last (§5d).

Per-day increments inside the cohort week — **all seven are genuine single-day observations for both
metrics**, the first such week for cases since the week ending 2026-08-15:

| date | cases | deaths |
|---|---|---|
| Sun 2026-08-30 | +59 | +39 |
| Mon 08-31 | +86 | **+57** |
| Tue 09-01 | +64 | +32 |
| Wed 09-02 | +92 | +33 |
| Thu 09-03 | +94 | **+23** |
| Fri 09-04 | +86 | +39 |
| Sat 09-05 | +82 | +41 |

Cohort-week totals: cases **6604 − 6041 = 563**; deaths **3175 − 2911 = 264**. Nothing is
interpolated. Last run's cohort (week ending 08-29) had to be bracketed at [431, 586] and
interpolated to 508.5; it now re-reads as **527**, i.e. **inside the published bracket and 3.6%
above the published point estimate** — a small vindication of the bracketing approach.

### 3.2 Smoothness — measurable again, and stable on the case side

The dispersion of *genuine* single-day increments (excluding any day sitting behind a multi-day gap)
by week, from `scripts/late_reporting_calibration_2026-09-08.py` §f:

| week ending | cases n | mean | sd | CV | deaths n | mean | sd | CV |
|---|---|---|---|---|---|---|---|---|
| 2026-08-15 | 7/7 | 93.0 | 21.8 | 0.234 | 7/7 | 52.1 | 11.3 | 0.217 |
| 2026-08-22 | 7/7 | 81.3 | 13.9 | 0.171 | 7/7 | 45.3 | 7.4 | 0.164 |
| 2026-08-29 | 7/7 | 75.3 | 12.4 | **0.164** | 7/7 | 38.4 | 6.1 | **0.160** |
| **2026-09-05** | **7/7** | 80.4 | 13.6 | **0.169** | **7/7** | 37.7 | 10.5 | **0.278** |

Two readings, in opposite directions:

**(i) Cases: three consecutive fully observed weeks at CV 0.164–0.171.** Last run this statistic
could not be computed at all (2 of 7 genuine case observations) and the run before it rested on a
six-day CV of 0.098 that later re-read as 0.171 on the completed week. It is now a stable,
repeatable measurement. A tight daily case series with no batch is evidence against a **lumpy
retrospective channel**.

**(ii) Deaths: the series got markedly lumpier**, CV 0.160 → **0.278**, driven by +57 on Mon 08-31
(1.5× the trailing median) and +23 on Thu 09-03. Neither day clears the dump threshold (§3.3), but
the dispersion nearly doubled. This is the run's principal brake on shortening the death channel.

A caution that is applied throughout: a smooth *report-date* series bounds the **variance** of the
daily reporting process, not the **mean** delay. It argues against `w2` (the lumpy retrospective
weight), which is what moves below, and **not** against a long routine `μ1`, which is held.

### 3.3 How much of the missing mass is *demonstrably* recoverable — and a withdrawn measurement

Identifiable one-day batch excess as a share of reported flow (detector: a per-day increment above
2.0× the trailing 7-day median **and** at least 30 events above it):

* 4 weeks ending **2026-09-05**: cases **0 / 2310 = 0.0%**; deaths **0 / 1215 = 0.0%**
* 8 weeks ending 2026-09-05: cases **306 / 4678 = 6.5%**; deaths **202 / 2473 = 8.2%**
* **Last dump, both metrics: 2026-07-22 — forty-five days before the week end.**

**The August case dump has been withdrawn by the data.** The 2026-09-01 run detected +113 cases on
2026-08-09 (and +66 / +38 deaths on 08-09 / 08-11), and that single episode carried its *entire*
measured lumpy-backfill share (5.0% of cases and 8.3% of deaths over four weeks). Those increments
were computed against a 2026-08-08 boundary of **4209**. The feed has since restated that cell to
**4294** (§3.7), and with the corrected boundary the 08-09 increment is +87 against a trailing
median near 85 — **not a dump, and neither is any other day since 07-22**. So the direct,
report-date evidence for a lumpy retrospective channel in the last six weeks has gone from "one
visible episode 20 days before the week end" to **none in 45 days**.

**Two cautions, both applied as brakes in §4.** (i) These figures are **lower bounds** on the late
share: only *lumpy* backfill is visible in a report-date series, and diffuse late reports are
indistinguishable from on-time ones — the absence of dumps cannot by itself drive the delay to zero.
(ii) Unlike the last two runs, the detector now has **full power inside the cohort week** for both
metrics (7/7 days genuine), so "no dump this week" is a real negative result rather than an
untestable one. On the death side that cuts both ways: the historical death-batch spacing was
roughly fortnightly (07-06, 07-22 under the corrected series), and 45 days without one is well past
that, so a fresh batch is arguably overdue and would argue the death tail back out.

### 3.4 Pipeline pressure — one gauge dead, the other high but no longer worsening

`national_suspected_cases_under_investigation` has **no value after 2026-08-05** — now **34 days**
stale at forecast_date and 31 days before the week end. Its last readings were 13988 (08-01) →
14300 (08-03) → 13393 (08-04) → **14673 (08-05)**, a series high; the pending pool was last seen at
~26× the cohort week's 563 confirmations. **The largest pipeline gauge is unreadable**, and that is
a genuine limitation on any claim that truncation pressure is easing.

`national_suspected_cases_in_isolation` **is** published through the cohort week:
814 (08-30), 830 (08-31), 869 (09-01), 770 (09-02), 738 (09-03), 817 (09-04), **851 (09-05)**.
Cohort-week mean **812.7**, against 794.4 (08-29) and 777.6 (08-22) — still rising in level, and the
series high of 896 (08-28) is only three weeks old. But the stock **relative to confirmations** has
turned:

| week ending | isolation-stock weekly mean | weekly confirmations | stock / confirmations |
|---|---|---|---|
| 2026-08-08 | 540.6 | 546 | 0.990 |
| 2026-08-15 | 697.1 | 651 | 1.071 |
| 2026-08-22 | 777.6 | 569 | 1.367 |
| 2026-08-29 | 794.4 | 527 | 1.507 |
| **2026-09-05** | **812.7** | **563** | **1.444** |

So the ratio's three-week climb has stopped (1.507 → 1.444), because confirmations rose faster than
the stock. Read conservatively: this removes last run's *anti*-shortening signal on the case side
without becoming a *pro*-shortening one — a stock still 45% above the weekly confirmation count is
still a large pending pool.

### 3.5 Death-attribution signals — the drift has run to zero

* **Apparent cumulative CFR drift decelerated to zero and turned slightly negative**:
  0.4565 (08-08) → 0.4702 (08-15) = **+0.00196/day**; → 0.4791 (08-22) = **+0.00128/day**;
  → 0.4819 (08-29) = **+0.00039/day**; → **0.4808 (09-05) = −0.00016/day** — the **first negative
  reading in the series**. Retrospective attribution of deaths onto older case cohorts has
  decelerated to a halt.
* **The weekly death:case ratio fell again**, 0.5104 → **0.4689**, its lowest since the week ending
  08-01 (0.4599); the **4-week pooled** ratio fell **0.5469 → 0.5260**, reversing last week's
  window-composition rise.
* **Resolved-outcome CFR fell for a sixth week**: 0.7030 (08-08) → 0.6909 → 0.6877 → 0.6806 →
  **0.6722** (09-05), with +182 recoveries against +264 deaths. **1881 of 6604** confirmed cases
  were still unresolved on 09-05 (28.5%).
* **The counter-signals** (§3.2 ii, §3.3): the cohort week's death CV nearly doubled to 0.278, and
  part of the d:c fall is a **case-side numerator effect** — cases +6.8% while deaths −1.9% — rather
  than new information about death-report delay.

Net: the death `w_slow` is cut **0.41 → 0.395** and its prior sd **widened 0.100 → 0.105**; μ₁ and
μ₂ held (5.0 / 20.5). Implied mean delay 11.36 → **11.12 d** at central parameters (Monte-Carlo
median **11.1 d**). Deaths still carry a **bigger head and a fatter tail** than cases (q₀ 0.132 vs
0.101; q₃₊ 0.247 vs 0.164) — retrospective attribution has slowed to near zero, not reversed.

### 3.6 Cadence, and re-issues

* Sitrep numbering: **N°15 = 2026-05-29 → N°114 = 2026-09-05, 99 report numbers across 99 days =
  exactly 1.000 sitreps/day.** The only sitrep number the metadata records inside the cohort week is
  **N°114 = 2026-09-05**, which is the horizon-0 report *and* the anchor.
* Publication lag L (data cut before the nominal report date) kept at **U(0.5, 2.0) d**. Day 0 =
  Sun 2026-08-30 ⇒ cuts ≈ **4.75, 11.75, 18.75, 25.75, 32.75**.
* `outdated_INSP_reports.csv` is **unchanged for a sixth week** ⇒ no sitrep was re-issued in revised
  form. Every revision seen this week is in the *aggregator's parse*, not in INSP's publications.

### 3.7 The revision triangle — seven vintages, and what it does and does not tell us

The repository's git history holds **seven weekly vintages** of
`data/processed/DRC_numerical_data_daily.csv`. Rows = report date, columns = as-of vintage: this is
a **revision** triangle, and `scripts/late_reporting_triangle_2026-09-08.py` runs the chain-ladder
development on it in the sense of Johnson et al. (2026, §1.2).

| as-of vintage | rows | last report date |
|---|---|---|
| 2026-07-28 | 67 | 2026-07-25 |
| 2026-08-04 | 73 | 2026-08-02 |
| 2026-08-11 | 78 | 2026-08-08 |
| 2026-08-18 | 85 | 2026-08-15 |
| 2026-08-25 | 92 | 2026-08-22 |
| 2026-09-01 | 100 | 2026-08-30 |
| **2026-09-08** | **107** | **2026-09-05** |

**(a) Restatements.** 17 cells non-empty in one vintage and different in the next, **16 of them at
the 2026-09-01 → 2026-09-08 step** — the upstream column-assignment fix described in §1.1. The
substantive ones: 08-06 cases 5 → **4120** and deaths 53 → **1887**; 08-08 cases 4209 → **4294** and
deaths 1916 → **1960**; 08-12/13/14 deaths 634/749/777 → **2184/2214/2272**; 08-21 cases 2606 →
**5458**; 08-23 cases 2680 → **5584**; 08-27 cases 2824 → **5863**; 08-29 cases 2911 → **6041**;
08-30 cases 39 → **6100**; 08-25 deaths 2755 → **2744**. Almost all of them are exactly the repairs
earlier runs performed by hand; the upstream feed has now done them. Note that **every** restatement
is an *assignment* correction (a number moving to the metric it belongs to), never a change to a
value that was already in the right column.

**(b) Back-fills.** At the 09-01 → 09-08 step, 6 new leading-edge rows (08-31 … 09-05) plus **9
back-fills of already-existing report dates** (08-07 cases and deaths; 08-16, 08-18, 08-21, 08-23,
08-27, 08-29, 08-30 deaths). Previous steps back-filled 0 or 1 cell. So the feed **does** fill
previously empty leading-edge cells, typically within one week.

**(c) Chain-ladder development of the weekly report-date total.** This is the decisive result:

* the **one-step** development factor (a week's total as first seen at its close, versus one vintage
  later) is **exactly 1.0000 for every closed week, both metrics** — 8 weeks for cases, 9 for
  deaths;
* the **first-vintage → latest** factor is likewise 1.0000 everywhere except one adjacent pair:
  week ending 08-08 **461 → 546 (+18.4%)** together with week ending 08-15 **736 → 651 (−11.5%)**
  for cases, and 259 → 303 (+17.0%) together with 409 → 365 (−10.8%) for deaths;
* and that pair is **exactly conserved**: 461 + 736 = **1197** = 546 + 651, and
  259 + 409 = **668** = 303 + 365. It is a **zero-sum reallocation across a week boundary** caused
  by the single 08-08 cell moving, and adds **no mass at all**.

**What this establishes, and what it does not.** It establishes the structural assumption every run
in this series has made: **in this feed, a closed week's report-date total does not grow
retrospectively.** That is a property of a *cumulative* counter — a late report enters as an
increment on the date it is added, not as an upward revision of an earlier date — and it is now
measured across six vintage steps rather than assumed. It therefore also establishes the negative:
the report-date series carries **no direct information about occurrence-date completeness**. The
triangle needed to *estimate* the delay PMF, indexed by reference (onset/death) time, is still
absent, so the PMF below remains **constrained** by literature shape + §3 arithmetic + §5 checks,
never estimated. This is the honest resolution of §10.1, not an escape from it.

**(d) Leading-edge cell completeness by vintage** — how complete each vintage's own final week was:

| as-of | its final closed week | case cells then → now | death cells then → now |
|---|---|---|---|
| 2026-08-11 | 2026-08-08 | 5/7 → 6/7 | 5/7 → 6/7 |
| 2026-08-18 | 2026-08-15 | 7/7 → 7/7 | 7/7 → 7/7 |
| 2026-08-25 | 2026-08-22 | 7/7 → 7/7 | **3/7** → 7/7 |
| 2026-09-01 | 2026-08-29 | 7/7 raw, but **3 mis-assigned** → 7/7 | **4/7** → 7/7 |
| **2026-09-08** | **2026-09-05** | **7/7 → 7/7** | **7/7 → 7/7** |

This run is in the strongest measurement position of any in the series.

### 3.8 Uganda — a sixth frozen scrape, and not one field moved

Published figures unmoved: cumulative 20 cases / 2 deaths, 18 recoveries, 0 admissions, 0 active
contacts, 831 contacts listed / 821 through 21-day follow-up, 604 alerts / 594 verified, 3525
persons tested; dashboard as-of 2026-07-28 for a **sixth** consecutive scrape,
`dashboard_updated_relative` now **"Updated 42 days ago"** (was 35), case series still 66 rows
ending 2026-07-28.

The one positive signal ever seen in that feed — the retrospective revision of the already-published
2026-07-28 snapshot's `total_persons_tested` from 2482 to 3525, a month ago — has now failed to
repeat twice. `s` is cut **0.42 → 0.40**, and again only slightly, because the countervailing
argument has if anything strengthened: the **42-day countdown from the last case completed
2026-08-02**, so a frozen page is now at least as consistent with an outbreak-response dashboard
being *wound down* as with a surveillance failure — and a wind-down says little about how fast the
channel would restart for the genuinely resurgent case these rows are conditional on.

---

## 4. The delay PMF

Structure (per country × metric), over events that are **ever** reported:

> delay ~ (1 − w_slow) · Gamma(mean μ₁, CV c₁) + w_slow · Gamma(mean μ₂, CV c₂)

plus **w_never** = fraction of TRUE events *never* captured, and a report-availability grid (§4.1).
Onset days within the week are weighted by the within-week growth r. Every parameter is drawn —
400,000 Monte-Carlo draws, seed 20260908 — so intervals reflect genuine delay uncertainty, not
Poisson noise.

| | DRC cases | DRC deaths | Uganda cases | Uganda deaths |
|---|---|---|---|---|
| μ₁ (median, 90%) | 7.2 d (**5.6–9.6**) | 5.0 d (3.0–7.5) | 5.0 d (3.5–8.0) | 6.0 d (4.0–9.0) |
| c₁ | 0.65 | 0.70 | 0.60 | 0.60 |
| μ₂ (median, 90%) | 24.0 d (15.0–36.0) | 20.5 d (13.0–31.5) | 16 d (10–26) | 18 d (11–28) |
| c₂ | 0.50 | 0.55 | 0.60 | 0.60 |
| w_slow (mean, sd) | **0.155 (0.070)** | **0.395 (0.105)** | 0.10 (0.05) | 0.32 (0.10) |
| w_never (mean, sd) — *imported, §1.1* | 0.403 (0.110) | 0.239 (0.088) | 0.101 (0.084) | 0.079 (0.088) |
| report availability | daily, lag U(0.5, 2.0) d | daily, lag U(0.5, 2.0) d | stalled renewal, §4.1 | stalled renewal, §4.1 |
| within-week growth r | **0.980 (0.86–1.12)** | **0.980 (0.86–1.12)** | 0.980 (0.85–1.15) | 0.980 (0.85–1.15) |
| **implied mean delay** | **9.8 d (90% 7.3–13.6)** | **11.1 d (90% 7.4–17.2)** | 6.2 d (4.2–8.9) | 9.9 d (6.8–14.7) |

**Where the numbers come from.**

* **DRC cases: w_slow 0.170 → 0.155 (sd 0.075 → 0.070), μ₁ and μ₂ held (7.2 / 24.0), μ₁'s 90% band
  tightened 5.3–10.2 → 5.6–9.6.** Implied mean 10.06 → **9.80 d**. The reasons, in order of weight:
  1. **The measurement that carried last run's whole lumpy-backfill estimate has been withdrawn**
     (§3.3). With the 08-08 boundary corrected, neither 08-09 nor 08-11 fires the dump detector; the
     four-week visible batch excess falls from 5.0% to **0.0%** and the last surviving dump is
     **45 days** before the week end. Less measured lumpiness ⇒ less weight on component 2.
  2. **The smoothness statistic is measurable again and it is stable**: three consecutive fully
     observed weeks at CV 0.171 / 0.164 / **0.169** (§3.2 i). Last run it could not be computed.
  3. **The detector and the diagnostic now have full power inside the cohort week** (7/7 genuine
     days), so "no batch, tight dispersion" is a real negative result, which is why μ₁'s prior is
     *tightened* rather than merely re-centred.
  4. **Brakes, and why the cut is small.** The isolation stock is still rising in level
     (777.6 → 794.4 → **812.7**; series high 896 on 08-28) and still 44% above weekly
     confirmations, and `..._under_investigation` has been dead for 34 days, so the biggest pipeline
     gauge is unreadable (§3.4). Smoothness bounds the reporting *variance*, not the mean delay.
     And **9.80 d already sits 1.2–2.1 d below** the three mature-response DRC EVD benchmarks
     (11.0 / 11.6 / 11.9 d); the justification for sitting below them — those come from **weekly**
     WHO sitreps while INSP publishes **daily** at 1.000 sitreps/day — supports a gap of that size
     and not much more.
* **DRC deaths: w_slow 0.41 → 0.395, sd 0.100 → 0.105 (μ₁, μ₂ held).** Implied mean 11.36 →
  **11.12 d**. Driven by the apparent-CFR drift running to zero and turning negative
  (+0.00196 → +0.00128 → +0.00039 → **−0.00016**/day), the weekly d:c ratio (0.5104 → 0.4689), the
  4-week pooled d:c reversing down (0.5469 → 0.5260), a sixth consecutive fall in the
  resolved-outcome CFR (0.6806 → 0.6722) and no death batch in 45 days. The **brakes** — and the
  reason the prior is *widened* while the mean is cut: the cohort week's death CV nearly doubled to
  **0.278**; part of the d:c fall is a case-side numerator effect; a death batch is overdue against
  the historical spacing; and Beesley et al. (2022) counsel against extrapolating a multi-week drift
  in an indirectly identified parameter. Deaths retain both a bigger head and a fatter tail than
  cases, and their implied mean delay still **exceeds** the case delay, by **1.3 d** (was 1.2 d) —
  the metric-specific difference in backfill is measured, not assumed.
* **r = 0.980 (0.86–1.12)** — up from 0.955, with a wider band, because the readings **split by
  metric** this week rather than merely spreading:

  | reading | value |
  |---|---|
  | naive per-day report-flow ratio, cases / deaths | **1.068 / 0.981** |
  | 7 / 9 / 12-week full-series convolution fits, cases | 1.148 / 0.829 / 0.819 |
  | same, deaths | 1.079 / 0.767 / 0.731 |
  | 7 / 9 / 12-week **de-dumped** convolution fits, cases | 0.933 / 0.874 / 0.887 |
  | same, deaths | 0.771 / 0.781 / 0.809 |
  | fast-component-only, de-dumped (7 / 9 wk), cases / deaths | 0.939, 0.886 / 0.823, 0.829 |
  | NNLS Tikhonov deconvolution, cases / deaths | **1.03–1.05 / 1.00–1.05**, invariant across λ ∈ [0.001, 0.15] |
  | log-linear regression on daily per-day increments, cases (21 / 28 / 35 d) | 1.010 / 0.966 / 0.995 |
  | same, deaths | 0.906 / 0.892 / 0.939 |
  | **CFR triangulation, current week** | **1.060** (residual 0.13%) |
  | **CFR triangulation, previous week** | **1.000** (0.19%) |
  | **CFR triangulation, 4-week pooled** | **0.980** (0.22%) |
  | CFR triangulation, 8-week pooled de-dumped | 0.985 (0.29%) |

  The strict minimax over the current-week and 4-week-pooled variants is **r = 1.016** (worst
  residual 5.68%). **0.980 is published instead**, for three stated reasons: it is the *exact*
  optimum of the 4-week pooled variant; it sits inside the stable cluster formed with the 8-week
  pooled (0.985) and the previous week (1.000) and with the case regressions (0.966–1.010); and the
  single-week optimum of 1.060 rests on one week's d:c ratio (0.4689) that is 11% below the 4-week
  pool and is substantially a case-side numerator effect (§3.5). §5e shows the published fractions
  move by ~0.003 across r ∈ [0.90, 1.05], so this is a far softer judgement for the CSV than for the
  implied counts.
* **w_never is imported, not fitted** — medians verbatim from the **same-date**
  `forecasts/underreporting/2026-09-08_full.csv` (DRC anchor 2026-09-05, identical to this run's),
  Beta sd = (hi90 − lo90)/3.29 with **no staleness inflation**, so the §8 bridge is exact up to
  Beta-draw skew.

### 4.1 Report availability grids

Day 0 = Sun 2026-08-30.

* **DRC** — a sitrep every calendar day (§3.6). The report at the end of week +k has data cut
  **6 + 7k − L**, L ~ U(0.5, 2.0) d. Cuts ≈ 4.75, 11.75, 18.75, 25.75, 32.75. The horizon-0 report
  is N°114 dated 2026-09-05 = day 6.
* **Uganda — stalled renewal, truncation tightened again.** A renewal process of refreshes from the
  last observed one (2026-07-28 = **day −33** on this week's clock), gap G ~ Gamma(mean μ_G,
  CV 0.5). The observed stall has extended 14 → 21 → 28 → 35 → **42 days**, so the first gap is
  conditioned on **G₁ > 42 d** (was 35) and the quiescent gap prior lengthened to
  μ_G ~ lognormal(**median 25 d**, 90% **15–42 d**) (was 22 d, 13–37 d) so that the prior is not in
  tension with its own truncation. A **responsiveness** s ~ Beta(mean **0.40**, sd 0.28) — cut from
  0.42, §3.8 — interpolates each cut between that stalled grid (s = 0) and a fully current week-end
  report (s = 1), `cut_k = (1 − s)(last_refresh_≤k − U(0.25,1.5)) + s(6 + 7k − U(1,3))`. The
  resulting **median first refresh falls at day 15.6**, comfortably inside week +2 (which spans days
  14–20) rather than on the +1/+2 boundary as last run.

### 4.2 Resulting weekly PMF

q_j = P(an occurrence-week event is *first* reported in report-week j), at central parameters
(r = 0.980, before the w_never factor):

| j (weeks after occurrence week) | 0 | +1 | +2 | +3 | +4 | +5 |
|---|---|---|---|---|---|---|
| DRC **cases** q_j | 0.101 | 0.484 | 0.249 | 0.084 | 0.039 | 0.021 |
| DRC **deaths** q_j | 0.132 | 0.428 | 0.190 | 0.108 | 0.068 | 0.038 |

(2026-09-01 for comparison: cases 0.100 / 0.477 / 0.248 / 0.087 / 0.042 / 0.023; deaths 0.130 /
0.420 / 0.192 / 0.111 / 0.070 / 0.040. Case tail q₃₊ 0.174 → **0.164**; death tail 0.255 →
**0.247**.)

**Mapping to the reported quantities.** With C_k = median cumulative fraction of the week's
**true** events reported by the end of week +k (already including the (1 − w_never) factor):

* `unreported_this_week` (horizon 0) = 1 − C₀
* `late_report_fraction` (+k) = C_k − C_{k−1}
* `still_unreported_fraction` (+k) = 1 − C_k

Reading all three off the *same* median cumulative curve makes both coherence identities exact at
3 dp and forces `still_unreported` to be non-increasing. Monte-Carlo C_k medians:

| | C₀ | C₁ | C₂ | C₃ | C₄ |
|---|---|---|---|---|---|
| DRC cases | 0.059 | 0.346 | 0.496 | 0.548 | 0.571 |
| DRC deaths | 0.101 | 0.423 | 0.571 | 0.653 | 0.702 |
| Uganda cases | **0.006 †** | **0.008 ‡** | 0.727 | 0.835 | 0.876 |
| Uganda deaths | **0.006 †** | **0.008 ‡** | 0.577 | 0.739 | 0.824 |

(DRC cases C₀ = 0.059 reproduces the central-parameter q₀ × (1 − w_never) = 0.101 × 0.597 = 0.0603;
DRC deaths 0.132 × 0.761 = 0.1004.)

**† The Uganda C₀ floor.** Uganda's Monte-Carlo median C₀ is exactly **0.000** — no dashboard
refresh occurred inside the cohort week, and the median draw has none — which would place
`unreported_this_week` at the 1.000 extreme. C₀ is floored at **0.006** and every downstream median
is read off the *floored* curve, so the coherence identities stay exact while the published median
is 0.994 rather than 1.000. The identical 0.994 for Uganda cases and deaths is this floor, not a
coincidence. Its published interval (0.994–0.995) is **deliberately near-degenerate**: the
underlying fact — that the last Uganda publication is stamped 33 days before the cohort week even
starts — is directly observed, not modelled.

**‡ The minimum-step rule.** Uganda's median first refresh falls at ≈ **day 15.6**, past the end of
week +1 (day 13), so the raw median `late_report_fraction` at +1 would be exactly **0.000** — a
boundary artefact of reading medians off a step-like curve, and a 0.00 extreme. C_k is therefore
required to rise by at least **0.002** per step, which keeps every `late_report_fraction` strictly
positive and leaves both coherence identities exact. For DRC every step is an order of magnitude
larger, so the rule is inert there. Unlike last run the median refresh is now **comfortably inside**
week +2 rather than on its boundary, so the +1/+2 split is stable rather than knife-edge — but the
90% interval on `late_+1` (0.002–0.762 for cases) is the honest representation of the timing
uncertainty, and it is deliberately enormous.

Intervals are the Monte-Carlo marginal quantiles (5 / 25 / 75 / 95%), widened only where needed to
bracket the coherent median, and clipped into (0.002, 0.995) to avoid 0.00/1.00 extremes.

---

## 5. Calibration checks (`scripts/late_reporting_calibration_2026-09-08.py`)

**(a) Convolution fit — recovering the occurrence growth rate.** A log-quadratic weekly occurrence
curve N_w = exp(a + bw + cw²) convolved with the candidate PMF, Gauss-Newton least squares over a
moving window (Tariq/Yan/Bleichrodt/Chowell 2025; their DRC-Ebola window was m = 7), with the PMF's
internal r iterated to self-consistency:

| fit | 7 wk | 9 wk | 12 wk |
|---|---|---|---|
| cases, full series — terminal growth (residual on the last week) | 1.148 (−20) | 0.829 (+64) | 0.819 (+67) |
| cases, de-dumped | 0.933 (+20) | 0.874 (+35) | 0.887 (+29) |
| deaths, full series | 1.079 (−20) | 0.767 (+20) | 0.731 (+27) |
| deaths, de-dumped | 0.771 (+8) | 0.781 (+8) | 0.809 (+3) |
| cases, de-dumped, fast component only | 0.939 (+20) | 0.886 (+35) | — |
| deaths, de-dumped, fast component only | 0.823 (+9) | 0.829 (+8) | — |

Residuals are small (−20 to +67 against weekly flows of 264–563, i.e. within ±12%, and within ±3%
on the de-dumped death fits). The **7-week full-series** fits read above 1 because the 07-22 dump
week has just left the window's interior; the de-dumped versions read 0.87–0.93 (cases) and
0.77–0.81 (deaths) — the case/death split again.

**(b) Regularised deconvolution.** Non-negative least squares on a second-difference
Tikhonov-augmented system gives terminal weekly occurrence growth **1.03–1.05 for cases** and
**1.00–1.05 for deaths**, essentially invariant across λ ∈ {0.001 … 0.15} (N_last 685–725 cases,
323–391 deaths); the de-dumped variants agree (1.04–1.05 / 1.02–1.05). As in previous runs the
λ-invariance is read as the penalty pinning the terminal slope to the trend rather than as
independent information — which is why the deconvolution's ~1.05 does not outvote the pooled CFR
triangulation.

**(c) Log-linear regression on daily per-day increments.** Cases 1.010 (21 d) / 0.966 (28 d) /
0.995 (35 d); deaths 0.906 / 0.892 / 0.939. Cases read essentially flat on every window; deaths read
0.89–0.94 on every window. This is the cleanest statement of the split: **the case occurrence curve
looks flat, the death curve looks like it is falling ~7–10% a week.**

**(d) CFR consistency pins the death PMF against the case PMF.** In steady state with weekly growth
r, the reported death:case ratio is CFR_asc · r^(−τ) · M_d/M_c, where M = Σ_j q_j r^(−j) and
τ = 9/7 weeks (WHO ERT 2014). CFR_asc is anchored in-repo three ways: **p_obs = 0.511
[90% 0.424–0.597]**; **p_bench · ρ_d/ρ_c = 0.400 × 0.761/0.597 = 0.510**; and the resolved-outcome
CFR **0.6722**, an *upper bound only* (recoveries backfill more slowly than deaths — on 09-05,
**1881 of 6604** confirmed cases were still unresolved).

Solving N_true(deaths)/N_true(cases) = p_bench · r^(−τ) for r on each flow variant:

| variant | reported d:c | best r | residual gap |
|---|---|---|---|
| current week (563 c / 264 d) | 0.4689 | **1.060** | 0.13% |
| current week, de-dumped (no dump this week) | 0.4689 | **1.060** | 0.13% |
| previous week (527 c / 269 d) | 0.5104 | **1.000** | 0.19% |
| 4-week pooled, 08-15…09-05 | 0.5260 | **0.980** | 0.22% |
| 8-week pooled, de-dumped | 0.5194 | 0.985 | 0.29% |

At r = 1 exactly the check collapses to the **PMF-independent** identity
(reported d/c) · (ρ_c/ρ_d) / p_bench − 1, which reads **−8.0%** (current week), **+0.1%** (previous
week), **+3.2%** (4-week pooled) and **+1.9%** (8-week pooled de-dumped). The minimax r over the two
main variants is **1.016** (worst residual 5.68%); **0.980 is published** (§4). Unlike the previous
two runs there is **no case-completion bracket** to widen this check — both boundaries are observed
— so the residual spread here is genuine week-to-week noise in the death:case ratio, not a
measurement artefact.

**(e) Sensitivity of the published fractions to r:**

| r | C₀ cases | C₁ cases | C₀ deaths | C₁ deaths | M_c | M_d | N_true cases | N_true deaths |
|---|---|---|---|---|---|---|---|---|
| 0.90 | 0.062 | 0.351 | 0.103 | 0.428 | 1.196 | 1.223 | 789 | 284 |
| 0.95 | 0.061 | 0.350 | 0.101 | 0.427 | 1.087 | 1.098 | 867 | 316 |
| **0.980** | **0.060** | **0.349** | **0.100** | **0.426** | 1.032 | 1.035 | **914** | **335** |
| 1.00 | 0.060 | 0.349 | 0.100 | 0.426 | 0.998 | 0.997 | 945 | 348 |
| 1.05 | 0.059 | 0.348 | 0.099 | 0.425 | 0.923 | 0.915 | 1022 | 379 |

C₀ moves by **0.003** across r ∈ [0.90, 1.05] while N_true moves by ~30%. **The published fractions
are robust to r; the implied counts of §7 are not.**

**(f) Own-week share of the current report.** At r = 0.980 the steady-state share of a report week's
total belonging to its *own* occurrence week is q₀/M = **0.097** for cases and **0.128** for deaths.
So of the 563 cases reported in the week ending 2026-09-05, only ~**55** are current-cohort and
~**508** are late reports of earlier weeks; of the 264 deaths, ~**34** are current-cohort. This is
`unreported_this_week ≈ 0.94` seen from the other side, and it is why a *rising* report-date series
this week is only weak evidence that the current cohort is large.

---

## 6. Uganda specifics — six weeks frozen

Uganda's *epidemiological* delay is short: a case would arise among traced contacts (831 listed, 821
through 21-day follow-up, 3525 persons tested, 594/604 alerts verified), so onset→confirmation is
~5 d. The binding constraint is the **publication cut-off**, and it has got worse again.

1. **`unreported_this_week` → ~1.** The last Uganda publication is as-of 2026-07-28, **thirty-three
   days before the cohort week even starts**. No report was published inside the week ending
   2026-09-05, so *by construction* none of that week's occurrences could appear in it. The
   published **0.994** is the floor of §4.2, and its 0.994–0.995 interval is intentionally tight
   because the underlying fact is observed rather than modelled — this is the one place in the file
   where a near-degenerate interval is the honest answer.
2. **The +1/+2 split is now stable rather than knife-edge.** With the last refresh at day −33 and
   G₁ truncated at 42 d, the median first refresh sits at **day 15.6**, comfortably inside week +2
   (days 14–20) rather than on the day-13 boundary as last run. So `late_+1` remains at the 0.002
   minimum step and `late_+2` carries **0.719** (cases) / **0.569** (deaths). Read this as "the
   first refresh is, at the median, likely to land in week +2", not as a change in evidence: the 90%
   interval on `late_+1` still spans 0.002–0.762 (cases) and that width is the honest
   representation.
3. `still_unreported_+4` edges up 0.118 → **0.124** (cases) and 0.165 → **0.176** (deaths), because
   the stall lengthened while the imported permanent tail did not change.

**Caveat on the cohort.** Last case 2026-06-21 — **79 days** ago; four complete zero epi weeks
observed and five more with no data; 0 active contacts; 0 admissions; 18/20 recovered; the **42-day
countdown completed 2026-08-02**, four weeks before this cohort week began. The true Uganda cohort
for this week is almost certainly **zero**, so these rows are a conditional profile with implied
late counts ≈ 0.

---

## 7. Results and implied counts

| country | metric | unreported_this_week (median) | 50% | 90% | late +1 / +2 / +3 / +4 | still +1 / +2 / +3 / +4 |
|---|---|---|---|---|---|---|
| DRC | cases | **0.941** | 0.919–0.958 | 0.883–0.976 | 0.287 / 0.150 / 0.052 / 0.023 | 0.654 / 0.504 / 0.452 / **0.429** |
| DRC | deaths | **0.899** | 0.866–0.927 | 0.809–0.959 | 0.322 / 0.148 / 0.082 / 0.049 | 0.577 / 0.429 / 0.347 / **0.298** |
| Uganda | cases | **0.994** | 0.994–0.995 | 0.994–0.995 | 0.002 / 0.719 / 0.108 / 0.041 | 0.992 / 0.273 / 0.165 / **0.124** |
| Uganda | deaths | **0.994** | 0.994–0.995 | 0.994–0.995 | 0.002 / 0.569 / 0.162 / 0.085 | 0.992 / 0.423 / 0.261 / **0.176** |

The **recoverable** share of the missing mass — Σ late(+1..+4) — is **0.512** (DRC cases),
**0.601** (DRC deaths), **0.870** (Uganda cases) and **0.818** (Uganda deaths) of the week's true
cohort. For DRC cases slightly over half of what is missing today comes back within four weeks; for
DRC deaths ~67% does; for Uganda the recoverable share dominates because its residual is almost
entirely the (small) permanent tail plus publication risk.

Coherence holds exactly for all four: Σ late(+1..+4) + still(+4) = unreported_this_week, and
still(+k) = unreported − Σ_{j≤k} late(+j), with still non-increasing
(`scripts/late_reporting_selfcheck_2026-09-08.py`: all 36 rows pass).

### Implied counts (context only — the CSV carries fractions)

Cohort-week report-date flow: **563 cases** and **264 deaths**, both read straight off the daily
file with **both boundaries and all seven interior days observed** — no repair, no completion, no
bracket. No batch dump was detected inside the cohort week (nor in the 45 days before it) for either
metric, so there is no de-dumped variant. Dividing by M (r = 0.980: M_c = 1.032, M_d = 1.035) and by
(1 − w_never):

* **DRC cases:** N_true(week ending 2026-09-05) ≈ **908** (563 / 1.032 / 0.601). Of these only
  ~**54** were in the 2026-09-05 sitrep N°114; ~**261** arrive by 09-12, ~**136** by 09-19, ~**47**
  by 09-26, ~**21** by 10-03; ~**390** still missing at +4, of which ~**363** permanently. So
  roughly **465 late case reports attributable to this one week alone** will surface in the INSP
  sitreps for the weeks ending 09-12 → 10-03, on top of those weeks' own on-time flow. Across
  r ∈ [0.90, 1.05] this cohort spans **789–1022**, so treat the level as soft.
* **DRC deaths:** N_true ≈ **332** (264 / 1.035 / 0.769). ~**34** on time; late
  ~**107 / 49 / 27 / 16** = about **199 late death reports** over the four weeks; ~**99** still
  missing at +4, ~**77** permanently.
  Cross-check on the true cohort: 332/908 = **0.366** against 0.400 · 0.980^(−9/7) = **0.410** — a
  10.8% gap, which is the §5d current-week residual seen at the published r rather than at the
  current-week optimum of 1.060; at the 4-week-pooled flows the same check closes to within 0.2%.
  (The resolved-outcome 0.672 of §3.5 is the CFR among **ascertained** cases and must not be applied
  to the true cohort.)
* **Week-on-week level.** Under *this* single spec the previous week's cohort re-reads as
  527/1.032/0.601 ≈ **850** cases and 269/1.035/0.769 ≈ **338** deaths, so the crude cohort ratio is
  **1.07** (cases) / **0.98** (deaths). The de-dumped fitted occurrence curves say 0.87–0.93 (cases)
  and 0.77–0.81 (deaths), the deconvolution 1.00–1.05, and the pooled CFR triangulation 0.980–0.985.
  Treat all count arithmetic here as far softer than the CSV, and read it alongside the
  count-forecast and turning-point outputs.
* **Uganda:** cohort ≈ 0 for both metrics; implied late counts ≈ 0.

**How fast each backfills.** Against the *recoverable* mass, **DRC cases recover 85% of it within
two weeks** (0.287 + 0.150 = 0.437 of 0.512) — a fast 1–2-week lab catch-up riding on a thin
3–4-week retrospective tail, consistent with Tang et al.'s finding that revision dynamics are
sharpest "particularly in early reporting stages" — but 0.429 of the cohort is still missing at +4,
most of it permanently. **DRC deaths recover 78% by +2** (0.470 of 0.601) and carry visibly more
mass at +3/+4 (0.082 / 0.049 vs 0.052 / 0.023 for cases), yet leave a *smaller* residual (0.298),
because fewer deaths than cases are permanently lost. Uganda's median profile puts nearly all of its
recoverable mass in a single week (+2), because that is when the stalled dashboard is most likely to
refresh; its horizon-0 is the highest of the four and its late-report intervals by far the widest.

---

## 8. Recoverable delay vs permanent undercount — keep these separate

Everything above is **recoverable backfill**: cases and deaths that *will* be reported, just not
yet. It is a different quantity from the **permanent undercount** (events never captured at all),
which is estimated separately.

The bridge is `still_unreported_fraction` at **+4**, and it decomposes cleanly (permanent column =
the realised Monte-Carlo median of the imported w_never):

| | still_unreported_+4 | = permanent (imported) | + pipeline beyond +4 |
|---|---|---|---|
| DRC cases | **0.429** | 0.399 | 0.030 |
| DRC deaths | **0.298** | 0.231 | 0.067 |
| Uganda cases | **0.124** | 0.079 | 0.045 |
| Uganda deaths | **0.176** | 0.048 | 0.128 |

The permanent column is **not estimated here** — it is the dedicated undercount estimator's in-repo
output (§1.1, `forecasts/underreporting/2026-09-08_full.csv`, DRC anchor 2026-09-05, identical to
this run's anchor), imported so the two forecasts join up. In every case
`still_unreported_+4 > permanent`, as it must be: the residual at four weeks is the permanent loss
*plus* whatever is still in the pipeline. The pipeline-beyond-+4 term is essentially unchanged for
both DRC metrics (cases 0.033 → **0.030**, deaths 0.069 → **0.067**).

Two consequences for whoever combines these outputs:

1. **Do not add the two files' numbers together.** `still_unreported_+4` already *contains* the
   permanent undercount; the marginal information this file adds over the undercount estimator is
   the 0.512 / 0.601 recoverable share and its weekly shape.
2. **The permanent input is same-date and same-anchor this run**, so no staleness inflation was
   applied and the bridge is exact up to Beta-draw skew.

---

## 9. Material revisions vs the 2026-09-01 run

| quantity | 2026-09-01 | 2026-09-08 | driver |
|---|---|---|---|
| current_week_ending | 2026-08-29 | **2026-09-05** | grid advanced one week |
| anchor (DRC / Uganda) | 08-30 / 07-28 | **09-05 / 07-28** | 7 new DRC sitrep-days; **no** new Uganda snapshot. Anchor now coincides with the horizon-0 report (N°114) |
| **data repairs** | drop 08-06; re-identify columns on 08-12…08-14, 08-18, 08-21, 08-22, 08-23, 08-27, 08-29, 08-30 | **none — zero monotonicity and zero ordering violations across all 107 rows** | the upstream feed restated 16 cells at this vintage step (§3.7a), performing by itself the repairs earlier runs did by hand |
| cohort-week observability | 2/7 genuine case days, closing case boundary bracketed [431, 586] | **7/7 genuine days for BOTH metrics, both boundaries observed** | leading-edge scrape quality |
| **previous week's case total** | 508.5 (interpolated, bracket 431–586) | **527** (both boundaries observed) | the 08-29 case value arrived; the published point estimate was 3.6% low and inside its own bracket |
| week ending 08-08 / 08-15 totals | 461 / 736 cases, 259 / 409 deaths | **546 / 651** cases, **303 / 365** deaths | the 08-08 cell restated 4209 → 4294 (deaths 1916 → 1960); the pair is **exactly conserved** (1197 cases, 668 deaths) — a boundary reallocation, not new mass |
| **measured lumpy backfill (4 wk)** | cases 5.0%, deaths 8.3%, carried entirely by 2026-08-09 | **cases 0.0%, deaths 0.0%; last dump 2026-07-22, 45 d before the week end** | the 08-09/08-11 dumps were artefacts of the mis-assigned 08-08 cell and **no longer exist** |
| within-week growth r | 0.955 (0.84–1.10) | **0.980 (0.86–1.12)** | case flow turned up (ratio 1.068) while deaths fell (0.981); pooled CFR optima 0.980 / 0.985, previous week 1.000, current week 1.060; minimax 1.016; band widened for the metric split |
| DRC cases w_slow / μ₁ / μ₂ | 0.170 / 7.2 / 24.0 (w₂ sd 0.075) | **0.155 / 7.2 / 24.0** (w₂ sd **0.070**, μ₁ 90% band **5.6–9.6**) | the withdrawal of the August dumps; three consecutive fully observed weeks at CV 0.171 / 0.164 / 0.169; full detector power inside the cohort week. Brakes: isolation stock still rising in level (812.7) and `under_investigation` dead 34 d; 9.80 d is already 1.2–2.1 d under the DRC EVD benchmarks |
| DRC deaths w_slow / sd | 0.41 / 0.100 | **0.395 / 0.105** | apparent-CFR drift +0.00039 → **−0.00016**/day (first negative); weekly d:c 0.510 → 0.469; 4-week pooled d:c 0.547 → 0.526; resolved CFR 0.681 → 0.672. Brakes (hence the **widened** sd): death CV 0.160 → **0.278**; the d:c fall is partly a case-side numerator effect; a death batch is overdue |
| implied mean delay, cases / deaths | 10.1 / 11.3 d | **9.8 / 11.1 d** | both channels shortened this week; the death−case gap widened 1.2 → 1.3 d |
| Uganda cut-off model | G₁ > 35 d, gap median 22 d, last refresh day −26, s = 0.42 | **G₁ > 42 d, gap median 25 d, last refresh day −33, s = 0.40** | sixth frozen scrape, "Updated 42 days ago", not one field moved. Median first refresh moves from the +1/+2 boundary (day 14) to **day 15.6**, inside week +2 |
| w_never source | `underreporting/2026-09-01_full.csv` (same date, DRC anchor 08-28) | **`underreporting/2026-09-08_full.csv` (same date, DRC anchor 09-05 = this run's anchor)** | DRC cases 0.400 → **0.403**, deaths 0.246 → **0.239** |
| DRC cases unreported_this_week | 0.941 | **0.941** | shorter case delay pushes down, a marginally larger permanent tail pushes up; exact cancellation at 3 dp |
| DRC deaths unreported_this_week | 0.901 | **0.899** | shorter death delay and a smaller permanent tail both push down |
| Uganda cases / deaths unreported | 0.994 / 0.994 | **0.994 / 0.994** | still no report inside the cohort week (floor) |
| DRC cases / deaths still_+4 | 0.429 / 0.307 | **0.429 / 0.298** | flat on cases; deaths down on a smaller permanent tail |
| recoverable share, DRC cases / deaths | 0.512 / 0.594 | **0.512 / 0.601** | slightly more of the missing death mass is recoverable |
| Uganda still_+4, cases / deaths | 0.118 / 0.165 | **0.124 / 0.176** | seven more days of stall |
| new machinery | mechanical column adjudication; minimax r; MIN_STEP rule | **the git-vintage revision triangle and its chain-ladder development test (§3.7)**; a hard assertion that the series needs no repair | §1.1, §3.7 |
| Monte-Carlo draws / seed | 400k / 20260901 | 400k / **20260908** | — |
| new source | Beesley et al. 2022 | **Johnson KE, Tang ML, Tyszka E, et al. (2026)**, Wellcome Open Res 10:614 | the peer-reviewed reporting-triangle / chain-ladder reference that licenses §3.7 and delimits what it can conclude |

**The substantive change this week is a measurement, not a signal.** The medians moved by at most
0.002 on either DRC metric. What changed is that the cohort week is fully observed, the series needs
no repair, the smoothness statistic is computable and stable on the case side, the dump detector has
full power and fires nowhere in 45 days, and one of last run's key measurements (the August case
dump) turned out to be an artefact and has been withdrawn. That justifies **tightening** the case
priors while nudging the mean down, and **widening** the death prior while nudging its mean down —
and it is why the case-side 90% band narrows (0.878–0.978 → 0.883–0.976) even though the permanent
tail imported into it grew slightly.

---

## 10. Main uncertainties

1. **Still no reference-time reporting triangle.** §3.7 shows the repository *does* contain a
   triangle — but indexed by data **vintage**, not by onset/death date, and its chain-ladder
   development factors are exactly 1.000 because the underlying counter is cumulative. So it proves
   the structural assumption (published weekly totals never grow retrospectively) and simultaneously
   proves that the report-date series carries **no direct information about occurrence-date
   completeness**. The delay PMF therefore still cannot be *estimated*, only constrained
   (literature shape + §3 arithmetic + §5 checks). This remains the single largest source of
   uncertainty and is why the 90% interval on DRC cases spans 0.883–0.976.
2. **The two occurrence curves have separated.** Cases read flat (log-linear 0.966–1.010,
   deconvolution 1.03–1.05, report-flow ratio 1.068) while deaths read declining (0.892–0.939,
   convolution 0.77–0.81). A single r is published for both, so one of the two is mis-specified by
   perhaps 5–8% per week. §5e shows this moves C₀ by ~0.003 and the implied counts by ~30%, so the
   CSV is safe and §7's levels are not. If the separation persists a metric-specific r will be
   warranted, but one week of divergence in a noisy ratio is not enough to introduce it.
3. **The biggest pipeline gauge is unreadable.** `national_suspected_cases_under_investigation` has
   had no value since 2026-08-05 (34 days). The isolation stock is the only visible pending-pool
   measure, it is choppy (814 → 830 → 869 → 770 → 738 → 817 → 851 inside one week), and it is still
   44% above weekly confirmations. If the true pending pool is growing rather than plateauing, the
   case delay is longer than 9.8 d and horizon-0 is understated by ~0.003.
4. **The death channel is now the lumpier of the two.** Its CV nearly doubled to 0.278 on a fully
   observed week, no death batch has fired in 45 days against a historical spacing of roughly a
   fortnight, and the apparent-CFR drift turning negative could equally reflect improving case
   ascertainment (a rising denominator) as faster death reporting. That is why the death `w2` prior
   was widened at the same time as its mean was cut, and why the death 90% band (0.809–0.959)
   remains the widest of the two DRC metrics.
5. **The 08-08 restatement is a warning about the feed, not just a fix.** Six vintage steps produced
   17 restatements, 16 at the newest step. Every one of them is an *assignment* correction rather
   than a value correction, and the corrected series is monotone and correctly ordered — but a value
   that is wrong yet still monotone would not be caught by any check run here, and one such value
   silently created and then destroyed a "measured" 5.0% lumpy-backfill share across two runs.
   Treat any single week's dump statistics as provisional for at least one vintage.
6. **Uganda's rows are conditional, and the condition is almost certainly false.** The cohort is
   almost certainly zero (79 days since the last case; the 42-day countdown completed 2026-08-02).
   The responsiveness prior s = 0.40 (sd 0.28) is the least evidenced number in the file: six weeks
   of a frozen page is real evidence about a *quiescent* channel and almost none about a *reactive*
   one. The 90% interval on `late_+1` (0.002–0.762) is where that ignorance is carried.
7. **The permanent tail is imported, not estimated here.** It is same-date and same-anchor this run,
   so the §8 bridge is exact — but it also means ~0.40 of the DRC case cohort and ~0.24 of the death
   cohort in this file's `still_unreported_+4` is another model's output, with its own assumptions
   (chiefly p_bench = Beta(0.400, 0.065)). If p_bench is wrong, `unreported_this_week` moves roughly
   in proportion to (1 − w_never).
