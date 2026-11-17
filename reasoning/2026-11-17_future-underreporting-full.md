# Reporting-delay / backfill nowcast — 2026 Bundibugyo EVD outbreak (DRC)

**forecast_date:** 2026-11-17
**information cutoff:** 2026-11-17T00:00Z
**current_week_ending:** 2026-11-15 (the latest Sunday on or before forecast_date; cohort week Mon 2026-11-09 → Sun 2026-11-15)
**anchor_date:** 2026-11-14 — cumulative confirmed **11376 cases / 5568 deaths** (INSP sitrep N°184)
**Output CSV:** `forecasts/future_underreporting/2026-11-17_full.csv` — **18 rows, DRC only** (md5 `8c824ae44a419f7bd290eb4d28cfd9f1`)
**Prior run:** `forecasts/future_underreporting/2026-11-10_full.csv` / `reasoning/2026-11-10_future-underreporting-full.md` — scored in §9, used as a prior, not copied. No `prior_forecasts/` mount was provided, so the in-repo prior rounds were read directly.

> **What this is.** A nowcast of *recoverable* reporting delay for the **most recent reporting
> week's occurrence cohort**: of the cases (by symptom-onset date) and deaths (by date of death)
> occurring in **2026-11-09 → 2026-11-15** *that will eventually be reported as confirmed*, what
> fraction was **not** reported by the end of that week, and how that missing mass arrives as
> **late reports** over the four following weeks. It is **not** a four-week count forecast, and it
> **excludes** never-reported cases and deaths — those are the separate underreporting task, whose
> output is imported here as a single parameter and bridged in §8.

---

## Headline — the week a hypothesis became a documented fact

Two things happened, and the second is the largest single piece of new evidence this series has had.

**1. The congestion gauge moved in its numerator for the first time.** Last week the Mon–Sat gauge
(mean suspected-cases-in-isolation stock ÷ weekly confirmations) rose 6.3% and `μ₁` was **held**,
because the whole move decomposed into the denominator. This week it rises **2.643 → 3.274
(+23.9%)** and the decomposition points the other way: on the **Wed–Sat window complete on both
sides** the pending pool goes **1018.0 → 1487.5 (+46.1%)** while confirmations go **252 → 262
(+4.0%)**. The isolation stock set a new series maximum of **1681** (2026-11-14) against a previous
maximum of 1130. `μ₁` therefore moves for the first time in three runs — but only about a quarter of
the way to what a naive Little's-law reading would give (§4).

**2. The 2026-10-30 "scare" the last run retired was a real 314-death retrospective batch.** The
2026-11-10 run recorded the `github_parser_conflicts` entry for 2026-10-30 (sitrep N°169: parser
**5372**, mirror **5058**, mirror retained) as resolved *against* being a dump, and counted that
among five readings behind its case `w_slow` cut. The arithmetic is

> **5372 − 5058 = 314 deaths, exactly.**

and **ECDC's dated update of 3 November 2026** states that, following **data harmonisation**, the
**31 October situation report added 314 deaths to the cumulative totals, all from Ituri**, and that
**the 1 and 2 November reports did not reflect them** — and that "Data reported by DRC on confirmed
cases and deaths are **under continuous review and harmonisation**"
(<https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-11-03>, retrieved
2026-11-17; §1.3). So there *was* a dump; INSP withdrew it; this repository's monotonicity filter
removed it; and the published series does **not** carry it at the anchor. 314 is **≈1.38 weeks** of
national death flow (weekly deaths to 2026-11-08 = 228). A large retrospective death-attribution
backlog is therefore **known to exist and known to be pending**.

Taken with the fact that the three-week retracement of the death:case ratio **has itself retraced**
(Mon–Sat 0.580 → 0.531 → 0.508 → **0.554**, back above the pre-episode band 0.455–0.503), this makes
last week's death `w_slow` cut wrong in direction. It is given back in full and then some.

Net: **cases 0.954 → 0.957**, **deaths 0.923 → 0.933**. Both channels now backfill **more slowly**
than last week — the first run in this series to move in that direction on both metrics.

---

## 1. Sources

### 1.1 Current-outbreak data — repository only

Every current-outbreak figure in this file traces to a file under `data/processed/` or
`forecasts/`. No current-outbreak count was taken from the web; the ECDC and UKHSA figures in §1.3
are corroborations of the in-repo series, never inputs. The one place where a web source says
something the series does not carry is recorded as a **disagreement** in §1.3 and §3.7, and the
repository's value is the one used.

| File | What is used |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC daily cumulative confirmed cases / deaths / recovered / suspected-in-isolation, **2026-05-14 → 2026-11-14 (176 rows**, 7 more than the 2026-11-10 run). The cohort week is bounded on the left by **2026-11-08 (cases 10990, deaths 5354)** and runs to **2026-11-14 = 11376 / 5568**, i.e. **6 of 7 days of flow**. **Every one of the six Mon–Sat days has a row**, so both metrics resolve into **6 single-day increments and no merged blocks** — the first fully resolvable cohort week since the 2026-10-27 run. 2026-11-02 is **still absent**, as are confirmed values at 2026-10-07 / 10-08 |
| `data/processed/DRC_numerical_data_daily_metadata.json` | `github` block: the mirror now reaches **2026-11-14** on all four live columns — **level with the anchor**, so **no cohort-week day is parser-only** and the anchor row itself is mirror-sourced. `insp_fallback`: the direct scrape of **N°184 = 2026-11-14**, `https://insp.cd/sitrep-n184-mve-bdbv-14-11-2026/` (pdf `…/SitRep_N184_14-11-2026_VF.pdf`), which returned **no values** (its `missing_columns` are the three dead suspected-case columns). `insp_gap_fallbacks`: **22** entries (was 23) — N°177 dropped out because the mirror now supplies it, and **no new entry was added**, i.e. no cohort-week day needed a fallback. `github_parser_conflicts`: **11** entries, **zero new** since 2026-11-06 — and the **2026-10-30 / N°169** entry is re-examined in §3.7. `national_cumulative_suspected_cases` / `…_under_investigation` still stop at **2026-08-04**, `…_suspected_deaths` at **2026-07-11** |
| `data/processed/outdated_INSP_reports.csv` | Log of superseded INSP sitreps. **Still 5 entries — no new one, for a sixth consecutive week.** The most recent remains report_date 2026-10-01, N°140, `moved_at 2026-10-05`, i.e. **40 days** before the anchor |
| `forecasts/underreporting/2026-11-17_full.csv` | The dedicated **permanent-undercount** estimator's own 2026-11-17 output, imported verbatim as `w_never` (§4.2). It is **same-date and same-anchor (2026-11-14)**, so **no staleness widening applies**. DRC `underreporting_rate` medians **0.440** (cases) and **0.284** (deaths). md5 `461065488ae97f8a12a4fb7ce1922e94` |
| `forecasts/underreporting/2026-11-10_full.csv` | The previous week's undercount output, used **only** in the week-on-week decomposition of §4.5b, to separate this model's own revision from the imported one |
| `forecasts/future_underreporting/2026-11-10_full.csv`, `reasoning/2026-11-10_future-underreporting-full.md` | The prior round. Its documented cells and aggregates are the earlier **vintage** for the revision check (§3.8), and its step prediction, horizon-0 bet, Sunday-factor rule, death `w_slow` cut, case `w_slow` cut, μ₁ hold and two standing uncertainties are scored in §9 |

Uganda is out of scope: the deliverable is **DRC only** (§6).

**Data quality.** Across all 176 rows: **0 monotonicity violations** on cumulative cases, deaths and
recoveries; **0 ordering violations** (no date has deaths > cases). Publication coverage over
2026-10-19 → 2026-11-14 is **26 of 27** calendar days on **both** metrics — the single gap is
2026-11-02. Feed staleness at forecast_date is **3 days**, as in each of the last four runs.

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
  **m = 7 weeks**. This is the published warrant for letting the delay parameters move each run in
  **either** direction rather than holding a fixed PMF — which is what both channels do here, upward
  this time after three runs of downward drift.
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
  triangle this repository contains. Its software, the CRAN package `baselinenowcast` (version
  0.2.0, published 2026-02-03,
  <https://cloud.r-project.org/web/packages/baselinenowcast/index.html>, re-checked 2026-11-17),
  adds nothing new to the parameters here.
* **Charniga K, Park SW, Akhmetzhanov AR, et al. (2024).** *Best practices for estimating and
  reporting epidemiological delay distributions.* arXiv:2405.08841 — "delays are often right
  truncated when being estimated in real time"; and, the reason the within-week growth `r` is
  carried explicitly, "during a rapidly growing or declining outbreak, overrepresentation or
  underrepresentation, respectively, of recently infected cases in the data can lead to bias".
* **Beesley LJ, Osthus D, Del Valle SY (2022).** *Addressing delayed case reporting in infectious
  disease forecast modeling.* **PLoS Comput Biol** 18:e1010115 — "forecasting models may often
  underestimate the current and future disease burden". Its counsel against chasing short runs of
  movement in an indirectly identified parameter is **why the μ₁ move is a quarter-weight one rather
  than the full Little's-law reading** (§4), and why the band's upper tail is opened instead.

**Magnitude benchmarks for a mature DRC EVD response** (carried; re-checked at this cutoff and
unchanged):

| Source | Verbatim estimate |
|---|---|
| Akhmetzhanov AR, Lee H, Jung SM, Kayano T, Yuan B, Nishiura H (2019), *Analyzing and forecasting the Ebola incidence in North Kivu, DRC, from 2018-19 in real time*, **Epidemics** 27:123–131, doi:10.1016/j.epidem.2019.05.002 | "The mean reporting delay was estimated at **11.6 days (95% CI: 11.3, 11.9)**." Also: "**It should be remembered that the latest count of cases is likely underestimated in real time**" |
| Tariq A, Roosa K, Mizumoto K, Chowell G (2019), *Assessing reporting delays and the effective reproduction number: The Ebola epidemic in DRC, May 2018-January 2019*, **Epidemics** 26:128–133, doi:10.1016/j.epidem.2019.01.003 | "The average reporting delay exhibited **81.1% decline** from a mean of 17.4 weeks … to **3.3 weeks (95% CI 2.7-4.2) in September, 2018**." And "**deliberate attacks on the health care workers has hindered epidemiological surveillance activities, leading to substantial reporting delays**" |
| Mizumoto K, Tariq A, Roosa K, Kong J, Yan P, Chowell G (2019), **Euro Surveill** 24(42):1900588, doi:10.2807/1560-7917.ES.2019.24.42.1900588 | **11.02 d (CI 10.28–11.8), September 2019** — carried as a corroborating magnitude only |

**The three mature-response DRC EVD benchmarks agree at 11.0 / 11.6 / 11.9 d.** All derive from
**weekly** WHO sitreps and so carry up to a week of aggregation lag that does not apply to INSP's
**daily** publication, which is why this file's case mean has sat a little beneath the band.
This run: **10.92 d (cases) / 12.44 d (deaths)** at central parameters (Monte-Carlo medians 10.91 /
12.40), against 10.52 / 11.62 last run. The case mean now sits **inside** the band for the first
time in this series. **The death mean sits above it (12.44 d vs a 11.9 d top).** That is deliberate
and is argued in §4: those benchmarks are *case* reporting delays from the 2018–19 North Kivu
response, and this file's death channel carries an extra retrospective-attribution pathway —
community deaths confirmed post-mortem and attributed back — which the 314-death Ituri harmonisation
documents directly and which a case-confirmation delay does not contain.

### 1.3 Public qualitative context on this outbreak (web) — no figures taken as inputs

* **ECDC, *Ebola disease outbreak in the Democratic Republic of the Congo and Uganda*,
  epidemiological update page, last updated 13 November 2026 16:20** —
  <https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda> (retrieved
  2026-11-17; last updated before the cutoff). As of 12 November 2026 DRC has reported
  **11 197** confirmed cases and **5 471** related deaths, from data **up until 11 November**;
  **eight provinces** affected (Ituri, Nord-Kivu, Sud-Kivu, Tshopo, Haut-Uélé, Bas-Uélé, Sud Ubangi,
  Nord Ubangi). As at the 2026-11-10 and 2026-10-27 retrievals, **the page carries no "under
  continuous review and harmonisation" sentence**; as in those runs I do **not** let its absence
  loosen anything — and §1.3's dated-update page shows the sentence is alive elsewhere on the same
  site.
* **ECDC, the dated-update index for the same event**,
  <https://www.ecdc.europa.eu/en/public-health-events/2026-EIP-00026> (retrieved 2026-11-17). Its
  DRC entries covering and bracketing the cohort week:

  | ECDC update | data up to | ECDC cases / deaths | in-repo series at that date | verdict |
  |---|---|---|---|---|
  | 10 Nov 2026 | 8 Nov | 10 990 / 5 354 | **10990 / 5354** | **exact — and this is the Sunday the last run bet 0.97 on** |
  | 11 Nov 2026 | 9 Nov | 11 042 / 5 387 | **11042 / 5387** | **exact, both metrics** |
  | 12 Nov 2026 | 10 Nov | 11 114 / 5 433 | **11114 / 5433** | **exact, both metrics** |
  | 13 Nov 2026 | 11 Nov | 11 197 / 5 471 | **11197 / 5471** | **exact, both metrics** |
  | 16 Nov 2026 | 14 Nov | 11 376 / 5 568 | **11376 / 5568** | **exact, both metrics — this is the anchor row** |

  With the seven recorded last run that is **twelve consecutive exact ECDC corroborations on both
  metrics, zero disagreements on a level**, and the newest lands on the anchor row.

* ***** **ECDC's dated update of 3 November 2026** —
  <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-11-03> (retrieved
  2026-11-17; published before the cutoff). **This is the load-bearing new source this week.** It
  states that, **following data harmonisation, the 31 October situation report added 314 deaths to
  the cumulative totals, all from Ituri, and that the 1 and 2 November reports did not reflect
  them**; and that "**Data reported by DRC on confirmed cases and deaths are under continuous review
  and harmonisation**". Its own level for DRC (10 532 / 5 126, data up to 1 November) matches the
  in-repo series exactly, i.e. **ECDC's running totals do not carry the 314 either**.
  **Recorded disagreement with the series.** The INSP sitrep published 31 October (N°169, data date
  2026-10-30) evidently carried a cumulative death total **314 higher** than the one this repository
  holds — the parser read **5372**, the mirror **5058**, and the pipeline kept 5058 as the
  monotone value. **Per the data-discipline rule the repository's 5058 is the figure used**, and
  nothing in the CSV is computed from 314. The episode is used **qualitatively only**, as evidence
  about the *shape* of the death reporting process (§3.7, §4).
* **UKHSA, *Outbreaks under monitoring: week 45 (week ending 8 November 2026)*** —
  <https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-45-week-ending-8-november-2026>
  (retrieved 2026-11-17; **no week-46 edition exists at this cutoff** — that URL returns 404). DRC
  **11 042 confirmed cases / 5 387 confirmed deaths as of 9 November 2026** — an **exact match** to
  the in-repo series at 2026-11-09. It states the increment since the week-44 report as
  "**510 confirmed cases and 261 deaths**", which is exactly this file's cumulative-boundary
  difference 2026-11-01 → 2026-11-09 (11042 − 10532 = 510; 5387 − 5126 = 261), so the differencing
  convention is independently corroborated for a second week. It reports a national **7-day average
  of 65 to 67 new cases per day** (this file's cohort week runs at 386/6 = **64.3**), and
  **67 health zones across 8 provinces** — **unchanged** from week 44, i.e. no newly affected health
  zone this week.
* **WHO, Disease Outbreak News, *Ebola disease caused by Bundibugyo virus — Democratic Republic of
  the Congo*, 2026-DON622, published 23 October 2026** —
  <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON622> (retrieved 2026-11-17;
  **newer than the DON618 the previous runs carried**). Population-level surveillance findings only:
  "**Sustained, high-level transmission continues in the Democratic Republic of the Congo**";
  **national contact follow-up 79.7%**, against WHO's **95%** threshold, with **four of six
  provinces below it** and **Nord-Kivu lowest at 73.3%**; and **most recent deaths occurred in
  communities — 307 of 482 (63.7%)**, which WHO says "highlights challenges in early case
  detection". Ituri remains the most affected province; Nord-Ubangi is the most recently affected.
  **Why this is in a delay forecast:** the community-death share is the structural reason the death
  channel carries a heavier retrospective weight than the case channel in *any* week. It is the
  floor under death `w_slow`, and on this newer source it is **worse** than the figures the previous
  runs used (63.7% vs CDC's 59%; 79.7% contact follow-up vs UKHSA week 44's 84.0%).
* **WHO, Disease Outbreak News 2026-DON618, 25 September 2026** —
  <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618> (carried). Still
  load-bearing, verbatim: "conflict, insecurity, displacement, and limited access to basic services
  continue to affect outbreak control"; these constraints "continue to hamper **surveillance, case
  finding, contact tracing** …"; "the aggregate national trend conceals substantial variation in
  transmission intensity across affected provinces and health zones".
* **CDC, *Notes from the Field: … Bundibugyo Virus — Democratic Republic of the Congo, August
  2026*, MMWR 75(35), published 10 September 2026** — <https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm>
  (carried). "**More than one half (59%) of confirmed Ebola deaths are occurring outside an Ebola
  treatment unit (ETU)**" (target 0%); alerts investigated within 24 hours **83%** (target >90%);
  contact tracing completeness **82%** (target >95%); "Current data were not available for several
  response indicators … underscoring ongoing data gaps in this complex public health response."
* **WHO response material, noted but deliberately not opened.** WHO continues to issue response
  guidance around the cohort week. As in every previous run I recorded only that it continues to do
  so — a population-level signal that the response is being reinforced — and **did not open, fetch
  or summarise any of it**, because case-investigation and contact-tracing guidance is operational
  implementation detail outside this task's safety boundary. **No parameter in this file derives
  from it.**

**Spillover is out of scope and set no parameter here.** Other countries enter this pipeline only
through the separate spillover forecast.

**Deliberately not used.** Searches at this cutoff again surfaced material mixing surveillance
context with operational biological and clinical content (laboratory, diagnostic, sample-handling,
treatment and vaccination-protocol detail). Every such portion was skipped unopened; the DON622
fetch was explicitly scoped to exclude it. Nothing in this file rests on any of it, and no
laboratory, diagnostic, sample-handling, clinical-care or protocol detail appears anywhere in the
parameters, the code or this write-up.

### 1.4 Scripts (in-repo, re-runnable)

| Script | What it does |
|---|---|
| `reasoning/code/late_reporting_evidence_2026-11-17.py` | All of §3 and §9: weekly totals by cumulative-boundary differencing, like-for-like Mon–Sat blocks, the `blocks()` helper that merges runs of absent values, the Sunday-factor table, the four trend views, day-of-week factors, dispersion (both the 6-day Mon–Sat and the 4-day Wed–Sat sub-blocks), the batch detector plus cohort-week maxima, the congestion gauge with its Tue–Sat and Wed–Sat decompositions, the five death-attribution signals, cadence / parser / provenance / coverage / re-issue state **including the 314 arithmetic**, the vintage revision check against the 2026-11-10 write-up, and the scoring of the 2026-11-10 run. Writes `reasoning/code/_late_evidence_2026-11-17.json`. **Sets no parameter — it only measures.** |
| `reasoning/code/late_reporting_nowcast_2026-11-17.py` | §4–§8: the delay PMF, the 400 000-draw Monte Carlo, the published quantiles, the sensitivity, revision-attribution and week-on-week decomposition blocks, and the implied counts. **Writes `forecasts/future_underreporting/2026-11-17_full.csv`** and `reasoning/code/_late_params_2026-11-17.json`. Every judgement call is a named constant with its evidence in the comment beside it. |
| `reasoning/code/late_reporting_selfcheck_2026-11-17.py` | §11: re-derives the frame from the series and verifies every requirement in the task spec against the written CSV. Exit 0 iff all pass. |

Run order: evidence → nowcast → selfcheck (interpreter: `/usr/bin/python3.13`, with `numpy` and
`scipy`; note the bare `python3` on this image has no numpy). Seed **20261117**, 400 000 draws;
re-running reproduces the CSV byte for byte (verified: md5 `8c824ae44a419f7bd290eb4d28cfd9f1` before
and after a second run) given the same `forecasts/underreporting/2026-11-17_full.csv` (md5
`461065488ae97f8a12a4fb7ce1922e94`).

---

## 2. Frame

* **Country.** **DRC only.** Active transmission across **eight provinces** and, per UKHSA week 45,
  **67 health zones** — unchanged from week 44.
* **forecast_date** = **2026-11-17** (a Tuesday); information cutoff **2026-11-17T00:00Z**.
* **anchor_date** = **2026-11-14**, the latest date on or before the cutoff on which the DRC series
  reports a cumulative confirmed value. **anchor** = cases **11376**, deaths **5568** (both from the
  same row, INSP N°184). The feed is **3 days** stale at forecast_date.
* **current_week_ending** = **2026-11-15**, the latest Sunday on or before forecast_date (verified
  in code: 2026-11-15 is a Sunday, 2026-11-17 is a Tuesday). The **cohort** is cases with symptom
  onset, and deaths with date of death, in **Mon 2026-11-09 → Sun 2026-11-15**, restricted to those
  that will eventually be reported as confirmed.
* **Observability.** `anchor_date` is **one day before** `current_week_ending`, as in each of the
  last four runs. The cumulative counter spans Sun 2026-11-08 → Sat 2026-11-14, so **6 of 7 days of
  flow** are observed by differencing (**386 cases / 214 deaths**) and — unlike the last two runs —
  **all six are present as rows**, so both metrics resolve into **six single-day increments**.
  **The closing Sunday 2026-11-15 is unobserved**, so the horizon-0 data-cut day is again a mixture
  (§4.1) and the implied-count arithmetic needs a completion (§3.1b).
* **Horizon 0** is the last sitrep published *within* the cohort week — expected to be **N°185 dated
  2026-11-15**, which is not in the repository. §4.1 sets the cut day to **6 with probability 0.975**
  and **5 with probability 0.025**, with the evidence given there.
* **Occurrence definition.** Cases = date of symptom onset; deaths = date of death (McGough et al.
  2020). This is what makes horizon 0 large: a case with onset on Sun 2026-11-15 has essentially no
  chance of appearing in a report dated 2026-11-15.
* **Horizons.** +1 = **2026-11-22**, +2 = **2026-11-29**, +3 = **2026-12-06**, +4 = **2026-12-13** —
  verified in code as the first four Sundays strictly after forecast_date, equal to
  `current_week_ending` + 7k, and matching the run contract exactly (days_from_anchor 8, 15, 22, 29).

---

## 3. Truncation and delay-shape evidence (arithmetic)

All of this section is produced by `late_reporting_evidence_2026-11-17.py`; the figures below are
its printed output.

### 3.1 Weekly report-date totals — case flow flat, death flow up

Mon–Sun weeks labelled by their ending Sunday. Every total is a difference of **cumulative** values
at the week boundaries, so interior missing cells never drop a day.

| week ending | new confirmed cases | new confirmed deaths | d:c | days of flow | isolation mean (n) | 7-day gauge |
|---|---|---|---|---|---|---|
| 2026-09-27 | 383 | 192 | 0.501 | 7 | 840.4 (7) | 2.194 |
| 2026-10-04 | 487 | 224 | 0.460 | 7 | 841.0 (7) | 1.727 |
| 2026-10-11 | 463 | 233 | 0.503 | 7 | 953.1 (7) | 2.059 |
| 2026-10-18 | 486 | 221 | 0.455 | 7 | 917.1 (7) | 1.887 |
| 2026-10-25 | 508 | 285 | 0.561 | 7 | 1052.8 (6) | 2.073 |
| 2026-11-01 | 472 | 239 | 0.506 | 7 | 1004.4 (7) | 2.128 |
| **2026-11-08** | **458** | **228** | **0.498** | **7** (now complete) | **1015.7 (6)** | **2.218** |
| **2026-11-15** | **386** | **214** | **0.554** | **6** | **1263.7 (6)** | — (partial) |

**The week ending 2026-11-08 is the scoring line.** The 2026-11-10 run observed it as 388 / 197 over
six days and *completed* it to **460.4 / 231.8**. It is now complete and observed at **458 / 228** —
the run overshot by **+0.5% / +1.7%** (§9), against the 2026-11-03 run's +6.4% / +10.3%.

Because the cohort week is 6/7 again, **the headline comparison in this file is the like-for-like
Mon–Sat block**, which uses no imputed day on either side:

| week ending | Mon–Sat cases | Mon–Sat deaths | d:c | Mon–Sat isolation mean (n) | **Mon–Sat gauge** |
|---|---|---|---|---|---|
| 2026-10-04 | 428 | 190 | 0.444 | 831.83 (6) | **1.944** |
| 2026-10-11 | 375 | 188 | 0.501 | 962.83 (6) | **2.568** |
| 2026-10-18 | 389 | 180 | 0.463 | 913.83 (6) | **2.349** |
| 2026-10-25 | 412 | 239 | 0.580 | 1052.83 (6) | **2.555** |
| 2026-11-01 | 407 | 216 | 0.531 | 1011.67 (6) | **2.486** |
| 2026-11-08 | 388 | 197 | 0.508 | 1025.60 (5) | **2.643** |
| **2026-11-15** | **386** | **214** | **0.554** | **1263.67 (6)** | **3.274** |

Cohort-week increments — **every day present, nothing merged**:

| date | dow | cases | deaths | isolation | recovered |
|---|---|---|---|---|---|
| 2026-11-09 | Mon | +52 | +33 | **651** | 2990 |
| 2026-11-10 | Tue | +72 | +46 | 981 | 3031 |
| 2026-11-11 | Wed | +83 | +38 | **1676** | 3045 |
| 2026-11-12 | Thu | +57 | +34 | **1538** | 3054 |
| 2026-11-13 | Fri | +62 | +27 | 1055 | 3069 |
| 2026-11-14 | Sat | +60 | +36 | **1681** | 3083 |
| **6-day total** | | **386** | **214** | mean **1263.7** (n=6) | |

Case flow is **flat**: 386 / 6 = **64.3 per day** against 388 / 6 = **64.7** (Mon–Sat, like for
like), **−0.5%**. Death flow is **up 8.6%**: 214 / 6 = **35.7 per day** against 197 / 6 = **32.8**.

### 3.1b Completing the missing Sunday — the shrunk-mean rule is kept and re-estimated

The CSV carries **fractions** and does not depend on this; the completion enters only the
implied-count arithmetic (§7) and two of the four trend views below.

| Sunday | cases increment | ÷ Mon–Sat mean | deaths increment | ÷ Mon–Sat mean |
|---|---|---|---|---|
| 2026-09-27 | +49 | 0.880 | +23 | 0.817 |
| 2026-10-04 | +59 | 0.827 | +34 | 1.074 |
| 2026-10-11 | +88 | 1.408 | +45 | 1.436 |
| 2026-10-18 | +97 | 1.496 | +41 | 1.367 |
| 2026-10-25 | +96 | 1.398 | +46 | 1.155 |
| 2026-11-01 | +65 | 0.958 | +23 | 0.639 |
| **2026-11-08** | **+70** | **1.082** | **+31** | **0.944** |

Cases: seven readings, mean **1.150**, sd **0.279**, range 0.827–1.496. Deaths: mean **1.062**, sd
**0.287**, range 0.639–1.436.

**Scoring the rule.** The 2026-11-03 run declared a "stable new regime" at 1.40 / 1.32 and missed by
+46% / +40%. The 2026-11-10 run replaced it with *the six-observation mean shrunk 25% toward 1.0*
(1.12 / 1.06) and missed by **+3.5% / +12.3%**. **The rule is kept and simply re-estimated on seven
observations**: 1 + 0.75 × (mean − 1) = **1.113 / 1.046**, used as **1.11 / 1.05**. The range is
widened **0.70–1.50 → 0.64–1.50** so that it covers the whole observed span on *both* metrics (the
death minimum is 0.639, which the old range did not cover).

| | low (0.64) | **central (1.11 / 1.05)** | high (1.50) |
|---|---|---|---|
| completed cases | 427.2 | **457.4** | 482.5 |
| completed deaths | 236.8 | **251.4** | 267.5 |

### 3.1c Four views of the trend (parameter `r`)

| view | cases | deaths |
|---|---|---|
| one week, completed (457.4/458, 251.4/228) | **0.999** | 1.103 |
| like-for-like Mon–Sat (386/388, 214/197) | **0.995** | 1.086 |
| two weeks Mon–Sat (386/407, 214/216), per week | **0.974** | 0.995 |
| four weeks on the previous four (1895.4/1819, 1003.5/870), per week | **1.010** | 1.036 |

The **case** views span **0.974–1.010** with mean **0.994**. Last run moved `r` to 0.98 on a
0.953–1.016 bracket; this week the bracket has moved back up, so **`r` moves 0.98 → 0.99** (90%
0.86–1.13). The **death** views are all ≥ 0.995 with mean 1.055; as in every earlier run `r` is
**shared and case-led**, because reading the death report-date moves as occurrence growth would
double-count the same observation against `w_slow` — which is exactly where the death move is taken
this week. §4.4 shows the whole plausible `r` band is worth **0.0034 (cases) / 0.0051 (deaths)** on
the headline.

### 3.2 Day-of-week — the inverted cadence persists, softened

| | Mon | Tue | Wed | Thu | Fri | Sat | Sun |
|---|---|---|---|---|---|---|---|
| **cases**, 8 weeks ending ≤ 2026-10-04 | 0.933 | 0.955 | 1.116 | 0.983 | 1.046 | **1.113** | **0.854** |
| **cases**, the five weeks ending 10-11 … 11-08 | 1.165 | 0.891 | 0.993 | 0.956 | 0.909 | **0.858** | **1.228** |
| **deaths**, 8 weeks ending ≤ 2026-10-04 | 1.040 | 0.977 | 0.952 | 0.920 | 1.028 | **1.083** | **1.000** |
| **deaths**, the five weeks ending 10-11 … 11-08 | 1.067 | 0.975 | 1.031 | 0.915 | 0.964 | **1.014** | **1.034** |

The Saturday case sequence remains unusable as a tie-break: 102, 64, 40, 88, 53, 42, **60**
(2026-11-14). This week's Saturday is mid-range, which is one reason the cohort-week dispersion
statistic falls rather than rises on cases (§3.3).

### 3.3 Dispersion — the cleanest case week in the series, the dirtiest death week

Raw CV of resolvable **single-day** increments:

| week ending | cases n | raw CV | deaths n | raw CV |
|---|---|---|---|---|
| 2026-09-27 | 7 | 0.261 | 7 | 0.397 |
| 2026-10-04 | 7 | 0.245 | 7 | 0.153 |
| 2026-10-11 | 4 | 0.181 | 4 | 0.332 |
| 2026-10-18 | 7 | 0.245 | 7 | 0.183 |
| 2026-10-25 | 7 | 0.234 | 7 | 0.138 |
| 2026-11-01 | 7 | 0.185 | 7 | 0.208 |
| 2026-11-08 | 5 | 0.209 | 5 | 0.198 |
| **2026-11-15** | **6** | **0.175** | **6** | **0.176** |

8-week medians (weeks ending ≤ 2026-10-04): cases **0.183**, deaths **0.160**.

**The like-for-like comparison** this week is the full **Mon–Sat** block, because the cohort week
resolves into six single days — the honest window, and a better one than the last two runs had:

| week ending | cases Mon–Sat | CV | deaths Mon–Sat | CV |
|---|---|---|---|---|
| 2026-10-04 | 55 53 76 76 66 102 | 0.252 | 30 28 36 24 38 34 | 0.167 |
| 2026-10-18 | 78 68 65 71 67 40 | 0.200 | 29 31 37 32 26 25 | 0.146 |
| 2026-10-25 | 85 67 61 51 60 88 | 0.215 | 44 41 40 30 46 38 | 0.141 |
| 2026-11-01 | 81 52 81 77 63 53 | 0.200 | 41 32 32 34 32 45 | 0.156 |
| **2026-11-15** | **52 72 83 57 62 60** | **0.175** | **33 46 38 34 27 36** | **0.176** |

**Read it this way, and note the clean split.** On **cases**, 0.175 is the **lowest** of the five
testable 6-day blocks and below the 8-week median of 0.183 — the cleanest cohort week this statistic
has measured. On **deaths**, 0.176 is the **highest** of the five (0.167 / 0.146 / 0.141 / 0.156) and
above the 8-week median of 0.160. The same split appears on the 4-day Wed–Sat window the last two
runs had to use (cases 0.240 → **0.181**; deaths 0.228 → 0.142 — the death reading there falls, which
is why the 6-day window is the one quoted: it is the complete one). The standing caution still
applies: a *report-date* dispersion statistic bounds the **variance** of the daily reporting process,
not its **mean** (§10.7).

### 3.4 Lumpy backfill — still zero *in the published series*, which is now known to be the wrong test

Detector: a genuine one-day increment above **2.0× the trailing 7-day median** *and* at least **30
events above it**.

* 4 weeks ending 2026-11-14: cases **0 / 1785 = 0.0%**; deaths **0 / 935 = 0.0%**
* 8 weeks ending 2026-11-14: cases **0 / 3382 = 0.0%**; deaths **0 / 1687 = 0.0%**
* Last flagged dump **in the published series**: **2026-07-22 — 115 days before the anchor**

Cohort-week maxima:

| metric | largest cohort-week single day | increment | trailing 7-day median | ratio | excess | verdict |
|---|---|---|---|---|---|---|
| cases | Wed 2026-11-11 | **+83** | 70.0 | **1.186** | +13.0 | no flag |
| deaths | Tue 2026-11-10 | **+46** | 32.0 | **1.438** | +14.0 | no flag |

The case ratio 1.186 is the second-weakest cohort maximum in the series (1.154 last run); the death
ratio rises **1.156 → 1.438**.

**The standing caution has now been demonstrated, not merely asserted.** §3.7 shows that the one
genuine retrospective batch in the last month — **314 deaths** — never entered the published series,
because INSP withdrew it and the pipeline's monotonicity filter removed what remained. **The detector
can only see batches the published series keeps.** Its 0.0% reading is therefore a statement about
the *filtered* series, not about the reporting process, and this week it is known to be an
understatement. That is a brake on reading the 0.0% as evidence of a non-batchy feed, and it is one
reason the case `w_slow` cut of last week is given back (§4).

### 3.5 The congestion gauge — up 23.9%, and this time the move is in the NUMERATOR

`national_suspected_cases_under_investigation` has had **no value since 2026-08-04** (13393) — now
**102 days** stale. The largest pipeline gauge remains unreadable, and with it the
testing/case-finding scale-up confounder (§10.9iii).

`national_suspected_cases_in_isolation` is readable on every day of the cohort week.

* **Like-for-like Mon–Sat path: 1.944 → 2.568 → 2.349 → 2.555 → 2.486 → 2.643 → 3.274.** Week on
  week the gauge is **+23.9%**, far outside the ±6% oscillation band of the previous five readings.
* **Decompose it, as last week.** Mon–Sat the pool is **1025.60 → 1263.67 (+23.2%)** and
  confirmations **388 → 386 (−0.5%)**. On the **Tue–Sat** window the pool is **1025.60 → 1386.20
  (+35.2%)**. On the **Wed–Sat** window — the one complete on both sides for *both* series — the pool
  is **1018.0 → 1487.5 (+46.1%)** and confirmations **252 → 262 (+4.0%)**. **The move is the
  numerator.** Last week the identical test ran the other way and μ₁ was held; this week the test
  points at μ₁, and the hold lapses.
* **The level is a regime break, not a drift.** The series maximum isolation stock is now **1681**
  (2026-11-14) against a previous maximum of **1130** (2026-10-22) — **+49%**.
* **But the readings are extraordinarily erratic.** Cohort week: **651, 981, 1676, 1538, 1055, 1681**
  — CV **0.339**, against **0.029** for the previous week's 1056 / 1026 / 1020 / 1016 / 1010 / 966.
  Two readings (651 on Mon 11-09; the 1676/1538/1681 cluster) sit outside anything the series has
  shown. The weekly mean built on that is poorly determined, which is why the μ₁ move is
  quarter-weight and the band's upper tail is opened instead (§4).
* **I have read this gauge wrong in both directions in this series.** That history, plus the fact
  that the pool counts *suspects* most of whom are never confirmed, is why the move is partial.

### 3.6 Death attribution — the retracement has itself retraced

Five signals. Two have reversed, one re-accelerated, two improved.

* **REVERSED — the report-date death:case ratio.** Mon–Sat: 0.444 / 0.501 / 0.463 / 0.580 / 0.531 /
  0.508 → **0.554**, against a six-week pre-episode band of **0.455–0.503** (mean 0.481). The
  two-week pooled Mon–Sat ratio rises 0.519 → **0.531**, the three-week pooled is 0.531 and the
  four-week pooled **0.544**. The three-week decay the 2026-11-10 run cut `w_slow` on is undone.
* **RE-ACCELERATED — the cumulative apparent CFR drift.** Week-by-week drift per day: +0.000126,
  −0.000190, +0.000154, −0.000207, **+0.000572** (wk to 10-25), **+0.000132** (wk to 11-01),
  **+0.000066** (wk to 11-08), **+0.000380** (cohort week). The sign is now positive for a **sixth
  consecutive** reading after alternating for five — deaths are still being attributed back onto
  older case cohorts, and faster than last week.
* **IMPROVED — the resolved-outcome CFR.** deaths/(deaths+recovered): +0.00203 → −0.00152 → +0.00070
  → **−0.00105** (cohort week). No deterioration.
* **IMPROVED — outcome ascertainment recovered.** Mon–Sat recoveries per day 23.3 → 17.7 → **22.0**,
  and the unresolved share of confirmed cases resumed falling fast (+0.00010 → **−0.00477**). Last
  week's "recoveries slowed" caveat is withdrawn.
* **WORSE — the structural floor.** WHO DON622 (23 Oct 2026) puts national contact follow-up at
  **79.7%** against the 95% threshold, four of six provinces below and Nord-Kivu at 73.3%, and
  reports **307 of 482 (63.7%)** of recent deaths occurring in communities — against the 59% in CDC
  MMWR 75(35) and the 84.0% contact-tracing figure UKHSA gave for week 44.

**Reading.** The diffuse retrospective death-attribution episode did not end; it paused. Two of the
five signals have reversed, the structural floor has worsened on the newest source, and §3.7 now
supplies a *quantified, external, documented instance* of the mechanism. The two counter-signals are
both about **outcome** ascertainment (recoveries, resolved CFR), which is a different pipeline from
death attribution, so they argue for a wider sd rather than a smaller mean.

### 3.7 Cadence, the parser, provenance and re-issues — the best ingest week of the series, and one refutation

* **Publication coverage.** Over 2026-10-19 → 2026-11-14, **26 of 27** calendar days carry a usable
  confirmed value on **both** metrics; the single gap is 2026-11-02. Publication lag L (data cut
  before the nominal report date) kept at **U(0.5, 2.0) d**. With day 0 = Mon 2026-11-09 the cuts for
  k ≥ 1 are ≈ **11.75, 18.75, 25.75, 32.75**.
* **Sitrep numbering is daily and unbroken on every recorded point.** Metadata records N°150 = 10-11,
  N°154 = 10-15, N°159 = 10-20, N°161 = 10-22, N°162 = 10-23, N°166 = 10-27, N°169 = 10-30,
  N°176 = 11-06, **N°184 = 11-14** — every number matching its date offset from **N°148 = 2026-10-09**
  exactly. That implies **thirty-seven consecutive daily reports**.
* **The ingest chain is in its best state of the series.** The GitHub mirror reaches **2026-11-14**,
  i.e. **level with the anchor**: **no cohort-week day is parser-only**, no gap fallback was needed
  for any cohort-week date (`insp_gap_fallbacks` fell 23 → **22** as N°177 dropped out), and
  `github_parser_conflicts` has **zero new entries** since 2026-11-06.
* **The last run's horizon-0 bet resolved correctly, for a third time.** It put P = 0.97 on sitrep
  N°178 dated 2026-11-08 existing; the series now carries 2026-11-08 at **10990 / 5354**, and ECDC's
  10 November dated update independently reports that pair for data up to 8 November. **Five
  consecutive Sundays are now confirmed published and ingested** (10-11, 10-18, 10-25, 11-01, 11-08).
* ***** **REFUTED — the 2026-10-30 / N°169 "resolved scare" was a real 314-death batch.**
  `github_parser_conflicts` records, for 2026-10-30 (sitrep N°169,
  `final_draft_SitRep_MVE_RDC_N_169_30-10-2026.pdf`), **parser 5372** against **github 5058**, with
  github retained. The arithmetic is **5372 − 5058 = 314**. ECDC's dated update of 3 November 2026
  states that, following **data harmonisation**, the **31 October situation report added 314 deaths**
  to the cumulative totals, **all from Ituri**, and that **the 1 and 2 November reports did not
  reflect them**. The two match exactly. So:
  * the published sitrep *did* carry a bulk retrospective death attribution;
  * INSP itself withdrew it the next day, which is what made the value non-monotone;
  * this repository's pipeline filtered it out, and so did ECDC's own running totals;
  * **the 314 are therefore still outside the published cumulative series at the anchor** — a
    pending retrospective death backlog of **≈1.38 weeks** of national death flow.

  The 2026-11-10 run's conclusion that "there was no dump" and its use of that reading to cut case
  `w_slow` are both overturned. This is the single largest input to this week's parameter revision.
* ***** **RESOLVED NEGATIVE — 2026-11-02 never arrived.** The last run flagged this as uncertainty
  #5 and noted that if it arrived it would be a second genuine back-fill and a mild upward signal on
  `w_slow`, and that if it never arrived it would join 10-07 / 10-08 as a permanent resolution loss.
  It has not arrived, **12 days** after the fact. Resolution loss it is. (It costs resolution, not
  mass: the weekly flow is a cumulative-boundary difference.)
* **No new sitrep re-issue, for a sixth consecutive week.** `outdated_INSP_reports.csv` still carries
  **5** entries; the last, N°140 → N°141, was logged `moved_at 2026-10-05`, **40 days** before the
  anchor.

### 3.8 The revision triangle — clean for a sixth week

Comparing the current file against every cumulative cell, weekly aggregate, Mon–Sat aggregate,
isolation and recovered reading documented in
`reasoning/2026-11-10_future-underreporting-full.md`. **Nothing in the comparison table is read back
out of the current CSV**, so this is a genuine vintage step rather than a tautology.

| check | result |
|---|---|
| cumulative confirmed **cases/deaths** at the 6 documented dates 2026-11-01 … 2026-11-07 (12 cells) | **all unchanged** |
| the twelve **weekly totals** documented for weeks ending 2026-08-16 … 2026-11-01 (24 values; each is a cumulative-boundary difference, so these test every week-boundary cell back to 2026-08-09 at once) | **all unchanged** |
| the six documented **Mon–Sat aggregates** 2026-10-04 … 2026-11-08 (12 values) | **all unchanged** |
| `isolation` at 12 documented dates and `recovered` at 5 (17 cells) | **all unchanged** |
| **restatements of any kind, across all 65 checked cells and aggregates** | **0** |
| **back-fills** (a cell at or before the prior anchor that was absent then and is present now) | **0** |
| 2026-10-07 / 10-08 confirmed values | **still absent** — 38 and 37 days after the fact |
| 2026-11-02 | **still absent** — see §3.7 |
| **new absences at the leading edge** | **0** |

**Reading.** Six consecutive clean vintage steps is the strongest evidence in this file that the
*counter* is not being restated at the leading edge. But §3.7 is the reason that is no longer
sufficient on its own: a batch INSP publishes and then **withdraws** never reaches the counter at
all, so it leaves no trace in a vintage comparison either. The vintage check and the dump detector
are both blind to exactly the failure mode this week documented.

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
`r`. Every parameter is drawn — **400 000 Monte-Carlo draws, seed 20261117** — so the published
intervals are genuine delay uncertainty, not Poisson noise.

| | DRC cases | DRC deaths |
|---|---|---|
| μ₁ (median, 90%) | **8.2 d (5.9–11.4)** ← 7.8 (5.8–10.6) | **5.9 d (3.4–8.9)** ← 5.6 (3.3–8.4) |
| c₁ | 0.65 | 0.70 |
| μ₂ (median, 90%) | 24.0 d (15.0–36.0) *held* | 20.5 d (13.0–31.5) *held* |
| c₂ | 0.50 | 0.55 |
| **w_slow (mean, sd)** | **0.172 (0.090)** ← 0.168 (0.086) | **0.448 (0.142)** ← 0.404 (0.128) |
| w_never (mean, sd) — *imported, §4.2* | **0.440 (0.0985)** ← 0.448 (0.0960) | **0.284 (0.0985)** ← 0.286 (0.0982) |
| report availability | daily; horizon-0 cut day **6 w.p. 0.975, 5 w.p. 0.025**; lag U(0.5, 2.0) d | same |
| within-week growth r | **0.99 (0.86–1.13)** ← 0.98 (0.85–1.12) | same |
| **implied mean delay** | **10.92 d** (MC median 10.91, 90% 7.81–15.58) ← 10.52 | **12.44 d** (MC median 12.40, 90% 7.99–19.65) ← 11.62 |

**Where each move comes from.**

* **Cases, μ₁ 7.8 → 8.2 d (band 5.8–10.6 → 5.9–11.4).** The first move in three runs, because the
  test last week's hold rested on now points the other way. Last week the gauge rose 6.3% with the
  pool up only 1.1% and confirmations down 4.7% — all denominator, so μ₁ held and the decline was
  priced as `r`. This week the gauge rises **23.9%** with the pool up **23.2% (Mon–Sat)**,
  **35.2% (Tue–Sat)** and **46.1% (Wed–Sat, complete on both sides)** against confirmations
  **−0.5% / +4.0%**. That is a numerator move and it belongs in μ₁.
  **Why only a quarter-weight move.** A naive Little's-law reading of the Wed–Sat window (pool
  ×1.461, throughput ×1.040) multiplies the mean waiting time by **1.40**, i.e. μ₁ ≈ **10.9 d**.
  Three brakes cut that to +0.4 d:
  * the pool counts **suspects**, most of whom are never confirmed. A widening alert net raises the
    stock without lengthening the delay for true cases — and `…_under_investigation`, the only gauge
    of testing volume, has been dead for **102 days**, so the case-finding/testing scale-up
    confounder the task names is **entirely unobservable** here;
  * the daily readings are extraordinarily erratic (651, 981, 1676, 1538, 1055, 1681; CV **0.339**
    against **0.029** the week before; a new series maximum 49% above the old one). A weekly mean
    built on that is poorly determined;
  * every direct measure of the **confirmation** channel improved: case dispersion **0.175**, the
    lowest of the five testable 6-day Mon–Sat blocks; the dump detector at **0.0%**; a **sixth**
    clean vintage step; **zero** parser-only cohort days; and flat case flow.
  The Little's-law reading is instead carried in the **band's upper tail**, which opens 10.6 → 11.4.
  §4.4 prices the whole μ₁ move at **+0.0037** on the case headline — the largest single contributor
  on that metric.
* **Deaths, μ₁ 5.6 → 5.9 d (band 3.3–8.4 → 3.4–8.9).** The pending-pool gauge is shared between the
  metrics, so the case note applies unchanged, at the same quarter weight.
* **μ₂ held on both metrics at 24.0 / 20.5 d.** This week's new evidence (§3.7) bears on the
  **weight** of the retrospective pathway, not on its **length**: the ECDC note does not say how old
  the 314 Ituri deaths were. Holding μ₂ also keeps the revision attributable to one mixture
  parameter per channel, which §4.5a can then price cleanly.
* **Cases, `w_slow` 0.168 → 0.172 (sd 0.086 → 0.090) — last week's cut given back, and no more.**
  The cut is reversed because **the reading it was built on has been refuted**: the 2026-11-10 run
  listed "the one event in the last month that could have been a dump has resolved *against* being
  one" among five readings behind the cut, and §3.7 shows there *was* a dump — 314 deaths, published
  and then withdrawn, invisible to both the dump detector and the vintage check. ECDC's same note
  says DRC data on **confirmed cases and deaths** are "under continuous review and harmonisation",
  so the case channel is named too.
  **Why only +0.004, back to the 2026-11-03 level and no further.** The batch was *deaths*, and the
  other four readings behind last week's cut are *case-channel* readings that have all
  **strengthened**: case dispersion is the lowest of the five testable 6-day blocks; the detector is
  0.0% at 4 and 8 weeks with a cohort maximum ratio of 1.186; the vintage step is clean for a sixth
  week (65 cells, 0 restatements, 0 new absences); there is a sixth week with no sitrep re-issue,
  zero new parser conflicts, and the mirror level with the anchor; and five further exact ECDC
  corroborations plus UKHSA's exact match at 11-09 and its independent reproduction of the 510 / 261
  increment.
  **sd 0.086 → 0.090**: the published feed is now known to be capable of a batch that this
  repository's series does not show, and the dispersion statistic is blind to that failure mode by
  construction. A parameter's spread should track what the measurement *cannot* see.
* **Deaths, `w_slow` 0.404 → 0.448 (sd 0.128 → 0.142) — the largest single-week move this series has
  made on this parameter.** Construction, so it can be checked: a **full give-back** of the two cuts
  made on a retracement that has now itself retraced (0.404 → **0.435**, the 2026-10-27 level), plus
  **0.013** — the size of the smaller of the two cuts being reversed — for the genuinely new
  evidence. 0.435 + 0.013 = **0.448**.
  The five readings:
  1. **The retracement has retraced.** Mon–Sat d:c 0.580 → 0.531 → 0.508 → **0.554**, back above the
     pre-episode band 0.455–0.503; two-week pooled 0.519 → **0.531**; four-week pooled **0.544**.
     Mon–Sat death flow +8.6% on flat case flow.
  2. **A documented, quantified, unabsorbed retrospective death batch** (§3.7): parser(N°169) 5372 −
     mirror 5058 = **314**, matching ECDC's statement that the 31 October situation report added 314
     Ituri deaths after harmonisation and that the 1 and 2 November reports did not reflect them.
     **≈1.38 weeks** of national death flow, still outside the published series at the anchor.
  3. **Death dispersion is the highest of the five testable 6-day Mon–Sat blocks** (0.176 vs 0.167 /
     0.146 / 0.141 / 0.156), and the cohort-week death maximum ratio rose 1.156 → **1.438**.
  4. **The cumulative-CFR drift re-accelerated**: +0.000066 → **+0.000380**/day, positive for a
     **sixth** consecutive reading.
  5. **The structural floor worsened on the newest source**: WHO DON622 puts contact follow-up at
     **79.7%** (threshold 95%, four of six provinces below, Nord-Kivu 73.3%) and community deaths at
     **307/482 = 63.7%**, against CDC's 59%.
  **Counter-evidence, priced into the sd not the mean:** the resolved-outcome CFR improved
  (−0.00105), recoveries recovered to 22.0/day and the unresolved share resumed falling (−0.00477).
  Those are **outcome**-ascertainment signals, a different pipeline from death attribution.
  **sd 0.128 → 0.142**: the two readings of the batch remain inseparable on the permitted evidence —
  a **one-off** whole-outbreak Ituri data-cleaning exercise (little bearing on *this* week's cohort)
  versus a **recurring** pathway (full bearing) — and its size relative to weekly flow is large.
* **r = 0.99 (90% 0.86–1.13).** Case views 0.974–1.010, mean 0.994. §4.4 shows the headline moves by
  ≤ 0.0034 (cases) / 0.0051 (deaths) across the whole band.

### 4.1 Report-availability grid — the horizon-0 mixture, now at 0.975

Day 0 = Mon 2026-11-09. INSP publishes daily. The report closing week +k has data cut
**6 + 7k − L**, L ~ U(0.5, 2.0) d, for k ≥ 1 ⇒ cuts ≈ 11.75, 18.75, 25.75, 32.75.

For **k = 0** the model must again place a probability, because `anchor_date` (2026-11-14) is one day
**before** `current_week_ending` (2026-11-15) and the report that closes the cohort week — expected
to be **N°185 dated 2026-11-15** — is not in the repository. Evidence that the cut is day 6:

* sitrep numbering is daily and unbroken on every recorded point from **N°148 (2026-10-09) to N°184
  (2026-11-14)** — **thirty-seven** consecutive reports, every number matching its date offset;
* **five consecutive Sundays are now confirmed published and in the feed**: N°150 (10-11), N°157
  (10-18), N°164 (10-25), N°171 (11-01) and N°178 (11-08);
* **the last three runs made this exact bet (P = 0.93, 0.96, 0.97) and all three resolved
  correctly**, the newest corroborated by ECDC's 10 November update;
* the ingest chain is in its best state of the series: the mirror reaches the anchor itself, no
  cohort-week day is parser-only, no gap fallback was needed and no new parser conflict arose.

**P(cut = day 6) = 0.975, P(cut = day 5) = 0.025**, up from 0.97/0.03. The residual does not shrink
further because horizon 0 is defined on **publication** and the closing report is simply unobserved,
and because sitrep N°172 dated 2026-11-02 demonstrably existed and **never** reached this repository
— now confirmed permanent (§3.7). §4.4 prices the whole assumption: the gap between a certain day-6
cut and a certain day-5 cut is **0.0192 (cases) / 0.0272 (deaths)**, and the published mixture sits
only **0.0005 / 0.0006** above the certain-day-6 column. Later horizons are not slipped — a one-day
cadence hiccup is immaterial against a 7-day step.

### 4.2 `w_never` is imported, not fitted

Medians taken **verbatim** from `forecasts/underreporting/2026-11-17_full.csv`
(`quantity = underreporting_rate`): **DRC cases 0.440** (90% 0.263–0.587), **DRC deaths 0.284**
(90% 0.142–0.466). Normal-equivalent sd = (hi90 − lo90)/3.29 = **0.0985** on both metrics.

That file carries `forecast_date` 2026-11-17 and `anchor_date` **2026-11-14** — identical to this
run's anchor — so **no staleness widening is applied** (inflation ×1.000) and the §8 bridge is exact
up to the right-skew of the Beta draws. The version used is pinned by md5
`461065488ae97f8a12a4fb7ce1922e94`. The script prefers a same-date file and falls back to the newest
with a 1.15-per-week sd inflation if none exists. Realised Monte-Carlo medians: **0.439 / 0.277**.

**Direction.** **Cases down 0.448 → 0.440**; deaths down slightly 0.286 → 0.284. On cases this
partly offsets this model's own upward revision in the headline (§4.5b) and is the whole of the fall
in cases' `still_+4`. Neither is re-argued in this file; both are that estimator's own output on its
own evidence, and the two forecasts are produced concurrently without seeing each other.

### 4.3 Resulting weekly PMF and the mapping to the published quantities

q_j = P(an occurrence-week event is *first* reported in report-week j), at central parameters
(r = 0.99, before the w_never factor, with the horizon-0 cut at its mixture expectation):

| j (weeks after the occurrence week) | 0 | +1 | +2 | +3 | +4 | +5 |
|---|---|---|---|---|---|---|
| DRC **cases** q_j | **0.079** | 0.436 | 0.277 | 0.109 | 0.049 | 0.025 |
| *(2026-11-10 run)* | *0.086* | *0.455* | *0.267* | *0.099* | *0.045* | *0.024* |
| DRC **deaths** q_j | **0.098** | 0.387 | 0.224 | 0.129 | 0.078 | 0.044 |
| *(2026-11-10 run)* | *0.112* | *0.415* | *0.211* | *0.116* | *0.070* | *0.039* |

Both q₀ and both q₁ fall and both tails thicken: the case tail q₃+q₄+q₅ rises **0.168 → 0.183** and
the death tail **0.225 → 0.251**. That is the shape a slower pipeline with a heavier retrospective
component produces — the same mass, delivered later — and it is the first week in this series in
which both channels move that way.

**Mapping.** With C_k = the cumulative fraction of the week's **true** events reported by the end of
week +k (already including the (1 − w_never) factor):

* `unreported_this_week` (horizon 0) = **1 − C₀**
* `late_report_fraction` (+k) = **C_k − C_{k−1}**
* `still_unreported_fraction` (+k) = **1 − C_k**

These three identities hold **exactly on every one of the 400 000 sample paths**, by construction
(the code cumulates C pathwise with `np.maximum.accumulate`). The published columns are the
**marginal quantiles** of each quantity across those paths, which is what the task asks for. Because
C_k is non-decreasing in k pathwise, the marginal quantiles inherit both required properties at
*every* level: `still_unreported` is non-increasing in k, and `still_unreported_+k ≤
unreported_this_week`. The self-check verifies this on all 19 quantile columns (§11).

Monte-Carlo C_k medians:

| | C₀ | C₁ | C₂ | C₃ | C₄ |
|---|---|---|---|---|---|
| DRC cases | 0.043 | 0.284 | 0.438 | 0.501 | 0.529 |
| DRC deaths | 0.067 | 0.341 | 0.505 | 0.597 | 0.652 |

*Sanity.* The central-parameter product q₀ × (1 − w_never) = 0.079 × 0.560 = **0.0442** for cases
against a realised median of 0.043; deaths 0.098 × 0.716 = **0.0702** against 0.067. Both
Monte-Carlo medians sit a little lower because the w_never Beta is right-skewed.

**Why the medians satisfy the identities only approximately.** Median(1 − C₀) = 1 − median(C₀) and
median(1 − C₄) = 1 − median(C₄) are exact, but the median of a sum of increments is not the sum of
their medians. For cases: median(C₄) − median(C₀) = 0.529 − 0.043 = **0.486**, whereas the four
published `late_report_fraction` medians sum to 0.239 + 0.151 + 0.058 + 0.025 = **0.473** — a gap of
**0.013**. For deaths: 0.652 − 0.067 = **0.585** against 0.270 + 0.157 + 0.088 + 0.051 = **0.566**, a
gap of **0.019**. Both are 1–2% of the headline and are the Jensen-type quantile gap the task
anticipates; the self-check tolerance is 0.025, and the realised worst per-horizon gap is 0.013 /
0.019.

### 4.4 Sensitivity of the headline

All variants share one RNG stream (seed 20261117 + 7), so their absolute level sits a little off the
published medians, which use the main run's stream; **the differences are the meaningful part.**

| | r = 0.86 | **r = 0.99** | r = 1.13 |
|---|---|---|---|
| cases `unreported_this_week` | 0.9553 | **0.9571** | 0.9587 |
| deaths `unreported_this_week` | 0.9301 | **0.9328** | 0.9352 |

| | cut = day 6, certain | **published: 0.975 / 0.025 mixture** | last run's 0.97 / 0.03 | cut = day 5, certain |
|---|---|---|---|---|
| cases `unreported_this_week` | 0.9566 | **0.9571** | 0.9572 | 0.9758 |
| deaths `unreported_this_week` | 0.9321 | **0.9327** | 0.9328 | 0.9593 |

The whole plausible r band is worth **0.0034 (cases) / 0.0051 (deaths)**. **The horizon-0 cut remains
the largest single unresolved *fact* in the forecast**, though it keeps shrinking: the
certain-day-6 to certain-day-5 span is **0.0192 / 0.0272**, and the published mixture now sits only
**0.0005 / 0.0006** above the day-6 column. If the Sunday 2026-11-15 sitrep turns out not to have
been published, the right headline is ≈0.976 (cases) / ≈0.959 (deaths), inside this run's published
90% interval on both metrics.

### 4.5 What this week's revision is worth, and how the week-on-week change splits

*(a) Attribution of the parameter revision* — `unreported_this_week`, common RNG stream (seed + 13):

| variant | cases | Δ vs published | deaths | Δ vs published |
|---|---|---|---|---|
| **published** (w_slow 0.172/0.448, μ₁ 8.2/5.9, r 0.99, 0.975/0.025 cut) | **0.9571** | — | **0.9326** | — |
| `w_slow` held at the 2026-11-10 values (0.168 / 0.404) | 0.9569 | **−0.0002** | 0.9272 | **−0.0055** |
| μ₁ held at the 2026-11-10 values (7.8 / 5.6) | 0.9534 | **−0.0037** | 0.9282 | **−0.0044** |
| the 2026-11-10 parameters entirely | 0.9532 | **−0.0039** | 0.9223 | **−0.0103** |
| 2026-11-10 parameters **+ its r (0.98) + its 0.97/0.03 cut** | 0.9532 | **−0.0039** | 0.9223 | **−0.0103** |

So this run's own revision is worth **+0.0039 (cases) / +0.0103 (deaths)**, split as:

* **cases**: μ₁ **+0.0037**, `w_slow` **+0.0002**, r + cut **≈0.0000**. *Almost all of the case move
  is the congestion gauge.*
* **deaths**: `w_slow` **+0.0055**, μ₁ **+0.0044**, r + cut **≈0.0000**. *The death move splits
  roughly evenly between the retrospective weight and the shared gauge.*

The last two rows coincide to four decimals, i.e. **r (0.98 → 0.99) and the horizon-0 cut
(0.97 → 0.975) together are worth less than 0.0001** on either headline.

*(b) Week-on-week decomposition*, three points on this run's machinery (common stream, seed + 11):

| | cases: unrep / still_+4 / recoverable | deaths: unrep / still_+4 / recoverable |
|---|---|---|
| 2026-11-10 params, r, cut + its own `w_never` | 0.9540 / 0.4770 / 0.4631 | 0.9227 / 0.3417 / 0.5601 |
| **new params / r / cut** + the 2026-11-10 `w_never` | 0.9579 / 0.4785 / 0.4656 | 0.9330 / 0.3488 / 0.5634 |
| new params / r / cut + **new (2026-11-17) `w_never`** | 0.9571 / 0.4710 / 0.4734 | 0.9327 / 0.3482 / 0.5664 |

The first row reproduces the 2026-11-10 published medians (0.954 / 0.477 / 0.466 and 0.923 / 0.343 /
0.561) to within 0.001, which validates that the only differences between the two runs are μ₁,
`w_slow`, `r`, the horizon-0 cut and the imported `w_never`. Reading down the columns:

* **cases `unreported_this_week`**: parameters **+0.0039**, imported `w_never` **−0.0008** → net
  **+0.003** (0.954 → 0.957). **Mostly ours, lightly offset by the import.**
* **cases `still_+4`**: parameters **+0.0015**, imported **−0.0075** → net **−0.006** (0.477 →
  0.471). **Essentially all of it is the imported permanent median falling 0.448 → 0.440.**
* **cases recoverable share**: parameters **+0.0025**, imported **+0.0078** → net **+0.010**
  (0.466 → 0.474). The same import that lowers the permanent column raises the recoverable one.
* **deaths `unreported_this_week`**: parameters **+0.0103**, imported **−0.0003** → net **+0.010**
  (0.923 → 0.933). **Essentially all ours.**
* **deaths `still_+4`**: parameters **+0.0071**, imported **−0.0006** → net **+0.007** (0.343 →
  0.348).
* **deaths recoverable share**: parameters **+0.0033**, imported **+0.0030** → net **+0.006**
  (0.561 → 0.566).

**Unlike the last two weeks, this week's case headline move is this model's own**, and it is the
congestion gauge rather than batchiness that drives it.

---

## 5. Results

| metric | `unreported_this_week` (median) | 50% | 90% | `late_report_fraction` +1 / +2 / +3 / +4 | `still_unreported_fraction` +1 / +2 / +3 / +4 |
|---|---|---|---|---|---|
| **DRC cases** | **0.957** | 0.942–0.969 | 0.913–0.981 | 0.239 / 0.151 / 0.058 / 0.025 | 0.716 / 0.562 / 0.499 / **0.471** |
| **DRC deaths** | **0.933** | 0.906–0.953 | 0.855–0.973 | 0.270 / 0.157 / 0.088 / 0.051 | 0.659 / 0.495 / 0.403 / **0.348** |

(The 50% column is the CSV's `lo50`–`hi50` pair, i.e. the 25th–75th percentiles; the 90% column is
`lo90`–`hi90`, the 5th–95th.)

The **recoverable** share of the missing mass — Σ late(+1..+4) — is **0.474** of the true case cohort
and **0.566** of the true death cohort (was 0.466 / 0.561). Of that recoverable mass, cases arrive
**82% within two weeks** (0.239 + 0.151 = 0.390 of 0.474) and deaths **75%** (0.427 of 0.566),
against 84% / 78% last run. **Both channels backfill more slowly than last week** — the first run in
this series in which that is true of both.

**How to read the two headline numbers.** ~96% of the week's true cases and ~93% of its true deaths
were not in the sitrep that closed the week (expected N°185, 2026-11-15). That is *not* a claim that
the surveillance system missed them: about **0.44** of the case cohort and **0.28** of the death
cohort is the imported permanent never-captured fraction (a different model's output, §8), and most
of the rest is simply the ordinary onset → detection → confirmation → publication lag applied to
events that in many cases had not yet come to attention when the week closed. A cohort week that
ends on a Sunday is also the *worst* possible observation point for itself: half its onsets are less
than four days old at the cut.

---

## 6. Scope note — why this file is DRC-only

The run contract for 2026-11-17 specifies **DRC only** and exactly 18 data rows, so the Uganda block
that earlier runs in this series carried is out of scope and no Uganda row is written. Other
countries enter this pipeline only through the separate spillover forecast and set no parameter here.

---

## 7. Implied counts (context only — the CSV carries fractions)

Cohort-week report-date flow: **386 cases / 214 deaths over six observed days** (left boundary
2026-11-08, last observed 2026-11-14), completed for the missing Sunday at the central factors
1.11 / 1.05 to **457.4 / 251.4** (range 427–483 / 237–268, §3.1b). Reports made *during* week W are
Σ_k N(W−k)·(1−w_never)·q_k, which under a geometric occurrence trajectory with weekly factor r is
N(W)·(1−w_never)·M with **M = Σ_k q_k r^(−k)** = **0.992** (cases) / **0.977** (deaths) at r = 0.99.
Dividing by M and by the realised (1 − w_never) medians (0.561 / 0.723):

* **DRC cases:** N_true(week 2026-11-09 → 11-15) ≈ **822**. Of these only ~**35** were in the week's
  own sitrep; ~**197** arrive by 11-22, ~**124** by 11-29, ~**48** by 12-06, ~**21** by 12-13 —
  about **390 late case reports attributable to this one week alone**, surfacing in the INSP sitreps
  of the four weeks to 2026-12-13 on top of those weeks' own on-time flow. ~**387** are still
  missing at +4, of which ~**360** permanently.
* **DRC deaths:** N_true ≈ **356**. ~**24** on time; late ~**96 / 56 / 31 / 18** = about **201 late
  death reports** over the four weeks; ~**124** still missing at +4, ~**98** permanently.
* **CFR cross-check on the implied cohorts:** 356 / 822 = **0.433** against the benchmark
  true-infection CFR p_bench = 0.390 carried from `reasoning/2026-09-15_underreporting-full.md` — a
  **+11.0%** gap, against +0.3% last week, +5.6% the week before and +13.3% before that.
  **This gap is not caused by the death `w_slow` raise.** Re-running the implied-count arithmetic
  across death `w_slow` ∈ {0.392, 0.404, 0.420, 0.435, 0.448, 0.460} moves the implied CFR only from
  **+10.5% to +11.1%** — the parameter is almost irrelevant to it, because it scales the numerator
  and the (1 − w_never) denominator in nearly compensating ways. The gap is instead a near-exact
  restatement of **this week's observed death:case ratio**: the completed cohort week prints
  251.4/457.4 = **0.549** against last week's 460.4/231.8 = 0.503, and 0.549/0.503 = 1.091 against
  the CFR gap's 1.107. **The CFR cross-check and the d:c signal that drives the `w_slow` raise are
  the same observation, not two independent ones**, so it neither confirms nor contradicts the
  parameter choice. The four-week pooled Mon–Sat d:c is **0.544**, which remains the right number to
  anchor on rather than any single week.
* **Softness.** Across r ∈ [0.86, 1.13] the implied case cohort spans roughly **640–1020** (deaths
  **270–450**), because M = Σ_k q_k r^(−k) is steeply decreasing in r; the Sunday-completion range
  adds a further −6.6% / +5.5% on cases and −5.8% / +6.4% on deaths. The CSV's fractions move by
  **≤ 0.006** over the same r band (§4.4). Read the count arithmetic alongside the count-forecast and
  turning-point outputs, not as a substitute for them.

---

## 8. Recoverable delay vs permanent undercount — keep these separate

Everything above is **recoverable backfill**: cases and deaths that *will* be reported, just not yet.
It is a different quantity from the **permanent undercount** (events never captured at all), which
is estimated by the separate underreporting task. The bridge is `still_unreported_fraction` at
**+4**:

| | still_unreported_+4 | = permanent (imported) | + pipeline beyond +4 |
|---|---|---|---|
| DRC cases | **0.471** | 0.439 | **0.033** |
| DRC deaths | **0.348** | 0.277 | **0.072** |

The permanent column is **not estimated here** — it is `forecasts/underreporting/2026-11-17_full.csv`
imported so the two forecasts join up (§4.2). In both cases `still_+4 > permanent`, as it must be:
the residual at four weeks is the permanent loss *plus* whatever is still in the pipeline. Because
the import is same-date and same-anchor, the bridge is **exact** this run up to the right-skew of
the Beta draws.

**Reading the change since last week.** On **cases**, `still_+4` fell 0.477 → **0.471**: the
pipeline-beyond-+4 term this model owns *rose* (0.030 → **0.033**), and the move is more than fully
accounted for by the imported permanent column falling 0.446 → 0.439. On **deaths**, `still_+4` rose
0.343 → **0.348**; this model's pipeline term rose 0.064 → **0.072** while the imported permanent
column fell slightly 0.279 → 0.277. §4.5b measures both splits.

Two consequences for anyone combining the outputs:

1. **Do not add the two files' numbers together.** `still_unreported_+4` already *contains* the
   permanent undercount. The marginal information this file adds is the **0.474 / 0.566** recoverable
   share and its weekly shape.
2. **This week's signal from this file is unambiguously "slower", on both metrics and on both the
   pipeline term and the recoverable share.** On cases the headline rise is partly masked by the
   import moving the other way; the place to look is the q-vector in §4.3 and the decomposition in
   §4.5b.

---

## 9. Scoring the 2026-11-10 forecast, and what changed as a result

No `prior_forecasts/` mount was provided, so the prior was read directly from
`forecasts/future_underreporting/2026-11-10_full.csv` and
`reasoning/2026-11-10_future-underreporting-full.md`.

**(a) What is checkable.** The occurrence-date completeness the prior forecast asserted is *not*
directly observable (§10.1) — the feed is a cumulative report-date counter. Eight things are
checkable, and all eight were checked by `late_reporting_evidence_2026-11-17.py` (its §9 block):

| prior claim | what has since happened | verdict |
|---|---|---|
| Its §7 arithmetic implied a report-date step for the week ending 2026-11-08 of **460.4 cases / 231.8 deaths** | That week is now complete and observed at **458 / 228** | **+0.5% / +1.7% too high** — much the best step prediction in this series (its own previous run missed by +6.4% / +10.3%) |
| Its §4.1 bet: **P(the cohort week's closing sitrep N°178, 2026-11-08, exists) = 0.97** | The series carries 2026-11-08 at **10990 / 5354**; ECDC's 10 Nov update reports that pair for data up to 8 November | **Correct, for the third week running (0.93, 0.96, 0.97).** This run raises P(day 6) to **0.975** |
| Its §3.1b replacement of the "regime" rule with **the six-observation mean shrunk 25% toward 1.0** (1.12 / 1.06) | The seventh reading is **1.082 / 0.944** | **Vindicated.** Errors of +3.5% / +12.3%, against the regime rule's +46% / +40% the week before. **The rule is kept** and re-estimated on seven observations → 1.11 / 1.05 |
| Its death `w_slow` cut **0.418 → 0.404** (~54% give-back), on "three weeks of consistent decay" | The Mon–Sat d:c has gone **0.508 → 0.554**, back above the pre-episode band; two-week pooled 0.519 → 0.531; CFR drift +0.000066 → +0.000380/day | **Wrong in direction.** The retracement has itself retraced. **Death `w_slow` 0.404 → 0.448** |
| Its case `w_slow` cut **0.172 → 0.168**, one of whose five readings was "the one event in the last month that could have been a dump has resolved AGAINST being one" (the 2026-10-30 / N°169 cell) | **Refuted.** parser 5372 − mirror 5058 = **exactly 314**, and ECDC's 3 Nov update says the 31 October situation report added **314 Ituri deaths** after harmonisation, withdrawn in the 1 and 2 November reports | **The reading was wrong, and so was calling it "evidence of a less batchy feed".** **Case `w_slow` back to 0.172** |
| Its decision to **HOLD μ₁** because the gauge's move was all denominator | The gauge rises 2.643 → **3.274**, with the pool up **+46.1%** and confirmations **+4.0%** on the window complete on both sides | **The hold was right then and is wrong now.** **μ₁ 7.8 → 8.2 / 5.6 → 5.9**, at quarter weight |
| Its uncertainty **#5**: would the missing 2026-11-02 row arrive? | It did **not**, 12 days on | **Resolved negative** — permanent resolution loss, as that run said it would be |
| Its uncertainty **#6**: one of five ingested cohort days parser-only, mirror one day behind | The mirror now reaches **the anchor itself**; **zero** parser-only cohort days, zero new conflicts, zero gap fallbacks | **Resolved.** Best ingest state in the series |

**(b) What I changed because of it.**

* **I let an external source overturn an in-repo inference, without letting it overturn an in-repo
  *figure*.** The ECDC note changes what I believe about the reporting *process*; it does not change
  a single count. 5058 is still the value used, the 314 appears nowhere in the arithmetic, and the
  episode moves only `w_slow` and an sd. This is the first week in this series where a web source
  has been load-bearing, and keeping that boundary explicit is the point.
* **I applied the prior run's own test to the gauge and got the opposite answer, so I moved μ₁.**
  Last week's hold was defensible *because* the decomposition was done. Doing the same decomposition
  this week gives a numerator move, so the hold lapses. A test is only worth running if you will
  accept both of its answers.
* **I reversed a cut rather than halving the next one.** The death parameter had been cut twice on a
  retracement that has now retraced. The honest response is to put it back where it was before those
  cuts and then add for the new evidence, not to let a wrong direction decay slowly.
* **I made the move constructible rather than asserted.** 0.404 → 0.435 (full give-back) + 0.013
  (the smaller of the two reversed cuts) = 0.448. A reader can disagree with either term separately.
* **I treated "no dump flagged" as a statement about a filtered series, not about the feed.** §3.4
  and §3.8 are now both labelled as blind to a published-then-withdrawn batch. That is a permanent
  change to how those two diagnostics are read in this series, not a one-week adjustment.
* **I kept the Sunday rule that worked and only re-estimated it.** Two runs ago a rule was replaced
  after one bad reading; the replacement has now had one good reading, which is not a reason to
  replace it again.
* **I did not let the CFR cross-check veto the death move, because I checked whether it could.** The
  sensitivity run in §7 shows the implied CFR barely responds to death `w_slow`, so the +11.0% gap
  is the d:c signal restated, not independent evidence against the parameter.

**(c) Other material differences vs 2026-11-10:**

| quantity | 2026-11-10 | 2026-11-17 | driver |
|---|---|---|---|
| anchor / staleness | 2026-11-07 / 3 d | **2026-11-14 / 3 d** | 7 new sitrep-days |
| cohort observability | 6/7 flow, 5/7 rows; 4 single + 1 merged | **6/7 flow, 6/7 rows; 6 single, 0 merged** | fully resolvable |
| weekly flow, cases / deaths | 388 / 197 over 6 d, completed 460.4 / 231.8 | **386 / 214 over 6 d**, completed **457.4 / 251.4** | Sunday factors 1.11 / 1.05 |
| like-for-like Mon–Sat flow | 388 / 197 | **386 / 214** | cases **−0.5%**, deaths **+8.6%** |
| weekly d:c, Mon–Sat | 0.508 | **0.554** (two-week pooled 0.531, four-week 0.544) | the episode resumes |
| cumulative-CFR drift per day | +0.000125 | **+0.000380** | re-accelerated, 6th positive |
| resolved-outcome CFR change | +0.00023 | **−0.00105** | improving |
| recoveries/day, Mon–Sat | 17.7 | **22.0** | recovered |
| case CV, like-for-like (6-day Mon–Sat) | 0.240 (4-day) | **0.175**, lowest of five | cleanest case week |
| death CV, like-for-like (6-day Mon–Sat) | 0.228 (4-day) | **0.176**, highest of five | dirtiest death week |
| lumpy backfill measured | 0.0% at 4 and 8 wk; max ratio 1.154 / 1.156 | **0.0% at 4 and 8 wk**; max ratio **1.186 / 1.438** — and the detector is now known to be blind to the 314 batch | §3.4, §3.7 |
| congestion gauge (Mon–Sat) | 2.486 → 2.643 (+6.3%, denominator) | **3.274 (+23.9%, numerator)**; pool +46.1% Wed–Sat | regime break |
| isolation stock, series max | 1130 (2026-10-22) | **1681 (2026-11-14)**, +49%; cohort CV 0.339 vs 0.029 | — |
| vintage step | 0 restatements / 52 cells, 1 back-fill | **0 / 65**, 0 back-fills, 0 new absences | sixth clean week |
| 2026-11-02 | absent, might arrive | **absent, permanent** | — |
| sitrep re-issues | 0, fifth week running | **0, sixth week running** (log 5, 40 d before anchor) | — |
| parser state | mirror 1 d behind; 1 of 5 parser-only | **mirror level with the anchor; 0 parser-only; 0 new conflicts; 0 gap fallbacks** | best in series |
| external corroboration | 7 consecutive exact ECDC/UKHSA matches | **12 consecutive**; UKHSA week 45 also reproduces the 510 / 261 increment | — |
| **new external finding** | — | **ECDC 3 Nov: +314 Ituri deaths added by the 31 Oct sitrep after harmonisation, withdrawn 1–2 Nov; = parser 5372 − mirror 5058 exactly** | §3.7 |
| r | 0.98 (0.85–1.12) | **0.99 (0.86–1.13)** | case views 0.974–1.010 |
| cases w_slow / μ₁ | 0.168 (sd 0.086) / 7.8 | **0.172 (sd 0.090) / 8.2** | §4 |
| deaths w_slow / μ₁ | 0.404 (sd 0.128) / 5.6 | **0.448 (sd 0.142) / 5.9** | §4 |
| implied mean delay, cases / deaths | 10.5 / 11.6 d | **10.9 / 12.4 d** | both slower |
| horizon-0 cut | day 6 w.p. 0.97 | **day 6 w.p. 0.975** | third correct bet |
| w_never, cases / deaths | 0.448 / 0.286 | **0.440 / 0.284** (md5 `46106548…`) | same-anchor import |
| cases `unreported_this_week` | 0.954 (90% 0.910–0.979) | **0.957 (90% 0.913–0.981)** | params +0.004, imported −0.001 |
| deaths `unreported_this_week` | 0.923 (90% 0.841–0.967) | **0.933 (90% 0.855–0.973)** | params +0.010, imported −0.000 |
| cases / deaths `still_+4` | 0.477 / 0.343 | **0.471 / 0.348** | cases: the import; deaths: ours |
| recoverable share, cases / deaths | 0.466 / 0.561 (84% / 78% within 2 wk) | **0.474 / 0.566 (82% / 75%)** | both slower |
| implied CFR vs p_bench 0.390 | 0.391 (+0.3%) | **0.433 (+11.0%)** | the d:c rise, not the parameters (§7) |
| draws / seed | 400k / 20261110 | 400k / **20261117** | — |

---

## 10. Main uncertainties

1. **Still no reference-time reporting triangle.** The only triangle this repository contains is
   indexed by data **vintage**, not by onset or death date, and its development factors on the two
   metrics that matter are exactly 1.000 because the counter is cumulative (§3.8). So it
   simultaneously establishes the structural assumption and proves that the report-date series
   carries **no direct information about occurrence-date completeness**. The delay PMF can be
   *constrained*, never *estimated*. This remains the single largest source of uncertainty.
2. **I do not know how old the 314 Ituri deaths were, and it matters a great deal.** If they are a
   one-off clean-up of the whole outbreak since May, the per-week share attributable to *this*
   cohort is small and death `w_slow` should be nearer 0.42; if they are the visible part of a
   recurring monthly harmonisation, 0.448 may be too low. Nothing in the permitted evidence
   distinguishes the two — that would need deaths indexed by date of death. This is the main reason
   the sd widens to 0.142, and it is worth roughly **±0.005** on the death headline (scaling §4.5a).
3. **I do not know whether the 314 have since been absorbed, or ever will be.** The published
   cumulative series shows no step at any date through the anchor, and ECDC's running totals agree
   with the series, so as far as the permitted evidence goes they are still outside. If they re-enter
   in one report in the next four weeks, that report will contain a very large death backfill that
   this file's smooth PMF does not resolve as a spike — the fractions would still be roughly right in
   aggregate, the weekly *shape* would not.
4. **The congestion gauge moved 23.9% and I moved μ₁ by 5%.** The quarter-weight choice rests on
   attributing most of the pool increase to a widening alert net rather than to a slower pipeline,
   and the two are not separately identified here because
   `national_suspected_cases_under_investigation` has been dead for **102 days**. A reader who thinks
   the pipeline genuinely slowed by what Little's law says should take μ₁ to 10.9 / 7.8, worth
   roughly **+0.03 / +0.04** on the headlines — far larger than any other judgement in this file.
   A reader who thinks the pool jump is pure case-finding expansion should hold μ₁ at 7.8 / 5.6,
   worth **−0.004 / −0.004**.
5. **The isolation series itself may have changed meaning.** 651 → 981 → 1676 → 1538 → 1055 → 1681 is
   not how this column has ever behaved (CV 0.339 against 0.029 the week before), and the new maximum
   is 49% above the old one. A definitional change, a reporting-scope change or a parse instability
   would all look like this, and the mirror corroborates the values so I cannot tell them apart. If
   the column's meaning changed, the entire μ₁ move is unfounded.
6. **Dispersion is not the same as lateness**, and this week it split cleanly in opposite directions
   on the two metrics (cases lowest of five, deaths highest of five). A report-date variance
   statistic bounds the variability of the daily reporting process and is strictly silent on its
   mean. Everything `w_slow` does rests on batchiness in *publication*, which is only a proxy for
   batchiness in *ascertainment* — and §3.7 shows publication batchiness can be erased by a filter.
7. **Two of my three diagnostics are now known to be blind to the failure mode that matters.** The
   dump detector (§3.4) and the vintage check (§3.8) can only see what the published, monotone series
   retains. A batch published and withdrawn leaves no trace in either. I have no diagnostic in this
   repository that would catch a second such episode; I caught this one only because the parser
   happened to disagree with the mirror and an external source happened to explain why.
8. **Most of `still_+4` is another model's number** — ~0.44 of the case cohort and ~0.28 of the death
   cohort (§4.2, §8). On cases this week that import more than accounts for the published change in
   `still_+4` and partly masks this model's own upward move in the headline. The import is same-date
   and same-anchor so there is no staleness caveat, yet the two estimates were produced concurrently
   and neither saw the other's output; if that file is revised after this run, this file's `still_+4`
   should be read as conditional on the version named by md5 in §4.2.
9. **What the permitted evidence does not let me assess at all.**
   (i) **Onset-to-report gaps directly** — there is no line list and no onset-date series anywhere in
   the repository, so the whole delay *shape* is literature-constrained rather than measured. In
   particular I cannot measure the *date of death* distribution, which is exactly what §3.6's and
   §10.2's arguments would need to be decisive.
   (ii) **Sub-national heterogeneity** — WHO states plainly that "the aggregate national trend
   conceals substantial variation … across affected provinces and health zones", and the 314-death
   harmonisation was **one province's** (Ituri). UKHSA week 45 counts **67 health zones across 8
   provinces** — unchanged from week 44, so at least the geographic expansion paused this week. The
   repository holds only national aggregates, so this file forecasts a single national mixture and
   cannot decompose it — nor test whether the death-attribution episode is national or Ituri's data
   cleaning showing through the national total.
   (iii) **Testing / case-finding scale-up** — `national_suspected_cases_under_investigation`, the
   only gauge of testing volume, has been dead for **102 days**, so the confounder that would both
   accelerate catch-up *and* surface older backlog is entirely unobservable. It bears directly on
   §10.4: a case-finding expansion would raise the isolation stock *and* eventually the confirmation
   count together, and this week the stock rose while confirmations did not.
   (iv) **What "harmonisation" actually consisted of** — the repository records the conflicting
   values but not the reason; ECDC records the count but not the period the deaths span or the method.
   (v) **Why 10-07 / 10-08 and 11-02 failed to reach this repository while 10-03 and 10-30 were
   recovered** — the metadata records the outcomes but not the causes.

---

## 11. Self-check

Run: `/usr/bin/python3.13 reasoning/code/late_reporting_selfcheck_2026-11-17.py` — **23/23 checks
pass** (exit 0).

* header byte-identical to the required schema; **18 data rows**; `country` = DRC only;
  `forecast_date` = 2026-11-17 on every row
* `anchor_date` = **2026-11-14** and `current_week_ending` = **2026-11-15** re-derived from
  `data/processed/DRC_numerical_data_daily.csv`, not taken from the CSV, and matched against it; the
  anchor row is verified to carry **11376 / 5568** and the 2026-11-02 absence is verified directly
* `horizon_week_ending` = `current_week_ending` + 7k on every row, and the +1..+4 values are the four
  Sundays strictly after forecast_date (**2026-11-22 / 11-29 / 12-06 / 12-13**), exactly as the run
  contract specifies; the 2 × (1 + 4 + 4) grid is exactly complete; `horizon` = 0 exactly for
  `unreported_this_week`
* every fraction ∈ [0, 1] and printed to exactly 3 dp
* `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all 18 rows
* `still_unreported` non-increasing in k, and ≤ `unreported_this_week`, **at every one of the 19
  quantile levels** (guaranteed pathwise by construction, verified numerically; worst violation
  0.0000)
* median coherence: |Σ late(+1..+4) + still_+4 − unreported| = **0.013** (cases) / **0.019**
  (deaths), and the worst per-horizon `still_+k = unreported − Σ_{j≤k} late_+j` gap is **0.013** /
  **0.019** — within the 0.025 tolerance, with the exact arithmetic of the gap given in §4.3
* the run is reproducible: re-running `late_reporting_nowcast_2026-11-17.py` leaves the CSV md5
  unchanged at `8c824ae44a419f7bd290eb4d28cfd9f1`
* every current-outbreak figure traces to `data/processed/` or `forecasts/`; every web input is
  cited with a URL and a retrieval or publication date in §1.2–1.3, and every one was published at
  or before the 2026-11-17T00:00Z cutoff. **Twelve consecutive external exact corroborations on
  both metrics** (ECDC for data up to 10-26, 10-27, 10-28, 11-01, 11-03, 11-04, 11-07, 11-08, 11-09, 11-10, 11-11
  and 11-14; UKHSA at 11-01 and 11-09) and no disagreement over any *level*. **The one web/repo disagreement is recorded
  and resolved in favour of the repository**: the INSP sitrep published 31 October carried a
  cumulative death total 314 higher than the one this repository holds; the repository's 5058 is the
  figure used, 314 enters no calculation, and the episode informs only `w_slow` and an sd (§1.3,
  §3.7, §4).
