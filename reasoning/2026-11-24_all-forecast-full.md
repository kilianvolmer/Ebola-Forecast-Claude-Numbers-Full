# 2026 Bundibugyo virus disease outbreak — DR Congo — complete forecast set

**forecast_date 2026-11-24 · information cutoff 2026-11-24T01:00Z · anchor 2026-11-20
(cases 11,762 / deaths 5,775)**

Five deliverables, one shared frame, one pass:

| deliverable | file | rows |
|---|---|---|
| 3.1 Numbers | `forecasts/all/numbers/2026-11-24_full.csv` | 16 |
| 3.2 Turning points | `forecasts/all/turning_points/2026-11-24_full.csv` | 40 |
| 3.3 Spillover | `forecasts/all/spread/2026-11-24_full.csv` | 80 |
| 3.4 Underreporting | `forecasts/all/underreporting/2026-11-24_full.csv` | 6 |
| 3.5 Late reporting | `forecasts/all/future_underreporting/2026-11-24_full.csv` | 18 |

## 0. Headline

**The anchor is a Friday this round, so the whole weekly frame re-aligns from Sat–Fri weeks
to Sat–Fri weeks ending Friday — and on that alignment the plateau is finally bending.** The
last six Friday-ending weeks of reported confirmed cases are 501 · 461 · 538 · 464 · 438 ·
**446**; the three-week block 2026-11-01…11-20 is **−10.1%** on the three before it (0.9650/week), and the
seven growth estimators now average **ĝ = 0.9732/week (−2.7%)** against 0.9863 last round,
with only one of seven above 1 (was four of seven). **Deaths are flat**: 244 · 230 · **243**,
ĝ = 0.9966.

The central path is a **slow decline of about 1.3%/week in reported confirmed cases**, taking
cumulative cases to **13,665** and cumulative deaths to **6,763** by 2026-12-20 (90%
intervals 13,116–14,488 and 6,439–7,242). The `+1` block is **nine** days
(2026-11-21…11-29), so its median of **567** new cases is **441/week**, −1.8% on the anchor
level.

Four things are genuinely new this round, and each changed a parameter:

1. **A refreshed, fully reconciled provincial composition** (ECDC event update 2026-11-19,
   data to 2026-11-16). Its **eight** provincial cumulative case figures sum to **11,504**
   and its eight death figures to **5,630** — *exactly* the repo's 2026-11-16 row. Ituri's
   share of new cases rose to **50.9%** while **Nord-Kivu's fell 46.1% → 39.0%** and is
   falling at −15%/week. But the mechanism's implied *national* growth has now read +0.5%,
   −8.7% and **+1.9%** across three rounds against a national series that barely moved, so
   `W_BLOC` is cut **0.20 → 0.12**. The provincial data are kept for what they are good at:
   composition (spillover weights, §6) and the composition-implied death-to-case ratio (§3.3).
2. **The death-to-case reversion call is revised.** Last round assumed 0.5373 was an
   excursion reverting to 0.505; it did not revert (0.5259 · 0.5251 · **0.5448**) and deaths
   came in above the published median for a second round. `DC_TARGET` is raised **0.505 →
   0.513** and `φ` **0.35 → 0.45**, with a new, explicit structural argument: deaths lag
   cases by ~9.3 d, so in a declining epidemic the contemporaneous D/C overstates the lagged
   ratio by ĝ^−1.3 = **+3.5%**, and the gap persists as long as the decline does.
3. **Contact-tracing follow-up recovered to 81.6%** (ECDC 2026-11-19) from 69.8% ten days
   earlier — reversing the signal last round cut the reporting rates on. But Africa CDC
   (2026-11-15) supplies a **new, quantified counterweight**: **more than 80% of new cases
   arise outside known contact lists**, and **more than 65% of deaths occur in the
   community**. The case reporting rate is moved back only halfway (0.610 → **0.615**), the
   death rate down a hair (0.740 → **0.738**), and the dispersion **widened** because the one
   measurable ascertainment input has read 84% → 69.8% → 81.6% in two and a half weeks.
4. **The suspect-isolation census nearly doubled** — weekly mean 1,009.8 → 1,125.3 →
   **1,812.1** — while confirmations stayed flat, so confirmations per isolation-day fell to
   **0.0352**, a series low far below the previous low of 0.0534. Treated, as always, as
   **delay and variance, never as level**: the case delay mixture is slowed again (mean
   13.9 → **14.9 d**) and `P_REPORT_SHOCK` raised 0.15 → 0.17.

The 2026-11-17 round scored **well on both metrics**: cases `+1` log error **−0.013**
(z = −0.07), deaths **+0.037** (z = +0.15), both inside 90%.

---

## 1. Sources

### 1.1 Outbreak data — in-repo (EVERY national current-outbreak count traces to these files)

| # | file | what is taken from it |
|---|---|---|
| 1 | `data/processed/DRC_numerical_data_daily.csv` | the **only** source of DRC national confirmed case and death counts. 182 rows, 2026-05-14 … **2026-11-20**. Anchor row 2026-11-20: cases **11,762**, deaths **5,775**, recovered **3,240**, suspects in isolation **2,036**. Every weekly level, growth estimator and ratio below is computed from this file. |
| 2 | `data/processed/DRC_numerical_data_daily_metadata.json` | provenance: the 2026-11-20 row is an INSP sitrep-grid fallback from **SitRep n°190 of 2026-11-20** (`insp.cd/sitrep-n190-mve-bdbv-20-11-2026/`, PDF `SitRep_N190_20-11-2026_corrige_VF-1.pdf`); the mirrored GitHub series `INRB-UMIE/BDBV2026-Data` also ends **2026-11-20 at 11,762 / 5,775 / 3,240**. The two agree to the unit. |
| 3 | `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda's May–July 2026 cases in this outbreak: cumulative **20**, **9** report-days carrying a new confirmed case, last new case **2026-06-21**. Drives λ_U in §6.1. |
| 4 | `data/processed/uganda/numerical_data_uganda_numerical_values.csv` + metadata | Uganda dashboard, **static since 2026-07-28** (20 cumulative, 2 deaths, 15 imported / 5 local, 2,105 inbound / 1,714 outbound travellers, 5,465 screened). Corridor-volume order of magnitude only. |
| 5 | `data/processed/README_bdbv2026_mobility_data.md` | the seven DRC→Uganda points of entry and their pre-restriction passenger volumes (~4,357 mean daily); the only in-repo corridor measurement, and only for Uganda. |
| 6 | `data/processed/outdated_INSP_reports.csv` | the record of superseded sitreps; confirms no superseding event touches the last four weeks. |
| 7 | `reasoning/2026-11-17_all-forecast-full.md` | the previous round (a **prior**, scored in §2.4, not copied). Also the in-repo record of the **2026-11-02…11-07 provincial increments** (Ituri +183, Nord-Kivu +179, other +26 = 388) used as the denominator of this round's bloc ratios, and of the carried epidemiological parameters (onset-to-death ≈ 9.3 d; generation interval 15.4 d sd 9.3; secondary-case confirmation 5 d sd 3). |
| 8 | `forecasts/all/{numbers,turning_points,spread,underreporting,future_underreporting}/*_full.csv` | **all 17 previously published rounds**, scored against what the series has since recorded (§2.4). |

### 1.2 Web sources (accessed 2026-11-24; every one published at or before the cutoff)

All are population-level surveillance, risk-assessment or forecasting-method material. No
operational biological, laboratory, clinical, diagnostic, specimen-handling, dosing or other
protocol-like content was sought, opened, stored or used.

| # | source (URL, date) | what is used |
|---|---|---|
| 9 | **ECDC**, *Ebola disease caused by Bundibugyo virus — multi-country*, event update **2026-11-19** (data to 2026-11-16) — https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-11-19 | **NEW this round.** Provincial cumulative cases/deaths and health zones: Ituri 7,911 / 3,738 (28 of 36 HZ); Nord-Kivu 2,925 / 1,623 (17 of 34); Haut-Uélé 532 / 229 (8 of 13); Tshopo 108 / 33 (7 of 23); Bas-Uélé 13 / 4 (4 of 11); Nord Ubangi 10 / 1 (2 of 11); Sud-Kivu 3 / 1 (1 of 34); Sud Ubangi 2 / 1 (1 of 16). **Sums: 11,504 cases and 5,630 deaths = the repo's 2026-11-16 row exactly.** 68 of 178 health zones. **Contact follow-up 81.6%.** "It is likely that the outbreak in DRC is larger than currently reported." Uganda 20 cases (outbreak over), Kenya 9 / 2, Nigeria 1 (medevac to Switzerland, discharged). No border closures or travel restrictions described. |
| 10 | **ECDC**, event update list for the same event (10–19 Nov entries) — https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026 | DRC national totals on 10, 11, 12, 13, 16 and 19 Nov: 10,990/5,354 · 11,042/5,387 · 11,114/5,433 · 11,197/5,471 · 11,376/5,568 · 11,504/5,630 — **each identical to the repo's row for the matching data date**. No update is dated 20–24 November. |
| 11 | **ECDC**, *Ebola disease: Multi-country outbreak 2026*, page last updated **2026-11-16 16:00** — https://www.ecdc.europa.eu/en/node/41929 | DRC 11,376 / 5,568 at 2026-11-14 (= repo). Eight affected provinces named. Uganda's outbreak ended; Kenya 9/2 with all contacts cleared by 2026-11-11; Nigeria's 62 contacts cleared 2026-11-11; France 1; Germany 2 medevac; Netherlands 1; UK 2. Used for the spillover precedent set and for `q_i`. |
| 12 | **Al Jazeera / Reuters**, *Africa CDC says Ebola outbreak in DR Congo "still not under control"*, **2026-11-15** — https://www.aljazeera.com/news/2026/11/15/africa-cdc-says-ebola-outbreak-in-dr-congo-still-not-under-control | **NEW and consequential.** Africa CDC DG Jean Kaseya: **more than 80% of new cases arise outside known contact lists**; **more than 65% of deaths occur in the community** rather than in health centres. Only **$1.3bn of $2.9bn** pledged has been released; DRC health workers unpaid for months; delayed detection, conflict, insecurity and restricted access in Ituri. WHO DG: transmission **slowing in several early epicentres**; ≥3,000 recovered. Two vaccines in trials with **results expected early 2027**. |
| 13 | **Daily Sabah / AFP**, *Africa battles Ebola surge as ministers reject border closures*, **2026-10-30** — https://www.dailysabah.com/world/africa/africa-battles-ebola-surge-as-ministers-reject-border-closures | 40+ African health ministers agreed to **keep borders open** and monitor cross-border movement rather than close. Africa CDC's list of ten at-risk countries (Rwanda, Kenya, Tanzania, Angola, Burundi, CAR, Republic of Congo, Ethiopia, South Sudan, Zambia), with **South Sudan singled out as especially vulnerable** because of conflict and humanitarian constraints. DRC running ~400–500 new confirmed infections weekly, "relatively stable". |
| 14 | **WHO AFRO**, *Intensifying cross-border collaboration to curb the Ebola outbreak* — https://www.afro.who.int/countries/uganda/news/intensifying-cross-border-collaboration-curb-ebola-outbreak | a Kampala meeting of DRC, Uganda and South Sudan health ministers on joint surveillance at border crossings, information sharing and rapid alert systems; IOM supporting points of entry along the DRC–Uganda–South Sudan corridors. **Its publication date could not be confirmed from the page**, so it is used only as qualitative corroboration of the South Sudan posture move, never as a quantitative input. |
| 15 | **WHO**, Disease Outbreak News **DON618**, **2026-09-25** — https://www.who.int/emergencies/disease-outbreak-news/item/2026-don618 | risk assessment (2026-08-14) **very high** in DRC, **high** for land-border neighbours, low elsewhere; **Dungu** (Haut-Uélé, on the South Sudan border) named as raising cross-border risk; community deaths "continuously high"; conflict, insecurity and displacement hamper case finding and contact tracing; contact follow-up 83.4% on 2026-09-23. |
| 16 | **WHO**, DON622 (2026-10-07…10-20 window) — carried via source 7 | community-death share **63.7%**, the previous reading that source 12 now updates to ">65%". |
| 17 | CEPI, *Ebola Bundibugyo* — https://cepi.net/ebola-bundibugyo | WHO's CFR band for the two previous BDBV outbreaks, **≈30–50%**. Anchors the plausibility band for the *true* CFR implied by §7. (Carried via source 7; not re-fetched.) |
| 18 | CDC *Emerging Infectious Diseases* 32(10), 2007 Uganda BDBV reanalysis — https://wwwnc.cdc.gov/eid/article/32/10/26-1175 | adjusting for case under-ascertainment moved the CFR **31% → 25%**; Rₑ 1.55 falling below 1 after intervention. (Carried via source 7.) |
| 19 | Preprints.org 202606.0743v1, historical BDBV outbreak analysis — https://www.preprints.org/manuscript/202606.0743/v1 | per-outbreak CFR point estimates (2007 Uganda ≈32–34%; 2012 DRC ≈34% confirmed, ≈47% broad). (Carried via source 7.) |
| 20 | Höhle & an der Heiden right-truncation nowcasting, via the R `surveillance` docs — https://rdrr.io/pkg/surveillance/man/nowcast.html | the standard right-truncated nowcast formulation: evaluate the delay survival function at each cohort day's age. §8 implements exactly that. (Carried via source 7.) |
| 21 | medRxiv 2025.11.25.25340977, *Characterizing spatiotemporal patterns of case reporting backfill* — https://www.medrxiv.org/content/10.1101/2025.11.25.25340977v1.full-text | backfill is well described by a **mixture** of a fast reporting-delay component and a slower date-reassignment component; **rural low-density regions backfill more slowly**. Supports the three-component shape and heavy tail in §8. (Carried via source 7.) |
| 22 | *Nowcast-It* (MDPI *Viruses* 17(12):1598 / medRxiv 2025.08.19.25333998) — https://www.medrxiv.org/content/10.1101/2025.08.19.25333998.full.pdf ; Akhmetzhanov et al., *Epidemics* (2019) — https://doaj.org/article/a7cb0281165d4128b8416fae98a9242c | used **qualitatively only**: reverse-time-hazard / survival nowcasting of right-truncated weekly incidence is the standard family, and such nowcasts **fail when reported incidence changes abruptly** — the reason §8's uncertainty is deliberately wide and §3.4's ambiguity is left unresolved rather than decided. (Carried via source 7.) |

**Data-discipline statement.** Every **national** current-outbreak figure in this round comes
from file 1. The one web-sourced current-outbreak quantity is the **provincial split** of the
2026-11-08…11-16 national increment (source 9); it is used only as a composition weight, its
eight provincial cumulatives **reconcile to the repo's national row to the unit** for both
metrics, and the mechanism it feeds carries weight `W_BLOC = 0.12` — which §4.6 shows moves
the `+1` median by **0.02%**. Sources 10 and 11 independently reproduce the repo's rows at six
separate dates. **No disagreement with the series is found this round.** (Source 12's "more
than 11,200 cases and 5,500 deaths" is a rounded government figure quoted on 2026-11-15,
consistent with the repo's 11,432 / 5,593 at 2026-11-15; source 13's "about 10,170" on
2026-10-30 is likewise a rounded, slightly stale restatement. Neither is used as a count.)

### 1.3 Scripts (stdlib only, no numpy; run with `python3 -I`)

| script | what it does |
|---|---|
| `reasoning/code/all_forecast_evidence_2026-11-24.py` | evidence pass: data-quality screen, both weekly alignments, DOW profile, level estimators, **backtest of six candidate blend weights over every daily origin**, seven growth estimators per metric, D/C AR(1), isolation / yield / resolution accounting, phase-split (α) regression, post-peak blend bias, and the **full 16-round `+1` calibration record** (now including the nine pre-2026-09-28-schema rounds, filtered to their DRC rows). Writes `reasoning/code/_all_forecast_evidence_2026-11-24.json`. |
| `reasoning/code/all_forecast_backtest_2026-11-24.py` | scores the 2026-11-17 round's `+1` block with the generator's own EWMA DOW profile and classifies the realised block into that round's **own** turning-point regimes; re-prints the 16-round record and the spillover non-event. |
| `reasoning/code/all_forecast_full_2026-11-24.py` | **produces all five CSVs.** Every judgment call is a named constant with a comment. Seed 20261124. |
| `reasoning/code/all_forecast_validate_2026-11-24.py` | re-reads the five published CSVs and checks every structural requirement, including re-deriving all **32** turning-point boundary probabilities from the published Numbers quantiles by linear interpolation. |
| `reasoning/code/all_forecast_trace_2026-11-24.py` | re-derives every cross-deliverable number in §9 from the published CSVs, plus clean one-parameter sensitivity sweeps. |

---

## 2. Shared frame (identical in every CSV that carries the field)

### 2.1 Dates

| field | value | derivation |
|---|---|---|
| `forecast_date` | **2026-11-24** | pipeline runtime contract (a Tuesday) |
| information cutoff | **2026-11-24T01:00Z** | pipeline runtime contract |
| `anchor_date` | **2026-11-20** (**Friday**) | latest date ≤ cutoff on which the DRC series reports either cumulative confirmed metric |
| `horizon_date` +1…+4 | **2026-11-29 · 2026-12-06 · 2026-12-13 · 2026-12-20** | the first four Sundays strictly after `forecast_date` |
| `days_from_anchor` | **9 · 16 · 23 · 30** | 2026-11-20 → each horizon |
| `current_week_ending` | **2026-11-22** | latest Sunday ≤ `forecast_date`; cohort week **2026-11-16 … 11-22** |
| `horizon_week_ending` | = `current_week_ending` + 7k | 11-29 · 12-06 · 12-13 · 12-20, equal to `horizon_date` at the same +k ✓ |

The `+1` block is **2026-11-21 … 2026-11-29**, **nine** days, containing **two Saturdays and
two Sundays**. Because the anchor is a **Friday**, the trailing 7 / 14 / 28 days are exactly
1 / 2 / 4 complete **Sat–Fri** weeks, so every level estimator is still a whole number of
weeks and needs **no day-of-week correction**; the whole weekly frame simply shifts by one
day from last round's Saturday alignment. `PEAK_WE` is re-derived on this alignment (§3.6).

The publication lag is **four days** (anchor 2026-11-20 against a 2026-11-24T01:00Z cutoff),
one more than the usual three. Four-day lags have occurred before (rounds 2026-09-22 and
2026-10-06), so this is noted, not treated as a signal; the three unreported days
2026-11-21…11-23 fall **inside** the `+1` block, whose nine-day DOW exposure already accounts
for them.

Intervals throughout: median plus the central 10% … 90% intervals, `loX`/`hiX` = the
(50 − X/2)th / (50 + X/2)th percentiles, ascending everywhere.

### 2.2 Country and neighbour set

Forecast country: **DRC** only. Spillover neighbour set = DRC's nine land-border neighbours:
**Angola, Burundi, Central African Republic, Republic of the Congo, Rwanda, South Sudan,
Tanzania, Uganda, Zambia**, plus `ANY_NEIGHBOUR`. **Kenya (9 cases), Nigeria (1), France (1),
Germany (2 medevac), Netherlands (1), UK (2), Switzerland (2)** have recorded cases or
evacuations in this outbreak but do **not** border DRC, so they are not in the set; they enter
only as calibration evidence for the export hazard (§6.1) and for `q_i` (§6.3).

### 2.3 Anchors

| country | metric | anchor | source row |
|---|---|---|---|
| DRC | cases | **11,762** | `DRC_numerical_data_daily.csv`, 2026-11-20 |
| DRC | deaths | **5,775** | same row |

(Same row: recovered 3,240; suspects in isolation 2,036.) Both cumulative series are
**strictly monotone with zero violations across all 182 observed rows**. No label repair is
applied.

### 2.4 Scoring the published record — and what changed as a result

**(a) The 2026-11-17 round, scored.** Its `+1` block was 2026-11-15 … 11-22 (8 days) from
anchor 2026-11-14 (11,376 / 5,568). Six of those eight days are now observed
(11-15 … 11-20), and the scaling to the full block is × (block DOW exposure ÷ observed DOW
exposure), using this round's EWMA profile:

| prior `+1` | published median | observed 6 d | DOW exposure seen/full | scaled block | log error | published log-sd | z | inside 90%? |
|---|---|---|---|---|---|---|---|---|
| cases | 520 | **386** | 6.046 / 8.039 | **513.2** | **−0.0131** | 0.190 | **−0.07** | [381, 713] ✓ |
| deaths | 264 | **207** | 6.028 / 7.977 | **273.9** | **+0.0370** | 0.244 | **+0.15** | [176, 393] ✓ |

Under that round's own branch-A rules (L₀ = 460.69 / 241.11, ĝ = 0.98629 / 1.00053) the
realised weekly-equivalents (446.88 and 240.38) classify as **`continued_trend` for BOTH
metrics** (cases c = −0.0304 against a peak bar of −0.1038 and a continued bar of +0.0262;
deaths c = −0.0030 against −0.0895 and +0.0405). That round ranked `continued_trend`
**third** for cases (0.28) and **third** for deaths (0.23). **Two rounds running, the realised
regime has been `continued_trend` and two rounds running it was ranked third.** That is a
systematic point and it is acted on in change (1) below.

**(b) The full calibration record.** `all_forecast_evidence_2026-11-24.py` scores **every**
published round's `+1 new` forecast. This round the **nine pre-2026-09-28-schema rounds are
included for the first time** — they carry the same `median`/`lo90`/`hi90` columns but also
carried **Uganda rows**, which must be filtered out by `country == "DRC"`; without that filter
they silently score Uganda's all-zero rows instead:

| sample | mean log err | RMS log err | **RMS(z)** | 90% coverage |
|---|---|---|---|---|
| **cases, all 16 complete `+1` blocks** | **−0.009** | 0.193 | **0.772** | **15/16** |
| **deaths, all 16** | **−0.010** | 0.206 | **0.745** | **16/16** |
| cases, last 7 rounds | — | — | 0.856 | — |
| cases, last 5 rounds | — | — | 0.417 | — |

**31 of 32** published `+1` intervals have contained the outturn where ~28.8 were expected;
the single exceedance remains 2026-09-29/cases (z = +1.97). The model is essentially
**unbiased** at `+1` on both metrics over the full record.

**Six changes follow, and nothing else changed for its own sake.**

1. **Interval targets become a linear function of `days_from_anchor`, then × 0.97.** The
   `+1` block is nine days this round, not eight, so the `+1` target must grow with it; the
   slope is last round's own (+0.0109/day cases, +0.0115/day deaths). The extra 3% cut is a
   deliberate under-reaction to a point estimate of 0.77: the evidence is weak, under-coverage
   is the costlier error, and the isolation census has just doubled. It also directly
   addresses §2.4(a) — a narrower predictive distribution puts more mass in the narrow
   `continued_trend` band, which is where the last two outturns landed. Targets:
   cases `[0.1852, 0.2592, 0.3333, 0.4073]`, deaths `[0.2323, 0.3106, 0.3888, 0.4671]`.
2. **`LEVEL_W` moved 0.50/0.15/0.13/0.22 → 0.55/0.13/0.12/0.20** on a fourth consecutive
   round of the same backtest ordering (§3.7). It moves `L0_cases` by **−0.07%**.
3. **`W_BLOC` cut 0.20 → 0.12** (§3.5) — a third successive sign-flip in the provincially
   implied national growth.
4. **`DC_TARGET` raised 0.505 → 0.513 and `φ` 0.35 → 0.45** (§3.3), after two rounds of
   deaths landing above the median and a new structural argument for a persistent gap.
5. **Reporting rates: cases 0.610 → 0.615, deaths 0.740 → 0.738, dispersion 0.625 → 0.645**
   (§7), on contact follow-up recovering to 81.6% against Africa CDC's ">80% of cases outside
   contact lists" and ">65% community deaths".
6. **The case delay mixture slowed again and `P_REPORT_SHOCK` raised 0.15 → 0.17** (§8,
   §4.1 step 7), on the isolation census nearly doubling with confirmations flat.

**Retained because they scored well, and re-tested this round:** **α = 0** — the measured ĝ is
never extrapolated (§3.6, and the case for it is *stronger* this round, because ĝ has
steepened); `POSTPEAK_SHRINK = 0.50`; `LEVEL_LOGSD = 0.070`; deaths as `cases × a
mean-reverting reported death-to-case ratio`; the two-sided reporting-shock mixture;
`P_DEATH_REVISION = 0.05` with the 50–320 magnitude band.

**Scoring the other three deliverables.**
*Spillover.* The 2026-11-17 round gave ANY_NEIGHBOUR `imported_case` by 2026-11-22 = 0.128
and Uganda 0.071. **No new confirmed BDBV case in any DRC land-border neighbour** is recorded
in the repo or in sources 9–11: Uganda stays at 20 cumulative with its last new case
2026-06-21 and its outbreak declared over; Kenya's and Nigeria's chains are both closed. A
non-event at p = 0.13 is nearly uninformative, so nothing is revised on it; λ_U nevertheless
falls **mechanically** because 386 more DRC cases accrued with zero events (§6.1).
*Underreporting and late reporting.* **Not directly scoreable** — no onset-dated line list,
serosurvey or capture–recapture study exists. One indirect read: the 2026-11-17 cohort week
(2026-11-09…11-15) was not estimable at issue from the sitrep series (the anchor was
2026-11-14, one day short); its eventual Mon–Sun total is **442**. Across the last four
cohort weeks the sitrep-level daily backfill has read **+6%, −1.4%, +0.2%, n/a** — centred on
zero. That is a check on the *sitrep* delay, not the *onset* delay §8 models, and it is why
the case mixture is slowed on the yield/census evidence and not on any backfill measurement.

---

## 3. Epidemiological read of the data

### 3.1 Data-quality screen (all from `all_forecast_evidence_2026-11-24.py`)

* **Monotonicity: clean.** Zero violations in either cumulative series across all 182 rows.
* **Gaps.** Over the last 90 days exactly one calendar day has no row at all: **2026-11-02
  (Monday)** — unchanged, now three weeks behind. **2026-10-07 and 2026-10-08** still carry
  blank cases/deaths cells. **The last 18 days (11-03 … 11-20) are complete with no blanks.**
  No weekly total used below depends on any of this: every Friday-ending week is a difference
  of two **observed** cumulative values (11-20, 11-13, 11-06, 10-30, 10-23, 10-16, 10-09,
  10-02 are all present).
* **Spikes: none.** No single-day increment in the last 60 days exceeds 3× its trailing-14
  median, for either metric.
* **The suspect-isolation census has nearly doubled, and part of it is an artifact.** Daily
  values 11-12 … 11-20: 1,538 · 1,055 · **1,681 · 1,681** · **1,743 · 1,743** · 1,722 ·
  2,079 · 2,036. Weekly mean **1,125.3 → 1,812.1 (+61%)**, and **+80%** over two weeks from
  1,009.8. Two consecutive pairs of **verbatim repeated values** are a carry-forward artifact
  in the newest rows. The field is treated as **variance and delay, not level** (§3.4).
* **The confirmed series itself is clean and the level is well identified** — m7 446, prev7
  438, m14 442 and the last complete Mon–Sun week 442 lie inside a **1.8%** range.
* **Disagreement with the series: none found.** ECDC reproduces the repo at **six** separate
  data dates (11-08, 11-09, 11-10, 11-11, 11-14, 11-16) and its eight-province breakdown sums
  to the repo's 11-16 row for **both** metrics.

### 3.2 Weekly series

**(a) Anchor-aligned Saturday–Friday weeks — the series the model uses** (non-overlapping,
whole weeks, no DOW correction, newest ends at the anchor):

| w/e (Fri) | cases | deaths | D/C | mean suspects in isolation | confirmations / isolation-day | recoveries | resolutions | death share of resolutions |
|---|---|---|---|---|---|---|---|---|
| 2026-09-25 | 375 | 176 | 0.4693 | 857.1 | 0.0625 | 169 | 345 | 0.510 |
| 2026-10-02 | 453 | 228 | 0.5033 | 822.4 | 0.0787 | 180 | 408 | 0.559 |
| 2026-10-09 | 472 | 235 | 0.4979 | 936.0 | 0.0720 | 125 | 360 | 0.653 |
| 2026-10-16 | 501 | 221 | 0.4411 | 914.0 | 0.0783 | 184 | 405 | 0.546 |
| 2026-10-23 | 461 | 267 | 0.5792 | 1,024.4 | 0.0643 | 124 | 391 | 0.683 |
| 2026-10-30 | 538 | 255 | 0.4740 | 1,016.3 | 0.0756 | 157 | 412 | 0.619 |
| 2026-11-06 | 464 | 244 | 0.5259 | 1,009.8 | 0.0656 | 116 | 360 | 0.678 |
| 2026-11-13 | 438 | 230 | 0.5251 | 1,125.3 | 0.0556 | 150 | 380 | 0.605 |
| **2026-11-20** | **446** | **243** | **0.5448** | **1,812.1** | **0.0352** | **171** | **414** | **0.587** |

Full Friday-ending case series from the peak: 634 (w/e 08-14) · 615 · 487 · 577 · 591 · 501 ·
**375 (trough, 09-25)** · 453 · 472 · 501 · 461 · 538 · 464 · 438 · **446**.
Deaths: 356 · 334 · 256 · 272 · 303 · 239 · **176** · 228 · 235 · 221 · 267 · 255 · 244 ·
230 · **243**.

**(b) Mon–Sun weeks** (comparable with every previous round; the newest complete one ends
2026-11-15): … 486 (10-18) · 508 (10-25) · 472 (11-01) · 458 (11-08) · **442 (11-15)**;
deaths … 221 · 285 · 239 · 228 · **239**.

**Cases: the plateau is bending.** The three weeks 2026-11-01…11-20 total **1,348** against
**1,500** for the three before (2026-10-10…10-30): **−10.1%**, i.e. **0.9650/week**. On the
Mon–Sun alignment the last four complete weeks fall at every step: 508 → 472 → 458 → 442. The
anchor week is **−5.4%** on the eight-week post-trough mean (471.6), **+18.9%** on the 09-25
trough and **−29.7%** on the 08-14 peak. Only the one-week-on-one-week ratio (446/438 = **1.018**) is
above 1.

**Deaths: flat, and holding the elevated ratio.** 244 → 230 → **243**, with the reported D/C
at **0.5448**, the second highest in 15 weeks and the **third consecutive week above 0.52**.

### 3.3 The deaths ratio — the central judgment of the round, and it moves

The AR(1) fitted to the 14 Friday-ending ln(D/C) values gives **β = −0.3249, long run 0.5024,
residual log-sd 0.0728** — statistically **anti-persistent**: from the current 0.5448 it
would predict **0.4893** next week. Three long-run reads cluster tightly: AR(1) **0.5024**,
12-week mean **0.5018**, 12-week ratio-of-sums **0.5008**.

**A fourth, structurally independent read now points DOWN too.** Provincial cumulative CFRs
from source 9 are Ituri **3,738/7,911 = 0.47251**, Nord-Kivu **1,623/2,925 = 0.55487**,
Haut-Uélé **229/532 = 0.43045**, the other five **40/136 = 0.29412**. Weighting by this
round's reconciled incidence shares (§3.5):

&nbsp;&nbsp;0.508562 × 0.47251 + 0.390411 × 0.55487 + 0.078767 × 0.43045 + 0.022260 × 0.29412
= 0.24030 + 0.21663 + 0.03390 + 0.00655 = **0.49738**

That is **lower** than last round's 0.50482, because the high-CFR Nord-Kivu share fell from
46.1% to 39.0%.

**But the empirical side points up, and so does a structural argument the previous rounds
missed.** The last four Friday-weeks average **0.5175**, the last three **0.5319**, and the
ECDC window increment itself has D/C = **307/584 = 0.52569**, with Nord-Kivu's *incremental*
D/C at **145/228 = 0.63596** (consistent with WHO's standing note that Nord-Kivu carries the
highest CFR of this outbreak). More importantly: **deaths lag cases by ~9.3 days ≈ 1.33
weeks**, so in a *declining* epidemic the contemporaneous D/C overstates the lagged ratio by
ĝ^−1.33. At ĝ_cases = 0.97322 that is a **+3.5%** bias:

&nbsp;&nbsp;lag-corrected ratio = 0.53501 × 0.97322^1.329 = 0.53501 × 0.96458 = **0.51606**

**As long as the decline persists, so does the gap.** That is precisely why the target is not
returned to the ~0.500 cluster, and it is the piece of reasoning that was missing when last
round called 0.5373 an excursion and under-forecast deaths.

**Adopted:** `ρ_k = dc_target + (DC_NOW − dc_target)·φ^k` with **DC_NOW = 0.53501** (the
blended level ratio, §3.7), **dc_target ~ N(0.513, 0.032)** and **φ ~ N(0.45, 0.25)** clipped
to [0,1]. Central ρ = **0.52290 / 0.51746 / 0.51501 / 0.51390**. The adopted ρ₁ of 0.5229 sits
**between** the AR(1)'s 0.4893 and pure persistence at 0.5448 — nearer the structural reads
than to persistence, but materially less reverting than last round.

Corroboration from the repo that the rise is a pipeline effect and not a widening death net:
the **death share of resolutions** fell 0.678 → 0.605 → **0.587** over three weeks while
recoveries recovered 116 → 150 → **171** and resolutions 360 → 380 → **414**.

### 3.4 Confirmation yield and the isolation census — the ambiguity is now extreme

The suspect-isolation census **rose 61% in one week** (weekly mean 1,125.3 → 1,812.1) and
**80% in two**, while confirmations moved 438 → 446. Confirmations per isolation-day
therefore fell **0.0556 → 0.0352**, a series low by a wide margin (previous low 0.0534,
previous range 0.053–0.082).

Three readings, and the round does not pretend to choose:

* **(a) the detection net widened.** More suspects investigated per confirmed case means more
  effort per true case — ascertainment *improving*. The recovery of contact follow-up to
  81.6% (source 9) is consistent with this.
* **(b) confirmation throughput is constrained.** A pool growing 61% against flat output means
  mean residence time in the suspect pool rose ~60% — a direct, if crude, read on a
  **lengthening onset→confirmation delay**. This is right-truncation that will backfill, and
  it is why §8 slows the case delay mixture again.
* **(c) the field is partly an artifact.** Two verbatim repeated daily pairs (1,681/1,681 and
  1,743/1,743) in the newest rows are carry-forward, not epidemiology.

**The signal is therefore priced as variance and as delay, never as level**: `P_REPORT_SHOCK`
is raised to 0.17 two-sided, `LEVEL_LOGSD` is held rather than cut, and §8 slows the case
mixture. Last round's direct regression test (ln weekly cases on ln mean isolation census,
lags 0–2 weeks) gave negative slopes with R² ≤ 0.18 and is not re-run here, because the newest
census observation is exactly the one the artifact argument disqualifies.

### 3.5 Bloc composition — refreshed, reconciled to the unit, and cut again anyway

The provincial split is **new this round** and comes from source 9 (with source 7 supplying
the previous window):

| | Ituri | Nord-Kivu | Haut-Uélé | other five | total |
|---|---|---|---|---|---|
| cumulative 2026-11-07 | 7,614 | 2,697 | 486 | 123 | **10,920** = repo ✓ |
| cumulative 2026-11-16 | 7,911 | 2,925 | 532 | 136 | **11,504** = repo ✓ |
| **cases** increment 11-08…11-16 (9 d) | **+297** | **+228** | **+46** | **+13** | **584** = repo ✓ |
| **deaths** increment 11-08…11-16 | **+144** | **+145** | **+16** | **+2** | **307** = repo ✓ |
| previous window 11-02…11-07 (6 d) | +183 | +179 | — | +26 (incl. Haut-Uélé) | **388** = repo ✓ |

Blocs: **I** = Ituri, **N** = Nord-Kivu, **O** = Haut-Uélé + the other five. Each window is
converted to a weekly equivalent with the same DOW profile used everywhere else, and the
growth ratio is raised to the reciprocal of the exposure-weighted separation of the two window
centroids (≈1.07 weeks) — all computed in the script, nothing typed. The measured weekly bloc
ratios are

&nbsp;&nbsp;**Ituri 1.0635 · Nord-Kivu 0.8490 · other 1.4522**

and the fresh composition shares are **Ituri 0.5086 · Nord-Kivu 0.3904 · other 0.1010** (was
0.4716 / 0.4613 / 0.0671). Two things follow.

1. **The two main blocs have stopped moving in lockstep and now move in opposite
   directions** — Ituri **+6.3%/week**, Nord-Kivu **−15.1%/week** — the opposite of last
   round's 0.9268 vs 0.9264. The per-bloc innovation sds are raised (0.085 / 0.105 / 0.170)
   to price the divergence; the regime-shock mixture stays **exactly symmetric**, because
   divergence is not direction.
2. **The mechanism has now flipped sign three rounds running.** Share-weighted, the
   *unshrunk* ratios imply **0.50856×1.0635 + 0.39041×0.8490 + 0.10103×1.4522 = 1.01903**,
   i.e. **+1.9%/week** — against the national series' −2.7%/week read and against the same
   mechanism's **−8.7%/week** last round and **+0.5%/week** the round before. A mechanism
   whose one-week national signal swings ten points between rounds, in both directions, is
   close to uninformative for the national total.

&nbsp;&nbsp;Adopted: `SHRINK_MAIN = 0.20`, `SHRINK_OTHER = 0.10` → **g_Ituri = 1.01269**,
**g_NKivu = 0.96981**, **g_other = 1.04522** (computed in the script from the measured ratios),
AR(1) memory 0.72, and **`W_BLOC` cut 0.20 → 0.12**. The resulting composite is
**national-neutral**: `R_k` = 0.99924 / 0.99912 / 0.99964 / 1.00081, so `R_k^0.12` ≈ 1.000 at
every horizon. §4.6 shows the whole mechanism moves the `+1` median by **0.02%**.

Where the provincial data *do* carry weight is the **composition** — the spillover corridor
weights (§6.2) and the composition-implied D/C (§3.3).

### 3.6 Why α = 0 is retained — and why it matters more this round

`phase_reg` (inside `all_forecast_evidence_2026-11-24.py`) regresses the **realised** forward
per-week log growth on **ln ĝ** at the origin, over daily origins with whole-week aligned
histories:

| k | fitted slope (cases) | R² | n | decline bin (ĝ<0.98) realised/wk | flat bin | growth bin (ĝ>1.02) |
|---|---|---|---|---|---|---|
| 1 | **−0.329** | 0.019 | 128 | **1.0378** | 0.9524 | 1.0746 |
| 2 | −0.195 | 0.018 | 121 | 1.0458 | 0.9491 | 1.0462 |
| 3 | −0.073 | 0.011 | 114 | 1.0198 | 0.9557 | 1.0139 |
| 4 | −0.074 | 0.017 | 107 | 1.0005 | 0.9668 | 1.0139 |

The slope is **negative at every horizon for cases** (and ≈0 for deaths): in this series a
weak growth read has been followed by a **rebound**. The decline bin — which is exactly where
ĝ_cases = 0.9732 now sits — has been followed by **+3.8%/week** at k=1 and **+4.6%** at k=2.
**α = 0 is retained**, and the measured ĝ is used **only** as the reference regime for the
turning points. This matters more than in any previous round, because ĝ has steepened from
−1.4% to −2.7%/week: extrapolating it would have cut the `+4` level by a further 5–6% on the
strength of a relationship the data say runs the *other* way.

What *is* used from the phase is the measured **bias of the adopted level blend over post-peak
origins on the anchor weekday** — how much that blend has over-read the realised week k ahead
since the 2026-08-14 peak week (derived as the argmax of the last 16 Friday-ending weeks;
cases 634, deaths 356; the Friday analogue of the Saturday-aligned 2026-08-15 peak used in
every previous round, and the 16-week window deliberately excludes the Friday week ending
2026-07-24 (808), inflated by the 2026-07-22 bulk reconciliation of +369 in one day):

&nbsp;&nbsp;cases **−0.03666 / −0.06345 / −0.06934 / −0.08609**; deaths −0.04057 / −0.07026 /
−0.07921 / −0.09222.

**Halved** (`POSTPEAK_SHRINK = 0.50`, unchanged and validated by the round's own `+1` score),
because the sample is selected with hindsight on "post-peak". Adopted
**`PP_DRIFT` = −0.01833 / −0.03172 / −0.03467 / −0.04305** (cases drive the shared national
path; deaths inherit it through ρ).

### 3.7 Level estimators, adopted regime ĝ, Rt proxy

**Level.** All four blend members are whole Sat–Fri weeks (the anchor is a Friday):

| estimator | window | cases | deaths | weight |
|---|---|---|---|---|
| `m7` | 2026-11-14…11-20 (1 week) | **446.0** | **243.0** | **0.55** |
| `prev7` | 2026-11-07…11-13 (1 week) | **438.0** | **230.0** | 0.13 |
| `m14` | 2026-11-07…11-20 ÷ 2 | **442.0** | **236.5** | 0.12 |
| `m28` | 2026-10-24…11-20 ÷ 4 | **471.5** | **243.0** | 0.20 |
| `cohort` (cross-check only) | Mon–Fri 11-16…11-20, DOW-scaled | 461.33 | 252.24 | — |
| `monsun` (cross-check only) | Mon–Sun 11-09…11-15 | 442.0 | 239.0 | — |

0.55×446.0 + 0.13×438.0 + 0.12×442.0 + 0.20×471.5 = **L0_cases = 449.58**
0.55×243.0 + 0.13×230.0 + 0.12×236.5 + 0.20×243.0 = **L0_deaths = 240.53**
**DC_NOW = 240.53 / 449.58 = 0.53501**, and `L0_deaths = L0_cases × DC_NOW` by construction.

m7 (446.0), prev7 (438.0), m14 (442.0) and the Mon–Sun cross-check (442.0) lie inside a
**1.8%** range; only m28 (471.5) is higher, and it still carries the 538 week ending 10-30.
`LEVEL_LOGSD` is **held at 0.070** rather than cut, because the isolation-census instability
(§3.1) is a live reason for the level to be less certain than the estimator spread implies.
**The `cohort` cross-check is the one upside flag**: the five days 11-16…11-20 DOW-scale to
**461.3** for cases (+2.6% on L0) and **252.2** for deaths (+4.9%). It is deliberately kept
*out* of the blend because it overlaps `m7` entirely, and a DOW-scaled Mon–Fri window is
noisy; it is recorded in §4.3 as a named upward risk.

**The weight change (0.50/0.15/0.13/0.22 → 0.55/0.13/0.12/0.20), and its evidence.** Backtest
over every daily origin, log error of the realised week k ahead (bias / RMS):

| blend | cases k=1 post-peak | cases k=4 post-peak | deaths k=1 post-peak | deaths k=4 post-peak |
|---|---|---|---|---|
| prior 0.50/0.15/0.13/0.22 | −0.0382 / 0.1258 | −0.0897 / 0.1668 | −0.0436 / 0.1361 | −0.0922 / 0.2266 |
| **0.55/0.13/0.12/0.20** | **−0.0369** / **0.1254** | **−0.0883** / 0.1666 | **−0.0421** / 0.1352 | **−0.0904** / 0.2256 |
| 0.60/0.13/0.10/0.17 | −0.0357 / 0.1255 | −0.0869 / 0.1668 | −0.0407 / 0.1348 | −0.0884 / 0.2252 |
| 0.70/0.10/0.05/0.15 | −0.0335 / **0.1251** | −0.0846 / 0.1667 | −0.0382 / **0.1338** | −0.0855 / **0.2238** |
| **m7 only** | **−0.0245** / 0.1303 | **−0.0746** / 0.1800 | **−0.0277** / 0.1368 | **−0.0723** / 0.2432 |
| m28 only | −0.0575 / 0.1304 | −0.1126 / 0.1763 | −0.0650 / 0.1485 | −0.1238 / 0.2500 |

The ordering is the same for a **fourth consecutive round** — m7-heavier blends have smaller
|bias| at every k for both metrics — but m7-only has the **largest** k=1 RMS, which is why the
move is again small. It is immaterial here: **−0.07% on L0_cases** (449.89 → 449.58).

**Growth.** Seven estimators per metric, each on that metric's own non-overlapping
Friday-ending series:

| estimator | cases | deaths |
|---|---|---|
| 7-on-7 ratio | **1.01826** | **1.05652** |
| 2-week vs previous 2-week | 0.93927 | 0.97360 |
| 3-week vs previous 3-week | 0.96501 | 0.98820 |
| 4-week vs previous 4-week | 0.99987 | 1.00548 |
| post-peak average (from w/e 2026-08-14, 14 weeks) | 0.97519 | 0.97309 |
| log-linear regression, last 4 weekly levels | 0.93986 | 0.97984 |
| log-linear regression, last 6 weekly levels | 0.97509 | 0.99951 |
| **mean — adopted ĝ** | **0.97322** | **0.99660** |

* **Cases: ĝ = 0.97322/week (−2.68%)**, against 0.98629 last round. Daily r = −0.00388.
  **Rt proxy** at a 15.4-day generation interval = 0.97322^(15.4/7) = **0.9420**. **Halving
  time 25.5 weeks.** **Only one of seven estimators is above 1** (was four of seven), and the
  one that is — the single-week ratio 446/438 — is the noisiest.
* **Deaths: ĝ = 0.99660/week (−0.34%) — flat.** **Rt proxy = 0.9925.** Two of seven
  estimators above 1.
* **Alignment robustness.** On the Mon–Sun alignment (complete weeks only, newest ending
  2026-11-15) the same seven estimators give **ĝ_cases = 0.97536** and **ĝ_deaths = 0.98944**.
  Both alignments put both metrics comfortably below the branch cut of 1.00811 — the deaths
  margin is now **1.15%** (was 0.75%), so the branch fragility flagged last round has eased.

---

## 4. Deliverable 3.1 — Numbers

`forecasts/all/numbers/2026-11-24_full.csv` — **16 rows** (2 metrics × 2 types × 4 horizons).

### 4.1 Construction (three passes, 120,000 published paths, seed 20261124)

1. **Level.** `L0_cases = 449.58` from the four whole-week estimators and weights in §3.7.
   Each path draws a shared level factor `LogNormal(0, 0.070)`.
2. **Bloc shares.** `s_Ituri ~ N(0.5086, 0.040)`, `s_other ~ N(0.1010, 0.018)`, Nord-Kivu the
   remainder, renormalised — the refreshed, repo-reconciled composition of §3.5.
3. **Bloc growth.** Attractors 1.01269 / 0.96981 / 1.04522 (derived by shrinking the measured
   1.0635 / 0.8490 / 1.4522 toward 1 at 0.20 / 0.20 / 0.10), AR(1) memory 0.72, per-bloc
   innovation sds 0.085 / 0.105 / 0.170.
4. **Regime shocks**, per bloc, persistent from a uniformly chosen week: **exactly symmetric**
   — up 0.09 / 0.09 / 0.10 against down 0.09 / 0.09 / 0.10 (up mean +0.28, sd 0.14; down mean
   −0.25, sd 0.12).
5. **Blend** toward flat persistence, geometric, `W_BLOC = 0.12`, **times the post-peak phase
   drift `exp(PP_DRIFT_k)`** of §3.6.
6. **Structural model error:** a widening random walk on the national log level, week-k step
   sd = **0.100·√k**. Symmetric in log, hence median-neutral.
7. **Reporting artifacts:** **17%** of blocks get a multiplicative shock — half a backlog
   release (×1.12–1.50), half a reporting gap (×0.68–0.92) — with 45% of the excess borrowed
   back from the next block. **Raised from 15%** on the three named reasons in §3.1/§3.4: the
   census doubling, the carry-forward artifact, and the four-day publication lag against a
   documented funding and payroll disruption (source 12).
8. **Deaths** = the path's reported cases level × the mean-reverting reported death-to-case
   ratio: per path `dc_target ~ N(0.513, 0.032)` and `φ ~ N(0.45, 0.25)` clipped to [0,1],
   with `ρ_k = dc_target + (0.53501 − dc_target)·φ^k`, times `LogNormal(0, 0.055)` per block,
   clipped to [0.25, 0.85].
9. **Observation noise:** a lognormal intensity multiplier (log-sd 0.098 cases / 0.112
   deaths), then Poisson.
10. `cumulative = anchor + cumulative sum of new` **on every path**; quantiles are read off the
    path distribution, never added.
11. **Bulk administrative death revision:** probability **0.05** per block, shift
    **±Uniform(50, 320)**, floored at 0, two-sided. Held: four clean weeks have now accrued,
    but the documented +314 Ituri harmonisation of 2026-10-31 still sets the magnitude.

**Three passes.** *Pass 1* (30,000) measures the model's natural width and sets `widen`, a
median-neutral extra lognormal log-sd: `widen_c` = **0 / 0.0701 / 0.1348 / 0.1808** and, over
and above the widening the cases carry into deaths, `widen_d` = **0 / 0 / 0.0739 / 0.1174**;
60% of the widen *variance* is a path-level draw. **At `+1` both widens are zero, and at `+2`
the deaths widen is zero too** — the model's intrinsic spread already exceeds the targets
there, so the published width is the model's own, the conservative direction.
*Pass 2* (50,000, widening applied) sets `align`, a pure multiplicative shift so the published
median equals the documented central mechanism path: `align_c` = **1.0036 / 1.0034 / 1.0006 /
0.9969**, `align_d` = **1.0035 / 1.0026 / 0.9978 / 0.9955**. Both scalars are computed by the
script from the pilots, not typed in. *Pass 3* (120,000) is published.

**The documented central mechanism path, with arithmetic.**
`R_k = 0.5086·1.01269^k + 0.3904·0.96981^k + 0.1010·1.04522^k` = **0.999237 / 0.999118 /
0.999644 / 1.000813**; blended at `W_BLOC = 0.12`, `R_k^0.12` = 0.999908 / 0.999894 /
0.999957 / 1.000098; times `exp(PP_DRIFT_k)` = 0.981837 / 0.968778 / 0.965923 / 0.957863;
times `L0_cases = 449.58`:

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| combined multiplier | 0.981747 | 0.968675 | 0.965881 | 0.957957 |
| **central weekly-equivalent cases** | **441.37** | **435.50** | **434.24** | **430.68** |
| ρ (reported D/C) | 0.52290 | 0.51746 | 0.51501 | 0.51390 |
| **central weekly-equivalent deaths** | **230.80** | **225.35** | **223.64** | **221.33** |
| DOW exposure ÷ 7 | 1.28468 / 1.27846 | 1 | 1 | 1 |
| **central NEW cases** | **567.0** | **435.5** | **434.2** | **430.7** |
| **central NEW deaths** | **295.1** | **225.4** | **223.6** | **221.3** |

### 4.2 Published medians and the arithmetic behind them

| metric | type | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|
| cases | new | **567** | **434** | **434** | **430** |
| cases | cumulative | **12,329** | **12,773** | **13,219** | **13,665** |
| deaths | new | **295** | **225** | **223** | **220** |
| deaths | cumulative | **6,070** | **6,302** | **6,532** | **6,763** |

* **Weekly-equivalent conversion.** 567 × 7/8.99275 = **441.36**; 295 × 7/8.94925 = **230.75**.
  Against `L0_cases` = 449.58 the case medians are **−1.83% / −3.47% / −3.47% / −4.36%**;
  against `L0_deaths` = 240.53 the death medians are **−4.07% / −6.46% / −7.29% / −8.54%**.
  **A slow decline**, ≈ **−1.3%/week for cases** over four weeks, against a measured current
  regime of −2.68%/week that α = 0 deliberately does not extrapolate.
* `+1` cumulative = 11,762 + 567 = **12,329** ✓; deaths 5,775 + 295 = **6,070** ✓. **The
  identity holds at all 19 quantiles for both metrics by construction** (cases lo90
  11,762 + 413 = 12,175 ✓; hi90 11,762 + 783 = 12,545 ✓; deaths lo90 5,775 + 197 = 5,972 ✓;
  hi90 5,775 + 439 = 6,214 ✓) — enforced in the script and re-verified by the validator.
* Median cumulative at `+4` = **13,665** against 11,762 + (567 + 434 + 434 + 430) = 13,627:
  the median of the sum exceeds the sum of medians by 38 cases = **2.0% of the increment**, as
  it must for a right-skewed, positively-correlated path distribution. Deaths: 6,763 against
  5,775 + 963 = 6,738, **+2.5%**.
* **Sanity check on the `+1` block with no model at all.** The nine days 2026-11-21…11-29
  carry **1.28468** cases-weeks of exposure. "Repeat the trailing week" gives
  446 × 1.28468 = **573.0**; the published median is **567**, **−1.04%** below. For deaths,
  "repeat" gives 243 × 1.27846 = **310.7** against the published **295**, **−5.04%** below.
  **The −5% on deaths is the single most consequential judgment of the round** and it is the
  D/C reversion of §3.3, decomposed as: −1.0% from using the blended L0_deaths (240.53) rather
  than m7 (243), −1.8% from `PP_DRIFT`, −2.3% from ρ₁ = 0.5229 against DC_NOW = 0.53501. If
  the reported D/C simply held at the anchor week's 0.5448, the `+1` median would be
  441.37 × 0.5448 × 1.27846 = **307.4**, i.e. **+4%** above what is published — comfortably
  inside the 90% band [197, 439]. **Last round's equivalent judgment was −6.0% and deaths came
  in +3.7% above the median; this round the haircut is deliberately smaller.**
* **Cumulative robustness.** A flat 449.58/week with no drift at all gives cumulative
  11,762 + 449.58 × (1.28468 + 3) = **13,688** at `+4` against the published **13,665** — a
  0.17% difference. **The cumulative
  case forecast is essentially insensitive to the within-window shape.**
* **Reported death-to-case ratio of the published medians** (weekly-equivalent): `+1` 0.5228,
  `+2` 0.5184, `+3` 0.5138, `+4` 0.5116, against the anchor week's 0.5448, the blended
  0.53501, the 12-week mean 0.5018 and the composition-implied 0.49738 — a monotone, partial
  reversion, by construction. The **cumulative reported CFR** moves from 0.49099 at the anchor
  to **0.49491** at `+4`.

### 4.3 Risks to the central path, named

* **Upward.** The `cohort` cross-check (Mon–Fri 11-16…11-20, DOW-scaled) reads **461.3** for
  cases (+2.6% on L0) and **252.2** for deaths (+4.9%) — the five most recent days are running
  hotter than the week that contains them. The suspect-isolation census grew **61% in a week**
  so the pipeline holds far more unresolved suspects than a week ago. The phase-split
  regression says weak weeks in this series have historically rebounded (+3.8%/wk at k=1 in
  the decline bin, which is where ĝ now sits). Africa CDC reports **>80% of new cases arising
  outside known contact lists**, which means the detection net is finding chains late rather
  than not at all, and late finds land inside the window.
* **Downward.** Fourteen weeks past the peak with a post-peak average of 0.975/week; the
  three-week block is −10.1% on the three before it; six of seven growth estimators are below
  1 on both alignments; Nord-Kivu, 39% of incidence, is falling at −15%/week; WHO's
  Director-General said on 2026-11-15 that transmission is slowing in several early epicentres.
* **Ambiguous in sign.** Everything that degrades access degrades *both* transmission control
  and case ascertainment: it pushes true incidence up and reported incidence down. The funding
  shortfall and unpaid health workers (source 12) are the clearest current example. Priced as
  variance (bloc log-sds 0.085–0.170, the 17% two-sided reporting-shock mixture), never as a
  signed effect.
* **Specific to deaths.** (i) φ — whether the three-week run at 0.52–0.54 is a level shift or
  the lag artifact of §3.3; the composition-implied 0.49738 is the strongest argument for
  reversion, but it rests on cumulative provincial CFRs, which are backward-looking, while the
  *incremental* provincial D/C (0.52569) points the other way. (ii) Whether another **bulk
  register revision** lands inside the window — `P_DEATH_REVISION = 0.05`, observed magnitude
  314 records.

### 4.4 Interval width, and why it grows the way it does

Implied predictive log-sd of weekly-equivalent `new` (90% range ÷ 3.28971, log scale),
measured on the published ensemble, with the calibration target in brackets:

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases | **0.1945** (0.1852) | **0.2583** (0.2592) | **0.3335** (0.3333) | **0.4100** (0.4073) |
| deaths | **0.2437** (0.2323) | **0.3118** (0.3106) | **0.3901** (0.3888) | **0.4689** (0.4671) |

The targets are a **linear function of `days_from_anchor`** — last round's slope, last round's
intercept, evaluated at 9/16/23/30 instead of 8/15/22/29 — times **0.97** (§2.4b). They grow
**linearly in time**, not as √horizon, because forecast calibration degrades roughly linearly
and because the structural uncertainty here is about *which regime the curve is in* — a
question that does not resolve by averaging. At `+1` (both metrics) and `+2` (deaths) the
model's intrinsic spread already exceeds the target and the larger intrinsic width is
published.

The `+4` 90% interval for new cases is **[218, 840]** around 430, a factor of **3.85**
(unchanged from last round); for deaths **[99, 463]** around 220, a factor of **4.68** (last
round 4.73). The deaths band stays the wider of the two and visibly fat-tailed on both sides,
because of the bulk-revision mixture. **Cumulative intervals widen far less in relative terms**
because the anchor dominates: the `+4` cumulative 90% range is **13,116–14,488** for cases
(−4.0% / +6.0% around 13,665) and **6,439–7,242** for deaths (−4.8% / +7.1% around 6,763).

### 4.5 Ascertainment and intervention assumptions

**These are forecasts of *reported confirmed* counts, and ascertainment is assumed stable in
expectation over 2026-11-21 … 12-20**, with deliberately two-sided uncertainty around that.
The evidence this round is genuinely mixed and nets to roughly zero: contact follow-up
**recovered** 69.8% → 81.6% (source 9), which points up; Africa CDC's **>80% of cases outside
contact lists** and the funding/payroll disruption (source 12) point down; the isolation
census doubled, which is ambiguous between a wider net and a longer queue (§3.4). Imposing a
signed drift on any of this would be over-reading. The two directions are priced against each
other through the **17% two-sided** reporting-shock mixture; **no net trend is imposed**. The
consequence for interpretation is stated plainly in §9.2.

The one place ascertainment is *not* assumed flat is the reported D/C ratio, where the model
carries a state in which the death net has permanently widened (step 8) — and §7 keeps the
death reporting rate above the case rate accordingly, which is what makes the reported
death-to-case relationship consistent with the two metrics having different ascertainment.

**Intervention effects assessed, not assumed.**
*Pharmaceutical — assessed as present but immaterial inside the window.* There is no licensed
vaccine or specific treatment for Bundibugyo virus (sources 9, 12, 17). Source 12 records that
**WHO has approved trials of two vaccine candidates with results expected in early 2027**; the
ring-design platform trial began enrolling in Bunia in late October (in-repo record, source 7)
and is, by `+4`, about eight weeks into enrolment. Any population-level effect on *reported*
counts must pass through an enrolment ramp, an immunity lag, the incubation period and an
~15-day onset-to-report delay before it could touch the curve, against ~440 confirmed cases a
week nationally. **Median effect on all 16 published numbers: zero.** It is one reason the
lower tail is left generous rather than trimmed. *(No operational, clinical or protocol detail
is used or needed for this assessment, and none was sought.)*
*Non-pharmaceutical — yes, and mostly at the border.* The substantive measures on record are
DRC's own exit measures (Bunia commercial flights suspended since 2026-06-06; a 21-day
international-travel restriction on anyone who has been in an affected province), Uganda's
entry screening and temporary travel bans (ECDC 2026-11-09), and the African health ministers'
2026-10-30 decision to **keep borders open** while strengthening cross-border surveillance
(source 13). These affect §6, not §4; the DRC exit measures have been in force throughout the
window that sets λ_U, so they are already embedded in the observed zero-event record rather
than applied again. Inside DRC, movement restrictions also *reduce case-finding*, a second
reason not to treat them as an unambiguous downward force on reported counts.

### 4.6 Sensitivity of the central path to the two mechanism choices

From `all_forecast_trace_2026-11-24.py` (mechanism arithmetic only, so it isolates the choice):

| variant | weekly-equivalent cases +1…+4 | `+1` NEW |
|---|---|---|
| **adopted** (fresh composition, `W_BLOC = 0.12`) | 441.4 / 435.5 / 434.2 / 430.7 | **567.0** |
| `W_BLOC = 0` (no provincial mechanism at all) | 441.4 / 435.5 / 434.3 / 430.6 | 567.1 |
| `W_BLOC = 0.20` | 441.3 / 435.5 / 434.2 / 430.7 | 567.0 |
| `W_BLOC = 0.35` | 441.3 / 435.4 / 434.2 / 430.8 | 566.9 |
| `POSTPEAK_SHRINK` 0 / 0.25 / **0.50** / 0.75 / 1.0 | 449.5 / 445.4 / **441.4** / 437.3 / 433.4 at +1 | 577.5 … 556.7 |
| `L0` = m7 446 / monsun 442 / m28 471.5 / cohort 461.3 | 437.9 / 433.9 / 462.9 / 452.9 at +1 | 562.5 … 594.7 |

**The web-sourced composition is immaterial this round: the full span from `W_BLOC` = 0 to
0.35 moves the `+1` median by 0.04% and the `+4` weekly level by 0.05%.** That is a stronger
statement than last round's ±0.8%, and it is the honest consequence of a composite that came
out national-neutral. `POSTPEAK_SHRINK` is the larger lever (3.7% across its full span at +1),
and the level itself is larger still (the estimator span is 6.5%). Both are small against a
`+1` predictive log-sd of 0.195: **the level, not the drift, is what this forecast is about.**

The deaths-side equivalent, holding the central case path fixed:

| `dc_target` / `φ` | ρ at +1…+4 | weekly deaths +1…+4 | `+1` NEW |
|---|---|---|---|
| 0.505 / 0.35 (last round) | 0.5155 / 0.5087 / 0.5063 / 0.5054 | 227.5 / 221.5 / 219.9 / 217.7 | 290.9 |
| 0.510 / 0.40 | 0.5200 / 0.5140 / 0.5116 / 0.5106 | 229.5 / 223.8 / 222.2 / 219.9 | 293.4 |
| **0.513 / 0.45 (adopted)** | **0.5229 / 0.5175 / 0.5150 / 0.5139** | **230.8 / 225.3 / 223.6 / 221.3** | **295.1** |
| 0.520 / 0.50 | 0.5275 / 0.5238 / 0.5219 / 0.5209 | 232.8 / 228.1 / 226.6 / 224.4 | 297.7 |
| no reversion at all (ρ ≡ 0.53501) | 0.5350 × 4 | 236.1 / 233.0 / 232.3 / 230.4 | 301.9 |

The entire span from last round's parameters to no reversion at all is **+3.8%** on the `+1`
death median — well inside the published 90% band, which is the right scale for a judgment
this uncertain.

---

## 5. Deliverable 3.2 — Turning points

`forecasts/all/turning_points/2026-11-24_full.csv` — **40 rows** (2 metrics × 5 events × 4
horizons).

### 5.1 Current dynamics of *new* reported counts (each metric from its own series)

* **New confirmed cases — a plateau that is now bending.** Anchor-aligned Friday-ending weekly
  levels 634 (peak, w/e 08-14) → 615 → 487 → 577 → 591 → 501 → **375 (trough, 09-25)** → 453 →
  472 → 501 → 461 → 538 → 464 → 438 → **446**. The three weeks 11-01…11-20 are **−10.1%** on
  the three before them. Seven growth estimators average **ĝ = 0.97322/week (−2.68%)**, with
  only one above 1; daily r = −0.00388 (−0.388%/day); **Rt proxy 0.9420** at a 15.4-day generation
  interval; halving time **25.5 weeks**. On the Mon–Sun alignment ĝ = 0.97536, and that series
  falls at each of its last three steps: 508 → 472 → 458 → 442. **Read: a slow but now reasonably
  clear decline.**
* **New confirmed deaths — flat.** Weekly levels 356 (peak) → 334 → 256 → 272 → 303 → 239 →
  **176 (trough)** → 228 → 235 → 221 → 267 → 255 → 244 → 230 → **243**. The seven-on-seven
  ratio is **1.0565** and the four-week-on-four-week ratio **1.0055**, against a post-peak
  average of 0.9731 and a 4-week regression of 0.9798. Seven estimators average
  **ĝ = 0.99660/week (−0.34%)**; **Rt proxy 0.9925**. On the Mon–Sun alignment ĝ = 0.98944.
  **Read: flat, held up by a reported D/C running at 0.52–0.54 for three straight weeks
  against a composition-implied 0.49738 (§3.3), not by a rising case curve.**

### 5.2 Operationalisation

For each path and horizon k: `W_k = new_k × 7 / dowsum_k` (the weekly-equivalent level — **not**
the identity at `+1`, where the divisor is 8.99275 for cases and 8.94925 for deaths),
`c_k = ln(W_k / L₀)` the **net endpoint** change against the adopted current level, and
`m_k = k · ln ĝ` the current-regime projection. Constants, unchanged from every previous round:
`P = ln 1.075 = 0.072321` (the "net near-zero change" half-width), `b = 0.090`/week (the margin
that makes a rate "materially different"), `u = 0.040` (the fixed tolerance on the other side
of the current regime). Reference levels: **L₀_cases = 449.58** and **L₀_deaths = 240.53**
(§3.7).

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
`ln ĝ ≤ (P − u)/4 = 0.008080`, i.e. **ĝ ≤ 1.00811**. With **ĝ_cases = 0.97322** and
**ĝ_deaths = 0.99660**, both metrics take **branch A** with margins of 3.6% and **1.15%**, and
both alignments agree. The deaths branch fragility flagged last round (0.75%) has **eased**.

**Thresholds, expressed directly as counts on the published `new` scale** (so they can be read
straight off the Numbers CSV, including the 9-day `+1` block):

| metric | | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|
| cases | `peak_decline` if new < | **513.7** | **355.7** | **316.4** | **281.4** |
| cases | `continued_trend` / `plateau` boundary | **585.0** | **443.2** | **431.3** | **419.8** |
| cases | `plateau` / `reacceleration` boundary | **620.9** | **483.3** | **483.3** | **483.3** |
| deaths | `peak_decline` if new < | **280.1** | **199.5** | **181.8** | **165.5** |
| deaths | `continued_trend` / `plateau` boundary | **319.0** | **248.6** | **247.8** | **247.0** |
| deaths | `plateau` / `reacceleration` boundary | **330.6** | **258.6** | **258.6** | **258.6** |

### 5.3 Published probabilities, and how each follows from the Numbers distribution

Every probability is the **weight of Numbers paths falling in that regime** — the same 120,000
paths, classified one by one. No path is classified from the median.

| metric | horizon | continued_trend | any_substantial_change | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|
| cases | +1 | 0.28 | **0.72** | 0.12 | 0.29 | **0.31** |
| cases | +2 | 0.32 | 0.68 | 0.13 | 0.22 | **0.33** |
| cases | +3 | 0.32 | 0.68 | 0.13 | 0.17 | **0.38** |
| cases | +4 | 0.33 | 0.67 | 0.14 | 0.15 | **0.38** |
| deaths | +1 | 0.23 | **0.77** | 0.06 | **0.40** | 0.31 |
| deaths | +2 | 0.30 | 0.70 | 0.05 | **0.33** | 0.32 |
| deaths | +3 | 0.32 | 0.68 | 0.04 | 0.29 | **0.35** |
| deaths | +4 | 0.33 | 0.67 | 0.04 | 0.27 | **0.36** |

*(Values are path fractions rounded to 2 dp, with the largest regime absorbing the ≤0.01
rounding residual so the four sum to exactly 1 and `any_substantial_change` = plateau +
peak_decline + reacceleration exactly.)*

**Worked trace for cases at `+1`, readable straight off the Numbers CSV.** L₀ = 449.58,
exposure factor 1.28468, ĝ = 0.97322 so `m₁ = −0.027147`; branch A.
* `peak_decline` needs `c₁ ≤ m₁ − b = −0.117147`, i.e. W₁ ≤ 449.58 × 0.889453 = 399.88,
  i.e. **new₁ ≤ 513.7**. The CSV has lo50 = 501 (25th pct) and lo40 = 515 (30th), so
  F(513.7) ≈ 0.250 + 0.05 × (513.7 − 501)/(515 − 501) = **0.295** → published **0.29** ✓.
* `continued_trend`'s upper bar is `c₁ = min(m₁ + u, P) = +0.012853`, W₁ = 455.40,
  **new₁ = 585.0**. The CSV has hi10 = 580 (55th) and hi20 = 593 (60th), so
  F ≈ 0.550 + 0.05 × (585.0 − 580)/(593 − 580) = **0.569**, and continued ≈ 0.569 − 0.295 =
  **0.274** → published **0.28** ✓ (the ensemble's own path fraction is 0.278).
* `plateau`'s upper bar is `c₁ = P = 0.072321`, W₁ = 483.30, **new₁ = 620.9**. The CSV has
  hi30 = 608 (65th) and hi40 = 624 (70th), so
  F ≈ 0.650 + 0.05 × (620.9 − 608)/(624 − 608) = **0.690**, and plateau ≈ 0.690 − 0.569 =
  **0.121** → published **0.12** ✓.
* `reacceleration` = 1 − 0.690 = **0.310** → published **0.31** ✓.

**Worked trace for deaths at `+1`.** L₀ = 240.53, exposure factor 1.27846, ĝ = 0.99660 so
`m₁ = −0.003401`; branch A.
* `peak_decline` needs `c₁ ≤ −0.093401`, W₁ ≤ 219.08, **new₁ ≤ 280.1**. The CSV has lo20 = 280
  (40th pct) and lo10 = 287 (45th), so F(280.1) ≈ **0.401** → published **0.40** ✓.
* `continued_trend`'s upper bar is `c₁ = +0.036599`, W₁ = 249.50, **new₁ = 319.0**; the CSV has
  hi30 = 322 (65th) and hi20 = 312 (60th), so F ≈ 0.635, and continued ≈ 0.635 − 0.401 =
  **0.234** → published **0.23** ✓.
* `plateau`'s upper bar is `c₁ = P`, W₁ = 258.57, **new₁ = 330.6**; the CSV has hi40 = 332
  (70th) and hi30 = 322 (65th), so F ≈ 0.693, and plateau ≈ 0.693 − 0.635 = **0.058** →
  published **0.06** ✓.
* `reacceleration` = 1 − 0.693 = **0.307** → published **0.31** ✓.

`all_forecast_validate_2026-11-24.py` re-derives **all 32** of these boundary probabilities
from the published Numbers quantiles by linear interpolation and requires each within 0.05 of
the published value; **all 32 pass, largest gap 0.011**.

### 5.4 Why the shape is what it is, and what is fragile about it

* **Cases: `peak_decline` falls sharply and `continued_trend` rises, because ĝ steepened.**
  With ĝ_cases now 0.97322, the `peak_decline` bar compounds at `ĝ·e^{−0.090}` ≈ **−11.3%/week**
  and reaches **281** new cases a week at `+4` — a level the series has not seen since early
  June. Its probability therefore falls 0.29 → 0.15 across the horizons (last round
  0.33 → 0.19). Meanwhile `continued_trend` — which now *means* "keeps falling at about
  −2.7%/week" — carries 0.28–0.33, and `plateau` rises to 0.12–0.14 (last round 0.08–0.09),
  because a flat outturn is now a *departure* from the current regime rather than the regime
  itself. **This is the main structural change in the table and it is driven entirely by ĝ.**
* **`reacceleration` is modal from `+2` on for cases, and that is a property of the rule, not
  a claim that a rebound is more likely than a fall**: under branch A `reacceleration` is a
  **fixed absolute bar** (the path ends more than 7.5% above the current level: 483.3 new cases
  or 258.6 new deaths per week at every horizon from `+2`) while `peak_decline` must beat a bar
  that compounds. A fixed bar catches a growing share of an ever-wider distribution.
* **Deaths: `peak_decline` is modal at `+1` (0.40) and stays second throughout.** The reason is
  arithmetic and traceable: ĝ_deaths ≈ 1, so the decline bar is a flat −8.9% against
  L₀ = 240.53, i.e. **219.1 deaths/week — just below the 11-13 week's 230** — while the central
  path is 230.8. So "peak_decline at `+1`" means precisely *"deaths fall back below the level
  of three weeks ago"*, and the model puts 40% on that.
* **What is fragile.** (i) The regimes are defined on the **reported** series, so the reporting
  artifacts of §3.1 and §3.4 can change them: a backlog release inside a horizon block pushes
  paths into `reacceleration`, a publication gap into `peak_decline`. With the isolation census
  doubled and `P_REPORT_SHOCK` at 0.17, this is a bigger share of `any_substantial_change` than
  usual — which is why it sits at 0.67–0.77 everywhere. (ii) ĝ_cases is itself the thing that
  moved most this round (0.986 → 0.973); one strong week would push it back toward 0.99 and
  shift mass from `plateau`/`continued_trend` back into `peak_decline`.
* **Against the last two realisations** (§2.4a): the realised `+1` regimes were
  `continued_trend` for both metrics in each of the last two rounds, and each round ranked it
  third. This round's narrowing (×0.97, §2.4b-1) and the steepened ĝ both move mass **into**
  `continued_trend` — it rises from 0.28 to 0.32–0.33 by `+4` for cases. The tables remain
  deliberately unsharp: the largest single probability is 0.40.

---

## 6. Deliverable 3.3 — Spillover

`forecasts/all/spread/2026-11-24_full.csv` — **80 rows** (9 neighbours + ANY_NEIGHBOUR × 2
events × 4 horizons).

### 6.1 Hazard model

Importations into neighbour *i* follow an inhomogeneous Poisson process whose intensity is
driven by **the same DRC reported-incidence paths used in Numbers**:

&nbsp;&nbsp;&nbsp;&nbsp;`Λ_imp,i(k) = λ_U · ξ · w_i · posture_i · X_k`, where `X_k` is that
path's cumulative new confirmed DRC cases through horizon k.

* `λ_U` = confirmed-importation hazard **per reported DRC case** on the Uganda corridor, the
  reference, re-estimated mechanically from the repo. Uganda recorded new confirmed cases on
  **9 distinct report days** over the first **1,048** DRC confirmed cases (to 2026-06-21,
  Uganda's last new case) and **zero** over the following **10,714** (to the anchor 11,762).
  The early regime — no border screening, outbreak not yet characterised — is down-weighted
  (×0.03) rather than discarded. Two corridor transits that produced **no confirmed Uganda
  case** are each counted as **half an event**: the Kenya index case, which travelled from DRC
  **via Uganda**, and the Nigeria case of 2026-10-20, a traveller **from Uganda**.
  `λ_U ~ Gamma(a, rate b)` with `a = 0.5 + 0.03×9 + 0.5 + 0.5 = 1.77` and
  `b = 10,714 + 0.03×1,048 = 10,745.44`, mean **1.64721 × 10⁻⁴ per reported DRC case** —
  **−3.6% on last round's 1.70859 × 10⁻⁴**, entirely from 386 more DRC cases accruing with
  zero events.
  **Sensitivity on Uganda's `+4` imported probability** (`all_forecast_trace_2026-11-24.py`,
  clean one-parameter sweeps against the published `+4` exposure of 1,903 median cumulative new
  cases, before the mean-preserving ξ mixture): dropping **either** transit half-event →
  **0.174**; dropping **both** → **0.109**; `early_discount` 0 → **0.203**, 0.10 → **0.302**;
  `posture_Uganda` 0.70 → **0.197**, 0.85 → **0.234**, 1.00 → **0.269**. The adopted triple
  gives 0.234 at the mean rate, and the ensemble's published **0.216** is lower because
  `1 − e^{−Λ}` is concave and ξ is mean-preserving.
* `ξ ~ LogNormal(−½·0.35², 0.35)`, mean-preserving — a **shared** export-intensity factor.
* `posture_i` — a forward multiplier for the border measures on record: **Uganda 0.85**
  (held), **South Sudan 1.08** (raised from 1.05), **Rwanda 1.05**, all others 1.00. Uganda is
  held because ECDC's 2026-11-09 update records that it "maintains entry screening and
  temporary travel bans to and from DRC", and the African health ministers' decision to keep
  borders open (source 13) **pre-dates** that statement, so it does not override it; the
  2026-11-19 update's silence on travel measures is absence of evidence, not evidence of
  removal. Uganda's crossing *volume* falls while *detection* of whoever does cross rises, so
  the net effect on "≥1 officially confirmed case reported in Uganda" is a moderate cut, not an
  elimination. South Sudan is raised on the documented Kampala DRC–Uganda–South Sudan
  cross-border surveillance meeting and IOM support at points of entry along those corridors
  (source 14, date unconfirmed, used qualitatively) — a screening programme makes an
  importation *more* likely to become a *confirmed reported case*, which is what the event is.
  DRC's own exit measures have been in force throughout the window that sets λ_U, so they are
  embedded in the zero-event record rather than applied twice.

**Dependence assumption for ANY_NEIGHBOUR, stated and justified.** Neighbours are
*conditionally independent given* (a) the shared DRC reported-incidence path drawn from the
Numbers ensemble and (b) the shared export-intensity factor ξ. Both are genuine common drivers
— one national epidemic, one national export environment — so the marginals are **positively
dependent**, and ANY is read directly off the joint simulation (the fraction of paths on which
at least one neighbour records the event), never from a product formula. After rounding, ANY is
clamped into `[max_i p_i, min(1, Σ_i p_i)]` of the published per-neighbour values so the stated
bound holds on the file exactly as written; **the clamp was not binding at any horizon for
either event** (raw ANY imported 0.136 / 0.224 / 0.296 / 0.357 against bounds [0.074, 0.149] /
[0.125, 0.259] / [0.172, 0.364] / [0.216, 0.462]).

### 6.2 Corridor weights, and how the DRC trajectory near each border enters

Each `w_i` combines (1) the share of **currently active** DRC transmission in provinces adjacent
to *i*, (2) movement-corridor intensity, and (3) the neighbour's ability to detect and
officially confirm a case. The incidence shares that set them are the **refreshed** ones of
§3.5 (**Ituri 50.9% · Nord-Kivu 39.0% · Haut-Uélé 7.9% · other five 2.2%**).

| neighbour | adjacent DRC provinces (share of *current* incidence) | corridor | `w_i` | `posture` | `q_i` | imported by +4 |
|---|---|---|---|---|---|---|
| **Uganda** | Ituri (50.9%) **and** Nord-Kivu (39.0%) — **89.9% of the entire active epidemic**; the Kasindi–Mpondwe axis carried the Kenya case out of DRC | 7 PoEs, ~4,357 mean daily passengers (repo, pre-restriction), now restricted to screened essential travellers | **1.000** | **0.85** | 0.22 | **0.216** |
| **South Sudan** | Ituri's Aru/Aba northern tip; Haut-Uélé (532 cumulative, **7.9%** of the window's incidence, 8 of 13 health zones) including Dungu on the border | substantial informal and displacement movement; Kampala tripartite surveillance initiative; IOM PoE support | **0.285** ↑ | **1.08** ↑ | 0.55 | 0.090 |
| **Rwanda** | Nord-Kivu (Goma–Rubavu) and Sud-Kivu (3 cases, 1 health zone) | very high volume, but the active Nord-Kivu caseload remains Beni/Butembo/Mandima, ~250–350 km north of Goma, and that bloc is falling at −15%/week | **0.155** ↓ | 1.05 | 0.26 | 0.048 |
| **Central African Republic** | Bas-Uélé (13 cases, 4 of 11 HZ), Nord Ubangi (10, 2 of 11), Sud Ubangi (2, 1 of 16) — all now with confirmed cases | Zongo–Bangui is a major crossing | **0.140** ↑ | 1.00 | 0.55 | 0.045 |
| **Republic of the Congo** | Sud-Ubangi / Nord-Ubangi / Équateur river borders | river crossings; Kinshasa–Brazzaville | **0.060** | 1.00 | 0.47 | 0.019 |
| **Burundi** | Sud-Kivu — Uvira–Gatumba; Sud-Kivu has entered the provincial table | busy crossing, very small adjacent incidence | **0.065** ↑ | 1.00 | 0.45 | 0.019 |
| **Tanzania** | Lake Tanganyika ferries from Sud-Kivu / Tanganyika | low, far from active zones | **0.035** | 1.00 | 0.34 | 0.010 |
| **Zambia** | Haut-Katanga (Kasumbalesa) — no cases | very high trade volume but ~1,500 km from the epidemic | **0.028** | 1.00 | 0.36 | 0.008 |
| **Angola** | Kongo Central / Kwango / Lualaba — no cases | far | **0.022** | 1.00 | 0.38 | 0.007 |

**Four weights moved**, each with a provincial reason given above. Each weight carries a floor
of ~0.02 for long-range internal mobility.

**How §4 and §5 enter each neighbour's number.** The hazard is proportional to the *same*
path's cumulative reported incidence, so the spillover block inherits the Numbers distribution
exactly: the median cumulative DRC reported cases over the four blocks are **567 / 1,011 /
1,457 / 1,903**, which is the Numbers CSV's median cumulative minus the anchor
(12,329 − 11,762 = 567; 12,773 − 11,762 = 1,011; 13,219 − 11,762 = 1,457;
13,665 − 11,762 = 1,903) **to the unit**. **The composition still points at Uganda**, but less
exclusively than before: Ituri and Nord-Kivu together are **89.9%** of the last measured
incidence against 93.3% last round, which is why Uganda's `+4` probability fell 0.221 → 0.216
while South Sudan's rose 0.083 → 0.090. Conversely, the `reacceleration` mass in §5 is exactly
what populates the upper tail: on paths where DRC reaccelerates, four-week exposure exceeds
2,900 and Uganda's conditional importation probability exceeds 0.32.

### 6.3 Local transmission

Local transmission requires an importation, then `Bernoulli(q_i)`, then a full generation: the
secondary case is confirmed at `t_import + Gamma(mean 15.4 d, sd 9.3 d) + Gamma(mean 5 d,
sd 3 d)`. This is computed exactly, not by a first-event approximation:
`Λ_loc,i(k) = λ_U ξ w_i posture_i q_i Σ_j new_j · A_{j,k}`, with `A_{j,k}` the precomputed daily
convolution of the two gammas against block j's day-of-week profile
(A = [[0.0139, 0.1655, 0.4646, 0.7237], [0, 0.0050, 0.1260, 0.4223], [0, 0, 0.0050, 0.1260],
[0, 0, 0, 0.0050]]). This makes `local_transmission ≤ imported_case` true by construction and
puts essentially zero probability inside the `+1` block for every neighbour.

**All `q_i` are unchanged.** Kenya's single importation produced eight further confirmed cases
before being contained, and ECDC's 2026-11-19 update records both the Kenya and Nigeria chains
as closed (all contacts cleared by 2026-11-11). `q_Uganda = 0.22` remains the lowest of any
neighbour (crossings limited to screened essential travellers, transit barred for anyone with
recent DRC travel, 21-day quarantine for returning citizens), and the same measures *raise* the
chance an importation itself is confirmed, which is carried by `posture` on the importation arm
— the two effects pull in opposite directions on the two events, and the file shows it.

### 6.4 Published ANY_NEIGHBOUR and the bounds

| event | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| imported_case | **0.136** | **0.224** | **0.296** | **0.357** |
| local_transmission | **0.000** | **0.001** | **0.004** | **0.011** |

Bound check at `+4` for `imported_case`: `max_i p_i = 0.216` (Uganda) ≤ **0.357** ≤
`Σ_i p_i = 0.216 + 0.090 + 0.048 + 0.045 + 0.019 + 0.019 + 0.010 + 0.008 + 0.007 = 0.462` ✓.
For `local_transmission` at `+4`: 0.007 ≤ **0.011** ≤ 0.011 ✓. All 20 series are non-decreasing
across `+1…+4` and `local ≤ imported` at all 40 cells — checked by the validator on the
rounded, published values.

**Movement from last round.** ANY imported at `+4` **0.358 → 0.357**; Uganda 0.221 → 0.216;
**South Sudan 0.083 → 0.090**; Rwanda 0.053 → 0.048; **CAR 0.040 → 0.045**; Burundi
0.019 → 0.019; RoC 0.020 → 0.019; Tanzania 0.011 → 0.010; Zambia 0.009 → 0.008; Angola
0.007 → 0.007. ANY local at `+4` 0.010 → 0.011. The headline is **the national total barely
moved while risk redistributed away from Uganda and Rwanda toward South Sudan and CAR** — two
multiplicative effects that nearly cancel (λ_U −3.6%, four-week exposure +1.6% from 1,873 to
1,903 median cumulative new cases, because the `+1` block is nine days rather than eight), plus
a genuine provincial redistribution: Nord-Kivu's share of incidence fell seven points while
Haut-Uélé's rose three and the Ubangi/Uélé provinces all registered confirmed cases.

### 6.5 Drivers I could not assess

(i) Crossing volumes for any border other than Uganda's — the repo carries PoE data only for
the seven DRC→Uganda points, and even that figure predates the restriction, so the 0.85 posture
multiplier is a judgment, not a measurement. (ii) Screening *coverage* or alert-system
*performance* in any neighbour — the Uganda dashboard has been static since 2026-07-28 and no
source gives neighbour-side screening metrics. (iii) The current displacement picture — the
repo's IDP matrices predate this outbreak; WHO (source 15) and Africa CDC (sources 12, 13) both
name conflict and displacement as drivers, and this is the gap most likely to make these
numbers too low, particularly for South Sudan. (iv) Whether Uganda's restriction **redirects**
movement to informal routes, including routes toward Rwanda and South Sudan. (v) Whether
enforcement matches announcement anywhere. (vi) The publication date of source 14, which is why
the South Sudan posture move is deliberately small (1.05 → 1.08). (vii) Province-level incidence
*inside* Ituri and Nord-Kivu: the composition is refreshed at province level and now carries
health-zone counts (Ituri 28/36, Nord-Kivu 17/34), but the zone-level distribution — which is
what actually determines border proximity — is not published. If the Nord-Kivu caseload has
moved south toward Goma, Rwanda's weight is too low.

---

## 7. Deliverable 3.4 — Underreporting (present-state nowcast, keyed to 2026-11-20)

`forecasts/all/underreporting/2026-11-24_full.csv` — **6 rows** (3 quantities × 2 metrics).

### 7.1 The quantity

The share of **true** cases (by symptom onset) and **true** deaths (by date of death) occurring
up to 2026-11-20 that is **never** reported as confirmed. Reports that are merely pending are
*not* underreporting — they belong to §8. There are no horizons.

### 7.2 Signals triangulated

| signal | reading | direction |
|---|---|---|
| **Contact-tracing follow-up completeness — REVERSED** | **81.6%** of identified case contacts under follow-up in the affected provinces (source 9, data to 2026-11-16), against **69.8%** ten days earlier (ECDC 2026-11-09), **84%** on 2026-11-03 and **83.4%** on 2026-09-23 (source 15). Last round cut the case rate on the 69.8%; that cut is half taken back. | **UP (both metrics, cases more)** |
| **Share of new cases arising OUTSIDE known contact lists — NEW and quantified** | **more than 80%** (Africa CDC, source 12, 2026-11-15). Following the listed contacts well is not the same as listing the right contacts. A system that finds four cases in five outside its own contact lists depends on care-seeking and community alerts, which is the signature of substantial permanent loss as well as long delay. | **DOWN (cases)**, the main counterweight |
| **Community-death share** | **more than 65%** (source 12), up from **63.7%** (source 16, 2026-10-07…10-20). A larger share of deaths now occurs where confirmation is hardest. | **down (deaths, small)** |
| **Confirmation yield at a new series low with the census doubled** | confirmations per isolation-day **0.0783 → 0.0643 → 0.0756 → 0.0656 → 0.0556 → 0.0352**; census weekly mean 1,009.8 → 1,125.3 → 1,812.1. Ambiguous between a wider net (ascertainment up) and a longer queue (delay up) — §3.4. **Not used to move the level in either direction.** | neutral by construction |
| **Response financing and workforce — NEW** | only **$1.3bn of $2.9bn** pledged released; DRC health workers unpaid for months; "a collective failure" of coordination (source 12). Surveillance and reporting capacity is being paid for by a system under acute financial stress. | down, qualitative |
| **Reported D/C above its composition-implied value** | 0.5448 against a provincially-weighted 0.49738 (§3.3). A reported CFR above what the geography implies is partly the signature of *case* under-ascertainment relative to deaths and partly the declining-epidemic lag artifact. | widens `r_D` vs `r_C` slightly |
| **Death register stable for four weeks; resolution throughput recovered** | no bulk revision since 2026-10-31; recoveries 116 → 150 → 171, resolutions 360 → 380 → 414, death share of resolutions 0.678 → 0.605 → 0.587 — the pipeline is working, not stalling. | up (both), small |
| **Observed vs expected CFR** | reported cumulative CFR 5,775/11,762 = **0.49099** against a BDBV historical band of **0.30–0.50** (sources 17, 19). | pins the *ratio* r_C/r_D, not the level |
| **External calibration of the level** | source 18's reanalysis of the 2007 Uganda BDBV outbreak found that correcting for under-ascertainment moved the CFR from 31% to 25% — a materially incomplete case count even in a 131-case outbreak with a concentrated response. This outbreak is six months old across **eight provinces and 68 of 178 health zones** (source 9). | anchors the level band |
| **Explicit external statement** | ECDC, source 9: "it is likely that the outbreak in DRC is larger than currently reported". WHO, source 15: conflict, insecurity, displacement and limited access hamper surveillance, case finding and contact tracing. | down, qualitative |
| **Suspected cases never tested** | **could not be assessed** — `national_cumulative_suspected_cases` ends 2026-08-04 and `..._under_investigation` ends 2026-07-11. | |
| **Serosurvey / capture–recapture / burial-registry comparison** | **could not be assessed** — none exists in-repo or in any source consulted. | |
| **Province-specific reporting rates** | **could not be assessed** — provincial *cases and deaths* are now available at eight-province resolution, but no provincial denominator of suspected cases, contacts or deaths is published. | |

### 7.3 One distribution, three monotone transforms

The case reporting rate is a logit-normal, `r_C = expit(logit(0.615) + 0.645·z)` with
z ~ N(0,1); the death reporting rate is the **comonotone** transform
`r_D = expit(logit(0.615) + 0.645·z + δ)` with `δ ~ N(0.56742, 0.295)` — the *same* z, so the
two are coupled, and δ carries the evidence that deaths are better ascertained than cases
(δ_median = logit(0.738) − logit(0.615) = 1.03579 − 0.46838 = **0.56742**; the script computes
it from the two medians rather than taking it as a free parameter).
`underreporting_rate = 1 − r` and `underreporting_factor = 1/r` are monotone **decreasing**
transforms of the same draw, so medians map to medians and the interval bounds swap sides.
400,000 draws.

| metric | quantity | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| cases | reporting_rate | 0.356 | 0.508 | **0.615** | 0.712 | 0.822 |
| cases | underreporting_rate | 0.178 | 0.288 | **0.385** | 0.492 | 0.644 |
| cases | underreporting_factor | 1.22 | 1.41 | **1.63** | 1.97 | 2.81 |
| deaths | reporting_rate | 0.467 | 0.636 | **0.738** | 0.820 | 0.901 |
| deaths | underreporting_rate | 0.099 | 0.180 | **0.262** | 0.364 | 0.533 |
| deaths | underreporting_factor | 1.11 | 1.22 | **1.35** | 1.57 | 2.14 |

Transform checks: 1 − 0.822 = 0.178 ✓; 1 − 0.356 = 0.644 ✓; 1/0.822 = 1.217 → 1.22 ✓;
1/0.356 = 2.809 → 2.81 ✓; 1/0.615 = 1.626 → 1.63 ✓; deaths 1 − 0.901 = 0.099 ✓,
1 − 0.467 = 0.533 ✓, 1/0.467 = 2.141 → 2.14 ✓, 1/0.738 = 1.355 → 1.35 ✓. The validator
re-checks all **76** transform pairs against the published 3-dp rates; all pass.

**Internal consistency on the level.** `r_C/r_D = 0.615/0.738 = 0.8333`, so the implied **true**
cumulative CFR is 0.49099 × 0.8333 = **0.4092** — comfortably inside the BDBV historical
0.30–0.50 band (sources 17, 19) and between the 2007 Uganda adjusted figure (0.25–0.31) and the
2012 DRC broad-definition 0.47. Equivalently the medians imply true current flows of
**449.58/0.615 = 731 cases/week** and **240.53/0.738 = 326 deaths/week**, a **flow CFR of
0.4458** — up from 0.4314 last round, which is the direct consequence of the reported D/C
rising to 0.535, and near the top of the band. **Applying the §3.3 lag correction** (deaths lag
cases 1.33 weeks in an epidemic declining at 2.7%/week) gives a lag-corrected reported D/C of
0.51606 and an implied true lagged CFR of **0.4301** — comfortably mid-band. Both numbers are
reported because the gap between them *is* the declining-epidemic artifact, and it is the same
artifact that keeps ρ elevated in §4.

**Movement from the prior, and why it reverses direction again.** Cases **0.610 → 0.615**;
deaths **0.740 → 0.738**; dispersion `R_LOGIT_SD` **0.625 → 0.645**. Last round cut both on
contact follow-up at 69.8%; that reading has itself reversed to 81.6%, so half the cut is taken
back — only half, because Africa CDC's ">80% of cases outside contact lists" and the funding /
payroll disruption are genuinely new negatives. Deaths move the opposite way by a hair because
the community-death share rose above 65%. **The dispersion widens** because the one measurable
ascertainment input has read 84% → 69.8% → 81.6% in two and a half weeks: on either reading —
a noisy metric or a volatile system — the level is less well known than a narrower band claims.

---

## 8. Deliverable 3.5 — Late reporting (cohort week 2026-11-16 … 2026-11-22)

`forecasts/all/future_underreporting/2026-11-24_full.csv` — **18 rows** (9 per metric).

### 8.1 The quantity and the construction

The cohort is cases **by symptom onset** and deaths **by date of death** in
**2026-11-16 … 11-22**, restricted to those that **will eventually be reported as confirmed**
(so the delay CDF integrates to 1; never-reported events live in §7). `current_week_ending` =
**2026-11-22**, two days *after* `anchor_date` = 2026-11-20, because the anchor is a Friday.
Cohort days carry ages 6 … 0 at 2026-11-22, weighted by each metric's own trend (**−0.388%/day**
for cases from ĝ = 0.97322, **−0.049%/day** for deaths from ĝ = 0.99660), giving mean cohort
ages of **3.02 days** (cases) and **3.00 days** (deaths).

Delay distributions are three-component gamma mixtures. The three-component shape and the heavy
slow tail follow the structure source 21 finds empirically for reporting backfill (a fast
reporting-delay component plus a slower date-reassignment component, with rural low-density
regions backfilling more slowly); the right-truncation arithmetic is the standard one of
source 20, evaluating each cohort day's survival function at its age. Source 22 is the reason
the uncertainty is kept wide: nowcasts of this family are documented to fail when reported
incidence changes abruptly, which is exactly the §3.4 ambiguity.

**Cases (onset → confirmed report), mean 14.85 days** (was 13.87):

| weight | mean | sd | what it is |
|---|---|---|---|
| **0.530** | 8.6 d | 4.6 | live case-finding: onset → alert → sample → sitrep. Weight cut 0.555 → 0.530 and mean slowed 8.0 → 8.6 d on three signals: the suspect pool grew **61% in a week and 80% in two** against flat output, so mean residence time rose by roughly the same proportion (§3.4b); the confirmation yield hit **0.0352**, far below the previous series low; and Africa CDC reports **>80% of new cases arise outside known contact lists** — a case not found through contact tracing is found later. |
| **0.335** | 12.6 d | 5.5 | detection at or after death: onset → death (~9.3 d) + ~3 d to confirm and publish. 49.1% of confirmed cases have died and >65% of deaths are community deaths, so ≈ 0.491 × 0.65 = **32%** of confirmed cases are plausibly first detected at or after death; the weight is set just above that because the contact-tracing finding shifts cases from the live arm into this one. |
| **0.135** | 45 d | 30 | retrospective case-finding and reconciliation. Raised 0.120 → 0.135 on the same signals plus ECDC's standing statement that DRC data remain "under continuous review and harmonisation" and the funding/payroll disruption. |

**Deaths (date of death → confirmed-death report), mean 6.25 days** (was 5.98):

| weight | mean | sd | what it is |
|---|---|---|---|
| **0.305** | 2.0 d | 1.3 | death in care of an already-confirmed case. Cut 0.320 → 0.305 because the in-care share has fallen from 36.3% (source 16) to under 35% (source 12). |
| **0.640** | 5.8 d | 3.4 | community death requiring post-mortem confirmation. Raised 0.630 → 0.640 and slowed 5.7 → 5.8 d on the community share rising above 65%. |
| **0.055** | 35 d | 25 | retrospective reconciliation. Raised 0.050 → 0.055 on the funding/payroll disruption; the documented +314 Ituri harmonisation of 2026-10-31 remains the reason this component exists at all. |

**Cross-check against the generic surveillance benchmark** (50% of reports by ~6 days, 90% by
~13): the case mixture reaches 50% at day **10.2** and 90% at day **26.8** (was 9.5 and 24.3);
deaths at **4.0** and **10.9**. Slower than the European reference for cases — the expected
direction for a rural, access-constrained, partly post-mortem detection system, and the
direction source 21 reports for low-density regions.

**Uncertainty:** a shared lognormal factor on all component scales (log-sd 0.22), a
per-component factor (log-sd 0.12), and a Dirichlet (concentration 50) on the mixture weights.
**120,000 scenarios.** On **every scenario** the identities hold exactly — the script records a
maximum absolute error of **1.7 × 10⁻¹⁶**, machine epsilon:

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
| cases | **0.928** | 0.403 | 0.291 | 0.100 | 0.032 | 0.522 | 0.221 | 0.119 | **0.084** |
| deaths | **0.643** | 0.494 | 0.089 | 0.015 | 0.007 | 0.138 | 0.047 | 0.030 | **0.022** |

Median identity check: cases 0.403 + 0.291 + 0.100 + 0.032 + 0.084 = **0.910** against 0.928
(1.8 pp apart); deaths 0.494 + 0.089 + 0.015 + 0.007 + 0.022 = **0.627** against 0.643 (1.6 pp).
Both gaps are the expected difference between medians-of-sums and sums-of-medians and are far
smaller than the quantile spreads (the `+1` case late-report 90% interval alone is 0.226–0.546).

### 8.3 Reading, and the signals that could not be assessed

* **Right-truncation is very large for cases and moderate for deaths.** **92.8%** of the cases
  with onset in the cohort week have not yet been confirmed (up from 91.5% last round, on the
  slowed mixture); **64.3%** of its deaths. The difference is structural: the case cohort's
  clock starts at *symptom onset* and must run through care-seeking, alerting and confirmation,
  whereas the death cohort's clock starts at *death*, by which point ~31% of events belong to
  already-confirmed cases in care and need only to be recorded.
* **Delay shape: fast catch-up with a persistent and now heavier tail.** 40.3% of the case
  cohort's eventual reports arrive in the first following week and a further 29.1% in the
  second; **8.4% arrives after four weeks** (up from 7.4% last round — the retrospective
  component was raised and the live arm slowed).
* **Metric difference, stated explicitly:** deaths backfill about **3.8× faster** than cases at
  `+1` (still_+1 0.138 vs 0.522), and the gap persists at every quantile. It has widened
  slightly from last round's 3.7×, because the case mixture was slowed more than the death one.
* **One indirect validation, and it is neutral.** The sitrep-level daily backfill over the last
  three measurable cohort weeks read **+6%, −1.4%, +0.2%** — centred on zero. Sitrep-level
  backfill is therefore **not** reliably positive at the daily scale, which is a check on the
  *sitrep* delay, not the *onset* delay this deliverable models, and is why the case mixture was
  slowed on the yield/census evidence rather than on any backfill measurement.
* **Could not be assessed:** (i) the *trend* in the delay distribution — no line list with onset
  dates exists, and the confirmation-yield series confounds delay with ascertainment, which is
  precisely the §3.4 ambiguity; (ii) any direct onset-to-report distribution for this outbreak —
  the components are assembled from the published onset-to-death parameter, the in-care/community
  death split and a generic surveillance benchmark; (iii) whether bulk register revisions like
  the +314 are net *additions* of previously-unconfirmed community deaths, in which case the
  death cohort's backfill is lumpier than a smooth gamma mixture can represent — **still the
  single largest unresolved question in this deliverable**; (iv) whether the doubling of the
  isolation census is a widening net, a lengthening queue, or a carry-forward artifact (§3.4) —
  the three have different implications here and the data at this cutoff cannot separate them,
  which is why the slowing applied is proportionally far smaller than the census move; (v)
  province-level delay differences, since provincial case and death counts are now available at
  eight-province resolution but no provincial timeliness measure is.

---

## 9. Cross-deliverable coherence

### 9.1 Numbers ↔ turning points

The regime probabilities are **not** a separate model. The same 120,000 paths that produce the
Numbers quantiles are classified one by one into the four regimes on the weekly-equivalent
endpoint `c_k = ln(W_k/L₀)` (§5.2); no path is classified from the median.
`all_forecast_validate_2026-11-24.py` re-derives **all 32** boundary probabilities from the
**published Numbers quantiles alone**, by linear interpolation of the empirical CDF at the three
regime bars, and requires each within 0.05 of the published turning-point value: **all 32 pass,
largest gap 0.011** (traces in §5.3 for cases and deaths at `+1`). This is the strongest of the
five links — anyone with the Numbers CSV can reconstruct the turning-point CSV to two decimals.

The link is also what carries this round's main dynamic change: because ĝ_cases steepened to
0.97322, the `peak_decline` bar moved down (to 281 new cases/week at `+4`) while the central
path moved down much less (to 431), so `peak_decline` falls to 0.15 at `+4` and the mass goes
into `continued_trend` and `plateau`. **Nothing was adjusted to make that happen; it is the
arithmetic of the same distribution against moved bars.**

### 9.2 Numbers ↔ underreporting

The Numbers forecast **reported confirmed** counts; ascertainment enters them only through
*changes* in reporting over the window. **Stable ascertainment in expectation is assumed**
(§4.5), with two-sided uncertainty through the 17% reporting-shock mixture. The evidence this
round genuinely nets to zero — contact follow-up recovered 69.8% → 81.6% (up), Africa CDC's
">80% of cases outside contact lists" and the funding/payroll disruption (down), the census
doubling (ambiguous) — so no signed drift is imposed.

**The reported death-to-case relationship is consistent with the two metrics having different
ascertainment.** The model forecasts a *reported* D/C of 0.5228 → 0.5116 across the window
(§4.2), partially reverting toward the composition-implied 0.49738 (§3.3). §7's medians say
deaths are better ascertained than cases by `r_C/r_D = 0.8333`. Multiplying: the implied **true**
D/C of the forecast flows is 0.5228 × 0.8333 = **0.4357** at `+1` falling to **0.4264** at `+4`
— inside the BDBV historical 0.30–0.50 band at every horizon, and consistent with the implied
true cumulative CFR of **0.4092**. If instead the two metrics were equally ascertained, the
implied true CFR would be 0.491, at the very top of the band; the gap between `r_C` and `r_D` is
what keeps the forecast's implied epidemiology plausible, and it is carried by the single
parameter δ, estimated from the two medians rather than set freely. Applying the §3.3 lag
correction brings the anchor's implied true CFR to **0.4301**, mid-band.

**Implied true flows:** 449.58/0.615 = **731 true cases/week** and 240.53/0.738 = **326 true
deaths/week** at the anchor. The forecast's `+4` reported level of 430 cases/week corresponds,
under the same ascertainment, to **699 true cases/week** — a 4.4% fall in the true epidemic over
four weeks, which is the same statement as the reported forecast because ascertainment is held
flat. **If ascertainment is in fact improving — which the recovery of contact follow-up to 81.6%
would suggest — then a falling reported curve understates how fast the true epidemic is
falling; if the funding and payroll disruption is degrading it, a falling reported curve is
hiding a flat true one.** §4.3 lists both directions.

### 9.3 Late reporting ↔ underreporting

The two **partition** the missing reports: §7 covers reports that never arrive, §8 the delay
among reports that do. Assuming the cohort week's ascertainment matches §7's, the share of the
cohort's **true** events reported by `+k` is `reporting_rate × (1 − still_unreported_+k)`:

| metric | +1 | +2 | +3 | +4 | ceiling (`r`) |
|---|---|---|---|---|---|
| cases | 0.294 | 0.479 | 0.542 | **0.563** | 0.615 |
| deaths | 0.636 | 0.703 | 0.716 | **0.722** | 0.738 |

**Plausibility check.** By four weeks after the cohort week, **91.6%** of the cases that will
*ever* be confirmed have been (0.563/0.615), and **97.8%** of the deaths (0.722/0.738). Both are
sensible: the remaining 8.4% of the case cohort sits in the 45-day retrospective component and
the remaining 2.2% of deaths in the 35-day one. At `+1` only **29.4%** of the cohort week's true
cases are on the books — which is exactly why the most recent week of the reported series must
never be read as a level, and why every level estimator in §3.7 is a **completed** week. It is
also why the `cohort` cross-check (§3.7), which DOW-scales the five most recent days, is kept
**out** of the blend: those days are the least complete in the series.

### 9.4 Late reporting ↔ numbers

Late reports arriving inside the horizon blocks **are** part of the reported counts in §4 — the
Numbers forecast reported arrivals, not onsets. The consistency requirement is that the backlog
assumed in §8 matches the backlog implicit in §4, and it does, in the following sense. In a flat
epidemic with a stable delay distribution, the reports arriving in any week equal the
eventual-report size of the cohorts feeding it; the model's `+1` reported level of 441.4
weekly-equivalent and §7's `r_C = 0.615` imply a true cohort size of **718/week**, against §7's
directly-estimated **731/week** at the anchor — a **−1.8%** gap, which is exactly the central
path's −1.83% at `+1` (§4.2), because ascertainment is held flat. The two deliverables are describing the same pipeline.

**Reading the recent data in light of §8.** The anchor week's 446 is *not* a count of cases with
onset that week — §8 says only **7.2%** of that cohort has been confirmed. It is the arrivals
from cohorts centred ~15 days earlier. This is why the 61% jump in the suspect-isolation census
is read in §3.4 as a possible *delay* signal rather than a level signal, why §8 slowed the case
mixture, and why §4 holds `P_REPORT_SHOCK` **two-sided** at 0.17 rather than tilting it: a
longer queue moves reports between blocks without changing their total, and the `BORROW = 0.45`
mechanism in §4.1 step 7 is exactly that between-block transfer.

### 9.5 Spillover ↔ the rest

Same anchor (11,762 at 2026-11-20), same hotspot read, same ensemble. The spillover exposure
`X_k` is drawn path-by-path from the **Numbers** ensemble, and its medians (567 / 1,011 / 1,457
/ 1,903) equal the published Numbers median cumulative minus the anchor **to the unit** (§6.2).
The §5 `reacceleration` mass is the same mass that populates the spillover upper tail.

**How the DRC trajectory near each border enters each neighbour's number.** The refreshed
composition (§3.5) puts **89.9%** of current incidence in Ituri and Nord-Kivu — Uganda's two
border provinces — so Uganda carries `w = 1.000` and a `+4` probability of 0.216, more than
twice the next-largest. But the 89.9% is **down from 93.3%**, and the redistribution is exactly
what moves the other numbers: Haut-Uélé's share rose 4.9% → **7.9%** with 8 of 13 health zones
affected, and it contains Dungu on the South Sudan border, so South Sudan's weight rose to 0.285
and its probability to **0.090** — the only neighbour whose probability rose materially.
Nord-Kivu's share fell 46.1% → **39.0%** and that bloc is falling at −15%/week, so Rwanda's fell
0.053 → **0.048** despite Sud-Kivu entering the provincial table. CAR rose 0.040 → **0.045**
because Bas-Uélé, Nord Ubangi and Sud Ubangi now all carry confirmed cases on its border, and
the "other" bloc is the fastest-growing of the three (§3.5). Every remaining neighbour moved by
less than 0.002, because there is no provincial information that distinguishes them.

---

## 10. Self-check summary

| check | result |
|---|---|
| **Headers** | all five match the required schema exactly (validator, string comparison) |
| **Row counts** | numbers **16**, turning points **40**, spillover **80**, underreporting **6**, late reporting **18** ✓ |
| **Shared frame** | `forecast_date` 2026-11-24, `anchor_date` 2026-11-20, `days_from_anchor` 9/16/23/30 and `horizon_date` 11-29/12-06/12-13/12-20 are **identical across every CSV that carries them**; `current_week_ending` 2026-11-22 and `horizon_week_ending` = `horizon_date` at the same +k ✓ |
| **Interval ordering** | ascending at all 19 levels in every row of Numbers, Underreporting and Late reporting ✓ |
| **Numbers** | cumulative ≥ anchor and non-decreasing across horizons at **every quantile**; `+1` cumulative = anchor + `+1` new at **all 19 quantiles** for both metrics; all values non-negative integers ✓ |
| **Turning points** | `continued_trend + any_substantial_change = 1` and `any = plateau + peak_decline + reacceleration` exactly, at all 8 metric×horizon cells; probabilities to 2 dp; **all 32 boundary probabilities re-derived from the published Numbers quantiles, largest gap 0.011**; non-monotone across horizons, as a point-in-time quantity may be ✓ |
| **Spillover** | all 20 series non-decreasing across `+1…+4`; `local ≤ imported` at all 40 cells; `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` at all 8 event×horizon cells; probabilities to 3 dp; neighbour set exactly the nine land-border countries + ANY_NEIGHBOUR ✓ |
| **Underreporting** | **76** monotone-transform checks pass (`1−r` to 3 dp, `1/r` to 2 dp, bounds swapped); `reporting_rate ∈ (0,1]` ✓ |
| **Late reporting** | identities exact on **every** scenario (max abs error 1.7 × 10⁻¹⁶); `still_unreported` non-increasing in k and ≤ `unreported_this_week` at **all 19 quantile levels**; fractions ∈ [0,1] to 3 dp; median identity gaps 0.018 (cases) and 0.016 (deaths), as expected ✓ |
| **Step-4 relationships** | §9.1–§9.5, each with arithmetic ✓ |
| **Traceability** | every published value is produced by `all_forecast_full_2026-11-24.py` from named constants; §4.2, §5.3, §6.4, §7.3 and §8.2 give the arithmetic; `all_forecast_trace_2026-11-24.py` re-derives §9 from the CSVs ✓ |
| **Data discipline** | every **national** current-outbreak count traces to `data/processed/DRC_numerical_data_daily.csv`; the one web-sourced current-outbreak quantity (the provincial split) is cited with URL and date, **reconciles to the repo's national row to the unit for both metrics**, and is shown immaterial to the Numbers (§4.6) ✓ |
| **Safety boundary** | all sources used are population-level surveillance, risk-assessment or forecasting-method material. No laboratory, diagnostic, clinical-treatment, dosing, specimen-handling or other operational biological content was sought, opened, stored or used, and the vaccine assessment in §4.5 is made entirely from publicly stated trial timing and population-scale arithmetic ✓ |

### What a reader should take away

**The plateau is bending.** On the Friday alignment forced by this week's anchor, the three
weeks to 2026-11-20 are **−10.1%** on the three before them, ĝ_cases has steepened from
0.9863 to **0.9732**, and six of seven growth estimators are now below 1 on both alignments.
The central forecast is still a **slow decline of ~1.3%/week** — because α = 0 and the
phase-split regression says decline reads in this series have been followed by rebounds —
reaching **13,665 cumulative cases and 6,763 cumulative deaths by 2026-12-20**, with 90%
intervals of 13,116–14,488 and 6,439–7,242. **Deaths are the open question**: the reported
death-to-case ratio has now run at 0.52–0.54 for three weeks against a freshly computed
composition-implied 0.4974, and last round's "it will revert" call was wrong, so the target
is raised to 0.513 with slower reversion and a new structural reason — in a declining epidemic
the contemporaneous D/C overstates the lagged ratio by ĝ^−1.3, here **+3.5%**. Turning points
shift accordingly: `peak_decline` for cases falls from 0.29 at `+1` to **0.15** at `+4`,
because the steeper ĝ moves the bar down faster than it moves the central path. Spillover risk
is flat in total (**0.357** for at least one neighbour reporting an imported case by
2026-12-20) but **redistributed**: Uganda 0.216 (down), **South Sudan 0.090 (up)** on
Haut-Uélé's rising share and Dungu, **CAR 0.045 (up)** on confirmed cases now in all three
Ubangi/Uélé border provinces, Rwanda 0.048 (down) on Nord-Kivu falling at −15%/week. On
reporting, the honest headline is that the round's two quantified ascertainment signals point
in **opposite** directions — contact follow-up back to **81.6%**, but **more than 80% of new
cases arising outside known contact lists** and the response funded at 45% of pledges — so
roughly **39% of true cases** and **26% of true deaths** are estimated never to be reported as
confirmed, with a deliberately **wider** band than last round.
