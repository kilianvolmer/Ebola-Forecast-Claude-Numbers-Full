# DRC — reported confirmed case & death numbers forecast
## Round 2026-10-20 (2026 Bundibugyo virus disease outbreak)

**Output:** `forecasts/numbers/2026-10-20_full.csv` — 16 rows, DRC only
**Forecast date:** 2026-10-20  **Information cutoff:** 2026-10-20 (pipeline shared issue time)
**Anchor:** 2026-10-18 — cumulative confirmed **cases 9552**, cumulative confirmed **deaths 4602**

This forecasts **reported confirmed counts only** — what the national series will print on
2026-10-25, -11-01, -11-08 and -11-15. It is not a forecast of true infections, of curve shape or
turning points, of geographic spread, or of under-ascertainment. No under-reporting correction is
applied anywhere. No clinical, laboratory, diagnostic, treatment or sample-handling content enters
at any point; the only non-repository material used is population-level epidemiology, programme
status and forecasting methodology.

---

## 1. Sources

### 1.1 In-repo — the only source of current-outbreak figures

| File | What it was used for |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` (150 DRC rows, 2026-05-14 → 2026-10-18; 148 carry both confirmed metrics) | **Every** current-outbreak number in this document: the anchor, all levels, all growth fits, dispersion, the death:case ratio, the reporting-gap census, and every backtest and prior-round actual. Columns used: `national_cumulative_confirmed_cases`, `national_cumulative_confirmed_deaths`. |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance of the series (INRB-UMIE/BDBV2026-Data feed, with INSP sitrep fallback). |
| `data/processed/outdated_INSP_reports.csv` | Evidence that the feed is retrospectively revised (§3.5). |
| `forecasts/numbers/2026-07-28_full.csv` … `2026-10-13_full.csv` and the matching `reasoning/*_numbers-forecast-full.md` | The twelve prior rounds of this task, scored in §6.2. **No `prior_forecasts/` mount is present in this repository** (checked), so the in-repo copies are what was compared. |
| `data/processed/uganda/` | Available for context; Uganda's outbreak was declared over on 2026-08-27 and contributes nothing to a DRC reported-count forecast. Not used. |

### 1.2 Web — qualitative, programme and methodological context only, never a count this forecast depends on

| Source | Published / retrieved | What it contributed |
|---|---|---|
| [ECDC — Ebola outbreak in DRC and Uganda](https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda) | page last updated 2026-10-19 14:35; retrieved 2026-10-20 | 9455 confirmed cases / 4561 deaths with data to 2026-10-17 — **identical to the in-repo row for 2026-10-17**. Now **8 provinces and 66 of 178 health zones** (the previous round recorded 65 of 167 on 2026-10-12, so geographic expansion continues and ECDC has also revised its own health-zone denominator). Figures "under continuous review and harmonisation", i.e. revisable. |
| [UKHSA — Outbreaks under monitoring, week 41 (week ending 11 Oct 2026)](https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-41-week-ending-11-october-2026) | published 2026-10-15 | 9066 confirmed cases / 4381 deaths as of 2026-10-11 — **identical to the in-repo row** — and a weekly increase of **463 confirmed cases and 233 deaths**, which is **exactly** the in-repo Sunday-week total for the week ending 2026-10-11 (§3.2). 65 health zones across 7 provinces (Ituri, North Kivu, South Kivu, South-Ubangi, Haut-Uélé, Bas-Uélé, Tshopo), Dakwa the newest. Qualitative trend: **Ituri shows "a general decrease in the number of newly reported cases"; transmission persists in North Kivu and Haut-Uélé; incidence "remains high and fluctuating" nationally.** PHEIC declared 2026-05-17 and maintained at the Emergency Committee of 2026-08-18. Largest recorded BVD outbreak, second-largest Ebola outbreak to date. |
| [medRxiv 10.64898/2026.07.28.26359159 — "How Predictable Was the 2026 Bundibugyo Virus Disease Outbreak? A Rolling-Origin Evaluation of Short-Term Forecast Models…"](https://www.medrxiv.org/content/10.64898/2026.07.28.26359159v1.full) (Aries Consult Kenya; University of Kinshasa; Vrije Universiteit Brussel) | posted 2026-07-30; evaluation data 2026-05-14 → 2026-07-20 | Methodology only. 55 rolling origins, 7/14/21-day horizons, scored by MAPE / 80% coverage / WIS. **The naive "mean of the last seven daily increments" baseline had the best or near-best point accuracy for cases at every horizon** (MAPE 3.2 / 5.9 / 10.7%). The saturating **Gompertz model was excluded for the worst interval coverage of all candidates** (25.9–34.1% for cases against 80% nominal). **Un-recalibrated 80% intervals decayed to 66.7 / 41.0 / 29.0% coverage at 7 / 14 / 21 days.** The authors recommend **21 days as the longest routine operational horizon** and did not evaluate 28 days at all. |
| [ITV News](https://www.itv.com/news/2026-08-28/dr-congo-begins-vaccinations-to-fight-fastest-growing-ebola-outbreak) (2026-08-28) and [Africanews](https://www.africanews.com/amp/2026/08/30/drc-launches-ebola-vaccination-campaign-as-outbreak-continues-to-spread/) (2026-08-30) | as dated | Population-level programme status used in §5: DRC launched a vaccination campaign on **2026-08-27 in Kisangani** using a product licensed against the *Zaire* species, **not** against Bundibugyo; WHO/Africa CDC allocated **70 000 doses, 50 000 of them for frontline and health workers** under a compassionate-use programme and 20 000 inside a trial. **There is no licensed vaccine and no specific licensed treatment for Bundibugyo virus disease.** |
| [Anadolu Agency — "Doctors Without Borders launches Ebola vaccination study in DR Congo"](https://www.aa.com.tr/en/africa/doctors-without-borders-launches-ebola-vaccination-study-in-dr-congo/4062018) | 2026-09-19 | A study following **20 000 frontline workers in Ituri and North Kivu** — an occupational cohort, not a population campaign. |
| GNA/Xinhua, *New Ebola vaccine trials begin in Uganda amid deadly DR Congo outbreak* (2026-10-09), **as quoted in this repository's 2026-10-13 round** | 2026-10-09 | 7 775 health and frontline workers vaccinated in DRC under compassionate use as of 2026-10-07, plus 848 under the BRAVO research protocol **which is suspended for supply shortages**; candidate Phase Ib trials began in **Uganda**, not DRC. Carried forward from the prior round's reasoning file rather than re-fetched. |

**Every external figure that quotes a current count agrees with the in-repo series exactly**
(9066/4381 at 2026-10-11; 9455/4561 at 2026-10-17; weekly increments 463/233 for the week ending
2026-10-11). **There is no source disagreement to report this round.** Nothing operational,
biological or clinical was read, retained or used from any of these sources.

### 1.3 Code — all under `reasoning/code/`, all executed

| Script | Role |
|---|---|
| `numbers_diag_2026-10-20.py` | Series diagnostics A–K: frame, gap-aware increments, rolling and Sunday-aligned weekly totals, trailing-window rates, interval-censored quasi-Poisson growth fits over nine windows, weekly-total regressions, dispersion, death:case ratios, bulk-dump scan, reporting-gap census. Writes `numbers_diag_2026-10-20.json`. Quoted throughout §3. |
| `numbers_priorcheck_2026-10-20.py` | Scores all twelve prior rounds of this task against what the series has since reported (§6.2). |
| `numbers_model_2026-10-20.py` | **The model.** Holds the named `PARAMS` block, the estimator (`estimate`) and the Monte Carlo (`simulate`). Imported identically by the generator, the backtest, the sweep and the window check, so everything below scores exactly the procedure that ships. |
| `numbers_backtest_2026-10-20.py` | Rolling-origin backtest at **16** historical pseudo-forecast dates (2026-06-30 → 2026-10-13). PART A sweeps the shrinkage on the deterministic central path; PART B scores the full predictive distribution; PART C sweeps the two width parameters; PART D the level-window set; PART E `RHO_ADJ`. |
| `numbers_sweep_2026-10-20.py` | Parameter selection by **proper scoring rule** — weighted interval score over the 19 published quantile levels (PARTS F/F2), death-band width (PART G), confirmation (PART H). |
| `numbers_windowcheck_2026-10-20.py` | Sensitivity of the shipped answer to the growth-window and level-window weight sets (§7.3). |
| `numbers_forecast_2026-10-20.py` | **The generator.** Writes the shipped CSV and `numbers_params_2026-10-20.json`, and prints the trace tables of §7. |
| `numbers_validate_2026-10-20.py` | Independent self-check: re-derives the anchor and horizons from the series and tests every specification condition on the CSV, plus an empirical reality check on the +1 band. **491 checks, 0 failures.** |

**No value in the CSV was typed by hand.** Every figure is a quantile of the simulated joint
distribution, written by the generator. Run as
`python3.13 reasoning/code/numbers_forecast_2026-10-20.py` (the environment's default `python3`
is 3.11 without numpy; 3.13 has it).

---

## 2. Frame

- **`anchor_date` = 2026-10-18**, the latest date ≤ the cutoff on which the DRC series reports
  either cumulative confirmed metric. Both metrics report on that date, so both anchors share it:
  **cases 9552, deaths 4602** (cumulative reported ratio 4602/9552 = **0.4818**).
- Horizons = the first four Sundays strictly after 2026-10-20 (a Tuesday):

| horizon | `horizon_date` | `days_from_anchor` | interval that `new` covers |
|---|---|---|---|
| +1 | 2026-10-25 | **7** | 7 days, 2026-10-19 … 2026-10-25 |
| +2 | 2026-11-01 | 14 | 7 days, 2026-10-26 … 2026-11-01 |
| +3 | 2026-11-08 | 21 | 7 days, 2026-11-02 … 2026-11-08 |
| +4 | 2026-11-15 | 28 | 7 days, 2026-11-09 … 2026-11-15 |

**The +1 bridging interval is exactly 7 days this round**, because the anchor itself falls on a
Sunday — the series reported on 2026-10-18 and every one of the nine days before it. In the three
previous rounds the bridge was 8 or 9 days and had to be scaled; here no scaling is needed, and the
+1 `new` median is directly comparable with the +2…+4 medians. All four frame values were
re-derived independently from the series by `numbers_validate_2026-10-20.py` and matched.

---

## 3. What the series says

### 3.1 The daily record at the anchor

Reported increments over the last ten intervals (diag B). Cases per day: 62.0 (the 3-day
2026-10-06→10-09 interval), 64, 88, 78, 68, 65, 71, 67, 40, **97**; deaths 36.7, 21, 45, 29, 31,
37, 32, 26, 25, **41**.

The anchor day itself prints **+97 cases and +41 deaths**, well above the local mean. It is not a
dump and not a partial count: the day before printed only +40, and the pair 2026-10-17/18 together
gives 137 cases over two days = 68.5/day, which is exactly the local mean. This is ordinary
within-pair sitrep wobble, and the 7-day window the model actually uses absorbs it.

### 3.2 A flat plateau at ≈480 confirmed cases and ≈225 deaths per week

Sunday-aligned weekly totals (diag E), which are the quantity being forecast:

| week ending | 08-02 | 08-09 | 08-16 | 08-23 | 08-30 | 09-06 | 09-13 | 09-20 | 09-27 | 10-04 | 10-11 | **10-18** |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cases | 540 | 579 | 640 | 563 | 516 | 586 | 572 | 475 | **383** | 487 | 463 | **486** |
| deaths | 270 | 304 | 367 | 302 | 270 | 276 | 284 | 222 | **192** | 224 | 233 | **221** |
| deaths/cases | .500 | .525 | .573 | .536 | .523 | .471 | .497 | .467 | .501 | .460 | .503 | **.455** |

Two readings, both in the data:

1. **A medium-run step down that has stopped.** The four weeks ending 2026-09-20 averaged
   **537.25** cases/week; the four weeks ending 2026-10-18 averaged **454.75** — a factor of
   0.8464 over four weeks between block midpoints, i.e. **×0.9592/week**. Deaths: 263.00 → 217.50,
   **×0.9536/week**.
2. **But the last three weeks are dead flat**: 487, 463, 486, whose log-linear regression is
   **×0.9990/week** with a residual log-sd of 0.040. The 383 of the week ending 2026-09-27 now
   looks like a reporting trough (that week's daily counts were 40, 47, 70, 56, 43, 78, 49) that was
   caught up in the following week, not a level the series ever settled at.

Trailing-window mean daily case rates at the anchor are strikingly consistent (diag C):
**7 d 69.43/day, 10 d 70.00, 14 d 67.79, 21 d 68.38**, 28 d 64.96, 35 d 65.54, 42 d 68.24,
56 d 70.86. The four windows the level estimator uses agree to within **4%** — last round they
spanned 61.9–67.6/day, so the level is much better determined now than it was.

UKHSA's week-41 narrative matches: **incidence "remains high and fluctuating"**, Ituri decreasing,
North Kivu and Haut-Uélé sustained. A flat national total made of a declining province plus
sustained and newly-igniting ones is exactly what the series shows.

### 3.3 The growth windows still disagree in sign — but much less than last round

Interval-censored quasi-Poisson log-linear fits of the reported increments at the anchor
(gap-weighted so the 2–3-day reporting gaps do not bend the slope; the 2026-07-22 reclassification
interval dropped; partial intervals at the window edge dropped) — diag F:

| window | cases r/day | weekly factor | t | | window | cases r/day | weekly factor | t |
|---|---|---|---|---|---|---|---|---|
| 10 d | −0.00729 | ×0.950 | −0.23 | | 28 d | **+0.01050** | ×1.076 | **+1.93** |
| 14 d | **+0.01069** | ×1.078 | +0.75 | | 35 d | +0.00377 | ×1.027 | +1.00 |
| 17 d | −0.00032 | ×0.998 | −0.03 | | 42 d | −0.00272 | ×0.981 | −0.93 |
| 21 d | +0.00335 | ×1.024 | +0.41 | | 56 d | **−0.00379** | ×0.974 | **−2.14** |
| 24 d | +0.00718 | ×1.052 | +1.04 | | | | | |

The sign still flips, and again it flips because of **window alignment**: the 14-, 24- and 28-day
windows all **open inside the 09-21…09-27 trough**, so they read +5% to +8%/week; the 10-day window
opens on the 10-08/10-09 local high and closes on a quiet stretch, so it reads −5%/week; only the
42- and 56-day windows span both the early-September level and the plateau, and they settle at
**−2% to −3%/week**, with the 56-day fit the only one past |t| = 2.

Log-linear regressions on Sunday-ending weekly totals say the same from the other side (diag G):
×0.999/wk over 3 weeks, ×1.069 over 4, ×1.024 over 5, ×0.982 over 6, ×0.966 over 7, ×0.973 over 8,
×0.967 over 10, ×0.975 over 12.

**Net: the nine window estimates span 0.018/day** (from −0.0073 to +0.0105). Last round they spanned
0.038/day. The disagreement has roughly halved — which is why the growth-uncertainty parameter is
reduced in §4.2.

### 3.4 Dispersion, and how deaths move with cases

- Daily increments (1-day intervals only, diag H): over 14 days cases mean 69.36, variance 220.05 →
  implied negative-binomial **k = 31.9**; 21 days k = 29.6; 28 days k = 21.8. `K_DAY_CASES` is set
  to **28**, the middle of that range. **Daily case scatter has roughly doubled since the previous
  round**, which measured k ≈ 45–51. Deaths: k = 48.5 / 136.5 / 30.5 over 14 / 21 / 28 days.
- Weekly case totals scatter about a fitted exponential with log-sd 0.124 over 8 weeks and 0.138
  over 6; but over the **last 3 weeks**, around a flat level, the scatter is only **0.040**. Pure
  Poisson at a 486-case week would give 0.045, so the recent weeks are, if anything, *less* variable
  than Poisson — three points is far too few to read anything into that.
- Deaths/cases over matched trailing windows at the anchor (diag I) is flat across every length:
  7 d **0.4547**, 10 d 0.4624, 14 d **0.4784**, 21 d **0.4721**, 28 d **0.4783**, 35 d 0.4760,
  42 d 0.4801, 56 d 0.4844. Cumulative reported ratio 0.4818. The last ten Sunday weeks give
  0.573, 0.536, 0.523, 0.471, 0.497, 0.467, 0.501, 0.460, 0.503, 0.455: the ratio **fell through
  mid-August and has sat at 0.455–0.503 for eight weeks**, with a very slight further sag.

### 3.5 Reporting artefacts checked

- **One bulk reclassification in the whole 158-day record** (diag J): 2026-07-22, +369 cases and
  +236 deaths in one day against a trailing median of 58/day, 64% of the step being deaths. It
  stays in the cumulative anchor (the anchor is the *reported* figure) but its excess is removed
  from the series used for **every** level, growth, ratio and dispersion estimate — in the shipped
  run and at every backtest origin alike (`_adjusted()` in the model). It is carried forward only
  as an explicit forward hazard (§4.2 item 9). The May/June spikes the scan also flags
  (2026-05-28, -05-29, -05-31, -06-04) belong to the early exponential phase and are not dumps.
- **Reporting has been uninterrupted for nine days.** Seven gaps in the record; the most recent is
  2026-10-06 → 2026-10-09 (2026-10-07 and 2026-10-08 unreported). That is **2 of the last 28 days**
  (7%), and **0 of the last 9**. *Sundays* have been reported **22 of 23 times** over the record
  (only 2026-06-28 missing) and **13 of 13** over the last 90 days. Because all four horizon dates
  are Sundays, this is modelled as a small explicit probability (`MISS_PROB = 0.05`, §4.2 item 6)
  that a horizon date carries no sitrep, in which case the missed days are picked up by the
  following window. The mechanism preserves cumulative monotonicity and the
  `+1 cumulative = anchor + +1 new` identity exactly.
- **No right-truncation adjustment.** The series is a cumulative sitrep ledger, not a line list by
  onset date, and §3.1 shows the anchor day is a *high* print, not a partial one.
- **The feed is retrospectively revised.** `outdated_INSP_reports.csv` records superseded sitreps,
  and ECDC warns the figures are "under continuous review and harmonisation". Over the whole
  overlap with the previous round the **confirmed** series is unchanged (2026-10-10 still 8978/4336,
  2026-10-06 still 8728/4205), so revisions have hit other columns — but it is a reason not to
  narrow the bands further than the backtest supports.

---

## 4. Method, and every judgment call in it

A Monte Carlo over the four reported increments, **200 000 paths, seed 20261020**
(`numbers_model_2026-10-20.py` + `numbers_forecast_2026-10-20.py`). Every parameter is a named
entry in the `PARAMS` block with the evidence it rests on beside it, and is echoed to
`reasoning/code/numbers_params_2026-10-20.json`.

### 4.1 Central level, growth and death ratio — the arithmetic

**Growth.** `r_fit` is a weighted mean of the quasi-Poisson fits of §3.3 across six windows. The
window *set* is the judgment call; the weights spread deliberately across short (noise-dominated),
medium (trough-aligned) and long (step-down-dominated) windows, because they disagree in sign:

```
r_fit = 0.10(−0.007290) + 0.15(+0.010690) + 0.20(+0.003350)
      + 0.25(+0.010500) + 0.15(−0.002720) + 0.15(−0.003790)
      = −0.0007290 + 0.0016035 + 0.0006700 + 0.0026250 − 0.0004080 − 0.0005685
      = +0.0031935 /day            (weekly ×1.02261)
```

That blend is then **shrunk toward the naive persistence baseline** (r = 0):

```
r0 = (1 − GROWTH_PERSISTENCE_WEIGHT) × r_fit = 0.50 × (+0.0031935)
   = +0.0015967 /day              (weekly ×1.01124)
```

**`GROWTH_PERSISTENCE_WEIGHT = 0.50` and why three criteria had to be reconciled.** Over the full
16-origin record the criteria disagree (`numbers_backtest_2026-10-20.py` PART A,
`numbers_sweep_2026-10-20.py` PART F):

| persistence weight | central bias (cases) | central MAE (log) | rel. WIS (cases) | frac. observed > median | cov50 |
|---|---|---|---|---|---|
| 0.00 — pure fitted trend | −0.012 | 0.266 | 0.0996 | 0.40 | 0.45 |
| 0.20 | +0.013 | 0.239 | 0.0887 | 0.41 | 0.48 |
| 0.35 | +0.029 | 0.224 | 0.0827 | 0.50 | 0.48 |
| **0.50 — shipped** | **+0.049** | **0.219** | **0.0787** | **0.55** | **0.52** |
| 0.65 | +0.065 | 0.216 | 0.0766 | 0.55 | 0.64 |
| 0.80 | +0.082 | 0.216 | 0.0761 | 0.55 | 0.66 |
| 1.00 — pure persistence | +0.110 | 0.223 | 0.0783 | 0.64 | 0.60 |

Mean-log-bias alone would pick ≈0.15, the median-crossing rate ≈0.35, and the proper scoring rule
(WIS over the 19 published quantile levels) ≈0.70. **The deciding evidence is the period split**,
because the backtest pools two different regimes:

| persistence weight | Jul–Aug origins (exponential growth / peak), n=36 | Sep–Oct origins (plateau), n=22 |
|---|---|---|
| 0.20 | +0.002 | **+0.031** |
| 0.35 | +0.041 | +0.015 |
| **0.50** | +0.080 | **−0.002** |
| 0.65 | +0.120 | −0.018 |

The whole-record positive bias at 0.50 is a **July–August artefact**: during the exponential phase
nothing short of the full fitted trend kept up. In the regime we are actually in — the September–
October plateau — 0.50 is the **bias zero-crossing**. 0.50 is also exactly what the previous round
shipped, so this round's change in the forecast comes from the data, not from a re-tuned knob.
§7.3 shows the choice moves the +4 median by about 2%.

**Damping.** `DAMP = 0.85`/week: the drawn rate is multiplied by 0.85 each week
(`r_eff(t) = r · 0.85^((t−1)/7)`), applied symmetrically so a drawn *rebound* damps exactly as a
drawn *decline* does. Deceleration is applied to the **rate**, never imposed on the **level** — the
published evaluation excluded the Gompertz curve for the worst interval coverage of every candidate
at every horizon, so no saturating curve is used.

**Level.** Each trailing-window mean daily rate is re-centred from its own midpoint (W/2 days before
the anchor) to the anchor at `r0`, then averaged:

| window | raw rate | ×exp(r0·W/2) → re-centred | weight | contribution |
|---|---|---|---|---|
| 7 d | 69.4286/day | 69.8177 | 0.40 | 27.92707 |
| 10 d | 70.0000/day | 70.5611 | 0.25 | 17.64027 |
| 14 d | 67.7857/day | 68.5476 | 0.20 | 13.70952 |
| 21 d | 68.3810/day | 69.5371 | 0.15 | 10.43056 |

```
L0 = 27.92707 + 17.64027 + 13.70952 + 10.43056 = 69.70742 cases/day   ( = 487.95 per week )
```

i.e. **0.4% above the trailing 7-day rate** and 0.4% above the realised week ending 2026-10-18
(486). The weighting leans recent because the 7-day mean increment is the published best point
predictor for this outbreak; it does not go all the way there because the four windows agree to
within 4% anyway, so the choice barely matters (§7.3: pure-7-day gives a +4 cumulative median of
11 581 against the shipped 11 578, a 0.03% difference — but a worse backtest MAE, 0.230 vs 0.219).

**Death ratio.**

```
rho_raw = 0.20(0.454730) + 0.30(0.478400) + 0.30(0.472140) + 0.20(0.478280)
        = 0.0909460 + 0.1435200 + 0.1416420 + 0.0956560 = 0.4717640
rho     = 0.4717640 × RHO_ADJ(1.000) = 0.471766
```

`RHO_ADJ = 1.000`: backtest PART E finds the *total* death central bias crosses zero near
`RHO_ADJ` ≈ 1.04, but at the shipped persistence weight the case bias is +0.049 and the death bias
+0.053, so **only +0.004 of it is ratio-specific** — the rest is the case bias passed straight
through. A ratio correction of 0.4% is inside noise, so none is applied. The previous round used
0.98 on a ratio that was then still drifting down; §3.4 shows the drift essentially stopped eight
weeks ago. `rho = 0.4718` sits between the trailing 21-day ratio (0.4721) and the trailing 7-day
(0.4547), and matches the mean of the last three Sunday weeks (0.473).

### 4.2 The stochastic structure

Per path (all drawn once per path unless stated):

1. **Level** multiplier `lognormal(0, LEVEL_LOGSD = 0.075)`. The four re-centred estimators now span
   only ±1.5% about L0, so most of this is the sampling error of a weekly mean rather than estimator
   disagreement. Note that `LEVEL_LOGSD` and `WIN_SHOCK_SD` are **not separately identified** over a
   four-week horizon; only their combination is calibrated, and it is (§6.1).
2. **Growth** `r ~ r0 + GROWTH_SD · t₅`, **`GROWTH_SD = 0.0180`**/day, Student-t(5) tails rescaled to
   unit variance. That is ~3× the sd of the nine window estimates of §3.3 — the allowance for none
   of them being right — and gives a 90% interval of about ×0.81 … ×1.23 on the weekly factor.
   **Reduced from 0.0220 last round** because the window disagreement has halved (span 0.038 → 0.018
   per day) and because the backtest says so (§6.1).
3. **Random walk** on log-intensity, `RW_SD = 0.0145`/day — correlated drift that a single growth
   rate cannot represent. It is the structural counterpart of the staggered provincial epidemics
   (Ituri decreasing, North Kivu and Haut-Uélé sustained, Tshopo re-igniting, 66 of 178 health zones
   now affected and still rising).
4. **Regime shift**, one `lognormal(0, 0.050)` per path shared by all four windows and both metrics —
   a persistent step in reporting or ascertainment (surveillance capacity, access, funding, security).
5. **Window reporting shock**, one `lognormal(0, WIN_SHOCK_SD = 0.125)` per window, **shared by cases
   and deaths** (they come out of the same sitrep), drawn independently across windows. **Reduced
   from 0.140**: the backtest puts +1 cov90 at 0.81 with 0.105 and 0.88 with 0.125 against 0.90
   nominal (§6.1). The Sunday-week scatter about a flat level over the last five weeks is ≈0.09
   log-sd; the remainder is short-horizon *structural* error, which is exactly what the published
   evaluation found when un-recalibrated intervals covered 29–67%.
6. **Missed horizon report**, `MISS_PROB = 0.05` per horizon date, 25% of misses lasting two days
   rather than one (§3.5). Missed days are picked up by the following window, so the mechanism
   re-allocates counts between windows rather than destroying them.
7. **Counting noise**: window total ~ NegBin(mean, k = `K_DAY_CASES`(28) × n_days) for cases — the
   measured daily dispersion aggregated over the window.
8. **Deaths**: `mean_d = rho_path × (case intensity lagged DEATH_LAG_DAYS = 1 day) × window shock ×
   dev^0.85`, where `dev` is the realised case count divided by its own mean, and the draw is
   near-Poisson given cases (`K_DAY_DEATHS` = 90). `DEATH_CASE_NOISE_SHARE = 0.85` is what makes
   deaths **track the realised noisy case count** rather than carry independent noise. `rho` drifts
   at `RHO_BETA = −0.002`/week relative with a fat-tailed slope (`RHO_SLOPE_SD = 0.010`) spanning
   both signs, plus `RHO_EPS_SD = 0.025` per-window noise, clipped to [0.25, 0.75]. PART G confirmed
   the death bands are dominated by the shared window shock and the case coupling: varying
   `K_DAY_DEATHS` over 40–90 and `RHO_EPS_SD` over 0.020–0.045 moves death cov50/cov90 by **0.00**,
   so the measured values stand and the slightly thin death 50% band (§6.1) is structural, not a
   knob that was left untuned.
9. **Bulk reclassification hazard** `DUMP_HAZARD = 0.0040`/day (one event in 158 days, discounted
   because 88 dump-free days have followed and the suspected-case pipeline has shrunk to nothing in
   the series), median size 250 extra cases, log-sd 0.55, with 60% of them deaths — the 2026-07-22
   step's own within-step ratio was 236/369 = 0.640.

### 4.3 Dependence between horizons

The four intervals are **not independent**. Each path draws one level multiplier, one regime shift,
one growth rate and one continuous random walk, and the growth rate persists (damped) across all
four weeks, so a path that runs high at +1 tends to run high at +2…+4. Measured on the shipped
simulation, the Spearman rank correlation of `new` cases between horizons is

```
        +1      +2      +3      +4
 +1   1.000   0.332   0.368   0.368
 +2   0.332   1.000   0.572   0.609
 +3   0.368   0.572   1.000   0.698
 +4   0.368   0.609   0.698   1.000
```

+1 is the least correlated with the rest because the independent window shock (0.125) dominates
over seven days while the persistent growth rate has barely had time to act; by +3/+4 the
compounding growth term dominates and the correlation rises to 0.70. Within a window, cases and
deaths are correlated **0.91 → 0.97** across +1 → +4, because they share the window shock and
deaths track the realised case count. The window shock is **the one deliberately independent
component**: reporting wobble mostly re-allocates counts between weeks rather than creating them,
so it should partly average out of the cumulative.

Cumulative is accumulated **on each path** (`cum = anchor + cumsum(new)`) and only then quantiled.
Quantiles are therefore never added across horizons — and the gap is visible: anchor plus the sum
of the four published `new` medians is 11 548 for cases, while the published +4 cumulative median
is **11 578**, a +30 difference. Only at +1 does `cumulative = anchor + new` hold
quantile-by-quantile; the generator re-asserts that identity exactly after rounding, and the
validator confirms it at all 19 quantiles for both metrics.

---

## 5. Intervention effects within the window

Assessed at the population level and **not** added as a separate term.

*Pharmaceutical.* There is still **no licensed vaccine and no specific licensed treatment for
Bundibugyo virus disease**. What exists in DRC is a compassionate-use programme using a product
licensed against a different Ebola species, launched 2026-08-27 in Kisangani, with **70 000 doses
allocated and 50 000 of them earmarked for frontline and health workers** (ITV 2026-08-28,
Africanews 2026-08-30); as of 2026-10-07 **7 775 workers had been vaccinated**, plus 848 under the
BRAVO research protocol **which is suspended for supply shortages** (GNA/Xinhua 2026-10-09, carried
forward from the prior round); and an MSF study following **20 000 frontline workers in Ituri and
North Kivu** began 2026-09-19 (Anadolu). Candidate Phase Ib trials began in **Uganda**, not DRC.
These are occupational cohorts of a few thousand to a few tens of thousands inside a national
epidemic running at ~486 reported confirmed cases per week across 66 health zones in 8 provinces.
**No pharmaceutical step-change is modelled, and none is assumed to be missing.** Even a step
change in transmission inside the window would reach the *reported confirmed count* mostly after
the window, because reporting lags transmission.

*Non-pharmaceutical.* Case finding, isolation, contact tracing and safe burial are already running,
and their net effect is **already visible in the fitted decline** — the ×0.96–0.97/week of §3.2–3.3
over 42–56 days *is* the observed net response effect, and the flat plateau of the last three weeks
is what it currently amounts to. Adding a further effect on top would double-count the same signal.
The possibility of a *further* step gain — or of a loss, through the insecurity, displacement and
funding constraints repeatedly flagged, and through continued expansion into new health zones
(65 → 66 between 2026-10-11 and 2026-10-19) — is carried in the growth distribution's spread and in
`REGIME_SHIFT_SD`, not asserted as a median. **No turning point is imposed in either direction;**
the series shows a step down in mid-September followed by three flat weeks, not a break.

---

## 6. Calibration, and the prior rounds scored

### 6.1 Rolling-origin backtest (`numbers_backtest_2026-10-20.py`, `numbers_sweep_2026-10-20.py`)

The **identical** estimator and simulator are replayed at 16 historical pseudo forecast dates
(every Tuesday 2026-06-30 → 2026-10-13), each time seeing only the series truncated at that date,
re-deriving the anchor and horizons by the shipped rules, and scoring whatever the series has since
reported — 58 case points and 58 death points.

**Shipped parameter set:**

| | n | bias (mean log obs/median) | MAE (log) | cov50 | cov90 |
|---|---|---|---|---|---|
| cases, all | 58 | +0.048 | 0.219 | **0.52** | **0.91** |
| deaths, all | 58 | +0.056 | 0.240 | 0.43 | **0.91** |
| cases +1 / +2 / +3 / +4 | 16/15/14/13 | +0.06 / +0.05 / +0.06 / +0.02 | — | 0.50/0.60/0.43/0.54 | 0.88/0.93/0.93/0.92 |
| deaths +1 / +2 / +3 / +4 | 16/15/14/13 | +0.05 / +0.07 / +0.07 / +0.03 | — | 0.62/0.40/0.36/0.31 | 0.94/0.93/0.86/0.92 |

PIT deciles: cases `[2,8,7,5,4,8,8,3,6,7]`, deaths `[3,8,5,7,5,9,3,4,8,6]` — acceptably flat for 58
heavily overlapping points. The whole-record positive bias is the July–August growth-phase artefact
decomposed in §4.1; over the Sep–Oct plateau origins the case central bias is **−0.002**.

**How the widths were reached (PART C, 4×4 sweep):**

| `GROWTH_SD` × `WIN_SHOCK_SD` | cases cov50 | cases cov90 | +1 cov90 | +4 cov90 |
|---|---|---|---|---|
| 0.018 × 0.105 | 0.50 | 0.90 | **0.81** | 0.92 |
| **0.018 × 0.125 — shipped** | **0.52** | **0.91** | **0.88** | **0.92** |
| 0.018 × 0.140 | 0.53 | 0.93 | 0.94 | 0.92 |
| 0.022 × 0.140 (previous round's values) | 0.55 | 0.93 | 0.94 | 0.92 |
| 0.028 × 0.140 | 0.60 | 0.97 | 0.94 | 1.00 |

The shortfall splits exactly as it did last round into a **horizon-flat** part governed by
`WIN_SHOCK_SD` and a **compounding** part governed by `GROWTH_SD`. The previous round's (0.022,
0.140) now over-covers (0.55/0.93 against 0.50/0.90 nominal); (0.018, 0.125) lands on nominal at
every horizon, so the bands were **narrowed, not widened, this round**. `LEVEL_LOGSD` and
`REGIME_SHIFT_SD` keep their measured values; PART G showed the death-band knobs move nothing.

**An independent empirical check on the +1 band** (`numbers_validate_2026-10-20.py`): the published
+1 `new` case band is ×0.72 … ×1.41 of its median at 90% and ×0.88 … ×1.14 at 50%. Applied to the
nine realised week-over-week moves of the series since 2026-08-23 (×0.880, ×0.917, ×1.136, ×0.976,
×0.830, ×0.806, ×1.272, ×0.951, ×1.050): **9 of 9 fall inside the 90% band (nominal 8.1) and 6 of 9
inside the 50% band (nominal 4.5)**. Slightly wide, well within noise on nine overlapping points —
and the two extreme moves (×0.806 and ×1.272) happened three and four weeks ago, so a band that did
not reach them would be indefensible.

### 6.2 The prior rounds of this task (`numbers_priorcheck_2026-10-20.py`)

Across all twelve previous rounds, **84 windows have now closed completely**. Scored against the
series (a window is scored only when both its boundaries are reported dates — no interpolation):

| | n | mean log(obs/median) | median ratio | MAE (log) | frac. in 50% band | frac. in 90% band |
|---|---|---|---|---|---|---|
| cases | 42 | −0.005 | 1.00 | 0.221 | 0.50 | 0.95 |
| deaths | 42 | +0.002 | 0.98 | 0.208 | 0.55 | 0.95 |

So the task's published medians are **unbiased on average and close to nominally calibrated** — but
round by round they whipsaw: −0.336, +0.076, +0.489, −0.176, −0.084, +0.122, −0.107, −0.320,
−0.069, +0.411, +0.120, **+0.083**.

**The last three rounds, in detail — this is the comparison that drove the changes below:**

| round | horizon | window | observed `new` | prior median | ratio | percentile in that round's band |
|---|---|---|---|---|---|---|
| 2026-09-29 | cases +1 / +2 / +3 | 8 d / 7 d / 7 d | 536 / 463 / 486 | 395 / 303 / 272 | 1.36 / 1.53 / 1.79 | **90 / 92 / 95** |
| 2026-09-29 | deaths +1 / +2 / +3 | | 247 / 233 / 221 | 198 / 150 / 135 | 1.25 / 1.55 / 1.64 | 81 / 92 / 91 |
| 2026-10-06 | cases +1 / +2 | 9 d / 7 d | 624 / 486 | 551 / 423 | 1.13 / 1.15 | 74 / 69 |
| 2026-10-06 | deaths +1 / +2 | | 301 / 221 | 265 / 202 | 1.14 / 1.09 | 74 / 63 |
| **2026-10-13** | **cases +1** | **8 d** | **574** | **519** | **1.106** | **68** |
| **2026-10-13** | **deaths +1** | **8 d** | **266** | **249** | **1.068** | **61** |

**What the comparison says.** Three consecutive rounds under-predicted, by a shrinking margin:
90th → 74th → 68th percentile for cases. The 2026-09-29 round fitted its central trend to the
late-September fall (×0.869/week) and was beaten upward at every horizon — a textbook case of
trend-chasing a reporting trough. The following two rounds diagnosed that, shrank the trend toward
persistence, and converged: the 2026-10-13 round's L0 of 65.157 cases/day was **9% below** the
71.75/day the series actually printed over its 8-day bridging window (574 cases, 266 deaths from
8978/4336 on 2026-10-10 to 9552/4602 on 2026-10-18).

**Changes made this round as a direct result:**

1. **The residual under-prediction is a level problem, not a trend problem, and it has resolved
   itself.** The prior round's anchor week (434 cases over the 7 days to 2026-10-10) was a local
   dip; today's four level windows agree at 67.8–70.0 cases/day (§3.2), so L0 = 69.71 rests on a
   much firmer base than 65.16 did. No *ad hoc* upward nudge is applied, because the data no longer
   support one — an explicit judgment, and the main reason the +1 median (489) sits essentially at
   the realised last week (486) rather than above it.
2. **The shrinkage is kept at 0.50**, now justified on the period-split evidence rather than on a
   whole-record zero-crossing (§4.1). Keeping it fixed means this round's change in the forecast is
   attributable to the data.
3. **The bands were narrowed where the backtest said they were wide**: `GROWTH_SD` 0.022 → 0.018
   and `WIN_SHOCK_SD` 0.140 → 0.125, because the nine growth windows have converged and because
   (0.022, 0.140) now over-covers at 0.55/0.93. Net: the +1 `new` log-sd falls from 0.222 (over
   8 days) to 0.206 (over 7), and +4 from 0.469 to 0.391.
4. **`RHO_ADJ` 0.995 → 1.000**, because the ratio-specific backtest bias is only +0.4% once the case
   bias is netted out, and because the ratio has been flat for eight weeks.
5. **`K_DAY_CASES` 45 → 28**, because measured daily case dispersion has roughly doubled (§3.4).
6. **`MISS_PROB` 0.07 → 0.05**, because reporting has been unbroken for nine days and Sundays are
   13/13 over 90 days.
7. **No bridging-interval scaling is needed** for the first time in four rounds: the anchor is
   itself a Sunday, so +1 covers exactly 7 days.

---

## 7. Tracing every CSV value

### 7.1 The deterministic central path (`numbers_params_2026-10-20.json`)

`mu(t) = L0 · exp(r0 · Σ_{k≤t} 0.85^((k−1)/7))` with **L0 = 69.70742** and **r0 = +0.00159675**;
deaths are `rho · mu` lagged one day, with **rho = 0.471766**:

| horizon | days | Σ mu = central `new` cases | central `new` deaths | shipped median cases | shipped median deaths |
|---|---|---|---|---|---|
| +1 | 7 | **490.94** | **231.21** | **489** | **230** |
| +2 | 7 | **495.64** | **233.53** | **498** | **234** |
| +3 | 7 | **499.66** | **235.47** | **502** | **235** |
| +4 | 7 | **503.11** | **237.13** | **507** | **237** |

The simulated medians reproduce the deterministic path to within 0.8% for cases and 0.6% for
deaths; the differences are the median-vs-mean shift of a right-skewed compounded distribution, the
~1% downward pull of the missed-report mechanism and the upward pull of the dump hazard, acting in
opposite directions.

Cumulative medians follow by path-wise accumulation, **not** by adding medians:
9552 + 489 = **10 041** at +1 (this identity holds at *every* quantile, by construction), then
**10 548**, **11 061**, **11 578**. Deaths: 4602 + 230 = **4832**, then **5070**, **5311**,
**5555**. The implied median deaths/cases per window is 0.470 / 0.470 / 0.468 / 0.467 — the
`RHO_BETA` drift, visible and small — and the implied cumulative reported ratio on 2026-11-15 is
**0.4798**, against 0.4818 at the anchor.

**In words: the central forecast is that the series stays on its current plateau of about 490–505
reported confirmed cases and 230–237 reported confirmed deaths per week for the next four weeks**,
a drift of +1.1%/week before damping, which over four weeks amounts to +3.7% on the weekly case
total. That is not a claim of resurgence; it is as close to flat as the blend-and-shrink
machinery lands given that four of the nine growth windows are positive.

### 7.2 Where the named scenarios fall in the shipped distribution

Each scenario carries the trailing-7-day rate at the anchor (**69.4286 cases/day = 486.0/week**)
forward at a stated weekly factor (`numbers_forecast_2026-10-20.py`):

| scenario | +1 | +2 | +3 | +4 | percentiles of `new` cases | +4 cumulative | pctile |
|---|---|---|---|---|---|---|---|
| 14-day QP fit continues (×1.078/wk) | 524 | 564 | 608 | 656 | 63 / 69 / 73 / 76 | 11 904 | 74 |
| 28-day QP fit continues (×1.076/wk) | 523 | 563 | 606 | 652 | 63 / 69 / 73 / 76 | 11 896 | 73 |
| 21-day QP fit continues (×1.024/wk) | 498 | 509 | 521 | 534 | 53 / 54 / 55 / 56 | 11 614 | 53 |
| **shipped central path** | **491** | **496** | **500** | **503** | **51 / 49 / 49 / 49** | **11 541** | **47** |
| flat persistence (×1.000/wk) | 486 | 486 | 486 | 486 | 49 / 46 / 46 / 45 | 11 496 | 43 |
| 42-day QP fit continues (×0.981/wk) | 477 | 468 | 459 | 450 | 45 / 40 / 39 / 37 | 11 406 | 35 |
| 56-day QP fit continues (×0.974/wk) | 473 | 461 | 449 | 437 | 44 / 38 / 36 / 34 | 11 372 | 32 |
| 8-week weekly regression (×0.973/wk) | 473 | 460 | 448 | 436 | 43 / 38 / 35 / 34 | 11 368 | 32 |
| 10-day QP fit continues (×0.950/wk) | 462 | 439 | 417 | 396 | 39 / 31 / 28 / 25 | 11 266 | 23 |

**This is the single most useful table for judging the forecast.** The shipped median sits between
flat persistence (43rd percentile on +4 cumulative) and the 21-day fit (53rd). A reader who
believes the medium-run −2 to −3%/week decline will resume should read the **23rd–35th percentile**
column (+4 weekly new cases ≈ 396–450, +4 cumulative cases ≈ 11 270–11 410); a reader who believes
the 14/28-day positive fits should read the **73rd–76th** (+4 weekly new cases ≈ 650, cumulative
≈ 11 900). Both are well inside the band by design.

Other probabilities from the shipped distribution:
P(+4 week is lower than the +2 week) = **0.47**; P(+4 weekly new cases < 400) = **0.26**;
P(> 600) = **0.32**; P(cumulative cases on 2026-11-15 > 11 000) = **0.92**, P(> 12 000) = **0.21**;
P(cumulative deaths on 2026-11-15 > 5500) = **0.60**.

### 7.3 How little the window sets matter (`numbers_windowcheck_2026-10-20.py`)

| growth-window weight set | fitted ×/wk | r0 ×/wk | +1 median | +4 median | +4 cumulative | backtest bias | backtest MAE |
|---|---|---|---|---|---|---|---|
| **shipped {10:.10,14:.15,21:.20,28:.25,42:.15,56:.15}** | 1.0226 | 1.0112 | **489** | **506** | **11 578** | +0.049 | 0.219 |
| previous round's {14:.20,21:.25,28:.25,56:.30} | 1.0317 | 1.0157 | 492 | 514 | 11 601 | +0.047 | 0.215 |
| long-weighted {21:.10,28:.15,35:.20,42:.25,56:.30} | 1.0059 | 1.0030 | 484 | 491 | 11 537 | +0.043 | 0.218 |
| short-weighted {10:.30,14:.30,21:.25,28:.15} | 1.0243 | 1.0121 | 490 | 508 | 11 584 | +0.055 | 0.237 |
| equal {10,14,21,28,42,56} | 1.0126 | 1.0063 | 486 | 498 | 11 556 | +0.048 | 0.220 |

(This table is run at 60 000 paths rather than the shipped 200 000, so its "shipped" row reads
+4 = 506 against the shipped 507 — Monte Carlo noise of 0.2%, which is the resolution at which the
comparison should be read.)

Five very different window sets give +4 cumulative medians of **11 537 … 11 601, a spread of
0.6%**, and rolling-origin biases within 0.012 of one another. Three level-window sets give
11 548 … 11 581, a spread of 0.3%. **The level dominates a four-week horizon; the growth
disagreement of §3.3 is real but small in its effect on this forecast.** Equivalently: the choice
of `GROWTH_PERSISTENCE_WEIGHT` between 0.35 and 0.65 moves the +4 cumulative median by about 2%,
which is a fifth of the width of the +4 50% interval.

### 7.4 Why the bands widen the way they do

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases `new` 90% band | 350–689 | 324–772 | 293–865 | 266–963 |
| implied log-sd | 0.206 | 0.264 | 0.329 | 0.391 |
| as a ratio to the median | ×0.72 … ×1.41 | ×0.65 … ×1.55 | ×0.58 … ×1.72 | ×0.52 … ×1.90 |
| deaths `new` 90% band | 162–328 | 151–365 | 137–408 | 124–454 |
| implied log-sd | 0.214 | 0.268 | 0.332 | 0.394 |
| cases `cumulative` 90% band | 9902–10 241 | 10 279–10 938 | 10 618–11 719 | 10 923–12 601 |
| implied log-sd | 0.010 | 0.019 | 0.030 | 0.043 |
| deaths `cumulative` 90% band | 4764–4930 | 4944–5257 | 5107–5620 | 5252–6024 |

At +1 the width is dominated by the window reporting shock (0.125), the anchor-level uncertainty
(0.075) and counting noise; the growth rate has had only seven days to diverge. From +2 the
persistent growth-rate uncertainty compounds, and by +4 it dominates: the `new` band spans
×0.52 … ×1.90 of the median. That is honest for a four-week-ahead reported count on a curve whose
10-day and 28-day fits disagree by 13 percentage points per week — and **+4 is beyond the 21-day
maximum operational horizon that the published rolling-origin evaluation of this outbreak
recommends**, which is itself a reason the +4 band is this wide. Deaths are 1–4% wider than cases
at every horizon because the ratio carries its own slope and noise on top of the shared case spread.

Cumulative bands are proportionally far tighter (+4: 10 923–12 601 around 11 578, ×0.94 … ×1.09)
because the 9552 already banked at the anchor is certain; the uncertainty applies only to the
~2000-case increment.

Compared with the previous round, every band is **narrower** in log terms (+1 `new` 0.222 → 0.206,
+4 0.469 → 0.391), for the reasons in §6.1 — and this is the one change a reader should be most
sceptical of, since it rests on 58 overlapping backtest points.

---

## 8. Key assumptions, and where the data are thin

1. **The series stays on the ≈486 cases / ≈225 deaths per week plateau it has held for three
   weeks, with a token upward drift.** This is by far the largest assumption. The data disagree
   about its direction: the 10-day fit says −5%/week, the 14- and 28-day fits say +8%/week, the
   42–56-day fits say −2 to −3%/week, and the last three weeks taken together say zero. The central
   path takes a blend across six windows (+2.3%/week) shrunk 50% toward persistence (+1.1%/week
   before damping). §7.2 gives the percentile of every alternative so a reader can substitute their
   own view.
2. **No turning point is imposed, in either direction.** The growth random walk and the Student-t
   growth draw let paths re-accelerate or break downward; nothing forces either. 47% of simulated
   paths have a lower +4 week than +2 week.
3. **No saturating curve.** Explicitly rejected on published evidence for this outbreak.
4. **No pharmaceutical step-change within the window** — no licensed vaccine or specific treatment
   for this virus species exists; what is deployed is an occupational compassionate-use programme
   (7 775 workers as of 2026-10-07, research arm suspended for supply) plus a 20 000-worker study,
   against a national epidemic of ~486 reported cases/week. Non-pharmaceutical response effects are
   assumed to continue at their currently observed net strength, no more and no less.
5. **The reported deaths/cases ratio stays near 0.47.** Flat across every trailing window length at
   the anchor (0.455–0.484) and stable for eight weeks after falling from 0.573 in mid-August. A
   small continued downward drift is carried; the slope uncertainty spans both signs.
6. **Reporting continues at roughly the current cadence.** The model carries a 5% chance that a
   horizon Sunday itself is unreported, and ordinary wobble through the window shock. A *sustained*
   reporting breakdown — plausible given the insecurity, access and funding constraints repeatedly
   flagged — is outside the modelled range and would push outturns below the band.

**Where the data are too thin for a defensible forecast, stated plainly:**

- **+4 is a 28-day horizon.** The published rolling-origin evaluation of this outbreak recommends 21
  days as the operational maximum and **did not evaluate 28 days at all**, for want of mature
  history. The +4 row rests on a structural argument (compounding growth uncertainty) plus a
  backtest with only **13 +4 observations**, not on a well-sampled +4 error distribution. Treat the
  +4 median as a centre of mass, not a point prediction.
- **The sign conflict between windows cannot be resolved from 148 daily totals.** Whether the
  week ending 2026-09-27 (383 cases) was a genuine dip or a reporting trough caught up the
  following week, and whether the three flat weeks since are a plateau or the pause before the next
  step down, is not identifiable from the national series alone. The forecast does not claim to
  know; it spreads the distribution across all of it.
- **No sub-national detail is in the reference series.** The provincial staggering that keeps the
  national curve flat (Ituri decreasing, North Kivu and Haut-Uélé sustained, Tshopo re-igniting,
  66 of 178 health zones affected and rising) is known only from UKHSA and ECDC narrative and is
  represented only crudely, through the random walk and the persistence shrinkage. A province-level
  model is not possible from this file.
- **The feed is revised retrospectively.** The confirmed series has been stable over every overlap
  so far and ECDC and UKHSA republish it unchanged, but ECDC itself warns the figures are under
  continuous harmonisation. A late revision to the confirmed counts would move the anchor itself
  and is not modelled.
- **Backtest coverage is estimated from 58 heavily overlapping points** spanning two different
  epidemic regimes. Full-record cov50/cov90 of 0.52/0.91 (cases) and 0.43/0.91 (deaths) are close
  to nominal, but with roughly 15 effective independent observations the standard error is several
  percentage points, and the narrowing in §6.1 item 3 should be read with that in mind.
- **The death 50% band is thin in the backtest** (cov50 0.43, and 0.31–0.40 at +2…+4) and PART G
  showed no death-specific knob fixes it: it is a consequence of deaths being tied to the realised
  case count through a shared window shock. The 90% band is at nominal (0.91), so the headline
  intervals are sound; the inner death quantiles are the least trustworthy numbers in the file.
- **The ECDC/UKHSA health-zone and province counts are web figures, not in-repo ones**, and enter
  only as qualitative context for the random-walk and regime terms. They supply no count the
  forecast depends on.

---

## 9. Self-check (`numbers_validate_2026-10-20.py` — **491 checks, 0 failures**)

- Header matches the required 27-field string **exactly**; **16 data rows**; `country` = `DRC` on
  every row; `forecast_date` = 2026-10-20 on every row; exactly one row per metric × type × horizon
  (the full 2 × 2 × 4 set, no duplicates).
- Anchor and horizons re-derived independently from the series, not read from the CSV:
  **2026-10-18 / 9552 / 4602**; 2026-10-25, -11-01, -11-08, -11-15; `days_from_anchor` 7, 14, 21, 28.
- `new` at +1 covers the **7-day** bridging interval 2026-10-19 … 2026-10-25; +2…+4 each cover
  exactly 7 days.
- All 304 quantile values are non-negative integers; every row ascends
  `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90`.
- Cumulative ≥ anchor at every quantile and non-decreasing across horizons at every quantile.
- `+1 cumulative = anchor + +1 new` at **all 19 quantiles**, both metrics.
- Every current-outbreak figure traces to `data/processed/DRC_numerical_data_daily.csv`; every web
  input is cited in §1.2 with its URL and publication date, and none supplied a count the forecast
  depends on — the three that quote current figures (ECDC for 2026-10-17, UKHSA for 2026-10-11 and
  for the week ending 2026-10-11) agree with the in-repo series exactly.
