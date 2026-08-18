# Turning-point / regime-change forecast — 2026 Bundibugyo EVD outbreak

**forecast_date:** 2026-08-18 (Tuesday)
**Output:** `forecasts/turning_points/2026-08-18_full.csv` (80 rows = 2 countries × 2 metrics × 5 events × 4 horizons)
**Prior:** `reasoning/2026-08-11_turning-point-forecast-full.md` + `forecasts/turning_points/2026-08-11_full.csv` — used as a prior and **materially reversed** (§6), not copied.
**Scripts:**
- `scripts/turning_point_analysis_2026-08-18.py` — data repair audit, de-spiking, weekly aggregation, trailing-window growth, log-linear fits, Wallinga–Lipsitch R, Cori Rt, GGM deceleration parameter, change-point search with F-test p-values, imputation-free block arithmetic, gap-report behaviour, confounder slopes, Uganda hazard
- `scripts/turning_point_confounders_2026-08-18.py` — artifact-immune block decomposition, deficit/catch-up accounting, bounded two-sided reallocation Monte-Carlo, Rt-probability trend classification, empirical within-outbreak regime base rate, forward regime simulation, Uganda hazard→regime mapping
- `scripts/write_turning_point_forecast_2026-08-18.py` — CSV emission + all coherence self-checks (**OVERALL: PASS**)

This forecast estimates **P(the shape of the curve changes)** — a regime classification. It is **not** a forecast of case or death counts, of spillover, or of under-ascertainment.

> **Headline for the reader in a hurry.** Last week's reported decline was a reporting artifact. The 2026-08-08 sitrep closed a 4-day gap at a **25 % deficit** and the very next report backfilled it in a single day (+172 cases, +95 deaths on 2026-08-09). With that stretch straddled by a single block on each side, DRC is **still growing** — ~×1.08/week for cases (R ≈ 1.18) and ~×1.12/week for deaths (R ≈ 1.27) — at the highest incidence of the outbreak so far. The salient change over the next four weeks is therefore a **plateau or a peak**, not a further decline; `peak_decline` is cut roughly in half at matched calendar dates versus last week.

---

## 1. Sources

### Outbreak figures — repository only (no current-outbreak figures taken from the web)

| Item | File | Provenance |
|---|---|---|
| DRC daily cumulative confirmed cases / deaths / recovered / suspected / isolation / under-investigation | `data/processed/DRC_numerical_data_daily.csv` — 2026-05-14 → **2026-08-15**, 83 usable report days after repair | INSP RDC national sitreps, mirrored via `INRB-UMIE/BDBV2026-Data`; per-day provenance in `data/processed/DRC_numerical_data_daily_metadata.json` |
| Anchor day itself | same file, row `2026-08-15` | INSP sitrep **N°93**, `https://insp.cd/sitrep-n093-mvebdb-15-08-2026/` (PDF `https://insp.cd/wp-content/uploads/2026/08/SitRep_MVEBDB_093_15_08_2026.pdf`), recorded as `insp_fallback` in the metadata |
| Last GitHub-mirror day | same file, row `2026-08-11` | `insp_sitrep__national_cumulative_*__daily.csv`, `latest_date 2026-08-11`, `latest_value` 4566 cases / 2128 deaths / 918 recovered / 570 in isolation |
| Uganda daily confirmed-case series | `data/processed/uganda/numerical_data_uganda_cases.csv` — 66 rows, 2026-05-15 → **2026-07-28** | Uganda MoH dashboard |
| Uganda snapshot (deaths, contacts, admissions, imported/local split, testing, screening) | `data/processed/uganda/numerical_data_uganda_numerical_values.csv` — rows dated 2026-07-21 and 2026-07-28 | Uganda MoH dashboard; `numerical_data_uganda_metadata.json` gives `dashboard_as_of_date = 2026-07-28`, `dashboard_updated_relative = "Updated 21 days ago"` |
| Documented INSP sitrep supersessions (revision-risk evidence) | `data/processed/outdated_INSP_reports.csv` — still **3** superseded reports (N°18 of 2026-06-01, N°49 of 2026-07-02, the 2026-05-19 report); **no new supersession this week** | — |

Both series are national-authority sources (INSP RDC; Uganda MoH), so no WHO-vs-aggregator reconciliation was required. The two countries keep **separate anchors and separate reporting cadences**; the INSP daily sitrep and the MoH dashboard are never mixed onto a common date.

### Data-quality repairs made this run

Three problems in the last eleven days of the DRC file, all audited by the script's "DATA REPAIR AUDIT" block:

1. **`2026-08-06` dropped as an extraction artifact** (unchanged from last week). Its values are `cases 5, deaths 53, recovered 3, suspected 4, isolation 2` — impossible for a cumulative series standing at 3,973/1,801 two days earlier. Metadata `insp_gap_fallbacks[4]` shows these came from sitrep N°84 (`https://insp.cd/sitrep-n084-mvebdb-06-08-2026/`), whose PDF filename convention had changed (`SITREP_MVEBDB_084_060826.pdf`), i.e. the scraper read the wrong table.
2. **`2026-08-12` / `08-13` / `08-14`: the deaths and recovered columns are swapped and one of them is corrupt.** The CSV carries `deaths = 634 / 749 / 777` and `recovered = 2184 / 2214 / 2272`. Neither can be right: deaths cannot fall from 2,128 (08-11) to 634 and back to 2,325 (08-15); recovered cannot jump from 918 (08-11) to 2,184 and back down to 1,040 (08-15). The `2184 / 2214 / 2272` track sits **monotonically between the two clean endpoints** deaths(08-11) = 2,128 and deaths(08-15) = 2,325, with daily increments +56/+30/+58/+53 that match the surrounding death rate exactly. **These three days are therefore read as deaths; recovered is set missing on them.** The `634 / 749 / 777` values are left unexplained and unused.
3. **`2026-08-05`, `08-07` remain absent** for case/death purposes (08-05 carries only the investigation backlog, 14,673).

**Sensitivity — the repair does not drive any conclusion.** The clean-endpoint block 2026-08-11 → 2026-08-15 (4,566→4,945 cases, 2,128→2,325 deaths) uses only the GitHub mirror and sitrep N°93, no reconstructed day, and gives **94.75 cases/day and 49.25 deaths/day** — within 1 % and 6 % of the reconstruction-dependent 08-09→08-15 block (94.00 / 52.33). Every headline number below is reproduced by at least one reconstruction-free block.

After repair the cumulative series is strictly monotone (script: `non-monotone cumulative pairs: none`).

### Methods / parameters — from the literature, with citations (accessed 2026-08-18)

| Parameter / method | Value used | Source |
|---|---|---|
| EVD serial ≈ generation interval, gamma | mean 15.3 d, SD 9.3 d → shape a = 2.707, rate b = 0.1769 /d | WHO Ebola Response Team, *Ebola Virus Disease in West Africa — The First 9 Months*, NEJM 2014. https://www.nejm.org/doi/full/10.1056/NEJMoa1411100 |
| R from growth rate r, gamma GI: `R = (1 + r/b)^a` | applied to every r below; a ~14-day-GI variant is reported alongside as the task's Rt proxy (the two differ by <3 %) | Wallinga & Lipsitch, Proc R Soc B 274:599–604 (2007). https://royalsocietypublishing.org/doi/10.1098/rspb.2006.3754 |
| Instantaneous Rt, renewal equation, Gamma(1,5) prior, 14-day sliding window | reported as "Cori Rt" | Cori et al., AJE 2013 (EpiEstim). https://mrc-ide.github.io/EpiEstim/articles/full_EpiEstim_vignette.html |
| Generalized-growth model `C'(t) = r·C(t)^p`; deceleration parameter **p** (p = 1 exponential, 0 < p < 1 sub-exponential, p ≈ 0 constant incidence); district-level EVD in West Africa had mean p = 0.59 (range 0.14–0.97) | Poisson-MLE profile over p on the last 21 de-spiked days | Viboud, Simonsen & Chowell, *A generalized-growth model…*, Epidemics 2016. https://www.sciencedirect.com/science/article/pii/S1755436516000037 ; https://pubmed.ncbi.nlm.nih.gov/27266847/ |
| Change-point detection on surveillance trends | single-split binary segmentation on log de-spiked daily incidence, min segment 8 d, RSS criterion + F-test p-value (F tail computed in-script via the regularised incomplete beta) | Eales et al., *Detecting changes in population trends in infection surveillance…* https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7616874/ |
| **Real-time trend classification from P(R > 1)**: Growing > 0.90; Likely growing 0.75–0.90; Not changing 0.25–0.75; Likely declining 0.10–0.25; Declining < 0.10 | applied to the bootstrap R distribution in §3.4 — **new this run** | CDC, *Detection of Real-Time Changes in Direction of COVID-19 Transmission Using … Rt Estimates*, MMWR Morb Mortal Wkly Rep 2024;73(46). https://www.cdc.gov/mmwr/volumes/73/wr/mm7346a3.htm |
| **Resurgence is fundamentally slower to detect than suppression** — an upswing needs delays of the order of one generation interval to confirm, whereas suppression can be ascertained 5–10× faster, because incidence is larger and noise smaller when control acts | justifies loading `continued_trend` at +1 (8 d < one 15.3-d GI) and *not* over-reading the +1 horizon in either direction — **new this run** | Parag KV & Donnelly CA, *Fundamental limits on inferring epidemic resurgence in real time using effective reproduction numbers*, PLoS Comput Biol 2022;18(4):e1010004. https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1010004 ; https://pubmed.ncbi.nlm.nih.gov/35404936/ |
| Reporting delay biases the most recent Rt/incidence downward; delays in DRC EVD were long and shrank over the response (mean 17.4 → 3.3 weeks); mature-phase Rt fluctuated around 0.9 | motivates the deficit/catch-up decomposition of §3.2 and the two-sided reallocation Monte-Carlo | *Assessing reporting delays and the effective reproduction number: the Ebola epidemic in DRC, May 2018–January 2019*, Epidemics 26:128–133 (2019). https://www.sciencedirect.com/science/article/pii/S175543651830166X |
| Nowcasting / occurred-but-not-yet-reported correction before reading a recent downturn | applied as the bounded reallocation sweep (§3.4), not as a model | Höhle & an der Heiden, Biometrics 2014. https://pubmed.ncbi.nlm.nih.gov/24930473/ |
| Rt varies substantially **between health zones** within a single DRC EVD epidemic | basis for the "national aggregation hides geography" caveat and for keeping `reacceleration` well above zero | *Spatial variability in the reproduction number of EVD, DRC, Jan–Sep 2019*. https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6807257/ |
| Onset-to-outcome in EVD is short (≈7.5 d); case→death notification lags of ~2–3 d in West Africa | supports the near-simultaneous case/death behaviour seen here | https://pmc.ncbi.nlm.nih.gov/articles/PMC4707560/ |
| EVD can re-emerge from survivor persistence months to years later (Guinea 2016 semen transmission >500 d; Guinea 2021 from a ~5-year-latent infection) | keeps Uganda's `reacceleration` strictly above zero even past the 42-day mark | Frontiers in Virology 2023, *Beyond survival: unraveling the dynamics of Ebola virus resurgence…* https://www.frontiersin.org/journals/virology/articles/10.3389/fviro.2023.1227314/full |
| WHO end-of-outbreak rule: 42 d (2 × 21-d maximum incubation) after the last case | applied to Uganda | https://academic.oup.com/aje/article/190/4/642/5922782 |

**Structural priors inherited from earlier runs** (cited there, not re-verified): BDBV's two prior outbreaks were small and short (Uganda 2007–08 ≈ 149 cases; DRC Isiro 2012 = 38 confirmed) — https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3532309/ , https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4479598/ ; and Ervebo/rVSV-ZEBOV is *Zaire*-specific with unproven human cross-protection against Bundibugyo virus — https://cepi.net/bundibugyo-virus-what-it-and-what-it-not .

---

## 2. Framing

- **Affected countries (included): DRC, Uganda.**
- **DRC** — active national transmission at the highest level of the outbreak, growing again after an artifactual one-week dip. Included.
- **Uganda** — included as a *contained-but-not-closed* chain. It is **not** an excluded "single imported/recovered case": the MoH snapshot shows 20 cumulative confirmed with **15 imported and 5 local** plus 2 deaths, i.e. genuine onward domestic transmission occurred. The chain is quiescent (last new confirmed case 2026-06-21; 0 current admissions; 0 active contacts; 821/831 listed contacts completed 21-day follow-up). The repo contains no record of a formal end-of-outbreak declaration, so it still counts.
- **Excluded:** none. No other country appears in `data/processed/`. (Had Uganda been only a single imported, recovered case it would have been excluded; the 5 local cases and 2 deaths rule that out.)
- **Anchors:**
  - **DRC — 2026-08-15 (Saturday): 4,945 cumulative confirmed cases; 2,325 confirmed deaths** (also 1,040 recovered; 570 suspects in isolation as of 08-11; backlog 14,673 as of 08-05). Source: INSP sitrep N°93.
  - **Uganda — 2026-07-28 (Tuesday): 20 cumulative confirmed cases; 2 cumulative deaths** (18 recoveries). Unchanged for a third consecutive run — the dashboard has not advanced, leaving a **21-day information gap** to `forecast_date`.
- **Horizons** — week-ending day verified as **Sunday** in code. `forecast_date` 2026-08-18 is a Tuesday, so the next four Sunday week-endings on/after it are:

| horizon | horizon_date | weekday | days_from_anchor (DRC, 08-15) | days_from_anchor (Uganda, 07-28) |
|---|---|---|---|---|
| +1 | 2026-08-23 | Sunday | 8 | 26 |
| +2 | 2026-08-30 | Sunday | 15 | 33 |
| +3 | 2026-09-06 | Sunday | 22 | 40 |
| +4 | 2026-09-13 | Sunday | 29 | 47 |

The DRC anchor (Saturday 2026-08-15) falls one day short of a week-ending, so the most recent DRC "week" (08-10 → 08-16) is observed for 6 of 7 days. All week-over-week comparisons are therefore made on a **per-day rate basis**, never on raw weekly totals.

Each horizon is a **point-in-time snapshot**: the regime at `horizon_date` versus the anchor trajectory. Paths that rise then fall back (or vice-versa) net to `plateau`. No monotonicity is imposed across +1→+4.

### 2.1 Operational definition of the four regimes (DRC) — re-anchored again

Last week the reference trajectory was re-anchored to a *flat-to-gently-eroding shoulder*, on the reading that a decline had begun. **That reading is now falsified** (§3.2). The reference trajectory reverts to **renewed, modest growth**:

> **~94 confirmed cases/day and ~50 confirmed deaths/day, growing at ×1.08–1.09/week (cases, R_WL ≈ 1.18) and ×1.12/week (deaths, R_WL ≈ 1.27).**

Classification is by the **local weekly growth factor `G_k`** of the reported de-spiked curve in the week ending at the horizon, together with the **net log change `N_k`** from now to the horizon:

| rule | regime | plain meaning |
|---|---|---|
| `G_k > 1.25` | `reacceleration` | growth markedly above the present pace |
| `G_k < 0.95` **and** `N_k < −0.05` | `peak_decline` | the peak is behind and the level is net below now |
| `1.05 ≤ G_k ≤ 1.25` **and** `N_k > 0.05` | `continued_trend` | still growing at about the present pace |
| otherwise | `plateau` | locally flat, **or** rose-then-fell-back / fell-then-recovered, netting to about the current level |

The last rule implements the task's "paths that rise then fall back, or vice-versa, net to `plateau`". The present regime (×1.08–1.12/week) sits inside the `continued_trend` band by construction.

**Honest caveat on asymmetry.** Because the current growth is *weak* (+8 %/week), the log-distance from "now" to the plateau boundary is only 0.036, while the distance to `reacceleration` is 0.138. That asymmetry is epidemiologically correct — an epidemic creeping at +8 %/week is far closer to levelling off than to doubling its growth rate — but it mechanically makes `plateau` easy to reach and keeps `continued_trend` well below the naive "nothing changes" intuition.

---

## 3. DRC — evidence and arithmetic

### 3.1 What the prior run predicted, and what happened

The 2026-08-11 run read a "genuine, statistically supported turn", put `peak_decline` at 0.24→0.44 across horizons, and set two falsifiable leading indicators:

1. *"Revisions to 2026-08-03 → 08-08 … a +20 % uplift on that block erases the decline in both metrics. This is the single most decisive test."*
2. *"Does the week ending 2026-08-16 come in below ~68 cases/day de-spiked?"*

**Observed.** No formal supersession was published (`outdated_INSP_reports.csv` still lists 3), but **the correction arrived as a same-week backfill instead**: the 08-09 sitrep added +172 cases and +95 deaths in a single day. The week ending 2026-08-16 came in at **94.0 cases/day** over its 6 observed days — not below 68, but **38 % above** it. Both indicators fired against the prior call. The prior run's own §7 named this exact failure mode ("Is the DRC decline real, or is the anchor block under-reported?"), so the reversal is a resolved uncertainty rather than a surprise.

### 3.2 The reporting-artifact decomposition — the core of this week's read

| step | figure |
|---|---|
| Clean late-July shoulder, **2026-07-26 → 08-04 (9 d)** | **79.00 cases/day, 40.44 deaths/day** |
| Gap-closing block **08-05 → 08-08 (4 d)**, reported by sitrep N°86 | **59.00 cases/day, 28.75 deaths/day** — a **25 % / 29 % deficit** |
| Expected at the shoulder rate over those 4 days | 316 cases, 162 deaths → **deficit ≈ 80 cases, 47 deaths** |
| Single-day increment on **2026-08-09** | **+172 cases, +95 deaths** → **excess ≈ +93 cases, +55 deaths** over the shoulder rate |
| Net | the deficit (80/47) and the next-day excess (93/55) **very nearly cancel** |

The reporting hole was opened on one report and closed on the next. This is the classic "apparent decline from incomplete reporting" that nowcasting exists to correct (Höhle & an der Heiden 2014); it is also the mechanism the Epidemics 2019 DRC delay study documents for this exact surveillance system. **Historical context from the script**: of 7 gap-closing reports in this series, 3 were catch-ups, 2 neutral, 2 deficits — the 08-08 deficit at 59.0 vs a preceding-10-day mean of 81.6/day was the largest of the outbreak, and last week it was (wrongly) read as strong evidence *against* an artifact.

**The artifact-immune test.** Straddle the entire contaminated stretch with one block on each side, so the result cannot depend on how the deficit is distributed inside it:

```
shoulder 2026-07-26 -> 08-04  ( 9 d):  79.00 cases/d,  40.44 deaths/d
post     2026-08-04 -> 08-15  (11 d):  88.36 cases/d,  47.64 deaths/d     <- deficit AND catch-up both inside
midpoints 2026-07-30 vs 2026-08-09 -> separation 10 d
  cases  ratio 1.119   r = +0.01120/d   x1.082/wk   R_WL = 1.181   doubling 61.9 d
  deaths ratio 1.178   r = +0.01637/d   x1.121/wk   R_WL = 1.271   doubling 42.4 d
```

**The rise survives.** Even with the deficit *included* in the numerator block, the post-08-04 period runs 12 % (cases) / 18 % (deaths) above the late-July shoulder. Narrower reconstruction-free checks agree: 08-11→08-15 gives 94.75 cases/day (×1.199 shoulder) and 49.25 deaths/day (×1.218); 08-04→08-09 — the deficit plus its own catch-up day — gives 81.60 cases/day (×1.033), i.e. that stretch was *flat*, not declining.

### 3.3 Cases

Weekly de-spiked **rates** (per day, week-ending Sunday) and week-over-week rate ratios. The 2026-07-22 batch is de-spiked with a local baseline of 80.4 cases/day → **excess 289 cases** (identical to all three previous re-estimations).

```
wk end 2026-06-28   36.50 /d   x1.065     <- June plateau
wk end 2026-07-05   45.79 /d   x1.254
wk end 2026-07-12   48.43 /d   x1.058
wk end 2026-07-19   65.71 /d   x1.357     <- July surge
wk end 2026-07-26   78.63 /d   x1.197
wk end 2026-08-02   77.14 /d   x0.981     <- flat week
wk end 2026-08-09   82.71 /d   x1.072     <- read as x0.879 LAST WEEK on 6 of 7 days; now complete
wk end 2026-08-16   94.00 /d   x1.136     <- ANCHOR WEEK (6 of 7 days)
```

- **Trailing 14 d vs prior 14 d (de-spiked):** 1,197 (85.50/d) vs 1,115 (79.67/d) → ratio 1.073, r = +0.0050/d, ×1.036/wk, **R_WL = 1.08**. *This understates current growth* because the trailing window still contains the under-reported 08-05…08-08 days.
- **Trailing 21 d:** ratio 1.292, r = +0.0122/d, ×1.089/wk, **R_WL = 1.20**.
- **Trailing 7 d vs prior 7 d:** ratio 1.597 (R_WL 2.38) — **discard**: its denominator is exactly the deficit block. Symmetrically, trailing 4 d vs prior 4 d gives 0.911 — **also discard**, its denominator is the catch-up day. These two contaminated windows are why the artifact-immune block test in §3.2 is the governing estimate.
- **Log-linear fits on de-spiked daily incidence:** last 14 d r = **+0.0392/d** (SE 0.0218, 95 % CI −0.0035…+0.0819), ×1.316/wk; last 21 d r = +0.0136/d (95 % CI −0.0072…+0.0343), ×1.100/wk, R_WL = 1.22; last 28 d r = +0.0081/d, ×1.058/wk. Each includes zero in its CI — growth is real but not sharply resolved.
- **De-spiked Cori Rt (14-d window):** 1.53 (07-26) → 1.38 (08-02) → **1.19 (08-09)** → **1.18 (08-15)**. The three-week fall reported last week is confirmed as far as 08-09, but it has **stalled just below 1.2 for two weeks** rather than continuing toward 1.
- **GGM deceleration parameter, last 21 de-spiked days: p = 0.705** (r = 0.254), profile logL peaking flat over p ≈ 0.6–0.8 (logL −7.1 at p = 0.01, −3.7 at 0.20, −1.2 at 0.40, **0.0 at 0.60–0.80**, −1.1 at 1.00, relative to the maximum). **Last week p sat at the 0 boundary** (constant incidence). Accumulation is once again clearly sub-exponential-but-growing, in the middle of the West-Africa district range (mean 0.59).
- **Change point (binary segmentation, log de-spiked daily incidence, min segment 8 d):**

  | window | best split | r before → after | R before → after | RSS red. | F | p |
  |---|---|---|---|---|---|---|
  | from 2026-07-08 | **2026-07-26** | +0.0573 → **+0.0136** /d | 2.14 → **1.22** | 27 % | 6.48 (2,35) | **0.0040** |
  | from 2026-07-01 | 2026-07-31 | +0.0301 → +0.0311 | 1.53 → 1.55 | 15 % | 3.60 (2,42) | 0.0361 |
  | from 2026-06-21 | 2026-07-31 | +0.0252 → +0.0311 | 1.43 → 1.55 | 10 % | 2.89 (2,52) | 0.0646 |
  | from 2026-06-07 | 2026-07-16 | +0.0123 → +0.0072 | 1.20 → 1.11 | 8 % | 2.77 (2,66) | 0.0700 |

  **This is the single largest revision in the run.** Last week the same procedure put the break at 2026-07-24 with a post-break slope of **−0.0346/d (R = 0.55, p = 0.0009)**. With eleven more days of data, the same segment re-estimates at **+0.0136/d (R = 1.22)**. The late-July break is real, but it is a **step down in growth rate from R ≈ 2.1 to R ≈ 1.2 — not a turn to decline.** Change-point tests evaluated at the end of a series are optimistically biased, and this is a textbook demonstration.
- **Forced late splits** show the artifact directly: fitting from 07-26 gives ×1.100/wk, from 07-30 ×1.194, from 08-02 ×1.316, from **08-05 ×1.487** — the later the start, the more of the deficit-then-catch-up step is inside the window and the more inflated the slope. Only the earlier-starting fits are trustworthy.

**Read: growing, at a decelerated but clearly positive rate.** Best estimate ×1.08–1.10/week, R ≈ 1.18–1.22, at ~94 cases/day — the highest incidence of the outbreak.

### 3.4 Uncertainty in the current read (Monte-Carlo) and trend classification

Recent block 2026-08-09 → 08-15 (6 d, 564 cases / 314 deaths) versus the shoulder block (9 d, 711 / 364), midpoint separation 13.5 d; Poisson counting noise on both, plus a **two-sided** reallocation `B ~ U(−40, +60)` cases / `U(−25, +35)` deaths moved between the blocks. The positive side is residual backfill still owed after 08-09; the negative side is the symmetric risk that the recent block is itself under-reported the way 08-05…08-08 was. 300,000 draws:

| metric | weekly growth factor, median [80 % CI] | R_WL median [80 % CI] | P(<0.95) | P(0.95–1.05) | P(1.05–1.25) | P(>1.25) | **P(R > 1)** | MMWR band |
|---|---|---|---|---|---|---|---|---|
| cases | **1.076** [0.999, 1.158] | 1.169 [0.997, 1.354] | 0.01 | 0.35 | 0.65 | 0.00 | **0.895** | **Likely growing** |
| deaths | **1.125** [1.030, 1.228] | 1.279 [1.065, 1.515] | 0.00 | 0.16 | 0.78 | 0.06 | **0.962** | **Growing** |

Applying the CDC MMWR 73(46) bands: cases are **Likely growing**, deaths are **Growing**. Last week the same classification applied to the 08-08 anchor would have read *Likely declining* for cases. Note that even the 10th-percentile case scenario is a growth factor of 0.999 — under this uncertainty model, an actual current *decline* in cases is close to excluded.

### 3.5 Deaths

```
wk end 2026-07-05   20.21 /d   x1.258
wk end 2026-07-12   28.29 /d   x1.399
wk end 2026-07-19   35.43 /d   x1.253
wk end 2026-07-26   39.11 /d   x1.104
wk end 2026-08-02   38.57 /d   x0.986
wk end 2026-08-09   43.43 /d   x1.126
wk end 2026-08-16   52.33 /d   x1.205     <- ANCHOR WEEK (6 of 7 days)
```

- **Artifact-immune block test:** 47.64/day vs 40.44/day → ratio 1.178 over 10 d, r = +0.0164/d, ×1.121/wk, **R_WL = 1.27**, doubling 42 d.
- **Reconstruction-free check:** 08-11 → 08-15 gives 197 deaths over 4 d = **49.25/day**, against 40.44/day at the shoulder (×1.218). The swapped-column repair is not doing the work.
- **Trailing 14 d (de-spiked):** 668 (47.71/d) vs 531 (37.91/d) → ratio 1.259, ×1.122/wk, **R_WL = 1.27**. Unlike cases, the death 14-day window is *not* dragged down by the deficit stretch, so it agrees with the block test.
- **Log-linear:** last 14 d r = +0.0241/d, ×1.184/wk; last 21 d r = +0.0209/d (95 % CI −0.0014…+0.0432), ×1.158/wk, R_WL = 1.35.
- **De-spiked Cori Rt (14-d):** 1.56 (07-26) → 1.33 (08-02) → 1.21 (08-09) → **1.30 (08-15)** — **the first upward tick in five weeks**.
- **GGM p = 0.850** (was 0 at the boundary last week) — near-exponential death accumulation.
- **Change point:** best split 2026-07-28 in the 06-21 window, r +0.0335 → +0.0266/d (R 1.60 → 1.46), F = 4.43 on 2,52 df, **p = 0.0168**; from 07-01, same split, F = 3.63, p = 0.0350. Again a **step down in growth, not a turn**.
- **Banked mortality.** At the anchor: 4,945 cases, 2,325 deaths, 1,040 recovered → **1,580 unresolved (32.0 %)** at a **69.1 % CFR among resolved** outcomes. Naive CFR has drifted up again to **47.0 %** (45.5 % last week). Recoveries now register at **30.5/day** (was 16.8/day) against deaths at **49.2/day**: outcome ascertainment is converging (ratio 0.48 → 0.62) but deaths still register ~1.6× faster, so death backfill remains live.

**Read: growing, faster than cases, with more banked momentum.** Deaths are the *less* ambiguous of the two metrics this week — P(R > 1) = 0.96 — which is why their `continued_trend` is set above cases' at every horizon and their turn probabilities are pushed later.

Note again the persistent **lag anomaly**: the death change point (07-28) sits two days *after* the case change point (07-26), not 1–3 weeks after. That is consistent with death-driven detection (post-mortem / community-death swabbing) and EVD's short ~7.5-day onset-to-outcome interval. The mandated "deaths change ≤ cases change" ordering is nevertheless honoured exactly as a coherence constraint.

### 3.6 Confounders and leading indicators (anchor 2026-08-15)

| Indicator | Reading | Direction |
|---|---|---|
| **The 2026-08-08 deficit and its 08-09 catch-up** | deficit ≈ 80 cases / 47 deaths; next-day excess ≈ +93 / +55. Closed within one day; no residual visible in 08-10 onward | **Resolves last week's central uncertainty against the decline hypothesis.** The largest single force in this run. |
| **Anchor-block instrumentation** | 08-09…08-15 has a report on every day, but 3 of 7 (08-12/13/14) needed a column-swap repair, and the anchor day itself (08-15) is an `insp_fallback` PDF scrape rather than the GitHub mirror | Moderate residual risk. Mitigated: the reconstruction-free 08-11→08-15 block reproduces the result to within 1 % (cases) / 6 % (deaths). |
| **Scraper fragility is now chronic** | of the twelve sitreps N°83–N°93, **six scrapes returned partial, empty or mis-assigned values**: N°83 (08-05, backlog column only), N°84 (08-06, wrong table after a PDF filename-convention change), 08-07 absent entirely, and N°90/91/92 (08-12…14, deaths and recovered swapped). N°93 (08-15) returned 3 of 7 columns, but those three are internally coherent | **The dominant artifact risk going forward.** Any of the next four weekly readings could be corrupted in either direction; this is a principal reason `reacceleration` and `peak_decline` are both kept substantial. |
| **Suspected-case inflow/day** | **series ENDS 2026-08-04 at 270.** No observation in the last 11 days. Prior 21-d slope +0.0070/d (×1.050/wk), mean 298 | **Corroboration lost.** Last week this was one of two ascertainment-independent indicators supporting the turn; it can no longer speak to the anchor period at all. |
| **Suspects in isolation (occupancy)** | **series ENDS 2026-08-11 at 570.** Day by day: 773 (07-25 peak), 723, 733, 748, 760, 690, 707, 717, 674, **595 (08-08)**, **704**, **716**, **570** | **The 595 that anchored last week's "lowest since 07-04, 23 % below peak" was a one-day dip inside the deficit report** — 704 and 716 followed immediately. Block means 697 (08-01…04) → 646 (08-08…11), ×0.927: mildly down but noisy over a 570–716 range, and no longer a clean corroboration of anything. |
| **Suspects under investigation (backlog)** | **14,673 on 2026-08-05 — unchanged, no new data in 13 days.** Prior 21-d slope +0.0255/d (×1.196/wk) | **The main upside mechanism.** A ~14,700-strong pipeline that was still growing at ×1.20/week when last observed keeps mechanical confirmation pressure on and makes another 07-22-style batch dump plausible in any given week. |
| **Outcome ascertainment** | recoveries 30.5/day vs deaths 49.2/day; 1,580 unresolved (32.0 %); CFR among resolved 69.1 %; naive CFR 47.0 % (was 45.5 %) | Improving but still divergent → death backfill remains a live artifact mode; holds `reacceleration` higher for deaths than cases. |
| **Missing report days** 05-15, 05-16, 06-12, 06-26, 06-28, 07-16, 07-28, 07-29, 08-05, 08-06, 08-07 | increments spread evenly across each gap span | daily noise; the recent 7 days are gap-free, an improvement on last week's 3-of-6 |
| **Regime-duration base rate in this outbreak** | June: 4 flat weeks (geo-mean ×1.04). July: 4 growth weeks (geo-mean ×1.21). Early August: 2 weeks of ×1.07/×1.14 growth after one flat week | Regimes here run ~4 weeks; the current growth stretch is ~2 weeks old counting from the 08-02 trough |
| **Weekly volatility (calibration input)** | innovation SD of weekly log-growth **0.116 (cases)**, 0.249 → capped 0.20 (deaths); lag-1 autocorrelation −0.06 (cases), −0.52 (deaths) | ±12 % weekly noise for cases; the strongly negative death autocorrelation signals measurement-driven over-differencing, so the death σ is capped |
| **No formal supersession** | `outdated_INSP_reports.csv` unchanged at 3 rows | INSP corrects by same-week backfill more often than by republication — so watching for supersessions is a *weak* early-warning channel |

### 3.7 Two calibration anchors, and the forward simulation

**(a) Empirical within-outbreak base rate.** De-spiked weekly rate ratios for the 11 complete-ish weeks from 2026-06-07: 1.060, 1.127, 0.930, 1.065, 1.254, 1.058, 1.357, 1.197, 0.981, 1.072, 1.136.

| band | count | rate |
|---|---|---|
| < 0.95 (`peak_decline`) | 1/11 | 0.09 |
| 0.95–1.05 (`plateau`) | 1/11 | 0.09 |
| 1.05–1.25 (`continued_trend`) | 7/11 | **0.64** |
| > 1.25 (`reacceleration`) | 2/11 | 0.18 |

This is backward-looking over a period in which the epidemic grew throughout, so it **overstates** `continued_trend` for a maturing outbreak whose Cori Rt has fallen 1.53 (07-26) → 1.38 → 1.19 → 1.18 and whose change-point-estimated growth stepped down from R ≈ 2.14 to R ≈ 1.22 around 2026-07-26. It is nevertheless the correct anchor for the *shortest* horizon.

**(b) Forward regime simulation** (`scripts/turning_point_confounders_2026-08-18.py` §E, 400,000 paths):
`g_{t+1} = μ + 0.6(g_t − μ) + ε`, ε ~ N(0, σ²) with σ = 0.130 (cases) / 0.200 (deaths); `g_0` ~ N(log G_now, 0.060 / 0.085) from §3.4; `μ` ~ N(log 0.99, 0.13) per week — centred on flat with a mild downward tilt, wide enough to span sustained growth and sustained decline. Reporting overlay on the weekly *level*: iid N(0, 0.05²), plus a **batch dump** (p = 0.08/week, ×1.20–1.60) **and a reporting deficit** (p = 0.10/week, ×0.72–0.88) — both modes are directly observed in this series (07-22 and 08-08 respectively). Endpoint classification uses the §2.1 rules.

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases: continued / plateau / peak_decline / reaccel | 0.33 / 0.22 / 0.29 / 0.17 | 0.21 / 0.33 / 0.27 / 0.20 | 0.19 / 0.33 / 0.29 / 0.20 | 0.17 / 0.34 / 0.29 / 0.19 |
| deaths | 0.27 / 0.16 / 0.31 / 0.26 | 0.17 / 0.28 / 0.29 / 0.26 | 0.15 / 0.30 / 0.30 / 0.26 | 0.14 / 0.31 / 0.30 / 0.25 |

**Three deliberate departures from the simulation in the final numbers.**

1. **`continued_trend` is raised at every horizon**, most at +1 (0.45 vs 0.33 for cases). The +1 horizon is 8 days from the anchor — **under one EVD generation interval (15.3 d)**. Parag & Donnelly (PLoS Comput Biol 2022) show that inferring a change in direction needs delays of order one generation interval; genuinely little *new* transmission information can land by +1, so the empirical base rate (0.64) deserves substantial weight there. At +4 (29 d ≈ 2 GI) the simulation deserves more weight, so the gap narrows (0.27 vs 0.17).
2. **`peak_decline` is cut at +1** (0.16 vs the simulation's 0.29). The simulation's deficit mode manufactures a "decline" every tenth week; but `peak_decline` requires a *sustained* decline, and one artifact-driven down week is exactly what we have just learned to discount. It is allowed to rise steeply with horizon (to 0.31 at +4) because Rt at ~1.18 and falling is genuinely within reach of 1 over a month.
3. **`plateau` is raised at +1** and kept high thereafter. Cori Rt has descended to within ~18 % of 1 and has been flat there for two weeks — that is precisely the approach path to a plateau — and this outbreak already ran a **4-week flat regime in June** (geo-mean ×1.04). Critically, **there is no licensed Bundibugyo vaccine or therapeutic** (Ervebo/rVSV-ZEBOV is Zaire-specific with unproven human cross-protection), so the ring-vaccination lever that sharply truncated recent DRC *Zaire* outbreaks is absent and long shoulders are a realistic outcome. National aggregation across health zones with heterogeneous Rt is a second plateau-generating mechanism.

### 3.8 Balance of forces, DRC

**Toward continued growth (`continued_trend`)**
- The artifact-immune block test: +12 % (cases) / +18 % (deaths) above the late-July shoulder, with the deficit *inside* the numerator.
- P(R > 1) = 0.895 (cases) and 0.962 (deaths) under a two-sided reallocation model; the 10th percentile of the case growth factor is 0.999.
- GGM p back to 0.71/0.85 from the 0 boundary — accumulation is sub-exponential but unambiguously growing.
- Every change-point window now returns a **positive** post-break slope; the late-July break is a step down in R (2.14 → 1.22), not a turn.
- The ~14,700 investigation backlog was still growing at ×1.20/week when last observed, and unresolved confirmations stand at 1,580.
- No BDBV vaccine → no engineered truncation.
- Empirical base rate: 7 of the last 11 weeks landed in the `continued_trend` band.

**Toward a plateau or peak**
- Cori Rt has fallen 1.53 (07-26) → 1.38 → 1.19 → **1.18** and is within 18 % of the critical threshold; a further fall of that size crosses 1.
- The step-down change point (R 2.14 → 1.22 around 2026-07-26) is significant at p = 0.0040 and is a genuine, sustained deceleration.
- Growth is *weak in absolute terms* (+8 %/week): the log-distance from here to "flat" is only 0.036, well inside one week's noise (σ = 0.116).
- Isolation occupancy block means fell 697 → 646 (×0.927) even after discounting the 08-08 dip.
- The response is three months old; DRC EVD Rt has historically settled near 0.9 once a response matures (Epidemics 2019).
- This outbreak already demonstrated a 4-week flat regime (June).

**Toward `reacceleration`**
- The backlog dump mechanism is unretired and unobserved for 13 days.
- Scraper fragility is chronic (4 mis-parses in the last 12 reports) and can manufacture an apparent surge as easily as an apparent decline.
- National aggregation hides between-health-zone Rt heterogeneity; a national plateau can coexist with an igniting zone.
- Death-specific: 1,580 unresolved confirmations at a 69.1 % resolved-CFR, with recoveries still registering 1.6× slower than deaths.

**Net.** `continued_trend` is the modal single state at +1 (0.45 cases, 0.50 deaths) and remains modal at +2, but by +4 the probability mass is spread almost evenly across continued growth, plateau and peak — which is the honest description of an epidemic sitting at R ≈ 1.2 with a decelerating trend and a fragile reporting pipeline. `peak_decline` overtakes `plateau` only at +4 for cases and never for deaths.

**DRC probabilities**

| metric | horizon | horizon_date | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|---|---|
| cases | +1 | 2026-08-23 | **0.45** | 0.21 | 0.16 | 0.18 | **0.55** |
| cases | +2 | 2026-08-30 | **0.35** | 0.25 | 0.23 | 0.17 | **0.65** |
| cases | +3 | 2026-09-06 | 0.30 | 0.28 | 0.26 | 0.16 | **0.70** |
| cases | +4 | 2026-09-13 | 0.27 | 0.27 | **0.31** | 0.15 | **0.73** |
| deaths | +1 | 2026-08-23 | **0.50** | 0.16 | 0.11 | 0.23 | **0.50** |
| deaths | +2 | 2026-08-30 | **0.40** | 0.21 | 0.17 | 0.22 | **0.60** |
| deaths | +3 | 2026-09-06 | **0.34** | 0.24 | 0.22 | 0.20 | **0.66** |
| deaths | +4 | 2026-09-13 | 0.30 | 0.25 | **0.26** | 0.19 | **0.70** |

Deaths carry lower `any_substantial_change` than cases at every horizon (lag constraint, honoured exactly) but a **higher `reacceleration` component** at every horizon (0.23/0.22/0.20/0.19 vs 0.18/0.17/0.16/0.15) — justified by P(R > 1) = 0.96 for deaths versus 0.90 for cases, the Monte-Carlo P(>1.25) of 0.06 for deaths versus 0.00 for cases, the 1,580 unresolved confirmations at a 69.1 % resolved-CFR, and the Cori Rt for deaths ticking *up* (1.21 → 1.30) while cases held flat.

`plateau` for DRC cases is **deliberately non-monotone** (0.21 → 0.25 → 0.28 → **0.27**): it rises as Rt approaches 1, then eases at +4 as more paths resolve out of flatness into an established decline. Every value is an endpoint comparison; no monotonicity is imposed anywhere.

---

## 4. Uganda — evidence and arithmetic

### 4.1 State at anchor (2026-07-28) — unchanged for a third consecutive run

- Cumulative confirmed **20**; deaths **2**; recoveries **18**; **current admissions 0**; **active contacts under follow-up 0**; 821 of 831 listed contacts completed 21-day follow-up.
- Days with new confirmed cases: 05-15 (1), 05-24 (3), 05-25 (2), 05-26 (1), 05-29 (2), 06-02 (6), 06-04 (1), 06-05 (3), **06-21 (1)**. Nothing since.
- **37 days of observed zero incidence to the anchor; 58 days from the last case to `forecast_date`.**
- **06-21 + 42 d = 2026-08-02** — the WHO end-of-outbreak threshold was crossed **16 days before `forecast_date`**.
- Split **15 imported / 5 local** — importation from DRC is the dominant mechanism, not sustained domestic transmission.
- Surveillance at the last update: 604 alerts (594 verified), 2,482 persons tested, 5,465 travellers screened.
- **The dashboard has still not advanced.** `dashboard_as_of_date` remains 2026-07-28; `dashboard_updated_relative` has moved 7 → 10 → **21 days ago** across three runs. The 07-21 and 07-28 snapshot rows carry identical values for every field. This is now a **21-day blind gap**.

**Read: quiescent, well past the formal closure threshold, with a widening information gap.** For a chain in this state the salient regime change is `reacceleration` (renewed sustained transmission), not plateau or peak.

### 4.2 Importation / renewal hazard arithmetic

- Overall: 15 imported cases over the 74-day series = 0.203/day, but importation is entirely front-loaded (nothing since 06-21).
- Quiescent-period estimate, Jeffreys posterior given **0 events in the 37 observed zero days**: λ = 0.5/37 = **0.01351/day**.
- P(≥1 new confirmed case), measured **from `forecast_date`**: **0.065** (+1), **0.150** (+2), **0.226** (+3), **0.296** (+4).
- Measured **from the anchor** (i.e. including the 21-day blind gap, allowing for a case that has already occurred but is not yet in the repo): 0.296 / 0.360 / 0.418 / 0.470.
- P(a chain still *transmitting at* the horizon) ≈ 0.25 × the from-anchor figure → 0.074 / 0.090 / 0.104 / 0.118. The 0.25 conversion is anchored on Uganda's realised 5-local : 15-imported split and on 821/831 contacts having completed follow-up with 0 active contacts.

**Two adjustments in opposite directions this week.** (i) DRC's cross-border pressure has **increased**, not eased: absolute incidence is now ~94 confirmed/day (the outbreak maximum) and growing again, where last week it was read as ~68/day and falling. This is a genuine upward push on `reacceleration` that did not exist in the prior run. (ii) Against it, another seven days have elapsed with zero cases — 58 days total, 16 past the 42-day threshold — and the blind gap, while wide, is not evidence of an event.

Crucially, **P(≥1 case) ≠ P(reacceleration)**. Each horizon is an endpoint snapshot: a single imported case detected and ring-fenced inside the window nets to `plateau` (a low non-zero level) or reverts to `continued_trend` (back at zero); a blip knocked down nets to `peak_decline`. Only a *sustained* renewed chain still transmitting at the horizon counts as `reacceleration`.

### 4.3 Balance of forces, Uganda

**Toward reacceleration**
- DRC incidence is at its outbreak maximum (~94 confirmed/day) and **growing again** — cross-border pressure is compounding once more.
- 15 of Uganda's 20 cases were imported; travel volumes are substantial (5,465 screened).
- 18 survivors — EVD persistence in immune-privileged sites has seeded flare-ups months to years after apparent control (Guinea 2016, >500 d semen shedding; Guinea 2021 from a ~5-year-latent infection).
- No licensed BDBV vaccine to protect responders or rings.
- **The dashboard is 21 days stale** — a recent event would not appear in the repo. This is the main reason +1 is not lower.

**Toward continued quiescence**
- 58 days > the 42-day WHO threshold with zero known cases; the known chain is closed by the formal criterion.
- Zero active contacts, zero admissions, 821/831 follow-ups completed — no known live chain anywhere.
- Active alert-based surveillance and testing were running at scale at the last update, so the zeros are informative rather than a reporting vacuum.

**Net:** `continued_trend` (stay at zero, plausibly with a formal closure inside the window) dominates and is set **slightly stronger at matched calendar dates** than last week — 0.90 vs 0.87 at 2026-08-23, 0.88 vs 0.86 at 08-30, 0.86 vs 0.84 at 09-06 — because seven further days have elapsed with zero cases (58 total, 16 past the 42-day threshold). That gain is deliberately kept small, not doubled, because it is offset by two forces pushing the other way: **renewed DRC growth restores compounding importation pressure**, and the blind gap has widened from 14 to 21 days. Nothing is set to 0.00: the epidemic next door is large, growing, and has already exported 15 cases to Uganda.

**Uganda probabilities**

| metric | horizon | horizon_date | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|---|---|
| cases | +1 | 2026-08-23 | **0.90** | 0.04 | 0.01 | 0.05 | **0.10** |
| cases | +2 | 2026-08-30 | 0.88 | 0.05 | 0.01 | 0.06 | **0.12** |
| cases | +3 | 2026-09-06 | 0.86 | 0.05 | 0.02 | 0.07 | **0.14** |
| cases | +4 | 2026-09-13 | 0.84 | 0.06 | 0.02 | 0.08 | **0.16** |
| deaths | +1 | 2026-08-23 | **0.97** | 0.01 | 0.01 | 0.01 | **0.03** |
| deaths | +2 | 2026-08-30 | 0.95 | 0.02 | 0.01 | 0.02 | **0.05** |
| deaths | +3 | 2026-09-06 | 0.94 | 0.02 | 0.01 | 0.03 | **0.06** |
| deaths | +4 | 2026-09-13 | 0.92 | 0.03 | 0.01 | 0.04 | **0.08** |

Uganda deaths are held well below Uganda cases: a death requires a new case first plus time to a fatal outcome, and Uganda's realised CFR is 2/20 = 10 % (18 recoveries) versus DRC's 47.0 % — reflecting early detection and supportive care in a chain under active management throughout.

---

## 5. Confounder assessment — could the *current* read be an artifact too?

Applying the same scepticism to this week's growth read that last week's decline read deserved:

| candidate artifact | assessment |
|---|---|
| **Catch-up backfill inflating 08-09…08-15** | Quantified and largely excluded. The measured deficit was 80 cases / 47 deaths; the 08-09 excess was +93 / +55 — the hole closed in one day. The recent block *starts* at 08-09 and so excludes the catch-up day entirely. The Monte-Carlo still allows up to +60 further cases of backfill and the median growth factor stays at 1.076. |
| **Testing / confirmation scale-up** | Cannot be assessed: the suspected-inflow series stops 08-04 and the backlog series stops 08-05. This is the largest *unmeasurable* confounder this week. A mechanical pull-through from the 14,673 backlog would raise confirmations without a transmission change. Weighed into `reacceleration` (0.15–0.18 for cases) rather than into `continued_trend`. |
| **The column-swap repair fabricating a death rise** | Excluded. The reconstruction-free 08-11 → 08-15 block gives 49.25 deaths/day against 40.44 at the shoulder. |
| **Right-truncation of the anchor week** | Mild and in the *conservative* direction: week ending 08-16 is 6 of 7 days and is compared on a per-day rate basis, so a 7th day at the recent rate would leave it unchanged. Under-reporting of 08-15 would mean the true growth is *higher*. |
| **A batch dump inside 08-09…08-15** | No single day resembles the 07-22 batch (+369/+236). The largest recent increment is 08-09's +172, already excluded from the recent block; the remaining daily increments are 68, 117, 99, 62, 116, 102 — dispersed, not spiky. |
| **De-spiking mis-specification** | The 07-22 excess estimate (289 cases / 196 deaths) is now stable across four independent re-estimations and sits three weeks before the anchor, so it cannot drive the current read. |

**Conclusion.** The growth read rests on two independent cumulative endpoints (the GitHub mirror at 08-11 and sitrep N°93 at 08-15), survives the artifact-immune block test with the deficit inside the numerator, and is corroborated by the death series. It is materially more robust than last week's decline read, which rested on a single cumulative reading in the worst-instrumented six days of the outbreak. **The residual risk is concentrated in ascertainment, not in arithmetic** — and ascertainment is exactly what the repo can no longer measure, because the suspect and backlog series have gone stale.

---

## 6. Material revisions versus the 2026-08-11 prior

Comparing at **matched calendar dates** (the prior's +2/+3/+4 are this run's +1/+2/+3):

| date | metric | prior `any` | this run `any` | Δ | prior `peak_decline` | this run `peak_decline` | Δ |
|---|---|---|---|---|---|---|---|
| 2026-08-23 | DRC cases | 0.61 | **0.55** | −0.06 | 0.34 | **0.16** | **−0.18** |
| 2026-08-30 | DRC cases | 0.64 | **0.65** | +0.01 | 0.40 | **0.23** | **−0.17** |
| 2026-09-06 | DRC cases | 0.66 | **0.70** | +0.04 | 0.44 | **0.26** | **−0.18** |
| 2026-08-23 | DRC deaths | 0.58 | **0.50** | −0.08 | 0.28 | **0.11** | −0.17 |
| 2026-08-30 | DRC deaths | 0.62 | **0.60** | −0.02 | 0.34 | **0.17** | −0.17 |
| 2026-09-06 | DRC deaths | 0.65 | **0.66** | +0.01 | 0.39 | **0.22** | −0.17 |
| 2026-08-23 | Uganda cases | 0.13 | **0.10** | −0.03 | 0.02 | 0.01 | −0.01 |
| 2026-09-06 | Uganda cases | 0.16 | **0.14** | −0.02 | 0.02 | 0.02 | 0.00 |

**The headline revision is compositional and large: `peak_decline` is cut by ~0.17–0.18 at every matched date and every DRC metric, and the mass moves to `plateau` and `reacceleration`.** `any_substantial_change` barely moves because the *reference trajectory* moved with it — last week "flat" was the baseline and decline was the change; this week "growth" is the baseline and both flat and decline are changes.

What actually changed in the evidence:

| | prior run (anchor 08-08) | this run (anchor 08-15) |
|---|---|---|
| de-spiked weekly rate ratio, cases | ×0.879 (6 of 7 days) | **×1.072** (same week, complete) then **×1.136** |
| governing growth estimate, cases | R_WL 0.67–0.80 (7-day) / 1.03 (14-day) | **R_WL 1.18** (artifact-immune block) |
| Cori Rt, cases | 1.10 | **1.18** (stalled, not falling) |
| Cori Rt, deaths | 1.10 | **1.30** (first uptick in 5 weeks) |
| GGM p, cases | 0.00 (boundary — constant incidence) | **0.705** (sub-exponential growth) |
| post-break change-point slope, cases | −0.0346/d (R 0.55), p = 0.0009 | **+0.0136/d (R 1.22)**, p = 0.0040 |
| MMWR trend band, cases | *Likely declining* | **Likely growing** |
| isolation occupancy | "595, 23 % below the 07-25 peak" | 595 was a one-day dip; 704/716 followed; block mean ×0.927 |
| level | ~68 cases/day | **~94 cases/day — outbreak maximum** |

**Lesson carried forward.** The prior run's error was not in its arithmetic but in weighting a gap-closing report's *deficit* as evidence *against* a reporting artifact ("a catch-up report that under-delivers by 28 % is hard to explain by pure reporting mechanics"). It is not hard to explain: the deficit simply moved to the next report. Any future run should treat **any** window whose boundary falls inside a reporting gap as contaminated, and should prefer block comparisons that straddle the whole gap — which is the method adopted in §3.2 and now standing as the governing estimator.

---

## 7. Leading indicators to watch

1. **Does the week ending 2026-08-23 come in above ~94 cases/day de-spiked?** A third consecutive growth week would push `continued_trend` back above 0.5 at +2 and drive `peak_decline` below 0.15. A reading of 85–95/day would establish the plateau. Below ~85/day would be the first real evidence for a peak — but check first whether any day in 08-17…08-23 is a gap-closing report.
2. **The suspected-case inflow and investigation-backlog series (stale since 2026-08-04 / 08-05).** These are the only ascertainment-independent channels in the repo and both have gone dark. Their return is the single most valuable new information available: a falling backlog with flat confirmations means the pipeline is clearing (mechanical decline ahead, no transmission change); a backlog still growing at ×1.20/week keeps a batch dump likely.
3. **Sitrep parse integrity.** Six of the twelve scrapes N°83–N°93 returned partial, empty or mis-assigned values (N°83 partial, N°84 wrong table, 08-07 absent, N°90–92 column swap). Watch whether the deaths/recovered columns are correctly assigned from N°94 onward; a persistent swap would silently corrupt every future death reading, and whether the GitHub mirror (`INRB-UMIE/BDBV2026-Data`, last advanced to 2026-08-11) resumes — the mirror has been the only fully-parsed channel.
4. **Isolation occupancy (570 on 08-11, range 570–716).** A sustained fall below ~500 corroborates a genuine turn; a break back above ~750 signals renewed demand consistent with `reacceleration`.
5. **Cori Rt for cases crossing below 1.05, and the death Rt reversing its 1.21 → 1.30 uptick.** Rt has now been pinned at ~1.18 for two weeks; whether it resumes falling or stalls is the cleanest single discriminator between `plateau` and `peak_decline` at +3/+4.
6. **Recoveries vs deaths (30.5/day vs 49.2/day; 1,580 unresolved, 32.0 %).** Continued convergence would mechanically decelerate the death curve without any transmission change; renewed divergence keeps death-backfill risk live and justifies the higher `reacceleration` on deaths.
7. **Uganda:** any single new confirmed case; any non-zero "active contacts under follow-up"; **whether the dashboard resumes updating at all** (21 days stale); and whether a formal end-of-outbreak declaration (eligible since 2026-08-02) is issued — which would remove Uganda from the affected-country list in a future run.

## 8. Key uncertainties

- **Is the growth read itself an artifact?** Addressed head-on in §5. The arithmetic is robust (two independent clean endpoints; survives the straddling block test), but **ascertainment cannot be checked at all this week** because the suspect-inflow and backlog series stop on 2026-08-04/05. Flat-to-rising confirmations are consistent both with more infections and with mechanical pull-through from a 14,700-strong pipeline. This is the reason `reacceleration` is held at 0.15–0.18 (cases) rather than lower.
- **Two consecutive weeks of opposite-signed error.** The 08-11 run called a decline that was a reporting deficit; a symmetric failure this week would be calling growth that is a reporting catch-up. The deficit/catch-up accounting says the hole closed within one day, but the possibility is priced by the two-sided reallocation in §3.4 and by keeping all four regimes populated.
- **The `plateau` / `continued_trend` boundary is soft** because the current growth is weak. The log-distance from +8 %/week to flat is 0.036, roughly a third of one week's noise SD (0.116). Small revisions to the anchor could reclassify the present state, and that ambiguity is reflected in keeping both regimes well inside (0,1).
- **Change-point tests evaluated at the end of a series are optimistically biased** — demonstrated concretely this week, where the post-break slope flipped from −0.0346/d to +0.0136/d on the same segment with 11 more days of data. Present change-point results should be read as "a break occurred around 2026-07-26", not as a reliable estimate of the *current* slope.
- **The deaths/recovered column swap on 08-12…08-14** is an inference, not a documented correction. It is the only coherent reading of the numbers and every conclusion is reproduced without those three days, but the underlying `634/749/777` values remain unexplained.
- **Case→death lag appears near zero here** (change points 07-26 vs 07-28; death Rt now *above* case Rt; 69.1 % CFR among resolved; death-driven confirmation; EVD onset-to-outcome ≈7.5 d). The mandated "deaths ≤ cases" ordering is applied as a coherence constraint, but the empirical lag in this outbreak is much shorter than the canonical 1–3 weeks.
- **National aggregation hides geography.** Published DRC EVD analyses show substantial between-health-zone variation in Rt; a national plateau can conceal an igniting zone. Nothing in `data/processed/` resolves health-zone detail — a principal reason `reacceleration` is never below 0.15 for DRC.
- **No licensed Bundibugyo vaccine or therapeutic**, so the ring-vaccination lever that truncated recent DRC *Zaire* outbreaks is unavailable. Declines here should be expected to be slower and plateaus longer than in vaccine-controlled EVD outbreaks.
- **Uganda's zeros are almost certainly real** (2,482 tests, 594 verified alerts, 821 completed follow-ups at the last update), but the dashboard has been static for 21 days, so a very recent event would not appear in the repo. Conversely, a static dashboard is itself only weak evidence that nothing has happened.
- **Uganda may already be formally closed.** It became eligible for an end-of-outbreak declaration on 2026-08-02; the repo shows no declaration, so it is retained as affected. If one has been issued, the Uganda rows should be read as the probability of a *post-declaration flare-up*.
- Two-decimal rounding is applied after the coherence constraints, so all identities hold exactly at the ±0.01 tolerance.

## 9. Self-check (run by `scripts/write_turning_point_forecast_2026-08-18.py`, OVERALL: PASS)

- `continued_trend + any_substantial_change = 1` at every (country, metric, horizon) — **PASS** (16/16)
- `any_substantial_change = plateau + peak_decline + reacceleration` (±0.01) — **PASS** (16/16)
- all probabilities in [0,1] and strictly interior (min 0.01, max 0.97; no 0.00 / 1.00) — **PASS**
- deaths `any_substantial_change` ≤ cases `any_substantial_change` at every horizon, per country — **PASS** (DRC 0.50/0.60/0.66/0.70 ≤ 0.55/0.65/0.70/0.73; Uganda 0.03/0.05/0.06/0.08 ≤ 0.10/0.12/0.14/0.16)
- 40 rows per country, 80 total; header matches the required schema — **PASS**
- horizon dates are the four consecutive Sundays on/after `forecast_date` (2026-08-23, 08-30, 09-06, 09-13); `days_from_anchor` = 8/15/22/29 (DRC) and 26/33/40/47 (Uganda) — **PASS**
- no monotonicity imposed across horizons — DRC cases `plateau` deliberately peaks at +3 and eases at +4 (0.21 → 0.25 → 0.28 → 0.27); `reacceleration` decays with horizon for DRC while rising for Uganda; each value is an endpoint comparison against the anchor trajectory
- every outbreak figure traces to `data/processed/`; the 2026-08-06 row is excluded as a documented extraction artifact and the 2026-08-12/13/14 death column is repaired with a documented, sensitivity-tested inference; every imported method/parameter carries a URL in §1
