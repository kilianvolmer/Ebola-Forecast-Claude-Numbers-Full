# DRC — reported confirmed case & death numbers forecast
## Round 2026-10-13 (2026 Bundibugyo virus disease outbreak)

**Output:** `forecasts/numbers/2026-10-13_full.csv` — 16 rows, DRC only
**Forecast date:** 2026-10-13  **Information cutoff:** 2026-10-13 (pipeline shared issue time)
**Anchor:** 2026-10-10 — cumulative confirmed **cases 8978**, cumulative confirmed **deaths 4336**

This forecasts **reported confirmed counts only** — what the national series will print on
2026-10-18, -10-25, -11-01 and -11-08. It is not a forecast of true infections, of curve shape or
turning points, of geographic spread, or of under-ascertainment. No under-reporting correction is
applied anywhere. No clinical, laboratory, diagnostic, treatment or sample-handling content enters
at any point; the only non-repository material used is population-level epidemiology, programme
status and forecasting methodology.

---

## 1. Sources

### 1.1 In-repo — the only source of current-outbreak figures

| File | What it was used for |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` (141 DRC rows, 2026-05-14 → 2026-10-10; 139 carry both confirmed metrics) | **Every** current-outbreak number in this document: the anchor, all levels, all growth fits, dispersion, the death:case ratio, the reporting-gap census, and every backtest actual. Columns used: `national_cumulative_confirmed_cases`, `national_cumulative_confirmed_deaths`. |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance of the series (INRB-UMIE/BDBV2026-Data GitHub feed, with INSP sitrep fallback). Confirms the final row is a fallback parse of **INSP SitRep n°149 of 2026-10-10** giving 8978 / 4336 — i.e. the anchor is the end of the feed, not a truncation of mine. |
| `data/processed/outdated_INSP_reports.csv` | Evidence that the feed is **retrospectively revised**: five sitreps have been superseded, most recently n140 (2026-10-01) on 2026-10-05. See §3.4. |
| `forecasts/numbers/2026-07-28_full.csv` … `2026-10-06_full.csv` and the matching `reasoning/*_numbers-forecast-full.md` | The ten prior rounds of this task, scored in §6. No `prior_forecasts/` mount is present in this repository, so the in-repo copies are what was compared. |

### 1.2 Web — qualitative, programme and methodological context only, never a count

| Source | Published / retrieved | What it contributed |
|---|---|---|
| [ECDC — Ebola outbreak in DRC and Uganda](https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda) | page last updated 2026-10-12 13:35 (pre-cutoff) | 8978 confirmed cases / 4336 deaths as of 2026-10-10 — **identical to the in-repo anchor**; 64 new confirmed cases and 21 deaths on 2026-10-10 — identical to the in-repo daily increment; **65 of 167 health zones in 7 provinces** affected (DON618 had 63 zones on 2026-09-25, so geographic expansion is continuing); Ituri still the most affected province; data "under continuous review and harmonisation", i.e. revisable. |
| [ECDC Communicable Disease Threats Report, week 41 2026](https://www.ecdc.europa.eu/sites/default/files/documents/communicable-disease-threats-report-week-41-2026.pdf) | week 41 (3–9 Oct 2026) | 8728 confirmed cases / 4205 deaths as of 2026-10-06 — **identical to the in-repo row for 2026-10-06**; seven provinces affected; Kenya announced its first confirmed imported case on 2026-10-06 (a spillover item, not a DRC count, and it enters this forecast only as a reason to expect continued intensity of international attention and surveillance). |
| [UKHSA — Outbreaks under monitoring, week 40 (ending 4 Oct 2026)](https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-40-week-ending-4-october-2026) | week ending 2026-10-04 | 8603 confirmed cases / 4148 deaths as of 2026-10-04, an increase of 487 cases and 224 deaths on the previous week — **identical to the in-repo rows for 2026-09-27 → 2026-10-04**. DRC outbreak remains a PHEIC (Emergency Committee of 2026-08-18). |
| [GNA/Xinhua — "New Ebola vaccine trials begin in Uganda amid deadly DR Congo outbreak"](https://gna.org.gh/2026/10/new-ebola-vaccine-trials-begin-in-uganda-amid-deadly-dr-congo-outbreak/) | 2026-10-09 | Population-level programme status used in §5: **no specifically approved vaccine or treatment** exists for Bundibugyo virus (Ervebo is licensed against Zaire ebolavirus); in DRC **7 775 health and frontline workers** had been vaccinated under a compassionate-use programme as of 2026-10-07, plus 848 under the BRAVO research protocol, **which is suspended for supply shortages**; candidate-vaccine Phase Ib trials started in **Uganda** on 2026-10-06/07. |
| [WHO DON 2026-DON618](https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618) (as quoted in this repository's 2026-10-06 round) | 2026-09-25, data to 2026-09-23 | 7890 / 3799 for 2026-09-23 — identical to the in-repo row. Qualitative: Ituri declining gradually from its mid-August peak but still at elevated levels; North Kivu peaked mid-September; Haut-Uélé sustained; **Tshopo showing renewed transmission**; 83.4% of contacts monitored; conflict, insecurity and displacement degrade surveillance. No newer DON was published before the cutoff (searched 2026-10-13). |
| [medRxiv 10.64898/2026.07.28.26359159v1](https://www.medrxiv.org/content/10.64898/2026.07.28.26359159v1.full) (as quoted in this repository's 2026-10-06 round) | preprint 2026-07-28 | Rolling-origin evaluation of short-term forecast models for **this** outbreak: the naive "recent seven-day mean increment" baseline had the **best point accuracy** for confirmed cases at 7/14/21 days; the saturating **Gompertz curve was the worst-calibrated candidate at every horizon** (0–34% empirical coverage against 80% nominal); un-recalibrated 80% intervals decayed to 29% coverage at 21 days; **21 days is the recommended operational maximum horizon**. |

**Every external figure that quotes a cumulative count agrees with the in-repo series exactly**
(8603/4148 at 2026-10-04, 8728/4205 at 2026-10-06, 8978/4336 at 2026-10-10). There is **no source
disagreement to report** this round. Nothing operational, biological or clinical was read, retained
or used from any of these sources.

### 1.3 Code — all under `reasoning/code/`, all executed

| Script | Role |
|---|---|
| `numbers_diag_2026-10-13.py` | Series diagnostics A–J: frame, gap-aware intervals, weekly totals, trailing-window rates, interval-censored quasi-Poisson growth fits over nine windows, weekly-total regressions, dispersion, death:case ratios, backlog-dump scan. Quoted throughout §3. |
| `numbers_priorcheck_2026-10-13.py` | Scores all ten prior rounds of this task against what the series has since reported (§6). |
| `numbers_model_2026-10-13.py` | **The model.** Holds the named `PARAMS` block, the estimator (`estimate`) and the Monte Carlo (`simulate`). Imported identically by the generator and the backtest, so the backtest scores exactly the procedure that ships. |
| `numbers_backtest_2026-10-13.py` | Rolling-origin backtest at 15 historical pseudo-forecast dates (2026-06-30 → 2026-10-06). PART A scores candidate central paths deterministically; PARTS B–E score the full predictive distribution (bias, 50%/90% coverage, PIT) and sweep the width parameters. **This chose `GROWTH_PERSISTENCE_WEIGHT`, `GROWTH_SD`, `WIN_SHOCK_SD` and `RHO_ADJ`.** |
| `numbers_sweep_2026-10-13.py` | The wider width sweeps (PARTS F–H) that the first sweep showed were needed. |
| `numbers_windowcheck_2026-10-13.py` | Sensitivity of the central path to the growth-window weight set, plus the named-scenario percentile table of §7.2. |
| `numbers_forecast_2026-10-13.py` | **The generator.** Writes the shipped CSV and `numbers_params_2026-10-13.json`. |
| `numbers_trace_2026-10-13.py` | The traceability dump quoted in §7: band widths, horizon dependence, comparison with the prior round, tail probabilities. |
| `numbers_validate_2026-10-13.py` | Independent self-check: re-derives the anchor and horizons from the series and tests every specification condition on the CSV. **1401 checks, 0 failures.** |

**No value in the CSV was typed by hand.** Every figure is a quantile of the simulated joint
distribution, written by the generator. Run as `python3.13 reasoning/code/numbers_forecast_2026-10-13.py`
(the environment's `python3` is 3.11 without numpy; 3.13 has it).

---

## 2. Frame

- **`anchor_date` = 2026-10-10**, the latest date ≤ the cutoff on which the DRC series reports either
  cumulative confirmed metric. Both metrics report on that date, so both anchors share it:
  **cases 8978, deaths 4336** (cumulative reported CFR 4336/8978 = **0.4830**).
- Horizons = the first four Sundays strictly after 2026-10-13 (a Tuesday):

| horizon | `horizon_date` | `days_from_anchor` | interval that `new` covers |
|---|---|---|---|
| +1 | 2026-10-18 | **8** | **8 days**, 2026-10-11 … 2026-10-18 — the bridging interval |
| +2 | 2026-10-25 | 15 | 7 days, 2026-10-19 … 2026-10-25 |
| +3 | 2026-11-01 | 22 | 7 days, 2026-10-26 … 2026-11-01 |
| +4 | 2026-11-08 | 29 | 7 days, 2026-11-02 … 2026-11-08 |

The +1 interval is **8 days, not 7** — 14% longer than a week. That is why the +1 `new` median
(519 cases) sits above the +2…+4 medians (457) even though the central path is essentially flat;
520/8 = 65.0/day against 457/7 = 65.3/day. All four frame values were re-derived independently from
the series by `numbers_validate_2026-10-13.py` and matched.

---

## 3. What the series says

### 3.1 A plateau at a lower level: the October rebound has unwound

Rolling 7-day totals ending each day (diag C; gaps filled by linear interpolation of the cumulative,
which is the only interpolation used anywhere and never touches the anchor):

| 7 days ending | 09-20 | 09-25 | 09-27 | 10-02 | 10-04 | **10-06** | 10-08 | **10-10** |
|---|---|---|---|---|---|---|---|---|
| cases | 475 | **375** | 383 | 453 | 487 | **504** | 476 | **455.5** |
| deaths | 222 | **176** | 192 | 228 | 224 | 223 | 236 | **222** |

The 7-day case total bottomed at 375 on 2026-09-25, rebounded to a local high of 504 on 2026-10-06 —
the fact that dominated the previous round — and has since **given about half of that rebound back**,
to 455.5 at the anchor. Deaths did the same (176 → 236 → 222).

Anchor-aligned (Saturday-ending) weekly totals put the same thing in level terms:

| week ending | 08-22 | 08-29 | 09-05 | 09-12 | 09-19 | 09-26 | 10-03 | **10-10** |
|---|---|---|---|---|---|---|---|---|
| cases | 569 | 527 | 563 | 596 | 472 | 395 | 455.5 | **455.5** |
| deaths | 317 | 269 | 264 | 300 | 224 | 202 | 213 | **222** |
| deaths/cases | 0.557 | 0.510 | 0.469 | 0.503 | 0.475 | 0.511 | 0.468 | **0.487** |

Read as two non-overlapping blocks: the four weeks ending 2026-09-12 averaged **563.75**
cases/week, the four weeks ending 2026-10-10 averaged **444.5** — a step down of 21.2% over the four
weeks between the block midpoints, i.e. 0.7885^(1/4) = **×0.943/week**. But *within* the last four
weeks (472, 395, 455.5, 455.5) there is no trend at all. The honest reading is
**one step down in late September onto a new plateau of ≈455 cases and ≈215–222 deaths per week**,
not a steady exponential decay.

The last six reported intervals, per day: 76, 76, 66 (to 10-02), 80.5 (2-day), 62, 63, 62.0 (3-day),
64 cases; deaths 36, 24, 38, 34, 30, 27, 36.7, 21.

### 3.2 The growth windows disagree in sign, and they disagree *because of where they start*

Interval-censored quasi-Poisson log-linear fits of the reported increments, evaluated at the anchor
(gap-weighted, so the 2–3-day reporting gaps do not bend the slope; the 2026-07-22 reclassification
interval dropped) — diag E:

| window | cases r/day | weekly factor | t | | window | cases r/day | weekly factor | t |
|---|---|---|---|---|---|---|---|---|
| 10 d | **−0.02607** | ×0.833 | −2.03 | | 28 d | +0.00149 | ×1.010 | +0.32 |
| 14 d | +0.00608 | ×1.043 | +0.50 | | 35 d | −0.00786 | ×0.946 | −2.33 |
| 17 d | +0.00920 | ×1.067 | +0.94 | | 42 d | −0.00777 | ×0.947 | −3.13 |
| 21 d | **+0.01214** | ×1.089 | +1.68 | | 56 d | −0.00563 | ×0.961 | −3.62 |
| 24 d | +0.00642 | ×1.046 | +1.12 | | | | | |

The sign flips twice. It flips because of window *alignment*, not because of new information: the
10-day window **starts on the 10-01/10-02 rebound peak and ends on the quiet anchor**, so it reads
−17%/week; the 21-day window **starts on 09-19 and so opens inside the 09-21…09-25 trough**, and the
14-day window opens on 09-26, two days after it, so they read +4% to +9%/week;
only the 35–56-day windows are long enough to average over both and they settle at **−4% to −5%/week**
with t-statistics of −2.3 to −3.6. Log-linear regressions on Sunday-ending weekly totals say the same
from the other side: ×1.013/wk over 3 weeks, ×0.933 over 4, ×0.926 over 5, ×0.951 over 6, ×0.957 over
7, ×0.952 over 8, ×0.969 over 10 (diag F).

**So: a medium-run decline of roughly −4 to −5%/week that has flattened out over the last month.**
No single window is the answer, which is precisely why §4 averages across six of them and then shrinks.

### 3.3 Dispersion, and how deaths move with cases

- Daily increments (1-day intervals only, diag G): over 21 days cases mean 59.9, variance 138.1 →
  implied negative-binomial **k = 46**; deaths mean 28.7, variance 64.5 → k = 23. Over 28 days:
  cases k = 51.5, deaths k = 37.9. `K_DAY_CASES` is set to **45**, between the two case readings.
- Weekly case totals scatter about a fitted exponential with log-sd 0.114 over 8 weeks and 0.137
  over 6; deaths 0.098 and 0.110 (diag F). Pure Poisson at a 455-case week would give only 0.047.
- Deaths/cases over matched windows is flat across every trailing length at the anchor:
  7 d **0.4874**, 10 d 0.4690, 14 d **0.4775**, 21 d **0.4877**, 28 d **0.4843**, 35 d 0.4890 —
  a spread of 0.019 across a five-fold range of window lengths. Cumulative reported CFR 0.4830.
  The last eight Sunday weeks give 0.573, 0.536, 0.523, 0.471, 0.497, 0.467, 0.501, 0.460: the ratio
  **fell through mid-August and has been stable at 0.46–0.50 for seven weeks**.

### 3.4 Reporting artefacts checked

- **One bulk reclassification in the whole 150-day record** (diag I): 2026-07-22, +369 cases and
  +236 deaths in one day against a trailing median of 62/day. It stays in the cumulative anchor (the
  anchor is the *reported* figure) but is excluded from every level, growth, ratio and dispersion
  estimate, in the shipped run and at every backtest origin alike. It is carried forward only as an
  explicit forward hazard (§4.2 item 8). The May/June spikes the scan also flags (2026-05-28, -05-29,
  -06-04) belong to the early exponential phase and are not treated as dumps.
- **Reporting gaps have resumed.** Eight gaps in the record; after a 57-day unbroken daily run, the
  last two weeks contain **three unreported days: 2026-10-03, 2026-10-07 and 2026-10-08** (gaps
  2026-10-02→10-04 and 2026-10-06→10-09). Over the last 14 days 3/14 = 21% of days carry no sitrep,
  against 5% over the last 60 days. *Sundays*, however, have been reported **20 of 21 times** over the
  record (only 2026-06-28 missing) and **13 of 13** over the last 90 days. Because all four horizon
  dates are Sundays, this is modelled as a small explicit probability (`MISS_PROB = 0.07`, §4.2 item 5)
  that a horizon date carries no sitrep — in which case the reported cumulative on that date is the
  previous day's figure and the missed days are picked up by the next window. The mechanism preserves
  cumulative monotonicity and the `+1 cumulative = anchor + +1 new` identity exactly.
- **No right-truncation adjustment.** The series is a cumulative sitrep ledger, not a line list by
  onset date. The anchor row posts +64 cases and +21 deaths, at the local case mean (65.1/day) and
  below the local death mean (31.7/day) — ordinary daily wobble, not a visibly partial count — and
  ECDC republished exactly 8978/4336 for 2026-10-10 on 2026-10-12.
- **The feed is retrospectively revised.** `outdated_INSP_reports.csv` records five superseded
  sitreps, the most recent being n140 (2026-10-01) replaced on 2026-10-05. Over the whole overlap
  with the previous round the **confirmed** case and death series is unchanged (2026-09-26 still
  8067/3901, 2026-10-02 still 8442/4080), so revisions have hit the suspected columns only — but ECDC
  explicitly warns the figures are "under continuous review and harmonisation", which is a reason not
  to narrow the bands.

---

## 4. Method, and every judgment call in it

A Monte Carlo over the four reported increments, **200 000 paths, seed 20261013**
(`numbers_model_2026-10-13.py` + `numbers_forecast_2026-10-13.py`). Every parameter is a named entry
in the `PARAMS` block with the evidence it rests on beside it, and is echoed to
`reasoning/code/numbers_params_2026-10-13.json`.

### 4.1 Central level, growth and death ratio — the arithmetic

**Growth.** `r_fit` is a weighted mean of the quasi-Poisson fits of §3.2 across six windows. The
window *set* is the judgment call; the weights are flat-ish across the middle of the range, with the
trough/peak-aligned 10- and 14-day windows deliberately down-weighted and the 42/56-day windows
carrying the medium-run slope:

```
r_fit = 0.10(−0.026066) + 0.15(+0.006082) + 0.20(+0.012138)
      + 0.25(+0.001489) + 0.15(−0.007766) + 0.15(−0.005627)
      = −0.0026066 + 0.0009123 + 0.0024277 + 0.0003723 − 0.0011649 − 0.0008440
      = −0.0009034 /day            (weekly ×0.99370)
```

That blend is then **shrunk toward the naive persistence baseline** (r = 0):

```
r0 = (1 − GROWTH_PERSISTENCE_WEIGHT) × r_fit = 0.50 × (−0.0009034)
   = −0.0004517 /day              (weekly ×0.99684)
```

`GROWTH_PERSISTENCE_WEIGHT = 0.50` was **chosen by backtest**, not asserted
(`numbers_backtest_2026-10-13.py` PART A, 15 rolling origins, 50 scored case points and 50 death
points spanning the July growth phase, the August plateau and the September fall):

| persistence weight | case bias (all) | case bias (+3/+4) | case MAE (log) |
|---|---|---|---|
| 0.00 — pure fitted trend | −0.080 | −0.144 | 0.299 |
| 0.30 | −0.030 | −0.067 | 0.263 |
| 0.45 | −0.005 | −0.028 | 0.257 |
| **0.50 — shipped** (measured directly for this window set) | **+0.003** | **−0.015** | **0.257** |
| 0.60 | +0.020 | +0.010 | 0.258 |
| 1.00 — pure persistence | +0.086 | +0.113 | 0.262 |

(bias = mean log(observed / central). Negative = the central over-predicted.) An unshrunk trend
systematically **over**-predicts because it over-extrapolates every swing; pure persistence
systematically **under**-predicts. Equal weight on the two is both the MAE minimum and the bias
zero-crossing, for the full record and for +3/+4 separately. It is also the direction the published
rolling-origin evaluation of this outbreak points: the naive 7-day baseline beat every model on point
accuracy here, so the fitted trend must not get full weight.

**The window set barely matters** (`numbers_windowcheck_2026-10-13.py`). Five different weight sets —
the shipped one, the previous round's {14,21,28,56}, a long-weighted set, a short-weighted set and an
equal-weight set — give fitted blends from ×0.977 to ×1.023 per week and **+4 cumulative case medians
of 10 818 … 10 929, a spread of 1.0%**, with rolling-origin central biases of −0.002 … +0.007. The
level dominates the four-week horizon; the growth disagreement of §3.2 is real but small in its
effect on this forecast.

**Damping.** `DAMP = 0.85`/week: the drawn rate is multiplied by 0.85 each week
(`r_eff(t) = r · 0.85^((t−1)/7)`), applied symmetrically so a drawn *rebound* damps as well as a drawn
*decline*. Deceleration is applied to the **rate**, never imposed on the **level** — the published
evaluation excluded the Gompertz curve for the worst calibration of all candidates at every horizon.

**Level.** Each trailing-window mean daily rate is re-centred from its own midpoint (W/2 days before
the anchor) to the anchor at `r0`, then averaged:

| window | raw rate | ×exp(r0·W/2) → re-centred | weight | contribution |
|---|---|---|---|---|
| 7 d | 65.0714/day | 64.9686 | 0.40 | 25.98745 |
| 10 d | 67.8000/day | 67.6470 | 0.25 | 16.91176 |
| 14 d | 65.0714/day | 64.8660 | 0.20 | 12.97320 |
| 21 d | 62.1905/day | 61.8962 | 0.15 | 9.28443 |

```
L0 = 65.15685 cases/day
```

i.e. **0.1% above the trailing 7-day rate**. The weighting leans recent because the 7-day mean
increment is the published best point predictor for this outbreak; it does not go all the way there
because the 10-day window (67.8/day) still contains the rebound and the 21-day window (62.2/day) still
contains the trough, and the truth is unlikely to be exactly either.

**Death ratio.**

```
rho_raw = 0.20(0.48738) + 0.30(0.47750) + 0.30(0.48775) + 0.20(0.48425)
        = 0.097475 + 0.143249 + 0.146325 + 0.096850 = 0.483900
rho     = 0.483900 × RHO_ADJ(0.995) = 0.481480
```

`RHO_ADJ = 0.995` is the backtest-derived lag correction on a trailing-window ratio estimator
(PART E: death bias +0.037 at 0.96, +0.016 at 0.98, **+0.000 at 0.995**, −0.014 at 1.01). The previous
round used 0.98 because the ratio was then still drifting down; §3.3 shows that drift **stopped seven
weeks ago**, so almost no correction is warranted now, and the backtest agrees. `rho` lands between
the trailing 14-day ratio (0.4775) and the trailing 21-day (0.4878).

### 4.2 The stochastic structure

Per path (all drawn once per path unless stated):

1. **Level** multiplier `lognormal(0, LEVEL_LOGSD = 0.075)` — the four re-centred estimators span
   61.9–67.6/day, i.e. −5.0% to +3.8% about L0, and the sampling error of a 7-day mean at ~455/week
   is ±4.7%;
   level and trend are not separately identified over a fortnight. PART G confirmed that raising this
   to 0.150 moves full-record coverage by under 2 points, so it is left at the measured value.
2. **Growth** `r ~ r0 + GROWTH_SD · t₅`, `GROWTH_SD = 0.0220`/day, Student-t(5) tails rescaled to unit
   variance. The nine window estimates of §3.2 span 0.038/day in sign-crossing disagreement; 0.0220
   puts a 90% interval of about ×0.78 … ×1.29 on the weekly factor. **This is the parameter that
   governs how fast the bands open with horizon**, and the backtest raised it from the 0.012 that the
   window spread alone would imply, because +2…+4 were otherwise under-covered.
3. **Random walk** on log-intensity, `RW_SD = 0.0145`/day — correlated drift that a single growth rate
   cannot represent. It is the structural counterpart of the staggered provincial epidemics (Ituri past
   peak but elevated, North Kivu past its mid-September peak, Haut-Uélé sustained, Tshopo re-igniting,
   65 of 167 health zones now affected and still rising).
4. **Regime shift**, one `lognormal(0, 0.050)` per path shared by all four windows and both metrics — a
   persistent step in reporting or ascertainment (surveillance capacity, access, funding, security).
5. **Missed horizon report**, `MISS_PROB = 0.07` per horizon date, 25% of misses lasting two days
   rather than one (§3.4). The missed days are picked up by the following window, so the mechanism
   re-allocates counts between windows rather than destroying them, and the cumulative identities
   hold on every path.
6. **Window reporting shock**, one `lognormal(0, WIN_SHOCK_SD = 0.140)` per window, **shared by cases
   and deaths** (they come out of the same sitrep), drawn independently across windows. The weekly
   scatter about the fitted exponential of §3.3 only supports ≈0.10 for ordinary wobble; the backtest
   raised it to 0.140 because at 0.100 the +1 90% interval covered only 71% against 90% nominal. The
   extra is short-horizon *structural* error — exactly what the published evaluation found when
   un-recalibrated 80% intervals covered 29–67%.
7. **Counting noise**: window total ~ NegBin(mean, k = `K_DAY_CASES`(45) × n_days) for cases, i.e. the
   measured daily dispersion aggregated over the window.
8. **Deaths**: `mean_d = rho_path × (case intensity lagged `DEATH_LAG_DAYS` = 1 day) × window shock ×
   regime × dev^0.85`, where `dev` is the realised case count divided by its own mean, and the draw is
   near-Poisson given cases (`K_DAY_DEATHS` = 120). `DEATH_CASE_NOISE_SHARE = 0.85` is what makes
   deaths **track the realised noisy case count** rather than carry independent noise. `rho` drifts at
   `RHO_BETA = −0.002`/week relative with a fat-tailed slope (`RHO_SLOPE_SD = 0.010`) spanning both
   signs, plus `RHO_EPS_SD = 0.025` per-window noise, clipped to [0.25, 0.75]. PART H showed the death
   bands are dominated by the shared window shock and the case coupling: halving the coupling or
   doubling the ratio-slope spread moves death coverage by under 1 point, so the measured values stand.
9. **Bulk reclassification hazard** `0.0045`/day (one event in 150 days, discounted because 80
   dump-free days have followed and the suspected-case pipeline has shrunk), median size 250 extra
   cases, log-sd 0.55, with 60% of them deaths — the 2026-07-22 step's own within-step ratio was
   236/369 = 0.640.

### 4.3 Dependence between horizons

The four intervals are **not independent**. Each path draws one level multiplier, one regime shift,
one growth rate and one continuous random walk, and the growth rate persists (damped) across all four
weeks, so a path that runs high at +1 tends to run high at +2…+4. Measured on the shipped simulation
(`numbers_trace_2026-10-13.py` §2), the Spearman rank correlation of `new` cases between horizons is

```
        +1      +2      +3      +4
 +1   1.000   0.380   0.420   0.422
 +2   0.380   1.000   0.621   0.661
 +3   0.420   0.621   1.000   0.735
 +4   0.422   0.661   0.735   1.000
```

+1 is the least correlated with the rest because the independent window shock (0.140) dominates over
eight days while the persistent growth rate has barely had time to act; by +3/+4 the compounding
growth term dominates and the correlation rises to 0.74. Within a window, cases and deaths are
correlated **0.93 → 0.99** across +1 → +4, because they share the window shock and deaths track the
realised case count. The window shock is **the one deliberately independent component**: reporting
wobble mostly re-allocates counts between weeks rather than creating them, so it should partly average
out of the cumulative.

Cumulative is accumulated **on each path** (`cum = anchor + cumsum(new)`) and only then quantiled.
Quantiles are therefore never added across horizons. Only at +1 does `cumulative = anchor + new` hold
quantile-by-quantile; the generator re-asserts that identity exactly after rounding, and the validator
confirms it at all 19 quantiles for both metrics.

---

## 5. Intervention effects within the window

Assessed at the population level and **not** added as a separate term.

*Pharmaceutical.* There is still **no licensed vaccine and no specific licensed treatment for
Bundibugyo virus disease** (GNA/Xinhua 2026-10-09; WHO's Rapid Risk Assessment v4 of 2026-08-20 said
the same). What exists in DRC is a **compassionate-use programme for health and frontline workers —
7 775 people as of 2026-10-07** — plus 848 under the BRAVO research protocol, **which is suspended for
supply shortages**; candidate-vaccine Phase Ib trials began in **Uganda**, not DRC, on 2026-10-06/07.
A targeted occupational programme of that size, with its research arm suspended, cannot bend a
national reported curve running at ~455 confirmed cases/week within four weeks, and a Phase Ib trial
in another country cannot either. **No pharmaceutical step-change is modelled, and none is assumed to
be missing.** If the BRAVO protocol resumes at scale inside the window the effect would still fall
mostly outside it, because reported confirmed counts lag any transmission change.

*Non-pharmaceutical.* Case finding, isolation, contact tracing (83.4% of contacts monitored per
DON618) and safe burial are already running, and their net effect is **already visible in the fitted
decline** — the ×0.95/week of §3.2 over 35–56 days *is* the observed net response effect, and the
plateau of the last month is what it currently amounts to. Adding a further effect on top would
double-count the same signal. The possibility of a *further* step gain — or of a loss, through the
insecurity, access and funding constraints WHO flags, and through continued expansion into new health
zones (63 → 65 between 2026-09-25 and 2026-10-12) — is carried in the growth distribution's spread and
in `REGIME_SHIFT_SD`, not asserted as a median. **No turning point is imposed in either direction;**
the series shows a step down followed by a flat month, not a break.

---

## 6. Calibration, and the prior rounds scored

### 6.1 Rolling-origin backtest (`numbers_backtest_2026-10-13.py`)

The **identical** estimator and simulator are replayed at 15 historical pseudo forecast dates (every
Tuesday 2026-06-30 → 2026-10-06), each time seeing only the series truncated at that date,
re-deriving the anchor and horizons by the shipped rules, and scoring whatever the series has since
reported — 50 case points and 50 death points, at 40 000 paths per origin.

**Shipped parameter set:**

| | n | bias (mean log obs/median) | MAE (log) | cov50 | cov90 |
|---|---|---|---|---|---|
| cases, all | 50 | **+0.001** | 0.258 | **0.52** | **0.88** |
| deaths, all | 50 | **+0.005** | 0.288 | **0.48** | **0.88** |
| cases +1 / +2 / +3 / +4 | 14/13/12/11 | +0.04 / +0.00 / −0.02 / −0.03 | — | 0.43/0.54/0.50/0.64 | 0.86/0.85/0.92/0.91 |
| deaths +1 / +2 / +3 / +4 | 14/13/12/11 | +0.02 / +0.03 / −0.00 / −0.03 | — | 0.57/0.46/0.42/0.45 | 0.86/0.85/0.92/0.91 |

PIT deciles: cases `[5,4,8,6,1,8,7,2,3,6]`, deaths `[3,10,6,6,1,9,2,2,5,6]` — acceptably flat for 50
heavily overlapping points (the thin 5th and 8th deciles are a ~2-point deficit each).

**How the widths were reached.** With the measured observation noise alone (`WIN_SHOCK_SD` 0.100,
`GROWTH_SD` 0.017) coverage was 0.42/0.80 for cases and 0.38/0.86 for deaths, with +1 cov90 as low as
**0.71**. A 3×3 sweep over (`GROWTH_SD` × `WIN_SHOCK_SD`) split the shortfall into a **horizon-flat**
part — fixed by `WIN_SHOCK_SD` 0.100 → 0.140, which lifted +1 cov90 from 0.71 to 0.86 — and a
**compounding** part, fixed by `GROWTH_SD` 0.017 → 0.022. Pushing further (`GROWTH_SD` 0.028) drove
+3/+4 cov90 to 1.00, i.e. over-wide, so it was not taken. `LEVEL_LOGSD` and `REGIME_SHIFT_SD` were
swept over 2–3× ranges and moved coverage by ≤ 2 points, so both keep their measured values.

### 6.2 The prior rounds of this task (`numbers_priorcheck_2026-10-13.py`)

Across all ten previous rounds, **68 windows have now closed completely**. Scored against the series:

| | n | mean log(obs/median) | median ratio | MAE (log) |
|---|---|---|---|---|
| cases | 34 | −0.035 | 0.94 | 0.222 |
| deaths | 34 | −0.027 | 0.94 | 0.213 |

So the task's published medians have been **roughly unbiased on average** — but round by round they
whipsaw badly:

| round | mean log(obs/median), complete windows |
|---|---|
| 2026-07-28 | **−0.338** (over-predicted) |
| 2026-08-04 | +0.076 |
| 2026-08-11 | **+0.489** (under-predicted) |
| 2026-08-18 | −0.176 |
| 2026-08-25 | −0.084 |
| 2026-09-01 | +0.122 |
| 2026-09-08 | −0.107 |
| 2026-09-15 | **−0.331** |
| 2026-09-22 | −0.124 |
| 2026-09-29 | **+0.265** |

The two most recent completed scores and the one partial score:

| round | horizon | window | observed `new` | prior median | ratio | ≈ percentile |
|---|---|---|---|---|---|---|
| 2026-09-29 | cases +1 (10-04) | 8 d, complete | 536 | 395 | 1.36 | **90** |
| 2026-09-29 | deaths +1 (10-04) | 8 d, complete | 247 | 198 | 1.25 | **80** |
| 2026-10-06 | cases +1 (10-11) | 8 of 9 d reported | 536 | 489.8 pro-rated | 1.09 | **65** |
| 2026-10-06 | deaths +1 (10-11) | 8 of 9 d reported | 256 | 235.6 pro-rated | 1.09 | **65** |

**What the comparison says, and what changed because of it.** The 2026-09-29 round fitted its central
trend to the late-September fall (×0.869/week) and was immediately beaten upward (90th percentile).
The 2026-10-06 round diagnosed that as trend-chasing, shrank the trend 45% toward persistence and
landed at the 65th percentile — the best-calibrated round in the record, and only ~9% low. The
2026-10-11 target is one day past the end of the current series, so that score is over 8 of its 9 days;
on the days that are reported the series ran **67.0 cases/day against the 61.2/day the prior median
implied** (551 cases over a 9-day window), or 536 observed against 489.8 pro-rated.

Changes made this round as a direct result:

1. **The shrinkage is kept and slightly increased, 0.45 → 0.50**, at the backtest's bias zero-crossing
   and MAE minimum for *this* window set. The evidence that trend-chasing fails in this series is now
   two rounds of whipsaw plus a ten-round table of ±0.3–0.5 swings around an unbiased mean.
2. **The growth blend is widened from four windows to six**, adding the 10-day and 42-day windows. The
   prior round's set {14, 21, 28, 56} happens to exclude both the steeply negative 10-day window and
   the negative 42-day window, and on today's data it would read ×1.023/week against the shipped
   ×0.994. §4.1 shows the choice changes the +4 cumulative median by ~0.7%, but the broader set is the
   less arbitrary one.
3. **The bands were widened where the backtest said they were thin, not uniformly.**
   `WIN_SHOCK_SD` 0.100 → 0.140 (+1 cov90 0.71 → 0.86) and `GROWTH_SD` 0.017 → 0.022. Net: the +1
   `new` band is wider than the prior round's in log terms (0.222 over 8 days vs 0.199 over 9) and
   +4 is marginally wider (0.469 vs 0.466).
4. **`RHO_ADJ` 0.98 → 0.995.** The prior round's 2% haircut was justified by a ratio that was drifting
   down; that drift stopped in late August and the trailing ratios are now flat across all window
   lengths, so the correction is reduced to the backtest's zero-bias value.
5. **A missed-horizon-report mechanism was added** (`MISS_PROB = 0.07`), because three of the last
   fourteen days carry no sitrep after a 57-day unbroken run. Sundays have been reliable (20/21), so
   the probability is small and the effect on the median is ~1%.

---

## 7. Tracing every CSV value

### 7.1 The deterministic central path (`numbers_params_2026-10-13.json`)

`mu(t) = L0 · exp(r0 · Σ_{k≤t} 0.85^((k−1)/7))` with **L0 = 65.15685** and **r0 = −0.00045170**;
deaths are `rho · mu` lagged one day, with `rho = 0.481480`:

| horizon | days | Σ mu = central `new` cases | central `new` deaths | shipped median cases | shipped median deaths |
|---|---|---|---|---|---|
| +1 | 8 | **520.25** | **250.60** | **519** | **249** |
| +2 | 7 | **453.93** | **218.63** | **457** | **219** |
| +3 | 7 | **452.91** | **218.13** | **457** | **218** |
| +4 | 7 | **452.05** | **217.71** | **456** | **218** |

The simulated medians reproduce the deterministic path to within 0.9% for cases and 0.6% for deaths;
the small differences are the median-vs-mean shift of a right-skewed compounded distribution, the
1%-ish downward pull of the missed-report mechanism and the upward pull of the dump hazard, acting in
opposite directions.

Cumulative medians follow by path-wise accumulation, **not** by adding medians:
8978 + 519 = **9497** at +1 (this identity holds at *every* quantile, by construction), then **9965**,
**10434**, **10902**. Deaths: 4336 + 249 = **4585**, then **4810**, **5036**, **5261**. The implied
median deaths/cases per window is 0.480 / 0.479 / 0.477 / 0.478 — the `RHO_BETA` drift, visible and
small — and the implied cumulative reported CFR on 2026-11-08 is **0.4826**, against 0.4830 at the
anchor.

### 7.2 Where the named scenarios fall in the shipped distribution

Each scenario carries the trailing-7-day rate at the anchor (**65.071 cases/day**, midpoint 3.5 days
before the anchor) forward at a stated weekly factor (`numbers_windowcheck_2026-10-13.py`):

| scenario | +1 | +2 | +3 | +4 | percentiles of `new` cases | +4 cumulative | pctile |
|---|---|---|---|---|---|---|---|
| 21-day QP fit continues (×1.089/wk) | 567 | 543 | 592 | 644 | 66 / 72 / 76 / 78 | 11 324 | 77 |
| 14-day QP fit continues (×1.044/wk) | 543 | 498 | 519 | 542 | 58 / 61 / 64 / 65 | 11 080 | 63 |
| flat persistence (×1.000/wk) | 521 | 456 | 456 | 456 | 50 / 50 / 50 / 50 | 10 865 | 47 |
| **shipped median** | **519** | **457** | **457** | **456** | **50 / 50 / 50 / 50** | **10 902** | **50** |
| 56-day QP fit (×0.961/wk) | 501 | 420 | 404 | 388 | 43 / 39 / 37 / 35 | 10 690 | 33 |
| 8-week weekly regression (×0.952/wk) | 496 | 411 | 392 | 373 | 41 / 36 / 34 / 32 | 10 650 | 30 |
| 42-day QP fit (×0.947/wk) | 493 | 407 | 386 | 365 | 40 / 35 / 32 / 30 | 10 629 | 28 |
| 5-week weekly regression (×0.926/wk) | 482 | 389 | 360 | 333 | 37 / 29 / 26 / 24 | 10 542 | 22 |

**This is the single most useful table for judging the forecast.** The shipped median sits
essentially **at flat persistence**. A reader who believes the medium-run −4 to −5%/week decline will
resume should read the **28th–35th percentile** column (+4 weekly new cases ≈ 365–390, +4 cumulative
≈ 10 630–10 690); a reader who believes the 14–21-day positive fits should read the **63rd–77th**
(+4 weekly new cases ≈ 540–645, cumulative ≈ 11 080–11 320). Both are inside the band by design.
Other probabilities from the shipped distribution (`numbers_trace_2026-10-13.py` §4):
P(+4 week is lower than the +2 week) = 0.50; P(+4 weekly new cases < 350) = 0.27; P(> 600) = 0.27;
P(cumulative cases on 2026-11-08 > 11 000) = 0.43, P(> 12 000) = 0.06;
P(cumulative deaths on 2026-11-08 > 5 500) = 0.20.

### 7.3 Why the bands widen the way they do

| | +1 (8 d) | +2 | +3 | +4 |
|---|---|---|---|---|
| cases `new` 90% band | 364–755 | 277–769 | 241–878 | 212–992 |
| implied log-sd | 0.222 | 0.310 | 0.393 | 0.469 |
| as a ratio to the median | ×0.70 … ×1.45 | ×0.61 … ×1.68 | ×0.53 … ×1.92 | ×0.46 … ×2.18 |
| deaths `new` 90% band | 173–367 | 131–372 | 114–423 | 100–476 |
| implied log-sd | 0.229 | 0.317 | 0.399 | 0.474 |
| cases `cumulative` 90% band | 9342–9733 | 9671–10417 | 9952–11206 | 10198–12124 |
| implied log-sd | 0.012 | 0.023 | 0.036 | 0.053 |
| deaths `cumulative` 90% band | 4509–4703 | 4670–5029 | 4810–5400 | 4930–5829 |

At +1 the width is dominated by the window reporting shock (0.140), the anchor-level uncertainty
(0.075) and counting noise; the growth rate has had only eight days to diverge, and the interval is
14% longer than a week, which adds to the *level* without adding much to the *relative* spread. From
+2 the persistent growth-rate uncertainty compounds, and by +4 it dominates: the `new` band spans
×0.46 … ×2.18 of the median. That is honest for a four-week-ahead reported count on a curve whose
10-day and 21-day fits disagree by 26 percentage points per week — and it is **beyond the 21-day
maximum operational horizon that the published rolling-origin evaluation of this outbreak
recommends**, which is itself a reason the +4 band is this wide. Deaths are 1–3% wider than cases at
every horizon because the ratio carries its own slope and noise on top of the shared case spread.

Cumulative bands are proportionally far tighter (+4: 10 198–12 124 around 10 902, ×0.94 … ×1.11)
because the 8978 already banked at the anchor is certain; the uncertainty applies only to the
~1 900-case increment.

---

## 8. Key assumptions, and where the data are thin

1. **The series stays on the ≈455 cases / ≈220 deaths per week plateau it has held for a month,
   with only a token further decline.** This is by far the largest assumption, and the data genuinely
   disagree about it: the 10-day fit says −17%/week, the 21-day says +9%/week, the 42–56-day says −4
   to −5%/week, and the last four weeks taken together say zero. The central path takes a blend across
   six windows (−0.6%/week) shrunk 50% toward persistence (−0.3%/week before damping). §7.2 gives the
   percentile of every alternative so a reader can substitute their own view.
2. **No turning point is imposed, in either direction.** The growth random walk and the Student-t
   growth draw let paths re-accelerate or break downward; nothing in the specification forces either.
   Half the simulated paths have a lower +4 week than +2 week.
3. **No saturating curve.** Explicitly rejected on published evidence for this outbreak.
4. **No pharmaceutical step-change within the window** — no licensed vaccine or specific treatment for
   this virus species exists; the DRC programme is an occupational compassionate-use programme of
   ~7 800 workers with its research arm suspended for supply, and candidate Phase Ib trials are running
   in Uganda. Non-pharmaceutical response effects are assumed to continue at their currently observed
   net strength, no more and no less.
5. **The reported deaths/cases ratio stays near 0.48.** Flat across every trailing window length at the
   anchor (0.469–0.489) and stable for seven weeks after falling from 0.573 in mid-August. A small
   continued downward drift is carried; the slope uncertainty spans both signs.
6. **Reporting continues at roughly the current cadence.** Three of the last fourteen days carry no
   sitrep; the model carries a 7% chance that a horizon Sunday itself is unreported, and ordinary
   wobble through the window shock. A *sustained* reporting breakdown — plausible given the
   insecurity, access and funding constraints WHO flags — is outside the modelled range and would push
   outturns below the band.

**Where the data are too thin for a defensible forecast, stated plainly:**

- **+4 is a 29-day horizon.** The published rolling-origin evaluation of this outbreak recommends 21
  days as the operational maximum. The +4 row rests on a structural argument (compounding growth
  uncertainty) plus a backtest with only **11 non-overlapping +4 observations**, not on a well-sampled
  +4 error distribution. Treat the +4 median as a centre of mass, not a point prediction.
- **The sign conflict between windows cannot be resolved from 139 daily totals.** Whether the
  2026-09-28 → 10-06 rise was a genuine resurgence, a catch-up after the 09-21/09-25 dip, or noise —
  and whether the 10-07 → 10-10 softening is the start of the next step down — is not identifiable
  from the national series alone. The forecast does not claim to know; it spreads the distribution
  across all of them.
- **No sub-national detail is in the reference series.** The provincial staggering that keeps the
  national curve flat (Ituri past peak, North Kivu past peak, Haut-Uélé sustained, Tshopo re-igniting,
  65 of 167 health zones affected and rising) is known only from WHO and ECDC narrative and is
  represented only crudely, through the random walk and the persistence shrinkage. A province-level
  model is not possible from this file.
- **The feed is revised retrospectively and three of the last fourteen days are missing.** The
  confirmed series has been stable over every overlap so far and ECDC republishes it unchanged, but
  ECDC itself warns the figures are under continuous harmonisation. A late revision to the confirmed
  counts would move the anchor itself and is not modelled.
- **Backtest coverage is estimated from 50 heavily overlapping points.** Full-record cov50/cov90 of
  0.52/0.88 (cases) and 0.48/0.88 (deaths) are close to nominal, but with roughly 13 effective
  independent observations the standard error on those numbers is several percentage points.
- **The ECDC health-zone count (65 of 167, seven provinces) is a web figure, not an in-repo one**, and
  enters only as qualitative context for the random-walk and regime terms. It supplies no count that
  the forecast depends on.

---

## 9. Self-check (`numbers_validate_2026-10-13.py` — **1401 checks, 0 failures**)

- Header matches the required 27-field string **exactly**; **16 data rows**; `country` = `DRC` on
  every row; `forecast_date` = 2026-10-13 on every row; exactly one row per metric × type × horizon.
- Anchor and horizons re-derived independently from the series, not read from the CSV:
  **2026-10-10 / 8978 / 4336**; 2026-10-18, -10-25, -11-01, -11-08; `days_from_anchor` 8, 15, 22, 29.
- `new` at +1 covers the **8-day** bridging interval 2026-10-11 … 2026-10-18; +2…+4 each cover
  exactly 7 days.
- All 304 quantile values are non-negative integers; every row ascends
  `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90`.
- Cumulative ≥ anchor at every quantile and non-decreasing across horizons at every quantile.
- `+1 cumulative = anchor + +1 new` at **all 19 quantiles**, both metrics.
- Every current-outbreak figure traces to `data/processed/DRC_numerical_data_daily.csv`; every web
  input is cited in §1.2 with its URL and publication date, and none of them supplied a count the
  forecast depends on — the three that quote cumulative figures (ECDC for 2026-10-10 and 2026-10-06,
  UKHSA for 2026-10-04) agree with the in-repo series exactly.
