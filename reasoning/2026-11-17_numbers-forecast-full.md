# DRC — reported confirmed case & death numbers forecast
## Round 2026-11-17 (2026 Bundibugyo virus disease outbreak)

**Scope.** This file forecasts **reported confirmed counts only** — what the DRC national INSP
sitrep series prints on each horizon date. It is not a forecast of infections, of
under-ascertainment, of curve-shape change, or of spillover. Nothing operational, biological,
clinical or laboratory-related is used or recorded anywhere in this round.

| | |
|---|---|
| `forecast_date` | **2026-11-17** |
| Information cutoff | **2026-11-17 00:00 UTC** |
| `anchor_date` | **2026-11-14** (a Saturday) |
| anchor, confirmed cases | **11 376** |
| anchor, confirmed deaths | **5 568** |
| horizons `+1..+4` | 2026-11-22, 2026-11-29, 2026-12-06, 2026-12-13 |
| `days_from_anchor` | 8, 15, 22, 29 |
| window lengths | **8 d** (bridging), then 7 d, 7 d, 7 d |
| CSV | `forecasts/numbers/2026-11-17_full.csv` (16 rows) |

**Headline.** Last round's "first genuine easing in a month" **did not continue — it levelled
off.** The week ending 2026-11-14 printed **456 confirmed cases**, against 453 the week before:
a week-on-week log change of **+0.0066**, the second-smallest of the record's 24 (§4.1). Deaths
went the other way, **220 → 245 (+11.4%)**, pushing the deaths/cases ratio back up to 0.537 for
the week and 0.524 over the last 28 days against 0.484 over the 28 before (§4.4). The central
path therefore carries a **flat-to-very-slightly-declining** case curve, **≈ 452 → 449 → 446 →
447 reported cases per week**, and a **higher death ratio than last round**, ≈ 0.520 against
0.499, giving **≈ 235 → 234 → 233 → 231 deaths per week**. No turning point is imposed: the
footprint grew again this week (67 → 68 health zones, ECDC 2026-11-16), contact follow-up slipped
to 83.1%, and UKHSA's week-45 edition says "a high and sustained level of transmission continues
to be observed in the DRC".

---

## 1. Sources

### 1.1 In-repo — the only source of current-outbreak figures

| File | Use |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | **The reference series.** 176 DRC rows, 2026-05-14 → 2026-11-14; **174** carry both cumulative metrics. Columns used: `national_cumulative_confirmed_cases`, `national_cumulative_confirmed_deaths`; `national_cumulative_recovered_cases` is used only for the outcome-balance diagnostic in §4.5. |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance: the series is assembled from the INRB-UMIE/BDBV2026-Data GitHub repository (`insp_sitrep/processed/…__daily.csv`). Its own `latest_date` / `latest_value` fields independently record **2026-11-14 → 11 376 cases and 5 568 deaths**, i.e. the anchor. |
| `forecasts/numbers/*_full.csv` (16 prior rounds, newest 2026-11-10) | Scored in §3. No `prior_forecasts/` mount exists this round, so the in-repo CSVs are the backtest material. |
| `reasoning/2026-11-10_numbers-forecast-full.md` | The prior round, used as a prior and not as a template. Its model architecture is carried forward; every parameter was re-estimated from the current data and six were changed (§4.6). |

**Anchor derivation.** The latest date on or before the cutoff on which the series reports either
cumulative metric is **2026-11-14** (cases 11 376, deaths 5 568) — both metrics are present on
that row. **2026-11-02 is still blank for both metrics** and has now been blank for two weeks
(diag2 Q1), so it is a permanent gap rather than a pending backfill; the 2026-11-03 row is
therefore a two-day increment and every rate in this round divides by the true span, not by the
number of rows.

### 1.2 Web — corroboration, programme and methodological context; never a count this forecast depends on

| Source | Published / retrieved | What it contributed |
|---|---|---|
| [ECDC — Updates for Ebola disease outbreak caused by Bundibugyo virus, Multi-country, 2026 (event 2026-EIP-00026)](https://www.ecdc.europa.eu/en/public-health-events/2026-EIP-00026), and the [2026-11-16 update page](https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-11-16) | updates through 2026-11-16; retrieved 2026-11-17 | **Exact, independent confirmation of the in-repo series including the anchor.** Read against each update's parenthetical data-cutoff, ECDC reproduces the series row for row: cut-off **14 Nov → 11 376 / 5 568** (the anchor), 11 Nov → 11 197 / 5 471, 10 Nov → 11 114 / 5 433, 9 Nov → 11 042 / 5 387, 8 Nov → 10 990 / 5 354, 7 Nov → 10 920 / 5 323, 4 Nov → 10 741 / 5 230, 3 Nov → 10 668 / 5 198, 1 Nov → 10 532 / 5 126. **All nine match the in-repo rows exactly; no disagreement this round.** Qualitative, from the 2026-11-16 update: 8 provinces; **68 of 178 health zones have reported cases** (67 a week ago); Ituri most affected with 7 858 cases in 28 of 36 health zones; **83.1% of identified contacts under follow-up**; "community transmission" ongoing; the outbreak "likely larger than reported, given gaps in epidemiological information and limited contact follow-up"; DRC's figures "under continuous review and harmonisation". |
| [UKHSA — Outbreaks under monitoring, week 45 (week ending 8 November 2026)](https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-45-week-ending-8-november-2026) | published 2026-11-12 (the most recent edition at the cutoff) | **11 042 confirmed cases / 5 387 confirmed deaths as of 2026-11-09 — identical to the in-repo row**, and the stated increase of **+510 cases / +261 deaths** since week 44 is exactly the in-repo 2026-11-01 → 2026-11-09 increment. **67 health zones across 8 provinces**; Ituri and North Kivu carry the most cases. It makes **no statement that the curve is declining**: "a high and sustained level of transmission continues to be observed in the DRC", with a **national 7-day average of 65–67 new cases per day** — our own 7-day window reads **65.14** (§4.1). This is the single most useful external check this round, because it corroborates the *rate*, not just the cumulative level. |
| [UKHSA — week 44 (week ending 1 November 2026)](https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-44-week-ending-1-november-2026) | published 2026-11-05 | Carried forward from the 2026-11-10 round (not re-fetched): 10 532 / 5 126 as of 2026-11-01, 67 health zones, contact-tracing rate **84.0%**. Used only for the 87.1% (Oct) → 84.0% (wk 44) → **83.1% (ECDC, 16 Nov)** trend in §6. |
| Public reporting on the response and on WHO situation reporting, surveyed 2026-11-17 (WHO AFRO; Africa CDC; ECDC news; general press) | as dated | Population-level context only, used in §6 and §9: WHO's 3 November reporting put the outbreak at 67 health zones with **ongoing transmission in 51 of them**, **86% of identified contacts monitored daily against a 95% operational target**, and **335 of the 512 deaths recorded since 21 October occurring in the community**; North Kivu showed the largest recent weekly increase. There is **no licensed vaccine and no specific licensed treatment for Bundibugyo virus disease**; what exists in DRC is a compassionate-use programme using a product licensed against a different Ebola species. Armed conflict restricting access in the east and constrained financing continue to be reported. **No count in this forecast depends on any of these**, and no search returned any official statement that DRC cases are declining. |
| [medRxiv 10.64898/2026.07.28.26359159 — "How Predictable Was the 2026 Bundibugyo Virus Disease Outbreak? A Rolling-Origin Evaluation of Short-Term Forecast Models"](https://www.medrxiv.org/content/10.64898/2026.07.28.26359159v1.full) | posted 2026-07-30 | **Methodology only**, carried forward from prior rounds. 55 rolling origins; the naive "mean of the last seven daily increments" baseline had the best or near-best point accuracy for cases at every horizon; the saturating **Gompertz model was excluded for the worst interval coverage of all candidates**; un-recalibrated 80% intervals decayed to 66.7 / 41.0 / 29.0% coverage at 7 / 14 / 21 days. The authors recommend **21 days as the longest routine operational horizon** — our `+4` is 29 days, which is why §9 flags it as the weakest row. |
| [CDC MMWR 75(22) — "Modeled Scenario Projections for the Ebola Disease Outbreak Caused by Bundibugyo Virus, 2026"](https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm) | published 2026-06-11 | The existing published scenario analysis for this outbreak, consulted for context on what other forecasts assumed. Its most optimistic scenarios have been overtaken by the realised trajectory. **No parameter is taken from it**; it is cited to record that no published scenario set is a better anchor for *reported counts* than the series itself. |

Nothing operational, biological or clinical was read, retained or used from any of these sources.
Where a page mixed response detail with epidemiological summary, only the population-level summary
was taken.

### 1.3 Code — all under `reasoning/code/`, all executed

| Script | Role |
|---|---|
| `numbers_evidence_2026-11-17.py` | Evidence A–P: trailing-window rates, both weekly grids, ratio by window / by 14-day block / by Sunday-grid slope, weekday relatives with their sampling error, quasi-Poisson growth fits and dispersion, NegBin dispersion `k`, bulk-dump scan, reporting-gap census, lag-1 autocorrelation, the "are the last days low?" test, the leave-one-day-out jackknife, the step test, the week-on-week change distribution, last-row behaviour, and the scoring of all 16 prior rounds. → `numbers_evidence_2026-11-17.json` |
| `numbers_diag2_2026-11-17.py` | Round-specific checks Q1–Q7: revision/backfill audit against every prior round's implied anchor; **the deaths-ratio trend-or-oscillation test** (regression at 6 window lengths + moving-block bootstrap); how unusual this week's case and death moves are; **mean-reversion of weekly log changes**; the 8-day bridging window against observed 8-day spans; the outcome balance; last-row behaviour. → `numbers_diag2_2026-11-17.json` |
| `numbers_model_2026-11-17.py` | **The model.** The named `PARAMS` block, the estimator `estimate()` and the Monte Carlo `simulate()`. Imported unchanged by the generator, the backtest, the sweep and the window check, so everything scored below is exactly the procedure that ships. |
| `numbers_backtest_2026-11-17.py` | Rolling-origin backtest at **17** historical pseudo-forecast dates (2026-07-14 → 2026-11-10), replaying the whole procedure. PARTS A, A2, B, C, D, R, K, J. → `numbers_backtest_2026-11-17.json` |
| `numbers_sweep_2026-11-17.py` | Regime-split sweeps: LEVEL_WEIGHTS by regime (PART D2), the interval-width grid including `GROWTH_DF` (PART W2), and the ratio settings by regime (PART R2). → `numbers_sweep_2026-11-17.json` |
| `numbers_windowcheck_2026-11-17.py` | Prices **35 one-parameter-at-a-time variants** against the shipped answer (§7.2). → `numbers_windowcheck_2026-11-17.json` |
| `numbers_forecast_2026-11-17.py` | **The generator.** Writes the shipped CSV and `numbers_params_2026-11-17.json`. |
| `numbers_trace_2026-11-17.py` | Prints, term by term, every arithmetic line quoted in §5 and §7, and the pro-rated score of the 2026-11-10 round. |
| `numbers_validate_2026-11-17.py` | Independent self-check: re-derives the anchor and horizons from the series and tests every specification condition on the CSV. **1 129 checks, 0 failures.** |
| `numbers_backtest_shipped_2026-11-17.json` | PART A re-scored after the two width parameters were trimmed, so §8 reports the calibration of the set that actually ships. |

**No value in the CSV was typed by hand.** Every figure is a marginal quantile of the simulated
joint distribution, written by the generator. Run with `python3.13` (the environment's default
`python3` is 3.11 without numpy; 3.13 has numpy 2.5.3). The generator is deterministic:
re-running it reproduces the CSV byte-for-byte (verified by `md5sum`, `2bfa10bb…`).

---

## 2. Frame

- `forecast_date` = **2026-11-17**; information cutoff **2026-11-17 00:00 UTC**. Only series rows
  dated on or before the cutoff are loaded (`load_series(cutoff)`), and every web source cited was
  published before it (the newest is ECDC's 2026-11-16 update).
- Country = **DRC** only. 16 rows, no Uganda rows.
- `anchor_date` = **2026-11-14**, the latest date on or before the cutoff on which the series
  reports either cumulative metric. Anchors: **cases 11 376, deaths 5 568**.
- Horizons are the first four Sundays **strictly after** 2026-11-17: 11-22, 11-29, 12-06, 12-13.
  2026-11-14 is a **Saturday**, so `days_from_anchor` = **8, 15, 22, 29**.
- `new` at `+1` covers **2026-11-15 … 2026-11-22 inclusive = 8 days** — a day longer than a week,
  and containing **two Sundays** (11-15 and 11-22). `new` at `+2..+4` covers the 7 days ending on
  the horizon date. `cumulative` is the reported cumulative count on the horizon date.

The validator re-derives all of the above from the CSV and the series independently of the model
module, and confirms them.

---

## 3. The prior rounds, scored, and what changed as a result

### 3.1 The 2026-11-10 round — the one that matters most

Its `+1` horizon was **2026-11-15**, one day past the end of the current series, so it is scored
**pro-rated to the 7 of its 8 days that are now observed** (its anchor was 2026-11-07; the
observed window is 2026-11-08 … 2026-11-14). From `numbers_trace_2026-11-17.py` §5:

| | observed | its median × 7/8 | obs / median | in 50%? | in 90%? | percentile band |
|---|---|---|---|---|---|---|
| cases, new | **456** | 454.1 | **1.004** | yes | yes | 50th–55th |
| deaths, new | **245** | 228.4 | **1.073** | yes | yes | 60th–65th |

**The cases call was almost exactly right** — 1.004 is the best `+1` case reading of any round in
the record. **The deaths call was 7% low**, and the reason is diagnosable and entirely in the
ratio: that round centred ρ at **0.4993** and the week realised **245/456 = 0.537**. Its case
level was right; its death ratio was not.

**What I changed as a result.** Two things, both evidence-led rather than corrective nudges:

1. **ρ moves up to 0.5204** (§4.4). This is not a reaction to one week — it is what the weighted
   straddle of the 7/14/28/56-day windows now reads, because the *level* of the ratio has risen
   across all of them (0.537 / 0.512 / 0.524 / 0.505 against 0.486 / 0.504 / 0.508 / 0.497 a week
   ago). I did **not** add a drift term; §4.4 shows the slope is insignificant at every window
   length, and the backtest penalises `RHO_BETA = +0.006` (§8).
2. **The intervals are trimmed** (`WIN_SHOCK_SD` 0.125 → 0.105, `GROWTH_SD` 0.0180 → 0.0160).
   Both the live record (§3.2: pooled cov50 0.59 cases / 0.56 deaths, cov90 0.94 / 0.94 against
   nominal 0.50 / 0.90) and the backtest (cases cov50 0.66 at the old setting) say the published
   intervals have been slightly too wide. The trimmed set scores cov50 **0.61 / 0.50** and cov90
   **0.90 / 0.92** (§8).

Last round's two biggest judgment calls were both **vindicated**. It held
`GROWTH_PERSISTENCE_WEIGHT` at 0.65 rather than extrapolating a −10% week, and refused to treat
that week's slope as signal — the following week printed +0.7%, so the full-trend extrapolation
would have been about 5% low at `+1`. And it rejected the `GROWTH_DROP_MAX_INFLUENCE` robustness
variant, which would have run about 2% high at `+1`. Both decisions are carried forward on the
same reasoning, which §4.3 now backs with a direct measurement: weekly moves **mean-revert**.

### 3.2 All 16 prior rounds

`new`, observed ÷ published median, DRC rows only, each `new` increment scored against the
increment over its own window (the bridging interval at `+1`, 7 days at `+2..+4`); `*` = a fully
observed window, `p` = pro-rated because the window is only partly observed
(`numbers_evidence_2026-11-17.py` PART P):

```
round            c+1     c+2     c+3     c+4        d+1     d+2     d+3     d+4
2026-07-28     0.744   0.689   0.712   0.602      0.742   0.731   0.842   0.680
2026-08-04     1.034   1.137   1.013   0.952      1.094   1.320   1.106   1.019
2026-08-11     1.531   1.485   1.531   1.960      1.699   1.549   1.552   1.792
2026-08-18     0.860   0.778   0.899   0.901      0.903   0.761   0.789   0.833
2026-08-25     0.833   1.030   1.065   0.937      0.833   0.902   0.979   0.810
2026-09-01     1.167   1.288   1.188   1.067      1.080   1.214   1.052   1.011
2026-09-08     1.028   0.839   0.684   0.885      1.163   0.910   0.800   0.961
2026-09-15     0.777   0.612   0.767   0.727      0.784   0.649   0.744   0.772
2026-09-22     0.786   0.980   0.945   1.017      0.824   0.957   1.009   0.982
2026-09-29     1.357   1.528   1.787   2.040      1.247   1.553   1.637   2.317
2026-10-06     1.132   1.149   1.212   1.135      1.136   1.094   1.432   1.213
2026-10-13     1.106   1.112   1.033   1.004      1.068   1.301   1.096   1.046
2026-10-20     1.039   0.948   0.912  (0.888)     1.239   1.021   0.970  (1.053)
2026-10-27     1.012   0.923  (0.906)    -        0.960   0.867  (0.946)    -
2026-11-03     0.934  (0.919)    -       -        0.863  (0.983)    -       -
2026-11-10    (1.004)    -       -       -       (1.073)    -       -       -
```
(parenthesised = pro-rated)

Pooled over the **fully observed** windows (n = 54 per metric): cases mean log(obs/median)
**+0.0136**, sd 0.269, cov50 **0.59**, cov90 **0.944**; deaths **+0.0323**, sd 0.268, cov50
**0.556**, cov90 **0.944** (nominal 0.50 / 0.90). **The task has been close to unbiased, with
intervals a little too wide at both levels** — which is what §3.1's trim responds to.

The sign of the error has settled. The last six scored case readings run 1.039, 0.948, 0.912,
1.012, 0.934, 1.004 — mean 0.975, i.e. the procedure has been mildly over-calling by ~2.5% and the
newest point is dead on. Deaths over the same six: 1.239, 1.021, 0.970, 0.960, 0.863, 1.073 —
mean 1.021, no systematic direction, but with the two most recent in opposite directions, which is
the signature of ρ oscillation rather than ρ drift.

---

## 4. What the series says

### 4.1 Cases: the easing has stopped, it has not reversed

Weekly increments on the **anchor-aligned (Saturday)** grid, newest first:

```
456   453   503   509   477   434   477   395   472   596   563   527
11-14 11-07 10-31 10-24 10-17 10-10 10-03 09-26 09-19 09-12 09-05 08-29
```

and on the **true-Sunday** grid the horizons live on:

```
458   472   508   486   463   487   383   475   572   586   516   563
11-15* 11-01 10-25 10-18 10-11 10-04 09-27 09-20 09-13 09-06 08-30 08-23
```
(*the newest Sunday-grid cell ends 2026-11-15, one day past the series, so it is the gap-aware
2026-11-08 → 2026-11-14 increment scaled to 7 days.)

The headline reading: **456 after 453**. The week-on-week log change is **+0.0066** — against a
record sd of 0.222, that is **z = +0.03**, and **22 of the other 23** week-on-week changes in the record are
further from zero (diag2 Q3). Last round's −10.5% week has been followed by a dead-flat one, not
by a second decline. Two weeks at ~455 after two at ~505 is a **level step of about −10%, now
holding**, not a trend.

Trailing-window mean daily case rates (evidence A):

| W | 5 | 7 | 8 | 10 | 12 | 14 | 18 | 21 | 24 | 28 | 35 | 42 | 56 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cases/day | 66.8 | **65.1** | 62.3 | 63.5 | 64.9 | 64.9 | 65.7 | 67.2 | 67.1 | **68.6** | 68.5 | 67.4 | 66.1 |

The 7% short/medium **split** that dominated the 2026-11-10 round has largely closed: W ≤ 14 now
read 63–65 and W = 21–28 read 67–69, a 5–6% gradient that is simply the step described above
working its way through the longer windows. The W = 8 reading of 62.3 is the one outlier and is
not a signal — it starts the window on 2026-11-06, so it includes the soft 2026-11-07 day
(+42) and excludes the compensating 2026-11-11 (+83).

UKHSA's week-45 edition independently quotes a **national 7-day average of 65–67 cases/day**; our
W = 7 reads **65.14**.

### 4.2 Growth: shallow, and no longer resting on one day

Interval-censored quasi-Poisson fits of log(daily rate) over the last W days (evidence E), with
last round's reading beside each:

| W | 10 | 14 | 21 | 28 | 42 | 56 |
|---|---|---|---|---|---|---|
| cases, r/day **this round** | +0.00239 | −0.00512 | −0.01074 | −0.00839 | −0.00086 | +0.00177 |
| weekly factor | ×1.017 | ×0.965 | ×0.928 | ×0.943 | ×0.994 | ×1.012 |
| cases, r/day *2026-11-10* | *−0.01530* | *−0.02430* | *−0.01279* | *−0.00576* | *+0.00042* | *+0.00177* |
| deaths, r/day | +0.00610 | +0.00948 | −0.00578 | −0.00862 | +0.00073 | +0.00358 |

The short end has **rebounded to flat or positive** while the 21–28 day windows, which now
straddle the level step, read −0.008 to −0.011. The sd across the six windows has **halved**, from
0.0100/day to 0.0054/day. Quasi-Poisson dispersion φ is 1.9–3.1 for cases and 1.1–1.7 for deaths.

**The leave-one-day-out jackknife (evidence K) is no longer the decisive diagnostic it was.**
Refitting each window with one day removed, window end held fixed:

| W | r (full) | jackknife range | jk sd | most influential day | r without it |
|---|---|---|---|---|---|
| 10 | +0.00239 | −0.00029 … +0.00783 | 0.00257 | 2026-11-14 | +0.00783 |
| 14 | −0.00512 | −0.00609 … −0.00346 | 0.00077 | 2026-11-14 | −0.00346 |
| 21 | −0.01074 | −0.01103 … −0.01042 | 0.00018 | 2026-11-06 | −0.01042 |
| 28 | −0.00839 | −0.00851 … −0.00825 | 0.00007 | 2026-11-14 | −0.00825 |
| 42 | −0.00086 | −0.00092 … −0.00052 | 0.00006 | 2026-11-14 | −0.00052 |
| 56 | +0.00177 | +0.00174 … +0.00205 | 0.00004 | 2026-11-14 | +0.00205 |

Last round the W = 10 fit **changed sign** when 2026-11-07 was dropped and the weighted `r_fit`
moved from −0.0088 to −0.0032 — 64% of the fitted decline rested on one observation. This round
dropping the most influential day everywhere moves `r_fit` from **−0.004638 to −0.003652** —
**21%** of it, against 64% last round — and the shipped medians by at most +0.9% (§7.2). The anchor day itself is ordinary:
2026-11-14 is **0.959** of its trailing 7-day mean, against 0.645 for 2026-11-07 (diag2 Q7; the
record's 23 Saturdays average 1.030, sd 0.325).

**The step test agrees.** The last 12 days run at **64.92 cases/day** against **68.85** over the
14 before, a ratio of 0.943 (log −0.0587). Under Poisson sampling that is z = −1.22; once the
measured over-dispersion is allowed for (φ ≈ 2.5), **z = −0.77**. Not significant.

### 4.3 The decisive diagnostic this round: weekly moves mean-revert

`numbers_diag2_2026-11-17.py` Q4 regresses each week's log change in the weekly count on the
previous week's:

| | lag-1 autocorrelation | regression slope |
|---|---|---|
| cases, weekly log change | **−0.235** | −0.230 |
| deaths, weekly log change | **−0.147** | −0.143 |

**Both are negative.** A week that moves up or down is, if anything, *partly undone* the following
week — which is exactly what the record just did: −10.5% then +0.7%. This is the single strongest
argument in the round for shrinking the fitted trend hard rather than extrapolating it, and it is
a *measured* property of this series rather than a modelling preference. It is why
`GROWTH_PERSISTENCE_WEIGHT` stays at 0.65 (§5.2).

Daily-increment lag-1 autocorrelation is weakly positive and unchanged in character: +0.189 /
+0.070 / +0.167 for cases over 28 / 56 / 84 days, +0.105 / +0.005 / +0.148 for deaths. There is
**no catch-up mechanism** at the daily scale either.

### 4.4 Deaths: the ratio level has risen; the ratio *trend* has not

Trailing-window deaths/cases ratios at this anchor (evidence C):

| W | 7 | 10 | 14 | 21 | 28 | 35 | 42 | 56 | 84 |
|---|---|---|---|---|---|---|---|---|---|
| ρ | **0.537** | 0.532 | 0.512 | 0.515 | **0.524** | 0.514 | 0.513 | 0.505 | 0.499 |

Every window has moved up from last round (which read 0.486 / 0.512 / 0.504 / 0.520 / 0.508 /
0.509 / 0.498 / 0.497 / 0.502), and they now form a clean gradient: short windows high, long
windows low. The Saturday weekly grid, newest first, is

```
0.537  0.486  0.521  0.550  0.472  0.511  0.447  0.511  0.475  0.503
11-14  11-07  10-31  10-24  10-17  10-10  10-03  09-26  09-19  09-12
```

— week-to-week scatter of ±0.04 around a slowly rising mean. The blunt comparison: **last 28 days
ρ = 0.5242, prior 28 days ρ = 0.4835** (diag2 Q2), an 8.4% step up.

**Is it a trend?** `numbers_diag2_2026-11-17.py` Q2 regresses log(weekly ρ) on week number at six
window lengths, with the residual sd and the slope's own standard error:

| weeks | 4 | 6 | 8 | 10 | 12 | 25 (whole record) |
|---|---|---|---|---|---|---|
| slope /week | −0.0141 | +0.0080 | +0.0116 | +0.0084 | +0.0061 | +0.0237 |
| se | 0.0279 | 0.0152 | 0.0106 | 0.0069 | 0.0050 | 0.0067 |
| **t** | **−0.50** | **+0.52** | **+1.10** | **+1.23** | **+1.22** | +3.53 |

**No window from 4 to 12 weeks reaches t = 1.3.** The whole-record slope is significant, but its
residual sd is 0.24 against 0.06 for the recent windows — it is dominated by the opening months,
when deaths were still catching up with the first wave of cases, and it is not a statement about
November. A moving-block bootstrap of the weekly ratios puts the last-4-week mean of 0.5235 at the
**17.7th percentile from the top** of what a no-trend resample produces.

**Conclusion carried into the model:** move the **level** of ρ to the weighted straddle
**0.5204**, impose **no drift** (`RHO_BETA = 0`), and carry a per-path slope wide enough to
bracket both a continued rise and a reversion. This is the same methodological stance the
2026-11-03 and 2026-11-10 rounds took — *don't chase a ratio trend that isn't significant* — but
applied to a level that has genuinely moved. Last round's error was not taking the stance; it was
holding the level too low while the windows moved under it.

The cumulative confirmed CFR for context is 5 568 / 11 376 = **0.4895**.

### 4.5 The outcome balance says the same thing

Over successive 14-day blocks ending at the anchor (diag2 Q6):

| block | new cases | new deaths | new recovered | deaths/cases | recovered/cases | unresolved-pool growth |
|---|---|---|---|---|---|---|
| 10-31 → 11-14 | 909 | 465 | 259 | **0.512** | 0.285 | 20.4% |
| 10-17 → 10-31 | 1 012 | 542 | 294 | **0.536** | 0.291 | 17.4% |
| 10-03 → 10-17 | 911 | 447 | 301 | 0.491 | 0.330 | 17.9% |
| 09-19 → 10-03 | 872 | 415 | 350 | 0.476 | 0.401 | 12.3% |
| 09-05 → 09-19 | 1 068 | 524 | 331 | 0.491 | 0.310 | 19.9% |

The deaths share has been **above 0.51 for the last four weeks** and below 0.50 for the four
before. The recoveries share has fallen steadily (0.401 → 0.285), which is a recoveries-reporting
effect and is why the unresolved pool grows; it carries no implication for the death ratio.
Externally, WHO's 3 November reporting put **335 of 512 deaths since 21 October (65%) in the
community** — consistent with a ratio at the upper end of its range, though no count here depends
on that figure.

### 4.6 Reporting artefacts checked, and what each one did to the model

- **Revisions: still none.** The implied anchor of every prior round (its `+1` cumulative median
  minus its `+1` new median) equals the current series value at that date in **15 of 16** cases
  (diag2 Q1). The one mismatch is the 2026-08-11 round, whose implied anchor 4 209 / 1 916 is the
  series' 2026-08-07 row while it labelled its anchor 2026-08-08 — a labelling slip in that round,
  not a revision.
- **Blanks are NOT always backfilled.** Last round recorded that a deaths-only blank
  (2026-10-30) had since been filled in. But **2026-11-02 is still blank for both metrics two
  weeks later** (diag2 Q1). So `MISS_PROB` is held at 0.05 rather than cut: a missed report is a
  real, sometimes permanent, hole in the series. There are **zero** deaths-only blanks in the
  185-day span, so `DEATH_ONLY_MISS_PROB` stays at its token 0.010.
- **Is the last reported row systematically low?** No. Over 23 Saturdays the day's increment
  averages **1.030** of the prior 7-day mean (sd 0.325); the last six read 0.897 / 0.559 / 1.336 /
  0.690 / 0.645 / **0.959**. The anchor day is unremarkable, unlike last round's.
- **"Are the last days low?"** (evidence J). Over 90 days a day's increment averages 0.993 of the
  prior 7-day mean (sd 0.209). The last five read 1.155 / 1.303 / 0.875 / 0.962 / **0.959** for
  cases and 1.460 / 1.132 / 0.988 / 0.794 / **1.096** for deaths. No right-truncation signature.
- **The two-Sunday effect in the 8-day bridging window** (evidence D). `+1` runs Sunday 11-15 →
  Sunday 11-22 and contains two Sundays. Measured weekday relatives over 56 days have spread sd
  **0.0747 against a per-cell sampling se of 0.0816** for cases and **0.0301 against 0.0861** for
  deaths — **no detectable weekday signal in either metric**, for the fourth round running. Taken
  at face value the profile would make the 8-day window ×8.105/7 of a week rather than the naive
  ×8/7 (+1.3%); shrunk to a quarter (`WEEKDAY_SHRINK = 0.25`) the residual is +0.33%, worth +1.0%
  on the `+1` case median against switching it off entirely (§7.2).
- **Bulk reclassification: one event in the usable record** (evidence G), 2026-07-22 (+369 cases
  in a day against a 63.7/day trailing mean). **115 dump-free days have followed**, and the
  suspected-case columns have been blank since 2026-08-04, so the hazard is cut slightly to
  0.0031/day but not to zero — ECDC still describes DRC's figures as "under continuous review and
  harmonisation". (The scan also flags 2026-05-28, +85 against a trailing mean of 8.7 — the
  opening fortnight, when any ramp trips a ratio test; it is not used.)
- **Reporting gaps** (evidence H). 11 of the 185 days in the span are unreported for both metrics;
  **one** of them falls in the last 30 days (Monday 2026-11-02). Sundays carry a report on **25 of
  26** occasions and on **12 of the last 12**.

### 4.7 What changed from the 2026-11-10 round, and why

| Parameter | Last round | This round | Why |
|---|---|---|---|
| `LEVEL_WEIGHTS` | `{7,10,14,21,28}` equal | **unchanged** | Kept despite the backtest preferring longer windows on relWIS — see §5.3, which sets out the regime-stability argument in full. |
| `GROWTH_WEIGHTS` | `{10:.10,14:.15,21:.20,28:.25,42:.15,56:.15}` | **unchanged** | Deliberately not re-tuned. Dropping the 10-day window and reweighting moves the `+4` case median by **−1.1%** (§7.2). |
| `GROWTH_PERSISTENCE_WEIGHT` | 0.65 | **0.65** | Held for a third round. All-origin bias is essentially zero here (−0.0032), relWIS and relMAE both improve with *more* shrinkage, and §4.3's measured mean-reversion argues the same way. Full argument in §5.2. |
| `RHO_WEIGHTS` | `{7:.25,14:.25,28:.30,56:.20}` | **unchanged** | The straddle is what moves ρ to 0.5204 without chasing the 7-day window (0.537). Alternatives move the deaths medians by ≤1.9% (§7.2). |
| `RHO_BETA` | 0.000 | **0.000** | No drift. §4.4: no window from 4 to 12 weeks reaches t = 1.3, and the backtest penalises +0.006 (bias +0.0185 vs +0.0090, relWIS 0.1586 vs 0.1560). |
| `RHO_SLOPE_SD` | 0.022/wk | **0.022** | Held. The 10-week slope estimate is +0.0084/wk with se 0.0069, so 0.022 is ≈3× that se. At `+4` it spans ρ ×0.86…×1.16 = 0.45…0.60, covering the full 14-day-block range in the record (0.476…0.559). |
| `RHO_EPS_SD` | 0.025 | **0.020** | Measured detrended weekly-ratio log-sd is 0.060–0.083; NegBin counting noise at the new `K_DAY_DEATHS` already supplies √(1/245 + 1/560) ≈ 0.078 of it, so almost nothing independent is identified. |
| `K_DAY_CASES` | 30 | **35** | Measured 69.8 / 40.5 / 34.3 / 35.3 / 29.9 over 14 / 21 / 28 / 35 / 56 days; the 21–56 day readings average 35.0. |
| `K_DAY_DEATHS` | 62 | **80** | Measured 79.7 / 93.7 / 122.5 / 97.1 / 42.2 over the same windows (mean 87). 80 sits below the mean and well above the 56-day reading. |
| `LEVEL_LOGSD` | 0.075 | **0.070** | Reverted. The five re-centred estimators span −3.2%…+3.1% about L0, much as last round, but the raw-window disagreement that justified the widening has shrunk from 7% to 5–6% and the anchor day is no longer an outlier. Backtest-neutral (relWIS 0.1426 / 0.1428 / 0.1429 over 0.060 / 0.070 / 0.080). |
| `GROWTH_SD` | 0.0180 | **0.0160** | The six window fits' sd has halved to 0.0054/day; 0.0160 is still ≈3.0× that. The width grid moves cases cov50/cov90 from 0.66/0.94 to 0.58/0.90 against nominal 0.50/0.90 (§8). |
| `WIN_SHOCK_SD` | 0.125 | **0.105** | Same reason, and it is the dominant width term at `+1`. Narrowing further (0.095/0.0150) pushes deaths cov50 to 0.48 and cases cov90 to 0.89 — past nominal — so this is the stop. |
| `DUMP_HAZARD` | 0.0035 → 0.0033 | **0.0031** | Seven more dump-free days (115 since 2026-07-22). |
| `MISS_PROB` | 0.05 | **0.05** | Held rather than cut, because 2026-11-02 was *not* backfilled. |
| `GROWTH_DROP_MAX_INFLUENCE` | False | **False** | Re-priced and still not adopted (§5.4), but it is worth far less this round (0.9% at `+4` against 5.5%). |
| numerical guard | — | **added** | `r` is clipped to `r0 ± 0.12`/day — ≈7 sd at `GROWTH_SD = 0.016`, so it binds on **0 of 200 000** shipped paths. It exists only so heavy-tailed sweep variants cannot overflow the NegBin draw. |

---

## 5. Method, and every judgment call in it

A Monte Carlo over the four reported increments, **200 000 paths, seed 20261117**
(`numbers_model_2026-11-17.py` + `numbers_forecast_2026-11-17.py`). Every parameter is a named
entry in `PARAMS` with its evidence beside it, echoed to `numbers_params_2026-11-17.json`.

### 5.1 Central level, growth and death ratio — the arithmetic

All lines below are printed term by term by `numbers_trace_2026-11-17.py`.

**Growth.** `r_fit` is the weighted mean of the six quasi-Poisson fits of §4.2:

```
r_fit = 0.10(+0.0023861) + 0.15(-0.0051234) + 0.20(-0.0107360)
      + 0.25(-0.0083908) + 0.15(-0.0008560) + 0.15(+0.0017708)
      = +0.000238609 - 0.000768513 - 0.002147204
        - 0.002097700 - 0.000128400 + 0.000265623
      = -0.004637585 /day            (weekly x0.96806)
```

Shrunk toward the naive persistence baseline (r = 0):

```
r0 = (1 - GROWTH_PERSISTENCE_WEIGHT) x r_fit = 0.35 x (-0.004637585)
   = -0.001623155 /day              (weekly x0.98870)
```

**Level.** Each trailing-window mean daily rate is re-centred from its own midpoint (W/2 days
before the anchor) to the anchor at `r0`, then averaged with equal weights:

| window | raw rate | ×exp(r0·W/2) | re-centred | weight | contribution |
|---|---|---|---|---|---|
| 7 d | 65.1429 | 0.994335 | 64.7738 | 0.20 | 12.95477 |
| 10 d | 63.5000 | 0.991917 | 62.9867 | 0.20 | 12.59735 |
| 14 d | 64.9286 | 0.988702 | 64.1950 | 0.20 | 12.83900 |
| 21 d | 67.2381 | 0.983101 | 66.1019 | 0.20 | 13.22037 |
| 28 d | 68.6071 | 0.977532 | 67.0657 | 0.20 | 13.41314 |

```
L0 = 12.95477 + 12.59735 + 12.83900 + 13.22037 + 13.41314
   = 65.02463 cases/day            ( = 455.17 per week )
```

That is **0.998× the last observed Saturday week (456)** and **0.967× the mean of the last three
(470.7)** — the blend sits essentially on the two flat recent weeks, with the longer windows
pulling it up just enough to offset the negative drift.

**Death ratio.**

```
rho = 0.25(0.537281) + 0.25(0.511551) + 0.30(0.524206) + 0.20(0.504590)
    = 0.134320 + 0.127888 + 0.157262 + 0.100918
    = 0.520388      (x RHO_ADJ = 1.000)

rho x L0 = 0.520388 x 65.02463 = 33.838 deaths/day  ( = 236.9 per week )
```

0.5204 sits **48% of the way** from the 56-day low (0.5046) to the 7-day high (0.5373), i.e.
almost exactly on the 28-day reading (0.5242) / 14-day reading (0.5116) midpoint, and **3.1% below
the last observed Saturday week's realised ratio (0.5373)**. It is therefore *not* an
extrapolation of the newest week; it is the straddle, which has moved because every window moved.

### 5.2 Why `GROWTH_PERSISTENCE_WEIGHT` is held at 0.65

Unlike last round, this is **not** the dominant lever: across the full 0.00 → 1.00 range it moves
the `+4` new-case median by **13.8%** (411 to 468), against 23% a week ago, because `r_fit` itself
has halved. The argument is still worth making.

From the backtest (`numbers_backtest_2026-11-17.py` PART B; 62 scored `new` points, of which 34
come from the 9 plateau origins on/after 2026-09-01):

| persistence weight | 0.35 | 0.50 | **0.65** | 0.80 | 1.00 |
|---|---|---|---|---|---|
| cases bias, **all origins** | +0.0095 | +0.0032 | **−0.0030** | −0.0088 | −0.0170 |
| cases bias, plateau origins | −0.0066 | +0.0063 | **+0.0193** | +0.0326 | +0.0498 |
| cases relWIS, all origins | 0.1708 | 0.1549 | **0.1428** | 0.1346 | 0.1302 |
| cases relWIS, plateau | 0.1158 | 0.1099 | **0.1055** | 0.1026 | 0.1022 |
| cases relMAE, all origins | 0.2113 | 0.1958 | **0.1821** | 0.1699 | 0.1561 |
| deaths bias, all origins | +0.0208 | +0.0149 | **+0.0091** | +0.0033 | −0.0046 |
| deaths relWIS, all origins | 0.1786 | 0.1657 | **0.1563** | 0.1506 | 0.1489 |

Four reasons to hold at 0.65:

1. **All-origin bias is already at its zero crossing.** −0.0030 at 0.65, +0.0032 at 0.50 — the
   crossing is ≈0.57, and 0.65 is well within the statistic's noise of it.
2. **The proper score points the other way, and monotonically.** relWIS and relMAE both improve
   all the way to 1.00 on every slice. Moving *down* from 0.65 costs 8.5% of all-origin relWIS at
   0.50 and 20% at 0.35. The plateau-bias argument for lowering the knob is, as a scoring matter,
   an argument for a worse forecast.
3. **The series itself says shrink.** §4.3: weekly log changes have lag-1 autocorrelation −0.235
   (cases) and −0.147 (deaths). Extrapolating a fitted weekly trend is, in this series, *negatively*
   informative. That is a measurement, not a preference, and it is the reason I do not follow the
   plateau-bias crossing (≈0.47) downward even though it is the second round in a row to sit below
   0.65 — the plateau bias's own standard error is ≈0.08 (34 points from ~5 effectively independent
   episodes, per-point log-error sd ≈ 0.17), so +0.0193 is **0.25 SE from zero**.
4. **It barely matters this round.** 0.50 moves the `+4` new-case median by −2.0% and the `+4`
   cumulative median by −0.2%; 0.80 moves them +1.8% and +0.2% (§7.2). Both are far inside the
   interval they sit in.

### 5.3 Why `LEVEL_WEIGHTS` stays on the equal five-window blend

This is the one place where I knowingly **do not** take the backtest's first preference, so it
needs stating plainly. On all origins, relWIS orders the variants cleanly by window length
(`numbers_backtest_2026-11-17.py` PART D): pure 28 d **0.1330** < long-lean 14/21/28 **0.1340** <
equal6 +42 **0.1388** < shipped equal5 **0.1428** < equal4 **0.1464** < 7-heavy 0.1520 < pure 7 d
0.1709. Longer is better, by up to 6.9%.

The regime split (`numbers_sweep_2026-11-17.py` PART D2) shows why I do not take it:

| variant | decline bias | decline cov50 | plateau bias | plateau cov50 | cov50 spread |
|---|---|---|---|---|---|
| **equal5 (shipped)** | −0.0298 | **0.57** | +0.0193 | **0.71** | **0.14** |
| long-lean 14:.3/21:.3/28:.4 | −0.0425 | 0.46 | +0.0266 | 0.76 | 0.30 |
| pure 28 d | −0.0708 | 0.39 | +0.0333 | 0.82 | 0.43 |
| pure 7 d | −0.0195 | 0.54 | +0.0184 | 0.59 | 0.05 |

The long windows win on average by being slow, which is an advantage on a plateau and a liability
through a turn: pure 28 d carries a **−0.071 bias and 0.39 coverage** in the decline regime. Their
average relWIS advantage is bought with a 0.43 spread in 50% coverage between regimes against
equal5's 0.14. **At an anchor where the level has just stepped down by 10% and is holding, a
28-day window still reads 68.6 cases/day (480/week) — 5% above the last two observed weeks.**
Leaning long here would systematically price in a level the series has already left. The
equal-weight blend straddles the step: it reads 455/week, between the recent 456/453 and the
longer windows' 470–480.

Pure 7 d has the most stable coverage but by far the worst relWIS (0.1709) — too noisy. The equal
five-window blend is the compromise the backtest supports *subject to* regime stability, and it is
kept. The exposure is priced in §7.2: pure 28 d would raise the `+4` case median by 2.9% and the
`+4` cumulative median by 0.4%.

### 5.4 The robustness variant that was tested and rejected again

`GROWTH_DROP_MAX_INFLUENCE` refits each growth window with its most influential day removed. It
gives `r_fit = −0.0036517`/day instead of −0.0046376, `r0 = −0.0012781` and `L0 = 65.206` cases/day
(456.4/week instead of 455.2), and raises the `+1` and `+4` new-case medians by **+0.4%** and **+0.9%** (§7.2) — a tenth of what it was worth last round,
because the fits no longer hinge on one observation (§4.2).

The backtest declines it again (`numbers_backtest_2026-11-17.py` PART J, cases/new):

| | all-origin relWIS | plateau relWIS | plateau bias |
|---|---|---|---|
| shipped (full-window fits) | **0.1428** | **0.1055** | **+0.0193** |
| drop most influential day | 0.1447 | 0.1081 | +0.0295 |

Worse on both regimes and both criteria, as last round — removing the extreme observation at
*every* origin discards real signal along with real noise.

### 5.5 The stochastic structure

Per path, drawn once per path unless stated:

1. **Level** multiplier `lognormal(0, LEVEL_LOGSD = 0.070)` — the sampling error of a weekly mean
   plus the disagreement among the five window estimators.
2. **Growth** `r ~ r0 + GROWTH_SD·t₅`, `GROWTH_SD = 0.0160`/day, Student-t(5) rescaled to unit
   variance (and clipped at ±0.12/day, which never binds). That is ≈3.0× the sd of the six window
   fits of §4.2, giving a 90% interval of **×0.84 … ×1.19** on the weekly factor.
3. **Damping** `DAMP = 0.85`/week: the drawn rate is multiplied by 0.85 each week, applied
   **symmetrically**, so a drawn rebound damps exactly as a drawn decline does. Deceleration is
   applied to the *rate*, never imposed on the *level* — the published rolling-origin evaluation
   excluded the saturating Gompertz curve for the worst interval coverage of every candidate at
   every horizon, so no saturating curve is used.
4. **Random walk** on log-intensity, `RW_SD = 0.0145`/day — correlated drift that a single growth
   rate cannot represent. It is the structural counterpart of the staggered provincial epidemics
   (68 health zones across 8 provinces, a new one appearing this week).
5. **Regime shift**, one `lognormal(0, 0.050)` per path shared by all four windows and both
   metrics — a persistent step in reporting or ascertainment.
6. **Window reporting shock**, one `lognormal(0, WIN_SHOCK_SD = 0.105)` per window, **shared by
   cases and deaths** (they come out of the same sitrep), drawn independently across windows.
7. **Weekday relatives**, shrunk to 0.25 of measured (§4.6) — the only component that treats the
   8-day `+1` window as anything other than 8/7 of a week.
8. **Missed horizon report**, `MISS_PROB = 0.05` per horizon date, 25% of misses lasting two days;
   plus `DEATH_ONLY_MISS_PROB = 0.010` for a blank deaths cell on a reported day. Missed counts
   are **re-allocated to the following window**, not destroyed.
9. **Counting noise**: window total ~ NegBin(mean, k = `K_DAY_CASES`(35) × n_days) for cases.
10. **Deaths**: `mean_d = rho_path × (case intensity lagged 1 day) × the same window shock ×
    dev^0.85`, where `dev` is the realised case count over its own mean, drawn NegBin given cases
    with `K_DAY_DEATHS = 80`. `DEATH_CASE_NOISE_SHARE = 0.85` is what makes deaths **track the
    realised noisy case count** rather than carry independent noise. The ratio itself carries
    `RHO_BETA = 0` (no imposed drift), a per-path slope `RHO_SLOPE_SD = 0.022`/week (t(5), both
    signs) and per-window noise `RHO_EPS_SD = 0.020`, clipped to [0.25, 0.75]. At `+4` the
    per-path ratio spans roughly **0.45 … 0.60** at 90%, which brackets the full 14-day-block
    range seen in the record (0.476 … 0.559).
11. **Bulk reclassification hazard** `DUMP_HAZARD = 0.0031`/day, median size 250 extra cases,
    log-sd 0.55, 60% of them deaths (the 2026-07-22 step's own within-step ratio was 0.640).

### 5.6 Dependence between horizons

The four intervals are **not independent**. Each path draws one level multiplier, one regime
shift, one growth rate, one ratio slope and one continuous random walk, and the growth rate
persists (damped) across all four weeks. Measured on the shipped simulation, the Spearman rank
correlation of `new` cases between horizons is

```
        +1      +2      +3      +4
 +1   1.000   0.373   0.403   0.404
 +2   0.373   1.000   0.587   0.633
 +3   0.403   0.587   1.000   0.705
 +4   0.404   0.633   0.705   1.000
```

`+1` is the least correlated with the rest because the independent window shock dominates over
eight days while the persistent growth rate has barely had time to act; by `+3`/`+4` the
compounding growth term dominates and the correlation reaches 0.71. Within a window, cases and
deaths correlate **0.874 → 0.932** across `+1` → `+4`, because they share the window shock and
deaths track the realised case count.

Cumulative is accumulated **on each path** (`cum = anchor + cumsum(new)`) and only then quantiled,
so quantiles are never added across horizons. The gap is visible and is reported by the validator:
anchor plus the sum of the four published `new` medians is **13 235** for cases while the published
`+4` cumulative median is **13 259** (+24); for deaths **6 535** against **6 550** (+15). Only at
`+1` does `cumulative = anchor + new` hold quantile-by-quantile; the generator re-asserts that
identity exactly after rounding and the validator confirms it at all 19 quantiles for both metrics.

---

## 6. Intervention effects within the window

Assessed at the population level and **not** added as a separate term.

*Pharmaceutical.* There is **no licensed vaccine and no specific licensed treatment for Bundibugyo
virus disease**. What exists in DRC is a compassionate-use programme using a product licensed
against a different Ebola species, launched 2026-08-27 and aimed largely at frontline and health
workers. Against a national weekly incidence of ~455 confirmed cases in a population of tens of
millions, a programme of that size **cannot produce a detectable change in national reported
counts inside a four-week window**, and the series shows none in the twelve weeks since it began.
No pharmaceutical effect is modelled.

*Non-pharmaceutical.* The evidence this week again cuts **against** reading the plateau as the
start of control:

- The **footprint grew again**: ECDC's 2026-11-16 update records **68 of 178 health zones** with
  reported cases, against 67 in both the 2026-11-09 ECDC picture and UKHSA's week-45 edition.
- **Contact follow-up continues to slip**: 87.1% (October, ECDC) → 84.0% (UKHSA week 44) →
  **83.1%** (ECDC 2026-11-16), against a 95% operational target.
- WHO's early-November reporting had transmission **active in 51 of the 67 zones** and North Kivu
  showing the largest recent weekly increase — the national plateau is a sum of provincial
  epidemics at different stages, not a single curve turning over.
- No published source calls a decline. UKHSA week 45: "a high and sustained level of transmission
  continues to be observed in the DRC."
- ECDC repeats that the outbreak is "likely larger than reported, given gaps in epidemiological
  information and limited contact follow-up", and that DRC's figures remain "under continuous
  review and harmonisation".

These effects therefore enter as **uncertainty** — the regime-shift term (0.050), the random walk
(0.0145/day) and the reclassification hazard — not as a central-path adjustment, and they are one
reason the central path carries only 35% of the fitted decline.

*Turning point.* **None is imposed.** A flat week after a soft one, with an insignificant step
test, an insignificant ratio trend, a growing geographic footprint and deteriorating contact
follow-up, is not a turning point. The damped growth term lets a path that draws a rising or
falling rate carry it, symmetrically: at `+4` the 90% interval for new cases runs **252–807**, so
both a decline to ~250/week and a return above the September peak lie inside the band.

---

## 7. Tracing every CSV value

### 7.1 The deterministic central path (printed by the generator and the trace script)

With no noise at all, `L0 = 65.02463`, `r0 = −0.001623155`/day damped at 0.85/week,
`rho = 0.520388`:

| horizon | days | central cases | per week | central deaths | per week | ratio |
|---|---|---|---|---|---|---|
| +1 2026-11-22 | 8 | 518.34 | 453.6 | 269.63 | 235.9 | 0.5202 |
| +2 2026-11-29 | 7 | 447.52 | 447.5 | 233.18 | 233.2 | 0.5210 |
| +3 2026-12-06 | 7 | 443.98 | 444.0 | 231.29 | 231.3 | 0.5209 |
| +4 2026-12-13 | 7 | 440.99 | 441.0 | 229.69 | 229.7 | 0.5209 |

Sum: 1 850.8 cases → cumulative 13 227; 963.8 deaths → cumulative 6 532.

The shipped medians are **517 / 449 / 446 / 447** (cases) and **269 / 234 / 233 / 231** (deaths),
with cumulatives **11 893 / 12 349 / 12 803 / 13 259** and **5 837 / 6 076 / 6 313 / 6 550**. They
sit within 1.4% of the deterministic path at every horizon; the small differences are the
median-vs-mean gap of a right-skewed predictive distribution plus the upward pull of the
reclassification hazard, which is why the `+3`/`+4` case medians (446, 447) flatten rather than
continuing to fall as the deterministic path does.

Expressed as weekly rates, the shipped medians are **452.4 / 449.0 / 446.0 / 447.0** cases per week
and **235.4 / 234.0 / 233.0 / 231.0** deaths per week — i.e. the two flat observed weeks carried
forward almost unchanged, with the ratio held at ≈0.52.

### 7.2 How much each judgment call is worth (`numbers_windowcheck_2026-11-17.py`)

35 one-parameter-at-a-time variants, 60 000 paths each (so its base medians differ from the shipped
200 000-path run by at most one count). % move in the `+1` and `+4` `new` medians and the `+4`
cumulative median (base: cases +1 517, +4 448, cum+4 13 261; deaths +1 270, +4 232, cum+4 6 550):

| variant | cases +1 | cases +4 | **cum cases +4** | deaths +1 | deaths +4 | **cum deaths +4** |
|---|---|---|---|---|---|---|
| `GROWTH_PERSISTENCE_WEIGHT` 0.00 (full trend) | −3.7% | **−8.3%** | −0.8% | −3.7% | **−7.8%** | −0.8% |
| `GROWTH_PERSISTENCE_WEIGHT` 0.50 | −1.0% | −2.0% | −0.2% | −1.1% | −2.2% | −0.2% |
| `GROWTH_PERSISTENCE_WEIGHT` 0.80 | +1.0% | +1.8% | +0.2% | +0.7% | +1.7% | +0.2% |
| `GROWTH_PERSISTENCE_WEIGHT` 1.00 (flat) | +1.9% | **+4.5%** | +0.5% | +1.5% | +4.3% | +0.5% |
| `LEVEL_WEIGHTS` pure 28 d | +3.1% | **+2.9%** | +0.4% | +3.0% | +3.0% | +0.5% |
| `LEVEL_WEIGHTS` long-lean 14:.3/21:.3/28:.4 | +1.4% | +1.3% | +0.2% | +1.1% | +1.3% | +0.2% |
| `LEVEL_WEIGHTS` 7-heavy .4/.25/.2/.15 | −1.0% | −1.1% | −0.1% | −1.1% | −0.9% | −0.1% |
| `LEVEL_WEIGHTS` equal4 7/10/14/21 | −0.8% | −0.9% | −0.1% | −1.1% | −0.9% | −0.1% |
| `LEVEL_WEIGHTS` pure 7 d | −0.4% | −0.4% | −0.1% | −0.7% | −0.4% | −0.1% |
| `LEVEL_WEIGHTS` equal6 +42 | +0.0% | +0.0% | +0.0% | −0.4% | +0.0% | +0.0% |
| `GROWTH_DROP_MAX_INFLUENCE` True (§5.4) | +0.4% | +0.9% | +0.1% | +0.4% | +0.9% | +0.1% |
| `GROWTH_WEIGHTS` drop the 10-day window | −0.4% | −1.1% | −0.1% | −0.7% | −1.3% | −0.1% |
| `RHO_WEIGHTS` short 7:.5/10:.3/14:.2 | — | — | — | **+1.9%** | +1.7% | +0.3% |
| `RHO_WEIGHTS` prev 7:.35/10:.3/14:.25/21:.1 | — | — | — | +1.1% | +1.3% | +0.2% |
| `RHO_WEIGHTS` long 14:.2/28:.3/42:.3/56:.2 | — | — | — | −1.5% | −1.3% | −0.2% |
| `RHO_WEIGHTS` 28-heavy 14:.2/28:.5/56:.3 | — | — | — | −1.1% | −0.9% | −0.1% |
| `RHO_BETA` +0.010 / −0.010 per week | — | — | — | +0.4% / −0.7% | **+3.4% / −3.4%** | +0.3% / −0.3% |
| `RHO_BETA` +0.006 (the long-window slope) | — | — | — | +0.0% | +2.2% | +0.2% |
| `DAMP` 0.70 / 1.00 | +0.0% / +0.0% | +0.4% / −0.9% | +0.0% / −0.1% | +0.0% / −0.4% | +0.4% / −0.9% | +0.0% / −0.0% |
| `DUMP_HAZARD` 0 / 0.008 | −0.6% / +0.8% | −0.9% / +1.1% | −0.2% / +0.3% | −0.7% / +0.7% | −0.9% / +1.3% | −0.2% / +0.3% |
| `WEEKDAY_SHRINK` 0.00 / 1.00 | −0.4% / **+1.0%** | −0.2% / +0.0% | ±0.0% | +0.0% / −0.4% | −0.4% / +0.0% | ±0.0% |
| `MISS_PROB` 0.00 | +0.8% | −0.9% | +0.0% | −0.4% | +0.0% | +0.0% |
| `WIN_SHOCK_SD` 0.090 / 0.125, `GROWTH_SD` 0.0140 / 0.0180, `LEVEL_LOGSD` 0.075, `K_DAY_*` at last round's values, `RHO_EPS_SD` 0.025, `RHO_SLOPE_SD` 0.025, `DEATH_ONLY_MISS_PROB` 0.035 | ≤0.2% | ≤0.2% | ≤0.0% | ≤0.4% | ≤0.4% | ≤0.0% |

**This round is far less knife-edge than the last.** The largest single exposure is the growth
shrinkage at 8.3% of the `+4` new-case median (it was 14.5%), followed by the level-window choice
at 3.1% and the ratio drift at 3.4% on deaths. **No variant moves a `+4` cumulative median by more
than 0.8%**, against 1.6% last round. That is the honest reflection of a week in which the data
stopped posing a hard question and simply repeated itself.

### 7.3 Why the bands widen the way they do

Relative 90% interval width (hi90 − lo90, as a % of the median):

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases, new | 61.5% | 84.0% | 105.4% | 124.2% |
| deaths, new | 63.2% | 84.2% | 106.0% | 127.3% |
| cases, cumulative | 2.7% | 4.8% | 7.5% | 10.7% |
| deaths, cumulative | 2.9% | 5.1% | 7.9% | 11.2% |

(All are narrower than last round's 68.6 / 93.7 / 117.0 / 139.6% for cases, by design — §3.1.)

- **`+1` is the narrowest** even though its window is 8 days rather than 7: the level is pinned by
  five trailing windows and the growth draw has had almost no time to act, so its width is set
  almost entirely by the one window shock (0.105) plus counting noise. Scaled to the 8-day window,
  the last four observed weeks are 521 / 518 / 575 / 582 cases and 280 / 251 / 299 / 320 deaths —
  **all four inside the `+1` 90% interval for both metrics**, which the validator checks
  explicitly. The directly observed 8-day spans ending on the last four Saturdays are 498 / 506 /
  591 / 549 cases and 266 / 265 / 300 / 305 deaths (diag2 Q5); the `+1` medians of 517 and 269 sit
  just above the two most recent of each.
- **`+2` to `+4` widen because the growth draw compounds**: a path drawing the 95th-percentile
  weekly factor runs ×1.19 per week, and the damped drift integral over 29 days is 21.10
  day-equivalents, so by `+4` the spread of plausible levels is **×0.59 to ×1.69** before any
  counting noise. The `+4` band 252–807 is a factor of 3.2.
- **Deaths are slightly wider than cases at every horizon** because they carry the case
  uncertainty through `DEATH_CASE_NOISE_SHARE` **and** their own ratio slope and ratio noise on
  top. The gap is smaller than last round (127.3 vs 124.2% at `+4`, against 142.2 vs 139.6%)
  because `RHO_EPS_SD` was trimmed and `K_DAY_DEATHS` raised.
- **Cumulative bands are far narrower in relative terms** and grow more slowly, because the anchor
  (11 376 / 5 568) is known exactly and the independent window shocks partly average out across
  the four weeks — reporting wobble mostly re-allocates counts between weeks rather than creating
  them.

---

## 8. Calibration (`numbers_backtest_2026-11-17.py`, `numbers_sweep_2026-11-17.py`)

**17 rolling origins, 2026-07-14 → 2026-11-10** (Tuesdays, as 2026-11-17 is), replaying the
**whole shipped procedure** (same frame rule, same estimator, same Monte Carlo) and scored against
the series as it now stands. A `new` increment at `+2..+4` is scored against the increment from
the *previous horizon*, not from the anchor; only fully observed windows are scored.

Scored with the **parameters that actually ship** (`numbers_backtest_shipped_2026-11-17.json`):

| | n | central bias | relMAE | relWIS | cov50 (nom. 0.50) | cov90 (nom. 0.90) |
|---|---|---|---|---|---|---|
| cases / new | 62 | −0.0032 | 0.1821 | 0.1421 | **0.61** | **0.90** |
| cases / cumulative | 62 | −0.0083 | 0.0397 | 0.0323 | 0.56 | 0.81 |
| deaths / new | 62 | +0.0086 | 0.2065 | 0.1560 | **0.50** | 0.92 |
| deaths / cumulative | 62 | −0.0103 | 0.0486 | 0.0395 | 0.48 | 0.79 |

By horizon (`new`): bias −0.047 / −0.018 / +0.021 / +0.041 (cases) and −0.023 / −0.013 / +0.032 /
+0.047 (deaths) at +1 / +2 / +3 / +4; cov90 0.82 / 0.88 / 1.00 / 0.93 (cases). The `+1` row is the
weakest on coverage in both metrics (0.82 against nominal 0.90) — a known property of the
bridging-interval horizon, where a single reporting wobble has nowhere to average out. By regime:
cases bias −0.031 (decline) / +0.019 (plateau), relWIS 0.188 / 0.104.

**Compared with the previous parameter set** (`WIN_SHOCK_SD` 0.125, `GROWTH_SD` 0.0180,
`LEVEL_LOGSD` 0.075) the trim moves cases cov50 from 0.66 to 0.61 and cov90 from 0.94 to 0.90, and
deaths cov50 from 0.53 to 0.50, with relWIS improving 0.1435 → 0.1421 and 0.1564 → 0.1560. The
width grid (`numbers_sweep_2026-11-17.py` PART W2) shows the next step down
(`WIN_SHOCK_SD` 0.095 / `GROWTH_SD` 0.0150) takes deaths cov50 to 0.48 and cases cov90 to 0.89,
i.e. past nominal on both, which is why the trim stops here.

**Cumulative coverage is the known weak point** (cov90 0.81 / 0.79 against nominal 0.90), as in
every prior round. It is a consequence of anchoring on a known value: a path that draws a level
error carries it through all four cumulative horizons, so the cumulative intervals are narrow in
relative terms and a single persistent mis-estimate of the level fails all four at once. Widening
the cumulative bands alone would break the `+1` identity `cumulative = anchor + new`, which the
specification requires exactly, so this is accepted and recorded rather than patched.

---

## 9. Where the forecast is thin, and what would change it

1. **`+4` (2026-12-13) is 29 days from the anchor.** The published rolling-origin evaluation of
   this outbreak recommends 21 days as the longest routine horizon and did not evaluate 28. The
   `+4` row is the weakest in the file, and its 90% band (252–807 new cases) is correspondingly
   wide. Treat it as a range, not a number.
2. **The ratio level is the biggest single open question.** I moved ρ from 0.499 to 0.520 on a
   level shift that every window shows, while explicitly declining to add a trend that no window
   supports at t > 1.3. If the next two weeks print ratios near 0.54 again, the "no drift" call
   will need revisiting; if they revert to 0.49, this round's ρ will look 4% high on deaths. The
   exposure is ±3.4% on the `+4` deaths median (§7.2).
3. **Two flat weeks are not a plateau.** The level stepped down ~10% three weeks ago and has held
   twice. Three readings are not enough to distinguish "a new level" from "the middle of a slow
   decline" from "a pause before re-acceleration" — which is precisely what the September–October
   record contains an example of. The symmetric damped-growth term carries all three.
4. **The plateau-regime bias is now positive in two consecutive backtests** (+0.012 last round,
   +0.019 this round) at the shipped shrinkage. It remains 0.25 SE from zero and the proper score
   argues the other way (§5.2), so I have not moved the knob — but a third consecutive positive
   reading would be hard to keep calling noise.
5. **`+1` interval coverage is the weakest cell in the backtest** (0.82 against nominal 0.90 for
   both metrics), and `+1` is an 8-day bridging window this round, which is the configuration that
   produced that reading. The width is set almost entirely by one shared reporting shock; if a
   sitrep is missed or a batch is harmonised in that window, it will land outside the band.
6. **Under-ascertainment is deliberately not modelled.** ECDC states the outbreak is "likely
   larger than reported". This file forecasts what the series will *print*, not what is happening;
   a step-change in ascertainment would move the printed counts and is carried only as the
   regime-shift term and the reclassification hazard.
7. **A permanent gap is possible.** 2026-11-02 is still blank two weeks on. If a horizon Sunday
   goes unreported, the realised "increment to that date" will be measured to the last reported
   day; `MISS_PROB = 0.05` carries that, with the missed counts re-allocated to the next window.

---

## 10. Self-check

Run by `numbers_validate_2026-11-17.py`, which re-derives the frame from the series independently
of the model module. **1 129 checks, 0 failures.**

- Header matches the specification exactly; 16 data rows; LF line endings; no duplicates; the
  metric × type × horizon grid is complete.
- All values are non-negative integers and ascending across the 19 quantile levels in every row.
- `new` at `+1` covers the 8-day bridging interval 2026-11-15 … 2026-11-22; `new` at `+2..+4`
  covers the 7 days ending on each horizon date.
- Every cumulative quantile is ≥ the anchor and non-decreasing across horizons; at `+1`,
  `cumulative = anchor + new` holds at **all 19 quantiles for both metrics**.
- `+4` cumulative medians sit within 0.25% of anchor + Σ(new medians) (cases +24 on 13 235,
  deaths +15 on 6 535) — close, but deliberately not equal, since quantiles do not add.
- The last four observed weeks, scaled to the 8-day `+1` window, all fall inside the `+1` 90%
  interval for both metrics, and the `+1` median is within 25% of the latest scaled week.
- 90% widths are non-decreasing across horizons for both `new` (+2..+4) and `cumulative` (+1..+4).
- Every current-outbreak figure traces to `data/processed/DRC_numerical_data_daily.csv`; every web
  input is cited with URL and date in §1.2 and none supplies a count this forecast depends on.
