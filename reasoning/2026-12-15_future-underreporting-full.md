# Reporting-delay / backfill nowcast — 2026 Bundibugyo EVD outbreak (DRC)

**forecast_date:** 2026-12-15
**information cutoff:** 2026-12-15T00:00Z
**current_week_ending:** 2026-12-13 (the latest Sunday on or before forecast_date; cohort week Mon 2026-12-07 → Sun 2026-12-13)
**anchor_date:** 2026-12-12 — a **Saturday** — cumulative confirmed **13 210 cases / 6 598 deaths** (INSP sitrep N°212)
**Output CSV:** `forecasts/future_underreporting/2026-12-15_full.csv` — **18 rows, DRC only** (md5 `9c4f84c4357b45880c4296ff11e37b98`)
**Code:** `reasoning/code/late_reporting_evidence_2026-12-15.py` (measures only) · `reasoning/code/late_reporting_nowcast_2026-12-15.py` (**produces every CSV value**) · `reasoning/code/late_reporting_selfcheck_2026-12-15.py` (**1400 checks, 0 failures**). Machine-readable outputs: `reasoning/code/_late_evidence_2026-12-15.json`, `reasoning/code/_late_params_2026-12-15.json`. Interpreter `/usr/bin/python3` with numpy 2.5.3 / scipy 1.18.1 (scipy installed at run time; the repo image ships without it).
**Prior run:** `forecasts/future_underreporting/2026-12-08_full.csv` / `reasoning/2026-12-08_future-underreporting-full.md` — scored in §9 and used as a prior, not copied. No `prior_forecasts/` mount was provided, so the in-repo prior round was read directly.

> **What this is.** A nowcast of *recoverable* reporting delay for the **most recent reporting
> week's occurrence cohort**: of the cases (by symptom-onset date) and deaths (by date of death)
> occurring in **2026-12-07 → 2026-12-13** *that will eventually be reported as confirmed*, what
> fraction was **not** reported by the end of that week, and how that missing mass arrives as
> **late reports** over the four following weeks. It is **not** a four-week count forecast, and it
> **excludes** never-reported cases and deaths — those are the separate underreporting task.

---

## Headline — one new, dated delay generator; one old signal that half-reversed

**1. The frame repeats last week's shape.** `anchor_date` = **Sat 2026-12-12** is again one day
short of `current_week_ending` = **Sun 2026-12-13**, so the cohort week is observed **6/7**
(**370 cases / 214 deaths**, all clean single-day increments) and the horizon-0 report is again a
bet (§4.3).

**2. The week's one genuinely new input is not in the repository — it is an access blackout.**
Al Jazeera, 11 December 2026: fighting in Ituri cut **seven health zones** off from humanitarian aid
for **about two weeks**, during which health workers could not monitor ~1 000 contacts or carry out
safe burials. A dated, geographically bounded blackout overlapping the cohort week is a *delay*
generator, not only an undercount generator: those events get reported once access resumes. It is
priced as a named, deliberately conservative increment to `w_slow`
(**0.10 × 0.50 × 0.50 = +0.025**, §4.2).

**3. The in-repo data corroborate a truncated feed edge — for the first time in weeks.** The anchor
Saturday runs **−21.1 % (cases) / −40.3 % (deaths)** *below* its day-of-week expectation, against
**+33.4 % / +31.2 % above** last week (§3.3). Thu+Fri are +5.0 % / +18.9 %, so the deficit sits on
the single most recent reported day — the right-truncation signature, not a pipeline-wide slowdown.

**4. The congestion gauge's sub-1 reading is settled as a baseline artefact.** The 2026-12-08 run
flagged that a second sub-1 reading should trigger reconsideration of the `μ₁` floor. Re-measuring
the *same* gauge against every available baseline week (**§3.5b**, new this week) gives Mon–Sat
multipliers from **0.582 to 1.480**: the reading is driven by the baseline, not the current state.
The six clean pre-congestion baselines average **1.199** — *above* 1. The floor is therefore
**held**, and `μ₁` is held at 8.2 / 5.9 d.

**5. Last week's death signal half-reversed.** Mon–Sat d:c **0.638 → 0.578** (rank 9 of 11, back
inside the range); the excess over the previous four weeks' mean d:c falls from **+40.4** to
**+4.1** deaths; and the 2026-12-08 run's implied death flow **over**-predicted this week's realised
flow by **+13.3 %**. But the complete week ending 2026-12-06 *confirmed* d:c **0.637** over all
seven days, death dispersion is now the highest of ten blocks, and safe burials were disrupted in
the cut-off zones. The two legs are of similar size and opposite sign, so the death weight is
**held exactly** at 0.475 with a wider sd.

**6. Net effect, on the same denominator and the same code: cases 0.922 → 0.924, deaths
0.908 → 0.908.** The case move is entirely the access increment (+0.0024 of a +0.0024 parameter
effect); the death channel is unchanged by construction.

---

## 1. Sources

### 1.1 Current-outbreak data — repository only

Every current-outbreak figure in this file traces to a file under `data/processed/` or
`forecasts/`. No current-outbreak count was taken from the web; the ECDC figures in §1.3 are
**corroborations** of the in-repo series, never inputs.

| File | What is used |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC daily cumulative confirmed cases / deaths / recovered / suspected-in-isolation, **2026-05-14 → 2026-12-12 (204 rows**, 7 more than the 2026-12-08 run). The cohort week is bounded on the left by **2026-12-06 (cases 12 840, deaths 6 384)** and runs to the anchor **2026-12-12 = 13 210 / 6 598**, i.e. **6 of 7 days of flow**, all clean single-day increments. **2026-12-13 is absent — beyond the anchor, not a gap.** 2026-11-02 is still absent, as are confirmed values at 2026-10-07 / 10-08 |
| `data/processed/DRC_numerical_data_daily_metadata.json` | `github` block: the mirror reaches **2026-12-12** on all four live columns — level with the anchor, so **no cohort-week day is parser-only**. `insp_fallback`: **N°212 = 2026-12-12**, `https://insp.cd/sitrep-n212-mve-bdbv-12-12-2026/`, pdf `…/SitRep_N212_12-12-2026_VF.pdf` — **not a `corrigé`**, the first non-re-issued anchor in four weeks. `insp_gap_fallbacks`: 22 entries, **no new entry** (last 2026-10-23). `github_parser_conflicts`: **11 → 18**, seven new, all inside the cohort week — reconciled and classified in §3.7b. `national_cumulative_suspected_cases` / `…_under_investigation` still stop at **2026-08-04 / 2026-08-05** |
| `data/processed/outdated_INSP_reports.csv` | Log of superseded INSP sitreps. **Still 5 entries — no new one, for a tenth consecutive week.** Most recent remains report_date 2026-10-01, N°140, i.e. **72 days** before the anchor |
| `forecasts/underreporting/2026-12-08_full.csv` | The sibling permanent-undercount estimator's most recent output **at run time** (the 2026-12-15 file did not yet exist; the code prefers it and falls back). **Used only for the legacy-basis reconciliation (§5) and one context line in §7; it enters no published value.** DRC `underreporting_rate` medians **0.453** (cases), **0.284** (deaths). md5 `ad0e74336c707e8efe5411b631117689`. The sibling's 2026-12-15 file (medians 0.452 / 0.275) appeared afterwards — see the postscript to §5 |
| `forecasts/future_underreporting/2026-12-08_full.csv`, `reasoning/2026-12-08_future-underreporting-full.md`, `reasoning/code/_late_params_2026-12-08.json` | The prior round. Its documented cells and aggregates are the earlier **vintage** for the revision check (§3.8); its floor call, its `w_slow` calls, its `r`, its weekend factors and its implied cohort sizes are scored in §9 |

Uganda is out of scope: the deliverable is **DRC only**.

**Data quality.** Across all 204 rows: **0 monotonicity violations** on cumulative cases, deaths and
recoveries; **0 ordering violations**. Publication coverage over the 42 days before the cohort
Sunday is **41 of 42** — the single gap is Monday 2026-11-02, not a weekend day. Feed staleness at
forecast_date is **3 days** (3 in each of the last four runs).

**Weekly totals are differences of cumulative values at the week boundaries**, never sums of daily
increments, so interior gaps cost resolution, never mass.

### 1.2 Method and delay-shape literature (web, public, non-actionable)

Carried from earlier runs in this series; nothing newer at this cutoff bears on the parameters.

* **McGough SF, Johansson MA, Lipsitch M, Menzies NA (2020).** *Nowcasting by Bayesian Smoothing.*
  **PLoS Comput Biol** 16(4):e1007735 — the delay-probability vector β_d over a reporting triangle,
  with occurred-but-not-yet-reported estimated as N_t = Σ_d n_{t,d}. **This is the structure in §4**,
  with β_d supplied from literature + in-repo calibration rather than learned from a reference-time
  triangle (§10).
* **Tariq A, Yan P, Bleichrodt A, Chowell G (2025).** *Nowcast-It: A Practical Toolbox for Real-Time
  Adjustment of Reporting Delays in Epidemic Surveillance.* **Viruses** 17(12):1598,
  doi:10.3390/v17121598 — "real-time reports of current disease burden often substantially
  underestimate the number of cases"; on **weekly Ebola data from the DRC** it selected a
  **7-week** delay window. The published warrant for carrying mass out to +5 weeks and beyond.
* **Johnson KE, Tang ML, Tyszka E, et al.** *Baseline nowcasting methods for handling delays in
  epidemiological data.* **Wellcome Open Res** 10:614 (v2, 2026), doi:10.12688/wellcomeopenres.25027.2
  — right-truncation of primary events "can create a misleading impression of declining trends in
  recent data". §3.3 is the direct test, and **this week it fires**.
* **Charniga K, Park SW, Akhmetzhanov AR, et al. (2024).** *Best practices for estimating and
  reporting epidemiological delay distributions.* arXiv:2405.08841 — the reason the within-week
  growth `r` is carried explicitly rather than folded into the delay.
* **Beesley LJ, Osthus D, Del Valle SY (2022).** *Addressing delayed case reporting in infectious
  disease forecast modeling.* **PLoS Comput Biol** 18:e1010115 — its counsel against chasing short
  runs of movement in an indirectly identified parameter is why the Little's-law weight is still
  0.40 and why the weekend-factor rule was not rewritten last week (§9 scores that call).

**Magnitude benchmarks for a mature DRC EVD response** (carried, unchanged):

| Source | Verbatim estimate |
|---|---|
| Akhmetzhanov et al. (2019), **Epidemics** 27:123–131 | "The mean reporting delay was estimated at **11.6 days (95 % CI 11.3, 11.9)**" |
| Tariq et al. (2019), **Epidemics** 26:128–133 | mean delay fell to **3.3 weeks (95 % CI 2.7–4.2)** by Sept 2018; attacks on health workers "hindered epidemiological surveillance activities, leading to substantial reporting delays" |
| Mizumoto et al. (2019), **Euro Surveill** 24(42):1900588 | **11.02 d (CI 10.28–11.8)**, September 2019 |

Those three agree at **11.0 / 11.6 / 11.9 d**. All derive from **weekly** WHO sitreps and so carry
aggregation lag that INSP's **daily** publication does not. This run: **11.31 d (cases) / 12.84 d
(deaths)** at central parameters (Monte-Carlo medians 11.27 / 12.66), against 10.92 / 12.65 last
run. The case figure is inside the benchmark band; the death figure sits above it, which is the
intended consequence of the death `w_slow` held at 0.475 (§4.2).

**Note on the Tariq 2019 entry.** It is carried every week as a magnitude benchmark; this week it is
also the *mechanism* reference for §4.2 — attacks on health workers and insecurity producing
"substantial reporting delays" is precisely the event documented in §1.3 below.

### 1.3 Public qualitative context on this outbreak (web) — no figures taken as inputs

* **ECDC, dated update 10 December 2026** —
  <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-10> (retrieved
  2026-12-15). "As of 9 December 2026", DRC has reported a total of **12 956 confirmed cases,
  including 6 445 related deaths** (data up to **8 December**). That **matches the repository
  exactly** at 2026-12-08 (12 956 / 6 445). Eight provinces affected; **69 of 178 health zones**.
  **Contact follow-up 81.6 %** of identified contacts in the affected provinces, from **81.2 %** on
  3 December and 85.1 % on 26 November — a small recovery, still far short of the 95 % threshold.
  Data are "**under continuous review and harmonisation**"; gaps in epidemiological information and
  limited contact follow-up mean the outbreak is "**likely larger than currently reported**".
* **ECDC index of dated updates** —
  <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026> (retrieved 2026-12-15). The
  most recent update is **10 December**; data behind it stop at 8 December. ECDC's own lag is ~2
  days, so the independent feed corroborates **cohort day 2 only**, and says nothing about days 3–7.
* **Al Jazeera, 11 December 2026** —
  <https://www.aljazeera.com/news/2026/12/11/dr-congo-ebola-cases-top-13000-as-insecurity-plagues-affected-areas>
  (retrieved 2026-12-15). **This is the week's one substantive new input.** Reported, at the
  population-health level: fighting in **Ituri cut seven health zones off from humanitarian aid for
  about two weeks**, during which health workers could not monitor **around 1 000 contacts** or
  carry out **safe burials**; attacks on health facilities and staff are making the outbreak harder
  to control; **tracking patients in conflict-affected areas is difficult and the true toll could be
  much higher than reported**; **North Kivu now accounts for more than half of new cases** while
  Ituri remains the epicentre; the outbreak spans **eight of 26 provinces** and four affected
  provinces have had no cases for 42 days. Its headline ("cases top 13 000") is consistent with the
  repository, which crosses 13 000 at 2026-12-09 (13 037). **No count from this article is used as
  an input**; it drives one named parameter increment (§4.2) and nothing else.
* **Africa CDC, reported 15 November 2026** —
  <https://www.aljazeera.com/news/2026/11/15/africa-cdc-says-ebola-outbreak-in-dr-congo-still-not-under-control>
  (carried): most new cases arise **outside known contact lists**, many deaths occur **in the
  community**, and surveillance and contact tracing in Ituri are constrained by **insecurity and
  restricted access**. The 11 December report is the dated, bounded instance of exactly this.
* **WHO**: no Disease Outbreak News later than **DON622 (23 October 2026)** was reachable at this
  cutoff; a search for December-dated WHO material returned nothing newer. The surveillance
  indicators carried from DON622 — national contact follow-up 79.7 % against a 95 % threshold, and
  most recent deaths occurring in communities (307 of 482 = **63.7 %**) — remain the most recent of
  their kind.
* **Low-confidence context, used nowhere.** A search-result summary of a WHO EPI-WIN epidemiological
  update dated 12 November 2026
  (`https://cdn.who.int/media/docs/default-source/crs-crr/epi-win-bvd-epi-update-12-nov.pdf`)
  reports a population-level **test positivity of 12 % in epi week 45**. The document was **not
  opened**, the figure is **not re-verified**, it predates the cohort by four weeks, and it enters
  **no parameter**. It is noted only because it is the sole public indicator of testing intensity,
  which the repository cannot show (§10.4). A search-result summary of the same ECDC update also
  reports Ituri at 28 of 36 health zones; that count informs the *reasoning* behind
  `ACCESS_SHARE_NATIONAL` (§4.2) and is already haircut by the credibility factor.

**Agreement check.** Zero disagreements between the web sources and the repository this week: the
ECDC dated update reproduces the repository's cumulative pair exactly at 2026-12-08, and the
Al Jazeera headline is consistent with the repository crossing 13 000 on 2026-12-09. The one
standing disagreement is historical and recorded in §3.7 (the 314-death harmonisation batch), where
the repository's value is the one used.

---

## 2. Frame

* **Country.** **DRC only.** Eight provinces, **69 of 178 health zones** (ECDC, 10 Dec 2026).
* **forecast_date** = **2026-12-15** (a Tuesday); information cutoff **2026-12-15T00:00Z**.
* **anchor_date** = **2026-12-12**, the latest date on or before the cutoff on which the DRC series
  reports a cumulative confirmed value. **anchor** = cases **13 210**, deaths **6 598** (same row,
  INSP N°212). The feed is **3 days** stale at forecast_date.
* **current_week_ending** = **2026-12-13**, by the task's definition: *the latest Sunday on or
  before `forecast_date`*. `forecast_date` is Tuesday 2026-12-15, so that Sunday is 2026-12-13.
  **The anchor does not enter this choice**, and the spec explicitly allows the week to extend past
  `anchor_date`. The week is **not** shortened or rolled back to 2026-12-06 to make it complete:
  (a) the task defines `current_week_ending` from `forecast_date`; (b) `horizon_week_ending` must
  equal `current_week_ending + 7k`; (c) rolling back would re-forecast a cohort already published
  last round. The self-check re-derives 2026-12-13 from the calendar.
* **The cohort** is cases with symptom onset, and deaths with date of death, in
  **Mon 2026-12-07 → Sun 2026-12-13**, restricted to those that will eventually be reported as
  confirmed.
* **Observability.** The cumulative counter spans Sun 2026-12-06 → Sat 2026-12-12, so **6 of 7 days
  of flow** are observed by differencing (**370 cases / 214 deaths**), every one a clean single-day
  increment. The cohort **Sunday is unobserved**. Two consequences, both explicit: the **horizon-0
  cut is a bet** (§4.3), and the **implied-count block must complete the week** with the Sunday
  factor (§4.7, §7). *The published fractions do not depend on the completion at all.*
* **Horizon 0** is the last sitrep published *within* the cohort week. If the Sunday report
  (N°213, dated 2026-12-13) exists, the cut is day 6; if not, day 5. §4.3 sets **P(day 6) = 0.98**.
* **Occurrence definition.** Cases = date of symptom onset; deaths = date of death. This is what
  makes horizon 0 large: a case with onset on Sun 2026-12-13 has essentially no chance of appearing
  in a report dated 2026-12-13.
* **Horizons.** +1 = **2026-12-20**, +2 = **2026-12-27**, +3 = **2027-01-03**, +4 = **2027-01-10** —
  verified in code as `current_week_ending` + 7k.

---

## 3. Evidence

All of §3 is produced by `reasoning/code/late_reporting_evidence_2026-12-15.py`, which sets no
parameter and writes `reasoning/code/_late_evidence_2026-12-15.json`.

### 3.1 Weekly report-date totals (differences of cumulative values)

| week ending | cases | deaths | d:c | days | mean suspect pool | gauge = pool ÷ cases |
|---|---|---|---|---|---|---|
| 2026-10-04 | 487 | 224 | 0.460 | 7 | 841.0 | 1.727 |
| 2026-10-11 | 463 | 233 | 0.503 | 5 | 953.1 | 2.059 |
| 2026-10-18 | 486 | 221 | 0.455 | 7 | 917.1 | 1.887 |
| 2026-10-25 | 508 | 285 | 0.561 | 7 | 1052.8 | 2.073 |
| 2026-11-01 | 472 | 239 | 0.506 | 7 | 1004.4 | 2.128 |
| 2026-11-08 | 458 | 228 | 0.498 | 6 | 1015.7 | 2.218 |
| 2026-11-15 | 442 | 239 | 0.541 | 7 | 1323.3 | 2.994 |
| 2026-11-22 | 454 | 239 | 0.526 | 7 | 1950.7 | 4.297 |
| 2026-11-29 | 480 | 250 | 0.521 | 7 | 1180.0 | 2.458 |
| **2026-12-06** | **474** | **302** | **0.637** | **7** | 1116.4 | 2.355 |
| **2026-12-13 (cohort, Mon–Sat only)** | **370** | **214** | **0.578** | **6** | 1064.3 | 2.877 |

The row that matters most for scoring is the **now-complete** week ending 2026-12-06: **474 / 302**,
d:c **0.637**. Last week only its Mon–Sat block (392 / 250, d:c 0.638) was visible, and the run
raised the death `w_slow` on it. The complete week **confirms** the signal; §3.6 shows it has since
eased, not vanished.

**Like-for-like blocks** (the cohort week is 6/7, so Mon–Sat is the comparable view):

| Mon–Sat | 11-15 | 11-22 | 11-29 | 12-06 | **12-13 (cohort)** |
|---|---|---|---|---|---|
| cases | 386 | 389 | 432 | 392 | **370** (−7.4 % vs the previous four blocks' mean 399.8) |
| deaths | 214 | 217 | 224 | 250 | **214** (−5.4 % vs their mean 226.2) |
| **d:c** | 0.554 | 0.558 | 0.519 | 0.638 | **0.578** (rank **9 of 11**) |

Mon–Fri: cases 318, deaths 191, d:c **0.601** (last week 0.685).

**Cohort-week daily increments** (Mon 2026-12-07 → Sat 2026-12-12; Sunday unobserved):

| date | dow | cases | deaths | pool | recovered |
|---|---|---|---|---|---|
| 2026-12-07 | Mon | +48 | +32 | 1013 | 3637 |
| 2026-12-08 | Tue | +68 | +29 | 1073 | 3658 |
| 2026-12-09 | Wed | +81 | +50 | 1082 | 3671 |
| 2026-12-10 | Thu | +68 | +50 | 1053 | 3683 |
| 2026-12-11 | Fri | +53 | +30 | 1083 | 3715 |
| **2026-12-12** | **Sat (anchor)** | **+52** | **+23** | 1082 | 3721 |
| 2026-12-13 | Sun | — | — | — | — |

### 3.1b Weekend factors — re-estimated, and the rule's bias direction has flipped

| week ending | Sat cases / factor | Sun cases / factor | Sat deaths / factor | Sun deaths / factor |
|---|---|---|---|---|
| 2026-11-15 | 60 / 0.920 | 56 / 0.870 | 36 / 1.011 | 25 / 0.701 |
| 2026-11-22 | 59 / 0.894 | 65 / 1.003 | 35 / 0.962 | 22 / 0.608 |
| 2026-11-29 | 64 / 0.870 | 48 / 0.667 | 31 / 0.803 | 26 / 0.696 |
| **2026-12-06** | 90 / 1.490 | **82 / 1.255** | 43 / 1.039 | **52 / 1.248** |
| 2026-12-13 (cohort) | 52 / 0.818 | — | 23 / 0.602 | — |

Summary over the whole window (n = 12 Saturdays, 11 Sundays): Sat medians 0.907 (cases) / 0.954
(deaths) → shrunk **0.930 / 0.965**; Sun medians 1.003 / 0.944 → shrunk **1.002 / 0.958**
(last week 0.985 / 0.910). Observed spans: Sat 0.573–1.564 / 0.597–2.042; Sun 0.667–1.496 /
0.608–1.436.

### 3.1c Five views of the trend (parameter `r`)

| view | cases | deaths |
|---|---|---|
| Mon–Sat like-for-like | 370/392 = **0.944** | 214/250 = 0.856 |
| Mon–Fri like-for-like | 318/302 = **1.053** | 191/207 = 0.923 |
| two weeks, Mon–Sat | (370/432)^½ = **0.925** | 0.977 |
| Mon–Sat vs the previous four Mon–Sat blocks' mean | **0.926** | 0.946 |
| four complete weeks on the previous four, per week | (1850/1924)^¼ = **0.990** | 1.014 |
| **mean of the five** | **0.968** | 0.943 |

The Mon–Fri case view is the outlier *for a known reason*: its base, last week's Mon–Fri 302, was
itself depressed by the +90 Saturday that followed it. The other four average **0.946**.

### 3.2 Day-of-week factors (increment ÷ that week's mean daily increment)

Estimated on the complete weeks **before** the cohort week (n = 9; n = 8 excluding the congested
week to 2026-11-22):

| | Mon | Tue | Wed | Thu | Fri | Sat | Sun |
|---|---|---|---|---|---|---|---|
| cases, all | 0.983 | 0.993 | 1.074 | 0.979 | 0.882 | **1.065** | 1.025 |
| cases, excl. 11-22 | 0.967 | 0.907 | 1.079 | 1.018 | 0.917 | **1.085** | 1.028 |
| deaths, all | 1.009 | 1.027 | 1.036 | 0.992 | 0.919 | **1.093** | 0.924 |
| deaths, excl. 11-22 | 0.999 | 0.980 | 1.030 | 0.981 | 0.950 | **1.101** | 0.959 |

### 3.3 Dispersion and the trailing edge — **right-truncation at the feed edge, this week**

Mon–Fri dispersion (five single days, like-for-like):

| week ending | cases | CV | deaths | CV |
|---|---|---|---|---|
| 2026-11-22 | 72, 109, 67, 43, 39 | 0.380 | 37, 48, 37, 37, 23 | 0.218 |
| 2026-11-29 | 69, 66, 68, 87, 78 | 0.107 | 35, 37, 39, 35, 47 | 0.115 |
| 2026-12-06 | 60, 58, 66, 67, 51 | **0.096** | 40, 40, 47, 49, 31 | 0.153 |
| **2026-12-13** | 48, 68, 81, 68, 53 | **0.186** | 32, 29, 50, 50, 30 | **0.253** |

Case CV ranks **8 of 10** (was the lowest of nine last week); death CV is the **highest of ten**
(range 0.102–0.253).

**Trailing edge** of the cohort Mon–Sat block against its own day-of-week expectation (implied week
mean from the observed six days, so the missing Sunday cannot contaminate it):

| metric | dow set | week mean | Thu+Fri | Fri | **Sat (= anchor)** |
|---|---|---|---|---|---|
| cases | all weeks | 61.91/d | exp 57.6, obs 60.5 → **+5.0 %** | exp 54.6, obs 53 → −2.9 % | exp 65.9, obs 52 → **−21.1 %** |
| cases | excl. congested | 61.95/d | exp 59.9, obs 60.5 → +0.9 % | exp 56.8, obs 53 → −6.7 % | exp 67.2, obs 52 → **−22.6 %** |
| deaths | all weeks | 35.22/d | exp 33.7, obs 40.0 → **+18.9 %** | exp 32.4, obs 30 → −7.3 % | exp 38.5, obs 23 → **−40.3 %** |
| deaths | excl. congested | 35.42/d | exp 34.2, obs 40.0 → +17.0 % | exp 33.7, obs 30 → −10.9 % | exp 39.0, obs 23 → **−41.0 %** |

Last week the same test read **+33.4 % / +31.2 %** (cases) and **−4.9 % / −6.3 %** (deaths) at the
anchor Saturday, and the run used that to argue *against* raising `μ₁`. The sign has reversed, and
the deficit is **concentrated on the single most recent reported day** while Thu+Fri run at or above
expectation. That is the shape of a thin reporting edge, not of a pipeline that has slowed
throughout — which is why it is priced as weight on the slow pathway (§4.2) rather than as `μ₁`.

### 3.4 Lumpy-backfill detector (ratio ≥ 2.0× trailing-7-day median **and** excess ≥ 30)

| metric | 4-week window | 8-week window | cohort's largest day |
|---|---|---|---|
| cases | 0 / 1778 = **0.00 %** | 0 / 3522 = **0.00 %** | Wed 2026-12-09 **+81** vs trailing median 67 → ratio 1.209 (fail), excess +14 (fail) → **no flag** |
| deaths | 0 / 1005 = **0.00 %** | 0 / 1924 = **0.00 %** | Thu 2026-12-10 **+50** vs median 43 → ratio 1.163 (fail), excess +7 (fail) → **no flag** |

Cleaner than last week, when Sat 2026-12-05 (+90) passed the *excess* leg. The largest single-day
death increment after the 314-death batch of 2026-10-30 is **52 (2026-12-06)**; the batch remains
unabsorbed as a lump at **43 days**.

### 3.5 The congestion gauge (Little's law, W = L/λ)

| window | pool then → now | confirmations then → now | multiplier |
|---|---|---|---|
| Mon–Fri vs wk to 2026-11-15 | 1180.2 → 1060.8 (−10.1 %) | 326 → 318 (−2.5 %) | **0.921** |
| Tue–Fri vs wk to 2026-11-15 | 1312.5 → 1072.8 (−18.3 %) | 274 → 270 (−1.5 %) | **0.829** |
| Mon–Sat vs wk to 2026-11-15 | 1263.7 → 1064.3 (−15.8 %) | 386 → 370 (−4.1 %) | **0.879** |
| Mon–Sat week on week (vs 12-06) | 1140.8 → 1064.3 (−6.7 %) | 392 → 370 (−5.6 %) | 0.988 |
| Mon–Fri week on week (vs 12-06) | 1165.2 → 1060.8 (−9.0 %) | 302 → 318 (+5.3 %) | 0.865 |

Mean of the three pre-episode windows **0.876** (spread 0.092; last week 0.984, spread 0.177).

The suspect pool inside the cohort week is **flat and smooth**: 1013 → 1082 (+6.8 %), CV **0.024**,
largest one-day fall **−29** (against −963 four weeks ago). `national_suspected_cases_under_investigation`
has been frozen since 2026-08-05 — **129 days** — so testing/case-finding *volume* stays
unobservable.

### 3.5b **New this week:** the same gauge against every baseline week

| baseline week ending | pool then → now (Mon–Sat) | confirmations | **Mon–Sat multiplier** | Mon–Fri |
|---|---|---|---|---|
| 2026-12-06 | 1140.8 → 1064.3 | 392 → 370 | 0.988 | 0.865 |
| 2026-11-29 | 1177.7 → 1064.3 | 432 → 370 | 1.055 | 1.050 |
| 2026-11-22 (congested) | 1921.8 → 1064.3 | 389 → 370 | **0.582** | 0.590 |
| 2026-11-15 (the "pre-episode" base) | 1263.7 → 1064.3 | 386 → 370 | **0.879** | 0.921 |
| 2026-11-08 | 1025.6 → 1064.3 | 388 → 370 | 1.088 | 1.121 |
| 2026-11-01 | 1011.7 → 1064.3 | 407 → 370 | 1.157 | 1.160 |
| 2026-10-25 | 1052.8 → 1064.3 | 412 → 370 | 1.126 | 1.018 |
| 2026-10-18 | 913.8 → 1064.3 | 389 → 370 | 1.224 | 1.277 |
| 2026-10-11 | 962.8 → 1064.3 | 375 → 370 | 1.120 | 1.074 |
| 2026-10-04 | 831.8 → 1064.3 | 428 → 370 | **1.480** | 1.305 |

The multiplier spans **0.582 to 1.480** depending only on which week is called the baseline. The six
clean pre-congestion baselines (2026-10-04 … 2026-11-08) average **1.199** Mon–Sat and **1.159**
Mon–Fri. The week ending 2026-11-15 already carried an elevated pool (Mon–Sat 1263.7 against
~1010–1050 in late October), so it sits *inside* the congestion build-up and measuring against it
biases the multiplier **down**. §4.1 uses this to settle the floor question the 2026-12-08 run
left open.

### 3.6 Death-attribution signals — the signal eased but did not vanish

| | 11-15 | 11-22 | 11-29 | **12-06** | **12-13** |
|---|---|---|---|---|---|
| Mon–Sat d:c | 0.554 | 0.558 | 0.519 | **0.638** | **0.578** |
| Mon–Fri d:c | 0.546 | 0.552 | 0.524 | **0.685** | **0.601** |
| recoveries Mon–Fri /day | 23.6 | 26.2 | 21.0 | **28.8** | **20.6** |

Cumulative series anchored on the anchor weekday:

| | 11-14 | 11-21 | 11-28 | **12-05** | **12-12** |
|---|---|---|---|---|---|
| cumulative CFR | 0.4895 | 0.4915 | 0.4916 | 0.4963 | **0.4995** |
| CFR drift /day | +0.000286 | +0.000286 | +0.000014 | **+0.000671** | **+0.000457** |
| resolved-outcome CFR | 0.6436 | 0.6402 | 0.6400 | 0.6378 | **0.6394** |
| unresolved share | 0.2395 | 0.2323 | 0.2319 | 0.2218 | **0.2188** |

**Arithmetic on the excess.** At the *previous* week's Mon–Sat d:c (0.638) the cohort's 370 cases
imply 236.1 deaths; 214 were reported — a **deficit of −22.1**. At the previous four weeks' mean
Mon–Sat d:c (0.567) they imply 209.9 — an **excess of +4.1**. Last week the same two calculations
gave **+46.6** and **+40.4**. The level signal has essentially normalised. What has *not* normalised:
the death trailing edge (−40.3 %, §3.3), death dispersion (CV 0.253, highest of ten), the CFR drift
(+0.000457/day, second largest of nine), and the fact that the outcome-ascertainment catch-up that
accompanied the surge has ended (recoveries 28.8 → 20.6/day; unresolved share falling only −0.0030
after −0.0101; resolved-outcome CFR ticking back up 0.6378 → 0.6394).

### 3.7 Cadence, parser, provenance, re-issues

* Mirror latest date **2026-12-12** on all four live columns — level with the anchor.
* Anchor sitrep **N°212 (2026-12-12)**, pdf `SitRep_N212_12-12-2026_VF.pdf` — **not a `corrigé`**.
  The three-week run of corrected re-issues (N°190, N°199, N°205) has **ended**.
* `insp_gap_fallbacks` **22 entries, unchanged**, last 2026-10-23.
* `outdated_INSP_reports.csv` **5 entries, unchanged for a tenth week**, last report_date
  2026-10-01 (**72 days** before the anchor).
* **Sitrep numbering is daily and unbroken across the cohort week**: N°207 = 12-07 … N°212 = 12-12,
  six numbers for six days — the 65th consecutive daily report since N°148 = 2026-10-09.
* **Ten consecutive Sundays** before the cohort Sunday are present and ingested (2026-10-04 …
  2026-12-06), and **eleven consecutive Saturdays**.
* Daily coverage over the 42 days before the cohort Sunday: **41/42** (gap: Mon 2026-11-02).

### 3.7b **New this week:** the seven new parser conflicts, reconciled

`github_parser_conflicts` went **11 → 18** after four clean weeks — seven new entries, one for each
day **2026-12-06 … 2026-12-12**, i.e. the whole cohort week plus its left boundary. Every one has
the same shape, and the evidence script reconciles each against the mirror's own daily increment:

| date | sitrep | mirror (cum.) cases / deaths | parser value cases / deaths | mirror's daily increment |
|---|---|---|---|---|
| 2026-12-06 | N°206 | 12 840 / 6 384 | 82 / 52 | **82 / 52** |
| 2026-12-07 | N°207 | 12 888 / 6 416 | 48 / 32 | **48 / 32** |
| 2026-12-08 | N°208 | 12 956 / 6 445 | 68 / 29 | **68 / 29** |
| 2026-12-09 | N°209 | 13 037 / 6 495 | 81 / 50 | **81 / 50** |
| 2026-12-10 | N°210 | 13 105 / 6 545 | 68 / 50 | **68 / 50** |
| 2026-12-11 | N°211 | 13 158 / 6 575 | 53 / 30 | **53 / 30** |
| 2026-12-12 | N°212 | 13 210 / 6 598 | 52 / 23 | **52 / 23** |

**Every parser value equals the mirror's own daily increment exactly, on both metrics, on all seven
days.** This is a **sitrep layout change from N°206** — the grid cell the parser reads now carries
the *day's new count* rather than the cumulative total — not a data disagreement. The mirror's
cumulative values were retained throughout, and the two extraction routes reconcile perfectly. It
is therefore treated as **corroboration of the cohort week's daily flow by a second route**, not as
a revision signal, and it does **not** push `w_slow` up. (It is, however, a reminder that the
reporting *format* is being changed mid-outbreak — carried in §10.)

### 3.8 Revision triangle against the 2026-12-08 vintage

**52 cells** re-checked — cumulative cases, deaths, recoveries and suspect pool for 2026-11-29 …
2026-12-05, the nine weekly case and death totals, and the four Mon–Sat case and death blocks the
previous write-up tabulated — **0 restatements**. This is the **tenth consecutive clean vintage
step**. The three historical gaps (2026-10-07, 2026-10-08, 2026-11-02) remain absent and were not
back-filled.

---

## 4. Model and parameters

Structure, per metric, over events that are **ever** reported:

> delay ~ (1 − w_slow) · Gamma(mean μ₁, CV c₁) + w_slow · Gamma(mean μ₂, CV c₂)

plus a report-availability grid (§4.3). Onset days within the week are weighted by the within-week
growth `r`. Every parameter is drawn — **400 000 Monte-Carlo draws, seed 20261215** — so the
published intervals are genuine delay uncertainty, not Poisson noise.

| | DRC cases | DRC deaths |
|---|---|---|
| μ₁ (median, 90 %) | **8.2 d (6.4–12.8)** *held* | **5.9 d (4.6–9.2)** *held* |
| c₁ | 0.65 *held* | 0.70 *held* |
| μ₂ (median, 90 %) | 24.0 d (15.0–36.0) *held* | 20.5 d (13.0–31.5) *held* |
| c₂ | 0.50 *held* | 0.55 *held* |
| **w_slow (mean, sd)** | **0.197 (0.108)** ← 0.172 (0.092) | **0.475 (0.160)** ← 0.475 (0.152) |
| report availability | daily; horizon-0 cut day **6 with P = 0.98**, day 5 with P = 0.02; lag U(0.5, 2.0) d | same |
| within-week growth r | **0.96 (0.86–1.06)** ← 0.97 (0.86–1.09) | same (shared, case-led) |
| **implied mean delay** | **11.31 d** (MC median 11.27, 90 % 7.85–16.62) ← 10.92 | **12.84 d** (MC median 12.66, 90 % 8.17–20.46) ← 12.83 |
| **denominator** | **eventually-reported cohort** (no `w_never` factor) | same |

### 4.1 μ₁ — held, and the floor question is settled by §3.5b

`MU1_MULT = max(FLOOR, 1 + LITTLE_WEIGHT × (LITTLE_RATIO − 1))` with
`LITTLE_RATIO = mean(0.921, 0.829, 0.879) = 0.876`, `LITTLE_WEIGHT = 0.40`, `FLOOR = 1.00`.
Unfloored this gives **0.9505**; the floor binds, so **MU1_MULT = 1.000** and μ₁ stays at
**8.2 d** (cases) / **5.9 d** (deaths).

**The floor binds for a second consecutive week, and the 2026-12-08 run said that should trigger
reconsideration.** It is reconsidered here — and **held**, on new evidence rather than on inertia:

1. **§3.5b shows the sub-1 reading is a property of the baseline, not of the pipeline.** The same
   gauge, same code, same cohort week, gives 0.582 against the congested week, 0.879 against the
   "pre-episode" week, and **1.088–1.480 against the six clean October / early-November weeks**
   (mean 1.199). The 8.2 / 5.9 calibration has stood since the 2026-10-06 run, so it describes the
   *October* pipeline at least as much as the 2026-11-15 one — and against October the gauge says
   the pipeline is **slower**, not faster.
2. **The week ending 2026-11-15 is inside the congestion build-up.** Its Mon–Sat pool mean is
   1263.7 against ~1010–1050 in late October; it is the base precisely because it is the last week
   before the *spike*, not because its pool was normal. Dividing by an already-elevated pool pushes
   the multiplier down mechanically. The floor is the instrument that stops exactly this.
3. **The direct measures point the other way this week.** The anchor Saturday is **−21.1 % / −40.3 %**
   below its day-of-week expectation (§3.3) and case dispersion has risen 0.096 → 0.186. A pipeline
   that had genuinely sped up would show a thick, smooth trailing edge, as last week's did.

So the floor is **held at 1.00** and the weight at **0.40** (fourth run). **The band is held** at
6.4–12.8 (cases) / 4.6–9.2 (deaths): it already spans the pre-episode window taken at full weight
(8.2 × 0.876 = **7.18**; 5.9 × 0.876 = 5.17) and the clean-baseline reading taken at full weight
(8.2 × 1.224 = **10.04**; 5.9 × 1.224 = 7.22) with margin on both sides, so neither tail needs
moving. §4.5 prices the whole floor/baseline range at **0.906–0.944** on the case headline.

### 4.2 w_slow — the access blackout, priced as a named increment

The increment is **built**, not asserted:

```
ACCESS_SHARE_NATIONAL = 0.10   share of national weekly incidence plausibly in the 7 cut-off zones
ACCESS_WEEK_OVERLAP   = 0.50   share of the cohort's 7 days inside the blackout
ACCESS_CREDIBILITY    = 0.50   haircut: a press report with no in-repo counterpart
ACCESS_WSLOW_DELTA    = 0.10 x 0.50 x 0.50 = 0.025
```

* **`ACCESS_SHARE_NATIONAL = 0.10`.** ECDC (10 Dec) puts the outbreak in **69 of 178 health zones**
  across eight provinces; a search-result summary of the same update puts Ituri at **28 of 36**
  health zones. Seven cut-off zones are **7/28 = 25 % of affected Ituri**; Al Jazeera (11 Dec) says
  **North Kivu now accounts for more than half of new cases**, so Ituri is no longer the majority of
  current incidence. 25 % of an Ituri running at roughly 40 % of national incidence is ≈ **10 %**.
* **`ACCESS_WEEK_OVERLAP = 0.50`.** "About two weeks" as of 11 December covers roughly five of the
  cohort's seven days, but the blackout's **end date is not stated**, so half the week is taken.
* **`ACCESS_CREDIBILITY = 0.50`.** The whole chain rests on one press report with no in-repo
  counterpart. Half goes into the centre; the rest goes into the widened sd.

**Cases: 0.172 → 0.197 (+0.025), sd 0.092 → 0.108.**

*For the rise, beyond the blackout itself:* the trailing edge is **truncated** for the first time in
weeks (anchor Saturday −21.1 % / −22.6 %, §3.3), which is the Johnson et al. signature; and Mon–Fri
case dispersion has risen 0.096 → 0.186 (8th of ten blocks).

*Against a larger rise — every data-hygiene channel is clean:* dump detector **0.0 %** at both 4 and
8 weeks on both metrics, with the cohort's largest day failing **both** legs (last week's passed the
excess leg); **tenth** consecutive clean vintage step (52 cells, 0 restatements); the `corrigé`
channel has **closed**; `outdated_INSP_reports.csv` unchanged for a tenth week; the seven new parser
conflicts are **fully explained** as a layout change with exact reconciliation (§3.7b); and ECDC's
10 December figures match the repository exactly at 2026-12-08.

*sd 0.092 → 0.108* carries `ACCESS_SHARE_NATIONAL` and `ACCESS_CREDIBILITY`: at a 5 % share the
increment would be +0.012, at 20 % it would be +0.050 (§4.5).

**Deaths: held at 0.475, sd 0.152 → 0.160.** Arithmetically
`0.475 + 0.025 (access) − 0.025 (DC_NORMALISATION_OFFSET) = 0.475`. The two legs:

* **Up.** The same seven-zone blackout disrupted **safe burials** — the slowest attribution channel
  there is; the death trailing edge is the more truncated of the two (**−40.3 % / −41.0 %** vs
  −21.1 % / −22.6 %); Mon–Fri death dispersion CV 0.153 → **0.253**, the highest of ten blocks;
  CFR drift +0.000457/day, still second largest of nine; the 314-death Ituri batch is **still**
  unabsorbed as a lump at **43 days** (largest single-day death increment since 2026-10-30 is 52,
  dump detector 0.0 %) — a heavy retrospective pathway delivered as a drip; and the structural floor
  stands (WHO DON622: 63.7 % of recent deaths in communities; ECDC 10 Dec: contact follow-up
  81.6 %).
* **Down.** The d:c level signal that justified last week's +0.027 has normalised: Mon–Sat d:c
  0.638 → 0.578 (rank 9 of 11, back inside the range); the excess over the previous four weeks' mean
  d:c falls **+40.4 → +4.1** deaths, and against the previous week's d:c it is **−22.1**; recoveries
  Mon–Fri 28.8 → 20.6/day, so the outcome-ascertainment catch-up has ended; and the 2026-12-08 run's
  implied death flow **over**-predicted this week's realised completed flow by **+13.3 %** (§9).

**Holding rather than unwinding** is the honest reading: the complete week ending 2026-12-06
*confirmed* d:c 0.637 over all seven days, so last week's signal was real, and 0.578 is still above
the 0.444–0.558 September–November range. The sd rises to 0.160 because the two legs are of similar
size and opposite sign. §4.5 prices the whole 0.448–0.550 range at **0.903–0.921**.

**μ₂ and both c's are held for a fifth run.** The blackout bears on *how much* mass travels the slow
pathway, not on *how long* that pathway is: its end date is not stated, so mass it releases could
arrive in +1/+2 as easily as in +3/+4. That ambiguity is carried in `w_slow`'s sd, not in μ₂.

### 4.3 Report availability and the horizon-0 cut

Day 0 = Mon 2026-12-07. The report closing week +k has data cut `6 + 7k − L` with
`L ~ U(0.5, 2.0)` days, so for k ≥ 1 the cuts are ≈11.75, 18.75, 25.75, 32.75.

For **k = 0 the closing report is not observed**: `anchor_date` = 2026-12-12 is one day short of
`current_week_ending` = 2026-12-13. **`P_CUT = {6: 0.98, 5: 0.02}`** — raised from 0.975, on four
grounds:

* **ten consecutive Sundays** before the cohort Sunday are present and ingested, and eleven
  consecutive Saturdays;
* **sitrep numbering is daily and unbroken across the cohort week itself** — N°207 = 12-07 →
  N°212 = 12-12, six numbers for six days, i.e. **65 consecutive daily reports** since
  N°148 = 2026-10-09;
* daily coverage is **41/42** over the six weeks before the cohort Sunday, and the single gap
  (Monday 2026-11-02) is not a weekend day;
* the **six** earlier horizon-0 bets in this series (0.93, 0.96, 0.97, 0.975, 0.965, 0.975) have
  **all** resolved correctly — including last week's: **N°206 dated 2026-12-06 exists** and is in
  the repository (§3.7b).

The residual 0.02 is for a missed or late-ingested Sunday. §4.5 prices the exposure: a day-5 cut
would put the headline at **0.957 (cases) / 0.945 (deaths)** against the published 0.924 / 0.908, so
the whole bet is worth **+0.0006 / +0.0007** against the degenerate day-6 cut at P = 0.98, and
**+0.0023 / +0.0026** at a weaker P = 0.93.

The publication lag `L ~ U(0.5, 2.0)` is **held**: it is INSP's *internal* data cut inside the
report, which the feed cannot show whatever its staleness.

### 4.4 Within-week growth `r`

`r` moves **0.97 → 0.96**, band **0.86–1.06** (from 0.86–1.09).

The five case views (§3.1c) split cleanly: the Mon–Fri like-for-like at 1.053 is an artefact of a
depressed base (last week's Mon–Fri 302, which the +90 Saturday pulled from), and the other four —
0.944, 0.925, 0.926, 0.990 — average **0.946**. All five average 0.968. **0.96 sits between them.**

The upper tail matters more than usual: **if the blackout suppressed reporting from seven zones,
part of the apparent decline is a reporting artefact rather than occurrence decline**, and the true
`r` would be nearer 1. 1.06 carries that; the lower tail is held at 0.86 because the four
non-artefactual views cluster at 0.92–0.99 and nothing supports a steeper fall.

**`r` is shared and case-led**, as in every earlier run. The death views read 0.856–1.014 this week;
reading the death *report-date* movement as occurrence growth would double-count it against the
`w_slow` argument in §4.2. It is counted once, as delay.

§4.5 shows the whole `r` band is worth **0.0048 (cases) / 0.0053 (deaths)** on the headline.

### 4.5 Sensitivity of the headline

All variants share one RNG stream, so their absolute level sits a little off the published medians;
**the differences are the meaningful part.**

| variant | cases | deaths |
|---|---|---|
| r = 0.86 | 0.9212 | 0.9054 |
| **r = 0.96 (published)** | **0.9237** | **0.9082** |
| r = 1.06 | 0.9260 | 0.9107 |
| cut = day 6 (Sunday report exists) | 0.9231 | 0.9075 |
| cut = day 5 (Sunday report missing) | 0.9571 | 0.9447 |
| **published 0.98 / 0.02 cut mixture** | **0.9237** | **0.9082** |
| last run's 0.975 / 0.025 bet | 0.9239 | 0.9084 |
| a weaker 0.93 / 0.07 bet | 0.9254 | 0.9101 |

**The μ₁ rule, including the baseline question (§3.5b, §4.1):**

| weight / floor | multiplier | μ₁ cases / deaths | cases `unrep` / `still₊₄` | deaths `unrep` / `still₊₄` |
|---|---|---|---|---|
| w = 0.00, floor 1.00 (no move) | 1.0000 | 8.20 / 5.90 | 0.9237 / 0.0511 | 0.9082 / 0.0823 |
| **w = 0.40, floor 1.00 (published)** | **1.0000** | **8.20 / 5.90** | **0.9237 / 0.0511** | **0.9082 / 0.0823** |
| w = 0.40, **floor off** (pre-episode base) | 0.9505 | 7.79 / 5.61 | 0.9170 / 0.0493 | 0.9023 / 0.0821 |
| w = 1.00, floor off (pre-episode base, full weight) | 0.8763 | 7.19 / 5.17 | 0.9058 / 0.0473 | 0.8924 / 0.0818 |
| **clean baselines at 0.40 weight** | 1.0796 | 8.85 / 6.37 | 0.9328 / 0.0545 | 0.9165 / 0.0829 |
| **clean baselines at full weight** | 1.1990 | 9.83 / 7.07 | 0.9439 / 0.0614 | 0.9270 / 0.0842 |

The honest range of the μ₁ call spans **0.906–0.944** on the case headline, and the published
value sits almost exactly in the middle of it — which is the point of the floor. The published 90 %
interval is **0.851–0.965**, and it contains every row.

**The access increment, priced on both metrics:**

| assumed share of national incidence in the cut-off zones | increment | cases w_slow → `unrep` / `still₊₄` | deaths w_slow → `unrep` / `still₊₄` |
|---|---|---|---|
| 0 % (= last week's weights) | +0.000 | 0.172 → 0.9214 / 0.0438 | 0.450 → 0.9040 / 0.0776 |
| 5 % | +0.0125 | 0.184 → 0.9226 / 0.0474 | 0.463 → 0.9062 / 0.0799 |
| **10 % (published)** | **+0.025** | **0.197 → 0.9238 / 0.0511** | **0.475 → 0.9083 / 0.0825** |
| 20 % | +0.050 | 0.222 → 0.9261 / 0.0583 | 0.500 → 0.9124 / 0.0871 |
| 40 % (full 7/28 of an Ituri still at ~40 %) | +0.100 | 0.272 → 0.9309 / 0.0724 | 0.550 → 0.9210 / 0.0970 |

**The death `w_slow`, with the two opposing legs:**

| w_slow (sd) | reading | deaths `unrep` | late +1 | `still₊₄` |
|---|---|---|---|---|
| 0.448 (0.142) | pre-2026-12-08 level | 0.9032 | 0.388 | 0.0785 |
| 0.450 (0.160) | d:c normalisation taken alone | 0.9040 | 0.388 | 0.0776 |
| **0.475 (0.160)** | **published (access +0.025, d:c −0.025)** | **0.9082** | **0.376** | **0.0824** |
| 0.500 (0.160) | access increment taken alone | 0.9124 | 0.364 | 0.0874 |
| 0.550 (0.165) | the full d:c excess of two weeks ago | 0.9210 | 0.341 | 0.0966 |

The published 90 % interval for deaths (**0.822–0.960**) contains every row.

### 4.6 Attribution of the week-on-week move

Common RNG stream (seed + 13), everything on **this** run's denominator and code:

| variant | cases | deaths |
|---|---|---|
| published (this run) | 0.9238 | 0.9083 |
| `w_slow` held at 2026-12-08 | 0.9213 (**−0.0024**) | 0.9081 (−0.0002) |
| μ₁ **band** held at 2026-12-08 | 0.9238 (+0.0000) | 0.9083 (+0.0000) |
| 2026-12-08 params entirely | 0.9213 (−0.0024) | 0.9081 (−0.0002) |
| 2026-12-08 params + its r + its cut | 0.9217 (−0.0021) | 0.9084 (+0.0001) |

**On the case side the whole move is the access increment**; on the death side the parameters are
unchanged by construction. Full like-for-like week on week:

| | 2026-12-08 (re-run here) | **2026-12-15** | move |
|---|---|---|---|
| cases `unreported_this_week` | 0.922 | **0.924** | +0.002 |
| cases `still_unreported_+4` | 0.046 | **0.051** | +0.005 |
| cases late +1 / +2 / +3 / +4 | 0.435 / 0.276 / 0.107 / 0.046 | **0.423 / 0.273 / 0.111 / 0.050** | mass shifts from +1 into +3/+4 |
| deaths `unreported_this_week` | 0.908 | **0.908** | −0.000 |
| deaths `still_unreported_+4` | 0.083 | **0.083** | −0.001 |
| deaths late +1 / +2 / +3 / +4 | 0.376 / 0.224 / 0.127 / 0.075 | **0.376 / 0.223 / 0.127 / 0.075** | unchanged |

That the 2026-12-08 line reproduces at **0.9217 / 0.9084** against its published **0.922 / 0.908**
is a regression check that this week's code is the same machine.

### 4.7 The weekend completion rule — kept, and last week's decision not to patch it scored

The Sunday factor is needed only to complete the cohort week for the **implied-count** block (§7).
The rule is unchanged: `1 + 0.75 × (median of all observations − 1)` → **1.002 (cases) / 0.958
(deaths)**, up from 0.985 / 0.910.

The 2026-12-08 run documented this rule as **"biased high"** after the thin Sunday of 2026-11-29
(+47.8 % / +30.7 % over-prediction), was tempted by a "last-5" re-basing to 0.968 / 0.772, and
**deliberately did not rewrite it**. The very next Sunday settled it: **2026-12-06 came in at +82
cases / +52 deaths**, factors **1.255 / 1.248**, so the carried rule **under**-predicted by
**−21.5 % / −27.1 %** — and the last-5 alternative would have been **worse** (−22.9 % / −38.1 %).
The Sunday factor is simply noisy (observed range 0.667–1.496 for cases, 0.608–1.436 for deaths),
and a rule re-based on the most recent five observations would have chased that noise. **Kept, with
the medians re-estimated on the enlarged sample.**

### 4.8 Resulting weekly PMF and the mapping to the published quantities

q_j = P(an occurrence-week event is *first* reported in report-week j), at central parameters,
**over events that are ever reported**:

| j (weeks after the occurrence week) | 0 | +1 | +2 | +3 | +4 | +5 | +6 | +7 |
|---|---|---|---|---|---|---|---|---|
| DRC **cases** q_j | **0.077** | 0.425 | 0.274 | 0.113 | 0.053 | 0.028 | 0.015 | 0.007 |
| *(2026-12-08 params, same denominator)* | *0.079* | *0.437* | *0.277* | *0.108* | *0.049* | *0.025* | | |
| DRC **deaths** q_j | **0.094** | 0.374 | 0.225 | 0.135 | 0.083 | 0.046 | 0.023 | 0.011 |
| *(2026-12-08 params, same denominator)* | *0.094* | *0.374* | *0.226* | *0.135* | *0.083* | *0.046* | | |

The case PMF moves mass out of q₀ and q₁ into q₃…q₇ — the shape a heavier slow pathway produces.
The death PMF is unchanged, as the held parameters require.

**Mapping.** With C_k = the cumulative fraction of the week's **eventually-reported** events reported
by the end of week +k:

* `unreported_this_week` (horizon 0) = **1 − C₀**
* `late_report_fraction` (+k) = **C_k − C_{k−1}**
* `still_unreported_fraction` (+k) = **1 − C_k**

These identities hold **exactly on every one of the 400 000 sample paths** (the code cumulates C
pathwise with `np.maximum.accumulate`; the self-check re-derives the model independently on a fresh
seed, **including the horizon-0 cut mixture**, and measures the maximum pathwise error at
**< 1 × 10⁻⁹** on both metrics and both identities). The published columns are the **marginal
quantiles** of each quantity across those paths. Because C_k is non-decreasing in k pathwise, the
marginal quantiles inherit both required properties at *every* level — verified on all 19 quantile
columns (§11).

Monte-Carlo C_k medians:

| | C₀ | C₁ | C₂ | C₃ | C₄ |
|---|---|---|---|---|---|
| DRC cases | 0.076 | 0.501 | 0.780 | 0.896 | 0.949 |
| DRC deaths | 0.092 | 0.470 | 0.705 | 0.839 | 0.917 |

*Sanity.* Central-parameter q₀ = 0.077 (cases) against a realised median C₀ of 0.076; deaths 0.094
against 0.092.

**Why the medians satisfy the identities only approximately.** median(1 − C₀) and median(1 − C₄) are
exact, but the median of a sum of increments is not the sum of their medians. Cases:
median(C₄) − median(C₀) = 0.949 − 0.076 = **0.873** against the four published `late_report_fraction`
medians summing to 0.423 + 0.273 + 0.111 + 0.050 = **0.857** — a gap of **0.016**. Deaths:
0.917 − 0.092 = 0.825 against 0.376 + 0.223 + 0.127 + 0.075 = 0.801, a gap of **0.024**. Worst
per-horizon gaps: **0.015 (cases) / 0.024 (deaths)**, against the self-check tolerance of 0.025.

---

## 5. Reconciliation with the pre-2026-11-24 (legacy) basis

The published fractions are shares of the **eventually-reported** cohort. Runs before 2026-11-24
published shares of **all true** events. The two bases are related exactly by, for each sample path,

> C_k^legacy = (1 − w_never) · C_k^here

so `legacy unreported = 1 − (1 − w_never)(1 − unreported^here)`,
`legacy still₊₄ = w_never + (1 − w_never) · still₊₄^here` and
`legacy late₊ₖ = (1 − w_never) · late₊ₖ^here`.

Importing the sibling estimator's `underreporting_rate` medians from
`forecasts/underreporting/2026-12-08_full.csv` (**0.453** cases, **0.284** deaths — the 2026-12-15
file did not yet exist when this ran):

| | cases | deaths |
|---|---|---|
| **published (eventually-reported basis)** | unreported **0.924**, still₊₄ **0.051**, late +1..+4 0.423 / 0.273 / 0.111 / 0.050 | unreported **0.908**, still₊₄ **0.083**, late 0.376 / 0.223 / 0.127 / 0.075 |
| the same run on the **legacy** basis | unreported 0.958, still₊₄ 0.481, late 0.232 / 0.149 / 0.061 / 0.028 | unreported 0.934, still₊₄ 0.343, late 0.269 / 0.160 / 0.091 / 0.054 |

`w_never` enters **nothing published**: it appears only in this table and in the one context line of
§7. The self-check verifies mechanically that `still₊₄` is far below `w_never` on both metrics,
which it could not be if the `(1 − w_never)` factor had crept back in.

**Postscript — the sibling's 2026-12-15 file appeared after this run.**
`forecasts/underreporting/2026-12-15_full.csv` (md5 `136f94d7e3047c66e8912b8501170095`, same anchor
2026-12-12) was written by the concurrently running underreporting task **after** this nowcast had
executed, with DRC `underreporting_rate` medians **0.452** (cases, was 0.453) and **0.275**
(deaths, was 0.284). Recomputing this table on those values changes it only in the third decimal:

| | cases (w_never 0.452) | deaths (w_never 0.275) |
|---|---|---|
| legacy `unreported_this_week` | 0.958 | 0.933 |
| legacy `still_unreported_+4` | 0.480 | 0.335 |
| legacy late +1 / +2 / +3 / +4 | 0.232 / 0.150 / 0.061 / 0.027 | 0.273 / 0.162 / 0.092 / 0.054 |
| §7 context "true" cohort | ≈735 (was ≈736) | ≈317 (was ≈321) |

**The published CSV's md5 is `9c4f84c4357b45880c4296ff11e37b98` both before and after that file
appeared** — the mechanical proof that `w_never` enters no published value. The run was deliberately
not repeated, so §5 and §7 as computed carry the 2026-12-08 import, and this postscript carries the
restatement.

---

## 6. The published numbers

Headline, as fractions of the cohort that will eventually be reported:

| metric | `unreported_this_week` | 50 % | 90 % |
|---|---|---|---|
| **cases** | **0.924** | 0.898–0.944 | **0.851–0.965** |
| **deaths** | **0.908** | 0.877–0.933 | **0.822–0.960** |

| metric | late +1 | late +2 | late +3 | late +4 | still +1 | still +2 | still +3 | still +4 |
|---|---|---|---|---|---|---|---|---|
| cases | 0.423 | 0.273 | 0.111 | 0.050 | 0.499 | 0.220 | 0.104 | **0.051** |
| deaths | 0.376 | 0.223 | 0.127 | 0.075 | 0.530 | 0.295 | 0.161 | **0.083** |

**Backfill speed.** Of the mass recoverable within four weeks, **81 %** (cases) and **75 %** (deaths)
arrives in the first two weeks — cases a point slower than last week (82 %), deaths unchanged. By
the end of week +2 the cohort is **78 %** (cases) / **71 %** (deaths) complete; by +4, **95 %** /
**92 %**.

**Why deaths differ from cases.** Deaths have the *shorter* front end (μ₁ 5.9 d vs 8.2 d), because a
death in a treatment centre is confirmed through an already-known case — which is why
`unreported_this_week` is **lower** for deaths. But they carry a far heavier slow pathway
(`w_slow` 0.475 vs 0.197), because community deaths are confirmed post-mortem and attributed back
retrospectively — so the very-late share is **higher** for deaths (0.083 vs 0.051), and the +3/+4
late fractions are higher. The gap between the two metrics **narrowed** this week, because the case
weight rose while the death weight was held.

---

## 7. Implied counts (context only — the CSV carries fractions)

The report-date flow in week W is Σ_k N(W−k) · q_k, which under a geometric occurrence trajectory
with weekly factor r is N(W) · M with **M = Σ_k q_k r^(−k)** = **1.072** (cases) / **1.079**
(deaths) at r = 0.96. No `w_never` is needed, because both sides are on the eventually-reported
basis. **The cohort week is 6/7, so it is completed with the Sunday factor (§4.7) first.**

| | cases | deaths |
|---|---|---|
| observed report-date flow, Mon–Sat (6 days) | **370** | **214** |
| completed week at the published Sunday factor (1.002 / 0.958) | **431.8** | **248.2** |
| — at the last-5 Sunday factor (1.002 / 0.776) | 431.8 | 241.7 |
| — across the full observed factor span | 411.1 – 462.3 | 235.7 – 265.2 |
| ÷ M | **N ≈ 403** | **N ≈ 230** |
| reported on time (≤ 2026-12-13) | ≈ **31** | ≈ **21** |
| arriving late in +1 / +2 / +3 / +4 | ≈ **171 / 110 / 45 / 20** (total ≈ 345) | ≈ **86 / 51 / 29 / 17** (total ≈ 184) |
| still missing after +4 (very late) | ≈ **21** | ≈ **19** |

**This block is the most `r`-sensitive thing in the file and should be read loosely.** The published
*fractions* are almost untouched by `r` (§4.5: the whole band is worth 0.0048 on the headline); the
implied *counts* are not.

*Context, not published:* dividing by (1 − `w_never`) from the sibling task would put the **true**
cohort at ≈736 cases / ≈321 deaths. That inflation is the other task's quantity and appears nowhere
in this CSV.

Implied cohort CFR on the eventually-reported basis: 230 / 403 = **0.571**, close to the report-date
Mon–Sat d:c of 0.578 — as it must be, since both metrics share `r` and have nearly equal M. **It is
not an epidemiological CFR estimate**; it is a restatement of this week's report-date ratio.

---

## 8. What this is not

This is the **recoverable** delay among events that *will* be reported. It is a different quantity
from the **permanent undercount** (events never captured at all), which is the separate
`forecasts/underreporting/` deliverable, produced concurrently by an estimator this run does not see
the workings of. §5 is the bridge between the two. It is also not a count forecast: §7 is arithmetic
on the published fractions, not a prediction of next week's cumulative totals.

---

## 9. Scoring the 2026-12-08 forecast against what has since arrived

The data series now reaches 2026-12-12, so the previous cohort week (2026-11-30 → 2026-12-06) is
**complete** and six days of the following report week are observed.

| what it said | what happened | what changed here |
|---|---|---|
| **It completed its 6/7 cohort week to 456.4 cases / 287.9 deaths** with Sunday factors 0.985 / 0.910 | the week ending 2026-12-06 is now complete at **474 / 302** — the completion **under**-predicted by **−3.7 % / −4.7 %** | the Sunday factors are re-estimated on the enlarged sample to **1.002 / 0.958** (§4.7) |
| **It documented the Sunday rule as "biased high"** after 2026-11-29 (+47.8 % / +30.7 %) and was tempted by a last-5 re-basing to 0.968 / 0.772, but **deliberately did not rewrite it** | the next Sunday came in at **+82 / +52**, factors **1.255 / 1.248**: the carried rule **under**-predicted by **−21.5 % / −27.1 %**, and the last-5 alternative would have been **worse** (−22.9 % / −38.1 %) | **the decision not to patch was right.** The rule is kept; §4.7 now records that the Sunday factor is simply noisy rather than biased in either direction |
| **r cut to 0.97**, with the note that the implied-count block is the most r-sensitive thing in the file | its implied cohort N 434 × M 1.050 × r 0.97 predicted **442.7** cases of report-date flow this week; realised (completed) **430.7** → error **+2.8 %**, against the previous run's +9.4 % | **r cut again, to 0.96**, on four views averaging 0.946 and five averaging 0.968 (§4.4) |
| **Death `w_slow` raised +0.027 to 0.475** on a Mon–Sat d:c of 0.638 "outside the whole observed range" | **half confirmed, half contradicted.** The *complete* week to 2026-12-06 came in at d:c **0.637**, so the signal was real over seven days, not a six-day artefact. But its implied death cohort N 273 × M 1.056 × r 0.97 predicted **279.3**; realised (completed) **246.5** → **+13.3 % over**-prediction, the opposite sign to the previous week's −9.7 % | **held at 0.475**, as the arithmetic sum of a +0.025 access increment and a −0.025 d:c-normalisation offset (§4.2), with sd 0.152 → 0.160 |
| **μ₁ floor held at 1.00** with the warning that a second sub-1 gauge reading should trigger reconsideration | the gauge fell further, to **0.876** against the same pre-episode baseline | **reconsidered and held**, on new evidence: §3.5b shows the same gauge reads **1.088–1.480** against six clean baselines, so the sub-1 value is a baseline artefact (§4.1). This is the first time the floor has been *tested* rather than merely asserted |
| **Its trailing-edge test found no truncation** (anchor Saturday +33.4 % / +31.2 %) and used that against raising μ₁ | **the sign reversed**: the anchor Saturday is now **−21.1 % / −40.3 %** | the deficit is concentrated on the single most recent day, so it is priced as `w_slow` (a sub-population reporting late), not as μ₁ (§4.2) |
| **Horizon-0 bet P(day 6) = 0.975** | **resolved correctly**: N°206 dated 2026-12-06 exists, and sits in the new parser-conflict log | the bet is raised to **0.98** — six for six (§4.3) |
| **Case `w_slow` cut to 0.172** on clean dump/vintage/conflict channels, noting the `corrigé` channel as the one adverse signal | the `corrigé` channel **closed** (N°212 is a plain `_VF`), the dump detector went to 0.0 % on both legs, and the vintage step was clean for a tenth week — **every one of those calls held**. But seven new parser conflicts appeared and case dispersion rose 0.096 → 0.186 | the conflicts are **reconciled away** as a layout change (§3.7b); the rise comes entirely from the access blackout, not from the hygiene channels |
| **Its uncertainty #4**: the testing/case-finding confounder is unobservable because `…_under_investigation` is frozen | still frozen, now **129 days** | unchanged, and restated in §10 |

**What the data still cannot score.** The published quantities are defined on *occurrence* dates;
the series carries only *report* dates, so the 2026-12-08 cohort's actual fill-in profile by week of
onset is **not observable here** and never will be from this feed. What can be scored — and is,
above — are the report-date aggregates the forecast implied, the horizon-0 availability call, the
weekend factors, the completion arithmetic, the direction of the gauge, and the floor decision.

---

## 10. Main uncertainties, and what the permitted evidence cannot settle

1. **The access blackout is one press report, and it is the week's whole parameter move.** Its
   extent (seven zones), its duration ("about two weeks"), its end date (unstated) and its share of
   national incidence (inferred, not measured) are all soft. Nothing in the repository can confirm
   it: the series carries no sub-national breakdown. The three-factor construction in §4.2 is
   deliberately conservative — it takes a tenth of national incidence, half the week and half the
   credibility — and §4.5 prices the full 0 %–40 % range at **0.921–0.931** (cases) and
   **0.904–0.921** (deaths). If the blackout ended before the cohort week began, the published
   increment is simply wrong by +0.025.
2. **Where blackout mass lands in time is unknown.** μ₂ was held at 24.0 / 20.5 d because the
   blackout's end date is unstated: released mass could arrive in +1/+2 as easily as in +3/+4. The
   published split between `late₊₁` and `still₊₄` is therefore less certain than the headline is.
3. **Is the death signal delay, or mortality?** Unchanged from last week in kind, though its size
   has halved. The series carries no date of death and no onset date, so retrospective attribution
   of older deaths cannot be separated from more of this week's cases dying. Carried in the sd
   (0.160).
4. **The 314-death batch is unresolved in kind, at 43 days.** One-off Ituri cleaning exercise or
   recurring pathway — not settleable here.
5. **The testing / case-finding scale-up confounder is unobservable.**
   `national_suspected_cases_under_investigation` has been frozen since **2026-08-05, 129 days**, so
   a faster pipeline cannot be separated from a wider or narrower alert net. The only public
   indicator of testing intensity found at this cutoff is a four-week-old EPI-WIN figure that was
   not opened and enters nothing (§1.3).
6. **The gauge does not identify a level.** §3.5b is the clearest statement of this yet: the same
   measurement spans 0.582–1.480 across baselines. The floor converts that into a one-sided
   conservatism; the honest reading is that the gauge constrains *direction at best*, which is why
   the μ₁ band is wide and why the whole μ₁ call is priced at 0.906–0.944 on the headline.
7. **No reporting triangle exists.** The repository carries cumulative totals by *report* date, not
   a reference-date × report-date triangle. The delay distribution is **imposed from literature and
   in-repo calibration**, not estimated by chain-ladder. Every μ and CV is an assumption disciplined
   by evidence, not a fit.
8. **The horizon-0 report is a bet**, and it remains the largest single exposure in the file: a
   day-5 cut would move the case headline from 0.924 to 0.957. P = 0.98 rests on cadence evidence,
   not on observation.
9. **The reporting format is changing mid-outbreak.** From N°206 the sitrep grid carries the day's
   new count where it carried the cumulative total; the mirror reconciles exactly (§3.7b), but a
   format change is the kind of event that precedes a definitional change, and the repository's
   re-issue log (`outdated_INSP_reports.csv`, untouched for ten weeks) has already been shown to
   understate corrections.
10. **The epicentre is moving.** North Kivu now accounts for more than half of new cases
    (Al Jazeera, 11 Dec) while the delay calibration was built on an Ituri-dominated outbreak.
    Province-level differences in reporting speed are invisible in a national cumulative series.
11. **Thin corroboration of the cohort week.** ECDC's latest dated update (10 December, data to
    8 December) matches the repository exactly at 2026-12-08, but that is **cohort day 2**; days 3–7
    have no independent confirmation at this cutoff.
12. **Security and access are not quantified in any in-repo file.** Only qualitative statements are
    available, and the 2018–19 literature (Tariq et al. 2019) identifies exactly this as a
    first-order driver of reporting delay.

---

## 11. Self-check

`reasoning/code/late_reporting_selfcheck_2026-12-15.py` — **1400 checks, 0 failures**:

* **A** header matches the contract byte for byte **and matches the 2026-12-08 deliverable**;
  **18** data rows; **row ordering identical to 2026-12-08_full.csv**; DRC only; 9 rows per metric;
  one `unreported_this_week` and four each of the other two quantities per metric.
* **B** `forecast_date`, `anchor_date` and `current_week_ending` re-derived independently from
  `data/processed/DRC_numerical_data_daily.csv` and the calendar: 2026-12-15 / 2026-12-12 /
  2026-12-13, with anchor values 13 210 / 6 598; it asserts the anchor is a **Saturday**, that
  `anchor_date < current_week_ending`, that the cohort week is **6/7**, and that the missing day is
  the cohort Sunday.
* **C** horizon labels `0`, `+1`…`+4` and `horizon_week_ending = current_week_ending + 7k`, checked
  literally against 2026-12-20 / 12-27 / 2027-01-03 / 2027-01-10.
* **D** every value is a 3-decimal fraction in [0, 1].
* **E** `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on every row.
* **F** `still_unreported` non-increasing in k **and** ≤ `unreported_this_week` at **all 19**
  quantile levels, both metrics.
* **G** the model is re-implemented from `_late_params_2026-12-15.json` on a fresh seed (120 000
  draws), including the horizon-0 cut mixture: pathwise identities hold to < 1 × 10⁻⁹, C_k is
  monotone pathwise, the independent medians reproduce every published median, and the median
  identities hold within 0.025. It also re-derives `MU1_MULT` from the floor rule and the recorded
  readings, and re-derives both `w_slow` means from their named components
  (`0.172 + 0.025` and `0.475 + 0.025 − 0.025`).
* **H** `still₊₄` is far below the imported `w_never` on both metrics — the mechanical proof that
  the eventually-reported denominator is in force.
* **I** every current-outbreak figure in the params file is re-derived from the repository series:
  the anchor pair, the 370 / 214 Mon–Sat flow as an explicit cumulative difference, and the
  completion arithmetic.
* **J** the evidence and params files describe the same week and the same source-file md5s; the
  three recorded Little's-law readings are the measured ones; the clean-baseline gauge mean in the
  params file is the measured one; the vintage step is clean; and the new parser conflicts are all
  classified as the layout change.
