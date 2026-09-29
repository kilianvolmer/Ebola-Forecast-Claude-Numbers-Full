# DRC — reported confirmed case & death numbers forecast
## Round 2026-09-29 (2026 Bundibugyo ebolavirus outbreak)

**Output:** `forecasts/numbers/2026-09-29_full.csv` (16 rows, DRC only)
**Forecast date:** 2026-09-29 **Information cutoff:** 2026-09-29T01:00Z
**Anchor:** 2026-09-26 — cumulative confirmed **cases 8067**, cumulative confirmed **deaths 3901**

This forecasts **reported confirmed counts only** — what the national series will print.
It is not a forecast of true infections, of curve-shape/turning points, of geographic spread,
or of under-ascertainment. No under-reporting correction is applied anywhere.

---

## 1. Sources

### In-repo (the only source of current-outbreak figures)

| Source | Used for |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` (128 DRC rows, 2026-05-14 → 2026-09-26) | **Every** current-outbreak number in this forecast: anchor, levels, growth fits, dispersion, death:case ratio, backtest actuals. Columns used: `national_cumulative_confirmed_cases`, `national_cumulative_confirmed_deaths`; `national_suspected_cases_in_isolation` read only as a qualitative reporting-change flag (§7). |
| `forecasts/numbers/2026-09-22_full.csv` | Prior round, evaluated in §6. |
| `reasoning/2026-09-22_numbers-forecast-full.md` | Prior round's stated method (four-regime mixture, plateau weight 0.40, centre ≈ −0.0025/week), for the comparison in §6. |

### Web sources

**None were used.** This round's forecast is derived entirely from the in-repo series plus
general epidemiological knowledge and standard forecasting method. There are therefore no
external citations to give, and no current-outbreak figure in this document comes from
anywhere but the CSV above. (Bounded background research was permitted but optional; the
backtest in §5 showed the in-repo series alone supports a well-calibrated forecast, and
adding unvalidated external counts would have risked contaminating a series that is the
designated reference.)

### Code (all executed; all under `reasoning/code/`)

| Script | Role | Status |
|---|---|---|
| `reasoning/code/numbers_diag_2026-09-29.py` | Series diagnostics: anchor, gaps/artefacts, weekly increments, log-linear growth fits, dispersion, death:case ratios, horizons. | **Run** — output quoted throughout §3. |
| `reasoning/code/numbers_forecast_2026-09-29.py` | The generator. Monte Carlo (200,000 paths, seed 20260929), writes the CSV and `numbers_params_2026-09-29.json`. | **Run** — produced the shipped CSV. |
| `reasoning/code/numbers_backtest_2026-09-29.py` | Replays the identical `simulate()` at 12 historical anchors and scores bias/coverage/PIT. Writes `numbers_backtest_2026-09-29.json`. | **Run** — §5. |
| `reasoning/code/numbers_validate_2026-09-29.py` | Independently recomputes the anchor and horizons from the series and checks all 448 spec conditions on the CSV. | **Run — 448/448 passed.** |

No value in the CSV was typed by hand. Every figure is a quantile of the simulated joint
distribution, written by the generator.

---

## 2. Frame

- `anchor_date` = **2026-09-26**, the latest date ≤ cutoff on which the DRC series reports either
  cumulative confirmed metric. Both metrics report on that date, so both anchors share it.
- Horizons = the first four Sundays strictly after 2026-09-29:

| horizon | horizon_date | days_from_anchor | interval covered by `new` |
|---|---|---|---|
| +1 | 2026-10-04 | 8 | **8 days** (2026-09-27 … 2026-10-04) — bridging interval |
| +2 | 2026-10-11 | 15 | 7 days (2026-10-05 … 2026-10-11) |
| +3 | 2026-10-18 | 22 | 7 days (2026-10-12 … 2026-10-18) |
| +4 | 2026-10-25 | 29 | 7 days (2026-10-19 … 2026-10-25) |

The +1 interval is **8 days, not 7** — one day longer than a week. That is worth ~14% extra
count at +1 and is the main reason `new` at +1 (median 395 cases) is not simply the current
weekly rate.

---

## 3. What the series says

### 3.1 Sunday-ending weekly confirmed increments (from `numbers_diag_2026-09-29.py`)

| week ending | new cases | new deaths | deaths/cases |
|---|---|---|---|
| 2026-08-16 | 640 | 367 | 0.573 |
| 2026-08-23 | 563 | 302 | 0.536 |
| 2026-08-30 | 516 | 270 | 0.523 |
| 2026-09-06 | 586 | 276 | 0.471 |
| 2026-09-13 | 572 | 284 | 0.497 |
| 2026-09-20 | 475 | 222 | 0.467 |
| *partial, 6 d to 2026-09-26* | *334 (55.7/day)* | *169 (28.2/day)* | *0.506* |

The July plateau/growth phase has given way to a **decline that has strengthened**. The
last full week (475) is the lowest since mid-July, and the six days since are running lower
still (55.7 cases/day vs 67.9/day in the week ending 09-20).

### 3.2 Growth fits

Weighted log-linear regressions of per-day reported increments on time, evaluated at the anchor
(gap-weighted, so multi-day reporting gaps are not over-counted):

| window | level at anchor | weekly factor |
|---|---|---|
| 14 d | 53.60 cases/day | 0.885 |
| 21 d | 51.68 cases/day | 0.835 |
| 28 d | 55.95 cases/day | 0.891 |

Blended (`LEVEL_FIT_WEIGHTS` 0.40/0.40/0.20; `GROWTH_FIT_WEIGHTS` 0.35/0.35/0.30):

- **L0 = 53.30 reported confirmed cases/day at the anchor**
- **central weekly factor r = 0.8691** (slope −0.020049/day)

Cross-check: the raw trailing 7 days (09-19→09-26) gave 395 cases = 56.4/day; discounting to the
anchor at the fitted slope, 56.4 × exp(−0.020049 × 3.5) = 52.6/day. The independent 14 d and 21 d
fits agree to ~4%. The anchor level is well pinned down; the **growth rate** is where the
uncertainty lives.

### 3.3 Reporting artefacts checked

- **One backlog dump** in the whole series: 2026-07-22, +369 cases in one day against a trailing
  mean of 55.5/day (≈6.6 days' worth). This is modelled explicitly (§4), not smoothed away.
- **Reporting gaps** (2-3 day) occurred repeatedly through July and early August; since 2026-08-06
  reporting has been daily and uninterrupted for cases. Deaths have one blank day (2026-09-16).
  The fits gap-weight increments so these do not distort the slope.
- **No right-truncation adjustment is applied.** The series is a cumulative sitrep ledger, and
  the anchor row (2026-09-26) shows no sign of being a partial count — its increment (+78 cases,
  +49 deaths) is at/above the local mean, not below it.

### 3.4 Death:case ratio

Reported deaths track reported cases closely. Over the trailing 21 days, lag-matched by 2 days:
**ρ = 0.4808**. The weekly ratio has drifted down over six weeks (0.573 → 0.467), which is why a
21-day rather than 28-day window is used (§4). Cumulative reported CFR at the anchor is
3901/8067 = **0.4836**.

---

## 4. Method and the judgment calls in it

Monte Carlo over daily reported increments, 200,000 paths. Full parameter listing with inline
justification is at the top of `numbers_forecast_2026-09-29.py`; each is echoed into
`reasoning/code/numbers_params_2026-09-29.json`.

**Cases.** `new_c(t) ~ NegBin(μ_c(t) · R_h, k_c)` where `log μ_c` follows the weekly log growth
rate `g`, itself a damped random walk:

```
g(week 0) = log(0.8691) + N(0, 0.110)
g(week w) = g(w-1) + 0.25 · (log(0.95) − g(w-1)) + ε_w
```

**Deaths.** `new_d(t) ~ NegBin(ρ_p · μ_c(t − 2) · R_h · D_h, k_d)`. Deaths are driven by the
*smooth* lagged case intensity, not the realised noisy case draw — otherwise case observation
noise would be counted twice. The two metrics share `g` and share the interval reporting factor,
which is what couples them.

### The judgment calls, named

| Parameter | Value | What it rests on |
|---|---|---|
| `GROWTH_LONGRUN_WEEKLY` / `GROWTH_REVERSION_PER_WEEK` | 0.95 / 0.25 | **The main structural judgment.** The fitted decline (0.869/week) is allowed to *flatten* toward 0.95/week rather than persist. Late-phase EVD outbreaks characteristically develop a slow tail of residual transmission chains rather than decaying geometrically to zero. Imposing continued 13%/week decline out to +4 would be an extrapolation the data cannot support. Resulting weekly factors: **0.869, 0.889, 0.904, 0.915**. |
| `GROWTH_LOG_SD_INIT` | 0.110 | Backtest-calibrated (§5). 90% interval on the weekly factor ≈ ×0.83…×1.20. |
| `GROWTH_INNOV_SD_WEEKLY`, `_FAT_PROB`, `_FAT_MULT` | 0.055, 0.10, 2.5 | Trajectory genuinely changes week to week; the 10%/×2.5 mixture gives honest tails for flare-ups or an abrupt control gain. |
| `REPORT_INTERVAL_LOG_SD_COMMON` / `_DEATHS_EXTRA` | 0.17 / 0.06 | **Backtest-derived, and the single most important width parameter.** See §5. Shared between metrics within an interval (same sitrep), drawn independently across intervals. |
| `NB_K_CASES_DAILY` / `NB_K_DEATHS_DAILY` | 35 / 20 | Measured daily dispersion over the trailing 42 days implied k ≈ 38.6 / 21.6; rounded down (more noise). |
| `RATIO_TRAILING_WINDOW_DAYS` / `DEATH_LAG_DAYS` | 21 / 2 | 21 d because the weekly ratio is drifting down and 28 d is partly stale; 2 d because cases and deaths flow through the same daily sitrep, so the lag is short. Sensitivity tested (§5) — the ratio window moves the death median by only ~1%. |
| `RATIO_LOG_SD` / `RATIO_DRIFT_SD_WEEKLY` | 0.085 / 0.035 | Spans the recent weekly range (0.467–0.506) and lets ρ keep drifting. **No deterministic drift** is imposed: the direction is genuinely ambiguous. |
| `BACKLOG_PROB_PER_WEEK`, size 1.5–6.5 days | 0.055 | One dump in ~19 weeks of series. Deaths follow the dump. |

### Intervention effects

No separate intervention term is added. The decline in §3.1 is *already* the observable net
effect of whatever response is in place, and the fitted `r = 0.869` absorbs it. Adding a further
pharmaceutical or non-pharmaceutical effect on top would double-count the same signal. The
question was assessed at the population level only — whether a *further* measurable step-change
in reported counts within four weeks is supported — and the series shows no step change, only a
smooth strengthening decay. That possibility is instead carried in the downside of the growth
distribution (`GROWTH_INNOV_FAT_MULT` allows an abrupt control gain), not asserted as a median.

### Dependence between horizons

The four intervals are **not independent**. Each path draws one anchor level and one growth
trajectory, and the growth rate persists (damped) across all four weeks, so a path that runs
high at +1 tends to run high at +2…+4. This is why the `new` quantiles widen with horizon while
the `cumulative` quantiles widen *faster* than the `new` ones: errors compound along a path.
The interval reporting factor `R_h` is the one deliberately *independent* component — reporting
wobble mostly re-allocates counts between weeks rather than creating them, so it should partly
average out in the cumulative, which is the conservative choice there.

Cumulative is accumulated **on each path** (`cum = anchor + cumsum(new)`) and only then quantiled.
Quantiles are therefore not added across horizons; only at +1 does cumulative = anchor + new hold
quantile-by-quantile, and the generator rebuilds that identity exactly after rounding.

---

## 5. Calibration: the backtest

`numbers_backtest_2026-09-29.py` replays the **identical** `simulate()` at 12 historical Tuesday
anchors (2026-06-30 → 2026-09-22), each time using only the series truncated to that anchor, and
scores the predictive distributions against what was subsequently reported (84 metric × horizon
points).

**First run, before calibration** (`REPORT_INTERVAL_LOG_SD_COMMON` absent, `GROWTH_LOG_SD_INIT`
0.085): median bias ≈ 0 (cases +0.005, deaths +0.016) but **coverage badly short — cov50 26%/38%,
cov90 71%/71%**, with a U-shaped PIT. The central trend was right; the intervals were far too narrow.

The missing variance was diagnosed as neither daily noise nor trend: the shortfall was roughly
*constant across horizons* (implied predictive log-sd 0.143 at +1 vs ~0.31 empirical), which is the
signature of a **whole-interval multiplier** — reporting effort, sitrep batching and data
reconciliation move every day of a reporting week together. Adding one parameter of sd ≈ 0.14 was
predicted to fix all four horizons simultaneously, and a 36-cell sweep over
(ratio window × reporting sd × fat-tail multiplier × growth sd) confirmed it.

**Shipped parameter set:**

| | bias (log) | cov50 | cov90 |
|---|---|---|---|
| cases, all 12 rounds | **+0.002** | 45% | 83% |
| deaths, all 12 rounds | **−0.004** | 50% | 81% |
| cases, 2026-08-11 onward (n=18) | +0.018 | 61% | 100% |
| deaths, 2026-08-11 onward (n=18) | −0.075 | 61% | 100% |

PIT histograms are now close to flat (cases `[5,5,4,0,7,2,2,8,5,4]`).

**How the two regimes were weighed.** The July rounds (growth phase, multi-day reporting gaps, the
backlog dump) carry empirical error sd ~0.47–0.50 and remain under-covered at 71%/67% no matter
how the parameters are set; the Aug-11-onward rounds — the regime that actually resembles now —
carry sd ~0.19–0.20 and are covered at or above nominal. **The shipped width sits between them,
deliberately.** Calibrating to the recent regime alone would be overconfident (only 3–6 overlapping
points per horizon, all drawn from one unusually stable stretch); calibrating to the July regime
would be absurdly wide for an outbreak now reporting daily and declining smoothly. Full-period
cov90 of 81–83% against a nominal 90% is a known, accepted shortfall attributable to the July phase.

**Residual known bias:** death medians run ~7.5% high in the recent regime (−0.075). This was
*not* fully corrected. Shortening the ratio window from 28 d to 21 d recovered only ~0.004 of it
(the sweep showed 14 d → −0.065, 21 d → −0.074, 28 d → −0.078), so the bias is not a ρ-window
artefact; with 18 overlapping points from 6 rounds it is not statistically distinguishable from
zero, and it has the opposite sign to the case bias. Correcting it further would have been
overfitting. Readers should treat the death medians as very slightly conservative (high).

---

## 6. The prior round (2026-09-22), scored

Prior anchor 2026-09-18: cases 7614, deaths 3676. Its +1 horizon was 2026-09-27 (9 days) —
**one day beyond the end of the current series**, so only a partial score is possible.

Observed over the 8 of those 9 days that are now reported (2026-09-18 → 2026-09-26):
- cases 8067 − 7614 = **+453**
- deaths 3901 − 3676 = **+225**

Pro-rating the prior medians to the same 8 days (639 × 8/9 = 568 cases; 301 × 8/9 = 268 deaths):

| metric | prior median (8-day equiv.) | observed | ratio |
|---|---|---|---|
| cases | 568 | 453 | **0.80** |
| deaths | 268 | 225 | **0.84** |

The prior **over-predicted by 16–20%**, and the outturn landed between its 5th and 25th
percentiles on both metrics — inside the 90% band, outside the 50% band.

**Why, and what changed.** The prior round centred on a *plateau*: its reasoning file gives a
four-regime mixture with plateau weight 0.40 and a centre of ≈ −0.0025/week, i.e. essentially flat.
The series had in fact already turned. This round makes three changes:

1. **The central trend is fitted to the recent decline, not mixed toward flat** — 0.869/week rather
   than ≈1.00/week. The backtest confirms this fitting procedure is unbiased over 12 rounds
   (bias +0.002) rather than merely plausible.
2. **The interval-reporting variance component was added**, fixing coverage that was too narrow
   (§5). The prior round had also widened its bands; this round widens them for a *diagnosed*
   reason and verifies the result out of sample.
3. **The death:case ratio window was shortened** to track its downward drift.

Net effect, comparing overlapping horizon dates (prior median → this round's median, cumulative cases):
2026-10-04: 8750 → **8462** (−288); 2026-10-11: 9240 → **8775** (−465); 2026-10-18: 9718 → **9059** (−659).
A consistent, evidence-driven downward revision.

---

## 7. Tracing the CSV numbers

### Median path arithmetic (cases)

L0 = 53.3049/day; weekly factors 0.8691 (wk0), 0.8886 (wk1), 0.9036 (wk2), 0.9150 (wk3), 0.9236 (wk4);
daily log rates a = log(factor)/7. Summing μ_c(t) = μ_c(t−1)·exp(a) over each interval:

| interval | days | deterministic sum | CSV median |
|---|---|---|---|
| +1 | 1–8 (8 d) | 344.6 (days 1–7) + 45.5 (day 8) = **390.2** | **395** |
| +2 | 9–15 | 257.7 + 40.6 = **298.3** | **303** |
| +3 | 16–22 | 231.5 + 36.7 = **268.2** | **272** |
| +4 | 23–29 | 210.9 + 33.7 = **244.5** | **249** |

The 1–2% gap between the deterministic path sum and the simulated median is Monte-Carlo plus the
fact that the median of the path *distribution* is not exactly the deterministic path — expected,
and small.

Deaths, +1, as a worked example: ρ × Σ μ_c(t−2) for t = 1…8 = 0.4808 × 406.0 = **195.2** against a
CSV median of **198**.

Cumulative medians follow: 8067 + 395 = 8462; + 303 = 8765 (CSV 8775, from path-wise accumulation
rather than adding medians — the difference is exactly the point of §4's dependence note);
and 3901 + 198 = 4099 for deaths at +1.

### Why the intervals widen the way they do

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases `new` 90% band | 277–591 | 192–492 | 156–487 | 128–492 |
| implied log-sd | ≈0.23 | ≈0.29 | ≈0.35 | ≈0.41 |

At +1 the width is dominated by the interval reporting factor (0.17) and daily noise; the level is
well pinned and the trend has had only 8 days to diverge — but the 8-day (not 7-day) bridging
interval adds a little. From +2 onward the *persistent* growth-rate uncertainty compounds, and by
+4 it dominates: the 90% band spans roughly ×0.51…×1.98 of the median, which is the honest range
for a four-week-ahead epidemic count. Cumulative bands are proportionally much tighter (at +4,
8933–9919 around 9317, ×0.96…×1.06) because the 8067 already banked at the anchor is certain.

---

## 8. Key assumptions, and where the data are thin

1. **The decline continues but flattens.** The single biggest assumption. If the current 13%/week
   decay simply persisted to +4, that week's cases would be **222** rather than 249; if the outbreak
   instead plateaued at the anchor rate, **373**. Both sit comfortably inside the +4 90% band
   (128–492) — at roughly its 38th and 84th percentiles — which is the intended behaviour: the
   band is wide enough that neither a continued geometric decline nor an outright plateau would
   be a surprise, while the median sits between them, nearer the decline.
2. **No turning point is imposed.** The data show a smooth, strengthening decay, not a break. A
   turning point is neither forced in nor ruled out — the growth random walk lets paths re-accelerate.
3. **Reporting continues at its current daily cadence.** Since 2026-08-06 case reporting has been
   uninterrupted. A reversion to the multi-day gaps of July would shift counts between horizons;
   the interval reporting factor covers ordinary wobble, the backlog component covers a dump, but a
   sustained reporting breakdown is outside the modelled range.
4. **The reported death:case ratio stays near 0.48.** No deterministic drift imposed despite a
   visible downward trend, because the mechanism is ambiguous.
5. **Thin evidence — flagged honestly:**
   - *Four-week-ahead spread.* Only 3 non-overlapping +4 observations exist in the recent regime.
     The +3/+4 widths rest on a structural argument (compounding growth uncertainty) plus the
     full-period backtest, not on a well-sampled +4 error distribution.
   - *The suspected-case census halved.* `national_suspected_cases_in_isolation` drops from 885
     (2026-09-22) to 453 / 446 / 474 (09-23 → 09-25). This does not enter the confirmed series and
     so does not enter the forecast, but it is a large, unexplained change in the surveillance
     denominator within days of the anchor. It could mean genuinely fewer suspects entering
     isolation (supporting the decline), or a change in triage/case definition or reduced
     detection (which would depress *reported* confirmations without the epidemic having fallen
     as fast). It cuts both ways, and no attempt was made to adjust for it — it is one reason not
     to narrow the bands further.
   - *Deaths at long horizons* inherit all case uncertainty plus ρ uncertainty, and carry the
     residual ~7.5% recent-regime high bias noted in §5.
6. **No external data.** No web source was consulted, so no external figure can contradict or
   corroborate the series. Where another source disagrees with `DRC_numerical_data_daily.csv`,
   the CSV governs by construction here.

---

## 9. Self-check

Run via `reasoning/code/numbers_validate_2026-09-29.py` — **448/448 checks passed**:

- Header matches the required 27-field string exactly; **16 data rows**; `country` = DRC throughout.
- Anchor and horizons independently recomputed from the series: 2026-09-26 / 8067 / 3901;
  2026-10-04, -10-11, -10-18, -10-25; days_from_anchor 8, 15, 22, 29.
- All values non-negative integers; every row ascending `lo90 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90`.
- `new` at +1 covers the 8-day bridging interval; +2…+4 each cover exactly 7 days.
- Cumulative ≥ anchor at every quantile and non-decreasing across horizons at every quantile.
- `+1` cumulative = anchor + `+1` new at **every one of the 19 quantiles**, both metrics.
- Every current-outbreak figure traces to `data/processed/DRC_numerical_data_daily.csv`; no web
  inputs were used, so there are none to cite.
