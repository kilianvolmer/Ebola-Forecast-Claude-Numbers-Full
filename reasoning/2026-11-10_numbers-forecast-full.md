# DRC — reported confirmed case & death numbers forecast
## Round 2026-11-10 (2026 Bundibugyo virus disease outbreak)

**Scope.** This file forecasts **reported confirmed counts only** — what the DRC national INSP
sitrep series prints on each horizon date. It is not a forecast of infections, of
under-ascertainment, of curve-shape change, or of spillover. Nothing operational, biological,
clinical or laboratory-related is used or recorded anywhere in this round.

| | |
|---|---|
| `forecast_date` | **2026-11-10** |
| Information cutoff | **2026-11-10 00:00 UTC** |
| `anchor_date` | **2026-11-07** (a Saturday) |
| anchor, confirmed cases | **10 920** |
| anchor, confirmed deaths | **5 323** |
| horizons `+1..+4` | 2026-11-15, 2026-11-22, 2026-11-29, 2026-12-06 |
| `days_from_anchor` | 8, 15, 22, 29 |
| window lengths | **8 d** (bridging), then 7 d, 7 d, 7 d |
| CSV | `forecasts/numbers/2026-11-10_full.csv` (16 rows) |

**Headline.** The reported case curve **eased for the first time in a month**: the week ending
2026-11-07 printed **453 confirmed cases and 220 confirmed deaths** against 503/262 and 509/280
in the two weeks before. Most of that easing is one day — the anchor day 2026-11-07 carries
+42 cases against a trailing mean of 65, and it is the single most influential observation in
**all six** growth-fit windows (§4.2). The central path therefore carries a *modest* decline,
not an extrapolation of the raw short-window slope: **≈ 455 → 445 → 438 → 433 cases per week**
and **≈ 228 → 223 → 219 → 216 deaths per week**. No turning point is imposed; nothing in the
published surveillance picture — 67 affected health zones (up from 66), a newly affected zone on
the Central African Republic border, contact-tracing coverage down to 84.0% — supports calling
one yet.

---

## 1. Sources

### 1.1 In-repo — the only source of current-outbreak figures

| File | Use |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | **The reference series.** 169 DRC rows, 2026-05-14 → 2026-11-07 (167 carry both cumulative metrics; 2026-10-07, -10-08 and -11-02 are blank for both). Columns used: `national_cumulative_confirmed_cases`, `national_cumulative_confirmed_deaths`; `national_cumulative_recovered_cases` is used only for the outcome-balance diagnostic in §4.4. |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance: the series is assembled from the INRB-UMIE/BDBV2026-Data GitHub repository (`insp_sitrep/processed/…__daily.csv`). |
| `forecasts/numbers/*_full.csv` (15 prior rounds, newest 2026-11-03) | Scored in §3. |
| `reasoning/2026-11-03_numbers-forecast-full.md` | The prior round, used as a prior and not as a template. Its model architecture is carried forward; every parameter was re-estimated from the current data and six were changed (§4.5). |

**Anchor derivation.** The latest date on or before the cutoff on which the series reports either
cumulative metric is **2026-11-07** (cases 10 920, deaths 5 323) — both metrics are reported on
that row. **2026-11-02 is blank for both metrics**, so the 2026-11-03 row (+136 cases, +72 deaths)
is a **two-day** increment of 68.0 cases/day and 36.0 deaths/day — in line with its neighbours and
*not* a backlog dump. Every rate in this round divides by the true span, so the gap is handled
rather than ignored.

### 1.2 Web — corroboration, programme and methodological context; never a count this forecast depends on

| Source | Published / retrieved | What it contributed |
|---|---|---|
| [ECDC — Updates for Ebola disease outbreak caused by Bundibugyo virus, Multi-country, 2026 (event 2026-EIP-00026)](https://www.ecdc.europa.eu/en/public-health-events/2026-EIP-00026) | updates through 2026-11-09; retrieved 2026-11-10 | **Exact, independent confirmation of the in-repo series, including the anchor.** Read against each update's parenthetical data-cutoff date, ECDC reproduces the series row for row: cut-off **7 Nov → 10 920 / 5 323** (the anchor), 4 Nov → 10 741 / 5 230, 3 Nov → 10 668 / 5 198, 1 Nov → 10 532 / 5 126, 28 Oct → 10 274 / 4 992, 27 Oct → 10 193 / 4 960, 26 Oct → 10 141 / 4 928. **All seven match the in-repo rows exactly. No disagreement this round, and for the first time the anchor itself is corroborated.** Qualitative: "community transmission is ongoing"; 8 provinces affected. |
| [UKHSA — Outbreaks under monitoring, week 44 (week ending 1 November 2026)](https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-44-week-ending-1-november-2026) | published 2026-11-05 (the most recent edition at the cutoff) | **10 532 confirmed cases / 5 126 confirmed deaths as of 2026-11-01 — identical to the in-repo row**, and the stated weekly increase of **+472 cases / +239 deaths** is exactly the in-repo true-Sunday week ending 2026-11-01 (§4.1). Footprint has **grown to 67 health zones across 8 provinces** (Ituri, North Kivu, South Kivu, South-Ubangi, North-Ubangi, Haut-Uélé, Bas-Uélé, Tshopo); the newest affected zone is **Yakoma (North Ubangi), on the Central African Republic border**. **Contact-tracing rate 84.0%.** The edition gives no province-level totals and makes no statement that the national curve is declining; it notes this is now the largest recorded BVD outbreak. |
| [UKHSA — week 43 (week ending 25 October 2026)](https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-43-week-ending-25-october-2026) | published 2026-10-29 | Carried forward from the 2026-11-03 round (not re-fetched): 66 health zones / 8 provinces, "high and fluctuating incidence pattern nationally", and **307 of the 482 deaths reported 6–20 October (64%) were community deaths** with "challenges in early case detection and timely access to appropriate care". Used in §4.4 and §6 only. |
| ECDC event page [2026-EIP-00026 / 2026-10-26](https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-10-26), **as quoted in this repository's own 2026-10-27 and 2026-11-03 reasoning files** — carried forward, not re-fetched | as dated | Contact follow-up **87.1% in October against 79.9% in September**, and the statement that the DRC confirmed data are "under continuous review and harmonisation" with the outbreak "likely larger than currently reported". The October 87.1% against week-44's **84.0%** is the comparison used in §6. |
| [medRxiv 10.64898/2026.07.28.26359159 — "How Predictable Was the 2026 Bundibugyo Virus Disease Outbreak? A Rolling-Origin Evaluation of Short-Term Forecast Models"](https://www.medrxiv.org/content/10.64898/2026.07.28.26359159v1.full) | posted 2026-07-30 | **Methodology only**, carried forward from prior rounds. 55 rolling origins; the naive "mean of the last seven daily increments" baseline had the best or near-best point accuracy for cases at every horizon; the saturating **Gompertz model was excluded for the worst interval coverage of all candidates** (25.9–34.1% against 80% nominal); un-recalibrated 80% intervals decayed to 66.7 / 41.0 / 29.0% coverage at 7 / 14 / 21 days. The authors recommend **21 days as the longest routine operational horizon** and did not evaluate 28 — our `+4` is 29 days, which is why §9 flags it as the weakest row. |
| [CDC MMWR 75(22) — "Modeled Scenario Projections for the Ebola Disease Outbreak Caused by Bundibugyo Virus, 2026"](https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm) | published 2026-06-11 | The existing published scenario analysis for this outbreak, consulted for context on what other forecasts assumed. Its most optimistic scenarios have been overtaken by the realised trajectory. **No parameter is taken from it**; it is cited to record that no published scenario set is a better anchor for *reported counts* than the series itself. |
| Public reporting on the response, surveyed 2026-11-10 (WHO AFRO weekly situation reports; MSF; ECDC news) | as dated | Population-level context only, used in §6 and §9: **no licensed vaccine and no specific licensed treatment for Bundibugyo virus disease**; a compassionate-use campaign using a product licensed against a different Ebola species, launched 2026-08-27 in Kisangani (70 000 doses allocated, 50 000 earmarked for frontline and health workers) plus an MSF study following 20 000 frontline workers; **armed conflict restricting access in the east**; constrained testing-kit supply; and declining external financing. **No count in this forecast depends on any of these.** No search returned any official statement that DRC cases are declining. |

Nothing operational, biological or clinical was read, retained or used from any of these sources.
Where a page mixed response detail with epidemiological summary, only the population-level
summary was taken.

### 1.3 Code — all under `reasoning/code/`, all executed

| Script | Role |
|---|---|
| `numbers_evidence_2026-11-10.py` | Evidence A–P: trailing-window rates, both weekly grids, ratio by window and by block, weekday relatives with their sampling error, quasi-Poisson growth fits and dispersion, dispersion `k`, bulk-dump scan, reporting-gap census, lag-1 autocorrelation, the "are the last days low?" test, the bridging-window weekday factor, ratio trend and detrended log-sd, outcome balance, and the scoring of all 15 prior rounds. → `numbers_evidence_2026-11-10.json` |
| `numbers_diag2_2026-11-10.py` | Round-specific checks Q1–Q7: backfill/revision audit, "is the last row systematically low?", the **leave-one-day-out jackknife of the growth fits**, how unusual a −10% week is, a step-vs-slope test, the bridging window, and the recoveries decomposition. → `numbers_diag2_2026-11-10.json` |
| `numbers_model_2026-11-10.py` | **The model.** The named `PARAMS` block, the estimator `estimate()` and the Monte Carlo `simulate()`. Imported unchanged by the generator, the backtest, the sweep and the window check, so everything scored below is exactly the procedure that ships. |
| `numbers_backtest_2026-11-10.py` | Rolling-origin backtest at **16** historical pseudo-forecast dates (2026-07-14 → 2026-10-27), replaying the whole procedure. PARTS A–D, R, J. → `numbers_backtest_2026-11-10.json` |
| `numbers_sweep_2026-11-10.py` | The same sweeps **split by regime** into July–August decline origins and September–October plateau origins, plus a width grid (PART W2) and the robust-growth variant by regime (PART J2). → `numbers_sweep_2026-11-10.json` |
| `numbers_windowcheck_2026-11-10.py` | Prices **32 one-parameter-at-a-time variants** against the shipped answer (§7.2). → `numbers_windowcheck_2026-11-10.json` |
| `numbers_forecast_2026-11-10.py` | **The generator.** Writes the shipped CSV and `numbers_params_2026-11-10.json`. |
| `numbers_trace_2026-11-10.py` | Prints, term by term, every arithmetic line quoted in §5 and §7 and the pro-rated score of the 2026-11-03 round. |
| `numbers_validate_2026-11-10.py` | Independent self-check: re-derives the anchor and horizons from the series and tests every specification condition on the CSV. **1 129 checks, 0 failures.** |

**No value in the CSV was typed by hand.** Every figure is a marginal quantile of the simulated
joint distribution, written by the generator. Run with `python3.13` (the environment's default
`python3` is 3.11 without numpy; 3.13 has numpy 2.5.3). The generator is deterministic:
re-running it reproduces the CSV byte-for-byte (verified by md5sum, `21ad185b…`).

---

## 2. Frame

- `forecast_date` = **2026-11-10**; information cutoff **2026-11-10 00:00 UTC**. Only series rows
  dated on or before the cutoff are loaded (`load_series(cutoff)`), and every web source cited was
  published before it (the newest is ECDC's 2026-11-09 update).
- Country = **DRC** only. 16 rows, no Uganda rows.
- `anchor_date` = **2026-11-07**, the latest date on or before the cutoff on which the series
  reports either cumulative metric. Anchors: **cases 10 920, deaths 5 323**.
- Horizons are the first four Sundays **strictly after** 2026-11-10: 11-15, 11-22, 11-29, 12-06.
  2026-11-07 is a **Saturday**, so `days_from_anchor` = 8, 15, 22, 29.
- `new` at `+1` covers **2026-11-08 … 2026-11-15 inclusive = 8 days** — a day longer than a week,
  and containing **two Sundays** (11-08 and 11-15). `new` at `+2..+4` covers the 7 days ending on
  the horizon date. `cumulative` is the reported cumulative count on the horizon date.

The validator re-derives all of the above from the CSV and the series independently of the model
module, and confirms them.

---

## 3. The prior rounds, scored, and what changed as a result

### 3.1 The 2026-11-03 round

Its `+1` horizon was **2026-11-08**, one day past the end of the current series, so it is scored
**pro-rated to the 7 of its 8 days that are now observed** (its anchor was 2026-10-31, and the
observed window is 2026-11-01 … 2026-11-07). `numbers_trace_2026-11-10.py` §6:

| | observed | its median × 7/8 | obs / median | in 50%? | in 90%? | percentile band |
|---|---|---|---|---|---|---|
| cases, new | **453** | 490.0 | **0.924** | yes | yes | 30th–35th |
| deaths, new | **220** | 254.6 | **0.864** | **no** | yes | 20th–25th |

Both came in **below** the median — the first time in this task that a round's `+1` has
over-predicted *both* metrics, and deaths fell just outside the central 50%. The over-call is
modest (−7.6% cases, −13.6% deaths) and well inside the published bands, but it is in the same
direction as the two rounds before it.

**The one judgment that was vindicated.** The 2026-11-03 round's largest single call was that the
late-October step-up in the deaths/cases ratio was an **oscillation at its peak, not a trend**,
and it therefore refused to chase the short ratio windows (it took ρ = 0.5182 where the 7-day
window read 0.5209 and the 14-day 0.5356). The ratio has since reverted: the week ending
2026-11-07 printed 220/453 = **0.486**, and all eight trailing windows now lie between 0.486 and
0.520 (§4.4). Had the round chased the short windows it would have been ~6% high on deaths
instead of ~14%. The same reading is carried forward this round.

### 3.2 All 15 prior rounds

`new`, observed ÷ published median, DRC rows only, each `new` increment scored against the
increment over its own window (the bridging interval at `+1`, 7 days at `+2..+4`), pro-rated where
a window is only partly observed (`numbers_evidence_2026-11-10.py` PART P):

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
2026-10-06     1.132   1.149   1.212   1.135      1.136   1.094   1.432   1.213
2026-10-13     1.106   1.112   1.033   0.993      1.068   1.301   1.096   1.054
2026-10-20     1.039   0.948   0.902      -       1.239   1.021   0.978      -
2026-10-27     1.012   0.913      -       -       0.960   0.874      -       -
2026-11-03     0.924      -       -       -       0.864      -       -       -
```

Pooled over the whole record: cases mean log(obs/median) **+0.013**, cov50 **0.59**, cov90
**0.94**; deaths **+0.033**, cov50 **0.56**, cov90 **0.94** (nominal 0.50 / 0.90). **The task has
been well calibrated overall, with 50% intervals a little too wide.**

The informative pattern is the **turn in the sign of the error**. Scored points from the last six
rounds average obs/median **1.185** (cases) and **1.227** (deaths) — those rounds were anchored
across the late-September trough and under-called the October re-acceleration. But the **last
three rounds** average **0.956** and **0.989**, and the last six scored case readings run
1.039, 0.948, 0.902, 1.012, 0.913, 0.924 — the procedure has crossed from under-calling to
**mildly over-calling** as the October plateau has eroded.

**What I changed as a result.** Nothing *ad hoc*, and no corrective nudge. Instead the question
was put to the rolling-origin backtest, which re-ran this round's whole procedure over 16 origins
with the newest week of truth included (§8). It confirms the turn: on the **plateau-regime
origins** the shipped procedure's case bias is now **+0.0121** (it over-forecasts by 1.2%) where
last round the same statistic read −0.0163 at the same knob setting. The shrinkage knob
`GROWTH_PERSISTENCE_WEIGHT` is the lever that would correct it, and §5.2 sets out in detail why it
is **held at 0.65** rather than lowered to the new bias zero-crossing (~0.52): the bias statistic
is far inside its own noise on 16 overlapping origins, relWIS moves the other way, and the
structural diagnostic of §4.2 argues for shrinking the fitted trend *harder* at this anchor, not
less. What does change the answer is that `r_fit` itself has moved from −0.0023/day to
−0.0088/day, which lowers the central path by about 6% at `+4` compared with a flat path.

---

## 4. What the series says

### 4.1 Cases: the first genuine easing in a month

Weekly increments on the **anchor-aligned (Saturday)** grid, newest first:

```
453   503   509   477   434   477   395   472   596   563
11-07 10-31 10-24 10-17 10-10 10-03 09-26 09-19 09-12 09-05
```

and on the **true-Sunday** grid the horizons live on:

```
472   508   486   463   487   383   475   572   586   516
11-01 10-25 10-18 10-11 10-04 09-27 09-20 09-13 09-06 08-30
```

(The 472/239 for the week ending 2026-11-01 is exactly UKHSA's published week-44 weekly increase.)

The last Saturday week is **453**, down 9.9% on 503 and 11.0% on 509 — the first clear step down
since the late-September trough. Deaths fell further, 262 → **220** (−16.0%).

The trailing-window mean daily case rate now **splits by window length** (evidence A):

| W | 5 | 7 | 8 | 10 | 12 | 14 | 18 | 21 | 24 | 28 | 35 | 42 | 56 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cases/day | 64.7 | **64.7** | 63.3 | 64.6 | 64.9 | **68.3** | 67.6 | 69.8 | 68.5 | 69.4 | 67.9 | 67.9 | 66.4 |

Everything at W ≤ 12 reads 63–65; everything from 14 to 28 reads 68–70. That 7% gap is the
central question of this round, and §4.2 answers it.

### 4.2 Growth: how much of the easing is one day?

Interval-censored quasi-Poisson fits of log(daily rate) over the last W days (evidence E), with
last round's reading beside each for comparison:

| W | 10 | 14 | 21 | 28 | 42 | 56 |
|---|---|---|---|---|---|---|
| cases, r/day **this round** | −0.01530 | −0.02430 | −0.01279 | −0.00576 | +0.00042 | +0.00177 |
| weekly factor | ×0.899 | ×0.844 | ×0.914 | ×0.960 | ×1.003 | ×1.012 |
| cases, r/day *2026-11-03* | *−0.00777* | *−0.01546* | *−0.00392* | *+0.00363* | *+0.00552* | *−0.00100* |
| deaths, r/day | −0.02009 | −0.02217 | −0.01658 | −0.00346 | +0.00315 | +0.00332 |

The whole profile has shifted down by 0.006–0.009/day in a week, and the short-to-medium windows
now agree on the sign for the first time since September. Quasi-Poisson dispersion φ is 2.1–3.2
for cases and 1.0–1.9 for deaths.

**The leave-one-day-out jackknife (`numbers_diag2_2026-11-10.py` Q3) is the decisive diagnostic.**
Refitting each window with one day removed, holding the window end fixed:

| W | r (full) | jackknife range | jk sd | most influential day | r without it |
|---|---|---|---|---|---|
| 10 | −0.01530 | −0.01662 … **+0.00801** | 0.00785 | **2026-11-07** | **+0.00801** |
| 14 | −0.02430 | −0.02530 … −0.01505 | 0.00262 | **2026-11-07** | −0.01505 |
| 21 | −0.01279 | −0.01307 … −0.00835 | 0.00100 | **2026-11-07** | −0.00835 |
| 28 | −0.00576 | −0.00599 … −0.00301 | 0.00053 | **2026-11-07** | −0.00301 |
| 42 | +0.00042 | +0.00036 … +0.00184 | 0.00023 | **2026-11-07** | +0.00184 |
| 56 | +0.00177 | +0.00174 … +0.00259 | 0.00011 | **2026-11-07** | +0.00259 |

**The anchor day is the single most influential observation in every one of the six windows, and
the 10-day fit changes sign without it.** The weighted `r_fit` is −0.008846/day with it and
**−0.003215/day without** — so roughly **64% of the fitted decline rests on one day's count**.
Equivalently, the 7-day window rate of 64.71 cases/day becomes **68.5 cases/day** over its other
six days, right in line with the 14–28 day windows: the short/medium split of §4.1 is essentially
that one day.

Two further tests say the same thing from other directions:

- **Step-vs-slope** (Q5). The last 12 days run at 64.92 cases/day against 71.21 over the 14 days
  before them, a ratio of 0.912 (log −0.0926). Under Poisson sampling that is z = −1.94; once the
  **measured** over-dispersion is allowed for (φ ≈ 3, evidence E), **z = −1.12**. The step is not
  significant.
- **How unusual is a −10% week?** (Q4). The record's 24 week-on-week log changes have sd 0.285;
  the latest is −0.105, **z = −0.64**, and **6 of the 24 are at least as negative**. For deaths,
  −0.175 is z = −0.70 with 4 of 24 at least as negative. A week like this one is routine.

**Conclusion carried into the model:** the easing is real enough to move the central path, but it
must not be extrapolated at face value. The architecture already does exactly that — the fitted
trend is shrunk by 65% toward flat (§5.1–5.2), and the level is blended over five windows so the
soft day enters each one diluted in proportion to window length. A more aggressive robustification
(dropping the most influential day outright) was implemented, backtested and **rejected** (§5.3).

### 4.3 Reporting artefacts checked, and what each one did to the model

- **Revisions: still none — but blanks ARE backfilled.** The implied anchor of every prior round
  (its `+1` cumulative median minus its `+1` new median) equals the current series value at that
  date in **14 of 15** cases (Q1). The one mismatch is the 2026-08-11 round, whose implied anchor
  4 209/1 916 is the series' **2026-08-07** row while it labelled its anchor 2026-08-08
  (4 294/1 960) — a labelling slip in that round, not a revision. **However:** the 2026-11-03
  round recorded 2026-10-30 as a **blank deaths cell**; the series now carries **5 058** there.
  So reported values are never changed, but **missing cells are filled in later**. That is why
  `DEATH_ONLY_MISS_PROB` is cut from 0.035 to a token 0.010 (§4.5): the mechanism exists but
  self-corrects, and there are now **zero** deaths-only blanks in the 178-day record.
- **Is the last reported row systematically low?** (Q2). It is not. Over 22 Saturdays the day's
  increment averages **1.032** of the prior 7-day mean (sd 0.338); over every "last row as of a
  Tuesday pull" it averages **0.980** (sd 0.238). The last six Saturdays read 1.645 / 0.909 /
  0.559 / 1.333 / 0.709 / **0.645**. So 2026-11-07 at 0.645 is a soft day, not a structural
  artefact — which is precisely why it is allowed to move the forecast but only after shrinkage.
- **Lag-1 autocorrelation of daily increments is weakly positive and has fallen** (evidence I):
  +0.072 / +0.056 / +0.213 for cases over 28 / 56 / 84 days (it was +0.11 / +0.19 / +0.23 last
  round); deaths +0.067 / −0.033 / +0.208. There is **no catch-up mechanism** — a low day is not
  systematically followed by a high one — so the soft anchor day will not be mechanically repaid,
  and it is not pure noise either. It is carried as signal, shrunk.
- **"Are the last days low?"** (evidence J). Over 90 days a day's increment averages 0.993 of the
  prior 7-day mean (sd 0.214). The last five read 0.905 / 1.120 / 0.903 / 1.145 / **0.645** for
  cases and 0.615 / 0.970 / 1.121 / 1.034 / **0.618** for deaths. The anchor day is **−1.63 sd**
  (cases) and **−1.56 sd** (deaths) — soft, not extreme.
- **The two-Sunday effect in the 8-day bridging window** (evidence D/K). `+1` runs Sunday 11-08 →
  Sunday 11-15 and contains two Sundays. Measured weekday relatives over 56 days are, for cases,
  Sun 1.048 / Mon 0.878 / Tue 1.067 / Wed 0.985 / Thu 0.960 / Fri 0.986 / Sat 1.076, with spread
  sd **0.070 against a per-cell sampling se of 0.081**; for deaths spread sd **0.047 against se
  0.086**. **There is no detectable weekday signal in either metric.** Taken at face value the
  profile would make the 8-day window ×1.1497 of a week rather than the naive ×1.1429 (+0.6%);
  shrunk to a quarter (`WEEKDAY_SHRINK = 0.25`) the residual is worth **+0.6% on the `+1` case
  median and +0.4% on deaths** against switching it off entirely (§7.2).
- **Bulk reclassification: one event in the usable record** (evidence G), 2026-07-22 (+369 cases in
  a day against a 64/day trailing mean). **108 dump-free days have followed**, and the
  suspected-case columns have been blank since 2026-08-04, so the hazard is set low (0.0033/day)
  but not zero. (The scan also flags 2026-05-28, +85 against a trailing mean of 8.7 — the opening
  fortnight of the outbreak, when any ramp trips a ratio test; it is not used.)
- **Reporting gaps** (evidence H). 11 of the 178 days in the span are unreported for both metrics;
  **one** of them falls in the last 30 days (Monday 2026-11-02). Sundays carry a report on **24 of
  25** occasions and on **12 of the last 12**.

### 4.4 Deaths: the ratio has reverted, exactly as last round predicted

Trailing-window deaths/cases ratios at this anchor are the **tightest of any round**:

| W | 7 | 10 | 14 | 21 | 28 | 35 | 42 | 56 | 84 |
|---|---|---|---|---|---|---|---|---|---|
| ρ | **0.486** | 0.512 | 0.504 | 0.520 | 0.508 | 0.509 | 0.498 | 0.497 | 0.502 |

A 7% total spread, against 0.499–0.536 a week ago. On 14-day blocks ending at the anchor the
series reads

```
0.504   0.512   0.477   0.491   0.487   0.535   0.558
11-07   10-24   10-10   09-26   09-12   08-29   08-15
```

— the late-October peak (0.512 on the block ending 10-24, 0.536 on the block ending 10-31 last
round) has rolled over. On the true-Sunday weekly grid the slope of log(ratio) decays with window
length: **+0.023/week over 4 weeks, +0.016 over 6, +0.010 over 8 and 9** — the signature of an
oscillation whose apparent trend shrinks as you look further back, not of a ramp. The cumulative
confirmed CFR for context is 5 323 / 10 920 = **0.4875**.

**The outcome balance confirms the structure has not moved** (`numbers_diag2_2026-11-10.py` Q7).
Over successive 14-day blocks ending at the anchor:

| block | new cases | new deaths | new recovered | deaths / cases | recovered / cases | unresolved-pool growth |
|---|---|---|---|---|---|---|
| 10-24 → 11-07 | 956 | 482 | 270 | **0.504** | **0.282** | **21.3%** |
| 10-10 → 10-24 | 986 | 505 | 314 | 0.512 | 0.318 | 16.9% |
| 09-26 → 10-10 | 911 | 435 | 286 | 0.477 | 0.314 | 20.9% |

The unresolved pool grew faster in the last fortnight (21.3% of new cases against 16.9%), which at
first sight looks like deaths lagging. It is not: the **deaths share barely moved** (0.504 vs
0.512) while the **recoveries share fell** (0.282 vs 0.318). The slower resolution is entirely a
recoveries-reporting effect and carries no implication for the death ratio.

**Conclusion carried into the model:** centre ρ on the weighted straddle of short and long windows
(0.4993), impose **no drift**, and carry a per-path slope wide enough to bracket the whole
historical 14-day-block range (0.477–0.558).

### 4.5 What changed from the 2026-11-03 round, and why

| Parameter | Last round | This round | Why |
|---|---|---|---|
| `LEVEL_WEIGHTS` | `{7,10,14,21,28}` equal | **unchanged** | Backtest-chosen last round; re-confirmed on this round's origins (§8, PART D). Blending five windows is the right response to a one-day-driven short/medium split (§4.2). |
| `GROWTH_WEIGHTS` | `{10:.10,14:.15,21:.20,28:.25,42:.15,56:.15}` | **unchanged** | Deliberately not re-tuned at an anchor where the short end is the part under suspicion. Dropping the 10-day window and reweighting moves the `+4` case median by **−0.2%** (§7.2). |
| `GROWTH_PERSISTENCE_WEIGHT` | 0.65 | **0.65** | Held. The plateau-bias zero-crossing has moved to ~0.52, but the bias statistic is inside its own noise and relWIS still improves with shrinkage (§5.2). |
| `RHO_WEIGHTS` | `{7:.25,14:.25,28:.30,56:.20}` | **unchanged** | The eight ratio windows now span 7%; every alternative set moves the deaths medians by ≤0.8% (§7.2). |
| `RHO_SLOPE_SD` | 0.025/wk | **0.022**/wk | Narrowed: the ambiguity it was sized to bracket (0.499 vs 0.536) has resolved to 0.486–0.520. At `+4` it still spans ρ ×0.86…×1.16 = 0.43…0.58, covering the whole 14-day-block range in the record. |
| `RHO_EPS_SD` | 0.030 | **0.025** | Measured detrended weekly-ratio log-sd is 0.059–0.081; NegBin counting noise at the new `K_DAY_DEATHS` already supplies ≈0.082 of it. |
| `K_DAY_DEATHS` | 70 | **62** | Measured 64.3 / 53.2 / 68.8 / 69.7 / 56.4 over 14 / 21 / 28 / 35 / 56 days, mean 62.5. |
| `LEVEL_LOGSD` | 0.070 | **0.075** | The five re-centred estimators span −3.2%…+2.8% about L0 and the **raw** windows disagree by 7%. Backtest-neutral: over 0.060–0.080 cases cov50 moves 0.62 → 0.64 (§8). |
| `GROWTH_SD` | 0.0180 | **0.0180** | A widening to 0.0200 was proposed (the six window fits' sd rose from 0.0072 to 0.0100/day) and **rejected by the backtest** — intervals are already wide, not narrow (§8). |
| `DEATH_ONLY_MISS_PROB` | 0.035 | **0.010** | Last round's one deaths-only blank (2026-10-30) **has since been backfilled**; there are now zero in the record (§4.3). |
| `DUMP_HAZARD` | 0.0035 | **0.0033** | Seven more dump-free days (108 since 2026-07-22). |
| `GROWTH_DROP_MAX_INFLUENCE` | (absent) | **False**, but implemented and priced | New opt-in robustness variant (§5.3): refit each window without its most influential day. Backtested and **not adopted**. |

---

## 5. Method, and every judgment call in it

A Monte Carlo over the four reported increments, **200 000 paths, seed 20261110**
(`numbers_model_2026-11-10.py` + `numbers_forecast_2026-11-10.py`). Every parameter is a named
entry in `PARAMS` with its evidence beside it, echoed to `numbers_params_2026-11-10.json`.

### 5.1 Central level, growth and death ratio — the arithmetic

All lines below are printed term by term by `numbers_trace_2026-11-10.py`.

**Growth.** `r_fit` is the weighted mean of the six quasi-Poisson fits of §4.2:

```
r_fit = 0.10(-0.0152970) + 0.15(-0.0242995) + 0.20(-0.0127935)
      + 0.25(-0.0057649) + 0.15(+0.0004236) + 0.15(+0.0017673)
      = -0.001529698 - 0.003644932 - 0.002558707
        - 0.001441224 + 0.000063547 + 0.000265099
      = -0.008845916 /day            (weekly x0.93996)
```

Shrunk toward the naive persistence baseline (r = 0):

```
r0 = (1 - GROWTH_PERSISTENCE_WEIGHT) x r_fit = 0.35 x (-0.008845916)
   = -0.003096071 /day              (weekly x0.97856)
```

**Level.** Each trailing-window mean daily rate is re-centred from its own midpoint (W/2 days
before the anchor) to the anchor at `r0`, then averaged with equal weights:

| window | raw rate | ×exp(r0·W/2) | re-centred | weight | contribution |
|---|---|---|---|---|---|
| 7 d | 64.7143 | 0.989222 | 64.0168 | 0.20 | 12.80336 |
| 10 d | 64.6000 | 0.984639 | 63.6077 | 0.20 | 12.72153 |
| 14 d | 68.2857 | 0.978561 | 66.8217 | 0.20 | 13.36434 |
| 21 d | 69.7619 | 0.968014 | 67.5305 | 0.20 | 13.50610 |
| 28 d | 69.3571 | 0.957581 | 66.4151 | 0.20 | 13.28302 |

```
L0 = 12.80336 + 12.72153 + 13.36434 + 13.50610 + 13.28302
   = 65.67836 cases/day            ( = 459.75 per week )
```

That is **1.5% above the last observed Saturday week (453)** and **5.9% below the mean of the last
three (488.3)** — the blend places the level between the soft last week and the firmer three-week
average, and the negative drift then takes it down from there.

**Death ratio.**

```
rho = 0.25(0.485651) + 0.25(0.504184) + 0.30(0.508239) + 0.20(0.496774)
    = 0.121413 + 0.126046 + 0.152472 + 0.099355
    = 0.499285      (x RHO_ADJ = 1.000)

rho x L0 = 0.499285 x 65.67836 = 32.792 deaths/day  ( = 229.5 per week )
```

0.4993 sits **38% of the way** from the 7-day low (0.4857) to the 21-day high (0.5201), essentially
on the 28-day (0.5082) / 56-day (0.4968) midpoint, and **4.3% above the last observed Saturday week
(220)** — the week that pulled the 7-day window down.

### 5.2 Why `GROWTH_PERSISTENCE_WEIGHT` is held at 0.65

This is the round's biggest lever: across the full 0.00 → 1.00 range it moves the `+4` new-case
median by **23%** (376 to 479), against about 6% last round. It therefore deserves the argument.

From the regime-split sweep (`numbers_sweep_2026-11-10.py` PART B2; plateau = the 9 origins from
2026-09-01, n = 30 scored points per metric):

| persistence weight | 0.35 | 0.50 | **0.65** | 0.80 | 1.00 |
|---|---|---|---|---|---|
| cases bias, **plateau origins** | −0.0186 | −0.0033 | **+0.0121** | +0.0275 | +0.0482 |
| cases cov50, plateau (nominal 0.50) | 0.57 | 0.60 | **0.70** | 0.77 | 0.80 |
| cases relWIS, plateau | 0.1217 | 0.1161 | **0.1119** | 0.1094 | 0.1096 |
| cases relWIS, all origins | 0.1773 | 0.1611 | **0.1489** | 0.1406 | 0.1365 |
| deaths bias, plateau | −0.0021 | +0.0124 | **+0.0268** | +0.0420 | +0.0618 |
| deaths relWIS, plateau | 0.1305 | 0.1270 | **0.1250** | 0.1246 | 0.1280 |

The three criteria now **disagree**: the plateau-bias zero-crossing has moved from 0.65 (last
round) to about **0.52** for cases and **0.37** for deaths; plateau cov50 also prefers ≤0.50; but
relWIS — the proper score — falls monotonically with the knob on all origins and bottoms at
0.80 on plateau origins. Four reasons to hold at 0.65 rather than follow the bias crossing down:

1. **The bias statistic cannot discriminate.** The 30 plateau points come from 9 overlapping
   origins, effectively ~4–5 independent episodes, and the per-point log errors have sd ≈ 0.18.
   The standard error on the plateau bias is therefore ≈ 0.08 — so **+0.0121 is about 0.15 SE from
   zero**, and the whole 0.35→1.00 column spans well under one SE. Moving a parameter on that
   evidence is fitting noise.
2. **The proper score points the other way.** Going from 0.65 to 0.50 costs 3.8% of plateau relWIS
   and 8.2% of all-origin relWIS.
3. **The structural diagnostic argues for shrinking *harder*, not softer** (§4.2): 64% of the
   fitted decline rests on a single day, and the step test is insignificant once over-dispersion
   is allowed for. Lowering the knob would extrapolate more of exactly the quantity that the
   jackknife says is fragile.
4. **Both directions stay well inside the bands.** 0.50 would move the `+4` new-case median from
   439 to 424 (−3.6%) and the `+4` cumulative median by −0.4% (§7.2) — a change far smaller than
   the interval it sits inside.

The round therefore keeps 0.65 and records the shift in the bias crossing as something to watch:
if the next round's plateau bias is again positive at 0.65, the evidence for lowering the knob
will have accumulated beyond one noisy reading.

### 5.3 The robustness variant that was tested and rejected

Given §4.2, the obvious move is to refit each growth window with its most influential day removed.
That is implemented as `GROWTH_DROP_MAX_INFLUENCE` in the model and priced both ways. It would
give `r_fit = −0.003215`/day (instead of −0.008846), `r0 = −0.001125`, `L0 = 66.73` cases/day
(467.1/week instead of 459.75), and raise the `+1` and `+4` new-case medians by **+2.1%** and
**+5.5%**.

The backtest declines it (`numbers_sweep_2026-11-10.py` PART J2, cases/new):

| | all origins relWIS | plateau relWIS | plateau bias |
|---|---|---|---|
| shipped (full-window fits) | **0.1489** | **0.1119** | **+0.0121** |
| drop most influential day | 0.1507 | 0.1144 | +0.0220 |

It is worse on both regimes and on both criteria — unsurprising, since removing the extreme
observation from *every* origin systematically discards real signal as well as real noise. So the
answer to "how much of the easing is one day?" is handled where it belongs: in the 65% shrinkage
and the five-window level blend, not by deleting data. The 5.5% that the variant is worth at `+4`
is quoted in §7.2 so a reader can see the size of the exposure.

### 5.4 The stochastic structure

Per path, drawn once per path unless stated:

1. **Level** multiplier `lognormal(0, LEVEL_LOGSD = 0.075)` — the sampling error of a weekly mean
   plus the disagreement among the five window estimators.
2. **Growth** `r ~ r0 + GROWTH_SD·t₅`, `GROWTH_SD = 0.0180`/day, Student-t(5) rescaled to unit
   variance. That is ~1.8× the sd of the six window fits of §4.2 and ~9× the 0.0020/day that the
   jackknife's single-day sensitivity is worth after shrinkage, giving a 90% interval of about
   ×0.81 … ×1.23 on the weekly factor.
3. **Damping** `DAMP = 0.85`/week: the drawn rate is multiplied by 0.85 each week, applied
   **symmetrically**, so a drawn rebound damps exactly as a drawn decline does. Deceleration is
   applied to the *rate*, never imposed on the *level* — the published rolling-origin evaluation
   excluded the saturating Gompertz curve for the worst interval coverage of every candidate at
   every horizon, so no saturating curve is used.
4. **Random walk** on log-intensity, `RW_SD = 0.0145`/day — correlated drift that a single growth
   rate cannot represent. It is the structural counterpart of the staggered provincial epidemics
   (67 health zones across 8 provinces, a new one appearing this week).
5. **Regime shift**, one `lognormal(0, 0.050)` per path shared by all four windows and both
   metrics — a persistent step in reporting or ascertainment.
6. **Window reporting shock**, one `lognormal(0, WIN_SHOCK_SD = 0.125)` per window, **shared by
   cases and deaths** (they come out of the same sitrep), drawn independently across windows.
7. **Weekday relatives**, shrunk to 0.25 of measured (§4.3) — the only component that treats the
   8-day `+1` window as anything other than 8/7 of a week.
8. **Missed horizon report**, `MISS_PROB = 0.05` per horizon date, 25% of misses lasting two days;
   plus `DEATH_ONLY_MISS_PROB = 0.010` for a blank deaths cell on a reported day. Missed counts are
   **re-allocated to the following window**, not destroyed.
9. **Counting noise**: window total ~ NegBin(mean, k = `K_DAY_CASES`(30) × n_days) for cases.
10. **Deaths**: `mean_d = rho_path × (case intensity lagged 1 day) × the same window shock ×
    dev^0.85`, where `dev` is the realised case count over its own mean, drawn NegBin given cases
    with `K_DAY_DEATHS` = 62. `DEATH_CASE_NOISE_SHARE = 0.85` is what makes deaths **track the
    realised noisy case count** rather than carry independent noise. The ratio itself carries
    `RHO_BETA = 0` (no imposed drift), a per-path slope `RHO_SLOPE_SD = 0.022`/week (t(5), both
    signs) and per-window noise `RHO_EPS_SD = 0.025`, clipped to [0.25, 0.75]. At `+4` the
    per-path ratio spans roughly **0.43 … 0.58** at 90%, which brackets the full 14-day-block range
    seen in the record (0.477 … 0.558).
11. **Bulk reclassification hazard** `DUMP_HAZARD = 0.0033`/day, median size 250 extra cases,
    log-sd 0.55, 60% of them deaths (the 2026-07-22 step's own within-step ratio was 0.640).

### 5.5 Dependence between horizons

The four intervals are **not independent**. Each path draws one level multiplier, one regime
shift, one growth rate, one ratio slope and one continuous random walk, and the growth rate
persists (damped) across all four weeks. Measured on the shipped simulation, the Spearman rank
correlation of `new` cases between horizons is

```
        +1      +2      +3      +4
 +1   1.000   0.366   0.396   0.402
 +2   0.366   1.000   0.593   0.635
 +3   0.396   0.593   1.000   0.714
 +4   0.402   0.635   0.714   1.000
```

`+1` is the least correlated with the rest because the independent window shock (0.125) dominates
over eight days while the persistent growth rate has barely had time to act; by `+3`/`+4` the
compounding growth term dominates and the correlation reaches 0.71. Within a window, cases and
deaths correlate **0.88 → 0.94** across `+1` → `+4`, because they share the window shock and
deaths track the realised case count.

Cumulative is accumulated **on each path** (`cum = anchor + cumsum(new)`) and only then quantiled,
so quantiles are never added across horizons. The gap is visible and is reported by the validator:
anchor plus the sum of the four published `new` medians is **12 766** for cases while the published
`+4` cumulative median is **12 794** (+28); for deaths **6 247** against **6 262** (+15). Only at
`+1` does `cumulative = anchor + new` hold quantile-by-quantile; the generator re-asserts that
identity exactly after rounding and the validator confirms it at all 19 quantiles for both metrics.

---

## 6. Intervention effects within the window

Assessed at the population level and **not** added as a separate term.

*Pharmaceutical.* There is **no licensed vaccine and no specific licensed treatment for Bundibugyo
virus disease**. What exists in DRC is a compassionate-use programme using a product licensed
against a different Ebola species, launched 2026-08-27 in Kisangani, with 70 000 doses allocated
and 50 000 earmarked for frontline and health workers, plus an MSF study following 20 000 frontline
workers. Against a national weekly incidence of ~450–500 confirmed cases in a population of tens
of millions, a frontline-worker programme of this size **cannot produce a detectable change in
national reported counts inside a four-week window**, and the series shows none in the eleven weeks
since it began. No pharmaceutical effect is modelled.

*Non-pharmaceutical.* The evidence this week cuts **against** reading the easing as the start of
control. UKHSA's week-44 edition puts the **contact-tracing rate at 84.0%**, below the 87.1% ECDC
reported for October (and above September's 79.9%); the footprint **grew from 66 to 67 health
zones**, with a newly affected zone — Yakoma in North Ubangi — on the Central African Republic
border; the edition makes no statement that the national curve is declining; and public reporting
describes armed conflict restricting access in the east, constrained testing-kit supply and
declining external financing. Constrained testing in particular can soften *reported* counts
without softening transmission. These effects therefore enter as **uncertainty** — the regime-shift
term (0.050) and the random walk (0.0145/day) — not as a central-path adjustment, and they are one
reason the central path carries only a third of the fitted decline.

*Turning point.* **None is imposed.** One soft week, 64% of whose fitted slope rests on a single
day, with an insignificant step test and a growing geographic footprint, is not a turning point.
The damped growth term lets a path that draws a rising or falling rate carry it, symmetrically:
at `+4` the 90% interval for new cases runs 231–844, so both a continued decline to ~230/week and
a return to the September peak of ~600/week lie inside the band.

---

## 7. Tracing every CSV value

### 7.1 The deterministic central path (printed by the generator and the trace script)

With no noise at all, `L0 = 65.67836`, `r0 = −0.003096071`/day damped at 0.85/week,
`rho = 0.499285`:

| horizon | days | central cases | per week | central deaths | per week | ratio |
|---|---|---|---|---|---|---|
| +1 2026-11-15 | 8 | 519.86 | 454.9 | 260.26 | 227.7 | 0.5006 |
| +2 2026-11-22 | 7 | 445.13 | 445.1 | 222.77 | 222.8 | 0.5005 |
| +3 2026-11-29 | 7 | 438.43 | 438.4 | 219.34 | 219.3 | 0.5003 |
| +4 2026-12-06 | 7 | 432.82 | 432.8 | 216.47 | 216.5 | 0.5001 |

Sum: 1 836.2 cases → cumulative 12 756; 918.8 deaths → cumulative 6 242.

The shipped medians are **519 / 447 / 441 / 439** (cases) and **261 / 224 / 221 / 218** (deaths),
with cumulatives **11 439 / 11 894 / 12 344 / 12 794** and **5 584 / 5 812 / 6 038 / 6 262**. They
sit within 1.5% of the deterministic path at every horizon; the small differences are the
median-vs-mean gap of a right-skewed predictive distribution plus the upward pull of the
reclassification hazard, which is why the `+3` and `+4` medians (441, 439) flatten out rather than
continuing to fall as the deterministic path does.

Expressed as weekly rates, the shipped medians are **454.1 / 447.0 / 441.0 / 439.0** cases per week
and **228.4 / 224.0 / 221.0 / 218.0** deaths per week — i.e. the last observed week carried
forward with a gentle ×0.985-per-week drift.

### 7.2 How much each judgment call is worth (`numbers_windowcheck_2026-11-10.py`)

32 one-parameter-at-a-time variants, 60 000 paths each. % move in the `+1` and `+4` `new` medians
and the `+4` cumulative median (base: cases +1 519, +4 440, cum+4 12 796; deaths +1 260, +4 219,
cum+4 6 263):

| variant | cases +1 | cases +4 | **cum cases +4** | deaths +1 | deaths +4 | **cum deaths +4** |
|---|---|---|---|---|---|---|
| `GROWTH_PERSISTENCE_WEIGHT` 0.00 (full trend) | −6.9% | **−14.5%** | **−1.6%** | −6.2% | **−14.6%** | **−1.5%** |
| `GROWTH_PERSISTENCE_WEIGHT` 0.50 | −1.7% | −3.6% | −0.4% | −1.2% | −3.7% | −0.4% |
| `GROWTH_PERSISTENCE_WEIGHT` 0.80 | +1.5% | +3.6% | +0.4% | +1.5% | +3.2% | +0.4% |
| `GROWTH_PERSISTENCE_WEIGHT` 1.00 (flat) | +3.7% | **+8.9%** | +0.9% | +3.8% | +8.2% | +0.9% |
| `GROWTH_DROP_MAX_INFLUENCE` True (§5.3) | +2.1% | **+5.5%** | +0.6% | +2.3% | +5.5% | +0.6% |
| `LEVEL_WEIGHTS` pure 7 d | −2.7% | −2.5% | −0.4% | −2.3% | −2.7% | −0.4% |
| `LEVEL_WEIGHTS` long-lean 14:.3/21:.3/28:.4 | +1.7% | +1.8% | +0.3% | +1.9% | +1.8% | +0.3% |
| `LEVEL_WEIGHTS` pure 28 d | +1.0% | +0.9% | +0.2% | +1.2% | +0.9% | +0.2% |
| `LEVEL_WEIGHTS` 7-heavy .4/.25/.2/.15 | −1.2% | −0.9% | −0.2% | −1.2% | −1.4% | −0.2% |
| `LEVEL_WEIGHTS` equal4 7/10/14/21 | −0.4% | −0.2% | −0.0% | −0.4% | −0.5% | −0.0% |
| `GROWTH_WEIGHTS` drop the 10-day window | −0.2% | −0.2% | −0.0% | +0.0% | −0.5% | −0.0% |
| `DAMP` 0.70 / 1.00 | −0.2% / −0.2% | +1.1% / −1.8% | +0.1% / −0.1% | +0.4% / +0.0% | +0.9% / −1.8% | +0.1% / −0.1% |
| `RHO_BETA` +0.010 / −0.010 per week | — | — | — | +0.8% / −0.4% | **+3.7% / −3.7%** | +0.3% / −0.3% |
| `RHO_WEIGHTS` short / prev / long | ±0.2% | ±0.0% | ±0.0% | −0.4% / +0.8% / +0.8% | −0.5% / +0.5% / +0.5% | ±0.1% |
| `DUMP_HAZARD` 0 / 0.008 | −0.8% / +0.8% | −0.9% / +1.4% | −0.2% / +0.3% | −0.4% / +1.2% | −0.9% / +1.4% | −0.2% / +0.3% |
| `WEEKDAY_SHRINK` 0.00 / 1.00 | −0.4% / +0.6% | −0.2% / +0.0% | ±0.0% | +0.0% / +0.4% | −0.2% / +0.5% | ±0.0% |
| `MISS_PROB` 0.00 | +0.6% | −0.9% | −0.0% | +0.0% | +0.0% | +0.0% |
| `GROWTH_SD` 0.0160 / 0.0200 | +0.0% / −0.2% | +0.0% / +0.2% | ±0.0% | ±0.0% | ±0.0% | ±0.0% |
| `WIN_SHOCK_SD` 0.100 / 0.150 | −0.2% / +0.0% | ±0.0% | −0.1% / +0.0% | +0.0% / +0.4% | ±0.0% | ±0.0% |
| `LEVEL_LOGSD` 0.070, `K_DAY_DEATHS` 70, `RHO_EPS_SD` 0.030, `RHO_SLOPE_SD` 0.025, `DEATH_ONLY_MISS_PROB` 0.035 | ≤0.2% | ≤0.2% | ≤0.0% | ≤0.4% | ≤0.5% | ≤0.0% |

**Two calls dominate this round, and both are about how much of the recent softening to believe:**
the growth shrinkage (worth up to 14.5% at `+4`) and the closely related decision not to
robustify the fits (5.5%). Everything else is ≤2.7%, and **no variant moves a `+4` cumulative
median by more than 1.6%**. That is a much bigger spread than last round (where nothing moved a
median by more than 3.9%) and it is an honest reflection of the fact that the data now contain a
real question rather than a flat line.

### 7.3 Why the bands widen the way they do

Relative 90% interval width (hi90 − lo90, as a % of the median):

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases, new | 68.6% | 93.7% | 117.0% | 139.6% |
| deaths, new | 70.5% | 93.3% | 118.1% | 142.2% |
| cases, cumulative | 3.1% | 5.5% | 8.5% | 12.2% |
| deaths, cumulative | 3.3% | 5.7% | 8.7% | 12.4% |

- **`+1` is the narrowest** even though its window is 8 days rather than 7: the level is pinned by
  five trailing windows and the growth draw has had almost no time to act, so its width is set
  almost entirely by the one window shock (0.125) plus counting noise. Scaled to the 8-day window,
  the last four observed weeks are 518 / 575 / 582 / 545 cases and 251 / 299 / 320 / 257 deaths —
  **all four inside the `+1` 90% interval for both metrics**, which the validator checks
  explicitly. The `+1` median (519 cases) is 1.003× the latest scaled week.
- **`+2` to `+4` widen because the growth draw compounds**: a path drawing the 95th-percentile
  weekly factor runs ×1.23 per week, so by `+4` the spread of plausible levels is roughly ×0.6 to
  ×1.7 before any counting noise. The `+4` band 231–844 is a factor of 3.7.
- **Deaths are slightly wider than cases at every horizon** because they carry the case
  uncertainty through `DEATH_CASE_NOISE_SHARE` **and** their own ratio slope and ratio noise on
  top.
- **Cumulative bands are far narrower in relative terms** and grow more slowly, because the anchor
  (10 920 / 5 323) is known exactly and the independent window shocks partly average out across
  the four weeks — reporting wobble mostly re-allocates counts between weeks rather than creating
  them.

---

## 8. Calibration (`numbers_backtest_2026-11-10.py`, `numbers_sweep_2026-11-10.py`)

16 rolling origins, 2026-07-14 → 2026-10-27 (Tuesdays, as 2026-11-10 is), replaying the **whole
shipped procedure** (same frame rule, same estimator, same Monte Carlo) and scored against the
series as it now stands. A `new` increment at `+2..+4` is scored against the increment from the
*previous horizon*, not from the anchor.

| | n | central bias | relMAE | relWIS | cov50 (nom. 0.50) | cov90 (nom. 0.90) |
|---|---|---|---|---|---|---|
| cases / new | 58 | −0.0088 | 0.1889 | 0.1491 | 0.66 | 0.93 |
| cases / cumulative | 58 | −0.0088 | 0.0421 | 0.0337 | 0.53 | 0.83 |
| deaths / new | 58 | +0.0033 | 0.2137 | 0.1620 | 0.53 | 0.95 |
| deaths / cumulative | 58 | −0.0108 | 0.0516 | 0.0411 | 0.53 | 0.83 |

By horizon (`new`): bias −0.053 / −0.024 / +0.016 / +0.037 (cases) and −0.032 / −0.021 / +0.029 /
+0.047 (deaths) at +1 / +2 / +3 / +4; cov90 0.81 / 0.93 / 1.00 / 1.00 (cases).

Reading: the procedure is **near-unbiased overall**, under-calling slightly at `+1` and
over-calling slightly at `+4` — the signature of a period containing both a decline and a
re-acceleration. 50% coverage runs high for cases (0.66) and near nominal for deaths (0.53);
90% coverage is 0.93–0.95 for `new`. Cumulative 90% coverage is 0.83, i.e. mildly under-covering,
and with 16 overlapping origins it is the weakest number in the table. `+1` cov90 of 0.81 is 3 of
16 origins outside the band, which is within binomial noise of 0.90 (P(X ≥ 3) ≈ 0.21).

**Width parameters were confirmed, and a proposed widening was rejected** (PART C and sweep
PART W2). Over the grid `GROWTH_SD` ∈ {0.0160, 0.0180, 0.0200, 0.0240} with `WIN_SHOCK_SD` 0.125,
cases cov50 runs 0.60 / 0.64 / 0.66 / 0.67 and cov90 0.90 / 0.93 / 0.93 / 0.93, with relWIS flat to
within 3%: the intervals are already **wider than nominal**, not narrower, so the proposal to raise
`GROWTH_SD` to 0.0200 (on the grounds that the six window fits' sd rose from 0.0072 to 0.0100/day)
was dropped and 0.0180 kept. `LEVEL_LOGSD` over 0.060–0.080 moves cases cov50 only 0.62 → 0.64, so
the small rise to 0.075 is free. `WIN_SHOCK_SD` over 0.100–0.150 moves cases cov50 0.62 → 0.66.

**Level weights** (PART D / D2, cases/new). Equal-5 is kept:

| level set | all relWIS | all bias | plateau relWIS | plateau bias | plateau cov50 |
|---|---|---|---|---|---|
| **equal5 7/10/14/21/28 (shipped)** | **0.1489** | **−0.0079** | **0.1119** | **+0.0121** | **0.70** |
| equal4 7/10/14/21 | 0.1525 | −0.0059 | 0.1148 | +0.0073 | 0.67 |
| long-lean 14:.3/21:.3/28:.4 | 0.1403 | −0.0090 | 0.1071 | +0.0215 | 0.80 |
| equal6 (+42 d) | 0.1450 | −0.0128 | 0.1112 | +0.0198 | 0.73 |
| 7-heavy .40/.25/.20/.15 | 0.1583 | −0.0068 | — | — | — |
| pure 7 d | 0.1783 | −0.0043 | — | — | — |

The long-lean set has the best relWIS (−5.8%) but the worst plateau bias (+0.0215, nearly double)
and the worst plateau coverage (0.80 against 0.50 nominal); equal4 has the best plateau bias but
worse relWIS. **The backtest cannot separate them**, and at this anchor the choice is not neutral —
long-lean drops the 7- and 10-day windows and so would raise the answer 1.8% by simply ignoring the
softest fortnight. Changing the incumbent in the direction that happens to flatter the forecast, on
evidence that is a wash, is not a change worth making; equal5 is kept.

**Ratio weights** (PART R / R2, deaths/new): the straddle gives all-origin bias +0.0040 and plateau
+0.0268; the short set +0.0165 / +0.0179; the long set −0.0017 / +0.0365. The short sets have
~2% better relWIS, the straddle better all-origin bias. At this anchor every set lands ρ within
0.4% of 0.4993 (§7.2), so the choice is immaterial and the incumbent stands.

---

## 9. Key assumptions, and where the data are thin

1. **The series is the truth about reported counts.** No under-ascertainment correction is applied;
   that is a different task. ECDC states the DRC data are "under continuous review and
   harmonisation" and that the outbreak is likely larger than reported — that affects what the
   counts *mean*, not what they will *print*.
2. **No revisions of reported values — but blanks are backfilled.** Verified across 15 prior rounds
   (§4.3). The one new fact this round is that 2026-10-30's deaths cell, blank a week ago, now
   carries 5 058. If a *reported* value ever changed, the anchor would move and everything would
   shift with it.
3. **The anchor is independently corroborated for the first time.** ECDC's 2026-11-09 update
   (data cut-off 2026-11-07) gives 10 920 / 5 323, exactly the in-repo anchor, and six earlier
   cut-offs match row for row. Last round's equivalent caveat — that the final days rested on the
   in-repo source alone — does not apply.
4. **The single largest judgment is how much of the softening to extrapolate** (§4.2, §5.2, §5.3).
   64% of the fitted slope rests on 2026-11-07's +42 cases; the step test is insignificant at
   φ ≈ 3; a −10% week happens 6 times in 24. The round keeps 35% of the fitted trend. If the
   softening is real and continues at the raw fitted rate, the `+4` case median is ~14% high; if
   2026-11-07 was a one-off reporting dip and the curve is still flat, it is ~9% low. Both of those
   paths sit comfortably inside the published 90% interval (231–844 at `+4`), which is exactly what
   that width is for.
5. **The deaths/cases ratio oscillates rather than trends.** Last round made this call at the peak
   and the data have since confirmed it (§3.1, §4.4). The structure behind it — a near-constant
   deaths share of new cases, with the recent rise in the unresolved pool traced to recoveries
   reporting — is checked three ways. If instead the ratio is genuinely ramping, the deaths medians
   are ~0.8% low at `+1` and ~3.7% low at `+4`; `RHO_SLOPE_SD = 0.022`/week is sized to keep that
   case inside the bands.
6. **`+4` is 29 days out, beyond the 21 days the published rolling-origin evaluation recommends as
   the longest routine operational horizon, and beyond the 28 days it evaluated at all.** The `+4`
   row is the weakest in the file; its 90% interval for new cases spans 231–844, a factor of 3.7,
   which is the honest width at that range.
7. **The `+1` bridging window is 8 days, not 7, and contains two Sundays.** Mechanically this is
   the single largest reason `+1` has the highest median of the four (519 against 439–447). The
   two-Sunday question was asked and answered: there is no statistically detectable weekday signal
   in either metric (spread sd below per-cell sampling se), so `+1` is treated as 8/7 of a week
   plus a quarter of an effect smaller than its own standard error, worth +0.6%.
8. **The national curve is a composition, not a steady state.** The footprint grew from 66 to 67
   health zones this week, with a new zone on the CAR border, and contact-tracing coverage fell
   from 87.1% to 84.0%. Those are not the signatures of a controlled epidemic, and they are the
   main reason the upper tail is kept fat. The round does **not** read the soft week as the start
   of control.
9. **Where the data were too thin to be defensible:** the province-level decomposition (the
   week-44 UKHSA edition publishes no province totals, so last round's Ituri/North-Kivu split
   could not be updated and is not used this round); the death lag (the pooled ratio is flat across
   lags 0–14 days, so 1 day is a convention, not an estimate); the weekday profile (spread below
   sampling error — shrunk, not used); `RHO_EPS_SD` (not separately identified from the NegBin
   counting noise — set so their combination matches the measured 0.059–0.081); and the
   bulk-reclassification parameters (one usable event in the record, so the median size and log-sd
   are priors, not estimates — the whole term is worth ≤0.3% of the `+4` cumulative median either
   way).

---

## 10. Self-check (`numbers_validate_2026-11-10.py` — **1 129 checks, 0 failures**)

The validator re-derives the anchor and the four horizons from the series itself, not from the
model module, and then tests:

- **LF line endings** (no CR bytes); header matches the specification string **exactly**; 17 lines;
  **16 data rows**; the full `metric × type × horizon` grid present exactly once each;
- `forecast_date` = 2026-11-10, `anchor_date` = 2026-11-07, `country` = DRC on every row;
  re-derived anchors **10 920 / 5 323**; re-derived `days_from_anchor` = [8, 15, 22, 29];
  re-derived horizon dates 2026-11-15 / -11-22 / -11-29 / -12-06;
- every value a **non-negative integer**; all 19 quantiles **ascending** in every row
  (`lo90 ≤ lo80 ≤ … ≤ median ≤ … ≤ hi90`);
- `+1` cumulative = anchor + `+1` new **at every one of the 19 quantiles**, both metrics;
- cumulative **≥ anchor** and **non-decreasing across horizons** at every quantile;
- `+4` cumulative median close to anchor + Σ(new medians) but **not equal** to it (+28 cases,
  +15 deaths) — confirming quantiles were accumulated per path, not added;
- empirical reality check: all four recent observed weeks, scaled to the 8-day `+1` window
  (cases 518 / 575 / 582 / 545; deaths 251 / 299 / 320 / 257), fall inside the `+1` 90% interval
  for both metrics, and the `+1` median is within 25% of the latest scaled week (1.003× for cases,
  1.038× for deaths);
- interval widths non-decreasing with horizon, for `new` over `+2..+4` and for `cumulative` over
  `+1..+4`.

Exit status 0. The generator is deterministic and reproduces the CSV byte-for-byte on re-run.
