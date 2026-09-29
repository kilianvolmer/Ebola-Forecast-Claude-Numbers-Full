# 2026 Bundibugyo EVD outbreak — DR Congo — complete forecast set

**`forecast_date` 2026-09-29 · `anchor_date` 2026-09-26 · information cutoff 2026-09-29T01:00Z ·
one shared frame across all five CSVs · country = DRC only**

---

## 0. Headline

**The decline that appeared two rounds ago is now unambiguous and sustained, and this round's
central change is to stop hedging it toward flat — but to let it *decelerate* for a reason that is
structural rather than statistical.**

1. **Reported confirmed cases have fallen for eleven consecutive days on a fully day-of-week-
   balanced basis.** The rolling-7 confirmed-case total went **596 (09-12) → 395 (09-26)**, with
   every 7-day-on-7-day ratio below 1 since 09-15. The adopted current-regime estimate is
   **ĝ = 0.8144/week (−18.6%)**, Rt proxy **0.610**, halving time **23.6 days**.
2. **Deaths fell with them and the reported death-to-case relationship did not move.** Rolling-7
   deaths **300 (09-12) → 202 (09-26)**, ĝ = **0.8339/week**, Rt proxy **0.649**. The rolling-7
   D/C ratio over the last five weeks is 0.471, 0.497, 0.467, 0.486, 0.511 — no drift.
3. **The national decline is the sum of two very different provincial regimes.** Ituri (≈70% of
   current incidence) is declining steadily at ≈ −9.5%/week; North Kivu surged (+73% over the 21
   days to 23 Sep) to a mid-September peak and has since dropped hard. A single national
   extrapolation therefore *over-extrapolates*: the steep −18.6%/week contains a one-off
   North-Kivu post-peak collapse that cannot repeat every week. The forecast is built on the two
   blocs separately, and the national decline decelerates from **0.859 → 0.888 → 0.908 → 0.922**
   per week rather than staying at 0.814.
4. **The prior round over-predicted by 24% (cases) and 19% (deaths)** — the third consecutive
   over-prediction (§2.4). That is why the hedge is *structural* (composition) rather than the
   prior round's naive retention of only 62% of ln ĝ, and why the median path is much closer to
   the measured decline than last round's was.
5. **Intervals are far wider than the model's own parametric spread would give.** A backtest of
   the same reactive estimator on this series (§3.7) puts the 1-week-ahead predictive log-sd at
   **0.20–0.22** and the 4-week at **0.32–0.44**; the published intervals carry
   **0.189 / 0.264 / 0.362 / 0.487**. Last round's +1 band was far too wide, this round's is
   evidence-calibrated.

Published weekly-equivalent path for new confirmed cases: **395 → 323 → 291 → 269 → 253**
(cumulative −36% over four weeks). `continued_trend` is modal at every horizon
(0.56 / 0.74 / 0.77 / 0.75 for cases), with `reacceleration` rising 0.07 → 0.14 because North Kivu
demonstrated within this outbreak that a provincial surge can appear without warning and because
**no pharmaceutical lever can change the trajectory inside the window** (§1.2 source 2).

---

## 1. Sources

### 1.1 Outbreak data — in-repo only (every current-outbreak count below traces to these files)

| file | what is taken from it |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC daily cumulative confirmed cases / confirmed deaths / recovered / suspects-in-isolation, 2026-05-14 … **2026-09-26** (128 data rows; 127 case rows, 126 death rows) |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance: maintained per-indicator GitHub CSVs reach **2026-09-21**; 2026-09-22 … 09-26 come from the INSP sitrep PDF-grid fallback (`insp_gap_fallbacks`, `insp_fallback`); `github_parser_conflicts` (49 entries) |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new / cumulative confirmed cases, 2026-05-15 … 2026-07-28 — used only for the exportation base rate |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda dashboard snapshot: 20 cases (15 imported, 5 local), 2 deaths, 0 active contacts, 0 admissions, 5,465 travellers screened |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | `dashboard_as_of_date` 2026-07-28 |
| `data/processed/README_bdbv2026_mobility_data.md` | DRC→Uganda point-of-entry passenger volumes (7 PoEs, 4,357 mean daily passengers); the absence of equivalent data for any other border |
| `data/processed/outdated_INSP_reports.csv` | superseded-sitrep audit; the newest entry (2026-09-26, sitrep n°131 of 22-09 superseded) touches the recent window and is noted in §3.1 |
| `reasoning/2026-09-22_all-forecast-full.md`, `forecasts/all/*/2026-09-22_full.csv` | the prior, used only for scoring in §2.4 — not copied |

**No current-outbreak count in this document or in the five CSVs comes from the web or from
memory.** Web sources supply method parameters, historical analogues, qualitative response
context, and the *provincial composition* of incidence (which is structure, not a count target);
each is cited inline.

**Scripts (reproducible, seed 20260929).**

* `reasoning/code/all_forecast_evidence_2026-09-29.py` — data screen, monotonicity, de-spiking,
  weekly aggregation, growth ensemble, Rt proxy, day-of-week profile, death-kernel fit, CFR
  diagnostics, the grid-column-shift test, Uganda exposure, prior-round scoring. Writes
  `_evidence_2026-09-29.json`.
* `reasoning/code/all_forecast_backtest_2026-09-29.py` — the in-sample backtest that calibrates
  interval width. Writes `_backtest_2026-09-29.json`.
* `reasoning/code/all_forecast_2026-09-29.py` — one 240,000-path Monte Carlo feeding Numbers,
  Turning points and Spillover, plus the 120,000-draw reporting-rate posterior (Underreporting)
  and delay-scenario ensemble (Late reporting). Writes all five CSVs plus
  `_forecast_2026-09-29.json` and `_params_2026-09-29.json`.
* `reasoning/code/all_forecast_validate_2026-09-29.py` — **1,443 assertions; 1,443 passed,
  0 failures.**

### 1.2 Method, parameter and context sources from the web (all accessed 2026-09-29)

1. **The provincial split of current incidence — the structural core of this round.**
   WHO Disease Outbreak News, *Ebola disease caused by Bundibugyo virus — Democratic Republic of
   the Congo*, https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618 (as of
   2026-09-23): 7,890 confirmed cases / 3,799 deaths; **63 health zones across 7 provinces**;
   **Ituri remains the epicentre with 6,032 cumulative cases**; Ituri "declined gradually from
   mid-August peaks", North Kivu "experienced a substantial increase reaching mid-September highs
   before recent declines", Haut-Uélé shows sustained transmission, Tshopo renewed activity;
   expansion to **"Dungu health zone in Haut-Uélé province, bordering South Sudan"** and Bulu in
   Sud Ubangi; risk for bordering countries assessed **high**, rest of Africa low.
   ECDC, *Ebola disease outbreak in the DRC and Uganda*,
   https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda (as of
   2026-09-28): 8,067 confirmed cases / 3,901 deaths (**identical to the repo anchor**), with the
   provincial breakdown **Ituri 6,155 · North Kivu 1,523 · Haut-Uélé 331 · Tshopo 43 · Bas-Uélé 10
   · South Kivu 3 · Sud Ubangi 2** (sums to 8,067); Uganda's outbreak declared ended; EU/EEA
   importation risk "very low".
   → `share_A` (§3.4) and the bloc growth rates; the corridor weights in §8.
2. **No pharmaceutical lever can move the reported curve inside the window.** CEPI,
   https://cepi.net/new-studies-test-whether-existing-ebola-vaccines-can-generate-immune-responses-bundibugyo;
   WHO, *Experts convened by WHO advise on candidate treatments and vaccines for Ebola disease
   caused by Bundibugyo virus* (2026-05-28),
   https://www.who.int/news/item/28-05-2026-experts-convened-by-who-advise-on-candidate-treatments-and-vaccines-for-ebola-disease-caused-by-bundibugyo-virus;
   WHO emergency guidance B09884 (2026-08-31), https://www.who.int/publications/i/item/B09884;
   Wikipedia, *2026 Central Africa Ebola epidemic*,
   https://en.wikipedia.org/wiki/2026_Central_Africa_Ebola_epidemic: **Ervebo is the only licensed
   Ebola vaccine and there is no licensed vaccine against Bundibugyo virus**; cross-protection
   evidence is "insufficient"; a Phase 3 rVSV-ZEBOV study was authorised 2026-07-31 and
   **~2,007 health and frontline workers** had been vaccinated as of 2026-09-06.
   → **Assessed intervention effect: essentially none from pharmaceuticals inside 2026-09-27 …
   10-25.** 2,007 vaccinations among frontline workers in a population of tens of millions, with
   unproven cross-protection, cannot bend a national reported curve in four weeks. The decline is
   therefore attributed entirely to non-pharmaceutical response (case-finding, isolation capacity,
   safe burials, community engagement) and to susceptible depletion in the earliest clusters —
   which is why it is modelled as a *continuing but decelerating* process rather than a step change.
3. **Real-time EVD forecasts over-predict, and calibration collapses beyond two weeks.**
   Funk et al., *Assessing the performance of real-time epidemic forecasts: Ebola in Western Area,
   Sierra Leone 2014-15*, https://pmc.ncbi.nlm.nih.gov/articles/PMC6386417/ (verbatim): systematic
   overestimation of **"12% bias"** at 1 week, **"20%"** at 2, **"30%"** at 3, **"40%"** at 4,
   **"44%"** at 5; Anderson–Darling calibration p = 0.26 / 0.14 / **0.03** / **< 0.01**; *"good
   probabilistic calibration was achievable at short time horizons of one or two weeks ahead but
   model predictions were increasingly unreliable at longer forecasting horizons."*
   → the sharply widening bands beyond +2, and (with §2.4) the decision not to hedge the measured
   decline back toward flat.
4. **Resurgence after an apparent turn is documented and was not anticipated by any model.**
   *Multi-model forecasts of the ongoing Ebola epidemic in the DRC, March–October 2019*, J R Soc
   Interface, https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568/ (verbatim): *"none of the models
   employed here would have anticipated the 2019 disease resurgence"*; *"The multiple Ebola
   resurgences associated with these instabilities have resulted in a multimodal incidence
   pattern"*; *"Fluctuations in error and MIS do not reveal a declining pattern in forecast
   uncertainty as the epidemic progresses"*; in the decline phase the best approach reached
   **80.6%** PI coverage against **55.6%** for the Richards model.
   → `p_reaccel_shock = 0.10`, the diffuse `gB_inf`, and the fat upper tails at +3/+4.
5. **Mid-outbreak DRC EVD waves stall rather than decline monotonically.** Chowell, Tariq & Hyman,
   *A novel sub-epidemic modeling framework for short-term forecasting epidemic waves*, BMC
   Medicine 2019, https://pmc.ncbi.nlm.nih.gov/articles/PMC6704534/: the framework supports
   *"stable incidence patterns with sustained or damped oscillations"*; applied to the DRC Ebola
   epidemic it found 4 sub-epidemics with the decline parameter q *"estimated to be very low"*;
   MIS 89.6 vs 463.2 and 95% PI coverage 75.0% vs 28.1% against logistic growth.
   → the long-run attractors `gA_inf = 0.930`, `gB_inf = 0.920` (a floor under the decline, not a
   continuation of −18.6%/week).
6. **EVD epidemiological parameters.** *Ebola virus disease mathematical models and
   epidemiological parameters: a systematic review*, Lancet Infect Dis 2024,
   https://www.thelancet.com/article/S1473-3099(24)00374-8/abstract: random-effect estimates
   **15.4 days (95% CI 13.2–17.5) serial interval**, 8.5 days incubation, **9.3 days
   symptom-onset-to-death**. → the Wallinga–Lipsitch Rt proxy (gamma GI, mean 15.4 d, sd 9.3 d),
   the post-mortem-detection delay component in §7, and the local-transmission kernel in §8.
7. **Surveillance completeness — the primary evidence for §6.** CDC MMWR, *Notes from the Field:
   Characteristics and Monitoring of the 2026 Outbreak of Ebola Disease Caused by Bundibugyo Virus
   — DRC, August 2026*, https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm (data as of
   2026-08-21): 5,458 confirmed cases and 2,606 (48%) confirmed deaths; Ituri 84% of cases;
   **59% of confirmed deaths occurred outside Ebola treatment units**; an average of **10.6
   contacts per case against a ≥20 target**; only **"15%–20%"** of new confirmed cases had been
   previously identified as known contacts.
8. **Contact tracing falls far short.** UN News via GlobalSecurity, 2026-09-23,
   https://www.globalsecurity.org/security/library/news/2026/09/sec-260923-unnews01.htm (verbatim
   figures): **Ituri −26%, Haut-Uélé −15%, North Kivu +73% over 21 days**; *"the outbreak is still
   not under control and remain spread across a wide geographic area"*; **approximately one in
   three new infections are identified only after deaths occur outside treatment centres**; *"too
   many new infections are still being detected without a known epidemiological link"*; nearly
   1,400 beds across 49 treatment centres, 25 laboratories, up to 2,500 tests daily; contact
   tracing success almost 88%.
   Africa CDC via US News, 2026-09-25,
   https://www.usnews.com/news/world/articles/2026-09-25/congo-ebola-contact-tracing-falls-far-short-as-outbreak-spreads-africa-cdc-chief-says
   (retrieved via search index; the page itself returned HTTP 503 on direct fetch, so it is used
   only for the single figure reported in the index): about **30,000 contacts identified against
   more than 400,000 expected**, with **83.4%** of identified contacts under follow-up.
9. **Access, security and funding constraints.** UN News via GlobalSecurity, 2026-09-15,
   https://www.globalsecurity.org/security/library/news/2026/09/sec-260915-unnews01.htm: the virus
   spans *"a very vast geographic area"* over two time zones; *"roads are massive potholes…trucks
   disappear into the mud"*; violence against responders; **North Kivu weekly cases doubling from
   ~100 to ~200** with Butembo and Katwa flagged as high-risk; the $1.3 bn humanitarian response
   **49% funded**. → the low-side weight in §6 and the "response gaining ground but slowly" read.
10. **WHO's own characterisation of the turn.** STAT, 2026-09-16,
    https://www.statnews.com/2026/09/16/ebola-outbreak-drc-who-cautious-optimism/: Tedros —
    *"disease transmission rates are declining in most of the affected provinces"*, from a high
    baseline, with *"months of work remaining"*. → external corroboration that the fall in the
    repo series is real incidence, not a reporting collapse.
11. **Reporting-delay / right-truncation benchmark.** *Increasing situational awareness through
    nowcasting of the reproduction number*, Frontiers in Public Health 2024,
    https://www.frontiersin.org/journals/public-health/articles/10.3389/fpubh.2024.1430920/full
    (verbatim): the surveillance system took about **6 days (95% quantile 5–8) to record 50% of
    cases** and about **13 days (95% quantile 7–17) to record 90%**. → the delay-shape benchmark
    for §7.
12. **Underreporting magnitude in an African EVD epidemic.** Dalziel et al., *Unreported cases in
    the 2014-2016 Ebola epidemic*, PLOS NTD 2018,
    https://pmc.ncbi.nlm.nih.gov/articles/PMC5806896/ (verbatim): reporting rate on 2014-10-20 was
    **0.68 (CrI 0.45–0.73)** in Western Area Urban, 0.55 Western Area Rural, **0.27** Bombali,
    **0.33** Bo, rising to 0.96 (0.93–0.98) in the capital by 2015-01-05, and *"reporting rates
    increased over the course of the epidemic in all districts… so that by March 30, 2015,
    reporting rates in all districts were estimated to be at or above"* 0.83.
    → the primary external calibration for §6.

*(No source was used for laboratory, diagnostic, specimen-handling, clinical-management or
dosing content; where a source contains such material it was not read into this analysis and only
the population-level finding above was taken.)*

---

## 2. Shared frame (identical in every CSV that carries the field)

### 2.1 Dates

* `forecast_date` = **2026-09-29** (Tuesday), from the runtime contract.
* Information cutoff = **2026-09-29T01:00Z**. Nothing published after it is used.
* `anchor_date` = **2026-09-26** (Saturday) — the latest date on or before the cutoff on which the
  DRC series reports cumulative confirmed cases or deaths. It carries **both**.
* Horizons = the first four Sundays strictly after `forecast_date`:

  | horizon | `horizon_date` | `days_from_anchor` | block covered | block length |
  |---|---|---|---|---|
  | `+1` | **2026-10-04** | **8**  | 2026-09-27 … 10-04 | **8 days** |
  | `+2` | **2026-10-11** | **15** | 2026-10-05 … 10-11 | 7 days |
  | `+3` | **2026-10-18** | **22** | 2026-10-12 … 10-18 | 7 days |
  | `+4` | **2026-10-25** | **29** | 2026-10-19 … 10-25 | 7 days |

  The blocks tile `[anchor_date+1, +4]` exactly, so cumulative = anchor + running sum of `new`.
* **The `+1` increment spans 8 days, not 7** — forced by the Saturday anchor. It matters when
  reading the CSV: the `+1` new-case median of **369 is 323 on a 7-day-equivalent basis**
  (369 × 7/8). Every weekly-equivalent figure in §4 and §5 is computed that way.
* `current_week_ending` (late reporting) = **2026-09-27** — the latest Sunday on or before
  `forecast_date`. The cohort is the onset/death week **2026-09-21 … 09-27**, whose per-day ages
  at 09-27 are 6,5,4,3,2,1,0 (mean cohort age **3.0 days**).
  `horizon_week_ending` at `+k` = 2026-09-27 + 7k = **2026-10-04 / 10-11 / 10-18 / 10-25** — the
  same dates as `horizon_date`, as required.

### 2.2 Country and neighbour set

**Forecast country: DRC only.** Other countries enter only through the spillover deliverable.

Neighbour set = DRC's nine land-border neighbours, exactly as specified:
**Angola, Burundi, Central African Republic, Republic of the Congo, Rwanda, South Sudan,
Tanzania, Uganda, Zambia.**

* **Uganda is a neighbour this round, not part of the forecast target.** Its own outbreak (20
  cases, 15 imported / 5 local, 2 deaths; last new case 2026-06-21) was declared over on
  2026-07-28 and WHO-certified in late August (source 1). Under the event definition ("also in
  countries that have had cases before") Uganda still carries the largest importation probability.
* **Kenya is excluded**: it does not border DRC. The three European importations (Germany ×2,
  France ×1; ECDC, source 1) are isolated imported/medevac cases in non-bordering countries and
  are excluded by the same rule.

### 2.3 Anchors

| country | metric | anchor value | source |
|---|---|---|---|
| DRC | cases  | **8,067** | `DRC_numerical_data_daily.csv`, row 2026-09-26 |
| DRC | deaths | **3,901** | same row |

**Provenance qualification.** The maintained per-indicator GitHub CSVs reach **2026-09-21**
(cases 7,773 / deaths 3,759 / recovered 1,935 / isolation 839). **2026-09-22 … 09-26 come from the
INSP sitrep PDF-grid fallback** (n°130–135, e.g.
https://insp.cd/sitrep-n135-mve-bdbv-26-09-2026/). Those are the national MoH primary source and
the GitHub repo is a mirror that has not caught up, so they are used. The five grid increments are
+47, +70, +56, +43, +78 cases and +20, +20, +34, +19, +49 deaths against a trailing-7 mean of 61.5
and 30.4 — all in range. **No label repair is applied anywhere.** External corroboration: the WHO
DON reports 7,890 / 3,799 as of 23 Sep and ECDC reports 8,067 / 3,901 as of 28 Sep — **both match
the repo series exactly**, so there is no disagreement to reconcile.

Intervals throughout: median plus the central 10%…90% intervals, `loX`/`hiX` = the (50−X/2)th /
(50+X/2)th percentiles, ascending everywhere.

### 2.4 Scoring the 2026-09-22 prior — and the correction it forces

The prior's `+1` horizon was 2026-09-27 over the 9-day block 2026-09-19 … 09-27, from anchor
2026-09-18 (cases 7,614 / deaths 3,676).

* **Eight of those nine days are now directly observed**: 09-19 … 09-26 = 8,067 − 7,614 = **453
  cases** and 3,901 − 3,676 = **225 deaths**.
* Sunday 09-27 is completed from the day-of-week-weighted recent daily mean: cases
  (395/7) × 0.887 = **50.0**; deaths (202/7) × 1.092 = **31.5**.
* **Realised 9-day block ≈ 503 cases / 256.5 deaths.**

| prior `+1` | median | realised | median ÷ realised | 50% interval | inside? |
|---|---|---|---|---|---|
| cases  | 622 | 503.0 | **1.237** | [497, 778] | at the very bottom edge |
| deaths | 305 | 256.5 | **1.189** | [246, 379] | at the very bottom edge |

**The prior over-predicted by 24% on cases and 19% on deaths** — after the round before it
over-predicted by 21%. Three rounds in a row, always in the same direction, always because the
measured decline was hedged back toward flat (the 2026-09-22 round explicitly retained only 62.3%
of ln ĝ and used a long-run drift of 0.972).

**What changed as a result.** Three things:

1. **The hedge is no longer a blanket retention factor.** The first step is now the *composition*
   of two provincial blocs with their own measured rates (§3.4–3.6). The implied national first
   step is **0.859** — a retention of **74%** of ln ĝ (ln 0.8588 / ln 0.8144 = 0.741), against the
   prior's 62.3% — and
   the deceleration that follows is produced by the blocs' own attractors rather than imposed.
2. **The long-run drift is lower.** 0.9215 at +4 against the prior's 0.972.
3. **The +1 band is much tighter and evidence-calibrated.** The prior's +1 90% band was
   [360, 1082] (log-sd ≈ 0.33) for a 9-day block; the backtest (§3.7) says 1-week-ahead log-sd is
   0.20–0.22. This round publishes 0.189 at +1 for an 8-day block.

The prior's other deliverables are also revised: `continued_trend` was 0.30–0.32 at a declining
anchor (i.e. the prior thought a *change* from the decline was twice as likely as its
continuation) — with the decline now eleven days old and corroborated by WHO, that is raised to
0.56–0.77. The prior's `unreported_this_week` of 0.965 (cases) implied that essentially nothing is
confirmed within six days of onset, which is inconsistent with 25 laboratories running up to 2,500
tests a day; §7 rebuilds it from an explicit delay decomposition and gets **0.871**.

---

## 3. Epidemiological read of the data

### 3.1 Data-quality screen

* **Monotonicity: clean.** Zero violations in either cumulative series across all 127/126 reported
  rows (evidence script).
* **One de-spiking candidate: 2026-07-22** (+369 cases and +236 deaths in 24 h against a trailing
  mean near 70/34) — a documented backlog release. It sits 66 days before the anchor and outside
  every estimation window used here (the longest is 21 days), so no repair is applied; it informs
  the `p_report_shock` mixture in §4 instead.
* **Reporting is dense and regular through the anchor**: 09-22 … 09-26 all carry both cases and
  deaths. One gap in the death series (2026-09-16) is bridged by linear interpolation of the
  cumulative series, which is exact for weekly aggregates spanning it.
* **`outdated_INSP_reports.csv` records that sitrep n°131 of 2026-09-22 was superseded on
  2026-09-26.** The retained 09-22 values (7,820 / 3,779) come from the replacement report; the
  increments either side (+47, +70) are unremarkable, so no adjustment is made.

* **A new finding: the suspects-in-isolation series breaks at 2026-09-23 and the break is a
  parser artifact, not an epidemiological signal.** Isolation reads 885 (09-22) → **453, 446,
  474** (09-23/24/25) — an apparent halving. The metadata shows the *same grid rows* returned
  `national_cumulative_recovered_cases` = **70, 56, 43**, and those three numbers are **exactly
  that day's new confirmed cases** (7,890−7,820 = 70; 7,946−7,890 = 56; 7,989−7,946 = 43). The
  sitrep grid's column mapping shifted, the pipeline rejected the recovered values (they are blank
  in the combined CSV) but retained the isolation values from the same shifted rows.
  **Consequence:** the isolation series is treated as ending **2026-09-22**, and the
  confirmation-yield-per-suspect-day diagnostic that the last two rounds leaned on **cannot be
  computed for the most recent week**. That is stated as a signal I could not assess (§6, §7),
  and it removes the prior round's main "the decline might be a lab backlog" counter-argument in
  *both* directions — it neither supports nor refutes it.
  On the four days that are comparable (09-16 … 09-22: 905, 886, 839, 885) isolation is
  essentially flat while confirmations fell ~20%, so confirmation yield per suspect-day did fall.
  Read against source 10 (WHO's own "declining in most provinces") and the parallel fall in
  deaths, the reading adopted is that the fall is mostly real incidence.

### 3.2 De-spiked weekly series (week ending Sunday) — the turn

| w/e | new confirmed cases | ratio | new confirmed deaths | ratio | D/C |
|---|---|---|---|---|---|
| 2026-07-26 | 839 | 1.824 | 470 | 1.895 | 0.560 |
| 2026-08-02 | 540 | 0.644 | 270 | 0.574 | 0.500 |
| 2026-08-09 | 579 | 1.072 | 304 | 1.126 | 0.525 |
| **2026-08-16** | **640** (outbreak peak) | 1.105 | **367** | 1.207 | 0.573 |
| 2026-08-23 | 563 | 0.880 | 302 | 0.823 | 0.536 |
| 2026-08-30 | 516 | 0.917 | 270 | 0.894 | 0.523 |
| 2026-09-06 | 586 | 1.136 | 276 | 1.022 | 0.471 |
| 2026-09-13 | 572 | 0.976 | 284 | 1.029 | 0.497 |
| 2026-09-20 | 475 | 0.830 | 222 | 0.782 | 0.467 |
| *7 d to anchor 09-26* | **395** | 0.837 | **202** | 0.902 | 0.511 |

Non-overlapping 7-day windows back from the anchor: cases **395, 472, 596, 563, 527, 569**;
deaths **202, 224, 300, 264, 269, 317**. The last two windows fall 21% and 16% on cases.

### 3.3 The rolling-7 has fallen on eleven consecutive days

Rolling-7 confirmed cases: 596 (09-12) → 572 → 588 → 561 → 533 → 519 → 501 → 472 → 475 → 428 →
416 → 415 → 405 → 375 → **395** (09-26). The 7-day-on-7-day ratio has been **below 1 on every day
since 09-15** (0.946, 0.888, 0.886, 0.848, 0.792, 0.830, 0.728, 0.742, 0.779, 0.780, 0.749,
0.837). Deaths mirror it: 303 (09-11) → 202 (09-26), every ratio below 1 since 09-15.

### 3.4 Growth is estimated on the rolling-7 total by a four-estimator reactive ensemble

Following the RAPIDD lesson that short, recent, few-parameter reactive models ensembled beat any
single fit, `ĝ` is the equal-weight log-mean of the plain 7d/7d ratio and OLS log-linear fits of
the rolling-7 total over the last 10, 14 and 21 days:

| metric | 7d/7d ratio | 10-day fit | 14-day fit | 21-day fit | **adopted ĝ** | Rt proxy | halving |
|---|---|---|---|---|---|---|---|
| cases  | 0.8369 | 0.7839 | 0.7853 | 0.8537 | **0.8144** | **0.610** | **23.6 d** |
| deaths | 0.9018 | 0.7983 | 0.7820 | 0.8589 | **0.8339** | **0.649** | **26.7 d** |

Rt proxy = Wallinga–Lipsitch on a gamma generation interval with mean 15.4 d and sd 9.3 d
(source 6): shape a = (15.4/9.3)² = 2.7421, rate b = a/15.4 = 0.17806;
Rt = (1 + r/b)^a with r = ln ĝ/7. For cases r = −0.029327/day:
(1 − 0.029327/0.17806)^2.7421 = 0.83530^2.7421 = **0.610**.

### 3.5 The composition read — why a single national rate over-extrapolates

The national −18.6%/week is not one process. Taking WHO's 21-day provincial changes to 23 Sep
(source 8) and the repo's own 21-day totals:

* 21 days to 09-23: national = 7,890 − 6,342 = **1,548**; previous 21 days = 6,342 − 4,665 =
  **1,677**; ratio 0.923.
* Solve 0.74·A₀ + 1.73·B₀ = 1,548 with A₀ + B₀ = 1,677 (A = the −26%/−15% declining bloc, B =
  North Kivu at +73%): **B₀ = 310 → 536** (≈ 179/week at mid-September) and
  **A₀ = 1,367 → 1,012** (≈ 337/week).

So around mid-September the split was roughly Ituri-bloc 337/week and North Kivu 179/week
(NK ≈ 35%). By the anchor the split has moved: Ituri took **123 of the 177** national cases added
between the DON snapshot (6,032 / 7,890 on 09-23) and the ECDC snapshot (6,155 / 8,067 on 09-26) =
**69.5%**; adding Haut-Uélé gives **share_A ≈ 0.73**, i.e. Ituri-bloc ≈ 288/week and
NK+emergent ≈ 107/week. North Kivu has therefore **halved from its mid-September peak in about two
weeks** — exactly the DON's "mid-September highs before recent declines".

**This is the crux.** Decomposing the national rate at the anchor,

    ĝ_nat = s_A·g_A + (1 − s_A)·g_B
    0.8144 = 0.73 × 0.905 + 0.27 × g_B   →   g_B = 0.569

North Kivu is currently falling at ~43%/week. A national extrapolation at 0.8144 assumes that
continues for four more weeks (NK down to 11% of its current level by +4), which is not credible:
a post-peak collapse decelerates. Conversely, the Ituri bloc's −9.5%/week is steady and
well-corroborated across two independent 21-day measurements. Forecasting the blocs separately is
what produces a decline that starts near the measured rate and then flattens toward the Ituri rate.

### 3.6 Adopted bloc dynamics

Each bloc's weekly log-growth mean-reverts to an attractor:
`ln g_{X,k} = ln g_X∞ + ρ_X^k (ln g_{X,0} − ln g_X∞) + η_{X,k} + shock`,
with η an AR(1) (memory ψ = 0.86) and the attractors set from the sub-epidemic literature
(source 5: DRC EVD waves stall rather than decay monotonically).

| | now | attractor g∞ | ρ | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|---|---|
| A (Ituri + Haut-Uélé + minor) | 0.905 | 0.930 | 0.75 | 0.911 | 0.916 | 0.919 | 0.922 |
| B (North Kivu + emergent)     | 0.569 | 0.920 | 0.55 | 0.735 | 0.813 | 0.859 | 0.886 |

Implied **national** weekly factor (ensemble medians): **0.859 / 0.888 / 0.908 / 0.922**.
Weekly-equivalent level path **395 → 323 → 291 → 269 → 253**, cumulative ratio 253/395 = **0.640**
(−36% over four weeks).

For comparison: a naive continuation at 0.8144 gives 395 → 322 → 262 → 213 → 174 (−56%); the prior
round's style of hedge (0.933 then drifting to 0.972) would give 395 → 369 → 351 → 337 → 326
(−17%). The adopted path sits between them and much nearer the data.

### 3.7 Interval width is calibrated by backtest, not asserted

`all_forecast_backtest_2026-09-29.py` runs the same four-estimator reactive extrapolator over every
origin in the mature phase and records the log error `ln(actual/predicted)`:

| origins ≥ 2026-08-05 | +1w | +2w | +3w | +4w |
|---|---|---|---|---|
| cases:  sd (bias)  | **0.219** (−0.024) | **0.363** (−0.046) | **0.348** (+0.009) | **0.436** (+0.046) |
| deaths: sd (bias)  | **0.209** (−0.039) | **0.328** (−0.087) | **0.350** (−0.103) | **0.426** (−0.160) |

Published implied predictive log-sd (90% range ÷ 3.2897):

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases  | 0.189 | 0.264 | 0.362 | 0.487 |
| deaths | 0.192 | 0.264 | 0.358 | 0.480 |

Slightly tighter than the naive backtest at +1/+2 (the published model adds the composition
information the naive extrapolator lacks) and wider at +4 (source 3: calibration degrades sharply
beyond two weeks, so the far tails should be generous). The backtest biases are small and change
sign with the window, which is the evidence that no additional systematic shrinkage of ĝ is
warranted beyond the composition effect.

**Why interval width grows the way it does.** At +1 the spread is dominated by observation noise
(`obs_logsd_cases` 0.115) plus measurement error in the current level (`L0_logsd` 0.060) plus one
step of growth uncertainty — about 0.19 in log. From +2 onward the AR innovations and the
attractor uncertainty compound roughly linearly in the number of weeks, and the regime shocks
(10% reacceleration, 6% control breakthrough) put weight far out on both sides, so the log-sd
grows 0.19 → 0.26 → 0.36 → 0.49. Cumulative intervals widen far less in *relative* terms because
the anchor (8,067 cases / 3,901 deaths) dominates: the +4 cumulative 90% range is
8,891–9,941, i.e. −4.0%/+7.3% around the median.

### 3.8 The reported death–case relationship

Weekly deaths are modelled as `φ × (0.85·cases_t + 0.15·cases_{t−7})`, with a day-of-week
reweighting from the case profile to the death profile. The empirical residual CV of φ is
minimised at `w0 = 1.0` (pure contemporaneity, CV 0.093), but pure contemporaneity is inflated by
*shared reporting-day noise* (a good or bad reporting day moves both series together) and a short
lag is expected on epidemiological grounds (onset-to-death 9.3 days, source 6), so `w0 = 0.85` is
adopted as a documented compromise.

φ calibration: the trailing-7 kernel base is 0.85 × 395 + 0.15 × 472 = **406.55**, so the
anchor-week φ is 202/406.55 = **0.4968**; the recent-8-week mean at w0 = 0.85 is **0.5055**; the
adopted median is the 60/40 blend **0.500** (per-path renormalised 60% of the way toward exact
reproduction of the observed week; posterior quantiles 0.466 / 0.500 / 0.537). φ then follows a
random walk (sd 0.030/week) with zero drift, clipped to [0.30, 0.70].

Resulting median reported D/C by block: **0.528 / 0.508 / 0.506 / 0.505** — slightly above the
current 0.484 cumulative and in line with the observed rolling-7 range 0.46–0.51. The small rise
at +1 is the lag term biting in a declining epidemic, which is the correct sign.

CFR diagnostics at the anchor: cumulative reported CFR **3,901/8,067 = 0.4836**; resolved-outcome
CFR **3,779/(3,779+1,951) = 0.6595** at the last clean recovered date (2026-09-22), with **2,215**
confirmed cases carrying no recorded outcome. BDBV historical CFRs were 30% (2007) and 50% (2012).

---

## 4. Deliverable 3.1 — Numbers

`forecasts/all/numbers/2026-09-29_full.csv` — **16 rows** (2 metrics × 2 types × 4 horizons).

### 4.1 Construction

One 240,000-path Monte Carlo. Per path:

1. `share_A ~ Beta(mean 0.73, sd 0.060)`; `L0 = 395 × LogNormal(0, 0.060)` (the observed
   trailing-7 total is one noisy realisation of the underlying intensity; Poisson CV on 395 is
   0.050).
2. `g_A,0 ~ LogNormal(ln 0.905, 0.070)`; `g_nat,0 ~ LogNormal(ln 0.8144, 0.070)`;
   `g_B,0 = (g_nat,0 − s_A g_A,0)/(1 − s_A)` clipped to [0.25, 1.35].
3. Weekly log-growth per bloc by the AR(1)-to-attractor recursion of §3.6, with
   `g_A∞ ~ N(0.930, 0.065)` truncated [0.80, 1.06] and `g_B∞ ~ N(0.920, 0.100)` truncated
   [0.70, 1.15]; innovations σ_A = 0.090, σ_B = 0.165, memory ψ = 0.86.
4. Regime shocks: 10% of paths get a persistent upward shift of ln g (mean +0.30, sd 0.15) from a
   uniformly chosen week onward (source 4); 6% get a downward one (mean −0.25, sd 0.12).
5. Daily intensity: piecewise-constant daily log-growth `ln g_k / 7`, multiplied by the empirical
   day-of-week profile (cases: Mon 0.940, Tue 1.024, Wed 1.082, Thu 0.949, Fri 1.075, Sat 1.044,
   Sun 0.887; deaths: 1.033, 1.026, 0.948, 0.902, 0.961, 1.039, 1.092 — 56 days to the anchor),
   and rescaled so that the back-cast 7 days to the anchor sum to the path's L0.
6. Deaths: `μ_D(u) = φ(u) × (0.85 μ_C(u) + 0.15 μ_C(u−7)) × dow_D(u)/dow_C(u)` (§3.8).
7. Reporting artifacts: 12% of blocks get a shock — half a backlog release (×1.20–1.60), half a
   reporting gap (×0.62–0.88) — with 45% of the excess borrowed back from the following block.
8. Observation noise: negative binomial on each block total with extra-Poisson CV matching
   log-sd 0.115 (cases) / 0.130 (deaths).
9. `cumulative = anchor + cumulative sum of new` **on every path** — so the joint distribution is
   internally consistent by construction and quantiles are read off the path distribution, not
   added.

### 4.2 Published medians and the arithmetic behind them

| metric | type | +1 (8 d) | +2 | +3 | +4 |
|---|---|---|---|---|---|
| cases  | new        | **369** | **291** | **269** | **253** |
| cases  | cumulative | **8,436** | **8,732** | **9,007** | **9,266** |
| deaths | new        | **195** | **148** | **136** | **128** |
| deaths | cumulative | **4,096** | **4,246** | **4,386** | **4,517** |

Weekly-equivalent new cases 369 × 7/8 = **323**, then 291, 269, 253 → the §3.6 path.
Cumulative check: 8,067 + 369 = 8,436 ✓; 8,436 + 291 = 8,727 ≈ 8,732 (medians of sums exceed sums
of medians slightly, as they must for a right-skewed distribution); 3,901 + 195 = 4,096 ✓.

**Sanity check on the +1 block against a pure naive extrapolation.** With daily intensity
(395/7)·0.8144^((u+3)/7) (the trailing week's midpoint is u = −3) and the day-of-week profile over
09-27 … 10-04, the day factors are 0.789, 0.812, 0.859, 0.881, 0.751, 0.826, 0.779, 0.642,
summing to 6.338; × 56.43 = **358**. The published 369 is 3% higher — the deceleration, nothing
more. A no-decline counterfactual would give 56.43 × 7.888 = **445**.

`+1` cumulative equals anchor + `+1` new **at every quantile** (verified: lo90 8,067+271 = 8,338;
median 8,067+369 = 8,436; hi90 8,067+505 = 8,572). Cumulative quantiles are ≥ anchor and
non-decreasing across horizons at every level. All values are non-negative integers.

### 4.3 Ascertainment assumption

**These are forecasts of *reported confirmed* counts, and ascertainment is assumed stable over
2026-09-27 … 10-25.** No trend in the reporting rate is imposed either way. The justification is
two-sided and the residual risk is priced in the intervals: laboratory capacity (25 labs, up to
2,500 tests/day) and bed capacity (1,400 beds, 49 ETCs) are not the binding constraint, but the
response is shifting from urban centres to remote villages (source 9) and the outbreak has reached
two new far-western/northern provinces, both of which tend to *lower* ascertainment, while a
declining caseload against fixed capacity tends to *raise* it. The 12% reporting-shock mixture and
the wide bands carry the two-sided risk. If ascertainment did improve materially during the window
the reported counts would fall more slowly than the true incidence, which is one of the paths
inside the `plateau` mass of §5.

---

## 5. Deliverable 3.2 — Turning points

`forecasts/all/turning_points/2026-09-29_full.csv` — **40 rows** (2 metrics × 5 events × 4 horizons).

### 5.1 Current dynamics of *new* reported counts (both metrics, from their own series)

* **New confirmed cases.** Clearly declining. Rolling-7 596 (09-12) → 395 (09-26); eleven
  consecutive days with a 7d/7d ratio below 1; weekly Sunday levels 640 (peak, 08-16) → 563 → 516
  → 586 → 572 → 475. Adopted ĝ = **0.8144/week (−18.6%)**, daily r = **−0.02933**, **halving time
  23.6 days**, **Rt proxy 0.610**. Composition: Ituri-bloc ≈ 288/week at −9.5%/week, North Kivu +
  emergent ≈ 107/week at ≈ −43%/week off a mid-September peak.
* **New confirmed deaths.** Declining in parallel. Rolling-7 303 (09-11) → 202 (09-26); weekly
  Sunday levels 367 (peak, 08-16) → 302 → 270 → 276 → 284 → 222. Adopted ĝ = **0.8339/week
  (−16.6%)**, **halving 26.7 days**, **Rt proxy 0.649**. The D/C ratio is flat (0.46–0.51 over
  five weeks), so deaths are moving *with* cases, not lagging a case fall.

Both regimes are therefore "decline". Turning points are assessed against that.

### 5.2 Operationalisation (the exact rule, so every number is readable)

For each path and horizon k, the weekly-equivalent new count at the endpoint is
`W_k = new_k × 7 / block_days_k`, and the net endpoint change is `c_k = ln(W_k / L₀)` with
`L₀` = the observed trailing-7 level (cases 395, deaths 202). `t_k` = elapsed weeks at the
endpoint = `days_from_anchor / 7` (1.143, 2.143, 3.143, 4.143) and `ḡ_k = c_k / t_k`.

| regime | rule | reading |
|---|---|---|
| `reacceleration` | `c_k > ln 1.075` | net **up** more than 7.5% at the endpoint |
| `plateau` | `|c_k| ≤ ln 1.075` | net change within ±7.5% (up-then-down lands here) |
| `peak_decline` | `c_k < −ln 1.075` **and** `ḡ_k ≤ ln ĝ − 0.095` | net down and declining **materially faster** than the present regime |
| `continued_trend` | `c_k < −ln 1.075` **and** `ḡ_k > ln ĝ − 0.095` | still net declining, at about the present rate or a decelerating one |

`steeper_margin_log = 0.095` per week. For cases that puts the `peak_decline` boundary at a
sustained **0.7406/week** (ln 0.8144 − 0.095 = −0.3003); for deaths at **0.7585/week**
(ln 0.8339 − 0.095). Each metric's threshold comes from its own series, as required.

A path whose decline *slows* but stays net-negative is `continued_trend`: the current regime is
"declining", and it persists. That is a deliberate reading and it is why `continued_trend` is
modal — the published median path itself decelerates from −14% to −8% per week and is classified
`continued_trend` at all four horizons (verified in the validator).

### 5.3 Published probabilities and how each follows from the Numbers distribution

Every probability is the **weight of Numbers paths falling in that regime** — no path is
classified by the median alone.

| metric | horizon | continued_trend | any_substantial_change | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|
| cases | +1 | **0.56** | 0.44 | 0.16 | 0.21 | 0.07 |
| cases | +2 | **0.74** | 0.26 | 0.10 | 0.09 | 0.07 |
| cases | +3 | **0.77** | 0.23 | 0.08 | 0.05 | 0.10 |
| cases | +4 | **0.75** | 0.25 | 0.07 | 0.04 | 0.14 |
| deaths | +1 | **0.50** | 0.50 | 0.20 | 0.21 | 0.09 |
| deaths | +2 | **0.70** | 0.30 | 0.10 | 0.13 | 0.07 |
| deaths | +3 | **0.75** | 0.25 | 0.08 | 0.08 | 0.09 |
| deaths | +4 | **0.73** | 0.27 | 0.07 | 0.07 | 0.13 |

**Worked trace for cases at +1**, readable straight off the Numbers CSV:

* `plateau` needs `W₁ ∈ [395×0.9302, 395×1.0750] = [367.4, 424.6]`, i.e.
  `new₁ ∈ [420, 485]`. The CSV has hi50 = 414, hi60 = 426, hi80 = 464, hi90 = 505, so
  P(new₁ ≥ 420) ≈ 0.21 and P(new₁ ≥ 485) ≈ 0.08 → **plateau ≈ 0.16, reacceleration ≈ 0.07**.
* `peak_decline` needs `ḡ₁ ≤ −0.3003`, i.e. `c₁ ≤ −0.3432`, i.e. `W₁ ≤ 280`, i.e.
  `new₁ ≤ 320`. The CSV has lo70 = 307 and lo60 = 319, so P ≈ **0.21**.
* `continued_trend` = 1 − 0.16 − 0.21 − 0.07 = **0.56**.

**Why the shape is what it is.** `plateau` is defined on the *endpoint*, so as the horizon
lengthens the band `|c_k| ≤ 0.0723` corresponds to an ever narrower average growth rate
(±1.8%/week at +4 versus ±6.3%/week at +1); under a persistent decline the probability of landing
inside it therefore falls, 0.16 → 0.07. `peak_decline` falls for the mirror reason: sustaining an
average decline of ≥26%/week for four straight weeks (down to 118 cases/week by +4, the published
lo90) is much harder than doing it for one. `reacceleration` rises, 0.07 → 0.14, because the
spread of `c_k` grows faster than its median falls, and because the regime-shock mass and the
diffuse North-Kivu attractor both act late. Deaths carry slightly more `peak_decline` and
`plateau` at every horizon than cases because their observation noise is larger (log-sd 0.130 vs
0.115) and their own current rate is shallower, so more mass sits on both sides of the boundary.
Probabilities are point-in-time and need not be monotone — `continued_trend` for cases is
0.56 → 0.74 → 0.77 → 0.75.

**Reporting artifacts can change the regime**, and they do here: the 12% reporting-shock mixture
moves roughly 3 points of probability into `plateau`/`reacceleration` at +1 (a backlog release of
×1.2–1.6 on an 8-day block is enough to push a declining path back above the threshold).

---

## 6. Deliverable 3.4 — Underreporting (present-state nowcast, keyed to 2026-09-26)

`forecasts/all/underreporting/2026-09-29_full.csv` — **6 rows** (3 quantities × 2 metrics).

### 6.1 The quantity

The share of **true** cases (by symptom onset) and **true** deaths (by date of death) occurring up
to 2026-09-26 that is **never** reported as confirmed. Reports that are merely pending are *not*
underreporting — they belong to §7. There are no horizons.

### 6.2 Signals triangulated

| signal | reading | direction |
|---|---|---|
| **Transmission outside known chains** | only **15–20%** of new confirmed cases had been previously listed as contacts (source 7) | strongly down — 80–85% of chains are invisible before they produce a case |
| **Contact-listing shortfall** | **10.6 contacts/case vs ≥20 target** (source 7); ~**30,000** contacts identified vs **>400,000** expected (source 8) | strongly down |
| **Community-death share** | **59%** of confirmed deaths outside ETUs (source 7); **~1 in 3** new infections found only after a community death (source 8) | down for cases (found too late or not at all), **up for deaths** (the post-mortem net is actively working) |
| **Observed vs expected CFR** | reported CFR 0.4836 against a BDBV historical band of 0.30–0.50 (2007/2012) | weakly informative: it pins the *ratio* r_C/r_D, not the level |
| **Care-seeking / access barriers** | impassable roads, violence against responders, response 49% funded, shift to remote villages (source 9) | down, and increasingly so as the outbreak reaches Sud Ubangi / Bas-Uélé / Dungu |
| **Detection capacity** | 25 labs, up to 2,500 tests/day; 49 ETCs / 1,400 beds; **88%** follow-up of *listed* contacts (source 8) | up — the constraint is finding people, not confirming them |
| **External calibration** | Dalziel 2018: 0.27–0.68 early, ≥0.83 by month ~10 (source 12) | this outbreak is ~4.5 months from declaration |
| **Confirmation yield per suspect-day** | **could not be assessed** — the isolation series is unusable after 2026-09-22 (§3.1) | — |
| **Suspected cases never tested** | **could not be assessed** — `national_cumulative_suspected_cases` stops in August and `..._under_investigation` after 2026-08-05 | — |
| **Serosurvey / capture–recapture / burial-registry comparison** | **could not be assessed** — none available in-repo or publicly | — |

### 6.3 One distribution, three monotone transforms

The case reporting rate is a logit-normal, `r_C = expit(logit(0.660) + 0.620·z)`, z ~ N(0,1);
the death rate is the **comonotone** transform `r_D = expit(logit(0.660) + 0.620·z + δ)` with
`δ ~ N(0.470, 0.280)` — the same z, so the two are coupled, and δ carries the evidence that deaths
are better ascertained than cases. `underreporting_rate = 1 − r` and
`underreporting_factor = 1/r` are then monotone decreasing transforms of the same draw, so medians
map to medians and the interval bounds swap sides.

| metric | quantity | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| cases | reporting_rate | 0.410 | 0.560 | **0.659** | 0.746 | 0.843 |
| cases | underreporting_rate | 0.157 | 0.254 | **0.341** | 0.440 | 0.590 |
| cases | underreporting_factor | 1.19 | 1.34 | **1.52** | 1.78 | 2.44 |
| deaths | reporting_rate | 0.501 | 0.662 | **0.756** | 0.831 | 0.905 |
| deaths | underreporting_rate | 0.095 | 0.169 | **0.244** | 0.338 | 0.499 |
| deaths | underreporting_factor | 1.10 | 1.20 | **1.32** | 1.51 | 2.00 |

Transform checks: 1 − 0.843 = 0.157 ✓; 1 − 0.410 = 0.590 ✓; 1/0.843 = 1.186 → 1.19 ✓;
1/0.410 = 2.439 → 2.44 ✓; 1/0.659 = 1.517 → 1.52 ✓.

**Internal consistency check on the level.** `r_C/r_D = 0.659/0.756 = 0.872`, so the implied true
CFR is `0.4836 × 0.872 = 0.4215` — comfortably inside the BDBV historical 0.30–0.50 band, and the
ensemble's 5th–95th percentiles for the implied true CFR are **0.353–0.483**, entirely inside it.
That the case/death ascertainment gap independently reproduces a plausible BDBV lethality is the
main reason to trust the *relative* calibration even though the *absolute* level rests on judgment.

**Where the median sits relative to the prior.** Cases 0.674 → **0.659** (the Africa CDC
contact-shortfall figure and the "one in three found post-mortem" statement are new and both
negative); deaths 0.735 → **0.756** (the same post-mortem finding is *positive* for death
ascertainment — a system that detects a third of all infections via community deaths is finding
deaths well). The two moves are in opposite directions for the same underlying reason, which is
the point of triangulating rather than scaling one number.

---

## 7. Deliverable 3.5 — Late reporting (cohort week ending 2026-09-27)

`forecasts/all/future_underreporting/2026-09-29_full.csv` — **18 rows** (9 per metric).

### 7.1 The quantity and the construction

The cohort is cases **by symptom onset** and deaths **by date of death** in 2026-09-21 … 09-27,
restricted to those that **will eventually be reported as confirmed** (so the delay CDF integrates
to 1; never-reported events live in §6). Cohort onset/death days carry ages 6…0 at 09-27 and are
weighted by the current decline (−2.9%/day, from ĝ), giving a mean cohort age of 3.0 days.

Delay distributions are built from the evidence rather than tuned, as 3-component gamma mixtures:

**Cases (onset → confirmed report), mean 10.65 days:**

| weight | mean | sd | what it is |
|---|---|---|---|
| 0.62 | 7.0 d | 4.0 | live case-finding: onset → alert → sample → sitrep |
| 0.33 | 12.3 d | 5.5 | post-mortem detection: onset → death (**9.3 d**, source 6) + ~3 d to confirm and publish — weight from WHO's "**about one in three** new infections identified only after a community death" (source 8) |
| 0.05 | 45 d | 30 | retrospective case-finding / data reconciliation |

**Deaths (date of death → confirmed-death report), mean 4.95 days:**

| weight | mean | sd | what it is |
|---|---|---|---|
| 0.41 | 2.0 d | 1.3 | death in an ETU of an already-confirmed case (**41%** of confirmed deaths, source 7) |
| 0.56 | 5.5 d | 3.4 | community death requiring post-mortem confirmation (**59%**, source 7) |
| 0.03 | 35 d | 25 | retrospective reconciliation |

Cross-check against the benchmark (source 11: 50% recorded by ~6 days, 90% by ~13): the case
mixture reaches 50% at about day 8 and 90% at about day 20 — slower than the European reference
system, which is the expected direction for a rural, access-constrained, partly post-mortem
detection system.

Uncertainty: a shared lognormal scale factor on all component means (log-sd 0.22), a
per-component factor (log-sd 0.12), and a Dirichlet (concentration 55) on the mixture weights.
120,000 scenarios. On **every scenario** the identities hold exactly by construction:
`unreported_this_week = Σ_k late_report_+k + still_unreported_+4` and
`still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j`, because all three are
computed from the same F: `still_+k = Σ_j w_j (1 − F(age_j + 7k))`. Quantiles are then taken
across scenarios, so the identities hold only approximately for the medians — while at every
quantile level `still_unreported` is non-increasing in k and ≤ `unreported_this_week` (verified).

### 7.2 Published medians

| metric | unreported_this_week | late +1 | late +2 | late +3 | late +4 | still +1 | still +2 | still +3 | still +4 |
|---|---|---|---|---|---|---|---|---|---|
| cases  | **0.871** | 0.487 | 0.254 | 0.072 | 0.019 | 0.382 | 0.125 | 0.053 | **0.032** |
| deaths | **0.564** | 0.463 | 0.066 | 0.010 | 0.004 | 0.094 | 0.027 | 0.015 | **0.011** |

Median identity check: cases 0.487 + 0.254 + 0.072 + 0.019 + 0.032 = **0.864** against 0.871
(0.7 pp apart — the expected small gap between medians of sums and sums of medians); deaths
0.463 + 0.066 + 0.010 + 0.004 + 0.011 = **0.554** against 0.564.

### 7.3 Reading, and the signals that could not be assessed

* **Right-truncation magnitude is large for cases and modest for deaths.** 87% of the cases in the
  week just ended have not yet been confirmed; only 56% of its deaths. The difference is
  structural, not a modelling choice: the case cohort's clock starts at *symptom onset* and has to
  run through care-seeking, alerting and confirmation, whereas the death cohort's clock starts at
  *death*, by which point 41% of the events belong to already-confirmed cases and need only to be
  recorded.
* **Delay shape: fast lab catch-up, not a dragged backlog.** Half of the case cohort's eventual
  reports arrive in the first following week and a further quarter in the second; only **3.2%**
  arrives after four weeks. That is a laboratory-and-field system that is not queue-limited —
  consistent with 25 labs against ~60 confirmations a day — with a thin retrospective tail for
  case-finding in newly affected zones.
* **Metric difference, stated explicitly:** deaths backfill roughly twice as fast as cases at
  every quantile (still_+1 0.094 vs 0.382).
* **Could not be assessed:** (i) the *trend* in the delay distribution — the natural diagnostic
  (confirmations per suspect-day) is unavailable after 2026-09-22 because of the grid column shift
  (§3.1), and no line-list with onset dates is in the repo; (ii) any direct onset-to-report
  distribution for this outbreak — the delay components are assembled from the published
  onset-to-death parameter, the ETU/community death split and a generic surveillance benchmark;
  (iii) whether the 09-22 sitrep supersession introduced any backfill into 09-23 … 09-26.

---

## 8. Deliverable 3.3 — Spillover

`forecasts/all/spread/2026-09-29_full.csv` — **80 rows** (9 neighbours + ANY_NEIGHBOUR, × 2 events
× 4 horizons).

### 8.1 Hazard model

Importations into neighbour *i* follow an inhomogeneous Poisson process whose daily intensity is
**the same DRC daily reported-incidence path used in Numbers**:

    h_i(d) = λ_U · ξ · w_i · μ_C(d)

* `λ_U` = confirmed-importation hazard **per reported DRC case** for Uganda, the reference
  corridor. Calibrated from the repo: Uganda recorded importations on **9 distinct report days**
  over the first **1,040** DRC confirmed cases (to 2026-06-21) and **zero** over the following
  **7,019** (to the anchor). The early regime — no border screening, outbreak not yet
  characterised — is down-weighted rather than discarded:
  `λ_U ~ Gamma(a, b)` with `a = 0.5 + 0.03×9 = 0.77` and `b = 7,019 + 0.03×1,040 = 7,050.2`,
  giving mean **1.093 × 10⁻⁴ per reported DRC case** (5th/50th/95th: 2.6e-6 / 6.7e-5 / 3.6e-4).
  `early_period_downweight = 0.03` is a named judgment call; at 0 it would give the pure Jeffreys
  0.5/7,019 = 7.1e-5, at 1.0 it would give 1.2e-3.
* `ξ ~ LogNormal(0, 0.35)`, mean-preserving — a **shared** export-intensity factor.
* `w_i` = corridor weight relative to Uganda = 1.0.

**Dependence assumption for ANY_NEIGHBOUR, stated and justified:** neighbours are *conditionally
independent given* (a) the shared DRC daily incidence path drawn from the Numbers ensemble and
(b) the shared export-intensity factor ξ. Both are genuine common drivers — one national epidemic
and one national export environment (border-crossing volume, screening posture, regional alert
level) — so the marginals are positively dependent and ANY is computed directly from the joint
simulation rather than from a product formula. After rounding to 3 dp the published ANY is clamped
into `[max_i p_i, min(1, Σ_i p_i)]` of the published per-neighbour values so the stated bound holds
on the file as written.

### 8.2 Corridor weights, and how the DRC trajectory near each border enters

Each `w_i` combines (1) the share of **currently active** DRC transmission in provinces adjacent
to *i*, (2) movement-corridor intensity, (3) the neighbour's ability to detect and officially
confirm a case. `q_i` is the probability that an importation seeds at least one **detected**
locally-acquired case.

| neighbour | adjacent DRC provinces (share of current incidence) | corridor | detection | `w_i` | `q_i` | imported by +4 |
|---|---|---|---|---|---|---|
| **Uganda** | Ituri (~70%) **and** North Kivu (~25%) — i.e. essentially the whole active epidemic | 7 PoEs, **4,357 mean daily passengers** (repo mobility README); Kamango/Busunga 1,308/d and Mutwanga/Mpondwe 1,047/d sit on the Beni–Butembo axis | strong: 5,465 travellers screened, 3,525 tested, a completed outbreak's apparatus | **1.000** | 0.30 | **0.117** |
| **South Sudan** | Ituri's Aru/Aba northern tip; Haut-Uélé — and the DON's newest zone, **Dungu, "bordering South Sudan"** | substantial informal and displacement movement; no volume data in repo | weak | **0.220** | 0.50 | 0.028 |
| **Rwanda** | North Kivu (Goma–Rubavu, very high volume) and South Kivu | very high volume, but the NK caseload is Beni/Butembo/Katwa, ~250–350 km north of Goma | strong | **0.160** | 0.22 | 0.021 |
| **Central African Republic** | Bas-Uélé (10 cases) and Sud Ubangi (2, incl. the new Bulu zone) | Zongo–Bangui is a major crossing | weak | **0.100** | 0.48 | 0.013 |
| **Burundi** | South Kivu (3 cases) — Uvira–Gatumba | busy crossing, negligible adjacent incidence | moderate | **0.070** | 0.38 | 0.009 |
| **Republic of the Congo** | Sud Ubangi / Équateur river borders | river crossings; Kinshasa–Brazzaville via internal travel | moderate | **0.060** | 0.40 | 0.008 |
| **Tanzania** | Lake Tanganyika ferries from South Kivu / Tanganyika | low, far from active zones | moderate | **0.040** | 0.28 | 0.006 |
| **Zambia** | Haut-Katanga (Kasumbalesa) — no cases | very high trade volume but ~1,500 km from the epidemic | moderate | **0.030** | 0.30 | 0.004 |
| **Angola** | Kongo Central / Kwango / Lualaba — no cases | far | moderate | **0.025** | 0.32 | 0.004 |

Each weight includes a floor of ~0.02 for long-range internal mobility (a case travelling within
DRC before crossing) — the Flowminder April 2026 national relocation matrix in the repo mirror
documents that such flows exist, though it was not used quantitatively here.

**How §4/§5 enter each neighbour's number.** The hazard is proportional to `μ_C(d)`, the *same*
daily reported-incidence path, so the −36% decline in §4 mechanically pulls every neighbour's
probability down relative to a flat-incidence assumption, and the `reacceleration` mass in §5
appears as the upper tail of the spillover probabilities. Concretely, the median cumulative DRC
reported cases over the four blocks are **370 / 667 / 941 / 1,200**, and Uganda's +4 probability is
`E[1 − exp(−λ_U ξ × 1,200)] = 0.117`. The composition matters too: the declining bloc is Ituri,
which is the bloc adjacent to Uganda and South Sudan, while North Kivu — also on the Uganda border
— fell hardest of all. Both of the two highest-weighted corridors are therefore fed by *falling*
local incidence, which is why Uganda's +4 probability (0.117) is lower than the raw
4,357-passengers-a-day corridor would suggest. The one countervailing signal is geographic
*expansion*: Dungu (Haut-Uélé, on the South Sudan border) and Bulu (Sud Ubangi) are new, and this
is why South Sudan and CAR are the only neighbours whose weights were raised this round.

### 8.3 Local transmission

Local transmission requires an importation, then `Bernoulli(q_i)`, then a full generation:
the secondary case is confirmed at `t_import + Gamma(mean 15.4 d, sd 9.3 d) + Gamma(mean 5 d,
sd 3 d)`. This makes `local_transmission ≤ imported_case` by construction and puts essentially
zero probability inside the 8-day +1 block (every neighbour is 0.000 at +1, ANY 0.000), rising to
ANY 0.025 by +4. `q_i` is highest for South Sudan (0.50) and CAR (0.48), where response speed is
weakest, and lowest for Rwanda (0.22); Uganda's 0.30 reflects both a strong response and the
in-repo precedent that its 15 importations did generate 5 locally-acquired cases.

### 8.4 Published ANY_NEIGHBOUR and the bounds

| event | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| imported_case | **0.064** | **0.108** | **0.146** | **0.179** |
| local_transmission | **0.000** | **0.003** | **0.012** | **0.025** |

Bound check at +4 for `imported_case`: `max_i p_i = 0.117` (Uganda) ≤ **0.179** ≤
`Σ_i p_i = 0.117 + 0.028 + 0.021 + 0.013 + 0.009 + 0.008 + 0.006 + 0.004 + 0.004 = 0.210` ✓.
All series are non-decreasing across +1 … +4 and `local ≤ imported` everywhere (validated).

### 8.5 Comparison with the prior, and drivers not assessed

The prior round's ANY imported at +4 was 0.130 over a **different neighbour set** (Uganda was in
the affected set, Kenya was a neighbour). Restricting this round's set to the same non-Uganda
countries gives Σw = 0.705 and ANY ≈ 0.09 — i.e. **lower** than the prior for like-for-like
neighbours, consistent with the falling DRC incidence. The rise to 0.179 is entirely attributable
to Uganda's move into the neighbour set.

**Drivers I could not assess:** (i) crossing volumes for any border other than Uganda's — the repo
carries PoE data only for the 7 DRC→Uganda points, and nothing for South Sudan, CAR, Rwanda or the
rest, so those corridors are weighted on geography and qualitative reporting alone; (ii) current
screening coverage or alert-system performance in any neighbour (no in-repo indicator, and the
Uganda dashboard has been static since 2026-07-28); (iii) the 2026 displacement picture — the
repo's IDP matrices end 2025-12-22, before this outbreak; (iv) whether refugee movements out of
Haut-Uélé/Ituri toward South Sudan have changed since Dungu was affected.

---

## 9. Cross-deliverable coherence

### 9.1 Numbers ↔ turning points

The regime probabilities are computed **from the Numbers ensemble itself** — the same 240,000
paths, classified one by one and the path weights summed per regime (§5.2). Nothing is classified
from the median. The consistency test in the validator confirms the published median path lands in
the published modal regime at all eight metric × horizon cells:

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases: weekly-equiv median vs L₀ = 395 | 323 → continued_trend (modal 0.56) | 291 → continued_trend (0.74) | 269 → continued_trend (0.77) | 253 → continued_trend (0.75) |
| deaths: weekly-equiv median vs L₀ = 202 | 171 → continued_trend (0.50) | 148 → continued_trend (0.70) | 136 → continued_trend (0.75) | 128 → continued_trend (0.73) |

Every §5 number can be re-derived from the §4 quantiles: the worked trace in §5.3 recovers
0.16 / 0.21 / 0.07 / 0.56 for cases at +1 from the published CSV columns alone.

### 9.2 Numbers ↔ underreporting

Numbers forecasts **reported** counts; §6 estimates what fraction of truth those counts represent.
The two connect only through *changes* in ascertainment within the window, and **§4 assumes
ascertainment is stable** (§4.3) — so §6's level does not shift the §4 medians. It does set their
interpretation: at the anchor, dividing by the case reporting rate implies roughly
8,067/0.659 ≈ **12,240** true cases to date (90% range 9,570–19,680), and 3,901/0.756 ≈ **5,160**
true deaths (90% range 4,310–7,790).

The death-to-case relationship is kept coherent with the *different* ascertainment of the two
metrics. §6 says deaths are better ascertained (r_D 0.756 > r_C 0.659), so the **reported** CFR
must exceed the **true** CFR by the factor r_D/r_C = 1.147: reported 0.4836 → true **0.4215**,
inside the BDBV historical 0.30–0.50 band, with the ensemble's 5th–95th at 0.353–0.483. §4's
forecast reported D/C ratios (0.528 / 0.508 / 0.506 / 0.505) hold that same relationship over the
window — they neither drift toward the true CFR (which would require case ascertainment to
improve) nor away from it.

### 9.3 Late reporting ↔ underreporting

The two **partition** the missing reports: §6 covers reports that never arrive, §7 the delay among
those that do. Combining them, the share of the 2026-09-21 … 09-27 cohort's **true** events
reported as confirmed by `+k` is `reporting_rate × (1 − still_unreported_+k)`:

| metric | reporting_rate | by +1 | by +2 | by +3 | by +4 | eventual |
|---|---|---|---|---|---|---|
| cases  | 0.659 | 0.407 | 0.577 | 0.624 | **0.638** | 0.659 |
| deaths | 0.756 | 0.685 | 0.736 | 0.745 | **0.748** | 0.756 |

Both are non-decreasing in k and converge from below to the eventual reporting rate, as they must.
The readings are plausible: four weeks after the cohort week, about **64%** of that week's true
cases and **75%** of its true deaths will have been reported as confirmed, with the residual
1.1–2.1 pp still in transit and the remaining 34%/24% never arriving. (This assumes the cohort's
ascertainment matches §6's all-time figure. If anything the most recent cohort is *better*
ascertained than the outbreak average — response capacity has grown — so these are mild
under-estimates.)

### 9.4 Late reporting ↔ numbers

The DRC series is a **report-date** series: each sitrep is complete as published, so the reported
counts in §4 already contain whatever backfill arrived during the block. §4 is fitted directly to
that series and therefore embeds the steady-state delay. **The assumed backlog arrival is
identical in both deliverables: a stable delay distribution, no lengthening and no clearing.**

This is also how the recent dip must be read. A right-truncation artifact cannot produce it,
because nothing in a report-date series is truncated — the eleven-day fall would require the delay
distribution to have *lengthened* by several days within two weeks. Three things argue it has not:
(i) reporting has been dense and daily through the anchor with no missing sitreps; (ii) deaths fell
in step with cases at a flat D/C ratio, and the death-report delay (mean 4.95 d) is half the case
delay, so a common lengthening would have hit cases much harder than deaths; (iii) WHO
independently describes transmission as declining in most provinces (source 10). The residual risk
— that some of the dip is a delay artifact that will backfill into the +1/+2 blocks — is carried
by the 12% reporting-shock mixture, whose backlog branch (×1.20–1.60) is exactly that event, and
it is a substantial part of why `plateau` holds 0.16 at +1 in §5. What I **could not** assess is
the delay *trend* itself, because the confirmation-yield-per-suspect-day diagnostic died with the
isolation series on 2026-09-22 (§3.1, §7.3).

### 9.5 Spillover ↔ the rest

Same anchor (2026-09-26), same horizons, same hotspot read, and literally the same simulated
incidence paths: `h_i(d) ∝ μ_C(d)` draws `μ_C` from the §4 ensemble, so a path in which DRC
reacceleration occurs (§5) is also a path with elevated export hazard, and the §8 upper tails are
the §5 `reacceleration` mass seen from the border. The §3.5 composition read drives the ranking:
Uganda dominates because Ituri (≈70% of current incidence) and North Kivu (≈25%) both sit on its
border, yet its absolute probability is held down (0.117 by +4) precisely because those two blocs
are the ones §4 has declining. South Sudan and CAR are the only weights raised, because the
outbreak's *geographic* expansion — Dungu on the South Sudan border, Bulu in Sud Ubangi — runs
opposite to its *numerical* decline. Ascertainment is treated consistently too: `λ_U` was
calibrated per **reported** DRC case, so it absorbs the §6 ascertainment level and carries over
unchanged under §4's stable-ascertainment assumption.

---

## 10. Self-check summary

`reasoning/code/all_forecast_validate_2026-09-29.py` — **1,443 assertions, 1,443 passed,
0 failures.**

| deliverable | rows | checks that passed |
|---|---|---|
| Numbers | **16** | header exact; ascending across all 19 quantile columns in every row; non-negative integers; cumulative ≥ anchor and non-decreasing at every quantile; **`+1` cumulative = anchor + `+1` new at all 19 quantiles, both metrics** |
| Turning points | **40** | header exact; `continued_trend + any_substantial_change = 1` and `any_substantial_change = plateau + peak_decline + reacceleration` exactly at 2 dp, all 8 cells; probabilities in [0,1]; regimes of *new* cases and *new* deaths from each metric's own series; derived from the Numbers paths; median path in the modal regime everywhere |
| Spillover | **80** | header exact; 9 neighbours + ANY_NEIGHBOUR; non-decreasing in k; `local ≤ imported` in all 40 pairs; `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` at all 8 event × horizon cells |
| Underreporting | **6** | header exact; no horizon columns; `reporting_rate ∈ (0,1]`; `underreporting_rate` and `underreporting_factor` reproduce `1 − r` and `1/r` with the bounds swapped, to the published precision, at all 19 levels × 2 metrics; implied true CFR in a plausible BDBV band |
| Late reporting | **18** | header exact; 9 rows per metric; identities exact on every scenario and within 0.01 on the medians; `still_unreported` non-increasing in k and ≤ `unreported_this_week` at every quantile level; fractions in [0,1] |
| shared frame | — | `forecast_date`, `anchor_date`, `horizon`/`horizon_date` and `days_from_anchor` identical across every CSV that carries them; `horizon_week_ending` = `horizon_date` at each `+k`; `current_week_ending` = 2026-09-27 on all 18 late-reporting rows |

**Traceability.** Every current-outbreak count traces to `data/processed/DRC_numerical_data_daily.csv`
or `data/processed/uganda/*` via `reasoning/code/_evidence_2026-09-29.json`. Every forecast value
is produced by `reasoning/code/all_forecast_2026-09-29.py` from the named parameters in its PARAMS
block (dumped to `reasoning/code/_params_2026-09-29.json`); no forecast number was typed into a
script. Every web input is cited with URL and access date in §1.2.
