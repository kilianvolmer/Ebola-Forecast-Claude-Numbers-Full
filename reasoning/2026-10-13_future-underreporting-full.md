# Reporting-delay / backfill nowcast — 2026 Bundibugyo EVD outbreak (DRC)

**forecast_date:** 2026-10-13
**information cutoff:** 2026-10-13T01:00Z
**current_week_ending:** 2026-10-11 (the latest Sunday on or before forecast_date; cohort week Mon 2026-10-05 → Sun 2026-10-11)
**anchor_date:** 2026-10-10 — cumulative confirmed **8978 cases / 4336 deaths**
**Output CSV:** `forecasts/future_underreporting/2026-10-13_full.csv` — **18 rows, DRC only**
**Prior run:** `forecasts/future_underreporting/2026-10-06_full.csv` / `reasoning/2026-10-06_future-underreporting-full.md` — scored in §9, used as a prior, not copied.

> **What this is.** A nowcast of *recoverable* reporting delay for the **most recent reporting
> week's occurrence cohort**: of the cases (by symptom-onset date) and deaths (by date of death)
> occurring in **2026-10-05 → 2026-10-11** *that will eventually be reported as confirmed*, what
> fraction was **not** reported by the end of that week, and how that missing mass arrives as
> **late reports** over the four following weeks. It is **not** a four-week count forecast, and it
> **excludes** never-reported cases and deaths — those are the separate underreporting task, whose
> output is imported here as a single parameter and bridged in §8.

**Headline — the pipeline gauge has reversed again, to a series maximum, and this week's
dispersion evidence is too thin to argue against it.** Four things moved together.
(i) **Congestion is back and higher than it has ever been in this series.** The pending pool
(suspected cases in isolation) rose from a weekly mean of 843.8 to **962.8 (+14.1%)** while weekly
confirmations fell **487 → 427.9 (−12.1%)**, so stock ÷ confirmations runs
1.900 → 2.194 → 1.733 → **2.250** (§3.4). Every one of the cohort week's six isolation readings
(890 / 1066 / 980 / 950 / 946 / 945) sits above the entire preceding plateau. A pool growing while
output falls is the clean "queue lengthening" signature — cleaner than last week's turn-up, which
could not be separated from re-acceleration. (ii) **The dispersion evidence has collapsed in
power**: the cohort week yields only **n = 3** genuine single-day increments per metric, because
2026-10-07 and 2026-10-08 carry no usable confirmed values and 2026-10-11 is not in the feed. The
case raw CV of **0.016** is an artefact of three near-identical numbers (62 / 63 / 64), not evidence
of a smooth pipeline (§3.2). (iii) **The deaths of 10-07 → 10-09 cannot be resolved into days**:
that three-day block carries **+110 deaths = 36.7/day** against flanking single days of **+27** and
**+21**, a 36% elevation that could conceal a flag-level death day and cannot be tested. The case
block is by contrast flat (62.0/day against 63 and 64) — which is why only the death channel moves
for this reason (§3.3). (iv) **The two death-attribution brakes stopped improving**: the
resolved-outcome CFR is flat across the cohort week (0.6499 / 0.6491 / 0.6495 / 0.6486 / 0.6479)
after four weeks of steady decline, and the unresolved share is flat rather than falling (§3.5).

Pulling the other way: **the vintage step is clean again.** All **31** cells documented by the
2026-10-06 run — including every isolation cell that run saw restated — are **unchanged**, and no
new INSP sitrep re-issue was logged (§3.7). The directly visible retrospective channel that
justified last week's brake did not fire again.

Net: `w_slow` rises (cases 0.175 → **0.180**, deaths 0.390 → **0.415**) and μ₁ rises 0.4 / 0.3 d
(7.5 → **7.9**, 5.3 → **5.6**). Measured on this run's own machinery that revision is worth
**+0.004** (cases) and **+0.008** (deaths) on `unreported_this_week` (§4.5a), and it is **the whole
of this week's move**: the published headlines go **0.954 → 0.957** (cases) and **0.918 → 0.926**
(deaths), while the imported permanent fraction contributes **+0.000 / +0.002** (§4.5b). That is the
mirror image of last week, when the headline barely moved and the entire change in
`still_unreported_+4` was imported.

---

## 1. Sources

### 1.1 Current-outbreak data — repository only

Every current-outbreak figure in this file traces to a file under `data/processed/` or
`forecasts/`. No current-outbreak count was taken from the web (the ECDC cross-checks in §1.3 are
corroborations of the in-repo series, not inputs).

| File | What is used |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC daily cumulative confirmed cases / deaths / recovered / suspected-in-isolation, **2026-05-14 → 2026-10-10 (141 rows**, 7 more than the 2026-10-06 run). Cohort-week opening boundary observed (cases **8603**, deaths **4148** at 2026-10-04); **closing boundary 2026-10-11 is NOT in the feed** — the last row is 2026-10-10 (cases **8978**, deaths **4336**). Interior cells 2026-10-07 and 2026-10-08 carry `recovered` and `isolation` but **no** confirmed case/death value; 2026-10-03 has **no row at all** |
| `data/processed/DRC_numerical_data_daily_metadata.json` | `github` block: the mirror's `latest_date` is **2026-10-06** on the four live columns — it has fallen **4 days behind the anchor** again (it was level last run). `insp_fallback`: the direct scrape of **N°149 = 2026-10-10**, `https://insp.cd/sitrep-n149-mve-bdbv-10-10-2026/`, returning cases **8978**, deaths **4336**, recovered **2356**, isolation **945** — the direct parser has **recovered** on the headline columns. `insp_gap_fallbacks`: N°148 (2026-10-09) likewise usable; **N°146 (10-07) and N°147 (10-08) returned the degenerate 4 / 2**, so their confirmed cells were rejected. `github_parser_conflicts`: **4 conflicts since 2026-09-20**, all `github_retained`, all of the 4 / 2 kind (N°141, 143, 144, 145). `national_cumulative_suspected_cases` / `…_under_investigation` still stop at **2026-08-04/05**, `…_suspected_deaths` at **2026-07-11** |
| `data/processed/outdated_INSP_reports.csv` | Log of superseded INSP sitreps. **Still 5 entries — no new one this week.** The most recent remains report_date 2026-10-01, N°140, `moved_at 2026-10-05`, superseded by `2026-10-01_n141_INSP_report.pdf` |
| `forecasts/underreporting/2026-10-13_full.csv` | The dedicated **permanent-undercount** estimator's own 2026-10-13 output, imported verbatim as `w_never` (§4.2). It is **same-date and same-anchor (2026-10-10)** as this forecast, so no staleness widening applies. DRC `underreporting_rate` medians **0.455** (cases) and **0.291** (deaths). It appeared in the tree *while this run was in progress* (five other forecasting agents run concurrently here); the version used has md5 `aa9c6909e9a3689eeb7e4cc508270b5a` |
| `reasoning/2026-10-06_future-underreporting-full.md` | The prior run — its documented cumulative cells are the earlier **vintage** for the revision check (§3.7), its completion estimate, its congestion call and its horizon-0 assumption are scored in §9, and its parameters are the starting point for §4 |

Uganda is out of scope: the deliverable is **DRC only** (§6). No `prior_forecasts/` mount was
provided, so the prior was read directly from the two files named above.

**Data quality.** Across all 141 rows: **0 monotonicity violations** on cumulative cases, deaths and
recoveries; **0 ordering violations**. Three things changed since the last run:

* **The feed has three days without a usable confirmed value in the last four weeks**, against zero
  in the eight weeks before: **2026-10-03** (no row at all — a genuine publication/ingest gap) and
  **2026-10-07 / 2026-10-08** (sitreps N°146 / N°147 exist and carry isolation and recovered
  values, but their confirmed columns parsed as the degenerate 4 / 2 and were rejected). Over
  2026-09-14 → 2026-10-10 that is **24 of 27 calendar days** with a usable confirmed value.
* **The source for the leading edge has flipped.** The GitHub mirror stops at 2026-10-06; the
  anchor and the preceding day (2026-10-09, 2026-10-10) come from the **direct INSP parser alone**,
  which had been returning 4 / 2 on N°141 → N°147 and then recovered on N°148 / N°149. Last run the
  dependence was the other way round. §1.3 provides the only independent corroboration available,
  and it matches exactly.
* **Weekly totals are still taken as differences of cumulative values at the week boundaries**,
  never as sums of daily increments, so the two interior gaps cost no mass — only the ability to
  resolve the week into single days. The evidence script prints the boundary dates it used for
  every week.

### 1.2 Method and delay-shape literature (web, public, non-actionable)

Nowcasting / right-truncation method (all carried from earlier runs in this series; none moved):

* **Tariq A, Yan P, Bleichrodt A, Chowell G (2025).** *Nowcast-It: A Practical Toolbox for Real-Time
  Adjustment of Reporting Delays in Epidemic Surveillance.* **Viruses** 17(12):1598,
  doi:10.3390/v17121598 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/>. "real-time reports
  of current disease burden often substantially underestimate the number of cases"; on **weekly
  Ebola data from the DRC** they tested delay windows *m* = 3, 6, 7, 8, 9, 11 and selected
  **m = 7 weeks**. This is the published warrant for letting the delay parameters move each run **in
  either direction** rather than holding a fixed PMF — and this week it is the warrant for moving
  them back *up* one week after moving them down.
* **McGough SF, Johansson MA, Lipsitch M, Menzies NA (2020).** *Nowcasting by Bayesian Smoothing.*
  **PLoS Comput Biol** 16(4):e1007735 — the delay-probability vector β_d over a reporting triangle,
  with occurred-but-not-yet-reported estimated as N_t = Σ_d n_{t,d}. **This is the structure adopted
  in §4**, with β_d supplied from literature + in-repo calibration rather than learned from a
  reference-time triangle (§10.1).
* **Johnson KE, Tang ML, Tyszka E, et al.** *Baseline nowcasting methods for handling delays in
  epidemiological data.* **Wellcome Open Res** 10:614, doi:10.12688/wellcomeopenres.25027.2 —
  <https://pmc.ncbi.nlm.nih.gov/articles/PMC13005074/>. "Reporting delays can create downward bias
  in the latest data." Its chain-ladder machinery is what §3.7 applies to the only triangle this
  repository contains.
* **Charniga K, Park SW, Akhmetzhanov AR, et al. (2024).** *Best practices for estimating and
  reporting epidemiological delay distributions.* arXiv:2405.08841 — "delays are often right
  truncated when being estimated in real time"; and, the reason the within-week growth `r` is
  carried explicitly, "during a rapidly growing or declining outbreak, overrepresentation or
  underrepresentation, respectively, of recently infected cases in the data can lead to bias".
* **Beesley LJ, Osthus D, Del Valle SY (2022).** *Addressing delayed case reporting in infectious
  disease forecast modeling.* **PLoS Comput Biol** 18:e1010115 — "forecasting models may often
  underestimate the current and future disease burden". Its counsel against chasing short runs of
  movement in an indirectly identified parameter is why this week's rise in μ₁ is **partial**
  (7.5 → 7.9, not back past the 09-29 level and beyond) even though the congestion gauge is at a
  series maximum.
* **CDC (2026).** *Use of Nowcasting to Estimate Real-Time Transmission Trends During a Measles
  Outbreak — South Carolina, October 2025–March 2026.* **MMWR** 75(33) —
  <https://www.cdc.gov/mmwr/volumes/75/wr/mm7533a1.htm>. "provisional counts were less complete at
  the end of the observation period" because of "reporting delays and backfilling"; on one date the
  provisional data held only **"25.7% of final counts"**. An independent contemporary demonstration
  that the *latest* point of a provisional series can be badly incomplete.
* **New this run, as a corroborating pointer only (sets no parameter).** A search for nowcasting
  methods that handle **irregular reporting and missing report days** — this week's distinctive
  problem — surfaced **Günther F, et al., *Nowcasting the COVID-19 pandemic in Bavaria*,
  Biometrical Journal, doi:10.1002/bimj.202000112**
  (<https://epub.uni-regensburg.de/50604/>, retrieved 2026-10-13), whose delay distribution is
  allowed to vary with time **and with the weekday of reporting**. I verified the DOI, journal and
  year from the fetched PDF metadata but **could not extract the article text**, so no sentence is
  quoted and nothing is taken from it beyond the existence of weekday-dependent delay modelling,
  which is the published precedent for the day-of-week completion machinery in §3.1. The search
  returned **no** method that models irregular *aggregation* intervals of the kind the 10-07 → 10-09
  block creates; that gap is recorded as an uncertainty in §10.2 rather than papered over.

EVD reporting-delay magnitudes (carried from the 2026-09-29 run, where each was re-verified; none
moved and no new verification was attempted this week):

| Source | Verbatim estimate |
|---|---|
| Akhmetzhanov AR, Lee H, Jung SM, Kayano T, Yuan B, Nishiura H (2019), *Analyzing and forecasting the Ebola incidence in North Kivu, DRC, from 2018-19 in real time*, **Epidemics** 27:123–131, doi:10.1016/j.epidem.2019.05.002 | "The mean reporting delay was estimated at **11.6 days (95% CI: 11.3, 11.9)**." Also: "**It should be remembered that the latest count of cases is likely underestimated in real time**" |
| Tariq A, Roosa K, Mizumoto K, Chowell G (2019), *Assessing reporting delays and the effective reproduction number: The Ebola epidemic in DRC, May 2018-January 2019*, **Epidemics** 26:128–133, doi:10.1016/j.epidem.2019.01.003 | "The average reporting delay exhibited **81.1% decline** from a mean of 17.4 weeks … to **3.3 weeks (95% CI 2.7-4.2) in September, 2018**." And "**deliberate attacks on the health care workers has hindered epidemiological surveillance activities, leading to substantial reporting delays**" |
| Mizumoto K, Tariq A, Roosa K, Kong J, Yan P, Chowell G (2019), **Euro Surveill** 24(42):1900588, doi:10.2807/1560-7917.ES.2019.24.42.1900588 | **11.02 d (CI 10.28–11.8), September 2019** — carried as a corroborating magnitude only |

**The three mature-response DRC EVD benchmarks agree at 11.0 / 11.6 / 11.9 d.** All derive from
**weekly** WHO sitreps and so carry up to a week of aggregation lag that does not apply to INSP's
**daily** publication, which is why this file's case mean sits a little beneath the band. This run:
**10.80 d (cases) / 11.78 d (deaths)**, against 10.39 / 11.23 last run and 10.96 / 11.73 the run
before. The death mean is inside the band; the case mean is 0.2 d under it — the closest the case
channel has come to the benchmark band in this series.

### 1.3 Public qualitative context on this outbreak (web) — no figures taken as inputs

* **ECDC, *Ebola disease outbreak in the Democratic Republic of the Congo and Uganda*,
  epidemiological update page, last updated 12 October 2026 13:35** —
  <https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda> (retrieved
  2026-10-13; published before this run's cutoff). As of 11 October 2026, DRC has reported
  "**8 978 confirmed cases**" including "**4 336**" deaths among confirmed cases, from **data up
  until 10 October 2026**; "**65 of 167 health zones are affected**" across seven provinces (Ituri,
  North Kivu, South Kivu, Haut-Uélé, Tshopo, Bas-Uélé, Sud Ubangi); and, verbatim, "**Data reported
  by DRC on confirmed cases and deaths are under continuous review and harmonisation.**"

  Three uses. First, **independent corroboration of the in-repo anchor**: ECDC's 8 978 / 4 336
  "data up until 10 October" is **identical** to the in-repo series at 2026-10-10. That matters more
  than usual this week, because the anchor rests on the direct INSP parser alone and that parser was
  returning degenerate values for the seven preceding reports (§1.1); the external check passes
  exactly. Second, the "continuous review and harmonisation" sentence is an explicit,
  publisher-adjacent statement that the leading edge of this series is provisional — it is why
  `w_slow` is not cut back towards its September floor even though the vintage step was clean.
  Third, **geographic expansion continues at about one health zone a week**: 63 (WHO DON, 25 Sep)
  → 64 (ECDC, 5 Oct) → **65** (ECDC, 12 Oct). Newly affected peripheral zones have longer pathways,
  which supports the direction of the μ₁ move.

* **ECDC, *Communicable disease threats report*, week 41, 3–9 October 2026** —
  <https://www.ecdc.europa.eu/sites/default/files/documents/communicable-disease-threats-report-week-41-2026.pdf>
  (retrieved 2026-10-13). Reports that on 7 October DRC had "a total of **8 728 confirmed cases,
  including 4 205 related deaths** (from data up until 6 October)". This is a **second exact match**
  to the in-repo series, at 2026-10-06 — the last date the GitHub mirror covers. The two ECDC
  readings bracket the cohort week and both agree with the repository; no disagreement with the
  series to record. It also notes Kenya's announcement on 6 October of a first imported EVD case
  from DRC — out of scope here (spillover is a separate forecast) and used for no parameter.

* **WHO, Disease Outbreak News, *Ebola disease caused by Bundibugyo virus — Democratic Republic of
  the Congo*, 2026-DON618, published 25 September 2026** —
  <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618> (carried; re-checked
  2026-10-13 — the WHO outbreak situation page
  <https://www.who.int/emergencies/situations/ebola-outbreak---drc-2026> still lists no newer DON or
  situation report, so DON618 remains current at this cutoff). Verbatim, still load-bearing:
  "conflict, insecurity, displacement, and limited access to basic services continue to affect
  outbreak control"; these constraints "continue to hamper **surveillance, case finding, contact
  tracing** …"; "the aggregate national trend conceals substantial variation in transmission
  intensity across affected provinces and health zones".

* **WHO response context, noted but deliberately not opened.** The same WHO situation page lists a
  publication dated **9 October 2026**, *Surveillance, case investigation and contact tracing in
  filovirus disease outbreaks* (<https://www.who.int/publications/i/item/387838>), and one dated
  5 October 2026 on public health advice for displaced populations. I recorded only that WHO issued
  updated surveillance guidance inside the cohort week — a population-level signal that the
  surveillance system is being reinforced — and **did not open, fetch or summarise either document**,
  because case-investigation and contact-tracing guidance is operational implementation detail
  outside this task's safety boundary. **No parameter in this file derives from them.**

* **CDC, *Notes from the Field: Characteristics and Monitoring of the 2026 Outbreak of Ebola Disease
  Caused by Bundibugyo Virus — Democratic Republic of the Congo, August 2026*, MMWR 75(35),
  published 10 September 2026** — <https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm> (carried
  from the 2026-10-06 run for the single parameter it supports). Verbatim, population-level
  surveillance findings only: "**More than one half (59%) of confirmed Ebola deaths are occurring
  outside an Ebola treatment unit (ETU)**" (target 0%); **alerts investigated within 24 hours 83%**
  (target >90%); **contact tracing completeness 82%** (target >95%); **new cases who were known
  contacts 15–20%** (target >90%); and "Current data were not available for several response
  indicators … underscoring ongoing data gaps in this complex public health response."

  Why this is in a delay forecast: the **59% community-death share** is the structural reason the
  death channel keeps a heavier lumpy weight than the case channel even in a quiet week — a death
  outside an ETU reaches the confirmed count through post-mortem confirmation and retrospective
  attribution, not through an already-open case record. The 83% / 82% / 15–20% indicators are the
  population-level evidence that detection is not instantaneous, consistent with a mean delay near
  10–12 d rather than near 3 d.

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
| `reasoning/code/late_reporting_evidence_2026-10-13.py` | All of §3 and §9: weekly totals by cumulative-boundary differencing, day-of-week factors and the completion of the partial week, dispersion (raw and detrended), the batch detector, the congestion gauge, death-attribution signals, cadence / parser / re-issue state, publication coverage, the 10-07 → 10-09 block, the vintage revision check, and the scoring of the 2026-10-06 run. Writes `reasoning/code/_late_evidence_2026-10-13.json`. **Sets no parameter — it only measures.** |
| `reasoning/code/late_reporting_nowcast_2026-10-13.py` | §4–§8: the delay PMF, the 400 000-draw Monte Carlo, the published quantiles, the sensitivity and revision-attribution blocks, the week-on-week decomposition and the implied counts. **Writes `forecasts/future_underreporting/2026-10-13_full.csv`** and `reasoning/code/_late_params_2026-10-13.json`. Every judgement call is a named constant with its evidence in the comment beside it. |
| `reasoning/code/late_reporting_selfcheck_2026-10-13.py` | §11: re-derives the frame from the series and verifies every requirement in the task spec against the written CSV. Exit 0 iff all pass. |

Run order: evidence → nowcast → selfcheck (interpreter: `/usr/bin/python3.13`, the one in this
environment carrying numpy/scipy). Seed **20261013**, 400 000 draws; re-running reproduces the CSV
byte for byte given the same `forecasts/underreporting/2026-10-13_full.csv`
(md5 `aa9c6909e9a3689eeb7e4cc508270b5a`).

---

## 2. Frame

* **Country.** **DRC only.** Active transmission, **65 of 167 health zones across seven provinces**.
* **forecast_date** = **2026-10-13**; information cutoff **2026-10-13T01:00Z**.
* **anchor_date** = **2026-10-10**, the latest date on or before the cutoff on which the DRC series
  reports a cumulative confirmed value. **anchor** = cases **8978**, deaths **4336** (both from the
  same row, INSP N°149). The feed is **3 days** stale at forecast_date (last run: 4).
* **current_week_ending** = **2026-10-11**, the latest Sunday on or before forecast_date (verified:
  2026-10-11 is a Sunday, 2026-10-13 is a Tuesday). The **cohort** is cases with symptom onset, and
  deaths with date of death, in **Mon 2026-10-05 → Sun 2026-10-11**, restricted to those that will
  eventually be reported as confirmed.
* **Observability — two different numbers, and the distinction matters this week.** The cumulative
  counter spans Sun 2026-10-04 → Sat 2026-10-10, so **6 of the week's 7 days of flow are observed**
  by differencing (375 cases / 188 deaths); only **Sun 2026-10-11** is unobserved. But only
  **4 of 7 days** (10-05, 10-06, 10-09, 10-10) can be resolved into **single-day increments**,
  because 10-07 and 10-08 carry no usable confirmed value. The first number drives the week's total
  and the completion; the second drives every dispersion and batch statistic, and it is the weakest
  it has been in this series.
* **Horizon 0** is the last sitrep published *within* the cohort week. Sitrep numbering runs
  **N°143 = 2026-10-04 … N°149 = 2026-10-10**, one number per day, so **N°150 = 2026-10-11** is
  expected; and all three Sundays in the 2026-09-14 → 2026-10-10 window (09-20, 09-27, 10-04) carry
  usable confirmed values. Against that, 2026-10-03 has no row at all. §4.1 encodes this as a
  0.90 / 0.10 mixture over the horizon-0 data-cut day — a **narrower** mixture than last run's
  three-way one, because only one closing day is unobserved rather than two.
* **Occurrence definition.** Cases = date of symptom onset; deaths = date of death (McGough et al.
  2020). This is what makes horizon 0 large: a case with onset on Sun 2026-10-11 has essentially no
  chance of appearing in a report dated 2026-10-11.
* **Horizons.** +1 = **2026-10-18**, +2 = **2026-10-25**, +3 = **2026-11-01**, +4 = **2026-11-08** —
  verified as the first four Sundays strictly after forecast_date, and equal to
  `current_week_ending` + 7k.

---

## 3. Truncation and delay-shape evidence (arithmetic)

All of this section is produced by `late_reporting_evidence_2026-10-13.py`; the figures below are
its printed output.

### 3.1 Weekly report-date totals — the turn-up did not persist

Mon–Sun weeks labelled by their ending Sunday. Every total is a difference of **cumulative** values
at the week boundaries, so interior missing cells never drop a day.

| week ending | new confirmed cases | new confirmed deaths | d:c | days of flow observed |
|---|---|---|---|---|
| 2026-08-16 | 640 | 367 | 0.573 | 7 |
| 2026-08-23 | 563 | 302 | 0.536 | 7 |
| 2026-08-30 | 516 | 270 | 0.523 | 7 |
| 2026-09-06 | 586 | 276 | 0.471 | 7 |
| 2026-09-13 | 572 | 284 | 0.497 | 7 |
| 2026-09-20 | 475 | 222 | 0.467 | 7 |
| 2026-09-27 | 383 | 192 | 0.501 | 7 |
| 2026-10-04 | **487** | **224** | 0.460 | 7 (flow; only 6 rows — 2026-10-03 absent) |
| **2026-10-11** | **375 observed (6 d) → 427.9 completed** | **188 → 219.8 completed** | **0.501** | **6** |

Week-on-week ratios: cases 0.830 → 0.806 → **1.272** → **0.770**; deaths 0.782 → 0.865 → **1.167**
→ **0.839**.

**Like-for-like Mon–Fri**, which uses no day-of-week factor at all: cases **8914 − 8603 = 311** this
week against **8442 − 8116 = 326** last week = **0.954**; deaths **4315 − 4148 = 167** against
**4080 − 3924 = 156** = **1.071**. So the case channel is flat-to-down on the raw data and the death
channel is up — the two moved apart this week, after moving together last week.

**Two longer views, because the single-week ratio is now clearly unstable.** Over two weeks,
383 → 487 → 427.9 is a ratio of **1.117**, i.e. **1.057 per week** on cases (deaths 192 → 224 →
219.8 = 1.145, **1.070 per week**). Over four weeks against the four before,
443.2 / 559.25 = **0.793**, i.e. **0.944 per week** on cases (deaths 214.4 / 283.0 = 0.758,
**0.933 per week**). The short view says mildly rising, the long view mildly falling. This is the
central reason `r` is set near 1 with a wide band (§4) and why the headline is deliberately made
insensitive to it (§4.4).

**Completing the missing Sunday.** Day-of-week factors over the eight complete weeks ending
2026-10-04 (genuine consecutive-day increments only; overall mean 75.10 cases/day,
38.38 deaths/day):

| | Mon | Tue | Wed | Thu | Fri | Sat | Sun |
|---|---|---|---|---|---|---|---|
| cases, mean/day (factor) | 70.4 (0.937) | 73.2 (0.975) | 83.8 (1.115) | 73.5 (0.979) | 80.0 (1.065) | 79.9 (1.063) | 65.0 (0.865) |
| deaths, mean/day (factor) | 39.6 (1.033) | 38.4 (1.000) | 36.8 (0.958) | 34.1 (0.889) | 39.6 (1.033) | 41.3 (1.076) | 38.9 (1.012) |

Mon–Sat is **0.8764** of a case week and **0.8554** of a death week (against the naive 6/7 = 0.8571).
Completed: **375 / 0.8764 = 427.9 cases** and **188 / 0.8554 = 219.8 deaths** (flat scale-up 437.5 /
219.3 — within 2.2% and 0.2%). The completion feeds only the §3.4 denominator and the §7 implied
counts; **no published fraction depends on it.** Its calibration is scored in §9a.

Cohort-week increments — note what is and is not resolvable:

| date | cases | deaths |
|---|---|---|
| Mon 2026-10-05 | +62 | +30 |
| Tue 10-06 | +63 | +27 |
| Wed 10-07 – Fri 10-09 | **+186 over three days (62.0/day)** | **+110 over three days (36.7/day)** |
| Sat 10-10 | +64 | +21 |
| Sun 10-11 | *not in the feed* | *not in the feed* |

### 3.2 Dispersion — the statistic has lost its power, not changed its value

Dispersion of *genuine* single-day increments, with a detrended version that removes the within-week
log-linear trend so a rising or falling week is not penalised:

| week ending | cases n | raw CV | detrended CV | deaths n | raw CV | detrended CV |
|---|---|---|---|---|---|---|
| 2026-08-16 | 7 | 0.248 | 0.256 | 7 | 0.215 | 0.218 |
| 2026-08-23 | 7 | 0.180 | 0.129 | 7 | 0.162 | 0.140 |
| 2026-08-30 | 7 | 0.187 | 0.182 | 7 | 0.159 | 0.127 |
| 2026-09-06 | 7 | 0.117 | 0.119 | 7 | 0.295 | 0.311 |
| 2026-09-13 | 7 | 0.167 | 0.166 | 7 | 0.110 | 0.097 |
| 2026-09-20 | 7 | 0.151 | 0.116 | 7 | 0.150 | 0.151 |
| 2026-09-27 | 7 | 0.261 | 0.248 | 7 | 0.397 | 0.376 |
| 2026-10-04 | 5 | 0.169 | 0.130 | 5 | 0.185 | 0.172 |
| **2026-10-11** | **3** | **0.016** | **0.005** | **3** | **0.176** | **0.019** |

Against the median of the eight complete weeks before the cohort week (cases raw 0.175, detrended
0.148; deaths raw 0.173, detrended 0.161), the cohort week reads "below" on three of four measures
and "at" on the fourth — **the same verdict as last week, but it means almost nothing now.** The
case series is 62 / 63 / 64: three near-identical numbers produce a CV of 0.016 whatever the
underlying process is. With n = 3 the sampling distribution of a CV is extremely wide, and the three
surviving days are not even consecutive (Mon, Tue, Sat), so any within-week structure in Wed–Fri is
invisible by construction.

**The operational consequence.** Last week's `w_slow` cut was justified by a genuine n = 5
reversion from series maxima. This week there is no comparable evidence in either direction, so
`w_slow` should not be driven by the CV at all; it is set from the structural and weekly-scale
evidence instead (§3.3, §3.4, §3.6) and its **sd is widened** to reflect that the sharpest
discriminating statistic is unavailable. The standing caution applies with extra force: a
*report-date* dispersion statistic bounds the **variance** of the daily reporting process, not its
**mean** (§10.5).

### 3.3 How much of the missing mass is *demonstrably* lumpy — and what cannot be tested

Detector: a genuine one-day increment above **2.0× the trailing 7-day median** *and* at least **30
events above it**.

* 4 weeks ending 2026-10-11: cases **0 / 1373 = 0.0%**; deaths **0 / 648 = 0.0%**
* 8 weeks ending 2026-10-11: cases **0 / 3610 = 0.0%**; deaths **0 / 1780 = 0.0%**
* Last flagged dump on either metric: **2026-07-22 — 81 days before the week end**

Cohort-week maxima on the days that can be tested:

| metric | largest testable cohort-week day | increment | trailing 7-day median | ratio |
|---|---|---|---|---|
| cases | Sat 10-10 | +64 | 62.5 | **1.024** |
| deaths | Mon 10-05 | +30 | 30.0 | **1.000** |

**The untestable block is the point this week.** Wed 10-07 → Fri 10-09 carries **+186 cases** and
**+110 deaths**. On cases that is **62.0/day** against flanking single days of **+63** (10-06) and
**+64** (10-10) — indistinguishable from the rest of the week, so no case lump is hidden there. On
deaths it is **36.7/day** against flanking **+27** and **+21**, i.e. **36% above** the week's
testable mean of 26.0. A flag-level death day inside the block would need roughly **+56 or more** on
one day (2.0 × a trailing median near 28), which requires a markedly skewed split of the 110 but is
not excluded by anything in the feed. **The sitreps for 10-07 and 10-08 exist** (N°146, N°147) and
carried isolation and recovered values, so this is an *observation* gap in this repository, not a
publication gap — which caps how alarming it should be, but does not make it testable.

Two standing cautions, both applied as brakes. (i) These figures remain **lower bounds** on the late
share: only *lumpy* backfill shows up in a report-date series, and diffuse late reports are
indistinguishable from on-time ones. (ii) n = 3 on both metrics — the detector's power is the lowest
in this series, so "no dump detected" is much weaker evidence than it looks.

### 3.4 The pipeline gauge — reversed again, and at a series maximum

`national_suspected_cases_under_investigation` has had **no value since 2026-08-05** (14673) — now
**66 days** stale. The largest pipeline gauge remains unreadable, and with it the testing-scale-up
confounder (§10.8iii).

`national_suspected_cases_in_isolation` is readable on every day of the cohort week:

| date | 10-05 | 10-06 | 10-07 | 10-08 | 10-09 | 10-10 |
|---|---|---|---|---|---|---|
| stock | 890 | **1066** | 980 | 950 | 946 | 945 |

| week ending | isolation weekly mean | weekly confirmations | stock / confirmations |
|---|---|---|---|
| 2026-08-30 | 789.9 (n=7) | 516 | 1.531 |
| 2026-09-06 | 813.4 (n=7) | 586 | 1.388 |
| 2026-09-13 | 855.6 (n=7) | 572 | 1.496 |
| 2026-09-20 | 902.7 (n=7) | 475 | 1.900 |
| 2026-09-27 | 840.4 (n=7) | 383 | 2.194 |
| 2026-10-04 | 843.8 (n=6) | 487 | **1.733** |
| **2026-10-11** | **962.8 (n=6)** | **427.9 (completed)** | **2.250** |

**This is the strongest single signal in the run.** The pending pool rose **14.1%** (843.8 → 962.8)
while weekly confirmations fell **12.1%** (487 → 427.9). Both the numerator and the denominator move
the same way, which is the clean *queue-lengthening* signature; last week's reading had a flat pool
and rising output, the clean *converting* signature. The ratio **2.250** is the maximum of the
series. Note also that the elevation is not one spike: the 1066 on 10-06 comes from the GitHub
mirror, and the four readings that follow (980 / 950 / 946 / 945) come from the direct INSP parser —
two different sources, both well above the preceding plateau of roughly 760–890.

**What the week ending 2026-10-04 looks like in hindsight.** With its true denominator (487, not the
prior run's estimate of 449.2) that week's ratio is **1.733**, i.e. an even sharper conversion than
the prior run measured. The three-week sequence 2.194 → 1.733 → 2.250 reads as **one discharge week
followed by one rebuild week** — a pulsing pipeline rather than a trending one. That pulsing is
itself weekly-scale batchiness, and it is the main argument for nudging `w_slow` up rather than down
in a week when the daily dispersion statistic is uninformative.

### 3.5 Death-attribution signals — the brakes stopped improving

* **Apparent cumulative CFR drift is flat but no longer flattening, and it changed sign twice.**
  0.4836 (09-13) → 0.4826 (09-20) → 0.4835 (09-27) → 0.4822 (10-04, **−0.000190/day**) → 0.4830
  (10-10, **+0.000133/day**). Still inside the ±0.0006/day band the whole series has kept, so large
  retrospective attribution onto older cohorts is not happening — but last week's reading was
  −0.000038/day, the flattest in the series, and the two since are 3–5× larger in magnitude.
* **The resolved-outcome CFR has stopped falling and the unresolved share has stopped easing.**
  resolved CFR = deaths/(deaths+recovered): 0.6527 (09-27) → 0.6483 (10-02) → **0.6499 (10-04)** →
  0.6491 → 0.6495 → 0.6486 → **0.6479 (10-10)**. Unresolved share of confirmed cases: 0.2592 →
  0.2546 → **0.2580** → 0.2571 → 0.2582 → 0.2536 → **0.2546**. After four weeks of steady decline
  on both, the cohort week is flat on both. Outcomes are no longer being recorded *faster*.
* **The weekly d:c ratio is stable**: 0.497 / 0.467 / 0.501 / 0.460 / **0.501**; 4-week pooled over
  full weeks **0.4810**. The two channels are not structurally diverging, even though their
  like-for-like weekly moves differed this week.

These, together with the untestable death block, are why the death channel gives back last week's
cut in full while the case channel moves only slightly. The structural floor stays above the case
channel's because 59% of confirmed Ebola deaths occur outside an ETU (§1.3).

### 3.6 Cadence, the parser, and re-issues

* **Publication coverage is no longer perfect.** Over 2026-09-14 → 2026-10-10, **24 of 27** calendar
  days carry a usable confirmed-case value. The three that do not are **2026-10-03** (no row at all
  — a genuine publication/ingest gap, the first in this series) and **2026-10-07 / 2026-10-08**
  (sitreps N°146 / N°147 exist and carry isolation and recovered values; their confirmed columns
  parsed as 4 / 2 and were rejected). Sitrep numbering is otherwise one per day
  (N°143 = 10-04 … N°149 = 10-10). Publication lag L (data cut before the nominal report date) kept
  at **U(0.5, 2.0) d**. With day 0 = Mon 2026-10-05 the cuts are ≈ **4.75 (or 3.75), 11.75, 18.75,
  25.75, 32.75**.
* **The direct grid parser has partially recovered, and the mirror has fallen behind.** The parser
  returned the degenerate 4 / 2 on N°141 (10-01) and N°143–N°147 (10-04 → 10-08) but **usable values
  on N°148 (10-09) and N°149 (10-10)**. Meanwhile the GitHub mirror stops at **2026-10-06**. So the
  anchor and the day before it rest on the direct parser alone — the reverse of last week's
  single-sourcing. ECDC's two independent readings (8 728 / 4 205 at 10-06 and 8 978 / 4 336 at
  10-10) match the repository exactly at both ends of the cohort week (§1.3), which is the only
  cross-check available and it passes.
* **No new sitrep re-issue.** `outdated_INSP_reports.csv` still carries **5 entries**; the last,
  N°140 → N°141, was logged `moved_at 2026-10-05`. After two re-issues in two weeks, this week had
  none.

### 3.7 The revision triangle — a clean step again

Comparing the current file against the cumulative cells documented in
`reasoning/2026-10-06_future-underreporting-full.md` (that run's vintage of the same file):

| check | result |
|---|---|
| cumulative confirmed **cases/deaths** at 2026-09-12, 09-18, 09-20, 09-26, 09-27, 09-28, 09-29, 09-30, 10-01, 10-02 (20 cells) | **all unchanged** |
| `isolation` at 09-23, 09-24, 09-25, 09-26, 09-27, 09-28, 09-29, 09-30, 10-01, 10-02 (10 cells) | **all unchanged** — including the three cells the prior run saw restated |
| `recovered` at 2026-10-02 | **unchanged** |
| **restatements of any kind, across all 31 checked cells** | **0** |

So the one non-clean vintage step this series has recorded (the 2026-10-06 run's three isolation
restatements and six back-fills) was the correction of a known parse fault, and it did **not**
become a pattern. That weakens — though it does not remove — the "live retrospective channel" brake
added last week, and it is why the case `w_slow` rises by only +0.005 rather than more.

It also re-establishes the negative recorded in §10.1: the only triangle this repository contains is
indexed by data **vintage**, not by onset or death date, so the report-date series carries **no
direct information about occurrence-date completeness**. The delay PMF below is *constrained* by
literature shape plus §3 arithmetic; it is never *estimated*.

---

## 4. The delay PMF

Structure, per metric, over events that are **ever** reported:

> delay ~ (1 − w_slow) · Gamma(mean μ₁, CV c₁) + w_slow · Gamma(mean μ₂, CV c₂)

plus **w_never** = the fraction of TRUE events *never* captured (imported, §4.2), and a
report-availability grid (§4.1). Onset days within the week are weighted by the within-week growth
`r`. Every parameter is drawn — **400 000 Monte-Carlo draws, seed 20261013** — so the published
intervals are genuine delay uncertainty, not Poisson noise.

| | DRC cases | DRC deaths |
|---|---|---|
| μ₁ (median, 90%) | **7.9 d (6.0–10.8)** ← 7.5 (5.8–10.2) | **5.6 d (3.3–8.3)** ← 5.3 (3.1–7.9) |
| c₁ | 0.65 | 0.70 |
| μ₂ (median, 90%) | 24.0 d (15.0–36.0) *held* | 20.5 d (13.0–31.5) *held* |
| c₂ | 0.50 | 0.55 |
| **w_slow (mean, sd)** | **0.180 (0.088)** ← 0.175 (0.082) | **0.415 (0.115)** ← 0.390 (0.108) |
| w_never (mean, sd) — *imported, §4.2* | **0.455 (0.0927)** ← 0.449 (0.0933) | **0.291 (0.0970)** ← 0.273 (0.0948) |
| report availability | daily; horizon-0 cut day 6 / 5 w.p. 0.90 / 0.10; lag U(0.5, 2.0) d | same |
| within-week growth r | **0.96 (0.83–1.11)** ← 1.00 (0.86–1.17) | same |
| **implied mean delay** | **10.80 d** (MC median 10.75, 90% 7.85–15.30) ← 10.39 | **11.78 d** (MC median 11.79, 90% 7.83–18.21) ← 11.23 |

**Where each move comes from.**

* **Cases, μ₁ 7.5 → 7.9 d (90% band 5.8–10.2 → 6.0–10.8).** The congestion gauge reversed: stock ÷
  confirmations 2.194 → 1.733 → **2.250**, a series maximum, with the pool up 14.1% *and*
  confirmations down 12.1% (§3.4). Both halves of the ratio move the same way, so this reading is
  less ambiguous than last week's. Supporting: geographic expansion continues, 64 → **65** affected
  health zones (ECDC, 12 Oct), and newly affected peripheral zones have longer pathways.
  **Brakes (why +0.4 d and not more):** Beesley et al. (2022) counsel against chasing one week of
  movement in an indirectly identified parameter, and this *same gauge* said the opposite one week
  ago; four of the six cohort-week pool readings come from the direct parser that was degenerate on
  the seven preceding reports; and three of the last 27 days carry no usable confirmed value, so
  both numerator and denominator are noisier than usual. The band is widened a little on both sides.
* **Cases, `w_slow` 0.175 → 0.180 (sd 0.082 → 0.088).** A small rise, and the widened sd carries
  most of the message. The statistic that drove the last two runs is **uninformative** this week
  (n = 3; raw CV 0.016 on 62/63/64 — §3.2), so `w_slow` is set from weekly-scale evidence instead:
  the pipeline is visibly **pulsing**, flow 383 → 487 → 428 against a queue running
  2.194 → 1.733 → 2.250, i.e. one discharge week then one rebuild week, which is exactly the
  weekly-scale batchiness `w_slow` carries (§3.4). ECDC's "continuous review and harmonisation" keeps
  a floor under it (§1.3). **Brake (why only +0.005):** the vintage step is **clean** — 0 restatements
  across 31 documented cells, including every cell the prior run saw restated — and there was **no new
  sitrep re-issue** (§3.6, §3.7). The directly visible retrospective channel did not fire again.
  §4.5a measures this whole `w_slow` move at **+0.000** on the case headline; it matters for the
  interval, not the median.
* **Deaths, `w_slow` 0.390 → 0.415 (sd 0.108 → 0.115) — last week's cut given back in full.**
  (i) The **10-07 → 10-09 death block is untestable and elevated**: +110 over three days = 36.7/day
  against flanking +27 and +21, 36% above the week's testable mean, and a flag-level day inside it
  cannot be excluded (§3.3). The equivalent case block is flat, which is why only deaths move for
  this reason. (ii) Both attribution brakes **stopped improving**: the resolved-outcome CFR is flat
  across the cohort week (0.6499 → 0.6479) after four weeks of decline, and the unresolved share is
  flat (§3.5). (iii) The apparent-CFR drift flipped sign twice in two weeks (−0.000190 then
  +0.000133) instead of continuing to flatten. **Brakes:** the detector still flags 0.0% at both 4
  and 8 weeks with the last dump 81 days old; the vintage step is clean; the weekly d:c ratio is
  stable (pooled 0.4810). Net: back to the 2026-09-29 level, not above it.
* **Deaths, μ₁ 5.3 → 5.6 d.** The same queue reversal, the same brakes, the same proportional move.
  Deaths keep both a bigger head and a fatter tail than cases (q₀ 0.112 vs 0.085; q₃₊ 0.230 vs 0.177)
  and their mean delay still exceeds the case delay, now by **0.98 d** (was 0.84).
* **r = 0.96 (90% 0.83–1.11), down from 1.00.** The single-week report-date ratio is now clearly
  unstable: 0.806, **1.272**, **0.770** on cases. The 2026-10-04 week reads in hindsight as a
  *discharge* week (queue 2.194 → 1.733 → 2.250), so the raw 0.770 overstates any decline in
  occurrence just as the preceding 1.272 overstated any rise. The two-week view is 1.057/week and
  the four-week-on-four-week view is 0.944/week (§3.1); like-for-like Mon–Fri is 0.954 on cases and
  1.071 on deaths. r = 0.96 sits between those, mildly declining, with the band widened downward.
  §4.4 shows the headline moves by **≤0.002** across the whole band, so this is a soft judgement for
  the CSV and a hard one only for §7's levels.

### 4.1 Report-availability grid

Day 0 = Mon 2026-10-05. INSP publishes daily, with one gap in the last four weeks (§3.6). The report
closing week +k has data cut **6 + 7k − L**, L ~ U(0.5, 2.0) d, for k ≥ 1 ⇒ cuts ≈ 11.75, 18.75,
25.75, 32.75. For **k = 0** the model states exactly what the repository does and does not contain:
the cut is **6 − L** with probability **0.90** (a report dated Sun 2026-10-11, implied by the daily
numbering N°143 … N°149 and by all three Sundays in the recent window carrying values) and **5 − L**
with probability **0.10** (the last within-week report is Saturday 2026-10-10, which *is* in the
feed). Unlike last run there is no third branch, because the feed reaches Sat 10-10: the week's flow
is observed to within one day. Later horizons are not slipped — a one-day cadence hiccup is
immaterial against a 7-day step.

### 4.2 `w_never` is imported, not fitted

Medians taken **verbatim** from `forecasts/underreporting/2026-10-13_full.csv`
(`quantity = underreporting_rate`): **DRC cases 0.455** (90% 0.293–0.598), **DRC deaths 0.291**
(90% 0.150–0.469). Normal-equivalent sd = (hi90 − lo90)/3.29 = **0.0927** and **0.0970**.

That file carries `forecast_date` 2026-10-13 and `anchor_date` **2026-10-10** — identical to this
run's anchor — so **no staleness widening is applied** and the §8 bridge is exact up to the
right-skew of the Beta draws. It appeared in the working tree while this run was in progress (five
other forecasting agents run concurrently here), so the version used is pinned by md5
`aa9c6909e9a3689eeb7e4cc508270b5a`; the script prefers a same-date file and falls back to the newest
with a 1.15-per-week sd inflation if none exists. §4.5b records what the earlier 2026-10-06 input
would have produced.

Realised Monte-Carlo medians: **0.454 / 0.284** (just below the means because the Beta draws are
right-skewed).

**Direction.** The permanent never-captured fraction for **cases** rose a fourth consecutive time,
0.427 → 0.449 → **0.455**, but by much less than last week's +0.022. **Deaths** rose more than at any
point in this series, 0.271 → 0.273 → **0.291** (+0.018). Neither is re-argued here; both are that
estimator's own output on its own evidence. The two forecasts are produced concurrently and neither
sees the other's output.

### 4.3 Resulting weekly PMF and the mapping to the published quantities

q_j = P(an occurrence-week event is *first* reported in report-week j), at central parameters
(r = 0.96, before the w_never factor):

| j (weeks after the occurrence week) | 0 | +1 | +2 | +3 | +4 | +5 |
|---|---|---|---|---|---|---|
| DRC **cases** q_j | **0.085** | 0.444 | 0.268 | 0.103 | 0.048 | 0.026 |
| *(2026-10-06 run)* | *0.092* | *0.462* | *0.258* | *0.094* | *0.044* | *0.024* |
| DRC **deaths** q_j | **0.112** | 0.408 | 0.212 | 0.118 | 0.072 | 0.040 |
| *(2026-10-06 run)* | *0.124* | *0.426* | *0.200* | *0.110* | *0.068* | *0.038* |

Both q₀ and both q₁ fall and both tails thicken: the case tail q₃+q₄+q₅ rises **0.162 → 0.177** and
the death tail **0.216 → 0.230**. That is the shape a slower, re-congesting pipeline produces — the
same mass, delivered later. It is the exact reverse of last week's move.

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
| DRC cases | 0.043 | 0.284 | 0.430 | 0.488 | 0.514 |
| DRC deaths | 0.074 | 0.363 | 0.516 | 0.600 | 0.650 |

*Sanity.* The central-parameter product q₀ × (1 − w_never) = 0.085 × 0.545 = **0.0463** for cases
against a realised median of 0.043; the Monte-Carlo median sits lower because the horizon-0 cut is a
day earlier in 10% of draws and the w_never Beta is right-skewed. Deaths: 0.112 × 0.709 = **0.0794**
against 0.074.

**Why the medians satisfy the identities only approximately.** Median(1 − C₀) = 1 − median(C₀) and
median(1 − C₄) = 1 − median(C₄) are exact, but the median of a sum of increments is not the sum of
their medians. For cases: median(C₄) − median(C₀) = 0.514 − 0.043 = **0.471**, whereas the four
published `late_report_fraction` medians sum to 0.240 + 0.143 + 0.054 + 0.024 = **0.460** — a gap of
**0.010** (rounded as published). For deaths: 0.650 − 0.074 = **0.576** against 0.285 + 0.148 +
0.080 + 0.047 = **0.559**, a gap of **0.016**. Both are 1–2% of the headline and are the Jensen-type
quantile gap the task anticipates; the self-check tolerance is 0.025, and the realised worst
per-horizon gap is 0.010 / 0.016.

### 4.4 Sensitivity of the headline

| | r = 0.83 | **r = 0.96** | r = 1.11 |
|---|---|---|---|
| cases `unreported_this_week` | 0.955 | **0.957** | 0.959 |
| deaths `unreported_this_week` | 0.923 | **0.926** | 0.929 |

| | cut = day 6 certain (a Sun 10-11 report) | **published mixture (0.90/0.10)** | cut = day 5 (Sat 10-10, the feed's last day) |
|---|---|---|---|
| cases `unreported_this_week` | 0.955 | **0.957** | 0.975 |
| deaths `unreported_this_week` | 0.923 | **0.926** | 0.953 |

The whole plausible r band is worth **0.002–0.006**; the single missing closing day is worth up to
**0.020 / 0.030** between the extremes. That is **half** last week's figure (0.036 / 0.060), because
only one closing day is unobserved rather than two — the main reason the horizon-0 interval is
slightly tighter this week despite longer delay parameters. Which sitreps actually closed the cohort
week remains the single largest unresolved *fact*, but it is now worth about four times this week's
parameter revision rather than ten (§4.5a, §10.3).

### 4.5 What this week's revision is worth, and how the week-on-week change splits

Both blocks below are printed by `late_reporting_nowcast_2026-10-13.py`. All variants share one RNG
stream (seed 20261013 + 7), so their absolute level sits a little off the published medians, which
use the main run's stream; **the differences are the meaningful part.**

*(a) Attribution of the parameter revision* — `unreported_this_week`:

| variant | cases | Δ | deaths | Δ |
|---|---|---|---|---|
| **published** (w_slow 0.180/0.415, μ₁ 7.9/5.6) | 0.9570 | — | 0.9258 | — |
| `w_slow` held at the 2026-10-06 values (0.175/0.390) | 0.9568 | **−0.0003** | 0.9228 | **−0.0030** |
| μ₁ held at the 2026-10-06 values (7.5/5.3) | 0.9533 | **−0.0038** | 0.9208 | **−0.0051** |
| 2026-10-06 parameters held entirely | 0.9530 | **−0.0040** | 0.9175 | **−0.0083** |
| full reversion to the 2026-09-29 parameters | 0.9570 | −0.0001 | 0.9242 | −0.0016 |

So the whole of this week's delay-parameter revision is worth **+0.004 (cases) / +0.008 (deaths)**,
and on **both** metrics it is dominated by **μ₁**, i.e. by the congestion gauge — 95% of the case
move and 61% of the death move. The `w_slow` changes are worth **+0.000 (cases) / +0.003 (deaths)**
on the median; their real effect is on the interval width, through the widened sd. Note the last
row: this week's published parameters land within 0.002 of a full reversion to the 2026-09-29
set, which is a fair description of what the evidence did.

*(b) Week-on-week decomposition*, three points on this run's machinery:

| | cases: unrep / still_+4 / recoverable | deaths: unrep / still_+4 / recoverable |
|---|---|---|
| prior params + prior (2026-10-06) `w_never` | 0.9527 / 0.4783 / 0.4613 | 0.9156 / 0.3266 / 0.5678 |
| **new params** + prior `w_never` | 0.9568 / 0.4798 / 0.4641 | 0.9241 / 0.3307 / 0.5733 |
| new params + **new (2026-10-13) `w_never`** | 0.9570 / 0.4858 / 0.4604 | 0.9258 / 0.3497 / 0.5594 |

The first row reproduces the 2026-10-06 published medians (0.954 / 0.479 and 0.918 / 0.329) to
within 0.001–0.002, which validates that the only differences between the two runs are the
parameters, the imported `w_never` and the horizon-0 mixture. Reading down the columns:

* **cases `unreported_this_week`**: parameters **+0.0041**, imported `w_never` **+0.0002** → net
  +0.004. *This week the move is essentially all ours* — the exact reverse of last week.
* **cases `still_+4`**: parameters **+0.0015**, imported `w_never` **+0.0060** → net +0.008. The
  permanent term still dominates the four-week residual, but it moved far less than last week's
  +0.022.
* **deaths `unreported_this_week`**: parameters **+0.0085**, imported `w_never` **+0.0017**.
* **deaths `still_+4`**: parameters **+0.0041**, imported `w_never` **+0.0190** — the largest single
  imported movement on deaths in this series, and the reason the death four-week residual rises
  0.329 → 0.350 while the death *recoverable* share falls.

---

## 5. Results

| metric | `unreported_this_week` (median) | 50% | 90% | `late_report_fraction` +1 / +2 / +3 / +4 | `still_unreported_fraction` +1 / +2 / +3 / +4 |
|---|---|---|---|---|---|
| **DRC cases** | **0.957** | 0.942–0.969 | 0.915–0.981 | 0.240 / 0.143 / 0.054 / 0.024 | 0.716 / 0.570 / 0.512 / **0.486** |
| **DRC deaths** | **0.926** | 0.899–0.947 | 0.849–0.969 | 0.285 / 0.148 / 0.080 / 0.047 | 0.637 / 0.484 / 0.400 / **0.350** |

The **recoverable** share of the missing mass — Σ late(+1..+4) — is **0.460** of the true case cohort
and **0.559** of the true death cohort (was 0.464 / 0.571). Of that recoverable mass, cases arrive
**83% within two weeks** (0.240 + 0.143 = 0.383 of 0.460) and deaths **77%** (0.433 of 0.559),
against 84% / 79% last run. **That slowdown — not the headline — is where this week's evidence shows
up.** It is the exact mirror of last week's speed-up, and of similar size.

**How to read the two headline numbers.** ~96% of the week's true cases and ~93% of its true deaths
were not in the sitrep that closed the week. That is *not* a claim that the surveillance system
missed them: about **0.45** of the case cohort and **0.28** of the death cohort is the imported
permanent never-captured fraction (a different model's output, §8), and most of the rest is simply
the ordinary onset → detection → confirmation → publication lag applied to events that in many cases
had not yet come to attention when the week closed. A cohort week that ends on a Sunday is also the
*worst* possible observation point for itself: half its onsets are less than four days old at the
cut.

---

## 6. Scope note — why this file is DRC-only

The run contract for 2026-10-13 specifies **DRC only** and exactly 18 data rows, so the Uganda block
that earlier runs in this series carried is out of scope and no Uganda row is written. Nothing in the
underlying situation argues against that: on the last in-repo Uganda scrape the dashboard was frozen
at **2026-07-28** and the 42-day countdown from the last confirmed case completed **2026-08-02** —
ten weeks before this cohort week began. Other countries enter this pipeline only through the
separate spillover forecast; the Kenyan importation announced on 6 October (§1.3) belongs there, not
here.

---

## 7. Implied counts (context only — the CSV carries fractions)

Cohort-week report-date flow: **375 cases / 188 deaths over six observed days**, completed with the
day-of-week factors of §3.1 to **427.9 / 219.8**. Reports made *during* week W are
Σ_k N(W−k)·(1−w_never)·q_k, which under a geometric occurrence trajectory with weekly factor r is
N(W)·(1−w_never)·M with **M = Σ_k q_k r^(−k)** = **1.043** (cases) / **1.035** (deaths) at r = 0.96.
Dividing by M and by the realised (1 − w_never) medians (0.546 / 0.716):

* **DRC cases:** N_true(week 2026-10-05 → 10-11) ≈ **751**. Of these only ~**32** were in the week's
  own sitrep; ~**180** arrive by 10-18, ~**107** by 10-25, ~**41** by 11-01, ~**18** by 11-08 — about
  **346 late case reports attributable to this one week alone**, surfacing in the INSP sitreps of the
  four weeks to 2026-11-08 on top of those weeks' own on-time flow. ~**365** are still missing at +4,
  of which ~**341** permanently.
* **DRC deaths:** N_true ≈ **297**. ~**22** on time; late ~**85 / 44 / 24 / 14** = about **166 late
  death reports** over the four weeks; ~**104** still missing at +4, ~**84** permanently.
* **CFR cross-check on the implied cohorts:** 297 / 751 = **0.395** against the benchmark
  true-infection CFR p_bench = 0.390 carried from `reasoning/2026-09-15_underreporting-full.md` —
  a **+1.3%** gap, the closest agreement in this series (last run −3.6%, the run before +4.7%). The
  two channels are mutually consistent.
* **Softness.** N_true fell 834 → 751 (−10%) between runs: the report flow is down 4.7%, M rose
  (r 1.00 → 0.96) and the imported case `w_never` rose slightly. Across r ∈ [0.83, 1.11] the implied
  case cohort spans **579–951** (deaths 224–380) — far wider than last run quoted, because
  M = Sum_k q_k r^(-k) is itself steeply decreasing in r. Treat all count arithmetic here as far softer than the CSV,
  and read it alongside the count-forecast and turning-point outputs; the CSV's fractions move by
  ≤0.006 over the same band (§4.4).

---

## 8. Recoverable delay vs permanent undercount — keep these separate

Everything above is **recoverable backfill**: cases and deaths that *will* be reported, just not yet.
It is a different quantity from the **permanent undercount** (events never captured at all), which is
estimated by the separate underreporting task. The bridge is `still_unreported_fraction` at **+4**:

| | still_unreported_+4 | = permanent (imported) | + pipeline beyond +4 |
|---|---|---|---|
| DRC cases | **0.486** | 0.454 | **0.032** |
| DRC deaths | **0.350** | 0.284 | **0.066** |

The permanent column is **not estimated here** — it is `forecasts/underreporting/2026-10-13_full.csv`
imported so the two forecasts join up (§4.2). In both cases `still_+4 > permanent`, as it must be:
the residual at four weeks is the permanent loss *plus* whatever is still in the pipeline. Because the
import is same-date and same-anchor, the bridge is **exact** this run up to the right-skew of the Beta
draws.

**Reading the change since last week.** On **cases**, `still_+4` rose 0.478 → **0.486**: the
pipeline-beyond-+4 term this model owns rose slightly, 0.031 → **0.032**, and the permanent column
rose 0.448 → **0.454**, so roughly three-quarters of the move is imported. On **deaths**, `still_+4`
rose 0.329 → **0.350**, of which the pipeline term contributed 0.063 → **0.066** and the permanent
column 0.266 → **0.284** — again mostly imported (on the common-RNG decomposition of §4.5b,
0.0190 of a 0.0231 rise, about four-fifths). But note the contrast with the headline: on
`unreported_this_week` the movement is almost entirely **this** model's (§4.5b). The two quantities
have different owners and should be attributed separately.

Two consequences for anyone combining the outputs:

1. **Do not add the two files' numbers together.** `still_unreported_+4` already *contains* the
   permanent undercount. The marginal information this file adds is the **0.460 / 0.559** recoverable
   share and its weekly shape.
2. **The recoverable share is not a stable quantity week to week** when the permanent fraction is
   moving: deaths 0.571 → 0.559 this week is almost entirely the imported +0.018, not a change in
   this model's view of the pipeline, which in fact got *slower*.

---

## 9. Scoring the 2026-10-06 forecast, and what changed as a result

No `prior_forecasts/` mount was provided, so the prior was read directly from
`forecasts/future_underreporting/2026-10-06_full.csv` and
`reasoning/2026-10-06_future-underreporting-full.md`.

**(a) What is checkable.** The occurrence-date completeness the prior forecast asserted is *not*
directly observable (§10.1) — the feed is a cumulative report-date counter. Five things are
checkable, and all five were checked by `late_reporting_evidence_2026-10-13.py` (its §11 block):

| prior claim | what has since happened | verdict |
|---|---|---|
| Its cohort week (Mon 09-28 → Sun 10-04) was 5/7 observed and was completed by day-of-week factors to **449.2 cases / 222.1 deaths** | The week is now fully bounded at **487 / 224** | **Errors −7.8% (cases) / −0.8% (deaths)**. The death completion is the best in this series; the case completion is the worst (the two preceding runs were −0.3% / +3.2% and +2.9% / +5.1%). The miss is on the two *closing* days it had to impute, and in the direction of under-completion |
| It read the pending pool as **converting** (stock/confirmations 2.194 → 1.855) and cut μ₁ and `w_slow` on both metrics | Recomputed with the true denominator, that week's ratio is **1.733** — an even sharper conversion than it measured. But the next week is **2.250**, a series maximum, with the pool up 14.1% and confirmations down 12.1% | **Right about the week, wrong about the trend.** The conversion was real and larger than estimated; it lasted exactly one week. Treat this gauge as **oscillating**, not trending |
| Its horizon-0 mixture assumed a report dated Sun **2026-10-04** existed, with p = 0.88 | The feed now carries **2026-10-04 = 8603 / 4148** (N°143). But **2026-10-03** has no row at all | **Call confirmed, and the residual risk was real but landed on the other day.** Sunday reports do get published; Saturday 10-03 is the gap. The 0.12 of probability it placed on earlier cuts was correctly non-zero |
| It judged the feed's one non-clean vintage step (3 isolation restatements, 6 back-fills) as evidence of a live retrospective channel, and kept a brake on `w_slow` for it | This week's step is **clean**: 0 restatements across all 31 checked cells, including every cell restated last week, and no new sitrep re-issue | **Not corroborated.** The restatements were a one-off parse correction, not a pattern. The brake is weakened accordingly — which is why the case `w_slow` rises only +0.005 |
| Its §7 arithmetic carried a completed flow of 449.2 / 222.1 at r = 1.00, implying **449.2 cases / 222.1 deaths** for the week ending 2026-10-11 | Observed (completed) **427.9 / 219.8** | **Over-predicted by 4.7% / 1.0%** — a far better forward step than the run before (which missed low by 24% / 18%), and evidence that r = 1.00 was about right in level even though the week-to-week path was not |

**(b) What I changed because of it.**

* **The congestion gauge is now treated as oscillating rather than trending.** Two runs in a row have
  read a one-week move in it as a direction. It is the dominant driver of μ₁ (§4.5a says 95% of this
  week's case headline move), so its instability is now the main reason the μ₁ band is widened rather
  than narrowed, even though the gauge is better-identified this week than last.
* **I stopped letting the daily-dispersion CV drive `w_slow` when its power is low.** With n = 3 and
  three near-identical case increments, the CV of 0.016 carries no information. Last week I treated an
  n = 5 reversion as decisive; this week I explicitly set `w_slow` from weekly-scale evidence and
  **widened its sd** instead of reading the CV at face value in either direction. This is the single
  methodological change this run.
* **The "live retrospective channel" brake is weakened, not removed**, because the prior run's reading
  of it was not corroborated by a second vintage step (row 4 above). ECDC's "continuous review and
  harmonisation" still keeps a floor under `w_slow`.
* **I now treat an unresolvable multi-day block as an asymmetric risk on the metric where it is
  elevated.** The 10-07 → 10-09 case block is flat and gets no adjustment; the death block is 36%
  above the week's testable mean and gets one. The prior run's lesson — that a lump visible at a data
  cut is *weaker* evidence than it looks — is why the death adjustment is +0.025 and not more.
* **The horizon-0 mixture was tightened** from three days (0.88/0.08/0.04) to two (0.90/0.10), because
  only one closing day is unobserved rather than two. This halves the dominant interval-widening term
  (§4.4).
* **The case completion is now flagged as the weaker of the two.** Its −7.8% miss on a 5/7 week is a
  reminder that the §7 count arithmetic is far softer than the CSV; this run's completion rests on
  6/7 and should be better, but the §7 caveat is stated more strongly.

**(c) Other material differences vs 2026-10-06:**

| quantity | 2026-10-06 | 2026-10-13 | driver |
|---|---|---|---|
| anchor / staleness | 2026-10-02 / 4 d | **2026-10-10 / 3 d** | 7 new sitrep-days (10-03 absent) |
| cohort observability | 5/7 | **6/7 of flow, but only 4/7 resolvable into single days** | 10-07 / 10-08 confirmed cells rejected |
| weekly flow, cases / deaths | 383 → 449.2 completed (actual 487) | 487 → **427.9 completed** / 224 → **219.8** | the turn-up did not persist |
| case CV (raw / detrended), n | 0.169 / 0.130, n=5 | **0.016 / 0.005, n=3** | statistic lost its power |
| death CV (raw / detrended), n | 0.185 / 0.172, n=5 | **0.176 / 0.019, n=3** | same |
| lumpy backfill measured | 0.0% at 4 and 8 wk; max ratio 1.382 / 1.357 | **0.0% at 4 and 8 wk**; max *testable* ratio 1.024 / 1.000, plus an **untestable** 3-day death block at 36.7/day | observation gap, not a publication gap |
| isolation stock / confirmations | 2.194 → 1.855 (its estimate) | **1.733 → 2.250** (series max) | pool +14.1%, confirmations −12.1% |
| vintage step | 3 restatements + 6 back-fills | **0 restatements across 31 cells** | the parse fault was a one-off |
| sitrep re-issues | 2 in two weeks | **0 this week** (log still 5 entries) | — |
| parser state | mis-assigning `confirmed_deaths`; mirror level with the anchor | **recovered on N°148/149; mirror 4 d behind** — anchor rests on the parser alone | INSP grid template |
| publication coverage | unbroken 1.000/day | **24/27 days** usable (10-03 absent; 10-07/08 unparsed) | first gaps in this series |
| external corroboration | ECDC 2026-10-05: 8 442 / 4 080 at 10-02 — exact | **ECDC 2026-10-12: 8 978 / 4 336 at 10-10, and CDTR wk 41: 8 728 / 4 205 at 10-06 — both exact** | two checks bracketing the cohort week |
| health zones affected | 64 (ECDC, 5 Oct) | **65** (ECDC, 12 Oct) | expansion continues, ~1/week |
| r | 1.00 (0.86–1.17) | **0.96 (0.83–1.11)** | single-week ratios unstable; 2-wk 1.057/wk vs 4-wk 0.944/wk |
| cases w_slow / μ₁ | 0.175 / 7.5 | **0.180 / 7.9** | §4 |
| deaths w_slow / μ₁ | 0.390 / 5.3 | **0.415 / 5.6** | §4 |
| implied mean delay, cases / deaths | 10.4 / 11.2 d | **10.8 / 11.8 d** | deaths inside the 11.0–11.9 d DRC benchmark band, cases 0.2 d under it |
| horizon-0 cut mixture | day 6/5/4 at 0.88/0.08/0.04 | **day 6/5 at 0.90/0.10** | one unobserved closing day, not two |
| w_never, cases / deaths | 0.449 / 0.273 | **0.455 / 0.291** (same-date file, md5 `aa9c6909…`) | the dedicated estimator's own output |
| cases `unreported_this_week` | 0.954 (90% 0.910–0.982) | **0.957 (90% 0.915–0.981)** | params +0.004, imported w_never +0.000 |
| deaths `unreported_this_week` | 0.918 (90% 0.833–0.969) | **0.926 (90% 0.849–0.969)** | params +0.008, imported w_never +0.002 |
| cases / deaths `still_+4` | 0.478 / 0.329 | **0.486 / 0.350** | mostly imported on both (§8) |
| recoverable share, cases / deaths | 0.464 / 0.571 (84% / 79% within 2 wk) | **0.460 / 0.559 (83% / 77% within 2 wk)** | a slower pipeline inside a cohort with a bigger permanent tail |
| new sources | ECDC update (5 Oct); CDC MMWR 75(35) | **ECDC update (12 Oct); ECDC CDTR wk 41; Günther et al. (methods pointer only)** | anchor corroboration at both ends of the cohort week |
| draws / seed | 400k / 20261006 | 400k / **20261013** | — |

---

## 10. Main uncertainties

1. **Still no reference-time reporting triangle.** The only triangle this repository contains is
   indexed by data **vintage**, not by onset or death date, and its development factors on the two
   metrics that matter are exactly 1.000 because the counter is cumulative (§3.7). So it
   simultaneously establishes the structural assumption and proves that the report-date series
   carries **no direct information about occurrence-date completeness**. The delay PMF can be
   *constrained*, never *estimated*. This remains the single largest source of uncertainty and is why
   the 90% interval on DRC cases spans 0.915–0.981.
2. **The cohort week cannot be resolved into days, and no method I could find models that.** Two
   interior days (10-07, 10-08) carry no usable confirmed value, so the week yields **n = 3** genuine
   single-day increments and one **three-day aggregate**. Every dispersion and batch statistic is
   therefore at its lowest power in this series, and a literature search for nowcasting methods that
   handle irregular *aggregation* intervals returned nothing directly applicable (§1.2). I handled it
   by refusing to read the CV as evidence in either direction and by widening `w_slow`'s sd; a reader
   who would instead take the low CV at face value should cut `w_slow` back to 0.175 / 0.390, which
   subtracts **0.000 / 0.003** from the headlines (§4.5a).
3. **The horizon-0 report is one day beyond the feed.** Daily numbering (N°143 … N°149) and three
   consecutive Sundays with values make a 2026-10-11 report likely; "likely" is encoded as 0.90/0.10.
   At the extremes the case headline is **0.955** (the Sunday report exists) or **0.975** (publication
   or parsing stopped where the feed stops), and the death headline 0.923 or 0.953 (§4.4). This is
   still the largest single unresolved *fact* — about four times this week's whole parameter revision
   — but it is half as large as last week, when two closing days were missing.
4. **The congestion gauge oscillates and I cannot tell why.** 2.194 → 1.733 → 2.250 in three weeks is
   a large swing in the quantity that drives μ₁ and therefore 95% of this week's case headline move.
   It is consistent with a genuinely pulsing pipeline (discharge week, rebuild week) and equally with
   a denominator artefact: the 10-04 week's confirmations (487) include whatever the discharge
   delivered, which mechanically depresses that week's ratio and inflates the next. A report-date
   series cannot separate the two. A reader who reads the 2.250 as a denominator artefact should hold
   μ₁ at 7.5 / 5.3, which subtracts **0.004 / 0.005** from the headlines (§4.5a).
5. **Dispersion is not the same as lateness, and this week it is barely anything at all.** A
   report-date variance statistic bounds the variability of the reporting process and is strictly
   silent on its mean. On n = 3 it barely bounds even that. Everything `w_slow` does this week rests
   on weekly-scale pulsing and on an untestable three-day death block, neither of which is a direct
   measurement of lateness.
6. **Most of `still_+4` is another model's number, and on deaths it moved a lot this week.** ~0.45 of
   the case cohort and ~0.28 of the death cohort in `still_unreported_+4` is the dedicated undercount
   estimator's output, not this model's (§4.2, §8). Its death median rose 0.273 → 0.291, the largest
   single move on that metric in this series, and about four-fifths of the rise in this file's death
   `still_+4` is that movement. The import is same-date and same-anchor, so there is no staleness
   caveat, but the two estimates were produced concurrently and neither saw the other's output; if
   that file is revised after this run, this file's `still_+4` should be read as conditional on the
   version named by md5 in §4.2.
7. **The anchor rests on a single in-repo source, and it is the one that was broken.** The GitHub
   mirror stops at 2026-10-06; 2026-10-09 and 2026-10-10 come from the direct INSP parser, which
   returned the degenerate 4 / 2 on the seven preceding reports and then recovered (§3.6). The values
   are monotone, plausible and **matched exactly by ECDC at both 10-06 and 10-10** (§1.3), which is
   strong reassurance — but ECDC is itself downstream of the same national reporting, and a parser
   that recovers mid-week could regress.
8. **What the permitted evidence does not let me assess at all.**
   (i) **Onset-to-report gaps directly** — there is no line list and no onset-date series anywhere in
   the repository, so the whole delay *shape* is literature-constrained rather than measured.
   (ii) **Sub-national heterogeneity** — WHO states plainly that "the aggregate national trend
   conceals substantial variation … across affected provinces and health zones", and the newly
   affected peripheral zones (now 65) almost certainly have much longer delays than Ituri or North
   Kivu, but the repository holds only national aggregates, so this file forecasts a single national
   mixture and cannot decompose it. (iii) **Testing scale-up** —
   `national_suspected_cases_under_investigation`, the only gauge of testing volume, has been dead for
   **66 days**, so the confounder that would both accelerate catch-up *and* surface older backlog is
   entirely unobservable. It bears directly on §10.4: a testing expansion would raise the isolation
   stock *and* the confirmation count together, and I cannot test which part of the 2.250 is that.
   (iv) **What the one re-issue changed** — the repository logs that N°140 was superseded but not what
   either version said. (v) **Whether the 10-03 sitrep exists** — the repository has no row for it, and
   whether INSP published nothing that day or the pipeline missed it is not recorded.

---

## 11. Self-check

Run: `/usr/bin/python3.13 reasoning/code/late_reporting_selfcheck_2026-10-13.py` — **all checks pass**
(exit 0).

* header byte-identical to the required schema; **18 data rows**; `country` = DRC only;
  `forecast_date` = 2026-10-13 on every row
* `anchor_date` = **2026-10-10** and `current_week_ending` = **2026-10-11** re-derived from
  `data/processed/DRC_numerical_data_daily.csv`, not taken from the CSV, and matched against it
* `horizon_week_ending` = `current_week_ending` + 7k on every row, and the +1..+4 values are the four
  Sundays strictly after forecast_date (2026-10-18 / 10-25 / 11-01 / 11-08); the 2 × (1 + 4 + 4) grid
  is exactly complete
* every fraction ∈ [0, 1] and printed to exactly 3 dp
* `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all 18 rows
* `still_unreported` non-increasing in k, and ≤ `unreported_this_week`, **at every one of the 19
  quantile levels** (guaranteed pathwise by construction, verified numerically)
* median coherence: |Σ late(+1..+4) + still_+4 − unreported| = **0.010** (cases) / **0.016**
  (deaths), and the worst per-horizon `still_+k = unreported − Σ_{j≤k} late_+j` gap is **0.010** /
  **0.016** — within the 0.025 tolerance, with the exact arithmetic of the gap given in §4.3
* every current-outbreak figure traces to `data/processed/` or `forecasts/`; every web input is cited
  with a URL and a retrieval or publication date in §1.2–1.3, and every one was published at or
  before the 2026-10-13T01:00Z cutoff
