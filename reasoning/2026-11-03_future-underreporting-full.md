# Reporting-delay / backfill nowcast — 2026 Bundibugyo EVD outbreak (DRC)

**forecast_date:** 2026-11-03
**information cutoff:** 2026-11-03T00:00Z
**current_week_ending:** 2026-11-01 (the latest Sunday on or before forecast_date; cohort week Mon 2026-10-26 → Sun 2026-11-01)
**anchor_date:** 2026-10-31 — cumulative confirmed **10467 cases / 5103 deaths** (INSP sitrep N°170)
**Output CSV:** `forecasts/future_underreporting/2026-11-03_full.csv` — **18 rows, DRC only** (md5 `db7cd8d14142e2d33cef795722b937c6`)
**Prior run:** `forecasts/future_underreporting/2026-10-27_full.csv` / `reasoning/2026-10-27_future-underreporting-full.md` — scored in §9, used as a prior, not copied. No `prior_forecasts/` mount was provided, so the in-repo prior rounds were read directly.

> **What this is.** A nowcast of *recoverable* reporting delay for the **most recent reporting
> week's occurrence cohort**: of the cases (by symptom-onset date) and deaths (by date of death)
> occurring in **2026-10-26 → 2026-11-01** *that will eventually be reported as confirmed*, what
> fraction was **not** reported by the end of that week, and how that missing mass arrives as
> **late reports** over the four following weeks. It is **not** a four-week count forecast, and it
> **excludes** never-reported cases and deaths — those are the separate underreporting task, whose
> output is imported here as a single parameter and bridged in §8.

**Headline — a quiet week in which three standing uncertainties resolved, and the death episode
began to decay.** Nothing in the case channel moved: the congestion gauge was flat, dispersion was
mid-range, the dump detector stayed silent, and the vintage step was clean for a fourth consecutive
week. What *did* happen is that three things last run said it could not resolve have now resolved,
all in the same direction — toward a feed that is behaving better than the model assumed:

* **its horizon-0 bet was right.** Last run put P = 0.93 on the unobserved Sunday sitrep N°164
  (2026-10-25) existing. It does: the series now carries 2026-10-25 at **10060 / 4887**, sitrep
  numbering runs **N°163 = 10-24 … N°170 = 10-31** with no gap, and **UKHSA week 43 independently
  reports 10060 / 4887 "as of 25 October 2026"**. P(day 6) therefore rises to **0.96**;
* **the bimodal Sunday factor resolved.** Last run refused to choose between a 0.85 regime and a
  1.45 regime and used 1.00. The realised Sunday came in at **1.398** — a **third** consecutive
  observation of the new regime (1.408 / 1.496 / 1.398, mean 1.434, sd 0.054). The Saturday
  tie-break it used failed outright;
* **the external disagreement evaporated.** Last run recorded ECDC at 4 851 deaths against the
  repository's 4 841 at 2026-10-24. ECDC's dated updates now match the repository **exactly** on
  **both** metrics at 10-26, 10-27 and 10-28, and UKHSA matches at 10-25. **Four independent exact
  corroborations, zero disagreements.**

Against that, the **death-attribution episode is decaying but not over**: the Mon–Sat death:case
ratio falls 0.580 → **0.531**, the cumulative-CFR drift comes back inside its band
(+0.000572 → **+0.000291**/day), and the resolved-outcome CFR resumes improving (+0.00203 →
**−0.00174**) — yet 0.531 is still far above the six-week pre-episode band of 0.455–0.503, and the
**two-week pooled Mon–Sat ratio is 0.556**. So death `w_slow` gives back about **40%** of last
week's move, not all of it. One new data-quality event cuts the other way: the **2026-10-30
confirmed-death value was rejected** by the ingest pipeline as non-monotone, leaving a blank cell
and only 4 of 6 resolvable death days.

Net: **cases 0.956 → 0.954**, **deaths 0.928 → 0.925**. On cases almost all of the move is the
*imported* permanent-undercount median falling 0.457 → 0.440; on deaths almost all of it is this
model's own `w_slow` cut (§4.5).

---

## 1. Sources

### 1.1 Current-outbreak data — repository only

Every current-outbreak figure in this file traces to a file under `data/processed/` or
`forecasts/`. No current-outbreak count was taken from the web; the ECDC and UKHSA figures in §1.3
are corroborations of the in-repo series, never inputs.

| File | What is used |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC daily cumulative confirmed cases / deaths / recovered / suspected-in-isolation, **2026-05-14 → 2026-10-31 (163 rows**, 7 more than the 2026-10-27 run). The cohort week is bounded on the left (2026-10-25: cases **10060**, deaths **4887**) and runs to **2026-10-31 = 10467 / 5103**, i.e. **6 of 7 days of flow**. **2026-11-01 carries no row at all.** Cases resolve into **6 single-day** increments; deaths into **4 single-day** increments plus **one merged 2-day block** (+77 over 10-30 and 10-31), because **the 2026-10-30 deaths cell is blank** (§3.7). 2026-10-07 / 10-08 still carry `recovered` and `isolation` but **no** confirmed value; 2026-10-25 carries no `isolation` value |
| `data/processed/DRC_numerical_data_daily_metadata.json` | `github` block: the mirror now reaches **2026-10-29** on the four live columns — **2 days** behind the anchor, so **4 of the 6 cohort-week days (10-26 … 10-29) are mirror-corroborated** and only 10-30 / 10-31 are parser-only (it was 4 of 6 parser-only last run). `insp_fallback`: the direct scrape of **N°170 = 2026-10-31**, `https://insp.cd/sitrep-n170-mve-bdbv-31-10-2026/`, returning cases **10467**, deaths **5103**, recovered **2824**, isolation **980**. `insp_gap_fallbacks`: now 24 entries, the newest **N°169 (10-30)** and **N°170 (10-31)**. `github_parser_conflicts`: **9 entries, one new since 2026-10-11** — 2026-10-27, on `national_suspected_cases_in_isolation` only (github 936 retained against a degenerate parser 36), **not** on a confirmed count. `national_cumulative_suspected_cases` / `…_under_investigation` still stop at **2026-08-04**, `…_suspected_deaths` at **2026-07-11** |
| `data/processed/outdated_INSP_reports.csv` | Log of superseded INSP sitreps. **Still 5 entries — no new one, for a fourth consecutive week.** The most recent remains report_date 2026-10-01, N°140, `moved_at 2026-10-05`, i.e. **26 days** before the anchor |
| `forecasts/underreporting/2026-11-03_full.csv` | The dedicated **permanent-undercount** estimator's own 2026-11-03 output, imported verbatim as `w_never` (§4.2). It is **same-date and same-anchor (2026-10-31)**, so **no staleness widening applies**. DRC `underreporting_rate` medians **0.440** (cases) and **0.282** (deaths). It appeared in the tree *while this run was in progress* (five other forecasting agents run concurrently here); the version used has md5 `cf5051ce2d0d13a64eeee0d8f16a6080` |
| `forecasts/future_underreporting/2026-10-27_full.csv`, `reasoning/2026-10-27_future-underreporting-full.md`, `reasoning/2026-10-20_future-underreporting-full.md` | The prior rounds. Their documented cells and aggregates are the earlier **vintages** for the revision check (§3.8) — the 2026-10-20 file supplies the daily increments for 10-12 … 10-18 that the 2026-10-27 file only summarised — and the 2026-10-27 run's gauge call, `w_slow` moves, horizon-0 bet, Sunday-factor refusal and implied report-date step are scored in §9 |

Uganda is out of scope: the deliverable is **DRC only** (§6).

**Data quality.** Across all 163 rows: **0 monotonicity violations** on cumulative cases, deaths and
recoveries; **0 ordering violations** (no date has deaths > cases). Publication coverage over
2026-10-05 → 2026-10-31 is **25 of 27** calendar days on cases and **24 of 27** on deaths — the case
gaps are still 2026-10-07 / 10-08, and the extra death gap is the new 2026-10-30 rejection. Feed
staleness at forecast_date is **3 days**, as last run.

**Weekly totals are taken as differences of cumulative values at the week boundaries**, never as
sums of daily increments, so interior gaps never cost mass — only resolution. This is why the
2026-10-30 blank costs the death *dispersion* statistic two days of resolution but costs the death
*flow* nothing.

### 1.2 Method and delay-shape literature (web, public, non-actionable)

Nowcasting / right-truncation method (carried from earlier runs in this series; a fresh search at
this cutoff surfaced nothing newer that bears on the parameters):

* **Tariq A, Yan P, Bleichrodt A, Chowell G (2025).** *Nowcast-It: A Practical Toolbox for Real-Time
  Adjustment of Reporting Delays in Epidemic Surveillance.* **Viruses** 17(12):1598,
  doi:10.3390/v17121598 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/>. "real-time reports
  of current disease burden often substantially underestimate the number of cases"; on **weekly
  Ebola data from the DRC** they tested delay windows *m* = 3, 6, 7, 8, 9, 11 and selected
  **m = 7 weeks**. This is the published warrant for letting the delay parameters move each run **in
  either direction** rather than holding a fixed PMF — which is what the death channel does again
  here, this time downward.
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
  movement in an indirectly identified parameter is why μ₁ is **held** on a flat gauge reading this
  week (§4) and why the death `w_slow` cut is **partial** rather than a full reversion.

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
**10.59 d (cases) / 11.83 d (deaths)** at central parameters (Monte-Carlo medians 10.57 / 11.80),
against 10.68 / 12.08 last run. The case mean is **0.4 d below** the bottom of the band; the death
mean has come **back inside** it after one week above the top — which is the direct numerical
expression of the partial retracement in §3.6.

### 1.3 Public qualitative context on this outbreak (web) — no figures taken as inputs

* **ECDC, *Ebola disease outbreak in the Democratic Republic of the Congo and Uganda*,
  epidemiological update page, last updated 30 October 2026 16:00** —
  <https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda> (retrieved
  2026-11-03; last updated before the 2026-11-03T00:00Z cutoff). DRC has reported "**10 274**
  confirmed cases and **4 992** related deaths", from data **up to 28 October**; community
  transmission ongoing; **eight provinces** affected (Ituri, Nord-Kivu, Sud-Kivu, Tshopo,
  Haut-Uélé, Bas-Uélé, Sud Ubangi, Nord Ubangi).
* **ECDC, the dated-update index for the same event**,
  <https://www.ecdc.europa.eu/en/public-health-events/2026-EIP-00026> (retrieved 2026-11-03). Its
  three DRC entries covering the cohort week:

  | ECDC update | data up to | ECDC cases / deaths | in-repo series at that date | verdict |
  |---|---|---|---|---|
  | 28 Oct 2026 | 26 Oct | 10 141 / 4 928 | **10141 / 4928** | **exact, both metrics** |
  | 29 Oct 2026 | 27 Oct | 10 193 / 4 960 | **10193 / 4960** | **exact, both metrics** |
  | 30 Oct 2026 | 28 Oct | 10 274 / 4 992 | **10274 / 4992** | **exact, both metrics** |

  **This retires the 2026-10-27 run's recorded 10-death disagreement** (ECDC 4 851 vs repo 4 841 at
  2026-10-24). That gap did not propagate: three consecutive later dates agree to the unit on both
  metrics. Per the data-discipline rule the repository remains the source of every figure used; the
  ECDC values are corroboration only. ECDC's lag is **2 days**, so it says nothing about 10-29 … 11-01.
* **UKHSA, *Outbreaks under monitoring: week 43 (week ending 25 October 2026)*, updated 29 October
  2026** —
  <https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-43-week-ending-25-october-2026>
  (retrieved 2026-11-03). DRC **10 060 confirmed cases / 4 887 confirmed deaths as of 25 October
  2026** — an **exact match** to the in-repo series at 2026-10-25, and therefore **independent
  evidence that the Sunday 2026-10-25 sitrep (N°164) was published**, which is the fact last run
  bet 0.93 on (§4.1, §9). The same page states that the high share of community deaths "emphasises
  the challenges in early case detection" — a population-level surveillance observation, used only
  as qualitative support for the structural death-channel floor.
* **ECDC data caveat, resurfaced.** "Data reported by DRC on confirmed cases and deaths are **under
  continuous review and harmonisation. Counts may be revised.**" The 2026-10-27 run recorded this
  sentence as *absent* at its retrieval and deliberately did not weaken the `w_slow` floor on that
  absence; it is present again at this cutoff (surfaced via the ECDC event pages above, retrieved
  2026-11-03). That was the right call, and the sentence is now a brake on how far the case `w_slow`
  sd is narrowed (§4).
* **WHO, Disease Outbreak News, *Ebola disease caused by Bundibugyo virus — Democratic Republic of
  the Congo*, 2026-DON618, published 25 September 2026** —
  <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618> (carried; re-checked
  2026-11-03 against the WHO outbreak situation page
  <https://www.who.int/emergencies/situations/ebola-outbreak---drc-2026>, which lists **no Disease
  Outbreak News item newer than DON618** at this cutoff, so it remains current). Verbatim, still
  load-bearing: "conflict, insecurity, displacement, and limited access to basic services continue
  to affect outbreak control"; these constraints "continue to hamper **surveillance, case finding,
  contact tracing** …"; "the aggregate national trend conceals substantial variation in transmission
  intensity across affected provinces and health zones". The same page's undated overview notes the
  outbreak is in "a remote, densely populated area with insecurity and high population and trade
  movements", and that WHO is "strengthening surveillance and contact tracing".
* **WHO response context, noted but deliberately not opened.** The WHO situation page lists a
  publication dated **28 October 2026** on gender considerations during Ebola outbreaks, and
  earlier ones (9 October) on surveillance, case investigation and contact tracing in filovirus
  outbreaks. As in previous runs I recorded only that WHO continues to issue response guidance
  around the cohort week — a population-level signal that the response is being reinforced — and
  **did not open, fetch or summarise any of them**, because case-investigation and contact-tracing
  guidance is operational implementation detail outside this task's safety boundary. **No parameter
  in this file derives from them.**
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
  the floor under death `w_slow`, and it is why this week's cut is partial rather than a full
  reversion to the pre-episode 0.392.

**Spillover is out of scope and set no parameter here.** ECDC records Kenya at nine confirmed cases
including two deaths as of 26 October (last case 20 October, second death 23 October), and one
Nigerian case reported 20 October with 62 contacts under follow-up as of 29 October. Those belong
to the separate spillover forecast.

**Deliberately not used.** Searches at this cutoff again surfaced material mixing surveillance
context with operational biological and clinical content. Any such portion was skipped unopened;
nothing in this file rests on it, and no laboratory, diagnostic, sample-handling, clinical-care or
protocol detail appears anywhere in the parameters, the code or this write-up.

### 1.4 Scripts (in-repo, re-runnable)

| Script | What it does |
|---|---|
| `reasoning/code/late_reporting_evidence_2026-11-03.py` | All of §3 and §9: weekly totals by cumulative-boundary differencing, **like-for-like Mon–Sat blocks**, a `blocks()` helper that merges runs of blank cells into multi-day blocks so the 2026-10-30 death rejection costs resolution rather than mass, the Sunday-factor table, the four trend views, day-of-week factors, dispersion, the batch detector plus cohort-week maxima, the congestion gauge, the five death-attribution signals, cadence / parser / provenance / coverage / re-issue state, the vintage revision check against **two** prior write-ups, and the scoring of the 2026-10-27 run. Writes `reasoning/code/_late_evidence_2026-11-03.json`. **Sets no parameter — it only measures.** |
| `reasoning/code/late_reporting_nowcast_2026-11-03.py` | §4–§8: the delay PMF, the 400 000-draw Monte Carlo, the published quantiles, the sensitivity and revision-attribution blocks, the week-on-week decomposition and the implied counts. **Writes `forecasts/future_underreporting/2026-11-03_full.csv`** and `reasoning/code/_late_params_2026-11-03.json`. Every judgement call is a named constant with its evidence in the comment beside it. |
| `reasoning/code/late_reporting_selfcheck_2026-11-03.py` | §11: re-derives the frame from the series and verifies every requirement in the task spec against the written CSV. Exit 0 iff all pass. |

Run order: evidence → nowcast → selfcheck (interpreter: `/usr/bin/python3.13`, with `numpy` and
`scipy`). Seed **20261103**, 400 000 draws; re-running reproduces the CSV byte for byte (verified:
md5 `db7cd8d14142e2d33cef795722b937c6` before and after a second run) given the same
`forecasts/underreporting/2026-11-03_full.csv` (md5 `cf5051ce2d0d13a64eeee0d8f16a6080`).

---

## 2. Frame

* **Country.** **DRC only.** Active transmission across **eight provinces** (ECDC, 30 Oct).
* **forecast_date** = **2026-11-03** (a Tuesday); information cutoff **2026-11-03T00:00Z**.
* **anchor_date** = **2026-10-31**, the latest date on or before the cutoff on which the DRC series
  reports a cumulative confirmed value. **anchor** = cases **10467**, deaths **5103** (both from the
  same row, INSP N°170). The feed is **3 days** stale at forecast_date.
* **current_week_ending** = **2026-11-01**, the latest Sunday on or before forecast_date (verified
  in code: 2026-11-01 is a Sunday, 2026-11-03 is a Tuesday). The **cohort** is cases with symptom
  onset, and deaths with date of death, in **Mon 2026-10-26 → Sun 2026-11-01**, restricted to those
  that will eventually be reported as confirmed.
* **Observability.** `anchor_date` is **one day before** `current_week_ending`, exactly as last run.
  The cumulative counter spans Sun 2026-10-25 → Sat 2026-10-31, so **6 of 7 days of flow** are
  observed by differencing (**407 cases / 216 deaths**). Cases resolve into 6 single-day increments;
  deaths into 4 single-day increments plus one merged 2-day block, because the 2026-10-30 deaths
  cell is blank. **The closing Sunday 2026-11-01 is unobserved**, so the horizon-0 data-cut day is
  again a mixture (§4.1) and the implied-count arithmetic needs a completion (§3.1b).
* **Horizon 0** is the last sitrep published *within* the cohort week — expected to be **N°171 dated
  2026-11-01**, which is not in the repository. §4.1 sets the cut day to **6 with probability 0.96**
  and **5 with probability 0.04**, with the evidence given there.
* **Occurrence definition.** Cases = date of symptom onset; deaths = date of death (McGough et al.
  2020). This is what makes horizon 0 large: a case with onset on Sun 2026-11-01 has essentially no
  chance of appearing in a report dated 2026-11-01.
* **Horizons.** +1 = **2026-11-08**, +2 = **2026-11-15**, +3 = **2026-11-22**, +4 = **2026-11-29** —
  verified as the first four Sundays strictly after forecast_date, equal to `current_week_ending`
  + 7k, and matching the runtime contract's `days_from_anchor` = 8 / 15 / 22 / 29.

---

## 3. Truncation and delay-shape evidence (arithmetic)

All of this section is produced by `late_reporting_evidence_2026-11-03.py`; the figures below are
its printed output.

### 3.1 Weekly report-date totals — cases flat for a third week, deaths down from the spike

Mon–Sun weeks labelled by their ending Sunday. Every total is a difference of **cumulative** values
at the week boundaries, so interior missing cells never drop a day.

| week ending | new confirmed cases | new confirmed deaths | d:c | days of flow | isolation mean | 7-day gauge |
|---|---|---|---|---|---|---|
| 2026-08-16 | 640 | 367 | 0.573 | 7 | 703.9 | 1.100 |
| 2026-08-23 | 563 | 302 | 0.536 | 7 | 791.1 | 1.405 |
| 2026-08-30 | 516 | 270 | 0.523 | 7 | 789.9 | 1.531 |
| 2026-09-06 | 586 | 276 | 0.471 | 7 | 813.4 | 1.388 |
| 2026-09-13 | 572 | 284 | 0.497 | 7 | 855.6 | 1.496 |
| 2026-09-20 | 475 | 222 | 0.467 | 7 | 902.7 | 1.900 |
| 2026-09-27 | 383 | 192 | 0.501 | 7 | 840.4 | 2.194 |
| 2026-10-04 | 487 | 224 | 0.460 | 7 | 841.0 | 1.727 |
| 2026-10-11 | 463 | 233 | 0.503 | 7 | 953.1 | 2.059 |
| 2026-10-18 | 486 | 221 | 0.455 | 7 | 917.1 | 1.887 |
| **2026-10-25** | **508** | **285** | **0.561** | **7** (now complete) | 1052.8 (n=6) | 2.073 |
| **2026-11-01** | **407** | **216** | **0.531** | **6** | **1011.7 (n=6)** | — (partial) |

The 2026-10-27 run saw the week ending 10-25 only as **412 / 239 over six days** and completed it to
480.7 / 278.8. It is now complete at **508 / 285** (§9).

Because the cohort week is 6/7 again, **the headline comparison in this file is the like-for-like
Mon–Sat block**, which uses no imputed day on either side:

| week ending | Mon–Sat cases | Mon–Sat deaths | d:c | Mon–Sat isolation mean | **Mon–Sat gauge** |
|---|---|---|---|---|---|
| 2026-10-04 | 428 | 190 | 0.444 | 831.83 | **1.944** |
| 2026-10-11 | 375 | 188 | 0.501 | 962.83 | **2.568** |
| 2026-10-18 | 389 | 180 | 0.463 | 913.83 | **2.349** |
| 2026-10-25 | 412 | 239 | 0.580 | 1052.83 | **2.555** |
| **2026-11-01** | **407** | **216** | **0.531** | **1011.67** | **2.486** |

Cohort-week increments:

| date | dow | cases | deaths | isolation | recovered |
|---|---|---|---|---|---|
| 2026-10-26 | Mon | +81 | +41 | 999 | 2708 |
| 2026-10-27 | Tue | +52 | +32 | 936 | 2749 |
| 2026-10-28 | Wed | +81 | +32 | 1052 | 2766 |
| 2026-10-29 | Thu | +77 | +34 | 1101 | 2788 |
| 2026-10-30 | Fri | +63 | **cell blank** | 1002 | 2803 |
| 2026-10-31 | Sat | +53 | ⎱ +77 over 10-30+10-31 | 980 | 2824 |
| **6-day total** | | **407** | **216** | mean **1011.7** | |

Case flow is **flat for a third week**: 407 / 6 = **67.8 per day** against 412 / 6 = **68.7** last
week (Mon–Sat, like for like), **−1.2%**. Death flow is **down 9.6%**: 216 / 6 = **36.0 per day**
against 239 / 6 = **39.8**.

### 3.1b Completing the missing Sunday — the bimodality has resolved

The CSV carries **fractions** and does not depend on this; the completion enters only the
implied-count arithmetic (§7) and the trend views below. Last run found the Sunday factor (Sunday
increment ÷ its own week's Mon–Sat mean) **bimodal** and refused to pick. The third observation
settles it:

| Sunday | cases increment | ÷ Mon–Sat mean | deaths increment | ÷ Mon–Sat mean |
|---|---|---|---|---|
| 2026-09-27 | +49 | 0.880 | +23 | 0.817 |
| 2026-10-04 | +59 | 0.827 | +34 | 1.074 |
| 2026-10-11 | +88 | **1.408** | +45 | **1.436** |
| 2026-10-18 | +97 | **1.496** | +41 | **1.367** |
| **2026-10-25** | **+96** | **1.398** | **+46** | **1.155** |

Cases: the last three are **1.408 / 1.496 / 1.398**, mean **1.434**, sd **0.054** — a tight, stable
regime, three weeks old. The old regime (0.880, 0.827) was last seen four weeks ago. Deaths: 1.436 /
1.367 / 1.155, mean **1.319**, declining.

**Central factors: cases 1.40, deaths 1.32**, each shrunk slightly toward 1.0 for regime-change
risk, with the range **1.00–1.50** carried. The Saturday tie-break the 2026-10-27 run used is **not**
used: it failed outright last run (Sat 10-24 was 1.358× its Mon–Fri mean, which looked like the
*old* regime, yet the Sunday came in at 1.398×, the *new* one). For the record this week's Saturday
(+53 = **0.749×** its Mon–Fri mean of 70.8) would have pointed the other way; it is ignored.

| | low (1.00) | **central (1.40 / 1.32)** | high (1.50) |
|---|---|---|---|
| completed cases | 474.8 | **502.0** | 508.8 |
| completed deaths | 252.0 | **263.5** | 270.0 |

### 3.1c Four views of the trend (parameter `r`)

| view | cases | deaths |
|---|---|---|
| one week, completed (502.0/508, 263.5/285) | **0.988** | 0.925 |
| like-for-like Mon–Sat (407/412, 216/239) | **0.988** | 0.904 |
| two weeks Mon–Sat (407/389, 216/180) | **1.023/wk** | 1.095/wk |
| four weeks on the previous four (1959.0/1917, 1002.5/922) | **1.005/wk** | 1.021/wk |

The **case** views span **0.988–1.023** — the tightest bracket of 1.00 in this series (it was
0.987–1.059 last run) — so `r` is **held at 1.00**. The **death** views straddle 1.0 (0.904–1.095);
as in every earlier run `r` is shared and case-led, because reading the death report-date moves as
occurrence growth would double-count the same observation against `w_slow`. §4.4 shows the whole
plausible `r` band is worth **0.004 (cases) / 0.006 (deaths)** on the headline.

### 3.2 Day-of-week — the inverted cadence is now the settled one

| | Mon | Tue | Wed | Thu | Fri | Sat | Sun |
|---|---|---|---|---|---|---|---|
| **cases**, 8 weeks ending ≤ 2026-10-04 | 0.933 | 0.955 | 1.116 | 0.983 | 1.046 | **1.113** | **0.854** |
| **cases**, the three weeks ending 10-11 / 10-18 / 10-25 | 1.147 | 0.951 | 0.888 | 0.863 | 0.896 | **0.894** | **1.360** |
| **deaths**, 8 weeks ending ≤ 2026-10-04 | 1.040 | 0.977 | 0.952 | 0.920 | 1.028 | **1.083** | **1.000** |
| **deaths**, the three weeks ending 10-11 / 10-18 / 10-25 | 1.000 | 0.994 | 1.077 | 0.875 | 0.977 | **0.863** | **1.214** |

The 2026-10-27 run described the Sat/Sun cadence as "not a stable, estimable feature of this feed"
and widened the case `w_slow` sd on that ground. With a third consistent Sunday the inverted cadence
is now the better-supported description, and that specific reason for the widening is retired
(§4). Saturday case increments in order remain noisy — 102 (10-03), 64 (10-10), 40 (10-17), 88
(10-24), 53 (10-31) — so the *Saturday* factor is still not a usable tie-break, which is why it is
dropped rather than inverted.

### 3.3 Dispersion — cases back to the low end, deaths measurable on only four days

Raw CV of daily increments, weeks that resolve fully:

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
| 2026-10-11 | — | n/a (10-07/08 gap) | — | n/a |
| 2026-10-18 | 7 | 0.245 | 7 | 0.183 |
| 2026-10-25 | 7 | 0.234 | 7 | 0.138 |
| **2026-11-01** | **6** | **0.200** | — | **n/a (10-30 gap)** |

8-week medians (weeks ending ≤ 2026-10-04): cases **0.183**, deaths **0.160**.

**The like-for-like comparison** (Mon–Sat only, both weeks):

| week ending | cases CV | cases values | deaths CV | deaths values |
|---|---|---|---|---|
| 2026-10-04 | 0.252 | 55 53 76 76 66 102 | 0.167 | 30 28 36 24 38 34 |
| 2026-10-18 | 0.200 | 78 68 65 71 67 40 | 0.146 | 29 31 37 32 26 25 |
| 2026-10-25 | 0.215 | 85 67 61 51 60 88 | 0.141 | 44 41 40 30 46 38 |
| **2026-11-01** | **0.200** | **81 52 81 77 63 53** | **n/a** | **41 32 32 34 — ⎱77** |

**Read it this way.** On **cases**, Mon–Sat dispersion fell 0.215 → **0.200**, the joint-lowest of
the four testable weeks (0.252 / 0.200 / 0.215 / 0.200). That is a small *downward* nudge to
`w_slow`. On **deaths**, the 2026-10-30 rejection leaves only **four** resolvable single-day
increments (41, 32, 32, 34 → CV **0.123**) plus a merged +77 block. The level is still smooth —
below last week's 0.141 and well below the 8-week median 0.160 — but it is measured on four points
instead of six, which is a reason to **widen** the death `w_slow` sd even while cutting its mean.
The standing caution still applies: a *report-date* dispersion statistic bounds the **variance** of
the daily reporting process, not its **mean** (§10.7).

### 3.4 Lumpy backfill — still zero, and the cohort maximum is the weakest yet

Detector: a genuine one-day increment above **2.0× the trailing 7-day median** *and* at least **30
events above it**.

* 4 weeks ending 2026-10-31: cases **0 / 1737 = 0.0%**; deaths **0 / 802 = 0.0%**
* 8 weeks ending 2026-10-31: cases **0 / 3677 = 0.0%**; deaths **0 / 1741 = 0.0%**
* Last flagged dump on either metric: **2026-07-22 — 101 days before the anchor**

Cohort-week maxima:

| metric | largest cohort-week single day | increment | trailing 7-day median | ratio | excess | verdict |
|---|---|---|---|---|---|---|
| cases | Mon 2026-10-26 | **+81** | 67.0 | **1.209** | +14.0 | no flag (needs ratio ≥ 2.0 *and* excess ≥ 30) |
| deaths | Mon 2026-10-26 | +41 | 41.0 | **1.000** | +0.0 | no flag |

The case ratio **1.209** is the **weakest cohort-week maximum in this series** (1.443 last run,
1.426 the run before), and the death maximum sits exactly on its trailing median. Three standing
cautions, all still applied as brakes. (i) These figures remain **lower bounds** on the late share:
only *lumpy* backfill shows up in a report-date series, and diffuse late reports are
indistinguishable from on-time ones — the death-attribution episode of §3.6 is exactly such a
diffuse pathway and the detector is blind to it by construction. (ii) The detector is at n = 6 on
cases and effectively n = 4 on deaths, so it is less powerful than a full week. (iii) The merged
10-30/10-31 death block cannot be tested at all.

### 3.5 The congestion gauge — flat, and the level unchanged

`national_suspected_cases_under_investigation` has had **no value since 2026-08-04** (13393) — now
**88 days** stale. The largest pipeline gauge remains unreadable, and with it the testing-scale-up
confounder (§10.9iii).

`national_suspected_cases_in_isolation` is readable on every day of the cohort week.

* **Like-for-like Mon–Sat path: 1.944 → 2.568 → 2.349 → 2.555 → 2.486.** Week on week the pool falls
  **−3.9%** (1052.83 → 1011.67) while confirmations fall **−1.2%** (412 → 407), so the gauge moves
  **−2.7%**. Both halves move the same way by similar small amounts: that is what "no change in
  queue length" looks like, not de-congestion.
* **The level is unchanged and still high.** Cohort-week readings 999 / 936 / 1052 / 1101 / 1002 /
  980 against the previous week's 1029 / 1041 / 1091 / 1130 / 1018 / 1008 — overlapping ranges. The
  series maximum (1130, 2026-10-22) stands from last week. The four Mon–Sat gauge readings average
  **2.49** against 1.944 for the week ending 10-04.
* **The gauge still has no trend.** 2.568 / 2.349 / 2.555 / 2.486 oscillates about ≈2.49. I have read
  this gauge wrong in **both** directions (up in the 2026-10-13 run, an artefact; down in the
  2026-10-20 run, not persistent) and read a rise last run that has not continued. A flat reading is
  not evidence for a move, so **μ₁ is held** (§4).

### 3.6 Death attribution — the episode is decaying, but the level has not returned

Five signals. Three have retraced, one is still elevated, one is unchanged.

* **Retraced — the cumulative apparent CFR drift is back inside its band.** Week-by-week drift per
  day: −0.000142, +0.000126, −0.000190, +0.000154, −0.000207, **+0.000572** (week to 10-25),
  **+0.000291** (cohort week). The ±0.0006/day band the series had held is restored. *But* the sign
  is **positive for a second consecutive week**, after alternating in each of the five before — the
  signature of deaths still being attributed back onto older case cohorts, just more slowly.
  (The 2026-10-27 run quoted +0.000678/day on its 6-day window 10-18 … 10-24; the comparable
  full-week figure, now that 10-25 is in, is +0.000572.)
* **Retraced — the resolved-outcome CFR resumed improving.** deaths/(deaths+recovered): −0.00366
  (wk to 10-18) → **+0.00203** (wk to 10-25) → **−0.00174** (cohort week).
* **Retraced — recoveries per day rose**, Mon–Sat 20.0 → **23.3**, so the reversal above is not a
  denominator artefact. The **unresolved share** of confirmed cases is still falling and faster than
  ever: −0.00200 → −0.00384 → **−0.00475**.
* **NOT retraced — the report-date death:case ratio.** Mon–Sat: 0.444 / 0.501 / 0.463 / 0.580 →
  **0.531**, against a six-week pre-episode band of **0.455–0.503** (mean 0.481). The **two-week
  pooled Mon–Sat ratio is 0.556**, and the completed 7-day week ending 10-25 came in at **0.561**.
  The episode is now **two weeks long**, which is a materially stronger evidential base than the
  single week that justified last week's move.
* **Unchanged — the structural floor.** 59% of confirmed Ebola deaths occur outside an ETU (CDC MMWR
  75(35)); UKHSA week 43 ties the high community-death share to "the challenges in early case
  detection" (§1.3).

**Reading.** A diffuse retrospective death-attribution episode that was running at full intensity in
the week ending 10-25 is **winding down**, but the week-level death:case ratio has not returned to
its pre-episode band. That is a reason for a **partial** give-back of last week's `w_slow` move, not
a full reversion — and it is the mirror image of the mistake the 2026-10-20 run made in the other
direction (§9).

### 3.7 Cadence, the parser, provenance and re-issues — and one new leading-edge rejection

* **Publication coverage.** Over 2026-10-05 → 2026-10-31, **25 of 27** calendar days carry a usable
  confirmed **case** value and **24 of 27** a usable confirmed **death** value. Sitrep numbering is
  one per day and **unbroken from N°148 = 2026-10-09 to N°170 = 2026-10-31 — twenty-three
  consecutive reports**, every number matching its date offset exactly. Publication lag L (data cut
  before the nominal report date) kept at **U(0.5, 2.0) d**. With day 0 = Mon 2026-10-26 the cuts for
  k ≥ 1 are ≈ **11.75, 18.75, 25.75, 32.75**.
* **The mirror has caught up over last week's single-sourced days.** The GitHub mirror now reaches
  **2026-10-29** (2 days behind the anchor), so **4 of the 6 cohort-week days (10-26 … 10-29) are
  mirror-corroborated** and only **10-30 and 10-31 are parser-only** (N°169, N°170). Last run it was
  4 of 6 parser-only.
* **One new source conflict, and not on a confirmed count.** `github_parser_conflicts` now carries
  **9** entries; the single new one since 2026-10-11 is **2026-10-27**, on
  `national_suspected_cases_in_isolation` (github 936 retained against a degenerate parser 36). No
  confirmed case or death value is in dispute at this cutoff.
* ***** NEW EVENT — the 2026-10-30 confirmed-death value was rejected.** `insp_gap_fallbacks` records
  N°169 (2026-10-30, <https://insp.cd/sitrep-n169-mve-bdbv-30-10-2026/>) returning cumulative
  confirmed deaths **5372**, against **5026** on 10-29 and **5103** on 10-31. That is a +346 jump
  followed by a −269 fall, i.e. non-monotone, so the ingest pipeline **rejected it and left the cell
  blank**; the same report's case value (10414) was accepted. **The repository value — blank — is
  used**, per the data-discipline rule, and no parameter rests on 5372. Three consequences are
  carried: (i) the death channel loses two days of *resolution* (not of mass — the 10-30/10-31 flow
  arrives as one +77 block via cumulative differencing); (ii) the death dispersion statistic is
  measured on four points (§3.3), which widens the death `w_slow` sd; (iii) P(cut = day 6) is held
  at 0.96 rather than higher, because "published" and "ingested" are demonstrably not the same
  event (§4.1).
* **No new sitrep re-issue, for a fourth consecutive week.** `outdated_INSP_reports.csv` still
  carries **5** entries; the last, N°140 → N°141, was logged `moved_at 2026-10-05`, **26 days**
  before the anchor.

### 3.8 The revision triangle — clean for a fourth week

Comparing the current file against every cumulative cell, weekly aggregate and isolation reading
documented in `reasoning/2026-10-27_future-underreporting-full.md` and, for 10-12 … 10-18 where that
file printed only increments, in `reasoning/2026-10-20_future-underreporting-full.md`. **Nothing in
the comparison table is read back out of the current CSV**, so this is a genuine vintage step rather
than a tautology; the 10-12 … 10-18 chain is cumulated forward from the independently documented
2026-10-11 value (9066 / 4381, UKHSA-corroborated and recorded in the metadata conflict log) and
closes on the independently documented 2026-10-18 value (9552 / 4602).

| check | result |
|---|---|
| cumulative confirmed **cases/deaths** at the 14 documented dates 2026-10-11 … 2026-10-24 (28 cells) | **all unchanged** |
| the ten **weekly totals** documented for weeks ending 2026-08-16 … 2026-10-18 (20 values; each is a cumulative-boundary difference, so these test every week-boundary cell back to 2026-08-09 at once) | **all unchanged** |
| `isolation` at 10-12 … 10-24 (13 cells) | **all unchanged** |
| **restatements of any kind, across all 61 checked cells and aggregates** | **0** |
| **back-fills** (a cell absent at the prior vintage, present now) | **0** |
| 2026-10-07 / 10-08 confirmed values | **still absent** — 24 and 23 days after the fact |
| **new absences** | **1 — the 2026-10-30 deaths cell (§3.7), a rejection at the leading edge, not a restatement of anything previously published** |

**Reading.** Four consecutive clean vintage steps is the strongest evidence in this file that the
*counter* is not being restated at the leading edge, and it is the main reason the case `w_slow`
mean comes down. Against it stand three facts that keep the `w_slow` floor in place: the
retrospective ingest channel is demonstrably **live** (2026-10-03 was back-filled three weeks ago),
the 10-07 / 10-08 resolution loss now looks **permanent**, and a *new* leading-edge cell was lost
this week.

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
`r`. Every parameter is drawn — **400 000 Monte-Carlo draws, seed 20261103** — so the published
intervals are genuine delay uncertainty, not Poisson noise.

| | DRC cases | DRC deaths |
|---|---|---|
| μ₁ (median, 90%) | **7.8 d (5.8–10.6)** *held* | **5.6 d (3.3–8.4)** *held* |
| c₁ | 0.65 | 0.70 |
| μ₂ (median, 90%) | 24.0 d (15.0–36.0) *held* | 20.5 d (13.0–31.5) *held* |
| c₂ | 0.50 | 0.55 |
| **w_slow (mean, sd)** | **0.172 (0.081)** ← 0.178 (0.086) | **0.418 (0.128)** ← 0.435 (0.124) |
| w_never (mean, sd) — *imported, §4.2* | **0.440 (0.0979)** ← 0.457 (0.0933) | **0.282 (0.0967)** ← 0.282 (0.0951) |
| report availability | daily; horizon-0 cut day **6 w.p. 0.96, 5 w.p. 0.04**; lag U(0.5, 2.0) d | same |
| within-week growth r | **1.00 (0.87–1.14)** *held* | same |
| **implied mean delay** | **10.59 d** (MC median 10.57, 90% 7.72–14.90) ← 10.68 | **11.83 d** (MC median 11.80, 90% 7.69–18.49) ← 12.08 |

**Where each move comes from — and where the deliberate non-moves come from.**

* **Cases, μ₁ HELD at 7.8 d (band 5.8–10.6 held).** The congestion gauge gave no signal in either
  direction: like-for-like Mon–Sat 2.555 → **2.486** (−2.7%), with the pool −3.9% and confirmations
  −1.2%, i.e. both halves moving the same way by similar amounts (§3.5). The *level* stays elevated
  (four-week Mon–Sat mean 2.49 against 1.944 for the week ending 10-04) and that level is already
  what 7.8 d encodes. Holding is the disciplined response: I have read this gauge wrong in both
  directions in the last three runs, and Beesley et al. (2022) counsel against chasing short runs of
  movement in an indirectly identified parameter. **A flat reading is not evidence for a move.**
* **Deaths, μ₁ HELD at 5.6 d.** The pending-pool gauge is shared between the metrics.
* **Cases, `w_slow` 0.178 → 0.172 (sd 0.086 → 0.081).** A small cut, and a partial give-back of last
  week's sd widening. Five measurements point the same way:
  * like-for-like Mon–Sat case CV 0.215 → **0.200**, joint-lowest of the four testable weeks;
  * the dump detector still flags **0.0%** at 4 and 8 weeks; the last flagged dump is **101 days**
    old; and the cohort week's largest single day (+81, Mon 10-26) has ratio **1.209** / excess +14,
    the **weakest cohort maximum in this series**;
  * the vintage step is clean for a **fourth** consecutive week — **61** documented cells and
    aggregates, **0** restatements, **0** back-fills;
  * **no new sitrep re-issue for a fourth week** (log still 5, last moved 26 days before the
    anchor), and the one new github/parser conflict since 10-11 is on `isolation`, not on a
    confirmed count;
  * **four independent external exact corroborations on both metrics** at or adjacent to the cohort
    week — UKHSA at 10-25 and ECDC at 10-26, 10-27 and 10-28 — and last week's recorded 10-death
    ECDC disagreement did **not** propagate (§1.3).

  And the specific reason last week's sd was widened is retired: the Sat/Sun cadence **is** a stable
  estimable feature after all, with three consecutive Sunday factors 1.408 / 1.496 / 1.398 (mean
  1.434, sd 0.054).
  **Brakes (why only −0.006, and why the sd does not return to the 0.078 of two runs ago):** the
  cohort week still has no Sunday, so the weekend-merge decomposition still cannot be computed *on
  the cohort itself*; a **new** leading-edge ingest failure appeared this vintage (§3.7); and ECDC's
  "under continuous review and harmonisation … counts may be revised" caveat resurfaced at this
  retrieval after being absent at last run's. §4.5a measures this whole move at **−0.0003** on the
  case headline — it matters for the interval, not the median.
* **Deaths, `w_slow` 0.435 → 0.418 (sd 0.124 → 0.128) — a partial give-back, about 40% of last
  week's +0.043.** Three of the four signals that drove that move have retraced (§3.6): the
  cumulative-CFR drift back inside the ±0.0006/day band (+0.000572 → +0.000291/day); the
  resolved-outcome CFR resuming improvement (+0.00203 → −0.00174); recoveries/day up 20.0 → 23.3,
  with the unresolved share falling faster than ever (−0.00475).
  **Why the cut is partial and not a reversion to 0.392:**
  * the report-date death:case ratio has **not** returned to its band — Mon–Sat **0.531** against a
    pre-episode band of 0.455–0.503, with a **two-week pooled 0.556** and the completed week ending
    10-25 at **0.561**. The episode is two weeks long, which is a stronger evidential base than the
    single week behind last week's move;
  * the cumulative-CFR drift is positive for a **second consecutive** week after alternating sign
    for five;
  * **last week's own lesson applies symmetrically.** The 2026-10-20 run cut this parameter on one
    week of retracing brakes and was wrong within seven days (§9). Cutting the whole way now on the
    same kind of evidence would repeat that error with the sign flipped;
  * the structural floor is unchanged (59% of confirmed deaths outside an ETU).

  **sd widened 0.124 → 0.128** for two reasons: the 2026-10-30 rejection leaves only 4 of 6 death
  days resolvable, so the dispersion statistic that calibrates `w_slow` is measured on four points
  (CV 0.123 — still smooth, but weaker evidence); and the two readings of the episode — a genuinely
  heavier retrospective tail versus a backlog being **cleared** (which would imply a *faster*
  pipeline ahead) — remain unresolvable on the permitted evidence, and this week's retracement is
  exactly what the clearing story predicts. That weight goes into the sd, not into a larger cut.
* **r = 1.00 (90% 0.87–1.14), held.** The case views span 0.988–1.023, the tightest bracket in this
  series. §4.4 shows the headline moves by ≤0.006 across the whole band.

### 4.1 Report-availability grid — the horizon-0 mixture, now at 0.96

Day 0 = Mon 2026-10-26. INSP publishes daily. The report closing week +k has data cut
**6 + 7k − L**, L ~ U(0.5, 2.0) d, for k ≥ 1 ⇒ cuts ≈ 11.75, 18.75, 25.75, 32.75.

For **k = 0** the model must again place a probability, because `anchor_date` (2026-10-31) is one day
**before** `current_week_ending` (2026-11-01) and the report that closes the cohort week — expected
to be **N°171 dated 2026-11-01** — is not in the repository. Evidence that the cut is day 6:

* sitrep numbering is daily and unbroken from **N°148 (2026-10-09) to N°170 (2026-10-31)** —
  twenty-three consecutive reports, every number matching its date offset exactly;
* **three consecutive Sundays are now confirmed published and in the feed**: N°150 (10-11), N°157
  (10-18) and N°164 (10-25);
* decisively, **last run made this exact bet at P = 0.93 for N°164 and it resolved correctly.** The
  series now carries 2026-10-25 at 10060 / 4887, the numbering leaves no gap between N°163 (10-24)
  and N°166 (10-27), and **UKHSA week 43 independently reports 10060 / 4887 "as of 25 October
  2026"**.

**P(cut = day 6) = 0.96, P(cut = day 5) = 0.04**, up from 0.93/0.07. The residual is not zero
because the feed has twice failed to deliver a day whose report existed (2026-10-07 / 10-08) and
has now once **rejected** a leading-edge value (2026-10-30): "published" and "ingested" are not the
same event, and horizon 0 depends on the first while the repository shows only the second. §4.4
prices the whole assumption: the gap between a certain day-6 cut and a certain day-5 cut is
**0.0207 (cases) / 0.0304 (deaths)**, and the published 0.96/0.04 mixture sits **0.0008 / 0.0013**
above the certain-day-6 column (it was 0.0014 / 0.0022 last run). Later horizons are not slipped —
a one-day cadence hiccup is immaterial against a 7-day step.

### 4.2 `w_never` is imported, not fitted

Medians taken **verbatim** from `forecasts/underreporting/2026-11-03_full.csv`
(`quantity = underreporting_rate`): **DRC cases 0.440** (90% 0.264–0.586), **DRC deaths 0.282**
(90% 0.143–0.461). Normal-equivalent sd = (hi90 − lo90)/3.29 = **0.0979** and **0.0967**.

That file carries `forecast_date` 2026-11-03 and `anchor_date` **2026-10-31** — identical to this
run's anchor — so **no staleness widening is applied** (inflation ×1.000) and the §8 bridge is exact
up to the right-skew of the Beta draws. It appeared in the working tree while this run was in
progress (five other forecasting agents run concurrently here), so the version used is pinned by
md5 `cf5051ce2d0d13a64eeee0d8f16a6080`; the script prefers a same-date file and falls back to the
newest with a 1.15-per-week sd inflation if none exists. Realised Monte-Carlo medians: **0.439 /
0.275**.

**Direction.** **Cases down materially, 0.457 → 0.440**; deaths essentially unchanged (0.282 →
0.282, with the sd a hair wider). The case move matters here: §4.5b shows it is responsible for
**almost the whole** of this week's change in the case headline and for **all** of the change in
cases' `still_+4`. Neither is re-argued in this file; both are that estimator's own output on its
own evidence, and the two forecasts are produced concurrently without seeing each other.

### 4.3 Resulting weekly PMF and the mapping to the published quantities

q_j = P(an occurrence-week event is *first* reported in report-week j), at central parameters
(r = 1.00, before the w_never factor, with the horizon-0 cut at its mixture expectation):

| j (weeks after the occurrence week) | 0 | +1 | +2 | +3 | +4 | +5 |
|---|---|---|---|---|---|---|
| DRC **cases** q_j | **0.084** | 0.453 | 0.267 | 0.100 | 0.046 | 0.024 |
| *(2026-10-27 run)* | *0.083* | *0.452* | *0.267* | *0.101* | *0.047* | *0.025* |
| DRC **deaths** q_j | **0.109** | 0.408 | 0.213 | 0.119 | 0.073 | 0.041 |
| *(2026-10-27 run)* | *0.104* | *0.402* | *0.214* | *0.123* | *0.076* | *0.042* |

Both q₀ and both q₁ rise and both tails thin: the case tail q₃+q₄+q₅ falls **0.173 → 0.170** and the
death tail **0.241 → 0.233**. That is the shape a slightly faster pipeline produces — the same mass,
delivered a little sooner — and on cases the change is almost nil, as a flat gauge and a small
`w_slow` cut should produce.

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
| DRC cases | 0.046 | 0.297 | 0.447 | 0.504 | 0.530 |
| DRC deaths | 0.075 | 0.365 | 0.522 | 0.608 | 0.659 |

*Sanity.* The central-parameter product q₀ × (1 − w_never) = 0.084 × 0.560 = **0.0470** for cases
against a realised median of 0.046; deaths 0.109 × 0.718 = **0.0783** against 0.075. Both
Monte-Carlo medians sit a little lower because the w_never Beta is right-skewed.

**Why the medians satisfy the identities only approximately.** Median(1 − C₀) = 1 − median(C₀) and
median(1 − C₄) = 1 − median(C₄) are exact, but the median of a sum of increments is not the sum of
their medians. For cases: median(C₄) − median(C₀) = 0.530 − 0.046 = **0.484**, whereas the four
published `late_report_fraction` medians sum to 0.249 + 0.146 + 0.054 + 0.024 = **0.473** — a gap of
**0.011**. For deaths: 0.659 − 0.075 = **0.584** against 0.286 + 0.150 + 0.081 + 0.048 = **0.565**, a
gap of **0.019**. Both are 1–2% of the headline and are the Jensen-type quantile gap the task
anticipates; the self-check tolerance is 0.025, and the realised worst per-horizon gap is 0.011 /
0.019.

### 4.4 Sensitivity of the headline

All variants share one RNG stream (seed 20261103 + 7), so their absolute level sits a little off the
published medians, which use the main run's stream; **the differences are the meaningful part.**

| | r = 0.87 | **r = 1.00** | r = 1.14 |
|---|---|---|---|
| cases `unreported_this_week` | 0.9518 | **0.9538** | 0.9556 |
| deaths `unreported_this_week` | 0.9216 | **0.9246** | 0.9273 |

| | cut = day 6, certain | **published: 0.96 / 0.04 mixture** | last run's 0.93 / 0.07 | cut = day 5, certain |
|---|---|---|---|---|
| cases `unreported_this_week` | 0.9529 | **0.9537** | 0.9543 | 0.9736 |
| deaths `unreported_this_week` | 0.9233 | **0.9246** | 0.9256 | 0.9537 |

The whole plausible r band is worth **0.0038 (cases) / 0.0057 (deaths)**. **The horizon-0 cut remains
the largest single unresolved *fact* in the forecast**, though it is smaller than it was: the
certain-day-6 to certain-day-5 span is **0.0207 / 0.0304**, and the published mixture now sits only
**0.0008 / 0.0013** above the day-6 column (0.0014 / 0.0022 last run). If the Sunday 2026-11-01
sitrep turns out not to have been published, the right headline is ≈0.974 (cases) / ≈0.954 (deaths),
inside this run's published 90% interval on both metrics.

### 4.5 What this week's revision is worth, and how the week-on-week change splits

*(a) Attribution of the parameter revision* — `unreported_this_week`, common RNG stream:

| variant | cases | Δ vs published | deaths | Δ vs published |
|---|---|---|---|---|
| **published** (w_slow 0.172/0.418, μ₁ 7.8/5.6, r 1.00, 0.96/0.04 cut) | **0.9537** | — | **0.9246** | — |
| `w_slow` held at the 2026-10-27 values (0.178 / 0.435) | 0.9541 | **+0.0003** | 0.9266 | **+0.0020** |
| the 2026-10-27 parameters entirely | 0.9541 | **+0.0003** | 0.9266 | **+0.0020** |
| 2026-10-27 parameters **+ r + its 0.93/0.07 cut** | 0.9547 | **+0.0010** | 0.9275 | **+0.0028** |

The second and third rows coincide because **μ₁ did not move on either metric this week** — the
only parameter change this file makes is to `w_slow` (mean and sd). So the whole of this run's own
revision is worth **−0.0010 (cases) / −0.0028 (deaths)**, split as: `w_slow` **−0.0003 / −0.0020**,
and the horizon-0 cut going 0.93 → 0.96 **−0.0007 / −0.0008** (r did not move).

*(b) Week-on-week decomposition*, three points on this run's machinery (common stream, seed + 11):

| | cases: unrep / still_+4 / recoverable | deaths: unrep / still_+4 / recoverable |
|---|---|---|
| 2026-10-27 params, r, cut + its own `w_never` | 0.9561 / 0.4870 / 0.4581 | 0.9275 / 0.3444 / 0.5659 |
| **new params / cut** + the 2026-10-27 `w_never` | 0.9551 / 0.4860 / 0.4582 | 0.9245 / 0.3416 / 0.5652 |
| new params / cut + **new (2026-11-03) `w_never`** | 0.9538 / 0.4697 / 0.4724 | 0.9244 / 0.3418 / 0.5652 |

The first row reproduces the 2026-10-27 published medians (0.956 / 0.487 / 0.458 and 0.928 / 0.345 /
0.566) to within 0.001, which validates that the only differences between the two runs are the
`w_slow` parameters, the horizon-0 cut and the imported `w_never`. Reading down the columns:

* **cases `unreported_this_week`**: parameters/cut **−0.0010**, imported `w_never` **−0.0013** →
  net **−0.002**. **The majority of the case move is the other model's**, not this one's.
* **cases `still_+4`**: parameters **−0.0010**, imported `w_never` **−0.0163** → net **−0.017**.
  **Essentially all of it is the imported permanent-undercount median falling 0.457 → 0.440.**
* **cases recoverable share**: parameters **+0.0001**, imported **+0.0142** → net **+0.014**. The
  same import that lowers the permanent column raises the recoverable one, by construction.
* **deaths `unreported_this_week`**: parameters **−0.0030**, imported **−0.0001** → net −0.003.
  **Essentially all ours.**
* **deaths `still_+4`**: parameters **−0.0028**, imported **+0.0002** → net −0.003.
* **deaths recoverable share**: **−0.0007**, i.e. flat at 0.565.

**The two channels moved for opposite reasons this week.** The case numbers moved because the
*permanent-undercount* estimate fell; the death numbers moved because *this* model's slow-pathway
weight fell. A reader comparing only the two headlines (0.956 → 0.954, 0.928 → 0.925) would see two
similar small declines and miss that they have almost nothing in common.

---

## 5. Results

| metric | `unreported_this_week` (median) | 50% | 90% | `late_report_fraction` +1 / +2 / +3 / +4 | `still_unreported_fraction` +1 / +2 / +3 / +4 |
|---|---|---|---|---|---|
| **DRC cases** | **0.954** | 0.938–0.966 | 0.910–0.979 | 0.249 / 0.146 / 0.054 / 0.024 | 0.703 / 0.553 / 0.496 / **0.470** |
| **DRC deaths** | **0.925** | 0.897–0.946 | 0.845–0.968 | 0.286 / 0.150 / 0.081 / 0.048 | 0.635 / 0.478 / 0.392 / **0.341** |

The **recoverable** share of the missing mass — Σ late(+1..+4) — is **0.472** of the true case cohort
and **0.565** of the true death cohort (was 0.458 / 0.566). Of that recoverable mass, cases arrive
**84% within two weeks** (0.249 + 0.146 = 0.395 of 0.472) and deaths **77%** (0.436 of 0.565),
against 83% / 76% last run. Both channels backfill marginally faster than last week.

**How to read the two headline numbers.** ~95% of the week's true cases and ~93% of its true deaths
were not in the sitrep that closed the week (expected N°171, 2026-11-01). That is *not* a claim that
the surveillance system missed them: about **0.44** of the case cohort and **0.28** of the death
cohort is the imported permanent never-captured fraction (a different model's output, §8), and most
of the rest is simply the ordinary onset → detection → confirmation → publication lag applied to
events that in many cases had not yet come to attention when the week closed. A cohort week that
ends on a Sunday is also the *worst* possible observation point for itself: half its onsets are less
than four days old at the cut.

---

## 6. Scope note — why this file is DRC-only

The run contract for 2026-11-03 specifies **DRC only** and exactly 18 data rows, so the Uganda block
that earlier runs in this series carried is out of scope and no Uganda row is written. Nothing in
the underlying situation argues against that: ECDC states the Uganda outbreak has ended. Other
countries (Kenya's nine confirmed cases including two deaths as of 26 October; one case in Nigeria
reported 20 October) enter this pipeline only through the separate spillover forecast and set no
parameter here.

---

## 7. Implied counts (context only — the CSV carries fractions)

Cohort-week report-date flow: **407 cases / 216 deaths over six observed days**, completed for the
missing Sunday at the central factors 1.40 / 1.32 to **502.0 / 263.5** (range 474.8–508.8 /
252.0–270.0, §3.1b). Reports made *during* week W are Σ_k N(W−k)·(1−w_never)·q_k, which under a
geometric occurrence trajectory with weekly factor r is N(W)·(1−w_never)·M with
**M = Σ_k q_k r^(−k)** = **0.975** (cases) / **0.962** (deaths) at r = 1.00. Dividing by M and by the
realised (1 − w_never) medians (0.561 / 0.725):

* **DRC cases:** N_true(week 2026-10-26 → 11-01) ≈ **917**. Of these only ~**42** were in the week's
  own sitrep; ~**228** arrive by 11-08, ~**134** by 11-15, ~**49** by 11-22, ~**22** by 11-29 —
  about **433 late case reports attributable to this one week alone**, surfacing in the INSP sitreps
  of the four weeks to 2026-11-29 on top of those weeks' own on-time flow. ~**431** are still
  missing at +4, of which ~**402** permanently.
* **DRC deaths:** N_true ≈ **378**. ~**29** on time; late ~**108 / 57 / 31 / 18** = about **213 late
  death reports** over the four weeks; ~**129** still missing at +4, ~**104** permanently.
* **CFR cross-check on the implied cohorts:** 378 / 917 = **0.412** against the benchmark
  true-infection CFR p_bench = 0.390 carried from `reasoning/2026-09-15_underreporting-full.md` — a
  **+5.6%** gap, and much the closest reading in the last three runs (+13.3% last week, −10.3% the
  week before). That improvement is the direct consequence of the weekly d:c ratio retracing from
  0.580 toward its pooled value; the four-week pooled Mon–Sat d:c over the weeks ending 10-11 …
  11-01 is **0.520**, which remains the right number to anchor on rather than any single week.
* **Softness.** Across r ∈ [0.87, 1.14] the implied case cohort spans roughly **722–1126** (deaths
  **291–469**), because M = Σ_k q_k r^(−k) is steeply decreasing in r; the Sunday-completion range
  adds a further −5.4% / +1.4% on cases and −4.4% / +2.5% on deaths. The CSV's fractions move by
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
| DRC cases | **0.470** | 0.439 | **0.032** |
| DRC deaths | **0.341** | 0.275 | **0.067** |

The permanent column is **not estimated here** — it is `forecasts/underreporting/2026-11-03_full.csv`
imported so the two forecasts join up (§4.2). In both cases `still_+4 > permanent`, as it must be:
the residual at four weeks is the permanent loss *plus* whatever is still in the pipeline. Because
the import is same-date and same-anchor, the bridge is **exact** this run up to the right-skew of
the Beta draws.

**Reading the change since last week.** On **cases**, `still_+4` fell 0.487 → **0.470**: the
pipeline-beyond-+4 term this model owns was essentially flat (0.031 → **0.032**), and the whole move
is the imported permanent column falling 0.456 → 0.439. On **deaths**, `still_+4` fell 0.345 →
**0.341**, and that *is* this model's own change — the pipeline term fell 0.069 → **0.067** while the
imported permanent column was unchanged at 0.275. §4.5b measures both splits.

Two consequences for anyone combining the outputs:

1. **Do not add the two files' numbers together.** `still_unreported_+4` already *contains* the
   permanent undercount. The marginal information this file adds is the **0.472 / 0.565** recoverable
   share and its weekly shape.
2. **On cases this week, almost nothing in this file moved.** The case headline and `still_+4` both
   fell, but §4.5b shows the cause is the other estimator's revision, not any change in the delay
   model. The place to look for this file's own case signal is the flat q-vector in §4.3.

---

## 9. Scoring the 2026-10-27 forecast, and what changed as a result

No `prior_forecasts/` mount was provided, so the prior was read directly from
`forecasts/future_underreporting/2026-10-27_full.csv` and
`reasoning/2026-10-27_future-underreporting-full.md`, with `reasoning/2026-10-20_*` used for the
earlier vintage.

**(a) What is checkable.** The occurrence-date completeness the prior forecast asserted is *not*
directly observable (§10.1) — the feed is a cumulative report-date counter. Seven things are
checkable, and all seven were checked by `late_reporting_evidence_2026-11-03.py` (its §9 block):

| prior claim | what has since happened | verdict |
|---|---|---|
| Its §7 arithmetic implied a report-date step for the week ending 2026-11-01 of ≈**481 cases / 279 deaths** | Observed Mon–Sat 407 / 216; completed at the central Sunday factors to **502.0 / 263.5** | **Cases +4.4%, deaths −4.4%.** Both inside ±5% — the best *paired* step prediction in this series, and a large improvement on the death side (−27.4% error last run) |
| Its §4.1 bet: **P(the cohort week's closing sitrep N°164, 2026-10-25, exists) = 0.93** | The series now carries 2026-10-25 at **10060 / 4887**; numbering runs N°163 = 10-24 … N°170 = 10-31 with no gap; **UKHSA week 43 independently reports 10060 / 4887 "as of 25 October 2026"** | **Correct, and now externally corroborated.** The day-6 cut was the right call. **This run raises P(day 6) to 0.96** |
| Its §3.1b refusal to resolve the **bimodal Sunday factor** (it used 1.00, carrying 0.852–1.452) | The realised Sunday factor was **1.398** (cases) / 1.155 (deaths) — the new regime for a **third** consecutive week (1.408 / 1.496 / 1.398, sd 0.054). Its completed 480.7 understated the realised 508 by **5.4%** | **The refusal cost ~5% on the implied case cohort.** Three consistent observations now beat a regime last seen four weeks ago: **this run moves the central factor to 1.40 / 1.32** |
| Its **Saturday tie-break** (Sat 10-24 at 1.358× looked like the *old* regime, so it leaned away from the new one) | Sat 10-24 was indeed 1.358×, but Sunday 10-25 came in at 1.398× — **new** regime | **The tie-break failed.** This run drops it entirely rather than inverting it: the Saturday factor's own sequence (1.564 / 0.573 / 1.358 / 0.749) is too noisy to carry weight |
| Its death `w_slow` move **0.392 → 0.435** on four attribution signals | Three of the four retraced: CFR drift back inside band (+0.000291/day), resolved-outcome CFR improving again (−0.00174), recoveries/day up to 23.3. The fourth — the d:c ratio — did **not**: Mon–Sat **0.531** against a pre-episode band of 0.455–0.503, two-week pooled **0.556** | **Partly right.** The episode was real and lasted two weeks, which the move captured; its *intensity* was over-extrapolated. **Death `w_slow` 0.435 → 0.418**, a ~40% give-back |
| Its μ₁ move **+0.2 d on a rising congestion gauge** (Mon–Sat 2.349 → 2.555) | The gauge went to **2.486**, −2.7%, with pool and confirmations both down ~1–4% | **Neither confirmed nor refuted — the gauge is flat.** Its own uncertainty #3 said the whole sequence may be noise about ≈2.35, and that is still the best description. **This run holds μ₁** rather than moving it again |
| Its uncertainty #5: the anchor row was parser-only and **ECDC disagreed by 10 deaths** at 2026-10-24 | The mirror advanced to 2026-10-29; ECDC's dated updates match the repository **exactly** at 10-26, 10-27 and 10-28 on **both** metrics; UKHSA matches at 10-25 | **Resolved in the repository's favour.** The gap did not propagate. Four exact external corroborations, zero disagreements — this is part of why case `w_slow` comes down |

**(b) What I changed because of it.**

* **I resolved the Sunday factor instead of straddling it.** Last run's refusal was defensible on two
  observations; on three consecutive observations with sd 0.054 it is not. The central factor moves
  to 1.40 (cases) / 1.32 (deaths) and the discredited Saturday tie-break is dropped, not re-weighted.
* **I applied last week's "don't chase one week" lesson symmetrically — to a cut.** The temptation
  this week was to reverse the death `w_slow` move in full, because three of its four signals
  retraced. That is structurally the same mistake the 2026-10-20 run made. I cut ~40% and put the
  rest of the uncertainty into a wider sd.
* **I held a parameter rather than moving it on a flat reading.** μ₁ has moved in each of the last
  three runs on a gauge that oscillates with no trend. A −2.7% step is not information. Holding is
  the only reading of §3.5 that does not require believing the gauge twice in a row.
* **I let a resolved uncertainty narrow something.** Last run widened the case `w_slow` sd
  specifically because the Sat/Sun cadence "is not a stable, estimable feature". It now is. When the
  stated reason for a widening is retired by observation, the widening should be partly given back,
  and it is — but only partly, because a *new* leading-edge failure appeared.
* **I recorded a new event type and refused to let it move a surveillance parameter.** The
  2026-10-30 death rejection is an *ingest* failure in the repository's own pipeline, not evidence
  about the DRC surveillance system's reporting delay. It therefore widens the death sd (because it
  degrades my *measurement*) and caps P(cut = day 6) at 0.96 (because it shows published ≠ ingested),
  but it does **not** move `w_slow`'s mean. Earlier runs in this series were less careful about that
  distinction.
* **I strengthened the vintage check with a second prior write-up.** The 2026-10-27 file summarised
  10-12 … 10-18 without printing the cells; the 2026-10-20 file printed the increments. Chaining them
  from an independently documented endpoint at each end lifts the check from 46 to **61** cells and
  aggregates.

**(c) Other material differences vs 2026-10-27:**

| quantity | 2026-10-27 | 2026-11-03 | driver |
|---|---|---|---|
| anchor / staleness | 2026-10-24 / 3 d | **2026-10-31 / 3 d** | 7 new sitrep-days |
| cohort observability | 6/7 flow, 6/6 resolvable | **6/7 flow; cases 6/6, deaths 4 single + 1 merged** | the 2026-10-30 death rejection |
| weekly flow, cases / deaths | 412 / 239 over 6 d, completed 480.7 / 278.8 | **407 / 216 over 6 d**, completed **502.0 / 263.5** | the Sunday factor moves to 1.40 / 1.32 |
| like-for-like Mon–Sat flow | 412 / 239 | **407 / 216** | cases −1.2%, deaths **−9.6%** |
| weekly d:c, Mon–Sat | 0.580 | **0.531** (two-week pooled 0.556) | the episode decays |
| cumulative-CFR drift per day | +0.000678 (6-day) / +0.000572 (full week) | **+0.000291** | back inside ±0.0006 |
| resolved-outcome CFR change | +0.00110 (6-day) / +0.00203 (full week) | **−0.00174** | improving again |
| unresolved-share change | −0.0051 | **−0.00475** | still falling fast |
| recoveries/day, Mon–Sat | 20.0 | **23.3** | up |
| case CV, Mon–Sat like-for-like | 0.215 | **0.200** | joint-lowest of four weeks |
| death CV | 0.141 (6 days) | **0.123 (4 days)** | smooth, but weaker evidence |
| lumpy backfill measured | 0.0% at 4 and 8 wk; max ratio 1.443 / 1.419 | **0.0% at 4 and 8 wk**; max ratio **1.209 / 1.000** | weakest cohort maximum in the series |
| congestion gauge (Mon–Sat) | 2.555 (+8.8%) | **2.486 (−2.7%)** | flat |
| vintage step | 0 restatements / 51 cells, 0 back-fills | **0 / 61, 0 back-fills** | fourth clean week |
| new absences at the leading edge | 0 | **1 (2026-10-30 deaths, rejected)** | parser returned 5372 |
| sitrep re-issues | 0, third week running | **0, fourth week running** (log 5, 26 d before anchor) | — |
| parser state | mirror 3 d behind; 4 of 6 cohort days parser-only | **mirror 2 d behind; 2 of 6 parser-only** | mirror caught up |
| external corroboration | ECDC 10-19, 10-20 exact; 10-24 deaths differ by 10 | **UKHSA 10-25 and ECDC 10-26 / 10-27 / 10-28 all exact on both metrics; no disagreement** | — |
| r | 1.00 (0.87–1.14) | **1.00 (0.87–1.14)** *held* | case views span 0.988–1.023 |
| cases w_slow / μ₁ | 0.178 / 7.8 | **0.172 / 7.8** | §4 |
| deaths w_slow / μ₁ | 0.435 / 5.6 | **0.418 / 5.6** | §4 |
| implied mean delay, cases / deaths | 10.7 / 12.1 d | **10.6 / 11.8 d** | deaths back **inside** the 11.0–11.9 d band |
| horizon-0 cut | day 6 w.p. 0.93 | **day 6 w.p. 0.96** | last run's bet resolved correctly |
| w_never, cases / deaths | 0.457 / 0.282 | **0.440 / 0.282** (md5 `cf5051ce…`) | same-anchor import |
| cases `unreported_this_week` | 0.956 (90% 0.914–0.980) | **0.954 (90% 0.910–0.979)** | params/cut −0.001, imported −0.001 |
| deaths `unreported_this_week` | 0.928 (90% 0.851–0.970) | **0.925 (90% 0.845–0.968)** | params −0.003, imported −0.000 |
| cases / deaths `still_+4` | 0.487 / 0.345 | **0.470 / 0.341** | cases: almost entirely the import |
| recoverable share, cases / deaths | 0.458 / 0.566 (83% / 76% within 2 wk) | **0.472 / 0.565 (84% / 77%)** | cases: the import; deaths: flat |
| implied CFR vs p_bench 0.390 | 0.442 (+13.3%) | **0.412 (+5.6%)** | the d:c retracement |
| draws / seed | 400k / 20261027 | 400k / **20261103** | — |

---

## 10. Main uncertainties

1. **Still no reference-time reporting triangle.** The only triangle this repository contains is
   indexed by data **vintage**, not by onset or death date, and its development factors on the two
   metrics that matter are exactly 1.000 because the counter is cumulative (§3.8). So it
   simultaneously establishes the structural assumption and proves that the report-date series
   carries **no direct information about occurrence-date completeness**. The delay PMF can be
   *constrained*, never *estimated*. This remains the single largest source of uncertainty.
2. **The death episode's two readings are still not separable, and this week's data fit both.** I
   read the two-week elevated d:c as evidence that the slow retrospective pathway carries real
   weight (`w_slow` stays well above its pre-episode 0.392). The alternative is that a death backlog
   was **cleared** over two weeks and is now nearly exhausted, which would mean the pipeline ahead is
   *faster* and `w_slow` should go back to ≈0.392. **This week's retracement is exactly what the
   clearing story predicts**, which is why the cut is real but partial and the sd is wider. A reader
   who takes the clearing view should hold death `w_slow` at 0.392, which subtracts about **0.003**
   from the death headline and about **0.009** from the recoverable share (scaling §4.5a). **Nothing
   in the permitted evidence can distinguish the two**: that would need deaths indexed by date of
   death.
3. **The congestion gauge is flat, which is not the same as informative.** Mon–Sat: 2.568 / 2.349 /
   2.555 / 2.486, about ≈2.49 with no trend. Holding μ₁ is the honest response to a flat reading, but
   it also means μ₁ = 7.8 / 5.6 now rests on a *level* argument (the Mon–Sat pool is ~22% above its
   early-October level) that has never been tested against an occurrence-date series. A reader who thinks
   the whole sequence is noise about ≈2.2 should take μ₁ back to 7.6 / 5.4, worth about
   **−0.002 / −0.003** on the headlines.
4. **The horizon-0 cut is unobserved again.** The certain-day-6 to certain-day-5 span is **0.0207
   (cases) / 0.0304 (deaths)** — still larger than this week's entire parameter revision. I put 0.96
   on the Sunday sitrep existing, which is better supported than last week's 0.93 (that bet
   resolved correctly, three Sundays are now confirmed, and the daily run is 23 reports long), but it
   is a probability, not an observation. The 2026-10-30 rejection is a live reminder that a report
   can exist and still not reach this repository.
5. **The 2026-10-30 parse is unexplained.** The metadata records that N°169 returned cumulative
   confirmed deaths of 5372 against 5026 the day before and 5103 the day after, and that the value
   was rejected. I cannot say whether that was a parse error, a transient restatement in the sitrep
   itself, or a different quantity picked up from the page. I used the repository's blank, which is
   the conservative choice, and it costs resolution rather than mass. But if 5372 were ever
   substantiated it would be a **+346 single-day death step** — by far the largest in this series and
   a clear dump flag — which would argue for a much higher death `w_slow`, not a lower one. Nothing
   in the permitted evidence lets me test it.
6. **Two of the six cohort-week days are parser-only** (10-30, 10-31), including the anchor row, and
   the mirror stops at 10-29. ECDC's two-day lag means its newest figure (data to 10-28) does not
   reach them either. The leading edge of every run in this series is single-sourced; this run's
   exposure is smaller than last run's (2 days rather than 4) but not zero.
7. **Dispersion is not the same as lateness.** A report-date variance statistic bounds the
   variability of the daily reporting process and is strictly silent on its mean. Everything
   `w_slow` does rests on batchiness in *publication*, which is only a proxy for batchiness in
   *ascertainment*. This week the case channel's evidence is almost entirely of this kind, and the
   death channel's is a *ratio* argument (§3.6) that the dispersion statistic cannot corroborate.
8. **Most of `still_+4` is another model's number** — ~0.44 of the case cohort and ~0.28 of the
   death cohort (§4.2, §8). On cases this week that import accounts for essentially the **whole**
   published change, so the case `still_+4` says more about the undercount estimator than about this
   delay model. The import is same-date and same-anchor so there is no staleness caveat, yet the two
   estimates were produced concurrently and neither saw the other's output; if that file is revised
   after this run, this file's `still_+4` should be read as conditional on the version named by md5
   in §4.2.
9. **What the permitted evidence does not let me assess at all.**
   (i) **Onset-to-report gaps directly** — there is no line list and no onset-date series anywhere in
   the repository, so the whole delay *shape* is literature-constrained rather than measured. In
   particular I cannot measure the *date of death* distribution, which is exactly what §3.6's
   argument would need to be decisive.
   (ii) **Sub-national heterogeneity** — WHO states plainly that "the aggregate national trend
   conceals substantial variation … across affected provinces and health zones", across eight
   affected provinces. Newly affected peripheral zones almost certainly have much longer delays, but
   the repository holds only national aggregates, so this file forecasts a single national mixture
   and cannot decompose it. In particular I cannot test whether the death-attribution episode was a
   national phenomenon or one province's data-cleaning exercise — nor whether its decay is genuine
   or simply that exercise finishing.
   (iii) **Testing scale-up** — `national_suspected_cases_under_investigation`, the only gauge of
   testing volume, has been dead for **88 days**, so the confounder that would both accelerate
   catch-up *and* surface older backlog is entirely unobservable. It bears directly on §10.3: a
   testing expansion would raise the isolation stock *and* the confirmation count together, and I
   cannot test how much of the 2.49 plateau is that.
   (iv) **What the one re-issue changed** — the repository logs that N°140 was superseded but not
   what either version said.
   (v) **Why 10-07 / 10-08 failed to parse while 10-03 was recovered** — the metadata records the
   degenerate 4 / 2 values but not the cause.

---

## 11. Self-check

Run: `/usr/bin/python3.13 reasoning/code/late_reporting_selfcheck_2026-11-03.py` — **20/20 checks
pass** (exit 0).

* header byte-identical to the required schema; **18 data rows**; `country` = DRC only;
  `forecast_date` = 2026-11-03 on every row
* `anchor_date` = **2026-10-31** and `current_week_ending` = **2026-11-01** re-derived from
  `data/processed/DRC_numerical_data_daily.csv`, not taken from the CSV, and matched against it
* `horizon_week_ending` = `current_week_ending` + 7k on every row, and the +1..+4 values are the four
  Sundays strictly after forecast_date (2026-11-08 / 11-15 / 11-22 / 11-29, i.e. `days_from_anchor`
  8 / 15 / 22 / 29 as the runtime contract requires); the 2 × (1 + 4 + 4) grid is exactly complete
* every fraction ∈ [0, 1] and printed to exactly 3 dp
* `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all 18 rows
* `still_unreported` non-increasing in k, and ≤ `unreported_this_week`, **at every one of the 19
  quantile levels** (guaranteed pathwise by construction, verified numerically)
* median coherence: |Σ late(+1..+4) + still_+4 − unreported| = **0.011** (cases) / **0.019**
  (deaths), and the worst per-horizon `still_+k = unreported − Σ_{j≤k} late_+j` gap is **0.011** /
  **0.019** — within the 0.025 tolerance, with the exact arithmetic of the gap given in §4.3
* the run is reproducible: re-running `late_reporting_nowcast_2026-11-03.py` leaves the CSV md5
  unchanged at `db7cd8d14142e2d33cef795722b937c6`
* every current-outbreak figure traces to `data/processed/` or `forecasts/`; every web input is
  cited with a URL and a retrieval or publication date in §1.2–1.3, and every one was published at
  or before the 2026-11-03T00:00Z cutoff. **No web/repo disagreement survives at this cutoff**:
  UKHSA at 2026-10-25 and ECDC at 2026-10-26 / 10-27 / 10-28 match the repository exactly on both
  metrics, and last run's recorded 10-death ECDC gap at 2026-10-24 did not propagate.
