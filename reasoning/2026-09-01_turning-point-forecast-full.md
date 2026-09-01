# Turning-point / regime-change forecast — 2026 Bundibugyo EVD outbreak

**forecast_date:** 2026-09-01 (Monday)
**Output:** `forecasts/turning_points/2026-09-01_full.csv` (80 rows = 2 countries × 2 metrics × 5 events × 4 horizons)
**Prior:** `reasoning/2026-08-25_turning-point-forecast-full.md` + `forecasts/turning_points/2026-08-25_full.csv` — used as a prior and **updated, not copied** (§6).
**Scripts:**
- `scripts/turning_point_analysis_2026-09-01.py` — tile-repair audit with forced monotone-bracket + plausibility assignment, de-spiking, weekly per-day rates, reconstruction-free block arithmetic, log-linear fits, Wallinga–Lipsitch R, Cori Rt, GGM profile, change-point search with F-tests at two minimum segment lengths, dispersion / occupancy / outcome-ascertainment diagnostics, two-sided reallocation Monte-Carlo, forward regime simulation with a μ-sensitivity sweep, Uganda renewal hazard
- `scripts/write_turning_point_forecast_2026-09-01.py` — CSV emission + every coherence self-check (**OVERALL: PASS**)

This forecast estimates **P(the shape of the curve changes)** — a regime classification. It is **not** a forecast of case or death counts, of spillover, or of under-ascertainment.

> **Headline.** The DRC outbreak has **peaked, and the peak is now behind us with far better evidence than last week's provisional "crest".** The week ending 2026-08-16 stands as the maximum (91.4 de-spiked cases/day, 51.6 deaths/day) and has been followed by **two consecutive declining weeks in both metrics** — 80.6 then 73.6 cases/day (×0.881, ×0.913) and 43.9 then 38.5 deaths/day (×0.851, ×0.876). This is the **first time in the outbreak that two consecutive weekly ratios have both come in below 0.96**. The prior run pre-registered exactly this test ("two consecutive sub-85 weeks would be the first genuine evidence for a peak") and it has fired, as has its slower pre-registered indicator: **the 14-day Cori Rt has crossed below 1 for the first time**, 1.206 (08-21) → 0.923 (08-30) for cases and 1.258 (08-20) → 0.938 (08-29) for deaths. Over the peak-week-to-terminal-week span both metrics land in the CDC MMWR band **"Declining"** with 80 % intervals entirely below R = 1. The reference trajectory has therefore *moved*: the baseline regime is no longer growth, it is a **shallow post-peak decline of ~10–15 %/week**, and `continued_trend` now means *that decline grinds on*. Against it, three things argue the descent may stall into a long shoulder rather than consolidate: suspect **isolation occupancy has hit a new outbreak record (896 on 08-28) and is still rising** while confirmations per occupied bed have collapsed from 0.161 to 0.085; the decline **visibly flattened inside the terminal week** (cases 70.0/day over 08-22…26 → 76.5/day over 08-26…30); and the month-long artifact-immune comparison is only ×0.98/week — "Not changing". The modal single regime is `continued_trend` at 0.32–0.35 (cases), with `peak_decline` rising to 0.29 by +3/+4 and `any_substantial_change` at **0.65–0.68** for DRC cases.

---

## 1. Sources

### Outbreak figures — repository only (no current-outbreak figures taken from the web)

| Item | File | Provenance |
|---|---|---|
| DRC daily cumulative confirmed cases / deaths / recovered / suspected / isolation / under-investigation | `data/processed/DRC_numerical_data_daily.csv` — 100 rows, 2026-05-14 → **2026-08-30** | INSP RDC national sitreps, mirrored via `INRB-UMIE/BDBV2026-Data`; per-day provenance in `data/processed/DRC_numerical_data_daily_metadata.json` |
| GitHub-mirror channel (fully parsed, repair-free) | same metadata, `github.files[*]` | `latest_date` **2026-08-28**, `latest_value` **5,945** cases / **2,862** deaths / **1,327** recovered / **896** in isolation — matching the CSV row for 08-28 exactly. The mirror advanced 08-20 → 08-28 this week (+8 days), the largest weekly advance yet. |
| DRC case anchor | `DRC_numerical_data_daily.csv`, row `2026-08-30` | INSP sitrep **N°108**, `https://insp.cd/sitrep-n108-mvebdb-30-08-2026/` (PDF `https://insp.cd/wp-content/uploads/2026/08/SitRep_MVEBDB_108_30_08_2026.pdf`), recorded as `insp_fallback` in the metadata |
| DRC death anchor | same file, row `2026-08-29` | INSP sitrep **N°107**, `https://insp.cd/sitrep-n107-mvebdb-29-08-2026/` (PDF `https://insp.cd/wp-content/uploads/2026/08/SitRep_MVEBDB_107_29_08_2026.pdf`), recorded as `insp_gap_fallbacks` |
| Uganda daily confirmed-case series | `data/processed/uganda/numerical_data_uganda_cases.csv` — 66 rows, 2026-05-15 → **2026-07-28** | Uganda MoH dashboard |
| Uganda snapshot (deaths, contacts, admissions, imported/local split, testing, screening) | `data/processed/uganda/numerical_data_uganda_numerical_values.csv` — rows dated 2026-07-21 and 2026-07-28 | Uganda MoH dashboard; `numerical_data_uganda_metadata.json` gives `dashboard_as_of_date = 2026-07-28`, `dashboard_updated_relative = "Updated 35 days ago"` |
| Documented INSP sitrep supersessions (revision-risk evidence) | `data/processed/outdated_INSP_reports.csv` — still **3** superseded reports; **no new supersession this week** | — |

Both series are national-authority sources (INSP RDC; Uganda MoH), so no WHO-vs-aggregator reconciliation was required. The two countries keep **separate anchors and separate reporting cadences**; the INSP daily sitrep and the MoH dashboard are never mixed onto a common date. All week-over-week comparisons are on a **per-day rate basis**, never on raw weekly totals.

### Data-quality repairs made this run

The column-swap / garbling in the DRC file is now routine and the repair is **forced rather than inferred**. Of the last 19 calendar days, **10 were fallback-scraped** from `insp.cd` with 2–3 unlabelled tiles.

1. **`2026-08-06` dropped as an extraction artifact** (unchanged from the last four runs). Its values (`cases 5, deaths 53, recovered 3`) are impossible for a cumulative series standing at 3,973 / 1,801 two days earlier. Metadata records sitrep N°84 with a changed PDF filename convention — the scraper read the wrong table. It is also excluded from the staleness audit of the suspect series.

2. **Constrained re-assignment of fallback-scraped tiles.** The metadata shows the fallback scraper records `grid_indicators_found` as `["…confirmed_cases", "…recovered_cases"]` on **every** fallback day regardless of which tiles it read — so the labels carry no information and are discarded. Each stray value is assigned to the **unique cumulative series into which it fits** given (i) strict monotone bracketing between the nearest reliable observations on either side, (ii) an implied daily increment no larger than 3 × the largest ever observed for that series, and (iii) the structural constraint that cumulative deaths and cumulative recoveries can never exceed cumulative cases. Assignment is iterated so each day's tiles form a bijection. Every assignment came out unique:

   | date | tiles as filed | forced assignment |
   |---|---|---|
   | 08-12 / 13 / 14 | 4665 / 634 / 2184, 4727 / 749 / 2214, 4843 / 777 / 2272 | cases 4665/4727/4843; **deaths 2184/2214/2272**; 634/749/777 fit **no** cumulative series |
   | 08-16 | 5021, 1061 | cases 5021; recovered 1061 |
   | 08-18 | 5208, 2476 | cases 5208; **deaths 2476** |
   | 08-21 | 2606, 5458 | **deaths 2606; cases 5458** — tiles swapped |
   | 08-23 | 2680, 1215 | **deaths 2680**; recovered 1215 — **no case value scraped** |
   | 08-27 | 2824, 1318 | **deaths 2824**; recovered 1318 — **no case value scraped** |
   | 08-29 | 2911, 1366 | **deaths 2911**; recovered 1366 — **no case value scraped** |
   | **08-30** | **39, 6100** | **cases 6100**; **39 fits no cumulative series** — no death or recovered value scraped |

   After repair all three cumulative series are strictly monotone (script: `monotone check cases / deaths / recovered: OK`), running to 6,100 cases (08-30), 2,911 deaths (08-29), 1,366 recovered (08-29).

3. **The 2026-08-30 row specifically** (flagged in the run brief). `6100` cannot be deaths (it would require a one-day jump of +3,189 from 2,911) and cannot be recovered (a jump of +4,734, and it would exceed cumulative cases); it fits cases uniquely, implying **77.5 cases/day over 08-28 → 08-30**, squarely inside the 69–78/day band the surrounding mirror days show. `39` fits no cumulative series at all under bracketing. Two harmless readings: it may be a 24-hour new-confirmed count (which would put 08-29 at 6,061 and leave the weekly rate unchanged), or an unrelated grid cell. Nothing below depends on it.

4. **`2026-08-05` and `08-07` remain absent** for case/death purposes (08-05 carries only the investigation backlog, 14,673).

**Sensitivity — the repair cannot be manufacturing the turn (§3.2).** Dropping the forced 08-30 tile entirely and reading the terminal block on **GitHub-mirror endpoints alone** (08-15 → 08-22 → 08-28) gives ×0.884/week for cases — a **steeper** decline than the ×0.913 the forced tile produces. The forced tile makes the descent *shallower*, so accepting it is the conservative choice. Deaths' anchor (08-29) is likewise a forced tile, but the mirror-only death block 08-15 → 08-22 → 08-28 gives ×0.810/week, again steeper than the ×0.876 weekly rate that includes it.

### Methods / parameters — from the literature, with citations

Verified by web search this run (accessed 2026-09-01):

| Parameter / method | Value used | Source |
|---|---|---|
| **Resurgence is fundamentally harder to detect than control**: epidemic control change-points are inferred robustly and rapidly, while resurgence needs detection delays of order one generation interval (potentially 5–10× those for control), because subcritical spread produces lower and noisier counts | the reason `reacceleration` cannot be driven low even though the epidemic is now clearly declining, and the reason `continued_trend` is loaded at +1 (7–8 d ≈ half of one 15.3-d GI) | Parag KV & Donnelly CA, *Fundamental limits on inferring epidemic resurgence in real time using effective reproduction numbers*, PLoS Comput Biol 2022;18(4):e1010004. https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1010004 ; https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9022826/ |
| **Risk-averse reproduction number** `E = Σ R_j² / Σ R_j` (contraharmonic mean of subgroup R): standard R weights groups by active infections and therefore *delays* detection of resurgence starting in small groups; E signalled resurgence **2–12 days earlier than R** in the case studies | quantitative justification that a national R of 0.75–0.94 **understates** the resurgence hazard when health-zone R is heterogeneous — the principal reason DRC `reacceleration` is never set below 0.16 | Parag KV, Thompson RN, Donnelly CA, *Risk averse reproduction numbers improve resurgence detection*, PLoS Comput Biol 2023;19(7):e1011332. https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1011332 ; https://pmc.ncbi.nlm.nih.gov/articles/PMC10393178/ |
| **EVD epidemic tails are long and asymmetric**: West Africa took ~10 months to reach peak incidence (Sept 2014) but reported cases for a further ~18 months to April 2016; post-peak decline rates differed sharply by country, ending first in Liberia, then Sierra Leone, then Guinea | the structural prior that a post-peak EVD curve decays slowly with a long shoulder, not a fast collapse — sets the simulation's reversion level μ ≈ ×0.94/week rather than a steeper value, and keeps `peak_decline` below 0.30 | Frieden TR et al., *After Ebola in West Africa — Unpredictable Risks, Preventable Epidemics*, NEJM 2016. https://www.nejm.org/doi/full/10.1056/NEJMsr1513109 |
| **The 42-day rule is not a 95 % criterion**: simulation shows the WHO 42-day rule usually corresponds to end-of-outbreak confidence well below 95 %; the authors recommend **63 days** from the last detected case's symptom onset for *preliminary* cessation plus **90 days of enhanced surveillance**, with >95 % confidence only after **42 + 90 = 132 days**. Documented flare-ups occurred **51, 68, 78 and 80 days after end-of-outbreak declarations** | the Uganda hazard schedule: 72 days elapsed (past both 42 d and 63 d, **not** past 132 d), so `reacceleration` decays slowly rather than going to zero, and stays strictly positive at every horizon | *A Quantitative Framework for Defining the End of an Infectious Disease Outbreak: Application to Ebola Virus Disease*, Am J Epidemiol. https://pmc.ncbi.nlm.nih.gov/articles/PMC8024054/ ; https://academic.oup.com/aje/article/190/4/642/5922782 |
| **Conflict events reverse an otherwise declining EVD epidemic trajectory** in DRC (2018–2020 Nord-Kivu) | direct empirical basis for holding DRC `reacceleration` at 0.17–0.18 *despite* a well-established peak | Wells CR et al., *The exacerbation of Ebola outbreaks by conflict in the Democratic Republic of the Congo*, PNAS 2019. https://www.pnas.org/doi/10.1073/pnas.1913980116 |
| **The GGM is an ascending-phase model**; the generalized Richards model is the post-peak counterpart | the reason the GGM profile MLE hitting the p → 0 boundary is reported as a *diagnostic that the ascent is over*, not as a growth estimate | Viboud, Simonsen & Chowell, *A generalized-growth model…*, Epidemics 2016. https://www.sciencedirect.com/science/article/pii/S1755436516000037 ; Chowell G et al. (GGM pre-peak / GRM post-peak) https://arxiv.org/pdf/2002.05069 |

Carried forward from earlier runs in this repository (cited there; used unchanged):

| Parameter / method | Value used | Source |
|---|---|---|
| EVD serial ≈ generation interval, gamma | mean 15.3 d, SD 9.3 d → shape a = 2.707, rate b = 0.1769 /d | WHO Ebola Response Team, NEJM 2014. https://www.nejm.org/doi/full/10.1056/NEJMoa1411100 |
| R from growth rate r, gamma GI: `R = (1 + r/b)^a` | applied to every r below; the task's simple ~14-day-GI proxy `R = exp(14 r)` is tabulated alongside | Wallinga & Lipsitch, Proc R Soc B 274:599–604 (2007). https://royalsocietypublishing.org/doi/10.1098/rspb.2006.3754 |
| Instantaneous Rt, renewal equation, Gamma(1,5) prior, 14-day sliding window | reported as "Cori Rt"; known to lag genuine turns by construction | Cori et al., AJE 2013 (EpiEstim). https://mrc-ide.github.io/EpiEstim/articles/full_EpiEstim_vignette.html ; window-free critique: Parag KV, PLoS Comput Biol 2021;17(9):e1009347. https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1009347 |
| Nuisance background changes masquerade as epidemic change points | reason the contaminated stretch 2026-08-05…08-09 is **excluded** from every change-point search and log-linear fit | Juodakis & Marsland, Statistical Papers 2022. https://pmc.ncbi.nlm.nih.gov/articles/PMC8977442/ |
| Change-point detection on surveillance trends | binary segmentation on log de-spiked daily incidence, min segment 8 d **and 11 d**, RSS criterion + F-test | Eales et al. https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7616874/ |
| Trend classification from P(R > 1): Growing > 0.90; Likely growing 0.75–0.90; Not changing 0.25–0.75; Likely declining 0.10–0.25; **Declining < 0.10** | applied to the bootstrap R distribution in §3.4 | CDC, MMWR 2024;73(46). https://www.cdc.gov/mmwr/volumes/73/wr/mm7346a3.htm |
| Reporting delay biases the most recent Rt/incidence downward; DRC EVD mature-phase Rt fluctuated around 0.9 | motivates the two-sided reallocation Monte-Carlo and the "mature response settles near R ≈ 0.9" prior | *Assessing reporting delays and the effective reproduction number: the Ebola epidemic in DRC, May 2018–January 2019*, Epidemics 26:128–133. https://www.sciencedirect.com/science/article/pii/S175543651830166X |
| Nowcasting occurred-but-not-yet-reported counts before reading a recent downturn | the bounded reallocation sweep (§3.4) | Höhle & an der Heiden, Biometrics 2014. https://pubmed.ncbi.nlm.nih.gov/24930473/ |
| Apparent EVD plateaus can reflect diagnostic-throughput constraints (Liberia lab-capacity experience) | basis for the confirmation-ceiling / triage-congestion hypothesis in §3.6 | https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6675925/ |
| Rt varies substantially **between health zones** within a single DRC EVD epidemic | "national aggregation hides geography" caveat | https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6807257/ |
| Onset-to-outcome in EVD ≈ 7.5 d; case→death notification lags ~2–3 d | supports the near-simultaneous case/death behaviour seen here | https://pmc.ncbi.nlm.nih.gov/articles/PMC4707560/ |
| EVD can re-emerge from survivor persistence months to years later | keeps Uganda `reacceleration` strictly above zero past the 42-day mark | https://www.frontiersin.org/journals/virology/articles/10.3389/fviro.2023.1227314/full |
| No licensed BDBV vaccine — Ervebo/rVSV-ZEBOV is *Zaire*-specific | no engineered truncation lever → longer shoulders and slower declines than vaccine-controlled EVD | https://cepi.net/bundibugyo-virus-what-it-and-what-it-not ; https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3532309/ |

---

## 2. Framing

- **Affected countries (included): DRC, Uganda.**
- **DRC** — active national transmission, now past its peak but still at ~74 confirmed cases/day. Included.
- **Uganda** — included as a *contained-but-not-closed* chain. It is **not** an excluded "single imported/recovered case": the MoH snapshot shows 20 cumulative confirmed with **15 imported and 5 local** plus 2 deaths, i.e. genuine onward domestic transmission occurred. The chain is quiescent (last new confirmed case 2026-06-21; 0 current admissions; 0 active contacts; 821/831 listed contacts completed 21-day follow-up). The repository contains no record of a formal end-of-outbreak declaration, so it still counts.
- **Excluded:** none. No other country appears in `data/processed/`. (Had Uganda been only a single imported, recovered case it would have been excluded under the task's rule; the 5 local cases and 2 deaths rule that out.)

### Anchors

The DRC scrape captured **cases on 08-30 but no death value**, and **deaths on 08-29 but no case value**. Anchors are therefore metric-specific — a single country anchor would discard a day of real data from one metric:

| country | metric | anchor_date | anchor value |
|---|---|---|---|
| DRC | cases | **2026-08-30** | **6,100** cumulative confirmed cases |
| DRC | deaths | **2026-08-29** | **2,911** cumulative confirmed deaths |
| Uganda | cases | 2026-07-28 | 20 cumulative confirmed cases |
| Uganda | deaths | 2026-07-28 | 2 cumulative deaths |

Supporting DRC values at the anchor: 1,366 recovered (08-29), **896 suspects in isolation (08-28 — an outbreak record)**, 14,673 suspects under investigation (08-05, **27 days stale**), 270 cumulative suspected cases (08-04, **28 days stale**). Repair-free mirror endpoint 08-28: 5,945 / 2,862 / 1,327 / 896.

### Horizons

Week-ending day verified as **Sunday** in code (`2026-08-30`.strftime → Sunday), matching the cadence of every previous forecast in this repository and the newest date in `data/processed/`. `forecast_date` 2026-09-01 is a Monday, so the next four Sunday week-endings on/after it are:

| horizon | horizon_date | weekday | days_from_anchor, DRC cases (08-30) | DRC deaths (08-29) | Uganda (07-28) |
|---|---|---|---|---|---|
| +1 | 2026-09-06 | Sunday | 7 | 8 | 40 |
| +2 | 2026-09-13 | Sunday | 14 | 15 | 47 |
| +3 | 2026-09-20 | Sunday | 21 | 22 | 54 |
| +4 | 2026-09-27 | Sunday | 28 | 29 | 61 |

Each horizon is a **point-in-time snapshot**: the regime at `horizon_date` versus the anchor trajectory. Paths that fall then recover (or rise then fall back) net to `plateau`. No monotonicity is imposed across +1→+4.

### 2.1 Operational definition of the four regimes, and how the reference trajectory moved

`G_k` = local weekly growth factor of the reported de-spiked curve in the week ending at horizon *k*; `N_k` = net log level change from the anchor week to horizon *k*.

**The bands are re-centred this week, because the anchor state has changed.** Last week the anchor was a crest (`G_now ≈ 0.96`) sitting between growth and flatness, and the degeneracy was between `continued_trend` and `plateau`. This week the anchor is unambiguously a **decline** (`G_now ≈ 0.89` for cases, `≈ 0.85` for deaths), and the bands must be set so that *the current state falls inside `continued_trend`* — otherwise "no substantial change" would be assigned zero probability by construction.

| rule | regime | plain meaning |
|---|---|---|
| `G_k > 1.06` **and** `N_k > 0` | `reacceleration` | the epidemic is growing again and back at or above today's level |
| otherwise, `N_k ≥ −0.06·√k` | `plateau` | the decline has stalled; the level is essentially unchanged from now. The √k (random-walk) tolerance is what lets fall-then-recover and rise-then-fall-back paths land here, as the task specifies |
| otherwise, `G_k < 0.82` **and** `N_k < −0.12·√k` | `peak_decline` | the descent **deepens** into a decisive, sustained fall — R_WL < 0.63, halving time < 26 days — clearly steeper than the present grind |
| everything else | `continued_trend` | principally `G_k ∈ [0.82, 0.94)` with the level drifting down at roughly the present 10–15 %/week |

**Stated openly: what `peak_decline` now means.** The peak itself is *behind* the anchor (week ending 2026-08-16). A forecast that "the peak has occurred" would therefore be a statement about the past, not a forecast. `peak_decline` is accordingly defined as the *forward* event that makes the peak decisive: the curve turning over into a **clear and sustained** descent rather than levelling into a shoulder. Under this convention `continued_trend` and `peak_decline` are separated by the *steepness* of the descent, and `plateau` and `reacceleration` by whether the level stops falling or rises. The well-determined quantity is again `any_substantial_change`; the split between `continued_trend` and `peak_decline` is partly a threshold convention, made explicit above so a reader can re-cut it.

---

## 3. DRC — evidence and arithmetic

### 3.1 What the prior run predicted, and how it resolved

The 2026-08-25 run read the outbreak as "crested", put `plateau` as the modal regime, and pre-registered four falsifiable indicators. All four have now reported.

| pre-registered indicator | prediction band | outcome | verdict |
|---|---|---|---|
| week ending 2026-08-30, de-spiked cases/day | >95 → growth returns; 85–95 → plateau confirmed; **<85 with two consecutive sub-85 weeks → first genuine evidence for a peak** | **73.57/day** (7/7 days), after **80.57/day** for the week ending 08-23 — two consecutive sub-85 weeks | **peak band; `peak_decline` criterion fired** |
| week ending 08-23 once complete | was read at 87.4/day on 5 of 7 days | **80.57/day** with all 7 days in | revised **down** 8 % — partial weeks ran high, not low |
| Cori Rt crossing below 1.05 for cases "within ~2 weeks if the deceleration is real" | pinned at 1.17–1.21 for three weeks | **1.206 (08-21) → 1.077 (08-24) → 0.991 (08-27) → 0.923 (08-30)** | **fired — the lagging estimator has confirmed the turn** |
| isolation occupancy: "<700 corroborates a genuine turn; sustained >800 while confirmations stay flat confirms the confirmation-ceiling hypothesis" | — | block mean **821.8** over 08-22…08-28, **record 896 on 08-28**, while confirmations fell to 69.6/day | **the counter-signal fired too, and harder** |

Three of four indicators confirm the turn; the fourth — the one that is ascertainment-independent of the lab pipeline — argues the reported decline may be partly a measurement effect. That tension is again the central feature of the read, and it is why `plateau` and `reacceleration` together still carry ~0.41 for cases at +1.

### 3.2 Is the decline real? The reconstruction-free test

The governing test remains whether the result survives when **no repaired value enters the arithmetic**.

```
(a) RECONSTRUCTION-FREE: GitHub-mirror endpoints only (08-15, 08-22, 08-28)
CASES   block A 08-15 -> 08-22 (7d): 81.29/d   block B 08-22 -> 08-28 (6d): 71.83/d
        ratio 0.884   sep 7.0d   r = -0.01766/d   x0.884/wk   R_WL 0.752   halving 39d
DEATHS  block A 08-15 -> 08-22 (7d): 45.29/d   block B 08-22 -> 08-28 (6d): 36.67/d
        ratio 0.810   sep 7.0d   r = -0.03016/d   x0.810/wk   R_WL 0.603   halving 23d
```

The rows for 08-15, 08-17, 08-19, 08-20, 08-22, 08-24, 08-25, 08-26 and 08-28 each carry four internally coherent indicators (cases, deaths, recovered, isolation) — the mirror signature — and the metadata's mirror `latest_value` for 08-28 is 5,945 / 2,862 / 1,327 / 896, matching the CSV exactly. **The decline does not depend on the repair, and the repair works *against* it** (§1, sensitivity). It also does not depend on a reporting gap: **every calendar day from 08-17 to 08-30 carries a report** — the mechanism that produced the false turn on 08-08 is absent for a second consecutive week.

It replicates across the clean splits, though the terminal 4–5 days do not:

| split | cases | deaths |
|---|---|---|
| 7 d vs 8 d (08-15..22 vs 08-22..30) | ×0.913/wk, R 0.81 | — |
| **mirror-only 6 d vs 6 d** | **×0.855/wk, R 0.69** | — |
| 7 d vs 7 d (08-15..22 vs 08-22..29) | — | ×0.849/wk, R 0.68 |
| 7 d vs 6 d (08-17..24 vs 08-24..30) | ×0.940/wk, R 0.87 | ×0.871/wk, R 0.73 (08-17..23 vs 23..29) |
| 5 d vs 6 d (08-19..24 vs 08-24..30) | ×1.013/wk, R 1.03 | ×0.979/wk, R 0.95 (5 d vs 5 d) |
| 5 d vs 5 d (08-20..25 vs 08-25..30) | **×1.209/wk, R 1.47** | — |
| 4 d vs 4 d (08-22..26 vs 08-26..30) | **×1.168/wk, R 1.38** | ×1.084/wk, R 1.19 |

**Read carefully: every split with ≥6 days per block shows decline; every split with ≤5 days per block shows the decline has stopped.** That is not a contradiction — it is the shape of a curve that fell hard over 08-16 → 08-26 and has been flat-to-slightly-rising since. §3.6 treats it as the leading `plateau` argument.

**The multi-week picture is essentially flat.** Straddling the contaminated 08-05…08-09 stretch with one block each side:

```
(b) ARTIFACT-IMMUNE
CASES   shoulder 07-26..08-04 (9d): 79.00/d   post 08-22..08-30 (8d): 73.25/d
        ratio 0.927  sep 27d  r = -0.00280/d  x0.981/wk  R_WL 0.958  halving 248d
DEATHS  shoulder 07-26..08-04 (9d): 40.44/d   post 08-22..08-29 (7d): 38.43/d
        ratio 0.950  sep 26d  r = -0.00197/d  x0.986/wk  R_WL 0.970  halving 352d
```

So: **over a month the epidemic has gone essentially nowhere (−2 % per week); the decline is entirely concentrated in the last two weeks, and inside those two weeks it is concentrated in the first ten days.**

### 3.3 Cases — the estimators, fast and slow, now agree

De-spiked weekly **rates** (per day, week-ending Sunday). The 2026-07-22 batch is de-spiked against a **symmetric** ±5-day local median baseline of 74.2 cases/day → **excess 295 cases** (the five previous runs obtained 289 independently, a 2 % difference; a purely backward baseline would over-state the excess in a then-growing epidemic).

```
wk end 2026-06-28   36.50 /d   x1.065
wk end 2026-07-05   45.79 /d   x1.254
wk end 2026-07-12   48.43 /d   x1.058
wk end 2026-07-19   65.71 /d   x1.357    <- July surge
wk end 2026-07-26   77.75 /d   x1.183
wk end 2026-08-02   77.14 /d   x0.992
wk end 2026-08-09   82.71 /d   x1.072
wk end 2026-08-16   91.43 /d   x1.105    <- OUTBREAK PEAK
wk end 2026-08-23   80.57 /d   x0.881    <- complete (was read 87.4 on 5/7 last week)
wk end 2026-08-30   73.57 /d   x0.913    <- complete
```

Log-linear fits on de-spiked daily incidence (contaminated days 08-05…08-09 removed):

| window | n | r /d | 95 % CI | ×/wk | R_WL | R (14-d GI proxy) |
|---|---|---|---|---|---|---|
| last 10 d | 10 | **+0.01515** | [−0.0194, +0.0498] | 1.112 | 1.25 | 1.24 |
| last 14 d | 14 | −0.01279 | [−0.0349, +0.0093] | 0.914 | 0.82 | 0.84 |
| last 21 d | 21 | −0.01329 | [−0.0277, +0.0011] | 0.911 | 0.81 | 0.83 |
| last 28 d | 23 | −0.00916 | [−0.0204, +0.0021] | 0.938 | 0.87 | 0.88 |
| last 35 d | 30 | −0.00229 | [−0.0093, +0.0047] | 0.984 | 0.97 | 0.97 |

Every CI contains zero. **The 14–28-day slope is clearly negative (−0.9 to −1.3 %/day); the 10-day slope is positive (+1.5 %/day).** The sign flip at the 10-day window is the flattening of §3.2 seen a second way.

- **De-spiked Cori Rt (14-d sliding window):** 1.194 (08-09) → 1.176 (08-15) → 1.176 (08-18) → 1.206 (08-21) → **1.077 (08-24) → 0.991 (08-27) → 0.923 (08-30)**. The slow, smoothing-biased estimator that was pinned at 1.17–1.21 for three straight weeks has now **descended through 1 for the first time in the outbreak**, on exactly the schedule the prior run pre-registered. Because it lags by construction (Parag 2021), its crossing is *confirmatory of the past fortnight*, not a statement about today.

- **GGM deceleration parameter:** the profile MLE runs to the **p → 0 boundary** for both metrics (implied flat level ~82 cases/day, ~45 deaths/day over the last 21 days). The GGM is an *ascending-phase* model; a likelihood that prefers constant incidence to any growth law is the model's way of saying there is no ascent left to describe. Reported as a diagnostic, not as a growth estimate. (Last week p was 0.76 for cases.)

- **Change points** (binary segmentation, log de-spiked daily incidence, contaminated days removed):

  | window | min seg | best split | r before → after | R before → after | RSS red. | F | p |
  |---|---|---|---|---|---|---|---|
  | from 2026-07-01 | 8 & 11 | **2026-07-24** | +0.0266 → **−0.0037** | 1.46 → **0.94** | 30 % | 11.38 | **0.0001** |
  | from 2026-07-08 | 8 & 11 | 2026-07-26 | +0.0564 → −0.0008 | 2.11 → 0.99 | 45 % | 18.64 | **0.0000** |
  | from 2026-07-15 | 11 | 2026-08-19 | +0.0094 → −0.0016 | 1.15 → 0.98 | 16 % | 3.58 | 0.0378 |
  | from 2026-07-15 | 8 | **2026-08-22** | +0.0078 → **+0.0328** | 1.12 → **1.58** | 20 % | 4.89 | 0.0128 |

  **The late-July break now has a *negative* post-break slope** (R = 0.94, versus +0.0075 / R = 1.12 read one week ago) — a real, evidence-driven revision. But note the last row: with an 8-day minimum segment the search finds a statistically supported **upward** break at 2026-08-22. That is an end-of-series artifact (an 8-day segment on the terminal stretch is fitted almost entirely to gap-spread interpolants around the low 08-22 increment of +56), and it vanishes at min-segment 11 — but it is the same signal as the 4-day and 5-day splits, and it is reported rather than suppressed.

**Read: past the peak. The multi-week regime is flat (×0.98/week); the fortnight since the peak is a decline of ×0.88–0.91/week (R_WL ≈ 0.75–0.82); and the last four to five days are flat to slightly rising at ~73–78/day. Best single description: post-peak descent, currently decelerating into a shoulder at roughly 75 confirmed cases/day.**

### 3.4 Uncertainty in the current read (Monte-Carlo) and trend classification

Poisson counting noise on both blocks, plus a **two-sided** bounded reallocation (±10 % of the earlier block's count) moved between them: the positive arm is residual backfill still owed to the terminal block; the negative arm is the symmetric risk that the terminal block was itself inflated by catch-up. Both modes are directly observed in this series. 300,000 draws.

| comparison | metric | weekly growth factor G, median [80 % CI] | R_WL median [80 % CI] | P(G<0.85) | P(0.85–0.96) | P(0.96–1.05) | P(G>1.05) | **P(R>1)** | MMWR band |
|---|---|---|---|---|---|---|---|---|---|
| terminal vs prior week | cases | **0.892** [0.758, 1.050] | 0.769 [0.504, 1.111] | 0.37 | 0.33 | 0.20 | 0.10 | **0.200** | Likely declining |
| terminal, **mirror-only** | cases | 0.884 [0.722, 1.075] | 0.752 [0.438, 1.166] | 0.42 | 0.26 | 0.18 | 0.14 | **0.234** | Likely declining |
| terminal vs prior week | deaths | **0.848** [0.694, 1.035] | 0.680 [0.388, 1.076] | 0.50 | 0.27 | 0.15 | 0.08 | **0.152** | Likely declining |
| **peak week vs terminal week** | cases | **0.895** [0.818, 0.978] | 0.775 [0.620, 0.953] | 0.26 | 0.57 | 0.17 | 0.00 | **0.041** | **Declining** |
| **peak week vs terminal week** | deaths | **0.847** [0.760, 0.942] | 0.677 [0.508, 0.874] | 0.52 | 0.43 | 0.06 | 0.00 | **0.013** | **Declining** |
| multi-week artifact-immune | cases | 0.981 [0.934, 1.029] | 0.958 [0.858, 1.063] | 0.00 | 0.32 | 0.67 | 0.02 | **0.331** | Not changing |
| multi-week artifact-immune | deaths | 0.986 [0.931, 1.043] | 0.970 [0.852, 1.094] | 0.00 | 0.29 | 0.64 | 0.07 | **0.393** | Not changing |

The decisive row is the **two-week span from the peak week to the terminal week**: both metrics fall in the MMWR **"Declining"** band with 80 % intervals for R entirely below 1 (cases upper bound 0.953; deaths 0.874). Last week the corresponding classification was *"Not changing"* for both. Two weeks of data over a two-week span is a far stronger basis than one week over one week, and it is the single largest evidential change in this run.

**Weekly volatility (calibration input):** innovation SD of weekly log-growth over the last 10 ratios (the mature phase; the whole-series figure of 0.24/0.50 is inflated by the tiny early counts) is **0.134 (cases)** and **0.186 (deaths)**; lag-1 autocorrelation +0.23 and +0.61. The terminal week's ln(0.913) = −0.091 is 0.68 σ for cases; the fortnight's cumulative ln(0.881×0.913) = −0.217 is **1.15 σ** (independent-weeks scaling). For deaths the fortnight is −0.294 = **1.11 σ**. Still not overwhelming — but this is the **first time in the outbreak that two consecutive weekly ratios have both fallen below 0.96** for either metric (the only earlier sub-0.96 week was 2026-06-21, isolated).

### 3.5 Deaths

```
wk end 2026-07-12   28.29 /d   x1.399
wk end 2026-07-19   35.43 /d   x1.253
wk end 2026-07-26   38.71 /d   x1.093
wk end 2026-08-02   38.57 /d   x0.996
wk end 2026-08-09   43.43 /d   x1.126
wk end 2026-08-16   51.64 /d   x1.189    <- OUTBREAK PEAK
wk end 2026-08-23   43.93 /d   x0.851
wk end 2026-08-30   38.50 /d   x0.876    <- 6 of 7 days observed (no 08-30 death value)
```

- **Reconstruction-free block:** 45.29 → 36.67/day, ×0.810/wk, R_WL 0.603, halving 23 d.
- **Artifact-immune multi-week:** 40.44 → 38.43/day, ×0.986/wk, R_WL 0.970.
- **Log-linear (excl contaminated):** last 14 d ×0.879/wk (R 0.74); last 21 d ×0.870, **CI [−0.0353, −0.0046] excludes zero**; last 28 d ×0.917, **CI [−0.0227, −0.0019] excludes zero**; last 35 d ×1.012. Two windows now exclude zero on the *negative* side — last week the only CI excluding zero was positive.
- **Cori Rt (14-d):** 1.282 (08-14) → 1.262 → 1.258 (08-20) → 1.150 (08-23) → **0.991 (08-26) → 0.938 (08-29)**. Crossed below 1 three days before the case series did.
- **Change points:** from 2026-07-01 and 07-08 the split is **2026-08-13**, r +0.0218 → **−0.0135** (R 1.37 → 0.81), F = 11.66, **p = 0.0001**, and it is *stable at both minimum segment lengths* — unlike the case series. From 07-15 with min-seg 8 the split is 08-19, R 1.23 → 0.96, p = 0.0008.
- **Banked mortality at 2026-08-28:** 5,945 cases, 2,862 deaths, 1,327 recovered → **1,756 unresolved (29.5 %)** at a **68.3 % CFR among resolved** outcomes; naive CFR 48.1 %.

**Outcome-ascertainment check — this week the registration confound has eased.**

| block | cases/d | deaths/d | recoveries/d | **resolved/d** | resolved ÷ cases | unresolved pool |
|---|---|---|---|---|---|---|
| 08-05 → 08-11 | 84.71 | 46.71 | 20.29 | **67.00** | 0.79 | +17.7/d |
| 08-11 → 08-15 | 94.75 | 49.25 | 30.50 | **79.75** | 0.84 | +15.0/d |
| 08-16 → 08-22 | 81.29 | 45.29 | 22.86 | **68.14** | 0.84 | +13.1/d |
| 08-23 → 08-28 | 71.83 | 36.67 | 21.17 | **57.83** | 0.81 | +14.0/d |

Last week's read was that deaths and recoveries fell *together* while cases held up — a registration-throughput signature that discounted the apparent death decline. **That is no longer the pattern.** Deaths, recoveries and confirmations are now all falling in step, and the resolved-to-case ratio has been essentially stable at 0.79–0.84 for four blocks. The death decline is therefore *not* chiefly a registration artifact this week; it moves with the case decline as it should. The residual upside artifact is the unresolved pool, still growing at +14/day and now 1,756 strong at a 68.3 % resolved-CFR — a live source of death backfill.

**Read: deaths peaked in the same week as cases and have declined slightly faster and with better statistical support (two log-linear CIs excluding zero, a change point stable at both segment lengths, P(R>1) = 0.013 over the two-week span). But the death series carries 39 % more weekly noise than cases, the terminal week is 6/7 days, and the unresolved pool keeps growing.** The mandated "deaths regime-change ≤ cases regime-change" ordering is applied as a coherence constraint; here it is justified by the noise and truncation, *not* by weaker evidence for a turn.

### 3.6 Confounders and leading indicators (anchors 2026-08-30 / 08-29)

| Indicator | Reading | Direction |
|---|---|---|
| **Two consecutive declining weeks, replicated repair-free** | 91.43 → 80.57 → 73.57 cases/day; 51.64 → 43.93 → 38.50 deaths/day. Mirror-only blocks ×0.884 / ×0.810. First sub-0.96 pair in the outbreak. | **The strongest single force, and the reason `peak_decline` rises to 0.29.** |
| **Cori Rt below 1 for the first time** | cases 1.206 → 0.923 over nine days; deaths 1.258 → 0.938. Fired on the prior run's own pre-registered schedule. | Confirms the turn (with a built-in lag). |
| **MMWR band over the two-week span: "Declining"** | P(R>1) = 0.041 (cases), 0.013 (deaths); 80 % CIs entirely below 1 | Strong for `peak_decline`. |
| **Suspects in isolation — a NEW outbreak record, still rising** | 808 (08-22), 792, 770, 843, **896 (08-28, record)**. Block means 697 → 646 → 771.5 → **821.8**. | **The strongest counter-signal.** Occupancy is ascertainment-independent of the lab pipeline. It has now risen through two consecutive blocks *while* confirmations fell 20 %. |
| **Confirmations per occupied isolation bed** | 0.107 (08-01…04) → 0.161 (08-08…11) → 0.115 (08-15…20) → **0.085 (08-22…28)** | **Ambiguous and unresolvable in-repo.** Either case-finding widened (so the falling confirmations are a *genuine* decline seen through a wider net — supports `peak_decline`) **or** the confirmation pipeline is congested and confirmations lag true incidence (supports `reacceleration`). This is the Liberia mechanism (PMC6675925). The two series that would settle it are 27–28 days stale. |
| **The decline flattened inside the terminal week** | cases 70.0/d (08-22…26) → **76.5/d (08-26…30)**, ratio 1.093; deaths 37.67 → 39.00/d, ratio 1.035. The 5 d vs 5 d and 4 d vs 4 d case splits give ×1.209 and ×1.168; the 10-day log-linear slope is **+0.0152/d**; an 8-day-minimum change-point search finds an *upward* break at 08-22 (p = 0.013). | **The leading `plateau` argument.** Consistent with an EVD shoulder (NEJM 2016: 10 months up, 18 months down). |
| **Multi-week artifact-immune comparison** | ×0.981/wk (cases), ×0.986/wk (deaths) over 26–27 days; MMWR band **"Not changing"** for both | The epidemic has gone essentially nowhere for a month — supports `plateau`/`continued_trend` over a decisive collapse. |
| **Suspects under investigation (backlog)** | **14,673 on 2026-08-05 — 27 days stale.** Last observed slope ×1.196/week | **The main unmeasurable upside.** A ~14,700-strong pipeline last seen growing keeps a 07-22-style batch dump plausible in any week. |
| **Suspected-case inflow** | **series ENDS 2026-08-04 at 270 — 28 days stale** | Corroboration unavailable for a fifth consecutive run. |
| **Outcome ascertainment** | resolved/cases stable at 0.79–0.84 across four blocks; unresolved 1,756 (29.5 %) growing +14/day; CFR among resolved 68.3 % | Registration confound **eased** vs last week (helps the death decline read); backfill risk persists (holds death `reacceleration` at 0.17–0.18). |
| **Dispersion of daily case increments** | 4.58 (08-01…04) → 5.96 (08-10…15) → **2.39 (08-16…22)**; too few consecutive-day pairs after 08-22 | Last week's "exactly Poisson, index 0.98" ceiling signature **weakened** once 08-22's +56 entered the window — it was partly a short-window artifact. Reduces, but does not remove, the ceiling hypothesis. |
| **Scraper fragility remains chronic** | 10 of the last 19 days fallback-scraped with unusable labels, including one tile swap (08-21) and four days with no case value at all (08-23, 08-27, 08-29) or no death value (08-30) | **Persistent two-way artifact risk.** Mitigated by the mirror advancing 08-20 → 08-28, the largest advance yet. |
| **Right-truncation** | week ending 08-30 is complete for cases (7/7) and 6/7 for deaths. The week ending 08-23 was read at 87.4/day on 5 of 7 days last week and **completed at 80.57/day** — a −8 % revision | **Partial weeks in this series have twice now run HIGH, not low** (08-16 read 94.0 → completed 91.4; 08-23 read 87.4 → completed 80.6). If anything the terminal week may complete lower still. |
| **No formal supersession** | `outdated_INSP_reports.csv` unchanged at 3 rows | INSP corrects by same-week backfill more often than by republication. |
| **Regime-duration base rate in this outbreak** | June: 4 flat weeks. Late June–mid Aug: 7 growth weeks. Current declining stretch: **2 weeks old** | Regimes here run ~4 weeks; a 2-week-old decline is young but no longer novel. |
| **Conflict as a decline-reverser** | documented for DRC EVD 2018–2020 (PNAS 2019); nothing in `data/processed/` observes security conditions | Structural argument for keeping `reacceleration` ≥ 0.16. |
| **No licensed BDBV vaccine or therapeutic** | Ervebo is *Zaire*-specific | No ring-vaccination lever → **long shoulders are the realistic default**, a structural argument for `plateau`/`continued_trend` over a fast `peak_decline` |

### 3.7 Forward simulation and the departures from it

**Forward regime simulation** (400,000 paths): `g_{t+1} = μ + 0.5(g_t − μ) + ε`, ε ~ N(0, σ²) with σ = 0.130 (cases) / 0.160 (deaths) from the measured mature-phase innovation volatility; `g_0` ~ N(log 0.90, 0.09) for cases and N(log 0.85, 0.105) for deaths, widths taken from the §3.4 intervals; `μ` ~ N(log 0.94, 0.11) for cases and N(log 0.93, 0.12) for deaths — centred on a **slow post-peak shoulder**, per NEJM 2016 and the absence of a BDBV vaccine, and wide enough to span both a consolidating decline and a stall. Reporting overlay on the observed local factor and level: iid N(0, 0.05²), plus a **batch dump** (p = 0.08/week, ×1.20–1.60) and a **reporting deficit** (p = 0.10/week, ×0.72–0.88) — both modes directly observed in this series (07-22 and 08-08). Endpoint classification uses the §2.1 rules.

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases: continued / plateau / peak_decline / reaccel | 0.29 / 0.23 / 0.26 / 0.22 | 0.34 / 0.21 / 0.24 / 0.21 | 0.36 / 0.21 / 0.24 / 0.20 | 0.37 / 0.21 / 0.23 / 0.19 |
| deaths | 0.26 / 0.19 / 0.35 / 0.20 | 0.32 / 0.17 / 0.31 / 0.20 | 0.35 / 0.17 / 0.29 / 0.19 | 0.36 / 0.17 / 0.28 / 0.19 |

Sensitivity to the reversion level μ (cases, cont/plat/peak/reac):

| μ | +1 | +4 |
|---|---|---|
| log 0.88 — decline consolidates | 0.30 / 0.20 / 0.33 / 0.17 | 0.39 / 0.16 / 0.34 / 0.12 |
| **log 0.94 — baseline shoulder** | **0.29 / 0.23 / 0.26 / 0.22** | **0.37 / 0.20 / 0.23 / 0.19** |
| log 1.00 — decline stalls flat | 0.27 / 0.25 / 0.21 / 0.27 | 0.32 / 0.23 / 0.15 / 0.29 |

**Three deliberate departures in the final numbers.**

1. **`peak_decline` is allowed to rise across horizons** (cases 0.24 → 0.29) where the simulation has it mildly falling. The simulation's decline is mechanically eroded by mean reversion toward μ; but the response is now 3½ months old, DRC EVD Rt has historically settled near 0.9 once a response matures, both metrics' Rt have crossed below 1, and a banked pool of 1,756 cases is resolving at ~58/day. Consolidation over three to four weeks is more likely than a memoryless AR(1) allows. It is nevertheless capped at 0.29 because EVD tails are long and there is no vaccine lever.

2. **`reacceleration` is trimmed from ~0.20 to 0.17–0.18 (cases).** The simulation's dump/deficit overlay plus the 1.06 threshold is generous given that both metrics are now decisively sub-1 on the two-week span (P(R>1) = 0.04 / 0.01). It is held well above the simulation-free "epidemic is declining, so growth is unlikely" intuition because of four specific, documented forces: record isolation occupancy with confirmations-per-bed at 0.085; a 14,700 investigation backlog unobserved for 27 days with a batch-dump precedent; the risk-averse-R argument that a national R of 0.75–0.92 understates resurgence hazard under health-zone heterogeneity (Parag 2023, E signals 2–12 days earlier than R); and the PNAS finding that conflict reverses declining EVD trajectories in exactly this region.

3. **`continued_trend` is raised at +1 (0.35 vs the simulation's 0.29) and `plateau` slightly at +1/+2.** The +1 horizon is **7–8 days from the anchor — about half of one EVD generation interval (15.3 d)** — so under Parag & Donnelly (2022) very little genuinely new transmission information can land, and the near-term default is that the currently-reported regime is what gets reported. The terminal-week flattening (×1.09 over the last four days) pushes the same way for `plateau`.

### 3.8 Balance of forces, DRC

**Toward `peak_decline`**
- Two consecutive declining weeks in both metrics — the first sub-0.96 pair in the outbreak — replicated on repair-free mirror endpoints (×0.884 cases, ×0.810 deaths).
- Cori Rt below 1 for the first time, in both metrics, on the prior run's pre-registered schedule.
- MMWR band "Declining" over the peak-to-terminal span, with 80 % R intervals entirely below 1.
- The case change point's post-break slope has flipped negative (R 1.46 → 0.94, p = 0.0001); the death change point at 08-13 (R 1.37 → 0.81, p = 0.0001) is stable at both minimum segment lengths.
- Two death log-linear windows now have CIs excluding zero on the negative side.
- Deaths, recoveries and confirmations are falling *together* — the registration confound that discounted last week's death read has eased.
- Partial weeks in this series have recently completed **lower** than first read, twice.
- The response is 3½ months old; mature DRC EVD responses settle near R ≈ 0.9.

**Toward `continued_trend` (the shallow decline simply grinds on)**
- The point estimates for both metrics (×0.89, ×0.85) sit squarely inside the band.
- No licensed BDBV vaccine → no truncation lever → long, shallow shoulders are the structural default (West Africa: 10 months up, 18 months down).
- At +1, under one generation interval of new information can arrive.
- The multi-week artifact-immune slope is only −2 %/week.

**Toward `plateau` (the decline stalls at ~73–78 cases/day)**
- The decline flattened inside the terminal week: cases 70.0 → 76.5/day; deaths 37.7 → 39.0/day; the 10-day log-linear slope is **positive**; the 4-day and 5-day splits give ×1.17 and ×1.21.
- An 8-day-minimum change-point search finds a significant **upward** break at 2026-08-22 (p = 0.013).
- The month-long comparison is "Not changing" for both metrics.
- Record isolation occupancy suggests the response is still handling as much suspected disease as ever.
- This outbreak already ran a 4-week flat regime in June.

**Toward `reacceleration`**
- Isolation occupancy at an outbreak record (896) and rising through two consecutive blocks while confirmations fell 20 %; confirmations per occupied bed down to 0.085 from 0.161 three weeks ago.
- The ~14,700 investigation backlog, unobserved for 27 days, last seen growing at ×1.20/week; the 07-22 batch-dump precedent (+295 excess cases in a day).
- National aggregation hides between-health-zone Rt heterogeneity; the risk-averse reproduction number exceeds the standard R exactly in that case, and signals resurgence 2–12 days sooner.
- Conflict is documented to reverse declining EVD trajectories in this region (PNAS 2019), and nothing in the repository observes security conditions.
- Chronic scraper fragility can manufacture an apparent surge as easily as an apparent dip.
- Death-specific: 1,756 unresolved confirmations at a 68.3 % resolved-CFR with outcome registration running 14/day behind confirmation.

**Net.** `continued_trend` is the modal single regime at every horizon for both metrics, but only just — 0.32–0.35 for cases. `peak_decline` becomes the second-largest regime from +2 onward for cases and is second at every horizon for deaths. `any_substantial_change` sits at **0.65–0.68** (cases) and **0.62–0.65** (deaths): the honest description of an epidemic whose peak is established but whose descent has visibly hesitated in its second week.

**DRC probabilities**

| metric | horizon | horizon_date | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|---|---|
| cases | +1 | 2026-09-06 | **0.35** | 0.24 | 0.24 | 0.17 | **0.65** |
| cases | +2 | 2026-09-13 | **0.33** | 0.22 | 0.27 | 0.18 | **0.67** |
| cases | +3 | 2026-09-20 | **0.32** | 0.21 | 0.29 | 0.18 | **0.68** |
| cases | +4 | 2026-09-27 | **0.33** | 0.21 | 0.29 | 0.17 | **0.67** |
| deaths | +1 | 2026-09-06 | **0.38** | 0.16 | 0.29 | 0.17 | **0.62** |
| deaths | +2 | 2026-09-13 | **0.36** | 0.15 | 0.31 | 0.18 | **0.64** |
| deaths | +3 | 2026-09-20 | **0.35** | 0.15 | 0.32 | 0.18 | **0.65** |
| deaths | +4 | 2026-09-27 | **0.36** | 0.15 | 0.32 | 0.17 | **0.64** |

Deaths carry lower `any_substantial_change` than cases at every horizon (lag constraint, honoured exactly), but a **higher `peak_decline`** component throughout — because the death evidence for a consolidating decline is stronger (two CIs excluding zero, a segment-length-stable change point, P(R>1) = 0.013) while the death `plateau` case is weaker (the death curve flattened only ×1.035 in the terminal week versus ×1.093 for cases). Both `continued_trend` and `any_substantial_change` are deliberately **non-monotone** across +1→+4, easing back at +4 as mean reversion into a shoulder becomes the modal single path.

---

## 4. Uganda — evidence and arithmetic

### 4.1 State at anchor (2026-07-28) — unchanged for a fifth consecutive run

- Cumulative confirmed **20**; deaths **2**; recoveries **18**; **current admissions 0**; **active contacts under follow-up 0**; **821 of 831** listed contacts completed 21-day follow-up.
- Days with new confirmed cases: 05-15 (1), 05-24 (3), 05-25 (2), 05-26 (1), 05-29 (2), 06-02 (6), 06-04 (1), 06-05 (3), **06-21 (1)**. Nothing since.
- **37 days of observed zero incidence to the anchor; 72 days from the last case to `forecast_date`.**
- **06-21 + 42 d = 2026-08-02** — the WHO end-of-outbreak threshold was crossed **30 days before `forecast_date`**.
- **06-21 + 63 d = 2026-08-23** — the *preliminary cessation* threshold of the quantitative framework (PMC8024054) was crossed 9 days ago.
- **06-21 + 132 d = 2026-10-31** — the date at which that framework puts end-of-outbreak confidence above 95 %. **Not yet reached**, and outside all four horizons.
- Split **15 imported / 5 local** — importation from DRC is the dominant mechanism, not sustained domestic transmission.
- Surveillance at the last update: 604 alerts (594 verified), 3,525 persons tested, 5,465 travellers screened.
- **The dashboard has still not advanced.** `dashboard_as_of_date` remains 2026-07-28; `dashboard_updated_relative` has moved 7 → 10 → 21 → 28 → **35 days ago** across five runs. The 07-21 and 07-28 snapshot rows are identical on every field except `total_persons_tested` (2,482 → 3,525). This is now a **35-day blind gap**.

**Read: quiescent, past both the 42-day and 63-day closure thresholds but short of the 132-day >95 % confidence mark, with a widening information gap.** For a chain in this state the salient regime change is `reacceleration` (renewed sustained transmission), not plateau or peak.

### 4.2 Importation / renewal hazard arithmetic

- Overall: 15 imported cases over the 74-day series = 0.203/day, but importation is entirely front-loaded (nothing since 06-21).
- Quiescent-period estimate, Jeffreys posterior given **0 events in the 37 observed zero days**: λ = 0.5/37 = **0.01351/day**.

| horizon | days from forecast_date | P(≥1 new case) from forecast_date | days from anchor | P(≥1) from anchor | P(chain still transmitting at horizon) |
|---|---|---|---|---|---|
| +1 (09-06) | 5 | 0.065 | 40 | 0.418 | 0.104 |
| +2 (09-13) | 12 | 0.150 | 47 | 0.470 | 0.118 |
| +3 (09-20) | 19 | 0.226 | 54 | 0.518 | 0.129 |
| +4 (09-27) | 26 | 0.296 | 61 | 0.561 | 0.140 |

The from-anchor column includes the 35-day blind gap, allowing for a case that has already occurred but is not yet in the repository. The 0.25 conversion to "a chain still transmitting" is anchored on Uganda's realised 5-local : 15-imported split and on 821/831 contacts having completed follow-up with 0 active contacts.

**Two adjustments in opposite directions this week.** (i) DRC's cross-border pressure has fallen for the first time — the epidemic next door is past its peak and down 20 % from it — which is a genuine downward revision to importation pressure. (ii) Against it, the blind gap has widened from 28 to 35 days.

Crucially, **P(≥1 case) ≠ P(reacceleration)**. Each horizon is an endpoint snapshot: a single imported case detected and ring-fenced inside the window nets to `plateau` (a low non-zero level) or reverts to `continued_trend` (back at zero); a blip knocked down nets to `peak_decline`. Only a *sustained* renewed chain still transmitting at the horizon counts as `reacceleration`, so the final `reacceleration` values sit at roughly 0.5× the "chain still transmitting" column.

### 4.3 Balance of forces, Uganda

**Toward `reacceleration`**
- The DRC epidemic remains large in level (~74 confirmed/day) and has already exported 15 cases to Uganda.
- 15 of Uganda's 20 cases were imported; travel volumes are substantial (5,465 screened).
- 18 survivors — EVD persistence in immune-privileged sites has seeded flare-ups months to years after apparent control.
- Documented EVD flare-ups occurred **51, 68, 78 and 80 days after end-of-outbreak declarations** (PMC8024054); Uganda is 72 days from its last case and 30 days past the 42-day rule, squarely inside that window. The 132-day >95 %-confidence date is 2026-10-31, beyond every horizon here.
- No licensed BDBV vaccine to protect responders or rings.
- **The dashboard is 35 days stale** — a recent event would not appear in the repo. This is the main reason +1 is not lower.

**Toward continued quiescence**
- 72 days > the 42-day WHO threshold and > the 63-day preliminary-cessation threshold, with zero known cases.
- Zero active contacts, zero admissions, 821/831 follow-ups completed — no known live chain anywhere.
- Testing rose between the two snapshots (2,482 → 3,525 persons tested) while cases stayed at 20, so the zeros are informative rather than a reporting vacuum.
- **DRC has peaked and is declining**, so importation pressure is falling for the first time in this outbreak.

**Net:** `continued_trend` (stay at zero, plausibly with a formal closure inside the window) dominates and is set **slightly stronger at matched calendar dates** than last week — 0.89 vs 0.88 at 2026-09-06, 0.88 vs 0.86 at 09-13, 0.87 vs 0.85 at 09-20 — because seven further days have elapsed with zero cases (72 total, 30 past the WHO threshold, 9 past the 63-day threshold) and DRC is now declining rather than merely crested. The gain is deliberately held to +0.01/+0.02 because the blind gap widened to 35 days and the documented flare-up window (51–80 days post-declaration) is exactly where Uganda now sits. Nothing is set to 0.00.

**Uganda probabilities**

| metric | horizon | horizon_date | continued_trend | plateau | peak_decline | reacceleration | any_substantial_change |
|---|---|---|---|---|---|---|---|
| cases | +1 | 2026-09-06 | **0.89** | 0.05 | 0.01 | 0.05 | **0.11** |
| cases | +2 | 2026-09-13 | 0.88 | 0.05 | 0.01 | 0.06 | **0.12** |
| cases | +3 | 2026-09-20 | 0.87 | 0.05 | 0.01 | 0.07 | **0.13** |
| cases | +4 | 2026-09-27 | 0.86 | 0.05 | 0.02 | 0.07 | **0.14** |
| deaths | +1 | 2026-09-06 | **0.97** | 0.01 | 0.01 | 0.01 | **0.03** |
| deaths | +2 | 2026-09-13 | 0.96 | 0.01 | 0.01 | 0.02 | **0.04** |
| deaths | +3 | 2026-09-20 | 0.95 | 0.01 | 0.01 | 0.03 | **0.05** |
| deaths | +4 | 2026-09-27 | 0.94 | 0.02 | 0.01 | 0.03 | **0.06** |

Uganda deaths are held well below Uganda cases: a death requires a new case first plus ~7.5 days to a fatal outcome, and Uganda's realised CFR is 2/20 = 10 % (18 recoveries) versus DRC's 48.1 % — reflecting early detection and supportive care in a chain under active management throughout.

---

## 5. Confounder assessment — could the *decline* read itself be an artifact?

| candidate artifact | assessment |
|---|---|
| **A reporting deficit in the terminal weeks (the 08-08 failure mode repeating)** | **Largely excluded.** That episode required a multi-day reporting gap; **every calendar day 08-17…08-30 carries a report**, and the decline replicates on mirror-only endpoints (08-15 → 08-22 → 08-28) needing no repair. Residual risk is priced by the negative arm of the two-sided reallocation. |
| **The tile repair fabricating the decline** | **Excluded, and it works the other way.** Dropping the forced 08-30 tile and reading mirror-only gives ×0.884/week for cases versus ×0.913 with it. The repair makes the decline *shallower*. Same for deaths (×0.810 mirror-only vs ×0.876 including the forced 08-29 tile). |
| **Right-truncation of the terminal week** | Cases: none — the week ending 08-30 is complete (7/7). Deaths: 6/7 (no 08-30 value), handled on a per-day rate basis. And this series' partial weeks have twice recently completed **lower** than first read (08-16: 94.0 → 91.4; 08-23: 87.4 → 80.6), so truncation bias here is, if anything, in the direction of *more* decline. |
| **A confirmation-throughput ceiling / triage congestion masquerading as a decline** | **The largest live confounder — but weaker than last week.** Isolation occupancy at a record 896 with confirmations per bed at 0.085 is consistent with a congested pipeline. Against it: a *ceiling* produces a flat, pinned series, not a 20 % fall; and the dispersion signature that supported the ceiling last week (index 0.98) has risen to 2.39 once 08-22 entered the window. It cannot be settled in-repo because the suspect-inflow and backlog series are 27–28 days stale. Weighted into `reacceleration` (0.17–0.18) and into the raised `continued_trend`, not into `peak_decline`. |
| **The peak week being artificially high rather than the terminal weeks low** | **Partly true.** The 08-10…08-15 block contains the residual of the 08-09 catch-up (resolved outcomes 79.75/day, ~17 % above the 67–68/day either side). That inflates the denominator of the peak-to-terminal ratio. Correcting for it makes the true decline shallower — an argument for `plateau`/`continued_trend` over `peak_decline`, and one reason `peak_decline` is capped at 0.29. |
| **A batch dump inside the terminal fortnight** | None visible. Daily case increments 08-16…08-22: 76, 84, 103, 82, 85, 83, 56; the terminal 2-day means are 71, 71, 75.5, 77.5 — no spike. |
| **The terminal flattening being itself an artifact** | **Possible in both directions.** 08-27 and 08-29 have no case value, so the last four days rest on two anchors (mirror 08-28 = 5,945 and forced tile 08-30 = 6,100). If either is high, the flattening is overstated and the decline is steeper than read. This is why `plateau` is not raised above 0.24. |
| **De-spiking mis-specification** | This run's symmetric ±5-day median baseline gives a 07-22 excess of **295 cases / 199 deaths**, within 2 % of the 289 / 197 that the five previous runs in this repository obtained independently. It sits five weeks before the anchor and cannot drive the current read. |
| **Change-point over-fitting at the series end** | Explicitly handled: every search is run at min segment 8 **and** 11 days. The case series' terminal "upward break at 08-22" appears only at min segment 8 and is reported as an artifact-with-signal; the death break at 08-13 is stable at both and is treated as real. |

**Conclusion.** The decline read rests on two complete weekly rates, repair-free mirror endpoints at both ends of the fortnight, a gap-free anchor period, agreement across both metrics and every ≥6-day split, and the independent crossing of a lagging Rt estimator below 1. It is materially more robust than any previous turn signal in this outbreak. **The residual risk is concentrated in (i) confirmation capacity, which the repository can no longer measure, and (ii) whether the descent has already stalled — for which there are four days of suggestive but thin evidence.**

---

## 6. Material revisions versus the 2026-08-25 prior

Comparing at **matched calendar dates** (the prior's +2/+3/+4 are this run's +1/+2/+3):

| date | metric | prior `continued` | now | prior `plateau` | now | prior `peak_decline` | now | prior `any` | now |
|---|---|---|---|---|---|---|---|---|---|
| 2026-09-06 | DRC cases | 0.28 | **0.35** | 0.30 | **0.24** | 0.26 | **0.24** | 0.72 | **0.65** |
| 2026-09-13 | DRC cases | 0.25 | **0.33** | 0.30 | **0.22** | 0.30 | **0.27** | 0.75 | **0.67** |
| 2026-09-20 | DRC cases | 0.24 | **0.32** | 0.29 | **0.21** | 0.32 | **0.29** | 0.76 | **0.68** |
| 2026-09-06 | DRC deaths | 0.30 | **0.38** | 0.27 | **0.16** | 0.24 | **0.29** | 0.70 | **0.62** |
| 2026-09-13 | DRC deaths | 0.27 | **0.36** | 0.28 | **0.15** | 0.27 | **0.31** | 0.73 | **0.64** |
| 2026-09-20 | DRC deaths | 0.26 | **0.35** | 0.27 | **0.15** | 0.29 | **0.32** | 0.74 | **0.65** |
| 2026-09-06 | Uganda cases | 0.88 | **0.89** | 0.05 | 0.05 | 0.01 | 0.01 | 0.12 | **0.11** |
| 2026-09-20 | Uganda cases | 0.85 | **0.87** | 0.05 | 0.05 | 0.02 | 0.02 | 0.15 | **0.13** |

**`any_substantial_change` falls 7–9 points for DRC — and this is not a retreat from last week's call, it is its consequence.** Last week's `plateau`/`peak_decline` mass was a bet that the growth regime was ending. That bet paid: the outbreak peaked in the week ending 08-16 and has declined for two weeks. The reference trajectory has therefore moved *with* the evidence, and the change that was being forecast has now largely **happened**. What remains to be forecast is whether the new declining regime persists — and the point estimates say it plausibly will, so `continued_trend` recovers.

What actually changed in the evidence:

| | prior run (anchors 08-21 / 08-22) | this run (anchors 08-30 / 08-29) |
|---|---|---|
| de-spiked weekly rate ratio, cases | ×0.956 (5 of 7 days) | ×0.881 then **×0.913** — two complete declining weeks; the 08-23 week revised **down** from 87.4 to 80.6/day |
| governing growth estimate, cases | R_WL 0.79 terminal / 1.14 multi-week | **R_WL 0.75–0.82 terminal / 0.96 multi-week** — the multi-week estimate has crossed below 1 |
| 14-day log-linear r, cases | −0.0025/d | **−0.0128/d** |
| MMWR band over the governing span, cases | *Not changing* (P(R>1) = 0.346) | **Declining** (P(R>1) = 0.041, two-week span) |
| MMWR band, deaths | *Not changing* (P(R>1) = 0.403) | **Declining** (P(R>1) = 0.013) |
| Cori Rt, cases | 1.205, pinned for three weeks | **0.923 — below 1 for the first time** |
| Cori Rt, deaths | 1.266 | **0.938** |
| case change point post-break slope | +0.0075/d (R 1.12) | **−0.0037/d (R 0.94)**, p = 0.0001 |
| GGM p, cases | 0.76 (sub-exponential growth) | **p → 0 boundary** — the ascending-phase model has no ascent left to fit |
| isolation occupancy | 771.5 block mean, record 837 | **821.8 block mean, new record 896** — still rising |
| confirmations per occupied bed | 0.115 | **0.085** |
| dispersion index, recent block | 0.98 ("exactly Poisson" ceiling signature) | **2.39** — the ceiling signature weakened |
| outcome ascertainment | resolved fell 80.8 → 68.1/d while cases held — registration confound | **resolved, deaths, recoveries and cases all falling together; resolved/cases stable at 0.79–0.84** — confound eased |
| mirror advance | 08-11 → 08-20 | **08-20 → 08-28** (largest yet) |

**Lesson carried forward and applied.** The 08-11 run over-read a partial terminal week astride a reporting gap; the 08-25 run therefore demanded repair-free replication and got it, but discounted the result to a plateau because one week is ≈1 σ. This run has **two complete weeks, both metrics, a repair-free replication that is steeper than the repaired one, a gap-free fortnight, and an independent lagging estimator crossing 1** — so the peak is taken as established. The same scepticism is now turned on the *decline*: the four-day flattening is reported prominently, `peak_decline` is capped at 0.29, and `reacceleration` is kept at 0.17–0.18 despite a sub-1 Rt.

---

## 7. Leading indicators to watch

1. **Does the week ending 2026-09-06 come in below ~73 cases/day de-spiked?** A third consecutive declining week would consolidate `peak_decline` and push it above `continued_trend` at +2 and +3. A reading of 73–80/day confirms the shoulder and would raise `plateau` toward 0.30. **Above ~82/day means the descent has stalled or reversed** and `reacceleration` should roughly double. Check first whether the case tile is scraped at all — it was missed on 08-23, 08-27 and 08-29.
2. **Isolation occupancy (821.8 block mean, record 896 on 08-28).** The cleanest ascertainment-independent discriminator available. A fall back below ~750 while confirmations keep falling corroborates a genuine turn. **Sustained readings above 850 with confirmations still falling would make the congestion hypothesis the leading explanation** and imply reported cases will step up when the pipeline clears.
3. **Confirmations per occupied bed (0.085, down from 0.161 three weeks ago).** A continued fall means the two series are diverging further and the reported decline is increasingly suspect; a stabilisation or rise means the decline is being seen through a stable net.
4. **The suspected-case inflow and investigation-backlog series (stale since 2026-08-04 / 08-05, now 27–28 days).** Still the most valuable single piece of new information available anywhere in this system: a falling backlog with falling confirmations means the pipeline is clearing and the decline is real; a backlog still growing at ×1.20/week directly supports the congestion hypothesis and keeps a batch dump likely.
5. **Whether the terminal-week flattening persists.** The last four days ran at 76–78 cases/day against a week mean of 73.6. If the first days of September come in at 75–80/day, this is a shoulder and `plateau` should overtake `peak_decline`; if they come in at 65–70/day, the flattening was an artifact of the two interpolated days and `peak_decline` should rise toward 0.35.
6. **Cori Rt staying below 1.** It crossed on 08-27 (cases) and 08-26 (deaths). Because it lags, a bounce back above 1.05 within two weeks would be strong evidence the crossing was driven by the reporting artifacts above rather than by transmission.
7. **Outcome ascertainment (resolved 57.8/day vs cases 71.8/day; 1,756 unresolved, 29.5 %).** A rebound in registered deaths would show the terminal death dip was backfill lag; continued proportionality keeps the death decline read intact.
8. **Sitrep parse integrity.** 10 of the last 19 days were fallback-scraped with unusable labels, including a swap and four days missing a case or death value. Watch whether the GitHub mirror (`INRB-UMIE/BDBV2026-Data`, now at 2026-08-28) keeps pace — it is the only channel needing no repair.
9. **Uganda:** any single new confirmed case; any non-zero "active contacts under follow-up"; **whether the dashboard resumes updating at all** (35 days stale); and whether a formal end-of-outbreak declaration (eligible since 2026-08-02) is issued — which would remove Uganda from the affected-country list in a future run. Note the enhanced-surveillance window runs to 2026-10-31 on the 132-day criterion.

## 8. Key uncertainties

- **Has the descent already stalled?** Four days of data (76–78 cases/day against a 73.6 week mean, plus ×1.17–1.21 on the 4-day and 5-day splits and a positive 10-day log-linear slope) say the decline paused in the last week of August. Two of those four days are interpolated between mirror and forced-tile anchors, so this is the thinnest evidence in the run — but it is the difference between a shoulder and a collapse, and it is why `plateau` sits at 0.21–0.24 and `peak_decline` is capped at 0.29.
- **Is the decline a transmission decline or a confirmation bottleneck?** Isolation occupancy at an outbreak record (896) with confirmations per occupied bed at 0.085 is the classic congested-pipeline signature (Liberia, PMC6675925). Against it, a ceiling produces a flat series, not a 20 % fall. The two series that would settle it — suspect inflow and the 14,673-strong investigation backlog — have been stale for four weeks.
- **Two weeks is a short regime.** The fortnight's cumulative log-decline is 1.15 σ (cases) and 1.11 σ (deaths) of this series' mature-phase weekly volatility. It is the first sustained decline the outbreak has produced, and it replicates repair-free and across metrics, but it is two weeks old against seven weeks of growth.
- **The `continued_trend` / `peak_decline` boundary is a convention.** With `G_now ≈ 0.89`, "the shallow decline persists" and "the decline consolidates" are separated only by the 0.82 threshold in §2.1. The well-determined quantities are `any_substantial_change` and `reacceleration`; a reader who prefers a different steepness threshold can re-cut the middle two.
- **Fast and slow estimators no longer disagree** — for the first time in this outbreak, the 14-day Cori Rt (0.92 / 0.94) and the two-week block estimate (0.78 / 0.68) point the same way. That agreement is the main reason the peak is treated as established rather than provisional.
- **National aggregation hides geography.** Published DRC EVD analyses show substantial between-health-zone Rt variation, and the risk-averse reproduction number E = ΣR_j²/ΣR_j exceeds the standard national R exactly under such heterogeneity, signalling resurgence 2–12 days earlier. Nothing in `data/processed/` resolves health-zone detail — a principal reason DRC `reacceleration` is never below 0.16.
- **Conflict.** Conflict events are documented to reverse otherwise-declining EVD trajectories in exactly this region (PNAS 2019), and the repository observes nothing about security conditions.
- **The tile re-assignment is forced but not documented by the source.** Every placement is the unique one consistent with monotone bracketing, an increment cap and the cases ≥ deaths + recoveries structure; no conclusion depends on any repaired day, and the repair makes the decline shallower. The residual `634 / 749 / 777` values on 08-12…08-14 and the `39` on 08-30 remain officially unexplained.
- **No licensed Bundibugyo vaccine or therapeutic**, so the ring-vaccination lever that truncated recent DRC *Zaire* outbreaks is unavailable. Post-peak declines here should be slower and shoulders longer than in vaccine-controlled EVD — the structural argument for capping `peak_decline` below 0.30 (West Africa: ~10 months up, ~18 months down).
- **Uganda's zeros are almost certainly real** (3,525 persons tested, 594 verified alerts, 821 completed follow-ups; testing rose between snapshots while cases did not), but the dashboard has been static for 35 days, so a very recent event would not appear in the repository. A static dashboard is itself only weak evidence that nothing has happened.
- **Uganda may already be formally closed.** It became eligible for a 42-day declaration on 2026-08-02 and crossed the 63-day preliminary-cessation mark on 2026-08-23; the repo shows no declaration, so it is retained as affected. If one has been issued, the Uganda rows should be read as the probability of a *post-declaration flare-up* — for which the documented base rate is 51–80 days post-declaration, i.e. inside these horizons.
- Two-decimal rounding is applied after the coherence constraints, so all identities hold exactly at the ±0.01 tolerance.

## 9. Self-check (run by `scripts/write_turning_point_forecast_2026-09-01.py`, OVERALL: PASS)

- `continued_trend + any_substantial_change = 1` at every (country, metric, horizon) — **PASS** (16/16)
- `any_substantial_change = plateau + peak_decline + reacceleration` (±0.01) — **PASS** (16/16)
- all probabilities in [0,1] and strictly interior (min 0.01, max 0.97; no 0.00 / 1.00) — **PASS**
- deaths `any_substantial_change` ≤ cases `any_substantial_change` at every horizon, per country — **PASS** (DRC 0.62/0.64/0.65/0.64 ≤ 0.65/0.67/0.68/0.67; Uganda 0.03/0.04/0.05/0.06 ≤ 0.11/0.12/0.13/0.14)
- 40 rows per country, 80 total; header matches the required schema — **PASS**
- horizon dates are the four consecutive Sundays on/after `forecast_date` (2026-09-06, 09-13, 09-20, 09-27); `days_from_anchor` = 7/14/21/28 (DRC cases, anchor 08-30), 8/15/22/29 (DRC deaths, anchor 08-29), 40/47/54/61 (Uganda, anchor 07-28) — **PASS**
- no monotonicity imposed across horizons — 6 of the 20 event series are non-monotone; DRC `continued_trend` and `any_substantial_change` deliberately turn back at +4 for both metrics (cases 0.35 → 0.33 → 0.32 → 0.33; deaths 0.38 → 0.36 → 0.35 → 0.36), and DRC `reacceleration` peaks at +2/+3 — each value is an endpoint comparison against the anchor trajectory — **PASS**
- every outbreak figure traces to `data/processed/`; the 2026-08-06 row is excluded as a documented extraction artifact; the ten fallback-scraped days are re-assigned by a forced monotone-bracket + increment-cap + structural-constraint procedure whose central result is reproduced with **no repaired value at all** and is *steeper* without the repair; every imported method/parameter carries a URL in §1 — **PASS**
