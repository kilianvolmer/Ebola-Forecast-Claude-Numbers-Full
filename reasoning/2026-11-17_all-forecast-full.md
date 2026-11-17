# 2026 Bundibugyo virus disease outbreak — DR Congo — complete forecast set

**forecast_date 2026-11-17 · information cutoff 2026-11-17T00:00Z · anchor 2026-11-14
(cases 11,376 / deaths 5,568)**

Five deliverables, one shared frame, one pass:

| deliverable | file | rows |
|---|---|---|
| 3.1 Numbers | `forecasts/all/numbers/2026-11-17_full.csv` | 16 |
| 3.2 Turning points | `forecasts/all/turning_points/2026-11-17_full.csv` | 40 |
| 3.3 Spillover | `forecasts/all/spread/2026-11-17_full.csv` | 80 |
| 3.4 Underreporting | `forecasts/all/underreporting/2026-11-17_full.csv` | 6 |
| 3.5 Late reporting | `forecasts/all/future_underreporting/2026-11-17_full.csv` | 18 |

## 0. Headline

The seven-week plateau held. Reported confirmed cases went **453 → 456** on the
anchor-aligned Saturday week, so last round's "first downward break" did **not** continue;
deaths went **220 → 245**, an upward excursion that pushes the reported death-to-case ratio
to **0.5373** against a long run of ~0.50. The central path is a **slow decline of about
1.2%/week in reported cases** — 520 / 445 / 441 / 435 new confirmed cases at +1…+4, taking
cumulative cases to **13,249** and cumulative deaths to **6,524** by 2026-12-13.

Three things are genuinely new this round, and each changed a parameter:

1. **A refreshed provincial composition** (ECDC, 2026-11-03 and 2026-11-09) whose provincial
   increments **sum exactly to the repo's national increment of 388** over 2026-11-02…11-07.
   It shows Ituri (47.2%) and Nord-Kivu (46.1%) now falling at **identical** rates
   (0.927 and 0.926/week). It also **retro-predicted an 8.7%/week national fall** for the week
   that then came in **+0.7%** — so the provincial mechanism, having now missed up (last
   round) and down (this round), is cut to `W_BLOC = 0.20`.
2. **Contact-tracing follow-up has fallen to 69.8%** (ECDC 2026-11-09) from 84% three weeks
   earlier and 83.4% in late September. That is the first quantified ascertainment signal in
   several rounds, and it **reverses** last round's upward nudge to the reporting rates.
3. **The calibration record was re-scored properly.** Over **all 15 rounds whose +1 block is
   now fully observed**, RMS(z) is **0.795** (cases) and **0.769** (deaths), not the 0.44 the
   last three rounds used — that figure came from a five-round window that excluded the
   2026-09-29 round, which fell **outside** its own 90% band. Intervals are therefore
   narrowed by a single factor of **0.95**, not the ~8% a naive reading would license.

The 2026-11-10 round scored **very well**: cases +1 log error **−0.020** (z = −0.10),
deaths **+0.047** (z = +0.19), both inside 90%.

---

## 1. Sources

### 1.1 Outbreak data — in-repo (EVERY national current-outbreak count traces to these files)

| # | file | what is taken from it |
|---|---|---|
| 1 | `data/processed/DRC_numerical_data_daily.csv` | the **only** source of DRC national confirmed case and death counts. Anchor row 2026-11-14: cases **11,376**, deaths **5,568**, recovered **3,083**, suspects in isolation **1,681**. Every weekly level, every growth estimator, every ratio below is computed from this file. |
| 2 | `data/processed/DRC_numerical_data_daily_metadata.json` | provenance: the 2026-11-14 row is an INSP sitrep-grid fallback from **SitRep n°184 of 2026-11-14** (`insp.cd/sitrep-n184-mve-bdbv-14-11-2026/`, PDF `SitRep_N184_14-11-2026_VF.pdf`); the mirrored GitHub series `INRB-UMIE/BDBV2026-Data` also ends 2026-11-14 at 11,376 / 5,568 / 3,083 / 1,681. The two agree to the unit. |
| 3 | `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda's May–July 2026 cases in this outbreak: cumulative **20**, **9** report-days carrying a new confirmed case, last new case **2026-06-21**. Drives λ_U in §8. |
| 4 | `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda dashboard, **static since 2026-07-28** (20 cumulative, 2 deaths, 15 imported / 5 local, 2,105 inbound / 1,714 outbound travellers, 5,465 screened). Used only as a corridor-volume order of magnitude. |
| 5 | `reasoning/2026-11-10_all-forecast-full.md` | the previous round (a prior, scored in §2.4, not copied). Also the only in-repo record of the **2026-10-25…10-31 provincial increments** (Ituri +233, Nord-Kivu +228, other +42 = 503) used as the denominator of this round's bloc ratios, and of the carried epidemiological parameters (onset-to-death ≈ 9.3 d; generation interval 15.4 d sd 9.3; community-death share 63.7% from WHO DON622 for 2026-10-07…10-20; ETU death share 36.3%). |
| 6 | `forecasts/all/{numbers,turning_points,spread,underreporting,future_underreporting}/*_full.csv` | **all 16 previously published rounds**, scored against what the series has since recorded (§2.4). |

### 1.2 Web sources (accessed 2026-11-17; every one published at or before the cutoff)

All are population-level surveillance or methods material. No operational biological,
laboratory, clinical or protocol content was sought, opened or used.

| # | source (URL, date) | what is used |
|---|---|---|
| 7 | **ECDC**, *Ebola disease caused by Bundibugyo virus — multi-country*, event update **2026-11-03** (data to 2026-11-01) — https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-11-03 | provincial **cumulative** cases/deaths: Ituri 7,431 / 3,492; Nord-Kivu 2,518 / 1,395; Haut-Uélé 467 / 205; other five provinces 116 / 34. National 10,532 / 5,126, **identical to the repo's 2026-11-01 row**. Contact follow-up **84%**. Records that the DRC sitrep of 2026-10-31 "added 314 deaths to the cumulative totals" after harmonisation, all from Ituri. |
| 8 | **ECDC**, same event, update **2026-11-09** (data to 2026-11-07/08) — https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-11-09 | provincial cumulative Ituri 7,614 / 3,594; Nord-Kivu 2,697 / 1,478; Haut-Uélé 486 / 213; 67 of 178 health zones; national 10,920 / 5,323 (**= the repo's 2026-11-07 row**). Contact follow-up **69.8%**. "It is likely that the outbreak in DRC is larger than currently reported." DRC data "still under review and harmonisation". Border measures: Bunia commercial flights suspended since 2026-06-06; 21-day international-travel restriction for anyone who has been in an affected province; Uganda maintains entry screening and temporary travel bans on the DRC border and its own outbreak is declared over. Kenya 9 cases / 2 deaths, all traced to one importation **from DRC via Uganda**, last case 2026-10-20; Nigeria 1 case, a traveller **from Uganda**. |
| 9 | **ECDC**, *Ebola disease: Multi-country outbreak 2026*, page updated **2026-11-13** — https://www.ecdc.europa.eu/en/node/41929 | DRC 11,197 / 5,471 as of 2026-11-12 (data to 2026-11-11) — **identical to the repo's 2026-11-11 row**. Kenya's monitored contacts have all completed 21 days. |
| 10 | **Global.health BDBV tracker**, Update 1, published **2026-11-12** (data to 2026-11-07) — https://reports.global.health/ebola-bvd/2026-11-12.html | DRC 10,920 / 5,323 with +453 / +220 in week 44 — **identical to the repo**. Country totals: Uganda 20/2, Kenya 9/2, France 1/0, Nigeria 1/0. Notes the line list is by **date of confirmation**, not onset. |
| 11 | **WHO**, Disease Outbreak News **DON618**, published **2026-09-25** — https://www.who.int/emergencies/disease-outbreak-news/item/2026-don618 | crude CFR among confirmed 48.1% at 2026-09-23; contact follow-up **83.4%** on 2026-09-23; risk assessment (2026-08-14) **very high** in DRC, **high** for land-border neighbours, low elsewhere; Dungu (Haut-Uélé, on the South Sudan border) named as raising cross-border risk; community deaths "continuously high"; conflict, insecurity and displacement hamper case finding and contact tracing. |
| 12 | CEPI, *Ebola Bundibugyo* — https://cepi.net/ebola-bundibugyo | WHO's CFR band for the two previous BDBV outbreaks, **≈30–50%**. Anchors the plausibility band for the *true* CFR implied by §7. (Carried via source 5 from an earlier round; not re-fetched.) |
| 13 | CDC *Emerging Infectious Diseases* 32(10), 2007 Uganda BDBV reanalysis — https://wwwnc.cdc.gov/eid/article/32/10/26-1175 | adjusting for case under-ascertainment moved the CFR **31% → 25%**; Rₑ 1.55 falling below 1 after intervention. External precedent that under-ascertainment materially lowers apparent CFR, and that BDBV outbreaks do turn. (Carried via source 5.) |
| 14 | Preprints.org 202606.0743v1, historical BDBV outbreak analysis — https://www.preprints.org/manuscript/202606.0743/v1 | per-outbreak CFR point estimates (2007 Uganda 39/116 ≈ 34%, CDC tabulation 42/131 ≈ 32%; 2012 DRC 13/38 ≈ 34% confirmed, 34/62 ≈ 47% broad). Spread of the historical band only. (Carried via source 5.) |
| 15 | Höhle & an der Heiden right-truncation nowcasting, via the R `surveillance` docs — https://rdrr.io/pkg/surveillance/man/nowcast.html | the standard right-truncated nowcast formulation: evaluate the delay survival function at each cohort day's age. §9 implements exactly that. (Carried via source 5.) |
| 16 | medRxiv 2025.11.25.25340977, *Characterizing spatiotemporal patterns of case reporting backfill* (preprint) — https://www.medrxiv.org/content/10.1101/2025.11.25.25340977v1.full-text | backfill is well described by a **mixture** of a fast reporting-delay component and a slower date-reassignment component, and **rural low-density regions backfill more slowly**. Supports the three-component shape and heavy tail in §9. (Carried via source 5.) |
| 17 | **New this round** — *Nowcast-It: A Practical Toolbox for Real-Time Adjustment of Reporting Delays in Epidemic Surveillance*, MDPI *Viruses* 17(12):1598 / medRxiv 2025.08.19.25333998 — https://www.medrxiv.org/content/10.1101/2025.08.19.25333998.full.pdf ; and Akhmetzhanov et al., *Epidemics* (2019), nowcasting North Kivu weekly Ebola incidence with a time-varying reporting delay — https://doaj.org/article/a7cb0281165d4128b8416fae98a9242c | two method points, taken from search summaries rather than full text and used **qualitatively only**: (i) reverse-time-hazard / survival nowcasting of right-truncated **weekly** incidence is the standard family, which is what §9 is; (ii) **such nowcasts fail when reported incidence changes abruptly** — the reason §9's uncertainty is deliberately wide and §3.4's confirmation-yield ambiguity is left unresolved rather than decided. |

**Data-discipline statement.** Every **national** current-outbreak figure in this round comes
from file 1. The one web-sourced current-outbreak quantity is the **provincial split** of the
2026-11-02…11-07 national increment (sources 7, 8); it is used only as a composition weight,
its provincial increments **reconcile to the repo's national increment to the unit**
(183 + 179 + 19 + 7 = 388 = 10,920 − 10,532), and the mechanism it feeds carries weight
`W_BLOC = 0.20`. §4.6 shows that dropping it entirely moves the `+1` median by **+0.3%** and
the `+4` weekly level by **+1.3%**. Sources 9 and 10 independently reproduce the repo's
2026-11-07 and 2026-11-11 national rows exactly, so **no disagreement with the series is
found this round**, in contrast with 2026-11-03 when Africa CDC and TASS carried an
un-revised 5,372 death count.

### 1.3 Scripts (stdlib only, no numpy; run with `python3 -I`)

| script | what it does |
|---|---|
| `reasoning/code/all_forecast_evidence_2026-11-17.py` | evidence pass: data-quality screen, both weekly alignments, DOW profile, level estimators, **backtest of six candidate blend weights over every Saturday origin**, seven growth estimators per metric, D/C AR(1), isolation / yield / resolution accounting, lagged isolation→confirmation regression, phase-split (α) regression, post-peak blend bias. Writes `reasoning/code/_evidence_2026-11-17.json`. |
| `reasoning/code/all_forecast_backtest_2026-11-17.py` | scores **every** published round's `+1 new` forecast against the repo series (log error, published log-sd, z, 90% coverage) and sweeps the spillover hazard's judgment parameters. |
| `reasoning/code/all_forecast_full_2026-11-17.py` | **produces all five CSVs.** Every judgment call is a named constant with a comment. Seed 20261117. |
| `reasoning/code/all_forecast_validate_2026-11-17.py` | re-reads the five published CSVs and checks every structural requirement, including re-deriving all **32** turning-point boundary probabilities from the published Numbers quantiles by linear interpolation. |
| `reasoning/code/all_forecast_trace_2026-11-17.py` | re-derives every cross-deliverable number in §10 from the published CSVs, plus clean one-parameter sensitivity sweeps on the central path. |

---

## 2. Shared frame (identical in every CSV that carries the field)

### 2.1 Dates

| field | value | derivation |
|---|---|---|
| `forecast_date` | **2026-11-17** | pipeline runtime contract (a Tuesday) |
| information cutoff | **2026-11-17T00:00Z** | pipeline runtime contract |
| `anchor_date` | **2026-11-14** (Saturday) | latest date ≤ cutoff on which the DRC series reports either cumulative confirmed metric |
| `horizon_date` +1…+4 | **2026-11-22 · 2026-11-29 · 2026-12-06 · 2026-12-13** | the first four Sundays strictly after `forecast_date` |
| `days_from_anchor` | **8 · 15 · 22 · 29** | 2026-11-14 → each horizon |
| `current_week_ending` | **2026-11-15** | latest Sunday ≤ `forecast_date`; cohort week **2026-11-09 … 11-15** |
| `horizon_week_ending` | = `current_week_ending` + 7k | 11-22 · 11-29 · 12-06 · 12-13, equal to `horizon_date` at the same +k ✓ |

The `+1` block is **2026-11-15 … 2026-11-22**, eight days, containing **two Sundays**. Because
the anchor is a Saturday, the trailing 7 / 14 / 28 days are exactly 1 / 2 / 4 complete Sun–Sat
weeks, so every level estimator is a whole number of weeks and needs **no day-of-week
correction at all**.

Intervals throughout: median plus the central 10% … 90% intervals, `loX`/`hiX` = the
(50 − X/2)th / (50 + X/2)th percentiles, ascending everywhere.

### 2.2 Country and neighbour set

Forecast country: **DRC** only. Spillover neighbour set = DRC's nine land-border neighbours:
**Angola, Burundi, Central African Republic, Republic of the Congo, Rwanda, South Sudan,
Tanzania, Uganda, Zambia**, plus `ANY_NEIGHBOUR`. **Kenya (9 cases), Nigeria (1) and France
(1)** recorded cases in this outbreak but do **not** border DRC, so they are not in the set;
they enter only as calibration evidence for the export hazard (§8.1) and for `q_i` (§8.3).

### 2.3 Anchors

| country | metric | anchor | source row |
|---|---|---|---|
| DRC | cases | **11,376** | `DRC_numerical_data_daily.csv`, 2026-11-14 |
| DRC | deaths | **5,568** | same row |

(Same row: recovered 3,083; suspects in isolation 1,681.) Both cumulative series are
**strictly monotone with zero violations across all 176 observed rows**. No label repair is
applied.

### 2.4 Scoring the published record — and what changed as a result

**(a) The 2026-11-10 round, scored.** Its `+1` block was 2026-11-08 … 11-15 (8 days) from
anchor 2026-11-07 (10,920 / 5,323). Seven of those eight days are now observed
(11-08 … 11-14), and the scaling to the full block is × (block DOW exposure ÷ observed DOW
exposure):

| prior `+1` | published median | observed 7 d | scaled block | log error | published log-sd | z | inside 90%? |
|---|---|---|---|---|---|---|---|
| cases | 536 | **456** | **525.6** | **−0.0197** | 0.196 | **−0.10** | [389, 741] ✓ |
| deaths | 268 | **245** | **280.9** | **+0.0470** | 0.245 | **+0.19** | [178, 399] ✓ |

That is the **best-scoring round of the series on both metrics**. Under last round's branch-A
rules (L₀ = 472.30 / 236.08, ĝ = 0.98380 / 0.98160) the realised weekly-equivalents classify
as **cases `continued_trend`** (c = −0.035, bar −0.106 for peak_decline) and **deaths
`plateau`** (c = +0.037, between the continued bar +0.021 and the reaccel bar +0.072). Last
round's modal calls were `reacceleration` from +2 on but at `+1` it gave cases
reacceleration 0.32 / peak_decline 0.31 / continued 0.27 — so **the realised cases regime was
its third-ranked**, and the realised deaths regime (plateau, 0.09) was its **lowest-ranked**.
The regime machinery is honest about its own spread; that is a point against the sharpness of
the regime probabilities, not against the Numbers.

**(b) The full calibration record, and the correction it forces.**
`all_forecast_backtest_2026-11-17.py` scores **every** published round's `+1 new` forecast:

| sample | cases mean log err | cases RMS log err | **cases RMS(z)** | deaths RMS(z) |
|---|---|---|---|---|
| **all 15 complete `+1` blocks** | **−0.006** | 0.199 | **0.795** | **0.769** |
| last 7 rounds (2026-09-29 … 11-10) | — | — | **0.851** | — |
| last 5 rounds (2026-10-06 … 11-03) | — | — | **0.487** | — |

Sampling sd of RMS(z) at n = 15 is ≈ 0.18, so **0.795 is ~1.1 sd from a calibrated 1.00 —
not significant**. The "RMS(z) ≈ 0.44" that the 2026-11-03 round narrowed on and the
2026-11-10 round widened on is the **five-round** number, and that window **excludes the
2026-09-29 round, whose realised `+1` cases block (536 against a published 369, z = +1.97)
fell outside its own 90% interval** — the only exceedance among the **30 complete published `+1`
forecasts** (15 rounds × 2 metrics), which is itself within what a 90% band should produce. **One further point is worth keeping:
over the full record the model is essentially unbiased at `+1`** (mean log error −0.006 cases,
−0.011 deaths).

**Five changes follow, and nothing else changed for its own sake.**

1. **Interval targets × 0.95** — a single uniform factor, not the ~20% the point estimate
   would license, because the evidence is weak and under-coverage is the costlier error.
   Cases `[0.180, 0.257, 0.333, 0.409]`, deaths `[0.228, 0.309, 0.390, 0.470]` (§4.4).
2. **`LEVEL_LOGSD` cut 0.080 → 0.070**, on a within-round argument independent of the
   calibration record: the four level estimators and both cross-checks now sit inside a 1.1%
   range (§3.7).
3. **The provincial composition is refreshed and the bloc mechanism cut again**
   (`W_BLOC` 0.35 → 0.20, `SHRINK_MAIN` 0.25 → 0.20): the fresh composition retro-predicted an
   8.7%/week fall for a week that came in +0.7% (§3.5).
4. **The reporting rates are nudged DOWN** (cases 0.620 → 0.610, deaths 0.745 → 0.740),
   reversing last round, on contact follow-up falling to 69.8% (§7).
5. **The bulk death-revision magnitude ceiling is raised 260 → 320**, because ECDC documents
   the 2026-10-31 harmonisation as **+314 Ituri deaths** (§4.1 step 11).

**Retained because they scored well, and re-tested this round:** **α = 0** — the measured ĝ is
never extrapolated (§3.6, with a fresh provincial counter-example); `POSTPEAK_SHRINK = 0.50`;
deaths as `cases × a mean-reverting reported death-to-case ratio`; the level blend's
m7-heavier drift; the two-sided reporting-shock mixture.

**Scoring the other three deliverables.**
*Spillover.* The 2026-11-10 round gave ANY_NEIGHBOUR `imported_case` by 2026-11-15 = 0.138 and
Uganda 0.078. **No new confirmed BDBV case in any DRC land-border neighbour** is recorded in
the repo or in sources 8–10: Uganda stays at 20 cumulative with its last new case 2026-06-21
and its outbreak declared over. A non-event at p = 0.14 is nearly uninformative, so nothing is
revised on it; λ_U nevertheless falls **mechanically** because 456 more DRC cases accrued with
zero events (§8.1).
*Underreporting and late reporting.* **Not directly scoreable** — no onset-dated line list,
serosurvey or capture–recapture study exists. One indirect read: the 2026-11-10 cohort week
(2026-11-02 … 11-08) was estimated at issue from six reported days at **457.0** and its
eventual Mon–Sun total is **458.0**, i.e. **+0.2%** over one further reporting day. Across the
last three cohort weeks the sitrep-level daily backfill has read **+6%, −1.4%, +0.2%** —
centred on zero. That is a check on the *sitrep* delay, not the *onset* delay §9 models, and it
is the reason the fast case component is slowed only on the yield/contact-tracing evidence and
not on any backfill measurement.

---

## 3. Epidemiological read of the data

### 3.1 Data-quality screen (all from `all_forecast_evidence_2026-11-17.py`)

* **Monotonicity: clean.** Zero violations in either cumulative series across all 176 rows.
* **Gaps.** Over the last 90 days exactly one calendar day has no row at all: **2026-11-02
  (Monday)** — unchanged, now two weeks behind. The 2026-11-01 → 11-03 pair is a two-day block
  (+136 cases, +72 deaths), allocated evenly. **2026-10-07 and 2026-10-08** still carry blank
  cases/deaths cells. **The last 12 days (11-03 … 11-14) are complete with no blanks.** No
  weekly total depends on any of this: every estimator is a whole week and the weekly
  increment is a difference of two observed cumulative values.
* **Spikes: none.** No single-day increment in the last 60 days exceeds 3× its trailing-14
  median, for either metric.
* **Weekend/weekday split, and last round's story reversed.** Mon–Fri of the anchor week
  totalled **326** cases against **346** the week before (−5.8%); the weekend pair went
  (Sun 65, Sat 42) = 107 → (Sun 70, Sat 60) = 130 (+21%). Last round four fifths of the
  week's fall sat in two weekend days; this week the weekend recovered and the weekdays
  gave the ground back. Net: **flat**. This is a reason to treat 453 and 456 as **one level**,
  which is exactly what the tight level blend does.
* **The suspect-isolation census is volatile and has jumped.** Daily values 11-08 … 11-14:
  966, **651**, 981, **1,676**, 1,538, 1,055, **1,681**. Weekly mean **1,014.8 → 1,221.1
  (+20.3%)**. A 2.6× swing in two days (651 → 1,676) is not an epidemiological signal; the
  field itself is unstable in the newest week. It is treated as **variance, not level**
  (§3.4).
* **Disagreement with the series: none found.** Three independent web trackers reproduce the
  repo exactly where they overlap — global.health (source 10) at 2026-11-07 = 10,920 / 5,323,
  ECDC (source 8) at 2026-11-07 = 10,920 / 5,323, ECDC (source 9) at 2026-11-11 = 11,197 /
  5,471. The 2026-11-03 round's recorded disagreements (Africa CDC / TASS carrying the
  un-revised 5,372) have not recurred.

### 3.2 Weekly series

**(a) Anchor-aligned Saturday-ending weeks — the series the model uses** (non-overlapping,
whole weeks, no DOW correction, newest ends at the anchor):

| w/e (Sat) | cases | deaths | D/C | mean suspects in isolation | confirmations / isolation-day | recoveries | resolutions | death share of resolutions |
|---|---|---|---|---|---|---|---|---|
| 2026-10-03 | 477 | 213 | 0.4465 | 829.7 | 0.0821 | 159 | 372 | 0.573 |
| 2026-10-10 | 434 | 222 | 0.5115 | 953.3 | 0.0650 | 127 | 349 | 0.636 |
| 2026-10-17 | 477 | 225 | 0.4717 | 911.1 | 0.0748 | 174 | 399 | 0.564 |
| 2026-10-24 | 509 | 280 | 0.5501 | 1,036.3 | 0.0702 | 140 | 420 | 0.667 |
| 2026-10-31 | 503 | 262 | 0.5209 | 1,011.7 | 0.0710 | 154 | 416 | 0.630 |
| 2026-11-07 | 453 | 220 | 0.4857 | 1,014.8 | 0.0638 | 116 | 336 | 0.655 |
| **2026-11-14** | **456** | **245** | **0.5373** | **1,221.1** | **0.0534** | **143** | **388** | **0.631** |

Full Sat-ending case series from the peak: 651 (w/e 08-15) · 569 · 527 · 563 · 596 · 472 ·
**395 (trough, 09-26)** · 477 · 434 · 477 · 509 · 503 · 453 · **456**.
Deaths: 365 · 317 · 269 · 264 · 300 · 224 · **202** · 213 · 222 · 225 · 280 · 262 · 220 ·
**245**.

**(b) Mon–Sun weeks** (comparable with every previous round; the newest complete one ends
2026-11-08): … 486 · 508 (10-25) · 472 (11-01) · **458 (11-08)**; deaths … 221 · 285 · 239 ·
**228**.

**Cases: the plateau held and last round's break did not extend.** The last seven Sat-weeks
are 477 · 434 · 477 · 509 · 503 · 453 · **456**, mean **472.7**; the anchor week is **−3.5%**
on that mean, **+15.4%** on the 09-26 trough and **−30.0%** on the 08-15 peak. Over the last
two weeks the series is **+0.7%**.
**Deaths: an upward excursion.** 280 → 262 → 220 → **245** (+11.4%), and the reported D/C is
**0.5373**, the second highest in 14 weeks.

### 3.3 The deaths ratio, and a genuinely independent pin for its target

The AR(1) fitted to the 14 Sat-ending ln(D/C) values gives **β = −0.0115, long run 0.5028,
residual log-sd 0.0692** — statistically **white noise, if anything mildly anti-persistent**,
around ~0.50. Three long-run reads: AR(1) **0.5028**, 12-week mean **0.4994**, 12-week
ratio-of-sums **0.4992**. The last **four** weeks, however, average **0.5235**.

**A fourth, structurally independent read settles it.** Provincial cumulative CFRs from
source 8 are Ituri **3,594 / 7,614 = 0.47203**, Nord-Kivu **1,478 / 2,697 = 0.54802**,
Haut-Uélé **213 / 486 = 0.43827**. Weighting by this round's reconciled incidence shares
(§3.5) gives the composition-implied national reported D/C:

&nbsp;&nbsp;0.4716 × 0.47203 + 0.4613 × 0.54802 + 0.0671 × 0.43827 = 0.22261 + 0.25280 +
0.02941 = **0.50482**

That is where the national ratio *should* sit given where the cases are, and it is within
0.0002 of the value adopted below. The anchor week's 0.5373 is a **+6.4% excursion above it**.
Corroboration from the repo: the **death share of resolutions** fell 0.655 → 0.631, back to
its four-week mean, while resolutions recovered 336 → 388 and recoveries 116 → 143 — the death
rise is the pipeline catching up, not a widening death net. With onset-to-death ≈ 9.3 d the
anchor week's 245 deaths reflect cases reported ~1.3 weeks earlier (≈ 468), a **lagged D/C of
0.5235** — also above the long run, so part of the rise is real, which is why φ is not cut.

**Adopted:** `ρ_k = dc_target + (DC_NOW − dc_target)·φ^k` with **DC_NOW = 0.52337** (the
blended level ratio, §3.7), **dc_target ~ N(0.505, 0.030)** (sd widened from 0.028) and
**φ ~ N(0.35, 0.25)** clipped to [0,1]. Central ρ = **0.51143 / 0.50725 / 0.50579 / 0.50528**.
φ is **held at 0.35** rather than cut toward the AR(1)'s ~0, which would revert faster: after
a round in which deaths came in *above* forecast, holding more of the current elevation is the
conservative direction.

### 3.4 Confirmation yield and the isolation census — the ambiguity is now sharper, not resolved

The suspect-isolation census **rose 20.3%** (weekly mean 1,014.8 → 1,221.1) while confirmations
were flat (453 → 456). Confirmations per isolation-day therefore fell **0.0638 → 0.0534**, a
series low by a wide margin (previous low 0.0638, previous range 0.065–0.082).

Three readings, and the round does not pretend to choose:

* **(a) the detection net widened.** More suspects investigated per confirmed case means more
  effort per true case — ascertainment *improving*.
* **(b) confirmation throughput is constrained.** A pool growing 20% against flat output means
  mean residence time in the suspect pool rose ~20% — a direct, if crude, read on a
  **lengthening onset→confirmation delay**. This is right-truncation that will backfill, and
  it is why §9 slows the case delay mixture.
* **(c) the field is unstable.** 651 → 1,676 in two days (§3.1) is not epidemiology.

**The direct test is null.** Regressing ln(weekly confirmed cases) on ln(mean isolation census)
over 12 Sat-weeks gives slopes of **−0.27 (lag 0), −0.47 (lag 1 wk), −0.39 (lag 2 wk)** with
R² ≤ 0.18 — i.e. in this series a larger suspect census has **not** been followed by more
confirmations. The regression is confounded (the census trends up while cases trend down), so
it does not refute (a) or (b); it does mean there is **no basis for a signed upward tilt** on
the central path. The signal is therefore priced as **variance and as delay**, never as level:
`P_REPORT_SHOCK` is held at 0.15 two-sided, and §9 slows the case mixture.

### 3.5 Bloc composition — refreshed, reconciled, and cut harder anyway

The provincial split is **new this round** and comes from sources 7 and 8:

| | Ituri | Nord-Kivu | Haut-Uélé | residual | total |
|---|---|---|---|---|---|
| cumulative 2026-11-01 (source 7) | 7,431 | 2,518 | 467 | 116 | **10,532** = repo ✓ |
| cumulative 2026-11-07 (source 8) | 7,614 | 2,697 | 486 | — | **10,920** = repo ✓ |
| increment 11-02…11-07 (6 days) | **+183** | **+179** | **+19** | **+7** | **388** = repo ✓ |

Those six days are Mon–Sat, DOW exposure 5.932/7, so the weekly-equivalent split is ×1.18004:
**Ituri 215.95 · Nord-Kivu 211.23 · other 30.68** (sum 457.86, against the observed Sun–Sat
453). Shares: **Ituri 0.4716 · Nord-Kivu 0.4613 · other 0.0671** (was 0.463 / 0.453 / 0.084).

Measured weekly bloc ratios against the carried 2026-10-25…10-31 increments (233 / 228 / 42):
**Ituri 0.9268 · Nord-Kivu 0.9264 · other 0.7305**. Two things follow.

1. **The two main blocs are now moving in lockstep** — 0.9268 vs 0.9264. There is no
   provincial basis for an asymmetric tilt in either direction, so the per-bloc regime-shock
   mixture is made **exactly symmetric** (0.09 up / 0.09 down for Ituri and Nord-Kivu,
   0.10 / 0.10 for other).
2. **The mechanism has now missed in both directions.** Last round's carried composition
   implied **+0.49%/week** and the realised week was **+0.66%** — a hit. This round's *fresh*
   composition, share-weighted, implies **0.4716×0.9268 + 0.4613×0.9264 + 0.0671×0.7305 =
   0.9134**, i.e. **−8.7%/week** (the national series over the same window fell 453/503 =
   −9.9%); the week that followed came in at **456/453 = +0.7%** — a miss of comparable size
   in the opposite direction. A mechanism that
   misses up and then down at one-week horizons is close to uninformative for the national
   total.

&nbsp;&nbsp;Adopted: `SHRINK_MAIN = 0.20`, `SHRINK_OTHER = 0.12` →
**g_Ituri = 0.98532**, **g_NKivu = 0.98526**, **g_other = 0.96771** (computed in the script
from the measured ratios, not typed), per-bloc innovation sds 0.080 / 0.095 / 0.150 and AR(1)
memory 0.72 unchanged, and **`W_BLOC` cut 0.35 → 0.20**.

### 3.6 Why α = 0 is retained — re-tested on the current data, plus a live counter-example

`bt3` (inside `all_forecast_evidence_2026-11-17.py`) regresses the **realised** forward
per-week log growth on **ln ĝ** at the origin, over daily origins with whole-week aligned
histories:

| k | fitted relation (cases) | R² | n | decline bin (ĝ<0.98) realised/wk | flat bin | growth bin (ĝ>1.02) |
|---|---|---|---|---|---|---|
| 1 | realised/wk = **+0.0102 − 0.394·ln ĝ** | 0.033 | 115 | **1.0465** | 0.9579 | 1.0830 |
| 2 | −0.0075 − 0.346·ln ĝ | 0.129 | 108 | 1.0455 | 0.9437 | 0.9779 |
| 3 | −0.0107 − 0.138·ln ĝ | 0.069 | 101 | 1.0174 | 0.9549 | 0.9875 |
| 4 | −0.0112 − 0.111·ln ĝ | 0.059 | 94 | 0.9993 | 0.9626 | 0.9915 |

The slope is **negative at every horizon**: in this series a weak growth read has been followed
by a *rebound*. §3.5 supplies a fresh, independent instance at the provincial level. **α = 0 is
retained**, and the measured ĝ is used **only** as the reference regime for the turning points.

What *is* used from the phase is the measured **bias of the adopted level blend over post-peak
Saturday origins** — how much that blend has over-read the realised week k ahead since the
2026-08-15 peak. Computed in the script:

&nbsp;&nbsp;cases **−0.03862 / −0.05761 / −0.06773 / −0.08748**; deaths −0.04606 / −0.07488 /
−0.08386 / −0.09444.

**Halved** (`POSTPEAK_SHRINK = 0.50`, unchanged and validated by the round's own +1 score),
because the sample is selected with hindsight on "post-peak" and because the last seven weeks
have been flat rather than declining. Adopted **`PP_DRIFT` = −0.01931 / −0.02880 / −0.03387 /
−0.04374** (cases drive the shared national path; deaths inherit it through ρ).

### 3.7 Level estimators, adopted regime ĝ, Rt proxy

**Level.** All four blend members are whole Sun–Sat weeks (the anchor is a Saturday):

| estimator | window | cases | deaths | weight |
|---|---|---|---|---|
| `m7` | 2026-11-08…11-14 (1 week) | **456.0** | **245.0** | **0.50** |
| `prev7` | 2026-11-01…11-07 (1 week) | **453.0** | **220.0** | 0.15 |
| `m14` | 2026-11-01…11-14 ÷ 2 | **454.5** | **232.5** | 0.13 |
| `m28` | 2026-10-18…11-14 ÷ 4 | **480.25** | **251.75** | 0.22 |
| `cohort` (cross-check only) | Mon–Sat 11-09…11-14, DOW-scaled | 455.49 | 250.74 | — |
| `monsun` (cross-check only) | Mon–Sun 11-02…11-08 | 458.0 | 228.0 | — |

0.50×456.0 + 0.15×453.0 + 0.13×454.5 + 0.22×480.25 = **L0_cases = 460.69**
0.50×245.0 + 0.15×220.0 + 0.13×232.5 + 0.22×251.75 = **L0_deaths = 241.11**
**DC_NOW = 241.11 / 460.69 = 0.52337**, and `L0_deaths = L0_cases × DC_NOW` by construction.

**The level is the best identified it has been.** m7 (456.0), prev7 (453.0), m14 (454.5) and
both cross-checks (455.49, 458.0) lie inside a **1.1% range**; only m28 (480.25) is higher,
and it still carries the 509 and 503 weeks. That is why `LEVEL_LOGSD` is cut **0.080 → 0.070**
— a within-round argument that does not depend on the calibration record.

**The weight change (0.46/0.16/0.14/0.24 → 0.50/0.15/0.13/0.22), and its evidence.** Backtest
over every Saturday origin, log error of the realised week k ahead (bias / RMS):

| blend | cases k=1 full | k=4 full | cases k=1 post-peak | k=4 post-peak | deaths k=1 full | k=4 full |
|---|---|---|---|---|---|---|
| prior 0.46/0.16/0.14/0.24 | +0.037 / 0.221 | +0.144 / 0.420 | −0.040 / 0.117 | −0.089 / 0.175 | +0.074 / 0.284 | +0.225 / 0.597 |
| **0.55/0.13/0.12/0.20** | +0.035 / **0.219** | +0.141 / 0.416 | −0.038 / **0.116** | −0.086 / **0.175** | +0.069 / 0.279 | +0.219 / 0.586 |
| 0.70/0.10/0.05/0.15 | +0.031 / **0.218** | +0.137 / **0.411** | −0.035 / **0.116** | −0.083 / 0.175 | +0.061 / **0.275** | +0.210 / **0.571** |
| **m7 only** | **+0.024** / 0.222 | **+0.129** / 0.404 | **−0.027** / 0.120 | **−0.073** / 0.180 | **+0.046** / 0.275 | **+0.193** / 0.542 |
| m28 only | +0.073 / 0.256 | +0.183 / 0.463 | −0.056 / 0.126 | −0.116 / 0.176 | +0.146 / 0.373 | +0.302 / 0.722 |

The ordering is the same for a **third consecutive round** — m7-heavier blends have smaller
|bias| at every k for both metrics in both samples, with RMS differences inside Monte-Carlo
noise. The move is made but kept small, and **this round it is immaterial**: it shifts
L0_cases by **−0.10%** (461.13 → 460.69), because m7 and prev7 are 0.7% apart. That
immateriality is itself the point worth recording — the level question has gone quiet.

**Growth.** Seven estimators per metric, each on that metric's own non-overlapping Sat-ending
series:

| estimator | cases | deaths |
|---|---|---|
| 7-on-7 ratio | **1.00662** | **1.11364** |
| 2-week vs previous 2-week | 0.94775 | 0.92625 |
| 3-week vs previous 3-week | 0.99812 | 1.00000 |
| 4-week vs previous 4-week | 1.01881 | 1.03963 |
| post-peak average (from w/e 2026-08-15, 13 weeks) | 0.97299 | 0.96980 |
| log-linear regression, last 4 weekly levels | 0.95747 | 0.94409 |
| log-linear regression, last 6 weekly levels | 1.00230 | 1.01031 |
| **mean — adopted ĝ** | **0.98629** | **1.00053** |

* **Cases: ĝ = 0.98629/week (−1.37%).** Daily r = −0.00196. **Rt proxy** at a 15.4-day
  generation interval = 0.98629^(15.4/7) = **0.9701**. **Halving time 50.2 weeks.**
* **Deaths: ĝ = 1.00053/week (+0.05%) — flat, and above 1 for the first time in six rounds.**
  **Rt proxy = 1.0012.** No halving time.
* Both reads are soft and the deaths read is now a coin-flip: **four of seven** case
  estimators and **four of seven** death estimators are above 1, and dropping the two lowest
  gives ĝ_cases = **0.99977** and ĝ_deaths = **1.02668**. The declining case read rests on the
  post-peak average and the two regression estimators.
* **Alignment robustness.** On the Mon–Sun alignment (complete weeks only, newest ending
  2026-11-08) the same seven estimators give **ĝ_cases = 0.98493** and **ĝ_deaths = 0.99196**.
  Both alignments put both metrics below the branch cut of 1.00811, so the branch choice does
  not depend on alignment — but **the deaths margin is thin: 1.00053 against a cut of
  1.00811, 0.75%.** This is flagged in §5.4 as the least stable element of the round.

---

## 4. Deliverable 3.1 — Numbers

`forecasts/all/numbers/2026-11-17_full.csv` — **16 rows** (2 metrics × 2 types × 4 horizons).

### 4.1 Construction (three passes, 120,000 published paths, seed 20261117)

1. **Level.** `L0_cases = 460.69` from the four whole-week estimators and weights in §3.7.
   Each path draws a shared level factor `LogNormal(0, 0.070)` (cut from 0.080, §3.7).
2. **Bloc shares.** `s_Ituri ~ N(0.4716, 0.040)`, `s_other ~ N(0.0671, 0.016)`, North Kivu the
   remainder, renormalised — the refreshed, repo-reconciled composition of §3.5.
3. **Bloc growth.** Attractors 0.98532 / 0.98526 / 0.96771 (derived by shrinking the measured
   0.9268 / 0.9264 / 0.7305 toward 1 at 0.20 / 0.20 / 0.12), AR(1) memory 0.72, per-bloc
   innovation sds 0.080 / 0.095 / 0.150.
4. **Regime shocks**, per bloc, persistent from a uniformly chosen week: **exactly symmetric**
   this round — up 0.09 / 0.09 / 0.10 against down 0.09 / 0.09 / 0.10 (up mean +0.28, sd 0.14;
   down mean −0.25, sd 0.12). Symmetric because the two main blocs now move in lockstep
   (§3.5).
5. **Blend** toward flat persistence, geometric, `W_BLOC = 0.20`, **times the post-peak phase
   drift `exp(PP_DRIFT_k)`** of §3.6.
6. **Structural model error:** a widening random walk on the national log level, week-k step
   sd = **0.100·√k**, so the cumulative log-sd grows linearly in weeks. Symmetric in log,
   hence median-neutral.
7. **Reporting artifacts:** **15%** of blocks get a multiplicative shock — half a backlog
   release (×1.12–1.50), half a reporting gap (×0.68–0.92) — with 45% of the excess borrowed
   back from the next block. Held, not raised: the 11-02 publication gap is two weeks behind
   and the last 12 days are complete, but ECDC records DRC case and death data as "still under
   review and harmonisation" (source 8) and the isolation census is visibly unstable (§3.1).
8. **Deaths** = the path's reported cases level × the mean-reverting reported death-to-case
   ratio: per path `dc_target ~ N(0.505, 0.030)` and `φ ~ N(0.35, 0.25)` clipped to [0,1],
   with `ρ_k = dc_target + (0.52337 − dc_target)·φ^k`, times `LogNormal(0, 0.055)` per block,
   clipped to [0.25, 0.85].
9. **Observation noise:** a lognormal intensity multiplier (log-sd 0.098 cases / 0.112
   deaths), then Poisson.
10. `cumulative = anchor + cumulative sum of new` **on every path**; quantiles are read off the
    path distribution, never added.
11. **Bulk administrative death revision:** probability **0.05** per block (held — three clean
    weeks have accrued), shift **±Uniform(50, 320)**, floored at 0. The **ceiling is raised
    260 → 320** because source 7 documents the 2026-10-31 harmonisation as **+314 Ituri
    deaths** — the same event the repo shows as a −269 national register revision, i.e. a
    reallocation. It stays **additive** (a register reconciliation is a fixed number of
    records) and **two-sided**.

**Three passes.** *Pass 1* (30,000) measures the model's natural width and sets `widen`, a
median-neutral extra lognormal log-sd: `widen_c` = **0 / 0.0754 / 0.1383 / 0.1849** and, over
and above the widening the cases carry into deaths, `widen_d` = **0 / 0.0596 / 0.0604 /
0.1202**; 60% of the widen *variance* is a path-level draw. **At `+1` both widens are zero** —
the model's intrinsic spread (0.191 cases, 0.244 deaths) already exceeds the targets (0.180,
0.228), so the published `+1` width is the model's own, the conservative direction.
*Pass 2* (50,000, widening applied) sets `align`, a pure multiplicative shift so the published
median equals the documented central mechanism path: `align_c` = **1.0042 / 1.0040 / 0.9957 /
0.9917**, `align_d` = **1.0001 / 1.0032 / 1.0003 / 0.9992**. Both scalars are computed by the
script from the pilots, not typed in. *Pass 3* (120,000) is published.

**The documented central mechanism path, with arithmetic.**
`R_k = 0.4716·0.98532^k + 0.4613·0.98526^k + 0.0671·0.96771^k` = **0.984113 / 0.968498 /
0.953150 / 0.938063**; blended at `W_BLOC = 0.20`, `R_k^0.20` = 0.996802 / 0.993619 /
0.990449 / 0.987294; times `exp(PP_DRIFT_k)` = 0.980875 / 0.971611 / 0.966697 / 0.957203;
times `L0_cases = 460.69`:

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| combined multiplier | 0.977751 | 0.965400 | 0.957477 | 0.945039 |
| **central weekly-equivalent cases** | **450.44** | **444.75** | **441.10** | **435.37** |
| ρ (reported D/C) | 0.51143 | 0.50725 | 0.50579 | 0.50528 |
| **central weekly-equivalent deaths** | **230.37** | **225.60** | **223.10** | **219.98** |
| DOW exposure ÷ 7 | 1.15255 / 1.14653 | 1 | 1 | 1 |
| **central NEW cases** | **519.2** | **444.8** | **441.1** | **435.4** |
| **central NEW deaths** | **264.1** | **225.6** | **223.1** | **220.0** |

### 4.2 Published medians and the arithmetic behind them

| metric | type | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|
| cases | new | **520** | **445** | **441** | **435** |
| cases | cumulative | **11,896** | **12,350** | **12,802** | **13,249** |
| deaths | new | **264** | **226** | **223** | **219** |
| deaths | cumulative | **5,832** | **6,064** | **6,295** | **6,524** |

* **Weekly-equivalent conversion.** 520 × 7/8.06787 = **451.17**; 264 × 7/8.02569 = **230.26**.
  Against `L0_cases` = 460.69 the case medians are **−2.07% / −3.41% / −4.27% / −5.58%**;
  against `L0_deaths` = 241.11 the death medians are **−4.50% / −6.27% / −7.51% / −9.17%**.
  **A slow decline**, ≈ **−1.2%/week for cases** over four weeks, against a measured current
  regime of −1.37%/week and a bloc mechanism pointing −1.6%/week before shrinkage.
* `+1` cumulative = 11,376 + 520 = **11,896** ✓; deaths 5,568 + 264 = **5,832** ✓. **The
  identity holds at all 19 quantiles for both metrics by construction** (cases lo90
  11,376 + 381 = 11,757 ✓; hi90 11,376 + 713 = 12,089 ✓; deaths lo90 5,568 + 176 = 5,744 ✓;
  hi90 5,568 + 393 = 5,961 ✓) — enforced in the script and re-verified by the validator.
* Median cumulative at `+4` = **13,249** against 11,376 + (520 + 445 + 441 + 435) = 13,217:
  the median of the sum exceeds the sum of medians by 32 cases = **1.7% of the increment**, as
  it must for a right-skewed, positively-correlated path distribution. Deaths: 6,524 against
  5,568 + 932 = 6,500, **+2.5%**.
* **Sanity check on the `+1` block with no model at all.** The 8 days 2026-11-15…11-22 carry
  **1.15255** cases-weeks of exposure. "Repeat the trailing week" gives 456 × 1.15255 =
  **525.6**; the published median is **520**, **−1.1%** below. For deaths, "repeat" gives
  245 × 1.14653 = **280.9** against the published **264**, **−6.0%** below. **The −6% on deaths
  is the single most consequential judgment of the round**, and it is the D/C reversion of
  §3.3: if the reported D/C simply held at the anchor week's 0.5373, the `+1` median would be
  450.44 × 0.5373 × 1.14653 = **277.5**, i.e. **+5%** above what is published — comfortably
  inside the 90% band [176, 393].
* **Cumulative robustness.** A flat 460.69/week with no drift at all gives cumulative
  **13,290** at `+4` against the published **13,249** — a 0.3% difference. **The cumulative
  case forecast is essentially insensitive to the within-window shape.**
* **Reported death-to-case ratio of the published medians** (weekly-equivalent): `+1` 0.5104,
  `+2` 0.5079, `+3` 0.5057, `+4` 0.5034, against the anchor week's 0.5373, the blended 0.52337,
  the 12-week mean 0.4994 and the composition-implied 0.50482 — a monotone reversion toward the
  composition-implied value, by construction. The **cumulative reported CFR** moves from
  0.48945 at the anchor to **0.49241** at `+4`.

### 4.3 Risks to the central path, named

* **Upward.** Four of seven growth estimators for each metric are above 1 and ĝ_deaths is
  itself above 1; the last two weeks are +0.7%; the suspect-isolation census **grew 20%** so
  the pipeline holds a fifth more unresolved suspects than a week ago; the phase-split
  regression says weak weeks in this series have historically rebounded (+4.7%/wk at k=1 in
  the decline bin); contact follow-up at 69.8% means more true cases are being found late
  rather than not at all, and late finds land inside the window.
* **Downward.** Thirteen weeks past the peak with a post-peak average of 0.973/week; the
  refreshed provincial read has both main blocs at ~0.927/week; the confirmation yield is at a
  series low; ĝ_cases sits below 1 on both alignments.
* **Ambiguous in sign.** Everything that degrades access degrades *both* transmission control
  and case ascertainment: it pushes true incidence up and reported incidence down. Priced as
  variance (bloc log-sds 0.080–0.150, the 15% two-sided reporting-shock mixture), never as a
  signed effect. The yield/census divergence is the cleanest current example (§3.4).
* **Specific to deaths.** (i) φ — whether the current 0.5373 is an excursion or a level shift;
  §3.3's composition-implied 0.50482 is the strongest argument that it is an excursion, but it
  rests on cumulative provincial CFRs, which are backward-looking. (ii) Whether another **bulk
  register revision** lands inside the window — `P_DEATH_REVISION = 0.05` and the observed
  magnitude is now documented at **314 records**, more than a week's deaths.

### 4.4 Interval width, and why it grows the way it does

Implied predictive log-sd of weekly-equivalent `new` (90% range ÷ 3.28971, log scale), measured
on the published ensemble, with the calibration target in brackets:

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases | **0.191** (0.180) | **0.257** (0.257) | **0.334** (0.333) | **0.410** (0.409) |
| deaths | **0.244** (0.228) | **0.318** (0.309) | **0.388** (0.390) | **0.473** (0.470) |

The targets are last round's × **0.95** (§2.4b). From `+2` onward both grow **linearly in the
number of weeks** (+0.076/week cases, +0.081/week deaths), because forecast calibration
degrades roughly linearly rather than as √horizon, and because the structural uncertainty here
is about *which regime the curve is in* — a question that does not resolve by averaging. At
`+1` the model's intrinsic spread already exceeds the target for both metrics and the larger
intrinsic width is published.

The `+4` 90% interval for new cases is **[221, 851]** around 435, a factor of **3.85** (last
round 4.1); for deaths **[98, 464]** around 219, a factor of **4.73** (last round 5.1). The
deaths band stays the wider of the two and visibly fat-tailed on both sides, because of the
bulk-revision mixture. **Cumulative intervals widen far less in relative terms** because the
anchor dominates: the `+4` cumulative 90% range is **12,702–14,087** for cases (−4.1% / +6.3%
around 13,249) and **6,201–7,002** for deaths (−5.0% / +7.3% around 6,524).

### 4.5 Ascertainment and intervention assumptions

**These are forecasts of *reported confirmed* counts, and ascertainment is assumed stable in
expectation over 2026-11-15 … 12-13**, with deliberately two-sided uncertainty around that.
This is a real assumption and it is now in tension with one piece of evidence: **contact
follow-up fell 84% → 69.8% in three weeks** (§7). Two reasons it is nonetheless retained as a
*median* assumption. First, the reported series was **flat (453 → 456) across exactly the
period in which that fall happened**, so whatever ascertainment did is already in the level the
forecast starts from; imposing a further negative drift would double-count it. Second, a
degraded contact-tracing net shifts cases from *early* detection to *late* detection far more
than it removes them from the count altogether — which is a **delay** effect (§9, where the
case mixture is slowed) rather than a level effect. The two directions are priced against each
other through the 15% two-sided reporting-shock mixture; **no net trend is imposed**. The
consequence for interpretation is stated plainly in §10.2: if ascertainment *is* still falling,
flat reported counts mean a **rising** true epidemic.

The one place ascertainment is *not* assumed flat is the reported D/C ratio, where the model
carries a state in which the death net has permanently widened (step 8) — and §7 keeps the
death reporting rate above the case rate accordingly, which is what makes the reported
death-to-case relationship consistent with the two metrics having different ascertainment.

**Intervention effects assessed, not assumed.**
*Pharmaceutical — assessed as present but immaterial inside the window.* There is no licensed
vaccine or specific treatment for Bundibugyo virus (sources 8, 12). The ring-design platform
trial that began dosing in Bunia in late October (in-repo record, source 5) is, by `+4`, about
seven weeks into enrolment, and public summaries report that further candidate vaccines were
to be added to that trial in November. Any population-level effect on *reported* counts must
pass through an enrolment ramp, an immunity lag, the incubation period and an ~14-day
onset-to-report delay before it could touch the curve, against ~450 confirmed cases a week
nationally. **Median effect on all 16 published numbers: zero.** It is one reason the lower
tail is left generous rather than trimmed. *(No operational, clinical or protocol detail is
used or needed for this assessment, and none was sought.)*
*Non-pharmaceutical — yes, and mostly at the border.* The substantive measures on record
(source 8) are DRC's own exit measures — Bunia commercial flights suspended since 2026-06-06,
a 21-day international-travel restriction on anyone who has been in an affected province — and
Uganda's, South Sudan's and Rwanda's border postures. These affect §8, not §4; the DRC exit
measures have been in force throughout the window that sets λ_U, so they are already embedded
in the observed zero-event record rather than applied again. Inside DRC, movement restrictions
also *reduce case-finding*, a second reason not to treat them as an unambiguous downward force
on reported counts.

### 4.6 Sensitivity of the central path to the two mechanism choices

From `all_forecast_trace_2026-11-17.py` (mechanism arithmetic only, so it isolates the choice):

| variant | weekly-equivalent cases +1…+4 | `+1` NEW |
|---|---|---|
| **adopted** (fresh composition, `W_BLOC = 0.20`) | 450.4 / 444.8 / 441.1 / 435.4 | **519.1** |
| `W_BLOC = 0` (no provincial mechanism at all) | 451.9 / 447.6 / 445.4 / 441.0 | 520.8 |
| `W_BLOC = 0.35` on the fresh composition | 449.4 / 442.6 / 437.9 / 431.2 | 517.9 |
| **last round's carried 10-31 composition at `W_BLOC = 0.35`** | 454.1 / 452.1 / 452.4 / 450.6 | 523.3 |
| `POSTPEAK_SHRINK` 0 / 0.25 / **0.50** / 0.75 / 1.0 (bloc off) | 460.7 / 456.3 / **451.9** / 447.5 / 443.2 at +1 | — |

**The web-sourced composition is immaterial at `+1` (±0.8%) and moves `+4` by 3.5% at most.**
`POSTPEAK_SHRINK` is the larger lever: the full span from 0 to 1 moves the `+1` weekly level
by 3.8% and the `+4` level by 8.4%. Both spans are small against a `+1` predictive log-sd of
0.191, which is the honest reading: **the level, not the drift, is what this forecast is
about.**

---

## 5. Deliverable 3.2 — Turning points

`forecasts/all/turning_points/2026-11-17_full.csv` — **40 rows** (2 metrics × 5 events × 4
horizons).

### 5.1 Current dynamics of *new* reported counts (each metric from its own series)

* **New confirmed cases — a seven-week plateau whose downward break did not extend.**
  Anchor-aligned Sat-ending weekly levels 651 (peak, w/e 08-15) → 569 → 527 → 563 → 596 → 472
  → **395 (trough, 09-26)** → 477 → 434 → 477 → 509 → 503 → 453 → **456**. The seven weeks
  since the trough average 472.7 with a standard deviation of 26 (5.5%); the last two weeks
  are **+0.7%**. Seven growth estimators average **ĝ = 0.98629/week (−1.37%)**, four of them
  above 1; daily r = −0.00196; **Rt proxy 0.9701** at a 15.4-day generation interval; halving
  time 50 weeks. On the Mon–Sun alignment ĝ = 0.98493. **Read: a slow decline that is
  statistically hard to distinguish from flat.**
* **New confirmed deaths — flat, with the current week an upward excursion.** Weekly levels
  365 (peak) → 317 → 269 → 264 → 300 → 224 → **202 (trough)** → 213 → 222 → 225 → 280 → 262 →
  220 → **245**. The seven-on-seven ratio is **1.1136** and the four-week-on-four-week ratio
  **1.0396**, against a post-peak average of 0.9698 and a 4-week regression of 0.9441. Seven
  estimators average **ĝ = 1.00053/week (+0.05%) — above 1 for the first time in six rounds**;
  **Rt proxy 1.0012**. On the Mon–Sun alignment ĝ = 0.99196. **Read: flat, driven by a D/C
  excursion to 0.5373 against a composition-implied 0.50482 (§3.3), not by a rising case
  curve.**

### 5.2 Operationalisation

For each path and horizon k: `W_k = new_k × 7 / dowsum_k` (the weekly-equivalent level — **not**
the identity at `+1`, where the divisor is 8.06787 for cases and 8.02569 for deaths),
`c_k = ln(W_k / L₀)` the **net endpoint** change against the adopted current level, and
`m_k = k · ln ĝ` the current-regime projection. Constants, unchanged from every previous round:
`P = ln 1.075 = 0.072321` (the "net near-zero change" half-width), `b = 0.090`/week (the margin
that makes a rate "materially different"), `u = 0.040` (the fixed tolerance on the other side of
the current regime). Reference levels: **L₀_cases = 460.69** and **L₀_deaths = 241.11** (§3.7).

**Branch A — the rule used when the current regime is flat or declining** (this round, both
metrics):

| regime | rule on `c_k` |
|---|---|
| `reacceleration` | `c_k > P` |
| `peak_decline` | not reaccel. and `c_k ≤ m_k − b·k` |
| `continued_trend` | not reaccel., not peak, and `c_k ≤ min(m_k + u, P)` |
| `plateau` | everything else |

(Branch B is its exact mirror and is not used this round.) **Branch selection.** The branch is
chosen by whether branch A is non-degenerate at all four horizons — i.e. whether its `plateau`
band `(min(m_k + u, P), P]` is non-empty for k = 1…4, which requires
`ln ĝ ≤ (P − u)/4 = 0.008080`, i.e. **ĝ ≤ 1.00811**. With **ĝ_cases = 0.98629** and
**ĝ_deaths = 1.00053**, both metrics take **branch A**, and both alignments agree. **But the
deaths margin is only 0.75%** (1.00053 against 1.00811) — see §5.4.

**Thresholds, expressed directly as counts on the published `new` scale** (so they can be read
straight off the Numbers CSV, including the 8-day `+1` block):

| metric | | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|
| cases | `peak_decline` if new < | **478.6** | **374.3** | **337.4** | **304.1** |
| cases | `peak_decline` / `continued_trend` → `plateau` boundary | **545.1** | **466.4** | **460.0** | **453.7** |
| cases | `plateau` / `reacceleration` boundary | **570.8** | **495.2** | **495.2** | **495.2** |
| deaths | `peak_decline` if new < | **252.8** | **201.6** | **184.4** | **168.6** |
| deaths | `continued_trend` / `plateau` boundary | **287.9** | **251.2** | **251.4** | **251.5** |
| deaths | `plateau` / `reacceleration` boundary | **297.2** | **259.2** | **259.2** | **259.2** |

### 5.3 Published probabilities, and how each follows from the Numbers distribution

Every probability is the **weight of Numbers paths falling in that regime** — the same 120,000
paths, classified one by one. No path is classified from the median.

| metric | horizon | continued_trend | any_substantial_change | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|
| cases | +1 | 0.28 | **0.72** | 0.09 | **0.33** | 0.30 |
| cases | +2 | 0.33 | 0.67 | 0.09 | 0.25 | **0.33** |
| cases | +3 | 0.34 | 0.66 | 0.09 | 0.21 | **0.36** |
| cases | +4 | 0.35 | 0.65 | 0.08 | 0.19 | **0.38** |
| deaths | +1 | 0.23 | **0.77** | 0.06 | **0.42** | 0.29 |
| deaths | +2 | 0.30 | 0.70 | 0.04 | **0.34** | 0.32 |
| deaths | +3 | 0.32 | 0.68 | 0.03 | 0.31 | **0.34** |
| deaths | +4 | 0.34 | 0.66 | 0.03 | 0.28 | **0.35** |

*(Values are path fractions rounded to 2 dp, with the largest regime absorbing the ≤0.01
rounding residual so the four sum to exactly 1 and `any_substantial_change` = plateau +
peak_decline + reacceleration exactly.)*

**Worked trace for cases at `+1`, readable straight off the Numbers CSV.** L₀ = 460.69,
exposure factor 1.15255, ĝ = 0.98629 so `m₁ = −0.013805`; branch A.
* `peak_decline` needs `c₁ ≤ m₁ − b = −0.103805`, i.e. W₁ ≤ 460.69 × 0.901400 = 415.27,
  i.e. **new₁ ≤ 478.6**. The CSV has lo40 = 473 (30th pct) and lo30 = 485 (35th), so
  F(478.6) ≈ 0.300 + 0.05 × (478.6 − 473)/(485 − 473) = **0.323**. That rounds to 0.32; the
  four rounded regimes then sum to 0.99, and the ≤0.01 residual is absorbed into the largest
  regime, which is this one → published **0.33** ✓.
* `continued_trend`'s upper bar is `c₁ = min(m₁ + u, P) = +0.026195`, W₁ = 472.92,
  **new₁ = 545.1**. The CSV has hi20 = 544 (60th) and hi30 = 558 (65th), so F ≈ 0.604, and
  continued ≈ 0.604 − 0.323 = **0.280** → published **0.28** ✓.
* `plateau`'s upper bar is `c₁ = P = 0.072321`, W₁ = 495.24, **new₁ = 570.8**. The CSV has
  hi30 = 558 (65th) and hi40 = 572 (70th), so F ≈ 0.696, and plateau ≈ 0.696 − 0.604 =
  **0.092** → published **0.09** ✓.
* `reacceleration` = 1 − 0.696 = **0.304** → published **0.30** ✓.

**Worked trace for deaths at `+1`.** L₀ = 241.11, exposure factor 1.14653, ĝ = 1.00053 so
`m₁ = +0.000530`; branch A.
* `peak_decline` needs `c₁ ≤ −0.089470`, W₁ ≤ 220.48, **new₁ ≤ 252.8**. The CSV has lo20 = 250
  (40th pct) and lo10 = 257 (45th), so F(252.8) ≈ 0.400 + 0.05 × (252.8 − 250)/(257 − 250) =
  **0.420** → published **0.42** ✓.
* `continued_trend`'s upper bar is `c₁ = +0.040530`, W₁ = 251.08, **new₁ = 287.9**; the CSV has
  hi20 = 279 (60th) and hi30 = 288 (65th), so F ≈ 0.600 + 0.05 × (287.9 − 279)/(288 − 279) =
  **0.649**, and continued ≈ 0.649 − 0.420 = **0.229** → published **0.23** ✓.
* `plateau`'s upper bar is `c₁ = P`, W₁ = 259.19, **new₁ = 297.2**; the CSV has hi40 = 297
  (70th) and hi50 = 307 (75th), so F ≈ 0.700 + 0.05 × (297.2 − 297)/(307 − 297) = **0.701**,
  and plateau ≈ 0.701 − 0.649 = **0.052** → published **0.06** ✓ (the ensemble's own path
  fraction is 0.056; the 0.004 gap between it and the CDF interpolation is the interpolation
  error, well inside the validator's 0.05 tolerance, and no rounding residual is applied at
  this cell because the four rounded regimes already sum to exactly 1).
* `reacceleration` = 1 − 0.701 = **0.299** → published **0.29** ✓ (the ensemble's path
  fraction is 0.2949, which rounds down).

`all_forecast_validate_2026-11-17.py` re-derives **all 32** of these boundary probabilities
from the published Numbers quantiles by linear interpolation and requires each within 0.05 of
the published value; **all 32 pass, largest gap 0.009**.

### 5.4 Why the shape is what it is, and what is fragile about it

* **The branch flipped nothing this round** — both metrics stay on branch A, as last round.
  Under branch A `reacceleration` is a **fixed absolute bar** (the path ends more than 7.5%
  above the current level: 495.2 new cases or 259.2 new deaths per week at every horizon from
  `+2`) while `peak_decline` must beat a bar compounding at `ĝ·e^{−0.090}` ≈ −10.3%/week
  (cases) and −8.9%/week (deaths), falling to **304.1** and **168.6** per week at `+4`. The
  central path sits 2.1–5.6% (cases) and 4.5–9.2% (deaths) *below* the reference.
* **Cases: `peak_decline` is modal at `+1` and `reacceleration` from `+2` on.** At `+1` the
  decline bar (478.6) sits just below the 35th percentile of the published `new` distribution,
  so a third of the paths clear it; by `+4` the bar has compounded down to 304 and only 19% do,
  while the fixed +7.5% bar keeps catching 38% of an ever-wider distribution. **This is a
  property of the rule, not a claim that the epidemic is more likely to reaccelerate than to
  fall**: the regimes are endpoint-net definitions with asymmetric bars.
* **Deaths: `peak_decline` is strongly modal at `+1` (0.42) and stays the second regime
  throughout.** The reason is arithmetic and traceable: ĝ_deaths ≈ 1, so the decline bar is a
  flat −8.9% against L₀ = 241.11, i.e. **220.5 deaths/week — exactly the level of the week
  ending 2026-11-07** — while the central path is 230.4. So "peak_decline at `+1`" means
  precisely *"deaths fall back to the 11-07 level or below"*, and the model puts 42% on that.
  Given that the anchor week's D/C (0.5373) is a +6.4% excursion above the composition-implied
  0.50482, that is the right shape.
* **What is fragile.** (i) The **deaths branch margin is 0.75%** — ĝ_deaths = 1.00053 against a
  cut of 1.00811. One more week like the last (deaths +11%) would push ĝ_deaths above the cut
  and flip deaths to branch B, which would mirror the whole table (peak_decline would become
  the fixed bar and reacceleration the compounding one). The Mon–Sun alignment gives 0.99196,
  further from the cut, which is why branch A is taken with reasonable confidence — but a
  reader should know the deaths table is one week of data from mirroring. (ii) The regimes are
  defined on the **reported** series, so the reporting artifacts of §3.1 and §3.4 can change
  them: a backlog release inside a horizon block pushes paths into `reacceleration`, a
  publication gap into `peak_decline`. That is why `any_substantial_change` is 0.65–0.77
  everywhere.
* **Against last round's realisation** (§2.4a): the realised `+1` regimes were cases
  `continued_trend` and deaths `plateau`, which that round ranked third and fifth. This round's
  tables are no sharper — the largest single probability is 0.42 — and that is deliberate.

---

## 6. Deliverable 3.3 — Spillover

`forecasts/all/spread/2026-11-17_full.csv` — **80 rows** (9 neighbours + ANY_NEIGHBOUR × 2
events × 4 horizons).

### 6.1 Hazard model

Importations into neighbour *i* follow an inhomogeneous Poisson process whose intensity is
driven by **the same DRC reported-incidence paths used in Numbers**:

&nbsp;&nbsp;&nbsp;&nbsp;`Λ_imp,i(k) = λ_U · ξ · w_i · posture_i · X_k`, where `X_k` is that
path's cumulative new confirmed DRC cases through horizon k.

* `λ_U` = confirmed-importation hazard **per reported DRC case** on the Uganda corridor, the
  reference, re-estimated mechanically from the repo. Uganda recorded new confirmed cases on
  **9 distinct report days** over the first **1,048** DRC confirmed cases (to 2026-06-21,
  Uganda's last new case) and **zero** over the following **10,328** (to the anchor 11,376).
  The early regime — no border screening, outbreak not yet characterised — is down-weighted
  (×0.03) rather than discarded. Two corridor transits that produced **no confirmed Uganda
  case** are each counted as **half an event**: the Kenya index case, confirmed by source 8 to
  have travelled **from DRC via Uganda**, and the Nigeria case of 2026-10-20, confirmed by the
  same source to have been **a traveller from Uganda**. Both attributions are now externally
  documented rather than carried assertions.
  `λ_U ~ Gamma(a, rate b)` with `a = 0.5 + 0.03×9 + 0.5 + 0.5 = 1.77` and
  `b = 10,328 + 0.03×1,048 = 10,359.44`, mean **1.70859 × 10⁻⁴ per reported DRC case** —
  **−4.4% on last round's 1.7873 × 10⁻⁴**, entirely from 456 more DRC cases accruing with zero
  events.
  **Sensitivity on Uganda's `+4` imported probability** (`all_forecast_backtest_2026-11-17.py`,
  clean one-parameter sweeps against the published `+4` exposure of 1,873 median cumulative new
  cases): `nigeria_transit_weight` **0 → 0.164 · 0.25 → 0.193 · 0.5 → 0.219 · 0.75 → 0.247 ·
  1.0 → 0.271`; `posture_Uganda` **0.70 → 0.188 · 0.85 → 0.220 · 1.00 → 0.249**;
  `early_discount` **0 → 0.189 · 0.03 → 0.219 · 0.10 → 0.281**. The adopted triple reproduces
  the ensemble's published **0.221** to Monte-Carlo error.
* `ξ ~ LogNormal(−½·0.35², 0.35)`, mean-preserving — a **shared** export-intensity factor.
* `posture_i` — a forward multiplier for the border measures on record: **Uganda 0.85**,
  **South Sudan 1.05**, **Rwanda 1.05**, all others 1.00. **Unchanged**, and now externally
  confirmed (source 8): Uganda "maintains entry screening and temporary travel bans to and from
  DRC". Uganda's crossing *volume* falls while *detection* of whoever does cross rises, so the
  net effect on "≥1 officially confirmed case reported in Uganda" is a moderate cut, not an
  elimination; South Sudan's and Rwanda's reinforced screening raise detection without
  materially cutting volume, so they get a small net rise — a screening programme makes an
  importation *more* likely to become a *confirmed reported case*, which is what the event is.
  DRC's own exit measures (Bunia flights suspended since 2026-06-06; 21-day international-travel
  restriction for anyone from an affected province) have been in force throughout the window
  that sets λ_U, so they are embedded in the zero-event record rather than applied twice.

**Dependence assumption for ANY_NEIGHBOUR, stated and justified.** Neighbours are
*conditionally independent given* (a) the shared DRC reported-incidence path drawn from the
Numbers ensemble and (b) the shared export-intensity factor ξ. Both are genuine common drivers
— one national epidemic, one national export environment — so the marginals are **positively
dependent**, and ANY is read directly off the joint simulation (the fraction of paths on which
at least one neighbour records the event), never from a product formula. After rounding, ANY is
clamped into `[max_i p_i, min(1, Σ_i p_i)]` of the published per-neighbour values so the stated
bound holds on the file exactly as written; **the clamp was not binding at any horizon for
either event** (raw ANY imported 0.128 / 0.216 / 0.293 / 0.358 against bounds [0.071, 0.140] /
[0.124, 0.252] / [0.174, 0.360] / [0.221, 0.463]).

### 6.2 Corridor weights, and how the DRC trajectory near each border enters

Each `w_i` combines (1) the share of **currently active** DRC transmission in provinces adjacent
to *i*, (2) movement-corridor intensity, and (3) the neighbour's ability to detect and
officially confirm a case. The incidence shares that set them are the **refreshed** ones of
§3.5 (**Ituri 47.2% · Nord-Kivu 46.1% · other 6.7%**, of which Haut-Uélé is 19 of the 388 new
cases ≈ 4.9%).

| neighbour | adjacent DRC provinces (share of *current* incidence) | corridor | `w_i` | `posture` | `q_i` | imported by +4 |
|---|---|---|---|---|---|---|
| **Uganda** | Ituri (47.2%) **and** Nord-Kivu (46.1%) — **93.3% of the entire active epidemic**; the Kasindi–Mpondwe axis carried the Kenya case out of DRC | 7 PoEs, ~4,357 mean daily passengers (repo, pre-restriction), now restricted to screened essential travellers | **1.000** | **0.85** | **0.22** | **0.221** |
| **South Sudan** | Ituri's Aru/Aba northern tip; Haut-Uélé (486 cumulative, 4.9% of the week's incidence) including Dungu on the border | substantial informal and displacement movement; screening at Juba and key PoEs | **0.260** ↑ | 1.05 | 0.55 | 0.083 |
| **Rwanda** | Nord-Kivu (Goma–Rubavu, very high volume) and South Kivu | very high volume, but the active Nord-Kivu caseload remains Beni/Butembo/Mandima, ~250–350 km north of Goma | **0.160** ↓ | 1.05 | 0.26 | 0.053 |
| **Central African Republic** | Bas-Uélé, Sud-Ubangi and Nord-Ubangi | Zongo–Bangui is a major crossing | **0.130** | 1.00 | 0.55 | 0.040 |
| **Republic of the Congo** | Sud-Ubangi / Nord-Ubangi / Équateur river borders | river crossings; Kinshasa–Brazzaville | **0.060** | 1.00 | 0.47 | 0.020 |
| **Burundi** | South Kivu — Uvira–Gatumba | busy crossing, negligible adjacent incidence | **0.060** | 1.00 | 0.45 | 0.019 |
| **Tanzania** | Lake Tanganyika ferries from South Kivu / Tanganyika | low, far from active zones | **0.035** | 1.00 | 0.34 | 0.011 |
| **Zambia** | Haut-Katanga (Kasumbalesa) — no cases | very high trade volume but ~1,500 km from the epidemic | **0.028** | 1.00 | 0.36 | 0.009 |
| **Angola** | Kongo Central / Kwango / Lualaba — no cases | far | **0.022** | 1.00 | 0.38 | 0.007 |

**Two weights moved**, and only two, both on the refreshed composition: **South Sudan
0.250 → 0.260** (Haut-Uélé kept a non-trivial 4.9% of the week's incidence and WHO names Dungu
on the South Sudan border as the zone raising cross-border risk — source 11) and **Rwanda
0.170 → 0.160** (the Nord-Kivu share did not grow and the active Nord-Kivu caseload stays far
north of Goma). Each weight carries a floor of ~0.02 for long-range internal mobility.

**How §4 and §5 enter each neighbour's number.** The hazard is proportional to the *same*
path's cumulative reported incidence, so the spillover block inherits the Numbers distribution
exactly: the median cumulative DRC reported cases over the four blocks are **520 / 974 / 1,426 /
1,873**, which is the Numbers CSV's median cumulative minus the anchor (11,896 − 11,376 = 520;
12,350 − 11,376 = 974; 12,802 − 11,376 = 1,426; 13,249 − 11,376 = 1,873) **to the unit**.
**The composition still points at Uganda**: Ituri and Nord-Kivu together are 93.3% of the last
measured incidence and they are Uganda's two border provinces — a *higher* concentration than
the 91.6% of last round, which is why Uganda's fall (0.239 → 0.221, −7.5%) is smaller than the
fall in its drivers would imply on its own. Conversely, the `reacceleration` mass in §5 is
exactly what populates the upper tail: on paths where DRC reaccelerates, four-week exposure
exceeds 2,900 and Uganda's conditional importation probability exceeds 0.32.

### 6.3 Local transmission

Local transmission requires an importation, then `Bernoulli(q_i)`, then a full generation: the
secondary case is confirmed at `t_import + Gamma(mean 15.4 d, sd 9.3 d) + Gamma(mean 5 d,
sd 3 d)`. This is computed exactly, not by a first-event approximation:
`Λ_loc,i(k) = λ_U ξ w_i posture_i q_i Σ_j new_j · A_{j,k}`, with `A_{j,k}` the precomputed daily
convolution of the two gammas against block j's day-of-week profile (A = [[0.0088, 0.1455,
0.4421, 0.7095], [0, 0.0047, 0.1247, 0.4191], [0, 0, 0.0047, 0.1247], [0, 0, 0, 0.0047]]). This
makes `local_transmission ≤ imported_case` true by construction and puts essentially zero
probability inside the `+1` block for every neighbour.

**All `q_i` are unchanged**, with one external corroboration worth recording: **Kenya's single
importation produced eight further confirmed cases before being contained** (source 8; source 9
confirms all its contacts have now completed 21-day follow-up). Kenya has no DRC land border
and no Uganda-style restriction, and 1-for-1 is consistent with the mid-to-high `q_i` used for
neighbours in the same position. `q_Uganda = 0.22` remains the lowest of any neighbour
(crossings limited to screened essential travellers, transit barred for anyone with recent DRC
travel, 21-day quarantine for returning citizens), and the same measures *raise* the chance an
importation itself is confirmed, which is carried by `posture` on the importation arm — the two
effects pull in opposite directions on the two events, and the file shows it.

### 6.4 Published ANY_NEIGHBOUR and the bounds

| event | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| imported_case | **0.128** | **0.216** | **0.293** | **0.358** |
| local_transmission | **0.000** | **0.001** | **0.003** | **0.010** |

Bound check at `+4` for `imported_case`: `max_i p_i = 0.221` (Uganda) ≤ **0.358** ≤
`Σ_i p_i = 0.221 + 0.083 + 0.053 + 0.040 + 0.020 + 0.019 + 0.011 + 0.009 + 0.007 = 0.463` ✓.
For `local_transmission` at `+4`: 0.006 ≤ **0.010** ≤ 0.010 ✓. All 20 series are non-decreasing
across `+1…+4` and `local ≤ imported` at all 40 cells — checked by the validator on the
rounded, published values.

**Movement from last round.** ANY imported at `+4` **0.381 → 0.358**; Uganda 0.239 → 0.221;
South Sudan 0.087 → 0.083; Rwanda 0.059 → 0.053; CAR 0.045 → 0.040; Burundi 0.021 → 0.019;
RoC 0.021 → 0.020; Tanzania 0.013 → 0.011; Zambia 0.009; Angola 0.008 → 0.007. ANY local at
`+4` 0.012 → 0.010. The headline is **importation risk down about 6% across the board**, from
two multiplicative effects: a **−4.4%** fall in λ_U (456 more DRC cases, zero events) and a
**−4.5%** fall in the four-week DRC exposure (1,961 → 1,873 median cumulative new cases). The
only **redistribution** is the ±1 percentage-point swap between South Sudan and Rwanda
(§6.2), the first provincially-motivated weight move in three rounds.

### 6.5 Drivers I could not assess

(i) Crossing volumes for any border other than Uganda's — the repo carries PoE data only for
the seven DRC→Uganda points, and even that figure predates the restriction, so the 0.85 posture
multiplier is a judgment, not a measurement. (ii) Screening *coverage* or alert-system
*performance* in any neighbour — the Uganda dashboard has been static since 2026-07-28 and
source 8 gives no neighbour-side screening metrics. (iii) The current displacement picture —
the repo's IDP matrices predate this outbreak; WHO (source 11) names displacement as a driver,
and it is the one most likely to make these numbers too low. (iv) Whether Uganda's restriction
**redirects** movement to informal routes, including routes toward Rwanda and South Sudan.
(v) Whether enforcement matches announcement in any of the three countries. (vi) Whether the
Kenya or Nigeria clusters generate onward exportation to a DRC neighbour — Kenya's is now
closed (source 9), so this is less of a gap than last round. (vii) Province-level incidence
*inside* Ituri and Nord-Kivu: the composition is refreshed at province level but the zone-level
distribution — which is what actually determines border proximity — is not. If the Nord-Kivu
caseload has moved south toward Goma, Rwanda's weight is too low.

---

## 7. Deliverable 3.4 — Underreporting (present-state nowcast, keyed to 2026-11-14)

`forecasts/all/underreporting/2026-11-17_full.csv` — **6 rows** (3 quantities × 2 metrics).

### 7.1 The quantity

The share of **true** cases (by symptom onset) and **true** deaths (by date of death) occurring
up to 2026-11-14 that is **never** reported as confirmed. Reports that are merely pending are
*not* underreporting — they belong to §9. There are no horizons.

### 7.2 Signals triangulated

| signal | reading | direction |
|---|---|---|
| **Contact-tracing follow-up completeness — the one NEW quantified signal, and it is negative** | **69.8%** of identified contacts under follow-up in the affected provinces (source 8, data to 2026-11-08), against **84%** three weeks earlier (source 7, data to 2026-11-01) and **83.4%** on 2026-09-23 (source 11). A case found through contact tracing is a case found at all; a 14-point fall in three weeks is the most direct evidence available that the detection net is thinning. | **DOWN (both metrics, cases more)** |
| **Confirmation yield at a new series low** | confirmations per isolation-day **0.0821 → 0.0650 → 0.0748 → 0.0702 → 0.0710 → 0.0638 → 0.0534**. Under reading (b) of §3.4 this is delay, not loss; under reading (c) it is noise. | down (cases), partly offsetting |
| **Suspect-isolation census up 20%** | weekly mean 1,014.8 → 1,221.1. More suspects investigated per confirmed case **is** more detection effort — the one signal pointing the other way. | **up (both)**, offsetting |
| **Reported D/C above its composition-implied value** | 0.5373 against a provincially-weighted 0.50482 (§3.3). A reported CFR above what the geography implies is the signature of *case* under-ascertainment relative to deaths, not of a widened death net. | widens `r_D` vs `r_C` slightly |
| **Death register stable for three weeks** | the −269 / +314 harmonisation of 2026-10-31 has not recurred; the series is monotone and complete over the last 12 days. | up (deaths), small |
| **Resolution throughput recovered** | recoveries 116 → 143, resolutions 336 → 388, death share of resolutions 0.655 → 0.631 — the pipeline is working, not stalling. | up (both), small |
| **Observed vs expected CFR** | reported cumulative CFR 5,568/11,376 = **0.48945** against a BDBV historical band of **0.30–0.50** (sources 12, 14). | pins the *ratio* r_C/r_D, not the level |
| **External calibration of the level** | source 13's reanalysis of the 2007 Uganda BDBV outbreak found that correcting for under-ascertainment moved the CFR from 31% to 25% — a materially incomplete case count even in a 131-case outbreak with a concentrated response. This outbreak is six months old across **eight provinces and 67 of 178 health zones** (source 8). | anchors the level band |
| **Explicit external statement** | ECDC, source 8: "it is likely that the outbreak in DRC is larger than currently reported", attributed to gaps in epidemiological information and limited contact follow-up. WHO, source 11: conflict, insecurity, displacement and limited access hamper surveillance, case finding and contact tracing. | down, qualitative |
| **Suspected cases never tested** | **could not be assessed** — `national_cumulative_suspected_cases` ends 2026-08-04 and `..._under_investigation` ends 2026-07-11. | |
| **Serosurvey / capture–recapture / burial-registry comparison** | **could not be assessed** — none exists in-repo or in any source consulted. | |
| **Community-death share** | **could not be re-assessed** — the 63.7% of WHO DON622 (2026-10-07…10-20) has no newer reading; source 8 declines to quantify it. Carried unchanged into §9. | |
| **Province-specific reporting rates** | **could not be assessed** — provincial *cases* are now available (sources 7, 8) but no provincial denominator of suspected cases, contacts or deaths is published. | |

### 7.3 One distribution, three monotone transforms

The case reporting rate is a logit-normal, `r_C = expit(logit(0.610) + 0.625·z)` with
z ~ N(0,1); the death reporting rate is the **comonotone** transform
`r_D = expit(logit(0.610) + 0.625·z + δ)` with `δ ~ N(0.59866, 0.285)` — the *same* z, so the
two are coupled, and δ carries the evidence that deaths are better ascertained than cases
(δ_median = logit(0.740) − logit(0.610) = 1.04597 − 0.44731 = **0.59866**; the script computes
it from the two medians rather than taking it as a free parameter).
`underreporting_rate = 1 − r` and `underreporting_factor = 1/r` are monotone **decreasing**
transforms of the same draw, so medians map to medians and the interval bounds swap sides.
400,000 draws.

| metric | quantity | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| cases | reporting_rate | 0.359 | 0.506 | **0.610** | 0.705 | 0.814 |
| cases | underreporting_rate | 0.186 | 0.295 | **0.390** | 0.494 | 0.641 |
| cases | underreporting_factor | 1.23 | 1.42 | **1.64** | 1.98 | 2.79 |
| deaths | reporting_rate | 0.479 | 0.641 | **0.740** | 0.819 | 0.898 |
| deaths | underreporting_rate | 0.102 | 0.181 | **0.260** | 0.359 | 0.521 |
| deaths | underreporting_factor | 1.11 | 1.22 | **1.35** | 1.56 | 2.09 |

Transform checks: 1 − 0.814 = 0.186 ✓; 1 − 0.359 = 0.641 ✓; 1/0.814 = 1.228 → 1.23 ✓;
1/0.359 = 2.786 → 2.79 ✓; 1/0.610 = 1.639 → 1.64 ✓; deaths 1 − 0.898 = 0.102 ✓,
1 − 0.479 = 0.521 ✓, 1/0.479 = 2.088 → 2.09 ✓, 1/0.740 = 1.351 → 1.35 ✓. The validator
re-checks all **76** transform pairs against the published 3-dp rates; all pass.

**Internal consistency on the level.** `r_C/r_D = 0.610/0.740 = 0.8243`, so the implied **true**
cumulative CFR is 0.48945 × 0.8243 = **0.4035** — comfortably inside the BDBV historical
0.30–0.50 band (sources 12, 14) and between the 2007 Uganda adjusted figure (0.25–0.31) and the
2012 DRC broad-definition 0.47. Equivalently the medians imply true current flows of
**460.69/0.610 = 755 cases/week** and **241.11/0.740 = 326 deaths/week**, a **flow CFR of
0.4314** — up from 0.416 last round, which is the direct consequence of the reported D/C
rising to 0.5373, and still inside the band though nearer its top.

**Movement from the prior, and why it reverses direction.** Cases **0.620 → 0.610**; deaths
**0.745 → 0.740**; dispersion `R_LOGIT_SD` **0.610 → 0.625**. Last round nudged both rates *up*
on the flat-census/fewer-confirmations reading. That reading survives (the census is now 20%
larger), but it is now outweighed by a **quantified** signal in the other direction: contact
follow-up at 69.8%. Cases move twice as far as deaths because death detection depends far less
on contact tracing — a majority of confirmed deaths are community deaths found at or after
death, and the death register has been clean for three weeks. The dispersion widens because a
14-point move in three weeks in the one measurable ascertainment input is itself evidence that
the level is less well known than the narrower band implied.

---

## 8. Deliverable 3.5 — Late reporting (cohort week 2026-11-09 … 2026-11-15)

`forecasts/all/future_underreporting/2026-11-17_full.csv` — **18 rows** (9 per metric).

### 8.1 The quantity and the construction

The cohort is cases **by symptom onset** and deaths **by date of death** in
**2026-11-09 … 11-15**, restricted to those that **will eventually be reported as confirmed**
(so the delay CDF integrates to 1; never-reported events live in §7). `current_week_ending` =
**2026-11-15**, one day *after* `anchor_date` = 2026-11-14, because the anchor is a Saturday.
Cohort days carry ages 6 … 0 at 2026-11-15, weighted by each metric's own trend (**−0.196%/day**
for cases from ĝ = 0.98629, **+0.0076%/day** for deaths from ĝ = 1.00053), giving mean cohort
ages of **3.01 days** (cases) and **3.00 days** (deaths).

Delay distributions are three-component gamma mixtures. The three-component shape and the heavy
slow tail follow the structure source 16 finds empirically for reporting backfill (a fast
reporting-delay component plus a slower date-reassignment component, with rural low-density
regions backfilling more slowly); the right-truncation arithmetic is the standard one of
source 15, evaluating each cohort day's survival function at its age. Source 17 is the reason
the uncertainty is kept wide: nowcasts of this family are documented to fail when reported
incidence changes abruptly, which is exactly the §3.4 ambiguity.

**Cases (onset → confirmed report), mean 13.87 days:**

| weight | mean | sd | what it is |
|---|---|---|---|
| **0.555** | 8.0 d | 4.3 | live case-finding: onset → alert → sample → sitrep. Weight cut 0.57 → 0.555 and mean slowed 7.7 → 8.0 d on **three** signals: the suspect pool grew 20% against flat output, so mean residence time in it rose ~20% (§3.4b); the confirmation yield hit a series low 0.0534; and contact follow-up fell to 69.8% — a case not found through contact tracing is found later, through care-seeking or at death. |
| **0.325** | 12.4 d | 5.5 | detection at or after death: onset → death (~9.3 d) + ~3 d to confirm and publish. 48.9% of confirmed cases die and 63.7% of deaths are community deaths, so ≈ 0.489 × 0.637 = **31%** of confirmed cases are plausibly first detected at or after death; the weight is nudged 0.32 → 0.325 because the contact-tracing fall shifts cases from the live arm into this one. |
| **0.120** | 45 d | 30 | retrospective case-finding and reconciliation. Raised 0.11 → 0.12 on the same signals plus ECDC's statement that DRC data remain "under review and harmonisation". |

**Deaths (date of death → confirmed-death report), mean 5.98 days:**

| weight | mean | sd | what it is |
|---|---|---|---|
| **0.320** | 2.0 d | 1.3 | death in care of an already-confirmed case (WHO DON622: 36.3% in treatment centres); held, because the national community-death share has no newer reading. |
| **0.630** | 5.7 d | 3.4 | community death requiring post-mortem confirmation (63.7%); mean held at 5.7 d. |
| **0.050** | 35 d | 25 | retrospective reconciliation. **Restored** 0.045 → 0.050: last round cut it on two clean weeks, and source 7 then documented that the 2026-10-31 sitrep added **314 Ituri deaths** after harmonisation. Register revisions are lumpier, not lighter, than a smooth mixture suggests. |

**Cross-check against the generic surveillance benchmark** (50% of reports by ~6 days, 90% by
~13): the case mixture reaches 50% at day **9.5** and 90% at day **24.3**; deaths at **3.8** and
**10.6**. Slower than the European reference for cases — the expected direction for a rural,
access-constrained, partly post-mortem detection system, and the direction source 16 reports for
low-density regions — and essentially unchanged for deaths.

**Uncertainty:** a shared lognormal factor on all component scales (log-sd 0.22), a
per-component factor (log-sd 0.12), and a Dirichlet (concentration 50) on the mixture weights.
**120,000 scenarios.** On **every scenario** the identities hold exactly — the script records a
maximum absolute error of **2.2 × 10⁻¹⁶**, machine epsilon:

&nbsp;&nbsp;`unreported_this_week = Σ_k late_report_+k + still_unreported_+4` and
`still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j`,

because all three are computed from the same mixture survival function
`still_+k = Σ_a w_a Σ_j w_j (1 − F_j(age_a + 7k))`. Quantiles are then taken across scenarios,
so the identities hold only approximately for the **medians**, while at every quantile level
`still_unreported` is non-increasing in k and ≤ `unreported_this_week` (enforced in the script
and verified at all 19 levels by the validator).

### 8.2 Published medians

| metric | unreported_this_week | late +1 | late +2 | late +3 | late +4 | still +1 | still +2 | still +3 | still +4 |
|---|---|---|---|---|---|---|---|---|---|
| cases | **0.915** | 0.430 | 0.279 | 0.089 | 0.029 | 0.482 | 0.196 | 0.105 | **0.074** |
| deaths | **0.630** | 0.491 | 0.084 | 0.014 | 0.007 | 0.130 | 0.043 | 0.027 | **0.020** |

Median identity check: cases 0.430 + 0.279 + 0.089 + 0.029 + 0.074 = **0.901** against 0.915
(1.4 pp apart); deaths 0.491 + 0.084 + 0.014 + 0.007 + 0.020 = **0.616** against 0.630 (1.4 pp).
Both gaps are the expected difference between medians-of-sums and sums-of-medians and are far
smaller than the quantile spreads (the `+1` case late-report 90% interval alone is 0.257–0.559).

### 8.3 Reading, and the signals that could not be assessed

* **Right-truncation is large for cases and moderate for deaths.** 91.5% of the cases with onset
  in the cohort week have not yet been confirmed (up from 90.2% last round, on the slowed
  mixture); 63.0% of its deaths. The difference is structural: the case cohort's clock starts at
  *symptom onset* and must run through care-seeking, alerting and confirmation, whereas the
  death cohort's clock starts at *death*, by which point 32% of events belong to already-confirmed
  cases in care and need only to be recorded.
* **Delay shape: fast catch-up with a persistent tail.** 43.0% of the case cohort's eventual
  reports arrive in the first following week and a further 27.9% in the second; **7.4% arrives
  after four weeks** (up from 6.8% last round — the retrospective component was raised).
* **Metric difference, stated explicitly:** deaths backfill about **3.7× faster** than cases at
  `+1` (still_+1 0.130 vs 0.482), and the gap persists at every quantile. It is essentially
  unchanged from last round because the case mixture was slowed and the death retrospective tail
  restored, which move the ratio in opposite directions.
* **One indirect validation, and it is now neutral.** The 2026-11-10 cohort week
  (2026-11-02…11-08) was estimated at issue from six reported days at **457.0**; its eventual
  Mon–Sun total is **458.0**, i.e. **+0.2%**. Across three successive cohort weeks the
  sitrep-level daily backfill reads **+6%, −1.4%, +0.2%** — centred on zero. Sitrep-level
  backfill is therefore **not** reliably positive at the daily scale, which is a check on the
  *sitrep* delay, not the *onset* delay this deliverable models, and is the reason the fast
  component was slowed on the yield/contact-tracing evidence rather than on any backfill
  measurement.
* **Could not be assessed:** (i) the *trend* in the delay distribution — no line list with onset
  dates exists, and the confirmation-yield series confounds delay with ascertainment, which is
  precisely the §3.4 ambiguity; source 10 confirms the public line list is keyed to **date of
  confirmation**, not onset, so it cannot resolve it either; (ii) any direct onset-to-report
  distribution for this outbreak — the components are assembled from the published
  onset-to-death parameter, the ETU/community death split and a generic surveillance benchmark;
  (iii) whether bulk register revisions like the +314 are net *additions* of
  previously-unconfirmed community deaths, in which case the death cohort's backfill is lumpier
  than a smooth gamma mixture can represent — **still the single largest unresolved question in
  this deliverable**, and source 7's documentation of the +314 has made it more pressing, not
  less; (iv) whether the 20% jump in the isolation census is a widening net, a lengthening
  queue, or a data artifact (§3.4) — the three have different implications for this deliverable
  and the data at this cutoff cannot separate them; (v) province-level delay differences, since
  provincial *case counts* are now available but no provincial timeliness measure is.

---

## 9. Cross-deliverable coherence

### 9.1 Numbers ↔ turning points

The regime probabilities are **not** a separate model. The same 120,000 paths that produce the
Numbers quantiles are classified one by one into the four regimes on the weekly-equivalent
endpoint `c_k = ln(W_k/L₀)` (§5.2); no path is classified from the median.
`all_forecast_validate_2026-11-17.py` re-derives **all 32** boundary probabilities from the
**published Numbers quantiles alone**, by linear interpolation of the empirical CDF at the three
regime bars, and requires each within 0.05 of the published turning-point value: **all 32 pass,
largest gap 0.009** (trace in §5.3 for cases and deaths at `+1`). This is the strongest of the
five links — anyone with the Numbers CSV can reconstruct the turning-point CSV to two decimals.

### 9.2 Numbers ↔ underreporting

The Numbers forecast **reported confirmed** counts; ascertainment enters them only through
*changes* in reporting over the window. **Stable ascertainment in expectation is assumed**
(§4.5), with two-sided uncertainty through the 15% reporting-shock mixture, and the reason it is
retained in the face of §7's 69.8% contact-tracing signal is given in §4.5: the reported series
was flat across exactly the period in which that fall occurred, so the effect is already in the
starting level, and a thinning contact net shifts cases from early to late detection (a §8
delay effect) more than it removes them (a §7 loss effect).

**The reported death-to-case relationship is consistent with the two metrics having different
ascertainment.** The model forecasts a *reported* D/C of 0.5104 → 0.5034 across the window
(§4.2), reverting toward the composition-implied 0.50482 (§3.3). §7's medians say deaths are
better ascertained than cases by `r_C/r_D = 0.8243`. Multiplying: the implied **true** D/C of
the forecast flows is 0.5104 × 0.8243 = **0.4207** at `+1` falling to 0.4150 at `+4` — inside
the BDBV historical 0.30–0.50 band at every horizon, and consistent with the implied true
cumulative CFR of **0.4035**. If instead the two metrics were equally ascertained, the implied
true CFR would be 0.489, at the very top of the band; the gap between `r_C` and `r_D` is what
keeps the forecast's implied epidemiology plausible, and it is carried by the single parameter
δ, estimated from the two medians rather than set freely.

**Implied true flows:** 460.69/0.610 = **755 true cases/week** and 241.11/0.740 = **326 true
deaths/week** at the anchor. The forecast's `+4` reported level of 435 cases/week corresponds,
under the same ascertainment, to **713 true cases/week** — a 5.6% fall in the true epidemic over
four weeks, which is the same statement as the reported forecast because ascertainment is held
flat. **If ascertainment is in fact still deteriorating at the rate §7's contact-tracing signal
suggests, the true epidemic is flat or rising while reported counts fall**, and §4.3 lists that
as the leading upward risk.

### 9.3 Late reporting ↔ underreporting

The two **partition** the missing reports: §7 covers reports that never arrive, §8 the delay
among reports that do. Assuming the cohort week's ascertainment matches §7's, the share of the
cohort's **true** events reported by `+k` is `reporting_rate × (1 − still_unreported_+k)`:

| metric | +1 | +2 | +3 | +4 | ceiling (`r`) |
|---|---|---|---|---|---|
| cases | 0.316 | 0.490 | 0.546 | **0.565** | 0.610 |
| deaths | 0.644 | 0.708 | 0.720 | **0.725** | 0.740 |

**Plausibility check.** By four weeks after the cohort week, **92.6%** of the cases that will
*ever* be confirmed have been (0.565/0.610), and **98.0%** of the deaths (0.725/0.740). Both are
sensible: the remaining 7.4% of the case cohort sits in the 45-day retrospective component and
the remaining 2.0% of deaths in the 35-day one. At `+1` only **31.6%** of the cohort week's true
cases are on the books — which is exactly why the most recent week of the reported series must
never be read as a level, and why every level estimator in §3.7 is a **completed** week.

### 9.4 Late reporting ↔ numbers

Late reports arriving inside the horizon blocks **are** part of the reported counts in §4 — the
Numbers forecast reported arrivals, not onsets. The consistency requirement is that the backlog
assumed in §8 matches the backlog implicit in §4, and it does, in the following sense. In a
flat epidemic with a stable delay distribution, the reports arriving in any week equal the
eventual-report size of the cohorts feeding it; the model's `+1` reported level of 451.2
weekly-equivalent and §7's `r_C = 0.610` imply a true cohort size of **740/week**, against §7's
directly-estimated **755/week** at the anchor — a 2% gap, which is the 1.2%/week decline of the
central path plus rounding. The two deliverables are describing the same pipeline.

**Reading the recent data in light of §8.** The anchor week's 456 is *not* a count of cases with
onset that week — §8 says only **8.5%** of that cohort has been confirmed. It is the arrivals
from cohorts centred ~14 days earlier. This is why the 20% jump in the suspect-isolation census
is read in §3.4 as a possible *delay* signal rather than a level signal, why §8 slowed the case
mixture, and why §4 holds `P_REPORT_SHOCK` at 0.15 two-sided rather than tilting it: a longer
queue moves reports between blocks without changing their total, and the `BORROW = 0.45`
mechanism in §4.1 step 7 is exactly that between-block transfer.

### 9.5 Spillover ↔ the rest

Same anchor (11,376 at 2026-11-14), same hotspot read, same ensemble. The spillover exposure
`X_k` is drawn path-by-path from the **Numbers** ensemble, and its medians (520 / 974 / 1,426 /
1,873) equal the published Numbers median cumulative minus the anchor **to the unit** (§6.2).
The §5 `reacceleration` mass is the same mass that populates the spillover upper tail.

**How the DRC trajectory near each border enters each neighbour's number.** The refreshed
composition (§3.5) puts **93.3%** of current incidence in Ituri and Nord-Kivu — Uganda's two
border provinces — so Uganda carries `w = 1.000` and a `+4` probability of 0.221, six times the
next-largest after South Sudan. Haut-Uélé's 4.9% share, including Dungu on the South Sudan
border, is why South Sudan's weight rose to 0.260 and why it is the only neighbour whose
probability fell by less than the national average. Rwanda's fell most in relative terms
(0.059 → 0.053, −10%) because its weight *and* the national exposure both fell: Nord-Kivu's
share did not grow and its active caseload stays 250–350 km north of Goma. Every other
neighbour's probability moved down by the same ~6% as the national exposure and λ_U, because
there is no provincial information that distinguishes them.

---

## 10. Self-check summary

| check | result |
|---|---|
| **Headers** | all five match the required schema exactly (validator, string comparison) |
| **Row counts** | numbers **16**, turning points **40**, spillover **80**, underreporting **6**, late reporting **18** ✓ |
| **Shared frame** | `forecast_date` 2026-11-17, `anchor_date` 2026-11-14, `days_from_anchor` 8/15/22/29 and `horizon_date` 11-22/11-29/12-06/12-13 are **identical across every CSV that carries them**; `current_week_ending` 2026-11-15 and `horizon_week_ending` = `horizon_date` at the same +k ✓ |
| **Interval ordering** | ascending at all 19 levels in every row of Numbers, Underreporting and Late reporting ✓ |
| **Numbers** | cumulative ≥ anchor and non-decreasing across horizons at **every quantile**; `+1` cumulative = anchor + `+1` new at **all 19 quantiles** for both metrics; all values non-negative integers ✓ |
| **Turning points** | `continued_trend + any_substantial_change = 1` and `any = plateau + peak_decline + reacceleration` exactly, at all 8 metric×horizon cells; probabilities to 2 dp; **all 32 boundary probabilities re-derived from the published Numbers quantiles, largest gap 0.009**; non-monotone across horizons, as a point-in-time quantity may be ✓ |
| **Spillover** | all 20 series non-decreasing across `+1…+4`; `local ≤ imported` at all 40 cells; `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` at all 8 event×horizon cells; probabilities to 3 dp; neighbour set exactly the nine land-border countries + ANY_NEIGHBOUR ✓ |
| **Underreporting** | **76** monotone-transform checks pass (`1−r` to 3 dp, `1/r` to 2 dp, bounds swapped); `reporting_rate ∈ (0,1]` ✓ |
| **Late reporting** | identities exact on **every** scenario (max abs error 2.2 × 10⁻¹⁶); `still_unreported` non-increasing in k and ≤ `unreported_this_week` at **all 19 quantile levels**; fractions ∈ [0,1] to 3 dp; median identity gaps 0.014 for both metrics, as expected ✓ |
| **Step-4 relationships** | §9.1–§9.5, each with arithmetic ✓ |
| **Traceability** | every published value is produced by `all_forecast_full_2026-11-17.py` from named constants; §4.2, §5.3, §6.4, §7.3 and §8.2 give the arithmetic; `all_forecast_trace_2026-11-17.py` re-derives §9 from the CSVs ✓ |
| **Data discipline** | every **national** current-outbreak count traces to `data/processed/DRC_numerical_data_daily.csv`; the one web-sourced current-outbreak quantity (the provincial split) is cited with URL and date, **reconciles to the repo's national increment to the unit**, and is shown immaterial (§4.6) ✓ |
| **Safety boundary** | all sources used are population-level surveillance, risk-assessment or forecasting-method material. No laboratory, diagnostic, clinical-treatment, dosing, specimen-handling or other operational biological content was sought, opened, stored or used, and the vaccine-trial assessment in §4.5 is made entirely from enrolment timing and population-scale arithmetic ✓ |

### What a reader should take away

The plateau held: reported confirmed cases went 453 → 456 and the central forecast is a **slow
decline of ~1.2%/week**, reaching **13,249 cumulative cases and 6,524 cumulative deaths by
2026-12-13**, with 90% intervals of 12,702–14,087 and 6,201–7,002. Deaths jumped 220 → 245, but
a provincially-weighted CFR computed from fresh ECDC data says the national reported D/C
*should* be 0.5048, so the week's 0.5373 is read as an excursion and the deaths path reverts —
the single most consequential judgment of the round, worth −6% on the `+1` death median and
fully reversible inside the published band. Turning points are deliberately unsharp (largest
probability 0.42) and the deaths table sits 0.75% from a branch flip. Spillover risk fell ~6%
to **0.358** for at least one neighbour reporting an imported case by 2026-12-13, still
overwhelmingly Uganda (0.221), because 93.3% of current incidence is in its two border
provinces. The honest headline on the two reporting deliverables is that this round's one
*quantified* ascertainment signal — contact follow-up at **69.8%**, down from 84% in three
weeks — points **down**, reversing last round's nudge: roughly **39% of true cases** and
**26% of true deaths** are estimated never to be reported as confirmed, and if that
deterioration continues, a flat reported curve is hiding a true epidemic that is not falling.
