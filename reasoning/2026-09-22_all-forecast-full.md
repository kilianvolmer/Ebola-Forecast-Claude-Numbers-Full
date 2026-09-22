# 2026 Bundibugyo EVD outbreak (DR Congo + Uganda) — complete forecast set

**`forecast_date` 2026-09-22 · `anchor_date` 2026-09-18 · one shared frame across all five CSVs**

## 0. Headline

**The epidemic has turned over. Both reported streams fell hard and together, and this is the
first round in which the central path declines at every horizon.**

1. **Confirmations fell ~15% on a fully day-of-week-balanced basis.** The rolling-7 confirmed-case
   total went **591 (09-11) → 501 (09-18), ratio 0.8477**, and it fell on **five consecutive days**
   (588 → 561 → 533 → 519 → 501). On matched days of the week (Mon–Fri) cases went
   **427 → 356 (−16.6%)**; four of the five weekdays were individually lower.
2. **Deaths fell with them, by more.** Rolling-7 confirmed deaths **303 (09-11) → 239 (09-18),
   ratio 0.7888**; matched Mon–Fri **211 → 166 (−21.3%)**. Part of that is the *comparator*: the
   09-10…09-12 death surge the prior round identified as backlog clearance has washed out. But the
   direction is unambiguous and the rolling-7 D/C ratio is stable at **0.477** — deaths are not
   lagging behind a case fall, they are moving with it.
3. **The one signal that argues the other way: the suspect stock rose.** Isolation stock on matched
   days **4,026 → 4,515 (+12.2%)**, mean **813.4 → 903.0**, while confirmations fell — so the
   confirmation yield per suspect-day fell **0.1038 → 0.0793 (−23.6%)**. That is the mirror image of
   the last two rounds' diagnostic, and it is genuinely two-sided: it reads either as *lab/queue
   backlog* (an artifact that would depress confirmations) or as *falling test positivity under
   expanded case-finding* (which would confirm the decline is real). §3.6 shows the delay correction
   is **unidentified** this round — two defensible variants of the same decomposition give
   **1.2458** and **0.7844** from identical inputs.

So the measured ensemble is **ĝ = 0.89467/week (−10.5%)**, Rt proxy **0.774**, halving time
**43.6 days** — the first sub-1 Rt of this outbreak's forecast series (1.229 → 1.061 → 0.812 →
1.054 → 1.085 → **0.774**). The adopted first step hedges that toward flat, retaining **62.3%** of
ln ĝ: **x₁ = 0.933 (−6.7%/week)**, with a long-run drift of 0.972. The published weekly level path is
**508 → 466 → 441 → 421 → 406**, a cumulative **−20%** over four weeks.

`continued_trend` — *the present decline persists* — is modal or co-modal at every horizon
(0.30/0.31/0.32/0.32), with `peak_decline` (a materially **steeper** fall) at 0.30/0.29/0.26/0.25 and
`reacceleration` held at 0.20–0.21 because a DRC EVD resurgence after an apparent turn is documented
(source 3) and there is still no pharmaceutical lever (source 1).

**The prior round over-forecast by 21% on both streams** (§2.4). That miss, plus the documented EVD
real-time over-prediction bias (source 6), is why this round's hedge toward flat is *lighter* than a
naive symmetry rule would make it.

---

## 1. Sources

### 1.1 Outbreak data — in-repo only (every outbreak figure below traces to these files)

| file | what is taken from it |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC daily cumulative confirmed cases / confirmed deaths / recovered / suspects-in-isolation, 2026-05-14 … **2026-09-18** (120 rows; 119 case rows, 119 death rows, 99 recovery rows, 100 isolation rows) |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance: maintained per-indicator GitHub CSVs vs the INSP PDF-grid fallback; `latest_date`/`latest_value` per indicator; `insp_gap_fallbacks`; `insp_fallback`; `github_parser_conflicts` |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new / cumulative confirmed cases, 2026-05-15 … 2026-07-28 (66 rows) |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda dashboard snapshot (deaths, recoveries, contacts, admissions, imported vs local, testing, screening) at 2026-07-21 and 2026-07-28 |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | `dashboard_as_of_date` 2026-07-28, `dashboard_updated_relative` "Updated 56 days ago" |
| `data/processed/outdated_INSP_reports.csv` | superseded-sitrep audit (3 rows; none touches the recent window) |
| `reasoning/2026-09-15_all-forecast-full.md` | the **prior**, used only for round-on-round comparison and scoring (§2.4) — not copied |

No figure in this document or in the five CSVs comes from the web or from memory.

**Scripts (reproducible, seed 20260922).** Per the run instruction for this round, only the six
output files were written into the repository; the three scripts live in the session scratchpad at
`/tmp/claude-0/-home-user-Ebola-Forecast-Claude-Numbers-Full/d5441aaf-d502-5970-9473-d4933140fc7b/scratchpad/`:

* `all_forecast_evidence_all_2026-09-22.py` — provenance screen, monotonicity, de-spiking, weekly
  aggregation, Mon–Fri-share projection of the incomplete current week, growth fits, ensemble, CFR
  and φ diagnostics, the queue/delay decomposition, Uganda, Jeffreys exposures, prior-round scoring.
  Writes `_evidence_2026-09-22.json`.
* `all_forecast_full_all_2026-09-22.py` — one 200,000-draw Monte Carlo feeding numbers, turning
  points, spillover and Uganda, plus the comonotone reporting-rate posterior feeding underreporting
  and late reporting. Writes all five CSVs and `_forecast_2026-09-22.json`.
* `all_forecast_validate_all_2026-09-22.py` — **1,357 assertions; 1,357 passed, 0 failures.**

### 1.2 Method & parameter sources from the web (all accessed 2026-09-22)

1. **BDBV virulence and the absence of countermeasures** — CEPI, *Ebola Bundibugyo*,
   https://cepi.net/ebola-bundibugyo (fetched 2026-09-22, verbatim): *"Previous Bundibugyo outbreaks
   in 2007 and 2012 have had case fatality rates of 30 percent and 50 percent respectively"*;
   *"There are no licensed vaccines for Bundibugyo virus."* → the historical CFR band **0.30–0.50**
   used in §4/§6, and the brief's no-pharmaceutical-decline assumption confirmed externally. It is
   load-bearing in the other direction this round: because lethality cannot move in a week, a
   **simultaneous** 15% case fall and 21% death fall is either real incidence or a *shared*
   ascertainment shock — it cannot be one stream's artifact alone.
2. **Sub-epidemic / stable-incidence dynamics — the reason the decline is hedged toward flat** —
   Chowell, Tariq & Hyman, *A novel sub-epidemic modeling framework for short-term forecasting
   epidemic waves*, BMC Medicine 2019, https://pmc.ncbi.nlm.nih.gov/articles/PMC6704534/ /
   https://pubmed.ncbi.nlm.nih.gov/31438953/ (fetched 2026-09-22, verbatim): the framework supports
   *"stable incidence patterns with sustained or damped oscillations"*; applied to the DRC Ebola
   epidemic it found **4 sub-epidemics** of roughly 250 cases each with the decline parameter *q*
   *"estimated to be very low"*; it beat logistic growth on **MIS 89.6 vs 463.2** and **95% PI
   coverage 75.0% vs 28.1%**. → a mid-outbreak DRC EVD epidemic that *stalls* at a lower level rather
   than declining monotonically is the documented default; this is why the long-run drift is 0.972
   and not 0.895, and why `plateau` keeps 0.20–0.22.
3. **Resurgence after an apparent turn** — *Multi-model forecasts of the ongoing Ebola epidemic in
   the Democratic Republic of Congo, March–October 2019*, J R Soc Interface,
   https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568/ (fetched 2026-09-22, verbatim): *"The multiple
   Ebola resurgences associated with these instabilities have resulted in a multimodal incidence
   pattern"*; *"In February 2019, a sharp increase in cases and transmission was observed, coinciding
   with deteriorating security, targeted attacks on response teams"*; *"none of the models employed
   here would have anticipated the 2019 disease resurgence, but, when applied from the start of the
   resurgence, they can be used to forecast the following trajectory in real time"*; *"projections
   from the models should be assessed with caution and are only suitable for short-term
   predictions"*; during the **decline phase** the double-logistic model achieved **80.6%** PI
   coverage against 8.3–55.6% for simpler models. → the warrant for keeping `reacceleration` at
   0.20–0.21 rather than letting it collapse just because the level is falling, and for the fat
   upper tails in §4.
4. **Reporting delays and case counts move on the same timescale — the identification problem of
   §3.6** — *Baseline nowcasting methods for handling delays in epidemiological data*,
   https://pmc.ncbi.nlm.nih.gov/articles/PMC13005074/ (fetched 2026-09-22, verbatim): *"recent events
   are systematically under-represented because reporting delays cause some portion of these events
   to not yet be present in the real-time surveillance data"*; **"The mean reporting delay showed
   changes over time roughly on the time scale of changes in case counts"**; the baseline method
   assumes *"that the delay distribution is constant over time"* and *"lacks flexibility for
   incorporating time-varying delay distributions"*; *"at times of rapidly fluctuating reporting
   delays and in settings with sparse data, we would expect borrowing to be more beneficial"*.
   → **new and central this round.** It is the published statement of exactly why a queue statistic
   whose denominator is the confirmation rate cannot separate "delay lengthened" from "incidence
   fell", and why §3.6 publishes a bracket rather than a point.
5. **Short-term EVD forecasting model choice** — *The RAPIDD ebola forecasting challenge: Synthesis
   and lessons learnt*, Epidemics, https://www.sciencedirect.com/science/article/pii/S1755436517301275
   / https://pubmed.ncbi.nlm.nih.gov/28958414/ (confirmed via search index 2026-09-22, verbatim):
   *"Ensemble predictions based on a Bayesian average of the 8 participating models outperformed any
   individual model"*; *"the top performing models for short-term weekly incidence were reactive
   models with few parameters, fitted to a short and recent part of the outbreak"*; *"There was no
   relationship between model complexity and prediction accuracy"*. → the AR(1)-on-log-growth reactive
   model and the **ensemble** of trailing-window estimators (§3.5) rather than any single fit.
6. **Real-time EVD forecasting: the direction of the typical error** — *Assessing the performance of
   real-time epidemic forecasts: a case study of Ebola in the Western Area region of Sierra Leone,
   2014-15*, https://pmc.ncbi.nlm.nih.gov/articles/PMC6386417/ (fetched 2026-09-22, verbatim): the
   forecasts showed systematic overestimation, *"a 12% bias"* at 1 week, *"20% (2 weeks)"*,
   *"30% (3 weeks)"*, *"40% (4 weeks)"*; calibration p = 0.26 (1 wk), 0.14 (2 wk), **0.03** (3 wk),
   **< 0.01** (4 wk). → **the decisive calibration input this round.** EVD real-time forecasts
   over-predict; the prior round over-predicted by 21% (§2.4); therefore the hedge of a *measured
   decline* back toward flat is deliberately kept light (62.3% retention), and the 90% bands widen
   sharply beyond +2.
7. **EVD epidemiological parameters** — *Ebola virus disease mathematical models and epidemiological
   parameters: a systematic review*, Lancet Infect Dis 2024,
   https://www.thelancet.com/article/S1473-3099(24)00374-8/abstract /
   https://pubmed.ncbi.nlm.nih.gov/39127058/ (1,280 parameters, 295 models, 522 papers; confirmed via
   search index 2026-09-22, verbatim): *"random effect estimates of 15.4 days (95% CI 13.2-17.5) for
   the serial interval, 8.5 days (95% CI 7.7-9.2) for the incubation period, and 9.3 days (95% CI
   8.5-10.1) for the symptom-onset-to-death delay"*. Used for (a) the Wallinga–Lipsitch Rt proxy,
   (b) the case→death lag in §4, (c) the one-generation shift in §8's local-transmission kernel.
8. **Generation-time SD and the outcome-based CFR benchmark** — WHO Ebola Response Team, *Ebola Virus
   Disease in West Africa — The First 9 Months of the Epidemic and Forward Projections*, NEJM 2014,
   https://www.nejm.org/doi/full/10.1056/NEJMoa1411100 (confirmed via search index 2026-09-22,
   verbatim): *"The case fatality rate was estimated at 70.8% (95% confidence interval [CI], 69 to
   73) among persons with known clinical outcome of infection"*; *"the serial interval was 15.3
   days"*. GT SD 9.3 d gives the gamma shape used in the Rt proxy (k = 2.7421, θ = 5.6162 d).
9. **Test positivity cuts both ways — the honest reading of the rising suspect stock** — The COVID
   Tracking Project, *Test Positivity: So Valuable, So Easy to Misinterpret*,
   https://covidtracking.com/analysis-updates/test-positivity (fetched 2026-09-22, verbatim):
   *"Declines in test positivity could mean the virus is waning, or it could mean the outbreak size is
   the same and something is changing about who is being tested"*; *"it's critical not to
   overinterpret what this valuable metric can tell you about the pandemic"*. → **new this round.**
   The confirmation yield per suspect-day fell 23.6%; this source is the reason that is treated as
   *ambiguous* evidence (real decline vs changed testing) rather than as proof either way, and why the
   ascertainment interval in §6 is widened rather than the median moved hard.
10. **Right-truncation magnitude and the delay-shape benchmark** — *Increasing situational awareness
    through nowcasting of the reproduction number*, Frontiers in Public Health 2024,
    https://www.frontiersin.org/journals/public-health/articles/10.3389/fpubh.2024.1430920/full
    (fetched 2026-09-22, verbatim): *"until what date in the past can the epidemic curve (and
    therefore R estimates) be trusted, and (ii) how the incompleteness in recent data affects the
    accuracy of R estimates"*; the surveillance system studied took about **6 days** (95% quantile
    5–8) to record 50% of cases and about **13 days** (95% quantile 7–17) to record 90%. → the delay
    **shape** benchmark used in §7.
11. **Right-truncation / nowcasting formalism** — *Nowcast-It: A Practical Toolbox for Real-Time
    Adjustment of Reporting Delays in Epidemic Surveillance*, Viruses 2025,
    https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/ (fetched 2026-09-22, verbatim): the method
    *"employs survival analysis techniques and uses point estimation based on reverse-time hazards"*;
    *"Assuming stationarity across the reporting delay patterns yields less robust estimates of delay
    adjustment, we use a modified approach in which we choose the most recent reporting periods"*;
    it *"does not require prior distributions or sampling algorithms"*. §7 is that construction in
    closed form.
12. **Underreporting magnitude in an African EVD epidemic** — Dalziel et al., *Unreported cases in the
    2014-2016 Ebola epidemic*, PLOS NTD 2018, https://pmc.ncbi.nlm.nih.gov/articles/PMC5806896/
    (fetched 2026-09-22, verbatim): Western Area Urban reporting rate on Oct 20, 2014 was
    *"0.68 (credible interval: {0.45, 0.73})"*, rising to *"0.96 (credible interval: {0.93,0.98})"*
    by Jan 5, 2015; same-date estimates 0.55 (Western Area Rural), 0.27 (Bombali), 0.33 (Bo);
    *"Reporting rates increased over the course of the epidemic in all districts in the data, so that
    by March 30, 2015, reporting rates in all districts were estimated to be at or above"* 0.83, though
    *"reporting rates outside the capital district stayed lower for longer"*. Primary external
    calibration for §6.
13. **Outcome ascertainment is itself incomplete** — *Case Fatality Ratio Estimates for the 2013–2016
    West African Ebola Epidemic: Application of Boosted Regression Trees for Imputation*, Clin Infect
    Dis 2020, https://academic.oup.com/cid/article/70/12/2476/5536742 (fetched 2026-09-22, verbatim):
    *"14 694 (44%) of the survival outcomes for confirmed, probable, and suspected cases are
    unreported"*; adjusted CFR *"82.8% (45.6–85.6%)"*. → why this outbreak's resolved-outcome CFR of
    0.667 cannot be read at face value in either direction.
14. **Historical analogue for magnitude and cross-border export** — North Kivu/Ituri 2018–20, CDC
    MMWR, https://www.cdc.gov/mmwr/volumes/68/wr/mm6850a3.htm (fetched 2026-09-22, verbatim):
    *"a total of 3,296 Ebola cases and 2,196 (67%) deaths have been reported"* as of 2019-11-17;
    *"The patient was a child aged 5 years who had traveled with five family members from Uganda to
    DRC to attend the funeral of his grandfather, who had died from probable Ebola"*, two further
    family members confirmed, all three died, and *"no additional cases have been reported in Uganda
    since June 12, 2019"*. Base rate for §8. The present outbreak is **2.31× larger in cases** than
    North Kivu's 16-month total (7,614 vs 3,296), so §4 imports its *structure* and none of its
    magnitudes.
15. **Cross-border risk structure** — *Cross border population movements across three East African
    states*, PLOS Global Public Health,
    https://journals.plos.org/globalpublichealth/article?id=10.1371%2Fjournal.pgph.0002983
    (fetched 2026-09-22, verbatim): *"on average, 5000 persons pass through porous borders per market
    day, and around 2000 persons on non-market days for casual work"*; *"Unofficial PoEs were
    preferred because they had less or no restrictions: like absence of health screening, immigration
    check points"*; *"the Lwakhakha border line is so porous; there are over 20 other routes through
    the border where people cross"*. → structural basis for the corridor weights `w_i` in §8.

---

## 2. Shared frame (identical in every CSV that carries the field)

### 2.1 Dates

* `forecast_date` = **2026-09-22** (Tuesday, from run context).
* `anchor_date` = **2026-09-18** (Friday) — the latest date carrying **both** confirmed cases and
  confirmed deaths. One anchor date is used for every CSV.
* **Provenance caveat, stated up front.** The maintained per-indicator GitHub CSVs reach
  **2026-09-16** (cases 7,475 / deaths 3,605 / recovered 1,798 / isolation 905). **2026-09-17 and
  2026-09-18 come from the INSP PDF-grid fallback** (sitreps n°126 and n°127,
  https://insp.cd/sitrep-n126-mvebdb-17-09-2026/, https://insp.cd/sitrep-n127-mvebdb-18-09-2026/).
  Those are the *national MoH primary source* — the GitHub repo is a maintained mirror of the same
  sitreps that has not caught up — so under the brief's "WHO/national MoH over aggregators" rule they
  are used and the anchor is 09-18. Two guards: (i) the 09-17 grid again returned
  `national_cumulative_recovered_cases = 7`, the same recurring mis-parse the pipeline rejected on
  09-12/09-13/09-15 (`github_parser_conflicts`, resolution `github_retained`); it was dropped, so
  **the recovered and isolation series end 2026-09-16** and every diagnostic built on them is keyed
  there and labelled; (ii) the two grid increments are checked against the recent rate — **+66 and
  +73 cases, +34 and +37 deaths** against a trailing-7 mean of 71.6 and 34.1 — entirely in range, no
  repair applied. **No label repair is applied anywhere this round.**
* **Week-ending is Sunday — verified in the evidence script**: 2026-09-20, 09-27, 10-04, 10-11 and
  10-18 are all Sundays. DRC reports daily; aggregation is to Sunday week-endings (WHO/AFRO
  convention).
* Horizons = the next four Sunday week-endings **on/after** `forecast_date` (2026-09-20 is *before*
  the forecast date, so it is the current week, not `+1`):

  | horizon | `horizon_date` | `days_from_anchor` | block covered | block length |
  |---|---|---|---|---|
  | `+1` | **2026-09-27** | **9** | 2026-09-19 … 09-27 | **9 days** |
  | `+2` | **2026-10-04** | **16** | 2026-09-28 … 10-04 | 7 days |
  | `+3` | **2026-10-11** | **23** | 2026-10-05 … 10-11 | 7 days |
  | `+4` | **2026-10-18** | **30** | 2026-10-12 … 10-18 | 7 days |

  `+0` ≡ `anchor_date`, so cumulative = anchor + running sum of increments.
* **The `+1` increment spans 9 days, not 7** — forced by the requirement that the increments tile
  `[anchor_date, +4]`, and one day longer than last round's ragged block because the anchor is a
  Friday. It matters when reading the CSV: the `+1` new-case median of **622 is 484 on a 7-day-
  equivalent basis**. All weekly-equivalents are printed in §4.
* `current_week_ending` (late reporting) = **2026-09-20** — the reporting week 2026-09-14 … 09-20,
  the one the anchor sits in, **two days before its end** (per-onset-day ages 4, 3, 2, 1, 0, 0, 0;
  mean cohort age **1.43 days**, down from 2.14 last round — a purely geometric change that by itself
  raises `unreported_this_week`, §7).

### 2.2 Affected countries

**DRC and Uganda.**

* **DRC**: active transmission, now **declining**. 71.57 confirmed cases/day over the seven clean days
  2026-09-12…09-18 against 84.43/day over the matching seven days before (ratio 0.8477), itself down
  from 84.43 → the local peak week of 09-06 (83.71/day). The wave-1 peak week was 2026-08-16 (640
  cases); the trough was 2026-08-28 (rolling-7 = 487); the rebound peaked at w/e 09-06 (586) and the
  level has now fallen for two consecutive Sunday weeks (586 → 572 → ≈489).
* **Uganda**: chain **contained but not formally closed**. Last new confirmed case **2026-06-21**
  (**93 days** before `forecast_date`, 89 before the anchor), 37 consecutive *observed* zero reporting
  days to 2026-07-28, **0** active contacts under follow-up, **0** current admissions, all 20 cases
  resolved (18 recoveries + 2 deaths), 821 of 831 listed contacts completed 21-day follow-up, 594 of
  604 alerts verified, 5,465 travellers screened, 3,525 persons tested. The 42-day WHO threshold
  measured from the last case report passed on ~2026-08-02, but the repo contains no end-of-outbreak
  declaration, so under the brief's "contained-but-not-closed still counts" rule Uganda stays in the
  affected set. The residual risk mechanism is almost entirely **fresh importation from DRC**.
* No medevac-only country qualifies.

### 2.3 Anchors

| country | metric | anchor value | source |
|---|---|---|---|
| DRC | cases | **7,614** | `DRC_numerical_data_daily.csv`, 2026-09-18 — INSP sitrep n°127 grid, no repair |
| DRC | deaths | **3,676** | same row, same provenance |
| Uganda | cases | **20** | `numerical_data_uganda_cases.csv`, 2026-07-28, carried forward 52 d |
| Uganda | deaths | **2** | `numerical_data_uganda_numerical_values.csv`, 2026-07-28, carried forward |

Carrying Uganda forward to 2026-09-18 is required to keep one `anchor_date` across all five CSVs and
is justified by 37 consecutive observed zero days, 0 active contacts and 0 admissions. It is an
*assumption*, and it is priced twice: the Uganda importation hazard in §4 is set from the **midpoint**
of the full-elapsed and observed-only Jeffreys estimates (which keep diverging, so the midpoint drifts
down: 0.06086 → 0.05922 → **0.05800**), and Uganda's reporting rate in §6 is nudged **down again**
(0.816 → 0.810) because the dashboard staleness has grown 49 d → **56 d**.

Neighbour set = (DRC ∪ Uganda land borders) minus the affected set: **Republic of the Congo, Central
African Republic, South Sudan, Rwanda, Burundi, Tanzania, Zambia, Angola, Kenya** (9). Unchanged,
because the affected set is unchanged.

Intervals throughout: 50% = 25th/75th, 90% = 5th/95th, ascending everywhere.

### 2.4 Scoring the 2026-09-15 prior — and the correction it forces

The prior's `+1` horizon was 2026-09-20 over the 8-day block 2026-09-13 … 09-20. Six of those eight
days are now directly observed (09-13 … 09-18 = 7,614 − 7,200 = **414 cases**, 3,676 − 3,475 =
**201 deaths**); Sat 09-19 and Sun 09-20 are projected from the Mon–Fri share of the week (§3.2),
giving +133 cases and +71 deaths, so the realised 8-day block is **547 cases / 272 deaths**.

| quantity | prior median [50%] (90%) | realised | verdict |
|---|---|---|---|
| DRC new confirmed cases, 8-d block | 695 [569–844] (425–1,068→1,117) | **547** | **outside 50%** (below), inside 90%, **−21.3%** |
| DRC cumulative confirmed cases @ +1 | 7,895 [7,769–8,044] (7,625–8,317) | **7,747** | outside 50% (below), inside 90%, −1.9% |
| DRC new confirmed deaths, 8-d block | 342 [281–416] (210–559) | **272** | **outside 50%** (below), inside 90%, **−20.5%** |
| DRC cumulative confirmed deaths @ +1 | 3,817 [3,756–3,891] (3,685–4,034) | **3,747** | outside 50% (below), inside 90%, −1.8% |
| prior's regime call at +1 | continued_trend 0.28; plateau 0.30; reacceleration 0.24; **peak_decline 0.17** | realised trailing-7 501 vs 593 ⇒ a₁ ≈ 0.856 | the **peak_decline** branch, which the prior gave **0.17** |
| prior's projected w/e 09-13 | 588.24 cases / 293.5 deaths | **572 / 284** | projection 2.8% / 3.3% high |

**Diagnosis: the prior mis-called the direction and over-forecast the level by ~21% on both streams.**
All four level forecasts fell outside the 50% interval on the low side but stayed inside the 90%
interval, so the bands were wide enough and the centre was wrong. The realised regime landed in the
branch the prior gave 0.17 — its second-smallest. Notably, the prior's own pre-registered tripwire
("if it comes in near 570 with deaths near 285, the plateau is confirmed") was **met exactly for w/e
09-13** (572 / 284) and then broken by the following week.

Five material revisions follow, each documented at its point of use:

1. **Growth read: 1.03823/week → 0.89467/week** (§3.5). Rt proxy 1.085 → **0.774**; doubling time
   129 d becomes **halving time 43.6 d**. The published median weekly path goes from +1.17%/week to
   **−5.1%/week**.
2. **The hedge is lighter, and the rule is applied symmetrically.** Last round retained **58%** of
   ln ĝ from a measured *rise*; this round retains **62.3%** of ln ĝ from a measured *fall*
   (ĝ 0.89467 → x₁ 0.933). The extra 4 pp of retention is bought by two things: the prior's 21%
   over-forecast, and source 6's finding that EVD real-time forecasts over-predict at every horizon
   (12/20/30/40%).
3. **Underreporting revised UP slightly but much WIDER** (DRC cases 0.666 → **0.674**, 90% width
   0.423 → **0.455**): the detection ceiling loosened sharply (isolation slots per weekly case
   1.389 → **1.806**) and outcome ascertainment held (no-outcome share 27.81% → **27.72%**), but the
   queue lengthened (Q 9.72 → **12.62**) and the confirmation yield per suspect-day fell 23.6%, which
   source 9 says is ambiguous. Widening, not moving, is the honest response to an ambiguous signal.
4. **Late reporting: both DRC delays lengthen and the cohort is younger** (case μ 10.3 → **11.8 d**,
   death μ 7.6 → **8.4 d**; mean cohort age 2.14 → **1.43 d**). `unreported_this_week` for DRC cases
   rises 0.939 → **0.965**; the μ prior's own spread is widened from ±16% to **±22%** because §3.6
   shows the delay is unidentified.
5. **Spillover falls 26%** (ANY imported by +4: 0.1750 → **0.1297**) — decomposed in §8: exportation
   pressure ΔE₄ fell **−21.5%** (2.483 → 1.948 thousand cases, because the DRC path now declines)
   while the Jeffreys hazard constant fell **−7.2%** (c_ref 0.02029 → **0.018828**).

---

## 3. Epidemiological read of the data

### 3.1 Data-quality screen — clean, with one provenance qualification

| check | result |
|---|---|
| cumulative cases monotone | 119 observations, **0 violations** |
| cumulative deaths monotone | 119 observations, **0 violations** |
| cumulative recovered monotone | 99 observations, **0 violations** |
| hard constraint `deaths + recovered ≤ cases` | **never violated** |
| calendar days with no row | 2026-05-15, 05-16, 06-12, 06-26, 06-28, 07-16, 07-28, 07-29 (all ≥ 51 d old) |
| rows present but cases/deaths missing | **2026-08-05 only** (the sitrep-outage day) |
| consecutive directly-observed daily increments ending at the anchor | **43** (2026-08-06 → 09-18) |
| label repair applied this round | **none needed** |
| qualification | 2026-09-17 and 2026-09-18 are INSP PDF-grid fallbacks; the 09-17 grid mis-parsed *recovered* (=7) and the pipeline dropped it, so recovered/isolation end 2026-09-16 |

**Retired diagnostics.** `national_cumulative_suspected_cases` (frozen at 270 since 2026-08-04),
`national_cumulative_suspected_deaths` (frozen since 2026-07-11) and
`national_suspected_cases_under_investigation` (frozen at 13,393 since 2026-08-04) stay retired. The
**isolation stock** updates to 2026-09-16 and is the load-bearing independent signal in §0 and §3.6,
keyed two days before the anchor.

**Two batch days are de-spiked, both far from the anchor.** The automated screen (increment > 3× the
7-day centred median of neighbouring increments) again finds exactly two: **2026-05-28** (+85 cases vs
median 17; excess **+68**, no death excess) and **2026-07-22** (+369 cases vs median 73.5, +236 deaths
vs median 38.5; excess **+295.5 cases / +197.5 deaths**, implied batch CFR 236/369 = **0.640**). All
growth estimation uses the de-spiked series. The 07-22 batch also calibrates the forward backlog term:
363.5 cases and 197.5 deaths over the 18.14 outbreak weeks to the anchor ⇒ **20.0 cases/week** and
**10.9 deaths/week** of *historic* backlog.

### 3.2 De-spiked weekly series (week ending Sunday) — the turn

| week ending | new confirmed cases | wk/wk | new confirmed deaths | wk/wk | deaths ÷ same-week cases |
|---|---|---|---|---|---|
| 2026-07-19 | 460.0 | 1.357 | 248.0 | 1.253 | 0.539 |
| 2026-07-26 | 543.5 (raw 839) | 1.182 | 272.5 (raw 470) | 1.099 | 0.501 |
| 2026-08-02 | 540.0 | 0.994 | 270.0 | 0.991 | 0.500 |
| 2026-08-09 | 579.0 | 1.072 | 304.0 | 1.126 | 0.525 |
| 2026-08-16 | **640.0** | **1.105** | 367.0 | 1.207 | 0.573 |
| 2026-08-23 | 563.0 | 0.880 | 302.0 | 0.823 | 0.536 |
| 2026-08-30 | **516.0** | **0.917** | 270.0 | 0.894 | 0.523 |
| 2026-09-06 | **586.0** | **1.136** | 276.0 | 1.022 | 0.471 |
| 2026-09-13 | **572.0** | **0.976** | 284.0 | 1.029 | 0.497 |
| 2026-09-20 | **≈489.2** | **0.855** | **≈236.6** | **0.833** | **0.484** |

Every endpoint through 09-13 is now directly observed — including w/e 09-13, which the prior round
projected at 588.24 and which came in at **572** (2.8% high, the same direction as the Sunday-factor
drift for the third round running). The w/e 09-20 row has **5 of 7 days observed** — cases
09-14…09-18 = 7,614 − 7,258 = **356** over 5 days (71.2/day), deaths = 3,676 − 3,510 = **166**
(33.2/day) — with Sat 09-19 and Sun 09-20 projected.

**Projection method for the incomplete week** (three estimators averaged, all from the repo):
Mon–Fri share of the Sunday week over the last 3 weeks (**0.7221**), over the last 4 (**0.7356**), and
from the 6-week day-of-week factor table (**0.7254**) ⇒ 356/0.7221, 356/0.7356, 356/0.7254 averaged =
**489.2 cases**; the death analogue (shares 0.6946 / 0.7097 / 0.7012) gives **236.6 deaths**.

**The wave-1 peak was w/e 2026-08-16 (640). The rebound peaked at w/e 09-06 (586). The level has now
fallen twice: −2.4% then −14.5%.** sd of the weekly log-ratios: **0.1128** over the last 5 weeks,
**0.1062** over the last 8.

### 3.3 The rolling-7 has fallen on five consecutive days

| date | rolling-7 cases | ratio vs 7 d earlier | rolling-7 deaths | ratio | D/C |
|---|---|---|---|---|---|
| 2026-09-12 | 596 | 1.059 | 300 | 1.136 | 0.503 |
| 2026-09-13 | 572 | 0.976 | 284 | 1.029 | 0.497 |
| 2026-09-14 | 588 | 1.030 | 278 | 1.069 | 0.473 |
| 2026-09-15 | 561 | 0.946 | 267 | 0.985 | 0.476 |
| 2026-09-16 | 533 | 0.888 | 256 | 0.924 | 0.480 |
| 2026-09-17 | 519 | 0.886 | 241 | 0.795 | 0.464 |
| **2026-09-18** | **501** | **0.848** | **239** | **0.789** | **0.477** |

Two readings. First, **the fall is monotone and broad**: 588 → 561 → 533 → 519 → 501, with the weekly
ratio below 0.95 on four straight days. Second, **the two streams are locked together**: D/C has sat
in 0.464–0.480 for five days, so nothing about the case fall is being contradicted by the death
stream — which is exactly the test the prior two rounds applied in the opposite direction.

### 3.4 Growth is estimated on the ROLLING 7-DAY TOTAL

Retained because it is day-of-week balanced by construction: `S(t) = C(t) − C(t−7)`. Log-linear fits
on `ln S(t)` ending at the anchor:

| window | cases (weekly ratio, 95% CI) | deaths |
|---|---|---|
| **7 d** | **0.8160** [0.7729–0.8614] | 0.7609 [0.7376–0.7850] |
| 10 d | **0.8752** [0.8378–0.9142] | 0.8388 [0.7801–0.9019] |
| 14 d | **0.9399** [0.9038–0.9776] | 0.9517 [0.8912–1.0165] |
| 21 d | **1.0058** [0.9784–1.0340] | 0.9745 [0.9445–1.0056] |
| 28 d | **1.0185** [0.9985–1.0389] | 0.9785 [0.9583–0.9992] |

The window dependence is again the finding, with the sign of the contamination reversed from last
round: **the 21-day and 28-day windows now average the rebound *and* the decline and read ≈1.0 —
they measure neither regime** — while the 14-day window straddles the 09-06 local peak. Only the 7-
and 10-day windows see the decline alone. The ensemble resolves it and the contaminated fits are
explicitly down-weighted.

### 3.5 Adopted current-regime estimate ĝ = 0.89467/week (Rt proxy 0.774)

An ensemble over trailing windows combined in logs (RAPIDD, source 5). All entries are **weekly**
ratios:

```
0.14 x ln(0.85490) = -0.021949   # weekly-Sunday 1-week ratio 489.2/572 (aligned, newest; 5/7 obs)
0.15 x ln(0.81600) = -0.030501   # 7-day rolling-7 log-linear fit (newest dow-balanced trend)
0.13 x ln(0.87520) = -0.017329   # 10-day rolling-7 log-linear fit
0.14 x ln(0.84770) = -0.023132   # 1-week rolling-7 ratio 501/591 (fully observed, dow-balanced)
0.10 x ln(0.93180) = -0.007064   # 2-week rolling-7 ratio (501/577)^(1/2)
0.09 x ln(0.91349) = -0.008143   # weekly-Sunday 2-week ratio (489.2/586)^(1/2)
0.08 x ln(0.93990) = -0.004959   # 14-day fit (straddles the 09-06 local peak; capped)
0.08 x ln(1.00950) = +0.000756   # 3-week rolling-7 ratio (straddles the 08-28 trough; capped)
0.05 x ln(1.00580) = +0.000289   # 21-day fit (spans rebound+decline; capped)
0.04 x ln(1.01850) = +0.000733   # 28-day fit (long window, held low)
                           sum = -0.111298  ->  g_hat = 0.89467/wk
```

The weighting rule is **unchanged in structure from the prior two rounds**, only re-applied: the two
estimators that are simultaneously newest and day-of-week balanced carry the most weight (7-day fit
0.15 and the 1-week rolling-7 ratio 0.14, 0.29 combined); the aligned weekly-Sunday ratio is cut
0.16 → **0.14** because its newest week is only **5/7 observed** (last round 6/7); the three windows
that mechanically straddle a turning point are capped at 0.08/0.08/0.05 (0.21 combined, against the
0.30 an equal-weight scheme would give them); the 28-day window is held to 0.04 because source 6 is
explicit that long-window extrapolation is where EVD forecasts lose calibration.

Wallinga–Lipsitch gamma proxy with the reviewed EVD generation time (mean 15.4 d, SD 9.3 d ⇒
k = 2.7421, θ = 5.6162 d): r = ln(0.89467)/7 = **−0.015900/day** ⇒ **Rt ≈ 0.774**, halving time
ln(2)/0.015900 = **43.6 days**. Rt across the series: 1.229 (08-18) → 1.061 → 0.812 → 1.054 → 1.085
(09-15) → **0.774** (09-22).

**σ(x₁) = 0.115**, above the 5-week empirical weekly log-ratio sd (0.1128) and last round's 0.110.
The 3 pp of extra spread is bought by three things, each of which also shows up elsewhere in the
set: the newest Sunday week is only 5/7 observed (vs 6/7), the delay decomposition is unidentified
(§3.6), and the isolation-stock signal contradicts the confirmation signal (§0.3).

Death-side ensemble under identical weights would give a *steeper* ĝ (7- and 10-day death fits 0.761
and 0.839); the death path is not modelled independently — it is a lagged blend of the *same* latent
case path (§4), which makes the death regime the case regime smoothed and guarantees the brief's
"death ≤ case" constraint. The extra death steepness is carried in φ₀ instead (§3.8).

### 3.6 Is the level fall real? — the delay correction is UNIDENTIFIED this round, and that is the finding

**The delay-free evidence.**

| signal | reading | last round's reading |
|---|---|---|
| matched days of the week, cases | 427 → **356** (**−16.6%**) | +5.9% |
| matched days of the week, deaths | 211 → **166** (**−21.3%**) | +13.6% |
| rolling-7 death:case ratio | 0.5034 → **0.4770** | 0.4689 → 0.5034 |
| suspected-in-isolation stock, matched days | 4,026 → **4,515** (**+12.2%**) | +1.8% |
| confirmations per suspect-in-isolation-day | 0.10379 → **0.07926** (**−23.6%**) | rising |
| confirmed cases with no recorded outcome | 27.81% → **27.72%** (at 09-16) | 28.48% → 27.81% |

**The case and death streams agree; the suspect stock disagrees.** Because lethality cannot change in
a week (source 1), a 21% death fall one week after a 17% case fall is either real incidence or a
shared confirmation shock. The rising suspect stock is the only signal pointing at the latter — and
source 9 says a falling confirmation yield is *intrinsically* ambiguous between "the virus is waning"
and "something is changing about who is being tested". The response is to **widen, not to move**:
σ(x₁) 0.110 → 0.115, ρ's 90% width 0.423 → 0.455, μ's own prior spread ±16% → ±22%.

**The magnitude decomposition, and why no point estimate is published.** μ = 3 + 0.75·Q with
Q = (isolation stock)/(confirmations per day) gives **Q 9.635 → 12.617**, i.e. **μ 10.23 → 12.46 d,
dμ = +2.24 d/week**. Applying the two standard corrections to the same raw g = 0.8477:

| variant | construction | delay-corrected g |
|---|---|---|
| A — window-level | a week's report window covers 7 − dμ days of onsets ⇒ g/((7−dμ)/7) | **1.2458** (+24.6%/wk) |
| B — MGF/exponent | reported rate = incidence × e^(−rμ) ⇒ ln g_true = ln g_rep · 7/(7−dμ) | **0.7844** (−21.6%/wk) |
| C — no delay change | the stock rise is capacity/positivity, not queueing | **0.8477** (−15.2%/wk) |

**Variants A and B are derived from identical inputs and straddle 1.0 by 46 percentage points.** At
last round's dμ = −0.29 d the two forms differed by 4 pp and the bracket was informative; at
dμ = +2.24 d the first-order approximation both rest on has broken down. Source 4 states the
mechanism outright — *"The mean reporting delay showed changes over time roughly on the time scale of
changes in case counts"* — and Q carries the confirmation count in its own denominator, so a falling
confirmation count **mechanically** lengthens the inferred delay. **This round the delay
decomposition therefore disciplines nothing, and the hedge in §4 is set from the prior-round scoring
and source 6 instead.** Saying so is more useful than publishing a number from a broken bracket.

**Honest counter, retained in the other direction.** If variant A were even one-third right, the true
incidence is flat rather than falling. That possibility is priced as `plateau` 0.20–0.22 and
`reacceleration` 0.20–0.21 in §5, and as the +1 90% upper bound of 1,082 cases in §4.

### 3.7 Adopted latent current weekly level L₀ = 508/week (72.6/day)

```
0.28 x 501.00  # rolling-7 at the anchor (09-12..09-18), fully observed, dow-balanced
0.24 x 489.00  # w/e 09-20 (5 of 7 days observed, Sat+Sun projected)
0.16 x 522.67  # trailing 9 days 09-10..09-18 scaled to 7 (672/9x7)
0.14 x 546.00  # trailing 14 days scaled to 7 ((7614-6522)/2) -- deliberate UP hedge
0.10 x 530.50  # mean of the last two Sunday weeks (572 + 489.2)/2
0.08 x 470.75  # last 4 days x 7/4 (newest, dow-unbalanced Tue-Fri) -- DOWN hedge, low weight
              -> 140.28 + 117.36 + 83.63 + 76.44 + 53.05 + 37.66 = 508.42  ->  L0 = 508
```

The weight table is **identical in structure to last round**, with the sign of the deliberate hedges
flipped: the 14-day window is now the UP hedge (it reaches back into the higher pre-turn level) and
the 4-day window the DOWN hedge. L₀ = 508 sits **1.4% above** the fully observed rolling-7 of 501 —
an explicit refusal to take the newest, most truncation-exposed days at face value.

Death-side analogue under the same weights **D₀ = 247/week (35.3/day)**, 3.3% above the observed
rolling-7 of 239.

**Phase correction, new this round and material at this growth rate.** L₀ is a *trailing-week total*
whose mean date is 3 days before the anchor, so the instantaneous daily rate at the anchor is
`a₀ = (L₀/7)·x₁^(3/7) = 72.57 × 0.9707 = 70.45/day`, not L₀/7. At last round's ĝ = 1.038 this was a
1.6% correction and was skipped; at x₁ = 0.933 it is **2.9%** and skipping it would bias every block
upward. The pre-anchor segment uses the same x₁ so that `Σ_{t=−6..0} λ(t) = L₀` exactly — which also
keeps the death blend continuous through the anchor and is what makes the death regime a strict
smoothing of the case regime in §5.

### 3.8 CFR diagnostics (all from the repo, anchor 2026-09-18)

| estimator | value | one week earlier (09-11) |
|---|---|---|
| naive cumulative, 3676/7614 | **0.4828** | 0.4832 |
| lag-adjusted, deaths(t)/cases(t−5 d) | 0.5065 | 0.5141 |
| lag-adjusted, deaths(t)/cases(t−7 d) | **0.5168** | **0.5270** |
| lag-adjusted, deaths(t)/cases(t−10 d) | 0.5372 | 0.5499 |
| lag-adjusted, deaths(t)/cases(t−14 d) | 0.5636 | 0.5781 |
| resolved outcome, D/(D+R) = 3605/5403 (at 09-16) | **0.6672** | 0.6703 |
| cases with no recorded outcome (at 09-16) | 2072/7475 = **27.72%** | 27.81% |
| isolation slots per weekly case | **1.8064** | 1.3885 |
| weekly deaths ÷ same-week cases, last five weeks | 0.523, 0.471, 0.497, **0.484** | — |

Unlike the last two rounds the lagged ratios **all moved, and all in the same direction**: down by
0.008–0.015. Under `reported D/C = ρ_d·CFR_true/ρ_c` with CFR_true fixed by biology, a uniformly
falling reported ratio means **ρ_d has slipped relative to ρ_c** — the ascertainment gap between the
two streams has narrowed. That is the sole quantitative driver of the ρ_d/ρ_c revision in §6
(1.107 → **1.090**).

**φ** (in `deaths_week = φ·(0.60·cases_week + 0.40·cases_{week−1})`) solved from the de-spiked weekly
series:

| week ending | solve | value |
|---|---|---|
| 2026-08-23 | 302.0 / 593.8 | 0.5086 |
| 2026-08-30 | 270.0 / 534.8 | 0.5049 |
| 2026-09-06 | 276.0 / 558.0 | 0.4946 |
| 2026-09-13 | 284.0 / 577.6 | 0.4917 |
| 2026-09-20 | 236.6 / 522.2 | **0.4538** |
| 4-week aggregate | — | **0.4866** |
| 2-week aggregate | — | **0.4737** |

Adopted **φ₀ = 0.476** (down from 0.496), with a **+0.001/week** drift and σ = **0.042** (widened from
0.040, because the case/death coupling loosened again: D/C 0.503 → 0.477 and the φ solves span
0.454–0.495 over three weeks). Sanity check at the anchor:
0.476 × (0.60 × 508 + 0.40 × 508/0.933) = 0.476 × 522.6 = **248.8 deaths/week** against the measured
D₀ = 247 — **0.7% high, deliberately**, and the drift is **positive** for the first time in the
series. Both choices have the same justification: in a declining epidemic deaths lag cases, so the
same-week reported death:case ratio should firm slightly rather than keep falling. It is the mirror
image of last round's −1.2% tilt and −0.001 drift, which were justified by backlog clearance in a
rising epidemic.

### 3.9 Uganda

20 confirmed, 2 deaths, 18 recoveries — every case resolved; realised CFR 2/20 = 0.10. **15 of 20 were
importations**, 5 locally acquired. Last case **2026-06-21**. Since then DRC has added **7,595**
confirmed cases with **zero** Uganda importations, while contact tracing completed (821/831 finished
21-day follow-up, 0 active), 594/604 alerts verified, 5,465 travellers screened, 3,525 persons tested.
The dashboard is byte-frozen at 2026-07-28 and is now **56 days stale**.

Two Jeffreys estimates of the current weekly importation hazard from 0 events bracket the truth:
**0.5/(12.714 + 1) = 0.03646/week** over the full elapsed window since the last case (89 d), and
**0.5/(5.286 + 1) = 0.07955/week** over the window for which zero reporting is actually *observed*
(37 d — unchanged, because the dashboard has not moved). §4 adopts the midpoint **0.05800/week**
(0.05922 last round).

---

## 4. Deliverable 3.1 — Numbers

`forecasts/all/numbers/2026-09-22_full.csv` — **16 rows/country, 32 total.**

**Model** (reactive, few-parameter, fitted to the recent window per source 5; simulated at *daily*
resolution so the ragged 9-day `+1` window needs no fudge):

```
log weekly growth follows an AR(1) reverting to an uncertain long-run drift
  x1      ~ N(log 0.933, 0.115)       # first step, hedged UP from g_hat = 0.89467
  m       ~ N(log 0.972, 0.100)       # long-run drift: the decline decelerates but persists
  x_{k+1} = 0.62 x_k + 0.38 m + N(0, 0.092)
  shock (TWO-SIDED, retained unchanged from the prior round):
     with prob 0.14 an UP break   (+0.08..+0.30 in log, decay 0.72/wk) from a random week
     else with prob 0.13 a DOWN break (-0.30..-0.08 in log, decay 0.80/wk)
  L0      ~ LN(log 508, 0.105)        # latent reported weekly incidence over the trailing week
  a0      = (L0/7) * exp(x1*3/7)      # phase correction: trailing-week mean date is anchor-3d
  lambda(t) = a0 * exp(cumsum of the per-day log growth), t = 1..30 days
              (for t <= 0, lambda(t) = a0 * exp(x1*t/7), so sum_{t=-6..0} lambda = L0 exactly)
observation
  A_k     = ascertainment random walk, sigma_step = 0.5 * CV(rho_DRC,cases) = 0.1044  [links to 3.6]
  backlog = 1{U < 0.15 * w_k} * Gamma(2, 80) cases     (w_k = block length / 7)
  cases_k ~ NegBin(size 20) around sum_{t in block k} lambda(t) * A_k + backlog
deaths
  phi_k   ~ N(0.476, 0.042) + 0.001k + N(0, 0.018), clipped [0.28, 0.80]
  deaths_k~ NegBin(size 24) around phi_k * sum_{t in block k}[0.60 lambda(t) + 0.40 lambda(t-7)]
            * A_k + death-backlog (0.13 * Gamma(2, 50))
```

**Why the first step is hedged UP, and by how much.** ĝ = 0.89467; x₁ is centred at 0.933 and the
long-run drift at 0.972. That is **+3.9 pp/week** of hedge, retaining **62.3%** of ln ĝ. The stated
rule, applied consistently in both directions across rounds, is **hedge the measured growth toward
flat** — because source 2 identifies stable incidence with damped oscillations as the documented
default shape for mid-outbreak DRC EVD, and source 3 documents a DRC EVD resurgence that no model
anticipated. What has changed is the *strength*: last round retained 58% and **over-forecast by 21%**
(§2.4), and source 6 finds EVD real-time forecasts over-predict at 12/20/30/40% by horizon. Retaining
62.3% rather than 58% is the minimum honest response to a one-sided miss; retaining 100% would be
extrapolating a single week's −15%.

**Backlog term.** Historic backlog from the two batch days is 20.0 cases and 10.9 deaths/week (§3.1).
The forward term is `0.15 × Gamma(2, 80)` ⇒ **24.0 cases/week** (1.20× historic, raised from 1.07×
because the isolation queue is lengthening and a backlog release is now more likely) and
`0.13 × Gamma(2, 50)` ⇒ **13.0 deaths/week** (1.19× historic, cut from 1.34× because the 09-10…09-12
death backlog has visibly cleared).

**Central path (medians, DRC).**

| horizon | window | new cases | 7-day-equiv | new deaths | 7-day-equiv | cum cases | cum deaths | cum CFR |
|---|---|---|---|---|---|---|---|---|
| anchor | — | — | (508) | — | (247) | 7,614 | 3,676 | 0.4828 |
| +1 (09-27) | 9 d | **622** | 484 | **305** | 237 | **8,236** | **3,981** | 0.4834 |
| +2 (10-04) | 7 d | **450** | 450 | **220** | 220 | **8,686** | **4,201** | 0.4837 |
| +3 (10-11) | 7 d | **433** | 433 | **211** | 211 | **9,119** | **4,412** | 0.4838 |
| +4 (10-18) | 7 d | **419** | 419 | **204** | 204 | **9,538** | **4,616** | 0.4840 |

Arithmetic: 7614 + 622 = 8236, +450 = 8686, +433 = 9119, +419 = 9538 ✓;
3676 + 305 = 3981, +220 = 4201, +211 = 4412, +204 = 4616 ✓.

**The like-for-like level path.** Because the `+1` block is 9 days and centred 8 days after the
trailing week's mid-point, its 7-day-equivalent (484) is *not* a clean one-week step from L₀. The
comparable statistic is the trailing-7 latent total **at each horizon date**, which is also what §5
classifies: `L₀ × a_k^(d_k/7)` at the median a_k of §5 gives
**508 → 466 → 441 → 421 → 406** — a cumulative **−20.1%** over 30 days, an average
**−5.1%/week**, materially shallower than the measured ĝ = −10.5%/week and the first declining
published path of this outbreak's series.

**A near-in-sample check:** the `+1` median of 622 over 9 days is **−7.4%** on the observed trailing
9-day total (7,614 − 6,942 = 672 over 09-10…09-18), i.e. −5.8%/week on a 9-day offset. The first
block therefore reproduces the most recent equivalent-length observation moved by roughly the adopted
one-step growth, without being fitted to it.

**Is a turning point imposed?** The turn is **read, not imposed** — it is already in the data (§3.2,
§3.3) and §5 supports it: `continued_trend` (the decline persists) is modal or co-modal at all four
horizons and `peak_decline` (a steeper decline) is 0.25–0.30, so the two declining regimes hold
0.57–0.60 of the mass at every horizon. What is *not* imposed is an acceleration of the turn: the
path decelerates from −6.7% to −3.6%/week, which is the sub-epidemic stable-incidence default
(source 2) rather than an extrapolation.

**CFR.** The implied cumulative CFR is essentially flat, **0.4828 → 0.4834 → 0.4837 → 0.4838 →
0.4840** — inside the BDBV historical band (source 1: 0.30–0.50) at every horizon and well below this
outbreak's own resolved-outcome 0.667. The *incremental* reported death:case ratio over the forecast
window is 1,140/1,924 = **0.4886**, which sits just below the lagged cumulative ratios (lag-5 0.5065,
lag-7 0.5168) and just above the newest weekly solve (0.4538) and the rolling-7 D/C at the anchor
(0.4770). **Corrected for the §6 ascertainment gap the implied true CFR is
0.4886 × ρ_cases/ρ_deaths = 0.4886 × 0.674/0.735 = 0.4480** — upper-middle of the CEPI band and
almost identical to last round's 0.4469 despite φ₀, ρ and the direction of the epidemic all moving.

**Bands** are taken on the *cumulative increment* (so cumulative ≥ anchor everywhere; every cumulative
`lo90` ≥ anchor is checked) and the median cumulative is re-set to anchor + Σ median weekly-new
exactly. Cumulative-case 90% width widens **722 → 1,159 → 1,719 → 2,443**; the `+4` cumulative-case
90% interval is **8,745–11,188**. New-count 90% width widens monotonically on a **7-day-equivalent**
basis (cases 562 → 656 → 771 → 914; deaths 275 → 308 → 358 → 420). Against last round the `+1`
7-day-equivalent 90% width falls in absolute terms (606 → 562) but rises sharply **relative to the
level** (0.997 → **1.161** of the central weekly-equivalent) — the correct reading, because the level
itself fell 20%.

**Uganda.** Weekly importation hazard `1 − (1 − 0.05800)^(w_k·(Λ_k/L₀)^0.55)` — a 5.80% baseline
weekly probability of ≥1 new confirmed case (§3.9), scaled by the *simulated* DRC incidence so the two
countries move together; because the DRC path now declines, the per-block probabilities fall over the
horizon: **0.0712 / 0.0543 / 0.0535 / 0.0530**. Onward transmission is heavily damped by demonstrated
containment, but the cluster-size tail is deliberately fat (30% of seeded blocks draw Poisson(2.2)
extra cases rather than Poisson(0.25)) because a fresh importation would land in a district whose
contact register is closed. Deaths use a drawn CFR ~ **Beta(3.0, 7.0)** (median 0.288, 90% ≈
[0.11, 0.52]) — wide enough to span Uganda's realised 2/20 = 0.10, the BDBV historical 0.30–0.50 and
this outbreak's own ascertainment-corrected 0.448.

Medians are 0 new cases and 0 new deaths at every horizon (cumulative stays 20 / 2), with
non-degenerate upper bounds: new-cases hi90 = **1** at every horizon; cumulative-cases hi90
**21/22/22/23**; cumulative-deaths hi90 **2/3/3/3**. **4-week P(≥1 new confirmed case in Uganda) =
0.2142** — matching 1 − continued_trend(+4) = 1 − 0.79 in §5, from the same draws. New-*deaths* hi90
is honestly 0 at every weekly horizon: the per-block probabilities of ≥1 fatal confirmed Uganda case
are all below 0.05, so 0 genuinely *is* the 95th percentile; inflating it would be miscalibration, and
the risk is carried where it is real — the cumulative-deaths band from +2 onward (hi90 = 3).

---

## 5. Deliverable 3.2 — Turning points

`forecasts/all/turning_points/2026-09-22_full.csv` — **40 rows/country, 80 total.**

**Design choice retained: regimes are classified on the *latent* transmission path, not on the noisy
simulated report counts** — the brief's "separate reporting artifacts from real turns", and this round
the hazard is acute in both directions (a lab backlog could fake a decline; a backlog *release* could
fake a rebound). The level at horizon k is the **trailing-7-day latent total ending at day
`days_from_anchor`** — the same statistic §3.4/§3.5 estimate the current regime from.
`a_k = (Λ̃_k/Λ̃_0)^(7/d_k)` is its realised geometric **weekly** growth from the anchor to the
*endpoint* of horizon k.

**The taxonomy is re-oriented for a declining regime, and the rule is stated mechanically.** Two
reference points anchor it: the adopted current pace **ln x₁ = ln(0.933) = −0.0694** and **flat (0)**.
The empirical weekly-volatility unit is σ_w = **0.1128** (sd of the last five weekly log-ratios),
half-unit **0.056**.

| regime | rule on ln a_k | a_k range | reading |
|---|---|---|---|
| `peak_decline` | `< ln x₁ − 0.056 = −0.1254` | < **0.8822** | the decline **deepens** materially beyond the present pace — a decisive, sustained turn-over |
| `continued_trend` | `[−0.1254, ln x₁/2 = −0.0347)` | [0.8822, **0.9659**) | **the present decline persists** (both x₁ = −0.0694 and ĝ = −0.1113 sit inside) |
| `plateau` | `[−0.0347, +0.0347)` | [0.9659, **1.0353**) | **net near-zero change**: the decline stalls. Symmetric about exact-flat |
| `reacceleration` | `≥ +0.0347` | ≥ 1.0353 | net upward rebound |

Two deliberate changes from the prior round, both made because the regime flipped sign:
(i) the split between `continued_trend` and `plateau` is placed at the **midpoint between the current
pace and flat**, so the median path sits in the interior of `continued_trend` at every horizon rather
than on a boundary (last round the median a₂ landed 0.0003 from a boundary);
(ii) the prior's "still falling at the endpoint" side-condition on `peak_decline` is **dropped**, in
favour of the brief's pure endpoint rule ("endpoint, not the extreme touched") — with a declining
baseline, a side-condition would arbitrarily reassign a large amount of mass.

**DRC cases:** continued_trend **0.30 / 0.31 / 0.32 / 0.32**; peak_decline **0.30 / 0.29 / 0.26 /
0.25**; plateau **0.20 / 0.21 / 0.22 / 0.22**; reacceleration **0.20 / 0.19 / 0.20 / 0.21**;
`any_substantial_change` **0.70 / 0.69 / 0.68 / 0.68**. Median `a_k` = **0.9347 / 0.9399 / 0.9448 /
0.9492** — inside `continued_trend` at all four horizons, and the modal published regime matches at
+2/+3/+4 and ties at +1 (0.297 vs 0.312 before rounding). That the median's band and the modal band
agree is the check that the bands are scaled correctly to the noise.

**The horizon profile.** `peak_decline` falls 0.30 → 0.25 and `continued_trend` rises 0.30 → 0.32,
while `plateau` rises 0.20 → 0.22 and `reacceleration` is flat at 0.19–0.21. This is not a
miscalibration: `a_k` is the *average* weekly pace to the endpoint, so as k grows the AR reversion to
m = 0.972 pulls the average toward a milder decline and away from the ≥11.3%/week `peak_decline`
threshold, while the widening level uncertainty feeds `plateau` and `reacceleration`. In plain terms:
**a very steep fall is most plausible immediately and less plausible as an average over four weeks;
the risk of the fall stalling grows with horizon.** Point-in-time probabilities need not be monotone
and these are not.

Empirical support for the edges: the nine most recent weekly case ratios are 1.182, 0.994, 1.072,
1.105, 0.880, 0.917, 1.136, 0.976, **0.855**. Under this round's bands **two** sit in `peak_decline`
(0.880, 0.855), **one** in `continued_trend` (0.917), **two** in `plateau` (0.994, 0.976) and **four**
in `reacceleration` (1.182, 1.072, 1.105, 1.136) — an empirical distribution that is *more* two-sided
than the published one, which is precisely why `reacceleration` is held at 0.20 rather than driven
down toward the near-term evidence.

**Against the prior round.** The bands moved (they are re-centred on x₁, which went 1.022 → 0.933),
so label-by-label numbers are not like-for-like. The like-for-like statement is:

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| P(level materially **below** today) = peak_decline + continued_trend | **0.60** | 0.60 | 0.58 | **0.57** |
| P(level near today) = plateau | **0.20** | 0.21 | 0.22 | **0.22** |
| P(level materially **above** today) = reacceleration | **0.20** | 0.19 | 0.20 | **0.21** |

Last round the same three rows read 0.17 / 0.59 / 0.24. The mass has moved decisively to the
declining side, which is the coherent response to a −15% week on both streams, but 0.41 of the mass
still sits at or above today's level — which is the coherent response to §3.6's unidentified delay
correction.

**Death regimes use the SAME thresholds.** The death path is a lagged 0.60/0.40 blend of the *same*
latent case path and the φ level cancels out of the growth ratio, so the death regime is the case
regime smoothed. Sharing the band is both epidemiologically correct — the regime is a property of
transmission, not of the death-reporting stream — and what makes "a death regime change ≤ the case
one" hold **by construction**. `any_substantial_change` for DRC deaths is **0.70 / 0.68 / 0.68 /
0.68**, ≤ the case value (0.70 / 0.69 / 0.68 / 0.68) at every horizon.

**Uganda** (baseline regime = zero transmission, 93 days at `forecast_date`): `continued_trend` = no
new confirmed case at all through +k; `reacceleration` = ≥2 cases in the endpoint block;
`peak_decline` = a resurgence that peaked (max ≥3) and has more than halved by the endpoint;
`plateau` = a contained blip. Cases: continued_trend **0.92 / 0.88 / 0.83 / 0.79** (⇒ 4-week
P(≥1 case) = 0.21, matching §4's simulated 0.2142). Deaths: **0.96 / 0.93 / 0.91 / 0.89**, again ≥
cases at each horizon. All 40 rows per country sum to exactly 1.00 and every value is interior
(min 0.01, max 0.96).

---

## 6. Deliverable 3.4 — Underreporting (present-state nowcast, keyed to 2026-09-18)

`forecasts/all/underreporting/2026-09-22_full.csv` — **6 rows/country, 12 total. No horizons.**

**Interpretation note (flagged so the choice is auditable — same convention as prior rounds).** The
brief's "Uganda ≤ DRC" is applied to **underreporting** (Uganda's underreporting_rate ≤ DRC's,
equivalently Uganda's reporting_rate ≥ DRC's). The opposite literal reading would contradict every
indicator in the repo (Uganda: 98.8% of listed contacts completed 21-day follow-up, 98.3% of alerts
verified, 100% of cases with a resolved outcome; DRC: 27.7% of confirmed cases with no recorded
outcome and a +295-case retrospective batch on 07-22).

**Triangulation for DRC cases.** With reported deaths ÷ reported cases on a 7-day lag =
3676/7113 = **0.5168**, and writing that ratio as `(ρ_deaths · CFR_true)/ρ_cases`:

| assumed CFR_true | assumed ρ_deaths | implied ρ_cases |
|---|---|---|
| 0.45 | 0.65 | 0.566 |
| 0.50 | 0.70 | 0.677 |
| 0.55 | 0.70 | 0.745 |
| 0.55 | 0.75 | 0.798 |
| 0.60 | 0.75 | 0.871 |

CFR_true is bounded below by the BDBV historical 0.30–0.50 (source 1) and above by the West Africa
outcome-based 0.708 (source 8); the new-variant status and the 44%-unreported-outcomes result
(source 13) widen rather than shift it. Taken alone this points at ρ_cases ≈ **0.57–0.80**. Inverting
at the adopted values: CFR_true = 0.5168 × 0.674/0.735 = **0.4739** — upper part of the CEPI band.

**Signals, and why the adopted median rises only to 0.674 while the interval widens 7.6%:**

* **The detection ceiling loosened sharply.** Isolation slots per weekly case **1.389 → 1.806** —
  capacity is now well ahead of the confirmed caseload for the first time in the series. On its own
  this is the strongest up-signal any round has produced.
* **Outcome ascertainment held**: cases with no recorded outcome 27.81% → **27.72%**.
* **The CFR-ratio channel is finally informative, and it says the *gap* narrowed, not that ρ_cases
  jumped.** All four lagged ratios fell by 0.008–0.015 (§3.8). With CFR_true fixed by biology, that is
  ρ_d falling relative to ρ_c, which is booked as ρ_d/ρ_c **1.107 → 1.090** rather than as a large
  rise in ρ_c.
* **Against that: the queue lengthened and the yield fell.** Q 9.635 → **12.617 d**; confirmations per
  suspect-in-isolation-day **−23.6%**. Source 9 is explicit that a falling yield is ambiguous between
  a waning epidemic and a change in who is tested — and §3.6 shows the two readings imply
  delay corrections that differ by 46 pp. **This is a variance signal, not a mean signal**, so it is
  booked as a wider posterior (90% width 0.423 → **0.455**, +7.6%) rather than a lower median.
* **External calibration**: PLOS NTD 2018 (source 12) finds Sierra Leone district reporting rates of
  0.27–0.68 early rising to ≥0.83 late, and explicitly that *"reporting rates increased over the
  course of the epidemic in all districts"*. A DRC epidemic at week ~18 whose isolation capacity now
  exceeds its caseload belongs above the middle of that range but not at the top.
* **And the pipeline gave ground again**: the last two days are INSP PDF-grid fallbacks and the 09-17
  grid mis-parsed one indicator outright (§2.1).

**Adopted** (Beta distributions fitted so the **median is exact** and the 5/95 percentiles match the
target 90% interval; comonotone across country × metric via one shared uniform so the transforms stay
coherent draw-by-draw):

| country | metric | Beta(a,b) | reporting_rate median [50%] (90%) | underreporting_rate median | factor median (90%) |
|---|---|---|---|---|---|
| DRC | cases | (7.045, 3.574) | **0.674** [0.571–0.767] (0.418–0.873) | 0.326 | **1.48** (1.15–2.39) |
| DRC | deaths | (8.952, 3.435) | **0.735** [0.644–0.814] (0.502–0.902) | 0.265 | **1.36** (1.11–1.99) |
| Uganda | cases | (11.317, 2.902) | **0.810** [0.733–0.874] (0.604–0.939) | 0.190 | **1.23** (1.06–1.66) |
| Uganda | deaths | (12.436, 2.098) | **0.872** [0.805–0.923] (0.685–0.970) | 0.128 | **1.15** (1.03–1.46) |

Deaths above cases in both countries: EVD deaths are found by post-mortem swabbing and safe-burial
teams even when the illness never reached the system, and the death-heavy 07-22 batch (batch CFR
0.640) is direct evidence that this stream eventually lands. The ρ_deaths/ρ_cases ratio falls
**1.107 → 1.090** — the first move in this ratio for three rounds, and it is driven by the one
diagnostic that changed sign (§3.8's uniformly falling lagged ratios), not by judgement. Uganda is
nudged **down** again (0.816 → 0.810 cases, 0.878 → 0.872 deaths) despite fourteen clean weeks,
because the dashboard is byte-frozen and now **56 days stale**.

No reporting_rate reaches 1.0 (max hi90 = 0.970). All three quantities are carried through the *same*
quantiles of the *same* distribution, so `underreporting_rate` = 1 − reversed reporting-rate quantile
and `underreporting_factor` = 1/reversed quantile exactly (verified to 2e-3 / 1.1e-2 in the
validator). CV(ρ_DRC,cases) is **0.2087** (was 0.1956), which feeds §4's ascertainment random walk at
0.5 × CV = **0.1044** (was 0.0978) — so the widened ascertainment posterior mechanically widens the
numbers bands, as §9.2 requires.

---

## 7. Deliverable 3.5 — Late reporting (w/e 2026-09-20 cohort)

`forecasts/all/future_underreporting/2026-09-22_full.csv` — **18 rows/country, 36 total.**

**Cohort definition (it drives the magnitudes, so it is stated explicitly):** the true cases (resp.
deaths) *occurring* — illness onset / date of death — in **2026-09-14 … 2026-09-20**.
`unreported_this_week` is the share of that cohort not yet in the reported confirmed count **as of the
anchor, 2026-09-18**. The anchor falls **two days inside** the week, so the cohort's last two days
have not occurred at the as-of instant: day ages are 4, 3, 2, 1, 0, 0, 0 and the mean cohort age is
**1.43 days** — against 2.14 last round. **That geometric change alone raises the headline, before any
parameter moves.** High values are structural, not alarmist.

**Construction** (closed-form version of the *Nowcast-It* reverse-time-hazard right-truncation
formalism, source 11):

```
R(t)                 = rho * (1/7) * sum_{onset o in the week} F_Gamma(t - o ; mu, CV)   (F = 0 for t <= o)
unreported_this_week = 1 - R(anchor)
late_report_+k       = R(h_k) - R(h_{k-1})
still_unreported_+k  = 1 - R(h_k)
```

ρ is drawn from the **same §6 posterior** — this is what ties the two deliverables together. Delay
priors (Gamma, with a further lognormal on μ **widened from ±16% to ±22%** because §3.6 shows the
delay is unidentified this round), each justified from the repo plus the Frontiers 2024 benchmark
shape (50% recorded by ~6 d, 90% by ~13 d, source 10):

| series | μ prior | CV | justification |
|---|---|---|---|
| DRC cases | **11.8 d** (was 10.3) | **0.75** (was 0.72) | μ = δ_present + κ·Q with δ_present ≈ 3 d, κ = 0.75, Q = stock ÷ confirmations/day. This round Q = 903.0/71.57 = **12.62 ⇒ μ = 12.46**. Only **two-thirds** of that lengthening is passed through (10.3 + 0.67 × 2.2 = **11.8**) because Q's denominator is the falling confirmation count — source 4's *"changes … roughly on the time scale of changes in case counts"* is exactly this confound |
| DRC deaths | **8.4 d** (was 7.6) | **0.88** (was 0.85) | **Lengthened**, reversing last round's pull-in, on direct in-repo evidence: the same-week D/C ratio fell 0.497 → 0.484 and the rolling-7 D/C 0.503 → 0.477, so deaths are arriving later relative to their cases; the 09-10…09-12 catch-up that justified the shorter μ has been consumed |
| Uganda cases | 7.0 d | 0.65 | conditional on ≥1 true case occurring; its point forecast for the week is zero |
| Uganda deaths | 5.0 d | 0.80 | same, with in-facility detection |

Headline medians:

| country / metric | unreported now | late +1 | +2 | +3 | +4 | still unreported +4 |
|---|---|---|---|---|---|---|
| DRC cases | **0.965** | 0.307 | 0.173 | 0.087 | 0.040 | **0.358** |
| DRC deaths | **0.915** | 0.412 | 0.143 | 0.057 | 0.023 | **0.280** |
| Uganda cases | 0.932 | 0.547 | 0.154 | 0.033 | 0.006 | **0.192** |
| Uganda deaths | 0.848 | 0.605 | 0.094 | 0.017 | 0.003 | **0.129** |

The identities hold **exactly per draw** (algebraically the same random variable:
Σ late + still₊₄ = (R₄ − R₀) + (1 − R₄) = 1 − R₀). Because the median of a sum is not the sum of
medians, the published `late_report_fraction` medians are re-derived from the **rounded**
(u, still₊ₖ) ladder — `late₊ₖ = still₊(k−1) − still₊k` with `still₊₀ ≡ u` — and each row's 50/90%
limits rescaled by the same factor, so every printed identity holds **exactly at 3 dp**:
DRC cases 0.307 + 0.173 + 0.087 + 0.040 = **0.607** = 0.965 − 0.358 ✓;
DRC deaths 0.412 + 0.143 + 0.057 + 0.023 = 0.635 = 0.915 − 0.280 ✓;
Uganda cases 0.547 + 0.154 + 0.033 + 0.006 = 0.740 = 0.932 − 0.192 ✓;
Uganda deaths 0.605 + 0.094 + 0.017 + 0.003 = 0.719 = 0.848 − 0.129 ✓.

**Why `unreported_this_week` jumps this round (DRC cases 0.939 → 0.965, deaths 0.868 → 0.915).** Two
effects, both one-directional: the cohort is **0.71 days younger** at the as-of instant (mean age
2.14 → 1.43 d, because the anchor is a Friday two days before the week's end rather than a Saturday
one day before), and **both DRC delays lengthened** (cases 10.3 → 11.8, deaths 7.6 → 8.4). Neither is
a statement about deterioration in the response; the first is pure calendar geometry and the second is
the §3.6 queue reading passed through at two-thirds strength. The *narrowness* of the headline's own
interval (0.936–0.983 for DRC cases) is mechanical — `u` is squeezed against 1 — and the round's real
uncertainty sits in `still_unreported_+4` (0.162–0.604), where it belongs.

**This is a statement about truncation and delay, not about deterioration in the response.** It is
also the single most important caveat on the round's headline: at the anchor, ~96.5% of the current
week's true cases are not yet in the confirmed count, which is why the +1 numbers band is wide
(360–1,082 over the 9-day block) and why the observed w/e 09-20 total of ≈489 is read as an indicator
of direction rather than as a measurement of level.

**Unverifiable from this repo, and said plainly.** The repo carries no onset-date series, so a
report-date reading cannot directly test an onset-cohort nowcast. The one testable implication is
consistent: the prior round predicted that a large unreported share of the 09-07…09-13 cohort would
surface in later report-date weeks, and the reported w/e 09-13 total came in at **572** against the
588.24 then projected — 2.8% *below*, i.e. the backfill did **not** exceed the projection. That is a
mild argument that the case-side μ should not be lengthened further than two-thirds of what Q
indicates, and it is why it was not.

---

## 8. Deliverable 3.3 — Spillover

`forecasts/all/spread/2026-09-22_full.csv` — **8 rows/neighbour + 8 ANY_NEIGHBOUR, 80 total.**

**Hazard model.** For neighbour *i*, `P(imported by +k) = E_draws[1 − (1 + w_i·ΔE_k/E)^(−α)]`, the
posterior-predictive of a Poisson hazard whose rate constant carries a **Jeffreys Gamma(α = 0.5,
rate = E)** posterior fitted to the record of **zero importations among the nine neighbours to date**.
`ΔE_k` is the **incremental** exportation pressure (in thousands of confirmed cases) between the
anchor and horizon k, built from the *simulated* DRC weekly incidence path of §4 so the DRC trajectory
automatically drives every neighbour's probability:

```
kernel  KER = [0.15, 0.55, 0.85, 1.00, 1.00, ...]   # share of a week's cases that have produced a
                                                    # DETECTED importation m weeks later
dE_k = sum_j  w_j * ( KER[k+j] - KER[j] )           # j = 0,1,2 : w/e 09-20 = 489, 09-13 = 572,
                                                    #             09-06 = 586
     + sum_{j=1..k} Lambda_j * KER[k-j]
```

Resulting ΔE (thousands of cases, expectation over draws): **0.527 / 1.020 / 1.488 / 1.948** against
0.592 / 1.223 / 1.856 / 2.483 last round — **−21.5% at +4**, entirely because the DRC path now
declines. Local transmission uses `q_i · E[1 − (1 + w_i·ψ_k·ΔE_k/E)^(−α)]` with
ψ = [0.15, 0.35, 0.62, 0.85] — a shift of roughly one serial interval (15.4 d, source 7) so an onward
generation cannot precede the importation.

**Absolute calibration — anchored on the realised base rate.** A week that ended *m* weeks before the
anchor has already delivered `KER[m]` of its importation hazard, so the not-yet-elapsed share of the
three most recent weeks is subtracted from the cumulative count:
`7.614 − [489×0.85 + 572×0.45 + 586×0.15]/1000 = 7.614 − 0.7610 = 6.8531` thousand cases. With
Σw = 3.875 the Poisson exposure is `E = 3.875 × 6.8531 = 26.5556`, and zero importations have been
observed over it. The Jeffreys posterior mean is `c_ref = 0.5/26.5556 = 0.018828` per 1,000 confirmed
cases per unit w (last round 0.02029 — a **−7.2%** fall, one more zero week banked on a larger
denominator). The retrospective posterior-predictive check is
`1 − (1 + 3.875×6.8531/26.5556)^(−0.5) = 1 − 2^(−0.5) = 0.2929`: we would have given a ~29% chance
that at least one of the nine had already recorded an importation, and observed the 71% branch.

**Connectivity weights w_i (relative, South Sudan = 1.00) and q_i — structural prior, evidence-based
where possible, flagged as a prior where not.** The active zone is eastern DRC / Ituri, which borders
Uganda and South Sudan; informal daily cross-border movement for trade, health care and family visits
is documented on that corridor (source 15: ~5,000 crossings per market day, ~2,000 on non-market days,
unofficial points of entry preferred *"because they had less or no restrictions: like absence of
health screening"*). `q_i` is lower where preparedness is stronger (Rwanda 0.25, Kenya 0.22, Tanzania
0.28) and higher where health systems are weakest (South Sudan 0.45, CAR 0.45). **The processed data
is national only, so the hotspot geography is a structural prior**, pinned by the one in-repo fact
that identifies it: Uganda's 15 realised importations place the epicentre adjacent to Uganda and
South Sudan. **Weights are unchanged from the prior round — nothing in this week's data changes the
corridor *ranking*; only the *level* moves, and it moves through ΔE and c_ref.**

| neighbour | w | q | imported +1 | imported +4 | local +4 |
|---|---|---|---|---|---|
| South Sudan | 1.00 | 0.45 | 0.0098 | **0.0347** | 0.0134 |
| Rwanda | 0.77 | 0.25 | 0.0076 | 0.0271 | 0.0058 |
| Tanzania | 0.50 | 0.28 | 0.0049 | 0.0178 | 0.0043 |
| Kenya | 0.45 | 0.22 | 0.0044 | 0.0161 | 0.0030 |
| Burundi | 0.34 | 0.35 | 0.0034 | 0.0122 | 0.0037 |
| Central African Republic | 0.32 | 0.45 | 0.0032 | 0.0115 | 0.0044 |
| Republic of the Congo | 0.20 | 0.35 | 0.0020 | 0.0073 | 0.0022 |
| Zambia | 0.16 | 0.28 | 0.0016 | 0.0058 | 0.0014 |
| Angola | 0.135 | 0.30 | 0.0013 | 0.0049 | 0.0013 |
| **ANY_NEIGHBOUR** | | | **0.0376** | **0.1297** | **0.0389** |

**P(ANY non-affected neighbour records an importation by +4) = 0.1297 — down 25.9% from last round's
0.1750, and the move is fully decomposed.** ΔE₄ fell **−21.5%** (the DRC path turned from mildly
rising to declining) *and* `c_ref` fell **−7.2%** (another zero week across a larger cumulative case
count). The probability depends on ΔE₄/E, which went 2.483/24.641 = 0.10075 → 1.948/26.556 =
**0.07336**, a change of **−27.2%**, compressed by the concave map to −25.9% in probability. **This is
the first round in which both terms move the same way**: last round a rising epidemic and a falling
hazard constant partly cancelled; this round a falling epidemic and a falling hazard constant
compound. Local transmission by +4 falls 0.0531 → **0.0389**.

**Two caveats stated rather than buried.** First, the reacceleration risk *does* enter, through
`E[ΔE]` over the 200,000 draws rather than the median path — but `1 − (1+x)^(−0.5)` is concave, so a
fatter upper tail is compressed. Second, each zero week mechanically lowers `c_ref`, which over enough
weeks would drive spillover toward zero even if the true hazard is not zero. The counterweight is the
heavy-tailed Jeffreys Gamma (α = 0.5 held fixed); the retrospective 0.293 check is the diagnostic that
this is still calibrated.

Uganda is excluded from the neighbour set (it is a source, not a neighbour), but its realised **15
importations** are the proof that the corridor mechanism is real; they are carried in the *relative*
weights, not in `c_ref`, because they occurred in May–June before border screening scaled.

Coherence at +4: max_i = 0.0347 ≤ ANY 0.1297 ≤ Σ_i = 0.1374 ✓ (local: 0.0134 ≤ 0.0389 ≤ 0.0395 ✓);
every series non-decreasing in k; local ≤ imported at every neighbour × horizon; all values interior
(min 0.0001, max 0.1297). ANY is computed from the **published, rounded** per-neighbour values, so
`ANY = 1 − ∏(1 − p_i)` is exact as printed (validator tolerance 5e-4).

---

## 9. Cross-deliverable coherence (the point of the combined pass)

Everything below is enforced by construction — the five deliverables read the same anchors and, for
four of the five, the **same 200,000 simulated paths in a single loop** (the regime tallies are
incremented on the same draw that produces the counts, so a_k, the reported counts, the Uganda blocks
and ΔE_k are all draw-aligned). The remaining two share one comonotone reporting-rate posterior.

### 9.1 Numbers ↔ turning points

The median weekly level path is **508 → 466 → 441 → 421 → 406**, i.e. **−5.1%/week**, declining at
every horizon and decelerating. The brief's rule for a growing median is "high
continued_trend/reacceleration and little peak_decline"; for a flattening median, "meaningful
plateau/peak_decline". A *declining* median is the mirror of the first case, and the published
distribution matches it:

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| declining regimes (continued_trend + peak_decline) | **0.60** | 0.60 | 0.58 | **0.57** |
| non-declining (plateau + reacceleration) | 0.40 | 0.40 | 0.42 | **0.43** |
| reacceleration alone (low, as the rule requires for a falling median) | **0.20** | 0.19 | 0.20 | 0.21 |

The median `a_k` (0.9347 / 0.9399 / 0.9448 / 0.9492) lies in `continued_trend` at every horizon, and
the modal published regime matches at +2/+3/+4 and ties at +1. The maximum single-regime probability
across the 16 DRC-case cells is **0.32** — no regime is allowed to dominate, because §3.6 cannot rule
out that a material part of the observed fall is a confirmation artifact. **The turn is read from the
data, not imposed**; what §5 *withholds* is any further acceleration of it, which is why the path
decelerates to −3.6%/week by +4.

### 9.2 Numbers ↔ underreporting

The ρ_DRC,cases 90% width rises **0.423 → 0.455 (+7.6%)**, and the ascertainment random walk in §4 is
*literally* `0.5 × CV(ρ_DRC,cases)`, which rises **0.0978 → 0.1044 (+6.7%)**. So the wider
underreporting posterior mechanically widens the numbers bands, exactly as the brief requires — and it
is the *same* signal (the ambiguous 23.6% fall in confirmation yield, §3.6/§6) that widened both, plus
σ(x₁) 0.110 → 0.115. Relative to the central level, the +1 90% band widens from 0.997× to **1.161×**.

The CFR path matches the case-vs-death ascertainment gap by arithmetic, not assumption: incremental
reported death:case = 1,140/1,924 = **0.4886**; corrected, 0.4886 × 0.674/0.735 = **0.4480**, inside
the BDBV historical band 0.30–0.50 (source 1) and below the West Africa outcome-based 0.708
(source 8). Equivalently, §6's ρ ratio 0.735/0.674 = **1.090** is exactly what converts the reported
0.4886 into the true 0.4480. **Both sides of that arithmetic moved this round and they moved
consistently**: φ₀ fell 0.496 → 0.476 (deaths falling faster than cases) *and* ρ_d/ρ_c fell
1.107 → 1.090 (§3.8's uniformly falling lagged ratios), and the corrected true CFR still lands within
0.001 of last round's 0.4469. That stability across a regime change is the check.

### 9.3 Late reporting ↔ underreporting

`still_unreported_+4` should be same-order-of-magnitude as, and typically ≥, `underreporting_rate` —
the recoverable delay must not be double-counted as permanent undercount, and after four weeks the
delay kernel is nearly exhausted so the residual should approach the permanent gap from above:

| country / metric | still_unreported_+4 | underreporting_rate | ratio |
|---|---|---|---|
| DRC cases | 0.358 | 0.326 | **1.098** |
| DRC deaths | 0.280 | 0.265 | **1.057** |
| Uganda cases | 0.192 | 0.190 | **1.011** |
| Uganda deaths | 0.129 | 0.128 | **1.008** |

All four are ≥ 1.000 and ≤ 1.098 — a slightly wider spread than last round's ≤ 1.045, because ρ is
drawn from the *same* §6 posterior inside the §7 kernel and both DRC delay means **lengthened**, so
at +4 the Gamma CDF is further from 1 and the residual sits further above 1 − ρ. The excess over
1.000 is exactly the un-exhausted tail of the delay distribution, and it is largest for DRC cases
(longest delay, μ = 11.8 d) and smallest for Uganda deaths (shortest, μ = 5.0 d), in the right order.

### 9.4 Late reporting ↔ numbers

`unreported_this_week` for DRC cases is **0.965** — the highest of the series, so the +1 band is
deliberately wide (360–1,082 over a 9-day block; 562 on a 7-day-equivalent basis, 1.161× the central
level) and the most recent week is read cautiously in *both* directions. This round that caution cuts
against the *decline*: the w/e 09-20 estimate of ≈489 is built on 5 observed days of a cohort that is
~96.5% truncated, which is precisely why the aligned weekly-Sunday ratio was cut from 0.16 to **0.14**
in the §3.5 ensemble while the fully-elapsed rolling-7 estimators carry 0.29 between them.

The same reading disciplines the *level*: because a lengthening delay mechanically deflates a
report-date week (§3.6, variant A), the observed rolling-7 fall of −15.2% is not taken at face value,
which is why x₁ is centred at 0.933 rather than at ĝ = 0.89467, and why L₀ = 508 is set **above** the
observed 501. The truncation channel and the regime-volatility channel point the same way — both argue
for wide near-term bands — and both argue against extrapolating the newest week.

### 9.5 Spillover ↔ the rest

Same affected set (DRC; Uganda), same anchors (7,614 / 3,676 at 2026-09-18), same hotspot read
(eastern DRC/Ituri, adjacent to Uganda and South Sudan — flagged as a structural prior in §8 because
the processed data is national only). The exportation pressure ΔE_k is built from the **same simulated
Λ path** that produces the §4 medians, so "rising numbers or reacceleration near a border lift that
neighbour's importation probability" holds mechanically in reverse: ΔE₄ fell −21.5% against last round
purely because the DRC path went from mildly rising to declining, and the surviving reacceleration
branch (§5, 0.21 at +4) enters through `E[ΔE]`. The offsetting −7.2% in `c_ref` is the Bayesian update
from another zero week and is reported explicitly rather than allowed to hide inside a headline.

Uganda is coherent across three deliverables from one set of draws: §4's 4-week P(≥1 new confirmed
case) = **0.2142**, §5's `1 − continued_trend(+4)` = **0.21**, and §8's exclusion of Uganda from the
neighbour set with the DRC→Uganda corridor carried in the relative weights. The §4 per-block
importation probabilities (0.0712 / 0.0543 / 0.0535 / 0.0530) **decline across the horizon**, tracking
the simulated DRC level path rather than moving independently — last round the same series rose
slightly, for the same reason with the sign reversed.

---

## 10. Self-check summary

Run: `python3 all_forecast_validate_all_2026-09-22.py` → **1,357 checks passed, 0 warnings,
0 failures.**

| deliverable | rows | checks |
|---|---|---|
| **Numbers** | 32 (**16/country**) | header and row layout byte-identical to 2026-09-15; interval ordering on all 32 rows; all medians non-negative integers; cumulative = anchor + Σ weekly-new **exactly** for all 4 country×metric ladders; every cumulative `lo90` ≥ anchor; cumulative medians non-decreasing; 90% width widens with horizon for new (7-day-equivalent) and cumulative; every zero-median *case* row keeps hi90 ≥ 1; cumulative CFR path 0.4834–0.4840 in the BDBV band; ascertainment-corrected true CFR 0.4480 in band |
| **Turning points** | 80 (**40/country**) | four regimes sum to **exactly 1.00** at all 16 country×metric×horizon cells; `continued_trend + any_substantial_change = 1`; `any_substantial_change = plateau + peak_decline + reacceleration`; death `any_substantial_change` ≤ case at every horizon (0.70/0.68/0.68/0.68 vs 0.70/0.69/0.68/0.68 for DRC); all 80 values strictly interior (min 0.01, max 0.96); non-monotone across horizons where the model says so |
| **Spillover** | 80 (**8/neighbour + 8 ANY**) | 9 neighbours + ANY_NEIGHBOUR, 8 rows each; non-decreasing in k for both events at all 10 entities; `local ≤ imported` at all 40 cells; `ANY = 1 − ∏(1−p_i)` exact as printed at all 8 cells; `max_i ≤ ANY ≤ Σ_i` at all 8; all interior |
| **Underreporting** | 12 (**6/country**) | no horizon or days_from_anchor column; interval ordering; `underreporting_rate` = 1 − reversed reporting-rate quantile and `underreporting_factor` = 1/reversed quantile verified at all five quantiles × 4 country-metrics (tolerances 2e-3, 1.1e-2); reporting_rate ∈ (0,1] with hi90 ≤ 0.970 < 1.0; Uganda underreporting ≤ DRC for both metrics; DRC 90% widths 0.455 / 0.400 (Uganda 0.335 / 0.285); rates 3 dp, factor 2 dp |
| **Late reporting** | 36 (**18/country**) | `Σ late + still₊₄ = unreported_this_week` exact at 3 dp for all 4 country-metrics; `still₊ₖ = u − Σ_{j≤k} late₊ⱼ` exact at every k; still_unreported non-increasing; all fractions ∈ [0,1]; horizon 0 keyed to `current_week_ending` = 2026-09-20 and +1..+4 to the four horizon week-endings; still₊₄ ≥ underreporting_rate with ratio ≤ 1.5 for all four |
| **Shared frame** | — | `forecast_date` = 2026-09-22 and `anchor_date` = 2026-09-18 in all 240 rows of all five CSVs; the (horizon → days_from_anchor, horizon_date) map is **identical** in numbers, turning_points and spread; `current_week_ending` = 2026-09-20 in all 36 late-reporting rows; all five headers byte-identical to the 2026-09-15 files and the row ordering (country, metric, type/event/quantity, horizon; neighbour order by descending imported +4) identical too; all horizon dates verified Sundays at the verified day offsets 9/16/23/30 |
| **Cross-deliverable (§9)** | — | still₊₄ ≥ underreporting_rate with ratio ∈ [1.008, 1.098] for all 4 country-metrics; declining median ⇒ declining regimes 0.57–0.60 at every horizon and reacceleration held at 0.19–0.21; ρ 90% width and the §4 ascertainment step both widened (+7.6% / +6.7%); ascertainment-corrected true CFR 0.4480 ∈ [0.30, 0.50]; Uganda §5 continued_trend(+4) = 0.79 matches §4's simulated 0.2142; spillover ANY(+4) = 0.1297 falls with the DRC path |

**Provenance.** Every outbreak figure traces to `data/processed/DRC_numerical_data_daily.csv`, its
metadata JSON, or the three Uganda files (§1.1) — derived in
`all_forecast_evidence_all_2026-09-22.py`. Every method parameter carries a cited source with a URL
and a 2026-09-22 access date (§1.2). No repair or reconstruction is applied to the data this round;
the only provenance qualification is that 2026-09-17 and 2026-09-18 come from the INSP sitrep PDF grid
rather than the maintained mirror (§2.1), and it is flagged at every point of use.

**The one thing that would most change this forecast.** The turn rests on five observed weekdays
(09-14…09-18) plus a two-day projection, against a suspect stock that moved the *other* way. If the
w/e 09-27 week comes in at or below ~430 confirmed cases **with** the isolation stock falling back
toward 830, the decline is real and broad and the regime distribution should collapse onto
`continued_trend` + `peak_decline`, with `reacceleration` cut below 0.12. If it comes in at or above
~570 **with** the isolation stock still near 900, the fall was a confirmation-throughput artifact —
§3.6's variant A was right, the backlog is about to release, and `reacceleration` should take the mass
now sitting in `continued_trend`. The published +1 90% interval (360–1,082 cases over the 9-day block,
i.e. 280–842 on a 7-day-equivalent basis) spans both, and the +1 upper bound is deliberately set 68%
above the central path for exactly this reason.
