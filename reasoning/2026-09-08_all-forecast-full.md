# 2026 Bundibugyo EVD outbreak (DR Congo + Uganda) — complete forecast set

**`forecast_date` 2026-09-08 · `anchor_date` 2026-09-05 · one shared frame across all five CSVs**

## 0. Headline

**The decline has stopped.** The two-week fall the last round measured and forecast forward
(−8.7%/week measured, −5.1%/week published) bottomed out on 2026-08-28 at a trailing-7-day total of
**487 confirmed cases** and has since risen to **563** (2026-09-05) — a **+15.6%** rebound off the
trough. On the Sunday reporting grid the weekly series now reads **640 (08-16) → 563 (08-23) →
516 (08-30) → ≈572 (09-06)**, so the third post-peak week turned back up.

Two things stop this being read as a resurgence:

1. **The suspected-cases-in-isolation stock did not rise with it** (789.9 → 812.5 across those two
   weeks, +2.9%, against confirmations +10.9%; on the anchor-trailing windows the stock actually
   *fell* 1.1% against confirmations +15.6%). A genuine rise in incidence raises both, because more
   sick people present. Confirmations outrunning a flat suspect stock is confirmation **throughput**.
2. **Deaths did not follow.** On matched days of the week (Wed–Sat), cases went **+7.9%** while
   deaths went **−18.6%**; the same-week reported death:case ratio fell **0.523 → 0.456**. There is
   no licensed therapeutic or vaccine for Bundibugyo virus (CEPI, source 1), so BDBV lethality
   cannot have fallen in a week. The divergence is ascertainment and reporting delay, not biology.

So the central path is set **essentially flat** — weekly-equivalent **567 → 577 → 580 → 579 → 576**,
an average **+0.36%/week** — against a measured ensemble ĝ = **+2.45%/week**. The hedge to
+1.00%/week is not arbitrary: every defensible delay-corrected read of the rise lands in
**[−0.58%, +1.09%]/week** (§3.6), and +1.00% sits at the *top* of that bracket.

`plateau` is the modal single regime at +2/+3/+4, and `reacceleration` (0.25–0.27) and `peak_decline`
(0.18–0.26) carry near-equal mass — the honest shape for an epidemic sitting at Rt ≈ 1.05.

---

## 1. Sources

### 1.1 Outbreak data — in-repo only (every outbreak figure below traces to these files)

| file | what is taken from it |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC daily cumulative confirmed cases / confirmed deaths / recovered / suspects-in-isolation, 2026-05-14 … **2026-09-05** (106 case rows, 106 death rows, 90 recovery rows) |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance: which days come from the maintained per-indicator GitHub CSVs vs the INSP PDF-grid fallback; `latest_date`/`latest_value` per indicator; `insp_gap_fallbacks`; `github_parser_conflicts` |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new / cumulative confirmed cases, 2026-05-15 … 2026-07-28 (66 rows) |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda dashboard snapshot (deaths, recoveries, contacts, admissions, imported vs local, testing, screening) at 2026-07-21 and 2026-07-28 |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | `dashboard_as_of_date` 2026-07-28, `dashboard_updated_relative` "Updated 42 days ago" |
| `data/processed/outdated_INSP_reports.csv` | superseded-sitrep audit (3 rows; none touches the recent window) |

No figure in this document or in the five CSVs comes from the web or from memory.

**Scripts (all reproducible, seed 20260908):**

* `scripts/all_forecast_evidence_all_2026-09-08.py` — provenance screen, monotonicity, de-spiking,
  weekly aggregation, growth fits, CFR diagnostics, truncation geometry, Uganda, Jeffreys exposures.
  Writes `scripts/_evidence_2026-09-08.json`.
* `scripts/delay_vs_incidence_decomposition_2026-09-08.py` — the §3.6 decomposition, including its
  **negative** result (the point attribution is not identified).
* `scripts/all_forecast_full_all_2026-09-08.py` — one 200,000-draw Monte Carlo feeding numbers,
  turning points, spillover and Uganda, plus the comonotone reporting-rate posterior feeding
  underreporting and late reporting. Writes all five CSVs and `scripts/_forecast_2026-09-08.json`.
* `scripts/all_forecast_validate_all_2026-09-08.py` — 789 assertions; **789 passed, 0 failures**.

### 1.2 Method & parameter sources from the web (all re-accessed 2026-09-08)

1. **BDBV virulence and the absence of countermeasures** — CEPI, *Ebola Bundibugyo*,
   https://cepi.net/ebola-bundibugyo (fetched 2026-09-08, verbatim): *"Previous Bundibugyo outbreaks
   in 2007 and 2012 have had case fatality rates of 30 percent and 50 percent respectively"*;
   *"There are no licensed vaccines for Bundibugyo virus."* → the historical CFR band **0.30–0.50**
   used in §4/§6, external confirmation of the brief's no-pharmaceutical-decline assumption, and the
   load-bearing premise of §0 point 2 (lethality cannot fall in a week, so a falling reported
   death:case ratio is an ascertainment signal).
2. **Sub-epidemic / stable-incidence dynamics — the shape this round is forecasting** — Chowell,
   Tariq & Hyman, *A novel sub-epidemic modeling framework for short-term forecasting epidemic
   waves*, BMC Medicine 2019, https://pmc.ncbi.nlm.nih.gov/articles/PMC6704534/ /
   https://pubmed.ncbi.nlm.nih.gov/31438953/ (fetched 2026-09-08, verbatim): the framework supports
   *"a diversity of epidemic trajectories including stable incidence patterns with sustained or
   damped oscillations"*; applied to the **first 28 weeks of the DRC Ebola epidemic** it found
   **4 sub-epidemics** of stable size **≈250 cases** each with the decline parameter *q* estimated
   *"very low, indicating minimal decline between successive waves"*, i.e. *"a stable incidence
   pattern"*; it beat the logistic and Richards growth models on mean interval score and 95% coverage
   *at all horizons*, and for SARS *"successfully predicted the second surge, which simpler models
   could not forecast"*. → **the primary methodological input this round.** A mid-outbreak DRC-EVD
   epidemic that stalls at a stable level rather than declining monotonically is the *documented
   default*, not an anomaly. It is why the forward path is flat rather than either extrapolating the
   uptick or resuming the decline, and why `plateau` is modal in §5.
3. **Resurgence after an apparent turn, and the limits of models** — *Multi-model forecasts of the
   ongoing Ebola epidemic in the Democratic Republic of Congo, March–October 2019*, J R Soc
   Interface, https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568/ (fetched 2026-09-08, verbatim):
   *"The multiple Ebola resurgences associated with these instabilities have resulted in a multimodal
   incidence pattern"*; *"In February 2019, a sharp increase in cases and transmission was observed,
   coinciding with deteriorating security"*; *"None of the models employed here would have
   anticipated the 2019 disease resurgence, but, when applied from the start of the resurgence, they
   can be used to forecast the following trajectory in real time"*; *"While longer term predictions
   may not be feasible, short-term predictions like those presented assist public health workers
   with decisions regarding targeted interventions, resource allocation, and preparation"*;
   *"The trajectory continues on a sustained oscillating pattern through the next phase, oscillating
   II"*. → the warrant for keeping `reacceleration` at 0.25–0.27 rather than treating the uptick as
   noise, **and** for not extrapolating it (a resurgence is unforecastable ex ante; once started it
   is trackable).
4. **Real-time EVD forecasting: calibration horizon and the direction of the typical error** —
   *Assessing the performance of real-time epidemic forecasts: a case study of Ebola in the Western
   Area region of Sierra Leone, 2014-15*, https://pmc.ncbi.nlm.nih.gov/articles/PMC6386417/
   (fetched 2026-09-08, verbatim): during the declining phase the semi-mechanistic model *"tended to
   overestimate the predicted number of cases"*, with the best-calibrated variant showing **12% bias
   at 1 week ahead, 20% at 2 weeks, 30% at 3 weeks**, attributed to failure to capture the
   *"observed decrease"*; calibration was acceptable at 1 week (p = 0.26) and 2 weeks (p = 0.14) but
   *"some evidence that it was miscalibrated"* at 3 weeks (p = 0.03). → why the 90% bands widen
   sharply beyond +2 and why the ensemble deliberately keeps long-window estimators at low weight.
5. **Short-term EVD forecasting model choice** — *The RAPIDD ebola forecasting challenge: Synthesis
   and lessons learnt*, Epidemics,
   https://www.sciencedirect.com/science/article/pii/S1755436517301275 /
   https://pubmed.ncbi.nlm.nih.gov/28958414/ (confirmed via search index 2026-09-08, verbatim):
   *"There was no relationship between model complexity and prediction accuracy; however, the top
   performing models for short-term weekly incidence were reactive models with few parameters,
   fitted to a short and recent part of the outbreak"*; *"Ensemble predictions based on a Bayesian
   average of the 8 participating models outperformed any individual model"*. → justifies the simple
   AR(1)-on-log-growth reactive model and the **ensemble** of trailing-window growth estimators
   (§3.5) rather than any single fit.
6. **EVD epidemiological parameters** — *Ebola virus disease mathematical models and epidemiological
   parameters: a systematic review*, Lancet Infect Dis 2024,
   https://www.thelancet.com/article/S1473-3099(24)00374-8/abstract /
   https://pubmed.ncbi.nlm.nih.gov/39127058/ (1,280 parameters, 295 models, 522 papers; confirmed
   2026-09-08, verbatim): *"Random-effect estimates were 15·4 days (95% CI 13·2–17·5) for the serial
   interval, 8·5 days (7·7–9·2) for the incubation period, 9·3 days (8·5–10·1) for the
   symptom-onset-to-death delay, and 13·0 days (10·4–15·7) for symptom-onset-to-recovery"*; basic
   and effective reproduction numbers *"highly variable, likely reflecting spatiotemporal
   variability in interventions"*. Used for (a) the Wallinga–Lipsitch Rt proxy, (b) the case→death
   lag in §4, (c) the one-generation shift in the local-transmission kernel in §8.
7. **Generation-time SD and the outcome-based CFR benchmark** — WHO Ebola Response Team, *NEJM* 2014,
   https://www.nejm.org/doi/full/10.1056/NEJMoa1411100 : West Africa mean generation time
   **15.3 ± 9.3 d**; CFR **70.8% (95% CI 69–73)** among cases with a definitive outcome. GT SD 9.3 d
   gives the gamma shape used in the Rt proxy.
8. **Sub-exponential growth / two-sided damping** — Viboud, Simonsen & Chowell, *A generalized-growth
   model to characterize the early ascending phase of infectious disease outbreaks*, Epidemics 2016,
   https://arxiv.org/abs/1512.01389 : West African Ebola districts *"(mean p=0.59, range:
   0.14-0.97)"*; mechanisms are *"heterogeneity in contact structures or risk groups, reactive
   behavior changes, or the early onset of interventions strategies"*. → damping applies in **both**
   directions; part of why the measured +2.45% is not compounded forward.
9. **Right-truncation biases recent trends, and biases them downward** — *Increasing situational
   awareness through nowcasting of the reproduction number*, Frontiers in Public Health 2024,
   https://www.frontiersin.org/journals/public-health/articles/10.3389/fpubh.2024.1430920/full
   (fetched 2026-09-08, verbatim): *"the right-truncation of incidence curves makes the following two
   questions of critical importance"*; the surveillance system studied *"took about 6 days (median
   over the study period; 95% quantile: 5–8 days) from symptom onset to record at least 50% of all
   cases, and about 13 days (95% quantile: 7–17 days) to record at least 90%"*; *"data relative to
   these dates will consolidate only in successive updates of the surveillance system. This
   eventually limits the ability of public health officers to promptly assess the current
   situation"*. → the delay-**shape** benchmark used in §7 (50% by ~6 d, 90% by ~13 d).
10. **Right-truncation / nowcasting formalism** — *Nowcast-It: A Practical Toolbox for Real-Time
    Adjustment of Reporting Delays in Epidemic Surveillance*, Viruses 2025,
    https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/ (confirmed 2026-09-08, verbatim): a
    *"frequentist approach rooted in survival analysis and actuarial science that estimates reporting
    delay-adjusted incidence using reverse-time hazard methods and allows for non-stationary delay
    distributions by specifying a moving-window for delay probability estimation"*, employing
    *"a closed-form, reverse-time hazard formulation and a simple moving-window parameter"*. §7 is
    that construction in closed form.
11. **Underreporting magnitude in an African EVD epidemic** — Dalziel et al., *Unreported cases in
    the 2014-2016 Ebola epidemic*, PLOS NTD 2018, https://pmc.ncbi.nlm.nih.gov/articles/PMC5806896/
    (fetched 2026-09-08, verbatim): *"Midline estimated reporting rate in Western Area Urban on
    Oct 20, 2014 was 0.68 (credible interval: {0.45, 0.73})"*, rising to *"0.96 (credible interval:
    {0.93,0.98})"* by 5 Jan 2015; same-date estimates elsewhere *"0.55, 0.27 and 0.33, for Western
    Area Rural, Bombali, and Bo respectively"*; *"reporting rates increased over the course of the
    epidemic in all districts in the data, so that by March 30, 2015, reporting rates in all
    districts were estimated to be at or above"* 0.83. Primary external calibration for §6, and the
    increasing-over-time finding supports revising ρ up in a response that has caught up.
12. **Outcome ascertainment is itself incomplete** — *Clin Infect Dis* 2020,
    https://academic.oup.com/cid/article/70/12/2476/5536742 : in West Africa **44% of survival
    outcomes were unreported**; adjusted CFR 82.8% (95% CI 45.6–85.6). → why this outbreak's
    resolved-outcome CFR of 0.672 cannot be read at face value in either direction.
13. **Historical analogue for magnitude and cross-border export** — North Kivu/Ituri 2018–20, CDC
    MMWR, https://www.cdc.gov/mmwr/volumes/68/wr/mm6850a3.htm (fetched 2026-09-08, verbatim):
    *"As of November 17, 2019, a total of 3,296 Ebola cases and 2,196 (67%) deaths were reported"*;
    exported to exactly **one** country (Uganda), three cases, all fatal, no onward Ugandan
    transmission after June 2019. Base rate for §8. The present outbreak is already **2.00× larger
    in cases** than North Kivu's 16-month total (6,604 vs 3,296), which is why §4 imports North
    Kivu's *structure* but none of its absolute magnitudes.
14. **Cross-border risk structure** — *Cross border population movements across three East African
    states*, PLOS Global Public Health,
    https://journals.plos.org/globalpublichealth/article?id=10.1371%2Fjournal.pgph.0002983
    (fetched 2026-09-08, verbatim): *"on average, 5000 persons pass through porous borders per market
    day, and around 2000 persons on non-market days for casual work"*; *"Unofficial PoEs were
    preferred because they had less or no restrictions: like absence of health screening, immigration
    check points"*; *"Previous studies have highlighted how the use of unofficial points of entry led
    to the spread of EVD in the West Africa EVD outbreak"*. → structural basis for the corridor
    weights `w_i` in §8.

---

## 2. Shared frame (identical in every CSV that carries the field)

### 2.1 Dates

* `forecast_date` = **2026-09-08** (Tuesday, from run context).
* `anchor_date` = **2026-09-05** (Saturday) — the latest date on which **both** confirmed cases and
  confirmed deaths come **directly from the maintained per-indicator GitHub CSVs**, with no repair
  of any kind. The metadata records `latest_date: 2026-09-05` with `latest_value` **6604 / 3175 /
  1548** for cases / deaths / recovered and `downloaded_this_run: true` for each. One anchor date is
  used for every CSV.
* **Week-ending is Sunday — verified in the evidence script**: 2026-09-06, 09-13, 09-20, 09-27 and
  10-04 are all Sundays. DRC reports daily; I aggregate to Sunday week-endings (WHO/AFRO convention).
* Horizons = the next four Sunday week-endings **on/after** `forecast_date`:

  | horizon | `horizon_date` | `days_from_anchor` | block covered | block length |
  |---|---|---|---|---|
  | `+1` | **2026-09-13** | **8** | 2026-09-06 … 09-13 | **8 days** |
  | `+2` | **2026-09-20** | **15** | 2026-09-14 … 09-20 | 7 days |
  | `+3` | **2026-09-27** | **22** | 2026-09-21 … 09-27 | 7 days |
  | `+4` | **2026-10-04** | **29** | 2026-09-28 … 10-04 | 7 days |

  `+0` ≡ `anchor_date`, so cumulative = anchor + running sum of increments.
* **The `+1` increment spans 8 days, not 7** — forced by the requirement that the increments tile
  `[anchor_date, +4]`. It matters when reading the CSV: the `+1` new-case median of **659 is 577 on a
  7-day-equivalent basis**. All weekly-equivalents are printed in §4.
* `current_week_ending` (late reporting) = **2026-09-06** — the most recent reporting week
  (2026-08-31 … 09-06) has ended as of `forecast_date`, and the anchor sits **one day inside it**
  (per-onset-day ages 5, 4, 3, 2, 1, 0, 0; mean cohort age **2.14 days**, §7).

### 2.2 Affected countries

**DRC and Uganda.**

* **DRC**: active transmission, now **plateaued**. 80.43 confirmed cases/day over the seven clean
  days 2026-08-30…09-05 against 75.29/day over the matching seven days of the previous week (ratio
  1.068), itself down from 81.29/day (0.926) and 93.00/day (0.874) in the two weeks before that.
  The trough was 2026-08-28.
* **Uganda**: chain **contained but not formally closed**. Last new confirmed case **2026-06-21**
  (**79 days** before `forecast_date`, 76 before the anchor), 37 consecutive *observed* zero
  reporting days to 2026-07-28, **0** active contacts under follow-up, **0** current admissions, all
  20 cases resolved (18 recoveries + 2 deaths), 821 of 831 listed contacts completed 21-day
  follow-up, 594 of 604 alerts verified, 5,465 travellers screened, 3,525 persons tested. The 42-day
  WHO threshold measured from the last case report was passed on ~2026-08-02, but the repo contains
  no end-of-outbreak declaration, so under the brief's "contained-but-not-closed still counts" rule
  Uganda stays in the affected set. The residual risk mechanism is almost entirely **fresh
  importation from DRC**.
* No medevac-only country qualifies.

### 2.3 Anchors

| country | metric | anchor value | source |
|---|---|---|---|
| DRC | cases | **6,604** | `DRC_numerical_data_daily.csv`, 2026-09-05 — maintained GitHub CSV, no repair |
| DRC | deaths | **3,175** | same row, same provenance |
| Uganda | cases | **20** | `numerical_data_uganda_cases.csv`, 2026-07-28, carried forward 39 d |
| Uganda | deaths | **2** | `numerical_data_uganda_numerical_values.csv`, 2026-07-28, carried forward |

Carrying Uganda forward to 2026-09-05 is required to keep one `anchor_date` across all five CSVs and
is justified by 37 consecutive observed zero days, 0 active contacts and 0 admissions. It is
nonetheless an *assumption*, and it is priced twice: the Uganda importation hazard in §4 is set from
the **midpoint** of the full-elapsed and observed-only Jeffreys estimates, and Uganda's reporting
rate in §6 is nudged **down again** (0.829 → 0.822) because the dashboard staleness has grown
35 d → **42 d**.

Neighbour set = (DRC ∪ Uganda land borders) minus the affected set: **Republic of the Congo, Central
African Republic, South Sudan, Rwanda, Burundi, Tanzania, Zambia, Angola, Kenya** (9). Unchanged,
because the affected set is unchanged.

Intervals throughout: 50% = 25th/75th, 90% = 5th/95th, ascending everywhere.

### 2.4 Scoring the 2026-09-01 prior — and the correction it forces

The prior's `+1` horizon was 2026-09-06 over the 9-day block 2026-08-29 … 09-06. Eight of those nine
days are now directly observed; the 09-06 Sunday is day-of-week-projected using the last three
Sundays' factors (0.831, 0.870, 0.800 → mean 0.834 for cases; 1.011, 0.881, 1.011 → 0.968 for deaths).

| quantity | prior median [50%] (90%) | observed | verdict |
|---|---|---|---|
| DRC cumulative confirmed cases @ +1 | 6,590 [6,472–6,734] (6,337–7,017) | **6,672** | inside 50%, **+1.2%** |
| DRC new confirmed cases, 9-d block | 645 [527–789] (392–1,072) | **727** | inside 50%, **+12.7%** |
| DRC cumulative confirmed deaths @ +1 | 3,204 [3,142–3,282] (3,071–3,439) | **3,211** | inside 50%, **+0.2%** |
| DRC new confirmed deaths, 9-d block | 342 [280–420] (209–577) | **349** | inside 50%, **+2.1%** |
| prior's regime call at +1 | continued_trend 0.35 (a ∈ [0.8725, 0.9547)); plateau 0.28; **reacceleration 0.11** | realised a₁ = (572.2/517)^(7/9) = **1.0821** → the prior's **reacceleration** band | landed in the prior's **smallest** branch |

**Diagnosis — and it is the opposite failure to the previous three rounds.** The prior's *level*
forecasts were good: all four landed inside the 50% interval, deaths to within 2.1%. That is what
three rounds of over-forecasting, then one deliberate correction, bought. But its *regime* call was
wrong, and wrong in a specific way: it committed **0.61** to "the level at +1 is materially below
now" on the strength of two declining weeks, and gave only **0.11** to a rebound — which is what
happened. Against the prior's own anchor level of 487 (the actual trailing-7 at 08-28) the realised
a₁ was **1.1336**, deeper into the same branch.

The lesson is not "hedge up" or "hedge down" — it is that **directional regime mass read off two or
three weeks of a mid-outbreak EVD epidemic is not earned**. Source 2 says so directly: DRC-EVD
mid-outbreak dynamics are *"stable incidence patterns with sustained or damped oscillations"* with a
decline parameter *"very low, indicating minimal decline between successive waves"*. Source 3 says a
resurgence *"would not have been anticipated"* by any of seven models. Five material revisions
follow, each documented at its point of use:

1. **Growth read: 0.9127/week → 1.02451/week** (§3.5). Rt proxy 0.812 → **1.054**; the epidemic sits
   essentially at threshold. The published median weekly-equivalent path goes from −5.1%/week to
   **+0.36%/week**.
2. **The regime taxonomy is re-cut on a principled rule** (§5), because the current regime is itself
   near-flat and `continued_trend` would otherwise collide with `plateau`. Bands are now **two equal
   halves of 0.055 in log** — half the empirical weekly log-ratio volatility (sd 0.1103 over the last
   five weeks) either side of the rising/flat split at ln(1.010). Consequence: `plateau` becomes
   modal at +2/+3/+4 (0.27–0.28) and `reacceleration` rises 0.11–0.13 → **0.25–0.27**, while
   `peak_decline` holds 0.18–0.26. **No directional call is made.**
3. **Underreporting revised UP again** for DRC (cases 0.642 → **0.658**, deaths 0.717 → **0.728**),
   on a *narrower* basis than last round because the lagged death:case ratios did **not** fall this
   week (§6). The revision now rests on throughput and pipeline quality, not on the CFR ratio.
4. **Late reporting: `unreported_this_week` DOWN sharply** (DRC cases 0.969 → **0.942**, deaths
   0.915 → **0.868**) for two separate, quantified reasons: the cohort is *older* at the anchor (mean
   age 2.14 d vs 1.43 d) and the case-side laboratory queue *shortened* (Q 11.12 → 10.11 d, so
   μ 11.34 → **10.6 d**). Deaths move the other way (μ 7.6 → **7.9 d**) because the death stream
   shows a fresh, unexplained slowdown (§7).
5. **Spillover essentially unchanged** (ANY imported by +4: 0.1809 → **0.1807**, −0.1%) — a near-exact
   cancellation, fully decomposed in §8: exportation pressure ΔE₄ rose **+12.0%** (2.097 → 2.347
   thousand cases, because the DRC path is no longer declining) while the Jeffreys hazard constant
   fell **−11.1%** (c_ref 0.02502 → **0.02224**, one more zero week banked across nine neighbours).
   The two cancel to 4 decimal places.

**The data pipeline improved sharply, and that is itself a finding.** Last round five of the last ten
days were PDF-grid fallbacks and one (08-30) needed a three-constraint brute-force label repair. The
upstream feed has now repaired all of them at source: `insp_gap_fallbacks` carries correctly-labelled
cases *and* deaths for 08-16, 08-18, 08-21, 08-23, 08-27 and 08-29; 08-30 and everything after comes
from the maintained GitHub CSVs. **No repair is applied by this round's code.** The prior round's
hand-repair is retrospectively vindicated to the digit: it inferred 08-30 cases = 6,100 (upstream now
says 6,100) and completed 08-30 deaths to 2,950 by extending 2,911 at 39.2/day (upstream now says
**2,950** exactly).

---

## 3. Epidemiological read of the data

### 3.1 Data-quality screen — clean, for the first time in five rounds

| check | result |
|---|---|
| cumulative cases monotone | 106 observations, **0 violations** |
| cumulative deaths monotone | 106 observations, **0 violations** |
| cumulative recovered monotone | 90 observations, **0 violations** |
| hard constraint `deaths + recovered ≤ cases` | **never violated** |
| calendar days with no row | 2026-05-15, 05-16, 06-12, 06-26, 06-28, 07-16, 07-28, 07-29 (all ≥ 38 d old) |
| rows present but cases/deaths missing | **2026-08-05 only** (the sitrep-outage day) |
| consecutive directly-observed daily increments ending at the anchor | **31** (2026-08-06 → 09-05), gap-free from 08-07 |
| label repair applied this round | **none needed** |

The recent window is therefore the cleanest of the whole outbreak: every growth estimator below runs
on directly observed, day-of-week-balanced data with **no interpolation and no repair**.

**Retired diagnostics.** `national_cumulative_suspected_cases` (frozen at 270 since 2026-08-04),
`national_cumulative_suspected_deaths` (frozen since 2026-07-11) and
`national_suspected_cases_under_investigation` (frozen at 13,393 since 2026-08-04) all stopped
updating and stay retired. The **isolation stock** updates daily to the anchor and is used instead —
it is the load-bearing independent signal in §0 and §3.6.

**Two batch days are de-spiked, both far from the anchor.** The automated screen (increment > 3× the
7-day centred median of neighbouring increments) finds exactly two: **2026-05-28** (+85 cases vs
median 19; excess +66, no death excess — the early ramp) and **2026-07-22** (+369 cases vs median 79,
+236 deaths; excess **+290 cases / +196 deaths**, implied batch CFR 236/369 = **0.640** — a
retrospective reclassification of community deaths, not a transmission event). All growth estimation
uses the de-spiked series. The 07-22 batch also calibrates the forward backlog term: 290 cases and
196 deaths over the 16.29 outbreak weeks to the anchor ⇒ **17.8 cases/week** and **12.0 deaths/week**
of *historic* backlog.

### 3.2 De-spiked weekly series (week ending Sunday) — the headline finding

| week ending | new confirmed cases | wk/wk | new confirmed deaths | wk/wk | deaths ÷ same-week cases |
|---|---|---|---|---|---|
| 2026-07-05 | 320.5 | 1.254 | 141.5 | 1.258 | 0.441 |
| 2026-07-12 | 339.0 | 1.058 | 198.0 | 1.399 | 0.584 |
| 2026-07-19 | 460.0 | 1.357 | 248.0 | 1.253 | 0.539 |
| 2026-07-26 | 549.0 (raw 839) | 1.193 | 274.0 (raw 470) | 1.105 | 0.499 |
| 2026-08-02 | 540.0 | 0.984 | 270.0 | 0.985 | 0.500 |
| 2026-08-09 | 579.0 | 1.072 | 304.0 | 1.126 | 0.525 |
| 2026-08-16 | **640.0** | **1.105** | 367.0 | 1.207 | 0.573 |
| 2026-08-23 | 563.0 | 0.880 | 302.0 | 0.823 | 0.536 |
| 2026-08-30 | **516.0** | **0.917** | 270.0 | 0.894 | 0.523 |
| 2026-09-06 | **≈572.2** | **1.109** | **≈261.1** | **0.967** | **0.456** |

Every endpoint through 08-30 is now **directly observed** (no interpolation anywhere, unlike the last
three rounds). The w/e 09-06 row has **6 of 7 days observed** — cases 08-31…09-05 = 6,604 − 6,100 =
**504** over 6 days (84.0/day), deaths = 3,175 − 2,950 = **225** (37.5/day) — with only the 09-06
Sunday projected at the day-of-week factors above (+68.2 cases, +36.1 deaths).

**The peak was the week ending 2026-08-16 (640). Two weeks fell. The third turned back up.** And the
case and death streams have decoupled: cases +10.9%, deaths −3.3%.

### 3.3 The trough, and the rolling-7 turn

| date | rolling-7 cases | ratio vs 7 d earlier | rolling-7 deaths | D/C |
|---|---|---|---|---|
| 2026-08-16 | 640 | 1.105 | 367 | 0.573 |
| 2026-08-22 | 569 | 0.874 | 317 | 0.557 |
| 2026-08-25 | 505 | 0.787 | 268 | 0.531 |
| **2026-08-28** | **487** | **0.792** | 256 | 0.526 |
| 2026-08-30 | 516 | 0.917 | 270 | 0.523 |
| 2026-09-01 | 537 | 1.063 | 295 | 0.549 |
| 2026-09-03 | 573 | 1.174 | 271 | 0.473 |
| 2026-09-04 | 577 | 1.185 | 272 | 0.471 |
| **2026-09-05** | **563** | **1.068** | **264** | **0.469** |

The turn is not one spiky day: **nine consecutive rolling-7 values** rise off the trough, all built
from directly observed increments, and the statistic is day-of-week balanced by construction. The
matched day-of-week means confirm it independently — 93.00 → 81.29 → 75.29 → **80.43** cases/day over
the four 7-day blocks ending 08-15/08-22/08-29/09-05, on the *same* seven days of the week each time.

The death side did **not** turn: 52.14 → 45.29 → 38.43 → **37.71** deaths/day, i.e. ratios 0.869,
0.848, **0.981** — a decline that has flattened but not reversed. That decoupling is the round's
central diagnostic problem, and §3.6 addresses it.

### 3.4 Growth is estimated on the ROLLING 7-DAY TOTAL

Retained from last round because it is day-of-week balanced by construction: `S(t) = C(t) − C(t−7)`.
This round raw daily increments would also work (31 consecutive observed days), but the rolling-7
keeps the estimator comparable across rounds. Log-linear fits on `ln S(t)` ending at the anchor:

| window | cases (weekly ratio, 95% CI) | deaths |
|---|---|---|
| 10 d | **1.1399** [1.1038–1.1771] | 1.0233 [0.9528–1.0990] |
| 14 d | **1.0463** [0.9975–1.0975] | 0.9811 [0.9365–1.0278] |
| 21 d | **0.9383** [0.9025–0.9755] | 0.8992 [0.8702–0.9292] |
| 28 d | **0.9547** [0.9320–0.9778] | 0.9296 [0.9068–0.9529] |

The window dependence *is* the finding: the 10-day fit sees only the rebound (+14.0%/week), the
21-day fit averages the fall and the rebound (−6.2%/week). Neither is the current rate. The ensemble
resolves it.

### 3.5 Adopted current-regime estimate ĝ = 1.02451/week (Rt proxy 1.054)

An ensemble over trailing windows combined in logs (RAPIDD, source 5: a Bayesian average of simple
reactive models beats any single one):

```
0.14 x ln(1.06831) = +0.009251   # 1-week rolling-7 ratio 563/527
0.13 x ln(1.10853) = +0.013395   # weekly-Sunday 1-week ratio 572.2/516
0.13 x ln(0.99472) = -0.000688   # 2-week rolling-7 ratio (563/569)^(1/2)
0.10 x ln(0.98942) = -0.001064   # matched-dow 2-week 80.43/81.29 (no interp, no dow model)
0.10 x ln(1.04629) = +0.004525   # 14-day rolling-7 log-linear fit
0.09 x ln(1.13987) = +0.011782   # 10-day rolling-7 log-linear fit (newest, noisiest)
0.10 x ln(0.93828) = -0.006371   # 21-day rolling-7 log-linear fit
0.08 x ln(0.95470) = -0.003709   # 28-day rolling-7 log-linear fit
0.07 x ln(0.95279) = -0.003385   # 3-week ratio (563/651)^(1/3)
0.06 x ln(1.00797) = +0.000476   # weekly-Sunday 2-week (572.2/563)^(1/2)
                           sum = +0.024213  ->  g_hat = 1.02451/wk
```

The two 1-week estimators carry 0.27 combined (the rebound is real and recent); the 2-week
estimators carry 0.23 and pull to flat; the 3-/4-week estimators carry 0.25 and pull down, but are
capped because they average across the decline that has now ended. The 10-day fit is deliberately
held to 0.09 — it is the single estimator that would produce a growth forecast, and source 3 is
explicit that a resurgence read off its own first fortnight is not forecastable.

Wallinga–Lipsitch gamma proxy with the reviewed EVD generation time (mean 15.4 d, SD 9.3 d ⇒
k = 2.7421, θ = 5.6162 d): r = ln(1.02451)/7 = **+0.003459/day** ⇒ **Rt ≈ 1.054**, doubling time
ln(2)/0.003459 = 200 days. Rt has gone 1.229 (08-18) → 1.061 (08-25) → 0.812 (09-01) → **1.054**.
That round-to-round volatility is itself informative and is priced into σ(x₁).

Empirical volatility of the weekly log-ratios: **sd = 0.1102** over the last 5 weeks, **0.1412** over
the last 8. The simulation uses **σ(x₁) = 0.112** — the 5-week figure, and above last round's 0.100,
because a regime that has changed sign twice in four weeks is less predictable than one that has not.

Death-side ensemble under the identical weights would give a lower ĝ; the death path is not modelled
independently — it is a lagged blend of the *same* latent case path (§4), which is what makes the
death regime the case regime smoothed and guarantees the brief's "death ≤ case" constraint.

### 3.6 Is the rebound real? — direction yes, magnitude not identified

`scripts/delay_vs_incidence_decomposition_2026-09-08.py`.

**The delay-free evidence (no model, no algebra).**

| signal | reading |
|---|---|
| suspected-in-isolation stock, w/e 08-30 → w/e 09-06 | 789.86 → 812.50 (**+2.9%**) against confirmations **+10.9%** |
| same, anchor-trailing 7-day windows | 821.43 → 812.71 (**−1.1%**) against confirmations **+15.6%** |
| matched days of the week (Wed–Sat), cases | 328 → 354 (**+7.9%**) |
| matched days of the week (Wed–Sat), deaths | 167 → 136 (**−18.6%**) |
| same-week reported death:case ratio | 0.573 → 0.536 → 0.523 → **0.456** |
| confirmed cases with no recorded outcome | 29.54% (08-28) → **28.48%** (09-05); recoveries +221 |

A genuine rise in incidence raises the suspect stock *and* the confirmations, and — with a ~3-day
reported case→death lag in this data (§3.8) — raises deaths within the same window. Neither happened.
Because no BDBV therapeutic or vaccine exists (source 1), lethality cannot have fallen in one week,
so the falling death:case ratio is an ascertainment/delay effect. **Direction: a material part of the
case rise is throughput and ascertainment, not transmission.**

**The magnitude, however, is not identified — and this is reported as a negative result.** The
natural delay estimator μ = 3 + 0.75·Q with Q = (isolation stock)/(confirmations per day) carries the
case count in its own denominator, so a rising case count mechanically shortens the inferred delay,
which then "explains" the rise. Three equally defensible window choices:

| window pair | μ (d) | dμ/week | mechanical inflation (7−dμ)/7 | raw g | delay-corrected g |
|---|---|---|---|---|---|
| Sunday weeks 08-30 vs 09-06 | 11.04 → 10.45 | −0.678 | 1.0969 | 1.1089 | **1.0109** (+1.09%/wk) |
| anchor-trailing 08-28 vs 09-05 | 11.86 → 10.58 | −1.117 | 1.1596 | 1.1561 | **0.9970** (−0.30%/wk) |
| prior-round pair (L₀ = 517) vs 09-05 | 11.34 → 10.58 | −0.667 | 1.0953 | 1.0890 | **0.9942** (−0.58%/wk) |

**No point attribution is published anywhere in the forecast set.** But the *bracket* is robust and
informative: all three land in **[−0.58%, +1.09%]/week** — essentially flat — and every one lies
**below** the raw ensemble +2.45%/week. The adopted x₁ centre of **+1.00%/week sits at the top of
that bracket**, so the forecast hedges *upward* relative to the delay correction and does not
over-claim it.

**Honest counter, and why the forward path is not set flat or declining.** The isolation stock has
ranged 619…896 in fourteen days and may be **capacity-capped**; if beds are full the stock cannot
rise regardless of incidence, and a flat stock would then be no evidence at all. This is why x₁ stays
positive, why `reacceleration` keeps 0.25–0.27 and why the +1 90% case band runs 402–1,068.

### 3.7 Adopted latent current weekly level L₀ = 567/week (81.1/day)

```
0.28 x 563.0  # rolling-7 at the anchor (08-30..09-05), fully observed, dow-balanced
0.24 x 572.2  # w/e 09-06 (6 of 7 days observed, Sunday dow-projected)
0.16 x 576.6  # trailing 8 days 08-28 -> 09-05 scaled to 7 (659/8x7)
0.14 x 545.0  # trailing 14 days scaled to 7 ((6604-5514)/2) -- deliberate DOWN hedge
0.10 x 544.1  # mean of the last two Sunday weeks (516 + 572.2)/2 -- DOWN hedge
0.08 x 619.5  # last 4 days x 7/4 (newest, dow-unbalanced Wed-Sat) -- UP hedge, low weight
              -> 157.64 + 137.33 + 92.26 + 76.30 + 54.41 + 49.56 = 567.49  ->  L0 = 567
```

Death-side analogue under the same weights **D₀ = 263.3/week (37.6/day)**.

### 3.8 CFR diagnostics (all from the repo, anchor 2026-09-05)

| estimator | value | one week ago (08-28) |
|---|---|---|
| naive cumulative, 3175/6604 | **0.4808** | 0.4814 |
| lag-adjusted, deaths(t)/cases(t−5 d) = 3175/6186 | 0.5133 | 0.5124 |
| lag-adjusted, deaths(t)/cases(t−7 d) = 3175/6041 | **0.5256** | **0.5244** |
| lag-adjusted, deaths(t)/cases(t−10 d) = 3175/5794 | 0.5480 | 0.5495 |
| lag-adjusted, deaths(t)/cases(t−14 d) = 3175/5514 | 0.5758 | 0.5910 |
| resolved outcome, D/(D+R) = 3175/4723 | **0.6722** | 0.6832 |
| cases with no recorded outcome | 1881/6604 = **28.48%** | 29.54% |
| isolation slots per weekly case | **1.4435** | 1.5888 |
| weekly deaths ÷ same-week cases, last five weeks | 0.525, 0.573, 0.536, 0.523, **0.456** | — |

Unlike last round, the lagged ratios did **not** all fall: lag-5 and lag-7 rose marginally
(+0.0009, +0.0012) while lag-10 and lag-14 fell. **The CFR-ratio channel is therefore neutral this
round**, and the §6 revision rests on other evidence. The resolved-outcome CFR fell 0.683 → 0.672,
still near the WHO ERT's 70.8% (source 7) but with 28.5% of cases unresolved and *Clin Infect Dis*
2020's 44%-unreported-survival result (source 12) untrustworthy in either direction; it sits far
above the BDBV historical band 0.30–0.50 (source 1), which remains the main quantitative lever in §6.

**φ** (the coefficient in `deaths_week = φ·(0.60·cases_week + 0.40·cases_{week−1})`) solved from the
de-spiked weekly series:

| week ending | solve | value |
|---|---|---|
| 2026-08-02 | 270.0 / (0.60·540.0 + 0.40·549.0 = 543.6) | 0.4967 |
| 2026-08-09 | 304.0 / (0.60·579.0 + 0.40·540.0 = 563.4) | 0.5396 |
| 2026-08-16 | 367.0 / (0.60·640.0 + 0.40·579.0 = 615.6) | 0.5962 |
| 2026-08-23 | 302.0 / (0.60·563.0 + 0.40·640.0 = 593.8) | 0.5086 |
| 2026-08-30 | 270.0 / (0.60·516.0 + 0.40·563.0 = 534.8) | 0.5049 |
| 2026-09-06 | 261.1 / (0.60·572.2 + 0.40·516.0 = 549.7) | **0.4750** |
| 4-week aggregate | 1,200.1 / 2,293.9 | **0.5232** |
| 2-week aggregate | 531.1 / 1,084.5 | **0.4897** |

Adopted **φ₀ = 0.482**, with a −0.001/week reversion and σ = 0.042 (widened from 0.040 to carry the
case/death decoupling). Sanity check at the anchor: 0.482 × (0.60 × 567 + 0.40 × 567/1.02451) =
0.482 × 561.6 = **270.7 deaths/week** against the measured D₀ = 263.3 — **+2.9% high, deliberately**.
That upward tilt is the model expecting deaths to partially catch up to cases; a φ₀ of 0.469 would
calibrate exactly at the anchor but would sit below every observed weekly solve.

**Why the death lag is only ~3 days.** The 0.60/0.40 blend has a mean lag of 0.40 × 7 = **2.8 days**
between a reported case and its reported death. That looks short against the reviewed
symptom-onset-to-death of 9.3 d (source 6) — until one notes that *case reporting is itself delayed
by about the same amount here* (§7 puts onset→confirmed-report at ~10.6 d). The two delays nearly
cancel; the empirical φ solves confirm it (0.475–0.596 across six weeks).

### 3.9 Uganda

20 confirmed, 2 deaths, 18 recoveries — every case resolved; realised CFR 2/20 = 0.10. **15 of 20
were importations**, 5 locally acquired (local/imported ratio 0.333). Last case **2026-06-21**. Since
then DRC has added **5,556** confirmed cases with **zero** Uganda importations, while contact tracing
completed (821/831 finished 21-day follow-up, 0 active), 594/604 alerts verified, 5,465 travellers
screened, 3,525 persons tested (up from 2,482 a week earlier — the last movement in the file).

Two Jeffreys estimates of the current weekly importation hazard from 0 events bracket the truth:
**0.5/(10.857 + 1) = 0.04217/week** over the full elapsed window since the last case (76 d), and
**0.5/(5.286 + 1) = 0.07955/week** over the window for which zero reporting is actually *observed*
(37 d; the dashboard is byte-frozen at 2026-07-28 and is now **42 days stale**). §4 adopts the
midpoint **0.06086/week** — unobserved time is not credited as full evidence, but the containment
indicators are.

---

## 4. Deliverable 3.1 — Numbers

`forecasts/all/numbers/2026-09-08_full.csv` — **16 rows/country, 32 total.**

**Model** (reactive, few-parameter, fitted to the recent window per source 5; simulated at *daily*
resolution so the ragged 8-day `+1` window needs no fudge):

```
log weekly growth follows an AR(1) reverting to an uncertain long-run drift
  x1      ~ N(log 1.010, 0.112)       # first step, hedged DOWN from g_hat = 1.02451
  m       ~ N(log 0.985, 0.098)       # long-run drift: mild resumption of decline
  x_{k+1} = 0.62 x_k + 0.38 m + N(0, 0.092)
  shock (TWO-SIDED, near-symmetric):
     with prob 0.14 an UP break   (+0.08..+0.30 in log, decay 0.72/wk) from a random week
     else with prob 0.13 a DOWN break (-0.30..-0.08 in log, decay 0.80/wk)
  L0      ~ LN(log 567, 0.100)        # latent reported weekly incidence at the anchor
  lambda(t) = (L0/7) * exp(cumsum of the per-day log growth), t = 1..29 days
              (for t <= 0, lambda(t) = (L0/7) * exp(t * ln(g_hat)/7) -- the realised recent rate)
observation
  A_k     = ascertainment random walk, sigma_step = 0.5 * CV(rho_DRC,cases) = 0.0994  [links to 3.4]
  backlog = 1{U < 0.13 * w_k} * Gamma(2, 85) cases     (w_k = block length / 7)
  cases_k ~ NegBin(size 20) around sum_{t in block k} lambda(t) * A_k + backlog
deaths
  phi_k   ~ N(0.482, 0.042) - 0.001k + N(0, 0.018), clipped [0.28, 0.80]
  deaths_k~ NegBin(size 24) around phi_k * sum_{t in block k}[0.60 lambda(t) + 0.40 lambda(t-7)]
            * A_k + death-backlog (0.13 * Gamma(2, 57))
```

**Why the first step is hedged DOWN, and by how much.** ĝ = 1.02451; x₁ is centred at 1.010 and the
long-run drift at 0.985. That is a −1.4 pp/week hedge, and it is the §3.6 delay correction, not an
ad-hoc shrink: the delay-corrected bracket is [−0.58%, +1.09%]/week and +1.00% is its top. The
stated rule, applied consistently in both directions across rounds, is **hedge the measured growth
toward flat/plateau** — because source 2 identifies stable incidence with damped oscillations as the
documented default shape for mid-outbreak DRC EVD. Last round that rule moved 0.9127 → 0.925 (up);
this round it moves 1.02451 → 1.010 (down).

**Why the backlog term shrank.** Historic backlog from the 07-22 batch is 17.8 cases and 12.0
deaths/week (§3.1). Last round the forward term was set at ~1.7× that because the sitrep pipeline was
visibly failing. It is now set at **1.24×** — `0.13 × Gamma(2, 85)` ⇒ 22.1 cases/week and
`0.13 × Gamma(2, 57)` ⇒ 14.8 deaths/week — because the pipeline demonstrably recovered (§2.4, §3.1).

**Central path (medians, DRC).**

| horizon | window | new cases | 7-day-equiv | new deaths | 7-day-equiv | cum cases | cum deaths | cum CFR |
|---|---|---|---|---|---|---|---|---|
| anchor | — | — | (567) | — | (263) | 6,604 | 3,175 | 0.4808 |
| +1 (09-13) | 8 d | **659** | 577 | **318** | 278 | **7,263** | **3,493** | 0.4809 |
| +2 (09-20) | 7 d | **580** | 580 | **280** | 280 | **7,843** | **3,773** | 0.4811 |
| +3 (09-27) | 7 d | **579** | 579 | **281** | 281 | **8,422** | **4,054** | 0.4814 |
| +4 (10-04) | 7 d | **576** | 576 | **279** | 279 | **8,998** | **4,333** | 0.4816 |

Arithmetic: 6604 + 659 = 7263, +580 = 7843, +579 = 8422, +576 = 8998 ✓;
3175 + 318 = 3493, +280 = 3773, +281 = 4054, +279 = 4333 ✓.
The weekly-equivalent case path **567 → 577 → 580 → 579 → 576** averages
(576/567)^(7/29) = **1.0038, i.e. +0.36%/week** — a plateau, materially below the measured
ĝ = +2.45%/week and materially above the prior round's published −5.1%/week.

**A near-in-sample coincidence worth recording:** the `+1` median of 659 over 8 days is *exactly* the
observed trailing 8-day total (6,604 − 5,945 = 659 over 08-29…09-05). The model's first block
reproduces the most recent equivalent-length observation without being fitted to do so.

**Is a turning point imposed?** No — and §5 supports that. The brief's rule is that a turning point
is imposed only if the turning-point deliverable supports one. It does not: no single regime exceeds
0.29, `plateau` is modal at three of four horizons, and `reacceleration` (0.25–0.27) and
`peak_decline` (0.18–0.26) are within 0.08 of each other at every horizon. A flat median is the
coherent central path for that regime distribution.

**CFR.** The implied cumulative CFR is essentially flat, **0.4808 → 0.4809 → 0.4811 → 0.4814 →
0.4816** — inside the BDBV historical band (source 1: 0.30–0.50) at every horizon, though near its
top edge, and well below this outbreak's own resolved-outcome 0.672. The *incremental* reported
death:case ratio over the forecast window is 1,158/2,394 = **0.4837**, which sits below the lagged
cumulative ratios (lag-5 0.5133, lag-7 0.5256) but squarely among the recent *weekly* solves
(0.5086, 0.5049, 0.4750) and just above the rolling-7 D/C at the anchor (0.469). Forward reported
deaths should track the recent weekly ratio, not the whole-outbreak cumulative average which is
inflated by the higher-CFR early weeks. **Corrected for the §6 ascertainment gap the implied true CFR
is 0.4837 × ρ_cases/ρ_deaths = 0.4837 × 0.658/0.728 = 0.4372** — upper-middle of the CEPI band, and
better centred than last round's 0.471. That is the quantitative link to §6: the reported CFR is high
*because cases are less completely reported than deaths*, not because BDBV has become more lethal.

**Bands** are taken on the *cumulative increment* (so cumulative ≥ anchor everywhere; every
cumulative `lo90` ≥ anchor is checked) and the median cumulative is re-set to anchor + Σ median
weekly-new exactly. Cumulative-case 90% width widens **666 → 1,135 → 1,781 → 2,645**; the `+4`
cumulative-case 90% interval is **8,103–10,748**. New-count 90% width widens monotonically on a
**7-day-equivalent** basis (cases 583 → 726 → 901 → 1,111; deaths 292 → 342 → 416 → 508) and in
relative terms. In raw absolute terms the `+1` block is *wider* than a 7-day block would be purely
because it is 8 days long — the 7-day-equivalent column is the like-for-like one.

**Uganda.** Weekly importation hazard `1 − (1 − 0.06086)^(w_k·(Λ_k/L₀)^0.55)` — a 6.09% baseline
weekly probability of ≥1 new confirmed case (§3.9), scaled by the *simulated* DRC incidence so the
two countries move together; because the DRC path is now flat rather than falling, the scaling stays
near 1 and the per-block probabilities are flat (**0.0693 / 0.0622 / 0.0617 / 0.0630**) instead of
declining as last round. Onward transmission is heavily damped by demonstrated containment, but the
cluster-size tail is deliberately fat (30% of seeded blocks draw Poisson(2.2) extra cases rather than
Poisson(0.25)) because a fresh importation would land in a district whose contact register is closed.
Deaths use a drawn CFR ~ **Beta(3.0, 7.0)** (median 0.288, 90% ≈ [0.11, 0.52]) — wide enough to span
Uganda's realised 2/20 = 0.10 (n = 20, binomial CI ~0.01–0.32), the BDBV historical 0.30–0.50 and
this outbreak's own ascertainment-corrected 0.437.

Medians are 0 new cases and 0 new deaths at every horizon (cumulative stays 20 / 2), with
non-degenerate upper bounds: new-cases hi90 = **1** at every horizon; cumulative-cases hi90
**21/22/22/23**; cumulative-deaths hi90 **2/3/3/3**. **4-week P(≥1 new confirmed case in Uganda) =
0.232** — matching 1 − continued_trend(+4) = 1 − 0.76 in §5, from the same draws. New-*deaths* hi90
is honestly 0 at every weekly horizon: the per-block probabilities of ≥1 fatal confirmed Uganda case
are **0.0288 / 0.0266 / 0.0261 / 0.0266**, all below 0.05, so 0 genuinely *is* the 95th percentile.
Inflating it would be miscalibration; the risk is carried where it is real — the cumulative-deaths
band from +2 onward (hi90 = 3).

---

## 5. Deliverable 3.2 — Turning points

`forecasts/all/turning_points/2026-09-08_full.csv` — **40 rows/country, 80 total.**

**Design choice retained: regimes are classified on the *latent* transmission path, not on the noisy
simulated report counts.** Classifying on observed weekly counts lets one noisy week or a backlog
batch masquerade as a turn — precisely the brief's "separate reporting artifacts from real turns".
The level at horizon k is the **trailing-7-day latent total ending at day `days_from_anchor`** — the
same statistic §3.4/§3.5 estimate the current regime from, and what a weekly surveillance report
actually shows for the week ending at the horizon. `a_k = (Λ̃_k/Λ̃_0)^(7/d_k)` is its realised
geometric **weekly** growth from the anchor to the *endpoint* of horizon k; `e_{k+1} = exp(x_{k+1})`
is the growth ratio of the *next* step.

**The taxonomy must be re-cut, because the current regime is itself near-flat.** When ĝ ≈ 1.0,
"the current regime persists" and "net near-zero change" are *the same event*, so the four labels
cannot be simultaneously mutually exclusive, jointly exhaustive and faithful to their names unless
the split is made explicit. The rule adopted — stated so it is auditable, and so it can be applied
mechanically in future rounds:

> The "no substantial change" zone is **±1 empirical weekly-volatility unit** (sd of the last five
> weekly log-ratios = **0.1103**) about the rising/flat split point, divided into **two equal halves
> of 0.055** at **ln(1.010) = x₁'s centre**: at or above it the currently measured rise persists;
> below it the level is flat.

| regime | rule | reading |
|---|---|---|
| `reacceleration` | `ln a_k ≥ +0.06495` (a_k ≥ 1.0671) | a **genuine rebound**, faster than the present pace |
| `continued_trend` | `+0.00995 ≤ ln a_k < +0.06495` (a_k ∈ [1.0100, 1.0671)) | **the present mild rise persists** (ln ĝ = +0.02421 sits inside) |
| `plateau` | `−0.04505 ≤ ln a_k < +0.00995` (a_k ∈ [0.9559, 1.0100)) | **net near-zero change** (contains exact-flat) |
| `peak_decline` | `ln a_k < −0.04505` **and** `e_{k+1} ≤ 1.02` | the level **turns over** and is still falling at the endpoint |

The residual (`ln a_k < −0.04505` but rebounding sharply at the endpoint, `e_{k+1} > 1.02`) is routed
to `plateau` — a drop that has already bottomed out is a plateau at a lower level, consistent with
the brief's "up-then-down → plateau" endpoint logic.

**DRC cases:** continued_trend **0.28 / 0.23 / 0.22 / 0.21**; plateau **0.29 / 0.28 / 0.27 / 0.27**;
peak_decline **0.18 / 0.22 / 0.24 / 0.26**; reacceleration **0.25 / 0.27 / 0.27 / 0.26**;
`any_substantial_change` **0.72 / 0.77 / 0.78 / 0.79`. Median `a_k` = **1.0153 / 1.0099 / 1.0057 /
1.0023** — inside `continued_trend` at +1/+2 and inside `plateau` at +3/+4, and the modal regime
tracks that: `continued_trend` and `plateau` are within 0.01 at +1, and `plateau` is modal at
+2/+3/+4. That correspondence between the median's band and the modal band is the check that the
bands are scaled correctly to the noise; the earlier, narrower cut failed it and was replaced.

**The horizon profile is a genuine two-sided spread, not a directional call.** `peak_decline` rises
0.18 → 0.26 and `reacceleration` is flat at 0.25–0.27, so the *symmetric* risk of leaving the
plateau grows with horizon while neither direction dominates. That is the epidemiologically right
shape for an epidemic at Rt ≈ 1.05 with no pharmaceutical lever: source 2's DRC sub-epidemics of
stable size with *"minimal decline between successive waves"*, and source 3's *"sustained oscillating
pattern"*.

Empirical support for the edges: the eight most recent weekly case ratios are 1.357, 1.193, 0.984,
1.072, 1.105, 0.880, 0.917, **1.109**. Under the new bands **three** sit in `reacceleration` (1.357,
1.193, 1.109), **two** in `continued_trend`/upper plateau (1.072, 1.105), and **two** in
`peak_decline` (0.880, 0.917) — an empirical distribution close to the published one, which is why
neither tail is driven toward zero.

**Against the prior round.** The bands moved (they are re-centred on ĝ, which went 0.9127 → 1.02451),
so the label-by-label numbers are not like-for-like. The like-for-like statement is:

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| P(level within ~±5%/week of today) = continued_trend + plateau | **0.57** | 0.51 | 0.49 | **0.48** |
| P(level materially below today) = peak_decline | **0.18** | 0.22 | 0.24 | **0.26** |
| P(level materially above today) = reacceleration | **0.25** | 0.27 | 0.27 | **0.26** |

Last round the prior committed 0.61/0.60/0.59/0.57 to "materially below now" and 0.11/0.11/0.12/0.13
to a rebound; the rebound happened (§2.4). This round the two directions are **0.18–0.26 and
0.25–0.27** — near-balanced, which is the correction the scoring demands.

**Death regimes use the SAME thresholds.** The death path is a lagged 0.60/0.40 blend of the *same*
latent case path and the φ level cancels out of the growth ratio, so the death regime is the case
regime smoothed. Sharing the band is both the epidemiologically correct reading — the regime is a
property of transmission, not of the death-reporting stream — and what makes "a death regime change
≤ the case one" hold **by construction**. `any_substantial_change` for DRC deaths is
**0.58 / 0.70 / 0.75 / 0.77**, below the case value (0.72 / 0.77 / 0.78 / 0.79) at every horizon;
`reacceleration` 0.16 / 0.23 / 0.24 / 0.25 and `peak_decline` 0.07 / 0.16 / 0.20 / 0.23, both muted
near-term by the lagged blend.

**Uganda** (baseline regime = zero transmission, 79 days at `forecast_date`): `continued_trend` = no
new confirmed case at all through +k; `reacceleration` = ≥2 cases in the endpoint block;
`peak_decline` = a resurgence that peaked (max ≥3) and has more than halved by the endpoint;
`plateau` = a contained blip. Cases: continued_trend **0.92 / 0.87 / 0.81 / 0.76** (⇒ 4-week
P(≥1 case) = 0.24, matching §4's simulated 0.2320). Deaths: **0.96 / 0.93 / 0.91 / 0.89**, again ≤
cases at each horizon. All 40 rows per country sum correctly and every value is interior
(min 0.01, max 0.96).

---

## 6. Deliverable 3.4 — Underreporting (present-state nowcast, keyed to 2026-09-05)

`forecasts/all/underreporting/2026-09-08_full.csv` — **6 rows/country, 12 total. No horizons.**

**Interpretation note (flagged so the choice is auditable — same convention as prior rounds).** The
brief's "Uganda ≤ DRC" is applied to **underreporting** (Uganda's underreporting_rate ≤ DRC's,
equivalently Uganda's reporting_rate ≥ DRC's). The opposite literal reading would contradict every
indicator in the repo (Uganda: 98.8% of listed contacts completed 21-day follow-up, 98.3% of alerts
verified, 100% of cases with a resolved outcome; DRC: 28.5% of confirmed cases with no recorded
outcome and a +290-case retrospective batch on 07-22).

**Triangulation for DRC cases.** With reported deaths ÷ reported cases on a 7-day lag =
3175/6041 = **0.5256**, and writing that ratio as `(ρ_deaths · CFR_true)/ρ_cases`:

| assumed CFR_true | assumed ρ_deaths | implied ρ_cases |
|---|---|---|
| 0.45 | 0.65 | 0.557 |
| 0.50 | 0.70 | 0.666 |
| 0.55 | 0.70 | 0.733 |
| 0.55 | 0.75 | 0.785 |
| 0.60 | 0.75 | 0.856 |

CFR_true is bounded below by the BDBV historical 0.30–0.50 (source 1) and above by the West Africa
outcome-based 0.708 (source 7); the new-variant status and the 44%-unreported-outcomes result
(source 12) widen rather than shift it. Taken alone this triangulation points at ρ_cases ≈
**0.56–0.79**. Inverting at the adopted values: CFR_true = 0.5256 × 0.658/0.728 = **0.4750** —
upper part of the CEPI band.

**Signals, and why the adopted median rises to 0.658 from the prior round's 0.642:**

* **The detection pipeline got faster.** Confirmations rose +8.9% to +15.6% (depending on window)
  while the suspect stock was flat to −1.1% (§3.6). Whatever share of that is throughput rather than
  incidence is, by definition, ρ_cases rising.
* **Outcome ascertainment improved again**: cases with no recorded outcome 29.54% → **28.48%**;
  recoveries **+221** in eight days.
* **The data pipeline recovered decisively.** Last round five of the last ten days were PDF-grid
  fallbacks and one needed a three-constraint repair; this round the maintained per-indicator CSVs
  reach the anchor date itself, all series are monotone with 0 violations, and 31 consecutive daily
  increments are directly observed (§3.1). Last round pipeline degradation was the explicit reason
  for capping the upward revision; **that argument has reversed**.
* **External calibration**: PLOS NTD 2018 (source 11) finds Sierra Leone district reporting rates of
  0.27–0.68 early, rising to ≥0.83 late, and explicitly that *"reporting rates increased over the
  course of the epidemic in all districts"*. A DRC epidemic at week ~16 whose response has caught up
  with incidence belongs above the middle of that range but not at the top.
* Against all of that, and why the revision is **smaller** than last round's (+0.016 vs +0.026):
  **the CFR-ratio channel is neutral** — lag-5 and lag-7 death:case ratios rose marginally rather
  than falling (§3.8) — and **the detection ceiling tightened**: isolation slots per weekly case fell
  **1.589 → 1.443**, because the stock held flat while weekly incidence rose. Both halves of that
  ratio moved the *unfavourable* way, which is a real argument for restraint.

**Adopted** (Beta distributions fitted so the **median is exact** and the 5/95 percentiles match the
target 90% interval; comonotone across country × metric via one shared uniform so the transforms stay
coherent draw-by-draw):

| country | metric | Beta(a,b) | reporting_rate median [50%] (90%) | underreporting_rate median | factor median (90%) |
|---|---|---|---|---|---|
| DRC | cases | (8.209, 4.423) | **0.658** [0.563–0.745] (0.424–0.848) | 0.342 | **1.52** (1.18–2.36) |
| DRC | deaths | (10.313, 4.057) | **0.728** [0.643–0.803] (0.512–0.888) | 0.272 | **1.37** (1.13–1.95) |
| Uganda | cases | (12.387, 2.936) | **0.822** [0.749–0.882] (0.627–0.943) | 0.178 | **1.22** (1.06–1.59) |
| Uganda | deaths | (13.589, 2.078) | **0.883** [0.821–0.930] (0.708–0.973) | 0.117 | **1.13** (1.03–1.41) |

Deaths above cases in both countries: EVD deaths are found by post-mortem swabbing and safe-burial
teams even when the illness never reached the system, and the death-heavy 07-22 batch (batch CFR
0.640) is direct evidence that this stream eventually lands. The ρ_deaths/ρ_cases ratio falls
1.117 → **1.106**, a small further narrowing consistent with the same-week death:case ratio dropping
0.523 → 0.456 but held small because the *lagged* ratios did not move. Uganda is nudged **down**
(0.829 → 0.822 cases, 0.889 → 0.883 deaths) despite twelve clean weeks, because the dashboard is
byte-frozen and now **42 days stale** — "no news" is weaker evidence than it looks, and it is one
week weaker than last round.

No reporting_rate reaches 1.0 (max hi90 = 0.973). All three quantities are carried through the *same*
quantiles of the *same* distribution, so `underreporting_rate` = 1 − reversed reporting-rate quantile
and `underreporting_factor` = 1/reversed quantile exactly (verified to 2e-3 / 1.1e-2 in the
validator). CV(ρ_DRC,cases) is **0.1988**; the 90% width is **0.424** against last round's 0.423 —
deliberately held constant, so the ascertainment channel is **neutral** for the numbers-interval
width and the widening in §4 is transparently attributable to regime volatility alone (§9.2).

---

## 7. Deliverable 3.5 — Late reporting (w/e 2026-09-06 cohort)

`forecasts/all/future_underreporting/2026-09-08_full.csv` — **18 rows/country, 36 total.**

**Cohort definition (it drives the magnitudes, so it is stated explicitly):** the true cases (resp.
deaths) *occurring* — illness onset / date of death — in **2026-08-31 … 2026-09-06**.
`unreported_this_week` is the share of that cohort not yet in the reported confirmed count **as of
the anchor, 2026-09-05**. The anchor falls **one day inside** the week, so the cohort's last day has
not occurred at the as-of instant: day ages are 5, 4, 3, 2, 1, 0, 0 and the mean cohort age is
**2.14 days** — up from 1.43 d last round, which is *half* of why the headline number falls. High
values are structural, not alarmist.

**Construction** (closed-form version of the *Nowcast-It* reverse-time-hazard right-truncation
formalism, source 10):

```
R(t)                 = rho * (1/7) * sum_{onset o in the week} F_Gamma(t - o ; mu, CV)   (F = 0 for t <= o)
unreported_this_week = 1 - R(anchor)
late_report_+k       = R(h_k) - R(h_{k-1})
still_unreported_+k  = 1 - R(h_k)
```

ρ is drawn from the **same §6 posterior** — this is what ties the two deliverables together. Delay
priors (Gamma, with a further lognormal ±16% on μ), each justified from the repo plus the Frontiers
2024 benchmark shape (50% recorded by ~6 d, 90% by ~13 d, source 9):

| series | μ prior | CV | justification |
|---|---|---|---|
| DRC cases | **10.6 d** (was 11.2) | 0.72 | μ = δ_present + κ·Q with δ_present ≈ 3 d (onset→presentation/sample), κ = 0.75 (the isolation stock also holds suspects never confirmed), Q = stock ÷ confirmations/day. Prior round: Q = 821.43/73.86 = 11.12 ⇒ μ = 11.34 (matching the 11.2 then adopted). **This round: Q = 812.71/80.43 = 10.11 ⇒ μ = 10.58 → adopt 10.6.** The queue *shortened* because throughput rose against a flat stock — the same fact that raises ρ in §6 |
| DRC deaths | **7.9 d** (was 7.6) | 0.88 (was 0.85) | **Lengthened**, against the case-side shortening, on direct in-repo evidence: matched days of the week (Wed–Sat) show deaths **−18.6%** (167 → 136) while cases went **+7.9%**, and the same-week death:case ratio fell 0.523 → 0.456. BDBV lethality cannot have fallen in a week (source 1), so part of that gap is a lengthening death-reporting delay. CV widened because I cannot cleanly separate "fewer deaths" from "later-reported deaths" |
| Uganda cases | 7.0 d | 0.65 | conditional on ≥1 true case occurring; its point forecast for the week is zero |
| Uganda deaths | 5.0 d | 0.80 | same, with in-facility detection |

Headline medians:

| country / metric | unreported now | late +1 | +2 | +3 | +4 | still unreported +4 |
|---|---|---|---|---|---|---|
| DRC cases | **0.942** | 0.302 | 0.174 | 0.077 | 0.029 | **0.360** |
| DRC deaths | **0.868** | 0.375 | 0.139 | 0.052 | 0.019 | **0.283** |
| Uganda cases | 0.889 | 0.508 | 0.162 | 0.034 | 0.006 | **0.179** |
| Uganda deaths | 0.775 | 0.539 | 0.099 | 0.017 | 0.003 | **0.117** |

The identities hold **exactly per draw** (algebraically the same random variable:
Σ late + still₊₄ = (R₄ − R₀) + (1 − R₄) = 1 − R₀). Because the median of a sum is not the sum of
medians, the published `late_report_fraction` medians are re-derived from the **rounded**
(u, still₊ₖ) ladder — `late₊ₖ = still₊(k−1) − still₊k` with `still₊₀ ≡ u` — and each row's 50/90%
limits rescaled by the same factor, so every printed identity holds **exactly at 3 dp**:
DRC cases 0.302 + 0.174 + 0.077 + 0.029 = **0.582** = 0.942 − 0.360 ✓;
DRC deaths 0.375 + 0.139 + 0.052 + 0.019 = 0.585 = 0.868 − 0.283 ✓;
Uganda cases 0.508 + 0.162 + 0.034 + 0.006 = 0.710 = 0.889 − 0.179 ✓;
Uganda deaths 0.539 + 0.099 + 0.017 + 0.003 = 0.658 = 0.775 − 0.117 ✓.

**Why `unreported_this_week` falls so much for DRC (0.969 → 0.942 cases, 0.915 → 0.868 deaths).**
Both drivers are quantified and they point the same way for cases: the cohort is 0.71 days older at
the anchor (mean age 1.43 → 2.14 d) *and* the case-side queue is 1.0 day shorter (μ 11.34 → 10.58 d).
For deaths the delay *lengthened* (7.6 → 7.9 d) but the age effect dominates, so the number still
falls — by less in proportional terms than it would have on age alone.

**This is a statement about truncation and delay, not about deterioration in the response.** It
remains the single most important caveat on the round's headline: at the anchor, ~94.2% of the
current week's true cases are not yet in the confirmed count. It is *also* why the +1 numbers band is
wide (402–1,068) even though the point median is close to the last observed 8-day total.

**Unverifiable from this repo, and said plainly.** The repo carries no onset-date series, so a
report-date reading cannot directly test an onset-cohort nowcast. The one testable implication is
consistent: if a large share of the 08-24…08-30 onset cohort was unreported at the prior anchor, it
should surface in later *report-date* weeks — and the reported weekly total did rise 516 → ≈572.
That is corroboration of the mechanism, not a measurement of its size, which is exactly the §3.6
identification problem seen from the other side.

---

## 8. Deliverable 3.3 — Spillover

`forecasts/all/spread/2026-09-08_full.csv` — **8 rows/neighbour + 8 ANY_NEIGHBOUR, 80 total.**

**Hazard model.** For neighbour *i*, `P(imported by +k) = E_draws[1 − (1 + w_i·ΔE_k/E)^(−α)]`, the
posterior-predictive of a Poisson hazard whose rate constant carries a **Jeffreys Gamma(α = 0.5,
rate = E)** posterior fitted to the record of **zero importations among the nine neighbours to date**.
`ΔE_k` is the **incremental** exportation pressure (in thousands of confirmed cases) between the
anchor and horizon k, built from the *simulated* DRC weekly incidence path of §4 so the DRC
trajectory automatically drives every neighbour's probability:

```
kernel  KER = [0.15, 0.55, 0.85, 1.00, 1.00, ...]   # share of a week's cases that have produced a
                                                    # DETECTED importation m weeks later
                                                    # (travel + ~8.5 d incubation + confirmation)
dE_k = sum_j  w_j * ( KER[k+j] - KER[j] )           # j = 0,1,2 : the anchor week and the two before
                                                    #   w/e 09-06 = 572.2, 08-30 = 516, 08-23 = 563
     + sum_{j=1..k} Lambda_j * KER[k-j]
```

Resulting ΔE at the median path (thousands of cases): **0.566 / 1.163 / 1.761 / 2.347** (against
0.566 / 1.125 / 1.636 / 2.097 last round — the whole **+12.0%** increase at +4 is the DRC path no
longer declining). Local transmission uses `q_i · E[1 − (1 + w_i·ψ_k·ΔE_k/E)^(−α)]` with
ψ = [0.15, 0.35, 0.62, 0.85] — a shift of roughly one serial interval (15.4 d, source 6) so an
onward generation cannot precede the importation.

**Absolute calibration — anchored on the realised base rate, not intuition.** A week that ended *m*
weeks before the anchor has already delivered `KER[m]` of its importation hazard, so the not-yet-
elapsed share of the three most recent weeks is subtracted from the cumulative count:
`6.604 − [572.2×0.85 + 516×0.45 + 563×0.15]/1000 = 6.604 − 0.803 = 5.801` thousand cases. With
Σw = 3.875 the Poisson exposure is `E = 3.875 × 5.801 = 22.479`, and zero importations have been
observed over it. The Jeffreys posterior mean is `c_ref = 0.5/22.479 = 0.02224` per 1,000 confirmed
cases per unit w (last round 0.02502 — a **−11.1%** fall, exactly "one more zero week banked"). The
retrospective posterior-predictive check is `1 − (1 + 3.875×5.801/22.479)^(−0.5) = 1 − 2^(−0.5) =
0.293`: we would have given a ~29% chance that at least one of the nine had already recorded an
importation, and observed the 71% branch.

**Connectivity weights w_i (relative, South Sudan = 1.00) and q_i — structural prior, evidence-based
where possible, flagged as a prior where not.** The active zone is eastern DRC / Ituri, which borders
Uganda and South Sudan; informal daily cross-border movement for trade, health care and family visits
is documented on that corridor (source 14: ~5,000 crossings per market day, ~2,000 on non-market
days, unofficial points of entry preferred *"because they had less or no restrictions: like absence
of health screening"*); Rwanda, Tanzania and Kenya are the principal onward African destinations.
`q_i` is lower where preparedness is stronger (Rwanda 0.25, Kenya 0.22, Tanzania 0.28) and higher
where health systems are weakest (South Sudan 0.45, CAR 0.45). **The processed data is national only,
so the hotspot geography is a structural prior**, pinned by the one in-repo fact that identifies it:
Uganda's 15 realised importations place the epicentre adjacent to Uganda and South Sudan. **Weights
are unchanged from the prior round — nothing in this week's data changes the corridor *ranking*; only
the *level* moves, and it moves through ΔE and c_ref.**

| neighbour | w | q | imported +1 | imported +4 | local +4 |
|---|---|---|---|---|---|
| South Sudan | 1.00 | 0.45 | 0.0124 | **0.0491** | 0.0190 |
| Rwanda | 0.77 | 0.25 | 0.0096 | 0.0385 | 0.0083 |
| Tanzania | 0.50 | 0.28 | 0.0062 | 0.0255 | 0.0061 |
| Kenya | 0.45 | 0.22 | 0.0056 | 0.0231 | 0.0043 |
| Burundi | 0.34 | 0.35 | 0.0043 | 0.0176 | 0.0052 |
| Central African Republic | 0.32 | 0.45 | 0.0040 | 0.0166 | 0.0064 |
| Republic of the Congo | 0.20 | 0.35 | 0.0025 | 0.0104 | 0.0031 |
| Zambia | 0.16 | 0.28 | 0.0020 | 0.0084 | 0.0020 |
| Angola | 0.135 | 0.30 | 0.0017 | 0.0071 | 0.0018 |
| **ANY_NEIGHBOUR** | | | **0.0473** | **0.1807** | **0.0549** |

**P(ANY non-affected neighbour records an importation by +4) = 0.1807 — essentially unchanged from
last round's 0.1809, and the near-cancellation is fully decomposed.** ΔE₄ rose **+12.0%** (the DRC path stopped
declining) while `c_ref` fell **−11.1%** (nine neighbours banked another zero week across 6,604
cumulative cases). The two offset almost exactly: the probability depends on ΔE₄/E, which went
2.097/19.985 = 0.10493 → 2.347/22.479 = 0.10444, a change of −0.5%.

**Two caveats stated rather than buried.** First, the reacceleration risk *does* enter, through
`E[ΔE]` over the 200,000 draws rather than the median path — but `1 − (1+x)^(−0.5)` is concave, so a
fatter upper tail is compressed, and it lifts the +4 figure by only ~1.4% over the median-path value
(0.0485 → 0.0491 for South Sudan). Second, each zero week mechanically lowers `c_ref`, which over
enough weeks would drive spillover toward zero even if the true hazard is not zero. The counterweight
is the heavy-tailed Jeffreys Gamma (α = 0.5 held fixed), which keeps the predictive from collapsing;
the retrospective 0.293 check is the diagnostic that this is still calibrated.

Uganda is excluded from the neighbour set (it is a source, not a neighbour), but its realised **15
importations** are the proof that the corridor mechanism is real; they are carried in the *relative*
weights, not in `c_ref`, because they occurred in May–June before border screening scaled.

Coherence at +4: max_i = 0.0491 ≤ ANY 0.1807 ≤ Σ_i = 0.1963 ✓ (local: 0.0190 ≤ 0.0549 ≤ 0.0562 ✓);
every series non-decreasing in k; local ≤ imported at every neighbour × horizon; all values interior
(min 0.0001, max 0.1807). ANY is computed from the **published, rounded** per-neighbour values, so
`ANY = 1 − ∏(1 − p_i)` is exact as printed (validator tolerance 5e-4).

---

## 9. Cross-deliverable coherence (the point of the combined pass)

Everything below is enforced by construction — the five deliverables read the same anchors and, for
four of the five, the **same 200,000 simulated paths in a single loop** (the regime tallies are
incremented on the same draw that produces the counts, so a_k, e_{k+1}, the reported counts, the
Uganda blocks and ΔE_k are all draw-aligned). The remaining two share one comonotone reporting-rate
posterior.

### 9.1 Numbers ↔ turning points

The median weekly-equivalent path is **567 → 577 → 580 → 579 → 576**, i.e. **+0.36%/week** — flat.
The brief's rule for a flattening median is "meaningful plateau/peak_decline": `plateau +
peak_decline` = **0.47 / 0.50 / 0.51 / 0.53** for DRC cases, a majority at every horizon. Conversely
no directional regime is allowed to dominate a flat median: `continued_trend + reacceleration` =
0.53 / 0.50 / 0.49 / 0.48. The median `a_k` (1.0153 / 1.0099 / 1.0057 / 1.0023) lies in
`continued_trend` at +1/+2 and in `plateau` at +3/+4, and the modal published regime matches at every
horizon (within 0.01 at +1). **No turning point is imposed in §4 because §5 does not support one.**

### 9.2 Numbers ↔ underreporting

The ρ_DRC,cases 90% width is held at **0.424** against last round's 0.423 — deliberately neutral, so
the ascertainment channel contributes essentially nothing to the change in numbers-interval width and
the widening is transparently attributable to σ(x₁) rising 0.100 → **0.112** (the measured 5-week
weekly log-ratio volatility) and to the near-symmetric shock branches (0.14 up / 0.13 down). The
ascertainment random walk in §4 is *literally* `0.5 × CV(ρ_DRC,cases) = 0.0994` per week, so a wider
underreporting posterior would mechanically widen the numbers bands.

The CFR path matches the case-vs-death ascertainment gap by arithmetic, not assumption: incremental
reported death:case = 1,158/2,394 = **0.4837**; corrected, 0.4837 × 0.658/0.728 = **0.4372**, inside
the BDBV historical band 0.30–0.50 (source 1) and below the West Africa outcome-based 0.708
(source 7). Equivalently, §6's ρ ratio 0.728/0.658 = 1.106 is exactly what converts the reported
0.4837 into the true 0.4372.

### 9.3 Late reporting ↔ underreporting

`still_unreported_+4` should be same-order-of-magnitude as, and typically ≥, `underreporting_rate` —
the recoverable delay must not be double-counted as permanent undercount, and after four weeks the
delay kernel is nearly exhausted so the residual should approach the permanent gap from above:

| country / metric | still_unreported_+4 | underreporting_rate | ratio |
|---|---|---|---|
| DRC cases | 0.360 | 0.342 | **1.053** |
| DRC deaths | 0.283 | 0.272 | **1.040** |
| Uganda cases | 0.179 | 0.178 | **1.006** |
| Uganda deaths | 0.117 | 0.117 | **1.000** |

All four are ≥ 1.000 and ≤ 1.053 — the tightest agreement of any round, because ρ is drawn from the
*same* §6 posterior inside the §7 kernel, so as F_Gamma → 1 the residual converges to 1 − ρ by
construction. The excess over 1.000 is exactly the un-exhausted tail of the delay distribution, and
it is larger for DRC cases (longest delay, μ = 10.6 d) than for Uganda deaths (shortest, μ = 5.0 d),
in the right order.

### 9.4 Late reporting ↔ numbers

`unreported_this_week` for DRC cases is **0.942** — high, so the +1 band is deliberately wide
(402–1,068 on an 8-day block; 90% width 583 on a 7-day-equivalent basis) and the recent *dip* is
read cautiously. But this is the one linkage that **loosened** this round: u fell 0.969 → 0.942, the
cohort is older (2.14 vs 1.43 d) and the case-side delay shorter (10.6 vs 11.2 d), so less
near-term widening is warranted from truncation than last round. The +1 band is nonetheless *wider*
in relative terms than last round's, because the regime-volatility channel (§9.2) more than offsets
the truncation channel. Both movements are documented and they pull in opposite directions; the
regime channel dominates.

The same reading disciplines the *level*: because a shortening delay mechanically inflates a
report-date week (§3.6), the observed +10.9% weekly rise is not taken at face value, which is why x₁
is centred at +1.010 rather than at ĝ = 1.02451.

### 9.5 Spillover ↔ the rest

Same affected set (DRC; Uganda), same anchors (6,604 / 3,175 at 2026-09-05), same hotspot read
(eastern DRC/Ituri, adjacent to Uganda and South Sudan — flagged as a structural prior in §8 because
the processed data is national only). The exportation pressure ΔE_k is built from the **same
simulated Λ path** that produces the §4 medians, so "rising numbers or reacceleration near a border
lift that neighbour's importation probability" holds mechanically: ΔE₄ rose +12.0% against last round
purely because the DRC path went from declining to flat, and the fat reacceleration branch enters
through `E[ΔE]`. The offsetting −11.1% in `c_ref` is the Bayesian update from another zero week and
is reported explicitly rather than allowed to hide inside an unchanged headline.

Uganda is coherent across three deliverables from one set of draws: §4's 4-week P(≥1 new confirmed
case) = **0.2320**, §5's `1 − continued_trend(+4)` = **0.24**, and §8's exclusion of Uganda from the
neighbour set with the DRC→Uganda corridor carried in the relative weights. The §4 per-block
importation probabilities (0.0693 / 0.0622 / 0.0617 / 0.0630) are flat rather than declining as last
round, for the same reason ΔE rose: the DRC path is flat, not falling.

---

## 10. Self-check summary

Run: `python3 scripts/all_forecast_validate_all_2026-09-08.py` → **789 checks passed, 0 warnings,
0 failures.**

| deliverable | rows | checks |
|---|---|---|
| **Numbers** | 32 (**16/country**) | header identical to 2026-09-01; interval ordering on all 32 rows; all medians non-negative integers; cumulative = anchor + Σ weekly-new **exactly** for all 4 country×metric ladders; every cumulative `lo90` ≥ anchor; cumulative medians non-decreasing; 90% width widens with horizon for new (7-day-equivalent) and cumulative; every zero-median *case* row keeps hi90 ≥ 1; cumulative CFR path 0.4808–0.4816 in band |
| **Turning points** | 80 (**40/country**) | four regimes sum to **exactly 1.00** at all 16 country×metric×horizon cells; `continued_trend + any_substantial_change = 1`; `any_substantial_change = plateau + peak_decline + reacceleration`; death `any_substantial_change` ≤ case at every horizon (0.58/0.70/0.75/0.77 vs 0.72/0.77/0.78/0.79 for DRC); all 80 values strictly interior (min 0.01, max 0.96); non-monotone across horizons where the model says so |
| **Spillover** | 80 (**8/neighbour + 8 ANY**) | 9 neighbours + ANY_NEIGHBOUR, 8 rows each; non-decreasing in k for both events at all 10 entities; `local ≤ imported` at all 40 cells; `ANY = 1 − ∏(1−p_i)` exact as printed at all 8 cells; `max_i ≤ ANY ≤ Σ_i` at all 8; all interior |
| **Underreporting** | 12 (**6/country**) | no horizon or days_from_anchor column; interval ordering; `underreporting_rate` = 1 − reversed reporting-rate quantile and `underreporting_factor` = 1/reversed quantile verified at all five quantiles × 4 country-metrics (tolerances 2e-3, 1.1e-2); reporting_rate ∈ (0,1] with hi90 ≤ 0.973 < 1.0; Uganda underreporting ≤ DRC for both metrics; DRC 90% widths 0.424 / 0.376 (Uganda 0.316 / 0.265) |
| **Late reporting** | 36 (**18/country**) | `Σ late + still₊₄ = unreported_this_week` exact at 3 dp for all 4 country-metrics; `still₊ₖ = u − Σ_{j≤k} late₊ⱼ` exact at every k; still_unreported non-increasing; all fractions ∈ [0,1]; horizon 0 keyed to `current_week_ending` and +1..+4 to the four horizon week-endings; still₊₄ 90% widths 0.414 / 0.372 / 0.315 / 0.264 |
| **Shared frame** | — | `forecast_date` = 2026-09-08 and `anchor_date` = 2026-09-05 in all 240 rows of all five CSVs; the (horizon → days_from_anchor, horizon_date) map is **identical** in numbers, turning_points and spread; `current_week_ending` = 2026-09-06 in all 36 late-reporting rows; all five headers byte-identical to the 2026-09-01 files; all horizon dates verified Sundays at the verified day offsets |
| **Cross-deliverable (§9)** | — | still₊₄ ≥ underreporting_rate with ratio ∈ [1.000, 1.053] for all 4 country-metrics; flat median ⇒ plateau + peak_decline ≥ 0.47 at every horizon; reacceleration ≥ 0.25 retained; ascertainment-corrected true CFR 0.4372 ∈ [0.30, 0.50]; Uganda §5 continued_trend(+4) = 0.76 matches §4's simulated 0.2320; spillover ANY(+4) = 0.1807 remains a rare event |

**Provenance.** Every outbreak figure traces to `data/processed/DRC_numerical_data_daily.csv`, its
metadata JSON, or the three Uganda files (§1.1) — derived in
`scripts/all_forecast_evidence_all_2026-09-08.py`. Every method parameter carries a cited source with
a URL and a 2026-09-08 access date (§1.2). No repair or reconstruction is applied to the data this
round; none was needed.

**The one thing that would most change this forecast.** If the 2026-09-13 week comes in at or above
~620 confirmed cases *with* deaths above ~300, the ascertainment reading in §3.6 is wrong, the
rebound is real transmission, and `reacceleration` should take the mass now sitting in `plateau` and
`peak_decline`. If it comes in near 520 with deaths near 260, the plateau is confirmed and the
regime distribution should tighten around `plateau`. The published +1 90% interval (402–1,068 cases)
spans both.
