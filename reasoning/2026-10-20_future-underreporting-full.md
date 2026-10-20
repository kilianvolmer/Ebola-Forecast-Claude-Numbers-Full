# Reporting-delay / backfill nowcast — 2026 Bundibugyo EVD outbreak (DRC)

**forecast_date:** 2026-10-20
**information cutoff:** 2026-10-20T01:00Z
**current_week_ending:** 2026-10-18 (the latest Sunday on or before forecast_date; cohort week Mon 2026-10-12 → Sun 2026-10-18)
**anchor_date:** 2026-10-18 — cumulative confirmed **9552 cases / 4602 deaths**
**Output CSV:** `forecasts/future_underreporting/2026-10-20_full.csv` — **18 rows, DRC only**
**Prior run:** `forecasts/future_underreporting/2026-10-13_full.csv` / `reasoning/2026-10-13_future-underreporting-full.md` — scored in §9, used as a prior, not copied.

> **What this is.** A nowcast of *recoverable* reporting delay for the **most recent reporting
> week's occurrence cohort**: of the cases (by symptom-onset date) and deaths (by date of death)
> occurring in **2026-10-12 → 2026-10-18** *that will eventually be reported as confirmed*, what
> fraction was **not** reported by the end of that week, and how that missing mass arrives as
> **late reports** over the four following weeks. It is **not** a four-week count forecast, and it
> **excludes** never-reported cases and deaths — those are the separate underreporting task, whose
> output is imported here as a single parameter and bridged in §8.

**Headline — for the first time in this series the cohort week is fully observed, and three
independent brakes released at once.** `anchor_date` **equals** `current_week_ending`: the feed
carries all seven days 10-12 … 10-18, and the sitrep that closes the week (**N°157, 2026-10-18**,
cases 9552 / deaths 4602) is *in the repository*. So the horizon-0 data cut is day 6 − L with
**certainty**, and the 0.90/0.10 mixture over an unobserved closing day that dominated the last two
runs' intervals is retired (§4.1). Three further things moved together.
(i) **Last week's "series maximum" on the congestion gauge was an artefact.** The 2026-10-13 run
read the week ending 2026-10-11 at stock ÷ confirmations = **2.250**; with that week now fully
bounded the true value is 953.1 / 463 = **2.059** — overstated by **+9.3%**, because its day-of-week
completion under-completed the denominator by 7.6% and its n = 6 isolation mean missed the low
Sunday reading (895). This week, measured on two complete weeks with no completion bias at either
end, the gauge **falls to 1.887**: pool −3.8% *and* confirmations +5.0%, the clean converting
signature (§3.5). (ii) **The dispersion statistic has full power for the first time in three weeks
and it decomposes cleanly.** n = 7 genuine single-day increments (it was 3 last run). The raw case
CV of **0.245** is the second highest in the series — but the whole elevation is the Sat **+40** /
Sun **+97** split, and that *pair* sums to 137 over two days = 68.5/day against a week mean of
69.4/day, i.e. **−1.3%**: a redistribution of publication timing inside the weekend, not extra mass.
Merge the two days and the CV is **0.060, the lowest in this series** (§3.3). (iii) **The specific
death risk the last run priced did not materialise**, and both death-attribution brakes resumed
improving (resolved-outcome CFR 0.6471 → 0.6435 across the cohort week; §3.6, §9).

Pulling the other way: **a retrospective ingest channel is demonstrably live.** 2026-10-03, which
the 2026-10-13 run recorded as "no row at all", has since been **back-filled** (8544 / 4114) — while
2026-10-07 / 10-08 were **not**, even now that their week is closed (§3.8). The back-fill changed no
week total, so it added no mass, but it proves the feed revises. And geographic expansion crossed
into an **eighth province**: 65 of 167 health zones (ECDC, 12 Oct) → **66 of 178** (ECDC, 19 Oct).

Net: μ₁ falls (cases 7.9 → **7.6**, deaths 5.6 → **5.4**) and `w_slow` falls (cases 0.180 →
**0.172**, deaths 0.415 → **0.392**). The published headlines go **0.957 → 0.952** (cases) and
**0.926 → 0.917** (deaths). On the common-RNG decomposition that move is **−0.005 / −0.009**, of
which the imported permanent fraction contributes **−0.000 / −0.000** (§4.5b): *this week the move
is entirely this model's*, because the dedicated undercount estimator barely moved (0.455 → 0.455,
0.291 → 0.290).

---

## 1. Sources

### 1.1 Current-outbreak data — repository only

Every current-outbreak figure in this file traces to a file under `data/processed/` or
`forecasts/`. No current-outbreak count was taken from the web (the ECDC and UKHSA cross-checks in
§1.3 are corroborations of the in-repo series, not inputs).

| File | What is used |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC daily cumulative confirmed cases / deaths / recovered / suspected-in-isolation, **2026-05-14 → 2026-10-18 (150 rows**, 9 more than the 2026-10-13 run). **The cohort week is fully bounded and fully resolved**: opening boundary 2026-10-11 (cases **9066**, deaths **4381**) and every one of 10-12 … 10-18 carries a usable confirmed value, closing at **9552 / 4602**. **2026-10-03 is now present** (8544 / 4114) — it had *no row at all* at the last run. 2026-10-07 / 10-08 still carry `recovered` and `isolation` but **no** confirmed value |
| `data/processed/DRC_numerical_data_daily_metadata.json` | `github` block: the mirror has **recovered** and reaches **2026-10-16** on the four live columns — **2 days** behind the anchor (it was 4 behind last run). `insp_fallback`: the direct scrape of **N°157 = 2026-10-18**, `https://insp.cd/sitrep-n157-mve-bdbv-18-10-2026/`, returning cases **9552**, deaths **4602**, recovered **2550**, isolation **937**. `insp_gap_fallbacks`: N°154 (10-15) and N°156 (10-17) likewise usable — the direct parser has produced usable values on **N°148 → N°157, ten consecutive reports**. `github_parser_conflicts`: **5 since 2026-09-20**; the only new one is **2026-10-11, github 9066 vs parser 9065** (github retained, a 1-case difference) — all the earlier degenerate 4 / 2 conflicts are now resolved to the recovered mirror. `national_cumulative_suspected_cases` / `…_under_investigation` still stop at **2026-08-04/05**, `…_suspected_deaths` at **2026-07-11** |
| `data/processed/outdated_INSP_reports.csv` | Log of superseded INSP sitreps. **Still 5 entries — no new one, for a second consecutive week.** The most recent remains report_date 2026-10-01, N°140, `moved_at 2026-10-05`, i.e. **15 days** ago |
| `forecasts/underreporting/2026-10-20_full.csv` | The dedicated **permanent-undercount** estimator's own 2026-10-20 output, imported verbatim as `w_never` (§4.2). It is **same-date and same-anchor (2026-10-18)** as this forecast, so **no staleness widening applies**. DRC `underreporting_rate` medians **0.455** (cases) and **0.290** (deaths). It appeared in the tree *while this run was in progress* (five other forecasting agents run concurrently here); the version used has md5 `98940309aa0422c59b113913d3ec945d` |
| `forecasts/future_underreporting/2026-10-13_full.csv` and `reasoning/2026-10-13_future-underreporting-full.md` | The prior run — its documented cumulative cells are the earlier **vintage** for the revision check (§3.8), and its completion estimate, congestion call, horizon-0 assumption and death-risk call are scored in §9 |

Uganda is out of scope: the deliverable is **DRC only** (§6). No `prior_forecasts/` mount was
provided, so the prior was read directly from the two files named above.

**Data quality.** Across all 150 rows: **0 monotonicity violations** on cumulative cases, deaths and
recoveries; **0 ordering violations** (no date has deaths > cases). Four things changed since the
last run, and all four are improvements:

* **The cohort week is 7/7.** Both the week's *flow* (a cumulative-boundary difference) and its
  *resolution into single days* are complete. The last run had 6/7 of flow and only 4/7 resolvable;
  the run before, 5/7.
* **Publication coverage recovered.** Over 2026-09-21 → 2026-10-18, **26 of 28** calendar days carry
  a usable confirmed value (last run: 24 of 27). The only two missing are 2026-10-07 / 10-08, whose
  sitreps exist but whose confirmed columns parsed as the degenerate 4 / 2 and were rejected.
* **Both sources are healthy.** The GitHub mirror reaches 2026-10-16 and the direct INSP parser has
  produced ten consecutive usable reports. Only the final two days (10-17, 10-18) rest on the parser
  alone, and 10-17 is corroborated exactly by ECDC (§1.3).
* **Feed staleness is 2 days**, the best in this series (3, then 4, before that).

**Weekly totals are still taken as differences of cumulative values at the week boundaries**, never
as sums of daily increments, so interior gaps never cost mass — only resolution. The evidence script
prints the boundary dates it used for every week.

### 1.2 Method and delay-shape literature (web, public, non-actionable)

Nowcasting / right-truncation method (all carried from earlier runs in this series; none moved, and
a fresh search at this cutoff surfaced nothing newer that bears on the parameters):

* **Tariq A, Yan P, Bleichrodt A, Chowell G (2025).** *Nowcast-It: A Practical Toolbox for Real-Time
  Adjustment of Reporting Delays in Epidemic Surveillance.* **Viruses** 17(12):1598,
  doi:10.3390/v17121598 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/>. "real-time reports
  of current disease burden often substantially underestimate the number of cases"; on **weekly
  Ebola data from the DRC** they tested delay windows *m* = 3, 6, 7, 8, 9, 11 and selected
  **m = 7 weeks**. This is the published warrant for letting the delay parameters move each run **in
  either direction** rather than holding a fixed PMF.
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
  movement in an indirectly identified parameter is why this week's fall in μ₁ is a **partial**
  give-back (7.9 → 7.6, not 7.9 → 7.5) even though the evidence that raised it is now known to have
  been wrong.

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
**10.42 d (cases) / 11.32 d (deaths)** at central parameters (Monte-Carlo medians 10.39 / 11.32),
against 10.80 / 11.78 last run. The death mean remains inside the band; the case mean is 0.6 d under
it.

### 1.3 Public qualitative context on this outbreak (web) — no figures taken as inputs

* **ECDC, *Ebola disease outbreak in the Democratic Republic of the Congo and Uganda*,
  epidemiological update page, last updated 19 October 2026 14:35** —
  <https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda> (retrieved
  2026-10-20; published before this run's cutoff). As of 18 October 2026, DRC has reported
  **9 455 confirmed cases** including **4 561** deaths, from **data up until 17 October 2026**;
  **66 of 178 health zones are affected** across **eight** provinces; and, verbatim, "**Data
  reported by DRC on confirmed cases and deaths are under continuous review and harmonisation.**"

  Three uses. First, **independent corroboration of the leading edge**: ECDC's 9 455 / 4 561 "data
  up until 17 October" is **identical** to the in-repo series at 2026-10-17. Second, the "continuous
  review and harmonisation" sentence is an explicit, publisher-adjacent statement that the leading
  edge is provisional — it is the floor under `w_slow` and the reason this week's cut is small.
  Third, **geographic expansion continues and has crossed into an eighth province**: 63 (WHO DON,
  25 Sep) → 64 (ECDC, 5 Oct) → 65 of 167 across seven provinces (ECDC, 12 Oct) → **66 of 178 across
  eight** (ECDC, 19 Oct). Newly affected peripheral zones have longer pathways, which is the main
  brake against a full give-back on μ₁. **Caveat recorded, not modelled:** the *denominator* also
  moved, 167 → 178 health zones, which is a change in the monitored scope that this file cannot
  interpret from the permitted evidence.

* **ECDC, *Communicable disease threats report*, week 42, 10–16 October 2026** —
  <https://www.ecdc.europa.eu/sites/default/files/documents/communicable-disease-threats-report-week-42-2026.pdf>
  (retrieved 2026-10-20). As of 15 October, DRC had "a total of **9 277 confirmed cases, including
  4 478 related deaths** (from data up until 14 October)". This is a **second exact match** to the
  in-repo series, at 2026-10-14 — a point *inside* the cohort week. It lists seven affected
  provinces and notes media reports of two cases in North Ubangi as an eighth. It also reports a
  second Kenyan case on 14 October, a contact of the 6 October imported case — out of scope here
  (spillover is a separate forecast) and used for no parameter.

* **UK Health Security Agency / GOV.UK, *Outbreaks under monitoring: week 41 (week ending 11 October
  2026)*** — <https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-41-week-ending-11-october-2026>
  (retrieved 2026-10-20). Lists DRC at **9 066 confirmed cases and 4 381 confirmed deaths as of
  11 October**. A **third exact match**, and the one that matters most this week: 2026-10-11 is the
  cohort week's opening boundary and is also the single date where the repository logs a
  github/parser conflict (9 066 vs 9 065). An independent third party reports 9 066, i.e. the value
  the repository retained. **No disagreement with the in-repo series is recorded anywhere this run.**

* **WHO, Disease Outbreak News, *Ebola disease caused by Bundibugyo virus — Democratic Republic of
  the Congo*, 2026-DON618, published 25 September 2026** —
  <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618> (carried; re-checked
  2026-10-20 — the WHO outbreak situation page
  <https://www.who.int/emergencies/situations/ebola-outbreak---drc-2026> lists no item dated between
  11 and 20 October 2026, so DON618 remains current at this cutoff). Verbatim, still load-bearing:
  "conflict, insecurity, displacement, and limited access to basic services continue to affect
  outbreak control"; these constraints "continue to hamper **surveillance, case finding, contact
  tracing** …"; "the aggregate national trend conceals substantial variation in transmission
  intensity across affected provinces and health zones".

* **WHO response context, noted but deliberately not opened.** The same WHO situation page lists a
  publication dated **9 October 2026**, *Surveillance, case investigation and contact tracing in
  filovirus disease outbreaks*, and one dated 5 October 2026 on public health advice for displaced
  populations. I recorded only that WHO issued updated surveillance guidance shortly before the
  cohort week — a population-level signal that the surveillance system is being reinforced — and
  **did not open, fetch or summarise either document**, because case-investigation and
  contact-tracing guidance is operational implementation detail outside this task's safety boundary.
  **No parameter in this file derives from them.**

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
  death channel keeps a heavier lumpy weight than the case channel even in a quiet week — a death
  outside an ETU reaches the confirmed count through post-mortem confirmation and retrospective
  attribution, not through an already-open case record. It is the floor that stops the death
  `w_slow` cut going further than 0.415 → 0.392.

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
| `reasoning/code/late_reporting_evidence_2026-10-20.py` | All of §3 and §9: weekly totals by cumulative-boundary differencing, the day-of-week **cadence break**, dispersion (raw / detrended / weekend-merged), the batch detector, the congestion gauge recomputed with true complete-week denominators, death-attribution signals, cadence / parser / provenance / coverage / re-issue state, the vintage revision check, and the scoring of the 2026-10-13 run. Writes `reasoning/code/_late_evidence_2026-10-20.json`. **Sets no parameter — it only measures.** |
| `reasoning/code/late_reporting_nowcast_2026-10-20.py` | §4–§8: the delay PMF, the 400 000-draw Monte Carlo, the published quantiles, the sensitivity and revision-attribution blocks, the week-on-week decomposition and the implied counts. **Writes `forecasts/future_underreporting/2026-10-20_full.csv`** and `reasoning/code/_late_params_2026-10-20.json`. Every judgement call is a named constant with its evidence in the comment beside it. |
| `reasoning/code/late_reporting_selfcheck_2026-10-20.py` | §11: re-derives the frame from the series and verifies every requirement in the task spec against the written CSV. Exit 0 iff all pass. |

Run order: evidence → nowcast → selfcheck (interpreter: `/usr/bin/python3.13`, with `numpy 2.5.3`
and `scipy 1.18.1`). Seed **20261020**, 400 000 draws; re-running reproduces the CSV byte for byte
given the same `forecasts/underreporting/2026-10-20_full.csv` (md5
`98940309aa0422c59b113913d3ec945d`).

---

## 2. Frame

* **Country.** **DRC only.** Active transmission, **66 of 178 health zones across eight provinces**.
* **forecast_date** = **2026-10-20**; information cutoff **2026-10-20T01:00Z**.
* **anchor_date** = **2026-10-18**, the latest date on or before the cutoff on which the DRC series
  reports a cumulative confirmed value. **anchor** = cases **9552**, deaths **4602** (both from the
  same row, INSP N°157). The feed is **2 days** stale at forecast_date (last run: 3).
* **current_week_ending** = **2026-10-18**, the latest Sunday on or before forecast_date (verified:
  2026-10-18 is a Sunday, 2026-10-20 is a Tuesday). The **cohort** is cases with symptom onset, and
  deaths with date of death, in **Mon 2026-10-12 → Sun 2026-10-18**, restricted to those that will
  eventually be reported as confirmed.
* **Observability — the two numbers coincide for the first time.** `anchor_date` **equals**
  `current_week_ending`. The cumulative counter spans Sun 2026-10-11 → Sun 2026-10-18, so **7 of 7
  days of flow are observed** by differencing (486 cases / 221 deaths), and **7 of 7 days** can also
  be resolved into **single-day increments**. Every dispersion and batch statistic therefore runs at
  full power, for the first time in three runs.
* **Horizon 0** is the last sitrep published *within* the cohort week — and it is **in the
  repository**. Sitrep numbering runs **N°151 = 2026-10-12 … N°157 = 2026-10-18**, one per day, and
  N°157 is the anchor row. §4.1 therefore encodes the horizon-0 data-cut day as **6 with
  probability 1.00**, not as a mixture.
* **Occurrence definition.** Cases = date of symptom onset; deaths = date of death (McGough et al.
  2020). This is what makes horizon 0 large: a case with onset on Sun 2026-10-18 has essentially no
  chance of appearing in a report dated 2026-10-18.
* **Horizons.** +1 = **2026-10-25**, +2 = **2026-11-01**, +3 = **2026-11-08**, +4 = **2026-11-15** —
  verified as the first four Sundays strictly after forecast_date, and equal to
  `current_week_ending` + 7k.

---

## 3. Truncation and delay-shape evidence (arithmetic)

All of this section is produced by `late_reporting_evidence_2026-10-20.py`; the figures below are
its printed output.

### 3.1 Weekly report-date totals — flat at ~480/week for three weeks

Mon–Sun weeks labelled by their ending Sunday. Every total is a difference of **cumulative** values
at the week boundaries, so interior missing cells never drop a day.

| week ending | new confirmed cases | new confirmed deaths | d:c | days of flow | days resolvable |
|---|---|---|---|---|---|
| 2026-08-16 | 640 | 367 | 0.573 | 7 | 7 |
| 2026-08-23 | 563 | 302 | 0.536 | 7 | 7 |
| 2026-08-30 | 516 | 270 | 0.523 | 7 | 7 |
| 2026-09-06 | 586 | 276 | 0.471 | 7 | 7 |
| 2026-09-13 | 572 | 284 | 0.497 | 7 | 7 |
| 2026-09-20 | 475 | 222 | 0.467 | 7 | 7 |
| 2026-09-27 | 383 | 192 | 0.501 | 7 | 7 |
| 2026-10-04 | 487 | 224 | 0.460 | 7 | **7** (was 5 — 10-03 has been back-filled) |
| 2026-10-11 | **463** | **233** | 0.503 | 7 | 5 |
| **2026-10-18** | **486** | **221** | **0.455** | **7** | **7** |

Week-on-week ratios: cases 0.806 → 1.272 → 0.951 → **1.050**; deaths 0.865 → 1.167 → 1.040 →
**0.948**. **Note what the completed week ending 2026-10-11 actually was: 463 / 233, not the 427.9 /
219.8 the last run estimated** (§9).

**Four views of the trend, all now measured on complete weeks at both ends:**

| view | cases | deaths |
|---|---|---|
| one week (486/463, 221/233) | **1.050** | **0.948** |
| like-for-like Mon–Fri (349/311, 155/167) | **1.122** | **0.928** |
| two weeks (486/487, 221/224) | 0.998 → **0.999/wk** | 0.987 → **0.993/wk** |
| four weeks on the previous four (1819/2149, 870/1052) | 0.846 → **0.959/wk** | 0.827 → **0.954/wk** |

The one-week case view says mildly rising; the medium and long views say mildly declining. This is
why `r` is set at **0.99** with a wide band (§4) and why the headline is deliberately made
insensitive to it (§4.4).

**No completion is applied anywhere this run.** The last three runs had to impute one to three
closing days with day-of-week factors; this week the cohort week is bounded on both sides, so the
§7 implied counts use the raw 486 / 221.

Cohort-week increments — all seven are genuine consecutive-day steps:

| date | dow | cases | deaths | isolation |
|---|---|---|---|---|
| 2026-10-12 | Mon | +78 | +29 | 899 |
| 2026-10-13 | Tue | +68 | +31 | 903 |
| 2026-10-14 | Wed | +65 | +37 | 924 |
| 2026-10-15 | Thu | +71 | +32 | 916 |
| 2026-10-16 | Fri | +67 | +26 | 916 |
| 2026-10-17 | Sat | **+40** | +25 | 925 |
| 2026-10-18 | Sun | **+97** | +41 | 937 |
| **total** | | **486** | **221** | mean **917.1** |

### 3.2 A day-of-week cadence break — and why it costs nothing this week

| | Mon | Tue | Wed | Thu | Fri | Sat | Sun |
|---|---|---|---|---|---|---|---|
| **cases**, 8 weeks ending ≤ 2026-10-04 (mean 75.39/d) | 0.933 | 0.972 | 1.111 | 0.975 | 1.061 | **1.096** | **0.852** |
| **cases**, the two weeks ending 10-11 / 10-18 (mean 69.36/d) | 1.009 | 0.944 | 0.937 | 1.024 | 0.966 | **0.750** | **1.334** |
| **deaths**, 8 weeks ending ≤ 2026-10-04 (mean 38.16/d) | 1.038 | 1.006 | 0.963 | 0.894 | 1.038 | **1.058** | **1.002** |
| **deaths**, the two weeks ending 10-11 / 10-18 (mean 31.27/d) | 0.943 | 0.927 | 1.183 | 1.023 | 0.831 | **0.735** | **1.375** |

Sunday case increments in order: 58, 61, 49, 59, **88**, **97**. Saturdays: 58, 78, 102, 64, **40**.
**The Sunday factor has inverted**, from the lightest day of the week (0.852) to the heaviest
(1.334). This is the diagnosis of the last two runs' completion misses (§9).

**Is the Sunday spike extra mass, or a redistribution?** The decisive arithmetic is the weekend
*pair* against the week rate, using the true week total as the denominator:

| week | metric | Sat + Sun | per day | week mean/day | weekend vs week rate |
|---|---|---|---|---|---|
| 2026-10-04 | cases | 102 + 59 = 161 | 80.5 | 69.6 | **+15.7%** |
| 2026-10-11 | cases | 64 + 88 = 152 | 76.0 | 66.1 | **+14.9%** |
| **2026-10-18** | **cases** | **40 + 97 = 137** | **68.5** | **69.4** | **−1.3%** |
| 2026-10-18 | deaths | 25 + 41 = 66 | 33.0 | 31.6 | +4.5% |

This cohort week's weekend carries **exactly its proportional share**. The +97 Sunday is paid for
by the −40 Saturday. So the elevated raw dispersion (§3.3) is a **one-day redistribution of
publication timing inside the weekend**, not a backlog arriving. A 1-day-scale cadence effect is
below the resolution of a weekly PMF, so it is **recorded but not parameterised**.

### 3.3 Dispersion — full power for the first time in three weeks, and it decomposes

Dispersion of *genuine* single-day increments: raw, detrended (removing the within-week log-linear
trend), and **weekend-merged** (Sat and Sun replaced by their two-day mean, which neutralises the
cadence break of §3.2).

| week ending | cases n | raw | detr | **merged** | deaths n | raw | detr | **merged** |
|---|---|---|---|---|---|---|---|---|
| 2026-08-16 | 7 | 0.248 | 0.248 | 0.234 | 7 | 0.215 | 0.214 | 0.215 |
| 2026-08-23 | 7 | 0.180 | 0.128 | 0.173 | 7 | 0.162 | 0.143 | 0.161 |
| 2026-08-30 | 7 | 0.187 | 0.183 | 0.118 | 7 | 0.159 | 0.128 | 0.140 |
| 2026-09-06 | 7 | 0.117 | 0.116 | 0.117 | 7 | 0.295 | 0.295 | 0.286 |
| 2026-09-13 | 7 | 0.167 | 0.162 | 0.131 | 7 | 0.110 | 0.097 | 0.108 |
| 2026-09-20 | 7 | 0.151 | 0.122 | 0.150 | 7 | 0.150 | 0.145 | 0.119 |
| 2026-09-27 | 7 | 0.261 | 0.247 | 0.211 | 7 | 0.397 | 0.377 | 0.287 |
| 2026-10-04 | 7 | 0.245 | 0.221 | 0.168 | 7 | 0.153 | 0.140 | 0.153 |
| 2026-10-11 | 4 | 0.181 | 0.123 | 0.113 | 4 | 0.332 | 0.311 | 0.093 |
| **2026-10-18** | **7** | **0.245** | **0.246** | **0.060** | **7** | **0.183** | **0.180** | **0.110** |

Median over the eight weeks ending ≤ 2026-10-04: cases raw **0.183**, detrended 0.172; deaths raw
**0.160**, detrended 0.144.

**Read this carefully.** On the raw statistic the cohort week is the joint second-highest in the
series on cases (0.245) — which, taken at face value, would argue for *raising* `w_slow`. But the
raw figure is 62 / 68 / 65 / 71 / 67 / **40** / **97**, and §3.2 shows the last two days sum to
exactly the week rate. Merging them gives **0.060 — the lowest merged CV in this series** (previous
low 0.113). Once the weekend cadence artefact is removed, this is the **smoothest** ascertainment
week the series has recorded. The death channel tells the same story more mildly: raw 0.183
(slightly above its 0.160 median), merged 0.110 (well below).

**The operational consequence.** Unlike the last run — where n = 3 made the CV uninformative in
either direction — the statistic is informative this week, and it is informative in a *decomposable*
way. `w_slow` is cut modestly on both metrics and its **sd is narrowed** (cases 0.088 → 0.078,
deaths 0.115 → 0.108), reversing last week's widening. The standing caution still applies: a
*report-date* dispersion statistic bounds the **variance** of the daily reporting process, not its
**mean** (§10.5).

### 3.4 Lumpy backfill — still zero, with the detector back at full power

Detector: a genuine one-day increment above **2.0× the trailing 7-day median** *and* at least **30
events above it**.

* 4 weeks ending 2026-10-18: cases **0 / 1633 = 0.0%**; deaths **0 / 760 = 0.0%**
* 8 weeks ending 2026-10-18: cases **0 / 3782 = 0.0%**; deaths **0 / 1812 = 0.0%**
* Last flagged dump on either metric: **2026-07-22 — 88 days before the week end**

Cohort-week maxima, now all testable:

| metric | largest cohort-week day | increment | trailing 7-day median | ratio | excess | verdict |
|---|---|---|---|---|---|---|
| cases | Sun 2026-10-18 | **+97** | 68.0 | **1.426** | +29.0 | no flag (needs ratio ≥ 2.0 *and* excess ≥ 30) |
| deaths | Sun 2026-10-18 | +41 | 31.0 | **1.323** | +10.0 | no flag |

The case maximum is the closest any day has come to the *excess* threshold since July (+29 against
+30) while failing the ratio test comfortably — exactly what a redistribution looks like, and
exactly what a dump does not.

Two standing cautions, both still applied as brakes. (i) These figures remain **lower bounds** on
the late share: only *lumpy* backfill shows up in a report-date series, and diffuse late reports are
indistinguishable from on-time ones. (ii) Unlike the last two runs, the detector is at **full power**
(n = 7 on both metrics), so "no dump detected" is genuinely stronger evidence this week than it was.

### 3.5 The congestion gauge — last week's maximum was an artefact, and the gauge has fallen

`national_suspected_cases_under_investigation` has had **no value since 2026-08-05** (14673) — now
**74 days** stale. The largest pipeline gauge remains unreadable, and with it the testing-scale-up
confounder (§10.8iii).

`national_suspected_cases_in_isolation` is readable on every day of the cohort week.

| week ending | isolation weekly mean (n) | weekly confirmations | stock / confirmations |
|---|---|---|---|
| 2026-08-16 | 703.9 (7) | 640 | 1.100 |
| 2026-08-23 | 791.1 (7) | 563 | 1.405 |
| 2026-08-30 | 789.9 (7) | 516 | 1.531 |
| 2026-09-06 | 813.4 (7) | 586 | 1.388 |
| 2026-09-13 | 855.6 (7) | 572 | 1.496 |
| 2026-09-20 | 902.7 (7) | 475 | 1.900 |
| 2026-09-27 | 840.4 (7) | 383 | 2.194 |
| 2026-10-04 | 841.0 (7) | 487 | 1.727 |
| 2026-10-11 | **953.1 (7)** | **463** | **2.059** ← the last run read **2.250** |
| **2026-10-18** | **917.1 (7)** | **486** | **1.887** |

**Two findings.** First, **the 2026-10-13 run's "series maximum" of 2.250 was overstated by +9.3%.**
It used an n = 6 isolation mean of 962.8 (missing the low Sunday reading of 895) over a *completed*
denominator of 427.9 that was 7.6% too small. With the week fully bounded the true figure is
953.1 / 463 = **2.059**. Second, **this week the gauge falls to 1.887**: the pool is down **3.8%**
(953.1 → 917.1) *while* confirmations are up **5.0%** (463 → 486). Both halves move the converting
way — the mirror image of what the last run believed it was seeing.

**But the level, not just the direction, matters.** The four-week path 2.194 → 1.727 → 2.059 →
1.887 has no trend; it oscillates about ≈1.97. That is far above the Aug/early-Sep plateau of
1.100 / 1.405 / 1.531 / 1.388. **So the pipeline is structurally more congested than it was six
weeks ago, even though it is not getting worse.** This is precisely why μ₁ is cut by 0.3 d rather
than reverted the full 0.4 d (§4).

### 3.6 Death-attribution signals — both brakes resumed improving

* **Apparent cumulative CFR drift is small and alternating.** 0.4836 (09-13) → 0.4826 (09-20) →
  0.4835 (09-27) → 0.4822 (10-04) → 0.4832 (10-11) → **0.4818 (10-18)**. Week-by-week drift:
  −0.000142, +0.000126, −0.000190, +0.000154, **−0.000207** per day. Every reading is inside the
  ±0.0006/day band the whole series has kept, so large retrospective attribution onto older cohorts
  is not happening; the alternation is the signature of noise, not of a trend in either direction.
* **The resolved-outcome CFR resumed falling and the unresolved share resumed easing.** resolved
  CFR = deaths/(deaths+recovered): 0.6486 (10-09) → 0.6479 (10-10) → **0.6471 (10-11)** → 0.6459 →
  0.6447 → 0.6430 → 0.6427 → 0.6427 → 0.6432 → **0.6435 (10-18)**, i.e. **−0.0037 across the cohort
  week**. Unresolved share of confirmed cases: **0.2533 (10-11)** → **0.2513 (10-18)**, −0.0020.
  Both were **flat** last week, which is what justified the last run's +0.025 on death `w_slow`;
  both are improving again.
* **The weekly d:c ratio dipped.** 0.497 / 0.467 / 0.501 / 0.460 / 0.503 / **0.455** — the lowest of
  the last six weeks; 4-week pooled **0.4783**. This is the one death signal pointing the other way:
  it is consistent with deaths lagging cases in this particular week, and it is why the death
  `w_slow` is cut to 0.392 rather than all the way back to 0.390 or below.

### 3.7 Cadence, the parser, provenance and re-issues — all healthy

* **Publication coverage recovered.** Over 2026-09-21 → 2026-10-18, **26 of 28** calendar days carry
  a usable confirmed value. The only gaps are **2026-10-07 / 10-08**, whose sitreps (N°146, N°147)
  exist and carry isolation and recovered values but whose confirmed columns parsed as 4 / 2 and
  were rejected. **The cohort week is 7/7.** Sitrep numbering is one per day (N°151 = 10-12 …
  N°157 = 10-18). Publication lag L (data cut before the nominal report date) kept at
  **U(0.5, 2.0) d**. With day 0 = Mon 2026-10-12 the cuts are ≈ **4.75, 11.75, 18.75, 25.75, 32.75**.
* **Both sources are healthy and they overlap.** The GitHub mirror reaches **2026-10-16** (2 days
  behind the anchor, against 4 last run); the direct INSP parser has returned usable values on
  **N°148 → N°157, ten consecutive reports**. Only 10-17 and 10-18 rest on the parser alone, and
  **ECDC corroborates 10-17 exactly** (§1.3). The only new source conflict is **2026-10-11, github
  9066 vs parser 9065**, resolved to github — and **UKHSA independently reports 9 066** for that
  date.
* **No new sitrep re-issue, for a second consecutive week.** `outdated_INSP_reports.csv` still
  carries **5 entries**; the last, N°140 → N°141, was logged `moved_at 2026-10-05`, **15 days** ago.

### 3.8 The revision triangle — clean for a second week, but one back-fill

Comparing the current file against every cumulative cell, weekly aggregate and isolation reading
documented in `reasoning/2026-10-13_future-underreporting-full.md` (that run's vintage of the same
file):

| check | result |
|---|---|
| cumulative confirmed **cases/deaths** at 2026-10-04, 10-05, 10-06, 10-09, 10-10 (10 cells) | **all unchanged** |
| `isolation` at 10-05 … 10-10 (6 cells: 890 / 1066 / 980 / 950 / 946 / 945) | **all unchanged** |
| the eight **weekly totals** it published for weeks ending 2026-08-16 … 2026-10-04 (16 values; each is a cumulative-boundary difference, so these test every week-boundary cell back to 2026-08-09 at once) | **all unchanged** |
| the **2026-10-07 → 10-09 three-day block** it reported as +186 cases / +110 deaths | **unchanged** |
| **restatements of any kind, across all 34 checked cells and aggregates** | **0** |

**But one thing did change, and it is the opposite of a restatement.** **2026-10-03, which the
2026-10-13 run explicitly recorded as "no row at all — a genuine publication/ingest gap, the first
in this series", is now present**, carrying cases **8544** / deaths **4114** (a single-day step of
**+102 cases / +34 deaths**). The week it sits inside is **unchanged at 487 / 224**, so the
back-fill **redistributed resolution within the week rather than adding any mass**. Two consequences:

1. A **retrospective ingest channel is demonstrably live** — a date missing at one vintage was
   recovered roughly two weeks later. That is a real floor under `w_slow`, and it is why this week's
   cut is 0.008 and not more.
2. It is a **resolution** recovery, not a **count** revision. The cumulative counter at the week
   boundaries was already right. So it does *not* support the stronger reading — that the leading
   edge of the counter is systematically revised upward — which would have argued for raising
   `w_slow`.

Against that, **2026-10-07 / 10-08 were *not* back-filled**, even now that their week is closed and
two further weeks have passed. That resolution loss looks permanent.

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
`r`. Every parameter is drawn — **400 000 Monte-Carlo draws, seed 20261020** — so the published
intervals are genuine delay uncertainty, not Poisson noise.

| | DRC cases | DRC deaths |
|---|---|---|
| μ₁ (median, 90%) | **7.6 d (5.8–10.2)** ← 7.9 (6.0–10.8) | **5.4 d (3.2–8.0)** ← 5.6 (3.3–8.3) |
| c₁ | 0.65 | 0.70 |
| μ₂ (median, 90%) | 24.0 d (15.0–36.0) *held* | 20.5 d (13.0–31.5) *held* |
| c₂ | 0.50 | 0.55 |
| **w_slow (mean, sd)** | **0.172 (0.078)** ← 0.180 (0.088) | **0.392 (0.108)** ← 0.415 (0.115) |
| w_never (mean, sd) — *imported, §4.2* | **0.455 (0.0936)** ← 0.455 (0.0927) | **0.290 (0.0967)** ← 0.291 (0.0970) |
| report availability | daily; horizon-0 cut day **6 with probability 1.00**; lag U(0.5, 2.0) d | same |
| within-week growth r | **0.99 (0.86–1.13)** ← 0.96 (0.83–1.11) | same |
| **implied mean delay** | **10.42 d** (MC median 10.39, 90% 7.68–14.58) ← 10.80 | **11.32 d** (MC median 11.32, 90% 7.54–17.37) ← 11.78 |

**Where each move comes from.**

* **Cases, μ₁ 7.9 → 7.6 d (90% band 6.0–10.8 → 5.8–10.2).** A **partial give-back** of last week's
  +0.4 d, because the reading that justified it is now known to have been wrong *and* the gauge has
  since moved the other way. The 2026-10-13 run raised μ₁ on a congestion reading of 2.250 "at a
  series maximum"; with the week fully bounded that is **2.059**, overstated by **+9.3%** (§3.5,
  §9). This week the gauge falls to **1.887** with the pool down 3.8% and confirmations up 5.0% —
  both halves converting. **Brakes (why 7.6 and not 7.5):** the *level* of the gauge (≈1.9 over four
  weeks) is still far above the Aug/early-Sep plateau (1.10–1.53), so the pipeline is structurally
  more congested than it was; geographic expansion continued and crossed into an **eighth province**
  (66 of 178 health zones, ECDC 19 Oct), and newly affected peripheral zones have longer pathways;
  and Beesley et al. (2022) counsel against chasing one week of movement in an indirectly identified
  parameter — which cuts against a full revert just as it cut against last week's rise. The band is
  narrowed slightly because the gauge is now measured on complete weeks at **both** ends, removing
  one source of noise in it.
* **Cases, `w_slow` 0.180 → 0.172 (sd 0.088 → 0.078).** The dispersion statistic has **full power**
  for the first time in three weeks (n = 7, against 3 and 5), and it **decomposes**: raw CV 0.245,
  but the Sat +40 / Sun +97 pair sums to −1.3% of the week rate, and merging the weekend gives
  **0.060, the lowest merged CV in this series** (§3.2, §3.3). Supporting: the vintage step is clean
  for a **second** consecutive week (34 cells / aggregates, 0 restatements) and there has been **no
  new sitrep re-issue for two weeks** (§3.7, §3.8). **Floor (why only −0.008):** the 2026-10-03
  back-fill proves a retrospective ingest channel is **live**; 10-07 / 10-08 were never recovered,
  so that resolution loss is permanent; and ECDC's "continuous review and harmonisation" sentence
  stands. §4.5a measures this whole `w_slow` move at **−0.000** on the case headline — it matters for
  the interval, not the median.
* **Deaths, `w_slow` 0.415 → 0.392 (sd 0.115 → 0.108) — most of last week's cut given back.**
  (i) **The specific risk the last run priced did not materialise.** It raised death `w_slow` by
  +0.025 because the unresolvable 2026-10-07 → 10-09 block ran at 36.7 deaths/day and a flag-level
  day inside it could not be excluded. The week is now fully bounded at **233** deaths (vs the 219.8
  it completed to, **+6.0%**), and the extra mass is **not lumped**: the largest testable day in
  that week is Sun 10-11 at +45, ratio ≈1.5 to its trailing median; this cohort week's maximum is
  +41, ratio **1.323**; the detector flags **0.0%** at 4 and 8 weeks and the last dump is **88 days**
  old (§3.4, §9). (ii) **Both attribution brakes resumed improving**: resolved-outcome CFR
  0.6471 → 0.6435 (−0.0037) and unresolved share 0.2533 → 0.2513 across the cohort week, after a
  flat week (§3.6). (iii) Weekend-merged death CV **0.110** against an 8-week median of 0.160.
  **Brakes (why 0.392 and not 0.390 or lower):** 10-07 / 10-08 were never back-filled, so that block
  is **permanently** untestable — the risk is retired as unrealised *in aggregate*, not resolved;
  the weekly d:c dipped to **0.455**, the lowest of the last six weeks; and 59% of confirmed Ebola
  deaths occur outside an ETU (CDC MMWR 75(35)), a structural floor.
* **Deaths, μ₁ 5.6 → 5.4 d.** The same gauge correction, the same brakes, the same proportional
  move. Deaths keep both a bigger head and a fatter tail than cases (q₀ 0.121 vs 0.090; q₃₊ 0.217 vs
  0.164) and their mean delay still exceeds the case delay, now by **0.90 d** (was 0.98).
* **r = 0.99 (90% 0.86–1.13), up from 0.96.** Not because the outbreak looks more like growing, but
  because **the artefact that made the last two weeks look weak has been removed**: the readings in
  §3.1 are now all complete-week-on-complete-week. One week says 1.050 (cases) / 0.948 (deaths),
  Mon–Fri says 1.122 / 0.928, two weeks says 0.999/wk, four-on-four says 0.959/wk. r = 0.99 sits
  between them. §4.4 shows the headline moves by **≤0.006** across the whole band, so this is a soft
  judgement for the CSV and a hard one only for §7's levels.

### 4.1 Report-availability grid — the horizon-0 mixture is retired

Day 0 = Mon 2026-10-12. INSP publishes daily. The report closing week +k has data cut
**6 + 7k − L**, L ~ U(0.5, 2.0) d, for k ≥ 1 ⇒ cuts ≈ 11.75, 18.75, 25.75, 32.75.

For **k = 0** the model no longer has to guess. **The report that closes the cohort week is in the
repository**: INSP sitrep **N°157 dated 2026-10-18**
(<https://insp.cd/sitrep-n157-mve-bdbv-18-10-2026/>), carrying cases 9552 and deaths 4602, and
`anchor_date` equals `current_week_ending`. The cut is therefore **6 − L with probability 1.00**.
The 0.90/0.10 mixture (last run) and the 0.88/0.08/0.04 mixture (the run before) over an unobserved
closing day are both retired. This is the single largest structural change in the run: §4.4 shows it
is worth **−0.002 (cases) / −0.004 (deaths)** on the median and much more on the interval, since it
removes the term the 2026-10-13 run measured at up to 0.020 / 0.030 between its extremes.

Later horizons are not slipped — a one-day cadence hiccup is immaterial against a 7-day step.

### 4.2 `w_never` is imported, not fitted

Medians taken **verbatim** from `forecasts/underreporting/2026-10-20_full.csv`
(`quantity = underreporting_rate`): **DRC cases 0.455** (90% 0.291–0.599), **DRC deaths 0.290**
(90% 0.150–0.468). Normal-equivalent sd = (hi90 − lo90)/3.29 = **0.0936** and **0.0967**.

That file carries `forecast_date` 2026-10-20 and `anchor_date` **2026-10-18** — identical to this
run's anchor — so **no staleness widening is applied** (inflation ×1.000) and the §8 bridge is exact
up to the right-skew of the Beta draws. It appeared in the working tree while this run was in
progress (five other forecasting agents run concurrently here), so the version used is pinned by
md5 `98940309aa0422c59b113913d3ec945d`; the script prefers a same-date file and falls back to the
newest with a 1.15-per-week sd inflation if none exists.

Realised Monte-Carlo medians: **0.454 / 0.283** (just below the means because the Beta draws are
right-skewed).

**Direction.** Both are essentially **unchanged**: cases 0.449 → 0.455 → **0.455**, deaths
0.273 → 0.291 → **0.290**. After two weeks in which the imported term drove most of the movement in
`still_+4`, it contributes almost nothing this week — which is why §4.5b attributes the whole of
this week's move to this model. Neither is re-argued here; both are that estimator's own output on
its own evidence, and the two forecasts are produced concurrently without seeing each other.

### 4.3 Resulting weekly PMF and the mapping to the published quantities

q_j = P(an occurrence-week event is *first* reported in report-week j), at central parameters
(r = 0.99, before the w_never factor):

| j (weeks after the occurrence week) | 0 | +1 | +2 | +3 | +4 | +5 |
|---|---|---|---|---|---|---|
| DRC **cases** q_j | **0.090** | 0.460 | 0.261 | 0.096 | 0.044 | 0.024 |
| *(2026-10-13 run)* | *0.085* | *0.444* | *0.268* | *0.103* | *0.048* | *0.026* |
| DRC **deaths** q_j | **0.121** | 0.423 | 0.204 | 0.111 | 0.068 | 0.038 |
| *(2026-10-13 run)* | *0.112* | *0.408* | *0.212* | *0.118* | *0.072* | *0.040* |

Both q₀ and both q₁ rise and both tails thin: the case tail q₃+q₄+q₅ falls **0.177 → 0.164** and the
death tail **0.230 → 0.217**. That is the shape a faster, de-congesting pipeline produces — the same
mass, delivered earlier. It is the exact reverse of last week's move, which is what the corrected
evidence calls for.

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
| DRC cases | 0.048 | 0.295 | 0.439 | 0.492 | 0.516 |
| DRC deaths | 0.083 | 0.381 | 0.529 | 0.608 | 0.655 |

*Sanity.* The central-parameter product q₀ × (1 − w_never) = 0.090 × 0.545 = **0.0491** for cases
against a realised median of 0.048; the Monte-Carlo median sits a little lower because the w_never
Beta is right-skewed. Deaths: 0.121 × 0.710 = **0.0859** against 0.083.

**Why the medians satisfy the identities only approximately.** Median(1 − C₀) = 1 − median(C₀) and
median(1 − C₄) = 1 − median(C₄) are exact, but the median of a sum of increments is not the sum of
their medians. For cases: median(C₄) − median(C₀) = 0.516 − 0.048 = **0.468**, whereas the four
published `late_report_fraction` medians sum to 0.246 + 0.139 + 0.050 + 0.022 = **0.457** — a gap of
**0.011** (as published, rounded). For deaths: 0.655 − 0.083 = **0.572** against 0.293 + 0.143 +
0.075 + 0.044 = **0.555**, a gap of **0.017**. Both are 1–2% of the headline and are the Jensen-type
quantile gap the task anticipates; the self-check tolerance is 0.025, and the realised worst
per-horizon gap is 0.011 / 0.017.

### 4.4 Sensitivity of the headline

All variants share one RNG stream (seed 20261020 + 7), so their absolute level sits a little off the
published medians, which use the main run's stream; **the differences are the meaningful part.**

| | r = 0.86 | **r = 0.99** | r = 1.13 |
|---|---|---|---|
| cases `unreported_this_week` | 0.9500 | **0.9520** | 0.9539 |
| deaths `unreported_this_week` | 0.9135 | **0.9167** | 0.9197 |

| | **published: cut = day 6, certain** | counterfactual: cut = day 5 | last run's 0.90/0.10 mixture |
|---|---|---|---|
| cases `unreported_this_week` | **0.9520** | 0.9730 | 0.9541 |
| deaths `unreported_this_week` | **0.9167** | 0.9494 | 0.9202 |

The whole plausible r band is worth **0.004 (cases) / 0.006 (deaths)**. The horizon-0 cut, which in
the last two runs was the largest unresolved *fact* in the whole forecast, is now **settled**:
collapsing last week's mixture to certainty is worth **−0.0021 / −0.0035** on the median, and the
day-5 column is a pure counterfactual with zero weight, retained only to show what was eliminated.
**For the first time in this series the dominant interval-widening term is a modelled quantity
(`w_never` and the delay parameters) rather than a missing observation.**

### 4.5 What this week's revision is worth, and how the week-on-week change splits

*(a) Attribution of the parameter revision* — `unreported_this_week`, common RNG stream:

| variant | cases | Δ vs published | deaths | Δ vs published |
|---|---|---|---|---|
| **published** (w_slow 0.172/0.392, μ₁ 7.6/5.4, r 0.99, cut certain) | **0.9520** | — | **0.9168** | — |
| `w_slow` held at the 2026-10-13 values (0.180 / 0.415) | 0.9525 | **+0.0004** | 0.9198 | **+0.0030** |
| μ₁ held at the 2026-10-13 values (7.9 / 5.6) | 0.9549 | **+0.0029** | 0.9204 | **+0.0036** |
| 2026-10-13 `w_slow` **and** μ₁ held | 0.9554 | **+0.0033** | 0.9232 | **+0.0064** |
| 2026-10-13 parameters **+ r = 0.96 + the 0.90/0.10 cut mixture** | 0.9569 | **+0.0049** | 0.9256 | **+0.0088** |

So the whole of this week's revision is worth **−0.005 (cases) / −0.009 (deaths)**. It splits:
**μ₁ −0.0029 / −0.0036**, **`w_slow` −0.0004 / −0.0030**, **r and the now-certain horizon-0 cut
together −0.0016 / −0.0024**. On cases μ₁ is again the dominant term (59% of the move); on deaths
the three terms are more evenly shared. The `w_slow` change is worth almost nothing on the case
median — its real effect is on the interval, through the narrowed sd.

*(b) Week-on-week decomposition*, three points on this run's machinery (common stream, seed + 11):

| | cases: unrep / still_+4 / recoverable | deaths: unrep / still_+4 / recoverable |
|---|---|---|
| prior params + prior (2026-10-13) `w_never` | 0.9572 / 0.4855 / 0.4600 | 0.9260 / 0.3478 / 0.5589 |
| **new params / r / cut** + prior `w_never` | 0.9523 / 0.4836 / 0.4567 | 0.9170 / 0.3441 / 0.5533 |
| new params / r / cut + **new (2026-10-20) `w_never`** | 0.9521 / 0.4839 / 0.4577 | 0.9166 / 0.3451 / 0.5550 |

The first row reproduces the 2026-10-13 published medians (0.957 / 0.486 and 0.926 / 0.350) to
within 0.001–0.003, which validates that the only differences between the two runs are the
parameters, `r`, the horizon-0 cut and the imported `w_never`. Reading down the columns:

* **cases `unreported_this_week`**: parameters/r/cut **−0.0049**, imported `w_never` **−0.0002** →
  net −0.005. **This week the move is essentially all ours.**
* **cases `still_+4`**: parameters **−0.0019**, imported `w_never` **+0.0003** → net −0.002.
* **deaths `unreported_this_week`**: parameters **−0.0090**, imported `w_never` **−0.0004**.
* **deaths `still_+4`**: parameters **−0.0037**, imported `w_never` **+0.0010** → net −0.003.

The contrast with the last two runs is sharp: there, the imported permanent fraction drove most of
the movement in `still_+4` (about four-fifths on deaths last week). This week it moved by ≤0.001 on
both metrics, so every published change is attributable to the delay model and the evidence in §3.

---

## 5. Results

| metric | `unreported_this_week` (median) | 50% | 90% | `late_report_fraction` +1 / +2 / +3 / +4 | `still_unreported_fraction` +1 / +2 / +3 / +4 |
|---|---|---|---|---|---|
| **DRC cases** | **0.952** | 0.937–0.964 | 0.910–0.976 | 0.246 / 0.139 / 0.050 / 0.022 | 0.705 / 0.561 / 0.508 / **0.484** |
| **DRC deaths** | **0.917** | 0.889–0.939 | 0.837–0.962 | 0.293 / 0.143 / 0.075 / 0.044 | 0.619 / 0.471 / 0.392 / **0.345** |

The **recoverable** share of the missing mass — Σ late(+1..+4) — is **0.457** of the true case cohort
and **0.555** of the true death cohort (was 0.460 / 0.559). Of that recoverable mass, cases arrive
**84% within two weeks** (0.246 + 0.139 = 0.385 of 0.457) and deaths **79%** (0.436 of 0.555),
against 83% / 77% last run. **That speed-up — not the headline — is where this week's evidence
mainly shows up**, and it is the exact mirror of last week's slowdown.

**How to read the two headline numbers.** ~95% of the week's true cases and ~92% of its true deaths
were not in the sitrep that closed the week (N°157, 2026-10-18). That is *not* a claim that the
surveillance system missed them: about **0.45** of the case cohort and **0.28** of the death cohort
is the imported permanent never-captured fraction (a different model's output, §8), and most of the
rest is simply the ordinary onset → detection → confirmation → publication lag applied to events
that in many cases had not yet come to attention when the week closed. A cohort week that ends on a
Sunday is also the *worst* possible observation point for itself: half its onsets are less than four
days old at the cut.

---

## 6. Scope note — why this file is DRC-only

The run contract for 2026-10-20 specifies **DRC only** and exactly 18 data rows, so the Uganda block
that earlier runs in this series carried is out of scope and no Uganda row is written. Nothing in
the underlying situation argues against that: on the last in-repo Uganda scrape the dashboard was
frozen at **2026-07-28**, and ECDC's week-42 report records that WHO declared that outbreak over on
25 August — seven weeks before this cohort week began. Other countries (Kenya's two confirmed cases,
the second reported 14 October) enter this pipeline only through the separate spillover forecast and
set no parameter here.

---

## 7. Implied counts (context only — the CSV carries fractions)

Cohort-week report-date flow: **486 cases / 221 deaths over seven observed days** — **no completion
is applied this run**, unlike the last three. Reports made *during* week W are
Σ_k N(W−k)·(1−w_never)·q_k, which under a geometric occurrence trajectory with weekly factor r is
N(W)·(1−w_never)·M with **M = Σ_k q_k r^(−k)** = **0.991** (cases) / **0.981** (deaths) at r = 0.99.
Dividing by M and by the realised (1 − w_never) medians (0.546 / 0.717):

* **DRC cases:** N_true(week 2026-10-12 → 10-18) ≈ **898**. Of these only ~**43** were in the week's
  own sitrep; ~**221** arrive by 10-25, ~**125** by 11-01, ~**45** by 11-08, ~**20** by 11-15 —
  about **411 late case reports attributable to this one week alone**, surfacing in the INSP sitreps
  of the four weeks to 2026-11-15 on top of those weeks' own on-time flow. ~**435** are still
  missing at +4, of which ~**408** permanently.
* **DRC deaths:** N_true ≈ **314**. ~**26** on time; late ~**92 / 45 / 24 / 14** = about **174 late
  death reports** over the four weeks; ~**108** still missing at +4, ~**89** permanently.
* **CFR cross-check on the implied cohorts:** 314 / 898 = **0.350** against the benchmark
  true-infection CFR p_bench = 0.390 carried from `reasoning/2026-09-15_underreporting-full.md` — a
  **−10.3%** gap, the widest in this series (last run +1.3%, the run before −3.6%). **This is not an
  independent failure**: the implied CFR is close to a rescaling of the week's observed d:c ratio,
  which dipped to **0.455** from 0.503 (§3.6). Read it as the count arithmetic inheriting that dip,
  and as a reason to weight the 4-week pooled d:c (0.478) over a single week.
* **Softness.** N_true rose 751 → 898 (+20%) between runs — but **most of that is a correction, not
  a change**: the last run's flow was itself under-completed by 7.6%, and M fell from 1.043 to 0.991
  as r rose from 0.96 to 0.99. Across r ∈ [0.86, 1.13] the implied case cohort spans roughly
  **730–1120** (deaths 255–390), because M = Σ_k q_k r^(−k) is steeply decreasing in r. Treat all
  count arithmetic here as far softer than the CSV, and read it alongside the count-forecast and
  turning-point outputs; the CSV's fractions move by **≤0.006** over the same band (§4.4).

---

## 8. Recoverable delay vs permanent undercount — keep these separate

Everything above is **recoverable backfill**: cases and deaths that *will* be reported, just not yet.
It is a different quantity from the **permanent undercount** (events never captured at all), which
is estimated by the separate underreporting task. The bridge is `still_unreported_fraction` at
**+4**:

| | still_unreported_+4 | = permanent (imported) | + pipeline beyond +4 |
|---|---|---|---|
| DRC cases | **0.484** | 0.454 | **0.030** |
| DRC deaths | **0.345** | 0.283 | **0.062** |

The permanent column is **not estimated here** — it is `forecasts/underreporting/2026-10-20_full.csv`
imported so the two forecasts join up (§4.2). In both cases `still_+4 > permanent`, as it must be:
the residual at four weeks is the permanent loss *plus* whatever is still in the pipeline. Because
the import is same-date and same-anchor, the bridge is **exact** this run up to the right-skew of
the Beta draws.

**Reading the change since last week.** On **cases**, `still_+4` fell 0.486 → **0.484**: the
pipeline-beyond-+4 term this model owns fell 0.032 → **0.030**, and the permanent column was
unchanged at 0.454. On **deaths**, `still_+4` fell 0.350 → **0.345**, of which the pipeline term
contributed 0.066 → **0.062** and the permanent column 0.284 → **0.283**. **On both metrics and on
both quantities the movement this week is this model's**, which is the reverse of the last two runs
(§4.5b).

Two consequences for anyone combining the outputs:

1. **Do not add the two files' numbers together.** `still_unreported_+4` already *contains* the
   permanent undercount. The marginal information this file adds is the **0.457 / 0.555** recoverable
   share and its weekly shape.
2. **The recoverable share is not a stable quantity week to week** when the permanent fraction is
   moving. This week it is not moving, so the small changes (0.460 → 0.457, 0.559 → 0.555) are
   genuinely this model's view of a slightly faster pipeline — unlike last week, when the death
   figure moved almost entirely on the import.

---

## 9. Scoring the 2026-10-13 forecast, and what changed as a result

No `prior_forecasts/` mount was provided, so the prior was read directly from
`forecasts/future_underreporting/2026-10-13_full.csv` and
`reasoning/2026-10-13_future-underreporting-full.md`.

**(a) What is checkable.** The occurrence-date completeness the prior forecast asserted is *not*
directly observable (§10.1) — the feed is a cumulative report-date counter. Six things are
checkable, and all six were checked by `late_reporting_evidence_2026-10-20.py` (its §9 block):

| prior claim | what has since happened | verdict |
|---|---|---|
| Its cohort week (Mon 10-05 → Sun 10-11) was 6/7 observed and was completed by day-of-week factors to **427.9 cases / 219.8 deaths** | The week is now fully bounded at **463 / 233** | **Errors −7.6% (cases) / −5.7% (deaths)** — both under-completions, and the third consecutive case under-completion (−7.8%, −7.6%). **Diagnosed**: the Sunday day-of-week factor it used was 0.852, derived from eight weeks ending ≤ 10-04; the realised Sunday was 88, a factor of **1.33**. The cadence inverted (§3.2) and the stale factor is the whole miss |
| It read the pending pool as **lengthening** (stock/confirmations 1.733 → 2.250, "a series maximum", pool +14.1% / confirmations −12.1%) and raised μ₁ and `w_slow` on both metrics | Recomputed with the true complete-week denominator and a 7-day isolation mean, that week is **2.059** — **overstated by +9.3%**. The next week is **1.887**, with the pool down 3.8% and confirmations up 5.0% | **Wrong about the level and wrong about the direction.** Both errors trace to the same source: the completion under-filled the denominator (−7.6%) and the n = 6 isolation mean missed the low Sunday (895). The gauge is **oscillating about ≈1.97**, not trending |
| Its horizon-0 mixture assumed a report dated Sun **2026-10-11** existed, with p = 0.90 | The feed carries **2026-10-11 = 9066 / 4381**, and UKHSA independently reports 9 066 for that date | **Confirmed, for a second consecutive week.** Sunday reports do get published. The 0.10 it placed on an earlier cut was reasonable but unnecessary |
| It raised death `w_slow` by +0.025 because the unresolvable **2026-10-07 → 10-09** block ran at 36.7 deaths/day against flanking +27 and +21, and a flag-level day inside it could not be excluded | The week's true death total is **233** (vs its completed 219.8, **+6.0%**) — so there *was* more death mass than it estimated, but **not lumped**: the largest testable day is Sun 10-11 at **+45**, ratio ≈1.5, below the detector; the detector still flags **0.0%** at 4 and 8 weeks. The block's cells were **never back-filled** | **Half right.** The direction (more deaths than estimated) was right; the mechanism (a lump) was not. The risk is retired as unrealised *in aggregate* while remaining permanently untestable |
| It judged the vintage step **clean** (0 restatements across 31 cells) and weakened the "live retrospective channel" brake accordingly | This week's step is also clean (**0 restatements across 34 cells and aggregates**) — **but 2026-10-03, which it recorded as "no row at all", has been back-filled** (8544 / 4114), with its week total unchanged at 487 / 224 | **Corroborated on restatements, contradicted on the channel.** The feed *does* revise retrospectively; what it revises is **resolution**, not counts. That is why the `w_slow` cut this week is 0.008 and not larger |
| Its §7 arithmetic implied a report-date step for the week ending 2026-10-18 of ≈**411 cases / 211 deaths** (its completed flow × r = 0.96) | Observed **486 / 221** | **Under-predicted by 15.5% / 4.5%.** Most of the case miss is the completion error compounding; r = 0.96 then pushed it further down. This is the main reason r rises to 0.99 |

**(b) What I changed because of it.**

* **I stopped using day-of-week completion, and when it returns I will refit the factors on a
  shorter window.** It cost nothing this run (the week is 7/7), but the diagnosis in §3.2 is the
  important part: the factors were estimated over eight weeks and the cadence inverted inside two.
  Any future partial week must be completed on a window short enough to track that.
* **I now treat any gauge computed over a partial week as biased, not merely noisy.** The 2.250 was
  not bad luck: an under-completed denominator inflates stock ÷ confirmations systematically, and an
  n = 6 isolation mean that drops the week's lightest day inflates the numerator too. Both errors
  point the same way. This run's gauge uses complete weeks at both ends, and the write-up now quotes
  the gauge's **level** alongside its direction so that one week's move cannot carry the argument
  alone.
* **I let the dispersion statistic drive `w_slow` again — but only after decomposing it.** Last week
  I refused to read a CV with n = 3. This week n = 7, and the honest reading is that the raw 0.245
  and the merged 0.060 are *both* true and say different things. Taking the raw figure at face value
  would have raised `w_slow`; taking the merged figure alone would have cut it much harder. The
  published 0.172 is the merged reading with the raw figure's residual risk left in the sd.
* **A risk that is retired without being resolved gets a partial, not a full, give-back.** The death
  block of 10-07 → 10-09 did not produce a lump, but its cells were never recovered, so it can never
  be tested. Death `w_slow` goes 0.415 → 0.392, not back to 0.390 or below.
* **The horizon-0 mixture is gone, not merely narrowed.** With `anchor_date` = `current_week_ending`
  the closing report is observed, so the model states a fact instead of a probability (§4.1).
* **I now record a back-fill as a distinct event type from a restatement.** The last two runs
  checked only for *changed* cells. The 2026-10-03 event is a cell that went from absent to present;
  it is evidence about the ingest channel, and it would have been invisible to the old check.

**(c) Other material differences vs 2026-10-13:**

| quantity | 2026-10-13 | 2026-10-20 | driver |
|---|---|---|---|
| anchor / staleness | 2026-10-10 / 3 d | **2026-10-18 / 2 d** | 8 new sitrep-days |
| cohort observability | 6/7 flow, 4/7 resolvable | **7/7 and 7/7** | `anchor_date` = `current_week_ending` |
| weekly flow, cases / deaths | 427.9 completed (actual **463**) / 219.8 (actual **233**) | **486 / 221**, no completion | the week is bounded |
| case CV (raw / detrended / merged), n | 0.016 / 0.005 / — , n=3 | **0.245 / 0.246 / 0.060**, n=7 | full power, and it decomposes |
| death CV (raw / detrended / merged), n | 0.176 / 0.019 / — , n=3 | **0.183 / 0.180 / 0.110**, n=7 | same |
| lumpy backfill measured | 0.0% at 4 and 8 wk; max *testable* ratio 1.024 / 1.000 plus an untestable block | **0.0% at 4 and 8 wk**; max ratio **1.426 / 1.323**, all days testable | detector at full power |
| isolation stock / confirmations | 1.733 → 2.250 (its estimate) | **2.059 (corrected) → 1.887** | completion bias removed; gauge fell |
| vintage step | 0 restatements / 31 cells | **0 restatements / 34 cells**, **plus one back-fill (10-03)** | new event type recorded |
| sitrep re-issues | 0 this week (log 5) | **0, second week running** (log 5, last 15 d ago) | — |
| parser state | recovered on N°148/149; mirror 4 d behind | **usable N°148 → N°157 (10 consecutive); mirror 2 d behind** | both sources healthy |
| publication coverage | 24/27 days | **26/28 days; cohort week 7/7** | 10-03 back-filled |
| external corroboration | ECDC at 10-06 and 10-10 — both exact | **ECDC at 10-14 and 10-17; UKHSA at 10-11 — all three exact** | three checks, one inside the week |
| health zones affected | 65 of 167, 7 provinces (ECDC, 12 Oct) | **66 of 178, 8 provinces** (ECDC, 19 Oct) | expansion ~1 zone/week; denominator also changed |
| r | 0.96 (0.83–1.11) | **0.99 (0.86–1.13)** | readings now complete-week-on-complete-week |
| cases w_slow / μ₁ | 0.180 / 7.9 | **0.172 / 7.6** | §4 |
| deaths w_slow / μ₁ | 0.415 / 5.6 | **0.392 / 5.4** | §4 |
| implied mean delay, cases / deaths | 10.8 / 11.8 d | **10.4 / 11.3 d** | deaths inside the 11.0–11.9 d band, cases 0.6 d under |
| horizon-0 cut | mixture, day 6/5 at 0.90/0.10 | **day 6, probability 1.00** | the closing sitrep is in the feed |
| w_never, cases / deaths | 0.455 / 0.291 | **0.455 / 0.290** (md5 `98940309…`) | essentially unchanged |
| cases `unreported_this_week` | 0.957 (90% 0.915–0.981) | **0.952 (90% 0.910–0.976)** | params/r/cut −0.005, imported −0.000 |
| deaths `unreported_this_week` | 0.926 (90% 0.849–0.969) | **0.917 (90% 0.837–0.962)** | params/r/cut −0.009, imported −0.000 |
| cases / deaths `still_+4` | 0.486 / 0.350 | **0.484 / 0.345** | this model's, on both |
| recoverable share, cases / deaths | 0.460 / 0.559 (83% / 77% within 2 wk) | **0.457 / 0.555 (84% / 79% within 2 wk)** | a faster pipeline, same permanent tail |
| draws / seed | 400k / 20261013 | 400k / **20261020** | — |

---

## 10. Main uncertainties

1. **Still no reference-time reporting triangle.** The only triangle this repository contains is
   indexed by data **vintage**, not by onset or death date, and its development factors on the two
   metrics that matter are exactly 1.000 because the counter is cumulative (§3.8). So it
   simultaneously establishes the structural assumption and proves that the report-date series
   carries **no direct information about occurrence-date completeness**. The delay PMF can be
   *constrained*, never *estimated*. This remains the single largest source of uncertainty and is
   why the 90% interval on DRC cases spans 0.910–0.976 even in the cleanest observation week this
   series has had.
2. **The raw and merged dispersion readings disagree, and only a judgement separates them.** Raw
   case CV 0.245 (2nd highest in the series) versus weekend-merged 0.060 (the lowest). I treated the
   Sat/Sun pair as a publication-timing redistribution because the pair sums to −1.3% of the week
   rate (§3.2), which is strong but not conclusive — a genuine Sunday backlog release whose size
   happened to match the Saturday shortfall would look identical in a report-date series. A reader
   who takes the raw CV at face value should raise `w_slow` back to ≈0.19 / ≈0.42, which adds about
   **+0.001 / +0.004** to the headlines (scaling §4.5a).
3. **The congestion gauge oscillates, and I have now been wrong about it in both directions.** The
   corrected path is 2.194 → 1.727 → 2.059 → 1.887 — a large swing in the quantity that drives μ₁
   and 59% of this week's case headline move. I read 2.250 as a trend last week and it was an
   artefact; I read 1.887 as de-congestion this week, and the honest alternative is that the whole
   sequence is one noisy series around ≈1.97 with no information in any single step. A reader who
   takes that view should hold μ₁ at 7.9 / 5.6, which adds **+0.003 / +0.004** to the headlines
   (§4.5a).
4. **The two days that were never recovered.** 2026-10-07 and 10-08 still carry no confirmed value,
   two weeks after the fact and after 2026-10-03 was successfully back-filled. The death block they
   conceal (+110 over three days) can now never be tested, so the death `w_slow` carries a floor
   that cannot be removed by future evidence — only by the risk ageing out of the relevant window.
5. **Dispersion is not the same as lateness.** A report-date variance statistic bounds the
   variability of the daily reporting process and is strictly silent on its mean. Everything
   `w_slow` does rests on batchiness in *publication*, which is only a proxy for batchiness in
   *ascertainment*.
6. **Most of `still_+4` is another model's number** — ~0.45 of the case cohort and ~0.28 of the
   death cohort (§4.2, §8). It barely moved this week, which is why every published change is
   attributable here; but the level is not this file's to defend. The import is same-date and
   same-anchor so there is no staleness caveat, yet the two estimates were produced concurrently and
   neither saw the other's output; if that file is revised after this run, this file's `still_+4`
   should be read as conditional on the version named by md5 in §4.2.
7. **The closing day is single-sourced.** 2026-10-17 and 2026-10-18 rest on the direct INSP parser
   alone (the GitHub mirror stops at 10-16). ECDC corroborates 10-17 **exactly**, but **nothing
   external corroborates 2026-10-18 (9552 / 4602) at this cutoff** — and that row supplies the +97
   Sunday increment on which §3.2's whole redistribution argument turns. The parser has produced ten
   consecutive usable reports and the values are monotone and plausible, but a parser that recovered
   mid-month could regress, and the one source disagreement this month (9066 vs 9065) sits on the
   other Sunday.
8. **The implied-count CFR cross-check is the weakest it has been** (0.350 vs the 0.390 benchmark,
   −10.3%). It is a near-rescaling of the week's d:c dip to 0.455 rather than an independent signal,
   but it is a reminder that §7's levels are far softer than the CSV's fractions.
9. **What the permitted evidence does not let me assess at all.**
   (i) **Onset-to-report gaps directly** — there is no line list and no onset-date series anywhere in
   the repository, so the whole delay *shape* is literature-constrained rather than measured.
   (ii) **Sub-national heterogeneity** — WHO states plainly that "the aggregate national trend
   conceals substantial variation … across affected provinces and health zones", and the newly
   affected peripheral zones (now 66, in an eighth province) almost certainly have much longer
   delays than Ituri or North Kivu, but the repository holds only national aggregates, so this file
   forecasts a single national mixture and cannot decompose it. The ECDC denominator change
   (167 → 178 health zones) is a scope change I can record but not interpret.
   (iii) **Testing scale-up** — `national_suspected_cases_under_investigation`, the only gauge of
   testing volume, has been dead for **74 days**, so the confounder that would both accelerate
   catch-up *and* surface older backlog is entirely unobservable. It bears directly on §10.3: a
   testing expansion would raise the isolation stock *and* the confirmation count together, and I
   cannot test which part of the 1.887 is that.
   (iv) **What the one re-issue changed** — the repository logs that N°140 was superseded but not
   what either version said.
   (v) **Why 10-07 / 10-08 failed to parse while 10-03 was recovered** — the metadata records the
   degenerate 4 / 2 values but not the cause, so I cannot say whether the remaining gap is
   recoverable.

---

## 11. Self-check

Run: `/usr/bin/python3.13 reasoning/code/late_reporting_selfcheck_2026-10-20.py` — **20/20 checks
pass** (exit 0).

* header byte-identical to the required schema; **18 data rows**; `country` = DRC only;
  `forecast_date` = 2026-10-20 on every row
* `anchor_date` = **2026-10-18** and `current_week_ending` = **2026-10-18** re-derived from
  `data/processed/DRC_numerical_data_daily.csv`, not taken from the CSV, and matched against it
* `horizon_week_ending` = `current_week_ending` + 7k on every row, and the +1..+4 values are the four
  Sundays strictly after forecast_date (2026-10-25 / 11-01 / 11-08 / 11-15); the 2 × (1 + 4 + 4) grid
  is exactly complete
* every fraction ∈ [0, 1] and printed to exactly 3 dp
* `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all 18 rows
* `still_unreported` non-increasing in k, and ≤ `unreported_this_week`, **at every one of the 19
  quantile levels** (guaranteed pathwise by construction, verified numerically)
* median coherence: |Σ late(+1..+4) + still_+4 − unreported| = **0.011** (cases) / **0.017**
  (deaths), and the worst per-horizon `still_+k = unreported − Σ_{j≤k} late_+j` gap is **0.011** /
  **0.017** — within the 0.025 tolerance, with the exact arithmetic of the gap given in §4.3
* every current-outbreak figure traces to `data/processed/` or `forecasts/`; every web input is
  cited with a URL and a retrieval or publication date in §1.2–1.3, and every one was published at
  or before the 2026-10-20T01:00Z cutoff
