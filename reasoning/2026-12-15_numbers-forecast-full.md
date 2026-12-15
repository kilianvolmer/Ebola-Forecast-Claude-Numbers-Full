# DRC — reported confirmed case & death numbers forecast
## Round 2026-12-15 (2026 Bundibugyo virus disease outbreak)

**Scope.** This file forecasts **reported confirmed counts only** — what the DRC national INSP
sitrep series prints on each horizon date. It is not a forecast of infections, of
under-ascertainment, of curve-shape change, or of spillover. Nothing operational, biological,
clinical or laboratory-related is used, stored or recorded anywhere in this round.

| | |
|---|---|
| `forecast_date` | **2026-12-15** |
| Information cutoff | **2026-12-15 00:00 UTC** (pipeline issue time) |
| `anchor_date` | **2026-12-12** (a **Saturday**) |
| anchor, confirmed cases | **13 210** |
| anchor, confirmed deaths | **6 598** |
| horizons `+1..+4` | 2026-12-20, 2026-12-27, 2027-01-03, 2027-01-10 |
| `days_from_anchor` | **8, 15, 22, 29** |
| window lengths | **8 d at `+1`** (bridging), **7 d at `+2..+4`** |
| CSV | `forecasts/numbers/2026-12-15_full.csv` (16 rows) |

**Headline.** The case plateau held for a sixth week and the level estimate is **452.6 reported
confirmed cases per week** against last round's 456.9 — a 0.9% drift, with every weekly trend
slope from 4 to 12 weeks at |t| ≤ 1.87 on the anchor grid. **The ratio correction made last round
worked and is kept.** Its `+1` deaths median of 298 met 266 observed over 7 of the window's 8
days — **304 pro-rated, ratio 1.020, the 55.0th percentile of its own ladder, inside its 50%
band** — after two consecutive rounds whose deaths calls landed at the 87.8th and 85.2nd
percentiles. Its case call landed at the 48.3rd. Nothing in the architecture needed rescuing;
the **ratio estimator** did, because weekly ρ in this series oscillates (lag-1 autocorrelation
**−0.60**, 90% CI [−0.79, −0.38]) and both of the short trailing windows now carry a two-week
burst. ρ₀ moves 0.5702 → **0.57571** via a new blend of the recentred windows with a
**regression-fitted level read at the anchor week**. Published medians: **514 / 436 / 446 / 458**
cases (the first over **eight** days; weekly equivalents 449.8 / 436 / 446 / 458) and
**297 / 255 / 261 / 266** deaths (weekly equivalents 259.9 / 255 / 261 / 266). Cumulative `+4`
medians **15 087** cases and **7 691** deaths.

**The three things that changed, and why.**

1. **The ratio estimator** (§5.3). ρ₀ = 0.6 × 0.57901 (recentred windows) + 0.4 × 0.57075
   (regression-fitted at the anchor week) = **0.57571**, carrying the same damped drift
   (+0.00809/week, damped 0.70/week). The *level* moved by only 1.0% from last round; what
   changed is that it no longer chases a 95th-percentile two-week burst.
2. **The holiday windows moved, and gained a structure** (§6). Last round Christmas fell in `+3`
   and New Year in `+4`; this round **Christmas is in `+2` and New Year in `+3`**, and `+4`
   (4–10 January) is the post-holiday week. A new `HOLIDAY_DEFER` transfer lets a holiday week
   hand part of its count to the next one — the one thing an independent per-window shock cannot
   express. **This transfer, not epidemiology, is the whole reason the published medians rise
   from `+2` to `+4`** while the central case rate falls (§6.3).
3. **The anchor day flipped sign** (§4.4). 2026-12-12 prints +52 cases against a 70.0/day base —
   relative 0.743, **lower than 85.7% of the record's Saturdays** — where 2026-12-05 was an
   upside outlier. The last two days sit at the **9.2nd** (cases) and **5.2nd** (deaths)
   percentile of their own trailing base. `LEVEL_LOGSD` moves 0.064 → **0.062** under the
   standing symmetric rule, and `DIP_REBOUND_ADJ` is measured and left at 1.000 (§4.5).

---

## 1. Sources

### 1.1 In-repo — the only source of current-outbreak figures

| File | Use |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | **The reference series.** 202 DRC rows dated on or before the cutoff, 2026-05-14 → 2026-12-12; all 202 carry both cumulative metrics. Columns used: `national_cumulative_confirmed_cases`, `national_cumulative_confirmed_deaths`; `national_cumulative_recovered_cases` for the outcome-balance decomposition in §4.6; `national_suspected_cases_in_isolation` only for the standing leading-indicator check, which again comes back null. |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance: the series is assembled from the INRB-UMIE/BDBV2026-Data repository (`insp_sitrep/processed/…__daily.csv`). |
| `forecasts/numbers/*_full.csv` (20 prior rounds, newest 2026-12-08) | Scored in §3. There is **no `prior_forecasts/` mount** this round, so the in-repo CSVs are the scoring material — the pipeline contract names `forecasts/numbers/2026-12-08_full.csv` as the immediately prior round and it is scored first. |
| `reasoning/2026-12-08_numbers-forecast-full.md` | The prior round, used as a prior and not as a template. Its architecture is carried forward; the ratio *estimator* is extended, the holiday block is rewritten, and eight parameters move (§3.3). |
| `data/processed/uganda/` | Checked and **not used**: Uganda's outbreak was declared over on 2026-08-27 and this file forecasts DRC only. |

**Anchor derivation.** The latest date on or before the cutoff on which the series reports either
cumulative metric is **2026-12-12** (cases 13 210, deaths 6 598); both metrics are present on that
row. `numbers_validate_2026-12-15.py` re-derives this from the raw CSV **without importing the
model** and confirms it, together with the horizon dates and the 8/7/7/7 window lengths.

**2026-12-12 is a Saturday**, so the `+1` window `(2026-12-12, 2026-12-20]` is **eight days** and
`+2..+4` are exactly seven. The pipeline contract predicted this; it is verified from the series,
not taken on trust (validator checks 1–9, all pass).

**Gaps.** 11 of the 213 days from 2026-05-14 to the anchor carry no row for either metric (5.2%).
Only one falls in the last 60 days — **2026-11-02, still blank six weeks on** — so a gap is not
always backfilled. Every rate in this round divides by the **true span in days**, never by the
number of rows. There are **zero** deaths-only and **zero** cases-only blanks in the whole record.

**Revisions.** `numbers_diag_2026-12-15.py` Q1 diffs the series against its own git blob from the
2026-12-08 commit (`1972d86d`, 2026-12-08 12:56Z): the file gained **exactly seven new rows**
(2026-12-06 … 2026-12-12) and carried **zero retrospective revisions** to any earlier value.

### 1.2 Web — corroboration and population-level context; never a count this forecast depends on

| Source | Published / retrieved | What it contributed |
|---|---|---|
| [ECDC — Updates for Ebola disease outbreak caused by Bundibugyo virus, Multi-country, 2026 (event 2026-EIP-00026), update of 2026-12-10](https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-10) | published 2026-12-10, DRC data cut-off 2026-12-09 with case data to 2026-12-08; retrieved 2026-12-15 | **Exact, independent confirmation of the in-repo series, and independent corroboration of the ratio level.** Its national totals are **12 956 / 6 445**, matching the in-repo 2026-12-08 row exactly. Its stated increment since the 2026-12-03 update (data to 2026-12-01: 12 484 / 6 162) is **"472 confirmed cases and 283 deaths"** — in-repo 12 956 − 12 484 = **472** and 6 445 − 6 162 = **283**, i.e. an increment ratio of **283/472 = 0.5996**. Qualitative, population level: **8 provinces**; **69 of 178 health zones** — *unchanged for a third consecutive update*; **contact follow-up 81.6%** (81.2% a week earlier, 85.1% two weeks earlier); "community transmission is ongoing"; the outbreak is "likely larger than reported" because of gaps in epidemiological information and limited contact follow-up; DRC's figures are "still being reviewed and harmonised". |
| [CDC Center for Forecasting and Outbreak Analytics — "Scenario assessment: 2026 Ebola disease outbreak caused by Bundibugyo virus in the Democratic Republic of Congo"](https://www.cdc.gov/cfa-qualitative-assessments/php/data-research/eboladrc2026-scenarioassessment.html) | published 2026-11-02, indicator levels as of 2026-10-30; retrieved 2026-12-15 | **The existing published scenario analysis whose window overlaps this forecast's.** Scenarios run **through January 2027**. CDC assesses **Scenario C** (very large, sustained outbreak, new cases still increasing) as most likely, with several indicators at **Scenario B** (not clearly declining, roughly stable footprint) and **no** indicator at Scenario A (rapid control); moderate confidence. It states "none of the indicators assessed currently suggest that the outbreak will be rapidly brought under control". It also flags that "a recent stabilization in reported cases may not reflect a true decline". **No parameter is taken from it**; it is the basis for the §7 judgment that no turning point should be imposed inside the window, and for the symmetric treatment of the growth rate. |
| [medRxiv 10.64898/2026.07.28.26359159 — "How Predictable Was the 2026 Bundibugyo Virus Disease Outbreak? A Rolling-Origin Evaluation of Short-Term Forecast Models"](https://www.medrxiv.org/content/10.64898/2026.07.28.26359159v1.full) | posted 2026-07-30; **carried forward from prior rounds, not re-fetched** | **Methodology only.** The naive "mean of the last seven daily increments" baseline had the best or near-best point accuracy at every horizon; saturating models had the worst interval coverage; **21 days is the longest routine operational horizon recommended**, which is why §10 flags `+4` (29 days) as the weakest row. The baseline is scored head to head against the shipped procedure in §8.4. |
| [CDC MMWR 75(22) — "Modeled Scenario Projections for the Ebola Disease Outbreak Caused by Bundibugyo Virus, 2026"](https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm) | published 2026-06-11; carried forward | The June scenario projections, consulted for context on what other forecasts assumed. Its optimistic scenarios have long been overtaken. **No parameter is taken from it.** |
| [WHO Disease Outbreak News 2026-DON622](https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON622) | published 2026-10-23; **still the most recent DON retrievable at the cutoff** | Carried for context, not for a count. Its 9 704 / 4 687 as of 2026-10-20 matches the in-repo row exactly. Population level: "sustained, high-level transmission continues". |

A search for a WHO Disease Outbreak News item or a UKHSA *Outbreaks under monitoring* edition
dated December 2026 returned nothing newer than the above; that absence is recorded here rather
than left silent. Nothing operational, biological or clinical was read, retained or used from any
of these sources; where a page mixed response detail with epidemiological summary, only the
population-level summary was taken.

**Disagreements with the series: none.** ECDC reproduces both the level and the weekly increment
exactly at its newest data cut-off. ECDC's and CDC's statements that the outbreak is larger than
reported are **under-ascertainment** statements, not disagreements with the reported series, and
this forecast is of the reported series. CDC's caution that "a recent stabilization in reported
cases may not reflect a true decline" is likewise about infections, not about what the sitrep will
print; it is nonetheless one reason the growth rate is shrunk rather than extrapolated (§5.2).

### 1.3 Code — all under `reasoning/code/`, all executed

| Script | Role |
|---|---|
| `numbers_evidence_2026-12-15.py` | Evidence A–R: trailing-window rates; the Sunday **and** Saturday weekly grids; quasi-Poisson growth fits; weekday relatives with their sampling error; the ratio by window / 14-day block / weekly grid; the log(ρ)-on-week slopes with t; dispersion φ and NegBin k; the reporting-gap census; the anchor-day outlier test; right-truncation; the leave-one-day-out jackknife; the step test; autocorrelations; the outcome balance; mean reversion after a high ρ₇; the scoring of all 20 prior rounds; the death-lag scan; the no-trend moving-block bootstrap. → `numbers_evidence_2026-12-15.json` |
| `numbers_diag_2026-12-15.py` | Q1–Q12: the git revision audit; the dip-rebound scan; ρ-slope realisation; the empirical sd of log error **by horizon**, overall and restricted to plateau origins; how unusual the last 7 days are in each metric alone; case trend on both grids with t; autocorrelations with bootstrap CIs; the `+1` window's weekday composition; which windows contain a holiday; level-blend sensitivity. → `numbers_diag_2026-12-15.json` |
| `numbers_rhocheck_2026-12-15.py` | R1–R6: the dip priced on **plateau origins only**; the regression-fitted ρ level at the anchor week for N = 6…18 with its standard error; the realisation of the estimated ρ slope at 8/15/22/29 days; the ten most recent 8-day-ahead ρ outcomes; the mean-reversion regression; and **R6**, the dip conditioned on the model's own level blend. → `numbers_rhocheck_2026-12-15.json` |
| `numbers_model_2026-12-15.py` | **The model.** The named `PARAMS` block, `estimate()` and the Monte Carlo `simulate()`. Imported unchanged by the generator and the backtest. |
| `numbers_backtest_2026-12-15.py` | Rolling-origin backtest at **22** pseudo-forecast dates (2026-07-14 → 2026-12-15, weekly Tuesdays), each replayed at this round's real **three-day** reporting lag so that **every replayed round has the live structure** — Saturday anchor, 8/15/22/29-day horizons. PARTS A (shipped), B (nine ρ variants), C (width grid), C2 (deaths-only width grid), D (naive baseline), E (dip-conditional bias), F (plateau subset). → `numbers_backtest_2026-12-15.json` |
| `numbers_forecast_2026-12-15.py` | **The generator.** Writes the shipped CSV, the holiday-free counterfactual and `numbers_params_2026-12-15.json`. |
| `numbers_trace_2026-12-15.py` | Prints, term by term, every arithmetic line quoted in §3, §4, §5 and §6, including the score of the 2026-12-08 round and the holiday decomposition. |
| `numbers_validate_2026-12-15.py` | Independent self-check: re-derives the anchor, horizons and window lengths from the series **without importing the model** and tests every specification condition on the CSV. **250 checks, 0 failures.** |

**No value in the CSV was typed by hand.** Every figure is a marginal quantile of the simulated
joint distribution, written by the generator. The generator is deterministic (seed 20261215,
200 000 paths): re-running it reproduces the CSV byte for byte.

---

## 2. Frame

- `forecast_date` = **2026-12-15**; information cutoff **2026-12-15 00:00 UTC**. Only series rows
  dated on or before the cutoff are loaded (`load_series(cutoff)`), and every web source cited was
  published before it (the newest is ECDC's 2026-12-10 update).
- Country = **DRC** only. 16 rows, no Uganda rows.
- `anchor_date` = **2026-12-12**, the latest date on or before the cutoff on which the series
  reports either cumulative metric. Anchors: **cases 13 210, deaths 6 598**.
- Horizons are the first four Sundays **strictly after** 2026-12-15: **2026-12-20, 2026-12-27,
  2027-01-03, 2027-01-10**. 2026-12-12 is a **Saturday**, so `days_from_anchor` = **8, 15, 22, 29**.
- `new` at `+1` covers **2026-12-13 … 2026-12-20 inclusive = 8 days** — the bridging interval is
  one day longer than a week. `new` at `+2..+4` covers the 7 days ending on the horizon date.
  `cumulative` is the reported cumulative count on the horizon date.
- The reporting lag at the anchor is **3 days** (anchor 2026-12-12, cutoff 2026-12-15). The
  backtest in §8 is replayed at the same 3-day lag, so every replayed round has a Saturday anchor
  and 8/7/7/7 windows — structurally identical to the live one.

**The one-day offset, handled explicitly** (the same situation as last round):

1. **The `+1` median is not a weekly number.** 514 over 8 days is **449.8 per 7 days**. Every
   comparison in this file against last round's 455 weekly-equivalent, or against a weekly grid,
   uses the weekly equivalent, and `numbers_params_2026-12-15.json` publishes both.
2. **The weekday profile stops being exactly irrelevant.** A 7-day window contains one of every
   weekday and therefore sums to the same total whatever the (mean-1-normalised) profile is. The
   8-day window `2026-12-13 … 12-20` contains one of every weekday **plus a second Sunday**.
   Sunday's shrunk case relative is 1.0198, so the window carries **8.0198** day-equivalents
   instead of 8.0000: **+0.25%**, about one case (trace §6).
3. **`+1` carries one extra day of drift, random walk and counting variance.** Its 50% width is
   **20.4%** of the median here against 21.0% last round — the extra day's variance is almost
   exactly offset by its extra mean, and the small net narrowing comes from `K_DAY_CASES`
   (§3.3).

---

## 3. The prior round, scored, and what changed as a result

### 3.1 The 2026-12-08 round, scored (`numbers_trace_2026-12-15.py` §1)

Its `+1` horizon was **2026-12-13**, over the 8-day window from its Saturday anchor 2026-12-05.
The series ends 2026-12-12, so **seven of those eight days are observed** and the call is
pro-rated by 8/7 — the same convention evidence PART P applies to every partly observed window:

| | observed (7 d) | pro-rated to 8 d | its published median | obs / median | percentile in its own ladder | in 50%? | in 90%? |
|---|---|---|---|---|---|---|---|
| cases, new | 13 210 − 12 758 = **452** | 452 × 8/7 = **516.57** | 520 | **0.9934** | **48.3rd** | yes | yes |
| deaths, new | 6 598 − 6 332 = **266** | 266 × 8/7 = **304.00** | 298 | **1.0201** | **55.0th** | yes | yes |

**Both calls landed near the middle of their own ladders, and that is the point.** The 2026-12-08
round was the one that raised ρ from 0.5203 to 0.5702 and gave it a damped upward drift, after
the 2026-12-01 round's deaths call landed at the 87.8th percentile and the 2026-11-24 round's at
the 85.2nd — both outside their 50% bands, both in the same direction. The correction worked:
the deaths call moved from the 87.8th percentile to the 55.0th while the case call stayed where
it has been (47.7th → 48.3rd). **The realised ratio over that window was 266/452 = 0.5885 against
a central ρ of 0.5724 — still slightly under-called, by 2.8%**, which is why ρ₀ rises again this
round, but by 1.0% rather than 9.6%.

The partly-observed `+2` of the 2026-12-01 round and `+3` of the 2026-11-24 round (the common
window 2026-12-07 … 12-13, 6 of 7 days observed, 370 cases and 214 deaths pro-rating to 431.7 and
249.7) landed at the 34.9th / 55.6th and 50.2nd / 61.7th percentiles respectively — all four
inside their 50% bands.

### 3.2 All 20 prior rounds

`new`, observed ÷ published median, DRC rows only, each `new` increment scored against the
increment over **its own window** (the bridging interval at `+1`, 7 days at `+2..+4`). Pooled over
the **fully observed** windows, n = 70 per metric (`numbers_evidence_2026-12-15.py` PART P):

| | mean log(obs/median) | sd | cov50 | cov90 |
|---|---|---|---|---|
| cases | **+0.0092** | 0.2387 | **0.686** | **0.957** |
| deaths | **+0.0401** | 0.2438 | **0.600** | **0.957** |
| *nominal* | *0* | — | *0.50* | *0.90* |

Restricted to origins from **2026-10-01** (30 horizons per metric, diag Q6):

| | mean log | sd | sd at +1 / +2 / +3 / +4 | cov50 |
|---|---|---|---|---|
| cases | +0.0164 | 0.0868 | 0.061 / 0.091 / 0.112 / 0.100 | **1.000** |
| deaths | +0.0724 | 0.1394 | 0.121 / 0.144 / 0.170 / 0.156 | **0.733** |

Two readings matter. First, **the deaths mean log error is four times the case one and is
positive at every horizon** — the shipped rounds have persistently under-called deaths over the
plateau, which is exactly the error the 2026-12-08 ratio move began to fix and which this round
continues to fix (its effect will not show in this table until the 2026-12-08 and later rounds
have more observed horizons). Second, **the case intervals are demonstrably wide on the plateau**
(30 of 30 inside a nominal-50% band). §8 says why they are nevertheless held.

### 3.3 What changed as a result

Eight parameters moved and three are new.

| parameter | 2026-12-08 | 2026-12-15 | why |
|---|---|---|---|
| `RHO_WEIGHTS` | {7:.20, 14:.30, 28:.30, 56:.20} | **{7:.15, 14:.20, 28:.35, 56:.30}** | last round moved weight off the 7-day window because it carried the burst; the burst is now **two** weeks old, so it sits in the 14-day window too (0.6076, the highest 14-day block of the whole outbreak). The weight keeps going: 0.50 on the two short windows becomes 0.35. |
| `RHO_FIT_BLEND` | — (absent) | **0.40** | new. ρ₀ is now a blend of the recentred windows with the value a log(ρ)-on-week regression fits **at the anchor week**. Weekly ρ has lag-1 autocorrelation −0.60 (90% CI [−0.79, −0.38]); against an oscillating series a fitted value beats any trailing window. §5.3. |
| `RHO_FIT_WEIGHTS` | — | **{8:.2, 10:.2, 12:.2, 14:.2, 16:.2}** | new. Equal weights on the five fitted levels (0.5761 / 0.5760 / 0.5741 / 0.5672 / 0.5605 — a spread of 2.8%). N = 6 excluded (a two-point lever on the burst); N = 18 excluded (its slope collapses as the window reaches the explosive phase). |
| `RHO_FIT_MIN_WEEKS` | — | **18** | new, and a **guard rather than a knob**: the fitted level is used only when the series supplies ≥ 18 weekly ratios. Without it the blend fires at July–August origins with 8–11 weeks of history, where the regression is a lever on 2–3 points; that alone drove the backtest's verdict on the mechanism (§8.2). |
| `RHO_LEVEL_LOGSD` | — (absent) | **0.030** | new. A per-path, **all-window** multiplier on ρ. The failure that cost the 2026-12-01 round its band was a *persistent* level error in ρ, and the old spread block had nothing that could produce one — `RHO_EPS_SD` is independent across windows and averages away, `RHO_SLOPE_SD` grows with the horizon and is nearly silent at `+1`. Sized at the se of the fitted level at N = 10–12 (0.040–0.043 in logs), shrunk because two estimators are blended and they agree to 1.5%. |
| `RHO_SLOPE_SD` | 0.034 | **0.030** | cut, because `RHO_LEVEL_LOGSD` now carries the level component this parameter was doing double duty for. Net effect on the deaths spread: **wider at `+1`** (per-path ρ log sd 0.027 → 0.039), about the same at `+4` (0.072 → 0.071). |
| `LEVEL_LOGSD` | 0.064 | **0.062** | the standing symmetric anchor-day rule, now in the *other* direction: 2026-12-12 is a **downside** outlier (z = −0.97 against the record's 28 Saturdays; only 14.3% of them below it). 0.060 × (1 + 0.0338 × 0.966) = 0.0620. |
| `K_DAY_CASES` | 28 | **34** | re-measured under the standing rule (mean of the 21–56-day readings): 52.0 / 25.6 / 30.7 / 29.7 → 34.5. Noted in the model: the mean is pulled up by the 21-day reading and the median of the four is 30.2. |
| `K_DAY_DEATHS` | 59 | **37** | re-measured: 29.1 / 30.6 / 38.1 / 49.0 → 36.7. Day-to-day death dispersion has risen for a **second** round (70 → 59 → 37), consistent with the 52/32/29/50/50/30/23 spread of the last seven days. This widens the deaths rows at every horizon. |
| holiday flags | `+3`, `+4` | **`+2`, `+3`** | measured from the calendar (diag Q11): Christmas falls in 2026-12-21…12-27 (`+2`) and New Year in 2026-12-28…2027-01-03 (`+3`). |
| `HOLIDAY_DEFER_MEAN` / `_SD` / `_CLIP` | — | **0.020 / 0.055 / [−0.08, +0.22]** | new. A per-path **transfer** of part of a holiday window's expected count into the next window — the one thing an independent per-window shock cannot express. §6. |

**Held, each re-measured and re-justified in §4:** `LEVEL_WEIGHTS`, `GROWTH_WEIGHTS`,
`GROWTH_PERSISTENCE_WEIGHT` (0.65), `DAMP` (0.85), `RHO_SLOPE_WEIGHTS`,
`RHO_PERSISTENCE_WEIGHT` (0.65), `RHO_DAMP` (0.70), `RHO_BETA_CAP`, `RHO_RECENTRE`, `RHO_EPS_SD`,
`RHO_CLIP`, `DEATH_LAG_DAYS` (0, re-measured), `DEATH_CASE_NOISE_SHARE`, `WEEKDAY_SHRINK`,
`GROWTH_SD` (0.0146), `GROWTH_DF` (4), `RW_SD` (0.0123), `REGIME_SHIFT_SD` (0.042),
`WIN_SHOCK_SD` (0.075), `WIN_SHOCK_SD_HOLIDAY` (0.095), `MISS_PROB` (0.05),
`MISS_PROB_HOLIDAY` (0.09), `DUMP_*`, `DIP_REBOUND_ADJ` (1.000).

---

## 4. What the series says

### 4.1 Cases: the plateau held, on both grids

Weekly case increments, newest first. The **Sunday** grid is the horizon grid; the **Saturday**
grid is the anchor-aligned one and is the only grid containing the newest seven days:

```
Saturday  452  440  497  445  456  453  503  509  477  434  477  395  472  596
Sunday    474  480  454  442  458  472  508  486  463  487  383  475  572  586
```

Trailing daily case rates at the anchor (evidence A), per day:

```
W      5     7     9    10    12    14    18    21    24    28    35    42    56    84
c/d  64.4  64.6  65.9  66.0  65.3  63.7  66.1  66.1  63.8  65.5  65.4  65.3  67.1  65.9
```

The five level windows read **64.57 / 66.00 / 63.71 / 66.14 / 65.50** — a top-to-bottom spread of
**3.8%, the tightest of the record**. There is no window length at which the recent case rate
looks materially different from any other.

### 4.2 Case growth: flat, and the fit again rests on one day

Weekly trend slopes of log(weekly cases) on week index (diag Q8), slope and t:

| weeks | 4 | 5 | 6 | 8 | 10 | 12 |
|---|---|---|---|---|---|---|
| Saturday grid | −0.0075 (−0.25) | −0.0029 (−0.17) | −0.0002 (−0.02) | −0.0148 (−1.87) | −0.0041 (−0.62) | +0.0032 (+0.52) |
| Sunday grid | +0.0265 (**+2.86**) | +0.0151 (+1.78) | +0.0054 (+0.68) | −0.0073 (−1.10) | −0.0047 (−1.07) | +0.0036 (+0.59) |

Twelve readings, eleven with |t| < 1.9, and the single |t| > 2 is an **upward** 4-week Sunday-grid
slope that rests on the large 2026-12-06 print (+82 cases). There is no trend to extrapolate in
either direction.

The six interval-censored quasi-Poisson fits (evidence C), per day with the weekly factor:

| W | 10 | 14 | 21 | 28 | 42 | 56 |
|---|---|---|---|---|---|---|
| r | −0.019664 (×0.871) | +0.005451 (×1.039) | −0.004752 (×0.967) | −0.001471 (×0.990) | −0.000346 (×0.998) | −0.002493 (×0.983) |

Weighted **r_fit = −0.002893/day** (weekly ×0.9800); shrunk 0.65 → **r₀ = −0.001012/day**
(weekly ×0.99294).

### 4.3 Deaths: the level that stepped up has held, and the ratio drift is now significant

Weekly death increments on the anchor grid, newest first:

```
266  276  246  242  245  220  262  280  225  222  213  202  224  300
```

The two weeks before the anchor ran **266 and 276** against 246 / 242 / 245 / 220 before them.
Trailing death rates: 38.00/day at 7 d, 38.71 at 14, 37.52 at 21, 36.79 at 28, 36.43 at 35,
35.60 at 42, 36.38 at 56, 34.51 at 84 — a clear, orderly rise with window length run backwards,
i.e. the death rate has been climbing while the case rate has not.

The deaths-to-cases ratio by trailing window:

| W (days) | 7 | 14 | 21 | 28 | 42 | 56 | 84 | 112 |
|---|---|---|---|---|---|---|---|---|
| ρ | 0.5885 | **0.6076** | 0.5673 | 0.5616 | 0.5450 | 0.5425 | 0.5235 | 0.5140 |

Four readings, each a separate check before anything moved:

1. **It is not a revision.** Seven new rows, zero retrospective revisions (diag Q1).
2. **It is not a shared sitrep shock.** Cases did not move with deaths, and the per-window
   reporting shock is shared between the two metrics, so it cannot explain a deaths-only move.
   The last 12 days ran at 65.33 cases/day against 65.86 over the 14 before (ratio 0.992,
   z = −0.09 once over-dispersion is allowed for) while deaths ran at 39.67/day against 35.14
   (ratio 1.129, z = +1.42) — evidence L.
3. **It is not a single dump.** The seven daily death counts to the anchor are
   52 / 32 / 29 / 50 / 50 / 30 / 23 — variable, but with no spike; the one bulk reclassification
   in the record (2026-07-22) is 143 days old.
4. **The drift is real, and it has strengthened.** log(weekly ρ) on week number, anchor grid
   (evidence F), slope and t:

   | weeks | 4 | 6 | 8 | 10 | 12 | 14 | 16 |
   |---|---|---|---|---|---|---|---|
   | slope | +0.0474 | +0.0380 | +0.0175 | +0.0179 | +0.0173 | +0.0142 | +0.0117 |
   | t | 1.05 | 2.09 | 1.44 | **2.24** | **2.81** | **3.03** | **3.07** |

   All seven positive and the long-window t-statistics larger than last round's. The Sunday grid
   agrees (+0.0229 at 10 weeks, t 2.87; +0.0183 at 12, t 3.15; +0.0147 at 14, t 3.30). A
   moving-block bootstrap (length 3, 20 000 resamples of the **detrended** weekly ratios) reaches
   the observed last-4-week mean of 0.5636 in **0.46%** of resamples (evidence R).

**And an independent source agrees with the newest weeks.** ECDC's 2026-12-10 update reports
+472 confirmed cases and +283 deaths since its 2026-12-03 update — **283/472 = 0.5996**. Both
totals reproduce the in-repo series exactly, so this is corroboration of the *level*, not of the
estimate, and it is the main reason this round does not revert ρ toward the long-window reading.

### 4.4 The counter-evidence: weekly ρ oscillates, hard

| reading | value |
|---|---|
| lag-1 autocorrelation of week-on-week log changes in ρ (18 weeks) | **−0.5975**, 90% bootstrap CI **[−0.787, −0.377]** |
| ρ₇ at the anchor, as a percentile of its own 170-day record | **95.4th** |
| in the 6 episodes where ρ₇ passed its own 90th percentile, the following week ran at | 0.899× (mean), 0.924× (median), 5 of 6 below 1 |
| regressing log(ρ over the next 8 days / trailing ρ₇) on log(ρ₇), 91 plateau origins | slope **−0.622**, corr −0.51; from today's 0.5885 it alone predicts **0.5451** |

This is the counterweight to §4.3 and it is why ρ₀ is not set at the short-window reading. The
two are reconciled in §5.3.

### 4.5 The anchor day is a downside outlier, and so are the last two days

| | increment on 2026-12-12 | trailing 7-day base | relative | z vs the record's 28 Saturdays | % of Saturdays below |
|---|---|---|---|---|---|
| cases | +52 | 70.00/day | **0.743** | **−0.97** | 14.3% |
| deaths | +23 | 40.86/day | **0.563** | **−0.84** | 10.7% |

The last **two** reported days run at **0.753×** (cases) and **0.646×** (deaths) of their own
trailing 7-day base — the **9.2nd** and **5.2nd** percentiles of 195 and 193 comparable pairs.
Over three days, 0.829 (17.0th) and 0.840 (16.5th). This is the first round in this task's record
in which both metrics dip together at the anchor.

**Is there a rebound to price?** Three readings, and the answer is no:

- **R1 (plateau origins only, 2026-09-01 onward).** Regressing log(forward 8-day rate / pre-dip
  7-day base) on log(dip) gives slope +0.256 (corr 0.35) for cases and +0.311 (corr 0.34) for
  deaths; from today's dip the fitted forward rates are **63.6 cases/day and 35.4 deaths/day**,
  i.e. 2.5% and 6% below the shipped central path. But those regressions use **overlapping daily
  origins**, so their effective n is nearer 14 than 99 and corr ≈ 0.34 is about one standard
  error from zero.
- **R6 (the question the model actually faces).** The model's level is a five-window blend that
  already contains the dip — L0 at 65.19 raw is **already 6.5% below** the 69.71/day base of the
  seven days ending two days before the anchor. Conditioning the forward rate on **that blend**
  rather than on the pre-dip base, the dip effect falls to **−1.6% for cases (corr 0.09)** and
  **−5.6% for deaths (corr 0.16)** at 8 days — and **no plateau origin has ever shown a deaths
  dip this deep**, so the deaths figure is pure extrapolation.
- **The backtest.** At the shipped settings the plateau-subset bias is **+0.015 (cases)** and
  **+0.074 (deaths)** — the procedure runs *low* on the plateau, not high (§8.1).

`DIP_REBOUND_ADJ` therefore stays at **1.000**. The dip is instead recorded as the round's main
downside risk and is one of the two reasons `LEVEL_LOGSD` is not cut (§8.3).

### 4.6 The outcome balance: where the ratio rise comes from, and its ceiling

Over 14-day blocks (evidence N, newest first), the **death share of resolved outcomes** and
**resolved outcomes per new case**:

| block ending | 10-03 | 10-17 | 10-31 | 11-14 | 11-28 | **12-12** |
|---|---|---|---|---|---|---|
| new confirmed cases | 872 | 911 | 1 012 | 909 | 942 | 892 |
| confirmed deaths | 415 | 447 | 542 | 465 | 488 | 542 |
| recovered | 350 | 301 | 294 | 259 | 323 | 315 |
| death share of resolved | 0.5425 | 0.5976 | 0.6483 | 0.6423 | 0.6017 | **0.6324** |
| resolved per new case | 0.8773 | 0.8211 | 0.8261 | 0.7965 | 0.8609 | **0.9608** |
| unresolved-pool change | +107 | +163 | +176 | +185 | +131 | **+35** |

ρ = (death share of resolved) × (resolved per new case). Over the autumn as a whole **both**
components moved — the death share from 0.54 to about 0.63 — but over the last four blocks the
death share is flat and noisy (0.648 / 0.642 / 0.602 / 0.632) while **resolution per new case has
jumped**, from about 0.80–0.83 to 0.861 and then 0.961, as the unresolved pool stops growing
(+185 → +131 → **+35** per fortnight). That is a mechanism inside the series itself, and it also
supplies a **ceiling**: with the death share near 0.62–0.63 and resolution bounded a little above
one per new case, ρ cannot drift far past ≈ 0.63–0.66. That is why the drift is damped (§5.3) and
why the per-path ρ spread is sized to reach, but not pass, that range. It is also a reason not to
extrapolate the drift much further: once resolution per new case has reached ≈ 1 the mechanism is
exhausted, and the remaining room is whatever the death share does.

### 4.7 Dispersion, weekday profile, reporting

- **Dispersion** (evidence G). Quasi-Poisson φ for cases 2.27–3.56 across 14–84-day windows, for
  deaths 1.74–2.61. NegBin k per day: cases 35.1 / 52.0 / 25.6 / 30.7 / 29.7 / 28.8 and deaths
  24.1 / 29.1 / 30.6 / 38.1 / 49.0 / 34.1 at 14 / 21 / 28 / 35 / 56 / 84 days.
- **Weekday profile** (evidence D). Cases spread sd 0.0716 against a per-cell sampling se of
  0.0794; deaths 0.0727 against 0.0788. **No detectable weekday signal in either metric**, eighth
  round running, so the relatives are shrunk to a quarter. `+2..+4` are whole weeks and therefore
  exactly profile-free; `+1` is the only place it shows, and it is worth +0.25%.
- **Reporting** (evidence H). Sundays reported 29/30 over the record and 12/12 in the last 12.
  11 of 213 days blank (5.2%), one in the last 60. Zero cases-only and zero deaths-only blanks.
- **Death lag** (evidence Q). The CV of the weekly deaths-to-lagged-weekly-cases ratio is
  minimised at **L = 0** (0.0925) and worse at every other lag (0.1208 at 1, 0.1380 at 2, 0.1113
  at 3, 0.1115 at 5, 0.1250 at 7, 0.1665 at 14). Reported deaths track reported cases
  **contemporaneously**, which also means the current death level is not a lagged echo of an
  earlier case week.
- **Autocorrelation** (diag Q9). Week-on-week log changes: cases −0.213 (90% CI [−0.67, +0.28]),
  deaths −0.045 ([−0.43, +0.40]), ρ **−0.598 ([−0.79, −0.38])**. Only the ratio's mean reversion
  is distinguishable from zero.

---

## 5. The forecast, arithmetically

All of §5 is reproduced term by term by `numbers_trace_2026-12-15.py`.

### 5.1 Level `L0` — the central daily case rate

Each trailing window is recentred to the anchor by × exp(r₀·W/2), because a trailing W-day mean
estimates the rate at the window **midpoint**:

| W | raw | arithmetic | × exp(r₀·W/2) | recentred | weight |
|---|---|---|---|---|---|
| 7 | 64.5714 | (13 210 − 12 758)/7 | ×0.99646 | 64.3430 | 0.20 |
| 10 | 66.0000 | (13 210 − 12 550)/10 | ×0.99495 | 65.6667 | 0.20 |
| 14 | 63.7143 | (13 210 − 12 318)/14 | ×0.99294 | 63.2643 | 0.20 |
| 21 | 66.1429 | (13 210 − 11 821)/21 | ×0.98943 | 65.4434 | 0.20 |
| 28 | 65.5000 | (13 210 − 11 376)/28 | ×0.98593 | 64.5781 | 0.20 |

**L0 = 64.65912 cases/day**, i.e. **452.61 per 7 days** and **517.27 per 8 days**. Last round:
456.9 per 7 days, so the level drifted **−0.9%**.

### 5.2 Growth `r0` — flat, slightly negative, shrunk hard

r_fit = −0.002893/day; `GROWTH_PERSISTENCE_WEIGHT = 0.65` keeps 35%, so **r₀ = −0.001012/day**
(weekly ×0.99294). Held at 0.65 for a seventh round on four arguments:

1. **The fit rests on one day, and again it is the anchor day.** Dropping the single most
   influential day moves r_fit from −0.002893 to **+0.000482** — a sign flip — and that day is
   **2026-12-12** (evidence K), the downside outlier of §4.5. Last round the same test moved the
   fit the other way. A growth rate whose sign is set by the anchor day must be shrunk, in either
   direction.
2. **The step test is null for cases** (§4.3 reading 2).
3. **Weekly moves mean-revert**: lag-1 −0.213 over 18 weeks, −0.242 over 16.
4. **No published source calls a national decline.** CDC's scenario assessment (2026-11-02) puts
   Scenario C most likely, several indicators at Scenario B, none at Scenario A, and warns that a
   recent stabilization in reported cases may not reflect a true decline. §7.

### 5.3 The ratio block — the one substantive change

**Drift.** Weighted over the six measured window slopes of §4.3:

```
beta_fit_raw = 0.10(+0.04737) + 0.15(+0.03802) + 0.20(+0.01751)
             + 0.20(+0.01794) + 0.20(+0.01729) + 0.15(+0.01421)
             = +0.023118 / week          (cap 0.030 does not bind)
beta         = (1 - 0.65) x 0.023118 = +0.008091 / week
```

**Level A — recentred trailing windows.** Each window is recentred by × exp(β·W/14), since a
trailing W-day ratio estimates ρ at the window midpoint, W/14 weeks back:

| W | raw ρ | × exp(β·W/14) | recentred | weight |
|---|---|---|---|---|
| 7 | 0.58850 | ×1.00405 | 0.59088 | 0.15 |
| 14 | 0.60762 | ×1.00812 | 0.61256 | 0.20 |
| 28 | 0.56161 | ×1.01631 | 0.57078 | 0.35 |
| 56 | 0.54248 | ×1.03290 | 0.56032 | 0.30 |

**window blend = 0.57901.**

**Level B — the regression fitted at the anchor week.** Fit log(weekly ρ) on week index over the
last N weeks and read the fitted value **at the anchor week** (R2). This is a level and a trend
estimated jointly, and against a series with lag-1 autocorrelation −0.60 it is robust where a
trailing window is not:

| N weeks | 8 | 10 | 12 | 14 | 16 |
|---|---|---|---|---|---|
| fitted ρ at anchor | 0.57608 | 0.57597 | 0.57407 | 0.56715 | 0.56050 |
| se of the fit (logs) | 0.051 | 0.043 | 0.040 | 0.036 | 0.034 |

**fitted blend = 0.57075.**

**The published level.**

```
rho0 = 0.60 x 0.57901 + 0.40 x 0.57075 = 0.57571
```

Where this sits among the available readings — deliberately between them:

| reading | value |
|---|---|
| trailing 14-day window (the burst) | 0.6076 |
| ECDC's newest stated increment, 283/472 | 0.5996 |
| trailing 7-day window | 0.5885 |
| **shipped ρ₀** | **0.57571** |
| trailing 28-day window | 0.5616 |
| pure mean reversion from ρ₇ (R5) | 0.5451 |
| trailing 56-day window | 0.5425 |

**The central ρ path.** `RHO_DAMP = 0.70`/week, so over the four window midpoints (4.0, 11.5,
18.5, 25.5 days from the anchor) the damped drift is worth **0.52 / 1.24 / 1.71 / 2.04** weeks of
β and the central ρ runs:

```
+1  0.57812      +2  0.58153      +3  0.58374      +4  0.58529
```

i.e. it rises by 1.7% across 29 days rather than the 3.4% an undamped +0.00809/week would give.
`RHO_DAMP` is held at 0.70 and re-measured, not assumed: across 11 rolling origins the
correlation between the slope estimated at an origin and the slope realised afterwards is
**−0.20 / −0.24 / −0.26 / −0.19** at 8 / 15 / 22 / 29 days (R3) — negative at every horizon. The
backtest cannot see this drift because every scorable origin predates it, so the damping is kept
hard rather than loosened, and the ceiling of §4.6 is where the damping is expressed.

### 5.4 From the central path to the published quantiles

`simulate()` draws 200 000 paths. Per path: one level multiplier `exp(N(0, 0.062))`, one growth
rate `r₀ + 0.0146·t₄` damped at 0.85/week, one regime multiplier `exp(N(0, 0.042))`, one ρ level
multiplier `exp(N(0, 0.030))`, one ρ slope `β + 0.030·t₅` damped at 0.70/week, one holiday
deferral fraction per holiday window, a continuous daily random walk at 0.0123/day, one reporting
shock per window **shared between cases and deaths**, independent ρ noise per window at 0.020,
then negative-binomial counting noise at k = 34/day (cases) and 37/day (deaths), with deaths
tracking the realised noisy case count at exponent 0.85. `new` and `cumulative` are accumulated
**on each path**, so cumulative = anchor + cumsum(new) holds path by path.

### 5.5 The published numbers

| horizon | window | days | cases median | per 7 d | deaths median | per 7 d | cum cases | cum deaths |
|---|---|---|---|---|---|---|---|---|
| `+1` | 2026-12-13 → 12-20 | 8 | **514** | 449.8 | **297** | 259.9 | **13 724** | **6 895** |
| `+2` | 2026-12-21 → 12-27 | 7 | **436** | 436.0 | **255** | 255.0 | **14 166** | **7 154** |
| `+3` | 2026-12-28 → 01-03 | 7 | **446** | 446.0 | **261** | 261.0 | **14 621** | **7 420** |
| `+4` | 2027-01-04 → 01-10 | 7 | **458** | 458.0 | **266** | 266.0 | **15 087** | **7 691** |

Checks on these: 13 210 + 514 = 13 724 ✓; 13 210 + 514 + 436 = 14 160 against a published
cumulative median of 14 166 — the 6-count gap is the expected one, since **quantiles do not add**
and only at `+1` is the cumulative quantile exactly anchor + the matching `new` quantile (§9).
The deterministic central path before simulation noise is 515.1 / 447.9 / 445.6 / 443.8 cases and
297.9 / 260.5 / 260.2 / 259.8 deaths (trace §5); the published `+2` and `+4` medians differ from
it only by the holiday transfer of §6.

### 5.6 Dependence between horizons

The four horizons come from one joint distribution, not four marginal fits. Spearman rank
correlations between the simulated `new cases` increments:

| | `+1` | `+2` | `+3` | `+4` |
|---|---|---|---|---|
| `+1` | 1.00 | 0.350 | 0.389 | 0.410 |
| `+2` | 0.350 | 1.00 | 0.432 | 0.562 |
| `+3` | 0.389 | 0.432 | 1.00 | 0.581 |
| `+4` | 0.410 | 0.562 | 0.581 | 1.00 |

Positive and moderate throughout: a path that starts high tends to stay high, because the level,
regime and growth draws are common to all four windows, while the per-window reporting shock and
counting noise are not. Note `+2`↔`+3` (0.432) is *lower* than `+3`↔`+4` (0.581): the Christmas
deferral acts between `+2` and `+3` and is a **transfer**, which lowers their correlation. Cases
and deaths within a window correlate at 0.805 / 0.845 / 0.877 / 0.901 — they share the sitrep
shock and the realised case count, and the correlation rises with the horizon because the common
level and ρ draws come to dominate the independent counting noise.

### 5.7 What the distribution says, in plain terms

| statement | probability |
|---|---|
| `+1` (8 d) cases below the naive persistence call of 517 | 0.511 |
| `+1` (8 d) deaths below the naive persistence call of 304 | 0.550 |
| `+2` (Christmas week) cases below 400 | 0.346 |
| `+4` week cases below 400 | 0.318 |
| `+4` week cases above 520 | 0.328 |
| `+4` week deaths above 300 | 0.344 |
| cumulative cases on 2027-01-10 above 14 500 | 0.972 |
| cumulative cases on 2027-01-10 above 15 000 | 0.604 |
| cumulative deaths on 2027-01-10 above 7 500 | 0.839 |
| cumulative deaths on 2027-01-10 above 8 000 | 0.111 |
| the four windows together adding fewer than 1 700 cases | 0.290 |

---

## 6. The holiday fortnight, priced

### 6.1 Which windows, and what the series knows about December

Two of the four windows contain a major public holiday (diag Q11):

| horizon | window | contains |
|---|---|---|
| `+1` | 2026-12-13 … 12-20 | — |
| `+2` | 2026-12-21 … 12-27 | **25 December** |
| `+3` | 2026-12-28 … 2027-01-03 | **1 January** |
| `+4` | 2027-01-04 … 01-10 | — |

The horizon dates 2026-12-27 and 2027-01-03 each fall **two days after** the holiday. **The series
begins 2026-05-14 and therefore contains no December and no end-of-year period at all**, so there
is no in-series base rate for what a holiday fortnight does to reporting tempo and none is
invented. The only in-series analogue is DRC's Independence Day, 30 June 2026: two of the four
days 2026-06-26…06-29 carry **no row at all** and 06-30 then prints **+73** against a ≈57/day
base. That is confounded with the gaps and is quoted as weak support for the **shape** — slow,
then catch up — not for the size.

### 6.2 The three knobs, all declared

| knob | value | what it does |
|---|---|---|
| `MISS_PROB_HOLIDAY` | **0.09** (vs 0.05) | P(the horizon Sunday itself carries no sitrep), for `+2` and `+3`. Because the metric is **cumulative**, a sitrep missed *inside* a window is absorbed by the next day's row and changes nothing; only a missing row **on** the horizon date truncates a window, and the missed day is then pushed into the following window. |
| `WIN_SHOCK_SD_HOLIDAY` | **0.095** (vs 0.075) | the per-window reporting shock for `+2` and `+3`. |
| `HOLIDAY_DEFER_MEAN` / `_SD` / `_CLIP` | **0.020 / 0.055 / [−0.08, +0.22]** | **new.** A per-path fraction of a holiday window's expected count transferred into the **next** window. The per-window shock is independent across windows, so the old block could make `+2` and `+3` both low at once but could not express the one thing a holiday actually does: slow confirmation now, catch up next week. The deferral is a **transfer** — it subtracts from one window and adds the same amount to the next — so it leaves the `+4` cumulative untouched on every path and only reshapes the middle. |

### 6.3 What they are worth, decomposed

The generator runs a **holiday-free counterfactual** — identical in every respect except that all
three knobs are switched off — so the reporting-tempo assumption can be separated from the
epidemiological central path (trace §7):

| horizon | holiday-free cases | shipped cases | shipped vs free | holiday-free deaths | shipped deaths | shipped vs free |
|---|---|---|---|---|---|---|
| `+1` | 514 | 514 | +0.0% | 297 | 297 | +0.0% |
| `+2` | 449 | **436** | **−2.9%** | 261 | **255** | **−2.3%** |
| `+3` | 447 | 446 | −0.2% | 261 | 261 | +0.0% |
| `+4` | 446 | **458** | **+2.7%** | 261 | **266** | **+1.9%** |

**This is the whole reason the published medians rise from `+2` to `+4` while the central case
rate falls.** Stripped of the holiday block, the central weekly path is flat and very slightly
declining: **449.8 / 449 / 447 / 446** cases and **259.9 / 261 / 261 / 261** deaths per 7 days.
`+3` is nearly unchanged because it both receives the Christmas deferral and hands on the New Year
one; `+4` is the receiving end of two transfers and defers nothing onward. The `+4` **cumulative**
is conserved to within rounding — holiday-free 15 085 cases / 7 691 deaths against the shipped
15 087 / 7 691 — which is the design property of a transfer and the check that it has not
smuggled in a level change.

The knobs also widen `+2` and `+3`: the 50% case width goes 27.4% → **30.3%** at `+2` and
33.3% → **36.5%** at `+3`, and the deaths width 29.9% → 31.8% and 35.2% → 37.5%, while `+1` and
`+4` are essentially untouched (20.6 → 20.4 and 38.8 → 39.5).

**No reader should take the rise in the medians from `+2` to `+4` as a forecast of accelerating
transmission.** It is a reporting-tempo assumption, declared in advance, with no in-series base
rate, and it is the first thing the next round should score.

---

## 7. Interventions, response and what could bend the curve in four weeks

Assessed, not assumed either way:

- **No licensed countermeasure exists for Bundibugyo virus that could bend a national *reported*
  curve inside four weeks.** This is a population-level fact carried forward from prior rounds'
  sourcing; nothing clinical, product-related or procedural is recorded here or used anywhere in
  the model.
- **The response is not visibly gaining ground in the surveillance indicators that the sitrep
  reports.** ECDC's 2026-12-10 update gives **69 of 178 health zones** affected — unchanged for a
  third consecutive update, which is the one indicator pointing toward containment of the
  *geographic* footprint — against **contact follow-up at 81.6%**, down from 85.1% two updates
  earlier and essentially flat on the week. "Community transmission is ongoing."
- **The one published assessment whose window overlaps this forecast's expects no rapid control.**
  CDC's scenario assessment (2026-11-02, indicators as of 2026-10-30) runs **through January
  2027**, puts Scenario C most likely with several indicators at Scenario B, places **no**
  indicator at Scenario A, and states that none of the indicators suggest rapid control.

**Consequence for the forecast.** No turning point is imposed. The central case rate is flat with
a shrunk negative drift that comes from the data, not from an assumed intervention effect; the
growth damping is **symmetric**, so a drawn rebound decays exactly as a drawn decline does and no
direction is privileged. A genuine, sharp decline inside the window is not excluded — it is in the
lower tail, which at `+4` reaches 272 cases (lo90), 41% below the median — it is simply not the
central call, and no evidence available at the cutoff supports making it one.

---

## 8. Calibration — why the intervals are this wide

### 8.1 The backtest at the shipped settings

22 origins, replayed at the live 3-day lag so each has a Saturday anchor and 8/7/7/7 windows;
78 fully observed horizons per metric (`numbers_backtest_2026-12-15.json` PART A):

| | bias (mean log) | relMAE | relWIS | cov50 | cov90 |
|---|---|---|---|---|---|
| cases | −0.027 | 0.172 | 0.475 | **0.590** | **0.910** |
| deaths | −0.022 | 0.222 | 0.588 | **0.474** | **0.897** |
| *nominal* | *0* | — | — | *0.50* | *0.90* |

By horizon, cases: cov50 0.476 / 0.700 / 0.684 / 0.500 and bias +0.003 / −0.002 / −0.047 / −0.069;
deaths: cov50 0.476 / 0.550 / 0.474 / 0.389 and bias +0.011 / +0.004 / −0.044 / −0.068. On the
**plateau subset** (origins from 2026-10-06, PART F) the picture inverts: cases bias **+0.015**,
cov50 0.933, relWIS 0.220; deaths bias **+0.074**, cov50 0.733, relWIS 0.290.

The reading: **at the current parameters the intervals are close to nominal over the whole
record, and conservative over the plateau.** The conservatism in the live scoring table of §3.2
(cov50 0.686 / 0.600) belongs to rounds shipped at older, wider settings; the current PARAMS
backtest at 0.590 / 0.474.

### 8.2 The ratio block, priced

PART B, all 22 origins and the plateau subset, deaths only:

| variant | all: bias | all: relWIS | all: cov50 | plateau: bias | plateau: relWIS |
|---|---|---|---|---|---|
| B0 — the 2026-12-08 settings | −0.0253 | 0.5810 | 0.474 | +0.0673 | 0.2914 |
| B1 — no drift at all | −0.0092 | 0.5670 | 0.513 | +0.0730 | 0.2877 |
| **B2 — shipped (keep 35% of β)** | **−0.0221** | **0.5877** | **0.474** | **+0.0738** | **0.2895** |
| B3 — keep 55% | −0.0297 | 0.6023 | 0.449 | +0.0739 | 0.2906 |
| B4 — keep 75% | −0.0371 | 0.6180 | 0.462 | +0.0745 | 0.2923 |
| B5 — no fit blend | −0.0224 | 0.5864 | 0.474 | +0.0687 | 0.2901 |
| B6 — fit blend 60% | −0.0220 | 0.5886 | 0.474 | +0.0761 | 0.2891 |
| B7 — fit blend 100% | −0.0216 | 0.5907 | 0.474 | +0.0815 | 0.2893 |
| B8 — no damping | −0.0249 | 0.5941 | 0.474 | +0.0739 | 0.2932 |

Three conclusions, stated plainly:

1. **The backtest cannot settle the drift, and says so the same way it did last round.** B1 (no
   drift) is best over all origins and worst over the plateau; keeping *more* than 35% is
   monotonically worse everywhere (B2 → B3 → B4). **Every scorable origin predates the ratio rise
   of §4.3**, so the backtest is being asked about a regime it has not seen. The drift is kept,
   because the trend evidence strengthened (t up to 3.07, bootstrap p = 0.0046) and because
   last round's drifted call was scored and **passed**; it stays shrunk to 35%, the level at which
   the backtest is indifferent.
2. **The fit blend is immaterial on the score and is chosen a priori.** B5 → B2 → B6 → B7 move
   relWIS by 0.004 and bias by 0.0008 over all origins: at every scorable origin the fitted level
   and the window blend agree to about 1%, exactly as they do live (0.57075 against 0.57901), so
   there is nothing to choose. 0.40 is chosen on the §4.4 argument about the oscillation, not on
   the backtest, and it moves ρ₀ by **0.6%** — about 1.5 deaths a week. **It is not where this
   round's uncertainty lives.** Note that `RHO_FIT_MIN_WEEKS = 18` is what makes this table
   readable: without the guard, B7 scored −0.1164 over all origins because the fit fires at
   July–August origins with 8–11 weeks of history.
3. **Damping earns its place**: B8 (no damping) is worse on relWIS both overall and on the
   plateau.

### 8.3 The width block is held, and that is a decision

PART C sweeps the core spread block (`LEVEL_LOGSD`, `REGIME_SHIFT_SD`, `WIN_SHOCK_SD`, `RW_SD`)
against the drift block (`GROWTH_SD`):

| core × | cases relWIS | cases cov50 | cases cov90 | deaths relWIS | deaths cov50 | deaths cov90 |
|---|---|---|---|---|---|---|
| 0.80 | 0.4734 | 0.538 | 0.885 | 0.5881 | 0.474 | 0.885 |
| 0.90 | 0.4739 | 0.564 | 0.910 | 0.5877 | 0.474 | 0.885 |
| **1.00 (shipped)** | **0.4752** | **0.590** | **0.910** | **0.5877** | **0.474** | **0.897** |
| 1.15 | 0.4772 | 0.590 | 0.910 | 0.5883 | 0.474 | 0.910 |

The grid's preference is worth **1% of relWIS** for cases and nothing at all for deaths — inside
its own noise. PART C2 (the deaths-only grid over `RHO_LEVEL_LOGSD` × `RHO_SLOPE_SD`) moves
relWIS by 0.001 across the whole grid: the backtest is **indifferent** to those two parameters,
which is why they are set from the measured se of the fitted level (§3.3) rather than swept.

The core block is therefore **held**, and three reasons are recorded so the choice is visible:

- **(a)** Two of the four windows contain a major public holiday and the series contains **no
  December at all**. There is no base rate for what that does to a reporting tempo. This is the
  worst possible round in which to narrow.
- **(b)** The anchor day is a downside outlier and the last two days sit at the 9.2nd and 5.2nd
  percentiles of their own trailing base (§4.5). Either the level is genuinely stepping down or
  those two days rebound; the interval has to hold both.
- **(c)** 90% coverage is 0.910 (cases) and 0.897 (deaths) in the backtest and 0.957 in the live
  record — the tails are not absurd. It is the middle that is wide on the plateau, and the middle
  is where a holiday fortnight is most likely to surprise.

**The honest counter-argument, recorded:** over the 30 plateau-origin horizons of §3.2 the case
intervals contained the observation 30 times out of 30 at a nominal 50%, with a realised log-error
sd of 0.061 at `+1` against a shipped `+1` half-50%-width of about 0.105 in logs. If the holiday
fortnight passes without incident, **the next round is the right place to cut the case width**,
and it should.

### 8.4 How the width changes across horizons

50% and 90% interval widths as a percentage of the median:

| | `+1` | `+2` | `+3` | `+4` |
|---|---|---|---|---|
| cases, 50% | 20.4 | 30.3 | 36.5 | 39.5 |
| cases, 90% | 53.1 | 80.0 | 98.7 | 110.3 |
| deaths, 50% | 22.9 | 31.8 | 37.5 | 41.4 |
| deaths, 90% | 58.9 | 83.5 | 101.5 | 114.7 |

Four things drive the widening, and they are separable:

1. **Accumulating drift.** The growth draw compounds over the window midpoint, damped at
   0.85/week, so its contribution grows with the **damped** elapsed time — 3.8 / 10.1 / 15.0 /
   19.2 days at the four midpoints, against 4.0 / 11.5 / 18.5 / 25.5 undamped. The ρ slope draw
   does the same for deaths at the harder 0.70/week damping (0.52 / 1.24 / 1.71 / 2.04 weeks).
2. **The random walk** adds √t.
3. **The holiday knobs** add ≈ 3 percentage points of 50% width at `+2` and `+3` specifically
   (§6.3) — which is why `+2`'s jump from `+1` (20.4 → 30.3) is larger than `+3`'s from `+2`.
4. **Counting noise shrinks relatively**, partly offsetting 1–3: at `+1` the 8-day window carries
   more counting variance per unit of mean than a 7-day one, which is why `+1` is not simply 8/7
   of a weekly width.

**Deaths are wider than cases at every horizon** (+2.5, +1.5, +1.0, +1.9 points of 50% width),
because the deaths path carries the case uncertainty *plus* the ρ level, ρ slope and ρ window
noise, and because `K_DAY_DEATHS` (37) is now close to `K_DAY_CASES` (34) where it used to be far
above it.

### 8.5 The naive baseline, scored head to head

PART D, identical origins and identical scorable windows, the "last 7 daily increments × window
length" baseline the medRxiv rolling-origin paper found hard to beat:

| | naive relMAE | shipped relMAE | naive bias |
|---|---|---|---|
| cases, all origins | 0.1551 | 0.1720 | −0.002 |
| deaths, all origins | 0.1962 | 0.2224 | +0.005 |
| cases, plateau | 0.0673 | 0.0611 | — |
| deaths, plateau | 0.1162 | 0.0965 | — |

**The naive baseline still beats the shipped point forecast over the whole record and loses to it
over the plateau.** That is the same verdict as the published evaluation and it is recorded rather
than explained away: the shipped procedure's value is in its intervals and in its ratio
machinery, not in its point accuracy over a regime change. On the plateau — the regime the live
forecast is actually in — it wins on both metrics, by 9% (cases) and 17% (deaths).

---

## 9. Internal consistency of `new` and `cumulative`

Both come from **one joint predictive distribution**: on every path, `cumulative` = anchor +
cumsum(`new`), and the CSV reports the **marginal quantiles** of each. Three consequences, all
checked by the validator:

- At `+1` there is only one increment, so **each cumulative quantile is exactly anchor + the
  matching `new` quantile** — 13 210 + 398 = 13 608 (lo90), 13 210 + 514 = 13 724 (median),
  13 210 + 671 = 13 881 (hi90); deaths 6 598 + 224 = 6 822, + 297 = 6 895, + 399 = 6 997.
- At `+2..+4` **quantiles do not add**. The `+2` cumulative median is 14 166, while anchor + the
  `+1` and `+2` `new` medians is 13 210 + 514 + 436 = 14 160. The gap is the diversification of
  two imperfectly correlated increments and it is correct, not a rounding error.
- Cumulative quantiles are **≥ the anchor and non-decreasing across horizons** at every one of the
  19 levels, because `new` is non-negative on every path.

---

## 10. Key assumptions, and where the data are too thin

1. **The plateau continues.** Six weeks of flat weekly case counts and twelve trend readings with
   |t| < 1.9 support it; no published source contradicts it; CDC expects no rapid control. But a
   plateau is a *state*, not a *mechanism*, and the series gives no information about how long it
   will last. This is the forecast's largest single assumption.
2. **ρ is near 0.576 and drifting up slowly.** The level is a compromise between a 95th-percentile
   two-week burst and a long-window reading 6% below it. **This remains the judgment call most
   likely to be wrong, and it is now wrong in both possible directions**: if the oscillation
   dominates, deaths print below the median (the R5 mean-reversion model says 0.545, which would
   put the `+1` deaths at ≈ 281 against a median of 297); if the drift dominates, they print
   above (the 14-day window says 0.608, which would give ≈ 313). The 50% band at `+1`,
   [265, 333], covers both.
3. **The anchor dip does not rebound.** §4.5 measures it three ways and finds nothing worth
   applying, but **no plateau origin has ever shown a deaths dip as deep as this one**, so the
   relevant base rate is empty and the decision rests on a near-zero correlation. If the dip is
   the start of a genuine step down, the whole forecast is high by a few percent.
4. **The holiday fortnight.** Three declared knobs with **no in-series base rate whatsoever** —
   the series contains no December. The transfer shifts about 3% between windows and widens `+2`
   and `+3` by about 3 points of 50% width. The `+4` cumulative is unaffected by design. This is
   the thinnest evidence in the round and it is the first thing the next round should score.
5. **`+4` is the weakest row.** 29 days from the anchor, beyond the 21-day horizon the published
   rolling-origin evaluation recommends as the longest routine operational one, and the receiving
   end of two reporting-tempo transfers. Its backtest cov50 is 0.500 (cases) and 0.389 (deaths)
   with a bias of −0.069 and −0.068 — the horizon where the procedure is furthest from nominal,
   and the only one where deaths coverage falls materially below 0.50.
6. **No December, no second outbreak-year, no holiday base rate, and 18 weekly ρ ratios.** Every
   statistic in §4 is computed on a single 213-day series from a single reporting system. The
   t-statistics in §4.3 are quoted as what they are — OLS on 16 overlapping-free weekly points
   with no correction for the series' own autocorrelation — and the bootstrap of evidence R is
   what the drift claim actually rests on.
7. **Reported ≠ true.** ECDC and CDC both state the outbreak is larger than reported, and CDC
   warns that stabilization in reported cases may not reflect a true decline. **This file
   forecasts the reported series and nothing else.** No under-ascertainment correction is applied,
   and none should be read into these numbers.

---

## 11. Self-check

| condition | result |
|---|---|
| `forecast_date` = 2026-12-15, `country` = DRC on all rows | ✔ |
| `anchor_date` = 2026-12-12 derived from the series, a Saturday | ✔ |
| anchors: cases 13 210, deaths 6 598 | ✔ |
| horizons are the first four Sundays strictly after 2026-12-15 | ✔ |
| `days_from_anchor` = 8, 15, 22, 29 | ✔ |
| `new` covers 8 days at `+1` and 7 days at `+2..+4` | ✔ |
| header matches the specification exactly | ✔ |
| 16 rows (2 metrics × 2 types × 4 horizons), no duplicates | ✔ |
| every value a non-negative integer | ✔ |
| ladders ascending lo90 ≤ … ≤ median ≤ … ≤ hi90 on all 16 rows | ✔ |
| cumulative ≥ anchor at every quantile | ✔ |
| cumulative non-decreasing across horizons at every quantile | ✔ |
| `+1` cumulative = anchor + `+1` new at **every** quantile | ✔ |
| every CSV value produced by code, none typed by hand | ✔ |
| every current-outbreak figure traces to `data/processed/DRC_numerical_data_daily.csv` | ✔ |
| every web input cited with URL and retrieval date | ✔ |
| nothing operational, biological, clinical or laboratory-related anywhere | ✔ |

`numbers_validate_2026-12-15.py`: **250 checks, 0 failures.**
