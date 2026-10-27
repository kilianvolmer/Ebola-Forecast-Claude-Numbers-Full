# Reporting-delay / backfill nowcast — 2026 Bundibugyo EVD outbreak (DRC)

**forecast_date:** 2026-10-27
**information cutoff:** 2026-10-27T00:00Z
**current_week_ending:** 2026-10-25 (the latest Sunday on or before forecast_date; cohort week Mon 2026-10-19 → Sun 2026-10-25)
**anchor_date:** 2026-10-24 — cumulative confirmed **9964 cases / 4841 deaths** (INSP sitrep N°163)
**Output CSV:** `forecasts/future_underreporting/2026-10-27_full.csv` — **18 rows, DRC only**
**Prior run:** `forecasts/future_underreporting/2026-10-20_full.csv` / `reasoning/2026-10-20_future-underreporting-full.md` — scored in §9, used as a prior, not copied. No `prior_forecasts/` mount was provided.

> **What this is.** A nowcast of *recoverable* reporting delay for the **most recent reporting
> week's occurrence cohort**: of the cases (by symptom-onset date) and deaths (by date of death)
> occurring in **2026-10-19 → 2026-10-25** *that will eventually be reported as confirmed*, what
> fraction was **not** reported by the end of that week, and how that missing mass arrives as
> **late reports** over the four following weeks. It is **not** a four-week count forecast, and it
> **excludes** never-reported cases and deaths — those are the separate underreporting task, whose
> output is imported here as a single parameter and bridged in §8.

**Headline — the death channel moved, and it moved a long way.** Three of the four signals that
drove last week's *cut* to the death parameters have reversed inside the cohort week, and a fourth
has gone outside the band it had held all series:

* the report-date **death:case ratio jumped to 239 / 412 = 0.580** over the six observed days,
  against **0.455** last week and a six-week range of 0.455–0.503 — and this is not an artefact of
  the one externally disputed day: dropping 2026-10-24 entirely leaves **201 / 324 = 0.620**;
* the **cumulative apparent CFR drifted +0.000678/day** (0.4818 → 0.4858) — the **first reading in
  this series outside the ±0.0006/day band**, and positive, which is the signature of deaths being
  attributed back onto *older* case cohorts;
* the **resolved-outcome CFR reversed**, 0.6435 → 0.6445, after −0.0037 last week;
* and the elevation is **smooth, not lumpy** (Mon–Sat death CV **0.141**, below the 8-week median of
  0.161; detector flags **0.0%**), which is what a diffuse retrospective-attribution pathway looks
  like and what a single backlog dump does not.

Meanwhile the **congestion gauge turned back up** on a like-for-like basis that uses no imputed day
(Mon–Sat stock ÷ confirmations **2.349 → 2.555**, pool **+15.2%** while confirmations **+5.9%**),
and the **isolation stock set a series maximum inside the cohort week** (1130 on 2026-10-22; the
previous high was 1066). Against that, the observation position got *worse*, not better: last run
had `anchor_date` = `current_week_ending` and a fully observed closing report; this run the cohort
week is **6/7** and the closing report is **not** in the repository, so the horizon-0 cut returns as
a mixture (§4.1). Net: **cases 0.952 → 0.956**, **deaths 0.917 → 0.928**.

---

## 1. Sources

### 1.1 Current-outbreak data — repository only

Every current-outbreak figure in this file traces to a file under `data/processed/` or
`forecasts/`. No current-outbreak count was taken from the web; the ECDC cross-checks in §1.3 are
corroborations of (and, on one value, a recorded disagreement with) the in-repo series, never
inputs.

| File | What is used |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC daily cumulative confirmed cases / deaths / recovered / suspected-in-isolation, **2026-05-14 → 2026-10-24 (156 rows**, 6 more than the 2026-10-20 run). The cohort week is bounded on the left (2026-10-18: cases **9552**, deaths **4602**) and runs to **2026-10-24 = 9964 / 4841**, i.e. **6 of 7 days of flow**, all six resolvable into genuine single-day increments. **2026-10-25 carries no row at all.** 2026-10-07 / 10-08 still carry `recovered` and `isolation` but **no** confirmed value |
| `data/processed/DRC_numerical_data_daily_metadata.json` | `github` block: the mirror now reaches **2026-10-21** on the four live columns — **3 days** behind the anchor. **This retires the 2026-10-20 run's uncertainty #7: 2026-10-17 and 2026-10-18, which rested on the direct parser alone at that run, are now mirror-sourced.** `insp_fallback`: the direct scrape of **N°163 = 2026-10-24**, `https://insp.cd/sitrep-n163-mve-bdbv-24-10-2026/`, returning cases **9964**, deaths **4841**, recovered **2670**, isolation **1008**. `insp_gap_fallbacks`: N°154 (10-15), **N°159 (10-20), N°161 (10-22), N°162 (10-23), N°163 (10-24)** likewise usable, so **4 of the 6 cohort-week days are parser-sourced**. `github_parser_conflicts`: **still 5 since 2026-09-20 — no new conflict**. `national_cumulative_suspected_cases` / `…_under_investigation` still stop at **2026-08-04**, `…_suspected_deaths` at **2026-07-11** |
| `data/processed/outdated_INSP_reports.csv` | Log of superseded INSP sitreps. **Still 5 entries — no new one, for a third consecutive week.** The most recent remains report_date 2026-10-01, N°140, `moved_at 2026-10-05`, i.e. **22 days** ago |
| `forecasts/underreporting/2026-10-27_full.csv` | The dedicated **permanent-undercount** estimator's own 2026-10-27 output, imported verbatim as `w_never` (§4.2). It is **same-date and same-anchor (2026-10-24)** as this forecast, so **no staleness widening applies**. DRC `underreporting_rate` medians **0.457** (cases) and **0.282** (deaths). It appeared in the tree *while this run was in progress* (five other forecasting agents run concurrently here); the version used has md5 `f2784286392f1a9bbb8fc6f8b3eb6d6c` |
| `forecasts/future_underreporting/2026-10-20_full.csv` and `reasoning/2026-10-20_future-underreporting-full.md` | The prior run — its documented cells and aggregates are the earlier **vintage** for the revision check (§3.8), and its gauge call, death-`w_slow` cut, implied report-date step and standing uncertainties are scored in §9 |

Uganda is out of scope: the deliverable is **DRC only** (§6).

**Data quality.** Across all 156 rows: **0 monotonicity violations** on cumulative cases, deaths and
recoveries; **0 ordering violations** (no date has deaths > cases). Publication coverage over
2026-09-27 → 2026-10-24 is **26 of 28** calendar days — the two gaps are still 2026-10-07 / 10-08.
Feed staleness at forecast_date is **3 days** (it was 2 last run).

**Weekly totals are taken as differences of cumulative values at the week boundaries**, never as
sums of daily increments, so interior gaps never cost mass — only resolution.

### 1.2 Method and delay-shape literature (web, public, non-actionable)

Nowcasting / right-truncation method (carried from earlier runs in this series; a fresh search at
this cutoff surfaced nothing newer that bears on the parameters):

* **Tariq A, Yan P, Bleichrodt A, Chowell G (2025).** *Nowcast-It: A Practical Toolbox for Real-Time
  Adjustment of Reporting Delays in Epidemic Surveillance.* **Viruses** 17(12):1598,
  doi:10.3390/v17121598 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/>. "real-time reports
  of current disease burden often substantially underestimate the number of cases"; on **weekly
  Ebola data from the DRC** they tested delay windows *m* = 3, 6, 7, 8, 9, 11 and selected
  **m = 7 weeks**. This is the published warrant for letting the delay parameters move each run **in
  either direction** rather than holding a fixed PMF — which is what the death channel does here.
* **McGough SF, Johansson MA, Lipsitch M, Menzies NA (2020).** *Nowcasting by Bayesian Smoothing.*
  **PLoS Comput Biol** 16(4):e1007735 — the delay-probability vector β_d over a reporting triangle,
  with occurred-but-not-yet-reported estimated as N_t = Σ_d n_{t,d}. **This is the structure adopted
  in §4**, with β_d supplied from literature + in-repo calibration rather than learned from a
  reference-time triangle (§10.1).
* **Johnson KE, Tang ML, Tyszka E, et al.** *Baseline nowcasting methods for handling delays in
  epidemiological data.* **Wellcome Open Res** 10:614, doi:10.12688/wellcomeopenres.25027.2 —
  <https://pmc.ncbi.nlm.nih.gov/articles/PMC13005074/>. "Reporting delays can create downward bias
  in the latest data." Its chain-ladder machinery is what §3.8 applies to the only triangle this
  repository contains.
* **Charniga K, Park SW, Akhmetzhanov AR, et al. (2024).** *Best practices for estimating and
  reporting epidemiological delay distributions.* arXiv:2405.08841 — "delays are often right
  truncated when being estimated in real time"; and, the reason the within-week growth `r` is
  carried explicitly, "during a rapidly growing or declining outbreak, overrepresentation or
  underrepresentation, respectively, of recently infected cases in the data can lead to bias".
* **Beesley LJ, Osthus D, Del Valle SY (2022).** *Addressing delayed case reporting in infectious
  disease forecast modeling.* **PLoS Comput Biol** 18:e1010115 — "forecasting models may often
  underestimate the current and future disease burden". Its counsel against chasing short runs of
  movement in an indirectly identified parameter is why the case μ₁ moves **+0.2 d and not +0.4 d**
  this week (§4), the same brake that cut against last week's move in the other direction.

**Magnitude benchmarks for a mature DRC EVD response** (carried; re-checked at this cutoff and
unchanged):

| Source | Verbatim estimate |
|---|---|
| Akhmetzhanov AR, Lee H, Jung SM, Kayano T, Yuan B, Nishiura H (2019), *Analyzing and forecasting the Ebola incidence in North Kivu, DRC, from 2018-19 in real time*, **Epidemics** 27:123–131, doi:10.1016/j.epidem.2019.05.002 | "The mean reporting delay was estimated at **11.6 days (95% CI: 11.3, 11.9)**." Also: "**It should be remembered that the latest count of cases is likely underestimated in real time**" |
| Tariq A, Roosa K, Mizumoto K, Chowell G (2019), *Assessing reporting delays and the effective reproduction number: The Ebola epidemic in DRC, May 2018-January 2019*, **Epidemics** 26:128–133, doi:10.1016/j.epidem.2019.01.003 | "The average reporting delay exhibited **81.1% decline** from a mean of 17.4 weeks … to **3.3 weeks (95% CI 2.7-4.2) in September, 2018**." And "**deliberate attacks on the health care workers has hindered epidemiological surveillance activities, leading to substantial reporting delays**" |
| Mizumoto K, Tariq A, Roosa K, Kong J, Yan P, Chowell G (2019), **Euro Surveill** 24(42):1900588, doi:10.2807/1560-7917.ES.2019.24.42.1900588 | **11.02 d (CI 10.28–11.8), September 2019** — carried as a corroborating magnitude only |

**The three mature-response DRC EVD benchmarks agree at 11.0 / 11.6 / 11.9 d.** All derive from
**weekly** WHO sitreps and so carry up to a week of aggregation lag that does not apply to INSP's
**daily** publication, which is why this file's case mean sits a little beneath the band. This run:
**10.68 d (cases) / 12.08 d (deaths)** at central parameters (Monte-Carlo medians 10.66 / 12.06),
against 10.42 / 11.32 last run. The case mean is now **0.3 d below** the bottom of the band (it was
0.6 d below); the death mean is **0.2 d above** the top of it — the first time in this series the
death channel has gone above the benchmark band, which is the direct numerical expression of §3.6.

### 1.3 Public qualitative context on this outbreak (web) — no figures taken as inputs

* **ECDC, *Ebola disease outbreak in the Democratic Republic of the Congo and Uganda*,
  epidemiological update page, last updated 26 October 2026 16:30** —
  <https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda> (retrieved
  2026-10-27; last updated before this run's 2026-10-27T00:00Z cutoff). As of 25 October 2026, DRC
  has reported "a total of **9 964 confirmed cases, including 4 851 related deaths**", from data
  **up until 24 October**; **eight provinces** affected (Ituri, Nord-Kivu, Sud-Kivu, Tshopo,
  Haut-Uélé, Bas-Uélé, Sud Ubangi, Nord Ubangi).

  Three uses, one of them a **recorded disagreement**.
  1. **Exact corroboration on cases.** ECDC's 9 964 at "data up until 24 October" is **identical** to
     the in-repo series at 2026-10-24.
  2. **A 10-death disagreement.** ECDC gives **4 851** confirmed deaths at the same date; the
     in-repo series gives **4 841**. The gap is **+0.21%** of the cumulative, i.e. **10 deaths**, and
     it is confined to the leading edge: ECDC's own earlier snapshots match the repository exactly
     at 2026-10-19 (**9 637 / 4 646**) and 2026-10-20 (**9 704 / 4 687**) — see the second bullet.
     The in-repo 2026-10-24 row is **parser-sourced and not mirror-corroborated** (the GitHub mirror
     stops at 2026-10-21), so either side could carry a single-digit error. **Per the data-discipline
     rule the repository value 4841 is used throughout**, and the disagreement is recorded, not
     reconciled. Its only material consequence is tested explicitly in §3.6: dropping 2026-10-24
     entirely *strengthens* rather than weakens the death signal (d:c 0.580 → 0.620), so no
     parameter here depends on which value is right.
  3. **The "continuous review and harmonisation" sentence that the 2026-10-20 run quoted verbatim
     from this page was not reproduced at this retrieval.** I record that as an absence at one fetch,
     not as a removal — a page summary failing to surface a sentence is weak evidence — and I have
     **not** weakened the `w_slow` floor on the strength of it.

* **ECDC, same epidemiological-update page, snapshots dated 20–21 October 2026** (same URL,
  retrieved 2026-10-27 via search index). "As of 21 October 2026, the DRC has reported a total of
  **9 704 confirmed cases, including 4 687 related deaths** (from data up until 20 October)"; an
  earlier update gives "**9 637 confirmed cases, including 4 646 related deaths**" (data up until
  19 October). Both are **exact matches** to the in-repo series at 2026-10-20 and 2026-10-19 — two
  independent checks on days *inside* the cohort week. The same snapshot gives **1 029 patients
  hospitalised in isolation** and **2 574 recovered**, which match the in-repo `isolation` and
  `recovered` columns at 2026-10-19 exactly, and attributes the 85 new confirmed cases of that day
  to Ituri (43), North Kivu (33), Haut-Uélé (6), Tshopo (2) and Nord Ubangi (1). **Ituri remains the
  most affected, 7 003 cases / 3 242 deaths across 28 of 36 health zones.**

* **WHO, Disease Outbreak News, *Ebola disease caused by Bundibugyo virus — Democratic Republic of
  the Congo*, 2026-DON618, published 25 September 2026** —
  <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618> (carried; re-checked
  2026-10-27 against the WHO outbreak situation page
  <https://www.who.int/emergencies/situations/ebola-outbreak---drc-2026>, which lists **no item
  dated between 10 and 27 October 2026**, so DON618 remains current at this cutoff). Verbatim, still
  load-bearing: "conflict, insecurity, displacement, and limited access to basic services continue
  to affect outbreak control"; these constraints "continue to hamper **surveillance, case finding,
  contact tracing** …"; "the aggregate national trend conceals substantial variation in transmission
  intensity across affected provinces and health zones".

* **WHO response context, noted but deliberately not opened.** The same WHO situation page still
  lists a publication dated **9 October 2026**, *Surveillance, case investigation and contact
  tracing in filovirus disease outbreaks*, and one dated 5 October 2026 on public health advice for
  displaced populations. As in the previous run I recorded only that WHO issued updated surveillance
  guidance shortly before the cohort week — a population-level signal that the surveillance system
  is being reinforced — and **did not open, fetch or summarise either document**, because
  case-investigation and contact-tracing guidance is operational implementation detail outside this
  task's safety boundary. **No parameter in this file derives from them.**

* **CDC, *Notes from the Field: Characteristics and Monitoring of the 2026 Outbreak of Ebola Disease
  Caused by Bundibugyo Virus — Democratic Republic of the Congo, August 2026*, MMWR 75(35),
  published 10 September 2026** — <https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm> (carried for
  the single parameter it supports). Verbatim, population-level surveillance findings only: "**More
  than one half (59%) of confirmed Ebola deaths are occurring outside an Ebola treatment unit
  (ETU)**" (target 0%); **alerts investigated within 24 hours 83%** (target >90%); **contact tracing
  completeness 82%** (target >95%); **new cases who were known contacts 15–20%** (target >90%); and
  "Current data were not available for several response indicators … underscoring ongoing data gaps
  in this complex public health response."

  Why this is in a delay forecast: the **59% community-death share** is the structural reason the
  death channel carries a heavier retrospective weight than the case channel in *any* week. This
  week it is not merely a floor — it is the mechanism that makes §3.6's observed attribution episode
  intelligible, since a death outside an ETU reaches the confirmed count through post-mortem
  confirmation and retrospective attribution rather than through an already-open case record.

**Spillover is out of scope and set no parameter here.** ECDC records Kenya at nine confirmed cases
including two deaths as of 25 October, all linked to the first case, and one case reported in
Nigeria on 20 October with travel history to Uganda. Those belong to the separate spillover
forecast.

**Deliberately not used.** Searches surfaced material on this outbreak that mixes surveillance
context with operational and clinical content. Nothing of that kind was opened, summarised or used:
no laboratory, diagnostic, sample-handling, clinical-management, vaccination or protocol detail
appears anywhere in this file or in the code, and no parameter here derives from any such source.
Where a source mixed the two (the MMWR Notes from the Field above), only the high-level
population-surveillance findings listed were taken; where separation was not safely possible (the
WHO filovirus surveillance and case-investigation guidance of 9 October), the source was left
unopened.

### 1.4 Scripts (in-repo, re-runnable)

| Script | What it does |
|---|---|
| `reasoning/code/late_reporting_evidence_2026-10-27.py` | All of §3 and §9: weekly totals by cumulative-boundary differencing, **like-for-like Mon–Sat blocks** (new this run, because the cohort week has no Sunday), the Sunday-completion estimators, the four trend views, day-of-week factors, dispersion (raw / detrended / weekend-merged / Mon–Sat), the batch detector plus cohort-week maxima, the congestion gauge, death-attribution signals, cadence / parser / provenance / coverage / re-issue state, the vintage revision check, and the scoring of the 2026-10-20 run. Writes `reasoning/code/_late_evidence_2026-10-27.json`. **Sets no parameter — it only measures.** |
| `reasoning/code/late_reporting_nowcast_2026-10-27.py` | §4–§8: the delay PMF, the 400 000-draw Monte Carlo, the published quantiles, the sensitivity and revision-attribution blocks, the week-on-week decomposition and the implied counts. **Writes `forecasts/future_underreporting/2026-10-27_full.csv`** and `reasoning/code/_late_params_2026-10-27.json`. Every judgement call is a named constant with its evidence in the comment beside it. |
| `reasoning/code/late_reporting_selfcheck_2026-10-27.py` | §11: re-derives the frame from the series and verifies every requirement in the task spec against the written CSV. Exit 0 iff all pass. |

Run order: evidence → nowcast → selfcheck (interpreter: `/usr/bin/python3.13`, with `numpy` and
`scipy`). Seed **20261027**, 400 000 draws; re-running reproduces the CSV byte for byte given the
same `forecasts/underreporting/2026-10-27_full.csv` (md5 `f2784286392f1a9bbb8fc6f8b3eb6d6c`).

---

## 2. Frame

* **Country.** **DRC only.** Active transmission across **eight provinces** (ECDC, 26 Oct).
* **forecast_date** = **2026-10-27**; information cutoff **2026-10-27T00:00Z**.
* **anchor_date** = **2026-10-24**, the latest date on or before the cutoff on which the DRC series
  reports a cumulative confirmed value. **anchor** = cases **9964**, deaths **4841** (both from the
  same row, INSP N°163). The feed is **3 days** stale at forecast_date (last run: 2).
* **current_week_ending** = **2026-10-25**, the latest Sunday on or before forecast_date (verified
  in code: 2026-10-25 is a Sunday, 2026-10-27 is a Tuesday). The **cohort** is cases with symptom
  onset, and deaths with date of death, in **Mon 2026-10-19 → Sun 2026-10-25**, restricted to those
  that will eventually be reported as confirmed.
* **Observability — a step back from last week.** `anchor_date` is **one day before**
  `current_week_ending`. The cumulative counter spans Sun 2026-10-18 → Sat 2026-10-24, so **6 of 7
  days of flow** are observed by differencing (412 cases / 239 deaths) and all six resolve into
  single-day increments. **The closing Sunday 2026-10-25 is unobserved**, so the horizon-0 data-cut
  day returns as a mixture (§4.1) and the implied-count arithmetic needs a completion (§3.1b).
* **Horizon 0** is the last sitrep published *within* the cohort week — expected to be **N°164 dated
  2026-10-25**, which is **not** in the repository. §4.1 sets the cut day to **6 with probability
  0.93** and **5 with probability 0.07**, with the evidence for that split given there.
* **Occurrence definition.** Cases = date of symptom onset; deaths = date of death (McGough et al.
  2020). This is what makes horizon 0 large: a case with onset on Sun 2026-10-25 has essentially no
  chance of appearing in a report dated 2026-10-25.
* **Horizons.** +1 = **2026-11-01**, +2 = **2026-11-08**, +3 = **2026-11-15**, +4 = **2026-11-22** —
  verified as the first four Sundays strictly after forecast_date, and equal to
  `current_week_ending` + 7k, as the runtime contract requires.

---

## 3. Truncation and delay-shape evidence (arithmetic)

All of this section is produced by `late_reporting_evidence_2026-10-27.py`; the figures below are
its printed output.

### 3.1 Weekly report-date totals — cases flat, deaths up sharply

Mon–Sun weeks labelled by their ending Sunday. Every total is a difference of **cumulative** values
at the week boundaries, so interior missing cells never drop a day.

| week ending | new confirmed cases | new confirmed deaths | d:c | days of flow | days resolvable | isolation mean | 7-day gauge |
|---|---|---|---|---|---|---|---|
| 2026-08-16 | 640 | 367 | 0.573 | 7 | 7 | 703.9 | 1.100 |
| 2026-08-23 | 563 | 302 | 0.536 | 7 | 7 | 791.1 | 1.405 |
| 2026-08-30 | 516 | 270 | 0.523 | 7 | 7 | 789.9 | 1.531 |
| 2026-09-06 | 586 | 276 | 0.471 | 7 | 7 | 813.4 | 1.388 |
| 2026-09-13 | 572 | 284 | 0.497 | 7 | 7 | 855.6 | 1.496 |
| 2026-09-20 | 475 | 222 | 0.467 | 7 | 7 | 902.7 | 1.900 |
| 2026-09-27 | 383 | 192 | 0.501 | 7 | 7 | 840.4 | 2.194 |
| 2026-10-04 | 487 | 224 | 0.460 | 7 | 7 | 841.0 | 1.727 |
| 2026-10-11 | 463 | 233 | 0.503 | 7 | 4 | 953.1 | 2.059 |
| 2026-10-18 | 486 | 221 | 0.455 | 7 | 7 | 917.1 | 1.887 |
| **2026-10-25** | **412** | **239** | **0.580** | **6** | **6** | **1052.8 (n=6)** | — (partial) |

Because the cohort week is 6/7, **the headline comparison in this file is the like-for-like Mon–Sat
block**, which uses no imputed day on either side. That is the single methodological change this
run makes, and it exists because the 2026-10-13 run's gauge error was caused precisely by comparing
a completed week against a complete one (§9).

| week ending | Mon–Sat cases | Mon–Sat deaths | d:c | Mon–Sat isolation mean | **Mon–Sat gauge** |
|---|---|---|---|---|---|
| 2026-10-04 | 428 | 190 | 0.444 | 831.83 | **1.944** |
| 2026-10-11 | 375 | 188 | 0.501 | 962.83 | **2.568** |
| 2026-10-18 | 389 | 180 | 0.463 | 913.83 | **2.349** |
| **2026-10-25** | **412** | **239** | **0.580** | **1052.83** | **2.555** |

Cohort-week increments — all six are genuine consecutive-day steps:

| date | dow | cases | deaths | isolation |
|---|---|---|---|---|
| 2026-10-19 | Mon | +85 | +44 | 1029 |
| 2026-10-20 | Tue | +67 | +41 | 1041 |
| 2026-10-21 | Wed | +61 | +40 | 1091 |
| 2026-10-22 | Thu | +51 | +30 | **1130** ← series maximum |
| 2026-10-23 | Fri | +60 | +46 | 1018 |
| 2026-10-24 | Sat | +88 | +38 | 1008 |
| **6-day total** | | **412** | **239** | mean **1052.8** |

Case flow is **flat**: 412 / 6 = **68.7 per day** against 486 / 7 = **69.4 per day** last week,
**−1.1%**. Death flow is **up 26%**: 239 / 6 = **39.8 per day** against 221 / 7 = **31.6**.

### 3.1b Completing the missing Sunday — and why it is deliberately conservative

The CSV carries **fractions** and does not depend on this; the completion enters only the
implied-count arithmetic (§7) and the trend views below. The 2026-10-20 run's §9(b) committed, when
completion next became necessary, to refitting day-of-week factors on a **short window**. Doing so
produces a **bimodal** estimate, which is the honest finding:

| Sunday | increment | ÷ its own week's Mon–Sat mean |
|---|---|---|
| 2026-09-27 | — | **0.880** |
| 2026-10-04 | — | **0.827** |
| 2026-10-11 | +88 | **1.408** |
| 2026-10-18 | +97 | **1.496** |

Two Sundays in the old regime at ≈0.85, two in the inverted regime at ≈1.45; the 8-week long-window
factor is **0.852**, the recent-two mean is **1.452**, the 4-Sunday mean is **1.153**. The tie-break
is this week's **Saturday**: +88 = **1.358×** its own Mon–Fri mean, which looks like the *old*
regime (Sat 2026-10-03: 1.564×) and not like the inverted one (Sat 2026-10-17: 0.573×). With the
two regimes pulling in opposite directions I set the central Sunday factor to **1.00** — explicitly
between them — and carry the range:

| | long window (0.852) | **central (1.00)** | recent-two (1.452) |
|---|---|---|---|
| completed cases | 470.5 | **480.7** | 511.7 |
| completed deaths | 278.9 | **278.8** | 294.8 |

### 3.1c Four views of the trend (parameter `r`)

| view | cases | deaths |
|---|---|---|
| one week, completed (480.7/486, 278.8/221) | **0.989** | 1.262 |
| like-for-like Mon–Sat (412/389, 239/180) | **1.059** | 1.328 |
| two weeks Mon–Sat (412/375, 239/188) | **1.048/wk** | 1.128/wk |
| four weeks on the previous four (1916.7/2016, 956.8/974) | **0.987/wk** | 0.996/wk |

The **case** views bracket 1.00 tightly (0.987–1.059), so `r` goes **0.99 → 1.00**. The **death**
views all point above 1.0, but §3.6 reads that as report-date backfill rather than occurrence
growth; treating it as growth would double-count the same observation against `w_slow`, so `r`
stays shared and case-led, as in every earlier run. §4.4 shows the whole plausible `r` band is worth
**0.004 (cases) / 0.006 (deaths)** on the headline.

### 3.2 Day-of-week — the cadence has now inverted twice

| | Mon | Tue | Wed | Thu | Fri | Sat | Sun |
|---|---|---|---|---|---|---|---|
| **cases**, 8 weeks ending ≤ 2026-10-04 | 0.933 | 0.972 | 1.111 | 0.975 | 1.061 | **1.096** | **0.852** |
| **cases**, the two weeks ending 10-11 / 10-18 | 1.123 | 0.979 | 0.936 | 1.023 | 0.965 | **0.576** | **1.397** |
| **deaths**, 8 weeks ending ≤ 2026-10-04 | 1.038 | 1.006 | 0.963 | 0.894 | 1.038 | **1.058** | **1.002** |
| **deaths**, the two weeks ending 10-11 / 10-18 | 0.919 | 0.982 | 1.172 | 1.014 | 0.824 | **0.792** | **1.299** |

Saturday case increments in order: 102 (10-03), 64 (10-10), **40** (10-17), **88** (10-24); against
their own weeks' Mon–Fri means that is **1.564 → … → 0.573 → 1.358**. The Saturday factor has
therefore inverted and then inverted back inside three weeks. **Operational consequence:** the
Sat/Sun cadence is not a stable, estimable feature of this feed. That is recorded as a *widening*
of the case `w_slow` sd (§4), not as a point move, and it is the reason §3.1b refuses to pick one
of the two regimes.

### 3.3 Dispersion — like-for-like Mon–Sat, since there is no Sunday

| week ending | cases n | raw | detr | merged | deaths n | raw | detr | merged |
|---|---|---|---|---|---|---|---|---|
| 2026-08-16 | 7 | 0.248 | 0.249 | 0.234 | 7 | 0.215 | 0.213 | 0.215 |
| 2026-08-23 | 7 | 0.180 | 0.128 | 0.173 | 7 | 0.162 | 0.139 | 0.161 |
| 2026-08-30 | 7 | 0.187 | 0.179 | 0.118 | 7 | 0.159 | 0.127 | 0.140 |
| 2026-09-06 | 7 | 0.117 | 0.118 | 0.117 | 7 | 0.295 | 0.299 | 0.286 |
| 2026-09-13 | 7 | 0.167 | 0.164 | 0.131 | 7 | 0.110 | 0.097 | 0.108 |
| 2026-09-20 | 7 | 0.151 | 0.115 | 0.150 | 7 | 0.150 | 0.149 | 0.119 |
| 2026-09-27 | 7 | 0.261 | 0.242 | 0.211 | 7 | 0.397 | 0.357 | 0.287 |
| 2026-10-04 | 7 | 0.245 | 0.206 | 0.168 | 7 | 0.153 | 0.140 | 0.153 |
| 2026-10-11 | 4 | 0.181 | 0.094 | — | 4 | 0.332 | 0.270 | — |
| 2026-10-18 | 7 | 0.245 | 0.254 | 0.060 | 7 | 0.183 | 0.178 | 0.110 |
| **2026-10-25** | **6** | **0.215** | **0.216** | **n/a** | **6** | **0.141** | **0.138** | **n/a** |

8-week medians (weeks ending ≤ 2026-10-04): cases raw **0.183**, detrended 0.171; deaths raw
**0.161**, detrended 0.145.

**The like-for-like comparison** (Mon–Sat only, both weeks):

| week ending | cases CV | deaths CV | Sat ÷ Mon–Fri cases | deaths |
|---|---|---|---|---|
| 2026-10-04 | 0.252 | 0.167 | 1.564 | 1.090 |
| 2026-10-18 | **0.200** | **0.146** | 0.573 | 0.806 |
| **2026-10-25** | **0.215** | **0.141** | **1.358** | **0.945** |

**Read it this way.** On cases, Mon–Sat dispersion rose slightly, 0.200 → **0.215**, well inside the
range the series has shown (0.200–0.252 over the three testable weeks). That is a small *upward*
nudge to `w_slow`. More important than the level is what is **missing**: last week's unusually low
`w_slow` sd rested on the weekend-merged statistic (merged CV 0.060, the lowest in the series), and
**that decomposition cannot be computed this week** because the cohort week has no Sunday. The
single strongest argument for a narrow sd is simply unavailable, so the sd is widened back.

On deaths, Mon–Sat dispersion **fell** to **0.141** — below last week's 0.146 and below the 8-week
median of 0.161. This is load-bearing in §3.6: the death surge is **smooth**, spread across all six
days (44, 41, 40, 30, 46, 38), not concentrated in one. The standing caution still applies: a
*report-date* dispersion statistic bounds the **variance** of the daily reporting process, not its
**mean** (§10.5).

### 3.4 Lumpy backfill — still zero on both metrics

Detector: a genuine one-day increment above **2.0× the trailing 7-day median** *and* at least **30
events above it**.

* 4 weeks ending 2026-10-24: cases **0 / 1711 = 0.0%**; deaths **0 / 830 = 0.0%**
* 8 weeks ending 2026-10-24: cases **0 / 3737 = 0.0%**; deaths **0 / 1820 = 0.0%**
* Last flagged dump on either metric: **2026-07-22 — 94 days before the anchor**

Cohort-week maxima:

| metric | largest cohort-week day | increment | trailing 7-day median | ratio | excess | verdict |
|---|---|---|---|---|---|---|
| cases | Sat 2026-10-24 | **+88** | 61.0 | **1.443** | +27.0 | no flag (needs ratio ≥ 2.0 *and* excess ≥ 30) |
| deaths | Mon 2026-10-19 | +44 | 31.0 | **1.419** | +13.0 | no flag |

Two standing cautions, both still applied as brakes. (i) These figures remain **lower bounds** on
the late share: only *lumpy* backfill shows up in a report-date series, and diffuse late reports are
indistinguishable from on-time ones. **This caution is doing more work than usual this week**: §3.6
identifies a death-reporting episode that is real and large but entirely *diffuse*, and the detector
is by construction blind to it. (ii) The detector is at n = 6 rather than n = 7, so marginally less
powerful than last run.

### 3.5 The congestion gauge — back up, and the pool at a series maximum

`national_suspected_cases_under_investigation` has had **no value since 2026-08-04** (13393) — now
**81 days** stale. The largest pipeline gauge remains unreadable, and with it the testing-scale-up
confounder (§10.9iii).

`national_suspected_cases_in_isolation` is readable on every day of the cohort week.

* **Like-for-like Mon–Sat path: 1.944 → 2.568 → 2.349 → 2.555.** Week on week the pool rises
  **+15.2%** (913.83 → 1052.83) while confirmations rise only **+5.9%** (389 → 412). Both halves
  move the **congesting** way — the exact mirror of last week.
* **The stock set a series maximum inside the cohort week**: 1130 on 2026-10-22, against a previous
  high of 1066 on 2026-10-06. Every one of the six cohort-week readings (1029 / 1041 / 1091 / 1130 /
  1018 / 1008) is **above the whole of the previous week's range** (899–937).
* **But the gauge has no trend.** The four Mon–Sat readings oscillate about ≈2.35 with no direction,
  and the 7-day series (2.194 / 1.727 / 2.059 / 1.887) did the same about ≈1.97. I have now read
  this gauge wrong **in both directions** — up in the 2026-10-13 run (an artefact), down in the
  2026-10-20 run (not persistent). That history is why μ₁ moves **+0.2 d and not +0.4 d** (§4).
* **And the confirmation side disagrees.** A pipeline genuinely seizing up would normally show
  confirmations falling, and the case flow is flat (−1.1%/day). The honest reading is that the
  *inflow* of suspects has risen faster than throughput, not that throughput has collapsed.

### 3.6 Death attribution — the week's main finding

Four signals, three of them reversals of what justified last week's cut:

* **The report-date d:c ratio jumped.** Six-week path 0.497 / 0.467 / 0.501 / 0.460 / 0.503 /
  0.455 → **0.580**. On the like-for-like Mon–Sat block: 0.444 / 0.501 / 0.463 → **0.580**. This is
  the highest weekly d:c since 2026-08-30 (0.523) and far outside the recent range.
  **Robustness to the one externally disputed day (§1.3):** dropping 2026-10-24 entirely leaves
  201 / 324 = **0.620** over the first five days, and if ECDC's 4851 were right instead the ratio
  would be 249 / 412 = **0.604**. **The signal survives every version of the disputed value**, so no
  parameter here rests on it.
* **The cumulative apparent CFR drifted out of band.** 0.4836 (09-13) → 0.4826 → 0.4835 → 0.4822 →
  0.4832 → 0.4818 (10-18) → **0.4858 (10-24)**. Week-by-week drift: −0.000142, +0.000126, −0.000190,
  +0.000154, −0.000207, **+0.000678** per day. **Every earlier reading in this series sits inside
  the ±0.0006/day band**; this one does not, and it is positive. Deaths are being added faster than
  the case denominator they attach to, which is the arithmetic signature of deaths being attributed
  back onto **older** case cohorts rather than arriving with their own new cases.
* **The resolved-outcome CFR reversed.** deaths/(deaths+recovered): 0.6435 (10-18) → 0.6435 →
  0.6436 → 0.6436 → 0.6435 → 0.6448 → **0.6445 (10-24)**, i.e. **+0.0011** across the cohort week,
  after **−0.0037** last week and **−0.0027** the week before. The brake whose improvement justified
  last week's cut has stopped improving.
* **Recoveries per day fell**, 23.0 → **20.0**, so the reversal above is not merely a
  recovery-recording artefact inflating the denominator.

**The one signal pointing the other way**, and it is a real brake: the **unresolved share** of
confirmed cases fell **faster** than last week, 0.2513 → **0.2462** (**−0.0051**, against −0.0020).
Outcome recording overall has sped up, not slowed. Combined with the low death dispersion (§3.3),
the picture is of a **faster outcome pipeline that is currently tipping heavily toward deaths** —
i.e. a diffuse retrospective death-attribution episode, running now, at a scale larger than anything
this series has recorded.

### 3.7 Cadence, the parser, provenance and re-issues — healthy, with the leading edge single-sourced

* **Publication coverage.** Over 2026-09-27 → 2026-10-24, **26 of 28** calendar days carry a usable
  confirmed value. The only gaps remain **2026-10-07 / 10-08**, whose sitreps (N°146, N°147) exist
  and carry isolation and recovered values but whose confirmed columns parsed as the degenerate 4 / 2
  and were rejected — **20 days on, still not recovered** (§9). Sitrep numbering is one per day and
  **unbroken from N°148 = 2026-10-09 to N°163 = 2026-10-24 — sixteen consecutive reports**.
  Publication lag L (data cut before the nominal report date) kept at **U(0.5, 2.0) d**. With day 0 =
  Mon 2026-10-19 the cuts for k ≥ 1 are ≈ **11.75, 18.75, 25.75, 32.75**.
* **Both sources are healthy, and the mirror has caught up over last week's single-sourced days.**
  The GitHub mirror now reaches **2026-10-21** (3 days behind the anchor), which **corroborates
  2026-10-17 and 2026-10-18** — the two days the 2026-10-20 run flagged as resting on the parser
  alone. **4 of the 6 cohort-week days (10-20, 10-22, 10-23, 10-24) are parser-only**, including the
  anchor row, and the anchor's death value is the one ECDC disagrees with by 10 (§1.3).
* **No new source conflict.** `github_parser_conflicts` still carries **5** entries since
  2026-09-20, the latest still 2026-10-11.
* **No new sitrep re-issue, for a third consecutive week.** `outdated_INSP_reports.csv` still
  carries **5** entries; the last, N°140 → N°141, was logged `moved_at 2026-10-05`, **22 days** ago.

### 3.8 The revision triangle — clean for a third week, and nothing back-filled

Comparing the current file against every cumulative cell, weekly aggregate and isolation reading
documented in `reasoning/2026-10-20_future-underreporting-full.md` (that run's vintage of the same
file):

| check | result |
|---|---|
| cumulative confirmed **cases/deaths** at 2026-10-03, 10-04, 10-09, 10-10, 10-11 … 10-18 (12 dates × 2 = 24 cells) | **all unchanged** |
| `isolation` at 10-12 … 10-18 (7 cells: 899 / 903 / 924 / 916 / 916 / 925 / 937) | **all unchanged** |
| the ten **weekly totals** it published for weeks ending 2026-08-16 … 2026-10-18 (20 values; each is a cumulative-boundary difference, so these test every week-boundary cell back to 2026-08-09 at once) | **all unchanged** |
| **restatements of any kind, across all 51 checked cells and aggregates** | **0** |
| **back-fills** (a cell absent at the prior vintage, present now) | **0** |
| 2026-10-07 / 10-08 confirmed values | **still absent** — 20 and 19 days after the fact, and two weeks after 2026-10-03 was successfully recovered |

**Reading.** Three consecutive clean vintage steps is now the strongest evidence in this file that
the *counter* is not being restated at the leading edge. Against it stand two facts that keep the
`w_slow` floor in place: the retrospective ingest channel is demonstrably **live** (2026-10-03 was
back-filled two weeks ago), and the 10-07 / 10-08 resolution loss now looks **permanent**.

This also re-establishes the negative recorded in §10.1: the only triangle this repository contains
is indexed by data **vintage**, not by onset or death date, so the report-date series carries **no
direct information about occurrence-date completeness**. The delay PMF below is *constrained* by
literature shape plus §3 arithmetic; it is never *estimated*.

---

## 4. The delay PMF

Structure, per metric, over events that are **ever** reported:

> delay ~ (1 − w_slow) · Gamma(mean μ₁, CV c₁) + w_slow · Gamma(mean μ₂, CV c₂)

plus **w_never** = the fraction of TRUE events *never* captured (imported, §4.2), and a
report-availability grid (§4.1). Onset days within the week are weighted by the within-week growth
`r`. Every parameter is drawn — **400 000 Monte-Carlo draws, seed 20261027** — so the published
intervals are genuine delay uncertainty, not Poisson noise.

| | DRC cases | DRC deaths |
|---|---|---|
| μ₁ (median, 90%) | **7.8 d (5.8–10.6)** ← 7.6 (5.8–10.2) | **5.6 d (3.3–8.4)** ← 5.4 (3.2–8.0) |
| c₁ | 0.65 | 0.70 |
| μ₂ (median, 90%) | 24.0 d (15.0–36.0) *held* | 20.5 d (13.0–31.5) *held* |
| c₂ | 0.50 | 0.55 |
| **w_slow (mean, sd)** | **0.178 (0.086)** ← 0.172 (0.078) | **0.435 (0.124)** ← 0.392 (0.108) |
| w_never (mean, sd) — *imported, §4.2* | **0.457 (0.0933)** ← 0.455 (0.0936) | **0.282 (0.0951)** ← 0.290 (0.0967) |
| report availability | daily; horizon-0 cut day **6 w.p. 0.93, 5 w.p. 0.07**; lag U(0.5, 2.0) d | same |
| within-week growth r | **1.00 (0.87–1.14)** ← 0.99 (0.86–1.13) | same |
| **implied mean delay** | **10.68 d** (MC median 10.66, 90% 7.74–15.16) ← 10.42 | **12.08 d** (MC median 12.06, 90% 7.92–18.81) ← 11.32 |

**Where each move comes from.**

* **Cases, μ₁ 7.6 → 7.8 d (band 5.8–10.2 → 5.8–10.6).** The congestion gauge turned back up, and
  this time it is measured with **no imputed day on either side**: the like-for-like Mon–Sat gauge
  goes 2.349 → **2.555**, with the pending pool up **15.2%** while confirmations are up only
  **5.9%**; the stock set a **series maximum** (1130 on 10-22) and every cohort-week reading is above
  the whole of the previous week's range (§3.5). **Brakes (why +0.2 d and not +0.4 d):** the gauge
  **oscillates with no trend** (Mon–Sat 1.944 / 2.568 / 2.349 / 2.555 about ≈2.35), I have been wrong
  about it in both directions in the last two runs, Beesley et al. (2022) counsel against chasing one
  week of movement in an indirectly identified parameter, and the **case confirmation flow is flat**
  (−1.1%/day), which is not what a pipeline seizing up usually looks like. The band is **widened**
  because the cohort week is 6/7 and because the gauge's demonstrated oscillation is itself
  parameter uncertainty.
* **Cases, `w_slow` 0.172 → 0.178 (sd 0.078 → 0.086).** A small upward nudge and a **give-back of
  last week's sd narrowing**. Like-for-like Mon–Sat case CV rose 0.200 → **0.215**; more importantly,
  **the weekend-merge decomposition that justified last week's unusually low reading cannot be
  computed at all this week** (no Sunday), so the strongest argument for a narrow sd is unavailable.
  The Sat/Sun cadence has now inverted **twice in three weeks** (Sat ÷ Mon–Fri: 1.564 → 0.573 →
  1.358), so it is not a stable estimable feature, and the pending pool at a series high raises the
  probability of a later batch release out of it. **Brakes (why only +0.006):** the detector still
  flags **0.0%** at 4 and 8 weeks with the last dump **94 days** old and the cohort maximum at ratio
  1.443 / excess 27 (failing both thresholds); the vintage step is clean for a **third** consecutive
  week (51 cells and aggregates, 0 restatements, 0 back-fills); and there has been **no new sitrep
  re-issue for three weeks** and no new source conflict. §4.5a measures this whole move at
  **+0.0003** on the case headline — it matters for the interval, not the median.
* **Deaths, `w_slow` 0.392 → 0.435 (sd 0.108 → 0.124) — the largest single move in this run, and
  it reverses last week's cut and then some.** The four signals in §3.6: the d:c jump to **0.580**
  (robust at 0.604–0.620 under every version of the disputed 10-24 value); the cumulative-CFR drift
  of **+0.000678/day**, the **first reading outside the ±0.0006/day band** the whole series had kept,
  and positive; the resolved-outcome CFR **reversing** +0.0011 after −0.0037; and recoveries per day
  falling 23.0 → 20.0, which rules out a denominator artefact. Together these are a diffuse
  retrospective death-attribution episode running **now** — exactly the pathway `w_slow` weights.
  The structural mechanism is in §1.3: 59% of confirmed Ebola deaths occur outside an ETU, so they
  reach the count by post-mortem confirmation and retrospective attribution, not through an
  already-open case record. **Brakes (why 0.435 and not higher):** the elevation is **smooth, not a
  dump** — Mon–Sat death CV **0.141**, below both last week's 0.146 and the 8-week median 0.161, with
  the detector at 0.0% and the cohort maximum at ratio 1.419 / excess 13; and the **unresolved share
  fell faster** than last week (−0.0051 vs −0.0020), so outcome recording overall has sped up. The
  competing reading — that a death backlog is being *cleared*, implying a faster pipeline ahead
  rather than a heavier tail — is given weight through the **widened sd** rather than through the
  mean, and is quantified in §10.2.
* **Deaths, μ₁ 5.4 → 5.6 d.** The same gauge move as the case channel, same brakes, same
  proportional size; the pending-pool measure is shared between the metrics. Deaths keep both a
  bigger head and a fatter tail than cases (q₀ 0.104 vs 0.083; q₃₊ 0.241 vs 0.173) and their mean
  delay now exceeds the case delay by **1.40 d** (was 0.90).
* **r = 1.00 (90% 0.87–1.14), up from 0.99.** The case views bracket it tightly (§3.1c: 0.987,
  1.059, 1.048/wk, 0.987/wk). The death views all sit above 1.0 but are read as backfill, not growth.
  §4.4 shows the headline moves by **≤0.006** across the whole band, so this is a soft judgement for
  the CSV and a hard one only for §7's levels.

### 4.1 Report-availability grid — the horizon-0 mixture returns

Day 0 = Mon 2026-10-19. INSP publishes daily. The report closing week +k has data cut
**6 + 7k − L**, L ~ U(0.5, 2.0) d, for k ≥ 1 ⇒ cuts ≈ 11.75, 18.75, 25.75, 32.75.

For **k = 0** the model must guess again, because `anchor_date` (2026-10-24) is one day **before**
`current_week_ending` (2026-10-25) and the report that closes the cohort week — expected to be
**N°164 dated 2026-10-25** — is **not** in the repository. Evidence that it exists, i.e. that the
cut is day 6:

* sitrep numbering is unbroken and exactly daily from **N°148 (2026-10-09) to N°163 (2026-10-24)** —
  sixteen consecutive reports, no missing number and no missing date;
* **both of the last two Sundays were published and are in the feed**: N°150 (2026-10-11,
  independently corroborated by UKHSA at 9 066 in the 2026-10-20 run) and N°157 (2026-10-18);
* ECDC's page updated **Mon 2026-10-26 16:30** carries "data up until 24 October" — but on the
  previous Monday (19 Oct) it likewise carried data only up until 17 October *although the
  2026-10-18 sitrep demonstrably existed*. ECDC's two-day Monday lag is therefore **uninformative**
  about whether a 2026-10-25 sitrep exists, and **no weight is placed on it in either direction**.

**P(cut = day 6) = 0.93, P(cut = day 5) = 0.07.** That is slightly above the 0.90 the 2026-10-13 run
used, because the daily run is now sixteen reports long and two consecutive Sundays have since been
confirmed. §4.4 prices the whole assumption: the gap between a certain day-6 cut and a certain day-5
cut is **0.0199 (cases) / 0.0297 (deaths)**, and the published 0.93/0.07 mixture sits **0.0014 /
0.0022** above the certain-day-6 column. Later horizons are not slipped — a one-day cadence hiccup is
immaterial against a 7-day step.

### 4.2 `w_never` is imported, not fitted

Medians taken **verbatim** from `forecasts/underreporting/2026-10-27_full.csv`
(`quantity = underreporting_rate`): **DRC cases 0.457** (90% 0.293–0.600), **DRC deaths 0.282**
(90% 0.145–0.458). Normal-equivalent sd = (hi90 − lo90)/3.29 = **0.0933** and **0.0951**.

That file carries `forecast_date` 2026-10-27 and `anchor_date` **2026-10-24** — identical to this
run's anchor — so **no staleness widening is applied** (inflation ×1.000) and the §8 bridge is exact
up to the right-skew of the Beta draws. It appeared in the working tree while this run was in
progress (five other forecasting agents run concurrently here), so the version used is pinned by
md5 `f2784286392f1a9bbb8fc6f8b3eb6d6c`; the script prefers a same-date file and falls back to the
newest with a 1.15-per-week sd inflation if none exists. Realised Monte-Carlo medians: **0.456 /
0.275**.

**Direction.** Cases essentially unchanged (0.455 → **0.457**); **deaths down** 0.290 → **0.282**.
The death move matters here: it pulls `still_+4` *down* by almost exactly as much as this file's
parameter changes push it *up*, which is why deaths' `still_+4` is unchanged at 0.345 while every
other death number moved (§4.5b, §8). Neither is re-argued here; both are that estimator's own
output on its own evidence, and the two forecasts are produced concurrently without seeing each
other.

### 4.3 Resulting weekly PMF and the mapping to the published quantities

q_j = P(an occurrence-week event is *first* reported in report-week j), at central parameters
(r = 1.00, before the w_never factor, with the horizon-0 cut at its mixture expectation):

| j (weeks after the occurrence week) | 0 | +1 | +2 | +3 | +4 | +5 |
|---|---|---|---|---|---|---|
| DRC **cases** q_j | **0.083** | 0.452 | 0.267 | 0.101 | 0.047 | 0.025 |
| *(2026-10-20 run)* | *0.090* | *0.460* | *0.261* | *0.096* | *0.044* | *0.024* |
| DRC **deaths** q_j | **0.104** | 0.402 | 0.214 | 0.123 | 0.076 | 0.042 |
| *(2026-10-20 run)* | *0.121* | *0.423* | *0.204* | *0.111* | *0.068* | *0.038* |

Both q₀ and both q₁ fall and both tails thicken: the case tail q₃+q₄+q₅ rises **0.164 → 0.173** and
the death tail **0.217 → 0.241**. That is the shape a slower, more congested pipeline produces — the
same mass, delivered later — and on deaths it is the largest one-week tail change in this series.

**Mapping.** With C_k = the cumulative fraction of the week's **true** events reported by the end of
week +k (already including the (1 − w_never) factor):

* `unreported_this_week` (horizon 0) = **1 − C₀**
* `late_report_fraction` (+k) = **C_k − C_{k−1}**
* `still_unreported_fraction` (+k) = **1 − C_k**

These three identities hold **exactly on every one of the 400 000 sample paths**, by construction.
The published columns are the **marginal quantiles** of each quantity across those paths, which is
what the task asks for. Because C_k is non-decreasing in k pathwise, the marginal quantiles inherit
both required properties at *every* level: `still_unreported` is non-increasing in k, and
`still_unreported_+k ≤ unreported_this_week`. The self-check verifies this on all 19 quantile
columns (§11).

Monte-Carlo C_k medians:

| | C₀ | C₁ | C₂ | C₃ | C₄ |
|---|---|---|---|---|---|
| DRC cases | 0.044 | 0.286 | 0.431 | 0.487 | 0.513 |
| DRC deaths | 0.072 | 0.357 | 0.515 | 0.603 | 0.655 |

*Sanity.* The central-parameter product q₀ × (1 − w_never) = 0.083 × 0.543 = **0.0451** for cases
against a realised median of 0.044; deaths 0.104 × 0.718 = **0.0747** against 0.072. Both
Monte-Carlo medians sit a little lower because the w_never Beta is right-skewed.

**Why the medians satisfy the identities only approximately.** Median(1 − C₀) = 1 − median(C₀) and
median(1 − C₄) = 1 − median(C₄) are exact, but the median of a sum of increments is not the sum of
their medians. For cases: median(C₄) − median(C₀) = 0.513 − 0.044 = **0.469**, whereas the four
published `late_report_fraction` medians sum to 0.240 + 0.141 + 0.053 + 0.023 = **0.457** — a gap of
**0.012**. For deaths: 0.655 − 0.072 = **0.583** against 0.281 + 0.151 + 0.084 + 0.050 = **0.566**, a
gap of **0.017**. Both are 1–2% of the headline and are the Jensen-type quantile gap the task
anticipates; the self-check tolerance is 0.025, and the realised worst per-horizon gap is 0.012 /
0.017.

### 4.4 Sensitivity of the headline

All variants share one RNG stream (seed 20261027 + 7), so their absolute level sits a little off the
published medians, which use the main run's stream; **the differences are the meaningful part.**

| | r = 0.87 | **r = 1.00** | r = 1.14 |
|---|---|---|---|
| cases `unreported_this_week` | 0.9543 | **0.9561** | 0.9578 |
| deaths `unreported_this_week` | 0.9246 | **0.9274** | 0.9301 |

| | cut = day 6, certain | **published: 0.93 / 0.07 mixture** | a 0.80 / 0.20 mixture | cut = day 5, certain |
|---|---|---|---|---|
| cases `unreported_this_week` | 0.9547 | **0.9561** | 0.9588 | 0.9746 |
| deaths `unreported_this_week` | 0.9253 | **0.9275** | 0.9317 | 0.9550 |

The whole plausible r band is worth **0.0035 (cases) / 0.0055 (deaths)**. **The horizon-0 cut is
once again the largest single unresolved *fact* in the forecast**: the certain-day-6 to
certain-day-5 span is **0.0199 / 0.0297**, and the published mixture sits 0.0014 / 0.0022 above the
day-6 column. If the Sunday 2026-10-25 sitrep turns out not to have been published, the right
headline is ≈0.975 (cases) / ≈0.955 (deaths), inside this run's published 90% interval on both
metrics. Last week this term was eliminated by observation; this week it is back, which is one of
the two reasons the intervals widen.

### 4.5 What this week's revision is worth, and how the week-on-week change splits

*(a) Attribution of the parameter revision* — `unreported_this_week`, common RNG stream:

| variant | cases | Δ vs published | deaths | Δ vs published |
|---|---|---|---|---|
| **published** (w_slow 0.178/0.435, μ₁ 7.8/5.6, r 1.00, 0.93/0.07 cut) | **0.9561** | — | **0.9275** | — |
| `w_slow` held at the 2026-10-20 values (0.172 / 0.392) | 0.9558 | **−0.0003** | 0.9221 | **−0.0054** |
| μ₁ held at the 2026-10-20 values (7.6 / 5.4) | 0.9542 | **−0.0019** | 0.9242 | **−0.0032** |
| 2026-10-20 `w_slow` **and** μ₁ held | 0.9539 | **−0.0022** | 0.9186 | **−0.0089** |
| 2026-10-20 parameters **+ r = 0.99 + the certain day-6 cut** | 0.9523 | **−0.0038** | 0.9161 | **−0.0114** |

So the whole of this week's revision is worth **+0.004 (cases) / +0.011 (deaths)**. It splits:
on **cases** μ₁ **+0.0019**, `w_slow` **+0.0003**, r and the returned horizon-0 mixture together
**+0.0016**; on **deaths** `w_slow` **+0.0054** (the largest single term, 47% of the move), μ₁
**+0.0032**, r and the cut **+0.0025**. **The death headline moves mainly on the attribution
evidence of §3.6; the case headline moves mainly on the gauge and on losing the observed closing
report.**

*(b) Week-on-week decomposition*, three points on this run's machinery (common stream, seed + 11):

| | cases: unrep / still_+4 / recoverable | deaths: unrep / still_+4 / recoverable |
|---|---|---|
| 2026-10-20 params, r, certain cut + its own `w_never` | 0.9521 / 0.4838 / 0.4572 | 0.9170 / 0.3448 / 0.5543 |
| **new params / r / cut** + the 2026-10-20 `w_never` | 0.9560 / 0.4850 / 0.4596 | 0.9284 / 0.3517 / 0.5592 |
| new params / r / cut + **new (2026-10-27) `w_never`** | 0.9562 / 0.4872 / 0.4579 | 0.9275 / 0.3446 / 0.5661 |

The first row reproduces the 2026-10-20 published medians (0.952 / 0.484 and 0.917 / 0.345) to
within 0.001, which validates that the only differences between the two runs are the parameters,
`r`, the horizon-0 cut and the imported `w_never`. Reading down the columns:

* **cases `unreported_this_week`**: parameters/r/cut **+0.0039**, imported `w_never` **+0.0002** →
  net +0.004. Essentially all ours.
* **cases `still_+4`**: parameters **+0.0012**, imported `w_never` **+0.0022** → net +0.003.
* **deaths `unreported_this_week`**: parameters **+0.0114**, imported `w_never` **−0.0009** →
  net +0.011.
* **deaths `still_+4`**: parameters **+0.0069**, imported `w_never` **−0.0071** → **net ≈ 0.000**.
  This is the one place the two models cancel almost exactly: a heavier modelled pipeline tail and a
  lighter imported permanent loss offset, so `still_+4` on deaths is unchanged at **0.345** while
  everything behind it moved. A reader who uses only `still_+4` would conclude nothing happened this
  week on the death channel, which would be wrong — the marginal information is in the
  **recoverable** share (0.555 → 0.566) and its shape.

---

## 5. Results

| metric | `unreported_this_week` (median) | 50% | 90% | `late_report_fraction` +1 / +2 / +3 / +4 | `still_unreported_fraction` +1 / +2 / +3 / +4 |
|---|---|---|---|---|---|
| **DRC cases** | **0.956** | 0.941–0.968 | 0.914–0.980 | 0.240 / 0.141 / 0.053 / 0.023 | 0.714 / 0.569 / 0.513 / **0.487** |
| **DRC deaths** | **0.928** | 0.900–0.949 | 0.851–0.970 | 0.281 / 0.151 / 0.084 / 0.050 | 0.643 / 0.485 / 0.397 / **0.345** |

The **recoverable** share of the missing mass — Σ late(+1..+4) — is **0.458** of the true case cohort
and **0.566** of the true death cohort (was 0.457 / 0.555). Of that recoverable mass, cases arrive
**83% within two weeks** (0.240 + 0.141 = 0.381 of 0.458) and deaths **76%** (0.432 of 0.566),
against 84% / 79% last run. **That slow-down on deaths — not the headline — is where this week's
evidence mainly shows up**, and it is the mirror of last week's speed-up.

**How to read the two headline numbers.** ~96% of the week's true cases and ~93% of its true deaths
were not in the sitrep that closed the week (expected N°164, 2026-10-25). That is *not* a claim that
the surveillance system missed them: about **0.46** of the case cohort and **0.28** of the death
cohort is the imported permanent never-captured fraction (a different model's output, §8), and most
of the rest is simply the ordinary onset → detection → confirmation → publication lag applied to
events that in many cases had not yet come to attention when the week closed. A cohort week that
ends on a Sunday is also the *worst* possible observation point for itself: half its onsets are less
than four days old at the cut.

---

## 6. Scope note — why this file is DRC-only

The run contract for 2026-10-27 specifies **DRC only** and exactly 18 data rows, so the Uganda block
that earlier runs in this series carried is out of scope and no Uganda row is written. Nothing in
the underlying situation argues against that: WHO declared that outbreak over on 25–27 August, eight
weeks before this cohort week began. Other countries (Kenya's nine confirmed cases including two
deaths as of 25 October; one case in Nigeria reported 20 October) enter this pipeline only through
the separate spillover forecast and set no parameter here.

---

## 7. Implied counts (context only — the CSV carries fractions)

Cohort-week report-date flow: **412 cases / 239 deaths over six observed days**, completed for the
missing Sunday at the central factor 1.00 to **480.7 / 278.8** (range 470.5–511.7 / 278.8–294.8,
§3.1b). Reports made *during* week W are Σ_k N(W−k)·(1−w_never)·q_k, which under a geometric
occurrence trajectory with weekly factor r is N(W)·(1−w_never)·M with **M = Σ_k q_k r^(−k)** =
**0.974** (cases) / **0.961** (deaths) at r = 1.00. Dividing by M and by the realised (1 − w_never)
medians (0.544 / 0.725):

* **DRC cases:** N_true(week 2026-10-19 → 10-25) ≈ **906**. Of these only ~**40** were in the week's
  own sitrep; ~**218** arrive by 11-01, ~**128** by 11-08, ~**48** by 11-15, ~**21** by 11-22 —
  about **415 late case reports attributable to this one week alone**, surfacing in the INSP sitreps
  of the four weeks to 2026-11-22 on top of those weeks' own on-time flow. ~**442** are still
  missing at +4, of which ~**413** permanently.
* **DRC deaths:** N_true ≈ **401**. ~**29** on time; late ~**113 / 61 / 34 / 20** = about **227 late
  death reports** over the four weeks; ~**138** still missing at +4, ~**110** permanently.
* **CFR cross-check on the implied cohorts:** 401 / 906 = **0.442** against the benchmark
  true-infection CFR p_bench = 0.390 carried from `reasoning/2026-09-15_underreporting-full.md` — a
  **+13.3%** gap, and the widest in this series in the *opposite* direction to last week's −10.3%.
  **This is not an independent failure**: the implied CFR is close to a rescaling of the week's
  observed d:c ratio, which jumped to **0.580** from 0.455 (§3.6). The two consecutive large,
  opposite-signed misses are themselves informative — they say the weekly d:c is a volatile
  quantity, which is a reason to put weight on the 4-week pooled value (**0.499** over the weeks
  ending 10-04 … 10-25) rather than on any single week, and a reason to treat §7's levels as far
  softer than the CSV.
* **Softness.** Across r ∈ [0.87, 1.14] the implied case cohort spans roughly **712–1113** (deaths
  **307–499**), because M = Σ_k q_k r^(−k) is steeply decreasing in r; the Sunday-completion range
  adds a further −2.1% / +6.4% on cases and 0% / +5.7% on deaths. The CSV's fractions move by **≤0.006** over the same
  r band (§4.4). Read the count arithmetic alongside the count-forecast and turning-point outputs.

---

## 8. Recoverable delay vs permanent undercount — keep these separate

Everything above is **recoverable backfill**: cases and deaths that *will* be reported, just not yet.
It is a different quantity from the **permanent undercount** (events never captured at all), which
is estimated by the separate underreporting task. The bridge is `still_unreported_fraction` at
**+4**:

| | still_unreported_+4 | = permanent (imported) | + pipeline beyond +4 |
|---|---|---|---|
| DRC cases | **0.487** | 0.456 | **0.031** |
| DRC deaths | **0.345** | 0.275 | **0.069** |

The permanent column is **not estimated here** — it is `forecasts/underreporting/2026-10-27_full.csv`
imported so the two forecasts join up (§4.2). In both cases `still_+4 > permanent`, as it must be:
the residual at four weeks is the permanent loss *plus* whatever is still in the pipeline. Because
the import is same-date and same-anchor, the bridge is **exact** this run up to the right-skew of
the Beta draws.

**Reading the change since last week.** On **cases**, `still_+4` rose 0.484 → **0.487**: the
pipeline-beyond-+4 term this model owns was essentially flat at 0.030 → **0.031**, and the permanent
column rose 0.454 → 0.456. On **deaths**, `still_+4` is **unchanged at 0.345**, but that is a
coincidence of two offsetting moves: the pipeline term this model owns rose 0.062 → **0.069**
(+11%), and the imported permanent column fell 0.283 → **0.275**. §4.5b measures the two at +0.0069
and −0.0071.

Two consequences for anyone combining the outputs:

1. **Do not add the two files' numbers together.** `still_unreported_+4` already *contains* the
   permanent undercount. The marginal information this file adds is the **0.458 / 0.566** recoverable
   share and its weekly shape.
2. **On deaths this week, `still_+4` is the wrong place to look.** It is unchanged while the
   underlying model moved substantially; the change is visible in the recoverable share
   (0.555 → 0.566), in how slowly it arrives (79% → 76% within two weeks) and in the headline
   (0.917 → 0.928).

---

## 9. Scoring the 2026-10-20 forecast, and what changed as a result

No `prior_forecasts/` mount was provided, so the prior was read directly from
`forecasts/future_underreporting/2026-10-20_full.csv` and
`reasoning/2026-10-20_future-underreporting-full.md`.

**(a) What is checkable.** The occurrence-date completeness the prior forecast asserted is *not*
directly observable (§10.1) — the feed is a cumulative report-date counter. Six things are
checkable, and all six were checked by `late_reporting_evidence_2026-10-27.py` (its §9 block):

| prior claim | what has since happened | verdict |
|---|---|---|
| Its §7 arithmetic implied a report-date step for the week ending 2026-10-25 of ≈**481 cases / 219 deaths** (its flow 486/221 × r = 0.99) | Observed 412 / 239 over six days; completed at the central Sunday factor to **480.7 / 278.8** | **Cases: all but exact (−0.08%).** The best case-step prediction in this series. **Deaths: under-predicted by 27.4%** (278.8 vs 218.8). The case model is working; the death model missed an attribution episode it had no way to see coming — which is precisely why death `w_slow` rises rather than the death *level* being re-argued |
| It read the pending pool as **de-congesting** (7-day gauge 2.059 → 1.887, pool −3.8% while confirmations +5.0%) and cut μ₁ on both metrics | Measured like-for-like Mon–Sat with no imputed day on either side, the gauge goes 2.349 → **2.555**: pool **+15.2%**, confirmations **+5.9%**, and the stock set a **series maximum** (1130) | **The direction did not persist.** Its own uncertainty #3 said this was the honest alternative reading — "the whole sequence is one noisy series around ≈1.97 with no information in any single step" — and that is now the better description. **This run acts on it**: the gauge's *level* and *oscillation* are quoted alongside its direction, and μ₁ moves only +0.2 d |
| It cut death `w_slow` 0.415 → 0.392 because "both attribution brakes resumed improving" (resolved-outcome CFR −0.0037, unresolved share −0.0020) and the weekly d:c dipped to 0.455 | Resolved-outcome CFR **reversed** to +0.0011; the cumulative-CFR drift went **out of band** at +0.000678/day; the weekly d:c jumped to **0.580** | **Wrong, and the cut is more than given back.** The brakes it leaned on were one week of movement in signals that have since reversed. Death `w_slow` 0.392 → **0.435** |
| It judged the vintage step **clean** (0 restatements across 34 cells) and recorded a new event type, the 2026-10-03 **back-fill** | This week's step is also clean — **0 restatements across 51 cells and aggregates** — and this time there are **0 back-fills** either | **Confirmed, three weeks running.** The counter is not being restated at the leading edge. The retrospective ingest channel stays in the model as a floor, not as an active driver |
| Its uncertainty #4: 2026-10-07 / 10-08 "can now never be tested … only by the risk ageing out" | Still absent, **20 and 19 days** after the fact and two weeks after 2026-10-03 was recovered | **Confirmed.** The resolution loss is permanent. The risk is now ageing out of the 4-week detector window, so it is no longer an active brake, only a standing caveat |
| Its uncertainty #7: "nothing external corroborates 2026-10-18 (9552 / 4602) at this cutoff … the parser could regress" | The GitHub mirror has advanced to **2026-10-21**, so 10-17 and 10-18 are now **mirror-corroborated** | **Resolved, and the worry was unfounded.** But the same exposure has simply moved forward: **4 of 6 cohort-week days are parser-only**, and ECDC now disagrees with the parser-only anchor row by **10 deaths** (§1.3) |

**(b) What I changed because of it.**

* **I built the like-for-like Mon–Sat block and made it the primary comparison.** The 2026-10-13
  run's gauge error came from comparing a *completed* week against a complete one. With a 6/7 cohort
  week again, the obvious trap was to repeat it. Every week-on-week statement in §3 that matters —
  the gauge, the trend, the dispersion — is now computed Mon–Sat on both sides, with no imputed day
  anywhere.
* **I refused to pick a day-of-week regime, and said so.** The 2026-10-20 run promised a short-window
  refit. Carrying that out produced a **bimodal** factor (0.83–0.88 vs 1.41–1.50), so instead of
  choosing I set the central Sunday factor to 1.00 and published the range. The alternative —
  picking the recent two — would have raised the completed case flow by 6.4% on two observations.
* **I let a reversal in an indirectly identified signal move a parameter further than the original
  cut.** Last week's death cut rested on one week of movement in two brakes. Both reversed, *and* a
  third signal went outside the band it had held for the whole series. Death `w_slow` goes to 0.435,
  above where it was before last week's cut, because the evidence is now stronger in the opposite
  direction than it was for the cut.
* **I widened rather than narrowed when an observation was lost.** Last week's narrow case `w_slow`
  sd rested on a statistic (the weekend-merged CV) that simply cannot be computed when the cohort
  week has no Sunday. Losing the ability to measure something is a reason to widen, not a reason to
  carry the previous week's narrow value forward.
* **I priced the returned horizon-0 mixture explicitly and showed what happens if it resolves the
  other way** (§4.4), rather than burying it in the interval.
* **I record an external disagreement as a first-class item.** The ECDC/repo 10-death gap at the
  anchor is written down in §1.3, tested for materiality in §3.6, and resolved in favour of the
  repository per the data-discipline rule — rather than quietly harmonised.

**(c) Other material differences vs 2026-10-20:**

| quantity | 2026-10-20 | 2026-10-27 | driver |
|---|---|---|---|
| anchor / staleness | 2026-10-18 / 2 d | **2026-10-24 / 3 d** | 6 new sitrep-days |
| cohort observability | 7/7 flow, 7/7 resolvable | **6/7 and 6/7** | `anchor_date` < `current_week_ending` again |
| weekly flow, cases / deaths | 486 / 221, no completion | **412 / 239 over 6 d**, completed 480.7 / 278.8 | the Sunday is unobserved |
| like-for-like Mon–Sat flow | 389 / 180 | **412 / 239** | cases +5.9%, deaths **+32.8%** |
| weekly d:c | 0.455 | **0.580** (0.620 excl. 10-24) | the attribution episode |
| cumulative-CFR drift per day | −0.000207 | **+0.000678** | **first reading outside ±0.0006** |
| resolved-outcome CFR change | −0.0037 | **+0.0011** | reversal |
| unresolved-share change | −0.0020 | **−0.0051** | faster — the one brake |
| case CV, Mon–Sat like-for-like | 0.200 | **0.215** | slightly rougher |
| death CV, Mon–Sat like-for-like | 0.146 | **0.141** | smooth: not a dump |
| lumpy backfill measured | 0.0% at 4 and 8 wk; max ratio 1.426 / 1.323 | **0.0% at 4 and 8 wk**; max ratio **1.443 / 1.419** | detector still silent |
| congestion gauge (Mon–Sat) | 2.349 | **2.555**; stock series max 1130 | pool +15.2%, confirmations +5.9% |
| vintage step | 0 restatements / 34 cells, 1 back-fill | **0 / 51, 0 back-fills** | third clean week |
| sitrep re-issues | 0 (log 5, 15 d ago) | **0, third week running** (log 5, 22 d ago) | — |
| parser state | mirror 2 d behind; 10-17/10-18 parser-only | **mirror 3 d behind; 4 of 6 cohort days parser-only** | leading edge single-sourced again |
| external corroboration | ECDC 10-14, 10-17; UKHSA 10-11 — all exact | **ECDC 10-19, 10-20 exact; 10-24 cases exact, deaths differ by 10** | one disagreement recorded |
| r | 0.99 (0.86–1.13) | **1.00 (0.87–1.14)** | case views bracket 1.00 |
| cases w_slow / μ₁ | 0.172 / 7.6 | **0.178 / 7.8** | §4 |
| deaths w_slow / μ₁ | 0.392 / 5.4 | **0.435 / 5.6** | §4 |
| implied mean delay, cases / deaths | 10.4 / 11.3 d | **10.7 / 12.1 d** | deaths now 0.2 d **above** the 11.0–11.9 d band |
| horizon-0 cut | day 6, probability 1.00 | **day 6 w.p. 0.93, day 5 w.p. 0.07** | the closing sitrep is not in the feed |
| w_never, cases / deaths | 0.455 / 0.290 | **0.457 / 0.282** (md5 `f2784286…`) | same-anchor import |
| cases `unreported_this_week` | 0.952 (90% 0.910–0.976) | **0.956 (90% 0.914–0.980)** | params/r/cut +0.004, imported +0.000 |
| deaths `unreported_this_week` | 0.917 (90% 0.837–0.962) | **0.928 (90% 0.851–0.970)** | params +0.011, imported −0.001 |
| cases / deaths `still_+4` | 0.484 / 0.345 | **0.487 / 0.345** | deaths: two offsetting moves (§8) |
| recoverable share, cases / deaths | 0.457 / 0.555 (84% / 79% within 2 wk) | **0.458 / 0.566 (83% / 76%)** | a slower death pipeline |
| draws / seed | 400k / 20261020 | 400k / **20261027** | — |

---

## 10. Main uncertainties

1. **Still no reference-time reporting triangle.** The only triangle this repository contains is
   indexed by data **vintage**, not by onset or death date, and its development factors on the two
   metrics that matter are exactly 1.000 because the counter is cumulative (§3.8). So it
   simultaneously establishes the structural assumption and proves that the report-date series
   carries **no direct information about occurrence-date completeness**. The delay PMF can be
   *constrained*, never *estimated*. This remains the single largest source of uncertainty.
2. **The death move has a coherent opposite reading, and only a judgement separates them.** I read
   §3.6 as evidence that the slow retrospective pathway carries more weight than I thought
   (`w_slow` up). The alternative is that a death backlog is being **cleared**, which would mean the
   pipeline ahead is *faster*, not slower, and would argue for cutting `w_slow` instead. The reason I
   went the way I did is that a backlog being cleared in week W is a statement about deaths that
   occurred in weeks W−2, W−3 — observing it tells you the tail is real and long, and the week-W
   cohort will travel the same route. But this is an inference, not a measurement. A reader who takes
   the clearing view should hold death `w_slow` at 0.392, which subtracts about **0.005** from the
   death headline and about **0.011** from the recoverable share (scaling §4.5a). **Nothing in the
   permitted evidence can distinguish the two**: that would need deaths indexed by date of death.
3. **The congestion gauge oscillates, and I have now been wrong about it twice in a row.** Mon–Sat:
   1.944 → 2.568 → 2.349 → 2.555, about ≈2.35 with no trend. I read a rise as a trend two runs ago
   (artefact), a fall as de-congestion last run (did not persist), and I am now reading a rise again.
   The honest alternative is that the whole sequence is noise. A reader who takes that view should
   hold μ₁ at 7.6 / 5.4, which subtracts **0.002 / 0.003** from the headlines (§4.5a). The
   countervailing fact that keeps me from dismissing it entirely is the **level**: the stock set a
   series maximum and every cohort-week reading is above the whole previous week's range.
4. **The horizon-0 cut is unobserved again, and it is the biggest single fact at stake.** The
   certain-day-6 to certain-day-5 span is **0.0199 (cases) / 0.0297 (deaths)** — larger than this
   week's entire parameter revision on cases. I put 0.93 on the Sunday sitrep existing, on sixteen
   consecutive daily reports and two confirmed Sundays, but it is a probability, not an observation.
5. **The anchor row is parser-only and externally contradicted by 10 deaths.** 4 of the 6
   cohort-week days rest on the direct INSP parser; the GitHub mirror stops at 2026-10-21. ECDC
   reports 4 851 deaths at 2026-10-24 against the repository's 4 841, while matching the case count
   exactly. I used the repository value as the data-discipline rule requires and showed in §3.6 that
   the death signal survives every version of the disputed value, but I cannot say which is right,
   and I cannot rule out that the discrepancy extends to 10-22 or 10-23 as well (the mirror does not
   reach them).
6. **The Sunday completion is bimodal and I declined to resolve it.** The factor is 0.83–0.88 on two
   Sundays and 1.41–1.50 on the next two; I used 1.00. This does not touch the CSV, but it moves
   §7's case cohort by about −2% to +6% and it is the reason the four trend views disagree.
7. **Dispersion is not the same as lateness.** A report-date variance statistic bounds the
   variability of the daily reporting process and is strictly silent on its mean. Everything
   `w_slow` does rests on batchiness in *publication*, which is only a proxy for batchiness in
   *ascertainment* — and this week the death signal is explicitly **not** batchy, so `w_slow` is
   being moved by a *ratio* argument (§3.6) rather than by the dispersion statistic it was
   originally calibrated against.
8. **Most of `still_+4` is another model's number** — ~0.46 of the case cohort and ~0.28 of the
   death cohort (§4.2, §8). On deaths it moved almost exactly opposite to this model's own change,
   so the published `still_+4` conceals rather than reveals what happened. The import is same-date
   and same-anchor so there is no staleness caveat, yet the two estimates were produced concurrently
   and neither saw the other's output; if that file is revised after this run, this file's `still_+4`
   should be read as conditional on the version named by md5 in §4.2.
9. **What the permitted evidence does not let me assess at all.**
   (i) **Onset-to-report gaps directly** — there is no line list and no onset-date series anywhere in
   the repository, so the whole delay *shape* is literature-constrained rather than measured. In
   particular I cannot measure the *date of death* distribution, which is exactly what §3.6's
   argument would need to be decisive.
   (ii) **Sub-national heterogeneity** — WHO states plainly that "the aggregate national trend
   conceals substantial variation … across affected provinces and health zones", and ECDC records
   Ituri alone at 7 003 cases / 3 242 deaths across 28 of 36 health zones out of eight affected
   provinces. Newly affected peripheral zones almost certainly have much longer delays, but the
   repository holds only national aggregates, so this file forecasts a single national mixture and
   cannot decompose it. In particular I cannot test whether the death-attribution episode is a
   national phenomenon or one province's data-cleaning exercise.
   (iii) **Testing scale-up** — `national_suspected_cases_under_investigation`, the only gauge of
   testing volume, has been dead for **81 days**, so the confounder that would both accelerate
   catch-up *and* surface older backlog is entirely unobservable. It bears directly on §10.3: a
   testing expansion would raise the isolation stock *and* the confirmation count together, and I
   cannot test how much of the 2.555 is that.
   (iv) **What the one re-issue changed** — the repository logs that N°140 was superseded but not
   what either version said.
   (v) **Why 10-07 / 10-08 failed to parse while 10-03 was recovered** — the metadata records the
   degenerate 4 / 2 values but not the cause.

---

## 11. Self-check

Run: `/usr/bin/python3.13 reasoning/code/late_reporting_selfcheck_2026-10-27.py` — **20/20 checks
pass** (exit 0).

* header byte-identical to the required schema; **18 data rows**; `country` = DRC only;
  `forecast_date` = 2026-10-27 on every row
* `anchor_date` = **2026-10-24** and `current_week_ending` = **2026-10-25** re-derived from
  `data/processed/DRC_numerical_data_daily.csv`, not taken from the CSV, and matched against it
* `horizon_week_ending` = `current_week_ending` + 7k on every row, and the +1..+4 values are the four
  Sundays strictly after forecast_date (2026-11-01 / 11-08 / 11-15 / 11-22); the 2 × (1 + 4 + 4) grid
  is exactly complete
* every fraction ∈ [0, 1] and printed to exactly 3 dp
* `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all 18 rows
* `still_unreported` non-increasing in k, and ≤ `unreported_this_week`, **at every one of the 19
  quantile levels** (guaranteed pathwise by construction, verified numerically)
* median coherence: |Σ late(+1..+4) + still_+4 − unreported| = **0.012** (cases) / **0.017**
  (deaths), and the worst per-horizon `still_+k = unreported − Σ_{j≤k} late_+j` gap is **0.012** /
  **0.017** — within the 0.025 tolerance, with the exact arithmetic of the gap given in §4.3
* every current-outbreak figure traces to `data/processed/` or `forecasts/`; every web input is
  cited with a URL and a retrieval or publication date in §1.2–1.3, and every one was published at
  or before the 2026-10-27T00:00Z cutoff. The one web/repo disagreement (ECDC 4 851 vs repo 4 841
  deaths at 2026-10-24) is recorded in §1.3 and resolved in favour of the repository.
