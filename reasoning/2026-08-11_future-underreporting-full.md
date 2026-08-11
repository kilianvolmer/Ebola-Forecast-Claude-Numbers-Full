# Reporting-delay / backfill nowcast — 2026 Bundibugyo EVD outbreak (DRC, Uganda)

**forecast_date:** 2026-08-11
**current_week_ending:** 2026-08-08 (MMWR-style epi week, Sun 2026-08-02 → Sat 2026-08-08)
**anchor_date:** DRC 2026-08-08 · Uganda 2026-07-28
**Output CSV:** `forecasts/future_underreporting/2026-08-11_full.csv` (36 rows = 18 per country)
**Prior run:** `reasoning/2026-08-04_future-underreporting-full.md` /
`forecasts/future_underreporting/2026-08-04_full.csv` — used as a prior, revisions itemised in §9.

> **What this is.** A nowcast of *recoverable* reporting delay for the **most recent week's
> occurrence cohort**: of the cases (deaths) that truly occurred in the week ending
> **2026-08-08**, what fraction was **not** in that week's report, and how that missing mass
> arrives as **late reports** over the following four weeks. It is **not** a four-week count
> forecast, and it is **not** the permanent undercount — see §8.

---

## 1. Sources

### 1.1 Outbreak data — repository only (no current-outbreak figures taken from the web)

| File | Content used | Provenance |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC daily cumulative confirmed cases / confirmed deaths / recovered / suspected / suspected-in-isolation / suspected-under-investigation, 2026-05-14 → **2026-08-08** (78 rows, 5 more than last run). Cohort-week values: **4209** cases, **1916** deaths, **828** recovered, **595** suspected in isolation at 2026-08-08 | INSP DRC sitreps, mirrored at `https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/` |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Confirms mirror `latest_date` **2026-08-08** / `latest_value` **4209** (cases), **1916** (deaths), **828** (recovered), **595** (in isolation). Logs the sitreps the scraper had to fall back on: **N°83 = 2026-08-05** (`https://insp.cd/sitrep-n083-mve-b_05-08-2026/`), **N°84 = 2026-08-06** (`https://insp.cd/sitrep-n084-mvebdb-06-08-2026/`), **N°85 = 2026-08-07** (`https://insp.cd/sitrep-n085-mvebdb-07-08-2026/`) | same |
| `data/processed/outdated_INSP_reports.csv` | Log of INSP sitreps superseded by revised re-issues. **Still 3 entries, latest `moved_at` 2026-07-28** — unchanged for a *second* consecutive week, i.e. no retrospective restatement of an already-published date | same |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new / cumulative confirmed cases, 2026-05-15 → **2026-07-28** (66 rows, **unchanged** from last run); cumulative **20**; last day with a new case **2026-06-21** | Uganda MoH EVD dashboard |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Still only **two** snapshots, as-of 2026-07-21 and 2026-07-28, byte-identical (cases 20, deaths 2, recoveries 18, admissions 0, active contacts 0, contacts listed 831, 21-day follow-up completed 821, imported 15, **local 5**, persons tested 2482, alerts 604 / verified 594). **No third snapshot appeared** — the key new Uganda evidence (§6) | same |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | `dashboard_as_of_date` = **2026-07-28** (unchanged), `dashboard_updated_relative` = **"Updated 10 days ago"** (was "Updated 7 days ago"), `case_series_end` = 2026-07-28, `case_series_rows` = 66 | same |

**Data-quality decision (important).** The combined CSV's row for **2026-08-06** reads
cases 5, deaths 53, recovered 3, suspected 4, in isolation 2. The metadata's
`insp_gap_fallbacks` entry shows these came from a grid scrape of **SitRep N°84**; they are two
to three orders of magnitude below the surrounding cumulative series (08-04: 3973 / 1801 / 776;
08-08: 4209 / 1916 / 828) and are plainly per-24 h or per-zone cells, not national cumulative
totals. **The 2026-08-06 row is dropped from every calculation below.** Rows for 2026-08-05 and
2026-08-07 carry no national cumulative values at all. Within the cohort week the repo therefore
has usable national totals on **2026-08-02, 08-03, 08-04 and 08-08 only** — a 4-day capture gap
that is handled by per-day normalisation (§3.1), not by treating the 08-08 increment as a dump.
Because the underlying series is *cumulative*, the 2026-08-08 value still captures everything
INSP had reported by that date, so the weekly totals are unaffected.

**One further in-repo input, for the permanent tail only:** the dedicated permanent-undercount
estimator's **same-date** output, `forecasts/underreporting/2026-08-11_full.csv` /
`reasoning/2026-08-11_underreporting-full.md` (`quantity = underreporting_rate`), whose anchors
match this run **exactly** (DRC 2026-08-08, Uganda 2026-07-28):

| | permanent never-captured fraction | 50% | 90% | (2026-08-04 value) |
|---|---|---|---|---|
| DRC cases | **0.403** | 0.328–0.476 | 0.213–0.577 | 0.417 |
| DRC deaths | **0.249** | 0.192–0.313 | 0.125–0.413 | 0.262 |
| Uganda cases | **0.107** | 0.060–0.171 | 0.021–0.290 | 0.118 |
| Uganda deaths | **0.084** | 0.042–0.152 | 0.012–0.299 | 0.093 |

These are adopted **verbatim** as this model's `w_never` (§4; Beta sd = (hi90 − lo90)/3.29) so
that `still_unreported_+4` is a genuine bridge to that estimate rather than an independently
invented number. All four moved *down* by 0.009–0.014, so this file's permanent tail is slightly
thinner than last week's and its recoverable share correspondingly larger. That file also supplies
the CFR cross-check inputs of §5c: benchmark true BDBV CFR **p_bench = 0.400** (pooled historical
76/193, its source B3), delay-adjusted CFR among **ascertained** cases
**p_obs = 0.508 [90% 0.418–0.598]** (its signal D1), and reporting rates
**ρ_c = 0.597 / ρ_d = 0.751**. Independently of this file, that run also identified and filtered
the 2026-08-06 parse artefact described above — a useful cross-confirmation of the data decision.

### 1.2 Method and delay-shape literature (web)

Nowcasting / right-truncation method — **re-verified 2026-08-11**:

* **Tariq A, Yan P, Bleichrodt A, Chowell G (2025).** *Nowcast-It: A Practical Toolbox for
  Real-Time Adjustment of Reporting Delays in Epidemic Surveillance.* **Viruses** 17(12):1598.
  doi:10.3390/v17121598 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/> (fetched
  2026-08-11). Reverse-time-hazard estimation of the delay distribution from a right-truncated
  reporting triangle: *"This robust method employs survival analysis techniques and uses point
  estimation based on reverse-time hazards."* Explicitly non-stationary: *"we employ a modified
  approach in which we choose the most recent reporting periods (assuming relatively stable
  reporting delay patterns in the most recent reporting time periods)"*, with the window `m`
  chosen by comparison — and in their **DRC Ebola WHO-sitrep illustration** *"the best 'm' value
  would be m = 7 for 3 March 2019, assuming a non-stationary reporting delay pattern of seven
  weeks."* This is why §5a fits **7-, 9- and 12-week** windows rather than the whole epidemic,
  and why the delay parameters are allowed to shorten as the response matures (§4).
* **epinowcast / baselinenowcast** — <https://www.epinowcast.org/posts/2025-08-17-baselinenowcast/>
  (fetched 2026-08-11). Chain-ladder estimation of the delay PMF from a reporting triangle whose
  *"rows are reference times … and columns are reporting delays"*, then applied to the
  right-truncated recent reference periods to *"estimate the 'final' count"*. Motivates the
  explicit separation of a **delay** component from an **ascertainment** component used in §4.
* Höhle M, an der Heiden M (2014). *Bayesian nowcasting during the STEC O104:H4 outbreak in
  Germany, 2011.* **Biometrics** 70(4):993–1002. doi:10.1111/biom.12194 —
  <https://pubmed.ncbi.nlm.nih.gov/24930473/>. Right-truncation of the reporting-delay
  distribution handled in a Bayesian framework.
* McGough SF, Johansson MA, Lipsitch M, Menzies NA (2020). *Nowcasting by Bayesian Smoothing.*
  **PLoS Comput Biol** 16(4):e1007735. doi:10.1371/journal.pcbi.1007735 —
  <https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1007735>. Delay-
  probability vector β_d over a reporting triangle (Dirichlet prior); occurred-but-not-yet-
  reported estimated as N_t = Σ_d n_{t,d}. **This is the structure adopted here**, with the β_d
  supplied from literature + in-repo calibration rather than learned from a triangle (the repo
  holds no triangle — §10.1).
* Günther F, Bender A, Katz K, Küchenhoff H, Höhle M (2021). *Nowcasting the COVID-19 pandemic in
  Bavaria.* **Biometrical Journal** 63(3):490–502. doi:10.1002/bimj.202000112. Reporting
  intensity = true incidence × a delay-specific reporting probability; the separation used in §4.

EVD reporting-delay magnitudes:

| Source | Estimate | Status |
|---|---|---|
| Akhmetzhanov AR, Lee H, Jung SM, Kayano T, Yuan B, Nishiura H (2019), **Epidemics**, doi:10.1016/j.epidem.2019.05.002, PMID 31080016 — <https://pubmed.ncbi.nlm.nih.gov/31080016/> | North Kivu nowcast: onset→report **mean 11.6 d (95% CI 11.3–11.9)**, SD falling **8.5 → 6.0 d** | **re-verified 2026-08-11** |
| Tariq A, Roosa K, Mizumoto K, Chowell G (2019), **Epidemics** 26:128–133, doi:10.1016/j.epidem.2019.01.003, PMID 30880169 — <https://pubmed.ncbi.nlm.nih.gov/30880169/> | Reporting delay fell **81.1%**: mean **17.4 wk (95% CI 13–24.1)** May 2018 → **3.3 wk (95% CI 2.7–4.2)** Sept 2018 (F = 44.9, p = 0.0067) | **re-verified 2026-08-11** |
| Mizumoto K, Tariq A, Roosa K, Kong J, Yan P, Chowell G (2019), **Euro Surveill** 24(42):1900588 — <https://www.eurosurveillance.org/content/10.2807/1560-7917.ES.2019.24.42.1900588> | Reports (citing Tariq et al. 2019) an average reporting delay over the **last 4 epidemic weeks of 1.7 weeks (95% CI 1.6–1.9) = 11.9 d** — the mature-response DRC EVD benchmark used in §4 | **new this run**, retrieved 2026-08-11 via the article page. (The prior run's unverified "25.7 d → 11.0 d" attribution to this paper is **dropped**; it could not be confirmed on the article page and is not used.) |
| WHO Ebola Response Team (2014), **NEJM** 371:1481–95, doi:10.1056/NEJMoa1411100 | Onset→hospitalisation 5.3 → 4.3 d; hospitalisation→death 4.2 ± 6.4 d ⇒ onset→death **≈ 9 d** (τ in §5c) | carried from the 2026-08-04 source list, not re-verified this run |
| Keita M et al. (2021), **Emerg Infect Dis** 27(12):2988–98, doi:10.3201/eid2712.210290 | DRC EWARS: 194,768 alerts → 801 confirmed cases; **52,240 community deaths** among alerts — the community-death pathway that motivates the death mixture's fat slow component | carried, not re-verified |
| Dalziel BD et al. (2018), **PLoS NTD** 12(1):e0006161, doi:10.1371/journal.pntd.0006161 | Sierra Leone 2014–16 district reporting rates 0.27–0.68 (Oct 2014) → ≥0.83 everywhere by Mar 2015; non-swabbed community deaths the main *permanent* loss | carried, not re-verified |

Search hits describing the **current** outbreak (WHO DON 2026-DON603 / 613 / 614) surfaced and
were deliberately **not** opened or used: no figure and no parameter in this file comes from them.
All outbreak arithmetic below traces to `data/processed/`.

### 1.3 Scripts (all date-labelled 2026-08-11)

* `scripts/late_reporting_evidence_2026-08-11.py` — increments with per-day normalisation, MMWR
  weekly aggregates, dump detection, pipeline stocks, CFR trajectories, Uganda cadence, revision
  log.
* `scripts/late_reporting_calibration_2026-08-11.py` — convolution fits (7/9/12-week windows),
  Tikhonov deconvolution, CFR consistency, PMF printout.
* `scripts/late_reporting_nowcast_2026-08-11.py` — the Monte-Carlo delay model that writes the
  CSV (400,000 draws, seed 20260811).
* `scripts/late_reporting_selfcheck_2026-08-11.py` — CSV coherence / ordering / row-count /
  bridge checks (all 36 rows pass).

---

## 2. Frame

* **Affected countries.**
  * **DRC** — active transmission, and for the first time a **declining** report-date flow (§3.1).
  * **Uganda** — retained per scope and for continuity, but it now **fails an active-transmission
    test decisively**: no confirmed case since **2026-06-21**, five consecutive zero epi weeks in
    the observed series (07-04, 07-11, 07-18, 07-25 complete, 08-01 observed through Tue 07-28;
    the cohort week itself is unobserved), 0 active contacts, 0 current admissions, 821/831
    contacts through 21-day
    follow-up, 18/20 recovered — and the **42-day (two-incubation-period) countdown from the last
    case completed 2026-08-02, i.e. on the first day of this cohort week**. Its rows are therefore
    explicitly a *conditional-on-occurrence* delay profile ("*if* a case/death occurred in the week
    ending 2026-08-08, what share would be missing"), not a claim that Ugandan events are being
    hidden. Uganda was never a medevac-only importation — **5 of its 20 cases were local** — so it
    is not excluded on that ground; it is flagged, not dropped.
  * No third country appears anywhere in `data/processed/`, and there is no imported/medevac-only
    case in the repo to exclude.
* **Current week.** MMWR-style Sun–Sat week **2026-08-02 → 2026-08-08**. 2026-08-08 is a
  Saturday, so this is the most recent *complete* epi week, and the DRC feed reaches exactly its
  last day. (Last run's week ended 2026-08-01 — the grid is unchanged, just advanced one week.)
* **Anchor.** DRC **2026-08-08**; Uganda **2026-07-28**. At forecast_date the DRC feed is 3 days
  stale and the Uganda feed **14 days** stale; neither gap is filled from the web.
* **The horizon-0 report.** For DRC this is the sitrep dated **2026-08-08** — by the numbering
  arithmetic of §3.4, **N°86** — the last report published *within* the cohort week; it is also
  the anchor, so unusually the horizon-0 data cut is directly observed rather than inferred.
  For Uganda **no report was published inside the cohort week at all**: the dashboard's as-of date
  is 2026-07-28, five days *before* the week begins (§6). That single fact drives Uganda's result.
* **Occurrence definition.** Cases = **date of symptom onset**; deaths = **date of death**. This
  is the standard nowcasting convention (McGough et al. 2020) and is what makes horizon 0 large:
  a case with onset on Sat 2026-08-08 has essentially no chance of being in the report dated
  2026-08-08.
* **Horizons.** +1 = 2026-08-15, +2 = 2026-08-22, +3 = 2026-08-29, +4 = 2026-09-05.

---

## 3. Truncation and delay-shape evidence (arithmetic)

### 3.1 Weekly report-date totals, DRC (MMWR Sun–Sat)

| week ending | new confirmed cases | new confirmed deaths | deaths/cases | new recoveries | identified dump excess |
|---|---|---|---|---|---|
| 2026-06-13 | 267 | 90 | 0.337 | 28 | — |
| 2026-06-20 | 221 | 73 | 0.330 | 60 | — |
| 2026-06-27 | 271 | 106 | 0.391 | 78 | — |
| 2026-07-04 | 287 | 146 | 0.509 | 76 | +36 c / +25 d (06-30) |
| 2026-07-11 | 365 | 196 | 0.537 | 64 | +42 c / +40 d (07-06) |
| 2026-07-18 | 418 | 228 | 0.545 | 148 | — |
| 2026-07-25 | 856 | 475 | 0.555 | 105 | **+306 c / +202 d (07-22)** |
| 2026-08-01 | 548 | 252 | 0.460 | 137 | none |
| **2026-08-08** | **461** (4209 − 3748) | **259** (1916 − 1657) | **0.562** | 120 | **none detected** |

**The headline change: reported case flow has turned down.** With the identified dumps removed,
the "routine flow" series reads … 418 (07-18) → **550** (07-25) → **548** (08-01) → **461**
(08-08): weekly ratios **1.316, 0.996, 0.841**. Two consecutive weeks now contain **no** backlog
dump — 17 days since the last one (2026-07-22).

Per-day increments inside the cohort week, normalised across the capture gap (detection threshold
2.5× the trailing 7-observation median):

| date | gap (d) | cases | per day | ratio | deaths | per day | ratio |
|---|---|---|---|---|---|---|---|
| 2026-08-02 | 1 | +54 | 54.0 | 0.66 | +50 | 50.0 | 1.39 |
| 2026-08-03 | 1 | +72 | 72.0 | 0.97 | +44 | 44.0 | 1.22 |
| 2026-08-04 | 1 | +99 | 99.0 | 1.38 | +50 | 50.0 | 1.39 |
| 2026-08-08 | **4** | +236 | **59.0** | **0.80** | +115 | **28.8** | **0.65** |

The largest ratio in the week is 1.39 — far below threshold. Critically, the 4-day block ending
2026-08-08 is **below** the trailing baseline (0.80× for cases, 0.65× for deaths), so the weekly
decline is not an artefact of the missing 08-05…08-07 rows: had those days simply been "lost",
the catch-up increment would have been *above* baseline, not below.

### 3.2 How much of the missing mass is *demonstrably* recoverable

Identifiable one-day batch excess as a share of reported flow:

* 4 weeks ending **2026-08-08**: cases **306 / 2283 = 13.4%**; deaths **202 / 1214 = 16.6%**
* 4 weeks ending 2026-08-01: cases 348 / 2187 = 15.9%; deaths 242 / 1151 = 21.0%
* 4 weeks ending 2026-07-25: cases 384 / 1926 = 19.9%; deaths 267 / 1045 = 25.6%

A third consecutive fall for both metrics, and the entire remaining excess is now the single
2026-07-22 dump, which will leave the window next week. These remain **lower bounds** on the late
share — only *lumpy* backfill is visible in a report-date series; diffuse late reports are
indistinguishable from on-time ones. The direction of travel is the main reason `w_slow` is
trimmed again in §4.

### 3.3 Pipeline pressure — still large, growth decelerating for a third window

`national_suspected_cases_under_investigation`:

* 2026-07-13 **8382** → 07-25 **12010**: +3628 over 12 d = **+3.04%/day**
* 2026-07-25 **12010** → 08-01 **13988**: +1978 over 7 d = **+2.20%/day**
* 2026-08-01 **13988** → 08-05 **14673**: +685 over 4 d = **+1.20%/day**

The pending pool is now **32× the cohort week's 461 confirmations** and still growing, but at
roughly **⅖** of the mid-July rate. `national_suspected_cases_in_isolation` fell over the week:
690 (08-01) → 707 → 717 → 674 → **595** (08-08), a 14% drop and the first clear decline in the
isolation stock. So the queue is still filling but the isolation wards are emptying — consistent
with a genuine slowdown in new suspected presentations rather than a purely administrative
backlog change. A large recoverable backlog unambiguously remains, which is why `w_slow` is
trimmed rather than collapsed.

### 3.4 Reporting cadence, gaps, and the continued absence of revisions

* The metadata's fallback log pins **N°80 = 2026-08-02** (prior run) and **N°83 = 08-05**,
  **N°84 = 08-06**, **N°85 = 08-07** — consecutive numbers on consecutive days ⇒ INSP published
  **one sitrep per calendar day** through the cohort week, and the horizon-0 report is
  **N°86 = 2026-08-08**.
* The repo nevertheless holds usable national totals for only 4 of the week's 7 days (§1.1).
  Because the series is cumulative this does not truncate the weekly total, but it does mean the
  within-week reporting *shape* is observed on 4 days only (§10.8).
* Publication lag L (data cut before the nominal report date) kept at **U(0.5, 2.0) d**.
* `outdated_INSP_reports.csv` is **unchanged for a second week** (3 entries, latest `moved_at`
  2026-07-28) ⇒ no sitrep was re-issued in revised form. Combined with a cumulative series that
  never decreases, all observable backfill in this feed arrives as **positive increments**, never
  as a downward restatement.

### 3.5 Death-attribution signals — flat to adverse, unlike the case signals

* Weekly deaths/cases **rose** 0.460 → **0.562** while cases fell 16% and deaths rose 3%
  (252 → 259). Mechanically this is what a *longer* death delay produces when occurrence turns
  down: the deaths reported this week attach to earlier, larger case cohorts. It is not evidence
  that the death delay lengthened, but it is decisive evidence against shortening it much.
* Cumulative apparent CFR: 0.4391 (07-25) → 0.4490 (08-02) = **+0.00124/day**; then 0.4490
  (08-02) → **0.4552** (08-08) = **+0.00104/day**. A 16% easing, against a 4-fold easing last
  week — retrospective attribution onto older cohorts is still arriving at a near-constant clip.
* Resolved-outcome CFR continues its slow turn down: 0.7110 (07-25) → 0.7006 (08-01) → **0.6983**
  (08-08). Recoveries added **+120** this week vs +137 last, so the discharge pipeline is still
  marginally out-running the death pipeline, but by less.
* 4-week pooled deaths/cases actually **rose** slightly, 0.5263 → **0.5318**.

Net: the death `w_slow` is cut only from 0.45 to **0.43** and μ₂ from 21 to 20.5 d — a token move,
deliberately smaller than the case-side cut.

### 3.6 Uganda

Nothing in the numbers moved: cumulative 20 cases / 2 deaths, 18 recoveries, 0 admissions, 0
active contacts, 2482 persons tested. What moved is the **clock and the cadence** — see §6.

---

## 4. The delay PMF

Structure (per country × metric), over events that are **ever** reported:

> delay ~ (1 − w_slow) · Gamma(mean μ₁, CV c₁) + w_slow · Gamma(mean μ₂, CV c₂)

plus **w_never** = fraction of TRUE events *never* captured, and a report-availability grid
(§4.1). Onset days within the week are weighted by the within-week growth r (with r < 1 the
earlier onsets carry more mass, which *reduces* truncation). Every parameter is drawn —
400,000 Monte-Carlo draws, seed 20260811 — so intervals reflect genuine delay uncertainty, not
Poisson noise.

| | DRC cases | DRC deaths | Uganda cases | Uganda deaths |
|---|---|---|---|---|
| μ₁ (median, 90%) | **7.5 d (5.5–10.8)** | 5.0 d (3.0–7.5) | 5.0 d (3.5–8.0) | 6.0 d (4.0–9.0) |
| c₁ | 0.65 | 0.70 | 0.60 | 0.60 |
| μ₂ (median, 90%) | **25 d (16–38)** | **20.5 d (13–31)** | 16 d (10–26) | 18 d (11–28) |
| c₂ | 0.50 | 0.55 | 0.60 | 0.60 |
| w_slow (mean, sd) | **0.19 (0.075)** | **0.43 (0.10)** | 0.10 (0.05) | 0.32 (0.10) |
| w_never (mean, sd) — *imported, §1.1* | 0.403 (0.111) | 0.249 (0.088) | 0.107 (0.082) | 0.084 (0.087) |
| report availability | daily, lag U(0.5, 2.0) d | daily, lag U(0.5, 2.0) d | stalled renewal, §4.1 | stalled renewal, §4.1 |
| within-week growth r | **0.93 (0.78–1.12)** | **0.93 (0.78–1.12)** | 1.00 (0.85–1.18) | 1.00 (0.85–1.18) |
| **implied mean delay** | **10.9 d (90% 7.8–15.4)** | **11.7 d (90% 7.9–17.8)** | 6.2 d (4.2–8.9) | 9.9 d (6.8–14.7) |

**Where the numbers come from.**

* **μ₁ = 7.5 d (DRC cases)** starts from the two mature-response DRC EVD benchmarks, which agree
  closely: Akhmetzhanov et al.'s onset→report **11.6 d (95% CI 11.3–11.9)** and the last-4-weeks
  **1.7 wk = 11.9 d** reported on the Eurosurveillance page (§1.2). Both come from **weekly** WHO
  sitreps and therefore carry up to a week of aggregation lag that does not apply to INSP's
  **daily** publication. Trimmed a further 0.5 d from last run's 8.0 d because Tariq et al. (2019)
  document *monotone* shortening as a response matures (17.4 wk → 3.3 wk, an 81.1% decline) and
  this outbreak is now ~12 weeks past confirmation with the investigation queue's growth down to
  a third of its mid-July rate (§3.3).
* **μ₂ = 25 d, w_slow = 0.19 (DRC cases)** reproduce the observed batch behaviour: the
  identifiable dump share is **13.4%** of the last four weeks' case reports (§3.2, a lower bound),
  and Tariq et al.'s mature-response mean of **3.3 weeks (23 d)** sets the location of the
  retrospective component. The resulting overall mean, **10.9 d**, sits just below the 11.6–11.9 d
  literature band — appropriate for a daily-publishing, maturing response, and the single most
  consequential judgement here.
* **Deaths differ in shape, not much in mean.** The fast component (μ₁ = 5 d) is the death of an
  *already-confirmed* case in an ETC — the event is already inside the surveillance system and
  reaches the next daily sitrep quickly. The slow component (w_slow = 0.43, μ₂ = 20.5 d) is
  community death → safe-burial swab → lab → attribution → batch reconciliation, the pathway
  Keita et al. and Dalziel et al. identify as the dominant loss channel. Net effect: deaths have a
  **bigger head and a fatter tail** than cases — below, q₀ 0.127 vs 0.092 and q₃₊ 0.269 vs 0.201.
* **r = 0.93 (0.78–1.12)** is the largest parameter revision (from 1.08) and is triangulated in
  §5 from five readings that genuinely disagree: the naive routine report-date ratio **0.841**;
  7-week-window convolution fits **0.762 / 0.915**; 9- and 12-week fits **0.986–1.090**;
  Tikhonov deconvolution **1.06–1.07**; and the CFR triangulation, which has a **sharp interior
  optimum at exactly 0.93** (gap 0.06%, vs 4.6% at 0.90 and 9.4% at 0.99). The median is set at
  the CFR optimum, as last week, and the 90% interval is widened to span the deconvolution's
  disagreement.
* **w_never is imported, not fitted** — Beta priors matched to the medians and 90% widths of
  the same-date `forecasts/underreporting/2026-08-11_full.csv` (§1.1), so the §8 bridge is
  exact and same-anchor.

### 4.1 Report availability grids

Day 0 = Sun 2026-08-02.

* **DRC** — a sitrep every calendar day (§3.4). The report at the end of week +k has data cut
  **6 + 7k − L**, L ~ U(0.5, 2.0) d. Cuts ≈ 4.75, 11.75, 18.75, 25.75, 32.75.
* **Uganda — the 2026-08-04 run's weekly-Tuesday grid is discarded because it was falsified.**
  That grid predicted a refresh on Tue 2026-08-04; it did not happen, and a scrape dated
  2026-08-11 still reads as-of **2026-07-28**. The quiescent branch is therefore now a **stalled
  renewal process**: refreshes at 2026-07-28 (= day −5) + G₁ + G₂ + …, with gap
  G ~ Gamma(mean μ_G, CV 0.5) and μ_G ~ lognormal(median 14 d, 90% 8–25 d), and the **first gap
  conditioned on the directly observed non-refresh, G₁ > 14 d**. As before a **responsiveness**
  s ~ Beta(mean 0.45, sd 0.28) interpolates each cut between that stalled grid (s = 0) and a fully
  current week-end report (s = 1),
  `cut_k = (1 − s)(last_refresh_≤k − U(0.25,1.5)) + s(6 + 7k − U(1,3))`.
  The s prior is left **unchanged** from last week on purpose: the new evidence bears on the
  *quiescent* cadence, which is now modelled explicitly, not on reactivity to a live case — which
  has never been observed, there having been no Ugandan case since 2026-06-21. A continuous s is
  used instead of a hard two-branch mixture to avoid a bimodal, unstable median.

### 4.2 Resulting weekly PMF

q_j = P(an occurrence-week event is *first* reported in report-week j), at central parameters
(r = 0.93, before the w_never factor):

| j (weeks after occurrence week) | 0 | +1 | +2 | +3 | +4 | +5 |
|---|---|---|---|---|---|---|
| DRC **cases** q_j | 0.092 | 0.454 | 0.253 | 0.095 | 0.048 | 0.028 |
| DRC **deaths** q_j | 0.127 | 0.410 | 0.194 | 0.116 | 0.074 | 0.041 |

**Mapping to the reported quantities.** With C_k = median cumulative fraction of the week's
**true** events reported by the end of week +k (already including the (1 − w_never) factor):

* `unreported_this_week` (horizon 0) = 1 − C₀
* `late_report_fraction` (+k) = C_k − C_{k−1}
* `still_unreported_fraction` (+k) = 1 − C_k

Reading all three off the *same* median cumulative curve makes both coherence identities exact at
3 dp and forces `still_unreported` to be non-increasing. Monte-Carlo C_k medians:

| | C₀ | C₁ | C₂ | C₃ | C₄ |
|---|---|---|---|---|---|
| DRC cases | 0.054 | 0.321 | 0.472 | 0.531 | 0.560 |
| DRC deaths | 0.096 | 0.400 | 0.548 | 0.634 | 0.688 |
| Uganda cases | **0.006 †** | 0.402 | 0.782 | 0.859 | 0.887 |
| Uganda deaths | **0.006 †** | 0.271 | 0.648 | 0.784 | 0.853 |

(DRC cases C₀ = 0.054 reproduces the central-parameter q₀ × (1 − w_never) = 0.092 × 0.597 =
0.0549.)

**† The Uganda floor.** Uganda's Monte-Carlo median C₀ is exactly **0.000** — no dashboard refresh
occurred inside the cohort week, and the median draw has none — which would place
`unreported_this_week` at the 1.000 extreme. C₀ is floored at **0.006** and every downstream
median is read off the *floored* curve, so the coherence identities stay exact while the
published median is 0.994 rather than 1.000. The identical 0.994 for Uganda cases and deaths is
this floor, not a coincidence: for both metrics the true value is "1, to within the floor".

Intervals are the Monte-Carlo marginal quantiles (5 / 25 / 75 / 95%), widened only where needed to
bracket the coherent median, and clipped into (0.002, 0.995) to avoid 0.00/1.00 extremes.

---

## 5. Calibration checks (`scripts/late_reporting_calibration_2026-08-11.py`)

**(a) Convolution fit — recovering the occurrence growth rate.** A log-quadratic weekly occurrence
curve N_w = exp(a + bw + cw²) convolved with the candidate PMF, least-squares fitted over a
moving window (Tariq/Yan/Bleichrodt/Chowell 2025; their DRC-Ebola window was m = 7), with the
PMF's internal r iterated to self-consistency:

| fit | window | terminal weekly growth | fitted N of the current week | residual on the last week |
|---|---|---|---|---|
| full series, full PMF | 7 wk | **0.762** | 371 | −47 |
| de-dumped series, fast component only | 7 wk | **0.915** | 461 | −41 |
| full series, full PMF | 9 wk | 0.986 | 556 | −83 |
| de-dumped, fast only | 9 wk | 1.090 | 598 | −72 |
| full series, full PMF | 12 wk | 1.027 | 592 | −89 |
| de-dumped, fast only | 12 wk | 1.065 | 571 | −62 |
| **deaths**, full series, full PMF | 9 wk | **0.843** | 235 | −19 |

The window dependence is the story: the shorter the window, the more the fit sees the turn-down.
Every fit still under-predicts the last observed week (−41 to −89), i.e. a smooth trend expects
*more* than was reported — the same sign as last week, but smaller in the short windows.

**(b) Regularised deconvolution.** Non-negative deconvolution with a second-difference Tikhonov
penalty. Terminal weekly occurrence growth is **1.06–1.07 for cases** (λ ∈ {0.001 … 0.15},
N_last 572–635) and **1.04–1.10 for deaths**. This is the one reading that has *not* moved with
the data, and the reason is visible: the estimate is essentially unchanged across three orders of
magnitude of λ, i.e. the second-difference penalty is pinning the terminal slope to the
pre-turn-down trend rather than letting the last point bend it. I therefore treat it as the
**upper** end of the r evidence rather than the central reading it was last week — the opposite
weighting to the 2026-08-04 file, and stated as such.

**(c) CFR consistency pins the death PMF against the case PMF.** In steady state with weekly
growth r, the reported death:case ratio is CFR_asc · r^(−τ) · M_d/M_c, where M = Σ_j q_j r^(−j)
and τ = 9/7 weeks (WHO ERT 2014). The 4-week pooled reported ratio is **0.5318**. CFR_asc is
anchored three ways, all in-repo: **p_obs = 0.508 [90% 0.418–0.598]** (the same-date undercount
run's signal D1, the primary anchor); **p_bench · ρ_d/ρ_c = 0.400 × 0.751/0.597 = 0.503**, an
independent read agreeing to within 1%; and the resolved-outcome CFR **0.698**, an *upper bound
only* (recoveries backfill more slowly than deaths, depleting the resolved denominator — 1465 of
4209 confirmed cases were still unresolved at 2026-08-08).

Over CFR_asc ∈ [0.418, 0.698] and r ∈ [0.80, 1.05] the admissible band is
**M_d/M_c ∈ [0.57, 1.35]**; the chosen specs deliver **M_d/M_c = 1.010** at r = 0.93
(M_c = 1.146, M_d = 1.157), comfortably inside it, and imply **CFR_asc = 0.480** — now *below*
p_obs's median 0.508 and well inside its 90% interval. Last week's spec implied 0.583, above that
run's p_obs; the directional tension named in the 2026-08-04 file (§5c there) has therefore closed
and mildly reversed.

The sharper version uses the **true** cohorts (§7): at r = 0.93,
N_deaths/N_cases = 298/674 = **0.442** against the benchmark p_bench · r^(−τ) =
0.400 × 0.93^(−9/7) = **0.439** — agreement to **0.7%**, from three independently anchored
estimates (the case PMF, the death PMF, and the undercount estimator). The agreement is a sharp
function of r:

| r | 0.81 | 0.84 | 0.87 | 0.90 | **0.93** | 0.96 | 0.99 | 1.02 | 1.08 |
|---|---|---|---|---|---|---|---|---|---|
| gap | 17.9% | 13.3% | 8.7% | 4.0% | **0.7%** | 5.4% | 10.1% | 14.8% | 24.2% |

This clean interior minimum is the strongest single justification for r = 0.93 and is independent
of the deconvolution in (b). It is also robust to the undercount input: run against the stale
2026-08-04 ρ (0.583/0.738) the optimum was the **same r = 0.93** (gap 0.06%). Note it has moved
coherently with the data — the same check picked r = 1.08 a week ago on the then-current window.

**(d) Own-week share of the current report.** At r = 0.93 the steady-state share of a report
week's total belonging to its *own* occurrence week is q₀/M = 0.080 for cases and 0.110 for
deaths. So of the 461 cases in the week ending 2026-08-08, only ~**37** are current-cohort and
~**424** are late reports of earlier weeks; of the 259 deaths, ~**28** are current-cohort. This is
`unreported_this_week ≈ 0.95` seen from the other side, and it is why a *falling* report-date
series is only weak evidence that the current cohort is small.

---

## 6. Uganda specifics — the weekly-Tuesday grid was falsified

Uganda's *epidemiological* delay is short: cases would arise among traced contacts (831 listed,
821 through 21-day follow-up, 2482 persons tested, 594/604 alerts verified), so onset→confirmation
is ~5 d. The binding constraint is the **publication cut-off**, and it has got worse.

The 2026-08-04 run observed two dashboard snapshots exactly 7 days apart (Tue 2026-07-21 and Tue
2026-07-28), both stamped "Updated 7 days ago", and inferred a **weekly Tuesday refresh**. That
model made a testable prediction: a refresh on Tue **2026-08-04**, with as-of date 2026-08-04.
**It did not happen.** This run's scrape (repo data sync 2026-08-11 00:50 UTC) still reads
`dashboard_as_of_date = 2026-07-28`, `dashboard_updated_relative = "Updated 10 days ago"`, a case
series still ending 2026-07-28 with the same 66 rows, and still only two snapshots in
`numerical_values.csv`. The dashboard has now gone **≥14 days** without an update.

Two consequences:

1. **`unreported_this_week` → ~1.** The last Uganda publication is as-of 2026-07-28, **five days
   before the cohort week even starts**. No report was published inside the week ending
   2026-08-08, so *by construction* none of that week's occurrences could appear in it. The
   published 0.994 is the floor described in §4.2, not a modelled near-miss.
2. **The recoverable mass is now much more uncertain, though its median is high.** Conditioning
   the first refresh gap on the observed ≥14-day stall pushes the median first refresh into week
   +1/+2. The median late-report fractions are still large (cases 0.391 at +1 and 0.374 at +2;
   deaths 0.261 and 0.373) because *when* the dashboard does refresh it publishes cumulative
   totals that sweep up everything at once — but the **intervals are extremely wide and strongly
   skewed** (e.g. cases late_+1 90% interval 0.002–0.755; still_+1 hi50 at the 0.995 clip), which
   is the honest representation of "we do not know when, or whether, this channel resumes".
   `still_unreported_+4` rises 0.114 → **0.125** (cases) and 0.133 → **0.155** (deaths).

**Caveat on the cohort.** Last case 2026-06-21; five observed zero epi weeks; 0 active contacts; 0
admissions; 18/20 recovered; the **42-day countdown completed 2026-08-02**, the first day of this
cohort week. The true Uganda cohort for this week is almost certainly **zero**, so these rows are
a conditional profile with implied late counts ≈ 0. A resurgent Ugandan case would be a
high-salience event that might well be announced through channels faster than this dashboard —
which is exactly what the responsiveness prior s (mean 0.45, sd 0.28) is there to span, and why it
was not reduced despite the stall.

---

## 7. Results and implied counts

| country | metric | unreported_this_week (median) | 50% | 90% | late +1 / +2 / +3 / +4 | still +1 / +2 / +3 / +4 |
|---|---|---|---|---|---|---|
| DRC | cases | **0.946** | 0.924–0.963 | 0.886–0.981 | 0.267 / 0.151 / 0.059 / 0.029 | 0.679 / 0.528 / 0.469 / **0.440** |
| DRC | deaths | **0.904** | 0.873–0.931 | 0.819–0.961 | 0.304 / 0.148 / 0.086 / 0.054 | 0.600 / 0.452 / 0.366 / **0.312** |
| Uganda | cases | **0.994** | 0.994–0.995 | 0.932–0.995 | 0.396 / 0.380 / 0.077 / 0.028 | 0.598 / 0.218 / 0.141 / **0.113** |
| Uganda | deaths | **0.994** | 0.994–0.995 | 0.960–0.995 | 0.265 / 0.377 / 0.136 / 0.069 | 0.729 / 0.352 / 0.216 / **0.147** |

The **recoverable** share of the missing mass — Σ late(+1..+4) — is **0.506** (DRC cases),
**0.592** (DRC deaths), **0.881** (Uganda cases) and **0.847** (Uganda deaths) of the week's true
cohort. For DRC cases slightly over half of what is missing today comes back within four weeks;
for DRC deaths ~65% does; for Uganda the recoverable share dominates because its residual is
almost entirely the (small) permanent tail plus publication risk.

Coherence holds exactly for all four: Σ late(+1..+4) + still(+4) = unreported_this_week, and
still(+k) = unreported − Σ_{j≤k} late(+j), with still non-increasing
(`scripts/late_reporting_selfcheck_2026-08-11.py`: all 36 rows pass).

### Implied counts (context only — the CSV carries fractions)

No dump was detected inside the cohort week (§3.1), so the whole reported flow is treated as
routine: **461 cases** and **259 deaths**. Dividing by M (r = 0.93: M_c = 1.146, M_d = 1.157) and
by (1 − w_never):

* **DRC cases:** N_true(week ending 2026-08-08) ≈ **670** (461 / 1.146 / 0.600). Of these only
  ~**36** were in the 2026-08-08 sitrep; ~**179** arrive by 08-15, ~**101** by 08-22, ~**40** by
  08-29, ~**19** by 09-05; ~**295** still missing at +4, of which ~**268** permanently. So roughly
  **340 late case reports attributable to this one week alone** will surface in the INSP sitreps
  for the weeks ending 08-15 → 09-05, on top of those weeks' own on-time flow. (Last week's
  cohort was estimated at ~1079 — but note that most of that fall is the change in r, not a
  measured drop; under a *single* consistent spec the implied occurrence ratio is just the routine
  report ratio 461/548 = 0.841. See §10.2.)
* **DRC deaths:** N_true ≈ **295** (259 / 1.157 / 0.758). ~**28** on time; late
  ~**90 / 44 / 25 / 16** = about **175 late death reports** over the four weeks; ~**92** still
  missing at +4, ~**71** permanently.
  Cross-check on the true cohort: 295/670 = **0.440** against the undercount estimator's benchmark
  CFR shifted for the onset→death interval, 0.400 × 0.93^(−9/7) = **0.439** — agreement to
  **<0.5%** (§5c; the ρ-based version of the same check gives 298/674 = 0.442, gap 0.7%). (The resolved-outcome 0.698 of §3.5 is the CFR among **ascertained** cases and
  must not be applied to the true cohort.)
* **Uganda:** cohort ≈ 0 for both metrics; implied late counts ≈ 0.

**How fast each backfills.** Against the *recoverable* mass, **DRC cases recover 83% of it within
two weeks** (0.267 + 0.151 = 0.418 of 0.506) — a fast 1–2-week lab catch-up riding on a thinner
3–4-week retrospective tail — but 0.440 of the cohort is still missing at +4, most of it
permanently. **DRC deaths recover 76% by +2** (0.452 of 0.592) yet leave a *smaller* residual
(0.312), because fewer deaths than cases are permanently lost. Uganda's median profile is the
fastest in relative terms once the channel resumes (cases 88% of the recoverable mass by +2) but
starts from a cut-off *before the week began*, so its horizon-0 is the highest of the four and its
intervals by far the widest.

---

## 8. Recoverable delay vs permanent undercount — keep these separate

Everything above is **recoverable backfill**: cases and deaths that *will* be reported, just not
yet. It is a different quantity from the **permanent undercount** (events never captured at all),
which is estimated separately.

The bridge is `still_unreported_fraction` at **+4**, and it decomposes cleanly:

| | still_unreported_+4 | = permanent (imported, realised MC median) | + pipeline beyond +4 |
|---|---|---|---|
| DRC cases | **0.440** | 0.400 | 0.040 |
| DRC deaths | **0.312** | 0.242 | 0.070 |
| Uganda cases | **0.113** | 0.088 | 0.025 |
| Uganda deaths | **0.147** | 0.055 | 0.092 |

The permanent column is **not estimated here** — it is the dedicated undercount estimator's
**same-date, same-anchor** output (§1.1, `forecasts/underreporting/2026-08-11_full.csv`), imported
so the two forecasts join up. In every case `still_unreported_+4 > permanent`, as it must be: the
residual at four weeks is the permanent loss *plus* whatever is still in the pipeline. The
pipeline-beyond-+4 term shrank again for both DRC metrics (cases 0.048 → **0.040**, deaths 0.077 →
**0.070**) because the μ₂ tails were trimmed once more; it **grew** for Uganda (cases 0.015 →
0.025, deaths 0.068 → 0.092) because of the dashboard stall. (Against the imported *input* medians
rather than the realised Monte-Carlo medians the same decomposition reads 0.037 / 0.063 / 0.006 /
0.063; the small difference is Beta-draw skew and is immaterial.)

Two consequences for whoever combines these outputs:

1. **Do not add the two files' numbers together.** `still_unreported_+4` already *contains* the
   permanent undercount; the marginal information this file adds over the undercount estimator is
   the 0.506 / 0.592 recoverable share and its weekly shape.
2. **Possible conservatism.** The undercount estimator derives its ρ by comparing the *current
   ledger* to a benchmark, so if any part of its gap is in fact pipeline rather than permanent
   loss, the permanent column here is too high and the recoverable share correspondingly too low.
   That is also why my implied true weekly case cohort (670) sits above what their cumulative
   correction alone would give — mine adds the not-yet-reported pipeline on top.

---

## 9. Material revisions vs the 2026-08-04 run

| quantity | 2026-08-04 | 2026-08-11 | driver |
|---|---|---|---|
| current_week_ending | 2026-08-01 | **2026-08-08** | grid advanced one week |
| anchor (DRC / Uganda) | 08-02 / 07-28 | **08-08 / 07-28** | 6 new DRC sitreps; **no** new Uganda snapshot |
| within-week growth r | 1.08 (0.92–1.30) | **0.93 (0.78–1.12)** | routine report flow turned down (548 → 461, ratio 0.841); CFR triangulation optimum moved 1.08 → 0.93; 7-week fits 0.76–0.92; deconvolution demoted to the upper bound (§5b) |
| DRC cases w_slow / μ₁ / μ₂ | 0.21 / 8.0 / 26 | **0.19 / 7.5 / 25** | batch share 15.9% → 13.4%; no dump for 17 days; maturing-response literature |
| DRC deaths w_slow / μ₂ | 0.45 / 21 | **0.43 / 20.5** | token cut only — weekly d/c *rose* 0.460 → 0.562, apparent-CFR drift barely eased, 4-week pooled ratio rose |
| implied mean delay, cases / deaths | 11.8 / 12.2 d | **10.9 / 11.7 d** | as above |
| Uganda cut-off model | weekly Tuesday grid | **stalled renewal, G₁ > 14 d observed** | the predicted Tue 2026-08-04 refresh did not occur; dashboard ≥14 d stale (§6) |
| implied CFR_asc from the specs | 0.583 (above p_obs 0.510) | **0.480 (below p_obs 0.508)** | r revision; the prior run's named directional tension has closed |
| w_never source | `underreporting/2026-08-04_full.csv` | **`underreporting/2026-08-11_full.csv` (same date, same anchors)** | the dedicated estimator has been re-run for today |
| w_never DRC cases / deaths | 0.417 / 0.262 | **0.403 / 0.249** | imported, not estimated here |
| w_never Uganda cases / deaths | 0.118 / 0.093 | **0.107 / 0.084** | imported, not estimated here |
| DRC cases unreported_this_week | 0.955 | **0.946** | shorter delay + r < 1 shifting onset mass earlier + thinner permanent tail |
| DRC deaths unreported_this_week | 0.913 | **0.904** | same, smaller |
| Uganda cases / deaths unreported | 0.972 / 0.984 | **0.994 / 0.994** | no report at all inside the cohort week |
| DRC cases / deaths still_+4 | 0.462 / 0.332 | **0.440 / 0.312** | thinner delay tails *and* a thinner imported permanent tail, moving the same way for once |
| Uganda cases / deaths still_+4 | 0.114 / 0.133 | **0.113 / 0.147** | publication stall, partly offset by the lower permanent tail |
| recoverable share, DRC cases / deaths | 0.493 / 0.581 | **0.506 / 0.592** | thinner permanent tail leaves more of the cohort recoverable |
| Monte-Carlo draws / seed | 400k / 20260804 | 400k / 20260811 | — |
| dropped source | Mizumoto 2019 "25.7 → 11.0 d" | — | could not be verified on the article page; replaced by the verified 1.7 wk (95% CI 1.6–1.9) figure |

The DRC revisions are all in the same direction and modest: the reporting system got slightly
faster and the epidemic's reported flow turned down, so the current cohort's missing mass comes
back marginally sooner and its horizon-0 is a little lower. The Uganda revision is large in
horizon-0 and in the tail, and is entirely about the **publication channel**, not epidemiology.

---

## 10. Main uncertainties

1. **No reporting triangle.** The repo has report-date cumulative totals only — no line list, no
   onset dates, no revision history. The delay PMF therefore cannot be *estimated*, only
   constrained (literature shape + §3 dump arithmetic + §5 checks). This remains the single
   largest source of uncertainty and is why the 90% interval on DRC cases spans 0.886–0.981.
2. **Is the turn-down real, and what does it do to the level?** The routine report-date flow fell
   16% and the 4-day block ending 08-08 ran *below* baseline, so the decline is not a capture
   artefact. But r is the least well identified parameter in the model, and the readings disagree
   by more than they did last week (0.76 to 1.07). Because N_true = R/M(r), the *level* of the
   implied cohort is sensitive to r in a way the *fractions* are not: at r = 0.85 the cohort is
   ~559 cases, at r = 1.00 ~772. The published fractions move much less (C₀ changes by ~0.01
   across that range), so treat the count arithmetic of §7 as far softer than the CSV.
3. **The deconvolution disagrees with everything else.** It reads 1.06–1.07 for cases at every λ
   tried, which I judge to be the second-difference penalty pinning the terminal slope rather than
   information (§5b). If it is right and occurrence is still growing, horizon-0 is understated by
   roughly 0.01 and the late fractions slightly overstated. This is a *named directional*
   uncertainty.
4. **Cohort definition.** Horizon 0 is large *because* the cohort is defined by onset/death date.
   Under a report-date reading ("what would a complete report for this week have shown"), the
   unreported fraction would be far smaller. The onset-based convention is deliberate and follows
   McGough et al. (2020) / Höhle & an der Heiden (2014).
5. **Death attribution is still the weakest-identified component.** w_slow = 0.43 is pinned by the
   CFR cross-check (§5c) and the 07-22 dump's composition (236/369 = 0.64 deaths vs the 4-week
   report-date ratio 0.532), not by any direct observation of community-death swabbing in this
   outbreak. The death signals now point mildly *against* any shortening (§3.5), so if anything
   this file's death `late_report` fractions are optimistic.
6. **Testing scale-up cuts both ways.** The investigation queue still grew +1.2%/day, which
   accelerates catch-up (shortening μ₁) *and* surfaces older backlog (fattening the μ₂ tail).
   Both components are kept wide rather than picking a side. The falling isolation stock
   (690 → 595) is the one signal that leans towards genuine de-escalation.
7. **Uganda is conditional, and its channel has stopped.** With a near-certainly-empty cohort the
   Uganda numbers are driven entirely by dashboard publication behaviour. The stalled-renewal
   model rests on a single observed stall during a zero-case lull, and the Beta(0.45, 0.28)
   responsiveness is the widest single judgement in the file — it is why Uganda's intervals are
   enormous (late_+1 90% interval 0.002–0.755 for cases) and why several of its interval endpoints
   sit at the 0.002 / 0.995 clips. Uganda's horizon-0 median is a floored 1.
8. **Capture gaps vs reporting gaps.** The repo holds usable national totals for only 4 of the 7
   cohort-week days, and the 2026-08-06 row had to be discarded as a mis-parse (§1.1). Cumulative
   accounting protects the weekly totals, but the within-week reporting *shape* is thinly observed.
9. **The imported permanent tail dominates `still_unreported_+4`.** `w_never` is a dependency,
   not an output. It is now same-date and same-anchor, which removes last week's staleness risk,
   but it is wide (DRC cases 90% 0.213–0.577; DRC deaths 0.125–0.413) and it has moved between
   every pair of runs (DRC deaths 0.218 → 0.262 → 0.249). If the undercount estimator is revised,
   this file's horizon-0 and still_+k move with it, while the late_report fractions scale roughly
   by (1 − w_never) and their *shape* does not change. Read the recoverable **share**
   (0.506 / 0.592) as this file's own contribution.
10. **Staleness at forecast_date.** DRC data are 3 days old and Uganda's 14 days old on
    2026-08-11; by policy no web source was used to close either gap.
