# 2026 Bundibugyo EVD outbreak (DR Congo + Uganda) — complete forecast set

**forecast_date: 2026-09-01** · single combined pass · all five deliverables generated from ONE
shared Monte-Carlo frame (200,000 draws, seed 20260901) so they are mutually coherent by
construction.

Scripts (in-repo, `_2026-09-01` labelled so they cannot collide with the concurrent single-target
agents working in the same tree):

| script | role |
|---|---|
| `/home/user/Ebola-Forecast-Claude-Numbers-Full/scripts/bdbv_data_20260901.py` | shared in-repo loader: the data-quality screen and the **forced** label repair of the garbled INSP PDF-grid rows; carries hard assertions on the anchors |
| `/home/user/Ebola-Forecast-Claude-Numbers-Full/scripts/all_forecast_evidence_all_2026-09-01.py` | every growth / like-for-like / day-of-week / CFR / surveillance / truncation diagnostic quoted below |
| `/home/user/Ebola-Forecast-Claude-Numbers-Full/scripts/all_forecast_full_all_2026-09-01.py` | the shared Monte-Carlo frame; writes all five CSVs |
| `/home/user/Ebola-Forecast-Claude-Numbers-Full/scripts/all_forecast_prior_score_2026-09-01.py` | scores the 2026-08-25 prior and derives the cross-deliverable quantities in §9 |
| `/home/user/Ebola-Forecast-Claude-Numbers-Full/scripts/all_forecast_validate_all_2026-09-01.py` | self-check — **1,501 checks, 0 failures** |

Outputs:

| deliverable | path |
|---|---|
| numbers | `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/all/numbers/2026-09-01_full.csv` |
| turning points | `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/all/turning_points/2026-09-01_full.csv` |
| spillover | `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/all/spread/2026-09-01_full.csv` |
| underreporting | `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/all/underreporting/2026-09-01_full.csv` |
| late reporting | `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/all/future_underreporting/2026-09-01_full.csv` |

**Headline: the DRC epidemic has turned, and this round's median declines for the first time.**
The week ending 2026-08-16 was the peak (640 confirmed cases). Two complete weeks have followed it
downward — **564** (w/e 08-23) and **515** (w/e 08-30) — and deaths, a largely independent
confirmation stream, moved with them (361.5 → 307.5 → ~270). The cleanest statistic available, a
Tue–Fri like-for-like comparison whose four endpoints are all *directly observed* cumulative values
requiring no interpolation, no day-of-week model and no partial-week scaling, fell twice in a row:
**0.896** then **0.819**. Growth ensemble ĝ = **0.9127/week**, Rt proxy **0.812**, halving time 53 days.
Surveillance indicators moved the *opposite* way to what a collapsing denominator would produce
(isolation slots per weekly case 1.19 → **1.59**, cases with no recorded outcome 30.57% → **29.54%**,
+144 recoveries in seven days), so the decline is not an artefact of the reporting pipeline giving
way. Every deliverable moves together: the central path declines, `continued_trend` (which now *means*
continued decline) is modal, `plateau` (the decline stalls) becomes the largest single risk, and
spillover falls 24%.

---

## 1. Sources

### 1.1 Outbreak data — in-repo only (every outbreak figure below traces to these files)

| file | content used | latest usable row |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC national cumulative **confirmed** cases / confirmed deaths / recovered, plus suspects in isolation and under investigation, daily (INSP-DRC sitrep series) | cases **2026-08-30: 6,100** (repaired, §3.1); deaths **2026-08-29: 2,911** (repaired); both series **directly observed** at **2026-08-28: 5,945 / 2,862** |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance of each DRC column: which days come from the maintained per-indicator GitHub CSVs (`https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/`, **latest_date 2026-08-28**, values 5,945 / 2,862 / 1,327) versus which come from PDF-grid fallbacks; the `insp_gap_fallbacks` block naming the sitrep post/PDF for every fallback day — n°99 (08-21, `https://insp.cd/sitrep-n099-mvebdb-21-08-2026/`), n°101 (08-23), n°105 (08-27), n°107 (08-29), **n°108 (08-30, `https://insp.cd/sitrep-n0108-mvebdb-30-08-2026/`)** | drives the §3.1 screen and repair |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new / cumulative **confirmed** cases | **2026-07-28**: 0 new, 20 cumulative; last non-zero day **2026-06-21** |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` + `numerical_data_uganda_metadata.json` | Uganda response indicators; dashboard as-of date | **2026-07-28** ("Updated 35 days ago"): 20 confirmed, 2 deaths, 18 recoveries, 15 imported / 5 local, **0** active contacts under follow-up, **0** current admissions, 831 contacts listed / 821 completed 21-day follow-up, 604 alerts / 594 verified, 3,525 persons tested, 5,465 travellers screened |
| `reasoning/2026-08-25_all-forecast-full.md`, `forecasts/all/*/2026-08-25_full.csv` | **prior** (read, scored in §2.4, not copied) | — |

**Basis of the forecast: reported *confirmed* cases and reported *confirmed* deaths.** Suspected
cases/deaths, recoveries, isolation stock and investigation stock are used only as diagnostics.
Nothing about current counts was taken from the web.

### 1.2 Method & parameter sources from the web (all accessed 2026-09-01)

1. **Bundibugyo virulence and the absence of countermeasures** — CEPI, *Ebola Bundibugyo*,
   https://cepi.net/ebola-bundibugyo (fetched 2026-09-01, verbatim): *"Previous Bundibugyo outbreaks
   in 2007 and 2012 have had case fatality rates of 30 percent and 50 percent respectively"*;
   *"There are no licensed vaccines for Bundibugyo virus."* → the historical CFR band **0.30–0.50**
   used in §4/§6, and external confirmation of the brief's no-pharmaceutical-decline assumption.
   **This round forecasts a decline, so the attribution matters: the decline is attributed entirely
   to non-pharmaceutical control — isolation capacity, safe burial, contact tracing — for which §3.3
   gives in-repo evidence. No drug or vaccine effect is assumed anywhere.**
2. **Real-time EVD forecasting: calibration horizon and the direction of the typical error** —
   *Assessing the performance of real-time epidemic forecasts: a case study of Ebola in the Western
   Area region of Sierra Leone, 2014-15*, https://pmc.ncbi.nlm.nih.gov/articles/PMC6386417/
   (fetched 2026-09-01, verbatim): *"good probabilistic calibration was achievable at short time
   horizons of one or two weeks ahead but model predictions were increasingly unreliable at longer
   forecasting horizons"*; *"There was no evidence of miscalibration in both of the models with best
   calibration performance for two-week ahead forecasts, but increasing evidence of miscalibration
   for forecast horizons of three weeks or more"*; *"we only published forecasts up to 3 weeks ahead,
   as longer forecasting horizons were not considered appropriate"*; and decisively for this round,
   **during a declining phase *"the forecasts tended to overestimate the number of cases to be
   expected in the following weeks"*, with the best-calibrated variant showing *"a 12% bias at 1 week
   ahead to 20% (2 weeks), 30% (3 weeks)"***. The paper also records the reproduction number falling
   *"from a median estimate of 2.9...in the first fitted week (beginning 10 August, 2014) to...0.3 at
   the end of the epidemic in early February"*. → the single most important methodological input this
   round: it is the published, quantified form of exactly the failure mode §2.4 finds in my own last
   three rounds, and it is why the median is allowed to decline rather than being hedged back to flat.
3. **EVD epidemiological parameters** — *Ebola virus disease mathematical models and epidemiological
   parameters: a systematic review*, Lancet Infect Dis 2024,
   https://www.thelancet.com/article/S1473-3099(24)00374-8/abstract /
   https://pubmed.ncbi.nlm.nih.gov/39127058/ (1,280 parameters, 295 models, 522 papers; confirmed via
   search index 2026-09-01): serial interval **15.4 d (95% CI 13.2–17.5)**, incubation **8.5 d
   (7.7–9.2)**, symptom-onset-to-death **9.3 d (8.5–10.1)**, symptom-onset-to-recovery 13.0 d
   (10.4–15.7). Used for (a) the Wallinga–Lipsitch Rt proxy, (b) the case→death lag in §4, (c) the
   one-generation shift in the local-transmission kernel in §8.
4. **Generation-time SD and the outcome-based CFR benchmark** — WHO Ebola Response Team, *NEJM* 2014,
   https://www.nejm.org/doi/full/10.1056/NEJMoa1411100 : West Africa mean generation time
   15.3 ± 9.3 d; CFR **70.8% (95% CI 69–73)** among cases with a definitive outcome.
5. **Short-term EVD forecasting model choice** — RAPIDD Ebola forecasting challenge synthesis,
   *Epidemics*, https://www.sciencedirect.com/science/article/pii/S1755436517301275 /
   https://pubmed.ncbi.nlm.nih.gov/28958414/ (re-confirmed via search index 2026-09-01): *"the top
   performing models for short-term weekly incidence were reactive models with few parameters, fitted
   to a short and recent part of the outbreak"*; ensemble averaging beats any individual model; *"There
   was no relationship between model complexity and prediction accuracy"*. → justifies (a) the simple
   AR(1)-on-log-growth reactive model, (b) the **ensemble** of trailing-window growth estimators in
   §3.5, (c) the wide bands.
6. **Sub-exponential growth / deceleration** — Viboud, Simonsen & Chowell, *A generalized-growth model
   to characterize the early ascending phase of infectious disease outbreaks*, Epidemics 2016,
   https://arxiv.org/abs/1512.01389 (fetched 2026-09-01, verbatim): West African Ebola districts
   *"(mean p=0.59, range: 0.14-0.97)"*, down to *"very slow growth (p=0.14 for the Ebola outbreak in
   Bomi, Liberia (2014))"*; the mechanisms are *"heterogeneity in contact structures or risk groups,
   reactive behavior changes, or the early onset of interventions strategies"*. → damping applies in
   both directions; it is part of why the forward decline is set marginally gentler than the measured ĝ.
7. **Mid-outbreak resurgence after an apparent turn is a documented EVD pattern** — *Multi-model
   forecasts of the ongoing Ebola epidemic in the Democratic Republic of Congo, March–October 2019*,
   J R Soc Interface, https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568/ (fetched 2026-09-01,
   verbatim): the 2019 resurgence decomposes into an *"incline phase"*, two phases of *"oscillating
   dynamics, which correspond with continued violent attacks and increasing community resistance that
   deterred response activities"*, and a decline phase (*"As the incidence of violent attacks
   decreased in July 2019, cases levelled out and eventually showed a substantial decline"*);
   *"none of the models employed here would have anticipated the 2019 disease resurgence"*; *"While
   longer term predictions may not be feasible, short-term predictions like those presented assist
   public health workers..."*. → the warrant for keeping real `plateau` (0.28–0.30) and
   `reacceleration` (0.11–0.13) mass even while the data decline, and for the two-sided regime break.
8. **Right-truncation biases exactly the signal this round is reading, and biases it *downward*** —
   *Increasing situational awareness through nowcasting of the reproduction number*, Frontiers in
   Public Health 2024,
   https://www.frontiersin.org/journals/public-health/articles/10.3389/fpubh.2024.1430920/full
   (fetched 2026-09-01, verbatim): *"the right-truncation of incidence curves makes the following two
   questions of critical importance for real-time monitoring purposes"*; the system studied
   *"took about 6 days (median over the study period; 95% quantile: 5–8 days) from symptom onset to
   record at least 50% of all cases, and about 13 days (95% quantile: 7–17 days) to record at least
   90%"*; nowcasting *"allowed anticipating the detection by 1–15 days (lags range: 12–20 days) at
   90% completeness, and by 6–23 days (lags range: 7–17 days) at 70% completeness"*. → the delay
   *shape* benchmark used in §7, and the reason the forward decline is hedged toward flat rather than
   set at the measured ĝ.
9. **Right-truncation / nowcasting formalism** — *Nowcast-It: A Practical Toolbox for Real-Time
   Adjustment of Reporting Delays in Epidemic Surveillance*,
   https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/ (re-confirmed 2026-09-01): the toolbox
   *"employs a closed-form, reverse-time hazard formulation and a simple moving-window parameter to
   accommodate non-stationary reporting patterns"*, with the chain-ladder/claims-reserving
   correspondence (*"a one-to-one correspondence between chain-ladder's individual development factors
   and averaged hazard rates in reversed development time"*). §7 is that construction in closed form.
10. **Underreporting magnitude in an African EVD epidemic** — Dalziel et al., *Unreported cases in the
    2014-2016 Ebola epidemic*, PLOS NTD 2018, https://pmc.ncbi.nlm.nih.gov/articles/PMC5806896/
    (fetched 2026-09-01, verbatim): *"Midline estimated reporting rate in Western Area Urban on
    Oct 20, 2014 was 0.68 (credible interval: {0.45, 0.73})"*, rising to *"0.96 (credible interval:
    {0.93,0.98})"* by 5 Jan 2015; *"Estimates for the same date in other districts were significantly
    lower, at 0.55, 0.27 and 0.33, for Western Area Rural, Bombali, and Bo respectively"*; *"Reporting
    rates increased over the course of the epidemic in all districts in the data, so that by March 30,
    2015, reporting rates in all districts were estimated to be at or above Scarpino et al.'s estimate
    of 0.83"*, though *"reporting rates outside the capital district stayed lower for longer"*.
    Primary external calibration for §6, and the *increasing-over-time* finding is what supports
    revising ρ up again in a response that has now caught up with incidence.
11. **Outcome ascertainment is itself incomplete** — *Clin Infect Dis* 2020,
    https://academic.oup.com/cid/article/70/12/2476/5536742 : in West Africa **44% of survival
    outcomes were unreported**; adjusted CFR 82.8% (95% CI 45.6–85.6). → why this outbreak's
    resolved-outcome CFR of 0.683 cannot be read at face value in either direction.
12. **Historical analogue for magnitude and cross-border export** — North Kivu/Ituri 2018–20:
    CDC MMWR, https://www.cdc.gov/mmwr/volumes/68/wr/mm6850a3.htm : *"As of November 17, 2019, a total
    of 3,296 Ebola cases and 2,196 (67%) deaths were reported"*; exported to exactly **one** country
    (Uganda), where *"All three Ebola patients died after returning to Uganda, and no additional cases
    have been reported in Uganda since June 12, 2019."* → base rate for §8. The present outbreak is
    already **1.80× larger in cases** than North Kivu's 16-month total, which is why §4 does not
    import North Kivu's absolute weekly magnitudes.
13. **How Rt behaves once a response is established** — *Assessing reporting delays and the effective
    reproduction number: The Ebola epidemic in DRC, May 2018–January 2019*, Epidemics,
    https://www.sciencedirect.com/science/article/pii/S175543651830166X (direct fetch 403 on
    2026-09-01; the finding that *"the trend in the mean Rt has exhibited a slight decline, fluctuating
    around 0.9"* is retained from the search index and is used only qualitatively) and the Sierra
    Leone study in (2), whose Rt fell 2.9 → 1.3 → 0.9 → 0.6 → 0.3. → the two published shapes for a
    post-turn EVD epidemic — hover near 1, or grind down — are exactly the `plateau` and
    `continued_trend`/`peak_decline` branches in §5, and both are given real mass.
14. **Cross-border risk structure** — *Cross border population movements across three East African
    states*, PLOS Global Public Health,
    https://journals.plos.org/globalpublichealth/article?id=10.1371%2Fjournal.pgph.0002983
    (fetched 2026-09-01, verbatim): *"on average, 5000 persons pass through porous borders per market
    day, and around 2000 persons on non-market days"*; *"Unofficial PoEs were preferred because they
    had less or no restrictions: like absence of health screening, immigration check points"*;
    *"missed opportunities collecting information from travellers such as travel history and contact
    information which are key for case or contact tracing investigations"*; *"the use of unofficial
    points of entry led to the spread of EVD in the West Africa EVD outbreak"*. → structural basis for
    the corridor weights `w_i` in §8.

---

## 2. Shared frame (identical in every CSV that carries the field)

### 2.1 Dates

* `forecast_date` = **2026-09-01** (Tuesday, from run context).
* `anchor_date` = **2026-08-28** (Friday) — the latest date on which **both** confirmed cases and
  confirmed deaths come **directly from the maintained per-indicator GitHub CSVs**, needing no
  repair at all (`DRC_numerical_data_daily_metadata.json` records `latest_date: 2026-08-28` and
  `latest_value` 5,945 / 2,862 / 1,327 for cases / deaths / recovered). Later observations exist —
  deaths 2,911 at 08-29 and cases 6,100 at 08-30 — but both required the §3.1 label repair, so they
  are spent as level evidence and as a near-in-sample check (§4) rather than as the anchor.
  One anchor date is used for every CSV.
* **Week-ending is Sunday — verified in the evidence script**: 2026-08-16, 08-23, 08-30, 09-06,
  09-13, 09-20 and 09-27 are all Sundays. DRC reports daily; I aggregate to Sunday week-endings
  (WHO/AFRO convention).
* Horizons = the next four Sunday week-endings **on/after** `forecast_date`:

  | horizon | `horizon_date` | `days_from_anchor` | block covered | block length |
  |---|---|---|---|---|
  | `+1` | **2026-09-06** | **9** | 2026-08-29 … 09-06 | **9 days** |
  | `+2` | **2026-09-13** | **16** | 2026-09-07 … 09-13 | 7 days |
  | `+3` | **2026-09-20** | **23** | 2026-09-14 … 09-20 | 7 days |
  | `+4` | **2026-09-27** | **30** | 2026-09-21 … 09-27 | 7 days |

  `+0` ≡ `anchor_date`, so cumulative = anchor + running sum of increments.
* **The `+1` increment spans 9 days, not 7** — forced by the requirement that the increments tile
  `[anchor_date, +4]`. It matters when reading the CSV: the `+1` new-case median of **645 is 502 on a
  7-day-equivalent basis**. All weekly-equivalents are printed in §4.
* `current_week_ending` (late reporting) = **2026-08-30** — the most recent reporting week
  (2026-08-24 … 08-30) has ended as of `forecast_date`, and the anchor sits **two days inside it**
  (per-onset-day ages 4, 3, 2, 1, 0, 0, 0; mean cohort age **1.43 days**, §7).

### 2.2 Affected countries

**DRC and Uganda.**
* **DRC**: active transmission, now **declining**. 72.25 confirmed cases/day over the four clean
  Tue–Fri days 2026-08-25…08-28 against 88.25/day over the matching Tue–Fri of the previous week
  (ratio 0.819), itself down from 98.5/day the week before that (ratio 0.896).
* **Uganda**: chain **contained but not formally closed**. Last new confirmed case **2026-06-21**
  (72 days before `forecast_date`, 68 before the anchor), 37 consecutive *observed* zero reporting
  days to 2026-07-28, **0** active contacts under follow-up, **0** current admissions, all 20 cases
  resolved (18 recoveries + 2 deaths), 821 of 831 listed contacts completed 21-day follow-up. The
  42-day WHO threshold measured from the last case report was passed on ~2026-08-02, but the repo
  contains no end-of-outbreak declaration, so under the brief's "contained-but-not-closed still
  counts" rule Uganda stays in the affected set. The residual risk mechanism is almost entirely
  *fresh importation from DRC* — and that pressure is now falling.
* No medevac-only country qualifies.

### 2.3 Anchors

| country | metric | anchor value | source |
|---|---|---|---|
| DRC | cases | **5,945** | `DRC_numerical_data_daily.csv`, 2026-08-28 — maintained GitHub CSV, no repair |
| DRC | deaths | **2,862** | same row, same provenance |
| Uganda | cases | **20** | `numerical_data_uganda_cases.csv`, 2026-07-28, carried forward 31 d |
| Uganda | deaths | **2** | `numerical_data_uganda_numerical_values.csv`, 2026-07-28, carried forward |

Carrying Uganda forward to 2026-08-28 is required to keep one `anchor_date` across all five CSVs and
is justified by 37 consecutive observed zero days, 0 active contacts and 0 admissions. It is
nonetheless an *assumption*, and it is priced: the Uganda importation hazard in §4 is set from the
**midpoint** of the full-elapsed and observed-only Jeffreys estimates, and Uganda's reporting rate in
§6 is nudged **down again** (0.836 → 0.829) because the dashboard staleness has grown 28 d → 35 d.

Neighbour set = (DRC ∪ Uganda land borders) minus the affected set: **Republic of the Congo, Central
African Republic, South Sudan, Rwanda, Burundi, Tanzania, Zambia, Angola, Kenya** (9). Unchanged,
because the affected set is unchanged.

Intervals throughout: 50% = 25th/75th, 90% = 5th/95th, ascending everywhere.

### 2.4 Scoring the 2026-08-25 prior — and the correction it forces

The prior's `+1` horizon was 2026-08-30 over the 9-day block 2026-08-22 … 08-30. That week is now
complete (cases at 08-30 = 6,100 after repair; deaths at 08-29 = 2,911, completed to 08-30 at the
observed 39.2/day → 2,950).

| quantity | prior median [50%] (90%) | observed | verdict |
|---|---|---|---|
| DRC cumulative confirmed cases @ +1 | 6,277 [6,129–6,456] (5,956–6,785) | **6,100** | below lo50, inside 90% — over-forecast by **+2.9%** |
| DRC new confirmed cases, 9-d block | 819 [671–998] (498–1,327) | **642** | below lo50, inside 90% |
| DRC cumulative confirmed deaths @ +1 | 3,038 [2,961–3,132] (2,873–3,311) | **2,950** | below lo50, inside 90% — over-forecast by **+3.0%** |
| DRC new confirmed deaths, 9-d block | 432 [355–526] (267–705) | **344** | below lo50, inside 90% |
| prior's estimate of w/e 08-23 (dow-adjusted from 5 of 7 days) | 617.2 | **actual complete week = 564** | over-read by **+9.4%** |
| prior's regime call at +1 | continued_trend 0.36, plateau+peak_decline 0.38 | realised a₁ = (515/624)^(7/9) = **0.8613**, i.e. **below** the prior's continued_trend band [0.9826, 1.0751) | the outcome landed in the **0.38 non-growth branch** |

**Diagnosis, and it is now a pattern.** Three consecutive rounds — 08-11, 08-18, 08-25 — over-forecast
DRC cases. Each time the mechanism was the same: a measured deceleration was hedged back toward flat
on right-truncation grounds, and the deceleration turned out to be real. The published literature has
the identical finding in the identical situation (source 2: during the Sierra Leone decline *"the
forecasts tended to overestimate the number of cases to be expected in the following weeks"*, bias
12%/20%/30% at 1/2/3 weeks ahead). **The correction this round is to let the median decline**, while
keeping the hedge visible and bounded: the forward path is set at ≈ −5.1%/week against a measured
−8.7%/week, so the hedge is ~3.6 percentage points per week rather than the ~9 points of the last
three rounds.

Six material revisions follow, each documented at its point of use:

1. **Growth read: 1.0278/week → 0.9127/week** (§3.5). Rt proxy 1.061 → **0.812**; halving time
   53 days. The median weekly-equivalent path goes from +0.4%/week to **−5.1%/week**.
2. **Turning-point regimes re-anchored on a declining regime**, with the taxonomy restated so each
   label still means what it says (§5): `continued_trend` band [0.8725, 0.9547) = "the decline
   persists at about the present rate"; `peak_decline` = "the rollover *steepens*"; `plateau` = "the
   decline **stalls**"; `reacceleration` = "the level turns back up". `plateau` rises 0.12–0.14 →
   **0.28–0.30** and is now the largest single risk to the central story.
3. **Underreporting revised UP again** for DRC (cases 0.616 → **0.642**, deaths 0.700 → **0.717**),
   because the lag-7 reported death:case ratio fell again 0.5381 → **0.5244** and outcome
   ascertainment improved again (§6).
4. **Spillover lowered 24%** (ANY imported by +4: 0.2368 → **0.1809**) from a *declining* rather than
   flat simulated DRC path (ΔE₄ 2.525 → **2.097** thousand cases) *and* one more zero week banked into
   the Jeffreys hazard constant (c_ref 0.02831 → **0.02502**) (§8).
5. **Late reporting: `unreported_this_week` up** (DRC cases 0.965 → **0.969**) because the reporting
   delay has lengthened (§7). The cohort geometry is *identical* to last round (mean age 1.43 d both
   times), so this movement is delay, not truncation.
6. **The growth-estimation method changed** (§3.4): raw consecutive-day increments are no longer
   usable — only three survive after 2026-08-22 and they are day-of-week unbalanced — so every
   log-linear fit is now run on the **rolling 7-day total**, which is day-of-week balanced by
   construction.

---

## 3. Epidemiological read of the data

### 3.1 Data-quality screen and forced label repair

The maintained per-indicator GitHub CSVs stop at **2026-08-28**. Days after that — and 08-21, 08-23,
08-27 before/among them — come from a PDF-grid extraction of the INSP sitrep, and the grid extractor
assigns indicator labels **by position**: the metadata's `insp_gap_fallbacks` block shows it found
exactly two values on each recent fallback day and mapped them, blindly, to
`national_cumulative_confirmed_cases` and `national_cumulative_recovered_cases`. **Five of the last
ten days (08-21, 08-23, 08-27, 08-29, 08-30) are affected.** This is the artefact the run context flags (08-30 showing 39 in the cases
column and 6,100 in the recovered column).

**The repair is *forced*, not chosen.** For each fallback day the extracted values are re-assigned to
(cases, deaths, recovered) by brute-force search over all injective partial assignments, keeping only
those that satisfy **three** constraints simultaneously:

* **monotone bracketing** against the nearest *correctly-parsed* rows either side;
* a **plausible-rate** test — an assignment implying more than **8×** the recent (21-day) mean daily
  increment for that series is rejected as mislabelled (recent means: cases 86.8/day, deaths 47.3/day,
  recovered 25.0/day);
* the **hard epidemiological constraint** `deaths + recovered ≤ cases`.

Every fallback day then admits exactly **one** feasible assignment:

| date | sitrep | as parsed | repaired | why it is forced |
|---|---|---|---|---|
| 08-06 | n°84 | cases 5; deaths 53; recov 3 | **row dropped** | **no** value can be assigned to **any** slot — every one is far below its lower bracket. It is a parse artefact, and it drops out of the repair machinery rather than needing a separate rule |
| 08-12 / 08-13 / 08-14 | n°90–92 | cases 4,665/4,727/4,843; "deaths" 634/749/777; "recov" 2,184/2,214/2,272 | deaths **2,184 / 2,214 / 2,272**; the 634/749/777 column dropped | recovered was 918 (08-11) → 1,040 (08-15), so it can be neither; deaths 2,128 → 2,325 brackets the third column |
| 08-16 | n°94 | cases 5,021; recov 1,061 | **unchanged** | 5,021 ∈ (4,945, 5,105) and 1,061 ∈ (1,040, 1,091) — both labels already correct; deaths missing |
| 08-18 | n°96 | cases 5,208; "recov" 2,476 | deaths **2,476** | recovered was 1,091 → 1,152; deaths 2,420 → 2,516 brackets 2,476 |
| 08-21 | n°99 | "cases" 2,606; "recov" 5,458 | cases **5,458**; deaths **2,606** | cases ≥ 5,375 forces 5,458; deaths ≥ 2,557 forces 2,606 |
| 08-23 | n°101 | "cases" 2,680; "recov" 1,215 | deaths **2,680**; recov **1,215**; cases missing | cases ≥ 5,514 matches neither value |
| 08-27 | n°105 | "cases" 2,824; "recov" 1,318 | deaths **2,824**; recov **1,318** | same |
| 08-29 | n°107 | "cases" 2,911; "recov" 1,366 | deaths **2,911**; recov **1,366** | same |
| **08-30** | **n°108** | **"cases" 39; "recov" 6,100** | **cases 6,100**; the 39 dropped | 6,100 as *deaths* implies (6,100−2,862)/2 = **1,619/day** against a recent 47.3/day, and would break `deaths+recov ≤ cases`; 6,100 as *recovered* implies 2,387/day against 25.0/day and breaks the same constraint; 6,100 as **cases** implies **77.5/day**, squarely inside the recent range. 39 fits no slot's lower bracket. Unique |

After the repair all three series are strictly monotone (0 violations across 95 case, 96 death and
81 recovery observations).

**The 08-30 repair is load-bearing for one week's total, so it is stress-tested (§3.6).** Dropping it
entirely makes the decline *steeper*, not shallower, so the headline does not depend on it.

**The 2026-07-22 batch is still de-spiked.** Daily new confirmed 07-20 → 07-23: 50, 63, **369**, 68;
deaths 32, 34, **236**, 40. Against the neighbour-day baseline (65.5 cases / 37.0 deaths) the excess is
**+303.5 confirmed cases and +199.0 confirmed deaths**, implied batch CFR 236/369 = **0.640** — a
retrospective reclassification of community deaths, not a transmission event. All growth estimation
uses the de-spiked series. The batch also calibrates the forward backlog term: 303.5 cases and 199
deaths over the 15.14 outbreak weeks to the anchor ⇒ ~20 cases and ~13 deaths/week of *historic*
backlog; the forward term is set ~1.5× that (0.15 × Gamma(2, 100) ⇒ 30 cases/wk; 0.15 × Gamma(2, 65)
⇒ 19.5 deaths/wk) because the sitrep pipeline is visibly under strain.

**The 2026-08-05…08-09 sitrep outage and its catch-up are excluded from every fit.** **The
investigations series remains frozen** at 14,673 since 2026-08-05 and stays retired as a diagnostic;
the isolation stock (which updates to 08-28) is used instead.

### 3.2 De-spiked weekly series (week ending Sunday) — the headline finding

| week ending | new confirmed cases | wk/wk | new confirmed deaths | wk/wk | deaths ÷ same-week cases |
|---|---|---|---|---|---|
| 2026-07-05 | 320.5 | 1.254 | 141.5 | 1.258 | 0.441 |
| 2026-07-12 | 339.0 | 1.058 | 198.0 | 1.399 | 0.584 |
| 2026-07-19 | 460.0 | 1.357 | 248.0 | 1.253 | 0.539 |
| 2026-07-26 | 535.5 (raw 839) | 1.164 | 271.0 (raw 470) | 1.093 | 0.506 |
| 2026-08-02 | 540.0 | 1.008 | 270.0 | 0.996 | 0.500 |
| 2026-08-09 | 579.0 | 1.072 | 304.0 | 1.126 | 0.525 |
| 2026-08-16 | **640.0** (exact) | **1.105** | 361.5 | 1.189 | 0.565 |
| 2026-08-23 | **564.0** | **0.881** | **307.5** | **0.851** | 0.545 |
| 2026-08-30 | **515.0** | **0.913** | **270.2** | **0.879** | 0.525 |

Endpoint provenance: w/e 08-23 cases interpolates 08-23 between the directly observed 5,514 (08-22)
and 5,656 (08-24) → 5,585, a 2-day bracket of only 142; w/e 08-23 deaths uses the *observed* (repaired)
2,680; w/e 08-30 cases uses the repaired 6,100; w/e 08-30 deaths extends 2,911 (08-29) by one day at
the observed 39.2/day. w/e 08-16 deaths still rests on the interpolated 08-16 = ½(2,325 + 2,420) =
2,372.5.

**The peak was the week ending 2026-08-16, and two complete weeks have now followed it downward.**

### 3.3 Is the decline real, or an artifact? (real — and, unlike the last two rounds, on evidence that needs no modelling)

Evidence it is **real**:

* **The Tue–Fri like-for-like comparison needs no interpolation, no day-of-week model, no
  partial-week scaling, and no repaired value.** Its four endpoints (Mon and Fri cumulative counts)
  are all *directly observed*:

  | week ending | Mon → Fri (cases) | new | ratio | Mon → Fri (deaths) | new | ratio |
  |---|---|---|---|---|---|---|
  | 2026-08-16 | 4,449 → 4,843 | **394** | — | 2,061 → 2,272 | **211** | — |
  | 2026-08-23 | 5,105 → 5,458 | **353** | **0.896** | 2,420 → 2,606 | **186** | **0.882** |
  | 2026-08-30 | 5,656 → 5,945 | **289** | **0.819** | 2,715 → 2,862 | **147** | **0.790** |

  Two consecutive declines, accelerating, in both streams. This is the cleanest statistic in the
  dataset and it is unambiguous.
* **Cases and deaths moved together**, through two largely independent confirmation streams (laboratory
  confirmation of the living; post-mortem swabbing and safe burial of the dead).
* **Surveillance capacity is catching up, not falling behind.** Isolation stock per weekly confirmed
  case rose **1.19 → 1.59** (mean stock 08-22…08-28 = 822 against a weekly incidence that fell);
  cases with no recorded outcome fell **30.57% → 29.54%**; recoveries added **+144** in the seven days
  to the anchor. A decline driven by a *collapsing* denominator would show the mirror image of all
  three.
* **The rolling 7-day case total falls 25.8% over the eleven days to the anchor** — 656 (08-17), 642,
  625, 648, 615, 569, 564, 551, 505, 504, 494, **487** (08-28) — with one single-day blip (08-20).
  The rolling 7-day death total does the same: 359 (08-17) → **256** (08-28).
* **An Rt that has come down to ~0.8 is consistent with both published post-turn EVD shapes** —
  the Sierra Leone grind-down (2.9 → 0.3) and the DRC hover near 0.9.

Evidence it may be **overstated**:

* **Right-truncation still biases the newest week downward** — Frontiers 2024 is explicit that
  unadjusted recent data make estimates *"falsely low"*. Both the w/e 08-30 endpoint and the anchor
  sit inside that zone.
* **The rolling 7-day total turns back up at the very end**: 487 (08-28) → 508 (08-29) → **515**
  (08-30). Both of those points depend on the repaired 08-30 value, so the uptick is soft — but it is
  the one datum pointing the other way, and it is a direct argument for a *shallower* forward decline
  than ĝ.
* **The longer-window estimators are much shallower than the short ones**: the 3-week ratio is 0.9617
  and the 4-week ratio 0.9882, against a 1-week 0.913 and a 2-week Tue–Fri 0.856.
* **This outbreak demonstrably does bulk retrospective reclassification** (+304 / +199 on 07-22). One
  such batch would erase a week's decline on paper.
* **Mid-outbreak resurgence after an apparent turn is a documented EVD pattern** (source 7), and the
  2019 DRC multi-model paper is explicit that *"none of the models employed here would have
  anticipated the 2019 disease resurgence"*.

### 3.4 Method change: growth is estimated on the ROLLING 7-DAY TOTAL

Raw consecutive-day increments are unusable this round. After 2026-08-22 only **three** survive for
cases — 08-22: 56 (Sat), 08-25: 57 (Tue), 08-26: 81 (Wed) — because 08-23, 08-27, 08-29 and 08-30
carry no case value and 08-24 and 08-28 are therefore not consecutive to an observed predecessor.
Fitting a daily log-linear trend to those three reads the *day-of-week composition of the survivors*,
not the trend: the naive 14-day and 21-day daily fits returned 0.794 and 0.817/week, far steeper than
any dow-balanced estimator. The rolling 7-day total `S(t) = C(t) − C(t−7)` is day-of-week balanced by
construction, so every log-linear fit below is run on `ln S(t)`:

| window | cases | deaths |
|---|---|---|
| 14 d | 0.8079 | 0.8026 |
| 21 d | **0.9159** | **0.9108** |
| 28 d | **0.9946** | 1.0163 |
| 35 d | 0.9899 | 1.0207 |

### 3.5 Adopted current-regime estimate ĝ = 0.9127/week (Rt proxy 0.812)

An ensemble over trailing windows combined in logs (RAPIDD: a Bayesian average of simple reactive
models beats any single one):

```
0.16 x ln(0.9131) = -0.014542   # 1-week ratio (newest, noisiest)
0.14 x ln(0.8970) = -0.015211   # 2-week ratio
0.10 x ln(0.9617) = -0.003905   # 3-week ratio
0.08 x ln(0.9882) = -0.000948   # 4-week ratio
0.14 x ln(0.9408) = -0.008540   # two-week-BLOCK ratio (outage-immune)
0.16 x ln(0.8564) = -0.024794   # 2-week Tue-Fri like-for-like (NO interp, NO dow model)
0.08 x ln(0.8187) = -0.016003   # 1-week Tue-Fri like-for-like
0.08 x ln(0.9159) = -0.007027   # 21-day rolling-7 log-linear fit
0.06 x ln(0.9946) = -0.000326   # 28-day rolling-7 log-linear fit
                            sum = -0.091295  ->  g_hat = 0.9127/wk
```

The two Tue–Fri estimators carry the largest single share (0.24 combined) because they are the only
ones needing no interpolation, no dow model and no repaired value; the 3- and 4-week ratios are kept
at low weight precisely because they average across the pre-peak growth phase and so bias the
*current* rate upward.

Wallinga–Lipsitch gamma proxy with the reviewed EVD generation time (mean 15.4 d, SD 9.3 d ⇒
k = 2.742, θ = 5.616 d): r = ln(0.9127)/7 = **−0.01304/day** ⇒ **Rt ≈ 0.812**, and a halving time of
ln(2)/0.01304 = **53.1 days**. Rt has gone 1.229 (08-18) → 1.061 (08-25) → **0.812**.

Empirical volatility of the weekly log-ratios: **sd = 0.099** over the last 5 weeks, **0.137** over
the last 8. The simulation uses σ(x₁) = **0.100** — the low end of that range, but *above* last
round's 0.092, because a regime that has just changed is less predictable than one that has not.

Death-side ensemble under the identical weights: **ĝ_d = 0.8966/week** — deaths are coming off
marginally faster than cases. This sets the *level* of φ in §4, not the regime bands (§5).

### 3.6 Sensitivity — what if the repaired 2026-08-30 value (6,100) is wrong?

| estimator | with 6,100 | without it |
|---|---|---|
| w/e 08-30 new cases | 515 | **487** (trailing 7 days 08-21 → 08-28, both endpoints directly observed) |
| 1-week ratio | 0.913 | **0.863** |
| 2-week Tue–Fri ratio | 0.856 | **0.856** (uses only Mon/Fri observed endpoints — unaffected) |

Dropping the repair makes the measured decline **steeper**. The published forecast is therefore
conservative with respect to this uncertainty, and the headline is unaffected.

### 3.7 Adopted latent current weekly level L₀ = 517/week (73.9/day)

```
0.30 x 515.0  # w/e 08-30 (complete week; endpoint is the repaired grid value)
0.26 x 487.0  # trailing 7 days 08-21 -> 08-28, BOTH endpoints directly observed
0.14 x 564.0  # w/e 08-23 taken flat, no advance -- deliberate UPWARD hedge
0.16 x 539.5  # mean of the last two-week block
0.14 x 505.8  # Tue-Fri of w/e 08-30 scaled to 7 days
              -> 154.5 + 126.6 + 79.0 + 86.3 + 70.8 = 517.2  ->  adopted 517
```

Death-side analogue **D₀ = 272.9/week (39.0/day)**.

### 3.8 CFR diagnostics (all from the repo, anchor 2026-08-28)

| estimator | value | one week ago (08-21) |
|---|---|---|
| naive cumulative, 2862/5945 | **0.4814** | 0.4775 |
| lag-adjusted, deaths(t)/cases(t−5 d) = 2862/5585 | 0.5124 | 0.5190 |
| lag-adjusted, deaths(t)/cases(t−7 d) = 2862/5458 | **0.5244** | **0.5381** |
| lag-adjusted, deaths(t)/cases(t−10 d) = 2862/5208 | 0.5495 | 0.5707 |
| lag-adjusted, deaths(t)/cases(t−14 d) = 2862/4843 | 0.5910 | 0.6280 |
| resolved outcome, D/(D+R) = 2862/4189 | **0.6832** | 0.6877 |
| cases with no recorded outcome | 1756/5945 = **29.54%** | 30.57% |
| isolation stock per weekly case | **1.59** | 1.19 |
| weekly deaths ÷ same-week cases, last five weeks | 0.500, 0.525, 0.565, 0.545, 0.525 | — |

The naive cumulative CFR keeps rising (an arithmetic consequence of deaths accruing against a case
count that has stopped growing), but **every lag-adjusted ratio at 5, 7, 10 and 14 days fell**, and
the 7-day ratio — the one §6 uses — fell 0.5381 → **0.5244**. Outcome ascertainment improved again.
The resolved-outcome 0.683 sits near the WHO ERT's 70.8% but with 29.5% of cases unresolved and *Clin
Infect Dis* 2020's 44%-unreported-survival result it is untrustworthy in either direction, and it
sits far above the BDBV historical band of 0.30–0.50 (CEPI) — the main quantitative lever in §6.

**φ** (the coefficient in `deaths_week = φ·(0.60·cases_week + 0.40·cases_{week−1})`) solved from the
de-spiked weekly series: 0.5017 (w/e 08-02), 0.5396 (08-09), 0.5872 (08-16), **0.5173** (08-23),
**0.5054** (08-30). The four-week aggregate is 1,243.2 / 2,308.0 = **0.5386** (still carrying the
interpolation-sensitive peak week) and the two-week aggregate is 577.7 / 1,129.0 = **0.5117**.
Adopted **φ₀ = 0.512**, with a −0.002/week reversion. Sanity check at the anchor:
0.512 × (0.60 × 517 + 0.40 × 517/0.913) = 0.512 × 536.7 = **274.8 deaths/week** against the measured
D₀ = 272.9 — the death model is calibrated at the anchor to within 0.7%.

### 3.9 Uganda

20 confirmed, 2 deaths, 18 recoveries — every case resolved; realised CFR 2/20 = 0.10. 15 of 20 were
importations, 5 locally acquired. Last case **2026-06-21**. Since then DRC has added **4,897**
confirmed cases with **zero** Uganda importations, while contact tracing completed (821/831 finished
21-day follow-up, 0 active), 594/604 alerts verified, 5,465 travellers screened, 3,525 persons tested.

Two Jeffreys estimates of the current weekly importation hazard from 0 events bracket the truth:
**0.5/(9.71 + 1) = 0.0467/week** over the full elapsed window since the last case, and
**0.5/(5.29 + 1) = 0.0795/week** over the window for which zero reporting is actually *observed* (the
dashboard is byte-frozen at 2026-07-28 and is now **35 days stale**). §4 adopts the midpoint
**0.0631** — unobserved time is not credited as full evidence, but the containment indicators are.

---

## 4. Deliverable 3.1 — Numbers

**Model** (reactive, few-parameter, fitted to the recent window per the RAPIDD lesson; simulated at
*daily* resolution so the ragged 9-day `+1` window needs no fudge):

```
log weekly growth follows an AR(1) reverting to an uncertain long-run drift
  x1      ~ N(log 0.925, 0.100)       # first step, hedged UP from g_hat = 0.9127
  m       ~ N(log 0.950, 0.095)       # long-run drift: decline persists but shallower
  x_{k+1} = 0.62 x_k + 0.38 m + N(0, 0.088)
  shock (TWO-SIDED):
     with prob 0.11 an UP break   (+0.08..+0.30 in log, decay 0.72/wk) from a random week
     else with prob 0.13 a DOWN break (-0.30..-0.08 in log, decay 0.80/wk)
  L0      ~ LN(log 517, 0.100)        # latent reported weekly incidence at the anchor
  lambda(t) = (L0/7) * exp(cumsum of the per-day log growth), t = 1..30 days
              (for t <= 0, lambda(t) = (L0/7) * exp(t * ln(0.9131)/7) -- the realised recent rate)
observation
  A_k     = ascertainment random walk, sigma_step = 0.5 * CV(rho_DRC,cases) = 0.1016  [links to 3.4]
  backlog = 1{U < 0.15 * w_k} * Gamma(2, 100) cases     (w_k = block length / 7)
  cases_k ~ NegBin(size 20) around sum_{t in block k} lambda(t) * A_k + backlog
deaths
  phi_k   ~ N(0.512, 0.040) - 0.002k + N(0, 0.018), clipped [0.28, 0.80]
  deaths_k~ NegBin(size 24) around phi_k * sum_{t in block k}[0.60 lambda(t) + 0.40 lambda(t-7)]
            * A_k + death-backlog
```

**Why the first step is hedged UP, and by how much.** ĝ = 0.9127; x₁ is centred at 0.925 and the
long-run drift at 0.950. That is a deliberate ~3.6 pp/week hedge toward flat, justified by exactly
three things and no more: the right-truncation result (source 8), the uptick in the last two rolling-7
points (§3.3), and the shallower 3-/4-week ratios. It is **half the size** of the hedge that produced
three consecutive over-forecasts (§2.4), and it is applied in the direction the *shallower* evidence
points, not toward the prior round's answer.

**Why the death lag is only ~3 days.** The 0.60/0.40 blend has a mean lag of 0.40 × 7 = **2.8 days**
between a reported case and its reported death. That looks short against the Lancet ID 2024 review's
symptom-onset-to-death of 9.3 d — until one notes that *case reporting is itself delayed by about the
same amount here* (§7 puts onset→confirmed-report at ~11.2 d). The two delays very nearly cancel. The
empirical φ solve in §3.8 confirms it: with this blend φ stays in 0.50–0.59 across five weeks.

**Central path (medians, DRC).**

| horizon | window | new cases | 7-day-equiv | new deaths | 7-day-equiv | cum cases | cum deaths | cum CFR |
|---|---|---|---|---|---|---|---|---|
| anchor | — | — | (517) | — | (273) | 5,945 | 2,862 | 0.4814 |
| +1 (09-06) | 9 d | **645** | 502 | **342** | 266 | **6,590** | **3,204** | 0.4862 |
| +2 (09-13) | 7 d | **463** | 463 | **243** | 243 | **7,053** | **3,447** | 0.4887 |
| +3 (09-20) | 7 d | **437** | 437 | **228** | 228 | **7,490** | **3,675** | 0.4907 |
| +4 (09-27) | 7 d | **413** | 413 | **216** | 216 | **7,903** | **3,891** | 0.4923 |

Arithmetic: 5945 + 645 = 6590, +463 = 7053, +437 = 7490, +413 = 7903 ✓;
2862 + 342 = 3204, +243 = 3447, +228 = 3675, +216 = 3891 ✓.
The weekly-equivalent case path **517 → 502 → 463 → 437 → 413** averages
(413/517)^(7/30) = **0.9489, i.e. −5.1%/week** — materially gentler than ĝ = 0.9127 (−8.7%/week), as
the generalized-growth literature and the right-truncation caution require, and materially steeper
than the flat path the prior round published.

**A turning point IS imposed this round, and §5 supports it quantitatively.** The brief's rule is
that a turning point is imposed only if the turning-point deliverable supports it. It does:
`continued_trend` — which under the restated §5 taxonomy *means continued decline* — is modal at every
horizon (0.34–0.35), and **P(the level at +k is materially below now) = continued_trend + peak_decline
= 0.61 / 0.60 / 0.59 / 0.57** for cases and **0.70 / 0.64 / 0.61 / 0.59** for deaths.

**Near-in-sample checks.** Confirmed deaths at 2026-08-29 (2,911) and confirmed cases at 2026-08-30
(6,100) are both observed but sit past the anchor, inside the `+1` block. The model implies
2,862 + 342/9 = **2,900** against 2,911 (0.4% low) and 5,945 + 2 × 645/9 = **6,088** against 6,100
(0.2% low). Both are *near*-in-sample because L₀ uses them; the genuine out-of-sample check is in the
evidence script §10, where the trailing-7-day rate to the anchor (which uses neither) predicts
08-30 cases to **−0.26%** and 08-29 deaths to **−0.43%**.

**CFR.** The implied cumulative CFR drifts 0.4814 → **0.4862 → 0.4887 → 0.4907 → 0.4923** — inside
the BDBV historical band (CEPI 0.30–0.50) at every horizon, though near its top edge, and well below
this outbreak's own resolved-outcome 0.683. The *incremental* reported death:case ratio over the
forecast window is 1,029/1,958 = **0.5255**, which sits between the observed lag-5 (0.5124) and lag-7
(0.5244) ratios, not an assumption. **Corrected for the §6 ascertainment gap the implied true CFR is
0.5255 × ρ_cases/ρ_deaths = 0.5255 × 0.642/0.717 = 0.471** — upper-middle of the CEPI band. That is
the quantitative link between this deliverable and §6: the reported CFR is high *because cases are
less completely reported than deaths*, not because BDBV has become more lethal.

**Bands** are taken on the *cumulative increment* (so cumulative ≥ anchor everywhere) and the median
cumulative is re-set to anchor + Σ median weekly-new exactly. Cumulative-case 90% width widens
**680 → 1,033 → 1,466 → 2,014**; the `+4` cumulative-case 90% interval is **7,210–9,224**. New-count
90% width widens monotonically on a **7-day-equivalent** basis (cases 529 → 601 → 681 → 784; deaths
286 → 315 → 351 → 395) and in relative terms (cases hi90/lo90 = 2.73 → 3.37 → 4.23 → 5.51; deaths
2.76 → 3.30 → 4.08 → 5.16). In raw absolute terms the `+1` block is *wider* than `+2` (680 vs 601)
purely because it is 9 days long — the 7-day-equivalent column is the like-for-like one. The `+1`
case interval (392–1,072) is deliberately wide because `unreported_this_week` for DRC cases is 0.969
(§7), because the anchor sits two days inside the current week, and because both shock branches load
the tails.

**Uganda.** Weekly importation hazard `1 − (1 − 0.0631)^(w_k·(Λ_k/L₀)^0.55)` — a 6.3% baseline weekly
probability of ≥1 new confirmed case (§3.9), scaled by the *simulated* DRC incidence so the two
countries move together; because DRC incidence is now *falling*, the scaling drops below 1 and the
per-block probabilities decline across horizons (**0.0755 / 0.0584 / 0.0574 / 0.0556**). Onward
transmission is heavily damped by demonstrated containment, but the cluster-size tail is deliberately
fat (30% of seeded blocks draw Poisson(2.2) extra cases rather than Poisson(0.25)) because a fresh
importation would land in a district whose contact register is closed. Deaths use a drawn
CFR ~ **Beta(3.0, 7.0)** (median 0.288, 90% ≈ [0.11, 0.52]) — deliberately wide enough to span
Uganda's realised 2/20 = 0.10 (n = 20, so its binomial CI runs ~0.01–0.32), the BDBV historical
0.30–0.50 (CEPI) and this outbreak's own ascertainment-corrected CFR of 0.471.

Medians are 0 new cases and 0 new deaths at every horizon (cumulative stays 20 / 2), with
non-degenerate upper bounds: new-cases hi90 = **1** at every horizon; cumulative-cases hi90
**21/22/22/23**; cumulative-deaths hi90 **2/3/3/3**. **4-week P(≥1 new confirmed case in Uganda) = 0.225**
— matching 1 − continued_trend(+4) = 1 − 0.78 in §5, from the same draws. New-*deaths* hi90 is
honestly 0 at every weekly horizon: the per-block probabilities of ≥1 fatal confirmed Uganda case are
**0.0325 / 0.0246 / 0.0242 / 0.0232**, all below 0.05, so 0 genuinely *is* the 95th percentile.
Inflating it would be miscalibration; the risk is carried where it is real — the cumulative-deaths
band from +2 onward (hi90 = 3).

---

## 5. Deliverable 3.2 — Turning points

**Design choice retained: regimes are classified on the *latent* transmission path, not on the noisy
simulated report counts.** Classifying on observed weekly counts lets one noisy week or a backlog
batch masquerade as a turn — precisely the brief's "separate reporting artifacts from real turns".

Let `a_k = (Λ_k/Λ_0)^(7/days_from_anchor)` be the realised geometric **weekly** growth of latent
incidence from the anchor to the *endpoint* of horizon k, and `e_{k+1} = exp(x_{k+1})` the growth
ratio of the *next* step.

**The taxonomy has to be restated this round, because the current regime is itself a decline.**
In every prior round the present regime was growth, so `continued_trend` meant "growth continues",
`plateau` meant "growth stops" and `peak_decline` meant "it turns over". Now the epidemic is already
past its peak and falling at −8.7%/week, so the same four labels are anchored on the *present*
declining regime — which is the only reading under which all four remain mutually exclusive, jointly
exhaustive, and true to their names:

| regime | rule | reading |
|---|---|---|
| `reacceleration` | `ln a_k ≥ +0.045` (a_k ≥ 1.046) | the **level turns back up** — a genuine rebound, not noise |
| `plateau` | `−0.0463 ≤ ln a_k < +0.045` (a_k ∈ [0.955, 1.046)) | the **decline stalls**; net near-zero change in the level |
| `continued_trend` | `−0.1363 ≤ ln a_k < −0.0463` (a_k ∈ [0.8725, 0.9547)) | **the present decline persists** at about the present rate (±4.5% in log, symmetric about ln ĝ) |
| `peak_decline` | `ln a_k < −0.1363` **and** `e_{k+1} ≤ 1.02` | the **rollover steepens** and is still going at the endpoint |

The residual (`ln a_k < −0.1363` but rebounding sharply at the endpoint, `e_{k+1} > 1.02`) is routed
to `plateau` — a steep drop that has already bottomed out is a plateau at a lower level, consistent
with the brief's "up-then-down → plateau" endpoint logic. This is a small branch (≈0.02).

**Reading the numbers, stated explicitly because the label mapping changed:**
`continued_trend` no longer means "the epidemic keeps growing" — it means **"the epidemic keeps
falling at about the present rate"**. The union that answers "will the level be materially lower than
today?" is `continued_trend + peak_decline`:

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| DRC cases: P(level materially below now) | **0.61** | 0.60 | 0.59 | **0.57** |
| DRC deaths: P(level materially below now) | **0.70** | 0.64 | 0.61 | **0.59** |

Empirical support for the edges: the eight most recent weekly case ratios are 1.357, 1.164, 1.008,
1.072, 1.105, 0.881, 0.913 (and 1.058 before them). Under the new bands the **two most recent**
(0.881, 0.913) both sit inside `continued_trend`, and the June–July ratios that dominate the older
part of the record all sit in `reacceleration` — which is exactly why `reacceleration` is not driven
to zero despite a decisively negative current read.

**DRC cases:** continued_trend **0.35 / 0.35 / 0.35 / 0.34**; plateau **0.28 / 0.29 / 0.29 / 0.30**;
peak_decline **0.26 / 0.25 / 0.24 / 0.23**; reacceleration **0.11 / 0.11 / 0.12 / 0.13**;
`any_substantial_change` **0.65 / 0.65 / 0.65 / 0.66**. `continued_trend` is modal at every horizon
(median `a_k` = 0.9269 / 0.9305 / 0.9333 / 0.9355, all inside [0.8725, 0.9547)), matching §4's
declining median. The horizon profile is the epidemiologically right shape for a post-turn EVD
epidemic with no pharmaceutical lever: the *risk that the decline stalls* rises with horizon
(plateau 0.28 → 0.30, reacceleration 0.11 → 0.13) while the *chance the rollover steepens further*
falls (peak_decline 0.26 → 0.23), because a four-week-ahead endpoint has more opportunity to have
run into the oscillating phase the 2019 DRC study documents.

Against the prior round: `plateau` **0.12–0.14 → 0.28–0.30**, `reacceleration` 0.24–0.26 →
**0.11–0.13**, `peak_decline` 0.24–0.29 → 0.23–0.26. The bands themselves moved (they are re-centred
on ĝ, which fell from 1.0278 to 0.9127), so these are not like-for-like; the like-for-like statement
is the P(level materially below now) row above: last round the whole of that mass sat in the prior's
`peak_decline` (0.24 at +1, 0.29 at +4), and this round it is **0.61 at +1 and 0.57 at +4**.

**Death regimes use the SAME thresholds.** In this model the death path is a lagged 0.60/0.40 blend of
the *same* latent case path and the φ level cancels out of the growth ratio, so the death regime is
the case regime smoothed. Sharing the band is both the epidemiologically correct reading — the regime
is a property of transmission, not of the death-reporting stream — and what makes "a death regime
change ≤ the case one" hold **by construction**. `any_substantial_change` for DRC deaths is
**0.50 / 0.57 / 0.60 / 0.62**, below the case value (0.65 / 0.65 / 0.65 / 0.66) at every horizon;
`reacceleration` 0.04 / 0.07 / 0.08 / 0.10 against 0.11 / 0.11 / 0.12 / 0.13 for cases, because the
lagged blend mutes near-term change.

**Uganda** (baseline regime = zero transmission, 72 days at `forecast_date`): `continued_trend` = no
new confirmed case at all through +k; `reacceleration` = ≥2 cases in the endpoint block;
`peak_decline` = a resurgence that peaked (max ≥3) and has more than halved by the endpoint;
`plateau` = a contained blip. Cases: continued_trend **0.92 / 0.87 / 0.82 / 0.78** (⇒ 4-week
P(≥1 case) = 0.22, matching §4's simulated 0.2248). Deaths: 0.96 / 0.93 / 0.91 / 0.89, again ≤ cases
at each horizon. All 40 rows per country sum correctly and every value is interior (min 0.01, max 0.96).

---

## 6. Deliverable 3.4 — Underreporting (present-state nowcast, keyed to 2026-08-28)

**Interpretation note.** The brief's "Uganda ≤ DRC" is applied to **underreporting** (Uganda's
underreporting_rate ≤ DRC's, equivalently Uganda's reporting_rate ≥ DRC's). The opposite literal
reading would contradict every indicator in the repo (Uganda: 98.8% of listed contacts completed
21-day follow-up, 98.3% of alerts verified, 100% of cases with a resolved outcome; DRC: 29.5% of
confirmed cases with no recorded outcome, a +303.5-case retrospective batch on 07-22, and a sitrep
pipeline that mislabelled five of the last ten days). Flagged so the choice is auditable — same
convention as prior rounds.

**Triangulation for DRC cases.** With reported deaths ÷ reported cases on a 7-day lag =
2862/5458 = **0.5244** (down from 0.5381 last week), and writing that ratio as
`(ρ_deaths · CFR_true)/ρ_cases`:

| assumed CFR_true | assumed ρ_deaths | implied ρ_cases |
|---|---|---|
| 0.45 | 0.65 | 0.558 |
| 0.50 | 0.65 | 0.620 |
| 0.50 | 0.70 | 0.667 |
| 0.55 | 0.70 | 0.734 |
| 0.55 | 0.75 | 0.787 |
| 0.60 | 0.75 | 0.858 |

CFR_true is bounded below by the BDBV historical 0.30–0.50 (CEPI) and above by the West Africa
outcome-based 0.708 (WHO ERT); the new-variant status and the 44%-unreported-outcomes result widen
rather than shift it. Taken alone this triangulation points at ρ_cases ≈ **0.56–0.79** — the whole
window has shifted **up** about 0.02–0.03 from last week purely because the observed ratio fell.

**Signals, and why the adopted median rises to 0.642 from the prior round's 0.616:**

* **The lag-7 death:case ratio fell 0.5381 → 0.5244** (and lag-5 0.5190 → 0.5124, lag-10
  0.5707 → 0.5495, lag-14 0.6280 → 0.5910 — *all four* fell, which last week only three did) while
  nothing suggests BDBV became less lethal. Mechanically that is a *narrowing* case-vs-death
  ascertainment gap.
* **Outcome ascertainment improved again**: cases with no recorded outcome 30.57% → **29.54%**;
  recoveries +144 in seven days.
* **The detection ceiling has loosened sharply.** Isolation slots per weekly case rose 1.19 →
  **1.59** — the stock itself rose (mean 772 → 822) *while* weekly incidence fell. Both halves of that
  ratio moved the favourable way, which is a stronger signal than either alone, and it is direct
  evidence that the case decline is a fall in positivity rather than a fall in testing effort.
* **External calibration**: PLOS NTD 2018 finds Sierra Leone district reporting rates of 0.27–0.68
  early, rising to ≥0.83 late, and explicitly that *"reporting rates increased over the course of the
  epidemic in all districts"*. A DRC epidemic now past its peak, at week ~15, whose response has
  overtaken incidence, belongs above the middle of that range but not at the top.
* Against all of that: **the reporting pipeline itself degraded further** — the maintained
  per-indicator CSVs now stop at the anchor date itself, five of the last ten days are PDF-grid
  fallbacks, one of them (08-30) required a three-constraint repair from a two-value garbled grid,
  and the investigations series has been frozen since 08-05. That is a real argument for not revising
  ρ up further than ~0.03, and it is why the interval stays wide (90% span 0.423).

**Adopted (Beta distributions fitted to a target median and 5/95 percentiles, comonotone across
country × metric via one shared uniform so the transforms stay coherent draw-by-draw):**

| country | metric | Beta(a,b) | reporting_rate median [50%] (90%) | underreporting_rate median | factor median (90%) |
|---|---|---|---|---|---|
| DRC | cases | (8.260, 4.770) | **0.642** [0.547–0.728] (0.410–0.833) | 0.358 | **1.56** (1.20–2.44) |
| DRC | deaths | (10.160, 4.220) | **0.717** [0.631–0.793] (0.499–0.880) | 0.283 | **1.39** (1.14–2.00) |
| Uganda | cases | (12.613, 2.875) | **0.829** [0.756–0.887] (0.636–0.946) | 0.171 | **1.21** (1.06–1.57) |
| Uganda | deaths | (13.815, 2.022) | **0.889** [0.827–0.934] (0.716–0.975) | 0.111 | **1.13** (1.03–1.40) |

Deaths above cases in both countries: EVD deaths are found by post-mortem swabbing and safe-burial
teams even when the illness never reached the system, and the death-heavy 07-22 batch (batch CFR
0.640) is direct evidence that this stream eventually lands. The ρ_deaths/ρ_cases ratio falls
1.136 → **1.117**, which is the same statement as the lag-7 ratio falling — the two were revised
together, from one observation, not independently. Uganda is nudged **down** (0.836 → 0.829 cases,
0.895 → 0.889 deaths) despite eleven clean weeks, because the dashboard is byte-frozen and now 35
days stale — "no news" is weaker evidence than it looks, and it is one week weaker than last round.
No reporting_rate reaches 1.0 (max hi90 = 0.975). All three quantities are carried through the *same*
quantiles of the *same* distribution, so `underreporting_rate` = 1 − reversed reporting-rate quantile
and `underreporting_factor` = 1/reversed quantile exactly (verified to 2e-3 / 1e-2 in the validator).

CV(ρ_DRC,cases) is **0.2032**, down from 0.214; the 90% width is 0.423 against 0.429. See §9.2 for why
the numbers intervals nonetheless widen.

---

## 7. Deliverable 3.5 — Late reporting (w/e 2026-08-30 cohort)

**Cohort definition (it drives the magnitudes, so it is stated explicitly):** the true cases (resp.
deaths) *occurring* — illness onset / date of death — in **2026-08-24 … 2026-08-30**.
`unreported_this_week` is the share of that cohort not yet in the reported confirmed count **as of the
anchor, 2026-08-28**. The anchor falls **two days inside** the week, so the cohort's last two days have
not even occurred at the as-of instant: day ages are 4, 3, 2, 1, 0, 0, 0 and the mean cohort age is
**1.43 days** — *identical to last round*, so unlike last round the movement in the headline number is
**not** truncation geometry; it is delay (see below). High values are structural, not alarmist.

**Construction** (closed-form version of the *Nowcast-It* reverse-time-hazard right-truncation
formalism, source 9):

```
R(t)                 = rho * (1/7) * sum_{onset o in the week} F_Gamma(t - o ; mu, CV)   (F = 0 for t <= o)
unreported_this_week = 1 - R(anchor)
late_report_+k       = R(h_k) - R(h_{k-1})
still_unreported_+k  = 1 - R(h_k)
```

ρ is drawn from the **same §6 posterior** — this is what ties the two deliverables together. Delay
priors (Gamma, with a further lognormal ±16% on μ), each justified from the repo plus the Frontiers
2024 benchmark shape (50% recorded by ~6 d, 90% by ~13 d):

| series | μ prior | CV | justification |
|---|---|---|---|
| DRC cases | **11.2 d** | 0.72 | isolation stock ≈ 822 (mean 08-22…08-28) ÷ ≈69.6 confirmations/day = **11.8 d of laboratory queue**, plus ~3 d onset→presentation, discounted because the stock also holds suspects who are never confirmed. The naive pass-through would give ~12.9 d; **only part of the queue lengthening is passed through (10.2 → 11.2 d)** because the stock rose *while* confirmations fell, and §3.3/§6 read most of that as falling positivity (a real decline), not a slower laboratory |
| DRC deaths | 7.6 d | 0.85 | in-facility deaths report within a day or two; community deaths need a post-mortem swab — hence the fatter tail. Lengthened 7.2 → 7.6 d in step with cases, but less, because post-mortem swabbing is not queued behind the same laboratory |
| Uganda cases | 7.0 d | 0.65 | conditional on ≥1 true case occurring; its point forecast for the week is zero |
| Uganda deaths | 5.0 d | 0.80 | same, with in-facility detection |

Headline medians:

| country / metric | unreported now | late +1 | +2 | +3 | +4 | still unreported +4 |
|---|---|---|---|---|---|---|
| DRC cases | **0.969** | 0.301 | 0.173 | 0.081 | 0.033 | **0.381** |
| DRC deaths | **0.915** | 0.425 | 0.136 | 0.047 | 0.016 | **0.291** |
| Uganda cases | 0.933 | 0.557 | 0.164 | 0.033 | 0.006 | **0.173** |
| Uganda deaths | 0.849 | 0.618 | 0.099 | 0.017 | 0.003 | **0.112** |

The identities hold **exactly per draw** (algebraically the same random variable:
Σ late + still₊₄ = (R₄ − R₀) + (1 − R₄) = 1 − R₀). Because the median of a sum is not the sum of
medians, the published `late_report_fraction` medians are re-derived from the **rounded**
(u, still₊ₖ) ladder — `late₊ₖ = still₊(k−1) − still₊k` with `still₊₀ ≡ u` — and each row's 50/90%
limits rescaled by the same factor, so every printed identity holds **exactly at 3 dp**:
DRC cases 0.301 + 0.173 + 0.081 + 0.033 = **0.588** = 0.969 − 0.381 ✓;
DRC deaths 0.425 + 0.136 + 0.047 + 0.016 = 0.624 = 0.915 − 0.291 ✓;
Uganda cases 0.557 + 0.164 + 0.033 + 0.006 = 0.760 = 0.933 − 0.173 ✓;
Uganda deaths 0.618 + 0.099 + 0.017 + 0.003 = 0.737 = 0.849 − 0.112 ✓.

**This is a statement about truncation and delay, not about deterioration in the response.** It is
also the single most important caveat on this round's headline: at the anchor, ~96.9% of the current
week's true cases are not yet in the confirmed count, which is precisely the mechanism the Frontiers
2024 study identifies as making recent trends *"falsely low"*. It is why §4's forward decline is
hedged 3.6 pp/week gentler than the measured ĝ rather than being set at ĝ.

---

## 8. Deliverable 3.3 — Spillover

**Hazard model.** For neighbour *i*, `P(imported by +k) = E_draws[1 − (1 + w_i·ΔE_k/E)^(−α)]`, the
posterior-predictive of a Poisson hazard whose rate constant carries a **Jeffreys Gamma(α = 0.5,
rate = E)** posterior fitted to the record of **zero importations among the nine neighbours to date**.
`ΔE_k` is the **incremental** exportation pressure (in thousands of confirmed cases) between the anchor
and horizon k, built from the *simulated* DRC weekly incidence path of §4 so the DRC trajectory
automatically drives every neighbour's probability:

```
kernel  KER = [0.15, 0.55, 0.85, 1.00, 1.00, ...]   # share of a week's cases that have produced a
                                                    # DETECTED importation m weeks later
                                                    # (travel + ~8.5 d incubation + confirmation)
dE_k = sum_j  w_j * ( KER[k+j] - KER[j] )           # j = 0,1,2 : the anchor week and the two before
                                                    #   w/e 08-30 = 515, 08-23 = 564, 08-16 = 640
     + sum_{j=1..k} Lambda_j * KER[k-j]
```

Resulting ΔE at the median path (thousands of cases): **0.566 / 1.125 / 1.636 / 2.097** (against
0.621 / 1.251 / 1.885 / 2.525 last round — the whole decrease is the *declining* simulated DRC path).
Local transmission uses `q_i · E[1 − (1 + w_i·ψ_k·ΔE_k/E)^(−α)]` with ψ = [0.15, 0.35, 0.62, 0.85] — a
shift of roughly one serial interval (15.4 d, Lancet ID 2024) so an onward generation cannot precede
the importation.

**Absolute calibration — anchored on the realised base rate, not intuition.** A week that ended *m*
weeks before the anchor has already delivered `KER[m]` of its importation hazard, so the not-yet-
elapsed share of the three most recent weeks is subtracted from the cumulative count:
`5.945 − [515×0.85 + 564×0.45 + 640×0.15]/1000 = 5.945 − 0.788 = 5.157` thousand cases. With
Σw = 3.875 the Poisson exposure is `E = 3.875 × 5.157 = 19.985`, and zero importations have been
observed over it. The Jeffreys posterior mean is `c_ref = 0.5/19.985 = 0.02502` per 1,000 confirmed
cases per unit w (last round 0.02831 — the fall is exactly "one more zero week banked", and it
*compounds* with the lower ΔE this round). The retrospective posterior-predictive check is
`1 − (1 + 3.875×5.157/19.985)^(−0.5) = 1 − 2^(−0.5) = 0.293`: we would have given a ~29% chance that
at least one of the nine had already recorded an importation, and observed the 71% branch.

**Connectivity weights w_i (relative, South Sudan = 1.00) and q_i — structural prior, evidence-based
where possible, flagged as a prior where not.** The active zone is eastern DRC / Ituri, which borders
Uganda and South Sudan; informal daily cross-border movement for trade, health care and family visits
is documented on that corridor (PLOS GPH: ~5,000 crossings per market day, ~2,000 on non-market days,
unofficial points of entry preferred *"because they had less or no restrictions: like absence of
health screening"*); Rwanda, Tanzania and Kenya are the principal onward African destinations. `q_i`
is lower where preparedness is stronger (Rwanda 0.25, Kenya 0.22, Tanzania 0.28) and higher where
health systems are weakest (South Sudan 0.45, CAR 0.45). **Weights are unchanged from the prior round
— nothing in this week's data changes the corridor *ranking*; only the *level* moves, and it moves
through ΔE and c_ref.**

| neighbour | w | q | imported +1 | imported +4 | local +4 |
|---|---|---|---|---|---|
| South Sudan | 1.00 | 0.45 | 0.0139 | **0.0492** | 0.0190 |
| Rwanda | 0.77 | 0.25 | 0.0107 | 0.0385 | 0.0083 |
| Tanzania | 0.50 | 0.28 | 0.0070 | 0.0255 | 0.0061 |
| Kenya | 0.45 | 0.22 | 0.0063 | 0.0231 | 0.0043 |
| Burundi | 0.34 | 0.35 | 0.0048 | 0.0176 | 0.0053 |
| Central African Republic | 0.32 | 0.45 | 0.0045 | 0.0166 | 0.0064 |
| Republic of the Congo | 0.20 | 0.35 | 0.0028 | 0.0105 | 0.0031 |
| Zambia | 0.16 | 0.28 | 0.0023 | 0.0084 | 0.0020 |
| Angola | 0.135 | 0.30 | 0.0019 | 0.0071 | 0.0018 |
| **ANY_NEIGHBOUR** | | | **0.0530** | **0.1809** | **0.0550** |

**P(ANY non-affected neighbour records an importation by +4) = 0.181** — down **23.6%** from 0.237,
because the DRC path now *declines* and because nine neighbours have gone ~15 weeks and 5,945 cases
with zero importations. Uganda is excluded from the neighbour set (it is a source, not a neighbour),
but its realised **15 importations** are the proof that the corridor mechanism is real; they are
carried in the *relative* weights (the epicentre is adjacent to Uganda and South Sudan), not in
`c_ref`, because they occurred in May–June before border screening scaled.

Coherence at +4: max_i = 0.0492 ≤ ANY 0.1809 ≤ Σ_i = 0.1965 ✓ (local: 0.0190 ≤ 0.0550 ≤ 0.0563 ✓);
every series non-decreasing in k; local ≤ imported at every neighbour × horizon; all values interior
(min 0.0001, max 0.1809). ANY is computed from the **published, rounded** per-neighbour values, so
`ANY = 1 − ∏(1 − p_i)` is exact as printed (validator tolerance 5e-4).

---

## 9. Cross-deliverable coherence (the point of the combined pass)

Everything below is enforced by construction — the five deliverables read the same anchors and, for
four of the five, the same 200,000 simulated paths.

1. **Numbers ↔ turning points.** Both come from the *same* draws: the numbers CSV reports quantiles of
   the observed counts, the turning-point CSV reports regime frequencies of the latent paths behind
   those same counts. The **declining** median (weekly-equivalent new cases 517 → 502 → 463 → 437 →
   413; median `a_k` = 0.9269 / 0.9305 / 0.9333 / 0.9355) sits inside the `continued_trend` band
   [0.8725, 0.9547) at every horizon, which is why `continued_trend` is modal (0.34–0.35) — checked
   mechanically by the validator, which fails if any other regime is modal for DRC cases. The brief's
   rule is satisfied quantitatively and in the right direction: the median declines, and
   **P(level materially below now) = continued_trend + peak_decline = 0.57–0.61**, against the prior
   round's 0.24–0.29 for the same question. `plateau` at 0.28–0.30 is the same hedge that produces the flat
   upper tail in §4 (new-cases hi90 1,072 against a 645 median at +1) — the shared UP shock branch and
   the mean-reverting drift `m`; `peak_decline` at 0.23–0.26 is the DOWN branch, which is why the
   `+4` new-case lo90 (174) sits far below a pure ĝ-continuation. Uganda's zero median matches
   continued_trend 0.92 → 0.78, and its 4-week P(≥1 case) of 0.2248 is literally 1 −
   continued_trend(+4) = 0.22 within rounding.
2. **Numbers ↔ underreporting.** The §6 posterior is not a bolt-on: its coefficient of variation
   drives the ascertainment random walk inside the numbers simulation (σ_step = 0.5 · CV(ρ_DRC,cases)
   = 0.5 × 0.2032 = **0.1016**, down from 0.1070). The ρ distribution narrowed marginally (CV
   0.214 → 0.203), so *that channel* pushes intervals narrower — and the CSVs show what actually
   happened, in two parts. **Per-block new counts widened**: the 90% relative widths (hi90/lo90) are
   2.73 / 3.37 / 4.23 / 5.51 against last round's 2.66 / 3.25 / 4.04 / 5.29, wider at every horizon,
   because σ(x₁) was raised 0.092 → 0.100 (a regime that has just turned is less predictable) and the
   two-sided break stayed live at 0.24 total. That is the explicit price of the §3.3 ambiguity and of
   `unreported_this_week` = 0.969. **Cumulative intervals are relatively tighter**: the `+4`
   cumulative-case 90% width is **0.255** of the median against 0.346 last round — correctly so,
   because cumulative uncertainty is dominated by *compounding* growth uncertainty and ĝ fell from
   1.0278 to 0.9127, leaving far less room for the path to run away. Both movements are small and
   both are traceable to a named driver. The projected cumulative CFR path (0.4814 → 0.4923) is the
   case-vs-death ascertainment gap made explicit: deaths are better reported than cases (ρ 0.717 vs
   0.642, ratio **1.117**, down from 1.136), which is precisely why the reported incremental
   death:case ratio of 0.5255 corresponds to a **true** BDBV CFR of 0.5255 × 0.642/0.717 = **0.471**.
   φ's *fall* in §3.8 (0.587 → 0.517 → 0.505 over three weeks) is the same statement as §6's upward
   revision of ρ_cases; both were revised together from the lag-7 ratio moving 0.5381 → 0.5244.
3. **Late reporting ↔ underreporting.** They share the ρ draws. `still_unreported_+4` is
   `1 − ρ·F_delay(≈31 d)`, so it converges on — and stays just above — `underreporting_rate` by
   construction: DRC cases **0.381 vs 0.358** (ratio 1.064); DRC deaths **0.291 vs 0.283** (1.028);
   Uganda cases **0.173 vs 0.171** (1.012); Uganda deaths **0.112 vs 0.111** (1.009). Backfill is
   therefore never double-counted as permanent undercount: the recoverable part is exactly Σ late
   (DRC cases **0.588** of the cohort), the permanent part is the residual **0.381**. Same order of
   magnitude everywhere and ≥ in all four cases, as the brief requires. The DRC-cases ratio rose
   1.036 → 1.064 because μ lengthened 10.2 → 11.2 d, so four weeks now recovers slightly less of the
   tail — a delay effect, correctly propagated.
4. **Late reporting ↔ numbers.** `unreported_this_week` of **0.969** for DRC cases (up from 0.965) is
   why (a) the `+1` 90% interval is deliberately wide (392–1,072, a 2.73× ratio), (b) `L₀` was set by
   ensemble rather than by the newest week alone (§3.7), and (c) the median path declines at
   −5.1%/week rather than at the measured −8.7%/week. **This is the round's central judgement call and
   it is made explicitly and in the opposite direction from the last three rounds.** The evidence for
   the turn is unusually clean (two complete post-peak weeks, a like-for-like comparison with four
   directly-observed endpoints, two independent confirmation streams, three surveillance indicators
   moving the favourable way), so the turn is taken into the median; right-truncation is priced as a
   *partial* hedge on the *rate*, not as a reason to refuse the turn. The 15%-per-block forward batch
   term inflates the upper tail — the asymmetric carrier of the retrospective-reclassification story
   of §3.1, and the specific way another ~300-case batch would show up.
5. **Spillover ↔ the rest.** Same affected set (DRC; Uganda), same anchor date and anchor values, same
   hotspot read (eastern DRC / Ituri, adjacent to Uganda and South Sudan). The importation hazard
   integrates the *simulated* DRC weekly incidence path, so the draws that §5 records as
   `reacceleration` are the same draws that produce the highest neighbour probabilities, and the draws
   §5 records as `peak_decline` are the same draws that produce the lowest. Because §4's median path
   now **declines**, spillover falls in step (ANY imported +4: 0.2368 → **0.1809**, −23.6%; ANY local
   +4: 0.0738 → 0.0550) — the two deliverables could not move in opposite directions. Uganda's own
   importation hazard in §4 uses the identical incidence scaling, which is why Uganda's 4-week P(≥1)
   eased 0.252 → **0.225**: the baseline Jeffreys hazard fell 0.064 → 0.063 (one more zero week) and
   the DRC scaling now *subtracts* from it. Neighbours adjacent to the epicentre (South Sudan, Rwanda)
   top the ranking; distant DRC borders (Angola, Zambia, Republic of the Congo) sit an order of
   magnitude lower.

---

## 10. Self-check summary

Run `python3 scripts/all_forecast_validate_all_2026-09-01.py` → **1,501 checks, ALL PASS
(0 failures)**.

* **Shared frame**: `forecast_date` = 2026-09-01, `anchor_date` = 2026-08-28, `days_from_anchor`
  ∈ {9, 16, 23, 30} and `horizon_date` ∈ {2026-09-06, 09-13, 09-20, 09-27} verified **identical as a
  set** in all three CSVs that carry them, with the horizon label matched to the date row-by-row;
  `current_week_ending` = 2026-08-30 in every late-reporting row; the underreporting CSV carries the
  same forecast/anchor dates and no horizon columns. All five headers match the specified schema
  exactly.
* **Interval ordering** `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` verified on all 32 numbers, 12
  underreporting and 36 late-reporting rows.
* **Numbers**: 16 rows/country; every value a non-negative integer; cumulative median = anchor +
  Σ median weekly-new exactly and cumulative lo90 ≥ anchor at every horizon; cumulative 90% width
  strictly widening on both DRC series and non-decreasing on Uganda's (integer-granular around a zero
  median); new-count **7-day-equivalent** 90% width strictly widening on both DRC series (the raw
  absolute `+1` width is larger than `+2` only because the `+1` block is 9 days); projected DRC
  cumulative CFR 0.4862–0.4923, inside the CEPI 0.30–0.50 band; Uganda new-case hi90 = 1 at every
  horizon and cumulative-case hi90 above the anchor at every horizon.
* **Turning points**: 40 rows/country; `continued_trend + any_substantial_change = 1.00` and
  `plateau + peak_decline + reacceleration = any_substantial_change` exactly at 2 dp everywhere;
  deaths' `any_substantial_change` ≤ cases' at all 8 country × horizon pairs; every probability
  strictly interior (0.01–0.96); `continued_trend` modal at every DRC-cases horizon, matching the
  declining median path; the profile is shallow and non-monotone-permitted across horizons, as a
  point-in-time quantity may be.
* **Spillover**: 8 rows per neighbour × 9 + 8 ANY_NEIGHBOUR = 80 rows; non-decreasing in k;
  local ≤ imported everywhere; max_i ≤ ANY ≤ Σ_i for both events at all four horizons and
  ANY = 1 − ∏(1 − p_i) on the published rounded values; all interior.
* **Underreporting**: 6 rows/country; the 1 − x and 1/x transforms exact on reversed quantiles;
  Uganda underreporting < DRC for both metrics; no reporting_rate hi90 = 1.0 (max 0.975); rates 3 dp,
  factor 2 dp; no horizon columns.
* **Late reporting**: 18 rows/country; all three identities hold on the published medians exactly at
  3 dp; `still_unreported` non-increasing including from `unreported_this_week`; all fractions in
  [0,1]; `still_unreported_+4 ≥ underreporting_rate` and within a factor 2 of it, for all four
  country × metric pairs.
* **Provenance**: every outbreak figure traces to `data/processed/`; the repair of every garbled row
  is forced by three simultaneous constraints and reproduced by
  `scripts/bdbv_data_20260901.py`, which asserts the anchors and full monotonicity on load. Every
  method or parameter taken from outside the repo is cited in §1.2 with a URL and an access date.
