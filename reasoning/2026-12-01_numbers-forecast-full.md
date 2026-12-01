# DRC — reported confirmed case & death numbers forecast
## Round 2026-12-01 (2026 Bundibugyo virus disease outbreak)

**Scope.** This file forecasts **reported confirmed counts only** — what the DRC national INSP
sitrep series prints on each horizon date. It is not a forecast of infections, of
under-ascertainment, of curve-shape change, or of spillover. Nothing operational, biological,
clinical or laboratory-related is used or recorded anywhere in this round.

| | |
|---|---|
| `forecast_date` | **2026-12-01** |
| Information cutoff | **2026-12-01T01:00Z** |
| `anchor_date` | **2026-11-29** (a **Sunday**) |
| anchor, confirmed cases | **12 366** |
| anchor, confirmed deaths | **6 082** |
| horizons `+1..+4` | 2026-12-06, 2026-12-13, 2026-12-20, 2026-12-27 |
| `days_from_anchor` | **7, 14, 21, 28** |
| window lengths | **7 d at every horizon** — no bridging interval this round |
| CSV | `forecasts/numbers/2026-12-01_full.csv` (16 rows) |

**Headline.** The plateau held for a fourth week and the mid-November dip did not persist. On the
anchor-aligned (now **Sunday**) grid the last five weeks printed **472 / 458 / 442 / 454 / 480**
confirmed cases — the newest is the *highest* of the five, and every trend slope from 4 to 12 weeks
has |t| ≤ 1.15 (§4.1, diag Q9). The weighted quasi-Poisson fit reads **r_fit = +0.000655/day**, the
flattest of any round, so after the standing 0.65 shrinkage the central path is **flat at
≈ 464 reported cases per week**, with a death ratio at the weighted straddle **ρ = 0.5203** giving
**≈ 241 reported deaths per week**. Published medians: **461 / 466 / 466 / 467** cases and
**241 / 242 / 243 / 243** deaths. No turning point is imposed in either direction: ECDC's
2026-11-26 update still reports geographic expansion (**69 of 178 health zones**, 68 a week
earlier) and that the outbreak is "likely larger than currently reported", while UKHSA's week 47
edition says "sustained, high-level transmission continues" nationally.

**The one substantive change: the intervals are narrower.** Three independent readings — the live
record of 18 shipped rounds, the rolling-origin backtest, and the backtest restricted to the
plateau regime — all said the published intervals have been too wide, and this round acts on that
rather than nudging a single knob for a fourth time. The core spread block is cut by 15%, the
drift block by 20%, and the drift's degrees of freedom go 5 → 4 so the *far tail is not narrowed
with the core*. The `+1` 50% width falls from 23.4% of the median to **21.0%**, the `+4` 90% width
from 133% to **107%**, and the backtest's proper score improves for both metrics (§7).

---

## 1. Sources

### 1.1 In-repo — the only source of current-outbreak figures

| File | Use |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | **The reference series.** 191 DRC rows dated on or before the cutoff, 2026-05-14 → 2026-11-29; **189** carry both cumulative metrics. Columns used: `national_cumulative_confirmed_cases`, `national_cumulative_confirmed_deaths`; `national_cumulative_recovered_cases` only for the outcome-balance diagnostic (§4.5); `national_suspected_cases_in_isolation` only for the leading-indicator test in §4.7, which comes back **null** and changes nothing. |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance: the series is assembled from the INRB-UMIE/BDBV2026-Data GitHub repository (`insp_sitrep/processed/…__daily.csv`). |
| `forecasts/numbers/*_full.csv` (18 prior rounds, newest 2026-11-24) | Scored in §3. No `prior_forecasts/` mount this round, so the in-repo CSVs are the backtest material. |
| `reasoning/2026-11-24_numbers-forecast-full.md` | The prior round, used as a prior and not as a template. Its model architecture is carried forward; every parameter was re-estimated and seven were changed (§3.3). |

**Anchor derivation.** The latest date on or before the cutoff on which the series reports either
cumulative metric is **2026-11-29** (cases 12 366, deaths 6 082); both metrics are present on that
row. `numbers_validate_2026-12-01.py` re-derives this from the raw CSV without importing the model
and confirms it.

**2026-11-29 is a Sunday**, so for the first time in this task's run the four horizon windows are
**all exactly 7 days** — `+1` is not a bridging interval, no 9/7 or 10/7 scaling is applied
anywhere, and the weekday profile is arithmetically irrelevant to every published figure (a window
containing one of each weekday sums to the same total whatever the profile is, because the measured
relatives are renormalised to mean 1). This removes the single largest source of round-specific
adjustment that the last several rounds carried.

**Gaps.** 11 of the 200 days from 2026-05-14 to the anchor carry no row for either metric (5.5%).
Exactly one falls in the last 30 days — **2026-11-02**, which is **still blank four weeks on**
(diag Q1), so it is a permanent hole and not a pending backfill. Every rate in this round divides
by the **true span in days**, never by the number of rows. There are **zero** deaths-only and
**zero** cases-only blanks in the whole record.

**Revisions.** `numbers_diag_2026-12-01.py` Q1 diffs the series against its own git blob from the
2026-11-24 commit: the file gained **9 new rows** (2026-11-21 … 2026-11-29) and carried
**zero retrospective revisions** to any earlier value. That matters for §6: there is no live
evidence of a reporting regime moving under the series, which is part of why `REGIME_SHIFT_SD`
comes down.

### 1.2 Web — corroboration and population-level context; never a count this forecast depends on

| Source | Published / retrieved | What it contributed |
|---|---|---|
| [ECDC — Updates for Ebola disease outbreak caused by Bundibugyo virus, Multi-country, 2026 (event 2026-EIP-00026)](https://www.ecdc.europa.eu/en/public-health-events/2026-EIP-00026), and the [2026-11-26 update](https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-11-26) | updates through 2026-11-26; retrieved 2026-12-01 | **Exact, independent confirmation of the in-repo series.** Read against each update's parenthetical data cut-off, ECDC reproduces the series row for row: cut-off **24 Nov → 12 021 / 5 904**, 16 Nov → 11 504 / 5 630, 14 Nov → 11 376 / 5 568, 11 Nov → 11 197 / 5 471, 10 Nov → 11 114 / 5 433, 9 Nov → 11 042 / 5 387, 8 Nov → 10 990 / 5 354. **All seven match the in-repo rows exactly; no disagreement this round.** Its own stated increment, "517 new confirmed cases since the 19 November update", is exactly the in-repo 11 504 → 12 021. The newest update stops at a 24 Nov cut-off, **five days short of the anchor**, so it contributes no figure the repo does not already have. Qualitative: 8 provinces; **69 of 178 health zones** (68 in the 2026-11-19 update — still expanding); **85.1% of identified contacts under follow-up** (81.6% a week earlier — improving); "community transmission is ongoing"; the outbreak "likely larger than currently reported, given gaps in epidemiological information and limited contact follow-up"; DRC's figures "under continuous review and harmonisation". |
| [UKHSA — Outbreaks under monitoring, week 47 (week ending 22 November 2026)](https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-47-week-ending-22-november-2026) | most recent edition at the cutoff (no week 48 published) | **11 762 confirmed cases / 5 775 confirmed deaths as of 2026-11-20 — identical to the in-repo row** — and the stated increase of **+386 cases / +207 deaths** since week 46 is exactly the in-repo 2026-11-14 → 2026-11-20 increment (11 762 − 11 376 = 386; 5 775 − 5 568 = 207). **68 health zones across 8 provinces.** Qualitatively it notes "a decrease in cases has been observed in some areas" but that **"sustained, high-level transmission continues"** nationally — i.e. no national decline is claimed. |
| [WHO Disease Outbreak News, 2026-DON622](https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON622) | published 2026-10-23; **still the most recent DON at the cutoff** | Carried for context, not for a count. Its 9 704 / 4 687 as of 2026-10-20 matches the in-repo row exactly. Population-level: "sustained, high-level transmission continues"; the outbreak is "geographically expanding"; and — the point that matters for §6 — **"no approved vaccines or specific treatments currently exist for BVD"**. |
| [Al Jazeera — "Africa CDC says Ebola outbreak in DR Congo still not under control"](https://www.aljazeera.com/amp/news/2026/11/15/africa-cdc-says-ebola-outbreak-in-dr-congo-still-not-under-control) | published 2026-11-15 | Population-level response context only (§6). Africa CDC's director: the outbreak is still serious and **still not under control**; 8 of 26 provinces affected; of $2.9bn pledged, $1.3bn released. No count here is used. |
| [medRxiv 10.64898/2026.07.28.26359159 — "How Predictable Was the 2026 Bundibugyo Virus Disease Outbreak? A Rolling-Origin Evaluation of Short-Term Forecast Models"](https://www.medrxiv.org/content/10.64898/2026.07.28.26359159v1.full) | posted 2026-07-30; **carried forward from prior rounds, not re-fetched this round** | **Methodology only**. 55 rolling origins; the naive "mean of the last seven daily increments" baseline had the best or near-best point accuracy for cases at every horizon; the saturating **Gompertz model was excluded for the worst interval coverage of all candidates**; un-recalibrated 80% intervals decayed to 66.7 / 41.0 / 29.0% coverage at 7 / 14 / 21 days. The authors recommend **21 days as the longest routine operational horizon** — our `+4` is 28 days, which is why §9 flags it as the weakest row. **This round the naive baseline is scored directly against the shipped procedure** (§7.4); it wins on point accuracy by a hair, exactly as the paper predicts. |
| [CDC MMWR 75(22) — "Modeled Scenario Projections for the Ebola Disease Outbreak Caused by Bundibugyo Virus, 2026"](https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm) | published 2026-06-11; **carried forward from prior rounds, not re-fetched this round** | The existing published scenario analysis for this outbreak, consulted for context on what other forecasts assumed. Its most optimistic scenarios have been overtaken by the realised trajectory. **No parameter is taken from it.** |

Nothing operational, biological or clinical was read, retained or used from any of these sources.
Where a page mixed response detail with epidemiological summary, only the population-level summary
was taken.

### 1.3 Code — all under `reasoning/code/`, all executed

| Script | Role |
|---|---|
| `numbers_evidence_2026-12-01.py` | Evidence A–P: trailing-window rates, the anchor-aligned weekly grids, the ratio by window / by 14-day block, weekday relatives with their sampling error, quasi-Poisson growth fits and dispersion φ, NegBin dispersion `k`, the bulk-dump scan, the reporting-gap census, daily relatives, the leave-one-day-out jackknife, the step test, lag-1 autocorrelations, the isolation column, 7-day-span behaviour, and the scoring of all 18 prior rounds. → `numbers_evidence_2026-12-01.json` |
| `numbers_diag_2026-12-01.py` | Round-specific checks Q1–Q9: the git revision/backfill audit; the ratio trend test with a moving-block bootstrap; how unusual this week's move is; mean reversion; **the anchor-day outlier test**; the outcome balance; the right-truncation test; the isolation-pool regression; and **the plateau trend at six window lengths with standard errors**. → `numbers_diag_2026-12-01.json` |
| `numbers_diag2_2026-12-01.py` | Follow-ups R1–R5: the isolation regression re-priced with a **moving-block** standard error; the counterfactual long-horizon bias correction; the December/holiday calendar question; the deaths level cross-checked against six estimators; 7-day-span behaviour. → `numbers_diag2_2026-12-01.json` |
| `numbers_model_2026-12-01.py` | **The model.** The named `PARAMS` block, the estimator `estimate()` and the Monte Carlo `simulate()`. Imported unchanged by the generator, the backtests and the sweeps, so everything scored below is exactly the procedure that ships. |
| `numbers_backtest_2026-12-01.py` | Rolling-origin backtest at **20** historical pseudo-forecast dates (2026-07-14 → 2026-11-24, weekly Tuesdays), each replayed with this round's real **two-day** reporting lag so that **every replayed round has the same structure as the live one** (Sunday anchor, 7/14/21/28-day horizons). PARTS A–E, J, K, L, M. → `numbers_backtest_2026-12-01.json` |
| `numbers_widthsweep_2026-12-01.py` | Separates the near-Gaussian **core** spread block from the heavy-tailed **drift** block and from the **deaths-only** block, and prices a 5 × 3 grid (W1–W3). → `numbers_widthsweep_2026-12-01.json` |
| `numbers_widthpick_2026-12-01.py` | Prices **seven named width candidates** on relWIS and on coverage by metric and horizon, and reports the width each would actually publish at the live anchor. → `numbers_widthpick_2026-12-01.json` |
| `numbers_backtest_final_2026-12-01.py` | Confirmation replay at the **final shipped** parameters, adding bias/coverage **by horizon within the plateau regime** and the **naive persistence baseline** on identical origins and scoring. → `numbers_backtest_final_2026-12-01.json` |
| `numbers_forecast_2026-12-01.py` | **The generator.** Writes the shipped CSV and `numbers_params_2026-12-01.json`. |
| `numbers_trace_2026-12-01.py` | Prints, term by term, every arithmetic line quoted in §3 and §5, and the score of the 2026-11-24 round. |
| `numbers_validate_2026-12-01.py` | Independent self-check: re-derives the anchor and horizons from the series **without importing the model** and tests every specification condition on the CSV. **270 checks, 0 failures.** |

**No value in the CSV was typed by hand.** Every figure is a marginal quantile of the simulated
joint distribution, written by the generator. Run with `python3.13` (the environment's default
`python3` is 3.13 with numpy 2.5.3). The generator is deterministic (seed 20261201, 200 000 paths):
re-running it reproduces the CSV byte for byte.

---

## 2. Frame

- `forecast_date` = **2026-12-01**; information cutoff **2026-12-01T01:00Z**. Only series rows
  dated on or before the cutoff are loaded (`load_series(cutoff)`), and every web source cited was
  published before it (the newest is ECDC's 2026-11-26 update).
- Country = **DRC** only. 16 rows, no Uganda rows. Uganda enters nowhere in this file.
- `anchor_date` = **2026-11-29**, the latest date on or before the cutoff on which the series
  reports either cumulative metric. Anchors: **cases 12 366, deaths 6 082**.
- Horizons are the first four Sundays **strictly after** 2026-12-01: 12-06, 12-13, 12-20, 12-27.
  2026-11-29 is a **Sunday**, so `days_from_anchor` = **7, 14, 21, 28**.
- `new` at `+1` covers **2026-11-30 … 2026-12-06 inclusive = 7 days** — the bridging interval is
  exactly a week, so it needs no adjustment of any kind. `new` at `+2..+4` covers the 7 days ending
  on the horizon date. `cumulative` is the reported cumulative count on the horizon date.
- The reporting lag at the anchor is **2 days** (anchor 2026-11-29, cutoff 2026-12-01), the
  shortest of any round; the backtest in §7 is replayed at the same 2-day lag.

---

## 3. The prior round, scored, and what changed as a result

### 3.1 The 2026-11-24 round, fully observed

Its `+1` horizon was **2026-11-29** over a 9-day bridging window from anchor 2026-11-20. That
window is now **completely observed**, so it is scored outright, not pro-rated
(`numbers_trace_2026-12-01.py` §2):

| | observed | its published median | obs / median | percentile in its own ladder | in 50%? | in 90%? |
|---|---|---|---|---|---|---|
| cases, new | 12 366 − 11 762 = **604** | 564 | **1.0709** | **64.6th** | yes | yes |
| deaths, new | 6 082 − 5 775 = **307** | 298 | **1.0302** | **56.4th** | yes | yes |

**Both calls landed inside the 50% band, both slightly low.** That is the **eighth consecutive** round
whose `+1` case call is inside its 50% band, and **all eighteen** rounds' `+1` case calls have landed
inside their 90% band.

**The one thing it got wrong, and the lesson.** That round's central story was "flat-to-very-slightly
declining: ≈ 439 → 435 → 431 → 431 cases per week". The week that followed printed **480**, about
**9% above** its 439 — because its level estimate had been dragged down by the 2026-11-19/20 low
pair (its `W = 7` window read 63.71 cases/day; the same window now reads 68.57). Its own §4.6
measured that pair at the 1.3rd percentile of comparable day-pairs and *chose not to apply* a
rebound adjustment, citing n = 5 and a per-episode sd of 0.772. **That restraint cost it ~4% on the
`+1` median and was still the right call**: this round's equivalent test (§4.6) finds the rebound
after comparable low pairs is *negative*, not positive, over 25 episodes. The real lesson is
narrower and is acted on: *a short trailing window that straddles an unusual pair of days should not
be allowed to carry 20% of the level on its own*. The equal-five-window blend already does exactly
that job — it is why the shipped `L0` (66.24 cases/day) sits above the `W = 10` reading (64.30,
which still contains the dip) and below the `W = 7` reading (68.57, which no longer does.)

### 3.2 All 18 prior rounds

`new`, observed ÷ published median, DRC rows only, each `new` increment scored against the increment
over **its own window** (the bridging interval at `+1`, 7 days at `+2..+4`), pro-rated where the
window is only partly observed (`numbers_evidence_2026-12-01.py` PART P). Pooled over the **fully
observed** windows, n = 66 per metric:

| | mean log(obs/median) | sd | cov50 | cov90 |
|---|---|---|---|---|
| cases | **+0.0060** | 0.2455 | **0.667** | **0.955** |
| deaths | **+0.0261** | 0.2440 | **0.636** | **0.955** |
| *nominal* | *0* | — | *0.50* | *0.90* |

**The task has been essentially unbiased on cases and the intervals are persistently too wide at
both levels.** The last eight scored `+1` case readings run 1.133, 1.106, 1.039, 1.013, 0.934,
0.987, 0.987, 1.071 — geometric mean 1.032 over eight, and 1.004 over the last six. There is no
central-tendency problem left to fix; there **is** a width problem, and §7 fixes it.

### 3.3 What changed as a result

Seven parameters moved. Five are the width recalibration (§7.2); two are re-measurements.

| parameter | 2026-11-24 | 2026-12-01 | why |
|---|---|---|---|
| `LEVEL_LOGSD` | 0.075 | **0.060** | the anchor day is no longer an outlier (0.075 → 0.070 by the stated symmetric rule, §4.6), then × 0.85 for the recalibration |
| `GROWTH_SD` | 0.0190 | **0.0146** | the "1.75 × fit-spread" rule would give 0.0182; the backtest prices that too wide (§7.2) |
| `GROWTH_DF` | 5 | **4** | fattens the far tail so the narrowing comes out of the **core**, not out of the protection against a regime break |
| `RW_SD` | 0.0145 | **0.0123** | × 0.85 recalibration |
| `REGIME_SHIFT_SD` | 0.050 | **0.042** | × 0.85, independently supported by **zero** revisions and 7/7 exact ECDC agreement |
| `WIN_SHOCK_SD` | 0.085 | **0.075** | 0.085 → 0.088 to pay back the width the higher `K` removes, then × 0.85 |
| `K_DAY_CASES` | 22 | **27** | re-measured: 17.8 / 24.1 / 26.9 / 31.1 / 30.6 at 14/21/28/35/56 days, 21–56 d mean 28.2 |
| `K_DAY_DEATHS` | 60 | **70** | re-measured: 52.7 / 66.9 / 71.5 / 79.2 / 63.2, 21–56 d mean 70.2 |

One **structural** change was also made, and it is a correctness fix rather than a tuning move. The
missed-sitrep mechanism previously ran only for horizons `+1..+3`, pushing a missed day's count into
the following window. **The final horizon had no such branch at all**, so a missing 2026-12-27 row —
which would leave the reported cumulative at its 2026-12-26 value and never be made up inside the
forecast — was not modelled. It now is, *without* a push-forward, which is the correct asymmetry and
fattens only the lower tail at `+4`. Its effect is small and measurable: the backtest's `+4` case
bias improves from −0.0596 to −0.0517.

Nothing in the central machinery changed. `LEVEL_WEIGHTS`, `GROWTH_WEIGHTS`,
`GROWTH_PERSISTENCE_WEIGHT` (0.65), `DAMP`, `RHO_WEIGHTS`, `RHO_ADJ` (1.000), `RHO_BETA` (0.000),
`RHO_SLOPE_SD`, `RHO_EPS_SD`, `MISS_PROB`, `DUMP_HAZARD` and `DIP_REBOUND_ADJ` are all held, each
re-measured and re-justified in §4 and §6.

---

## 4. What the series says

### 4.1 Cases: a flat plateau, with the newest week the highest of five

Weekly increments on the **anchor-aligned (Sunday)** grid — which this round is also the true
horizon grid — newest first:

```
480   454   442   458   472   508   486   463   487   383   475   572   586
11-29 11-22 11-15 11-08 11-01 10-25 10-18 10-11 10-04 09-27 09-20 09-13 09-06
```

The week-on-week log change is **+0.0557** — against a record sd of 0.1937 that is **z = +0.29**,
and **17 of the other 24** week-on-week changes in the record are further from zero (diag Q3).
Nothing happened.

**The plateau is flat at every window length** (diag Q9, log-linear regression on the weekly series
with the regression standard error):

| weeks back | 4 | 5 | 6 | 8 | 10 | 12 |
|---|---|---|---|---|---|---|
| slope /week | +0.0168 | +0.0025 | −0.0124 | −0.0064 | +0.0064 | −0.0054 |
| se | 0.0146 | 0.0118 | 0.0116 | 0.0068 | 0.0087 | 0.0080 |
| **t** | +1.15 | +0.21 | −1.08 | −0.93 | +0.73 | −0.67 |
| mean level | 458.5 | 461.2 | 469.0 | 470.4 | 463.3 | 473.3 |

Six windows, six slopes, **alternating in sign and every one of them |t| ≤ 1.15**. There is no
trend to extrapolate in either direction, and the mean level is stable at 458–473 across all of
them.

Trailing-window mean daily case rates (evidence A):

| W | 5 | 7 | 9 | 10 | 12 | 14 | 18 | 21 | 24 | 28 | 35 | 42 | 56 | 84 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cases/day | 69.0 | **68.6** | 67.1 | 64.3 | 62.8 | 66.7 | 64.9 | 65.5 | 65.1 | **65.5** | 65.9 | 67.0 | 67.2 | 67.6 |

The short/medium split that dominated October has **closed**: the five level windows read
68.57 / 64.30 / 66.71 / 65.52 / 65.50, a top-to-bottom spread of **6.6%**, and `W = 7` is now the
*highest* rather than the lowest. The `W = 10` and `W = 12` dips are simply the 19–20 Nov low pair
sitting inside those windows.

### 4.2 Growth: the flattest fit of any round

Interval-censored quasi-Poisson fits of log(daily rate) over the last W days (evidence E), with last
round's reading beside each:

| W | 10 | 14 | 21 | 28 | 42 | 56 |
|---|---|---|---|---|---|---|
| cases, r/day **this round** | **+0.02236** | −0.00758 | +0.00054 | −0.00008 | −0.00244 | −0.00109 |
| weekly factor | ×1.169 | ×0.948 | ×1.004 | ×0.999 | ×0.983 | ×0.992 |
| dispersion φ | 2.92 | 4.98 | 3.91 | 3.43 | 3.22 | 3.16 |
| cases, r/day *2026-11-24* | *−0.02866* | *−0.00007* | *−0.00182* | *−0.00923* | *−0.00391* | *−0.00115* |
| deaths, r/day | +0.02316 | −0.00976 | −0.00352 | +0.00029 | −0.00372 | +0.00004 |

Weighted, term by term (`numbers_trace_2026-12-01.py` §4):

```
r_fit = 0.10(+0.022357) + 0.15(−0.007578) + 0.20(+0.000535)
      + 0.25(−0.000084) + 0.15(−0.002439) + 0.15(−0.001094)
      = +0.0022357 − 0.0011368 + 0.0001070 − 0.0000209 − 0.0003658 − 0.0001641
      = +0.000655 /day      (weekly ×1.0046)
```

**The `W = 10` fit is again the outlier, and this round it is positive** — the *same* 19–20 Nov low
pair that made it −0.0287 last round now sits at the *start* of the window instead of its end, and
flips the sign. That is a clean demonstration of why a 10-day fit cannot carry a forecast, and why
its weight is 0.10 and its post-shrinkage contribution only +0.0008/day.

**The jackknife points the other way this round.** 2026-11-29 (+48 against a 71.0/day trailing base)
is the most influential observation in **all six** windows, and dropping it in each takes the
weighted `r_fit` from **+0.000655 to +0.006429** (evidence K) — i.e. the anchor day is holding the
fit *down* by about 0.0058/day (weekly ×0.96). Last round the same test moved the fit the opposite
way. Both readings point at the same conclusion: **the fitted growth rate at this anchor is a
single-day artefact in whichever direction it happens to point, and must be shrunk hard.**

**The step test is not significant, and the two cuts disagree in sign.** The last 12 days run at
**62.75 cases/day** against **67.50** over the 14 before — ratio 0.9296, z = −1.49 under Poisson and
**z = −0.95** once the measured over-dispersion is allowed for (evidence L). But the anchor-aligned
weekly grid reads **+0.0557** over the same period. A 12/14-day split that cuts mid-week and a
clean weekly grid giving opposite signs is the signature of noise, not of a change.

### 4.3 Weekly moves still mean-revert

`numbers_diag_2026-12-01.py` Q4, lag-1 autocorrelation of week-on-week log changes:

| | whole record (25 weeks) | last 16 weeks |
|---|---|---|
| cases | **−0.125** | **−0.190** |
| deaths | **−0.178** | **−0.215** |

All four negative. A week that moves up or down is, if anything, partly undone the following week.
This is a *measured* property of the series and is the standing argument for
`GROWTH_PERSISTENCE_WEIGHT = 0.65` rather than extrapolating a fitted weekly trend.

Daily-increment lag-1 autocorrelation is weakly **positive** — +0.158 / +0.155 / +0.190 for cases
over 28 / 56 / 84 days — so there is **no automatic catch-up at the daily scale** either: a low day
tends to be followed by another low day, not by a compensating high one. That cuts against reading
the anchor day as a backlog that must be repaid, and is why §4.6 applies no rebound.

### 4.4 Deaths: the tightest ratio reading of the record

Trailing-window deaths/cases ratios at this anchor (evidence C):

| W | 7 | 10 | 14 | 21 | 28 | 35 | 42 | 56 | 84 |
|---|---|---|---|---|---|---|---|---|---|
| ρ | **0.521** | 0.513 | 0.524 | 0.529 | **0.521** | 0.518 | 0.526 | 0.514 | 0.503 |

Every window from 7 to 42 days reads **0.513–0.529** — a spread of 3%, the tightest of the whole
record (it was 0.510–0.545 last round). The Sunday weekly grid, newest first:

```
0.521  0.526  0.541  0.498  0.506  0.561  0.455  0.503  0.460  0.501
11-29  11-22  11-15  11-08  11-01  10-25  10-18  10-11  10-04  09-27
```

14-day blocks (diag Q6): **0.524 / 0.519 / 0.535** / 0.478 / 0.478 / 0.483. That is a **level step**
from ≈0.48 to ≈0.52 that happened in mid-October and has now held for three consecutive blocks with
no further movement.

**Is there a live drift on top of that step?** diag Q2 regresses log(weekly ρ) on week number:

| weeks | 4 | 6 | 8 | 10 | 12 | 14 |
|---|---|---|---|---|---|---|
| slope /week | +0.0109 | −0.0049 | +0.0101 | +0.0110 | +0.0096 | +0.0064 |
| se | 0.0172 | 0.0114 | 0.0096 | 0.0066 | 0.0047 | 0.0039 |
| **t** | +0.63 | −0.43 | +1.04 | **+1.68** | **+2.06** | +1.66 |

The 10–14 week slopes reach t ≈ 1.7–2.1, but **the 4- and 6-week slopes — the only ones that could
carry a *live* trend — are ≈0 and of opposite signs.** The longer slopes are picking up the
mid-October *level step*, which the level estimate already contains. A moving-block bootstrap (block
length 3, 20 000 resamples of the detrended weekly ratios) puts the observed last-4-week mean of
**0.5215 at the 88.6th percentile** of a **no-trend** resample — 11.4% of no-trend resamples reach
it or exceed it. Suggestive, but not enough to impose a drift on top of a level that has already
moved and then stopped.

**Conclusion carried into the model:** keep the **level** at the weighted straddle **ρ = 0.5203**,
impose **no drift** (`RHO_BETA = 0`), and carry a per-path slope wide enough to bracket both a
continued rise and a reversion to September's ≈0.48. The cumulative confirmed CFR for context is
6 082 / 12 366 = **0.4918**.

### 4.5 The outcome balance

Over successive 14-day blocks ending at the anchor (diag Q6):

| block | new cases | new deaths | new recovered | deaths/cases | recovered/cases | unresolved-pool growth |
|---|---|---|---|---|---|---|
| 11-15 → 11-29 | 934 | 489 | 312 | **0.524** | 0.334 | 4.9% |
| 11-01 → 11-15 | 900 | 467 | 275 | 0.519 | 0.306 | 6.1% |
| 10-18 → 11-01 | 980 | 524 | 284 | 0.535 | 0.290 | 7.2% |
| 10-04 → 10-18 | 949 | 454 | 315 | 0.478 | 0.332 | 8.1% |
| 09-20 → 10-04 | 870 | 416 | 333 | 0.478 | 0.383 | 5.8% |

The deaths share sits at 0.52–0.54 across the three most recent blocks and 0.478 in the two before —
the same step, seen a third way. The unresolved pool is still growing (4.9–8.1% per block), which is
consistent with continued transmission and *not* with a resolving epidemic.

### 4.6 Is the anchor day an outlier? (the knob that moved last round)

Daily relatives (a day's increment ÷ its own trailing 7-day mean), last six days (diag Q5, evidence J):

| date | dow | cases rel | deaths rel |
|---|---|---|---|
| 2026-11-24 | Tue | 1.024 | 1.093 |
| 2026-11-25 | Wed | 1.167 | 1.208 |
| 2026-11-26 | Thu | **1.489** | 1.075 |
| 2026-11-27 | Fri | 1.205 | **1.456** |
| 2026-11-28 | Sat | 0.911 | 0.868 |
| **2026-11-29** | **Sun** | **0.676** | 0.740 |

```
2026-11-29 increment       = 12 366 − 12 318 = 48
its trailing 7-day mean    = (12 318 − 11 821) / 7 = 71.00
relative                   = 48 / 71.00 = 0.6761
```

Over 174 daily relatives the mean is 1.086 with sd 0.815 → **z = −0.50**; against the record's **27
Sundays** (mean 0.9794, sd 0.3151) → **z = −0.96**, with **7.4%** of Sundays lower. **Low, but
entirely ordinary.** Last round the equivalent reading for 2026-11-20 was z = −2.1 for a Friday, and
that round widened `LEVEL_LOGSD` from 0.070 to 0.075 explicitly on that basis. Applying the same
rule symmetrically reverses the widening: **0.075 → 0.070**, before the recalibration takes it to
0.060.

**And the right-truncation test is clean this round.** The last two reported days (2026-11-28 +64,
2026-11-29 +48) run at **0.797** of their own trailing 7-day base — **17.0%** of the record's 147
comparable day-pairs are that low or lower (last round the same statistic was 1.3%). Over three days
the relative is 0.979, at the 45th percentile. And in the 25 comparable low episodes the **following
7 days ran at 1.029×** the pre-dip base against **1.125×** for all 147 pairs — i.e. the measured
rebound is **negative**, not positive. `DIP_REBOUND_ADJ` stays at **1.000** and there is nothing to
correct.

### 4.7 The isolation column is not a leading indicator

`national_suspected_cases_in_isolation` ran ≈960–1 060 through early November, spiked to 1 680–2 210
over 2026-11-11 … 11-22, then fell back to 1 092–1 248 from 2026-11-23 on. A column that doubles and
halves within a fortnight while the case curve does neither is a definitional or reporting
discontinuity, not epidemiology.

Regressing log(next week's case rate) on log(isolation pool) and log(this week's case rate) over 150
daily observations gives β = **+0.1049** with a naive OLS t of **+2.675** — which looks significant
until the overlap is paid for. The 150 observations are **7-day windows stepped one day at a time**,
so a moving-block bootstrap (block length 14, 4 000 resamples) is the honest standard error: it
gives **se = 0.216**, i.e. **t = +0.49**. **Null** (diag2 R1). Taken at face value the column's
recent fall would have implied a 5.6% cut to next week's rate; it is not used, and is recorded here
so the decision is visible.

---

## 5. The forecast, arithmetically

### 5.1 Level `L0` — the central weekly case rate

Raw trailing rates, then recentred to the anchor by × exp(r0·W/2) because a trailing mean estimates
the rate at the window's *midpoint*, not at its end:

| W | arithmetic | raw cases/day | recentred | weight |
|---|---|---|---|---|
| 7 | (12 366 − 11 886)/7 = 480/7 | 68.5714 | 68.6265 | 0.20 |
| 10 | (12 366 − 11 723)/10 = 643/10 | 64.3000 | 64.3738 | 0.20 |
| 14 | (12 366 − 11 432)/14 = 934/14 | 66.7143 | 66.8215 | 0.20 |
| 21 | (12 366 − 10 990)/21 = 1 376/21 | 65.5238 | 65.6818 | 0.20 |
| 28 | (12 366 − 10 532)/28 = 1 834/28 | 65.5000 | 65.7106 | 0.20 |

```
L0     = (68.6265 + 64.3738 + 66.8215 + 65.6818 + 65.7106) / 5 = 66.2428 cases/day
L0 × 7 = 463.70 reported confirmed cases per week
```

Sanity: 463.70 sits above the last-3-week mean (458.7) and the last-5-week mean (461.2), below the
last-8-week mean (470.4), and below the single newest week (480). That is exactly where a blended
estimate should land on a flat plateau whose newest point is the highest.

### 5.2 Growth `r0` — flat

`r_fit = +0.000655/day` (§4.2). The shrinkage keeps 35% of it:

```
r0 = (1 − 0.65) × (+0.000655) = +0.000229 /day     → weekly factor exp(7 × 0.000229) = 1.00161
```

A sixth of a percent per week. With `DAMP = 0.85` the drawn rate decays symmetrically toward 0, so a
drawn rebound damps exactly as a drawn decline does — no direction is privileged. **No turning
point is imposed**, in line with §4.1 (every trend |t| ≤ 1.15), §4.3 (weekly moves mean-revert) and
§6 (no published source calls a national decline).

### 5.3 Death ratio `ρ`

| W | arithmetic | ρ | weight | contribution |
|---|---|---|---|---|
| 7 | 35.7143 / 68.5714 | 0.520833 | 0.25 | 0.130208 |
| 14 | 34.9286 / 66.7143 | 0.523555 | 0.25 | 0.130889 |
| 28 | 34.1429 / 65.5000 | 0.521265 | 0.30 | 0.156379 |
| 56 | 34.5357 / 67.1964 | 0.513952 | 0.20 | 0.102790 |

```
ρ            = 0.520267
ρ × L0 × 7   = 0.520267 × 463.70 = 241.25 reported confirmed deaths per week
```

Cross-checked against six independent estimators of the weekly death level (diag2 R4):
trailing 7 d × 7 = **250.0**; 14 d = **244.5**; 21 d = **242.7**; 28 d = **239.0**; mean of the last
3 anchor-grid weeks = **242.7**; mean of the last 5 = **239.0**. The model's 241.25 sits in the
middle of that range, closer to the 21–28 day readings than to the single newest week, which is the
intended behaviour on a plateau.

### 5.4 From the central path to the published quantiles

`simulate()` draws **200 000 paths**. Each path draws **once**: a level multiplier
(lognormal, `LEVEL_LOGSD` 0.060), a growth rate (`r0` + 0.0146 × standardised t(4)), a persistent
regime shift (lognormal, 0.042), and a ratio slope (0.022 × standardised t(5)); then **one
continuous random walk** across all 28 days (`RW_SD` 0.0123/day); then **one reporting shock per
window** (lognormal 0.075) **shared between cases and deaths**, because both come out of the same
sitrep. Reported counts are drawn NegBin around the resulting window means with
`K_DAY_CASES = 27` / `K_DAY_DEATHS = 70` per day, deaths tracking the realised noisy case count with
exponent `DEATH_CASE_NOISE_SHARE = 0.85`. Missed-sitrep and bulk-reclassification hazards are
applied last.

`new` and `cumulative` are accumulated **on each path**, so `cumulative = anchor + cumsum(new)`
holds path by path and the four horizons are genuinely dependent. Published figures are the
**marginal quantiles** of that joint distribution.

### 5.5 The published numbers

Medians (`numbers_params_2026-12-01.json`):

| | +1 (12-06) | +2 (12-13) | +3 (12-20) | +4 (12-27) |
|---|---|---|---|---|
| new cases, median | **461** | **466** | **466** | **467** |
| new cases, mean | 469.5 | 478.6 | 485.9 | 494.2 |
| new deaths, median | **241** | **242** | **243** | **243** |
| new deaths, mean | 245.7 | 249.3 | 253.1 | 258.0 |
| cumulative cases, median | 12 827 | 13 298 | 13 772 | 14 247 |
| cumulative deaths, median | 6 323 | 6 568 | 6 815 | 7 063 |

The `+1` case median of **461** sits just below `L0 × 7 = 463.70` because 5% of paths lose a day (or,
with probability 0.25 of those, two days) to a missed sitrep on 2026-12-06; at `+2..+4` that day is
pushed into the following window, which is why those medians sit a shade higher. Means exceed
medians at every horizon by 2–6%, the ordinary right skew of a multiplicative model plus the
bulk-dump hazard; the skew widens with horizon exactly as it should.

**Cumulative coherence.** At `+1`, cumulative = anchor + new at **every one of the 19 quantiles**
(12 366 + [354 … 603] = [12 720 … 12 969]; 6 082 + [183 … 318] = [6 265 … 6 400]), because a single
increment is a monotone transform of itself. At `+2..+4` quantiles do **not** add: anchor + the sum
of the four `new` medians is 12 366 + 461 + 466 + 466 + 467 = **14 226**, while the published `+4`
cumulative median is **14 247** — a 21-case gap, which is the correct consequence of taking the
median of a sum rather than summing medians.

### 5.6 Dependence between horizons

Spearman rank correlation between the simulated `new` case increments:

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| **+1** | 1.00 | 0.332 | 0.372 | 0.371 |
| **+2** | 0.332 | 1.00 | 0.550 | 0.595 |
| **+3** | 0.372 | 0.550 | 1.00 | 0.673 |
| **+4** | 0.371 | 0.595 | 0.673 | 1.00 |

Cases and deaths **within** a window are correlated 0.817 / 0.850 / 0.883 / 0.899 at `+1..+4`,
because they share the level, the growth draw, the random walk and the per-window reporting shock,
and diverge only through ρ noise and their own counting noise.

Two features are deliberate. Adjacent later windows are more correlated than `+1` is with anything,
because `+1` carries proportionally more one-off counting noise relative to the persistent
components. And the correlations are **lower than last round** (0.332 vs 0.475 at `+1`/`+2`) — a
direct, expected consequence of the recalibration, which cut the *persistent* components (level,
regime, drift) harder than the *per-window* ones.

### 5.7 What the distribution says, in plain terms

From the simulated paths: P(the week ending 2026-12-06 comes in below the 480 just reported) =
**0.599**; P(the week ending 2026-12-27 is below 480) = **0.538**; P(it is below 400) = **0.288**;
P(it is above 560) = **0.259**; P(weekly deaths at `+4` below 250) = **0.534**. In other words the
forecast is close to an even bet on which side of the current level each coming week falls, with a
slightly fatter upper tail — which is what a genuinely flat plateau with a right-skewed reporting
process ought to look like.

---

## 6. Interventions, response and what could bend the curve in four weeks

The spec asks which intervention effects the evidence supports **within the forecast window**. The
honest answer is: **none large enough to put into the central path, and the evidence runs slightly
the other way.**

- **No pharmaceutical intervention is available to bend this curve.** WHO's DON622 (2026-10-23)
  states plainly that **"no approved vaccines or specific treatments currently exist for BVD."**
  Nothing published at or before the cutoff changes that. This is recorded as a population-level
  fact about what exists; no clinical, dosing or protocol content is used, sought or stored.
- **Non-pharmaceutical response is improving, slowly, from a low base.** ECDC's 2026-11-26 update
  puts contact follow-up at **85.1%**, up from 81.6% on 2026-11-19, 83.1% the week before that and
  84.0% in week 44. That is a real improvement of about 3.5 points in a week, but it is still below
  the 95% threshold WHO cited in October, and a one-week change in contact follow-up does not show
  up in *reported confirmed cases* within 7–28 days at a magnitude this model could identify.
- **Geographic spread is still widening.** 69 of 178 health zones have reported a case (68 a week
  earlier; 66–68 through November). An outbreak adding health zones is not one whose reported count
  is about to fall away.
- **Explicit institutional assessments decline to call a decline.** Africa CDC, 2026-11-15: "still
  not under control." UKHSA week 47: "a decrease in cases has been observed in some areas" but
  **"sustained, high-level transmission continues"** nationally. ECDC, 2026-11-26: "community
  transmission is ongoing" and the outbreak is "likely larger than currently reported".

The modelled consequence is symmetry, not optimism: `r0 = +0.000229/day` with `DAMP = 0.85` damps a
drawn decline and a drawn rebound identically, and the `GROWTH_SD` draw is a two-sided t(4). A
genuine intervention effect large enough to matter within four weeks would appear in the lower tail,
which is where it belongs given the evidence.

**One risk is named but not quantified.** The series begins 2026-05-14 and therefore contains **no
December and no end-of-year period at all** (diag2 R3). Christmas (2026-12-25) falls inside the `+4`
window. There is no in-series evidence about holiday-period reporting in this outbreak and none is
invented; the generic missed-sitrep hazard (5% per horizon Sunday, with the correct no-push-forward
asymmetry at `+4`) and the per-window reporting shock carry it, and §9 flags it as the largest
unmodelled risk in the `+4` row.

---

## 7. Why the intervals are this wide

### 7.1 The three readings that forced the change

| reading | cases cov50 | cases cov90 | deaths cov50 | deaths cov90 |
|---|---|---|---|---|
| live record, 18 shipped rounds (evidence P) | 0.667 | 0.955 | 0.636 | 0.955 |
| rolling-origin backtest, carried-forward settings | 0.743 | 0.932 | 0.595 | 0.919 |
| the same backtest, plateau regime only | 0.804 | 0.978 | 0.717 | 0.978 |
| **nominal** | **0.50** | **0.90** | **0.50** | **0.90** |

Three independent measurements agreeing in the same direction, over three rounds of gradual
trimming that have not closed the gap. The empirical log-error sd of the shipped median is **0.232**
over all origins, **0.144** over the plateau and **0.057** over the last eight `+1` calls
(`numbers_widthsweep_2026-12-01.json` W1) — a distribution that is **peaked with fat tails**, which
is exactly why a flat global rescale cannot fix cov50 and cov90 at once and why the fix has to be
structural.

### 7.2 How the width was chosen

`numbers_widthsweep_2026-12-01.py` separated the near-Gaussian **core** block (`LEVEL_LOGSD`,
`REGIME_SHIFT_SD`, `WIN_SHOCK_SD`, `RW_SD` — dominates `+1`) from the heavy-tailed **drift** block
(`GROWTH_SD` × Student-t — dominates `+4`) and from the **deaths-only** block (`RHO_SLOPE_SD`,
`RHO_EPS_SD`; W3 showed it moves nothing material and it is held). `numbers_widthpick_2026-12-01.py`
then priced seven named candidates on the proper score and on coverage:

| candidate | core × | drift × | df | cases relWIS | cases cov50/90 | deaths relWIS | deaths cov50/90 |
|---|---|---|---|---|---|---|---|
| A (carried forward) | 1.00 | 1.00 | 5 | 0.1405 | 0.743 / 0.932 | 0.1650 | 0.595 / 0.919 |
| B | 0.85 | 0.85 | 5 | 0.1378 | 0.689 / 0.892 | 0.1637 | 0.541 / 0.878 |
| **C — SHIPPED** | **0.85** | **0.80** | **4** | **0.1369** | **0.662 / 0.892** | **0.1635** | **0.527 / 0.878** |
| D | 0.80 | 0.75 | 4 | 0.1364 | 0.608 / 0.865 | 0.1633 | 0.527 / 0.865 |
| E | 0.85 | 0.90 | 4 | 0.1376 | 0.676 / 0.892 | 0.1635 | 0.541 / 0.892 |
| F | 0.90 | 0.85 | 4 | 0.1376 | 0.662 / 0.892 | 0.1636 | 0.541 / 0.878 |
| G | 0.85 | 0.85 | 4 | 0.1373 | 0.662 / 0.892 | 0.1635 | 0.541 / 0.878 |

**C is taken rather than the grid optimum D.** D buys 0.0005 of relWIS by pushing cov90 to 0.865 —
*below* nominal — and the case for stopping short of the optimum is explicit: 17 of these 20 origins
sit inside one calm stretch, and the three that do not (2026-07-14, 07-21, 07-28, spanning the
2026-07-22 reclassification of +369 in a day) are missed by every candidate. C leaves cases mildly
**conservative** (cov50 0.662 against a nominal 0.50) and puts deaths essentially **on nominal**
(0.527). Dropping `GROWTH_DF` from 5 to 4 is what makes the narrowing come out of the core rather
than the tail: the 99.9th percentile of the standardised growth draw *rises* from 4.57 to 5.07 even
as its scale falls.

The `GROWTH_SD` decision deserves naming, because it breaks a rule the last two rounds used. That
rule — "1.75 × the sd of the six window fits" — would give 1.75 × 0.010411 = **0.0182** here. But
that rule describes the **sampling error of the fits**, not **how far the realised path actually
drifts**, and the rolling-origin backtest is the only direct measurement of the latter. It prices
0.0182 too wide at every horizon. The shipped 0.0146 is still **1.40×** the window-fit sd and
**4.5×** the sd of the five fits with the outlying `W = 10` removed (0.003246).

### 7.3 What the shipped settings score

Confirmation replay at the **final** parameters (`numbers_backtest_final_2026-12-01.py`), 20
Tuesday origins at a 2-day lag so every replayed round has a Sunday anchor and 7/14/21/28-day
horizons — structurally identical to the live round:

| | n | bias | relMAE | relWIS | cov50 | cov90 |
|---|---|---|---|---|---|---|
| cases, all | 74 | −0.0121 | 0.1668 | 0.1368 | 0.649 | 0.878 |
| cases, plateau only | 46 | −0.0359 | 0.1046 | 0.0871 | 0.717 | 0.978 |
| deaths, all | 74 | −0.0117 | 0.2016 | 0.1635 | 0.527 | 0.878 |
| deaths, plateau only | 46 | −0.0350 | 0.1203 | 0.0991 | 0.652 | 0.978 |

By horizon, cases: cov50 0.600 / 0.632 / 0.722 / 0.647 and cov90 0.850 / 0.842 / 0.944 / 0.882 at
`+1..+4`. The sub-nominal cov90 at `+1`/`+2` is entirely the three July origins.

### 7.4 The naive baseline, scored head to head

On identical origins and identical scoring, the naive "persist the trailing 7-day mean" baseline the
medRxiv rolling-origin paper recommends:

| | model relMAE | naive relMAE |
|---|---|---|
| cases, all origins | 0.1668 | **0.1655** |
| cases, plateau only | **0.1046** | 0.1051 |
| deaths, all origins | 0.2016 | **0.1850** |
| deaths, plateau only | **0.1203** | 0.1232 |

**The naive baseline is not beaten on point accuracy, and this is reported rather than buried.** It
wins narrowly over all origins and loses narrowly in the plateau; the four comparisons are within
1–8% of each other. This matches the paper's central finding exactly. The model's contribution here
is not a better point estimate — it is a calibrated *joint distribution* with a coherent
cumulative, which the naive baseline does not provide at all.

### 7.5 How the width changes across horizons

Published interval widths as a percentage of the median:

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases, 50% width | 21.0% | 26.6% | 32.6% | 38.3% |
| cases, 90% width | 54.0% | 71.2% | 89.5% | 107.1% |
| deaths, 50% width | 22.4% | 27.3% | 33.3% | 39.5% |
| deaths, 90% width | 56.0% | 71.5% | 90.5% | 109.1% |

Three things drive the widening. **(i)** The drift term compounds: a drawn growth rate acts on ~3.75
damped day-equivalents at `+1` but ~18 by `+4`, so the drift's contribution to the log-sd roughly
quintuples. **(ii)** The random walk accumulates. **(iii)** The ratio-slope draw acts on 0–1 weeks at
`+1` but 3–4 weeks at `+4`, which is why the deaths rows widen slightly faster than the cases rows.
Counting noise works the other way — it is ∝ 1/√(window mean) and therefore a *shrinking* share —
which is why the widening is sub-linear in the horizon rather than proportional.

Deaths are wider than cases at every horizon by 1–2 percentage points, as they should be: they
inherit essentially all of the case-side variation plus ρ slope, ρ noise, and their own counting
noise. The empirical record agrees — the last eight `+1` log-error sds are **0.057** for cases and
**0.100** for deaths.

**`+1` is narrow this round, for a structural reason worth stating.** At 21.0% of the median it is
the narrowest `+1` interval this task has published, partly from the recalibration and partly
because the bridging interval is **exactly 7 days**: there is no 9-day or 10-day extrapolation of a
weekly rate, no extra weekend, and no scaling assumption to be wrong about.

---

## 8. The one thing the backtest says that this forecast does not do

The backtest shows a monotone **long-horizon over-call**: cases bias +0.022 / +0.008 / −0.034 /
−0.052 at `+1..+4` over all origins, and −0.004 / −0.031 / −0.055 / −0.062 within the plateau. Taken
at face value, the `+4` case median should be cut by 5–6%, from 467 to about 440.

**It is not applied, and here is the reasoning in full.**

- **Where it comes from.** It is the signature of a flat-projection procedure running over a series
  with a slow downward drift. Over the backtest window the weekly level fell from ≈586 (week ending
  2026-09-06) to ≈460–480 now — about −1.5%/week — and a procedure that shrinks the fitted trend by
  65% under-projects that.
- **That drift has stopped.** §4.1: every trend slope from 4 to 12 weeks has |t| ≤ 1.15, and the
  signs alternate (+0.017, +0.003, −0.012, −0.006, +0.006, −0.005 per week). The current anchor
  level (463.7/week) already *is* the post-decline level. Applying −6% now would be extrapolating a
  September-to-October decline that the last nine weeks do not contain — which is precisely the
  "impose a turning point only if the data support it" line.
- **The effective sample is tiny.** The `+4` bias rests on 17 (all) or 10 (plateau) observations
  from **weekly origins whose 4-week windows overlap almost completely** — roughly 1–2 independent
  4-week blocks, not 17. The nominal t-statistics are not interpretable (diag2 R2).
- **Deaths do not show it in the recent regime.** Restricted to origins from 2026-10-06 the `+4`
  bias is −0.066 for cases but only **−0.017** for deaths (n = 5 overlapping windows each). A mechanism that genuinely bent reported
  counts would bend both.
- **It is not load-bearing for coverage.** The `+4` 50% band runs 386–565. A 6% cut to the median
  (467 → 440) stays comfortably inside it, so the decision changes the point estimate and almost
  nothing about the calibration.

This is recorded as the single largest known weakness in the `+4` row. If the next two rounds show
the same `+4` over-call *with a flat anchor-level trend*, it becomes a bias correction rather than a
regime artefact, and should be applied then.

---

## 9. Key assumptions, and where the data are too thin

1. **The series is the truth about what gets reported.** Every current-outbreak figure comes from
   `data/processed/DRC_numerical_data_daily.csv`. ECDC (7 of 7 matching data cut-offs) and UKHSA
   (1 of 1, including its stated +386/+207 increment) reproduce it exactly, so there is **no
   disagreement to record this round**. Both describe the counts as incomplete relative to true
   infections — that is an under-ascertainment statement, not a disagreement with the reported
   series, and this forecast is of the reported series.
2. **Reported ≠ true.** ECDC: the outbreak is "likely larger than currently reported". This forecast
   makes no correction for that and must not be read as an epidemic-size forecast.
3. **No turning point is imposed.** `r0 = +0.000229/day`, essentially flat, with symmetric damping.
   Supported by §4.1 (all trends |t| ≤ 1.15), §4.3 (mean reversion) and §6 (no source calls a
   national decline). A real decline would appear in the lower tail, which has room for it:
   P(`+4` week below 400) = 0.288.
4. **ρ has a level but no drift.** `RHO_BETA = 0`, level 0.5203, per-path slope ±0.022/week covering
   ρ ≈ 0.45–0.60 by `+4`. The 10–14 week regressions reach t ≈ 1.7–2.1 but the 4- and 6-week ones
   are ≈0 and of opposite signs, and a no-trend bootstrap reaches the observed last-4-week mean
   11.4% of the time. **This is the judgment call most likely to be wrong**, and it is wrong in a
   known direction: if the mid-October step continues upward, deaths will print above the median.
5. **One bulk reclassification in 200 days is the base rate.** `DUMP_HAZARD = 0.0030/day` →
   ≈2.1% per window, ≈8.1% over the four weeks. Held, not cut to zero, because ECDC still describes
   DRC's figures as "under continuous review and harmonisation" — though 130 dump-free days and
   suspected-case columns blank since 2026-08-04 argue the 2026-07-22 pathway has closed.
6. **Where the data are genuinely too thin.**
   - **December.** The record contains no December and no end-of-year period (diag2 R3). Christmas
     falls in the `+4` window. This is carried as generic reporting-shock and missed-sitrep risk, not
     as a shift in the central path, because there is no in-series evidence to shift it with.
   - **`+4` at 28 days exceeds the 21-day operational horizon the medRxiv evaluation recommends.**
     Its interval is correspondingly the widest (90% width 107% of the median) and §8 records the
     measured bias it does not correct.
   - **The 2026-11-02 hole** is permanent; it is handled by dividing every rate by the true span.
   - **The isolation column** carries an unexplained doubling-and-halving over 2026-11-11 … 11-23 and
     is not used for anything (§4.7).
   - **A single week's weekday profile** is not identified: the measured spread (sd 0.0804 for cases)
     is indistinguishable from its own sampling error (se 0.0807). It is shrunk to a quarter and, at
     this anchor, has **zero** effect on any published figure because every window is a whole week.

---

## 10. Self-check

`numbers_validate_2026-12-01.py` re-derives the anchor, the horizons and the window lengths from the
raw series **without importing the model** and tests every condition in the specification:
**270 checks, 0 failures.**

- Header matches the specification exactly; **16 rows**; one per metric × type × horizon; `country`
  = `DRC` on every row.
- All values non-negative integers; the 19-quantile ladder is ascending on every row
  (`lo90 ≤ lo80 ≤ … ≤ median ≤ … ≤ hi90`).
- `days_from_anchor` = 7 / 14 / 21 / 28, re-derived from the anchor date; `new` covers 7 days at
  `+1` (no bridging adjustment needed) and 7 days at `+2..+4`.
- Cumulative quantiles are ≥ the anchor on every row and non-decreasing across horizons at every
  quantile; at `+1`, cumulative = anchor + new at **all 19** quantiles, for both metrics.
- Every current-outbreak figure traces to `data/processed/DRC_numerical_data_daily.csv`; every web
  input is cited with URL and date in §1.2; every CSV value is a marginal quantile of the simulated
  joint distribution produced by `numbers_forecast_2026-12-01.py`.
