# 2026 Bundibugyo EVD outbreak — DR Congo — complete forecast set

**`forecast_date` 2026-10-06 · `anchor_date` 2026-10-02 · information cutoff 2026-10-06T01:00Z ·
one shared frame across all five CSVs · `country` = DRC only**

---

## 0. Headline

**The decline is over, at least for now. Reported confirmed cases bottomed on 2026-09-25 and have
risen for a week; the national curve is best read as a shallow, stalling decline (≈ −4.5%/week
measured over 4-week blocks) in which a steadily falling Ituri is being offset by a growing North
Kivu. This round's central change is to stop forecasting a decline and start forecasting a
near-plateau — and to widen the bands, because last round's narrow, steep forecast was wrong at
the 94th percentile.**

1. **The rolling-7 turned up.** Confirmed cases: 596 (09-12) → **375 (09-25, trough)** → **453
   (10-02)**. The 7-day-on-7-day ratio has been **above 1 since 10-01** (1.062, 1.208). Deaths did
   the same: 303 (09-11) → **176 (09-25)** → **228 (10-02)**. Both metrics turned together, which
   is the main reason to read it as more than a single-series artifact.
2. **The robust rate is a 4-week block comparison, and it says −4.5%/week.** 28-day totals:
   2026-08-08…09-04 = **2,313**; 2026-09-05…10-02 = **1,920**. Ratio 0.8301 over four weeks =
   **0.9545/week**. Adopted current regime **ĝ_cases = 0.945/week**, Rt proxy **0.880**, halving
   time **86 d**; **ĝ_deaths = 0.938/week**, Rt proxy **0.865**, halving **76 d**.
3. **The composition read is now the opposite of last round's.** Ituri is genuinely declining
   (−9.5%/21 d, −32%/3 wk, two independent external measurements) and is **57% of current
   incidence**; **North Kivu is growing** — 100/wk (09-24…26) → **156/wk** (09-27…10-02), now
   **36–40% of new cases against 24% at the end of August**, with a new health zone (Alimbongo)
   added on 10-02. Last round I modelled North Kivu as collapsing at −43%/week. That was wrong.
4. **Part of the late-September dip was a surveillance artifact.** Africa CDC (2026-10-01) says
   the fall "may also reflect underreporting", with surveillance activities halted by insecurity
   and community resistance in **five health zones — Katwa, Beni, Butembo, Nizi, Nia-Nia** —
   three of which are exactly the North Kivu zones that dipped and rebounded. So the series is
   noisier than its Poisson content, and the current level (453) is genuinely ambiguous between
   ~380 and ~500. That ambiguity is priced as `catchup_logsd = 0.115`.
5. **The backtest says: do not extrapolate the measured growth rate at all.** Over every origin
   from 2026-07-25, a pure level-persistence forecast (α = 0) beats any retention of the reactive
   growth estimate at **all four horizons**, with bias −0.067/−0.103/−0.128/−0.164. The published
   median path is a 55/45 blend of the three-bloc mechanism and that persistence-with-decay path.
6. **The prior round under-predicted by 26% / 21%** (§2.4) after three consecutive
   over-predictions. The correction is structural (North Kivu's sign flipped) and distributional
   (the +1 log-sd goes 0.189 → **0.226**).

Published weekly-equivalent path for new confirmed cases: **453 → 423 → 410 → 398 → 394**
(−13% over four weeks, against last round's −36%). `continued_trend` is modal at seven of eight
metric × horizon cells (0.31 → 0.41 for cases), but `any_substantial_change` is **0.59–0.78**
everywhere: this is a genuinely uncertain, turning-point moment and the forecast says so.
No pharmaceutical lever can move the reported curve inside the window (§1.2 source 2).

---

## 1. Sources

### 1.1 Outbreak data — in-repo (every current-outbreak national count traces to these files)

| file | what is taken from it |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC daily cumulative confirmed cases / confirmed deaths / recovered / suspects-in-isolation, 2026-05-14 … **2026-10-02** (133 rows, 133 with cases and 133 with deaths) |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance: the maintained per-indicator GitHub CSVs (`INRB-UMIE/BDBV2026-Data`) now reach **2026-10-02** for cases (8,442), deaths (4,080), recovered (2,213) **and suspects-in-isolation (846)**; `github_parser_conflicts` resolution for 09-27 … 10-01 |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new / cumulative confirmed cases, 2026-05-15 … 2026-07-28 — used only for the spillover exportation base rate |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda dashboard snapshot: 20 cases (15 imported, 5 local), 2 deaths, 5,465 travellers screened, `dashboard_as_of_date` 2026-07-28 |
| `data/processed/README_bdbv2026_mobility_data.md` | DRC→Uganda point-of-entry passenger volumes (7 PoEs, 4,357 mean daily passengers); the absence of equivalent data for any other border |
| `data/processed/outdated_INSP_reports.csv` | superseded-sitrep audit; newest entry **2026-10-05**: the 2026-10-01 sitrep n°140 was superseded by n°141 (same report date) |
| `forecasts/all/*/2026-09-29_full.csv`, `reasoning/2026-09-29_all-forecast-full.md` | my own prior round — used only for scoring in §2.4, not copied |

**No current-outbreak national count in this document or in the five CSVs comes from the web or
from memory.** Web sources supply method parameters, historical analogues, qualitative response
context, and the *provincial composition* of incidence (structure, not a national count target);
each is cited inline with URL and date. **Where the web gives national totals they match the repo
exactly** (ECDC 8,442 / 4,080 as of 2026-10-02; Wikipedia 8,442 / 4,080; outbreaknewstoday daily
+76 on 10-01 and +66 on 10-02 — identical to the repo increments), so there is nothing to
reconcile. **One disagreement is recorded in §3.1.**

### 1.2 Method, parameter and context sources from the web (all accessed 2026-10-06, all published at or before the cutoff)

1. **Provincial composition at the anchor — the structural core of this round.**
   ECDC, *Ebola disease outbreak in the DRC and Uganda*,
   https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda
   (page updated **2026-10-05 16:30**, data **as of 2026-10-02**): 8,442 confirmed cases /
   4,080 deaths / 846 in isolation — **identical to the repo anchor** — with the provincial
   breakdown **Ituri 6,370 (2,933 deaths) · North Kivu 1,657 (979) · Haut-Uélé 352 (146) ·
   Tshopo 48 (16) · Bas-Uélé 10 (4) · South Kivu 3 (1) · Sud Ubangi 2 (1)**; 64 of 167 health
   zones in seven provinces; EU/EEA importation risk "very low".
   WHO Disease Outbreak News, *Ebola disease caused by Bundibugyo virus — DRC*,
   https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618 (published
   **2026-09-25**, data **as of 2026-09-23**): 7,890 / 3,799; **Ituri 6,032**, **North Kivu
   1,480**; Ituri "gradual decline from mid-August peak", North Kivu "substantial increase
   reaching highest levels mid-September" with a **59.7%** CFR, Haut-Uélé sustained, Tshopo
   renewed activity; risk **very high** in DRC, **high** for neighbouring countries, **low**
   regionally and globally; 83.4% of identified contacts monitored (26,980 of 32,342).
   → the three-bloc decomposition in §3.4 and the corridor weights in §8.
2. **Assessed intervention effect inside 2026-10-03 … 11-01: no measurable pharmaceutical
   effect; the non-pharmaceutical response explains Ituri but is not winning in North Kivu.**
   Washington Post, *Inside the study for a remedy to fight Congo's deadliest Ebola outbreak*,
   2026-10-03,
   https://www.washingtonpost.com/world/2026/10/03/congo-ebola-clinical-trial-vaccine-bundibugyo/4a870060-bee9-11f1-81fc-9b76f8343b6c_story.html
   (**direct fetch returned HTTP 403; used only via the search index**, which reports **more than
   250 participants enrolled** in the DRC Bundibugyo vaccine study as of early October 2026);
   UN News, *DR Congo receives 70,000 Ebola vaccine doses*, 2026-08,
   https://news.un.org/en/story/2026/08/1168174 and *Ebola vaccine research programme begins in
   DR Congo*, 2026-09, https://news.un.org/en/story/2026/09/1168381 (**70,000 Ervebo doses**
   available for a Phase 3 study, **20,000** allocated to the Ituri programme; it is **not known
   whether Ervebo gives meaningful protection against Bundibugyo virus**); C&EN,
   https://cen.acs.org/pharmaceuticals/vaccines/ebola-vaccine-trial-drc/104/web/2026/08.
   → **~250 study participants, against a national weekly incidence of ~450 confirmed cases and
   an at-risk population in the tens of millions, with cross-protection unestablished, cannot
   bend the national reported curve within four weeks.** The forecast therefore contains **no**
   vaccine effect. The *non-pharmaceutical* response (case-finding, isolation, safe burial,
   engagement) is treated as the mechanism behind Ituri's −11%/week and is modelled as
   *continuing there* (attractor g_A∞ = 0.93) while **not yet** bending North Kivu
   (g_B∞ = 0.95, reached only slowly).
3. **The late-September fall is partly a surveillance artifact — the single most important
   qualitative input this round.** Africa CDC via Xinhua, *Ebola case drop in DRC may mask
   continued spread*, **2026-10-01**,
   https://english.news.cn/africa/20261001/f3653305da3047b786469b0fd93127ed/c.html: Wessam
   Mankoula — *"Falling in this curve doesn't mean that the outbreak is totally under control"*;
   **~14 contacts identified per confirmed case against a target of 60**; **only ~23% of
   estimated contacts receive follow-up**; **nearly 80% of new cases emerge outside recognised
   contact networks**; **Ituri −32% over three weeks**, North Kivu still increasing; as of
   2026-09-29, 3,982 deaths among 8,224 confirmed cases (**matches the repo exactly**).
   CIDRAP, *DR Congo Ebola cases grow, deaths top 4,000 as officials struggle to ascertain
   numbers, trends*,
   https://www.cidrap.umn.edu/ebola/dr-congo-ebola-cases-grow-deaths-top-4000-officials-struggle-ascertain-numbers-trends
   (reporting 8,300 / 4,018, i.e. the repo's 2026-09-30 row): the decline *"may also reflect
   underreporting"*; *"The security situation and some of the community resistance … has led to
   the inability of our team to continue with strengthening surveillance activities"* in **five
   health zones (Katwa, Beni, Butembo, Nizi, Nia-Nia)**; contact follow-up 78.7% of those listed
   but **23% of expected volume**; weekly deaths 192, down from a mid-August peak of 364; weekly
   cases "278 … the lowest since mid-June" (see the disagreement note in §3.1); Tshopo and North
   Kivu climbing; North Kivu CFR 59.3% vs 48.4% nationally.
   → the level-uncertainty parameter, the `plateau`/`reacceleration` mass, and the downward move
   in the case reporting rate in §6.
4. **The response's own read: deteriorating, with new hotspots weekly.** MSF, *Ebola disease
   outbreak 2026: How MSF is responding*,
   https://www.doctorswithoutborders.org/latest/ebola-disease-outbreak-2026-how-msf-responding
   (last updated ≈ 2026-10-03): nine treatment centres in five provinces, **480+ beds**, 1,700
   staff, 2,770+ admissions since May; **North Kivu "nearly 40 percent of all newly confirmed
   cases nationwide — up from 24 percent at the end of August"**; *"new hotspots emerge every
   week"*; armed checkpoints, shifting front lines, terrain, and community-trust gaps.
   → g_B0 = 1.12 and the upward regime-shock weight on bloc B.
5. **Earlier qualitative context carried forward (published before the cutoff).** UN News via
   GlobalSecurity, 2026-09-23,
   https://www.globalsecurity.org/security/library/news/2026/09/sec-260923-unnews01.htm:
   **Ituri −26%, Haut-Uélé −15%, North Kivu +73% over 21 days**; *"approximately one in three new
   infections are identified only after deaths occur outside treatment centres"*; nearly 1,400
   beds across 49 treatment centres, 25 laboratories, up to 2,500 tests daily.
   STAT, 2026-09-16, https://www.statnews.com/2026/09/16/ebola-outbreak-drc-who-cautious-optimism/
   (Tedros: transmission declining in most affected provinces, *"months of work remaining"*).
   Al Jazeera, 2026-09-25,
   https://www.aljazeera.com/news/2026/9/25/dr-congos-ebola-outbreak-spreads-to-two-new-health-zones-who-says
   (Bulu in Sud Ubangi and **Dungu in Haut-Uélé, bordering South Sudan**).
6. **Real-time EVD forecasts over-predict and calibration collapses beyond two weeks.**
   Funk et al., *Assessing the performance of real-time epidemic forecasts: Ebola in Western
   Area, Sierra Leone 2014-15*, https://pmc.ncbi.nlm.nih.gov/articles/PMC6386417/: systematic
   over-estimation of **12%** at 1 week rising to **44%** at 5; Anderson–Darling calibration
   p = 0.26 / 0.14 / **0.03** / **<0.01**; *"good probabilistic calibration was achievable at
   short time horizons of one or two weeks ahead but model predictions were increasingly
   unreliable at longer forecasting horizons."* → the sharply widening bands beyond +2.
7. **Resurgence after an apparent turn is documented and was not anticipated by any model.**
   *Multi-model forecasts of the ongoing Ebola epidemic in the DRC, March–October 2019*,
   J R Soc Interface, https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568/: *"none of the models
   employed here would have anticipated the 2019 disease resurgence"*; *"multiple Ebola
   resurgences … have resulted in a multimodal incidence pattern"*. → `pB_up = 0.12` and the fat
   upper tails. **This round that risk has partly materialised**, which is why the reacceleration
   mass is 0.26–0.35 rather than last round's 0.07–0.14.
8. **DRC EVD waves stall rather than decline monotonically.** Chowell, Tariq & Hyman,
   *A novel sub-epidemic modeling framework for short-term forecasting epidemic waves*,
   BMC Medicine 2019, https://pmc.ncbi.nlm.nih.gov/articles/PMC6704534/: *"stable incidence
   patterns with sustained or damped oscillations"*; applied to DRC Ebola, 4 sub-epidemics with
   the decline parameter q *"estimated to be very low"*. → the attractors g_A∞ = 0.93,
   g_B∞ = 0.95 — a floor under any decline rather than a continuation of a measured rate.
9. **EVD epidemiological parameters.** *Ebola virus disease mathematical models and
   epidemiological parameters: a systematic review*, Lancet Infect Dis 2024,
   https://www.thelancet.com/article/S1473-3099(24)00374-8/abstract: **serial interval 15.4 d
   (95% CI 13.2–17.5)**, incubation 8.5 d, **symptom-onset-to-death 9.3 d**. → the
   Wallinga–Lipsitch Rt proxy (gamma GI, mean 15.4 d, sd 9.3 d), the post-mortem-detection delay
   component in §7, and the local-transmission kernel in §8.
10. **Surveillance completeness — primary evidence for §6.** CDC MMWR, *Notes from the Field …
    Bundibugyo Virus — DRC, August 2026*, https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm
    (data as of 2026-08-21): 5,458 confirmed cases, 2,606 (48%) confirmed deaths; Ituri 84% of
    cases; **59% of confirmed deaths occurred outside Ebola treatment units**; **10.6 contacts
    per case** against a ≥20 target; only **15%–20%** of new confirmed cases previously listed
    as contacts.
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
13. **Published cross-border spillover modelling for this outbreak (ordering cross-check only).**
    *Size of the 2026 Ebola outbreak and risk of cross-border spillover from Bundibugyo virus in
    Ituri Province, DR Congo … a recalibrated stochastic modelling study*, Lancet Infect Dis,
    https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(26)00320-8/fulltext
    (**direct fetch returned HTTP 403; used only via the search index**, which reports
    whole-outbreak importation probabilities **Uganda 94.2%, South Sudan 69.3%, Rwanda 8.6%,
    Burundi 2.0%**). These are *whole-outbreak* probabilities calibrated on **Ituri** transmission
    and are therefore **not** comparable in level with the four-week probabilities here; they are
    used only to check the **ordering and rough gradient** of the corridor weights (§8.2).
14. **Daily provincial increments corroborating the repo (report-date basis).**
    Outbreak News Today, *Ebola epidemic update — October 1* and *— October 2* (both published
    2026-10-04), https://outbreaknewstoday.substack.com/p/ebola-epidemic-update-october-1 and
    .../ebola-epidemic-update-october-2: 10-01 **+76 cases** (Ituri 49, North Kivu 23, Haut-Uélé
    3, Tshopo 1) and **+24 deaths of which 19 community**; 10-02 **+66 cases** (North Kivu 33,
    Ituri 28, Haut-Uélé 3, Tshopo 2) and **+38 deaths of which 22 community**; Alimbongo health
    zone (North Kivu) newly affected. Both daily totals match the repo increments exactly.
    → the community-death share used in §6 and §7 (41 of 62 = **66%** over these two days,
    against MMWR's 59% in August).

*(No source was used for laboratory, diagnostic, specimen-handling, clinical-management, dosing
or protocol content. Where a source contains such material it was not read into this analysis and
only the population-level finding above was taken.)*

### 1.3 Scripts (all reproducible, seed 20261006)

| script | what it does |
|---|---|
| `reasoning/code/all_forecast_evidence_2026-10-06.py` | data screen, monotonicity, spike detection, weekly/rolling aggregation, four growth estimators, day-of-week profiles, death-kernel diagnostics, confirmation yield per isolation-day, the three-bloc decomposition, Uganda exposure, prior-round scoring → `_evidence_2026-10-06.json` |
| `reasoning/code/all_forecast_backtest_2026-10-06.py` | out-of-sample-style backtest of growth-retention α ∈ {0, …, 1} on two level definitions over every origin from 2026-07-25 → `_backtest_2026-10-06.json` |
| `reasoning/code/all_forecast_2026-10-06.py` | the 240,000-path Monte Carlo feeding Numbers, Turning points and Spillover, the 400,000-draw reporting-rate posterior (Underreporting) and the 120,000-scenario delay ensemble (Late reporting); writes all five CSVs plus `_forecast_2026-10-06.json` |
| `reasoning/code/all_forecast_validate_2026-10-06.py` | **1,957 assertions; 1,957 passed, 0 failed** |

---

## 2. Shared frame (identical in every CSV that carries the field)

### 2.1 Dates

* `forecast_date` = **2026-10-06** (pipeline runtime contract; a Tuesday).
* Information cutoff = **2026-10-06T01:00Z**.
* `anchor_date` = the latest date on or before the cutoff on which the DRC series reports either
  cumulative confirmed cases or deaths = **2026-10-02** (a Friday; both metrics present).
* Horizons = the first four Sundays strictly after `forecast_date`:
  **+1 2026-10-11, +2 2026-10-18, +3 2026-10-25, +4 2026-11-01**, with
  `days_from_anchor` = **9, 16, 23, 30**.
* `current_week_ending` = the latest Sunday on or before `forecast_date` = **2026-10-04**;
  `horizon_week_ending` at +k = 2026-10-04 + 7k = the same four dates as `horizon_date`.
* **`+1` is a 9-day bridging block (2026-10-03 … 2026-10-11)**; `+2…+4` are 7-day blocks.

### 2.2 Country and neighbour set

Forecast country: **DRC** only. Neighbour set for 3.3 — DRC's nine land-border neighbours:
**Angola, Burundi, Central African Republic, Republic of the Congo, Rwanda, South Sudan,
Tanzania, Uganda, Zambia**. France recorded a case in a returning health worker; it has no land
border with DRC and is therefore **not** in the neighbour set.

### 2.3 Anchors

| country | metric | anchor | source row |
|---|---|---|---|
| DRC | cases | **8,442** | `DRC_numerical_data_daily.csv`, 2026-10-02 |
| DRC | deaths | **4,080** | same row |

**Provenance.** Unlike the previous two rounds, the anchor is **not** a PDF-grid fallback: the
maintained per-indicator GitHub CSVs now reach 2026-10-02 for cases, deaths, recovered **and
suspects-in-isolation**. The metadata records that for 09-27 … 10-01 the sitrep-grid parser
returned values that are plainly mis-mapped columns (e.g. for 09-28 it returned "deaths" = 55,
which is exactly that day's *new confirmed cases* 8,171 − 8,116; for 10-01 it returned 4 and 2)
and the pipeline **retained the GitHub values** in every case (`resolution: github_retained`).
That is the right call and no label repair is applied here. **The grid-column-shift artifact that
made the isolation series unusable last round has been corrected upstream**: 09-23/24/25 now read
893 / 848 / 828 (they read 453 / 446 / 474 last round), so the confirmation-yield diagnostic is
available again (§3.3).

Intervals throughout: median plus the central 10% … 90% intervals, `loX`/`hiX` = the
(50 − X/2)th / (50 + X/2)th percentiles, ascending everywhere.

### 2.4 Scoring the 2026-09-29 prior — and the correction it forces

The prior's `+1` horizon was **2026-10-04** over the 8-day block 2026-09-27 … 10-04, from anchor
2026-09-26 (cases 8,067 / deaths 3,901).

* **Six of those eight days are now directly observed:** 09-27 … 10-02 = 8,442 − 8,067 =
  **375 cases** and 4,080 − 3,901 = **179 deaths**.
* 10-03 (Sat) and 10-04 (Sun) are completed from the anchor week's daily mean times the
  empirical day-of-week factors: cases (453/7) × (1.0655 + 0.8932) = **126.8**;
  deaths (228/7) × (1.0809 + 1.0342) = **68.9**.
* **Realised 8-day block ≈ 501.8 cases / 247.9 deaths.**

| prior `+1` | median | realised | median ÷ realised | realised PIT | 90% band |
|---|---|---|---|---|---|
| cases | 369 | **501.8** | 0.735 | **(90, 95]** | [271, 505] |
| deaths | 195 | **247.9** | 0.787 | **(90, 95]** | [142, 267] |

**The prior under-predicted by 26% on cases and 21% on deaths**, with both realisations in the
top 10% of their own predictive distributions — after the three rounds before it all
*over*-predicted. Log errors: **+0.307** (cases), **+0.240** (deaths), against a published +1
log-sd of 0.189 / 0.192, i.e. a **1.6σ and 1.3σ miss on the tight side**.

**What changed as a result — four things.**

1. **North Kivu's sign is flipped, from an inferred −43%/week collapse to a measured +12%/week
   growth.** Last round's North Kivu rate was *solved out* of a national rate decomposition, not
   measured. This round it is measured directly from two provincial snapshots (§3.4), and the
   direct measurement is corroborated by three independent qualitative sources (Africa CDC, MSF,
   UN/VON: "nearly 40% of new cases, up from 24%").
2. **The growth rate is no longer extrapolated at all — the backtest says not to.** §3.6 shows
   α = 0 (pure level persistence plus a measured decay) dominates every retention of the reactive
   estimate at every horizon. The published path is a 55/45 blend of the bloc mechanism and that.
3. **The level itself is treated as uncertain, not just noisy.** `catchup_logsd` goes 0.050 →
   **0.115**, because the last three weekly totals (475, 383, 453) span ±12% around their mean
   and Africa CDC says part of that spread is surveillance disruption rather than incidence.
4. **Bands are wider at every horizon**: +1 log-sd 0.189 → **0.226** (cases), 0.192 → **0.241**
   (deaths); +4 0.487 → **0.517** / 0.480 → **0.542**. Turning-point mass moves out of
   `continued_trend` (0.56–0.77 → 0.31–0.41) and into `reacceleration` (0.07–0.14 → **0.26–0.34**)
   and `peak_decline`. The underreporting case reporting rate moves 0.659 → **0.635** (Africa
   CDC's 23%-of-expected-contacts and five-zone surveillance halt are new and negative).

---

## 3. Epidemiological read of the data

### 3.1 Data-quality screen

* **Monotonicity: clean.** Zero violations in either cumulative series across all 133 rows
  (evidence script).
* **Reporting is dense and regular through the anchor**: every day from 2026-08-06 to 2026-10-02
  carries both cases and deaths (the only gap in the mature phase is 2026-08-05).
* **One historical de-spiking candidate: 2026-07-22** (+369 cases / +236 deaths against a
  trailing-14 median near 51/26) — a documented backlog release, 72 days before the anchor and
  outside every estimation window used here (the longest is 28 days). No repair is applied; it
  informs the `p_report_shock` mixture in §4 instead. No spike in the last 60 days exceeds 3× the
  trailing-14 median.
* **`outdated_INSP_reports.csv` records that sitrep n°140 of 2026-10-01 was superseded by n°141
  on 2026-10-05.** The retained 10-01 values (8,376 / 4,042) come from the replacement report and
  its increments (+76 / +24) match the independent daily summary in source 14 exactly, so no
  adjustment is made.
* **One external disagreement, recorded.** CIDRAP/Africa CDC describe **"278 confirmed cases"**
  as the late-September weekly total and *"the lowest weekly case count since mid-June"*. The
  in-repo series gives **383** for the week ending 2026-09-27 and 375 for the 7 days to 09-25 —
  while the **weekly death count they quote (192) matches the repo's week ending 09-27 exactly**.
  The most likely reconciliation is that the case figure is counted by **epidemiological week of
  onset** (and is therefore right-truncated at the time of the briefing) while the death figure
  is on a report basis; a second possibility is a different week boundary. **This forecast uses
  the repo series throughout**, as required, and treats the gap 383 → 278 as independent support
  for a large onset-to-report truncation (§7), not as a correction to the counts.
* **Confirmation yield per suspect-in-isolation day is available again** and is reported in §3.3.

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
| *7 d to anchor 10-02* | **453** | **1.183** | **228** | **1.188** | **0.503** |

**The D/C ratio is flat across ten weeks (0.467–0.573, last five 0.471/0.497/0.467/0.501/0.503).**
Deaths are moving *with* cases, not lagging a case fall — which is the main reason the turn is
read as real rather than as a testing-throughput artifact.

### 3.3 The turn: rolling-7 bottomed on 2026-09-25

Rolling-7 confirmed cases, daily: 596 (09-12) → 572 → 588 → 561 → 533 → 519 → 501 → 472 → 475 →
428 → 416 → 415 → 405 → **375 (09-25, trough)** → 395 → 383 → 398 → 404 → 410 → 430 → **453
(10-02)**. The 7d-on-7d ratio was below 1 on every day from 09-15 to 09-30 and **above 1 on 10-01
(1.062) and 10-02 (1.208)**. Deaths mirror it: 303 (09-11) → **176 (09-25)** → 228 (10-02).

**Is the rebound more testing, or more disease?** The suspects-in-isolation census is essentially
flat and slightly falling, so the rebound is *not* a throughput expansion:

| 7 days ending (Friday) | new confirmed cases | mean suspects in isolation | confirmations per isolation-day |
|---|---|---|---|
| 2026-09-04 | 577 | 779.6 | **0.1057** |
| 2026-09-11 | 591 | 833.0 | **0.1014** |
| 2026-09-18 | 501 | 920.0 | **0.0778** |
| 2026-09-25 | 375 | 857.1 | **0.0625** |
| **2026-10-02** | **453** | **822.4** | **0.0787** |

Yield fell by 41% between 09-04 and 09-25 and has recovered 37% of that fall in the last week
against a *smaller* isolation census. Read with Africa CDC's statement that surveillance
activities were halted in five health zones, the adopted interpretation is: **the late-September
dip was part real decline and part lost case-finding, and the rebound is part catch-up and part
genuine North Kivu growth.** That two-sided reading is exactly what `catchup_haircut = 0.98` with
`catchup_logsd = 0.115` encodes (median level 444, 90% range 367–538).

### 3.4 Three-bloc decomposition — measured, not solved out

National cumulative, Ituri and North Kivu at three dates (national from the repo; provincial from
sources 1):

| date | national | Ituri | North Kivu | other five provinces |
|---|---|---|---|---|
| 2026-09-23 | 7,890 | 6,032 | 1,480 | 378 |
| 2026-09-26 | 8,067 | 6,155 | 1,523 | 389 |
| 2026-10-02 | 8,442 | 6,370 | 1,657 | 415 |

Weekly-equivalent incidence by window:

| window | days | national | Ituri (A) | North Kivu (B) | other (C) |
|---|---|---|---|---|---|
| 09-24 … 09-26 | 3 | 413.0 | **287.0** | **100.3** | 25.7 |
| 09-27 … 10-02 | 6 | 437.5 | **250.8** | **156.3** | 30.3 |
| implied weekly factor (5-day midpoint separation) | | 1.084 | **0.828** | **1.861** | 1.259 |

* **Ituri is declining and the measurement is robust.** Three independent reads: −26% over 21 days
  to 09-23 (source 5) = **0.9048/wk**; −32% over three weeks to ~09-29 (source 3) =
  **0.8794/wk**; the direct in-window 0.828/wk above. Log-mean with weights 0.4 / 0.4 / 0.2
  (the two 3-week measurements are far less noisy than the 3-day window):
  exp(0.4·ln 0.9048 + 0.4·ln 0.8794 + 0.2·ln 0.828) = **0.8788**. Adopted **g_A0 = 0.885**
  (log-sd 0.055) — rounded up by 0.006 because the −32%/3-week read ends inside the
  surveillance-disrupted period and is therefore biased steep.
* **North Kivu is growing and 1.861/week is not credible as a forward rate.** The direct
  short-window read is +86%/week; the five-week read (24% of 516 = ~124/wk at end-August →
  156/wk now) is **+5%/week**; the qualitative reads are "still increasing" (Africa CDC),
  "nearly 40% vs 24%" (MSF/UN), "new hotspots every week". Part of the jump is catch-up in Beni /
  Butembo / Katwa, the three North Kivu zones where surveillance was interrupted. Adopted
  **g_B0 = 1.12** (log-sd **0.160** — deliberately the widest parameter in the model, spanning
  0.86 to 1.46 at 90%).
* **Other provinces** (Haut-Uélé 24.5/wk, Tshopo ~6/wk, Bas-Uélé / South Kivu / Sud Ubangi
  static) are small and mildly rising (Tshopo "renewed activity", Dungu newly affected):
  **g_C0 = 1.05** (log-sd 0.120).

Anchor bloc shares are the 09-27 … 10-02 shares, rescaled onto the trailing-7 level L0 = 453:
**Ituri 0.5733 → 259.7/wk · North Kivu 0.3573 → 161.8/wk · other 0.0693 → 31.4/wk.**

### 3.5 Adopted bloc dynamics

`ln g_{X,k} = ln g_X∞ + ρ_X^k (ln g_{X,0} − ln g_X∞) + η_{X,k} + shock`, η an AR(1) with memory
0.85. Attractors from source 8 (DRC EVD waves stall; declines do not continue indefinitely and
growth does not either).

| bloc | now | g∞ | ρ | +1 | +2 | +3 | +4 | level path (deterministic) |
|---|---|---|---|---|---|---|---|---|
| A Ituri | 0.885 | 0.930 | 0.70 | 0.8983 | 0.9077 | 0.9143 | 0.9190 | 259.7 → 233.3 → 211.8 → 193.6 → 177.9 |
| B North Kivu | 1.120 | 0.950 | 0.60 | 1.0486 | 1.0080 | 0.9844 | 0.9705 | 161.8 → 169.7 → 171.0 → 168.4 → 163.4 |
| C other | 1.050 | 0.970 | 0.60 | 1.0172 | 0.9981 | 0.9868 | 0.9800 | 31.4 → 31.9 → 31.9 → 31.5 → 30.8 |
| **national** | | | | **0.960** | **0.954** | **0.949** | **0.946** | **453 → 434.9 → 414.7 → 393.5 → 372.1** |

The **simulated national medians before blending** are **428.0 / 416.7 / 408.6 / 406.3** — above
the deterministic path, and deliberately so. Two reasons, both documented: (i) the national level
is a *sum* of blocs and bloc B's growth is right-skewed in log with the widest spread in the
model, so the median of the sum sits above the sum of the medians; (ii) bloc B's regime-shock
mixture is mildly asymmetric upward (12% up at +0.28, 8% down at −0.25), which is the price of
source 7's finding that EVD resurgences are real and unanticipated — and which this very round
demonstrates.

### 3.6 Backtest: do not extrapolate the growth rate

`all_forecast_backtest_2026-10-06.py` runs, over **every origin from 2026-07-25 to the anchor**, a
forecast `L(origin) × ĝ^(αk)` where ĝ is the four-estimator reactive ensemble (7d/7d ratio plus
OLS log-linear fits of the rolling-7 over 10, 14 and 21 days), and records
`ln(actual_weekly_total / predicted)`.

Pooled RMSE over horizons +1…+4 (trailing-7 level):

| α (retention of ln ĝ) | 0.0 | 0.2 | 0.3 | 0.4 | 0.6 | 0.8 | 1.0 |
|---|---|---|---|---|---|---|---|
| cases | **0.2119** | 0.2811 | 0.3233 | 0.3685 | 0.4638 | 0.5630 | 0.6645 |
| deaths | **0.2404** | 0.3038 | 0.3448 | 0.3896 | 0.4859 | 0.5877 | 0.6926 |

**α = 0 wins at every horizon for both metrics, and by a wide margin.** The residual bias at
α = 0 is the decay the series actually has:

| α = 0, trailing-7 level | +1w | +2w | +3w | +4w |
|---|---|---|---|---|
| cases: bias (sd) | **−0.0673** (0.181) | **−0.1031** (0.209) | **−0.1280** (0.153) | **−0.1644** (0.152) |
| deaths: bias (sd) | −0.0674 (0.203) | −0.1153 (0.222) | −0.1599 (0.166) | −0.2242 (0.157) |

The case biases correspond to a steady decay of **0.935 / 0.950 / 0.958 / 0.960 per week** —
which is the same −4 to −6.5%/week as the 4-week block comparison in §0.2 and as the post-peak
average (640 on 08-16 → 453 on 10-02 over 6.571 weeks = **0.9488/week**; deaths 367 → 228 =
**0.9301/week**). Three independent reads
of the current regime therefore agree on ≈ −5%/week, and the bloc mechanism in §3.5 independently
produces −4 to −5%/week. **Adopted current regime: ĝ_cases = 0.945/week, ĝ_deaths = 0.938/week.**

The published path is a geometric blend, `w_bloc = 0.55` on the bloc-model median and 0.45 on the
persistence-with-decay path `453 × exp(bias_k)` = 423.5 / 408.6 / 398.6 / 384.3:

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| bloc-model median | 428.0 | 416.7 | 408.6 | 406.3 |
| persistence × exp(bias) | 423.5 | 408.6 | 398.6 | 384.3 |
| blend factor applied | 0.9952 | 0.9912 | 0.9889 | 0.9753 |
| **published weekly-equivalent median** | **423.1** | **410.0** | **398.0** | **394.0** |

### 3.7 Rt proxy, doubling/halving time

Wallinga–Lipsitch on a gamma generation interval, mean 15.4 d, sd 9.3 d (source 9):
shape a = (15.4/9.3)² = 2.7421, rate b = a/15.4 = 0.17806, Rt = (1 + r/b)^a with r = ln ĝ / 7.

| metric | ĝ (per week) | r (per day) | **Rt proxy** | halving time |
|---|---|---|---|---|
| cases | 0.945 | −0.008081 | **0.880** | **85.8 d** |
| deaths | 0.938 | −0.009147 | **0.865** | **75.8 d** |

For contrast, the purely reactive 4-estimator ensemble on the anchor week gives ĝ = **1.0205**
(Rt 1.045) for cases and 1.0681 (Rt 1.152) for deaths — i.e. the *reactive* read says the
epidemic is growing again. The adopted ĝ sits between that and the 28-day OLS (0.880 / 0.893),
which is precisely the hedge the backtest says to apply.

### 3.8 The reported death-to-case relationship — now derived from composition

Reported province-level CFRs at the anchor (source 1): **Ituri 2,933/6,370 = 0.4604 · North Kivu
979/1,657 = 0.5908 · other five 168/415 = 0.4048**. Weighting by the anchor bloc shares:

    0.5733 × 0.4604 + 0.3573 × 0.5908 + 0.0693 × 0.4048 = 0.5031

against the observed trailing-7 ratio **228 / 453 = 0.5033**. The composition reproduces the
national reported death-to-case ratio to three decimal places with **no free parameter**. Because
North Kivu's share rises over the window (0.357 → 0.439), the composition-implied ratio drifts
**0.5031 → 0.5067 → 0.5098 → 0.5118 → 0.5130** (+2.0%). Deaths are therefore modelled as
`μ_D(u) = ψ(u) × (0.90 μ_C(u) + 0.10 μ_C(u−7)) × dow_D(u)/dow_C(u)` with ψ the path's own
composition ratio times a path factor (log-sd 0.050), and the constant k_D calibrated **per path**
so the back-cast trailing week reproduces that path's observed death level. Published median block
D/C ratios: **0.5165 / 0.5098 / 0.5101 / 0.5102** — the +1 value is higher only because the 9-day
block contains two Saturdays and two Sundays and the death day-of-week profile is heavier at the
weekend (death/case DOW sum ratio over 10-03 … 10-11 = 9.1150 / 8.9588 = 1.0174; 0.5067 × 1.0174
= 0.5155, against the published 0.5165).

Day-of-week profiles (56 days to the anchor, de-trended by the centred rolling-7, normalised to
mean 1): cases Mon 0.9229, Tue 0.9499, Wed 1.1154, Thu 0.9929, Fri 1.0603, Sat 1.0655, Sun 0.8932;
deaths 1.0318, 0.9610, 0.9379, 0.9178, 1.0363, 1.0809, 1.0342.

---

## 4. Deliverable 3.1 — Numbers

`forecasts/all/numbers/2026-10-06_full.csv` — **16 rows** (2 metrics × 2 types × 4 horizons).

### 4.1 Construction (240,000 paths, seed 20261006)

1. Level: `L0 = 453 × LogNormal(ln 0.98, 0.115) × LogNormal(0, 0.047)` for cases
   (the second factor is Poisson CV on 453); deaths share the first factor and carry their own
   Poisson CV 0.066, so the two levels are correlated as they must be.
2. Bloc shares: `s_Ituri ~ N(0.5733, 0.045)`, `s_other ~ N(0.0693, 0.012)`, North Kivu the
   remainder, renormalised.
3. Bloc growth: §3.5, with `g_A0 ~ LogN(ln 0.885, 0.055)`, `g_B0 ~ LogN(ln 1.12, 0.160)`,
   `g_C0 ~ LogN(ln 1.05, 0.120)`; attractors `N(0.93, 0.055)`, `N(0.95, 0.090)`, `N(0.97, 0.080)`
   truncated to [0.72, 1.18]; AR(1) innovations σ = 0.075 / 0.150 / 0.160, memory 0.85.
4. Regime shocks, per bloc, persistent from a uniformly chosen week: up with probability
   0.06 / **0.12** / 0.10 (mean +0.28, sd 0.14), down with 0.08 / 0.08 / 0.06 (mean −0.25,
   sd 0.12).
5. Structural model error: a weekly random walk on the log level, step sd **0.072** — this is the
   component the backtest measures and a parametric bloc model does not contain.
6. Daily intensity: piecewise-constant daily log-growth `ln g_k / 7` times the empirical
   day-of-week profile, rescaled so the back-cast 7 days to the anchor sum to the path's L0.
7. Blend toward the backtest persistence path (§3.6), applied as a smooth daily multiplier.
8. Deaths by the composition kernel of §3.8.
9. Reporting artifacts: 12% of blocks get a shock — half a backlog release (×1.15–1.55), half a
   reporting gap (×0.65–0.90) — with 45% of the excess borrowed back from the following block.
10. Observation noise: Poisson with a lognormal intensity multiplier, log-sd 0.105 (cases) /
    0.120 (deaths).
11. `cumulative = anchor + cumulative sum of new` **on every path**, so the joint distribution is
    internally consistent and quantiles are read off the path distribution, never added.

### 4.2 Published medians and the arithmetic behind them

| metric | type | +1 (9 d) | +2 | +3 | +4 |
|---|---|---|---|---|---|
| cases | new | **544** | **410** | **398** | **394** |
| cases | cumulative | **8,986** | **9,403** | **9,810** | **10,214** |
| deaths | new | **281** | **209** | **203** | **201** |
| deaths | cumulative | **4,361** | **4,574** | **4,783** | **4,988** |

* Weekly-equivalent conversion is exact by definition: `new_k = W_k × block_days / 7`, so
  **544 = 423.1 × 9/7**, 410, 398, 394 (the +2…+4 blocks are 7 days so W = new).
* `+1` cumulative = 8,442 + 544 = **8,986** ✓; deaths 4,080 + 281 = **4,361** ✓.
* Median cumulative at +4 = 10,214 against 8,442 + (544 + 410 + 398 + 394) = 10,188 — medians of
  sums exceed sums of medians slightly, as they must for a right-skewed distribution (0.25%).
* **Sanity check on the +1 block without any model.** Recent daily mean 453/7 = 64.71. The day-of-
  week factors over 2026-10-03 … 10-11 (Sat, Sun, Mon … Fri, Sat, Sun) sum to **8.9588**. A
  flat-incidence counterfactual gives 64.71 × 8.9588 = **580**; applying the 0.98 catch-up haircut
  gives 568; applying the published median per-week factor over the block
  (W₁/L₀ = 423.1/453 = 0.9340 over 1.2857 weeks, i.e. **0.9483/week**) across the block's 8-day
  midpoint offset gives 568 × exp(ln 0.9483 × 8/7) = 568 × 0.9408 = **534**. The published 544 is
  **1.9% above** that, the residual being the right-skew of the noisy bloc sum (§3.5).
* **Cumulative check against a pure −4.5%/week constant decline**: 9-day block 551, then 418,
  399, 381 → cumulative 10,191 at +4, within 0.2% of the published 10,214. **The cumulative
  forecast is robust to the choice of deceleration shape**; only the within-window split moves.

### 4.3 Interval width, and why it grows the way it does

Implied predictive log-sd (90% range ÷ 3.28971, on the log scale):

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases | **0.226** | **0.308** | **0.401** | **0.517** |
| deaths | **0.241** | **0.329** | **0.419** | **0.542** |

At **+1** the spread is dominated by *level* uncertainty (0.115 catch-up ambiguity + 0.047
Poisson = 0.125 in log) plus one step of growth uncertainty plus observation noise (0.105) —
about 0.23. That is wider than the backtest's in-sample +1 residual sd (0.181) **on purpose**:
the backtest origins all sit inside a smoothly declining phase, its residual sd is in-sample after
a fitted bias correction, and the realised +1 error last round was 0.307. From **+2** onward the
AR innovations, the attractor uncertainty and the model-error random walk compound roughly
linearly in the number of weeks, and the bloc-B regime shocks put weight far out on the upper
side, so the log-sd grows 0.23 → 0.31 → 0.40 → 0.52. Source 6 is explicit that calibration
collapses beyond two weeks, so the far tails are generous by design: the +4 90% interval for new
cases is [181, 993] around a median of 394.

**Cumulative intervals widen far less in relative terms** because the anchor dominates: the +4
cumulative 90% range is 9,579–11,497, i.e. −6.2%/+12.6% around the median 10,214.

### 4.4 Ascertainment assumption

**These are forecasts of *reported confirmed* counts, and ascertainment is assumed stable in
expectation over 2026-10-03 … 11-01**, with a deliberately two-sided uncertainty around that.
Reasons to expect it to *rise*: surveillance access in Katwa, Beni, Butembo, Nizi and Nia-Nia
could be restored, which would release a visible backlog (this is the `backlog_lo…hi` leg of the
reporting-shock mixture and part of the `reacceleration` mass in §5). Reasons to expect it to
*fall*: the outbreak keeps reaching new health zones (Alimbongo added on 10-02; Dungu, Bulu
recently), contact tracing covers only 23% of expected contacts, and MSF describes treatment
capacity as insufficient and the situation as deteriorating. The two are priced against each
other; no net trend is imposed. If ascertainment did improve materially the reported counts would
fall more slowly than true incidence — which is one of the paths inside `plateau` and
`reacceleration` in §5, not a separate scenario.

---

## 5. Deliverable 3.2 — Turning points

`forecasts/all/turning_points/2026-10-06_full.csv` — **40 rows** (2 metrics × 5 events × 4 horizons).

### 5.1 Current dynamics of *new* reported counts (each metric from its own series)

* **New confirmed cases — a shallow decline that has stalled.** Weekly Sunday levels 640 (peak,
  08-16) → 563 → 516 → 586 → 572 → 475 → 383, and 453 in the 7 days to the anchor. Rolling-7
  bottomed at **375 on 09-25** and has risen for seven days; the 7d/7d ratio is **1.208** at the
  anchor. But the robust 4-week block comparison (2,313 → 1,920) gives **0.9548/week**, the
  post-peak average is **0.9488/week** and the backtest's own bias-implied decay is
  0.935–0.960/week. **Adopted ĝ = 0.945/week (−5.5%), daily r = −0.00808, halving 85.8 days,
  Rt proxy 0.880.** Composition: Ituri ≈ 260/wk at −11.5%/week, North Kivu ≈ 162/wk at
  ≈ +12%/week, other provinces ≈ 31/wk at ≈ +5%/week.
* **New confirmed deaths — the same shape, one notch shallower.** Weekly Sunday levels 367 (peak,
  08-16) → 302 → 270 → 276 → 284 → 222 → 192, and 228 in the 7 days to the anchor; rolling-7
  trough **176 on 09-25**. 4-week blocks: 08-08…09-04 = 1,218 → 09-05…10-02 = 946, ratio 0.7767 =
  **0.9388/week**; post-peak average 0.9301/week; backtest decay 0.935/week at +1.
  **Adopted ĝ = 0.938/week (−6.2%), halving 75.8 days, Rt proxy 0.865.** The D/C ratio has not
  drifted (0.471 / 0.497 / 0.467 / 0.501 / 0.503 over five weeks), so deaths are moving *with*
  cases, not lagging a case fall.

Both current regimes are therefore "**shallow decline, recently stalled**". Turning points are
assessed against that.

### 5.2 Operationalisation — and why it changed from last round

For each path and horizon k, `W_k = new_k × 7 / block_days_k` is the weekly-equivalent new count
at the endpoint, `c_k = ln(W_k / L₀)` the net endpoint change (L₀ = the observed trailing-7 level:
cases 453, deaths 228), `t_k = days_from_anchor / 7` (1.2857, 2.2857, 3.2857, 4.2857) and
`ḡ_k = c_k / t_k` the average weekly log-growth to the endpoint.

| regime | rule | reading |
|---|---|---|
| `reacceleration` | `c_k > ln 1.075` | net **up** more than 7.5% at the endpoint |
| `peak_decline` | not reaccel. and `ḡ_k ≤ ln ĝ − 0.095` | net down and declining **materially faster** than now, sustained |
| `plateau` | not reaccel., not peak, and `ḡ_k ≥ ln ĝ + 0.040` | the decline has **flattened to ≈ 0** without turning into a net rise (up-then-down lands here) |
| `continued_trend` | everything else | still declining at about the present rate |

**Why this differs from the 2026-09-29 round.** Last round `plateau` was simply `|c_k| ≤ ln 1.075`
and `continued_trend` required `c_k < −ln 1.075`. With last round's steep regime (−18.6%/week)
that worked. With **this** round's shallow regime (−5.5%/week), a path that *exactly continues the
current trend* produces c₁ = −0.0727 at +1 — i.e. it would have been classified **`plateau`**, so
"the current regime persists" and "net near-zero change" would have collided and the four regimes
would no longer have meant what the specification says. Making `plateau` a statement about the
*rate* (`ḡ_k ≥ ln ĝ + 0.040`, i.e. flatter than about −1.7%/week for cases) while keeping
`reacceleration` a statement about the *endpoint level* restores mutual exclusivity and
exhaustivity, and keeps "the current regime persists" meaning what it says. The two margins are
named parameters: `steeper_margin_log = 0.095` and `flatter_margin_log = 0.040` per week.

Thresholds: for cases, `peak_decline` needs a sustained ≤ **0.8594/week** (ln 0.945 − 0.095 =
−0.15157) and `plateau` needs ≥ **0.9836/week** (−0.01657); for deaths **0.8530** (−0.15901) and
**0.9763** (−0.02401). Each metric's thresholds come from its own series.

### 5.3 Published probabilities, and how each follows from the Numbers distribution

Every probability is the **weight of Numbers paths falling in that regime** — the same 240,000
paths, classified one by one, with the path weights summed. No path is classified from the median.
Unrounded path fractions in brackets.

| metric | horizon | continued_trend | any_substantial_change | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|
| cases | +1 | **0.31** (.3063) | 0.69 | 0.15 (.1533) | 0.28 (.2803) | 0.26 (.2600) |
| cases | +2 | **0.38** (.3782) | 0.62 | 0.13 (.1315) | 0.21 (.2064) | 0.28 (.2840) |
| cases | +3 | **0.40** (.4099) | 0.60 | 0.12 (.1186) | 0.17 (.1660) | 0.31 (.3055) |
| cases | +4 | **0.41** (.4131) | 0.59 | 0.11 (.1087) | 0.14 (.1410) | 0.34 (.3372) |
| deaths | +1 | 0.28 (.2779) | 0.72 | 0.17 (.1676) | 0.24 (.2418) | **0.31** (.3128) |
| deaths | +2 | **0.35** (.3457) | 0.65 | 0.15 (.1536) | 0.19 (.1934) | 0.31 (.3073) |
| deaths | +3 | **0.39** (.3788) | 0.61 | 0.14 (.1421) | 0.15 (.1542) | 0.32 (.3249) |
| deaths | +4 | **0.39** (.3853) | 0.61 | 0.13 (.1307) | 0.13 (.1332) | 0.35 (.3508) |

*(Published values are the path fractions rounded to 2 dp, with the single largest regime
absorbing the ≤0.01 rounding residual so the four sum to exactly 1.)*

**Worked trace for cases at +1, readable straight off the Numbers CSV.** L₀ = 453, block = 9 days,
so `W₁ = new₁ × 7/9` and `new₁ = W₁ × 9/7`.

* `reacceleration` needs `W₁ > 453 × 1.075 = 487.0`, i.e. **new₁ > 626**. The CSV has hi60 = 655
  and hi50 = 631, so P(new₁ > 626) ≈ **0.26** ✓.
* `plateau` needs `ḡ₁ ≥ −0.01657` and not reacceleration, i.e. `c₁ ≥ −0.02131`, i.e.
  `W₁ ≥ 443.4`, i.e. **570 ≤ new₁ ≤ 626**. The CSV has hi10 = 559 (55th pct), hi20 = 575 (60th)
  and hi50 = 631 (75th), so F(570) ≈ 0.59 and F(626) ≈ 0.74 and P ≈ **0.15** ✓.
* `peak_decline` needs `ḡ₁ ≤ −0.15157`, i.e. `c₁ ≤ −0.19488`, i.e. `W₁ ≤ 372.8`, i.e.
  **new₁ ≤ 479**. The CSV has lo50 = 470 (25th pct) and lo40 = 486 (30th), so F(479) ≈ **0.28** ✓.
* `continued_trend` = 1 − 0.26 − 0.15 − 0.28 = **0.31** ✓.

**Why the shape is what it is.**
`continued_trend` **rises** with horizon (0.31 → 0.41 for cases) because the `peak_decline` and
`plateau` bands are defined on the *average* rate to the endpoint, and sustaining an average of
≤ −15%/week (or ≥ −1.7%/week) for four consecutive weeks is harder than for one — the average
concentrates while the band does not. `peak_decline` **falls** (0.28 → 0.14) for exactly that
reason. `reacceleration` **rises** (0.26 → 0.34) because it is defined on the endpoint *level*,
whose spread grows faster (log-sd 0.23 → 0.52) than its median falls (−0.07 → −0.14), and because
the bloc-B regime shocks and the diffuse North Kivu attractor both act late. Probabilities are
point-in-time and need not be monotone; here they happen to be nearly monotone in each direction.

**Deaths carry more `reacceleration` and less `continued_trend` than cases at +1** (0.31 vs 0.26;
0.28 vs 0.31) because their observation noise is larger (log-sd 0.120 vs 0.105), their level is
smaller (228 vs 453, so Poisson noise matters more) and their own current median path is
shallower at +1 (−4.2% net vs −6.8%). At +1 the deaths modal regime (`reacceleration`, 0.31) is
therefore **not** the regime containing the median path (`continued_trend`, 0.28) — the four
regimes are not equal-width intervals of the predictive distribution, so a wide distribution with
a shallow median can put more mass in a neighbouring regime. This is reported rather than
smoothed away, and the validator checks only that the median path's regime is among the top two.

**Reporting artifacts can change the regime, and they do here.** The 12% reporting-shock mixture
moves roughly 3 points of probability into `plateau`/`reacceleration` at +1: a backlog release of
×1.15–1.55 on a 9-day block is more than enough to push a declining path above the +7.5%
threshold, and this is exactly the mechanism Africa CDC describes for the five health zones where
surveillance was interrupted.

---

## 6. Deliverable 3.4 — Underreporting (present-state nowcast, keyed to 2026-10-02)

`forecasts/all/underreporting/2026-10-06_full.csv` — **6 rows** (3 quantities × 2 metrics).

### 6.1 The quantity

The share of **true** cases (by symptom onset) and **true** deaths (by date of death) occurring up
to 2026-10-02 that is **never** reported as confirmed. Reports that are merely pending are *not*
underreporting — they belong to §7. There are no horizons.

### 6.2 Signals triangulated

| signal | reading (with source) | direction |
|---|---|---|
| **Transmission outside known chains** | **~80% of new cases emerge outside recognised contact networks** (Africa CDC, 2026-10-01); 15–20% previously listed as contacts (MMWR, August) — consistent | strongly down |
| **Contact-listing shortfall** | **~14 contacts per confirmed case against a target of 60**, and **only ~23% of estimated contacts under follow-up** (Africa CDC); 10.6 vs ≥20 in August (MMWR) — the *measured* ratio improved but the *target* was restated upward, so the coverage gap is now explicit at 23% | strongly down |
| **Surveillance interruption** | **surveillance-strengthening halted in five health zones — Katwa, Beni, Butembo, Nizi, Nia-Nia — by insecurity and community resistance** (Africa CDC/CIDRAP, 2026-10-01); *"the decline may also reflect underreporting"* | down, and **new this round** |
| **Community-death share** | **66% of deaths in the two most recent daily reports were community deaths** (41 of 62, source 14) against 59% outside ETUs in August (MMWR); *"one in three new infections identified only after deaths outside treatment centres"* (UN, 09-23) | down for *cases* (found too late or not at all), **up for deaths** (the post-mortem net is working and widening) |
| **Observed vs expected CFR** | reported CFR 4,080/8,442 = **0.4833** against a BDBV historical band of 0.30–0.50 | pins the *ratio* r_C/r_D, not the level |
| **Care-seeking / access barriers** | armed checkpoints, shifting front lines, mountains/rainforest/rivers, treatment capacity *"insufficient to meet growing needs"*, *"new hotspots emerge every week"* (MSF, ~10-03) | down |
| **Detection capacity** | 25 laboratories, up to 2,500 tests daily, ~1,400 beds in 49 treatment centres (UN, 09-23); MSF alone 480+ beds and 1,700 staff | up — the binding constraint is finding people, not confirming them |
| **Confirmation yield per suspect-day** | **assessable again this round** (§3.3): 0.106 → 0.063 → 0.079 over five weeks; the fall is not explained by a smaller isolation census | mildly down, and volatile |
| **External calibration** | Dalziel 2018: 0.27–0.68 early, ≥0.83 by month ~10; this outbreak is ~4.8 months from declaration | anchors the level band |
| **Suspected cases never tested** | **could not be assessed** — `national_cumulative_suspected_cases` ends 2026-08-04 and `..._under_investigation` 2026-07-11 | — |
| **Serosurvey / capture–recapture / burial-registry comparison** | **could not be assessed** — none available in-repo or publicly | — |
| **Province-specific reporting rates** | **could not be assessed** — no provincial denominator of suspected cases or deaths is published | — |

### 6.3 One distribution, three monotone transforms

The case reporting rate is a logit-normal, `r_C = expit(logit(0.635) + 0.620·z)` with z ~ N(0,1);
the death reporting rate is the **comonotone** transform
`r_D = expit(logit(0.635) + 0.620·z + δ)` with `δ ~ N(0.530, 0.280)` — the *same* z, so the two
are coupled, and δ carries the evidence that deaths are better ascertained than cases.
`underreporting_rate = 1 − r` and `underreporting_factor = 1/r` are monotone **decreasing**
transforms of the same draw, so medians map to medians and the interval bounds swap sides.
400,000 draws.

| metric | quantity | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| cases | reporting_rate | 0.386 | 0.534 | **0.635** | 0.725 | 0.829 |
| cases | underreporting_rate | 0.171 | 0.275 | **0.365** | 0.466 | 0.614 |
| cases | underreporting_factor | 1.21 | 1.38 | **1.58** | 1.87 | 2.59 |
| deaths | reporting_rate | 0.491 | 0.651 | **0.747** | 0.824 | 0.901 |
| deaths | underreporting_rate | 0.099 | 0.176 | **0.253** | 0.349 | 0.509 |
| deaths | underreporting_factor | 1.11 | 1.21 | **1.34** | 1.54 | 2.03 |

Transform checks: 1 − 0.829 = 0.171 ✓; 1 − 0.386 = 0.614 ✓; 1/0.829 = 1.206 → 1.21 ✓;
1/0.386 = 2.591 → 2.59 ✓; 1/0.635 = 1.575 → 1.58 ✓; deaths 1 − 0.901 = 0.099 ✓,
1/0.4915 = 2.035 → 2.03 ✓ (the published factor uses the unrounded percentile of r, so a
check against the 3-dp rate can differ by ≤0.01 in the last place).

**Internal consistency on the level.** `r_C/r_D = 0.635/0.747 = 0.850`, so the implied **true**
CFR is `0.4833 × 0.850 = 0.411`; across the coupled ensemble the 5th/50th/95th percentiles of the
implied true CFR are **0.338 / 0.417 / 0.473** — entirely inside the BDBV historical 0.30–0.50
band. That the case/death ascertainment gap independently reproduces a plausible BDBV lethality
is the main reason to trust the *relative* calibration even though the *absolute* level rests on
judgment. On the weekly rather than cumulative ratio (0.5033) the implied true CFR is 0.428,
still inside the band.

**Movement from the prior.** Cases **0.659 → 0.635**; deaths **0.756 → 0.747**. The case rate
falls because two genuinely new and negative facts arrived: the five-zone surveillance halt, and
Africa CDC's 23%-of-expected-contacts figure with an explicit statement that the case decline
*"may also reflect underreporting"*. The death rate falls only marginally — the rising
community-death share (59% → 66%) is evidence that the post-mortem net is *working harder*, which
is positive for death ascertainment and partly offsets the same surveillance interruption.

---

## 7. Deliverable 3.5 — Late reporting (cohort week ending 2026-10-04)

`forecasts/all/future_underreporting/2026-10-06_full.csv` — **18 rows** (9 per metric).

### 7.1 The quantity and the construction

The cohort is cases **by symptom onset** and deaths **by date of death** in 2026-09-28 … 10-04,
restricted to those that **will eventually be reported as confirmed** (so the delay CDF integrates
to 1; never-reported events live in §6). Cohort days carry ages 6 … 0 at 2026-10-04, weighted by
the current trend (−0.81%/day, from ĝ_cases = 0.945), giving a mean cohort age of **3.03 days**.

Delay distributions are three-component gamma mixtures built from the evidence:

**Cases (onset → confirmed report), mean 11.7 days:**

| weight | mean | sd | what it is |
|---|---|---|---|
| 0.60 | 7.5 d | 4.3 | live case-finding: onset → alert → sample → sitrep. Mean raised from 7.0 last round because access is worse (MSF; five-zone interruption) |
| 0.33 | 12.3 d | 5.5 | post-mortem detection: onset → death (**9.3 d**, source 9) + ~3 d to confirm and publish. Weight from *"approximately one in three new infections identified only after a community death"* (UN, 09-23) |
| 0.07 | 45 d | 30 | retrospective case-finding / data reconciliation in newly affected zones. Raised from 0.05 because five health zones are currently not being worked |

**Deaths (date of death → confirmed-death report), mean 5.1 days:**

| weight | mean | sd | what it is |
|---|---|---|---|
| 0.36 | 2.0 d | 1.3 | death in a treatment centre of an already-confirmed case |
| 0.61 | 5.5 d | 3.4 | community death requiring post-mortem confirmation |
| 0.03 | 35 d | 25 | retrospective reconciliation |

The ETU/community split is **0.36 / 0.61** against last round's 0.41 / 0.56: MMWR gives 59%
outside ETUs in August, and the two most recent daily reports give **41 community deaths of 62
(66%)**; 0.61 is the blend.

Cross-check against the benchmark (source 11: 50% recorded by ~6 days, 90% by ~13 days): the case
mixture reaches 50% at about day **8.7** and 90% at about day **19.5** (deaths: 3.4 and 9.5) — slower than the European reference
system, which is the expected direction for a rural, access-constrained, partly post-mortem
detection system. **Independent in-outbreak corroboration**: Africa CDC's week-of-onset count of
**278** against the repo's report-date count of **383** for the same week (§3.1) implies that
roughly 27% of that week's eventual reports had not yet arrived *at the time of their briefing*,
which is consistent with a mean delay of ~10 days once the briefing's own lag is allowed for.

Uncertainty: a shared lognormal factor on all component scales (log-sd 0.22), a per-component
factor (log-sd 0.12), and a Dirichlet (concentration 50) on the mixture weights. 120,000
scenarios. On **every scenario** the identities hold **exactly** (verified: maximum absolute
error 0.0):
`unreported_this_week = Σ_k late_report_+k + still_unreported_+4` and
`still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j`,
because all three are computed from the same mixture CDF F:
`still_+k = Σ_j w_j (1 − F(age_j + 7k))`. Quantiles are then taken across scenarios, so the
identities hold only approximately for the medians — while at every quantile level
`still_unreported` is non-increasing in k and ≤ `unreported_this_week` (enforced and verified).

### 7.2 Published medians

| metric | unreported_this_week | late +1 | late +2 | late +3 | late +4 | still +1 | still +2 | still +3 | still +4 |
|---|---|---|---|---|---|---|---|---|---|
| cases | **0.891** | 0.466 | 0.270 | 0.081 | 0.023 | 0.424 | 0.151 | 0.069 | **0.044** |
| deaths | **0.594** | 0.483 | 0.074 | 0.011 | 0.004 | 0.103 | 0.028 | 0.015 | **0.011** |

Median identity check: cases 0.466 + 0.270 + 0.081 + 0.023 + 0.044 = **0.884** against 0.891
(0.7 pp apart — the expected small gap between medians of sums and sums of medians); deaths
0.483 + 0.074 + 0.011 + 0.004 + 0.011 = **0.583** against 0.594.

### 7.3 Reading, and the signals that could not be assessed

* **Right-truncation is large for cases and moderate for deaths.** 89% of the cases with onset in
  the week just ended have not yet been confirmed; 59% of its deaths. The difference is
  structural, not a modelling choice: the case cohort's clock starts at *symptom onset* and must
  run through care-seeking, alerting and confirmation, whereas the death cohort's clock starts at
  *death*, by which point 36% of the events belong to already-confirmed cases and need only to be
  recorded.
* **Delay shape: fast catch-up with a thicker tail than last round.** Just under half the case
  cohort's eventual reports arrive in the first following week and a further 27% in the second;
  **4.4% arrives after four weeks** (3.2% last round). The tail thickened deliberately: five
  health zones are currently not being worked, and whatever is found there later will be found
  late. This is not a queue-limited laboratory system — 25 laboratories against ~65 confirmations
  a day — it is an access-limited field system.
* **Metric difference, stated explicitly:** deaths backfill about four times faster than cases at
  +1 (still_+1 0.103 vs 0.424) and the gap persists at every quantile.
* **Could not be assessed:** (i) the *trend* in the delay distribution — no line list with onset
  dates exists in the repo, and the confirmation-yield series (§3.3) confounds delay with
  ascertainment; (ii) any direct onset-to-report distribution for this outbreak — the components
  are assembled from the published onset-to-death parameter, the ETU/community death split and a
  generic surveillance benchmark; (iii) whether the 10-01 sitrep supersession (n°140 → n°141)
  introduced any backfill; (iv) whether the five interrupted health zones will be reopened inside
  the window, which is the single biggest lever on the retrospective component.

---

## 8. Deliverable 3.3 — Spillover

`forecasts/all/spread/2026-10-06_full.csv` — **80 rows** (9 neighbours + ANY_NEIGHBOUR, × 2 events
× 4 horizons).

### 8.1 Hazard model

Importations into neighbour *i* follow an inhomogeneous Poisson process whose daily intensity is
**the same DRC daily reported-incidence path used in Numbers**:

    h_i(d) = λ_U · ξ · w_i · μ_C(d)

* `λ_U` = confirmed-importation hazard **per reported DRC case** for Uganda, the reference
  corridor, calibrated **entirely from the repo**: Uganda recorded new confirmed cases on **9
  distinct report days** over the first **1,048** DRC confirmed cases (to 2026-06-21, Uganda's
  last new case) and **zero** over the following **7,394** (to the anchor). The early regime — no
  border screening, outbreak not yet characterised — is down-weighted rather than discarded:
  `λ_U ~ Gamma(a, b)` with `a = 0.5 + 0.03 × 9 = 0.77` and `b = 7,394 + 0.03 × 1,048 = 7,425.4`,
  mean **1.039 × 10⁻⁴ per reported DRC case** (5th/50th/95th: 2.5e-6 / 6.4e-5 / 3.4e-4).
  `early_period_downweight = 0.03` is a named judgment call; at 0 it gives the pure Jeffreys
  0.5/7,394 = 6.8e-5, at 1.0 it gives 1.1e-3.
* `ξ ~ LogNormal(0, 0.35)`, mean-preserving — a **shared** export-intensity factor (border
  volume, screening posture, regional alert level).
* `w_i` = corridor weight relative to Uganda = 1.0.

**Dependence assumption for ANY_NEIGHBOUR, stated and justified:** neighbours are *conditionally
independent given* (a) the shared DRC daily reported-incidence path drawn from the Numbers
ensemble and (b) the shared export-intensity factor ξ. Both are genuine common drivers — one
national epidemic, one national export environment — so the marginals are positively dependent
and ANY is computed directly from the joint simulation,
`P(ANY, k) = E_path[1 − exp(−Σ_i λ_U ξ w_i X_k)]`, not from a product formula. After rounding to
3 dp the published ANY is clamped into `[max_i p_i, min(1, Σ_i p_i)]` of the published
per-neighbour values so the stated bound holds on the file exactly as written (the clamp was not
binding: the raw ANY values were 0.0863 / 0.1406 / 0.1876 / 0.2300).

### 8.2 Corridor weights, and how the DRC trajectory near each border enters

Each `w_i` combines (1) the share of **currently active** DRC transmission in provinces adjacent
to *i*, (2) movement-corridor intensity, (3) the neighbour's ability to detect and officially
confirm a case. `q_i` is the probability that an importation seeds at least one **detected**
locally-acquired case.

| neighbour | adjacent DRC provinces (share of *current* incidence) | corridor | detection | `w_i` | `q_i` | imported by +4 |
|---|---|---|---|---|---|---|
| **Uganda** | Ituri (57%) **and** North Kivu (36%) — essentially the entire active epidemic; **the growing bloc, Beni/Butembo/Katwa, sits on the Kasindi–Mpondwe axis** | 7 PoEs, **4,357 mean daily passengers** (repo mobility README); Kamango/Busunga 1,308/d and Mutwanga/Mpondwe 1,047/d | strong: 5,465 travellers screened, a completed outbreak's apparatus | **1.000** | 0.30 | **0.156** |
| **South Sudan** | Ituri's Aru/Aba northern tip; Haut-Uélé incl. **Dungu, "bordering South Sudan"** (Haut-Uélé ~25/wk and sustained) | substantial informal and displacement movement; no volume data in repo | weak | **0.250** | 0.50 | 0.046 |
| **Rwanda** | North Kivu (Goma–Rubavu, very high volume) and South Kivu (3 cases) | very high volume, but the North Kivu caseload is Beni/Butembo/Katwa, ~250–350 km north of Goma | strong | **0.140** | 0.22 | 0.027 |
| **Central African Republic** | Bas-Uélé (10 cases) and Sud Ubangi (2, incl. Bulu) | Zongo–Bangui is a major crossing | weak | **0.090** | 0.48 | 0.017 |
| **Burundi** | South Kivu (3 cases) — Uvira–Gatumba | busy crossing, negligible adjacent incidence | moderate | **0.055** | 0.38 | 0.011 |
| **Republic of the Congo** | Sud Ubangi / Équateur river borders | river crossings; Kinshasa–Brazzaville via internal travel | moderate | **0.055** | 0.40 | 0.011 |
| **Tanzania** | Lake Tanganyika ferries from South Kivu / Tanganyika | low, far from active zones | moderate | **0.035** | 0.28 | 0.007 |
| **Zambia** | Haut-Katanga (Kasumbalesa) — no cases | very high trade volume but ~1,500 km from the epidemic | moderate | **0.028** | 0.30 | 0.005 |
| **Angola** | Kongo Central / Kwango / Lualaba — no cases | far | moderate | **0.022** | 0.32 | 0.004 |

Each weight carries a floor of ~0.02 for long-range internal mobility (a case travelling within
DRC before crossing).

**Ordering cross-check against the published model (source 13).** Its whole-outbreak, Ituri-
calibrated importation probabilities imply relative hazards (via −ln(1−p), scaled to Uganda) of
Uganda 1.00, South Sudan 0.415, Rwanda 0.032, Burundi 0.007. The weights above preserve that
*ordering* exactly but are flatter for Rwanda and Burundi, deliberately: that model is calibrated
on **Ituri** transmission, and 36% of current incidence is now in **North Kivu**, which borders
Rwanda. South Sudan's weight is raised from 0.220 to 0.250 toward the published gradient and
because Dungu is new.

**How §4/§5 enter each neighbour's number.** The hazard is proportional to `μ_C(d)`, the *same*
daily reported-incidence path, so the whole spillover block inherits the Numbers distribution:
the median cumulative DRC reported cases over the four blocks are **547 / 964 / 1,370 / 1,773**
(against the Numbers CSV's median cumulative minus the anchor: 544 / 961 / 1,368 / 1,772 —
identical to within Monte-Carlo and rounding error), and Uganda's +4 probability is
`E[1 − exp(−λ_U ξ × X₄)] = 0.156`. **The composition matters and it now points the other way from
last round**: the bloc that is *growing* (North Kivu) is on the Uganda border, and the bloc that
is *falling* (Ituri) borders Uganda and South Sudan. That is why Uganda's +4 probability rises
0.117 → **0.156** and ANY rises 0.179 → **0.230** even though the per-case hazard λ_U was
re-estimated *downward* (another 375 DRC cases with no Uganda importation): the rise is driven by
the ~45% larger cumulative exposure (1,773 vs 1,200) and the raised South Sudan / Rwanda weights.
Conversely, the `reacceleration` mass in §5 is exactly what populates the upper tail of these
probabilities.

### 8.3 Local transmission

Local transmission requires an importation, then `Bernoulli(q_i)`, then a full generation: the
secondary case is confirmed at `t_import + Gamma(mean 15.4 d, sd 9.3 d) + Gamma(mean 5 d, sd 3 d)`.
This is computed exactly, not by a first-event approximation:
`Λ_loc,i(k) = λ_U ξ w_i q_i Σ_{u≤d_k} μ_C(u) F_delay(d_k − u)`, which makes
`local_transmission ≤ imported_case` true by construction (since q_i ≤ 1 and F ≤ 1) and puts
essentially zero probability inside the 9-day +1 block (every neighbour 0.000 at +1, ANY 0.000),
rising to ANY **0.036** by +4. `q_i` is highest for South Sudan (0.50) and CAR (0.48), where
response speed is weakest, and lowest for Rwanda (0.22); Uganda's 0.30 reflects both a strong
response and the in-repo precedent that its 15 importations generated 5 locally-acquired cases.

### 8.4 Published ANY_NEIGHBOUR and the bounds

| event | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| imported_case | **0.086** | **0.141** | **0.188** | **0.230** |
| local_transmission | **0.000** | **0.004** | **0.018** | **0.036** |

Bound check at +4 for `imported_case`: `max_i p_i = 0.156` (Uganda) ≤ **0.230** ≤
`Σ_i p_i = 0.156 + 0.046 + 0.027 + 0.017 + 0.011 + 0.011 + 0.007 + 0.005 + 0.004 = 0.284` ✓.
All series are non-decreasing across +1 … +4 and `local ≤ imported` everywhere (validated at all
80 rows).

### 8.5 Drivers I could not assess

(i) Crossing volumes for any border other than Uganda's — the repo carries PoE data only for the
7 DRC→Uganda points, so the other eight corridors are weighted on geography and qualitative
reporting alone. (ii) Current screening coverage or alert-system performance in any neighbour —
no in-repo indicator, and the Uganda dashboard has been static since 2026-07-28. (iii) The 2026
displacement picture — the repo's IDP matrices predate this outbreak. (iv) Whether population
movement out of Beni/Butembo toward Uganda has changed since those zones became the growth
front, which is the single driver most likely to make Uganda's number too low.

---

## 9. Cross-deliverable coherence

### 9.1 Numbers ↔ turning points

The regime probabilities are computed **from the Numbers ensemble itself** — the same 240,000
paths, classified one by one with the path weights summed per regime (§5.2–5.3). Nothing is
classified from the median. The validator re-derives each regime boundary as a count threshold on
`new_k` and confirms the published probability can be read off the published Numbers quantiles
(the worked trace in §5.3 reproduces 0.26 / 0.15 / 0.28 / 0.31 from the CSV columns alone). It
also confirms that the published median path falls in the top-two regime at all eight
metric × horizon cells — and in the **modal** regime at seven of eight, the exception being
deaths +1, which is explained in §5.3 rather than smoothed away.

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases: weekly-equiv median vs L₀ = 453 | 423 → continued_trend (modal 0.31) | 410 → continued_trend (0.38) | 398 → continued_trend (0.40) | 394 → continued_trend (0.41) |
| deaths: weekly-equiv median vs L₀ = 228 | 219 → continued_trend (0.28; modal reacceleration 0.31) | 209 → continued_trend (0.35) | 203 → continued_trend (0.39) | 201 → continued_trend (0.39) |

### 9.2 Numbers ↔ underreporting

**The Numbers CSV forecasts *reported confirmed* counts, so the §6 reporting rate does not scale
it.** Ascertainment enters only through *changes* over the window, and §4.4 states the assumption:
stable in expectation, with a two-sided 12% reporting-shock mixture carrying both the "five zones
reopen and release a backlog" and the "new remote zones lower ascertainment" risks. The §6 level
(r_C = 0.635) therefore implies, but does not alter, a **true** current incidence of about
453 / 0.635 ≈ **713 cases/week** and 228 / 0.747 ≈ **305 deaths/week**.

**The reported death-to-case relationship is kept consistent with the different ascertainment of
the two metrics.** The forecast's reported D/C ratio (0.5031 now, drifting to 0.5130 at +4 purely
from the North Kivu share) is a *reported* quantity reproduced by the provincial CFR composition
with no free parameter (§3.8). Dividing it by r_C/r_D = 0.850 gives an implied *true* weekly CFR
of 0.428 now and 0.436 at +4 — both inside the BDBV historical 0.30–0.50 band, and the drift is
attributable to North Kivu's genuinely higher lethality (59.1% reported) rather than to any
assumed change in ascertainment. If instead I had assumed equal ascertainment of cases and deaths,
the implied true CFR would be 0.503 — outside the historical band — which is itself evidence for
the δ > 0 coupling in §6.3.

### 9.3 Late reporting ↔ underreporting

The two **partition** the missing reports: §6 covers reports that never arrive, §7 the delay among
reports that do. Assuming the cohort's ascertainment matches §6, the implied share of the cohort's
**true** events reported by +k is `reporting_rate × (1 − still_unreported_+k)`:

| metric | by +1 | by +2 | by +3 | by +4 | eventual ceiling (= reporting_rate) |
|---|---|---|---|---|---|
| cases | 0.635 × (1 − 0.424) = **0.366** | **0.539** | **0.591** | **0.607** | 0.635 |
| deaths | 0.747 × (1 − 0.103) = **0.670** | **0.726** | **0.736** | **0.739** | 0.747 |

Each series rises toward, and never exceeds, its own ceiling ✓. The readings are plausible: five
weeks after onset about 61% of the week's true cases have been confirmed and a further 4% will
still arrive, with 36.5% never confirmed; for deaths the figure is 74% within five weeks against a
25% ceiling of never-confirmed deaths.

**A consistency check that ties the two to the Numbers anchor.** In an approximately stationary
reporting system the number of confirmations published in a week equals the eventual confirmations
of one onset cohort, i.e. `r_C × T` where T is the cohort's true size. With 453 published in the
anchor week, T ≈ 453/0.635 = **713 true cases/week** — exactly the figure §9.2 derives from the
other direction, and an underreporting factor of 713/453 = **1.57** against the published median
1.58 ✓.

### 9.4 Late reporting ↔ numbers

The DRC series is published on a **report-date** basis, so every late report lands in the reported
count on the day it arrives, not on its onset day. The Numbers model is fitted and simulated on
exactly that basis, which means the backlog arrival is already inside it — but the two must agree
on *how much* backlog is in flight, and they do:

* §7 says 89.1% of the week-to-10-04 case cohort is still unreported and 46.6% of it will arrive
  in the week ending 10-11, i.e. **0.466 × 713 ≈ 332 of the +1 block's reports come from that one
  cohort alone**; the rest of the +1 block's 544 comes from the weeks ending 10-11 (young, so
  little of it is reported yet) and from the tails of earlier cohorts. In a stationary system
  these sum back to ≈ r_C × T per week = 453/week, i.e. 583 over 9 days — against the published
  544, the 7% gap being exactly the modelled decline. **The two deliverables are describing the
  same flow.**
* **Reading the recent dip in the light of §7.** The 09-19 … 09-25 trough (375) is, on a
  report-date series with a ~10-day mean delay, mostly the *reporting* of onsets around 09-09 …
  09-15 — the period in which Africa CDC says surveillance was interrupted in five zones.
  The rebound to 453 is then the arrival of what those zones subsequently produced plus genuine
  North Kivu growth. This is why the model does **not** treat 453 as a new, higher baseline (the
  0.98 catch-up haircut) and does **not** treat 375 as the truth either (the 0.115 level log-sd).
* The `p_report_shock = 0.12` mixture in §4 and the 4.4% four-week-plus tail in §7 are the two
  faces of the same phenomenon and are deliberately parameterised together: a backlog release of
  ×1.15–1.55 on one block is the Numbers-side image of §7's retrospective component.

### 9.5 Spillover ↔ the rest

Same anchor (8,442 / 4,080 at 2026-10-02), same horizons, same hotspot read. The spillover hazard
is driven by **the Numbers ensemble's own daily reported-case path**, so the two are coupled path
by path rather than through a point estimate: the median cumulative exposures 547 / 964 / 1,370 /
1,773 reproduce the Numbers median cumulative minus the anchor (544 / 961 / 1,368 / 1,772) to
within Monte-Carlo error, and the validator checks this to 6%.

The §3.4 composition drives every corridor weight. The three statements that make this round's
spillover different from last round's are the same three that drive Numbers and Turning points:
**(i)** Ituri is falling at −11.5%/week, which pulls down the Uganda-north and South Sudan
corridors; **(ii)** North Kivu is growing at ~+12%/week and its growth front (Beni, Butembo,
Katwa, now Alimbongo) sits on the Uganda border axis and 250–350 km from Rwanda, which pushes
Uganda and Rwanda up; **(iii)** the national curve is flat rather than falling 36%, which raises
four-week cumulative exposure by ~45% and therefore raises every neighbour's probability roughly
proportionally. The §5 `reacceleration` mass (0.26–0.34) is the same object as the upper tail of
the spillover probabilities — on the paths where DRC reaccelerates, cumulative exposure at +4
reaches ~3,000 and Uganda's conditional importation probability exceeds 0.26.

Underreporting enters spillover only through the hazard's calibration basis: `λ_U` is defined
**per reported DRC case**, and both its numerator (Uganda importations) and denominator (DRC
reported cases) are reported quantities, so no ascertainment correction is applied or needed. If
true DRC incidence is 1.58× reported, the true per-*infection* export hazard is 1/1.58 of λ_U —
the product, which is what the forecast uses, is unchanged.

---

## 10. Self-check summary

| deliverable | path | rows | checks |
|---|---|---|---|
| 3.1 Numbers | `forecasts/all/numbers/2026-10-06_full.csv` | **16** | intervals ascending; non-negative integers; `+1` cumulative = anchor + `+1` new at **all 19 quantiles** for both metrics; cumulative ≥ anchor and non-decreasing across horizons at every level; median cumulative within 0.3% of anchor + Σ median new |
| 3.2 Turning points | `forecasts/all/turning_points/2026-10-06_full.csv` | **40** | `continued_trend + any_substantial_change = 1` exactly; `any = plateau + peak_decline + reacceleration` exactly; 2 dp; regimes derived path-by-path from the Numbers ensemble; non-monotonicity permitted (and present) |
| 3.3 Spillover | `forecasts/all/spread/2026-10-06_full.csv` | **80** | 9 neighbours + ANY; non-decreasing in k for all 20 series; `local ≤ imported` at all 40 cells; ANY inside `[max_i p_i, min(1, Σ p_i)]` at all 8 cells; 3 dp |
| 3.4 Underreporting | `forecasts/all/underreporting/2026-10-06_full.csv` | **6** | intervals ascending; `underreporting_rate = 1 − reporting_rate` and `underreporting_factor = 1/reporting_rate` with bounds swapped, verified at all 19 quantiles; 3 dp / 2 dp |
| 3.5 Late reporting | `forecasts/all/future_underreporting/2026-10-06_full.csv` | **18** | identities exact on every one of the 120,000 scenarios (max abs error 0.0); `still_unreported` non-increasing in k and ≤ `unreported_this_week` at all 19 quantile levels; fractions in [0,1]; 3 dp; median identity within 1.1 pp |

Shared-frame columns (`forecast_date` 2026-10-06, `anchor_date` 2026-10-02, `days_from_anchor`
9/16/23/30, `horizon_date` 2026-10-11/18/25 and 2026-11-01) are **byte-identical across every CSV
that carries them**, and `horizon_week_ending` in 3.5 equals `horizon_date` at the same `+k`.

`reasoning/code/all_forecast_validate_2026-10-06.py`: **1,957 assertions, 1,957 passed, 0 failed.**
