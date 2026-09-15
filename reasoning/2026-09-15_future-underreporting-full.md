# Reporting-delay / backfill nowcast — 2026 Bundibugyo EVD outbreak (DRC, Uganda)

**forecast_date:** 2026-09-15
**current_week_ending:** 2026-09-12 (MMWR-style epi week, Sun 2026-09-06 → Sat 2026-09-12)
**anchor_date:** DRC 2026-09-12 · Uganda 2026-07-28
**Output CSV:** `forecasts/future_underreporting/2026-09-15_full.csv` (36 rows = 18 per country)
**Prior run:** `reasoning/2026-09-08_future-underreporting-full.md` /
`forecasts/future_underreporting/2026-09-08_full.csv` — used as a prior, revisions itemised in §9.

> **What this is.** A nowcast of *recoverable* reporting delay for the **most recent week's
> occurrence cohort**: of the cases (deaths) that truly occurred in the week ending
> **2026-09-12**, what fraction was **not** in that week's report, and how that missing mass
> arrives as **late reports** over the following four weeks. It is **not** a four-week count
> forecast, and it is **not** the permanent undercount — see §8.

**Headline.** A second consecutive fully observed cohort week, and the cleanest measurement
position the series has been in. The vintage step 2026-09-08 → 2026-09-15 is the **first in the
series with zero restatements *and* zero back-fills** (§3.7); the genuine single-day case CV fell
to **0.104**, the lowest ever recorded here, and the death CV fell back **0.278 → 0.121**, withdrawing
last run's principal brake on the death channel; the dump detector fires nowhere in **52 days**; and
the CFR triangulation's variant optima converged so tightly that the strict minimax `r` is
publishable for the first time (worst residual **0.71%**, against 5.68% last run). The medians move
by at most 0.002 on either DRC metric — the *evidence* tightened, the answer did not.

---

## 1. Sources

### 1.1 Outbreak data — repository only (no current-outbreak figures taken from the web)

| File | Content used | Provenance |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC daily cumulative confirmed cases / confirmed deaths / recovered / suspected / suspected-in-isolation / suspected-under-investigation, 2026-05-14 → **2026-09-12** (**114 rows**, 7 more than last run). Cohort-week boundary values, both **observed**: cases **6604 (09-05) → 7200 (09-12)**, deaths **3175 → 3475**. Recoveries stop at **1671 (09-10)** — see the data-quality note below | INSP DRC sitreps, mirrored at `https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/` |
| `data/processed/DRC_numerical_data_daily_metadata.json` | GitHub mirror `latest_date` **2026-09-10** for cases (7022), deaths (3398), recoveries (1671) and isolation (837) — the mirror **lags the primary source by 2 days again** (it had caught up at the 2026-09-08 run). `insp_fallback` records the direct INSP grid scrape for **2026-09-12 = SitRep N°121** (<https://insp.cd/sitrep-n121-mvebdb-12-09-2026/>, PDF `SitRep_MVEBDB_121_12_09_2026.pdf`) — simultaneously this run's **anchor** and its **horizon-0 report**. `national_cumulative_suspected_cases` and `..._under_investigation` still stop at **2026-08-04/05**, `..._suspected_deaths` at **2026-07-11** | same |
| `data/processed/outdated_INSP_reports.csv` | Log of INSP sitreps superseded by revised re-issues. **Still 3 entries, latest `moved_at` 2026-07-28** — unchanged for a **seventh** consecutive week, i.e. no INSP sitrep has been re-issued in revised form | same |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new / cumulative confirmed cases, 2026-05-15 → **2026-07-28** (66 rows, **unchanged for a seventh run**); cumulative **20**; last day with a new case **2026-06-21** | Uganda MoH EVD dashboard |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Still only **two** snapshots (2026-07-21, 2026-07-28); cases 20, deaths 2, recoveries 18, admissions 0, active contacts 0, contacts listed 831, 21-day follow-up completed 821, imported 15, **local 5**, alerts 604 / verified 594, persons tested 3525. **Not one field moved this week** | same |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | `dashboard_as_of_date` = **2026-07-28** (unchanged), `dashboard_updated_relative` = **"Updated 49 days ago"** (was 42), `case_series_end` = 2026-07-28, `case_series_rows` = 66 | same |
| **git history of** `data/processed/DRC_numerical_data_daily.csv` | **Eight weekly vintages** of the same file (the "Sync processed from kilianvolmer/Ebola-Data-Claude" commits, as-of 2026-07-28 / 08-04 / 08-11 / 08-18 / 08-25 / 09-01 / 09-08 / **09-15**). Used as a **revision triangle** — §3.7 | same file, earlier states |

#### Data-quality: no repairs needed, and one rejected mis-parse

For a second consecutive run the series needs **no column repairs**.
`scripts/late_reporting_evidence_2026-09-15.py` §0 finds, over the whole 114-row series:

* **0 monotonicity violations** on cumulative cases, deaths and recoveries;
* **0 violations of `cases > deaths > recovered`** on any row where the relevant pair is present;
* daily-cell coverage from 2026-08-01 onward of **42/43** days for cases, **42/43** for deaths and
  **35/43** for recoveries;
* the 8 calendar days with no row at all (05-15, 05-16, 06-12, 06-26, 06-28, 07-16, 07-28, 07-29)
  are all **before August** and none is a week boundary used here.

**One mis-parse, correctly rejected upstream.** The INSP grid scrape for 2026-09-12 (N°121) offered
`national_cumulative_recovered_cases = 7` alongside cases 7200 and deaths 3475. That is obviously
wrong (recoveries read 1671 on 09-10) and the pipeline **did not write it** — the processed row
carries an empty recovered cell (`scripts/late_reporting_evidence_2026-09-15.py` §0b audits the
offered-vs-kept values). The consequence is not a repair but a **lost measurement**: recoveries stop
at 2026-09-10, so the cohort week's recovery total and the resolved-outcome CFR could not be
computed at all this week (§3.5). Both metrics that matter here — confirmed cases and confirmed
deaths — are unaffected and fully observed.

Consequently the calibration script reads `data/processed/DRC_numerical_data_daily.csv`
**directly**, behind an assertion block that halts the run if the monotonicity/ordering claim above
is ever false.

**One further in-repo input, for the permanent tail only.** The dedicated permanent-undercount
estimator's **same-date** output, `forecasts/underreporting/2026-09-15_full.csv`
(`quantity = underreporting_rate`), so **no staleness inflation is applied** and the §8 bridge is
exact up to Beta-draw skew. One caveat, stated rather than smoothed over: that estimator's DRC
anchor is **2026-09-10**, two days behind this run's **2026-09-12**, because it deliberately anchors
on the GitHub mirror's last date rather than on the two provisional INSP grid-scrape days (09-11,
09-12) — its own write-up quantifies that choice as worth 0.002 on ρ_c. Its Uganda anchor
(2026-07-28) is identical to this run's.

| | permanent never-captured fraction | 50% | 90% |
|---|---|---|---|
| DRC cases | **0.403** | 0.329–0.477 | 0.218–0.578 |
| DRC deaths | **0.236** | 0.179–0.300 | 0.112–0.404 |
| Uganda cases | **0.101** | 0.054–0.167 | 0.016–0.291 |
| Uganda deaths | **0.078** | 0.037–0.147 | 0.010–0.298 |

These are adopted verbatim as this model's `w_never` (Beta sd matched as (hi90 − lo90)/3.29). The
same file supplies the reporting rates used in the CFR cross-check of §5d, **ρ_c = 0.597** and
**ρ_d = 0.764**, and the matching write-up `reasoning/2026-09-15_underreporting-full.md` supplies
**p_bench = Beta(mean 0.390, sd 0.068)** (median 0.388, 90% 0.281–0.504, **held** after last week's
0.400 → 0.390 move) and the delay-adjusted CFR among ascertained cases
**p_obs = 0.5066 [90% 0.423–0.589]**. The 2026-09-08 run of *this* model had to carry a *mismatched*
0.400 / 0.511 pair from the 2026-09-01 write-up, because the matching one did not yet exist; this
run is the first in the series with every CFR input same-date. Consistency:
ρ_d/ρ_c = 0.764/0.597 = **1.280** against p_obs/p_bench = 0.5066/0.390 = **1.299** (a 1.5% spread —
real, small, and carried through §5d as residual spread rather than hidden).

### 1.2 Method and delay-shape literature (web)

Nowcasting / right-truncation method:

* **Tariq A, Yan P, Bleichrodt A, Chowell G (2025).** *Nowcast-It: A Practical Toolbox for
  Real-Time Adjustment of Reporting Delays in Epidemic Surveillance.* **Viruses** 17(12):1598.
  doi:10.3390/v17121598, PMID 41472268 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/>
  (**abstract re-verified 2026-09-15** via the Europe PMC REST API). Verbatim: "we introduce a
  practical nowcasting approach grounded in survival analysis and actuarial science, explicitly
  allowing for non-stationarity in reporting delay patterns", demonstrated on "publicly available
  weekly Ebola case data from the Democratic Republic of Congo". Non-stationarity is handled by a
  delay window *m*, "choosing the most recent '*m*' weeks (according to week of reporting) that we
  believe the reporting practice has been reasonably stable"; for the **3 March 2019 DRC-Ebola**
  data **m = 7** was selected. This is why §5a fits **7-, 9- and 12-week** windows rather than the
  whole epidemic, and why the delay parameters are allowed to move each run.
* **Johnson KE, Tang ML, Tyszka E, et al.** *Baseline nowcasting methods for handling delays in
  epidemiological data.* **Wellcome Open Res** 10:614. doi:10.12688/wellcomeopenres.25027.2,
  **PMID 41868477** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC13005074/> (**abstract re-verified
  2026-09-15** via Europe PMC; the indexed record gives pubYear 2025, corrected from last run's
  "2026"). Verbatim: "reporting delays can create downward bias in the latest data", and their
  method "improved estimates compared to unadjusted data across all case studies". The chain-ladder
  machinery it documents is what §3.7 applies to the only triangle the repository contains.
  Supporting package documentation:
  <https://baselinenowcast.epinowcast.org/reference/reporting_triangle-class.html> (rows "Reference
  dates", columns "Delays (0, 1, 2, …)"), carried.
* **Mellor J, Tang ML, Finch E, et al. (2025).** *An application of nowcasting methods: Cases of
  norovirus during the winter 2023/2024 in England.* **PLoS Comput Biol** 21(2):e1012849.
  doi:10.1371/journal.pcbi.1012849, PMID 39982965 —
  <https://pmc.ncbi.nlm.nih.gov/articles/PMC11878933/> (**NEW this run**, retrieved 2026-09-15).
  Verbatim: "In real-time, cases n_t,d cannot exist when d>T−t which introduces a right
  truncation"; "The reporting triangle is an array with elements n_t,d, for t∈1,..,T and d∈0,…,D,
  where D is the maximum reporting delay"; "The distribution of *d* shows few reports on d=0, a peak
  at 1-2 days and most reports within 7 days"; and "Across each week approximately 20% of the data
  are revisions (cases added the following week)." This is the first *published magnitude* this
  series has for the shape it assumes — small q₀, most mass one step later — and it is used in §5f
  as a **floor on lateness, not a target**: that stream has a 1–2-*day* modal delay and still loses
  ~20% of each week to next-week revision, so a DRC EVD stream with a ~9.6-*day* mean delay must
  lose substantially more, which is a qualitative consistency check on horizon-0 ≈ 0.94.
* **Charniga K, Park SW, Akhmetzhanov AR, Cori A, Dushoff J, Funk S, Gostic KM, Linton NM, Lison A,
  Overton CE, Pulliam JRC, Ward T, Cauchemez S, Abbott S (2024).** *Best practices for estimating
  and reporting epidemiological delay distributions of infectious diseases using public health
  surveillance and healthcare data.* **arXiv:2405.08841** — <https://arxiv.org/abs/2405.08841>
  (**abstract re-verified 2026-09-15**). Verbatim: "Second, delays are often right truncated when
  being estimated in real time (not all events that have occurred have been observed yet)"; and
  "Third, during a rapidly growing or declining outbreak, overrepresentation or underrepresentation,
  respectively, of recently infected cases in the data can lead to bias in estimates." Why the
  within-week growth `r` is carried explicitly through the PMF rather than assumed 1.
* **Beesley LJ, Osthus D, Del Valle SY (2022).** *Addressing delayed case reporting in infectious
  disease forecast modeling.* **PLoS Comput Biol** 18:e1010115. doi:10.1371/journal.pcbi.1010115,
  PMID 35658007 (**abstract re-verified 2026-09-15** via Europe PMC). Verbatim: "Due to delays in
  case reporting, however, forecasting models may often underestimate the current and future disease
  burden." The argument it supports here — do not extrapolate a multi-week drift in an indirectly
  identified parameter — is the reason the death `w₂` prior is moved only 0.005 this run despite a
  large change in its smoothness diagnostic.
* **Tang J, Rumack A, Wilder B, Rosenfeld R (2025).** *Real-time forecasting of data revisions in
  epidemic surveillance streams.* **PLoS Comput Biol** 21(11):e1013709.
  doi:10.1371/journal.pcbi.1013709, PMID 41264651 (**abstract re-verified 2026-09-15** via Europe
  PMC). Verbatim: "Epidemic data streams undergo frequent revisions due to reporting delays
  ('backfill') and other factors", and Delphi-RF "delivers accurate revision forecasts, particularly
  in early reporting stages" — external support for a fast 1–2-week catch-up plus a thinner
  multi-week tail.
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
| Akhmetzhanov AR, Lee H, Jung SM, Kayano T, Yuan B, Nishiura H (2019), *Analyzing and forecasting the Ebola incidence in North Kivu, DRC, from 2018–19 in real time*, **Epidemics** 27:123–131, doi:10.1016/j.epidem.2019.05.002, PMID 31080016 | Verbatim: "The mean reporting delay was estimated at **11.6 days (95% CI: 11.3, 11.9)** and the standard deviation was estimated to have changed from 26 November 2019 from **8.5-6.0 days**." Also, directly on point for horizon 0: "It should be remembered that the latest count of cases is likely underestimated in real time" | **re-verified verbatim 2026-09-15** via the Europe PMC REST API (ScienceDirect returns 403 to automated fetches) |
| Tariq A, Roosa K, Mizumoto K, Chowell G (2019), *Assessing reporting delays and the effective reproduction number: the Ebola epidemic in DRC, May 2018–January 2019*, **Epidemics** 26:128–133, doi:10.1016/j.epidem.2019.01.003, PMID 30880169 | Verbatim: "The average reporting delay exhibited **81.1% decline** from a mean of **17.4 weeks (95% CI 13-24.1)** in May, 2018 to **3.3 weeks (95% CI 2.7-4.2)** in September, 2018 (F-test statistic = 44.9, p = 0.0067)" | **re-verified verbatim 2026-09-15** via Europe PMC |
| Mizumoto K, Tariq A, Roosa K, Kong J, Yan P, Chowell G (2019), **Euro Surveill** 24(42):1900588, doi:10.2807/1560-7917.ES.2019.24.42.1900588 | "decline in the reporting delay from an average of 25.7 (CI: 17.4–36.04) days in February 2019 to **11.02 (CI: 10.28–11.8) days in September 2019**" | carried; this figure is in the **full text, not the abstract**, and was **not** re-verified this run — used only as one of three corroborating magnitudes |
| WHO Ebola Response Team (2014), **NEJM** 371:1481–95, doi:10.1056/NEJMoa1411100 | Onset→hospitalisation 5.3 → 4.3 d; hospitalisation→death 4.2 ± 6.4 d ⇒ onset→death **≈ 9 d** (τ in §5d) | citation carried; the two component delays are **full-text** figures, not re-verified. τ enters only the CFR cross-check, and §5d shows the optimum for `r` is far more sensitive to the flow variant and to p_bench than to τ |
| Keita M, Lucaccioni H, Ilumbulumbu M, et al. (2021), *Evaluation of Early Warning, Alert and Response System for Ebola Virus Disease, Democratic Republic of the Congo, 2018–2020*, **Emerg Infect Dis** 27(12):2988–2998, doi:10.3201/eid2712.210290 | Verbatim (**re-verified 2026-09-15** at <https://wwwnc.cdc.gov/eid/article/27/12/21-0290_article>): "194,768 alerts were received, of which 30,728 (15.8%) were validated as suspected cases", "801 confirmed and 3 probable cases were detected", and "nearly all (97%) of alerts investigated within 2 hours of notification" | the 97%-in-2-hours figure is direct support for a **short routine (component-1) pathway** in a mature DRC EVD response |
| Dalziel BD et al. (2018), **PLoS NTD** 12(1):e0006161, doi:10.1371/journal.pntd.0006161 | Sierra Leone 2014–16 district reporting rates 0.27–0.68 (Oct 2014) → ≥0.83 everywhere by Mar 2015; non-swabbed community deaths the main *permanent* loss | carried |

**Three mature-response DRC EVD benchmarks agree: 11.0 d, 11.6 d, 11.9 d.** All come from **weekly**
WHO sitreps and therefore carry up to a week of aggregation lag that does not apply to INSP's
**daily** publication, which is why the case mean delay adopted below sits ~1–2 d beneath that band.
That gap is also the brake on shortening the case channel any further (§4).

**Deliberately not used.** Searches for EVD delay methods again surfaced items describing the
**current** outbreak. **None was opened and no figure or parameter in this file comes from them**;
all outbreak arithmetic traces to `data/processed/` (and, for §3.7, to earlier git states of one of
those files).

### 1.3 Scripts (all date-labelled 2026-09-15)

* `scripts/late_reporting_evidence_2026-09-15.py` — series validation (monotonicity, ordering,
  coverage, calendar gaps), the metadata offered-vs-kept mis-parse audit, MMWR weekly aggregates,
  cohort-week per-day increments, genuine single-day dispersion, dump detection with the recoverable
  lower bound **plus an explicit near-miss table inside the cohort week**, pipeline stocks, CFR
  trajectories, sitrep cadence, revision check against the prior write-up, Uganda cadence.
* `scripts/late_reporting_triangle_2026-09-15.py` — builds the revision triangle from the **eight**
  git vintages of the daily file, and reports restatements, back-fills, chain-ladder weekly
  development factors and leading-edge cell completeness per vintage (§3.7).
* `scripts/late_reporting_calibration_2026-09-15.py` — convolution fits (7/9/12-week windows, full
  and de-dumped, full-PMF and fast-component-only), NNLS Tikhonov deconvolution, log-linear daily
  regression, CFR triangulation over five flow variants plus a minimax solve for `r` **and a new
  p_bench sensitivity block**, r-sensitivity, smoothness diagnostic, PMF printout vs last run, and
  the Mellor et al. external shape check.
* `scripts/late_reporting_nowcast_2026-09-15.py` — the Monte-Carlo delay model that writes the CSV
  (400,000 draws, seed 20260915); imports `w_never` from the newest same-date-or-earlier
  permanent-undercount file and flags staleness.
* `scripts/late_reporting_selfcheck_2026-09-15.py` — CSV coherence / ordering / row-count /
  horizon-grid / bridge checks, **plus a byte-level schema-and-row-order contract against
  `forecasts/future_underreporting/2026-09-08_full.csv`** (**all 36 rows pass**).

---

## 2. Frame

* **Affected countries.**
  * **DRC** — active transmission; **both** the reported case flow and the reported death flow
    turned up this week (§3.1).
  * **Uganda** — retained per scope and for continuity, but it **fails an active-transmission test
    decisively**: no confirmed case since **2026-06-21** (**86 days** at forecast_date), the last
    **four complete observed epi weeks** all zero (ending 07-04 → 07-25) plus a zero 3-day partial
    to 07-28 and **six further complete weeks with no data at all** (ending 08-08 → 09-12), 0
    active contacts, 0 current admissions, 821/831 contacts through 21-day follow-up, 18/20
    recovered — and the **42-day (two-incubation-period) countdown from the last case completed
    2026-08-02, forty-four days ago and five full weeks before this cohort week began.** Its rows
    are therefore explicitly a *conditional-on-occurrence* delay profile ("*if* a case/death
    occurred in the week ending 2026-09-12, what share would be missing"), not a claim that Ugandan
    events are being hidden. Uganda was never a medevac-only importation — **5 of its 20 cases were
    local** — so it is not excluded on that ground; it is flagged, not dropped.
  * No third country appears anywhere in `data/processed/`, and there is no imported/medevac-only
    case in the repo to exclude.
* **Current week.** MMWR-style Sun–Sat week **2026-09-06 → 2026-09-12**. 2026-09-12 is a Saturday
  and is also the last date in the DRC feed, so this is the most recent *complete* epi week and it
  closes exactly at the leading edge.
* **Anchor.** DRC **2026-09-12** (SitRep N°121 — the latest data used); Uganda **2026-07-28**. At
  forecast_date the DRC feed is **3 days** stale and the Uganda feed **49 days** stale; neither gap
  is filled from the web.
* **The horizon-0 report.** For DRC this is **SitRep N°121 dated 2026-09-12** — the last report
  published *within* the cohort week, which is also this run's anchor (N°120, dated 2026-09-11, is
  the only other sitrep the metadata records inside the week). For Uganda **no report was published
  inside the cohort week at all**: the dashboard's as-of date is 2026-07-28, **forty days before the
  week begins** (§6). That single fact drives Uganda's result.
* **Occurrence definition.** Cases = **date of symptom onset**; deaths = **date of death**. This is
  the standard nowcasting convention (McGough et al. 2020) and is what makes horizon 0 large: a
  case with onset on Sat 2026-09-12 has essentially no chance of being in the report dated
  2026-09-12.
* **Horizons.** +1 = 2026-09-19, +2 = 2026-09-26, +3 = 2026-10-03, +4 = 2026-10-10.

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
| 2026-08-08 | 546 | 303 | 0.555 | 120 | none |
| 2026-08-15 | 651 | 365 | 0.561 | 212 | none |
| 2026-08-22 | 569 | 317 | 0.557 | 160 | none |
| 2026-08-29 | 527 | 269 | 0.510 | 166 | none |
| 2026-09-05 | 563 | 264 | 0.469 | 182 | none |
| **2026-09-12** | **596** | **300** | **0.503** | *n/a (recoveries stop 09-10)* | **none — for either metric** |

**Every prior-week figure in this table is unchanged from the 2026-09-08 write-up** — the first run
in the series where the revision check (`scripts/late_reporting_evidence_2026-09-15.py` §G) finds
"same" on every daily cell and every weekly total it tests.

**Both flows turned up.** Per-day cases 75.3 → 80.4 → **85.1** (this week's ratio **1.059**);
per-day deaths 38.4 → 37.7 → **42.9** (ratio **1.136**). Over the six weeks 08-08 → 09-12 the case
flow remains a **plateau with an upward tilt** (546, 651, 569, 527, 563, 596; mean 575) while deaths
(303, 365, 317, 269, 264, 300) have recovered most of their post-08-15 decline. The two curves are
moving in the **same** direction again, which is the main reason `r` is easier to pin this week than
last (§5d).

Per-day increments inside the cohort week — **all seven are genuine single-day observations for both
metrics**, for the second consecutive week:

| date | cases | deaths |
|---|---|---|
| Sun 2026-09-06 | +82 | **+51** |
| Mon 09-07 | +71 | +41 |
| Tue 09-08 | +86 | +43 |
| Wed 09-09 | **+99** | +39 |
| Thu 09-10 | +80 | +49 |
| Fri 09-11 | +91 | +39 |
| Sat 09-12 | +87 | +38 |

Cohort-week totals: cases **7200 − 6604 = 596**; deaths **3475 − 3175 = 300**. Nothing is
interpolated.

### 3.2 Smoothness — the tightest week in the series, on both metrics

The dispersion of *genuine* single-day increments (excluding any day sitting behind a multi-day gap)
by week, from `scripts/late_reporting_calibration_2026-09-15.py` §f:

| week ending | cases n | mean | sd | CV | deaths n | mean | sd | CV |
|---|---|---|---|---|---|---|---|---|
| 2026-08-15 | 7/7 | 93.0 | 21.8 | 0.234 | 7/7 | 52.1 | 11.3 | 0.217 |
| 2026-08-22 | 7/7 | 81.3 | 13.9 | 0.171 | 7/7 | 45.3 | 7.4 | 0.164 |
| 2026-08-29 | 7/7 | 75.3 | 12.4 | 0.164 | 7/7 | 38.4 | 6.1 | 0.160 |
| 2026-09-05 | 7/7 | 80.4 | 13.6 | 0.169 | 7/7 | 37.7 | 10.5 | **0.278** |
| **2026-09-12** | **7/7** | 85.1 | 8.8 | **0.104** | **7/7** | 42.9 | 5.2 | **0.121** |

Two readings, both in the same direction this week:

**(i) Cases: CV 0.104, the lowest ever recorded here**, on four consecutive fully observed weeks
(0.171 / 0.164 / 0.169 / **0.104**). The values 82, 71, 86, 99, 80, 91, 87 contain no day even
1.2× its trailing 7-day median (§3.3). A tight daily case series with no batch is evidence against a
**lumpy retrospective channel**.

**(ii) Deaths: the lumpiness spike has fully reverted**, CV 0.278 → **0.121**. Last run's brake was
the +57 on Mon 2026-08-31 (1.5× the trailing median) and the +23 on Thu 09-03; neither pattern
repeated (values 51, 41, 43, 39, 49, 39, 38). On a four-week view the death channel is now the
*smoother* of the two. That **withdraws** the reason the death `w₂` prior was widened last run.

The caution applied throughout still stands: a smooth *report-date* series bounds the **variance** of
the daily reporting process, not the **mean** delay. It argues against `w₂` (the lumpy retrospective
weight), which is what moves below, and **not** against a long routine `μ₁`, which is held.

### 3.3 How much of the missing mass is *demonstrably* recoverable

Identifiable one-day batch excess as a share of reported flow (detector: a per-day increment above
2.0× the trailing 7-day median **and** at least 30 events above it):

* 4 weeks ending **2026-09-12**: cases **0 / 2255 = 0.0%**; deaths **0 / 1150 = 0.0%**
* 8 weeks ending 2026-09-12: cases **306 / 4856 = 6.3%**; deaths **202 / 2545 = 7.9%**
* **Last dump, both metrics: 2026-07-22 — fifty-two days before the week end.**

New this run, the detector's **near-miss table inside the cohort week** — the strongest form of the
negative result, because the detector has full power (7/7 genuine days) on both metrics:

| metric | largest day | increment | trailing 7-day median | ratio | excess |
|---|---|---|---|---|---|
| cases | Wed 09-09 | +99 | 86 | **1.15** | +13 |
| deaths | Sun 09-06 | +51 | 39 | **1.31** | +12 |

Nothing is remotely near the 2.0× / +30 threshold. Two weeks ago the comparable figure on the death
side was 1.5× with a +19 excess.

**Two cautions, both applied as brakes in §4.** (i) These figures are **lower bounds** on the late
share: only *lumpy* backfill is visible in a report-date series, and diffuse late reports are
indistinguishable from on-time ones — the absence of dumps cannot by itself drive the delay to zero.
(ii) On the death side the absence cuts both ways: the historical death-batch spacing was roughly
fortnightly (07-06, 07-22), and 52 days without one is well past that, so a fresh batch is arguably
overdue and would argue the death tail back out.

### 3.4 Pipeline pressure — one gauge still dead, the other easing for a second week

`national_suspected_cases_under_investigation` has **no value after 2026-08-05** — now **41 days**
stale at forecast_date and 38 days before the week end. Its last readings were 13988 (08-01) →
14300 (08-03) → 13393 (08-04) → **14673 (08-05)**, a series high; the pending pool was last seen at
~25× the cohort week's 596 confirmations. **The largest pipeline gauge is unreadable**, and that
remains a genuine limitation on any claim that truncation pressure is easing.

`national_suspected_cases_in_isolation` is published through **2026-09-10** (5 of 7 cohort days;
09-11 and 09-12 are missing along with recoveries): 819 (09-06), 813 (09-07), 833 (09-08), 823
(09-09), **837 (09-10)**. Cohort-week mean **825.0** (n = 5), against 812.7 and 794.4 in the two
previous weeks — still creeping up in level, and the series high of 896 (08-28) is two and a half
weeks old. But the stock **relative to confirmations** has now fallen twice:

| week ending | isolation-stock weekly mean | weekly confirmations | stock / confirmations |
|---|---|---|---|
| 2026-08-08 | 540.6 (n=5) | 546 | 0.990 |
| 2026-08-15 | 697.1 | 651 | 1.071 |
| 2026-08-22 | 777.6 | 569 | 1.367 |
| 2026-08-29 | 794.4 | 527 | 1.507 |
| 2026-09-05 | 812.7 | 563 | 1.444 |
| **2026-09-12** | **825.0 (n=5)** | **596** | **1.384** |

Last run this only *removed* an anti-shortening signal; a **second consecutive fall** makes it a weak
*pro*-shortening one. Read conservatively all the same: a stock still 38% above the weekly
confirmation count is still a large pending pool, and the n = 5 mean is not directly comparable to
the n = 7 weeks above it.

### 3.5 Death-attribution signals — oscillating about zero, and one measurement lost

* **Apparent cumulative CFR drift is now oscillating about zero rather than drifting**:
  0.4702 (08-15) → 0.4791 (08-22) = **+0.00128/day**; → 0.4819 (08-29) = **+0.00039/day**;
  → 0.4808 (09-05) = **−0.00016/day**; → **0.4826 (09-12) = +0.00027/day**. Three consecutive
  readings within ±0.0004/day. Retrospective attribution of deaths onto older case cohorts has
  **stopped drifting**; it has not reversed.
* **The weekly death:case ratio rebounded**, 0.4689 → **0.5034**, confirming that last week's 0.4689
  was a one-week low rather than a new level. The **4-week pooled** ratio nonetheless fell again,
  **0.5260 → 0.5100**, as the high-ratio weeks ending 08-15 (0.561) and 08-22 (0.557) left the
  window — a composition effect, not new information.
* **The resolved-outcome CFR could not be computed at all this week.** Recoveries stop at 1671
  (2026-09-10) because the 09-12 grid scrape's recovered value was a rejected mis-parse (§1.1). Its
  last reading was **0.6722** on 09-05 (1881 of 6604 confirmed cases unresolved, 28.5%), the sixth
  consecutive fall. A **lost measurement**, not a signal — and it is treated as such.
* **The counter-signal** (§3.3): a death batch is 52 days overdue against the historical spacing.

Net: the death `w_slow` is cut **0.395 → 0.390** and its prior sd **narrowed back 0.105 → 0.100**
(reversing last run's widening, whose cause — the CV spike — has been withdrawn); μ₁ and μ₂ held
(5.0 / 20.5). Implied mean delay 11.12 → **11.04 d** at central parameters (Monte-Carlo median
**11.0 d**). Deaths still carry a **bigger head and a fatter tail** than cases (q₀ 0.133 vs 0.101;
q₃₊ 0.244 vs 0.158) and their mean delay still exceeds the case delay, now by **1.40 d** (was 1.32).

### 3.6 Cadence, and re-issues

* Sitrep numbering: **N°15 = 2026-05-29 → N°121 = 2026-09-12, 106 report numbers across 106 days =
  exactly 1.000 sitreps/day.** The sitreps the metadata records inside the cohort week are **N°120 =
  2026-09-11** and **N°121 = 2026-09-12**, the latter being the horizon-0 report *and* the anchor.
* Publication lag L (data cut before the nominal report date) kept at **U(0.5, 2.0) d**. Day 0 =
  Sun 2026-09-06 ⇒ cuts ≈ **4.75, 11.75, 18.75, 25.75, 32.75**.
* `outdated_INSP_reports.csv` is **unchanged for a seventh week** ⇒ no sitrep was re-issued in
  revised form. Every revision ever seen in this series is in the *aggregator's parse*, not in INSP's
  publications.

### 3.7 The revision triangle — eight vintages, and a clean step

The repository's git history now holds **eight weekly vintages** of
`data/processed/DRC_numerical_data_daily.csv`. Rows = report date, columns = as-of vintage: this is
a **revision** triangle, and `scripts/late_reporting_triangle_2026-09-15.py` runs the chain-ladder
development on it in the sense of Johnson et al. (§1.2).

| as-of vintage | rows | last report date |
|---|---|---|
| 2026-07-28 | 67 | 2026-07-25 |
| 2026-08-04 | 73 | 2026-08-02 |
| 2026-08-11 | 78 | 2026-08-08 |
| 2026-08-18 | 85 | 2026-08-15 |
| 2026-08-25 | 92 | 2026-08-22 |
| 2026-09-01 | 100 | 2026-08-30 |
| 2026-09-08 | 107 | 2026-09-05 |
| **2026-09-15** | **114** | **2026-09-12** |

**(a) Restatements — none at the newest step.** 17 cells are non-empty in one vintage and different
in the next across the seven steps: **1** at 08-25 → 09-01, **16** at 09-01 → 09-08 (the upstream
column-assignment fix described in last run's §1.1), and **0 at 2026-09-08 → 2026-09-15**. The
running total is therefore unchanged from last run.

**(b) Back-fills — also none at the newest step.** The 09-08 → 09-15 step added **7 new
leading-edge rows (09-06 … 09-12)** and **0 back-fills of already-existing report dates**. Previous
steps back-filled 0, 1 or 9 cells (the 9 at 09-01 → 09-08). **This is the first step in the series
with zero restatements and zero back-fills** — the leading edge arrived complete and has stayed put.

**(c) Chain-ladder development of the weekly report-date total.** Unchanged and now measured across
seven vintage steps:

* the **one-step** development factor (a week's total as first seen at its close, versus one vintage
  later) is **exactly 1.0000 for every closed week, both metrics** — 9 weeks for cases, 11 for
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
increment on the date it is added, not as an upward revision of an earlier date. It therefore also
establishes the negative: the report-date series carries **no direct information about
occurrence-date completeness**. The triangle needed to *estimate* the delay PMF, indexed by
reference (onset/death) time, is still absent, so the PMF below remains **constrained** by
literature shape + §3 arithmetic + §5 checks, never estimated (§10.1).

**(d) Leading-edge cell completeness by vintage** — how complete each vintage's own final week was:

| as-of | its final closed week | case cells then → now | death cells then → now |
|---|---|---|---|
| 2026-08-11 | 2026-08-08 | 5/7 → 6/7 | 5/7 → 6/7 |
| 2026-08-18 | 2026-08-15 | 7/7 → 7/7 | 7/7 → 7/7 |
| 2026-08-25 | 2026-08-22 | 7/7 → 7/7 | **3/7** → 7/7 |
| 2026-09-01 | 2026-08-29 | 7/7 raw, but **3 mis-assigned** → 7/7 | **4/7** → 7/7 |
| 2026-09-08 | 2026-09-05 | 7/7 → 7/7 | 7/7 → 7/7 |
| **2026-09-15** | **2026-09-12** | **7/7 → 7/7** | **7/7 → 7/7** |

Two consecutive vintages in the strongest measurement position of the series.

### 3.8 Uganda — a seventh frozen scrape, and not one field moved

Published figures unmoved: cumulative 20 cases / 2 deaths, 18 recoveries, 0 admissions, 0 active
contacts, 831 contacts listed / 821 through 21-day follow-up, 604 alerts / 594 verified, 3525
persons tested; dashboard as-of 2026-07-28 for a **seventh** consecutive scrape,
`dashboard_updated_relative` now **"Updated 49 days ago"** (was 42), case series still 66 rows
ending 2026-07-28.

The one positive signal ever seen in that feed — the retrospective revision of the already-published
2026-07-28 snapshot's `total_persons_tested` from 2482 to 3525, seven weeks ago — has now failed to
repeat **three** times. `s` is cut **0.40 → 0.38**, and again only slightly, because the
countervailing argument has strengthened further: the **42-day countdown from the last case
completed 2026-08-02**, five weeks before this cohort week started, so a frozen page is at least as
consistent with an outbreak-response dashboard being *wound down* as with a surveillance failure —
and a wind-down says almost nothing about how fast the channel would restart for the genuinely
resurgent case these rows are conditional on.

---

## 4. The delay PMF

Structure (per country × metric), over events that are **ever** reported:

> delay ~ (1 − w_slow) · Gamma(mean μ₁, CV c₁) + w_slow · Gamma(mean μ₂, CV c₂)

plus **w_never** = fraction of TRUE events *never* captured, and a report-availability grid (§4.1).
Onset days within the week are weighted by the within-week growth r. Every parameter is drawn —
400,000 Monte-Carlo draws, seed 20260915 — so intervals reflect genuine delay uncertainty, not
Poisson noise.

| | DRC cases | DRC deaths | Uganda cases | Uganda deaths |
|---|---|---|---|---|
| μ₁ (median, 90%) | 7.2 d (**5.7–9.3**) | 5.0 d (3.0–7.5) | 5.0 d (3.5–8.0) | 6.0 d (4.0–9.0) |
| c₁ | 0.65 | 0.70 | 0.60 | 0.60 |
| μ₂ (median, 90%) | 24.0 d (15.0–36.0) | 20.5 d (13.0–31.5) | 16 d (10–26) | 18 d (11–28) |
| c₂ | 0.50 | 0.55 | 0.60 | 0.60 |
| w_slow (mean, sd) | **0.145 (0.065)** | **0.390 (0.100)** | 0.10 (0.05) | 0.32 (0.10) |
| w_never (mean, sd) — *imported, §1.1* | 0.403 (0.109) | 0.236 (0.089) | 0.101 (0.084) | 0.078 (0.088) |
| report availability | daily, lag U(0.5, 2.0) d | daily, lag U(0.5, 2.0) d | stalled renewal, §4.1 | stalled renewal, §4.1 |
| within-week growth r | **0.989 (0.87–1.12)** | **0.989 (0.87–1.12)** | 0.989 (0.85–1.15) | 0.989 (0.85–1.15) |
| **implied mean delay** | **9.6 d (90% 7.3–13.1)** | **11.0 d (90% 7.4–17.0)** | 6.2 d (4.2–8.9) | 9.9 d (6.8–14.7) |

(The w_never column is imported verbatim from the same-date undercount file, §1.1; no staleness
inflation is applied this run.)

**Where the numbers come from.**

* **DRC cases: w_slow 0.155 → 0.145 (sd 0.070 → 0.065), μ₁ and μ₂ held (7.2 / 24.0), μ₁'s 90% band
  tightened 5.6–9.6 → 5.7–9.3.** Implied mean 9.80 → **9.64 d**. The reasons, in order of weight:
  1. **The smoothness statistic reached its series minimum**: CV **0.104** on 7/7 genuine days, on
     the fourth consecutive fully observed week (0.171 / 0.164 / 0.169 / 0.104). This is the
     measurement that most directly bounds the lumpy retrospective channel.
  2. **The dump detector fires nowhere in 52 days**, with full power inside the cohort week, and the
     largest cohort-week day is only **1.15×** its trailing median (§3.3). Second consecutive run at
     a 0.0% four-week visible batch excess.
  3. **The one readable pipeline gauge has eased twice**: isolation stock / weekly confirmations
     1.507 → 1.444 → **1.384** (§3.4).
  4. **The vintage step is perfectly clean** — zero restatements, zero back-fills (§3.7) — so the
     cohort-week measurement is not provisional in the way the 08-08 cell turned out to be.
  5. **Brakes, and why the cut is small.** Smoothness bounds the reporting *variance*, not the mean
     delay. `..._under_investigation` has been dead for 41 days, so the biggest pipeline gauge is
     unreadable, and the isolation stock is still 38% above weekly confirmations with a series high
     only two and a half weeks old. And **9.64 d already sits 1.4–2.3 d below** the three
     mature-response DRC EVD benchmarks (11.0 / 11.6 / 11.9 d); the justification for sitting below
     them — those come from **weekly** WHO sitreps while INSP publishes **daily** at 1.000
     sitreps/day — supports a gap of that size and not much more. That benchmark floor, not the
     in-repo evidence, is now the binding constraint on the case channel.
* **DRC deaths: w_slow 0.395 → 0.390, sd narrowed back 0.105 → 0.100 (μ₁, μ₂ held).** Implied mean
  11.12 → **11.04 d**. The *sd* move is the substantive one: last run's widening was caused
  entirely by the cohort week's death CV nearly doubling to 0.278, and that has been withdrawn by
  the data (CV **0.121**, §3.2 ii). Supporting: the 4-week pooled d:c fell again 0.5260 → 0.5100;
  no death batch in 52 days; the apparent-CFR drift has sat within ±0.0004/day for three weeks.
  The **counter-signals**, and why the mean is cut by only 0.005: the weekly d:c ratio **rebounded**
  0.4689 → 0.5034 and the drift turned back slightly positive (**+0.00027/day**), i.e. retrospective
  attribution is oscillating about zero rather than having stopped; the resolved-outcome CFR could
  not be computed at all (§3.5); a death batch is 52 days overdue against a fortnightly historical
  spacing; and Beesley et al. (2022) counsel against extrapolating a multi-week drift in an
  indirectly identified parameter. Deaths retain both a bigger head and a fatter tail than cases,
  and their implied mean delay still **exceeds** the case delay, by **1.40 d** (was 1.32 d) — the
  metric-specific difference in backfill is measured, not assumed.
* **r = 0.989 (0.87–1.12)** — up from 0.980, and for the first time in this series it is the
  **strict minimax** over the two main CFR variants rather than a value chosen against the minimax.
  The reason is that the variants converged:

  | reading | value |
  |---|---|
  | naive per-day report-flow ratio, cases / deaths | **1.059 / 1.136** |
  | 7 / 9 / 12-week full-series convolution fits, cases | 0.988 / 0.952 / 0.854 |
  | same, deaths | 0.846 / 0.903 / 0.784 |
  | 7 / 9 / 12-week **de-dumped** convolution fits, cases | 0.988 / 0.935 / 0.902 |
  | same, deaths | 0.846 / 0.871 / 0.837 |
  | fast-component-only, de-dumped (7 / 9 wk), cases / deaths | 0.989, 0.941 / 0.880, 0.897 |
  | NNLS Tikhonov deconvolution, cases / deaths | **1.03–1.05 / 1.00–1.05**, invariant across λ ∈ [0.001, 0.15] |
  | log-linear regression on daily per-day increments, cases (21 / 28 / 35 d) | 1.093 / 1.031 / 0.992 |
  | same, deaths | 1.046 / 0.976 / 0.944 |
  | **CFR triangulation, current week** | **0.995** (residual 0.20%) |
  | CFR triangulation, previous week | 1.045 (0.28%) |
  | **CFR triangulation, 4-week pooled** | **0.985** (0.01%) |
  | CFR triangulation, 8-week pooled de-dumped | 0.980 (0.22%) |

  The minimax over the current-week and 4-week-pooled variants is **r = 0.989 with a worst residual
  of 0.71%** — against 5.68% last run, when the current-week optimum was an outlying 1.060 driven by
  a single week's d:c ratio of 0.4689. That ratio rebounded to 0.5034 and the outlier is gone, so
  the minimax and the pooled optimum are now 0.004 apart and there is no longer any reason to
  publish something other than the minimax. It also sits inside the cluster formed by the 8-week
  pool (0.980), the 7-week case convolution (0.988) and the 35-day case regression (0.992). §5e
  shows the published fractions move by ~0.003 (cases) / ~0.005 (deaths) across r ∈ [0.90, 1.05], so
  this is a far softer judgement for the CSV than for the implied counts.
* **w_never is imported, not fitted** — medians verbatim from the **same-date**
  `forecasts/underreporting/2026-09-15_full.csv`, Beta sd = (hi90 − lo90)/3.29 with **no staleness
  inflation**, so the §8 bridge is exact up to Beta-draw skew.

### 4.1 Report availability grids

Day 0 = Sun 2026-09-06.

* **DRC** — a sitrep every calendar day (§3.6). The report at the end of week +k has data cut
  **6 + 7k − L**, L ~ U(0.5, 2.0) d. Cuts ≈ 4.75, 11.75, 18.75, 25.75, 32.75. The horizon-0 report
  is N°121 dated 2026-09-12 = day 6.
* **Uganda — stalled renewal, truncation tightened again.** A renewal process of refreshes from the
  last observed one (2026-07-28 = **day −40** on this week's clock), gap G ~ Gamma(mean μ_G,
  CV 0.5). The observed stall has extended 14 → 21 → 28 → 35 → 42 → **49 days**, so the first gap is
  conditioned on **G₁ > 49 d** (was 42) and the quiescent gap prior lengthened to
  μ_G ~ lognormal(**median 29 d**, 90% **17–49 d**) (was 25 d, 15–42 d) so that the prior is not in
  tension with its own truncation. A **responsiveness** s ~ Beta(mean **0.38**, sd 0.28) — cut from
  0.40, §3.8 — interpolates each cut between that stalled grid (s = 0) and a fully current week-end
  report (s = 1), `cut_k = (1 − s)(last_refresh_≤k − U(0.25,1.5)) + s(6 + 7k − U(1,3))`. The
  resulting **median first refresh falls at day 16.7**, comfortably inside week +2 (which spans days
  14–20), one day earlier on the week-+2 clock than last run's 15.6.

### 4.2 Resulting weekly PMF

q_j = P(an occurrence-week event is *first* reported in report-week j), at central parameters
(r = 0.989, before the w_never factor):

| j (weeks after occurrence week) | 0 | +1 | +2 | +3 | +4 | +5 |
|---|---|---|---|---|---|---|
| DRC **cases** q_j | 0.101 | 0.489 | 0.250 | 0.082 | 0.037 | 0.020 |
| DRC **deaths** q_j | 0.133 | 0.431 | 0.190 | 0.107 | 0.067 | 0.038 |

(2026-09-08 for comparison: cases 0.101 / 0.484 / 0.249 / 0.084 / 0.039 / 0.021; deaths 0.132 /
0.428 / 0.190 / 0.108 / 0.068 / 0.038. Case tail q₃₊ 0.164 → **0.158**; death tail 0.247 →
**0.244**.)

**Mapping to the reported quantities.** With C_k = median cumulative fraction of the week's
**true** events reported by the end of week +k (already including the (1 − w_never) factor):

* `unreported_this_week` (horizon 0) = 1 − C₀
* `late_report_fraction` (+k) = C_k − C_{k−1}
* `still_unreported_fraction` (+k) = 1 − C_k

Reading all three off the *same* median cumulative curve makes both coherence identities exact at
3 dp and forces `still_unreported` to be non-increasing. Monte-Carlo C_k medians:

| | C₀ | C₁ | C₂ | C₃ | C₄ |
|---|---|---|---|---|---|
| DRC cases | 0.060 | 0.350 | 0.501 | 0.550 | 0.573 |
| DRC deaths | 0.102 | 0.428 | 0.575 | 0.656 | 0.706 |
| Uganda cases | **0.006 †** | **0.008 ‡** | 0.696 | 0.822 | 0.867 |
| Uganda deaths | **0.006 †** | **0.008 ‡** | 0.542 | 0.721 | 0.810 |

(DRC cases C₀ = 0.060 reproduces the central-parameter q₀ × (1 − w_never) = 0.101 × 0.597 = 0.0603;
DRC deaths 0.133 × 0.764 = 0.1016.)

**† The Uganda C₀ floor.** Uganda's Monte-Carlo median C₀ is exactly **0.000** — no dashboard
refresh occurred inside the cohort week, and the median draw has none — which would place
`unreported_this_week` at the 1.000 extreme. C₀ is floored at **0.006** and every downstream median
is read off the *floored* curve, so the coherence identities stay exact while the published median
is 0.994 rather than 1.000. The identical 0.994 for Uganda cases and deaths is this floor, not a
coincidence. Its published interval (0.994–0.995) is **deliberately near-degenerate**: the
underlying fact — that the last Uganda publication is stamped 40 days before the cohort week even
starts — is directly observed, not modelled.

**‡ The minimum-step rule.** Uganda's median first refresh falls at ≈ **day 16.7**, past the end of
week +1 (day 13), so the raw median `late_report_fraction` at +1 would be exactly **0.000** — a
boundary artefact of reading medians off a step-like curve, and a 0.00 extreme. C_k is therefore
required to rise by at least **0.002** per step, which keeps every `late_report_fraction` strictly
positive and leaves both coherence identities exact. For DRC every step is an order of magnitude
larger, so the rule is inert there. As last run, the median refresh sits **comfortably inside**
week +2, so the +1/+2 split is stable rather than knife-edge — but the 90% interval on `late_+1`
(0.002–0.755 for cases) is the honest representation of the timing uncertainty, and it is
deliberately enormous.

Intervals are the Monte-Carlo marginal quantiles (5 / 25 / 75 / 95%), widened only where needed to
bracket the coherent median, and clipped into (0.002, 0.995) to avoid 0.00/1.00 extremes.

---

## 5. Calibration checks (`scripts/late_reporting_calibration_2026-09-15.py`)

**(a) Convolution fit — recovering the occurrence growth rate.** A log-quadratic weekly occurrence
curve N_w = exp(a + bw + cw²) convolved with the candidate PMF, Gauss-Newton least squares over a
moving window (Tariq/Yan/Bleichrodt/Chowell 2025; their DRC-Ebola window was m = 7), with the PMF's
internal r iterated to self-consistency:

| fit | 7 wk | 9 wk | 12 wk |
|---|---|---|---|
| cases, full series — terminal growth (residual on the last week) | 0.988 (+24) | 0.952 (+46) | 0.854 (+89) |
| cases, de-dumped | 0.988 (+24) | 0.935 (+41) | 0.902 (+54) |
| deaths, full series | 0.846 (+35) | 0.903 (+34) | 0.784 (+60) |
| deaths, de-dumped | 0.846 (+35) | 0.871 (+32) | 0.837 (+38) |
| cases, de-dumped, fast component only | 0.989 (+24) | 0.941 (+41) | — |
| deaths, de-dumped, fast component only | 0.880 (+34) | 0.897 (+32) | — |

Residuals are +24 to +89 against weekly flows of 300–596, i.e. within ±15%, and within ±12% on the
de-dumped death fits. The 7-week de-dumped fits are *identical* to the full-series ones because the
last surviving dump (2026-07-22) has now left the 7-week window entirely. Note the **case fits have
risen sharply**, 0.933 → **0.988** at 7 weeks, tracking the case flow's turn up; the deaths still
read lower on the short windows.

**(b) Regularised deconvolution.** Non-negative least squares on a second-difference
Tikhonov-augmented system gives terminal weekly occurrence growth **1.03–1.04 for cases** and
**1.00–1.05 for deaths**, essentially invariant across λ ∈ {0.001 … 0.15} (N_last 679–725 cases,
313–394 deaths); the de-dumped variants agree (1.03–1.05 / 1.01–1.05). As in previous runs the
λ-invariance is read as the penalty pinning the terminal slope to the trend rather than as
independent information — which is why the deconvolution's ~1.04 does not outvote the pooled CFR
triangulation.

**(c) Log-linear regression on daily per-day increments.** Cases 1.093 (21 d) / 1.031 (28 d) /
0.992 (35 d); deaths 1.046 / 0.976 / 0.944. **The two curves have converged**: last run cases read
0.966–1.010 and deaths 0.892–0.939, a gap of ~0.07–0.08; this run the gap is ~0.05 and both read
above 1 on the 21-day window. The occurrence curves are no longer pointing in opposite directions.

**(d) CFR consistency pins the death PMF against the case PMF.** In steady state with weekly growth
r, the reported death:case ratio is CFR_asc · r^(−τ) · M_d/M_c, where M = Σ_j q_j r^(−j) and
τ = 9/7 weeks (WHO ERT 2014). CFR_asc is anchored in-repo three ways, all from the **same-date
2026-09-15 undercount outputs** (§1.1): **p_obs = 0.5066 [90% 0.423–0.589]**; **p_bench · ρ_d/ρ_c =
0.390 × 0.764/0.597 = 0.499**; and the resolved-outcome CFR **0.6722 at 09-05**, an *upper bound
only* and not refreshable this week (§3.5).

Solving N_true(deaths)/N_true(cases) = p_bench · r^(−τ) for r on each flow variant:

| variant | reported d:c | best r | residual gap |
|---|---|---|---|
| current week (596 c / 300 d) | 0.5034 | **0.995** | 0.20% |
| current week, de-dumped (no dump this week) | 0.5034 | **0.995** | 0.20% |
| previous week (563 c / 264 d) | 0.4689 | 1.045 | 0.28% |
| 4-week pooled, 08-22…09-12 | 0.5100 | **0.985** | 0.01% |
| 8-week pooled, de-dumped | 0.5149 | 0.980 | 0.22% |

At r = 1 exactly the check collapses to the **PMF-independent** identity
(reported d/c) · (ρ_c/ρ_d) / p_bench − 1, which reads **+0.9%** (current week), **−6.0%** (previous
week), **+2.2%** (4-week pooled) and **+3.2%** (8-week pooled de-dumped) — all within ±6%, against a
spread of −8.0% to +3.2% last run. The minimax r over the two main variants is **0.989** with a
**0.71%** worst residual, and it is published (§4).

*p_bench sensitivity, new this run*, because p_bench moved 0.400 → 0.390 upstream:

| p_bench | best r, current week | best r, 4-week pooled |
|---|---|---|
| 0.380 | 0.975 | 0.970 |
| **0.390 (adopted, held from last run)** | **0.995** | **0.985** |
| 0.400 (the value *this model* used last run) | 1.010 | 1.000 |
| 0.410 | 1.030 | 1.020 |

So roughly **±0.010 of p_bench moves r by ∓0.015–0.020**. p_bench itself did *not* move upstream
this week — but *this model's* input did, 0.400 → 0.390, because last run it was carrying a
mismatched pair (§1.1). Roughly **half** of the published r move (0.980 → 0.989) is therefore an
input-alignment effect and only the other half is new outbreak data. That is stated explicitly
rather than folded into the "evidence" column of §9.

**(e) Sensitivity of the published fractions to r:**

| r | C₀ cases | C₁ cases | C₀ deaths | C₁ deaths | M_c | M_d | N_true cases | N_true deaths |
|---|---|---|---|---|---|---|---|---|
| 0.90 | 0.062 | 0.354 | 0.104 | 0.432 | 1.193 | 1.222 | 837 | 321 |
| 0.95 | 0.061 | 0.353 | 0.103 | 0.431 | 1.086 | 1.097 | 919 | 358 |
| 0.98 | 0.061 | 0.353 | 0.102 | 0.431 | 1.031 | 1.035 | 968 | 380 |
| **0.989** | **0.061** | **0.352** | **0.101** | **0.430** | 1.016 | 1.017 | **983** | **386** |
| 1.02 | 0.060 | 0.352 | 0.101 | 0.430 | 0.967 | 0.962 | 1032 | 408 |
| 1.05 | 0.059 | 0.351 | 0.100 | 0.429 | 0.924 | 0.915 | 1080 | 429 |

C₀ moves by **0.003** (cases) and **0.004** (deaths) across r ∈ [0.90, 1.05] while N_true moves by
~29%. **The published fractions are robust to r; the implied counts of §7 are not.**

**(f) Own-week share of the current report, and the external shape check.** At r = 0.989 the
steady-state share of a report week's total belonging to its *own* occurrence week is q₀/M =
**0.100** for cases and **0.131** for deaths. So of the 596 cases reported in the week ending
2026-09-12, only ~**60** are current-cohort and ~**536** are late reports of earlier weeks; of the
300 deaths, ~**39** are current-cohort and ~**261** are late. This is `unreported_this_week ≈ 0.94`
seen from the other side, and it is why a *rising* report-date series is only weak evidence that the
current cohort is large.

The external anchor (Mellor et al. 2025, §1.2) is a UKHSA norovirus specimen-date stream whose delay
distribution shows "few reports on d=0, a peak at 1-2 days and most reports within 7 days" and where
still "approximately 20% of the data are revisions (cases added the following week)". Two readings,
both of which support the spec here: qualitatively, the **shape** assumed (small q₀, most mass at
+1) is the shape measured there; quantitatively, a stream with a 1–2-**day** modal delay still loses
a fifth of each week to next-week revision, so a DRC EVD stream with a 9.6-**day** mean delay must
lose much more than that — which makes horizon-0 ≈ 0.94 unsurprising and would make any spec placing
it near 0.2 untenable. It is a **floor on lateness, not a target**, and no parameter is set from it.

---

## 6. Uganda specifics — seven weeks frozen

Uganda's *epidemiological* delay is short: a case would arise among traced contacts (831 listed, 821
through 21-day follow-up, 3525 persons tested, 594/604 alerts verified), so onset→confirmation is
~5 d. The binding constraint is the **publication cut-off**, and it has got worse again.

1. **`unreported_this_week` → ~1.** The last Uganda publication is as-of 2026-07-28, **forty days
   before the cohort week even starts**. No report was published inside the week ending 2026-09-12,
   so *by construction* none of that week's occurrences could appear in it. The published **0.994**
   is the floor of §4.2, and its 0.994–0.995 interval is intentionally tight because the underlying
   fact is observed rather than modelled — this is the one place in the file where a near-degenerate
   interval is the honest answer.
2. **The +1/+2 split remains stable.** With the last refresh at day −40 and G₁ truncated at 49 d,
   the median first refresh sits at **day 16.7**, inside week +2 (days 14–20). So `late_+1` remains
   at the 0.002 minimum step and `late_+2` carries **0.688** (cases) / **0.534** (deaths). Read this
   as "the first refresh is, at the median, likely to land in week +2", not as a change in evidence:
   the 90% interval on `late_+1` still spans 0.002–0.755 (cases) and that width is the honest
   representation.
3. `still_unreported_+4` edges up 0.124 → **0.133** (cases) and 0.176 → **0.190** (deaths), because
   the stall lengthened by another week while the imported permanent tail did not change.

**Caveat on the cohort.** Last case 2026-06-21 — **86 days** ago; four complete zero epi weeks
observed and six more with no data; 0 active contacts; 0 admissions; 18/20 recovered; the **42-day
countdown completed 2026-08-02**, five weeks before this cohort week began. The true Uganda cohort
for this week is almost certainly **zero**, so these rows are a conditional profile with implied
late counts ≈ 0.

---

## 7. Results and implied counts

| country | metric | unreported_this_week (median) | 50% | 90% | late +1 / +2 / +3 / +4 | still +1 / +2 / +3 / +4 |
|---|---|---|---|---|---|---|
| DRC | cases | **0.940** | 0.920–0.957 | 0.884–0.975 | 0.290 / 0.151 / 0.049 / 0.023 | 0.650 / 0.499 / 0.450 / **0.427** |
| DRC | deaths | **0.898** | 0.864–0.926 | 0.808–0.958 | 0.326 / 0.147 / 0.081 / 0.050 | 0.572 / 0.425 / 0.344 / **0.294** |
| Uganda | cases | **0.994** | 0.994–0.995 | 0.994–0.995 | 0.002 / 0.688 / 0.126 / 0.045 | 0.992 / 0.304 / 0.178 / **0.133** |
| Uganda | deaths | **0.994** | 0.994–0.995 | 0.994–0.995 | 0.002 / 0.534 / 0.179 / 0.089 | 0.992 / 0.458 / 0.279 / **0.190** |

The **recoverable** share of the missing mass — Σ late(+1..+4) — is **0.513** (DRC cases),
**0.604** (DRC deaths), **0.861** (Uganda cases) and **0.804** (Uganda deaths) of the week's true
cohort. For DRC cases slightly over half of what is missing today comes back within four weeks; for
DRC deaths ~67% does; for Uganda the recoverable share dominates because its residual is almost
entirely the (small) permanent tail plus publication risk.

Coherence holds exactly for all four: Σ late(+1..+4) + still(+4) = unreported_this_week, and
still(+k) = unreported − Σ_{j≤k} late(+j), with still non-increasing
(`scripts/late_reporting_selfcheck_2026-09-15.py`: all 36 rows pass, and the header and
(country, metric, quantity, horizon) row order are identical to the 2026-09-08 file).

### Implied counts (context only — the CSV carries fractions)

Cohort-week report-date flow: **596 cases** and **300 deaths**, both read straight off the daily
file with **both boundaries and all seven interior days observed** — no repair, no completion, no
bracket, for a second consecutive week. No batch dump was detected inside the cohort week (nor in
the 52 days before it) for either metric, so there is no de-dumped variant. Dividing by M
(r = 0.989: M_c = 1.016, M_d = 1.017) and by (1 − w_never):

* **DRC cases:** N_true(week ending 2026-09-12) ≈ **977** (596 / 1.016 / 0.601). Of these only
  ~**59** were in the 2026-09-12 sitrep N°121; ~**283** arrive by 09-19, ~**148** by 09-26, ~**48**
  by 10-03, ~**22** by 10-10; ~**417** still missing at +4, of which ~**390** permanently. So
  roughly **501 late case reports attributable to this one week alone** will surface in the INSP
  sitreps for the weeks ending 09-19 → 10-10, on top of those weeks' own on-time flow. Across
  r ∈ [0.90, 1.05] this cohort spans **837–1080**, so treat the level as soft.
* **DRC deaths:** N_true ≈ **382** (300 / 1.017 / 0.772). ~**39** on time; late
  ~**125 / 56 / 31 / 19** = about **231 late death reports** over the four weeks; ~**112** still
  missing at +4, ~**87** permanently.
  Cross-check on the true cohort: 382/977 = **0.392** against 0.390 · 0.989^(−9/7) = **0.396** — a
  **1.0%** gap, against 10.8% last run. That is the single clearest sign that the death and case
  channels are consistent again: last run's gap was the current-week residual seen at a published r
  far from the current-week optimum; this run the optimum and the published r are 0.003 apart.
  (The resolved-outcome 0.672 of §3.5 is the CFR among **ascertained** cases and must not be applied
  to the true cohort.)
* **Week-on-week level.** Under *this* single spec the previous week's cohort re-reads as
  563/1.016/0.601 ≈ **922** cases and 264/1.017/0.772 ≈ **336** deaths, so the crude cohort ratio is
  **1.059** (cases) / **1.136** (deaths). The de-dumped fitted occurrence curves say 0.94–0.99
  (cases) and 0.85–0.87 (deaths) on the 7–9-week windows, the deconvolution 1.03–1.05, and the
  pooled CFR triangulation 0.980–0.995. Treat all count arithmetic here as far softer than the CSV,
  and read it alongside the count-forecast and turning-point outputs.
* **Uganda:** cohort ≈ 0 for both metrics; implied late counts ≈ 0.

**How fast each backfills.** Against the *recoverable* mass, **DRC cases recover 86% of it within
two weeks** (0.290 + 0.151 = 0.441 of 0.513) — a fast 1–2-week lab catch-up riding on a thin
3–4-week retrospective tail, consistent with Tang et al.'s finding that revision dynamics are
sharpest "particularly in early reporting stages" — but 0.427 of the cohort is still missing at +4,
most of it permanently. **DRC deaths recover 78% by +2** (0.473 of 0.604) and carry visibly more
mass at +3/+4 (0.081 / 0.050 vs 0.049 / 0.023 for cases), yet leave a *smaller* residual (0.294),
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
| DRC cases | **0.427** | 0.399 | 0.028 |
| DRC deaths | **0.294** | 0.228 | 0.066 |
| Uganda cases | **0.133** | 0.079 | 0.054 |
| Uganda deaths | **0.190** | 0.047 | 0.143 |

The permanent column is **not estimated here** — it is the dedicated undercount estimator's in-repo
output (§1.1, `forecasts/underreporting/2026-09-15_full.csv`, same date), imported so the two
forecasts join up. In every case `still_unreported_+4 > permanent`, as it must be: the residual at
four weeks is the permanent loss *plus* whatever is still in the pipeline. The pipeline-beyond-+4
term is essentially unchanged for both DRC metrics (cases 0.030 → **0.028**, deaths 0.067 →
**0.066**).

Two consequences for whoever combines these outputs:

1. **Do not add the two files' numbers together.** `still_unreported_+4` already *contains* the
   permanent undercount; the marginal information this file adds over the undercount estimator is
   the 0.513 / 0.602 recoverable share and its weekly shape.
2. **The permanent input is same-date this run**, so no staleness inflation was applied and the
   bridge is exact up to Beta-draw skew (the realised medians sit a little below the imported ones —
   0.399 vs 0.403 for DRC cases, 0.228 vs 0.236 for deaths — purely because a right-skewed Beta's
   draws have a lower median than its mean). The only residual mismatch is the 2-day anchor gap
   (that estimator anchors at 2026-09-10, this one at 2026-09-12; §1.1).

---

## 9. Material revisions vs the 2026-09-08 run

| quantity | 2026-09-08 | 2026-09-15 | driver |
|---|---|---|---|
| current_week_ending | 2026-09-05 | **2026-09-12** | grid advanced one week |
| anchor (DRC / Uganda) | 09-05 / 07-28 | **09-12 / 07-28** | 7 new DRC sitrep-days; **no** new Uganda snapshot. Anchor again coincides with the horizon-0 report (N°121) |
| data repairs | none | **none — zero monotonicity and zero ordering violations across all 114 rows** | second consecutive clean series |
| **new data-quality event** | — | **the 09-12 grid scrape offered `recovered = 7`; the pipeline rejected it** | recoveries stop at 1671 (09-10); the resolved-outcome CFR is **not computable** this week. A lost measurement, not a repair |
| cohort-week observability | 7/7 genuine days, both metrics | **7/7 genuine days, both metrics** (second consecutive) | leading-edge scrape quality |
| prior-week figures | — | **every daily cell and weekly total tested is unchanged** | first run in the series with no revisions at all to check |
| **revision-triangle step** | 16 restatements, 9 back-fills | **0 restatements, 0 back-fills** (7 new leading-edge rows only) | first perfectly clean vintage step of the series (§3.7) |
| weekly flow (cases / deaths) | 563 / 264 | **596 / 300** | ratios 1.059 / 1.136 — both metrics up, same direction |
| case CV / death CV (7/7 genuine) | 0.169 / **0.278** | **0.104 / 0.121** | series-minimum case dispersion; the death lumpiness spike fully reverted |
| measured lumpy backfill (4 wk) | 0.0% / 0.0%, last dump 45 d before week end | **0.0% / 0.0%, last dump 52 d before week end**; largest cohort-week day only 1.15× (cases) / 1.31× (deaths) trailing median | second consecutive null result, now with an explicit near-miss table |
| isolation stock / confirmations | 1.507 → 1.444 | **1.444 → 1.384** | second consecutive fall — now a weak pro-shortening signal, not merely a removed brake |
| weekly d:c / 4-week pooled d:c | 0.4689 / 0.5260 | **0.5034 / 0.5100** | the weekly ratio rebounded (last week's 0.4689 was a one-week low); the pool fell on window composition |
| apparent-CFR drift | −0.00016/day | **+0.00027/day** | three consecutive readings within ±0.0004/day: drift has stopped, not reversed |
| **p_bench / p_obs / ρ_d source** | 0.400 / 0.511 / 0.761, a **mismatched** pair carried from `reasoning/2026-09-01_underreporting-full.md` | **0.390 / 0.5066 / 0.764, all same-date** from `reasoning/2026-09-15_underreporting-full.md` and `forecasts/underreporting/2026-09-15_full.csv` | first run in the series with every CFR input same-date; §5d quantifies that ~half of this run's r move is this input alignment, not new outbreak data |
| within-week growth r | 0.980 (0.86–1.12), *chosen against* a minimax of 1.016 (worst residual 5.68%) | **0.989 (0.87–1.12) = the strict minimax** (worst residual **0.71%**) | the CFR variant optima converged (0.995 / 0.985 / 0.980) once the current week's d:c rebounded; PMF-independent residuals now all within ±6% |
| DRC cases w_slow / μ₁ / μ₂ | 0.155 / 7.2 / 24.0 (sd 0.070, μ₁ 90% 5.6–9.6) | **0.145 / 7.2 / 24.0** (sd **0.065**, μ₁ 90% **5.7–9.3**) | series-minimum CV 0.104; 52 days without a dump; isolation ratio easing twice; a perfectly clean vintage step. Brakes: `under_investigation` dead 41 d; 9.64 d is already 1.4–2.3 d under the DRC EVD benchmarks |
| DRC deaths w_slow / sd | 0.395 / **0.105** | **0.390 / 0.100** | the CV spike that forced last run's widening has been withdrawn (0.278 → 0.121); 4-week pooled d:c fell again. Brakes on the mean: weekly d:c rebounded, drift turned back positive, resolved CFR uncomputable, a death batch 52 d overdue |
| implied mean delay, cases / deaths | 9.8 / 11.1 d | **9.6 / 11.0 d** | both channels shortened slightly; the death−case gap widened 1.32 → 1.40 d |
| **true-cohort CFR cross-check** | 0.366 vs 0.410 = **−10.8%** | **0.392 vs 0.396 = −1.0%** | the case and death channels are mutually consistent again at the published r |
| Uganda cut-off model | G₁ > 42 d, gap median 25 d, last refresh day −33, s = 0.40 | **G₁ > 49 d, gap median 29 d (90% 17–49), last refresh day −40, s = 0.38** | seventh frozen scrape, "Updated 49 days ago", not one field moved. Median first refresh day 15.6 → **16.7**, still inside week +2 |
| w_never source | `underreporting/2026-09-08_full.csv` (same date, DRC anchor 09-05 = that run's anchor) | **`underreporting/2026-09-15_full.csv` (same date**, DRC anchor **09-10** vs this run's 09-12; Uganda anchor identical) | no staleness inflation; DRC deaths 0.239 → **0.236**, Uganda deaths 0.079 → **0.078**, cases unchanged |
| DRC cases unreported_this_week | 0.941 | **0.940** | a marginally shorter case delay; the permanent tail unchanged |
| DRC cases 90% band | 0.883–0.976 | **0.884–0.975** | tightened case priors, and no staleness inflation on the imported tail |
| DRC deaths unreported_this_week | 0.899 | **0.898** | marginally shorter death delay, marginally smaller permanent tail |
| Uganda cases / deaths unreported | 0.994 / 0.994 | **0.994 / 0.994** | still no report inside the cohort week (floor) |
| DRC cases / deaths still_+4 | 0.429 / 0.298 | **0.427 / 0.294** | both down; deaths more, on a smaller imported permanent tail |
| recoverable share, DRC cases / deaths | 0.512 / 0.601 | **0.513 / 0.604** | essentially flat on cases; slightly more of the missing death mass is recoverable |
| Uganda still_+4, cases / deaths | 0.124 / 0.176 | **0.133 / 0.190** | seven more days of stall |
| new machinery | git-vintage revision triangle + chain-ladder test | **cohort-week near-miss table for the dump detector; metadata offered-vs-kept mis-parse audit; p_bench sensitivity block; a byte-level schema/row-order contract in the self-check** | §3.3, §1.1, §5d, §1.3 |
| Monte-Carlo draws / seed | 400k / 20260908 | 400k / **20260915** | — |
| new source | Johnson et al. (baselinenowcast) | **Mellor J, Tang ML, Finch E, et al. (2025)**, PLoS Comput Biol 21(2):e1012849 | the first *published magnitude* for the assumed delay shape (~20% of each week is next-week revision on a 1–2-day-modal stream), used as a floor on lateness in §5f |

**The substantive change this week is, again, a measurement rather than a signal.** The medians
moved by at most 0.002 on either DRC metric. What changed is that the cohort week is fully observed
for a second time, the vintage step is perfectly clean, the case dispersion hit a series minimum,
the death lumpiness spike reverted, the r-variants converged enough for the strict minimax to be
publishable, and the true-cohort CFR cross-check closed from −10.8% to −1.0%. That justifies
tightening both case priors while nudging the mean down, and **re-narrowing** the death prior that
was widened last week — which is why the case-side 90% band narrows again, 0.883–0.976 →
**0.884–0.975**. One further improvement is bookkeeping rather than epidemiology: every CFR input
(ρ_c, ρ_d, p_bench, p_obs) and the imported permanent tail are now **same-date**, where last run's
benchmark pair was carried from a week earlier and did not match the reporting rates it was used
with.

---

## 10. Main uncertainties

1. **Still no reference-time reporting triangle.** §3.7 shows the repository *does* contain a
   triangle — but indexed by data **vintage**, not by onset/death date, and its chain-ladder
   development factors are exactly 1.000 because the underlying counter is cumulative. So it proves
   the structural assumption (published weekly totals never grow retrospectively) and simultaneously
   proves that the report-date series carries **no direct information about occurrence-date
   completeness**. The delay PMF therefore still cannot be *estimated*, only constrained
   (literature shape + §3 arithmetic + §5 checks). This remains the single largest source of
   uncertainty and is why the 90% interval on DRC cases spans 0.882–0.976.
2. **The case channel is now pinned by a literature floor, not by in-repo evidence.** Every
   in-repo diagnostic moved in the shortening direction this week (CV 0.104, 52 dumpless days,
   isolation ratio easing, a clean vintage step), and the reason `w₂` was cut by only 0.010 is that
   **9.64 d already sits 1.4–2.3 d below the three mature-response DRC EVD benchmarks**. If those
   benchmarks are the wrong comparator for a daily-publishing national system, this run is
   understating the case backfill speed and overstating horizon 0 by perhaps 0.005–0.010. If they
   are right, there is essentially no room left to shorten.
3. **About half of this run's r move is input alignment, not epidemiology.** Last run this model
   used p_bench = 0.400 / p_obs = 0.511 carried from the 2026-09-01 undercount write-up because the
   matching one did not exist; this run uses the same-date 0.390 / 0.5066. That change alone shifts
   the CFR-triangulation optima by ~0.015–0.020 (§5d). The published r rose anyway because the d:c
   rebound pushed harder the other way — but the two effects should not be conflated, and if
   p_bench moves again the r reads will move with it. §5e shows this moves C₀ by ~0.003 and the
   implied counts by ~29%, so the CSV is safe and §7's levels are not.
4. **The biggest pipeline gauge is still unreadable.** `national_suspected_cases_under_investigation`
   has had no value since 2026-08-05 (41 days). The isolation stock is the only visible pending-pool
   measure; it is choppy, it is now missing its last two cohort days (so the cohort mean rests on
   n = 5 against n = 7 for the comparison weeks), and it is still 38% above weekly confirmations. If
   the true pending pool is growing rather than plateauing, the case delay is longer than 9.6 d and
   horizon-0 is understated by ~0.003.
5. **The death-attribution signals now point both ways.** The CV reverted (pro-shortening) while the
   weekly d:c rebounded and the apparent-CFR drift turned back positive (anti-shortening), and the
   resolved-outcome CFR — a third, semi-independent read — could not be computed at all because of
   a single rejected mis-parse. No death batch has fired in 52 days against a historical spacing of
   roughly a fortnight, so one is arguably overdue and would argue the death tail back out. That is
   why the death mean moved by only 0.005 while its prior width did move, and why the death 90% band
   (0.808–0.958) remains the widest of the two DRC metrics.
6. **A clean vintage step is one observation, not a property of the feed.** Six earlier steps
   produced 17 restatements, every one an *assignment* correction. A value that is wrong yet still
   monotone would not be caught by any check run here, and one such value silently created and then
   destroyed a "measured" 5.0% lumpy-backfill share across two runs. Treat any single week's dump
   and dispersion statistics as provisional for at least one vintage — including this week's
   series-minimum CV of 0.104.
7. **Uganda's rows are conditional, and the condition is almost certainly false.** The cohort is
   almost certainly zero (86 days since the last case; the 42-day countdown completed 2026-08-02).
   The responsiveness prior s = 0.38 (sd 0.28) is the least evidenced number in the file: seven
   weeks of a frozen page is real evidence about a *quiescent* channel and almost none about a
   *reactive* one. The 90% interval on `late_+1` (0.002–0.756) is where that ignorance is carried.
8. **The permanent tail is imported, not estimated here.** ~0.40 of the DRC case cohort and ~0.24
   of the death cohort in this file's `still_unreported_+4` is another model's output, with its own
   assumptions (chiefly p_bench = Beta(0.390, 0.068)). It is same-date this run, so the §8 bridge is
   exact up to Beta-draw skew — but its DRC anchor is 2026-09-10 against this run's 2026-09-12, so
   the two models are not reading the leading edge identically. If p_bench is wrong,
   `unreported_this_week` moves roughly in proportion to (1 − w_never).
