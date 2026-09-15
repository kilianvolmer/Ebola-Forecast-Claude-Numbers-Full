# Turning-point / regime-change forecast — 2026 Bundibugyo EVD outbreak

**forecast_date:** 2026-09-15 (Tuesday)
**Output:** `forecasts/turning_points/2026-09-15_full.csv` (80 rows = 2 countries × 2 metrics × 5 events × 4 horizons)
**Prior:** `reasoning/2026-09-08_turning-point-forecast-full.md` + `forecasts/turning_points/2026-09-08_full.csv` — used as a prior and **materially revised, not copied** (§6).
**Scripts:**
- `scripts/turning_point_analysis_2026-09-15.py` — provenance/monotonicity audit, de-spiking, reconstruction-free weekly blocks, OLS-on-logs **and** Poisson-GLM growth fits with quasi-Poisson dispersion, Wallinga–Lipsitch R, Cori Rt with proper gamma quantiles and CDC MMWR trend classes, binary-segmentation change-point search with Bonferroni-corrected F-tests, overdispersed 7-day **and 14-day** terminal tests, a consecutive-rise run test, reporting-artifact diagnostics, robust reference-growth estimator, forward regime simulation with an 18-way sensitivity sweep, Uganda renewal hazard
- `scripts/turning_point_confounders_2026-09-15.py` — leave-one-day-out and drop-the-two-highest robustness on the terminal week, mirror-only (fallback-free) recomputation, day-of-week audit, explicit test of the pre-registered death-backfill hypothesis with a counterfactual, and four forward-simulation variants (weakened/widened `μ` attractor; explicit reverting outcome-recording catch-up)
- `scripts/write_turning_point_forecast_2026-09-15.py` — CSV emission + every coherence self-check (**OVERALL: PASS**)
- `scripts/_turning_point_evidence_2026-09-15.json`, `scripts/_turning_point_confounders_2026-09-15.json` — machine-readable evidence blobs

This forecast estimates **P(the shape of the curve changes)** — a regime classification at each horizon endpoint. It is **not** a forecast of case or death counts, of spillover, or of under-ascertainment.

> **Headline.** **The shoulder has broken upward.** Last week's run read the DRC case curve as a flat shoulder with near-symmetric break risk and pre-registered two tests. Both resolved **up**. The trailing-7 case block rose a **second** consecutive week — 75.29 → 80.43 → **85.14**/day (×1.068, then ×1.059) — and the rise is now robust in a way last week's was not: it survives **dropping any single day** (leave-one-out range 82.83–87.50/day, all above the prior week) and even dropping the **two** highest days (81.20/day, still ×1.010 on the prior week), and it is present on the repair-free GitHub-mirror channel alone (81.86 → 83.71/day, ×1.023, excluding the two INSP-fallback rows). The lagging Cori Rt for cases **crossed back above 1** — 0.927 → 0.942 → **1.030** [0.971, 1.090], P(R>1) = **0.837**, CDC MMWR class **"Likely growing"** — and the 21-day Poisson-GLM fit is now **×1.088/week with its 95 % interval entirely above 1** [1.018, 1.162]. The binary-segmentation change-point still lands on **2026-08-22** and has strengthened (post-segment ×1.112/week, F = 5.97, raw p = **0.0062**, Bonferroni p = 0.056–0.131), stable across minimum segment lengths 8, 11 and 14 days. The robust reference drift has accordingly moved from ×0.995 to **×1.021/week** for cases: `continued_trend` now means *mild growth persists*, so the salient changes become a further step-up (`reacceleration`) or a levelling-off (`plateau`). **The apparent death "jump" (264 → 300, ×1.136) is not independent evidence of that turn and is flagged as largely a recording artifact**: over 14 days deaths are still *down* (586 → 564, ×0.962), the 35-day fit remains ×0.939 with its interval entirely below 1, and last week's pre-registered backfill test fired exactly as predicted — incremental deaths-per-case rebounded 0.469 → 0.517 and outcome/case 0.792 → 0.817 — while a counterfactual holding deaths/case at its 4-block mean (0.525) implies a terminal death block of **44.72/day, *above* the observed 42.86**, i.e. the death series is still running light relative to the case rise. DRC cases are filed `continued_trend` 0.46 → 0.20 with `reacceleration` **0.26 → 0.29** now the largest single change probability at +3/+4 and `peak_decline` cut to 0.17 → 0.25; `any_substantial_change` is **0.54 → 0.80** for cases and **0.50 → 0.75** for deaths. Uganda is quiescent for a seventh consecutive run (86 days since the last case, 0 active contacts, dashboard 49 days stale) and stays overwhelmingly `continued_trend` (0.93 → 0.84), with `reacceleration` the only live change (0.04 → 0.10), nudged up only because DRC's importation pressure is now *rising* rather than flat.

---

## 1. Sources

### Outbreak figures — repository only (no current-outbreak figures taken from the web)

| Item | File | Provenance |
|---|---|---|
| DRC daily cumulative confirmed cases / deaths / recovered / suspected / isolation / under-investigation | `data/processed/DRC_numerical_data_daily.csv` — **114 rows, 2026-05-14 → 2026-09-12** | INSP RDC national sitreps, mirrored via `INRB-UMIE/BDBV2026-Data`; per-day provenance in `data/processed/DRC_numerical_data_daily_metadata.json` |
| **DRC anchor (both metrics)** | same file, row **`2026-09-12`** (a Saturday) | **7,200** cumulative confirmed cases, **3,475** cumulative confirmed deaths |
| DRC outcome channels at their own endpoint | same file, row `2026-09-10` | **1,671** recovered, **837** suspects in isolation — the anchor row itself carries **no** recovered/isolation value (see the data-quality note below) |
| GitHub-mirror channel (fully parsed, repair-free) | `DRC_numerical_data_daily_metadata.json`, `github.files[*]` | `latest_date` **2026-09-10** for cases (**7,022**), deaths (**3,398**), recovered (**1,671**) and isolation (**837**). Suspect channels remain frozen: `under_investigation` at 2026-08-04 (13,393), `cumulative_suspected` at 2026-08-04 (270), `cumulative_suspected_deaths` at 2026-07-11 (91) — now **39 days** and **63 days** stale. |
| INSP fallback scrape this run (the anchor row) | same metadata, `insp_fallback` | date `2026-09-12`, sitrep **N°121**, `https://insp.cd/sitrep-n121-mvebdb-12-09-2026/` (PDF `https://insp.cd/wp-content/uploads/2026/09/SitRep_MVEBDB_121_12_09_2026.pdf`) — `values: {cases: 7200, deaths: 3475, recovered: "7"}`. The recovered tile is **garbled** and was correctly rejected by the pipeline (it would break monotonicity against 1,671); cases and deaths were retained. |
| INSP gap fallback, 2026-09-11 | same metadata, `insp_gap_fallbacks` | sitrep **N°120**, `https://insp.cd/sitrep-n120-mvebdb-11-09-2026/` — cases **7,113**, deaths **3,437**; recovered/isolation absent |
| Uganda daily confirmed-case series | `data/processed/uganda/numerical_data_uganda_cases.csv` — 66 rows, 2026-05-15 → **2026-07-28** | Uganda MoH dashboard |
| **Uganda anchor (both metrics)** | same file + snapshot | **20** cumulative confirmed cases, **2** cumulative deaths (2026-07-28) |
| Uganda snapshot (deaths, contacts, admissions, imported/local split, testing, screening) | `data/processed/uganda/numerical_data_uganda_numerical_values.csv` — rows 2026-07-21 and 2026-07-28 | 15 imported / 5 local, 18 recoveries, 0 current admissions, 0 active contacts, 821/831 contacts completed 21-day follow-up, 3,525 persons tested, 5,465 travellers screened |
| Uganda dashboard staleness | `data/processed/uganda/numerical_data_uganda_metadata.json` | `dashboard_as_of_date = 2026-07-28`, `dashboard_updated_relative = "Updated 49 days ago"` |
| Documented INSP sitrep supersessions (revision-risk evidence) | `data/processed/outdated_INSP_reports.csv` | still **3** superseded reports (2026-06-01 N°18, 2026-07-02 N°49, 2026-05-19); **no new supersession this week** |

Both series are national-authority sources (INSP RDC; Uganda MoH), so no WHO-vs-aggregator reconciliation was required. The two countries keep **separate anchors and separate reporting cadences**; the INSP daily sitrep and the MoH dashboard are never mixed onto a common date. All week-over-week comparisons are on a **per-day rate basis** computed as differences of the cumulative series between two dated rows — never on raw weekly totals and never on reconstructed daily values.

A web search performed while researching methods surfaced current-outbreak figures from news outlets, a WHO Disease Outbreak News item and an encyclopaedia page. **None of those numbers is used anywhere in this document or in the CSV.** Every outbreak figure below traces to a file under `data/processed/`. The web is used only for the methods and parameters tabulated next.

### Data quality this run — clean, with one localised caveat at the anchor

Audit output from `scripts/turning_point_analysis_2026-09-15.py`:

- `monotone cases: OK`, `monotone deaths: OK`, `monotone recov: OK` — all three cumulative series are strictly non-decreasing **as filed**, with no re-assignment of stray tiles. **Second consecutive repair-free run.**
- `deaths+recov<=cases violations: none` — the structural constraint holds on every dated row that carries all three.
- `rows missing case or death value: ['2026-08-05']` — one row only, unchanged from last week. The 08-04 → 08-06 increment (3,973 → 4,120) is spread evenly at 73.5/day; it sits outside every window used for the current read except the earliest block, whose total is an exact cumulative difference either way.
- `calendar gaps >1d:` last gap is `2026-07-27` (3 days). **From 2026-08-06 to the anchor the series is gap-free daily — 38 consecutive days.**
- **The caveat.** The anchor row (2026-09-12) and the row before it (2026-09-11) are **INSP fallback scrapes**, not mirror rows; the mirror still ends 2026-09-10. The 09-12 scrape parsed `national_cumulative_recovered_cases` as **"7"**, an obvious tile-fragment error, which the pipeline dropped. That a tile in the anchor sitrep was garbled is a warning about the other two tiles from the same grid, so §3.6 and §5 test the terminal read **with the two fallback rows removed entirely**. The case and death values themselves are internally plausible: +91 then +87 cases and +39 then +38 deaths, squarely inside the surrounding band, and monotone against the mirror's 09-10 values.

**De-spiking.** A symmetric ±5-day median baseline with a ×2 threshold, excess redistributed over the preceding 7 days. The only event of consequence is **2026-07-22: excess 294.8 cases / 199.0 deaths**, identical to last week and within 2 % of the values four earlier runs obtained independently. It sits **seven and a half weeks before the anchor and inside no window used for the current read** — the earliest block used for the reference trend ends 2026-08-08. Because the terminal period has no spikes, **the de-spiked and raw Sunday weekly totals from 2026-08-02 onward are identical** (540, 579, 640, 563, 516, 586), so nothing below depends on the de-spiking at all.

### Methods / parameters — from the literature, with citations

**Verified by web search/fetch this run (accessed 2026-09-15):**

| Parameter / method | How it is used here | Source |
|---|---|---|
| **Turning points are intrinsically unpredictable, and the window of dependable forecasting is narrow.** "The time at which the growth in the number of infected individuals halts and starts decreasing cannot be calculated with certainty before the turning point is actually attained; neither can the end of the epidemic after the turning point." Bayesian analysis showed a narrow window for dependable forecasting with trajectory uncertainty expanding rapidly afterwards; the authors attribute prediction failure to **inherent mathematical properties rather than data limitations**. | The formal warrant for the whole framing: probabilities over regimes rather than a declared turn, and for `continued_trend` never being driven below ~0.20 even at +4. It is also why `peak_decline` is **capped** rather than allowed to follow the mean-reversion prior wherever it leads. | Castro M, Ares S, Cuesta JA, Manrubia S. *Predictability: Can the turning point and end of an expanding epidemic be precisely forecast?* PNAS 2020;117(42):26190–26196. doi:10.1073/pnas.2007868117. https://arxiv.org/abs/2004.08842 |
| **Overlapping sub-epidemics generate plateaus followed by resurgence.** The ensemble *n*-sub-epidemic framework "characterizes complex epidemic patterns, including **plateaus, epidemic resurgences, and epidemic waves characterized by multiple peaks of different sizes**", by decomposing an epidemic into overlapping asynchronous sub-epidemics; a plateau is followed by resurgence when **new sub-epidemics are triggered once cumulative cases exceed a threshold**, letting a previously stable trajectory experience renewed growth from emerging transmission chains. Ensemble(4) beat ARIMA in 69.4 % of 30-day forecasts (WIS 377.6–421.3 vs 439.29–767.05; 95 % coverage 82.2–88.2 % vs 58–60.3 %). | **The mechanism this week's data look like.** The block sequence 78.0 → 93.0 → 81.3 → 75.3 → 80.4 → 85.1 is a shoulder from which renewed growth has emerged — precisely the plateau-then-resurgence signature — and it is the reason `reacceleration` is raised above the base simulation rather than treated as noise around a flat line. | Chowell G, Dahal S, Tariq A, Roosa K, Hyman JM, Luo R. *An ensemble n-sub-epidemic modeling framework for short-term forecasting epidemic trajectories: Application to the COVID-19 pandemic in the USA.* PLoS Comput Biol 2022; preprint medRxiv 2022.06.19.22276608. https://pmc.ncbi.nlm.nih.gov/articles/PMC9258290/ ; doi:10.1101/2022.06.19.22276608 |
| **Resurgence is fundamentally harder to detect than control**: "resurgence cannot be reliably detected without significant delays on the order of the generation time of the disease, even when case reporting is perfect"; constraints "worsen with smaller epidemic size, steepness of the upswing in R and spatial or demographic heterogeneities", while suppression may be ascertained **5–10× faster**. A risk-averse alternative led R by **up to 2 weeks**. | Re-verified this run. Two functions: (i) it justifies loading `continued_trend` at **+1** (8 days ≈ half of one 15.3-day generation interval — almost no new transmission information can land); (ii) it says the confirmation of this week's upturn should be expected at **+2 to +4**, not at +1, which is why `reacceleration` rises across horizons rather than being declared now. | Parag KV, Donnelly CA. *Fundamental limits on inferring epidemic resurgence in real time using effective reproduction numbers.* PLoS Comput Biol 2022;18(4):e1010004. https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1010004 ; https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9022826/ |

**Carried forward from earlier runs in this repository (cited there; used unchanged):**

| Parameter / method | Value used | Source |
|---|---|---|
| EVD serial ≈ generation interval, gamma | mean **15.3 d**, SD **9.3 d** → shape a = 2.707, rate b = 0.1769/d | WHO Ebola Response Team, NEJM 2014. https://www.nejm.org/doi/full/10.1056/NEJMoa1411100 |
| R from growth rate r with gamma GI: `R = (1 + r/b)^a` | applied to every r below; the task's simple ~14-day-GI proxy `exp(14r)` is tabulated alongside | Wallinga & Lipsitch, Proc R Soc B 274:599–604 (2007). https://royalsocietypublishing.org/doi/10.1098/rspb.2006.3754 |
| Instantaneous Rt, renewal equation, Gamma(1,5) prior, 14-day sliding window | reported as "Cori Rt"; **known to lag genuine turns by construction** — decisive again this week, but now in the *opposite* direction (§3.4) | Cori et al., AJE 2013 (EpiEstim). https://mrc-ide.github.io/EpiEstim/articles/full_EpiEstim_vignette.html ; window-free critique: Parag KV, PLoS Comput Biol 2021;17(9):e1009347. https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1009347 |
| **Risk-averse reproduction number** `E = ΣR_j²/ΣR_j`: standard R weights groups by active infections and so *delays* resurgence detection; E signalled resurgence **2–12 days earlier than R** | quantitative reason a national R understates resurgence hazard when health-zone R is heterogeneous — this week it argues the freshly-crossed Rt = 1.030 is a **floor**, not a ceiling | Parag KV, Thompson RN, Donnelly CA, PLoS Comput Biol 2023;19(7):e1011332. https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1011332 ; https://pmc.ncbi.nlm.nih.gov/articles/PMC10393178/ |
| **Change-point detection in epidemic transmission has a quantified delay/false-positive trade-off**: at a 0.8 posterior threshold the median detection delay was **17 days** with a **1 %** false-detection rate; at 0.99 the delay extended to **28 days** for 0.5 % | We are now **21 days** past the 2026-08-22 change-point, i.e. **past the 17-day median detection delay** — the reason the upturn is promoted from "suspicion" to "the reference trend" this week, while still short of the 28-day high-confidence threshold | Johnson P, Pedersen JL. *Bayesian changepoint detection for epidemic models.* Sci Rep 2025;15:20545. https://doi.org/10.1038/s41598-025-01944-w ; https://pmc.ncbi.nlm.nih.gov/articles/PMC12219626/ |
| **An EVD curve that has passed its inflection point can reverse** — a Richards turning point is where accumulation changes "from increasing to decreasing, **or vice versa**"; a second wave was predicted for West Africa | direct precedent for the bidirectional treatment of turning points, and the specific precedent for what has now happened here | Wang X-S, Zhong L. *Math Biosci Eng* 2015;12(5):1055–1063. doi:10.3934/mbe.2015.12.1055. https://www.aimsciences.org/article/doi/10.3934/mbe.2015.12.1055 |
| **Awareness-driven behaviour change bends epidemics toward plateaus, shoulders and lag-driven oscillations**; post-peak plateaus arise from a balance between relaxation of distancing and heightened awareness; oscillations amplify with hospital-stay duration | why a shoulder can break upward when awareness relaxes, and the structural justification for the AR(1) growth-state model with persistence `φ` = 0.55 and innovation `σ` = 0.09 | Weitz JS, Park SW, Eksin C, Dushoff J. PNAS 2020. https://www.pnas.org/doi/10.1073/pnas.2009911117 ; https://pmc.ncbi.nlm.nih.gov/articles/PMC7273247/ |
| Sub-epidemic decomposition of a bumpy curve (the 2019 predecessor framework, evaluated on DRC Ebola among others) | the reading of 78 → 93 → 81 → 75 → 80 → 85 as overlapping health-zone sub-epidemics | Chowell G, Tariq A, Hyman JM. *BMC Medicine* 2019;17:164. https://bmcmedicine.biomedcentral.com/articles/10.1186/s12916-019-1406-6 |
| **EVD tails are long and asymmetric**: West Africa ~10 months to peak but cases for a further ~18 months; decline rates differed sharply by country | the prior that a post-peak EVD curve decays slowly; sets the reversion level `μ` and caps `peak_decline` | Frieden TR et al., NEJM 2016. https://www.nejm.org/doi/full/10.1056/NEJMsr1513109 |
| **The 42-day rule is not a 95 % criterion**: **63 days** from the last case's symptom onset for preliminary cessation plus **90 days** enhanced surveillance; >95 % confidence only at **42 + 90 = 132 days**. Documented flare-ups **51, 68, 78 and 80 days** after end-of-outbreak declarations | the Uganda hazard schedule: 86 days elapsed at `forecast_date`, 91–112 days at the four horizons — past 42 d and 63 d, **far short of 132 d** | *A Quantitative Framework for Defining the End of an Infectious Disease Outbreak*, Am J Epidemiol. https://pmc.ncbi.nlm.nih.gov/articles/PMC8024054/ ; https://academic.oup.com/aje/article/190/4/642/5922782 |
| **Conflict events reverse an otherwise declining EVD trajectory** in DRC (2018–2020 Nord-Kivu) | empirical basis for the upward jump hazard `p_up`, raised from 0.06 to **0.08**/week this run (§3.7) | Wells CR et al., PNAS 2019. https://www.pnas.org/doi/10.1073/pnas.1913980116 |
| Nuisance background changes masquerade as epidemic change points | reason the change-point search is confined to the clean window 2026-08-08 → anchor, and reason for Bonferroni correction | Juodakis & Marsland, *Statistical Papers* 2022. https://pmc.ncbi.nlm.nih.gov/articles/PMC8977442/ |
| Change-point detection on surveillance trends | binary segmentation on log de-spiked daily incidence, min segment **8, 11 and 14 d**, RSS criterion + F-test | Eales et al. https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7616874/ |
| Trend classification from P(R > 1): Growing > 0.90; **Likely growing 0.75–0.90**; Not changing 0.25–0.75; Likely declining 0.10–0.25; Declining < 0.10 | applied to the Cori posteriors in §3.4 — cases are **"Likely growing"** this week | CDC, MMWR 2024;73(46). https://www.cdc.gov/mmwr/volumes/73/wr/mm7346a3.htm |
| Reporting delay biases the most recent Rt/incidence **downward**; DRC EVD mature-phase Rt fluctuated **around 0.9** | why the observed rise is if anything *understated*, and the basis for the `μ` attractor — **weakened and widened this run** because three consecutive weeks have contradicted it | *Assessing reporting delays and the effective reproduction number: the Ebola epidemic in DRC, May 2018–January 2019*, Epidemics 26:128–133. https://www.sciencedirect.com/science/article/pii/S175543651830166X |
| Nowcasting occurred-but-not-yet-reported counts before reading a recent downturn | the right-truncation argument in §3.6 | Höhle & an der Heiden, Biometrics 2014. https://pubmed.ncbi.nlm.nih.gov/24930473/ |
| Apparent EVD plateaus can reflect **diagnostic-throughput constraints** (Liberia lab-capacity experience) | the confirmation-ceiling hypothesis tested against isolation occupancy and yield per bed in §3.6 | https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6675925/ |
| Rt varies substantially **between health zones** within one DRC EVD epidemic | the "national aggregation hides geography" caveat; combines with the risk-averse-R argument | https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6807257/ |
| Onset-to-outcome in EVD ≈ **7.5 d**; case→death notification lags ~2–3 d | the 1–3 week case→death regime lag in the coupled simulation | https://pmc.ncbi.nlm.nih.gov/articles/PMC4707560/ |
| EVD can re-emerge from survivor persistence months to years later | keeps Uganda `reacceleration` strictly above zero past the 42-day mark | https://www.frontiersin.org/journals/virology/articles/10.3389/fviro.2023.1227314/full |
| **No licensed BDBV vaccine** — Ervebo/rVSV-ZEBOV is *Zaire*-specific | no engineered truncation lever → longer shoulders, slower declines, and no ring-vaccination brake on a newly-growing chain | https://cepi.net/bundibugyo-virus-what-it-and-what-it-not ; https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3532309/ |

---

## 2. Framing

### Countries included and excluded

- **DRC — included.** Active national transmission, ~85 confirmed cases/day at the anchor, 837 suspects in isolation and 1,953 unresolved confirmed cases on the last fully-populated row. Not remotely closed.
- **Uganda — included** as a *contained-but-not-closed* chain. It is **not** an excluded "single imported/recovered case": the MoH snapshot records 20 cumulative confirmed with **15 imported and 5 local** plus **2 deaths**, i.e. genuine onward domestic transmission occurred. The chain is quiescent (last new confirmed case **2026-06-21**; 0 current admissions; 0 active contacts; 821/831 listed contacts completed 21-day follow-up; 18 of 20 recovered). The repository contains **no record of a formal end-of-outbreak declaration**, so it still counts.
- **Excluded: none.** No third country appears anywhere in `data/processed/`. Had Uganda been only a single imported, recovered case it would have been excluded under the task's rule; the 5 local cases and 2 deaths rule that out. (Recorded explicitly because the exclusion rule requires it.)

### Anchors

Both DRC metrics have a value on the same terminal date, so a single DRC anchor is used.

| country | metric | anchor_date | anchor value |
|---|---|---|---|
| DRC | cases | **2026-09-12** | **7,200** cumulative confirmed cases |
| DRC | deaths | **2026-09-12** | **3,475** cumulative confirmed deaths |
| Uganda | cases | 2026-07-28 | 20 cumulative confirmed cases |
| Uganda | deaths | 2026-07-28 | 2 cumulative deaths |

Supporting DRC values, taken at **2026-09-10**, the last row on which they exist: **1,671** recovered, **837** suspects in isolation. Frozen channels: 13,393 suspects under investigation and 270 cumulative suspected cases (both 2026-08-04, **39 days stale**), 91 cumulative suspected deaths (2026-07-11, **63 days stale**). Naive cumulative CFR at the anchor **48.26 %** (3,475/7,200).

### Horizons

Week-ending day verified as **Sunday** in code (the newest Sunday row in `data/processed/DRC_numerical_data_daily.csv` is 2026-09-06; every prior forecast in this repository uses Sunday). `forecast_date` 2026-09-15 is a Tuesday, so the next four Sunday week-endings on/after it are:

| horizon | horizon_date | weekday | days_from_anchor, DRC (2026-09-12) | days_from_anchor, Uganda (2026-07-28) |
|---|---|---|---|---|
| +1 | 2026-09-20 | Sunday | **8** | **54** |
| +2 | 2026-09-27 | Sunday | **15** | **61** |
| +3 | 2026-10-04 | Sunday | **22** | **68** |
| +4 | 2026-10-11 | Sunday | **29** | **75** |

Each horizon is a **point-in-time snapshot**: the regime at `horizon_date` versus the anchor trajectory. Paths that rise then fall back (or fall then recover) net to `plateau`. **No monotonicity is imposed across +1→+4** — 1 of the 20 event series comes out non-monotone (§9).

### 2.1 Operational definition of the four regimes — and how the reference trajectory moved *again*

The regimes are endpoint comparisons on two quantities computed from the **reported** curve:

- `g_k` — the **local weekly log-growth** of the reported de-spiked curve in the week ending at horizon *k*;
- `N_k` — the **net log level change** from the anchor week to the week ending at horizon *k*; `E_k = k·d_ref` is what pure continuation would deliver.

**The reference drift `d_ref` has now moved three times in three weeks, and for cases it has crossed into positive territory:**

| run | DRC cases `d_ref` | DRC deaths `d_ref` | what `continued_trend` meant |
|---|---|---|---|
| 2026-08-25 | ≈ ×0.96/week (a crest) | ≈ ×0.96/week | "the crest holds" |
| 2026-09-01 | ×0.913/week | ×0.876/week | "the post-peak decline grinds on" |
| 2026-09-08 | ×0.995/week | ×0.913/week | "the shoulder persists at ~80 cases/day; deaths keep easing ~9 %/week" |
| **2026-09-15** | **×1.021/week** | **×0.982/week** | **"mild renewed growth persists at ~85 cases/day; deaths are flat-to-easing"** |

The bands must be set so that **the current state falls inside `continued_trend`** — otherwise "no substantial change" would be assigned zero probability by construction. The gates are **unchanged from 2026-09-08** so the two filings are directly comparable:

| gate | value | justification |
|---|---|---|
| `TAU_G` (half-width of the same-drift band on `g_k`) | **0.09** | ≈ 0.9 σ of the *pure sampling* week/week log-ratio (√2 × 0.07) and ≈ 0.6 σ of the **observed** week/week log-ratio scatter |
| `TAU_N0` (net-level tolerance at +1, scaling `√k`) | **0.12** | ≈ 1.7 × the weekly reported-count CV; grows as independent weekly noise accumulates → 0.12, 0.17, 0.21, 0.24 |
| `THETA_UP` (a rise must reach this local growth) | **+0.05/week** | Rt-anchored: with the gamma GI this is **R_WL = 1.113**, i.e. genuinely supercritical rather than a wobble across R = 1 |
| `THETA_DN` (a clear descent must reach this) | **−0.07/week** | **R_WL = 0.854**; combined with a level ≥12 % below the anchor week, this is a decisive descent, not a shallow drift |
| level gates | `N_k ≥ +0.15` forces `reacceleration`; `N_k ≤ −0.12` required for `peak_decline` | prevents a large level shift with flat local growth from being mis-filed as "no change" |

Classification, in order (mutually exclusive and exhaustive):

1. **`continued_trend`** — `|g_k − d_ref| ≤ 0.09` **and** `|N_k − E_k| ≤ 0.12√k`. Verified in code: `cases: continuation g=+0.0205 sits inside [-0.0695,+0.1105]` (weekly ×0.933…×1.117); `deaths: continuation g=-0.0184 sits inside [-0.1084,+0.0716]` (weekly ×0.897…×1.074). The status quo is "no substantial change", as required.
2. an **upward** departure (`N_k − E_k > 0.12√k`, or `g_k − d_ref > 0.09` with the level not collapsing) → **`reacceleration`** if `g_k ≥ +0.05` with `N_k ≥ 0`, or `N_k ≥ +0.15`; otherwise **`plateau`** (the rise stopped without the level climbing).
3. a **downward** departure → **`peak_decline`** if `N_k ≤ −0.12` **and** `g_k ≤ −0.07`; otherwise **`plateau`** (a transient dip that nets to no change).

**Stated openly: the convention's consequence this week is the mirror image of last week's.** Last week `d_ref` for cases was ≈ 0, so "the curve levels off" was nearly vacuous as a *change* and `plateau` was pushed down to 0.06. This week `d_ref` is **positive**, so "the rise levels off" is once again a genuine, informative change, and `plateau` for cases climbs back to **0.11 → 0.26**. Symmetrically, `peak_decline` is now a **bigger ask** than last week: it requires reversing a curve that is currently rising, not merely continuing a decline. A reader who prefers to score "flat at ~85/day" as a plateau rather than as continuation should note that the `continued_trend` band spans weekly ×0.933 to ×1.117, which is wide enough to contain both "flat shoulder" and "mild growth" — the honest statement being that at ±0.09/week resolution the two are not distinguishable on 4 weeks of data, and `continued_trend + plateau` (0.57 → 0.46 for cases) is the "no decisive descent and no step-change upward" probability.

### 2.2 What each regime would look like on the reported curve at +4 (2026-10-11)

So a reader can score this forecast without re-deriving the bands (DRC cases, anchor week **85.14/day**, `E_4` = 4 × 0.0205 = 0.082):

| regime | reported week ending 2026-10-11 |
|---|---|
| `continued_trend` | roughly **73–118 cases/day** (level within `exp(E_4 ± 0.24)` of the anchor week; central expectation ≈ 92/day) **and** that week's growth between **×0.933 and ×1.117** |
| `reacceleration` | ≥ ~**85/day and rising ≥5 %/week** (R_WL ≳ 1.11), or ≥ ~**99/day** on level alone |
| `peak_decline` | ≤ ~**76/day** *and* still falling at ≥7 %/week (R_WL ≲ 0.85) |
| `plateau` | anything else — e.g. ~85–90/day reached by a path that broke the current drift, or a dip that recovered, or a surge that faded |

---

## 3. DRC — evidence and arithmetic

### 3.1 What the prior run predicted, and how it resolved

The 2026-09-08 run pre-registered eight indicators. The five that were resolvable this week all resolved, and **four of the five resolved upward**:

| pre-registered item | outcome |
|---|---|
| #1 "The next Sunday block. ≥ 86/day (≥ 602/week) makes two consecutive rising weeks and would take `reacceleration` above `peak_decline`; ≤ 72/day (≤ 504/week) restores the decline." | **Up, just short of the numeric trigger.** The trailing-7 block ending 2026-09-12 is **85.14/day (596/week)** — 1 % below the 86/day threshold but unambiguously a **second consecutive rising week**. The Sunday-aligned block ending 09-06 came in at **586 (83.71/day), ×1.136** on the prior Sunday week. The spirit of the trigger fired; the letter missed by six cases. `reacceleration` is accordingly moved **above** `peak_decline` at every horizon. |
| #2 "A second consecutive week above 80.4/day is the point at which the detection-delay arithmetic starts to support a declared change." | **Fired.** 80.43 → **85.14**/day. We are also now **21 days** past the 2026-08-22 change-point, past Johnson & Pedersen's **17-day median detection delay** at a 1 % false-detection rate. |
| #3 "Occupancy above ~850 sustained *with* yield above ~0.10 confirms genuine pressure; occupancy up with yield falling reclassifies the uptick as surveillance expansion." | **Ambiguous, leaning genuine.** Occupancy 7-day means 807.4 → 790.9 → **827.6** (below the 850 trigger); yield per occupied bed 0.0863 → 0.1035 → **0.1012** (above 0.10). Yield is *not* falling, so the surveillance-expansion reading is not supported. |
| #4 "If outcome/case recovers toward 0.95 the death series is backfilling; if the pool keeps growing at +100/week, deaths are systematically under-recorded at the right edge." | **Both, simultaneously.** outcome/case 0.792 → **0.817** (partial recovery) while the unresolved pool grew 1,846 → **1,953** (+107). The catch-up has begun and is **incomplete**. |
| #5 "Incremental deaths-per-case: a rebound toward 0.55 confirms the backfill hypothesis." | **Fired.** 0.469 → **0.517** on the outcome-aligned blocks, back inside the 0.529–0.551 band of the three preceding blocks. **This is the single most important reason the death "jump" is not read as new transmission.** |
| #6 "Case Rt direction: a second consecutive rise (0.927 → 0.942 → above 0.96) is the slow confirmatory signal." | **Fired, and overshot.** 0.942 → **1.030**, crossing above 1 and moving the CDC MMWR class from *Declining* to **Likely growing**. |
| #7 "Reactivation of the suspect channels." | **Did not happen.** `under_investigation` still frozen at 13,393 (2026-08-04). |
| #8 "Uganda: any non-zero row, or any advance of `dashboard_as_of_date`." | **Neither.** Still 2026-07-28; staleness went 42 → 49 days. |

The prior run's substantive judgement — a flat reference with near-symmetric break risk — was correct in direction and correctly placed its `reacceleration` mass at 0.23–0.26 when the evidence was still thin. Its error, if any, was **filing `peak_decline` at 0.24–0.32, above `reacceleration`, when the fast estimators had already turned up**.

### 3.2 The reconstruction-free weekly block series

Every figure below is a **difference of two dated cumulative values** — no interpolation, no reconstruction, no tile repair. Trailing-7 blocks anchored on 2026-09-12:

| week ending | cum. cases | Δ | cases/day | ×prev | cum. deaths | Δ | deaths/day | ×prev |
|---|---|---|---|---|---|---|---|---|
| 2026-08-01 | 3,748 | 548 | 78.29 | — | 1,657 | 252 | 36.00 | — |
| 2026-08-08 | 4,294 | 546 | **78.00** | ×0.996 | 1,960 | 303 | 43.29 | ×1.202 |
| 2026-08-15 | 4,945 | 651 | **93.00** | ×1.192 | 2,325 | 365 | **52.14** | ×1.205 |
| 2026-08-22 | 5,514 | 569 | **81.29** | ×0.874 | 2,642 | 317 | 45.29 | ×0.868 |
| 2026-08-29 | 6,041 | 527 | **75.29** | ×0.926 | 2,911 | 269 | 38.43 | ×0.849 |
| 2026-09-05 | 6,604 | 563 | **80.43** | ×1.068 | 3,175 | 264 | 37.71 | ×0.981 |
| **2026-09-12 (anchor)** | **7,200** | **596** | **85.14** | **×1.059** | **3,475** | **300** | **42.86** | **×1.136** |

Sunday-aligned weekly totals (identical de-spiked and raw from 08-02 onward): cases 540 → 579 → 640 → 563 → 516 → **586**; deaths 270 → 304 → 367 → 302 → 270 → **276**. Week-over-week: cases ×1.072, ×1.105, ×0.880, ×0.917, **×1.136**; deaths ×1.126, ×1.207, ×0.823, ×0.894, **×1.022**.

Partial current week (**2026-09-07 … 09-12, six days**): cases **85.67/day** vs 83.71/day for the prior full Sunday week → **×1.023**; deaths **41.50/day** vs 39.43 → ×1.053. The daily case increments over the terminal week are **82, 71, 86, 99, 80, 91, 87** — smooth, with no single dominating day.

**Span arithmetic (cases).** Trough to anchor: 85.14/75.29 = ×1.131 over 2 weeks → **×1.063/week**, doubling time 11.3 weeks. Peak block to anchor: 85.14/93.00 = ×0.916 over 4 weeks → ×0.978/week. Five-week, artifact-immune: 85.14/78.00 = ×1.092 → **×1.018/week**. One week: **×1.059**. **All but the peak-referenced span are now positive** — a reversal of last week, when the four spans disagreed in sign.

**Span arithmetic (deaths).** One week ×1.136; two weeks 42.86/38.43 = ×1.115 → ×1.056/week; three weeks 42.86/45.29 = ×0.946 → ×0.982/week; four weeks 42.86/52.14 = ×0.822 → ×0.952/week. **The death spans still disagree in sign**, and the long ones dominate in §3.6.

### 3.3 The estimator ladder — cases coherent upward, deaths genuinely split

Log-linear fits on de-spiked daily incidence, windows ending at the anchor. Both OLS-on-logs and a Poisson GLM (which weights by count and is robust to log-outliers) are reported, with quasi-Poisson dispersion φ:

| window | cases, Poisson GLM weekly factor [95 % CI] | φ | R_WL | deaths, Poisson GLM weekly factor [95 % CI] | φ | R_WL |
|---|---|---|---|---|---|---|
| 7 d | ×1.155 [0.872, 1.530] | 0.91 | 1.347 | ×0.806 [0.542, 1.198] | 0.52 | 0.595 |
| 10 d | ×1.014 [0.861, 1.194] | 0.80 | 1.031 | ×1.160 [0.870, 1.547] | 1.46 | 1.359 |
| 14 d | ×1.103 [0.979, 1.242] | 1.42 | 1.229 | ×1.039 [0.853, 1.265] | 1.89 | 1.086 |
| 21 d | **×1.088 [1.018, 1.162]** | 1.43 | **1.194** | ×1.044 [0.949, 1.149] | 1.47 | 1.098 |
| 28 d | ×1.028 [0.980, 1.079] | 1.84 | 1.062 | ×0.975 [0.917, 1.036] | 1.50 | 0.945 |
| 35 d | ×0.987 [0.947, 1.029] | 2.76 | 0.972 | **×0.939 [0.897, 0.984]** | 1.76 | **0.869** |

Reading: **for cases every window from 7 to 28 days is now at or above 1**, and the **21-day fit's 95 % interval excludes 1 from below** — the first time in this outbreak's turning-point series that a case fit has been significantly supercritical since the crest. Only the 35-day window (which still reaches back into the 93.0/day block and the subsequent descent) is marginally below 1. Note also that dispersion has **fallen** (φ ≈ 0.8–1.8 on the short windows against 1.75–2.11 last week): the daily case series is behaving more like a clean Poisson process, which narrows the intervals legitimately rather than by assumption.

**For deaths the ladder is genuinely split**: 7 d ×0.806, 10 d ×1.160, 14 d ×1.039, 21 d ×1.044, 28 d ×0.975, 35 d **×0.939 with the interval entirely below 1**. No window is individually significant except the 35-day one, and that one says *decline*.

**Robust reference (`d_ref`).** Because daily fits swing between adjacent windows, the reference trend is taken at **weekly resolution** as the **median of seven views** (the 1-, 2-, 3- and 4-week backward spans and the log-linear slopes through the last 3, 4 and 5 trailing-7 block levels) — a Theil–Sen-like robust summary:

| metric | views (log-growth per week) | **median `d_ref`** | s_d (spread) |
|---|---|---|---|
| cases | +0.0570, +0.0615, +0.0155, −0.0221, +0.0615, +0.0205, −0.0187 | **+0.0205 (×1.021)** | 0.0363 |
| deaths | +0.1278, +0.0545, −0.0184, −0.0490, +0.0545, −0.0184, −0.0575 | **−0.0184 (×0.982)** | 0.0676 |

So: **cases growing 2.1 %/week (R_WL = 1.045, doubling time 33.8 weeks), deaths easing 1.8 %/week (R_WL = 0.960, halving time 37.7 weeks).** The simple ~14-day-GI proxy `exp(14r)` gives 1.042 for cases and 0.964 for deaths. Five of seven case views are positive; the death views are evenly split four-negative/three-positive with more than twice the spread (s_d 0.068 vs 0.036) — the death reference is **much** less well determined than the case reference, which is itself a reason to let the case side lead the read.

### 3.4 Cori Rt — the lagging instrument has now caught up, and crossed

| date | cases Rt [95 %] | P(R>1) | CDC MMWR class | deaths Rt [95 %] | P(R>1) | class |
|---|---|---|---|---|---|---|
| 2026-08-15 | 1.055 [0.996, 1.115] | 0.966 | Growing | 1.128 [1.044, 1.215] | 0.999 | Growing |
| 2026-08-22 | 1.054 [0.995, 1.114] | 0.964 | Growing | 1.111 [1.029, 1.195] | 0.996 | Growing |
| 2026-08-29 | 0.927 [0.873, 0.983] | 0.006 | Declining | 0.921 [0.848, 0.997] | 0.021 | Declining |
| 2026-09-05 | 0.942 [0.887, 0.999] | 0.022 | Declining | 0.856 [0.784, 0.930] | 0.000 | Declining |
| **2026-09-12** | **1.030** [0.971, 1.090] | **0.837** | **Likely growing** | **0.952** [0.875, 1.032] | **0.117** | **Likely declining** |

Last week this section argued that a 14-day sliding window on a curve with a 15.3-day GI is heavily backward-weighted, so `Rt < 1` was a *lagging* statement that would keep printing "Declining" for one to two weeks even on a flat curve. **That prediction resolved: the case Rt has risen for a third consecutive reading and crossed above 1.** The same lag logic now runs in reverse — because the window ending 09-12 still divides current incidence by a force of infection built partly from the lower 08-30…09-05 period, and because reporting delay biases the most recent Rt *downward* (Epidemics 26:128–133), **Rt = 1.030 should be read as a floor on the current transmission state, not a ceiling.** Parag et al. (2023) add that a national R understates resurgence hazard when health-zone R is heterogeneous, by 2–12 days of lead. The death Rt has also risen sharply (0.856 → 0.952) but remains below 1 and in the "Likely declining" class.

### 3.5 Change-point search and the significance of the rise

Binary segmentation on log de-spiked daily incidence, clean window 2026-08-08 → anchor (36 points), minimum segment 8, 11 and 14 days:

| metric | minseg | change-point | weekly factor pre → post | F | raw p | Bonferroni p |
|---|---|---|---|---|---|---|
| cases | 8 | **2026-08-22** | ×0.998 → **×1.112** | 5.97 | **0.0062** | 0.131 (21 splits) |
| cases | 11 | **2026-08-22** | ×0.998 → **×1.112** | 5.97 | **0.0062** | 0.094 (15 splits) |
| cases | 14 | **2026-08-22** | ×0.998 → **×1.112** | 5.97 | **0.0062** | **0.056** (9 splits) |
| deaths | 8 | 2026-09-04 | ×0.884 → ×0.956 | 3.55 | 0.0406 | 0.853 |
| deaths | 11 | 2026-08-22 | ×0.939 → ×1.047 | 3.03 | 0.0623 | 0.934 |
| deaths | 14 | 2026-08-22 | ×0.939 → ×1.047 | 3.03 | 0.0623 | 0.560 |

The case search is **stable across all three minimum segment lengths**, lands on the **same date as last week (2026-08-22)**, and has **strengthened** with a further week of data: raw p 0.0196 → **0.0062**, Bonferroni p 0.157–0.274 → **0.056–0.131**. A change-point that reproduces at the same date on an extended sample, with rising significance, is materially stronger evidence than a one-off detection. For deaths there is still no change-point worth reporting (Bonferroni p 0.56–0.93).

**Overdispersed terminal tests.** Cases 563 → 596 (×1.059), dispersion φ = 3.65 estimated from daily residuals about a local 7-day mean over the last 28 days → z = **+0.51**, p = **0.61**. Deaths 264 → 300 (×1.136), φ = 2.74 → z = **+0.92**, p = **0.36**. Extending to a fortnight for more power: cases 1,096 → 1,159 (×1.057), z = **+0.69**, p = **0.49**; deaths 586 → **564 (×0.962)**, z = **−0.39**, p = 0.70.

**This is the calibration fact of the run, and it cuts two ways.** (i) No individual terminal move is statistically significant — the case rise is a consistent, corroborated, *small* signal, which is why `reacceleration` is 0.26–0.30 and not 0.5. (ii) The **death fortnight is negative** (×0.962) even though the death week is strongly positive (×1.136): the one-week death jump is substantially a redistribution *inside* the fortnight, not a fortnight-level rise.

**Run test.** The trailing-7 case block series has **2 consecutive rising weeks** (P = 0.25 under a coin-flip null); deaths have 1 (P = 0.50). Two rising weeks is weak on its own — but it is the *conjunction* with the stable change-point, the Rt crossing, the significantly-supercritical 21-day fit, and the leave-one-out robustness that carries the read.

### 3.6 Confounders — is the case rise an artifact? Is the death rise an artifact?

| candidate artifact | direction | assessment |
|---|---|---|
| **Right-truncation / reporting delay** | would make the terminal week look **too low** | The rise is therefore **conservative**: if the last days are still filling in, the true terminal rate is *above* 85.1/day. Höhle & an der Heiden (2014); Epidemics 26:128–133. **Cannot explain an upward move.** |
| **Backlog dump** | could manufacture a rise | The classic signature is a single huge day (07-22: +369 cases). The terminal seven days are 82, 71, 86, 99, 80, 91, 87 — **smooth, no dump**. The de-spiker flagged nothing after 2026-08-01. **Leave-one-day-out**: dropping *any* single day leaves 82.83–87.50/day, **every value above the prior week's 80.43**; dropping the **two** highest still leaves 81.20/day (×1.010). Last week's uptick survived losing one day but not two; **this one survives losing two**. |
| **The two INSP-fallback rows (09-11, 09-12), one of whose tiles was garbled** | could manufacture either direction | Tested directly by recomputing on the **mirror-only** series that ends 2026-09-10 and contains neither fallback row: trailing-7 blocks 69.71 → 81.86 → **83.71**/day, ratios ×1.174, ×1.023. **The rise is present, and of similar size, without the fallback rows at all.** The garbled tile was `recovered`, which is not used in any growth estimator; cases and deaths are monotone against the mirror and imply plausible daily increments (+91, +87 and +39, +38). |
| **Day-of-week composition** | could manufacture a rise if the anchor shifted weekday | The anchor moved from a Friday-adjacent Saturday (09-05) to a Saturday (09-12), and **both** terminal blocks are full Sunday-to-Saturday weeks, so composition is balanced. Day-of-week means over the last 28 days, relative to the 28-day mean of 80.5/day: Mon 0.972, Tue 0.962, Wed 1.099, Thu 1.018, Fri 1.062, Sat 0.996, **Sun 0.891** — a ±11 % pattern that cancels within any 7-day block. **Cannot drive the read.** |
| **Confirmation-capacity release / testing scale-up** | could manufacture a rise | Isolation-occupancy 7-day means (ending 2026-09-10): **807.4 → 790.9 → 827.6** (+2.5 % over two weeks). Confirmations per occupied bed: **0.0863 → 0.1035 → 0.1012**. A pure capacity release shows yield jumping with flat occupancy; a pure surveillance expansion shows occupancy jumping with falling yield. Here **occupancy dipped then recovered while yield rose then held above 0.10** — neither signature. Liberia's lab-capacity plateau (PMC6675925) is the counter-case and does not match. Not decisive, but not supportive of an artifact either. |
| **Death backfill / outcome-recording lag** | makes the death rise look like transmission when it is recording | **This is the dominant death-side confounder and last week pre-registered the exact test.** Incremental deaths-per-case on outcome-aligned blocks: 0.551 (08-11), 0.529 (08-20), 0.547 (08-27), **0.473 (09-03)**, **0.517 (09-10)** — the 09-03 value was a *dip below* a stable ~0.53 norm, and 0.517 is a **reversion to the norm, not a new high**. outcome/case recovered 0.792 → **0.817**; the unresolved pool still grew 1,846 → **1,953** (+107/week), so the catch-up is real but incomplete. **Counterfactual:** hold deaths/case at its preceding 4-block mean (0.525) and let only the case rise act — the terminal death block would be **44.72/day**, which is **1.86/day *above* the observed 42.86**. The observed death curve is therefore still running *light* relative to the case rise. **There is no independent death-side acceleration signal; the death "jump" is the case rise plus the rebound of a one-week recording dip.** |
| **Genuine CFR improvement** | competing benign explanation | Recoveries are running 21.6 → 25.3 → **25.1**/day, so discharge throughput is real but has stopped improving. The naive cumulative CFR has ticked **up**, 48.08 % (3,175/6,604) → **48.26 %** (3,475/7,200), which is mildly against a genuine-CFR-improvement reading. Not resolvable from the repository; it is why deaths `continued_trend` is still 0.50 at +1. |
| **Revision risk** | either | `outdated_INSP_reports.csv` shows **no new supersession this week** (still 3 total). But this week's anchor came from a fallback scrape with one demonstrably garbled tile, so revision risk at the right edge is **higher than last week**, when the mirror reached the anchor. |
| **De-spike mis-specification** | either | The only de-spike event is 2026-07-22, seven and a half weeks before the anchor and outside every window used. De-spiked and raw weekly totals are **identical from 2026-08-02**. **Cannot drive the read.** |
| **National aggregation hiding geography** | hides both directions | The repository has no health-zone breakdown. PMC6807257 shows Rt varying substantially between zones in one DRC EVD epidemic; Parag et al. (2023) quantify how a national R **understates** resurgence risk under that heterogeneity; Chowell et al. (2022) show that a plateau breaking into resurgence is exactly what new sub-epidemics in fresh zones produce. **This is the strongest single argument for `reacceleration` being the largest change probability.** |
| **Suspect-channel blindness** | hides both directions | `under_investigation` (13,393) and `cumulative_suspected` (270) frozen at 2026-08-04, now 39 days stale; `suspected_deaths` at 2026-07-11, 63 days. The indicator that would most cleanly separate "more transmission" from "more testing" has been **unmeasurable for six weeks**. |

**Conclusion on artifacts.** The *case* rise cannot be produced by right-truncation (wrong sign), a backlog dump (wrong shape), the fallback rows (verified null on the mirror-only series), day-of-week composition (balanced blocks), or de-spiking (outside every window). A modest surveillance expansion cannot be fully excluded, but occupancy rose only 2.5 % while yield held above 0.10. **The case rise is most likely a real, modest increase in transmission that began around 2026-08-22.** The *death* rise, by contrast, **is largely a reporting artifact** — the pre-registered outcome-recording catch-up — superimposed on the lagged echo of the case rise; the fortnight-level death total is still falling.

### 3.7 Forward simulation and the departures from it

An AR(1) model of the weekly log-growth state with parameter uncertainty and jump risk, classified by the §2.1 gates on the **reported** (observation-noised) curve. Parameters: `g_0 ~ N(d_ref, s_d)`; reversion `μ ~ N(−0.045, 0.050)` per path (Rt ≈ 0.9 mature-response attractor, Epidemics 26:128–133); persistence `φ = 0.55`; innovation `σ = 0.09`; upward jump hazard `p_up = 0.06`/week with magnitude U(0.12, 0.40) (Wells et al. 2019); downward jump `p_dn = 0.07`/week, U(0.10, 0.30); reported-count noise CV 0.07 (0.08 for deaths). Deaths are **coupled** to cases: `g^D_k = 0.70 · g^C_{k−ℓ} + 0.30 · (own AR term)` with `ℓ` = 1, 2, 3 weeks at probability 0.35, 0.45, 0.20. 300,000 paths.

| | DRC cases | | | | DRC deaths | | | |
|---|---|---|---|---|---|---|---|---|
| horizon | CT | PL | PD | RE | CT | PL | PD | RE |
| +1 | 0.442 | 0.113 | 0.230 | 0.214 | 0.470 | 0.023 | 0.187 | 0.321 |
| +2 | 0.325 | 0.133 | 0.309 | 0.232 | 0.413 | 0.081 | 0.162 | 0.344 |
| +3 | 0.249 | 0.187 | 0.329 | 0.235 | 0.355 | 0.105 | 0.201 | 0.339 |
| +4 | 0.202 | 0.230 | 0.335 | 0.232 | 0.304 | 0.122 | 0.246 | 0.329 |

**Sensitivity sweep on `any_substantial_change`** (18 variants, 80,000 paths each):

| variant | cases +1..+4 | deaths +1..+4 |
|---|---|---|
| **base** | **0.558, 0.675, 0.751, 0.798** | **0.530, 0.587, 0.645, 0.696** |
| `d_ref` = 1-week span | 0.570, 0.694, 0.779, 0.824 | 0.597, 0.709, 0.820, 0.886 |
| `d_ref` = 2-week span / 3-block slope | 0.572, 0.698, 0.783, 0.828 | 0.530, 0.593, 0.662, 0.724 |
| `d_ref` = 4-week span (flattest) | 0.549, 0.660, 0.733, 0.774 | 0.538, 0.608, 0.660, 0.706 |
| `d_ref` = 5-block slope | 0.550, 0.661, 0.734, 0.775 | 0.546, 0.619, 0.675, 0.722 |
| `d_ref` = 21 d / 28 d Poisson GLM | 0.581…0.850 / 0.561…0.801 | 0.526…0.700 / 0.532…0.704 |
| `μ` = −0.02 / −0.08 / 0.00 | 0.552…0.781 / 0.569…0.823 / 0.549…0.774 | 0.529…0.699 / 0.525…0.692 / 0.530…0.707 |
| `σ` = 0.13 | 0.621, 0.752, 0.822, 0.852 | 0.575, 0.672, 0.732, 0.780 |
| no jumps / jumps doubled | 0.521…0.743 / 0.592…0.834 | 0.527…0.664 / 0.527…0.717 |
| obs noise 0.10 | 0.626, 0.717, 0.786, 0.824 | 0.624, 0.669, 0.711, 0.743 |
| tolerance bands +50 % / −33 % | 0.382…0.622 / 0.694…0.898 | 0.345…0.488 / 0.674…0.837 |
| `s_d` halved | 0.555…0.794 | 0.526…0.690 |
| death coupling `α` = 0.4 | 0.558…0.795 | 0.516…0.657 |

**`any_substantial_change` is again remarkably insensitive to `d_ref`** — every one of the seven alternative reference drifts lands within ±0.03 of the base at +1 and ±0.06 at +4. It is sensitive almost only to the **tolerance bands** (0.38 → 0.69 at +1), a definitional dial disclosed in §2.1. The well-determined quantity is the *aggregate* change probability, not the fine split.

**Two structural variants** (`scripts/turning_point_confounders_2026-09-15.py`), run because the base parameters now conflict with the data:

*(a) The `μ = −0.045` attractor has been contradicted by three consecutive weeks.* It is a prior from mature DRC EVD responses, and it drives a large part of the base simulation's `peak_decline` mass. Weakening and widening it, and raising `p_up` in line with the change-point evidence and health-zone heterogeneity:

| variant (cases) | +1 CT/PL/PD/RE | +4 CT/PL/PD/RE |
|---|---|---|
| base (`μ`=−0.045, `p_up`=0.06) | 0.438 / 0.113 / 0.231 / 0.218 | 0.203 / 0.229 / 0.337 / 0.231 |
| `μ`=−0.030, s=0.065 | 0.439 / 0.109 / 0.220 / 0.232 | 0.206 / 0.218 / 0.309 / 0.267 |
| **`μ`=−0.030, s=0.065, `p_up`=0.08** | **0.434 / 0.107 / 0.215 / 0.244** | **0.200 / 0.213 / 0.290 / 0.296** |
| `μ`=−0.015, s=0.070, `p_up`=0.08 | 0.434 / 0.104 / 0.204 / 0.258 | 0.202 / 0.206 / 0.262 / 0.330 |

*(b) An explicit reverting outcome-recording catch-up for deaths.* A total log-level correction `C ~ U(0, 0.12)` with probability 0.55, delivered as 0.50C / 0.30C / 0.15C / 0.05C of extra *reported growth* in weeks +1..+4 — a growth boost that decays to nothing while a bounded level shift remains. Result (deaths, +1 → +4 `reacceleration`): 0.321, 0.344, 0.339, 0.329 → **0.366, 0.386, 0.381, 0.364**. Instructively, modelling the catch-up **raises** reported-death `reacceleration` rather than moving it into `plateau`, because a sustained recording improvement is a genuine upward change *in the reported curve*. That is a real effect and it is why the filed death numbers are not pushed all the way down — but it is also precisely the kind of "turn that is a reporting artifact" the task asks to be flagged, so it is not allowed to drive the filing.

The **combined evidence-weighted variant** (`μ`=−0.030, s=0.065, `p_up`=0.08, catch-up on; 400,000 paths) gives cases CT 0.434 / 0.321 / 0.243 / 0.199, PL 0.107 / 0.126 / 0.177 / 0.215, PD 0.217 / 0.278 / 0.289 / 0.290, RE 0.242 / 0.275 / 0.290 / 0.296; deaths CT 0.452 / 0.387 / 0.325 / 0.274, PL 0.020 / 0.082 / 0.105 / 0.118, PD 0.155 / 0.129 / 0.162 / 0.201, RE 0.372 / 0.401 / 0.408 / 0.408.

**Judgement adjustments applied** (the filed numbers differ from every table above):

1. **`continued_trend` raised at +1 for both metrics** (cases 0.434 → **0.46**; deaths 0.452 → **0.50**). `+1` is **8 days from the anchor — roughly half of one 15.3-day generation interval**. Under Parag & Donnelly (2022) almost no genuinely new transmission information can land in that time, and the near-term default is that the currently reported regime is what gets reported. Part of the simulation's +1 change mass is also double-counted noise: `s_d` is estimated from observed week-to-week scatter and observation noise is then added on top.
2. **Cases `peak_decline` shaded down** (0.217/0.278/0.289/0.290 → **0.17/0.21/0.24/0.25**). A "clear peak followed by sustained decline" must now reverse a curve that is *rising*, with Rt = 1.030 ("Likely growing"), a significantly supercritical 21-day fit, and a strengthening change-point. The simulation's remaining `peak_decline` mass is carried disproportionately by the `μ` attractor, which the last three weeks contradict; even the `μ` = −0.015 variant gives 0.204 → 0.262, and the filing sits just below that. Castro et al. (2020) caps the other direction too: the post-turn trajectory is intrinsically unpredictable, so `peak_decline` is not driven near zero.
3. **Cases `reacceleration` raised above the combined variant at the middle horizons** (0.242/0.275/0.290/0.296 → **0.26/0.29/0.30/0.29**). Four independent instruments now point up (two rising weeks robust to dropping two days; Rt crossing; 21-day CI entirely above 1; change-point raw p = 0.0062, stable across three minimum segment lengths), and Chowell et al. (2022) supply the mechanism by which a plateau becomes a resurgence. **At +4 it is shaded back down by 0.01** because a transient upward wobble has four weeks to revert and, by the classification rule, a path that rises then falls back **nets to `plateau`**. This is the run's only non-monotonicity.
4. **Cases `plateau` raised** (0.107/0.126/0.177/0.215 → **0.11/0.17/0.21/0.26**). With `d_ref` positive, "the rise levels off" is a genuine change again, and this curve has levelled off twice already (78.0/day in early August, 75.3/day in late August). It takes the residual.
5. **Deaths `reacceleration` cut hard** (0.372/0.401/0.408/0.408 → **0.21/0.26/0.28/0.28**). The death-side "acceleration" is not an independent signal: the fortnight total is *down* ×0.962, the 35-day fit is ×0.939 with its interval entirely below 1, Rt is 0.952 ("Likely declining"), and the counterfactual in §3.6 shows the observed death block is **below** what the case rise alone implies at the historical deaths/case ratio. The catch-up variant's upward push is bounded (the pool can also clear through recoveries, running 25.1/day) and is explicitly a reporting artifact. Deaths `reacceleration` is held **below** cases `reacceleration` at every horizon.
6. **Deaths `plateau` raised** (0.020/0.082/0.105/0.118 → **0.11/0.16/0.19/0.22**). The simulation's +1 value of 0.020 is a gate-geometry artifact: at k = 1 the tolerances are wide enough that almost every departure also clears `THETA_UP`/`THETA_DN`. Substantively, deaths have just stopped a −8.7 %/week decline and are suspended between an upward case signal and a downward long-window fit — "net near-zero change relative to now" is the natural description of that state, and a one-off backlog correction that reverts nets here by rule.
7. **Deaths `any_substantial_change` capped below the case value at every horizon** (0.50 ≤ 0.54; 0.63 ≤ 0.67; 0.70 ≤ 0.75; 0.75 ≤ 0.80), as the task's lag rule requires and as the 1–3 week case→death lag independently justifies.
8. Rounding to 2 dp then forced to satisfy both coherence identities exactly.

### 3.8 Balance of forces, DRC

**Arguing the rise continues or steepens (`reacceleration`, 0.26–0.30 cases):**
- **Two consecutive rising weekly blocks**, 75.29 → 80.43 → **85.14**/day, robust to dropping the two highest days (81.20/day, still above the prior week) and present on the fallback-free mirror series (81.86 → 83.71).
- **Cori Rt crossed above 1**: 0.927 → 0.942 → **1.030**, P(R>1) = 0.837, CDC class **"Likely growing"** — and reporting delay biases the newest Rt *downward*, so this is a floor.
- **21-day Poisson-GLM fit ×1.088 with 95 % CI [1.018, 1.162] entirely above 1** (R_WL = 1.194); 7-, 14- and 28-day fits also ≥ 1.
- **Change-point at 2026-08-22 reproduced at the same date with rising significance** (raw p 0.0196 → 0.0062; Bonferroni 0.056–0.131), stable across minimum segments 8, 11 and 14 days — and we are now 21 days past it, beyond Johnson & Pedersen's 17-day median detection delay.
- Dispersion has fallen (φ 2.0–2.1 → 0.8–1.4 on short windows): the signal is cleaner, not just larger.
- Unresolved confirmed caseload at **1,953**, growing ~+107/week — a large, un-cleared live pool.
- Chowell et al. (2022): plateaus break into resurgence when new sub-epidemics are triggered in fresh zones; Parag et al. (2023): a national R understates resurgence hazard under health-zone heterogeneity; Wells et al. (2019): conflict has reversed a declining DRC EVD trajectory before; no licensed BDBV vaccine (CEPI) means no ring-vaccination brake.
- Wang & Zhong (2015): an EVD curve past its inflection point can and did reverse into a second wave.

**Arguing the rise stalls or reverses (`peak_decline` 0.17–0.25, `plateau` 0.11–0.26):**
- **No terminal move is statistically significant**: cases 563 → 596, z = +0.51, p = 0.61; over a fortnight z = +0.69, p = 0.49. Two rising weeks alone is P = 0.25 under a coin-flip null.
- The 35-day case fit is still **×0.987**, and the peak-block-to-anchor span is **×0.978/week** — the curve has not regained its 93.0/day August high.
- **Deaths are not confirming**: fortnight total ×0.962, 35-day fit ×0.939 with the interval entirely below 1, Rt 0.952 "Likely declining".
- This curve has stalled a rise twice before (78.0/day at the start of August, 75.3/day at the end) — Weitz et al. (2020) and Frieden et al. (2016) both predict long, oscillating shoulders rather than clean monotone phases.
- The mature-response attractor (Rt ≈ 0.9, Epidemics 26:128–133) is weakened here but not abandoned; response intensification at 7,200 cumulative cases is real.
- Castro et al. (2020): turning points cannot be precisely forecast in either direction; the honest posterior stays wide.

**Arguing nothing much changes (`continued_trend`, 0.46 → 0.20 cases):**
- The `continued_trend` band spans weekly **×0.933 to ×1.117**, which comfortably contains the observed 1-week (×1.059), 2-week (×1.063/wk) and 5-week (×1.018/wk) growth. Continuing to do exactly what it is doing is the single easiest outcome to hit.
- Only 8–29 days of lead time, and the metric is the **reported** curve, which is sticky.
- Parag & Donnelly (2022): resurgence confirmation needs a delay of order one generation interval; at +1 (8 days) almost no new information can arrive.

**Why `plateau` differs between metrics.** Cases: 0.11 → 0.26, rising with horizon because a wobble has more time to revert and net to zero, and because "the rise levels off" is a genuine change now that `d_ref` > 0. Deaths: 0.11 → 0.22, lower than the case value at every horizon despite the death series being the more ambiguous one — because `d_ref` for deaths is already ≈ flat (−1.8 %/week), so "levelled off relative to now" is partly absorbed into the reference, exactly as it was for cases last week.

---

## 4. Uganda — evidence and arithmetic

### 4.1 State at anchor (2026-07-28) — unchanged for a seventh consecutive run

- **20** cumulative confirmed cases (**15 imported / 5 local**), **2** deaths, **18** recoveries, **0** current admissions.
- **0** active contacts under follow-up; **821 of 831** listed contacts completed 21-day follow-up.
- 3,525 persons tested, 5,465 travellers screened, 2,105 inbound / 1,714 outbound travellers recorded, 594 alerts verified of 604 total.
- Last new confirmed case **2026-06-21**. **37 days of observed zero incidence to the anchor; 86 days from the last case to `forecast_date`;** 91, 98, 105 and 112 days at the four horizons.
- Dashboard staleness: **"Updated 49 days ago"** — the series has not advanced in seven weeks. This is a **blind gap**, not evidence of zero.

### 4.2 Importation / flare hazard arithmetic

Two independent routes to the same order of magnitude:

1. **Jeffreys posterior on observed zeros.** 0 new confirmed cases over 86 days = **12.29 exposure weeks** → rate **0.5/12.29 = 0.0407/week** (down from 0.0443 last week).
2. **Attenuation of the observed importation flow.** Uganda accumulated 15 imported cases over the ~5.4 weeks from 2026-05-15 to 2026-06-21 (≈ 2.8/week), then **zero** over the following 12.3 weeks with 5,465 travellers screened — a ≈ 70-fold attenuation (2.8/week vs 0.041/week), implying ≈ **0.04–0.06/week** now.

Applied with a **visibility factor of 0.75** (a genuine new EVD case in Uganda is a major event and would very likely surface, but this series is 49 days stale, so appearance *in the repository* by the horizon is not certain), and with one week of pre-horizon lead-in so that "sustained transmission visible at the horizon" requires the introduction to have already occurred:

| horizon | date | days from anchor | days since last case | P(introduction by horizon) | model `reacceleration` | model `plateau` | model `peak_decline` |
|---|---|---|---|---|---|---|---|
| +1 | 2026-09-20 | 54 | 91 | 0.067 | 0.031 | 0.015 | 0.010 |
| +2 | 2026-09-27 | 61 | 98 | 0.105 | 0.049 | 0.024 | 0.013 |
| +3 | 2026-10-04 | 68 | 105 | 0.140 | 0.065 | 0.032 | 0.016 |
| +4 | 2026-10-11 | 75 | 112 | 0.175 | 0.081 | 0.039 | 0.019 |

The split of an introduction into `reacceleration` (0.62) versus `plateau` (0.30) is anchored on Uganda's realised **5-local : 15-imported** ratio and on 821/831 contacts having completed follow-up with 0 active contacts: a fresh introduction into a system with functioning contact tracing more often produces a short off-zero bump than renewed sustained transmission. `peak_decline` is near-vacuous for a chain already at zero — it is held at a small floor (0.010 → 0.019) for the case where a revision reveals a bump that then resolves, or a reclassification of the existing chain.

**Why the filed hazard is slightly *higher* than last week despite seven more days of quiescence.** Two offsetting movements, and this week they no longer cancel. The endogenous flare hazard fell (86 days versus 79, λ 0.0443 → 0.0407), but **DRC's epidemic has stopped being flat and started growing again** — ~85 confirmed cases/day and rising ×1.06/week, with 837 suspects in isolation and 1,953 unresolved confirmed cases. Cross-border importation pressure is therefore **increasing** rather than flat, which is why the filed values sit modestly above the raw hazard model at +3 and +4 (0.13 and 0.16 against 0.113 and 0.139). The AJE framework remains the binding constraint: at 91–112 days since the last case, Uganda is **past 42 days and past the recommended 63-day preliminary threshold but far short of the 132 days** required for >95 % end-of-outbreak confidence, and documented flare-ups have occurred **51, 68, 78 and 80 days after formal declarations** — which, since a declaration follows the last case by at least 42 days, corresponds to roughly 93–122 days post-last-case, a window that now **substantially overlaps** the 91–112 days the four horizons occupy. Survivor-mediated re-emergence (Frontiers in Virology 2023) keeps the floor strictly above zero.

### 4.3 Balance of forces, Uganda

**Filed:** cases `continued_trend` **0.93, 0.90, 0.87, 0.84**; `reacceleration` 0.04, 0.06, 0.08, 0.10; `plateau` 0.02, 0.03, 0.03, 0.04; `peak_decline` 0.01, 0.01, 0.02, 0.02. Deaths `continued_trend` **0.97, 0.96, 0.95, 0.93**; `any` 0.03, 0.04, 0.05, 0.07.

- **Up:** DRC's incidence is now *rising*, loading the corridor harder than at any point since July; the dashboard's 49-day silence could be hiding an event; 112 days at +4 is still short of 132; the four documented flare-up intervals fall squarely inside this window; no BDBV vaccine for ring control.
- **Down:** 86 days of zero; 0 active contacts and 0 admissions; 821/831 contacts closed out; 18 of 20 cases resolved to recovery; the empirical importation rate has attenuated ~70-fold; and — decisively for a forecast about the *reported* series — a frozen dashboard mechanically favours "no change".
- Filed values are rounded slightly **above** the raw hazard model at +1 (0.07 versus 0.056) so that `peak_decline` retains a non-zero floor rather than rounding to 0.00, per the calibration instruction.

**Uganda deaths.** A new death requires a new case first, then onset-to-outcome ≈ 7.5 days plus notification. `any_substantial_change` for deaths is the case value times P(a death is recorded by the horizon) = 0.25, 0.35, 0.42, 0.46 → 0.018, 0.035, 0.055, 0.074, filed as **0.03, 0.04, 0.05, 0.07** (the +1 value floored at 0.03 so all three components stay strictly positive). This is ≤ the case value at every horizon by a wide margin.

---

## 5. Could the *turn* itself be the artifact?

Taken seriously, item by item:

| challenge | verdict |
|---|---|
| Is the rise carried by the two INSP-fallback rows, one of which had a garbled tile? | **No.** Recomputed on the mirror-only series ending 2026-09-10, which contains neither row: 69.71 → 81.86 → **83.71**/day, ×1.174 then ×1.023. The rise is present and of similar magnitude. The garbled tile was `recovered`, used in no growth estimator. |
| Is it one or two bad days? | **No.** Leave-one-day-out leaves 82.83–87.50/day, **every value above the prior week's 80.43**; dropping the two highest days leaves 81.20/day (×1.010). Last week's uptick failed this test at two days; this one passes it. |
| Is it a day-of-week composition artifact from a Saturday anchor? | **No.** Both terminal blocks are complete Sunday-to-Saturday weeks, so the ±11 % day-of-week pattern (Sun 0.891 … Wed 1.099) cancels exactly. |
| Is it statistically significant? | **No, and that is stated plainly.** Cases 563 → 596: z = +0.51, p = 0.61; fortnight z = +0.69, p = 0.49. The change-point is the strongest single statistic (raw p = 0.0062; Bonferroni 0.056–0.131) and it is still short of conventional significance after correction. The case for the turn rests on **the conjunction of four instruments**, none decisive alone. |
| Is the week ending 08-15 (93.0/day) the artifact instead, making the whole "peak-and-decline" episode spurious? | **Possibly, and it now matters less.** That block rests on 4,294 (08-08, a `parser_preferred` override). If 08-08 were understated the 93.0 is inflated — which would make the whole June–September curve a long rising shoulder with one spurious bump, and would *strengthen*, not weaken, this week's upward read. |
| Could deaths be the truth and cases the artifact — i.e. is ascertainment expanding while transmission declines? | **This is the live counter-hypothesis, and it is weaker than last week.** Against it: the counterfactual in §3.6 shows the observed death block is **1.86/day below** what the case rise alone implies at the historical deaths/case ratio, so deaths are not contradicting cases — they are lagging and under-recorded. Also, isolation occupancy rose only 2.5 % while yield per bed held above 0.10, which is not the signature of an ascertainment expansion. For it: the 35-day death fit is ×0.939 with its interval entirely below 1, and the suspect channels that would settle the question have been frozen for 39 days. |
| Is the *death* rise real? | **Largely not.** Flagged explicitly: 264 → 300 (×1.136) on the week, but 586 → 564 (×0.962) on the fortnight; incremental deaths/case 0.473 → 0.517 is a reversion to a stable ~0.53 norm, not a new high; outcome/case recovered 0.792 → 0.817 with the unresolved pool still growing. **This is a reporting-artifact turn, and the filing treats it as one** (deaths `reacceleration` cut from a simulated 0.37–0.41 to 0.21–0.28). |

**Conclusion.** The case turn rests on a gap-free 38-day daily series, agreement between the 7-, 14-, 21- and 28-day fits, a change-point reproduced at the same date with rising significance, an Rt crossing, and robustness to removing the two fallback rows, any one day, or the two highest days. It is **not statistically significant on its own**, and the honest summary is a **reference that has moved up to mild growth, with `reacceleration` the largest single change probability at +3/+4** — not a declaration that the epidemic is in renewed exponential growth. The death turn is a different thing entirely and is flagged as principally a recording correction.

---

## 6. Material revisions versus the 2026-09-08 prior

| | prior run (anchor 2026-09-05) | this run (anchor 2026-09-12) |
|---|---|---|
| data quality | zero repairs; mirror reached the anchor | zero repairs, but the **anchor and the row before it are INSP fallback scrapes**; one garbled `recovered` tile at the anchor; mirror ends two days short |
| DRC cases reference | ×0.995/week (flat shoulder) | **×1.021/week (mild growth)** |
| DRC deaths reference | ×0.913/week | **×0.982/week (decline essentially stalled)** |
| case Rt | 0.927 → 0.942, still "Declining" | **1.030, P(R>1) = 0.837, "Likely growing"** — crossed above 1 |
| 21-day case fit | ×1.010 [0.930, 1.097] | **×1.088 [1.018, 1.162]** — interval entirely above 1 |
| change-point | 2026-08-22, ×1.178/wk, raw p = 0.0196, Bonf 0.157–0.274 | **2026-08-22 reproduced**, ×1.112/wk, raw p = **0.0062**, Bonf **0.056–0.131**, stable across minseg 8/11/14 |
| robustness of the uptick | survived dropping one day, not two | **survives dropping two**, and survives removing both fallback rows |
| DRC cases `continued_trend` | 0.47, 0.35, 0.28, 0.24 | **0.46, 0.33, 0.25, 0.20** |
| DRC cases `plateau` | 0.06, 0.09, 0.14, 0.19 | **0.11, 0.17, 0.21, 0.26** (a plateau is a genuine change again) |
| DRC cases `peak_decline` | 0.24, 0.30, 0.32, 0.32 | **0.17, 0.21, 0.24, 0.25** (down ~25 %) |
| DRC cases `reacceleration` | 0.23, 0.26, 0.26, 0.25 | **0.26, 0.29, 0.30, 0.29** — now the **largest single change probability** at +2/+3/+4 |
| DRC deaths `plateau` | 0.11, 0.22, 0.29, 0.32 (largest single change) | **0.11, 0.16, 0.19, 0.22** |
| DRC deaths `reacceleration` | 0.19, 0.21, 0.21, 0.21 | **0.21, 0.26, 0.28, 0.28** |
| DRC `any_substantial_change` (cases / deaths) | 0.53–0.76 / 0.50–0.72 | **0.54–0.80 / 0.50–0.75** |
| Uganda | ANY 0.07 → 0.15 | **ANY 0.07 → 0.16**; endogenous hazard down (86 vs 79 days of zero) but DRC importation pressure now *rising* |

The substantive revisions: (i) the reference for cases crosses from flat into **mild growth**, which re-inverts the meaning of `plateau` and `peak_decline`; (ii) `reacceleration` overtakes `peak_decline` at every horizon for the first time in this forecast series; (iii) `peak_decline` is cut by about a quarter because it must now reverse a rising curve; (iv) the death side is **explicitly de-weighted as a transmission signal** and re-read as a recording correction, which cuts deaths `reacceleration` far below what the coupled simulation produces.

---

## 7. Leading indicators to watch (pre-registered)

1. **The next Sunday block (week ending 2026-09-20).** ≥ 91/day (≥ 637/week) makes **three** consecutive rising weeks and would push `reacceleration` above 0.35; ≤ 78/day (≤ 546/week) breaks the run and would restore `plateau` as the modal change.
2. **Whether the GitHub mirror catches up to 09-11/09-12 and confirms 7,113 / 7,200 and 3,437 / 3,475.** A downward revision of either fallback row would weaken the terminal block; the mirror-only series (83.71/day) is the fallback-free benchmark to check it against.
3. **Case Rt.** A second consecutive reading above 1 (P(R>1) > 0.90, CDC class *Growing*) is the slow confirmatory signal; a fall back below 0.96 would reclassify the turn as a wobble.
4. **The 21-day Poisson-GLM interval.** It is the one fit that currently excludes 1. If it stays entirely above 1 next week, the change-point promotes from "suggestive" to "established" under Johnson & Pedersen's 28-day / 0.5 %-false-detection threshold, which 2026-08-22 reaches on **2026-09-19**.
5. **Isolation occupancy and yield per bed** (827.6 and 0.1012 at 2026-09-10). Occupancy above ~870 *with* yield above ~0.10 confirms genuine pressure; occupancy up with yield below ~0.09 reclassifies the rise as surveillance expansion.
6. **Incremental deaths-per-case (0.517) and the unresolved pool (1,953).** A move to ≥ 0.55 with the pool shrinking means the backfill is completing and the reported death rise is artifactual; deaths/case holding ~0.50 while the pool keeps growing +100/week means deaths remain systematically under-recorded at the right edge and the reported death curve should continue to be discounted; deaths/case rising *with* a shrinking pool **and** a rising case curve would be the first genuine death-side acceleration.
7. **Reactivation of the suspect channels** (`under_investigation`, frozen at 13,393 since 2026-08-04, now 39 days stale). Still the single most valuable missing indicator for separating transmission from testing.
8. **Uganda:** any non-zero row after 2026-06-21, or any advance of `dashboard_as_of_date` past 2026-07-28. Either would immediately move Uganda's probabilities; a formal end-of-outbreak declaration would remove Uganda from scope entirely. Note that at +4 Uganda reaches **112 days** since its last case — inside the 93–122-day band in which the four documented post-declaration flare-ups occurred.

---

## 8. Key uncertainties

1. **The turn is corroborated but not significant.** Four instruments agree (two rising weeks, Rt crossing, 21-day CI above 1, a strengthening change-point) yet no single terminal test reaches p < 0.05 after correction. Castro et al. (2020) is the formal statement that this will not resolve cleanly: turning points are intrinsically unpredictable, and a narrow window of dependable forecasting is all that exists.
2. **The anchor is a fallback scrape with a demonstrably garbled tile.** The `recovered` value parsed as "7". The case and death tiles are internally plausible and the rise survives their removal, but right-edge revision risk is higher this week than last.
3. **Cases and deaths still disagree**, and the repository still cannot fully arbitrate. The counterfactual and the fortnight test both say the death series is lagging and under-recorded rather than contradicting the case rise — but genuine CFR improvement produces a partly overlapping signature, and recoveries are running 25.1/day.
4. **Health-zone heterogeneity is invisible.** The national aggregate is the only view available. Chowell et al. (2022) make a plateau-to-resurgence transition a *within-model* consequence of new sub-epidemics in fresh zones; Parag et al. (2023) imply the national R then understates the hazard. No repository data can resolve this, and it is the main reason `reacceleration` is set above the base simulation.
5. **Confirmation capacity is unmeasurable.** The suspect channels have been frozen for 39 days. The occupancy/yield diagnostics argue against a testing artifact but are indirect.
6. **The `μ` attractor is now a contested parameter.** The base simulation reverts every path to Rt ≈ 0.9; three consecutive weeks contradict it. This run weakens and widens it and documents the effect (§3.7a), but the choice moves `peak_decline` at +4 between 0.26 and 0.34 in the variants — the largest single lever on the split after the tolerance bands.
7. **The `plateau`/`continued_trend` boundary is a threshold convention.** The `continued_trend` band spans weekly ×0.933 to ×1.117 and so contains both "flat" and "mild growth". §2.1 and §2.2 state the convention numerically so a reader can re-cut it; `any_substantial_change` and `continued_trend + plateau` are the well-determined quantities.
8. **Uganda's series is 49 days stale.** All Uganda probabilities are statements about a series that may simply not update. A single dashboard refresh could move them sharply in either direction.
9. **No BDBV vaccine.** There is no intervention lever capable of truncating a newly-growing chain quickly, which is why `p_up` was raised to 0.08/week and why `peak_decline` is capped around 0.25.

---

## 9. Self-check (run by `scripts/write_turning_point_forecast_2026-09-15.py`, OVERALL: PASS)

- header exactly `forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,horizon_date,probability`, and **identical to the header of `forecasts/turning_points/2026-09-08_full.csv`** — **PASS**
- 80 data rows = 2 countries × 2 metrics × 5 events × 4 horizons; **40 rows per country** (DRC 40, Uganda 40) — **PASS**
- `(country, metric, event, horizon)` row order **identical to the 2026-09-08 file**, checked row by row — **PASS**
- `continued_trend + any_substantial_change = 1` at all 16 (country, metric, horizon) cells (±0.01) — **PASS**
- `any_substantial_change = plateau + peak_decline + reacceleration` at all 16 cells (±0.01) — **PASS**
- all 80 probabilities in [0, 1]; **none equal to 0.00 or 1.00** (minimum 0.01, maximum 0.97) — **PASS**
- death `any_substantial_change` ≤ case `any_substantial_change` at every horizon: DRC 0.50 ≤ 0.54, 0.63 ≤ 0.67, 0.70 ≤ 0.75, 0.75 ≤ 0.80; Uganda 0.03 ≤ 0.07, 0.04 ≤ 0.10, 0.05 ≤ 0.13, 0.07 ≤ 0.16 — **PASS**
- horizon dates are the four consecutive Sundays on/after `forecast_date` (2026-09-20, 09-27, 10-04, 10-11), and +1 is the *first* such Sunday; `days_from_anchor` = 8/15/22/29 for DRC (anchor 2026-09-12, both metrics) and 54/61/68/75 for Uganda (anchor 2026-07-28) — **PASS**
- no monotonicity imposed across horizons — **1 of the 20 event series is non-monotone**: DRC cases `reacceleration` (0.26 → 0.29 → 0.30 → **0.29**); each value is an endpoint comparison against the anchor trajectory, and §3.7 item 3 gives the mechanism (a transient upward wobble has four weeks in which to revert, and by rule nets to `plateau`) — **PASS**
- every outbreak figure traces to `data/processed/DRC_numerical_data_daily.csv`, `data/processed/DRC_numerical_data_daily_metadata.json`, `data/processed/uganda/numerical_data_uganda_cases.csv`, `data/processed/uganda/numerical_data_uganda_numerical_values.csv`, `data/processed/uganda/numerical_data_uganda_metadata.json` or `data/processed/outdated_INSP_reports.csv`; **no current-outbreak figure comes from the web**, including from the web searches run this session, which surfaced such figures and whose numbers are deliberately unused; every method and parameter imported from the literature is cited with a URL in §1 — **PASS**
- this is a **regime classification** — P(the shape of the curve changes) — not a forecast of counts, spillover or under-ascertainment; the case turn is flagged in §3.5–§3.6 and §5 as corroborated across four instruments but **not individually statistically significant**, and the death turn is flagged as **principally a reporting artifact** (the pre-registered outcome-recording catch-up), with the filed death probabilities adjusted downward accordingly — **PASS**
