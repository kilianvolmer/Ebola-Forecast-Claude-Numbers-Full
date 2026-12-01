# 2026 Bundibugyo virus disease outbreak — DR Congo — complete forecast set

**forecast_date 2026-12-01 · information cutoff 2026-12-01T01:00Z · anchor 2026-11-29
(cases 12,366 / deaths 6,082)**

Five deliverables, one shared frame, one pass:

| deliverable | file | rows |
|---|---|---|
| 3.1 Numbers | `forecasts/all/numbers/2026-12-01_full.csv` | 16 |
| 3.2 Turning points | `forecasts/all/turning_points/2026-12-01_full.csv` | 40 |
| 3.3 Spillover | `forecasts/all/spread/2026-12-01_full.csv` | 80 |
| 3.4 Underreporting | `forecasts/all/underreporting/2026-12-01_full.csv` | 6 |
| 3.5 Late reporting | `forecasts/all/future_underreporting/2026-12-01_full.csv` | 18 |

## 0. Headline

**The anchor is a Sunday, so for the first time the model's weekly alignment is the calendar
Mon–Sun week, every horizon block is exactly seven days, and `current_week_ending` equals
`anchor_date`. On that clean frame the decline called last round has reversed.** The last six
Mon–Sun weeks of reported confirmed cases are 508 · 472 · 458 · **442 (trough)** · 454 ·
**480**; deaths are 285 · 239 · 228 · 239 · 239 · **250**. Two consecutive weekly rises have
taken the seven growth estimators from **ĝ = 0.9732/week last round to ĝ = 1.00491/week
(+0.49%)** for cases and **1.00549 (+0.55%)** for deaths — in both cases three of seven
estimators above 1, against one of seven last round. **Rt proxy 1.011 / 1.012** at a 15.4-day
generation interval.

Last round's `+1` forecast was nevertheless **good**: 604 new confirmed cases against a
published median of 567 (log error **+0.063**, z **+0.33**) and 307 deaths against 295
(**+0.040**, z **+0.16**), both comfortably inside 90%; the published `+1` cumulative medians
of 12,329 and 6,070 landed **0.30%** and **0.20%** below the realised 12,366 and 6,082.

**The central path is essentially flat at about 465 → 454 reported confirmed cases a week**,
taking cumulative cases to **14,234** and cumulative deaths to **7,045** by 2026-12-27 (90%
intervals 13,717–14,995 and 6,741–7,485). The `+1` median of **465** is **−3.1% on the
anchor week's 480** and **−1.4% on the blended level of 471.66**: the model deliberately does
**not** extrapolate the two-week rise, and §3.6 and §4.3 set out exactly why, together with
the risk that this is wrong.

Five things are genuinely new this round, and each changed a parameter:

1. **The growth read flipped sign, and the alignment it rests on is fragile.** On the model's
   own (Mon–Sun) alignment ĝ_cases = 1.00491; on a Sat-ending alignment it is **1.01501**, on
   a Fri-ending one 1.01145, and on a Wed-ending one **0.95490**. The turning-point branch cut
   sits at ĝ = 1.00811, so the adopted alignment takes **branch A** with a margin of only
   **0.32%** while one alternative alignment would take branch B. This is the thinnest branch
   margin on record and it is flagged, not hidden (§5.2).
2. **A refreshed, fully reconciled provincial composition — and it has flipped.** ECDC event
   update **2026-11-26** (data to 2026-11-25). Its **eight** provincial cumulative case figures
   sum to **12,021** and its eight death figures to **5,904** — *exactly* the repo's 2026-11-24
   row for both metrics. **Nord-Kivu is now the largest contributor (49.5% of the window's new
   cases, against 39.0%) and Ituri the second (44.3%, against 50.9%)**; Nord-Kivu's
   weekly-equivalent incidence rose ~21%/week while Ituri's fell ~11%. `W_BLOC` is **held at
   0.12** — the first round in four in which the mechanism agrees in *sign* with the national
   series.
3. **The death-to-case target is held at 0.513 because its two arguments swapped places.** The
   declining-epidemic lag premium that justified 0.513 last round has evaporated (ĝ^−1.33 is
   now **+0.65%**, was +3.5%); but the composition-implied ratio has **risen 0.49738 →
   0.51179**, because high-CFR Nord-Kivu's share of incidence rose ten points. The two moves
   nearly cancel, so nothing is changed (§3.3).
4. **The suspect-isolation pool has cleared.** Weekly mean **1,950.7 → 1,180.0 (−39%)** while
   confirmations *rose* 454 → 480, so confirmations per isolation-day recovered **0.0332 →
   0.0581**. Read as **delay, not level**, exactly as the doubling was last round: the case
   delay mixture is partly sped back up (mean 14.85 → **14.25 d**) and `P_REPORT_SHOCK` is cut
   **0.17 → 0.14**.
5. **Two calibration changes that narrow the intervals, both evidence-driven.** The published
   `+1` interval has contained the outturn in 35 of 36 published metric-rounds where ~32.4
   were expected, with **RMS(z) = 0.73 (cases) and 0.70 (deaths)** over 18 rounds and
   **0.31 / 0.34** over the last five; and the realised `+1` regime has been ranked **third or
   fourth of four in each of the last three rounds**. Both failures say the same thing. So
   `TGT_CAL` is cut 0.97 → **0.93**, a **median-preserving shrink step** is added for horizons
   where the model's intrinsic spread exceeds the target, and — the larger change —
   **observation noise is now derived from the series instead of typed**: the old
   `OBS_LOGSD = 0.098` would have implied week-on-week log changes with sd ≥ 0.139, nearly
   three times what the series shows (§4.1).

---

## 1. Sources

### 1.1 Outbreak data — in-repo (EVERY national current-outbreak count traces to these files)

| # | file | what is taken from it |
|---|---|---|
| 1 | `data/processed/DRC_numerical_data_daily.csv` | the **only** source of DRC national confirmed case and death counts. 191 rows, 2026-05-14 … **2026-11-29**. Anchor row 2026-11-29: cases **12,366**, deaths **6,082**, recovered **3,421**, suspects in isolation **1,194**. Every weekly level, growth estimator and ratio below is computed from this file. |
| 2 | `data/processed/DRC_numerical_data_daily_metadata.json` | provenance: the mirrored GitHub series `INRB-UMIE/BDBV2026-Data` (`insp_sitrep__national_cumulative_*__daily.csv`) ends **2026-11-29 at 12,366 / 6,082 / 3,421 / 1,194**, identical to the combined file. Publication lag **two days**, the shortest in five rounds. |
| 3 | `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda's May–July 2026 cases in this outbreak: cumulative **20**, **9** report-days carrying a new confirmed case, last new case **2026-06-21** (DRC at 1,048 confirmed cases that day). Drives λ_U in §6.1. |
| 4 | `data/processed/uganda/numerical_data_uganda_numerical_values.csv` + metadata | Uganda dashboard, **static since 2026-07-28** (20 cumulative, 2 deaths, 15 imported / 5 local, 2,105 inbound / 1,714 outbound travellers, 5,465 screened). Corridor-volume order of magnitude only. |
| 5 | `data/processed/README_bdbv2026_mobility_data.md` | the seven DRC→Uganda points of entry and their pre-restriction passenger volumes (~4,357 mean daily); the only in-repo corridor measurement, and only for Uganda. |
| 6 | `data/processed/outdated_INSP_reports.csv` | the record of superseded sitreps; confirms no superseding event touches the last four weeks. |
| 7 | `reasoning/2026-11-24_all-forecast-full.md` | the previous round (a **prior**, scored in §2.4, not copied). Also the in-repo record of the **2026-11-08…11-16 provincial increments** (Ituri +297, Nord-Kivu +228, other +59 = 584) used as the denominator of this round's bloc ratios, and of the carried epidemiological parameters (onset-to-death ≈ 9.3 d; generation interval 15.4 d sd 9.3; secondary-case confirmation 5 d sd 3). |
| 8 | `forecasts/all/{numbers,turning_points,spread,underreporting,future_underreporting}/*_full.csv` | **all 18 previously published rounds**, scored against what the series has since recorded (§2.4). |

### 1.2 Web sources (accessed 2026-12-01; every one published at or before the cutoff)

All are population-level surveillance, risk-assessment or forecasting-method material. No
operational biological, laboratory, clinical, diagnostic, specimen-handling, dosing or other
protocol-like content was sought, opened, stored or used; where a page contains such content it
was not read for it and none of it enters any number below.

| # | source (URL, date) | what is used |
|---|---|---|
| 9 | **ECDC**, *Ebola disease caused by Bundibugyo virus — multi-country*, event update **2026-11-26** (data to 2026-11-25) — https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-11-26 | **NEW this round and the single most important web input.** Provincial cumulative cases/deaths and health zones: Ituri **8,140 / 3,843** (28 of 36 HZ); Nord-Kivu **3,181 / 1,779** (18 of 34); Haut-Uélé **561 / 240** (8 of 13); Tshopo **111 / 35** (7 of 23); Bas-Uélé **13 / 4** (4 of 11); Nord Ubangi **10 / 1** (2 of 11); Sud-Kivu **3 / 1** (1 of 34); Sud Ubangi **2 / 1** (1 of 16). **Sums: 12,021 cases and 5,904 deaths = the repo's 2026-11-24 row exactly, for both metrics.** 69 of 178 health zones. **Contact follow-up 85.1%** — a series high. "It is likely that the outbreak in DRC is larger than currently reported." Data "under continuous review and harmonisation". Uganda 20 (outbreak ended), Kenya 9 / 2 with all contacts cleared by 2026-11-11, Nigeria 1 with 62 contacts cleared by 2026-11-13; medevacs to Switzerland, UK, Netherlands, Germany, Czechia, France. **No travel bans or border closures described**; exit screening "cannot fully prevent case exportation"; entry screening in Europe "would not be effective". |
| 10 | **ECDC**, event update list for the same event — https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026 | the full ladder of DRC national totals by update date. **No update is dated 2026-11-27 … 2026-12-01**; 2026-11-26 is the newest. Every entry checked (9, 10, 11, 12, 13, 16, 19, 26 Nov) reproduces the repo's row for the matching data date **to the unit**. |
| 11 | **ECDC**, *Ebola disease: Multi-country outbreak 2026*, page last updated **2026-11-26 16:15** — https://www.ecdc.europa.eu/en/node/41929 | DRC **12,021 / 5,904** as of 2026-11-25 (= repo's 2026-11-24 row). Eight affected provinces named. Uganda's outbreak ended; Kenya 9; Nigeria 1 (medevac to Switzerland). Used for the spillover precedent set and for `q_i`. |
| 12 | **Al Jazeera / Reuters**, *Africa CDC says Ebola outbreak in DR Congo "still not under control"*, **2026-11-15** — https://www.aljazeera.com/news/2026/11/15/africa-cdc-says-ebola-outbreak-in-dr-congo-still-not-under-control | **more than 80% of new cases arise outside known contact lists**; **more than 65% of deaths occur in the community**; only **$1.3bn of $2.9bn** pledged released; DRC health workers unpaid for months; WHO DG: transmission slowing in several early epicentres; ≥3,000 recovered. Unchanged since last round and **not refreshed by any newer source**, so neither counterweight is relaxed in §7. |
| 13 | **Daily Sabah / AFP**, *Africa battles Ebola surge as ministers reject border closures*, **2026-10-30** — https://www.dailysabah.com/world/africa/africa-battles-ebola-surge-as-ministers-reject-border-closures | 40+ African health ministers agreed to **keep borders open** and monitor cross-border movement. Africa CDC's list of ten at-risk countries (Rwanda, Kenya, Tanzania, Angola, Burundi, CAR, Republic of Congo, Ethiopia, South Sudan, Zambia), with **South Sudan singled out as especially vulnerable**. |
| 14 | **Gavi VaccinesWork**, *Can two new vaccines help turn the tide against Bundibugyo Ebola?*, **2026-11-10** — https://www.gavi.org/vaccineswork/can-two-new-vaccines-help-turn-tide-against-ebola-caused-bundibugyo-virus | **population-level finding only:** there is **no licensed vaccine targeting Bundibugyo virus**; a Phase 2/3 trial is under way in DRC; two experimental Bundibugyo candidates have met WHO's criteria and are expected to join after national approvals; **WHO expects results in early 2027**. Also reproduces "nearly 11,000 cases and more than 5,300 deaths as of 2026-11-07", consistent with the repo's 10,920 / 5,323. Used **only** for the intervention assessment in §4.5; no trial design, clinical or protocol detail was taken. |
| 15 | **Al Jazeera**, *WHO announces start of Ebola vaccine clinical trial in DR Congo*, **2026-10-24** — https://www.aljazeera.com/news/2026/10/24/who-announces-start-of-ebola-vaccine-clinical-trial-in-dr-congo | the trial began in **Bunia (Ituri) on 2026-10-23** — the enrolment start date, which is the only quantity §4.5 needs. |
| 16 | **WHO**, Disease Outbreak News **DON618**, **2026-09-25** — https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618 | risk assessment (2026-08-14) **very high** in DRC, **high** for land-border neighbours, low elsewhere; **Dungu** (Haut-Uélé, on the South Sudan border) named as raising cross-border risk; **Nord-Kivu carries the highest CFR of this outbreak (59.7%)**; community deaths "continuously high"; contact follow-up 83.4% on 2026-09-23. |
| 17 | **WHO**, DON622 (data to 2026-10-20) — https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON622 | Ituri the epicentre at 7,040 / 3,271 cumulative on 2026-10-20; community-death share **63.7%**, the reading source 12 updates to ">65%". |
| 18 | **WHO AFRO**, *Intensifying cross-border collaboration to curb the Ebola outbreak* — https://www.afro.who.int/countries/uganda/news/intensifying-cross-border-collaboration-curb-ebola-outbreak | a Kampala meeting of DRC, Uganda and South Sudan health ministers on joint border surveillance, with IOM support at points of entry. **Publication date could not be confirmed**, so used only as qualitative corroboration of the South Sudan posture, never as a quantitative input. |
| 19 | CEPI, *Ebola Bundibugyo* — https://cepi.net/ebola-bundibugyo | WHO's CFR band for the two previous BDBV outbreaks, **≈30–50%**. Anchors the plausibility band for the *true* CFR implied by §7. (Carried via source 7; not re-fetched.) |
| 20 | CDC *Emerging Infectious Diseases* 32(10), 2007 Uganda BDBV reanalysis — https://wwwnc.cdc.gov/eid/article/32/10/26-1175 | adjusting for case under-ascertainment moved the CFR **31% → 25%**; Rₑ 1.55 falling below 1 after intervention. (Carried via source 7.) |
| 21 | Preprints.org 202606.0743v1, historical BDBV outbreak analysis — https://www.preprints.org/manuscript/202606.0743/v1 | per-outbreak CFR point estimates (2007 Uganda ≈32–34%; 2012 DRC ≈34% confirmed, ≈47% broad). (Carried via source 7.) |
| 22 | Höhle & an der Heiden right-truncation nowcasting, via the R `surveillance` docs — https://rdrr.io/pkg/surveillance/man/nowcast.html | the standard right-truncated nowcast formulation: evaluate the delay survival function at each cohort day's age. §8 implements exactly that. (Carried via source 7.) |
| 23 | medRxiv 2025.11.25.25340977, *Characterizing spatiotemporal patterns of case reporting backfill* — https://www.medrxiv.org/content/10.1101/2025.11.25.25340977v1.full-text | backfill is well described by a **mixture** of a fast reporting-delay component and a slower date-reassignment component; **rural low-density regions backfill more slowly**. Supports the three-component shape and heavy tail in §8. (Carried via source 7.) |
| 24 | *Nowcast-It* (medRxiv 2025.08.19.25333998) — https://www.medrxiv.org/content/10.1101/2025.08.19.25333998.full.pdf ; Akhmetzhanov et al., *Epidemics* (2019) — https://doaj.org/article/a7cb0281165d4128b8416fae98a9242c | used **qualitatively only**: reverse-time-hazard / survival nowcasting of right-truncated weekly incidence is the standard family, and such nowcasts **fail when reported incidence changes abruptly** — the reason §8's uncertainty is deliberately wide. (Carried via source 7.) |

**Data-discipline statement.** Every **national** current-outbreak figure in this round comes
from file 1. The one web-sourced current-outbreak quantity is the **provincial split** of the
2026-11-17…11-24 national increment (source 9); it is used only as a composition weight, its
eight provincial cumulatives **reconcile to the repo's national row to the unit** for both
metrics, and the mechanism it feeds carries weight `W_BLOC = 0.12` — which §4.6 shows moves the
`+1` median by **0.00%** and the `+4` weekly level by **0.3%** against `W_BLOC = 0.20`.
Sources 10 and 11 independently reproduce the repo's rows at eight separate data dates.
**No disagreement with the series is found this round.** (Source 14's "nearly 11,000 cases and
more than 5,300 deaths as of 2026-11-07" is a rounded restatement consistent with the repo's
10,920 / 5,323; it is not used as a count.)

### 1.3 Scripts (stdlib only, no numpy; run with `python3 -I`)

| script | what it does |
|---|---|
| `reasoning/code/all_forecast_evidence_2026-12-01.py` | evidence pass: data-quality screen, weekly alignment, DOW profile, level estimators, backtest of six candidate blend weights over every daily origin, seven growth estimators per metric, D/C AR(1), isolation / yield / resolution accounting, phase-split (α) regression, post-peak blend bias, and the full 18-round `+1` calibration record. Writes `reasoning/code/_all_forecast_evidence_2026-12-01.json`. |
| `reasoning/code/all_forecast_backtest_2026-12-01.py` | scores the 2026-11-24 round's `+1` block, classifies the realised block into that round's **own** turning-point regimes, prints the full published `+1` record, and runs this round's extra robustness checks (four weekly alignments, an extra blend candidate, the isolation-pool and daily-increment tables, the spillover non-event). |
| `reasoning/code/all_forecast_full_2026-12-01.py` | **produces all five CSVs.** Every judgment call is a named constant with a comment. Seed 20261201. |
| `reasoning/code/all_forecast_validate_2026-12-01.py` | re-reads the five published CSVs and checks every structural requirement, including re-deriving all **32** turning-point boundary probabilities from the published Numbers quantiles by linear interpolation. |
| `reasoning/code/all_forecast_trace_2026-12-01.py` | re-derives every cross-deliverable number in §9 from the published CSVs, plus clean one-parameter sensitivity sweeps. |

---

## 2. Shared frame (identical in every CSV that carries the field)

### 2.1 Dates

| field | value | derivation |
|---|---|---|
| `forecast_date` | **2026-12-01** | pipeline runtime contract (a Tuesday) |
| information cutoff | **2026-12-01T01:00Z** | pipeline runtime contract |
| `anchor_date` | **2026-11-29** (**Sunday**) | latest date ≤ cutoff on which the DRC series reports either cumulative confirmed metric |
| `horizon_date` +1…+4 | **2026-12-06 · 2026-12-13 · 2026-12-20 · 2026-12-27** | the first four Sundays strictly after `forecast_date` |
| `days_from_anchor` | **7 · 14 · 21 · 28** | 2026-11-29 → each horizon |
| `current_week_ending` | **2026-11-29** | latest Sunday ≤ `forecast_date`; cohort week **2026-11-23 … 11-29** |
| `horizon_week_ending` | = `current_week_ending` + 7k | 12-06 · 12-13 · 12-20 · 12-27, equal to `horizon_date` at the same +k ✓ |

**This is the cleanest frame of the whole series.** Because the anchor is a Sunday:

* the `+1` block is **2026-11-30 … 2026-12-06**, exactly **seven** days — a bridging interval
  that *is* a whole week, so `new` at `+1` is directly comparable with `+2..+4`;
* every block's day-of-week exposure is **exactly 1.000 weeks** (the generator prints
  `7.00000` for all four blocks and both metrics), so the DOW correction is an **identity**
  this round and cannot distort any level, bar or threshold;
* the trailing 7 / 14 / 28 days are exactly 1 / 2 / 4 complete Mon–Sun weeks, so every level
  estimator is a whole number of calendar weeks;
* `current_week_ending` **equals** `anchor_date`, so the §8 cohort week is exactly the anchor
  week and its days carry ages 6 … 0 with no partial-week extrapolation.

The publication lag is **two days** (anchor 2026-11-29 against a 2026-12-01T01:00Z cutoff),
the shortest in five rounds, and the `+1` block contains **no** unreported days before its
start.

Intervals throughout: median plus the central 10% … 90% intervals, `loX`/`hiX` = the
(50 − X/2)th / (50 + X/2)th percentiles, ascending everywhere.

### 2.2 Country and neighbour set

Forecast country: **DRC** only. Spillover neighbour set = DRC's nine land-border neighbours:
**Angola, Burundi, Central African Republic, Republic of the Congo, Rwanda, South Sudan,
Tanzania, Uganda, Zambia**, plus `ANY_NEIGHBOUR`. **Kenya (9 cases), Nigeria (1), France (1),
Germany (2 medevac, 1 transfer to Czechia), Netherlands (1), UK (2), Switzerland (2)** have
recorded cases or evacuations in this outbreak but do **not** border DRC, so they are not in
the set; they enter only as calibration evidence for the export hazard (§6.1) and for `q_i`
(§6.3).

### 2.3 Anchors

| country | metric | anchor | source row |
|---|---|---|---|
| DRC | cases | **12,366** | `DRC_numerical_data_daily.csv`, 2026-11-29 |
| DRC | deaths | **6,082** | same row |

(Same row: recovered 3,421; suspects in isolation 1,194.) Both cumulative series are
**strictly monotone with zero violations across all 191 observed rows**. No label repair is
applied.

### 2.4 Scoring the published record — and what changed as a result

**(a) The 2026-11-24 round, scored.** Its `+1` block was 2026-11-21 … 11-29 (9 days) from
anchor 2026-11-20 (11,762 / 5,775) and is now **fully observed** — no DOW scaling is needed.

| prior `+1` | published median | observed | log error | published log-sd | z | 90% interval | inside? |
|---|---|---|---|---|---|---|---|
| cases | 567 | **604** | **+0.0632** | 0.1945 | **+0.33** | [413, 783] | ✓ |
| deaths | 295 | **307** | **+0.0399** | 0.2436 | **+0.16** | [197, 439] | ✓ |

Cumulative: published `+1` medians 12,329 and 6,070 against realised **12,366** and **6,082**
— **+0.30%** and **+0.20%**. The round was accurate on level. **Its directional call was
wrong**: it read ĝ_cases = 0.9732 and forecast a weekly-equivalent 441/week; the outturn was
470/week.

Under that round's own branch-A rules (L₀ = 449.58 / 240.53, ĝ = 0.97322 / 0.99660, 9-day
exposures 1.28468 / 1.27846) the realised weekly-equivalents (470.16 and 240.13) classify as:

* **cases → `plateau`** (c = +0.0448 against a continued bar of +0.0129 and a reacceleration
  bar of +0.0723). That round published `plateau` = **0.12**, its **lowest-ranked** regime.
* **deaths → `continued_trend`** (c = −0.0017 against bars of −0.0934 and +0.0366). That round
  published `continued_trend` = **0.23**, its **third-ranked** regime.

**That is three rounds running in which the realised regime was ranked third or fourth**
(2026-11-10 `continued_trend` 3rd, 2026-11-17 `continued_trend` 3rd, 2026-11-24 `plateau` 4th
and `continued_trend` 3rd). In every case the outturn landed in the **narrow band around the
current level** and the published distribution was too flat to put weight there. This is acted
on in change (3) below, and it is the *same* finding as the interval calibration record.

**(b) The full calibration record** (`all_forecast_backtest_2026-12-01.py`, section 2), all 18
rounds whose `+1` block is now fully observed:

| sample | mean log err | RMS log err | **RMS(z)** | 90% coverage |
|---|---|---|---|---|
| **cases, all 18** | **−0.0053** | 0.1829 | **0.732** | **17/18** |
| **deaths, all 18** | **−0.0065** | 0.1943 | **0.703** | **18/18** |
| cases, last 8 | — | — | 0.412 | — |
| cases, last 5 | −0.0150 | — | 0.313 | — |
| deaths, last 8 | — | — | 0.481 | — |
| deaths, last 5 | −0.0391 | — | 0.341 | — |

**35 of 36** published `+1` intervals have contained the outturn where ~32.4 were expected; the
single exceedance remains 2026-09-29/cases (z = +1.97). The model is essentially **unbiased**
at `+1` on both metrics over the full record (mean log error −0.005 / −0.007), so **no drift
correction is warranted** — but it is clearly **over-dispersed**.

**Six changes follow, and nothing else changed for its own sake.**

1. **`OBS_LOGSD` is now DERIVED from the series, not typed** (§4.1). Last round used 0.098
   (cases) / 0.112 (deaths) as lognormal overdispersion on top of Poisson. That is
   demonstrably too large: a 9.8% weekly measurement error implies week-on-week log changes
   with sd ≥ 0.098·√2 = 0.139, against a measured **0.1166** (cases) and **0.1291** (deaths)
   over the last ten complete weeks — and that measured figure must also contain *genuine*
   epidemic movement plus Poisson sampling. The new rule attributes a share `OBS_SHARE = 0.70`
   of the week-on-week log-change **variance** to reporting noise, halves it, subtracts the
   Poisson contribution 1/L₀, and floors the remainder: **OBS_LOGSD_C = 0.0513**,
   **OBS_LOGSD_D = 0.0420**. The consequence is that the predictive spread is now dominated by
   **level and regime uncertainty**, which is the honest description of where this forecast's
   uncertainty lives.
2. **`TGT_CAL` cut 0.97 → 0.93** and **a median-preserving shrink step added** with
   `SHRINK_FRAC = 0.75`: where the model's intrinsic spread exceeds the calibration target, the
   published spread is now pulled 75% of the way down to it (every previous round simply
   published the larger intrinsic spread). Both are deliberate **under-reactions** — the record
   would license ~0.75, not 0.93 — because under-coverage is the costlier error and because the
   series has just turned up after four falling weeks.
3. **`LEVEL_W` moved 0.55/0.13/0.12/0.20 → 0.60/0.13/0.10/0.17** on a fifth consecutive round
   of the same backtest ordering (§3.7). It moves `L0_cases` by **+0.19%**.
4. **`P_REPORT_SHOCK` cut 0.17 → 0.14** (§3.4): the isolation census has normalised, the
   carry-forward artifact is gone, and the publication lag is back to two days.
5. **`DC_TARGET` and `φ` HELD at 0.513 / 0.45** (§3.3), because the lag-artifact argument and
   the composition argument swapped places to almost exactly cancelling effect.
6. **Reporting rates: cases 0.615 → 0.622, deaths 0.738 → 0.740, dispersion 0.645 → 0.630**
   (§7), on contact follow-up reaching a series high of 85.1% and the confirmation pipeline
   unblocking; **the §8 case delay mixture is partly sped back up** (14.85 → 14.25 d) on the
   same evidence.

**Retained because they scored well, and re-tested this round:** **α = 0** — the measured ĝ is
never extrapolated (§3.6, and this round that call is *against* the recent data, which makes it
the most consequential retained choice); `POSTPEAK_SHRINK = 0.50`; `LEVEL_LOGSD = 0.070`;
deaths as `cases × a mean-reverting reported death-to-case ratio`; the two-sided
reporting-shock mixture; `P_DEATH_REVISION = 0.05` with the 50–320 magnitude band.

**Scoring the other three deliverables.**
*Spillover.* The 2026-11-24 round gave `ANY_NEIGHBOUR` `imported_case` by 2026-11-29 = **0.136**
and Uganda 0.061 at `+1`. **No new confirmed BDBV case in any DRC land-border neighbour** is
recorded in the repo or in sources 9–11: Uganda stays at 20 cumulative with its last new case
2026-06-21 and its outbreak declared over; Kenya's and Nigeria's chains are both closed. A
non-event at p = 0.14 is nearly uninformative, so nothing is revised on it; λ_U nevertheless
falls **mechanically** because 604 more DRC cases accrued with zero events (§6.1).
*Underreporting and late reporting.* **Not directly scoreable** — no onset-dated line list,
serosurvey or capture–recapture study exists. One indirect read: the 2026-11-24 round's cohort
week (2026-11-16…11-22) has since recorded a sitrep-level Mon–Sun total of **454**, against the
**442** of the week before and the 454 the round itself could observe at issue — i.e. the
*sitrep-level* daily backfill for that week was **0.0%**. Across the last five cohort weeks the
sitrep-level backfill has read +6%, −1.4%, +0.2%, n/a, **0.0%** — centred on zero. That is a
check on the *sitrep* delay, not the *onset* delay §8 models, and it is why the case mixture is
moved on the yield/census evidence and not on any backfill measurement.

---

## 3. Epidemiological read of the data

### 3.1 Data-quality screen (all from `all_forecast_evidence_2026-12-01.py`)

* **Monotonicity: clean.** Zero violations in either cumulative series across all 191 rows.
* **Gaps.** Over the last 90 days exactly one calendar day has no row at all: **2026-11-02
  (Monday)** — unchanged, now four weeks behind. **2026-10-07 and 2026-10-08** still carry
  blank cases/deaths cells. **The last 27 days (11-03 … 11-29) are complete with no blanks.**
  No weekly total used below depends on any of this: every Sunday-ending week is a difference
  of two **observed** cumulative values (11-29, 11-22, 11-15, 11-08, 11-01, 10-25, 10-18,
  10-11, 10-04 are all present).
* **Spikes: none.** No single-day increment in the last 60 days exceeds 3× its trailing-14
  median, for either metric.
* **The suspect-isolation census has fallen back, and the carry-forward artifact is gone.**
  Daily values 11-23 … 11-29: **1,161 · 1,092 · 1,248 · 1,183 · 1,160 · 1,222 · 1,194** —
  all distinct, against last round's verbatim repeated pairs (1,681/1,681 and 1,743/1,743).
  Weekly mean **1,950.7 → 1,180.0 (−39%)**, back inside the 840–1,320 range of October.
* **The confirmed series itself is clean but the level has moved.** m7 480, prev7 454, m14 467,
  m28 458.5 span **5.7%**, against 1.8% last round — the direct consequence of two rising weeks.
* **Within-week shape of the anchor week.** Daily increments 2026-11-23 … 11-29 are
  **69 · 66 · 68 · 87 · 78 · 64 · 48** for cases and **35 · 37 · 39 · 35 · 47 · 31 · 26** for
  deaths. The two largest case days are **Thursday (87) and Friday (78)** — weekdays the
  EWMA day-of-week profile rates *below* average (0.9725 and 0.9628). DOW-adjusting each day
  gives a week total of 481.3 against the raw 480, so the week's *total* is unaffected; but the
  concentration on normally-weak days is consistent with a **catch-up release** from the
  swollen suspect pool rather than a uniform rise, which is one of the reasons the central path
  does not extrapolate the increase (§3.6, §4.3).
* **Disagreement with the series: none found.** ECDC reproduces the repo at **eight** separate
  data dates and its eight-province breakdown sums to the repo's 11-24 row for **both** metrics.

### 3.2 Weekly series (Mon–Sun; this round the model alignment *is* the calendar week)

| w/e (Sun) | cases | deaths | D/C | mean suspects in isolation | confirmations / isolation-day | recoveries | resolutions | death share of resolutions |
|---|---|---|---|---|---|---|---|---|
| 2026-08-16 | **640** (peak) | **367** | 0.5734 | — | — | — | — | — |
| 2026-08-23 | 563 | 302 | 0.5364 | — | — | — | — | — |
| 2026-08-30 | 516 | 270 | 0.5233 | — | — | — | — | — |
| 2026-09-06 | 586 | 276 | 0.4710 | — | — | — | — | — |
| 2026-09-13 | 572 | 284 | 0.4965 | — | — | — | — | — |
| 2026-09-20 | 475 | 222 | 0.4674 | — | — | — | — | — |
| 2026-09-27 | **383** (trough) | 192 | 0.5013 | — | — | — | — | — |
| 2026-10-04 | 487 | 224 | 0.4600 | 841.0 | 0.0827 | 147 | 371 | 0.604 |
| 2026-10-11 | 463 | 233 | 0.5032 | 953.1 | 0.0694 | 154 | 387 | 0.602 |
| 2026-10-18 | 486 | 221 | 0.4547 | 917.1 | 0.0757 | 161 | 382 | 0.579 |
| 2026-10-25 | 508 | 285 | 0.5610 | 1,052.8 | 0.0689 | 134 | 419 | 0.680 |
| 2026-11-01 | 472 | 239 | 0.5064 | 1,004.4 | 0.0671 | 150 | 389 | 0.614 |
| 2026-11-08 | 458 | 228 | 0.4978 | 1,015.7 | 0.0644 | 117 | 345 | 0.661 |
| 2026-11-15 | 442 | 239 | 0.5407 | 1,323.3 | 0.0477 | 158 | 397 | 0.602 |
| 2026-11-22 | 454 | 239 | 0.5264 | 1,950.7 | 0.0332 | 173 | 412 | 0.580 |
| **2026-11-29** | **480** | **250** | **0.5208** | **1,180.0** | **0.0581** | **139** | **389** | **0.643** |

**Cases: the decline has reversed.** Two consecutive weekly rises, 442 → 454 → **480**; the
anchor week is **+25.3%** on the 09-27 trough, **−25.0%** on the 08-16 peak, and **+1.9%** on
the eight-week post-trough mean (471.25). The three weeks 2026-11-09…11-29 total **1,376**
against **1,438** for the three before them (**−4.3%**, 0.98534/week) — so the *three-week
block* still reads mildly down while the *one- and two-week* reads are clearly up. That
tension is the whole story of this round.

**Deaths: up too, and holding a reported D/C around 0.52.** 239 → 239 → **250**, with D/C at
**0.5208**, the fourth consecutive week above 0.52 and the fifth above 0.4978.

### 3.3 The deaths ratio — held, because its two arguments swapped places

The AR(1) fitted to the 14 Sunday-ending ln(D/C) values gives **β = −0.1466, long run 0.49966,
residual log-sd 0.0654** — mildly **anti-persistent**. Three backward-looking reads cluster
tightly: AR(1) **0.49966**, 12-week mean **0.50302**, 12-week ratio-of-sums **0.50282**.
The last four weeks average **0.52145**.

**What has GONE: the declining-epidemic lag premium.** Last round's case for raising the target
to 0.513 rested on deaths lagging cases by ~9.3 days ≈ 1.33 weeks, so that in a *declining*
epidemic the contemporaneous D/C overstates the lagged ratio by ĝ^−1.33. At ĝ_cases = 0.97322
that was **+3.5%**. At **ĝ_cases = 1.00491** it is

&nbsp;&nbsp;0.52187 × 1.00491^−1.329 = 0.52187 × 0.99351 = **0.51850**, a premium of just
**+0.65%**.

On its own that argues for lowering the target back toward the ~0.500 cluster.

**What is NEW and points the opposite way: the composition-implied ratio has RISEN.**
Provincial cumulative CFRs from source 9 are Ituri **3,843/8,140 = 0.47211**, Nord-Kivu
**1,779/3,181 = 0.55926**, Haut-Uélé **240/561 = 0.42781**, the other five
**42/139 = 0.30216**. Weighting by this round's reconciled incidence shares (§3.5):

&nbsp;&nbsp;0.44294 × 0.47211 + 0.49516 × 0.55926 + 0.05609 × 0.42781 + 0.00580 × 0.30216
= 0.209117 + 0.276925 + 0.023996 + 0.001753 = **0.511791**

That is **higher** than last round's 0.49738, because the high-CFR Nord-Kivu share rose from
39.0% to **49.5%** — and WHO (source 16) independently records Nord-Kivu as carrying the
highest CFR of this outbreak (59.7%). The window's own **incremental** provincial D/C is
**274/517 = 0.52998**, with Nord-Kivu's incremental D/C at **156/256 = 0.60938**.

**The two moves are −2.9% and +2.9% on the same target. They cancel, so nothing is changed.**

A scoring note that argues the same way: last round's realised `+1` block D/C was
**307/604 = 0.50828**, *below* the adopted ρ₁ of 0.5229. The +4.0% deaths overshoot came from
**cases**, not from the ratio, so the ratio machinery is left alone rather than re-tuned.

**Adopted:** `ρ_k = dc_target + (DC_NOW − dc_target)·φ^k` with **DC_NOW = 0.52187** (the
blended level ratio, §3.7), **dc_target ~ N(0.513, 0.032)** and **φ ~ N(0.45, 0.25)** clipped
to [0,1]. Central ρ = **0.51699 / 0.51480 / 0.51381 / 0.51336** — a mild reversion from
0.52187 toward 0.513, which now sits just *above* the composition-implied 0.51179 and well
above the 12-week 0.503.

Corroboration from the repo that the pipeline is working: the **death share of resolutions**
rose 0.580 → **0.643** while recoveries fell 173 → 139 and resolutions 412 → 389 — i.e. more of
this week's resolutions were deaths, consistent with the in-care share of deaths rising, which
is also why §8 nudges the death delay mixture's in-care component up.

### 3.4 Confirmation yield and the isolation census — the ambiguity resolves toward DELAY

The suspect-isolation census **fell 39% in one week** (weekly mean 1,950.7 → 1,180.0) while
confirmations **rose** 454 → 480. Confirmations per isolation-day therefore recovered
**0.0332 → 0.0581**, back toward (though still below) the October range of 0.064–0.083.

Last round the census *doubling* was priced as "variance and delay, never as level", with three
competing readings. **This round the ambiguity largely resolves**: a pool that grows while
output is flat and then shrinks while output rises is a **queue that has been worked through**.
The implications are taken consistently:

* **§8 (late reporting):** the case delay mixture is partly **sped back up** — the backlog that
  justified slowing it has discharged. Mean 14.85 → **14.25 d**.
* **§4 (numbers):** `P_REPORT_SHOCK` is **cut 0.17 → 0.14**; the pending pool is no longer
  anomalous and the carry-forward artifact is gone.
* **§3.6 / §4.3:** part of the anchor week's 480 is plausibly **catch-up** from that queue
  rather than a rise in underlying incidence — a named reason not to extrapolate it. The
  within-week shape (§3.1) points the same way.
* **§7 (underreporting):** a pool that clears rather than stalls is mildly favourable for
  eventual ascertainment, worth a small upward nudge but no more; the level signal remains the
  contact-follow-up series.

### 3.5 Bloc composition — refreshed, reconciled to the unit, and it has FLIPPED

| | Ituri | Nord-Kivu | Haut-Uélé + other five | total |
|---|---|---|---|---|
| cumulative 2026-11-16 | 7,911 | 2,925 | 668 | **11,504** = repo ✓ |
| cumulative 2026-11-24 | 8,140 | 3,181 | 700 | **12,021** = repo ✓ |
| **cases** increment 11-17…11-24 (8 d) | **+229** | **+256** | **+32** | **517** = repo ✓ |
| **deaths** increment 11-17…11-24 | **+105** | **+156** | **+13** | **274** = repo ✓ |
| previous window 11-08…11-16 (9 d) | +297 | +228 | +59 | **584** = repo ✓ |

Blocs: **I** = Ituri, **N** = Nord-Kivu, **O** = Haut-Uélé + the other five. Each window is
converted to a weekly equivalent with the same DOW profile used everywhere else (exposures
1.2848 and 1.1514 weeks), and the growth ratio is raised to the reciprocal of the
exposure-weighted separation of the two window centroids (**1.2166 weeks**) — all computed in
the script, nothing typed. The measured weekly bloc ratios are

&nbsp;&nbsp;**Ituri 0.8837 (−11.6%/wk) · Nord-Kivu 1.2036 (+20.4%/wk) · other 0.6618 (−33.8%/wk)**

and the fresh composition shares are **Ituri 0.4429 · Nord-Kivu 0.4952 · other 0.0619** (was
0.5086 / 0.3904 / 0.1010). Three things follow.

1. **The composition has flipped.** Nord-Kivu is now the largest contributor to incidence for
   the first time since the early weeks, and it is the bloc with the **highest CFR** (source
   16) — which is exactly why the composition-implied D/C rose (§3.3) and why Rwanda's
   spillover weight rises (§6.2).
2. **The two main blocs are again moving in opposite directions**, the mirror image of last
   round (Ituri +6.3% / Nord-Kivu −15.1% then; Ituri −11.6% / Nord-Kivu +20.4% now). The
   per-bloc innovation sds are held at last round's raised values (0.085 / 0.105 / 0.170); the
   regime-shock mixture stays **exactly symmetric**, because divergence is not direction.
3. **The mechanism's national signal is still volatile, but this time it agrees in sign.**
   Share-weighted, the *unshrunk* ratios imply
   0.4429×0.8837 + 0.4952×1.2036 + 0.0619×0.6618 = **1.02838**, i.e. **+2.8%/week** — against
   the national series' +0.5%/week. The same mechanism has read +0.5%, −8.7%, +1.9% and now
   +2.8% across four rounds. It is still too volatile to carry much weight, **but this is the
   first round in four in which it points the same way as the national series**, so `W_BLOC` is
   **held at 0.12** rather than cut again.

&nbsp;&nbsp;Adopted: `SHRINK_MAIN = 0.20`, `SHRINK_OTHER = 0.10` → **g_Ituri = 0.97674**,
**g_NKivu = 1.04072**, **g_other = 0.96618** (computed in the script from the measured ratios),
AR(1) memory 0.72, `W_BLOC = 0.12`. The resulting composite is mildly upward:
`R_k` = 1.007769 / 1.016670 / 1.026727 / 1.037968, so `R_k^0.12` = 1.00093 / 1.00199 / 1.00317 /
1.00448 — **+0.09% to +0.45%** across the horizons. §4.6 shows the whole span from `W_BLOC` = 0
to 0.35 moves the `+1` median by **0.27%** and the `+4` weekly level by **1.3%**.

### 3.6 Why α = 0 is retained — and why it is the most consequential choice of the round

`phase_reg` (inside `all_forecast_evidence_2026-12-01.py`) regresses the **realised** forward
per-week log growth on **ln ĝ** at the origin, over daily origins with whole-week aligned
histories:

| k | fitted slope (cases) | R² | n | decline bin (ĝ<0.98) realised/wk | **flat bin (0.98–1.02)** | growth bin (ĝ>1.02) |
|---|---|---|---|---|---|---|
| 1 | **−0.322** | 0.019 | 137 | 1.0410 | **0.9505** | 1.0746 |
| 2 | −0.190 | 0.017 | 130 | 1.0373 | **0.9520** | 1.0462 |
| 3 | −0.072 | 0.011 | 123 | 1.0202 | **0.9607** | 1.0127 |
| 4 | −0.072 | 0.015 | 116 | 1.0005 | **0.9672** | 1.0115 |

The slope is **negative at every horizon for cases** (and ≈0 for deaths): in this series a weak
growth read has been followed by a **rebound** and a strong one by a fall. **ĝ_cases = 1.00491
now sits squarely in the FLAT bin, whose realised forward growth has been 0.9505/week at k = 1
and 0.9672/week at k = 4** — i.e. in this series a flat read has historically been followed by
a **fall**. So α = 0 is retained for a fifth round, and this round it is a *downward*-leaning
choice rather than an upward one.

**Four independent reasons not to extrapolate the two-week rise**, stated plainly because this
is where the round's main risk sits:

1. the **flat bin** of the phase regression (above), the only direct empirical read on "what
   happens after a flat ĝ in this series";
2. the **post-peak blend bias** (below), measured over 99 post-peak origins;
3. the **alignment fragility**: ending the weeks on a Wednesday instead of a Sunday gives
   ĝ_cases = **0.95490** with 0/7 estimators above 1 and a last week of 409, against
   1.00491/480 on the adopted alignment. The "two-week rise" is partly an artifact of which
   seven days the week happens to contain;
4. the **catch-up reading** of the cleared suspect pool (§3.4) and the week's within-week shape
   (§3.1).

What *is* used from the phase is the measured **bias of the adopted level blend over post-peak
origins on the anchor weekday** — how much that blend has over-read the realised week k ahead
since the 2026-08-16 peak week (derived as the argmax of the last 16 Sunday-ending weeks;
cases 640, deaths 367; the 16-week window deliberately excludes the week ending 2026-07-26,
inflated by the 2026-07-22 bulk reconciliation of +369 in one day):

&nbsp;&nbsp;cases **−0.02908 / −0.04680 / −0.06099 / −0.08545**; deaths −0.03625 / −0.05569 /
−0.06951 / −0.08957 (n = 99 / 92 / 85 / 78 origins).

**Halved** (`POSTPEAK_SHRINK = 0.50`, unchanged), because the sample is selected with hindsight
on "post-peak". Adopted **`PP_DRIFT` = −0.01454 / −0.02340 / −0.03049 / −0.04272** (cases drive
the shared national path; deaths inherit it through ρ), i.e. multipliers **0.98557 / 0.97687 /
0.96997 / 0.95818**.

### 3.7 Level estimators, adopted regime ĝ, Rt proxy

**Level.** All four blend members are whole Mon–Sun weeks, and both cross-checks collapse onto
`m7` because the anchor *is* the week end:

| estimator | window | cases | deaths | weight |
|---|---|---|---|---|
| `m7` | 2026-11-23…11-29 (1 week) | **480.0** | **250.0** | **0.60** |
| `prev7` | 2026-11-16…11-22 (1 week) | **454.0** | **239.0** | 0.13 |
| `m14` | 2026-11-16…11-29 ÷ 2 | **467.0** | **244.5** | 0.10 |
| `m28` | 2026-11-02…11-29 ÷ 4 | **458.5** | **239.0** | 0.17 |
| `cohort`, `monsun` (cross-checks) | — | 480.0 | 250.0 | — (identical to `m7` this round) |

0.60×480.0 + 0.13×454.0 + 0.10×467.0 + 0.17×458.5 = **L0_cases = 471.66**
0.60×250.0 + 0.13×239.0 + 0.10×244.5 + 0.17×239.0 = **L0_deaths = 246.15**
**DC_NOW = 246.15 / 471.66 = 0.52187**, and `L0_deaths = L0_cases × DC_NOW` by construction.

The four estimators span **5.7%** (454–480), wider than last round's 1.8%; `LEVEL_LOGSD` is
nevertheless **held at 0.070**, because the offsetting reason to widen it last round — an
unstable surveillance pipeline behind the level — has gone away (§3.4). The two effects cancel.

**The weight change (0.55/0.13/0.12/0.20 → 0.60/0.13/0.10/0.17), and its evidence.** Backtest
over every daily post-peak origin, log error of the realised week k ahead (bias / RMS):

| blend | cases k=1 | cases k=4 | deaths k=1 | deaths k=4 |
|---|---|---|---|---|
| 0.50/0.15/0.13/0.22 | −0.0357 / 0.1233 | −0.0908 / 0.1628 | −0.0405 / 0.1310 | −0.0905 / 0.2164 |
| 0.55/0.13/0.12/0.20 (prior) | −0.0345 / 0.1230 | −0.0897 / 0.1627 | −0.0391 / 0.1301 | −0.0891 / 0.2157 |
| 0.58/0.13/0.11/0.18 | −0.0337 / 0.1231 | −0.0890 / 0.1629 | −0.0383 / 0.1298 | −0.0882 / 0.2156 |
| **0.60/0.13/0.10/0.17 (adopted)** | **−0.0332** / 0.1231 | **−0.0886** / 0.1630 | **−0.0378** / 0.1297 | **−0.0877** / 0.2155 |
| 0.70/0.10/0.05/0.15 | −0.0313 / **0.1228** | −0.0868 / 0.1631 | −0.0355 / **0.1286** | −0.0855 / **0.2145** |
| m7 only | **−0.0228** / 0.1280 | **−0.0788** / 0.1690 | **−0.0259** / 0.1311 | **−0.0758** / 0.2162 |
| m28 only | −0.0550 / 0.1271 | −0.1084 / 0.1660 | −0.0616 / 0.1469 | −0.1116 / 0.2251 |

The ordering is the same for a **fifth consecutive round** — m7-heavier blends have smaller
|bias| at every k for both metrics — but m7-only still has the **largest** k=1 RMS, which is
why the move is again small. Effect: **L0_cases 470.76 → 471.66, +0.19%.**

**Growth.** Seven estimators per metric, each on that metric's own non-overlapping Mon–Sun
series:

| estimator | cases | deaths |
|---|---|---|
| 7-on-7 ratio | **1.05727** | **1.04603** |
| 2-week vs previous 2-week | 1.01871 | 1.02328 |
| 3-week vs previous 3-week | 0.98542 | 0.98925 |
| 4-week vs previous 4-week | 0.98745 | 0.99433 |
| post-peak average (from w/e 2026-08-16, 15 weeks) | 0.98100 | 0.97473 |
| log-linear regression, last 4 weekly levels | 1.01689 | 1.02802 |
| log-linear regression, last 6 weekly levels | 0.98763 | 0.98278 |
| **mean — adopted ĝ** | **1.00491** | **1.00549** |

* **Cases: ĝ = 1.00491/week (+0.49%)**, against 0.97322 last round. Daily r = +0.00070
  (+0.070%/day). **Rt proxy** at a 15.4-day generation interval = 1.00491^(15.4/7) =
  **1.0108**. Doubling time **141 weeks** — i.e. statistically indistinguishable from flat.
  **Three of seven estimators are above 1** (was one of seven), and the pattern is clean: all
  three short-window estimators (1, 2 and 4 weekly levels) are above 1 and all four
  longer-window ones below.
* **Deaths: ĝ = 1.00549/week (+0.55%). Rt proxy = 1.0121.** Three of seven estimators above 1.
* **Alignment robustness — weak this round, and it matters.** Because the anchor is a Sunday,
  the usual "model alignment vs Mon–Sun" cross-check is unavailable (they are the same series).
  Three offset alignments were computed instead:

  | weeks ending | cases ĝ | estimators > 1 | last week | deaths ĝ |
  |---|---|---|---|---|
  | **Sun 11-29 (adopted)** | **1.00491** | 3/7 | 480 | **1.00549** |
  | Sat 11-28 | 1.01501 | 3/7 | 497 | 1.00045 |
  | Fri 11-27 | 1.01145 | 3/7 | 492 | 1.00103 |
  | Wed 11-25 | **0.95490** | 0/7 | 409 | 0.97916 |

  The spread from 0.955 to 1.015 is the widest alignment spread of any round, and the Sat-ending
  alignment crosses the turning-point branch cut. This is flagged in §5.2 and §5.4 and is the
  reason the regime probabilities are *not* pushed harder toward a growth reading.

---

## 4. Deliverable 3.1 — Numbers

`forecasts/all/numbers/2026-12-01_full.csv` — **16 rows** (2 metrics × 2 types × 4 horizons).

### 4.1 Construction (four passes, 120,000 published paths, seed 20261201)

1. **Level.** `L0_cases = 471.66` from the four whole-week estimators and weights in §3.7.
   Each path draws a shared level factor `LogNormal(0, 0.070)`.
2. **Bloc shares.** `s_Ituri ~ N(0.4429, 0.040)`, `s_other ~ N(0.0619, 0.018)`, Nord-Kivu the
   remainder, renormalised — the refreshed, repo-reconciled composition of §3.5.
3. **Bloc growth.** Attractors 0.97674 / 1.04072 / 0.96618 (derived by shrinking the measured
   0.8837 / 1.2036 / 0.6618 toward 1 at 0.20 / 0.20 / 0.10), AR(1) memory 0.72, per-bloc
   innovation sds 0.085 / 0.105 / 0.170.
4. **Regime shocks**, per bloc, persistent from a uniformly chosen week: **exactly symmetric**
   — up 0.09 / 0.09 / 0.10 against down 0.09 / 0.09 / 0.10 (up mean +0.28, sd 0.14; down mean
   −0.25, sd 0.12).
5. **Blend** toward flat persistence, geometric, `W_BLOC = 0.12`, **times the post-peak phase
   drift `exp(PP_DRIFT_k)`** of §3.6.
6. **Structural model error:** a widening random walk on the national log level, week-k step
   sd = **0.100·√k**. Symmetric in log, hence median-neutral.
7. **Reporting artifacts:** **14%** of blocks get a multiplicative shock — half a backlog
   release (×1.12–1.50), half a reporting gap (×0.68–0.92) — with 45% of the excess borrowed
   back from the next block. **Cut from 17%** because each of last round's three reasons has
   weakened (§3.4): the census has normalised, the carry-forward artifact is gone, and the
   publication lag is back to two days. Not cut further, because the funding shortfall and
   unpaid health workers (source 12) are unresolved and ECDC still records the data as under
   continuous review and harmonisation.
8. **Deaths** = the path's reported cases level × the mean-reverting reported death-to-case
   ratio: per path `dc_target ~ N(0.513, 0.032)` and `φ ~ N(0.45, 0.25)` clipped to [0,1],
   with `ρ_k = dc_target + (0.52187 − dc_target)·φ^k`, times `LogNormal(0, 0.055)` per block,
   clipped to [0.25, 0.85].
9. **Observation noise — DERIVED THIS ROUND, not typed.** A lognormal intensity multiplier
   then Poisson. The multiplier's log-sd is computed from the series:

   &nbsp;&nbsp;`OBS_LOGSD = max(floor, sqrt( OBS_SHARE · WOW_SD² / 2 − 1/L0 ))`

   with `OBS_SHARE = 0.70` the share of week-on-week log-change **variance** attributed to
   reporting noise rather than genuine epidemic movement, `WOW_SD` the sd of the last ten
   week-on-week log changes (**0.1166** cases, **0.1291** deaths), `1/L0` the Poisson
   contribution, and floors 0.020 / 0.030. This gives **OBS_LOGSD_C = 0.0513** and
   **OBS_LOGSD_D = 0.0420**, against 0.098 / 0.112 last round. *Why:* a 9.8% weekly lognormal
   error alone implies week-on-week log changes of sd ≥ 0.139, against a measured 0.1166 that
   must also contain real epidemic movement and Poisson sampling. The reported weekly series is
   **smoother than independent Poisson sampling would be** at this level (Poisson alone gives
   1/√472 = 0.046/week, i.e. 0.065 week-on-week) — reported confirmations are administratively
   smoothed, not independent draws.
10. `cumulative = anchor + cumulative sum of new` **on every path**; quantiles are read off the
    path distribution, never added.
11. **Bulk administrative death revision:** probability **0.05** per block, shift
    **±Uniform(50, 320)**, floored at 0, two-sided. Held: five clean weeks have now accrued,
    but the documented +314 Ituri harmonisation of 2026-10-31 still sets the magnitude.

**Four passes.** *Pass 1* (30,000) measures the model's natural width for **cases** and sets
either `widen` (a median-neutral extra lognormal) or — **new this round** — `shrink`, a
median-preserving power transform of the deviation from the documented central path. *Pass 1b*
(30,000, case adjustment applied) does the same for **deaths**. *Pass 2* (50,000, both applied)
sets `align`, a pure multiplicative shift so the published median equals the documented central
mechanism path. *Pass 3* (120,000) is published.

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| target log-sd, cases | 0.1573 | 0.2282 | 0.2992 | 0.3702 |
| intrinsic log-sd, cases | 0.1694 | 0.2289 | 0.2848 | 0.3528 |
| adjustment, cases | **shrink 0.9464** | shrink 0.9979 | widen 0.0918 | widen 0.1124 |
| target log-sd, deaths | 0.2013 | 0.2763 | 0.3514 | 0.4264 |
| intrinsic log-sd, deaths | 0.2107 | 0.2752 | 0.3498 | 0.4148 |
| adjustment, deaths | **shrink 0.9666** | widen 0.0248 | widen 0.0333 | widen 0.0988 |
| `align_c` | 0.9985 | 1.0036 | 0.9977 | 0.9955 |
| `align_d` | 0.9997 | 0.9992 | 0.9973 | 0.9961 |

All eight adjustment factors and both align vectors are computed by the script from the pilots,
not typed in.

**The documented central mechanism path, with arithmetic.**
`R_k = 0.4429·0.97674^k + 0.4952·1.04072^k + 0.0619·0.96618^k` = **1.007769 / 1.016670 /
1.026727 / 1.037968**; blended at `W_BLOC = 0.12`, `R_k^0.12` = 1.000929 / 1.001986 / 1.003170 /
1.004482; times `exp(PP_DRIFT_k)` = 0.985571 / 0.976872 / 0.969969 / 0.958177; times
`L0_cases = 471.66`:

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| combined multiplier | 0.986487 | 0.978811 | 0.973043 | 0.962471 |
| **central weekly cases** (= NEW, blocks are whole weeks) | **465.28** | **461.67** | **458.94** | **453.96** |
| ρ (reported D/C) | 0.51699 | 0.51480 | 0.51381 | 0.51336 |
| **central weekly deaths** (= NEW) | **240.55** | **237.66** | **235.81** | **233.05** |

### 4.2 Published medians and the arithmetic behind them

| metric | type | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|
| cases | new | **465** | **462** | **459** | **454** |
| cases | cumulative | **12,831** | **13,299** | **13,769** | **14,234** |
| deaths | new | **240** | **238** | **236** | **233** |
| deaths | cumulative | **6,322** | **6,564** | **6,805** | **7,045** |

* **Against the level.** Because every block is a whole week, `new` *is* the weekly level — no
  conversion is needed. Against `L0_cases` = 471.66 the case medians are **−1.41% / −2.05% /
  −2.68% / −3.74%**; against `L0_deaths` = 246.15 the death medians are **−2.50% / −3.31% /
  −4.12% / −5.34%**. **An essentially flat path**, ≈ **−0.8%/week for cases** over four weeks,
  against a measured current regime of **+0.49%/week** that α = 0 deliberately does not
  extrapolate and a post-peak blend bias that pulls the other way.
* `+1` cumulative = 12,366 + 465 = **12,831** ✓; deaths 6,082 + 240 = **6,322** ✓. **The
  identity holds at all 19 quantiles for both metrics by construction** (cases lo90
  12,366 + 357 = 12,723 ✓; hi90 12,366 + 609 = 12,975 ✓; deaths lo90 6,082 + 171 = 6,253 ✓;
  hi90 6,082 + 334 = 6,416 ✓) — enforced in the script and re-verified by the validator.
* Median cumulative at `+4` = **14,234** against 12,366 + (465 + 462 + 459 + 454) = 14,206: the
  median of the sum exceeds the sum of medians by 28 cases = **1.5% of the increment**, as it
  must for a right-skewed, positively-correlated path distribution. Deaths: 7,045 against
  6,082 + 947 = 7,029, **+1.7%**.
* **Sanity check on the `+1` block with no model at all.** "Repeat the trailing week" gives
  **480** cases; the published median is **465**, **−3.12%** below. For deaths, "repeat" gives
  **250** against the published **240**, **−4.00%** below. The case haircut decomposes as
  **−1.74%** from using the blended L0 (471.66) rather than m7 (480) and **−1.35%** from
  `PP_DRIFT` net of the bloc term (0.98263 × 0.986487 = 0.96935, i.e. −3.07%, against the
  −3.12% of the rounded published median). The deaths haircut adds **−0.94%** from ρ₁ = 0.51699 against
  DC_NOW = 0.52187. **These are the most consequential judgments of the round**, and they are
  the direct expression of the four reasons in §3.6 for not extrapolating the two-week rise.
  If instead the level simply held at the anchor week, the `+1` medians would be 480 and
  250 — both comfortably inside the published 90% bands [357, 609] and [171, 334].
* **Cumulative robustness.** A flat 471.66/week with no drift and no bloc term at all gives
  cumulative 12,366 + 4 × 471.66 = **14,253** at `+4` against the published **14,234** — a
  **0.13%** difference. **The cumulative case forecast is essentially insensitive to the
  within-window shape.**
* **Reported death-to-case ratio of the published medians:** `+1` **0.5161**, `+2` 0.5152,
  `+3` 0.5142, `+4` **0.5132**, against the anchor week's 0.5208, the blended 0.52187, the
  12-week mean 0.50302 and the composition-implied 0.51179 — a monotone, partial reversion that
  lands *between* the composition-implied value and the current level, by construction. The
  **cumulative reported CFR** moves from 0.49183 at the anchor to **0.49494** at `+4`.

### 4.3 Risks to the central path, named

* **Upward — and this is the larger risk this round.** The curve has risen two weeks running
  and the one- and two-week growth estimators (1.0573, 1.0187) are the highest since
  mid-October. **Nord-Kivu**, now 49.5% of incidence, is growing at **+20.4%/week** and carries
  the outbreak's highest CFR; the bloc mechanism implies **+2.8%/week** nationally, against the
  **−0.8%/week** the published medians describe. Contact follow-up is at a **series high of
  85.1%**, which mechanically *raises* reported counts for a given true incidence. On the
  Sat-ending alignment ĝ_cases is 1.015 and the last week reads 497, not 480. If the rise is
  real rather than catch-up, the `+4` median of 454 is roughly 15% too low, which would place
  the outturn near the published hi60–hi70 (**620–666**).
* **Downward.** Fifteen weeks past the peak with a post-peak average of 0.981/week; the
  three-week block is −4.3% on the three before it; four of seven growth estimators are below 1
  and the three that are above are the shortest-window, noisiest ones; on the Wed-ending
  alignment ĝ = 0.955 with 0/7 estimators above 1; the phase regression's flat bin has been
  followed by −5%/week; part of the anchor week is plausibly backlog catch-up (§3.4); Ituri,
  still 44% of incidence, is falling at −11.6%/week; WHO's Director-General said on 2026-11-15
  that transmission is slowing in several early epicentres.
* **Ambiguous in sign.** Everything that degrades access degrades *both* transmission control
  and case ascertainment: it pushes true incidence up and reported incidence down. The funding
  shortfall and unpaid health workers (source 12) are the clearest current example. Priced as
  variance (bloc log-sds 0.085–0.170, the 14% two-sided reporting-shock mixture), never as a
  signed effect.
* **Specific to deaths.** (i) Whether the reported D/C holds at 0.52 (the composition now
  supports a value near 0.512 and rising with Nord-Kivu's share) or reverts to the 12-week
  0.503; the model splits the difference. (ii) Whether another **bulk register revision** lands
  inside the window — `P_DEATH_REVISION = 0.05`, observed magnitude 314 records.

### 4.4 Interval width, and why it grows the way it does

Implied predictive log-sd of weekly `new` (90% range ÷ 3.28971, log scale), measured on the
published ensemble, with the calibration target in brackets:

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases | **0.1623** (0.1573) | **0.2279** (0.2282) | **0.3018** (0.2992) | **0.3692** (0.3702) |
| deaths | **0.2035** (0.2013) | **0.2745** (0.2763) | **0.3483** (0.3514) | **0.4247** (0.4264) |

The targets are a **linear function of `days_from_anchor`** — last round's slope and intercept,
evaluated at 7/14/21/28 instead of 9/16/23/30 — times **0.93** (§2.4b). They grow **linearly in
time**, not as √horizon, because forecast calibration degrades roughly linearly and because the
structural uncertainty here is about *which regime the curve is in* — a question that does not
resolve by averaging. At `+1` (both metrics) the model's intrinsic spread still exceeds the
target and the shrink moves it only 75% of the way, so the published width stays **3.2%** (cases) and **1.1%** (deaths) above
target; from `+2` the widen step applies and the published width equals the target to within
1%.

**How much narrower is this than last round, really?** Last round published 0.1945 (cases) and
0.2436 (deaths) at `days_from_anchor = 9`. Evaluated on the same linear structure at
`days_from_anchor = 7`, those correspond to **0.1723** and **0.2201**. The published 0.1623 and
0.2035 are therefore **−5.8%** and **−7.5%** on a like-for-like basis — a real but modest
narrowing, much smaller than the ~27% the RMS(z) record would license, and that
under-reaction is deliberate.

The `+4` 90% interval for new cases is **[247, 832]** around 454, a factor of **3.37** (last
round 3.85); for deaths **[113, 457]** around 233, a factor of **4.04** (last round 4.68). The
deaths band stays the wider of the two and visibly fat-tailed on both sides, because of the
bulk-revision mixture. **Cumulative intervals widen far less in relative terms** because the
anchor dominates: the `+4` cumulative 90% range is **13,717–14,995** for cases (−3.6% / +5.3%
around 14,234) and **6,741–7,485** for deaths (−4.3% / +6.2% around 7,045).

### 4.5 Ascertainment and intervention assumptions

**These are forecasts of *reported confirmed* counts, and ascertainment is assumed stable in
expectation over 2026-11-30 … 12-27**, with deliberately two-sided uncertainty around that. The
evidence this round is mildly favourable but not enough to impose a signed drift: contact
follow-up reached a **series high of 85.1%** (source 9) and the confirmation pipeline unblocked
(§3.4), both of which point up; Africa CDC's **>80% of cases outside contact lists** and the
funding/payroll disruption (source 12) are unchanged and point down. Imposing a signed
ascertainment trend on this would be over-reading a single percentage point of a metric that has
read 84 → 69.8 → 81.6 → 85.1 in four weeks. The two directions are priced against each other
through the **14% two-sided** reporting-shock mixture; **no net trend is imposed**. The
consequence for interpretation is stated plainly in §9.2.

The one place ascertainment is *not* assumed flat is the reported D/C ratio, where the model
carries a state in which the death net has permanently widened (step 8) — and §7 keeps the
death reporting rate above the case rate accordingly, which is what makes the reported
death-to-case relationship consistent with the two metrics having different ascertainment.

**Intervention effects assessed, not assumed.**
*Pharmaceutical — assessed as present but immaterial inside the window.* There is **no licensed
vaccine or specific treatment for Bundibugyo virus** (sources 9, 12, 14, 19). A Phase 2/3 trial
began enrolling in **Bunia (Ituri) on 2026-10-23** (source 15) and two further candidates are
expected to join after national approvals, with **results expected in early 2027** (source 14).
By `+4` the trial is about nine weeks into enrolment. Any population-level effect on *reported*
counts would have to pass through an enrolment ramp, an immunity lag, the incubation period and
an ~14-day onset-to-report delay before it could touch the curve, against ~470 confirmed cases a
week nationally and 69 affected health zones. **Median effect on all 16 published numbers:
zero.** It is one reason the lower tail is left generous rather than trimmed. *(No operational,
clinical or protocol detail is used or needed for this assessment, and none was sought.)*
*Non-pharmaceutical — yes, and mostly at the border.* The substantive measures on record are
DRC's own exit measures (Bunia commercial flights suspended since 2026-06-06; a 21-day
international-travel restriction on anyone who has been in an affected province), Uganda's entry
screening and temporary travel bans (ECDC 2026-11-09, now **three updates stale**), and the
African health ministers' 2026-10-30 decision to **keep borders open** while strengthening
cross-border surveillance (source 13). ECDC's 2026-11-26 update adds that exit screening
"cannot fully prevent case exportation". These affect §6, not §4; the DRC exit measures have
been in force throughout the window that sets λ_U, so they are already embedded in the observed
zero-event record rather than applied again. Inside DRC, movement restrictions also *reduce
case-finding*, a second reason not to treat them as an unambiguous downward force on reported
counts.

### 4.6 Sensitivity of the central path to the mechanism choices

From `all_forecast_trace_2026-12-01.py` (mechanism arithmetic only, so it isolates the choice):

| variant | weekly cases +1…+4 | `+1` vs adopted | `+4` vs adopted |
|---|---|---|---|
| **adopted** (`W_BLOC = 0.12`, `POSTPEAK_SHRINK = 0.50`, L0 = 471.66) | **465.3 / 461.7 / 458.9 / 454.0** | — | — |
| `W_BLOC = 0` (no provincial mechanism at all) | 464.9 / 460.8 / 457.5 / 451.9 | −0.09% | −0.45% |
| `W_BLOC = 0.20` | 465.6 / 462.3 / 459.9 / 455.3 | +0.06% | +0.30% |
| `W_BLOC = 0.35` | 466.1 / 463.4 / 461.7 / 457.9 | +0.18% | +0.86% |
| `POSTPEAK_SHRINK = 0` | 472.1 / 472.6 / 473.2 / 473.8 | +1.46% | +4.37% |
| `POSTPEAK_SHRINK = 1.0` | 458.6 / 451.0 / 445.2 / 435.0 | −1.44% | −4.18% |
| L0 = m7 (480.0) | 473.5 / 469.8 / 467.1 / 462.0 | +1.76% | +1.76% |
| L0 = prev7 (454.0) | 447.9 / 444.4 / 441.8 / 437.0 | −3.75% | −3.75% |
| L0 = m28 (458.5) | 452.3 / 448.8 / 446.1 / 441.3 | −2.79% | −2.79% |

**The web-sourced composition remains immaterial: the full span from `W_BLOC` = 0 to 0.35 moves
the `+1` median by 0.27% and the `+4` weekly level by 1.3%.** `POSTPEAK_SHRINK` is a larger
lever (2.90% at +1, 8.55% at +4 across its full span), and the **level itself is larger still**
(the estimator span is 5.7%, i.e. ±2.8% on the path). All three are small against a `+1`
predictive log-sd of 0.162: **the level and the regime, not the drift mechanism, are what this
forecast is about.**

The deaths-side equivalent, holding the central case path fixed:

| `dc_target` / `φ` | ρ at +1…+4 | weekly deaths +1…+4 | `+1` vs adopted |
|---|---|---|---|
| 0.500 / 0.45 | 0.5098 / 0.5044 / 0.5020 / 0.5009 | 237.2 / 232.9 / 230.4 / 227.4 | −1.38% |
| 0.505 / 0.45 | 0.5126 / 0.5084 / 0.5065 / 0.5057 | 238.5 / 234.7 / 232.5 / 229.6 | −0.85% |
| **0.513 / 0.45 (adopted)** | **0.5170 / 0.5148 / 0.5138 / 0.5134** | **240.5 / 237.7 / 235.8 / 233.0** | — |
| 0.520 / 0.45 | 0.5208 / 0.5204 / 0.5202 / 0.5201 | 242.3 / 240.2 / 238.7 / 236.1 | +0.74% |
| no reversion at all (ρ ≡ 0.52187) | 0.52187 × 4 | 242.8 / 240.9 / 239.5 / 236.9 | +0.94% |

The entire span from the 12-week mean to no reversion at all is **2.3%** on the `+1` death
median — far smaller than last round's 3.8% span, because `DC_NOW` is itself much closer to the
target this round, and tiny against a `+1` predictive log-sd of 0.204.

---

## 5. Deliverable 3.2 — Turning points

`forecasts/all/turning_points/2026-12-01_full.csv` — **40 rows** (2 metrics × 5 events × 4
horizons).

### 5.1 Current dynamics of *new* reported counts (each metric from its own series)

* **New confirmed cases — a decline that has reversed into a flat-to-rising plateau.**
  Mon–Sun weekly levels 640 (peak, w/e 08-16) → 563 → 516 → 586 → 572 → 475 → **383 (trough,
  09-27)** → 487 → 463 → 486 → 508 → 472 → 458 → **442** → 454 → **480**. Two consecutive
  weekly rises (+2.7% then +5.7%); the three-week block is still −4.3% on the three before it.
  Seven growth estimators average **ĝ = 1.00491/week (+0.49%)**, with **three above 1** — and
  the split is systematic: every short-window estimator (1, 2 and 4 weekly levels) is above 1
  and every longer-window one below. Daily r = +0.00070 (+0.070%/day); **Rt proxy 1.0108** at a
  15.4-day generation interval; doubling time 141 weeks. **Read: flat, with the recent momentum
  upward and the longer window still mildly downward — and with an alignment spread from 0.955
  to 1.015 that says the sign of the short-run read is not robust.**
* **New confirmed deaths — the same shape, one week behind.** Weekly levels 367 (peak) → 302 →
  270 → 276 → 284 → 222 → **192 (trough)** → 224 → 233 → 221 → 285 → 239 → 228 → 239 → 239 →
  **250**. The seven-on-seven ratio is **1.0460** and the two-week ratio **1.0233**, against a
  post-peak average of 0.9747 and a 6-week regression of 0.9828. Seven estimators average
  **ĝ = 1.00549/week (+0.55%)**; **Rt proxy 1.0121**. **Read: flat-to-mildly-rising, with a
  reported D/C steady around 0.52 for four straight weeks against a composition-implied 0.51179
  that has itself just risen (§3.3) — so deaths are now being held up by BOTH a flat case curve
  and a geography that genuinely carries a higher CFR.**

### 5.2 Operationalisation

For each path and horizon k: `W_k = new_k × 7 / dowsum_k` (the weekly-equivalent level — **this
round `dowsum_k` = 7 exactly, so `W_k = new_k` identically at every horizon**),
`c_k = ln(W_k / L₀)` the **net endpoint** change against the adopted current level, and
`m_k = k · ln ĝ` the current-regime projection. Constants, unchanged from every previous round:
`P = ln 1.075 = 0.072321` (the "net near-zero change" half-width), `b = 0.090`/week (the margin
that makes a rate "materially different"), `u = 0.040` (the fixed tolerance on the other side of
the current regime). Reference levels: **L₀_cases = 471.66** and **L₀_deaths = 246.15** (§3.7).

**Branch A — the rule used when the current regime is flat or declining** (this round, both
metrics):

| regime | rule on `c_k` |
|---|---|
| `reacceleration` | `c_k > P` |
| `peak_decline` | not reaccel. and `c_k ≤ m_k − b·k` |
| `continued_trend` | not reaccel., not peak, and `c_k ≤ min(m_k + u, P)` |
| `plateau` | everything else |

(Branch B is its exact mirror and is not used this round.) **Branch selection, and the thinnest
margin on record.** The branch is chosen by whether branch A is non-degenerate at all four
horizons — i.e. whether its `plateau` band `(min(m_k + u, P), P]` is non-empty for k = 1…4,
which requires `ln ĝ ≤ (P − u)/4 = 0.008080`, i.e. **ĝ ≤ 1.00811**. With **ĝ_cases = 1.00491**
and **ĝ_deaths = 1.00549**, both metrics take **branch A**, but with margins of only **0.32%**
and **0.26%** — against 3.6% and 1.15% last round. **On the Sat-ending alignment ĝ_cases =
1.01501 would take branch B.** The adopted (Sunday) alignment is the model's own series and is
used, as in every round; but the reader should know that a one-day shift in the weekly grid
would change the frame.

**What branch A means when ĝ ≈ 1, stated explicitly.** When the current regime is a *decline*,
`continued_trend` (the decline continues) and `plateau` (net near-zero change) are genuinely
different events. When ĝ ≈ 1 they **collapse onto each other**: "the current regime persists"
and "net near-zero change" describe the same outcome. Branch A resolves this by checking
`continued_trend` first, so it absorbs the overlap and `plateau` keeps only the residual sliver
between `min(m_k+u, P)` and `P`. At `+4` that sliver is **500.6 → 507.0 new cases**, a 1.3%
band, so `plateau` is correspondingly small (0.01–0.07). **This is a property of the regime
definitions when the curve is flat, not an artifact of the model**, and it is the same
convention every previous round used.

**Thresholds, expressed directly as counts on the published `new` scale** (identical to the
weekly level, because every block is a whole week — so they can be read straight off the Numbers
CSV):

| metric | | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|
| cases | `peak_decline` if new < | **433.2** | **397.8** | **365.4** | **335.6** |
| cases | `continued_trend` / `plateau` boundary | **493.3** | **495.7** | **498.2** | **500.6** |
| cases | `plateau` / `reacceleration` boundary | **507.0** | **507.0** | **507.0** | **507.0** |
| deaths | `peak_decline` if new < | **226.2** | **207.9** | **191.0** | **175.5** |
| deaths | `continued_trend` / `plateau` boundary | **257.6** | **259.0** | **260.4** | **261.9** |
| deaths | `plateau` / `reacceleration` boundary | **264.6** | **264.6** | **264.6** | **264.6** |

### 5.3 Published probabilities, and how each follows from the Numbers distribution

Every probability is the **weight of Numbers paths falling in that regime** — the same 120,000
paths, classified one by one. No path is classified from the median.

| metric | horizon | continued_trend | any_substantial_change | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|
| cases | +1 | **0.33** | 0.67 | 0.07 | 0.32 | 0.28 |
| cases | +2 | **0.37** | 0.63 | 0.04 | 0.25 | 0.34 |
| cases | +3 | **0.39** | 0.61 | 0.02 | 0.22 | 0.37 |
| cases | +4 | **0.39** | 0.61 | 0.02 | 0.21 | 0.38 |
| deaths | +1 | 0.29 | **0.71** | 0.05 | **0.37** | 0.29 |
| deaths | +2 | 0.34 | 0.66 | 0.03 | 0.29 | 0.34 |
| deaths | +3 | 0.35 | 0.65 | 0.02 | 0.27 | 0.36 |
| deaths | +4 | **0.37** | 0.63 | 0.01 | 0.25 | **0.37** |

*(Values are path fractions rounded to 2 dp, with the largest regime absorbing the ≤0.01
rounding residual so the four sum to exactly 1 and `any_substantial_change` = plateau +
peak_decline + reacceleration exactly.)*

**Worked trace for cases at `+1`, readable straight off the Numbers CSV.** L₀ = 471.66,
exposure factor 1.000, ĝ = 1.00491 so `m₁ = +0.004900`; branch A.
* `peak_decline` needs `c₁ ≤ m₁ − b = −0.085100`, i.e. new₁ ≤ 471.66 × 0.918423 = **433.2**.
  The CSV has lo70 = 396 (15th pct) and lo60 = 409 (20th)… reading up: lo50 = 420 (25th),
  lo40 = 429 (30th), lo30 = 439 (35th), so
  F(433.2) ≈ 0.300 + 0.05 × (433.2 − 429)/(439 − 429) = **0.321** → published **0.32** ✓.
* `continued_trend`'s upper bar is `c₁ = min(m₁ + u, P) = +0.044900`, **new₁ = 493.3**. The CSV
  has hi40 = 503 (70th) and hi30 = 493 (65th), so
  F ≈ 0.650 + 0.05 × (493.3 − 493)/(503 − 493) = **0.652**, and continued ≈ 0.652 − 0.321 =
  **0.331** → published **0.33** ✓ (the ensemble's own path fraction is 0.332).
* `plateau`'s upper bar is `c₁ = P = 0.072321`, **new₁ = 507.0**. The CSV has hi50 = 515 (75th)
  and hi40 = 503 (70th), so F ≈ 0.700 + 0.05 × (507.0 − 503)/(515 − 503) = **0.717**, and
  plateau ≈ 0.717 − 0.652 = **0.065** → published **0.07** ✓.
* `reacceleration` = 1 − 0.717 = **0.283** → published **0.28** ✓.

**Worked trace for deaths at `+1`.** L₀ = 246.15, ĝ = 1.00549 so `m₁ = +0.005473`; branch A.
* `peak_decline` needs `c₁ ≤ −0.084527`, **new₁ ≤ 226.2**. The CSV has lo30 = 224 (35th) and
  lo20 = 230 (40th), so F(226.2) ≈ 0.350 + 0.05 × (226.2 − 224)/(230 − 224) = **0.368** →
  published **0.37** ✓.
* `continued_trend`'s upper bar is `c₁ = +0.045473`, **new₁ = 257.6**; the CSV has hi30 = 257
  (65th) and hi40 = 263 (70th), so F ≈ 0.650 + 0.05 × (257.6 − 257)/(263 − 257) = **0.655**,
  and continued ≈ 0.655 − 0.368 = **0.287** → published **0.29** ✓.
* `plateau`'s upper bar is `c₁ = P`, **new₁ = 264.6**; the CSV has hi40 = 263 (70th) and
  hi50 = 270 (75th), so F ≈ 0.700 + 0.05 × (264.6 − 263)/(270 − 263) = **0.711**, and
  plateau ≈ 0.711 − 0.655 = **0.056** → published **0.05** ✓.
* `reacceleration` = 1 − 0.711 = **0.289** → published **0.29** ✓.

`all_forecast_validate_2026-12-01.py` re-derives **all 32** of these boundary probabilities from
the published Numbers quantiles by linear interpolation and requires each within 0.05 of the
published value; **all 32 pass, largest gap 0.008** (the tightest agreement of any round).

### 5.4 Why the shape is what it is, and what is fragile about it

* **`continued_trend` is now the modal regime for cases at every horizon, and for deaths from
  `+2`.** It carries 0.33–0.39 for cases and 0.29–0.37 for deaths, against 0.28–0.33 and
  0.23–0.33 last round. Two things produced that, and both are documented changes rather than
  tuning: (i) **ĝ ≈ 1 widens the `continued_trend` band enormously** — at `+4` it spans 335.6 to
  500.6 new cases, because "the current flat regime persists" is compatible with anything that
  is not a sustained fall or a jump above +7.5%; (ii) **the narrower predictive distribution**
  (§2.4b, §4.4) puts more mass inside that band. This is the direct, intended response to the
  finding that the realised regime has been ranked third or fourth three rounds running.
* **`peak_decline` falls steadily (0.32 → 0.21 for cases) because its bar compounds.** With
  ĝ ≈ 1 the bar is essentially a flat −8.6%/week compounding: 433 new cases at `+1` but only
  **336** at `+4` — a level the series has not seen since early June. Reaching it requires a
  genuine, sustained collapse, and the model puts 0.21 on that over four weeks.
* **`reacceleration` rises to be co-modal at `+4`, and that is a property of the rule, not a
  claim that a rebound is more likely than a fall**: under branch A `reacceleration` is a
  **fixed absolute bar** (the path ends more than 7.5% above the current level: 507.0 new cases
  or 264.6 new deaths per week at *every* horizon) while `peak_decline` must beat a bar that
  compounds. A fixed bar catches a growing share of an ever-wider distribution. Note, though,
  that at 507 cases/week the reacceleration bar is only **5.6% above the anchor week's 480** —
  so this round "reacceleration" is a genuinely reachable outcome rather than a tail event, and
  the 0.28–0.38 it carries should be read that way.
* **`plateau` is small (0.01–0.07) by construction, not by judgment** — see the explanation in
  §5.2 of why `continued_trend` and `plateau` collapse together when ĝ ≈ 1.
* **Deaths lead cases on `peak_decline` at `+1` (0.37 vs 0.32).** The reason is arithmetic: the
  deaths bar is 226.2/week, which sits *above* the 222 of w/e 09-20 and close to the 228 of
  w/e 11-08 — i.e. "deaths fall back to where they were three weeks ago" — whereas the cases bar
  of 433.2 is below every week since 09-27. The deaths bar is simply easier to reach.
* **What is fragile.** (i) **The branch.** Both metrics clear the branch cut by under 0.35%, and
  one alternative weekly alignment would flip cases to branch B, under which `reacceleration`
  would become the compounding bar and `peak_decline` the fixed one — materially changing the
  table. (ii) The regimes are defined on the **reported** series, so the reporting artifacts of
  §3.1 and §3.4 can change them: a backlog release inside a horizon block pushes paths into
  `reacceleration`, a publication gap into `peak_decline`. With `P_REPORT_SHOCK` at 0.14 this is
  a smaller share of `any_substantial_change` than last round, but not a negligible one.
  (iii) `L₀` itself: on m7 (480) rather than the blend (471.66) every bar would move up 1.8%,
  which at `+1` would shift roughly 0.03 of probability from `peak_decline` into
  `reacceleration`.

---

## 6. Deliverable 3.3 — Spillover

`forecasts/all/spread/2026-12-01_full.csv` — **80 rows** (9 neighbours + `ANY_NEIGHBOUR`, each
2 events × 4 horizons).

### 6.1 Mechanism

Importation into neighbour *i* is a Poisson process whose intensity is proportional to the
**same path's** cumulative reported DRC confirmed cases:

&nbsp;&nbsp;`Λ_imp,i(k) = λ_U · ξ · w_i · posture_i · Σ_{j≤k} new_j`

* `λ_U` — the export hazard **per reported DRC case** on the Uganda corridor, the reference,
  re-estimated mechanically from the repo. Uganda recorded new confirmed cases on **9 distinct
  report days** over the first **1,048** DRC confirmed cases (to 2026-06-21, Uganda's last new
  case) and **zero** over the following **11,318** (to the anchor 12,366). The early regime — no
  border screening, outbreak not yet characterised — is down-weighted (×0.03) rather than
  discarded. Two corridor transits that produced **no confirmed Uganda case** are each counted
  as **half an event**: the Kenya index case, which travelled from DRC **via Uganda**, and the
  Nigeria case of 2026-10-20, a traveller **from Uganda**.
  `λ_U ~ Gamma(a, rate b)` with `a = 0.5 + 0.03×9 + 0.5 + 0.5 = 1.77` and
  `b = 11,318 + 0.03×1,048 = 11,349.44`, mean **1.55955 × 10⁻⁴ per reported DRC case** —
  **−5.3% on last round's 1.64721 × 10⁻⁴**, entirely from 604 more DRC cases accruing with zero
  events.
  **Sensitivity on Uganda's `+4` imported probability** (`all_forecast_trace_2026-12-01.py`,
  clean one-parameter sweeps against the published `+4` exposure of 1,868 median cumulative new
  cases, before the mean-preserving ξ mixture): dropping **either** transit half-event →
  **0.168**; dropping **both** → **0.106**; `early_discount` 0 → **0.195**, 0.10 → **0.294**;
  `posture_Uganda` 0.70 → **0.184**, 0.85 → **0.219**, 1.00 → **0.253**. The adopted triple
  gives 0.226 at the mean rate, and the ensemble's published **0.216** is lower because
  `1 − e^{−Λ}` is concave and ξ is mean-preserving.
* `ξ ~ LogNormal(−½·0.35², 0.35)`, mean-preserving — a **shared** export-intensity factor.
* `posture_i` — a forward multiplier for the border measures on record: **Uganda 0.88** (raised
  from 0.85), **South Sudan 1.08** (held), **Rwanda 1.05** (held), all others 1.00. Uganda is
  raised by a small, deliberate decay of a stale input: the 0.85 rests on ECDC's **2026-11-09**
  statement that Uganda "maintains entry screening and temporary travel bans to and from DRC",
  and **three** successive ECDC updates (11-16, 11-19, 11-26) are now silent on Uganda travel
  measures while recording that **Uganda's own outbreak has ended** — a state in which such
  measures are typically relaxed — and the 2026-10-30 ministerial agreed to keep borders open.
  Silence is not evidence of removal, so the move is small; but an unrefreshed restriction
  assumption should decay rather than persist indefinitely. DRC's own exit measures have been in
  force throughout the window that sets λ_U, so they are embedded in the zero-event record
  rather than applied twice.

**Dependence assumption for ANY_NEIGHBOUR, stated and justified.** Neighbours are
*conditionally independent given* (a) the shared DRC reported-incidence path drawn from the
Numbers ensemble and (b) the shared export-intensity factor ξ. Both are genuine common drivers
— one national epidemic, one national export environment — so the marginals are **positively
dependent**, and ANY is read directly off the joint simulation (the fraction of paths on which
at least one neighbour records the event), never from a product formula. After rounding, ANY is
clamped into `[max_i p_i, min(1, Σ_i p_i)]` of the published per-neighbour values so the stated
bound holds on the file exactly as written; **the clamp was not binding at any horizon for
either event** (raw ANY imported 0.111 / 0.204 / 0.280 / 0.345 against bounds [0.061, 0.120] /
[0.118, 0.233] / [0.169, 0.337] / [0.216, 0.439]).

### 6.2 Corridor weights, and how the DRC trajectory near each border enters

Each `w_i` combines (1) the share of **currently active** DRC transmission in provinces adjacent
to *i*, (2) movement-corridor intensity, and (3) the neighbour's ability to detect and
officially confirm a case. The incidence shares that set them are the **refreshed** ones of
§3.5 (**Nord-Kivu 49.5% · Ituri 44.3% · Haut-Uélé 5.6% · other five 0.6%**).

| neighbour | adjacent DRC provinces (share of *current* incidence) | corridor | `w_i` | `posture` | `q_i` | imported by +4 |
|---|---|---|---|---|---|---|
| **Uganda** | Ituri (44.3%) **and** Nord-Kivu (49.5%) — **93.8% of the entire active epidemic**, up from 89.9%; the Kasindi–Mpondwe axis carried the Kenya case out of DRC | 7 PoEs, ~4,357 mean daily passengers (repo, pre-restriction), now restricted to screened essential travellers | **1.000** | **0.88** ↑ | 0.22 | **0.216** |
| **South Sudan** | Ituri's Aru/Aba northern tip; Haut-Uélé (561 cumulative, **5.6%** of the window's incidence, down from 7.9%, 8 of 13 health zones) including Dungu on the border | substantial informal and displacement movement; Kampala tripartite surveillance initiative; IOM PoE support | **0.255** ↓ | **1.08** | 0.55 | 0.074 |
| **Rwanda** | Nord-Kivu (Goma–Rubavu) and Sud-Kivu (3 cases, 1 health zone). **Nord-Kivu is now the largest bloc and is growing at +20.4%/week**, reversing last round's −15% | very high volume; but the active Nord-Kivu caseload remains Beni/Butembo/Mandima, ~250–350 km north of Goma | **0.185** ↑ | 1.05 | 0.26 | 0.056 |
| **Central African Republic** | Bas-Uélé (13), Nord Ubangi (10), Sud Ubangi (2) — **all three recorded ZERO new confirmed cases in the 2026-11-17…11-24 window**, the first fully static window on this border | Zongo–Bangui is a major crossing | **0.120** ↓ | 1.00 | 0.55 | 0.035 |
| **Burundi** | Sud-Kivu — Uvira–Gatumba; Sud-Kivu static at 3 cases | busy crossing, very small adjacent incidence | **0.062** ↓ | 1.00 | 0.45 | 0.019 |
| **Republic of the Congo** | Sud-Ubangi / Nord-Ubangi / Équateur river borders | river crossings; Kinshasa–Brazzaville | **0.055** ↓ | 1.00 | 0.47 | 0.015 |
| **Tanzania** | Lake Tanganyika ferries from Sud-Kivu / Tanganyika | low, far from active zones | **0.034** ↓ | 1.00 | 0.34 | 0.010 |
| **Zambia** | Haut-Katanga (Kasumbalesa) — no cases | very high trade volume but ~1,500 km from the epidemic | **0.028** | 1.00 | 0.36 | 0.008 |
| **Angola** | Kongo Central / Kwango / Lualaba — no cases | far | **0.022** | 1.00 | 0.38 | 0.006 |

**Six weights moved**, each with a provincial reason given above. Each weight carries a floor of
~0.02 for long-range internal mobility.

**How §4 and §5 enter each neighbour's number.** The hazard is proportional to the *same*
path's cumulative reported incidence, so the spillover block inherits the Numbers distribution
exactly: the median cumulative DRC reported cases over the four blocks are **465 / 933 / 1,403 /
1,868**, which is the Numbers CSV's median cumulative minus the anchor
(12,831 − 12,366 = 465; 13,299 − 12,366 = 933; 13,769 − 12,366 = 1,403;
14,234 − 12,366 = 1,868) **to the unit**. **The composition points even more exclusively at
Uganda than before** — Ituri and Nord-Kivu together are **93.8%** of the last measured incidence
against 89.9% last round — which is why Uganda's `+4` probability is essentially unchanged
(0.216) despite λ_U falling 5.3%, while **Rwanda rises 0.048 → 0.056** on Nord-Kivu's
reacceleration and **South Sudan falls 0.090 → 0.074** and **CAR 0.045 → 0.035** on their
adjacent provinces going quiet. Conversely, the `reacceleration` mass in §5 is exactly what
populates the upper tail: on paths where DRC reaccelerates, four-week exposure exceeds 2,600 and
Uganda's conditional importation probability exceeds 0.30.

### 6.3 Local transmission

Local transmission requires an importation, then `Bernoulli(q_i)`, then a full generation: the
secondary case is confirmed at `t_import + Gamma(mean 15.4 d, sd 9.3 d) + Gamma(mean 5 d,
sd 3 d)`. This is computed exactly, not by a first-event approximation:
`Λ_loc,i(k) = λ_U ξ w_i posture_i q_i Σ_j new_j · A_{j,k}`, with `A_{j,k}` the precomputed daily
convolution of the two gammas against block j's day-of-week profile
(A = [[0.0051, 0.1269, 0.4232, 0.6966], [0, 0.0051, 0.1269, 0.4232], [0, 0, 0.0051, 0.1269],
[0, 0, 0, 0.0051]]). This makes `local_transmission ≤ imported_case` true by construction and
puts essentially zero probability inside the `+1` block for every neighbour. **Note that the
`A` matrix is noticeably "slower" than last round's** (0.0051 against 0.0139 in the first cell)
purely because the `+1` block is seven days rather than nine, so there is less time for a
generation to complete inside it.

**All `q_i` are unchanged.** Kenya's single importation produced eight further confirmed cases
before being contained, and ECDC's 2026-11-26 update records both the Kenya and Nigeria chains
as closed. `q_Uganda = 0.22` remains the lowest of any neighbour (crossings limited to screened
essential travellers, transit barred for anyone with recent DRC travel, 21-day quarantine for
returning citizens), and the same measures *raise* the chance an importation itself is
confirmed, which is carried by `posture` on the importation arm — the two effects pull in
opposite directions on the two events, and the file shows it.

### 6.4 Published ANY_NEIGHBOUR and the bounds

| event | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| imported_case | **0.111** | **0.204** | **0.280** | **0.345** |
| local_transmission | **0.000** | **0.000** | **0.003** | **0.009** |

Bound check at `+4` for `imported_case`: `max_i p_i = 0.216` (Uganda) ≤ **0.345** ≤
`Σ_i p_i = 0.216 + 0.074 + 0.056 + 0.035 + 0.019 + 0.015 + 0.010 + 0.008 + 0.006 = 0.439` ✓.
For `local_transmission` at `+4`: 0.006 ≤ **0.009** ≤ 0.009 ✓. All 20 series are non-decreasing
across `+1…+4` and `local ≤ imported` at all 40 cells — checked by the validator on the rounded,
published values.

**Movement from last round.** ANY imported at `+4` **0.357 → 0.345**; Uganda 0.216 → 0.216;
**South Sudan 0.090 → 0.074**; **Rwanda 0.048 → 0.056**; **CAR 0.045 → 0.035**; Burundi
0.019 → 0.019; RoC 0.019 → 0.015; Tanzania 0.010 → 0.010; Zambia 0.008 → 0.008; Angola
0.007 → 0.006. ANY local at `+4` 0.011 → 0.009. The headline is that **the national total fell
slightly while risk redistributed toward Rwanda and away from South Sudan and CAR** — the exact
mirror of last round's redistribution, and for the same mechanical reason: the provincial
composition flipped. Three multiplicative effects combine: λ_U **−5.3%**, four-week exposure
**−1.8%** (1,903 → 1,868 median cumulative new cases, because the `+1` block is seven days
rather than nine), and a genuine provincial redistribution.

### 6.5 Drivers I could not assess

(i) Crossing volumes for any border other than Uganda's — the repo carries PoE data only for the
seven DRC→Uganda points, and even that figure predates the restriction, so the 0.88 posture
multiplier is a judgment, not a measurement. (ii) Screening *coverage* or alert-system
*performance* in any neighbour — the Uganda dashboard has been static since 2026-07-28 and no
source gives neighbour-side screening metrics. (iii) The current displacement picture — the
repo's IDP matrices predate this outbreak; WHO (source 16) and Africa CDC (sources 12, 13) both
name conflict and displacement as drivers, and this is the gap most likely to make these numbers
too low, particularly for South Sudan. (iv) Whether Uganda's restriction **redirects** movement
to informal routes, including routes toward Rwanda and South Sudan. (v) Whether enforcement
matches announcement anywhere. (vi) The publication date of source 18, which is why the South
Sudan posture is held rather than moved. (vii) **Province-level incidence *inside* Nord-Kivu —
the single most important unassessed driver this round.** The composition is refreshed at
province level and carries health-zone counts (Nord-Kivu now 18 of 34 affected, up from 17), but
the zone-level distribution — which is what actually determines whether Nord-Kivu's
reacceleration is in the Beni/Butembo north (Uganda's border) or has moved south toward Goma
(Rwanda's) — is not published. Rwanda's weight of 0.185 assumes the former; if it is the latter,
Rwanda's probabilities are materially too low.

---

## 7. Deliverable 3.4 — Underreporting (present-state nowcast, keyed to 2026-11-29)

`forecasts/all/underreporting/2026-12-01_full.csv` — **6 rows** (3 quantities × 2 metrics).

### 7.1 The quantity

The share of **true** cases (by symptom onset) and **true** deaths (by date of death) occurring
up to 2026-11-29 that is **never** reported as confirmed. Reports that are merely pending are
*not* underreporting — they belong to §8. There are no horizons.

### 7.2 Signals triangulated

| signal | reading | direction |
|---|---|---|
| **Contact-tracing follow-up completeness — at a series HIGH** | **85.1%** of identified case contacts under follow-up in the affected provinces (ECDC 2026-11-26, data to 2026-11-25), against **81.6%** (2026-11-19), **69.8%** (2026-11-09), **84%** (2026-11-03) and **83.4%** (2026-09-23). Three of the last four readings are 81.6–85.1%, which makes the 69.8% look like a one-off rather than a regime. | **UP (both metrics)** |
| **The confirmation pipeline has unblocked** | the suspect-isolation census fell from a weekly mean of 1,950.7 to **1,180.0** while confirmations ROSE 454 → 480, so confirmations per isolation-day recovered **0.0332 → 0.0581**. Mechanically this is mostly a *delay* signal (§8), but a pool that clears rather than stalls is mildly favourable for eventual ascertainment. | **up (both, small)** |
| **Share of new cases arising OUTSIDE known contact lists** | **more than 80%** (Africa CDC, source 12, 2026-11-15). **Unchanged and not refreshed by any newer source, so not relaxed.** Following the listed contacts well is not the same as listing the right contacts. | **DOWN (cases)**, the main counterweight |
| **Community-death share** | **more than 65%** (source 12), up from **63.7%** (source 17). Not refreshed; not relaxed. | down (deaths, small) |
| **Response financing and workforce** | only **$1.3bn of $2.9bn** pledged released; DRC health workers unpaid for months (source 12). Unresolved. | down, qualitative |
| **Reported D/C vs its composition-implied value — THE GAP HAS NARROWED** | the anchor week's reported 0.5208 against a provincially-weighted **0.51179** (§3.3): a gap of **0.0090**, against **0.0474** last round. A reported CFR close to what the geography implies is **weaker** evidence that cases are under-ascertained relative to deaths. | **narrows the r_C vs r_D gap** |
| **Death register stable for five weeks; resolution throughput** | no bulk revision since 2026-10-31; the death share of resolutions rose 0.580 → 0.643 while recoveries fell 173 → 139 — more of this week's resolutions were deaths, consistent with a larger in-care share. | neutral-to-up (deaths) |
| **Observed vs expected CFR** | reported cumulative CFR 6,082/12,366 = **0.49183** against a BDBV historical band of **0.30–0.50** (sources 19, 21). | pins the *ratio* r_C/r_D, not the level |
| **External calibration of the level** | source 20's reanalysis of the 2007 Uganda BDBV outbreak found that correcting for under-ascertainment moved the CFR from 31% to 25% — a materially incomplete case count even in a 131-case outbreak with a concentrated response. This outbreak is six and a half months old across **eight provinces and 69 of 178 health zones** (source 9). | anchors the level band |
| **Explicit external statement** | ECDC, source 9 (2026-11-26): "it is likely that the outbreak in DRC is larger than currently reported". WHO, source 16: conflict, insecurity, displacement and limited access hamper surveillance, case finding and contact tracing. | down, qualitative |
| **Suspected cases never tested** | **could not be assessed** — `national_cumulative_suspected_cases` ends 2026-08-04 and `..._under_investigation` ends 2026-07-11. | |
| **Serosurvey / capture–recapture / burial-registry comparison** | **could not be assessed** — none exists in-repo or in any source consulted. | |
| **Province-specific reporting rates** | **could not be assessed** — provincial *cases and deaths* are available at eight-province resolution, but no provincial denominator of suspected cases, contacts or deaths is published. | |

### 7.3 One distribution, three monotone transforms

The case reporting rate is a logit-normal, `r_C = expit(logit(0.622) + 0.630·z)` with
z ~ N(0,1); the death reporting rate is the **comonotone** transform
`r_D = expit(logit(0.622) + 0.630·z + δ)` with `δ ~ N(0.54800, 0.295)` — the *same* z, so the
two are coupled, and δ carries the evidence that deaths are better ascertained than cases
(δ_median = logit(0.740) − logit(0.622) = 1.045962 − 0.497964 = **0.547998**; the script computes
it from the two medians rather than taking it as a free parameter).
`underreporting_rate = 1 − r` and `underreporting_factor = 1/r` are monotone **decreasing**
transforms of the same draw, so medians map to medians and the interval bounds swap sides.
400,000 draws.

| metric | quantity | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| cases | reporting_rate | 0.368 | 0.518 | **0.622** | 0.716 | 0.823 |
| cases | underreporting_rate | 0.177 | 0.284 | **0.378** | 0.482 | 0.632 |
| cases | underreporting_factor | 1.22 | 1.40 | **1.61** | 1.93 | 2.71 |
| deaths | reporting_rate | 0.475 | 0.641 | **0.740** | 0.820 | 0.900 |
| deaths | underreporting_rate | 0.100 | 0.180 | **0.260** | 0.359 | 0.525 |
| deaths | underreporting_factor | 1.11 | 1.22 | **1.35** | 1.56 | 2.11 |

Transform checks: 1 − 0.823 = 0.177 ✓; 1 − 0.368 = 0.632 ✓; 1/0.823 = 1.215 → 1.22 ✓;
1/0.368 = 2.717 → 2.71 ✓; 1/0.622 = 1.608 → 1.61 ✓; deaths 1 − 0.900 = 0.100 ✓,
1 − 0.475 = 0.525 ✓, 1/0.475 = 2.105 → 2.11 ✓, 1/0.740 = 1.351 → 1.35 ✓. The validator
re-checks all **76** transform pairs against the published 3-dp rates; all pass.

**Internal consistency on the level.** `r_C/r_D = 0.622/0.740 = 0.8405`, so the implied **true**
cumulative CFR is 0.49183 × 0.8405 = **0.4134** — comfortably inside the BDBV historical
0.30–0.50 band (sources 19, 21) and between the 2007 Uganda adjusted figure (0.25–0.31) and the
2012 DRC broad-definition 0.47. Equivalently the medians imply true current flows of
**471.66/0.622 = 758 cases/week** and **246.15/0.740 = 333 deaths/week**, a **flow CFR of
0.4387** — down from 0.4458 last round, which is the direct consequence of the reported D/C
easing from 0.535 to 0.522. **Applying the §3.3 lag correction** is now almost a no-op (ĝ ≈ 1),
which is itself a coherence point: when the epidemic is flat, the contemporaneous and lagged
CFRs coincide, and the 0.4387 flow CFR needs no adjustment to be read as the true CFR of
currently-infected cohorts.

**Movement from the prior.** Cases **0.615 → 0.622**; deaths **0.740 → 0.740** (0.738 → 0.740,
a rounding-scale move); dispersion `R_LOGIT_SD` **0.645 → 0.630**. The case rate rises on the
series-high contact follow-up and the unblocked pipeline; the death rate barely moves, so the
ratio `r_C/r_D` rises 0.8333 → **0.8405**, which is the intended response to the D/C gap
narrowing (if cases are less under-ascertained relative to deaths than they looked, the two
rates should converge). **The dispersion narrows** because the one measurable ascertainment
input has now read 81.6% and 85.1% in its two most recent observations, so the 69.8% looks like
noise rather than a regime — but the narrowing is small (0.645 → 0.630, a 2.3% cut in the logit-scale
dispersion) because **no direct measurement of ascertainment exists at all**: there is no
serosurvey, no capture–recapture study and no onset-dated line list for this outbreak.

---

## 8. Deliverable 3.5 — Late reporting (cohort week 2026-11-23 … 2026-11-29)

`forecasts/all/future_underreporting/2026-12-01_full.csv` — **18 rows** (9 per metric).

### 8.1 The quantity and the construction

The cohort is cases **by symptom onset** and deaths **by date of death** in
**2026-11-23 … 11-29**, restricted to those that **will eventually be reported as confirmed**
(so the delay CDF integrates to 1; never-reported events live in §7). `current_week_ending` =
**2026-11-29** = `anchor_date` — **the first round in which the cohort week is exactly the anchor
week**, so its days carry ages **6 … 0** at the data cutoff with no partial-week extrapolation
and no ambiguity about which days are included. Cohort days are weighted by each metric's own
trend (**+0.070%/day** for cases from ĝ = 1.00491, **+0.0782%/day** for deaths from ĝ = 1.00549),
giving mean cohort ages of **3.00 days** for both metrics.

Delay distributions are three-component gamma mixtures. The three-component shape and the heavy
slow tail follow the structure source 23 finds empirically for reporting backfill (a fast
reporting-delay component plus a slower date-reassignment component, with rural low-density
regions backfilling more slowly); the right-truncation arithmetic is the standard one of
source 22, evaluating each cohort day's survival function at its age. Source 24 is the reason
the uncertainty is kept wide: nowcasts of this family are documented to fail when reported
incidence changes abruptly — and reported incidence **has just changed direction**, which makes
this the most relevant caveat of the round.

**Cases (onset → confirmed report), mean 14.25 days** (was 14.85):

| weight | mean | sd | what it is |
|---|---|---|---|
| **0.545** ↑ | **8.2 d** ↓ | 4.6 | live case-finding: onset → alert → sample → sitrep. Weight raised 0.530 → 0.545 and mean sped 8.6 → 8.2 d, **partly reversing last round's slowing**, because the signal it rested on has reversed: the suspect pool fell 39% in a week while confirmations rose, so mean residence time in the pool fell sharply and confirmations per isolation-day recovered 0.0332 → **0.0581**. The backlog built up over 2026-11-09…11-22 has been **worked through** — right-truncation that has already backfilled. |
| **0.330** | 12.6 d | 5.5 | detection at or after death: onset → death (~9.3 d) + ~3 d to confirm and publish. 49.2% of confirmed cases have died and >65% of deaths are community deaths, so ≈ 0.492 × 0.65 = **32%** of confirmed cases are plausibly first detected at or after death; the weight sits just above that because the contact-tracing finding shifts cases from the live arm into this one. |
| **0.125** ↓ | 45 d | 30 | retrospective case-finding and reconciliation. Cut 0.135 → 0.125 on the same pipeline evidence; not cut further because ECDC still records DRC data as "under continuous review and harmonisation" and the funding/payroll disruption is unresolved. |

**The reversal is only PARTIAL** (0.545 against 0.555 two rounds ago, 8.2 d against 8.0 d)
because the yield is still well below its October range of 0.064–0.083, and because Africa CDC's
">80% of new cases arise outside known contact lists" is unchanged — a case not found through
contact tracing is found later, through care-seeking or at death.

**Deaths (date of death → confirmed-death report), mean 6.23 days** (was 6.25) — essentially
held, with one small move:

| weight | mean | sd | what it is |
|---|---|---|---|
| **0.310** ↑ | 2.0 d | 1.3 | death in care of an already-confirmed case. Raised 0.305 → 0.310 because the **death share of resolutions rose 0.580 → 0.643** while recoveries fell 173 → 139, i.e. a larger share of this week's deaths occurred among patients already in the care pipeline. |
| **0.635** ↓ | 5.8 d | 3.4 | community death requiring post-mortem confirmation. Mean held at 5.8 d because the ">65% community" figure is unchanged. |
| **0.055** | 35 d | 25 | retrospective reconciliation. Held; the documented +314 Ituri harmonisation of 2026-10-31 remains the reason this component exists at all. |

**Cross-check against the generic surveillance benchmark** (50% of reports by ~6 days, 90% by
~13): the case mixture reaches 50% at day **9.8** and 90% at day **25.2** (was 10.2 and 26.8);
deaths at **3.9** and **10.9**. Slower than the European reference for cases — the expected
direction for a rural, access-constrained, partly post-mortem detection system, and the
direction source 23 reports for low-density regions.

**Uncertainty:** a shared lognormal factor on all component scales (log-sd 0.22), a
per-component factor (log-sd 0.12), and a Dirichlet (concentration 50) on the mixture weights.
**60,000 scenarios** (reduced from 120,000 purely for runtime; the Monte-Carlo sd of the 5th /
95th percentile of a fraction at n = 60,000 is under 0.002, far below the reported precision).
On **every scenario** the identities hold exactly — the script records a maximum absolute error
of **2.2 × 10⁻¹⁶**, machine epsilon:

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
| cases | **0.915** | 0.413 | 0.282 | 0.096 | 0.031 | 0.499 | 0.209 | 0.112 | **0.078** |
| deaths | **0.640** | 0.493 | 0.088 | 0.015 | 0.007 | 0.137 | 0.047 | 0.030 | **0.022** |

Median identity check: cases 0.413 + 0.282 + 0.096 + 0.031 + 0.078 = **0.900** against 0.915
(1.5 pp apart); deaths 0.493 + 0.088 + 0.015 + 0.007 + 0.022 = **0.625** against 0.640 (1.5 pp).
Both gaps are the expected difference between medians-of-sums and sums-of-medians and are far
smaller than the quantile spreads (the `+1` case late-report 90% interval alone is 0.247–0.547).

### 8.3 Reading, and the signals that could not be assessed

* **Right-truncation is very large for cases and moderate for deaths.** **91.5%** of the cases
  with onset in the cohort week have not yet been confirmed (down from 92.8% last round, on the
  sped-up mixture); **64.0%** of its deaths. The difference is structural: the case cohort's
  clock starts at *symptom onset* and must run through care-seeking, alerting and confirmation,
  whereas the death cohort's clock starts at *death*, by which point ~31% of events belong to
  already-confirmed cases in care and need only to be recorded.
* **Delay shape: fast catch-up with a persistent but now slightly lighter tail.** 41.3% of the
  case cohort's eventual reports arrive in the first following week and a further 28.2% in the
  second; **7.8% arrives after four weeks** (down from 8.4% last round — the live arm was sped
  up and the retrospective component cut).
* **Metric difference, stated explicitly:** deaths backfill about **3.6× faster** than cases at
  `+1` (still_+1 0.137 vs 0.499), and the gap persists at every quantile. It has narrowed
  slightly from last round's 3.8×, because the case mixture was sped up while the death one was
  held.
* **One indirect validation, and it is neutral.** The sitrep-level daily backfill over the last
  four measurable cohort weeks read **+6%, −1.4%, +0.2%, 0.0%** — centred on zero. Sitrep-level
  backfill is therefore **not** reliably positive at the daily scale, which is a check on the
  *sitrep* delay, not the *onset* delay this deliverable models, and is why the case mixture was
  moved on the yield/census evidence rather than on any backfill measurement.
* **Could not be assessed:** (i) the *trend* in the delay distribution — no line list with onset
  dates exists, and the confirmation-yield series confounds delay with ascertainment; (ii) any
  direct onset-to-report distribution for this outbreak — the components are assembled from the
  published onset-to-death parameter, the in-care/community death split and a generic
  surveillance benchmark; (iii) whether bulk register revisions like the +314 are net
  *additions* of previously-unconfirmed community deaths, in which case the death cohort's
  backfill is lumpier than a smooth gamma mixture can represent — **still the single largest
  unresolved question in this deliverable**; (iv) **whether the anchor week's rise is incidence
  or catch-up.** If it is catch-up, then part of the cohort week's eventual reports have
  *already* arrived early and `unreported_this_week` is overstated; if it is incidence, the
  figure is right. Source 24's warning — that nowcasts of this family fail precisely when
  reported incidence changes abruptly — applies directly, and it is why the `unreported_this_week`
  90% interval is left at 0.814–0.974 for cases rather than being narrowed; (v) province-level
  delay differences, since provincial case and death counts are available at eight-province
  resolution but no provincial timeliness measure is.

---

## 9. Cross-deliverable coherence

### 9.1 Numbers ↔ turning points

The regime probabilities are **not** a separate model. The same 120,000 paths that produce the
Numbers quantiles are classified one by one into the four regimes on the weekly endpoint
`c_k = ln(W_k/L₀)` (§5.2); no path is classified from the median.
`all_forecast_validate_2026-12-01.py` re-derives **all 32** boundary probabilities from the
**published Numbers quantiles alone**, by linear interpolation of the empirical CDF at the three
regime bars, and requires each within 0.05 of the published turning-point value: **all 32 pass,
largest gap 0.008** — the tightest agreement of any round, helped by the fact that every block is
a whole week so the bars read directly off the `new` columns with no exposure conversion. Traces
in §5.3 for cases and deaths at `+1`. This is the strongest of the five links: anyone with the
Numbers CSV can reconstruct the turning-point CSV to two decimals.

The link is also what carries this round's main dynamic change: because ĝ_cases flipped to
1.00491, the `peak_decline` bar moved **down** (to 336 new cases/week at `+4`, from 281 last
round in a steeper regime but against a much lower central path) while the `continued_trend`
band **widened enormously**, so mass flows into `continued_trend` and out of both tails.
**Nothing was adjusted to make that happen; it is the arithmetic of the same distribution
against moved bars.**

### 9.2 Numbers ↔ underreporting

The Numbers forecast **reported confirmed** counts; ascertainment enters them only through
*changes* in reporting over the window. **Stable ascertainment in expectation is assumed**
(§4.5), with two-sided uncertainty through the 14% reporting-shock mixture. The evidence this
round is mildly favourable (contact follow-up at a series high of 85.1%, the pipeline
unblocking) against unchanged negatives (>80% of cases outside contact lists, the funding and
payroll disruption), so no signed drift is imposed.

**The reported death-to-case relationship is consistent with the two metrics having different
ascertainment.** The model forecasts a *reported* D/C of **0.5161 → 0.5132** across the window
(§4.2), partially reverting toward the composition-implied 0.51179 (§3.3). §7's medians say
deaths are better ascertained than cases by `r_C/r_D = 0.8405`. Multiplying: the implied **true**
D/C of the forecast flows is 0.5161 × 0.8405 = **0.4338** at `+1` falling to **0.4314** at `+4`
— inside the BDBV historical 0.30–0.50 band at every horizon, and consistent with the implied
true cumulative CFR of **0.4134**. If instead the two metrics were equally ascertained, the
implied true CFR would be 0.492, at the very top of the band; the gap between `r_C` and `r_D` is
what keeps the forecast's implied epidemiology plausible, and it is carried by the single
parameter δ, estimated from the two medians rather than set freely.

**Implied true flows:** 471.66/0.622 = **758 true cases/week** and 246.15/0.740 = **333 true
deaths/week** at the anchor. The forecast's `+4` reported level of 454 cases/week corresponds,
under the same ascertainment, to **730 true cases/week** — a 3.7% fall in the true epidemic over
four weeks, which is the same statement as the reported forecast because ascertainment is held
flat. **If ascertainment is in fact improving — which contact follow-up at 85.1% and the
unblocked pipeline would both suggest — then the flat reported curve is consistent with a
genuinely falling true epidemic, and the upside risk in §4.3 is smaller than it looks; if the
funding and payroll disruption is degrading it, the flat reported curve understates a rising
one.** Applied to the published `+4` cumulative medians, the same ascertainment gives implied
true cumulative totals of ≈**22,900 cases** and ≈**9,500 deaths** by 2026-12-27 (true CFR
0.416) — stated to make the scale of the ascertainment assumption explicit, not as a forecast of
a measurable quantity.

### 9.3 Late reporting ↔ underreporting

The two **partition** the missing reports: §7 covers reports that **never** arrive, §8 the delay
among reports that **do**. The implied share of the cohort week's **true** events reported by
`+k` is `reporting_rate × (1 − still_unreported_+k)` (assuming the cohort's ascertainment
matches §7's):

| metric | +1 | +2 | +3 | +4 | ceiling (= r) | never reported |
|---|---|---|---|---|---|---|
| cases | 0.312 | 0.492 | 0.552 | **0.573** | 0.622 | 0.378 |
| deaths | 0.639 | 0.705 | 0.718 | **0.724** | 0.740 | 0.260 |

**Plausibility check.** Four weeks after the cohort week, **57.3%** of its true cases and
**72.4%** of its true deaths are reported as confirmed, against ceilings of 62.2% and 74.0%.
Both are below their ceiling by the right amount — the residual (4.9 pp of cases, 1.6 pp of
deaths) is exactly the slow tail of §8's retrospective component, and it is larger for cases
than for deaths, as it must be given a 45-day retrospective arm at weight 0.125 against a 35-day
one at weight 0.055. The case figure says that **a month after the fact, roughly four in ten of
the week's true infections are still not in the confirmed count**, of which about three in ten
never will be and one in ten is still in the pipeline. That is a strong claim, and it rests on
the ECDC statement that the outbreak is likely larger than reported (source 9), the Africa CDC
finding that >80% of cases arise outside contact lists (source 12), and the 2007 Uganda
reanalysis (source 20) — not on any direct measurement, because none exists.

### 9.4 Late reporting ↔ numbers

Late reports arriving within the horizon intervals **are** part of the reported counts in §4 —
they are not a correction to be applied afterwards. The two are kept consistent in both
directions:

* **The backlog assumption is shared.** §3.4 reads the cleared suspect pool as a queue that has
  been *worked through*. §8 therefore speeds the case delay mixture back up, and §4 cuts
  `P_REPORT_SHOCK` from 0.17 to 0.14. Both say the same thing: the large pending volume that
  last round priced as a future lumpy release has substantially already arrived — and it arrived
  **inside the anchor week**, which is part of why that week printed 480.
* **Reading the recent moves in light of §3.5.** This round the series shows a *rise*, not a dip,
  and §8 says the natural weekly arrival is ~41% of a cohort in its first following week. A
  one-week jump of +5.7% is well inside what a modest shift in the delay distribution can
  produce on its own: if the previous week's cohort backfilled 5 percentage points faster than
  normal, that alone adds ~23 cases to the anchor week — most of the 26-case rise. **That is
  precisely why the central path does not extrapolate the rise**, and it is the §8-based form of
  the argument made from the data in §3.1 and §3.4.
* **No double counting.** §4 forecasts the *reported* series as published, which already
  contains whatever late reports arrive in each block; §8 describes the composition of those
  arrivals for one specific cohort. Neither is added to the other anywhere.

### 9.5 Spillover ↔ the rest

* **Same anchor, same paths.** The spillover exposure is the *same* 120,000 Numbers paths: the
  median cumulative new DRC reported cases over the four blocks are **465 / 933 / 1,403 / 1,868**
  — equal, to the unit, to the Numbers CSV's median cumulative minus the anchor (§6.2).
* **How the DRC trajectory near each border enters.** §3.5's composition sets `w_i` directly.
  Nord-Kivu's reacceleration to **+20.4%/week** and 49.5% of incidence is why **Rwanda rises**
  (0.155 → 0.185 weight, 0.048 → 0.056 at `+4`); Haut-Uélé's fall to 5.6% is why **South Sudan
  falls** (0.285 → 0.255, 0.090 → 0.074); the CAR-facing provinces recording **zero** new cases
  in the window is why **CAR falls** (0.140 → 0.120, 0.045 → 0.035); and Ituri + Nord-Kivu
  rising to **93.8%** of all active incidence is why **Uganda's probability holds at 0.216**
  despite λ_U falling 5.3% and the four-week exposure falling 1.8%.
* **How §5 enters.** The turning-point `reacceleration` mass is exactly the upper tail of the
  exposure distribution: on the 38% of paths that end `+4` above 507 cases/week, four-week
  cumulative exposure exceeds 2,600 and Uganda's conditional importation probability exceeds
  0.30, against 0.216 unconditionally. The `peak_decline` paths (21%) carry four-week exposure
  below ~1,500 and Uganda below 0.18. **ANY_NEIGHBOUR's 0.345 at `+4` is an average over that
  whole regime distribution, not a point forecast conditioned on the central path.**
* **Consistency with the ascertainment story.** §7 says roughly 38% of true DRC cases are never
  reported. The export hazard λ_U is estimated **per reported case**, so it already absorbs that
  factor: if true incidence is 1.61× reported, the per-*true*-case export hazard is 1/1.61 of
  λ_U, and the product — which is what the model actually uses — is unchanged. The two
  deliverables are therefore consistent by construction, and the spillover numbers do **not**
  need to be scaled up for underreporting.

---

## 10. Self-check

`all_forecast_validate_2026-12-01.py` re-reads the five published CSVs and reports
**ALL CHECKS PASS**. Specifically:

| check | result |
|---|---|
| Numbers: header exact, **16 rows**, all 19 quantiles ascending in every row, non-negative integers | ✓ |
| Numbers: cumulative ≥ anchor at every quantile and non-decreasing across `+1…+4` | ✓ |
| Numbers: `+1` cumulative = anchor + `+1` new at **all 19** quantiles, both metrics | ✓ |
| Turning points: header exact, **40 rows**, probabilities 2 dp in [0,1] | ✓ |
| Turning points: `continued_trend + any_substantial_change = 1` and `any = plateau + peak_decline + reacceleration`, all 8 metric×horizon cells | ✓ |
| Turning points: all **32** boundary probabilities re-derived from the published Numbers quantiles, largest gap **0.008** | ✓ |
| Spillover: header exact, **80 rows**, 3 dp, neighbour set exactly the nine land-border neighbours + `ANY_NEIGHBOUR` | ✓ |
| Spillover: non-decreasing across `+1…+4` (all 20 series), `local ≤ imported` (all 40 cells), `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` (all 8 cells) | ✓ |
| Underreporting: header exact, **6 rows**, rates 3 dp, factor 2 dp, ordering ascending | ✓ |
| Underreporting: all **76** transform pairs (`1 − r` and `1/r` with bounds swapped) agree with the published rates | ✓ |
| Late reporting: header exact, **18 rows**, fractions 3 dp in [0,1], ordering ascending | ✓ |
| Late reporting: identities exact on **every** scenario (max abs error 2.2 × 10⁻¹⁶); `still_unreported` non-increasing in k and ≤ `unreported_this_week` at all 19 quantile levels | ✓ |
| Shared frame: (`forecast_date`, `anchor_date`, `days_from_anchor`, `horizon_date`) identical across Numbers, Turning points and Spillover; `forecast_date`/`anchor_date` identical in the other two; `horizon_week_ending` = `horizon_date` at every `+k` | ✓ |
| Every current-outbreak figure traces to an in-repo file; every web input cited with URL and date | ✓ |
