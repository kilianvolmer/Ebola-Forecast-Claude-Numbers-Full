# DRC — reported confirmed case & death numbers forecast
## Round 2026-12-08 (2026 Bundibugyo virus disease outbreak)

**Scope.** This file forecasts **reported confirmed counts only** — what the DRC national INSP
sitrep series prints on each horizon date. It is not a forecast of infections, of
under-ascertainment, of curve-shape change, or of spillover. Nothing operational, biological,
clinical or laboratory-related is used or recorded anywhere in this round.

| | |
|---|---|
| `forecast_date` | **2026-12-08** |
| Information cutoff | **2026-12-08** (pipeline issue time) |
| `anchor_date` | **2026-12-05** (a **Saturday**) |
| anchor, confirmed cases | **12 758** |
| anchor, confirmed deaths | **6 332** |
| horizons `+1..+4` | 2026-12-13, 2026-12-20, 2026-12-27, 2027-01-03 |
| `days_from_anchor` | **8, 15, 22, 29** |
| window lengths | **8 d at `+1`** (bridging), **7 d at `+2..+4`** |
| CSV | `forecasts/numbers/2026-12-08_full.csv` (16 rows) |

**Headline.** Cases are unchanged: the plateau held for a fifth week and the level estimate is
**456.9 reported confirmed cases per week** against last round's 463.7, a 1.5% drift with every
trend slope from 4 to 12 weeks at |t| ≤ 1.51 on either weekly grid. **Deaths are not unchanged.**
Over the six days 2026-11-30…12-05 reported deaths ran at **41.67/day** against 35.71/day the week
before and 34.14/day the week before that, while the case rate stayed flat — so the trailing
deaths/cases ratio is now **monotone in the window length** (0.627 at 7 d, 0.557 at 14, 0.549 at
28, 0.528 at 56), where last round every window from 7 to 42 days read 0.513–0.529. This round
therefore does the one thing the 2026-12-01 round said it would have to do if its central judgment
call went wrong: it **gives the ratio a level correction and a damped drift** instead of holding it
flat. Published medians: **520 / 455 / 450 / 452** cases (the first over **eight** days; weekly
equivalents 455 / 455 / 450 / 452) and **298 / 262 / 262 / 262** deaths (weekly equivalents
261 / 262 / 262 / 262). Cumulative `+4` medians **14 658** cases and **7 429** deaths.

**The three things that changed, and why.**

1. **The ratio block** (§5). ρ moves from 0.5203 to **0.57022** at the anchor and carries a central
   drift of **+0.0074/week damped at 0.70/week**, so the central ρ runs 0.5724 → 0.5789 across the
   four windows. That is a **+8.7% step in the deaths level** and it is the whole reason the weekly
   deaths median goes 241 → 262.
2. **The `+1` window is eight days, not seven** (§2, §6). The anchor is a Saturday and the first
   Sunday strictly after the forecast date is 2026-12-13, so `+1` bridges 8 days and its median,
   520, is **not** comparable with `+2..+4` without dividing by 8 and multiplying by 7.
3. **Two declared holiday knobs** (§6.3). Christmas falls inside the `+3` window and New Year
   inside `+4`. The series contains no December at all, so there is no base rate; the response is
   two small, named, deliberately-declared judgment calls that widen `+3` and `+4` only.

---

## 1. Sources

### 1.1 In-repo — the only source of current-outbreak figures

| File | Use |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | **The reference series.** 195 DRC rows dated on or before the cutoff, 2026-05-14 → 2026-12-05; all 195 carry both cumulative metrics. Columns used: `national_cumulative_confirmed_cases`, `national_cumulative_confirmed_deaths`; `national_cumulative_recovered_cases` **is used this round**, for the outcome-balance decomposition in §4.5 that supplies the mechanism behind the ratio move; `national_suspected_cases_in_isolation` only for the standing leading-indicator check in §4.8, which again comes back null. |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance: the series is assembled from the INRB-UMIE/BDBV2026-Data repository (`insp_sitrep/processed/…__daily.csv`). |
| `forecasts/numbers/*_full.csv` (19 prior rounds, newest 2026-12-01) | Scored in §3. There is **no `prior_forecasts/` mount** this round, so the in-repo CSVs are the scoring material. |
| `reasoning/2026-12-01_numbers-forecast-full.md`, `reasoning/2026-12-01_all-forecast-full.md` | The prior round, used as a prior and not as a template. Its architecture is carried forward; the ratio block is rewritten and nine parameters moved (§3.3). |
| `data/processed/uganda/` | Checked and **not used**: Uganda's outbreak was declared over on 2026-08-27 and this file forecasts DRC only. |

**Anchor derivation.** The latest date on or before the cutoff on which the series reports either
cumulative metric is **2026-12-05** (cases 12 758, deaths 6 332); both metrics are present on that
row. `numbers_validate_2026-12-08.py` re-derives this from the raw CSV **without importing the
model** and confirms it, together with the horizon dates and the 8/7/7/7 window lengths.

**2026-12-05 is a Saturday**, so the `+1` window `(2026-12-05, 2026-12-13]` is **eight days** and
`+2..+4` are exactly seven. The 2026-12-01 round had a Sunday anchor and four clean 7-day windows;
this round does not, and §6 states exactly what that costs and where.

**Gaps.** 11 of the 206 days from 2026-05-14 to the anchor carry no row for either metric (5.3%).
Three fall in the last 60 days — 2026-10-07, 2026-10-08 and **2026-11-02, still blank five weeks
on** — so a gap is not always backfilled. Every rate in this round divides by the **true span in
days**, never by the number of rows. There are **zero** deaths-only and **zero** cases-only blanks
in the whole record, which matters in §4.3: the deaths move cannot be a deaths-row artefact.

**Revisions.** `numbers_diag_2026-12-08.py` Q1 diffs the series against its own git blob from the
2026-12-01 commit (`ee0cb1d`, 2026-12-01 00:55Z): the file gained **exactly six new rows**
(2026-11-30 … 2026-12-05) and carried **zero retrospective revisions** to any earlier value. The
deaths surge is therefore in the *newly reported* days, not in a restatement of old ones.

### 1.2 Web — corroboration and population-level context; never a count this forecast depends on

| Source | Published / retrieved | What it contributed |
|---|---|---|
| [ECDC — Updates for Ebola disease outbreak caused by Bundibugyo virus, Multi-country, 2026 (event 2026-EIP-00026)](https://www.ecdc.europa.eu/en/public-health-events/2026-EIP-00026) and the [2026-12-03 update](https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-03) | newest update 2026-12-03, data cut-off 2026-12-01; retrieved 2026-12-08 | **Exact, independent confirmation of the in-repo series, and independent corroboration of the ratio move.** Its national totals at the 2026-12-01 cut-off are **12 484 / 6 162**, matching the in-repo row exactly. Its two most recent stated *increments* reproduce the in-repo increments exactly and show the ratio rising on their own: "+517 confirmed cases and 274 deaths" since the 2026-11-19 update (in-repo 11 504 → 12 021 and 5 630 → 5 904; **274/517 = 0.530**), then **"463 more confirmed cases and 258 more deaths"** since the 2026-11-26 update (in-repo 12 021 → 12 484 and 5 904 → 6 162; **258/463 = 0.557**). Qualitative, population level: **8 provinces**; **69 of 178 health zones** — *unchanged* from the 2026-11-26 update, the first week of the autumn with no net new zone; **contact follow-up 81.2%**, down from 85.1% a week earlier and roughly back to the 81.6% of 2026-11-19; "community transmission is ongoing"; the outbreak is "likely … larger than currently reported in terms of the number of affected cases/areas"; DRC's figures are "under continuous review and harmonisation". Ituri is given as 8 320 / 3 932 from 28 of 36 health zones, against 8 140 / 3 843 a week earlier — an **Ituri increment ratio of ≈0.494 against a national 0.557**, i.e. the national ratio rise is coming from outside the epicentre. (Province cut-offs may differ slightly from the national one, so that last figure is treated as indicative only and nothing in the model depends on it.) |
| [UKHSA — Outbreaks under monitoring in 2026](https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026) | searched 2026-12-08; **no edition later than week 47 was retrievable** | No new figure this round. The week 47 edition, used last round, matched the in-repo 2026-11-20 row exactly. Recorded so the absence is visible rather than silent. |
| [WHO Disease Outbreak News, 2026-DON622](https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON622) | published 2026-10-23; **still the most recent DON retrievable at the cutoff** | Carried for context, not for a count. Its 9 704 / 4 687 as of 2026-10-20 matches the in-repo row exactly. Population-level: "sustained, high-level transmission continues"; the outbreak is "geographically expanding". |
| [Gavi VaccinesWork — "Bundibugyo … has no vaccine yet"](https://www.gavi.org/vaccineswork/bundibugyo-rare-virus-causing-deadly-new-ebola-outbreak-drc-has-no-vaccine-yet); [Africa CDC coverage, 2026-10-23](https://allafrica.com/stories/202610230097.html) | 2026; retrieved 2026-12-08 | **Population-level only, for §7.** There is **no licensed vaccine for Bundibugyo virus**; a vaccine trial began in Bunia in October 2026. Nothing clinical, nothing about products, regimens, doses or procedures is taken, stored or used — only the single population-level fact that no licensed countermeasure exists that could bend a national reported-case curve inside four weeks. |
| [Al Jazeera — "Africa CDC says Ebola outbreak in DR Congo still not under control"](https://www.aljazeera.com/amp/news/2026/11/15/africa-cdc-says-ebola-outbreak-in-dr-congo-still-not-under-control) | published 2026-11-15; carried forward | Population-level response context only (§7). No count used. |
| [medRxiv 10.64898/2026.07.28.26359159 — "How Predictable Was the 2026 Bundibugyo Virus Disease Outbreak? A Rolling-Origin Evaluation of Short-Term Forecast Models"](https://www.medrxiv.org/content/10.64898/2026.07.28.26359159v1.full) | posted 2026-07-30; **carried forward from prior rounds, not re-fetched** | **Methodology only.** The naive "mean of the last seven daily increments" baseline had the best or near-best point accuracy at every horizon; saturating models had the worst interval coverage; **21 days is the longest routine operational horizon recommended**, which is why §10 flags `+4` (29 days) as the weakest row. The baseline is scored head to head against the shipped procedure in §8.4. |
| [CDC MMWR 75(22) — "Modeled Scenario Projections for the Ebola Disease Outbreak Caused by Bundibugyo Virus, 2026"](https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm) | published 2026-06-11; carried forward | The existing published scenario analysis, consulted for context on what other forecasts assumed. Its optimistic scenarios have been overtaken. **No parameter is taken from it.** |

Nothing operational, biological or clinical was read, retained or used from any of these sources.
Where a page mixed response detail with epidemiological summary, only the population-level summary
was taken.

**Disagreements with the series: none.** ECDC reproduces both the levels and the weekly increments
exactly at both of its most recent data cut-offs. ECDC's statement that the outbreak is "likely
larger than currently reported" is an **under-ascertainment** statement, not a disagreement with
the reported series, and this forecast is of the reported series.

### 1.3 Code — all under `reasoning/code/`, all executed

| Script | Role |
|---|---|
| `numbers_evidence_2026-12-08.py` | Evidence A–Q: trailing-window rates; the Sunday **and** Saturday weekly grids; the ratio by window / weekly grid / 14-day block; weekday relatives with their sampling error; quasi-Poisson growth fits and dispersion φ; NegBin `k`; the bulk-dump scan; the reporting-gap census; daily relatives; the leave-one-day-out jackknife; the step test; autocorrelations; the isolation column; the scoring of all 19 prior rounds; and PART Q, the six deaths-specific readings. → `numbers_evidence_2026-12-08.json` |
| `numbers_diag_2026-12-08.py` | Q1–Q11: the git revision audit; the **death-lag** scan; the anchor-day outlier test; right-truncation; how unusual the 6-day death burst is **in each metric separately**; mean reversion after a high ratio; the no-trend moving-block bootstrap; case trend at six window lengths on both grids; the outcome balance; weekly death autocorrelation; the 8-day window's weekday composition. → `numbers_diag_2026-12-08.json` |
| `numbers_model_2026-12-08.py` | **The model.** The named `PARAMS` block, `estimate()` and the Monte Carlo `simulate()`. Imported unchanged by the generator, the backtests and the sweeps. |
| `numbers_backtest_2026-12-08.py` | Rolling-origin backtest at **22** pseudo-forecast dates (2026-07-14 → 2026-12-08, weekly Tuesdays), each replayed at this round's real **three-day** reporting lag so that **every replayed round has the live structure** — Saturday anchor, 8/15/22/29-day horizons. PARTS A–E. → `numbers_backtest_2026-12-08.json` |
| `numbers_rhocheck_2026-12-08.py` | Why the backtest dislikes the drift: the estimated β at every origin against the ρ actually realised over the following 8 and 29 days. → `numbers_rhocheck_2026-12-08.json` |
| `numbers_rhosweep_2026-12-08.py` | Prices **nine** named ratio settings on the backtest, over all origins, over post-September origins and over the plateau. → `numbers_rhosweep_2026-12-08.json` |
| `numbers_backtest_final_2026-12-08.py` | Confirmation replay at the **final shipped** parameters, with bias and coverage by horizon and the naive baseline on identical origins. → `numbers_backtest_final_2026-12-08.json` |
| `numbers_forecast_2026-12-08.py` | **The generator.** Writes the shipped CSV and `numbers_params_2026-12-08.json`. |
| `numbers_trace_2026-12-08.py` | Prints, term by term, every arithmetic line quoted in §3, §5 and §6, and the score of the 2026-12-01 round. |
| `numbers_validate_2026-12-08.py` | Independent self-check: re-derives the anchor, horizons and window lengths from the series **without importing the model** and tests every specification condition on the CSV. **245 checks, 0 failures.** |

**No value in the CSV was typed by hand.** Every figure is a marginal quantile of the simulated
joint distribution, written by the generator. Run with `python3` (3.13.18, numpy 2.5.3). The
generator is deterministic (seed 20261208, 200 000 paths): re-running it reproduces the CSV byte
for byte.

---

## 2. Frame

- `forecast_date` = **2026-12-08**; information cutoff **2026-12-08**. Only series rows dated on or
  before the cutoff are loaded (`load_series(cutoff)`), and every web source cited was published
  before it (the newest is ECDC's 2026-12-03 update).
- Country = **DRC** only. 16 rows, no Uganda rows.
- `anchor_date` = **2026-12-05**, the latest date on or before the cutoff on which the series
  reports either cumulative metric. Anchors: **cases 12 758, deaths 6 332**.
- Horizons are the first four Sundays **strictly after** 2026-12-08: **2026-12-13, 2026-12-20,
  2026-12-27, 2027-01-03**. 2026-12-05 is a **Saturday**, so `days_from_anchor` = **8, 15, 22, 29**.
- `new` at `+1` covers **2026-12-06 … 2026-12-13 inclusive = 8 days** — the bridging interval is one
  day longer than a week. `new` at `+2..+4` covers the 7 days ending on the horizon date.
  `cumulative` is the reported cumulative count on the horizon date.
- The reporting lag at the anchor is **3 days** (anchor 2026-12-05, cutoff 2026-12-08). The backtest
  in §8 is replayed at the same 3-day lag, so every replayed round has a Saturday anchor and 8/7/7/7
  windows — structurally identical to the live one.

**The one-day offset, handled explicitly.** Last round's anchor fell on a Sunday and its four
windows were each exactly 7 days. This round's anchor falls on a Saturday, so the `+1` window is 8
days and the later three are 7. Three consequences, all carried through the arithmetic rather than
waved at:

1. **The `+1` median is not a weekly number.** 520 over 8 days is **455 per 7 days**. Every
   comparison in this file against last round's 461 or against a weekly grid uses the
   weekly-equivalent, and `numbers_params_2026-12-08.json` publishes both.
2. **The weekday profile stops being exactly irrelevant.** A 7-day window contains one of every
   weekday and therefore sums to the same total whatever the (mean-1-normalised) profile is. The
   8-day window `2026-12-06 … 12-13` contains one of every weekday **plus a second Sunday**. §6
   prices this at **+0.26%**, about one case.
3. **`+1` carries one extra day of drift, random walk and counting variance**, which is why its
   50% width is 21.0% of the median here against 21.0% last round despite the same core spread
   settings — the extra day's variance is almost exactly offset by its extra mean.

---

## 3. The prior round, scored, and what changed as a result

### 3.1 The 2026-12-01 round, scored (`numbers_trace_2026-12-08.py` §1)

Its `+1` horizon was **2026-12-06**, over the 7-day window from its Sunday anchor 2026-11-29. The
series ends 2026-12-05, so **six of those seven days are observed** and the call is pro-rated by
7/6 — the same convention evidence PART P applies to every partly observed window:

| | observed (6 d) | pro-rated to 7 d | its published median | obs / median | percentile in its own ladder | in 50%? | in 90%? |
|---|---|---|---|---|---|---|---|
| cases, new | 12 758 − 12 366 = **392** | 392 × 7/6 = **457.3** | 461 | **0.9920** | **47.7th** | yes | yes |
| deaths, new | 6 332 − 6 082 = **250** | 250 × 7/6 = **291.7** | 241 | **1.2102** | **87.8th** | **no** | yes |

**The case machinery is working and the ratio was the error.** The case call landed within half a
percent of its median — the best `+1` case call of the nineteen rounds. The deaths call landed at
the 87.8th percentile, outside its 50% band. And the round before it did the same thing: the
2026-11-24 round's `+2` deaths window (which is the same calendar week) pro-rates to 291.7 against
its median of 229 — **ratio 1.274, the 82.1st percentile, also outside its 50% band** — while its
`+2` cases landed at the 57.8th.

**This was predicted.** §9.4 of the 2026-12-01 round reads: *"ρ has a level but no drift … **This is
the judgment call most likely to be wrong**, and it is wrong in a known direction: if the
mid-October step continues upward, deaths will print above the median."* It did, and they did.
Two consecutive deaths calls high while the matching case calls sat on the median is not noise in
the level; it is a systematic error in **one** parameter block, and §5 fixes that block.

### 3.2 All 19 prior rounds

`new`, observed ÷ published median, DRC rows only, each `new` increment scored against the increment
over **its own window** (the bridging interval at `+1`, 7 days at `+2..+4`). Pooled over the
**fully observed** windows, n = 66 per metric (`numbers_evidence_2026-12-08.py` PART P):

| | mean log(obs/median) | sd | cov50 | cov90 |
|---|---|---|---|---|
| cases | **+0.0060** | 0.2455 | **0.667** | **0.955** |
| deaths | **+0.0261** | 0.2440 | **0.636** | **0.955** |
| *nominal* | *0* | — | *0.50* | *0.90* |

The last eight scored `+1` case readings run 1.133, 1.106, 1.039, 1.013, 0.934, 0.987, 0.987, 1.071
(geometric mean 1.032); the matching deaths readings run 1.136, 1.068, 1.239, 0.960, 0.863, 1.035,
0.981, 1.030. **Cases are unbiased; the deaths series has a mean log error twice the size of the
case one and the two most recent readings are both high.** The live coverage figures still read
conservative, but they are dominated by rounds shipped at the old, wider settings; exactly **one**
horizon has now been observed at the post-recalibration widths, so §8 holds the width block rather
than recalibrating on n = 1.

### 3.3 What changed as a result

Nine parameters moved; five of them are the ratio block.

| parameter | 2026-12-01 | 2026-12-08 | why |
|---|---|---|---|
| `RHO_WEIGHTS` | {7:.25, 14:.25, 28:.30, 56:.20} | **{7:.20, 14:.30, 28:.30, 56:.20}** | the four windows are no longer interchangeable (0.627/0.557/0.549/0.528 against last round's 0.521/0.524/0.521/0.514), so which one carries weight now matters; weight moves off the window carrying the 98.7th-percentile burst |
| `RHO_RECENTRE` | — (absent) | **True** | a trailing W-day ratio estimates ρ at the window *midpoint*; under a live drift that is a downward bias growing with W, and it is exactly what produces the monotone pattern. The level block has always applied this correction to the case rate |
| `RHO_SLOPE_WEIGHTS` | — (absent) | **{4:.10, 6:.15, 8:.20, 10:.20, 12:.20, 14:.15}** | new: weights on the six measured log(ρ)-on-week slopes, same shape as `GROWTH_WEIGHTS` |
| `RHO_PERSISTENCE_WEIGHT` | — (β forced to 0) | **0.65** (keep 35%) | §5.2: the drift is kept because the evidence for it is real, and shrunk to the level at which the backtest is indifferent |
| `RHO_DAMP` | — (absent) | **0.70** | §5.3: measured — the estimated slope is 76% realised at 8 days but 12% at 29, so it is short-lived momentum, not a standing trend |
| `RHO_BETA_CAP` | — (absent) | **0.030** | an a-priori plausibility bound from the record's own 14-day ratio blocks; does **not** bind at the live anchor (β_fit = 0.0212) |
| `RHO_SLOPE_SD` | 0.022 | **0.034** | ≈3.3 × the sd of the six measured window slopes (0.0102); the ratio is demonstrably in motion, so the per-path slope must bracket both a full reversion and a run to the ceiling |
| `DEATH_LAG_DAYS` | 1 | **0** | measured, not assumed: the coefficient of variation of the weekly deaths-to-lagged-cases ratio is minimised at lag 0 (diag Q2) |
| `LEVEL_LOGSD` | 0.060 | **0.064** | the standing symmetric anchor-day rule: 2026-12-05 is an **upside** outlier (z = +1.70 against the record's 29 Saturdays, 93.1% of them below it) |
| `K_DAY_CASES` | 27 | **28** | re-measured: 21–56-day readings average 28.1 |
| `K_DAY_DEATHS` | 70 | **59** | re-measured: 21–56-day readings average 58.6 — day-to-day death dispersion has **risen** |
| `MISS_PROB_HOLIDAY` | — | **0.09** | new, declared: no December exists in the record |
| `WIN_SHOCK_SD_HOLIDAY` | — | **0.095** | new, declared: ditto |

**Held, each re-measured and re-justified in §4:** `LEVEL_WEIGHTS`, `GROWTH_WEIGHTS`,
`GROWTH_PERSISTENCE_WEIGHT` (0.65), `DAMP` (0.85), `WEEKDAY_SHRINK`, `GROWTH_SD` (0.0146),
`GROWTH_DF` (4), `RW_SD` (0.0123), `REGIME_SHIFT_SD` (0.042), `WIN_SHOCK_SD` (0.075), `RHO_EPS_SD`,
`RHO_CLIP`, `DEATH_CASE_NOISE_SHARE`, `MISS_PROB`, `DUMP_*`, `DIP_REBOUND_ADJ` (1.000).

---

## 4. What the series says

### 4.1 Cases: the plateau held, on both grids

Weekly case increments, newest first. The **Sunday** grid is the horizon grid; the **Saturday**
grid is the anchor-aligned one and is the only grid containing the newest six days:

```
Sunday    480   454   442   458   472   508   486   463   487   383   475   572   586
          11-29 11-22 11-15 11-08 11-01 10-25 10-18 10-11 10-04 09-27 09-20 09-13 09-06

Saturday  440   497   445   456   453   503   509   477   434   477   395   472   596
          12-05 11-28 11-21 11-14 11-07 10-31 10-24 10-17 10-10 10-03 09-26 09-19 09-12
```

**Flat at every window length on both grids** (diag Q8, log-linear regression on the weekly series
with the regression standard error):

| weeks back | 4 | 5 | 6 | 8 | 10 | 12 |
|---|---|---|---|---|---|---|
| **Sunday** slope /week | +0.0168 | +0.0025 | −0.0124 | −0.0064 | +0.0064 | −0.0054 |
| **t** | +1.15 | +0.21 | −1.08 | −0.93 | +0.73 | −0.67 |
| **Saturday** slope /week | +0.0003 | +0.0028 | −0.0119 | −0.0124 | −0.0034 | +0.0031 |
| **t** | +0.01 | +0.16 | −0.83 | **−1.50** | −0.51 | +0.50 |

Twelve regressions, signs alternating, **every one |t| ≤ 1.51**. There is no trend to extrapolate
in either direction and the mean level is stable at 458–473 across all of them.

Trailing-window mean daily case rates (evidence A):

| W | 5 | 7 | 9 | 10 | 12 | 14 | 18 | 21 | 24 | 28 | 35 | 42 | 56 | 84 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cases/day | 66.4 | **62.9** | 64.7 | 66.9 | 66.9 | 66.9 | 63.6 | 65.8 | 65.0 | **65.6** | 65.5 | 66.5 | 67.5 | 66.2 |

The five level windows read 62.86 / 66.90 / 66.93 / 65.81 / 65.64 — a top-to-bottom spread of 6.5%,
with `W = 7` now the **lowest** (it was the highest last round). That window is the Saturday week
ending 2026-12-05, which printed 440 against 497 the week before — the ordinary alternation of a
plateau, not a signal.

### 4.2 Case growth: the tightest set of fits of the record

Interval-censored quasi-Poisson fits of log(daily rate) over the last W days (evidence E):

| W | 10 | 14 | 21 | 28 | 42 | 56 |
|---|---|---|---|---|---|---|
| cases, r/day | −0.008607 | −0.003054 | −0.000099 | +0.000158 | −0.002132 | −0.002195 |
| weekly factor | ×0.942 | ×0.979 | ×0.999 | ×1.001 | ×0.985 | ×0.985 |
| dispersion φ | 3.34 | 2.27 | 4.10 | 3.39 | 3.18 | 3.17 |

Weighted, term by term (`numbers_trace_2026-12-08.py` §4):

```
r_fit = 0.10(−0.008607) + 0.15(−0.003054) + 0.20(−0.000099)
      + 0.25(+0.000158) + 0.15(−0.002132) + 0.15(−0.002195)
      = −0.0008607 − 0.0004581 − 0.0000197 + 0.0000396 − 0.0003198 − 0.0003293
      = −0.001948 /day      (weekly ×0.9865)
```

The six fits span only 0.0086/day and their **sd is 0.00318, the tightest of the record** — there
is no outlying window this round, unlike the last two. But the fit still rests on one day: the
jackknife (evidence K) shows that dropping the single most influential day in each window takes
`r_fit` from **−0.001948 to −0.009826**, a swing of four times its own value, and that day is the
**anchor day 2026-12-05** (+90). Last round the same test moved the fit the other way. The shrinkage
to 35% stands.

The step test is null for cases: the last 12 days run at **66.92/day** against **65.21** over the 14
before — ratio 1.0261, z = +0.53 under Poisson and **z = +0.29** once the measured over-dispersion
(φ = 3.39) is allowed for (evidence L). Weekly case log-changes mean-revert, lag-1 autocorrelation
**−0.139** over the whole record and **−0.142** over the last 16 weeks (evidence M).

### 4.3 Deaths: the move, and six checks on it

Reported deaths per day over the three most recent blocks:

```
2026-11-16 … 11-22   239 / 7 = 34.14 /day
2026-11-23 … 11-29   250 / 7 = 35.71 /day
2026-11-30 … 12-05   250 / 6 = 41.67 /day      <- the move
```

against a case rate of 64.86, 68.57 and 65.33/day over the same three blocks. Trailing deaths rates
are monotone in the window (evidence A): 39.43 (7 d) / 38.90 (10) / 37.29 (14) / 36.38 (21) /
36.04 (28) / 35.64 (56) / 34.01 (84). The deaths/cases ratio by window:

| W | 7 | 10 | 14 | 21 | 28 | 35 | 42 | 56 | 84 |
|---|---|---|---|---|---|---|---|---|---|
| ρ **this round** | **0.627** | 0.582 | 0.557 | 0.553 | 0.549 | 0.536 | 0.534 | 0.528 | 0.514 |
| ρ *2026-12-01* | *0.521* | *0.513* | *0.524* | *0.529* | *0.521* | *0.518* | *0.526* | *0.514* | *0.503* |

**Six checks before any parameter moved.**

1. **Not a revision.** Six new rows, zero retrospective revisions since the 2026-12-01 commit
   (diag Q1).
2. **Not a shared sitrep shock.** Cases did not move with deaths. The model's per-window reporting
   shock is *shared* between the two metrics precisely because they come out of the same sitrep, so
   it structurally cannot absorb a deaths-only move. The move had to go into ρ.
3. **Not a single dump.** The six daily death counts are **40 / 40 / 47 / 49 / 31 / 43** — no spike;
   the elevation is spread across all six days. The dump scanner finds nothing new (evidence G:
   two events in the record, newest 2026-07-22, **136 dump-free days since**).
4. **Each metric alone is ordinary; it is their *difference* that is extreme.** Measured against
   their own 184- and 188-observation histories of "6 days against the previous 7" (diag Q5), the
   death burst sits at **relative 1.167, the 68th percentile, z = −0.12**, and the case lull at
   **relative 0.953, the 33rd percentile, z = −0.37**. Neither is remarkable. But the resulting
   7-day ρ of **0.6273 is at the 98.7th percentile of its own 150-day record** (mean 0.519, sd
   0.041; evidence Q5). That is exactly the signature of a ratio move rather than a level move in
   either metric.
5. **A real trend is there and it predates the burst.** 14-day blocks of ρ, oldest first:
   **0.487 / 0.491 / 0.478 / 0.512 / 0.504 / 0.541 / 0.557**. log(weekly ρ) regressed on week
   number, anchor-aligned (Saturday) grid (diag Q4):

   | weeks | 4 | 6 | 8 | 10 | 12 | 14 | 16 |
   |---|---|---|---|---|---|---|---|
   | slope /week | +0.0371 | +0.0285 | +0.0202 | +0.0206 | +0.0155 | +0.0127 | +0.0065 |
   | se | 0.0471 | 0.0198 | 0.0125 | 0.0084 | 0.0061 | 0.0046 | 0.0043 |
   | **t** | +0.79 | +1.44 | +1.62 | **+2.47** | **+2.54** | **+2.76** | +1.50 |

   **All seven positive.** Last round the equivalent 4- and 6-week slopes were ≈0 and of *opposite*
   signs, which was the stated reason for declining a drift. A moving-block bootstrap (block
   length 3, 20 000 resamples of the **detrended** weekly ratios) **never once** reaches the
   observed last-4-week mean of 0.5508 — bootstrap mean 0.5063, sd 0.0142, max 0.5501,
   i.e. the observation sits at **z = +3.13** of the no-trend null and **p = 0.0000** (diag Q7). Last round the same test on the Sunday grid
   returned p = 0.114 and the drift was declined.
6. **And there is a mechanism inside the series.** Over 14-day blocks (diag Q9), the **death share
   of resolved outcomes** is flat — 0.543 / 0.603 / 0.617 / 0.641 / 0.600 / 0.612 — while
   **resolved outcomes per new case** has risen: 0.904 / 0.791 / 0.831 / 0.787 / 0.901 / 0.910.
   Since ρ = (death share) × (resolved per case) by construction, the ratio is rising because the
   **unresolved pool has stopped growing** (block-on-block growth +190 / +167 / +204 / +89 / +84,
   with the pool itself flat at 2 853 → 2 830 over the last six days), not because a death share is
   climbing. That also supplies a **ceiling**: with the death share at ≈0.61 and resolution running
   at most a little above one per new case, ρ cannot drift far past ≈0.61–0.65. That ceiling is
   what `RHO_DAMP` expresses.

**And the counter-evidence, which is why the drift is shrunk hard and the level is not set at the
7-day reading.** In the record's **15 episodes** where the rolling 7-day ρ exceeded its own 90th
percentile (0.5596), the **following** week ran at **0.897×** (mean) / **0.923×** (median) of the
episode value, with **14 of the 15 below 1** (diag Q6). Weekly death log-changes mean-revert too
(lag-1 −0.118, diag Q10). And the death-lag scan (diag Q2) shows the surge cannot be explained away
as a lagged echo of the 497-case Saturday week ending 2026-11-28: the coefficient of variation of
the weekly deaths-to-lagged-cases ratio is **minimised at lag 0** (0.0852) and is worse at every
other lag tested (0.1177 at L = 1, 0.1016 at L = 5, 0.1099 at L = 7, 0.1691 at L = 14). Reported
deaths track reported cases **contemporaneously** in this series.

**External corroboration.** ECDC's own stated increments, computed from its two most recent
updates and matching the in-repo series exactly, give **274/517 = 0.530** for 2026-11-17→11-24 and
**258/463 = 0.557** for 11-24→12-01 — the ratio rising in a source that is not this series'
arithmetic. Its Ituri figures over the same week imply an epicentre increment ratio of ≈0.494
against the national 0.557, i.e. **the rise is coming from outside Ituri**, in provinces added later
and with weaker case-finding. Nothing in the model depends on that last figure.

### 4.4 Is the anchor day an outlier? Yes, and upwards

Daily relatives (a day's increment ÷ its own trailing 7-day mean), last six days (diag Q3,
evidence J):

| date | dow | cases inc | own 7-d base | cases rel | deaths inc | own 7-d base | deaths rel |
|---|---|---|---|---|---|---|---|
| 2026-11-30 | Mon | 60 | 68.571 | 0.8750 | 40 | 35.714 | 1.1200 |
| 2026-12-01 | Tue | 58 | 67.286 | 0.8620 | 40 | 36.429 | 1.0980 |
| 2026-12-02 | Wed | 66 | 66.143 | 0.9978 | 47 | 36.857 | 1.2752 |
| 2026-12-03 | Thu | 67 | 65.857 | 1.0174 | 49 | 38.000 | 1.2895 |
| 2026-12-04 | Fri | 51 | 63.000 | 0.8095 | 31 | 40.000 | 0.7750 |
| **2026-12-05** | **Sat** | **90** | **59.143** | **1.5217** | 43 | 37.714 | 1.1402 |

Note the two columns separately: **five of the six case relatives are below 1 and the sixth is
1.52**, while **four of the six death relatives are above 1**. That is §4.3 check 4 seen day by day.

```
2026-12-05 case increment = 12 758 − 12 668 = 90
its trailing 7-day base   = (12 668 − 12 254)/7 = 414/7 = 59.1429 cases/day
relative                  = 90 / 59.1429 = 1.5217
```

Against all 189 daily relatives (mean 1.0786, sd 0.786) that is **z = +0.56**; against the record's
**29 Saturdays** (mean 1.0376, sd 0.2841) it is **z = +1.70**, with **93.1%** of Saturdays below it.
**High, and high enough to widen.** Applying the same symmetric rule the 2026-11-17 and 2026-11-24
rounds used (widen when the anchor day is an outlier, narrow when it is not), scaled linearly in
|z| from that round's +7.1% at |z| = 2.1, gives +5.8%: `LEVEL_LOGSD` 0.060 → **0.064**.

The direction matters and is stated: **this anchor day is high, so the level estimate is more
likely too high than too low.** The level estimate is *not* adjusted downward for it — a window
mean is the unbiased estimator of its own window and deleting its largest day would not be — but
the extra width is deliberately asymmetric in what it protects against. For scale, if 2026-12-05
had printed its Saturday-typical 61 instead of 90, `L0` would fall by about 3.3%, from 65.27 to
≈63.1 cases/day, and the `+1` median from 520 to ≈503. That figure sits comfortably inside the
published 50% band (469–578).

**The right-truncation test is clean in both metrics and in both directions** (diag Q4). The last
**two** reported days run at **1.119×** their own trailing 7-day base for cases (70.2nd percentile
of 188 comparable pairs) and **0.925×** for deaths (34.6th). Over **three** days, 1.053 (57.2nd) and
1.079 (53.5th). There is nothing to correct; `DIP_REBOUND_ADJ` stays at **1.000**.

### 4.5 The outcome balance

Successive 14-day blocks ending at the anchor (diag Q9). This table is the mechanism behind §4.3
check 6 and is the single most useful new reading of the round:

| block end | new cases | new deaths | new recovered | resolved | **death share of resolved** | **resolved per case** | ρ | unresolved pool |
|---|---|---|---|---|---|---|---|---|
| 2026-12-05 | 937 | 522 | 331 | 853 | **0.612** | **0.910** | 0.557 | 2 830 |
| 2026-11-21 | 901 | 487 | 325 | 812 | 0.600 | 0.901 | 0.541 | 2 746 |
| 2026-11-07 | 956 | 482 | 270 | 752 | 0.641 | 0.787 | 0.504 | 2 657 |
| 2026-10-24 | 986 | 505 | 314 | 819 | 0.617 | 0.831 | 0.512 | 2 453 |
| 2026-10-10 | 911 | 435 | 286 | 721 | 0.603 | 0.791 | 0.478 | 2 286 |
| 2026-09-26 | 867 | 426 | 358 | 784 | 0.543 | 0.904 | 0.491 | 2 096 |

The death share of resolutions has no trend (0.543–0.641, no ordering). Resolutions per new case
has risen from ≈0.79 to ≈0.91. ρ is their product. The cumulative confirmed CFR for context is
6 332 / 12 758 = **0.4963** — and the fact that the *incremental* ratio (0.557 over the last 14
days) now sits well above the *cumulative* one is itself the arithmetic statement that the ratio is
rising.

### 4.6 Dispersion

NegBin day-scale `k` (evidence F), over the last 14 / 21 / 28 / 35 / 56 / 84 days:

| | 14 | 21 | 28 | 35 | 56 | 84 | 21–56 mean |
|---|---|---|---|---|---|---|---|
| cases | 61.5 | 22.8 | 29.0 | 31.0 | 29.8 | 30.3 | **28.1** |
| deaths | 52.8 | 47.5 | 65.2 | 51.0 | 71.0 | 46.4 | **58.6** |

`K_DAY_CASES` 27 → **28** (unchanged in substance). `K_DAY_DEATHS` 70 → **59**: day-to-day death
dispersion has risen, consistent with the 31–49 spread of the last six days, and this widens the
deaths rows at every horizon.

### 4.7 Weekday profile: still null

Measured over 56 days (evidence D): cases spread sd **0.0695** against a per-cell sampling se of
**0.0792**; deaths **0.0699** against **0.0739**. **No detectable weekday signal in either metric,
seventh round running.** The relatives are shrunk to a quarter. §6 prices their only effect this
round.

### 4.8 The isolation column is still not a leading indicator

`national_suspected_cases_in_isolation` ran 1 092–1 248 through late November and has fallen
steadily over the last five days to 1 019. It is not used for anything. The 2026-12-01 round
regressed log(next week's case rate) on log(isolation pool) over 150 overlapping daily windows and
found the apparent t of +2.68 collapse to **+0.49** once a moving-block standard error paid for the
overlap. That null is carried forward; nothing in the column's recent behaviour reopens it.

---

## 5. The forecast, arithmetically

### 5.1 Level `L0` — the central daily case rate

Raw trailing rates, then recentred to the anchor by × exp(r0·W/2) because a trailing mean estimates
the rate at the window's *midpoint*, not at its end (`numbers_trace_2026-12-08.py` §3):

| W | arithmetic | raw cases/day | × exp(r0·W/2) | recentred | weight |
|---|---|---|---|---|---|
| 7 | (12 758 − 12 318)/7 = 440/7 | 62.8571 | 0.997617 | 62.7073 | 0.20 |
| 10 | (12 758 − 12 089)/10 = 669/10 | 66.9000 | 0.996597 | 66.6723 | 0.20 |
| 14 | (12 758 − 11 821)/14 = 937/14 | 66.9286 | 0.995239 | 66.6099 | 0.20 |
| 21 | (12 758 − 11 376)/21 = 1 382/21 | 65.8095 | 0.992867 | 65.3401 | 0.20 |
| 28 | (12 758 − 10 920)/28 = 1 838/28 | 65.6429 | 0.990500 | 65.0193 | 0.20 |

```
L0     = (62.7073 + 66.6723 + 66.6099 + 65.3401 + 65.0193) / 5 = 65.2698 cases/day
L0 × 7 = 456.89 reported confirmed cases per week
L0 × 8 = 522.16 over the +1 bridging window
```

Sanity: 456.89 sits just below the last-5-Saturday-week mean (458.2) and the last-5-Sunday-week
mean (461.2), and below the last-8-week means on both grids (472.5 and 470.4). That is where a
blended estimate should land on a flat plateau whose newest week is slightly below the run rate.

### 5.2 Growth `r0` — flat, slightly negative

`r_fit = −0.001948/day` (§4.2). The shrinkage keeps 35%:

```
r0 = (1 − 0.65) × (−0.001948) = −0.000682 /day     → weekly factor exp(7 × −0.000682) = 0.99524
```

Half a percent per week down. With `DAMP = 0.85` the drawn rate decays symmetrically toward 0, so a
drawn rebound damps exactly as a drawn decline does. **No turning point is imposed** in either
direction, in line with §4.1 (twelve trend regressions, all |t| ≤ 1.51), §4.2 (step test z = +0.29,
weekly mean reversion −0.14) and §7 (no published source calls a national decline; contact
follow-up fell back this week).

### 5.3 The ratio block — the one substantive change

**Step 1, the drift (`numbers_trace_2026-12-08.py` §5a).** Weights on the six measured slopes from
§4.3 check 5, anchor-aligned grid:

```
beta_fit = 0.10(+0.03705) + 0.15(+0.02853) + 0.20(+0.02021)
         + 0.20(+0.02060) + 0.20(+0.01550) + 0.15(+0.01274)
         = +0.003705 + 0.004279 + 0.004042 + 0.004120 + 0.003100 + 0.001911
         = +0.021157 /week
```

The cap `RHO_BETA_CAP = 0.030` **does not bind** here. It exists because the same estimator reads
**+0.212, +0.137 and +0.130 per week** at the three July origins, when the series was 8–11 weeks
long — slopes that would double ρ in 3–5 weeks, which a ratio sitting at 0.5 cannot do. The cap's
value is read off the record's own 14-day blocks: **the largest sustained drift this series has
ever shown over six weeks or more is +0.0207/week** (0.4775 → 0.5405). Anything above 0.030 is a
short-window fitting artefact, not a ratio drift.

```
beta = (1 − 0.65) × (+0.021157) = +0.007405 /week
```

**Why 35% and not more.** A first pass set the shrinkage at 55%, on the strength of the six checks.
`numbers_rhosweep_2026-12-08.py` then priced nine settings on the rolling-origin backtest and the
answer was clear (deaths bias, mean log(obs/median)):

| setting | all origins | from 2026-09-01 | plateau (from 2026-10-06) |
|---|---|---|---|
| flat, no drift | **−0.0292** | −0.0386 | **+0.0367** |
| keep 35%, damp 0.70 — **SHIPPED** | −0.0405 | **−0.0369** | +0.0390 |
| keep 35%, damp 0.85 | −0.0419 | −0.0370 | +0.0393 |
| keep 55%, damp 0.85 | −0.0494 | −0.0359 | +0.0404 |
| keep 75%, damp 0.70 | −0.0540 | −0.0351 | +0.0421 |
| keep 55%, **no cap** | −0.0987 | −0.0359 | +0.0404 |

Keeping 55% costs bias everywhere except the post-September subset; keeping 35% costs ~1.1% of bias
over all origins and is the **best of the nine** over origins from 2026-09-01. The honest reading
is that **the backtest cannot settle this question**, because the surge that motivates the drift
happened in the last six days, after the newest scorable window closed — the most recent `+1`
window the backtest can score ends 2026-11-29. So the drift is kept, because the trend evidence is
real and last round's zero-drift call was scored and failed in the predicted direction, but it is
shrunk to the point where the backtest is indifferent, and **the widened `RHO_SLOPE_SD`, not the
central path, is where the uncertainty is carried.** Note also the last line of that table: without
the a-priori cap, three July origins alone triple the apparent penalty and would have decided the
question on their own.

**Step 2, the level (`numbers_trace_2026-12-08.py` §5b).** Each trailing window is recentred to the
anchor by × exp(β·W/14), the same midpoint correction the level block applies to the case rate:

| W | arithmetic | raw ρ | × exp(β·W/14) | recentred | weight |
|---|---|---|---|---|---|
| 7 | 276 / 440 | 0.62727 | 1.003709 | 0.62960 | 0.20 |
| 14 | 522 / 937 | 0.55710 | 1.007432 | 0.56124 | 0.30 |
| 28 | 1 009 / 1 838 | 0.54897 | 1.014920 | 0.55716 | 0.30 |
| 56 | 1 996 / 3 780 | 0.52804 | 1.030063 | 0.54392 | 0.20 |

```
rho0         = 0.20(0.62960) + 0.30(0.56124) + 0.30(0.55716) + 0.20(0.54392)
             = 0.125920 + 0.168372 + 0.167148 + 0.108784
             = 0.57022
rho0 × L0 ×7 = 0.57022 × 456.89 = 260.53 reported confirmed deaths per week
```

**Step 3, the forward path (`numbers_trace_2026-12-08.py` §5c).** Damped at 0.70/week and evaluated
at each window's midpoint:

| | +1 (mid 4.0 d) | +2 (mid 11.5 d) | +3 (mid 18.5 d) | +4 (mid 25.5 d) |
|---|---|---|---|---|
| damped weeks of β | 0.5170 | 1.2432 | 1.7114 | 2.0391 |
| central ρ | **0.57241** | **0.57550** | **0.57749** | **0.57890** |

Over 29 days the damped drift is worth 2.04 weeks of β instead of 4.14, so ρ reaches 0.579 at `+4`
rather than 0.601 — that is the outcome-balance ceiling of §4.5 doing its work. `RHO_DAMP = 0.70` is
not a guess: `numbers_rhocheck_2026-12-08.py` measures, across 20 rolling origins, that the
estimated slope is **76% realised over the following 8 days but only 12% over the following 29**.
Whatever this signal is, it is short-lived momentum, not a standing trend.

**Independent corroboration of where ρ lands at `+1`.** The model's `+1` midpoint ρ is **0.5724**.
The measured reversion after a high ρ week (diag Q6, 15 episodes) implies 0.897–0.923 × 0.6273 =
**0.563–0.579**. The model lands inside that interval, near its top. Two different routes to the
same number.

**Cross-checks on the deaths level** (`numbers_trace_2026-12-08.py` §5d), deaths per week:

| trailing 7 d | 10 d | 14 d | 21 d | 28 d | 56 d | last 3 Sat weeks | last 5 Sat weeks | **shipped** |
|---|---|---|---|---|---|---|---|---|
| 276.0 | 272.3 | 261.0 | 254.7 | 252.2 | 249.5 | 254.7 | 245.8 | **260.5** |

260.5 sits mid-range, almost exactly on the 14-day reading. **The one cross-check that sits
higher** is the deaths series' *own* five-window blend, recentred at its own shrunk growth rate
(0.35 × +0.009611 = +0.00336/day): that reads **38.62/day = 270.3/week**, 3.8% above the shipped
figure. The ρ route is preferred because it uses the much larger and much less noisy case series as
the backbone and treats a move that happened only in deaths as what it demonstrably is — a ratio
move — but the direction of that 3.8% is recorded in §10 as the known residual risk on the deaths
rows. For scale, 290 deaths at `+4` (what the deaths-own-growth route projects) sits at roughly the
63rd percentile of the published `+4` ladder, between `hi20` (283) and `hi30` (295).

### 5.4 From the central path to the published quantiles

`simulate()` draws **200 000 paths**. Each path draws **once**: a level multiplier (lognormal,
`LEVEL_LOGSD` 0.064), a growth rate (`r0` + 0.0146 × standardised t(4)), a persistent regime shift
(lognormal, 0.042), and a **ratio slope centred on β** (β + 0.034 × standardised t(5)); then **one
continuous random walk** across all 29 days (`RW_SD` 0.0123/day); then **one reporting shock per
window** (lognormal 0.075, or 0.095 in the two holiday windows) **shared between cases and deaths**,
because both come out of the same sitrep. Reported counts are drawn NegBin around the resulting
window means with `K_DAY_CASES = 28` / `K_DAY_DEATHS = 59` per day — both scaled by the window's
**actual** day count, so the 8-day `+1` window gets 8 days of mean and 8 days of counting variance —
deaths tracking the realised noisy case count with exponent `DEATH_CASE_NOISE_SHARE = 0.85`.
Missed-sitrep and bulk-reclassification hazards are applied last.

`new` and `cumulative` are accumulated **on each path**, so `cumulative = anchor + cumsum(new)`
holds path by path and the four horizons are genuinely dependent. Published figures are the
**marginal quantiles** of that joint distribution.

### 5.5 The published numbers

| | +1 (12-13, **8 d**) | +2 (12-20) | +3 (12-27) | +4 (01-03) |
|---|---|---|---|---|
| **new cases, median** | **520** | **455** | **450** | **452** |
| *weekly equivalent* | *455.0* | *455.0* | *450.0* | *452.0* |
| new cases, mean | 529.5 | 468.6 | 471.0 | 480.9 |
| **new deaths, median** | **298** | **262** | **262** | **262** |
| *weekly equivalent* | *260.8* | *262.0* | *262.0* | *262.0* |
| new deaths, mean | 303.7 | 270.1 | 274.6 | 279.5 |
| **cumulative cases, median** | **13 278** | **13 738** | **14 196** | **14 658** |
| **cumulative deaths, median** | **6 630** | **6 895** | **7 162** | **7 429** |

The `+1` case median of 520 sits just below `L0 × 8 × 1.00256 = 523.49` (§6) because 5% of paths
lose a day — with probability 0.25 of those, two days — to a missed sitrep on 2026-12-13. At
`+2..+4` that day is pushed into the following window, which is why those weekly equivalents sit a
shade differently. Means exceed medians at every horizon by 2–6%, the ordinary right skew of a
multiplicative model plus the bulk-dump hazard; the skew widens with horizon as it should.

**Cumulative coherence** (`numbers_trace_2026-12-08.py` §7). At `+1`, cumulative = anchor + new at
**every one of the 19 quantiles**: 12 758 + [400 … 682] = [13 158 … 13 440] and
6 332 + [225 … 397] = [6 557 … 6 729]. At `+2..+4` quantiles do **not** add: anchor + the sum of the
four `new` medians is 12 758 + 520 + 455 + 450 + 452 = **14 635**, while the published `+4`
cumulative median is **14 658** — a **+23** gap, the correct consequence of taking the median of a
sum rather than summing medians. For deaths the same gap is **+13** (7 416 against 7 429).

### 5.6 Dependence between horizons

Spearman rank correlation between the simulated `new` case increments:

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| **+1** | 1.00 | 0.377 | 0.401 | 0.401 |
| **+2** | 0.377 | 1.00 | 0.554 | 0.598 |
| **+3** | 0.401 | 0.554 | 1.00 | 0.627 |
| **+4** | 0.401 | 0.598 | 0.627 | 1.00 |

Cases and deaths **within** a window are correlated **0.842 / 0.857 / 0.884 / 0.899** at `+1..+4`,
because they share the level, the growth draw, the random walk and the per-window reporting shock,
and diverge only through ρ slope, ρ noise and their own counting noise. They are essentially
unchanged from last round (0.817 / 0.850 / 0.883 / 0.899) despite `RHO_SLOPE_SD` rising from 0.022
to 0.034: the extra ratio freedom, which pulls the two metrics apart, is offset at `+1`/`+2` by the
lower `K_DAY_DEATHS`, which makes the deaths count track its own window mean less tightly and so
raises the share of common variation. The net effect at `+3`/`+4` is nil.

Adjacent later windows are more correlated than `+1` is with anything, because `+1` carries
proportionally more one-off counting noise relative to the persistent components. `+3` and `+4` are
slightly *less* correlated with each other (0.627 against last round's 0.673) than the pattern of
the other cells would suggest, because their independent holiday reporting shocks are larger and
therefore contribute more idiosyncratic variance to each.

### 5.7 What the distribution says, in plain terms

From the simulated paths: P(the 8 days to 2026-12-13 come in below 523, the current 6-day rate ×8) =
**0.511**; P(the week ending 2027-01-03 is below 440) = **0.461**; P(it is above 520) = **0.319**;
P(`+1` deaths below 315, the current 7-day death rate ×8) = **0.630**; P(weekly deaths at `+4` below
241, last round's median) = **0.386**; P(above 300) = **0.329**; P(cumulative cases exceed 14 000 by
2027-01-03) = **0.982**; P(cumulative deaths exceed 7 000) = **0.989**. The case forecast is close
to an even bet on which side of the current level each coming week falls; the deaths forecast
deliberately leaves **39% of its mass below the level this task was forecasting a week ago**, which
is the honest price of having moved the ratio on six days of data.

---

## 6. The 8-day `+1` window, priced

```
2026-12-06 Sun   shrunk weekday relative 1.0205
2026-12-07 Mon                           1.0126
2026-12-08 Tue                           1.0100
2026-12-09 Wed                           1.0107
2026-12-10 Thu                           0.9881
2026-12-11 Fri                           0.9788
2026-12-12 Sat                           0.9793
2026-12-13 Sun                           1.0205      <- the second Sunday
                                  sum =  8.0205  against a flat 8.0000  (+0.26%)

L0 × 8 × 1.00256 = 65.2698 × 8 × 1.00256 = 523.49 cases before any shock or miss
```

So the second Sunday is worth **+1.3 cases** on the `+1` median, and nothing at all at `+2..+4`,
which are whole weeks. That is the entire arithmetic consequence of the weekday profile this round,
and it is recorded so the claim "the profile is immaterial" is checkable rather than asserted.

The larger consequence of the 8-day window is **variance, not mean**: `+1` carries one extra day of
drift, random walk and counting noise. Its published 50% width is **21.0%** of the median and its
90% width **54.2%** — essentially identical to last round's 7-day `+1` (21.0% / 54.0%), because the
extra day's variance is almost exactly cancelled by the extra day's mean in the ratio. The `+1`
interval is wide in *absolute* terms (469–578 at 50%) simply because it covers eight days.

**Note on comparability.** `days_from_anchor` is 8/15/22/29 rather than 7/14/21/28, so every
`days_from_anchor` in the CSV is one larger than the equivalent row in the 2026-12-01 file. The
window *lengths* are 8/7/7/7.

---

## 7. Interventions, response and what could bend the curve in four weeks

The spec asks which intervention effects the evidence supports **within the forecast window**. The
answer is **none large enough to put into the central path, and this week the evidence moved
slightly the wrong way.**

- **No licensed pharmaceutical countermeasure exists for this virus.** There is no licensed vaccine
  for Bundibugyo virus; a vaccine trial began in Bunia in October 2026 ([Gavi
  VaccinesWork](https://www.gavi.org/vaccineswork/bundibugyo-rare-virus-causing-deadly-new-ebola-outbreak-drc-has-no-vaccine-yet);
  [Africa CDC coverage, 2026-10-23](https://allafrica.com/stories/202610230097.html)), and WHO's
  DON622 states that no approved vaccines or specific treatments currently exist. A trial that began
  in October cannot bend a national reported-case curve by 2027-01-03. **This is recorded purely as
  a population-level fact about what exists; no clinical, product, dosing or protocol content is
  used, sought or stored.**
- **Non-pharmaceutical response performance went backwards this week.** ECDC's 2026-12-03 update
  puts contact follow-up at **81.2%**, down from **85.1%** on 2026-11-26 and essentially back to the
  81.6% of 2026-11-19. Whatever drove last week's improvement did not hold.
- **Geographic spread has paused, for the first time this autumn.** 69 of 178 health zones have
  reported a case, **unchanged** from the 2026-11-26 update (66–69 through November). That is a
  genuinely new reading and it is the only piece of qualitative evidence this round that points
  toward a flattening. It is consistent with the flat case level already in the central path and is
  **not** strong enough to impose a decline on top of it.
- **Explicit institutional assessments still decline to call a decline.** ECDC, 2026-12-03:
  "community transmission is ongoing" and the outbreak is "likely … larger than currently reported".
  Africa CDC, 2026-11-15: "still not under control." WHO DON622: "sustained, high-level
  transmission continues."

The modelled consequence is symmetry, not optimism: `r0 = −0.000682/day` with `DAMP = 0.85` damps a
drawn decline and a drawn rebound identically, and the `GROWTH_SD` draw is a two-sided t(4). A
genuine intervention effect large enough to matter within four weeks would appear in the lower tail,
where there is room for it: P(`+4` week below 440) = 0.461, P(below 370) = 0.25.

### 7.1 The holiday risk, and the two knobs declared for it

The series begins 2026-05-14 and contains **no December and no end-of-year period at all**. This
round is the first in which a major public holiday falls inside a forecast window, and **two do**:
Christmas inside the `+3` window (2026-12-21…12-27) and New Year inside `+4` (2026-12-28…2027-01-03).

The metric is **cumulative**, so a sitrep missed *inside* a window is absorbed by the next day's row
and changes nothing; only a missing row **on the horizon date** truncates a window. Both horizon
dates (2026-12-27 and 2027-01-03) fall two days after a holiday. Two named parameters respond:

- `MISS_PROB_HOLIDAY = 0.09` for those two horizon Sundays, against the standing 0.05 (28/29
  Sundays reported over the record, 12/12 in the last 12). Roughly doubled.
- `WIN_SHOCK_SD_HOLIDAY = 0.095` for those two windows, against the standing 0.075 — confirmation
  tempo over a holiday fortnight can slow and then catch up, which is exactly a larger window-level
  reporting shock.

**Both are declared judgment calls, not measurements, and the backtest cannot price them**: no
scorable window in the record contains 25 December or 1 January
(`numbers_backtest_final_2026-12-08.json`, `holiday_windows_in_backtest`). Their combined effect is
to widen `+3` and `+4` by roughly two percentage points of the median at the 90% level and to fatten
the lower tail slightly; `+1` and `+2` are untouched. If they are wrong, they are wrong by making
the two longest horizons slightly too wide, which is the direction a forecaster should prefer to be
wrong in when the calendar has no precedent.

---

## 8. Calibration — why the intervals are this wide

### 8.1 The width block is held

The 2026-12-01 round cut the core spread block by 15% and the drift block by 20% on three agreeing
readings. **Exactly one horizon has since been observed at those settings**, and only partly (6 of
7 days): cases at the 47.7th percentile, deaths at the 87.8th. One observation is not a
recalibration — and the deaths miss was a **level** error in ρ, not a **width** error, so it is
fixed in §5.3 and not here. The grid confirms the hold (`numbers_backtest_2026-12-08.json` PART C,
22 origins at the live structure):

| core × | drift × | cases relWIS | cases cov50 / cov90 | deaths relWIS | deaths cov50 / cov90 |
|---|---|---|---|---|---|
| 0.85 | 1.00 | 0.4877 | 0.541 / 0.905 | 0.6576 | 0.527 / 0.878 |
| **1.00** | **1.00** — **SHIPPED** | **0.4893** | **0.568 / 0.905** | **0.6577** | **0.541 / 0.892** |
| 1.00 | 1.25 | 0.4959 | 0.595 / 0.905 | 0.6599 | 0.541 / 0.905 |
| 1.15 | 1.25 | 0.4986 | 0.635 / 0.919 | 0.6611 | 0.554 / 0.905 |

The shipped setting is within 0.002 relWIS of the grid optimum and its coverage sits at
0.54–0.57 against a nominal 0.50 and 0.89–0.91 against a nominal 0.90. There is nothing left to
win here. (The deaths-only block was swept too, PART C2: `RHO_SLOPE_SD` from 0.022 to 0.042 moves
deaths relWIS by 0.003 and coverage not at all, so the backtest does not constrain it; 0.034 is
chosen on the §5.3 reasoning — it must bracket both a full reversion and a run to the ceiling.)

`GROWTH_SD` is held at 0.0146 and deserves a note, because the rule the 2026-11-17/24 rounds used —
"1.75 × the sd of the six window fits" — would give 1.75 × 0.003179 = **0.0056** at this anchor.
That rule describes the **sampling error of the fits**, and this week the six fits happen to agree
closely with each other, which says nothing at all about how far the realised path will drift over
29 days. The rolling-origin backtest is the only direct measurement of the latter and it keeps
0.0146. This is the second round in which that rule is explicitly declined.

### 8.2 What the shipped settings score

Confirmation replay at the **final** parameters (`numbers_backtest_final_2026-12-08.py`), 20
scorable Tuesday origins at a 3-day lag, so every replayed round has a Saturday anchor and
8/15/22/29-day horizons — structurally identical to the live round:

| | n | bias | relMAE | relWIS | cov50 | cov90 |
|---|---|---|---|---|---|---|
| cases, all | 74 | −0.0310 | 0.1767 | 0.4879 | 0.568 | 0.905 |
| cases, plateau only (from 2026-10-06) | 26 | +0.0107 | 0.0590 | 0.2227 | 0.923 | 1.000 |
| deaths, all | 74 | −0.0405 | 0.2204 | 0.5858 | 0.500 | 0.878 |
| deaths, plateau only | 26 | +0.0396 | 0.0821 | 0.2632 | 0.846 | 1.000 |

By horizon, cases: bias +0.006 / −0.008 / −0.053 / −0.078 and cov50 0.450 / 0.684 / 0.667 / 0.471 at
`+1..+4`. Deaths: bias +0.001 / −0.013 / −0.065 / −0.094 and cov50 0.500 / 0.579 / 0.500 / 0.412.

In the **plateau regime**, which is the regime this forecast is in, the procedure is mildly
**conservative** (cov50 0.92 for cases, 0.85 for deaths against a nominal 0.50) and essentially
unbiased. Over all origins it is well calibrated at both levels. The gap between those two readings
is the July–August regime, which no setting of these parameters covers and which §9 addresses.

### 8.3 How the width changes across horizons

Published interval widths as a percentage of the median:

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases, 50% width | 21.0% | 27.7% | 34.9% | 40.7% |
| cases, 90% width | 54.2% | 74.3% | 96.0% | 113.1% |
| deaths, 50% width | 22.5% | 29.4% | 36.3% | 41.6% |
| deaths, 90% width | 57.7% | 77.1% | 98.5% | 115.6% |

Four things drive the widening. **(i)** The drift term compounds: a drawn growth rate acts on ≈4.3
damped day-equivalents at `+1` but ≈18 by `+4`, so its contribution to the log-sd roughly
quadruples. **(ii)** The random walk accumulates. **(iii)** The ratio-slope draw — wider this round
at 0.034 — acts on 0.52 damped weeks at `+1` but 2.04 by `+4`, which is why the deaths rows widen
slightly faster than the cases rows at every horizon. **(iv)** The two holiday windows carry a
larger reporting shock, which is why the step from `+2` to `+3` (74.3% → 96.0% at the 90% level) is
larger than the step from `+1` to `+2`. Counting noise works the other way — it is ∝ 1/√(window
mean) and therefore a *shrinking* share — which is why the widening is sub-linear in the horizon.

Deaths are wider than cases at every horizon by 1.5–3.5 percentage points, as they should be: they
inherit essentially all of the case-side variation plus ρ slope, ρ noise, their own counting noise
(now at a lower `k`), and this round a ρ level that has just moved. The live record agrees — the
deaths mean log error over 66 scored windows is +0.026 against +0.006 for cases.

### 8.4 The naive baseline, scored head to head

On identical origins and identical scoring, the naive "persist the trailing 7-day mean" baseline the
medRxiv rolling-origin paper recommends:

| | model relMAE | naive relMAE |
|---|---|---|
| cases, all origins | 0.1767 | **0.1604** |
| cases, plateau only | **0.0590** | 0.0688 |
| deaths, all origins | 0.2204 | **0.1960** |
| deaths, plateau only | **0.0821** | 0.1033 |

**The naive baseline is not beaten on point accuracy over all origins, and this is reported rather
than buried.** It wins over the full span and loses in the plateau — by 14% on cases and 20% on
deaths, a wider margin than last round, which is the drift and the ρ level earning their keep in the
regime that matters. This matches the paper's central finding. The model's contribution is not a
better point estimate; it is a calibrated *joint* distribution with a coherent cumulative, which the
naive baseline does not provide at all.

---

## 9. The one thing the backtest says that this forecast does not do

The backtest shows a monotone **long-horizon over-call** in both metrics: cases bias
+0.006 / −0.008 / −0.053 / −0.078 and deaths +0.001 / −0.013 / −0.065 / −0.094 at `+1..+4`. Taken at
face value, the `+4` medians should be cut by 7–9%, from 452 to ≈418 cases and from 262 to ≈239
deaths.

**It is not applied, for the same four reasons as last round, all re-measured, plus one new one.**

- **Where it comes from.** It is the signature of a flat-projection procedure running over a series
  with a slow downward drift. Over the backtest span the weekly case level fell from ≈586 (week
  ending 2026-09-06) to ≈455 now — about −1.5%/week — and a procedure that shrinks the fitted trend
  by 65% under-projects that.
- **That drift has stopped.** §4.1: twelve trend regressions across two grids, all |t| ≤ 1.51, signs
  alternating. The current anchor level already *is* the post-decline level.
- **The effective sample is tiny.** The `+4` bias rests on 17 (all) or 5 (plateau) observations from
  weekly origins whose 4-week windows overlap almost completely — roughly 1–2 independent 4-week
  blocks, not 17. The nominal t-statistics are not interpretable.
- **Within the plateau the sign reverses.** Restricted to origins from 2026-10-06 the `+4` bias is
  **−0.024 for cases and +0.022 for deaths** — i.e. the over-call is a property of the declining
  September–October stretch, not of the current one.
- **New this round:** the over-call is *larger* in deaths than in cases at `+3`/`+4` over all
  origins, which is the same ρ-drift artefact in reverse — at historical origins the estimator
  occasionally projected ρ up when it did not rise. The cap and the 35% shrinkage already take most
  of that out (the uncapped keep-55% setting's `+4` deaths bias is −0.170; the shipped
  one's is −0.094).

This remains the single largest known weakness in the `+4` row. If the next two rounds show the same
`+4` over-call *with a flat anchor-level trend*, it becomes a bias correction rather than a regime
artefact and should be applied then.

---

## 10. Key assumptions, and where the data are too thin

1. **The series is the truth about what gets reported.** Every current-outbreak figure comes from
   `data/processed/DRC_numerical_data_daily.csv`. ECDC reproduces both its levels and its weekly
   increments exactly at its two most recent data cut-offs, so there is **no disagreement to record
   this round**.
2. **Reported ≠ true.** ECDC: the outbreak is "likely … larger than currently reported". This
   forecast makes no correction for that and must not be read as an epidemic-size forecast. Note in
   particular that a rising *reported* deaths/cases ratio is as consistent with **falling
   ascertainment of mild cases** as with anything else — ECDC's own Ituri-versus-national split
   (≈0.494 against 0.557) points that way — and this file forecasts the reported ratio, not a
   fatality risk.
3. **No turning point is imposed in cases.** `r0 = −0.000682/day`, essentially flat, with symmetric
   damping. Supported by §4.1, §4.2 and §7. A real decline would appear in the lower tail, which has
   room for it: P(`+4` week below 440) = 0.461.
4. **The ratio now has both a level and a drift, and this is the judgment call most likely to be
   wrong this round** — as its predecessor was last round, in the opposite direction. The level
   moves 0.5203 → 0.5702 on six days of data; the drift is +0.0074/week damped to nothing. Three
   things could make it wrong: the move could revert (the record says a high ρ7 week is followed by
   0.90× — the model already prices most of that, landing at 0.5724 against the reversion-implied
   0.563–0.579); it could be an Ituri-versus-periphery composition effect that unwinds as case
   finding improves in the newer provinces; or it could **understate** the move, since the deaths
   series' own level blend reads 270.3/week against the shipped 260.5 (§5.3). The published 50% band
   at `+4`, 214–323, covers all three.
5. **One bulk reclassification in 206 days is the base rate.** `DUMP_HAZARD = 0.0030/day` → ≈2.1%
   per 7-day window, ≈2.4% for the 8-day `+1`, ≈8.5% over the four windows. Held, not cut to zero,
   because ECDC still describes DRC's figures as "under continuous review and harmonisation" —
   though 136 dump-free days and suspected-case columns blank since 2026-08-04 argue the 2026-07-22
   pathway has closed.
6. **Where the data are genuinely too thin.**
   - **December and the New Year.** The record contains none of it. Two of the four windows contain
     a public holiday. §7.1 declares two named knobs for this and states plainly that they are
     judgment calls the backtest cannot price. **This is the largest unmodelled risk in the `+3` and
     `+4` rows.**
   - **The ratio move rests on six days.** 250 deaths. The trend behind it rests on 14–16 weekly
     points. Every piece of machinery in §5.3 — the cap, the 35% shrinkage, the 0.70 damping, the
     widened slope sd — exists because six days is not much, and the round would have shipped a
     materially different deaths number had any of them been set differently. The sweep that chose
     them is in `numbers_rhosweep_2026-12-08.json` and the alternatives are tabulated in §5.3.
   - **`+4` at 29 days exceeds the 21-day operational horizon the medRxiv evaluation recommends**,
     and is a day longer than any previous round's `+4`. Its interval is correspondingly the widest
     (90% width 113% of the median) and §9 records the measured bias it does not correct.
   - **The 2026-11-02 hole** is permanent; every rate divides by the true span.
   - **The isolation column** is not used for anything (§4.8).
   - **A single week's weekday profile is not identified** (§4.7): measured spread 0.0695 against a
     sampling se of 0.0792. It is shrunk to a quarter and, at this anchor, is worth +0.26% on the
     `+1` median and exactly nothing at `+2..+4`.

---

## 11. Self-check

`numbers_validate_2026-12-08.py` re-derives the anchor, the horizons and the window lengths from the
raw series **without importing the model** and tests every condition in the specification:
**245 checks, 0 failures.**

- Header matches the specification exactly and is byte-identical to the previous round's; **16
  rows**, one per metric × type × horizon; row ordering identical to
  `forecasts/numbers/2026-12-01_full.csv`; `country` = `DRC` on every row.
- All values non-negative integers with no decimal part; the 19-quantile ladder is ascending on
  every row (`lo90 ≤ lo80 ≤ … ≤ median ≤ … ≤ hi90`).
- `days_from_anchor` = **8 / 15 / 22 / 29**, re-derived from the anchor date; `new` covers **8 days**
  at `+1` (the bridging interval) and **7 days** at `+2..+4`.
- Cumulative quantiles are ≥ the anchor on every row and non-decreasing across horizons at every
  quantile; at `+1`, cumulative = anchor + new at **all 19** quantiles, for both metrics.
- Every current-outbreak figure traces to `data/processed/DRC_numerical_data_daily.csv`; every web
  input is cited with URL and date in §1.2; every CSV value is a marginal quantile of the simulated
  joint distribution produced by `reasoning/code/numbers_forecast_2026-12-08.py`.
