# Turning-point / regime-change forecast — 2026 Bundibugyo EVD outbreak

**forecast_date:** 2026-08-11 (Tuesday)
**Output:** `forecasts/turning_points/2026-08-11_full.csv` (80 rows = 2 countries × 2 metrics × 5 events × 4 horizons)
**Prior:** `reasoning/2026-08-04_turning-point-forecast-full.md` + `forecasts/turning_points/2026-08-04_full.csv` — used as a prior and materially revised (§7), not copied.
**Scripts:**
- `scripts/turning_point_analysis_2026-08-11.py` — de-spiking, weekly aggregation, trailing-window growth rates, log-linear trend fits, Wallinga–Lipsitch R, Cori Rt, GGM deceleration parameter, change-point search, gap-report behaviour, confounder slopes, right-truncation sensitivity, Uganda importation hazard
- `scripts/turning_point_confounders_2026-08-11.py` — GGM profile likelihood, change-point F-tests with p-values, Monte-Carlo on the current rate ratio under revision uncertainty, calibrated forward regime simulation
- `scripts/write_turning_point_forecast_2026-08-11.py` — CSV emission + all coherence self-checks (OVERALL: PASS)

This forecast estimates **P(the shape of the curve changes)** — a regime classification. It is **not** a forecast of case or death counts, of spillover, or of under-ascertainment.

---

## 1. Sources

### Outbreak figures — repository only (no current-outbreak figures taken from the web)

| Item | File | Provenance |
|---|---|---|
| DRC daily cumulative confirmed cases / deaths / recovered / suspected / isolation / under-investigation | `data/processed/DRC_numerical_data_daily.csv` — 2026-05-14 → **2026-08-08**, 76 usable report days | INSP RDC national sitreps, mirrored via `INRB-UMIE/BDBV2026-Data`; see `data/processed/DRC_numerical_data_daily_metadata.json` (`latest_date 2026-08-08`, `latest_value 4209` cases / `1916` deaths / `828` recovered / `595` in isolation) |
| Uganda daily confirmed-case series | `data/processed/uganda/numerical_data_uganda_cases.csv` — 66 rows, 2026-05-15 → **2026-07-28** | Uganda MoH dashboard |
| Uganda snapshot (deaths, contacts, admissions, imported/local split, testing, screening) | `data/processed/uganda/numerical_data_uganda_numerical_values.csv` — rows dated 2026-07-21 and 2026-07-28 | Uganda MoH dashboard; `numerical_data_uganda_metadata.json` gives `dashboard_as_of_date = 2026-07-28`, `dashboard_updated_relative = "Updated 10 days ago"` |
| Documented INSP sitrep supersessions (revision-risk evidence) | `data/processed/outdated_INSP_reports.csv` — 3 superseded reports (N°18 of 2026-06-01, N°49 of 2026-07-02, the 2026-05-19 report) | — |

Both series are national-authority sources (INSP RDC; Uganda MoH), so no WHO-vs-aggregator reconciliation was required. The two countries keep **separate anchors and separate reporting cadences** — the INSP daily sitrep and the MoH dashboard are never mixed onto a common date.

### Data-quality exclusions made this run

- **`2026-08-06` row dropped as an extraction artifact.** Its values are `cases 5, deaths 53, recovered 3, suspected 4, isolation 2` — non-monotone against a cumulative series standing at 3,973/1,801 two days earlier. The metadata's `insp_gap_fallbacks` entry shows these were scraped from sitrep N°84 (`https://insp.cd/sitrep-n084-mvebdb-06-08-2026/`), whose **filename convention changed** (`SITREP_MVEBDB_084_060826.pdf` vs the earlier `SitRep_MVE_RDC_N_083_…`), i.e. the report was re-formatted and the scraper picked up the wrong table. Excluding it leaves the cumulative series strictly monotone (verified in code: "non-monotone cumulative pairs: none").
- **`2026-08-05` carries only `national_suspected_cases_under_investigation` = 14,673**; used for the backlog indicator only.
- **`2026-08-07` is absent entirely** — the metadata records `insp_fallback.needed = true` for sitrep N°85 with `values: {}`, i.e. the extraction failed.

Consequence: the anchor block (2026-08-03 → 2026-08-08) is **the weakest-instrumented six days of the outbreak** — 3 of 6 days rest on the single 2026-08-08 cumulative. This is weighted heavily in §3.5 and §7.

### Methods / parameters — from the literature, with citations (accessed 2026-08-11)

| Parameter / method | Value used | Source |
|---|---|---|
| EVD serial ≈ generation interval, gamma | mean 15.3 d, SD 9.3 d → shape a = 2.707, rate b = 0.1769 /d | WHO Ebola Response Team, *Ebola Virus Disease in West Africa — The First 9 Months*, NEJM 2014. https://www.nejm.org/doi/full/10.1056/NEJMoa1411100 |
| R from growth rate r, gamma GI: `R = (1 + r/b)^a` | applied to every r below; a ~14-day-GI variant is reported alongside as the task's Rt proxy (the two differ by <3%) | Wallinga & Lipsitch, Proc R Soc B 274:599–604 (2007). https://royalsocietypublishing.org/doi/10.1098/rspb.2006.3754 |
| Instantaneous Rt, renewal equation, Gamma(1,5) prior, 14-day sliding window | reported as "Cori Rt" | Cori et al., AJE 2013 (EpiEstim). https://mrc-ide.github.io/EpiEstim/articles/full_EpiEstim_vignette.html |
| **Generalized-growth model** `C'(t) = r·C(t)^p`; deceleration parameter **p** (p=1 exponential, 0<p<1 sub-exponential, **p≈0 constant/linear incidence**); district-level EVD in West Africa had mean p = 0.59 (range 0.14–0.97) | Poisson-MLE profile over p on the last 21 de-spiked days | Viboud, Simonsen & Chowell, *A generalized-growth model…*, Epidemics 2016. https://www.sciencedirect.com/science/article/pii/S1755436516000037 ; https://pubmed.ncbi.nlm.nih.gov/27266847/ ; https://arxiv.org/abs/1512.01389 |
| Change-point detection on surveillance trends (segmented regression as an alternative to GAM second derivatives) | single-split binary segmentation on log de-spiked daily incidence, min segment 8 d, RSS criterion + F-test p-value | Eales et al., *Detecting changes in population trends in infection surveillance…*, https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7616874/ |
| Reporting delay biases the most recent Rt/incidence downward; delays in DRC EVD were long and shrank over the response (mean 17.4 → 3.3 weeks, −81%); mature-phase Rt fluctuated around 0.9 | motivates the explicit right-truncation sweep and the revision uplift in the Monte-Carlo | *Assessing reporting delays and the effective reproduction number: the Ebola epidemic in DRC, May 2018–January 2019*, Epidemics 26:128–133 (2019). https://www.sciencedirect.com/science/article/pii/S175543651830166X (data: https://data.mendeley.com/datasets/smg7gw2xhz/1) |
| Nowcasting / occurred-but-not-yet-reported correction before reading a recent downturn | applied as a sensitivity sweep (§3.5), not as a model | Höhle & an der Heiden, Biometrics 2014. https://pubmed.ncbi.nlm.nih.gov/24930473/ |
| EVD Rt can fall fast once the response matures; Rt < 1 reached ~28 d after index onset in the 2014 DRC outbreak | qualitative prior behind the simulation's drift term | https://pmc.ncbi.nlm.nih.gov/articles/PMC4655090/ |
| Rt varies substantially **between health zones** within a single DRC EVD epidemic | basis for the "national aggregation hides geography" caveat and for keeping `reacceleration` well above zero | *Spatial variability in the reproduction number of EVD, DRC, Jan–Sep 2019*. https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6807257/ ; https://pubmed.ncbi.nlm.nih.gov/31640841/ |
| Onset-to-outcome in EVD is short (7.5 d on average, Yambuku DRC 1976); case→death notification lags of ~2–3 d in West Africa | supports the observed near-simultaneous case/death turn here | Under-reporting and case fatality estimates for emerging epidemics. https://pmc.ncbi.nlm.nih.gov/articles/PMC4707560/ |
| WHO end-of-outbreak rule: 42 d (2 × 21-d maximum incubation) after the last case | applied to Uganda | https://academic.oup.com/aje/article/190/4/642/5922782 |

**Structural priors inherited from earlier runs** (cited there, not re-verified): BDBV's two prior outbreaks were small and short (Uganda 2007–08 ≈ 149 cases; DRC Isiro 2012 = 38 confirmed) — https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3532309/ , https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4479598/ ; and Ervebo/rVSV-ZEBOV is *Zaire*-specific with unproven human cross-protection against Bundibugyo virus — https://cepi.net/bundibugyo-virus-what-it-and-what-it-not , https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3868506/ .

---

## 2. Framing

- **Affected countries (included): DRC, Uganda.**
- **DRC** — active national transmission at a high level, now decelerating and in the first week of an apparent decline. Included.
- **Uganda** — included as a *contained-but-not-closed* chain. It is **not** an excluded "single imported/recovered case": the MoH snapshot shows 20 cumulative confirmed with **15 imported and 5 local** plus 2 deaths, i.e. genuine onward domestic transmission occurred. The chain is quiescent (last new confirmed case 2026-06-21; 0 current admissions; 0 active contacts; 821/831 listed contacts completed 21-day follow-up). The repo contains no record of a formal end-of-outbreak declaration, so it still counts.
- **Excluded:** none. No other country appears in `data/processed/`. (Had Uganda been only a single imported, recovered case it would have been excluded; the 5 local cases and 2 deaths rule that out.)
- **Anchors:**
  - **DRC — 2026-08-08 (Saturday): 4,209 cumulative confirmed cases; 1,916 confirmed deaths** (also 828 recovered; 595 suspects in isolation; backlog 14,673 as of 2026-08-05).
  - **Uganda — 2026-07-28 (Tuesday): 20 cumulative confirmed cases; 2 cumulative deaths** (18 recoveries). Unchanged from the prior run — the dashboard has not advanced, leaving a **14-day information gap** to `forecast_date`.
- **Horizons** — week-ending day verified as **Sunday** in code. `forecast_date` 2026-08-11 is a Tuesday, so the next four Sunday week-endings on/after it are:

| horizon | horizon_date | weekday | days_from_anchor (DRC, 08-08) | days_from_anchor (Uganda, 07-28) |
|---|---|---|---|---|
| +1 | 2026-08-16 | Sunday | 8 | 19 |
| +2 | 2026-08-23 | Sunday | 15 | 26 |
| +3 | 2026-08-30 | Sunday | 22 | 33 |
| +4 | 2026-09-06 | Sunday | 29 | 40 |

The DRC anchor (Saturday 2026-08-08) falls **one day short of a week-ending**, so the most recent DRC "week" (2026-08-03 → 08-09) is observed for 6 of 7 days. All week-over-week comparisons below are therefore made on a **per-day rate basis**, not on raw weekly totals.

Each horizon is a **point-in-time snapshot**: the regime at `horizon_date` versus the anchor trajectory. Paths that rise then fall back (or vice-versa) net to `plateau`. No monotonicity is imposed across +1→+4.

### 2.1 Operational definition of the four regimes (DRC) — re-anchored this week

This is the most important change from the prior run. Last week the reference trajectory was *growth at R ≈ 1.35* and `plateau` was the salient change. **The plateau has now arrived and become the baseline**, so the regimes must be re-anchored or the forecast would double-count a change that has already happened.

Reference trajectory adopted: the robust trailing 14–21-day de-spiked trend, which is now **flat-to-gently-eroding** — 14-day ratio ×1.012/week (R_WL = 1.03); 21-day log-linear r = −0.0093/d (×0.937/week, R_WL = 0.86). In plain terms: **a high shoulder at ~65–75 confirmed cases/day that has stopped growing and has begun to slip.**

Classification is by the *net* state at the horizon endpoint, with `L_k` = log(incidence at horizon ÷ incidence now) and `g_k` = the local weekly log growth there:

| regime | operational band |
|---|---|
| `continued_trend` | the gently-eroding high shoulder persists — endpoint roughly 0.80–1.15× the current level, no *decisive* turn either way |
| `peak_decline` | endpoint **< 0.80×** current **and still falling** — a clear peak passed with a sustained decline |
| `plateau` | endpoint within **±10%** of current **and locally flat** — the incipient erosion *stalls* and the epidemic locks onto a durable flat shoulder |
| `reacceleration` | endpoint **> 1.15×** current **and still rising** — renewed sustained growth (or a batch-driven equivalent in the reported curve) |

**Honest caveat:** at this stage of an outbreak the `plateau`/`continued_trend` boundary is the softest of the four, because the current trend is itself near-flat. I split them by whether the erosion *stalls and holds* (plateau) versus *continues at roughly its present gentle pace* (continued_trend). Classification ambiguity between these two is itself a source of forecast uncertainty and is reflected in keeping both well away from 0 and 1.

---

## 3. DRC — evidence and arithmetic

### 3.1 What the prior run predicted, and what happened

The 2026-08-04 run called the de-spiked anchor week (×0.981) "a soft inflection in progress, not yet a peak", noted that "the change-point F-test does **not** yet support a recent break", and set the leading indicator: *"Does the de-spiked weekly case count for week-ending 2026-08-09 come in below ~540? Two consecutive flat-or-down de-spiked weeks would convert the soft inflection into an established plateau."*

**Observed:** week-ending 2026-08-09 came in at **407 cases over 6 observed days = 67.8/day**, versus 540 over 7 days = 77.1/day — a **rate ratio of 0.879**. The test was met, and by more than "flat". The prior run's second condition also fired: **the change point is now statistically established** (§3.5).

### 3.2 De-spiking, re-estimated

Local baseline around 2026-07-22 (4 report days before, 5 after): 80.4 cases/day and 39.8 deaths/day against a reported 369 cases / 236 deaths.
→ **excess ≈ 289 cases, ≈ 196 deaths** — identical to the prior run (289/196) and to the run before (293/198). Stable across three re-estimations.

### 3.3 Cases

Weekly de-spiked **rates** (per day, week-ending Sunday) and week-over-week ratios:

```
wk end 2026-06-21   34.29 /d   x0.930
wk end 2026-06-28   36.50 /d   x1.065     <- June plateau
wk end 2026-07-05   45.79 /d   x1.254
wk end 2026-07-12   48.43 /d   x1.058
wk end 2026-07-19   65.71 /d   x1.357     <- July surge, geo-mean x1.21
wk end 2026-07-26   78.63 /d   x1.197
wk end 2026-08-02   77.14 /d   x0.981     <- first flat week
wk end 2026-08-09   67.83 /d   x0.879     <- ANCHOR WEEK (6 of 7 days): first clear decline
```

- **Trailing 6 d vs prior 6 d:** 407 (67.8/d) vs 442 (73.7/d) → ratio 0.921, r = −0.0137/d, ×0.908/wk, **R_WL = 0.80**.
- **Trailing 7 d vs prior 7 d:** 461 (65.9/d) vs 548 (78.3/d) → ratio 0.841, r = −0.0247/d, halving 28 d, **R_WL = 0.67**.
- **Trailing 14 d vs prior 14 d (de-spiked):** 1,009 (72.1/d) vs 985 (70.4/d) → ratio **1.024**, r = +0.0017/d, **R_WL = 1.03** (R with a 14-day-GI proxy: 1.02). *This is the robust reference: flat.* Last week the same statistic read 1.365 / R = 1.38.
- **Trailing 21 d:** ratio 1.473, R_WL = 1.31 — the window still contains the July surge.
- **Log-linear fits on de-spiked daily incidence:** last 14 d r = **−0.0234/d** (SE 0.0118, 95% CI −0.0466…−0.0002 — *just* excludes zero), ×0.849/wk, R_WL = 0.68; last 21 d r = −0.0093/d (95% CI −0.0258…+0.0073), ×0.937/wk, R_WL = 0.86; last 28 d r = +0.0071/d, still mildly positive.
- **De-spiked Cori Rt (14-d window):** 1.13 (06-28) → 1.21 → 1.26 → 1.37 → **1.53 (07-26)** → **1.38 (08-02)** → **1.10 (08-08)**. **Three consecutive falls**, now within 10% of the critical threshold.
- **GGM deceleration parameter, last 21 de-spiked days: p = 0.00 at the boundary** (profile logL is monotone decreasing in p: −3.4 at p=0.2, −8.4 at 0.4, −32.5 at 1.0), with r = 75.1. p ≈ 0 means **constant incidence / linear cumulative accumulation** — the curve is no longer growing even sub-exponentially. Last week p was 0.47. The GGM cannot represent decline, so a boundary solution is the model's way of saying "growth has stopped".
- **Change point (binary segmentation, log de-spiked daily incidence, min segment 8 d):** best split **2026-07-24**, r **+0.0174 → −0.0346 /d** (R 1.29 → 0.55), 15% RSS reduction, **F = 5.27 on 2,59 df, p = 0.0079**. Restricting the window to post-06-21: same split, R 1.37 → 0.55, **F = 7.38, p = 0.0017**. Post-07-01: same split, R 1.48 → 0.55, **F = 8.59, p = 0.0009**. **The break is now the statistically dominant feature and is significant at every window tested** — last week the dominant break was still the June→July acceleration and the recent break was not significant.
- **Monte-Carlo on the current rate ratio** (Poisson noise on both blocks; 200,000 draws):
  - as-reported: median **0.879**, 80% CI [0.808, 0.956]; P(<0.85) = 0.30, P(0.85–0.95) = 0.58, P(0.95–1.05) = 0.12, P(≥1.05) = 0.00.
  - with a revision uplift U(1.00, 1.25) on the anchor block: median **0.988**, 80% CI [0.874, 1.111]; P(<0.85) = 0.05, P(0.85–0.95) = 0.29, P(0.95–1.05) = 0.39, P(≥1.05) = 0.26.

**Read: decelerating → declining.** The epidemic passed its inflection around 2026-07-24 and, on face-value data, has been in decline for roughly one week with R ≈ 0.8–1.0. This is a genuine, statistically supported turn — but it is **one week old and rests on the outbreak's most poorly instrumented six days**.

### 3.4 Deaths

```
wk end 2026-06-28   16.07 /d   x1.500
wk end 2026-07-05   20.21 /d   x1.258
wk end 2026-07-12   28.29 /d   x1.399
wk end 2026-07-19   35.43 /d   x1.253
wk end 2026-07-26   39.11 /d   x1.104
wk end 2026-08-02   38.57 /d   x0.986     <- first flat week
wk end 2026-08-09   34.83 /d   x0.903     <- ANCHOR WEEK (6 of 7 days)
```

- **Trailing 6 d vs prior 6 d:** 209 (34.8/d) vs 220 (36.7/d) → ratio 0.950, r = −0.0085/d, **R_WL = 0.88**.
- **Trailing 14 d (de-spiked):** 511 (36.5/d) vs 507 (36.2/d) → ratio **1.008**, **R_WL = 1.01** — flat.
- **Log-linear:** last 14 d r = −0.0148/d (95% CI −0.0426…+0.0131, includes zero), ×0.902/wk, R_WL = 0.79; last 21 d r = −0.0083/d, ×0.944/wk, R_WL = 0.88.
- **De-spiked Cori Rt (14-d):** 1.67 (07-12) → 1.68 (07-19) → 1.56 (07-26) → 1.33 (08-02) → **1.10 (08-08)**. Three consecutive falls, same landing point as cases.
- **GGM p = 0.00 at the boundary**, r = 37.6 — near-linear death accumulation (~35–38/day).
- **Change point:** in the post-06-21 window the best split is **2026-07-26**, r **+0.0349 → −0.0148 /d** (R 1.63 → 0.79), **F = 8.44, p = 0.0008**; post-07-01 gives the same split, F = 7.59, p = 0.0018. (On the full post-06-07 window the dominant break is still an early-June artifact — the death series is noisier, which is why the shorter windows are the informative ones.)
- **Monte-Carlo:** as-reported median 0.903, 80% CI [0.802, 1.015], P(<0.85) = 0.26; with revision uplift median 1.014, 80% CI [0.876, 1.171], P(≥1.05) = 0.38 — materially wider than cases in both scenarios.

**Read: same turn, one notch shallower and noisier.** Deaths still carry **1,465 unresolved confirmed cases** (4,209 − 828 recovered − 1,916 deaths = **34.8%** of all confirmations) against a **69.8% CFR among resolved** outcomes — a large stock of banked mortality that will keep registering even at flat incidence. Recoveries accrued at **16.8/day** over the anchor block versus deaths at **34.8/day**, i.e. outcome ascertainment is **still diverging**, keeping death-backfill live as an artifact mode. Naive CFR has drifted up again: 45.5% (was 44.9% at the prior anchor).

Note the persistent lag anomaly: deaths turned **simultaneously** with cases (change points 07-24 vs 07-26; both Rt at 1.10) rather than 1–3 weeks later. That is consistent with detection here being substantially death-driven (post-mortem / community-death swabbing) and with EVD's short onset-to-outcome interval (~7.5 d, Yambuku 1976). The mandated "deaths change ≤ cases change" ordering is nevertheless honoured as a coherence constraint.

### 3.5 Confounders and leading indicators (anchor 2026-08-08)

| Indicator | Reading | Direction |
|---|---|---|
| **The gap-closing report of 2026-08-08** covering 4 days (08-05…08-08) | **59.0 cases/day vs a preceding-10-day mean of 81.6/day → a 28% DEFICIT.** Historically, reports that close a gap in this series run neutral-to-catch-up: 06-13 catch-up (46.5 vs 33.5), 06-27 neutral, 06-29 deficit, 07-17 catch-up (71.5 vs 51.2), 07-30 neutral (81.7 vs 79.6) | **Strong evidence the decline is real, not a gap artifact.** A catch-up report that under-delivers by 28% is hard to explain by pure reporting mechanics. |
| **Anchor-block instrumentation** | 3 of the 6 anchor-block days (08-05, 08-06, 08-07) have no usable case/death row; 08-06 is a documented mis-parse; 08-07's extraction returned `{}`. Sitrep filenames changed convention at N°84 | **The largest single caveat.** The whole decline rests on one cumulative reading (2026-08-08). If N°86 is itself an under-count from the re-formatted template, later sitreps will backfill. |
| **Right-truncation / revision sensitivity** | uplift on the 08-03…08-08 block: +0% → cases ratio 0.879 / deaths 0.903; **+10% → 0.967 / 0.993; +20% → 1.055 / 1.084**; +30% → 1.143 / 1.174. INSP demonstrably republishes sitreps (`outdated_INSP_reports.csv`: N°18, N°49, the 05-19 report) | A **+20% revision erases the decline entirely** for both metrics. Reporting delays in DRC EVD have historically been long and variable (Epidemics 2019). **The single biggest upside risk.** |
| **Suspected-case inflow/day** (column mislabelled "cumulative"; it decreases in 28/65 consecutive pairs, so it is a point-in-time daily count) | recent 18 d: slope **−0.0111/d (×0.925/week)**, mean 305; prior 21 d: **+0.0207/d (×1.156/week)** | **Ascertainment-independent corroboration.** The inflow flipped from growth to decline and has stayed there for a second week. |
| **Suspects in isolation (occupancy)** | **595 on 2026-08-08 — the lowest since 2026-07-04**; recent 18 d slope −0.0101/d (×0.932/week) vs prior 21 d +0.0076/d (×1.054/week). Peak was 773 on 07-25 | Occupancy is now **23% below its peak** and far from any ceiling → genuine demand reduction, not bed saturation. Corroborates the turn. |
| **Suspects under investigation (pending backlog)** | 12,010 (07-25) → 13,393 (08-04) → **14,673 (08-05)**; recent 18 d slope **+0.0179/d (×1.133/week)** | **The main upside risk alongside truncation.** A 14,700-strong and still-growing pipeline keeps mechanical confirmation pressure on for 1–2 weeks and makes another 07-22-style batch dump plausible. Growth has slowed (×1.15 → ×1.13/wk) but has not stopped. |
| **Outcome ascertainment** | recoveries 16.8/day vs deaths 34.8/day over the anchor block; 1,465 unresolved (34.8%); CFR among resolved **69.8%**; naive CFR **45.5%** (was 44.9%) | Recoveries still register far slower than deaths → **death backfill remains a live artifact mode** and the naive CFR keeps drifting up. Holds `reacceleration` higher for deaths than cases. |
| **Missing report days** 05-15, 05-16, 06-12, 06-26, 06-28, 07-16, 07-28, 07-29, **08-05, 08-06, 08-07** | increments spread evenly across each gap span | adds daily noise; the anchor block contains 3 imputed days out of 6 |
| **Regime-duration base rate in this outbreak** | June: 4 flat weeks (geo-mean ×1.04). July: 4 growth weeks (geo-mean ×1.21). The current down-regime is **1–2 weeks old** | Regimes here persist ~4 weeks, so a fresh regime has room to run — but a 1–2-week-old signal is still fragile. |
| **Weekly volatility (calibration input)** | innovation SD of the weekly log-growth g: **0.182 (cases)**, 0.366 → capped 0.25 (deaths); lag-1 autocorrelation of g +0.15 (cases), −0.33 (deaths) | Week-to-week noise of ±18% (cases) is large relative to the 12% observed decline — a single week cannot settle the question. |

### 3.6 Forward regime simulation (input to judgement, not the forecast)

`scripts/turning_point_confounders_2026-08-11.py` §E runs 200,000 paths: `g_{t+1} = μ + 0.5(g_t − μ) + ε`, ε ~ N(0, σ²) with σ = the in-repo innovation SD; μ ~ N(log 0.92, 0.10) per week (uncertainty over the regime the epidemic settles into, anchored on the prior that EVD Rt falls once the response matures); `g_0` drawn from the revision-aware Monte-Carlo of §3.3; plus a reporting overlay (iid weekly log-noise N(0, 0.08) and a batch dump with probability 0.08/week at +20…60%, matching the one observed dump in ~12 weeks). Endpoint classification uses the §2.1 bands.

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases: continued / plateau / peak_decline / reaccel | 0.46 / 0.14 / 0.19 / 0.22 | 0.38 / 0.06 / 0.33 / 0.23 | 0.38 / 0.04 / 0.38 / 0.21 | 0.39 / 0.02 / 0.39 / 0.20 |
| deaths | 0.38 / 0.10 / 0.23 / 0.29 | 0.34 / 0.04 / 0.34 / 0.28 | 0.36 / 0.02 / 0.36 / 0.26 | 0.38 / 0.02 / 0.37 / 0.23 |

**Two deliberate departures from the simulation in the final numbers.**
1. **`reacceleration` is set lower** (0.11–0.17 vs the simulation's 0.20–0.29). The simulation's random walk has no memory of *why* the curve turned; it counts any 15% noise excursion as reacceleration. The observed turn is corroborated by four semi-independent, mechanistically different indicators (confirmed incidence, suspect inflow, isolation occupancy, Rt) and by a change point significant at p ≤ 0.008. A genuine return to sustained growth requires either geographic re-ignition or a reporting shock, not merely noise.
2. **`plateau` is set higher at +2…+4** (0.11–0.14 vs the simulation's 0.02–0.06). The simulation makes flatness a random-walk coincidence that becomes vanishingly unlikely over 4 weeks. Epidemiologically, a plateau is a *persistent state* (Rt pinned near 1), and this outbreak already demonstrated a 4-week flat regime in June. Critically, **there is no licensed Bundibugyo vaccine or therapeutic** — Ervebo/rVSV-ZEBOV is Zaire-specific with unproven human cross-protection — so the ring-vaccination lever that sharply truncated recent DRC *Zaire* outbreaks is absent, and long shoulders are a realistic outcome. National aggregation across health zones with heterogeneous Rt is a second plateau-generating mechanism.

### 3.7 Balance of forces, DRC

**Toward a clear peak and sustained decline**
- Change point at 2026-07-24 (cases) / 07-26 (deaths), **F-test significant at p = 0.0009–0.0079** across every window tested — last week this test still favoured the June acceleration.
- Cori Rt fell three consecutive weeks in both metrics, 1.53 → 1.38 → **1.10** (cases) and 1.56 → 1.33 → **1.10** (deaths).
- GGM p collapsed from 0.47 to the **0 boundary**: accumulation is now linear, i.e. incidence is constant, not growing.
- The 2026-08-08 gap-closing report came in at a **28% deficit** against its preceding 10-day mean, against a historical pattern of neutral-to-catch-up gap reports.
- Two ascertainment-independent indicators fell for a second consecutive week: suspect inflow ×0.925/wk, isolation occupancy ×0.932/wk and **23% below its 07-25 peak**.
- The July growth regime ran its typical ~4-week length and ended; the new regime has room to run.

**Toward continued shoulder / re-acceleration**
- **A +20% revision of the anchor block erases the decline** (ratio → 1.055 cases, 1.084 deaths), and that block is the worst-instrumented of the outbreak: 3 of 6 days missing, one documented mis-parse, a changed sitrep template.
- The **14,673-strong investigation backlog is still growing ×1.13/week** — mechanical confirmation pressure plus real batch-dump risk.
- The robust 14-day de-spiked estimate is still ×1.01/week (R ≈ 1.03) — *flat*, not declining. Only the 7-day and log-linear-14-day estimates show decline, and the 14-day log-linear CI barely excludes zero.
- Week-to-week volatility (σ = 0.18 in log-growth) is larger than the 12% observed drop.
- **No licensed BDBV vaccine** → no engineered truncation; plateaus can be long and declines slow.
- **National aggregation hides geography** — published DRC EVD data show substantial between-health-zone Rt variability, so a national decline can coexist with an igniting zone.
- Deaths carry 1,465 unresolved confirmations at a 69.8% resolved-CFR with recoveries still registering at half the death rate → banked mortality and backfill risk.

**Net.** The modal single state at +1 is `continued_trend` — the gently-eroding high shoulder, which is now the baseline rather than a change. `peak_decline` climbs steeply with horizon (0.24 → 0.44) as one more week of data would convert a 1-week decline into an established one and as Rt ≈ 1.1 with p ≈ 0 rarely reverses. `plateau` is modest and *falls* with horizon (0.18 → 0.11) — the levelling-off has largely already occurred, so the remaining plateau mass is the narrower event "the erosion stalls and holds". `reacceleration` decays slowly (0.14 → 0.11), sustained mainly by the backlog and revision risk rather than by transmission.

**DRC probabilities**

| metric | horizon | horizon_date | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|---|---|
| cases | +1 | 2026-08-16 | **0.44** | 0.18 | 0.24 | 0.14 | **0.56** |
| cases | +2 | 2026-08-23 | 0.39 | 0.14 | 0.34 | 0.13 | **0.61** |
| cases | +3 | 2026-08-30 | 0.36 | 0.12 | **0.40** | 0.12 | **0.64** |
| cases | +4 | 2026-09-06 | 0.34 | 0.11 | **0.44** | 0.11 | **0.66** |
| deaths | +1 | 2026-08-16 | **0.49** | 0.16 | 0.18 | 0.17 | **0.51** |
| deaths | +2 | 2026-08-23 | 0.42 | 0.14 | 0.28 | 0.16 | **0.58** |
| deaths | +3 | 2026-08-30 | 0.38 | 0.13 | 0.34 | 0.15 | **0.62** |
| deaths | +4 | 2026-09-06 | 0.35 | 0.12 | **0.39** | 0.14 | **0.65** |

Deaths carry lower `any_substantial_change` than cases at every horizon (lag constraint, honoured exactly) but a **higher `reacceleration` component** at every horizon — justified by the 1,465 unresolved confirmations at a 69.8% resolved-CFR, the documented death-backfill mode, the still-diverging recovery/death registration, and the Monte-Carlo P(≥1.05) of 0.38 for deaths versus 0.26 for cases.

---

## 4. Uganda — evidence and arithmetic

### 4.1 State at anchor (2026-07-28) — unchanged from the prior run

- Cumulative confirmed **20**; deaths **2**; recoveries **18**; **current admissions 0**; **active contacts under follow-up 0**; 821 of 831 listed contacts completed 21-day follow-up.
- Days with new confirmed cases: 05-15 (1), 05-24 (3), 05-25 (2), 05-26 (1), 05-29 (2), 06-02 (6), 06-04 (1), 06-05 (3), **06-21 (1)**. Nothing since.
- Weekly new confirmed: 1, 3, 5, 10, 0, 1, then **five consecutive zero weeks** to the anchor.
- **37 days of observed zero incidence to the anchor; 51 days from the last case to `forecast_date`.**
- **06-21 + 21 d = 2026-07-12** (max incubation, long passed). **06-21 + 42 d = 2026-08-02** — the WHO end-of-outbreak threshold was crossed **9 days before `forecast_date`**.
- Split **15 imported / 5 local** — importation from DRC is the dominant mechanism, not sustained domestic transmission.
- Surveillance still running at the last update: 604 alerts (594 verified), 2,482 persons tested, 5,465 travellers screened.
- **The dashboard has not advanced at all since the prior run.** `dashboard_as_of_date` is still 2026-07-28 and `dashboard_updated_relative` moved from "Updated 7 days ago" to **"Updated 10 days ago"**. The 07-21 and 07-28 snapshot rows carry identical values for every field. This creates a **14-day blind gap** between the Uganda anchor and `forecast_date`.

**Read: quiescent, past the formal closure threshold, with a widening information gap.** For a chain in this state the salient regime change is `reacceleration` (renewed sustained transmission), not plateau or peak.

### 4.2 Importation hazard arithmetic

- Overall: 15 imported cases over the 74-day series = 0.203/day, but importation is entirely front-loaded (nothing since 06-21).
- Quiescent-period estimate, Jeffreys posterior given **0 events in the 37 observed zero days**: λ = 0.5/37 = **0.01351/day**.
- P(≥1 new confirmed case), measured **from `forecast_date`**: **0.065** (+1), **0.150** (+2), **0.226** (+3), **0.296** (+4).
- Measured **from the anchor** (i.e. including the 14-day blind gap, so allowing for a case that has already occurred but is not yet in the repo): 0.226 / 0.296 / 0.360 / 0.418.
- Two adjustments in opposite directions: (i) DRC's absolute incidence (~68 confirmed/day) is still near its outbreak maximum, so cross-border pressure remains high — the Jeffreys figure is a **lower bound**; (ii) DRC has now stopped growing and begun to decline, so that pressure is no longer compounding, and Uganda's screening/alert posture is hardened.

Crucially, **P(≥1 case) ≠ P(reacceleration)**. Each horizon is an endpoint snapshot: a single imported case detected and contained inside the window nets to `plateau` (a low non-zero level) or reverts to `continued_trend` (back at zero), and a blip knocked down nets to `peak_decline`. Only a *sustained* renewed chain counts as `reacceleration`. So `any_substantial_change` sits well below the from-anchor cumulative hazard, and only slightly above the from-`forecast_date` hazard at +1 (to price the blind gap).

### 4.3 Balance of forces, Uganda

**Toward reacceleration**
- DRC incidence is still ~68 confirmed cases/day in absolute terms; 15 of Uganda's 20 cases were imported; travel volumes are substantial (5,465 screened).
- 18 survivors — EVD persistence in immune-privileged sites has repeatedly seeded flare-ups months after apparent control in DRC and Guinea.
- No licensed BDBV vaccine to protect responders or rings.
- **The dashboard is now 10 days stale with a 14-day blind gap** — a recent event would not appear in the repo. This is the main reason +1 is not lower.

**Toward continued quiescence**
- 51 days > the 42-day WHO threshold with zero known cases; the known chain is closed by the formal criterion.
- Zero active contacts, zero admissions, 821/831 follow-ups completed — no known live chain anywhere.
- Active alert-based surveillance and testing were running at scale at the last update, so the zeros are informative rather than a reporting vacuum.
- DRC's own turn caps the growth of importation pressure for the first time in the outbreak.

**Net:** `continued_trend` (stay at zero, plausibly with a formal closure inside the window) dominates and is *marginally stronger* than in the prior run, because one more week has elapsed past the 42-day mark and DRC's cross-border pressure has stopped compounding — partly offset by the dashboard staleness doubling. Nothing is set to 0.00: the epidemic next door is large, and Uganda has already imported 15 cases from it.

**Uganda probabilities**

| metric | horizon | horizon_date | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|---|---|
| cases | +1 | 2026-08-16 | **0.89** | 0.04 | 0.01 | 0.06 | **0.11** |
| cases | +2 | 2026-08-23 | 0.87 | 0.05 | 0.02 | 0.06 | **0.13** |
| cases | +3 | 2026-08-30 | 0.86 | 0.05 | 0.02 | 0.07 | **0.14** |
| cases | +4 | 2026-09-06 | 0.84 | 0.06 | 0.02 | 0.08 | **0.16** |
| deaths | +1 | 2026-08-16 | **0.96** | 0.02 | 0.01 | 0.01 | **0.04** |
| deaths | +2 | 2026-08-23 | 0.94 | 0.02 | 0.01 | 0.03 | **0.06** |
| deaths | +3 | 2026-08-30 | 0.93 | 0.03 | 0.01 | 0.03 | **0.07** |
| deaths | +4 | 2026-09-06 | 0.91 | 0.03 | 0.01 | 0.05 | **0.09** |

Uganda deaths are held well below Uganda cases: a death requires a new case first plus time to a fatal outcome, and Uganda's realised CFR is 2/20 = 10% (18 recoveries) versus DRC's 45.5% — reflecting early detection and supportive care in a chain that has been under active management throughout.

---

## 5. Material revisions versus the 2026-08-04 prior

Comparing at **matched calendar dates** (the prior's +2/+3/+4 are this run's +1/+2/+3):

| date | metric | prior `any` | this run `any` | change | why |
|---|---|---|---|---|---|
| 2026-08-16 | DRC cases | 0.67 | **0.56** | −0.11 | the anticipated plateau **arrived and became the baseline**; regimes re-anchored (§2.1), so flatness is now `continued_trend`, not a change |
| 2026-08-23 | DRC cases | 0.70 | **0.61** | −0.09 | same re-anchoring, partly offset by `peak_decline` rising 0.26 → 0.34 |
| 2026-08-30 | DRC cases | 0.71 | **0.64** | −0.07 | same; `peak_decline` 0.32 → 0.40 |
| 2026-08-16 | DRC deaths | 0.62 | **0.51** | −0.11 | same re-anchoring; deaths' own change point now significant (p = 0.0008) |
| 2026-08-16 | Uganda cases | 0.13 | **0.11** | −0.02 | one further week past the 42-day mark; DRC pressure no longer compounding |

**The headline is a composition change, not a mood change.** `any_substantial_change` fell, but that is an artifact of re-anchoring: last week `plateau` was the dominant *change* (0.33 at 08-16); this week the plateau is the *reference trajectory*, so the same physical expectation now scores as `continued_trend`. What actually strengthened is the direction of travel:

| | prior run (anchor 08-02) | this run (anchor 08-08) |
|---|---|---|
| de-spiked weekly ratio, cases | ×0.981 | **×0.879** |
| 14-day de-spiked R_WL, cases | 1.38 | **1.03** |
| Cori Rt, cases | 1.38 | **1.10** |
| Cori Rt, deaths | 1.33 | **1.10** |
| GGM p, cases | 0.47 | **0.00 (boundary)** |
| dominant change point | 2026-06-19 (the *acceleration*), recent break **not** significant | **2026-07-24 (the deceleration), F = 8.59, p = 0.0009** |
| isolation occupancy | 690–707 (just below ceiling) | **595, 23% below the 07-25 peak** |

Correspondingly, **`peak_decline` overtakes `plateau` at every horizon this week** (0.24 vs 0.18 already at +1; 0.44 vs 0.11 at +4), whereas last week it only overtook at +3/+4.

**Prior calls vindicated and retained:** the 2026-07-22 batch remains a confirmed artifact with a stable excess estimate (289 cases / 196 deaths across three re-estimations); the prior's falsifiable leading indicator ("week-ending 08-09 below ~540") was met; and the prior's downgrade of the bed-saturation worry is further confirmed by occupancy falling to 595.

---

## 6. Leading indicators to watch

1. **Revisions to 2026-08-03 → 08-08, and the appearance of sitreps N°84–86 in a corrected form.** A +20% uplift on that block erases the decline in both metrics. Watch `data/processed/outdated_INSP_reports.csv` for supersessions and watch whether 08-05/08-06/08-07 are ever backfilled with usable rows. **This is the single most decisive test.**
2. **Does the week ending 2026-08-16 come in below ~68 cases/day de-spiked?** A third consecutive non-growth week — and specifically a second consecutive decline — would move `peak_decline` decisively above 0.5 at +2 onward and drive Rt below 1.
3. **Suspects under investigation (14,673, ×1.13/week).** If the backlog plateaus or falls while confirmations stay flat, the pipeline is clearing → expect a further mechanical drop in confirmations independent of transmission. Continued ×1.1+/week growth keeps another batch dump likely.
4. **Isolation occupancy (595, the lowest since 07-04).** A sustained fall below ~500 would strongly corroborate a genuine turn; a break back above ~700 would mean the dip was slack, not decline.
5. **Suspect inflow (~305/day, ×0.925/week).** A third down week makes the turn ascertainment-independent and very hard to explain as an artifact.
6. **Recoveries vs deaths (16.8/day vs 34.8/day; 1,465 unresolved).** Convergence would mechanically decelerate the death curve without any transmission change; continued divergence keeps death-backfill risk live and justifies the higher `reacceleration` on deaths.
7. **Whether the sitrep template change at N°84 is a one-off or an ongoing extraction hazard** — persistent parse failures would degrade every future anchor.
8. **Uganda:** any single new confirmed case; any non-zero "active contacts under follow-up"; **whether the dashboard resumes updating at all** (10 days stale); and whether a formal end-of-outbreak declaration (eligible since 2026-08-02) is issued — which would remove Uganda from the affected-country list in a future run.

## 7. Key uncertainties

- **Is the DRC decline real, or is the anchor block under-reported?** This is the central question and the sensitivity is tight: **+20% on six days flips both metrics from decline to growth**, and those six days include three with no usable row, one documented mis-parse, and a changed sitrep template. The counter-argument is strong but circumstantial: the gap-closing report *under*-delivered by 28% against a historical pattern of neutral-to-catch-up gap reports, and two ascertainment-independent indicators (suspect inflow, isolation occupancy) fell in the same direction for a second week. The probabilities sit deliberately between the face-value read (clear decline, R ≈ 0.8) and the robust 14-day read (flat, R ≈ 1.03).
- **The `plateau` / `continued_trend` boundary is soft this week** (§2.1). Because the reference trajectory is itself near-flat, the split between "the erosion continues gently" and "the erosion stalls and holds" is a judgement call rather than a sharp band. Both are kept well inside (0,1) to reflect that.
- **One-to-two weeks of decline is not a peak.** Week-to-week volatility in this series (σ = 0.18 in weekly log-growth for cases) exceeds the observed 12% drop. The change-point F-test is now significant, but change-point tests evaluated at the end of a series are optimistically biased.
- **Yield vs incidence is not separable from this file.** The suspected-case and under-investigation columns stop at 08-04/08-05, so no confirmation-yield estimate could be computed for the anchor block this week (the prior run could). Flat-to-falling confirmations from a falling suspect inflow is consistent both with fewer infections and with harder triage of a saturated pipeline.
- **Case→death lag appears near zero here** (change points 07-24 vs 07-26; identical Rt of 1.10; 69.8% CFR among resolved; death-driven confirmation; EVD onset-to-outcome ~7.5 d). The mandated "deaths ≤ cases" ordering is applied as a coherence constraint, but the empirical lag in this outbreak is much shorter than the canonical 1–3 weeks.
- **National aggregation hides geography.** Published DRC EVD analyses show substantial between-health-zone variation in Rt; a national decline can conceal an igniting zone. Nothing in `data/processed/` resolves health-zone detail, which is a principal reason `reacceleration` is never below 0.11 for DRC.
- **No licensed Bundibugyo vaccine or therapeutic**, so the ring-vaccination lever that sharply truncated recent DRC *Zaire* outbreaks is unavailable. Declines here should be expected to be slower and plateaus longer than in vaccine-controlled EVD outbreaks.
- **Uganda's zeros are almost certainly real** (2,482 tests, 594 verified alerts, 821 completed follow-ups at the last update), but the dashboard has been static for 10 days with a 14-day blind gap to `forecast_date`, so a very recent event would not appear in the repo. Conversely, a static dashboard is itself weak evidence that nothing has happened.
- **Uganda may already be formally closed.** It became eligible for an end-of-outbreak declaration on 2026-08-02; the repo shows no declaration, so it is retained as affected. If one has been issued, the Uganda rows should be read as the probability of a *post-declaration flare-up*.
- Two-decimal rounding is applied after the coherence constraints, so all identities hold exactly at the ±0.01 tolerance.

## 8. Self-check (run by `scripts/write_turning_point_forecast_2026-08-11.py`, OVERALL: PASS)

- `continued_trend + any_substantial_change = 1` at every (country, metric, horizon) — **PASS** (16/16)
- `any_substantial_change = plateau + peak_decline + reacceleration` (±0.01) — **PASS** (16/16)
- all probabilities in [0,1] and strictly interior (no 0.00 / 1.00) — **PASS**
- deaths `any_substantial_change` ≤ cases `any_substantial_change` at every horizon, per country — **PASS** (DRC 0.51/0.58/0.62/0.65 ≤ 0.56/0.61/0.64/0.66; Uganda 0.04/0.06/0.07/0.09 ≤ 0.11/0.13/0.14/0.16)
- 40 rows per country, 80 total; header matches the required schema — **PASS**
- horizon dates are the four consecutive Sundays on/after `forecast_date` (2026-08-16, 08-23, 08-30, 09-06); `days_from_anchor` = 8/15/22/29 (DRC) and 19/26/33/40 (Uganda) — **PASS**
- no monotonicity imposed across horizons — DRC `plateau` **falls** with horizon (0.18 → 0.11) while `peak_decline` rises (0.24 → 0.44) and `reacceleration` decays (0.14 → 0.11); each value is an endpoint comparison against the anchor trajectory
- every outbreak figure traces to `data/processed/`; the 2026-08-06 row is excluded as a documented extraction artifact; every imported method/parameter carries a URL in §1
