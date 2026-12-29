# Reporting-delay / backfill nowcast — 2026 Bundibugyo EVD outbreak (DRC)

**forecast_date:** 2026-12-29
**information cutoff:** 2026-12-29T01:14Z
**current_week_ending:** 2026-12-27 (the latest Sunday on or before forecast_date; cohort week Mon 2026-12-21 → Sun 2026-12-27 — **the Christmas week**)
**anchor_date:** 2026-12-25 — a **Friday, Christmas Day** — cumulative confirmed **14 001 cases / 7 066 deaths** (INSP sitrep N°225)
**Output CSV:** `forecasts/future_underreporting/2026-12-29_full.csv` — **18 rows, DRC only** (md5 `1d3bfe6e905db5da4f16d7c6221db81f`)
**Code:** `reasoning/code/late_reporting_evidence_2026-12-29.py` (measures only, sets no parameter) · `reasoning/code/late_reporting_nowcast_2026-12-29.py` (**produces every CSV value**) · `reasoning/code/late_reporting_selfcheck_2026-12-29.py` (**1464 checks, 0 failures**). Machine-readable outputs: `reasoning/code/_late_evidence_2026-12-29.json`, `reasoning/code/_late_params_2026-12-29.json`. Interpreter `/usr/bin/python3` (3.13.18) with numpy 2.5.3 / scipy 1.18.1.
**Prior run:** `forecasts/future_underreporting/2026-12-22_full.csv` / `reasoning/2026-12-22_future-underreporting-full.md` — scored in §9 and used as a prior, not copied. No `prior_forecasts/` mount was provided, so the in-repo prior round was read directly.

> **What this is.** A nowcast of *recoverable* reporting delay for the **most recent reporting
> week's occurrence cohort**: of the cases (by symptom-onset date) and deaths (by date of death)
> occurring in **2026-12-21 → 2026-12-27** *that will eventually be reported as confirmed*, what
> fraction was **not** reported by the end of that week, and how that missing mass arrives as
> **late reports** over the four following weeks. It is **not** a four-week count forecast, and it
> **excludes** never-reported cases and deaths — those are the separate underreporting task.

---

## Headline — the first observed horizon-0 cut, the first in-repo holiday test, and a d:c anomaly that has come back

**1. For the first time in this series the horizon-0 data cut is observed, not bet on.** The report
closing the cohort week — sitrep **N°227 dated Sunday 2026-12-27** — is in the repository: the
metadata records its post URL, its PDF and its parsed values (59 cases / 26 deaths). Every previous
run had to put a probability on that report existing. `P_CUT` is therefore **{6: 1.0}**, not
{6: 0.98, 5: 0.02}, and the largest single exposure in every previous write-up is gone (§4.4).

**2. The cohort week is 7/7 covered.** Mon–Fri comes from the cumulative series by differencing to
the anchor (**292 cases / 187 deaths**); **both** weekend days come from the second route (N°226 =
47/34, N°227 = 59/26). The week totals **398 cases / 247 deaths**. No day is completed by a
day-of-week factor — the first time that has been true in this series (§3.1, §4.6).

**3. The cohort week contains Christmas, so the feed can finally be asked what a major holiday does
to it.** Against day-of-week expectation inside its own week: 24 Dec **+24.1 %** cases / **+33.7 %**
deaths, 25 Dec **+2.8 % / +43.8 %**, 26 Dec **−12.2 % / −4.7 %**, 27 Dec **−0.6 % / −28.6 %**. Mean
over the four days: cases **+3.5 %**, deaths **+11.1 %**. **There is no net holiday deficit in the
reported daily counts** — a bulge on the 24th/25th and a dip on the 26th/27th, i.e. the holiday
*redistributes* reported counts inside the week rather than losing them (§3.11).

**4. But one holiday report is visibly abbreviated.** N°226 of 26 December carries **three of the
four live indicators** — the recovered-cases column is absent entirely — and a suspect-pool value of
**229** against a 42-day range of 846–2208. The quantity this model needs is not the count printed
on a day but how far back that day's figures *reach*; the only visible evidence about reach points
one way. That is the whole warrant for a small, explicitly-priced **cohort-week holiday term**
(§4.5), and it is the **entire week-on-week move in the headline** (§4.9).

**5. The deaths-to-cases anomaly is back, and it is split between the metrics this time.** The
cohort week's d:c is **0.621** against a previous-four-complete-weeks mean of **0.5742** — an
anomaly of **+18.4 deaths**, equivalently **−32.1 cases**, i.e. **7.47 %** either way. The
2026-12-22 run unwound the last of its d:c increment on a measured excess of −5.1; one week later
the excess is +18.4, so that unwind was a week early (§9). Unlike the 2026-12-08 episode, the
excess movement this time is on the **case** side (cases 12.7 % below their four-week mean against
deaths 5.6 %), so **55 %** of it is priced as case under-ascertainment and 45 % as death
retro-attribution (§4.2c).

**6. The contact-follow-up fall that bought +0.011 last week has reversed.** ECDC: 85.1 % (26 Nov)
→ 81.2 % (3 Dec) → 81.6 % (10 Dec) → 74.4 % (17 Dec) → **78.6 % (23 Dec)**. The 2026-12-22 run
discounted that fall by `CFU_CREDIBILITY = 0.60` on the explicit ground that "the series bounces;
one week's fall can reverse". It reversed. The same rule, same baseline, same two discounts now
gives **+0.004** instead of +0.011 (§4.2b).

**7. The congestion gauge reads 0.786 — the lowest of the series — and the floor binds.** The
suspect pool fell from a Mon–Fri mean of 1110.6 to **889.6** (−19.9 %) while the Mon–Fri
confirmation flow *rose* (288 → 292, +1.4 %). A 21 % speed-up in the pipeline is one reading; a
**narrower alert net** is the other, and everything available points at the second (§4.1).

**8. Net effect: cases 0.925 → 0.933, deaths 0.909 → 0.919.** On a common RNG stream, re-running
with *all* the 2026-12-22 parameters gives 0.9246 / 0.9093 — so the whole move is the new
cohort-week Christmas term; `w_slow` and μ₁ are worth ±0.0001 and the observed cut is worth
−0.0006 / −0.0008 (§4.9).

---

## 1. Sources

### 1.1 Current-outbreak data — repository only

Every current-outbreak figure in this file traces to a file under `data/processed/` or
`forecasts/`. No current-outbreak count was taken from the web; the ECDC figures in §1.3 are
**corroborations** of the in-repo series, never inputs.

| File | What is used |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` (md5 `8d179eeae79d406deffbe56e24a7cd24`) | DRC daily cumulative confirmed cases / deaths / recovered / suspects-in-isolation, **2026-05-14 → 2026-12-27 (219 rows**, 8 more than the 2026-12-22 run). The cohort week is bounded on the left by **2026-12-20 (cases 13 709, deaths 6 879)** and runs to the anchor **2026-12-25 = 14 001 / 7 066**, i.e. **5 of 7 days of flow** by differencing, all clean single-day increments. The **2026-12-26 and 2026-12-27 rows exist** but their confirmed columns are **blank** (12-26 carries only pool 229; 12-27 carries recovered 3 963 and pool 900). **The 2026-12-19 blank that the 2026-12-22 run had to work around has been back-filled** to 13 637 / 6 843 (§9). 2026-11-02 is still absent, as are confirmed values at 2026-10-07 / 10-08 |
| `data/processed/DRC_numerical_data_daily_metadata.json` (md5 `5de2635465ae44a2e89ad1336a2a91b1`) | `github` block: the mirror reaches **2026-12-25** on all four live columns (14 001 / 7 066 / 3 945 / 846) — level with the anchor; the 2026-12-26 and 2026-12-27 recovered and pool values in the CSV come from the fallback blocks, not the mirror. **`insp_fallback`: date 2026-12-27, sitrep N°227**, `https://insp.cd/sitrep-n227-mve-bdbv-27-12-2026/`, pdf `…/SitRep_N227_27-12-2026_VF.pdf`, parsed values **cases 59 / deaths 26** — the **second-route Sunday**, and the proof that the horizon-0 closing report exists. `insp_gap_fallbacks`: **23 → 24**, the new entry being **2026-12-26, sitrep N°226** (`…/SitRep_N226_26-12-2026_VF-1.pdf`, cases 47 / deaths 34, pool 229, **`missing_columns` includes `national_cumulative_recovered_cases`**) — the second-route Saturday and the abbreviated report of §4.5. `github_parser_conflicts`: **24 → 31**, seven new (2026-12-19 … 2026-12-25), all the same N°206 layout change. `national_cumulative_suspected_cases` / `…_under_investigation` still stop at **2026-08-04 / 2026-08-05** |
| `data/processed/outdated_INSP_reports.csv` | Log of superseded INSP sitreps. **Still 5 entries — no new one, for a twelfth consecutive week.** Most recent remains report_date 2026-10-01, N°140, i.e. **85 days** before the anchor |
| `forecasts/underreporting/2026-12-22_full.csv` (md5 `a15f0a31799277a8e533f23a34c2afce`) | The sibling permanent-undercount estimator's most recent output at run time (the 2026-12-29 file did not yet exist; the code prefers it and falls back). **Used only for the legacy-basis reconciliation (§5) and one context line in §7; it enters no published value.** DRC `underreporting_rate` medians **0.458** (cases), **0.287** (deaths), anchor 2026-12-18, 7 days behind this anchor |
| `forecasts/future_underreporting/2026-12-22_full.csv`, `reasoning/2026-12-22_future-underreporting-full.md`, `reasoning/code/_late_params_2026-12-22.json` | The prior round. Its documented cells and aggregates are the earlier **vintage** for the revision check (§3.9); its completion arithmetic, its second-route Saturday, its Sunday factor, its horizon-0 bet, its CFU increment, its d:c unwind and its floor call are all scored in §9 |

Uganda is out of scope: the deliverable is **DRC only**.

**Data quality.** Across all 219 rows: **0 monotonicity violations** on cumulative cases, deaths and
recoveries. Row coverage over the 42 days before the cohort Sunday is **42 of 42**; coverage
*carrying confirmed values* is **40 of 42**, the two blanks being 2026-12-26 and 2026-12-27. Feed
staleness at forecast_date is **4 days**, the same as the previous run.

**Weekly totals are differences of cumulative values at the week boundaries**, never sums of daily
increments, so interior gaps cost resolution, never mass. Where the CSV stops short, the week is
completed with the **second route** (§3.2), never with a modelled factor.

### 1.2 Method and delay-shape literature (web, public, non-actionable)

Carried from earlier runs in this series; nothing newer at this cutoff bears on the parameters.

* **McGough SF, Johansson MA, Lipsitch M, Menzies NA (2020).** *Nowcasting by Bayesian Smoothing.*
  **PLoS Comput Biol** 16(4):e1007735 — the delay-probability vector β_d over a reporting triangle,
  with occurred-but-not-yet-reported estimated as N_t = Σ_d n_{t,d}. **This is the structure in §4**,
  with β_d supplied from literature + in-repo calibration rather than learned from a reference-time
  triangle (§10.7).
* **Tariq A, Yan P, Bleichrodt A, Chowell G (2025).** *Nowcast-It: A Practical Toolbox for Real-Time
  Adjustment of Reporting Delays in Epidemic Surveillance.* **Viruses** 17(12):1598,
  doi:10.3390/v17121598 — "real-time reports of current disease burden often substantially
  underestimate the number of cases"; on **weekly Ebola data from the DRC** it selected a
  **7-week** delay window. The published warrant for carrying mass out to +5 weeks and beyond.
* **Johnson KE, Tang ML, Tyszka E, et al.** *Baseline nowcasting methods for handling delays in
  epidemiological data.* **Wellcome Open Res** 10:614 (v2, 2026), doi:10.12688/wellcomeopenres.25027.2
  — right-truncation of primary events "can create a misleading impression of declining trends in
  recent data". The direct application this week is the week-level d:c argument of §4.2c: the case
  count fell 7.7 % while the death count rose 1.2 %.
* **Charniga K, Park SW, Akhmetzhanov AR, et al. (2024).** *Best practices for estimating and
  reporting epidemiological delay distributions.* arXiv:2405.08841 — the reason the within-week
  growth `r` is carried explicitly rather than folded into the delay.
* **Beesley LJ, Osthus D, Del Valle SY (2022).** *Addressing delayed case reporting in infectious
  disease forecast modeling.* **PLoS Comput Biol** 18:e1010115 — its counsel against chasing short
  runs of movement in an indirectly identified parameter is why the Little's-law weight is still
  0.40, why the trailing-edge test stays retired (§3.4), and why the weekend rule was only re-based
  once its documented three-strike trigger fired (§4.6).

**Magnitude benchmarks for a mature DRC EVD response** (carried, unchanged):

| Source | Verbatim estimate |
|---|---|
| Akhmetzhanov et al. (2019), **Epidemics** 27:123–131 | "The mean reporting delay was estimated at **11.6 days (95 % CI 11.3, 11.9)**" |
| Tariq et al. (2019), **Epidemics** 26:128–133 | mean delay fell to **3.3 weeks (95 % CI 2.7–4.2)** by Sept 2018; attacks on health workers "hindered epidemiological surveillance activities, leading to substantial reporting delays" |
| Mizumoto et al. (2019), **Euro Surveill** 24(42):1900588 | **11.02 d (CI 10.28–11.8)**, September 2019 |

Those three agree at **11.0 / 11.6 / 11.9 d**. All derive from **weekly** WHO sitreps and so carry
aggregation lag that INSP's **daily** publication does not. This run: **11.50 d (cases) / 12.97 d
(deaths)** at central parameters (Monte-Carlo medians 11.47 / 12.79), against 11.49 / 12.97 last
run. The case figure sits just inside the benchmark band; the death figure sits above it, which is
the intended consequence of the death `w_slow` of 0.484 (§4.2).

### 1.3 Public qualitative context on this outbreak (web) — no figures taken as inputs

* **ECDC, dated update 23 December 2026** —
  <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-23> (retrieved
  2026-12-29). Data as of 22 December; case and death data **up to 21 December**: DRC has reported
  **13 759 confirmed cases, including 6 917 related deaths**. That **matches the repository
  exactly** at 2026-12-21 (13 759 / 6 917) — i.e. **cohort day 1**. Eight provinces (Ituri,
  Nord-Kivu, Sud-Kivu, Tshopo, Haut-Uélé, Bas-Uélé, Sud Ubangi, Nord Ubangi); **69 of 178 health
  zones**, unchanged. **Contact follow-up 78.6 %** of identified case contacts in the affected
  provinces — **up** from 74.4 % on 17 December, but still below 81.6 % (10 Dec), 81.2 % (3 Dec)
  and 85.1 % (26 Nov). Data are "**under continuous review and harmonisation**"; the "gaps in
  epidemiological information and limited contact follow-up" mean the outbreak is likely **larger
  than currently reported** in cases and affected areas. **This page is the source of the one
  parameter revision this week** (§4.2b) and of nothing else.
* **ECDC index of dated updates** —
  <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026> (retrieved 2026-12-29). The
  most recent dated update is **23 December**; data behind it stop at 21 December, so the
  independent feed corroborates **cohort day 1 only** — days 2–7 have no independent confirmation at
  this cutoff. The page states the **next update is 7 January 2027**: ECDC has skipped its
  30 December slot. That is ECDC's own cadence, not INSP's — INSP has published every day through
  the cohort week — and it is treated as **weak corroboration only** of an end-of-year slowdown in
  the international reporting layer (§4.5).
* **ECDC, dated update 17 December 2026** —
  <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-17> (re-checked
  2026-12-29): **contact follow-up 74.4 %**; 13 392 / 6 710 with data to 15 December. This is the
  value the 2026-12-22 run priced; it supplies the comparison point for the unwind in §4.2b.
* **News On AIR (India), 26 December 2026** —
  <https://newsonair.gov.in/ebola-outbreak-death-toll-in-dr-congo-crosses-7000/> (retrieved
  2026-12-29). At the population-health level: the DRC Health Ministry's toll has crossed 7 000;
  the article quotes **13 946 confirmed cases and 7 021 deaths**, and reports continued difficulty
  for health operations because of "security challenges in the region" and the WHO
  Director-General's call for a pause in hostilities. The pair 13 946 / 7 021 is **exactly the
  repository's 2026-12-24 row**, published on 26 December — a two-day press lag, not a
  disagreement. **Not used as an input.**
* **Al Jazeera, 18 December 2026** (carried from the 2026-12-22 run) —
  <https://www.aljazeera.com/news/2026/12/18/who-chief-urges-end-to-conflict-complicating-congos-bid-to-beat-ebola>
  (re-checked 2026-12-29). Four of the eight affected provinces in violence; **more than 130 attacks
  on health facilities since May**; MSF's Ebola treatment centre in Beni hit by two arson attacks on
  17 December; at least **34 000 people displaced in November**; an **IRC survey of 334 households
  across five Beni areas found ~44.7 % had delayed or avoided seeking medical care**. This remains
  the foundation of the carried access increment.
* **Al Jazeera, 11 December 2026** (carried) —
  <https://www.aljazeera.com/news/2026/12/11/dr-congo-ebola-cases-top-13000-as-insecurity-plagues-affected-areas>
  (re-checked 2026-12-29): fighting in Ituri cut **seven health zones** off from humanitarian aid for
  about two weeks, during which health workers could not monitor ~1 000 contacts or carry out safe
  burials; North Kivu now accounts for more than half of new cases. **Nothing at this cutoff reports
  those zones reconnected**, which is what the access increment needs to be *held* rather than
  unwound (§4.2a).
* **Low-confidence context, used nowhere as a parameter.** Search-result summaries (pages **not
  opened**, figures **not re-verified**) report: WHO's statement that security has "dramatically
  deteriorated" since November across North Kivu, Ituri and Haut-Uélé, where >95 % of new cases
  arise; that only **two of 20 health facilities in Nizi (Ituri)** remain operating and >30 WHO
  responders were relocated or evacuated; that Africa CDC put the share of estimated contacts
  identified and listed at **27 %**; and that Kenya was declared Ebola-free on 23 December. None
  moves a parameter.

**Agreement check.** ECDC's 23 December update reproduces the repository's cumulative pair
**exactly** at 2026-12-21. The press figure of 13 946 / 7 021 reproduces it exactly at 2026-12-24.
**No disagreement with the series was found anywhere this week.** The only numeric discrepancy
visible in the repository is internal and is recorded in §3.2.

---

## 2. Frame

* **Country.** **DRC only.** Eight provinces, **69 of 178 health zones** (ECDC, 23 Dec 2026).
* **forecast_date** = **2026-12-29** (a Tuesday); information cutoff **2026-12-29T01:14Z**.
* **anchor_date** = **2026-12-25**, the latest date on or before the cutoff on which the DRC series
  reports a cumulative confirmed value. **anchor** = cases **14 001**, deaths **7 066** (same row,
  INSP N°225). The feed is **4 days** stale at forecast_date. The 2026-12-26 and 2026-12-27 rows
  carry pool / recovered values but **no confirmed counts**, so neither can be the anchor — verified
  in the self-check directly against the CSV. The anchor is **Christmas Day**; nothing in the rule
  treats that specially, and §3.11 shows the day's reported counts were not depressed.
* **current_week_ending** = **2026-12-27**, by the task's definition: *the latest Sunday on or
  before `forecast_date`*. forecast_date is Tuesday 2026-12-29, so that Sunday is 2026-12-27. **The
  anchor does not enter this choice**, and the spec explicitly allows the week to extend past
  `anchor_date`. The week is **not** rolled back to 2026-12-20: (a) the task defines
  `current_week_ending` from `forecast_date`; (b) `horizon_week_ending` must equal
  `current_week_ending + 7k`; (c) rolling back would re-forecast a cohort already published last
  round. The self-check re-derives 2026-12-27 from the calendar.
* **The cohort** is cases with symptom onset, and deaths with date of death, in
  **Mon 2026-12-21 → Sun 2026-12-27**, restricted to those that will eventually be reported as
  confirmed.
* **Observability.** The cumulative counter spans Sun 2026-12-20 → Fri 2026-12-25, so **5 of 7 days
  of flow** are observed by differencing (**292 cases / 187 deaths**), every one a clean single-day
  increment. The cohort **Saturday and Sunday are observed by the second route** (§3.2: 47/34 and
  59/26). The week is therefore **7/7 covered**, and — for the first time in this series — the
  **horizon-0 cut is observed rather than bet on** (§4.4) and the **implied-count block needs no
  completion at all** (§4.6, §7). *The published fractions never depended on the completion.*
* **Horizon 0** is the last sitrep published *within* the cohort week: **N°227, dated Sunday
  2026-12-27**, which exists. The cut is day 6 with certainty; what remains uncertain is INSP's
  *internal* data cut inside that report (`L ~ U(0.5, 2.0) d`) and the holiday term of §4.5.
* **Occurrence definition.** Cases = date of symptom onset; deaths = date of death. This is what
  makes horizon 0 large: a case with onset on Sun 2026-12-27 has essentially no chance of appearing
  in a report dated 2026-12-27.
* **Horizons.** +1 = **2027-01-03**, +2 = **2027-01-10**, +3 = **2027-01-17**, +4 = **2027-01-24** —
  verified in code as `current_week_ending` + 7k. **+1 contains New Year's Day** (Friday
  2027-01-01); +2, +3 and +4 contain no holiday.

---

## 3. Evidence

All of §3 is produced by `reasoning/code/late_reporting_evidence_2026-12-29.py`, which sets no
parameter and writes `reasoning/code/_late_evidence_2026-12-29.json`.

### 3.1 Weekly report-date totals (differences of cumulative values)

| week ending | cases | deaths | d:c | mean pool | gauge = pool ÷ cases |
|---|---|---|---|---|---|
| 2026-10-25 | 508 | 285 | 0.561 | 1052.8 | 2.073 |
| 2026-11-01 | 472 | 239 | 0.506 | 1004.4 | 2.128 |
| 2026-11-08 | 458 | 228 | 0.498 | 1015.7 | 2.218 |
| 2026-11-15 | 442 | 239 | 0.541 | 1323.3 | 2.994 |
| 2026-11-22 | 454 | 239 | 0.526 | 1950.7 | 4.297 |
| 2026-11-29 | 480 | 250 | 0.521 | 1180.0 | 2.458 |
| 2026-12-06 | 474 | 302 | 0.637 | 1116.4 | 2.355 |
| 2026-12-13 | 438 | 251 | 0.573 | 1069.7 | 2.442 |
| **2026-12-20** | **431** | **244** | **0.566** | 1058.3 | 2.455 |
| **2026-12-27 (cohort, dual route)** | **398** | **247** | **0.621** | 891.3† | 2.239 |

† pool mean over the six cohort days with a usable value; 2026-12-26 (229) is excluded as an
outlier (§3.6).

The week ending 2026-12-20 is the 2026-12-22 run's cohort week and is now **complete in the CSV**
at **431 / 244** — it was 5/7 then, completed to 420.8 / 239.6 (§9).

**Like-for-like blocks.** The cohort week is 5/7 in the CSV and 7/7 with the second route, so both
views are shown:

| | 11-22 | 11-29 | 12-06 | 12-13 | 12-20 | **12-27 (cohort)** |
|---|---|---|---|---|---|---|
| Mon–Fri cases | 330 | 368 | 302 | 318 | 288 | **292** (+1.4 % on last week, −8.5 % vs the previous four blocks' mean 319.0) |
| Mon–Fri deaths | 182 | 193 | 207 | 191 | 165 | **187** (+13.3 % on last week, −1.1 % vs their mean 189.0) |
| Mon–Fri d:c | 0.552 | 0.524 | 0.685 | 0.601 | 0.573 | **0.640** |
| full-week cases | 454 | 480 | 474 | 438 | 431 | **398**† (−7.7 % on last week, −12.7 % vs the previous four weeks' mean 455.75) |
| full-week deaths | 239 | 250 | 302 | 251 | 244 | **247**† (+1.2 % on last week, −5.6 % vs their mean 261.75) |
| full-week d:c | 0.526 | 0.521 | 0.637 | 0.573 | 0.566 | **0.621**† |

† includes the **second-route weekend** (47/34 + 59/26).

**Cohort-week daily increments** (Mon 2026-12-21 → Sun 2026-12-27):

| date | dow | cases | deaths | pool | recovered | sitrep | route |
|---|---|---|---|---|---|---|---|
| 2026-12-21 | Mon | +50 | +38 | 890 | 3885 | N°221 | CSV |
| 2026-12-22 | Tue | +69 | +38 | 929 | 3908 | N°222 | CSV |
| 2026-12-23 | Wed | +47 | +19 | 909 | 3921 | N°223 | CSV |
| 2026-12-24 | Thu | +71 | +47 | 874 | 3937 | N°224 | CSV |
| **2026-12-25** | **Fri (anchor, Christmas)** | **+55** | **+45** | 846 | 3945 | N°225 | CSV |
| 2026-12-26 | Sat (Boxing Day) | **+47** | **+34** | **229**‡ | — ‡ | N°226 | second route |
| **2026-12-27** | **Sun (= current_week_ending)** | **+59** | **+26** | 900 | 3963 | **N°227** | second route |

‡ the abbreviated report of §4.5.

### 3.2 The second route, and the one visible restatement

`github_parser_conflicts` went **24 → 31**: one new entry for each day 2026-12-19 … 2026-12-25.
Every one has the shape first documented on 2026-12-15 — since N°206 the grid cell the parser reads
carries the **day's new count** rather than the cumulative total. The evidence script reconciles
every day at or after that layout change (2026-12-06) against the mirror's own daily increment:

| | result |
|---|---|
| days where both routes exist (2026-12-06 … 2026-12-25) | **20** |
| exact match on **both** metrics | **18** |
| total residual | **+1 case, +5 deaths** on parser sums of **1242 / 729** = **+0.08 % / +0.69 %** |

The two mismatches:

| date | sitrep | parser "new today" | mirror's daily increment | residual |
|---|---|---|---|---|
| 2026-12-13 | N°213 | 67 / 36 | 68 / 37 | +1 / +1 (carried from last week) |
| **2026-12-24** | **N°224** | **71 / 43** | **71 / 47** | **0 / +4 ← new** |

**The 2026-12-24 entry is a directly observed retrospective death addition.** On that day the
cumulative death total rose by **four more** than the same sitrep's "new today" cell reported, with
the case cell exact. It is the only same-instrument restatement of any size visible anywhere in the
series, it is **on the death side**, and it is the mechanism this task estimates seen directly
rather than inferred. It is worth **1.6 % of the cohort week's deaths**. Two cautions: it is a
*report-date* quantity on both sides, so it does not by itself measure occurrence-date backfill; and
this window only catches restatements that land between the "new today" cell and the cumulative
total of the *same* report, so +0.69 % is a **lower bound**, not an estimate. It is used in §4.2c as
**corroboration** of the direction of the death-side split, not as a separate increment.

**The second-route weekend.** `insp_gap_fallbacks` records **2026-12-26, sitrep N°226**
(`https://insp.cd/sitrep-n226-mve-bdbv-26-12-2026/`, `…/SitRep_N226_26-12-2026_VF-1.pdf`) with
cases **47**, deaths **34**, pool **229**, and `missing_columns` including
`national_cumulative_recovered_cases`. `insp_fallback` records **2026-12-27, sitrep N°227**
(`…/SitRep_N227_27-12-2026_VF.pdf`) with cases **59**, deaths **26**, recovered 3 963, pool 900.
Given the 18-of-20 exact-match record above — and the exact resolution of last week's second-route
Saturday (§9) — both are treated as those days' reported increments and labelled second-route
everywhere they are used. They enter the trend views, the full-week totals, the gauge and the
implied-count block. They do **not** enter any published fraction except through `r`, which is drawn
over a wide band in any case (§4.3, §4.7).

### 3.3 Day-of-week factors

Estimated as *daily increment ÷ that week's mean daily flow*, median over the **ten complete weeks**
before the cohort week that are fully observed in the CSV (2026-10-04, 10-18, 10-25, 11-01, 11-15,
11-22, 11-29, 12-06, 12-13, 12-20; weeks spanning the 10-07/10-08 and 11-02 gaps are excluded):

| | Mon | Tue | Wed | Thu | Fri | Sat | Sun |
|---|---|---|---|---|---|---|---|
| cases, all 10 | 1.055 | 0.943 | 1.012 | 1.006 | 0.941 | 0.942 | 1.044 |
| cases, excl. 11-22 | 1.006 | 0.923 | 0.992 | 1.023 | 0.949 | 0.950 | 1.087 |
| deaths, all 10 | 0.973 | 0.960 | 1.091 | 0.996 | 0.887 | 1.011 | 1.032 |
| deaths, excl. 11-22 | 0.967 | 0.937 | 1.092 | 0.996 | 0.937 | 0.997 | 1.033 |

There is still **no weekend deficit at all** — Saturday ≈ 0.94 (cases) / 1.01 (deaths), Sunday ≈ 1.04
/ 1.03. INSP has published on every weekend day of the series. That is the main in-repo reason both
holiday terms (§4.5) are kept small. (These factors differ in detail from the 2026-12-22 write-up's, which used the eight complete weeks
ending 2026-10-18 … 2026-12-13; this run's requirement — all seven daily increments present in the
CSV — admits the same eight **plus** 2026-10-04 and the now-complete 2026-12-20, n = 10. The weeks
spanning the 2026-10-07/08 and 2026-11-02 gaps are excluded by both. The Christmas test of §3.11 was
re-run against the older factors and its conclusions are unchanged — Christmas Day +9.8 % instead of
+2.8 % on cases, Boxing Day −12.1 % instead of −12.2 %.)

### 3.4 Dispersion and the trailing edge — the test stays retired

Mon–Fri dispersion (five single days, like-for-like):

| week ending | cases | CV | deaths | CV |
|---|---|---|---|---|
| 2026-11-22 | 72, 109, 67, 43, 39 | 0.380 | 37, 48, 37, 37, 23 | 0.218 |
| 2026-11-29 | 69, 66, 68, 87, 78 | 0.107 | 35, 37, 39, 35, 47 | 0.115 |
| 2026-12-06 | 60, 58, 66, 67, 51 | 0.096 | 40, 40, 47, 49, 31 | 0.153 |
| 2026-12-13 | 48, 68, 81, 68, 53 | 0.186 | 32, 29, 50, 50, 30 | 0.253 |
| 2026-12-20 | 68, 46, 53, 48, 73 | 0.189 | 43, 32, 31, 26, 33 | 0.168 |
| **2026-12-27** | 50, 69, 47, 71, 55 | **0.168** | 38, 38, 19, 47, 45 | **0.264** |

Case CV falls (0.189 → 0.168); **death CV rises sharply, 0.168 → 0.264**, the highest of the six —
driven by Wed 12-23 (+19, the lowest death day since October) against Thu/Fri (+47, +45). Death-side
irregularity has returned, one week after it had gone.

**Trailing edge** of the cohort week against its own day-of-week expectation (the implied per-day
mean is taken from the observed Mon–Fri block, so the second-route days cannot contaminate it):

| metric | implied day mean | **Fri 12-25 (anchor)** | **Sat 12-26** | **Sun 12-27** |
|---|---|---|---|---|
| cases | 58.91/d | exp 55.4, obs 55 → **−0.8 %** | exp 55.5, obs 47 → **−15.3 %** | exp 61.5, obs 59 → **−4.1 %** |
| deaths | 38.11/d | exp 33.8, obs 45 → **+33.1 %** | exp 38.5, obs 34 → **−11.8 %** | exp 39.3, obs 26 → **−33.9 %** |

**The reading is mixed again.** Anchor-day readings over four runs: +33.4 %/+31.2 % (12-08),
−21.1 %/−40.3 % (12-15), +43.5 %/+13.3 % (12-22), **−0.8 %/+33.1 % (12-29)**. The 2026-12-22 run
retired this test as a parameter driver, pricing a reading only if it persists two consecutive weeks
in the same direction. It has not. **The weekend deficit visible in the last two rows is therefore
reported but NOT priced** — importantly, it is *not* the warrant for the cohort-week holiday term,
which rests instead on the abbreviated N°226 report (§4.5).

### 3.5 Lumpy-backfill detector (ratio ≥ 2.0× trailing-7-day median **and** excess ≥ 30)

| metric | 4-week window | 8-week window | largest day in the 4-week window | cohort week's largest day |
|---|---|---|---|---|
| cases | 0 / 1635 = **0.00 %** | 0 / 3333 = **0.00 %** | Sat 2026-12-05 **+90** vs trailing median 60 → ratio **1.500** (fail), excess **+30** (pass) → **no flag** | Thu 2026-12-24 **+71** vs trailing median 69 → ratio 1.029 (fail), excess +2 (fail) |
| deaths | 0 / 984 = **0.00 %** | 0 / 1868 = **0.00 %** | Sun 2026-12-06 **+52** vs median 40 → ratio 1.300 (fail), excess +12 (fail) → **no flag** | Thu 2026-12-24 **+47** vs median 36 → ratio 1.306 (fail), excess +11 (fail) |

Clean on both legs for a third consecutive week; the nearest any day comes to a flag is 2026-12-05,
which clears the excess leg but is nowhere near the 2.0× ratio leg. **Nothing in the cohort week
looks like a backlog dump**: its largest day on either metric is within 3 % (cases) and 31 %
(deaths) of its own trailing median. The 314-death Ituri batch of 2026-10-30 remains unabsorbed as a
lump at **58 days**: the largest single-day death increment since is still 52.

### 3.6 The congestion gauge (Little's law, W = L/λ) — the lowest reading of the series

With L the stock of suspects in isolation and λ the confirmation flow, the mean wait W scales as
L/λ. The gauge is that ratio now against the same ratio in a baseline week; **> 1 means a slower
pipeline**. Against the **pre-episode** week ending 2026-11-15, the same three windows as every run
since 2026-12-01:

| window | pool then → now | confirmations then → now | multiplier |
|---|---|---|---|
| Mon–Fri | 1180.2 → 889.6 (−24.6 %) | 326 → 292 (−10.4 %) | **0.842** |
| Tue–Fri | 1312.5 → 889.5 (−32.2 %) | 274 → 242 (−11.7 %) | **0.767** |
| Mon–Sun (second route) | 1323.3 → 891.3 (−32.6 %) | 442 → 398 (−10.0 %) | **0.748** |

Mean **0.786** — against 1.012 last week, 0.876 the week before and 0.984 the week before that, and
the **lowest of the series**. The same gauge against every available baseline (Mon–Fri):

| baseline week | multiplier |
|---|---|
| 2026-12-20 | 0.790 |
| 2026-12-13 | 0.913 |
| 2026-12-06 | 0.790 |
| 2026-11-29 | 0.959 |
| 2026-11-22 (congested) | **0.539** |
| 2026-11-15 (pre-episode) | 0.842 |
| 2026-11-08 | 1.024 |
| 2026-11-01 | 1.059 |
| 2026-10-25 | 0.930 |
| 2026-10-18 | 1.166 |
| 2026-10-11 | 0.980 |
| 2026-10-04 | **1.192** |

The six clean pre-congestion baselines (2026-10-04 … 2026-11-08) average **1.058** — far below last
week's 1.340, because this week's *pool* is the smaller number on both sides of the ratio. The
spread across baselines, **0.539–1.192**, is as wide as ever: the gauge constrains **direction at
best** (§10.6).

**The suspect pool inside the cohort week** is 890 → 929 → 909 → 874 → 846 → **229** → 900. Six of
the seven days sit in a tight band (mean 891.3, CV 0.030); the Boxing-Day value of **229** is an
order-of-magnitude outlier against a 42-day range of **846–2208** and sits in the one sitrep that is
demonstrably short of a whole indicator column. **It is recorded and excluded from the gauge**;
including it would drag the Mon–Sun multiplier to 0.62 on what is almost certainly a parsing or
compilation artefact. `national_suspected_cases_under_investigation` has been frozen since
2026-08-05 — **142 days** — so a faster pipeline cannot be separated from a narrower alert net here
(§10.5). This is the single most consequential ambiguity in the run (§4.1).

### 3.7 Death-attribution signals — the level signal has returned, positive

| | 11-22 | 11-29 | 12-06 | 12-13 | 12-20 | **12-27** |
|---|---|---|---|---|---|---|
| full-week d:c | 0.526 | 0.521 | **0.637** | 0.573 | 0.566 | **0.621** |
| Mon–Fri d:c | 0.552 | 0.524 | 0.685 | 0.601 | 0.573 | **0.640** |
| recoveries Mon–Fri /day | 26.2 | 21.0 | 28.8 | 20.6 | 17.2 | **17.4** |

Cumulative series anchored on the anchor weekday (Fridays):

| | 11-20 | 11-27 | 12-04 | 12-11 | 12-18 | **12-25** |
|---|---|---|---|---|---|---|
| cumulative CFR | 0.4910 | 0.4917 | 0.4964 | 0.4997 | 0.5013 | **0.5047** |
| CFR drift /day | +0.000303 | +0.000100 | +0.000671 | +0.000471 | +0.000229 | **+0.000486** |
| resolved-outcome CFR | 0.6406 | 0.6401 | 0.6382 | 0.6390 | 0.6406 | **0.6417** |
| unresolved share | 0.2335 | 0.2319 | 0.2221 | 0.2180 | 0.2175 | **0.2136** |

**The d:c anomaly, with its arithmetic.** The base is the mean full-week d:c over the previous
**four complete weeks** (ending 11-29, 12-06, 12-13, 12-20): (0.521 + 0.637 + 0.573 + 0.566)/4 =
**0.5742**. The cohort week is 398 cases / 247 deaths, d:c **0.6206**. The same anomaly stated two
equivalent ways:

* **deaths:** 247 − 0.5742 × 398 = 247 − 228.6 = **+18.4 excess deaths** = **+7.47 %** of the week;
* **cases:** 398 − 247 ÷ 0.5742 = 398 − 430.1 = **−32.1 deficit cases** = **−7.47 %** of implied.

The same two calculations gave **+46.6 / +40.4** in the 2026-12-08 run, **−22.1 / +4.1** in the
2026-12-15 run and **−8.1 / −5.1** in the 2026-12-22 run. **The level signal the 2026-12-22 run
unwound in full has come back, and at about half the size of the December spike.**

**Which side moved?** Against the previous four complete weeks' *means*, deaths are **5.6 %** low
(247 vs 261.75) while cases are **12.7 %** low (398 vs 455.75). A common decline in true incidence
would move both together; the excess movement is on the **case** side. That is the measurement
behind the 55/45 split in §4.2c. Pointing the other way, the only directly observed restatement in
the series this week is a **death** one (+4 on 12-24, §3.2), and the death-side ascertainment
signals have turned: the CFR drift has doubled (+0.000229 → +0.000486/day), the resolved-outcome CFR
has ticked up again (0.6406 → 0.6417), recoveries are flat at a low level (17.2 → 17.4/day), and
death dispersion has jumped (CV 0.168 → 0.264). Hence a split, not an all-or-nothing attribution.

### 3.8 Cadence, parser, provenance, re-issues

* Mirror latest date **2026-12-25** on all four live columns — level with the anchor. The recovered
  and pool values the CSV carries at 2026-12-26 / 2026-12-27 come from the INSP fallback blocks.
* Anchor sitrep **N°225 (2026-12-25)**, pdf `SitRep_N225_25-12-2026_VF-2.pdf` — a **second upload**
  (`-2` suffix), not a `corrigé`.
* **Sitrep numbering is daily and unbroken through the cohort Sunday**: N°221 = 12-21 … **N°227 =
  12-27**, seven numbers for seven days — the **79th** consecutive daily report since N°148 =
  2026-10-09 (227 − 148 = 79 numbers over 79 days).
* `insp_gap_fallbacks` **23 → 24** (2026-12-26); `insp_fallback` is 2026-12-27 — the mechanism that
  preserved **both** cohort weekend days.
* `outdated_INSP_reports.csv` **5 entries, unchanged for a twelfth week**, last report_date
  2026-10-01 (**85 days** before the anchor).
* **Two cohort-week re-uploads** (`SitRep_N225_…_VF-2.pdf`, `SitRep_N226_…_VF-1.pdf`) and **no
  `corrigé`** inside the cohort week. The last `corrigé` was N°211 of 2026-12-11.
* **One cohort-week report is short of an indicator**: N°226 (26 December) has no recovered-cases
  column. This is the first such case in the recent series and is priced in §4.5.
* Daily **row** coverage over the 42 days before the cohort Sunday: **42/42**; carrying confirmed
  values: **40/42**.

### 3.9 Revision triangle against the 2026-12-22 vintage

**62 cells** re-checked — cumulative cases, deaths, recoveries and pool for 2026-12-13 … 2026-12-18
and the four earlier week-boundary dates the previous write-up printed, plus the eleven weekly case
and death totals it tabulated — **0 restatements**. This is the **twelfth consecutive clean vintage
step**. The three historical gaps (2026-10-07, 2026-10-08, 2026-11-02) remain absent and were not
back-filled.

**One cell changed from blank to a value, which is a gap fill, not a restatement:** 2026-12-19 now
carries 13 637 / 6 843, which is **exactly** the second-route value the 2026-12-22 run used
(+71 / +43 on 13 566 / 6 800). That is scored in §9. The only restatement found anywhere this week
is the +4 deaths of 2026-12-24, visible **only** because two extraction routes exist (§3.2) — it is
not a vintage-to-vintage change.

### 3.10 Trend views for the parameter `r`

| view | cases | deaths |
|---|---|---|
| full week on previous (both dual-route) | 398/431 = **0.923** | 247/244 = 1.012 |
| Mon–Fri like-for-like | 292/288 = **1.014** | 187/165 = 1.133 |
| two weeks, full | (398/438)^½ = **0.953** | 0.992 |
| full week vs the previous four weeks' mean | 398/455.75 = **0.873** | 0.944 |
| four complete weeks on the previous four, per week | **1.000** | 1.026 |
| **mean of the five** | **0.953** | 1.021 |

### 3.11 Holiday check (in-repo) — the first direct test

Three DRC holidays now fall inside the series. Each day is compared with neighbouring days and,
for the Christmas block, with its day-of-week expectation inside its own week (which is the sharper
test, because it removes both the weekly level and the day-of-week shape):

| holiday | date | cases vs neighbours | deaths vs neighbours |
|---|---|---|---|
| Independence Day† | Tue 2026-06-30 | 73 vs 48.0 → **+52.1 %** | 39 vs 17.5 → +122.9 % |
| Parents' Day | Sat 2026-08-01 | 74 vs 65.0 → **+13.8 %** | 36 vs 42.7 → −15.6 % |
| **Christmas Day** | **Fri 2026-12-25** | 55 vs 59.0 → **−6.8 %** | 45 vs 33.0 → **+36.4 %** |

† the three days *before* Independence Day are absent from the early series, so its neighbour set is
trailing-only and it is weak evidence on its own.

**The Christmas block against day-of-week expectation inside the cohort week:**

| date | | cases | deaths |
|---|---|---|---|
| Thu 2026-12-24 | obs / exp | 71 / 57.2 → **+24.1 %** | 47 / 35.1 → **+33.7 %** |
| Fri 2026-12-25 (Christmas) | obs / exp | 55 / 53.5 → **+2.8 %** | 45 / 31.3 → **+43.8 %** |
| Sat 2026-12-26 (Boxing Day) | obs / exp | 47 / 53.6 → **−12.2 %** | 34 / 35.7 → **−4.7 %** |
| Sun 2026-12-27 | obs / exp | 59 / 59.4 → **−0.6 %** | 26 / 36.4 → **−28.6 %** |
| **mean over the four days** | | **+3.5 %** | **+11.1 %** |

**No holiday dip is detectable in the reported daily counts.** There is a bulge on the 24th/25th and
a dip on the 26th/27th that roughly cancel: the holiday *redistributes* reported counts inside the
week rather than losing them. Combined with the complete absence of a weekend deficit (§3.3) and
the two earlier holidays, this is **three tests and no dip**, and it is why both holiday terms in
§4.5 are small and why the +2 term of the 2026-12-22 run is released.

**What the count test cannot see**, and what justifies keeping a small term anyway: the quantity the
model needs is not the count printed on a day but *how far back that day's figures reach*. The one
observable fact about reach this week is that the Boxing-Day report dropped a whole indicator
column. See §4.5.

---

## 4. Model and parameters

Structure, per metric, over events that are **ever** reported:

> delay ~ (1 − w_slow) · Gamma(mean μ₁, CV c₁) + w_slow · Gamma(mean μ₂, CV c₂)

plus a report-availability grid (§4.4) and two holiday terms (§4.5). Onset days within the week are
weighted by the within-week growth `r`. Every parameter is drawn — **400 000 Monte-Carlo draws, seed
20261229** — so the published intervals are genuine delay uncertainty, not Poisson noise.

| | DRC cases | DRC deaths |
|---|---|---|
| μ₁ (median, 90 %) | **8.2 d (6.1–12.8)** *held; band widened at the low end* | **5.9 d (4.4–9.2)** *held; band widened at the low end* |
| c₁ | 0.65 *held* | 0.70 *held* |
| μ₂ (median, 90 %) | 24.0 d (15.0–36.0) *held* | 20.5 d (13.0–31.5) *held* |
| c₂ | 0.50 *held* | 0.55 *held* |
| **w_slow (mean, sd)** | **0.209 (0.115)** ← 0.208 (0.112) | **0.484 (0.162)** ← 0.484 (0.160) |
| report availability | daily; horizon-0 cut day **6 with P = 1.0 (OBSERVED)**; lag U(0.5, 2.0) d | same |
| **cohort-week holiday term** | cut at **k = 0** reduced by **U(0, 0.5) d** | same |
| **New Year term** | cut at **+1 only** reduced by **U(0, 0.75) d** | same |
| within-week growth r | **0.95 (0.85–1.05)** *held* | same (shared, case-led) |
| **implied mean delay** | **11.50 d** (MC median 11.47, 90 % 7.83–17.13) | **12.97 d** (MC median 12.79, 90 % 8.21–20.72) |
| **denominator** | **eventually-reported cohort** (no `w_never` factor) | same |

### 4.1 μ₁ — the floor binds, on the deepest sub-1 reading of the series

`MU1_MULT = max(FLOOR, 1 + LITTLE_WEIGHT × (LITTLE_RATIO − 1))` with
`LITTLE_RATIO = mean(0.842, 0.767, 0.748) = 0.7857`, `LITTLE_WEIGHT = 0.40`, `FLOOR = 1.00`.
Unfloored this gives **0.9143**; **the floor binds**, so `MU1_MULT = 1.0000` and μ₁ is carried at
**8.2 d** (cases) / **5.9 d** (deaths).

**Why the floor is held.** The gauge fell because the suspect pool fell 19.9 % Mon–Fri while the
confirmation flow rose 1.4 %. Two readings, opposite implications:

* **(a) a faster pipeline** — fewer suspects waiting per confirmation, so a shorter delay;
* **(b) a narrower alert net** — fewer suspects *registered at all*, so cases that would have been
  found are found later or not at all, i.e. a **longer** delay.

Nothing in the repository separates them: `national_suspected_cases_under_investigation` has been
frozen for **142 days**. Everything else available points at (b) — the cohort week is the Christmas
week; its Saturday sitrep is demonstrably abbreviated (no recovered column, pool 229 against a
42-day range of 846–2208); contact follow-up is still 6.5 points below its late-November level; and
every qualitative source at this cutoff describes surveillance degrading rather than accelerating.
Crediting a 21 % speed-up in the delay requires believing (a). **The floor is agnostic instead: no
speed-up is credited, no slow-down is invented.** The rule has had exactly one out-of-sample test —
the 2026-12-15 run held it against a reading of 0.876 and the gauge reverted to 1.012 a week later.

The weight stays at **0.40** (sixth run). **The band is widened at the low end only**, 6.4 → **6.1**
(cases) and 4.6 → **4.4** (deaths), to keep the stated rule true: the band must span the most
adverse single window at full weight (8.2 × 0.748 = **6.13**; 5.9 × 0.748 = 4.41) and the
clean-baseline reading at full weight (8.2 × 1.058 = 8.68; 5.9 × 1.058 = 6.24). The self-check
asserts both spans. §4.8 prices the whole μ₁ call at **0.895–0.940** on the case headline — a wider
honest range than last week's 0.925–0.954, which is the correct consequence of a gauge that has
moved further from 1.

### 4.2 w_slow — one unwind, one carried, one new and split

**Cases: 0.172 (structural) + 0.025 (access) + 0.004 (CFU) + 0.008 (d:c) = 0.209.**
**Deaths: 0.448 (structural) + 0.025 (access) + 0.004 (CFU) + 0.007 (d:c) = 0.484.**

#### (a) The access / insecurity increment — carried unchanged at +0.025, fifth run

```
ACCESS_SHARE_NATIONAL = 0.10   assumed share of national weekly incidence in the
                               seven constrained Ituri zones
ACCESS_WEEK_OVERLAP   = 0.50   share of the 7 cohort days under constrained access
ACCESS_CREDIBILITY    = 0.50   press + agency reporting with no in-repo counterpart
ACCESS_WSLOW_DELTA    = 0.10 x 0.50 x 0.50 = 0.025
```

* *Not unwound*, because nothing at this cutoff reports the seven zones reconnected, and the latest
  opened source (ECDC, 23 December) still describes "gaps in epidemiological information and
  limited follow-up of contacts" and judges the outbreak "likely larger than currently reported".
  The health-zone count is unchanged at 69 of 178.
* *Not raised*, because every element of it remains uncorroborated in the repository, which carries
  no sub-national breakdown, and because the one quantified surveillance indicator available —
  contact follow-up — has **improved** this week.

#### (b) The contact-follow-up increment — unwound, +0.011 → +0.004

```
CFU_BASE        = 0.816              ECDC, 10 Dec 2026 -- last pre-deterioration reading
CFU_NOW         = 0.786              ECDC, 23 Dec 2026 (data to 21/22 Dec)
CFU_DROP        = 0.816 - 0.786 = 0.030
CFU_PASSTHROUGH = 0.25               share of that fall converting into slow-pathway
                                     DETECTION of this week's cohort
CFU_CREDIBILITY = 0.60               the series bounces -- as it has just demonstrated
CFU_WSLOW_DELTA = 0.030 x 0.25 x 0.60 = 0.0045 -> 0.004 at 3 dp
```

Same rule, same baseline, same two discounts as the 2026-12-22 run; only `CFU_NOW` is re-read, from
the 23 December update. The 2026-12-22 run justified `CFU_CREDIBILITY = 0.60` precisely by "the
series bounces; one week's fall can reverse" — and it has (74.4 → 78.6). **That discount is the
clearest vindicated call of the week** (§9), and it is held at 0.60 for the same reason it was set
there. `CFU_PASSTHROUGH` is held at 0.25: the indicator is a share of **contacts**, not of cases,
and most new cases already arise outside known contact lists, so the marginal effect on the case mix
is a fraction of the headline move.

#### (c) NEW: the deaths-to-cases anomaly, split between the metrics

```
DC_ANOMALY_SHARE = 0.0747   measured (SS3.7): |247 - 0.5742 x 398| / 247
                            == |398 - 247/0.5742| / (247/0.5742)
DC_PASSTHROUGH   = 0.20     CALIBRATION: the 2026-12-08 run measured an anomaly of
                            +40.4 deaths on a 302-death week (13.38 %) and put +0.027
                            on the death w_slow -> 0.027/0.1338 = 0.202.  The same
                            passthrough is reused so this week's increment is on the
                            same scale as the one the series has already published.
DC_SPLIT_CASES   = 0.55  ->  0.0747 x 0.20 x 0.55 = 0.0082 -> +0.008 on cases
DC_SPLIT_DEATHS  = 0.45  ->  0.0747 x 0.20 x 0.45 = 0.0067 -> +0.007 on deaths
```

**Why split, when the 2026-12-08 episode was loaded entirely onto deaths.** In December the anomaly
arrived as a *death spike on a flat case count*, so attributing it to retrospective death
attribution was right. This week it arrives the other way round: against the previous four complete
weeks' means, deaths are only 5.6 % low while cases are 12.7 % low (§3.7). The excess movement is on
the case side, so the majority share goes there. It does not go there entirely, because the only
directly observed restatement anywhere in the series this week is a **death** one (+4 on 2026-12-24,
§3.2) and the death-side ascertainment signals have all turned up (CFR drift doubled, resolved-outcome
CFR up, recoveries flat and low, death dispersion CV 0.168 → 0.264).

Both readings of the anomaly are **reporting delay**: either case confirmation is running late, or
death attribution is running back over older cases. A national cumulative series carries no onset
date, no date of death and no provincial split, so it cannot say which (§10.3). §4.8 prices the
whole 0 → 1 split range, and the "anomaly absent" case.

**Not double-counted against `r`.** The case-deficit reading would also push `r` toward 1 (if the
apparent decline is a reporting artefact, true occurrence fell less). It is counted **once, as
delay**, exactly as the 2026-12-22 run counted the death-side movement once; `r`'s upper band
carries the alternative (§4.3).

**Against a larger rise — every data-hygiene channel is clean:** dump detector **0.0 %** at both 4
and 8 weeks on both metrics, with the cohort's largest day failing **both** legs; **twelfth**
consecutive clean vintage step (62 cells, 0 restatements); `outdated_INSP_reports.csv` unchanged for
a twelfth week; no `corrigé` in the cohort week; the dual-route reconciliation exact on 18 of 20
days with a residual of +0.08 % / +0.69 %; and ECDC's 23 December update matching the repository
exactly at 2026-12-21.

**sd.** Cases 0.112 → **0.115**, deaths 0.160 → **0.162**, widened for the new `DC_SPLIT` judgment,
which is a genuine 55/45 call on an unidentifiable quantity. §4.8 prices it over its whole range.

**μ₂ and both c's are held for a seventh run.** Neither the contact-follow-up reversal nor the d:c
anomaly says anything about *how long* the slow pathway is, only how much mass travels it; that
ambiguity belongs in `w_slow`'s sd, not in μ₂.

### 4.3 Within-week growth `r`

`r` is **held at 0.95**, band **0.85–1.05**.

The five case views (§3.10) are 0.923, 1.014, 0.953, 0.873, 1.000 — mean **0.953**, which sits
essentially on the published value. The band's upper tail still matters more than the lower: if the
Christmas week, the constrained zones and the contact-follow-up shortfall are suppressing
*reporting*, part of the apparent case decline is an artefact and the true `r` is nearer 1; 1.05
carries that. 0.85 carries a decline steeper than any single view.

**`r` is shared and case-led**, as in every earlier run. The death views read 0.944–1.133 this week;
reading the death *report-date* movement as occurrence growth would double-count it against the
`w_slow` argument in §4.2c. It is counted once, as delay.

§4.8 shows the whole `r` band is worth **0.0043 (cases) / 0.0050 (deaths)** on the headline.

### 4.4 Report availability and the horizon-0 cut — observed for the first time

Day 0 = Mon 2026-12-21. The report closing week +k has data cut `6 + 7k − L − H_k` with
`L ~ U(0.5, 2.0)` days, so for k ≥ 1 the cuts are ≈11.75, 18.75, 25.75, 32.75 before the New Year
term.

For **k = 0 the closing report IS observed.** Sitrep **N°227 dated Sunday 2026-12-27** is in the
repository: the metadata's `insp_fallback` block records its post URL, its PDF and its parsed values
(59 cases / 26 deaths). Sitrep numbering is daily and unbroken through the cohort Sunday — N°221 =
12-21 … N°227 = 12-27, the 79th consecutive daily report since N°148 = 2026-10-09. Hence
**`P_CUT = {6: 1.0}`**.

This matters because the horizon-0 bet was, in every previous write-up, the largest single exposure
in the file. It is now **zero**: §4.8 shows a day-5 cut would put the case headline at 0.964 against
the published 0.933, and that counterfactual simply does not apply. The **eight** earlier horizon-0
bets in this series (0.93, 0.96, 0.97, 0.975, 0.965, 0.975, 0.98, 0.98) have **all** resolved
correctly, the last of them this week (N°220 dated 2026-12-20 exists — §9); that record is why the
bet was set at 0.98, but it is *not* why `P_CUT` is 1.0 here. The report itself is in the file.

One caveat is recorded rather than priced: 2026-12-19 showed that a published sitrep can fail to
reach the series' confirmed columns, and 2026-12-26/27 are currently in exactly that state. The
published quantity is what INSP **reports**, not what the mirror ingests, so that failure does not
lower P(day 6) — and the 2026-12-19 case has since resolved by back-fill, exactly as expected (§9).

The publication lag `L ~ U(0.5, 2.0)` is **held** for a seventh run: it is INSP's *internal* data cut
inside the report — how far back the figures in a report dated day D actually reach — which no
amount of feed freshness can reveal.

### 4.5 The two holiday terms — re-scoped, and for the first time tested in-repo

**(i) The cohort-week term, `COHORT_HOLIDAY_MAX = 0.5 d` at k = 0 only.** Christmas Day falls on
cohort day 5 and Boxing Day on day 6, so the last two days of the cohort week — the ones that
dominate horizon 0 — were compiled over the holiday. It is implemented as a reduction of the
effective k = 0 data cut:

```
COHORT_HOLIDAY_DAYS ~ U(0, 0.5),   cut_0 -> cut_0 - COHORT_HOLIDAY_DAYS
```

central effect **a quarter-day** of lost within-week reach.

*What it rests on:* the Boxing-Day report (**N°226**) is demonstrably abbreviated — the metadata
records only three of the four live indicators for it, the recovered-cases column being absent
entirely, and its suspect-pool value is 229 against a 42-day range of 846–2208. A report that drops
a whole indicator is a report compiled under reduced staffing, and the quantity this model needs is
precisely how far back such a report reaches.

*What it does NOT rest on:* the day-level count test (§3.11), which finds **no** net holiday deficit
(mean +3.5 % cases, +11.1 % deaths over 24–27 December); and **not** the trailing-edge weekend
deficit of §3.4, which the 2026-12-22 run retired as a parameter driver and which has again failed
its two-week persistence rule. Both are the reason the term is capped at half a day and drawn from
zero.

**(ii) The New Year term, `HOLIDAY_SHIFT_MAX = 0.75 d` at +1 only.** Horizon +1 (week ending
**2027-01-03**) contains New Year's Day (Friday 1 January). The 2026-12-22 run applied a 1.0 d term
to +1 **and** +2; this run cuts it to 0.75 d and **releases +2** (week ending 2027-01-10, which
contains no holiday), because the in-repo Christmas test did not find the effect the larger term was
priced against. Mechanically it moves mass from +1 into +2/+3 and leaves horizon 0 **exactly**
unchanged — confirmed in §4.8, where turning it off moves case `late₊₁` from 0.405 to 0.426 and the
headline by 0.0000.

**Counter-effect, stated but not modelled.** ECDC describes the DRC data as "under continuous review
and harmonisation", and end-of-year harmonisation exercises tend to **release** backlog rather than
hold it, which would move mass the other way. (ECDC has itself paused — its 23 December update says
the next is 7 January — but that is ECDC's cadence, not INSP's, and INSP has published every day.)
The two effects are not separable here, which is why both terms are capped low and drawn from zero.
§4.8 prices each at 0 / published / double.

### 4.6 The weekend completion rule — trigger fired, and then not needed

**The rule is not used this week.** The cohort week is 7/7 observed (Mon–Fri by differencing, both
weekend days by the second route), so no day is completed by a factor. The rule enters **nothing**,
published or contextual.

It is re-estimated anyway, because its documented trigger has fired. The rule was
`1 + 0.75 × (median of all observations − 1)`. It has now under-predicted the cohort Sunday **three
times running in the same direction on both metrics**:

| cohort Sunday | published factor | realised factor | miss |
|---|---|---|---|
| 2026-11-29 | — | — | −21.5 % / −27.1 % |
| 2026-12-13 | 1.002 / 0.958 | 1.087 / 1.032 | −7.8 % / −7.2 % |
| **2026-12-20** | **1.033 / 0.912** | **1.169 / 1.033** | **−11.6 % / −11.7 %** |

The 2026-12-22 run wrote the trigger down explicitly: *"a third consecutive under-prediction in the
same direction should move the shrink factor from 0.75 toward 1.0."* It has, so
**`WEEKEND_SHRINK = 0.75 → 0.90`**. Applied to the day-of-week medians measured on the same ten
complete weeks used throughout (§3.3), that gives Saturday **0.948 (cases) / 1.010 (deaths)** from
observed medians 0.942 / 1.011, and Sunday **1.040 / 1.029** from observed medians 1.044 / 1.032.
The self-check re-derives all four from the **measured** medians in the evidence file — not from any
value carried over from the previous run — and asserts both the new shrink and that the rule is
recorded as **unused**.

### 4.7 Resulting weekly PMF and the mapping to the published quantities

q_j = P(an occurrence-week event is *first* reported in report-week j), at central parameters,
**over events that are ever reported**:

| j (weeks after the occurrence week) | 0 | +1 | +2 | +3 | +4 | +5 | +6 | +7 |
|---|---|---|---|---|---|---|---|---|
| DRC **cases** q_j | **0.068** | 0.407 | 0.295 | 0.115 | 0.056 | 0.030 | 0.016 | 0.008 |
| *(2026-12-22 run, its own week)* | *0.076* | *0.391* | *0.290* | *0.127* | *0.055* | *0.030* | | |
| DRC **deaths** q_j | **0.084** | 0.362 | 0.243 | 0.137 | 0.084 | 0.047 | 0.024 | 0.011 |
| *(2026-12-22 run, its own week)* | *0.093* | *0.347* | *0.236* | *0.149* | *0.084* | *0.047* | | |

q₀ falls on both metrics (the cohort-week Christmas term) and q₁ rises (the New Year term is smaller
than last week's +1 term and +2 is released).

**Mapping.** With C_k = the cumulative fraction of the week's **eventually-reported** events reported
by the end of week +k:

* `unreported_this_week` (horizon 0) = **1 − C₀**
* `late_report_fraction` (+k) = **C_k − C_{k−1}**
* `still_unreported_fraction` (+k) = **1 − C_k**

These identities hold **exactly on every one of the 400 000 sample paths** (the code cumulates C
pathwise with `np.maximum.accumulate`; the self-check re-derives the model independently from the
recorded parameters on a fresh seed, **including the horizon-0 cut mixture and both holiday terms**,
and measures the maximum pathwise error at **< 1 × 10⁻⁹** on both metrics and both identities). The
published columns are the **marginal quantiles** of each quantity across those paths. Because C_k is
non-decreasing in k pathwise, the marginal quantiles inherit both required properties at *every*
level — verified on all 19 quantile columns (§11). The self-check reproduces every published
quantile on a fresh 120 000-draw stream to within **0.0017** (tolerance 0.012).

Monte-Carlo C_k medians:

| | C₀ | C₁ | C₂ | C₃ | C₄ |
|---|---|---|---|---|---|
| DRC cases | 0.067 | 0.473 | 0.772 | 0.890 | 0.946 |
| DRC deaths | 0.081 | 0.447 | 0.700 | 0.836 | 0.916 |

*Sanity.* Central-parameter q₀ = 0.068 (cases) against a realised median C₀ of 0.067; deaths 0.084
against 0.081.

**Why the medians satisfy the identities only approximately.** median(1 − C₀) and median(1 − C₄) are
exact, but the median of a sum of increments is not the sum of their medians. Cases:
median(C₄) − median(C₀) = 0.946 − 0.067 = **0.879** against the four published `late_report_fraction`
medians summing to 0.405 + 0.292 + 0.113 + 0.052 = **0.862** — a gap of **0.017**. Deaths:
0.916 − 0.081 = 0.835 against 0.363 + 0.240 + 0.129 + 0.077 = 0.809, a gap of **0.026**. Both sit
inside the self-check tolerance of 0.030, which group F enforces on every horizon.

### 4.8 Sensitivity of the published quantities

All variants share one RNG stream (seed + 7 / + 11), so their absolute level sits a little off the
published medians; **the differences are the meaningful part.**

| variant | cases `unrep` | deaths `unrep` |
|---|---|---|
| r = 0.85 | 0.9313 | 0.9164 |
| **r = 0.95 (published)** | **0.9336** | **0.9190** |
| r = 1.05 | 0.9356 | 0.9214 |
| **cut = day 6 (OBSERVED, published)** | **0.9335** | **0.9190** |
| cut = day 5 (counterfactual — no Sunday report; does not apply) | 0.9644 | 0.9533 |
| the 2026-12-22 run's 0.98 / 0.02 bet | 0.9342 | 0.9198 |

**The two holiday terms.** The cohort-week term is the only one that touches the headline; the New
Year term is pure shape:

| variant | cases `unrep` | cases `late₊₁` | deaths `unrep` | deaths `late₊₁` |
|---|---|---|---|---|
| cohort-week term **OFF** | 0.9241 | 0.3951 | 0.9089 | 0.3528 |
| **cohort-week term U(0, 0.5) (published)** | **0.9336** | **0.4044** | **0.9190** | **0.3628** |
| cohort-week term U(0, 1.0) | 0.9423 | 0.4127 | 0.9287 | 0.3720 |
| New Year term OFF | 0.9335 | 0.4263 | 0.9190 | 0.3802 |
| **New Year term U(0, 0.75) at +1 (published)** | **0.9335** | **0.4044** | **0.9190** | **0.3628** |
| New Year term U(0, 1.5) | 0.9335 | 0.3812 | 0.9190 | 0.3443 |
| the 2026-12-22 scoping (1.0 d at +1 **and** +2) | 0.9335 | 0.3969 | 0.9190 | 0.3569 |

**The μ₁ rule, including the floor question:**

| weight / floor | multiplier | μ₁ cases / deaths | cases `unrep` / `still₊₄` | deaths `unrep` / `still₊₄` |
|---|---|---|---|---|
| w = 0.00 (no move) | 1.0000 | 8.20 / 5.90 | 0.9336 / 0.0541 | 0.9190 / 0.0840 |
| **w = 0.40, floor 1.00 (published)** | **1.0000** | **8.20 / 5.90** | **0.9336 / 0.0541** | **0.9190 / 0.0840** |
| **floor OFF — the gauge at weight 0.40** | **0.9143** | **7.50 / 5.39** | **0.9230 / 0.0511** | **0.9095 / 0.0836** |
| the gauge at FULL weight | 0.7857 | 6.44 / 4.64 | 0.9022 / 0.0483 | 0.8920 / 0.0832 |
| the most adverse single window, full weight | 0.7480 | 6.13 / 4.41 | 0.8946 / 0.0478 | 0.8857 / 0.0832 |
| clean baselines at 0.40 weight | 1.0232 | 8.39 / 6.04 | 0.9361 / 0.0550 | 0.9214 / 0.0842 |
| clean baselines at full weight | 1.0580 | 8.68 / 6.24 | 0.9396 / 0.0566 | 0.9246 / 0.0844 |

The honest range of the μ₁ call spans **0.895–0.940** on the case headline. The published 90 %
interval is **0.863–0.971**, and it contains every row.

**The contact-follow-up increment, priced on both metrics:**

| passthrough | increment | cases `unrep` / `still₊₄` | deaths `unrep` / `still₊₄` |
|---|---|---|---|
| 0.00 (no CFU increment at all) | +0.0000 | 0.9331 / 0.0530 | 0.9185 / 0.0833 |
| 0.10 | +0.0018 | 0.9334 / 0.0535 | 0.9187 / 0.0837 |
| **0.25 (published)** | **+0.0045** | **0.9336 / 0.0543** | **0.9191 / 0.0841** |
| 0.50 | +0.0090 | 0.9340 / 0.0555 | 0.9198 / 0.0849 |
| 1.00 (every lost contact becomes a slow case) | +0.0180 | 0.9348 / 0.0581 | 0.9212 / 0.0867 |

**The new d:c split, over its whole range:**

| split to cases | Δ cases / Δ deaths | cases `unrep` / `late₊₁` | deaths `unrep` / `late₊₁` |
|---|---|---|---|
| 0.00 (all on deaths, as in the 2026-12-08 run) | 0.0000 / 0.0149 | 0.9328 / 0.4083 | 0.9202 / 0.3593 |
| 0.25 | 0.0037 / 0.0112 | 0.9331 / 0.4066 | 0.9196 / 0.3610 |
| **0.55 (published)** | **0.0082 / 0.0067** | **0.9336 / 0.4045** | **0.9191 / 0.3630** |
| 0.75 | 0.0112 / 0.0037 | 0.9338 / 0.4033 | 0.9186 / 0.3645 |
| 1.00 (all on cases) | 0.0149 / 0.0000 | 0.9341 / 0.4017 | 0.9179 / 0.3661 |
| the anomaly priced at zero | 0.0000 / 0.0000 | 0.9328 / 0.4083 | 0.9179 / 0.3661 |

The entire split question is worth **0.0013 (cases) / 0.0023 (deaths)** on the headline, and the
whole anomaly — priced against not pricing it at all — **0.0008 / 0.0012**. It is a small parameter, carefully derived, and the write-up says
so rather than overselling it.

**The carried access increment:**

| assumed share of national incidence in the constrained zones | increment | cases `unrep` | deaths `unrep` |
|---|---|---|---|
| 0 % (no access increment at all) | +0.000 | 0.9314 | 0.9152 |
| 5 % | +0.0125 | 0.9325 | 0.9170 |
| **10 % (published)** | **+0.025** | **0.9336** | **0.9190** |
| 20 % | +0.050 | 0.9356 | 0.9228 |
| 40 % | +0.100 | 0.9398 | 0.9305 |

The published 90 % intervals (cases 0.863–0.971, deaths 0.836–0.966) contain every row of every
table above.

### 4.9 Attribution of the week-on-week move

Common RNG stream (seed + 13), everything on **this** run's denominator and code:

| variant | cases `unrep` | deaths `unrep` |
|---|---|---|
| published (this run) | 0.9335 | 0.9189 |
| `w_slow` held at 2026-12-22 | 0.9334 (**−0.0001**) | 0.9189 (**±0.0000**) |
| μ₁ band held at 2026-12-22 | 0.9334 (−0.0001) | 0.9188 (−0.0001) |
| 2026-12-22's cut bet + its holiday scoping | 0.9247 (**−0.0088**) | 0.9096 (**−0.0093**) |
| **ALL 2026-12-22 parameters** | **0.9246 (−0.0089)** | **0.9093 (−0.0096)** |

**The whole headline move on both metrics is the new cohort-week Christmas term**; `w_slow` and the
μ₁ band are worth ±0.0001 each and replacing last week's 0.98/0.02 bet with the observed cut is
worth **−0.0006 (cases) / −0.0008 (deaths)** — it *lowers* the headline, because the 2 % chance of a
missing Sunday report is gone. That the 2026-12-22 line
reproduces at **0.9246 / 0.9093** against its published **0.925 / 0.909** is a regression check that
this week's code is the same machine.

Full like-for-like week on week:

| | 2026-12-22 (re-run here) | **2026-12-29** | move |
|---|---|---|---|
| cases `unreported_this_week` | 0.925 | **0.933** | +0.008 |
| cases `still_unreported_+4` | 0.054 | **0.054** | ±0.000 |
| cases late +1 / +2 / +3 / +4 | 0.389 / 0.288 / 0.125 / 0.052 | **0.405 / 0.292 / 0.113 / 0.052** | mass moves from +3 into +1/+2 |
| deaths `unreported_this_week` | 0.909 | **0.919** | +0.010 |
| deaths `still_unreported_+4` | 0.084 | **0.084** | ±0.000 |
| deaths late +1 / +2 / +3 / +4 | 0.348 / 0.234 / 0.141 / 0.077 | **0.363 / 0.240 / 0.129 / 0.077** | same shift |

The **very-late tails are identical** week on week on both metrics, which is what should happen when
μ₂ and the slow-pathway weights barely move: the change is entirely in *when* the cohort's
recoverable mass arrives, not in how much of it is still outstanding after four weeks.

---

## 5. Reconciliation with the pre-2026-11-24 (legacy) basis

The published fractions are shares of the **eventually-reported** cohort. Runs before 2026-11-24
published shares of **all true** events. The two bases are related exactly by, for each sample path,

> C_k^legacy = (1 − w_never) · C_k^here

so `legacy unreported = 1 − (1 − w_never)(1 − unreported^here)`,
`legacy still₊₄ = w_never + (1 − w_never) · still₊₄^here` and
`legacy late₊ₖ = (1 − w_never) · late₊ₖ^here`.

Importing the sibling estimator's `underreporting_rate` medians from
`forecasts/underreporting/2026-12-22_full.csv` (**0.458** cases, **0.287** deaths — the 2026-12-29
file did not exist when this ran):

| | cases | deaths |
|---|---|---|
| **published (eventually-reported basis)** | unreported **0.933**, still₊₄ **0.054**, late +1..+4 0.405 / 0.292 / 0.113 / 0.052 | unreported **0.919**, still₊₄ **0.084**, late 0.363 / 0.240 / 0.129 / 0.077 |
| the same run on the **legacy** basis | unreported 0.964, still₊₄ 0.487, late 0.219 / 0.158 / 0.061 / 0.028 | unreported 0.942, still₊₄ 0.347, late 0.259 / 0.171 / 0.092 / 0.055 |

`w_never` enters **nothing published**: it appears only in this table and in the one context line of
§7. The self-check verifies mechanically that `still₊₄` is less than half `w_never` on both metrics,
which it could not be if the `(1 − w_never)` factor had crept back in.

**Postscript — the sibling's 2026-12-29 file appeared after this run.**
`forecasts/underreporting/2026-12-29_full.csv` (md5 `63536833437f29946483f5694a311868`, anchor
**2026-12-25**, i.e. level with this run's anchor rather than 7 days behind it) was written by the
concurrently running underreporting task **after** this nowcast had executed, with DRC
`underreporting_rate` medians **0.450** (cases, was 0.458) and **0.280** (deaths, was 0.287).
Recomputing the legacy table on those values changes it only in the third decimal:

| | cases (w_never 0.450) | deaths (w_never 0.280) |
|---|---|---|
| legacy `unreported_this_week` | 0.963 | 0.942 |
| legacy `still_unreported_+4` | 0.480 | 0.340 |
| legacy late +1 / +2 / +3 / +4 | 0.223 / 0.161 / 0.062 / 0.029 | 0.261 / 0.173 / 0.093 / 0.055 |
| §7 context "true" cohort | ≈660 (was ≈670) | ≈310 (was ≈313) |

**The published CSV's md5 is `1d3bfe6e905db5da4f16d7c6221db81f` both before and after that file
appeared** — and re-running the nowcast reproduces it byte for byte — which is the mechanical proof
that `w_never` enters no published value. The run was deliberately not repeated against the newer
file, so §5 and §7 as computed carry the 2026-12-22 import and this postscript carries the
restatement.

---

## 6. The published numbers

Headline, as fractions of the cohort that will eventually be reported:

| metric | `unreported_this_week` | 50 % | 90 % |
|---|---|---|---|
| **cases** | **0.933** | 0.909–0.952 | **0.863–0.971** |
| **deaths** | **0.919** | 0.890–0.942 | **0.836–0.966** |

| metric | late +1 | late +2 | late +3 | late +4 | still +1 | still +2 | still +3 | still +4 |
|---|---|---|---|---|---|---|---|---|
| cases | 0.405 | 0.292 | 0.113 | 0.052 | 0.527 | 0.228 | 0.110 | **0.054** |
| deaths | 0.363 | 0.240 | 0.129 | 0.077 | 0.553 | 0.300 | 0.164 | **0.084** |

**Backfill speed.** Of the mass recoverable within four weeks, **81 %** (cases) and **75 %**
(deaths) arrives in the first two weeks — cases two points faster than last week (79 %), deaths two
points faster (73 %); releasing the +2 holiday term is most of that. By the end of week +2 the
cohort is **77 %** (cases) / **70 %** (deaths) complete; by +4, **95 %** / **92 %**.

**Why deaths differ from cases.** Deaths have the *shorter* front end (μ₁ 5.9 d vs 8.2 d), because a
death in a treatment centre is confirmed through an already-known case — which is why
`unreported_this_week` is **lower** for deaths. But they carry a far heavier slow pathway
(`w_slow` 0.484 vs 0.209), because community deaths are confirmed post-mortem and attributed back
retrospectively — so the very-late share is **higher** for deaths (0.084 vs 0.054), and the +3/+4
late fractions are higher. The gap between the two metrics is essentially unchanged this week; the
d:c anomaly was split nearly evenly, so it did not widen it.

---

## 7. Implied counts (context only — the CSV carries fractions)

The report-date flow in week W is Σ_k N(W−k) · q_k, which under a geometric occurrence trajectory
with weekly factor r is N(W) · M with **M = Σ_k q_k r^(−k)** = **1.0962** (cases) / **1.1056**
(deaths) at r = 0.95. No `w_never` is needed, because both sides are on the eventually-reported
basis. **The cohort week needs no completion at all this week** — it is 7/7 observed (§3.1).

| | cases | deaths |
|---|---|---|
| observed report-date flow, Mon–Fri (5 days, cumulative difference) | **292** | **187** |
| + second-route Saturday (sitrep N°226) | +47 | +34 |
| + second-route Sunday (sitrep N°227) | +59 | +26 |
| **= the complete cohort week** | **398** | **247** |
| ÷ M | **N ≈ 363** | **N ≈ 223** |
| reported on time (≤ 2026-12-27) | ≈ **25** | ≈ **19** |
| arriving late in +1 / +2 / +3 / +4 | ≈ **148 / 107 / 42 / 20** (total ≈ 317) | ≈ **81 / 54 / 31 / 19** (total ≈ 185) |
| still missing after +4 (very late) | ≈ **22** | ≈ **20** |

**This block is the most `r`-sensitive thing in the file and should be read loosely.** The published
*fractions* are almost untouched by `r` (§4.8: the whole band is worth 0.0043 on the headline); the
implied *counts* are not. Unlike every previous run, however, the **input** to it is now fully
observed rather than completed, so the one source of error that has dogged it — the weekend
completion — is gone.

*Context, not published:* dividing by (1 − `w_never`) from the sibling task would put the **true**
cohort at ≈670 cases / ≈313 deaths. That inflation is the other task's quantity and appears nowhere
in this CSV.

Implied cohort CFR on the eventually-reported basis: 223 / 363 = **0.615**, close to the report-date
full-week d:c of 0.621 — as it must be, since both metrics share `r` and have nearly equal M. **It is
not an epidemiological CFR estimate**; it is a restatement of this week's report-date ratio, and the
jump from last week's 0.565 is the d:c anomaly of §3.7, not a change in lethality.

---

## 8. What this is not

This is the **recoverable** delay among events that *will* be reported. It is a different quantity
from the **permanent undercount** (events never captured at all), which is the separate
`forecasts/underreporting/` deliverable, produced concurrently by an estimator this run does not see
the workings of. §5 is the bridge between the two. It is also not a count forecast: §7 is arithmetic
on the published fractions, not a prediction of next week's cumulative totals.

---

## 9. Scoring the 2026-12-22 forecast against what has since arrived

The data series now reaches 2026-12-27 (confirmed columns to 2026-12-25, both weekend days by the
second route), so the previous cohort week (2026-12-14 → 2026-12-20) is **complete in the CSV** and
the whole following week is observed.

| what it said | what happened | what changed here |
|---|---|---|
| **It read cohort day 6 off the SECOND ROUTE at 71 / 43** (sitrep N°219, 2026-12-19) because the mirror's confirmed columns were blank that day | the mirror has since published 2026-12-19 at **13 637 / 6 843** — increments of **exactly +71 / +43**. The second route was **exactly right on both metrics** | the second route is now used for **both** cohort weekend days without hedging (§3.2), which is what made the week 7/7 and removed the completion step entirely |
| **It completed its 6/7 cohort week to 420.8 cases / 239.6 deaths** with Sunday factors 1.033 / 0.912 | the week ending 2026-12-20 is complete at **431 / 244** — the completion **under**-predicted by **−2.37 % / −1.80 %** (previous weeks: −1.4 % / −1.1 %, −3.7 % / −4.7 %) | no completion is needed this week; the Sunday rule is re-based anyway because its trigger fired (next row) |
| **It kept the Sunday rule at shrink 0.75** after a second under-prediction, and wrote down an explicit trigger: *"a third consecutive under-prediction in the same direction should move the shrink factor from 0.75 toward 1.0"* | the realised Sunday 2026-12-20 was **+72 / +36**, factors **1.169 / 1.033** against published 1.033 / 0.912 — a **third** consecutive miss in the **same direction on both metrics**, by −11.6 % / −11.7 % | **the trigger fires: shrink 0.75 → 0.90** (§4.6), giving 1.059 / 0.937 from medians 1.065 / 0.930. It affects nothing published — and nothing contextual either, since the week is 7/7 observed |
| **Horizon-0 bet P(day 6) = 0.98** | **resolved correctly**: N°220 dated 2026-12-20 exists and is in the parser-conflict log. **Eight for eight** | the bet is **retired**, not re-set: the cohort Sunday's report (N°227) is itself in the repository, so `P_CUT = {6: 1.0}` is a measurement (§4.4). The single largest exposure in every previous write-up is gone |
| **It raised case `w_slow` to 0.208**, the one new increment being contact follow-up 81.6 → 74.4 %, discounted by `CFU_CREDIBILITY = 0.60` because *"the series bounces; one week's fall can reverse"* | **it reversed**: ECDC's 23 December update reads **78.6 %**, recovering 58 % of the fall | the increment unwinds on the same rule to **+0.004** (§4.2b). **This is the week's clearest vindicated call** — the discount was set for exactly this contingency, and the discount is held at 0.60 for the same reason |
| **Its case-side argument was that "the reported case flow is falling faster than the d:c ratio or the suspect pool suggest it should" (Mon–Fri 288, −12.6 %, against a pool UP 4.7 %)** | **that specific argument has reversed**: Mon–Fri flow is now **up** 1.4 % (288 → 292) while the pool is **down** 19.9 % | the flow-vs-pool argument is dropped from the case side. Its place is taken by the measured d:c anomaly (§4.2c), which is a different and better-identified quantity |
| **It unwound the last +0.002 of the 2026-12-08 d:c increment in full**, on a measured excess of −5.1 deaths, noting the normalisation "might not be complete" | **the unwind was a week early.** The excess has gone −8.1 / −5.1 → **+18.4**, and death dispersion has jumped back (CV 0.168 → 0.264), the CFR drift doubled and the resolved-outcome CFR ticked up | the d:c increment **returns at +0.007 on deaths** — but **split**, with the larger share (+0.008) going to cases, because this time the excess movement is on the case side (§4.2c, §3.7) |
| **It retired the trailing-edge test as a parameter driver** after three consecutive sign reversals, pricing a reading only if it persists two weeks in one direction | **the sign is mixed again**: anchor-day −0.8 % (cases) / +33.1 % (deaths), with both second-route weekend days negative on both metrics | the retirement **holds**. Notably, this means the clear weekend deficit at the cohort's tail (−15.3 % / −11.8 %, −4.1 % / −33.9 %) is **not** used to justify the cohort-week holiday term, which rests on the abbreviated N°226 report instead (§4.5) |
| **It held the μ₁ floor**, with the gauge at 1.012 (so the floor was idle) | the gauge has fallen to **0.786**, the lowest of the series, driven by a 19.9 % fall in the suspect pool against a flat flow | the floor **binds again**, and the μ₁ band is **widened at the low end** (6.4 → 6.1 cases, 4.6 → 4.4 deaths) so the stated spanning rule stays true. §4.8 now prices the whole call at 0.895–0.940 rather than 0.925–0.954 |
| **It introduced an end-of-year term at +1 and +2 of U(0, 1.0) d**, with no in-repo support, noting the two testable DRC holidays showed no dip | **the holiday is now testable directly**, because Christmas falls inside this cohort week. The day-level test finds **no net deficit** (mean +3.5 % cases / +11.1 % deaths over 24–27 Dec) — but the 26 December report is **abbreviated**, missing a whole indicator column | the term is **re-scoped**: +2 released, +1 cut to U(0, 0.75), and a **new, separate** cohort-week term of U(0, 0.5) at k = 0 (§4.5). The latter is the entire week-on-week headline move (§4.9) |
| **Its uncertainty #4**: the testing / case-finding confounder is unobservable because `…_under_investigation` is frozen | still frozen, now **142 days** | unchanged, and it matters more than ever this week — it is exactly what would separate reading (a) from reading (b) on the pool collapse (§4.1) |
| **Its uncertainty #9**: the reporting format is changing mid-outbreak and a format change "is the kind of event that precedes a definitional change" | **no definitional change.** But the layout change has now cost the series confirmed values on three days (12-19, then 12-26 and 12-27), and produced the +4 death restatement of 12-24 | the second route is now load-bearing for two of seven cohort days. The 12-19 resolution (exact) is the evidence that this is safe |

**What the data still cannot score.** The published quantities are defined on *occurrence* dates;
the series carries only *report* dates, so the 2026-12-22 cohort's actual fill-in profile by week of
onset is **not observable here** and never will be from this feed. What can be scored — and is,
above — are the report-date aggregates the forecast implied, the second-route call, the horizon-0
availability call, the weekend factors, the completion arithmetic, the direction of the gauge, the
floor decision, the CFU discount and the d:c unwind.

---

## 10. Main uncertainties, and what the permitted evidence cannot settle

1. **The cohort-week holiday term is the whole week-on-week move, and it rests on one observation.**
   `COHORT_HOLIDAY_MAX = 0.5 d` is justified by a single abbreviated sitrep (N°226, missing the
   recovered column, pool 229). The *count* test over the same four days finds no deficit at all.
   §4.8 prices it at 0 / 0.5 / 1.0 d → case headline **0.924 / 0.934 / 0.942**. A reader who thinks
   the count test settles the question should read the headline as 0.924.
2. **The suspect-pool collapse has two readings pointing in opposite directions.** The pool fell
   19.9 % Mon–Fri against a flat confirmation flow. Faster pipeline, or narrower alert net?
   `national_suspected_cases_under_investigation` has been frozen for **142 days**, so the
   repository cannot separate them. The floor converts that into one-sided conservatism; §4.8 prices
   the unfloored alternative at 0.923 (cases) / 0.910 (deaths) and the gauge at full weight at
   0.902 / 0.892.
3. **Which side of the d:c anomaly actually moved is unidentifiable here.** The series carries no
   onset date, no date of death and no provincial split, so case under-ascertainment and
   retrospective death attribution cannot be separated. The 55/45 split rests on a comparison of
   each metric against its own four-week mean, plus one directly observed +4 death restatement. The
   whole range is worth 0.0013 / 0.0023 on the headlines (§4.8).
4. **The access increment is still uncorroborated in the repository, and its exposure window is
   unknown.** Its extent (seven zones), duration ("about two weeks"), end date (unstated) and share
   of national incidence (inferred) are all soft. §4.8 prices the full 0 %–40 % range at
   **0.931–0.940** (cases) and **0.915–0.931** (deaths). If access was restored before 2026-12-21,
   the published increment is wrong by +0.025.
5. **Where released mass lands in time is unknown.** μ₂ is held at 24.0 / 20.5 d: mass released by
   restored access or by a New Year harmonisation exercise could arrive in +1/+2 as easily as in
   +3/+4. The published split between `late₊₁` and `still₊₄` is therefore less certain than the
   headline. The New Year term alone moves case `late₊₁` between 0.381 and 0.426.
6. **The end-of-year counter-effect is unmeasured and points the other way.** ECDC calls the data
   "under continuous review and harmonisation"; harmonisation exercises tend to *release* backlog.
   Nothing in the permitted evidence sizes it. Both holiday terms are capped low and drawn from zero
   for that reason.
7. **The gauge does not identify a level.** The same measurement spans **0.539–1.192** across
   baselines this week, and its clean-baseline mean has itself fallen from 1.340 to 1.058 because
   the pool is smaller on both sides of the ratio. The honest reading is that the gauge constrains
   *direction at best*.
8. **No reporting triangle exists.** The repository carries cumulative totals by *report* date, not
   a reference-date × report-date triangle. The delay distribution is **imposed from literature and
   in-repo calibration**, not estimated by chain-ladder. Every μ and CV is an assumption disciplined
   by evidence, not a fit.
9. **Two of seven cohort days are second-route.** 47/34 and 59/26 come from the PDF parser's
   day-new cell, not from the cumulative series. The 18-of-20 exact-match record and last week's
   exact resolution make this reliable, but one of the two mismatches in that record (2026-12-24,
   +4 deaths) was on exactly this quantity, and the Boxing-Day report that supplies one of them is
   the abbreviated one.
10. **The 2026-12-26 pool value of 229 is excluded on judgment.** It is an order-of-magnitude
    outlier in an abbreviated report, so it is treated as an artefact. If it is real, the suspect
    pool briefly collapsed by 73 % and the gauge reading is even lower than the one the floor is
    suppressing.
11. **The epicentre is moving and the calibration is not.** North Kivu accounts for more than half
    of new cases while the delay calibration was built on an Ituri-dominated outbreak; Beni and
    Bunia are named hotspots. Province-level differences in reporting speed are invisible in a
    national cumulative series.
12. **Corroboration of the cohort week is thin.** ECDC's latest dated update (23 December, data to
    21 December) matches the repository exactly, but that is **cohort day 1**; days 2–7 have no
    independent confirmation at this cutoff, and ECDC's next update is not until 7 January.
13. **Security and access are not quantified in any in-repo file.** Only qualitative statements are
    available, and the 2018–19 literature (Tariq et al. 2019) identifies exactly this as a
    first-order driver of reporting delay.
14. **Is the death signal delay, or mortality?** The series carries no date of death and no onset
    date, so retrospective attribution of older deaths cannot be separated from more of this week's
    cases dying. Carried in the sd (0.162).

---

## 11. Self-check

`reasoning/code/late_reporting_selfcheck_2026-12-29.py` — **1464 checks, 0 failures**. It does not
import the nowcast; it re-reads the published CSV, the measured evidence JSON and the recorded
parameters JSON, and re-implements the model independently.

* **A** header matches the contract byte for byte **and matches the 2026-12-22 deliverable**;
  **18** data rows; **row ordering identical to 2026-12-22_full.csv**; DRC only; 9 rows per metric;
  one `unreported_this_week` and four each of the other two quantities per metric.
* **B** `forecast_date`, `anchor_date` and `current_week_ending` re-derived independently from
  `data/processed/DRC_numerical_data_daily.csv` and the calendar: 2026-12-29 / 2026-12-25 /
  2026-12-27, with anchor values 14 001 / 7 066; it asserts the anchor is a **Friday**, that
  `anchor_date < current_week_ending`, that the cohort week is **5/7 in the CSV**, that the
  2026-12-26 and 2026-12-27 rows **exist with blank confirmed columns** (pool 229 and recovered
  3 963 respectively), that the series ends at 2026-12-27, and that **2026-12-19 was back-filled to
  13 637 / 6 843**.
* **C** horizon labels `0`, `+1`…`+4` and `horizon_week_ending = current_week_ending + 7k`, checked
  literally against 2027-01-03 / 01-10 / 01-17 / 01-24.
* **D** every value is a 3-decimal fraction in [0, 1].
* **E** `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on every row.
* **F** `still_unreported` non-increasing in k **and** ≤ `unreported_this_week` at **all 19**
  quantile levels, both metrics; and both median identities within 0.030 at every horizon.
* **G** the model is re-implemented from `_late_params_2026-12-29.json` on a fresh seed (120 000
  draws), **including the horizon-0 cut mixture and both holiday terms**: pathwise identities hold
  to < 1 × 10⁻⁹, C_k is monotone pathwise, and every published quantile is reproduced to within
  **0.0017** (tolerance 0.012). It also re-derives `MU1_MULT` from the floor rule and the recorded
  readings, **asserts that `floor_binds` matches the arithmetic and that the floor does bind**,
  asserts that the μ₁ band spans both the most adverse window and the clean-baseline reading at full
  weight, re-derives both `w_slow` means from their four named components, and re-derives each of the
  three increments from its own factors (`0.10 × 0.50 × 0.50`, `(0.816 − 0.786) × 0.25 × 0.60`,
  `0.0747 × 0.20 × {0.55, 0.45}` with the two split shares summing to 1). It asserts
  `P_CUT = {6: 1.0}`, that availability is flagged observed, that the New Year term is confined to
  +1, that the weekend rule is recorded as **unused**, and that its shrink has moved to 0.90.
* **H** `still₊₄` is less than half the imported `w_never` on both metrics, and the recorded
  denominator string is the eventually-reported cohort — the mechanical proof that no
  `(1 − w_never)` factor is in the published path.
* **I** every current-outbreak figure in the params file is re-derived from the repository: the
  anchor pair, the 292 / 187 Mon–Fri flow as an explicit cumulative difference, **both** second-route
  weekend days read back out of the metadata fallback blocks with their sitrep numbers (N°226,
  N°227), the completed week (398 / 247) as their sum, `N = completed / M`, and the recorded d:c
  anomaly share against the measured one.
* **J** the evidence and params files describe the same week and the same source-file md5s, and
  those md5s still match the files on disk; the three recorded Little's-law readings are the
  measured ones; `most_adverse_window` is the minimum of them; the clean-baseline mean is the
  measured one; the vintage step is clean; the dump detector is zero on both windows; the dual-route
  reconciliation is **18 of 20**; `outdated_INSP_reports.csv` still has 5 entries; there are no
  monotonicity violations; the params file's recorded CSV md5 matches the file on disk; and both of
  the 2026-12-22 run's resolvable calls (the second-route Saturday, the horizon-0 bet) are recorded
  as having resolved correctly.
