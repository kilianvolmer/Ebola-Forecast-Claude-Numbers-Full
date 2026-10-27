# DRC — reported confirmed case & death numbers forecast
## Round 2026-10-27 (2026 Bundibugyo virus disease outbreak)

**Output:** `forecasts/numbers/2026-10-27_full.csv` — 16 rows, DRC only
**Forecast date:** 2026-10-27  **Information cutoff:** 2026-10-27 00:00 UTC (pipeline shared issue time)
**Anchor:** 2026-10-24 — cumulative confirmed **cases 9964**, cumulative confirmed **deaths 4841**

This forecasts **reported confirmed counts only** — what the national series will print on
2026-11-01, -11-08, -11-15 and -11-22. It is not a forecast of true infections, of curve shape or
turning points, of geographic spread, or of under-ascertainment. No under-reporting correction is
applied anywhere. No clinical, laboratory, diagnostic, treatment or sample-handling content enters
at any point; the only non-repository material used is population-level epidemiology, programme
status and forecasting methodology.

**Headline of this round:** cases are flat; **reported deaths have stepped up**. The series printed
239 confirmed deaths in the six days 2026-10-19…-10-24 (39.83/day) against 32–36/day over the four
weeks before, while cases stayed at ~68.7/day. The reported deaths/cases ratio is now monotone in
window length (7 d 0.550 → 56 d 0.492). The forecast follows **about half** of that step in the
median — 37.13 reported deaths/day against 34.62 over 21 days and 39.83 over the last six — and
widens the ratio's uncertainty so that both full reversion and full persistence sit inside the
bands.

---

## 1. Sources

### 1.1 In-repo — the only source of current-outbreak figures

| File | What it was used for |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` (156 DRC rows, 2026-05-14 → 2026-10-24; 154 carry both confirmed metrics) | **Every** current-outbreak number in this document: the anchor, all levels, all growth fits, dispersion, the death:case ratio, the reporting-gap census, and every backtest and prior-round actual. Columns used: `national_cumulative_confirmed_cases`, `national_cumulative_confirmed_deaths`. |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance of the series (INRB-UMIE/BDBV2026-Data feed, with INSP sitrep fallback). |
| `data/processed/outdated_INSP_reports.csv` | Evidence that the feed is retrospectively revised (§3.6). |
| `forecasts/numbers/2026-07-28_full.csv` … `2026-10-20_full.csv` and the matching `reasoning/*_numbers-forecast-full.md` | The thirteen prior rounds of this task, scored in §6.2. **No `prior_forecasts/` mount exists in this repository** (checked), so the in-repo copies are what was compared. |
| `data/processed/uganda/` | Available for context; Uganda's outbreak was declared over on 2026-08-27 and contributes nothing to a DRC reported-count forecast. Not used. |

### 1.2 Web — qualitative, programme and methodological context only, never a count this forecast depends on

| Source | Published / retrieved | What it contributed |
|---|---|---|
| [ECDC — Ebola disease outbreak in the DRC and Uganda](https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda) and its event page [2026-EIP-00026 / 2026-10-26](https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-10-26) | page last updated 2026-10-26 16:30; retrieved 2026-10-27 | **9 964 confirmed cases with data up to 2026-10-24 — identical to the in-repo anchor row.** Also identical to the series: 1 008 hospitalised in isolation, 2 670 recovered, **+88 cases / +38 deaths** on the latest day (series 2026-10-23→-10-24: +88/+38), and **260 cases / 154 deaths since data up to 2026-10-20** (series 9964−9704 = 260, 4841−4687 = 154). **8 provinces, 66 of 178 health zones.** **87.1% of identified case contacts under follow-up** (79.9% in September — surveillance is tightening). ECDC states the DRC confirmed-case and death data are "under continuous review and harmonisation" and that the outbreak is **likely larger than currently reported**. **One disagreement, noted:** the page's detail field gives **4 851** deaths where its own overview field gives **4 841**, which is the in-repo value; the in-repo 4 841 is used and is the figure consistent with ECDC's own daily increments. |
| [UKHSA — Outbreaks under monitoring, week 42 (week ending 16 Oct 2026)](https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-42-week-ending-16-october-2026) | published 2026-10-22 (the most recent edition at the cutoff) | **9 552 confirmed cases / 4 602 deaths as of 2026-10-18 — identical to the in-repo row**, and a weekly death increase of **+221**, which is exactly the in-repo Sunday-week total for the week ending 2026-10-18. **One disagreement, noted:** its stated weekly *case* increase of **+468** is 18 below the series' own week-on-week difference (9552 − 9066 = **486**); the cumulative figures, which are what this forecast uses, agree exactly. **66 health zones across 8 provinces** (Ituri, North Kivu, South Kivu, South-Ubangi, **North-Ubangi**, Haut-Uélé, Bas-Uélé, Tshopo); the newest affected area is **Wapinda** health zone in North-Ubangi, on the Central African Republic border. Qualitative trend: incidence **"remains high and fluctuating nationally"**; **Ituri (6 960 cases / 3 217 deaths) shows "a general decrease in the number of newly reported cases"**; transmission persists in **North Kivu** (2 084 / 1 176) and **Haut-Uélé** (415 / 177). |
| [medRxiv 10.64898/2026.07.28.26359159 — "How Predictable Was the 2026 Bundibugyo Virus Disease Outbreak? A Rolling-Origin Evaluation of Short-Term Forecast Models…"](https://www.medrxiv.org/content/10.64898/2026.07.28.26359159v1.full) | posted 2026-07-30; evaluation data 2026-05-14 → 2026-07-20 | Methodology only, carried forward from prior rounds. 55 rolling origins, 7/14/21-day horizons, scored by MAPE / 80% coverage / WIS. The naive **"mean of the last seven daily increments" baseline had the best or near-best point accuracy for cases at every horizon**. The saturating **Gompertz model was excluded for the worst interval coverage of all candidates** (25.9–34.1% against 80% nominal). **Un-recalibrated 80% intervals decayed to 66.7 / 41.0 / 29.0% coverage at 7 / 14 / 21 days.** The authors recommend **21 days as the longest routine operational horizon** and did not evaluate 28 days — our +4 is 29 days. |
| [CDC MMWR 75(22) — "Modeled Scenario Projections for the Ebola Disease Outbreak Caused by Bundibugyo Virus, 2026"](https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm) | published 2026-06-11 | Existing published scenario analysis for this outbreak, for context on what other forecasts assumed. A branching-process model calibrated to cumulative deaths, run under isolation-coverage scenarios; its most optimistic scenarios have been overtaken by the realised trajectory. Used only to confirm that no published scenario set is a better anchor for *reported counts* than the series itself. No parameter is taken from it. |
| [ITV News](https://www.itv.com/news/2026-08-28/dr-congo-begins-vaccinations-to-fight-fastest-growing-ebola-outbreak) (2026-08-28), [Africanews](https://www.africanews.com/amp/2026/08/30/drc-launches-ebola-vaccination-campaign-as-outbreak-continues-to-spread/) (2026-08-30), [Anadolu](https://www.aa.com.tr/en/africa/doctors-without-borders-launches-ebola-vaccination-study-in-dr-congo/4062018) (2026-09-19) | as dated | Population-level programme status used in §5: DRC's campaign launched **2026-08-27 in Kisangani** using a product licensed against the *Zaire* species, **not** against Bundibugyo; **70 000 doses allocated, 50 000 earmarked for frontline and health workers** under compassionate use; an MSF study following **20 000 frontline workers** in Ituri and North Kivu. **There is no licensed vaccine and no specific licensed treatment for Bundibugyo virus disease.** |
| GNA/Xinhua (2026-10-09), **as quoted in this repository's 2026-10-13 round** | 2026-10-09 | 7 775 health and frontline workers vaccinated in DRC under compassionate use as of 2026-10-07, plus 848 under the BRAVO research protocol **which is suspended for supply shortages**; candidate Phase Ib trials began in **Uganda**, not DRC. Carried forward from the prior round's reasoning file rather than re-fetched. |

Nothing operational, biological or clinical was read, retained or used from any of these sources.
The two numerical disagreements found are stated above; both are in web sources, both are small,
and in both cases the in-repo series is internally consistent and is what the forecast uses.

### 1.3 Code — all under `reasoning/code/`, all executed

| Script | Role |
|---|---|
| `numbers_diag_2026-10-27.py` | Series diagnostics A–K: frame, gap-aware increments, rolling and anchor-aligned weekly totals, trailing-window rates, interval-censored quasi-Poisson growth fits over nine windows, weekly-total regressions, dispersion, death:case ratios, bulk-dump scan, reporting-gap census. Writes `numbers_diag_2026-10-27.json`. |
| `numbers_diag2_2026-10-27.py` | Round-specific diagnostics L–O: **true-Sunday** weekly totals (the grid the horizons live on, which is *not* the anchor-aligned grid this round), the deaths/cases ratio trend, the still-open prior-round windows scored on the days observed so far, and the weekday profile of reported increments. Writes `numbers_diag2_2026-10-27.json`. |
| `numbers_model_2026-10-27.py` | **The model.** Holds the named `PARAMS` block, the estimator (`estimate`) and the Monte Carlo (`simulate`). Imported identically by the generator, the backtest, the sweep and the window check, so everything below scores exactly the procedure that ships. |
| `numbers_backtest_2026-10-27.py` | Rolling-origin backtest at **17** historical pseudo-forecast dates (2026-06-30 → 2026-10-20). PART A sweeps the shrinkage on the deterministic central path; PART B scores the full predictive distribution; PART C sweeps the two width parameters; PART D the level-window set; PART E `RHO_ADJ`; PART F the ratio-window set; PART G `RHO_EPS_SD` × `K_DAY_DEATHS`. |
| `numbers_sweep_2026-10-27.py` | Parameter selection by **proper scoring rule** — weighted interval score over the 19 published quantile levels (PARTS F/F2), level-window sets (PART L), ratio-window sets (PART R), confirmation (PART H). |
| `numbers_windowcheck_2026-10-27.py` | Sensitivity of the shipped answer to all four window sets, the shrinkage, and the two ratio-uncertainty knobs (§7.3). |
| `numbers_priorcheck_2026-10-27.py` | Scores all thirteen prior rounds of this task against what the series has since reported (§6.2). |
| `numbers_forecast_2026-10-27.py` | **The generator.** Writes the shipped CSV and `numbers_params_2026-10-27.json`, and prints the trace tables of §7. |
| `numbers_validate_2026-10-27.py` | Independent self-check: re-derives the anchor and horizons from the series and tests every specification condition on the CSV, plus an empirical reality check on the +1 band. **494 checks, 0 failures.** |

**No value in the CSV was typed by hand.** Every figure is a quantile of the simulated joint
distribution, written by the generator. Run as
`python3.13 reasoning/code/numbers_forecast_2026-10-27.py` (the environment's default `python3`
is 3.11 without numpy; 3.13 has numpy 2.5.3).

---

## 2. Frame

- **`anchor_date` = 2026-10-24**, the latest date ≤ the cutoff on which the DRC series reports
  either cumulative confirmed metric. Both metrics report on that date, so both anchors share it:
  **cases 9964, deaths 4841** (cumulative reported ratio 4841/9964 = **0.4858**).
- Horizons = the first four Sundays strictly after 2026-10-27 (a Tuesday):

| horizon | `horizon_date` | `days_from_anchor` | interval that `new` covers | length |
|---|---|---|---|---|
| +1 | 2026-11-01 | **8** | 2026-10-25 … 2026-11-01 | **8 days** |
| +2 | 2026-11-08 | 15 | 2026-11-02 … 2026-11-08 | 7 days |
| +3 | 2026-11-15 | 22 | 2026-11-09 … 2026-11-15 | 7 days |
| +4 | 2026-11-22 | 29 | 2026-11-16 … 2026-11-22 | 7 days |

**The anchor is a Saturday**, so the +1 bridging interval is **8 days — one day longer than a
week** and the +1 `new` median is *not* directly comparable with the +2…+4 medians (it is ~8/7 of
them). Two consequences run through the whole document:

1. The **trailing-7-day window ending at the anchor is not a Sunday week.** The last complete
   Sunday week ended 2026-10-18; the current Sunday week (ending 2026-10-25) is 6/7 reported.
2. The trailing 7-day window opens on 2026-10-18 (+97 cases) *without* its low partner 2026-10-17
   (+40). That pair splits inside the 7-day window and inflates it — see §3.3. This is the single
   most consequential measurement issue of the round and it is handled explicitly.

All frame values were re-derived independently from the series by `numbers_validate_2026-10-27.py`
and matched, including that the anchor is a Saturday and all four horizon dates are Sundays.

---

## 3. What the series says

### 3.1 The daily record at the anchor

Reported increments over the last sixteen intervals (diag B). Cases per day: 62.0 (the 3-day
2026-10-06→10-09 interval), 64, 88, 78, 68, 65, 71, 67, 40, 97, 85, 67, 61, 51, 60, **88**;
deaths 36.7, 21, 45, 29, 31, 37, 32, 26, 25, 41, 44, 41, 40, 30, 46, **38**.

Reporting has been **unbroken for 16 consecutive days** (2026-10-09 … -10-24). The anchor day prints **+88 cases and
+38 deaths**, close to the local mean for cases and above it for deaths.

### 3.2 Cases: still flat, on the grid that matters

The horizons are Sundays, so the relevant history is **true-Sunday weekly totals** (diag2 L) —
not the anchor-aligned (Saturday-ending) weeks of diag E:

| week ending (Sun) | 08-02 | 08-09 | 08-16 | 08-23 | 08-30 | 09-06 | 09-13 | 09-20 | 09-27 | 10-04 | 10-11 | **10-18** |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cases | 540 | 579 | 640 | 563 | 516 | 586 | 572 | 475 | 383 | 487 | 463 | **486** |
| deaths | 270 | 304 | 367 | 302 | 270 | 276 | 284 | 222 | 192 | 224 | 233 | **221** |
| deaths/cases | .500 | .525 | .573 | .536 | .523 | .471 | .497 | .467 | .501 | .460 | .503 | **.455** |

Plus the **partial current Sunday week** (2026-10-19 … -10-24, 6 of 7 days):
**412 cases = 68.67/day → 481 pro-rata**, **239 deaths = 39.83/day → 279 pro-rata**.

So on the Sunday grid the last four readings for cases are **487, 463, 486, (481)** — flat. The
log-linear regressions on Sunday weeks (diag2 L) read ×0.9990/wk over 3 weeks, ×1.0687 over 4,
×1.0238 over 5, ×0.9816 over 6, ×0.9730 over 8, ×0.9666 over 10, ×0.9749 over 12 — i.e. flat at the
short end, −2 to −3%/week over the medium run. UKHSA's week-42 narrative matches exactly:
incidence "remains high and fluctuating", **Ituri decreasing**, North Kivu and Haut-Uélé sustained,
a new province (North-Ubangi) just added. A flat national total made of a declining province plus
sustained and newly igniting ones is precisely what the series shows.

### 3.3 The 7-day case window is the one outlier — and it is a reporting-pair artefact

Trailing mean daily case rates at the anchor, over **every** window length from 5 to 22 days
(computed directly from the series; windows whose start date is unreported are skipped):

| window | 5 | **6** | **7** | **8** | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 18 | 19 | 20 | 21 | 22 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cases/day | 65.40 | **68.67** | **72.71** | **68.62** | 68.44 | 68.70 | 68.36 | 68.33 | 69.08 | 70.43 | 70.00 | 68.67 | 68.37 | 68.05 | 67.62 | 69.18 |

Fifteen of the sixteen windows lie in **67.6–70.4/day**. Only the 7-day window reads 72.71 — **6%
above its neighbours on both sides**. The cause is mechanical: the 7-day window opens on
2026-10-18, which printed **+97** after 2026-10-17 printed **+40**; the pair averages 68.5/day,
exactly the local mean, but the 7-day boundary takes the high half and leaves the low half out.
The 6-day and 8-day windows, which take both or neither, both read 68.6–68.7.

**This is why `LEVEL_WEIGHTS` changes this round**: the weight on the 7-day window is cut from
0.40 to 0.20 and spread over 10/14/21 d (§4.1). The backtest independently supports de-weighting
it — pure-7-day is the *worst* of six level-window sets on both MAE (0.230 vs 0.215–0.219) and
relative WIS (0.0816 vs 0.0753–0.0774) over 17 rolling origins (sweep PART L).

### 3.4 Deaths: a genuine step up over the last six days

This is the new signal of the round. Trailing mean daily **death** rates at the anchor:

| window | 5 | 6 | 7 | 8 | 9 | 10 | 14 | 21 | 28 | 42 | 56 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| deaths/day | 39.00 | 39.83 | 40.00 | 38.12 | 36.78 | 36.30 | 36.07 | 34.62 | 33.57 | 32.52 | 34.46 |
| deaths/cases | .596 | .580 | .550 | .556 | .537 | .528 | .512 | .512 | .496 | .494 | .492 |

Unlike cases, **the death rate is monotone in window length** — there is no single-window artefact
here, it is a level shift. The six daily death prints since the anchor's last Sunday are
44, 41, 40, 30, 46, 38 (mean 39.83) against a 28-day mean of 33.20 with daily sd ≈ 7.2
(diag H: mean 33.20, var 51.42 over 25 one-day steps). Six consecutive days at 39.83 is
z ≈ (39.83 − 33.20)/(7.17/√6) ≈ **2.27** — about a 1-in-40 event under the null of no change, on a
window that was not chosen after the fact (it is simply "since the last Sunday"). The
interval-censored quasi-Poisson fits say the same from the other side (diag F): **death** growth is
positive and the only significant signal in the file —
28 d **+0.01082/day (t = +2.38)**, 35 d **+0.01007 (t = +2.60)**, 42 d **+0.00607 (t = +2.13)** —
while every **case** fit has |t| < 1.9.

Two population-level readings, both consistent with the evidence and neither identifiable from
the national series:

- **Ascertainment catch-up.** ECDC puts contact follow-up at **87.1%**, up from 79.9% in September.
  Tighter follow-up finds community deaths that previously went unconfirmed. On this reading the
  step is a one-off shift in the *reported* ratio and partly reverts as the backlog clears.
- **A genuine outcome shift**, e.g. a cohort of earlier cases reaching outcome, or deteriorating
  access to care in the sustained-transmission provinces.

The forecast does **not** choose between them. It follows about **half** of the step in the
median (§4.1 gives the arithmetic: 48% measured from the 21-day rate, 57% from the 28-day rate)
and widens the ratio's own uncertainty so that both readings are inside the band (§4.2 item 8).

**Why no sustained ratio drift is extrapolated.** The weighted death growth fit is +0.01124/day
against +0.00095/day for cases, a divergence of **+7.4%/week**. Extrapolating that for four weeks
would take rho from 0.53 to 0.71. The reported ratio has oscillated inside **0.44–0.58** for
twelve weeks (0.573 in mid-August, 0.455 three weeks ago, 0.550 now) and has mean-reverted every
time; a four-week exponential divergence is not supported. `RHO_BETA` is therefore set to **0**
and the direction is carried entirely by a widened per-path slope.

### 3.5 Growth, dispersion

Interval-censored quasi-Poisson log-linear fits of the reported **case** increments at the anchor
(gap-weighted; the 2026-07-22 reclassification interval dropped; partial edge intervals dropped) —
diag F:

| window | 10 d | 14 d | 17 d | 21 d | 24 d | 28 d | 35 d | 42 d | 56 d |
|---|---|---|---|---|---|---|---|---|---|
| r/day | +0.00291 | −0.00899 | −0.00505 | +0.00545 | −0.00155 | +0.00363 | +0.00696 | +0.00336 | −0.00328 |
| weekly | ×1.021 | ×0.939 | ×0.965 | ×1.039 | ×0.989 | ×1.026 | ×1.050 | ×1.024 | ×0.977 |
| t | +0.10 | −0.59 | −0.38 | +0.73 | −0.24 | +0.70 | +1.84 | +1.21 | **−1.82** |

The sign still flips with window alignment, and the nine estimates span **0.0160/day** (−0.0090 to
+0.0070), about the same as last round's 0.018. No fit reaches |t| = 2. Only the 56-day window —
the one that spans both the early-September level and the plateau — is close, and it reads
−2.3%/week.

Dispersion of 1-day increments (diag H): cases mean 70.43 / var 242.6 over 14 days → NB
**k = 28.8**; 21 d k = 35.9; 28 d k = 29.7; 35 d k = 24.9. `K_DAY_CASES` = **30**, the middle.
Deaths k = 87.2 / 53.6 / 60.5 / 30.9 over the same windows; `K_DAY_DEATHS` = **60** (was 90 —
deaths are more over-dispersed, conditional on cases, than they were).

### 3.6 Reporting artefacts checked

- **One bulk reclassification in the whole 164-day record** (diag J): 2026-07-22, +369 cases and
  +236 deaths in one day against a trailing median of 58/day, 64% of the step being deaths. It
  stays in the cumulative anchor (the anchor is the *reported* figure) but its excess is removed
  from the series used for **every** level, growth, ratio and dispersion estimate — in the shipped
  run and at every backtest origin alike (`_adjusted()` in the model). It is carried forward only
  as an explicit forward hazard (§4.2 item 9). The May/June spikes the scan also flags
  (2026-05-28, -05-29, -05-31, -06-04) belong to the early exponential phase and are not dumps.
  **The deaths step of §3.4 is not a dump**: it is spread over six days, each one ordinary in size.
- **Reporting has been uninterrupted for 16 days.** Seven gaps in the record; the most recent is
  2026-10-06 → 2026-10-09. That is **0 of the last 14 days** and 2 of the last 28 (7%). *Sundays*
  have been reported **22 of 23 times** over the record and **12 of 12** over the last 90 days.
  Because all four horizon dates are Sundays, this is modelled as a small explicit probability
  (`MISS_PROB = 0.05`) that a horizon date carries no sitrep, in which case the missed days are
  picked up by the following window. The mechanism preserves cumulative monotonicity and the
  `+1 cumulative = anchor + +1 new` identity exactly.
- **No weekday adjustment.** Over the last 56 days (diag2 O) the weekday multipliers on reported
  increments are 0.899–1.082 for cases and 0.925–1.096 for deaths. Averaged over the +1 window's
  weekday composition (Sun Mon Tue Wed Thu Fri Sat Sun) they come to **×0.999 for cases and ×1.011
  for deaths** — i.e. the 8-day window is composed of weekdays that average out. Plain 8/7 scaling
  is therefore used and no weekday term is modelled.
- **No right-truncation adjustment.** The series is a cumulative sitrep ledger, not a line list by
  onset date, and the anchor day is an ordinary print, not a partial one.
- **The feed is retrospectively revised.** `outdated_INSP_reports.csv` records superseded sitreps,
  and ECDC warns the figures are "under continuous review and harmonisation". Over the whole
  overlap with the previous round the **confirmed** series is unchanged (2026-10-18 still
  9552/4602, 2026-10-11 still 9066/4381), so revisions have hit other columns — but it is a reason
  not to narrow the bands further than the backtest supports.

---

## 4. Method, and every judgment call in it

A Monte Carlo over the four reported increments, **200 000 paths, seed 20261027**
(`numbers_model_2026-10-27.py` + `numbers_forecast_2026-10-27.py`). Every parameter is a named
entry in the `PARAMS` block with the evidence it rests on beside it, and is echoed to
`reasoning/code/numbers_params_2026-10-27.json`.

### 4.1 Central level, growth and death ratio — the arithmetic

**Growth.** `r_fit` is a weighted mean of the quasi-Poisson fits of §3.5 across six windows. The
window *set* is unchanged from last round; the weights spread deliberately across short
(noise-dominated), medium and long (step-down-dominated) windows, because they disagree in sign:

```
r_fit = 0.10(+0.0029112) + 0.15(−0.0089897) + 0.20(+0.0054500)
      + 0.25(+0.0036279) + 0.15(+0.0033637) + 0.15(−0.0032831)
      = +0.00029112 − 0.00134846 + 0.00109000
        + 0.00090698 + 0.00050455 − 0.00049247
      = +0.00095172 /day            (weekly ×1.00668)
```

Shrunk toward the naive persistence baseline (r = 0):

```
r0 = (1 − GROWTH_PERSISTENCE_WEIGHT) × r_fit = 0.50 × (+0.00095172)
   = +0.00047586 /day              (weekly ×1.00334)
```

**`GROWTH_PERSISTENCE_WEIGHT = 0.50`, unchanged for the third round running.** Over the whole
17-origin record the criteria still disagree (sweep PART F): relative WIS is minimised at 0.65
(0.0745 vs 0.0765 at 0.50 — a 2.6% difference), mean-log-bias would pick ≈0.17, median-crossing
≈0.35. **The deciding evidence is again the period split**, because the backtest pools two
regimes — and over the **Sep–Oct plateau origins**, which is the regime we are forecasting from,
0.50 is the bias zero-crossing:

| persistence weight | 0.00 | 0.20 | 0.35 | **0.50** | 0.65 | 0.80 | 1.00 |
|---|---|---|---|---|---|---|---|
| case bias, all origins | −0.015 | +0.011 | +0.030 | **+0.049** | +0.068 | +0.087 | +0.112 |
| case bias, **Sep–Oct plateau** | +0.053 | +0.032 | +0.014 | **−0.003** | −0.020 | −0.037 | −0.060 |
| cases cov50 (nominal 0.50) | 0.41 | 0.43 | 0.45 | **0.53** | 0.60 | 0.59 | 0.59 |
| relative WIS, cases | 0.0991 | 0.0872 | 0.0808 | **0.0765** | 0.0745 | 0.0746 | 0.0777 |

0.65 would buy 2.6% of WIS at the cost of a −0.020 plateau bias and a 0.60 cov50 (over-covering).
Keeping the knob fixed also means **this round's change in the forecast is attributable to the
data, not to a re-tuned knob**. §7.3 shows the whole 0.00→1.00 range moves the +4 cumulative
median by 0.3%.

**Damping.** `DAMP = 0.85`/week: the drawn rate is multiplied by 0.85 each week
(`r_eff(t) = r · 0.85^((t−1)/7)`), applied symmetrically so a drawn *rebound* damps exactly as a
drawn *decline* does. Deceleration is applied to the **rate**, never imposed on the **level** — the
published evaluation excluded the Gompertz curve for the worst interval coverage of every candidate
at every horizon, so no saturating curve is used.

**Level.** `LEVEL_WEIGHTS` changed from `{7:0.40, 10:0.25, 14:0.20, 21:0.15}` to
**`{7:0.20, 10:0.30, 14:0.30, 21:0.20}`** for the reason in §3.3. Each trailing-window mean daily
rate is re-centred from its own midpoint (W/2 days before the anchor) to the anchor at `r0`, then
averaged:

| window | raw rate | ×exp(r0·W/2) → re-centred | weight | contribution |
|---|---|---|---|---|
| 7 d | 72.7143/day | 72.8355 | 0.20 | 14.56710 |
| 10 d | 68.7000/day | 68.8637 | 0.30 | 20.65910 |
| 14 d | 70.4286/day | 70.6636 | 0.30 | 21.19907 |
| 21 d | 67.6190/day | 67.9578 | 0.20 | 13.59155 |

```
L0 = 14.56710 + 20.65910 + 21.19907 + 13.59155 = 70.01681 cases/day   ( = 490.12 per week )
```

That is **+2.0% above the 6-day clean rate (68.67/day)** and +1.9% above the pro-rata current
Sunday week (481). The old weights would have given 70.676 (494.7/week) and a pure-7-day read
72.835 (509.8/week) — §7.3 prices all of these.

**Death ratio.** `RHO_WEIGHTS` changed from `{7:0.20, 14:0.30, 21:0.30, 28:0.20}` to
**`{7:0.35, 10:0.30, 14:0.25, 21:0.10}`** — leaning short, because the backtest says shorter
ratio windows track this quantity better (sweep PART R: death central bias / MAE / relative WIS /
cov50 of **+0.039 / 0.229 / 0.0810 / 0.50** for the shipped set, against +0.042 / 0.232 / 0.0820 /
0.48 for an equal set, +0.054 / 0.238 / 0.0833 / 0.47 for the previous round's longer set, and
+0.071 / 0.256 / 0.0884 / 0.47 for a long set). Pure-7-day scores better still
(+0.039 / 0.222 / 0.0778 / 0.53) but rests on a single week and would read rho = 0.5501; four
windows are kept so that one week cannot move the ratio by five points.

```
rho_raw = 0.35(0.5500982) + 0.30(0.5283843) + 0.25(0.5121704) + 0.10(0.5119718)
        = 0.1925344 + 0.1585153 + 0.1280426 + 0.0511972 = 0.5302894
rho     = 0.5302894 × RHO_ADJ(1.000) = 0.530289
```

`RHO_ADJ = 1.000`: backtest PART E finds the *total* death central bias crosses zero near
`RHO_ADJ` ≈ 1.04, but at the shipped persistence weight the case bias is +0.049 and the death bias
+0.042, so the **ratio-specific** component is **−0.007** — a 0.7% correction in the *opposite*
direction, inside noise. No haircut is applied.

**What rho × L0 means in deaths per day.** 0.530289 × 70.01681 = **37.13 deaths/day**. That sits
between the 9-day observed rate (36.78) and the 8-day (38.12). Measured three ways, it follows:

- **48%** of the step from the 21-day rate to the 6-day rate: (37.13 − 34.62)/(39.83 − 34.62);
- **57%** of the step from the 28-day rate: (37.13 − 33.57)/(39.83 − 33.57);
- **61%** of the way from the rate the **previous round** implied — its rho × L0 was
  0.471766 × 69.70742 = **32.89/day** — to the current 6-day rate: (37.13 − 32.89)/(39.83 − 32.89).

Equivalently the +1 death median is **×0.93 of the current 6-day rate** and **×1.03 of the 14-day
rate**. The validator prints the first of these ratios directly.

### 4.2 The stochastic structure

Per path (all drawn once per path unless stated):

1. **Level** multiplier `lognormal(0, LEVEL_LOGSD = 0.075)`. The four re-centred estimators span
   −3% to +4% about L0, so most of this is the sampling error of a weekly mean plus estimator
   disagreement. `LEVEL_LOGSD` and `WIN_SHOCK_SD` are **not separately identified** over a
   four-week horizon; only their combination is calibrated, and it is (§6.1).
2. **Growth** `r ~ r0 + GROWTH_SD · t₅`, **`GROWTH_SD = 0.0180`**/day, Student-t(5) tails rescaled
   to unit variance. That is ~3× the sd of the nine window estimates of §3.5 — the allowance for
   none of them being right — and gives a 90% interval of about ×0.81 … ×1.23 on the weekly factor.
   Unchanged; the backtest confirms it (§6.1).
3. **Random walk** on log-intensity, `RW_SD = 0.0145`/day — correlated drift that a single growth
   rate cannot represent. It is the structural counterpart of the staggered provincial epidemics
   (Ituri decreasing, North Kivu and Haut-Uélé sustained, North-Ubangi newly affected, 66 of 178
   health zones).
4. **Regime shift**, one `lognormal(0, 0.050)` per path shared by all four windows and both
   metrics — a persistent step in reporting or ascertainment (surveillance capacity, access,
   funding, security).
5. **Window reporting shock**, one `lognormal(0, WIN_SHOCK_SD = 0.125)` per window, **shared by
   cases and deaths** (they come out of the same sitrep), drawn independently across windows.
   Unchanged; the backtest puts +1 cov90 at 0.81 with 0.105 and 0.94 with 0.125 against 0.90
   nominal on 16 points (§6.1).
6. **Missed horizon report**, `MISS_PROB = 0.05` per horizon date, 25% of misses lasting two days
   rather than one (§3.6). Missed days are picked up by the following window, so the mechanism
   re-allocates counts between windows rather than destroying them.
7. **Counting noise**: window total ~ NegBin(mean, k = `K_DAY_CASES`(30) × n_days) for cases — the
   measured daily dispersion aggregated over the window.
8. **Deaths**: `mean_d = rho_path × (case intensity lagged DEATH_LAG_DAYS = 1 day) × window shock ×
   dev^0.85`, where `dev` is the realised case count divided by its own mean, and the draw is
   NegBin given cases (`K_DAY_DEATHS` = 60, down from 90). `DEATH_CASE_NOISE_SHARE = 0.85` is what
   makes deaths **track the realised noisy case count** rather than carry independent noise.
   **The two ratio-uncertainty knobs were raised this round**, to carry the §3.4 ambiguity:
   `RHO_BETA` **−0.002 → 0.000** (no drift imposed in either direction);
   `RHO_SLOPE_SD` **0.010 → 0.020** per week, fat-tailed and spanning both signs;
   `RHO_EPS_SD` **0.025 → 0.045** per window, set to the *measured* detrended log-sd of the weekly
   reported ratio (0.048 / 0.058 / 0.055 / 0.048 over 6 / 4 / 5 / 8 Sunday weeks, diag2 M).
   Clipped to [0.25, 0.75]. At +4 the per-path ratio spans roughly **0.45 … 0.61** at 90%, which
   brackets **both** full reversion to the 28-day 0.4955 and persistence of the 7-day 0.5501.
   The backtest cannot identify `RHO_EPS_SD` — death cov50/cov90 are 0.48/0.93 for every value
   from 0.025 to 0.065 (PART G), because the shared window shock dominates — so the measured value
   is preferred over an arbitrarily small one.
9. **Bulk reclassification hazard** `DUMP_HAZARD = 0.0040`/day (one event in 164 days, discounted
   because 94 dump-free days have followed and the suspected-case pipeline has shrunk to nothing in
   the series), median size 250 extra cases, log-sd 0.55, with 60% of them deaths — the 2026-07-22
   step's own within-step ratio was 236/369 = 0.640.

### 4.3 Dependence between horizons

The four intervals are **not independent**. Each path draws one level multiplier, one regime shift,
one growth rate, one ratio slope and one continuous random walk, and the growth rate persists
(damped) across all four weeks, so a path that runs high at +1 tends to run high at +2…+4.
Measured on the shipped simulation, the Spearman rank correlation of `new` cases between horizons
is

```
        +1      +2      +3      +4
 +1   1.000   0.371   0.405   0.401
 +2   0.371   1.000   0.593   0.623
 +3   0.405   0.593   1.000   0.705
 +4   0.401   0.623   0.705   1.000
```

+1 is the least correlated with the rest because the independent window shock (0.125) dominates
over eight days while the persistent growth rate has barely had time to act; by +3/+4 the
compounding growth term dominates and the correlation rises to 0.71. Within a window, cases and
deaths are correlated **0.89 → 0.94** across +1 → +4, because they share the window shock and
deaths track the realised case count; the correlation is slightly *lower* than last round at +1
(0.89 vs 0.91) because the ratio now carries more of its own noise. The window shock is **the one
deliberately independent component**: reporting wobble mostly re-allocates counts between weeks
rather than creating them, so it should partly average out of the cumulative.

Cumulative is accumulated **on each path** (`cum = anchor + cumsum(new)`) and only then quantiled.
Quantiles are therefore never added across horizons — and the gap is visible: anchor plus the sum
of the four published `new` medians is 12 017 for cases, while the published +4 cumulative median
is **12 048**, a +31 difference (deaths: 5 929 vs **5 949**, +20). Only at +1 does
`cumulative = anchor + new` hold quantile-by-quantile; the generator re-asserts that identity
exactly after rounding, and the validator confirms it at all 19 quantiles for both metrics.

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
epidemic running at ~485 reported confirmed cases per week across 66 health zones in 8 provinces.
**No pharmaceutical step-change is modelled, and none is assumed to be missing.** Even a step
change in transmission inside the window would reach the *reported confirmed count* mostly after
the window, because reporting lags transmission.

*Non-pharmaceutical.* Case finding, isolation, contact tracing and safe burial are already running,
and their net effect is **already visible in the fitted medium-run decline** — the ×0.97/week of
§3.2 and §3.5 over 42–56 days *is* the observed net response effect, and the flat four weeks since
are what it currently amounts to. Adding a further effect on top would double-count the same
signal.

*One intervention effect the evidence does support, and how it is handled.* **Contact follow-up has
risen from 79.9% to 87.1%** (ECDC). Better follow-up is an intervention that raises the *reported*
fraction of events, not one that lowers it — and §3.4 shows exactly such a step in reported deaths
with no matching step in cases. This is carried in the **death ratio level** (rho raised from
0.4718 to 0.5303) and in the widened ratio uncertainty, **not** as a transmission effect. The
possibility of a *further* step in either direction — a loss through insecurity, displacement and
funding constraints, or a further gain as follow-up tightens — is carried in `REGIME_SHIFT_SD` and
`RHO_SLOPE_SD`, not asserted as a median. **No turning point is imposed in either direction;** the
series shows a step down in mid-September, four flat weeks for cases, and a six-day step up in
reported deaths — not a break in either metric.

---

## 6. Calibration, and the prior rounds scored

### 6.1 Rolling-origin backtest (`numbers_backtest_2026-10-27.py`, `numbers_sweep_2026-10-27.py`)

The **identical** estimator and simulator are replayed at 17 historical pseudo forecast dates
(every Tuesday 2026-06-30 → 2026-10-20), each time seeing only the series truncated at that date,
re-deriving the anchor and horizons by the shipped rules, and scoring whatever the series has since
reported — 58 case points and 58 death points.

**Shipped parameter set (sweep PART H, 40 000 paths/origin):**

| | n | bias (mean log obs/median) | MAE (log) | cov50 | cov90 |
|---|---|---|---|---|---|
| cases, all | 58 | +0.049 | 0.217 | **0.53** | **0.93** |
| deaths, all | 58 | +0.042 | 0.232 | **0.48** | **0.93** |
| cases +1 / +2 / +3 / +4 | 16/15/14/13 | +0.06 / +0.05 / +0.06 / +0.02 | — | 0.50/0.60/0.50/0.54 | 0.94/0.93/0.93/0.92 |
| deaths +1 / +2 / +3 / +4 | 16/15/14/13 | +0.04 / +0.06 / +0.05 / +0.01 | — | 0.62/0.47/0.36/0.46 | 0.94/0.93/0.93/0.92 |
| cases, **Sep–Oct plateau origins only** | 22 | **−0.003** | — | — | — |
| deaths, **Sep–Oct plateau origins only** | 22 | **−0.043** | — | — | — |

PIT deciles: cases `[2,6,10,5,2,9,8,3,7,6]`, deaths `[3,8,7,5,5,9,1,8,6,6]` — acceptably flat for
58 heavily overlapping points. The whole-record positive bias is the July–August growth-phase
artefact decomposed in §4.1.

**Death 50% coverage improved from 0.43 to 0.48** against nominal 0.50 — the one calibration
weakness flagged in the last two rounds. Backtest PART G shows this is *not* from `RHO_EPS_SD`
(death cov50/cov90 are 0.48/0.93 for every value from 0.025 to 0.065) but from the shorter ratio
windows. Scored at a common seed in `numbers_windowcheck_2026-10-27.py` block C, death cov50 by
ratio-window set is **0.43** (pure 21-day), **0.47** (previous round's long set and the 14/21/28/42
set), **0.48 (equal, and shipped)**, **0.55** (pure 7-day) — and the shipped set also has the
lowest death MAE and relative WIS of the four-window candidates (sweep PART R, which scores it at
cov50 0.50 on its own seed).

**How the widths were reached (PART C, 4×4 sweep over 58 points):**

| `GROWTH_SD` × `WIN_SHOCK_SD` | cases cov50 | cases cov90 | +1 cov90 | +4 cov90 | deaths cov50 |
|---|---|---|---|---|---|
| 0.014 × 0.105 | 0.50 | 0.88 | **0.81** | 0.92 | 0.43 |
| 0.018 × 0.105 | 0.52 | 0.90 | **0.81** | 0.92 | 0.48 |
| **0.018 × 0.125 — shipped** | **0.53** | **0.93** | **0.94** | **0.92** | **0.48** |
| 0.018 × 0.140 | 0.53 | 0.93 | 0.94 | 0.92 | 0.50 |
| 0.022 × 0.125 | 0.57 | 0.93 | 0.94 | 0.92 | 0.53 |
| 0.028 × 0.140 | 0.60 | 0.95 | 0.94 | 0.92 | 0.60 |

The +1 cov90 column moves in steps of 1/16 = 0.06, so 0.81 is 13/16 and 0.94 is 15/16 against a
nominal 14.4/16; 0.125 is the value that lands closest. Widening to 0.140 or raising `GROWTH_SD`
to 0.022 would over-cover at 50%. **The widths are unchanged from last round**, which is the
intended outcome: the width parameters were re-derived, not re-fitted to a new target.

**An independent empirical check on the +1 band** (`numbers_validate_2026-10-27.py`): because +1
covers **8** days this round, the check uses realised **8-day-over-8-day** moves of the series
rather than week-over-week. The published +1 `new` case band is ×0.72 … ×1.41 of its median at 90%
and ×0.88 … ×1.14 at 50%. Applied to the nine realised 8-day moves since 2026-08-21
(×1.085, ×0.798, ×1.106, ×1.022, ×0.721, ×1.011, ×1.150, ×1.020, ×0.975): **9 of 9 fall inside the
90% band (nominal 8.1) and 6 of 9 inside the 50% band (nominal 4.5)**. For deaths
(×1.077, ×0.778, ×1.033, ×1.013, ×0.734, ×1.021, ×1.089, ×0.990, **×1.184**): also 9/9 and 6/9 —
and note that the most recent move, ×1.184, is the deaths step of §3.4, which the band comfortably
contains. Slightly wide, well within noise on nine overlapping points.

### 6.2 The prior rounds of this task (`numbers_priorcheck_2026-10-27.py`)

**No new window has closed since the 2026-10-20 round.** Only six days of series (2026-10-19 …
-10-24) have arrived, and every prior round's next open window ends on Sunday 2026-10-25. The
closed-window tally is therefore unchanged at **84 windows across twelve rounds**:

| | n | mean log(obs/median) | median ratio | MAE (log) | frac. in 50% band | frac. in 90% band |
|---|---|---|---|---|---|---|
| cases | 42 | −0.005 | 1.00 | 0.221 | 0.50 | 0.95 |
| deaths | 42 | +0.002 | 0.98 | 0.208 | 0.55 | 0.95 |
| cases, last five rounds | 14 | +0.003 | — | — | mean percentile 49.5 | — |
| deaths, last five rounds | 14 | −0.003 | — | — | mean percentile 47.8 | — |

So the task's published medians are **unbiased on average and close to nominally calibrated**, and
the last five rounds are the best-calibrated stretch of the record.

**The live comparison this round is the partial scoring of the open windows** (diag2 N). All four
most recent rounds have a window ending 2026-10-25, of which **6 of 7 days are reported**
(2026-10-19 … -10-24: **412 cases, 239 deaths**; pro-rata to 7 days: **481 cases, 279 deaths**):

| round | horizon | window ends | pro-rata observed | that round's median | ratio |
|---|---|---|---|---|---|
| **2026-10-20** | **+1** | 2026-10-25 | **481 / 279** | **489 / 230** | **0.98 cases / 1.21 deaths** |
| 2026-10-13 | +2 | 2026-10-25 | 481 / 279 | 457 / 219 | 1.05 / 1.27 |
| 2026-10-06 | +3 | 2026-10-25 | 481 / 279 | 419 / 199 | 1.15 / 1.40 |
| 2026-09-29 | +4 | 2026-10-25 | 481 / 279 | 249 / 123 | 1.93 / 2.27 |

**What the comparison says, and what changed as a result.**

1. **Cases: the level problem is fixed.** The 2026-10-20 round's +1 case median of 489 is within
   2% of the 481 the series is tracking. Its L0 of 69.707/day is within 1.5% of the 68.67/day
   realised. Three rounds ago the same quantity was 9% low. **No change made**: `LEVEL_WEIGHTS`
   moved only for the 7-day-window artefact of §3.3, which is a measurement issue specific to a
   Saturday anchor, not a bias correction; and `GROWTH_PERSISTENCE_WEIGHT` was deliberately left at
   0.50.
2. **Deaths: a systematic 20–40% under-prediction has opened up in all four open windows.** This
   is not a horizon effect (it is worst at the longest-standing round, as a persistent shift
   should be) and it is not shared by cases (whose ratios are 0.98–1.15 over the same windows).
   It is a **ratio** miss: every one of those rounds used rho ≈ 0.47–0.48, and the realised ratio
   over the window is 239/412 = **0.580**. **Changes made as a direct result:**
   - `RHO_WEIGHTS` leaned short, `{7:.20,14:.30,21:.30,28:.20}` → `{7:.35,10:.30,14:.25,21:.10}`,
     which raises rho from 0.5164 to **0.5303** on today's data and is independently the better
     set on all four backtest criteria (§4.1).
   - `RHO_BETA` set from −0.002 to **0.000**: carrying a downward drift on a ratio that has just
     stepped up would compound the same error.
   - `RHO_SLOPE_SD` doubled to **0.020** and `RHO_EPS_SD` raised to the measured **0.045**, so that
     the band spans both persistence and reversion rather than asserting either.
   - `K_DAY_DEATHS` lowered 90 → **60** on the measured dispersion.
   Net effect: the central death intensity rises from the **32.89/day** the previous round's
   rho × L0 implied to **37.13/day**, and the +4 death 90% band widens in log-sd from 0.394 to
   **0.408**.
3. **`K_DAY_CASES` 28 → 30**, on the re-measured daily case dispersion (§3.5). Immaterial.
4. **The +1 bridging interval is 8 days**, so the +1 `new` row is ~8/7 of a weekly figure. Last
   round it was exactly 7. Readers comparing round to round must divide by the window length.

---

## 7. Tracing every CSV value

### 7.1 The deterministic central path (`numbers_params_2026-10-27.json`)

`mu(t) = L0 · exp(r0 · Σ_{k≤t} 0.85^((k−1)/7))` with **L0 = 70.01681** and **r0 = +0.00047586**;
deaths are `rho · mu` lagged one day, with **rho = 0.530289**:

| horizon | days | Σ mu = central `new` cases | central `new` deaths | shipped median cases | shipped median deaths |
|---|---|---|---|---|---|
| +1 | **8** | **561.27** | **297.49** | **561** | **297** |
| +2 | 7 | **492.59** | **261.12** | **496** | **263** |
| +3 | 7 | **493.75** | **261.75** | **497** | **264** |
| +4 | 7 | **494.74** | **262.28** | **499** | **264** |

The simulated medians reproduce the deterministic path to within 0.9% for cases and 0.8% for
deaths; the differences are the median-vs-mean shift of a right-skewed compounded distribution, the
~1% downward pull of the missed-report mechanism and the upward pull of the dump hazard, acting in
opposite directions.

Cumulative medians follow by path-wise accumulation, **not** by adding medians:
9964 + 561 = **10 525** at +1 (this identity holds at *every* quantile, by construction), then
**11 030**, **11 538**, **12 048**. Deaths: 4841 + 297 = **5 138**, then **5 407**, **5 677**,
**5 949**. The implied median deaths/cases per window is 0.529 / 0.530 / 0.531 / 0.529 — flat, as
`RHO_BETA = 0` dictates — and the implied cumulative reported ratio on 2026-11-22 is **0.4938**,
against 0.4858 at the anchor.

**In words: the central forecast is that reported confirmed cases stay on their plateau of about
490–500 per week while reported confirmed deaths run at about 262–265 per week — roughly 15% above
the 221–233/week of the three complete weeks before the anchor, and about 6% below the 279/week the
current partial week is tracking.** The case drift is +0.33%/week before damping, which over four
weeks amounts to +1.0% on the weekly case total. That is not a claim of resurgence.

### 7.2 Where the named scenarios fall in the shipped distribution

Each scenario carries the trailing **10-day** rate at the anchor (**68.70 cases/day** — the 7-day
rate is not used here, for the reason in §3.3) forward day-by-day at a stated weekly factor, over
the true window lengths (8, 7, 7, 7 days):

| scenario | +1 (8 d) | +2 | +3 | +4 | percentiles of `new` cases | +4 cumulative | pctile |
|---|---|---|---|---|---|---|---|
| 21-day QP fit continues (×1.039/wk) | 563 | 513 | 533 | 554 | 51 / 55 / 59 / 61 | 12 128 | 57 |
| 28-day QP fit continues (×1.026/wk) | 559 | 502 | 515 | 528 | 49 / 52 / 55 / 56 | 12 069 | 52 |
| 42-day QP fit continues (×1.024/wk) | 558 | 501 | 513 | 525 | 49 / 51 / 54 / 55 | 12 060 | 51 |
| 10-day QP fit continues (×1.021/wk) | 557 | 498 | 508 | 519 | 49 / 51 / 53 / 54 | 12 046 | 50 |
| **shipped central path** | **561** | **493** | **494** | **495** | **50 / 49 / 49 / 49** | **12 006** | **47** |
| flat persistence (×1.000/wk) | 550 | 481 | 481 | 481 | 46 / 45 / 46 / 46 | 11 956 | 42 |
| 8-week weekly regression (×0.978/wk) | 542 | 463 | 453 | 442 | 43 / 39 / 38 / 37 | 11 864 | 34 |
| 56-day QP fit continues (×0.977/wk) | 542 | 462 | 452 | 442 | 43 / 39 / 38 / 37 | 11 861 | 34 |
| 14-day QP fit continues (×0.939/wk) | 528 | 432 | 405 | 381 | 38 / 30 / 26 / 23 | 11 710 | 22 |

**This is the single most useful table for judging the forecast.** The shipped median sits between
flat persistence (42nd percentile on +4 cumulative) and the 10/28/42-day fits (50th–52nd). A reader
who believes the medium-run −2 to −3%/week decline will resume should read the **34th percentile**
column (+4 weekly new cases ≈ 442, +4 cumulative cases ≈ 11 860); a reader who believes the
14-day fit's −6%/week should read the **22nd** (+4 weekly new cases ≈ 381, cumulative ≈ 11 710); a
reader who believes the 21-day fit's +3.9%/week should read the **57th** (≈ 554, ≈ 12 130). All are
well inside the band by design.

Other probabilities from the shipped distribution:
P(+4 week is lower than the +2 week) = **0.49**; P(+4 weekly new cases < 420) = **0.32**;
P(> 620) = **0.28**; P(cumulative cases on 2026-11-22 > 11 500) = **0.90**, P(> 12 500) = **0.20**;
P(cumulative deaths on 2026-11-22 > 5 900) = **0.58**.

### 7.3 How little the window sets matter (`numbers_windowcheck_2026-10-27.py`)

All rows run the shipped estimator and simulator at 60 000 paths (vs the shipped 200 000, so read
differences below ~0.3% as Monte Carlo noise), and score the alternative on the same 17 rolling
origins.

**Growth-window sets** — +4 cumulative cases:

| set | fitted ×/wk | r0 ×/wk | +1 | +4 | +4 cum | BT bias | BT MAE |
|---|---|---|---|---|---|---|---|
| **shipped {10:.10,14:.15,21:.20,28:.25,42:.15,56:.15}** | 1.0067 | 1.0033 | **560** | **497** | **12 045** | +0.050 | 0.217 |
| long-weighted {21:.10,28:.15,35:.20,42:.25,56:.30} | 1.0165 | 1.0082 | 564 | 507 | 12 070 | +0.043 | 0.219 |
| short-weighted {10:.30,14:.30,21:.25,28:.15} | 1.0006 | 1.0003 | 558 | 492 | 12 027 | +0.056 | 0.231 |
| equal {10,14,21,28,42,56} | 1.0036 | 1.0018 | 559 | 495 | 12 035 | +0.049 | 0.217 |
| two rounds ago {14:.20,21:.25,28:.25,56:.30} | 0.9964 | 0.9982 | 556 | 489 | 12 017 | +0.048 | 0.214 |

Five very different growth-window sets give +4 cumulative medians of **12 017 … 12 070, a spread of
0.4%**.

**Level-window sets** — the live question of the round:

| set | L0/day | /week | +1 | +4 | +4 cum | BT bias | BT MAE | BT cov50 |
|---|---|---|---|---|---|---|---|---|
| **shipped {7:.20,10:.30,14:.30,21:.20}** | **70.017** | **490.1** | **560** | **497** | **12 045** | +0.050 | 0.217 | **0.53** |
| previous round's {7:.40,10:.25,14:.20,21:.15} | 70.676 | 494.7 | 565 | 503 | 12 064 | +0.049 | 0.219 | 0.53 |
| equal {7,10,14,21} | 70.080 | 490.6 | 560 | 499 | 12 044 | +0.050 | 0.217 | 0.53 |
| no-7 {10:.35,14:.35,21:.30} | 69.222 | 484.6 | 554 | 492 | 12 022 | +0.052 | 0.216 | 0.55 |
| pure 7-day {7:1.0} | 72.835 | 509.8 | 583 | 518 | 12 126 | +0.047 | **0.230** | 0.47 |
| long-leaning {7:.2,14:.3,21:.3,28:.2} | 69.794 | 488.6 | 558 | 496 | 12 037 | +0.053 | 0.215 | 0.59 |

Six level-window sets give +4 cumulative medians of **12 022 … 12 126, a spread of 0.9%**, and the
whole spread is driven by the pure-7-day row — the artefact of §3.3, and the worst set in the
backtest. Dropping the 7-day window entirely ("no-7") would move the +4 cumulative median by
−0.2% and the +1 median by −1%; keeping the previous round's weights would move them by +0.2% and
+0.9%. **The choice is worth about 1% of the +1 median and is documented rather than hidden.**

**Ratio-window sets** — the other live question, +4 cumulative *deaths*:

| set | rho | +1 d | +4 d | +4 cum d | BT death bias | BT MAE | BT cov50 |
|---|---|---|---|---|---|---|---|
| **shipped {7:.35,10:.30,14:.25,21:.10}** | **0.5303** | **297** | **264** | **5 947** | **+0.039** | **0.229** | **0.48** |
| previous round's {7:.20,14:.30,21:.30,28:.20} | 0.5164 | 289 | 258 | 5 918 | +0.054 | 0.238 | 0.47 |
| equal {7,10,14,21} | 0.5257 | 294 | 262 | 5 936 | +0.042 | 0.232 | 0.48 |
| pure 7-day {7:1.0} | 0.5501 | 308 | 273 | 5 986 | +0.039 | 0.222 | 0.55 |
| pure 21-day {21:1.0} | 0.5120 | 286 | 255 | 5 909 | +0.060 | 0.248 | 0.43 |
| long {14:.25,21:.25,28:.25,42:.25} | 0.5035 | 282 | 251 | 5 891 | +0.071 | 0.256 | 0.47 |

The whole range of ratio-window sets spans **5 891 … 5 986 on +4 cumulative deaths, 1.6%** — the
ratio question matters about twice as much as the level question, and still only at the
1–2% level on cumulative, because 4 841 deaths are already banked. On the `new` rows it matters
more: +1 death medians span 282 … 308, a 9% range.

**Shrinkage:** `GROWTH_PERSISTENCE_WEIGHT` across its whole 0.00 … 1.00 range moves +1 from 563 to
557 and +4 cumulative from 12 061 to 12 026 — **0.3%**.

**Ratio-uncertainty knobs:**

| `RHO_SLOPE_SD` × `RHO_EPS_SD` | +4 deaths 90% band | implied log-sd | BT death cov50 | BT death cov90 |
|---|---|---|---|---|
| 0.010 × 0.025 (last round's values) | 136 – 509 | 0.401 | 0.43 | 0.93 |
| **0.020 × 0.045 — shipped** | **134 – 517** | **0.410** | **0.48** | **0.93** |
| 0.030 × 0.065 | 131 – 527 | 0.423 | 0.52 | 0.93 |

The knobs buy 2–5 points of death cov50 for 2% of band width. 0.48 against nominal 0.50 is within
one observation out of 58.

**The level dominates a four-week horizon; the growth disagreement of §3.5 is real but small in
its effect on this forecast; the death-ratio choice is the second-largest lever and is the one
this round actually moved.**

### 7.4 Why the bands widen the way they do

| | +1 (8 d) | +2 | +3 | +4 |
|---|---|---|---|---|
| cases `new` 90% band | 404–789 | 318–781 | 286–872 | 260–961 |
| implied log-sd | 0.203 | 0.273 | 0.339 | 0.397 |
| as a ratio to the median | ×0.72 … ×1.41 | ×0.64 … ×1.57 | ×0.58 … ×1.75 | ×0.52 … ×1.93 |
| deaths `new` 90% band | 210–425 | 166–418 | 149–467 | 135–516 |
| implied log-sd | 0.214 | 0.281 | 0.347 | 0.408 |
| cases `cumulative` 90% band | 10 368–10 753 | 10 739–11 456 | 11 072–12 239 | 11 370–13 122 |
| implied log-sd | 0.011 | 0.020 | 0.030 | 0.044 |
| deaths `cumulative` 90% band | 5 051–5 266 | 5 251–5 635 | 5 429–6 049 | 5 590–6 514 |
| implied log-sd | 0.013 | 0.021 | 0.033 | 0.046 |

At +1 the width is dominated by the window reporting shock (0.125), the anchor-level uncertainty
(0.075) and counting noise; the growth rate has had only eight days to diverge, and the extra day
of the bridging interval slightly *reduces* the relative counting noise (hence 0.203, marginally
below last round's 7-day 0.206) while adding nothing to the structural terms. From +2 the
persistent growth-rate uncertainty compounds, and by +4 it dominates: the `new` band spans
×0.52 … ×1.93 of the median. That is honest for a four-week-ahead reported count on a curve whose
14-day and 21-day fits disagree by 10 percentage points per week — and **+4 is a 29-day horizon,
beyond the 21-day maximum the published rolling-origin evaluation of this outbreak recommends**,
which is itself a reason the +4 band is this wide.

Deaths are **2–5% wider than cases in log terms at every horizon** (+1 5.4%, +2 2.9%, +3 2.4%,
+4 2.8%; last round they were 1–4% wider), because `RHO_SLOPE_SD` and `RHO_EPS_SD` were raised: the deaths band now carries the
genuine ambiguity of §3.4 about whether the six-day step persists.

Cumulative bands are proportionally far tighter (+4: 11 370–13 122 around 12 048, ×0.94 … ×1.09)
because the 9 964 already banked at the anchor is certain; the uncertainty applies only to the
~2 080-case increment.

---

## 8. Key assumptions, and where the data are thin

1. **Reported cases stay on the ≈485 per week plateau they have held for four Sunday weeks, with a
   token upward drift.** The data disagree about direction: the 14-day fit says −6%/week, the
   21-day says +3.9%, the 28/42-day say +2.4 to +2.6%, the 56-day says −2.3%, and the last four
   Sunday weeks taken together (487, 463, 486, 481 pro-rata) say zero. The central path takes a
   blend across six windows (+0.67%/week) shrunk 50% toward persistence (+0.33%/week before
   damping). §7.2 gives the percentile of every alternative so a reader can substitute their own
   view.
2. **Reported deaths run at ≈37.1/day, about half of the way from the 21-day rate (34.6) to the
   six-day rate (39.8) — 48% of that step, 57% measured from the 28-day rate, and 61% of the way
   from the 32.9/day the previous round implied.** This is the largest judgment call of the round. It is a *reported*
   ratio statement, not a case-fatality statement: no inference about true outcomes is made. The
   two candidate explanations of §3.4 (ascertainment catch-up vs a genuine outcome shift) are not
   distinguishable from the national series, and the forecast does not try.
3. **No sustained divergence between the death and case growth rates is extrapolated.** The fitted
   divergence is +7.4%/week, which over four weeks would take rho to 0.71; the reported ratio has
   oscillated inside 0.44–0.58 for twelve weeks and mean-reverted each time. `RHO_BETA = 0`.
4. **No turning point is imposed, in either direction.** The growth random walk and the Student-t
   growth draw let paths re-accelerate or break downward; nothing forces either. 49% of simulated
   paths have a lower +4 week than +2 week.
5. **No saturating curve.** Explicitly rejected on published evidence for this outbreak.
6. **No pharmaceutical step-change within the window.** One non-pharmaceutical effect *is*
   supported and *is* modelled — rising contact follow-up (79.9% → 87.1%) enters as a higher
   *reported* death ratio, not as a transmission change (§5).
7. **Reporting continues at roughly the current cadence.** The model carries a 5% chance that a
   horizon Sunday itself is unreported, and ordinary wobble through the window shock. A *sustained*
   reporting breakdown — plausible given the insecurity, access and funding constraints repeatedly
   flagged in this outbreak — is outside the modelled range and would push outturns below the band.

**Where the data are too thin for a defensible forecast, stated plainly:**

- **The six-day death step is six days long.** Everything in §3.4 rests on 239 deaths over six
  consecutive days. The z-score is 2.27 and the quasi-Poisson death fits over 28–42 days are
  significant at |t| = 2.1–2.6, so it is more than noise — but whether it is a level shift, a
  backlog that reverts, or the start of a trend **cannot be decided from 154 daily totals**. The
  forecast splits the difference and widens the band; it does not claim to know. This is the single
  number in the file a reader should treat most sceptically.
- **+4 is a 29-day horizon.** The published rolling-origin evaluation of this outbreak recommends
  21 days as the operational maximum and **did not evaluate 28 days at all**, for want of mature
  history. The +4 row rests on a structural argument (compounding growth uncertainty) plus a
  backtest with only **13 +4 observations**, not on a well-sampled +4 error distribution. Treat the
  +4 median as a centre of mass, not a point prediction.
- **No new window has closed since the last round**, so the only out-of-sample evidence added this
  week is six days of a partial window (§6.2). The parameter changes rest on that partial evidence
  plus the backtest, not on a newly scored horizon.
- **The sign conflict between growth windows cannot be resolved from 154 daily totals**, and
  whether the four flat weeks are a plateau or the pause before the next step down is not
  identifiable from the national series alone.
- **No sub-national detail is in the reference series.** The provincial staggering that keeps the
  national curve flat (Ituri decreasing, North Kivu and Haut-Uélé sustained, North-Ubangi newly
  affected, 66 of 178 health zones) is known only from UKHSA and ECDC narrative and is represented
  only crudely, through the random walk and the persistence shrinkage. A province-level model is
  not possible from this file.
- **The feed is revised retrospectively.** The confirmed series has been stable over every overlap
  so far and ECDC and UKHSA republish it essentially unchanged, but ECDC itself warns the figures
  are under continuous harmonisation — and this round ECDC's own page carries two different death
  totals (4 841 and 4 851). A late revision to the confirmed counts would move the anchor itself
  and is not modelled.
- **Backtest coverage is estimated from 58 heavily overlapping points** spanning two different
  epidemic regimes. Full-record cov50/cov90 of 0.53/0.93 (cases) and 0.48/0.93 (deaths) are close
  to nominal, but with roughly 15 effective independent observations the standard error is several
  percentage points.
- **The ECDC/UKHSA health-zone, province and contact-follow-up figures are web figures, not in-repo
  ones**, and enter only as qualitative context for the random-walk, regime and ratio terms. They
  supply no count the forecast depends on.

---

## 9. Self-check (`numbers_validate_2026-10-27.py` — **494 checks, 0 failures**)

- Header matches the required 27-field string **exactly**; **16 data rows**; `country` = `DRC` on
  every row; `forecast_date` = 2026-10-27 on every row; exactly one row per metric × type × horizon
  (the full 2 × 2 × 4 set, no duplicates).
- Anchor and horizons re-derived independently from the series, not read from the CSV:
  **2026-10-24 / 9964 / 4841**; 2026-11-01, -11-08, -11-15, -11-22; `days_from_anchor` 8, 15, 22,
  29. The anchor is confirmed to be a Saturday and all four horizon dates Sundays, strictly after
  `forecast_date`.
- `new` at +1 covers the **8-day** bridging interval 2026-10-25 … 2026-11-01; +2…+4 each cover
  exactly 7 days.
- All 304 quantile values are non-negative integers; every row ascends
  `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90`.
- Cumulative ≥ anchor at every quantile and non-decreasing across horizons at every quantile.
- `+1 cumulative = anchor + +1 new` at **all 19 quantiles**, both metrics.
- Every current-outbreak figure traces to `data/processed/DRC_numerical_data_daily.csv`; every web
  input in §1.2 carries a URL and a date, and the two web/series disagreements found are stated
  there explicitly.
