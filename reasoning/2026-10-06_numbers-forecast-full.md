# DRC — reported confirmed case & death numbers forecast
## Round 2026-10-06 (2026 Bundibugyo virus disease outbreak)

**Output:** `forecasts/numbers/2026-10-06_full.csv` — 16 rows, DRC only
**Forecast date:** 2026-10-06  **Information cutoff:** 2026-10-06T01:00Z
**Anchor:** 2026-10-02 — cumulative confirmed **cases 8442**, cumulative confirmed **deaths 4080**

This forecasts **reported confirmed counts only** — what the national series will print on
2026-10-11, -10-18, -10-25 and -11-01. It is not a forecast of true infections, of curve
shape or turning points, of geographic spread, or of under-ascertainment. No under-reporting
correction is applied anywhere, and no clinical, laboratory, diagnostic, treatment or
sample-handling content enters at any point.

---

## 1. Sources

### 1.1 In-repo — the only source of current-outbreak figures

| File | What it was used for |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` (133 DRC rows, 2026-05-14 → 2026-10-02) | **Every** current-outbreak number here: the anchor, all levels, all growth fits, dispersion, the death:case ratio, and every backtest actual. Columns used: `national_cumulative_confirmed_cases`, `national_cumulative_confirmed_deaths`. |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Confirms the series provenance (INRB-UMIE/BDBV2026-Data, INSP sitreps) and that `latest_date` = 2026-10-02 with `latest_value` 8442 / 4080 — i.e. the anchor is the end of the feed, not a truncation of mine. |
| `data/processed/outdated_INSP_reports.csv` | Evidence that the feed is **retrospectively revised**: the 2026-10-01 sitrep (n140) was superseded by n141 and moved out on 2026-10-05. See §7.3. |
| `forecasts/numbers/2026-09-29_full.csv`, `2026-09-22_full.csv`, `2026-09-15_full.csv` and the matching `reasoning/*_numbers-forecast-full.md` | The prior rounds, scored in §6. |

### 1.2 Web — qualitative and methodological context only, never a count

| Source | Published | What it contributed |
|---|---|---|
| [WHO DON 2026-DON618](https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618) | 2026-09-25, data to 2026-09-23 | 7890 confirmed cases / 3799 confirmed deaths — **identical to the in-repo row for 2026-09-23**, so no source disagreement. Qualitatively: 63 health zones across 7 provinces; Ituri "continues to decline gradually from the peak observed in mid-August, although transmission remains at elevated levels"; North Kivu peaked mid-September then declined; Haut-Uélé sustained below peak; **Tshopo "showing renewed transmission activity"**; new zones Bulu (Sud Ubangi) and Dungu (Haut-Uélé); national 7-day moving average shows "a resurgence in early September followed by a decline"; 83.4% of contacts monitored; conflict, insecurity and displacement degrade surveillance. |
| [ECDC outbreak page](https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda) | last updated 2026-10-05 16:30 (pre-cutoff) | 8442 confirmed cases / 4080 deaths **as of 2026-10-02** — identical to the in-repo anchor. Independent confirmation that the anchor row is the current public figure and not a partial count. |
| [WHO Rapid Risk Assessment v4](https://www.who.int/publications/m/item/who-rapid-risk-assessment-ebola-disease-caused-by-bundibugyo-virus--democratic-republic-of-the-congo-v4) | 2026-08-20 | Risk **very high** in DRC; response impeded by insecurity, limited health-system capacity, funding gaps and **"the absence of a licensed vaccine"**. Used in §5 to rule a pharmaceutical step-change out of the window. |
| [medRxiv 10.64898/2026.07.28.26359159v1](https://www.medrxiv.org/content/10.64898/2026.07.28.26359159v1.full) | preprint 2026-07-28 | Rolling-origin evaluation of short-term forecast models for **this** outbreak. The naive "recent seven-day mean increment" baseline had the **best point accuracy** for confirmed cases (MdAPE 3.2% / 5.9% / 10.7% at 7 / 14 / 21 days, beating a Bayesian model at every horizon); the saturating **Gompertz curve was the worst candidate at every horizon** (0–34% empirical coverage against 80% nominal) and was excluded; raw Bayesian 80% coverage decayed 66.7% (7 d) → 41.0% (14 d) → 29.0% (21 d); deaths were better predicted by a structural model than by the naive baseline; **21 days is the recommended maximum operational horizon**. |
| [CDC MMWR mm7522e1](https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm) | 2026-06-11 | Modelled scenario projections for this outbreak; R₀ 2.51 (IQI 2.27–2.82), scenarios indexed on the share of symptomatic persons isolated. Background only — its 90-day horizon ended 2026-08-22 and it contributes **no number** to this forecast. |

Nothing operational, biological or clinical was read, retained or used from any of these; only
the population-level trend, response-coverage and forecast-methodology statements above.

### 1.3 Code — all under `reasoning/code/`, all executed

| Script | Role |
|---|---|
| `numbers_diag_2026-10-06.py` | Series diagnostics A–J: frame, weekly increments, daily increments, quasi-Poisson growth fits over nine windows, weekly-total regressions, dispersion, death:case ratio by lag, backlog-dump scan, reporting-gap census, prior-round check. Quoted throughout §3. |
| `numbers_diag2_2026-10-06.py` | Second pass: rolling 7-day totals and week-over-week ratios, EWMA levels, re-centred trailing-mean level estimators, implied daily negative-binomial dispersion. |
| `numbers_forecast_2026-10-06.py` | **The generator.** Holds the full named-parameter block, the central-path estimators and the Monte Carlo (160 000 paths, seed 20261006). Writes the shipped CSV and `numbers_params_2026-10-06.json`. |
| `numbers_backtest_2026-10-06.py` | Rolling-origin backtest at 14 historical pseudo-forecast dates (2026-06-30 → 2026-09-29); PART A scores candidate central paths deterministically, PARTS B–H score the full predictive distribution (bias, 50%/90% coverage, PIT) and sweep the width parameters. **This is what chose `GROWTH_PERSISTENCE_WEIGHT`, `GROWTH_SD`, `WIN_SHOCK_SD`, `LEVEL_LOGSD` and `RHO_ADJ`.** |
| `numbers_priorcheck_2026-10-06.py` | Scores this task's own 2026-09-15, -09-22 and -09-29 rounds against what the series has since reported (§6). |
| `numbers_trace_2026-10-06.py` | The traceability dump quoted in §4 and §7: central-input arithmetic, the deterministic path, median-vs-path ratios, band widths, and where each named scenario falls in the shipped distribution. |
| `numbers_validate_2026-10-06.py` | Independent self-check: re-derives the anchor and horizons from the series and tests every specification condition on the CSV. **727 checks, 0 failures.** |

**No value in the CSV was typed by hand.** Every figure is a quantile of the simulated joint
distribution, written by the generator.

---

## 2. Frame

- **`anchor_date` = 2026-10-02**, the latest date ≤ cutoff on which the DRC series reports either
  cumulative confirmed metric. Both metrics report on that date, so both anchors share it:
  **cases 8442, deaths 4080** (cumulative reported CFR 4080/8442 = 0.4833).
- Horizons = the first four Sundays strictly after 2026-10-06 (a Tuesday):

| horizon | `horizon_date` | `days_from_anchor` | interval that `new` covers |
|---|---|---|---|
| +1 | 2026-10-11 | 9 | **9 days**, 2026-10-03 … 2026-10-11 — the bridging interval |
| +2 | 2026-10-18 | 16 | 7 days, 2026-10-12 … 2026-10-18 |
| +3 | 2026-10-25 | 23 | 7 days, 2026-10-19 … 2026-10-25 |
| +4 | 2026-11-01 | 30 | 7 days, 2026-10-26 … 2026-11-01 |

The +1 interval is **9 days, not 7** — 29% longer than a week. That alone is why the +1 median
(551 cases) is far above the +2 median (423), and it is the single largest reason the `new`
series is not monotone across horizons. All four frame values were re-derived independently by
`numbers_validate_2026-10-06.py` and matched.

---

## 3. What the series says

### 3.1 The decline stalled, then reversed — this is the central fact of this round

Sunday-ending weekly confirmed increments (diag B):

| week ending | new cases | new deaths | deaths/cases |
|---|---|---|---|
| 2026-08-16 | 640 | 367 | 0.573 |
| 2026-08-23 | 563 | 302 | 0.536 |
| 2026-08-30 | 516 | 270 | 0.523 |
| 2026-09-06 | 586 | 276 | 0.471 |
| 2026-09-13 | 572 | 284 | 0.497 |
| 2026-09-20 | 475 | 222 | 0.467 |
| 2026-09-27 | **383** | **192** | 0.501 |
| *partial, 5 d to 2026-10-02* | *326 (65.2/day)* | *156 (31.2/day)* | *0.479* |

The rolling 7-day totals make the turn explicit (diag2):

| 7 days ending | 09-20 | 09-21 | 09-22 | 09-23 | 09-24 | **09-25** | 09-26 | 09-27 | 09-28 | 09-29 | 09-30 | 10-01 | **10-02** |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cases | 475 | 428 | 416 | 415 | 405 | **375** | 395 | 383 | 398 | 404 | 410 | 430 | **453** |
| deaths | 222 | 214 | 202 | 194 | 194 | **176** | 202 | 192 | 195 | 203 | 219 | 209 | **228** |

The 7-day case total **bottomed at 375 on 2026-09-25 and has risen on every one of the seven days
since, to 453** — a week-over-week ratio of 453/375 = 1.208. Deaths did the same (176 → 228,
ratio 1.295). The last six daily case increments are 49, 55, 53, **76, 76, 66**.

### 3.2 The growth windows now disagree in sign

Interval-censored quasi-Poisson log-linear fits of daily reported increments, evaluated at the
anchor (gap-weighted; the 2026-07-22 reclassification interval dropped) — diag D:

| window | cases r/day | weekly factor | t | | window | cases r/day | weekly factor | t |
|---|---|---|---|---|---|---|---|---|
| 10 d | **+0.01950** | ×1.146 | +0.86 | | 28 d | −0.01495 | ×0.901 | −3.28 |
| 14 d | **+0.02136** | ×1.161 | +1.61 | | 35 d | −0.01252 | ×0.916 | −3.92 |
| 17 d | +0.00245 | ×1.017 | +0.24 | | 42 d | −0.00657 | ×0.955 | −2.56 |
| 21 d | −0.00747 | ×0.949 | −0.98 | | 56 d | −0.00748 | ×0.949 | −4.62 |
| 24 d | −0.01588 | ×0.895 | −2.55 | | | | | |

Log-linear regressions on Sunday-ending weekly totals (diag E) say the same thing from the other
side: ×0.818/wk over 3 weeks, ×0.864 over 4, ×0.923 over 5, ×0.939 over 6, ×0.939 over 7,
**×0.951 over 8**. The short windows are steep *because they end on the trough*; the newest week
sits ~13% above the 4-week fitted line.

**So: a 6–8 week decline of roughly −5%/week, with a sharp dip in the two weeks to 2026-09-25
that has since been given back.** No single window is the answer; §4 says how they were combined.

### 3.3 Reporting artefacts checked

- **One bulk reclassification in the whole 142-day record** (diag H): 2026-07-22, +369 cases and
  +236 deaths in one day against a trailing median of 63/day. It stays in the cumulative anchor
  (the anchor is the *reported* figure) but is excluded from every level, growth and ratio
  estimate, and is carried forward as an explicit hazard (§4).
- **Reporting gaps** (2–3 days) occurred through July and early August; the last was the 2-day gap
  ending 2026-08-06. **Case and death reporting has been daily and uninterrupted for 57
  consecutive days** to the anchor. The fits gap-weight increments, so the July gaps do not bend
  the slope.
- **No right-truncation adjustment.** The series is a cumulative sitrep ledger. The anchor row
  (2026-10-02) posts +66 cases and +38 deaths — at, not below, the local mean — so it shows no
  sign of being a partial count, and ECDC published the same 8442/4080 for 2026-10-02 on 10-05.
- **The feed is retrospectively revised.** `outdated_INSP_reports.csv` records the 2026-10-01
  sitrep being superseded on 2026-10-05, and the `national_suspected_cases_in_isolation` values
  for 2026-09-23 … 09-25 now read 893 / 848 / 828 where the 2026-09-29 round read 453 / 446 / 474.
  The **confirmed** case and death series is unchanged over the whole overlap (e.g. 2026-09-26
  still 8067 / 3901, the weekly increments in §3.1 identical to those the prior round quoted), so
  revisions have so far hit the suspected columns only. This is nevertheless a reason not to
  narrow the bands (§7.3).

### 3.4 Dispersion and the death:case ratio

- Weekly case totals scatter about a fitted exponential with log-sd **0.0971** over the last
  8 weeks; pure Poisson at a 539-case week would give only 0.0431. Deaths: 0.0942 vs 0.0601.
- Daily increments over the trailing fortnight: cases mean 59.1/day, variance 156.6 → implied
  negative-binomial **k = 35.9**; deaths mean 28.9, variance 72.0 → **k = 19.3**.
- Matched-window weekly deaths/cases ratio, coefficient of variation by lag (diag G):
  **0.0689 (lag 0)**, 0.0708 (lag 1), 0.0952 (lag 2), 0.1255 (lag 3). Two *independent* Poisson
  series would already give 0.074, so cases and deaths move **together** within a reporting
  window — they come out of the same daily sitrep.
- Trailing ratios at the anchor: 7 d **0.5033**, 14 d **0.4879**, 21 d **0.4838**, 28 d **0.4927**.
  The last four Sunday weeks average 0.484. Cumulative reported CFR 0.4833.

---

## 4. Method, and every judgment call in it

A Monte Carlo over the four reported increments, 160 000 paths, seed 20261006
(`numbers_forecast_2026-10-06.py`). Each parameter is named in the `P` block of that file with
the evidence it rests on written beside it, and echoed to
`reasoning/code/numbers_params_2026-10-06.json`.

### 4.1 Central level and growth — the arithmetic

**Growth.** `r_fit` is a weighted mean of the quasi-Poisson fits of §3.2:

```
r_fit = 0.20(+0.02136) + 0.25(−0.00747) + 0.30(−0.01495) + 0.25(−0.00748)
      = +0.004272 − 0.001868 − 0.004485 − 0.001871
      = −0.003950 /day      (weekly ×0.9727)
```

That blend is then **shrunk toward the naive persistence baseline** (r = 0), which is the single
most consequential judgment in this round:

```
r0 = (1 − GROWTH_PERSISTENCE_WEIGHT) × r_fit = 0.55 × (−0.003950)
   = −0.002173 /day        (weekly ×0.9849)
```

`GROWTH_PERSISTENCE_WEIGHT = 0.45` was **chosen by backtest**, not asserted
(`numbers_backtest_2026-10-06.py` PART A, 14 rolling origins, 46 scored case points spanning both
the July growth phase and the September decline):

| persistence weight | full-record case bias | +3/+4 case bias |
|---|---|---|
| 0.00 — pure fitted trend | −0.064 | −0.107 |
| **0.45 — shipped** | **+0.000** | **+0.000** |
| 1.00 — pure persistence | +0.073 | +0.115 |

An unshrunk trend systematically **over**-predicts (it over-extrapolates every swing); pure
persistence systematically **under**-predicts. The shrunk blend is unbiased over the record. This
is also the direction the published rolling-origin evaluation points: the naive 7-day baseline
beat every model on point accuracy for this outbreak, so the fitted trend must not get full
weight.

**Damping.** `DAMP = 0.85/week`: the drawn rate is multiplied by 0.85 each week
(`r_eff(t) = r·0.85^((t−1)/7)`), a standard damped trend applied symmetrically so a drawn
*rebound* damps as well. It is deliberately **not** a saturating level curve — the published
evaluation excluded the Gompertz model for the worst calibration of all candidates at every
horizon, so deceleration is applied to the *rate*, never imposed on the *level*.

**Level.** Each trailing-window mean rate is re-centred from its own midpoint (W/2 days before the
anchor) to the anchor at `r0`, then averaged:

| window | raw rate | re-centred to the anchor | weight |
|---|---|---|---|
| 7 d | 64.714/day | 64.224 | 0.40 |
| 10 d | 62.200/day | 61.528 | 0.25 |
| 14 d | 59.143/day | 58.250 | 0.20 |
| 21 d | 63.286/day | 61.858 | 0.15 |

```
L0 = 0.40(64.224) + 0.25(61.528) + 0.20(58.250) + 0.15(61.858) = 62.000 cases/day
```

i.e. 4.2% below the trailing-7-day rate, because the 10- and 14-day windows still contain the
trough. The weighting leans recent because the 7-day window is the published best point predictor
here, but does not go all the way, because the 7-day window currently sits on the three highest
days of the fortnight (76, 76, 66) and could be a transient.

**Death ratio.**

```
rho_raw = 0.20(0.5033) + 0.30(0.4879) + 0.30(0.4838) + 0.20(0.4927) = 0.4907
rho     = 0.4907 × RHO_ADJ(0.98) = 0.4809
```

`RHO_ADJ = 0.98` is a named, backtest-derived correction: a trailing-window ratio estimator lags a
ratio that is drifting down, and this one has drifted down over the outbreak
(0.573 → 0.536 → 0.523 → 0.471 → 0.497 → 0.467 → 0.501). Uncorrected, the estimator over-predicted
deaths by 2.6% over the full record and ~12% over the recent rounds; 0.98 lands `rho` at 0.4809,
between the trailing 21-day ratio (0.4838) and the mean of the last four Sunday weeks (0.484).
See §5 for the residual that was deliberately **not** corrected.

### 4.2 The stochastic structure

Per path:

1. **Level** multiplier `lognormal(0, LEVEL_LOGSD = 0.075)` — the four re-centred estimators span
   58.3–64.2/day (±5.3%), the sampling error of a 7-day mean at ~450/week is ±4.7%, and level and
   trend are not separately identified over a fortnight. Backtest-confirmed at 0.075.
2. **Growth** `r ~ r0 + 0.0170 · t₅` — `GROWTH_SD = 0.0170/day` with Student-t(5) tails. The four
   window estimates span 0.0363/day in sign-crossing disagreement; 0.0170 puts a 90% interval of
   roughly ×0.79 … ×1.27 on the weekly factor. This is the parameter that governs how fast the
   bands open with horizon, and the backtest raised it from the 0.0120 the window spread alone
   would imply because +3/+4 were otherwise under-covered.
3. **Random walk** on log-intensity, `RW_SD = 0.0145/day` — correlated drift a single growth rate
   cannot represent. It is the structural counterpart of the staggered provincial epidemics
   (Ituri declining, North Kivu post-peak, Haut-Uélé sustained, Tshopo re-igniting, two new zones).
4. **Regime shift**, one `lognormal(0, 0.050)` per path shared by all four windows and both
   metrics — a persistent step in reporting or ascertainment (surveillance, access, funding,
   security).
5. **Window reporting shock**, one `lognormal(0, WIN_SHOCK_SD = 0.100)` per window, **shared by
   cases and deaths** (same sitrep), drawn independently across windows. The observation-noise
   decomposition of §3.4 only supports ≈0.055 for ordinary weekly wobble; the backtest raised it
   to 0.100 because at 0.055 the intervals covered 46%/80% against 50%/90% nominal. The extra is
   short-horizon *structural* error — exactly what the published evaluation found when
   un-recalibrated 80% intervals covered 29–67%.
6. **Counting noise**: window total ~ NegBin(mean, k = `K_DAY_CASES`(36) × n_days), i.e. the
   measured daily dispersion aggregated over the window.
7. **Deaths**: `mean_d = rho_path × (lagged case intensity) × shock × regime × dev^0.85`, where
   `dev` is the realised case count divided by its own mean, `DEATH_LAG_DAYS = 1`, and the draw is
   near-Poisson given cases (`K_DAY_DEATHS = 120`). `DEATH_CASE_NOISE_SHARE = 0.85` is what makes
   deaths **track the realised noisy case count** rather than carrying independent noise — the
   observed ratio cv (0.069) is *below* what two independent Poisson series would give (0.074),
   so the coupling is near-total; 0.85 leaves a little independent movement.
   `rho` drifts at `RHO_BETA = −0.004`/week relative with a fat-tailed slope spanning both signs,
   plus `RHO_EPS_SD = 0.025` per-window noise, clipped to [0.25, 0.75].
8. **Bulk reclassification hazard** `0.0045/day` (one event in 142 days, discounted because 72
   dump-free days have followed and the suspected pipeline has shrunk), median size 250 extra
   cases with 60% of them deaths — the 2026-07-22 step's own within-step ratio was 236/369 = 0.640.

### 4.3 Dependence between horizons

The four intervals are **not independent**. Each path draws one level multiplier, one regime
shift, one growth rate and one continuous random walk, and the growth rate persists (damped)
across all four weeks, so a path that runs high at +1 tends to run high at +2…+4. That is why the
`new` bands widen with horizon while the `cumulative` bands widen *faster in absolute terms*:
errors compound along a path. The **window reporting shock is the one deliberately independent
component** — reporting wobble mostly re-allocates counts between weeks rather than creating
them, so it should partly average out in the cumulative.

Cumulative is accumulated **on each path** (`cum = anchor + cumsum(new)`) and only then quantiled.
Quantiles are therefore never added across horizons. Only at +1 does
`cumulative = anchor + new` hold quantile-by-quantile, and the generator rebuilds that identity
exactly after rounding; the validator confirms it at all 19 quantiles for both metrics.

### 4.4 Intervention effects within the window

Assessed at the population level and **not** added as a separate term, for two reasons.

*Pharmaceutical:* WHO's Rapid Risk Assessment v4 and DON618 both state there is **no licensed
vaccine and no specific licensed treatment for Bundibugyo virus disease** — the licensed Ebola
countermeasures are for a different species. There is therefore no vaccination-campaign
step-change to model in the next four weeks, and none was assumed.

*Non-pharmaceutical:* case finding, isolation, contact tracing (83.4% of contacts monitored) and
safe burial are already running, and their net effect is *already visible* in the fitted decline —
the ×0.95/week of §3.2 **is** the observed response effect. Adding a further effect on top would
double-count the same signal. The possibility of a *further* step gain (or loss, through the
insecurity and access constraints WHO flags) is carried in the growth distribution's spread and
in `REGIME_SHIFT_SD`, not asserted as a median. The series shows no step change — only a smooth
decline that stalled.

---

## 5. Calibration: the rolling-origin backtest

`numbers_backtest_2026-10-06.py` replays the **identical** generator at 14 historical pseudo
forecast dates (every Tuesday 2026-06-30 → 2026-09-29), each time using only the series truncated
at that date, re-deriving the anchor and horizons by the same rules, and scoring whatever
outcomes the series has since reported — 46 case points and 46 death points.

**Shipped parameter set:**

| | n | bias (mean log obs/median) | MAE (log) | cov50 | cov90 |
|---|---|---|---|---|---|
| cases, all rounds | 46 | **+0.027** | 0.223 | **0.54** | **0.89** |
| deaths, all rounds | 46 | **+0.055** | 0.256 | **0.50** | **0.91** |
| cases +1 / +2 / +3 / +4 | 13/12/11/10 | +0.040 / +0.020 / +0.027 / +0.018 | — | 0.46/0.58/0.55/0.60 | 0.85/0.92/0.91/0.90 |
| deaths +1 / +2 / +3 / +4 | 13/12/11/10 | +0.042 / +0.068 / +0.062 / +0.049 | — | 0.62/0.33/0.55/0.50 | 0.92/0.92/0.91/0.90 |
| cases, 2026-08-11 onward | 22 | −0.103 | 0.163 | 0.59 | 1.00 |
| deaths, 2026-08-11 onward | 22 | −0.138 | 0.169 | 0.59 | 1.00 |

PIT deciles: cases `[3,7,5,3,3,8,7,1,4,5]`, deaths `[1,9,5,6,2,7,3,3,3,7]` — close enough to flat
for 46 heavily overlapping points.

**How the parameters were reached.** With the measured observation noise alone
(`WIN_SHOCK_SD` 0.055, `GROWTH_SD` 0.0120) coverage was 46%/80% for cases and 41%/85% for deaths,
with per-horizon cov90 as low as 0.69 at +1. A 3×3 sweep over (`GROWTH_SD` × `WIN_SHOCK_SD`) and a
second over (`LEVEL_LOGSD` × `REGIME_SHIFT_SD`) showed the shortfall split into a **horizon-flat**
part (fixed by `WIN_SHOCK_SD` 0.055 → 0.100) and a **compounding** part (fixed by `GROWTH_SD`
0.0120 → 0.0170). Both were then confirmed jointly at 20 000 draws per origin.

**What was deliberately left uncorrected.** The full-record and recent-round biases have
**opposite signs** — deaths run ~5% *low* over the whole record and ~14% *high* over the rounds
since 2026-08-11, a gap of ~0.19 in log terms that no single multiplier can close. The recent-round
figure is also the less trustworthy of the two: its 22 points come from ~5 forecast dates, are
heavily overlapping, and almost all of its targets are the 2026-09-20 and 2026-09-27 trough weeks —
precisely the weeks the 2026-10-02 rebound has now called into question. Beyond `RHO_ADJ = 0.98`
no further death correction was applied. **Readers should treat the death medians as carrying a
mild upside-risk of over-prediction**, and note that the recent-regime cov90 of 1.00 means the
shipped bands are, if anything, wider than the stable late-September stretch alone would require.

That widening is intentional. Calibrating only to the recent regime would have been
overconfident; calibrating only to July — with its multi-day gaps, its reclassification step and
its explosive growth — would be absurdly wide for a series now reporting daily. The shipped width
sits where the full-record coverage lands on nominal.

---

## 6. The prior rounds, scored (`numbers_priorcheck_2026-10-06.py`)

| round | anchor | horizon | window | observed `new` | prior median | ratio | approx. percentile |
|---|---|---|---|---|---|---|---|
| 2026-09-15 | 09-12 | cases +1 (09-20) | 8 d | 533 | 686 | 0.78 | 5 |
| | | cases +2 (09-27) | 7 d | 383 | 626 | **0.61** | <5 |
| | | deaths +1 (09-20) | 8 d | 257 | 328 | 0.78 | <5 |
| | | deaths +2 (09-27) | 7 d | 192 | 296 | **0.65** | <5 |
| 2026-09-22 | 09-18 | cases +1 (09-27) | 9 d | 502 | 639 | 0.79 | 8 |
| | | deaths +1 (09-27) | 9 d | 248 | 301 | 0.82 | 13 |
| | | cases +2 (10-04) | 5 of 7 d | 326 | 355 (pro-rated) | 0.92 | 39 |
| **2026-09-29** | **09-26** | **cases +1 (10-04)** | **6 of 8 d** | **375** | **296 (pro-rated)** | **1.27** | **85** |
| | | **deaths +1 (10-04)** | **6 of 8 d** | **179** | **149 (pro-rated)** | **1.21** | **77** |

The 2026-09-29 round's +1 target (2026-10-04) is two days beyond the end of the current series, so
only a partial score is possible; over the 6 of its 8 days that are reported, the series ran
**62.5 cases/day against the 49.4/day its median implied**, and 29.8 deaths/day against 24.8.

**The pattern across three rounds is a whipsaw.** 09-15 and 09-22 both centred too high and were
beaten down by the mid-September fall (outturns at the 5th–13th percentile). 09-29 reacted, fitted
its central trend to that fall at ×0.869/week — and the series immediately rebounded, putting the
outturn at the 77th–85th percentile. **Chasing the most recent slope has now failed in both
directions, in consecutive rounds.**

**What changed this round as a result:**

1. **The central trend is explicitly shrunk toward persistence** (`GROWTH_PERSISTENCE_WEIGHT` 0.45)
   instead of being fitted to the most recent decline. The 09-29 round used an unshrunk fit of the
   recent window (×0.869/week); the backtest shows that procedure carries a −0.064 full-record bias
   and −0.107 at +3/+4, while the shrunk blend is unbiased. This is the direct fix for the
   09-29 miss.
2. **The growth estimate is a blend across four windows including the 14-day window**, which now
   reads ×1.161/week. A single-window central would be whichever sign that window happens to carry.
3. **The width was re-apportioned across horizons rather than scaled uniformly.** Per-horizon
   coverage showed +1 was the *most* under-covered in the old shape, so `WIN_SHOCK_SD` (horizon-flat)
   took most of the widening and `GROWTH_SD` (compounding) the rest. Net: the +1 band is slightly
   *narrower* than the 09-29 round's in log terms (log-sd 0.199 over 9 days vs 0.230 over 8) while
   +4 is wider (0.466 vs 0.409).
4. **The death ratio is estimated from four trailing windows with an explicit lag correction**
   (`RHO_ADJ`), rather than a single pinned value.

Comparing overlapping horizon dates, prior median → this round's median (cumulative cases):
2026-10-11 **8775 → 8993** (+218); 2026-10-18 **9059 → 9425** (+366); 2026-10-25 **9317 → 9854**
(+537). A consistent, evidence-driven upward revision, driven by a higher anchor (8442 vs 8067,
+375 already banked) and a much shallower assumed decline.

---

## 7. Tracing every CSV value

### 7.1 The deterministic central path (`numbers_trace_2026-10-06.py` §2)

`mu(t) = L0 · exp(Σ r0·0.85^((k−1)/7))` for k = 1…t, with L0 = 62.0004 and r0 = −0.002173:

| horizon | days | mu range | Σ mu = central `new` cases | ρ·Σ mu(t−1) = central `new` deaths | shipped median cases | shipped median deaths |
|---|---|---|---|---|---|---|
| +1 | 1–9 (9 d) | 61.866 → 60.903 | **552.3** | **266.2** | **551** | **265** |
| +2 | 10–16 (7 d) | 60.796 → 60.206 | **423.5** | **204.0** | **423** | **202** |
| +3 | 17–23 (7 d) | 60.115 → 59.619 | **419.0** | **201.8** | **419** | **199** |
| +4 | 24–30 (7 d) | 59.543 → 59.124 | **415.3** | **200.0** | **416** | **197** |

The simulated medians reproduce the deterministic path to within 0.2% for cases and 1.5% for
deaths (the small death gap is the median-vs-path shift of a right-skewed compounded
distribution, and is in the conservative direction).

Cumulative medians follow by path-wise accumulation, not by adding medians:
8442 + 551 = **8993** at +1 (this identity holds at *every* quantile, by construction);
then **9425**, **9854**, **10281**. Deaths: 4080 + 265 = **4345**, then **4551**, **4757**,
**4959**. The implied median deaths/cases per window is 0.481 / 0.478 / 0.475 / 0.474 — the
`RHO_BETA` drift, visible and small.

### 7.2 Where the named scenarios fall in the shipped distribution

Each scenario carries the trailing-7-day rate (64.714/day, midpoint 3.5 days before the anchor)
forward at a stated weekly factor (`numbers_trace_2026-10-06.py` §4–5):

| scenario | +1 | +2 | +3 | +4 | percentiles of `new` cases | +4 cumulative | pctile |
|---|---|---|---|---|---|---|---|
| 14-day QP fit continues (×1.161/wk) | 698 | 644 | 748 | 869 | 88 / 92 / 93 / 94 | 11 402 | 95 |
| flat persistence (×1.000/wk) | 582 | 453 | 453 | 453 | 61 / 60 / 59 / 58 | 10 383 | 58 |
| **shipped median** | **551** | **423** | **419** | **416** | **50 / 50 / 50 / 50** | **10 281** | **50** |
| 8-week regression (×0.951/wk) | 548 | 403 | 383 | 364 | 49 / 43 / 40 / 38 | 10 139 | 38 |
| 6-week regression (×0.939/wk) | 540 | 391 | 367 | 345 | 45 / 39 / 35 / 33 | 10 084 | 34 |
| 28-day QP fit (×0.901/wk) | 513 | 354 | 319 | 287 | 35 / 26 / 22 / 20 | 9 915 | 20 |
| 4-week regression (×0.864/wk) | 488 | 321 | 277 | 240 | 25 / 16 / 13 / 11 | 9 768 | 11 |

This is the single most useful table for judging the forecast. The median sits **between a
continued medium-run decline and flat persistence, nearer the latter** — which is exactly what
the shrinkage in §4.1 does. A reader who believes the 6–8 week trend will simply resume should
read the 33rd–40th percentile column; one who believes the rebound is real should read the
88th–94th.

### 7.3 Why the bands widen the way they do

| | +1 (9 d) | +2 | +3 | +4 |
|---|---|---|---|---|
| cases `new` 90% band | 405–779 | 261–705 | 223–803 | 194–898 |
| implied log-sd | 0.199 | 0.302 | 0.389 | 0.466 |
| deaths `new` 90% band | 192–378 | 124–339 | 105–387 | 90–433 |
| implied log-sd | 0.206 | 0.306 | 0.396 | 0.477 |

At +1 the width is dominated by the window reporting shock (0.100), the anchor-level uncertainty
(0.075) and counting noise; the trend has had only 9 days to diverge, but the interval is 29%
longer than a week, which adds to the *level* without adding much to the *relative* spread. From
+2 the persistent growth-rate uncertainty compounds and by +4 it dominates: the band spans
×0.47 … ×2.16 of the median. That is honest for a four-week-ahead reported count on a curve that
changed sign in the last fortnight — and it is **beyond the 21-day maximum horizon the published
rolling-origin evaluation of this outbreak recommends**, which is itself a reason the +4 band is
this wide.

Cumulative bands are proportionally far tighter (+4: 9604–11441 around 10281, ×0.93 … ×1.11)
because the 8442 already banked at the anchor is certain.

---

## 8. Key assumptions, and where the data are thin

1. **The decline has stalled rather than resumed or reversed.** The largest assumption. The data
   genuinely disagree: the 14-day window says +16%/week, the 28-day says −10%/week. The central
   path takes a shrunk blend (−1.5%/week before damping), which is nearly flat. If the 6–8 week
   trend simply resumes, +4 is ~345–364 (33rd–38th percentile); if the last week's rebound is
   real, ~870 (94th). Both are inside the band by design.
2. **No turning point is imposed, in either direction.** The growth random walk lets paths
   re-accelerate or break downward; nothing in the specification forces either.
3. **No saturating curve.** Explicitly rejected on published evidence for this outbreak.
4. **No pharmaceutical intervention effect** within the window — WHO states there is no licensed
   vaccine or specific treatment for this virus species. Non-pharmaceutical response effects are
   assumed to continue at their currently observed net strength, no more and no less.
5. **Reporting continues daily.** 57 uninterrupted days to the anchor. Ordinary wobble is covered
   by the window shock and a bulk reclassification by the dump hazard, but a *sustained* reporting
   breakdown — plausible given the insecurity and access constraints WHO flags — is outside the
   modelled range and would push outturns below the band.
6. **The reported deaths/cases ratio stays near 0.48.** Stable for five weeks (0.471, 0.497,
   0.467, 0.501, 0.479-partial) after falling from 0.573 in mid-August. A small continued downward
   drift is carried; the direction is genuinely ambiguous and the slope uncertainty spans both signs.

**Where the data are too thin for a confident answer, stated plainly:**

- **+4 is a 30-day horizon.** The published rolling-origin evaluation of this outbreak recommends
  21 days as the operational maximum and found 28 days had insufficient mature history. The +4
  row rests on a structural argument (compounding growth uncertainty) plus a backtest with only
  **10 non-overlapping +4 observations**, not on a well-sampled +4 error distribution.
- **The sign conflict between windows cannot be resolved from 142 daily totals.** Whether the
  2026-09-28 → 10-02 rise is a genuine resurgence, a catch-up after the 09-21/09-25 dip, or noise
  is not identifiable from the national series alone. The forecast does not claim to know; it
  spreads the distribution across all three.
- **No sub-national detail is in the reference series.** The provincial staggering that makes the
  national curve shallow (Ituri past peak, North Kivu past peak, Tshopo re-igniting, Bulu and
  Dungu new) is known only from WHO's narrative and is represented only crudely, through the
  random walk and the persistence shrinkage. A province-level model is not possible from this file.
- **The feed is revised retrospectively.** The suspected-isolation column for 2026-09-23…25 was
  revised from 453/446/474 to 893/848/828 between the prior round and this one, and a 2026-10-01
  sitrep was superseded on 2026-10-05. The confirmed series has been stable over the whole
  overlap, but a late revision to the confirmed counts would move the anchor itself and is not
  modelled.
- **Backtest coverage is estimated from 46 heavily overlapping points.** Full-record cov50/cov90
  of 0.54/0.89 (cases) and 0.50/0.91 (deaths) are close to nominal, but with ~12 effective
  independent observations the standard error on those numbers is several percentage points.

---

## 9. Self-check (`numbers_validate_2026-10-06.py` — **727 checks, 0 failures**)

- Header matches the required 27-field string **exactly**; **16 data rows**; `country` = `DRC`
  throughout; `forecast_date` = 2026-10-06 on every row.
- Anchor and horizons re-derived independently from the series, not read from the CSV:
  **2026-10-02 / 8442 / 4080**; 2026-10-11, -10-18, -10-25, -11-01; `days_from_anchor`
  9, 16, 23, 30.
- `new` at +1 covers the **9-day** bridging interval; +2…+4 each cover exactly 7 days.
- All 304 values are non-negative integers; every row ascends
  `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90`.
- Cumulative ≥ anchor at every quantile and non-decreasing across horizons at every quantile.
- `+1 cumulative = anchor + +1 new` at **all 19 quantiles**, both metrics.
- Every current-outbreak figure traces to `data/processed/DRC_numerical_data_daily.csv`; every web
  input is cited in §1.2 with its URL and publication date, and none of them supplied a count that
  the forecast depends on (both that quote a cumulative figure — DON618 for 2026-09-23 and ECDC
  for 2026-10-02 — agree with the in-repo series exactly).
