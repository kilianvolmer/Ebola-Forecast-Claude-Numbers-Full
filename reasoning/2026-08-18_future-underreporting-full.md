# Reporting-delay / backfill nowcast — 2026 Bundibugyo EVD outbreak (DRC, Uganda)

**forecast_date:** 2026-08-18
**current_week_ending:** 2026-08-15 (MMWR-style epi week, Sun 2026-08-09 → Sat 2026-08-15)
**anchor_date:** DRC 2026-08-15 · Uganda 2026-07-28
**Output CSV:** `forecasts/future_underreporting/2026-08-18_full.csv` (36 rows = 18 per country)
**Prior run:** `reasoning/2026-08-11_future-underreporting-full.md` /
`forecasts/future_underreporting/2026-08-11_full.csv` — used as a prior, revisions itemised in §9.

> **What this is.** A nowcast of *recoverable* reporting delay for the **most recent week's
> occurrence cohort**: of the cases (deaths) that truly occurred in the week ending
> **2026-08-15**, what fraction was **not** in that week's report, and how that missing mass
> arrives as **late reports** over the following four weeks. It is **not** a four-week count
> forecast, and it is **not** the permanent undercount — see §8.

---

## 1. Sources

### 1.1 Outbreak data — repository only (no current-outbreak figures taken from the web)

| File | Content used | Provenance |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC daily cumulative confirmed cases / confirmed deaths / recovered / suspected / suspected-in-isolation / suspected-under-investigation, 2026-05-14 → **2026-08-15** (85 rows, 7 more than last run). Cohort-week boundary values: **4209 → 4945** cases, **1916 → 2325** deaths, **828 → 1040** recovered | INSP DRC sitreps, mirrored at `https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/` |
| `data/processed/DRC_numerical_data_daily_metadata.json` | GitHub mirror `latest_date` **2026-08-11** (cases 4566, deaths 2128, recovered 918) — the mirror now lags the primary source by 4 days. `insp_fallback` / `insp_gap_fallbacks` record the direct INSP scrapes that fill 08-12…08-15: **N°90 = 08-12** (`https://insp.cd/sitrep-n090-mvebdb-12-08-2026/`), **N°91 = 08-13**, **N°92 = 08-14**, **N°93 = 08-15** (`https://insp.cd/sitrep-n093-mvebdb-15-08-2026/`), plus **N°83 = 08-05**, **N°84 = 08-06** | same |
| `data/processed/outdated_INSP_reports.csv` | Log of INSP sitreps superseded by revised re-issues. **Still 3 entries, latest `moved_at` 2026-07-28** — unchanged for a **third** consecutive week, i.e. no retrospective restatement of an already-published date | same |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new / cumulative confirmed cases, 2026-05-15 → **2026-07-28** (66 rows, **unchanged for a third run**); cumulative **20**; last day with a new case **2026-06-21** | Uganda MoH EVD dashboard |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Still only **two** snapshots (2026-07-21, 2026-07-28), byte-identical (cases 20, deaths 2, recoveries 18, admissions 0, active contacts 0, contacts listed 831, 21-day follow-up completed 821, imported 15, **local 5**, persons tested 2482, alerts 604 / verified 594) | same |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | `dashboard_as_of_date` = **2026-07-28** (unchanged), `dashboard_updated_relative` = **"Updated 21 days ago"** (was "10 days ago"), `case_series_end` = 2026-07-28, `case_series_rows` = 66 | same |

**Data-quality decisions (two this run, both driven by monotonicity of a *cumulative* series).**

1. **2026-08-06 dropped (carried over).** The combined CSV's row reads cases 5, deaths 53,
   recovered 3, suspected 4, in isolation 2 — two to three orders of magnitude below the
   surrounding series (08-04: 3973 / 1801 / 776; 08-08: 4209 / 1916 / 828). The metadata's
   `insp_gap_fallbacks` entry shows these came from a grid scrape of **SitRep N°84**; they are
   per-24 h / per-zone cells, not national cumulative totals.
2. **2026-08-12 / 08-13 / 08-14: deaths and recovered columns re-assigned (NEW this run).**
   Those rows read `cases, deaths, recovered` = 4665 / **634** / **2184**, 4727 / **749** /
   **2214**, 4843 / **777** / **2272**. Cumulative confirmed deaths were **2128 on 08-11** and
   **2325 on 08-15**, so any cumulative death count on those three days must lie in
   **[2128, 2325]**: 2184 / 2214 / 2272 do, 634 / 749 / 777 cannot. Cumulative recoveries were
   **918 on 08-11** and **1040 on 08-15**, so *neither* candidate can be recoveries. The scrapes
   of sitreps N°90–N°92 therefore mapped the wrong grid cells. **Deaths are taken from the
   "recovered" column on those three days; recoveries are treated as missing; and 634 / 749 / 777
   are treated as an unlabelled stock** — it is monotone and continues
   `national_suspected_cases_in_isolation` = 570 on 08-11, but that identification is an inference
   and is used only as weak, non-quantitative support (§3.3).
   *Weekly totals are unaffected either way*: the cohort-week arithmetic uses only the 08-08 and
   08-15 endpoints, both of which are internally consistent and monotone in all three columns.
   **Cross-confirmation:** the dedicated permanent-undercount run for the same date
   (`reasoning/2026-08-18_underreporting-full.md`, its §1(b)) identified and repaired the *same*
   transposition independently, noting that without it the series "would show a −1494 death
   'revision' and the crude CFR would collapse to 0.136 at 08-14".

**One further in-repo input, for the permanent tail only:** the permanent-undercount estimator's
**same-date, same-anchor** output, `forecasts/underreporting/2026-08-18_full.csv` /
`reasoning/2026-08-18_underreporting-full.md` (`quantity = underreporting_rate`), whose anchors
match this run **exactly** (DRC 2026-08-15, Uganda 2026-07-28):

| | permanent never-captured fraction | 50% | 90% | (2026-08-11 value) |
|---|---|---|---|---|
| DRC cases | **0.413** | 0.339–0.486 | 0.227–0.586 | 0.403 |
| DRC deaths | **0.260** | 0.202–0.324 | 0.133–0.425 | 0.249 |
| Uganda cases | **0.106** | 0.058–0.171 | 0.019–0.293 | 0.107 |
| Uganda deaths | **0.083** | 0.040–0.152 | 0.011–0.302 | 0.084 |

These are adopted **verbatim** as this model's `w_never` (§4; Beta sd = (hi90 − lo90)/3.29), so
`still_unreported_+4` is a genuine bridge to that estimate rather than an independently invented
number. Both DRC values moved *up* by ~0.01 (reversing last week's fall), so this file's permanent
tail is slightly thicker and its recoverable share correspondingly smaller. That file also supplies
the CFR cross-check inputs of §5c: benchmark true BDBV CFR **p_bench = 0.400** (Beta mean 0.400,
sd 0.065; pooled from the two prior Bundibugyo-virus outbreaks, its sources B3a/B3c),
delay-adjusted CFR among **ascertained** cases **p_obs = 0.515 [90% 0.425–0.605]** (its signal D1,
up from 0.508), and reporting rates **ρ_c = 0.587 / ρ_d = 0.740**.

### 1.2 Method and delay-shape literature (web)

Nowcasting / right-truncation method:

* **Tariq A, Yan P, Bleichrodt A, Chowell G (2025).** *Nowcast-It: A Practical Toolbox for
  Real-Time Adjustment of Reporting Delays in Epidemic Surveillance.* **Viruses**
  17(12):1598. doi:10.3390/v17121598 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/>
  (**re-verified 2026-08-18**). Reverse-time-hazard estimation of the delay distribution from a
  right-truncated reporting triangle in which *"rows represent weeks of symptom onset and columns
  represent reporting delays"*; the conditional reporting probability is
  `1 − ĝ_x = (# delayed ≤ x−1)/(# delayed ≤ x)`. Non-stationarity is handled by *"a variable
  reporting delay window, defined as 'm'"*, chosen over *"the most recent reporting periods"*
  where *"reporting practice has been reasonably stable"*, typically **3–11 weeks**; their
  **2018-19 DRC-Ebola illustration** (3 March 2019 sitrep) selects **m = 7**. This is why §5a fits
  **7-, 9- and 12-week** windows rather than the whole epidemic, and why the delay parameters are
  allowed to move each run.
* **baselinenowcast / epinowcast** — <https://www.epinowcast.org/posts/2025-08-17-baselinenowcast/>
  (**re-verified 2026-08-18**). Chain-ladder estimation of the delay PMF from a reporting triangle
  whose *"rows are 'reference times', e.g. symptom onset date … and columns are reporting delays"*,
  applied to right-truncated recent reference times by *"making estimates of the yet-to-be-observed
  counts to estimate the 'final' count"*. Motivates the explicit separation of a **delay**
  component from an **ascertainment** component used in §4.
* **Tang J, Rumack A, Wilder B, Rosenfeld R (2025).** *Real-time forecasting of data revisions in
  epidemic surveillance streams.* **PLoS Comput Biol** 21(11):e1013709.
  doi:10.1371/journal.pcbi.1013709 —
  <https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1013709>
  (**NEW this run**, retrieved 2026-08-18). "Delphi-RF": regularised quantile regression that
  *"leverages historical revisions to estimate the probability distribution of finalized values"*.
  Directly relevant here: they set the target revision lag at **L = 14 days for confirmed-case
  streams** against **L = 45 d for antigen tests and L = 60 d for insurance claims**, with
  COVID-19 claims only reaching 90% reported *"when the lag equals 60 days"*. External support for
  the shape assumed below — a **fast 1–2-week catch-up on a confirmed-case stream** plus a thinner
  multi-week tail — and a caution that death/administrative streams sit at the slow end.
* Höhle M, an der Heiden M (2014). *Bayesian nowcasting during the STEC O104:H4 outbreak in
  Germany, 2011.* **Biometrics** 70(4):993–1002. doi:10.1111/biom.12194. Right-truncation of the
  reporting-delay distribution handled in a Bayesian framework. *(carried, not re-fetched)*
* McGough SF, Johansson MA, Lipsitch M, Menzies NA (2020). *Nowcasting by Bayesian Smoothing.*
  **PLoS Comput Biol** 16(4):e1007735. doi:10.1371/journal.pcbi.1007735. Delay-probability vector
  β_d over a reporting triangle; occurred-but-not-yet-reported estimated as N_t = Σ_d n_{t,d}.
  **This is the structure adopted here**, with the β_d supplied from literature + in-repo
  calibration rather than learned from a triangle (the repo holds no triangle — §10.1).
  *(carried, not re-fetched)*
* Günther F, Bender A, Katz K, Küchenhoff H, Höhle M (2021). *Nowcasting the COVID-19 pandemic in
  Bavaria.* **Biometrical Journal** 63(3):490–502. doi:10.1002/bimj.202000112. Reporting intensity
  = true incidence × a delay-specific reporting probability. *(carried, not re-fetched)*

EVD reporting-delay magnitudes:

| Source | Estimate | Status |
|---|---|---|
| Akhmetzhanov AR, Lee H, Jung SM, Kayano T, Yuan B, Nishiura H (2019), *Analyzing and forecasting the Ebola incidence in North Kivu, DRC, from 2018–19 in real time*, **Epidemics** 27:123–131, doi:10.1016/j.epidem.2019.05.002 — <https://www.sciencedirect.com/science/article/pii/S1755436519300234> | North Kivu nowcast: onset→report **mean 11.6 d (95% CI 11.3–11.9)**, SD falling **8.5 → 6.0 d** | **re-verified 2026-08-18** (figures confirmed; PubMed itself returned only a cookie wall) |
| Tariq A, Roosa K, Mizumoto K, Chowell G (2019), *Assessing reporting delays and the effective reproduction number: the Ebola epidemic in DRC, May 2018–January 2019*, **Epidemics** 26:128–133, doi:10.1016/j.epidem.2019.01.003 | Average reporting delay declined **81.1%** May → Sep 2018; **average delay over the last 4 epidemic weeks 1.7 wk (95% CI 1.6–1.9) = 11.9 d** | **re-verified 2026-08-18** (ScienceDirect returned 403; figures confirmed via search index and via the citing Eurosurveillance paper) |
| Mizumoto K, Tariq A, Roosa K, Kong J, Yan P, Chowell G (2019), **Euro Surveill** 24(42):1900588, doi:10.2807/1560-7917.ES.2019.24.42.1900588 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC6807257/> | Verbatim: *"decline in the reporting delay from an average of **25.7 (CI: 17.4–36.04) days in February 2019** to **11.02 (CI: 10.28–11.8) days in September 2019**"* | **RE-INSTATED this run.** The 2026-08-11 file dropped this attribution as unverifiable; it is verified verbatim on the PMC full text on 2026-08-18 |
| WHO Ebola Response Team (2014), **NEJM** 371:1481–95, doi:10.1056/NEJMoa1411100 | Onset→hospitalisation 5.3 → 4.3 d; hospitalisation→death 4.2 ± 6.4 d ⇒ onset→death **≈ 9 d** (τ in §5c) | carried, not re-verified |
| Keita M et al. (2021), **Emerg Infect Dis** 27(12):2988–98, doi:10.3201/eid2712.210290 | DRC EWARS: 194,768 alerts → 801 confirmed cases; **52,240 community deaths** among alerts — the community-death pathway motivating the death mixture's fat slow component | carried, not re-verified |
| Dalziel BD et al. (2018), **PLoS NTD** 12(1):e0006161, doi:10.1371/journal.pntd.0006161 | Sierra Leone 2014–16 district reporting rates 0.27–0.68 (Oct 2014) → ≥0.83 everywhere by Mar 2015; non-swabbed community deaths the main *permanent* loss | carried, not re-verified |

**Three independent mature-response DRC EVD benchmarks now agree closely: 11.0 d, 11.6 d, 11.9 d.**
All three come from **weekly** WHO sitreps and therefore carry up to a week of aggregation lag that
does not apply to INSP's **daily** publication, which is why the mean delay adopted below sits just
under that band.

Search hits describing the **current** outbreak surfaced and were deliberately **not** opened or
used: no figure and no parameter in this file comes from them. All outbreak arithmetic traces to
`data/processed/`.

### 1.3 Scripts (all date-labelled 2026-08-18)

* `scripts/late_reporting_evidence_2026-08-18.py` — data-quality repairs, per-day-normalised
  increments, MMWR weekly aggregates, dump detection, pipeline stocks, CFR trajectories, Uganda
  cadence, revision log, sitrep-numbering reconstruction.
* `scripts/late_reporting_calibration_2026-08-18.py` — convolution fits (7/9/12-week windows),
  Tikhonov deconvolution, CFR triangulation (current-week, 4-week-pooled and de-dumped variants),
  r-sensitivity of the published fractions, PMF printout.
* `scripts/late_reporting_nowcast_2026-08-18.py` — the Monte-Carlo delay model that writes the CSV
  (400,000 draws, seed 20260818); imports `w_never` from the newest same-date-or-earlier
  permanent-undercount file and flags staleness if it has to fall back.
* `scripts/late_reporting_selfcheck_2026-08-18.py` — CSV coherence / ordering / row-count / bridge
  checks (**all 36 rows pass**).

---

## 2. Frame

* **Affected countries.**
  * **DRC** — active transmission; the reported flow **turned back up sharply** this week (§3.1).
  * **Uganda** — retained per scope and for continuity, but it now **fails an active-transmission
    test decisively**: no confirmed case since **2026-06-21** (**58 days** at forecast_date), six
    consecutive zero epi weeks in the observed series, 0 active contacts, 0 current admissions,
    821/831 contacts through 21-day follow-up, 18/20 recovered — and the **42-day
    (two-incubation-period) countdown from the last case completed 2026-08-02, sixteen days ago
    and a full week before this cohort week began.** Its rows are therefore explicitly a
    *conditional-on-occurrence* delay profile ("*if* a case/death occurred in the week ending
    2026-08-15, what share would be missing"), not a claim that Ugandan events are being hidden.
    Uganda was never a medevac-only importation — **5 of its 20 cases were local** — so it is not
    excluded on that ground; it is flagged, not dropped.
  * No third country appears anywhere in `data/processed/`, and there is no imported/medevac-only
    case in the repo to exclude.
* **Current week.** MMWR-style Sun–Sat week **2026-08-09 → 2026-08-15**. 2026-08-15 is a Saturday,
  so this is the most recent *complete* epi week, and the DRC feed reaches exactly its last day.
* **Anchor.** DRC **2026-08-15**; Uganda **2026-07-28**. At forecast_date the DRC feed is 3 days
  stale and the Uganda feed **21 days** stale; neither gap is filled from the web.
* **The horizon-0 report.** For DRC this is **SitRep N°93 dated 2026-08-15**, named explicitly in
  the metadata (`insp_fallback.report_number = 93`) — the last report published *within* the cohort
  week; it is also the anchor, so the horizon-0 data cut is directly observed rather than inferred.
  For Uganda **no report was published inside the cohort week at all**: the dashboard's as-of date
  is 2026-07-28, **twelve days before the week begins** (§6). That single fact drives Uganda's
  result.
* **Occurrence definition.** Cases = **date of symptom onset**; deaths = **date of death**. This is
  the standard nowcasting convention (McGough et al. 2020) and is what makes horizon 0 large: a
  case with onset on Sat 2026-08-15 has essentially no chance of being in the report dated
  2026-08-15.
* **Horizons.** +1 = 2026-08-22, +2 = 2026-08-29, +3 = 2026-09-05, +4 = 2026-09-12.

---

## 3. Truncation and delay-shape evidence (arithmetic)

### 3.1 Weekly report-date totals, DRC (MMWR Sun–Sat)

| week ending | new confirmed cases | new confirmed deaths | deaths/cases | new recoveries | detected batch excess |
|---|---|---|---|---|---|
| 2026-06-27 | 271 | 106 | 0.391 | 78 | — |
| 2026-07-04 | 287 | 146 | 0.509 | 76 | +25 d (06-30) |
| 2026-07-11 | 365 | 196 | 0.537 | 64 | +40 d (07-06) |
| 2026-07-18 | 418 | 228 | 0.545 | 148 | — |
| 2026-07-25 | 856 | 475 | 0.555 | 105 | **+306 c / +202 d (07-22)** |
| 2026-08-01 | 548 | 252 | 0.460 | 137 | none |
| 2026-08-08 | 461 | 259 | 0.562 | 120 | none |
| **2026-08-15** | **736** (4945 − 4209) | **409** (2325 − 1916) | **0.556** | 212 | **+59 d (08-09), deaths only** |

**The headline change: last week's turn-down reversed.** Case flow 548 → 461 → **736**, weekly
ratios 0.996, 0.841, **1.597**; deaths 252 → 259 → **409**, ratios 0.923, 1.028, **1.579**.

Per-day increments inside the cohort week — for the **first time in the series, all seven days
have usable national totals** (the 08-12…08-14 rows only after the column repair of §1.1):

| date | cases | ratio to trailing median | deaths | ratio |
|---|---|---|---|---|
| Sun 2026-08-09 | +172 | **2.39** | +95 | **2.64 → flagged batch, excess +59** |
| Mon 08-10 | +68 | 0.94 | +50 | 1.14 |
| Tue 08-11 | +117 | 1.62 | +67 | 1.34 |
| Wed 08-12 | +99 | 1.38 | +56 | 1.12 |
| Thu 08-13 | +62 | 0.63 | +30 | 0.60 |
| Fri 08-14 | +116 | 1.17 | +58 | 1.16 |
| Sat 08-15 | +102 | 1.03 | +53 | 0.95 |

**Reading the 08-09 spike.** It sits immediately after the four-day capture gap 08-05…08-08, whose
block ran at 59 cases/day and 28.8 deaths/day — *below* baseline. Pooling the two, 08-04 → 08-09 is
+408 cases over 5 days = **81.6/day**, i.e. the "low week then high Sunday" pattern is largely one
partial report followed by its catch-up. The detector (per-day increment ≥ 2.5× the trailing
7-observation median) fires for **deaths only** (2.64×, excess +59); cases reach 2.39×, just below
threshold. I therefore treat the week as containing a **death-side batch of ~59 and no identified
case batch**, and I explicitly de-weight the naive weekly ratio 1.597 (§5).

The most robust level reading is the two-week block, which absorbs both the 08-08 dip and the 08-09
spike: **1197 cases over 08-02…08-15 = 85.5/day** versus **1009 over 07-19…08-01 = 72.1/day**;
de-dumped the two-week ratio is **1.090 for cases and 1.160 for deaths**, i.e. **1.044 and
1.077 per week**.

### 3.2 How much of the missing mass is *demonstrably* recoverable

Identifiable one-day batch excess as a share of reported flow (detector output only, no carry-over
from earlier runs — the 2026-08-11 file's hard-coded 07-04 / 07-11 case entries are not reproduced
by this detector and are dropped):

* 4 weeks ending **2026-08-15**: cases **306 / 2601 = 11.8%**; deaths **261 / 1395 = 18.7%**
* 4 weeks ending 2026-08-08: cases 306 / 2283 = 13.4%; deaths 202 / 1214 = 16.6%
* 4 weeks ending 2026-08-01: cases 306 / 2187 = 14.0%; deaths 242 / 1151 = 21.0%

**The two metrics now diverge.** The case-batch share falls for a third consecutive window and no
case batch has been detected for **24 days** (last 2026-07-22). The death-batch share *rose*,
because of the new 08-09 batch. These remain **lower bounds** on the late share — only *lumpy*
backfill is visible in a report-date series; diffuse late reports are indistinguishable from
on-time ones.

### 3.3 Pipeline pressure — the signal has gone stale

`national_suspected_cases_under_investigation` has **no value after 2026-08-05** (13 days stale):

* 2026-07-13 **8382** → 07-25 **12010**: +3.04%/day
* 2026-07-25 **12010** → 08-01 **13988**: +2.20%/day
* 2026-08-01 **13988** → 08-05 **14673**: +1.20%/day

so last week's "growth decelerating for a third window" cannot be extended. The pending pool was
last seen at **14673**, still ~20× the cohort week's 736 confirmations. `…in_isolation` reads
595 (08-08) → 704 → 716 → 570 (08-11); *if* the unlabelled 634 / 749 / 777 on 08-12…08-14 are that
same stock, it rose **570 → 777** over three days, i.e. the pipeline is **re-pressurising**.
Because the column identity is an inference (§1.1) this is used only to **widen** and to justify
*not* repeating last week's optimistic nudge on the death side — never as a quantitative input.
(The same-date undercount run reaches the identical conclusion from the identical inference.)

### 3.4 Reporting cadence, gaps, and the continued absence of revisions

* The metadata's fallback log pins **N°83 = 08-05, N°84 = 08-06, N°90 = 08-12, N°91 = 08-13,
  N°92 = 08-14, N°93 = 08-15** — consecutive numbers on consecutive days across an 11-day span
  ⇒ INSP publishes **one sitrep per calendar day**, and the horizon-0 report is **N°93 = 08-15**.
* Publication lag L (data cut before the nominal report date) kept at **U(0.5, 2.0) d**.
* `outdated_INSP_reports.csv` is **unchanged for a third week** (3 entries, latest `moved_at`
  2026-07-28) ⇒ no sitrep was re-issued in revised form. Combined with a cumulative series that
  never decreases, all observable backfill in this feed arrives as **positive increments**, never
  as a downward restatement. (The 08-12…08-14 anomaly is a *scrape* defect, not a source revision.)
* New this run: the GitHub mirror's `latest_date` is **08-11** while the primary INSP sitreps reach
  **08-15**, so the last four cohort-week days come from direct grid scrapes rather than the
  curated mirror — which is exactly where the column mis-assignment arose (§10.8).

### 3.5 Death-attribution signals — adverse, and now clearly diverging from the case signals

* A **death-only batch on 2026-08-09** (+59 excess, 2.64× trailing median) with **no matching case
  batch** — the classic retrospective-attribution signature (community death → safe-burial swab →
  lab → attribution), and the first death batch since 2026-07-22.
* Weekly deaths/cases held at **0.556** (from 0.562) even as cases rose 60%; the **4-week pooled
  ratio rose again**, 0.5318 → **0.5363**.
* Cumulative apparent CFR: 0.4421 (08-01) → 0.4552 (08-08) = **+0.00187/day**; then 0.4552 →
  **0.4702** (08-15) = **+0.00214/day**. The drift **accelerated** — retrospective attribution onto
  older cohorts is arriving faster, not slower.
* Resolved-outcome CFR 0.7006 (08-01) → 0.6983 (08-08) → **0.6909** (08-15), with recoveries up
  **+212** this week (vs +120 last). The discharge pipeline is out-running the death pipeline again,
  which is the one favourable death-side signal.

Net: the death `w_slow` is nudged **up** 0.43 → **0.45** and μ₂ 20.5 → **21.0** — the first
lengthening in this file's history, and deliberately opposite in sign to the case-side move.

### 3.6 Uganda

Nothing in the numbers moved: cumulative 20 cases / 2 deaths, 18 recoveries, 0 admissions, 0 active
contacts, 2482 persons tested. What moved is the **clock**: the dashboard stall is now **21 days**
and it is **58 days** since the last case — see §6.

---

## 4. The delay PMF

Structure (per country × metric), over events that are **ever** reported:

> delay ~ (1 − w_slow) · Gamma(mean μ₁, CV c₁) + w_slow · Gamma(mean μ₂, CV c₂)

plus **w_never** = fraction of TRUE events *never* captured, and a report-availability grid (§4.1).
Onset days within the week are weighted by the within-week growth r. Every parameter is drawn —
400,000 Monte-Carlo draws, seed 20260818 — so intervals reflect genuine delay uncertainty, not
Poisson noise.

| | DRC cases | DRC deaths | Uganda cases | Uganda deaths |
|---|---|---|---|---|
| μ₁ (median, 90%) | **7.3 d (5.4–10.4)** | 5.0 d (3.0–7.5) | 5.0 d (3.5–8.0) | 6.0 d (4.0–9.0) |
| c₁ | 0.65 | 0.70 | 0.60 | 0.60 |
| μ₂ (median, 90%) | **24 d (15.5–36)** | **21.0 d (13.5–32)** | 16 d (10–26) | 18 d (11–28) |
| c₂ | 0.50 | 0.55 | 0.60 | 0.60 |
| w_slow (mean, sd) | **0.175 (0.070)** | **0.45 (0.10)** | 0.10 (0.05) | 0.32 (0.10) |
| w_never (mean, sd) — *imported, §1.1* | 0.413 (0.109) | 0.260 (0.089) | 0.106 (0.083) | 0.083 (0.088) |
| report availability | daily, lag U(0.5, 2.0) d | daily, lag U(0.5, 2.0) d | stalled renewal, §4.1 | stalled renewal, §4.1 |
| within-week growth r | **1.00 (0.86–1.16)** | **1.00 (0.86–1.16)** | 1.00 (0.85–1.18) | 1.00 (0.85–1.18) |
| **implied mean delay** | **10.3 d (90% 7.5–14.3)** | **12.2 d (90% 8.2–18.6)** | 6.2 d (4.2–8.9) | 9.9 d (6.8–14.7) |

**Where the numbers come from.**

* **μ₁ = 7.3 d (DRC cases)**, trimmed 0.2 d from last run's 7.5 d, and **μ₂ = 24 d,
  w_slow = 0.175** (from 25 d / 0.19). Evidence: the identifiable case-batch share fell again to
  **11.8%** (§3.2, a lower bound), **24 dump-free days for cases**, and — the new signal — **every
  convolution fit now UNDER-predicts the last observed week** (+63 to +138; §5a), the *opposite*
  sign to every fit a week ago, which is what happens when reports arrive faster than the assumed
  PMF. Tariq et al. document *monotone* shortening as a response matures (17.4 wk → 3.3 wk, 81.1%
  decline) and their mature-response mean of **3.3 weeks (23 d)** sets the location of the
  retrospective component. Resulting overall mean **10.3 d**, just below the 11.0 / 11.6 / 11.9 d
  literature band — appropriate for a daily-publishing, maturing response, and the single most
  consequential judgement here. It is deliberately a *small* cut: the pipeline signal has gone
  stale (§3.3) and the isolation stock may be re-pressurising, so there is no corroboration for a
  larger one.
* **Deaths move the other way: w_slow 0.43 → 0.45, μ₂ 20.5 → 21.0 d.** The fast component
  (μ₁ = 5 d) is the death of an *already-confirmed* case in an ETC — inside the surveillance system
  and into the next daily sitrep quickly. The slow component is community death → safe-burial swab
  → lab → attribution → batch reconciliation, the pathway Keita et al. and Dalziel et al. identify
  as the dominant loss channel. The lengthening is driven by the 08-09 death-only batch, the
  death-batch share rising 16.6% → 18.7%, the accelerating apparent-CFR drift and the 4-week pooled
  d/c ratio rising again (§3.5). Net effect: deaths have a **bigger head and a fatter tail** than
  cases — below, q₀ 0.120 vs 0.096 and q₃₊ 0.289 vs 0.183 — and their implied mean delay now
  **exceeds** the case delay by 1.9 d, where last week it exceeded it by only 0.8 d. This is
  precisely the "death attribution backfills differently from case confirmation" effect, and it is
  now measured rather than assumed.
* **r = 1.00 (0.86–1.16)** is the second large revision in two weeks (1.08 → 0.93 → 1.00) and is
  triangulated in §5 from readings that disagree in the *opposite* direction to last week: the
  CFR triangulation optimum **0.94** (current-week flows) / **0.96** (4-week pooled) / **1.04**
  (de-dumped death flow); the 2-week de-dumped block ratio **1.044/wk** (cases) and **1.077/wk**
  (deaths); 7- and 9-week de-dumped convolution fits **1.068 / 1.079**; Tikhonov deconvolution
  **1.06–1.08**; 12-week fits **1.117 / 1.146**; and the 7-week full-series fit **0.891** (an
  outlier dominated by the 07-22 dump). The naive weekly ratio **1.597** is deliberately **not**
  used: it is report-date lumpiness (§3.1). r = 1.00 is the centre of that spread; the 90%
  interval spans it. §5d shows the published fractions move by only ~0.01 across r ∈ [0.90, 1.10],
  so this is a much softer judgement for the CSV than for the implied counts.
* **w_never is imported, not fitted** — Beta priors matched to the medians and 90% widths of the
  same-date, same-anchor `forecasts/underreporting/2026-08-18_full.csv` (§1.1), so the §8 bridge is
  exact.

### 4.1 Report availability grids

Day 0 = Sun 2026-08-09.

* **DRC** — a sitrep every calendar day (§3.4). The report at the end of week +k has data cut
  **6 + 7k − L**, L ~ U(0.5, 2.0) d. Cuts ≈ 4.75, 11.75, 18.75, 25.75, 32.75.
* **Uganda — stalled renewal, with the truncation tightened.** The 2026-08-04 run's weekly-Tuesday
  grid was falsified and replaced last run by a renewal process of refreshes from the last observed
  one (2026-07-28 = **day −12** on this week's clock), with gap G ~ Gamma(mean μ_G, CV 0.5). The
  observed stall has extended from 14 to **21 days**, so the first gap is now conditioned on
  **G₁ > 21 d** (was 14 d) and the gap prior lengthened to μ_G ~ lognormal(**median 16 d**, 90%
  **9–29 d**) (was 14 d, 8–25 d) to match the cadence actually observed. As before a
  **responsiveness** s ~ Beta(mean 0.45, sd 0.28) interpolates each cut between that stalled grid
  (s = 0) and a fully current week-end report (s = 1),
  `cut_k = (1 − s)(last_refresh_≤k − U(0.25,1.5)) + s(6 + 7k − U(1,3))`.
  The s prior is left **unchanged for a third run** on purpose: the new evidence bears on the
  *quiescent* cadence, which is modelled explicitly, not on reactivity to a live case — which has
  never been observed, there having been no Ugandan case since 2026-06-21.

### 4.2 Resulting weekly PMF

q_j = P(an occurrence-week event is *first* reported in report-week j), at central parameters
(r = 1.00, before the w_never factor):

| j (weeks after occurrence week) | 0 | +1 | +2 | +3 | +4 | +5 |
|---|---|---|---|---|---|---|
| DRC **cases** q_j | 0.096 | 0.470 | 0.252 | 0.090 | 0.043 | 0.024 |
| DRC **deaths** q_j | 0.120 | 0.398 | 0.193 | 0.120 | 0.079 | 0.046 |

**Mapping to the reported quantities.** With C_k = median cumulative fraction of the week's
**true** events reported by the end of week +k (already including the (1 − w_never) factor):

* `unreported_this_week` (horizon 0) = 1 − C₀
* `late_report_fraction` (+k) = C_k − C_{k−1}
* `still_unreported_fraction` (+k) = 1 − C_k

Reading all three off the *same* median cumulative curve makes both coherence identities exact at
3 dp and forces `still_unreported` to be non-increasing. Monte-Carlo C_k medians:

| | C₀ | C₁ | C₂ | C₃ | C₄ |
|---|---|---|---|---|---|
| DRC cases | 0.056 | 0.328 | 0.476 | 0.531 | 0.557 |
| DRC deaths | 0.089 | 0.381 | 0.526 | 0.614 | 0.670 |
| Uganda cases | **0.006 †** | 0.351 | 0.775 | 0.856 | 0.885 |
| Uganda deaths | **0.006 †** | 0.232 | 0.638 | 0.778 | 0.849 |

(DRC cases C₀ = 0.056 reproduces the central-parameter q₀ × (1 − w_never) = 0.096 × 0.587 = 0.0564;
DRC deaths 0.120 × 0.740 = 0.0888.)

**† The Uganda floor.** Uganda's Monte-Carlo median C₀ is exactly **0.000** — no dashboard refresh
occurred inside the cohort week, and the median draw has none — which would place
`unreported_this_week` at the 1.000 extreme. C₀ is floored at **0.006** and every downstream median
is read off the *floored* curve, so the coherence identities stay exact while the published median
is 0.994 rather than 1.000. The identical 0.994 for Uganda cases and deaths is this floor, not a
coincidence: for both metrics the true value is "1, to within the floor".

Intervals are the Monte-Carlo marginal quantiles (5 / 25 / 75 / 95%), widened only where needed to
bracket the coherent median, and clipped into (0.002, 0.995) to avoid 0.00/1.00 extremes.

---

## 5. Calibration checks (`scripts/late_reporting_calibration_2026-08-18.py`)

**(a) Convolution fit — recovering the occurrence growth rate.** A log-quadratic weekly occurrence
curve N_w = exp(a + bw + cw²) convolved with the candidate PMF, least-squares fitted over a moving
window (Tariq/Yan/Bleichrodt/Chowell 2025; their DRC-Ebola window was m = 7), with the PMF's
internal r iterated to self-consistency:

| fit | window | terminal weekly growth | fitted N of the current week | residual on the last week |
|---|---|---|---|---|
| full series, full PMF | 7 wk | **0.891** | 536 | **+138** |
| de-dumped series, fast component only | 7 wk | **1.068** | 698 | **+98** |
| full series, full PMF | 9 wk | 0.988 | 641 | +108 |
| de-dumped, fast only | 9 wk | 1.079 | 710 | +95 |
| full series, full PMF | 12 wk | 1.117 | 807 | +63 |
| de-dumped, fast only | 12 wk | 1.146 | 788 | +71 |
| **deaths**, full series, full PMF | 9 wk | 0.897 | 300 | +82 |
| **deaths**, de-dumped, full PMF | 9 wk | **0.995** | 338 | +34 |

**Every residual has flipped sign.** A week ago all seven fits *over*-predicted the last observed
week by 41–89; this week all eight *under*-predict it by 34–138. A smooth trend now expects **less**
than was reported. Two readings of that are admissible — occurrence accelerated, or reports are
arriving faster than the PMF assumes — and §4 splits the difference by moving *both* r up and the
case delay down, modestly.

**(b) Regularised deconvolution.** Non-negative deconvolution with a second-difference Tikhonov
penalty gives terminal weekly occurrence growth **1.06–1.08 for cases** (λ ∈ {0.001 … 0.15},
N_last 620–728, essentially unchanged across three orders of magnitude of λ) and **1.06–1.09 for
deaths**; the de-dumped variants agree (1.06–1.08 / 1.08–1.09). As last week I read the λ-invariance
as the penalty pinning the terminal slope to the trend rather than as information — but note that
this run the deconvolution and the direct 2-week block reading (1.044–1.077/wk) *agree*, whereas
last week they disagreed. That agreement is the main reason r moved up.

**(c) CFR consistency pins the death PMF against the case PMF.** In steady state with weekly growth
r, the reported death:case ratio is CFR_asc · r^(−τ) · M_d/M_c, where M = Σ_j q_j r^(−j) and
τ = 9/7 weeks (WHO ERT 2014). The 4-week pooled reported ratio is **0.5363**. CFR_asc is anchored
three ways, all in-repo and all same-date: **p_obs = 0.515 [90% 0.425–0.605]** (the undercount run's
signal D1, the primary anchor); **p_bench · ρ_d/ρ_c = 0.400 × 0.740/0.587 = 0.504**, an independent
read agreeing to within 2%; and the resolved-outcome CFR **0.691**, an *upper bound only*
(recoveries backfill more slowly than deaths — 1580 of 4945 confirmed cases were still unresolved at
2026-08-15).

Over CFR_asc ∈ [0.425, 0.691] and r ∈ [0.85, 1.15] the admissible band is
**M_d/M_c ∈ [0.63, 1.51]**; the chosen specs deliver **M_d/M_c = 1.000** at r = 1.00, comfortably
inside it, and imply **CFR_asc = 0.536** — above p_obs's median 0.515 but well inside its 90%
interval and below the resolved bound.

The sharper version uses the **true** cohorts (§7). Its optimum has *not* followed the flow up:

| r | 0.87 | 0.90 | **0.93** | 0.96 | 0.99 | 1.02 | 1.05 | 1.08 | 1.14 |
|---|---|---|---|---|---|---|---|---|---|
| gap | 12.3% | 7.1% | **1.9%** | 3.3% | 8.5% | 13.7% | 18.8% | 24.0% | 34.3% |

with a minimum at **r = 0.94** (gap 0.17%); on 4-week-pooled flows **r = 0.96** (0.31%); on the
de-dumped death flow (removing the 08-09 batch) **r = 1.04** (0.22%). So the check brackets 1.00
rather than endorsing it, and at the published r = 1.00 the residual gap is **10.2%** (current week)
or **6.4%** (4-week pooled).

**This tension is named, and it is structural rather than a PMF problem.** At r = 1 exactly,
M_c = M_d = 1 and the check collapses to the **PMF-independent** identity
(reported d/c) · (ρ_c/ρ_d) / p_bench − 1. A residual gap at r = 1 is therefore information about
**p_bench and ρ_d/ρ_c**, not about the delay specification, and has three admissible readings:
(i) occurrence is in fact still declining slightly (r ≈ 0.94–0.96); (ii) the true BDBV CFR in this
outbreak exceeds the 0.400 historical pooled benchmark — plausible, given the undercount run's own
Beta(0.400, 0.065) prior reaching 0.509 at its 95th percentile; (iii) ρ_d/ρ_c is below 1.26. The
chosen r = 1.00 keeps (i) inside the 50% interval while letting the flow and deconvolution evidence
carry weight, and (ii)/(iii) are exactly the uncertainties the undercount run itself flags.

**(d) Sensitivity of the published fractions to r** — the reason this tension does not much matter
for the CSV:

| r | C₀ cases | C₁ cases | C₀ deaths | C₁ deaths | M_c | M_d | N_true cases | N_true deaths |
|---|---|---|---|---|---|---|---|---|
| 0.90 | 0.098 | 0.569 | 0.123 | 0.520 | 1.210 | 1.253 | 1036 | 441 |
| 0.95 | 0.097 | 0.567 | 0.121 | 0.519 | 1.094 | 1.111 | 1146 | 497 |
| **1.00** | **0.096** | **0.566** | **0.120** | **0.517** | 1.000 | 1.000 | **1254** | **553** |
| 1.05 | 0.094 | 0.564 | 0.118 | 0.516 | 0.922 | 0.910 | 1360 | 607 |
| 1.10 | 0.093 | 0.562 | 0.117 | 0.515 | 0.856 | 0.836 | 1465 | 661 |

C₀ moves by **0.005** across r ∈ [0.90, 1.10] while N_true moves by **~40%**. **The published
fractions are robust to r; the implied counts of §7 are not.**

**(e) Own-week share of the current report.** At r = 1.00 the steady-state share of a report week's
total belonging to its *own* occurrence week is q₀/M = 0.096 for cases and 0.120 for deaths. So of
the 736 cases in the week ending 2026-08-15, only ~**70** are current-cohort and ~**666** are late
reports of earlier weeks; of the 409 deaths, ~**49** are current-cohort. This is
`unreported_this_week ≈ 0.94` seen from the other side, and it is why a *rising* report-date series
is only weak evidence that the current cohort is large.

---

## 6. Uganda specifics — the stall has lengthened, the outbreak clock has run out

Uganda's *epidemiological* delay is short: cases would arise among traced contacts (831 listed, 821
through 21-day follow-up, 2482 persons tested, 594/604 alerts verified), so onset→confirmation is
~5 d. The binding constraint is the **publication cut-off**, and it has got worse again.

The dashboard's as-of date has now been **2026-07-28 for three consecutive scrapes** (repo syncs
dated 07-28, 08-11 and 08-18), with `dashboard_updated_relative` moving 7 d → 10 d → **"Updated 21
days ago"**, a case series still ending 2026-07-28 with the same 66 rows, and still only two
byte-identical snapshots in `numerical_values.csv`.

Two consequences:

1. **`unreported_this_week` → ~1.** The last Uganda publication is as-of 2026-07-28, **twelve days
   before the cohort week even starts**. No report was published inside the week ending 2026-08-15,
   so *by construction* none of that week's occurrences could appear in it. The published 0.994 is
   the floor described in §4.2, not a modelled near-miss. (Last week the gap was five days; the
   direction of travel is unambiguous.)
2. **The recoverable mass shifts later and gets no more certain.** Conditioning the first refresh
   gap on the observed ≥21-day stall pushes the median first refresh out of week +1 and into
   week +2: the median late-report fractions move from (0.396, 0.380) at +1/+2 last week to
   **(0.345, 0.424)** for cases, and from (0.265, 0.377) to **(0.226, 0.406)** for deaths. The
   **intervals remain extremely wide and strongly skewed** (e.g. cases late_+1 90% interval
   0.002–0.769; still_+1 hi50 at the 0.995 clip), which is the honest representation of "we do not
   know when, or whether, this channel resumes". `still_unreported_+4` edges up 0.113 → **0.115**
   (cases) and 0.147 → **0.151** (deaths).

**Caveat on the cohort.** Last case 2026-06-21 — **58 days** ago; six observed zero epi weeks; 0
active contacts; 0 admissions; 18/20 recovered; the **42-day countdown completed 2026-08-02**, a
full week before this cohort week began. The true Uganda cohort for this week is almost certainly
**zero**, so these rows are a conditional profile with implied late counts ≈ 0. The lengthening
stall is at least as consistent with a dashboard being wound down after an outbreak has ended as
with a surveillance failure — which is why the *quiescent* gap prior was lengthened while the
**responsiveness** prior s (mean 0.45, sd 0.28) was left alone: a resurgent Ugandan case would be a
high-salience event that might well be announced through faster channels than this dashboard.

---

## 7. Results and implied counts

| country | metric | unreported_this_week (median) | 50% | 90% | late +1 / +2 / +3 / +4 | still +1 / +2 / +3 / +4 |
|---|---|---|---|---|---|---|
| DRC | cases | **0.944** | 0.923–0.962 | 0.885–0.979 | 0.272 / 0.148 / 0.055 / 0.026 | 0.672 / 0.524 / 0.469 / **0.443** |
| DRC | deaths | **0.911** | 0.881–0.936 | 0.830–0.964 | 0.292 / 0.145 / 0.088 / 0.056 | 0.619 / 0.474 / 0.386 / **0.330** |
| Uganda | cases | **0.994** | 0.994–0.995 | 0.962–0.995 | 0.345 / 0.424 / 0.081 / 0.029 | 0.649 / 0.225 / 0.144 / **0.115** |
| Uganda | deaths | **0.994** | 0.994–0.995 | 0.978–0.995 | 0.226 / 0.406 / 0.140 / 0.071 | 0.768 / 0.362 / 0.222 / **0.151** |

The **recoverable** share of the missing mass — Σ late(+1..+4) — is **0.501** (DRC cases),
**0.581** (DRC deaths), **0.879** (Uganda cases) and **0.843** (Uganda deaths) of the week's true
cohort. For DRC cases slightly over half of what is missing today comes back within four weeks; for
DRC deaths ~64% does; for Uganda the recoverable share dominates because its residual is almost
entirely the (small) permanent tail plus publication risk.

Coherence holds exactly for all four: Σ late(+1..+4) + still(+4) = unreported_this_week, and
still(+k) = unreported − Σ_{j≤k} late(+j), with still non-increasing
(`scripts/late_reporting_selfcheck_2026-08-18.py`: all 36 rows pass).

### Implied counts (context only — the CSV carries fractions)

Cohort-week report-date flow: **736 cases** and **409 deaths** (of which ~59 deaths are the 08-09
batch, so the de-dumped death flow is **350**). Dividing by M (r = 1.00: M_c = M_d = 1.000) and by
(1 − w_never):

* **DRC cases:** N_true(week ending 2026-08-15) ≈ **1247** (736 / 1.000 / 0.590). Of these only
  ~**70** were in the 2026-08-15 sitrep N°93; ~**339** arrive by 08-22, ~**185** by 08-29, ~**69**
  by 09-05, ~**32** by 09-12; ~**553** still missing at +4, of which ~**511** permanently. So
  roughly **625 late case reports attributable to this one week alone** will surface in the INSP
  sitreps for the weeks ending 08-22 → 09-12, on top of those weeks' own on-time flow. (Last
  week's cohort was estimated at ~670 — but most of that near-doubling is the change in r plus the
  60% jump in reported flow, not a measured doubling of occurrence; under a *single* consistent
  spec the implied occurrence ratio is the two-week de-dumped block ratio ~1.09, not 1.86.
  See §10.2.)
* **DRC deaths:** N_true ≈ **547** (409 / 1.000 / 0.747). ~**49** on time; late
  ~**160 / 79 / 48 / 31** = about **318 late death reports** over the four weeks; ~**181** still
  missing at +4, ~**138** permanently.
  Cross-check on the true cohort: 547/1247 = **0.439** against the undercount estimator's benchmark
  CFR shifted for the onset→death interval, 0.400 × 1.00^(−9/7) = **0.400** — a **9.7% gap**, the
  §5c tension. On the de-dumped death flow (350) the cohort is ~469 and the ratio 0.376, a **−6%**
  gap the other way; the truth is bracketed. (The resolved-outcome 0.691 of §3.5 is the CFR among
  **ascertained** cases and must not be applied to the true cohort.)
* **Uganda:** cohort ≈ 0 for both metrics; implied late counts ≈ 0.

**How fast each backfills.** Against the *recoverable* mass, **DRC cases recover 84% of it within
two weeks** (0.272 + 0.148 = 0.420 of 0.501) — a fast 1–2-week lab catch-up riding on a thin
3–4-week retrospective tail, consistent with Tang et al.'s L = 14 d target lag for confirmed-case
streams — but 0.443 of the cohort is still missing at +4, most of it permanently. **DRC deaths
recover only 75% by +2** (0.437 of 0.581) and carry visibly more mass at +3/+4 (0.088 / 0.056 vs
0.055 / 0.026 for cases), yet leave a *smaller* residual (0.330), because fewer deaths than cases
are permanently lost. Uganda's median profile is now **slower at +1 and faster at +2** than last
week (the stall pushed the first refresh out a week) but starts from a cut-off twelve days *before*
the week began, so its horizon-0 is the highest of the four and its intervals by far the widest.

---

## 8. Recoverable delay vs permanent undercount — keep these separate

Everything above is **recoverable backfill**: cases and deaths that *will* be reported, just not
yet. It is a different quantity from the **permanent undercount** (events never captured at all),
which is estimated separately.

The bridge is `still_unreported_fraction` at **+4**, and it decomposes cleanly:

| | still_unreported_+4 | = permanent (imported, realised MC median) | + pipeline beyond +4 |
|---|---|---|---|
| DRC cases | **0.443** | 0.410 | 0.033 |
| DRC deaths | **0.330** | 0.253 | 0.077 |
| Uganda cases | **0.115** | 0.086 | 0.029 |
| Uganda deaths | **0.151** | 0.053 | 0.098 |

The permanent column is **not estimated here** — it is the dedicated undercount estimator's
**same-date, same-anchor** output (§1.1, `forecasts/underreporting/2026-08-18_full.csv`), imported
so the two forecasts join up. In every case `still_unreported_+4 > permanent`, as it must be: the
residual at four weeks is the permanent loss *plus* whatever is still in the pipeline. The
pipeline-beyond-+4 term shrank once more for DRC cases (0.040 → **0.033**, thinner μ₂ tail) and
**grew** for DRC deaths (0.070 → **0.077**, the fattened death tail) — the two metrics diverging
again. (Against the imported *input* medians rather than the realised Monte-Carlo medians the same
decomposition reads 0.030 / 0.070 / 0.009 / 0.068; the difference is Beta-draw skew and is
immaterial.)

Two consequences for whoever combines these outputs:

1. **Do not add the two files' numbers together.** `still_unreported_+4` already *contains* the
   permanent undercount; the marginal information this file adds over the undercount estimator is
   the 0.501 / 0.581 recoverable share and its weekly shape.
2. **Possible conservatism.** The undercount estimator derives its ρ by comparing the *current
   ledger* to a benchmark, so if any part of its gap is in fact pipeline rather than permanent
   loss, the permanent column here is too high and the recoverable share correspondingly too low.
   That is also why my implied true weekly case cohort (1247) sits above what their cumulative
   correction alone would give — mine adds the not-yet-reported pipeline on top.

---

## 9. Material revisions vs the 2026-08-11 run

| quantity | 2026-08-11 | 2026-08-18 | driver |
|---|---|---|---|
| current_week_ending | 2026-08-08 | **2026-08-15** | grid advanced one week |
| anchor (DRC / Uganda) | 08-08 / 07-28 | **08-15 / 07-28** | 7 new DRC sitreps; **no** new Uganda snapshot |
| data repair | drop 08-06 | **drop 08-06 + re-assign deaths/recovered on 08-12…08-14** | scrapes of N°90–N°92 mapped the wrong grid cells; monotonicity bracket (§1.1); independently confirmed by the same-date undercount run |
| within-week growth r | 0.93 (0.78–1.12) | **1.00 (0.86–1.16)** | report flow reversed (461 → 736, ratio 1.597); 2-week de-dumped block 1.044–1.077/wk; deconvolution 1.06–1.08 now *agrees* with the block reading; **all** convolution residuals flipped sign; CFR triangulation stayed at 0.94–0.96 and is the dissenting reading (§5c) |
| DRC cases w_slow / μ₁ / μ₂ | 0.19 / 7.5 / 25 | **0.175 / 7.3 / 24** | case-batch share 13.4% → 11.8%; 24 dump-free days for cases; residual sign flip |
| DRC deaths w_slow / μ₂ | 0.43 / 20.5 | **0.45 / 21.0** | *lengthened* — first time in this file's history: a death-only batch on 08-09 (+59), death-batch share 16.6% → 18.7%, apparent-CFR drift accelerated +0.00187 → +0.00214/day, 4-week pooled d/c up again |
| implied mean delay, cases / deaths | 10.9 / 11.7 d | **10.3 / 12.2 d** | the two metrics now move in opposite directions; deaths overtake cases |
| Uganda cut-off model | stalled renewal, G₁ > 14 d | **stalled renewal, G₁ > 21 d, gap prior median 14 → 16 d** | dashboard as-of unchanged for a third scrape; "Updated 21 days ago" |
| implied CFR_asc from the specs | 0.480 (below p_obs 0.508) | **0.536 (above p_obs 0.515)** | r revision; the tension has reversed sign again and is now analysed structurally in §5c |
| w_never source | `underreporting/2026-08-11_full.csv` | **`underreporting/2026-08-18_full.csv` (same date, same anchors)** | the dedicated estimator has been re-run for today |
| w_never DRC cases / deaths | 0.403 / 0.249 | **0.413 / 0.260** | imported, not estimated here |
| w_never Uganda cases / deaths | 0.107 / 0.084 | **0.106 / 0.083** | imported, not estimated here |
| DRC cases unreported_this_week | 0.946 | **0.944** | shorter case delay, partly offset by r ≥ 1 shifting onset mass later and a thicker permanent tail |
| DRC deaths unreported_this_week | 0.904 | **0.911** | *rose* — longer death delay + thicker permanent tail, both adverse |
| Uganda cases / deaths unreported | 0.994 / 0.994 | **0.994 / 0.994** | still no report inside the cohort week (floor) |
| DRC cases / deaths still_+4 | 0.440 / 0.312 | **0.443 / 0.330** | thicker imported permanent tail for both; fattened death delay tail on top for deaths |
| Uganda cases / deaths still_+4 | 0.113 / 0.147 | **0.115 / 0.151** | longer publication stall |
| recoverable share, DRC cases / deaths | 0.506 / 0.592 | **0.501 / 0.581** | thicker permanent tail leaves less of the cohort recoverable |
| Monte-Carlo draws / seed | 400k / 20260811 | 400k / 20260818 | — |
| re-instated source | — | **Mizumoto 2019 "25.7 → 11.02 d"** | verified verbatim on the PMC full text this run; the 2026-08-11 run had dropped it as unverifiable |
| new source | — | **Tang et al. 2025, PLoS Comput Biol 21(11):e1013709** | revision-forecasting; L = 14 d target lag for confirmed-case streams vs 45–60 d for slow streams |

The DRC revisions **split by metric for the first time**: the case channel got modestly faster
(shorter delay, thinner batch share) while the death channel got slower (fresh batch, accelerating
retrospective attribution). Both were then pushed the same way by a slightly thicker imported
permanent tail. Net, the case horizon-0 fell 0.002 and the death horizon-0 rose 0.007. The Uganda
revision is small in the headline and entirely about the **publication channel**, not epidemiology.

---

## 10. Main uncertainties

1. **No reporting triangle.** The repo has report-date cumulative totals only — no line list, no
   onset dates, no revision history. The delay PMF therefore cannot be *estimated*, only
   constrained (literature shape + §3 batch arithmetic + §5 checks). This remains the single
   largest source of uncertainty and is why the 90% interval on DRC cases spans 0.885–0.979.
2. **Is the re-acceleration real, and what does it do to the level?** The routine report-date flow
   rose 60% week-on-week, but a large part of that is the 08-08 report being partial and 08-09
   catching up: the two-week de-dumped block rose only **9%** (cases). Because N_true = R/M(r), the
   *level* of the implied cohort is sensitive to r in a way the *fractions* are not (§5d: N_true
   1036 → 1465 across r ∈ [0.90, 1.10] while C₀ moves 0.005). **Treat the count arithmetic of §7 as
   far softer than the CSV**, and note that a genuine re-acceleration is a live possibility that the
   count-forecast and turning-point outputs should be read alongside.
3. **The CFR triangulation dissents.** It prefers r = 0.94–0.96 where every flow-based reading
   prefers ≥ 0.99, leaving a 6–10% gap at the published r = 1.00. §5c shows this gap is
   PMF-independent at r = 1 and therefore says something about p_bench (0.400) or ρ_d/ρ_c (1.26)
   rather than about the delay spec. If p_bench is in fact ~0.44 for this outbreak, the gap closes
   entirely at r = 1.00. This is a *named directional* uncertainty and it is the main reason r's
   90% interval reaches down to 0.86.
4. **Cohort definition.** Horizon 0 is large *because* the cohort is defined by onset/death date.
   Under a report-date reading ("what would a complete report for this week have shown"), the
   unreported fraction would be far smaller. The onset-based convention is deliberate and follows
   McGough et al. (2020) / Höhle & an der Heiden (2014).
5. **Death attribution is still the weakest-identified component** — but it is better identified
   this week than last. w_slow = 0.45 is pinned by the CFR cross-check (§5c), by the 08-09 batch's
   composition (a death-only batch with no case counterpart) and by the 07-22 batch's composition
   (236/369 = 0.64 deaths vs the 4-week report-date ratio 0.536), not by any direct observation of
   community-death swabbing in this outbreak. The signals now point clearly *against* shortening.
6. **Testing scale-up cuts both ways — and its meter is broken.** The investigation queue has not
   been published since 2026-08-05, so the strongest confounder (scale-up accelerating catch-up
   while surfacing older backlog) cannot be tracked this run. The only proxy is the inferred
   isolation stock rising 570 → 777, which if real argues for a fatter, not thinner, μ₂ tail. Both
   components are kept wide rather than picking a side.
7. **Uganda is conditional, and its channel is now three weeks dark.** With a near-certainly-empty
   cohort (58 days since the last case; 42-day countdown completed 16 days ago) the Uganda numbers
   are driven entirely by dashboard publication behaviour. The stalled-renewal model rests on a
   single observed stall during a zero-case lull, and the Beta(0.45, 0.28) responsiveness is the
   widest single judgement in the file — it is why Uganda's intervals are enormous (late_+1 90%
   interval 0.002–0.769 for cases) and why several of its interval endpoints sit at the
   0.002 / 0.995 clips. Uganda's horizon-0 median is a floored 1.
8. **Scrape quality is degrading at the leading edge.** The curated GitHub mirror now stops at
   08-11 while the sitreps run to 08-15, so the four most recent cohort-week days come from direct
   grid scrapes — and three of those four had mis-assigned columns (§1.1). The repair is
   well-founded (monotonicity, plus independent agreement with the same-date undercount run) and
   does not touch the weekly totals, but it means the within-week *shape* for deaths rests on
   repaired values, and it raises the prior that a similar defect could recur unnoticed.
9. **The imported permanent tail dominates `still_unreported_+4`.** `w_never` is a dependency, not
   an output. It is same-date and same-anchor, which removes staleness risk, but it is wide (DRC
   cases 90% 0.227–0.586; DRC deaths 0.133–0.425) and it has moved between every pair of runs (DRC
   deaths 0.218 → 0.262 → 0.249 → 0.260). If the undercount estimator is revised, this file's
   horizon-0 and still_+k move with it, while the late_report fractions scale roughly by
   (1 − w_never) and their *shape* does not change. Read the recoverable **share**
   (0.501 / 0.581) as this file's own contribution.
10. **Staleness at forecast_date.** DRC data are 3 days old and Uganda's 21 days old on 2026-08-18;
    by policy no web source was used to close either gap.
