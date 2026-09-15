# 2026 Bundibugyo EVD outbreak (DR Congo + Uganda) — complete forecast set

**`forecast_date` 2026-09-15 · `anchor_date` 2026-09-12 · one shared frame across all five CSVs**

## 0. Headline

**The rebound is confirmed on both streams, and it has stopped accelerating.** Last round's
central diagnostic problem — confirmations rising while deaths and the suspect stock did not —
has resolved in one week, and it resolved against the pure-throughput reading:

1. **Deaths caught up, hard.** The rolling-7 confirmed-death total went **264 (09-05) → 300
   (09-12), +13.6%**, and the rolling-7 death:case ratio recovered **0.4689 → 0.5034**. On matched
   days of the week the death rate went **37.71 → 42.86/day (+13.6%)** against cases
   **80.43 → 85.14/day (+5.9%)**. There is no licensed vaccine or therapeutic for Bundibugyo virus
   (CEPI, source 1), so lethality cannot have moved; a death stream that lags and then catches up
   is what a *real* rise in incidence (plus a clearing death-report backlog) looks like.
2. **The suspect stock rose with the confirmations this time.** Trailing-7 suspects-in-isolation
   **790.9 → 827.6 (+4.6%)** against matched confirmations **573 → 586 (+2.3%)**. Last round the
   stock was flat-to-falling against a +15.6% rise in confirmations; that asymmetry is gone.

But the *growth* has decelerated sharply. On the Sunday reporting grid the weekly series now reads
**640 (08-16) → 563 → 516 → 586 (09-06) → ≈588 (09-13)**: the rebound week was **+13.6%**, the
week after it is **+0.4%**. The rolling-7 has sat in a 571–600 band for seven consecutive days.

So the central path is a **plateau at a higher level**: weekly-equivalent
**593 → 608 → 618 → 621 → 622**, an average **+1.17%/week**, against a measured ensemble
ĝ = **+3.82%/week** and a delay-corrected bracket of **[+0.41%, +2.23%]/week** (§3.6) whose top
the adopted first step sits on. Rt proxy **1.085**; doubling time 129 days.

`plateau` is the modal single regime at +2/+3/+4 (0.28–0.29) with `continued_trend` within 0.01 at
+1, and `reacceleration` (0.24–0.26) and `peak_decline` (0.17–0.26) again carry near-equal mass —
the honest shape for an epidemic sitting just above threshold with no pharmaceutical lever.

---

## 1. Sources

### 1.1 Outbreak data — in-repo only (every outbreak figure below traces to these files)

| file | what is taken from it |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC daily cumulative confirmed cases / confirmed deaths / recovered / suspects-in-isolation, 2026-05-14 … **2026-09-12** (113 case rows, 113 death rows, 95 recovery rows) |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance: which days come from the maintained per-indicator GitHub CSVs vs the INSP PDF-grid fallback; `latest_date`/`latest_value` per indicator; `insp_gap_fallbacks`; `insp_fallback`; `github_parser_conflicts` |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new / cumulative confirmed cases, 2026-05-15 … 2026-07-28 (66 rows) |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda dashboard snapshot (deaths, recoveries, contacts, admissions, imported vs local, testing, screening) at 2026-07-21 and 2026-07-28 |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | `dashboard_as_of_date` 2026-07-28, `dashboard_updated_relative` "Updated 49 days ago" |
| `data/processed/outdated_INSP_reports.csv` | superseded-sitrep audit (3 rows; none touches the recent window) |
| `reasoning/2026-09-08_all-forecast-full.md` | the **prior**, used only for round-on-round comparison and scoring (§2.4) — not copied |

No figure in this document or in the five CSVs comes from the web or from memory.

**Scripts (all reproducible, seed 20260915):**

* `scripts/all_forecast_evidence_all_2026-09-15.py` — provenance screen, monotonicity, de-spiking,
  weekly aggregation, day-of-week projection of the incomplete current week, growth fits, CFR and
  φ diagnostics, truncation geometry, Uganda, Jeffreys exposures, prior-round scoring. Writes
  `scripts/_evidence_2026-09-15.json`.
* `scripts/delay_vs_incidence_decomposition_2026-09-15.py` — the §3.6 decomposition and its
  bracket, plus the delay-free corroboration.
* `scripts/all_forecast_full_all_2026-09-15.py` — one 200,000-draw Monte Carlo feeding numbers,
  turning points, spillover and Uganda, plus the comonotone reporting-rate posterior feeding
  underreporting and late reporting. Writes all five CSVs and `scripts/_forecast_2026-09-15.json`.
* `scripts/all_forecast_validate_all_2026-09-15.py` — 1,593 assertions; **1,593 passed, 0 failures.**

### 1.2 Method & parameter sources from the web (all re-accessed 2026-09-15)

1. **BDBV virulence and the absence of countermeasures** — CEPI, *Ebola Bundibugyo*,
   https://cepi.net/ebola-bundibugyo (fetched 2026-09-15, verbatim): *"Previous Bundibugyo outbreaks
   in 2007 and 2012 have had case fatality rates of 30 percent and 50 percent respectively"*;
   *"There are no licensed vaccines for Bundibugyo virus."* → the historical CFR band **0.30–0.50**
   used in §4/§6, external confirmation of the brief's no-pharmaceutical-decline assumption, and the
   load-bearing premise of §0 point 1 (lethality cannot move in a week, so a *recovering* reported
   death:case ratio is an ascertainment/backlog signal about the level, not about biology).
2. **Sub-epidemic / stable-incidence dynamics — the shape this round is forecasting** — Chowell,
   Tariq & Hyman, *A novel sub-epidemic modeling framework for short-term forecasting epidemic
   waves*, BMC Medicine 2019, https://pmc.ncbi.nlm.nih.gov/articles/PMC6704534/ /
   https://pubmed.ncbi.nlm.nih.gov/31438953/ (fetched 2026-09-15, verbatim): the framework supports
   *"stable incidence patterns with sustained or damped oscillations"*; applied to the DRC Ebola
   epidemic it found **4 sub-epidemics** of relatively consistent size with the decline parameter *q*
   *"estimated to be very low, suggesting a stable incidence pattern"*; it beat the logistic model on
   mean interval score and 95% coverage (**DRC Ebola: MIS 89.6 vs 463.2; coverage 75% vs 28.1%**).
   → **the primary methodological input this round.** A mid-outbreak DRC-EVD epidemic that settles
   at a stable level after a wave, rather than declining monotonically, is the *documented default*.
   It is why the forward path plateaus at the new, higher level instead of either compounding the
   measured +3.8% or resuming the decline, and why `plateau` is modal in §5.
3. **Resurgence after an apparent turn, and the limits of models** — *Multi-model forecasts of the
   ongoing Ebola epidemic in the Democratic Republic of Congo, March–October 2019*, J R Soc
   Interface, https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568/ (fetched 2026-09-15, verbatim):
   *"The multiple Ebola resurgences associated with these instabilities have resulted in a multimodal
   incidence pattern"*; *"In February 2019, a sharp increase in cases and transmission was observed,
   coinciding with deteriorating security, targeted attacks on response teams"*; *"None of the models
   employed here would have anticipated the 2019 disease resurgence, but, when applied from the start
   of the resurgence, they can be used to forecast the following trajectory in real time"*;
   *"Short-term predictions like those presented assist public health workers with decisions regarding
   targeted interventions, resource allocation, and preparation for healthcare settings."*
   → the warrant for keeping `reacceleration` at 0.24–0.26 rather than letting the deceleration
   collapse it, **and** for tracking rather than extrapolating a rebound once it has started.
4. **Reporting delays in a DRC EVD epidemic shorten as the response scales — the mechanism behind
   §3.6 and §6** — Kaur, Chowell et al., *Assessing reporting delays and the effective reproduction
   number: The Ebola epidemic in DRC, May 2018–January 2019*, Epidemics,
   https://www.sciencedirect.com/science/article/pii/S175543651830166X (abstract confirmed via search
   index 2026-09-15, verbatim): *"The average reporting delay exhibited an 81.1% decline from a mean
   of 17.4 weeks (95% CI 13–24.1) in May 2018 to 3.3 weeks (95% CI 2.7–4.2) in September 2018"*; the
   epidemic *"showed a two-wave pattern"*. → **new this round.** Direct precedent that (a) the
   reporting delay in a DRC EVD response falls substantially over months, so a falling μ is expected
   rather than suspicious, and (b) a two-wave pattern in a single DRC EVD epidemic is documented — a
   trough followed by a second rise is not an artifact by default.
5. **Short-term EVD forecasting model choice** — *The RAPIDD ebola forecasting challenge: Synthesis
   and lessons learnt*, Epidemics,
   https://www.sciencedirect.com/science/article/pii/S1755436517301275 /
   https://pubmed.ncbi.nlm.nih.gov/28958414/ (confirmed via search index 2026-09-15, verbatim):
   *"Ensemble predictions based on a Bayesian average of the 8 participating models outperformed any
   individual model"*; *"the top performing models for short-term weekly incidence were reactive
   models with few parameters, fitted to a short and recent part of the outbreak"*; *"There was no
   relationship between model complexity and prediction accuracy"*; the scenario *"mirroring an
   uncontrolled Ebola outbreak with substantial data reporting noise - was poorly predicted by all
   modeling teams"*. → justifies the simple AR(1)-on-log-growth reactive model and the **ensemble**
   of trailing-window growth estimators (§3.5) rather than any single fit, and the fat bands.
6. **Real-time EVD forecasting: calibration horizon and the direction of the typical error** —
   *Assessing the performance of real-time epidemic forecasts: a case study of Ebola in the Western
   Area region of Sierra Leone, 2014-15*, https://pmc.ncbi.nlm.nih.gov/articles/PMC6386417/
   (fetched 2026-09-15, verbatim): *"the forecasts tended to overestimate the number of cases to be
   expected in the following weeks, as did most other forecasts generated during the outbreak"*, with
   **12% bias at 1 week ahead, 20% at 2 weeks, 30% at 3 weeks**; calibration p = 0.26 (1 wk),
   0.14 (2 wk), **0.03 (3 wk)**, **<0.01 (4+ wk)**. → why the 90% bands widen sharply beyond +2 and
   why long-window estimators are deliberately kept at low weight.
7. **EVD epidemiological parameters** — *Ebola virus disease mathematical models and epidemiological
   parameters: a systematic review*, Lancet Infect Dis 2024,
   https://www.thelancet.com/article/S1473-3099(24)00374-8/abstract /
   https://pubmed.ncbi.nlm.nih.gov/39127058/ (1,280 parameters, 295 models, 522 papers; confirmed via
   search index 2026-09-15, verbatim): *"Random effect estimates were 15.4 days (95% CI 13.2-17.5) for
   the serial interval and 8.5 (95% CI 7.7-9.2) for the incubation period"*, *"9.3 (95% CI 8.5-10.1)
   days for the symptom-onset-to-death delay and 13.0 (95% CI 10.4-15.7) days for
   symptom-onset-to-recovery"*. Used for (a) the Wallinga–Lipsitch Rt proxy, (b) the case→death lag
   in §4, (c) the one-generation shift in the local-transmission kernel in §8.
8. **Generation-time SD and the outcome-based CFR benchmark** — WHO Ebola Response Team, *Ebola Virus
   Disease in West Africa — The First 9 Months of the Epidemic and Forward Projections*, NEJM 2014,
   https://www.nejm.org/doi/full/10.1056/NEJMoa1411100 (confirmed via search index 2026-09-15,
   verbatim): *"The case fatality rate was estimated at 70.8% (95% confidence interval [CI], 69 to 73)
   among persons with known clinical outcome of infection"*; *"The serial interval was 15.3 days"*.
   GT SD 9.3 d gives the gamma shape used in the Rt proxy (k = 2.7421, θ = 5.6162 d).
9. **Sub-exponential growth / two-sided damping** — Viboud, Simonsen & Chowell, *A generalized-growth
   model to characterize the early ascending phase of infectious disease outbreaks*, Epidemics 2016,
   https://arxiv.org/abs/1512.01389 (fetched 2026-09-15, verbatim): West African Ebola districts
   *"revealed substantial growth variations (mean p=0.59, range: 0.14-0.97)"*; mechanisms are
   *"heterogeneity in contact structures or risk groups, reactive behavior changes, or the early onset
   of interventions strategies"*. → damping applies in **both** directions; part of why the measured
   +3.82% is not compounded forward.
10. **Right-truncation biases recent trends, and biases them downward** — *Increasing situational
    awareness through nowcasting of the reproduction number*, Frontiers in Public Health 2024,
    https://www.frontiersin.org/journals/public-health/articles/10.3389/fpubh.2024.1430920/full
    (fetched 2026-09-15, verbatim): *"the right-truncation of incidence curves makes the following two
    questions of critical importance for real-time monitoring purposes"*; the surveillance system
    studied took *"about 6 days (median over the study period; 95% quantile: 5–8 days) from symptom
    onset to record at least 50% of all cases, and about 13 days (95% quantile: 7–17 days) to record
    at least 90%"*. → the delay-**shape** benchmark used in §7.
11. **Right-truncation / nowcasting formalism** — *Nowcast-It: A Practical Toolbox for Real-Time
    Adjustment of Reporting Delays in Epidemic Surveillance*, Viruses 2025,
    https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/ (fetched 2026-09-15, verbatim): the toolbox
    *"employs survival analysis techniques and uses point estimation based on reverse-time hazards"*
    and handles non-stationarity through *"a variable reporting delay window"*, selecting the
    *"most recent reporting periods (assuming relatively stable reporting delay patterns in the most
    recent reporting time periods)"*; it *"does not require prior distributions or sampling
    algorithms"*. §7 is that construction in closed form.
12. **Underreporting magnitude in an African EVD epidemic** — Dalziel et al., *Unreported cases in
    the 2014-2016 Ebola epidemic*, PLOS NTD 2018, https://pmc.ncbi.nlm.nih.gov/articles/PMC5806896/
    (fetched 2026-09-15, verbatim): Western Area Urban reporting rate on Oct 20, 2014 was
    *"0.68 (credible interval: {0.45, 0.73})"*, rising to *"0.96 (credible interval: {0.93,0.98})"* by
    Jan 5, 2015; same-date estimates elsewhere 0.55 (Western Area Rural), 0.27 (Bombali), 0.33 (Bo);
    *"Reporting rates increased over the course of the epidemic in all districts in the data, so that
    by March 30, 2015, reporting rates in all districts were estimated to be at or above"* 0.83.
    Primary external calibration for §6.
13. **Outcome ascertainment is itself incomplete** — *Case Fatality Ratio Estimates for the 2013–2016
    West African Ebola Epidemic: Application of Boosted Regression Trees for Imputation*, Clin Infect
    Dis 2020, https://academic.oup.com/cid/article/70/12/2476/5536742 (fetched 2026-09-15, verbatim):
    *"44% of survival outcomes were unreported"*; adjusted CFR *"82.8% (45.6–85.6%)"*. → why this
    outbreak's resolved-outcome CFR of 0.670 cannot be read at face value in either direction.
14. **Historical analogue for magnitude and cross-border export** — North Kivu/Ituri 2018–20, CDC
    MMWR, https://www.cdc.gov/mmwr/volumes/68/wr/mm6850a3.htm (fetched 2026-09-15, verbatim):
    *"As of November 17, 2019, a total of 3,296 Ebola cases and 2,196 (67%) deaths were reported"*;
    *"On June 11, 2019, the Uganda Ministry of Health reported a patient with confirmed Ebola who had
    traveled to DRC for a funeral and then back to Kasese district in eastern Uganda"* — three family
    members, all fatal, **no further cases in Uganda after June 12, 2019**. Base rate for §8. The
    present outbreak is already **2.18× larger in cases** than North Kivu's 16-month total
    (7,200 vs 3,296), which is why §4 imports North Kivu's *structure* but none of its magnitudes.
15. **Cross-border risk structure** — *Cross border population movements across three East African
    states*, PLOS Global Public Health,
    https://journals.plos.org/globalpublichealth/article?id=10.1371%2Fjournal.pgph.0002983
    (fetched 2026-09-15, verbatim): *"on average, 5000 persons pass through porous borders per market
    day, and around 2000 persons on non-market days for casual work"*; unofficial points of entry
    *"had less or no restrictions: like absence of health screening, immigration check points"*;
    *"the Lwakhakha border line is so porous; there are over 20 other routes through the border where
    people cross"*. → structural basis for the corridor weights `w_i` in §8.

---

## 2. Shared frame (identical in every CSV that carries the field)

### 2.1 Dates

* `forecast_date` = **2026-09-15** (Tuesday, from run context).
* `anchor_date` = **2026-09-12** (Saturday) — the latest date carrying **both** confirmed cases and
  confirmed deaths. One anchor date is used for every CSV.
* **Provenance caveat, stated up front.** The maintained per-indicator GitHub CSVs reach
  **2026-09-10** (cases 7,022 / deaths 3,398 / recovered 1,671 / isolation 837). **2026-09-11 and
  2026-09-12 come from the INSP PDF-grid fallback** (sitreps n°120 and n°121,
  https://insp.cd/sitrep-n121-mvebdb-12-09-2026/). Those are the *national MoH primary source* — the
  GitHub repo is a maintained mirror of the same sitreps that has not yet caught up — so under the
  brief's "WHO/national MoH over aggregators" rule they are used, and the anchor is 09-12. Two guards
  are applied: (i) the 09-12 grid returned `national_cumulative_recovered_cases = 7`, an obvious
  mis-parse against 1,671 on 09-10; the upstream pipeline already dropped it, so **the recovered and
  isolation series end 2026-09-10** and every diagnostic built on them is keyed there and labelled;
  (ii) the two grid increments are checked against the recent daily rate — **+91 and +87 cases,
  +39 and +38 deaths** against a trailing mean of 85.1 and 42.9 — entirely in range, no repair
  applied. **No label repair is applied anywhere this round.**
* **Week-ending is Sunday — verified in the evidence script**: 2026-09-13, 09-20, 09-27, 10-04 and
  10-11 are all Sundays. DRC reports daily; I aggregate to Sunday week-endings (WHO/AFRO convention).
* Horizons = the next four Sunday week-endings **on/after** `forecast_date`:

  | horizon | `horizon_date` | `days_from_anchor` | block covered | block length |
  |---|---|---|---|---|
  | `+1` | **2026-09-20** | **8** | 2026-09-13 … 09-20 | **8 days** |
  | `+2` | **2026-09-27** | **15** | 2026-09-21 … 09-27 | 7 days |
  | `+3` | **2026-10-04** | **22** | 2026-09-28 … 10-04 | 7 days |
  | `+4` | **2026-10-11** | **29** | 2026-10-05 … 10-11 | 7 days |

  `+0` ≡ `anchor_date`, so cumulative = anchor + running sum of increments.
* **The `+1` increment spans 8 days, not 7** — forced by the requirement that the increments tile
  `[anchor_date, +4]`. It matters when reading the CSV: the `+1` new-case median of **695 is 608 on a
  7-day-equivalent basis**. All weekly-equivalents are printed in §4.
* `current_week_ending` (late reporting) = **2026-09-13** — the reporting week 2026-09-07 … 09-13, the
  one the anchor sits in, **one day before its end** (per-onset-day ages 5, 4, 3, 2, 1, 0, 0; mean
  cohort age **2.14 days**, §7). Identical geometry to the prior round.

### 2.2 Affected countries

**DRC and Uganda.**

* **DRC**: active transmission, plateaued at a level ~15% above the 2026-08-28 trough. 85.14
  confirmed cases/day over the seven clean days 2026-09-06…09-12 against 80.43/day over the matching
  seven days of the previous week (ratio 1.0586), itself up from 75.29/day (1.0683) and down from
  81.29/day (0.9262) in the two weeks before that. The trough was 2026-08-28 (rolling-7 = 487).
* **Uganda**: chain **contained but not formally closed**. Last new confirmed case **2026-06-21**
  (**86 days** before `forecast_date`, 83 before the anchor), 37 consecutive *observed* zero
  reporting days to 2026-07-28, **0** active contacts under follow-up, **0** current admissions, all
  20 cases resolved (18 recoveries + 2 deaths), 821 of 831 listed contacts completed 21-day
  follow-up, 594 of 604 alerts verified, 5,465 travellers screened, 3,525 persons tested. The 42-day
  WHO threshold measured from the last case report passed on ~2026-08-02, but the repo contains no
  end-of-outbreak declaration, so under the brief's "contained-but-not-closed still counts" rule
  Uganda stays in the affected set. The residual risk mechanism is almost entirely **fresh
  importation from DRC**.
* No medevac-only country qualifies.

### 2.3 Anchors

| country | metric | anchor value | source |
|---|---|---|---|
| DRC | cases | **7,200** | `DRC_numerical_data_daily.csv`, 2026-09-12 — INSP sitrep n°121 grid, no repair |
| DRC | deaths | **3,475** | same row, same provenance |
| Uganda | cases | **20** | `numerical_data_uganda_cases.csv`, 2026-07-28, carried forward 46 d |
| Uganda | deaths | **2** | `numerical_data_uganda_numerical_values.csv`, 2026-07-28, carried forward |

Carrying Uganda forward to 2026-09-12 is required to keep one `anchor_date` across all five CSVs and
is justified by 37 consecutive observed zero days, 0 active contacts and 0 admissions. It is
nonetheless an *assumption*, and it is priced twice: the Uganda importation hazard in §4 is set from
the **midpoint** of the full-elapsed and observed-only Jeffreys estimates (which now diverge more, so
the midpoint falls), and Uganda's reporting rate in §6 is nudged **down again** (0.822 → 0.816)
because the dashboard staleness has grown 42 d → **49 d**.

Neighbour set = (DRC ∪ Uganda land borders) minus the affected set: **Republic of the Congo, Central
African Republic, South Sudan, Rwanda, Burundi, Tanzania, Zambia, Angola, Kenya** (9). Unchanged,
because the affected set is unchanged.

Intervals throughout: 50% = 25th/75th, 90% = 5th/95th, ascending everywhere.

### 2.4 Scoring the 2026-09-08 prior — and the correction it forces

The prior's `+1` horizon was 2026-09-13 over the 8-day block 2026-09-06 … 09-13. Seven of those eight
days are now directly observed; the 09-13 Sunday is day-of-week-projected using the last three
Sundays' factors (0.870, 0.800, 0.980 → mean **0.883** for cases; 0.881, 1.011, 1.293 → **1.062** for
deaths), giving w/e 09-13 = **588.2 cases / 293.5 deaths**.

| quantity | prior median [50%] (90%) | observed | verdict |
|---|---|---|---|
| DRC cumulative confirmed cases @ +1 | 7,263 [7,144–7,407] (7,006–7,672) | **7,274** | inside 50%, **+0.15%** |
| DRC new confirmed cases, 8-d block | 659 [540–803] (402–1,068) | **670** | inside 50%, **+1.7%** |
| DRC cumulative confirmed deaths @ +1 | 3,493 [3,435–3,564] (3,368–3,702) | **3,520** | inside 50%, **+0.76%** |
| DRC new confirmed deaths, 8-d block | 318 [260–389] (193–527) | **345** | inside 50%, **+8.5%** |
| prior's regime call at +1 | continued_trend **0.28**; plateau 0.29; reacceleration 0.25; peak_decline 0.18 | realised a₁ = (588.2/563)^(7/8) = **1.0391** (ln = +0.0384) → the prior's **continued_trend** band | landed in the near-modal branch |

**Diagnosis: the prior was well calibrated on level and on regime, and its one systematic miss was on
the death side.** All four level forecasts landed inside the 50% interval, and the realised regime
fell in a branch the prior gave 0.28 — against 0.11 for the branch that realised last round. The
deliberate re-cut of the regime taxonomy into a near-balanced two-sided spread is vindicated and is
**retained unchanged in structure**, only re-centred.

Two things it got wrong, and both push the same way:

* **The hedge was too aggressive downward.** The prior set x₁ at the *top* of its delay-corrected
  bracket, +1.00%/week, against ĝ = +2.45%. The realised a₁ was **+3.91%** — above the hedge, and
  essentially at ĝ. One observation is not a law, but combined with the fact that the death stream
  subsequently confirmed the rise, it argues for a **lighter hedge**.
* **Deaths were under-forecast by 8.5%.** The prior's φ₀ = 0.482 sat below every recent weekly solve
  and the death-side delay was widened on the assumption that deaths were being reported later. The
  deaths then arrived. φ₀ rises to **0.496** and the death-side delay μ is pulled back in (§7).

Five material revisions follow, each documented at its point of use:

1. **Growth read: 1.02451/week → 1.03823/week** (§3.5). Rt proxy 1.054 → **1.085**. The published
   median weekly-equivalent path goes from +0.36%/week to **+1.17%/week**.
2. **The hedge from ĝ is lighter: −1.6 pp** (ĝ 1.03823 → x₁ 1.022) against last round's −1.4 pp on a
   smaller ĝ, and this round *all three* variants of the delay decomposition are **positive**
   ([+0.41%, +2.23%]/week, §3.6) where last round's bracket straddled zero.
3. **Underreporting revised UP again but by less** (DRC cases 0.658 → **0.666**, deaths
   0.728 → **0.737**): outcome ascertainment improved (no-outcome share 28.48% → **27.81%**) and the
   queue shortened (Q 10.11 → **9.72**), but the detection ceiling tightened again (isolation slots
   per weekly case 1.444 → **1.389**) and the last two days of data are PDF-grid fallbacks (§2.1).
4. **Late reporting: the death-side delay is pulled back in** (μ 7.9 → **7.6 d**, CV 0.88 → 0.85)
   because the deaths the prior round assumed were "late" have now been reported. The case-side μ
   shortens marginally further (10.6 → **10.3 d**).
5. **Spillover falls slightly** (ANY imported by +4: 0.1807 → **0.1750**, −3.2%) — decomposed in §8:
   exportation pressure ΔE₄ rose **+5.8%** (2.347 → 2.483 thousand cases) while the Jeffreys hazard
   constant fell **−8.8%** (c_ref 0.02224 → **0.02029**, another zero week banked across a larger
   cumulative case count).

---

## 3. Epidemiological read of the data

### 3.1 Data-quality screen — clean, with one provenance qualification

| check | result |
|---|---|
| cumulative cases monotone | 113 observations, **0 violations** |
| cumulative deaths monotone | 113 observations, **0 violations** |
| cumulative recovered monotone | 95 observations, **0 violations** |
| hard constraint `deaths + recovered ≤ cases` | **never violated** |
| calendar days with no row | 2026-05-15, 05-16, 06-12, 06-26, 06-28, 07-16, 07-28, 07-29 (all ≥ 45 d old) |
| rows present but cases/deaths missing | **2026-08-05 only** (the sitrep-outage day) |
| consecutive directly-observed daily increments ending at the anchor | **37** (2026-08-07 → 09-12) |
| label repair applied this round | **none needed** |
| qualification | 2026-09-11 and 2026-09-12 are INSP PDF-grid fallbacks, not maintained-CSV rows (§2.1); the 09-12 grid mis-parsed *recovered* and the pipeline dropped it |

**Retired diagnostics.** `national_cumulative_suspected_cases` (frozen at 270 since 2026-08-04),
`national_cumulative_suspected_deaths` (frozen since 2026-07-11) and
`national_suspected_cases_under_investigation` (frozen at 13,393 since 2026-08-04) all stopped
updating and stay retired. The **isolation stock** updates daily to 2026-09-10 and is used instead —
it is the load-bearing independent signal in §0 and §3.6, keyed two days before the anchor.

**Two batch days are de-spiked, both far from the anchor.** The automated screen (increment > 3× the
7-day centred median of neighbouring increments) finds exactly two: **2026-05-28** (+85 cases vs
median 19; excess +66, no death excess — the early ramp) and **2026-07-22** (+369 cases vs median 79,
+236 deaths; excess **+290 cases / +196 deaths**, implied batch CFR 236/369 = **0.640** — a
retrospective reclassification of community deaths, not a transmission event). All growth estimation
uses the de-spiked series. The 07-22 batch also calibrates the forward backlog term: 356 cases and
191 deaths over the 17.29 outbreak weeks to the anchor ⇒ **20.6 cases/week** and **11.0 deaths/week**
of *historic* backlog.

### 3.2 De-spiked weekly series (week ending Sunday) — the headline finding

| week ending | new confirmed cases | wk/wk | new confirmed deaths | wk/wk | deaths ÷ same-week cases |
|---|---|---|---|---|---|
| 2026-07-12 | 339.0 | 1.058 | 198.0 | 1.399 | 0.584 |
| 2026-07-19 | 460.0 | 1.357 | 248.0 | 1.253 | 0.539 |
| 2026-07-26 | 549.0 (raw 839) | 1.193 | 274.0 (raw 470) | 1.105 | 0.499 |
| 2026-08-02 | 540.0 | 0.984 | 270.0 | 0.985 | 0.500 |
| 2026-08-09 | 579.0 | 1.072 | 304.0 | 1.126 | 0.525 |
| 2026-08-16 | **640.0** | **1.105** | 367.0 | 1.207 | 0.573 |
| 2026-08-23 | 563.0 | 0.880 | 302.0 | 0.823 | 0.536 |
| 2026-08-30 | **516.0** | **0.917** | 270.0 | 0.894 | 0.523 |
| 2026-09-06 | **586.0** | **1.136** | 276.0 | 1.022 | 0.471 |
| 2026-09-13 | **≈588.2** | **1.004** | **≈293.5** | **1.063** | **0.499** |

Every endpoint through 09-06 is now **directly observed** — including w/e 09-06, which the prior
round had to project at 572.2 and which came in at **586** (the projection was 2.4% low, the same
direction as the Sunday-factor drift). The w/e 09-13 row has **6 of 7 days observed** — cases
09-07…09-12 = 7,200 − 6,686 = **514** over 6 days (85.67/day), deaths = 3,475 − 3,226 = **249**
(41.50/day) — with only the 09-13 Sunday projected (+74 cases, +45 deaths).

**The peak of wave 1 was the week ending 2026-08-16 (640). Two weeks fell to 516. The rebound week
gained +13.6% to 586. The week after it gained +0.4%.** And the case and death streams have
re-coupled: deaths +6.3% this week after +2.2% last week, with D/C back to 0.499.

sd of the weekly log-ratios: **0.1120** over the last 5 weeks, **0.1063** over the last 8.

### 3.3 The trough, and the flattening of the rolling-7

| date | rolling-7 cases | ratio vs 7 d earlier | rolling-7 deaths | ratio | D/C |
|---|---|---|---|---|---|
| **2026-08-28** | **487** | **0.792** | 256 | 0.767 | 0.526 |
| 2026-09-05 | 563 | 1.068 | 264 | 0.981 | 0.469 |
| 2026-09-06 | 586 | 1.136 | 276 | 1.022 | 0.471 |
| 2026-09-07 | 571 | 1.077 | 260 | 0.890 | 0.455 |
| 2026-09-08 | 593 | 1.104 | 271 | 0.919 | 0.457 |
| 2026-09-09 | 600 | 1.095 | 277 | 0.969 | 0.462 |
| 2026-09-10 | 586 | 1.023 | 303 | 1.118 | 0.517 |
| 2026-09-11 | 591 | 1.024 | 303 | 1.114 | 0.513 |
| **2026-09-12** | **596** | **1.059** | **300** | **1.136** | **0.503** |

Two things to read off this table. First, **the case level has stopped climbing**: the last seven
rolling-7 values are 586, 571, 593, 600, 586, 591, 596 — a 29-unit band around ~589 with a log-linear
slope of only **+2.7%/week** (the 7-day fit in §3.4). Second, **the death side turned on 2026-09-10**:
the rolling-7 death ratio jumped from 0.969 to 1.118 in one day and has stayed above 1.11, which is
the delayed arrival of the deaths belonging to the rebound week — exactly what the prior round said
would have to happen if the rise were real, and did not price into its φ.

### 3.4 Growth is estimated on the ROLLING 7-DAY TOTAL

Retained because it is day-of-week balanced by construction: `S(t) = C(t) − C(t−7)`. Log-linear fits
on `ln S(t)` ending at the anchor:

| window | cases (weekly ratio, 95% CI) | deaths |
|---|---|---|
| **7 d** | **1.0273** [0.9879–1.0683] | 1.1817 [1.0733–1.3011] |
| 10 d | **1.0359** [1.0127–1.0596] | 1.1077 [1.0453–1.1739] |
| 14 d | **1.0745** [1.0537–1.0958] | 1.0265 [0.9792–1.0762] |
| 21 d | **1.0608** [1.0381–1.0840] | 1.0120 [0.9850–1.0397] |
| 28 d | **0.9866** [0.9601–1.0138] | 0.9465 [0.9214–0.9722] |

The window dependence *is* the finding again, but with the sign of the problem reversed from last
round: **the 14-day and 21-day windows both start at or just after the 2026-08-28 trough, so they
measure the rebound off the trough (+7.5% and +6.1%/week), not the current rate**, while the 7-day
and 10-day windows — which see only the post-rebound period — read +2.7% and +3.6%. The 28-day window
averages the whole wave-1 decline and the rebound to −1.3%. None of these is "the" current rate; the
ensemble resolves it, and the two trough-straddling fits are explicitly down-weighted.

### 3.5 Adopted current-regime estimate ĝ = 1.03823/week (Rt proxy 1.085)

An ensemble over trailing windows combined in logs (RAPIDD, source 5: a Bayesian average of simple
reactive models beats any single one). All entries are **weekly** ratios:

```
0.16 x ln(1.00382) = +0.000610   # weekly-Sunday 1-week ratio 588.24/586 (aligned weeks, newest)
0.15 x ln(1.02730) = +0.004040   # 7-day rolling-7 log-linear fit (newest dow-balanced trend)
0.13 x ln(1.03588) = +0.004583   # 10-day rolling-7 log-linear fit
0.12 x ln(1.05861) = +0.006835   # 1-week rolling-7 ratio 596/563
0.10 x ln(1.06345) = +0.006152   # 2-week rolling-7 ratio (596/527)^(1/2)
0.09 x ln(1.06771) = +0.005896   # weekly-Sunday 2-week ratio (588.24/516)^(1/2)
0.08 x ln(1.07454) = +0.005751   # 14-day rolling-7 log-linear fit (straddles the trough; capped)
0.08 x ln(1.01557) = +0.001236   # 3-week rolling-7 ratio (596/569)^(1/3)
0.05 x ln(1.06084) = +0.002953   # 21-day rolling-7 log-linear fit (straddles the trough; capped)
0.04 x ln(0.98658) = -0.000540   # 28-day rolling-7 log-linear fit
                           sum = +0.037516  ->  g_hat = 1.03823/wk
```

The weighting rule, stated so it is auditable: **the two estimators that are simultaneously newest
and day-of-week balanced carry the most weight** (aligned weekly-Sunday ratio 0.16 and the 7-day
rolling-7 fit 0.15, 0.31 combined); the two that mechanically measure the rebound *off the trough*
rather than the current rate are capped at 0.08 and 0.05 (0.13 combined, against the 0.19 an
equal-weight scheme would give them); the long 28-day window is held to 0.04 because source 6 is
explicit that long-window extrapolation is where EVD forecasts lose calibration.

Note the estimator spread is a feature, not noise: the **aligned** weekly pair says +0.4% and the
**anchor-trailing** rolling-7 pair says +5.9%, and they differ only by a one-day shift of the window,
because the anchor is a Saturday and the Sunday increments are the most volatile day (dow factors
0.831, 0.870, 0.800, 0.980 across four weeks).

Wallinga–Lipsitch gamma proxy with the reviewed EVD generation time (mean 15.4 d, SD 9.3 d ⇒
k = 2.7421, θ = 5.6162 d): r = ln(1.03823)/7 = **+0.005359/day** ⇒ **Rt ≈ 1.085**, doubling time
ln(2)/0.005359 = **129 days**. Rt has gone 1.229 (08-18) → 1.061 (08-25) → 0.812 (09-01) → 1.054
(09-08) → **1.085** (09-15) across the prior reasoning files.

**σ(x₁) = 0.110**, between the 5-week empirical weekly log-ratio sd (0.1120) and the 8-week (0.1063),
and essentially unchanged from last round's 0.112. The regime has now changed sign twice in five
weeks; that is priced.

Death-side ensemble under the identical weights would give a *higher* ĝ (the 7- and 10-day death fits
are 1.18 and 1.11); the death path is not modelled independently — it is a lagged blend of the *same*
latent case path (§4), which is what makes the death regime the case regime smoothed and guarantees
the brief's "death ≤ case" constraint. The catch-up is instead carried in φ₀ (§3.8).

### 3.6 Is the level rise real? — this round, yes, and the bracket is now entirely positive

`scripts/delay_vs_incidence_decomposition_2026-09-15.py`.

**The delay-free evidence (no model, no algebra).**

| signal | reading | last round's reading |
|---|---|---|
| suspected-in-isolation stock, trailing-7 | 812.71 → **827.57** (**+1.8%**) vs matched confirmations +2.3% | 821.43 → 812.71 (−1.1%) vs confirmations +15.6% |
| same, week-over-week trailing-7 means | 790.86 → **827.57** (**+4.6%**) vs matched confirmations 573 → 586 (**+2.3%**) | stock flat, confirmations +10.9% |
| matched days of the week, cases | 80.43 → **85.14**/d (**+5.9%**) | +7.9% |
| matched days of the week, deaths | 37.71 → **42.86**/d (**+13.6%**) | **−18.6%** |
| rolling-7 death:case ratio | 0.4689 → **0.5034** | 0.523 → 0.469 |
| confirmed cases with no recorded outcome | 28.48% → **27.81%** (at 09-10) | 29.54% → 28.48% |

**Both independent streams moved with the confirmations this week; last round neither did.** Because
lethality cannot change in a week (source 1), a death stream that rises 13.6% one week after a case
rise of 13.6% is the signature of real incidence plus a clearing death-report backlog, not of case
throughput alone. The throughput reading is therefore **downgraded, not discarded** — a flat stock
against +2.3% confirmations still leaves some room for it.

**The magnitude decomposition, and it is now one-signed.** μ = 3 + 0.75·Q with
Q = (isolation stock)/(confirmations per day). Three defensible window choices:

| window pair | μ (d) | dμ/week | mechanical factor (7−dμ)/7 | raw g | delay-corrected g |
|---|---|---|---|---|---|
| anchor-trailing 09-05 vs 09-12 | 10.579 → 10.290 | −0.289 | 1.0412 | 1.0586 | **1.0167** (+1.67%/wk) |
| Sunday weeks 09-06 vs 09-13 | 10.288 → 10.414 | +0.127 | 0.9819 | 1.0038 | **1.0223** (+2.23%/wk) |
| prior-round level pair (L₀ 567 → 592.8) | 10.578 → 10.290 | −0.289 | 1.0412 | 1.0455 | **1.0041** (+0.41%/wk) |

**No point attribution is published anywhere in the forecast set.** But the bracket is
**[+0.41%, +2.23%]/week** — where last round's was [−0.58%, +1.09%] — and, crucially, **all three
variants are now positive**. The adopted x₁ centre of **+2.20%/week sits at the top of that bracket**,
the same rule last round used, and **−1.6 pp below the measured ĝ = +3.82%**. The identification
problem is unchanged (Q carries the case count in its own denominator, so a rising case count
mechanically shortens the inferred delay); what has changed is that the *sign* no longer depends on
the window choice, and that an external precedent now supports a falling μ in a scaling DRC EVD
response (source 4: mean reporting delay fell 81.1% over four months in 2018).

**Honest counter, retained.** The isolation stock has ranged 619…896 in the observable window and may
be **capacity-capped**; if beds are full the stock cannot rise much regardless of incidence, so its
+4.6% is weaker evidence than it looks. This is why x₁ is hedged below ĝ at all, why `peak_decline`
still reaches 0.26 at +4, and why the +1 90% case band runs 425–1,117.

### 3.7 Adopted latent current weekly level L₀ = 593/week (84.7/day)

```
0.28 x 596.00  # rolling-7 at the anchor (09-06..09-12), fully observed, dow-balanced
0.24 x 588.24  # w/e 09-13 (6 of 7 days observed, Sunday dow-projected)
0.16 x 593.25  # trailing 8 days 09-04 -> 09-12 scaled to 7 (678/8x7)
0.14 x 579.50  # trailing 14 days scaled to 7 ((7200-6041)/2) -- deliberate DOWN hedge
0.10 x 587.12  # mean of the last two Sunday weeks (586 + 588.24)/2
0.08 x 624.75  # last 4 days x 7/4 (newest, dow-unbalanced Wed-Sat) -- UP hedge, low weight
              -> 166.88 + 141.18 + 94.92 + 81.13 + 58.71 + 49.98 = 592.80  ->  L0 = 593
```

Death-side analogue under the same weights **D₀ = 293.2/week (41.9/day)**.

### 3.8 CFR diagnostics (all from the repo, anchor 2026-09-12)

| estimator | value | one week ago (09-05) |
|---|---|---|
| naive cumulative, 3475/7200 | **0.4826** | 0.4808 |
| lag-adjusted, deaths(t)/cases(t−5 d) = 3475/6757 | 0.5143 | 0.5133 |
| lag-adjusted, deaths(t)/cases(t−7 d) = 3475/6604 | **0.5262** | **0.5256** |
| lag-adjusted, deaths(t)/cases(t−10 d) = 3475/6342 | 0.5479 | 0.5480 |
| lag-adjusted, deaths(t)/cases(t−14 d) = 3475/6041 | 0.5752 | 0.5758 |
| resolved outcome, D/(D+R) = 3398/5069 (at 09-10) | **0.6703** | 0.6722 |
| cases with no recorded outcome (at 09-10) | 1953/7022 = **27.81%** | 28.48% |
| isolation slots per weekly case | **1.3885** | 1.4435 |
| weekly deaths ÷ same-week cases, last five weeks | 0.573, 0.536, 0.523, 0.471, **0.499** | — |

The lagged ratios are **remarkably stable** — all four moved by less than 0.002 in either direction —
so **the CFR-ratio channel is neutral for the second round running**, and the §6 revision rests on
throughput, outcome ascertainment and pipeline quality. The resolved-outcome CFR fell 0.672 → 0.670,
still near the WHO ERT's 70.8% (source 8) but with 27.8% of cases unresolved and *Clin Infect Dis*
2020's 44%-unreported-survival result (source 13) making it untrustworthy in either direction; it
sits far above the BDBV historical band 0.30–0.50 (source 1), which remains the main quantitative
lever in §6.

**φ** (the coefficient in `deaths_week = φ·(0.60·cases_week + 0.40·cases_{week−1})`) solved from the
de-spiked weekly series:

| week ending | solve | value |
|---|---|---|
| 2026-08-02 | 270.0 / 543.6 | 0.4967 |
| 2026-08-09 | 304.0 / 563.4 | 0.5396 |
| 2026-08-16 | 367.0 / 615.6 | 0.5962 |
| 2026-08-23 | 302.0 / 593.8 | 0.5086 |
| 2026-08-30 | 270.0 / 534.8 | 0.5049 |
| 2026-09-06 | 276.0 / 558.0 | 0.4946 |
| 2026-09-13 | 293.5 / 587.3 | **0.4997** |
| 4-week aggregate | 1,141.5 / 2,273.9 | **0.5020** |
| 2-week aggregate | 569.5 / 1,145.3 | **0.4973** |

Adopted **φ₀ = 0.496** (up from 0.482), with a −0.001/week reversion and σ = **0.040** (narrowed from
0.042, because the case/death decoupling that widened it has resolved). Sanity check at the anchor:
0.496 × (0.60 × 592.8 + 0.40 × 592.8/1.03823) = 0.496 × 584.1 = **289.7 deaths/week** against the
measured D₀ = 293.2 — **1.2% low, deliberately**. That downward tilt is the mirror image of last
round's +2.9% upward tilt and has the same justification read the other way: part of the 09-10…09-12
death surge is *backlog clearance* belonging to the rebound week, and backlog should not be
extrapolated as a forward rate. φ₀ = 0.496 sits just below the 2-week aggregate solve (0.4973) and
comfortably below the 4-week (0.5020).

**Why the death lag is only ~3 days.** The 0.60/0.40 blend has a mean lag of 0.40 × 7 = **2.8 days**
between a reported case and its reported death. That looks short against the reviewed
symptom-onset-to-death of 9.3 d (source 7) — until one notes that *case reporting is itself delayed
by about the same amount here* (§7 puts onset→confirmed-report at ~10.3 d). The two delays nearly
cancel; the empirical φ solves confirm it (0.495–0.596 across seven weeks).

### 3.9 Uganda

20 confirmed, 2 deaths, 18 recoveries — every case resolved; realised CFR 2/20 = 0.10. **15 of 20
were importations**, 5 locally acquired. Last case **2026-06-21**. Since then DRC has added **6,152**
confirmed cases with **zero** Uganda importations, while contact tracing completed (821/831 finished
21-day follow-up, 0 active), 594/604 alerts verified, 5,465 travellers screened, 3,525 persons
tested. The dashboard is byte-frozen at 2026-07-28 and is now **49 days stale**.

Two Jeffreys estimates of the current weekly importation hazard from 0 events bracket the truth:
**0.5/(11.857 + 1) = 0.03889/week** over the full elapsed window since the last case (83 d), and
**0.5/(5.286 + 1) = 0.07955/week** over the window for which zero reporting is actually *observed*
(37 d — unchanged, because the dashboard has not moved). §4 adopts the midpoint
**0.05922/week** (down from 0.06086: the full-elapsed arm keeps accumulating evidence while the
observed arm is frozen, so the midpoint drifts down more slowly than the evidence alone would).

---

## 4. Deliverable 3.1 — Numbers

`forecasts/all/numbers/2026-09-15_full.csv` — **16 rows/country, 32 total.**

**Model** (reactive, few-parameter, fitted to the recent window per source 5; simulated at *daily*
resolution so the ragged 8-day `+1` window needs no fudge):

```
log weekly growth follows an AR(1) reverting to an uncertain long-run drift
  x1      ~ N(log 1.022, 0.110)       # first step, hedged DOWN from g_hat = 1.03823
  m       ~ N(log 0.990, 0.098)       # long-run drift: mild resumption of decline
  x_{k+1} = 0.62 x_k + 0.38 m + N(0, 0.092)
  shock (TWO-SIDED, near-symmetric):
     with prob 0.14 an UP break   (+0.08..+0.30 in log, decay 0.72/wk) from a random week
     else with prob 0.13 a DOWN break (-0.30..-0.08 in log, decay 0.80/wk)
  L0      ~ LN(log 592.8, 0.100)      # latent reported weekly incidence at the anchor
  lambda(t) = (L0/7) * exp(cumsum of the per-day log growth), t = 1..29 days
              (for t <= 0, lambda(t) = (L0/7) * exp(t * ln(g_hat)/7) -- the realised recent rate)
observation
  A_k     = ascertainment random walk, sigma_step = 0.5 * CV(rho_DRC,cases) = 0.0978  [links to 3.4]
  backlog = 1{U < 0.13 * w_k} * Gamma(2, 85) cases     (w_k = block length / 7)
  cases_k ~ NegBin(size 20) around sum_{t in block k} lambda(t) * A_k + backlog
deaths
  phi_k   ~ N(0.496, 0.040) - 0.001k + N(0, 0.018), clipped [0.28, 0.80]
  deaths_k~ NegBin(size 24) around phi_k * sum_{t in block k}[0.60 lambda(t) + 0.40 lambda(t-7)]
            * A_k + death-backlog (0.13 * Gamma(2, 57))
```

**Why the first step is hedged DOWN, and by how much.** ĝ = 1.03823; x₁ is centred at 1.022 and the
long-run drift at 0.990. That is a **−1.6 pp/week** hedge, and it is the §3.6 delay correction, not an
ad-hoc shrink: the delay-corrected bracket is [+0.41%, +2.23%]/week and +2.20% is its top. The stated
rule, applied consistently in both directions across rounds, is **hedge the measured growth toward
flat/plateau** — because source 2 identifies stable incidence with damped oscillations as the
documented default shape for mid-outbreak DRC EVD. Last round that rule moved 1.02451 → 1.010; this
round it moves 1.03823 → 1.022, a *proportionally lighter* hedge (58% of ĝ retained against 41% last
round), because last round's heavier hedge under-shot the realised a₁ = 1.0391 (§2.4).

**Backlog term.** Historic backlog from the two batch days is 20.6 cases and 11.0 deaths/week (§3.1).
The forward term is `0.13 × Gamma(2, 85)` ⇒ **22.1 cases/week** (1.07× historic) and
`0.13 × Gamma(2, 57)` ⇒ **14.8 deaths/week** (1.34× historic). The case side is held at last round's
setting because the pipeline is essentially unchanged; the death side runs above historic because the
09-10…09-12 surge is direct evidence of an active death-report backlog.

**Central path (medians, DRC).**

| horizon | window | new cases | 7-day-equiv | new deaths | 7-day-equiv | cum cases | cum deaths | cum CFR |
|---|---|---|---|---|---|---|---|---|
| anchor | — | — | (593) | — | (293) | 7,200 | 3,475 | 0.4826 |
| +1 (09-20) | 8 d | **695** | 608 | **342** | 299 | **7,895** | **3,817** | 0.4835 |
| +2 (09-27) | 7 d | **618** | 618 | **305** | 305 | **8,513** | **4,122** | 0.4842 |
| +3 (10-04) | 7 d | **621** | 621 | **308** | 308 | **9,134** | **4,430** | 0.4850 |
| +4 (10-11) | 7 d | **622** | 622 | **309** | 309 | **9,756** | **4,739** | 0.4858 |

Arithmetic: 7200 + 695 = 7895, +618 = 8513, +621 = 9134, +622 = 9756 ✓;
3475 + 342 = 3817, +305 = 4122, +308 = 4430, +309 = 4739 ✓.
The weekly-equivalent case path **593 → 608 → 618 → 621 → 622** averages
(622/593)^(7/29) = **1.0117, i.e. +1.17%/week** — a plateau at a level ~15% above the 08-28 trough
and ~3% below the wave-1 peak week of 640, materially below the measured ĝ = +3.82%/week and
materially above the prior round's published +0.36%/week.

**A near-in-sample check:** the `+1` median of 695 over 8 days is **+2.5%** on the observed trailing
8-day total (7,200 − 6,522 = 678 over 09-05…09-12). The first block therefore reproduces the most
recent equivalent-length observation to within the adopted one-step growth, without being fitted to.

**Is a turning point imposed?** No — and §5 supports that. The brief's rule is that a turning point is
imposed only if the turning-point deliverable supports one. It does not: no single regime exceeds
0.30, `plateau` is modal at +2/+3/+4 and within 0.01 of `continued_trend` at +1, and `reacceleration`
(0.24–0.26) and `peak_decline` (0.17–0.26) are within 0.09 of each other at every horizon. A path that
steps up ~2% once and then flattens is the coherent central path for that regime distribution.

**CFR.** The implied cumulative CFR rises very slightly, **0.4826 → 0.4835 → 0.4842 → 0.4850 →
0.4858** — inside the BDBV historical band (source 1: 0.30–0.50) at every horizon, though near its top
edge, and well below this outbreak's own resolved-outcome 0.670. The *incremental* reported
death:case ratio over the forecast window is 1,264/2,556 = **0.4945**, which sits below the lagged
cumulative ratios (lag-5 0.5143, lag-7 0.5262) but squarely among the recent *weekly* solves (0.4946,
0.4997) and just below the rolling-7 D/C at the anchor (0.5034). **Corrected for the §6 ascertainment
gap the implied true CFR is 0.4945 × ρ_cases/ρ_deaths = 0.4945 × 0.666/0.737 = 0.4469** — upper-middle
of the CEPI band, and almost identical to last round's 0.4372 despite every input moving. That is the
quantitative link to §6: the reported CFR is high *because cases are less completely reported than
deaths*, not because BDBV has become more lethal.

**Bands** are taken on the *cumulative increment* (so cumulative ≥ anchor everywhere; every cumulative
`lo90` ≥ anchor is checked) and the median cumulative is re-set to anchor + Σ median weekly-new
exactly. Cumulative-case 90% width widens **692 → 1,185 → 1,867 → 2,790**; the `+4` cumulative-case
90% interval is **8,804–11,594**. New-count 90% width widens monotonically on a **7-day-equivalent**
basis (cases 606 → 759 → 949 → 1,189; deaths 305 → 365 → 445 → 550) and in relative terms. In raw
absolute terms the `+1` block is *wider* than a 7-day block would be purely because it is 8 days long
— the 7-day-equivalent column is the like-for-like one. Against last round the +1 7-day-equivalent
90% width rises 583 → **606** (+4%), which is the higher level (593 vs 567) carried through an
essentially unchanged σ(x₁); the relative width is flat.

**Uganda.** Weekly importation hazard `1 − (1 − 0.05922)^(w_k·(Λ_k/L₀)^0.55)` — a 5.92% baseline
weekly probability of ≥1 new confirmed case (§3.9), scaled by the *simulated* DRC incidence so the two
countries move together; because the DRC path rises slightly then flattens, the per-block
probabilities are **0.0692 / 0.0608 / 0.0617 / 0.0625**. Onward transmission is heavily damped by
demonstrated containment, but the cluster-size tail is deliberately fat (30% of seeded blocks draw
Poisson(2.2) extra cases rather than Poisson(0.25)) because a fresh importation would land in a
district whose contact register is closed. Deaths use a drawn CFR ~ **Beta(3.0, 7.0)** (median 0.288,
90% ≈ [0.11, 0.52]) — wide enough to span Uganda's realised 2/20 = 0.10, the BDBV historical 0.30–0.50
and this outbreak's own ascertainment-corrected 0.447.

Medians are 0 new cases and 0 new deaths at every horizon (cumulative stays 20 / 2), with
non-degenerate upper bounds: new-cases hi90 = **1** at every horizon; cumulative-cases hi90
**21/22/22/23**; cumulative-deaths hi90 **2/3/3/3**. **4-week P(≥1 new confirmed case in Uganda) =
0.2306** — matching 1 − continued_trend(+4) = 1 − 0.76 in §5, from the same draws. New-*deaths* hi90
is honestly 0 at every weekly horizon: the per-block probabilities of ≥1 fatal confirmed Uganda case
are **0.0294 / 0.0258 / 0.0261 / 0.0264**, all below 0.05, so 0 genuinely *is* the 95th percentile.
Inflating it would be miscalibration; the risk is carried where it is real — the cumulative-deaths
band from +2 onward (hi90 = 3).

---

## 5. Deliverable 3.2 — Turning points

`forecasts/all/turning_points/2026-09-15_full.csv` — **40 rows/country, 80 total.**

**Design choice retained: regimes are classified on the *latent* transmission path, not on the noisy
simulated report counts.** Classifying on observed weekly counts lets one noisy week or a backlog
batch masquerade as a turn — precisely the brief's "separate reporting artifacts from real turns", and
this round's 09-10 death jump is a live example of exactly that hazard. The level at horizon k is the
**trailing-7-day latent total ending at day `days_from_anchor`** — the same statistic §3.4/§3.5
estimate the current regime from, and what a weekly surveillance report actually shows for the week
ending at the horizon. `a_k = (Λ̃_k/Λ̃_0)^(7/d_k)` is its realised geometric **weekly** growth from the
anchor to the *endpoint* of horizon k; `e_{k+1} = exp(x_{k+1})` is the growth ratio of the *next* step.

**The taxonomy rule is unchanged from 2026-09-08, only re-centred** (that is the point of stating it
mechanically last round):

> The "no substantial change" zone is **±1 empirical weekly-volatility unit** (sd of the last five
> weekly log-ratios = **0.1120**) about the rising/flat split point, divided into **two equal halves
> of 0.056** at **ln(1.022) = x₁'s centre**: at or above it the currently measured rise persists;
> below it the level is flat.

| regime | rule | reading |
|---|---|---|
| `reacceleration` | `ln a_k ≥ +0.07776` (a_k ≥ 1.0809) | a **genuine rebound**, faster than the present pace |
| `continued_trend` | `+0.02176 ≤ ln a_k < +0.07776` (a_k ∈ [1.0220, 1.0809)) | **the present mild rise persists** (ln ĝ = +0.03752 sits inside) |
| `plateau` | `−0.03424 ≤ ln a_k < +0.02176` (a_k ∈ [0.9663, 1.0220)) | **net near-zero change** (contains exact-flat) |
| `peak_decline` | `ln a_k < −0.03424` **and** `e_{k+1} ≤ 1.02` | the level **turns over** and is still falling at the endpoint |

The residual (`ln a_k < −0.03424` but rebounding sharply at the endpoint, `e_{k+1} > 1.02`) is routed
to `plateau` — a drop that has already bottomed out is a plateau at a lower level, consistent with the
brief's "up-then-down → plateau" endpoint logic.

**DRC cases:** continued_trend **0.29 / 0.24 / 0.22 / 0.21**; plateau **0.30 / 0.29 / 0.28 / 0.28**;
peak_decline **0.17 / 0.21 / 0.24 / 0.26**; reacceleration **0.24 / 0.26 / 0.26 / 0.25**;
`any_substantial_change` **0.71 / 0.76 / 0.78 / 0.79**. Median `a_k` = **1.0282 / 1.0217 / 1.0167 /
1.0126** — inside `continued_trend` at +1 (just), and inside `plateau` at +2/+3/+4 (also just: a₂ =
1.0217 against a boundary of 1.0220). The modal regime tracks that correspondence: `plateau` and
`continued_trend` are within **0.01** at +1, and `plateau` is modal at +2/+3/+4. That the median's band
and the modal band agree at every horizon is the check that the bands are scaled correctly to the
noise.

**The horizon profile is a genuine two-sided spread, not a directional call.** `peak_decline` rises
0.17 → 0.26 and `reacceleration` is flat at 0.24–0.26, so the *symmetric* risk of leaving the plateau
grows with horizon while neither direction dominates. That is the epidemiologically right shape for an
epidemic at Rt ≈ 1.09 with no pharmaceutical lever: source 2's DRC sub-epidemics of stable size with a
decline parameter *"estimated to be very low"*, and source 4's documented *"two-wave pattern"* in a
single DRC EVD epidemic.

Empirical support for the edges: the eight most recent weekly case ratios are 1.193, 0.984, 1.072,
1.105, 0.880, 0.917, 1.136, **1.004**. Under this round's bands **three** sit in `reacceleration`
(1.193, 1.105, 1.136), **one** in `continued_trend` (1.072), **two** in `plateau` (0.984, 1.004) and
**two** in `peak_decline` (0.880, 0.917) — an empirical distribution close to the published one
(0.24 / 0.29 / 0.30 / 0.17 at +1), which is why neither tail is driven toward zero. `continued_trend`
is published higher than its 1-in-8 empirical frequency because the *current* median sits in it.

**Against the prior round.** The bands moved (they are re-centred on x₁, which went 1.010 → 1.022),
so label-by-label numbers are not like-for-like. The like-for-like statement is:

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| P(level inside the flat band, a_k ∈ [0.966, 1.081)) = continued_trend + plateau | **0.59** | 0.53 | 0.50 | **0.49** |
| P(level materially below today) = peak_decline | **0.17** | 0.21 | 0.24 | **0.26** |
| P(level materially above today) = reacceleration | **0.24** | 0.26 | 0.26 | **0.25** |

The two directions remain near-balanced (0.17–0.26 down, 0.24–0.26 up). The one substantive move
against the prior is a slightly *tighter* near-term distribution at +1 (ct + plateau 0.59 vs 0.57),
because the newest week is itself a near-flat observation rather than a 13.6% jump.

**Death regimes use the SAME thresholds.** The death path is a lagged 0.60/0.40 blend of the *same*
latent case path and the φ level cancels out of the growth ratio, so the death regime is the case
regime smoothed. Sharing the band is both the epidemiologically correct reading — the regime is a
property of transmission, not of the death-reporting stream — and what makes "a death regime change ≤
the case one" hold **by construction**. `any_substantial_change` for DRC deaths is
**0.57 / 0.70 / 0.74 / 0.76**, below the case value (0.71 / 0.76 / 0.78 / 0.79) at every horizon;
`reacceleration` 0.16 / 0.22 / 0.24 / 0.24 and `peak_decline` 0.06 / 0.15 / 0.20 / 0.23, both muted
near-term by the lagged blend.

**Uganda** (baseline regime = zero transmission, 86 days at `forecast_date`): `continued_trend` = no
new confirmed case at all through +k; `reacceleration` = ≥2 cases in the endpoint block;
`peak_decline` = a resurgence that peaked (max ≥3) and has more than halved by the endpoint;
`plateau` = a contained blip. Cases: continued_trend **0.92 / 0.87 / 0.81 / 0.76** (⇒ 4-week
P(≥1 case) = 0.24, matching §4's simulated 0.2306). Deaths: **0.96 / 0.93 / 0.91 / 0.89**, again ≤
cases at each horizon. All 40 rows per country sum correctly and every value is interior
(min 0.01, max 0.96).

---

## 6. Deliverable 3.4 — Underreporting (present-state nowcast, keyed to 2026-09-12)

`forecasts/all/underreporting/2026-09-15_full.csv` — **6 rows/country, 12 total. No horizons.**

**Interpretation note (flagged so the choice is auditable — same convention as prior rounds).** The
brief's "Uganda ≤ DRC" is applied to **underreporting** (Uganda's underreporting_rate ≤ DRC's,
equivalently Uganda's reporting_rate ≥ DRC's). The opposite literal reading would contradict every
indicator in the repo (Uganda: 98.8% of listed contacts completed 21-day follow-up, 98.3% of alerts
verified, 100% of cases with a resolved outcome; DRC: 27.8% of confirmed cases with no recorded
outcome and a +290-case retrospective batch on 07-22).

**Triangulation for DRC cases.** With reported deaths ÷ reported cases on a 7-day lag =
3475/6604 = **0.5262**, and writing that ratio as `(ρ_deaths · CFR_true)/ρ_cases`:

| assumed CFR_true | assumed ρ_deaths | implied ρ_cases |
|---|---|---|
| 0.45 | 0.65 | 0.556 |
| 0.50 | 0.70 | 0.665 |
| 0.55 | 0.70 | 0.732 |
| 0.55 | 0.75 | 0.784 |
| 0.60 | 0.75 | 0.855 |

CFR_true is bounded below by the BDBV historical 0.30–0.50 (source 1) and above by the West Africa
outcome-based 0.708 (source 8); the new-variant status and the 44%-unreported-outcomes result
(source 13) widen rather than shift it. Taken alone this triangulation points at ρ_cases ≈
**0.56–0.79**. Inverting at the adopted values: CFR_true = 0.5262 × 0.666/0.737 = **0.4755** — upper
part of the CEPI band.

**Signals, and why the adopted median rises to 0.666 from the prior round's 0.658:**

* **The queue shortened again**, though by less: Q = 827.57/85.14 = **9.72 d** against 10.11 last
  round, so μ_cases 10.58 → **10.29 d**. A shorter onset→confirmation queue with a *rising* stock is
  detection capacity keeping up with a rising level.
* **Outcome ascertainment improved again**: cases with no recorded outcome 28.48% → **27.81%**.
* **The death stream validated the case stream.** Last round the argument for raising ρ_cases rested
  partly on confirmations outrunning both the suspect stock and deaths, which is ambiguous between
  "better detection" and "more disease". This week deaths caught up (§3.6), which *removes* the most
  pessimistic branch — a case rise that deaths never validate would have been evidence of a
  deteriorating denominator, not a better numerator.
* **External calibration**: PLOS NTD 2018 (source 12) finds Sierra Leone district reporting rates of
  0.27–0.68 early rising to ≥0.83 late, and explicitly that *"reporting rates increased over the
  course of the epidemic in all districts"*; source 4 shows the DRC 2018–19 reporting delay falling
  81.1% over four months. A DRC epidemic at week ~17 whose response has kept pace with a rebound
  belongs above the middle of that range but not at the top.
* Against all of that, and why the revision is **smaller** than last round's (+0.008 vs +0.016):
  **the CFR-ratio channel is neutral again** (§3.8, all four lagged ratios moved < 0.002); **the
  detection ceiling tightened again** (isolation slots per weekly case 1.444 → **1.389**); and **the
  data pipeline gave ground at the margin** — the last two days are INSP PDF-grid fallbacks and the
  09-12 grid mis-parsed one indicator outright (§2.1). Last round the pipeline's recovery was an
  explicit reason to revise up; that argument is half-retracted.

**Adopted** (Beta distributions fitted so the **median is exact** and the 5/95 percentiles match the
target 90% interval; comonotone across country × metric via one shared uniform so the transforms stay
coherent draw-by-draw):

| country | metric | Beta(a,b) | reporting_rate median [50%] (90%) | underreporting_rate median | factor median (90%) |
|---|---|---|---|---|---|
| DRC | cases | (8.293, 4.321) | **0.666** [0.571–0.752] (0.431–0.854) | 0.334 | **1.50** (1.17–2.32) |
| DRC | deaths | (10.521, 3.964) | **0.737** [0.653–0.811] (0.523–0.893) | 0.263 | **1.36** (1.12–1.91) |
| Uganda | cases | (12.277, 3.019) | **0.816** [0.742–0.877] (0.620–0.939) | 0.184 | **1.23** (1.06–1.61) |
| Uganda | deaths | (13.356, 2.132) | **0.878** [0.814–0.927] (0.700–0.971) | 0.122 | **1.14** (1.03–1.43) |

Deaths above cases in both countries: EVD deaths are found by post-mortem swabbing and safe-burial
teams even when the illness never reached the system, and the death-heavy 07-22 batch (batch CFR
0.640) is direct evidence that this stream eventually lands — as is this week's 09-10…09-12 catch-up.
The ρ_deaths/ρ_cases ratio is **1.107** against 1.106 last round: **deliberately unchanged**, because
the same-week death:case ratio recovered (0.471 → 0.499) rather than falling further, so there is no
evidence this round that the two streams' ascertainment gap moved at all. Uganda is nudged **down**
(0.822 → 0.816 cases, 0.883 → 0.878 deaths) despite thirteen clean weeks, because the dashboard is
byte-frozen and now **49 days stale** — "no news" is weaker evidence than it looks, and it is one week
weaker than last round.

No reporting_rate reaches 1.0 (max hi90 = 0.971). All three quantities are carried through the *same*
quantiles of the *same* distribution, so `underreporting_rate` = 1 − reversed reporting-rate quantile
and `underreporting_factor` = 1/reversed quantile exactly (verified to 2e-3 / 1.1e-2 in the
validator). CV(ρ_DRC,cases) is **0.1956**; the 90% width is **0.423** against last round's 0.424 —
deliberately held constant, so the ascertainment channel is **neutral** for the numbers-interval width
and the change in §4 is transparently attributable to the level and to regime volatility alone (§9.2).

---

## 7. Deliverable 3.5 — Late reporting (w/e 2026-09-13 cohort)

`forecasts/all/future_underreporting/2026-09-15_full.csv` — **18 rows/country, 36 total.**

**Cohort definition (it drives the magnitudes, so it is stated explicitly):** the true cases (resp.
deaths) *occurring* — illness onset / date of death — in **2026-09-07 … 2026-09-13**.
`unreported_this_week` is the share of that cohort not yet in the reported confirmed count **as of the
anchor, 2026-09-12**. The anchor falls **one day inside** the week, so the cohort's last day has not
occurred at the as-of instant: day ages are 5, 4, 3, 2, 1, 0, 0 and the mean cohort age is
**2.14 days** — *identical* to last round, so this round's movement in the headline number is entirely
the delay parameters and ρ, with the truncation geometry held fixed. High values are structural, not
alarmist.

**Construction** (closed-form version of the *Nowcast-It* reverse-time-hazard right-truncation
formalism, source 11):

```
R(t)                 = rho * (1/7) * sum_{onset o in the week} F_Gamma(t - o ; mu, CV)   (F = 0 for t <= o)
unreported_this_week = 1 - R(anchor)
late_report_+k       = R(h_k) - R(h_{k-1})
still_unreported_+k  = 1 - R(h_k)
```

ρ is drawn from the **same §6 posterior** — this is what ties the two deliverables together. Delay
priors (Gamma, with a further lognormal ±16% on μ), each justified from the repo plus the Frontiers
2024 benchmark shape (50% recorded by ~6 d, 90% by ~13 d, source 10):

| series | μ prior | CV | justification |
|---|---|---|---|
| DRC cases | **10.3 d** (was 10.6) | 0.72 | μ = δ_present + κ·Q with δ_present ≈ 3 d (onset→presentation/sample), κ = 0.75 (the isolation stock also holds suspects never confirmed), Q = stock ÷ confirmations/day. Prior round: Q = 812.71/80.43 = 10.11 ⇒ μ = 10.58. **This round: Q = 827.57/85.14 = 9.72 ⇒ μ = 10.29 → adopt 10.3.** The queue shortened again, but only by 0.29 d against 1.0 d last round — the stock is now rising too |
| DRC deaths | **7.6 d** (was 7.9) | **0.85** (was 0.88) | **Pulled back in**, reversing last round's lengthening, on direct in-repo evidence: matched days of the week show deaths **+13.6%** (37.71 → 42.86/day) against cases +5.9%, the rolling-7 D/C recovered **0.469 → 0.503**, and the rolling-7 death ratio jumped above 1.11 on 2026-09-10 and stayed there. The deaths the prior round classified as "late" have arrived. CV narrows because the case/death divergence that motivated widening it has closed |
| Uganda cases | 7.0 d | 0.65 | conditional on ≥1 true case occurring; its point forecast for the week is zero |
| Uganda deaths | 5.0 d | 0.80 | same, with in-facility detection |

Headline medians:

| country / metric | unreported now | late +1 | +2 | +3 | +4 | still unreported +4 |
|---|---|---|---|---|---|---|
| DRC cases | **0.939** | 0.312 | 0.174 | 0.075 | 0.029 | **0.349** |
| DRC deaths | **0.868** | 0.393 | 0.140 | 0.049 | 0.016 | **0.270** |
| Uganda cases | 0.889 | 0.503 | 0.161 | 0.034 | 0.006 | **0.185** |
| Uganda deaths | 0.776 | 0.536 | 0.099 | 0.016 | 0.003 | **0.122** |

The identities hold **exactly per draw** (algebraically the same random variable:
Σ late + still₊₄ = (R₄ − R₀) + (1 − R₄) = 1 − R₀). Because the median of a sum is not the sum of
medians, the published `late_report_fraction` medians are re-derived from the **rounded**
(u, still₊ₖ) ladder — `late₊ₖ = still₊(k−1) − still₊k` with `still₊₀ ≡ u` — and each row's 50/90%
limits rescaled by the same factor, so every printed identity holds **exactly at 3 dp**:
DRC cases 0.312 + 0.174 + 0.075 + 0.029 = **0.590** = 0.939 − 0.349 ✓;
DRC deaths 0.393 + 0.140 + 0.049 + 0.016 = 0.598 = 0.868 − 0.270 ✓;
Uganda cases 0.503 + 0.161 + 0.034 + 0.006 = 0.704 = 0.889 − 0.185 ✓;
Uganda deaths 0.536 + 0.099 + 0.016 + 0.003 = 0.654 = 0.776 − 0.122 ✓.

**Why `unreported_this_week` barely moves this round (DRC cases 0.942 → 0.939, deaths 0.868 → 0.868).**
The truncation geometry is *identical* (mean cohort age 2.14 d both rounds), so the only movers are μ
and ρ — and they nearly cancel on the death side (μ shortens 7.9 → 7.6, which lowers u; ρ rises
0.728 → 0.737, which also lowers u; but the shorter μ concentrates more of the delay mass just beyond
the 0–5 d window the cohort has had, which offsets). The case side falls by 0.003 on a 0.29 d shorter
queue. **The stability is the point: last round's −0.027 move was driven by the cohort ageing from
1.43 to 2.14 d, a one-off geometric effect that does not repeat.**

**This is a statement about truncation and delay, not about deterioration in the response.** It
remains the single most important caveat on the round's headline: at the anchor, ~93.9% of the current
week's true cases are not yet in the confirmed count. It is *also* why the +1 numbers band is wide
(425–1,117) even though the point median is close to the last observed 8-day total.

**Unverifiable from this repo, and said plainly.** The repo carries no onset-date series, so a
report-date reading cannot directly test an onset-cohort nowcast. The one testable implication is
consistent and is now *twice* corroborated: the prior round predicted that a large unreported share of
the 08-31…09-06 cohort would surface in later report-date weeks, and the reported w/e 09-06 total came
in at **586** against the 572.2 then projected, while the death side surfaced visibly on 09-10.
That is corroboration of the mechanism, not a measurement of its size, which is exactly the §3.6
identification problem seen from the other side.

---

## 8. Deliverable 3.3 — Spillover

`forecasts/all/spread/2026-09-15_full.csv` — **8 rows/neighbour + 8 ANY_NEIGHBOUR, 80 total.**

**Hazard model.** For neighbour *i*, `P(imported by +k) = E_draws[1 − (1 + w_i·ΔE_k/E)^(−α)]`, the
posterior-predictive of a Poisson hazard whose rate constant carries a **Jeffreys Gamma(α = 0.5,
rate = E)** posterior fitted to the record of **zero importations among the nine neighbours to date**.
`ΔE_k` is the **incremental** exportation pressure (in thousands of confirmed cases) between the
anchor and horizon k, built from the *simulated* DRC weekly incidence path of §4 so the DRC trajectory
automatically drives every neighbour's probability:

```
kernel  KER = [0.15, 0.55, 0.85, 1.00, 1.00, ...]   # share of a week's cases that have produced a
                                                    # DETECTED importation m weeks later
                                                    # (travel + ~8.5 d incubation + confirmation)
dE_k = sum_j  w_j * ( KER[k+j] - KER[j] )           # j = 0,1,2 : the anchor week and the two before
                                                    #   w/e 09-13 = 588.24, 09-06 = 586, 08-30 = 516
     + sum_{j=1..k} Lambda_j * KER[k-j]
```

Resulting ΔE at the median path (thousands of cases): **0.592 / 1.223 / 1.856 / 2.483** (against
0.566 / 1.163 / 1.761 / 2.347 last round — **+5.8%** at +4, because the DRC path is now mildly rising
rather than flat). Local transmission uses `q_i · E[1 − (1 + w_i·ψ_k·ΔE_k/E)^(−α)]` with
ψ = [0.15, 0.35, 0.62, 0.85] — a shift of roughly one serial interval (15.4 d, source 7) so an onward
generation cannot precede the importation.

**Absolute calibration — anchored on the realised base rate, not intuition.** A week that ended *m*
weeks before the anchor has already delivered `KER[m]` of its importation hazard, so the not-yet-
elapsed share of the three most recent weeks is subtracted from the cumulative count:
`7.200 − [588.24×0.85 + 586×0.45 + 516×0.15]/1000 = 7.200 − 0.8411 = 6.3589` thousand cases. With
Σw = 3.875 the Poisson exposure is `E = 3.875 × 6.3589 = 24.6407`, and zero importations have been
observed over it. The Jeffreys posterior mean is `c_ref = 0.5/24.6407 = 0.02029` per 1,000 confirmed
cases per unit w (last round 0.02224 — a **−8.8%** fall, "one more zero week banked" on a larger
denominator). The retrospective posterior-predictive check is `1 − (1 + 3.875×6.3589/24.6407)^(−0.5) =
1 − 2^(−0.5) = 0.293`: we would have given a ~29% chance that at least one of the nine had already
recorded an importation, and observed the 71% branch.

**Connectivity weights w_i (relative, South Sudan = 1.00) and q_i — structural prior, evidence-based
where possible, flagged as a prior where not.** The active zone is eastern DRC / Ituri, which borders
Uganda and South Sudan; informal daily cross-border movement for trade, health care and family visits
is documented on that corridor (source 15: ~5,000 crossings per market day, ~2,000 on non-market days,
unofficial points of entry preferred *"because they had less or no restrictions: like absence of
health screening"*); Rwanda, Tanzania and Kenya are the principal onward African destinations. `q_i` is
lower where preparedness is stronger (Rwanda 0.25, Kenya 0.22, Tanzania 0.28) and higher where health
systems are weakest (South Sudan 0.45, CAR 0.45). **The processed data is national only, so the
hotspot geography is a structural prior**, pinned by the one in-repo fact that identifies it: Uganda's
15 realised importations place the epicentre adjacent to Uganda and South Sudan. **Weights are
unchanged from the prior round — nothing in this week's data changes the corridor *ranking*; only the
*level* moves, and it moves through ΔE and c_ref.**

| neighbour | w | q | imported +1 | imported +4 | local +4 |
|---|---|---|---|---|---|
| South Sudan | 1.00 | 0.45 | 0.0118 | **0.0475** | 0.0184 |
| Rwanda | 0.77 | 0.25 | 0.0091 | 0.0372 | 0.0080 |
| Tanzania | 0.50 | 0.28 | 0.0060 | 0.0246 | 0.0059 |
| Kenya | 0.45 | 0.22 | 0.0054 | 0.0223 | 0.0042 |
| Burundi | 0.34 | 0.35 | 0.0041 | 0.0170 | 0.0051 |
| Central African Republic | 0.32 | 0.45 | 0.0038 | 0.0160 | 0.0061 |
| Republic of the Congo | 0.20 | 0.35 | 0.0024 | 0.0101 | 0.0030 |
| Zambia | 0.16 | 0.28 | 0.0019 | 0.0081 | 0.0019 |
| Angola | 0.135 | 0.30 | 0.0016 | 0.0068 | 0.0017 |
| **ANY_NEIGHBOUR** | | | **0.0452** | **0.1750** | **0.0531** |

**P(ANY non-affected neighbour records an importation by +4) = 0.1750 — down 3.2% from last round's
0.1807, and the move is fully decomposed.** ΔE₄ rose **+5.8%** (the DRC path is mildly rising) while
`c_ref` fell **−8.8%** (nine neighbours banked another zero week across 7,200 cumulative cases). The
probability depends on ΔE₄/E, which went 2.347/22.479 = 0.10441 → 2.483/24.641 = 0.10075, a change of
**−3.5%**, and the concave map compresses it to −3.2% in probability. **This is the honest reading of
a rising epidemic that still exports nothing: the growing case count raises the pressure term, but
each additional case-week without an export lowers the estimated hazard per case by more.** Local
transmission by +4 is essentially flat at 0.0531 (was 0.0549).

**Two caveats stated rather than buried.** First, the reacceleration risk *does* enter, through
`E[ΔE]` over the 200,000 draws rather than the median path — but `1 − (1+x)^(−0.5)` is concave, so a
fatter upper tail is compressed. Second, each zero week mechanically lowers `c_ref`, which over enough
weeks would drive spillover toward zero even if the true hazard is not zero. The counterweight is the
heavy-tailed Jeffreys Gamma (α = 0.5 held fixed), which keeps the predictive from collapsing; the
retrospective 0.293 check is the diagnostic that this is still calibrated.

Uganda is excluded from the neighbour set (it is a source, not a neighbour), but its realised **15
importations** are the proof that the corridor mechanism is real; they are carried in the *relative*
weights, not in `c_ref`, because they occurred in May–June before border screening scaled.

Coherence at +4: max_i = 0.0475 ≤ ANY 0.1750 ≤ Σ_i = 0.1896 ✓ (local: 0.0184 ≤ 0.0531 ≤ 0.0543 ✓);
every series non-decreasing in k; local ≤ imported at every neighbour × horizon; all values interior
(min 0.0001, max 0.1750). ANY is computed from the **published, rounded** per-neighbour values, so
`ANY = 1 − ∏(1 − p_i)` is exact as printed (validator tolerance 5e-4).

---

## 9. Cross-deliverable coherence (the point of the combined pass)

Everything below is enforced by construction — the five deliverables read the same anchors and, for
four of the five, the **same 200,000 simulated paths in a single loop** (the regime tallies are
incremented on the same draw that produces the counts, so a_k, e_{k+1}, the reported counts, the
Uganda blocks and ΔE_k are all draw-aligned). The remaining two share one comonotone reporting-rate
posterior.

### 9.1 Numbers ↔ turning points

The median weekly-equivalent path is **593 → 608 → 618 → 621 → 622**, i.e. **+1.17%/week** — a single
~2.5% step up followed by a flat run. The brief's rule for a growing median is "high
continued_trend/reacceleration and little peak_decline"; for a flattening median, "meaningful
plateau/peak_decline". The published distribution does **both, in the right order**:

| | +1 (median steps up 2.8%) | +2 | +3 | +4 (median flat, a₄ = 1.013) |
|---|---|---|---|---|
| continued_trend + reacceleration | **0.53** | 0.50 | 0.48 | 0.46 |
| plateau + peak_decline | 0.47 | 0.50 | 0.52 | **0.54** |
| peak_decline alone | **0.17** (low, as the rule requires for a growing median) | 0.21 | 0.24 | 0.26 |

The median `a_k` (1.0282 / 1.0217 / 1.0167 / 1.0126) lies in `continued_trend` at +1 and in `plateau`
at +2/+3/+4, and the modal published regime matches at every horizon (within 0.01 at +1). **No turning
point is imposed in §4 because §5 does not support one**, and no regime is allowed to dominate: the
maximum single-regime probability across the 16 DRC-case cells is **0.30**.

### 9.2 Numbers ↔ underreporting

The ρ_DRC,cases 90% width is held at **0.423** against last round's 0.424 — deliberately neutral, so
the ascertainment channel contributes essentially nothing to the change in numbers-interval width, and
the +4% widening of the +1 7-day-equivalent band (583 → 606) is transparently attributable to the
higher level (L₀ 567 → 593, +4.6%) rather than to any change in uncertainty. The ascertainment random
walk in §4 is *literally* `0.5 × CV(ρ_DRC,cases) = 0.0978` per week, so a wider underreporting
posterior would mechanically widen the numbers bands; it is 1.6% narrower than last round's 0.0994,
and the bands are correspondingly 1.6% narrower than the level increase alone would imply.

The CFR path matches the case-vs-death ascertainment gap by arithmetic, not assumption: incremental
reported death:case = 1,264/2,556 = **0.4945**; corrected, 0.4945 × 0.666/0.737 = **0.4469**, inside
the BDBV historical band 0.30–0.50 (source 1) and below the West Africa outcome-based 0.708
(source 8). Equivalently, §6's ρ ratio 0.737/0.666 = **1.107** is exactly what converts the reported
0.4945 into the true 0.4469 — and because that ratio was held at last round's 1.106, the corrected
true CFR moves only 0.4372 → 0.4469 even though φ₀ rose 0.482 → 0.496. **The rise in the forecast
reported CFR is entirely the φ revision (deaths catching up), not a change in the ascertainment
story** — which is the coherent reading, because §3.8 shows the lagged death:case ratios did not move.

### 9.3 Late reporting ↔ underreporting

`still_unreported_+4` should be same-order-of-magnitude as, and typically ≥, `underreporting_rate` —
the recoverable delay must not be double-counted as permanent undercount, and after four weeks the
delay kernel is nearly exhausted so the residual should approach the permanent gap from above:

| country / metric | still_unreported_+4 | underreporting_rate | ratio |
|---|---|---|---|
| DRC cases | 0.349 | 0.334 | **1.045** |
| DRC deaths | 0.270 | 0.263 | **1.027** |
| Uganda cases | 0.185 | 0.184 | **1.005** |
| Uganda deaths | 0.122 | 0.122 | **1.000** |

All four are ≥ 1.000 and ≤ 1.045 — tighter than last round's ≤ 1.053, because ρ is drawn from the
*same* §6 posterior inside the §7 kernel and both DRC delay means shortened, so as F_Gamma → 1 the
residual converges to 1 − ρ from above and faster. The excess over 1.000 is exactly the un-exhausted
tail of the delay distribution, and it is larger for DRC cases (longest delay, μ = 10.3 d) than for
Uganda deaths (shortest, μ = 5.0 d), in the right order.

### 9.4 Late reporting ↔ numbers

`unreported_this_week` for DRC cases is **0.939** — high, so the +1 band is deliberately wide
(425–1,117 on an 8-day block; 90% width 606 on a 7-day-equivalent basis) and the most recent week is
read cautiously in *both* directions. This is the round where that caution cuts *against* the flat
read rather than for it: the aligned weekly ratio of 1.004 (§3.5) is computed on a w/e 09-13 total
that is itself 6/7 observed and ~94% truncated, so it is the *most* truncation-exposed estimator in
the ensemble — which is why it carries 0.16 and not more, and why the rolling-7 estimators, which end
on a fully-elapsed day, carry 0.22 between them at 1-week horizon.

The same reading disciplines the *level*: because a shortening delay mechanically inflates a
report-date week (§3.6), the observed rolling-7 rise of +5.9% is not taken at face value, which is why
x₁ is centred at 1.022 rather than at ĝ = 1.03823. The truncation channel and the regime-volatility
channel now point the same way (both argue for wide near-term bands), where last round they opposed.

### 9.5 Spillover ↔ the rest

Same affected set (DRC; Uganda), same anchors (7,200 / 3,475 at 2026-09-12), same hotspot read
(eastern DRC/Ituri, adjacent to Uganda and South Sudan — flagged as a structural prior in §8 because
the processed data is national only). The exportation pressure ΔE_k is built from the **same simulated
Λ path** that produces the §4 medians, so "rising numbers or reacceleration near a border lift that
neighbour's importation probability" holds mechanically: ΔE₄ rose +5.8% against last round purely
because the DRC path went from flat to mildly rising, and the fat reacceleration branch (§5, 0.25 at
+4) enters through `E[ΔE]`. The offsetting −8.8% in `c_ref` is the Bayesian update from another zero
week and is reported explicitly rather than allowed to hide inside a headline.

Uganda is coherent across three deliverables from one set of draws: §4's 4-week P(≥1 new confirmed
case) = **0.2306**, §5's `1 − continued_trend(+4)` = **0.24**, and §8's exclusion of Uganda from the
neighbour set with the DRC→Uganda corridor carried in the relative weights. The §4 per-block
importation probabilities (0.0692 / 0.0608 / 0.0617 / 0.0625) dip at +2 and recover, tracking the
simulated DRC level path rather than moving independently.

---

## 10. Self-check summary

Run: `python3 scripts/all_forecast_validate_all_2026-09-15.py` → **1,593 checks passed, 0 warnings,
0 failures.**

| deliverable | rows | checks |
|---|---|---|
| **Numbers** | 32 (**16/country**) | header identical to 2026-09-08; interval ordering on all 32 rows; all medians non-negative integers; cumulative = anchor + Σ weekly-new **exactly** for all 4 country×metric ladders; every cumulative `lo90` ≥ anchor; cumulative medians non-decreasing; 90% width widens with horizon for new (7-day-equivalent) and cumulative; every zero-median *case* row keeps hi90 ≥ 1; cumulative CFR path 0.4835–0.4858 in the BDBV band |
| **Turning points** | 80 (**40/country**) | four regimes sum to **exactly 1.00** at all 16 country×metric×horizon cells; `continued_trend + any_substantial_change = 1`; `any_substantial_change = plateau + peak_decline + reacceleration`; death `any_substantial_change` ≤ case at every horizon (0.57/0.70/0.74/0.76 vs 0.71/0.76/0.78/0.79 for DRC); all 80 values strictly interior (min 0.01, max 0.96); non-monotone across horizons where the model says so |
| **Spillover** | 80 (**8/neighbour + 8 ANY**) | 9 neighbours + ANY_NEIGHBOUR, 8 rows each; non-decreasing in k for both events at all 10 entities; `local ≤ imported` at all 40 cells; `ANY = 1 − ∏(1−p_i)` exact as printed at all 8 cells; `max_i ≤ ANY ≤ Σ_i` at all 8; all interior |
| **Underreporting** | 12 (**6/country**) | no horizon or days_from_anchor column; interval ordering; `underreporting_rate` = 1 − reversed reporting-rate quantile and `underreporting_factor` = 1/reversed quantile verified at all five quantiles × 4 country-metrics (tolerances 2e-3, 1.1e-2); reporting_rate ∈ (0,1] with hi90 ≤ 0.971 < 1.0; Uganda underreporting ≤ DRC for both metrics; DRC 90% widths 0.423 / 0.370 (Uganda 0.319 / 0.271); rates 3 dp, factor 2 dp |
| **Late reporting** | 36 (**18/country**) | `Σ late + still₊₄ = unreported_this_week` exact at 3 dp for all 4 country-metrics; `still₊ₖ = u − Σ_{j≤k} late₊ⱼ` exact at every k; still_unreported non-increasing; all fractions ∈ [0,1]; horizon 0 keyed to `current_week_ending` = 2026-09-13 and +1..+4 to the four horizon week-endings; still₊₄ 90% widths 0.414 / 0.367 / 0.317 / 0.272 |
| **Shared frame** | — | `forecast_date` = 2026-09-15 and `anchor_date` = 2026-09-12 in all 240 rows of all five CSVs; the (horizon → days_from_anchor, horizon_date) map is **identical** in numbers, turning_points and spread; `current_week_ending` = 2026-09-13 in all 36 late-reporting rows; all five headers byte-identical to the 2026-09-08 files and the row ordering (country, metric, type/event/quantity, horizon; neighbour order by descending imported +4) identical too; all horizon dates verified Sundays at the verified day offsets |
| **Cross-deliverable (§9)** | — | still₊₄ ≥ underreporting_rate with ratio ∈ [1.000, 1.045] for all 4 country-metrics; growing-then-flat median ⇒ peak_decline only 0.17 at +1 rising to 0.26 at +4, plateau + peak_decline ≥ 0.47 at every horizon; reacceleration ≥ 0.24 retained; ascertainment-corrected true CFR 0.4469 ∈ [0.30, 0.50]; Uganda §5 continued_trend(+4) = 0.76 matches §4's simulated 0.2306; spillover ANY(+4) = 0.1750 remains a rare event |

**Provenance.** Every outbreak figure traces to `data/processed/DRC_numerical_data_daily.csv`, its
metadata JSON, or the three Uganda files (§1.1) — derived in
`scripts/all_forecast_evidence_all_2026-09-15.py` and
`scripts/delay_vs_incidence_decomposition_2026-09-15.py`. Every method parameter carries a cited
source with a URL and a 2026-09-15 access date (§1.2). No repair or reconstruction is applied to the
data this round; the only provenance qualification is that 2026-09-11 and 2026-09-12 come from the
INSP sitrep PDF grid rather than the maintained mirror (§2.1), and it is flagged at every point of use.

**The one thing that would most change this forecast.** The plateau reading rests on the deceleration
from +13.6% to +0.4% on the Sunday grid, and that second figure depends on a single projected Sunday
(09-13, projected at +74 cases against +82 observed the week before). If the w/e 09-20 week comes in
at or above ~660 confirmed cases *with* deaths above ~330, the deceleration was the projection and the
epidemic is in a genuine second wave — `reacceleration` should then take the mass now sitting in
`plateau` and `peak_decline`, and the spillover c_ref update would reverse. If it comes in near 570
with deaths near 285, the plateau is confirmed and the regime distribution should tighten around
`plateau`. The published +1 90% interval (425–1,117 cases over the 8-day block, i.e. 372–977 on a
7-day-equivalent basis) spans both.
