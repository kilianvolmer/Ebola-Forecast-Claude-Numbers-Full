# 2026 Bundibugyo EVD outbreak — DR Congo — complete forecast set

**`forecast_date` 2026-10-13 · `anchor_date` 2026-10-10 · information cutoff 2026-10-13T01:00Z ·
one shared frame across all five CSVs · `country` = DRC only**

---

## 0. Headline

**The national curve has flattened. Reported confirmed cases have run between 448 and 504 per
week for ten days, deaths between 209 and 235, and the growth estimators that see only the most recent two-to-four
weeks read 0.98–1.01 for cases and 1.01–1.05 for deaths. The epidemic is no longer declining in aggregate: a steadily falling
Ituri (measured −9.6%/week, **50%** of incidence) is being offset almost exactly by a growing
North Kivu (**42%** and rising; measured +36.7%/week on the latest window pair, +7.8%/week on the
six-week view, **+18%/week adopted**). This round's central forecast is a shallow, decelerating
drift downward — about −8% over four weeks — but with a near-symmetric two-sided band and
`reacceleration` as the modal regime at six of eight metric × horizon cells.**

1. **The anchor is clean and dense.** 2026-10-10: **8,978 confirmed cases / 4,336 confirmed
   deaths** (in-repo). The ECDC provincial table published 2026-10-12 with data to 2026-10-10
   sums **exactly** to those two national totals, so the provincial decomposition below is
   structure laid on the repo's own numbers, not an alternative count.
2. **Trailing-7 reported cases**: 375 (09-25, trough) → 453 (10-02) → **504 (10-06, local peak)**
   → **447.5 (10-10)**. Weekly Sunday totals 475 (09-20) → 383 (09-27) → **487 (10-04)**. WHO
   DON619 quotes exactly those figures — "new weekly cases rose 2.5%, from 475 to 487" and
   "about 72 new cases per day" over the seven days to 10-06 — both of which reproduce the repo
   to the unit.
3. **Composition is the whole story and it has moved again.** Over 2026-10-03…10-10,
   Ituri **233/wk** (0.904/wk), North Kivu **196/wk** (1.367/wk on the short window pair, +7.8%/wk
   on the six-week view), other five provinces **35.5/wk** (1.207/wk). North Kivu is now **42%**
   of new cases against 24% at the end of August, and its growth front — Beni, Butembo, Katwa —
   sits on the Uganda border axis.
4. **The backtest again says α = 0: do not extrapolate the measured rate.** Pure level
   persistence beats every retention of the reactive growth estimate at every horizon for both
   metrics (pooled RMSE 0.2013 vs 0.3507 at α = 1 for cases). The residual decay at α = 0 is
   −4 to −5%/week, but it is measured over origins that all sit inside the *declining* phase, so
   it carries 40% weight against 60% on the bloc mechanism.
5. **Adopted current regime: ĝ_cases = 0.966/week (−3.4%), Rt proxy 0.925, halving 139 d;
   ĝ_deaths = 0.976/week (−2.4%), Rt proxy 0.947, halving 199 d.** Both are a weighted ensemble
   of five estimators that disagree by sign (§3.6).
6. **The 2026-10-06 prior scored well** (§2.4): +1 cases median 544 against a realised ≈ 592.5
   (log error **+0.085**, PIT 65–70th percentile), deaths 281 against ≈ 288.6 (**+0.027**, PIT
   50–55th). After the previous round's 1.6σ miss, widening the bands and calling a plateau was
   the right correction and is retained.

Published weekly-equivalent path for new confirmed cases: **450 → 442 → 430 → 419 → 413**
(−8.2% over four weeks, against last round's −13%). `continued_trend` is 0.22–0.39 and
`any_substantial_change` **0.61–0.78** everywhere. No pharmaceutical lever can move the reported
curve inside 2026-10-11 … 11-08 (§1.2 source 3).

---

## 1. Sources

### 1.1 Outbreak data — in-repo (every current-outbreak national count traces to these files)

| file | what is taken from it |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC daily cumulative confirmed cases / confirmed deaths / recovered / suspects-in-isolation, 2026-05-14 … **2026-10-10** (139 rows with cases and 139 with deaths; no row for 2026-10-03; cases/deaths blank on 2026-10-07 and 2026-10-08) |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance: the 2026-10-10 row comes from the INSP sitrep-grid fallback (`insp_fallback.needed = true`, `date = 2026-10-10`, cases 8,978 / deaths 4,336 / recovered 2,356 / isolation 945), the maintained per-indicator GitHub CSVs having not yet advanced that far |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new / cumulative confirmed cases, 2026-05-15 … 2026-07-28 — **9 report days with ≥1 new case, last on 2026-06-21**, cumulative 20; used only for the spillover exportation base rate |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda dashboard snapshot: 20 cases (15 imported, 5 local), 2 deaths, 5,465 travellers screened, `dashboard_as_of_date` 2026-07-28 |
| `data/processed/README_bdbv2026_mobility_data.md` | DRC→Uganda point-of-entry passenger volumes (7 PoEs, 4,357 mean daily passengers, Kamango/Busunga 1,308/d, Mutwanga/Mpondwe 1,047/d); the **absence** of equivalent data for any other border |
| `data/processed/outdated_INSP_reports.csv` | superseded-sitrep audit; newest entry 2026-10-05 (sitrep n°140 of 10-01 superseded by n°141) — nothing newer, so no supersession affects the last 8 days |
| `forecasts/all/*/2026-10-06_full.csv`, `reasoning/2026-10-06_all-forecast-full.md` | my own prior round — used only for scoring in §2.4, not copied |

**No current-outbreak national count in this document or in the five CSVs comes from the web or
from memory.** Web sources supply method parameters, historical analogues, qualitative response
context, and the *provincial composition* of incidence (structure, not a national count target).
**Where the web gives national totals they match the repo exactly** — ECDC 8,978 / 4,336 /
recovered 2,356 / isolation 945 as of 2026-10-10; WHO DON619 8,728 / 4,205 as of 2026-10-06 and
isolation 1,066; WHO's weekly 475 → 487 cases and 222 → 224 deaths; WHO's "about 72 new cases per
day" over the seven days to 10-06 = (8,728 − 8,224)/7 = 72.0 exactly. **Two disagreements are
recorded in §3.1.**

### 1.2 Method, parameter and context sources from the web (all accessed 2026-10-13, all published at or before the cutoff)

1. **Provincial composition at the anchor — the structural core of this round.**
   ECDC, *Ebola disease outbreak in the Democratic Republic of the Congo and Uganda*,
   https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda
   (page updated **2026-10-12 13:35**, epidemiological data **as of 2026-10-11, case data to
   2026-10-10**): **8,978 confirmed cases / 4,336 deaths / 2,356 recovered / 945 hospitalised in
   isolation** — identical to the repo anchor row — with the breakdown
   **Ituri 6,639 (3,074 deaths; 28 of 36 health zones) · North Kivu 1,883 (1,075; 17 of 34) ·
   Haut-Uélé 379 (159; 7 of 13) · Tshopo 59 (22; 7 of 23) · Bas-Uélé 13 (4) · South Kivu 3 (1) ·
   Sud Ubangi 2 (1)**; **65 of 167 health zones** in seven provinces; contact follow-up **81%**;
   EU/EEA importation risk "very low". The seven provincial figures sum to 8,978 and 4,336
   **exactly**. The matching 2026-10-02 snapshot (Ituri 6,370/2,933 · North Kivu 1,657/979 ·
   other five 415/168, also summing exactly) is recorded in
   `reasoning/2026-10-06_all-forecast-full.md` §1.2 from the same source.
   → the three-bloc decomposition (§3.4), the provincial CFR weights (§3.8) and the corridor
   weights (§8.2).
2. **The national trend, in the response's own words.** WHO Disease Outbreak News,
   *Ebola disease caused by Bundibugyo virus — Democratic Republic of the Congo*,
   https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON619 (published
   **2026-10-08**, data as of **2026-10-06**): 8,728 / 4,205, CFR 48.2%, 64 affected health zones;
   **"new weekly cases rose 2.5%, from 475 to 487, over the past three completed epidemiological
   weeks"**, weekly deaths **stable at 224 vs 222**, "about 72 new cases per day" over the
   preceding seven days; the epidemic is **"slowing in some areas and still growing in others"**;
   North Kivu CFR **57.7%**, Beni and Katwa among the most affected zones; contact follow-up
   **80.4%** on 2026-10-04 (23,741 of 29,535), against **87.6% on 09-16** and **74.7% on 09-25**;
   **of 372 deaths reported since 2026-09-25, 264 (71%) occurred in communities** and 108 in
   treatment centres; WHO risk (reassessed 2026-08-14) **very high** in DRC, **high** for
   countries sharing a land border, **low** regionally and globally.
   → the weekly series cross-check (§3.2), the community-death share in §6 and §7, and the
   neighbour-risk level in §8.
3. **Assessed intervention effect inside 2026-10-11 … 11-08: no measurable pharmaceutical effect.**
   UN News, *New Ebola vaccine trial launches as outbreak spreads in DR Congo*, 2026-08,
   https://news.un.org/en/story/2026/08/1168072; CNN/AP, *Inside the study for a remedy to fight
   Congo's deadliest Ebola outbreak*, 2026-10-04, https://www.cnn.com/2026/10/04/health/ebola-drug-trial-congo
   (via the search index); ABC News, *Moderna begins Phase 1 clinical trial of Ebola vaccine
   against strain behind DRC outbreak*,
   https://abcnews.com/Health/moderna-begins-phase-1-clinical-trial-ebola-vaccine/story?id=135365177.
   Population-level reading only: **there is no licensed vaccine and no approved specific
   treatment for Bundibugyo virus**; the vaccine candidates that exist are in **Phase 1 outside
   the DRC** (≈80 participants, Canada; a second candidate in the UK); inside the DRC the
   enrolled studies are small (**>250 participants** in the post-exposure study, **>50** in the
   treatment study) and the vaccine actually in use (Ervebo) targets a different species with
   cross-protection against Bundibugyo **unestablished**. Against a national weekly incidence of
   ~450 confirmed cases and an at-risk population in the tens of millions, **no pharmaceutical
   lever can bend the national reported curve within four weeks**; the forecast therefore
   contains **no** vaccine or therapeutic effect. The **non-pharmaceutical** response
   (case-finding, isolation, safe burial, engagement) is treated as the mechanism behind Ituri's
   −9.6%/week and is modelled as continuing there (attractor g_A∞ = 0.94) while **not yet**
   bending North Kivu (g_B∞ = 0.97, reached only slowly). *(No trial design, dosing, clinical or
   laboratory content was read into this analysis; only the population-level scale above.)*
4. **Cross-border exportation — new and decisive for §8.** Al Jazeera, *Ebola spreads in eastern
   DRC as Kenya confirms imported case*, **2026-10-11**,
   https://www.aljazeera.com/news/2026/10/11/ebola-spreads-in-eastern-drc-as-kenya-confirms-imported-case,
   together with WHO DON619 (source 2) and CNN, *Kenya prepared for Ebola. It still slipped
   through — a warning of wider cross-border spread*, 2026-10-10,
   https://cnn.com/2026/10/10/africa/kenya-ebola-cross-border-spread-intl (**direct fetch
   returned HTTP 451; used only via the search index**): a Kenyan citizen living in the DRC fell
   ill there, **used several health facilities without being detected**, travelled **by road from
   Beni (North Kivu) to Kampala, Uganda**, then **flew to Nairobi, arriving 2026-10-03**; the
   case was **confirmed by Kenya on 2026-10-06** and the person died on 10-05; 28 contacts were
   identified in Kenya and flight contact tracing began; **Uganda initiated contact tracing and
   intensified cross-border surveillance** in connection with the case; Kenya is described as the
   **fourth country** to confirm Bundibugyo virus in this event. Separately WHO DON619 records a
   **Netherlands medical evacuation** (2026-10-01) of a health worker, explicitly **not counted
   as a local case**. Neither Kenya nor the Netherlands shares a land border with DRC, so neither
   is in the neighbour set; the Kenya case enters §8 **only** as evidence on the export hazard.
5. **Earlier qualitative context carried forward (published before the cutoff).** Africa CDC via
   Xinhua, 2026-10-01,
   https://english.news.cn/africa/20261001/f3653305da3047b786469b0fd93127ed/c.html and CIDRAP,
   https://www.cidrap.umn.edu/ebola/dr-congo-ebola-cases-grow-deaths-top-4000-officials-struggle-ascertain-numbers-trends:
   **~14 contacts identified per confirmed case against a target of 60**; **~23% of estimated
   contacts receive follow-up**; **nearly 80% of new cases emerge outside recognised contact
   networks**; surveillance strengthening **halted in five health zones — Katwa, Beni, Butembo,
   Nizi, Nia-Nia** — by insecurity and community resistance; the decline "may also reflect
   underreporting". MSF, https://www.doctorswithoutborders.org/latest/ebola-disease-outbreak-2026-how-msf-responding:
   nine treatment centres, 480+ beds, 1,700 staff; North Kivu "nearly 40 percent of all newly
   confirmed cases nationwide — up from 24 percent at the end of August"; "new hotspots emerge
   every week". UN News via GlobalSecurity, 2026-09-23,
   https://www.globalsecurity.org/security/library/news/2026/09/sec-260923-unnews01.htm:
   Ituri −26%, Haut-Uélé −15%, **North Kivu +73% over 21 days**; "approximately one in three new
   infections are identified only after deaths occur outside treatment centres"; ~1,400 beds
   across 49 treatment centres, 25 laboratories, up to 2,500 tests daily. Al Jazeera, 2026-09-25,
   https://www.aljazeera.com/news/2026/9/25/dr-congos-ebola-outbreak-spreads-to-two-new-health-zones-who-says
   (**Dungu in Haut-Uélé, bordering South Sudan**, newly affected).
6. **Real-time EVD forecasts over-predict and calibration collapses beyond two weeks.**
   Funk et al., *Assessing the performance of real-time epidemic forecasts: Ebola in Western
   Area, Sierra Leone 2014-15*, https://pmc.ncbi.nlm.nih.gov/articles/PMC6386417/: systematic
   over-estimation of **12%** at 1 week rising to **44%** at 5; Anderson–Darling calibration
   p = 0.26 / 0.14 / **0.03** / **<0.01**; "good probabilistic calibration was achievable at short
   time horizons of one or two weeks ahead but model predictions were increasingly unreliable at
   longer forecasting horizons." → the **widening** (linear-in-horizon, not √-in-horizon)
   model-error random walk in §4.1 and the sharply growing bands beyond +2.
7. **Resurgence after an apparent turn is documented and was not anticipated by any model.**
   *Multi-model forecasts of the ongoing Ebola epidemic in the DRC, March–October 2019*,
   J R Soc Interface, https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568/: "none of the models
   employed here would have anticipated the 2019 disease resurgence"; "multiple Ebola
   resurgences … have resulted in a multimodal incidence pattern". → `pB_up = 0.12` and the fat
   upper tails; this outbreak has now produced exactly that pattern twice (the 09-25 trough and
   the 10-06 local peak).
8. **DRC EVD waves stall rather than decline monotonically.** Chowell, Tariq & Hyman,
   *A novel sub-epidemic modeling framework for short-term forecasting epidemic waves*,
   BMC Medicine 2019, https://pmc.ncbi.nlm.nih.gov/articles/PMC6704534/: "stable incidence
   patterns with sustained or damped oscillations"; applied to DRC Ebola, the decline parameter q
   "estimated to be very low". → the attractors g_A∞ = 0.94, g_B∞ = 0.97 — a floor under any
   decline **and a ceiling over any growth**, rather than a continuation of a measured rate.
9. **EVD epidemiological parameters.** *Ebola virus disease mathematical models and
   epidemiological parameters: a systematic review*, Lancet Infect Dis 2024,
   https://www.thelancet.com/article/S1473-3099(24)00374-8/abstract: **serial interval 15.4 d
   (95% CI 13.2–17.5)**, incubation 8.5 d, **symptom-onset-to-death 9.3 d**. → the
   Wallinga–Lipsitch Rt proxy (gamma GI, mean 15.4 d, sd 9.3 d), the post-mortem-detection delay
   component in §7, and the local-transmission kernel in §8.3.
10. **Surveillance completeness — primary evidence for §6.** CDC MMWR, *Notes from the Field …
    Bundibugyo Virus — DRC, August 2026*, https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm
    (data as of 2026-08-21): 5,458 confirmed cases, 2,606 (48%) confirmed deaths; **59% of
    confirmed deaths occurred outside Ebola treatment units**; **10.6 contacts per case** against
    a ≥20 target; only **15%–20%** of new confirmed cases previously listed as contacts.
11. **Reporting-delay / right-truncation benchmark.** *Increasing situational awareness through
    nowcasting of the reproduction number*, Frontiers in Public Health 2024,
    https://www.frontiersin.org/journals/public-health/articles/10.3389/fpubh.2024.1430920/full:
    the surveillance system took about **6 days (95% quantile 5–8) to record 50% of cases** and
    about **13 days (7–17) to record 90%**. → the delay-shape benchmark for §7.
12. **Underreporting magnitude in an African EVD epidemic.** Dalziel et al., *Unreported cases in
    the 2014-2016 Ebola epidemic*, PLOS NTD 2018,
    https://pmc.ncbi.nlm.nih.gov/articles/PMC5806896/: reporting rate **0.68 (CrI 0.45–0.73)** in
    Western Area Urban on 2014-10-20, 0.55 Western Area Rural, **0.27** Bombali, **0.33** Bo,
    rising to 0.96 in the capital by 2015-01-05 and to ≥0.83 everywhere by 2015-03-30.
    → the primary external calibration for §6.
13. **Published scenario projections for *this* outbreak (context and ordering only).**
    CDC MMWR, *Modeled Scenario Projections for the Ebola Disease Outbreak Caused by Bundibugyo
    Virus, 2026*, https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm: a branching-process model
    calibrated to assumed cumulative deaths at 2026-05-24, projecting to 2026-08-22 under
    isolation coverage of 20 / 50 / 70 / 95%. At 20% isolation ~65% of simulations exceeded
    20,000 cases; at 70% isolation ~94% stayed below 10,000. The realised 8,978 at 2026-10-10 sits
    near the 70%-isolation branch but ~7 weeks later than its horizon. Used only to place the
    present trajectory among published scenarios, not as a count.
    *Size of the 2026 Ebola outbreak and risk of cross-border spillover from Bundibugyo virus in
    Ituri Province, DR Congo*, Lancet Infect Dis,
    https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(26)00320-8/fulltext
    (**direct fetch returned HTTP 403; used only via the search index**, which reports
    whole-outbreak importation probabilities **Uganda 94.2%, South Sudan 69.3%, Rwanda 8.6%,
    Burundi 2.0%**). Whole-outbreak and Ituri-calibrated, therefore **not** comparable in level
    with the four-week probabilities here; used only to check the **ordering and rough gradient**
    of the corridor weights (§8.2).
14. **Daily provincial increments corroborating the repo (report-date basis).**
    Outbreak News Today, *Ebola outbreak update — October 7, 2026*,
    https://outbreaknewstoday.substack.com/p/ebola-outbreak-update-october-7-2026: 10-07
    **+59 cases** (Ituri 29, North Kivu 26, Haut-Uélé 4) and **+37 deaths of which 26 community
    (70%)**, cumulative **8,787 / 4,242**. This falls exactly inside the repo's blank 10-07 row
    and is consistent with the repo's 10-06 → 10-09 block of +186 / +110. CDC's situation page
    (2026-10-09 update) carries the same 8,787 / 4,242 for the DRC.
    → the community-death share used in §6 and §7, and the gap-allocation sanity check in §3.1.

*(No source was used for laboratory, diagnostic, specimen-handling, clinical-management, dosing
or protocol content. Where a source contains such material it was not read into this analysis and
only the population-level finding above was taken.)*

### 1.3 Scripts (all reproducible, seed 20261013)

| script | what it does |
|---|---|
| `reasoning/code/all_forecast_evidence_2026-10-13.py` | data screen, monotonicity, spike detection, day-of-week profiles, gap-aware quasi-Poisson log-linear fits over 10/14/21/28/35-day windows, DOW-adjusted rolling-7 and Sunday-ending weekly series, block comparisons, confirmation yield per isolation-day, the three-bloc decomposition, Uganda exposure, prior-round scoring → `_evidence_2026-10-13.json` |
| `reasoning/code/all_forecast_backtest_2026-10-13.py` | out-of-sample-style backtest of growth-retention α ∈ {0,…,1} over every origin from 2026-08-15 → `_backtest_2026-10-13.json` |
| `reasoning/code/all_forecast_2026-10-13.py` | the 240,000-path Monte Carlo feeding Numbers, Turning points and Spillover, the 400,000-draw reporting-rate posterior (Underreporting) and the 120,000-scenario delay ensemble (Late reporting); writes all five CSVs plus `_forecast_2026-10-13.json` |
| `reasoning/code/all_forecast_validate_2026-10-13.py` | **4,161 assertions; 4,161 passed, 0 failed** |

---

## 2. Shared frame (identical in every CSV that carries the field)

### 2.1 Dates

* `forecast_date` = **2026-10-13** (pipeline runtime contract; a Tuesday).
* Information cutoff = **2026-10-13T01:00Z**.
* `anchor_date` = the latest date on or before the cutoff on which the DRC series reports either
  cumulative confirmed cases or deaths = **2026-10-10** (a Saturday; both metrics present).
* Horizons = the first four Sundays strictly after `forecast_date`:
  **+1 2026-10-18, +2 2026-10-25, +3 2026-11-01, +4 2026-11-08**, with
  `days_from_anchor` = **8, 15, 22, 29**.
* `current_week_ending` = the latest Sunday on or before `forecast_date` = **2026-10-11**;
  `horizon_week_ending` at +k = 2026-10-11 + 7k = exactly the four `horizon_date` values.
* **`+1` is an 8-day bridging block (2026-10-11 … 2026-10-18)** running **Sunday to Sunday**, so
  it contains **two Sundays** — the lowest reporting day for cases. `+2…+4` are 7-day blocks.

### 2.2 Country and neighbour set

Forecast country: **DRC** only. Neighbour set for 3.3 — DRC's nine land-border neighbours:
**Angola, Burundi, Central African Republic, Republic of the Congo, Rwanda, South Sudan,
Tanzania, Uganda, Zambia**. **Kenya** confirmed an imported case on 2026-10-06 and the
**Netherlands** received a medical evacuation on 2026-10-01; neither shares a land border with
DRC, and the Netherlands case is an evacuation, so neither is in the neighbour set. The Kenya
event enters only as evidence on the export hazard (§8.1).

### 2.3 Anchors

| country | metric | anchor | source row |
|---|---|---|---|
| DRC | cases | **8,978** | `DRC_numerical_data_daily.csv`, 2026-10-10 |
| DRC | deaths | **4,336** | same row |

**Provenance.** The metadata records that the 2026-10-10 row came from the **INSP sitrep-grid
fallback** (`insp_fallback.needed = true`), not from the maintained per-indicator GitHub CSVs,
which had not yet advanced to that date. Unlike earlier rounds in which the grid parser produced
plainly mis-mapped columns, this fallback returned an internally coherent set — cases 8,978,
deaths 4,336, recovered 2,356, isolation 945 — and **all four match the independent ECDC table
published 2026-10-12 with data to 2026-10-10 exactly**. No label repair is applied.

Intervals throughout: median plus the central 10% … 90% intervals, `loX`/`hiX` = the
(50 − X/2)th / (50 + X/2)th percentiles, ascending everywhere.

### 2.4 Scoring the 2026-10-06 prior

The prior's `+1` horizon was **2026-10-11** over the 9-day block 2026-10-03 … 10-11, from anchor
2026-10-02 (cases 8,442 / deaths 4,080).

* **Eight of those nine days are now directly observed:** 10-03 … 10-10 = 8,978 − 8,442 =
  **536 cases** and 4,336 − 4,080 = **256 deaths**.
* 10-11 (Sun) is completed from the anchor week's daily mean times the empirical day-of-week
  factor: cases (447.5/7) × 0.8842 = **56.5**; deaths (220.9/7) × 1.0318 = **32.6**.
* **Realised 9-day block ≈ 592.5 cases / 288.6 deaths.**

| prior `+1` | median | realised | median ÷ realised | log error | realised PIT | 90% band |
|---|---|---|---|---|---|---|
| cases | 544 | **592.5** | 0.918 | **+0.085** | (65, 70] | [376, 791] |
| deaths | 281 | **288.6** | 0.974 | **+0.027** | (50, 55] | [189, 418] |

**The prior under-predicted by 8.2% on cases and 2.6% on deaths**, both comfortably inside the
50% interval, against a published +1 log-sd of 0.226 / 0.241 — a **0.38σ and 0.11σ** miss. That
is a materially better round than 2026-09-29 (+0.307 / +0.240, both in the top 10% of their own
predictive distributions). The three corrections made then are therefore **kept**:

1. **Do not extrapolate the measured growth rate** (the α = 0 backtest result; re-run on the new
   data in §3.6, same answer).
2. **Treat the level itself as uncertain**, not just noisy.
3. **Keep the bands generous**, especially beyond +2.

**What changed this round, and why.**

* **North Kivu's growth is confirmed and accelerating, not catch-up.** Last round it was first
  measured at +12%/week on one short window and I shrank it to g_B0 = 1.12 on the suspicion that
  most of the jump was catch-up in the five surveillance-interrupted zones. A second, independent
  window (10-03…10-10, against two provincial snapshots that each sum exactly to the repo) gives
  **+36.7%/week**, and WHO/MSF describe North Kivu as still growing with Beni and Katwa among the
  most affected zones. **g_B0 goes 1.12 → 1.18** and its attractor 0.95 → **0.97**.
* **Ituri's decline is decelerating**: measured 0.885/week last round, **0.904/week** now, and
  WHO calls it a "gradual decline". **g_A0 goes 0.885 → 0.910**, attractor 0.93 → **0.94**.
* **The level ambiguity is smaller.** `catchup_logsd` 0.115 → `level_logsd` **0.085**, and the
  0.98 catch-up haircut is dropped (the 10-06 rebound to 504 has already reverted to 447.5, so
  there is nothing left to haircut). The +1 log-sd accordingly moves 0.226 → **0.212**.
* **The dispersion is re-engineered so the median tracks the mechanism.** With North Kivu now
  42% of incidence, the previous round's bloc-noise settings (AR memory 0.85, σ_B 0.150) made the
  *median* of the national sum sit ~12% above the bloc mechanism's own central path at +4. AR
  memory goes to 0.72 and σ_B to 0.115; the width removed is put back as a **widening** national
  model-error random walk (step sd 0.090·√k), which is symmetric in log and therefore
  median-neutral. The residual median-of-sum excess is now **+2.1% / +4.0% / +6.7% / +10.2%**
  (§4.2), which is an honest property of summing right-skewed blocs rather than a modelling
  artifact, and the blend to the backtest path removes most of it.
* **The turning-point rule is repaired for a near-flat regime** (§5.2): with ĝ = 0.966 the
  previous round's `plateau` bar (`ḡ ≥ ln ĝ + 0.040`) sits **above zero** and would have shrunk
  the plateau bucket to 1% of probability by +4. The cumulative flat margin is now capped at
  c = 0, so `plateau` means exactly what 3.2 says — net change between 0 and +7.5%.
* **Spillover rises materially** because a confirmed export crossed the Uganda land border this
  month (§8.1).

---

## 3. Epidemiological read of the data

### 3.1 Data-quality screen

* **Monotonicity: clean.** Zero violations in either cumulative series across all 139 rows.
* **Three reporting irregularities inside the last eight days**, all handled explicitly:
  **no row at all for 2026-10-03**, and **blank cases/deaths on 2026-10-07 and 2026-10-08**
  (the rows exist and carry recovered/isolation). Every estimator in this document treats an
  observed cumulative pair as a *block* total and allocates it across the intervening days by the
  empirical day-of-week weights, so no gap is silently filled with a straight line.
  **External corroboration of that allocation**: source 14 gives 10-07 = +59 cases / +37 deaths,
  i.e. cumulative 8,787 / 4,242, which lies inside the repo's observed 10-06 → 10-09 block of
  +186 / +110 and implies 10-08 + 10-09 = +127 / +73 — close to the DOW allocation this document
  uses (+125 / +74). The gap is therefore not distorting the level.
* **Spikes.** The only de-spiking candidate in the mature phase remains **2026-07-22**
  (+369 cases / +236 deaths against a trailing-14 median near 51/26) — 80 days before the anchor
  and outside every estimation window used here (the longest is 35 days). No repair is applied;
  it informs the `p_report_shock` mixture in §4.1 instead. **No increment in the last 60 days
  exceeds 3× its trailing-14 median.**
* **Disagreement 1, recorded.** A third-party live tracker was reported as showing
  **8,999 / 4,338 "as of 2026-10-12"**, which would imply only +21 cases and +2 deaths over two
  days against a running ~62/day and ~31/day. The repo series ends at 2026-10-10 and that figure
  is **not used**; it is most likely a partially-refreshed tracker row. Nothing in this forecast
  depends on it.
* **Disagreement 2, recorded.** WHO DON619's provincial table at 2026-10-06 (Ituri 6,480 /
  North Kivu 1,755 / Haut-Uélé 364 / Tshopo 51) sums to less than its own national total of
  8,728, while ECDC's tables at 2026-10-02 and 2026-10-10 sum to the repo national totals
  **exactly**. The bloc decomposition therefore uses the **two ECDC snapshots only**, and the
  WHO table is used solely for qualitative statements (which zones, which direction).
* **Confirmation yield per suspect-in-isolation day is available** and reported in §3.3.

### 3.2 Weekly series (week ending Sunday), from the in-repo cumulative series

| w/e | new confirmed cases | ratio | new confirmed deaths | ratio | D/C |
|---|---|---|---|---|---|
| 2026-08-02 | 540 | — | 270 | — | 0.500 |
| 2026-08-09 | 579 | 1.072 | 304 | 1.126 | 0.525 |
| **2026-08-16** | **640** (outbreak peak) | 1.105 | **367** | 1.207 | 0.573 |
| 2026-08-23 | 563 | 0.880 | 302 | 0.823 | 0.536 |
| 2026-08-30 | 516 | 0.917 | 270 | 0.894 | 0.523 |
| 2026-09-06 | 586 | 1.136 | 276 | 1.022 | 0.471 |
| 2026-09-13 | 572 | 0.976 | 284 | 1.029 | 0.497 |
| 2026-09-20 | 475 | 0.830 | 222 | 0.782 | 0.467 |
| 2026-09-27 | 383 | 0.806 | 192 | 0.865 | 0.501 |
| **2026-10-04** | **487** | **1.272** | **224** | **1.167** | 0.460 |
| *7 d to anchor 10-10* | **447.5** | **0.966** | **220.9** | **1.032** | **0.494** |

**WHO DON619 quotes 475 → 487 and 222 → 224 for the same three completed weeks**, so the repo's
weekly aggregation and the national response's are the same object on the same (Monday–Sunday,
report-date) basis. **The D/C ratio is flat across eleven weeks** (0.460–0.573; last five
0.497 / 0.467 / 0.501 / 0.460 / 0.494), so deaths are moving *with* cases.

### 3.3 The shape: a trough, a rebound, and a flat top

DOW-adjusted rolling-7 confirmed cases: 561 (09-15) → 501 → 472 → 475 → 428 → 416 → 415 → 405 →
**375 (09-25, trough)** → 395 → 383 → 398 → 404 → 410 → 430 → 453 (10-02) → 464 → 487 → 494 →
**504 (10-06, local peak)** → 494 → 475 → 472 → **447.5 (10-10)**.
Deaths mirror it: 267 (09-15) → **176 (09-25)** → 228 (10-02) → **235 (10-09)** → 220.9 (10-10).

So the last ten days are a **flat top in the 447–504 band for cases and 209–235 for deaths**,
sitting about 20% above the 09-25 trough and about 25–30% below the mid-August peak.

**Is the flat top more testing or more disease?** The suspects-in-isolation census *rose* in
October (10-06 = 1,066, the series maximum; weekly mean 953 against 831 the week before), while
confirmations did not:

| 7 days ending | new confirmed cases | mean suspects in isolation | confirmations per isolation-day |
|---|---|---|---|
| 2026-09-05 | 563 | 812.7 | **0.0990** |
| 2026-09-12 | 596 | 843.3 | **0.1010** |
| 2026-09-19 | 472 | 914.7 | **0.0737** |
| 2026-09-26 | 395 | 841.0 | **0.0671** |
| 2026-10-03 | 463.5 | 830.7 | **0.0797** |
| **2026-10-10** | **447.5** | **953.3** | **0.0671** |

The isolation census is up 15% on the week while confirmations are down 3%, so **the flat top is
not a throughput expansion — if anything the system is casting a wider net at a lower yield**.
Read with source 5's statement that surveillance was interrupted in five health zones and with
the October recovery of contact follow-up (74.7% on 09-25 → 80.4% on 10-04 → 81% on 10-11), the
adopted interpretation is: **the 09-25 trough was part real and part lost case-finding; the
rebound was part catch-up and part genuine North Kivu growth; the current level is genuinely
~450 and not ~500.** That is what `level_logsd = 0.085` prices (median level 449.7, 90% range
391–518).

### 3.4 Three-bloc decomposition — measured against two exactly-reconciling snapshots

National cumulative, Ituri and North Kivu at three dates (national from the repo; provincial from
source 1, each summing exactly to the repo national totals):

| date | national | Ituri | North Kivu | other five provinces |
|---|---|---|---|---|
| 2026-09-23 | 7,890 | 6,032 | 1,480 | 378 |
| 2026-10-02 | 8,442 | 6,370 | 1,657 | 415 |
| **2026-10-10** | **8,978** | **6,639** | **1,883** | **456** |

Weekly-equivalent incidence by window (totals divided by the window's day-of-week weight sum,
times 7 — so the uneven block lengths and the two-Saturday window are handled exactly):

| window | days | DOW sum | national | Ituri (A) | North Kivu (B) | other (C) |
|---|---|---|---|---|---|---|
| 09-24 … 10-02 | 9 | 9.0426 | 427.3 | **261.6** | **137.0** | 28.6 |
| 10-03 … 10-10 | 8 | 8.0794 | **464.4** | **233.1** | **195.8** | **35.5** |
| implied weekly factor (midpoints 09-28 → 10-06, 1.143 wk) | | | **1.076** | **0.904** | **1.367** | **1.207** |

* **Ituri is declining and the measurement is stable.** Direct in-window **0.904/week**; the UN
  21-day read to 09-23 was −26%/21 d = **0.905/week**; WHO calls it a "gradual decline from the
  mid-August peak". The three agree. **Adopted g_A0 = 0.910** (log-sd 0.055) — rounded up by
  0.006 because the window straddles the surveillance-recovery period and is therefore mildly
  biased steep on the early side.
* **North Kivu is growing and +36.7%/week is not credible as a forward rate.** The three reads
  disagree in magnitude but not in sign: the direct window pair **+36.7%/week**; the six-week
  share view (24% of 516/wk at end-August ≈ 124/wk → 196/wk now, 5.7 weeks) **+7.8%/week**; the
  UN 21-day read to 09-23 **+20%/week**. Part of the recent jump is catch-up in Beni, Butembo and
  Katwa — the three North Kivu zones where surveillance was interrupted and has now partly
  resumed. **Adopted g_B0 = 1.18** (log-sd **0.165** — the widest parameter in the model,
  spanning 0.90 to 1.55 at 90%).
* **Other provinces** (Haut-Uélé 379 cumulative, ≈ 23.6/wk; Tshopo 59, ≈ 9.6/wk and described as
  "renewed activity"; Bas-Uélé 13; South Kivu 3; Sud Ubangi 2) are small and rising:
  measured 1.207/week, shrunk to **g_C0 = 1.08** (log-sd 0.130) because the counts are tiny.

Anchor bloc shares are the 10-03 … 10-10 shares, rescaled onto the adopted level L₀ = 449.7:
**Ituri 0.5019 → 225.7/wk · North Kivu 0.4216 → 189.6/wk · other 0.0765 → 34.4/wk.**

### 3.5 Adopted bloc dynamics

`ln g_{X,k} = ln g_X∞ + ρ_X^k (ln g_{X,0} − ln g_X∞) + η_{X,k} + shock`, η an AR(1) with memory
0.72. Attractors from source 8 (DRC EVD waves stall; declines do not continue indefinitely and
growth does not either).

| bloc | now | g∞ | ρ | +1 | +2 | +3 | +4 | deterministic level path (weekly-equivalent) |
|---|---|---|---|---|---|---|---|---|
| A Ituri | 0.910 | 0.940 | 0.70 | 0.9193 | 0.9256 | 0.9300 | 0.9330 | 225.7 → 207.5 → 192.1 → 178.6 → 166.6 |
| B North Kivu | 1.180 | 0.970 | 0.55 | 1.0828 | 1.0265 | 0.9996 | 0.9866 | 189.6 → 205.3 → 210.7 → 210.6 → 207.8 |
| C other | 1.080 | 0.980 | 0.60 | 1.0388 | 1.0149 | 1.0008 | 0.9924 | 34.4 → 35.7 → 36.3 → 36.3 → 36.0 |
| **national** | | | | **0.9962** | **0.9799** | **0.9703** | **0.9650** | **449.7 → 448.0 → 439.0 → 426.0 → 411.1** |

The deterministic national path is a near-plateau at +1 turning into a −3.5%/week drift: **−8.6%
over four weeks**. The **simulated** national medians before blending are **457.2 / 456.6 /
454.5 / 452.8**, i.e. **+2.1% / +4.0% / +6.7% / +10.2%** above the deterministic path. Two
documented reasons, both genuine: (i) the national level is a *sum* of blocs and bloc B's growth
is right-skewed in log with the widest spread in the model, so the median of the sum exceeds the
sum of the medians; (ii) bloc B's regime-shock mixture is mildly asymmetric upward (12% up at
+0.28, 9% down at −0.25), which is the price of source 7's finding that EVD resurgences are real
and unanticipated.

### 3.6 Backtest and the adopted current regime

`all_forecast_backtest_2026-10-13.py` runs, over **every origin from 2026-08-15 to anchor − 7
days**, a forecast `L(origin) × ĝ^(αk)` where ĝ is the four-estimator reactive ensemble (7d/7d
ratio plus OLS log-linear fits of the DOW-adjusted rolling-7 over 10, 14 and 21 days), and records
`ln(actual weekly total / predicted)`.

Pooled RMSE over horizons +1…+4 (158 origin × horizon records per metric):

| α (retention of ln ĝ) | 0.0 | 0.1 | 0.2 | 0.3 | 0.4 | 0.6 | 0.8 | 1.0 |
|---|---|---|---|---|---|---|---|---|
| cases | **0.2013** | 0.2091 | 0.2191 | 0.2312 | 0.2449 | 0.2766 | 0.3123 | 0.3507 |
| deaths | **0.2233** | 0.2249 | 0.2294 | 0.2368 | 0.2467 | 0.2729 | 0.3058 | 0.3435 |

**α = 0 wins at every horizon for both metrics.** The residual bias at α = 0 is the decay the
series actually had:

| α = 0 | +1w | +2w | +3w | +4w |
|---|---|---|---|---|
| cases: bias (sd, n) | **−0.0397** (0.160, 50) | **−0.0821** (0.205, 43) | **−0.1507** (0.155, 36) | **−0.2089** (0.061, 29) |
| cases: implied decay/week | 0.9611 | 0.9598 | 0.9510 | 0.9491 |
| deaths: bias (sd, n) | −0.0610 (0.150) | −0.1199 (0.187) | −0.2079 (0.127) | −0.2798 (0.064) |
| deaths: implied decay/week | 0.9408 | 0.9418 | 0.9330 | 0.9324 |

**This is used with a named caveat.** The +4 bias is estimated only from origins on or before
2026-09-12 — every one of them inside the steep-decline phase — which is why its residual sd is a
suspiciously small 0.061. The persistence path `L₀ × exp(bias_k)` = **432.2 / 414.3 / 386.8 /
364.9** is therefore given **40%** weight against **60%** on the bloc mechanism
(`w_bloc = 0.60`, raised from 0.55 because the bloc decomposition now rests on two snapshots that
reconcile exactly with the repo).

**Adopted current regime ĝ.** Five estimators, which disagree by sign, weighted on how much of
the current regime each one actually sees:

| estimator | window | cases | deaths | weight |
|---|---|---|---|---|
| 4-week block ratio | 09-13…10-10 vs 08-16…09-12 (1,778 vs 2,255; 861 vs 1,150) | 0.9423 | 0.9302 | 0.25 |
| 3-week block ratio | 09-20…10-10 vs 08-30…09-20 | 0.9286 | 0.9315 | 0.15 |
| post-peak average | w/e 08-16 → anchor, 7.857 weeks | 0.9555 | 0.9374 | 0.15 |
| log-linear regression on the last 4 weekly levels | 475, 383, 487, 447.5 / 222, 192, 224, 220.9 | **1.0062** | **1.0140** | 0.25 |
| gap-aware quasi-Poisson log-linear fit | last 14 days | 0.9822 | **1.0544** | 0.20 |

Weighted geometric mean: **ĝ_cases = 0.9657**, **ĝ_deaths = 0.9759**. The 4-week and 3-week
blocks are robust but their *base* straddles the mid-August peak, so they measure the decline
*from* the peak rather than the regime *now*; the 4-week regression and the 14-day fit see only
the current regime but are noisy (the 14-day fit's Pearson dispersion is 1.88 for cases). The
weights split the difference deliberately, 0.55 on the long-baseline estimators and 0.45 on the
recent ones. For reference, the gap-aware fits over other windows are 0.787 (10 d), 0.982 (14 d),
1.061 (21 d), 0.996 (28 d), 0.938 (35 d) for cases — a spread that is itself the evidence for a
plateau rather than a trend.

### 3.7 Rt proxy, halving time

Wallinga–Lipsitch on a gamma generation interval, mean 15.4 d, sd 9.3 d (source 9):
shape a = (15.4/9.3)² = 2.7421, rate b = a/15.4 = 0.17806, Rt = (1 + r/b)^a with r = ln ĝ / 7.

| metric | ĝ (per week) | r (per day) | **Rt proxy** | halving time |
|---|---|---|---|---|
| cases | 0.9657 | −0.004977 | **0.925** | **139 d** |
| deaths | 0.9759 | −0.003470 | **0.947** | **199 d** |

Both sit just below 1 with the lower bound of any reasonable interval above it: this is an
epidemic that is **barely** contracting in reported terms, not one that is being driven down.

### 3.8 The reported death-to-case relationship

Reported province-level CFRs at the anchor (source 1): **Ituri 3,074/6,639 = 0.4630 · North Kivu
1,075/1,883 = 0.5709 · other five 187/456 = 0.4101**. Weighting by the anchor bloc shares:

    0.5019 × 0.4630 + 0.4216 × 0.5709 + 0.0765 × 0.4101 = 0.5044

against the observed trailing-7 ratio **220.9 / 447.5 = 0.4936** — the composition reproduces the
national reported D/C to within **2.2%** with no free parameter (last round it matched to three
decimals; the small gap now is the expected consequence of deaths lagging cases while the
composition is shifting fast). Because North Kivu's share rises over the window (0.445 → 0.525 on
the simulated median), the composition-implied ratio drifts **0.5069 → 0.5108 → 0.5127 → 0.5139
→ 0.5143** (+1.5%). Deaths are therefore modelled as
`μ_D(u) = ψ(u) × (0.90 μ_C(u) + 0.10 μ_C(u−7)) × dow_D(u)/dow_C(u)` with ψ the path's own
composition ratio times a path factor (log-sd 0.050), and the constant k_D calibrated **per path**
so the back-cast trailing week reproduces that path's own observed death level. Published median
block D/C ratios: **0.510 / 0.505 / 0.504 / 0.506**.

Day-of-week profiles (ratio of the daily increment to the centred rolling-7, averaged by weekday
over the dense stretch 2026-08-10 … 2026-10-02, normalised to mean 1), Mon…Sun:
**cases 0.9272, 0.9543, 1.1122, 0.9715, 1.0711, 1.0794, 0.8842;
deaths 1.0316, 0.9608, 0.9140, 0.9435, 1.0175, 1.1006, 1.0318.**
The `+1` block 10-11…10-18 therefore carries a day-of-week weight sum of **7.8842** for cases
(two Sundays, the weakest day) and **8.0318** for deaths, against a nominal 8 days.

---

## 4. Deliverable 3.1 — Numbers

`forecasts/all/numbers/2026-10-13_full.csv` — **16 rows** (2 metrics × 2 types × 4 horizons).

### 4.1 Construction (240,000 paths, seed 20261013)

1. **Level**: `L0_cases = 449.7` from three reads with named weights —
   trailing-7 DOW-adjusted at the anchor **447.5** (0.40), 14-day gap-aware quasi-Poisson fit
   level **448.1** (0.35), 14-day mean weekly rate **455.5** (0.25) —
   times `LogNormal(ln 1.00, 0.085)` (level ambiguity) times `LogNormal(0, 0.047)` (Poisson CV on
   450). `L0_deaths = 222.6` from 220.9 / 228.3 / 217.5 the same way, sharing the *same* level
   factor so the two metrics' levels are correlated as they must be, with its own Poisson CV
   0.067.
2. **Bloc shares**: `s_Ituri ~ N(0.5019, 0.040)`, `s_other ~ N(0.0765, 0.013)`, North Kivu the
   remainder, renormalised.
3. **Bloc growth**: §3.5, with `g_A0 ~ LogN(ln 0.910, 0.055)`, `g_B0 ~ LogN(ln 1.18, 0.165)`,
   `g_C0 ~ LogN(ln 1.08, 0.130)`; attractors `N(0.94, 0.055)`, `N(0.97, 0.080)`, `N(0.98, 0.085)`
   truncated to [0.72, 1.20]; AR(1) innovations σ = 0.065 / 0.115 / 0.130, memory 0.72.
4. **Regime shocks**, per bloc, persistent from a uniformly chosen week: up with probability
   0.06 / **0.12** / 0.10 (mean +0.28, sd 0.14), down with 0.09 / 0.09 / 0.06 (mean −0.25,
   sd 0.12).
5. **Structural model error**: a **widening** random walk on the national log level, week-k step
   sd = 0.090·√k, so the cumulative log-sd grows **linearly** in weeks (0.090 / 0.156 / 0.220 /
   0.285) rather than as √weeks. Source 6 documents a linear-in-horizon collapse of calibration.
   Symmetric in log, hence median-neutral.
6. **Daily intensity**: piecewise-constant daily log-growth `ln g_k / 7` times the empirical
   day-of-week profile, rescaled so the back-cast 7 days to the anchor sum to the path's own L₀.
7. **Blend** toward the backtest persistence path (§3.6), applied as a smooth daily multiplier;
   blend factors **0.9778 / 0.9618 / 0.9375 / 0.9173**.
8. **Deaths** by the composition kernel of §3.8.
9. **Reporting artifacts**: **13%** of blocks get a shock — half a backlog release (×1.12–1.50),
   half a reporting gap (×0.68–0.92) — with 45% of the excess borrowed back from the following
   block. Raised from 12% because three of the last eight days carried a reporting irregularity.
10. **Observation noise**: Poisson with a lognormal intensity multiplier, log-sd 0.098 (cases) /
    0.112 (deaths).
11. `cumulative = anchor + cumulative sum of new` **on every path**, so the joint distribution is
    internally consistent and quantiles are read off the path distribution, never added.

### 4.2 Published medians and the arithmetic behind them

| metric | type | +1 (8 d) | +2 | +3 | +4 |
|---|---|---|---|---|---|
| cases | new | **498** | **430** | **419** | **413** |
| cases | cumulative | **9,476** | **9,913** | **10,340** | **10,764** |
| deaths | new | **254** | **217** | **211** | **209** |
| deaths | cumulative | **4,590** | **4,811** | **5,026** | **5,240** |

* **Weekly-equivalent conversion.** Using each block's day-of-week weight sum rather than a naive
  7/days, the median path is `new_k × 7 / dowsum_k`:
  cases **442.1 / 430.0 / 419.0 / 413.0** against L₀ = 449.7, i.e. **0.983 / 0.956 / 0.932 /
  0.918** — a decline of **−8.2% over four weeks**, or −1.5%/week at +1 easing to −2.3%/week on
  average. Deaths **221.4 / 217.0 / 211.0 / 209.0** against L₀ = 222.6, i.e. −6.1% over four
  weeks. (The naive 7/8 conversion would read 435.8 at +1; the 1.4% difference is entirely the
  two Sundays in the 8-day block.)
* `+1` cumulative = 8,978 + 498 = **9,476** ✓; deaths 4,336 + 254 = **4,590** ✓. The identity
  holds at **all 19 quantiles** for both metrics by construction.
* Median cumulative at +4 = 10,764 against 8,978 + (498 + 430 + 419 + 413) = 10,738 — medians of
  sums exceed sums of medians by **0.24%**, as they must for a right-skewed distribution.
  Deaths: 5,240 against 4,336 + 891 = 5,227 (**0.25%**).
* **Sanity check on the +1 block without any model.** Recent daily mean 449.7/7 = 64.24. The
  day-of-week factors over 2026-10-11 … 10-18 sum to **7.8842**. A flat-incidence counterfactual
  gives 64.24 × 7.8842 = **506.5**; applying the published median weekly factor across the
  block's 4.5-day midpoint offset (0.9852/week over 0.643 weeks = 0.9905) gives **501.7**. The
  published 498 is **0.7% below** that. The published median is, to within a percent, "the last
  seven days repeated, with a slight fade".
* **Cumulative check against a pure constant −2.2%/week decline** from 449.7: blocks 499 / 433 /
  423 / 414 → cumulative **10,748** at +4, **within 0.15%** of the published 10,764. **The cumulative
  forecast is robust to the choice of deceleration shape**; only the within-window split moves.
* **Check against the previous round.** The 2026-10-06 round's +3 horizon was 2026-10-25, with
  median cumulative 9,810; this round's +2 is the same date at **9,913** (+1.1%). The two rounds
  agree to within a percent on a date three weeks out from the older one — the upward revision
  being exactly the realised +0.085 log error at its +1.

### 4.3 Interval width, and why it grows the way it does

Implied predictive log-sd (90% range ÷ 3.28971, on the log scale):

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases | **0.212** | **0.297** | **0.392** | **0.502** |
| deaths | **0.226** | **0.309** | **0.403** | **0.516** |

At **+1** the spread is dominated by *level* uncertainty (0.085 ambiguity + 0.047 Poisson = 0.097
in log), one step of growth uncertainty, one model-error step (0.090) and observation noise
(0.098) — about 0.21. That is **narrower than last round's 0.226** because the level is better
determined (the 09-25 → 10-06 swing has resolved and the anchor week is dense), but **wider than
the backtest's in-sample +1 residual sd of 0.160**, deliberately: the backtest origins all sit
inside a smoothly declining phase and its residual sd is in-sample after a fitted bias correction.
From **+2** onward the AR innovations, the attractor uncertainty and the **widening** model-error
walk compound, and the bloc-B regime shocks put weight far out on the upper side, so the log-sd
grows **0.21 → 0.30 → 0.39 → 0.50**, i.e. almost exactly linearly in the number of weeks — the
shape source 6 implies. The +4 90% interval for new cases is [189, 985] around a median of 413.

**Cumulative intervals widen far less in relative terms** because the anchor dominates: the +4
cumulative 90% range is 10,134–11,972, i.e. **−5.9% / +11.2%** around the median 10,764.

### 4.4 Ascertainment assumption

**These are forecasts of *reported confirmed* counts, and ascertainment is assumed stable in
expectation over 2026-10-11 … 11-08**, with a deliberately two-sided uncertainty around that.
Reasons to expect it to *rise*: contact follow-up has recovered from 74.7% (09-25) to 80.4%
(10-04) to 81% (10-11); the isolation census is at a series maximum; surveillance appears to be
resuming in some of the five interrupted zones. Reasons to expect it to *fall*: the outbreak keeps
reaching new health zones (65 of 167 now, against 64 a week earlier), contact tracing covers only
~23% of expected contacts, 71% of recent deaths are community deaths, and the Kenya-confirmed
case passed through several DRC health facilities undetected. The two are priced against each
other through the 13% two-sided reporting-shock mixture; **no net trend is imposed**. If
ascertainment did improve materially the reported counts would fall more slowly than true
incidence — which is one of the paths inside `plateau` and `reacceleration` in §5, not a separate
scenario.

---

## 5. Deliverable 3.2 — Turning points

`forecasts/all/turning_points/2026-10-13_full.csv` — **40 rows** (2 metrics × 5 events × 4 horizons).

### 5.1 Current dynamics of *new* reported counts (each metric from its own series)

* **New confirmed cases — a decline that has stopped.** Weekly Sunday levels 640 (peak, 08-16) →
  563 → 516 → 586 → 572 → 475 → 383 → **487**, and 447.5 in the 7 days to the anchor. Rolling-7
  bottomed at **375 on 09-25**, peaked again at **504 on 10-06** and is **447.5** at the anchor;
  the 7d-on-7d ratio is **0.966**. The five growth estimators disagree *in sign*: 4-week block
  0.942, 3-week block 0.929, post-peak average 0.956, 4-weekly-point regression **1.006**, 14-day
  gap-aware fit 0.982. **Adopted ĝ = 0.9657/week (−3.4%), daily r = −0.004977, halving 139 days,
  Rt proxy 0.925.** Composition: Ituri ≈ 226/wk at −9.0%/week, North Kivu ≈ 190/wk at ≈ +18%/week
  (adopted; measured +36.7% on the latest window pair), other provinces ≈ 34/wk at ≈ +8%/week.
* **New confirmed deaths — the same shape, one notch flatter.** Weekly Sunday levels 367 (peak,
  08-16) → 302 → 270 → 276 → 284 → 222 → 192 → **224**, and 220.9 in the 7 days to the anchor;
  rolling-7 trough **176 on 09-25**, local peak **235 on 10-09**. 4-week blocks 861 vs 1,150 =
  0.9302/week; 3-week 0.9315; post-peak average 0.9374; 4-weekly-point regression **1.014**;
  14-day fit **1.054**. **Adopted ĝ = 0.9759/week (−2.4%), halving 199 days, Rt proxy 0.947.**
  The D/C ratio has not drifted over eleven weeks, so deaths are moving *with* cases, not lagging
  a case fall.

Both current regimes are therefore "**flat, with a shallow downward drift**". Turning points are
assessed against that.

### 5.2 Operationalisation — and the one change from last round

For each path and horizon k: `W_k = new_k × 7 / dowsum_k` is the **day-of-week-corrected**
weekly-equivalent new count at the endpoint (dowsum = 7.8842 / 7 / 7 / 7 for cases, 8.0318 / 7 /
7 / 7 for deaths), `c_k = ln(W_k / L₀)` the net endpoint change (L₀ = the adopted trailing level:
cases 449.7, deaths 222.6) and `t_k = days_from_anchor / 7` (1.143, 2.143, 3.143, 4.143).

| regime | rule on `c_k` | reading |
|---|---|---|
| `reacceleration` | `c_k > ln 1.075` | net **up** more than 7.5% at the endpoint |
| `peak_decline` | not reaccel. and `c_k ≤ (ln ĝ − 0.090)·t_k` | net down and declining **materially faster** than now, sustained to the endpoint |
| `plateau` | not reaccel., not peak, and `c_k ≥ min((ln ĝ + 0.040)·t_k, 0)` | the decline has **stopped**: net change between 0 and +7.5% (an up-then-down path lands here) |
| `continued_trend` | everything else | still declining at about the present rate |

**The change from 2026-10-06 is the `min(·, 0)` cap, and it is forced by the data.** With
ĝ_cases = 0.9657 and ĝ_deaths = 0.9759, `ln ĝ + 0.040` is **positive** for both metrics
(+0.0051 and +0.0156 per week). Without the cap the plateau bar would drift *upward* with the
horizon — at +4 it would demand a net endpoint change of +2.1% (cases) or +6.5% (deaths) against
a reacceleration cut at +7.5%, leaving a bucket 0.8% wide for deaths and a published probability
of 0.01. Capping the cumulative flat margin at `c = 0` makes `plateau` mean exactly what §3.2 of
the specification says — *net near-zero change* — at every horizon, and keeps the four regimes
mutually exclusive and exhaustive. Because the cap binds at every cell this round,
`flatter_margin_log = 0.040` is retained for continuity but is **not binding** (it would bind only
if ĝ fell below exp(−0.040) = 0.961). `steeper_margin_log = 0.090` (0.095 last round) is the only
other margin.

Resulting thresholds, expressed directly as counts on the published `new` scale:

| metric | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases: `peak_decline` if new ≤ | **439** | **344** | **304** | **268** |
| cases: `plateau` if new ≥ | **507** | **450** | **450** | **450** |
| cases: `reacceleration` if new > | **545** | **483** | **483** | **483** |
| deaths: `peak_decline` if new ≤ | **224** | **174** | **155** | **139** |
| deaths: `plateau` if new ≥ | **255** | **223** | **223** | **223** |
| deaths: `reacceleration` if new > | **275** | **239** | **239** | **239** |

### 5.3 Published probabilities, and how each follows from the Numbers distribution

Every probability is the **weight of Numbers paths falling in that regime** — the same 240,000
paths, classified one by one, with the path weights summed. No path is classified from the median.
Unrounded path fractions in brackets.

| metric | horizon | continued_trend | any_substantial_change | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|
| cases | +1 | 0.26 (.2635) | **0.74** | 0.14 (.1363) | 0.27 (.2712) | **0.33** (.3290) |
| cases | +2 | 0.34 (.3370) | 0.66 | 0.10 (.0964) | 0.22 (.2228) | **0.34** (.3438) |
| cases | +3 | **0.38** (.3745) | 0.62 | 0.07 (.0725) | 0.20 (.1990) | 0.35 (.3541) |
| cases | +4 | **0.39** (.3856) | 0.61 | 0.06 (.0567) | 0.18 (.1833) | 0.37 (.3743) |
| deaths | +1 | 0.22 (.2225) | **0.78** | 0.13 (.1276) | 0.29 (.2878) | **0.36** (.3621) |
| deaths | +2 | 0.30 (.2965) | 0.70 | 0.09 (.0936) | 0.24 (.2369) | **0.37** (.3730) |
| deaths | +3 | 0.33 (.3349) | 0.67 | 0.07 (.0721) | 0.22 (.2163) | **0.38** (.3767) |
| deaths | +4 | 0.35 (.3495) | 0.65 | 0.06 (.0570) | 0.20 (.2021) | **0.39** (.3914) |

*(Published values are the path fractions rounded to 2 dp, with the single largest regime
absorbing the ≤0.01 rounding residual so the four sum to exactly 1.)*

**Worked trace for cases at +1, readable straight off the Numbers CSV.** L₀ = 449.7, dowsum =
7.8842, so `W₁ = new₁ × 7/7.8842` and `new₁ = W₁ × 1.1263`.

* `reacceleration` needs `W₁ > 449.7 × 1.075 = 483.4`, i.e. **new₁ > 544.5**. The CSV has
  hi50 = 571 (75th pct), hi40 = 554 (70th) and hi30 = 538 (65th), so F(544.5) ≈ 0.670 and
  P ≈ **0.33** ✓.
* `plateau` needs `c₁ ≥ 0`, i.e. `W₁ ≥ 449.7`, i.e. **new₁ ≥ 506.5**, and not reacceleration.
  The CSV has median = 498 (50th), hi10 = 510 (55th) and hi20 = 524 (60th), so F(506.5) ≈ 0.535
  and P ≈ 0.670 − 0.535 = **0.14** ✓.
* `peak_decline` needs `c₁ ≤ (ln 0.9657 − 0.090) × 1.1429 = −0.14269`, i.e. `W₁ ≤ 390.0`, i.e.
  **new₁ ≤ 439.2**. The CSV has lo50 = 434 (25th pct) and lo40 = 447 (30th), so F(439.2) ≈ 0.270
  and P ≈ **0.27** ✓.
* `continued_trend` = 1 − 0.33 − 0.14 − 0.27 = **0.26** ✓.

The validator re-derives all 24 of these boundary probabilities from the published Numbers
quantiles by linear interpolation and requires each to be within 0.045 of the published value;
all 24 pass.

**Why the shape is what it is.**
* `continued_trend` **rises** with horizon (0.26 → 0.39 cases, 0.22 → 0.35 deaths) because the
  `peak_decline` boundary is defined on the *average* rate to the endpoint: sustaining an average
  of ≤ −12.5%/week for four consecutive weeks is much harder than for one, so paths migrate out
  of `peak_decline` (0.27 → 0.18) and into `continued_trend`.
* `plateau` **falls** (0.14 → 0.06) because it is a fixed 7.5%-wide band in level terms while the
  predictive log-sd grows from 0.21 to 0.50: a band of fixed width captures ever less of an
  ever-wider distribution.
* `reacceleration` **rises** (0.33 → 0.37, 0.36 → 0.39) because it is defined on the endpoint
  level, whose spread grows faster than its median falls, and because the bloc-B regime shocks and
  the diffuse North Kivu attractor both act late.
* Probabilities are point-in-time and need not be monotone; here they happen to be monotone in
  each direction.

**`reacceleration` is the modal regime at six of eight cells, and that is the honest reading, not
an artifact.** When the current regime is already within 3.4%/week of flat, the `continued_trend`
bucket is narrow in *level* terms — at +1 for cases it is the single band [439, 507], a 15% range
against a predictive log-sd of 21% — so an honest wide distribution necessarily puts large mass
on either side of it. The published numbers say: *the curve is flat, it will probably stay within
a modest distance of where it is, and if it breaks it is somewhat more likely to break upward than
downward* — which is exactly what a 42%-and-growing North Kivu against a 48%-and-declining Ituri
implies. The median path itself lands in `continued_trend` at all eight cells (where it is the modal regime
at cases +3 and +4 and the second-largest elsewhere), and that is reported rather than smoothed
away.

**Reporting artifacts can change the regime, and they do here.** The 13% reporting-shock mixture
moves roughly 2–3 points of probability into `plateau`/`reacceleration` at +1: a backlog release
of ×1.12–1.50 on an 8-day block is more than enough to push a flat path above the +7.5%
threshold. Three of the last eight days carried a reporting irregularity, so this is a live
mechanism, not a hypothetical one.

---

## 6. Deliverable 3.4 — Underreporting (present-state nowcast, keyed to 2026-10-10)

`forecasts/all/underreporting/2026-10-13_full.csv` — **6 rows** (3 quantities × 2 metrics).

### 6.1 The quantity

The share of **true** cases (by symptom onset) and **true** deaths (by date of death) occurring up
to 2026-10-10 that is **never** reported as confirmed. Reports that are merely pending are *not*
underreporting — they belong to §7. There are no horizons.

### 6.2 Signals triangulated

| signal | reading (with source) | direction |
|---|---|---|
| **Transmission outside known chains** | **~80% of new cases emerge outside recognised contact networks** (Africa CDC, 2026-10-01); 15–20% previously listed as contacts (MMWR, August) — consistent | strongly down |
| **Contact-listing shortfall** | **~14 contacts per confirmed case against a target of 60**, and **only ~23% of estimated contacts under follow-up** (Africa CDC); 10.6 vs ≥20 in August (MMWR) | strongly down |
| **Contact follow-up coverage (of those listed)** | **87.6% (09-16) → 74.7% (09-25) → 80.4% (10-04) → 81% (10-11)** (WHO DON619, ECDC): the September collapse has been **partly recovered** | **up, and new this round** |
| **Surveillance interruption** | surveillance strengthening halted in five health zones — Katwa, Beni, Butembo, Nizi, Nia-Nia (Africa CDC/CIDRAP, 2026-10-01); the October case rebound in exactly those North Kivu zones suggests partial resumption | down, but less than last round |
| **Community-death share** | **264 of 372 (71%) of deaths reported since 2026-09-25 occurred in communities** (WHO DON619), against 66% in early October and 59% in August (MMWR); 26 of 37 (70%) on 10-07 (source 14) | down for *cases* (found too late or not at all), **up for deaths** (the post-mortem net is working and widening) |
| **A documented missed case** | the Kenya-confirmed case **fell ill in the DRC and used several health facilities** before travelling, without being detected (source 4) | down, and **new this round** |
| **Isolation census vs confirmations** | suspects in isolation at a series maximum (1,066 on 10-06; weekly mean 953 vs 831) while confirmations fell 3%: **confirmations per isolation-day 0.0797 → 0.0671** | mildly **up** (a wider net at lower yield is better case-finding, not worse) |
| **Observed vs expected CFR** | reported CFR 4,336/8,978 = **0.4830** against a BDBV historical band of 0.30–0.50 | pins the *ratio* r_C/r_D, not the level |
| **Care-seeking / access barriers** | armed checkpoints, shifting front lines, "new hotspots emerge every week", 65 of 167 health zones now affected (MSF; ECDC) | down |
| **Detection capacity** | 25 laboratories, up to 2,500 tests daily, ~1,400 beds in 49 treatment centres (UN, 09-23); MSF alone 480+ beds | up — the binding constraint is finding people, not confirming them |
| **External calibration** | Dalziel 2018: 0.27–0.68 early, ≥0.83 by month ~10; this outbreak is ~5 months from declaration | anchors the level band |
| **Suspected cases never tested** | **could not be assessed** — `national_cumulative_suspected_cases` ends 2026-08-04 and `..._under_investigation` 2026-07-11 | — |
| **Serosurvey / capture–recapture / burial-registry comparison** | **could not be assessed** — none available in-repo or publicly | — |
| **Province-specific reporting rates** | **could not be assessed** — no provincial denominator of suspected cases or deaths is published | — |

### 6.3 One distribution, three monotone transforms

The case reporting rate is a logit-normal, `r_C = expit(logit(0.630) + 0.610·z)` with z ~ N(0,1);
the death reporting rate is the **comonotone** transform
`r_D = expit(logit(0.630) + 0.610·z + δ)` with `δ ~ N(0.520, 0.285)` — the *same* z, so the two
are coupled, and δ carries the evidence that deaths are better ascertained than cases.
`underreporting_rate = 1 − r` and `underreporting_factor = 1/r` are monotone **decreasing**
transforms of the same draw, so medians map to medians and the interval bounds swap sides.
400,000 draws.

| metric | quantity | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| cases | reporting_rate | 0.384 | 0.530 | **0.630** | 0.720 | 0.823 |
| cases | underreporting_rate | 0.177 | 0.280 | **0.370** | 0.470 | 0.616 |
| cases | underreporting_factor | 1.22 | 1.39 | **1.59** | 1.89 | 2.60 |
| deaths | reporting_rate | 0.486 | 0.645 | **0.741** | 0.819 | 0.896 |
| deaths | underreporting_rate | 0.104 | 0.181 | **0.259** | 0.355 | 0.514 |
| deaths | underreporting_factor | 1.12 | 1.22 | **1.35** | 1.55 | 2.06 |

Transform checks: 1 − 0.823 = 0.177 ✓; 1 − 0.384 = 0.616 ✓; 1/0.823 = 1.215 → 1.22 ✓;
1/0.384 = 2.604 → 2.60 ✓; 1/0.630 = 1.587 → 1.59 ✓; deaths 1 − 0.896 = 0.104 ✓,
1 − 0.486 = 0.514 ✓, 1/0.486 = 2.058 → 2.06 ✓, 1/0.741 = 1.350 → 1.35 ✓. (The published factor
uses the unrounded percentile of r, so a check against the 3-dp rate can differ by ≤0.01 in the
last place; the validator allows exactly that tolerance and all 114 transform checks pass.)

**Internal consistency on the level.** `r_C/r_D = 0.630/0.741 = 0.850`, so the implied **true**
CFR is `0.4830 × 0.850 = 0.411`; across the coupled ensemble the 5th/50th/95th percentiles of the
implied true CFR are **0.338 / 0.417 / 0.476** — entirely inside the BDBV historical 0.30–0.50
band. On the weekly rather than cumulative ratio (0.4936) the implied true CFR is 0.420, still
inside the band. That the case/death ascertainment gap independently reproduces a plausible BDBV
lethality is the main reason to trust the *relative* calibration even though the *absolute* level
rests on judgment.

**Movement from the prior.** Cases **0.635 → 0.630**; deaths **0.747 → 0.741**. Both move only
marginally, and deliberately so: this round brought one clearly positive signal (contact
follow-up recovering 74.7% → 81%, with the isolation census at a maximum) and two clearly
negative ones (the community-death share rising 66% → 71%, and a documented case that passed
through several DRC health facilities undetected and was confirmed only in Kenya). The small net
downward move reflects the fact that the negatives speak directly to *case* ascertainment while
the positive speaks to *process* coverage.

---

## 7. Deliverable 3.5 — Late reporting (cohort week ending 2026-10-11)

`forecasts/all/future_underreporting/2026-10-13_full.csv` — **18 rows** (9 per metric).

### 7.1 The quantity and the construction

The cohort is cases **by symptom onset** and deaths **by date of death** in 2026-10-05 … 10-11,
restricted to those that **will eventually be reported as confirmed** (so the delay CDF integrates
to 1; never-reported events live in §6). Cohort days carry ages 6 … 0 at 2026-10-11, weighted by
the current trend (−0.50%/day, from ĝ_cases = 0.9657), giving a mean cohort age of **3.02 days**.

Delay distributions are three-component gamma mixtures built from the evidence:

**Cases (onset → confirmed report), mean 11.7 days:**

| weight | mean | sd | what it is |
|---|---|---|---|
| 0.58 | 7.3 d | 4.2 | live case-finding: onset → alert → sample → sitrep. Mean lowered from 7.5 because contact follow-up recovered from 74.7% to 81% and the isolation census is at a maximum |
| 0.35 | 12.3 d | 5.5 | post-mortem detection: onset → death (**9.3 d**, source 9) + ~3 d to confirm and publish. Weight raised from 0.33: 71% of recent deaths are community deaths (WHO DON619) and ~48% of confirmed cases die, so ≈ 0.48 × 0.71 = **34%** of confirmed cases are plausibly first detected at or after death — matching the UN's "approximately one in three" |
| 0.07 | 45 d | 30 | retrospective case-finding / data reconciliation in newly affected and previously unworked zones |

**Deaths (date of death → confirmed-death report), mean 5.3 days:**

| weight | mean | sd | what it is |
|---|---|---|---|
| 0.30 | 2.0 d | 1.3 | death in a treatment centre of an already-confirmed case |
| 0.67 | 5.5 d | 3.4 | community death requiring post-mortem confirmation |
| 0.03 | 35 d | 25 | retrospective reconciliation |

The ETU/community split is **0.30 / 0.67** against last round's 0.36 / 0.61, driven directly by
WHO DON619's **264 of 372 = 71%** community share over 2026-09-25 … 10-06 (source 14's single-day
26 of 37 = 70% agrees). This is the single largest parameter change in §7 and it is what pushes
`unreported_this_week` for deaths from 0.594 to **0.618**.

Cross-check against the benchmark (source 11: 50% recorded by ~6 days, 90% by ~13 days): the case
mixture reaches 50% at about day **8.7** and 90% at about day **19.9**; deaths at **3.7** and
**9.9**. Slower than the European reference system, which is the expected direction for a rural,
access-constrained, partly post-mortem detection system. **In-outbreak corroboration** carried
forward: Africa CDC's week-of-onset count of 278 against the repo's report-date count of 383 for
the week ending 2026-09-27 implies roughly 27% of that week's eventual reports had not yet
arrived at the time of their briefing, consistent with a mean delay near 10 days once the
briefing's own lag is allowed for.

Uncertainty: a shared lognormal factor on all component scales (log-sd 0.22), a per-component
factor (log-sd 0.12), and a Dirichlet (concentration 50) on the mixture weights. 120,000
scenarios. On **every scenario** the identities hold **exactly** (verified: maximum absolute
error 0.0):
`unreported_this_week = Σ_k late_report_+k + still_unreported_+4` and
`still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j`,
because all three are computed from the same mixture CDF F:
`still_+k = Σ_j w_j (1 − F(age_j + 7k))`. Quantiles are then taken across scenarios, so the
identities hold only approximately for the medians — while at every quantile level
`still_unreported` is non-increasing in k and ≤ `unreported_this_week` (enforced and verified at
all 19 levels).

### 7.2 Published medians

| metric | unreported_this_week | late +1 | late +2 | late +3 | late +4 | still +1 | still +2 | still +3 | still +4 |
|---|---|---|---|---|---|---|---|---|---|
| cases | **0.889** | 0.464 | 0.268 | 0.082 | 0.023 | 0.423 | 0.151 | 0.070 | **0.044** |
| deaths | **0.618** | 0.498 | 0.081 | 0.011 | 0.004 | 0.111 | 0.029 | 0.015 | **0.011** |

Median identity check: cases 0.464 + 0.268 + 0.082 + 0.023 + 0.044 = **0.881** against 0.889
(0.8 pp apart — the expected small gap between medians of sums and sums of medians); deaths
0.498 + 0.081 + 0.011 + 0.004 + 0.011 = **0.605** against 0.618 (1.3 pp).

### 7.3 Reading, and the signals that could not be assessed

* **Right-truncation is large for cases and moderate for deaths.** 88.9% of the cases with onset
  in the week just ended have not yet been confirmed; 61.8% of its deaths. The difference is
  structural, not a modelling choice: the case cohort's clock starts at *symptom onset* and must
  run through care-seeking, alerting and confirmation, whereas the death cohort's clock starts at
  *death*, by which point 30% of the events belong to already-confirmed cases and need only to be
  recorded.
* **Delay shape: fast catch-up with a persistent tail.** 46.4% of the case cohort's eventual
  reports arrive in the first following week and a further 26.8% in the second; **4.4% arrives
  after four weeks**. This is not a queue-limited laboratory system — 25 laboratories against ~64
  confirmations a day — it is an access-limited field system.
* **Metric difference, stated explicitly:** deaths backfill about **3.8× faster** than cases at
  +1 (still_+1 0.111 vs 0.423) and the gap persists at every quantile. The gap narrowed slightly
  from last round (4.1×) because the rising community-death share slows death reporting too.
* **Could not be assessed:** (i) the *trend* in the delay distribution — no line list with onset
  dates exists in the repo, and the confirmation-yield series (§3.3) confounds delay with
  ascertainment; (ii) any direct onset-to-report distribution for this outbreak — the components
  are assembled from the published onset-to-death parameter, the ETU/community death split and a
  generic surveillance benchmark; (iii) whether the three reporting irregularities in the anchor
  week (no 10-03 row, blank 10-07 and 10-08) reflect publication delay rather than data delay —
  the external day-by-day figures in source 14 suggest publication, which would mean the backlog
  is shorter than modelled; (iv) whether the five interrupted health zones will be fully reopened
  inside the window, which is the single biggest lever on the retrospective component.

---

## 8. Deliverable 3.3 — Spillover

`forecasts/all/spread/2026-10-13_full.csv` — **80 rows** (9 neighbours + ANY_NEIGHBOUR, × 2 events
× 4 horizons).

### 8.1 Hazard model

Importations into neighbour *i* follow an inhomogeneous Poisson process whose daily intensity is
**the same DRC daily reported-incidence path used in Numbers**:

    h_i(d) = λ_U · ξ · w_i · μ_C(d)

* `λ_U` = confirmed-importation hazard **per reported DRC case** for Uganda, the reference
  corridor, calibrated from the repo plus one named external event:
  Uganda recorded new confirmed cases on **9 distinct report days** over the first **1,048** DRC
  confirmed cases (to 2026-06-21, Uganda's last new case) and **zero** over the following
  **7,930** (to the anchor 8,978). The early regime — no border screening, outbreak not yet
  characterised — is down-weighted rather than discarded. In addition, **Kenya's 2026-10-06
  confirmed case travelled by road from Beni (North Kivu) to Kampala before flying to Nairobi**
  (source 4): an infected traveller **crossed the Uganda land border and was not confirmed there**.
  That is a genuine Uganda-corridor importation that happened not to be detected in Uganda, and it
  is counted as **half** an event (`kenya_transit_weight = 0.5`).
  `λ_U ~ Gamma(a, b)` with `a = 0.5 + 0.03 × 9 + 0.5 = 1.27` and `b = 7,930 + 0.03 × 1,048 =
  7,961.4`, mean **1.595 × 10⁻⁴ per reported DRC case** (5th/50th/95th: 1.4e-5 / 1.2e-4 / 4.4e-4).
  **Sensitivity to that one judgment call**, on Uganda's +4 probability:
  weight 0 → **0.144**, 0.25 → **0.187**, **0.5 → 0.227**, 1.0 → **0.301**. Half an event is the
  adopted value because the traveller's onward flight means Uganda was transited rather than
  entered as a destination, while Uganda is now actively contact-tracing from that case — which
  raises, not lowers, the chance that any subsequent importation is detected and confirmed there.
* `ξ ~ LogNormal(0, 0.35)`, mean-preserving — a **shared** export-intensity factor (border volume,
  screening posture, regional alert level).
* `w_i` = corridor weight relative to Uganda = 1.0.

**Dependence assumption for ANY_NEIGHBOUR, stated and justified:** neighbours are *conditionally
independent given* (a) the shared DRC daily reported-incidence path drawn from the Numbers
ensemble and (b) the shared export-intensity factor ξ. Both are genuine common drivers — one
national epidemic, one national export environment — so the marginals are positively dependent and
ANY is computed directly from the joint simulation,
`P(ANY, k) = E_path[1 − exp(−Σ_i λ_U ξ w_i X_k)]`, not from a product formula. After rounding to
3 dp the published ANY is clamped into `[max_i p_i, min(1, Σ_i p_i)]` of the published
per-neighbour values so the stated bound holds on the file exactly as written (the clamp was not
binding: the raw ANY values were 0.1203 / 0.2045 / 0.2740 / 0.3335).

### 8.2 Corridor weights, and how the DRC trajectory near each border enters

Each `w_i` combines (1) the share of **currently active** DRC transmission in provinces adjacent
to *i*, (2) movement-corridor intensity, (3) the neighbour's ability to detect and officially
confirm a case. `q_i` is the probability that an importation seeds at least one **detected**
locally-acquired case.

| neighbour | adjacent DRC provinces (share of *current* incidence) | corridor | detection | `w_i` | `q_i` | imported by +4 |
|---|---|---|---|---|---|---|
| **Uganda** | Ituri (50%) **and** North Kivu (42%) — essentially the entire active epidemic; **the growing bloc, Beni/Butembo/Katwa, sits on the Kasindi–Mpondwe axis, and the Kenya case used exactly that road** | 7 PoEs, **4,357 mean daily passengers** (repo mobility README); Kamango/Busunga 1,308/d, Mutwanga/Mpondwe 1,047/d | strong, and currently heightened: contact tracing active from the Kenya case | **1.000** | 0.28 | **0.229** |
| **South Sudan** | Ituri's Aru/Aba northern tip; Haut-Uélé incl. **Dungu, "bordering South Sudan"** (Haut-Uélé ≈ 24/wk, sustained) | substantial informal and displacement movement; no volume data in repo | weak | **0.250** | 0.50 | 0.070 |
| **Rwanda** | North Kivu (Goma–Rubavu, very high volume) and South Kivu (3 cases) | very high volume, but the North Kivu caseload is Beni/Butembo/Katwa, ~250–350 km north of Goma | strong | **0.150** | 0.22 | 0.043 |
| **Central African Republic** | Bas-Uélé (13 cases) and Sud Ubangi (2) | Zongo–Bangui is a major crossing | weak | **0.090** | 0.48 | 0.026 |
| **Burundi** | South Kivu (3 cases) — Uvira–Gatumba | busy crossing, negligible adjacent incidence | moderate | **0.058** | 0.38 | 0.017 |
| **Republic of the Congo** | Sud Ubangi / Équateur river borders | river crossings; Kinshasa–Brazzaville via internal travel | moderate | **0.055** | 0.40 | 0.016 |
| **Tanzania** | Lake Tanganyika ferries from South Kivu / Tanganyika | low, far from active zones | moderate | **0.035** | 0.28 | 0.010 |
| **Zambia** | Haut-Katanga (Kasumbalesa) — no cases | very high trade volume but ~1,500 km from the epidemic | moderate | **0.028** | 0.30 | 0.008 |
| **Angola** | Kongo Central / Kwango / Lualaba — no cases | far | moderate | **0.022** | 0.32 | 0.007 |

Each weight carries a floor of ~0.02 for long-range internal mobility (a case travelling within
DRC before crossing). Changes from last round: **Rwanda 0.140 → 0.150** (North Kivu is now 42% of
incidence, not 36%) and **Burundi 0.055 → 0.058**; **Uganda's `q_i` 0.30 → 0.28** because Uganda
is on heightened alert and more likely to contain an importation before it generates a detected
secondary case.

**Ordering cross-check against the published model (source 13).** Its whole-outbreak,
Ituri-calibrated importation probabilities imply relative hazards (via −ln(1−p), scaled to
Uganda) of Uganda 1.00, South Sudan 0.415, Rwanda 0.032, Burundi 0.007. The weights above preserve
that *ordering* exactly but are flatter for Rwanda and Burundi, deliberately: that model is
calibrated on **Ituri** transmission, and 42% of current incidence is now in **North Kivu**.

**How §4/§5 enter each neighbour's number.** The hazard is proportional to `μ_C(d)`, the *same*
daily reported-incidence path, so the whole spillover block inherits the Numbers distribution: the
median cumulative DRC reported cases over the four blocks are **500 / 937 / 1,364 / 1,787**
(against the Numbers CSV's median cumulative minus the anchor: 498 / 935 / 1,362 / 1,786 —
identical to within Monte-Carlo and rounding error). Uganda's +4 probability is
`E[1 − exp(−λ_U ξ X₄)] = 0.229`. **The composition matters and it points at Uganda**: the bloc
that is *growing* (North Kivu) is on the Uganda border, and the bloc that is *falling* (Ituri)
borders Uganda and South Sudan. Conversely, the `reacceleration` mass in §5 is exactly what
populates the upper tail of these probabilities — on the paths where DRC reaccelerates, cumulative
exposure at +4 exceeds 3,000 and Uganda's conditional importation probability exceeds 0.35.

**Movement from last round.** ANY_NEIGHBOUR at +4 rises **0.230 → 0.334** and Uganda
**0.156 → 0.229**. Cumulative four-week exposure is essentially unchanged (1,787 vs 1,773), so
**almost the whole rise is the hazard re-estimate**: λ_U mean 1.037e-4 → 1.595e-4 (**×1.538**),
being **×1.649** from counting the Kenya transit as half an event and **×0.933** from the extra
536 DRC confirmed cases with no Uganda confirmation. A smaller part comes from the Rwanda and Burundi weight increases.

### 8.3 Local transmission

Local transmission requires an importation, then `Bernoulli(q_i)`, then a full generation: the
secondary case is confirmed at `t_import + Gamma(mean 15.4 d, sd 9.3 d) + Gamma(mean 5 d, sd 3 d)`.
This is computed exactly, not by a first-event approximation:
`Λ_loc,i(k) = λ_U ξ w_i q_i Σ_{u≤d_k} μ_C(u) F_delay(d_k − u)`, which makes
`local_transmission ≤ imported_case` true by construction (since q_i ≤ 1 and F ≤ 1) and puts
essentially zero probability inside the 8-day +1 block (every neighbour 0.000 at +1, ANY 0.000),
rising to ANY **0.051** by +4. `q_i` is highest for South Sudan (0.50) and CAR (0.48), where
response speed is weakest, and lowest for Rwanda (0.22); Uganda's 0.28 reflects both a strong,
currently heightened response and the in-repo precedent that its 15 importations generated 5
locally-acquired cases.

### 8.4 Published ANY_NEIGHBOUR and the bounds

| event | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| imported_case | **0.120** | **0.204** | **0.274** | **0.334** |
| local_transmission | **0.000** | **0.005** | **0.023** | **0.051** |

Bound check at +4 for `imported_case`: `max_i p_i = 0.229` (Uganda) ≤ **0.334** ≤
`Σ_i p_i = 0.229 + 0.070 + 0.043 + 0.026 + 0.017 + 0.016 + 0.010 + 0.008 + 0.007 = 0.426` ✓.
For `local_transmission` at +4: 0.026 ≤ **0.051** ≤ 0.052 ✓ (the sum is nearly the ANY because
these probabilities are small enough that the inclusion–exclusion correction is negligible).
All 20 series are non-decreasing across +1 … +4 and `local ≤ imported` at all 40 cells.

### 8.5 Drivers I could not assess

(i) Crossing volumes for any border other than Uganda's — the repo carries PoE data only for the
7 DRC→Uganda points, so the other eight corridors are weighted on geography and qualitative
reporting alone. (ii) Current screening coverage or alert-system performance in any neighbour —
no in-repo indicator, and the Uganda dashboard has been static since 2026-07-28. (iii) The 2026
displacement picture — the repo's IDP matrices end 2025-12-22 and predate this outbreak.
(iv) Whether population movement out of Beni/Butembo toward Uganda has changed since those zones
became the growth front, which is the single driver most likely to make Uganda's number too low;
the Kenya case is one data point suggesting it has not fallen. (v) Whether the Kenya case's
Kampala contacts generate a Uganda case inside the window — Uganda's tracing is ongoing at the
cutoff and no outcome is published; this is *not* modelled as a separate pulse, which if anything
makes Uganda's +1 and +2 probabilities conservative.

---

## 9. Cross-deliverable coherence

### 9.1 Numbers ↔ turning points

The regime probabilities are computed **from the Numbers ensemble itself** — the same 240,000
paths, classified one by one with the path weights summed per regime (§5.2–5.3). Nothing is
classified from the median. The validator re-derives each regime boundary as a count threshold on
`new_k` and confirms the published probability can be read off the published Numbers quantiles at
all 24 boundary cells (tolerance 0.045; the worked trace in §5.3 reproduces 0.33 / 0.14 / 0.27 /
0.26 from the CSV columns alone).

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases: weekly-equiv median vs L₀ = 449.7 | 442 → continued_trend (0.26; modal reacceleration 0.33) | 430 → continued_trend (0.34; reacceleration 0.34, modal on the unrounded .3438 vs .3370) | 419 → continued_trend (**modal** 0.38) | 413 → continued_trend (**modal** 0.39) |
| deaths: weekly-equiv median vs L₀ = 222.6 | 221 → continued_trend (0.22; modal reacceleration 0.36) | 217 → continued_trend (0.30) | 211 → continued_trend (0.33) | 209 → continued_trend (0.35) |

The median path lands in `continued_trend` at **all eight** cells, which is the consistency the
two deliverables must have: the Numbers median is a shallow continuation, and `continued_trend` is
the regime that contains it. `continued_trend` is also the *modal* regime at two of the eight
cells (cases +3 and +4); at the other six `reacceleration` is modal. That a wide predictive
distribution can put more mass in a neighbouring regime than in the one containing its own median
is a statement about the width of the distribution relative to the regime bands (the four regimes
are not equal-probability intervals), and is explained in §5.3 rather than smoothed away.

### 9.2 Numbers ↔ underreporting

**The Numbers CSV forecasts *reported confirmed* counts, so the §6 reporting rate does not scale
it.** Ascertainment enters only through *changes* over the window, and §4.4 states the assumption:
**stable in expectation**, with a two-sided 13% reporting-shock mixture carrying both the "five
zones reopen and release a backlog" and the "new remote zones lower ascertainment" risks. The §6
level (r_C = 0.630) therefore implies, but does not alter, a **true** current incidence of about
449.7 / 0.630 ≈ **714 cases/week** and 222.6 / 0.741 ≈ **300 deaths/week**.

**The reported death-to-case relationship is kept consistent with the different ascertainment of
the two metrics.** The forecast's reported D/C ratio (0.4936 observed now, 0.510 / 0.505 / 0.504 /
0.506 on the published median blocks, with a composition-implied drift of +1.5% over the window)
is a *reported* quantity reproduced by the provincial CFR composition to within 2.2% with no free
parameter (§3.8). Dividing it by r_C/r_D = 0.850 gives an implied *true* weekly CFR of **0.420**
now and 0.426 at +4 — both inside the BDBV historical 0.30–0.50 band, and the drift is
attributable to North Kivu's genuinely higher lethality (57.1% reported) rather than to any
assumed change in ascertainment. If instead I had assumed equal ascertainment of cases and deaths,
the implied true CFR would be 0.494 — at the very top of the historical band — which is itself
evidence for the δ > 0 coupling in §6.3.

### 9.3 Late reporting ↔ underreporting

The two **partition** the missing reports: §6 covers reports that never arrive, §7 the delay among
reports that do. Assuming the cohort's ascertainment matches §6, the implied share of the cohort's
**true** events reported by +k is `reporting_rate × (1 − still_unreported_+k)`:

| metric | by +1 | by +2 | by +3 | by +4 | eventual ceiling (= reporting_rate) |
|---|---|---|---|---|---|
| cases | 0.630 × (1 − 0.423) = **0.364** | **0.535** | **0.586** | **0.602** | 0.630 |
| deaths | 0.741 × (1 − 0.111) = **0.659** | **0.720** | **0.730** | **0.733** | 0.741 |

Each series rises toward, and never exceeds, its own ceiling ✓ (checked by the validator at every
k). The readings are plausible: five weeks after onset about 60% of the week's true cases have
been confirmed and a further 2.8% will still arrive, with 37% never confirmed; for deaths the
figure is 73% within five weeks against a 26% ceiling of never-confirmed deaths.

**A consistency check that ties the two to the Numbers anchor.** In an approximately stationary
reporting system the number of confirmations published in a week equals the eventual confirmations
of one onset cohort, i.e. `r_C × T` where T is the cohort's true size. With 449.7 published in the
anchor week, T ≈ 449.7/0.630 = **714 true cases/week** — exactly the figure §9.2 derives from the
other direction — and an underreporting factor of 714/449.7 = **1.588** against the published
median **1.59** ✓.

### 9.4 Late reporting ↔ numbers

The DRC series is published on a **report-date** basis, so every late report lands in the reported
count on the day it arrives, not on its onset day. The Numbers model is fitted and simulated on
exactly that basis, which means the backlog arrival is already inside it — but the two must agree
on *how much* backlog is in flight, and they do:

* §7 says 88.9% of the week-to-10-11 case cohort is still unreported and 46.4% of it will arrive
  in the week ending 10-18, i.e. **0.464 × 714 ≈ 331 of the +1 block's reports come from that one
  cohort alone**; the rest of the +1 block's 498 comes from the week ending 10-18 (young, so
  little of it is reported yet) and from the tails of earlier cohorts. In a stationary system
  these sum back to ≈ r_C × T per week = 449.7/week, i.e. **506.5** over the +1 block's day-of-week
  weight of 7.8842 — against the published **498**, the **1.7%** gap being exactly the modelled fade. **The two
  deliverables are describing the same flow.**
* **Reading the recent dip and rebound in the light of §7.** The 09-19 … 09-25 trough (375) is, on
  a report-date series with a ~10-day mean delay, mostly the *reporting* of onsets around
  09-09 … 09-15 — the period in which Africa CDC says surveillance was interrupted in five zones.
  The rebound to 504 by 10-06 is then the arrival of what those zones subsequently produced plus
  genuine North Kivu growth, and the settling back to 447.5 is that catch-up pulse passing
  through. This is why the model takes neither 504 nor 375 as the level: L₀ = 449.7 with
  `level_logsd = 0.085` spans 391–518 at 90%.
* The `p_report_shock = 0.13` mixture in §4.1 and the 4.4% four-week-plus tail in §7 are the two
  faces of the same phenomenon and are parameterised together: a backlog release of ×1.12–1.50 on
  one block is the Numbers-side image of §7's retrospective component. The three reporting
  irregularities in the anchor week (§3.1) are why both were nudged up this round.

### 9.5 Spillover ↔ the rest

Same anchor (8,978 / 4,336 at 2026-10-10), same horizons, same hotspot read. The spillover hazard
is driven by **the Numbers ensemble's own daily reported-case path**, so the two are coupled path
by path rather than through a point estimate: the median cumulative exposures 500 / 937 / 1,364 /
1,787 reproduce the Numbers median cumulative minus the anchor (498 / 935 / 1,362 / 1,786) to
within 0.4%, which the validator checks at every horizon.

The §3.4 composition drives every corridor weight. The three statements that make this round's
spillover different are the same three that drive Numbers and Turning points:
**(i)** Ituri is falling at −9.0%/week, which slowly pulls down the Uganda-north and South Sudan
corridors; **(ii)** North Kivu is growing and is now **42%** of incidence, and its growth front
(Beni, Butembo, Katwa, Alimbongo) sits on the Uganda border axis and 250–350 km from Rwanda, which
pushes Uganda and Rwanda up; **(iii)** the national curve is flat rather than falling, so
four-week cumulative exposure stays near 1,800 reported cases. The §5 `reacceleration` mass
(0.33–0.39) is the same object as the upper tail of these probabilities.

Underreporting enters spillover only through the hazard's calibration basis: `λ_U` is defined
**per reported DRC case**, and both its numerator (Uganda importations) and denominator (DRC
reported cases) are reported quantities, so no ascertainment correction is applied or needed. If
true DRC incidence is 1.59× reported, the true per-*infection* export hazard is 1/1.59 of λ_U —
the product, which is what the forecast uses, is unchanged. The Kenya case is, however, a direct
illustration of §6: a person who was infected in the DRC, used several DRC health facilities, was
**never counted in the DRC series**, and became a confirmed case only after two border crossings.

---

## 10. Self-check summary

| deliverable | path | rows | checks |
|---|---|---|---|
| 3.1 Numbers | `forecasts/all/numbers/2026-10-13_full.csv` | **16** | intervals ascending; non-negative integers; `+1` cumulative = anchor + `+1` new at **all 19 quantiles** for both metrics; cumulative ≥ anchor and non-decreasing across horizons at every level; median cumulative within 0.25% of anchor + Σ median new |
| 3.2 Turning points | `forecasts/all/turning_points/2026-10-13_full.csv` | **40** | `continued_trend + any_substantial_change = 1` exactly; `any = plateau + peak_decline + reacceleration` exactly; 2 dp; regimes derived path-by-path from the Numbers ensemble and **re-derivable from the published Numbers quantiles at all 24 boundary cells**; non-monotonicity permitted |
| 3.3 Spillover | `forecasts/all/spread/2026-10-13_full.csv` | **80** | 9 neighbours + ANY; non-decreasing in k for all 20 series; `local ≤ imported` at all 40 cells; ANY inside `[max_i p_i, min(1, Σ p_i)]` at all 8 cells; 3 dp |
| 3.4 Underreporting | `forecasts/all/underreporting/2026-10-13_full.csv` | **6** | intervals ascending; `underreporting_rate = 1 − reporting_rate` and `underreporting_factor = 1/reporting_rate` with bounds swapped, verified at all 19 quantiles; 3 dp / 2 dp |
| 3.5 Late reporting | `forecasts/all/future_underreporting/2026-10-13_full.csv` | **18** | identities exact on every one of the 120,000 scenarios (max abs error 0.0); `still_unreported` non-increasing in k and ≤ `unreported_this_week` at all 19 quantile levels; fractions in [0,1]; 3 dp; median identity within 1.3 pp |

Shared-frame columns (`forecast_date` 2026-10-13, `anchor_date` 2026-10-10, `days_from_anchor`
8/15/22/29, `horizon_date` 2026-10-18 / 10-25 / 11-01 / 11-08) are **byte-identical across every
CSV that carries them**, `current_week_ending` = 2026-10-11 in 3.5, and `horizon_week_ending`
equals `horizon_date` at the same `+k`. The anchor is re-read from
`data/processed/DRC_numerical_data_daily.csv` inside the validator and confirmed to be the last
reported row (2026-10-10, 8,978 / 4,336).

`reasoning/code/all_forecast_validate_2026-10-13.py`: **4,161 assertions, 4,161 passed, 0 failed.**
