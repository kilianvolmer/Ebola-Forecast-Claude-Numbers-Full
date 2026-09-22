# Reporting-delay / backfill nowcast — 2026 Bundibugyo EVD outbreak (DRC, Uganda)

**forecast_date:** 2026-09-22
**current_week_ending:** 2026-09-19 (MMWR-style epi week, Sun 2026-09-13 → Sat 2026-09-19)
**anchor_date:** DRC 2026-09-18 · Uganda 2026-07-28
**Output CSV:** `forecasts/future_underreporting/2026-09-22_full.csv` (36 rows = 18 per country)
**Prior run:** `reasoning/2026-09-15_future-underreporting-full.md` /
`forecasts/future_underreporting/2026-09-15_full.csv` — used as a prior, revisions itemised in §9.

> **What this is.** A nowcast of *recoverable* reporting delay for the **most recent week's
> occurrence cohort**: of the cases (deaths) that truly occurred in the week ending
> **2026-09-19**, what fraction was **not** in that week's report, and how that missing mass
> arrives as **late reports** over the following four weeks. It is **not** a four-week count
> forecast, and it is **not** the permanent undercount — see §8.

**Headline — the measurement position deteriorated and the pipeline signal reversed.** Three
things changed together this week and they all point the same way. (i) The cohort week is the
**first right-truncated cohort week since the 2026-08-11 run**: the DRC feed stops at **2026-09-18**,
so Sat 2026-09-19 is missing and the week is **6/7 observed** (§2, §3.1). (ii) The reported flow
**fell hard** — per-day cases 85.1 → **69.0** (ratio 0.811), per-day deaths 42.9 → **33.5** (0.781)
(§3.1). (iii) Simultaneously the only readable pipeline gauge **jumped to a series high**: the four
cohort-week isolation-stock readings (905, 938, 930, 905) are **all above every reading ever
recorded before this week**, and stock ÷ weekly confirmations went **1.507 → 1.444 → 1.384 →
1.904**, reversing two consecutive falls (§3.4). A pending pool rising while output falls is the
signature of a **throughput-limited confirmation pipeline**, not of a purely falling incidence —
which lengthens the delay rather than shortening it. Last run cut the case channel on the strength
of a series-minimum dispersion statistic; **that cut is now partly reversed** (case `w_slow`
0.145 → **0.160**, μ₁ 7.2 → **7.5 d**, implied mean delay 9.64 → **10.14 d**) and
`unreported_this_week` for DRC cases rises **0.940 → 0.948**. The death channel, whose own
diagnostics improved (CV at a series minimum **0.094**, apparent-CFR drift **+0.00003/day**,
resolved-outcome CFR computable again), moves much less: 0.898 → **0.911**, almost all of it the
shared pipeline brake.

---

## 1. Sources

### 1.1 Outbreak data — repository only (no current-outbreak figures taken from the web)

| File | Content used | Provenance |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC daily cumulative confirmed cases / confirmed deaths / recovered / suspected / suspected-in-isolation / suspected-under-investigation, 2026-05-14 → **2026-09-18** (**120 rows**, 6 more than last run). Cohort-week opening boundary observed (cases **7200**, deaths **3475** at 2026-09-12); **closing boundary 2026-09-19 is NOT in the feed** — the last row is 2026-09-18 (cases **7614**, deaths **3676**). Recoveries stop at **1798 (09-16)**, isolation at **905 (09-16)** | INSP DRC sitreps, mirrored at `https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/` |
| `data/processed/DRC_numerical_data_daily_metadata.json` | GitHub mirror `latest_date` **2026-09-16** for cases (7475), deaths (3605), recoveries (1798) and isolation (905) — the mirror lags the primary source by **2 days** again. `insp_gap_fallbacks` / `insp_fallback` record direct INSP grid scrapes for **2026-09-14 = N°123** (<https://insp.cd/sitrep-n123-mvebdb-14-09-2026/>), **2026-09-17 = N°126** (<https://insp.cd/sitrep-n126-mvebdb-17-09-2026/>) and **2026-09-18 = N°127** (<https://insp.cd/sitrep-n127-mvebdb-18-09-2026/>, PDF `SitRep_MVEBDB_127_18_09_2026.pdf`), the last of which is this run's **anchor**. There is **no record of any sitrep dated 2026-09-19, 09-20 or 09-21**, although the numbering implies N°128 would fall on 09-19 (§3.6). `national_cumulative_suspected_cases` / `..._under_investigation` still stop at **2026-08-04/05**, `..._suspected_deaths` at **2026-07-11** | same |
| `data/processed/outdated_INSP_reports.csv` | Log of INSP sitreps superseded by revised re-issues. **Still 3 entries, latest `moved_at` 2026-07-28** — unchanged for an **eighth** consecutive week, i.e. no INSP sitrep has been re-issued in revised form | same |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new / cumulative confirmed cases, 2026-05-15 → **2026-07-28** (66 rows, **unchanged for an eighth run**); cumulative **20**; last day with a new case **2026-06-21** | Uganda MoH EVD dashboard |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Still only **two** snapshots (2026-07-21, 2026-07-28); cases 20, deaths 2, recoveries 18, admissions 0, active contacts 0, contacts listed 831, 21-day follow-up completed 821, imported 15, **local 5**, alerts 604 / verified 594, persons tested 3525. **Not one field moved, for a third consecutive week** | same |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | `dashboard_as_of_date` = **2026-07-28** (unchanged), `dashboard_updated_relative` = **"Updated 56 days ago"** (was 49) — the **only** byte that changed in the whole Uganda tree this week; `case_series_end` = 2026-07-28, `case_series_rows` = 66 | same |
| **git history of** `data/processed/DRC_numerical_data_daily.csv` | **Nine weekly vintages** of the same file (the "Sync processed from kilianvolmer/Ebola-Data-Claude" commits, as-of 2026-07-28 / 08-04 / 08-11 / 08-18 / 08-25 / 09-01 / 09-08 / 09-15 / **09-22**, the newest being `85df310`). Used as a **revision triangle** — §3.7 | same file, earlier states |

#### Data-quality: no repairs needed, one rejected mis-parse *repeated*, and one genuinely missing day

For a third consecutive run the series needs **no column repairs**. Over the whole 120-row series
the validation block finds:

* **0 monotonicity violations** on cumulative cases, deaths and recoveries;
* **0 violations of `cases > deaths > recovered`** on any row where the relevant pair is present;
* daily-cell coverage over 2026-08-01 → 2026-09-18 (49 days) of **48/49** for cases, **48/49** for
  deaths (the single hole is **2026-08-05**, a row that carries only suspected-case fields),
  **39/49** for recoveries and **43/49** for isolation;
* the 8 calendar days with no row at all (05-15, 05-16, 06-12, 06-26, 06-28, 07-16, 07-28, 07-29)
  are all **before August**.

**The `recovered = 7` mis-parse repeated, and was rejected again.** Last run the 2026-09-12 grid
scrape (N°121) offered `national_cumulative_recovered_cases = 7` and the pipeline did not write it.
The **same pathology recurred on 2026-09-17 (N°126)**: offered `{cases 7541, deaths 3639,
recovered 7}`, kept `{cases 7541, deaths 3639}`. So it is a recurring parser failure mode on that
one field, not a one-off. Consequence: recoveries stop at **1798 (2026-09-16)** — but unlike last
week that is late enough for the **resolved-outcome CFR to be computable again** (§3.5). Both
metrics that matter here are unaffected on every day the feed covers.

**The genuinely missing day.** There is **no row for 2026-09-19** and no metadata trace of a sitrep
for it. The cohort week therefore closes one day short in the data. This is handled explicitly
rather than papered over (§2, §3.1) and is the single most important structural difference between
this run and the last two.

**One further in-repo input, for the permanent tail only.** The dedicated permanent-undercount
estimator's newest output, `forecasts/underreporting/2026-09-15_full.csv`
(`quantity = underreporting_rate`). **There is no 2026-09-22 file**, so for the first time in this
series the permanent tail is **one week stale**, and its DRC anchor (**2026-09-10**) is **8 days**
behind this run's anchor (2026-09-18). Uganda's anchor in that file (**2026-07-28**) is *identical*
to this run's, and no Uganda datum has moved, so no staleness applies on that side.

| | permanent never-captured fraction | 50% | 90% |
|---|---|---|---|
| DRC cases | **0.403** | 0.329–0.477 | 0.218–0.578 |
| DRC deaths | **0.236** | 0.179–0.300 | 0.112–0.404 |
| Uganda cases | **0.101** | 0.054–0.167 | 0.016–0.291 |
| Uganda deaths | **0.078** | 0.037–0.147 | 0.010–0.298 |

These medians are adopted verbatim as this model's `w_never`, with Beta sd matched as
(hi90 − lo90)/3.29 and then **inflated ×1.12 for the two DRC metrics only** (one week of staleness
plus the 8-day anchor gap): DRC cases sd 0.109 → **0.123**, DRC deaths 0.089 → **0.099**; Uganda sd
left at 0.084 / 0.088. The medians are *not* moved — there is no in-repo evidence this week that
bears on permanent ascertainment, only on timing. The consequence is that the §8 bridge is
**approximate this run** rather than exact.

The same file supplies the reporting rates used in the CFR cross-check of §5d, **ρ_c = 0.597** and
**ρ_d = 0.764**, and `reasoning/2026-09-15_underreporting-full.md` supplies **p_bench = Beta(mean
0.390, sd 0.068)** and the delay-adjusted CFR among ascertained cases **p_obs = 0.5066**. Those four
were mutually consistent and same-date at last run and are carried unchanged; they are now one week
old, which §5d quantifies (±0.010 of p_bench moves the CFR-implied `r` by ∓0.018–0.019).

### 1.2 Method and delay-shape literature (web)

Nowcasting / right-truncation method:

* **Tang ML, McFarlane IS, Overton CE, Hani E, Saliba V, Hughes GJ, Crook P, Ward T, Mellor J
  (2025).** *Nowcasting cases and trends during the measles 2023/24 outbreak in England.*
  **J Infect** 91:106569. doi:10.1016/j.jinf.2025.106569, **PMID 40782889** (**NEW this run**,
  abstract retrieved 2026-09-22 via the Europe PMC REST API). Verbatim: "Lags from symptom onset to
  test results made laboratory-confirmed case data inherently retrospective rather than real-time.
  **Reporting lags varied by measles prevalence and testing purpose.** Nowcasting models can predict
  future backfilling of reported cases and estimate recent trends." This is the published warrant
  for the central judgement of this run: the reporting-delay distribution is **not stationary**, and
  it moves with laboratory load. It is what licenses *lengthening* μ₁ on a pipeline-congestion
  signal (§3.4) rather than treating the delay as a fixed property of the feed. Their model is "a
  generalised additive model accounting for reporting delays, location, and day-of-week effects in
  line-list data by symptom onset date" — the day-of-week term is also why §3.1 completes the
  missing Saturday with a DOW-weighted factor rather than a flat 7/6.
* **Tariq A, Yan P, Bleichrodt A, Chowell G (2025).** *Nowcast-It: A Practical Toolbox for
  Real-Time Adjustment of Reporting Delays in Epidemic Surveillance.* **Viruses** 17(12):1598.
  doi:10.3390/v17121598, PMID 41472268 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/>
  (**abstract re-verified 2026-09-22** via Europe PMC). Verbatim: "we introduce a practical
  nowcasting approach grounded in survival analysis and actuarial science, **explicitly allowing for
  non-stationarity in reporting delay patterns** to better capture real-world variability",
  demonstrated on "publicly available weekly Ebola case data from the Democratic Republic of Congo".
  Non-stationarity is handled by a delay window *m* of "the most recent '*m*' weeks … that we
  believe the reporting practice has been reasonably stable"; **m = 7** was selected for the 2019
  DRC-Ebola data. This is why §5a fits **7-, 9- and 12-week** windows and why the delay parameters
  are allowed to move each run — including *upward*.
* **Johnson KE, Tang ML, Tyszka E, et al.** *Baseline nowcasting methods for handling delays in
  epidemiological data.* **Wellcome Open Res** 10:614. doi:10.12688/wellcomeopenres.25027.2 —
  <https://pmc.ncbi.nlm.nih.gov/articles/PMC13005074/> (**abstract re-verified 2026-09-22**).
  Verbatim: "reporting delays can create downward bias in the latest data"; their method "improved
  estimates compared to unadjusted data across all case studies". The chain-ladder machinery it
  documents is what §3.7 applies to the only triangle the repository contains. Supporting package
  documentation: <https://baselinenowcast.epinowcast.org/reference/reporting_triangle-class.html>
  (rows "Reference dates", columns "Delays (0, 1, 2, …)"), carried.
* **Mellor J, Tang ML, Finch E, et al. (2025).** *An application of nowcasting methods: Cases of
  norovirus during the winter 2023/2024 in England.* **PLoS Comput Biol** 21(2):e1012849.
  doi:10.1371/journal.pcbi.1012849, PMID 39982965 (**abstract re-verified 2026-09-22**). Verbatim:
  "Diagnostic test reporting of norovirus is often delayed, resulting in **incomplete data for
  real-time surveillance**"; and from the paper, "In real-time, cases n_t,d cannot exist when
  d>T−t which introduces a right truncation", "The distribution of *d* shows few reports on d=0, a
  peak at 1-2 days and most reports within 7 days", and "Across each week approximately 20% of the
  data are revisions (cases added the following week)." Used in §5f as a **floor on lateness, not a
  target**.
* **Charniga K, Park SW, Akhmetzhanov AR, Cori A, Dushoff J, Funk S, Gostic KM, Linton NM, Lison A,
  Overton CE, Pulliam JRC, Ward T, Cauchemez S, Abbott S (2024).** *Best practices for estimating
  and reporting epidemiological delay distributions…* **arXiv:2405.08841** —
  <https://arxiv.org/abs/2405.08841> (carried). Verbatim: "delays are often right truncated when
  being estimated in real time (not all events that have occurred have been observed yet)"; and
  "during a rapidly growing or declining outbreak, overrepresentation or underrepresentation,
  respectively, of recently infected cases in the data can lead to bias in estimates." Why the
  within-week growth `r` is carried explicitly through the PMF — and why it matters more than usual
  this week, with the reported flow down ~20%.
* **Beesley LJ, Osthus D, Del Valle SY (2022).** *Addressing delayed case reporting in infectious
  disease forecast modeling.* **PLoS Comput Biol** 18:e1010115. doi:10.1371/journal.pcbi.1010115,
  PMID 35658007 (**abstract re-verified 2026-09-22**). Verbatim: "Due to delays in case reporting,
  however, forecasting models may often underestimate the current and future disease burden." The
  argument it supports here — do not extrapolate a short run of movement in an indirectly identified
  parameter — is why the case `w_slow` is moved back only **+0.015** and not all the way to its
  pre-2026-09-15 value.
* **Tang J, Rumack A, Wilder B, Rosenfeld R (2025).** *Real-time forecasting of data revisions in
  epidemic surveillance streams.* **PLoS Comput Biol** 21(11):e1013709.
  doi:10.1371/journal.pcbi.1013709, PMID 41264651 (**abstract re-verified 2026-09-22**). Verbatim:
  "Epidemic data streams undergo frequent revisions due to reporting delays ('backfill') and other
  factors", and Delphi-RF "delivers accurate revision forecasts, particularly in early reporting
  stages" — external support for a fast 1–2-week catch-up plus a thinner multi-week tail.
* Höhle M, an der Heiden M (2014). *Bayesian nowcasting during the STEC O104:H4 outbreak in
  Germany, 2011.* **Biometrics** 70(4):993–1002. doi:10.1111/biom.12194. *(carried)*
* McGough SF, Johansson MA, Lipsitch M, Menzies NA (2020). *Nowcasting by Bayesian Smoothing.*
  **PLoS Comput Biol** 16(4):e1007735. doi:10.1371/journal.pcbi.1007735. Delay-probability vector
  β_d over a reporting triangle; occurred-but-not-yet-reported estimated as N_t = Σ_d n_{t,d}.
  **This is the structure adopted here**, with β_d supplied from literature + in-repo calibration
  rather than learned from a reference-time triangle (§10.1). *(carried)*
* Günther F, Bender A, Katz K, Küchenhoff H, Höhle M (2021). *Nowcasting the COVID-19 pandemic in
  Bavaria.* **Biometrical Journal** 63(3):490–502. doi:10.1002/bimj.202000112. *(carried)*

EVD reporting-delay magnitudes:

| Source | Estimate | Status |
|---|---|---|
| Akhmetzhanov AR, Lee H, Jung SM, Kayano T, Yuan B, Nishiura H (2019), *Analyzing and forecasting the Ebola incidence in North Kivu, DRC, from 2018–19 in real time*, **Epidemics** 27:123–131, doi:10.1016/j.epidem.2019.05.002, PMID 31080016 | Verbatim: "The mean reporting delay was estimated at **11.6 days (95% CI: 11.3, 11.9)** and the standard deviation was estimated to have changed from 26 November 2019 from **8.5-6.0 days**." Also, directly on point for horizon 0: "It should be remembered that the latest count of cases is likely underestimated in real time" | **re-verified verbatim 2026-09-22** via Europe PMC |
| Tariq A, Roosa K, Mizumoto K, Chowell G (2019), *Assessing reporting delays and the effective reproduction number: the Ebola epidemic in DRC, May 2018–January 2019*, **Epidemics** 26:128–133, doi:10.1016/j.epidem.2019.01.003, PMID 30880169 | Verbatim: "The average reporting delay exhibited **81.1% decline** from a mean of **17.4 weeks (95% CI 13-24.1)** in May, 2018 to **3.3 weeks (95% CI 2.7-4.2)** in September, 2018". Also verbatim, and newly load-bearing this week: "deliberate attacks on the health care workers **has hindered epidemiological surveillance activities, leading to substantial reporting delays**" — a mature DRC EVD response can and does lose throughput mid-outbreak | **re-verified verbatim 2026-09-22** via Europe PMC |
| Mizumoto K, Tariq A, Roosa K, Kong J, Yan P, Chowell G (2019), **Euro Surveill** 24(42):1900588, doi:10.2807/1560-7917.ES.2019.24.42.1900588 | "decline in the reporting delay from an average of 25.7 (CI: 17.4–36.04) days in February 2019 to **11.02 (CI: 10.28–11.8) days in September 2019**" | carried; a **full-text** figure, **not** re-verified this run — one of three corroborating magnitudes only |
| WHO Ebola Response Team (2014), **NEJM** 371:1481–95, doi:10.1056/NEJMoa1411100 | Onset→hospitalisation 5.3 → 4.3 d; hospitalisation→death 4.2 ± 6.4 d ⇒ onset→death **≈ 9 d** (τ in §5d) | citation carried; **full-text** component delays, not re-verified. τ enters only the CFR cross-check |
| Keita M, Lucaccioni H, Ilumbulumbu M, et al. (2021), *Evaluation of Early Warning, Alert and Response System for Ebola Virus Disease, DRC, 2018–2020*, **Emerg Infect Dis** 27(12):2988–2998, doi:10.3201/eid2712.210290, PMID 34808084 | Verbatim (**re-verified 2026-09-22** via Europe PMC): "194,768 alerts were received, of which 30,728 (15.8%) were validated as suspected cases", "801 confirmed and 3 probable cases were detected", "nearly all (97%) of alerts investigated within 2 hours of notification", and "The system was stable, **despite occasional disruptions** caused by political insecurity" | the 97%-in-2-hours figure supports a **short routine (component-1) pathway**; the 15.8% alert-to-suspect and ~2.6% suspect-to-confirmed ratios are the reason a large *suspected-in-isolation* stock is read as pipeline load rather than as hidden confirmed cases |
| Dalziel BD et al. (2018), **PLoS NTD** 12(1):e0006161, doi:10.1371/journal.pntd.0006161 | Sierra Leone 2014–16 district reporting rates 0.27–0.68 (Oct 2014) → ≥0.83 everywhere by Mar 2015; non-swabbed community deaths the main *permanent* loss | carried |

**Three mature-response DRC EVD benchmarks agree: 11.0 d, 11.6 d, 11.9 d.** All come from **weekly**
WHO sitreps and therefore carry up to a week of aggregation lag that does not apply to INSP's
**daily** publication, which is why the case mean delay adopted below sits beneath that band. Last
run flagged that the 9.64 d then adopted was **1.4–2.3 d** under the band and that the band, not the
in-repo evidence, had become the binding constraint. This run's **10.14 d** narrows that gap to
**0.9–1.8 d**, so the benchmark floor is no longer binding and the move is *toward* the literature,
not away from it.

**Deliberately not used.** Searches for EVD delay methods again surfaced items describing the
**current** outbreak. **None was opened and no figure or parameter in this file comes from them**;
all outbreak arithmetic traces to `data/processed/` (and, for §3.7, to earlier git states of one of
those files).

### 1.3 Scripts

Per the run instruction for this session, **only the two output files were written into the
repository**; the analysis scripts were run from the session scratchpad and are listed here for
provenance:

* `/tmp/claude-0/-home-user-Ebola-Forecast-Claude-Numbers-Full/d5441aaf-d502-5970-9473-d4933140fc7b/scratchpad/evidence.py`
  — series validation (monotonicity, ordering, coverage, calendar gaps), MMWR weekly aggregates with
  an explicit partial-week row, cohort-week per-day increments, genuine single-day dispersion, dump
  detection with the cohort-week near-miss table, pipeline stocks, CFR trajectories.
* `.../scratchpad/triangle.py` — builds the revision triangle from the **nine** git vintages of the
  daily file and reports restatements, back-fills, chain-ladder development factors and
  leading-edge cell completeness per vintage (§3.7).
* `.../scratchpad/calib.py` and `.../scratchpad/calib2.py` — day-of-week effects and the DOW-weighted
  completion of the missing Saturday; convolution fits (7/9/12-week windows, with / without / de-dumped
  variants of the partial week); NNLS Tikhonov deconvolution; log-linear daily regression; CFR
  triangulation with a minimax solve and a p_bench sensitivity block; r-sensitivity; central PMF.
* `.../scratchpad/decon_check.py` — runs the identical deconvolution on last week's series and on
  this week's, which is how the λ-stability break of §5b was established.
* `.../scratchpad/nowcast.py` — the Monte-Carlo delay model that writes the CSV (**400,000 draws,
  seed 20260922**); imports `w_never` from the newest permanent-undercount file and applies the
  staleness inflation of §1.1.
* `.../scratchpad/backfill_selfcheck_20260922.py` — CSV coherence / ordering / row-count /
  horizon-grid / enum / bridge checks, **plus a header-and-row-order contract against
  `forecasts/future_underreporting/2026-09-15_full.csv`** (**all 36 rows pass**).
* `.../scratchpad/counts.py` — §7 implied counts and the §8 bridge decomposition.

---

## 2. Frame

* **Affected countries.**
  * **DRC** — active transmission. Both reported flows turned **down** this week (§3.1), which is
    the interpretive problem the run has to solve rather than a reason to change the country set.
  * **Uganda** — retained per scope and for continuity, but it **fails an active-transmission test
    decisively**: no confirmed case since **2026-06-21** (**93 days** at forecast_date), the last
    **four complete observed epi weeks** all zero (ending 07-04 → 07-25) plus a zero 3-day partial
    to 07-28, and **seven further complete weeks with no data at all** (ending 08-08 → 09-19); 0
    active contacts, 0 current admissions, 821/831 contacts through 21-day follow-up, 18/20
    recovered; and the **42-day (two-incubation-period) countdown from the last case completed
    2026-08-02**, fifty-one days ago and six full weeks before this cohort week began. Its rows are
    therefore explicitly a *conditional-on-occurrence* delay profile ("*if* a case/death occurred in
    the week ending 2026-09-19, what share would be missing"), not a claim that Ugandan events are
    being hidden. Uganda was never a medevac-only importation — **5 of its 20 cases were local** —
    so it is not excluded on that ground; it is flagged, not dropped.
  * No third country appears anywhere in `data/processed/`, and there is no imported/medevac-only
    case in the repo to exclude.
* **Current week.** MMWR-style Sun–Sat week **2026-09-13 → 2026-09-19**. This week had **fully
  elapsed** three days before forecast_date, so it is the most recent reporting week in the sense
  the task defines. It is, however, the **first cohort week since the 2026-08-11 run whose feed
  coverage is incomplete**: the DRC series stops at 2026-09-18, so **6 of 7** days are observed and
  Sat 2026-09-19 is missing. The alternative — re-using the week ending 2026-09-12, which *is*
  fully observed — was rejected because it would restate last week's cohort and would not be the
  most recent reporting week. The incompleteness is carried explicitly instead (§3.1, §4.1, §10.2).
* **Anchor.** DRC **2026-09-18** (SitRep N°127 — the latest data used); Uganda **2026-07-28**. At
  forecast_date the DRC feed is **4 days** stale (the modal gap in the eight previous runs was 3)
  and the Uganda feed **56 days** stale; neither gap is filled from the web.
* **The horizon-0 report.** For DRC this is the last sitrep published *within* the cohort week. The
  numbering (§3.6) is an exact 1.000 sitreps/day and reaches **N°127 = 2026-09-18**, so **N°128
  dated 2026-09-19 is expected to exist but is not in the repository**. The model therefore places
  the horizon-0 data cut at day 6 with probability **0.90** and at day 5 (i.e. N°127) with
  probability **0.10** (§4.1). For Uganda **no report was published inside the cohort week at all**:
  the dashboard's as-of date is 2026-07-28, **forty-seven days before the week begins** (§6). That
  single fact drives Uganda's result.
* **Occurrence definition.** Cases = **date of symptom onset**; deaths = **date of death**. This is
  the standard nowcasting convention (McGough et al. 2020; Tang ML et al. 2025 index by symptom
  onset date) and is what makes horizon 0 large: a case with onset on Sat 2026-09-19 has essentially
  no chance of being in a report dated 2026-09-19.
* **Horizons.** +1 = 2026-09-26, +2 = 2026-10-03, +3 = 2026-10-10, +4 = 2026-10-17.

---

## 3. Truncation and delay-shape evidence (arithmetic)

### 3.1 Weekly report-date totals, DRC (MMWR Sun–Sat) — and the partial week

Every prior-week boundary in this table is **observed**. The final row is **not**: it is a 6-day
observed total plus an explicitly completed 7th day.

| week ending | new confirmed cases | new confirmed deaths | deaths/cases | days observed | detected batch excess |
|---|---|---|---|---|---|
| 2026-07-11 | 365 | 196 | 0.537 | 7 | +40 d (07-06) |
| 2026-07-18 | 418 | 228 | 0.545 | 6 | — |
| 2026-07-25 | 856 | 475 | 0.555 | 7 | **+307 c / +201 d (07-22)** |
| 2026-08-01 | 548 | 252 | 0.460 | 5 | none |
| 2026-08-08 | 546 | 303 | 0.555 | 6 | none |
| 2026-08-15 | 651 | 365 | 0.561 | 7 | none |
| 2026-08-22 | 569 | 317 | 0.557 | 7 | none |
| 2026-08-29 | 527 | 269 | 0.510 | 7 | none |
| 2026-09-05 | 563 | 264 | 0.469 | 7 | none |
| 2026-09-12 | 596 | 300 | 0.503 | 7 | none |
| **2026-09-19** | **414 observed (6 d) → 485.5 completed** | **201 observed (6 d) → 235.4 completed** | **0.4848** | **6** | **none — for either metric** |

**Every prior-week figure in this table is unchanged from the 2026-09-15 write-up** — the second
consecutive run with no revision to any earlier daily cell or weekly total (§3.7).

**Completing the missing Saturday.** A flat 7/6 scale-up would give 483.0 cases / 234.5 deaths. But
this feed has a measurable day-of-week pattern, and Tang ML et al. (2025) build a day-of-week term
into their outbreak nowcast for exactly this reason. Over the eight weeks 2026-07-26 → 2026-09-18:

| | Sun | Mon | Tue | Wed | Thu | Fri | Sat |
|---|---|---|---|---|---|---|---|
| cases, mean/day | 68.5 | 79.8 | 83.6 | 87.3 | 76.0 | 86.1 | **83.1** |
| relative to 80.44/day | 0.852 | 0.991 | 1.039 | 1.086 | 0.945 | 1.071 | **1.034** |
| deaths, mean/day | 43.6 | 44.2 | 44.1 | 39.7 | 35.8 | 40.4 | **42.4** |
| relative to 41.70/day | 1.046 | 1.061 | 0.951 | 0.859 | 0.968 | 1.017 | **1.017** |

Saturday is an **ordinary day** (1.034 / 1.017), so the Sun–Fri share of a week is **0.8527** for
cases and **0.8539** for deaths against the naive 0.8571. Completed totals:
**414 / 0.8527 = 485.5 cases** and **201 / 0.8539 = 235.4 deaths** — within 0.6% and 0.4% of the
flat scale-up. The completion is therefore **not** a material judgement; it is used only for the
§5 calibration inputs and the §7 implied counts, and **not one published fraction depends on it**.

**Both flows turned down, hard.** Per-day cases 80.4 → 85.1 → **69.0** (ratio **0.811**); per-day
deaths 37.7 → 42.9 → **33.5** (ratio **0.781**). On completed totals the week reads 485.5 cases
against a six-week mean of 575 — the lowest weekly case flow since the week ending 2026-07-18, and
the lowest death flow since 2026-08-01.

Per-day increments inside the cohort week — **six genuine single-day observations for both metrics**,
with the seventh absent:

| date | cases | deaths |
|---|---|---|
| Sun 2026-09-13 | +58 | +35 |
| Mon 09-14 | **+87** | +35 |
| Tue 09-15 | +59 | +32 |
| Wed 09-16 | +71 | +28 |
| Thu 09-17 | +66 | +34 |
| Fri 09-18 | +73 | **+37** |
| Sat 09-19 | *missing* | *missing* |

Cohort-week observed totals: cases **7614 − 7200 = 414**; deaths **3676 − 3475 = 201**. Nothing
except the seventh day is interpolated.

### 3.2 Smoothness — deaths at a series minimum, cases mid-range

Dispersion of *genuine* single-day increments (excluding any day sitting behind a multi-day gap):

| week ending | cases n | mean | sd | CV | deaths n | mean | sd | CV |
|---|---|---|---|---|---|---|---|---|
| 2026-08-22 | 7/7 | 81.3 | 13.9 | 0.171 | 7/7 | 45.3 | 7.4 | 0.164 |
| 2026-08-29 | 7/7 | 75.3 | 12.4 | 0.164 | 7/7 | 38.4 | 6.1 | 0.160 |
| 2026-09-05 | 7/7 | 80.4 | 13.6 | 0.169 | 7/7 | 37.7 | 10.5 | 0.278 |
| 2026-09-12 | 7/7 | 85.1 | 8.8 | **0.104** | 7/7 | 42.9 | 5.2 | 0.121 |
| **2026-09-19** | **6/7** | 69.0 | 10.7 | **0.155** | **6/7** | 33.5 | 3.1 | **0.094** |

**(i) Cases: 0.104 → 0.155.** Last run's series minimum did not persist; 0.155 sits inside the
0.164–0.171 band of the three weeks before it, so the honest reading is that 0.104 was a favourable
draw rather than a new regime. This is the first of two reasons the case cut of 2026-09-15 is partly
reversed. Note also the detector's power is lower on n = 6 than n = 7.

**(ii) Deaths: 0.121 → 0.094, a series minimum**, on values 35, 35, 32, 28, 34, 37 — a remarkably
flat run. On a five-week view the death channel is now clearly the smoother of the two, for a second
consecutive week.

The standing caution applies: a smooth *report-date* series bounds the **variance** of the daily
reporting process, not its **mean**. It argues about `w_slow` (the lumpy retrospective weight) and
is silent on a long routine μ₁ — which is precisely why §3.4's congestion signal, which *is* about
the routine pathway, is not contradicted by §3.2's death result.

### 3.3 How much of the missing mass is *demonstrably* recoverable

Identifiable one-day batch excess as a share of reported flow (detector: a per-day increment above
2.0× the trailing 7-day median **and** at least 30 events above it):

* 4 weeks ending **2026-09-19**: cases **0 / 2100 = 0.0%**; deaths **0 / 1034 = 0.0%**
* 8 weeks ending **2026-09-19**: cases **0 / 4022 = 0.0%**; deaths **0 / 2085 = 0.0%** — the 07-22
  dump has now left the 8-week window entirely
* **Last dump, both metrics: 2026-07-22 — fifty-nine days before the week end.**

The cohort-week near-miss table, on 6/7 genuine days for both metrics:

| metric | largest day | increment | trailing 7-day median | ratio | excess |
|---|---|---|---|---|---|
| cases | Fri 09-18 | +73 | 71 | **1.028** | +2 |
| deaths | Fri 09-18 | +37 | 35 | **1.057** | +2 |

This is the flattest near-miss table the detector has produced. More striking than the maxima is
that **four of six case days sit at 0.67–0.83× their trailing median** (58/86, 59/87, 71/87, 66/80)
and **four of six death days at 0.74–0.90×**. The week is not merely free of batches — it is
running *below* its own recent baseline on most days, which is the report-date fingerprint of either
a genuine downturn or a slowed pipeline, and cannot distinguish them.

**Two cautions, both applied as brakes in §4.** (i) These figures are **lower bounds** on the late
share: only *lumpy* backfill is visible in a report-date series, and diffuse late reports are
indistinguishable from on-time ones. (ii) The historical death-batch spacing was roughly fortnightly
(07-06, 07-22); **59 days** without one, against a pending pool at a series high, makes a
catch-up batch more overdue than at any previous run — which argues the multi-week tail *out*, not
in.

### 3.4 Pipeline pressure — the signal of the week, and it reversed

`national_suspected_cases_under_investigation` has **no value after 2026-08-05** — now **48 days**
stale at forecast_date and 45 days before the week end. Its last readings were 13988 (08-01) →
14300 (08-03) → 13393 (08-04) → **14673 (08-05)**, a series high. **The largest pipeline gauge
remains unreadable.**

`national_suspected_cases_in_isolation` is published through **2026-09-16** (4 of 7 cohort days;
09-17, 09-18 and the absent 09-19 carry no value): **905 (09-13), 938 (09-14), 930 (09-15),
905 (09-16)**. Two facts make this robust despite n = 4:

1. **All four readings exceed every reading previously recorded in the series.** The prior all-time
   high was **896 (2026-08-28)**; the previous week's maximum was **837**. The four highest values
   in the entire isolation series are now the four cohort-week days.
2. The cohort mean is **919.5**, against 825.0, 812.7 and 794.4 in the three weeks before it.

Against confirmations (the cohort week uses the DOW-completed 485.5, since a 6-day count is not
comparable to 7-day counts):

| week ending | isolation-stock weekly mean | weekly confirmations | stock / confirmations |
|---|---|---|---|
| 2026-08-15 | 697.1 (n=7) | 651 | 1.071 |
| 2026-08-22 | 777.6 (n=7) | 569 | 1.367 |
| 2026-08-29 | 794.4 (n=7) | 527 | 1.507 |
| 2026-09-05 | 812.7 (n=7) | 563 | 1.444 |
| 2026-09-12 | 825.0 (n=5) | 596 | 1.384 |
| **2026-09-19** | **919.5 (n=4)** | **485.5 (completed)** | **1.904** |

**This is the largest single-week move in that ratio in the series, and it reverses two consecutive
falls.** On the raw 6-day count the ratio would read 2.221; even the most conservative framing —
comparing the cohort mean to the *previous* week's confirmations, 919.5/596 = 1.543 — still puts it
above every reading except 08-29's 1.507.

**Why this matters more than the flow drop on its own.** A stock of suspected cases in isolation is
the queue *feeding* laboratory confirmation. If true incidence were simply falling, the queue would
fall with it (as it did, relatively, through late August). A queue at an all-time high while output
falls 19–22% is the arithmetic signature of a **throughput-limited confirmation pipeline**: events
are occurring and being detected as suspects, but converting to confirmations more slowly. Under
Tang ML et al. (2025) — "reporting lags varied by … prevalence and testing purpose" — and Tariq et
al. (2019) — surveillance disruption "leading to substantial reporting delays" — the correct
response is to **lengthen the routine delay component**, not to treat the flow drop as pure
incidence decline.

**Brakes, applied.** The cohort-week isolation mean rests on **n = 4** against n = 7 comparators; a
4-day window can catch a transient admission surge. The confirmations denominator is itself
completed. And an alternative reading exists in which surveillance *intensified* (more suspects
detected per true case) while incidence fell — that reading would leave the delay unchanged. This
is why μ₁ moves **+0.3 d** and `w_slow` **+0.015**, not more.

### 3.5 Death-attribution signals — drift has effectively stopped, and one measurement returned

* **Apparent cumulative CFR drift is now flat**: 0.4702 (08-15) → 0.4791 (08-22) = **+0.00128/day**;
  → 0.4819 (08-29) = **+0.00039/day**; → 0.4808 (09-05) = **−0.00016/day**; → 0.4826 (09-12) =
  **+0.00027/day**; → **0.4828 (09-18) = +0.00003/day**. Four consecutive readings within
  ±0.0004/day and the newest is an order of magnitude smaller still. Retrospective attribution of
  deaths onto older case cohorts has, on this measure, **stopped**.
* **The resolved-outcome CFR is computable again** and is still falling: **0.6722 (09-05) → 0.6704
  (09-13) → 0.6672 (09-16)**, an eighth consecutive fall, with the unresolved share of confirmed
  cases easing **28.5% → 27.7%**. A falling resolved-outcome CFR with a falling unresolved share is
  consistent with outcomes being *recorded faster*, not with a growing hidden stock of
  unattributed deaths.
* **The weekly death:case ratio fell**, 0.5034 → **0.4848** (0.4855 on the raw 6-day counts, so the
  completion is not driving it), and the 4-week pooled ratio fell **0.5100 → 0.4920**. Read
  carefully: with deaths carrying a *longer* delay than cases, a falling d:c is what a **rising**
  occurrence trajectory produces — which is why §5d's CFR triangulation reads `r` slightly **above**
  1 even as the level-based methods read below it. The two channels genuinely disagree this week
  (§5g).
* **The counter-signal** (§3.3): a death batch is **59 days** overdue against the historical
  fortnightly spacing, and the pending pool is at a series high.

Net: the death `w_slow` is cut **0.390 → 0.383** on the CV minimum, the flat drift and the returned
resolved-outcome CFR, while μ₁ is raised **5.0 → 5.3 d** for the shared pipeline congestion and the
prior sd is widened slightly **0.100 → 0.103** because the d:c fall is ambiguous. Implied mean delay
11.04 → **11.12 d** (Monte-Carlo median 11.1 d). Deaths still carry a **bigger head and a fatter
tail** than cases (q₀ 0.126 vs 0.094; q₃₊ 0.211 vs 0.156) and their mean delay still exceeds the
case delay, but the gap narrows **1.40 → 0.98 d** — the death channel improved while the case
channel deteriorated, and the published gap follows the evidence rather than a prior.

### 3.6 Cadence, and re-issues

* Sitrep numbering: **N°15 = 2026-05-29 → N°127 = 2026-09-18, 112 report numbers across 112 days =
  exactly 1.000 sitreps/day** — unbroken. The sitreps the metadata records inside the cohort week are
  **N°123 = 2026-09-14**, **N°126 = 2026-09-17** and **N°127 = 2026-09-18**; the remaining cohort
  days came from the GitHub mirror. By that cadence **N°128 would fall on 2026-09-19**, but no
  sitrep dated 09-19, 09-20 or 09-21 appears anywhere in the metadata, and the sync commit
  (`85df310`) is dated 2026-09-22. Whether that is a publication break or a scrape-window artefact
  cannot be determined from the repository; it is carried as the 0.10 probability that the last
  in-week report was N°127 (§4.1) and as a widened uncertainty, not as a claim.
* Publication lag L (data cut before the nominal report date) kept at **U(0.5, 2.0) d**. Day 0 =
  Sun 2026-09-13 ⇒ cuts ≈ **4.75 (or 3.75), 11.75, 18.75, 25.75, 32.75**.
* `outdated_INSP_reports.csv` is **unchanged for an eighth week** ⇒ no sitrep was re-issued in
  revised form. Every revision ever seen in this series is in the *aggregator's parse*, not in
  INSP's publications.

### 3.7 The revision triangle — nine vintages, and a second clean step

The repository's git history now holds **nine weekly vintages** of
`data/processed/DRC_numerical_data_daily.csv`. Rows = report date, columns = as-of vintage: this is
a **revision** triangle, and the chain-ladder development is run on it in the sense of Johnson et al.

| as-of vintage | rows | last report date |
|---|---|---|
| 2026-07-28 | 67 | 2026-07-25 |
| 2026-08-04 | 73 | 2026-08-02 |
| 2026-08-11 | 78 | 2026-08-08 |
| 2026-08-18 | 85 | 2026-08-15 |
| 2026-08-25 | 92 | 2026-08-22 |
| 2026-09-01 | 100 | 2026-08-30 |
| 2026-09-08 | 107 | 2026-09-05 |
| 2026-09-15 | 114 | 2026-09-12 |
| **2026-09-22** | **120** | **2026-09-18** |

**(a) and (b) — the 2026-09-15 → 2026-09-22 step added 6 new leading-edge rows (09-13 … 09-18),
0 restatements and 0 back-fills.** That is the **second consecutive perfectly clean step**, against
a running total of 19 restatements and 23 back-fills across the seven earlier steps (16 restatements
and 20 back-fills of which fell in the single 09-01 → 09-08 upstream column-assignment fix).

**(c) Chain-ladder development of the weekly report-date total.** Unchanged across eight vintage
steps: the **one-step** development factor is **exactly 1.0000 for every closed week on both
metrics**, and the **first-vintage → latest** factor is 1.0000 everywhere except the single adjacent
pair week-ending 08-08 **461 → 546** with week-ending 08-15 **736 → 651** (cases), and 259 → 303
with 409 → 365 (deaths). That pair is **exactly conserved** — 461 + 736 = 1197 = 546 + 651 and
259 + 409 = 668 = 303 + 365 — a zero-sum reallocation across a week boundary that adds **no mass at
all**.

**What this establishes, and what it does not.** It establishes the structural assumption every run
in this series makes: **in this feed, a closed week's report-date total does not grow
retrospectively.** That is a property of a *cumulative* counter — a late report enters as an
increment on the date it is added, not as an upward revision of an earlier date. It therefore also
establishes the negative: the report-date series carries **no direct information about
occurrence-date completeness**, so the delay PMF below remains **constrained** by literature shape +
§3 arithmetic + §5 checks, never estimated (§10.1).

**(d) Leading-edge cell completeness by vintage:**

| as-of | its final Sun–Sat week | case cells then → now | death cells then → now |
|---|---|---|---|
| 2026-08-11 | 2026-08-08 | 5/7 → 6/7 | 5/7 → 6/7 |
| 2026-08-18 | 2026-08-15 | 7/7 → 7/7 | 7/7 → 7/7 |
| 2026-08-25 | 2026-08-22 | 7/7 → 7/7 | **3/7** → 7/7 |
| 2026-09-01 | 2026-08-29 | 7/7 raw, 3 mis-assigned → 7/7 | **4/7** → 7/7 |
| 2026-09-08 | 2026-09-05 | 7/7 → 7/7 | 7/7 → 7/7 |
| 2026-09-15 | 2026-09-12 | 7/7 → 7/7 | 7/7 → 7/7 |
| **2026-09-22** | **2026-09-19 (this run's cohort)** | **6/7** | **6/7** |

Two runs at 7/7 have been followed by one at **6/7**. The 2026-08-11 precedent is instructive: that
vintage's final week read 5/7 and its case total later moved 461 → 546 (+18.4%) — though, as (c)
shows, that was a boundary reallocation rather than growth. It is still the reason §10.2 treats this
week's flow drop as provisional for at least one vintage.

### 3.8 Uganda — an eighth frozen scrape, and one byte of change

Published figures unmoved: cumulative 20 cases / 2 deaths, 18 recoveries, 0 admissions, 0 active
contacts, 831 contacts listed / 821 through 21-day follow-up, 604 alerts / 594 verified, 3525
persons tested; dashboard as-of 2026-07-28 for an **eighth** consecutive scrape. The only change
anywhere in `data/processed/uganda/` this week is
`dashboard_updated_relative`: **"Updated 49 days ago" → "Updated 56 days ago"**.

The one positive signal ever seen in that feed — the retrospective revision of the already-published
2026-07-28 snapshot's `total_persons_tested` from 2482 to 3525, eight weeks ago — has now failed to
repeat **four** times. `s` is cut **0.38 → 0.36**, and again only slightly, because the
countervailing argument keeps strengthening: the **42-day countdown from the last case completed
2026-08-02**, six weeks before this cohort week started, so a frozen page is at least as consistent
with an outbreak-response dashboard being *wound down* as with a surveillance failure — and a
wind-down says almost nothing about how fast the channel would restart for the genuinely resurgent
case these rows are conditional on.

---

## 4. The delay PMF

Structure (per country × metric), over events that are **ever** reported:

> delay ~ (1 − w_slow) · Gamma(mean μ₁, CV c₁) + w_slow · Gamma(mean μ₂, CV c₂)

plus **w_never** = fraction of TRUE events *never* captured, and a report-availability grid (§4.1).
Onset days within the week are weighted by the within-week growth r. Every parameter is drawn —
400,000 Monte-Carlo draws, seed 20260922 — so intervals reflect genuine delay uncertainty, not
Poisson noise.

| | DRC cases | DRC deaths | Uganda cases | Uganda deaths |
|---|---|---|---|---|
| μ₁ (median, 90%) | **7.5 d (5.8–9.9)** | **5.3 d (3.2–7.8)** | 5.0 d (3.5–8.0) | 6.0 d (4.0–9.0) |
| c₁ | 0.65 | 0.70 | 0.60 | 0.60 |
| μ₂ (median, 90%) | 24.0 d (15.0–36.0) | 20.5 d (13.0–31.5) | 16 d (10–26) | 18 d (11–28) |
| c₂ | 0.50 | 0.55 | 0.60 | 0.60 |
| w_slow (mean, sd) | **0.160 (0.075)** | **0.383 (0.103)** | 0.10 (0.05) | 0.32 (0.10) |
| w_never (mean, sd) — *imported + inflated, §1.1* | 0.403 (**0.123**) | 0.236 (**0.099**) | 0.101 (0.084) | 0.078 (0.088) |
| report availability | daily; horizon-0 cut at day 6 w.p. 0.90 else day 5; lag U(0.5, 2.0) d | same | stalled renewal, §4.1 | stalled renewal, §4.1 |
| within-week growth r | **1.000 (0.84–1.13)** | **1.000 (0.84–1.13)** | 1.000 (0.84–1.13) | 1.000 (0.84–1.13) |
| **implied mean delay** | **10.1 d (90% 7.5–14.1)** | **11.1 d (90% 7.5–17.0)** | 6.2 d (4.2–8.9) | 9.9 d (6.8–14.7) |

**Where the numbers come from.**

* **DRC cases: w_slow 0.145 → 0.160 (sd 0.065 → 0.075), μ₁ 7.2 → 7.5 d (90% band re-widened
  5.7–9.3 → 5.8–9.9), μ₂ held at 24.0.** Implied mean 9.64 → **10.14 d**. Reasons, in order of
  weight:
  1. **The pipeline gauge reversed and hit a series high** (§3.4): the four cohort-week isolation
     readings are the four largest ever recorded, the weekly mean rose 825.0 → 919.5, and stock ÷
     confirmations went 1.384 → **1.904** after two consecutive falls. This is a congestion signal
     about the **routine confirmation pathway**, which is μ₁, and it is the reason μ₁ moves at all.
  2. **The reported flow fell 19%** while that queue grew. Either the occurrence curve turned down
     sharply or reporting slowed; the queue behaviour makes the second at least partly true, and
     under a lengthened delay the same report-date drop implies a *larger* missing cohort.
  3. **The dispersion minimum did not persist** (CV 0.104 → 0.155, §3.2 i), so the primary evidence
     behind last run's cut is withdrawn. `w_slow` returns most of the way toward its 2026-09-08
     value of 0.155 — and slightly past it, because the backlog now visible has to clear somewhere,
     and a catch-up batch is 59 days overdue.
  4. **The deconvolution's λ-stability broke** (§5b): on last week's series the terminal slope was
     λ-invariant at ~1.02–1.09, and adding this week's point makes it swing 0.41 → 0.96 across λ.
     The drop is larger than a smooth occurrence curve convolved with the *old* PMF can absorb —
     which is itself an argument that the PMF, not only the curve, moved.
  5. **Brakes, and why the move is not larger.** The isolation mean rests on n = 4. The cohort week
     is 6/7 observed, so both the flow drop and the dispersion statistic are one day short. The
     dump detector is still at 0.0% over eight weeks with the flattest near-miss table yet, and the
     apparent-CFR drift is flat — neither supports a *large* lumpy channel. And the move is
     deliberately smaller than a full reversal to pre-2026-09-15 settings, per Beesley et al.'s
     counsel against chasing short runs in an indirectly identified parameter.
* **DRC deaths: w_slow 0.390 → 0.383 (sd 0.100 → 0.103), μ₁ 5.0 → 5.3 d (90% 3.0–7.5 → 3.2–7.8),
  μ₂ held at 20.5.** Implied mean 11.04 → **11.12 d** — essentially held, but the *composition*
  changed: a longer routine component (shared congestion) offset by a thinner retrospective one.
  The pro-shortening evidence is genuinely good this week — CV **0.094**, a series minimum; the
  apparent-CFR drift at **+0.00003/day**; the resolved-outcome CFR computable again and falling for
  an eighth time with the unresolved share easing to 27.7%. The brakes: the d:c ratio fell on both
  the weekly and 4-week-pooled views, which under a longer death delay is ambiguous between "deaths
  are being attributed faster" and "occurrence is rising"; a death batch is 59 days overdue; and
  the same queue feeds both metrics. Deaths retain both a bigger head and a fatter tail than cases,
  and their mean delay still exceeds the case delay — now by **0.98 d** (was 1.40 d).
* **r = 1.000 (90% 0.84–1.13).** This is the **only parameter on which the method families
  genuinely disagree this week**, and the disagreement is the reason the band is widened from
  0.87–1.12. The reads (§5):

  | family | reading |
  |---|---|
  | naive per-day report-flow ratio, cases / deaths | **0.811 / 0.781** |
  | convolution, 7 / 9 / 12 wk, cases (incl. completed partial week) | 0.924 / 1.065 / 0.848 |
  | same, deaths | 0.900 / 1.030 / 0.802 |
  | convolution excluding the partial week, cases / deaths (7 wk) | 0.988 / 0.853 |
  | NNLS Tikhonov deconvolution (heavily regularised, λ ≥ 1.5), cases / deaths | 0.949–0.963 / 0.926–0.934 |
  | log-linear regression on daily increments, cases (21 / 28 / 35 d) | 0.947 / 1.019 / 0.982 |
  | same, deaths | 0.933 / 0.984 / 0.947 |
  | **CFR triangulation, current week (completed)** | **1.018** (residual 0.07%) |
  | CFR triangulation, previous week | 0.991 (0.06%) |
  | **CFR triangulation, 4-week pooled (08-30…09-19)** | **1.007** (0.02%) |
  | CFR triangulation, 8-week pooled | 0.976 (0.01%) |

  The strict CFR minimax over the two main variants is **1.012** (worst residual 0.75%, essentially
  identical to last run's 0.71%), but the three *level-based* families all read below 1. **r = 1.000
  is published** because at r = 1 exactly the CFR check collapses to a **PMF-independent identity**,
  and this week all four flow variants sit within **±3.0%** of it (−2.9% current week, −1.4% 4-week
  pooled, +0.9% previous week, +3.0% 8-week pooled) — **the tightest spread in the series**, against
  −8.0% to +3.2% last run. §5e shows the published fractions move by ≤0.004 across
  r ∈ [0.85, 1.10], so this is a soft judgement for the CSV and a hard one only for §7's levels.
* **w_never is imported, not fitted** — medians verbatim from
  `forecasts/underreporting/2026-09-15_full.csv`, Beta sd = (hi90 − lo90)/3.29, **×1.12 on the two
  DRC metrics** for one week of staleness and an 8-day anchor gap (§1.1).

### 4.1 Report availability grids

Day 0 = Sun 2026-09-13.

* **DRC** — a sitrep every calendar day (§3.6). The report at the end of week +k has data cut
  **6 + 7k − L**, L ~ U(0.5, 2.0) d, for k ≥ 1 ⇒ cuts ≈ 11.75, 18.75, 25.75, 32.75. For **k = 0**
  the model is explicit about what the repository does and does not contain: the horizon-0 cut is
  **6 − L** with probability **0.90** (N°128 dated 2026-09-19, which the unbroken 1.000/day cadence
  implies) and **5 − L** with probability **0.10** (the last report actually observed, N°127 dated
  2026-09-18). The effect on the published median is small — it raises `unreported_this_week` for
  DRC cases by **0.002** relative to assuming N°128 certainly exists (0.946 → 0.948) — but the
  *conditional* spread is not small (§10.6), and this is the honest encoding of a cohort week whose
  closing report is not in the repository. Later horizons are not slipped: a
  one-day cadence hiccup is immaterial against a 7-day step.
* **Uganda — stalled renewal, truncation tightened again.** A renewal process of refreshes from the
  last observed one (2026-07-28 = **day −47** on this week's clock), gap G ~ Gamma(mean μ_G,
  CV 0.5). The observed stall has extended 14 → 21 → 28 → 35 → 42 → 49 → **56 days**, so the first
  gap is conditioned on **G₁ > 56 d** (was 49) and the quiescent gap prior is lengthened to
  μ_G ~ lognormal(**median 33 d**, 90% **19–56 d**) (was 29 d, 17–49 d) so that the prior is not in
  tension with its own truncation. A **responsiveness** s ~ Beta(mean **0.36**, sd 0.28) — cut from
  0.38, §3.8 — interpolates each cut between that stalled grid (s = 0) and a fully current week-end
  report (s = 1): `cut_k = (1 − s)(last_refresh_≤k − U(0.25,1.5)) + s(6 + 7k − U(1,3))`. The
  resulting **median first refresh falls at day 17.7**, comfortably inside week +2 (days 14–20), one
  day later on the week-+2 clock than last run's 16.7.

### 4.2 Resulting weekly PMF

q_j = P(an occurrence-week event is *first* reported in report-week j), at central parameters
(r = 1.000, before the w_never factor):

| j (weeks after occurrence week) | 0 | +1 | +2 | +3 | +4 | +5 |
|---|---|---|---|---|---|---|
| DRC **cases** q_j | 0.094 | 0.467 | 0.260 | 0.092 | 0.042 | 0.022 |
| DRC **deaths** q_j | 0.126 | 0.428 | 0.200 | 0.108 | 0.066 | 0.037 |

(2026-09-15 for comparison: cases 0.101 / 0.489 / 0.250 / 0.082 / 0.037 / 0.020; deaths 0.133 /
0.431 / 0.190 / 0.107 / 0.067 / 0.038.) Three movements, all on the case side. Case **q₀ falls
0.101 → 0.094** — less of the cohort makes the week's own report. The **mode thins**, q₁ 0.489 →
0.467. And the mass goes into the **middle of the tail**: q₂ 0.250 → 0.260, q₃ 0.082 → 0.092, so the
case tail q₃+q₄+q₅ rises **0.139 → 0.156**. The death PMF barely moves (q₀ 0.133 → 0.126, tail
0.212 → 0.211): its shorter routine component and its thinner retrospective weight almost exactly
cancel. A queue-congested pipeline does not lose the mass — it delivers it a week later, which is
exactly the shape the case PMF now has.

**Mapping to the reported quantities.** With C_k = median cumulative fraction of the week's
**true** events reported by the end of week +k (already including the (1 − w_never) factor):

* `unreported_this_week` (horizon 0) = 1 − C₀
* `late_report_fraction` (+k) = C_k − C_{k−1}
* `still_unreported_fraction` (+k) = 1 − C_k

Reading all three off the *same* median cumulative curve makes both coherence identities exact at
3 dp and forces `still_unreported` to be non-increasing. Monte-Carlo C_k medians:

| | C₀ | C₁ | C₂ | C₃ | C₄ |
|---|---|---|---|---|---|
| DRC cases | 0.052 | 0.332 | 0.489 | 0.546 | 0.571 |
| DRC deaths | 0.089 | 0.419 | 0.576 | 0.659 | 0.709 |
| Uganda cases | **0.006 †** | **0.008 ‡** | 0.657 | 0.809 | 0.859 |
| Uganda deaths | **0.006 †** | **0.008 ‡** | 0.499 | 0.701 | 0.796 |

(DRC cases C₀ = 0.052 against the central-parameter product q₀ × (1 − w_never) = 0.094 × 0.597 =
0.0561; the Monte-Carlo median sits a little lower because the horizon-0 cut is one day earlier in
10% of draws and because the Beta draws for w_never are right-skewed. DRC deaths: 0.126 × 0.764 =
0.0963 against a realised 0.089.)

**† The Uganda C₀ floor.** Uganda's Monte-Carlo median C₀ is exactly **0.000** — no dashboard
refresh occurred inside the cohort week, and the median draw has none — which would place
`unreported_this_week` at the 1.000 extreme. C₀ is floored at **0.006** and every downstream median
is read off the *floored* curve, so the coherence identities stay exact while the published median
is 0.994 rather than 1.000. The identical 0.994 for Uganda cases and deaths is this floor, not a
coincidence. Its published interval (0.994–0.995) is **deliberately near-degenerate**: the
underlying fact — that the last Uganda publication is stamped 47 days before the cohort week even
starts — is directly observed, not modelled.

**‡ The minimum-step rule.** Uganda's median first refresh falls at ≈ **day 17.7**, past the end of
week +1 (day 13), so the raw median `late_report_fraction` at +1 would be exactly **0.000** — a
boundary artefact of reading medians off a step-like curve, and a 0.00 extreme. C_k is therefore
required to rise by at least **0.002** per step, which keeps every `late_report_fraction` strictly
positive and leaves both coherence identities exact. For DRC every step is an order of magnitude
larger, so the rule is inert there. The 90% interval on Uganda `late_+1` (0.002–0.745 for cases) is
the honest representation of the timing uncertainty, and it is deliberately enormous.

Intervals are the Monte-Carlo marginal quantiles (5 / 25 / 75 / 95%), widened only where needed to
bracket the coherent median, and clipped into (0.002, 0.995) to avoid 0.00/1.00 extremes.

---

## 5. Calibration checks

**(a) Convolution fit — recovering the occurrence growth rate.** A log-quadratic weekly occurrence
curve N_w = exp(a + bw + cw²) convolved with the candidate PMF, Gauss-Newton least squares over a
moving window (Tariq/Yan/Bleichrodt/Chowell 2025; their DRC-Ebola window was m = 7), with the PMF's
internal r iterated to self-consistency:

| fit | 7 wk | 9 wk | 12 wk |
|---|---|---|---|
| cases, incl. completed partial week — terminal growth (residual on the last week) | 0.924 (+26) | 1.065 (+68) | 0.848 (−19) |
| cases, excluding the partial week | 0.988 (−24) | 0.952 (−46) | 0.856 (−88) |
| cases, de-dumped | 0.924 | 0.931 | 0.873 |
| deaths, incl. completed partial week | 0.900 (+9) | 1.030 (+32) | 0.802 (−16) |
| deaths, excluding the partial week | 0.853 (−35) | 0.906 (−33) | 0.793 (−60) |
| deaths, de-dumped | 0.900 | 0.850 | 0.833 |

Two things are worth stating plainly. First, the *excluding-the-partial-week* row reproduces last
run's fits almost exactly (0.988 / 0.952 / 0.856 against 0.988 / 0.952 / 0.854, and with this run's
slightly longer PMF rather than last run's), which is a useful regression test on the machinery. Second, **adding the new week destabilises the family**: the 7-week
and 9-week fits now disagree by 0.14 on cases where last run they differed by 0.036. A one-point
change that swings a fitted terminal slope that far is a warning that the last point is not being
well explained by a smooth curve under this PMF — the same message as (b).

**(b) Regularised deconvolution — and a diagnostic break.** Non-negative least squares on a
second-difference Tikhonov-augmented system. Re-run on **last week's** series (ending 2026-09-12) with
identical code, the terminal weekly occurrence growth is λ-stable for cases at **0.99–1.09** across
λ ∈ {0.05 … 5.0} — reproducing the λ-invariance the 2026-09-15 write-up reported — and looser for
deaths at 0.97–1.31. Run on **this week's**
series it is not stable at all:

| λ | 0.05 | 0.15 | 0.5 | 1.5 | 5.0 |
|---|---|---|---|---|---|
| cases, terminal r | 0.407 | 0.572 | 0.850 | 0.949 | 0.963 |
| deaths, terminal r | 0.206 | 0.544 | 0.871 | 0.926 | 0.934 |

A lightly regularised deconvolution has to attribute the 19–22% report-date drop to a **collapse**
in the terminal occurrence cohort; only heavy smoothing keeps it near 0.93–0.96. **The drop is
larger than the previous delay PMF can absorb with a smooth occurrence curve.** That is not by
itself proof the PMF lengthened — a genuine sharp downturn would look the same — but combined with
a pending pool at a series high (§3.4) it is the main quantitative support for lengthening μ₁. Only
the λ ≥ 1.5 readings are carried into §4's `r` evidence table; the small-λ values are reported as a
diagnostic, not as an estimate.

**(c) Log-linear regression on daily per-day increments.** Cases 0.947 (21 d) / 1.019 (28 d) /
0.982 (35 d); deaths 0.933 / 0.984 / 0.947. Last run read cases 1.093 / 1.031 / 0.992 and deaths
1.046 / 0.976 / 0.944, so the **case curve fell across every window** while deaths moved little —
the two channels' 21-day reads have converged to within 0.014 (0.947 vs 0.933) from a 0.047 gap.

**(d) CFR consistency pins the death PMF against the case PMF.** In steady state with weekly growth
r, the reported death:case ratio is CFR_asc · r^(−τ) · M_d/M_c, where M = Σ_j q_j r^(−j) and
τ = 9/7 weeks (WHO ERT 2014). CFR_asc is anchored in-repo three ways from the 2026-09-15 undercount
outputs (§1.1): **p_obs = 0.5066**; **p_bench · ρ_d/ρ_c = 0.390 × 0.764/0.597 = 0.499**; and the
resolved-outcome CFR **0.6672 at 09-16**, an *upper bound only*.

Solving N_true(deaths)/N_true(cases) = p_bench · r^(−τ) for r on each flow variant:

| variant | reported d:c | best r | residual gap |
|---|---|---|---|
| current week, completed (485.5 c / 235.4 d) | 0.4848 | **1.018** | 0.07% |
| current week, raw 6-day (414 c / 201 d) | 0.4855 | 1.017 | 0.07% |
| previous week (596 c / 300 d) | 0.5034 | 0.991 | 0.06% |
| 4-week pooled, 08-30…09-19 | 0.4920 | **1.007** | 0.02% |
| 8-week pooled | 0.5140 | 0.976 | 0.01% |

That the completed and raw-6-day variants give 1.018 and 1.017 confirms the Saturday completion is
immaterial to the CFR channel. At r = 1 exactly the check collapses to the **PMF-independent**
identity (reported d/c) · (ρ_c/ρ_d) / p_bench − 1, which reads **−2.9%** (current week), **+0.9%**
(previous week), **−1.4%** (4-week pooled) and **+3.0%** (8-week pooled) — all within ±3.0%, the
tightest spread in the series. The strict minimax over the two main variants is **1.012** with a
**0.75%** worst residual; **1.000 is published** (worst residual 2.39%) for the reason given in §4.

*p_bench sensitivity:*

| p_bench | best r, current week | best r, 4-week pooled |
|---|---|---|
| 0.370 | 0.980 | 0.970 |
| 0.380 | 0.999 | 0.988 |
| **0.390 (adopted, carried)** | **1.018** | **1.007** |
| 0.400 | 1.036 | 1.025 |
| 0.410 | 1.055 | 1.044 |

So ±0.010 of p_bench moves r by ∓0.018–0.019. p_bench is one week old this run (§1.1), which is a
larger share of this week's r uncertainty than last week's.

**(e) Sensitivity of the published fractions to r:**

| r | q₀ cases | C₀ cases (×ρ_c) | q₀ deaths | M_c | M_d | N_true cases | N_true deaths |
|---|---|---|---|---|---|---|---|
| 0.85 | 0.099 | 0.059 | 0.131 | 1.312 | 1.340 | 620 | 230 |
| 0.90 | 0.097 | 0.058 | 0.129 | 1.183 | 1.195 | 688 | 258 |
| 0.95 | 0.096 | 0.057 | 0.128 | 1.077 | 1.079 | 755 | 286 |
| **1.000** | **0.094** | **0.056** | **0.126** | 0.989 | 0.984 | **822** | **313** |
| 1.05 | 0.093 | 0.055 | 0.124 | 0.915 | 0.906 | 889 | 340 |
| 1.10 | 0.092 | 0.055 | 0.123 | 0.851 | 0.840 | 956 | 367 |

C₀ moves by **0.004** (cases) across r ∈ [0.85, 1.10] while N_true moves by **54%**. **The published
fractions are robust to r; the implied counts of §7 are not** — and this week that matters more than
usual, because r is the parameter on which the method families disagree.

**(f) Own-week share of the current report, and the external shape check.** At r = 1.000 the
steady-state share of a report week's total belonging to its *own* occurrence week is q₀/M =
**0.095** for cases and **0.128** for deaths. So of the ~486 cases in the completed week ending
2026-09-19, only ~**46** are current-cohort and ~**439** are late reports of earlier weeks; of the
~235 deaths, ~**30** are current-cohort and ~**205** are late. This is `unreported_this_week ≈ 0.95`
seen from the other side, and it is the reason a *falling* report-date series is only weak evidence
that the current cohort is small.

The external anchor (Mellor et al. 2025, §1.2) is a UKHSA norovirus specimen-date stream whose delay
distribution shows "few reports on d=0, a peak at 1-2 days and most reports within 7 days" and where
still "approximately 20% of the data are revisions (cases added the following week)". Qualitatively,
the **shape** assumed here (small q₀, most mass at +1) is the shape measured there; quantitatively, a
stream with a 1–2-**day** modal delay still loses a fifth of each week to next-week revision, so a
DRC EVD stream with a 10.1-**day** mean delay must lose much more — which makes horizon-0 ≈ 0.95
unsurprising and would make any spec placing it near 0.2 untenable. It is a **floor on lateness, not
a target**, and no parameter is set from it.

**(g) The one place the families genuinely disagree, stated rather than smoothed.** The level-based
methods (a), (b), (c) read r below 1 — they see a 19–22% fall in reported flow. The ratio-based CFR
method (d) reads r slightly above 1 — it sees the d:c ratio fall, which under a longer death delay
implies rising occurrence. These are not reconcilable from report-date data alone, because a common
lengthening of both metrics' delays is **invisible to the ratio** and **indistinguishable from an
occurrence decline in the levels**. That is the classic confound; it is the reason this run widens
the r band rather than picking a side, and it is the reason §7's implied cohort level is flagged as
the softest number in the file.

---

## 6. Uganda specifics — eight weeks frozen

Uganda's *epidemiological* delay is short: a case would arise among traced contacts (831 listed, 821
through 21-day follow-up, 3525 persons tested, 594/604 alerts verified), so onset→confirmation is
~5 d. The binding constraint is the **publication cut-off**, and it has got worse again.

1. **`unreported_this_week` → ~1.** The last Uganda publication is as-of 2026-07-28, **forty-seven
   days before the cohort week even starts**. No report was published inside the week ending
   2026-09-19, so *by construction* none of that week's occurrences could appear in it. The
   published **0.994** is the floor of §4.2, and its 0.994–0.995 interval is intentionally tight
   because the underlying fact is observed rather than modelled.
2. **The +1/+2 split remains stable.** With the last refresh at day −47 and G₁ truncated at 56 d,
   the median first refresh sits at **day 17.7**, inside week +2 (days 14–20). So `late_+1` remains
   at the 0.002 minimum step and `late_+2` carries **0.649** (cases) / **0.491** (deaths). Read this
   as "the first refresh is, at the median, likely to land in week +2", not as a change in evidence:
   the 90% interval on `late_+1` still spans 0.002–0.745 (cases), and that width is the honest
   representation.
3. `still_unreported_+4` edges up 0.133 → **0.141** (cases) and 0.190 → **0.204** (deaths), because
   the stall lengthened by another week while the imported permanent tail did not change.

**Caveat on the cohort.** Last case 2026-06-21 — **93 days** ago; four complete zero epi weeks
observed and seven more with no data; 0 active contacts; 0 admissions; 18/20 recovered; the **42-day
countdown completed 2026-08-02**, six weeks before this cohort week began. The true Uganda cohort
for this week is almost certainly **zero**, so these rows are a conditional profile with implied
late counts ≈ 0.

---

## 7. Results and implied counts

| country | metric | unreported_this_week (median) | 50% | 90% | late +1 / +2 / +3 / +4 | still +1 / +2 / +3 / +4 |
|---|---|---|---|---|---|---|
| DRC | cases | **0.948** | 0.931–0.962 | 0.900–0.977 | 0.280 / 0.158 / 0.056 / 0.025 | 0.668 / 0.511 / 0.454 / **0.430** |
| DRC | deaths | **0.911** | 0.880–0.935 | 0.826–0.961 | 0.329 / 0.157 / 0.083 / 0.050 | 0.581 / 0.424 / 0.341 / **0.291** |
| Uganda | cases | **0.994** | 0.994–0.995 | 0.994–0.995 | 0.002 / 0.649 / 0.151 / 0.050 | 0.992 / 0.343 / 0.191 / **0.141** |
| Uganda | deaths | **0.994** | 0.994–0.995 | 0.994–0.995 | 0.002 / 0.491 / 0.202 / 0.096 | 0.992 / 0.501 / 0.299 / **0.204** |

The **recoverable** share of the missing mass — Σ late(+1..+4) — is **0.519** (DRC cases),
**0.619** (DRC deaths), **0.852** (Uganda cases) and **0.791** (Uganda deaths) of the week's true
cohort. For DRC cases slightly over half of what is missing today comes back within four weeks; for
DRC deaths ~68% does; for Uganda the recoverable share dominates because its residual is almost
entirely the (small) permanent tail plus publication risk.

Coherence holds for all four: Σ late(+1..+4) + still(+4) = unreported_this_week and
still(+k) = unreported − Σ_{j≤k} late(+j) to within 0.001 rounding, with still non-increasing; the
self-check passes all 36 rows and confirms the header and the (country, metric, quantity, horizon)
row order are byte-identical to the 2026-09-15 file.

### Implied counts (context only — the CSV carries fractions)

Cohort-week report-date flow: **414 cases / 201 deaths over six observed days**, completed with the
day-of-week factors of §3.1 to **485.5 cases / 235.4 deaths** (naive 7/6 scale-up: 483.0 / 234.5).
No batch dump was detected inside the cohort week, nor in the 59 days before it, for either metric.
Dividing by M (r = 1.000: M_c = 0.989, M_d = 0.984) and by the realised (1 − w_never) medians
(0.601 cases, 0.775 deaths):

* **DRC cases:** N_true(week ending 2026-09-19) ≈ **816**. Of these only ~**42** were in the
  week's own sitrep; ~**229** arrive by 09-26, ~**129** by 10-03, ~**46** by 10-10, ~**20** by
  10-17; ~**351** still missing at +4, of which ~**325** permanently. So roughly **424 late case
  reports attributable to this one week alone** will surface in the INSP sitreps for the weeks
  ending 09-26 → 10-17, on top of those weeks' own on-time flow. Across r ∈ [0.85, 1.10] this
  cohort spans **620–956**, so treat the level as soft — softer than last week, because the r
  families disagree (§5g).
* **DRC deaths:** N_true ≈ **309**. ~**28** on time; late ~**102 / 49 / 26 / 15** = about **191 late
  death reports** over the four weeks; ~**90** still missing at +4, ~**70** permanently.
  Cross-check on the true cohort: 309/816 = **0.378** against p_bench · r^(−τ) = 0.390 × 1.000 =
  **0.390** — a **−3.0%** gap (was −1.0% last run at a published r much closer to the current-week
  optimum). The widening is the r choice, not a new inconsistency between the channels: at the
  CFR minimax r = 1.012 the gap would close to well under 1%.
  (The resolved-outcome 0.667 of §3.5 is the CFR among **ascertained** cases and must not be applied
  to the true cohort.)
* **Week-on-week level.** Under *this* single spec the previous week's cohort re-reads as
  596/0.989/0.601 ≈ **1002** cases and 300/0.984/0.775 ≈ **394** deaths, so the crude cohort ratio
  is **0.815** (cases) / **0.785** (deaths) — i.e. this spec does **not** absorb the whole report-date
  drop into the delay; it attributes most of it to a genuinely smaller cohort. The de-dumped fitted
  occurrence curves say 0.92–0.93 (cases) and 0.85–0.90 (deaths) on the 7–9-week windows, the heavily
  regularised deconvolution 0.93–0.96, and the CFR triangulation 0.98–1.02. Treat all count
  arithmetic here as far softer than the CSV, and read it alongside the count-forecast and
  turning-point outputs.
* **Uganda:** cohort ≈ 0 for both metrics; implied late counts ≈ 0.

**How fast each backfills.** Against the *recoverable* mass, **DRC cases recover 84% of it within
two weeks** (0.280 + 0.158 = 0.438 of 0.519) — a fast 1–2-week lab catch-up riding on a thin
3–4-week retrospective tail, consistent with Tang et al.'s finding that revision dynamics are
sharpest "particularly in early reporting stages" — but 0.430 of the cohort is still missing at +4,
most of it permanently. That 84% is **down from 86%** last run: the case mass shifted visibly out of
week +1 (0.290 → 0.280) and into +2/+3 (0.151 → 0.158, 0.049 → 0.056), which is exactly what a
congested confirmation queue does to a delay distribution. **DRC deaths recover 79% by +2** (0.486
of 0.619) and carry more mass at +3/+4 (0.083 / 0.050 vs 0.056 / 0.025 for cases), yet leave a
*smaller* residual (0.291), because fewer deaths than cases are permanently lost. Uganda's median
profile puts nearly all of its recoverable mass in a single week (+2), because that is when the
stalled dashboard is most likely to refresh; its horizon-0 is the highest of the four and its
late-report intervals by far the widest.

---

## 8. Recoverable delay vs permanent undercount — keep these separate

Everything above is **recoverable backfill**: cases and deaths that *will* be reported, just not
yet. It is a different quantity from the **permanent undercount** (events never captured at all),
which is estimated separately.

The bridge is `still_unreported_fraction` at **+4**, and it decomposes as (permanent column = the
realised Monte-Carlo median of the imported, staleness-inflated w_never):

| | still_unreported_+4 | = permanent (imported) | + pipeline beyond +4 |
|---|---|---|---|
| DRC cases | **0.430** | 0.399 | 0.031 |
| DRC deaths | **0.291** | 0.226 | 0.065 |
| Uganda cases | **0.141** | 0.079 | 0.062 |
| Uganda deaths | **0.204** | 0.047 | 0.157 |

The permanent column is **not estimated here** — it is the dedicated undercount estimator's in-repo
output (§1.1, `forecasts/underreporting/2026-09-15_full.csv`), imported so the two forecasts join
up. In every case `still_unreported_+4 > permanent`, as it must be: the residual at four weeks is
the permanent loss *plus* whatever is still in the pipeline. The pipeline-beyond-+4 term is
essentially unchanged for both DRC metrics (cases 0.028 → **0.031**, deaths 0.066 → **0.065**) and
for Uganda it grew with the stall (cases 0.054 → 0.062, deaths 0.143 → 0.157).

Two consequences for whoever combines these outputs:

1. **Do not add the two files' numbers together.** `still_unreported_+4` already *contains* the
   permanent undercount; the marginal information this file adds over the undercount estimator is
   the 0.519 / 0.619 recoverable share and its weekly shape.
2. **The permanent input is one week stale this run** — the first time in this series. Its medians
   are carried unchanged and its Beta sd inflated ×1.12 on the two DRC metrics (§1.1), so the bridge
   above is **approximate** rather than exact: the realised medians (0.399, 0.226) sit below the
   imported means (0.403, 0.236) both because of right-skewed Beta draws and because of the widened
   sd. Uganda's input is same-anchor and unmoved, so its bridge is as exact as last run's.

---

## 9. Material revisions vs the 2026-09-15 run

| quantity | 2026-09-15 | 2026-09-22 | driver |
|---|---|---|---|
| current_week_ending | 2026-09-12 | **2026-09-19** | grid advanced one week |
| anchor (DRC / Uganda) | 09-12 / 07-28 | **09-18 / 07-28** | **only 6 new DRC sitrep-days**; no new Uganda snapshot. For the first time since the 2026-08-11 run the anchor does **not** coincide with the cohort week's end |
| **cohort-week observability** | 7/7 genuine days, both metrics | **6/7 — Sat 2026-09-19 absent from the feed** | the structural change of the run; handled by DOW-weighted completion (§3.1) and a probabilistic horizon-0 cut (§4.1) |
| feed staleness at forecast_date | 3 days | **4 days** | no sitrep recorded for 09-19/20/21 although the cadence is an unbroken 1.000/day to N°127 |
| data repairs | none | **none — zero monotonicity and zero ordering violations across all 120 rows** | third consecutive clean series |
| data-quality event | the 09-12 grid scrape offered `recovered = 7`; rejected | **the same `recovered = 7` mis-parse recurred on 09-17 (N°126); rejected again** | a recurring parser failure mode on one field, not a one-off. Recoveries stop at 1798 (09-16) — late enough that the resolved-outcome CFR **is** computable this week |
| prior-week figures | every cell unchanged | **every cell unchanged again** | second consecutive run with nothing to revise |
| revision-triangle step | 0 restatements, 0 back-fills | **0 restatements, 0 back-fills** (6 new leading-edge rows) | second consecutive perfectly clean step (§3.7) |
| **weekly flow (cases / deaths)** | 596 / 300 | **414 over 6 d → 485.5 completed / 201 → 235.4** | per-day ratios **0.811 / 0.781** — both metrics down sharply, same direction |
| case CV / death CV | 0.104 / 0.121 (7/7) | **0.155 / 0.094** (6/6) | the case dispersion minimum did not persist; the death channel reached a **series minimum** |
| measured lumpy backfill | 0.0% / 0.0% (4 wk), last dump 52 d before week end | **0.0% / 0.0% at 4 *and* 8 weeks**, last dump **59 d** before week end; flattest near-miss table yet (1.028 / 1.057) | the 07-22 dump has left the 8-week window; a catch-up batch is more overdue than at any prior run |
| **isolation stock / confirmations** | 1.444 → 1.384 (second fall) | **1.384 → 1.904** | **the signal of the week.** The four cohort-week readings are the four highest ever recorded (905/938/930/905 vs a prior high of 896); a queue at a series high while output falls 19–22% |
| weekly d:c / 4-week pooled d:c | 0.5034 / 0.5100 | **0.4848 / 0.4920** | both fell; ambiguous between faster death attribution and rising occurrence (§3.5, §5g) |
| apparent-CFR drift | +0.00027/day | **+0.00003/day** | fourth consecutive reading within ±0.0004/day; drift has effectively stopped |
| resolved-outcome CFR | **not computable** | **0.6672 (09-16)**, eighth consecutive fall; unresolved share 28.5% → 27.7% | the measurement lost last week returned |
| **within-week growth r** | 0.989 (0.87–1.12) = the strict CFR minimax | **1.000 (0.84–1.13)**, against a CFR minimax of 1.012 | the level-based and ratio-based families **disagree** this week (§5g); r = 1 is where the PMF-independent identity holds to within ±3.0% on all four flow variants — the tightest spread in the series. Band widened |
| deconvolution λ-stability | invariant ~1.03–1.05 | **broken: 0.41 → 0.96 across λ** (stable on last week's series when re-run) | the drop is larger than a smooth occurrence curve + the old PMF can absorb (§5b) |
| **DRC cases w_slow / μ₁** | 0.145 / 7.2 (sd 0.065, μ₁ 90% 5.7–9.3) | **0.160 / 7.5** (sd **0.075**, μ₁ 90% **5.8–9.9**) | pipeline congestion at a series high; the CV minimum did not persist; the deconvolution break. Brakes: n = 4 isolation mean, 6/7 week, zero visible batches |
| DRC deaths w_slow / μ₁ / sd | 0.390 / 5.0 / 0.100 | **0.383 / 5.3 / 0.103** | CV series minimum, drift ~0, resolved CFR returned (all pro-shortening) vs shared queue congestion and a 59-day-overdue batch (anti-). Composition shifted, mean essentially held |
| implied mean delay, cases / deaths | 9.6 / 11.0 d | **10.1 / 11.1 d** | the case channel lengthened; the death−case gap narrowed 1.40 → **0.98 d**, following the evidence |
| position vs DRC EVD benchmarks (11.0 / 11.6 / 11.9 d) | 1.4–2.3 d **below** — flagged as the binding constraint | **0.9–1.8 d below** | the move is *toward* the literature; the benchmark floor is no longer binding |
| w_never source | `underreporting/2026-09-15_full.csv`, **same date** | **the same file, now one week stale** (DRC anchor 09-10 vs this run's 09-18) | first run with no same-date permanent-undercount file. Medians held; DRC Beta sd inflated ×1.12; Uganda unchanged (identical anchor) |
| Uganda cut-off model | G₁ > 49 d, gap median 29 d, last refresh day −40, s = 0.38 | **G₁ > 56 d, gap median 33 d (90% 19–56), last refresh day −47, s = 0.36** | eighth frozen scrape, "Updated 56 days ago", one byte changed in the whole Uganda tree. Median first refresh 16.7 → **17.7 d**, still inside week +2 |
| DRC cases unreported_this_week | 0.940 (90% 0.884–0.975) | **0.948 (90% 0.900–0.977)** | a longer case delay, a one-day-earlier horizon-0 cut in 10% of draws, and a widened permanent-tail sd |
| DRC deaths unreported_this_week | 0.898 (90% 0.808–0.958) | **0.911 (90% 0.826–0.961)** | almost entirely the shared queue congestion; the death-specific evidence pushed the other way |
| DRC cases / deaths still_+4 | 0.427 / 0.294 | **0.430 / 0.291** | essentially flat — the *timing* moved, the four-week residual did not |
| recoverable share, DRC cases / deaths | 0.513 / 0.604 | **0.519 / 0.619** | slightly more of the (larger) missing mass is recoverable, but it arrives later: cases 86% → **84%** back within two weeks |
| Uganda still_+4, cases / deaths | 0.133 / 0.190 | **0.141 / 0.204** | seven more days of stall |
| new source | Mellor et al. (2025) norovirus | **Tang ML, McFarlane IS, Overton CE, et al. (2025)**, J Infect 91:106569, PMID 40782889 | the published warrant for a **non-stationary** delay that moves with laboratory load, and for the day-of-week term used to complete the missing Saturday |
| Monte-Carlo draws / seed | 400k / 20260915 | 400k / **20260922** | — |

**The substantive change this week is a signal, not a measurement.** For two runs the story was that
the evidence tightened while the answer stayed still. This week the measurement position got
*worse* (a 6/7 cohort week, a 4-day-stale feed, an unobserved closing report) and a real signal
appeared: a confirmation queue at an all-time high while output fell a fifth. The model's response
is to lengthen the case channel by half a day and push mass out of week +1 into +2/+3, which raises
DRC cases' horizon-0 by 0.008 and deaths' by 0.013. The four-week residuals barely move — this is a
statement about *when* the backfill arrives, not about how much of it is permanently lost.

---

## 10. Main uncertainties

1. **Still no reference-time reporting triangle.** §3.7 shows the repository *does* contain a
   triangle — but indexed by data **vintage**, not by onset/death date, and its chain-ladder
   development factors are exactly 1.000 because the underlying counter is cumulative. So it proves
   the structural assumption (published weekly totals never grow retrospectively) and simultaneously
   proves that the report-date series carries **no direct information about occurrence-date
   completeness**. The delay PMF therefore still cannot be *estimated*, only constrained. This
   remains the single largest source of uncertainty and is why the 90% interval on DRC cases spans
   0.900–0.977.
2. **The cohort week is 6/7 observed, and the missing day is the closing one.** Everything that
   rests on the week's total — the flow-ratio, the dispersion CV, the isolation ratio's denominator,
   the convolution's last point — rests on six days plus a completion. The completion itself is
   well-grounded (Saturday is a 1.03× day; the DOW-weighted and flat scale-ups differ by 0.6%), but
   the **precedent is not reassuring**: the last 5/7 leading edge in this series (2026-08-11) was
   followed by an 18.4% restatement of that week's case total, which turned out to be a boundary
   reallocation only after two further vintages. Treat this week's 19–22% flow drop as provisional
   for at least one vintage.
3. **The pipeline-congestion signal rests on n = 4.** The isolation stock is the only readable
   pending-pool gauge (`..._under_investigation` has been dead for 48 days), and this week it is
   observed on only four cohort days. The defence is that all four exceed every reading ever
   recorded, so the *level shift* is robust even if the *mean* is not — but a four-day admission
   surge would look identical, and the whole case-channel move (+0.3 d on μ₁, +0.015 on w_slow)
   rests on this reading plus the deconvolution break. If the stock falls back next week, the move
   should be reversed.
4. **The r families disagree and the disagreement is structural, not noise** (§5g). A common
   lengthening of both metrics' delays is invisible to the d:c ratio and indistinguishable from an
   occurrence decline in the levels. r = 1.000 is a compromise, not an estimate; the CFR minimax is
   1.012 and the level-based cluster is 0.92–0.99. §5e shows this moves C₀ by ≤0.004, so the CSV is
   safe — but the §7 cohort level (816 cases) spans **620–956** across the r band and is the
   softest number in the file.
5. **The permanent tail is one week stale, for the first time in this series.** ~0.40 of the DRC
   case cohort and ~0.23 of the death cohort in `still_unreported_+4` is another model's output,
   anchored at 2026-09-10 against this run's 2026-09-18. Its medians were carried unchanged (there
   is no in-repo evidence this week bearing on permanent ascertainment) and its sd inflated ×1.12,
   so the §8 bridge is approximate. If p_bench moves when that estimator next runs,
   `unreported_this_week` moves roughly in proportion to (1 − w_never), and §5d's r reads move with
   it at ∓0.018–0.019 per ±0.010.
6. **The horizon-0 report is not in the repository, and this is a bigger lever than the 0.002 shift
   in the median suggests.** The cadence is an unbroken 1.000 sitreps/day to N°127 = 2026-09-18, so
   N°128 dated 2026-09-19 almost certainly exists; "almost certainly" is encoded as 0.90. Re-running
   the model at the two extremes: if N°128 exists, DRC cases `unreported_this_week` = **0.946** and
   deaths **0.907**; if the cadence genuinely broke on 09-19 and the last in-week report was N°127,
   they are **0.970** and **0.943**. A single missing daily sitrep is worth **0.024 / 0.036** on
   horizon 0 — more than the whole of this week's parameter revision. The published 0.948 / 0.911
   sit near the "it exists" end because the cadence evidence is strong, but this is the largest
   single unresolved fact in the run, and it would be settled by one more day of feed.
7. **The death-attribution signals are unusually clean and therefore unusually easy to over-read.**
   CV at a series minimum, drift at +0.00003/day, resolved-outcome CFR falling for an eighth time —
   three semi-independent reads all pro-shortening. Against them: the same congested queue feeds the
   death channel, and a death batch is 59 days overdue against a fortnightly historical spacing. One
   batch would restore several points of `w_slow`. That is why the death mean delay was held rather
   than cut, despite the evidence, and why its 90% band (0.826–0.961) remains the widest of the two
   DRC metrics.
8. **Uganda's rows are conditional, and the condition is almost certainly false.** The cohort is
   almost certainly zero (93 days since the last case; the 42-day countdown completed 2026-08-02).
   The responsiveness prior s = 0.36 (sd 0.28) is the least evidenced number in the file: eight
   weeks of a frozen page is real evidence about a *quiescent* channel and almost none about a
   *reactive* one. The 90% interval on `late_+1` (0.002–0.745) is where that ignorance is carried.
