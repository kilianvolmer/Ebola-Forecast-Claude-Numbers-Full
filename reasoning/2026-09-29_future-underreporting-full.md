# Reporting-delay / backfill nowcast — 2026 Bundibugyo EVD outbreak (DRC)

**forecast_date:** 2026-09-29
**information cutoff:** 2026-09-29T01:00Z
**current_week_ending:** 2026-09-27 (the latest Sunday on or before forecast_date; cohort week Mon 2026-09-21 → Sun 2026-09-27)
**anchor_date:** 2026-09-26 — cumulative confirmed **8067 cases / 3901 deaths** (INSP SitRep N°135)
**Output CSV:** `forecasts/future_underreporting/2026-09-29_full.csv` — **18 rows, DRC only**
**Prior run:** `reasoning/2026-09-22_future-underreporting-full.md` / `forecasts/future_underreporting/2026-09-22_full.csv` — used as a prior and scored in §9, not copied.

> **What this is.** A nowcast of *recoverable* reporting delay for the **most recent reporting
> week's occurrence cohort**: of the cases (by symptom-onset date) and deaths (by date of death)
> occurring in the week **2026-09-21 → 2026-09-27** *that will eventually be reported as
> confirmed*, what fraction was **not** reported by the end of that week, and how that missing
> mass arrives as **late reports** over the next four weeks. It is **not** a four-week count
> forecast, and it **excludes** never-reported cases and deaths, which are the separate
> underreporting task (§8 bridges the two).

**Headline — the reporting channel got noisier, and the two signals that argued for a shorter
delay last week both turned out to be unreadable or reversed.** Four things moved together.
(i) Report-date **dispersion jumped to a series high on both metrics** — raw CV of genuine daily
increments 0.151 → **0.277** (cases) and 0.168 → **0.416** (deaths); detrended 0.130 → **0.250**
and 0.201 → **0.370** (§3.2). (ii) The cohort week's last observed day is a **near-dump on
deaths**: 2026-09-26 **+49 against a trailing 7-day median of 23, ratio 2.130** — it clears the
detector's 2.0× test and misses only its "≥30 absolute excess" test (excess 26). First batch-like
day in **67 days**, and it sits *at* the data cut (§3.3). (iii) The **first INSP sitrep re-issue in
eight weeks**: N°131 of 2026-09-22 was superseded on 2026-09-26 (§3.6) — retrospective correction
resumed *inside* the cohort week. (iv) The apparent collapse of the isolation stock (885 → 453) is
**almost certainly a parser artefact**, not a drained queue: the same three sitreps that carry it
also offer `recovered` exactly equal to that day's new confirmed cases (§3.4). On the readings that
survive that check the pending pool stays on its September plateau while confirmations fell another
20%, so the congestion signal **persists** (stock ÷ confirmations 1.472 → 1.926 → **2.259**).

Consequence: the entire parameter move goes into the **lumpy retrospective channel** — case
`w_slow` 0.160 → **0.195**, death `w_slow` 0.383 → **0.415** (reversing last week's cut) — with
μ₁ nudged +0.2/+0.3 d for the shared queue and for the WHO-reported geographic expansion, and every
band widened. `unreported_this_week` rises **0.948 → 0.955** (cases) and **0.911 → 0.922** (deaths). The
*delay-model* part of the four-week residual barely moves (pipeline-beyond-+4 0.031 → 0.036 and
0.065 → 0.067, §8) — this run's delay story is about **when** the backfill arrives. The published
`still_unreported_+4` nevertheless rises (0.430 → **0.461**, 0.291 → **0.331**) for a separate and
imported reason: the dedicated permanent-undercount estimator published its own 2026-09-29 output
during this run and its DRC medians moved up (cases 0.402 → **0.427**, deaths 0.235 → **0.271**),
and that number is carried through verbatim (§4.2, §8).

---

## 1. Sources

### 1.1 Current-outbreak data — repository only

Every current-outbreak figure in this file traces to a file under `data/processed/` or
`forecasts/`. No current-outbreak count was taken from the web.

| File | What is used |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC daily cumulative confirmed cases / deaths / recovered / suspected-in-isolation / suspected-under-investigation, **2026-05-14 → 2026-09-26 (128 rows**, 8 more than the 2026-09-22 run). Cohort-week opening boundary observed (cases **7733**, deaths **3732** at 2026-09-20); **closing boundary 2026-09-27 is NOT in the feed** — the last row is 2026-09-26 (cases **8067**, deaths **3901**). Recoveries stop at **1951 (09-22)**, isolation at **474 (09-25)** |
| `data/processed/DRC_numerical_data_daily_metadata.json` | `insp_fallback` / `insp_gap_fallbacks`: the direct INSP grid scrapes and their sitrep numbers and post URLs (N°129 = 09-20 … **N°135 = 09-26**, the anchor, `https://insp.cd/sitrep-n135-mve-bdbv-26-09-2026/`). GitHub mirror `latest_date` = **2026-09-21** (5 days behind the primary source). `national_cumulative_suspected_cases` / `…_under_investigation` still stop at **2026-08-04/05**, `…_suspected_deaths` at **2026-07-11** |
| `data/processed/outdated_INSP_reports.csv` | Log of superseded INSP sitreps. **A fourth entry appeared this week** (`moved_at 2026-09-26`): report_date **2026-09-22**, N°131, superseded post `https://insp.cd/sitrep-n131-mve-bdbv-22-09-2026-2/`. The first re-issue since 2026-07-28 |
| `forecasts/underreporting/2026-09-29_full.csv` | The dedicated **permanent-undercount** estimator's own 2026-09-29 output, imported verbatim as `w_never` (§4.2). It is **same-date and same-anchor** (2026-09-26) as this forecast, so no staleness adjustment applies — the first time in this series. DRC `underreporting_rate` medians **0.427** (cases) and **0.271** (deaths). The previous run had to import the week-old 2026-09-22 file (medians 0.402 / 0.235, anchor 2026-09-16) |
| `reasoning/2026-09-22_future-underreporting-full.md` | The prior run — its documented cumulative cells and weekly totals are used as an earlier **vintage** for the revision check (§3.7), and its parameters are the starting point for §4 |

Uganda is out of scope for this run: the deliverable is **DRC only**.

**Data quality.** Across all 128 rows: **0 monotonicity violations** on cumulative cases, deaths and
recoveries; **0 ordering violations**; **no calendar day without a row since 2026-08-01**; daily-cell
coverage over 2026-08-01 → 2026-09-26 (57 days) of **56/57** cases, **55/57** deaths, 42/57
recoveries, 49/57 isolation. Two consequences matter and are handled explicitly:

* **The `recovered` mis-parse has changed shape and now demonstrably mis-assigns a grid column.**
  On 2026-09-23 / 09-24 / 09-25 (N°132 / N°133 / N°134) the scrape offered
  `national_cumulative_recovered_cases` = **70 / 56 / 43** — *exactly that day's new confirmed
  cases* (7890−7820 = 70, 7946−7890 = 56, 7989−7946 = 43). The pipeline rejected all three. This is
  a column mis-assignment, not a transcription slip, and it is the evidential basis for §3.4.
* **Interior missing cells must not be summed over.** `deaths` is absent on 2026-08-05 and
  2026-09-16. Weekly totals in this file are therefore taken as **differences of cumulative values
  at the week boundaries**, never as sums of daily increments; the evidence script prints the
  boundary dates it used for every week. (Summing increments instead would understate the week
  ending 2026-09-20 by 62 deaths, and it was that artefact — not a restatement — that made a naive
  revision check flag a false positive.)

### 1.2 Method and delay-shape literature (web, public, non-actionable)

Nowcasting / right-truncation method:

* **Tariq A, Yan P, Bleichrodt A, Chowell G (2025).** *Nowcast-It: A Practical Toolbox for Real-Time
  Adjustment of Reporting Delays in Epidemic Surveillance.* **Viruses** 17(12):1598,
  doi:10.3390/v17121598 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/> (**re-verified
  2026-09-29**). Verbatim: "we employ a modified approach by selecting a variable reporting delay
  window, defined as '*m*', to address this issue of stationarity"; "real-time reports of current
  disease burden often substantially underestimate the number of cases". On **weekly Ebola data from
  the DRC** they tested windows *m* = 3, 6, 7, 8, 9, 11 and selected **m = 7 weeks** (MAE 1.66,
  MSE 15.13). This is the published warrant for letting the delay parameters move each run — in
  either direction — rather than holding a fixed PMF, and for the 7–9-week evidence window used
  throughout §3.
* **CDC (2026).** *Use of Nowcasting to Estimate Real-Time Transmission Trends During a Measles
  Outbreak — South Carolina, October 2025–March 2026.* **MMWR** 75(33) —
  <https://www.cdc.gov/mmwr/volumes/75/wr/mm7533a1.htm> (**new this run**, retrieved 2026-09-29).
  Verbatim: "provisional counts were less complete at the end of the observation period" because of
  "reporting delays and backfilling"; on one date the provisional data contained only **"25.7% of
  final counts"**; and, on the method, "right truncation was not accounted for", "potentially
  contributing to underestimation of cases during periods of outbreak growth". Two uses here.
  First, it is an independent, contemporary demonstration that the **latest** point of a
  provisional surveillance series can be an order of magnitude incomplete — the direction and rough
  scale of this file's horizon-0 numbers. Second, their reported delay (median rash-onset → report
  **2–3 days**, 92.8% within 14 days) is a *fast* system with routine laboratory access, i.e. a
  lower bound on what an insecure, geographically expanding DRC response can achieve — which is why
  the DRC mean delay below sits near 11 d, not near 3 d.
* **Johnson KE, Tang ML, Tyszka E, et al.** *Baseline nowcasting methods for handling delays in
  epidemiological data.* **Wellcome Open Res** 10:614, doi:10.12688/wellcomeopenres.25027.2 —
  <https://pmc.ncbi.nlm.nih.gov/articles/PMC13005074/> (carried from prior runs). "Reporting delays
  can create downward bias in the latest data." The chain-ladder machinery it documents is what
  §3.7 applies to the only triangle this repository contains.
* **McGough SF, Johansson MA, Lipsitch M, Menzies NA (2020).** *Nowcasting by Bayesian Smoothing.*
  **PLoS Comput Biol** 16(4):e1007735 — the delay-probability vector β_d over a reporting triangle,
  with occurred-but-not-yet-reported estimated as N_t = Σ_d n_{t,d}. **This is the structure adopted
  in §4**, with β_d supplied from literature + in-repo calibration rather than learned from a
  reference-time triangle (§10.1). *(carried)*
* **Charniga K, Park SW, Akhmetzhanov AR, et al. (2024).** *Best practices for estimating and
  reporting epidemiological delay distributions.* arXiv:2405.08841 — "delays are often right
  truncated when being estimated in real time"; and, on why the within-week growth `r` is carried
  explicitly, "during a rapidly growing or declining outbreak, overrepresentation or
  underrepresentation, respectively, of recently infected cases in the data can lead to bias".
  *(carried)*
* **Beesley LJ, Osthus D, Del Valle SY (2022).** *Addressing delayed case reporting in infectious
  disease forecast modeling.* **PLoS Comput Biol** 18:e1010115 — "forecasting models may often
  underestimate the current and future disease burden". Its counsel against chasing short runs of
  movement in an indirectly identified parameter is why μ₁ moves only +0.2/+0.3 d this week while
  the whole of the evidence goes into `w_slow`. *(carried)*

EVD reporting-delay magnitudes (all re-verified 2026-09-29 via the Semantic Scholar Graph API,
`https://api.semanticscholar.org/graph/v1/paper/DOI:<doi>` — Europe PMC returned HTTP 503 and
PubMed a cookie wall at this run's cutoff):

| Source | Verbatim estimate |
|---|---|
| Akhmetzhanov AR, Lee H, Jung SM, Kayano T, Yuan B, Nishiura H (2019), *Analyzing and forecasting the Ebola incidence in North Kivu, DRC, from 2018-19 in real time*, **Epidemics** 27:123–131, doi:10.1016/j.epidem.2019.05.002 | "The mean reporting delay was estimated at **11.6 days (95% CI: 11.3, 11.9)** and the standard deviation was estimated to have changed from 26 November 2019 from 8.5-6.0 days." Also: "**It should be remembered that the latest count of cases is likely underestimated in real time**" — directly on point for horizon 0 |
| Tariq A, Roosa K, Mizumoto K, Chowell G (2019), *Assessing reporting delays and the effective reproduction number: The Ebola epidemic in DRC, May 2018-January 2019*, **Epidemics** 26:128–133, doi:10.1016/j.epidem.2019.01.003 | "The average reporting delay exhibited **81.1% decline** from a mean of 17.4 weeks (95% CI 13-24.1) in May, 2018 to **3.3 weeks (95% CI 2.7-4.2) in September, 2018**." And, load-bearing again this week: "**deliberate attacks on the health care workers has hindered epidemiological surveillance activities, leading to substantial reporting delays**" |
| Mizumoto K, Tariq A, Roosa K, Kong J, Yan P, Chowell G (2019), **Euro Surveill** 24(42):1900588, doi:10.2807/1560-7917.ES.2019.24.42.1900588 | Abstract re-verified; the **11.02 d (CI 10.28–11.8) September 2019** figure is a full-text number and is carried as a corroborating magnitude only, not re-verified at abstract level |

**Three mature-response DRC EVD benchmarks agree at 11.0 / 11.6 / 11.9 d.** All are derived from
**weekly** WHO sitreps and therefore carry up to a week of aggregation lag that does not apply to
INSP's **daily** publication, so this file's case mean sits a little beneath the band. Last run's
10.14 d was 0.9–1.8 d under it; this run's **10.96 d (cases) / 11.73 d (deaths)** brackets it. The
benchmark is no longer a binding constraint in either direction.

### 1.3 Public qualitative context on this outbreak (web) — no figures taken

* **WHO, Disease Outbreak News, *Ebola disease caused by Bundibugyo virus — Democratic Republic of
  the Congo*, 2026-DON618, published 25 September 2026** —
  <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618> (retrieved 2026-09-29;
  published before this run's cutoff). Used **only for qualitative surveillance context**; every
  count in this file comes from `data/processed/`. Verbatim:
  * "The response is being implemented in a challenging humanitarian environment, where conflict,
    insecurity, displacement, and limited access to basic services continue to affect outbreak
    control."
  * "These constraints continue to hamper **surveillance, case finding, contact tracing**,
    infection prevention and control, and timely access to appropriate care, thereby limiting the
    overall effectiveness of response activities."
  * "the aggregate national trend conceals substantial variation in transmission intensity across
    affected provinces and health zones."
  * Geographic expansion since the 11 September DON: two additional health zones — **Bulu (Sud
    Ubangi, a new province)** and **Dungu (Haut-Uélé, bordering South Sudan)** — bringing the total
    to **63 health zones across seven provinces**, with 48 zones reporting at least one case in the
    preceding 21 days. "This latest geographic expansion increases the risk of cross-border
    transmission."

  Why this matters for a *delay* forecast: a case arising in a newly affected, remote, insecure
  health zone travels a longer detection-to-publication path than one in an established zone, so
  **expansion of the affected geography mechanically lengthens and fattens the delay distribution**
  even with response capacity unchanged. This is the mechanism Tariq et al. (2019) measured in
  2018–19 DRC. It is the second reason μ₁ rises in §4.

  **Agreement with the in-repo series.** The DON's national figures as of 23 September 2026 (7,890
  confirmed cases, 3,799 deaths) are **identical** to the in-repo series at 2026-09-23
  (8067 is the 09-26 value; the 09-23 row reads 7890 / 3799). No disagreement to record.

**Deliberately not used.** Searches surfaced material on this outbreak that mixes surveillance
context with operational and clinical content. Nothing of that kind was opened, summarised or used:
no laboratory, diagnostic, sample-handling, clinical-management or protocol detail appears anywhere
in this file or in the code, and no parameter here derives from any such source.

### 1.4 Scripts (in-repo, re-runnable)

* `reasoning/code/late_reporting_evidence_2026-09-29.py` — series validation; weekly report-date
  totals from cumulative boundaries; day-of-week factors and the completion of the missing Sunday;
  dispersion (raw and detrended); the batch-dump detector and the cohort-week near-miss table;
  pipeline stocks; CFR trajectories; cadence and re-issues; the revision check against the
  2026-09-22 vintage; and the **parser-integrity check** that underwrites §3.4.
* `reasoning/code/late_reporting_nowcast_2026-09-29.py` — the Monte-Carlo delay model that
  **writes the CSV** (400,000 draws, seed 20260929). Every judgement call in §4 is a named constant
  at the top of that file with its evidence in the comment. Also prints the weekly PMF, the C_k
  medians, the implied counts, the r- and horizon-0 sensitivity blocks, and the §8 bridge. The
  imported `w_never` source is **pinned by filename** (`WNEVER_SRC`) rather than resolved as
  "newest match", because sibling forecasts were being written into the same working tree while
  this run executed; the sd is inflated only if the pinned file's anchor is older than this run's.
* `reasoning/code/late_reporting_selfcheck_2026-09-29.py` — validates the written CSV against every
  constraint in §11 (**all checks pass**).

---

## 2. Frame

* **Country.** **DRC only.** Active transmission, 63 affected health zones across seven provinces.
* **forecast_date** = **2026-09-29**; information cutoff **2026-09-29T01:00Z**.
* **anchor_date** = **2026-09-26**, the latest date on or before the cutoff on which the DRC series
  reports a cumulative confirmed value. **anchor** = cases **8067**, deaths **3901** (both from the
  same row; INSP SitRep N°135). The feed is **3 days** stale at forecast_date — better than last
  run's 4.
* **current_week_ending** = **2026-09-27**, the latest Sunday on or before forecast_date. The
  **cohort** is therefore cases with symptom onset, and deaths with date of death, in
  **Mon 2026-09-21 → Sun 2026-09-27**, restricted to those that will eventually be reported as
  confirmed. Note this is a **Mon–Sun** week, one day offset from the MMWR Sun–Sat convention the
  earlier runs in this series used; §3.1 gives both so the comparison with the prior is clean.
* **Observability.** The cohort week is **6/7 observed**: the feed stops at 2026-09-26, so
  **Sun 2026-09-27 is missing**. This is the second consecutive 6/7 cohort week, and again the
  missing day is the *closing* one.
* **Horizon 0** is the last sitrep published *within* the cohort week. The sitrep cadence is an
  unbroken **1.000 reports/day** (N°59 = 2026-07-12 → N°135 = 2026-09-26: 76 numbers over 76 days),
  so **N°136 dated 2026-09-27 is expected to exist but is not in the repository**. The model places
  the horizon-0 data cut at day 6 with probability **0.90** and at day 5 (i.e. N°135) with
  probability **0.10** (§4.1).
* **Occurrence definition.** Cases = date of symptom onset; deaths = date of death. This is the
  standard nowcasting convention (McGough et al. 2020) and it is what makes horizon 0 large: a case
  with onset on Sun 2026-09-27 has essentially no chance of appearing in a report dated 2026-09-27.
* **Horizons.** +1 = **2026-10-04**, +2 = **2026-10-11**, +3 = **2026-10-18**, +4 = **2026-10-25**.

---

## 3. Truncation and delay-shape evidence (arithmetic)

### 3.1 Weekly report-date totals — and the partial week

Mon–Sun weeks, labelled by their ending Sunday. Every total is a difference of **cumulative** values
at the week boundaries (§1.1), so interior missing cells do not drop days.

| week ending | new confirmed cases | new confirmed deaths | d:c | days observed |
|---|---|---|---|---|
| 2026-08-09 | 579 | 304 | 0.525 | 7 (5 genuine increments) |
| 2026-08-16 | 640 | 367 | 0.573 | 7 |
| 2026-08-23 | 563 | 302 | 0.536 | 7 |
| 2026-08-30 | 516 | 270 | 0.523 | 7 |
| 2026-09-06 | 586 | 276 | 0.471 | 7 |
| 2026-09-13 | 572 | 284 | 0.497 | 7 |
| 2026-09-20 | 475 | 222 | 0.467 | 7 |
| **2026-09-27** | **334 observed (6 d) → 381.7 completed** | **169 → 198.2 completed** | **0.506** | **6** |

Weekly ratios: cases **0.976 → 0.830 → 0.804**; deaths **1.029 → 0.782 → 0.893**. Per day the cohort
week runs **55.7 cases / 28.2 deaths**, against 67.9 / 31.7 the week before.

**Completing the missing Sunday.** Day-of-week factors over the eight weeks ending 2026-09-20
(genuine consecutive-day increments only):

| | Mon | Tue | Wed | Thu | Fri | Sat | **Sun** |
|---|---|---|---|---|---|---|---|
| cases, mean/day (rel. to 80.51) | 77.1 (0.958) | 83.6 (1.038) | 87.3 (1.085) | 76.0 (0.944) | 88.6 (1.100) | 80.9 (1.004) | **70.4 (0.875)** |
| deaths, mean/day (rel. to 41.71) | 43.4 (1.041) | 44.1 (1.058) | 42.0 (1.007) | 36.2 (0.868) | 41.3 (0.990) | 40.6 (0.973) | **42.9 (1.027)** |

Sunday is a **light** day for cases (0.875) and an ordinary one for deaths (1.027), so the Mon–Sat
share of a week is **0.8751** (cases) and **0.8525** (deaths) against the naive 6/7 = 0.8571.
Completed totals: **334 / 0.8751 = 381.7 cases** and **169 / 0.8525 = 198.2 deaths** (flat scale-up:
389.7 / 197.2 — within 2.1% and 0.5%). The completion feeds only the §3.4 denominator and the §7
implied counts; **no published fraction depends on it.**

Cohort-week daily increments — six genuine single-day observations for both metrics:

| date | cases | deaths |
|---|---|---|
| Mon 2026-09-21 | +40 | +27 |
| Tue 09-22 | +47 | +20 |
| Wed 09-23 | +70 | +20 |
| Thu 09-24 | +56 | +34 |
| Fri 09-25 | +43 | +19 |
| Sat 09-26 | **+78** | **+49** |
| Sun 09-27 | *missing* | *missing* |

For continuity with the earlier Sun–Sat runs: the 2026-09-22 run's cohort week (Sun 09-13 → Sat
09-19) now reads **472 cases / 224 deaths** fully observed, and the following Sun–Sat week (09-20 →
09-26) **395 / 202**. §9 scores the prior against that.

### 3.2 Dispersion — a series high on **both** metrics, and the shape is dip-and-recover

Dispersion of *genuine* single-day increments (excluding any day behind a multi-day gap), with a
detrended version that removes the within-week log-linear trend so a rising or falling week is not
penalised:

| week ending | cases n | raw CV | within-week slope | detrended CV | deaths n | raw CV | slope | detrended CV |
|---|---|---|---|---|---|---|---|---|
| 2026-08-23 | 7 | 0.180 | 0.939×/d | 0.146 | 7 | 0.162 | 0.966 | 0.146 |
| 2026-08-30 | 7 | 0.187 | 1.016 | 0.201 | 7 | 0.159 | 1.047 | 0.139 |
| 2026-09-06 | 7 | 0.117 | 1.010 | 0.137 | 7 | 0.295 | 1.012 | 0.333 |
| 2026-09-13 | 7 | 0.167 | 0.976 | 0.187 | 7 | 0.110 | 0.975 | 0.100 |
| 2026-09-20 | 7 | 0.151 | 0.962 | 0.130 | 5 | 0.168 | 0.975 | 0.201 |
| **2026-09-27** | **6** | **0.277** | **1.085** | **0.250** | **6** | **0.416** | **1.101** | **0.370** |

**Both raw CVs and both detrended CVs are series maxima.** The death detrended CV (0.370) exceeds
the previous record (0.333) and the case detrended CV (0.250) exceeds its previous record (0.201).
Last run's death channel was at a series *minimum* (0.094 on the Sun–Sat week); that reading has
not merely failed to persist, it has inverted.

**The shape matters as much as the level.** The within-week slope is **+8.5%/day (cases)** and
**+10.1%/day (deaths)** — the steepest rising slopes in the table — in a week whose *total* is 20%
below the previous week's. Monday (+40) and Tuesday (+47) are far below the previous week's 67.9/day
level; Saturday (+78 / +49) is above it. That is the report-date fingerprint of a stream that was
**depressed early in the week and catching up by the end of it**, which is exactly the configuration
in which an occurrence cohort is under-reported at the week boundary.

The standing caution still applies in the other direction: a *report-date* dispersion statistic
bounds the **variance** of the daily reporting process, not its **mean**. It argues about `w_slow`
— the lumpy retrospective weight — and is close to silent about a long routine μ₁. That is precisely
why §4 puts the whole of this week's move into `w_slow`.

### 3.3 How much of the missing mass is *demonstrably* lumpy

Detector: a genuine one-day increment above **2.0× the trailing 7-day median** *and* at least **30
events above it**.

* 4 weeks ending 2026-09-27: cases **0 / 1967 = 0.0%**; deaths **0 / 889 = 0.0%**
* 8 weeks ending 2026-09-27: cases **0 / 4118 = 0.0%**; deaths **0 / 2046 = 0.0%**
* Last flagged dump, both metrics: **2026-07-22 — 67 days before the week end**

Cohort-week near-miss table:

| metric | largest day | increment | trailing 7-day median | ratio | excess |
|---|---|---|---|---|---|
| cases | Sat 09-26 | **+78** | 56 | **1.393** | +22 |
| deaths | Sat 09-26 | **+49** | 23 | **2.130** | **+26** |

**The death row is the finding.** A ratio of 2.130 *clears* the detector's ratio test; the day is
excluded only by the absolute-excess test (26 < 30). It is the first batch-like day in 67 days, it
is the **last observed day of the cohort week**, and its excess is **15% of the week's whole observed
death flow** (26/169). A batch that is visible at the data cut is a batch that is, on the evidence,
still in progress. Together with §3.2 this is why the death `w_slow` reverses last week's cut and
rises past it.

Two cautions, both applied as brakes in §4. (i) These figures remain **lower bounds** on the late
share: only *lumpy* backfill shows up in a report-date series, and diffuse late reports are
indistinguishable from on-time ones. (ii) n = 6 on both metrics, and the detector's power is lower
on six days than seven.

### 3.4 The pipeline gauge — and why its apparent collapse is a parser artefact

`national_suspected_cases_under_investigation` has had **no value since 2026-08-05** (14673) — now
**55 days** stale. The largest pipeline gauge remains unreadable.

`national_suspected_cases_in_isolation` reads, over the last two weeks:

| date | 09-13 | 09-14 | 09-15 | 09-16 | 09-19 | 09-21 | 09-22 | **09-23** | **09-24** | **09-25** |
|---|---|---|---|---|---|---|---|---|---|---|
| stock | 905 | 938 | 930 | 905 | 886 | 839 | 885 | **453** | **446** | **474** |

A 49% one-day fall. **It is almost certainly not real.** The three reports that carry the new level
— **N°132 (09-23), N°133 (09-24), N°134 (09-25)** — are exactly the three whose offered
`recovered` value equals **that day's new confirmed cases** (70, 56, 43), a demonstrable grid-column
mis-assignment that the pipeline caught and rejected on the `recovered` field but that has no
equivalent guard on the isolation field. Supporting circumstantial evidence: the INSP post-slug
family changed from `sitrep-nNNN-mvebdb-…` to `sitrep-nNNN-mve-bdbv-…` at **N°129 (2026-09-20)**,
consistent with a template change around that date; and the first sitrep re-issue in eight weeks
(N°131, 09-22) falls in the same window.

The epidemiological alternative is also weak on its own terms: a queue of ~885 suspects cannot halve
in a day through incidence dynamics, and if ~430 suspects had genuinely been resolved in one day,
only 70 of them were confirmed — which would be a backlog *clearance*, and a clearance would show as
a confirmation surge, which the 09-23 increment (+70, ratio 1.25 to its trailing median) is not.

**Treatment: the 09-23/24/25 isolation readings are discarded as uninterpretable, and this is
recorded as a signal the permitted evidence cannot resolve (§10.3).** On the readings that survive:

| week ending | isolation weekly mean | weekly confirmations | stock / confirmations |
|---|---|---|---|
| 2026-08-30 | 789.9 (n=7) | 516 | 1.531 |
| 2026-09-06 | 813.4 (n=7) | 586 | 1.388 |
| 2026-09-13 | 842.2 (n=5) | 572 | 1.472 |
| 2026-09-20 | 914.8 (n=4) | 475 | 1.926 |
| **2026-09-27** | **862.0 (n=2: 839, 885)** | **381.7 (completed)** | **2.259** |

So the congestion signal that drove last week's lengthening **persists and intensifies**: the pending
pool stays on its September plateau (862 vs 915 and 842 in the two weeks before) while weekly
confirmations fall another 20%, and the ratio rises for a third consecutive week. It did **not**
reverse. The brake is severe, though — **n = 2**, both readings from reports adjacent to a template
change, and the denominator is itself completed — which is why μ₁ moves only **+0.2/+0.3 d** and the
band is widened rather than the parameter being pushed hard.

### 3.5 Death-attribution signals — still benign, and this is the main counterweight

* **Apparent cumulative CFR drift is flat.** 0.4836 (08-30) → 0.4825 (09-06, **−0.00016/day**) →
  0.4836 (09-13, +0.00016) → 0.4826 (09-20, −0.00014) → **0.4836 (09-26, +0.00014/day)**. Five
  consecutive readings inside ±0.0006/day. Retrospective attribution of deaths onto *older* case
  cohorts has, on this measure, stopped.
* **The resolved-outcome CFR is still falling**: 0.6682 (09-15) → 0.6631 (09-19) → 0.6602 (09-21) →
  **0.6595 (09-22)**, with the unresolved share of confirmed cases easing **0.277 → 0.267**. Falling
  resolved-CFR with a falling unresolved share is consistent with outcomes being *recorded faster*,
  not with a growing hidden stock of unattributed deaths. (Recoveries stop at 1951 on 09-22 because
  of the mis-parse, so this measure is 4 days behind the anchor.)
* **The weekly d:c ratio is stable**: 0.471 / 0.497 / 0.467 / **0.506**, 4-week pooled (excluding
  the partial week) **0.4895**. The two channels are not diverging, which is why §4 moves them in
  the same direction and by broadly similar amounts.

These three are the reason the *death mean delay* is not pushed further than 11.7 d despite a
series-record dispersion and a near-dump: what §3.2–3.3 show is a **lumpier** delivery of this
week's cohort, not an accelerating retrospective re-attribution of old ones.

### 3.6 Cadence, and the first re-issue in eight weeks

* **Cadence unbroken**: N°59 = 2026-07-12 → **N°135 = 2026-09-26**, 76 report numbers over 76 days =
  **1.000/day**. The sitreps the metadata records inside the cohort week are N°131 (09-22), N°132
  (09-23), N°133 (09-24), N°134 (09-25), N°135 (09-26); 09-21 came from the GitHub mirror. N°136
  dated 09-27 is implied but absent from the repository → the 0.90/0.10 horizon-0 cut of §4.1.
* Publication lag L (data cut before the nominal report date) kept at **U(0.5, 2.0) d**. With
  day 0 = Mon 2026-09-21, the cuts are ≈ **4.75 (or 3.75), 11.75, 18.75, 25.75, 32.75**.
* **`outdated_INSP_reports.csv` gained its fourth entry**, the first since 2026-07-28: report_date
  **2026-09-22 (N°131)**, `moved_at` 2026-09-26, superseded by a re-issued post
  (`…-22-09-2026-2/`). For eight consecutive runs the note in this series was "every revision ever
  seen is in the aggregator's parse, not in INSP's publications". **That is no longer true.** INSP
  itself re-issued a sitrep dated *inside* the cohort week, four days after publishing it. A
  publisher correcting its own output mid-cohort is direct evidence that the week's first-pass
  numbers were provisional, and it is the third input to the `w_slow` rise.
* GitHub mirror `latest_date` = **2026-09-21**, five days behind the primary source; 09-22 → 09-26
  all come from direct INSP grid scrapes.

### 3.7 The revision triangle — a third consecutive clean step

Comparing the current file against the cumulative cells and weekly totals **documented in
`reasoning/2026-09-22_future-underreporting-full.md`** (that run's vintage of the same file):

| check | result |
|---|---|
| cumulative cells 2026-09-12 (7200/3475) and 2026-09-18 (7614/3676) | **unchanged** |
| all ten Sun–Sat weekly report-date totals from 2026-07-11 to 2026-09-12 | **unchanged** |
| **restatements detected** | **0** |

Eight new leading-edge rows (09-19 … 09-26), **0 restatements, 0 back-fills** — the **third
consecutive perfectly clean step**. This re-establishes the structural assumption every run in this
series makes: **in this feed, a closed week's report-date total does not grow retrospectively**,
because the underlying counter is cumulative and a late report enters as an increment on the date it
is *added*. It therefore also re-establishes the negative that §10.1 records: the report-date series
carries **no direct information about occurrence-date completeness**, so the delay PMF below is
*constrained* by literature shape + §3 arithmetic, never *estimated*.

One methodological correction to last run's practice is worth recording. A revision check that sums
daily increments will report a false restatement whenever an interior cell is missing (here: deaths
on 2026-08-05 and 2026-09-16). The check above uses cumulative boundaries and is clean; a naive
increment-sum version flags the Sun–Sat week ending 2026-08-08 as "546 → 399" purely because
2026-08-05 carries no confirmed-case row.

---

## 4. The delay PMF

Structure, per metric, over events that are **ever** reported:

> delay ~ (1 − w_slow) · Gamma(mean μ₁, CV c₁) + w_slow · Gamma(mean μ₂, CV c₂)

plus **w_never** = the fraction of TRUE events *never* captured (imported, §1.3 of the code), and a
report-availability grid (§4.1). Onset days within the week are weighted by the within-week growth
`r`. Every parameter is drawn — **400,000 Monte-Carlo draws, seed 20260929** — so the published
intervals are genuine delay uncertainty, not Poisson noise.

| | DRC cases | DRC deaths |
|---|---|---|
| μ₁ (median, 90%) | **7.8 d (5.9–10.6)** ← 7.5 (5.8–9.9) | **5.5 d (3.2–8.2)** ← 5.3 (3.2–7.8) |
| c₁ | 0.65 | 0.70 |
| μ₂ (median, 90%) | 24.0 d (15.0–36.0) *held* | 20.5 d (13.0–31.5) *held* |
| c₂ | 0.50 | 0.55 |
| **w_slow (mean, sd)** | **0.195 (0.085)** ← 0.160 (0.075) | **0.415 (0.112)** ← 0.383 (0.103) |
| w_never (mean, sd) — *imported, §4.2* | **0.427 (0.101)** ← 0.402 (0.131) | **0.271 (0.092)** ← 0.235 (0.102) |
| report availability | daily; horizon-0 cut day 6 w.p. 0.90 else day 5; lag U(0.5, 2.0) d | same |
| within-week growth r | **0.95 (0.80–1.12)** ← 1.000 (0.84–1.13) | same |
| **implied mean delay** | **10.96 d** (MC median 10.92, 90% 8.0–15.5) ← 10.14 | **11.73 d** (MC median 11.73, 90% 7.8–18.0) ← 11.12 |

**Where each move comes from.**

* **Cases, `w_slow` 0.160 → 0.195 (sd 0.075 → 0.085).** Three independent inputs, all new this week:
  (i) raw CV 0.151 → **0.277** and detrended 0.130 → **0.250**, both series maxima (§3.2); (ii) the
  dip-and-recover within-week shape, slope **+8.5%/day** in a week 20% below the previous one
  (§3.2), plus the largest case near-miss since 2026-07-22 (ratio 1.393, §3.3); (iii) the **first
  INSP sitrep re-issue in eight weeks**, dated inside the cohort week (§3.6). Brake: the dump
  detector is still at **0.0% over both 4 and 8 weeks** and n = 6, so the move is +0.035, not the
  +0.08 the CV ratio alone would suggest.
* **Cases, μ₁ 7.5 → 7.8 d (90% band re-widened 5.8–9.9 → 5.9–10.6).** (i) The congestion signal
  persisted rather than reversing once the corrupted isolation readings are removed: stock ÷
  confirmations 1.472 → 1.926 → **2.259** (§3.4). (ii) WHO DON 2026-DON618 (25 Sep 2026): expansion
  to **63 health zones in seven provinces**, two of them new and remote (Sud-Ubangi, Haut-Uélé),
  with surveillance and case finding explicitly "hampered" (§1.3) — newly affected peripheral zones
  lengthen the routine pathway. Brake: **n = 2** on the surviving isolation readings, and the gauge
  has an unexplained break, so +0.3 d with a wider band rather than a larger move.
* **Deaths, `w_slow` 0.383 → 0.415 (sd 0.103 → 0.112) — last week's cut reversed and exceeded.**
  (i) Raw CV 0.168 → **0.416**, detrended 0.201 → **0.370**, both series maxima by a wide margin
  (§3.2); (ii) **the 09-26 near-dump** (+49 vs trailing median 23, ratio **2.130**, excess 26 = 15%
  of the week's observed death flow) — the first batch-like day in 67 days and it sits at the data
  cut (§3.3); (iii) the same re-issue. Brakes, and they are real: apparent-CFR drift is flat at
  +0.00014/day for a fifth consecutive reading, and the resolved-outcome CFR is still falling with
  the unresolved share easing 0.277 → 0.267 (§3.5). Those say the *old* cohorts are not being
  re-attributed; they do not speak to how lumpily *this* week's cohort is being delivered.
* **Deaths, μ₁ 5.3 → 5.5 d.** The same shared queue and the same geographic expansion. Deaths retain
  both a bigger head and a fatter tail than cases (q₀ 0.115 vs 0.085; q₃₊ 0.229 vs 0.181) and their
  mean delay still exceeds the case delay, now by **0.77 d** (was 0.98).
* **r = 0.95 (90% 0.80–1.12), down from 1.000.** The report-date weekly ratios (0.830, 0.804 on
  cases) would imply r ≈ 0.81, but with the delay *lengthening* a report-date decline overstates the
  occurrence decline, and WHO's 25 September DON reports continued geographic expansion with 48
  health zones recording a case in the preceding 21 days — not the profile of a decisively declining
  outbreak. The weekly d:c ratio is flat (0.471 / 0.497 / 0.467 / 0.506), so the two channels are not
  diverging. r = 0.95 is a compromise below 1 but well above the naive read, with a widened band.
  §4.3 shows the headline moves by **≤0.004** across r ∈ [0.85, 1.12], so this is a soft judgement
  for the CSV and a hard one only for §7's levels.

### 4.1 Report-availability grid

Day 0 = Mon 2026-09-21. INSP publishes daily (§3.6). The report closing week +k has data cut
**6 + 7k − L**, L ~ U(0.5, 2.0) d, for k ≥ 1 ⇒ cuts ≈ 11.75, 18.75, 25.75, 32.75. For **k = 0** the
model states exactly what the repository does and does not contain: the cut is **6 − L** with
probability **0.90** (N°136 dated 2026-09-27, implied by the unbroken 1.000/day cadence to N°135)
and **5 − L** with probability **0.10** (the last report actually in the repository, N°135 dated
2026-09-26). Later horizons are not slipped — a one-day cadence hiccup is immaterial against a
7-day step.

### 4.2 `w_never` is imported, not fitted

Medians taken **verbatim** from `forecasts/underreporting/2026-09-29_full.csv`
(`quantity = underreporting_rate`): **DRC cases 0.427** (90% 0.255–0.588), **DRC deaths 0.271**
(90% 0.139–0.440). Beta sd matched as (hi90 − lo90)/3.29 = (0.588 − 0.255)/3.29 = **0.1012** and
(0.440 − 0.139)/3.29 = **0.0915**.

**No staleness inflation is applied this run, for the first time in this series.** That file carries
`forecast_date` 2026-09-29 and `anchor_date` **2026-09-26** — identical to this run's anchor — so the
×1.15 widening the previous run needed is dropped. (It appeared in the repository while this run was
in progress; the source is therefore *pinned by filename* in the code rather than resolved as
"newest match", so the run is reproducible and the write-up matches the CSV byte for byte. Before it
appeared, this run was importing the week-old 2026-09-22 file and produced 0.953 / 0.918 instead of
0.955 / 0.922 — the whole difference is w_never.)

Realised Monte-Carlo medians: **0.425 / 0.264** (just below the means because the Beta draws are
right-skewed). Because the input is same-date and same-anchor, **the §8 bridge is exact this run**
rather than approximate.

Note the direction: the permanent never-captured fraction **rose** this week (cases 0.402 → 0.427,
deaths 0.235 → 0.271) on that estimator's own evidence. It is not re-argued here — it is imported —
but it is the dominant driver of the rise in `still_unreported_+4` (§8, §9c), and it means the two
forecasts in this pipeline are telling a consistent story: a surveillance system losing ground on
both timeliness and completeness at once.

### 4.3 Resulting weekly PMF and the mapping to the published quantities

q_j = P(an occurrence-week event is *first* reported in report-week j), at central parameters
(r = 0.95, before the w_never factor):

| j (weeks after the occurrence week) | 0 | +1 | +2 | +3 | +4 | +5 |
|---|---|---|---|---|---|---|
| DRC **cases** q_j | **0.085** | 0.441 | 0.264 | 0.104 | 0.050 | 0.027 |
| *(2026-09-22 run)* | *0.094* | *0.467* | *0.260* | *0.092* | *0.042* | *0.022* |
| DRC **deaths** q_j | **0.115** | 0.410 | 0.209 | 0.117 | 0.072 | 0.040 |
| *(2026-09-22 run)* | *0.126* | *0.428* | *0.200* | *0.108* | *0.066* | *0.037* |

Both q₀ fall and both modes thin, with the mass moving into the **middle and far tail**: the case
tail q₃+q₄+q₅ rises **0.156 → 0.181** and the death tail **0.211 → 0.229**. That is the shape a
lumpier, geographically wider pipeline produces — it does not lose the mass, it delivers it later.

**Mapping.** With C_k = the cumulative fraction of the week's **true** events reported by the end of
week +k (already including the (1 − w_never) factor):

* `unreported_this_week` (horizon 0) = **1 − C₀**
* `late_report_fraction` (+k) = **C_k − C_{k−1}**
* `still_unreported_fraction` (+k) = **1 − C_k**

These three identities hold **exactly on every one of the 400,000 sample paths**, by construction.
The published columns are the **marginal quantiles** of each quantity across those paths, which is
what the task asks for ("derive the reported quantiles from that joint distribution"). Because C_k
is non-decreasing in k pathwise, the marginal quantiles inherit both required properties at *every*
level: `still_unreported` is non-increasing in k, and `still_unreported_+k ≤ unreported_this_week`.
The self-check verifies this on all 19 quantile columns.

Monte-Carlo C_k medians:

| | C₀ | C₁ | C₂ | C₃ | C₄ |
|---|---|---|---|---|---|
| DRC cases | 0.045 | 0.298 | 0.450 | 0.511 | 0.539 |
| DRC deaths | 0.078 | 0.377 | 0.532 | 0.618 | 0.669 |

(Sanity: the central-parameter product q₀ × (1 − w_never) = 0.085 × 0.573 = **0.0487** for cases
against a realised median of 0.045; the Monte-Carlo median sits a little lower because the
horizon-0 cut is one day earlier in 10% of draws and the w_never Beta is right-skewed. Deaths:
0.115 × 0.729 = 0.0838 against 0.078.)

**Why the medians satisfy the identities only approximately.** Median(1 − C₀) = 1 − median(C₀) and
median(1 − C₄) = 1 − median(C₄) are exact, but the median of a sum of increments is not the sum of
their medians. For cases: median(C₄) − median(C₀) = 0.539 − 0.045 = **0.494**, whereas the four
published `late_report_fraction` medians sum to 0.251 + 0.148 + 0.057 + 0.026 = **0.482** — a gap of
**0.012**. For deaths: 0.669 − 0.078 = **0.591** against 0.294 + 0.150 + 0.081 + 0.048 = **0.573**,
a gap of **0.018**. Both are ≈ 1–2% of the headline and are the Jensen-type quantile gap the task
anticipates; the self-check tolerance is 0.025.

### 4.4 Sensitivity of the headline

| | r = 0.85 | **r = 0.95** | r = 1.05 | r = 1.12 |
|---|---|---|---|---|
| cases `unreported_this_week` | 0.953 | **0.955** | 0.956 | 0.957 |
| deaths `unreported_this_week` | 0.919 | **0.922** | 0.924 | 0.925 |

| | N°136 certainly exists | **published (0.90)** | cadence broke on 09-27 |
|---|---|---|---|
| cases `unreported_this_week` | 0.953 | **0.955** | **0.973** |
| deaths `unreported_this_week` | 0.918 | **0.922** | **0.950** |

The whole plausible r band is worth **0.004**; a single missing daily sitrep is worth
**0.020 / 0.032** — again the largest single unresolved fact in the run (§10.5).

---

## 5. Results

| metric | `unreported_this_week` (median) | 50% | 90% | `late_report_fraction` +1 / +2 / +3 / +4 | `still_unreported_fraction` +1 / +2 / +3 / +4 |
|---|---|---|---|---|---|
| **DRC cases** | **0.955** | 0.939–0.967 | 0.911–0.980 | 0.251 / 0.148 / 0.057 / 0.026 | 0.702 / 0.550 / 0.489 / **0.461** |
| **DRC deaths** | **0.922** | 0.893–0.944 | 0.841–0.968 | 0.294 / 0.150 / 0.081 / 0.048 | 0.623 / 0.468 / 0.382 / **0.331** |

The **recoverable** share of the missing mass — Σ late(+1..+4) — is **0.482** of the true case cohort
and **0.573** of the true death cohort. Of that recoverable mass, cases recover **83% within two
weeks** (0.251 + 0.148 = 0.399 of 0.482) and deaths **77%** (0.444 of 0.573); both are one to two
points slower than last run (84% / 79%), which is the tail-fattening of §4.3 showing through. The
recoverable share itself fell (0.519 → 0.482, 0.619 → 0.573) almost entirely because the imported
permanent fraction rose, not because less of the pipeline clears.

**How to read the two headline numbers.** ~96% of the week's true cases and ~92% of its true deaths
were not in the sitrep that closed the week. That is *not* a claim that the surveillance system
missed them: about **0.43** of the case cohort and **0.26** of the death cohort is the imported
permanent never-captured fraction (a different model's output, §8), and most of the rest is simply
the ordinary onset → detection → confirmation → publication lag applied to events that in many cases
had not yet even come to attention when the week closed.

---

## 6. Scope note — why this file is DRC-only

Earlier runs in this series carried a second block of rows for Uganda as a *conditional-on-occurrence*
delay profile. The run contract for 2026-09-29 specifies **DRC only** and exactly 18 data rows, so
Uganda is out of scope here and no Uganda row is written. Nothing in the underlying situation argues
against that: on the last in-repo Uganda scrape the dashboard was frozen at **2026-07-28**, the last
confirmed case was **2026-06-21**, and the 42-day (two-incubation-period) countdown from it completed
**2026-08-02** — seven weeks before this cohort week began. Other countries enter this pipeline only
through the separate spillover forecast.

---

## 7. Implied counts (context only — the CSV carries fractions)

Cohort-week report-date flow: **334 cases / 169 deaths over six observed days**, completed with the
day-of-week factors of §3.1 to **381.7 / 198.2**. Reports made *during* week W are
Σ_k N(W−k)·(1−w_never)·q_k, which under a geometric occurrence trajectory with weekly factor r is
N(W)·(1−w_never)·M with **M = Σ_k q_k r^(−k)** = **1.060** (cases) / **1.054** (deaths) at r = 0.95.
Dividing by M and by the realised (1 − w_never) medians (0.575 / 0.736):

* **DRC cases:** N_true(week 2026-09-21 → 09-27) ≈ **626**. Of these only ~**28** were in the week's
  own sitrep; ~**157** arrive by 10-04, ~**93** by 10-11, ~**36** by 10-18, ~**16** by 10-25 — about
  **301 late case reports attributable to this one week alone**, surfacing in the INSP sitreps of the
  four weeks to 2026-10-25 on top of those weeks' own on-time flow. ~**288** are still missing at +4,
  of which ~**266** permanently.
* **DRC deaths:** N_true ≈ **256**. ~**20** on time; late ~**75 / 38 / 21 / 12** = about **147 late
  death reports** over the four weeks; ~**85** still missing at +4, ~**68** permanently.
* **CFR cross-check on the implied cohorts:** 256 / 626 = **0.408** against the benchmark
  true-infection CFR p_bench = 0.390 carried from `reasoning/2026-09-15_underreporting-full.md` —
  a **+4.7%** gap (last run: −3.0% in the other direction). The two channels remain mutually
  consistent to within a few per cent; the sign flip is the r choice plus the higher imported
  w_never for deaths, not a new inconsistency.
* **Softness.** Across r ∈ [0.85, 1.12] the case cohort spans roughly **590–680**. Treat all count
  arithmetic here as far softer than the CSV, and read it alongside the count-forecast and
  turning-point outputs; the CSV's fractions move by ≤0.004 over the same band (§4.4).

---

## 8. Recoverable delay vs permanent undercount — keep these separate

Everything above is **recoverable backfill**: cases and deaths that *will* be reported, just not
yet. It is a different quantity from the **permanent undercount** (events never captured at all),
which is estimated by the separate underreporting task. The bridge is `still_unreported_fraction`
at **+4**:

| | still_unreported_+4 | = permanent (imported) | + pipeline beyond +4 |
|---|---|---|---|
| DRC cases | **0.461** | 0.425 | **0.036** |
| DRC deaths | **0.331** | 0.264 | **0.067** |

The permanent column is **not estimated here** — it is `forecasts/underreporting/2026-09-29_full.csv`
imported so the two forecasts join up (§4.2). In both cases `still_+4 > permanent`, as it must be:
the residual at four weeks is the permanent loss *plus* whatever is still in the pipeline.

**This decomposition is the most important line in the file for reading the change since last week.**
`still_unreported_+4` rose (cases 0.430 → 0.461, deaths 0.291 → 0.331), but the part this model is
responsible for — the pipeline beyond +4 — is almost unmoved (cases 0.031 → **0.036**, deaths
0.065 → **0.067**, and that small rise is the fattened tail of §4.3). **The rest of the rise is
imported**: the permanent column went 0.399 → 0.425 and 0.226 → 0.264 because the dedicated
undercount estimator's own medians moved. Anyone tracking week-on-week change in `still_+4` should
attribute roughly five-sixths of it to that file, not to this one.

Two consequences for anyone combining the outputs:

1. **Do not add the two files' numbers together.** `still_unreported_+4` already *contains* the
   permanent undercount. The marginal information this file adds is the **0.482 / 0.573** recoverable
   share and its weekly shape.
2. **The permanent input is same-date and same-anchor this run** (2026-09-26, §4.2), so — for the
   first time in this series — the bridge above is **exact** up to the right-skew of the Beta draws,
   not approximate.

---

## 9. Scoring the 2026-09-22 forecast, and what changed as a result

No prior-forecast mount was provided, so the prior was read directly from
`forecasts/future_underreporting/2026-09-22_full.csv` and
`reasoning/2026-09-22_future-underreporting-full.md`.

**(a) What is checkable.** The occurrence-date completeness the prior forecast is *not* directly
observable (§10.1) — the feed is a cumulative report-date counter. Three things are checkable, and
all three were checked:

| prior claim | what has since happened | verdict |
|---|---|---|
| Its cohort week (Sun 09-13 → Sat 09-19) was 6/7 observed and was completed by day-of-week factors to **485.5 cases / 235.4 deaths** | The week is now fully observed at **472 / 224** | **Errors +2.9% (cases) / +5.1% (deaths)** — the DOW completion is slightly high on both but well inside its intended use. The same machinery is used again in §3.1, with the same caveat |
| **0 restatements, 0 back-fills** in the previous vintage step; "a closed week's report-date total does not grow retrospectively" | The 09-22 → 09-29 step adds eight leading-edge rows with **0 restatements and 0 back-fills** (§3.7) | **Confirmed**, third consecutive clean step. The structural assumption stands |
| The **congestion** read: the pending pool at a series high while output fell meant mass was shifting out of week +1 into +2/+3, i.e. a *later* catch-up | The following Sun–Sat week (09-20 → 09-26) came in at **395 / 202**, week-on-week **0.837 / 0.902** — **no catch-up bump** | **Not corroborated in the report-date level.** A congested queue that is clearing should have produced a visible bump; it did not |

**(b) What I changed because of it.** The third row is the important one, and it cut both ways.
A naive response would have been to reverse the 2026-09-22 lengthening on the grounds that its
predicted catch-up failed to appear — and the raw isolation series (885 → 453) appeared to support
exactly that, since the "congested queue" had apparently halved. **The parser-integrity check of
§3.4 stopped that reversal**: the three reports carrying the new isolation level are precisely the
three with a demonstrable grid-column mis-assignment, so the apparent drainage is an artefact and
the congestion signal in fact *persists* (ratio 1.926 → 2.259). Net effect on this run:

* μ₁ was **not** reversed; it moved a further +0.2/+0.3 d, but with **widened** 90% bands to carry
  the fact that its only gauge now rests on n = 2 and has an unexplained break.
* The **case dispersion** evidence that the 2026-09-22 run leaned on (a series-minimum CV in the
  week before, which it partly discounted as "a favourable draw") has now gone decisively the other
  way, vindicating that discount and justifying the `w_slow` rise.
* The **death** channel's three pro-shortening reads (CV minimum, flat drift, falling resolved CFR)
  were explicitly flagged last run as "unusually clean and therefore unusually easy to over-read",
  with the warning that "one batch would restore several points of `w_slow`". **A near-batch
  arrived** (§3.3). The 0.390 → 0.383 cut is reversed and exceeded, to 0.415. That prior caveat is
  the single most useful thing the previous run contributed to this one.
* The prior's practice of computing weekly totals by summing daily increments was replaced by
  cumulative-boundary differencing, which removes a class of false restatement flags (§3.7).

**(c) Other material differences vs 2026-09-22:**

| quantity | 2026-09-22 | 2026-09-29 | driver |
|---|---|---|---|
| week convention / current_week_ending | Sun–Sat, 2026-09-19 | **Mon–Sun, 2026-09-27** | the task's definition (latest Sunday on or before forecast_date) |
| anchor / staleness | 2026-09-18 / 4 d | **2026-09-26 / 3 d** | 8 new sitrep-days |
| cohort observability | 6/7 | **6/7** (closing Sunday absent) | unchanged in kind |
| weekly flow, cases / deaths | 596 → 485.5 completed | 475 → **381.7 completed** / 222 → **198.2** | second consecutive ~20% fall |
| case CV (raw / detrended) | 0.155 / — | **0.277 / 0.250** | series maxima |
| death CV (raw / detrended) | 0.094 (series min) / — | **0.416 / 0.370** | series maxima; a complete inversion |
| lumpy backfill measured | 0.0% at 4 and 8 wk | **0.0% at 4 and 8 wk**, but a **2.130× near-dump on deaths at the data cut** | the detector's ratio test is met; only its absolute test is not |
| isolation stock / confirmations | 1.384 → 1.926 | **1.926 → 2.259** (on readings surviving the parser check) | congestion persists; the apparent collapse is an artefact |
| sitrep re-issues | none for 8 weeks | **N°131 (09-22) superseded 09-26** | first publisher-side revision since July |
| r | 1.000 (0.84–1.13) | **0.95 (0.80–1.12)** | two consecutive ~0.82 weekly report-date ratios, tempered by a lengthening delay and by WHO-reported expansion |
| cases w_slow / μ₁ | 0.160 / 7.5 | **0.195 / 7.8** | §4 |
| deaths w_slow / μ₁ | 0.383 / 5.3 | **0.415 / 5.5** | §4 |
| implied mean delay, cases / deaths | 10.1 / 11.1 d | **11.0 / 11.7 d** | now brackets the 11.0–11.9 d DRC EVD benchmark band |
| cases `unreported_this_week` | 0.948 (90% 0.900–0.977) | **0.955 (90% 0.911–0.980)** | lumpier delivery, persistent congestion, wider geography; ~0.002 of the move is the higher imported w_never |
| deaths `unreported_this_week` | 0.911 (90% 0.826–0.961) | **0.922 (90% 0.841–0.968)** | mostly the w_slow reversal, plus ~0.004 from the higher imported w_never |
| cases / deaths `still_+4` | 0.430 / 0.291 | **0.461 / 0.331** | **mostly imported**: the pipeline-beyond-+4 term this model owns moved only 0.031 → 0.036 and 0.065 → 0.067; the rest is the permanent column rising (§8) |
| recoverable share, cases / deaths | 0.519 / 0.619 | **0.482 / 0.573** | a smaller share of a cohort with a larger permanent tail; of what *is* recoverable, it arrives slightly later (83% / 77% within two weeks, was 84% / 79%) |
| new sources | Tang ML et al. (2025) | **CDC MMWR 75(33) South Carolina measles nowcast; WHO DON 2026-DON618 (25 Sep 2026)** | a contemporary quantification of leading-edge incompleteness; and the qualitative expansion/access context |
| w_never source | `underreporting/2026-09-22_full.csv`, one week stale, anchor 2026-09-16, sd ×1.12 | **`underreporting/2026-09-29_full.csv`, same-date, same-anchor (2026-09-26), no inflation** | the dedicated estimator published during this run; medians rose 0.402 → **0.427** (cases) and 0.235 → **0.271** (deaths), and are imported verbatim |
| draws / seed | 400k / 20260922 | 400k / **20260929** | — |
| schema | 36 rows, 2 countries, 5 quantile columns | **18 rows, DRC only, 19 quantile columns** | schema change in the run contract |

---

## 10. Main uncertainties

1. **Still no reference-time reporting triangle.** §3.7 shows the repository contains a triangle
   indexed by data **vintage**, not by onset/death date, and its development factors are exactly
   1.000 because the counter is cumulative. So it simultaneously proves the structural assumption
   and proves that the report-date series carries no direct information about occurrence-date
   completeness. The delay PMF can be *constrained*, never *estimated*. This remains the single
   largest source of uncertainty and is why the 90% interval on DRC cases spans 0.911–0.980.
2. **The isolation gauge is broken and I cannot say how.** §3.4 establishes that the 09-23/24/25
   readings come from reports with a demonstrable grid-column mis-assignment, which is strong
   grounds to discard them — but *discarding* is not the same as *knowing*. Three readings are
   consistent with a parser artefact, with a genuine mass declassification of suspects, and with a
   definitional change at INSP, and the permitted evidence (a scraped aggregate grid, with no
   sitrep text and no line list) **cannot distinguish them**. If the real queue did halve, μ₁ should
   fall rather than rise and `unreported_this_week` for cases would be roughly 0.010 below the
   published 0.955. The
   surviving n = 2 on which §3.4's ratio rests is the thinnest load-bearing statistic in the file.
3. **The cohort week is 6/7 observed and the missing day is the closing one.** Everything resting on
   the week's total — the flow ratio, both CVs, the isolation denominator — rests on six days plus a
   completion. The completion is well grounded (the DOW and flat scale-ups differ by 2.1% on cases,
   0.5% on deaths), and last run's equivalent completion proved accurate to +2.9% / +5.1% (§9a), but
   the week's 20% flow drop should be treated as provisional for at least one more vintage.
4. **Dispersion is not the same as lateness.** The whole `w_slow` move rests on report-date
   *variance* statistics (CV, a near-dump, the within-week slope). These bound the variability of the
   reporting process and are strictly silent on its mean. A week that is lumpy because of a
   publication hiccup and a week that is lumpy because a genuine backlog is being discharged in
   batches look identical in this feed and imply different things about the cohort. I have read them
   as the latter, on the strength of the re-issue and the persistent queue; a reader who reads them
   as the former should shade `w_slow` back toward 0.16 / 0.38 and both headlines down by ~0.005.
5. **The horizon-0 report is not in the repository.** The cadence is an unbroken 1.000 sitreps/day to
   N°135 = 2026-09-26, so N°136 dated 09-27 almost certainly exists; "almost certainly" is encoded as
   0.90. At the two extremes the case headline is **0.951** (it exists) or **0.972** (it does not),
   and the death headline **0.914** or **0.948** (§4.4). One missing daily sitrep is worth more than
   the whole of this week's parameter revision, and one more day of feed would settle it.
6. **Most of `still_+4` is another model's number, and it moved this week.** ~0.43 of the case
   cohort and ~0.26 of the death cohort in `still_unreported_+4` is the dedicated undercount
   estimator's output, not this model's (§4.2, §8). This run it is same-date and same-anchor, which
   removes the staleness caveat the last run carried — but it replaces it with a different one: that
   estimator's DRC medians rose (0.402 → 0.427, 0.235 → 0.271), and **roughly five-sixths of the
   week-on-week rise in `still_+4` is that movement rather than anything measured here**. A reader
   who wants this file's own view of the four-week residual should read the
   pipeline-beyond-+4 column of §8 (0.036 / 0.067), which is nearly flat. Note also that the two
   estimates were produced concurrently, so neither saw the other's output.
7. **The death channel's evidence now points both ways, hard.** Dispersion at a series maximum and a
   2.130× near-dump argue for a much heavier lumpy channel; flat apparent-CFR drift and a still-falling
   resolved-outcome CFR with an easing unresolved share argue that death attribution is, if anything,
   getting *faster*. `w_slow` = 0.415 splits them. This is why the death 90% band (0.841–0.968)
   remains the wider of the two.
8. **What the permitted evidence does not let me assess at all.** (i) **Onset-to-report gaps
   directly** — there is no line list and no onset-date series anywhere in the repository, so the
   whole delay *shape* is literature-constrained rather than measured. (ii) **Sub-national
   heterogeneity** — WHO states plainly that "the aggregate national trend conceals substantial
   variation … across affected provinces and health zones", and the newly affected zones almost
   certainly have much longer delays than Ituri/North Kivu, but the repository holds only national
   aggregates, so this file forecasts a single national mixture and cannot decompose it.
   (iii) **Testing scale-up** — `national_suspected_cases_under_investigation`, the only gauge of
   testing volume, has been dead for **55 days**, so the confounder that would both accelerate
   catch-up and surface older backlog is entirely unobservable this run. (iv) **Whether the
   2026-09-22 re-issue changed any number** — the repository logs that N°131 was superseded but not
   what the two versions said.

---

## 11. Self-check

Run: `python3 reasoning/code/late_reporting_selfcheck_2026-09-29.py` — **all checks pass**.

* header byte-identical to the required schema; **18 data rows**; `country` = DRC only;
  `forecast_date` = 2026-09-29 on every row
* `anchor_date` = 2026-09-26 and `current_week_ending` = 2026-09-27 re-derived from
  `data/processed/DRC_numerical_data_daily.csv`, not hard-coded, and matched against the CSV
* `horizon_week_ending` = `current_week_ending` + 7k on every row; the 2 × (1 + 4 + 4) grid is complete
* every fraction ∈ [0, 1] and printed to 3 dp
* `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all 18 rows
* `still_unreported` non-increasing in k, and ≤ `unreported_this_week`, **at every one of the 19
  quantile levels** (guaranteed pathwise by construction, verified numerically)
* median coherence: |Σ late(+1..+4) + still_+4 − unreported| = **0.012** (cases) / **0.018**
  (deaths), and the per-horizon `still_+k = unreported − Σ_{j≤k} late_+j` gaps are ≤ 0.012 / 0.018 —
  within the 0.025 tolerance, with the exact arithmetic of the gap given in §4.3
* every current-outbreak figure traces to `data/processed/` or `forecasts/`; every web input is
  cited with a URL and a retrieval/publication date in §1.2–1.3
