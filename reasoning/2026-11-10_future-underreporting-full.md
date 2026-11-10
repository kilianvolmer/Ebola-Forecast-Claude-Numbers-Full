# Reporting-delay / backfill nowcast — 2026 Bundibugyo EVD outbreak (DRC)

**forecast_date:** 2026-11-10
**information cutoff:** 2026-11-10T00:00Z
**current_week_ending:** 2026-11-08 (the latest Sunday on or before forecast_date; cohort week Mon 2026-11-02 → Sun 2026-11-08)
**anchor_date:** 2026-11-07 — cumulative confirmed **10920 cases / 5323 deaths** (INSP sitrep N°177)
**Output CSV:** `forecasts/future_underreporting/2026-11-10_full.csv` — **18 rows, DRC only** (md5 `650c77faff50bb0b4889ab5fbddcb703`)
**Prior run:** `forecasts/future_underreporting/2026-11-03_full.csv` / `reasoning/2026-11-03_future-underreporting-full.md` — scored in §9, used as a prior, not copied. No `prior_forecasts/` mount was provided, so the in-repo prior rounds were read directly.

> **What this is.** A nowcast of *recoverable* reporting delay for the **most recent reporting
> week's occurrence cohort**: of the cases (by symptom-onset date) and deaths (by date of death)
> occurring in **2026-11-02 → 2026-11-08** *that will eventually be reported as confirmed*, what
> fraction was **not** reported by the end of that week, and how that missing mass arrives as
> **late reports** over the four following weeks. It is **not** a four-week count forecast, and it
> **excludes** never-reported cases and deaths — those are the separate underreporting task, whose
> output is imported here as a single parameter and bridged in §8.

**Headline — a week in which the last run's one confident *resolution* was refuted and its two
biggest *worries* were resolved in its favour.** The 2026-11-03 run declared the bimodal Sunday
factor settled ("three consecutive observations of the new regime beat a regime last seen four
weeks ago") and moved its central factor to 1.40 / 1.32. The very next Sunday printed **0.958 /
0.639**, and the week it was completing is now observed at **472 / 239** against its completed
estimate of 502.0 / 263.5 — **+6.4% / +10.3% too high**. Against that, the two things that run
flagged as live risks both resolved its way:

* **the 2026-10-30 "possible dump" was not a dump.** Last run recorded that cell as blank after the
  parser returned deaths 5372 (non-monotone) and warned that, if substantiated, it would be a
  **+346 single-day death step** and "a clear dump flag". The GitHub mirror has since supplied
  **5058** and the pipeline retained it. The realised path is **10-29 → 10-30 → 10-31 = +32 / +45**:
  ordinary. Using the blank was correct, and a month-old uncertainty closes in the direction of a
  *less* batchy feed;
* **its horizon-0 bet resolved correctly for the second week running.** It put P = 0.96 on sitrep
  N°171 dated 2026-11-01 existing; the series now carries 2026-11-01 at **10532 / 5126**, and both
  **UKHSA week 44** and **ECDC's 3 Nov update** independently report that exact pair "as of 1
  November 2026". Four consecutive Sundays are now confirmed published and ingested.

The death-attribution episode decayed for a **third** week: the Mon–Sat death:case ratio falls
0.580 → 0.531 → **0.508**, against a pre-episode band of 0.455–0.503. The one signal that had *not*
retraced last week now has. And one new feed event cuts the other way: **the whole 2026-11-02 row
is absent from the series**, although sitrep numbering (N°170 = 10-31 … N°177 = 11-07, unbroken)
proves N°172 dated 2026-11-02 was published.

Net: **cases 0.954 → 0.954** (unchanged to three decimals; this model's own revision is −0.0007 and
the imported permanent-undercount median moving 0.440 → 0.448 puts +0.0007 back), **deaths 0.925 →
0.923**, almost all of it this model's own `w_slow` cut (§4.5).

---

## 1. Sources

### 1.1 Current-outbreak data — repository only

Every current-outbreak figure in this file traces to a file under `data/processed/` or
`forecasts/`. No current-outbreak count was taken from the web; the ECDC and UKHSA figures in §1.3
are corroborations of the in-repo series, never inputs.

| File | What is used |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC daily cumulative confirmed cases / deaths / recovered / suspected-in-isolation, **2026-05-14 → 2026-11-07 (169 rows**, 6 more than the 2026-11-03 run). The cohort week is bounded on the left by **2026-11-01 (cases 10060→**10532**, deaths 5126)** and runs to **2026-11-07 = 10920 / 5323**, i.e. **6 of 7 days of flow**. **There is no row at all for 2026-11-02**, and none yet for 2026-11-08. Both metrics therefore resolve into **4 single-day** increments plus **one merged 2-day block** (cases +136, deaths +72 over 11-02 and 11-03). 2026-10-07 / 10-08 still carry `recovered` and `isolation` but **no** confirmed value |
| `data/processed/DRC_numerical_data_daily_metadata.json` | `github` block: the mirror now reaches **2026-11-06** on the four live columns — **1 day** behind the anchor, so **4 of the 5 ingested cohort-week days (11-03 … 11-06) are mirror-corroborated** and only the anchor row 11-07 is parser-only. `insp_fallback`: the direct scrape of **N°177 = 2026-11-07**, `https://insp.cd/sitrep-n177-mve-bdbv-07-11-2026/` (pdf `…/SitRep_MVE_RDC_N177_07-11-2026_final_corrige.pdf`), returning cases **10920**, deaths **5323**, recovered **2940**, isolation **1010**. `insp_gap_fallbacks`: now **23** entries (was 24) — N°169/N°170 have dropped out because the mirror now supplies them directly, and the only new entry is N°177. `github_parser_conflicts`: **11** entries, **two new** since the last run — **2026-10-30** (github deaths **5058** retained against parser 5372 — see the headline) and **2026-11-06** (github cases 10878 against parser 10879, a one-unit difference; recovered 2919 against 2935). `national_cumulative_suspected_cases` / `…_under_investigation` still stop at **2026-08-04**, `…_suspected_deaths` at **2026-07-11** |
| `data/processed/outdated_INSP_reports.csv` | Log of superseded INSP sitreps. **Still 5 entries — no new one, for a fifth consecutive week.** The most recent remains report_date 2026-10-01, N°140, `moved_at 2026-10-05`, i.e. **33 days** before the anchor |
| `forecasts/underreporting/2026-11-10_full.csv` | The dedicated **permanent-undercount** estimator's own 2026-11-10 output, imported verbatim as `w_never` (§4.2). It is **same-date and same-anchor (2026-11-07)**, so **no staleness widening applies**. DRC `underreporting_rate` medians **0.448** (cases) and **0.286** (deaths). It appeared in the tree *while this run was in progress* (five other forecasting agents run concurrently here); the version used has md5 `1ec965d6212f267ba7c65fd9fe5f4b4b` |
| `forecasts/underreporting/2026-11-03_full.csv` | The previous week's undercount output (md5 `cf5051ce2d0d13a64eeee0d8f16a6080`), used **only** in the week-on-week decomposition of §4.5b, to separate this model's own revision from the imported one |
| `forecasts/future_underreporting/2026-11-03_full.csv`, `reasoning/2026-11-03_future-underreporting-full.md` | The prior round. Its documented cells and aggregates are the earlier **vintage** for the revision check (§3.8), and its Sunday-factor resolution, horizon-0 bet, death `w_slow` cut, μ₁ hold and two standing uncertainties are scored in §9 |

Uganda is out of scope: the deliverable is **DRC only** (§6).

**Data quality.** Across all 169 rows: **0 monotonicity violations** on cumulative cases, deaths and
recoveries; **0 ordering violations** (no date has deaths > cases). Publication coverage over
2026-10-12 → 2026-11-07 is **26 of 27** calendar days on **both** metrics — the single gap is
2026-11-02. Feed staleness at forecast_date is **3 days**, as in each of the last three runs.

**Weekly totals are taken as differences of cumulative values at the week boundaries**, never as
sums of daily increments, so interior gaps never cost mass — only resolution. This is why the
missing 2026-11-02 row costs the dispersion statistic two days of resolution but costs the weekly
*flow* nothing.

### 1.2 Method and delay-shape literature (web, public, non-actionable)

Nowcasting / right-truncation method (carried from earlier runs in this series; a fresh search at
this cutoff surfaced nothing newer that bears on the parameters):

* **Tariq A, Yan P, Bleichrodt A, Chowell G (2025).** *Nowcast-It: A Practical Toolbox for Real-Time
  Adjustment of Reporting Delays in Epidemic Surveillance.* **Viruses** 17(12):1598,
  doi:10.3390/v17121598 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/>. "real-time reports
  of current disease burden often substantially underestimate the number of cases"; on **weekly
  Ebola data from the DRC** they tested delay windows *m* = 3, 6, 7, 8, 9, 11 and selected
  **m = 7 weeks**. This is the published warrant for letting the delay parameters move each run in
  either direction rather than holding a fixed PMF — which is what the death channel does again
  here, downward for a third week.
* **McGough SF, Johansson MA, Lipsitch M, Menzies NA (2020).** *Nowcasting by Bayesian Smoothing.*
  **PLoS Comput Biol** 16(4):e1007735 — the delay-probability vector β_d over a reporting triangle,
  with occurred-but-not-yet-reported estimated as N_t = Σ_d n_{t,d}. **This is the structure adopted
  in §4**, with β_d supplied from literature + in-repo calibration rather than learned from a
  reference-time triangle (§10.1).
* **Johnson KE, Tang ML, Tyszka E, et al.** *Baseline nowcasting methods for handling delays in
  epidemiological data.* **Wellcome Open Res** 10:614 (version 2, 2026),
  doi:10.12688/wellcomeopenres.25027.2 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC13005074/>.
  "Delays in epidemiological data present a challenge in public health surveillance, as they can
  create a misleading impression of declining trends in recent data. This bias is due to
  'right-truncation' of primary events." Its chain-ladder machinery is what §3.8 applies to the only
  triangle this repository contains. Re-checked at this cutoff: its software, the CRAN package
  `baselinenowcast` (version 0.2.0, published 2026-02-03,
  <https://cloud.r-project.org/web/packages/baselinenowcast/index.html>, retrieved 2026-11-10), is
  the same baseline approach and adds nothing new to the parameters here. **Its direct relevance
  this week is sharper than usual**: the only thing this repository offers that resembles an
  empirical delay distribution is the *report-date* cadence, and §3.1b is a clean demonstration that
  a three-point empirical pattern in a feed like this is not yet a distribution.
* **Charniga K, Park SW, Akhmetzhanov AR, et al. (2024).** *Best practices for estimating and
  reporting epidemiological delay distributions.* arXiv:2405.08841 — "delays are often right
  truncated when being estimated in real time"; and, the reason the within-week growth `r` is
  carried explicitly, "during a rapidly growing or declining outbreak, overrepresentation or
  underrepresentation, respectively, of recently infected cases in the data can lead to bias".
  This is the warrant for moving `r` to 0.98 this week rather than reading the same decline as
  congestion (§4).
* **Beesley LJ, Osthus D, Del Valle SY (2022).** *Addressing delayed case reporting in infectious
  disease forecast modeling.* **PLoS Comput Biol** 18:e1010115 — "forecasting models may often
  underestimate the current and future disease burden". Its counsel against chasing short runs of
  movement in an indirectly identified parameter is why μ₁ is **held** for a second week on a gauge
  whose move is entirely in its denominator (§4), and why the death `w_slow` cut is again
  **partial**.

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
**10.52 d (cases) / 11.62 d (deaths)** at central parameters (Monte-Carlo medians 10.48 / 11.59),
against 10.59 / 11.83 last run. The case mean is **0.5 d below** the bottom of the band; the death
mean stays **inside** it for a second week.

### 1.3 Public qualitative context on this outbreak (web) — no figures taken as inputs

* **ECDC, *Ebola disease outbreak in the Democratic Republic of the Congo and Uganda*,
  epidemiological update page, last updated 6 November 2026 16:10** —
  <https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda> (retrieved
  2026-11-10; last updated before the 2026-11-10T00:00Z cutoff). As of 5 November 2026 DRC has
  reported "**10 741** confirmed cases and **5 230** related deaths", from data **up until
  4 November**; **eight provinces** affected (Ituri, Nord-Kivu, Sud-Kivu, Tshopo, Haut-Uélé,
  Bas-Uélé, Sud Ubangi, Nord Ubangi). **At this retrieval the page carries no "under continuous
  review and harmonisation … counts may be revised" sentence** — it was present at the 2026-11-03
  retrieval and absent at the 2026-10-27 one. As in the 2026-10-27 run, I do **not** let the mere
  absence of that sentence loosen anything: §4 does not narrow the case `w_slow` sd on it.
* **ECDC, the dated-update index for the same event**,
  <https://www.ecdc.europa.eu/en/public-health-events/2026-EIP-00026> (retrieved 2026-11-10). Its
  DRC entries covering and bracketing the cohort week:

  | ECDC update | data up to | ECDC cases / deaths | in-repo series at that date | verdict |
  |---|---|---|---|---|
  | 3 Nov 2026 | 1 Nov | 10 532 / 5 126 | **10532 / 5126** | **exact, both metrics** |
  | 5 Nov 2026 | 3 Nov | 10 668 / 5 198 | **10668 / 5198** | **exact, both metrics** |
  | 6 Nov 2026 | 4 Nov | 10 741 / 5 230 | **10741 / 5230** | **exact, both metrics** |
  | 9 Nov 2026 | 7 Nov | 10 920 / 5 323 | **10920 / 5323** | **exact, both metrics — this is the anchor row** |

  Together with the three exact matches at 10-26 / 10-27 / 10-28 recorded last run, that is **seven
  consecutive exact ECDC corroborations on both metrics, zero disagreements**, and the newest of
  them lands on the **parser-only anchor row**, which is the row this series is always most exposed
  on. ECDC's own index has no entry for data up to 2 November, but its cadence is irregular (it also
  has no entry for data up to 29, 30 or 31 October), so that says nothing about whether a 2 November
  sitrep exists — the sitrep numbering does (§3.7). Per the data-discipline rule the repository
  remains the source of every figure used; the ECDC values are corroboration only.
* **UKHSA, *Outbreaks under monitoring: week 44 (week ending 1 November 2026)*, added 5 November
  2026** —
  <https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-44-week-ending-1-november-2026>
  (retrieved 2026-11-10; no week-45 edition exists at this cutoff). DRC **10 532 confirmed cases /
  5 126 confirmed deaths as of 1 November 2026** — an **exact match** to the in-repo series at
  2026-11-01, and therefore independent evidence that the Sunday 2026-11-01 sitrep (N°171) was
  published, which is the fact last run bet 0.96 on (§4.1, §9). The same page states the week's
  increment as "**confirmed cases rose by 472 and confirmed deaths by 239**" since the week 43
  report — **exactly** this file's cumulative-boundary difference for the week ending 2026-11-01
  (§3.1). That is the first time in this series that an external source has corroborated a *weekly
  increment* rather than a level, and it validates the differencing convention directly. The page
  also reports **67 health zones across 8 provinces**, with the newest affected zone **Yakoma in
  Nord Ubangi, bordering the Central African Republic**, and a **contact-tracing rate of 84.0%** —
  population-level surveillance indicators, used only as qualitative support for the structural
  death-channel floor and for §10.9ii.
* **WHO, Disease Outbreak News, *Ebola disease caused by Bundibugyo virus — Democratic Republic of
  the Congo*, 2026-DON618, published 25 September 2026** —
  <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618> (carried; re-checked
  2026-11-10 against the WHO outbreak situation page
  <https://www.who.int/emergencies/situations/ebola-outbreak---drc-2026>, which lists **no Disease
  Outbreak News item newer than DON618** at this cutoff, so it remains current). Verbatim, still
  load-bearing: "conflict, insecurity, displacement, and limited access to basic services continue
  to affect outbreak control"; these constraints "continue to hamper **surveillance, case finding,
  contact tracing** …"; "the aggregate national trend conceals substantial variation in transmission
  intensity across affected provinces and health zones". The situation page's overview at this
  retrieval describes a "humanitarian crisis and a remote and densely populated area, combined with
  insecurity", and says WHO is "strengthening surveillance, contact tracing".
* **WHO response material, noted but deliberately not opened.** The WHO situation page continues to
  link response guidance around the cohort week. As in every previous run I recorded only that WHO
  continues to issue such guidance — a population-level signal that the response is being reinforced
  — and **did not open, fetch or summarise any of it**, because case-investigation and
  contact-tracing guidance is operational implementation detail outside this task's safety boundary.
  **No parameter in this file derives from it.**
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
  death channel carries a heavier retrospective weight than the case channel in *any* week. It is
  the floor under death `w_slow`, and it is why this week's cut — the third in a row — still leaves
  the parameter above its pre-episode level. UKHSA week 44's 84.0% contact-tracing rate (against the
  >95% target) says the same thing two months later.

**Spillover is out of scope and set no parameter here.** Other countries enter this pipeline only
through the separate spillover forecast.

**Deliberately not used.** Searches at this cutoff again surfaced material mixing surveillance
context with operational biological and clinical content. Any such portion was skipped unopened;
nothing in this file rests on it, and no laboratory, diagnostic, sample-handling, clinical-care or
protocol detail appears anywhere in the parameters, the code or this write-up.

### 1.4 Scripts (in-repo, re-runnable)

| Script | What it does |
|---|---|
| `reasoning/code/late_reporting_evidence_2026-11-10.py` | All of §3 and §9: weekly totals by cumulative-boundary differencing, **like-for-like Mon–Sat blocks**, a `blocks()` helper that merges runs of absent values into multi-day blocks so the missing 2026-11-02 row costs resolution rather than mass, the Sunday-factor table, the four trend views, day-of-week factors, dispersion (including the **Wed–Sat sub-block** that is the only like-for-like window this week), the batch detector plus cohort-week maxima, the congestion gauge, the five death-attribution signals, cadence / parser / provenance / coverage / re-issue state, the vintage revision check against the 2026-11-03 write-up, and the scoring of the 2026-11-03 run. Writes `reasoning/code/_late_evidence_2026-11-10.json`. **Sets no parameter — it only measures.** |
| `reasoning/code/late_reporting_nowcast_2026-11-10.py` | §4–§8: the delay PMF, the 400 000-draw Monte Carlo, the published quantiles, the sensitivity and revision-attribution blocks, the week-on-week decomposition and the implied counts. **Writes `forecasts/future_underreporting/2026-11-10_full.csv`** and `reasoning/code/_late_params_2026-11-10.json`. Every judgement call is a named constant with its evidence in the comment beside it. |
| `reasoning/code/late_reporting_selfcheck_2026-11-10.py` | §11: re-derives the frame from the series and verifies every requirement in the task spec against the written CSV. Exit 0 iff all pass. |

Run order: evidence → nowcast → selfcheck (interpreter: `/usr/bin/python3.13`, with `numpy 2.5.3`
and `scipy 1.18.1`; note the bare `python3` on this image has no numpy). Seed **20261110**, 400 000
draws; re-running reproduces the CSV byte for byte (verified: md5
`650c77faff50bb0b4889ab5fbddcb703` before and after a second run) given the same
`forecasts/underreporting/2026-11-10_full.csv` (md5 `1ec965d6212f267ba7c65fd9fe5f4b4b`).

---

## 2. Frame

* **Country.** **DRC only.** Active transmission across **eight provinces** and, per UKHSA week 44,
  **67 health zones**.
* **forecast_date** = **2026-11-10** (a Tuesday); information cutoff **2026-11-10T00:00Z**.
* **anchor_date** = **2026-11-07**, the latest date on or before the cutoff on which the DRC series
  reports a cumulative confirmed value. **anchor** = cases **10920**, deaths **5323** (both from the
  same row, INSP N°177). The feed is **3 days** stale at forecast_date.
* **current_week_ending** = **2026-11-08**, the latest Sunday on or before forecast_date (verified
  in code: 2026-11-08 is a Sunday, 2026-11-10 is a Tuesday). The **cohort** is cases with symptom
  onset, and deaths with date of death, in **Mon 2026-11-02 → Sun 2026-11-08**, restricted to those
  that will eventually be reported as confirmed.
* **Observability.** `anchor_date` is **one day before** `current_week_ending`, as in each of the
  last three runs. The cumulative counter spans Sun 2026-11-01 → Sat 2026-11-07, so **6 of 7 days of
  flow** are observed by differencing (**388 cases / 197 deaths**) even though only **5 of 7 rows**
  are present. Both metrics resolve into 4 single-day increments plus one merged 2-day block,
  because there is no 2026-11-02 row. **The closing Sunday 2026-11-08 is unobserved**, so the
  horizon-0 data-cut day is again a mixture (§4.1) and the implied-count arithmetic needs a
  completion (§3.1b).
* **Horizon 0** is the last sitrep published *within* the cohort week — expected to be **N°178 dated
  2026-11-08**, which is not in the repository. §4.1 sets the cut day to **6 with probability 0.97**
  and **5 with probability 0.03**, with the evidence given there.
* **Occurrence definition.** Cases = date of symptom onset; deaths = date of death (McGough et al.
  2020). This is what makes horizon 0 large: a case with onset on Sun 2026-11-08 has essentially no
  chance of appearing in a report dated 2026-11-08.
* **Horizons.** +1 = **2026-11-15**, +2 = **2026-11-22**, +3 = **2026-11-29**, +4 = **2026-12-06** —
  verified as the first four Sundays strictly after forecast_date, equal to `current_week_ending`
  + 7k, and matching the run contract exactly.

---

## 3. Truncation and delay-shape evidence (arithmetic)

All of this section is produced by `late_reporting_evidence_2026-11-10.py`; the figures below are
its printed output.

### 3.1 Weekly report-date totals — cases down for the first time in four weeks

Mon–Sun weeks labelled by their ending Sunday. Every total is a difference of **cumulative** values
at the week boundaries, so interior missing cells never drop a day.

| week ending | new confirmed cases | new confirmed deaths | d:c | days of flow | isolation mean (n) | 7-day gauge |
|---|---|---|---|---|---|---|
| 2026-08-16 | 640 | 367 | 0.573 | 7 | 703.9 (7) | 1.100 |
| 2026-08-23 | 563 | 302 | 0.536 | 7 | 791.1 (7) | 1.405 |
| 2026-08-30 | 516 | 270 | 0.523 | 7 | 789.9 (7) | 1.531 |
| 2026-09-06 | 586 | 276 | 0.471 | 7 | 813.4 (7) | 1.388 |
| 2026-09-13 | 572 | 284 | 0.497 | 7 | 855.6 (7) | 1.496 |
| 2026-09-20 | 475 | 222 | 0.467 | 7 | 902.7 (7) | 1.900 |
| 2026-09-27 | 383 | 192 | 0.501 | 7 | 840.4 (7) | 2.194 |
| 2026-10-04 | 487 | 224 | 0.460 | 7 | 841.0 (7) | 1.727 |
| 2026-10-11 | 463 | 233 | 0.503 | 7 | 953.1 (7) | 2.059 |
| 2026-10-18 | 486 | 221 | 0.455 | 7 | 917.1 (7) | 1.887 |
| 2026-10-25 | 508 | 285 | 0.561 | 7 | 1052.8 (6) | 2.073 |
| **2026-11-01** | **472** | **239** | **0.506** | **7** (now complete) | **1004.4 (7)** | **2.128** |
| **2026-11-08** | **388** | **197** | **0.508** | **6** | **1025.6 (5)** | — (partial) |

**The week ending 2026-11-01 is the scoring line.** The 2026-11-03 run observed it as 407 / 216 over
six days and *completed* it to **502.0 / 263.5**. It is now complete and observed at **472 / 239**
— the run overshot by **+6.4% / +10.3%** (§9). UKHSA week 44 states the same increment independently
("confirmed cases rose by 472 and confirmed deaths by 239").

Because the cohort week is 6/7 again, **the headline comparison in this file is the like-for-like
Mon–Sat block**, which uses no imputed day on either side:

| week ending | Mon–Sat cases | Mon–Sat deaths | d:c | Mon–Sat isolation mean (n) | **Mon–Sat gauge** |
|---|---|---|---|---|---|
| 2026-10-04 | 428 | 190 | 0.444 | 831.83 (6) | **1.944** |
| 2026-10-11 | 375 | 188 | 0.501 | 962.83 (6) | **2.568** |
| 2026-10-18 | 389 | 180 | 0.463 | 913.83 (6) | **2.349** |
| 2026-10-25 | 412 | 239 | 0.580 | 1052.83 (6) | **2.555** |
| 2026-11-01 | 407 | 216 | 0.531 | 1011.67 (6) | **2.486** |
| **2026-11-08** | **388** | **197** | **0.508** | **1025.60 (5)** | **2.643** |

Cohort-week increments:

| date | dow | cases | deaths | isolation | recovered |
|---|---|---|---|---|---|
| 2026-11-02 | Mon | ⎱ **no row at all** | ⎱ | — | — |
| 2026-11-03 | Tue | +136 over 11-02+11-03 | +72 over 11-02+11-03 | 1056 | 2881 |
| 2026-11-04 | Wed | +73 | +32 | 1026 | 2888 |
| 2026-11-05 | Thu | +62 | +37 | 1020 | 2912 |
| 2026-11-06 | Fri | +75 | +35 | 1016 | 2919 |
| 2026-11-07 | Sat | +42 | +21 | 1010 | 2940 |
| **6-day total** | | **388** | **197** | mean **1025.6** (n=5) | |

Case flow is **down for the first time in four weeks**: 388 / 6 = **64.7 per day** against
407 / 6 = **67.8** (Mon–Sat, like for like), **−4.7%**. Death flow is down **−8.8%**: 197 / 6 =
**32.8 per day** against 216 / 6 = **36.0**.

### 3.1b Completing the missing Sunday — the "resolution" of last week has been refuted

The CSV carries **fractions** and does not depend on this; the completion enters only the
implied-count arithmetic (§7) and the trend views below. The 2026-11-03 run declared the bimodal
Sunday factor resolved. The next observation refuted it:

| Sunday | cases increment | ÷ Mon–Sat mean | deaths increment | ÷ Mon–Sat mean |
|---|---|---|---|---|
| 2026-09-27 | +49 | 0.880 | +23 | 0.817 |
| 2026-10-04 | +59 | 0.827 | +34 | 1.074 |
| 2026-10-11 | +88 | 1.408 | +45 | 1.436 |
| 2026-10-18 | +97 | 1.496 | +41 | 1.367 |
| 2026-10-25 | +96 | 1.398 | +46 | 1.155 |
| **2026-11-01** | **+65** | **0.958** | **+23** | **0.639** |

Cases: six readings, mean **1.161**, sd **0.304**, range **0.827–1.496**. Deaths: mean **1.081**,
sd **0.309**, range **0.639–1.436**. The deaths reading 0.639 is the lowest ever recorded on this
statistic. **There is no regime; there is an oscillation with a mean a little above 1.** The
three-point "tight, stable regime" (sd 0.054) that justified last week's 1.40 was a small-sample
artefact, exactly the failure mode Johnson et al. warn about when an empirical delay/cadence pattern
is read off a short window.

**Central factors: the six-observation means shrunk 25% toward 1.0 — cases 1.12, deaths 1.06** —
with the carried range **0.70–1.50** covering the whole observed span on both metrics.

| | low (0.70) | **central (1.12 / 1.06)** | high (1.50) |
|---|---|---|---|
| completed cases | 433.3 | **460.4** | 485.0 |
| completed deaths | 220.0 | **231.8** | 246.3 |

### 3.1c Four views of the trend (parameter `r`)

| view | cases | deaths |
|---|---|---|
| one week, completed (460.4/472, 231.8/239) | **0.975** | 0.970 |
| like-for-like Mon–Sat (388/407, 197/216) | **0.953** | 0.912 |
| two weeks Mon–Sat (388/412, 197/239), per week | **0.970** | 0.908 |
| four weeks on the previous four (1926.4/1808, 976.8/871), per week | **1.016** | 1.029 |

The **case** views span **0.953–1.016** with mean **0.979**, and **three of the four sit below
1.00** (the exception is the four-week view, which is dominated by the 10-25 spike week). Last run
held `r` at 1.00 on a 0.988–1.023 bracket; this week the bracket has moved down, so **`r` moves
1.00 → 0.98** (90% 0.85–1.12). The **death** views straddle 1.0 (0.908–1.029); as in every earlier
run `r` is shared and case-led, because reading the death report-date moves as occurrence growth
would double-count the same observation against `w_slow`. §4.4 shows the whole plausible `r` band is
worth **0.004 (cases) / 0.006 (deaths)** on the headline.

### 3.2 Day-of-week — the inverted cadence persists but has softened

| | Mon | Tue | Wed | Thu | Fri | Sat | Sun |
|---|---|---|---|---|---|---|---|
| **cases**, 8 weeks ending ≤ 2026-10-04 | 0.933 | 0.955 | 1.116 | 0.983 | 1.046 | **1.113** | **0.854** |
| **cases**, the four weeks ending 10-11 … 11-01 | 1.165 | 0.891 | 0.993 | 0.956 | 0.909 | **0.858** | **1.228** |
| **deaths**, 8 weeks ending ≤ 2026-10-04 | 1.040 | 0.977 | 0.952 | 0.920 | 1.028 | **1.083** | **1.000** |
| **deaths**, the four weeks ending 10-11 … 11-01 | 1.067 | 0.975 | 1.031 | 0.915 | 0.964 | **1.014** | **1.034** |

Adding the week ending 11-01 pulls the recent case Sunday factor from 1.360 to **1.228** and the
recent death Sunday factor from 1.214 to **1.034** — i.e. the inversion is weaker than the
three-week window suggested, which is the same message as §3.1b. The Saturday case sequence remains
unusable as a tie-break: 102 (10-03), 64 (10-10), 40 (10-17), 88 (10-24), 53 (10-31), **42 (11-07)**.
The cohort week's Saturday is the second-lowest of the six, which is what makes the Wed–Sat
dispersion statistic rise in §3.3.

### 3.3 Dispersion — up on both metrics, but measured on four points again

Raw CV of resolvable **single-day** increments:

| week ending | cases n | raw CV | deaths n | raw CV |
|---|---|---|---|---|
| 2026-08-16 | 7 | 0.248 | 7 | 0.215 |
| 2026-08-23 | 7 | 0.180 | 7 | 0.162 |
| 2026-08-30 | 7 | 0.187 | 7 | 0.159 |
| 2026-09-06 | 7 | 0.117 | 7 | 0.295 |
| 2026-09-13 | 7 | 0.167 | 7 | 0.110 |
| 2026-09-20 | 7 | 0.151 | 7 | 0.150 |
| 2026-09-27 | 7 | 0.261 | 7 | 0.397 |
| 2026-10-04 | 7 | 0.245 | 7 | 0.153 |
| 2026-10-11 | 4 | 0.181 | 4 | 0.332 |
| 2026-10-18 | 7 | 0.245 | 7 | 0.183 |
| 2026-10-25 | 7 | 0.234 | 7 | 0.138 |
| **2026-11-01** | **7** | **0.185** | **7** | **0.208** |
| **2026-11-08** | **4** | **0.240** | **4** | **0.228** |

8-week medians (weeks ending ≤ 2026-10-04): cases **0.183**, deaths **0.160**. Note that the week
ending 11-01, now fully resolvable, comes in at **0.185** on cases — essentially the 8-week median,
and a *reassuring* reading of the week the prior run could only see six days of.

**The like-for-like comparison** this week is the **Wed–Sat** sub-block, because that is the only
window both weeks resolve into single days (the cohort week's Mon and Tue are merged):

| week ending | cases Wed–Sat | CV | deaths Wed–Sat | CV |
|---|---|---|---|---|
| 2026-10-04 | 76 76 66 102 | 0.193 | 36 24 38 34 | 0.188 |
| 2026-10-18 | 65 71 67 40 | 0.231 | 37 32 26 25 | 0.187 |
| 2026-10-25 | 61 51 60 88 | 0.246 | 40 30 46 38 | 0.172 |
| 2026-11-01 | 81 77 63 53 | 0.188 | 32 34 32 45 | 0.174 |
| **2026-11-08** | **73 62 75 42** | **0.240** | **32 37 35 21** | **0.228** |

**Read it this way.** On **cases**, Wed–Sat dispersion rose 0.188 → **0.240**, the second-highest of
the five testable blocks (0.193 / 0.231 / 0.246 / 0.188 / 0.240). On **deaths** it rose 0.174 →
**0.228**, the **highest** of the five. Both rises are driven by one low Saturday (42 cases, 21
deaths), which §3.2 shows is a recurring and unmodellable feature of this feed rather than evidence
about ascertainment. Taken at face value these are upward nudges to `w_slow`; taken with §3.2 they
are mostly a reason to **widen**, not to raise the mean. The standing caution still applies: a
*report-date* dispersion statistic bounds the **variance** of the daily reporting process, not its
**mean** (§10.7).

The merged blocks are unremarkable when averaged: cases **+136 over 2 days = 68.0/day** against a
trailing 7-day median of 65.0 (ratio 1.046); deaths **+72 = 36.0/day** against 32.0 (ratio 1.125).

### 3.4 Lumpy backfill — still zero, and the cohort maxima are the weakest in the series

Detector: a genuine one-day increment above **2.0× the trailing 7-day median** *and* at least **30
events above it**.

* 4 weeks ending 2026-11-07: cases **0 / 1806 = 0.0%**; deaths **0 / 915 = 0.0%**
* 8 weeks ending 2026-11-07: cases **0 / 3398 = 0.0%**; deaths **0 / 1666 = 0.0%**
* Last flagged dump on either metric: **2026-07-22 — 108 days before the anchor**

Cohort-week maxima:

| metric | largest cohort-week single day | increment | trailing 7-day median | ratio | excess | verdict |
|---|---|---|---|---|---|---|
| cases | Fri 2026-11-06 | **+75** | 65.0 | **1.154** | +10.0 | no flag |
| deaths | Thu 2026-11-05 | **+37** | 32.0 | **1.156** | +5.0 | no flag |

The case ratio **1.154** is the **weakest cohort-week maximum in this series** (1.209 last run, 1.443
the run before, 1.426 before that). Three standing cautions, all still applied as brakes. (i) These
figures remain **lower bounds** on the late share: only *lumpy* backfill shows up in a report-date
series, and diffuse late reports are indistinguishable from on-time ones — the death-attribution
episode of §3.6 is exactly such a diffuse pathway and the detector is blind to it by construction.
(ii) The detector is at n = 4 on each metric, less powerful than a full week. (iii) The merged
11-02/11-03 block cannot be tested as a single day at all.

### 3.5 The congestion gauge — up 6.3%, but the move is entirely in the denominator

`national_suspected_cases_under_investigation` has had **no value since 2026-08-04** (13393) — now
**95 days** stale. The largest pipeline gauge remains unreadable, and with it the testing-scale-up
confounder (§10.9iii).

`national_suspected_cases_in_isolation` is readable on every day of the cohort week that has a row.

* **Like-for-like Mon–Sat path: 1.944 → 2.568 → 2.349 → 2.555 → 2.486 → 2.643.** This is the highest
  reading on this measure. Week on week the gauge is **+6.3%**.
* **But decompose it.** On the **Tue–Sat window that is complete on both sides** (the cohort week has
  no Monday row), the pending pool moves 1014.2 → **1025.6**, i.e. **+1.1%**. Confirmations move
  407 → 388, i.e. **−4.7%**. A flat pool with falling confirmations is what a **declining epidemic**
  looks like, and this run already prices that decline as **r = 0.98** (§3.1c). Lengthening μ₁ as
  well would charge the same observation twice. **This is the reason μ₁ is held** (§4).
* **The level is unchanged and still high.** Cohort-week readings 1056 / 1026 / 1020 / 1016 / 1010
  against the previous week's 999 / 936 / 1052 / 1101 / 1002 / 980 — overlapping ranges, and the
  cohort week's are notably *less* dispersed. The series maximum (1130, 2026-10-22) stands. The five
  Mon–Sat readings from 10-11 onward average **2.52**.
* **The gauge still has no trend** beyond a slow drift in its level. 2.568 / 2.349 / 2.555 / 2.486 /
  2.643 oscillates about ≈2.52 with a range of ±6%. I have read this gauge wrong in **both**
  directions in this series. A 6.3% move that decomposes entirely into the denominator is not
  evidence for a congestion change, so **μ₁ is held for a second week**.

One observation does point the other way and is recorded rather than used: **recoveries per day fell
23.5 → 20.0 → 23.3 → 17.7** Mon–Sat, and the unresolved share of confirmed cases stopped falling
(−0.00384 → −0.00321 → **−0.00089**). Outcome ascertainment slowed this week. That is a *clinical
outcome* pipeline, not the case-confirmation pipeline μ₁ describes, so it does not move μ₁; it is
carried in §4 as a reason not to read the flat resolved-outcome CFR as a clean all-clear, and in
§10.3 as an uncertainty.

### 3.6 Death attribution — the last unretraced signal has now retraced

Five signals. Four have retraced (three for the second time), one is unchanged.

* **NOW RETRACED — the report-date death:case ratio**, the single signal that had *not* retraced
  last week. Mon–Sat: 0.444 / 0.501 / 0.463 / 0.580 / 0.531 → **0.508**, against a six-week
  pre-episode band of **0.455–0.503** (mean 0.481). The completed 7-day week ending 2026-11-01 came
  in at **0.506**, against 0.561 for the week ending 10-25. The **two-week pooled Mon–Sat ratio is
  0.519** (it was 0.556 last run), and the three-week pooled is 0.540. 0.508 is only **0.005** above
  the top of the pre-episode band.
* **Retraced — the cumulative apparent CFR drift is inside its band for a second and third
  reading.** Week-by-week drift per day: −0.000142, +0.000126, −0.000190, +0.000154, −0.000207,
  **+0.000572** (week to 10-25), **+0.000132** (week to 11-01), **+0.000125** (cohort week). *But*
  the sign is **positive for a fourth consecutive week**, after alternating in each of the five
  before — the signature of deaths still being attributed back onto older case cohorts, just slowly.
* **Flat — the resolved-outcome CFR.** deaths/(deaths+recovered): −0.00366 (wk to 10-18) → +0.00203
  (wk to 10-25) → **−0.00152** (wk to 11-01) → **+0.00023** (cohort week). No further deterioration,
  but no further improvement either.
* **AMBIGUOUS — recoveries slowed.** Mon–Sat recoveries per day 23.3 → **17.7**, and the unresolved
  share's decline all but stopped (−0.00321 → **−0.00089**). The flat resolved-outcome CFR above is
  therefore partly a *denominator* effect, which is a reason not to count it as a clean all-clear.
* **Unchanged — the structural floor.** 59% of confirmed Ebola deaths occur outside an ETU (CDC MMWR
  75(35)); UKHSA week 44 puts the contact-tracing rate at **84.0%**, against a >95% target (§1.3).

**Reading.** The diffuse retrospective death-attribution episode that ran at full intensity in the
week ending 10-25 has now decayed for **two consecutive weeks** on every signal, including the one
that held out last week. That justifies a **further partial give-back** of `w_slow` — larger than
last week's, because the evidential base is now three weeks of consistent decay rather than one week
of mixed signals — but not a full reversion to the pre-episode 0.392, because 0.508 is still above
the band, the three-week pooled ratio is 0.540, the CFR drift is positive for a fourth week, and
outcome ascertainment itself slowed.

### 3.7 Cadence, the parser, provenance and re-issues — a whole day lost, and a month-old scare closed

* **Publication coverage.** Over 2026-10-12 → 2026-11-07, **26 of 27** calendar days carry a usable
  confirmed value on **both** metrics; the single gap is 2026-11-02. Publication lag L (data cut
  before the nominal report date) kept at **U(0.5, 2.0) d**. With day 0 = Mon 2026-11-02 the cuts for
  k ≥ 1 are ≈ **11.75, 18.75, 25.75, 32.75**.
* **Sitrep numbering is daily and unbroken on every recorded point.** Metadata records N°150 =
  10-11, N°154 = 10-15, N°159 = 10-20, N°161 = 10-22, N°162 = 10-23, N°166 = 10-27, N°169 = 10-30,
  N°176 = 11-06, N°177 = 11-07 — every number matching its date offset from **N°148 = 2026-10-09**
  exactly. That implies **thirty consecutive daily reports**.
* ***** NEW EVENT — the whole 2026-11-02 row is absent.** N°170 = 2026-10-31 and N°176 = 2026-11-06
  leave no numbering gap, so **sitrep N°172 dated 2026-11-02 must exist**; it simply did not reach
  this repository through either channel (the mirror lacks it and no gap-fallback entry records an
  attempt). This is a **feed** failure, strictly larger than last week's single rejected cell: it
  costs both metrics two days of resolution. It does **not** cost mass, because the weekly flow is a
  cumulative-boundary difference (§1.1). And it does not, by itself, lower P(cut = day 6): horizon 0
  is defined on **publication**, which the numbering establishes, not on this repository's ingest.
* ***** RESOLVED — the 2026-10-30 death cell.** The 2026-11-03 run recorded this as blank after the
  parser returned cumulative confirmed deaths **5372**, non-monotone against 5026 on 10-29 and 5103
  on 10-31, and warned that, if substantiated, it would be "a +346 single-day death step — by far
  the largest in this series and a clear dump flag". The mirror has now supplied **5058** and
  `github_parser_conflicts` records it as retained against the parser's 5372. The realised path is
  **+32 (10-30) / +45 (10-31)** — entirely ordinary. **There was no dump.** This closes uncertainty
  #5 of the prior run in the direction of a *less* batchy feed, and it is one of the five readings
  behind this week's small case `w_slow` cut.
* **The mirror has caught up further.** It now reaches **2026-11-06**, **1 day** behind the anchor,
  so **4 of the 5 ingested cohort-week days (11-03 … 11-06) are mirror-corroborated** and only the
  anchor row 11-07 (N°177) is parser-only. Last run it was 2 of 6 parser-only; the run before, 4 of
  6.
* **One new conflict, and it is trivial.** `github_parser_conflicts` carries **11** entries. The only
  new one since 2026-10-31 (besides the 10-30 resolution) is **2026-11-06**: github cases 10878
  against parser 10879 — **one unit** — plus recovered 2919 against 2935. No material dispute over a
  confirmed count exists at this cutoff.
* **No new sitrep re-issue, for a fifth consecutive week.** `outdated_INSP_reports.csv` still carries
  **5** entries; the last, N°140 → N°141, was logged `moved_at 2026-10-05`, **33 days** before the
  anchor.
* **One cosmetic note.** The anchor sitrep's PDF is named `…N177_07-11-2026_final_corrige.pdf`
  ("corrected"). I record it and draw nothing from it: the repository has only the one value, ECDC's
  9 Nov update matches it exactly, and I cannot see what, if anything, was corrected.

### 3.8 The revision triangle — clean for a fifth week, with one genuine back-fill

Comparing the current file against every cumulative cell, weekly aggregate, isolation and recovered
reading documented in `reasoning/2026-11-03_future-underreporting-full.md`. **Nothing in the
comparison table is read back out of the current CSV**, so this is a genuine vintage step rather
than a tautology.

| check | result |
|---|---|
| cumulative confirmed **cases/deaths** at the 6 documented dates 2026-10-25 … 2026-10-31 (12 cells) | **all unchanged** |
| the eleven **weekly totals** documented for weeks ending 2026-08-16 … 2026-10-25 (22 values; each is a cumulative-boundary difference, so these test every week-boundary cell back to 2026-08-09 at once) | **all unchanged** |
| `isolation` at 10-19 … 10-31 (12 cells) and `recovered` at 10-26 … 10-31 (6 cells) | **all unchanged** |
| **restatements of any kind, across all 52 checked cells and aggregates** | **0** |
| **back-fills** (a cell at or before the prior anchor that was absent then and is present now) | **1 — 2026-10-30 deaths, now 5058 (§3.7)** |
| 2026-10-07 / 10-08 confirmed values | **still absent** — 31 and 30 days after the fact |
| **new absences** | **1 — the whole 2026-11-02 row (§3.7), a feed gap at a date whose sitrep demonstrably exists** |

(2026-11-01 and later are **new data beyond the prior anchor**, not back-fills, and the script labels
them that way.)

**Reading.** Five consecutive clean vintage steps is the strongest evidence in this file that the
*counter* is not being restated at the leading edge, and together with the 10-30 resolution it is
the main reason the case `w_slow` mean comes down again. Against it stand three facts that keep the
`w_slow` floor in place: the retrospective ingest channel is demonstrably **live** (10-30 was
back-filled this very week), the 10-07 / 10-08 resolution loss now looks **permanent** at a month
old, and a whole day was lost at the leading edge.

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
`r`. Every parameter is drawn — **400 000 Monte-Carlo draws, seed 20261110** — so the published
intervals are genuine delay uncertainty, not Poisson noise.

| | DRC cases | DRC deaths |
|---|---|---|
| μ₁ (median, 90%) | **7.8 d (5.8–10.6)** *held* | **5.6 d (3.3–8.4)** *held* |
| c₁ | 0.65 | 0.70 |
| μ₂ (median, 90%) | 24.0 d (15.0–36.0) *held* | 20.5 d (13.0–31.5) *held* |
| c₂ | 0.50 | 0.55 |
| **w_slow (mean, sd)** | **0.168 (0.086)** ← 0.172 (0.081) | **0.404 (0.128)** ← 0.418 (0.128) |
| w_never (mean, sd) — *imported, §4.2* | **0.448 (0.0960)** ← 0.440 (0.0979) | **0.286 (0.0982)** ← 0.282 (0.0967) |
| report availability | daily; horizon-0 cut day **6 w.p. 0.97, 5 w.p. 0.03**; lag U(0.5, 2.0) d | same |
| within-week growth r | **0.98 (0.85–1.12)** ← 1.00 (0.87–1.14) | same |
| **implied mean delay** | **10.52 d** (MC median 10.48, 90% 7.61–14.92) ← 10.59 | **11.62 d** (MC median 11.59, 90% 7.56–18.18) ← 11.83 |

**Where each move comes from — and where the deliberate non-moves come from.**

* **Cases, μ₁ HELD at 7.8 d (band 5.8–10.6 held), for a second week — and this time against a gauge
  that moved.** Like-for-like Mon–Sat the congestion gauge went 2.486 → **2.643** (+6.3%), its
  highest reading. But on the Tue–Sat window complete on both sides the pending pool moved only
  1014.2 → 1025.6 (**+1.1%**) while confirmations fell 407 → 388 (**−4.7%**). **The whole move is the
  denominator.** A falling confirmation count against a flat pool is what a declining epidemic looks
  like, and this run already reads that decline as `r` = 0.98; lengthening μ₁ as well would price the
  same observation twice. The *level* (five Mon–Sat readings from 10-11 averaging 2.52 against 1.944
  for the week ending 10-04) is already what 7.8 d encodes. Beesley et al. (2022) counsel against
  chasing short runs of movement in an indirectly identified parameter, and this gauge has been
  misread in both directions in this series.
* **Deaths, μ₁ HELD at 5.6 d.** The pending-pool gauge is shared between the metrics.
* **Cases, `w_slow` 0.172 → 0.168 (sd 0.081 → 0.086).** A small further cut on convergent external
  and structural evidence, with the sd given **back** to its 2026-10-27 level because this run's own
  measurement of the cohort week is weaker. Five readings point down:
  * the dump detector flags **0.0%** at 4 and 8 weeks; the last flagged dump is **108 days** old;
    and the cohort week's largest resolvable single day (+75, Fri 11-06) has ratio **1.154** /
    excess +10, the **weakest cohort maximum in this series**;
  * **the one event in the last month that could have been a dump has resolved against being one.**
    The 2026-10-30 death cell is now 5058 from the mirror, and the realised two-day path is +32 /
    +45. The prior run's warning about a hypothetical +346 step is retired (§3.7);
  * the vintage step is clean for a **fifth** consecutive week — **52** documented cells and
    aggregates, **0** restatements;
  * **no new sitrep re-issue for a fifth week** (log still 5, last moved 33 days before the anchor),
    and the one new github/parser conflict on a confirmed count differs by **one unit**;
  * **seven consecutive external exact corroborations on both metrics, zero disagreements** — ECDC
    at 10-26, 10-27, 10-28, 11-01, 11-03, 11-04 and 11-07, plus UKHSA at 11-01 — and the newest of
    them lands on the **parser-only anchor row**. UKHSA additionally corroborates the *weekly
    increment* 472 / 239 (§1.3).

  **Brakes (why only −0.004, and why the sd WIDENS back to 0.086):** the whole **2026-11-02 row** is
  absent, so the cohort week resolves into only 4 single-day increments plus a merged block; measured
  on the Wed–Sat block both weeks resolve, case dispersion **rose** 0.188 → 0.240; and, decisively
  for the sd, **the specific reason the 2026-11-03 run narrowed it (0.086 → 0.081) was that the
  Sat/Sun cadence "IS a stable estimable feature after all". The very next Sunday printed 0.958.**
  That narrowing was bought with a claim the data have now refuted, so it is given back in full.
  §4.5a measures the whole case move at **−0.0002** on the headline — it matters for the interval,
  not the median.
* **Deaths, `w_slow` 0.418 → 0.404 (sd 0.128 held) — a further give-back, ~54% of the 0.026 that
  still separated the parameter from its pre-episode 0.392.** The decisive change is that **the one
  signal that had not retraced last week now has**: the Mon–Sat death:case ratio 0.531 → **0.508**
  against a pre-episode band of 0.455–0.503, with the two-week pooled ratio falling 0.556 → **0.519**
  and the completed week ending 11-01 printing **0.506**. The cumulative-CFR drift is inside the
  ±0.0006/day band for a second and third reading (+0.000132, +0.000125) and the resolved-outcome
  CFR is flat (+0.00023).
  **Why the cut is again partial and the parameter stays above 0.392:**
  * 0.508 is still **above** the top of the pre-episode band, and the three-week pooled Mon–Sat ratio
    is **0.540**;
  * the cumulative-CFR drift is positive for a **fourth consecutive** week after alternating sign for
    five;
  * **outcome ascertainment itself slowed**: recoveries/day 23.3 → **17.7**, with the unresolved
    share's decline nearly stopping (−0.00089). The flat resolved-outcome CFR is therefore partly a
    denominator effect and is not a clean all-clear;
  * the structural floor is unchanged (59% of confirmed deaths outside an ETU; contact tracing at
    84.0% against a >95% target).

  **sd HELD at 0.128.** The evidential base for the decay is now three weeks, which argues for
  narrowing; but the cohort week again resolves only 4 of 6 death days (32, 37, 35, 21 → CV
  **0.228**, the **highest** of the five testable Wed–Sat blocks), and the two readings of the
  episode — a genuinely heavier retrospective tail versus a death backlog being **cleared** (which
  would imply a *faster* pipeline ahead) — remain inseparable on the permitted evidence. Those cancel.
* **r = 0.98 (90% 0.85–1.12).** Three of the four case views sit below 1.00 and the mean is 0.979
  (§3.1c). §4.4 shows the headline moves by ≤0.004 (cases) / 0.006 (deaths) across the whole band.

### 4.1 Report-availability grid — the horizon-0 mixture, now at 0.97

Day 0 = Mon 2026-11-02. INSP publishes daily. The report closing week +k has data cut
**6 + 7k − L**, L ~ U(0.5, 2.0) d, for k ≥ 1 ⇒ cuts ≈ 11.75, 18.75, 25.75, 32.75.

For **k = 0** the model must again place a probability, because `anchor_date` (2026-11-07) is one day
**before** `current_week_ending` (2026-11-08) and the report that closes the cohort week — expected
to be **N°178 dated 2026-11-08** — is not in the repository. Evidence that the cut is day 6:

* sitrep numbering is daily and unbroken on every recorded point from **N°148 (2026-10-09) to N°177
  (2026-11-07)** — thirty consecutive reports, every number matching its date offset exactly;
* **four consecutive Sundays are now confirmed published and in the feed**: N°150 (10-11), N°157
  (10-18), N°164 (10-25) and N°171 (11-01);
* decisively, **the last two runs made this exact bet (P = 0.93, then P = 0.96) and both resolved
  correctly.** The series now carries 2026-11-01 at 10532 / 5126, and **both UKHSA week 44 and
  ECDC's 3 Nov update independently report that pair "as of 1 November 2026"**.

**P(cut = day 6) = 0.97, P(cut = day 5) = 0.03**, up from 0.96/0.04. The residual does not shrink
further because the chain from "INSP published it" to "this repository holds it" broke again this
week — N°172 dated 2026-11-02 exists and the series has no row for it — and because the horizon-0
report is simply unobserved. (Horizon 0 is defined on publication rather than ingest, which is why
that event shrinks rather than grows the increase.) §4.4 prices the whole assumption: the gap between
a certain day-6 cut and a certain day-5 cut is **0.0205 (cases) / 0.0310 (deaths)**, and the
published 0.97/0.03 mixture sits **0.0006 / 0.0009** above the certain-day-6 column (it was 0.0008 /
0.0013 last run). Later horizons are not slipped — a one-day cadence hiccup is immaterial against a
7-day step.

### 4.2 `w_never` is imported, not fitted

Medians taken **verbatim** from `forecasts/underreporting/2026-11-10_full.csv`
(`quantity = underreporting_rate`): **DRC cases 0.448** (90% 0.277–0.593), **DRC deaths 0.286**
(90% 0.144–0.467). Normal-equivalent sd = (hi90 − lo90)/3.29 = **0.0960** and **0.0982**.

That file carries `forecast_date` 2026-11-10 and `anchor_date` **2026-11-07** — identical to this
run's anchor — so **no staleness widening is applied** (inflation ×1.000) and the §8 bridge is exact
up to the right-skew of the Beta draws. It appeared in the working tree *while this run was in
progress* (five other forecasting agents run concurrently here) — the first execution of the nowcast
script fell back to the 2026-11-03 file with a ×1.150 inflation, and the published run used the
same-date file; the version used is pinned by md5 `1ec965d6212f267ba7c65fd9fe5f4b4b`. The script
prefers a same-date file and falls back to the newest with a 1.15-per-week sd inflation if none
exists. Realised Monte-Carlo medians: **0.446 / 0.279**.

**Direction.** **Cases up 0.440 → 0.448**; deaths up slightly 0.282 → 0.286. On cases this almost
exactly offsets this model's own revision in the headline (§4.5b) and is the whole of the rise in
cases' `still_+4`. Neither is re-argued in this file; both are that estimator's own output on its own
evidence, and the two forecasts are produced concurrently without seeing each other.

### 4.3 Resulting weekly PMF and the mapping to the published quantities

q_j = P(an occurrence-week event is *first* reported in report-week j), at central parameters
(r = 0.98, before the w_never factor, with the horizon-0 cut at its mixture expectation):

| j (weeks after the occurrence week) | 0 | +1 | +2 | +3 | +4 | +5 |
|---|---|---|---|---|---|---|
| DRC **cases** q_j | **0.086** | 0.455 | 0.267 | 0.099 | 0.045 | 0.024 |
| *(2026-11-03 run)* | *0.084* | *0.453* | *0.267* | *0.100* | *0.046* | *0.024* |
| DRC **deaths** q_j | **0.112** | 0.415 | 0.211 | 0.116 | 0.070 | 0.039 |
| *(2026-11-03 run)* | *0.109* | *0.408* | *0.213* | *0.119* | *0.073* | *0.041* |

Both q₀ and both q₁ rise and both tails thin: the case tail q₃+q₄+q₅ falls **0.170 → 0.168** and the
death tail **0.233 → 0.225**. That is the shape a slightly faster pipeline produces — the same mass,
delivered a little sooner — and on cases the change is almost nil, as a held μ₁ and a 0.004 `w_slow`
cut should produce.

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
| DRC cases | 0.046 | 0.294 | 0.442 | 0.498 | 0.523 |
| DRC deaths | 0.077 | 0.370 | 0.525 | 0.608 | 0.657 |

*Sanity.* The central-parameter product q₀ × (1 − w_never) = 0.086 × 0.552 = **0.0475** for cases
against a realised median of 0.046; deaths 0.112 × 0.714 = **0.0800** against 0.077. Both
Monte-Carlo medians sit a little lower because the w_never Beta is right-skewed.

**Why the medians satisfy the identities only approximately.** Median(1 − C₀) = 1 − median(C₀) and
median(1 − C₄) = 1 − median(C₄) are exact, but the median of a sum of increments is not the sum of
their medians. For cases: median(C₄) − median(C₀) = 0.523 − 0.046 = **0.477**, whereas the four
published `late_report_fraction` medians sum to 0.246 + 0.144 + 0.053 + 0.023 = **0.466** — a gap of
**0.011**. For deaths: 0.657 − 0.077 = **0.580** against 0.288 + 0.148 + 0.079 + 0.046 = **0.561**, a
gap of **0.019**. Both are 1–2% of the headline and are the Jensen-type quantile gap the task
anticipates; the self-check tolerance is 0.025, and the realised worst per-horizon gap is 0.011 /
0.019.

### 4.4 Sensitivity of the headline

All variants share one RNG stream (seed 20261110 + 7), so their absolute level sits a little off the
published medians, which use the main run's stream; **the differences are the meaningful part.**

| | r = 0.85 | **r = 0.98** | r = 1.12 |
|---|---|---|---|
| cases `unreported_this_week` | 0.9519 | **0.9538** | 0.9557 |
| deaths `unreported_this_week` | 0.9195 | **0.9225** | 0.9254 |

| | cut = day 6, certain | **published: 0.97 / 0.03 mixture** | last run's 0.96 / 0.04 | cut = day 5, certain |
|---|---|---|---|---|
| cases `unreported_this_week` | 0.9532 | **0.9538** | 0.9541 | 0.9737 |
| deaths `unreported_this_week` | 0.9216 | **0.9225** | 0.9229 | 0.9526 |

The whole plausible r band is worth **0.0038 (cases) / 0.0059 (deaths)**. **The horizon-0 cut remains
the largest single unresolved *fact* in the forecast**, though it keeps shrinking: the
certain-day-6 to certain-day-5 span is **0.0205 / 0.0310**, and the published mixture now sits only
**0.0006 / 0.0009** above the day-6 column. If the Sunday 2026-11-08 sitrep turns out not to have
been published, the right headline is ≈0.974 (cases) / ≈0.953 (deaths), inside this run's published
90% interval on both metrics.

### 4.5 What this week's revision is worth, and how the week-on-week change splits

*(a) Attribution of the parameter revision* — `unreported_this_week`, common RNG stream:

| variant | cases | Δ vs published | deaths | Δ vs published |
|---|---|---|---|---|
| **published** (w_slow 0.168/0.404, μ₁ 7.8/5.6, r 0.98, 0.97/0.03 cut) | **0.9538** | — | **0.9225** | — |
| `w_slow` held at the 2026-11-03 values (0.172 / 0.418) | 0.9540 | **+0.0002** | 0.9244 | **+0.0018** |
| the 2026-11-03 parameters entirely | 0.9540 | **+0.0002** | 0.9244 | **+0.0018** |
| 2026-11-03 parameters **+ its r (1.00) + its 0.96/0.04 cut** | 0.9545 | **+0.0006** | 0.9251 | **+0.0025** |

The second and third rows coincide because **μ₁ did not move on either metric this week** — the only
parameter change this file makes to the mixture is to `w_slow`. So the whole of this run's own
revision is worth **−0.0006 (cases) / −0.0025 (deaths)**, split as: `w_slow` **−0.0002 / −0.0018**,
and r + the horizon-0 cut together **−0.0004 / −0.0007**.

*(b) Week-on-week decomposition*, three points on this run's machinery (common stream, seed + 11):

| | cases: unrep / still_+4 / recoverable | deaths: unrep / still_+4 / recoverable |
|---|---|---|
| 2026-11-03 params, r, cut + its own `w_never` | 0.9538 / 0.4699 / 0.4723 | 0.9245 / 0.3419 / 0.5649 |
| **new params / r / cut** + the 2026-11-03 `w_never` | 0.9531 / 0.4691 / 0.4723 | 0.9220 / 0.3397 / 0.5644 |
| new params / r / cut + **new (2026-11-10) `w_never`** | 0.9538 / 0.4769 / 0.4655 | 0.9225 / 0.3434 / 0.5610 |

The first row reproduces the 2026-11-03 published medians (0.954 / 0.470 / 0.472 and 0.925 / 0.341 /
0.565) to within 0.001, which validates that the only differences between the two runs are the
`w_slow` parameters, `r`, the horizon-0 cut and the imported `w_never`. Reading down the columns:

* **cases `unreported_this_week`**: parameters/r/cut **−0.0007**, imported `w_never` **+0.0007** →
  net **0.000**. **The two cancel exactly to three decimals**: the headline is unchanged at 0.954 for
  opposite reasons, not because nothing happened.
* **cases `still_+4`**: parameters **−0.0008**, imported `w_never` **+0.0078** → net **+0.007**.
  **Essentially all of it is the imported permanent-undercount median rising 0.440 → 0.448.**
* **cases recoverable share**: parameters **0.0000**, imported **−0.0068** → net **−0.007**. The same
  import that raises the permanent column lowers the recoverable one, by construction.
* **deaths `unreported_this_week`**: parameters **−0.0025**, imported **+0.0005** → net −0.002.
  **Essentially all ours.**
* **deaths `still_+4`**: parameters **−0.0022**, imported **+0.0037** → net +0.002.
* **deaths recoverable share**: **−0.004**, i.e. 0.565 → 0.561.

**As last week, the two channels moved for different reasons.** On cases this model cut and the
undercount estimator raised, by almost identical amounts; on deaths the move is this model's own.
A reader comparing only the headlines (0.954 → 0.954, 0.925 → 0.923) would conclude nothing happened
on cases, which is wrong in both directions.

---

## 5. Results

| metric | `unreported_this_week` (median) | 50% | 90% | `late_report_fraction` +1 / +2 / +3 / +4 | `still_unreported_fraction` +1 / +2 / +3 / +4 |
|---|---|---|---|---|---|
| **DRC cases** | **0.954** | 0.938–0.966 | 0.910–0.979 | 0.246 / 0.144 / 0.053 / 0.023 | 0.706 / 0.558 / 0.502 / **0.477** |
| **DRC deaths** | **0.923** | 0.894–0.945 | 0.841–0.967 | 0.288 / 0.148 / 0.079 / 0.046 | 0.630 / 0.475 / 0.392 / **0.343** |

(The 50% column is the CSV's `lo50`–`hi50` pair, i.e. the 25th–75th percentiles; the 90%
column is `lo90`–`hi90`, the 5th–95th.)

The **recoverable** share of the missing mass — Σ late(+1..+4) — is **0.466** of the true case cohort
and **0.561** of the true death cohort (was 0.472 / 0.565). Of that recoverable mass, cases arrive
**84% within two weeks** (0.246 + 0.144 = 0.390 of 0.466) and deaths **78%** (0.436 of 0.561),
against 84% / 77% last run. Both channels backfill a touch faster than last week.

**How to read the two headline numbers.** ~95% of the week's true cases and ~92% of its true deaths
were not in the sitrep that closed the week (expected N°178, 2026-11-08). That is *not* a claim that
the surveillance system missed them: about **0.45** of the case cohort and **0.29** of the death
cohort is the imported permanent never-captured fraction (a different model's output, §8), and most
of the rest is simply the ordinary onset → detection → confirmation → publication lag applied to
events that in many cases had not yet come to attention when the week closed. A cohort week that
ends on a Sunday is also the *worst* possible observation point for itself: half its onsets are less
than four days old at the cut.

---

## 6. Scope note — why this file is DRC-only

The run contract for 2026-11-10 specifies **DRC only** and exactly 18 data rows, so the Uganda block
that earlier runs in this series carried is out of scope and no Uganda row is written. Other
countries enter this pipeline only through the separate spillover forecast and set no parameter here.

---

## 7. Implied counts (context only — the CSV carries fractions)

Cohort-week report-date flow: **388 cases / 197 deaths over six observed days**, completed for the
missing Sunday at the central factors 1.12 / 1.06 to **460.4 / 231.8** (range 433–485 / 220–246,
§3.1b). Reports made *during* week W are Σ_k N(W−k)·(1−w_never)·q_k, which under a geometric
occurrence trajectory with weekly factor r is N(W)·(1−w_never)·M with **M = Σ_k q_k r^(−k)** =
**1.009** (cases) / **0.998** (deaths) at r = 0.98. Dividing by M and by the realised (1 − w_never)
medians (0.554 / 0.721):

* **DRC cases:** N_true(week 2026-11-02 → 11-08) ≈ **825**. Of these only ~**38** were in the week's
  own sitrep; ~**203** arrive by 11-15, ~**119** by 11-22, ~**43** by 11-29, ~**19** by 12-06 —
  about **384 late case reports attributable to this one week alone**, surfacing in the INSP sitreps
  of the four weeks to 2026-12-06 on top of those weeks' own on-time flow. ~**393** are still
  missing at +4, of which ~**368** permanently.
* **DRC deaths:** N_true ≈ **322**. ~**25** on time; late ~**93 / 48 / 25 / 15** = about **181 late
  death reports** over the four weeks; ~**111** still missing at +4, ~**90** permanently.
* **CFR cross-check on the implied cohorts:** 322 / 825 = **0.391** against the benchmark
  true-infection CFR p_bench = 0.390 carried from `reasoning/2026-09-15_underreporting-full.md` — a
  **+0.3%** gap, **by far the closest reading in this series** (+5.6% last week, +13.3% the week
  before, −10.3% the week before that). That convergence is the direct consequence of the weekly d:c
  ratio completing its retracement; the four-week pooled Mon–Sat d:c over the weeks ending 10-18 …
  11-08 is **0.529**, which remains the right number to anchor on rather than any single week.
* **Softness.** Across r ∈ [0.85, 1.12] the implied case cohort spans roughly **650–1030** (deaths
  **255–405**), because M = Σ_k q_k r^(−k) is steeply decreasing in r; the Sunday-completion range
  adds a further −5.9% / +5.3% on cases and −5.1% / +6.2% on deaths. The CSV's fractions move by
  **≤0.006** over the same r band (§4.4). Read the count arithmetic alongside the count-forecast and
  turning-point outputs, not as a substitute for them.

---

## 8. Recoverable delay vs permanent undercount — keep these separate

Everything above is **recoverable backfill**: cases and deaths that *will* be reported, just not yet.
It is a different quantity from the **permanent undercount** (events never captured at all), which
is estimated by the separate underreporting task. The bridge is `still_unreported_fraction` at
**+4**:

| | still_unreported_+4 | = permanent (imported) | + pipeline beyond +4 |
|---|---|---|---|
| DRC cases | **0.477** | 0.446 | **0.030** |
| DRC deaths | **0.343** | 0.279 | **0.064** |

The permanent column is **not estimated here** — it is `forecasts/underreporting/2026-11-10_full.csv`
imported so the two forecasts join up (§4.2). In both cases `still_+4 > permanent`, as it must be:
the residual at four weeks is the permanent loss *plus* whatever is still in the pipeline. Because
the import is same-date and same-anchor, the bridge is **exact** this run up to the right-skew of
the Beta draws.

**Reading the change since last week.** On **cases**, `still_+4` rose 0.470 → **0.477**: the
pipeline-beyond-+4 term this model owns fell slightly (0.031 → **0.030**), and the whole move is the
imported permanent column rising 0.439 → 0.446. On **deaths**, `still_+4` rose 0.341 → **0.343**;
this model's pipeline term fell 0.067 → **0.064** while the imported permanent column rose 0.275 →
0.279. §4.5b measures both splits.

Two consequences for anyone combining the outputs:

1. **Do not add the two files' numbers together.** `still_unreported_+4` already *contains* the
   permanent undercount. The marginal information this file adds is the **0.466 / 0.561** recoverable
   share and its weekly shape.
2. **On cases this week, this file's own signal is a small cut that the import exactly offsets.** The
   place to look for it is the q-vector in §4.3 and the decomposition in §4.5b, not the headline.

---

## 9. Scoring the 2026-11-03 forecast, and what changed as a result

No `prior_forecasts/` mount was provided, so the prior was read directly from
`forecasts/future_underreporting/2026-11-03_full.csv` and
`reasoning/2026-11-03_future-underreporting-full.md`.

**(a) What is checkable.** The occurrence-date completeness the prior forecast asserted is *not*
directly observable (§10.1) — the feed is a cumulative report-date counter. Seven things are
checkable, and all seven were checked by `late_reporting_evidence_2026-11-10.py` (its §9 block):

| prior claim | what has since happened | verdict |
|---|---|---|
| Its §7 arithmetic implied a report-date step for the week ending 2026-11-01 of **502.0 cases / 263.5 deaths** | That week is now complete and observed at **472 / 239** (UKHSA week 44 independently states the same increment) | **Cases +6.4%, deaths +10.3% too high** — a clear miss on both, and worse than its own previous run's ±4.4% |
| Its §4.1 bet: **P(the cohort week's closing sitrep N°171, 2026-11-01, exists) = 0.96** | The series carries 2026-11-01 at **10532 / 5126**; UKHSA week 44 and ECDC's 3 Nov update both report that pair "as of 1 November" | **Correct, for the second week running (0.93 then 0.96).** This run raises P(day 6) to **0.97** |
| Its §3.1b **resolution** of the bimodal Sunday factor to 1.40 / 1.32, on "three consecutive observations … mean 1.434, sd 0.054" | The next reading was **0.958 (cases) / 0.639 (deaths)** — the old regime, and on deaths the lowest value ever recorded | **The resolution was wrong, and it is the whole of the step-prediction miss.** Six readings now span 0.827–1.496. This run abandons the regime story for an oscillation: **1.12 / 1.06, range 0.70–1.50** |
| Its death `w_slow` cut **0.435 → 0.418** (~40% give-back), held back because the d:c ratio "has NOT returned to its band" | The d:c ratio has now retraced too: Mon–Sat **0.508**, two-week pooled **0.519**, the completed week ending 11-01 at **0.506**. CFR drift +0.000125/day, resolved-outcome CFR +0.00023 | **Directionally right and too small.** The episode decayed for a third week. **Death `w_slow` 0.418 → 0.404** |
| Its decision to **HOLD μ₁** on a flat congestion gauge, after moving it three runs in a row | The gauge rose to **2.643** (+6.3%), but the pool moved only +1.1% on the like-for-like Tue–Sat window while confirmations fell 4.7% | **Vindicated as a policy, and the same policy applies again.** The move is the denominator; it is priced as **r = 0.98**, not as μ₁ |
| Its uncertainty **#5**: the unexplained 2026-10-30 parse (deaths 5372), which "would be a +346 single-day death step … a clear dump flag" | **Resolved against 5372.** The mirror supplied **5058**, the pipeline retained it, and the realised path is +32 / +45 | **Resolved in the conservative direction.** Using the blank was right; the scare is retired and contributes to this week's case `w_slow` cut |
| Its uncertainty **#6**: two of six cohort days parser-only, mirror two days behind, ECDC's lag leaving the leading edge single-sourced | The mirror now reaches **2026-11-06** (1 day behind) and **ECDC's 9 Nov update matches the parser-only anchor row exactly on both metrics** | **Resolved.** The leading edge is better corroborated than in any previous run in this series |

**(b) What I changed because of it.**

* **I un-resolved the Sunday factor, and I did not simply invert it.** The temptation after a
  refutation is to swing to the newest observation. Instead the central factor becomes the
  six-observation mean shrunk toward 1.0 (1.12 / 1.06) with the carried range widened to cover the
  whole observed span (0.70–1.50). The lesson I am recording is methodological: **three consecutive
  readings of a noisy weekly statistic are not a regime**, and the 0.054 sd that persuaded last week
  was a small-sample artefact.
* **I let a refuted justification un-do the narrowing it bought.** Last run narrowed the case
  `w_slow` sd 0.086 → 0.081 *specifically* because the Sat/Sun cadence "IS a stable estimable feature
  after all". That claim is now false, so the narrowing is given back in full — 0.086 — even though
  the mean moves *down*. A parameter's spread should track the quality of the argument behind it, not
  just the direction of the evidence.
* **I applied the same "the move is in the denominator" test to the gauge, and held μ₁ again.** This
  is the second consecutive hold, and the first against a gauge that actually moved. Decomposing it
  (pool +1.1%, confirmations −4.7%) is what makes the hold defensible rather than inertial, and it
  is also what justifies moving `r` instead.
* **I made the death cut larger, because the evidence got better, not because it got newer.** Last
  week three of four signals had retraced and the cut was ~40%. This week the fourth retraced too and
  the base is three weeks, so the cut is ~54% of what remained. The floor argument (59% community
  deaths; 84% contact tracing) is unchanged and still stops it at 0.404 rather than 0.392.
* **I let a resolved scare move a mean, and recorded why that is legitimate.** The 2026-10-30
  resolution is evidence about the *feed's batchiness* — the thing `w_slow` is calibrated on — so
  unlike last week's ingest failure (which widened an sd but moved no mean) it properly belongs in
  the mean.
* **I treated the missing 2026-11-02 row as an ingest event, not a surveillance event.** The
  numbering proves the sitrep exists, so it does not lower P(cut = day 6); it degrades *my
  measurement* of the cohort week, so it widens the case sd and blocks a larger cut.

**(c) Other material differences vs 2026-11-03:**

| quantity | 2026-11-03 | 2026-11-10 | driver |
|---|---|---|---|
| anchor / staleness | 2026-10-31 / 3 d | **2026-11-07 / 3 d** | 6 new sitrep-days (11-02 lost) |
| cohort observability | 6/7 flow; cases 6/6, deaths 4 single + 1 merged | **6/7 flow, 5/7 rows; both metrics 4 single + 1 merged** | the absent 2026-11-02 row |
| weekly flow, cases / deaths | 407 / 216 over 6 d, completed 502.0 / 263.5 | **388 / 197 over 6 d**, completed **460.4 / 231.8** | the Sunday factor moves to 1.12 / 1.06 |
| like-for-like Mon–Sat flow | 407 / 216 | **388 / 197** | cases **−4.7%**, deaths **−8.8%** |
| weekly d:c, Mon–Sat | 0.531 | **0.508** (two-week pooled 0.519) | the episode finishes decaying |
| cumulative-CFR drift per day | +0.000291 | **+0.000125** | inside band, 3rd reading |
| resolved-outcome CFR change | −0.00174 | **+0.00023** | flat |
| recoveries/day, Mon–Sat | 23.3 | **17.7** | outcome ascertainment slowed |
| case CV, like-for-like (Wed–Sat this week) | 0.188 | **0.240** | one low Saturday |
| death CV | 0.123 (4 days) | **0.228 (4 days)** | highest of five Wed–Sat blocks |
| lumpy backfill measured | 0.0% at 4 and 8 wk; max ratio 1.209 / 1.000 | **0.0% at 4 and 8 wk**; max ratio **1.154 / 1.156** | weakest cohort maximum in the series |
| congestion gauge (Mon–Sat) | 2.486 (−2.7%) | **2.643 (+6.3%)** | denominator |
| vintage step | 0 restatements / 61 cells | **0 / 52**, 1 back-fill (10-30 deaths) | fifth clean week |
| new absences at the leading edge | 1 (2026-10-30 deaths cell) | **1 (the whole 2026-11-02 row)** | feed gap |
| sitrep re-issues | 0, fourth week running | **0, fifth week running** (log 5, 33 d before anchor) | — |
| parser state | mirror 2 d behind; 2 of 6 parser-only | **mirror 1 d behind; 1 of 5 parser-only** | mirror caught up |
| external corroboration | UKHSA 10-25 + ECDC 10-26/27/28 exact | **ECDC 11-01 / 11-03 / 11-04 / 11-07 and UKHSA 11-01 exact on both metrics; UKHSA also corroborates the weekly increment 472 / 239** | — |
| r | 1.00 (0.87–1.14) | **0.98 (0.85–1.12)** | case views 0.953–1.016 |
| cases w_slow / μ₁ | 0.172 (sd 0.081) / 7.8 | **0.168 (sd 0.086)** / 7.8 | §4 |
| deaths w_slow / μ₁ | 0.418 (sd 0.128) / 5.6 | **0.404 (sd 0.128)** / 5.6 | §4 |
| implied mean delay, cases / deaths | 10.6 / 11.8 d | **10.5 / 11.6 d** | both a little faster |
| horizon-0 cut | day 6 w.p. 0.96 | **day 6 w.p. 0.97** | second correct bet |
| w_never, cases / deaths | 0.440 / 0.282 | **0.448 / 0.286** (md5 `1ec965d6…`) | same-anchor import |
| cases `unreported_this_week` | 0.954 (90% 0.910–0.979) | **0.954 (90% 0.910–0.979)** | params −0.001, imported +0.001 |
| deaths `unreported_this_week` | 0.925 (90% 0.845–0.968) | **0.923 (90% 0.841–0.967)** | params −0.003, imported +0.001 |
| cases / deaths `still_+4` | 0.470 / 0.341 | **0.477 / 0.343** | cases: almost entirely the import |
| recoverable share, cases / deaths | 0.472 / 0.565 (84% / 77% within 2 wk) | **0.466 / 0.561 (84% / 78%)** | cases: the import; deaths: both |
| implied CFR vs p_bench 0.390 | 0.412 (+5.6%) | **0.391 (+0.3%)** | the d:c retracement completes |
| draws / seed | 400k / 20261103 | 400k / **20261110** | — |

---

## 10. Main uncertainties

1. **Still no reference-time reporting triangle.** The only triangle this repository contains is
   indexed by data **vintage**, not by onset or death date, and its development factors on the two
   metrics that matter are exactly 1.000 because the counter is cumulative (§3.8). So it
   simultaneously establishes the structural assumption and proves that the report-date series
   carries **no direct information about occurrence-date completeness**. The delay PMF can be
   *constrained*, never *estimated*. This remains the single largest source of uncertainty.
2. **The death episode's two readings are still not separable, even now that it has decayed.** I read
   the three-week decay as the episode ending with a residue, so `w_slow` comes down but stays above
   its pre-episode 0.392. The alternative is that a death backlog was **cleared** over three weeks
   and is now exhausted, which would mean the pipeline ahead is *faster* and `w_slow` should go all
   the way back. A reader who takes the clearing view should hold death `w_slow` at 0.392, which
   subtracts about **0.002** from the death headline and about **0.005** from the recoverable share
   (scaling §4.5a). **Nothing in the permitted evidence can distinguish the two**: that would need
   deaths indexed by date of death.
3. **The congestion gauge moved and I did not move μ₁.** The decomposition (pool +1.1%, confirmations
   −4.7%) is the honest reading, but it rests on attributing the whole confirmation decline to
   occurrence rather than to a slower pipeline, and the two are not separately identified here. The
   **recoveries slowdown (23.3 → 17.7/day, unresolved-share decline nearly stopping)** is the one
   observation that argues the other way, and it is unexplained: it could be an outcome-reporting
   lag, a real change in ETU throughput, or noise. A reader who thinks the pipeline genuinely slowed
   should take μ₁ to 8.0 / 5.8, worth about **+0.002 / +0.003** on the headlines.
4. **The horizon-0 cut is unobserved again.** The certain-day-6 to certain-day-5 span is **0.0205
   (cases) / 0.0310 (deaths)** — still larger than this week's entire parameter revision. I put 0.97
   on the Sunday sitrep existing, which is better supported than last week's 0.96 (two correct bets
   in a row, four confirmed Sundays, a 30-report daily run), but it is a probability, not an
   observation.
5. **I cannot explain the missing 2026-11-02 row.** The numbering proves sitrep N°172 exists, the
   mirror does not carry it, and the metadata records no gap-fallback attempt for that date. I do not
   know whether the fallback scraper failed, the post URL deviates from the pattern, or the mirror is
   simply behind on that one day. If it arrives next week it will be a second genuine back-fill in
   two weeks, which would be a mild upward signal on `w_slow`; if it never arrives it joins 10-07 /
   10-08 as a permanent resolution loss.
6. **One of the five ingested cohort-week days is parser-only** (the anchor row 2026-11-07, N°177,
   whose PDF is labelled "final_corrigé"), and I cannot see what was corrected. ECDC's 9 Nov update
   matching it exactly on both metrics is strong mitigation — the best leading-edge corroboration in
   this series — but it is one external source agreeing with one internal one.
7. **Dispersion is not the same as lateness.** A report-date variance statistic bounds the
   variability of the daily reporting process and is strictly silent on its mean. Everything
   `w_slow` does rests on batchiness in *publication*, which is only a proxy for batchiness in
   *ascertainment*. This week both metrics' dispersion rose and I attributed most of it to a
   recurring low-Saturday effect (§3.2) rather than to ascertainment; that attribution is a judgement
   the data cannot settle, and it is the main reason both sds stay wide.
8. **Most of `still_+4` is another model's number** — ~0.45 of the case cohort and ~0.28 of the death
   cohort (§4.2, §8). On cases this week that import accounts for the **whole** published change in
   `still_+4` and exactly offsets this model's own cut in the headline. The import is same-date and
   same-anchor so there is no staleness caveat, yet the two estimates were produced concurrently and
   neither saw the other's output; if that file is revised after this run, this file's `still_+4`
   should be read as conditional on the version named by md5 in §4.2. (The first execution of the
   nowcast script here ran before that file existed and used the week-old one; the published run used
   the same-date file.)
9. **What the permitted evidence does not let me assess at all.**
   (i) **Onset-to-report gaps directly** — there is no line list and no onset-date series anywhere in
   the repository, so the whole delay *shape* is literature-constrained rather than measured. In
   particular I cannot measure the *date of death* distribution, which is exactly what §3.6's
   argument would need to be decisive.
   (ii) **Sub-national heterogeneity** — WHO states plainly that "the aggregate national trend
   conceals substantial variation … across affected provinces and health zones", and UKHSA week 44
   now counts **67 health zones across 8 provinces**, with **Yakoma (Nord Ubangi)** newly affected
   and bordering the Central African Republic. Newly affected peripheral zones almost certainly have
   much longer delays, and a geographically expanding outbreak means the national mixture is drifting
   toward the slow tail even if no individual zone changes. The repository holds only national
   aggregates, so this file forecasts a single national mixture and cannot decompose it — nor test
   whether the death-attribution episode was national or one province's data-cleaning exercise.
   (iii) **Testing scale-up** — `national_suspected_cases_under_investigation`, the only gauge of
   testing volume, has been dead for **95 days**, so the confounder that would both accelerate
   catch-up *and* surface older backlog is entirely unobservable. It bears directly on §10.3: a
   testing expansion would raise the isolation stock *and* the confirmation count together.
   (iv) **What the one re-issue changed, and what "final_corrigé" corrected** — the repository logs
   that N°140 was superseded but not what either version said, and nothing records the N°177
   correction.
   (v) **Why 10-07 / 10-08 failed to parse while 10-03 and 10-30 were recovered** — the metadata
   records the degenerate 4 / 2 values but not the cause.

---

## 11. Self-check

Run: `/usr/bin/python3.13 reasoning/code/late_reporting_selfcheck_2026-11-10.py` — **24/24 checks
pass** (exit 0).

* header byte-identical to the required schema; **18 data rows**; `country` = DRC only;
  `forecast_date` = 2026-11-10 on every row
* `anchor_date` = **2026-11-07** and `current_week_ending` = **2026-11-08** re-derived from
  `data/processed/DRC_numerical_data_daily.csv`, not taken from the CSV, and matched against it; the
  anchor row is verified to carry 10920 / 5323 and the 2026-11-02 absence is verified directly
* `horizon_week_ending` = `current_week_ending` + 7k on every row, and the +1..+4 values are the four
  Sundays strictly after forecast_date (2026-11-15 / 11-22 / 11-29 / 12-06), exactly as the run
  contract specifies; the 2 × (1 + 4 + 4) grid is exactly complete
* every fraction ∈ [0, 1] and printed to exactly 3 dp
* `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all 18 rows
* `still_unreported` non-increasing in k, and ≤ `unreported_this_week`, **at every one of the 19
  quantile levels** (guaranteed pathwise by construction, verified numerically)
* median coherence: |Σ late(+1..+4) + still_+4 − unreported| = **0.011** (cases) / **0.019**
  (deaths), and the worst per-horizon `still_+k = unreported − Σ_{j≤k} late_+j` gap is **0.011** /
  **0.019** — within the 0.025 tolerance, with the exact arithmetic of the gap given in §4.3
* the run is reproducible: re-running `late_reporting_nowcast_2026-11-10.py` leaves the CSV md5
  unchanged at `650c77faff50bb0b4889ab5fbddcb703`
* every current-outbreak figure traces to `data/processed/` or `forecasts/`; every web input is
  cited with a URL and a retrieval or publication date in §1.2–1.3, and every one was published at
  or before the 2026-11-10T00:00Z cutoff. **No web/repo disagreement survives at this cutoff**:
  ECDC at 2026-11-01 / 11-03 / 11-04 / 11-07 and UKHSA at 2026-11-01 match the repository exactly on
  both metrics, and UKHSA independently reproduces the weekly increment 472 / 239.
