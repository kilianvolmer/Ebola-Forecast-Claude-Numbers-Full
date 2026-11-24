# DRC — reported confirmed case & death numbers forecast
## Round 2026-11-24 (2026 Bundibugyo virus disease outbreak)

**Scope.** This file forecasts **reported confirmed counts only** — what the DRC national INSP
sitrep series prints on each horizon date. It is not a forecast of infections, of
under-ascertainment, of curve-shape change, or of spillover. Nothing operational, biological,
clinical or laboratory-related is used or recorded anywhere in this round.

| | |
|---|---|
| `forecast_date` | **2026-11-24** |
| Information cutoff | **2026-11-24T01:00Z** |
| `anchor_date` | **2026-11-20** (a Friday) |
| anchor, confirmed cases | **11 762** |
| anchor, confirmed deaths | **5 775** |
| horizons `+1..+4` | 2026-11-29, 2026-12-06, 2026-12-13, 2026-12-20 |
| `days_from_anchor` | 9, 16, 23, 30 |
| window lengths | **9 d** (bridging), then 7 d, 7 d, 7 d |
| CSV | `forecasts/numbers/2026-11-24_full.csv` (16 rows) |

**Headline.** The plateau held for a third week. On the anchor-aligned (Friday) grid the last
three weeks printed **446 / 438 / 464** confirmed cases — a week-on-week log change of **+0.0181**,
z = +0.07, with **25 of the record's 25** other weekly changes further from zero (§4.1, diag2 Q3).
The quasi-Poisson fits do read a decline (`r_fit = −0.006306`/day), but **the entire fitted decline
rests on the single last reported day**: dropping the most influential day in each window moves
`r_fit` to **+0.000251** (§4.2), and 2026-11-20 is a genuine outlier — +39 cases against a trailing
mean of 67.0, a relative of 0.582 when the record's 18 Fridays average 0.976 (sd 0.186). Only
**1.3% of the record's 157 comparable two-day pairs** are as low as the 2026-11-19/20 pair (§4.6,
diag2 Q7). So the fitted decline is shrunk hard, as in the last three rounds, and the central path
is **flat-to-very-slightly-declining: ≈ 439 → 435 → 431 → 431 reported cases per week**, with a
death ratio at the weighted straddle **ρ = 0.5265** giving **≈ 232 → 229 → 227 → 226 deaths per
week**. No turning point is imposed: ECDC's 2026-11-19 update puts contact follow-up **down to
81.6%** (83.1% a week earlier, 84.0% in week 44, 87.1% in October) and Africa CDC said on
2026-11-15 that the outbreak is "still not under control".

**What changed from last round.** Five parameters moved, all re-measured rather than nudged:
`LEVEL_LOGSD` 0.070 → **0.075** and `GROWTH_SD` 0.0160 → **0.0190** (the anchor day is an outlier
again and the growth-window fits disagree twice as much), `WIN_SHOCK_SD` 0.105 → **0.085**,
`K_DAY_CASES` 35 → **22** and `K_DAY_DEATHS` 80 → **60** (day-to-day over-dispersion has roughly
doubled). Net effect on the published widths is close to neutral; see §7.1.

---

## 1. Sources

### 1.1 In-repo — the only source of current-outbreak figures

| File | Use |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | **The reference series.** 182 DRC rows dated on or before the anchor, 2026-05-14 → 2026-11-20; **180** carry both cumulative metrics (2026-10-07 and 2026-10-08 are blank). Columns used: `national_cumulative_confirmed_cases`, `national_cumulative_confirmed_deaths`; `national_cumulative_recovered_cases` only for the outcome-balance diagnostic (§4.5); `national_suspected_cases_in_isolation` only for the leading-indicator test in §4.7, which came back **null** and changes nothing. |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance: the series is assembled from the INRB-UMIE/BDBV2026-Data GitHub repository (`insp_sitrep/processed/…__daily.csv`). |
| `forecasts/numbers/*_full.csv` (17 prior rounds, newest 2026-11-17) | Scored in §3. No `prior_forecasts/` mount this round, so the in-repo CSVs are the backtest material. |
| `reasoning/2026-11-17_numbers-forecast-full.md` | The prior round, used as a prior and not as a template. Its model architecture is carried forward; every parameter was re-estimated and five were changed (§4.8). |

**Anchor derivation.** The latest date on or before the cutoff on which the series reports either
cumulative metric is **2026-11-20** (cases 11 762, deaths 5 775); both metrics are present on that
row. The validator re-derives this from the raw CSV without importing the model and confirms it.
**2026-11-02 is still blank for both metrics** — three weeks on — so it is a permanent hole, not a
pending backfill; the 2026-11-03 row is a two-day increment and every rate in this round divides
by the true span, not by the number of rows.

**The anchor is four days stale** (2026-11-20 against a 2026-11-24 forecast date), one day staler
than the three-day lag of recent rounds. That is why `+1` is a **nine-day** bridging interval.

### 1.2 Web — corroboration and population-level context; never a count this forecast depends on

| Source | Published / retrieved | What it contributed |
|---|---|---|
| [ECDC — Updates for Ebola disease outbreak caused by Bundibugyo virus, Multi-country, 2026 (event 2026-EIP-00026)](https://www.ecdc.europa.eu/en/public-health-events/2026-EIP-00026) and the [2026-11-19 update](https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-11-19) | updates through 2026-11-19; retrieved 2026-11-24 | **Exact, independent confirmation of the in-repo series.** Read against each update's parenthetical data cut-off, ECDC reproduces the series row for row: cut-off **16 Nov → 11 504 / 5 630**, 14 Nov → 11 376 / 5 568, 11 Nov → 11 197 / 5 471, 10 Nov → 11 114 / 5 433, 9 Nov → 11 042 / 5 387, 8 Nov → 10 990 / 5 354, 7 Nov → 10 920 / 5 323. **All seven match the in-repo rows exactly; no disagreement this round.** ECDC's newest update (2026-11-19) stops at 16 Nov, so it reaches **four days short of the anchor** and contributes no figure the repo does not already have. Qualitative: 8 provinces (Ituri, Nord-Kivu, Sud-Kivu, Tshopo, Haut-Uélé, Bas-Uélé, Sud-Ubangi, Nord-Ubangi); **68 of 178 health zones**; **81.6% of identified contacts under follow-up**; the outbreak "likely larger than reported, given gaps in epidemiological information and limited contact follow-up"; figures "under continuous review and harmonisation". |
| [UKHSA — Outbreaks under monitoring, week 46 (week ending 15 November 2026)](https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-46-week-ending-15-november-2026) | published week of 2026-11-19 (most recent edition at the cutoff) | **11 376 confirmed cases / 5 568 confirmed deaths as of 2026-11-14 — identical to the in-repo row** — and the stated increase of **+334 cases / +181 deaths** since week 45 is exactly the in-repo 2026-11-09 → 2026-11-14 increment (11 376 − 11 042 = 334; 5 568 − 5 387 = 181). **68 health zones across 8 provinces.** It makes **no statement that the curve is declining**. |
| [WHO Disease Outbreak News, 2026-DON622](https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON622) | published 2026-10-23 | Carried for context, not for a count. Its 9 704 / 4 687 as of 2026-10-20 matches the in-repo row exactly. Population-level: "sustained, high-level transmission continues"; the outbreak is "geographically expanding"; 50 of 66 health zones had reported a case in the preceding 21 days; **79.7% of contacts seen in the last 24 hours against a 95.0% threshold**; **307 of 482 deaths (≈64%) since the previous update occurred in communities**; and — the point that matters for §6 — **"no approved vaccines or specific treatments currently exist for BVD"**. |
| [Al Jazeera — "Africa CDC says Ebola outbreak in DR Congo still not under control"](https://www.aljazeera.com/amp/news/2026/11/15/africa-cdc-says-ebola-outbreak-in-dr-congo-still-not-under-control) | published 2026-11-15 | Population-level response context only (§6). Africa CDC's director: the outbreak is still serious and **still not under control**. No count here is used. |
| [medRxiv 10.64898/2026.07.28.26359159 — "How Predictable Was the 2026 Bundibugyo Virus Disease Outbreak? A Rolling-Origin Evaluation of Short-Term Forecast Models"](https://www.medrxiv.org/content/10.64898/2026.07.28.26359159v1.full) | posted 2026-07-30; **carried forward from prior rounds, not re-fetched this round** | **Methodology only**. 55 rolling origins; the naive "mean of the last seven daily increments" baseline had the best or near-best point accuracy for cases at every horizon; the saturating **Gompertz model was excluded for the worst interval coverage of all candidates**; un-recalibrated 80% intervals decayed to 66.7 / 41.0 / 29.0% coverage at 7 / 14 / 21 days. The authors recommend **21 days as the longest routine operational horizon** — our `+4` is 30 days, which is why §9 flags it as the weakest row. |
| [CDC MMWR 75(22) — "Modeled Scenario Projections for the Ebola Disease Outbreak Caused by Bundibugyo Virus, 2026"](https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm) | published 2026-06-11; **carried forward from prior rounds, not re-fetched this round** | The existing published scenario analysis for this outbreak, consulted for context on what other forecasts assumed. Its most optimistic scenarios have been overtaken by the realised trajectory. **No parameter is taken from it.** |

Nothing operational, biological or clinical was read, retained or used from any of these sources.
Where a page mixed response detail with epidemiological summary, only the population-level summary
was taken.

### 1.3 Code — all under `reasoning/code/`, all executed

| Script | Role |
|---|---|
| `numbers_evidence_2026-11-24.py` | Evidence A–P: trailing-window rates, both weekly grids, ratio by window / by 14-day block / by trend regression, weekday relatives with their sampling error, quasi-Poisson growth fits and dispersion φ, NegBin dispersion `k`, bulk-dump scan, reporting-gap census, the "are the last days low?" test, the leave-one-day-out jackknife, the step test, lag-1 autocorrelations, the isolation column, and the scoring of all 17 prior rounds. → `numbers_evidence_2026-11-24.json` |
| `numbers_diag2_2026-11-24.py` | Round-specific checks Q1–Q8: revision/backfill audit; the ratio trend-or-oscillation test with a moving-block bootstrap; how unusual this week's moves are; mean reversion; **the 9-day bridging window measured against 153 observed 9-day spans**; the outcome balance; **the right-truncation question**; and the isolation-pool leading-indicator regression. → `numbers_diag2_2026-11-24.json` |
| `numbers_model_2026-11-24.py` | **The model.** The named `PARAMS` block, the estimator `estimate()` and the Monte Carlo `simulate()`. Imported unchanged by the generator, the backtest and the window check, so everything scored below is exactly the procedure that ships. |
| `numbers_backtest_2026-11-24.py` | Rolling-origin backtest at **19** historical pseudo-forecast dates (2026-07-14 → 2026-11-17, weekly), each replayed with the real three-day reporting lag. PARTS A, B, C, D, E, J, K. → `numbers_backtest_2026-11-24.json` |
| `numbers_windowcheck_2026-11-24.py` | Prices **38 one-parameter-at-a-time variants** against the shipped answer (§7.2). → `numbers_windowcheck_2026-11-24.json` |
| `numbers_forecast_2026-11-24.py` | **The generator.** Writes the shipped CSV and `numbers_params_2026-11-24.json`. |
| `numbers_trace_2026-11-24.py` | Prints, term by term, every arithmetic line quoted in §5, and the pro-rated score of the 2026-11-17 round. |
| `numbers_validate_2026-11-24.py` | Independent self-check: re-derives the anchor and horizons from the series without importing the model and tests every specification condition on the CSV. **278 checks, 0 failures.** |

**No value in the CSV was typed by hand.** Every figure is a marginal quantile of the simulated
joint distribution, written by the generator. Run with `python3.13` (the environment's default
`python3` is 3.11 without numpy; 3.13 has numpy 2.5.3). The generator is deterministic (seed
20261124, 200 000 paths): re-running it reproduces the CSV byte for byte.

---

## 2. Frame

- `forecast_date` = **2026-11-24**; information cutoff **2026-11-24T01:00Z**. Only series rows
  dated on or before the cutoff are loaded (`load_series(cutoff)`), and every web source cited was
  published before it (the newest is ECDC's 2026-11-19 update).
- Country = **DRC** only. 16 rows, no Uganda rows. Uganda enters nowhere in this file.
- `anchor_date` = **2026-11-20**, the latest date on or before the cutoff on which the series
  reports either cumulative metric. Anchors: **cases 11 762, deaths 5 775**.
- Horizons are the first four Sundays **strictly after** 2026-11-24: 11-29, 12-06, 12-13, 12-20.
  2026-11-20 is a **Friday**, so `days_from_anchor` = **9, 16, 23, 30**.
- `new` at `+1` covers **2026-11-21 … 2026-11-29 inclusive = 9 days** — two days longer than a
  week, containing two Saturdays and two Sundays. `new` at `+2..+4` covers the 7 days ending on
  the horizon date. `cumulative` is the reported cumulative count on the horizon date.

---

## 3. The prior round, scored, and what changed as a result

### 3.1 The 2026-11-17 round

Its `+1` horizon was **2026-11-22**, two days past the end of the current series, so it is scored
**pro-rated to the 6 of its 8 days that are now observed** (its anchor was 2026-11-14; the observed
window is 2026-11-15 … 2026-11-20). From `numbers_trace_2026-11-24.py`:

| | observed | its median × 6/8 | obs / median | in 50%? | in 90%? | percentile band |
|---|---|---|---|---|---|---|
| cases, new | **386** | 387.8 | **0.995** | yes | yes | 45th–50th |
| deaths, new | **207** | 201.8 | **1.026** | yes | yes | 50th–55th |

**Both calls were close to exact** — 0.995 and 1.026 are the best paired `+1` reading of any round
in the record. In particular the deaths fix that round made (moving ρ from 0.4993 to 0.5204 on the
level, with no imposed drift) worked: the previous round had been 7.3% low on deaths, this one was
2.6% high.

**What I changed as a result.** Nothing in the central machinery — it is working. The five
parameter moves listed in §4.8 are all re-measurements of spread or dispersion forced by the new
data, not corrections. Specifically:

1. **`LEVEL_LOGSD` back to 0.075.** The 2026-11-17 round cut it from 0.075 to 0.070 and gave an
   explicit reason: "the anchor day is no longer an outlier". This round it **is** one (§4.6), so
   the same rule reverses the cut. Applying a stated rule symmetrically is the point.
2. **`GROWTH_SD` up to 0.0190.** The six growth-window fits now disagree with sd 0.01088/day
   against 0.0054 last round — exactly double.
3. **`WIN_SHOCK_SD` down to 0.085**, paying for the much larger NegBin counting noise that the
   re-measured `K` values imply, and because the live record still reads a little too wide (§3.2).

### 3.2 All 17 prior rounds

`new`, observed ÷ published median, DRC rows only, each `new` increment scored against the
increment over its own window (the bridging interval at `+1`, 7 days at `+2..+4`), pro-rated where
the window is only partly observed (`numbers_evidence_2026-11-24.py` PART P). Pooled over the
**fully observed** windows, n = 58 per metric:

| | mean log(obs/median) | sd | cov50 | cov90 |
|---|---|---|---|---|
| cases | **+0.0062** | 0.261 | **0.621** | **0.948** |
| deaths | **+0.0281** | 0.259 | **0.586** | **0.948** |
| *nominal* | *0* | — | *0.50* | *0.90* |

**The task has been close to unbiased on cases, with intervals persistently a little too wide at
both levels.** That is the standing argument for the `WIN_SHOCK_SD` trim. The deaths bias of
+0.028 looks like a reason to lift ρ — **but it is not**, and §7.3 explains why: the backtest,
which replays the *current* procedure rather than seventeen different past ones, says the current
settings **over**-call deaths (bias −0.034), and raising `RHO_ADJ` makes that worse.

The last six scored case readings run 1.039, 0.948, 0.912, 1.012, 0.934, 0.995 — mean 0.973, i.e.
the procedure has been over-calling by ~2.7%, which is also what the backtest's plateau slice says
(−0.047). This is the main reason the central path is allowed to sit a little below the last three
weeks' mean rather than on it (§5.1).

---

## 4. What the series says

### 4.1 Cases: a third flat week

Weekly increments on the **anchor-aligned (Friday)** grid, newest first:

```
446   438   464   538   461   501   472   453   375   501   591   577
11-20 11-13 11-06 10-30 10-23 10-16 10-09 10-02 09-25 09-18 09-11 09-04
```

and on the **true-Sunday** grid the horizons live on:

```
462*  442   458   472   508   486   463   487   383   475   572   586
11-22 11-15 11-08 11-01 10-25 10-18 10-11 10-04 09-27 09-20 09-13 09-06
```
(*the newest Sunday-grid cell ends 2026-11-22, two days past the series, so it is the gap-aware
2026-11-15 → 2026-11-20 increment scaled to 7 days — shown for continuity, not used as an input.)

The headline reading: **446 after 438 after 464**. The week-on-week log change is **+0.0181** —
against a record sd of 0.255, that is **z = +0.07**, and **25 of the other 25** week-on-week changes
in the record are further from zero (diag2 Q3). Three weeks averaging 449 after two averaging 500
is a **level step of about −10% that happened in early November and is now holding**, not a trend.

Trailing-window mean daily case rates (evidence A):

| W | 5 | 7 | 9 | 10 | 12 | 14 | 18 | 21 | 24 | 28 | 35 | 42 | 56 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cases/day | 66.0 | **63.7** | 62.8 | 64.8 | 64.3 | 63.1 | 64.7 | 64.2 | 65.4 | **67.4** | 67.1 | 67.8 | 67.4 |

W = 7…21 all read **63.1–64.8**; only W = 28 and longer stand out at 67–68. Top-to-bottom spread
across the five level windows is **6.7%**, about what it was last round, and the gradient is the
same November step working through the longer windows.

### 4.2 Growth: the fit reads a decline, but it is one day deep

Interval-censored quasi-Poisson fits of log(daily rate) over the last W days (evidence E), with
last round's reading beside each:

| W | 10 | 14 | 21 | 28 | 42 | 56 |
|---|---|---|---|---|---|---|
| cases, r/day **this round** | **−0.02866** | −0.00007 | −0.00182 | −0.00923 | −0.00391 | −0.00115 |
| weekly factor | ×0.818 | ×1.000 | ×0.987 | ×0.937 | ×0.973 | ×0.992 |
| dispersion φ | **6.82** | 5.78 | 4.13 | 3.82 | 3.58 | 3.53 |
| cases, r/day *2026-11-17* | *+0.00239* | *−0.00512* | *−0.01074* | *−0.00839* | *−0.00086* | *+0.00177* |
| deaths, r/day | −0.00284 | +0.00774 | +0.00004 | −0.00344 | −0.00024 | +0.00093 |

**The W = 10 fit is an outlier, and a diagnosable one.** Its dispersion φ = 6.82 is nearly double
every other window's, and the jackknife (evidence K) says why:

| W | r (full) | jackknife range | jk sd | most influential day | r without it |
|---|---|---|---|---|---|
| 10 | −0.02866 | −0.03232 … −0.00591 | 0.00741 | **2026-11-20** | **−0.00591** |
| 14 | −0.00007 | −0.00136 … +0.01421 | 0.00389 | **2026-11-20** | +0.01421 |
| 21 | −0.00182 | −0.00220 … +0.00401 | 0.00132 | **2026-11-20** | +0.00401 |
| 28 | −0.00923 | −0.00938 … −0.00658 | 0.00052 | **2026-11-20** | −0.00658 |
| 42 | −0.00391 | −0.00398 … −0.00262 | 0.00020 | **2026-11-20** | −0.00262 |
| 56 | −0.00115 | −0.00118 … −0.00036 | 0.00011 | **2026-11-20** | −0.00036 |

The same day is the most influential observation in **all six** windows, and dropping it in each
takes the weighted `r_fit` from **−0.006306 to +0.000251** — i.e. **104% of the fitted decline is
that one day**. Last round the comparable figure was 21%; the round before, 64%.

**The step test agrees that nothing significant has happened.** The last 12 days run at **64.33
cases/day** against **66.43** over the 14 before, ratio 0.9685 (log −0.032). Under Poisson that is
z = −0.66; once the measured over-dispersion is allowed for (φ ≈ 2.5 at the window scale),
**z = −0.42** (evidence L). Not remotely significant.

### 4.3 Weekly moves still mean-revert

`numbers_diag2_2026-11-24.py` Q4 regresses each week's log change in the weekly count on the
previous week's:

| | lag-1 autocorrelation | regression slope |
|---|---|---|
| cases, weekly log change, whole record | **−0.075** | −0.075 |
| cases, last 16 weeks | **−0.275** | −0.276 |
| deaths, whole record | −0.088 | −0.087 |
| deaths, last 16 weeks | −0.081 | −0.083 |

All four are negative. A week that moves up or down is, if anything, partly undone the following
week. This is a *measured* property of the series, and it is the standing argument for shrinking
the fitted trend hard rather than extrapolating it (§5.2).

Daily-increment lag-1 autocorrelation is weakly **positive** — +0.174 / +0.085 / +0.185 for cases
over 28 / 56 / 84 days — so there is **no automatic catch-up mechanism at the daily scale** either:
a low day tends to be followed by another low day, not by a compensating high one. That cuts
*against* reading the last two days as a backlog that must be repaid, and is why §4.6's rebound
measurement is not applied.

### 4.4 Deaths: the ratio level has stopped moving

Trailing-window deaths/cases ratios at this anchor (evidence C):

| W | 7 | 10 | 14 | 21 | 28 | 35 | 42 | 56 | 84 |
|---|---|---|---|---|---|---|---|---|---|
| ρ | **0.545** | 0.528 | 0.535 | 0.532 | **0.515** | 0.528 | 0.513 | 0.510 | 0.501 |

Against last round (0.537 / 0.532 / 0.512 / 0.515 / 0.524 / 0.514 / 0.513 / 0.505 / 0.499) the
windows have barely moved: the 28-day reading actually fell (0.524 → 0.515). The blunt comparison
is **last 28 days ρ = 0.5154 against 0.5040 over the 28 before** — a move of **+2.3%**, where last
round the same comparison read **+8.4%**. The level has essentially settled.

The Friday weekly grid, newest first:

```
0.545  0.525  0.526  0.474  0.579  0.441  0.498  0.503  0.469  0.477
11-20  11-13  11-06  10-30  10-23  10-16  10-09  10-02  09-25  09-18
```

— scatter of ±0.05 with no visible slope. 14-day blocks: 0.535 / 0.498 / 0.507 / 0.501 / 0.474.

**Is it a trend?** `numbers_diag2_2026-11-24.py` Q2 regresses log(weekly ρ) on week number at six
window lengths:

| weeks | 4 | 6 | 8 | 10 | 12 | 14 |
|---|---|---|---|---|---|---|
| slope /week | +0.0416 | +0.0247 | +0.0137 | +0.0141 | +0.0099 | +0.0027 |
| se | 0.0147 | 0.0233 | 0.0129 | 0.0080 | 0.0058 | 0.0050 |
| **t** | **+2.83** | +1.06 | +1.06 | **+1.76** | **+1.70** | +0.54 |

The 4-week window reaches t = 2.83, but on **2 degrees of freedom** and with a residual sd of only
0.033 against 0.067–0.097 at every other length — it is a short, lucky-looking run of three rising
weeks (0.474 → 0.526 → 0.525 → 0.545), and the 14-week slope is +0.0027 (t = 0.54). A moving-block
bootstrap (block length 3, 20 000 resamples of the detrended weekly ratios) puts the observed
last-4-week mean of **0.5174 at the 71.6th percentile** of a **no-trend** resample — **28.4% of
no-trend resamples reach it or exceed it**. That is *weaker* evidence of a trend than last round
(17.7%).

**Conclusion carried into the model:** keep the **level** at the weighted straddle **0.5265**,
impose **no drift** (`RHO_BETA = 0`), and carry a per-path slope wide enough to bracket both a
continued rise and a reversion. The cumulative confirmed CFR for context is
5 775 / 11 762 = **0.4910**.

### 4.5 The outcome balance

Over successive 14-day blocks ending at the anchor (diag2 Q6):

| block | new cases | new deaths | new recovered | deaths/cases | recovered/cases | unresolved-pool growth |
|---|---|---|---|---|---|---|
| 11-06 → 11-20 | 884 | 473 | 321 | **0.535** | 0.363 | 10.2% |
| 10-23 → 11-06 | 1 002 | 499 | 273 | 0.498 | 0.273 | 23.0% |
| 10-09 → 10-23 | 962 | 488 | 308 | 0.507 | 0.320 | 17.3% |
| 09-25 → 10-09 | 925 | 463 | 305 | 0.501 | 0.330 | 17.0% |
| 09-11 → 09-25 | 876 | 415 | 341 | 0.474 | 0.389 | 13.7% |

The deaths share sits at 0.50–0.54 across all five blocks with the newest highest — consistent with
a ratio in the 0.50–0.54 band and with no sharp move. Recoveries reporting recovered this block
(0.273 → 0.363), which shrinks the unresolved pool's growth; that is a recoveries-reporting effect
and carries no implication for the death ratio.

### 4.6 The decisive diagnostic this round: are the last two days real?

Daily relatives (a day's increment ÷ its own trailing 7-day mean), last six days (diag2 Q7):

| date | dow | cases rel | deaths rel |
|---|---|---|---|
| 2026-11-15 | Sun | 0.860 | 0.714 |
| 2026-11-16 | Mon | 1.140 | 1.084 |
| 2026-11-17 | Tue | **1.652** | 1.383 |
| 2026-11-18 | Wed | 0.940 | 1.057 |
| 2026-11-19 | Thu | **0.623** | 1.061 |
| **2026-11-20** | **Fri** | **0.582** | **0.652** |

Over 90 days a day's increment averages **0.993** of its prior 7-day mean (sd 0.226), and the
record's **18 Fridays average 0.976 (sd 0.186)** — so the anchor day sits at **z = −2.1 for a
Friday**. Taken as a pair, 2026-11-19/20 run at **0.612** of their own trailing base, and only
**1.3% of the record's 157 comparable day-pairs** are that low or lower.

**What followed comparable dips?** In the **5** comparable episodes the next 7 days ran at
**1.278×** the pre-dip base, against **1.124×** for all 157 pairs — a **≈14% rebound**. If that
were applied, every median in the CSV would rise by about 14% (§7.2).

**It is not applied.** `DIP_REBOUND_ADJ = 1.000`. Three reasons:

1. **n = 5**, with a per-episode sd of 0.772, so the standard error on 1.278 is 0.345 and the
   excess over 1.124 is **0.45 standard errors** — nothing.
2. **The daily lag-1 autocorrelation is positive** (+0.17 over 28 days, §4.3). In this series a low
   day predicts another low day. There is no measured catch-up mechanism to repay a backlog.
3. **The level estimator is already robust to it.** `L0` is a blend of five trailing *means*; the
   7-day window that contains both low days also contains the +109 of 2026-11-17, and it reads
   63.7/day against the 28-day window's 67.4. One low day cannot move a mean of seven far. What the
   dip *does* distort is the time-weighted growth fit — and that is handled by the 0.65 shrinkage,
   which discards 65% of it.

The honest statement is that this is the **largest single source of unpriced uncertainty in the
round**, and it is carried as *width* (the reverted `LEVEL_LOGSD` and the widened `GROWTH_SD`)
rather than as a shift in the centre.

### 4.7 The isolation column: a leading indicator that is not one

`national_suspected_cases_in_isolation` jumped from a ~1 000 plateau to 1 676 on 2026-11-11 and has
since run 1 538 / 1 055 / 1 681 / 1 681 / 1 743 / 1 743 / 1 722 / 2 079 / 2 036 — a **7-day mean of
1 812 against 1 125 the week before and 1 022 the fortnight before**, a 61% week-on-week rise. On
its face that is a strong upward signal for confirmed cases ahead.

**It is not.** diag2 Q8 regresses log(forward 7-day case rate ÷ trailing 7-day case rate) on
log(isolation 7-day mean ÷ prior 7-day mean) across the whole record (n = 153 overlapping daily
windows): **slope −0.027, se 0.106, t = −0.25, correlation −0.021**. There is no relationship in
either direction, and the regression's own point prediction for the current 1.610 ratio is
**×1.018** — indistinguishable from no change. Six consecutive-day repeats in the column
(1 681/1 681, 1 743/1 743) also suggest carry-forward rather than fresh measurement.

**Conclusion:** recorded, measured, and deliberately **not used**. No parameter moves on it. Had it
been used naively it would have pushed the whole forecast up by a large and unjustified margin.

### 4.8 Reporting artefacts checked, and what each one did to the model

- **Revisions: still none.** The implied anchor of every prior round (its `+1` cumulative median
  minus its `+1` new median) equals the current series value at that date in **32 of 34** cases
  (diag2 Q1). The two mismatches are both the 2026-08-11 round, whose implied anchor 4 209 / 1 916
  is the series' 2026-08-07 row while it labelled its anchor 2026-08-08 — a labelling slip in that
  round, not a revision. **The series has never been revised.** This matters: it means a low
  printed day stays low, and a 9-day bridge is a 9-day bridge.
- **Blanks are not always backfilled.** 2026-11-02 is still blank for both metrics three weeks on,
  so `MISS_PROB` is held at 0.05 rather than cut. There are **zero** deaths-only blanks in the
  191-day span, so `DEATH_ONLY_MISS_PROB` stays at its token 0.010.
- **Reporting gaps** (evidence H). 11 of the 191 days in the span are unreported for both metrics;
  **one** of them falls in the last 30 days (Monday 2026-11-02). Sundays carry a report on **26 of
  27** occasions and on **12 of the last 12** — which is why the horizon dates themselves are
  rarely at risk.
- **The 9-day bridging window** (diag2 Q5). Rather than trust the weekday profile, I measured it:
  across the record there are **153** observed 9-day spans, and they average **1.2813×** their own
  trailing 7-day span with sd 0.089 — against the naive 9/7 = **1.2857**. The naive ratio is right
  to within 0.3%. The weekday profile itself remains undetectable: cases spread sd **0.0649 against
  a per-cell sampling se of 0.0850**, deaths **0.0448 against 0.0805** (evidence D) — the fifth
  round running. Shrunk to a quarter, the profile makes the 9-day bridge ×1.2874 of a week instead
  of ×1.2857, i.e. **+0.13%**. It is worth essentially nothing (§7.2) and is kept only for
  continuity.
- **Bulk reclassification: one event in the usable record** (evidence G), 2026-07-22 (+369 cases in
  a day against a 65.6/day trailing mean, within-step death share 0.64). **121 dump-free days have
  followed**, so the hazard is cut slightly to 0.0030/day but not to zero — ECDC still describes
  DRC's figures as "under continuous review and harmonisation" (2026-11-19). (The scan also flags
  2026-05-28, +85 against a trailing mean of 8.7 — the opening fortnight, when any ramp trips a
  ratio test; it is not used.)
- **Over-dispersion has roughly doubled.** NegBin daily `k` (evidence F) now measures **14.6 / 20.6
  / 21.6 / 20.3 / 26.4** for cases over 14 / 21 / 28 / 35 / 56 days (it read 69.8 / 40.5 / 34.3 /
  35.3 / 29.9 last round) and **39.4 / 44.9 / 71.5 / 69.5 / 55.8** for deaths. The +109 of
  2026-11-17 next to the +39 of 2026-11-20 is what that number is describing.

### 4.9 Parameter changes from the 2026-11-17 round

| Parameter | Last round | This round | Why |
|---|---|---|---|
| `LEVEL_WEIGHTS` | equal `{7,10,14,21,28}` | **unchanged** | Backtest PART D now supports it on **both** regime slices (§5.3) — the first round where it is not a compromise. |
| `GROWTH_WEIGHTS` | `{10:.10,14:.15,21:.20,28:.25,42:.15,56:.15}` | **unchanged** | Deliberately not re-tuned to exclude the outlying W = 10 fit; doing so would move the `+4` case median by only +2.6% (§7.2) and would be fitting the weights to one round's noise. |
| `GROWTH_PERSISTENCE_WEIGHT` | 0.65 | **0.65** | Held for a fourth round. The backtest's two regime slices point in opposite directions and 0.65 sits between them; relWIS is flat from 0.65 to 0.80 (§5.2). |
| `GROWTH_DROP_MAX_INFLUENCE` | False | **False** | Re-priced and still rejected (§5.4) — but it is worth far more this round (+6.7% at `+4` against +0.9%), so it is the second-largest priced exposure. |
| `RHO_WEIGHTS` | `{7:.25,14:.25,28:.30,56:.20}` | **unchanged** | The straddle reads 0.5265; alternatives move the deaths medians by ≤3.7% (§7.2). |
| `RHO_ADJ` | 1.000 | **1.000** | Backtest PART E: 1.015 takes the deaths bias from −0.034 to −0.049 (§7.3). |
| `RHO_BETA` | 0.000 | **0.000** | No drift. §4.4: only the 4-week window (2 df) reaches t > 2, and the bootstrap puts the recent level at the 71.6th percentile of a no-trend resample. |
| `RHO_SLOPE_SD` | 0.022 | **0.022** | Held. The 10-week slope estimate is +0.0141/wk with se 0.0080, so 0.022 is ≈2.7× that se. At `+4` it spans ρ ×0.86…×1.16 = 0.45…0.61, covering the record's full 14-day-block range (0.474…0.535). |
| `RHO_EPS_SD` | 0.020 | **0.020** | Measured detrended weekly-ratio log-sd is 0.067–0.087 at 6–12 weeks; NegBin counting noise at the new `K` values already supplies ≈0.082, so almost nothing independent is identified. |
| `WEEKDAY_SHRINK` | 0.25 | **0.25** | No weekday signal detectable for a fifth round, and the 153 observed 9-day spans say the naive 9/7 is right to 0.3% (§4.8). |
| `LEVEL_LOGSD` | 0.070 | **0.075** | **REVERTED** by the prior round's own stated rule: the anchor day is an outlier again (z = −2.1 for a Friday). |
| `GROWTH_SD` | 0.0160 | **0.0190** | The six window fits' sd has **doubled** to 0.01088/day. 0.0190 is 1.75× that and 5.2× the sd with the outlying W = 10 fit removed (0.00363) — it straddles the two readings. |
| `WIN_SHOCK_SD` | 0.105 | **0.085** | Trimmed to pay for the larger counting noise below, and because the live record still reads cov50 0.62 / 0.59 and cov90 0.95 / 0.95 against 0.50 / 0.90. Backtest PART C picks 0.085 over 0.075 on deaths cov90 (0.894 vs 0.879). |
| `K_DAY_CASES` | 35 | **22** | Measured 14.6 / 20.6 / 21.6 / 20.3 / 26.4; the 21–56 day readings average 22.2. |
| `K_DAY_DEATHS` | 80 | **60** | Measured 39.4 / 44.9 / 71.5 / 69.5 / 55.8; the 21–56 day readings average 60.4. |
| `DUMP_HAZARD` | 0.0031 | **0.0030** | Six more dump-free days (121 since 2026-07-22). |
| `DIP_REBOUND_ADJ` | — | **1.000 (new, off)** | New named knob so §4.6's measurement is explicit and priced rather than silently ignored. |

---

## 5. Method, and every judgment call in it

A Monte Carlo over the four reported increments, **200 000 paths, seed 20261124**
(`numbers_model_2026-11-24.py` + `numbers_forecast_2026-11-24.py`). Every parameter is a named
entry in `PARAMS` with its evidence beside it, echoed to `numbers_params_2026-11-24.json`.

### 5.1 Central level, growth and death ratio — the arithmetic

All lines below are printed term by term by `numbers_trace_2026-11-24.py`.

**Growth.** `r_fit` is the weighted mean of the six quasi-Poisson fits of §4.2:

```
r_fit = 0.10(-0.028659) + 0.15(-0.000070) + 0.20(-0.001822)
      + 0.25(-0.009228) + 0.15(-0.003907) + 0.15(-0.001148)
      = -0.002865908 - 0.000010442 - 0.000364426
        - 0.002306956 - 0.000586087 - 0.000172230
      = -0.006306048 /day            (weekly x0.95682)
```

Shrunk toward the naive persistence baseline (r = 0):

```
r0 = (1 - GROWTH_PERSISTENCE_WEIGHT) x r_fit = 0.35 x (-0.006306048)
   = -0.002207117 /day              (weekly x0.98467)
```

**Level.** Each trailing-window mean daily rate is re-centred from its own midpoint (W/2 days
before the anchor) to the anchor at `r0`, then averaged with equal weights:

| window | raw rate | ×exp(r0·W/2) | re-centred | weight | contribution |
|---|---|---|---|---|---|
| 7 d | 63.7143 | 0.992305 | 63.2240 | 0.20 | 12.64480 |
| 10 d | 64.8000 | 0.989025 | 64.0888 | 0.20 | 12.81777 |
| 14 d | 63.1429 | 0.984669 | 62.1748 | 0.20 | 12.43496 |
| 21 d | 64.1905 | 0.977092 | 62.7200 | 0.20 | 12.54400 |
| 28 d | 67.3571 | 0.969573 | 65.3077 | 0.20 | 13.06153 |

```
L0 = 12.64480 + 12.81777 + 12.43496 + 12.54400 + 13.06153
   = 63.50305 cases/day            ( = 444.52 per week )
```

That is **0.9967× the last observed Friday week (446)** and **0.9893× the mean of the last three
(449.3)** — the blend sits essentially on the three flat recent weeks, with the longer windows
pulling it up just enough to offset the negative drift. Sitting ~1% below the recent mean is
deliberate and is what §3.2's measured over-calling (plateau bias −0.047) supports.

**Death ratio.**

```
rho = 0.25(0.544843) + 0.25(0.535068) + 0.30(0.515376) + 0.20(0.509674)
    = 0.136211 + 0.133767 + 0.154613 + 0.101935
    = 0.526525      (x RHO_ADJ = 1.000)

rho x L0 = 0.526525 x 63.50305 = 33.436 deaths/day  ( = 234.1 per week )
```

0.5265 sits **47% of the way** from the 56-day low (0.5097) to the 7-day high (0.5448), and **3.4%
below the last observed Friday week's realised ratio (0.5448)**. It is the straddle, not an
extrapolation of the newest week.

**The `+1` bridging window, day by day.** The nine days 2026-11-21 … 2026-11-29 each carry
`exp(r0 · cumdamp(t)) × weekday_relative`:

```
Sat 11-21  0.997821 x 0.9936 = 0.991439      Thu 11-26  0.987714 x 0.9809 = 0.968809
Sun 11-22  0.995696 x 1.0181 = 1.013721      Fri 11-27  0.985841 x 0.9782 = 0.964368
Mon 11-23  0.993624 x 1.0062 = 0.999802      Sat 11-28  0.984015 x 0.9936 = 0.977721
Tue 11-24  0.991605 x 1.0057 = 0.997245      Sun 11-29  0.982234 x 1.0181 = 1.000015
Wed 11-25  0.989635 x 1.0173 = 1.006766
                                             sum = 8.9199
L0 x 8.9199 = 63.50305 x 8.9199 = 566.4 expected cases     (naive 9/7 of a week: 571.5)
```

The shipped `+1` case median is **564**, i.e. 564 / 63.503 = **8.881 days' worth** — the small gap
between the deterministic 8.920 and 8.881 is the median-vs-mean of the multiplicative noise, not a
separate adjustment.

**The published medians and the weekly rate they imply:**

| | `+1` (9 d) | `+2` | `+3` | `+4` |
|---|---|---|---|---|
| cases, new, median | **564** | **435** | **431** | **431** |
| …as a per-7-day rate | 438.7 | 435 | 431 | 431 |
| deaths, new, median | **298** | **229** | **227** | **226** |
| …as a per-7-day rate | 231.8 | 229 | 227 | 226 |
| implied ρ | 0.528 | 0.526 | 0.527 | 0.524 |

The median weekly rate falls **438.7 → 435 → 431 → 431**, i.e. week-on-week factors of **0.992,
0.991, 1.000**. `r0` on its own would give ×0.985 per week; the damping (0.85/week) shrinks that to
nothing by `+4`, which is why the published path flattens rather than compounding downward. Against
the last three observed weeks (446 / 438 / 464, mean 449.3) the `+2` median of 435 is **3.2%
lower** and `+4` is **4.1% lower**.

### 5.2 Why `GROWTH_PERSISTENCE_WEIGHT` is held at 0.65

From the backtest (`numbers_backtest_2026-11-24.py` PART B; 19 weekly origins 2026-07-14 →
2026-11-17, each replayed with the real 3-day reporting lag, 66 scored `new` points per metric, of
which 38 come from the plateau origins on/after 2026-09-01):

| persistence weight | 0.35 | 0.50 | **0.65** | 0.80 | 1.00 |
|---|---|---|---|---|---|
| cases bias, **all origins** | −0.0779 | −0.0575 | **−0.0380** | −0.0178 | +0.0080 |
| cases bias, **plateau origins** | −0.0347 | −0.0403 | **−0.0466** | −0.0519 | −0.0604 |
| cases relWIS, all origins | 0.1581 | 0.1540 | **0.1514** | 0.1510 | 0.1558 |
| cases relWIS, plateau | 0.1115 | 0.1057 | **0.1011** | 0.0980 | 0.0958 |
| cases cov50, plateau | 0.632 | 0.658 | **0.737** | 0.763 | 0.842 |
| deaths bias, all origins | −0.0765 | −0.0556 | **−0.0341** | −0.0117 | +0.0152 |

Four reasons to hold at 0.65:

1. **The two slices point in opposite directions and 0.65 is between them.** All-origin bias
   crosses zero at ≈0.87 (it is dominated by the July–August growth-phase origins, where `r_fit`
   was *positive* and extrapolating it over-shot). Plateau bias is monotone and **never crosses
   zero** — it only gets worse as the knob rises. Taking either slice's preference literally would
   mean 0.87 or 0.35; 0.65 is the honest middle, and neither reading is statistically strong (the
   plateau bias's standard error is ≈0.076, from 38 points over ~5 effectively independent
   episodes with a per-point log-error sd of ≈0.17, so −0.047 is **0.6 SE from zero**).
2. **Plateau coverage says do not go higher.** cov50 is already 0.737 against a nominal 0.50 at
   0.65, and 0.842 at 1.00. relWIS improves toward 1.00 on both slices but it buys that with
   intervals that swallow everything.
3. **The series itself says shrink.** §4.3: weekly log changes have lag-1 autocorrelation −0.275
   over the last 16 weeks. Extrapolating a fitted weekly trend is, in this series, at best
   uninformative — and this round the trend to be extrapolated is one day deep (§4.2).
4. **It is not the dominant lever.** Across the full 0.35 → 1.00 range it moves the `+4` new-case
   median by 11.4% (409 to 458) and the `+4` cumulative median by 1.2% (§7.2).

### 5.3 Why `LEVEL_WEIGHTS` stays on the equal five-window blend

For the first time in several rounds this needs no special pleading. `numbers_backtest_2026-11-24.py`
PART D, cases/new:

| variant | all relWIS | all bias | plateau relWIS | plateau bias | decline relWIS | decline cov50 |
|---|---|---|---|---|---|---|
| **equal5 (shipped)** | **0.1512** | −0.038 | **0.1011** | −0.047 | **0.2197** | 0.429 |
| pure 7 d | 0.1511 | −0.040 | 0.1109 | −0.032 | 0.2057 | 0.571 |
| equal6 (+42 d) | 0.1517 | −0.035 | 0.1005 | −0.054 | 0.2212 | 0.464 |
| long-lean 14/21/28 | 0.1529 | −0.035 | 0.0994 | −0.053 | 0.2255 | 0.393 |
| pure 28 d | 0.1591 | −0.029 | 0.1011 | −0.062 | 0.2378 | 0.429 |

Equal5 is within 0.0001 of the best on all-origin relWIS, within 0.002 of the best on plateau
relWIS, and second only to pure 7 d on decline relWIS while beating **every long-window variant on
every slice**. Pure 7 d is its only real rival: it is better through a turn (decline relWIS 0.2057,
cov50 0.571) and clearly worse on the plateau we are actually in (0.1109 vs 0.1011) — it is the
noisy estimator that earlier rounds rejected, and nothing has changed that. What *has* changed is
that the long-window preference this task fought in earlier rounds has disappeared, because the
level step of early November has now worked through the 28-day window, so the long windows are no
longer pricing in a level the series has left. At this anchor pure 28 d still reads 67.4 cases/day
(472/week) against the three recent weeks' 449, and the window check (§7.2) prices that at +3.0% on
the `+4` case median. Equal5 reads 444.5/week. Held.

### 5.4 The robustness variant that was tested and rejected again

`GROWTH_DROP_MAX_INFLUENCE` refits each growth window with its most influential day removed. It
gives `r_fit = +0.000251`/day instead of −0.006306, `r0 = +0.0000878` and a central path about
**3.0% higher at `+1` and 6.7% higher at `+4`** (§7.2) — by far its largest influence in any round.

The backtest declines it again (`numbers_backtest_2026-11-24.py` PART J, cases/new):

| | all-origin relWIS | all-origin relMAE | plateau relWIS | plateau bias |
|---|---|---|---|---|
| shipped (full-window fits) | **0.1514** | **0.1852** | **0.1011** | −0.0466 |
| drop most influential day | 0.1576 | 0.1960 | 0.1070 | −0.0556 |

Worse on every criterion and both regimes. Removing the extreme observation at *every* origin
discards real signal along with real noise. The decision is the same as the last four rounds, but
this round it is the **second-largest exposure in the forecast** and the reader should know that if
2026-11-20 turns out to be a reporting hiccup, this forecast will run ~3% low at `+1`.

### 5.5 The stochastic structure

Per path, drawn once per path unless stated:

1. **Level** multiplier `lognormal(0, LEVEL_LOGSD = 0.075)` — the sampling error of a weekly mean,
   the disagreement among the five window estimators (re-centred spread 62.17…65.31, sd 1.22 =
   1.9% of `L0`), and this round the extra uncertainty from an outlying anchor day.
2. **Growth** `r ~ r0 + GROWTH_SD·t₅`, `GROWTH_SD = 0.0190`/day, Student-t(5) rescaled to unit
   variance (clipped at ±0.12/day, which binds on 0 of 200 000 paths). That is 1.75× the sd of the
   six window fits, giving a 90% interval of **×0.80 … ×1.21** on the weekly factor.
3. **Damping** `DAMP = 0.85`/week: the drawn rate is multiplied by 0.85 each week, applied
   **symmetrically**, so a drawn rebound damps exactly as a drawn decline does. Deceleration is
   applied to the *rate*, never imposed on the *level* — the published rolling-origin evaluation
   excluded the saturating Gompertz curve for the worst interval coverage of every candidate at
   every horizon, so no saturating curve is used.
4. **Random walk** on log-intensity, `RW_SD = 0.0145`/day — correlated drift that a single growth
   rate cannot represent. It is the structural counterpart of the staggered provincial epidemics
   (68 health zones across 8 provinces).
5. **Regime shift**, one `lognormal(0, 0.050)` per path shared by all four windows and both
   metrics — a persistent step in reporting or ascertainment.
6. **Window reporting shock**, one `lognormal(0, WIN_SHOCK_SD = 0.085)` per window, **shared by
   cases and deaths** (they come out of the same sitrep), drawn independently across windows.
7. **Weekday relatives**, shrunk to 0.25 of measured — the only component that treats the 9-day
   `+1` window as anything other than 9/7 of a week, and worth +0.13%.
8. **Missed horizon report**, `MISS_PROB = 0.05` per horizon date, 25% of misses lasting two days;
   plus `DEATH_ONLY_MISS_PROB = 0.010`. Missed counts are **re-allocated to the following window**,
   not destroyed.
9. **Counting noise**: window total ~ NegBin(mean, k = `K_DAY_CASES`(22) × n_days) for cases.
10. **Deaths**: `mean_d = rho_path × (case intensity lagged 1 day) × the same window shock ×
    dev^0.85`, where `dev` is the realised case count over its own mean, then drawn NegBin with
    `K_DAY_DEATHS = 60`. `DEATH_CASE_NOISE_SHARE = 0.85` is what makes deaths **track the realised
    noisy case count** rather than carry independent noise. The ratio itself carries
    `RHO_BETA = 0`, a per-path slope `RHO_SLOPE_SD = 0.022`/week (t(5), both signs) and per-window
    noise `RHO_EPS_SD = 0.020`, clipped to [0.25, 0.75].
11. **Bulk reclassification hazard** `DUMP_HAZARD = 0.0030`/day, median size 250 extra cases,
    log-sd 0.55, 60% of them deaths.

### 5.6 Dependence between horizons

The four intervals are **not independent**. Each path draws one level multiplier, one regime shift,
one growth rate, one ratio slope and one continuous random walk, and the growth rate persists
(damped) across all four weeks. Measured on the shipped simulation, the Spearman rank correlation
of `new` cases between horizons is

```
        +1      +2      +3      +4
 +1   1.000   0.475   0.504   0.504
 +2   0.475   1.000   0.679   0.718
 +3   0.504   0.679   1.000   0.780
 +4   0.504   0.718   0.780   1.000
```

`+1` is the least correlated with the rest because the independent window shock dominates over nine
days while the persistent growth rate has barely had time to act; by `+3`/`+4` the compounding
growth term dominates and the correlation reaches 0.78. (All three figures are higher than last
round's 0.37 / 0.59 / 0.71 because `WIN_SHOCK_SD` was trimmed while `GROWTH_SD` was widened, so the
persistent components carry relatively more of the variance.) Within a window, cases and deaths
correlate **0.878 → 0.944** across `+1` → `+4`, because they share the window shock and deaths
track the realised case count.

Cumulative is accumulated **on each path** (`cum = anchor + cumsum(new)`) and only then quantiled,
so quantiles are never added across horizons. The gap is visible and is reported by the generator:
anchor plus the sum of the four published `new` medians is **13 623** for cases while the published
`+4` cumulative median is **13 648** (+25); for deaths **6 755** against **6 769** (+14). Only at
`+1` does `cumulative = anchor + new` hold quantile-by-quantile; the generator re-asserts that
identity exactly after rounding and the validator confirms it at all 19 quantiles for both metrics.

---

## 6. Intervention effects inside the forecast window

The task asks which intervention effects the evidence supports within 2026-11-21 … 2026-12-20.
**None that would bend the reported-count curve inside four weeks**, on population-level evidence:

- **Pharmaceutical.** WHO's Disease Outbreak News for this event states plainly that **"no approved
  vaccines or specific treatments currently exist for BVD"** (2026-DON622, 2026-10-23). The
  licensed Ebola vaccine and therapeutics are for a different *Orthoebolavirus* species. There is
  therefore no licensed-product rollout that could plausibly change *reported confirmed counts* in
  this window, and none is modelled. (Nothing about any investigational product, its handling or
  its administration is read, retained or used here; only the population-level fact that no
  licensed option exists.)
- **Non-pharmaceutical.** The measurable indicators are moving the **wrong** way. Contact follow-up
  coverage: 87.1% (October) → 84.0% (UKHSA week 44) → 83.1% (ECDC 2026-11-16) → **81.6% (ECDC
  2026-11-19)**, against WHO's stated 95% operational target. Geographic footprint is flat at **68
  of 178 health zones across 8 provinces** for a second week, which is the one indicator that has
  stopped deteriorating. Africa CDC said on 2026-11-15 that the outbreak is **still not under
  control**.
- **Surveillance/ascertainment.** The only candidate for a *reporting-side* shift is the isolation
  pool's 61% jump (§4.7), which could mark a broader case-finding effort. Measured against the
  record it predicts nothing (t = −0.25), so it is carried only inside the generic
  `REGIME_SHIFT_SD = 0.050` term, not as a directional effect.

Accordingly **no turning point is imposed**. The model's only deceleration is the symmetric damping
of the *drawn growth rate* toward zero, which pulls a drawn rebound down exactly as hard as it pulls
a drawn decline up.

---

## 7. Uncertainty: how wide, and why it widens

### 7.1 The published widths

| row | median | 50% width / median | 90% width / median | lo90 … hi90 |
|---|---|---|---|---|
| cases new `+1` (9 d) | 564 | 0.243 | 0.629 | 419 … 774 |
| cases new `+2` | 435 | 0.354 | 0.949 | 278 … 691 |
| cases new `+3` | 431 | 0.439 | 1.216 | 244 … 768 |
| cases new `+4` | 431 | 0.517 | 1.455 | 221 … 848 |
| deaths new `+1` (9 d) | 298 | 0.245 | 0.634 | 221 … 410 |
| deaths new `+2` | 229 | 0.349 | 0.943 | 147 … 363 |
| deaths new `+3` | 227 | 0.441 | 1.216 | 128 … 404 |
| deaths new `+4` | 226 | 0.527 | 1.469 | 114 … 446 |
| cases cumulative `+4` | 13 648 | 0.045 | 0.121 | 13 019 … 14 668 |
| deaths cumulative `+4` | 6 769 | 0.047 | 0.126 | 6 443 … 7 298 |

**How the width changes across horizons, and why.**

- At **`+1`** the dominant terms are the independent window shock (`WIN_SHOCK_SD = 0.085`), the
  level multiplier (0.075) and the counting noise; the growth draw has had only nine days to act,
  so it contributes little. The 90% width is 0.63 of the median. Note this is a **nine-day**
  window: the extra two days *raise the median by ~29%* but barely change the *relative* width,
  because the noise terms are multiplicative. If anything the longer bridge narrows the relative
  width slightly, since counting noise averages over more days.
- From **`+2` to `+4`** the drawn growth rate compounds. A path at the 5th percentile of the growth
  draw runs at ×0.80 per week and one at the 95th at ×1.21; undamped, three further weeks of that
  would span a factor of ≈3.5, and the damping (0.85/week) is what pulls the realised spread back
  to the published 1.46 / 0.95 ≈ 1.5 widening from `+2` to `+4`.
- **Cumulative widths are far narrower in relative terms** (0.03 → 0.12 of the median) because the
  anchor — 11 762 cases and 5 775 deaths already banked — dominates. By `+4` the four new
  increments are only ~14% of the cumulative case total.
- **Deaths are very slightly wider than cases at every horizon** (0.527 vs 0.517 at `+4`) because
  they carry the ratio slope and ratio noise on top of everything cases carry, partly offset by
  their lower over-dispersion (`k` 60 vs 22 per day).

Against last round the `+1` width is almost unchanged (0.629 vs **0.615** of the median for cases)
but `+4` is **materially wider** (1.455 vs **1.242**), and `+2`/`+3` likewise (0.949 vs 0.840;
1.216 vs 1.054). That is deliberate and is almost entirely `GROWTH_SD` 0.0160 → 0.0190: at `+1` the
growth draw has had nine days to act and the trimmed `WIN_SHOCK_SD` cancels it, but by `+4` it has
compounded over thirty days and dominates. Given that the growth-window fits now disagree twice as
much as a week ago and the fitted trend rests on a single observation (§4.2), a wider far horizon
is the correct response, not an accident of re-tuning.

### 7.2 Every judgment call, priced (`numbers_windowcheck_2026-11-24.py`, 38 variants)

% change in the published medians against the shipped answer:

| variant | c `+1` | c `+4` | d `+1` | d `+4` | cum c `+4` |
|---|---|---|---|---|---|
| **`DIP_REBOUND_ADJ` = 1.14 (§4.6 at face value)** | **+14.0** | **+14.2** | **+14.1** | **+14.2** | **+1.9** |
| `DIP_REBOUND_ADJ` = 1.07 (half) | +7.1 | +7.2 | +7.4 | +7.1 | +1.0 |
| **`GROWTH_DROP_MAX_INFLUENCE` = True** | **+3.0** | **+6.7** | **+3.0** | **+6.7** | **+0.7** |
| `GROWTH_PERSISTENCE_WEIGHT` = 1.00 (flat) | +3.0 | +6.5 | +2.7 | +6.7 | +0.6 |
| `GROWTH_PERSISTENCE_WEIGHT` = 0.35 | −2.3 | −4.9 | −2.0 | −4.9 | −0.5 |
| `GROWTH_PERSISTENCE_WEIGHT` = 0.80 / 0.50 | +1.2 / −1.1 | +3.0 / −2.3 | +1.3 / −1.0 | +2.7 / −2.2 | +0.3 / −0.3 |
| `LEVEL_WEIGHTS` pure 28 d | +2.8 | +3.0 | +3.0 | +3.1 | +0.4 |
| `GROWTH_WEIGHTS` drop W = 10 | +1.2 | +2.6 | +1.0 | +2.7 | +0.3 |
| `RHO_WEIGHTS` 7 d only | 0.0 | 0.0 | +3.7 | +3.6 | 0.0 |
| `RHO_BETA` = +0.0141/wk (the 10-week slope) | +0.2 | 0.0 | +1.0 | **+5.3** | 0.0 |
| `RHO_ADJ` = 1.015 | +0.2 | 0.0 | +1.7 | +1.8 | 0.0 |
| `RHO_WEIGHTS` 28 d only / long-lean | +0.2 | 0.0 | −2.0 / −1.7 | −1.8 | 0.0 |
| `DAMP` = 1.00 / 0.70 | 0.0 / +0.2 | −1.2 / +1.2 | 0.0 / +0.3 | −0.9 / +1.3 | −0.1 / +0.1 |
| `DUMP_HAZARD` = 0 / 0.006 | −0.5 / +0.7 | −0.7 / +0.9 | −0.7 / +0.7 | −0.9 / +0.9 | −0.2 / +0.2 |
| `MISS_PROB` = 0 / 0.10 | +0.7 / −0.5 | −0.7 / +1.2 | 0.0 | +0.4 / 0.0 | ±0.0 |
| `LEVEL_WEIGHTS` pure 7 d / long-lean | −0.4 / +0.4 | −0.2 / +0.2 | −0.3 / +0.3 | −0.4 / +0.4 | −0.1 / +0.0 |
| `WEEKDAY_SHRINK` = 0 / 1.00 | 0.0 / +0.5 | +0.2 / +0.5 | +0.3 / −0.3 | 0.0 / +0.4 | ±0.0 |
| all 12 pure-width knobs (`LEVEL_LOGSD`, `GROWTH_SD`, `WIN_SHOCK_SD`, `RW_SD`, `REGIME_SHIFT_SD`, `K_*`, `RHO_SLOPE_SD`, `RHO_EPS_SD`, `DEATH_CASE_NOISE_SHARE`) | ≤ ±0.4 | ≤ ±0.5 | ≤ ±0.4 | ≤ ±0.5 | ≤ ±0.01 |

**Reading this table.** The forecast's centre is governed by three decisions, in order:
(1) not applying the dip rebound (§4.6), (2) not dropping the most influential day (§5.4), and
(3) the shrinkage weight (§5.2). All three point the same way — **if 2026-11-20 is a reporting
artefact rather than a real low, this forecast is 3–14% too low.** They are not applied because the
evidence for each is 0.45 SE, backtest-negative, and 0.6 SE respectively. Everything else in the
model moves the answer by less than 4%, and the entire width block is centre-neutral by
construction.

### 7.3 Why the deaths ratio was *not* lifted despite the live record

The live record (§3.2) reads a deaths bias of **+0.028** against a cases bias of +0.006 — a
ratio-specific shortfall of ~2.2%, which naively argues for `RHO_ADJ ≈ 1.02`. The backtest says the
opposite (`numbers_backtest_2026-11-24.py` PART E, deaths/new, 66 points):

| `RHO_ADJ` | 0.985 | **1.000** | 1.015 | 1.030 |
|---|---|---|---|---|
| deaths bias | −0.018 | **−0.034** | −0.049 | −0.063 |
| deaths cov50 | 0.530 | **0.500** | 0.500 | 0.500 |
| deaths relWIS | 0.1820 | **0.1807** | 0.1798 | 0.1795 |

The two disagree because the live record scores **seventeen different past procedures**, most of
them with a ρ level well below today's 0.5265, while the backtest replays **this** procedure at
every origin. The backtest is the right instrument for a parameter question, and it says the
current settings already over-call deaths slightly. `RHO_ADJ` stays at 1.000, and deaths cov50 at
0.500 against a nominal 0.50 is the single best-calibrated number in the round.

---

## 8. Backtest calibration of the shipped set

`numbers_backtest_2026-11-24.py` PART A, 19 weekly origins, 66 scored `new` points per metric:

| | bias | relMAE | relWIS | cov50 | cov90 |
|---|---|---|---|---|---|
| cases, all | −0.038 | 0.185 | 0.151 | **0.606** | **0.909** |
| deaths, all | −0.034 | 0.229 | 0.181 | **0.500** | **0.894** |
| *nominal* | *0* | — | — | *0.50* | *0.90* |

By horizon (cases): bias +0.002 / −0.014 / −0.060 / −0.091 at `+1` / `+2` / `+3` / `+4`, with
cov50 0.50 / 0.65 / 0.69 / 0.60 and cov90 0.89 / 0.82 / 1.00 / 0.93. **`+1` is essentially
unbiased and exactly calibrated at 50%.** The growing negative bias at `+3`/`+4` is the
growth-phase origins (July–August) where extrapolated positive growth over-shot; on the plateau
slice alone the bias is a flat −0.047 across horizons.

Cases cov50 of 0.606 is still above nominal, but with 19 effectively independent origins its
standard error is ≈0.115, so it is within 1 SE of 0.50. The trim from `WIN_SHOCK_SD` 0.105 → 0.085
moves in the right direction without over-correcting; narrowing further to 0.075 costs deaths cov90
(0.894 → 0.879, below nominal) for no gain in cases cov50 (0.606 either way), so 0.085 is the stop.

---

## 9. Key assumptions, and where the data are too thin

1. **No revisions.** The series has never been revised in 191 days (§4.8), so a reported cumulative
   figure is treated as final. If DRC's "continuous review and harmonisation" (ECDC, 2026-11-19)
   ever produced a backward revision, every cumulative row here would be wrong by that amount. This
   is modelled only as a forward bulk-reclassification hazard, not as a backward revision.
2. **The last two reported days are taken at face value.** This is the round's biggest open
   question and is quantified rather than hidden (§4.6, §7.2): applying the measured rebound would
   lift every median by ~14%. With n = 5 comparable episodes and a positive daily autocorrelation
   that argues against catch-up, it is not applied. **The reader should treat the upper half of the
   `+1` interval as carrying more probability than a symmetric reading suggests.**
3. **`+4` is 30 days from the anchor**, nine days past the 21-day horizon the published
   rolling-origin evaluation recommends as the operational limit (medRxiv 2026-07-30). Its 90%
   interval spans 221 … 848 new cases precisely because little is identified that far out. Treat
   the `+4` row as a scenario envelope, not a point call.
4. **ρ is a level, not a trajectory.** The ratio's weekly scatter (0.441 … 0.579 over ten weeks) is
   large relative to any trend in it, and no window from 6 to 14 weeks reaches t = 2. If the recent
   three-week run (0.526 / 0.525 / 0.545) is the start of a real rise, the deaths rows will run
   low — `RHO_BETA = +0.0141` would add 5.3% to the `+4` deaths median (§7.2).
5. **Data too thin to support anything finer.** (a) **Sub-national structure**: the series is
   national only, so a province-level model is not possible here; the staggered provincial
   epidemics across 68 health zones are represented only by the generic random walk (`RW_SD`).
   (b) **Suspected-case columns** have been blank since 2026-08-04, so the bulk-reclassification
   hazard rests on a **single** historical event and its size distribution is an assumption, not an
   estimate. (c) **The death-reporting lag** (`DEATH_LAG_DAYS = 1`) is not identified in the data at
   all; it is a convention, and the window check shows it is worth nothing at these horizons.
   (d) **The isolation column** looked like the one new signal available this round and measured out
   to nothing (§4.7); there is no other leading indicator in the file.
6. **Reported ≠ real.** ECDC states the outbreak is "likely larger than reported, given gaps in
   epidemiological information and limited contact follow-up", and WHO recorded ~64% of recent
   deaths occurring in communities. **This forecast makes no correction for that and is not meant
   to**: it forecasts what the sitrep will print.

---

## 10. Self-check

`numbers_validate_2026-11-24.py` re-derives the anchor and horizons from the raw series without
importing the model, then tests every specification condition on the shipped CSV: **278 checks, 0
failures.**

- Header matches the required string exactly; **16** data rows; `country` = `DRC` on every row;
  all 16 metric × type × horizon combinations present exactly once.
- All values are non-negative integers and ascend `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤
  hi90` on every row.
- `days_from_anchor` = 9 / 16 / 23 / 30; `+1` `new` covers the **9-day** bridging interval
  2026-11-21 … 2026-11-29; `+2..+4` each cover exactly 7 days.
- `cumulative` ≥ anchor at every quantile and non-decreasing across horizons at every quantile; at
  `+1`, `cumulative = anchor + new` holds at all 19 quantiles for both metrics
  (11 762 + 419 = 12 181 … 11 762 + 774 = 12 536; 5 775 + 221 = 5 996 … 5 775 + 410 = 6 185).
- Every CSV value is a marginal quantile of the single joint simulation in
  `numbers_forecast_2026-11-24.py`; the arithmetic behind `L0`, `r0`, ρ and the `+1` bridge is
  printed term by term by `numbers_trace_2026-11-24.py` and reproduced in §5.1.
- Every current-outbreak figure in this file traces to `data/processed/DRC_numerical_data_daily.csv`;
  every web input is cited in §1.2 with its URL and date, and no count in the CSV depends on one.
