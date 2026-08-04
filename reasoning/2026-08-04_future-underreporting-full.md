# Reporting-delay / backfill nowcast — 2026 Bundibugyo EVD outbreak (DRC, Uganda)

**forecast_date:** 2026-08-04
**current_week_ending:** 2026-08-01 (MMWR-style epi week, Sun 2026-07-26 → Sat 2026-08-01)
**anchor_date:** DRC 2026-08-02 · Uganda 2026-07-28
**Output CSV:** `forecasts/future_underreporting/2026-08-04_full.csv` (36 rows = 18 per country)
**Prior run:** `reasoning/2026-07-28_future-underreporting-full.md` / `forecasts/future_underreporting/2026-07-28_full.csv` — used as a prior, revisions itemised in §9.

> **What this is.** A nowcast of *recoverable* reporting delay for the **most recent week's
> occurrence cohort**: of the cases (deaths) that truly occurred in the week ending
> 2026-08-01, what fraction was **not** in that week's report, and how that missing mass
> arrives as **late reports** over the following four weeks. It is **not** a four-week count
> forecast, and it is **not** the permanent undercount — see §8.

---

## 1. Sources

### 1.1 Outbreak data — repository only (no current-outbreak figures taken from the web)

| File | Content used | Provenance |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC daily cumulative confirmed cases / confirmed deaths / recovered / suspected / suspected-in-isolation / suspected-under-investigation, 2026-05-14 → **2026-08-02** (73 daily rows, 7 more than last run) | INSP DRC sitreps, mirrored at `https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/` |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Confirms latest_date **2026-08-02**; latest values cases **3802**, deaths **1707**, recovered **727**, suspected 275, in isolation 707, under investigation **14466**. Latest report = **INSP SitRep N°80, 02-08-2026** (`https://insp.cd/sitrep-n080-mve-b_02-08-2026/`, PDF `https://insp.cd/wp-content/uploads/2026/08/SitRep_MVE_RDC_N_080_02-08-2026.pdf`). Also logs the gap-fallback scrape of **N°71, 24-07-2026** — the two numbers 9 days apart pin the sitrep series as strictly daily (§3.4) | same |
| `data/processed/outdated_INSP_reports.csv` | Log of INSP sitreps superseded by revised re-issues. **Still 3 entries, latest `moved_at` 2026-07-28** — i.e. *no* new retrospective restatement of a published date during the current week | same |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new / cumulative confirmed cases, 2026-05-15 → **2026-07-28** (66 rows); cumulative **20**; last day with a new case **2026-06-21** | Uganda MoH EVD dashboard |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | **Two** snapshots now: as-of **2026-07-21 (Tue)** and as-of **2026-07-28 (Tue)**, with byte-identical values (cases 20, deaths **2**, recoveries 18, current admissions **0**, active contacts under follow-up **0**, contacts listed 831, completed 21-day follow-up 821, imported 15, local 5, persons tested 2482, alerts 604 / verified 594). This second snapshot is the key new Uganda evidence (§6) | same |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | `dashboard_as_of_date` = **2026-07-28**, `dashboard_as_of_text` = "Tuesday, 28 July 2026", `dashboard_updated_relative` = **"Updated 7 days ago"** | same |

**One further in-repo input, for the permanent tail only:** the dedicated permanent-undercount
estimator's **same-date** output, `forecasts/underreporting/2026-08-04_full.csv` and
`reasoning/2026-08-04_underreporting-full.md` (`quantity = underreporting_rate`), whose anchor
dates match this run exactly (DRC 2026-08-02, Uganda 2026-07-28):

| | permanent never-captured fraction | 50% | 90% | (2026-07-28 value) |
|---|---|---|---|---|
| DRC cases | 0.417 | 0.342–0.490 | 0.228–0.590 | 0.406 |
| DRC deaths | **0.262** | 0.204–0.327 | 0.134–0.429 | 0.218 |
| Uganda cases | 0.118 | 0.068–0.184 | 0.025–0.304 | 0.128 |
| Uganda deaths | 0.093 | 0.047–0.165 | 0.015–0.316 | 0.101 |

These are adopted **verbatim** as this model's `w_never` (§4, Beta sd = (hi90 − lo90)/3.29) so
that `still_unreported_+4` is a genuine bridge to that estimate rather than an independently
invented number. Unlike the 2026-07-28 run — which had to import the previous week's file — the
bridge here is exact and same-anchor. The largest input move is **DRC deaths 0.218 → 0.262**,
which raises this file's death `still_unreported_+4` even though the death *delay* was shortened.

That file also supplies three quantities used in the CFR cross-check of §5c: the benchmark true
BDBV CFR **p_bench = 0.400** (pooled historical 76/193, per its source B3), the delay-adjusted CFR
among **ascertained** cases **p_obs = 0.510 [90% 0.435–0.615]** (its signal D1), and the reporting
rates ρ_c = 0.583 / ρ_d = 0.738.

### 1.2 Method and delay-shape literature (web; accessed 2026-08-04)

Nowcasting / right-truncation method:

* Höhle M, an der Heiden M (2014). *Bayesian nowcasting during the STEC O104:H4 outbreak in
  Germany, 2011.* **Biometrics** 70(4):993–1002. doi:10.1111/biom.12194 —
  <https://pubmed.ncbi.nlm.nih.gov/24930473/>. Right-truncation of the reporting-delay
  distribution handled in a Bayesian framework.
* McGough SF, Johansson MA, Lipsitch M, Menzies NA (2020). *Nowcasting by Bayesian Smoothing.*
  **PLoS Comput Biol** 16(4):e1007735. doi:10.1371/journal.pcbi.1007735 —
  <https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1007735>.
  Delay-probability vector β_d over a reporting triangle (Dirichlet prior); occurred-but-not-
  yet-reported estimated as N_t = Σ_d n_{t,d}. **This is the structure adopted here**, with the
  β_d supplied from literature + in-repo calibration rather than learned from a triangle
  (the repo holds no triangle — see §10.1).
* Günther F, Bender A, Katz K, Küchenhoff H, Höhle M (2021). *Nowcasting the COVID-19 pandemic in
  Bavaria.* **Biometrical Journal** 63(3):490–502. doi:10.1002/bimj.202000112 —
  <https://onlinelibrary.wiley.com/doi/10.1002/bimj.202000112>. Reporting intensity modelled as
  true incidence × a delay-specific reporting probability; the separation used in §4.
* **Tariq A, Yan P, Bleichrodt A, Chowell G (2025).** *Nowcast-It: A Practical Toolbox for
  Real-Time Adjustment of Reporting Delays in Epidemic Surveillance.* **Viruses** 17(12):1598.
  doi:10.3390/v17121598 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/>. **New citation
  this run.** Reverse-time-hazard estimation of the delay distribution from a right-truncated
  reporting triangle, demonstrated on WHO DRC Ebola sitrep data, and explicitly *non-stationary*:
  it recommends restricting estimation to a **moving window of the most recent 3–11 "reasonably
  stable" reporting weeks** rather than assuming stationarity across the epidemic. That window
  rule is why §5a fits the last 8 and 11 weeks rather than all 11+ weeks blindly, and why the
  delay parameters are allowed to shorten as the response matures (§4).
* `epinowcast` — <https://github.com/epinowcast/epinowcast>. Bayesian framework for nowcasting
  under reporting delays, right-truncation and incomplete ascertainment; motivates the explicit
  separation of a *delay* component from an *ascertainment* component used in §4.
* WHO Disease Outbreak News, Ebola DRC, 4 June 2020 —
  <https://www.who.int/emergencies/disease-outbreak-news/item/2020-DON278>: standard caveat
  *"Data in recent weeks are subject to delays in case confirmation and reporting, as well as
  ongoing data cleaning."*

EVD reporting-delay magnitudes (all DRC EVD unless noted):

| Source | Estimate |
|---|---|
| Akhmetzhanov AR, Lee H, Jung SM, Kayano T, Yuan B, Nishiura H (2019), **Epidemics**, doi:10.1016/j.epidem.2019.05.002, PMID 31080016 | North Kivu nowcast: onset→report **mean 11.6 d (95% CI 11.3–11.9)**, SD changing from **8.5 → 6.0 d** |
| Tariq A, Roosa K, Mizumoto K, Chowell G (2019), **Epidemics** 26:128–133, doi:10.1016/j.epidem.2019.01.003, PMID 30880169 (abstract re-read this run) | Reporting delay fell **81.1%**: mean **17.4 wk (95% CI 13–24.1)** May 2018 → **3.3 wk (95% CI 2.7–4.2)** Sept 2018 (F = 44.9, p = 0.0067) |
| Mizumoto K, Tariq A, Roosa K, Kong J, Yan P, Chowell G (2019), **Euro Surveill** 24(42):1900588, doi:10.2807/1560-7917.ES.2019.24.42.1900588 | Reporting delay fell from mean **25.7 d (CI 17.4–36.0)** Feb 2019 to **11.02 d (CI 10.28–11.8)** Sept 2019 |
| WHO Ebola Response Team (2014), **NEJM** 371:1481–95, doi:10.1056/NEJMoa1411100 | Onset→hospitalisation **5.3 d → 4.3 d**; hospitalisation→death **4.2 ± 6.4 d** ⇒ onset→death **≈ 9 d** (used as τ in §5c) |
| Keita M et al. (2021), **Emerg Infect Dis** 27(12):2988–98, doi:10.3201/eid2712.210290 | DRC EWARS: 194,768 alerts → 801 confirmed cases (0.4% yield); **52,240 community deaths** among alerts; ~92% of alerts failed the suspected-case definition because of *"a time lag of days between symptom onset … and the symptoms actually present during investigation"* |
| Dalziel BD et al. (2018), **PLoS NTD** 12(1):e0006161, doi:10.1371/journal.pntd.0006161 | Sierra Leone 2014–16 reporting **rates** by district: 0.27–0.68 (Oct 2014) rising to **0.96** (Western Area Urban, Jan 2015) and **≥0.83 in all districts** by Mar 2015; non-hospitalised / non-swabbed community deaths are the primary source of *permanent* loss |

Two search hits describing the *current* outbreak (WHO DON 2026-DON602/603/613/614; an ESCMID
rapid assessment in *Clin Microbiol Infect*; press coverage) were deliberately **not** used: no
figure, and no parameter, in this file comes from them. All outbreak arithmetic below traces to
`data/processed/`.

### 1.3 Scripts (all date-labelled 2026-08-04)

* `scripts/late_reporting_evidence_2026-08-04.py` — increments, MMWR weekly aggregates,
  backlog-dump detection, pipeline stock and CFR trajectories, Uganda cadence.
* `scripts/late_reporting_calibration_2026-08-04.py` — convolution fits, regularised
  deconvolution, CFR consistency, PMF printout.
* `scripts/late_reporting_nowcast_2026-08-04.py` — the Monte-Carlo delay model that writes the
  CSV (400,000 draws, seed 20260804).
* `scripts/late_reporting_selfcheck_2026-08-04.py` — CSV coherence / ordering / row-count checks
  (all 36 rows pass).

---

## 2. Frame

* **Affected countries.** **DRC** — active transmission, now decelerating rather than
  accelerating (§3.1). **Uganda** — retained per scope as the cross-border affected country
  (5 of its 20 cases were *local*, so this was never a medevac-only importation), but it now
  fails a strict active-transmission test: **no confirmed case since 2026-06-21**, **five
  consecutive zero epi weeks** (weeks ending 07-04, 07-11, 07-18, 07-25, 08-01), **0 active
  contacts**, **0 current admissions**, 821/831 contacts through 21-day follow-up, and the
  **42-day (two-incubation-period) countdown from the last case completed 2026-08-02**. Its rows
  are therefore explicitly a *conditional-on-occurrence* delay profile for a cohort that is
  almost certainly zero (§6), not a claim that Ugandan events are being hidden.
* **Current week.** MMWR-style Sun–Sat week **2026-07-26 → 2026-08-01**. 2026-08-01 is a
  Saturday, so this is the most recent *complete* epi week; the DRC anchor 2026-08-02 is the
  first day of the following week, so no partial week has to be extrapolated. (Last run's week
  ended 2026-07-25, exactly one week earlier — the grid is unchanged, just advanced.)
* **Anchor.** DRC **2026-08-02** (SitRep N°80). Uganda **2026-07-28** (dashboard as-of). At
  forecast_date the DRC feed is 2 days stale and the Uganda feed 7 days stale; neither gap is
  filled from the web.
* **The horizon-0 report.** For DRC this is the sitrep dated **2026-08-01** (N°79 by the
  numbering arithmetic of §3.4) — the last report published *within* the current week. The
  2026-08-02 sitrep is the anchor and is used as evidence, but it belongs to week +1 and is
  **not** the horizon-0 data cut. For Uganda the horizon-0 report is the **2026-07-28** dashboard
  snapshot, which spans only 3 of the current week's 7 days — the crux of §6.
* **Occurrence definition.** Cases = **date of symptom onset**; deaths = **date of death**. This
  is the standard nowcasting convention (McGough et al. 2020) and is what makes the horizon-0
  number large: a case with onset on Sat 2026-08-01 has essentially no chance of being in the
  report dated 2026-08-01.
* **Horizons.** +1 = 2026-08-08, +2 = 2026-08-15, +3 = 2026-08-22, +4 = 2026-08-29.

---

## 3. Truncation and delay-shape evidence (arithmetic)

### 3.1 Weekly report-date totals, DRC (MMWR Sun–Sat)

| week ending | new confirmed cases | new confirmed deaths | deaths/cases | identified dump excess |
|---|---|---|---|---|
| 2026-06-13 | 267 | 90 | 0.337 | — |
| 2026-06-20 | 221 | 73 | 0.330 | — |
| 2026-06-27 | 271 | 106 | 0.391 | — |
| 2026-07-04 | 287 | 146 | 0.509 | +36 c / +25 d (06-30) |
| 2026-07-11 | 365 | 196 | 0.537 | +42 c / +40 d (07-06) |
| 2026-07-18 | 418 | 228 | 0.545 | — |
| 2026-07-25 | 856 | 475 | 0.555 | **+306 c / +202 d (07-22)** |
| **2026-08-01** | **548** (3748 − 3200) | **252** (1657 − 1405) | **0.460** | **none detected** |

The headline change from last week: **the current week contains no backlog dump.** Every daily
increment in it sits at 0.66×–1.44× the trailing 7-observation median per-day rate; the detection
threshold is 2.5×. Removing the identified dumps, the "routine flow" series reads
… 418 (07-18) → **550** (07-25) → **548** (08-01), i.e. a weekly ratio of **0.996** against
geometric-mean routine growth of ~1.30 over the four weeks before that.

### 3.2 How much of the missing mass is *demonstrably* recoverable

Identifiable one-day batch excess as a share of reported flow:

* 4 weeks ending 2026-08-01: cases **348 / 2187 = 15.9%**; deaths **242 / 1151 = 21.0%**
* 4 weeks ending 2026-07-25 (last run's window): cases **384 / 1926 = 19.9%**; deaths **267 / 1045 = 25.6%**

Both fell by ~4–5 points. These remain **lower bounds** on the late share — only *lumpy* backfill
is visible in a report-date series; diffuse late reports are indistinguishable from on-time ones.
The direction of travel (batch share falling, no dump for 10 days) is the main reason `w_slow` is
cut for both metrics in §4.

### 3.3 Pipeline pressure — still large, growth decelerating

`national_suspected_cases_under_investigation`:

* 2026-07-13 **8382** → 2026-07-25 **12010**: +3628 (+43.3%) over 12 d = **+3.04%/day**
* 2026-07-25 **12010** → 2026-08-02 **14466**: +2456 (+20.4%) over 8 d = **+2.35%/day**

The pending pool is now **26× the current week's 548 confirmations** and still growing, though
~23% more slowly per day than in the previous window. The series is non-monotonic (dips at 07-17,
07-20, 07-23, 07-24), confirming it is a genuine pending *stock* rather than a cumulative count —
so a large recoverable backlog unambiguously remains, which is why `w_slow` is trimmed rather
than collapsed. `national_suspected_cases_in_isolation` eased 773 (07-25) → 690 (08-01) → 707
(08-02), so the growth is entirely in the *investigation* queue, not the isolation stock.

### 3.4 Reporting cadence, gaps, and the absence of revisions

* Sitrep **N°71 = 2026-07-24** and **N°80 = 2026-08-02** (both in the metadata's fallback log)
  are 9 numbers apart across 9 days ⇒ INSP published **one sitrep per calendar day** across the
  current week, and the horizon-0 report is **N°79 = 2026-08-01**.
* The repo's series is nevertheless **missing rows for 2026-07-28 and 2026-07-29**. This makes
  the 2026-07-30 increment (+245 cases / +100 deaths) a **3-day capture gap, not a dump**:
  per-day it is 81.7 cases (0.83× the trailing baseline of 98) and 33.3 deaths (0.74×). Treating
  it as a dump would have inflated `w_slow`; the evidence script's per-day normalisation avoids
  that.
* Publication lag L (data cut before the nominal report date) kept at **U(0.5, 2.0) d**.
* `outdated_INSP_reports.csv` is **unchanged since 2026-07-28** (3 entries) ⇒ no sitrep was
  re-issued in revised form during the current week. Combined with a cumulative series that never
  decreases, all observable backfill in this feed arrives as **positive increments**, never as a
  downward restatement.

### 3.5 Death-attribution signals (all pointing the same way, modestly)

* Cumulative apparent CFR: **0.354 (07-09) → 0.439 (07-25)** = +0.0053/day; then
  **0.439 (07-25) → 0.449 (08-02)** = **+0.0013/day** — a **4-fold slowdown**. In a growing
  epidemic a rising cumulative CFR is the signature of death attribution catching up
  retrospectively onto older cohorts; the slowdown says less of that is now arriving.
* Resolved-outcome CFR **turned down** for the first time: 1405/(1405+571) = **0.711** (07-25) →
  1657/(1657+708) = **0.701** (08-01) → 1707/(1707+727) = **0.701** (08-02). Recoveries added
  **+137** in the current week vs **+105** the week before, so the discharge pipeline is
  backfilling faster than the death pipeline.
* Weekly deaths/cases fell **0.555 → 0.460**; the smoother 4-week pooled ratio only eased
  **0.543 → 0.526**, and 2026-08-02 alone added **+50 deaths on +54 cases** (1.39× the trailing
  death baseline). Hence the death `w_slow` is cut only from 0.48 to 0.45, not further.

### 3.6 Uganda

Nothing moved except the clock: cumulative 20 cases / 2 deaths, 18 recoveries, 0 admissions, 0
active contacts, 2482 persons tested — identical in the 07-21 and 07-28 snapshots. Five
consecutive zero epi weeks; the 42-day countdown from the 2026-06-21 case completed 2026-08-02.
The *reporting-cadence* evidence, however, is new and decisive — see §6.

---

## 4. The delay PMF

Structure (per country × metric), over events that are **ever** reported:

> delay ~ (1 − w_slow) · Gamma(mean μ₁, CV c₁) + w_slow · Gamma(mean μ₂, CV c₂)

plus **w_never** = fraction of TRUE events *never* captured, and a report-availability grid
(§4.1). Onset days within the week are weighted by the within-week growth r (later onsets carry
more mass when r > 1, worsening truncation). Every parameter is drawn — 400,000 Monte-Carlo draws,
seed 20260804 — so intervals reflect genuine delay uncertainty, not Poisson noise.

| | DRC cases | DRC deaths | Uganda cases | Uganda deaths |
|---|---|---|---|---|
| μ₁ (median, 90%) | **8.0 d (5.8–11.5)** | 5.0 d (3.0–7.5) | 5.0 d (3.5–8.0) | 6.0 d (4.0–9.0) |
| c₁ | 0.65 | 0.70 | 0.60 | 0.60 |
| μ₂ (median, 90%) | **26 d (17–40)** | **21 d (13.5–32)** | 16 d (10–26) | 18 d (11–28) |
| c₂ | 0.50 | 0.55 | 0.60 | 0.60 |
| w_slow (mean, sd) | **0.21 (0.08)** | **0.45 (0.10)** | **0.10 (0.05)** | **0.32 (0.10)** |
| w_never (mean, sd) — *imported, §1.1* | **0.417 (0.110)** | **0.262 (0.090)** | **0.118 (0.085)** | **0.093 (0.091)** |
| report availability | daily, lag U(0.5, 2.0) d | daily, lag U(0.5, 2.0) d | Tuesday grid, §4.1 | Tuesday grid, §4.1 |
| within-week growth r | **1.08 (0.92–1.30)** | **1.08 (0.92–1.30)** | 1.00 (0.85–1.18) | 1.00 (0.85–1.18) |
| **implied mean delay** | **11.8 d (90% 8.5–16.8)** | **12.2 d (90% 8.2–18.6)** | 6.2 d (4.2–8.9) | 9.9 d (6.8–14.7) |

**Where the numbers come from.**

* **μ₁ = 8.0 d (DRC cases)** is Akhmetzhanov et al.'s **11.6 d** onset→report shortened for the
  fact that INSP publishes **daily** (their estimate came from *weekly* WHO sitreps and so
  carries up to a week of aggregation lag that does not apply here), then trimmed a further
  ~0.5 d from last run's 8.5 d because both Tariq et al. (2019) and Mizumoto et al. (2019)
  document *monotone* shortening as a response matures (17.4 wk → 3.3 wk; 25.7 d → 11.0 d), and
  this outbreak is now ~11 weeks past confirmation with lab throughput visibly scaled up (§3.3).
* **μ₂ = 26 d, w_slow = 0.21 (DRC cases)** reproduce the observed batch behaviour: the
  identifiable dump share is **15.9%** of the last four weeks' case reports (§3.2, a lower
  bound), and Tariq et al.'s mature-response mean of **3.3 weeks (23 d)** with Mizumoto et al.'s
  **25.7 d** mid-outbreak value set the location of the retrospective component. The resulting
  overall mean, **11.8 d**, sits at the fast end of the DRC literature band (11.0–25.7 d),
  appropriate for a maturing response, and is the single most consequential judgement here.
* **Deaths differ in shape, not much in mean.** The fast component (μ₁ = 5 d) is the death of an
  *already-confirmed* case in an ETC — the event is already inside the surveillance system, so it
  reaches the next daily sitrep quickly. The slow component (w_slow = 0.45, μ₂ = 21 d) is
  community death → safe-burial swab → lab → attribution → batch reconciliation, the pathway
  Dalziel et al. and Keita et al. identify as the dominant loss channel (52,240 community deaths
  among DRC EWARS alerts). Net effect: deaths have a **bigger head and a fatter tail** than cases
  — below, q₀ 0.117 vs 0.077 and q₃₊ 0.245 vs 0.196.
* **r = 1.08 (0.92–1.30)** is the single largest parameter revision (from 1.22). Four readings
  are triangulated in §5: Tikhonov deconvolution **1.07–1.09**; parametric convolution fits
  **1.17–1.24** (8-week window) and **1.165** (11-week); the naive routine report-date ratio
  **0.996**. r = 1.08 also makes the implied true case and death cohorts agree with the
  undercount estimator's benchmark CFR to **within 3%** (§5c) — the tightest independent
  constraint available.
* **w_never is imported, not fitted** — Beta priors matched to the medians and 90% widths of
  `forecasts/underreporting/2026-08-04_full.csv` (§1.1). Dalziel et al.'s district reporting
  rates are the literature context for that estimate but do not set it here.

### 4.1 Report availability grids

Day 0 = Sun 2026-07-26.

* **DRC** — a sitrep every calendar day (§3.4). The report at the end of week +k has data cut
  **6 + 7k − L**, L ~ U(0.5, 2.0) d. Cuts ≈ 4.75, 11.75, 18.75, 25.75, 32.75.
* **Uganda** — the dashboard is stamped with an as-of date and an "Updated N days ago" text. Both
  in-repo snapshots are as-of a **Tuesday** exactly 7 days apart, and *both* read "Updated 7 days
  ago" at scrape time ⇒ a **weekly Tuesday refresh**. Tuesdays fall on days **2, 9, 16, 23, 30**
  — so the horizon-0 report (Tue 2026-07-28) covers only days 0–2 of a 7-day cohort week, and
  every later cut lands **4 days earlier** than DRC's. Because we have *never* observed the
  dashboard's behaviour with a live case (none since 2026-06-21), the grid is not imposed
  outright: a **responsiveness** s ~ Beta(mean 0.45, sd 0.28) interpolates each cut between the
  strict Tuesday grid (s = 0) and a fully current week-end report (s = 1),
  cut_k = (1 − s)(Tue_k − U(0.25,1.5)) + s(6 + 7k − U(1,3)).
  At the mean s this gives cuts ≈ **2.4, 9.4, 16.4, 23.4, 30.4**. A continuous s was used in
  place of a hard two-branch mixture precisely to avoid a bimodal, unstable median.

### 4.2 Resulting weekly PMF

q_j = P(an occurrence-week event is *first* reported in report-week j), at central parameters:

| j (weeks after occurrence week) | 0 | +1 | +2 | +3 | +4 | +5 |
|---|---|---|---|---|---|---|
| DRC **cases** q_j | 0.077 | 0.423 | 0.265 | 0.108 | 0.055 | 0.033 |
| DRC **deaths** q_j | 0.117 | 0.398 | 0.194 | 0.120 | 0.079 | 0.046 |
| Uganda **cases** q_j | 0.034 | 0.600 | 0.292 | 0.045 | 0.016 | — |
| Uganda **deaths** q_j | 0.018 | 0.419 | 0.334 | 0.116 | 0.057 | — |

**Mapping to the reported quantities.** With C_k = median cumulative fraction of the week's
**true** events reported by the end of week +k (already including the (1 − w_never) factor):

* `unreported_this_week` (horizon 0) = 1 − C₀
* `late_report_fraction` (+k) = C_k − C_{k−1}
* `still_unreported_fraction` (+k) = 1 − C_k

Reading all three off the *same* median cumulative curve makes both coherence identities exact at
3 dp and forces `still_unreported` to be non-increasing. Intervals are the Monte-Carlo marginal
quantiles (5/25/75/95%), widened only where needed to bracket the coherent median, and clipped
into (0.002, 0.995) to avoid 0.00/1.00 extremes. The Monte-Carlo medians reproduce the
central-parameter curve closely (DRC cases C_k: **0.045, 0.288, 0.441, 0.506, 0.538** from 400k
draws vs 0.045, 0.291, 0.445, 0.508, 0.540 at central parameters and w_never = 0.417).

---

## 5. Calibration checks (`scripts/late_reporting_calibration_2026-08-04.py`)

**(a) Convolution fit — recovering the occurrence growth rate.** A log-quadratic weekly
occurrence curve N_w = exp(a + bw + cw²) convolved with the case PMF, least-squares fitted over a
moving window (Tariq/Yan/Bleichrodt/Chowell 2025), with the PMF's internal r iterated to
self-consistency:

| fit | window | terminal weekly growth | fitted N of the current week |
|---|---|---|---|
| full series, full PMF | 8 wk | 1.238 | 925 |
| de-dumped series, fast component only | 8 wk | 1.312 | 842 |
| full series, full PMF | 11 wk | 1.166 | 830 |
| de-dumped series, fast component only | 11 wk | 1.165 | 688 |

The 8-week fits are pulled up by the +321 residual the log-quadratic leaves at the dump week
(2026-07-25 observed 856 vs fitted 535) — a parametric trend cannot bend fast enough to absorb a
one-day batch. That residual is itself a confirmation of the dump arithmetic: the independently
measured 2026-07-22 excess was **+306**. The 11-week fits are more stable and land at **1.165**,
and every fit under-predicts the current week (−48 to −100), i.e. the smooth model expects *more*
than 548 was reported.

**(b) Regularised deconvolution.** Non-negative deconvolution with a second-difference Tikhonov
penalty is shape-free and therefore the better read on the recent period. It is remarkably stable
across λ ∈ {0.02, 0.05, 0.15}: terminal weekly occurrence growth **1.07–1.09** and current-week
occurrence **N ≈ 556–558**. Together with the parametric fits (1.17) and the naive report-date
routine ratio (0.996), this brackets r and motivates the wide prior **1.08 (90% 0.92–1.30)**.

**(c) CFR consistency pins the death PMF against the case PMF.** In steady state with weekly
growth r, the reported death:case ratio is CFR_asc · r^(−τ) · M_d/M_c, where
M = Σ_j q_j r^(−j) and τ = 9/7 weeks (WHO ERT 2014). The 4-week pooled reported ratio is
**0.5263**. CFR_asc (CFR among *ascertained* cases) is anchored three ways, all in-repo:

* **p_obs = 0.510 [90% 0.435–0.615]** — the delay-adjusted ascertained CFR estimated directly by
  the same-date undercount run (its signal D1). The primary anchor.
* **0.506** = p_bench 0.400 × ρ_d/ρ_c = 0.400 × 0.738/0.583 — an independent read on the same
  quantity, agreeing with p_obs to within 1%.
* **0.701** = resolved-outcome CFR at 2026-08-01 — an **upper bound only**, because recoveries
  backfill more slowly than deaths (two negative PCRs plus discharge), depleting the denominator.
  1383 of 3748 confirmed cases were still unresolved at 2026-08-01.

Over CFR_asc ∈ [0.435, 0.701] and r ∈ [1.00, 1.15] the admissible band is
**M_d/M_c ∈ [0.75, 1.45]**. The chosen specs deliver **M_d/M_c = 0.997** at r = 1.08
(M_cases 0.867, M_deaths 0.864, summed to j = 12) — inside the band, and implying
**CFR_asc = 0.583**, which sits in the *upper* part of p_obs's 90% interval rather than at its
median. Direction of that residual tension: if p_obs's median 0.510 is right, DRC deaths are
backfilling somewhat *faster* than modelled, so this file's death `late_report` fractions are if
anything conservative (too slow) and its death `still_unreported` slightly too high. I did not
refit to p_obs's median, because matching it at r = 1.08 would require M_d ≈ 0.99 — near-complete
same-week death reporting — which is implausible for a community-death pathway and is contradicted
by the 2026-08-02 increment (§3.5).

The sharper version of the same check uses the **true** cohorts (§7): 391/1079 = **0.362** against
the benchmark p_bench · r^(−τ) = 0.400 × 1.08^(−9/7) = **0.362** — agreement to **<1%**, from
three independently anchored estimates (the case PMF, the death PMF, and the undercount
estimator). The agreement is a sharp function of r: the gap is **9.2%** at r = 1.00, **3.1%** at
r = 1.05, **0.6%** at r = 1.08 and **9.2%** at r = 1.15. This clean interior minimum is the single
strongest justification for r = 1.08 and is independent of the deconvolution in (b).

**(d) Own-week share of the current report.** At r = 1.08 the steady-state share of a report
week's total that belongs to its *own* occurrence week is q₀/M = 0.089 for cases and 0.136 for
deaths. So of the 548 cases in the week ending 2026-08-01, only ~**49** are current-cohort and
~**499** are late reports of earlier weeks; of the 252 deaths, ~**34** are current-cohort. This is
the same statement as `unreported_this_week ≈ 0.95` seen from the other side, and it is the reason
a flat report-date series is *not* evidence that the current cohort is small.

---

## 6. Uganda specifics — and the one big revision

Uganda's *epidemiological* delay is short: cases arise among traced contacts (831 listed, **821
completed 21-day follow-up**, 2482 persons tested, 594/604 alerts verified), so onset→confirmation
is ~5 d. The binding constraint is the **publication cut-off**, and this is where the new snapshot
changes the answer.

Last run had one snapshot (as-of 2026-07-21) and modelled the pause as plausibly *endogenous* —
no events to publish — giving a **0.65 probability of a prompt refresh** at ~1 d lag. The second
snapshot (as-of **2026-07-28**, exactly 7 days later, byte-identical values, again stamped
"Updated 7 days ago") makes the weekly-Tuesday cadence the directly observed behaviour rather
than a conjecture. Under that grid the horizon-0 report covers only days 0–2 of the cohort week,
so `unreported_this_week` for Uganda **rises** from 0.882 → **0.972** (cases) and 0.930 → **0.984**
(deaths). The offsetting effect is that the +1 report (Tue 2026-08-04) lands only 9 days after the
week start, so the recoverable share rises too (0.757 → **0.858** cases; 0.793 → **0.851** deaths)
and `still_unreported_+4` barely moves (0.125 → 0.114; 0.137 → 0.133). **Uganda's profile changed
shape, not its four-week residual.** The broad responsiveness prior is retained because the
cadence has only ever been observed during a six-week zero-case lull, which is weak evidence
about behaviour under a live case.

**Caveat on the cohort.** Last new confirmed case 2026-06-21; five consecutive zero epi weeks;
0 active contacts; 0 current admissions; 18/20 recovered; 2 deaths; **42-day countdown completed
2026-08-02**. The true current-week Uganda cohort is almost certainly **zero**, so the Uganda rows
are a conditional profile ("*if* a case/death occurred in the week ending 2026-08-01, what share
would be missing from the 2026-07-28 snapshot"). Implied late counts ≈ 0. By a strict
active-transmission test Uganda would now drop out of the country set entirely; it is retained for
continuity with the 2026-07-28 file and because the cross-border risk from DRC persists.

---

## 7. Results and implied counts

| country | metric | unreported_this_week (median) | 50% | 90% | late +1 / +2 / +3 / +4 | still +1 / +2 / +3 / +4 |
|---|---|---|---|---|---|---|
| DRC | cases | **0.955** | 0.936–0.970 | 0.902–0.985 | 0.243 / 0.153 / 0.065 / 0.032 | 0.712 / 0.559 / 0.494 / **0.462** |
| DRC | deaths | **0.913** | 0.884–0.937 | 0.833–0.964 | 0.291 / 0.145 / 0.089 / 0.056 | 0.622 / 0.477 / 0.388 / **0.332** |
| Uganda | cases | **0.972** | 0.941–0.989 | 0.873–0.995 | 0.523 / 0.266 / 0.052 / 0.017 | 0.449 / 0.183 / 0.131 / **0.114** |
| Uganda | deaths | **0.984** | 0.965–0.994 | 0.920–0.995 | 0.378 / 0.305 / 0.113 / 0.055 | 0.606 / 0.301 / 0.188 / **0.133** |

The **recoverable** share of the missing mass — Σ late(+1..+4) — is **0.493** (DRC cases),
**0.581** (DRC deaths), **0.858** (Uganda cases) and **0.851** (Uganda deaths) of the week's true
cohort. For DRC cases slightly over half of what is missing today comes back within four weeks;
for DRC deaths ~64% does; for Uganda the recoverable share dominates because its residual is
almost entirely the (small) permanent tail.

Coherence holds exactly for all four: Σ late(+1..+4) + still(+4) = unreported_this_week, and
still(+k) = unreported − Σ_{j≤k} late(+j), with still non-increasing
(`scripts/late_reporting_selfcheck_2026-08-04.py`: all 36 rows pass).

### Implied counts (context only — the CSV carries fractions)

No dump was detected inside the current week (§3.1), so the whole reported flow is treated as
routine: **548 cases** and **252 deaths**. Dividing by M (r = 1.08) and by (1 − w_never):

* **DRC cases:** N_true(week ending 2026-08-01) ≈ **1079** (548 / 0.867 / 0.586). Of these only
  ~**49** were in the 2026-08-01 sitrep; ~**262** arrive by 08-08, ~**165** by 08-15, ~**70** by
  08-22, ~**35** by 08-29; ~**498** still missing at +4, of which ~**447** permanently. So roughly
  **530 late case reports attributable to this one week alone** will surface in the INSP sitreps
  for the weeks ending 08-08 → 08-29, on top of those weeks' own on-time flow.
* **DRC deaths:** N_true ≈ **391** (252 / 0.864 / 0.745). ~**34** on time; late
  ~**114 / 57 / 35 / 22** = about **227 late death reports** over the four weeks; ~**130** still
  missing at +4, ~**100** permanently.
  Cross-check on the true cohort: 391/1079 = **0.362** against the undercount estimator's
  benchmark CFR shifted for the onset→death interval, 0.400 × 1.08^(−9/7) = **0.362** — agreement
  to **<1%** (§5c). (The resolved-outcome 0.701 of §3.5 is the CFR among **ascertained** cases and
  must not be applied to the true cohort.)
* **Uganda:** cohort ≈ 0 for both metrics; implied late counts ≈ 0.

**How fast each backfills.** Measured against the *recoverable* mass, **DRC cases recover 80% of
it within two weeks** (0.243 + 0.153 = 0.396 of 0.493) — a fast 1–2-week lab catch-up riding on a
thinner 3–4-week retrospective tail — but 0.462 of the cohort is still missing at +4, most of it
permanently. **DRC deaths recover 75% by +2** (0.436 of 0.581) yet leave a *smaller* residual
(0.332), because fewer deaths than cases are permanently lost. Uganda is fastest in relative terms
(cases 92% of the recoverable mass by +2, deaths 80%) but starts from a much later first cut, so
its horizon-0 is the highest of the four.

---

## 8. Recoverable delay vs permanent undercount — keep these separate

Everything above is **recoverable backfill**: cases and deaths that *will* be reported, just not
yet. It is a different quantity from the **permanent undercount** (events never captured at all),
which is estimated separately.

The bridge is `still_unreported_fraction` at **+4**, and it decomposes cleanly:

| | still_unreported_+4 | = permanent (imported) | + pipeline beyond +4 |
|---|---|---|---|
| DRC cases | **0.462** | 0.414 | 0.048 |
| DRC deaths | **0.332** | 0.255 | 0.077 |
| Uganda cases | **0.114** | 0.099 | 0.015 |
| Uganda deaths | **0.133** | 0.065 | 0.068 |

(the "permanent" column is the realised Monte-Carlo median of the imported Beta, marginally
different from the input medians of 0.417 / 0.262 / 0.118 / 0.093.)

The permanent column is **not estimated here** — it is the dedicated undercount estimator's
output (§1.1), imported so the two forecasts join up. In every case
`still_unreported_+4 > permanent`, as it must be: the residual at four weeks is the permanent loss
*plus* whatever is still in the pipeline. The pipeline-beyond-+4 term shrank for both DRC metrics
relative to last week — cases 0.064 → **0.048**, deaths 0.095 → **0.077** — because the μ₂ tails
were trimmed. The *total* `still_unreported_+4` nevertheless **rose** for DRC deaths
(0.307 → 0.332): the imported permanent tail grew more (0.218 → 0.262) than the delay tail shrank.
This is a clean illustration of the division of labour — the delay model moved the recoverable
part, the undercount estimator moved the permanent part.

Two consequences for whoever combines these outputs:

1. **Do not add the two files' numbers together.** `still_unreported_+4` already *contains* the
   permanent undercount; the marginal information this file adds over the undercount estimator is
   the 0.493 / 0.581 recoverable share and its weekly shape.
2. **Possible conservatism.** The undercount estimator derives its ρ by comparing the *current
   ledger* to a benchmark, so if any part of its gap is in fact pipeline rather than permanent
   loss, the permanent column here is too high and the recoverable share correspondingly too low.
   That is also why my implied true weekly case cohort (1079) sits above what their cumulative
   correction alone would give — mine adds the not-yet-reported pipeline on top.

---

## 9. Material revisions vs the 2026-07-28 run

| quantity | 2026-07-28 | 2026-08-04 | driver |
|---|---|---|---|
| current_week_ending | 2026-07-25 | 2026-08-01 | grid advanced one week |
| anchor (DRC / Uganda) | 07-25 / 07-21 | 08-02 / 07-28 | new sitreps N°73–80, second dashboard snapshot |
| within-week growth r | 1.22 (1.02–1.48) | **1.08 (0.92–1.30)** | routine report-date flow flat (550 → 548); deconvolution 1.07–1.09; CFR triangulation best at 1.08 |
| DRC cases w_slow / μ₁ / μ₂ | 0.24 / 8.5 / 28 | **0.21 / 8.0 / 26** | identifiable batch share 19.9% → 15.9%; no dump for 10 days; maturing-response literature |
| DRC deaths w_slow / μ₂ | 0.48 / 22 | **0.45 / 21** | apparent-CFR rise slowed 4-fold; resolved CFR turned down 0.711 → 0.701; recoveries +137 vs +105 |
| Uganda cut-off model | 0.65 prompt-refresh mixture | **weekly Tuesday grid + responsiveness s ~ Beta(0.45, 0.28)** | second snapshot, Tue→Tue, identical values, both "Updated 7 days ago" |
| w_never source | `underreporting/2026-07-28_full.csv` (one week stale) | **`underreporting/2026-08-04_full.csv` (same date, same anchors)** | the dedicated estimator has now been re-run for today |
| w_never DRC cases / deaths | 0.406 / 0.218 | **0.417 / 0.262** | imported, not estimated here |
| DRC cases unreported_this_week | 0.962 | **0.955** | shorter delay, lower r, slightly larger permanent tail |
| DRC deaths unreported_this_week | 0.915 | **0.913** | shorter death delay tail vs larger permanent tail, nearly cancelling |
| Uganda cases / deaths unreported | 0.882 / 0.930 | **0.972 / 0.984** | cadence revision (§6) |
| DRC cases / deaths still_+4 | 0.466 / 0.307 | **0.462 / 0.332** | cases: thinner delay tail wins; deaths: larger permanent tail wins |
| recoverable share, DRC cases / deaths | 0.496 / 0.608 | **0.493 / 0.581** | as above |
| Monte-Carlo draws / seed | 200k / 20260728 | 400k / 20260804 | precision |

The DRC *delay* revisions are all in the same direction and modest: the reporting system got
slightly faster and the epidemic's growth slowed, so the current cohort's missing mass comes back
marginally sooner. But because the imported permanent tail grew (notably DRC deaths 0.218 →
0.262), the net `still_unreported_+4` **fell** for cases and **rose** for deaths. The Uganda
revision is large in horizon-0 but is a change in the *shape* of the profile (later first cut,
faster recovery), not in the four-week residual (0.125 → 0.114; 0.137 → 0.133).

---

## 10. Main uncertainties

1. **No reporting triangle.** The repo has report-date cumulative totals only — no line list, no
   onset dates, no revision history. The delay PMF therefore cannot be *estimated*, only
   constrained (literature shape + §3 dump arithmetic + §5 checks). This remains the single
   largest source of uncertainty and is why the 90% interval on DRC cases spans 0.902–0.985.
2. **Is the flattening real or a post-dump artefact?** The 2026-07-22 dump cleared a large batch;
   the following week's late-report component is therefore depleted, so the flat 548 may
   understate steady-state flow and the true occurrence curve may still be growing. Every
   convolution fit under-predicts the current week by 48–100 cases, consistent with that reading.
   Against it: the investigation queue kept growing (+2456 in 8 days), so the pipeline was clearly
   *not* drained. The r prior (0.92–1.30) is deliberately wide to hold both readings.
3. **Cohort definition.** Horizon 0 is large *because* the cohort is defined by onset/death date.
   Under a report-date reading ("what would a complete report for this week have shown"), the
   unreported fraction would be far smaller. The onset-based convention is deliberate and follows
   McGough et al. (2020) / Höhle & an der Heiden (2014).
4. **Death attribution is the weakest-identified component.** w_slow = 0.45 for DRC deaths is
   pinned by the CFR cross-check (§5c) and the dump's composition (236/369 = 0.64 deaths, vs the
   4-week report-date ratio 0.526), not by any direct observation of community-death swabbing
   rates in this outbreak. The two death signals conflict in sign: the CFR-rise slowdown says the
   backlog is clearing, the 2026-08-02 increment (+50 deaths on +54 cases) says it is not.
5. **CFR_asc bracket is wide, and my death PMF sits at the fast-CFR end of it.** The
   0.435–0.701 range (§5c) constrains M_d/M_c only to [0.75, 1.45]. My specs imply CFR_asc =
   0.583, above the same-date undercount run's p_obs median of 0.510. If p_obs is right, DRC death
   backfill is faster than modelled and this file's death `late_report` fractions are conservative.
   This is a *named directional* uncertainty, not a symmetric one.
6. **Testing scale-up cuts both ways.** The investigation queue's +20% in 8 days accelerates
   catch-up (shortening μ₁) *and* surfaces older backlog (fattening the μ₂ tail). Both components
   are kept wide rather than picking a side.
7. **Uganda is conditional, and its cadence is inferred from two observations.** With a
   near-certainly-empty cohort the Uganda numbers are driven by dashboard publication cadence,
   not epidemiology. The weekly-Tuesday grid rests on two snapshots taken during a zero-case
   lull; the Beta(0.45, 0.28) responsiveness is the widest single judgement in the file, and it is
   why Uganda's 50% and 90% intervals are much wider than DRC's. Uganda's `hi90` sits at the 0.995
   clip for both metrics.
8. **Capture gaps vs reporting gaps.** The repo missed the 2026-07-28 and 2026-07-29 sitreps even
   though INSP published them (§3.4). Per-day normalisation prevents that from being read as a
   dump, but it does mean the current week's within-week reporting *shape* is only observed on 5
   of 7 days.
9. **Imported permanent tail dominates `still_unreported_+4`.** `w_never` is a dependency, not an
   output. It is now same-date and same-anchor (§1.1), which removes last week's staleness, but it
   is wide (DRC cases 90% 0.228–0.590; DRC deaths 0.134–0.429) and it moved materially between runs
   (DRC deaths 0.218 → 0.262). If the undercount estimator is revised again, this file's horizon-0
   and still_+k values move with it, while the late_report fractions at +1..+4 scale roughly by
   (1 − w_never) and their *shape* does not change. Read the recoverable **share** (0.493 / 0.581)
   as this file's own contribution.
10. **Staleness at forecast_date.** DRC data are 2 days old and Uganda's 7 days old on 2026-08-04;
    by policy no web source was used to close either gap.
