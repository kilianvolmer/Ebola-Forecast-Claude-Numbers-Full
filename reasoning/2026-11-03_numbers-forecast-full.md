# DRC — reported confirmed case & death numbers forecast
## Round 2026-11-03 (2026 Bundibugyo virus disease outbreak)

**Scope.** This file forecasts **reported confirmed counts only** — what the DRC national INSP
sitrep series prints on each horizon date. It is not a forecast of infections, of
under-ascertainment, of curve-shape change, or of spillover. Nothing operational, biological,
clinical or laboratory-related is used or recorded anywhere in this round.

| | |
|---|---|
| `forecast_date` | **2026-11-03** |
| Information cutoff | **2026-11-03 00:00 UTC** |
| `anchor_date` | **2026-10-31** |
| anchor, confirmed cases | **10 467** |
| anchor, confirmed deaths | **5 103** |
| horizons `+1..+4` | 2026-11-08, 2026-11-15, 2026-11-22, 2026-11-29 |
| `days_from_anchor` | 8, 15, 22, 29 |
| window lengths | **8 d** (bridging), then 7 d, 7 d, 7 d |
| CSV | `forecasts/numbers/2026-11-03_full.csv` (16 rows) |

**Headline.** The reported case curve is on a **plateau at roughly 490–510 confirmed cases a
week** and the reported death curve at roughly **255–285 a week**. Nothing in the series supports
imposing a turning point in either direction inside this window, so the central path is close to
flat, with a very slight decline (weekly ×0.994) carried over from the fitted trend.

---

## 1. Sources

### 1.1 In-repo — the only source of current-outbreak figures

| File | Use |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | **The reference series.** 163 DRC rows, 2026-05-14 → 2026-10-31. Columns used: `national_cumulative_confirmed_cases`, `national_cumulative_confirmed_deaths`; `national_cumulative_recovered_cases` is used only for the outcome-balance diagnostic in §4.4. |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance: the series is assembled from the INRB-UMIE/BDBV2026-Data GitHub repository (`insp_sitrep/processed/…__daily.csv`). The metadata's `latest_date` fields read 2026-10-29, i.e. the metadata was written one refresh before the CSV; the CSV itself carries 2026-10-30 and 2026-10-31 and is what is used. |
| `forecasts/numbers/*_full.csv` (14 prior rounds, newest 2026-10-27) | Backtested in §3. |
| `reasoning/2026-10-27_numbers-forecast-full.md` | The prior round, as a prior and not a template. Its model architecture is carried forward; **every parameter was re-estimated from the current data and two were changed** (§4.5). |

**Anchor derivation.** The latest date on or before the cutoff with either cumulative series
reported is **2026-10-31** (cases 10 467, deaths 5 103). `2026-10-30` carries a **blank deaths
cell** with cases reported (10 414); the next reported deaths value, 5 103 on 2026-10-31, is
therefore a **two-day increment of +77**, i.e. 38.5/day — squarely in line with the surrounding
days and *not* a backlog dump. All gap-aware rates in this round divide by the true span, so the
blank is handled rather than ignored. The anchor for deaths is the last *reported* value,
2026-10-31, as the specification requires.

### 1.2 Web — qualitative, programme and methodological context only, never a count this forecast depends on

| Source | Published / retrieved | What it contributed |
|---|---|---|
| [ECDC — Updates for Ebola disease outbreak caused by Bundibugyo virus, Multi-country, 2026 (event 2026-EIP-00026)](https://www.ecdc.europa.eu/en/public-health-events/2026-EIP-00026) | updates through 2026-10-30; retrieved 2026-11-03 | **Independent confirmation of the in-repo series.** ECDC's update table, read against its parenthetical data-cutoff date, reproduces the series exactly: data to 26 Oct → 10 141 / 4 928; to 27 Oct → 10 193 / 4 960; to 28 Oct → 10 274 / 4 992. All three match the in-repo rows for those dates. 8 provinces affected; "community transmission is ongoing". **No disagreement found this round.** ECDC's latest update is dated 2026-10-30, so the series' last three days (10-29, 10-30, 10-31) are not yet independently corroborated — see the caveat in §9. |
| [UKHSA — Outbreaks under monitoring, week 43 (week ending 25 October 2026)](https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-43-week-ending-25-october-2026) | published 2026-10-29 (the most recent edition at the cutoff; no week 44 exists yet) | **10 060 confirmed cases / 4 887 confirmed deaths as of 2026-10-25 — identical to the in-repo row**, and the stated weekly increase of **+508 cases / +285 deaths** is exactly the in-repo Sunday-week total for the week ending 2026-10-25. Also exact: "between 6 and 20 October, **482 deaths** were reported" = in-repo 4 687 − 4 205 = 482. **66 health zones across 8 provinces.** Province totals used in §4.4: **Ituri 7 211 / 3 370, North Kivu 2 309 / 1 293, Haut-Uélé 436 / 190.** Qualitative trend: a "**high and fluctuating incidence pattern nationally**", attributed to heterogeneous transmission across provinces; **307 of those 482 deaths (64%) were community deaths**, with "challenges in early case detection and timely access to appropriate care". **No numerical disagreement this round** (last round's week-42 edition had a +468 vs +486 weekly-case discrepancy; the week-43 edition agrees with the series exactly). |
| [UKHSA — week 42 (week ending 16 October 2026)](https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-42-week-ending-16-october-2026) and [week 41 (week ending 11 October 2026)](https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-41-week-ending-11-october-2026) | published 2026-10-22 and 2026-10-15 | Province totals for the two preceding weeks, giving the three-point provincial decomposition in §4.4. Both editions' national totals match the in-repo rows for 2026-10-18 and 2026-10-11 exactly (checked in code, diag2 M). Ituri described as showing "a general decrease in the number of newly reported cases"; transmission persisting in North Kivu and Haut-Uélé. |
| [medRxiv 10.64898/2026.07.28.26359159 — "How Predictable Was the 2026 Bundibugyo Virus Disease Outbreak? A Rolling-Origin Evaluation of Short-Term Forecast Models"](https://www.medrxiv.org/content/10.64898/2026.07.28.26359159v1.full) | posted 2026-07-30 | **Methodology only**, carried forward from prior rounds. 55 rolling origins; the naive "mean of the last seven daily increments" baseline had the best or near-best point accuracy for cases at every horizon; the saturating **Gompertz model was excluded for the worst interval coverage of all candidates** (25.9–34.1% against 80% nominal); un-recalibrated 80% intervals decayed to 66.7 / 41.0 / 29.0% coverage at 7 / 14 / 21 days. The authors recommend **21 days as the longest routine operational horizon** and did not evaluate 28 — our `+4` is 29 days, which is why §8 flags it as the weakest row. |
| [CDC MMWR 75(22) — "Modeled Scenario Projections for the Ebola Disease Outbreak Caused by Bundibugyo Virus, 2026"](https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm) | published 2026-06-11 | The existing published scenario analysis for this outbreak, consulted for context on what other forecasts assumed. Its most optimistic scenarios have been overtaken by the realised trajectory. **No parameter is taken from it**; it is cited to record that no published scenario set is a better anchor for *reported counts* than the series itself. |
| ECDC event page [2026-EIP-00026 / 2026-10-26](https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-10-26) and GNA/Xinhua (2026-10-09), **both as quoted in this repository's own 2026-10-27 and 2026-10-13 reasoning files** — carried forward, not re-fetched this round | as dated | Two qualitative facts used in §6 and §9 and nowhere else: ECDC's statement that **87.1% of identified case contacts were under follow-up** in October against **79.9% in September**, and that the DRC confirmed data are "under continuous review and harmonisation" with the outbreak "likely larger than currently reported"; and that **7 775 health and frontline workers had been vaccinated under compassionate use as of 2026-10-07**, plus 848 under a research protocol suspended for supply shortages. **No count in this forecast depends on either.** |
| [ITV News](https://www.itv.com/news/2026-08-28/dr-congo-begins-vaccinations-to-fight-fastest-growing-ebola-outbreak) (2026-08-28), [Africanews](https://www.africanews.com/amp/2026/08/30/drc-launches-ebola-vaccination-campaign-as-outbreak-continues-to-spread/) (2026-08-30), [Anadolu](https://www.aa.com.tr/en/africa/doctors-without-borders-launches-ebola-vaccination-study-in-dr-congo/4062018) (2026-09-19) | as dated | Population-level programme status used in §6: the DRC campaign launched 2026-08-27 in Kisangani using a product licensed against the *Zaire* species, **not** against Bundibugyo; 70 000 doses allocated, 50 000 earmarked for frontline and health workers under compassionate use; an MSF study following 20 000 frontline workers. **There is no licensed vaccine and no specific licensed treatment for Bundibugyo virus disease.** |

Nothing operational, biological or clinical was read, retained or used from any of these sources.
Where a page mixed response detail with epidemiological summary, only the population-level
summary was taken.

### 1.3 Code — all under `reasoning/code/`, all executed

| Script | Role |
|---|---|
| `numbers_evidence_2026-11-03.py` | First-pass evidence: anchor, weekly increments on both grids, log-linear fits, dispersion, lagged death:case ratios, and the pro-rated backtest of the 2026-10-27 round. → `numbers_evidence_2026-11-03.json` |
| `numbers_diag_2026-11-03.py` | Diagnostics A–H: trailing-window rates for W = 5…28, ratio by window, weekday profile, true-Sunday weekly totals, interval-censored quasi-Poisson growth fits, dispersion, bulk-dump scan, reporting-gap census. → `numbers_diag_2026-11-03.json` |
| `numbers_diag2_2026-11-03.py` | Round-specific checks I–M: lag-1 autocorrelation, the "is the last reported day low?" test, the two-Sunday effect in the 8-day bridging window, ratio trend and detrended log-sd, provincial decomposition. → `numbers_diag2_2026-11-03.json` |
| `numbers_diag3_2026-11-03.py` | Check N: the outcome balance (cases vs deaths vs recoveries) that decides whether the recent death step-up should be extrapolated. → `numbers_diag3_2026-11-03.json` |
| `numbers_model_2026-11-03.py` | **The model.** The named `PARAMS` block, the estimator `estimate()` and the Monte Carlo `simulate()`. Imported unchanged by the generator, the backtest, the sweep and the window check, so everything scored below is exactly the procedure that ships. |
| `numbers_backtest_2026-11-03.py` | Rolling-origin backtest at **16** historical pseudo-forecast dates (2026-07-14 → 2026-10-27), replaying the whole procedure. PARTS A–D, R. → `numbers_backtest_2026-11-03.json` |
| `numbers_sweep_2026-11-03.py` | The same sweeps **split by regime** into July–August decline origins and September–October plateau origins. → `numbers_sweep_2026-11-03.json` |
| `numbers_windowcheck_2026-11-03.py` | Prices **26 one-parameter-at-a-time variants** against the shipped answer (§7). → `numbers_windowcheck_2026-11-03.json` |
| `numbers_priorcheck_2026-11-03.py` | Scores all 14 prior rounds of this task against what the series now reports. → `numbers_priorcheck_2026-11-03.json` |
| `numbers_forecast_2026-11-03.py` | **The generator.** Writes the shipped CSV and `numbers_params_2026-11-03.json`, and prints the trace tables of §7. |
| `numbers_validate_2026-11-03.py` | Independent self-check: re-derives the anchor and horizons from the series and tests every specification condition on the CSV. **1 129 checks, 0 failures.** |

**No value in the CSV was typed by hand.** Every figure is a marginal quantile of the simulated
joint distribution, written by the generator. Run with `python3.13` (the environment's default
`python3` is 3.11 without numpy; 3.13 has numpy 2.5.3). The generator is deterministic:
re-running it reproduces the CSV byte-for-byte (verified by md5sum).

---

## 2. Frame

- `forecast_date` = **2026-11-03**; information cutoff **2026-11-03 00:00 UTC**. Only the series
  rows dated on or before the cutoff are loaded (`load_series(cutoff)`), and every web source
  cited was published before it.
- Country = **DRC** only. Rounds up to 2026-09-22 also published Uganda rows; this round, like the
  five before it, is DRC-only and has exactly 16 rows.
- `anchor_date` = **2026-10-31**, the latest date on or before the cutoff on which the series
  reports either cumulative metric. Anchors: **cases 10 467, deaths 5 103**.
- Horizons are the first four Sundays **strictly after** 2026-11-03: 11-08, 11-15, 11-22, 11-29.
  2026-10-31 is a **Saturday**, so `days_from_anchor` = 8, 15, 22, 29.
- `new` at `+1` covers **2026-11-01 … 2026-11-08 inclusive = 8 days** — a day longer than a week.
  `new` at `+2..+4` covers the 7 days ending on the horizon date. `cumulative` is the reported
  cumulative count on the horizon date.

The validator re-derives all of the above from the CSV and the series independently of the model
module, and confirms them.

---

## 3. The prior rounds, scored

### 3.1 The 2026-10-27 round (`numbers_priorcheck_2026-11-03.py`)

Its `+1` horizon was **2026-11-01**, one day past the end of the current series, so it is scored
**pro-rated to the 7 of its 8 days that are now observed** (its anchor was 2026-10-24):

| | observed | pro-rated median | obs / median | in 50%? | in 90%? |
|---|---|---|---|---|---|
| cases, new | **503** | 490.9 | **1.025** | yes | yes |
| cases, cumulative | **10 467** | 10 454.9 | **1.001** | yes | yes |
| deaths, new | **262** | 259.9 | **1.008** | yes | yes |
| deaths, cumulative | **5 103** | 5 100.9 | **1.000** | yes | yes |

That is the most accurate round in the record: both `new` medians landed within 2.5%, and both
cumulative medians within 0.1%. **Nothing in it needs correcting**, which is why this round keeps
its architecture and changes only what the new data moved (§4.5).

### 3.2 All 14 prior rounds

`new`, observed ÷ published median (DRC rows only — the Uganda rows of the early rounds are
excluded, which is a bug this round's scorer fixes):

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
2026-10-06     1.132   1.149   1.212       -      1.136   1.094   1.432       -
2026-10-13     1.106   1.112       -       -      1.068   1.301       -       -
2026-10-20     1.039       -       -       -      1.239       -       -       -
2026-10-27     1.025       -       -       -      1.008       -       -       -
```

Pooled: cases/new bias −0.019, cov50 0.53, cov90 0.94; deaths/new bias −0.038, cov50 0.51,
cov90 0.94 (nominal 0.50 / 0.90). **Over the whole record the task has been well calibrated.**

But the **last six rounds under-predicted systematically** — mean obs/median 1.21 (cases) and
1.25 (deaths) — because they were anchored across the late-September trough and missed the
October re-acceleration. The 2026-09-29 round, anchored at the trough, is the worst
(obs/median up to 2.04 and 2.32). The under-call then shrank monotonically: 1.13 → 1.11 → 1.04 →
1.03 for cases.

**What I changed as a result.** Nothing *ad hoc*. The right question is whether the *current*
procedure inherits that bias, and the rolling-origin backtest answers it directly: replaying
**this round's** procedure over the **same 16 origins** gives cases/new bias **−0.012** and
deaths/new bias **+0.002** (§5). The historical under-calls came from the earlier rounds' own
settings, not from the architecture, so no corrective nudge is applied. What the episode *did*
change is the growth knob: it is the plateau-regime evidence (§5.2) that moved
`GROWTH_PERSISTENCE_WEIGHT` from 0.50 to 0.65, and that change is in the direction that would
have reduced those under-calls.

---

## 4. What the series says

### 4.1 Cases: a plateau, and this time the windows agree

Weekly increments on the **anchor-aligned (Saturday)** grid, newest first:

```
503   509   477   434   477   395   472   596   563   527   569   651
10-31 10-24 10-17 10-10 10-03 09-26 09-19 09-12 09-05 08-29 08-22 08-15
```

and on the **true-Sunday** grid the horizons live on:

```
508   486   463   487   383   475   572   586   516
10-25 10-18 10-11 10-04 09-27 09-20 09-13 09-06 08-30
```

Both read the same way: a decline through August into a late-September trough (383–395), an
October recovery to ~460–510, and then **two essentially flat weeks** (509 → 503 on the Saturday
grid; 486 → 508 on the Sunday grid).

The trailing-window mean daily case rate is **remarkably stable across window length** (diag A):

| W | 5 | 6 | 7 | 8 | 10 | 14 | 18 | 21 | 24 | 28 |
|---|---|---|---|---|---|---|---|---|---|---|
| cases/day | 65.2 | 67.8 | **71.9** | 73.9 | 70.2 | 72.3 | 69.7 | 70.9 | 69.6 | 68.7 |

From W = 10 to W = 28 the spread is 68.7–72.3, under 5%. **This is the key difference from last
round**, where the 7-day window read 72.7 against 67.6–70.4 everywhere else because a low/high
reporting pair (2026-10-17 +40, 2026-10-18 +97) was split by the window edge. That artefact is
gone, so the 7-day window is restored to a normal weight (§4.5).

### 4.2 Growth: flat, and the windows disagree in sign

Interval-censored quasi-Poisson fits of log(daily rate) over the last W days (diag E):

| W | 10 | 14 | 21 | 28 | 42 | 56 |
|---|---|---|---|---|---|---|
| cases, r/day | −0.00777 | −0.01546 | −0.00392 | **+0.00363** | **+0.00552** | −0.00100 |
| weekly factor | ×0.947 | ×0.897 | ×0.973 | ×1.026 | ×1.039 | ×0.993 |
| deaths, r/day | −0.00762 | −0.01189 | +0.00543 | +0.00761 | +0.00842 | +0.00044 |

Short windows say mildly down, medium windows mildly up, the longest flat. **Disagreement in sign
across window length is the signature of a plateau**, and it is why the growth estimator spans
six windows and is then shrunk hard toward zero rather than trusting any one of them. The fits'
quasi-Poisson dispersion φ is 3.0–4.2 for cases and 0.7–1.9 for deaths, which is also what sets
the counting-noise parameters.

### 4.3 Reporting artefacts checked, and what each one did to the model

- **Right-truncation / revisions: none.** The implied anchor of each of the last five rounds
  (computed as its `+1` cumulative median minus its `+1` new median) equals the current series
  value at that date *exactly* in all five cases (9 964/4 841, 9 552/4 602, 8 978/4 336,
  8 442/4 080, 8 067/3 901). This cumulative sitrep series is **never revised**, so there is no
  right-truncation to correct.
- **Lag-1 autocorrelation of daily increments is POSITIVE, not negative** (diag I): +0.11 / +0.19
  / +0.23 for cases over 28 / 56 / 84 days; +0.18 / +0.16 / +0.36 for deaths. A low day is *not*
  systematically followed by a catch-up high day over the recent window, so the last few soft days
  carry some signal rather than being pure reporting wobble.
- **Are the last days low?** (diag J) Over 90 days, a day's increment averages 0.994 of the prior
  7-day mean (sd 0.216). The last three days read 1.059 / 0.824 / **0.690** — a mean of 0.858.
  The anchor day is −1.4 sd, not extreme, but combined with the positive autocorrelation it is
  mild evidence of softening. This is **exactly what the negative `r_fit` picks up**, and the
  0.65 shrinkage is what keeps it from being extrapolated too hard.
- **The two-Sunday effect in the 8-day bridging window** (diag K). `+1` runs Sunday 11-01 →
  Sunday 11-08 and so contains **two Sundays**; a weekday effect would not cancel there as it does
  in a 7-day window. Measured over 56 days, Sunday reads ×1.063 (cases) and ×1.128 (deaths), which
  would make the 8-day window ×1.152 / ×1.161 of a week rather than the naive ×1.1429. **But the
  measured weekday relatives have spread sd ≈ 0.063 (cases) and 0.064 (deaths) against per-cell
  sampling se of ≈ 0.081 and 0.073 — i.e. there is no detectable weekday signal at all.** They are
  therefore shrunk to a quarter of the measured deviation (`WEEKDAY_SHRINK = 0.25`); the residual
  moves the `+1` median by **+0.4% (cases) and +1.0% (deaths)** against switching it off entirely
  (§7). The honest reading is that `+1` is 8/7 of a week and little else.
- **Bulk reclassification: one event in the record** (diag G), 2026-07-22 (+369 cases in a day
  against a 54/day trailing mean). **101 dump-free days have followed**, and the suspected-case
  columns have been blank since 2026-08-04, so the hazard is set low (0.0035/day) but not zero.
- **Reporting gaps** (diag H). Sundays carry a report on 23 of 24 occasions and on **12 of the
  last 12**. Two of the last 30 days are unreported for both metrics (2026-10-07, -10-08) and
  **one more for deaths only** (2026-10-30). The deaths-only blank is a mechanism the previous
  rounds did not carry, and it gets its own parameter this round.

### 4.4 Deaths: the step-up is an oscillation, not a trend — and here is why that matters

Reported deaths stepped up in the second half of October: weekly deaths went 213 → 222 → 225 →
**280** → **262** on the Saturday grid, while weekly cases over the same span went 477 → 434 →
477 → 509 → 503. The ratio therefore rose, and it rises monotonically as the measurement window
shortens *this* far: 14-day blocks ending at the anchor read

```
0.536   0.491   0.476   0.491   0.489   0.559
10-31   10-17   10-03   09-19   09-05   08-22
```

**The current 0.536 is high — but a 0.559 block sits in the same record ten weeks back.** On
28-day blocks the readings are 0.514 / 0.484 / 0.526 / 0.531, mean 0.514, and the current block
is right at that mean. The Sunday-grid slope of log(ratio) is +0.050/week over the last 4 weeks
but **+0.011 over 8 weeks and +0.003 over 9**. This is an oscillation with a period of roughly
6–10 weeks, not a trend.

The decisive diagnostic is the **outcome balance** (diag N). If outcome *timing* had shifted —
deaths resolving sooner relative to case reporting — the ratio would be on a genuine upward ramp.
It has not. The resolution deficit (new cases minus new deaths minus new recoveries, i.e. the
growth of the unresolved pool) is **+17.4% / +17.6% / +17.1% of new cases over the last 14 / 28 /
56 days** — near-constant. The unresolved pool is growing in fixed proportion to incidence, so
there is no mechanical reason for the reported ratio to keep climbing.

Two further checks point the same way. Lagging the case series by 0–14 days barely moves the
pooled ratio over 56 days (0.4875–0.4991), so the lag is weakly identified and is left at 1 day.
And the provincial decomposition from the three UKHSA editions explains *where* the October death
step came from:

| week | Ituri | North Kivu | Haut-Uélé | other 5 | national |
|---|---|---|---|---|---|
| 10-11 → 10-18 | +265 c / +118 d | +173 c / +84 d | +32 c / +15 d | +16 c / +4 d | +486 c / +221 d |
| 10-18 → 10-25 | +251 c / **+153 d** | **+225 c** / +117 d | +21 c / +13 d | +11 c / +2 d | +508 c / +285 d |

Ituri's reported **deaths rose 30% while its cases fell 5%** — a reporting/ascertainment
signature rather than an epidemiological one, consistent with UKHSA's note that **307 of the 482
deaths reported 6–20 October (64%) were community deaths**, which are confirmed late and in
batches. Meanwhile North Kivu's cases grew 30% in a week and now supply ~44% of national
incidence while Ituri slowly declines — which is precisely how a national plateau can be
composed of two provinces moving in opposite directions, and why the national curve is described
by UKHSA as "high and fluctuating".

**Conclusion carried into the model:** centre the ratio between the recent and the long-run
readings rather than chasing the short windows, impose **no drift** in either direction, and
carry the ambiguity as per-path *slope* uncertainty wide enough to bracket both outcomes.

### 4.5 What changed from the 2026-10-27 round, and why

| Parameter | Last round | This round | Why |
|---|---|---|---|
| `LEVEL_WEIGHTS` | `{7:.20, 10:.30, 14:.30, 21:.20}` | **`{7:.20, 10:.20, 14:.20, 21:.20, 28:.20}`** | The 0.20 weight on 7 d was a response to a reporting-pair artefact at the 2026-10-24 anchor that **no longer exists** (§4.1). Rather than hand-pick new weights, the backtest chose: **equal weights over five windows** beat every hand-weighted set on both regimes and both criteria (§5.3). This removes four hand-set knobs. |
| `GROWTH_PERSISTENCE_WEIGHT` | 0.50 | **0.65** | The two criteria that disagreed last round now **agree** (§5.2). |
| `RHO_WEIGHTS` | `{7:.35, 10:.30, 14:.25, 21:.10}` (short-leaning) | **`{7:.25, 14:.25, 28:.30, 56:.20}`** (straddling) | §4.4: the ratio oscillates rather than trends, and we are at an oscillation peak. |
| `RHO_SLOPE_SD` | 0.020/wk | **0.025**/wk | Widened to bracket both reversion to 0.499 and persistence of 0.536. |
| `RHO_EPS_SD` | 0.045 | **0.030** | Measured ratio noise is 0.068–0.090; NegBin counting noise at `K_DAY_DEATHS = 70` already supplies ≈0.076, so only a small independent term is identified. |
| `K_DAY_DEATHS` | 60 | **70** | Measured: ∞ / 141 / 71.6 / 70.8 over 14 / 21 / 28 / 35 days. Deaths are *less* over-dispersed than last round. |
| `LEVEL_LOGSD` | 0.075 | **0.070** | The five window estimators now span −3.4% … +1.9% about L0 rather than −3% … +4%. |
| `DUMP_HAZARD` | 0.0040 | **0.0035** | Seven more dump-free days. |
| `WEEKDAY_SHRINK` | (absent) | **0.25** | New: the `+1` window has two Sundays, so the question had to be asked. The answer is that it barely matters. |
| `DEATH_ONLY_MISS_PROB` | (absent) | **0.035** | New: 2026-10-30 is a deaths-only blank, the 1 such day in 171. |

---

## 5. Method, and every judgment call in it

A Monte Carlo over the four reported increments, **200 000 paths, seed 20261103**
(`numbers_model_2026-11-03.py` + `numbers_forecast_2026-11-03.py`). Every parameter is a named
entry in `PARAMS` with its evidence beside it, echoed to `numbers_params_2026-11-03.json`.

### 5.1 Central level, growth and death ratio — the arithmetic

**Growth.** `r_fit` is the weighted mean of the six quasi-Poisson fits of §4.2:

```
r_fit = 0.10(-0.0077708) + 0.15(-0.0154575) + 0.20(-0.0039201)
      + 0.25(+0.0036266) + 0.15(+0.0055214) + 0.15(-0.0009955)
      = -0.000777080 - 0.002318631 - 0.000784019
        + 0.000906651 + 0.000828204 - 0.000149328
      = -0.002294203 /day            (weekly x0.98407)
```

Shrunk toward the naive persistence baseline (r = 0):

```
r0 = (1 - GROWTH_PERSISTENCE_WEIGHT) x r_fit = 0.35 x (-0.002294203)
   = -0.000802971 /day              (weekly x0.99439)
```

**Level.** Each trailing-window mean daily rate is re-centred from its own midpoint (W/2 days
before the anchor) to the anchor at `r0`, then averaged with equal weights:

| window | raw rate | ×exp(r0·W/2) | re-centred | weight | contribution |
|---|---|---|---|---|---|
| 7 d | 71.8571 | 0.997194 | 71.6555 | 0.20 | 14.33110 |
| 10 d | 70.2000 | 0.995993 | 69.9187 | 0.20 | 13.98374 |
| 14 d | 72.2857 | 0.994395 | 71.8806 | 0.20 | 14.37611 |
| 21 d | 70.9048 | 0.991604 | 70.3095 | 0.20 | 14.06189 |
| 28 d | 68.6786 | 0.988821 | 67.9108 | 0.20 | 13.58217 |

```
L0 = 14.33110 + 13.98374 + 14.37611 + 14.06189 + 13.58217
   = 70.33501 cases/day            ( = 492.35 per week )
```

That is **2.1% below the last observed Saturday week (503)** and **3.1% below the last Sunday week
(508)** — the whole of that gap is the slight negative drift plus the 28-day window's lower read.

**Death ratio.**

```
rho = 0.25(0.520875) + 0.25(0.535573) + 0.30(0.514301) + 0.20(0.499094)
    = 0.130219 + 0.133893 + 0.154290 + 0.099819
    = 0.518221      (x RHO_ADJ = 1.000)

rho x L0 = 0.518221 x 70.33501 = 36.449 deaths/day  ( = 255.1 per week )
```

Placed against the readings it has to choose between: 0.518 is **38% of the way** from the 56-day
0.4991 to the 14-day 0.5356, and sits just below the 7-day 0.5209. In deaths/week it is **2.6%
below the last Saturday week (262)** and **10.5% below the high Sunday week (285)**. The
cumulative confirmed CFR for context is 5 103 / 10 467 = **0.4876**.

### 5.2 Why `GROWTH_PERSISTENCE_WEIGHT` moved to 0.65

Last round held it at 0.50 because the criteria disagreed: WIS wanted 0.65, the plateau-regime
bias zero-crossing sat at 0.50. **Both now point to 0.65.** From the regime-split sweep
(`numbers_sweep_2026-11-03.py` PART B2; plateau = the 9 origins from 2026-09-01, n = 26 scored
points per metric):

| persistence weight | 0.50 | **0.65** | 0.75 | 0.85 | 1.00 |
|---|---|---|---|---|---|
| cases bias, **plateau origins** | −0.0163 | **+0.0011** | +0.0123 | +0.0235 | +0.0408 |
| cases cov50, plateau (nominal 0.50) | 0.50 | **0.58** | 0.62 | 0.65 | 0.73 |
| cases relWIS, all origins | 0.1730 | **0.1596** | 0.1526 | 0.1473 | 0.1424 |
| deaths bias, plateau | +0.0051 | +0.0217 | +0.0326 | +0.0435 | +0.0601 |
| deaths relWIS, all origins | 0.1833 | **0.1725** | 0.1671 | 0.1633 | 0.1605 |

The case bias crosses zero **almost exactly at 0.65** in the regime we are forecasting from, and
relWIS improves 7.7% (cases) and 5.9% (deaths) over 0.50. Going further buys 1–2% of WIS per
step while pushing plateau cov50 to 0.65–0.73 against 0.50 nominal and making the forecast a pure
persistence extrapolation with no trend at all. 0.65 keeps a third of the fitted trend. The whole
0.00 → 1.00 range moves the `+4` cumulative case median by **0.8%** (§7), so this is a
well-supported but low-stakes change.

### 5.3 Why `LEVEL_WEIGHTS` became equal over five windows

PART D2, cases/new, by regime:

| level set | all relWIS | all bias | decline bias | plateau bias | plateau relWIS |
|---|---|---|---|---|---|
| 7-heavy `.40/.25/.20/.15` | 0.1774 | −0.0051 | +0.0077 | −0.0163 | 0.1258 |
| last round `.20/.30/.30/.20` | 0.1706 | −0.0053 | — | — | — |
| equal 4 `7/10/14/21` | 0.1705 | −0.0035 | +0.0077 | −0.0155 | 0.1245 |
| **equal 5 `7/10/14/21/28`** | **0.1668** | **−0.0050** | **+0.0006** | **−0.0111** | **0.1212** |
| pure 7 d | 0.2002 | −0.0031 | — | — | — |

Adding the 28-day window does the work; equal weights then remove four hand-chosen knobs rather
than adding any. At **this** anchor it barely matters — the five windows span 68.7–72.3 cases/day,
and the alternative sets move L0 by 0.7–1.9% (§7).

### 5.4 Why `RHO_WEIGHTS` straddles instead of leaning short

PART R2, deaths/new:

| ratio set | rho here | all bias | plateau bias | plateau relWIS | plateau cov50 |
|---|---|---|---|---|---|
| **straddle `7:.25/14:.25/28:.30/56:.20`** | **0.5182** | **+0.0103** | **+0.0051** | 0.1375 | 0.46 |
| short `7:.50/10:.30/14:.20` | 0.5282 | +0.0222 | −0.0072 | 0.1302 | 0.54 |
| last round `7:.35/10:.30/14:.25/21:.10` | 0.5284 | +0.0226 | −0.0050 | 0.1324 | 0.42 |
| long `14:.20/28:.30/42:.30/56:.20` | 0.5119 | +0.0045 | +0.0177 | 0.1441 | 0.42 |

On |plateau bias| the straddle (0.0051) and last round's set (0.0050) are indistinguishable; on
relWIS the short sets are 4–5% better; on all-origin bias the straddle is better. **The backtest
cannot separate these on 16 overlapping origins.** The tiebreaker is the structural diagnostic of
§4.4, which the backtest cannot see: the ratio is at an oscillation peak with a constant
resolution deficit behind it, so chasing the short windows would overshoot. The difference is
small — the short set would move the deaths medians by **+2.1% at +1 and +1.6% at +4** (§7) — and
the short reading 0.5282 sits comfortably inside the shipped per-path ratio distribution.

### 5.5 The stochastic structure

Per path, drawn once per path unless stated:

1. **Level** multiplier `lognormal(0, LEVEL_LOGSD = 0.070)` — the sampling error of a weekly mean
   plus the disagreement among the five window estimators.
2. **Growth** `r ~ r0 + GROWTH_SD·t₅`, `GROWTH_SD = 0.0180`/day, Student-t(5) rescaled to unit
   variance. That is ~2.5× the sd of the six window fits of §4.2 — the allowance for none of them
   being right — giving a 90% interval of about ×0.81 … ×1.23 on the weekly factor.
3. **Damping** `DAMP = 0.85`/week: the drawn rate is multiplied by 0.85 each week, applied
   **symmetrically**, so a drawn rebound damps exactly as a drawn decline does. Deceleration is
   applied to the *rate*, never imposed on the *level* — the published rolling-origin evaluation
   excluded the saturating Gompertz curve for the worst interval coverage of every candidate at
   every horizon, so no saturating curve is used.
4. **Random walk** on log-intensity, `RW_SD = 0.0145`/day — correlated drift a single growth rate
   cannot represent. It is the structural counterpart of the staggered provincial epidemics
   (Ituri declining, North Kivu growing ~30%/week, 66 of 178 health zones).
5. **Regime shift**, one `lognormal(0, 0.050)` per path shared by all four windows and both
   metrics — a persistent step in reporting or ascertainment.
6. **Window reporting shock**, one `lognormal(0, WIN_SHOCK_SD = 0.125)` per window, **shared by
   cases and deaths** (they come out of the same sitrep), drawn independently across windows.
7. **Weekday relatives**, shrunk to 0.25 of measured (§4.3) — the only component that treats the
   8-day `+1` window as anything other than 8/7 of a week.
8. **Missed horizon report**, `MISS_PROB = 0.05` per horizon date, 25% of misses lasting two days;
   plus `DEATH_ONLY_MISS_PROB = 0.035` for a blank deaths cell on a reported day. Missed counts are
   **re-allocated to the following window**, not destroyed.
9. **Counting noise**: window total ~ NegBin(mean, k = `K_DAY_CASES`(30) × n_days) for cases.
10. **Deaths**: `mean_d = rho_path × (case intensity lagged 1 day) × the same window shock ×
    dev^0.85`, where `dev` is the realised case count over its own mean, drawn NegBin given cases
    with `K_DAY_DEATHS` = 70. `DEATH_CASE_NOISE_SHARE = 0.85` is what makes deaths **track the
    realised noisy case count** rather than carry independent noise. The ratio itself carries
    `RHO_BETA = 0` (no imposed drift), a per-path slope `RHO_SLOPE_SD = 0.025`/week (t(5), both
    signs) and per-window noise `RHO_EPS_SD = 0.030`, clipped to [0.25, 0.75]. At `+4` the
    per-path ratio spans roughly **0.43 … 0.62** at 90%, which brackets **both** full reversion to
    the 56-day 0.4991 and persistence of the 14-day 0.5356.
11. **Bulk reclassification hazard** `DUMP_HAZARD = 0.0035`/day, median size 250 extra cases,
    log-sd 0.55, 60% of them deaths (the 2026-07-22 step's own within-step ratio was 0.640).

### 5.6 Dependence between horizons

The four intervals are **not independent**. Each path draws one level multiplier, one regime
shift, one growth rate, one ratio slope and one continuous random walk, and the growth rate
persists (damped) across all four weeks. Measured on the shipped simulation, the Spearman rank
correlation of `new` cases between horizons is

```
        +1      +2      +3      +4
 +1   1.000   0.358   0.397   0.395
 +2   0.358   1.000   0.590   0.629
 +3   0.397   0.590   1.000   0.712
 +4   0.395   0.629   0.712   1.000
```

`+1` is the least correlated with the rest because the independent window shock (0.125) dominates
over eight days while the persistent growth rate has barely had time to act; by `+3`/`+4` the
compounding growth term dominates and the correlation reaches 0.71. Within a window, cases and
deaths correlate **0.88 → 0.94** across `+1` → `+4`, because they share the window shock and
deaths track the realised case count.

Cumulative is accumulated **on each path** (`cum = anchor + cumsum(new)`) and only then quantiled,
so quantiles are never added across horizons. The gap is visible and is reported by the validator:
anchor plus the sum of the four published `new` medians is **12 497** for cases while the published
`+4` cumulative median is **12 527** (+30); for deaths **6 155** against **6 173** (+18). Only at
`+1` does `cumulative = anchor + new` hold quantile-by-quantile; the generator re-asserts that
identity exactly after rounding and the validator confirms it at all 19 quantiles for both metrics.

---

## 6. Intervention effects within the window

Assessed at the population level and **not** added as a separate term.

*Pharmaceutical.* There is **no licensed vaccine and no specific licensed treatment for
Bundibugyo virus disease**. What exists in DRC is a compassionate-use programme using a product
licensed against a different Ebola species, launched 2026-08-27 in Kisangani, with 70 000 doses
allocated and 50 000 earmarked for frontline and health workers, plus an MSF study following
20 000 frontline workers. As of 2026-10-07 (GNA/Xinhua, carried forward from this repository's
2026-10-13 round rather than re-fetched) 7 775 health and frontline workers had been vaccinated under compassionate use
and 848 under a research protocol that was suspended for supply shortages. Against a national
weekly incidence of ~500 confirmed cases in a population of tens of millions, a frontline-worker
programme of this size **cannot produce a detectable change in national reported counts inside a
four-week window**, and the series shows none in the ten weeks since it began. No pharmaceutical
effect is modelled.

*Non-pharmaceutical.* The response is visibly tightening — ECDC's 2026-10-26 event page put contact
follow-up at 87.1% in October against 79.9% in September (carried forward from this repository's
2026-10-27 round rather than re-fetched), and the geographic footprint has stabilised at 66 health
zones across 8 provinces for three consecutive UKHSA editions. But tightening surveillance cuts
both ways for *reported* counts: better case-finding raises reported cases even as it lowers
transmission. UKHSA's week-43 note that 64% of recent deaths were community deaths says detection
remains incomplete. Rather than assert a sign, these effects enter as **uncertainty** — the
regime-shift term (0.050) and the random walk (0.0145/day) — not as a central-path adjustment.

*Turning point.* **None is imposed.** The case series has been flat for two weeks and the growth
fits disagree in sign across window length; there is no basis in the data for a turning point
inside a four-week window. The damped growth term lets a path that draws a rising or falling rate
carry it, symmetrically.

---

## 7. Tracing every CSV value

### 7.1 The deterministic central path (printed by the generator)

With no noise at all, `L0 = 70.33501`, `r0 = −0.000802971`/day damped at 0.85/week, `rho = 0.518221`:

| horizon | days | central cases | central deaths | ratio |
|---|---|---|---|---|
| +1 2026-11-08 | 8 | 561.88 | 292.00 | 0.5197 |
| +2 2026-11-15 | 7 | 488.23 | 253.17 | 0.5185 |
| +3 2026-11-22 | 7 | 486.32 | 252.15 | 0.5185 |
| +4 2026-11-29 | 7 | 484.70 | 251.29 | 0.5185 |

Sum: 2 021.1 cases → cumulative 12 488; 1 048.6 deaths → cumulative 6 152.

The shipped medians are **560 / 490 / 488 / 492** (cases) and **291 / 254 / 253 / 254** (deaths).
They sit within 1.5% of the deterministic path at every horizon; the small differences are the
median-vs-mean gap of a right-skewed predictive distribution plus the upward pull of the
reclassification hazard. **The `+4` median rises slightly above `+3`** (492 vs 488) even though the
deterministic path declines, because over four weeks the fat-tailed growth draw and the dump
hazard add more to the upper half of the distribution than the −0.08%/day drift removes from the
middle.

Expressed as weekly rates, the shipped medians are **490.0 / 490.0 / 488.0 / 492.0** cases per
week and **254.6 / 254.0 / 253.0 / 254.0** deaths per week — i.e. an essentially flat path, 2–3%
below the last observed week for cases and 3% below for deaths.

### 7.2 How little the judgment calls matter (`numbers_windowcheck_2026-11-03.py`)

26 one-parameter-at-a-time variants. % move in the `+1` and `+4` `new` medians and the `+4`
cumulative median:

| variant | cases +1 | cases +4 | **cum cases +4** | deaths +1 | deaths +4 | **cum deaths +4** |
|---|---|---|---|---|---|---|
| `LEVEL_WEIGHTS` last round's set | +0.7% | +1.0% | **+0.1%** | +1.0% | +0.8% | **+0.2%** |
| `LEVEL_WEIGHTS` 7-heavy | +0.9% | +1.2% | **+0.2%** | +1.0% | +1.2% | **+0.2%** |
| `LEVEL_WEIGHTS` pure 7 d | +1.8% | +1.9% | **+0.3%** | +2.1% | +1.6% | **+0.3%** |
| `LEVEL_WEIGHTS` pure 28 d | −3.6% | −3.5% | **−0.6%** | −3.4% | −3.5% | **−0.6%** |
| `GROWTH_PERSISTENCE_WEIGHT` 0.00 (full trend) | −1.8% | −3.9% | **−0.5%** | −1.4% | −3.9% | **−0.5%** |
| `GROWTH_PERSISTENCE_WEIGHT` 0.50 (last round) | −0.5% | −0.8% | **−0.1%** | −0.3% | −1.2% | **−0.1%** |
| `GROWTH_PERSISTENCE_WEIGHT` 1.00 (flat) | +0.9% | +2.2% | **+0.3%** | +1.0% | +2.0% | **+0.3%** |
| `DAMP` 0.70 / 1.00 | −0.2% / +0.0% | +0.4% / +0.0% | **±0.0%** | +0.0% / +0.0% | +0.0% / −0.4% | **±0.0%** |
| `RHO_WEIGHTS` short | — | — | — | +2.1% | +1.6% | **+0.3%** |
| `RHO_WEIGHTS` last round's set | — | — | — | +2.1% | +1.6% | **+0.3%** |
| `RHO_WEIGHTS` long | — | — | — | −1.0% | −1.6% | **−0.2%** |
| `RHO_BETA` +0.010 / −0.010 per week | — | — | — | +0.7% / −0.3% | **+3.1% / −3.5%** | **+0.3% / −0.3%** |
| `WEEKDAY_SHRINK` 0.00 / 1.00 | −0.4% / +0.4% | +0.0% / +0.2% | **±0.0%** | +0.0% / +1.0% | +0.0% / +0.4% | **±0.1%** |
| `WIN_SHOCK_SD` 0.100 / 0.150 | +0.0% / −0.2% | +0.0% / +0.2% | **±0.0%** | ±0.0% | −0.4% / −0.4% | **±0.0%** |
| `GROWTH_SD` 0.0140 / 0.0220 | −0.2% / +0.0% | −0.2% / +0.2% | **±0.0%** | ±0.0% | −0.4% / +0.0% | **±0.0%** |
| `K_DAY_DEATHS` 60 (last round) | — | — | — | +0.0% | −0.4% | **+0.0%** |
| `RHO_EPS_SD` 0.045 (last round) | — | — | — | +0.0% | −0.4% | **+0.0%** |
| `DUMP_HAZARD` 0 / 0.008 | −0.7% / +0.7% | −0.8% / +1.2% | **−0.2% / +0.3%** | −0.7% / +1.0% | −1.0% / +1.2% | **−0.3% / +0.3%** |
| `MISS_PROB` 0.00 | +0.5% | −0.8% | **+0.0%** | +0.0% | +0.0% | **+0.0%** |
| `LEVEL_LOGSD` 0.075 (last round) | −0.2% | +0.0% | **+0.0%** | +0.0% | −0.4% | **+0.0%** |

**No judgment call moves a median by more than 3.9%, and none moves a `+4` cumulative median by
more than 0.6%.** The largest single lever is the level-window choice (pure 28 d, −3.6%), then
the growth shrinkage, then — for deaths only — the imposed ratio drift. This is a robust answer,
and the robustness is a consequence of the windows agreeing (§4.1) rather than of the weights.

### 7.3 Why the bands widen the way they do

Relative 90% interval width (hi90 − lo90, as a % of the median):

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases, new | 68% | 93% | 117% | 138% |
| deaths, new | 70% | 93% | 118% | 141% |
| cases, cumulative | 3.5% | 6.1% | 9.5% | 13.6% |
| deaths, cumulative | 3.8% | 6.4% | 10.0% | 14.3% |

- **`+1` is the narrowest** even though its window is 8 days rather than 7: the level is pinned by
  five trailing windows that agree to within 5%, the growth draw has had almost no time to act,
  and only one window shock applies. Its width is set almost entirely by that window shock (0.125)
  plus counting noise. Scaled to the 8-day window, the last four observed weeks are 575 / 582 /
  545 / 496 cases and 299 / 320 / 257 / 254 deaths — **all four inside the `+1` 90% interval for
  both metrics**, which the validator checks explicitly.
- **`+2` to `+4` widen because the growth draw compounds**: a path drawing the 95th-percentile
  weekly factor runs ×1.23 per week, so by `+4` the spread of plausible levels is roughly ×0.6 to
  ×1.7 before any counting noise.
- **Deaths are slightly wider than cases at every horizon** (70% vs 68% at `+1`, 141% vs 138% at
  `+4`) because they carry the case uncertainty through `DEATH_CASE_NOISE_SHARE` **and** their own
  ratio slope and ratio noise on top.
- **Cumulative bands are far narrower in relative terms** and grow more slowly, because the
  anchor (10 467 / 5 103) is known exactly and the independent window shocks partly average out
  across the four weeks — reporting wobble mostly re-allocates counts between weeks rather than
  creating them.

---

## 8. Calibration (`numbers_backtest_2026-11-03.py`)

16 rolling origins, 2026-07-14 → 2026-10-27, replaying the **whole shipped procedure** (same
frame rule, same estimator, same Monte Carlo), scored against the series as it now stands. A
`new` increment at `+2..+4` is scored against the increment from the *previous horizon*, not from
the anchor — getting that wrong is a trap that produced an apparent −1.3 log bias at `+4` on the
first run of this script, and fixing it is what the numbers below rest on.

| | n | central bias | relMAE | relWIS | cov50 (nom. 0.50) | cov90 (nom. 0.90) |
|---|---|---|---|---|---|---|
| cases / new | 54 | −0.0122 | 0.1997 | 0.1535 | 0.61 | 0.93 |
| cases / cumulative | 54 | −0.0096 | 0.0451 | 0.0360 | 0.50 | 0.80 |
| deaths / new | 54 | +0.0023 | 0.2258 | 0.1678 | 0.46 | 0.94 |
| deaths / cumulative | 54 | −0.0114 | 0.0548 | 0.0439 | 0.48 | 0.81 |

By horizon (`new`): bias −0.059 / −0.029 / +0.014 / +0.039 (cases) and −0.044 / −0.024 / +0.032 /
+0.060 (deaths) at +1 / +2 / +3 / +4; cov90 0.80 / 0.93 / 1.00 / 1.00 (cases).

Reading: the procedure is **near-unbiased overall**, slightly under-calling at `+1` and slightly
over-calling at `+4` — the signature of a period that contained both a decline and a
re-acceleration. 50% coverage runs a little high for cases (0.61) and a little low for deaths
(0.46); 90% coverage is 0.93–0.94 for `new` against 0.90 nominal. Cumulative 90% coverage is
0.80–0.81, i.e. mildly under-covering, but with 16 overlapping origins the cumulative statistic is
dominated by a handful of independent episodes and is the weakest number in the table.

Width parameters were confirmed rather than re-tuned (PART C): moving `WIN_SHOCK_SD` over
0.100–0.150 and `GROWTH_SD` over 0.0140–0.0220 moves pooled cov50 from 0.47 to 0.56 and cov90 from
0.87 to 0.90, with relWIS flat to within 1%. The shipped pair (0.125, 0.0180) gives cov50 0.50 and
cov90 0.89 — as close to nominal as the sweep reaches.

---

## 9. Key assumptions, and where the data are thin

1. **The series is the truth about reported counts.** No under-ascertainment correction is
   applied; that is a different task. ECDC states the DRC data are "under continuous review and
   harmonisation" and that the outbreak is likely larger than reported (2026-10-26 event page,
   carried forward from the 2026-10-27 round) — that affects what the
   counts *mean*, not what they will *print*.
2. **No revisions.** Verified across five prior rounds: past values in this series never change.
   If that broke, the anchor would move and everything would shift with it.
3. **The last three days are not yet independently corroborated.** ECDC's latest update at the
   cutoff carries data to 2026-10-28; the series' 10-29, 10-30 and 10-31 rows (+77, +63, +53
   cases) rest on the in-repo source alone. Those three days are also the softest in the window
   (diag J: ratio to the prior 7-day mean 1.059 / 0.824 / 0.690), and they are a meaningful part
   of why `r_fit` is negative. If they turn out to be partial reports rather than a genuine
   softening, the central path is ~2% low. The 0.65 shrinkage and the level blend over five
   windows are what limit that exposure; the `+1` 90% interval covers the no-softening case
   comfortably.
4. **The deaths/cases ratio oscillates rather than trends.** This is the largest single judgment
   in the round and it is argued in §4.4 from three independent angles (block ratios across the
   record, the constant resolution deficit, the provincial decomposition). If instead the ratio is
   genuinely ramping, the deaths medians are ~2–3% low at `+1` and ~3–6% low at `+4`; the
   `RHO_SLOPE_SD = 0.025`/week term is sized precisely to keep that case inside the bands.
5. **`+4` is 29 days out, beyond the 21 days the published rolling-origin evaluation recommends as
   the longest routine operational horizon, and beyond the 28 days it evaluated at all.** The `+4`
   row is the weakest in the file. Its 90% interval for new cases spans 260–940 — a factor of 3.6
   — which is the honest width at that range.
6. **The `+1` bridging window is 8 days, not 7.** Mechanically this is the single largest reason
   `+1` has the highest median of the four. The two-Sunday question was asked and answered: there
   is no statistically detectable weekday signal, so `+1` is treated as 8/7 of a week plus a
   quarter of a measured effect that is smaller than its own sampling error.
7. **The national plateau is a composition, not a steady state.** Ituri declining and North Kivu
   growing ~30%/week (§4.4) means the national curve could break either way if either component
   changes pace. North Kivu is now ~44% of weekly cases; if it kept growing at 30%/week while
   Ituri held, national cases would be ~20% higher by `+4`. That path lies inside the published
   90% interval (hi90 = 940 at `+4` against a median of 492) but above the 80%. This is the main
   reason the upper tail is kept fat and is not an artefact of the fitted growth rate.
8. **Where the data were too thin to be defensible:** the death lag (the pooled ratio is flat
   across lags 0–14 days over 56 days, so 1 day is a convention, not an estimate); the weekday
   profile (spread below sampling error — shrunk, not used); `RHO_EPS_SD` (not separately
   identified from the NegBin counting noise — set so their combination matches the measured
   0.068–0.090); and the bulk-reclassification parameters (one event in the record, so the median
   size and log-sd are priors, not estimates — but the whole term is worth ≤0.3% of the `+4`
   cumulative median either way).

---

## 10. Self-check (`numbers_validate_2026-11-03.py` — **1 129 checks, 0 failures**)

The validator re-derives the anchor and the four horizons from the series itself, not from the
model module, and then tests:

- **LF line endings** (Python's `csv.writer` defaults to CRLF; the first build of this file
  carried CR bytes and the check caught it — the two most recent prior rounds are LF, so the
  generator now sets `lineterminator="\n"` and the validator asserts no CR is present);
- header matches the specification string **exactly**; 17 lines; **16 data rows**; the full
  `metric × type × horizon` grid present exactly once each;
- `forecast_date` = 2026-11-03, `anchor_date` = 2026-10-31, `country` = DRC on every row;
  re-derived anchors 10 467 / 5 103; re-derived `days_from_anchor` = [8, 15, 22, 29];
- every value a **non-negative integer**; all 19 quantiles **ascending** in every row
  (`lo90 ≤ lo80 ≤ … ≤ median ≤ … ≤ hi90`);
- `+1` cumulative = anchor + `+1` new **at every one of the 19 quantiles**, both metrics;
- cumulative **≥ anchor** and **non-decreasing across horizons** at every quantile;
- `+4` cumulative median close to anchor + Σ(new medians) but **not equal** to it (+30 cases,
  +18 deaths) — confirming quantiles were accumulated per path, not added;
- empirical reality check: all four recent observed weeks, scaled to the 8-day `+1` window, fall
  inside the `+1` 90% interval for both metrics, and the `+1` median is within 25% of the latest
  scaled week;
- interval widths non-decreasing with horizon, for `new` over `+2..+4` and for `cumulative` over
  `+1..+4`.

Exit status 0.
