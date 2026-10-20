# 2026 Bundibugyo EVD outbreak — DR Congo — complete forecast set

**`forecast_date` 2026-10-20 · `anchor_date` 2026-10-18 · information cutoff 2026-10-20T01:00Z ·
one shared frame across all five CSVs · `country` = DRC only**

---

## 0. Headline

**The national curve is flat, and this round stops pricing a decline into it.** Reported
confirmed cases have run **487 → 463 → 486** over the three completed weeks to the anchor and
deaths **224 → 233 → 221**; the seven growth estimators average **+0.35%/week for cases** and
**−1.7%/week for deaths**. The two previous rounds both under-predicted — by 8.5% and then
**14.2%** in log at `+1` — because they carried forward a bias term estimated over origins that
all sat inside the steep September decline. Re-running that backtest on two origin sets
(§3.7) shows the bias **flips sign** depending on the phase: −3.3%/week over all origins,
**+5.1%/week** over post-trough origins. The two bracket zero; the defensible central assumption
is therefore **level persistence with no material drift**, and the published central path is
**485.5 → 486 → 484 → 480 → 475** weekly-equivalent new confirmed cases, a decline of only
**−2.1%** over four weeks against last round's −8.2%.

1. **The anchor is the cleanest of the series so far.** 2026-10-18: **9,552 confirmed cases /
   4,602 confirmed deaths** (in-repo). It is a **Sunday**, so `+1…+4` are four exact Monday–Sunday
   weeks and `days_from_anchor` = **7, 14, 21, 28**; `current_week_ending` = `anchor_date`. No
   bridging block, no day-of-week distortion, no missing row in the anchor week.
2. **Three independent public sources reproduce the repo to the unit**: WHO/UKHSA week-41
   (9,066 / 4,381 at 10-11, **+463 cases and +233 deaths** in that week — exactly the repo's
   week ending 10-11); Outbreak News Today (9,277 / 4,478 at 10-14, **65 new cases on 10-14** =
   the repo's 9,277 − 9,212); ECDC (9,455 / 4,561 / recovered 2,530 / isolation 925 at 10-17 —
   the repo's 10-17 row on all four).
3. **The provincial story reversed, which is itself the finding.** Last round's window pair said
   Ituri **−9.6%/week** and North Kivu **+36.7%/week**; the new window pair says Ituri
   **+19.9%/week** and North Kivu **−21.7%/week**. Both cannot be a forward rate. Over the whole
   09-23 → 10-17 span the blocs are Ituri ≈ 255/wk, North Kivu ≈ 160/wk, other provinces
   ≈ 45/wk and rising. The bloc growths are therefore shrunk hard toward flat
   (g_A0 = 0.98, g_B0 = 1.05) with the **widest parameter dispersion of any round so far**.
4. **The outbreak reached an eighth province.** Nord-Ubangi (Wapinda health zone, on the CAR
   border), 2 cases including 1 death; 66 of 178 health zones in 8 provinces. WHO AFRO's
   Regional Director: *"We see pockets of Ebola generally going down, but unfortunately
   geographically it's spreading out."* That sentence is the whole forecast.
5. **Kenya's cluster is now 8 confirmed cases including 1 death, all traced to the single
   importation of 2026-10-06, some among health workers.** Kenya has no land border with DRC so
   it is not in the neighbour set, but it is decisive evidence on `q_i` — the chance that one
   importation produces a *detected* locally-acquired case — which is raised for every
   neighbour (§8.3).
6. **A real non-pharmaceutical intervention starts inside the window.** North Kivu announced on
   Sunday 2026-10-18, effective Monday **2026-10-19**: a one-week ban on entry to the province
   from Ituri, passenger limits on motorcycles and cars, suspension of large gatherings, and a
   20-person cap on burials. With an ~8.5-day incubation and an ~12-day onset-to-report delay,
   any transmission effect reaches the *reported* curve around **+3**, and only as a modest
   downward tilt (it is one week of restrictions). It is priced into the bloc-B attractor
   (g_B∞ = 0.97) and nothing more. **No pharmaceutical lever can move the reported curve inside
   2026-10-19 … 11-15** (§1.2 source 11).

Published medians, new confirmed: **cases 485 / 482 / 479 / 474**, **deaths 224 / 221 / 219 / 215**;
cumulative **10,037 / 10,529 / 11,023 / 11,517** cases and **4,826 / 5,051 / 5,277 / 5,503** deaths.
`continued_trend` is 0.23–0.31 and `any_substantial_change` **0.69–0.77**, with
`reacceleration` (0.36–0.43) the modal regime at every cell — the honest consequence of a wide
band around a flat curve, explained in §5.4.

---

## 1. Sources

### 1.1 Outbreak data — in-repo (every current-outbreak national count traces to these files)

| file | what is taken from it |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC daily cumulative confirmed cases / confirmed deaths / recovered / suspects-in-isolation, 2026-05-14 … **2026-10-18** (151 rows; 149 carry cases and deaths — only **2026-10-07** and **2026-10-08** are blank). **The 2026-10-03 row, absent last round, is now present (8,544)**, which revises the trailing-7 at the previous anchor from the interpolated 447.5 to the observed **434**. |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance: the 2026-10-18 row comes from the **INSP sitrep-grid fallback** (`insp_fallback.needed = true`, `date = 2026-10-18`, cases 9,552 / deaths 4,602 / recovered 2,550 / isolation 937), from **INSP SitRep n°157 of 18-10-2026** (`https://insp.cd/sitrep-n157-mve-bdbv-18-10-2026/`); the maintained per-indicator GitHub CSVs had only reached 2026-10-16 (9,415 / 4,536) |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new / cumulative confirmed cases, 2026-05-15 … 2026-07-28 — **9 report days with ≥1 new case, last on 2026-06-21**, cumulative 20; used only for the spillover exportation base rate |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda dashboard snapshot: 20 cases (**15 imported, 5 local**), 2 deaths, 5,465 travellers screened, `dashboard_as_of_date` 2026-07-28 (static since) |
| `data/processed/README_bdbv2026_mobility_data.md` | DRC→Uganda point-of-entry passenger volumes (7 PoEs, **4,357 mean daily passengers**; Kamango/Busunga 1,308/d, Mutwanga/Mpondwe 1,047/d); the **absence** of equivalent data for any other border |
| `data/processed/outdated_INSP_reports.csv` | superseded-sitrep audit; nothing newer than 2026-10-05, so no supersession affects the anchor week |
| `forecasts/all/*/2026-10-13_full.csv`, `reasoning/2026-10-13_all-forecast-full.md` | my own prior round — used only for scoring in §2.4 and for the parameter deltas, not copied |

**No current-outbreak national count in this document or in the five CSVs comes from the web or
from memory.** Web sources supply method parameters, historical analogues, qualitative response
context, and the *provincial composition* of incidence (structure laid on the repo's own totals,
never an alternative national count). Disagreements are recorded in §3.1.

### 1.2 Method, parameter and context sources from the web (accessed 2026-10-20, all published at or before the cutoff)

1. **Provincial composition at 2026-10-17 — the structural core of this round.** ECDC,
   *Ebola disease outbreak in the Democratic Republic of the Congo and Uganda*,
   https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda
   (page updated **2026-10-19 14:35**, epidemiological data **as of 2026-10-18, case data to
   2026-10-17**): **9,455 confirmed cases / 4,561 deaths / 2,530 recovered / 925 hospitalised in
   isolation** — identical to the repo's 2026-10-17 row on all four — with the breakdown
   **Ituri 6,918 (3,197 deaths; 28 of 36 health zones) · North Kivu 2,036 (1,156; 17 of 34) ·
   Haut-Uélé 408 (176; 7 of 13) · Tshopo 73 (25; 7 of 23) · Bas-Uélé 13 (4; 4 of 11) ·
   South Kivu 3 (1) · Sud Ubangi 2 (1) · Nord Ubangi 2 (1) — newly affected**;
   **66 of 178 health zones** in **eight** provinces; contact follow-up **80%**;
   **Kenya 8 confirmed cases including 1 death as of 2026-10-18, all linked to the imported case
   of 2026-10-06**; Uganda's own outbreak (20 cases, May–June) **declared over 2026-08-25**;
   EU/EEA importation risk "very low". The eight provincial figures sum to **9,455 and 4,561
   exactly**.
   → the three-bloc decomposition (§3.5), the incident provincial CFR weights (§3.9), the
   corridor weights (§8.2), and the `q_i` evidence (§8.3).
2. **The week-41 national and provincial cross-check.** UK Health Security Agency,
   *Outbreaks under monitoring: week 41 (week ending 11 October 2026)*, published **2026-10-15**,
   https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-41-week-ending-11-october-2026:
   DRC **9,066 / 4,381 as of 2026-10-11**, **+463 confirmed cases and +233 confirmed deaths**
   since the week-40 report — **exactly** the repo's week ending 2026-10-11; 7 provinces and 65
   health zones; **Ituri 6,695 / 3,099 · North Kivu 1,911 / 1,092 · Haut-Uélé 383 / 162**;
   Uganda declared over 2026-08-27 (20 cases, 2 deaths, **15 imported**); Kenya 2 confirmed and
   1 death as of 2026-10-14; WHO risk **very high** DRC, **high** for land-border neighbours,
   **low** regionally and globally; *"Incidence remains high and fluctuates nationally. Newly
   reported cases in Ituri have generally decreased, while transmission persists in North Kivu
   and Haut-Uele."*
   → the 2026-10-11 provincial snapshot used in §3.5, and the qualitative direction check that
   argues against taking this round's measured Ituri **+19.9%/week** at face value.
3. **The 2026-10-14 daily cross-check and provincial split of one day's cases.**
   Outbreak News Today, *Ebola outbreak update through October 14*, published **2026-10-16**,
   data as of **2026-10-14**, https://outbreaknewstoday.substack.com/p/ebola-outbreak-update-through-october:
   **9,277 / 4,478** (the repo's 10-14 row exactly), CFR 48.3%; **65 new confirmed cases on
   10-14** = the repo's 9,277 − 9,212, split **Ituri 31 · North Kivu 28 · Haut-Uélé 5 ·
   Tshopo 1**; 65 of 167 health zones; Ituri **73.4%** of cumulative cases.
   → evidence that the *daily* provincial split is far noisier than the weekly one (North Kivu
   is 43% of that day against 32% of the week), which is why §3.5 shrinks the bloc growths hard.
4. **The eighth province, the trend in the response's own words, and the new intervention.**
   Associated Press via The Manila Times, *Congo's fast-moving Ebola outbreak spreads to eighth
   province*, **2026-10-19**,
   https://www.manilatimes.net/2026/10/19/world/americas-emea/congos-fast-moving-ebola-outbreak-spreads-to-eighth-province/2448287:
   **Nord-Ubangi**, which **borders the Central African Republic**, has recorded **2 cases
   including 1 death** in the **Wapinda** health zone, which borders Bas-Uélé; at least 9,400
   cases and over 4,500 deaths; Ituri remains the epicentre with almost three-quarters of
   confirmed cases; 66 health zones affected. **WHO Regional Director for Africa:
   *"We see pockets of Ebola generally going down, but unfortunately geographically it's
   spreading out."*** **North Kivu measures announced Sunday 2026-10-18, effective Monday
   2026-10-19**: a **one-week ban on entry to the province from Ituri**, a limit of two people
   on a motorcycle and four in a car, and suspension of large public gatherings including mass
   sports events, nightclubs and political demonstrations.
   → the CAR corridor weight (§8.2), the bloc-B attractor, and the assessed intervention effect
   (§4.5). A second outlet seen **only via the search index** (Rio Times,
   https://www.riotimesonline.com/dr-congo-north-kivu-ebola-restrictions-2026/) adds a **20-person
   cap on burials** and reports the North Kivu governor giving **1,252 Ebola deaths as of
   2026-10-17** — a figure **not used**; see disagreement 3 in §3.1.
5. **Access, security and surveillance deterioration in Ituri.** UN News, *Ebola response faces
   setback as transit centre burns down in DR Congo camp*, **2026-10-01**,
   https://news.un.org/en/story/2026/10/1168499: a transit centre in **Kigonze camp (Ituri)
   burned down on 2026-09-29** and the camp (≈19,000 people) is abandoned; humanitarian access
   is **restricted in Fataki, Drodro and Lita health zones**; insecurity has **delayed transport
   of samples from Fataki to Bunia** and disrupted patient transfers; **some aid organisations
   have suspended activities**; **two Ebola response workers were killed in Lubero (North Kivu)
   on 27 and 28 September**; >3,000 fled Rhoe camp (Djugu); >24,000 displaced in Masisi since
   mid-September. Capacity: a target of **>1,800 beds across 54 facilities in 34 health zones**,
   **>1,400 additional health professionals needed**, and mobile safe-burial teams up from
   **53 to 114** across Ituri.
   → a *new, documented* downward pressure on case ascertainment (§6.2) and a slower
   live-case-finding component in the delay mixture (§7.1); and, on the other side, the bed and
   burial-team scale-up behind the Ituri attractor g_A∞ = 0.95.
6. **The Kenya cluster, which calibrates `q_i`.** ECDC (source 1) gives **8 confirmed cases
   including 1 death as of 2026-10-18, all linked to the first case**; International Rescue
   Committee, *Kenya: IRC scales up Ebola response as cases climb and the threat persists*,
   **2026-10-19**, https://www.rescue.org/press-release/kenya-irc-scales-ebola-response-cases-climb-and-threat-persists:
   **seven further cases since the first on 6 October**, with contacts traced and quarantined;
   UN News, *Kenya races to trace all contacts after first Ebola death*,
   https://news.un.org/en/story/2026/10/1168542. The index case was a Kenyan resident of DRC who
   fell ill there, **used several health facilities without being detected**, travelled **by road
   from Beni (North Kivu) through Uganda**, then flew to Nairobi (Al Jazeera, **2026-10-11**,
   https://www.aljazeera.com/news/2026/10/11/ebola-spreads-in-eastern-drc-as-kenya-confirms-imported-case).
   → the **half-event** Uganda-corridor exportation in λ_U (§8.1); the uplift to every `q_i`
   (§8.3); and a documented DRC ascertainment miss (§6.2).
7. **The national trend as of 2026-10-06, and the community-death share.** WHO Disease Outbreak
   News, *Ebola disease caused by Bundibugyo virus — Democratic Republic of the Congo*,
   https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON619 (published
   **2026-10-08**, data as of **2026-10-06**): 8,728 / 4,205, CFR 48.2%, 64 health zones in 7
   provinces with **48 reporting cases in the past 21 days**; weekly cases **475 → 487 (+2.5%)**,
   weekly deaths **222 → 224**; about 72 new cases per day; contact follow-up **80.4%**
   (23,741 of 29,535 on 2026-10-04); **of 372 deaths reported since 2026-09-25, 264 (71%)
   occurred in communities** and 108 in treatment centres; North Kivu CFR **57.7%**; Alimbongo
   (North Kivu) the most recently affected zone at that date. **No newer DON existed at the
   cutoff** (a search for DON620 returned nothing).
   → the community/ETU split in the death-delay mixture (§7.1), the community-death signal in
   §6.2, and the neighbour risk level in §8.
8. **Earlier qualitative context carried forward** (published before the cutoff; accessed and
   recorded in `reasoning/2026-10-13_all-forecast-full.md` §1.2, from which these readings are
   taken unchanged). Africa CDC via Xinhua, 2026-10-01,
   https://english.news.cn/africa/20261001/f3653305da3047b786469b0fd93127ed/c.html and CIDRAP,
   https://www.cidrap.umn.edu/ebola/dr-congo-ebola-cases-grow-deaths-top-4000-officials-struggle-ascertain-numbers-trends:
   **~14 contacts identified per confirmed case against a target of 60**; **~23% of estimated
   contacts receive follow-up**; **nearly 80% of new cases emerge outside recognised contact
   networks**; surveillance strengthening **halted in five health zones — Katwa, Beni, Butembo,
   Nizi, Nia-Nia**; the decline "may also reflect underreporting". MSF,
   https://www.doctorswithoutborders.org/latest/ebola-disease-outbreak-2026-how-msf-responding:
   treatment centres, 480+ beds, "new hotspots emerge every week". UN News via GlobalSecurity,
   2026-09-23, https://www.globalsecurity.org/security/library/news/2026/09/sec-260923-unnews01.htm:
   Ituri −26%, Haut-Uélé −15%, **North Kivu +73% over 21 days**; "approximately one in three new
   infections are identified only after deaths occur outside treatment centres". Reuters via
   Internazionale, 2026-05-22,
   https://www.internazionale.it/ultime-notizie-reuters/2026/05/22/congo-province-bans-funeral-wakes-to-contain-ebola-s-spread-2:
   **Ituri had already imposed burials by specialised teams only, a ban on funeral wakes and a
   50-person cap on gatherings in May 2026** — the same family of measures North Kivu adopted on
   2026-10-19, which is why §4.5 treats the new package as incremental rather than novel.
9. **Real-time EVD forecasts over-predict and calibration collapses beyond two weeks.**
   Funk et al., *Assessing the performance of real-time epidemic forecasts: Ebola in Western
   Area, Sierra Leone 2014-15*, https://pmc.ncbi.nlm.nih.gov/articles/PMC6386417/: systematic
   over-estimation of **12% at 1 week rising to 44% at 5**; Anderson–Darling calibration
   p = 0.26 / 0.14 / **0.03** / **<0.01**; "good probabilistic calibration was achievable at
   short time horizons of one or two weeks ahead but model predictions were increasingly
   unreliable at longer forecasting horizons."
   → the **linear-in-horizon** predictive log-sd targets in §4.4.
10. **Resurgence after an apparent turn, and waves that stall rather than decline.**
    *Multi-model forecasts of the ongoing Ebola epidemic in the DRC, March–October 2019*,
    J R Soc Interface, https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568/: "none of the models
    employed here would have anticipated the 2019 disease resurgence"; "multiple Ebola
    resurgences … have resulted in a multimodal incidence pattern". Chowell, Tariq & Hyman,
    *A novel sub-epidemic modeling framework for short-term forecasting epidemic waves*,
    BMC Medicine 2019, https://pmc.ncbi.nlm.nih.gov/articles/PMC6704534/: "stable incidence
    patterns with sustained or damped oscillations"; applied to DRC Ebola the decline parameter
    q is "estimated to be very low".
    → the upward-skewed bloc regime shocks (`pB_up` = 0.12) and the bloc attractors, which put a
    **floor under any decline and a ceiling over any growth**.
11. **Assessed intervention effect inside 2026-10-19 … 11-15: no measurable pharmaceutical
    effect.** Population-level readings only, from UN News, *New Ebola vaccine trial launches as
    outbreak spreads in DR Congo*, 2026-08, https://news.un.org/en/story/2026/08/1168072;
    ABC News, *Moderna begins Phase 1 clinical trial of Ebola vaccine against strain behind DRC
    outbreak*, https://abcnews.com/Health/moderna-begins-phase-1-clinical-trial-ebola-vaccine/story?id=135365177;
    and CNN/AP, 2026-10-04, https://www.cnn.com/2026/10/04/health/ebola-drug-trial-congo
    (via the search index). **There is no licensed vaccine and no approved specific treatment for
    Bundibugyo virus**; the candidates that exist are in **Phase 1 outside the DRC**; the studies
    enrolled inside the DRC are small (hundreds of participants) against a national weekly
    incidence near 490 confirmed cases and an at-risk population in the tens of millions.
    **No pharmaceutical lever can bend the national reported curve within four weeks**, so the
    forecast contains none. *(No trial design, dosing, clinical or laboratory content was read
    into this analysis; only the population-level scale above.)*
12. **EVD epidemiological parameters.** *Ebola virus disease mathematical models and
    epidemiological parameters: a systematic review*, Lancet Infect Dis 2024,
    https://www.thelancet.com/article/S1473-3099(24)00374-8/abstract: **serial interval
    15.4 d (95% CI 13.2–17.5)**, incubation **8.5 d**, **symptom-onset-to-death 9.3 d**.
    → the Wallinga–Lipsitch Rt proxy (§3.8), the post-mortem-detection component of the case
    delay mixture (§7.1), and the local-transmission kernel (§8.3).
13. **Surveillance completeness.** CDC MMWR, *Notes from the Field … Bundibugyo Virus — DRC,
    August 2026*, https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm (data as of 2026-08-21):
    5,458 confirmed cases, 2,606 (48%) confirmed deaths; **59% of confirmed deaths occurred
    outside Ebola treatment units**; **10.6 contacts per case** against a ≥20 target; only
    **15%–20%** of new confirmed cases previously listed as contacts.
14. **Reporting-delay benchmark.** *Increasing situational awareness through nowcasting of the
    reproduction number*, Frontiers in Public Health 2024,
    https://www.frontiersin.org/journals/public-health/articles/10.3389/fpubh.2024.1430920/full:
    the surveillance system took about **6 days (95% quantile 5–8) to record 50% of cases** and
    about **13 days (7–17) to record 90%**. → the delay-shape benchmark in §7.1.
15. **Underreporting magnitude in an African EVD epidemic.** Dalziel et al., *Unreported cases in
    the 2014-2016 Ebola epidemic*, PLOS NTD 2018,
    https://pmc.ncbi.nlm.nih.gov/articles/PMC5806896/: reporting rate **0.68 (CrI 0.45–0.73)**
    overall, with much lower rates early and ≥0.83 by month ~10. → the level band in §6.3.
16. **Published forecasts and spillover models for this event (forecast context, not inputs).**
    CDC MMWR, *Modeled Scenario Projections for the Ebola Disease Outbreak Caused by Bundibugyo
    Virus, 2026*, https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm (May 2026): with 20%
    isolation the probability of exceeding 20,000 cases within three months was 65%; at 70%
    isolation the chance of ≥10,000 fell to about 1 in 20 — the realised path (9,552 at five
    months) sits between those arms. *Size of the 2026 Ebola outbreak and risk of cross-border
    spillover from Bundibugyo virus in Ituri Province, DR Congo*, Lancet Infect Dis,
    https://pubmed.ncbi.nlm.nih.gov/42349475/ — its Ituri-calibrated importation probabilities
    supply the **ordering** cross-check in §8.2. A researchsquare preprint,
    https://www.researchsquare.com/article/rs-10813842/v1, projected >20,000 cases by
    2026-10-02 on an exponential fit; that did not happen, which is itself evidence for §9's
    refusal to extrapolate a measured rate.

### 1.3 Scripts (all reproducible, seed 20261020; run with `python3 -I`)

| script | what it does |
|---|---|
| `reasoning/code/all_forecast_evidence_2026-10-20.py` | data-quality screen (monotonicity, gaps, spikes), Sunday-ending weekly series, day-of-week profile and DOW-adjusted rolling-7, gap-aware quasi-Poisson log-linear fits over 10/14/21/28/35-day windows, block-ratio and regression growth estimators, confirmation yield per isolation-day, scoring of the 2026-10-13 prior → `_evidence_2026-10-20.json` |
| `reasoning/code/all_forecast_backtest_2026-10-20.py` | growth-retention backtest over α ∈ {0,…,1} on **two** origin sets (ALL from 2026-08-15; POST from 2026-09-20) → `_backtest_2026-10-20.json` |
| `reasoning/code/all_forecast_2026-10-20.py` | the two-pass 200,000-path Monte Carlo feeding Numbers, Turning points and Spillover; the 400,000-draw coupled reporting-rate posterior (Underreporting); the 120,000-scenario delay ensemble (Late reporting); writes all five CSVs plus `_forecast_2026-10-20.json` |
| `reasoning/code/all_forecast_trace_2026-10-20.py` | re-derives every cross-deliverable number in §9 **from the published CSVs** |
| `reasoning/code/all_forecast_sensitivity_2026-10-20.py` | the one-parameter sweep of §8.1 (Kenya-transit weight → Uganda's +4 importation probability) |
| `reasoning/code/all_forecast_validate_2026-10-20.py` | **1,046 assertions; 1,046 passed, 0 failed** |

---

## 2. Shared frame (identical in every CSV that carries the field)

### 2.1 Dates

* `forecast_date` = **2026-10-20** (pipeline runtime contract; a Tuesday).
* Information cutoff = **2026-10-20T01:00Z**.
* `anchor_date` = the latest date on or before the cutoff on which the DRC series reports either
  cumulative confirmed cases or deaths = **2026-10-18** (a **Sunday**; both metrics present).
* Horizons = the first four Sundays strictly after `forecast_date`:
  **+1 2026-10-25, +2 2026-11-01, +3 2026-11-08, +4 2026-11-15**, with
  `days_from_anchor` = **7, 14, 21, 28**.
* `current_week_ending` = the latest Sunday on or before `forecast_date` = **2026-10-18**
  = `anchor_date`; `horizon_week_ending` at +k = 2026-10-18 + 7k = exactly the four
  `horizon_date` values.
* **Every block is a complete Monday–Sunday week.** The `+1` block is 2026-10-19 … 2026-10-25.
  Day-of-week exposure sums are therefore exactly 7.0 for all four blocks and for both metrics,
  so `new_k` *is* the weekly-equivalent level with no conversion — unlike the previous two
  rounds, which carried 8- and 9-day bridging blocks containing two Sundays.

### 2.2 Country and neighbour set

Forecast country: **DRC** only. Neighbour set for 3.3 — DRC's nine land-border neighbours:
**Angola, Burundi, Central African Republic, Republic of the Congo, Rwanda, South Sudan,
Tanzania, Uganda, Zambia**. **Kenya** (8 confirmed cases by 2026-10-18) and the **Netherlands**
(a medical evacuation on 2026-10-01) share no land border with DRC and are therefore **not** in
the neighbour set; the Kenya cluster enters only as evidence on the export hazard and on `q_i`
(§8.1, §8.3).

### 2.3 Anchors

| country | metric | anchor | source row |
|---|---|---|---|
| DRC | cases | **9,552** | `DRC_numerical_data_daily.csv`, 2026-10-18 |
| DRC | deaths | **4,602** | same row |

**Provenance and corroboration.** The metadata records the 2026-10-18 row as an INSP
sitrep-grid fallback (SitRep n°157). It is internally coherent (cases 9,552, deaths 4,602,
recovered 2,550, isolation 937), it continues a strictly monotone series, and the three
*preceding* rows that external sources do cover match those sources exactly (10-11 → UKHSA,
10-14 → Outbreak News Today, 10-17 → ECDC). No label repair is applied.

Intervals throughout: the median plus the central 10% … 90% intervals, `loX`/`hiX` = the
(50 − X/2)th / (50 + X/2)th percentiles, ascending everywhere.

### 2.4 Scoring the 2026-10-13 prior — and the correction it forces

The prior's `+1` horizon was **2026-10-18** over the 8-day block 2026-10-11 … 10-18, from anchor
2026-10-10 (cases 8,978 / deaths 4,336). **The entire block is now directly observed**, with no
interpolation at all:

| prior `+1` | median | realised | log error ln(median/realised) | realised PIT | published log-sd | σ miss | 90% band |
|---|---|---|---|---|---|---|---|
| cases | 498 | **574** (9,552 − 8,978) | **−0.1420** | **75.7** | 0.212 | **+0.67** | [352, 706] |
| deaths | 254 | **266** (4,602 − 4,336) | **−0.0462** | 58.1 | 0.226 | +0.20 | [175, 368] |

Both realisations are comfortably inside the 90% band — the **intervals** were well calibrated —
but the **medians under-predicted for the second round running**: +0.085 at 2026-10-06, **+0.142**
now. That is not noise, it is a one-sided bias, and its mechanism is identifiable.

**Diagnosis.** Both rounds set the central path by blending a bloc mechanism with a "persistence
plus fitted bias" path, where the bias came from a backtest over origins beginning 2026-08-15.
Every one of those origins sits inside the steep late-August/September decline, so the fitted
bias is a *decline* (−3 to −5%/week) that the model then projected forward into a phase that was
no longer declining. §3.7 re-runs that backtest on a second origin set and shows the bias
**reverses sign** when the origins sit after the 09-27 trough.

**Three corrections adopted this round, and nothing else changed for its own sake.**

1. **The forward drift is taken from a two-sided bias estimate that brackets zero**
   (+0.74%/week, §3.7) instead of a one-sided one. The central four-week change moves from
   **−8.2% to −2.1%**.
2. **The level read drops the inflated estimator.** The DOW-adjusted rolling-7 reads 494 at the
   anchor because of a Saturday→Sunday reporting shift inside the anchor week (40 then 97
   against an expected ≈ 76 / 64); its weight falls from 0.25 to **0.15** in favour of the block
   total 486 and the 14-day mean 474.5. `L0_cases` = **485.5**.
3. **The turning-point `plateau` rule is repaired for ĝ > 1.** Last round capped the plateau bar
   at `min((ln ĝ + f)·t, 0)`, which is well defined only while ĝ < 1. With ĝ_cases = 1.0035 that
   cap would put the entire current regime inside `plateau` and leave `continued_trend` meaning
   "net down", which is not what the specification says it means. §5.2 replaces the cap with a
   **fixed +4% tolerance above the current-regime projection**, which degenerates gracefully in
   both directions.

Retained from the previous rounds because they scored well: **α = 0** (do not extrapolate the
measured growth rate — re-confirmed in §3.7 on both origin sets and at every horizon), treating
the **level itself** as uncertain, and **generous bands beyond +2**.

---

## 3. Epidemiological read of the data

### 3.1 Data-quality screen

* **Monotonicity: clean.** Zero violations in either cumulative series across all 149 observed
  rows (`all_forecast_evidence_2026-10-20.py`).
* **Gaps.** No calendar day is missing from the last 45 rows. Only **2026-10-07** and
  **2026-10-08** carry blank cases/deaths (the rows exist with recovered and isolation). Every
  estimator here treats an observed cumulative pair as a **block** total and allocates it by the
  empirical day-of-week weights, so no gap is filled with a straight line. **2026-10-03 is now
  present (8,544)** — it was absent last round.
* **Spikes: none.** No single-day increment in the last 60 days exceeds 3× its trailing-14
  median. The 2026-07-22 outlier (+369 / +236) is 88 days before the anchor and outside every
  estimation window used (the longest is 35 days); it informs the `p_report_shock` mixture
  (§4.1 step 7) rather than being repaired.
* **One within-week reporting shift, handled.** The anchor week's daily case increments are
  Mon 78 · Tue 68 · Wed 65 · Thu 71 · Fri 67 · **Sat 40 · Sun 97**. Saturday is normally the
  strongest reporting day (DOW 1.0958) and Sunday the weakest (0.9187), so the weekend pair is
  plainly shifted by one day. The two-day total is **137** against the DOW expectation
  (1.0958 + 0.9187)/7 × 486 = **139.9**, i.e. the *weekly* total is undisturbed. Deaths show the
  same pattern (Sat 25 · Sun 41). This is why §2.4 correction 2 down-weights the DOW-adjusted
  rolling-7 and relies on the block total.
* **Disagreement 1, recorded.** The US CDC situation summary
  (https://www.cdc.gov/ebola/situation-summary/index.html) reports **9,455 / 4,561 "as of
  October 18, 2026"**. Those are precisely the repo's **2026-10-17** values; the discrepancy is a
  one-day labelling offset, not a conflict in the counts. The repo is used.
* **Disagreement 2, recorded.** RIVM's 2026-10-19 page gives **9,277 / 4,478**, which is the
  repo's **2026-10-14** row — a four-day publication lag, not a conflict.
* **Disagreement 3, recorded and not used.** The North Kivu governor is reported as giving
  **1,252 Ebola deaths in the province as of 2026-10-17**, against ECDC's **1,156 confirmed**
  deaths there on the same date. The 96-death gap is consistent with the provincial figure
  including probable/suspected deaths, which the national **confirmed** series excludes.
  Nothing in this forecast depends on it. It is, however, a reminder that the confirmed series is
  a floor — which is exactly what §6 prices.
* **Disagreement 4, recorded.** Health-zone denominators differ across sources (ECDC 66 of
  **178**, WHO DON619 64 of **167**, Outbreak News Today 65 of 167). The denominator moved
  because the eighth province brought its zones into the frame. Only the *numerator* trend is
  used (64 → 65 → 66 affected zones), as a qualitative geographic-spread signal.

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
| 2026-09-27 | **383** (trough) | 0.806 | **192** | 0.865 | 0.501 |
| 2026-10-04 | 487 | 1.272 | 224 | 1.167 | 0.460 |
| 2026-10-11 | 463 | 0.951 | 233 | 1.040 | 0.503 |
| **2026-10-18 (anchor week)** | **486** | **1.050** | **221** | **0.949** | **0.455** |

WHO DON619 quotes 475 → 487 and 222 → 224 for the three completed weeks it covers, and UKHSA
quotes **+463 / +233** for the week ending 10-11 — so the repo's weekly aggregation and the
response's own are the same object on the same (Monday–Sunday, report-date) basis.

**The last four weeks are flat.** 383 · 487 · 463 · **486**, mean 455; the last three average
**478.7**. Deaths 192 · 224 · 233 · **221**, last three averaging **226**. The **D/C ratio** over
twelve weeks ranges 0.455–0.573 with no trend; the last three weeks give 678/1,436 = **0.472**.

### 3.3 The shape: a trough, a rebound, and a flat top one step higher

DOW-adjusted rolling-7 confirmed cases, 2026-09-29 → anchor:
402 · 408 · 428 · 450 · 472 · 483 · 491 · **501 (10-06)** · 488 · 474 · 470 · **435 (10-10)** ·
467 · 484 · 489 · 492 · 501 · **506 (10-16)** · 484 · **494 (10-18)**.
Deaths: 204 · 220 · 209 · 227 · 213 · 223 · 223 · 222 · 223 · 236 · 235 · 223 · 233 · 232 ·
236 · **237 (10-14)** · 232 · 221 · 225 · **221 (10-18)**.

So cases have settled into a band of **484–506** — the anchor week's 486 is **+26.9% on the
trough week ending 09-27 (383)** and **−24.1% on the peak week ending 08-16 (640)** — and deaths
into **221–237** (221 against a trough of 192 and a peak of 367). The level is roughly **12%
higher** than the level the previous round adopted (449.7, against a now-observed trailing-7 of
434 at that anchor). That is the single largest reason this round's numbers are higher.

**Is the higher level more testing or more disease?** The confirmation yield per
suspect-in-isolation day says it is not a throughput expansion:

| 7 days ending | new confirmed cases | mean suspects in isolation | confirmations per isolation-day |
|---|---|---|---|
| 2026-09-06 | 586 | 813.4 | 0.1029 |
| 2026-09-13 | 572 | 855.6 | 0.0955 |
| 2026-09-20 | 475 | 902.7 | 0.0752 |
| 2026-09-27 | 383 | 840.4 | **0.0651** |
| 2026-10-04 | 487 | 841.0 | 0.0827 |
| 2026-10-11 | 463 | 953.1 | 0.0694 |
| **2026-10-18** | **486** | **917.1** | **0.0757** |

The isolation census is **down 3.8%** on the week while confirmations are **up 5.0%**, so the
yield has recovered from the trough but remains well below early September. Read with source 5's
Ituri access deterioration, source 8's five interrupted health zones, and contact follow-up
sitting flat at **80–81%** since 2026-10-04, the adopted interpretation is: **the current level
is genuinely ≈ 486, the net is roughly as wide as it was a fortnight ago, and the case-finding
system is neither expanding nor contracting fast enough to explain the move.** `level_logsd`
= **0.080** prices the remaining ambiguity (median level 485.5, 90% range 426–554).

### 3.4 Day-of-week profiles

Ratio of the daily increment to the centred rolling-7, averaged by weekday over
**2026-08-10 … 2026-10-18**, normalised to mean 1, Mon…Sun:

* **cases** 0.9395 · 0.9483 · 1.0818 · 0.9821 · 1.0338 · 1.0958 · 0.9187
* **deaths** 0.9956 · 0.9414 · 0.9826 · 0.9410 · 1.0398 · 1.0374 · 1.0622

Every forecast block is a full Monday–Sunday week, so each block's DOW exposure sum is exactly
7.0 and **no block-length correction is needed anywhere in this round**.

### 3.5 Three-bloc decomposition — and why its measured rates are not used as forward rates

National cumulative from the repo; provincial from sources 1 and 2, each summing exactly to the
repo national total on its own date:

| date | national | Ituri (A) | North Kivu (B) | other provinces (C) |
|---|---|---|---|---|
| 2026-09-23 | 7,890 | 6,032 | 1,480 | 378 |
| 2026-10-02 | 8,442 | 6,370 | 1,657 | 415 |
| 2026-10-10 | 8,978 | 6,639 | 1,883 | 456 |
| 2026-10-11 | 9,066 | 6,695 | 1,911 | 460 |
| **2026-10-17** | **9,455** | **6,918** | **2,036** | **501** |

Weekly-equivalent incidence by block (block total × 7 ÷ the block's DOW weight sum):

| block | days | DOW sum | national | A | B | C |
|---|---|---|---|---|---|---|
| 09-24 … 10-02 | 9 | 9.0159 | 427.3 | **262.4** | **137.4** | 28.7 |
| 10-03 … 10-10 | 8 | 8.0958 | 463.4 | **232.6** | **195.4** | 35.4 |
| 10-11 … 10-17 | 7 | 7.0000 | **477.0** | **279.0** | **153.0** | **45.0** |

**The window-pair estimator has reversed sign in both large blocs in one week.**

| bloc | last round's measured rate (09-28 → 10-06 midpoints) | this round's (10-06 → 10-14 midpoints) | 3-point log-linear fit |
|---|---|---|---|
| A Ituri | **0.904 /wk (−9.6%)** | **1.199 /wk (+19.9%)** | **1.024 /wk** |
| B North Kivu | **1.367 /wk (+36.7%)** | **0.783 /wk (−21.7%)** | **1.054 /wk** |
| C other | 1.207 /wk | 1.271 /wk | **1.217 /wk** |

Source 3 shows why: on 2026-10-14 alone the split was Ituri 31 / North Kivu 28 / Haut-Uélé 5 /
Tshopo 1, i.e. North Kivu was **43%** of that day against **32%** of the week containing it. The
provincial allocation of a given week's confirmations swings by tens of percent with which zones
happened to report, and source 2's qualitative read for the same period ("newly reported cases in
Ituri have generally decreased, while transmission persists in North Kivu and Haut-Uélé") points
the *opposite* way to this round's Ituri measurement. **The only defensible reading is that A and
B are each close to flat with a large measurement error, and that C is genuinely growing.**

**Adopted bloc parameters**, shrunk hard and given the widest dispersion of any round:

| bloc | adopted g₀ | log-sd | attractor g∞ | sd | ρ | AR innovation sd | what the shrinkage rests on |
|---|---|---|---|---|---|---|---|
| A Ituri | **0.98** | 0.095 | **0.95** | 0.055 | 0.70 | 0.075 | two consecutive rounds measured opposite signs; mid-point of 0.904 and 1.199 is 1.04, the 3-point fit 1.024, source 2 says "generally decreased" — 0.98 is the modest decline those three support jointly. Attractor 0.95 from the bed scale-up (>1,800-bed target, burial teams 53 → 114), tempered upward from 0.94 by the Fataki/Drodro/Lita access loss |
| B North Kivu | **1.05** | **0.175** | **0.97** | 0.080 | 0.60 | 0.130 | measurements of +36.7% and −21.7% a week apart; the 3-point fit is +5.4%; the province is the one with the highest CFR and the new 10-19 movement restrictions. 0.175 is the widest growth parameter in the model, spanning 0.79–1.40 at 90% |
| C other six | **1.12** | 0.140 | **1.00** | 0.085 | 0.60 | 0.140 | measured 1.21–1.27/wk but on small counts (Haut-Uélé ≈ 26/wk and described by source 2 as sustaining transmission; Tshopo 73; an eighth province appearing inside the week). Shrunk to 1.12; the attractor is 1.00, not <1, because geographic spread is the one unambiguous direction in the evidence |

Anchor bloc shares are a blend of the 1-week and 2-week windows, renormalised:
**Ituri 0.555 · North Kivu 0.355 · other 0.090**, i.e. on `L0_cases` = 485.5:
**269.5 · 172.4 · 43.7** weekly.

### 3.6 Deterministic bloc path

`ln g_{X,k} = ln g_X∞ + ρ_X^k (ln g_{X,0} − ln g_X∞)`:

| bloc | +1 | +2 | +3 | +4 | deterministic level path |
|---|---|---|---|---|---|
| A Ituri | 0.9709 | 0.9646 | 0.9602 | 0.9571 | 269.5 → 261.7 → 252.4 → 242.4 → 232.0 |
| B North Kivu | 1.0172 | 0.9981 | 0.9868 | 0.9800 | 172.4 → 175.4 → 175.1 → 172.8 → 169.4 |
| C other | 1.0704 | 1.0416 | 1.0248 | 1.0148 | 43.7 → 46.8 → 48.7 → 49.9 → 50.6 |
| **national** | 0.9963 | 0.9841 | 0.9767 | 0.9718 | **485.5 → 483.7 → 476.0 → 464.9 → 451.8** |

The deterministic mechanism alone gives **−6.9% over four weeks**.

### 3.7 Backtest — and the sign reversal that explains two rounds of under-prediction

`all_forecast_backtest_2026-10-20.py` runs, over every origin O in each set, the forecast
`L(O) × ĝ(O)^(αk)` where ĝ(O) is a four-estimator reactive ensemble built from data up to O
(7d-on-7d ratio plus OLS log-linear fits of the DOW-adjusted rolling-7 over 10, 14 and 21 days),
and records `ln(actual weekly total / predicted)`.

**Pooled RMSE by growth retention α:**

| α | 0.0 | 0.2 | 0.4 | 0.6 | 0.8 | 1.0 |
|---|---|---|---|---|---|---|
| cases, ALL origins (n = 190) | **0.1919** | 0.2154 | 0.2482 | 0.2871 | 0.3300 | 0.3755 |
| cases, POST origins (n = 46) | **0.1453** | 0.2028 | 0.2661 | 0.3320 | 0.3991 | 0.4670 |
| deaths, ALL origins | **0.2089** | 0.2211 | 0.2463 | 0.2810 | 0.3221 | 0.3676 |
| deaths, POST origins | **0.1204** | 0.1774 | 0.2408 | 0.3067 | 0.3737 | 0.4414 |

**α = 0 wins at every horizon, for both metrics, on both origin sets, and by a wide margin.**
The measured growth rate carries no usable forward information; only the level does. That is the
one conclusion all three rounds agree on and it is retained unchanged.

**The residual bias at α = 0 flips sign with the origin set:**

| α = 0, implied drift per week | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases, ALL origins (2026-08-15 →) | 0.9677 | 0.9751 | 0.9693 | 0.9555 |
| cases, POST origins (2026-09-20 →) | **1.0526** | **1.0683** | **1.0564** | 1.0057 *(n = 1)* |
| deaths, ALL origins | 0.9502 | 0.9575 | 0.9532 | 0.9423 |
| deaths, POST origins | **1.0438** | **1.0542** | **1.0485** | 0.9989 *(n = 1)* |

The ALL set is dominated by the steep September decline; the POST set is dominated by the rebound
off the 09-27 trough. **Each is biased by its own phase, in opposite directions, and the forecast
window resembles neither.** Collapsing each set to a single per-week drift (geometric mean over
+1…+3, dropping the n = 1 cells) gives **0.967 (ALL)** and **1.059 (POST)**. Weighting
`w_all = 0.55 / w_post = 0.45` — the ALL set has four times the records, the POST set is four
times as relevant to the current phase — gives

&nbsp;&nbsp;&nbsp;&nbsp;`exp(0.55 × ln 0.967 + 0.45 × ln 1.059)` = **1.0074 per week**

which is the adopted `backtest_drift_per_week`. The persistence path is therefore
**485.5 → 489.1 → 492.7 → 496.4 → 500.0**. This is the single most consequential change from the
previous two rounds and it is what removes their one-sided miss.

**Blend.** `w_bloc = 0.50` (down from 0.60) on the bloc mechanism against 0.50 on the persistence
path, geometric. The bloc weight falls because the bloc decomposition — which carried the weight
last round — is precisely the component that reversed sign.

&nbsp;&nbsp;&nbsp;&nbsp;**Blended central path: 485.5 → 486.4 → 484.3 → 480.4 → 475.3** (−2.1% over four weeks).

### 3.8 Adopted current regime ĝ, Rt proxy, doubling/halving time

Seven estimators, weighted on how much of the *current* regime each sees against how robust it is:

| estimator | window | cases | deaths | weight |
|---|---|---|---|---|
| 7d-on-7d ratio | 486 vs 463 / 221 vs 233 | 1.0497 | 0.9485 | 0.10 |
| 2-week block, per week | 949 vs 870 / 454 vs 416 | 1.0444 | 1.0447 | 0.15 |
| 3-week block, per week | 1,436 vs 1,430 / 678 vs 698 | 1.0014 | 0.9904 | 0.20 |
| 4-week block, per week | 1,819 vs 2,149 / 870 vs 1,052 | 0.9592 | 0.9536 | 0.20 |
| post-peak average | w/e 08-16 → anchor, 9.0 weeks | 0.9699 | 0.9452 | 0.15 |
| log-linear regression, last 4 weekly levels | 383·487·463·486 / 192·224·233·221 | 1.0687 | 1.0472 | 0.10 |
| log-linear regression, last 6 weekly levels | | 0.9816 | 0.9731 | 0.10 |

Weighted geometric mean: **ĝ_cases = 1.0035** (+0.35%/week), **ĝ_deaths = 0.9834** (−1.66%/week).
The weights put 0.55 on the long-baseline estimators (3-week, 4-week, post-peak) and 0.45 on the
recent ones, as last round, deliberately splitting the difference between estimators whose base
straddles the mid-August peak (and so measure the decline *from* the peak) and estimators that see
only the current regime (and are noisy — the 14-day quasi-Poisson fit's Pearson dispersion is
5.19 for cases). For reference, the gap-aware quasi-Poisson fits over single windows span
0.945 (10 d) · 1.065 (14 d) · 1.018 (21 d) · 1.073 (28 d) · 1.025 (35 d) for cases — a spread
that is itself the evidence for a plateau rather than a trend.

Wallinga–Lipsitch on a gamma generation interval, mean 15.4 d, sd 9.3 d (source 12):
shape a = (15.4/9.3)² = 2.7421, rate b = a/15.4 = 0.17806, Rt = (1 + r/b)^a, r = ln ĝ / 7.

| metric | ĝ (per week) | r (per day) | **Rt proxy** | doubling / halving |
|---|---|---|---|---|
| cases | 1.0035 | +0.000499 | **1.008** | doubling **1,389 d** |
| deaths | 0.9834 | −0.002391 | **0.963** | halving **290 d** |

**Reported transmission is sitting on the replacement line.** Rt_cases is 1.008 with any
reasonable interval straddling 1; Rt_deaths 0.963. This is not an epidemic being driven down, and
it is not one taking off.

### 3.9 The reported death-to-case relationship

**Incident** provincial CFRs over 2026-10-11 … 10-17 (ECDC 10-10 vs 10-17; deaths ÷ cases of the
same block, not cumulative ratios): **Ituri 123/279 = 0.441 · North Kivu 81/153 = 0.529 · other
21/45 = 0.467**. Weighting by that block's shares (0.585 / 0.321 / 0.094) reproduces the observed
block D/C of **225/477 = 0.4717** exactly, as it must. Over the deterministic bloc path the North
Kivu share rises 0.355 → 0.375, so the composition-implied ratio drifts up by only **+0.5%** over
four weeks.

Deaths are therefore modelled as
`μ_D(k) = k_D × ψ × (0.15 μ_C(k−1) + 0.85 μ_C(k)) × (comp_k / comp_0) × exp(0.20 · ln(ĝ_D/ĝ_C) · k)`
with ψ a per-path lognormal lethality/composition factor (log-sd 0.050), `comp_k` the path's own
composition ratio, and **k_D calibrated per path to that path's own back-cast death level** so the
death forecast is anchored on the death series rather than derived purely from cases. The final
factor keeps **20%** of the deaths' own weaker measured trend (ĝ_D/ĝ_C = 0.980): only 20%, because
the reported D/C ratio has not drifted across twelve weeks, so a persistent divergence between
case and death growth would imply a falling CFR the data do not support.

Published median block D/C: **0.462 / 0.459 / 0.457 / 0.454**, against the anchor week's observed
**0.455**, the three-week **0.472** and the twelve-week range 0.455–0.573. The published path sits
just above the most recent week and just below the three-week mean — the honest middle.

---

## 4. Deliverable 3.1 — Numbers

`forecasts/all/numbers/2026-10-20_full.csv` — **16 rows** (2 metrics × 2 types × 4 horizons).

### 4.1 Construction (two-pass, 200,000 paths, seed 20261020)

1. **Level.** `L0_cases = 485.5` from four in-repo reads with stated weights —
   block total for the 7 days to the anchor **486** (0.40), DOW-adjusted rolling-7 at the anchor
   **494** (0.15, down from 0.25 because of the weekend reporting shift, §3.1), 21-day
   quasi-Poisson fitted level **491.1** (0.20), 14-day mean weekly rate **474.5** (0.25):
   0.40×486 + 0.15×494 + 0.20×491.1 + 0.25×474.5 = **485.3 → 485.5**.
   `L0_deaths = 224.0` from 221 / 221 / 226.8 / 227 under the **same** weights:
   0.40×221 + 0.15×221 + 0.20×226.8 + 0.25×227 = **223.7 → 224.0**.
   Each path draws a **shared** level-ambiguity factor `LogNormal(0, 0.080)` — shared so the two
   metrics' levels are correlated as they must be — times a metric-specific Poisson CV
   (1/√485.5 = 0.0454 for cases, 1/√224 = 0.0668 for deaths).
2. **Bloc shares.** `s_Ituri ~ N(0.555, 0.040)`, `s_other ~ N(0.090, 0.013)`, North Kivu the
   remainder, renormalised.
3. **Bloc growth.** §3.5's table, with the AR(1) memory 0.72 and the per-bloc innovation sds.
4. **Regime shocks**, per bloc, persistent from a uniformly chosen week: up with probability
   0.06 / **0.12** / 0.10 (mean +0.28, sd 0.14), down with 0.09 / 0.09 / 0.06 (mean −0.25,
   sd 0.12). The upward asymmetry on bloc B is source 10's finding that EVD resurgences are real
   and unanticipated.
5. **Blend** toward the backtest persistence path, geometric, `w_bloc = 0.50` (§3.7).
6. **Structural model error**: a **widening** random walk on the national log level, week-k step
   sd = **0.110·√k**, so the cumulative log-sd grows *linearly* in weeks (0.110 / 0.191 / 0.269 /
   0.348) rather than as √weeks — the shape source 9 implies. Symmetric in log, hence
   median-neutral.
7. **Reporting artifacts**: **13%** of blocks get a shock — half a backlog release (×1.12–1.50),
   half a reporting gap (×0.68–0.92) — with 45% of the excess borrowed back from the following
   block.
8. **Deaths** by the composition kernel of §3.9.
9. **Observation noise**: a lognormal intensity multiplier (log-sd 0.098 cases / 0.112 deaths)
   then Poisson, giving the published non-negative integers.
10. `cumulative = anchor + cumulative sum of new` **on every path**, so the joint distribution is
    internally consistent and quantiles are read off the path distribution, never added.

**The two passes, and exactly what they correct.** A 40,000-path pilot measures the uncorrected
median path and predictive width; the full pass then applies two documented scalars per horizon.

* `widen` = **0.0507 / 0.1147 / 0.1728 / 0.2150** (cases) and an additional
  `widen_d` = 0.0355 / 0.1105 / 0.1448 / 0.1840 (deaths only): extra **median-neutral** lognormal
  log-sd that brings the pilot's natural width (0.2089 / 0.2772 / 0.3496 / 0.4348 for cases) up to
  the calibration targets of §4.4. It changes spread, not centre.
* `align` = **0.9943 / 0.9901 / 0.9837 / 0.9692**: a pure multiplicative shift so that the
  published **median equals the documented central mechanism path** of §3.7. Without it the
  simulated median would sit 0.6% / 1.0% / 1.7% / 3.2% *above* that path, because the national
  level is a **sum of three right-skewed blocs** (median of a sum exceeds the sum of medians) and
  because bloc B's shock mixture is deliberately asymmetric upward. That excess is a real property
  of the construction, not an estimate of anything, so it is divided out of the centre and left in
  the upper tail where it belongs. **Both scalars are computed by the script from the pilot, not
  typed in.**

### 4.2 Published medians and the arithmetic behind them

| metric | type | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|
| cases | new | **485** | **482** | **479** | **474** |
| cases | cumulative | **10,037** | **10,529** | **11,023** | **11,517** |
| deaths | new | **224** | **221** | **219** | **215** |
| deaths | cumulative | **4,826** | **5,051** | **5,277** | **5,503** |

* **Weekly-equivalent conversion is the identity this round** (every block is a full week, DOW sum
  exactly 7.0). Against `L0_cases` = 485.5 the medians are **0.999 / 0.993 / 0.987 / 0.976**, i.e.
  **−2.4% over four weeks**, or −0.6%/week on average. Deaths against 224.0: **1.000 / 0.987 /
  0.978 / 0.960**, **−4.0%** over four weeks.
* `+1` cumulative = 9,552 + 485 = **10,037** ✓; deaths 4,602 + 224 = **4,826** ✓. **The identity
  holds at all 19 quantiles for both metrics by construction** (e.g. cases lo90 9,552 + 342 =
  9,894 ✓; hi90 9,552 + 689 = 10,241 ✓) — verified by the validator.
* Median cumulative at +4 = **11,517** against 9,552 + (485 + 482 + 479 + 474) = 11,472: the
  median of the sum exceeds the sum of medians by **+0.39%**, as it must for a right-skewed
  distribution. Deaths: 5,503 against 4,602 + 879 = 5,481, **+0.40%**.
* **Sanity check on the `+1` block with no model at all.** The 7 days to the anchor produced 486
  confirmed cases; the `+1` block is the next 7 days, with an identical day-of-week composition.
  A pure "repeat last week" counterfactual gives **486**; applying the published central weekly
  factor (486.4/485.5 = 1.0019) gives **486.9**. The published median is **485**, 0.4% below —
  i.e. the published median *is* "last week again", to within half a percent. That is the whole
  substance of the correction described in §2.4.
* **Cumulative robustness check.** A pure constant −0.6%/week decline from 485.5 gives blocks
  483 / 480 / 477 / 474 → cumulative **11,466** at +4, within **0.4%** of the published 11,517.
  The cumulative forecast is insensitive to the shape of the deceleration; only the within-window
  split moves.
* **Check against the previous round on a common date.** The 2026-10-13 round's `+3` horizon was
  2026-11-01 with median cumulative **10,340**; this round's `+2` is the same date at **10,529**
  (**+1.8%**). The upward revision is smaller than the realised +14.2% log miss at that round's
  `+1`, because about two-thirds of the miss was level (now observed) and only one-third drift.

### 4.3 Risks to the central path, named

* **Upward.** Geographic spread is the one unambiguous direction in the evidence (64 → 65 → 66
  health zones; an eighth province inside the window; bloc C growing at ≈ +12%/week adopted,
  +21% measured). North Kivu carries the highest CFR and a growth front on the Uganda axis.
* **Downward.** The North Kivu package of 2026-10-19 (§1.2 source 4), the Ituri bed and
  burial-team scale-up (53 → 114 teams), and the simple fact that the outbreak is nine weeks past
  its peak with a post-peak average of 0.970/week.
* **Ambiguous in sign.** The Ituri access loss (Fataki, Drodro, Lita) *reduces transmission
  control* and *reduces case ascertainment* at the same time; it pushes true incidence up and
  reported incidence down. It is priced as extra variance (the bloc-A log-sd of 0.095 and the
  13% two-sided reporting-shock mixture), not as a signed effect.

### 4.4 Interval width, and why it grows the way it does

Implied predictive log-sd of `new` (90% range ÷ 3.28971, on the log scale):

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases | **0.213** | **0.298** | **0.392** | **0.486** |
| deaths | **0.225** | **0.312** | **0.402** | **0.500** |

**The targets are set, not emergent**, and they rest on two things.
At **+1** the anchor is the backtest's own out-of-sample-style residual sd at α = 0 — **0.151**
(ALL origins) and **0.119** (POST) — inflated to **0.215** because those residuals are measured
*after* a fitted bias correction and within a single phase, while a real +1 forecast has neither
advantage. The realised +1 misses of the last two rounds (0.085 against a published log-sd of 0.226, then
0.142 against 0.212) sit at **0.38σ and 0.67σ**, which is the behaviour a well-calibrated band
should show — the intervals were right even while the medians were not.
From **+2** onward the targets grow **linearly in the number of weeks** (0.215 → 0.300 → 0.390 →
0.485, increments ≈ 0.090/week), because source 9 documents calibration degrading linearly rather
than as √horizon, and because the structural uncertainty here is about *which bloc drives the
curve* — a question that does not resolve by averaging. The deaths targets sit one notch wider
(0.225 → 0.495) because the death series is the noisier of the two week to week (its 7-on-7 ratio
has swung 1.167 · 1.040 · 0.949 over the last three weeks against 1.272 · 0.951 · 1.050 for cases,
on a base less than half the size).

The +4 90% interval for new cases is **[213, 1,052]** around a median of 474 — a factor of 4.9.
That is wide, and it should be: a month out, with the two largest blocs having been measured
moving in opposite directions in consecutive weeks, nothing narrower is honest.

**Cumulative intervals widen far less in relative terms** because the anchor dominates: the +4
cumulative 90% range is **10,855–12,635**, i.e. **−5.7% / +9.7%** around the median 11,517.

### 4.5 Ascertainment and intervention assumptions

**These are forecasts of *reported confirmed* counts, and ascertainment is assumed stable in
expectation over 2026-10-19 … 11-15**, with deliberately two-sided uncertainty around that.
Reasons to expect a **rise**: contact follow-up has held at 80–81% since 2026-10-04 after the
September collapse to 74.7%; the confirmation yield per isolation-day has recovered 0.0651 →
0.0757; burial teams in Ituri went from 53 to 114 and the bed target is >1,800.
Reasons to expect a **fall**: humanitarian access is restricted in three Ituri health zones with
sample transport from Fataki to Bunia explicitly delayed; some aid organisations have suspended
activities; a transit centre burned down; surveillance strengthening remains halted in five
zones; ~80% of new cases still arise outside recognised contact networks; and the Kenya index
case passed through several DRC health facilities undetected. The two are priced against each
other through the 13% two-sided reporting-shock mixture; **no net trend is imposed**. If
ascertainment did improve materially, reported counts would fall more slowly than true incidence
— which is one of the paths inside `plateau` and `reacceleration` in §5, not a separate scenario.

**Intervention effects assessed, not assumed.** *Pharmaceutical*: **none within the window**
(§1.2 source 11) — no licensed vaccine or specific treatment for Bundibugyo virus, candidates in
Phase 1 outside DRC, in-country studies in the hundreds of participants against ~490 confirmed
cases a week. *Non-pharmaceutical*: **yes, and partially inside the window.** The Ituri response
scale-up is the mechanism behind g_A∞ = 0.95. The North Kivu package of 2026-10-19 is real but
(i) announced for **one week**, (ii) of the same family Ituri already imposed in May 2026
(source 8), and (iii) separated from the *reported* curve by ~8.5 days of incubation plus ~12 days
of reporting delay, so its earliest visible effect is around **+3**. It is priced only through
g_B∞ = 0.97 and not as a separate step change. Movement restrictions also *reduce case-finding*,
which is a second reason not to treat them as an unambiguous downward force on reported counts.

---

## 5. Deliverable 3.2 — Turning points

`forecasts/all/turning_points/2026-10-20_full.csv` — **40 rows** (2 metrics × 5 events × 4 horizons).

### 5.1 Current dynamics of *new* reported counts (each metric from its own series)

* **New confirmed cases — a decline that stopped, then stepped up.** Weekly Sunday levels
  640 (peak, 08-16) → 563 → 516 → 586 → 572 → 475 → **383 (trough, 09-27)** → 487 → 463 →
  **486**. The DOW-adjusted rolling-7 bottomed at **~402 on 09-29**, reached **501 on 10-06**,
  fell back to **435 on 10-10** and has since held **484–506**, reading **494** at the anchor.
  The 7-on-7 ratio is **1.050**. The seven estimators disagree *in sign*: 7/7 1.050, 2-week
  1.044, 3-week 1.001, 4-week 0.959, post-peak 0.970, 4-point regression 1.069, 6-point
  regression 0.982. **Adopted ĝ = 1.0035/week (+0.35%), daily r = +0.000499, Rt proxy 1.008,
  doubling time 1,389 days** — which is to say, flat. Composition: Ituri ≈ 270/wk, North Kivu
  ≈ 172/wk, other provinces ≈ 44/wk and growing.
* **New confirmed deaths — the same shape, one notch lower.** Weekly Sunday levels 367 (peak,
  08-16) → 302 → 270 → 276 → 284 → 222 → **192 (trough, 09-27)** → 224 → 233 → **221**. Rolling-7
  trough ~204 (09-29), local peak **237 (10-14)**, **221** at the anchor. Estimators: 7/7 0.949,
  2-week 1.045, 3-week 0.990, 4-week 0.954, post-peak 0.945, 4-point regression 1.047, 6-point
  0.973. **Adopted ĝ = 0.9834/week (−1.66%), Rt proxy 0.963, halving 290 days.**
  The D/C ratio has not drifted across twelve weeks, so deaths are moving *with* cases rather
  than lagging a case fall.

Both current regimes are therefore "**flat**" — cases a shade above, deaths a shade below.
Turning points are assessed against that, and only against that.

### 5.2 Operationalisation — and the one change from last round

For each path and horizon k: `W_k = new_k × 7 / dowsum_k = new_k` (every block is a full week),
`c_k = ln(W_k / L₀)` the **net endpoint** change against the adopted trailing level
(cases 485.5, deaths 224.0), and `t_k = days_from_anchor / 7 = 1, 2, 3, 4`.

| regime | rule on `c_k` | reading |
|---|---|---|
| `reacceleration` | `c_k > ln 1.075` | net **up** more than 7.5% at the endpoint |
| `peak_decline` | not reaccel. and `c_k ≤ (ln ĝ − 0.090)·t_k` | net down and declining **materially faster** than now, sustained to the endpoint |
| `continued_trend` | not reaccel., not peak, and `c_k ≤ min(ln ĝ·t_k + 0.040, ln 1.075)` | the **current regime persists**, within a fixed ±4% tolerance of its own projection |
| `plateau` | everything else | above the current-regime projection but net change still ≤ +7.5% — the shallow trend has lifted without a rebound; an up-then-down path lands here |

**The change from 2026-10-13 is the `continued_trend` upper bar, and it is forced by ĝ > 1.**
Last round the plateau bar was `min((ln ĝ + 0.040)·t_k, 0)`, a construction that is well defined
only while ĝ < 1. With **ĝ_cases = 1.0035** the `min(·, 0)` cap would place the *entire current
regime* inside `plateau` and leave `continued_trend` meaning "net down" — the opposite of what the
specification says `continued_trend` means. Anchoring the bar on `ln ĝ·t_k` with a **fixed +4%
tolerance** (rather than a tolerance that scales with the horizon and would swallow the whole
near-zero region) keeps all four regimes mutually exclusive, exhaustive, and non-degenerate at
every one of the eight cells, for ĝ above or below 1. `steeper_margin_log = 0.090` is unchanged.

Thresholds, expressed directly as counts on the published `new` scale (all blocks are 7 days, so
these are directly comparable to the Numbers CSV):

| metric | | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|
| cases | `peak_decline` if new ≤ | **445.3** | **408.4** | **374.5** | **343.5** |
| cases | `continued_trend` if new ≤ | **507.1** | **508.9** | **510.6** | **512.4** |
| cases | `plateau` if new ≤ | **521.9** | **521.9** | **521.9** | **521.9** |
| cases | `reacceleration` if new > | **521.9** | **521.9** | **521.9** | **521.9** |
| deaths | `peak_decline` if new ≤ | **201.3** | **180.9** | **162.6** | **146.2** |
| deaths | `continued_trend` if new ≤ | **229.3** | **225.5** | **221.7** | **218.0** |
| deaths | `plateau` / `reacceleration` boundary | **240.8** | **240.8** | **240.8** | **240.8** |

### 5.3 Published probabilities, and how each follows from the Numbers distribution

Every probability is the **weight of Numbers paths falling in that regime** — the same 200,000
paths, classified one by one, with path weights summed. No path is classified from the median.

| metric | horizon | continued_trend | any_substantial_change | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|
| cases | +1 | 0.25 | **0.75** | 0.05 | 0.34 | **0.36** |
| cases | +2 | 0.28 | 0.72 | 0.03 | 0.29 | **0.40** |
| cases | +3 | 0.30 | 0.70 | 0.02 | 0.26 | **0.42** |
| cases | +4 | 0.31 | 0.69 | 0.01 | 0.25 | **0.43** |
| deaths | +1 | 0.23 | **0.77** | 0.08 | 0.32 | **0.37** |
| deaths | +2 | 0.27 | 0.73 | 0.08 | 0.26 | **0.39** |
| deaths | +3 | 0.28 | 0.72 | 0.08 | 0.23 | **0.41** |
| deaths | +4 | 0.29 | 0.71 | 0.08 | 0.22 | **0.41** |

*(Published values are the path fractions rounded to 2 dp, with the largest regime absorbing the
≤0.01 rounding residual so the four sum to exactly 1 and `any_substantial_change` = plateau +
peak_decline + reacceleration exactly.)*

**Worked trace for cases at +1, readable straight off the Numbers CSV.** L₀ = 485.5; the block is
a full week so `new₁ = W₁` with no conversion.

* `peak_decline` needs `c₁ ≤ (ln 1.0035 − 0.090) × 1 = −0.08651`, i.e. **new₁ ≤ 445.3**.
  The CSV has lo50 = 422 (25th pct) and lo40 = 435 (30th) and lo30 = 448 (35th), so
  F(445.3) ≈ **0.339** → published **0.34** ✓.
* `continued_trend` needs `new₁ ≤ 485.5 × exp(ln 1.0035 + 0.040) = 507.1` and not peak.
  The CSV has median = 485 (50th), hi10 = 498 (55th), hi20 = 511 (60th), so F(507.1) ≈ 0.584 and
  P ≈ 0.584 − 0.339 = **0.245** → published **0.25** ✓.
* `plateau` needs `new₁ ≤ 485.5 × 1.075 = 521.9` and above the continued bar.
  hi30 = 526 (65th), so F(521.9) ≈ 0.636 and P ≈ 0.636 − 0.584 = **0.051** → published **0.05** ✓.
* `reacceleration` = 1 − 0.636 = **0.364** → published **0.36** ✓.

`all_forecast_validate_2026-10-20.py` re-derives all **24** of these boundary probabilities from
the published Numbers quantiles by linear interpolation and requires each within 0.05 of the
published value; all 24 pass (largest gap 0.010).

### 5.4 Why the shape is what it is — and why `reacceleration` is modal

* `continued_trend` **rises** with horizon (0.25 → 0.31 cases, 0.23 → 0.29 deaths) because the
  `peak_decline` boundary is defined on the *average* rate to the endpoint: sustaining ≤ −8.6%/week
  for four consecutive weeks is much harder than for one, so paths migrate out of `peak_decline`
  (0.34 → 0.25) and into `continued_trend`.
* `plateau` for **cases** is small and falls (0.05 → 0.01). That is the correct statement, not a
  defect: with ĝ_cases = 1.0035 the current regime *is* a plateau, so the band between "the
  current regime continues" and "+7.5%" is only 507 → 522 wide at +1 and narrows in relative terms
  as the distribution widens. **When the curve is already flat, a plateau is not a change.** For
  **deaths** (ĝ = 0.9834) the same band is genuinely informative and holds steady at **0.08**,
  because for a mildly declining series "stopping, without rebounding" is a real and distinct
  outcome.
* `reacceleration` **rises** (0.36 → 0.43, 0.37 → 0.41) because it is a *fixed* level bar
  (+7.5%) against a distribution whose spread grows from log-sd 0.21 to 0.49 while its median
  falls only 2.4%, and because bloc B's upward-skewed regime shocks and the diffuse attractors
  both act late.
* Probabilities are point-in-time, not cumulative, and need not be monotone; here they happen to
  be monotone in each direction.
* **`reacceleration` is the modal regime at all eight cells, and that is the honest reading.**
  When the current regime is within 0.4%/week of flat, `continued_trend` is a narrow band in
  *level* terms — at +1 for cases it is [445, 507], a 14% range against a predictive log-sd of
  21% — so any honest wide distribution necessarily puts large mass on both sides of it. The
  published numbers say: *the curve is flat; it will most likely stay within a modest distance of
  where it is; and if it breaks, it is somewhat more likely to break upward than downward* —
  which is what a growing sixth-through-eighth-province bloc, an eighth province appearing inside
  the week, and Rt ≈ 1.01 jointly imply. The median path itself lands in `continued_trend` at all
  eight cells, and that is reported rather than smoothed away.
* **Reporting artifacts can change the regime, and they do.** The 13% reporting-shock mixture
  moves roughly 2–3 points of probability into `plateau`/`reacceleration` at +1: a backlog release
  of ×1.12–1.50 on a 486-case week is more than enough to clear the +7.5% bar on its own. With
  access restricted in three Ituri health zones and sample transport explicitly delayed, this is a
  live mechanism rather than a hypothetical one — and it cuts the other way too, which is why the
  mixture is two-sided.

---

## 6. Deliverable 3.4 — Underreporting (present-state nowcast, keyed to 2026-10-18)

`forecasts/all/underreporting/2026-10-20_full.csv` — **6 rows** (3 quantities × 2 metrics).

### 6.1 The quantity

The share of **true** cases (by symptom onset) and **true** deaths (by date of death) occurring up
to 2026-10-18 that is **never** reported as confirmed. Reports that are merely pending are *not*
underreporting — they belong to §7. There are no horizons.

### 6.2 Signals triangulated

| signal | reading (with source) | direction |
|---|---|---|
| **Transmission outside known chains** | **~80% of new cases emerge outside recognised contact networks** (Africa CDC, 2026-10-01); 15–20% previously listed as contacts (MMWR, August) | strongly down |
| **Contact-listing shortfall** | **~14 contacts per confirmed case against a target of 60**; only **~23% of estimated contacts** under follow-up (Africa CDC); 10.6 vs ≥20 in August (MMWR) | strongly down |
| **Contact follow-up coverage (of those listed)** | 87.6% (09-16) → 74.7% (09-25) → 80.4% (10-04) → **80% (10-18, ECDC)**: the September collapse was recovered and has since **held flat** | neutral this round (it was *up* last round) |
| **Access and security deterioration — NEW** | humanitarian access **restricted in Fataki, Drodro and Lita (Ituri)**; **sample transport from Fataki to Bunia delayed**; a transit centre burned down (Kigonze, 09-29); **some aid organisations suspended activities**; two response workers killed in Lubero (UN News, 2026-10-01) | **down, and new this round** |
| **Geographic spread into unworked areas — NEW** | **eighth province, Nord-Ubangi**, with **2 cases and 1 death** — a 50% CFR in a brand-new zone is the signature of detection at or after death; 64 → 65 → **66** affected health zones (ECDC, AP) | **down, and new this round** |
| **A documented missed chain — STRENGTHENED** | the Kenya index case **fell ill in the DRC and used several health facilities** without being detected; Kenya's cluster is now **8 cases including health workers**, all from that single undetected chain (ECDC, IRC) | **down** |
| **Community-death share** | **264 of 372 (71%)** of deaths reported since 2026-09-25 occurred in communities (WHO DON619), against 59% in August (MMWR) | down for *cases* (found late or not at all), **up for deaths** (the post-mortem net is working and widening) |
| **Isolation census vs confirmations** | confirmations per isolation-day recovered **0.0651 (09-27) → 0.0694 → 0.0757 (10-18)** while the census fell 953 → 917: a narrower net at a *higher* yield | mildly **up** |
| **Observed vs expected CFR** | reported CFR 4,602/9,552 = **0.4818** against a BDBV historical band of 0.30–0.50 | pins the *ratio* r_C/r_D, not the level |
| **Care-seeking / access barriers** | armed checkpoints, shifting front lines, "new hotspots emerge every week" (MSF); displacement of >24,000 in Masisi and >3,000 from Rhoe camp | down |
| **Detection capacity** | ~1,400 beds across 49 treatment centres rising to a >1,800-bed target in 54 facilities; burial teams 53 → 114 in Ituri | up — the binding constraint is finding people, not confirming them |
| **External calibration** | Dalziel 2018: 0.27–0.68 early, ≥0.83 by month ~10; this outbreak is ~5 months from declaration | anchors the level band |
| **Suspected cases never tested** | **could not be assessed** — `national_cumulative_suspected_cases` ends 2026-08-04 and `..._under_investigation` 2026-07-11 | — |
| **Serosurvey / capture–recapture / burial-registry comparison** | **could not be assessed** — none available in-repo or publicly | — |
| **Province-specific reporting rates** | **could not be assessed** — no provincial denominator of suspected cases or deaths is published. (The North Kivu governor's 1,252 vs ECDC's 1,156 confirmed deaths, §3.1 disagreement 3, is suggestive of a ~8% probable-death margin in that province but is a single unverified figure and is not used.) | — |

### 6.3 One distribution, three monotone transforms

The case reporting rate is a logit-normal, `r_C = expit(logit(0.620) + 0.610·z)` with z ~ N(0,1);
the death reporting rate is the **comonotone** transform
`r_D = expit(logit(0.620) + 0.610·z + δ)` with `δ ~ N(0.520, 0.285)` — the *same* z, so the two
are coupled, and δ carries the evidence that deaths are better ascertained than cases.
`underreporting_rate = 1 − r` and `underreporting_factor = 1/r` are monotone **decreasing**
transforms of the same draw, so medians map to medians and the interval bounds swap sides.
400,000 draws.

| metric | quantity | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| cases | reporting_rate | 0.374 | 0.520 | **0.620** | 0.711 | 0.816 |
| cases | underreporting_rate | 0.184 | 0.289 | **0.380** | 0.480 | 0.626 |
| cases | underreporting_factor | 1.23 | 1.41 | **1.61** | 1.92 | 2.67 |
| deaths | reporting_rate | 0.475 | 0.635 | **0.732** | 0.812 | 0.893 |
| deaths | underreporting_rate | 0.107 | 0.188 | **0.268** | 0.365 | 0.525 |
| deaths | underreporting_factor | 1.12 | 1.23 | **1.37** | 1.57 | 2.11 |

Transform checks: 1 − 0.816 = 0.184 ✓; 1 − 0.374 = 0.626 ✓; 1/0.816 = 1.225 → 1.23 ✓;
1/0.374 = 2.674 → 2.67 ✓; 1/0.620 = 1.613 → 1.61 ✓; deaths 1 − 0.893 = 0.107 ✓,
1 − 0.475 = 0.525 ✓, 1/0.475 = 2.105 → 2.11 ✓, 1/0.732 = 1.366 → 1.37 ✓. (The published factor
uses the unrounded percentile of r, so a check against the 3-dp rate can differ by ≤0.01 in the
last place; the validator allows exactly that tolerance and all 114 transform checks pass.)

**Internal consistency on the level.** `r_C/r_D = 0.620/0.732 = 0.847`, so the implied **true**
CFR is `0.4818 × 0.847 = 0.408` on the cumulative reported CFR, and `0.4547 × 0.847 = 0.385` on
the anchor week — both inside the BDBV historical **0.30–0.50** band. Equivalently, the medians
imply true incidence at the anchor of **486/0.620 = 784 cases/week** and **221/0.732 = 302
deaths/week**. That the case/death ascertainment gap independently reproduces a plausible BDBV
lethality is the main reason to trust the *relative* calibration even though the *absolute* level
rests on judgment.

**Movement from the prior.** Cases **0.630 → 0.620**; deaths **0.741 → 0.732**. Both move down by
about one point, and the reason is specific: last round carried one clearly positive signal
(contact follow-up recovering from 74.7% to 81%) that has since **stopped improving** (80% at
10-18), while three negative signals are new or strengthened — the Ituri access loss with delayed
sample transport, an eighth province entering with a 1-in-2 reported CFR, and the Kenya chain
growing to 8 cases from a DRC case that passed through several health facilities undetected. The
move is deliberately small: none of these is quantified, and the one quantified signal that did
move (confirmation yield per isolation-day, 0.0694 → 0.0757) moved *up*.

---

## 7. Deliverable 3.5 — Late reporting (cohort week ending 2026-10-18)

`forecasts/all/future_underreporting/2026-10-20_full.csv` — **18 rows** (9 per metric).

### 7.1 The quantity and the construction

The cohort is cases **by symptom onset** and deaths **by date of death** in **2026-10-12 …
10-18**, restricted to those that **will eventually be reported as confirmed** (so the delay CDF
integrates to 1; never-reported events live in §6). `current_week_ending` = `anchor_date` =
2026-10-18 this round, so the cohort week and the anchor week are the same seven days. Cohort days
carry ages 6 … 0 at 2026-10-18, weighted by the current trend (+0.05%/day for cases from
ĝ = 1.0035, −0.24%/day for deaths), giving a mean cohort age of **3.00 days** for both metrics.

Delay distributions are three-component gamma mixtures built from the evidence:

**Cases (onset → confirmed report), mean 12.1 days:**

| weight | mean | sd | what it is |
|---|---|---|---|
| 0.57 | **7.4 d** | 4.2 | live case-finding: onset → alert → sample → sitrep. Mean raised from 7.3 and weight cut from 0.58 because sample transport from Fataki to Bunia is explicitly delayed by insecurity and some organisations have suspended activities (source 5) |
| 0.35 | 12.3 d | 5.5 | post-mortem detection: onset → death (**9.3 d**, source 12) + ~3 d to confirm and publish. 71% of recent deaths are community deaths and ~48% of confirmed cases die, so ≈ 0.48 × 0.71 = **34%** of confirmed cases are plausibly first detected at or after death — matching the UN's "approximately one in three" |
| **0.08** | 45 d | 30 | retrospective case-finding and data reconciliation in newly affected and previously unworked zones. Raised from 0.07: an eighth province entered the count inside the cohort week and the health-zone count rose again |

**Deaths (date of death → confirmed-death report), mean 5.7 days:**

| weight | mean | sd | what it is |
|---|---|---|---|
| 0.30 | 2.0 d | 1.3 | death in a treatment centre of an already-confirmed case |
| 0.66 | **5.6 d** | 3.4 | community death requiring post-mortem confirmation (mean raised from 5.5 for the same access reason) |
| **0.04** | 35 d | 25 | retrospective reconciliation (raised from 0.03) |

The ETU/community split stays **0.30 / 0.66** on WHO DON619's **264 of 372 = 71%** community
share, which is the most recent figure available at the cutoff — no newer DON existed.

**Cross-check against the benchmark** (source 14: 50% recorded by ~6 days, 90% by ~13 days): the
case mixture reaches 50% at day **8.8** and 90% at day **20.3**; deaths at **3.8** and **10.2**.
Slower than the European reference system, which is the expected direction for a rural,
access-constrained, partly post-mortem detection system — and, this round, slightly slower than
last round's 8.7 / 19.9, which is the access deterioration showing up where it should.

**Uncertainty**: a shared lognormal factor on all component scales (log-sd 0.22), a per-component
factor (log-sd 0.12), and a Dirichlet (concentration 50) on the mixture weights. **120,000
scenarios.** On **every scenario** the identities hold **exactly** — the script records a maximum
absolute error of **2.2 × 10⁻¹⁶**, i.e. machine epsilon:

&nbsp;&nbsp;&nbsp;&nbsp;`unreported_this_week = Σ_k late_report_+k + still_unreported_+4` and
`still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j`,

because all three are computed from the same mixture survival function
`still_+k = Σ_a w_a Σ_j w_j (1 − F_j(age_a + 7k))`. Quantiles are then taken across scenarios, so
the identities hold only approximately for the **medians** — while at every quantile level
`still_unreported` is non-increasing in k and ≤ `unreported_this_week` (enforced and verified at
all 19 levels).

### 7.2 Published medians

| metric | unreported_this_week | late +1 | late +2 | late +3 | late +4 | still +1 | still +2 | still +3 | still +4 |
|---|---|---|---|---|---|---|---|---|---|
| cases | **0.896** | 0.459 | 0.271 | 0.083 | 0.024 | 0.435 | 0.160 | 0.077 | **0.050** |
| deaths | **0.628** | 0.496 | 0.084 | 0.013 | 0.006 | 0.121 | 0.036 | 0.021 | **0.015** |

Median identity check: cases 0.459 + 0.271 + 0.083 + 0.024 + 0.050 = **0.887** against 0.896
(0.9 pp apart); deaths 0.496 + 0.084 + 0.013 + 0.006 + 0.015 = **0.614** against 0.628 (1.4 pp).
Both gaps are the expected difference between medians-of-sums and sums-of-medians, and both are
far smaller than the quantile spreads.

### 7.3 Reading, and the signals that could not be assessed

* **Right-truncation is large for cases and moderate for deaths.** 89.6% of the cases with onset
  in the week just ended have not yet been confirmed; 62.8% of its deaths. The difference is
  structural, not a modelling choice: the case cohort's clock starts at *symptom onset* and must
  run through care-seeking, alerting and confirmation, whereas the death cohort's clock starts at
  *death*, by which point 30% of the events belong to already-confirmed cases and need only to be
  recorded.
* **Delay shape: fast catch-up with a persistent tail.** 45.9% of the case cohort's eventual
  reports arrive in the first following week and a further 27.1% in the second; **5.0% arrives
  after four weeks** (up from 4.4% last round — the retrospective component was raised).
  This is not a queue-limited laboratory system; it is an access-limited field system.
* **Metric difference, stated explicitly:** deaths backfill about **3.6× faster** than cases at
  +1 (still_+1 0.121 vs 0.435), and the gap persists at every quantile. It narrowed slightly from
  last round's 3.8× because the rising community-death share and the access loss slow death
  reporting too.
* **Could not be assessed:** (i) the *trend* in the delay distribution — no line list with onset
  dates exists in the repo, and the confirmation-yield series (§3.3) confounds delay with
  ascertainment; (ii) any direct onset-to-report distribution for this outbreak — the components
  are assembled from the published onset-to-death parameter, the ETU/community death split and a
  generic surveillance benchmark; (iii) whether the Saturday→Sunday shift in the anchor week
  (§3.1) is a publication-timing artifact rather than a data-flow delay — the weekly total is
  undisturbed either way, so nothing here depends on it; (iv) whether the three Ituri health zones
  with restricted access will reopen inside the window, which is the single biggest lever on the
  retrospective component; (v) whether the suspended NGO activities have already created a backlog
  that will release inside the window — no in-repo indicator exists, and this is the main reason
  the 13% reporting-shock mixture in §4.1 is retained at a two-sided 13% rather than being cut.

---

## 8. Deliverable 3.3 — Spillover

`forecasts/all/spread/2026-10-20_full.csv` — **80 rows** (9 neighbours + ANY_NEIGHBOUR × 2 events
× 4 horizons).

### 8.1 Hazard model

Importations into neighbour *i* follow an inhomogeneous Poisson process whose intensity is driven
by **the same DRC reported-incidence path used in Numbers**:

&nbsp;&nbsp;&nbsp;&nbsp;`Λ_imp,i(k) = λ_U · ξ · w_i · X_k`, where `X_k` = that path's cumulative
new confirmed DRC cases through horizon k.

* `λ_U` = confirmed-importation hazard **per reported DRC case** for Uganda, the reference
  corridor, calibrated from the repo plus one named external event. Uganda recorded new confirmed
  cases on **9 distinct report days** over the first **1,048** DRC confirmed cases (to 2026-06-21,
  Uganda's last new case) and **zero** over the following **8,504** (to the anchor 9,552). The
  early regime — no border screening, outbreak not yet characterised — is down-weighted (×0.03)
  rather than discarded. In addition, the Kenya index case **crossed the Uganda land border by
  road from Beni and was not confirmed in Uganda**: a genuine Uganda-corridor importation that
  happened not to be detected there, counted as **half** an event
  (`kenya_transit_weight = 0.5`).
  `λ_U ~ Gamma(a, rate b)` with `a = 0.5 + 0.03 × 9 + 0.5 = 1.27` and
  `b = 8,504 + 0.03 × 1,048 = 8,535.4`, mean **1.488 × 10⁻⁴ per reported DRC case**.
  It is **lower than last round's 1.595 × 10⁻⁴ (×0.933)** purely because 574 further DRC confirmed
  cases accrued with no new Uganda confirmation.
  **Sensitivity to the one judgment call**, on Uganda's +4 probability
  (`reasoning/code/all_forecast_sensitivity_2026-10-20.py`, a clean one-parameter sweep against
  the published +4 exposure distribution — median 1,965, 90% [1,303, 3,083], log-sd 0.262):
  Kenya-transit weight **0 → 0.148 · 0.25 → 0.190 · 0.5 → 0.230 · 0.75 → 0.267 · 1.0 → 0.303**
  (the 0.5 sweep value reproduces the ensemble's published **0.232** to Monte-Carlo error).
  Half an event is retained because
  the traveller's onward flight means Uganda was *transited* rather than entered as a
  destination, while Uganda is now actively contact-tracing from that case — which raises, not
  lowers, the chance that any subsequent importation is detected and confirmed there.
* `ξ ~ LogNormal(−½·0.35², 0.35)`, mean-preserving — a **shared** export-intensity factor (border
  volume, screening posture, regional alert level).
* `w_i` = corridor weight relative to Uganda = 1.0.

**Dependence assumption for ANY_NEIGHBOUR, stated and justified.** Neighbours are *conditionally
independent given* (a) the shared DRC reported-incidence path drawn from the Numbers ensemble and
(b) the shared export-intensity factor ξ. Both are genuine common drivers — one national epidemic,
one national export environment — so the marginals are **positively dependent**, and ANY is read
directly off the joint simulation (the fraction of paths on which at least one neighbour records
the event), never from a product formula. After rounding to 3 dp the published ANY is clamped into
`[max_i p_i, min(1, Σ_i p_i)]` of the published per-neighbour values so the stated bound holds on
the file exactly as written; **the clamp was not binding** (raw ANY 0.113 / 0.202 / 0.279 / 0.341).

### 8.2 Corridor weights, and how the DRC trajectory near each border enters

Each `w_i` combines (1) the share of **currently active** DRC transmission in provinces adjacent
to *i*, (2) movement-corridor intensity, and (3) the neighbour's ability to detect and officially
confirm a case. Current incidence shares (block 10-11 … 10-17): **Ituri 58.5% · North Kivu 32.1% ·
other 9.4%**.

| neighbour | adjacent DRC provinces (share of *current* incidence) | corridor | detection | `w_i` | Δ vs last round | `q_i` | imported by +4 |
|---|---|---|---|---|---|---|---|
| **Uganda** | Ituri (58.5%) **and** North Kivu (32.1%) — **90.6% of the entire active epidemic**; the Kasindi–Mpondwe axis carried the Kenya case by road from Beni | 7 PoEs, **4,357 mean daily passengers** (repo mobility README); Kamango/Busunga 1,308/d, Mutwanga/Mpondwe 1,047/d | strong, and currently heightened | **1.000** | — | 0.32 | **0.232** |
| **South Sudan** | Ituri's Aru/Aba northern tip; **Haut-Uélé (408 cumulative, ≈ 26/wk, described by UKHSA as sustaining transmission)**, including Dungu on the South Sudan border | substantial informal and displacement movement; no volume data in repo | weak | **0.265** | 0.250 → 0.265 (Haut-Uélé now the fastest-growing named province) | 0.57 | 0.074 |
| **Rwanda** | North Kivu (Goma–Rubavu, very high volume) and South Kivu (3 cases) | very high volume, but the North Kivu caseload is Beni/Butembo/Katwa, ~250–350 km north of Goma; **North Kivu restricted movement from 10-19** | strong | **0.140** | 0.150 → 0.140 (NK's share fell 42% → 32%) | 0.28 | 0.041 |
| **Central African Republic** | Bas-Uélé (13), Sud-Ubangi (2) and now **Nord-Ubangi (2) — the newly affected province, whose Wapinda health zone borders CAR** | Zongo–Bangui is a major crossing | weak | **0.115** | 0.090 → 0.115 (**the largest weight change this round**) | 0.55 | 0.034 |
| **Republic of the Congo** | Sud-Ubangi / Nord-Ubangi / Équateur river borders | river crossings; Kinshasa–Brazzaville via internal travel | moderate | **0.060** | 0.055 → 0.060 | 0.47 | 0.018 |
| **Burundi** | South Kivu (3 cases) — Uvira–Gatumba | busy crossing, negligible adjacent incidence | moderate | **0.056** | 0.058 → 0.056 | 0.45 | 0.017 |
| **Tanzania** | Lake Tanganyika ferries from South Kivu / Tanganyika | low, far from active zones | moderate | **0.035** | — | 0.34 | 0.010 |
| **Zambia** | Haut-Katanga (Kasumbalesa) — no cases | very high trade volume but ~1,500 km from the epidemic | moderate | **0.028** | — | 0.36 | 0.009 |
| **Angola** | Kongo Central / Kwango / Lualaba — no cases | far | moderate | **0.022** | — | 0.38 | 0.007 |

Each weight carries a floor of ~0.02 for long-range internal mobility (a case travelling within
DRC before crossing).

**Ordering cross-check against the published model (source 16).** Its whole-outbreak,
Ituri-calibrated importation probabilities imply relative hazards (via −ln(1−p), scaled to Uganda)
of Uganda 1.00, South Sudan 0.415, Rwanda 0.032, Burundi 0.007. The weights above preserve that
**ordering** exactly but are flatter for Rwanda and Burundi, deliberately: that model is
calibrated on **Ituri** transmission, and a third of current incidence is in **North Kivu**.

**How §4 and §5 enter each neighbour's number.** The hazard is proportional to the *same* path's
cumulative reported incidence, so the spillover block inherits the Numbers distribution exactly:
the median cumulative DRC reported cases over the four blocks are **485 / 977 / 1,471 / 1,965**,
which is the Numbers CSV's median cumulative minus the anchor (485 / 977 / 1,471 / 1,965) to the
unit. **The composition matters and it points at Uganda**: Ituri and North Kivu together are 90.6%
of current incidence and they are Uganda's two border provinces. Conversely, the `reacceleration`
mass in §5 is exactly what populates the upper tail of these probabilities — on paths where DRC
reaccelerates, cumulative exposure at +4 exceeds 3,000 and Uganda's conditional importation
probability exceeds 0.35. The **flattening of the DRC path** relative to last round raises
four-week exposure from 1,787 to **1,965 (+10%)**, which is what keeps Uganda's +4 at 0.232
despite λ_U falling 6.7%.

### 8.3 Local transmission, and what the Kenya cluster changed

Local transmission requires an importation, then `Bernoulli(q_i)`, then a full generation: the
secondary case is confirmed at `t_import + Gamma(mean 15.4 d, sd 9.3 d) + Gamma(mean 5 d, sd 3 d)`.
This is computed exactly, not by a first-event approximation:
`Λ_loc,i(k) = λ_U ξ w_i q_i Σ_j new_j · A_{j,k}`, with `A_{j,k}` the precomputed daily convolution
of the two gammas against block j's day-of-week profile (A = [[0.005, 0.124, 0.420, 0.695], …]).
This makes `local_transmission ≤ imported_case` true by construction (q_i ≤ 1, F ≤ 1) and puts
essentially zero probability inside the 7-day `+1` block for every neighbour.

**`q_i` is raised for every neighbour this round, by ~0.04–0.07 absolute.** The evidence is
direct: **one** importation into Kenya on 2026-10-06 — a country with active border screening, a
functioning alert system and an immediate WHO-supported response — produced **seven further
confirmed cases within twelve days, some among health workers**. That is the clearest available
estimate of "probability that an undetected-on-arrival importation generates at least one detected
locally-acquired case", and it is near 1 for that event. Set against Uganda's own in-repo record
(15 importations → 5 locally-acquired cases, i.e. a per-importation rate well below 1, under an
alerted system), the adopted values sit between: Uganda **0.32** (was 0.30 → 0.28), South Sudan
**0.57**, CAR **0.55**, RoC 0.47, Burundi 0.45, Zambia 0.36, Tanzania 0.34, Rwanda **0.28**
(lowest — strong system, lowest adjacent incidence), Angola 0.38. The ordering is unchanged from
last round; only the level moved.

### 8.4 Published ANY_NEIGHBOUR and the bounds

| event | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| imported_case | **0.113** | **0.202** | **0.279** | **0.341** |
| local_transmission | **0.000** | **0.006** | **0.026** | **0.058** |

Bound check at +4 for `imported_case`: `max_i p_i = 0.232` (Uganda) ≤ **0.341** ≤
`Σ_i p_i = 0.232 + 0.074 + 0.041 + 0.034 + 0.018 + 0.017 + 0.010 + 0.009 + 0.007 = 0.442` ✓.
For `local_transmission` at +4: 0.029 ≤ **0.058** ≤ 0.061 ✓ (the sum nearly equals ANY because
these probabilities are small enough that the inclusion–exclusion correction is negligible).
All 20 series are non-decreasing across +1 … +4 and `local ≤ imported` at all 40 cells —
checked by the validator on the rounded, published values.

**Movement from last round.** ANY imported at +4 **0.334 → 0.341**; Uganda **0.229 → 0.232**;
CAR **0.026 → 0.034** (the eighth province); South Sudan **0.070 → 0.074**; Rwanda
**0.043 → 0.041**. ANY local at +4 rises more, **0.051 → 0.058**, almost entirely from the `q_i`
uplift the Kenya cluster forced. The headline is nearly flat on importation and up on local
transmission — which is the right shape, since what changed is not how often cases leave the DRC
but what happens after one does.

### 8.5 Drivers I could not assess

(i) Crossing volumes for any border other than Uganda's — the repo carries PoE data only for the
seven DRC→Uganda points, so the other eight corridors are weighted on geography and qualitative
reporting alone. (ii) Current screening coverage or alert-system performance in any neighbour —
no in-repo indicator, and the Uganda dashboard has been static since 2026-07-28. (iii) The 2026
displacement picture — the repo's IDP matrices predate this outbreak, even though UN News reports
>24,000 newly displaced in Masisi and a 19,000-person camp abandoned in Ituri inside the last
month; displacement is the driver most likely to make these numbers too low. (iv) Whether the new
North Kivu entry ban from Ituri **redirects** movement toward informal routes, including
cross-border ones — plausible, unmeasurable here, and it cuts against the small downward revision
to Rwanda. (v) Whether the Kenya cluster generates onward exportation to a DRC neighbour (Uganda
in particular, which the index case transited) — Kenya's tracing is ongoing at the cutoff; this is
**not** modelled as a separate pulse, which if anything makes Uganda's +1 and +2 probabilities
conservative.

---

## 9. Cross-deliverable coherence

Every number in this section is re-derived from the **published CSVs** by
`reasoning/code/all_forecast_trace_2026-10-20.py`.

### 9.1 Numbers ↔ turning points

The regime probabilities are **not** a separate model. The same 200,000 paths that produce the
Numbers quantiles are classified one by one by §5.2's rule and the path weights summed; the
median path is never used as a proxy. The validator closes the loop in the other direction:
reading the four regime boundaries off the **published Numbers quantiles** by linear
interpolation reproduces all 24 boundary probabilities within **0.010** (tolerance 0.05) —

| | cases +1 | cases +2 | cases +3 | cases +4 | deaths +1 | deaths +2 | deaths +3 | deaths +4 |
|---|---|---|---|---|---|---|---|---|
| peak_decline, re-derived / published | .339 / .34 | .287 / .29 | .264 / .26 | .253 / .25 | .319 / .32 | .261 / .26 | .230 / .23 | .217 / .22 |
| continued_trend | .245 / .25 | .285 / .28 | .301 / .30 | .310 / .31 | .225 / .23 | .264 / .27 | .282 / .28 | .294 / .29 |
| plateau | .051 / .05 | .035 / .03 | .023 / .02 | .015 / .01 | .090 / .08 | .084 / .08 | .083 / .08 | .078 / .08 |
| reacceleration | .364 / .36 | .393 / .40 | .412 / .42 | .422 / .43 | .366 / .37 | .391 / .39 | .405 / .41 | .411 / .41 |

The two deliverables therefore tell exactly one story: a flat median with wide, slightly
upward-skewed bands produces a narrow `continued_trend` bucket and large `reacceleration` and
`peak_decline` tails. If the Numbers medians had been set by the old declining-drift assumption,
`peak_decline` would have been ~0.40 at +1 instead of 0.34 and `reacceleration` ~0.28 instead of
0.36 — the §2.4 correction propagates into the turning points automatically and visibly.

### 9.2 Numbers ↔ underreporting

**The Numbers CSV forecasts *reported confirmed* counts, so ascertainment enters it only through
*changes* in reporting over the window — and §4.5 assumes it is stable in expectation**, with
two-sided uncertainty priced through the 13% reporting-shock mixture rather than a signed trend.
§6's level therefore does **not** scale the Numbers medians; it describes the gap between those
medians and the truth at the anchor, and the two are consistent because the gap is assumed to
persist unchanged over four weeks.

The consistency that *is* binding is the death-to-case relationship under **different**
ascertainment for the two metrics. §6 gives `r_C = 0.620` and `r_D = 0.732`, i.e. deaths are
ascertained 1.18× better than cases. Applying that to the published Numbers:

* anchor week: reported 486 cases / 221 deaths → true ≈ **784 cases/week** and **302
  deaths/week**, implied true CFR **0.385**;
* on the cumulative reported CFR 4,602/9,552 = 0.4818 → implied true CFR **0.408**;
* across the coupled ensemble the implied true CFR's 5th/50th/95th percentiles stay inside the
  BDBV historical **0.30–0.50** band.

The published median block D/C of **0.462 → 0.454** (§3.9) is a *reported* ratio and must stay
near the recently observed reported ratio (0.455 anchor week, 0.472 over three weeks), which it
does. It must **not** be confused with the true CFR, which the ascertainment gap puts ~15% lower.
Both statements hold simultaneously, and that is the check.

### 9.3 Late reporting ↔ underreporting

The two **partition** the missing reports: §6 covers reports that never arrive, §7 the delay among
reports that do. The implied share of the cohort's **true** events reported by `+k` is
`reporting_rate × (1 − still_unreported_+k)`, assuming the cohort's ascertainment matches §6:

| metric | at week end | +1 | +2 | +3 | +4 | asymptote (= reporting_rate) |
|---|---|---|---|---|---|---|
| cases | 0.064 | **0.350** | 0.521 | 0.572 | 0.589 | 0.620 |
| deaths | 0.272 | **0.643** | 0.706 | 0.717 | 0.721 | 0.732 |

Read as a sentence: of the true cases with onset in 2026-10-12 … 10-18, about **6%** are confirmed
by the week's end, **35%** within one further week, **57%** within three, and the series converges
to **62%** — the remaining 38% never being confirmed at all. For deaths the curve is far steeper
and far higher: **27%** by the week's end, **64%** within one week, converging to **73%**. Both are
plausible for a rural, access-constrained system in which roughly one in three confirmed cases is
first detected at or after death and 71% of deaths occur in the community: the death clock starts
late but runs fast, the case clock starts early but runs slowly and loses a large fraction
permanently. Neither curve can exceed its own reporting rate, and neither does.

### 9.4 Late reporting ↔ numbers

Late reports arriving inside a horizon week are part of the reported count in that week, so the
two deliverables must assume the same backlog behaviour. They do, in the following specific sense:
**§4 assumes a stationary delay distribution** — each published week's reported count is the sum of
contributions from several onset cohorts, drawn from the same mixture §7 describes — and therefore
contains **no net backlog release or accumulation in expectation**. The only backlog dynamics in
§4 are the 13% two-sided reporting-shock mixture (a ×1.12–1.50 release or a ×0.68–0.92 gap, 45%
borrowed back from the following block), which is mean-neutral by construction.

Two consequences, both checked:

* **A flat reported curve under a stationary delay implies a flat true curve**, so §7's
  truncation figures (89.6% of the week's case cohort still unconfirmed) do **not** mean the
  published 486 understates the week. It means the 486 confirmations reported in that week belong
  mostly to *earlier* onset cohorts — which is exactly why the model forecasts the reported series
  directly rather than reconstructing onsets.
* **Reading the recent dip in light of §7.** The 09-27 trough of 383 was followed by 487 — a 27%
  rebound. Under this round's delay mixture (45.9% of a cohort reported in the first following
  week, 27.1% in the second), a one-week disruption to case-finding of the size implied by the
  September contact-follow-up collapse (87.6% → 74.7%) produces exactly that shape: a depressed
  week followed by an inflated one as the deferred confirmations land. That reading is why §3.3
  concludes the current level is **genuinely ≈ 486** rather than an inflated rebound, and why §4's
  `L0` is anchored on the block total rather than on any single week's deviation.

### 9.5 Spillover ↔ the rest

* **Same anchor, same paths.** §8's hazard uses the *identical* 200,000 reported-incidence paths
  that produce §4 and §5. The median cumulative exposure it integrates — **485 / 977 / 1,471 /
  1,965** — equals the published Numbers median cumulative minus the anchor to the unit.
* **The DRC trajectory near each border enters through two channels.** Level: Uganda's weight is
  1.000 because Ituri and North Kivu together are **90.6%** of current incidence and are its two
  border provinces; South Sudan's rises to 0.265 because Haut-Uélé — its border province — is the
  fastest-growing named province in §3.5's bloc C; Rwanda's falls to 0.140 because North Kivu's
  share of incidence fell from 42% to 32%; CAR's rises to 0.115 because the eighth province
  appeared on its border inside the anchor week. Shape: §5's `reacceleration` mass is literally the
  upper tail of §8's exposure distribution — the same paths, counted twice for different purposes.
* **The flattening of §4 is what holds the spillover numbers up.** λ_U fell 6.7% this round
  (574 more DRC cases, no new Uganda confirmation), but four-week exposure rose 10% (1,787 →
  1,965) because the central path no longer declines. The two nearly cancel, and Uganda's +4
  importation probability moves only 0.229 → 0.232. Had this round kept last round's declining
  path, the same λ_U would have produced ≈ 0.21.
* **Underreporting enters §8 only as a caveat, deliberately.** The hazard is calibrated *per
  reported DRC case* and applied to *reported* DRC cases, so the ascertainment level cancels to
  first order. It does not cancel for the *neighbour's* detection — which is what `q_i` and the
  "officially confirmed" requirement in the event definition carry, and which the Kenya cluster
  (8 confirmed from one import) is the direct evidence for.

---

## 10. Self-check summary

| check | result |
|---|---|
| **Numbers** — 16 rows, header exact | ✓ |
| interval ordering at all 19 levels, all 16 rows; non-negative integers | ✓ |
| `+1` cumulative = anchor + `+1` new at **every** quantile, both metrics | ✓ (9,552 + 342…689; 4,602 + 154…323) |
| cumulative ≥ anchor and non-decreasing across horizons at every quantile | ✓ |
| **Turning points** — 40 rows, header exact, probabilities to 2 dp | ✓ |
| `continued_trend + any_substantial_change = 1` at all 8 cells | ✓ (exact) |
| `any_substantial_change = plateau + peak_decline + reacceleration` | ✓ (exact) |
| regimes defined on *new* cases / *new* deaths, each from its own series | ✓ |
| probabilities re-derivable from the published Numbers quantiles | ✓ (24/24 within 0.010) |
| **Spillover** — 80 rows, header exact, probabilities to 3 dp | ✓ |
| non-decreasing across +1…+4 (all 20 series); `local ≤ imported` (all 40 cells) | ✓ |
| `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` at all 8 ANY cells | ✓ |
| neighbour set = the 9 land-border neighbours + ANY_NEIGHBOUR | ✓ |
| **Underreporting** — 6 rows, header exact, no horizon columns | ✓ |
| `underreporting_rate` = 1 − `reporting_rate` with bounds swapped (19 levels × 2 metrics) | ✓ |
| `underreporting_factor` = 1 / `reporting_rate` with bounds swapped | ✓ (≤0.01 rounding tolerance) |
| `reporting_rate ∈ (0,1]`; all three orderings ascending | ✓ |
| **Late reporting** — 18 rows, header exact, fractions to 3 dp in [0,1] | ✓ |
| scenario identities exact on every scenario | ✓ (max abs error 2.2 × 10⁻¹⁶) |
| `still_unreported` non-increasing in k and ≤ `unreported_this_week` at every quantile | ✓ |
| median identity approximate as specified | ✓ (gaps 0.009 / 0.014) |
| **Shared frame** `forecast_date` / `anchor_date` / `days_from_anchor` / `horizon_date` identical across all CSVs that carry them | ✓ |
| `horizon_week_ending` = `horizon_date` at every +k; `current_week_ending` = 2026-10-18 | ✓ |
| every current-outbreak figure traces to an in-repo file | ✓ (§1.1) |
| every web input cited with URL and date | ✓ (§1.2) |
| **Validator total** | **1,046 assertions, 1,046 passed, 0 failed** |

### What a reader should take away

The outbreak's reported confirmed curve is **flat at about 486 cases and 221 deaths a week**, has
been for a month, and this forecast says it stays roughly there for four more — **474 cases and
215 deaths** at 2026-11-15, cumulative **11,517 / 5,503**, with a 90% interval on the four-week
case total running from 10,855 to 12,635. The epidemic is not being driven down (Rt proxy 1.01
on cases, 0.96 on deaths) and it is not taking off; what it *is* doing is spreading geographically
— an eighth province inside the anchor week, 66 affected health zones, and the one bloc growing
unambiguously is the small-province bloc. Roughly **38% of true cases and 27% of true deaths are
never confirmed**, and of those that will be, **90% of the latest week's cases and 63% of its
deaths had not yet been reported** when the week closed. The chance that at least one DRC land
neighbour confirms a Bundibugyo case by 2026-11-15 is **0.34**, four-fifths of it Uganda; the
chance that one of them records locally-acquired transmission is **0.058**, up by a seventh on
last round because Kenya has just shown what a single undetected importation can do.
