# DRC — reported confirmed case & death numbers forecast
## Round 2026-12-29 (2026 Bundibugyo virus disease outbreak)

**Scope.** This file forecasts **reported confirmed counts only** — what the DRC national INSP
sitrep series prints on each horizon date. It is not a forecast of infections, of
under-ascertainment, of curve-shape change, or of spillover. Nothing operational, biological,
clinical or laboratory-related is used, stored or recorded anywhere in this round.

| | |
|---|---|
| `forecast_date` | **2026-12-29** |
| Information cutoff | **2026-12-29 01:14 UTC** (pipeline issue time = the data-sync commit `bc54036`) |
| `anchor_date` | **2026-12-25** (a **Friday**, and Christmas Day) |
| anchor, confirmed cases | **14 001** |
| anchor, confirmed deaths | **7 066** |
| horizons `+1..+4` | 2027-01-03, 2027-01-10, 2027-01-17, 2027-01-24 |
| `days_from_anchor` | **9, 16, 23, 30** |
| window lengths | **9 d at `+1`** (bridging), **7 d at `+2..+4`** |
| CSV | `forecasts/numbers/2026-12-29_full.csv` (16 rows) |

**Headline.** The decline last round leaned on reverted. The trailing 7-day case rate went
**58.29 → 62.14/day** and the 7-day dip ratio **0.833 → 1.066**; the five level windows, which
last round spanned 10.5% top-to-bottom, now span **5.4%**. What survives is something smaller and
steadier: a **gentle, broad decline of roughly 1%/week** on which three previously-disagreeing
estimators have converged — the weighted quasi-Poisson fit at **−1.71%/week**, the anchor-grid
12-week slope at **−1.20%/week** (t −1.99) and the Sunday-grid 10- and 12-week slopes at
**−1.17%** (t −2.66) and **−0.86%** (t −2.59) — plus a 14-day step test that has stopped being
null (0.933 for cases, 0.893 for deaths). The level estimate rises **60.56 → 61.40 cases/day**
(423.9 → **429.8/week**) and the shrunk growth rate moves −0.00304 → **−0.00085/day** (weekly
×0.9940). Published medians: **538 / 437 / 425 / 424** cases (the first over **nine** days;
weekly equivalents 418 / 437 / 425 / 424) and **321 / 259 / 254 / 254** deaths (weekly
equivalents 250 / 259 / 254 / 254). Cumulative `+4` medians **15 844** cases and **8 168** deaths.

**The three things that changed, and why.**

1. **Last round's `+1` came in 8% high on cases and 14% high on deaths, and the single largest
   identifiable cause was the holiday block** (§3, §6). That block was declared, not measured,
   because "the series contains no December". The series now contains Christmas, and Christmas
   did **not** depress the reported week: the 7 days ending Christmas Day printed **435 cases and
   266 deaths** against **408 and 225** in the 7 days before (+6.6% and +18.2%).
   `HOLIDAY_DEFER_MEAN` goes **0.025 → 0.015** and `HOLIDAY_DEFER_SD` **0.060 → 0.050**.
2. **A belief the last round's model stated as fact turned out to be false, and a new audit
   replaces it with a measurement** (§4.6, §7.3). Last round asserted that rows carrying the
   other columns but not the confirmed columns "are never backfilled" and raised
   `MISS_PROB_HOLIDAY` to 0.11 on that basis. **2026-12-19 was exactly such a row and it now
   carries 13 637 / 6 843** — filled at the very next sync. The new PART S backfill audit walks
   all 20 git revisions of the series and separates *tail* blanks (the ordinary 3–4 day
   confirmation lag; always filled) from *interior* blanks (real gaps; 14 ever seen, 3 later
   filled, 11 never). `MISS_PROB_HOLIDAY` goes **0.11 → 0.08**.
3. **The one width cut made last round is held, not extended** (§7.2). Every fully-observed
   horizon in the calibration record was produced with the *old*, wide `GROWTH_SD`; the
   2026-12-22 round was the first to ship 0.0080 and none of its horizons is fully observed. This
   round therefore has **no new information** about that cut and makes no further one on the
   strength of a record that cannot yet see it.

---

## 1. Sources

### 1.1 In-repo — the only source of current-outbreak figures

| File | Use |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | **The reference series.** 215 DRC rows carrying confirmed counts, dated 2026-05-14 → 2026-12-25; the 2026-12-26 and 2026-12-27 rows exist but carry only `national_suspected_cases_in_isolation` (229, 900) and, on 12-27, `national_cumulative_recovered_cases` (3 963). Columns used: `national_cumulative_confirmed_cases`, `national_cumulative_confirmed_deaths`; `national_suspected_cases_in_isolation` for the standing leading-indicator check (§8.3). |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance: the series is assembled from the INRB-UMIE/BDBV2026-Data repository (`insp_sitrep/processed/…__daily.csv`). It records `latest_date` **2026-12-25**, `latest_value` **14 001** (cases) and **7 066** (deaths), which match the series exactly. |
| `forecasts/numbers/*_full.csv` (22 prior rounds, newest 2026-12-22) | Scored in §3. There is **no `prior_forecasts/` mount** this round — `ls prior_forecasts` returns "No such file or directory" — so the in-repo CSVs are the scoring material. |
| `reasoning/2026-12-22_numbers-forecast-full.md` | The prior round, used as a prior and not as a template. Its architecture is carried forward; five parameters move (§7). |
| `data/processed/uganda/` | Checked and **not used**: Uganda's outbreak was declared over on 2026-08-27 and this file forecasts DRC only. |

**Anchor derivation.** The latest date on or before the cutoff on which the series reports either
cumulative confirmed metric is **2026-12-25** (cases 14 001, deaths 7 066); both metrics are
present on that row. `numbers_validate_2026-12-29.py` re-derives this from the raw CSV **without
importing the model** and confirms it, together with the horizon dates, the 9/7/7/7 window
lengths, and the fact that 2026-12-26 and 2026-12-27 carry neither confirmed metric.

**2026-12-25 is a Friday**, so the `+1` window `(2026-12-25, 2027-01-03]` is **nine days** and
`+2..+4` are exactly seven. The anchor date is itself Christmas Day.

**Gaps.** 11 of the 226 days from 2026-05-14 to the anchor carry no confirmed-count row (4.87%);
Sundays reported **31 of 32**. Only one gap falls in the last 60 days before the anchor
(2026-11-02, still blank eight weeks on). Every rate in this round divides by the **true span in
days**, never by the number of rows. There are **zero** deaths-only and **zero** cases-only
blanks in the whole record: when the confirmed columns are blank, both are blank.

**Revisions.** `numbers_evidence_2026-12-29.py` PART R diffs the series against its own git blob
from the 2026-12-22 commit (`70338dd`, 2026-12-22 00:58Z): the file gained **seven** new
confirmed-count rows (2026-12-19 … 2026-12-25) and carried **zero** retrospective revisions to
any earlier value. Confirmed counts in this series are not revised once printed, so there is no
right-truncation correction to make. The one row that *changed* did so by being **filled**, not
revised: 2026-12-19 went from blank to 13 637 / 6 843 (§4.6).

### 1.2 Web — corroboration and population-level context; never a count this forecast depends on

| Source | Published / retrieved | What it contributed |
|---|---|---|
| [ECDC — Ebola disease outbreak caused by Bundibugyo virus, Multi-country, 2026 (event 2026-EIP-00026), update of 2026-12-23](https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-23) | published 2026-12-23, DRC figures "as of 22 December" with data up to 2026-12-21; retrieved 2026-12-29 | **Exact independent confirmation of the in-repo series.** Its national totals **13 759 / 6 917** reproduce the in-repo **2026-12-21** row exactly, and its stated increment since the 2026-12-17 update — "**367** additional confirmed cases and **207** deaths" — reproduces 13 759 − 13 392 = 367 and 6 917 − 6 710 = 207 exactly. Qualitative, population level: **8 provinces**; **69 of 178 health zones** — *unchanged for a fifth consecutive update*; **contact follow-up 78.6%**, recovering from 74.4% (2026-12-17) toward the 81–85% of late November; DRC's figures "under continuous review and harmonisation"; ECDC notes gaps in epidemiological information and judges the outbreak "likely larger than currently reported". The page makes **no trend statement**. Also: Kenya declared Ebola-free 2026-12-23, Nigeria 2026-12-07, Uganda 2026-08-27 — i.e. DRC is now the only country with active transmission, which is why this file forecasts DRC alone. |
| [ECDC update of 2026-12-17](https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-17) | published 2026-12-17, data to 2026-12-15; carried forward from last round | Its totals 13 392 / 6 710 match the in-repo 2026-12-15 row exactly. |
| [CDC Center for Forecasting and Outbreak Analytics — "Scenario assessment: 2026 Ebola disease outbreak caused by Bundibugyo virus in the Democratic Republic of Congo"](https://www.cdc.gov/cfa-qualitative-assessments/php/data-research/eboladrc2026-scenarioassessment.html) | published 2026-11-02, indicator levels as of 2026-10-30; re-checked 2026-12-29, **still the newest edition** | **The existing published scenario analysis whose window overlaps this forecast's.** Scenarios run **through January 2027**, i.e. they cover `+1` through `+4`. CDC assesses **Scenario C** (very large, sustained outbreak, new cases still increasing) as most likely with **moderate confidence**; 5 indicators consistent only with C, 2 with B or C, 1 only with B, and **none** with Scenario A (rapid control). **No parameter is taken from it**; it is the basis for the §8.1 judgment that no turning point is imposed inside the window. |
| [CDC MMWR — "Modeled Scenario Projections for the Ebola Disease Outbreak Caused by Bundibugyo Virus, 2026"](https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm) | published mid-2026; checked 2026-12-29 and **not used for any number** | Its projections are from June 2026 and are superseded by the observed series by a factor of several. Recorded as checked so its absence from the method is deliberate. |
| [medRxiv 10.64898/2026.07.28.26359159 — "How Predictable Was the 2026 Bundibugyo Virus Disease Outbreak? A Rolling-Origin Evaluation of Short-Term Forecast Models"](https://www.medrxiv.org/content/10.64898/2026.07.28.26359159v1.full) | posted 2026-07-30; **carried forward from prior rounds, not re-fetched** | **Methodology only.** The naive "mean of the last seven daily increments" baseline had the best or near-best point accuracy at every horizon; **21 days is the longest routine operational horizon recommended**, which is why §8.3 flags `+4` (30 days) as the weakest row. That baseline is scored head to head against the shipped procedure in §9.2. |
| [WHO Disease Outbreak News 2026-DON622](https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON622) | published 2026-10-23; **still the most recent DON retrievable at the cutoff** | Carried for context, not for a count. Population level: "sustained, high-level transmission continues". |

Searches for a WHO Disease Outbreak News item dated November or December 2026, for a December
update to the CDC scenario assessment, and for any published numeric projection covering January
2027 returned nothing newer than the above; that absence is recorded here rather than left
silent. Nothing operational, biological or clinical was read, retained or used from any of these
sources; where a page mixed response detail with epidemiological summary, only the
population-level summary was taken.

**Disagreements with the series.** **None this round** — the first round in this task's record
with zero numerical disagreement. ECDC's cumulative totals and its stated weekly increments both
reproduce the in-repo series exactly (last round its increment was one unit off). ECDC's and
CDC's statements that the outbreak is larger than reported are **under-ascertainment**
statements, not disagreements with the reported series, and this forecast is of the reported
series.

**One web input carries weight as context rather than as a number.** ECDC's contact follow-up
indicator has gone **81.6% → 74.4% → 78.6%** over three weekly updates. Last round the fall to
74.4% was one of the arguments for taking part of the observed dip at face value as an
*ascertainment* effect. It has now partly rebounded, in the same week that the reported case rate
rebounded — which is consistent with the dip having been an ascertainment wobble rather than a
change in transmission, and is one reason the growth shrinkage stays where it is (§5.2).

### 1.3 Code — all under `reasoning/code/`, all executed

| Script | Role |
|---|---|
| `numbers_evidence_2026-12-29.py` | Evidence A–T: trailing-window rates; the Friday **and** Sunday weekly grids with log-slope t-statistics; quasi-Poisson growth fits; weekday relatives against their own sampling error; the weekly `rho` series with slopes, fitted levels and autocorrelation; `rho` mean reversion; NegBin dispersion k; the reporting-gap census; the anchor-day outlier test; the dip and its percentile; the dip-conditional forward rate; the leave-one-day-out jackknife; step tests; week-on-week mean reversion; the differenced isolation leading-indicator test; the scoring of all 22 prior rounds; the death-lag scan; the git revision audit; **PART S, the new backfill audit across all 20 git revisions**; **PART T, holiday/weekend gap behaviour and the Christmas week now observed**. → `numbers_evidence_2026-12-29.json` |
| `numbers_model_2026-12-29.py` | **The model.** The named `PARAMS` block, `estimate()` and the Monte Carlo `simulate()`. The engine (`load_series`, `frame`, `_window_rate`, `_qp_growth`, `_qp_growth_drop_influential`, `_weekday_rel`, `_rho_weekly`, `_rho_slope`, `_rho_fitted_level`, `estimate`, `simulate`, `quantiles`) is carried forward **byte-identical** from `numbers_model_2026-12-22.py` (verified by direct string comparison after normalising the two deliberate date edits); only PARAMS moves. Imported unchanged by the generator, the backtest and the diagnostics. |
| `numbers_backtest_2026-12-29.py` | Rolling-origin backtest at **23** pseudo-forecast dates (2026-07-21 → 2026-12-22, weekly Tuesdays), each replayed at this round's real **four-day** reporting lag so that every replayed round has the live structure — Friday anchor, 9/16/23/30-day horizons. The last origin has no horizon observed yet, so **22 origins and 164 horizons** actually score. PART A shipped, PART B the `GROWTH_SD` grid, PART C/C2 the naive baseline over all origins and over the plateau subset, PART D the shipped model on the plateau subset, **PART E the `GROWTH_PERSISTENCE_WEIGHT` sweep**, **PART F the `RHO_PERSISTENCE_WEIGHT` sweep plus the new rho-level diagnostic**. → `numbers_backtest_2026-12-29.json` |
| `numbers_forecast_2026-12-29.py` | **The generator.** Writes the shipped CSV, prints the deterministic central path and the holiday-free counterfactual, and writes `numbers_params_2026-12-29.json`. |
| `numbers_diag_2026-12-29.py` | Diagnostics quoted in §7–§9: implied log-sds, horizon dependence, joint statements, sanity benchmarks, the prior round re-scored. → `numbers_diag_2026-12-29.json` |
| `numbers_validate_2026-12-29.py` | Independent self-check: re-derives the anchor, horizons and window lengths from the series **without importing the model** and tests every specification condition on the CSV. **540 checks, 0 failures.** |

---

## 2. Frame

`forecast_date` = 2026-12-29. The first four Sundays strictly after it are 2027-01-03,
2027-01-10, 2027-01-17 and 2027-01-24. The anchor is 2026-12-25, so

| horizon | date | `days_from_anchor` | window | length |
|---|---|---|---|---|
| `+1` | 2027-01-03 | 9 | 2026-12-26 … 2027-01-03 | **9 days** (bridging) |
| `+2` | 2027-01-10 | 16 | 2027-01-04 … 2027-01-10 | 7 days |
| `+3` | 2027-01-17 | 23 | 2027-01-11 … 2027-01-17 | 7 days |
| `+4` | 2027-01-24 | 30 | 2027-01-18 … 2027-01-24 | 7 days |

`new` at `+1` is the reported increase from 2026-12-25 (exclusive) to 2027-01-03 (inclusive) —
nine days, so **its median is not comparable week-for-week with `+2..+4`**: 538 over nine days is
418 per seven. `cumulative` is the reported cumulative count on the horizon date. Because
2026-12-26 and 2026-12-27 carry no confirmed row, whatever was confirmed on those two days
appears in the first later row that prints — inside the `+1` window either way, so the nine-day
increment is unaffected. Those two days have already elapsed: their contribution is *determined
but unknown*, which is reporting uncertainty rather than epidemiological uncertainty, and §7.3
prices it.

---

## 3. The previous round, scored

There is no `prior_forecasts/` mount, so the prior round is read from
`forecasts/numbers/2026-12-22_full.csv` (anchor 2026-12-18, cases 13 566, deaths 6 800). Its `+1`
horizon was **2026-12-27**, a nine-day window; the series now runs to 2026-12-25, i.e. **seven of
those nine days (78%) are observed**. Over 2026-12-19 … 2026-12-25 the series added
**14 001 − 13 566 = 435 cases** and **7 066 − 6 800 = 266 deaths**. Pro-rating by 9/7:

| | pro-rated observed | published median | ratio | percentile of its own ladder | inside 50% band? |
|---|---|---|---|---|---|
| cases `+1` | 435 × 9/7 = **559.3** | 518 | **1.080** | **67.8th** | yes (hi50 = 580) |
| deaths `+1` | 266 × 9/7 = **342.0** | 300 | **1.140** | **76.4th** | **no** — just outside (hi50 = 339) |

**What that says.** Both calls were **8–14% low**, both in the same direction; the case call
stayed inside its 50% band and the deaths call fell marginally outside the top of its own
(PIT 0.764 against the 0.75 edge). This is the **exact mirror of the round before**, whose
`+1` medians were 8–9% *high*. Two consecutive same-magnitude errors in opposite directions are
the signature of a model that is tracking a flat series and over-reacting to the most recent
week — which is precisely what the 0.65 growth shrinkage exists to limit, and an argument for
leaving it alone rather than moving it again (§5.2).

**Decomposing last round's 8% case miss**, because the decomposition is what drives this round's
parameter changes:

| contribution | size | fate this round |
|---|---|---|
| holiday block (`HOLIDAY_DEFER_MEAN` + `MISS_PROB_HOLIDAY`) took 3.4% off the `+1` median | **−3.4%** | **reduced** — Christmas is now observed and did not depress the week (§6) |
| level estimate `L0` = 60.56/day against a realised 62.14/day | **−2.6%** | self-correcting: the level windows have re-converged and `L0` is now 61.40 |
| damped growth decay across the nine days | ≈ **−1.3%** | **reduced** — `r0` moves −0.00304 → −0.00085/day |
| residual (median-vs-mean, weekday, rounding) | ≈ −0.7% | unchanged |

The deaths miss (14%) is the case miss plus a ratio miss: the shipped `rho0` was **0.57227** and
the realised seven-day ratio was 266/435 = **0.6115**, i.e. **6.4% low**. That is the same sign as
the standing plateau-era deaths bias (§7.4). This round `rho0` rises to **0.59298** with **no knob
touched** — the inputs moved on their own — which is most of the correction that bias calls for.

**The prior round's `rho` mean-reversion call is scored too, and this time it lost.** Last round
recorded that pure mean reversion predicted 0.5366 against the shipped 0.5723 and treated the gap
as the round's main deaths-side downside risk. The realised value was **0.6115** — *above* the
shipped value, not below it. Mean reversion has now lost two of the three times it has been
scored, which is why it remains a recorded diagnostic and not an estimator (§5.3).

**Full-record calibration** (`numbers_evidence_2026-12-29.json` PART P; fully observed horizons
from origins on or after 2026-10-01, n = 11 / 10 / 9 / 8 at `+1..+4`):

| | `+1` | `+2` | `+3` | `+4` |
|---|---|---|---|---|
| cases: bias (mean log ratio) | +0.022 | +0.006 | +0.003 | −0.009 |
| cases: realised log-error sd | 0.058 | 0.087 | 0.102 | 0.085 |
| cases: 50% coverage | **1.00** | **1.00** | **1.00** | **1.00** |
| deaths: bias | +0.041 | +0.054 | +0.084 | +0.077 |
| deaths: realised log-error sd | 0.113 | 0.135 | 0.151 | 0.132 |
| deaths: 50% coverage | 0.73 | 0.80 | 0.78 | 0.88 |

**This table must be read with a caveat that was not needed last round: every horizon in it was
produced with the OLD, wide `GROWTH_SD` of 0.0146.** The cut to 0.0080 shipped for the first time
on 2026-12-22 and none of that round's horizons is fully observed. The table therefore says
nothing about whether 0.0080 is right, and no further cut is made on it (§7.2).

---

## 4. What the series says at this anchor

### 4.1 Trailing rates (evidence A)

| W (days) | 5 | 7 | 10 | 14 | 21 | 28 | 42 | 56 | 84 |
|---|---|---|---|---|---|---|---|---|---|
| cases/day | 58.40 | **62.14** | 60.90 | 60.21 | 63.48 | 62.39 | 63.93 | 64.05 | 66.18 |
| deaths/day | 37.40 | **38.00** | 35.60 | 35.07 | 37.00 | 37.18 | 36.52 | 35.86 | 35.55 |
| rho | 0.640 | 0.612 | 0.585 | 0.582 | 0.583 | 0.596 | 0.571 | 0.560 | 0.537 |

The five level windows (7/10/14/21/28) span **60.21 → 63.48**, a top-to-bottom spread of **5.4%**
— half last round's 10.5%. The short windows have come back up to meet the long ones. Across the
long windows the series still steps down slowly: 66.18 (84 d) → 64.05 (56) → 63.93 (42) → 62.39
(28) → 60.21 (14), which is the ~1%/week decline the weekly grids also see.

### 4.2 Weekly counts (evidence B)

Anchor (Friday) grid, newest first:
`435 · 408 · 490 · 414 · 492 · 446 · 438 · 464 · 538 · 461 · 501 · 472 · 453 · 375 · 501 · 591`
Sunday grid to 2026-12-20: `431 · 438 · 474 · 480 · 454 · 442 · 458 · 472 · 508`.

Last week's **435** is up 6.6% on the **408** before it. The four-week mean is **436.8**, the
twelve-week mean **463.3** — i.e. the recent month runs about 5.7% below the quarter.

Weekly log-slopes, with t-statistics: Friday grid −0.0035 (4 wk, t −0.08), −0.0148 (6, −0.73),
−0.0083 (8, −0.74), −0.0137 (10, −1.58), **−0.0120 (12, −1.99)**, −0.0011 (14, −0.18), −0.0084
(16, −1.46); Sunday grid **−0.0402 (4, −4.39)**, −0.0070 (6, −0.63), −0.0071 (8, −1.18),
**−0.0117 (10, −2.66)**, **−0.0086 (12, −2.59)**, −0.0012 (14, −0.26). **For the first time in
this task's record several weekly slopes clear |t| = 2 — and all of them are small and negative,
in the −0.8%/week to −1.2%/week band.** The one dramatic reading, the Sunday-grid 4-week slope at
t −4.39, rests on four points (431, 438, 474, 480) that happen to fall in a line; the Friday-grid
4-week slope over the same period is −0.0035 with t −0.08. The honest summary is a *gentle, broad*
decline, not a turn.

### 4.3 Step tests (evidence L)

| comparison | recent | prior | ratio |
|---|---|---|---|
| cases, last 7 d vs prior 14 d | 62.14/day | 64.14/day | 0.969 |
| cases, last 12 d vs prior 14 d | 60.25 | 65.14 | 0.925 |
| cases, last 14 d vs prior 14 d | 60.21 | 64.57 | **0.933** |
| deaths, last 7 d vs prior 14 d | 38.00 | 36.50 | 1.041 |
| deaths, last 14 d vs prior 14 d | 35.07 | 39.29 | **0.893** |

Last round the 14-day step test was null (0.991 cases, 0.994 deaths) and the entire signal lived
in the last seven days. **That has reversed**: the 14-day footing now shows a ~7% step down while
the last seven days are *up*. The decline is real on a fortnight's view and absent on a week's.

### 4.4 The anchor day is a downside outlier (evidence I)

2026-12-25 — Christmas Day — printed **+55 cases** against a 64.71/day trailing seven-day base:
relative **0.850**, the **28th percentile of all days** and the **24th of the record's 21
Fridays** (mean 1.0785, sd 0.4652, z = **−0.491**). It matters twice: it sets `LEVEL_LOGSD` under
the standing symmetric rule (§7.1), and it is the single day holding the growth fits *down*
(§5.2, argument ii).

### 4.5 There is no dip this round (evidence J)

| | last 2 d | last 3 d | last 5 d | last 7 d |
|---|---|---|---|---|
| cases, ratio to own prior-7-day base | 1.026 (57th pct) | 0.926 (31st) | 0.948 (33rd) | **1.066 (60.6th)** |
| deaths | 1.382 (86th) | 1.057 (53rd) | 1.073 (50th) | **1.182 (71.4th)** |

Last round these read 0.833 (12.8th) and 0.787 (9.2nd). The dip reverted completely.

### 4.6 The backfill audit, and a correction to the previous round (evidence S — new)

Last round's model file stated, of rows that carry the other columns but not the two confirmed
columns, that "none of the three was ever backfilled", and raised `MISS_PROB_HOLIDAY` from 0.09 to
0.11 partly on that basis. **2026-12-19 was such a row at the 2026-12-22 sync and it now carries
13 637 / 6 843.** The claim was false in the only case that mattered.

PART S walks all **20 git revisions** of the series, oldest first, and separates two things the
earlier rounds conflated:

- a **tail blank** — a dated row *beyond* that version's last confirmed date — is the ordinary
  3–4 day confirmation lag. 2026-12-19 was one; 2026-12-26 and 2026-12-27 are two now. These are
  filled as the series advances;
- an **interior blank** — a date at or before that version's last confirmed date — is a real gap.
  **14** have ever been seen; **3** were later backfilled (2026-08-05, 2026-08-07, 2026-10-03) and
  **11** never were, a **21.4%** backfill rate.

The quantity that bears on a horizon date is the interior-blank rate, which is the **4.87%**
already in `MISS_PROB`. What *is* new and does support a holiday premium is the tail: this sync
carries **two** trailing partial rows, last sync carried **one**, and every sync before that
carried **zero** (checked directly against the git blobs). The confirmation lag has lengthened.
`MISS_PROB_HOLIDAY` therefore comes down to **0.08** — above the base rate, but no longer pricing
a belief the data refuted.

### 4.7 Weekday profile, dispersion, death lag (evidence D, G, Q)

No weekday signal survives its own sampling error in either metric for a tenth round (case
relative spread 0.058 against a per-cell sampling se of 0.075; deaths 0.077 against 0.084), so the
relatives are shrunk to a quarter and `+2..+4`, being whole weeks, are exactly profile-free. The
nine-day `+1` window holds one of every weekday plus a second Saturday and a second Sunday, whose
shrunk case relatives (0.9900, 1.0071) net to **8.9971 day-equivalents** — a 0.03% effect.

Day-level NegBin dispersion: cases k = 64.8 / 37.8 / 49.1 / 55.2 / 35.9 / 31.3 at 14/21/28/35/56/84
days; deaths 35.6 / 28.7 / 32.6 / 37.4 / 38.5 / 47.4. The standing rule (mean of the 21–56-day
readings) gives **44.5** and **34.3** → `K_DAY_CASES` 38 → **44**, `K_DAY_DEATHS` 38 → **34**. The
two metrics move in opposite directions, which is why the rule is applied to each separately.

The death-lag scan again puts its minimum at L = 5: CV of the weekly deaths-to-lagged-weekly-cases
ratio reads 0.1053 / 0.1415 / 0.1092 / 0.1017 / 0.0824 / 0.1342 / 0.0968 at L = 0 / 1 / 2 / 3 / 5
/ 7 / 14. **`DEATH_LAG_DAYS` is held at 0** and the reading is recorded rather than buried: with
12 weekly points the sampling se of a CV is ≈0.022, the 0.1053 → 0.0824 gap is ≈1.0 se, the two
lags flanking the pattern (L = 1 and L = 7) are again the two *worst* readings, the two rounds
that have now seen this share 11 of 12 weeks and so are not independent evidence, and with
`+2..+4` whole weeks in a near-flat series a five-day shift moves the deaths medians by well under
1%.

---

## 5. The central path, with the arithmetic

### 5.1 Case level `L0`

Equal weights on the five trailing windows, each **recentred** to the anchor by ×exp(`r0`·W/2)
(a W-day trailing rate estimates the level at the window midpoint, W/2 days back):

| W | raw cases/day | ×exp(r0·W/2) | recentred | weight |
|---|---|---|---|---|
| 7 | 62.1429 | 0.99701 | 61.9574 | 0.20 |
| 10 | 60.9000 | 0.99574 | 60.6405 | 0.20 |
| 14 | 60.2143 | 0.99404 | 59.8554 | 0.20 |
| 21 | 63.4762 | 0.99107 | 62.9095 | 0.20 |
| 28 | 62.3929 | 0.98811 | 61.6513 | 0.20 |

**`L0` = (61.9574 + 60.6405 + 59.8554 + 62.9095 + 61.6513)/5 = 61.4028 cases/day = 429.82/week.**

That sits 1.2% below last week's realised 435, 1.6% below the four-week mean of 436.8, and 7.2%
below the twelve-week mean of 463.3. The weights are **held** on the equal five-window blend for a
ninth round.

### 5.2 Case growth `r0`

The six interval-censored quasi-Poisson fits at this anchor, per day (weekly factor in brackets):

| W | 10 | 14 | 21 | 28 | 42 | 56 |
|---|---|---|---|---|---|---|
| r | +0.002090 (×1.015) | +0.003614 (×1.026) | −0.010976 (×0.926) | −0.001864 (×0.987) | −0.002405 (×0.983) | −0.001128 (×0.992) |

Weighted with `GROWTH_WEIGHTS` {10: .10, 14: .15, 21: .20, 28: .25, 42: .15, 56: .15}:

```
r_fit = .10(+0.002090) + .15(+0.003614) + .20(-0.010976)
      + .25(-0.001864) + .15(-0.002405) + .15(-0.001128)
      = -0.0024401 /day        (weekly x0.9830)
r0    = (1 - 0.65) x r_fit = 0.35 x (-0.0024401) = -0.00085404 /day   (weekly x0.99403)
```

Last round all six fits were negative and the weighted value was −0.008695/day; now two are
positive and the weighted value is a third of that. The shrinkage is **held at 0.65**, and this
round the arguments point **both ways**, which is exactly why it does not move:

1. **For believing the decline more: three estimators have converged.** Last round the QP fit said
   −6%/week while every weekly regression said nothing. This round the QP fit says −1.71%/week,
   the anchor-grid 12-week slope −1.20%/week (t −1.99) and the Sunday-grid 10- and 12-week slopes
   −1.17% (t −2.66) and −0.86% (t −2.59). The 14-day step test has stopped being null (§4.3).
2. **Against: the anchor day is a downside outlier and it is holding the fit down.** The
   leave-one-day-out jackknife (evidence K) names **2026-12-25 the most influential day in all six
   windows**, and dropping it moves every fit *up*: W10 +0.0021 → +0.0108, W14 +0.0036 → +0.0078,
   W21 −0.0110 → −0.0105, W28 −0.0019 → −0.0011, W42 −0.0024 → −0.0021, W56 −0.0011 → −0.0009.
   That is the exact mirror of last round, where the anchor day held the fit *up*.
3. **Against: last round over-believed a decline and paid 8% for it** (§3). Shrinking less now
   would repeat that mistake one week later.
4. **Against: weekly moves still mean-revert hard.** Lag-1 autocorrelation of week-on-week case
   log changes is **−0.725** over the last 12 changes, −0.419 over 16, −0.407 over 19 (evidence M).
5. **Against: no published source calls a national decline** (§1.2); the health-zone footprint is
   unchanged at 69 of 178 for a fifth ECDC update, and CDC's assessment still has no indicator at
   Scenario A.

**The knob was also swept, not merely argued about.** Backtest PART E, 22 scored origins, 164 scorable
horizons:

| `GROWTH_PERSISTENCE_WEIGHT` | all-record MAE | all-record 50% cov | plateau MAE | plateau 50% cov |
|---|---|---|---|---|
| 0.50 | 0.1849 | 0.46 | 0.0893 | 0.72 |
| **0.65 (shipped)** | **0.1687** | **0.49** | **0.0795** | **0.76** |
| 0.80 | 0.1544 | 0.55 | 0.0724 | 0.83 |

The sweep prefers **more** shrinkage, not less, on point accuracy in both samples. It is **not**
adopted, and the reason is arithmetic rather than loyalty: at *this* anchor `r_fit` is so small
that 0.65 and 0.80 give r0 = −0.000854 and −0.000488/day, a difference of 0.000366/day, which over
the damped 21.6 effective days to `+4` is **0.0079 in logs = 0.8%** on the `+4` median. The
backtest's 8.5% MAE improvement is therefore earned almost entirely at summer origins where
|`r_fit`| was ten times larger, and is invisible here. The finding is recorded for a round where
it would matter.

`DAMP` is held at 0.85/week, applied symmetrically so a drawn rebound decays exactly as a drawn
decline does; over the 30 days to `+4` the undamped 4.3 weeks of drift becomes 3.1.

### 5.3 The ratio rho

Weekly deaths/cases on the anchor (Friday) grid, newest first:
`0.6115 · 0.5515 · 0.5837 · 0.6377 · 0.5081 · 0.5448 · 0.5251 · 0.5259 · 0.4740 · 0.5792 · 0.4411 · 0.4979 · 0.5033 · 0.4693 · 0.4770 · 0.5127 · 0.4714 · 0.5257 · 0.5431 · 0.5615` (20 complete ratios).

**Drift.** log(weekly rho) on week index: −0.0183 (4 wk, t −0.58), +0.0210 (6, +1.07), +0.0206
(8, +2.00), +0.0157 (10, +1.77), +0.0201 (12, +2.95), +0.0181 (14, +3.58), +0.0148 (16, +3.61),
+0.0120 (18, +3.43). Six of eight positive, four at |t| > 2. Weighted with `RHO_SLOPE_WEIGHTS`
{4: .10, 6: .15, 8: .20, 10: .20, 12: .20, 14: .15}:

```
beta_fit = .10(-0.018255) + .15(+0.020974) + .20(+0.020650)
         + .20(+0.015655) + .20(+0.020077) + .15(+0.018061)
         = +0.0153061 /week      (below the +-0.030 cap, so the cap does not bind)
beta     = 0.35 x 0.0153061 = +0.0053571 /week
```

**Level A, recentred trailing windows** (×exp(beta·W/14)):

| W | raw | recentred | weight |
|---|---|---|---|
| 7 | 0.61149 | 0.61313 | 0.15 |
| 14 | 0.58244 | 0.58557 | 0.20 |
| 28 | 0.59588 | 0.60230 | 0.35 |
| 56 | 0.55980 | 0.57192 | 0.30 |

→ `rho_win` = 0.15(0.61313) + 0.20(0.58557) + 0.35(0.60230) + 0.30(0.57192) = **0.59147**.

**Level B, the regression-fitted value at the anchor week** over N = 8/10/12/14/16 weeks:
0.60138 / 0.59246 / 0.60000 / 0.59560 / 0.58676, equal weights → `rho_fit` = **0.59524**. The
guard `RHO_FIT_MIN_WEEKS = 18` is satisfied (20 ratios available).

```
rho0 = 0.60 x 0.59147 + 0.40 x 0.59524 = 0.59298
```

The two components differ by **0.6%**, so this blend is almost inert this round and moves `rho0`
by 0.15%. **The honest caveat recorded last round still stands and is repeated rather than
quietly dropped**: `RHO_FIT_BLEND` was introduced because weekly rho *oscillated*, and on the
Friday grid the lag-1 autocorrelation of weekly rho is **+0.215**, not negative. The knob is kept
because it is inert, not because its original rationale holds.

**Mean reversion still points down, and has now lost twice.** Regressing log(rho over the next 9
days / trailing 7-day rho) on log(trailing 7-day rho) over 104 plateau origins gives slope −0.499
(corr −0.528), and from today's rho7 = 0.6115 predicts **0.5673** — 4.5% below the shipped
`rho0`. Last round the same comparison predicted 0.5366 against a shipped 0.5723 and the realised
value came in at **0.6115**, i.e. *above* the shipped value. The diagnostic is recorded (§8.2) and
not acted on.

### 5.4 The independent check: is rho0 a biased estimator?

The standing plateau-era deaths bias (medians 4–8% low at every horizon, §3) could in principle be
a **ratio-level** error. Backtest PART F tests that directly: at each pseudo-origin,
compare the shipped `rho0` with the ratio actually realised over that origin's `+1` window.

| n | mean log error | sd | share of origins where realised > rho0 |
|---|---|---|---|
| 22 | **+0.0021** | 0.0748 | 0.36 |

**`rho0` is unbiased as a point estimate of the realised `+1` ratio.** The deaths bias is
therefore *not* a level error; it grows with horizon (+0.041 → +0.077 at `+1` → `+4`), which
points at the long-horizon drift term instead. The `RHO_PERSISTENCE_WEIGHT` sweep (PART F) moves
the full-record deaths bias from −0.0555 (0.40) to −0.0461 (0.65) to −0.0383 (0.85) — i.e. in the
*wrong* direction for the plateau, and in any case by less than 0.01 in logs. At this anchor,
going from the shipped shrinkage to no shrinkage at all would raise `rho` at `+4` from 0.5997 to
0.6163, i.e. move the `+4` deaths median by **2.8%** against a bias of 7.7%. **No knob available
can fix this bias, which is why none is moved and why it is named as the round's largest standing
model deficiency (§8.2).**

### 5.5 The deterministic central path

With `L0` = 61.4028/day, `r0` = −0.00085404/day damped at 0.85/week, `rho0` = 0.59298 drifting at
+0.0053571/week damped at 0.70/week, and **no** shocks, missing rows or holiday block
(generator output):

| horizon | window | days | cases/day | cases | rho (window mean) | deaths/day | deaths |
|---|---|---|---|---|---|---|---|
| `+1` | 2026-12-26 … 01-03 | 9 | 61.159 | **550.4** | 0.5949 | 36.385 | **327.5** |
| `+2` | 2027-01-04 … 01-10 | 7 | 60.819 | **425.7** | 0.5973 | 36.326 | **254.3** |
| `+3` | 2027-01-11 … 01-17 | 7 | 60.571 | **424.0** | 0.5987 | 36.263 | **253.8** |
| `+4` | 2027-01-18 … 01-24 | 7 | 60.361 | **422.5** | 0.5997 | 36.196 | **253.4** |

---

## 6. The holiday block, now measured rather than declared

A window is flagged if it contains 25 December or 1 January. **Only `+1` is flagged this round**
— its window 2026-12-26 … 2027-01-03 contains New Year's Day. **Christmas Day is the anchor date
itself and so falls in no window at all.** `+2`, `+3` and `+4` are ordinary.

Last round this block was declared outright, with the explicit note that "the series contains no
December". It now contains Christmas, and evidence T measures it:

| | 7 days ending 2026-12-25 | 7 days ending 2026-12-18 | change |
|---|---|---|---|
| confirmed cases | **435** | 408 | **+6.6%** |
| confirmed deaths | **266** | 225 | **+18.2%** |

**The holiday did not depress the reported week.** What did happen is confined to two things:
Christmas Day itself printed +55 cases against a 64.7/day base (−15%, §4.4), and the publication
tail lengthened to two trailing partial rows (§4.6). One slow day out of nine, with the slack
taken up inside the same window, is worth roughly 1.5%, not 2.5%. New Year's Day sits on **day 7
of the 9-day `+1` window**, so two further days remain inside the window to absorb it.

The only other in-series analogue, DRC Independence Day on 2026-06-30, remains uninformative: the
week containing it printed 325 cases against 247 the week before and 345 the week after — rising
throughout, because the outbreak was growing. It supports the *shape* of the assumption, not its
size.

Three parameters act only on the flagged window:

- `WIN_SHOCK_SD_HOLIDAY` = 0.095 (against 0.075), **held** — `+1` still contains New Year's Day
  *and* the two already-elapsed but unprinted days 2026-12-26 and 2026-12-27;
- `MISS_PROB_HOLIDAY` = **0.08** (from 0.11) — grounded in §4.6;
- `HOLIDAY_DEFER_MEAN` = **0.015** (from 0.025), `HOLIDAY_DEFER_SD` = **0.050** (from 0.060),
  clipped to [−0.08, +0.25]. This is a **transfer**: the flagged window hands a per-path fraction
  of its expected count to the *next* window, so it leaves the `+4` cumulative untouched on every
  path and only reshapes the middle.

**Its visible consequence, stated so no reader mistakes it for epidemiology** (generator output,
same seed, holiday block on vs off):

| | `+1` | `+2` | `+3` | `+4` |
|---|---|---|---|---|
| shipped case median | **538** | **437** | **425** | **424** |
| holiday-free counterfactual | 549 | 427 | 425 | 423 |
| difference | **−2.0%** | **+2.3%** | 0.0% | +0.2% |
| shipped deaths median | **321** | **259** | **254** | **254** |
| holiday-free counterfactual | 327 | 255 | 254 | 254 |
| difference | −1.8% | +1.6% | 0.0% | 0.0% |

The arithmetic: `+1` defers ≈1.5% of 550.4 ≈ 8 cases into `+2` and loses a further ≈0.5% to the
missed-Sunday branch; `+2` receives that ≈8 plus the pushed-forward missed-Sunday mass and defers
nothing itself (it is not flagged), so it gains ≈2.3%. **The holiday-free weekly case path is
427 / 427 / 425 / 423 — essentially flat and monotone. The published weekly path 418 / 437 / 425 /
424 rises from `+1` to `+2` purely because of the reporting calendar**, and last round's block,
which was three times this size, is the main reason that round's `+1` came in 8% low.

---

## 7. Uncertainty: what moved, and what deliberately did not

### 7.1 `LEVEL_LOGSD` held at 0.061

The standing symmetric anchor-day rule used since 2026-11-17: from a 2026-12-01 base of 0.060,
widen linearly in |z| at +3.38% per unit. Here z = **−0.491** (§4.4), so
`0.060 × (1 + 0.0338 × 0.491) = 0.0610` — the same value as last round, from the opposite sign of
z. **Direction is recorded and not acted on**: this anchor day is *low*, so the level estimate is
more likely too low than too high. The rule stays symmetric because **the directional reading has
now failed twice in a row**: 2026-12-12 was a low anchor day read as "the level may be
under-estimated" and the level turned out over-estimated; 2026-12-18 was a high anchor day read as
"more likely too high" and the level turned out **under**-estimated by 8%. A rule that is wrong
both ways is a statement about estimation error, not a forecast of the next print, and it is used
as one.

### 7.2 `GROWTH_SD` held at 0.0080 — the cut is not extended

Backtest PART B, 22 scored origins, 164 scorable horizons, overall:

| `GROWTH_SD` | 50% coverage | 90% coverage | MAE |
|---|---|---|---|
| 0.0146 (two rounds ago) | 0.57 | 0.92 | 0.1689 |
| 0.0110 | 0.52 | 0.89 | 0.1687 |
| **0.0080 (shipped)** | **0.49** | **0.88** | **0.1687** |
| 0.0060 | 0.48 | 0.85 | 0.1687 |

0.0080 remains the setting at which coverage is nearest nominal (0.50 / 0.90) across the whole
record, and MAE is flat across the grid, confirming it is a width knob and not a location knob.
The weekly log-slope regressions have standard errors of 0.0060 / 0.0086 / 0.0112 per week at
N = 12 / 10 / 8, i.e. 0.00086 / 0.00123 / 0.00160 per day, so 0.0080/day is still **5–9×** the
sampling error of the quantity it represents — a deliberate allowance for *model* uncertainty,
which is larger this round than last because several weekly slopes have now crossed |t| = 2 and a
genuine slow decline is live. `GROWTH_DF` stays at 4, so the drawn growth rate keeps heavy tails.

### 7.3 What is held, what moved, and why that is a decision

Moved: `K_DAY_CASES` 38 → **44** and `K_DAY_DEATHS` 38 → **34** (both mechanical, §4.7);
`MISS_PROB_HOLIDAY` 0.11 → **0.08**; `HOLIDAY_DEFER_MEAN` 0.025 → **0.015**; `HOLIDAY_DEFER_SD`
0.060 → **0.050** (all three §6, §4.6). Held: `LEVEL_LOGSD` (0.061), `GROWTH_SD` (0.0080),
`REGIME_SHIFT_SD` (0.042), `RW_SD` (0.0123), `WIN_SHOCK_SD` (0.075), `WIN_SHOCK_SD_HOLIDAY`
(0.095), `RHO_LEVEL_LOGSD` (0.030), `RHO_SLOPE_SD` (0.030), `RHO_EPS_SD` (0.020), `MISS_PROB`
(0.05), every dump parameter, and `DIP_REBOUND_ADJ` (1.000).

Three of those holds are decisions rather than inertia:

- `REGIME_SHIFT_SD` is flat in the horizon, so it is not what makes the far horizons wide, and it
  is the only term that prices a step in the reporting system itself. Supported again: zero
  retrospective revisions across the seven new rows.
- **Nothing on the deaths side is narrowed.** Its plateau 50% coverage (0.73–0.88) is the closest
  to nominal of anything in the file *and* its medians run 4–8% low; narrowing it would convert a
  width problem into a miss problem.
- `WIN_SHOCK_SD_HOLIDAY` stays at 0.095 even though the Christmas measurement was benign, because
  `+1` contains two already-elapsed days whose counts are determined but unprinted.

Resulting implied log-sds (from the published 50% bands, half-width ÷ 0.6745):

| | `+1` | `+2` | `+3` | `+4` |
|---|---|---|---|---|
| cases, shipped | 0.161 | 0.181 | 0.191 | **0.209** |
| cases, last round's equivalent | 0.169 | 0.213 | 0.203 | 0.212 |
| cases, realised on the plateau | 0.058 | 0.087 | 0.102 | 0.085 |
| deaths, shipped | 0.177 | 0.199 | 0.212 | **0.233** |
| deaths, realised on the plateau | 0.113 | 0.135 | 0.151 | 0.132 |

**How the width changes across horizons, and why.** The ladder is **monotone increasing this
round**, which last round's was not: last round `+2` and `+3` were both holiday-flagged and `+3`
came out narrower than `+2`; this round only `+1` is flagged, so the ordering is governed by pure
horizon distance. `+1` (0.161) is the narrowest despite holding New Year's Day, because nine days
of averaging damp the day-level noise more than seven do and because it is closest to the anchor;
it is nonetheless **wider than nine days of averaging alone would justify**, carrying the holiday
shock and deferral terms. `+1` → `+2` widens by 0.020 as two more weeks of growth and random-walk
uncertainty accumulate and the nine-day averaging is lost; `+2` → `+3` by 0.010 and `+3` → `+4` by
0.018, which is the `GROWTH_SD × cumdamp(t)` term growing while the damping slows it. The deaths
rows are uniformly 0.016–0.024 wider than the matching case rows, which is the `rho` level, slope
and per-window noise that cases do not carry.

**The honest tension.** Against the *plateau* record these intervals are still roughly 2× too wide
for cases. Against the *full* record the same settings give 50% coverage 0.49 and 90% coverage
0.88, essentially nominal. The plateau sample is 8–11 highly autocorrelated origins, none of which
contained a holiday or a candidate turning point; the full record contains both. The file is
calibrated to the full record and over-covered on the plateau, and that choice is deliberate.

### 7.4 The deaths bias, named and left uncorrected

Plateau-era deaths medians run **+0.041 / +0.054 / +0.084 / +0.077** in logs at `+1..+4` — low by
4–8%, same sign at every horizon, over 38 observations. §5.4 establishes that `rho0` is an
**unbiased** estimate of the realised `+1` ratio (mean log error +0.0021 over 22 origins), so this
is not a level error, and that no available knob moves it by more than 2.8% at `+4` against a 7.7%
bias. **No ad-hoc multiplier is applied**: a bias correction that is not attached to a mechanism
would be fitted to 8–11 autocorrelated origins and would be indistinguishable from curve-fitting
the backtest. What *has* happened mechanically is that `rho0` rose 0.572 → 0.593 on its own
inputs, which is worth +3.6% on every deaths row and is most of the correction the bias calls for.

---

## 8. Dependence between horizons, and what the quantiles do and do not mean

The four increments come from **one joint predictive distribution**, 400 000 Monte Carlo paths,
seed 20261229. Each path draws **once**: a level multiplier, a growth rate, a regime-shift factor,
a `rho` level, a `rho` slope and (for the flagged window) a deferral fraction; then **one
continuous random walk** across all 30 days; then **one reporting shock per window, shared between
cases and deaths** because they come out of the same sitrep. `new` and `cumulative` are
accumulated **on each path**, so `cumulative = anchor + cumsum(new)` holds path-by-path and the
published cumulative quantiles are the marginals of that joint object, not sums of the `new`
quantiles.

Realised dependence in the shipped simulation (correlation of log `new`):

| cases | `+1` | `+2` | `+3` | `+4` | | deaths | `+1` | `+2` | `+3` | `+4` |
|---|---|---|---|---|---|---|---|---|---|---|
| `+1` | 1.00 | 0.13 | 0.29 | 0.29 | | `+1` | 1.00 | 0.20 | 0.29 | 0.29 |
| `+2` | | 1.00 | 0.39 | 0.45 | | `+2` | | 1.00 | 0.43 | 0.46 |
| `+3` | | | 1.00 | 0.53 | | `+3` | | | 1.00 | 0.56 |

Correlation between cases and deaths at the same horizon is **0.82–0.86**. The low `+1`/`+2`
correlation is not an accident and is not a claim about epidemiology: the holiday **transfer**
anti-correlates those two windows (what `+1` loses, `+2` gains) and partly cancels the positive
shared-level correlation. By `+3`/`+4`, where no transfer operates, it rises to 0.53.

**Only at `+1` does each cumulative quantile equal anchor + the matching `new` quantile** — the
validator checks this at all 19 quantiles for both metrics (e.g. cases `+1`: lo90 14 001 + 410 =
14 411; median 14 001 + 538 = 14 539; hi90 14 001 + 711 = 14 712). Elsewhere quantiles do not add:
the four published case medians sum to 1 824, while the joint median of the four-week total is
**1 843**.

A few joint statements the object supports, which no row of the CSV states on its own: the
four-week total of new confirmed cases has a 90% interval of **1 465 – 2 354** (median 1 843) and
of new confirmed deaths **854 – 1 437** (median 1 102); P(cumulative confirmed cases ≥ 15 500 on
2027-01-24) = **0.93** and ≥ 16 000 = **0.28**; P(cumulative confirmed deaths ≥ 8 000) = **0.86**;
and P(the `+4` week runs below the `+1` week on a per-seven-day basis) = **0.48** — i.e. the model
is genuinely undecided about whether the gentle decline continues.

### 8.1 Interventions and turning points

No turning point is imposed. The evidence for a *slow decline* has strengthened and is in the
central path (§5.2); the evidence for a *turn* has not. Against reading the decline as control:
the affected footprint is **unchanged at 69 of 178 health zones for a fifth consecutive ECDC
update**, and the newest published scenario analysis (CDC, 2026-11-02, window through January
2027) still has Scenario C most likely and **no** indicator at its "rapid control" scenario. For
it: contact follow-up has recovered to 78.6% and three neighbouring countries are now Ebola-free,
so the response is not deteriorating. **No pharmaceutical intervention effect is modelled**: no
source retrievable at the cutoff reports one operating at national scale inside this window, and
the reported-count target would in any case respond to case-finding capacity before it responded
to anything else. What *is* modelled is the mechanical effect of the reporting calendar (§6),
which is a surveillance effect and is labelled as one.

### 8.2 Named residual risks, in order of size

1. **The deaths medians run 5–8% low on the plateau and nothing in the model fixes it** (§7.4).
   This is the largest *known* defect in the file. If it repeats, `+3` and `+4` deaths will land
   near `hi30` (276 and 278 against medians of 254 — an 8% miss is 274).
2. **The slow decline is real and compounds.** Taking `L0` = 429.8/week and running it undamped
   to the `+4` window midpoint (day 26.5 = 3.79 weeks): at the anchor-grid 12-week slope of
   −1.20%/week that is 429.8 × 0.9880^3.79 = **411** against a published median of 424, comfortably
   inside the 50% band (`lo50` 368). At the Sunday-grid 4-week reading of −4.02%/week it is
   429.8 × 0.9598^3.79 = **368**, exactly the `lo50` edge. The 90% interval covers both
   (`lo90` 294).
3. **`rho` reverts to 0.5673 rather than holding 0.5930** (§5.3). That is −4.3% on every deaths
   row: 254 × 0.957 ≈ **243** at `+4` against a median of 254, inside the 50% band (`lo50` 217). It is recorded
   even though the same call failed last round, because it will eventually be right.
4. **New Year reporting need not behave like Christmas.** One holiday is one observation. If New
   Year produces the 20–30% confirmation dip a European surveillance system would show, the
   shipped 1.5% transfer is far too small and `+1` would land near `lo70`–`lo80`. This is the
   largest *unquantified* risk in the round and it is why `WIN_SHOCK_SD_HOLIDAY` is not narrowed.
5. **The anchor day is a downside outlier** (§4.4). If +55 was a blip rather than a level, `L0` is
   ~1% too low — which, given 2 and 3 above, happens to cut against them.
6. **The dip-conditional regression disagrees by 3.3%.** Fitted on 104 plateau origins (slope
   +0.750, corr +0.686) it predicts **59.22 cases/day** over the next nine days and 35.91
   deaths/day, against the model's central 61.17 and 36.39. The gap is not closed with a knob: the
   regression's intercept embeds the average plateau-era decay over *all* 104 origins, a different
   and slower-moving quantity than the live trend, and its effective n is about 12. Last round the
   equivalent gap pointed the other way (model 1.1% above) and the model was still 8% low.

### 8.3 Where the data were too thin for a defensible forecast

- **New Year reporting behaviour in DRC.** Christmas is now one observation; New Year is none.
  §6 is measured for Christmas and extrapolated for New Year, and that extrapolation is declared.
- **The isolation census as a leading indicator.** `national_suspected_cases_in_isolation` has
  fallen 1 143 → 846 over 2026-12-17 … 12-25, which looks like a downside signal. The properly
  **differenced** test (regress log(forward-9-day case rate / trailing 7-day rate) on isolation
  momentum, 104 plateau origins) returns corr −0.106 / +0.024 / −0.142 at lags 0 / 3 / 7 — **null
  for a tenth round**. No parameter depends on it. (The 2026-12-26 reading of 229 is plainly a
  partial-sitrep artefact and is not used for anything.)
- **Sub-national structure.** The series is national only. Province-level allocation, the Ituri
  share and the 69-of-178 health-zone footprint are context from ECDC and play no quantitative
  part.
- **`+4` at 30 days** exceeds the 21-day horizon the rolling-origin evaluation paper recommends as
  the routine operational limit; it is published because the specification requires it and is the
  weakest row in the file.

---

## 9. The shipped forecast

### 9.1 The CSV

`forecasts/numbers/2026-12-29_full.csv` — 16 rows, header exactly as specified. Medians and
central intervals:

| metric | type | `+1` 2027-01-03 | `+2` 2027-01-10 | `+3` 2027-01-17 | `+4` 2027-01-24 |
|---|---|---|---|---|---|
| cases | new (median) | **538** | **437** | **425** | **424** |
| | 50% band | 483 – 600 | 387 – 494 | 374 – 484 | 368 – 488 |
| | 90% band | 410 – 711 | 320 – 601 | 306 – 599 | 294 – 619 |
| cases | cumulative (median) | **14 539** | **14 982** | **15 414** | **15 844** |
| | 90% band | 14 411 – 14 712 | 14 791 – 15 245 | 15 136 – 15 792 | 15 466 – 16 355 |
| deaths | new (median) | **321** | **259** | **254** | **254** |
| | 50% band | 285 – 362 | 227 – 297 | 220 – 293 | 217 – 297 |
| | 90% band | 239 – 437 | 185 – 365 | 177 – 368 | 171 – 382 |
| deaths | cumulative (median) | **7 387** | **7 651** | **7 909** | **8 168** |
| | 90% band | 7 305 – 7 503 | 7 524 – 7 826 | 7 726 – 8 158 | 7 920 – 8 503 |

Weekly equivalents of the `+1` medians (÷9 ×7): **418 cases, 250 deaths** — i.e. the model's
weekly case path is 418 → 437 → 425 → 424, which rises through the middle only because of the
holiday transfer; the holiday-free weekly path is 427 → 427 → 425 → 423, flat and monotone.

### 9.2 Sanity benchmarks

| | `+1` (9 d) | `+2` | `+3` | `+4` |
|---|---|---|---|---|
| shipped case median | 538 | 437 | 425 | 424 |
| naive baseline (last 7-day rate × window) | 559 | 435 | 435 | 435 |
| persistence at the 28-day rate (62.39/day) | 562 | 437 | 437 | 437 |
| persistence at the 4-week mean (436.8/wk) | 562 | 437 | 437 | 437 |
| shipped deaths median | 321 | 259 | 254 | 254 |
| naive baseline (38.00/day) | 342 | 266 | 266 | 266 |
| persistence at the 28-day rate (37.18/day) | 335 | 260 | 260 | 260 |

The shipped case medians sit **at or just below** every persistence benchmark: 3.8% below the
naive baseline at `+1` (the holiday block), 0.5% *above* it at `+2` (the holiday transfer in the
other direction — the holiday-free `+2` median of 427 is 1.8% below), and 2.3% and 2.5% below at
`+3` and `+4` (the gentle decline). That is the intended position: this round's substance is a
small, broad downward drift, not a turn, and the medians should and do sit close to persistence. On **plateau** origins (backtest PART C2 against PART D) the shipped
model and the naive baseline are essentially tied — overall MAE **0.0775 naive against 0.0795
shipped** over the same 76 horizons, with the baseline marginally ahead on cases at `+1`/`+2`/`+3`
(0.081 / 0.074 / 0.076 against 0.083 / 0.075 / 0.077) and the shipped model ahead on cases at
`+4` (0.044 against 0.048) and on deaths at `+1`/`+2` (0.078 / 0.080 against 0.080 / 0.093). Over
all 22 scored origins the baseline is clearly better at `+2..+4` (cases MAE 0.133 / 0.126 / 0.148
naive against 0.136 / 0.152 / 0.170 shipped) — that gap is earned in the summer decay phase,
where damped growth extrapolation hurt, and it is why the growth rate is shrunk at 0.65 rather
than taken at face value (§5.2). The shipped model carries calibrated intervals that the baseline
does not have.

---

## 10. Self-check

`numbers_validate_2026-12-29.py` re-derives the frame from the raw series **without importing the
model** and runs **540 checks, 0 failures**:

- anchor 2026-12-25, cases 14 001, deaths 7 066; 2026-12-26 and 2026-12-27 carry neither confirmed
  metric; 2026-12-19, blank at the previous sync, is now filled at 13 637;
- horizons 2027-01-03 / 2027-01-10 / 2027-01-17 / 2027-01-24 with `days_from_anchor` 9/16/23/30;
- `+1` window is 9 days, `+2..+4` exactly 7;
- header string matches byte for byte; 16 rows; all 16 metric × type × horizon combinations
  present exactly once; `country` = DRC on every row;
- every value a non-negative integer and every ladder ascending
  (`lo90 ≤ lo80 ≤ … ≤ median ≤ … ≤ hi90`);
- `cumulative ≥ anchor` at every quantile, non-decreasing across horizons at every quantile, and
  `+1 cumulative = anchor + +1 new` at **all 19 quantiles for both metrics**;
- a tripwire that every `new` median lies within 0.4×–2.0× of what the 28-day trailing rate
  implies.

Every current-outbreak figure in this file traces to
`data/processed/DRC_numerical_data_daily.csv`; every web input is cited with URL and date in
§1.2; every CSV value is produced by `numbers_forecast_2026-12-29.py` from
`numbers_model_2026-12-29.py` and none is typed in by hand.
