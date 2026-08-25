# Reporting-delay / backfill nowcast — 2026 Bundibugyo EVD outbreak (DRC, Uganda)

**forecast_date:** 2026-08-25
**current_week_ending:** 2026-08-22 (MMWR-style epi week, Sun 2026-08-16 → Sat 2026-08-22)
**anchor_date:** DRC 2026-08-22 · Uganda 2026-07-28
**Output CSV:** `forecasts/future_underreporting/2026-08-25_full.csv` (36 rows = 18 per country)
**Prior run:** `reasoning/2026-08-18_future-underreporting-full.md` /
`forecasts/future_underreporting/2026-08-18_full.csv` — used as a prior, revisions itemised in §9.

> **What this is.** A nowcast of *recoverable* reporting delay for the **most recent week's
> occurrence cohort**: of the cases (deaths) that truly occurred in the week ending
> **2026-08-22**, what fraction was **not** in that week's report, and how that missing mass
> arrives as **late reports** over the following four weeks. It is **not** a four-week count
> forecast, and it is **not** the permanent undercount — see §8.

---

## 1. Sources

### 1.1 Outbreak data — repository only (no current-outbreak figures taken from the web)

| File | Content used | Provenance |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC daily cumulative confirmed cases / confirmed deaths / recovered / suspected / suspected-in-isolation / suspected-under-investigation, 2026-05-14 → **2026-08-22** (92 rows, 7 more than last run). Cohort-week boundary values after repair: cases **4945 (08-15) → 5458 (08-21, six days)**, deaths **2325 → 2642**, recoveries **1040 → 1200** | INSP DRC sitreps, mirrored at `https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/` |
| `data/processed/DRC_numerical_data_daily_metadata.json` | GitHub mirror `latest_date` **2026-08-20** for cases (5375), deaths (2557), recoveries (1167) and isolation (737) — the mirror lags the primary source by 2 days. `insp_fallback` / `insp_gap_fallbacks` record the direct INSP grid scrapes filling 08-12…08-22: **N°90 = 08-12**, **N°91 = 08-13**, **N°92 = 08-14**, **N°94 = 08-16** (`https://insp.cd/sitrep-n094-mvebdb-16-08-2026/`), **N°96 = 08-18**, **N°99 = 08-21**, **N°100 = 08-22** (`https://insp.cd/sitrep-n0100-mvebdb-22-08-2026/`, the anchor report) | same |
| `data/processed/outdated_INSP_reports.csv` | Log of INSP sitreps superseded by revised re-issues. **Still 3 entries, latest `moved_at` 2026-07-28** — unchanged for a **fourth** consecutive week, i.e. no retrospective restatement of an already-published date | same |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new / cumulative confirmed cases, 2026-05-15 → **2026-07-28** (66 rows, **unchanged for a fourth run**); cumulative **20**; last day with a new case **2026-06-21** | Uganda MoH EVD dashboard |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Still only **two** snapshots (2026-07-21, 2026-07-28); cases 20, deaths 2, recoveries 18, admissions 0, active contacts 0, contacts listed 831, 21-day follow-up completed 821, imported 15, **local 5**, alerts 604 / verified 594. **The 2026-07-28 row was RETROSPECTIVELY REVISED in this week's sync**: `total_persons_tested` 2482 → **3525** (§3.7) | same |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | `dashboard_as_of_date` = **2026-07-28** (unchanged), `dashboard_updated_relative` = **"Updated 28 days ago"** (was 21), `case_series_end` = 2026-07-28, `case_series_rows` = 66 | same |

#### Data-quality decisions — six repairs, three of them new, all forced by monotonicity of a *cumulative* series

The scrape quality at the leading edge continued to degrade. `insp_gap_fallbacks` shows which rows
came from a **direct grid scrape** rather than the curated mirror, and it is exactly those rows that
carry mis-assigned columns. Every repair below is decided by a bracket that a cumulative series
cannot violate; the full print-out is section 0 of `scripts/late_reporting_evidence_2026-08-25.py`.

1. **2026-08-06 dropped (carried).** Cases 5 / deaths 53 / recovered 3 / suspected 4 / isolation 2 —
   two to three orders of magnitude below the surrounding series (08-04: 3973 / 1801 / 776; 08-08:
   4209 / 1916 / 828). A per-24 h or per-zone cell from SitRep N°84, not a national cumulative total.
2. **2026-08-12 / 08-13 / 08-14 (carried).** Deaths ← the value filed as "recovered"
   (2184 / 2214 / 2272), which is the only candidate inside the bracket
   **[2128 (08-11), 2325 (08-15)]**; 634 / 749 / 777 cannot be deaths, and neither candidate can be
   recoveries (bracket [918, 1040]).
3. **2026-08-18 (N°96) — NEW.** Filed as cases 5208, recovered 2476. Recoveries were **1091 on
   08-17** and **1152 on 08-19**, so 2476 is not a recovery count; deaths were **2420 (08-17)** and
   **2516 (08-19)**, and **2420 < 2476 < 2516**. So **deaths ← 2476**, recoveries missing. Cases
   5208 sits correctly between 5105 and 5290 and is kept.
4. **2026-08-21 (N°99) — NEW.** Filed as cases 2606, recovered 5458. Cases must be ≥ **5375**
   (08-20): only 5458 qualifies. Deaths must be ≥ **2557**: 2606 qualifies. So **cases ← 5458,
   deaths ← 2606**, recoveries missing.
5. **2026-08-22 (N°100, the anchor report) — NEW and consequential.** Filed as cases 2642, recovered
   1200. Cases must be ≥ **5458** (08-21) and **neither published number qualifies**; 2642 ≥ 2606 is
   a death count and 1200 ≥ 1167 is a recovery count. So **deaths ← 2642, recoveries ← 1200, and the
   cohort week's closing CASE value was not captured at all.**
   *Consequence, handled explicitly throughout:* the week's **case** total is observed over **six**
   days (08-16…08-21 = **513**, 85.5/day) and completed to seven days at that same rate → **598**.
   The week's **death** total needs no completion (2642 − 2325 = **317** over the full seven days).
   The calibration reports every case-side result for the completed 598 *and* the raw 513
   (`scripts/late_reporting_calibration_2026-08-25.py`, section d): the completion changes the
   implied **count** level by 17% and the published **fractions** not at all, because C_k depends on
   the delay PMF and the within-week onset weights, not on the cohort's size.

Resulting repaired series across the cohort week (all monotone):

| date | cases | deaths | recoveries | source |
|---|---|---|---|---|
| 2026-08-15 | 4945 | 2325 | 1040 | mirror |
| 2026-08-16 | 5021 | — | 1061 | N°94 scrape (correctly mapped) |
| 2026-08-17 | 5105 | 2420 | 1091 | mirror |
| 2026-08-18 | **5208** | **2476** ← "recovered" | — | N°96 scrape, repaired |
| 2026-08-19 | 5290 | 2516 | 1152 | mirror |
| 2026-08-20 | 5375 | 2557 | 1167 | mirror |
| 2026-08-21 | **5458** ← "recovered" | **2606** ← "cases" | — | N°99 scrape, repaired |
| 2026-08-22 | **missing** | **2642** ← "cases" | 1200 | N°100 scrape, repaired |

**One further in-repo input, for the permanent tail only.** The dedicated permanent-undercount
estimator's newest output, `forecasts/underreporting/2026-08-18_full.csv` /
`reasoning/2026-08-18_underreporting-full.md` (`quantity = underreporting_rate`). Unlike the last
three runs this one is **not same-date**: no 2026-08-25 undercount file exists yet, so its anchors
(DRC 2026-08-15, Uganda 2026-07-28) lag this run's DRC anchor by a week.

| | permanent never-captured fraction | 50% | 90% |
|---|---|---|---|
| DRC cases | **0.413** | 0.339–0.486 | 0.227–0.586 |
| DRC deaths | **0.260** | 0.202–0.324 | 0.133–0.425 |
| Uganda cases | **0.106** | 0.058–0.171 | 0.019–0.293 |
| Uganda deaths | **0.083** | 0.040–0.152 | 0.011–0.302 |

These are adopted as this model's `w_never`. The **medians are taken verbatim** — no drift is
invented for the missing week — but the Beta sd (matched as (hi90 − lo90)/3.29) is **inflated ×1.10**
to price the one-week anchor lag (`STALE_SD_INFLATE` in the nowcast script, which prints the
staleness flag at run time). That file also supplies the CFR cross-check inputs of §5c: benchmark
true BDBV CFR **p_bench = 0.400** (Beta mean 0.400, sd 0.065; pooled from the two prior
Bundibugyo-virus outbreaks), delay-adjusted CFR among **ascertained** cases
**p_obs = 0.515 [90% 0.425–0.605]**, and reporting rates **ρ_c = 0.587 / ρ_d = 0.740**.

### 1.2 Method and delay-shape literature (web)

Nowcasting / right-truncation method:

* **Tariq A, Yan P, Bleichrodt A, Chowell G (2025).** *Nowcast-It: A Practical Toolbox for
  Real-Time Adjustment of Reporting Delays in Epidemic Surveillance.* **Viruses** 17(12):1598.
  doi:10.3390/v17121598 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/>
  (**re-verified 2026-08-25**). Reverse-time-hazard estimation on a right-truncated reporting
  triangle: empirical conditional probability `ĝ_x = n_{+x}/N_{+x}` and adjustment
  `î_t = N(t;C) / ∏_{u=C−t+1}^{C}[1 − ĝ_u]`. Non-stationarity is handled by *"a variable reporting
  delay window, defined as 'm'"* over *"the most recent reporting periods (assuming relatively
  stable reporting delay patterns in the most recent reporting time periods)"*. Windows tried:
  *"7, 9, and 11 weeks, and 3, 6, and 8 weeks"*; for the **3 March 2019 DRC-Ebola** data **m = 7**
  was selected (MAE 1.66, MSE 15.13). This is why §5a fits **7-, 9- and 12-week** windows rather
  than the whole epidemic, and why the delay parameters are allowed to move each run.
* **baselinenowcast / epinowcast** — <https://www.epinowcast.org/posts/2025-08-17-baselinenowcast/>
  (**re-verified 2026-08-25**). Chain-ladder estimation of the delay PMF from a reporting triangle
  whose *"rows are 'reference times', e.g. symptom onset date or date of hospital admissions and
  columns are reporting delays"*, where *"the cases from the most recent time will be incomplete
  because cases reported with longer delays have yet to be observed"*. Motivates the explicit
  separation of a **delay** component from an **ascertainment** component used in §4.
* **Charniga K, Park SW, Akhmetzhanov AR, Cori A, Dushoff J, Funk S, Gostic KM, Linton NM, Lison A,
  Overton CE, Pulliam JRC, Ward T, Cauchemez S, Abbott S (2024).** *Best practices for estimating
  and reporting epidemiological delay distributions of infectious diseases using public health
  surveillance and healthcare data.* **arXiv:2405.08841** — <https://arxiv.org/abs/2405.08841>
  (**NEW this run**, retrieved 2026-08-25). Names the three biases that bear on this file:
  censoring; right truncation, since *"delays are often right truncated when being estimated in
  real time (not all events that have occurred have been observed yet)"*; and dynamical/temporal
  bias, *"during a rapidly growing or declining outbreak, [leading to] overrepresentation or
  underrepresentation, respectively, of recently infected cases in the data"*. **The declining half
  of that last clause is the relevant one this week** — the reported flow turned down — and it is
  why the within-week growth `r` is carried explicitly through the PMF rather than assumed 1.
* **Tang J, Rumack A, Wilder B, Rosenfeld R (2025).** *Real-time forecasting of data revisions in
  epidemic surveillance streams.* **PLoS Comput Biol** 21(11):e1013709.
  doi:10.1371/journal.pcbi.1013709 (carried, verified 2026-08-18). Target revision lag
  **L = 14 d for confirmed-case streams** against **L = 45 d / 60 d** for slower streams — external
  support for a fast 1–2-week catch-up plus a thinner multi-week tail, and a caution that
  death/administrative streams sit at the slow end.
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
| Akhmetzhanov AR, Lee H, Jung SM, Kayano T, Yuan B, Nishiura H (2019), *Analyzing and forecasting the Ebola incidence in North Kivu, DRC, from 2018–19 in real time*, **Epidemics** 27:123–131, doi:10.1016/j.epidem.2019.05.002, PMID 31080016 | Verbatim from the abstract: *"The mean reporting delay was estimated at **11.6 days (95% CI: 11.3, 11.9)** and the standard deviation was estimated to have changed from 26 November 2019 from **8.5–6.0 days**."* | **re-verified 2026-08-25** via the Europe PMC REST API (ScienceDirect returns 403 to automated fetches) |
| Tariq A, Roosa K, Mizumoto K, Chowell G (2019), *Assessing reporting delays and the effective reproduction number: the Ebola epidemic in DRC, May 2018–January 2019*, **Epidemics** 26:128–133, doi:10.1016/j.epidem.2019.01.003, PMID 30880169 | Verbatim: *"The average reporting delay exhibited **81.1% decline** from a mean of **17.4 weeks (95% CI 13-24.1)** in May, 2018 to **3.3 weeks (95% CI 2.7-4.2)** in September, 2018"*; carried figure **1.7 wk (= 11.9 d)** over the last 4 epidemic weeks | **re-verified 2026-08-25** via Europe PMC (the 81.1% / 17.4 wk / 3.3 wk figures verbatim in the abstract; the 1.7 wk figure carried from the 2026-08-18 run, not re-fetched) |
| Mizumoto K, Tariq A, Roosa K, Kong J, Yan P, Chowell G (2019), **Euro Surveill** 24(42):1900588, doi:10.2807/1560-7917.ES.2019.24.42.1900588 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC6807257/> | *"decline in the reporting delay from an average of **25.7 (CI: 17.4–36.04) days in February 2019** to **11.02 (CI: 10.28–11.8) days in September 2019"*| carried, verified verbatim 2026-08-18 |
| WHO Ebola Response Team (2014), **NEJM** 371:1481–95, doi:10.1056/NEJMoa1411100 | Onset→hospitalisation 5.3 → 4.3 d; hospitalisation→death 4.2 ± 6.4 d ⇒ onset→death **≈ 9 d** (τ in §5c) | carried |
| Keita M et al. (2021), **Emerg Infect Dis** 27(12):2988–98, doi:10.3201/eid2712.210290 | DRC EWARS: 194,768 alerts → 801 confirmed cases; **52,240 community deaths** among alerts — the community-death pathway motivating the death mixture's fat slow component | carried |
| Dalziel BD et al. (2018), **PLoS NTD** 12(1):e0006161, doi:10.1371/journal.pntd.0006161 | Sierra Leone 2014–16 district reporting rates 0.27–0.68 (Oct 2014) → ≥0.83 everywhere by Mar 2015; non-swabbed community deaths the main *permanent* loss | carried |

**Three mature-response DRC EVD benchmarks agree: 11.0 d, 11.6 d, 11.9 d.** All come from **weekly**
WHO sitreps and therefore carry up to a week of aggregation lag that does not apply to INSP's
**daily** publication, which is why the mean delay adopted below sits below that band.

**Deliberately not used.** A search for EVD delay-distribution methods surfaced items describing the
**current** outbreak (including a 2026 news item on a detection gap in DRC). None was opened and no
figure or parameter in this file comes from them; all outbreak arithmetic traces to
`data/processed/`. One search snippet quoted a *"mean reporting delay … 6.4 days (95% CI 5.8, 6.9)"*
for DRC EVD; it could not be attributed to a specific verified paper (the candidate article's
abstract does not contain it and the publisher blocks automated full-text access), so **it is not
used** anywhere in the specification.

### 1.3 Scripts (all date-labelled 2026-08-25)

* `scripts/late_reporting_evidence_2026-08-25.py` — data-quality repairs, per-day-normalised
  increments, MMWR weekly aggregates, dump detection, within-week smoothness, pipeline stocks, CFR
  trajectories, sitrep cadence, revision log, Uganda cadence.
* `scripts/late_reporting_calibration_2026-08-25.py` — convolution fits (7/9/12-week windows),
  Tikhonov deconvolution, log-linear daily regression, CFR triangulation (four variants),
  r-sensitivity, effect of the 08-22 case completion, PMF printout vs last run.
* `scripts/late_reporting_nowcast_2026-08-25.py` — the Monte-Carlo delay model that writes the CSV
  (400,000 draws, seed 20260825); imports `w_never` from the newest same-date-or-earlier
  permanent-undercount file and flags staleness.
* `scripts/late_reporting_selfcheck_2026-08-25.py` — CSV coherence / ordering / row-count / bridge
  checks plus the Uganda first-refresh diagnostic (**all 36 rows pass**).

---

## 2. Frame

* **Affected countries.**
  * **DRC** — active transmission; the reported flow **turned back down** this week (§3.1).
  * **Uganda** — retained per scope and for continuity, but it **fails an active-transmission test
    decisively**: no confirmed case since **2026-06-21** (**65 days** at forecast_date), four
    complete zero epi weeks in the observed series (ending 07-04 → 07-25) plus a zero 3-day partial
    to 07-28 and four further weeks with no data at all, 0 active contacts, 0 current admissions,
    821/831 contacts through 21-day follow-up, 18/20 recovered — and the **42-day
    (two-incubation-period) countdown from the last case completed 2026-08-02, twenty-three days
    ago and two full weeks before this cohort week began.** Its rows are therefore explicitly a
    *conditional-on-occurrence* delay profile ("*if* a case/death occurred in the week ending
    2026-08-22, what share would be missing"), not a claim that Ugandan events are being hidden.
    Uganda was never a medevac-only importation — **5 of its 20 cases were local** — so it is not
    excluded on that ground; it is flagged, not dropped.
  * No third country appears anywhere in `data/processed/`, and there is no imported/medevac-only
    case in the repo to exclude.
* **Current week.** MMWR-style Sun–Sat week **2026-08-16 → 2026-08-22**. 2026-08-22 is a Saturday,
  so this is the most recent *complete* epi week, and the DRC feed reaches exactly its last day for
  deaths and recoveries (one day short for cases — §1.1 repair 5).
* **Anchor.** DRC **2026-08-22**; Uganda **2026-07-28**. At forecast_date the DRC feed is 3 days
  stale and the Uganda feed **28 days** stale; neither gap is filled from the web.
* **The horizon-0 report.** For DRC this is **SitRep N°100 dated 2026-08-22**, named explicitly in
  the metadata (`insp_fallback.report_number = 100`) — the last report published *within* the cohort
  week; it is also the anchor, so the horizon-0 data cut is directly observed rather than inferred.
  For Uganda **no report was published inside the cohort week at all**: the dashboard's as-of date
  is 2026-07-28, **nineteen days before the week begins** (§6). That single fact drives Uganda's
  result.
* **Occurrence definition.** Cases = **date of symptom onset**; deaths = **date of death**. This is
  the standard nowcasting convention (McGough et al. 2020) and is what makes horizon 0 large: a
  case with onset on Sat 2026-08-22 has essentially no chance of being in the report dated
  2026-08-22.
* **Horizons.** +1 = 2026-08-29, +2 = 2026-09-05, +3 = 2026-09-12, +4 = 2026-09-19.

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
| 2026-08-15 | 736 | 409 | 0.556 | 212 | +59 d (08-09), deaths only |
| **2026-08-22** | **598** (513 obs. over 6 d × 7/6) | **317** (2642 − 2325) | **0.530** | 160 | **none — for either metric** |

**The headline change: the flow turned down and did so smoothly.** Per-day cases
105.1 → **85.5** (ratio **0.813**); per-day deaths 58.4 → **45.3** (ratio **0.775**, or **0.906**
against the de-dumped prior week of 350). No batch dump was detected for either metric.

Per-day increments inside the cohort week:

| date | cases | deaths |
|---|---|---|
| Sun 2026-08-16 | +76 | — (no death value; bridged 08-15→08-17 at 47.5/d) |
| Mon 08-17 | +84 | +95 over 2 d |
| Tue 08-18 | +103 | +56 |
| Wed 08-19 | +82 | +40 |
| Thu 08-20 | +85 | +41 |
| Fri 08-21 | +83 | +49 |
| Sat 08-22 | **not captured** | +36 |

### 3.2 Smoothness — the strongest new signal on the case side

The dump detector only sees *lumpy* backfill. A direct complement is the dispersion of the daily
flow inside each week (`scripts/late_reporting_evidence_2026-08-25.py`, section C):

| week ending | cases: per-day values | mean | sd | **CV** | max/median |
|---|---|---|---|---|---|
| 2026-08-01 | 62, 98, 82, 69, 74 | 76.9 | 12.3 | 0.160 | 1.32 |
| 2026-08-08 | 54, 72, 99, 59 | 71.0 | 17.4 | 0.246 | 1.51 |
| 2026-08-15 | 172, 68, 117, 99, 62, 116, 102 | 105.1 | 33.8 | 0.322 | 1.69 |
| **2026-08-22** | **76, 84, 103, 82, 85, 83** | **85.5** | **8.3** | **0.098** | **1.23** |

Deaths tell the same story more weakly: CV 0.178 → 0.201 → 0.312 → **0.148**.

**The cohort week's case flow is the smoothest in the entire series, by a factor of 1.6 against the
next-best week and 3.3 against the week before.** A metronomic 76 / 84 / 103 / 82 / 85 / 83 is what
a **diffuse, on-time** stream looks like; lumpy retrospective backfill produces the opposite. This
is the main evidence for shortening the case delay again — and it is *not* the same evidence as the
zero dump count, which is a detector artefact in part (below).

### 3.3 How much of the missing mass is *demonstrably* recoverable

Identifiable one-day batch excess as a share of reported flow (detector output only):

* 4 weeks ending **2026-08-22**: cases **0 / 2344 = 0.0%**; deaths **59 / 1237 = 4.8%**
* 4 weeks ending 2026-08-15: cases 306 / 2601 = 11.8%; deaths 261 / 1395 = 18.7%
* 4 weeks ending 2026-08-08: cases 306 / 2283 = 13.4%; deaths 202 / 1214 = 16.6%

Both shares fell sharply, because the 07-22 double dump (+306 c / +202 d) rolled out of the
four-week window and nothing replaced it. **Last case dump 2026-07-22 (31 days before the week
end); last death dump 2026-08-09 (13 days).**

**Two cautions, both applied as brakes in §4.** (i) These are **lower bounds** on the late share:
only *lumpy* backfill is visible in a report-date series; diffuse late reports are
indistinguishable from on-time ones. (ii) **The 0.0% case figure is partly an artefact.** The
detector runs on daily case increments, and **08-22 has no case value at all** (§1.1 repair 5), so
it could not fire on the cohort week's final day. The death channel, which *is* complete for the
week, genuinely shows no dump.

### 3.4 Pipeline pressure — the meter is still broken

`national_suspected_cases_under_investigation` has **no value after 2026-08-05** — now **20 days**
stale at forecast_date and 17 days before the week end. The last three readings were
13988 (08-01) → 14300 (08-03) → 13393 (08-04) → **14673 (08-05)**, i.e. the deceleration reported
last run (3.04 → 2.20 → 1.20 %/day) cannot be extended. The pending pool was last seen at 14673,
still ~25× the cohort week's 598 confirmations.

`national_suspected_cases_in_isolation`: 730 (08-15) → 782 (08-17) → 837 (08-19) → **737 (08-20)**,
then nothing on 08-21/08-22. Choppy with no trend; the "re-pressurising" reading of last week
(570 → 777) is **not** confirmed. This is used only to keep the μ₂ tails wide, never quantitatively.

### 3.5 Death-attribution signals — every one of them reversed

Last run the death channel was the one that got *worse*. This week all four signals turned:

* **Identifiable death-batch share 18.7% → 4.8%**, and no death batch inside the cohort week.
* **Apparent-CFR drift decelerated.** 0.4421 (08-01) → 0.4552 (08-08) = +0.00187/day;
  → 0.4702 (08-15) = **+0.00214/day**; → 0.4775 (08-21) = **+0.00122/day**. Retrospective
  attribution onto older cohorts is arriving *more slowly*, reversing last week's acceleration.
* **The 4-week pooled death:case ratio fell for the first time**, 0.5318 → 0.5363 → **0.5278**
  (on completed case totals); the weekly ratio fell 0.556 → **0.530**.
* **Resolved-outcome CFR** 0.6983 (08-08) → 0.6909 (08-15) → **0.6877** (08-22) — falling for a
  third week, with +160 recoveries (vs +212 last week) against +317 deaths.

Net: the death `w_slow` is cut **0.45 → 0.42** and μ₂ **21.0 → 20.5**, reversing last run's
lengthening and going slightly further. Deaths still carry a **fatter tail** than cases
(q₃₊ = 0.264 vs 0.171) — retrospective attribution has slowed, not stopped.

### 3.6 Cadence, and revisions checked directly against the repo's own history

* Sitrep numbering: **N°91 = 08-13 → N°100 = 08-22, nine reports across nine days** ⇒ INSP publishes
  **one sitrep per calendar day**, and the horizon-0 report is **N°100 = 08-22**.
* Publication lag L (data cut before the nominal report date) kept at **U(0.5, 2.0) d**.
* `outdated_INSP_reports.csv` is **unchanged for a fourth week** ⇒ no sitrep was re-issued in
  revised form.
* **New this run — the assumption was verified directly.** `git show` on this week's data sync
  (commit `37c5bae`, 2026-08-25) shows the DRC file gained seven new rows (08-16…08-22) and made
  exactly **one** change to a previously published row: 2026-08-15 gained
  `national_suspected_cases_in_isolation = 730`, a *fill-in* of a previously blank cell. The
  **cases / deaths / recoveries values for 2026-08-15 are byte-identical** (4945 / 2325 / 1040), so
  last week's cohort total of **736 cases and 409 deaths has not been revised**. Combined with a
  cumulative series that never decreases, this confirms the structural assumption behind the whole
  model: in this feed, backfill arrives as **positive increments on later dates**, never as a
  restatement of an already-published date. (The mis-assigned columns of §1.1 are a *scrape* defect,
  not a source revision, and the 08-12…08-14 values were unchanged by this sync.)

### 3.7 Uganda — the first observed revision in this feed

The published figures did not move: cumulative 20 cases / 2 deaths, 18 recoveries, 0 admissions, 0
active contacts, dashboard as-of 2026-07-28 for a fourth scrape.

**But one number did.** The same sync commit revised the *already-published* 2026-07-28 snapshot:
`total_persons_tested` **2482 → 3525** (+1043, +42%). This is the **first retrospective revision
anywhere in the Uganda feed**, and it matters for reasons that pull in opposite directions:

* It shows the dashboard's **content is still being maintained** even though its **as-of date stamp
  is frozen** at 2026-07-28. The "28-day stall" is therefore a stall in the *date stamp*, not proof
  that nobody is updating the page. This is the first *positive* evidence for the responsiveness
  parameter s (§4.1), which until now rested on no evidence at all — and it is why s is **retained
  at Beta(mean 0.45, sd 0.28)** rather than being cut as the lengthening stall would otherwise
  suggest.
* It is a **single field**, and a testing-volume field at that. The case series
  (`numerical_data_uganda_cases.csv`, 66 rows) and every case/death/recovery field were untouched.
  So it does not establish that a *case* would surface promptly, and the as-of-date renewal process
  of §4.1 is left as specified.

What otherwise moved is the **clock**: the stall is now **28 days** and it is **65 days** since the
last case (2026-06-21). The last **four complete** epi weeks in the observed series — ending
2026-07-04, 07-11, 07-18 and 07-25 — are all zero, as is the 3-day partial to 07-28; a further
**four** epi weeks (ending 08-01 → 08-22, this cohort week included) have **no Uganda data at all**.
See §6.

---

## 4. The delay PMF

Structure (per country × metric), over events that are **ever** reported:

> delay ~ (1 − w_slow) · Gamma(mean μ₁, CV c₁) + w_slow · Gamma(mean μ₂, CV c₂)

plus **w_never** = fraction of TRUE events *never* captured, and a report-availability grid (§4.1).
Onset days within the week are weighted by the within-week growth r. Every parameter is drawn —
400,000 Monte-Carlo draws, seed 20260825 — so intervals reflect genuine delay uncertainty, not
Poisson noise.

| | DRC cases | DRC deaths | Uganda cases | Uganda deaths |
|---|---|---|---|---|
| μ₁ (median, 90%) | **7.2 d (5.3–10.2)** | 5.0 d (3.0–7.5) | 5.0 d (3.5–8.0) | 6.0 d (4.0–9.0) |
| c₁ | 0.65 | 0.70 | 0.60 | 0.60 |
| μ₂ (median, 90%) | **23.5 d (15.0–35.5)** | **20.5 d (13.0–31.5)** | 16 d (10–26) | 18 d (11–28) |
| c₂ | 0.50 | 0.55 | 0.60 | 0.60 |
| w_slow (mean, sd) | **0.165 (0.070)** | **0.42 (0.10)** | 0.10 (0.05) | 0.32 (0.10) |
| w_never (mean, sd) — *imported, §1.1* | 0.413 (0.120) | 0.260 (0.098) | 0.106 (0.092) | 0.083 (0.097) |
| report availability | daily, lag U(0.5, 2.0) d | daily, lag U(0.5, 2.0) d | stalled renewal, §4.1 | stalled renewal, §4.1 |
| within-week growth r | **0.97 (0.85–1.12)** | **0.97 (0.85–1.12)** | 0.97 (0.84–1.14) | 0.97 (0.84–1.14) |
| **implied mean delay** | **9.9 d (90% 7.2–13.9)** | **11.5 d (90% 7.7–17.7)** | 6.2 d (4.2–8.9) | 9.9 d (6.8–14.7) |

**Where the numbers come from.**

* **μ₁ = 7.2 d, μ₂ = 23.5 d, w_slow = 0.165 (DRC cases)** — a **third consecutive small
  shortening**, 10.2 → **9.9 d** implied mean. The pro-shortening evidence is the smoothness result
  of §3.2 (cohort-week CV 0.098, the lowest in the series), 31 dump-free days for cases, and the
  fact that the convolution fits now **bracket zero on the last week** (§5a: residuals +4, −1, −24,
  −53 across windows, against a *uniform* +34…+138 under-prediction a week ago — the sign flip has
  been absorbed rather than continued). The brakes, and the reason the cut is only 0.3 d: the dump
  detector could not fire on 08-22 for cases (§3.3), the pipeline meter is 20 days dark (§3.4), and
  9.9 d already sits ~1.1–2.0 d below the three mature-response DRC EVD benchmarks (11.0 / 11.6 /
  11.9 d). The justification for sitting below them is unchanged: all three come from **weekly** WHO
  sitreps, whereas INSP publishes **daily**.
* **Deaths shorten too: w_slow 0.45 → 0.42, μ₂ 21.0 → 20.5 (12.2 → 11.5 d).** The fast component
  (μ₁ = 5 d) is the death of an *already-confirmed* case in an ETC — inside the surveillance system
  and into the next daily sitrep quickly. The slow component is community death → safe-burial swab →
  lab → attribution → batch reconciliation (Keita et al.; Dalziel et al.). The shortening is driven
  by all four reversals of §3.5. Deaths still have a **bigger head and a fatter tail** than cases
  (q₀ 0.127 vs 0.100; q₃₊ 0.264 vs 0.171) and their implied mean delay still **exceeds** the case
  delay, by 1.6 d (was 1.9 d). The metric-specific difference in backfill is measured, not assumed.
* **r = 0.97 (0.85–1.12)** — down from 1.00, and for the first time the readings **agree**:

  | reading | value |
  |---|---|
  | naive per-day report-flow ratio, cases / deaths | 0.813 / 0.775 (de-dumped deaths 0.906) |
  | 7- and 9-week full-series convolution fits, cases | 0.901 / 0.914 |
  | same, de-dumped + fast component only | 1.004 / 1.001 |
  | 12-week fits (full / de-dumped) | 1.041 / 1.084 |
  | 9-week death fits (full / de-dumped) | 0.869 / 0.955 |
  | Tikhonov deconvolution, cases and deaths | **1.06**, invariant across λ ∈ [0.001, 0.15] |
  | log-linear regression on daily per-day increments, cases (21 / 28 / 35 d) | 1.067 / 1.065 / 1.003 |
  | same, deaths | 0.951 / 1.051 / 1.002 |
  | **CFR triangulation — current week, de-dumped, 4-week pooled, and 6-day-completed** | **0.97, 0.97, 0.97, 0.97** (residual gaps 0.09–0.26%) |

  The CFR triangulation, which **dissented** last week (0.94 / 0.96 / 1.04 against a published 1.00,
  leaving a 6–10% residual), now lands on **0.97 in all four variants** with a residual under 0.3%.
  r = 0.97 is that optimum and sits inside the spread of every other reading. The naive 0.813 is
  deliberately **not** used: it is report-date lumpiness across the partial 08-08 week and its
  08-09 catch-up. §5d shows the published fractions move by ~0.005 across r ∈ [0.85, 1.05], so this
  is a much softer judgement for the CSV than for the implied counts.
* **w_never is imported, not fitted** — medians verbatim from
  `forecasts/underreporting/2026-08-18_full.csv`, Beta sd = (hi90 − lo90)/3.29 **× 1.10** for the
  one-week anchor lag (§1.1), so the §8 bridge is exact up to Beta-draw skew.

### 4.1 Report availability grids

Day 0 = Sun 2026-08-16.

* **DRC** — a sitrep every calendar day (§3.6). The report at the end of week +k has data cut
  **6 + 7k − L**, L ~ U(0.5, 2.0) d. Cuts ≈ 4.75, 11.75, 18.75, 25.75, 32.75.
* **Uganda — stalled renewal, truncation tightened again.** A renewal process of refreshes from the
  last observed one (2026-07-28 = **day −19** on this week's clock), gap G ~ Gamma(mean μ_G,
  CV 0.5). The observed stall has extended 14 → 21 → **28 days**, so the first gap is conditioned on
  **G₁ > 28 d** (was 21) and the quiescent gap prior lengthened to μ_G ~ lognormal(**median 20 d**,
  90% **12–34 d**) (was 16 d, 9–29 d) so that the prior is not in tension with its own truncation.
  A **responsiveness** s ~ Beta(mean 0.45, sd 0.28) interpolates each cut between that stalled grid
  (s = 0) and a fully current week-end report (s = 1),
  `cut_k = (1 − s)(last_refresh_≤k − U(0.25,1.5)) + s(6 + 7k − U(1,3))`.
  The s prior is left **unchanged for a fourth run**, and this run there is finally a positive
  reason rather than merely an absence of evidence: the 2026-07-28 snapshot was **retrospectively
  revised** in this week's sync (`total_persons_tested` 2482 → 3525, §3.7), so the page's content is
  still being maintained behind a frozen date stamp. That is evidence *for* residual responsiveness
  and against cutting s, even as the as-of-date stall lengthens. It is one field, and not a case
  field, so it does not alter the as-of-date renewal process above.

### 4.2 Resulting weekly PMF

q_j = P(an occurrence-week event is *first* reported in report-week j), at central parameters
(r = 0.97, before the w_never factor):

| j (weeks after occurrence week) | 0 | +1 | +2 | +3 | +4 | +5 |
|---|---|---|---|---|---|---|
| DRC **cases** q_j | 0.100 | 0.480 | 0.250 | 0.087 | 0.040 | 0.022 |
| DRC **deaths** q_j | 0.127 | 0.415 | 0.193 | 0.114 | 0.072 | 0.041 |

**Mapping to the reported quantities.** With C_k = median cumulative fraction of the week's
**true** events reported by the end of week +k (already including the (1 − w_never) factor):

* `unreported_this_week` (horizon 0) = 1 − C₀
* `late_report_fraction` (+k) = C_k − C_{k−1}
* `still_unreported_fraction` (+k) = 1 − C_k

Reading all three off the *same* median cumulative curve makes both coherence identities exact at
3 dp and forces `still_unreported` to be non-increasing. Monte-Carlo C_k medians:

| | C₀ | C₁ | C₂ | C₃ | C₄ |
|---|---|---|---|---|---|
| DRC cases | 0.058 | 0.336 | 0.483 | 0.536 | 0.561 |
| DRC deaths | 0.095 | 0.399 | 0.544 | 0.628 | 0.680 |
| Uganda cases | **0.006 †** | 0.064 | 0.756 | 0.848 | 0.884 |
| Uganda deaths | **0.006 †** | 0.039 | 0.614 | 0.764 | 0.842 |

(DRC cases C₀ = 0.058 reproduces the central-parameter q₀ × (1 − w_never) = 0.100 × 0.587 = 0.0587;
DRC deaths 0.127 × 0.740 = 0.0940.)

**† The Uganda floor.** Uganda's Monte-Carlo median C₀ is exactly **0.000** — no dashboard refresh
occurred inside the cohort week, and the median draw has none — which would place
`unreported_this_week` at the 1.000 extreme. C₀ is floored at **0.006** and every downstream median
is read off the *floored* curve, so the coherence identities stay exact while the published median
is 0.994 rather than 1.000. The identical 0.994 for Uganda cases and deaths is this floor, not a
coincidence.

Intervals are the Monte-Carlo marginal quantiles (5 / 25 / 75 / 95%), widened only where needed to
bracket the coherent median, and clipped into (0.002, 0.995) to avoid 0.00/1.00 extremes.

---

## 5. Calibration checks (`scripts/late_reporting_calibration_2026-08-25.py`)

**(a) Convolution fit — recovering the occurrence growth rate.** A log-quadratic weekly occurrence
curve N_w = exp(a + bw + cw²) convolved with the candidate PMF, least-squares fitted over a moving
window (Tariq/Yan/Bleichrodt/Chowell 2025; their DRC-Ebola window was m = 7), with the PMF's
internal r iterated to self-consistency:

| fit | window | terminal weekly growth | fitted N of the current week | residual on the last week |
|---|---|---|---|---|
| cases, full series, full PMF | 7 wk | 0.901 | 531 | **+4** |
| cases, de-dumped, fast component only | 7 wk | 1.004 | 632 | −24 |
| cases, full series, full PMF | 9 wk | 0.914 | 546 | **−1** |
| cases, de-dumped, fast only | 9 wk | 1.001 | 631 | −24 |
| cases, full series, full PMF | 12 wk | 1.041 | 705 | −53 |
| cases, de-dumped, fast only | 12 wk | 1.084 | 728 | −58 |
| **deaths**, full series, full PMF | 9 wk | 0.869 | 271 | **+0** |
| **deaths**, de-dumped, full PMF | 9 wk | 0.955 | 316 | **−3** |
| cases, RAW 6-day last week (no completion) | 9 wk | 0.848 | 439 | −24 |

**The residuals have collapsed.** A week ago every fit under-predicted the last observed week by
+34 to +138; this week they straddle zero, and the short-window fits reproduce it to within a
handful of cases or deaths (+4, −1, +0, −3). That is the strongest single indication that the
PMF-plus-trend specification is now well calibrated, and it is why the delay parameters were moved
only slightly rather than chased further. The short windows still read r ≈ 0.90 because the 07-22
dump week (residual +326 to +371) drags the quadratic down; the de-dumped versions read ≈ 1.00.

**(b) Regularised deconvolution.** Non-negative deconvolution with a second-difference Tikhonov
penalty gives terminal weekly occurrence growth **1.06 for both cases and deaths**, essentially
invariant across λ ∈ {0.001 … 0.15} (N_last 644–732 cases, 218–418 deaths); the de-dumped variants
agree. As in previous runs, the λ-invariance is read as the penalty pinning the terminal slope to
the trend rather than as independent information — which is why the deconvolution's 1.06 does not
outvote the CFR triangulation's 0.97.

**(c) CFR consistency pins the death PMF against the case PMF — and the tension has closed.** In
steady state with weekly growth r, the reported death:case ratio is CFR_asc · r^(−τ) · M_d/M_c,
where M = Σ_j q_j r^(−j) and τ = 9/7 weeks (WHO ERT 2014). The 4-week pooled reported ratio is
**0.5278**. CFR_asc is anchored three ways, all in-repo: **p_obs = 0.515 [90% 0.425–0.605]**;
**p_bench · ρ_d/ρ_c = 0.400 × 0.740/0.587 = 0.504**; and the resolved-outcome CFR **0.6877**, an
*upper bound only* (recoveries backfill more slowly than deaths — on the last fully consistent
mirror triple, 2026-08-20, **1651 of 5375** confirmed cases were still unresolved: 5375 − 2557 −
1167).

Over CFR_asc ∈ [0.425, 0.688] and r ∈ [0.80, 1.15] the admissible band is
**M_d/M_c ∈ [0.58, 1.49]**; the chosen specs deliver **M_d/M_c = 1.007** at r = 0.97, comfortably
inside it, and imply **CFR_asc = 0.504** — *identical* to the independent p_bench · ρ_d/ρ_c anchor
and well inside p_obs's 90% interval.

The sharper version uses the **true** cohorts (§7): at r = 0.97,
N_true(deaths)/N_true(cases) = 404/968 = **0.417** against the benchmark 0.400 · 0.97^(−9/7) =
**0.416** — a **0.26% gap**. The optimum is **r = 0.97 on all four flow variants** (current week
0.26%, de-dumped 0.26%, 4-week pooled 0.09%, 6-day-completed 0.26%).

**This is a material improvement on last run**, where the four variants scattered over 0.94–1.04 and
the published r = 1.00 left a 6–10% residual that had to be explained structurally. At r = 1 exactly
the check collapses to the **PMF-independent** identity
(reported d/c) · (ρ_c/ρ_d) / p_bench − 1, which now reads **5.0%** (current week) / **4.7%**
(4-week pooled), down from 10.2% / 6.4%. Setting r = 0.97 absorbs essentially all of it. The
remaining uncertainty in p_bench (0.400) and ρ_d/ρ_c (1.26) is unchanged and is the main reason r's
90% interval still reaches 0.85 and 1.12.

**(d) Sensitivity of the published fractions to r, and to the 08-22 case completion:**

| r | C₀ cases | C₁ cases | C₀ deaths | C₁ deaths | M_c | M_d | N_true cases | N_true deaths |
|---|---|---|---|---|---|---|---|---|
| 0.85 | 0.104 | 0.584 | 0.132 | 0.546 | 1.343 | 1.411 | 759 | 304 |
| 0.90 | 0.102 | 0.582 | 0.130 | 0.544 | 1.203 | 1.239 | 848 | 346 |
| 0.95 | 0.100 | 0.580 | 0.128 | 0.543 | 1.091 | 1.106 | 934 | 387 |
| **0.97** | **0.100** | **0.579** | **0.127** | **0.543** | 1.053 | 1.060 | **968** | **404** |
| 1.00 | 0.099 | 0.578 | 0.126 | 0.542 | 1.000 | 1.000 | 1020 | 428 |
| 1.05 | 0.097 | 0.577 | 0.125 | 0.541 | 0.924 | 0.914 | 1104 | 469 |

C₀ moves by **0.007** across r ∈ [0.85, 1.05] while N_true moves by **~45%**. And the 08-22 case
completion changes the case-side C_k by **exactly nothing** (the completion rescales the cohort, not
its delay profile) while moving N_true by 17% (934 from the completed 598 vs 801 from the raw 513,
at r = 0.95). **The published fractions are robust to both; the implied counts of §7 are not.**

**(e) Own-week share of the current report.** At r = 0.97 the steady-state share of a report week's
total belonging to its *own* occurrence week is q₀/M = 0.095 for cases and 0.120 for deaths. So of
the ~598 cases reported in the week ending 2026-08-22, only ~**57** are current-cohort and ~**541**
are late reports of earlier weeks; of the 317 deaths, ~**38** are current-cohort. This is
`unreported_this_week ≈ 0.94` seen from the other side, and it is why a *falling* report-date series
is only weak evidence that the current cohort is small.

---

## 6. Uganda specifics — a frozen date stamp, but not an abandoned page

Uganda's *epidemiological* delay is short: cases would arise among traced contacts (831 listed, 821
through 21-day follow-up, 3525 persons tested, 594/604 alerts verified), so onset→confirmation is
~5 d. The binding constraint is the **publication cut-off**, and it has got worse again.

The dashboard's as-of date has now been **2026-07-28 for four consecutive scrapes** (repo syncs
dated 07-28, 08-11, 08-18 and 08-25), with `dashboard_updated_relative` moving 7 d → 10 d → 21 d →
**"Updated 28 days ago"**, a case series still ending 2026-07-28 with the same 66 rows.

**The one thing that did change cuts the other way.** The 2026-07-28 snapshot's
`total_persons_tested` was revised **2482 → 3525** in this week's sync (§3.7) — the first
retrospective revision ever seen in this feed. So the page is being maintained; it is the *date
stamp* that is frozen, not the underlying data collection. This does not move the horizon-0 result
(an event in the week ending 08-22 still cannot appear in a report stamped 07-28) but it is the
reason the responsiveness prior s was **not** cut despite the lengthening stall (§4.1), and it is
why Uganda's upper interval endpoints remain as high as they are.

1. **`unreported_this_week` → ~1.** The last Uganda publication is as-of 2026-07-28, **nineteen days
   before the cohort week even starts**. No report was published inside the week ending 2026-08-22,
   so *by construction* none of that week's occurrences could appear in it. The published 0.994 is
   the floor of §4.2, not a modelled near-miss.
2. **The +1/+2 split moved sharply — and it is a boundary effect, not new information.** The
   self-check script reproduces the first-refresh distribution for both runs:

   | run | median first refresh | P(refresh ≤ day 13, i.e. within week +1) | P(≤ day 20) |
   |---|---|---|---|
   | 2026-08-18 (last refresh day −12, G₁ > 21, gap median 16 d) | day **13.7** | 0.446 | 0.783 |
   | **2026-08-25** (last refresh day −19, G₁ > 28, gap median 20 d) | day **14.8** | **0.386** | **0.726** |

   The *probability* of a week-+1 refresh fell only 0.446 → 0.386, but the **median** first refresh
   crossed the day-13 week boundary. Because the published medians are read off the median
   cumulative curve, the median late-report split flips from (0.345, 0.424) at +1/+2 to
   **(0.058, 0.692)** for cases and from (0.226, 0.406) to **(0.033, 0.575)** for deaths. **Read the
   Uganda +1/+2 medians as "the first refresh is now more likely than not to land in week +2", not
   as a six-fold change in evidence** — the 90% intervals (e.g. cases late_+1 spans 0.002–0.767)
   barely moved, which is the honest representation. `still_unreported_+4` edges up 0.115 → **0.116**
   (cases) and 0.151 → **0.158** (deaths).

**Caveat on the cohort.** Last case 2026-06-21 — **65 days** ago; four complete zero epi weeks
observed and four more with no data; 0 active contacts; 0 admissions; 18/20 recovered; the **42-day
countdown completed 2026-08-02**, two weeks before this cohort week began. The true Uganda cohort
for this week is almost certainly **zero**, so these rows are a conditional profile with implied
late counts ≈ 0. The lengthening stall is at least as consistent with a dashboard being wound down
after an outbreak has ended as with a surveillance failure — which is why the *quiescent* gap prior
was lengthened while the **responsiveness** prior s (mean 0.45, sd 0.28) was left alone: a resurgent
Ugandan case would be a high-salience event that might well be announced through faster channels
than this dashboard, and the persons-tested revision above shows the page is still being touched.

---

## 7. Results and implied counts

| country | metric | unreported_this_week (median) | 50% | 90% | late +1 / +2 / +3 / +4 | still +1 / +2 / +3 / +4 |
|---|---|---|---|---|---|---|
| DRC | cases | **0.942** | 0.920–0.960 | 0.880–0.979 | 0.278 / 0.147 / 0.053 / 0.025 | 0.664 / 0.517 / 0.464 / **0.439** |
| DRC | deaths | **0.905** | 0.874–0.932 | 0.820–0.961 | 0.304 / 0.145 / 0.084 / 0.052 | 0.601 / 0.456 / 0.372 / **0.320** |
| Uganda | cases | **0.994** | 0.994–0.995 | 0.981–0.995 | 0.058 / 0.692 / 0.092 / 0.036 | 0.936 / 0.244 / 0.152 / **0.116** |
| Uganda | deaths | **0.994** | 0.994–0.995 | 0.989–0.995 | 0.033 / 0.575 / 0.150 / 0.078 | 0.961 / 0.386 / 0.236 / **0.158** |

The **recoverable** share of the missing mass — Σ late(+1..+4) — is **0.503** (DRC cases),
**0.585** (DRC deaths), **0.878** (Uganda cases) and **0.836** (Uganda deaths) of the week's true
cohort. For DRC cases slightly over half of what is missing today comes back within four weeks; for
DRC deaths ~65% does; for Uganda the recoverable share dominates because its residual is almost
entirely the (small) permanent tail plus publication risk.

Coherence holds exactly for all four: Σ late(+1..+4) + still(+4) = unreported_this_week, and
still(+k) = unreported − Σ_{j≤k} late(+j), with still non-increasing
(`scripts/late_reporting_selfcheck_2026-08-25.py`: all 36 rows pass).

### Implied counts (context only — the CSV carries fractions)

Cohort-week report-date flow: **~598 cases** (513 over six days, completed at 85.5/day) and
**317 deaths**. No batch dump was detected in this week for either metric, so there is no de-dumped
variant. Dividing by M (r = 0.97: M_c = 1.053, M_d = 1.060) and by (1 − w_never):

* **DRC cases:** N_true(week ending 2026-08-22) ≈ **961** (598 / 1.053 / 0.591). Of these only
  ~**56** were in the 2026-08-22 sitrep N°100; ~**267** arrive by 08-29, ~**141** by 09-05, ~**51**
  by 09-12, ~**24** by 09-19; ~**422** still missing at +4, of which ~**393** permanently. So
  roughly **483 late case reports attributable to this one week alone** will surface in the INSP
  sitreps for the weeks ending 08-29 → 09-19, on top of those weeks' own on-time flow.
* **DRC deaths:** N_true ≈ **399** (317 / 1.060 / 0.749). ~**38** on time; late
  ~**121 / 58 / 34 / 21** = about **234 late death reports** over the four weeks; ~**128** still
  missing at +4, ~**100** permanently.
  Cross-check on the true cohort: 399/961 = **0.415** against 0.400 · 0.97^(−9/7) = **0.416** — a
  **0.2% gap**, the §5c agreement. (The resolved-outcome 0.688 of §3.5 is the CFR among
  **ascertained** cases and must not be applied to the true cohort.)
* **Week-on-week level.** Under *this* single spec the previous week's cohort re-reads as
  736/1.053/0.591 ≈ **1183** cases and 409/1.060/0.749 ≈ **515** deaths, so the crude cohort ratio is
  **0.81** (cases) / **0.78** (deaths) — but that is a report-date artefact of the partial 08-08 week
  and its 08-09 catch-up. The smooth fitted occurrence curve says **0.97/week**, and that is the
  more reliable read of *occurrence*. Treat all count arithmetic here as far softer than the CSV.
* **Uganda:** cohort ≈ 0 for both metrics; implied late counts ≈ 0.

**How fast each backfills.** Against the *recoverable* mass, **DRC cases recover 85% of it within
two weeks** (0.278 + 0.147 = 0.425 of 0.503) — a fast 1–2-week lab catch-up riding on a thin
3–4-week retrospective tail, consistent with Tang et al.'s L = 14 d target lag for confirmed-case
streams — but 0.439 of the cohort is still missing at +4, most of it permanently. **DRC deaths
recover 77% by +2** (0.449 of 0.585) and carry visibly more mass at +3/+4 (0.084 / 0.052 vs
0.053 / 0.025 for cases), yet leave a *smaller* residual (0.320), because fewer deaths than cases
are permanently lost. Uganda's median profile now puts nearly all of its recoverable mass in a
single week (+2), because that is when the stalled dashboard is most likely to refresh; its
horizon-0 is the highest of the four and its intervals by far the widest.

---

## 8. Recoverable delay vs permanent undercount — keep these separate

Everything above is **recoverable backfill**: cases and deaths that *will* be reported, just not
yet. It is a different quantity from the **permanent undercount** (events never captured at all),
which is estimated separately.

The bridge is `still_unreported_fraction` at **+4**, and it decomposes cleanly (permanent column =
the realised Monte-Carlo median of the imported w_never):

| | still_unreported_+4 | = permanent (imported) | + pipeline beyond +4 |
|---|---|---|---|
| DRC cases | **0.439** | 0.409 | 0.030 |
| DRC deaths | **0.320** | 0.251 | 0.069 |
| Uganda cases | **0.116** | 0.081 | 0.035 |
| Uganda deaths | **0.158** | 0.047 | 0.111 |

The permanent column is **not estimated here** — it is the dedicated undercount estimator's newest
in-repo output (§1.1, `forecasts/underreporting/2026-08-18_full.csv`, anchor 2026-08-15), imported
so the two forecasts join up. In every case `still_unreported_+4 > permanent`, as it must be: the
residual at four weeks is the permanent loss *plus* whatever is still in the pipeline. The
pipeline-beyond-+4 term is essentially unchanged for DRC cases (0.033 → **0.030**) and shrank for
DRC deaths (0.077 → **0.069**, the shortened death tail).

Two consequences for whoever combines these outputs:

1. **Do not add the two files' numbers together.** `still_unreported_+4` already *contains* the
   permanent undercount; the marginal information this file adds over the undercount estimator is
   the 0.503 / 0.585 recoverable share and its weekly shape.
2. **The permanent input is one run stale this week.** Its anchor (2026-08-15) precedes this run's
   DRC anchor (2026-08-22) by a week. Medians were taken verbatim rather than extrapolated, and the
   Beta sd inflated ×1.10; if the undercount estimator is re-run for 2026-08-25 with a materially
   different ρ, this file's horizon-0 and still_+k should be recomputed with it.

---

## 9. Material revisions vs the 2026-08-18 run

| quantity | 2026-08-18 | 2026-08-25 | driver |
|---|---|---|---|
| current_week_ending | 2026-08-15 | **2026-08-22** | grid advanced one week |
| anchor (DRC / Uganda) | 08-15 / 07-28 | **08-22 / 07-28** | 7 new DRC sitreps; **no** new Uganda snapshot |
| data repairs | drop 08-06; deaths/recovered re-assigned on 08-12…08-14 | **+ three new**: 08-18 (deaths ← "recovered"), 08-21 (cases ← "recovered", deaths ← "cases"), **08-22 cases not captured at all** | leading-edge grid scrapes; monotonicity brackets (§1.1) |
| current-week case total | 736 (7 full days) | **598** (513 over 6 d × 7/6) | 08-22 case value absent; both variants carried through §5 |
| within-week growth r | 1.00 (0.86–1.16) | **0.97 (0.85–1.12)** | flow turned down (105.1 → 85.5/day); CFR triangulation now **agrees at 0.97 on all four variants** (was 0.94/0.96/1.04 dissenting); convolution residuals collapsed from +34…+138 to +4…−58 |
| DRC cases w_slow / μ₁ / μ₂ | 0.175 / 7.3 / 24 | **0.165 / 7.2 / 23.5** | case-batch share 11.8% → 0.0% (with the artefact caveat); cohort-week daily CV **0.098**, lowest in the series; residuals now bracket zero |
| DRC deaths w_slow / μ₂ | 0.45 / 21.0 | **0.42 / 20.5** | *shortened*, reversing last run: death-batch share 18.7% → 4.8%; apparent-CFR drift +0.00214 → **+0.00122**/day; 4-week pooled d:c fell for the first time 0.5363 → 0.5278; resolved CFR 0.6909 → 0.6877 |
| implied mean delay, cases / deaths | 10.3 / 12.2 d | **9.9 / 11.5 d** | both metrics shortened this week; deaths still exceed cases, by 1.6 d (was 1.9) |
| implied CFR_asc from the specs | 0.536 (above p_obs 0.515, 6–10% residual) | **0.504** (= p_bench·ρ_d/ρ_c exactly; residual 0.26%) | the §5c tension has closed |
| Uganda cut-off model | G₁ > 21 d, gap median 16 d, last refresh day −12 | **G₁ > 28 d, gap median 20 d, last refresh day −19** | dashboard as-of unchanged for a fourth scrape; "Updated 28 days ago" |
| w_never source | `underreporting/2026-08-18_full.csv` (same date) | **same file, now one run stale**; medians verbatim, Beta sd ×1.10 | no 2026-08-25 undercount file exists yet |
| DRC cases unreported_this_week | 0.944 | **0.942** | shorter case delay, partly offset by r < 1 shifting onset mass earlier |
| DRC deaths unreported_this_week | 0.911 | **0.905** | *fell* — shorter death delay, reversing last week's rise |
| Uganda cases / deaths unreported | 0.994 / 0.994 | **0.994 / 0.994** | still no report inside the cohort week (floor) |
| DRC cases / deaths still_+4 | 0.443 / 0.330 | **0.439 / 0.320** | thinner delay tails; imported permanent tail unchanged |
| Uganda cases / deaths still_+4 | 0.115 / 0.151 | **0.116 / 0.158** | longer publication stall |
| recoverable share, DRC cases / deaths | 0.501 / 0.581 | **0.503 / 0.585** | marginally more of the missing mass is recoverable |
| Uganda late +1 / +2 (cases) | 0.345 / 0.424 | **0.058 / 0.692** | median first refresh crossed the week-+1 boundary (day 13.7 → 14.8); P(refresh in +1) only 0.446 → 0.386 — a **boundary effect**, §6 |
| revision evidence | inferred from `outdated_INSP_reports.csv` only | **verified against the repo's git history** (commit `37c5bae`) | DRC 08-15 cases/deaths/recoveries byte-identical ⇒ last week's 736/409 not revised (§3.6); Uganda 07-28 `total_persons_tested` 2482 → **3525**, the first revision ever seen in that feed (§3.7) |
| Monte-Carlo draws / seed | 400k / 20260811→20260818 | 400k / **20260825** | — |
| new source | Tang et al. 2025 | **Charniga et al. 2024, arXiv:2405.08841** | right truncation + dynamical bias in a *declining* outbreak — the case this week |

**Both DRC metrics moved the same way this week** (shorter delay), where last week they split. The
net effect on the headline is small — case horizon-0 fell 0.002 and death horizon-0 fell 0.006 —
because a shorter delay and an r below 1 push horizon-0 in opposite directions. The substantive
change is not the headline but the **coherence**: for the first time the CFR triangulation, the
convolution residuals and the flow readings agree on a single r.

---

## 10. Main uncertainties

1. **No reporting triangle.** The repo has report-date cumulative totals only — no line list, no
   onset dates, no revision history. The delay PMF therefore cannot be *estimated*, only
   constrained (literature shape + §3 arithmetic + §5 checks). This remains the single largest
   source of uncertainty and is why the 90% interval on DRC cases spans 0.880–0.979.
2. **The anchor report is missing its case count.** SitRep N°100 (08-22) yielded no usable
   cumulative case value, so the cohort week's case total rests on a six-day observation completed
   at the week's own mean rate. This has **no effect on the published fractions** (§5d) but a 17%
   effect on the implied counts, and — more importantly — it means the **dump detector could not
   fire on the cohort week's last day for cases**, so the "0.0% case-batch share" that helped
   justify shortening μ₁ is partly an artefact. That is why the cut was only 0.3 d.
3. **Scrape quality is degrading at the leading edge, and getting worse.** Last run three of the
   seven cohort-week days had mis-assigned columns; this run **three more** dates needed repair and
   one lost a metric entirely. Every repair is forced by a monotonicity bracket and none touches
   the week-boundary values used for the weekly totals — the opening boundary (08-15) is
   independently confirmed unchanged by the git history (§3.6) — but the prior that a similar defect
   could recur, or go unnoticed, has risen. If a future scrape mis-assigns a *week-boundary* value,
   the weekly arithmetic here would be wrong rather than merely incomplete. Note also that the
   repairs rest on brackets, not on labels: they establish which *metric* each number is, and they
   would not catch a value that is wrong but still monotone.
4. **Is the turn-down real?** The report-date flow fell 19% per day for cases and 22% for deaths,
   but a large part of the comparison is that the *previous* week was inflated by the 08-09 catch-up
   after the partial 08-08 week. Because N_true = R/M(r), the *level* of the implied cohort is
   sensitive to r in a way the *fractions* are not (§5d: N_true 759 → 1104 across r ∈ [0.85, 1.05]
   while C₀ moves 0.007). **Treat the count arithmetic of §7 as far softer than the CSV**, and read
   it alongside the count-forecast and turning-point outputs.
5. **Smoothness is suggestive, not decisive.** A CV of 0.098 is consistent with a diffuse, on-time
   reporting stream — but it is also consistent with a publication that has begun *smoothing or
   imputing* daily figures. Nothing in the repo distinguishes these. The interpretation adopted (the
   former) is the reason μ₁ was cut; if the latter is true the case delay is longer than published
   and horizon-0 is understated. This is the single most consequential judgement in the file.
6. **Death attribution remains the weakest-identified component**, though it is better identified
   than a week ago: w_slow = 0.42 is pinned by the CFR cross-check (§5c, now agreeing to 0.26%), by
   the absence of a death batch in the cohort week, and by the decelerating apparent-CFR drift —
   not by any direct observation of community-death swabbing in this outbreak. Thirteen days without
   a death batch is short by this series' standards (batches on 07-06, 07-22, 08-09 — roughly
   fortnightly), so a fresh one is not unlikely and would argue the tail back out.
7. **Testing scale-up cuts both ways — and its meter is still broken.** The investigation queue has
   not been published since 2026-08-05 (20 days), so the strongest confounder (scale-up
   accelerating catch-up while simultaneously surfacing older backlog) cannot be tracked. The
   isolation stock is choppy (730 → 782 → 837 → 737) and does **not** confirm last week's
   "re-pressurising" reading. Both components are kept wide rather than picking a side.
8. **Uganda is conditional, and its channel's date stamp is four weeks frozen.** With a
   near-certainly-empty cohort (65 days since the last case; the 42-day countdown completed 23 days
   ago) the Uganda numbers are driven entirely by dashboard publication behaviour. The
   stalled-renewal model rests on a single observed stall during a zero-case lull, and
   Beta(0.45, 0.28) responsiveness is the widest single judgement in the file — it is why Uganda's
   intervals are enormous and why several endpoints sit at the 0.002 / 0.995 clips. Uganda's
   horizon-0 median is a floored 1, and its +1/+2 median split is a **boundary effect** (§6) that
   should not be over-read. **A new ambiguity this run:** the 07-28 snapshot's `total_persons_tested`
   was revised 2482 → 3525 while the as-of date stayed put (§3.7). If the dashboard routinely
   updates content behind a frozen stamp, then the renewal process — which is keyed to the *as-of
   date* — understates how quickly a Ugandan case would become visible, and the true late_+1 would
   be higher than the published 0.058. One field is too thin a base to re-specify on; it is flagged
   rather than acted on, and it is the reason s was not cut.
9. **The imported permanent tail dominates `still_unreported_+4`, and this week it is stale.**
   `w_never` is a dependency, not an output. Its anchor lags this run's by a week; medians were
   taken verbatim and the sd inflated ×1.10 rather than a drift being invented. It is wide (DRC
   cases 90% 0.227–0.586; DRC deaths 0.133–0.425) and it has moved between every pair of runs. If
   the undercount estimator is revised, this file's horizon-0 and still_+k move with it, while the
   late_report fractions scale roughly by (1 − w_never) and their *shape* does not change. Read the
   recoverable **share** (0.503 / 0.585) as this file's own contribution.
10. **Cohort definition.** Horizon 0 is large *because* the cohort is defined by onset/death date.
    Under a report-date reading ("what would a complete report for this week have shown"), the
    unreported fraction would be far smaller. The onset-based convention is deliberate and follows
    McGough et al. (2020) / Höhle & an der Heiden (2014).
11. **Staleness at forecast_date.** DRC data are 3 days old and Uganda's 28 days old on 2026-08-25;
    by policy no web source was used to close either gap.
