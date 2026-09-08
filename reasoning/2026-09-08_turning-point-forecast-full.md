# Turning-point / regime-change forecast — 2026 Bundibugyo EVD outbreak

**forecast_date:** 2026-09-08 (Tuesday)
**Output:** `forecasts/turning_points/2026-09-08_full.csv` (80 rows = 2 countries × 2 metrics × 5 events × 4 horizons)
**Prior:** `reasoning/2026-09-01_turning-point-forecast-full.md` + `forecasts/turning_points/2026-09-01_full.csv` — used as a prior and **materially revised, not copied** (§6).
**Scripts:**
- `scripts/turning_point_analysis_2026-09-08.py` — provenance/monotonicity audit, de-spiking, reconstruction-free weekly blocks, OLS-on-logs **and** Poisson-GLM growth fits with quasi-Poisson dispersion, Wallinga–Lipsitch R, Cori Rt with proper gamma quantiles, binary-segmentation change-point search with Bonferroni-corrected F-tests, overdispersed terminal-week test, reporting-artifact diagnostics, robust reference-growth estimator, forward regime simulation with a 13-way sensitivity sweep, Uganda renewal hazard
- `scripts/write_turning_point_forecast_2026-09-08.py` — CSV emission + every coherence self-check (**OVERALL: PASS**)
- `scripts/_turning_point_evidence_2026-09-08.json` — machine-readable evidence blob

This forecast estimates **P(the shape of the curve changes)** — a regime classification at each horizon endpoint. It is **not** a forecast of case or death counts, of spillover, or of under-ascertainment.

> **Headline.** **The post-peak decline that last week's run declared has stalled.** The DRC case curve's third post-peak week came in **up**, not down: the trailing-7 block rose from 75.29/day (week to 08-29) to **80.43/day** (week to 09-05), ×1.068, and the six days 08-31…09-05 ran at **84.0/day** against 73.7/day for the prior full week (×1.140). Read over five reconstruction-free weekly blocks the case curve is now **essentially flat** — 78.0 → 93.0 → 81.3 → 75.3 → 80.4 per day — a **shoulder at ~80 confirmed cases/day with one high week in the middle**, not a descent. The seven weekly-resolution views of the current trend have a median of **−0.5 %/week (×0.995)**, i.e. no drift at all; the 10- and 14-day daily fits are *positive* (×1.12 and ×1.14/week) and a binary-segmentation search prefers a change-point at **2026-08-22** with the post-segment growing at **×1.178/week** (F = 4.62, raw p = 0.020, Bonferroni p = 0.16–0.27). Against that: the uptick is **not statistically significant** on its own (527 → 563, z = +0.52, p = 0.61 at dispersion φ = 4.44), and the lagging 14-day Cori Rt is still below 1 for both metrics (cases **0.942** [0.887, 0.999], P(R>1) = 0.022; deaths **0.856** [0.784, 0.930]) — though the case Rt *rose* for the first time since it crossed. Deaths remain the clearer decline (**−8.7 %/week**, log −0.0915, median view; 28-day fit ×0.892 [0.836, 0.955]) but have visibly flattened in the terminal week (269 → 264, ×0.981) while incremental deaths-per-case falls 0.557 → 0.510 → 0.469 and unresolved confirmed cases climb 1,580 → 1,881 — an outcome-recording deficit (outcome/case = 0.79) that makes a **death-side plateau** the single most likely change. Consequently the modal single regime for DRC cases is `continued_trend` (the shoulder persists) at 0.47 falling to 0.24, with `peak_decline` 0.24 → 0.32 and `reacceleration` 0.23 → 0.25 — the two directions in which the shoulder can break are now near-**symmetric**, which is the substantive change from last week. `any_substantial_change` is **0.53 → 0.76** for DRC cases and **0.50 → 0.72** for DRC deaths. Uganda's chain is quiescent for a sixth consecutive run (79 days since the last case, 0 active contacts) and stays overwhelmingly `continued_trend` (0.93 → 0.85), with `reacceleration` the only live change (0.04 → 0.09).

---

## 1. Sources

### Outbreak figures — repository only (no current-outbreak figures taken from the web)

| Item | File | Provenance |
|---|---|---|
| DRC daily cumulative confirmed cases / deaths / recovered / suspected / isolation / under-investigation | `data/processed/DRC_numerical_data_daily.csv` — **107 rows, 2026-05-14 → 2026-09-05** | INSP RDC national sitreps, mirrored via `INRB-UMIE/BDBV2026-Data`; per-day provenance in `data/processed/DRC_numerical_data_daily_metadata.json` |
| **DRC anchor (both metrics)** | same file, row **`2026-09-05`** | **6,604** cumulative confirmed cases, **3,175** cumulative confirmed deaths, 1,548 recovered, 851 suspects in isolation |
| GitHub-mirror channel (fully parsed, repair-free) | `DRC_numerical_data_daily_metadata.json`, `github.files[*]` | `latest_date` **2026-09-05** for cases (**6,604**), deaths (**3,175**), recovered (**1,548**) and isolation (**851**) — the mirror advanced 08-28 → 09-05 and now **reaches the anchor itself**. Suspect channels are frozen: `under_investigation` at 2026-08-04 (13,393), `cumulative_suspected` at 2026-08-04 (270), `cumulative_suspected_deaths` at 2026-07-11 (91). |
| INSP fallback scrape this run | same metadata, `insp_fallback` | date `2026-09-05`, sitrep **N°114**, `https://insp.cd/sitrep-n114-mvebdb-06-09-2026/` (PDF `https://insp.cd/wp-content/uploads/2026/09/SitRep_MVEBDB_114_05_09_2026.pdf`) — **`values: {}`**, i.e. the fallback contributed **nothing**: every terminal figure comes from the mirror |
| Uganda daily confirmed-case series | `data/processed/uganda/numerical_data_uganda_cases.csv` — 66 rows, 2026-05-15 → **2026-07-28** | Uganda MoH dashboard |
| **Uganda anchor (both metrics)** | same file + snapshot | **20** cumulative confirmed cases, **2** cumulative deaths (2026-07-28) |
| Uganda snapshot (deaths, contacts, admissions, imported/local split, testing, screening) | `data/processed/uganda/numerical_data_uganda_numerical_values.csv` — rows 2026-07-21 and 2026-07-28 | 15 imported / 5 local, 18 recoveries, 0 current admissions, 0 active contacts, 821/831 contacts completed 21-day follow-up, 3,525 persons tested, 5,465 travellers screened |
| Uganda dashboard staleness | `data/processed/uganda/numerical_data_uganda_metadata.json` | `dashboard_as_of_date = 2026-07-28`, `dashboard_updated_relative = "Updated 42 days ago"` |
| Documented INSP sitrep supersessions (revision-risk evidence) | `data/processed/outdated_INSP_reports.csv` | still **3** superseded reports (2026-06-01 N°18, 2026-07-02 N°49, 2026-05-19); **no new supersession this week** |

Both series are national-authority sources (INSP RDC; Uganda MoH), so no WHO-vs-aggregator reconciliation was required. The two countries keep **separate anchors and separate reporting cadences**; the INSP daily sitrep and the MoH dashboard are never mixed onto a common date. All week-over-week comparisons are on a **per-day rate basis** computed as differences of the cumulative series between two dated rows — never on raw weekly totals and never on reconstructed daily values.

### Data quality this run — the first repair-free run of the outbreak

The tile garbling that dominated the previous five runs has **gone away**, because the GitHub mirror caught up to the anchor. Audit output from `scripts/turning_point_analysis_2026-09-08.py`:

- `monotone cases: OK`, `monotone deaths: OK`, `monotone recov: OK` — all three cumulative series are strictly non-decreasing **as filed**, with no re-assignment of stray tiles.
- `deaths+recov<=cases violations: none` — the structural constraint holds on every dated row.
- `rows missing case or death value: ['2026-08-05']` — one row only. `2026-08-05` carries the investigation backlog (14,673) but no usable case/death figure; the 08-04 → 08-06 increment (3,973 → 4,120) is spread evenly at 73.5/day.
- `calendar gaps >1d:` last gap is `2026-07-27` (3 days). **From 2026-08-06 to the anchor the series is gap-free daily** — 31 consecutive days.
- **The `2026-08-06` row that five prior runs discarded as an extraction artifact has been repaired upstream.** It now reads 4,120 cases / 1,887 deaths (metadata: sitrep N°85 group, `insp_gap_fallbacks`), which is monotone and implies 73.5 cases/day over 08-04 → 08-06 — squarely inside the surrounding band. It is therefore **retained** this run, and the previously "contaminated stretch 08-05…08-09" is contaminated no longer.
- **Last week's forced tile repairs are now independently confirmed.** The mirror supplies, repair-free: `2026-08-28 cases = 5,945` (prior run: 5,945 — **MATCH**), `2026-08-30 cases = 6,100` (prior run's contested forced tile: 6,100 — **MATCH**), `2026-08-29 deaths = 2,911` (**MATCH**), `2026-08-27 deaths = 2,824` (**MATCH**). The 2026-09-01 run's constrained re-assignment was correct in all four contested cells. That materially raises confidence in the prior run's *arithmetic* even as this run revises its *conclusion*.

**De-spiking.** A symmetric ±5-day median baseline with a ×2 threshold, excess redistributed over the preceding 7 days. The only event of consequence is **2026-07-22: excess 294.8 cases / 199.0 deaths**, within 2 % of the 289/197, 290/196 and 295/199 that five previous runs obtained independently, and consistent with the sibling `scripts/_evidence_2026-09-08.json` (290/196). It sits **six and a half weeks before the anchor and inside no window used for the current read** — the earliest weekly block used for the reference trend ends 2026-08-08. Because the terminal period has no spikes, **the de-spiked and raw Sunday weekly totals from 2026-08-02 onward are identical** (540, 579, 640, 563, 516), so nothing below depends on the de-spiking at all. The redistribution does distort mid-July (it inflates the week ending 07-19 to 671 by pulling 07-22's backlog backwards); that week is reported for context only and is excluded from every estimator.

### Methods / parameters — from the literature, with citations

**Verified by web search/fetch this run (accessed 2026-09-08):**

| Parameter / method | How it is used here | Source |
|---|---|---|
| **Awareness-driven behaviour change bends epidemics away from peaks and toward plateaus, shoulders and lag-driven oscillations.** Force of infection reduced by the factor `[1+(δ/δ_c)^k]` where δ is the observed death rate; "awareness-based distancing leads to dynamics where incidence decreases very slowly after a peak"; post-peak plateaus arise from a balance between relaxation of distancing and heightened awareness; oscillations amplify with hospital-stay duration `T_H` = 7–28 d | The **structural justification for reading the DRC curve as a shoulder rather than a failed decline**, and for a forward model (`φ` = 0.55, `σ` = 0.09) in which the growth state can wobble up and back down. It is also why a flat `d_ref` is not treated as a modelling failure. | Weitz JS, Park SW, Eksin C, Dushoff J. *Awareness-driven behavior changes can shift the shape of epidemics away from peaks and toward plateaus, shoulders, and oscillations.* PNAS 2020 (22 Dec 2020). https://www.pnas.org/doi/10.1073/pnas.2009911117 ; https://pmc.ncbi.nlm.nih.gov/articles/PMC7273247/ |
| **Change-point detection in epidemic transmission has a quantified delay/false-positive trade-off**: at a 0.8 posterior threshold the median detection delay was **17 days** with a **1 %** false-detection rate; raising the threshold to 0.99 extended the delay to **28 days** for a 0.5 % rate | The reason a **6–8 day** upturn *cannot* be promoted to a declared regime change, and the reason it is expressed as `reacceleration` ≈ 0.23–0.26 rather than a categorical call. It also sets the expectation that if this is a real turn, the confirming evidence lands around **+2 to +4**, not at +1. | Johnson P, Pedersen JL. *Bayesian changepoint detection for epidemic models.* Scientific Reports 2025;15:20545. https://doi.org/10.1038/s41598-025-01944-w ; https://pmc.ncbi.nlm.nih.gov/articles/PMC12219626/ |
| **An EVD curve that has passed its inflection point can reverse.** A Richards-model turning point is defined as the time "at which the rate of accumulation changes from increasing to decreasing, **or vice versa**"; the authors found the West Africa first wave had passed its inflection point and predicted "a second epidemic wave may appear in the near future" | Direct precedent that `reacceleration` must not be suppressed merely because a peak has been passed, and the formal warrant for treating turning points as **bidirectional** in the classification. | Wang X-S, Zhong L. *Ebola outbreak in West Africa: real-time estimation and multiple-wave prediction.* Mathematical Biosciences and Engineering 2015;12(5):1055–1063. doi:10.3934/mbe.2015.12.1055. https://www.aimsciences.org/article/doi/10.3934/mbe.2015.12.1055 |
| **Sub-epidemic decomposition**: "most existing phenomenological growth models only support single-peak outbreak dynamics whereas real epidemics often display more complex transmission trajectories"; the framework "supports a diversity of epidemic trajectories including stable incidence patterns with sustained or damped oscillations", and was evaluated on SARS (Singapore), plague (Madagascar) and the then-ongoing **DRC Ebola** outbreak | Why the observed block sequence 78 → 93 → 81 → 75 → 80 /day is read as **overlapping sub-epidemics across health zones producing a bumpy shoulder**, rather than forced into a single peak-and-decline curve. This is what keeps `plateau` for cases low (the shoulder is the status quo) while keeping both break directions live. | Chowell G, Tariq A, Hyman JM. *A novel sub-epidemic modeling framework for short-term forecasting epidemic waves.* BMC Medicine 2019;17:164. https://bmcmedicine.biomedcentral.com/articles/10.1186/s12916-019-1406-6 |
| **Resurgence is fundamentally harder to detect than control**: "resurgence cannot be reliably detected without significant delays on the order of the disease generation time, even with perfect case reporting", while suppression may be detected **5–10× faster** | Why `reacceleration` cannot be driven low even with Rt < 1 on both metrics, and why `continued_trend` is loaded at +1 (8 days ≈ half of one 15.3-day GI). | Parag KV, Donnelly CA. *Fundamental limits on inferring epidemic resurgence in real time using effective reproduction numbers.* PLoS Comput Biol 2022;18(4):e1010004. https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1010004 ; https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9022826/ |

**Carried forward from earlier runs in this repository (cited there; used unchanged):**

| Parameter / method | Value used | Source |
|---|---|---|
| EVD serial ≈ generation interval, gamma | mean **15.3 d**, SD **9.3 d** → shape a = 2.707, rate b = 0.1769/d | WHO Ebola Response Team, NEJM 2014. https://www.nejm.org/doi/full/10.1056/NEJMoa1411100 |
| R from growth rate r with gamma GI: `R = (1 + r/b)^a` | applied to every r below; the task's simple ~14-day-GI proxy `exp(14r)` is tabulated alongside | Wallinga & Lipsitch, Proc R Soc B 274:599–604 (2007). https://royalsocietypublishing.org/doi/10.1098/rspb.2006.3754 |
| Instantaneous Rt, renewal equation, Gamma(1,5) prior, 14-day sliding window | reported as "Cori Rt"; **known to lag genuine turns by construction** — decisive this week (§3.4) | Cori et al., AJE 2013 (EpiEstim). https://mrc-ide.github.io/EpiEstim/articles/full_EpiEstim_vignette.html ; window-free critique: Parag KV, PLoS Comput Biol 2021;17(9):e1009347. https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1009347 |
| **Risk-averse reproduction number** `E = ΣR_j²/ΣR_j`: standard R weights groups by active infections and so *delays* resurgence detection; E signalled resurgence **2–12 days earlier than R** | quantitative reason a national R of 0.94 **understates** the resurgence hazard when health-zone R is heterogeneous — the principal reason DRC `reacceleration` is never set below 0.23 this week | Parag KV, Thompson RN, Donnelly CA, PLoS Comput Biol 2023;19(7):e1011332. https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1011332 ; https://pmc.ncbi.nlm.nih.gov/articles/PMC10393178/ |
| **EVD tails are long and asymmetric**: West Africa ~10 months to peak (Sept 2014) but cases for a further ~18 months to April 2016; decline rates differed sharply by country | the prior that a post-peak EVD curve decays slowly with a long shoulder; sets the reversion level `μ ≈ −0.045`/week rather than steeper, and caps `peak_decline` | Frieden TR et al., NEJM 2016. https://www.nejm.org/doi/full/10.1056/NEJMsr1513109 |
| **The 42-day rule is not a 95 % criterion**: recommend **63 days** from the last case's symptom onset for preliminary cessation plus **90 days** enhanced surveillance; >95 % confidence only at **42 + 90 = 132 days**. Documented flare-ups **51, 68, 78 and 80 days** after end-of-outbreak declarations | the Uganda hazard schedule: 79 days elapsed (past 42 d and 63 d, **far short of 132 d**), so `reacceleration` decays slowly and stays strictly positive | *A Quantitative Framework for Defining the End of an Infectious Disease Outbreak: Application to Ebola Virus Disease*, Am J Epidemiol. https://pmc.ncbi.nlm.nih.gov/articles/PMC8024054/ ; https://academic.oup.com/aje/article/190/4/642/5922782 |
| **Conflict events reverse an otherwise declining EVD trajectory** in DRC (2018–2020 Nord-Kivu) | empirical basis for the upward jump hazard `p_up` = 0.06/week | Wells CR et al., PNAS 2019. https://www.pnas.org/doi/10.1073/pnas.1913980116 |
| Nuisance background changes masquerade as epidemic change points | reason the change-point search is confined to the clean window 2026-08-08 → anchor, and reason for Bonferroni correction | Juodakis & Marsland, Statistical Papers 2022. https://pmc.ncbi.nlm.nih.gov/articles/PMC8977442/ |
| Change-point detection on surveillance trends | binary segmentation on log de-spiked daily incidence, min segment **8 d and 11 d**, RSS criterion + F-test | Eales et al. https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7616874/ |
| Trend classification from P(R > 1): Growing > 0.90; Likely growing 0.75–0.90; Not changing 0.25–0.75; Likely declining 0.10–0.25; **Declining < 0.10** | applied to the Cori posteriors in §3.4 | CDC, MMWR 2024;73(46). https://www.cdc.gov/mmwr/volumes/73/wr/mm7346a3.htm |
| Reporting delay biases the most recent Rt/incidence **downward**; DRC EVD mature-phase Rt fluctuated **around 0.9** | why the observed uptick is if anything *understated*, and the basis for `μ = −0.045`/week (Rt ≈ 0.9 ⇒ −0.047/week under the gamma GI) | *Assessing reporting delays and the effective reproduction number: the Ebola epidemic in DRC, May 2018–January 2019*, Epidemics 26:128–133. https://www.sciencedirect.com/science/article/pii/S175543651830166X |
| Nowcasting occurred-but-not-yet-reported counts before reading a recent downturn | the right-truncation argument in §3.6 | Höhle & an der Heiden, Biometrics 2014. https://pubmed.ncbi.nlm.nih.gov/24930473/ |
| Apparent EVD plateaus can reflect **diagnostic-throughput constraints** (Liberia lab-capacity experience) | the confirmation-ceiling hypothesis tested against isolation occupancy and yield per bed in §3.6 | https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6675925/ |
| Rt varies substantially **between health zones** within one DRC EVD epidemic | the "national aggregation hides geography" caveat; combines with the risk-averse-R argument | https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6807257/ |
| Onset-to-outcome in EVD ≈ **7.5 d**; case→death notification lags ~2–3 d | the 1–3 week case→death regime lag in the coupled simulation | https://pmc.ncbi.nlm.nih.gov/articles/PMC4707560/ |
| EVD can re-emerge from survivor persistence months to years later | keeps Uganda `reacceleration` strictly above zero past the 42-day mark | https://www.frontiersin.org/journals/virology/articles/10.3389/fviro.2023.1227314/full |
| **No licensed BDBV vaccine** — Ervebo/rVSV-ZEBOV is *Zaire*-specific | no engineered truncation lever → longer shoulders and slower declines than vaccine-controlled EVD | https://cepi.net/bundibugyo-virus-what-it-and-what-it-not ; https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3532309/ |

---

## 2. Framing

### Countries included and excluded

- **DRC — included.** Active national transmission, ~80 confirmed cases/day, 851 suspects in isolation at the anchor. Not remotely closed.
- **Uganda — included** as a *contained-but-not-closed* chain. It is **not** an excluded "single imported/recovered case": the MoH snapshot records 20 cumulative confirmed with **15 imported and 5 local** plus **2 deaths**, i.e. genuine onward domestic transmission occurred. The chain is quiescent (last new confirmed case **2026-06-21**; 0 current admissions; 0 active contacts; 821/831 listed contacts completed 21-day follow-up; 18 of 20 recovered). The repository contains **no record of a formal end-of-outbreak declaration**, so it still counts.
- **Excluded: none.** No third country appears anywhere in `data/processed/`. Had Uganda been only a single imported, recovered case it would have been excluded under the task's rule; the 5 local cases and 2 deaths rule that out. (Recorded explicitly because the exclusion rule requires it.)

### Anchors

Unlike the previous three runs, **both DRC metrics have a value on the same terminal date**, so a single DRC anchor is used — no metric-specific anchors are needed this week.

| country | metric | anchor_date | anchor value |
|---|---|---|---|
| DRC | cases | **2026-09-05** | **6,604** cumulative confirmed cases |
| DRC | deaths | **2026-09-05** | **3,175** cumulative confirmed deaths |
| Uganda | cases | 2026-07-28 | 20 cumulative confirmed cases |
| Uganda | deaths | 2026-07-28 | 2 cumulative deaths |

Supporting DRC values at the anchor: **1,548** recovered, **851** suspects in isolation, 13,393 suspects under investigation (2026-08-04, **32 days stale**), 270 cumulative suspected cases (2026-08-04, 32 days stale), 91 cumulative suspected deaths (2026-07-11, 56 days stale). Naive cumulative CFR **48.08 %** (3,175/6,604).

### Horizons

Week-ending day verified as **Sunday** in code (the newest Sunday row in `data/processed/DRC_numerical_data_daily.csv` is 2026-08-30; every prior forecast in this repository uses Sunday). `forecast_date` 2026-09-08 is a Tuesday, so the next four Sunday week-endings on/after it are:

| horizon | horizon_date | weekday | days_from_anchor, DRC (2026-09-05) | days_from_anchor, Uganda (2026-07-28) |
|---|---|---|---|---|
| +1 | 2026-09-13 | Sunday | **8** | **47** |
| +2 | 2026-09-20 | Sunday | **15** | **54** |
| +3 | 2026-09-27 | Sunday | **22** | **61** |
| +4 | 2026-10-04 | Sunday | **29** | **68** |

Each horizon is a **point-in-time snapshot**: the regime at `horizon_date` versus the anchor trajectory. Paths that rise then fall back (or fall then recover) net to `plateau`. **No monotonicity is imposed across +1→+4** — 2 of the 20 event series come out non-monotone (§9).

### 2.1 Operational definition of the four regimes — and how the reference trajectory moved *again*

The regimes are endpoint comparisons on two quantities computed from the **reported** curve:

- `g_k` — the **local weekly log-growth** of the reported de-spiked curve in the week ending at horizon *k*;
- `N_k` — the **net log level change** from the anchor week to the week ending at horizon *k*; `E_k = k·d_ref` is what pure continuation would deliver.

**The reference drift `d_ref` has moved twice in two weeks, and that is the whole story.** Two weeks ago `d_ref` was growth; last week it was a decline of ~9–11 %/week; this week, for cases, it is **flat**:

| run | DRC cases `d_ref` | DRC deaths `d_ref` | what `continued_trend` meant |
|---|---|---|---|
| 2026-08-25 | ≈ ×0.96/week (a crest) | ≈ ×0.96/week | "the crest holds" |
| 2026-09-01 | ×0.913/week | ×0.876/week | "the post-peak decline grinds on" |
| **2026-09-08** | **×0.995/week** | **×0.913/week** | **"the shoulder persists at ~80 cases/day; deaths keep easing ~9 %/week"** |

The bands must be set so that **the current state falls inside `continued_trend`** — otherwise "no substantial change" would be assigned zero probability by construction. The gates, all reported by the script:

| gate | value | justification |
|---|---|---|
| `TAU_G` (half-width of the same-drift band on `g_k`) | **0.09** | ≈ 0.9 σ of the *pure sampling* week/week log-ratio (√2 × 0.07) and ≈ 0.6 σ of the **observed** week/week log-ratio scatter (sd 0.144 over the last six weekly ratios) |
| `TAU_N0` (net-level tolerance at +1, scaling `√k`) | **0.12** | ≈ 1.7 × the weekly reported-count CV; grows as independent weekly noise accumulates → 0.12, 0.17, 0.21, 0.24 |
| `THETA_UP` (a rise must reach this local growth) | **+0.05/week** | Rt-anchored: with the gamma GI this is **R_WL = 1.113**, i.e. genuinely supercritical rather than a wobble across R = 1 |
| `THETA_DN` (a clear descent must reach this) | **−0.07/week** | **R_WL = 0.854**; combined with a level ≥12 % below the anchor week, this is a decisive descent, not a shallow drift |
| level gates | `N_k ≥ +0.15` forces `reacceleration`; `N_k ≤ −0.12` required for `peak_decline` | prevents a large level shift with flat local growth from being mis-filed as "no change" |

Classification, in order (mutually exclusive and exhaustive):

1. **`continued_trend`** — `|g_k − d_ref| ≤ 0.09` **and** `|N_k − E_k| ≤ 0.12√k`. Verified in code: `cases: continuation g=-0.0053 sits inside [-0.0953,+0.0847]`; `deaths: continuation g=-0.0915 sits inside [-0.1815,-0.0015]`. The status quo is "no substantial change", as required.
2. an **upward** departure (`N_k − E_k > 0.12√k`, or `g_k − d_ref > 0.09` with the level not collapsing) → **`reacceleration`** if `g_k ≥ +0.05` with `N_k ≥ 0`, or `N_k ≥ +0.15`; otherwise **`plateau`** (the decline stopped without the level climbing).
3. a **downward** departure → **`peak_decline`** if `N_k ≤ −0.12` **and** `g_k ≤ −0.07`; otherwise **`plateau`** (a transient dip that nets to no change).

**Stated openly: why `plateau` is low for DRC cases and high for DRC deaths.** For cases, `d_ref` is already ≈ 0 — *the curve is already plateaued*. "Incidence has levelled off relative to now" is therefore close to vacuous as a **change**, and the informative uncertainty is whether the shoulder breaks **up** or **down**. Last week's run assigned `plateau` 0.21–0.24 for cases; **that plateau has now largely materialised**, so it has moved out of the forecast and into the reference regime. For deaths, `d_ref` is a real **−8.7 %/week** decline (log −0.0915) that is visibly flattening, so "the decline stops" is a genuine, well-supported change and `plateau` carries 0.11 → 0.32. A reader who prefers to score "flat at ~80/day" as a plateau rather than as continuation should read DRC-cases `continued_trend + plateau` (0.53 → 0.43) as the "no renewed growth and no decisive descent" probability.

### 2.2 What each regime would look like on the reported curve at +4 (2026-10-04)

So a reader can score this forecast without re-deriving the bands (DRC cases, anchor week 80.4/day):

| regime | reported week ending 2026-10-04 |
|---|---|
| `continued_trend` | roughly **62–100 cases/day** (level within `exp(E_4 ± 0.24)` of the anchor week) **and** that week's growth between **×0.909 and ×1.088** |
| `reacceleration` | ≥ ~**80/day and rising ≥5 %/week** (R_WL ≳ 1.11), or ≥ ~**93/day** on level alone |
| `peak_decline` | ≤ ~**71/day** *and* still falling at ≥7 %/week (R_WL ≲ 0.85) |
| `plateau` | anything else — e.g. ~80/day reached by a path that broke the current drift, or a dip that recovered, or a rise that faded |

---

## 3. DRC — evidence and arithmetic

### 3.1 What the prior run predicted, and how it resolved

The 2026-09-01 run pre-registered two tests and made one contested repair. All three resolved:

| pre-registered item | outcome |
|---|---|
| "the forced 08-30 tile (cases = 6,100) is the conservative reading" | **Confirmed exactly.** The mirror now supplies 6,100 for 08-30, 5,945 for 08-28, 2,911 for 08-29, 2,824 for 08-27 — four out of four matches. |
| "two consecutive sub-0.96 weekly ratios would be genuine peak evidence" (it had fired: ×0.881 then ×0.913) | **A third consecutive sub-0.96 week did *not* arrive.** The week to 09-05 came in at **×1.068**. The two declining weeks stand, but they are now bracketed by flat weeks on both sides. |
| "Has the descent already stalled? …four days of suggestive but thin evidence… it is why `plateau` sits at 0.21–0.24" | **The stall is now the central finding**, on 7–13 days of repair-free data rather than four interpolated ones. The prior run's `plateau` mass was well placed. |

The prior run's error was not arithmetic; it was **treating a single high week (93.0/day, week to 08-15) as a peak from which a decline had begun**, when the five-block view shows that week as a bump on a flat shoulder.

### 3.2 The reconstruction-free weekly block series

Every figure below is a **difference of two dated cumulative values** — no interpolation, no reconstruction, no tile repair. Trailing-7 blocks anchored on 2026-09-05:

| week ending | cum. cases | Δ | cases/day | ×prev | cum. deaths | Δ | deaths/day | ×prev |
|---|---|---|---|---|---|---|---|---|
| 2026-08-01 | 3,748 | 548 | 78.29 | — | 1,657 | 252 | 36.00 | — |
| 2026-08-08 | 4,294 | 546 | **78.00** | ×0.996 | 1,960 | 303 | 43.29 | ×1.202 |
| 2026-08-15 | 4,945 | 651 | **93.00** | ×1.192 | 2,325 | 365 | **52.14** | ×1.205 |
| 2026-08-22 | 5,514 | 569 | **81.29** | ×0.874 | 2,642 | 317 | 45.29 | ×0.868 |
| 2026-08-29 | 6,041 | 527 | **75.29** | ×0.926 | 2,911 | 269 | 38.43 | ×0.849 |
| **2026-09-05 (anchor)** | **6,604** | **563** | **80.43** | **×1.068** | **3,175** | **264** | **37.71** | **×0.981** |

Sunday-aligned weekly totals (identical de-spiked and raw from 08-02 onward): cases 540 → 579 → 640 → 563 → **516**; deaths 270 → 304 → 367 → 302 → **270**. Week-over-week: cases ×1.072, ×1.105, ×0.880, ×0.917; deaths ×1.126, ×1.207, ×0.823, ×0.894.

Partial current week (**2026-08-31 … 09-05, six days**): cases **84.00/day** vs 73.71/day for the prior full Sunday week → **×1.140**; deaths **37.50/day** vs 38.57 → ×0.972. The daily case increments in that span are 86, 64, 92, 94, 86, 82 — five of six above the late-August mean of 73.7.

**Span arithmetic (cases).** Peak block to anchor: 80.43/93.00 = ×0.865 over 3 weeks → **×0.953/week**, halving time 14.3 weeks. Month-long, artifact-immune: 80.43/78.00 = ×1.031 over 4 weeks → **×1.008/week**. One week: **×1.068**. Two weeks: 80.43/81.29 = ×0.989 → ×0.995/week. **The four spans disagree in sign.** That disagreement *is* the flat read; it is not noise to be averaged away and then ignored.

### 3.3 The estimator ladder — fast estimators say "rising", slow ones say "flat"

Log-linear fits on de-spiked daily incidence, windows ending at the anchor. Both OLS-on-logs and a Poisson GLM (which weights by count and is robust to log-outliers) are reported, with quasi-Poisson dispersion φ:

| window | cases, Poisson GLM weekly factor [95 % CI] | φ | R_WL | deaths, Poisson GLM weekly factor [95 % CI] | φ | R_WL |
|---|---|---|---|---|---|---|
| 7 d | ×1.361 [0.902, 2.054] | 2.02 | 1.825 | ×0.772 [0.365, 1.633] | 3.14 | 0.530 |
| 10 d | **×1.117** [0.876, 1.426] | 2.11 | 1.262 | ×0.859 [0.594, 1.243] | 2.31 | 0.702 |
| 14 d | **×1.142** [0.996, 1.309] | 1.75 | 1.317 | ×0.993 [0.809, 1.219] | 1.94 | 0.985 |
| 21 d | ×1.010 [0.930, 1.097] | 2.22 | 1.022 | ×0.911 [0.825, 1.007] | 1.64 | 0.809 |
| 28 d | **×0.961** [0.903, 1.023] | 3.13 | 0.915 | **×0.892** [0.836, 0.953] | 1.80 | 0.770 |
| 35 d | ×0.992 [0.949, 1.038] | 3.17 | 0.984 | ×0.942 [0.897, 0.988] | 1.93 | 0.874 |

Reading: **for cases the 10–14 day fits are above 1 and the 21–35 day fits are at or below 1.** Only the 14-day fit's interval even brushes exclusion of 1 (upper 1.309, lower 0.996). Dispersion φ ≈ 2–3 on a daily basis means these narrow intervals are already inflated and should still be read generously. **For deaths the ladder is coherently below 1** at every window from 10 d out (0.859, 0.993, 0.911, 0.892, 0.942), with the 28-day interval entirely below 1 — deaths really are declining.

**Robust reference (`d_ref`).** Because the daily fits swing by a factor of 1.4/week between adjacent windows, the reference trend is taken at **weekly resolution** as the **median of seven views** (the 1-, 2-, 3- and 4-week backward spans and the log-linear slopes through the last 3, 4 and 5 trailing-7 block levels) — a Theil–Sen-like robust summary:

| metric | views (log-growth per week) | **median `d_ref`** | s_d (spread) |
|---|---|---|---|
| cases | +0.0661, −0.0053, −0.0484, +0.0077, −0.0053, −0.0512, −0.0150 | **−0.0053 (×0.995)** | 0.0394 |
| deaths | −0.0188, −0.0915, −0.1080, −0.0344, −0.0915, −0.1136, −0.0581 | **−0.0915 (×0.913)** | 0.0370 |

So: **cases flat (halving/doubling time effectively infinite; R_WL = 0.989), deaths declining 8.7 %/week (R_WL = 0.812, halving time 7.6 weeks).** The simple ~14-day-GI proxy `exp(14r)` gives 0.989 for cases and 0.833 for deaths. For orientation, the steepest case view (the 3-week span, −0.0484/week) implies a halving time of 14.3 weeks — a shoulder even on its most declining reading.

### 3.4 Cori Rt — why "Declining" here is a *lagging* statement

| date | cases Rt [95 %] | P(R>1) | CDC MMWR class | deaths Rt [95 %] | P(R>1) | class |
|---|---|---|---|---|---|---|
| 2026-08-08 | 1.001 [0.943, 1.061] | 0.510 | Not changing | 0.960 [0.882, 1.041] | 0.161 | Likely declining |
| 2026-08-15 | 1.055 [0.996, 1.115] | 0.966 | Growing | 1.128 [1.044, 1.215] | 0.999 | Growing |
| 2026-08-22 | 1.054 [0.995, 1.114] | 0.964 | Growing | 1.111 [1.029, 1.195] | 0.996 | Growing |
| 2026-08-29 | 0.927 [0.873, 0.983] | 0.006 | Declining | 0.921 [0.848, 0.997] | 0.021 | Declining |
| **2026-09-05** | **0.942** [0.887, 0.999] | **0.022** | **Declining** | **0.856** [0.784, 0.930] | **0.000** | **Declining** |

Two things matter. First, **the case Rt rose** (0.927 → 0.942) — the first increase since it crossed below 1, and consistent with the stall. Second, and more important: a 14-day sliding window on a curve whose GI is 15.3 days is **heavily backward-weighted**. The window ending 09-05 divides incidence over 08-23…09-05 by a force of infection built largely from the *higher* 08-09…08-22 incidence (including the 93.0/day week). Rt < 1 here therefore says "current incidence is below what the preceding two generations imply", which a flat curve following a bump satisfies automatically. Parag (2021) is the formal critique; Parag & Donnelly (2022) is the quantitative version — resurgence needs a detection delay of order one generation interval. **The Cori estimator will keep printing "Declining" for another one to two weeks even if the curve is genuinely flat, and would keep printing it for ~2–3 weeks into a real resurgence.** It is retained as a slow confirmatory instrument, not as the current read.

### 3.5 Change-point search and the significance of the uptick

Binary segmentation on log de-spiked daily incidence, clean window 2026-08-08 → anchor (29 points), minimum segment 8 d and 11 d:

| metric | minseg | change-point | weekly factor pre → post | F | raw p | Bonferroni p |
|---|---|---|---|---|---|---|
| cases | 8 | **2026-08-22** | ×0.998 → **×1.178** | 4.62 | **0.0196** | 0.274 (14 splits) |
| cases | 11 | **2026-08-22** | ×0.998 → **×1.178** | 4.62 | **0.0196** | 0.157 (8 splits) |
| deaths | 8 | 2026-08-29 | ×0.867 → ×0.720 | 1.03 | 0.372 | 1.000 |
| deaths | 11 | 2026-08-26 | ×0.840 → ×0.852 | 0.86 | 0.437 | 1.000 |

The case search is **stable across both minimum segment lengths** and lands on 2026-08-22, splitting the clean window into a flat first segment and a **growing (×1.178/week) second segment**. Raw p = 0.020; after Bonferroni over the searched split positions, p = 0.16–0.27. So: **a consistent, suggestive, not-significant signal that the case curve turned upward around 2026-08-22.** For deaths there is no change-point worth reporting.

**Overdispersed terminal-week test.** Cases 527 → 563 (×1.068), dispersion φ = 4.44 estimated from daily residuals about a local 7-day mean over the last 28 days → z = **+0.52**, p = **0.61**. Deaths 269 → 264 (×0.981), φ = 3.35 → z = −0.12, p = 0.91. **Neither terminal move is individually significant.** This is the single most important calibration fact in the run: the uptick is real in the point estimate, corroborated by the change-point search and the 10–14 day fits, and **statistically weak**. Johnson & Pedersen (2025) put a number on how weak: with 6–8 days of post-change data, a Bayesian change-point detector operating at a 1 % false-detection rate has a **median detection delay of 17 days**. We are inside that delay. Hence `reacceleration` ≈ 0.23–0.26 rather than a call.

### 3.6 Confounders — is the uptick an artifact? Is the earlier decline an artifact?

| candidate artifact | direction | assessment |
|---|---|---|
| **Right-truncation / reporting delay** | would make the terminal week look **too low** | The uptick is therefore **conservative**: if the last days are still filling in, the true terminal rate is *above* 80.4/day. Höhle & an der Heiden (2014); Epidemics 26:128–133. **Cannot explain an upward move.** |
| **Backlog dump** | could manufacture an uptick | The classic signature is a single huge day (07-22: +369 cases). The terminal six days are 86, 64, 92, 94, 86, 82 — **smooth, no dump**. The de-spiker flagged nothing after 2026-08-01. |
| **Confirmation-capacity release / testing scale-up** | could manufacture an uptick | Tested against occupancy and yield. Isolation-occupancy 7-day means: **777.6 → 794.4 → 812.7** (+4.5 % over two weeks). Confirmations per occupied bed: **0.1045 → 0.0948 → 0.0990**. A pure capacity release would show yield jumping with flat occupancy; a pure surveillance expansion would show occupancy jumping with falling yield. **Both rose modestly and together** — the signature of a genuine, modest rise in transmission pressure rather than a laboratory artifact. Liberia's lab-capacity plateau (PMC6675925) is the counter-case and does not match. |
| **Data-channel change (mirror caught up)** | could manufacture either direction | This is the biggest structural change of the week and it was checked directly: the four contested cells from last week's forced repair now arrive repair-free and **match exactly** (5,945 / 6,100 / 2,911 / 2,824). The 08-27 and 08-29 case values that were *missing* last week are now present (5,863 and 6,041) and lie on the interpolation last week assumed. **The channel change did not move the level; it only removed the need for repair.** |
| **Death backfill / outcome-recording lag** | makes the death decline look **too steep** | Unresolved confirmed cases (cases − deaths − recovered): **1,580 → 1,672 → 1,764 → 1,881** across the last four block-ends, growing ~+100/week; outcome recording runs at 63.7/day against a case rate of 80.4/day → **outcome/case = 0.792**. Incremental deaths-per-case has fallen **0.557 → 0.510 → 0.469**. A *constant-fraction* lag preserves the trend, but the deficit is widening slightly (+92, +92, +117), so part of the steeper death decline is probably pending backfill. **This is the main reason DRC-deaths `plateau` is the largest single change probability in the run.** |
| **Genuine CFR improvement** | competing benign explanation for the same numbers | Recoveries are rising (22.9 → 23.7 → 26.0/day), so some of the falling incremental CFR is real discharge throughput. If this is the whole story, deaths legitimately keep declining faster than cases and DRC-deaths `continued_trend` is right. Unresolvable from the repository; it is why deaths `continued_trend` is still 0.50 at +1. |
| **Revision risk** | either | `outdated_INSP_reports.csv` shows **no new supersession this week** (still 3 total). Revision risk is at its lowest of the outbreak. |
| **De-spike mis-specification** | either | The only de-spike event inside any window used is none: the earliest block used ends 2026-08-08 and 07-22 is redistributed into 07-15…07-21. De-spiked and raw weekly totals are **identical from 2026-08-02**. **Cannot drive the read.** |
| **National aggregation hiding geography** | hides both directions | The repository has no health-zone breakdown. PMC6807257 shows Rt varying substantially between zones in one DRC EVD epidemic, and Parag et al. (2023) quantify how a standard national R **understates** resurgence risk when zone-level R is heterogeneous (E signals 2–12 days earlier). The bumpy-shoulder shape (78 → 93 → 81 → 75 → 80) is exactly Chowell et al.'s (2019) overlapping-sub-epidemic signature. **This is the strongest single argument for keeping `reacceleration` high.** |
| **Suspect-channel blindness** | hides both directions | `under_investigation` (13,393) and `cumulative_suspected` (270) are frozen at 2026-08-04, 32 days stale; `suspected_deaths` at 2026-07-11. The leading indicator that would most cleanly separate "more transmission" from "more testing" is **not measurable** and has not been for a month. |

**Conclusion on artifacts.** The *upward* move cannot be produced by right-truncation (wrong sign), by a backlog dump (wrong shape), by the channel change (verified null), or by de-spiking (outside every window). It could be partly produced by a modest surveillance expansion, but occupancy and yield both rose only ~4 %, which argues against it. **The uptick is most likely a real but small increase in transmission, superimposed on a shoulder — and it is not yet statistically distinguishable from noise.** Separately, part of the *death* decline is probably a recording artifact that will be corrected upward.

### 3.7 Forward simulation and the departures from it

An AR(1) model of the weekly log-growth state with parameter uncertainty and jump risk, classified by the §2.1 gates on the **reported** (observation-noised) curve. Parameters, all justified above: `g_0 ~ N(d_ref, s_d)`; reversion `μ ~ N(−0.045, 0.050)` per path (Rt ≈ 0.9 mature-response attractor from Epidemics 26:128–133, converted through the gamma GI); persistence `φ = 0.55`; innovation `σ = 0.09`; upward jump hazard `p_up = 0.06`/week with magnitude U(0.12, 0.40) (Wells et al. 2019 conflict-driven reversal; new-health-zone chain); downward jump `p_dn = 0.07`/week, U(0.10, 0.30) (response push, zone saturation); reported-count noise CV 0.07 (0.08 for deaths). Deaths are **coupled** to cases: `g^D_k = 0.70 · g^C_{k−ℓ} + 0.30 · (own AR term)` with `ℓ` = 1, 2, 3 weeks at probability 0.35, 0.45, 0.20 (onset-to-outcome ≈ 7.5 d plus a 2–3 d notification lag). 300,000 paths.

| | DRC cases | | | | DRC deaths | | | |
|---|---|---|---|---|---|---|---|---|
| horizon | CT | PL | PD | RE | CT | PL | PD | RE |
| +1 | 0.444 | 0.056 | 0.262 | 0.238 | 0.473 | 0.118 | 0.203 | 0.205 |
| +2 | 0.336 | 0.082 | 0.323 | 0.259 | 0.394 | 0.221 | 0.165 | 0.220 |
| +3 | 0.260 | 0.139 | 0.336 | 0.264 | 0.315 | 0.293 | 0.172 | 0.220 |
| +4 | 0.216 | 0.180 | 0.341 | 0.264 | 0.261 | 0.322 | 0.193 | 0.225 |

**Sensitivity sweep on `any_substantial_change`** (13 variants, 80,000 paths each):

| variant | cases +1..+4 | deaths +1..+4 |
|---|---|---|
| **base** | **0.556, 0.664, 0.740, 0.784** | **0.527, 0.606, 0.685, 0.739** |
| `d_ref` = 1-week span (the uptick) | 0.575, 0.701, 0.788, 0.833 | 0.544, 0.611, 0.659, 0.695 |
| `d_ref` = 3-week span (steepest) | 0.548, 0.657, 0.729, 0.773 | 0.520, 0.596, 0.677, 0.736 |
| `d_ref` = 4-block slope | 0.548, 0.657, 0.729, 0.773 | 0.522, 0.601, 0.684, 0.745 |
| `d_ref` = 5-block slope | 0.551, 0.662, 0.736, 0.777 | 0.516, 0.578, 0.639, 0.690 |
| `d_ref` = 21 d / 28 d Poisson GLM | 0.555…0.788 / 0.548…0.773 | 0.531…0.755 / 0.526…0.756 |
| `μ` = −0.02 / −0.08 | 0.549…0.773 / 0.562…0.802 | 0.527…0.758 / 0.523…0.715 |
| `σ` = 0.13 | 0.618, 0.747, 0.815, 0.844 | 0.574, 0.682, 0.756, 0.802 |
| no jumps / jumps doubled | 0.515…0.722 / 0.587…0.824 | 0.525…0.721 / 0.525…0.755 |
| obs noise 0.10 | 0.623, 0.710, 0.776, 0.812 | 0.624, 0.679, 0.738, 0.782 |
| tolerance bands +50 % / −33 % | 0.376…0.602 / 0.691…0.892 | 0.339…0.541 / 0.673…0.867 |
| `s_d` halved | 0.549…0.780 | 0.523…0.736 |
| death coupling `α` = 0.4 | 0.552…0.781 | 0.517…0.705 |

**`any_substantial_change` is remarkably insensitive to `d_ref`** — every one of the six alternative reference drifts lands within ±0.02 of the base at +1 and ±0.06 at +4. It is sensitive almost only to the **tolerance bands** (0.38 → 0.69 at +1), which is a definitional dial, disclosed in §2.1 so a reader can re-cut it. That is the honest statement of what is well determined here: the *aggregate* change probability, not the fine split.

**Judgement adjustments applied to the base simulation** (the filed numbers differ from the table above):

1. **`continued_trend` raised at +1 for both metrics** (cases 0.444 → **0.47**; deaths 0.473 → **0.50**). `+1` is **8 days from the anchor — roughly half of one 15.3-day generation interval**. Under Parag & Donnelly (2022) almost no genuinely new transmission information can land in that time, and the near-term default is that the currently reported regime is what gets reported. Part of the simulation's +1 change mass is also double-counted noise: `s_d` is estimated from observed week-to-week scatter and then observation noise is added on top.
2. **Deaths `any_substantial_change` capped at +1** to 0.50, below the case value of 0.53. Required by the task's lag rule and independently justified: at 8 days a case-side turn cannot yet have propagated through a 1–3 week case→death lag. At +2…+4 the simulation already satisfies the cap naturally (0.606 < 0.664; 0.685 < 0.740; 0.739 < 0.784) and the filed values preserve it with margin (0.60 < 0.65; 0.67 < 0.72; 0.72 < 0.76).
3. **Cases `reacceleration` shaded down at +4** (0.264 → **0.25**) and `plateau` up (0.180 → **0.19**). Mechanistic: a transient upward wobble has four weeks in which to revert, and by the classification rule a path that rises then falls back **nets to `plateau`**. This produces the run's principal non-monotonicity.
4. **Deaths `peak_decline` left non-monotone** (0.20, 0.17, 0.17, 0.19). The case-side stall propagates into deaths at +1/+2 and suppresses a steeper death descent there; by +3/+4 the mature-response drift can reassert. This falls out of the coupled simulation and is retained rather than smoothed.
5. Rounding to 2 dp then forced to satisfy both coherence identities exactly.

### 3.8 Balance of forces, DRC

**Arguing the shoulder breaks upward (`reacceleration`, 0.23–0.26):**
- Week to 09-05 up **×1.068**; partial six days at **84.0/day**, ×1.140 on the prior full week; five of six daily increments above the late-August mean.
- 10-day and 14-day Poisson-GLM fits at **×1.117** and **×1.142**/week (R_WL 1.26 and 1.32); 7-day at ×1.361.
- Change-point search stable across both minimum segment lengths at **2026-08-22**, post-segment **×1.178/week**, raw p = 0.020.
- Isolation occupancy rising (777.6 → 794.4 → **812.7**) *with* yield per bed rising (0.0948 → 0.0990) — pressure, not just testing.
- Unresolved confirmed caseload growing +100/week to **1,881** — a live, un-cleared pool.
- No licensed BDBV vaccine: no ring-vaccination lever to truncate a new chain (CEPI).
- Parag et al. (2023): a national R of 0.94 **understates** resurgence hazard under health-zone heterogeneity, which the repository cannot rule out; Wells et al. (2019): conflict has reversed a declining DRC EVD trajectory before.
- Wang & Zhong (2015): an EVD curve past its inflection point can and did reverse into a second wave.

**Arguing the shoulder breaks downward (`peak_decline`, 0.24–0.32):**
- Cori Rt below 1 on **both** metrics at the anchor (cases 0.942, P(R>1) = 0.022; deaths 0.856, P(R>1) ≈ 0) — CDC MMWR class **"Declining"** for both.
- 28-day fits below 1 for both metrics (cases ×0.961, deaths **×0.892** with the interval entirely below 1); 21-day deaths ×0.911.
- Deaths, the metric least distorted by test-seeking behaviour, are unambiguously the declining one: 52.14 → 45.29 → 38.43 → 37.71/day.
- Peak-block-to-anchor span still **×0.953/week** for cases.
- Recoveries accelerating (22.9 → 23.7 → 26.0/day) — bed turnover improving.
- `μ = −0.045`/week attractor: mature DRC EVD responses have historically settled near Rt ≈ 0.9 (Epidemics 26:128–133).
- The uptick is **not significant** (z = +0.52, p = 0.61) and Bonferroni-corrected change-point p is 0.16–0.27.

**Arguing nothing much changes (`continued_trend`, 0.47 → 0.24 cases):**
- The month-long artifact-immune comparison is **×1.008/week** — as flat as a curve gets.
- The four backward spans disagree in sign; a flat shoulder is the reading that reconciles them.
- Weitz et al. (2020): awareness-driven behaviour change makes post-peak incidence decrease "very slowly", producing exactly this kind of long shoulder; Frieden et al. (2016): EVD tails are long and asymmetric.
- Only 8–29 days of lead time, and the metric is the *reported* curve, which is sticky.

**Why `plateau` differs so sharply between metrics.** Cases: 0.06 → 0.19, low because `d_ref` ≈ 0 means the plateau **already happened** (see §2.1); the mass grows with horizon only because a wobble has more time to revert and net to zero. Deaths: 0.11 → 0.32, the **largest single change probability in the run**, because deaths carry a real −8.7 %/week decline that (i) has already flattened to ×0.981 in the terminal week, (ii) faces a widening outcome-recording deficit that will backfill upward, and (iii) must eventually converge back toward the flat case trajectory through the 1–3 week lag — three independent forces all pointing at "the death decline stops".

---

## 4. Uganda — evidence and arithmetic

### 4.1 State at anchor (2026-07-28) — unchanged for a sixth consecutive run

- **20** cumulative confirmed cases (**15 imported / 5 local**), **2** deaths, **18** recoveries, **0** current admissions.
- **0** active contacts under follow-up; **821 of 831** listed contacts completed 21-day follow-up.
- 3,525 persons tested (up from 2,482 on 07-21 — the one indicator that moved between the two snapshot rows), 5,465 travellers screened, 2,105 inbound / 1,714 outbound travellers recorded, 594 alerts verified of 604 total.
- Last new confirmed case **2026-06-21**. **37 days of observed zero incidence to the anchor; 79 days from the last case to `forecast_date`;** 84, 91, 98 and 105 days at the four horizons.
- Dashboard staleness: **"Updated 42 days ago"** — the series has not advanced in six weeks. This is a **blind gap**, not evidence of zero.

### 4.2 Importation / flare hazard arithmetic

Two independent routes to the same order of magnitude:

1. **Jeffreys posterior on observed zeros.** 0 new confirmed cases over 79 days = **11.29 exposure weeks** → rate **0.5/11.29 = 0.0443/week**.
2. **Attenuation of the observed importation flow.** Uganda accumulated 15 imported cases over the ~5.4 weeks from 2026-05-15 to 2026-06-21 (≈ 2.8/week), then **zero** over the following 11.3 weeks with 5,465 travellers screened — a ≈ 50-fold attenuation, implying ≈ **0.06/week** now.

Applied with a **visibility factor of 0.75** (a genuine new EVD case in Uganda is a major event and would very likely surface, but this particular series is 42 days stale, so appearance *in the repository* by the horizon is not certain), and with one week of pre-horizon lead-in so that "sustained transmission visible at the horizon" requires the introduction to have already occurred:

| horizon | date | days from anchor | days since last case | P(introduction by horizon) | `reacceleration` | `plateau` | `peak_decline` |
|---|---|---|---|---|---|---|---|
| +1 | 2026-09-13 | 47 | 84 | 0.073 | 0.034 | 0.016 | 0.010 |
| +2 | 2026-09-20 | 54 | 91 | 0.113 | 0.053 | 0.025 | 0.013 |
| +3 | 2026-09-27 | 61 | 98 | 0.152 | 0.071 | 0.034 | 0.016 |
| +4 | 2026-10-04 | 68 | 105 | 0.188 | 0.088 | 0.042 | 0.019 |

The split of an introduction into `reacceleration` (0.62) versus `plateau` (0.30) is anchored on Uganda's realised **5-local : 15-imported** ratio and on 821/831 contacts having completed follow-up with 0 active contacts: a fresh introduction into a system with functioning contact tracing more often produces a short off-zero bump than renewed sustained transmission. `peak_decline` is near-vacuous for a chain already at zero — it is held at a small floor (0.010 → 0.019) for the case where a revision reveals a bump that then resolves, or a reclassification of the existing chain.

**Why the hazard is not lower than last week despite seven more days of quiescence.** Two offsetting movements: the endogenous flare hazard fell (79 days versus 72), but **DRC's epidemic stopped declining**, so cross-border importation pressure is flat rather than falling — DRC is still confirming ~80 cases/day with 851 suspects in isolation. The AJE framework is the binding constraint: at 84–105 days since the last case, Uganda is **past 42 days and past the recommended 63-day preliminary threshold but far short of the 132 days** required for >95 % end-of-outbreak confidence, and documented flare-ups have occurred **51, 68, 78 and 80 days after formal declarations** — which, since a declaration follows the last case by at least 42 days, corresponds to roughly 93–122 days post-last-case, a window that begins to overlap the 84–105 days the four horizons occupy. Survivor-mediated re-emergence (Frontiers in Virology 2023) keeps the floor strictly above zero.

### 4.3 Balance of forces, Uganda

**Filed:** cases `continued_trend` **0.93, 0.90, 0.88, 0.85**; `reacceleration` 0.04, 0.06, 0.07, 0.09; `plateau` 0.02, 0.03, 0.03, 0.04; `peak_decline` 0.01, 0.01, 0.02, 0.02. Deaths `continued_trend` **0.97, 0.96, 0.95, 0.93**; `any` 0.03, 0.04, 0.05, 0.07.

- **Up:** DRC's flat, high incidence keeps the corridor loaded; the dashboard's 42-day silence could be hiding an event; 105 days at +4 is still short of 132; four documented flare-ups fall inside this window; no BDBV vaccine for ring control.
- **Down:** 79 days of zero; 0 active contacts and 0 admissions; 821/831 contacts closed out; 18 of 20 cases resolved to recovery; the empirical importation rate has attenuated ~50-fold; and — decisively for a forecast about the *reported* series — a frozen dashboard mechanically favours "no change".
- Filed values are rounded slightly **above** the raw hazard model at +1 (0.07 versus 0.060) so that `peak_decline` retains a non-zero floor rather than rounding to 0.00, per the calibration instruction.

**Uganda deaths.** A new death requires a new case first, then onset-to-outcome ≈ 7.5 days plus notification. `any_substantial_change` for deaths is the case value times P(a death is recorded by the horizon) = 0.25, 0.35, 0.42, 0.46 → 0.018, 0.035, 0.050, 0.069, filed as **0.03, 0.04, 0.05, 0.07** (the +1 value floored at 0.03 so all three components stay strictly positive). This is ≤ the case value at every horizon by a wide margin.

---

## 5. Could the *stall* itself be the artifact?

The symmetric question to last week's. Taken seriously:

| challenge | verdict |
|---|---|
| Is the uptick just the mirror catching up (a level shift, not a rate change)? | **No.** The four cells last week's run repaired are reproduced exactly by the mirror, and the two case values that were missing (08-27, 08-29) landed on the interpolation last week assumed. The channel change moved nothing. |
| Is it one bad day? | **Partly resistant.** Remove the highest day (09-03, +94) and the terminal week is 469/6 = **78.2/day**, still above the prior week's 75.29. Remove the highest **two** (09-03 and 09-02) and it is 377/5 = **75.4/day** — essentially equal to the prior week. So the uptick survives losing one day but not two: it is thin, though not carried by a single day. |
| Is the week ending 08-15 (93.0/day) the artifact instead, making the whole "peak" spurious? | **Possibly, and it matters.** That block rests on 4,294 (08-08, a `parser_preferred` override) and 4,945 (08-15). If 08-08 were understated, the 93.0 is inflated and both the "peak" and the subsequent "decline" shrink toward a flat line — which is the direction this run has already moved. |
| Is 2026-08-05's missing value distorting the 08-08 block? | Marginally. Spreading 08-04 → 08-06 evenly is the only defensible choice; the block total (546) is an exact cumulative difference either way. |
| Does the flat read depend on the median-of-views estimator? | **No.** Every one of the six alternative `d_ref` choices changes `any_substantial_change` by ≤0.02 at +1 and ≤0.06 at +4 (§3.7). |
| Could deaths be the truth and cases the artifact? | **This is the live possibility.** Deaths decline coherently at every window ≥10 d; cases do not. If case ascertainment has been expanding while transmission declines, the truth is closer to the death curve and `peak_decline` deserves more than 0.24–0.32. The counter is the widening outcome-recording deficit (outcome/case = 0.79, unresolved 1,881), which biases the death curve *down*. The two effects are of similar size and unresolvable in the repository — which is why `peak_decline` and `reacceleration` are close to symmetric this week. |

**Conclusion.** The stall rests on a gap-free, repair-free, reconstruction-free 31-day daily series; agreement between the 10-day, 14-day and one-week views; a stable change-point at 08-22; and occupancy/yield diagnostics that point to pressure rather than to laboratory throughput. It is **not statistically significant on its own**, and the honest summary is a **flat reference with near-symmetric break risk in both directions**, not a declaration that the epidemic is growing again.

---

## 6. Material revisions versus the 2026-09-01 prior

| | prior run (anchors 08-30 / 08-29) | this run (single anchor 09-05) |
|---|---|---|
| data quality | 10 of the last 19 days fallback-scraped; four contested forced tiles | **zero repairs**; mirror reaches the anchor; 31 gap-free daily rows; prior repairs all validated |
| DRC cases reference | ×0.913/week (post-peak decline) | **×0.995/week (flat shoulder)** |
| DRC deaths reference | ×0.876/week | **×0.913/week** |
| case Rt | 1.206 (08-21) → 0.923 (08-30), crossing below 1 | 0.927 (08-29) → **0.942 (09-05)** — first rise since the crossing |
| change-point | none reported in the terminal window | **2026-08-22, post-segment ×1.178/week**, stable across minseg 8 and 11 |
| DRC cases `continued_trend` | 0.35, 0.33, 0.32, 0.33 | **0.47, 0.35, 0.28, 0.24** |
| DRC cases `plateau` | 0.24, 0.22, 0.21, 0.21 | **0.06, 0.09, 0.14, 0.19** (the plateau largely *materialised*) |
| DRC cases `peak_decline` | 0.24, 0.27, 0.29, 0.29 | **0.24, 0.30, 0.32, 0.32** (little changed) |
| DRC cases `reacceleration` | 0.17, 0.18, 0.18, 0.17 | **0.23, 0.26, 0.26, 0.25** (up ~50 %) |
| DRC deaths `plateau` | 0.16, 0.15, 0.15, 0.15 | **0.11, 0.22, 0.29, 0.32** (now the largest single change) |
| DRC `any_substantial_change` (cases) | 0.65, 0.67, 0.68, 0.67 | **0.53, 0.65, 0.72, 0.76** (lower at +1, higher at +3/+4) |
| Uganda | ANY 0.11 → 0.14 | **ANY 0.07 → 0.15**; lower near term (79 days of zero), similar/higher at +4 (DRC pressure flat, 132-day threshold unmet) |

The substantive revisions: (i) `plateau` for cases collapses because it happened; (ii) `reacceleration` rises by half because the reference is no longer a decline and three independent estimators point up; (iii) `+1` `continued_trend` rises sharply because "no substantial change" now means "the shoulder holds", which is a much easier target to hit than "the decline grinds on"; (iv) deaths and cases have **decoupled**, so the death-side story is now `plateau` and the case-side story is a symmetric break risk.

---

## 7. Leading indicators to watch (pre-registered)

1. **The next Sunday block (week ending 2026-09-13).** ≥ 86/day (≥ 602/week) makes two consecutive rising weeks and would take `reacceleration` above `peak_decline`; ≤ 72/day (≤ 504/week) restores the decline and would push `peak_decline` toward 0.40.
2. **A second consecutive week above 80.4/day.** Two in a row is the point at which Johnson & Pedersen's (2025) detection-delay arithmetic starts to support a declared change rather than a suspicion.
3. **Isolation occupancy and yield per bed.** Occupancy above ~850 sustained *with* yield above ~0.10 would confirm genuine pressure; occupancy up with yield falling would reclassify the uptick as surveillance expansion.
4. **The unresolved pool (1,881) and outcome/case (0.792).** If outcome/case recovers toward 0.95, the death series is backfilling and death `plateau` should rise further; if the pool keeps growing at +100/week, deaths are being systematically under-recorded at the right edge and the reported death decline should be discounted.
5. **Incremental deaths-per-case (0.469 and falling).** Continued decline supports genuine CFR improvement (deaths `continued_trend`); a rebound toward 0.55 confirms the backfill hypothesis (deaths `plateau`).
6. **Case Rt direction.** A second consecutive rise (0.927 → 0.942 → above 0.96) is the slow confirmatory signal for reacceleration; a return below 0.90 confirms the descent.
7. **Reactivation of the suspect channels** (`under_investigation`, frozen at 13,393 since 2026-08-04). This is the single most valuable missing indicator for separating transmission from testing.
8. **Uganda:** any non-zero row after 2026-06-21, or any advance of `dashboard_as_of_date` past 2026-07-28. Either would immediately move Uganda's probabilities; a formal end-of-outbreak declaration would remove Uganda from scope entirely.

---

## 8. Key uncertainties

1. **Is the uptick real?** z = +0.52, p = 0.61 on its own; Bonferroni-corrected change-point p = 0.16–0.27; the 14-day interval's lower bound is 0.996. Corroborated across three estimators but individually weak in all three. This is the dominant uncertainty and it will only resolve with 1–3 more weeks of data — exactly the delay Johnson & Pedersen (2025) and Parag & Donnelly (2022) predict.
2. **Cases and deaths disagree**, and the repository cannot say which is right. Genuine CFR improvement and right-edge death under-recording produce identical signatures here; they push `peak_decline` and `plateau` in opposite directions.
3. **Health-zone heterogeneity is invisible.** The national aggregate is the only view available. Chowell et al. (2019) and PMC6807257 both imply a bumpy shoulder can be several zone-level epidemics out of phase; Parag et al. (2023) imply the national R then understates resurgence risk. No repository data can resolve this.
4. **Confirmation capacity is unmeasurable.** The suspect channels have been frozen for 32 days. The Liberia experience (PMC6675925) shows a diagnostic ceiling can *manufacture* a plateau; the occupancy/yield diagnostics argue against it here but are indirect.
5. **The `plateau`/`continued_trend` boundary is a threshold convention** when the reference drift is near zero, as it is for cases this week. §2.1 and §2.2 state the convention and the numeric bands so a reader can re-cut it; `any_substantial_change` and `continued_trend + plateau` are the well-determined quantities.
6. **Uganda's series is 42 days stale.** All Uganda probabilities are statements about a series that may simply not update. A single dashboard refresh could move them sharply in either direction.
7. **Revision risk is currently low but not zero.** Three superseded INSP reports on record, none new this week; the mirror has previously advanced and revised simultaneously.
8. **No BDBV vaccine.** There is no intervention lever capable of truncating a shoulder quickly, which is why `μ` is only −0.045/week and why `peak_decline` is capped around 0.32.

---

## 9. Self-check (run by `scripts/write_turning_point_forecast_2026-09-08.py`, OVERALL: PASS)

- header exactly `forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,horizon_date,probability`, and **identical to the header of `forecasts/turning_points/2026-09-01_full.csv`** — **PASS**
- 80 data rows = 2 countries × 2 metrics × 5 events × 4 horizons; **40 rows per country** (DRC 40, Uganda 40) — **PASS**
- `(country, metric, event, horizon)` row order **identical to the 2026-09-01 file** — **PASS**
- `continued_trend + any_substantial_change = 1` at all 16 (country, metric, horizon) cells (±0.01) — **PASS**
- `any_substantial_change = plateau + peak_decline + reacceleration` at all 16 cells (±0.01) — **PASS**
- all 80 probabilities in [0, 1]; **none equal to 0.00 or 1.00** (minimum 0.01, maximum 0.97) — **PASS**
- death `any_substantial_change` ≤ case `any_substantial_change` at every horizon: DRC 0.50 ≤ 0.53, 0.60 ≤ 0.65, 0.67 ≤ 0.72, 0.72 ≤ 0.76; Uganda 0.03 ≤ 0.07, 0.04 ≤ 0.10, 0.05 ≤ 0.12, 0.07 ≤ 0.15 — **PASS**
- horizon dates are the four consecutive Sundays on/after `forecast_date` (2026-09-13, 09-20, 09-27, 10-04); `days_from_anchor` = 8/15/22/29 for DRC (anchor 2026-09-05, both metrics) and 47/54/61/68 for Uganda (anchor 2026-07-28) — **PASS**
- no monotonicity imposed across horizons — **2 of the 20 event series are non-monotone**: DRC cases `reacceleration` (0.23 → 0.26 → 0.26 → **0.25**) and DRC deaths `peak_decline` (0.20 → **0.17 → 0.17** → 0.19); each value is an endpoint comparison against the anchor trajectory, and §3.7 items 3–4 give the mechanism — **PASS**
- every outbreak figure traces to `data/processed/DRC_numerical_data_daily.csv`, `data/processed/DRC_numerical_data_daily_metadata.json`, `data/processed/uganda/numerical_data_uganda_cases.csv`, `data/processed/uganda/numerical_data_uganda_numerical_values.csv`, `data/processed/uganda/numerical_data_uganda_metadata.json` or `data/processed/outdated_INSP_reports.csv`; **no current-outbreak figure comes from the web**; every method and parameter imported from the literature is cited with a URL in §1 — **PASS**
- this is a **regime classification** — P(the shape of the curve changes) — not a forecast of counts, spillover or under-ascertainment; the apparent turn is flagged in §3.5–§3.6 as corroborated across three estimators but **not individually statistically significant**, and the death-side flattening is flagged as **partly a plausible reporting artifact** — **PASS**
