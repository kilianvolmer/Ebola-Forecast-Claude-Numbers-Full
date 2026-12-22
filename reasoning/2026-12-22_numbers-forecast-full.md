# DRC — reported confirmed case & death numbers forecast
## Round 2026-12-22 (2026 Bundibugyo virus disease outbreak)

**Scope.** This file forecasts **reported confirmed counts only** — what the DRC national INSP
sitrep series prints on each horizon date. It is not a forecast of infections, of
under-ascertainment, of curve-shape change, or of spillover. Nothing operational, biological,
clinical or laboratory-related is used, stored or recorded anywhere in this round.

| | |
|---|---|
| `forecast_date` | **2026-12-22** |
| Information cutoff | **2026-12-22 00:58 UTC** (pipeline issue time) |
| `anchor_date` | **2026-12-18** (a **Friday**) |
| anchor, confirmed cases | **13 566** |
| anchor, confirmed deaths | **6 800** |
| horizons `+1..+4` | 2026-12-27, 2027-01-03, 2027-01-10, 2027-01-17 |
| `days_from_anchor` | **9, 16, 23, 30** |
| window lengths | **9 d at `+1`** (bridging), **7 d at `+2..+4`** |
| CSV | `forecasts/numbers/2026-12-22_full.csv` (16 rows) |

**Headline.** The six-week plateau broke downward in the last seven days: the trailing 7-day case
rate is **58.29/day** against **64.57/day** over the 14 days before it (ratio 0.903, the 12.8th
percentile of 196 comparable pairs), and for the first time in this task's record **all six**
quasi-Poisson window fits are negative. The level estimate falls **65.19 → 60.56 cases/day**
(456.3 → **423.9/week**, −7.1%) and the shrunk growth rate moves −0.00101 → **−0.00304/day**
(weekly ×0.9789). The weekly grids, however, are still statistically flat (no slope on either
grid at any window from 4 to 16 weeks reaches |t| = 2) and week-on-week moves in this series
mean-revert hard (lag-1 autocorrelation −0.374 over 19 changes, −0.596 over the last 12), so the
decline is taken at a shrunk 35% and not extrapolated. Published medians: **518 / 413 / 419 /
400** cases (the first over **nine** days; weekly equivalents 403 / 413 / 419 / 400) and **300 /
238 / 240 / 232** deaths (weekly equivalents 233 / 238 / 240 / 232). Cumulative `+4` medians
**15 337** cases and **7 824** deaths.

**The three things that changed, and why.**

1. **The level stepped down and the growth fit went negative everywhere** (§4, §5.1–5.2). This
   is the round's substance. Two independent routes agree on where the next nine days sit to
   within 1.1%: the shipped model's central `+1` rate is **59.71 cases/day**, and a
   dip-conditional regression fitted on 97 plateau origins — which has nothing to do with the
   model — predicts **59.06 cases/day** (§5.4).
2. **One interval width is cut, and only one** (§7). Over the 34 fully observed horizons from
   origins on or after 2026-10-01 the published 50% interval covered the outcome **34 times out
   of 34 for cases**. `GROWTH_SD` goes **0.0146 → 0.0080**; it is the term that dominates `+3`
   and `+4` and it was 8–16× the sampling error of the weekly slope it represents. Every term
   that carries *this* round's specific risk is held or raised.
3. **The holiday block moved into the bridging window** (§6). Christmas is now inside `+1`
   (2026-12-19 … 2026-12-27) and New Year inside `+2`; `+3` and `+4` are ordinary. The 2026-12-19
   row already prints recovered and isolation but **no confirmed counts** — the first such row
   since 2026-11-02 — so `MISS_PROB_HOLIDAY` goes 0.09 → 0.11 and `HOLIDAY_DEFER_MEAN` 0.020 →
   0.025. **This transfer, not epidemiology, is the entire reason the `+3` median (419) exceeds
   the `+2` median (413)**; the holiday-free counterfactual is monotone (536 / 410 / 405 / 400).

---

## 1. Sources

### 1.1 In-repo — the only source of current-outbreak figures

| File | Use |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | **The reference series.** 208 DRC rows carrying confirmed counts, dated 2026-05-14 → 2026-12-18; the 2026-12-19 row exists but carries only `national_cumulative_recovered_cases` (3 849) and `national_suspected_cases_in_isolation` (909). Columns used: `national_cumulative_confirmed_cases`, `national_cumulative_confirmed_deaths`; `national_suspected_cases_in_isolation` for the standing leading-indicator check (§8.3). |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance: the series is assembled from the INRB-UMIE/BDBV2026-Data repository (`insp_sitrep/processed/…__daily.csv`). It records `latest_date` 2026-12-18, `latest_value` **13 566** (cases) and **6 800** (deaths), which match the series exactly. |
| `forecasts/numbers/*_full.csv` (21 prior rounds, newest 2026-12-15) | Scored in §3. There is **no `prior_forecasts/` mount** this round — `ls prior_forecasts` returns "No such file or directory" — so the in-repo CSVs are the scoring material. |
| `reasoning/2026-12-15_numbers-forecast-full.md` | The prior round, used as a prior and not as a template. Its architecture is carried forward unchanged; the PARAMS block moves (§5, §7). |
| `data/processed/uganda/` | Checked and **not used**: Uganda's outbreak was declared over on 2026-08-27 and this file forecasts DRC only. |

**Anchor derivation.** The latest date on or before the cutoff on which the series reports either
cumulative confirmed metric is **2026-12-18** (cases 13 566, deaths 6 800); both metrics are
present on that row. `numbers_validate_2026-12-22.py` re-derives this from the raw CSV **without
importing the model** and confirms it, together with the horizon dates, the 9/7/7/7 window
lengths and the fact that 2026-12-19 carries neither confirmed metric.

**2026-12-18 is a Friday**, so the `+1` window `(2026-12-18, 2026-12-27]` is **nine days** —
longer than last round's eight and the longest bridging window since 2026-11-24 — and `+2..+4`
are exactly seven.

**Gaps.** 11 of the 219 days from 2026-05-14 to the anchor carry no confirmed-count row (5.0%).
Only one falls in the last 60 days before the anchor (**2026-11-02**, still blank seven weeks
on), and 2026-12-19 is now a twelfth. Three of those twelve — 2026-10-07, 2026-10-08 and
2026-12-19 — carry the *other* columns but not these two, and **none of the three was ever
backfilled**. Every rate in this round divides by the **true span in days**, never by the number
of rows. There are **zero** deaths-only and **zero** cases-only blanks in the whole record: when
the confirmed columns are blank, both are blank.

**Revisions.** `numbers_evidence_2026-12-22.py` PART R diffs the series against its own git blob
from the 2026-12-15 commit (`7c51c46`, 2026-12-15 01:07Z): the file gained **six** new
confirmed-count rows (2026-12-13 … 2026-12-18) plus the partial 2026-12-19 row, and carried
**zero** retrospective revisions to any earlier value. Confirmed counts in this series are not
revised once printed, so there is no right-truncation correction to make.

### 1.2 Web — corroboration and population-level context; never a count this forecast depends on

| Source | Published / retrieved | What it contributed |
|---|---|---|
| [ECDC — Updates for Ebola disease outbreak caused by Bundibugyo virus, Multi-country, 2026 (event 2026-EIP-00026), update of 2026-12-17](https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-17) | published 2026-12-17, DRC data cut-off 2026-12-16 with case data to 2026-12-15; retrieved 2026-12-22 | **Near-exact independent confirmation of the in-repo series.** Its national totals are **13 392 / 6 710** "as of 16 December 2026, with data up until 15 December", which reproduce the in-repo 2026-12-15 row **exactly**. Qualitative, population level: **8 provinces**; **69 of 178 health zones** — *unchanged for a fourth consecutive update*; **contact follow-up 74.4%**, down sharply from 81.6% (2026-12-10), 81.2% and 85.1%; DRC's figures are "under continuous review and harmonisation"; ECDC notes gaps in epidemiological information and limited contact follow-up and judges the true outbreak "likely larger than reported". The page makes **no trend statement**. |
| [ECDC update of 2026-12-10](https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-10) | published 2026-12-10, data to 2026-12-08; carried forward from last round | Its totals 12 956 / 6 445 match the in-repo 2026-12-08 row exactly. |
| [CDC Center for Forecasting and Outbreak Analytics — "Scenario assessment: 2026 Ebola disease outbreak caused by Bundibugyo virus in the Democratic Republic of Congo"](https://www.cdc.gov/cfa-qualitative-assessments/php/data-research/eboladrc2026-scenarioassessment.html) | published 2026-11-02, indicator levels as of 2026-10-30; re-checked 2026-12-22, **still the newest edition** | **The existing published scenario analysis whose window overlaps this forecast's.** Scenarios run **through January 2027**. CDC assesses **Scenario C** (very large, sustained outbreak, new cases still increasing) as most likely, with several indicators at **Scenario B** (prolonged, not exponential) and **no** indicator at Scenario A (rapid control); moderate confidence. It also flags that "a recent stabilization in reported cases may not reflect a true decline". **No parameter is taken from it**; it is the basis for the §8.1 judgment that no turning point is imposed inside the window. |
| [medRxiv 10.64898/2026.07.28.26359159 — "How Predictable Was the 2026 Bundibugyo Virus Disease Outbreak? A Rolling-Origin Evaluation of Short-Term Forecast Models"](https://www.medrxiv.org/content/10.64898/2026.07.28.26359159v1.full) | posted 2026-07-30; **carried forward from prior rounds, not re-fetched** | **Methodology only.** The naive "mean of the last seven daily increments" baseline had the best or near-best point accuracy at every horizon; **21 days is the longest routine operational horizon recommended**, which is why §10 flags `+4` (30 days) as the weakest row. That baseline is scored head to head against the shipped procedure in §9.2. |
| [WHO Disease Outbreak News 2026-DON622](https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON622) | published 2026-10-23; **still the most recent DON retrievable at the cutoff** | Carried for context, not for a count. Its 9 704 / 4 687 as of 2026-10-20 matches the in-repo row exactly. Population level: "sustained, high-level transmission continues". |

Searches for a WHO Disease Outbreak News item dated December 2026, for a December update to the
CDC scenario assessment, and for a UKHSA *Outbreaks under monitoring* edition later than week 39
returned nothing newer than the above; that absence is recorded here rather than left silent.
Nothing operational, biological or clinical was read, retained or used from any of these sources;
where a page mixed response detail with epidemiological summary, only the population-level
summary was taken.

**Disagreements with the series.** One, and it is one unit. ECDC's 2026-12-17 page states that
"an additional **435** confirmed cases and **264** deaths" were reported since its 2026-12-10
update; the in-repo differences over the same stated data cut-offs are **13 392 − 12 956 = 436**
and **6 710 − 6 445 = 265**. The cumulative totals on both ends match exactly, so this is a
one-unit rounding or cut-off artefact in ECDC's increment, not a disagreement about the level.
Nothing in this forecast depends on it. ECDC's and CDC's statements that the outbreak is larger
than reported are **under-ascertainment** statements, not disagreements with the reported series,
and this forecast is of the reported series.

**One web input does carry weight, as context rather than as a number.** ECDC's contact
follow-up indicator fell **81.6% → 74.4%** in a single week. Lower contact follow-up plausibly
lowers *reported* confirmed counts without any change in transmission. Because this forecast's
target is the reported series, that is a reason to take part of the observed dip at face value —
and equally a reason not to extrapolate it, because a holiday-period dip in follow-up is the kind
of thing that rebounds in January. It is one of the arguments for keeping the growth shrinkage at
0.65 rather than lowering it (§5.2, argument iv).

### 1.3 Code — all under `reasoning/code/`, all executed

| Script | Role |
|---|---|
| `numbers_evidence_2026-12-22.py` | Evidence A–R: trailing-window rates; the Friday **and** Sunday weekly grids with log-slope t-statistics; quasi-Poisson growth fits; weekday relatives against their own sampling error; the ratio by window and by weekly grid with slopes, t and fitted levels; rho mean reversion; NegBin dispersion k; the reporting-gap census; the anchor-day outlier test; the dip and its percentile; the dip-conditional forward rate; the leave-one-day-out jackknife; step tests; week-on-week mean reversion; the differenced isolation leading-indicator test; the scoring of all 21 prior rounds; the death-lag scan; the git revision audit. → `numbers_evidence_2026-12-22.json` |
| `numbers_model_2026-12-22.py` | **The model.** The named `PARAMS` block, `estimate()` and the Monte Carlo `simulate()`. The engine (`load_series`, `frame`, `_window_rate`, `_qp_growth`, `_weekday_rel`, `_rho_weekly`, `_rho_slope`, `_rho_fitted_level`, `estimate`, `simulate`, `quantiles`) is carried forward **byte-identical** from `numbers_model_2026-12-15.py`; only PARAMS moves. Imported unchanged by the generator and the backtest. |
| `numbers_backtest_2026-12-22.py` | Rolling-origin backtest at **22** pseudo-forecast dates (2026-07-21 → 2026-12-15, weekly Tuesdays), each replayed at this round's real **four-day** reporting lag so that every replayed round has the live structure — Friday anchor, 9/16/23/30-day horizons. PART A shipped, PART B the `GROWTH_SD` grid, PART C the naive baseline, PART D the plateau subset. → `numbers_backtest_2026-12-22.json` |
| `numbers_forecast_2026-12-22.py` | **The generator.** Writes the shipped CSV, prints the deterministic central path and the holiday-free counterfactual, and writes `numbers_params_2026-12-22.json`. |
| `numbers_validate_2026-12-22.py` | Independent self-check: re-derives the anchor, horizons and window lengths from the series **without importing the model** and tests every specification condition on the CSV. **538 checks, 0 failures.** |

---

## 2. Frame

`forecast_date` = 2026-12-22. The first four Sundays strictly after it are 2026-12-27,
2027-01-03, 2027-01-10 and 2027-01-17. The anchor is 2026-12-18, so

| horizon | date | `days_from_anchor` | window | length |
|---|---|---|---|---|
| `+1` | 2026-12-27 | 9 | 2026-12-19 … 2026-12-27 | **9 days** (bridging) |
| `+2` | 2027-01-03 | 16 | 2026-12-28 … 2027-01-03 | 7 days |
| `+3` | 2027-01-10 | 23 | 2027-01-04 … 2027-01-10 | 7 days |
| `+4` | 2027-01-17 | 30 | 2027-01-11 … 2027-01-17 | 7 days |

`new` at `+1` is the reported increase from 2026-12-18 (exclusive) to 2026-12-27 (inclusive) —
nine days, so **its median is not comparable week-for-week with `+2..+4`**: 518 over nine days is
403 per seven. `cumulative` is the reported cumulative count on the horizon date. Because
2026-12-19 carries no confirmed row and historically such rows are never backfilled, whatever was
confirmed on 2026-12-19 appears in the first later row that prints — inside the `+1` window
either way, so the nine-day increment is unaffected.

---

## 3. The previous round, scored

There is no `prior_forecasts/` mount, so the prior round is read from
`forecasts/numbers/2026-12-15_full.csv` (anchor 2026-12-12, cases 13 210, deaths 6 598). Its `+1`
horizon was **2026-12-20**, an eight-day window; the series now runs to 2026-12-18, i.e. **six of
those eight days (75%) are observed**. Over 2026-12-13 … 2026-12-18 the series added
**13 566 − 13 210 = 356 cases** and **6 800 − 6 598 = 202 deaths**. Pro-rating by 8/6:

| | pro-rated observed | published median | ratio | percentile of its own ladder | inside 50% band? |
|---|---|---|---|---|---|
| cases `+1` | 356 × 8/6 = **474.7** | 514 | 0.923 | **29.8th** | yes (lo50 = 465) |
| deaths `+1` | 202 × 8/6 = **269.3** | 297 | 0.907 | **28.1st** | yes (lo50 = 265) |

**What that says.** Both calls were **8–9% high**, both landed just inside the lower edge of their
50% band, and both erred in the *same* direction — which is the signature of a level error, not
of noise. Last round's own `LEVEL_LOGSD` note recorded that its anchor day (2026-12-12, +52 cases
against a 70.0/day base) was a **downside** outlier and that "the level estimate is more likely
too low than too high". **It was the opposite**: the anchor day was low because the level itself
was stepping down, and the five-window blend had not yet caught up. The lesson carried into this
round is not to re-weight the anchor-day rule — it stays symmetric, for the reason given in §7.1
— but to **believe a short-window step down earlier**, which is exactly what holding
`GROWTH_PERSISTENCE_WEIGHT` at 0.65 against a far more negative `r_fit` now does: last round the
growth term took 2.1% off the weekly rate across four weeks, this round it takes 2.1% off **per
week**.

The prior round's ratio call is scored separately and **held up**: over the six observed days
realised rho was 202/356 = **0.5674** against its shipped 0.57571 (1.5% high), while the pure
mean-reversion reading it was tested against predicted 0.5451 (4.0% low). The blended estimator
beat mean reversion, so it is carried forward unchanged (§5.3).

**Full-record calibration** (`numbers_evidence_2026-12-22.json` PART P; 34 fully observed
horizons from origins on or after 2026-10-01):

| | `+1` | `+2` | `+3` | `+4` |
|---|---|---|---|---|
| cases: bias (mean log ratio) | +0.028 | +0.013 | +0.013 | −0.010 |
| cases: realised log-error sd | 0.058 | 0.090 | 0.104 | 0.091 |
| cases: 50% coverage | **1.00** | **1.00** | **1.00** | **1.00** |
| deaths: bias | +0.051 | +0.068 | +0.094 | +0.077 |
| deaths: realised log-error sd | 0.115 | 0.135 | 0.158 | 0.142 |
| deaths: 50% coverage | 0.70 | 0.78 | 0.75 | 0.86 |

Two facts drive §7: the **case** medians are essentially unbiased on the plateau and their
intervals are grossly too wide; the **deaths** medians run 5–9% **low** and their intervals are
only mildly too wide. That asymmetry is why the one width cut is applied to the term that
dominates the case side at long horizons, and why nothing on the deaths side is narrowed.

---

## 4. What the series says at this anchor

### 4.1 Trailing rates (evidence A)

| W (days) | 5 | 7 | 10 | 14 | 21 | 28 | 42 | 56 | 84 |
|---|---|---|---|---|---|---|---|---|---|
| cases/day | 57.60 | **58.29** | 61.00 | 64.14 | 62.48 | 64.43 | 64.00 | 65.89 | 66.39 |
| deaths/day | 33.00 | **32.14** | 35.50 | 36.50 | 36.90 | 36.61 | 35.67 | 35.66 | 35.10 |
| rho | 0.573 | 0.552 | 0.582 | 0.569 | 0.591 | 0.568 | 0.557 | 0.541 | 0.529 |

The five level windows (7/10/14/21/28) span **58.29 → 64.43**, a top-to-bottom spread of **10.5%**
— nearly three times last round's 3.8% and the widest since early October. The short windows are
low; the long windows are where they have been all autumn.

### 4.2 Weekly counts (evidence B)

Anchor (Friday) grid, newest first:
`408 · 490 · 414 · 492 · 446 · 438 · 464 · 538 · 461 · 501 · 472 · 453`
Sunday grid to 2026-12-13: `438 · 474 · 480 · 454 · 442 · 458 · 472 · 508`.

Last week's **408** is the lowest of the twelve. But the week before it, **490**, was the highest
of the last four — and the four-week mean is 451, within 3% of the twelve-week mean of 465.
**No weekly log-slope on either grid reaches |t| = 2 at any window from 4 to 16 weeks**: Friday
grid −0.0393 (4 wk, t −0.80), −0.0070 (6, −0.33), −0.0207 (8, −1.56), −0.0154 (10, −1.78),
−0.0086 (12, −1.33), −0.0025 (14, −0.38), −0.0115 (16, −1.90); Sunday grid −0.0120 (4, −0.56),
+0.0012 (6, +0.12), −0.0101 (8, −1.46), −0.0067 (10, −1.44), +0.0024 (12, +0.39).

### 4.3 Step tests (evidence L)

| comparison | recent | prior | ratio |
|---|---|---|---|
| cases, last 7 d vs prior 14 d | 58.29/day | 64.57/day | **0.903** |
| cases, last 12 d vs prior 14 d | 60.50 | 68.14 | 0.888 |
| cases, last 14 d vs prior 14 d | 64.14 | 64.71 | **0.991** |
| deaths, last 7 d vs prior 14 d | 32.14 | 39.29 | **0.818** |
| deaths, last 14 d vs prior 14 d | 36.50 | 36.71 | **0.994** |

**The entire signal lives in the last seven days.** On a 14-day footing the series is flat to
within 1%.

### 4.4 The anchor day is an upside outlier (evidence I)

2026-12-18 printed **+73 cases** against a 55.43/day trailing seven-day base — relative **1.317**,
the **86th percentile of all days** and the **85th of the record's 20 Fridays** (mean 1.090, sd
0.474, z = **+0.479**). That is the mirror image of last round, whose anchor day was a downside
outlier. It matters twice: it widens `LEVEL_LOGSD` slightly under the standing symmetric rule
(§7.1), and it is the single day propping the growth fits *up* (§5.2, argument i).

### 4.5 The dip, measured (evidence J)

| | last 2 d | last 3 d | last 5 d | last 7 d |
|---|---|---|---|---|
| cases, ratio to own prior-7-day base | 1.038 (59th pct) | 0.931 (33rd) | 0.921 (27th) | **0.833 (12.8th)** |
| deaths | 0.839 (24th) | 0.793 (13th) | 0.920 (26th) | **0.787 (9.2nd)** |

The dip is real at the seven-day scale and shallow at the two- and three-day scale — i.e. it is a
*week*, not a couple of soft prints.

### 4.6 Weekday profile, dispersion, death lag (evidence D, G, Q)

No weekday signal survives its own sampling error in either metric for a ninth round (case
relative spread 0.053 against a per-cell sampling se of 0.079; deaths 0.073 against 0.080), so the
relatives are shrunk to a quarter and `+2..+4`, being whole weeks, are exactly profile-free. The
nine-day `+1` window holds one of every weekday plus a second Saturday and a second Sunday, whose
shrunk case relatives (0.9912, 1.0112) net to **9.0024 day-equivalents** — a 0.03% effect.

Day-level NegBin dispersion: cases k = 29.4 / 42.2 / 51.0 / 28.1 / 30.7 / 31.4 at 14/21/28/35/56/84
days; deaths 25.1 / 30.8 / 37.3 / 38.1 / 47.9 / 45.8. The standing rule (mean of the 21–56-day
readings) gives **38.0** and **38.5** → `K_DAY_CASES` 34 → **38**, `K_DAY_DEATHS` 37 → **38**.

The death-lag scan has, for the first time, moved its minimum off zero: CV of the weekly
deaths-to-lagged-weekly-cases ratio reads 0.0998 / 0.1408 / 0.1007 / 0.0943 / 0.0763 / 0.1253 /
0.1086 at L = 0 / 1 / 2 / 3 / 5 / 7 / 14. **`DEATH_LAG_DAYS` is nevertheless held at 0** and the
reading is recorded rather than buried: with 12 weekly points the sampling se of a CV is about
0.021, the 0.0998 → 0.0763 gap is ~1.1 se, the two lags flanking the pattern (L = 1 and L = 7) are
the two *worst* readings, and with `+2..+4` whole weeks in a near-flat series a five-day shift
moves the deaths medians by well under 1%.

---

## 5. The central path, with the arithmetic

### 5.1 Case level `L0`

Equal weights on the five trailing windows, each **recentred** to the anchor by ×exp(`r0`·W/2)
(a W-day trailing rate estimates the level at the window midpoint, W/2 days back):

| W | raw cases/day | ×exp(r0·W/2) | recentred | weight |
|---|---|---|---|---|
| 7 | 58.2857 | 0.98941 | 57.6682 | 0.20 |
| 10 | 61.0000 | 0.98490 | 60.0788 | 0.20 |
| 14 | 64.1429 | 0.97892 | 62.7909 | 0.20 |
| 21 | 62.4762 | 0.96855 | 60.5114 | 0.20 |
| 28 | 64.4286 | 0.95828 | 61.7412 | 0.20 |

**`L0` = (57.6682 + 60.0788 + 62.7909 + 60.5114 + 61.7412)/5 = 60.5581 cases/day = 423.91/week.**

That sits 3.9% above last week's realised 408, 6.0% below the four-week mean of 451, and 6.1%
below the 14-day rate of 64.14. The weights are **held** on the equal five-window blend for an
eighth round: re-weighting toward the long windows to "defend" the level, or toward the short ones
to chase the dip, would both be unbacked judgments, and the equal blend is the configuration with
a scored track record.

### 5.2 Case growth `r0`

The six interval-censored quasi-Poisson fits at this anchor, per day (weekly factor in brackets):

| W | 10 | 14 | 21 | 28 | 42 | 56 |
|---|---|---|---|---|---|---|
| r | −0.022872 (×0.852) | −0.026444 (×0.831) | −0.002806 (×0.981) | −0.005176 (×0.964) | −0.000907 (×0.994) | −0.003000 (×0.979) |

Weighted with `GROWTH_WEIGHTS` {10: .10, 14: .15, 21: .20, 28: .25, 42: .15, 56: .15}:

```
r_fit = .10(-0.022872) + .15(-0.026444) + .20(-0.002806)
      + .25(-0.005176) + .15(-0.000907) + .15(-0.003000)
      = -0.0086950 /day        (weekly x0.9409)
r0    = (1 - 0.65) x r_fit = 0.35 x (-0.0086950) = -0.0030433 /day   (weekly x0.9789)
```

**All six fits are negative**, which has not happened before in this task's record. The shrinkage
is **held at 0.65** on five arguments, one of which has flipped sign since last round:

1. **The fit no longer rests on one day, and the anchor day is holding it *up*.** Leave-one-day-out
   (evidence K) makes every window fit *more* negative, not less: W14 −0.0264 → −0.0389, W21
   −0.0028 → −0.0060, W28 −0.0052 → −0.0069, W42 −0.0009 → −0.0015, W56 −0.0030 → −0.0034. The
   most influential day in the 28-day window is the **anchor day itself**, the +73 upside outlier
   of §4.4. Last round a single day *created* the trend; this round no single day can remove it.
   That is an argument for keeping some of the fit — and it is why the shrinkage is not raised.
2. **But the weekly grids are flat** (§4.2) and the 14-day step test is null (§4.3). An estimator
   that saw only weekly totals would report no trend at all.
3. **Weekly moves mean-revert, hard** (evidence M): lag-1 autocorrelation of week-on-week case log
   changes is −0.374 over 19 changes, −0.344 over 16, −0.596 over the last 12. The seven days
   *before* the dip were the highest week in a month, so part of the "drop" is that high week
   coming back.
4. **No published source calls a national decline.** ECDC's 2026-12-17 update makes no trend
   statement; CDC's 2026-11-02 assessment still has Scenario C most likely and no indicator at
   Scenario A. ECDC's contact-follow-up collapse (81.6% → 74.4%) cuts both ways, as set out at the
   end of §1.2.
5. **An independent estimator lands within 1.1% of the shipped central path** — §5.4.

`DAMP` is held at 0.85/week, applied symmetrically so a drawn rebound decays exactly as a drawn
decline does; over the 30 days to `+4` the undamped 4.3 weeks of drift becomes 3.1.

### 5.3 The ratio rho

Weekly deaths/cases on the anchor (Friday) grid, newest first:
`0.5515 · 0.5837 · 0.6377 · 0.5081 · 0.5448 · 0.5251 · 0.5259 · 0.4740 · 0.5792 · 0.4411 · 0.4979 · 0.5033 · 0.4693 · 0.4770 · 0.5127 · 0.4714 · 0.5257 · 0.5431 · 0.5615 · 0.5514` (20 complete ratios).

**Drift.** log(weekly rho) on week index: +0.0157 (4 wk, t +0.31), +0.0194 (6, +1.00), +0.0249
(8, +2.28), +0.0211 (10, +2.14), +0.0167 (12, +2.42), +0.0163 (14, +3.24), +0.0134 (16, +3.31),
+0.0082 (18, +2.20). All positive, the long windows again at |t| > 2. Weighted with
`RHO_SLOPE_WEIGHTS`: `beta_fit` = **+0.019474/week**, below the ±0.030 cap, shrunk at the same
0.65 the case growth gets → **`beta` = 0.35 × 0.019474 = +0.0068159/week**.

**Level A, recentred trailing windows** (×exp(beta·W/14)):

| W | raw | recentred | weight |
|---|---|---|---|
| 7 | 0.55147 | 0.55335 | 0.15 |
| 14 | 0.56904 | 0.57293 | 0.20 |
| 28 | 0.56818 | 0.57598 | 0.35 |
| 56 | 0.54119 | 0.55615 | 0.30 |

→ `rho_win` = **0.56603**.

**Level B, the regression-fitted value at the anchor week** over N = 8/10/12/14/16 weeks:
0.59133 / 0.58764 / 0.57950 / 0.57851 / 0.57115, equal weights → `rho_fit` = **0.58163**. The
guard `RHO_FIT_MIN_WEEKS = 18` is satisfied (20 ratios available).

```
rho0 = 0.60 x 0.56603 + 0.40 x 0.58163 = 0.57227
```

which is also, to three decimals, the mean of the last four weekly ratios (0.5703). It sits above
the 7-day window (0.5515) and the 28-day (0.5682) and below the fitted level.

**One honest caveat on the estimator's rationale.** `RHO_FIT_BLEND` was introduced last round
because weekly rho *oscillated* (lag-1 autocorrelation −0.60 on the Saturday grid). On this
round's Friday grid that autocorrelation is **+0.196** — the oscillation argument does not hold
at this anchor. The blend is nevertheless kept, because its two components now differ by only
2.8% (0.566 against 0.582) so the knob moves `rho0` by 0.6%, and because changing an estimator in
the round after it was scored and passed, on a statistic that flips with the grid offset, would
be noise-chasing. This is a held parameter whose *justification* is weaker than last round's, and
it is recorded as such.

**Mean reversion still points down**: regressing log(rho over the next 9 days / trailing 7-day
rho) on log(trailing 7-day rho) over 97 plateau origins gives slope −0.530 (corr −0.519), and
from today's rho7 = 0.5515 predicts **0.5366** — 6.6% below the shipped `rho0`. That gap is the
round's main deaths-side downside risk (§8.2). It is not acted on because the same comparison was
run last round and the blended estimator won.

### 5.4 The independent check that decided the round

A dip-conditional regression, fitted on **97 plateau origins** (2026-09-01 onward) and using no
part of the model: regress log(forward-9-day rate / pre-dip 7-day base) on log(dip ratio).

| | slope | corr | effective n | fitted forward rate | model's own central `+1` rate |
|---|---|---|---|---|---|
| cases | **+0.766** | +0.689 | ~11 | **59.06/day** | **59.71/day** (−1.1%) |
| deaths | **+0.772** | +0.664 | ~11 | **33.51/day** | **34.31/day** (−2.3%) |

A slope near +0.77 says dips in this series mostly **persist** rather than rebound — which is
consistent with argument 3 of §5.2 only if one reads it correctly: weekly *changes* mean-revert
(the series does not keep accelerating downward), while the *level* reached after a dip largely
sticks. The shipped model and this regression disagree by 1.1% on cases. `DIP_REBOUND_ADJ` is
therefore left at **1.000**: a knob that would move the answer by one percent in the direction the
model already points, resting on a regression whose effective n is about eleven, is not worth
applying. For deaths the shipped value is 2.3% *higher* than the fitted one, which is the correct
side to err on given a plateau-era deaths bias of +0.05 … +0.09 in logs (§3).

### 5.5 The deterministic central path

With `L0` = 60.5581/day, `r0` = −0.0030433/day damped at 0.85/week, `rho0` = 0.57227 drifting at
+0.0068159/week damped at 0.70/week, and **no** shocks, missing rows or holiday block:

| horizon | window | days | cases/day | cases | rho (window mean) | deaths/day | deaths |
|---|---|---|---|---|---|---|---|
| `+1` | 2026-12-19 … 12-27 | 9 | 59.708 | **537.4** | 0.5750 | 34.311 | **308.8** |
| `+2` | 2026-12-28 … 01-03 | 7 | 58.532 | **409.7** | 0.5776 | 33.805 | **236.6** |
| `+3` | 2027-01-04 … 01-10 | 7 | 57.686 | **403.8** | 0.5793 | 33.416 | **233.9** |
| `+4` | 2027-01-11 … 01-17 | 7 | 56.976 | **398.8** | 0.5805 | 33.074 | **231.5** |

---

## 6. The holiday block, and why `+3` exceeds `+2`

A window is flagged if it contains 25 December or 1 January. This round **`+1` holds Christmas**
(it is the bridging window) and **`+2` holds New Year**; `+3` and `+4` are ordinary. Three
parameters act only on flagged windows:

- `WIN_SHOCK_SD_HOLIDAY` = 0.095 (against 0.075), **held**;
- `MISS_PROB_HOLIDAY` = **0.11** (from 0.09) — P(the horizon Sunday itself carries no sitrep).
  Raised because the tempo has visibly already slackened: **2026-12-19 prints recovered (3 849)
  and isolation (909) but no confirmed counts**, the first blank confirmed row since 2026-11-02.
  Still declared rather than measured — the series contains no December. Because the metric is
  cumulative, a sitrep missed *inside* a window is absorbed by the next row and changes nothing;
  only a missing row *on the horizon date* matters.
- `HOLIDAY_DEFER_MEAN` = **0.025** (from 0.020), `HOLIDAY_DEFER_SD` = **0.060** (from 0.055),
  clipped to [−0.08, +0.25]. This is a **transfer**: a flagged window hands a per-path fraction of
  its expected count to the *next* window, so it leaves the `+4` cumulative untouched on every
  path and only reshapes the middle. It exists because `WIN_SHOCK_SD` is independent across
  windows and so cannot express the one thing a holiday actually does — slow confirmation now,
  catch up next week.

**Its visible consequence, stated so no reader mistakes it for epidemiology** (generator output,
same seed, holiday block on vs off):

| | `+1` | `+2` | `+3` | `+4` |
|---|---|---|---|---|
| shipped case median | **518** | **413** | **419** | **400** |
| holiday-free counterfactual | 536 | 410 | 405 | 400 |
| difference | **−3.4%** | **+0.7%** | **+3.5%** | 0.0% |
| shipped deaths median | **300** | **238** | **240** | **232** |
| holiday-free counterfactual | 308 | 237 | 234 | 232 |
| difference | −2.6% | +0.4% | +2.6% | 0.0% |

The arithmetic: `+1` defers ≈2.5% of 537 ≈ 13 cases into `+2`; `+2` defers ≈2.5% of 410 ≈ 10 out
of itself; net `+2` ≈ +3 cases (+0.7%), net `+3` ≈ +10 from the transfer plus the pushed-forward
missed-Sunday mass ≈ +14 (+3.5%). **The holiday-free path is monotone decreasing (536 / 410 / 405
/ 400); the published medians rise from `+2` to `+3` purely because of the reporting calendar.**

---

## 7. Uncertainty: what moved, and what deliberately did not

### 7.1 `LEVEL_LOGSD` 0.062 → **0.061**

The standing symmetric anchor-day rule used since 2026-11-17: from a 2026-12-01 base of 0.060,
widen or narrow linearly in |z| at +3.38% per unit. Here z = **+0.479** (§4.4), so
`0.060 × (1 + 0.0338 × 0.479) = 0.0610`. **Direction is recorded**: this anchor day is *high*, so
the level estimate is more likely too high than too low. The rule stays symmetric because applying
it one-sidedly would turn it into a forecast of the next print rather than a statement about
estimation error — and §3 shows exactly how unreliable the directional reading is: last round's
low anchor day was taken as a sign the level might be *under*-estimated, and the level turned out
to be over-estimated.

### 7.2 `GROWTH_SD` 0.0146 → **0.0080** — the one width cut

This term enters the log level as `GROWTH_SD × cumdamp(t)`, and `cumdamp` reaches 21.6 days by
`+4`, so at 0.0146 it alone contributed ≈0.29 in logs at `+4` — more than every other term
combined, and 3.2× the realised `+4` error sd of 0.091. Two independent readings say it was far
too large:

- **Plateau calibration** (§3): 34 of 34 fully observed horizons inside the 50% case interval.
- **Its own sampling error**: the standard errors of the weekly log-slope regressions are
  0.0064 / 0.0086 / 0.0132 per week at N = 12 / 10 / 8 weeks, while 0.0146/day = **0.102/week** —
  the shipped term was 8–16× the sampling error of the quantity it represents.

0.0080/day = 0.056/week is still **4–9×** that sampling error. That margin is deliberate: it is
the allowance for *model* uncertainty — for the possibility that the dip is the start of a real
turn and the weekly regressions are the wrong model — and it leaves the `+4` growth contribution
at 0.158 in logs, 1.7× the realised sd. The cut is **not** taken all the way to the realised sd,
because the plateau sample is 7–10 highly autocorrelated origins, none of which contained a
holiday or a candidate turning point. `GROWTH_DF` stays at 4, so the drawn growth rate keeps heavy
tails.

The rolling-origin backtest (`numbers_backtest_2026-12-22.json`) prices the grid over all 22
origins, 156 scorable horizons:

| `GROWTH_SD` | overall 50% coverage | overall 90% coverage | overall MAE |
|---|---|---|---|
| 0.0146 (last round) | 0.56 | 0.92 | 0.1738 |
| 0.0110 | 0.51 | 0.88 | 0.1737 |
| **0.0080 (shipped)** | **0.48** | **0.87** | **0.1737** |
| 0.0060 | 0.46 | 0.85 | 0.1738 |

0.0080 is the setting at which overall coverage is nearest nominal across the whole record, and
MAE is flat across the grid (the parameter is a width knob, not a location knob). On the plateau
subset (PART D) the shipped settings give case 50% coverage 0.50 / 0.67 / 0.75 / 1.00 at
`+1..+4`, against 1.00 everywhere for the published rounds — i.e. the cut moves `+1..+3` to
roughly nominal and leaves `+4` (n = 7) still wide.

### 7.3 What is held, and why that is a decision

`REGIME_SHIFT_SD` (0.042), `RW_SD` (0.0123), `WIN_SHOCK_SD` (0.075), `RHO_LEVEL_LOGSD` (0.030),
`RHO_SLOPE_SD` (0.030), `RHO_EPS_SD` (0.020), `WIN_SHOCK_SD_HOLIDAY` (0.095) are all **held**, and
`MISS_PROB_HOLIDAY`, `HOLIDAY_DEFER_MEAN` and `HOLIDAY_DEFER_SD` are **raised**. The narrowing is
therefore targeted at the horizon-growing term and not applied globally. Three reasons:

- `REGIME_SHIFT_SD` is flat in the horizon, so it is not what made `+3`/`+4` too wide, and it is
  the only term that prices a step in the reporting system itself.
- The **deaths** side is the metric whose coverage was closest to nominal (0.70–0.86) *and* whose
  medians run 5–9% low; narrowing it would convert a width problem into a miss problem.
- `+1` is a nine-day window containing Christmas, with no December precedent anywhere in the
  series. `HOLIDAY_DEFER_SD` alone is worth about ±6% of that window at one sigma.

Resulting implied log-sds (from the published 50% bands, half-width ÷ 0.6745):

| | `+1` | `+2` | `+3` | `+4` |
|---|---|---|---|---|
| cases, shipped | 0.169 | 0.213 | 0.203 | **0.212** |
| cases, last round's equivalent | 0.151 | 0.224 | 0.269 | **0.291** |
| cases, realised on the plateau | 0.058 | 0.090 | 0.104 | 0.091 |
| deaths, shipped | 0.183 | 0.223 | 0.221 | 0.235 |
| deaths, realised on the plateau | 0.115 | 0.135 | 0.158 | 0.142 |

**How the width changes across horizons, and why.** `+1` is *wider* than last round's `+1`
(0.169 vs 0.151) despite the cut, because it is nine days long and holds Christmas. From `+1` to
`+2` the width jumps (0.169 → 0.213): `+2` loses `+1`'s nine-day averaging, gains a second
holiday, and picks up two more weeks of growth and random-walk uncertainty. `+3` is marginally
*narrower* than `+2` (0.203) because it is the only mid-window with no holiday flag of its own.
`+4` widens again (0.212) on pure horizon distance. The deaths rows are uniformly 0.02–0.03 wider
than the matching case rows, which is the `rho` level, slope and per-window noise that cases do
not carry.

---

## 8. Dependence between horizons, and what the quantiles do and do not mean

The four increments come from **one joint predictive distribution**, 400 000 Monte Carlo paths,
seed 20261222. Each path draws **once**: a level multiplier, a growth rate, a regime-shift factor,
a `rho` level, a `rho` slope and (for flagged windows) a deferral fraction; then **one continuous
random walk** across all 30 days; then **one reporting shock per window, shared between cases and
deaths** because they come out of the same sitrep. `new` and `cumulative` are accumulated **on
each path**, so `cumulative = anchor + cumsum(new)` holds path-by-path and the published
cumulative quantiles are the marginals of that joint object, not sums of the `new` quantiles.

Realised dependence in the shipped simulation (correlation of log `new`):

| cases | `+1` | `+2` | `+3` | `+4` | | deaths | `+1` | `+2` | `+3` | `+4` |
|---|---|---|---|---|---|---|---|---|---|---|
| `+1` | 1.00 | 0.06 | 0.26 | 0.28 | | `+1` | 1.00 | 0.15 | 0.27 | 0.28 |
| `+2` | | 1.00 | 0.23 | 0.39 | | `+2` | | 1.00 | 0.32 | 0.41 |
| `+3` | | | 1.00 | 0.50 | | `+3` | | | 1.00 | 0.53 |

Correlation between cases and deaths at the same horizon is **0.83–0.86**. The near-zero `+1`/`+2`
correlation is not an accident and is not a claim about epidemiology: the holiday **transfer**
anti-correlates adjacent windows (what `+1` loses, `+2` gains) and largely cancels the positive
shared-level correlation. By `+3`/`+4`, where no transfer operates, the correlation rises to 0.50.

**Only at `+1` does each cumulative quantile equal anchor + the matching `new` quantile** — the
validator checks this at all 19 quantiles for both metrics. Elsewhere quantiles do not add: the
four published case medians sum to 1 750, while the joint median of the four-week total is
**1 770**.

A few joint statements the object supports, which no row of the CSV states on its own: the
four-week total of new confirmed cases has a 90% interval of **1 405 – 2 268** (median 1 770) and
of new confirmed deaths **792 – 1 341** (median 1 024); P(cumulative confirmed cases ≥ 15 000 on
2027-01-17) = **0.935**; and P(the `+4` week runs below the `+1` week on a per-seven-day basis) =
**0.51** — i.e. the model is genuinely undecided about whether the decline continues.

### 8.1 Interventions and turning points

No turning point is imposed. The evidence for one is a single soft week against twelve flat ones,
with no weekly slope reaching |t| = 2 and a null 14-day step test. The evidence against reading
the dip as *control* is that the affected footprint is **unchanged at 69 of 178 health zones for a
fourth consecutive ECDC update**, that contact follow-up **fell** to 74.4%, and that the newest
published scenario analysis (CDC, 2026-11-02, window through January 2027) still has no indicator
at its "rapid control" scenario. No pharmaceutical intervention effect is modelled: no source
retrievable at the cutoff reports one operating at national scale inside this window, and the
reported-count target would in any case respond to case-finding capacity before it responded to
anything else. What *is* modelled is the mechanical effect of the reporting calendar (§6), which
is a surveillance effect and is labelled as one.

### 8.2 Named residual risks, in order of size

1. **The dip is the start of a real turn and the shrinkage is too conservative.** If the `+1`
   window runs at last week's 58.29/day for nine days that is 525 cases — above the published
   median of 518, so `+1` is safe; the exposure is at `+3`/`+4`, where a sustained −8%/week would
   put the weekly count near 340 against a published median of 400–419, i.e. around the `lo80`
   edge. The 90% intervals cover it (`lo90` 296 and 277).
2. **`rho` reverts to 0.5366 rather than holding 0.5723** (§5.3). That is −6.3% on every deaths
   row: `+4` deaths would be ≈217 against a published median of 232, inside the 50% band
   (`lo50` = 198). `RHO_LEVEL_LOGSD` is the term that prices exactly this.
3. **The holiday block is declared, not measured.** The series contains no December. If Christmas
   reporting in DRC behaves like a European surveillance system's — a 20–30% confirmation dip
   followed by a catch-up — the shipped 2.5% transfer is far too small, `+1` would land near
   `lo70`–`lo80` and `+2` near `hi70`. This is the single largest *unquantified* risk in the round
   and it is why `+1` is not narrowed.
4. **The anchor day is an upside outlier** (§4.4). If +73 was a blip rather than a level, `L0` is
   ~1% too high.
5. **Deaths medians have run 5–9% low on the plateau** (§3) and no bias correction is applied; a
   `RHO_PERSISTENCE_WEIGHT` sweep at 0.50 / 0.65 / 0.80 moves the plateau deaths bias by less than
   0.002 in logs and `rho0` by less than 0.4%, so the knob cannot fix it and was not moved.

### 8.3 Where the data were too thin for a defensible forecast

- **December reporting behaviour.** No base rate exists. §6 is declared judgment throughout, with
  the single weak in-series analogue (the 2026-06-30 Independence Day week) noted in the model
  file as support for the *shape*, not the size.
- **The isolation census as a leading indicator.** `national_suspected_cases_in_isolation` fell
  1 143 → 1 036 → 909 over 2026-12-17 … 12-19, which looks like a downside signal. The properly
  **differenced** test (regress log(forward-9-day case rate / trailing 7-day rate) on isolation
  momentum, 97 plateau origins) returns corr −0.106 / +0.016 / −0.164 at lags 0 / 3 / 7 — **null
  for a ninth round**. The raw *level* correlation is +0.49, but that is the epidemic curve
  moving both series together and is not usable. No parameter depends on it.
- **Sub-national structure.** The series is national only. Province-level allocation, the Ituri
  share, and the 69-of-178 health-zone footprint are context from ECDC and play no quantitative
  part.
- **`+4` at 30 days** exceeds the 21-day horizon the rolling-origin evaluation paper recommends as
  the routine operational limit; it is published because the specification requires it and is the
  weakest row in the file.

---

## 9. The shipped forecast

### 9.1 The CSV

`forecasts/numbers/2026-12-22_full.csv` — 16 rows, header exactly as specified. Medians and
central intervals:

| metric | type | `+1` 2026-12-27 | `+2` 2027-01-03 | `+3` 2027-01-10 | `+4` 2027-01-17 |
|---|---|---|---|---|---|
| cases | new (median) | **518** | **413** | **419** | **400** |
| | 50% band | 462 – 580 | 357 – 476 | 366 – 481 | 347 – 462 |
| | 90% band | 389 – 692 | 285 – 592 | 296 – 601 | 277 – 587 |
| cases | cumulative (median) | **14 084** | **14 503** | **14 929** | **15 337** |
| | 90% band | 13 955 – 14 258 | 14 311 – 14 770 | 14 659 – 15 303 | 14 972 – 15 833 |
| deaths | new (median) | **300** | **238** | **240** | **232** |
| | 50% band | 265 – 339 | 205 – 277 | 207 – 279 | 198 – 272 |
| | 90% band | 221 – 411 | 163 – 346 | 165 – 352 | 156 – 351 |
| deaths | cumulative (median) | **7 100** | **7 342** | **7 587** | **7 824** |
| | 90% band | 7 021 – 7 211 | 7 221 – 7 512 | 7 414 – 7 825 | 7 592 – 8 141 |

Weekly equivalents of the `+1` medians (÷9 ×7): **403 cases, 233 deaths** — i.e. the model's
weekly case path is 403 → 413 → 419 → 400, which *rises* through the middle only because of the
holiday transfer; the holiday-free weekly path is 417 → 410 → 405 → 400, monotone.

### 9.2 Sanity benchmarks

| | `+1` (9 d) | `+2` | `+3` | `+4` |
|---|---|---|---|---|
| shipped case median | 518 | 413 | 419 | 400 |
| naive baseline (last 7-day rate × window) | 525 | 408 | 408 | 408 |
| persistence at the 4-week mean rate (451/wk) | 580 | 451 | 451 | 451 |
| persistence at the 28-day rate (64.43/day) | 580 | 451 | 451 | 451 |
| shipped deaths median | 300 | 238 | 240 | 232 |
| naive baseline | 289 | 225 | 225 | 225 |

The shipped case medians sit between the naive (dip-believing) baseline and flat persistence,
nearer the former. On **plateau** origins the backtest finds the naive baseline and the shipped
model essentially tied on MAE (cases 0.076/0.077/0.068/0.050 naive against 0.083/0.083/0.066/0.050
shipped at `+1..+4`), with the shipped model carrying calibrated intervals that the baseline does
not have. Over all 22 origins the baseline is better at `+2..+4` (0.137/0.125/0.155 against
0.142/0.151/0.179) — the summer decay phase, where the damped growth extrapolation hurt. That
gap is why the growth rate is shrunk at 0.65 rather than taken at face value.

---

## 10. Self-check

`numbers_validate_2026-12-22.py` re-derives the frame from the raw series **without importing the
model** and runs **538 checks, 0 failures**:

- anchor 2026-12-18, cases 13 566, deaths 6 800; 2026-12-19 carries neither confirmed metric;
- horizons 2026-12-27 / 2027-01-03 / 2027-01-10 / 2027-01-17 with `days_from_anchor` 9/16/23/30;
- `+1` window is 9 days, `+2..+4` exactly 7;
- header string matches byte for byte; 16 rows; all 16 metric × type × horizon combinations
  present exactly once; `country` = DRC on every row;
- every value a non-negative integer and every ladder ascending
  (`lo90 ≤ lo80 ≤ … ≤ median ≤ … ≤ hi90`);
- `cumulative ≥ anchor` at every quantile, non-decreasing across horizons at every quantile, and
  `+1 cumulative = anchor + +1 new` at **all 19 quantiles for both metrics**;
- a tripwire that every `new` median lies within 0.4×–2.0× of what the 28-day trailing rate implies.

Every current-outbreak figure in this file traces to `data/processed/DRC_numerical_data_daily.csv`;
every web input is cited with URL and date in §1.2; every CSV value is produced by
`numbers_forecast_2026-12-22.py` from `numbers_model_2026-12-22.py` and none is typed in by hand.
