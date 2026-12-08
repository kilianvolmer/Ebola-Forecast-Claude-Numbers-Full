# Underreporting (ascertainment) nowcast — 2026 Bundibugyo Ebola outbreak, DR Congo

**forecast_date 2026-12-08 · information cutoff 2026-12-08T01:00Z · country DRC · anchor_date 2026-12-05**

**Output:** `forecasts/underreporting/2026-12-08_full.csv` — 6 rows (2 metrics × 3 quantities), no
horizon columns. This is a **present-state nowcast** of the share of true cases/deaths that is
**never** reported as confirmed. It is *not* a four-week forecast of counts, and it is *not* the
reporting-delay (backfill) object, which is the separate late-reporting task: reports still in
transit count as **reported** here.

| metric | quantity | median | 50% | 90% |
|---|---|---|---|---|
| cases | reporting_rate | **0.547** | 0.487 – 0.609 | 0.407 – 0.707 |
| cases | underreporting_rate | **0.453** | 0.391 – 0.513 | 0.293 – 0.593 |
| cases | underreporting_factor | **1.83×** | 1.64 – 2.05 | 1.41 – 2.46 |
| deaths | reporting_rate | **0.716** | 0.648 – 0.779 | 0.542 – 0.854 |
| deaths | underreporting_rate | **0.284** | 0.221 – 0.352 | 0.146 – 0.458 |
| deaths | underreporting_factor | **1.40×** | 1.28 – 1.54 | 1.17 – 1.85 |

Implied for context (not published as counts): true symptomatic cases to 2026-12-05
≈ **23 334** (90% 18 047 – 31 329), i.e. ~10 576 never reported; true deaths ≈ **8 839**
(90% 7 412 – 11 688), i.e. ~2 507 never reported; implied true crude CFR **0.379** against the
reported **0.4963**.

**The headline of this run is that the oldest unresolved item in this build was closed from a
primary document, and that for the first time in five weeks the ledger itself moved the estimate.**
(i) **Uncertainty #5 is closed.** For three runs the build carried a search-snippet attribution to
an August WHO AFRO situation report — 171 of 302 weekly confirmed deaths (56.6%) in the community,
*below* the 0.62 this build was applying to the first 2606 deaths — which it could not verify and
therefore could not act on. The PDF was retrieved and decoded this run. The sentence is verbatim,
its definition matches, and its 7-day death denominator **cross-walks exactly** to the ledger
(D(2026-08-23) − D(2026-08-16) = **302**). `s` is rebuilt: the late-August level is now measured
**twice**, and the AFRO window becomes its own measured segment. `s` falls 0.63837 → **0.62506**.
(ii) **The alert pipeline has its first re-measurement in 106 days** (WHO EPI-WIN, 2026-11-12, data
to 2026-11-10) and it points **up** — alerts investigated ~80% in September → ~100%. `q` and D5's
leg B each rise by a capped +0.005. (iii) **The ledger moved.** p_obs broke a seven-week plateau,
0.5019 → **0.5064**, the seven-reading expanding-window span tripled, and the M7 streams **diverged**
(cases/day −1.1%, deaths/day +14.0%). (iv) **X1's tenth vintage sits one day behind the anchor**
(five last run) and its multiplier **rose** 2.0508 → **2.1184×**.

**Net: the case reporting rate falls 0.553 → 0.547 and the death reporting rate rises
0.711 → 0.716 — the two metrics moved in opposite directions, for entirely different reasons, and
both 90% intervals narrowed.**

---

## 1. Sources

### 1.1 In-repository — the only source of current-outbreak case and death figures

| File | Used for |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | The DRC daily series. **Every case and death figure in this document is read from it.** 197 rows, 2026-05-14 → **2026-12-05** |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance: the authoritative GitHub-mirror frontier per indicator, `insp_fallback` / `insp_gap_fallbacks` (SitRep-grid scrapes), `github_parser_conflicts`, `parser_preferred_dates` |
| `data/processed/outdated_INSP_reports.csv` | The superseded-SitRep ledger (unchanged this run) |
| `scripts/underreporting_cfr_deconv_2026-09-15.py` | The **vetted** delay-adjusted-CFR estimator and loader, imported **unmodified** (read only); only its three date constants are overridden |
| `forecasts/underreporting/2026-12-01_full.csv`, `reasoning/2026-12-01_underreporting-full.md` | The prior round, used as a prior and scored in §3. (No `prior_forecasts/` mount exists this round; the in-repo prior round serves that role) |
| `data/processed/uganda/` | Checked; Uganda's outbreak was declared over on 2026-07-28 and contributes nothing to a DRC-only ascertainment nowcast. Recorded as a non-use |

### 1.2 Data-quality findings this run

**(a) A fourth consecutive zero-day frontier gap.** All four live indicators run to **2026-12-05**
(C 12 758 / D 6 332 / R 3 596 / I 1 019), three days dark at `forecast_date`. The anchor row is
**mirror-carried**: the frontier gap is **0 days** for a fourth week. There is **no SitRep-grid
scrape row anywhere at or beyond the frontier** — the newest scrape row in the metadata is still
2026-10-23 — and the standing `insp_fallback` entry (2026-12-05, SitRep **n.205**,
`https://insp.cd/sitrep-n205-mve-bdbv-05-12-2026/`) carries an **empty `values` dict**, because the
three columns it was asked for are the long-dark suspected columns. No scrape value enters this
run's series at all.

**(b) Eighth consecutive clean retrospective validation.** The 2026-12-01 run's anchor row
(2026-11-29) still reads **12 366 / 6 082 / 3 421 / 1 194 — identical in all four columns**. Every
intervening day (11-30 … 12-05) is mirror-carried, and 2026-10-31, 2026-11-07, 2026-11-14,
2026-11-20 and 2026-11-21 are unchanged. **No value anywhere in the series was revised**, and the
three cumulative columns have **zero backward steps**.

**(c) The 314-death harmonisation episode has not repeated for 29 days.** The 2026-10-30 cell still
reads **5058**, `github_parser_conflicts` still logs `mirror 5058 vs scrape 5372 -> github_retained`,
and 5372 − 5058 = **314**. No new mirror-vs-scrape conflict of any kind since 2026-11-06.

**(d) The isolation census stayed drained — and fell smoothly.** The census reads
**1194, 1197, 1244, 1194, 1117, 1074, 1019** over 2026-11-29 … 12-05, i.e. **54% below** its
2026-11-21 peak of 2208, with the funnel ratio (census ÷ 7-day confirmation rate) at **16.21 d**
against 34.73 d at the peak and 17.41 d at last run's anchor. **No single-day step in the last six
days exceeds 100.** This is the discriminating observation against last run's stated caveat: an
administrative re-definition produces a step and then a flat level, not a continued smooth decline.

**(e) The ledger's CFR moved, and the two incidence streams diverged.** Crude CFR
6332/12 758 = **0.49632** against 0.49183 last run. 7-day incremental CFR **0.6273** (0.5208 last
run); 14-day 0.5571, 21-day 0.5528, 28-day 0.5490 — *all four* above last run's readings.
Cases/day **62.9** (68.6 last run, −8.3%); deaths/day **39.4** (35.7, +10.4%). §4.5 runs the M7
test on this.

**(f) 2026-11-02 still carries no row at all** and is interpolated onto the daily grid by the
vetted loader, as are eight earlier dates (2026-05-15/16, 06-12, 06-26, 06-28, 07-16, 07-28, 07-29).

**(g) Three independent external sources each match a DIFFERENT ledger row exactly — the best
corroboration week in the series.** ECDC's update of **2026-12-03** states DRC **12 484** confirmed
cases, **6 162** deaths, **1 244** hospitalised in isolation and **3 474** recovered, data "up until
1 December" — **all four columns of the repository's 2026-12-01 row**, and its eight-province case
and death splits sum to **12 484** and **6 162** exactly. WHO **DON632** (published 2026-12-04)
states **12 550 / 6 209 / 3 512 / 1 194** as of 2026-12-02 — **all four columns of the repository's
2026-12-02 row**, the first time a WHO primary document has matched on all four, with its own
eight-province splits summing to **12 550** and **6 209** exactly. epiforecasts' stated denominator
at its **2026-12-04** cut-off, **12 668**, is the repository's 2026-12-04 row, **one day** behind
the anchor. **No external count enters any arithmetic.**

**(h) The left-hand side of the funnel is still dark.** `national_cumulative_suspected_cases`
(last 2026-08-05, **122 days**), `national_cumulative_suspected_deaths` (2026-07-11, **147 days**),
`national_suspected_cases_under_investigation` (2026-08-05, **122 days**). The "suspected cases
never tested" signal therefore **cannot be assessed directly from the ledger**.

### 1.3 What the ledger says about itself, at the anchor

| Indicator | Value (2026-12-05) | Prior run (anchor 2026-11-29) |
|---|---|---|
| anchor confirmed cases / deaths | **12 758 / 6 332** | 12 366 / 6 082 |
| crude CFR | 6332 / 12 758 = **0.49632** | 0.49183 |
| outcome-resolved share (D+R)/C | (6332 + 3596)/12 758 = **0.77818** | 0.76853 |
| deaths / resolved outcomes D/(D+R) | 6332 / 9928 = **0.63779** | 0.64001 |
| suspect-isolation census | **1 019** (1074–1244 over 7 d) | 1 194 |
| funnel ratio (census ÷ 7-day confirmation rate) | **16.21 d** | 17.41 d |
| 7-day rates | **62.9 cases/day, 39.4 deaths/day** | 68.6 / 35.7 |
| incremental CFR, last 7 / 14 / 21 / 28 d | **0.6273 / 0.5571 / 0.5528 / 0.5490** | 0.5208 / 0.5236 / 0.5291 / 0.5213 |

### 1.4 Method sources (web — methods only)

| # | Source | Used for |
|---|---|---|
| M1 | Nishiura H., Klinkenberg D., Roberts M., Heesterbeek J.A.P. 2009, *PLoS ONE* 4(8):e6852, delay-adjusted CFR in the Epiverse-TRACE `cfr` form — <https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html> | `u_t = Σ_i Σ_j c_{i−j} f_j / Σ_i c_i`; cCFR = (D_t/C_t)/u_t |
| M2 | Russell T.W., Golding N., Hellewell J., et al. 2020, *BMC Medicine* 18:332 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC7577796/> | "the ratio of this baseline CFR to our estimate of the dCFR for a given country can be used to derive a crude estimate of the proportion of symptomatic cases that go unreported". Their form fixes ρ_d = 1; generalised here to **ρ_c = ρ_d · p_bench / p_obs** |
| M4 | The M2 identity per 4-week window, recombined | ρ_c,w = clip(ρ_d·p_bench/p_obs,w ≤ 1); ρ_c = Σ_w ΔC_w / Σ_w (ΔC_w/ρ_c,w) — the true-case-weighted (harmonic) mean |
| M5 | Gibbons C.L., Mangen M.-J.J., Plass D., Havelaar A.H., et al. 2014, *BMC Public Health* 14:147 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC4015559/> | The surveillance pyramid: **under-ascertainment** × **underreporting**; and "MF = 100/(percentage reported or ascertained or estimated)", which is literally the CSV's `underreporting_factor` |
| M6 | Lipsitch M., Donnelly C.A., Fraser C., et al. 2015, *PLOS NTD* 9(7):e0003846 — <https://journals.plos.org/plosntds/article?id=10.1371%2Fjournal.pntd.0003846> | "The CFR will typically be higher among detected cases than among the entire population of cases" — why the CFR excess measures missing mild cases |
| M7 | Nyenswah T.G., et al., *MMWR* 2014;63(46):1072–6 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC5779509/> | The multi-stream test of whether an observed change is real or an ascertainment artefact (§4.5) |
| M3 | Jarvis C.I., et al. 2022, *PLOS Comput Biol* 18(5):e1008800 | Cited as a method that **cannot** be applied: it needs case-investigation records naming infectors, which the repository does not hold |
| B1 | WHO Ebola Response Team, *NEJM* 2014;371:1481–95 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC4235004/> | Delay pmfs: onset→hospitalisation 5.0 ± 4.7 d; hospitalisation→**death 4.2 ± 6.4 d**; hospitalisation→**discharge 11.8 ± 6.1 d** |

### 1.5 Benchmark sources (web — historical outbreaks and CFR/serosurvey benchmarks)

Unchanged from the 2026-12-01 run. A targeted search on **2026-12-08** again found **no new BDBV
CFR study, no serosurvey and no capture–recapture analysis** for this outbreak. Reproduced because
each is load-bearing somewhere below.

| # | Source | Verified content |
|---|---|---|
| B3g | de Padua B., Akhmetzhanov A.R., *Emerg Infect Dis* 2026;**32(10)** — <https://wwwnc.cdc.gov/eid/article/32/10/26-1175_article> (fetched 2026-09-29) | The only **ascertainment-adjusted** BDBV CFR: **31.4% (95% CrI 21.8–42.8)** pre-intervention, **25.1%** post; ~**15%** of cases under-ascertained; a serosurvey cross-check implying a reporting rate of **0.79** |
| B3a | Wamala J.F. et al., *Emerg Infect Dis* 2010;16(7) — <https://wwwnc.cdc.gov/eid/article/16/7/09-1525_article> | Uganda 2007 BDBV: **39 of 116 confirmed-and-probable died (CFR 34%)** |
| B3b | MacNeil A. et al., *Emerg Infect Dis* 2010;16(12) — <https://wwwnc.cdc.gov/eid/article/16/12/10-0627_article> | "Of the 43 cases confirmed from acute-phase samples, **17 deaths occurred, for a proportion of 40%**" |
| B3c | Kratz T. et al., *PLOS One* 2015 (2012 Isiro, DRC BDBV) — <https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0129333> | **34 fatalities (CFR 54.8%)**; "**CFR of ETC cases (all confirmed) was 50.0%**" |
| B3d | Izudi J., Bajunirwe F., *J Infect Public Health* 2024;17(1):25–34 | Species-specific pooled CFR: **Bundibugyo 32.8% (25.8–40.2)** |
| B3e | Nyakarahuka L. et al., *BMC Infect Dis* 2016;16:708 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC5124280/> | "*Bundibugyo ebolavirus* was the least severe" at **34%** |
| B3f | Paasi G., Okware S., Olupot-Olupot P. 2025, *J Epidemiol Glob Health* 15(1):130 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12605935/> | Pooled Uganda CFR 45.4%; by species **Bundibugyo 24.8%**; each day from first case report to specimen collection raises CFR, **≈ +3.8 pp/day** |
| B2 | CEPI, *Bundibugyo Virus — What it is and what it is not* — <https://cepi.net/bundibugyo-virus-what-it-and-what-it-not> | "case fatality rates of **between 30 percent and 50 percent**" |
| B4 | WHO, 2018–2020 North Kivu–Ituri final tally — <https://www.who.int/emergencies/situations/Ebola-2019-drc-> | "3481 cases (3323 confirmed, 158 probable) … 2299 people died" → confirmed share of known deaths ≥ (2299−158)/2299 = **0.931** |
| B5 | Medley A.M., et al., *MMWR* 2020;69:14–19 — <https://www.cdc.gov/mmwr/volumes/69/wr/mm6901a4.htm> | DRC's *probable* class includes "Suspected case in a person who is **dead** and has an epidemiologic link to Ebola" — unswabbed community deaths are excluded from the confirmed column **by construction** |
| B6 | Dalziel B.D., Lau M.S.Y., Tiffany A., et al., *PLoS NTD* 2018;12(1):e0006161 — <https://journals.plos.org/plosntds/article?id=10.1371%2Fjournal.pntd.0006161> | District reporting rates **0.27–0.68** in Oct 2014, rising to ≥ **0.83** by 30 Mar 2015 |
| B8b | Polonsky J. et al., *Emerg Infect Dis* 2021;27(12) — <https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article> | DRC 2018–2020 unilist capture–recapture: contact tracing found **99%** of case-patients with any contacts but only **48%** of those whose contacts became infected |
| B9 | Gayedyu-Dennis D. et al. (PREVAIL), *J Infect Dis* 2022 | Unrecognised symptomatic EVD equal to **6%** of a followed household-contact cohort |
| B10 | WHO DON 2019-05-16 | "approximately two thirds (68%)" of listed DRC EVD deaths occurred outside ETCs |
| B12 | Worden L. et al., *PLOS NTD* 2019;13(8):e0007512 | DRC-specific: reported proportion of all known cases "from a low of **68%** to a high of **96%**" |
| B13 | Warsame A. et al., *BMC Medicine* 2023;21:484 | Oral-swab collection **93.6%** complete for community deaths; only 61% of SDBs fully successful; insecurity raises the odds of an unsuccessful burial **1.73× (1.47–2.03)** |
| B14 | Dean N.E., Halloran M.E., Yang Y., Longini I.M., *Clin Infect Dis* 2016 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC4845791/> | Roughly **one quarter of Ebola infections are asymptomatic** |
| B15 | Bower H., Glynn J.R., *Scientific Data* 2017 — <https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5283061/> | **Seroprevalence in contacts with no reported symptoms 3.3% (95% CI 2.4–4.4)** |

B14/B15 serve one narrow purpose: to bound how far an external estimate whose denominator is
*infections* can be read as an estimate of this task's denominator, *symptomatic cases* (§4.7).
They bracket the asymptomatic share between ~3% and ~25%, are too heterogeneous to support a point
adjustment, and the mismatch is carried as uncertainty #10.

### 1.6 This outbreak's surveillance indicators, external ascertainment estimates and context (web)

| # | Source | Verified content used |
|---|---|---|
| **X22** | **WHO AFRO, *Bundibugyo virus disease outbreak — Weekly External Situation Report 15, Data as of 23 August 2026*** — <https://www.afro.who.int/sites/default/files/2026-08/Wk_Ext_SitRep_1523082026_0.pdf> (**retrieved and decoded 2026-12-08**) | ***NEW, PRIMARY, AND THE LARGEST SINGLE CHANGE THIS RUN.*** Verbatim: "**Mortality remains high, with 302 confirmed deaths reported during the last seven days, including 171 (56.6%) in the community and 131 (43.4%) in BVD treatment facilities. The persistently high proportion of community deaths (defined as both deaths at home and at non-BVD health facilities) highlights continued challenges with early detection, referral and timely access to treatment**". Also, from its "Key Figures at a Glance": **22 015** contacts under follow-up, **1 215** cases recovered, **846** active cases in isolation, **1 308** bed capacity at **64.7%** occupancy, **22** testing laboratories, 57 health zones affected / 47 with active transmission. This is the document that was attributed only through a search snippet on 2026-11-24 and carried as **uncertainty #5** for three runs. Its 7-day death denominator **cross-walks exactly** to the ledger: D(2026-08-23) − D(2026-08-16) = **302** |
| **X23** | **WHO EPI-WIN webinar, *Bundibugyo virus disease — Democratic Republic of the Congo*, 12 November 2026, data as of 10 November 2026** — <https://cdn.who.int/media/docs/default-source/crs-crr/epi-win-bvd-epi-update-12-nov.pdf> (**retrieved and decoded 2026-12-08**) | ***NEW, PRIMARY.*** Slide "Trends in surveillance activities": "**% of alerts investigated has risen from ~80% in September to ~100% in recent weeks**"; "**% of validated alerts that are detected as deaths has decreased to ~5% in epi week 45**"; "**Contact follow up rates between 80% to 85%**"; "**Test positivity among all new samples has decreased to 12% in epi week 45**". Slide "Trends in community deaths" (last 7 reporting days, 2026-11-04 … 11-10, source: COUSP situation report): "**% of all deaths that are community deaths stable at ~65%**"; "**% new confirmed cases classified as community deaths stable ~30%**". Health-zone classification as of 2026-11-09: **51 active / 6 under control / 10 sustained control / 67 total**. This is the **first re-measurement of the alert pipeline since S1 (2026-08-21), 106 days** |
| **X21** | **WHO, Disease Outbreak News, *2026-DON632*, published 2026-12-04, data as of 2026-12-02** — <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON632> (fetched 2026-12-08) | **NEW.** "cumulative confirmed cases had reached **12 550**, including **6209** confirmed deaths and **3512** recoveries. The crude case fatality ratio was **49.5%**. A total of **1194** patients are in isolation or treatment centres." 69 of 178 health zones, eight provinces; one new zone (Kiribizi, Nord Kivu); **44 of 69** zones with active transmission. Provincial cumulative split: Ituri 8341/3946 ("**66.4%** of all confirmed cases nationally"), Nord Kivu 3473/1972, Haut-Uélé 589/246, Tshopo 119/38, Bas-Uélé 13/4, Nord-Ubangi 10/1, Sud Kivu 3/1, Sud-Ubangi 2/1. **"In the preceding 21 days, Nord Kivu province reported the highest number of cases (671) and accounted for 57.4% of newly reported deaths. Ituri reported 576 cases"**; "Ituri and Nord Kivu still account for over 90% of the new cases"; "Beni and Bunia health zones have reported 33% of all cases in the preceding 21 days". "the average proportion of contacts seen daily over the previous **21-day** period is **81%**"; "Weekly contact follow-up rates have been ranging between **79 and 84%** in the last eight weeks, below the 95% operational target, **with the lowest performance in Nord Kivu**". "Insecurity, resource constraints, insufficient transport for supervision, challenges with mobile network connectivity, mobility, and community fear and displacement **continue to constrain surveillance and response operations**"; risk in DRC remains **very high**, reflecting "**ongoing undetected transmission, community deaths**". Historical BDBV CFRs restated: the 2007 and 2012 outbreaks "were **30% and 50%**, respectively". ***It publishes NO community-vs-treatment-centre death split*** |
| **X1** | **epiforecasts, "Estimating the current size of the 2026 DRC Bundibugyo virus outbreak"**, dev build — <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/summary>, <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/national>, <https://epiforecasts.io/BVDOutbreakSize/dev/limitations> (**all fetched 2026-12-08**) | **Re-read at a NEW (tenth) vintage: data cut-off 2026-12-04, pages updated 2026-12-08 — a ONE-day vintage lag behind this anchor, against five last run.** Verified: infections to date, reported and unreported, **30% 24 565–29 106, 60% 22 120–32 170, 90% 18 602–38 353**; **12 668** laboratory-confirmed cases by the cut-off; "roughly **1.5–3.0×** as many infections" (1.4–3.0× last vintage); `p_drc_national` 30% **0.509–0.615**, 60% 0.458–0.687, 90% 0.374–0.830; `death_ascertainment` 30% **0.877–0.912**, 60% 0.849–0.930, 90% 0.793–0.953; `death_confirmation` 30% **0.368–0.462**, 60% 0.322–0.529, 90% 0.256–0.680; structural CFR per infection **30% 0.49–0.54, 90% 0.41–0.62**; **delay-corrected confirmed-case CFR median 48.3% (90% CrI 45.2–51.4%)**. **Convergence (joint fit):** worst R-hat **1.017**, lowest bulk ESS **58**, lowest tail ESS **97**, **0 divergent transitions** in 2000 draws; the page still says the joint fit "passes the convergence checks **with warnings**". Limitations (re-verified 2026-12-08): "every estimate is a model-based extrapolation under strong assumptions, not a measurement"; most quantities "rest on weakly-informed priors, often from other outbreaks" and "their posteriors largely track those priors"; "DRC ascertainment, the testing fraction and the specimens analysed per suspect are each one value over the window" although "ascertainment probably rose"; "We do not have a line list, information on case definitions or reporting completeness" |
| **X24** | **ECDC event page, update of 2026-12-03** — <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-03> (fetched 2026-12-08) | **NEW.** DRC **12 484 / 6 162 / 1 244 / 3 474**, data "up until 1 December"; "**In total, 81.2% of identified case contacts were under follow-up in the affected provinces**" — the twelfth reading of this indicator; **69 of 178** health zones, eight provinces; provincial split Ituri 8 320/3 932 (28 of 36 zones), Nord-Kivu 3 431/1 941 (18 of 34), Haut-Uélé 586/245, Tshopo 119/37, Bas-Uélé 13/4, Nord-Ubangi 10/1, Sud-Kivu 3/1, Sud-Ubangi 2/1; "**Data reported by DRC on confirmed cases and deaths are under continuous review and harmonisation**"; "Given the gaps in epidemiological information … **it is likely that the outbreak in DRC is larger than currently reported**" |
| X16 | **WHO, *Rapid Risk Assessment — Ebola disease caused by Bundibugyo virus, DRC, v5***, published 2026-11-25, data cut-off 2026-11-08 — <https://www.who.int/publications/m/item/who-rapid-risk-assessment-ebola-disease-caused-by-bundibugyo-virus--democratic-republic-of-the-congo-v5> (fetched 2026-12-01) | "**More than 80% of newly reported infections continue to be detected outside known contact lists**"; "important gaps persist" in surveillance and contact tracing; overall risk in DRC "**very high**". Still the newest RRA — a targeted search on 2026-12-08 found no v6. Now **27 days** stale |
| X17 | WHO news release, 2026-11-27 — <https://www.who.int/news/item/27-11-2026-who-issues-updated-ebola-response-recommendations--calling-for-improved-security-and-accelerated-research> | PHEIC **maintained**; "**Insecurity remains a significant obstacle to efforts to contain the outbreak**"; WHO has verified "**at least 94 attacks on health care in the DRC**" |
| X3 | IHR Emergency Committee (second meeting, 2026-08-28) | "only approximately **20%** of BVD cases being identified through the follow up of listed contacts"; "three- to four-fold" under-ascertainment; "Deaths are considered a more reliable indicator of epidemic growth, given higher relative ascertainment of fatal outcomes" |
| X4 / X7 / X10 / X11 | WHO DON **619** (2026-10-08), **622** (2026-10-23), **625** (2026-11-06), **630** (2026-11-20) — e.g. <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON630> | The four death-location splits: 264 of 372; 307 of 482; 335 of 512; 452 of 720. DON630 also gives contacts seen 81%, provincial follow-up Bas-Uélé 100 / Nord-Ubangi 99 / Haut-Uélé 86 / Ituri 86 / Nord-Kivu 77 / Tshopo 68 / Sud-Ubangi 63, and "ongoing undetected transmission". DON622 gives the national contact pool, **30 130** under follow-up |
| X12 | WHO Director-General's opening remarks, third IHR EC, 2026-11-17 | "Insecurity is now one of the greatest obstacles to the response"; "more than **1000 contacts were lost to follow-up**"; "two-thirds of confirmed deaths are still occurring outside of Ebola treatment centres"; "at the start of the outbreak, two laboratories could test for the virus. Today there are more than two dozen" |
| X20 | CASRAI summary of DON630 and the third EC, 2026-11-21 — <https://casrai.org/news/who-keeps-bundibugyo-ebola-pheic-third-emergency-committee-2026> | Africa CDC's Director-General: "**over 65% of deaths occur in the community**"; "more than 80% of new cases emerge outside contact lists". Qualitative corroboration only |
| S9 | medRxiv **2026.07.28.26359162v2** — <https://www.medrxiv.org/content/10.64898/2026.07.28.26359162v2> (fetched 2026-12-01) | Nord-Kivu zones have higher adjusted odds of a reported death than Ituri zones, **OR 1.46 (95% CrI 0.99–2.14)**; "a **1.25-fold** difference in the ratio of death to case ascertainment between the provinces would suffice"; unstable across cut-offs; "zone-level ratios are not yet interpretable as fatality". A RELATIVE quantity only |
| S1 | Kabasele D. et al., *MMWR* 2026;75:554–556, indicators as of **2026-08-21** | "**59%** of confirmed Ebola deaths are occurring outside an ETU (target 0%)"; **72%** of validated alerts laboratory-tested (target >90%); 83% of alerts investigated within 24 h; **49%** SDB-team coverage; 15–20% of cases among known contacts |
| S2 / S3 / S4 / S5 / S6 | Earlier situational and modelling sources carried from previous runs | S2 the "critical four-week detection gap" and 273 403 displaced in Ituri; S3 mining communities, informal settlements, IDP sites; S4 ~40 tests/day early capacity; S5 (Verheyden et al., medRxiv 2026.08.19.26360792v2) "**no zone-specific ascertainment data** with which to test this directly"; S6 (*MMWR* 2026;75(22)) "the true number of BVD deaths … is **unknown**" |

**Abstentions and non-use, recorded this run.**
(i) **The DON item-URL probe was re-run and found a new BDBV DON.** `2026-DON631` and `2026-DON632`
return HTTP 200 (631 arboviral diseases–global, published 2026-12-03; **632 this outbreak**);
`2026-DON633`…`640` return **HTTP 404**. DON632 is therefore the newest BDBV DON, and it carries
**no death-location split**, so DON630 (data as of 2026-11-17) remains the newest such split.
(ii) **X23's "~65%" community-death label does not enter any arithmetic.** It is a chart label with
no numerator or denominator, its death denominator may be wider than "confirmed", and it covers a
7-day sub-window of DON630's residual window. It is used as a *check* on the DON630 residual
(0.6166 vs ~0.65, a +3.3 pp gap) and as a reason **not** to cut `CONF_KNOWN_SD` further.
(iii) **X23's alert-pipeline indicators measure alert INVESTIGATION, not laboratory CONFIRMATION.**
S1's "72% of validated alerts laboratory-tested" is still the only reading of the step `q` and leg B
actually describe, and it is now **106 days** old. That is why both moves are capped at +0.005.
(iv) **No new BDBV CFR study, serosurvey or capture–recapture analysis** of any kind. DON632's
restatement of the 2007 and 2012 BDBV CFRs ("30% and 50%") brackets p_bench's support but adds no
measurement. No WHO RRA v6 exists.
(v) From X1 only the **ratio** enters the arithmetic. Its `p_drc_national`, `death_ascertainment`,
`death_confirmation`, structural CFR and delay-corrected CFR enter only as **controls**.
(vi) X11's "452 of 720", X10's "335 of 512", X7's "307 of 482", X4's "264 of 372", X22's "171 of
302" and S1's "59%" are **composition shares**; the contact-follow-up readings are **percentages**;
X12's "1000 contacts lost" over X7's "30 130 contacts under follow-up" is a **contact-pool share**;
X3's and X16's "20%" / "more than 80%" are **route shares**; X17's "94 attacks" is a count of
**attacks** with no case or death denominator and enters nothing — **no external count enters any
cumulative total**. §4.3 uses the repository's own confirmed-death column to validate every
denominator, including X22's.
(vii) The preprints.org cascade preprint (202609.0256) was probed again on 2026-12-08 and still
returns an Akamai bot-protection block; it contributes nothing, as in every run since 2026-10-06.
The Lancet ID Ituri stochastic-modelling study remains HTTP 403.
(viii) `data/processed/uganda/` was read. Uganda's outbreak ended 2026-07-28; it contributes
nothing to a DRC-only ascertainment nowcast and enters only the spillover task.

### 1.7 Analysis scripts (this run)

| Script | Purpose |
|---|---|
| `reasoning/code/underreporting_evidence_2026-12-08.py` | Provenance audit; **independent derivation of `anchor_date` from the CSV text**; validation of the previous run's anchor and five spot dates; the M1 delay-adjusted CFR with the full delay / post-mortem / κ / free-delay-back-calculation battery; the M4 window decomposition; the M7 multi-stream test; the in-transit pool; the dark-indicator census; a monotonicity audit; §9 **the AFRO15 cross-walk and the rebuilt `s`**, the four-DON cross-walk and the DON630-vs-DON625 deconvolution; §9b the standing score of the carried-forward rule; §10 the 2026-10-30 harmonisation event; §11 external row-level corroboration (ECDC, WHO DON632, X1) and provincial-split consistency; §12 the twelve-reading ECDC contact-follow-up series, the geographic composition shift and **the EPI-WIN alert-pipeline re-measurement**; §13 security, access and the funnel; §15 the DON item-URL probe. Imports `scripts/underreporting_cfr_deconv_2026-09-15.py` **unmodified** and overrides only its three date constants |
| `reasoning/code/underreporting_nowcast_2026-12-08.py` | 400 000-draw Monte Carlo (seed 20261208). Every judgement call is a named, documented constant in its PARAMETERS block. **Writes the CSV** and prints the leg-1 and leg-A arithmetic and the sensitivity grid reproduced in §5 |
| `reasoning/code/underreporting_attrib_2026-12-08.py` | Attribution: the identical combination under last run's parameters on last run's data (both seeds), last run's parameters on **this** run's data, and this run's parameters on this run's data, plus eleven one-at-a-time swaps and eleven counterfactuals (§6). It pins the prior evidence module's cutoff back to 2026-11-29 so "last run's data" really is last run's data |
| `reasoning/code/underreporting_selfcheck_2026-12-08.py` | **423** automated validity / coherence / schema / precision / provenance checks on the output CSV — all pass (§8). It does not import the generator or the evidence script; it re-derives everything it needs from the CSV |

Run with `/usr/local/bin/python3`. No file outside `forecasts/underreporting/`,
`reasoning/code/` and this document was created or modified. No state-changing `git` command was
run.

---

## 2. Frame

* `forecast_date` = **2026-12-08**; information cutoff **2026-12-08T01:00Z**; nothing published
  after it is used.
* Country = **DRC** only. Other countries enter only through the spillover forecast.
* **`anchor_date` = 2026-12-05**: the latest date on or before the cutoff on which the DRC series
  reports either cumulative confirmed cases or deaths. On that date it reports both, and it is also
  the series end. `anchor` = **12 758 confirmed cases, 6 332 confirmed deaths**. Derived from the
  CSV text by the evidence script and re-derived independently by the self-check script.
* **Target.** Of all true BDBV cases (by symptom onset) and deaths (by date of death) in DRC up to
  2026-12-05, whether or not ever tested, the fraction **ever** reported as a confirmed case or
  confirmed death — *including reports that arrive after the anchor*. Cases and deaths still in
  transit through the funnel are **not** underreporting here; they belong to the late-reporting task.
* **"True cases"** means symptomatic BDBV disease meeting the case definition. Asymptomatic and
  paucisymptomatic infection is deliberately excluded (§4.7, uncertainty #10).

---

## 3. Evaluation of the 2026-12-01 forecast against what has since been reported

Ascertainment is never directly observed, so "evaluation" means: did the ledger's subsequent
evolution behave as that run's reasoning said it would, and were its stated premises confirmed?

| The 2026-12-01 run said | What the ledger / the literature now shows | Verdict |
|---|---|---|
| uncertainty #5: "`S_EARLY_UPLIFT` = 0.03 is applied to 2606 deaths — 43% of `s`'s weight — and the evidence pointing the other way is still unverified… the primary PDF would not decode… If that figure is right, `s` is too high and ρ_d is understated (s = 0.59 gives ρ_d 0.722 against the published 0.711)" | **The PDF was retrieved and decoded.** WHO AFRO Weekly External Situation Report 15, data as of 2026-08-23: "302 confirmed deaths reported during the last seven days, including **171 (56.6%) in the community** and 131 (43.4%) in BVD treatment facilities", with community defined as "both deaths at home and at non-BVD health facilities" — the same definition this build uses. Its denominator cross-walks **exactly**: D(2026-08-23) − D(2026-08-16) = **302** | **CLOSED, AND THE WARNING WAS RIGHT.** `s` *was* too high. It is rebuilt and falls 0.63837 → **0.62506**; ρ_d rises. The prediction that this would raise ρ_d is confirmed in direction and magnitude |
| uncertainty #15: "The evidence-gathering blind spot is narrowed, not closed… **AFRO's weekly sitreps remain unretrievable** and their listing gives mutually inconsistent report numbers across fetches" | An AFRO sitrep PDF **was** retrieved and decoded this run, and so was a WHO EPI-WIN deck. Both channels that had been declared unreadable are now readable | **CLOSED for both channels.** Together with the DON item-URL probe (re-run here), every evidence channel this build names is now tested rather than assumed → one of the two grounds for cutting `RHO_C_SHOCK_SD` |
| uncertainty #11 / #16: "`q` and alert testing are still S1 and fourteen weeks old… X16 re-measured the contact-ROUTE share but **not** the alert-completion rate" | **Partly answered.** WHO EPI-WIN (2026-11-12, data to 2026-11-10): "% of alerts investigated has risen from ~80% in September to ~100% in recent weeks"; validated alerts detected as deaths down to ~5%; test positivity down to 12%. But this is alert **investigation**, not laboratory **confirmation** | **PARTLY RESOLVED, upward** → `q` 0.770 → **0.775**, leg B 0.780 → **0.785**, both capped at +0.005; leg B's sd 0.075 → **0.073** |
| uncertainty #4: "The census direction assignment held, but the census itself is a weak instrument… most of it came in one day… If the drop is an administrative re-definition, it says nothing at all and leg B's 0.003 sd cut was unearned" | The census **stayed drained and kept falling smoothly**: 1194, 1197, 1244, 1194, 1117, 1074, **1019** — 54% below the 2026-11-21 peak, no single-day step ≥ 100, funnel ratio **16.21 d**. An administrative re-definition produces a step then a flat level | **RESOLVED in the direction that reduces risk.** The re-count reading is now the less likely one → leg B sd cut a further 0.002 |
| uncertainty #3: "D6 is one model and it supplies the whole of this week's interval widening… Its vintage lag went back to five days and its bulk/tail ESS fell below the convergence threshold, which is why its weight fell" | The tenth vintage's cut-off is **2026-12-04**, **one day** behind this anchor; R-hat improved 1.022 → **1.017**, tail ESS 92 → **97**, divergences 0 → 0, bulk ESS 60 → **58**. But the **multiplier jumped** 2.0508 → **2.1184×** (+3.3%) after five vintages near ~2.04 | **BOTH GROUNDS REVERSED BACK** → D6 weight **0.24 → 0.25** and its extra log-sd **0.154 → 0.143**. The level-shift reading survives but is looser, which is why the cut stops short of 0.140 |
| "`death_confirmation` resumed its decline… four of the last five vintages point down" — worth −0.0025 on `known/true` | It **reversed up decisively**: 30% 0.349–0.442 → **0.368–0.462**, 90% 0.237–0.643 → **0.256–0.680** — the largest single-vintage move this parameter has made | **REVERSED** → part of last run's −0.0025 is handed back (+0.0015), applying symmetrically the same "one vintage is one vintage" rule last run used in the other direction |
| "`P_OBS_LOGIT_SD` cut 0.180 → 0.178… the back-calculation span narrowed to 0.502–0.524 and is identified in 7 of 8 windows; the seven-reading expanding window again spans 0.0016" | p_obs 0.5019 → **0.5064**; the joint MLE still agrees to **four decimals** for an **eighth** run (κ̂ 0.6063); but the expanding-window span **tripled to 0.0045 and is monotone up**, and the back-calculation range **widened to 0.511–0.542 and no longer brackets the estimate — it sits entirely above it**. Against that, X1's independent delay-corrected CFR moved 47.7% → **48.3%**, so the gap **narrowed** 2.5 → 2.3 pp | **FALSIFIED as a plateau** → `P_OBS_LOGIT_SD` **widened 0.178 → 0.182**, its first widening since 2026-10-27 |
| "the ρ_d cross-check bracket has essentially closed: the D6 inversion now reads 0.721 against the build's 0.711" | The D6 inversion reads **0.698** against the build's **0.716** — a gap of **0.018** and a **sign flip**, because ρ_c fell while ρ_d rose | **LOOSENED.** Still small in relative terms (2.5%), so no parameter moves on it, but it is one reason the case shock cut stops at 0.003 |
| "the ledger told us nothing again — for the fourth consecutive week. 604 cases and 307 deaths moved ρ_c by +0.0007" | Six days, 392 new confirmed cases and 250 new confirmed deaths. **Attribution: the data move is −0.0022 on ρ_c and +0.0007 on ρ_d** | **THE STREAK ENDS.** The data move on ρ_c is three times larger than any of the previous four weeks and, for the first time since 2026-11-03, it is **negative** |

**What changed as a result.** (i) **`s` rebuilt on X22, falling 0.63837 → 0.62506**; the late-August
level is measured twice and the gap segment is bracketed by measurements at both ends. (ii)
**`CONF_KNOWN_SD` cut 0.074 → 0.072** (uncertainty #5 closed, less what the growing tail costs).
(iii) **`q` 0.770 → 0.775** and **D5 leg B 0.780/0.075 → 0.785/0.073** on X23. (iv)
**`KNOWN_TRUE_MEAN` 0.835 → 0.836.** (v) **`RHO_D_SHOCK_SD` 0.094 → 0.092.** (vi) **D6 re-read at
2.1184× with log-sd 0.262 and weight restored to 0.25**; its transit adjustment re-derived
1.09 → 1.08. (vii) **`P_OBS_LOGIT_SD` widened 0.178 → 0.182.** (viii) **`RHO_C_SHOCK_SD` cut
0.173 → 0.170.** (ix) p_bench, `S_EARLY_UPLIFT`, D4, leg A's formula and sd, `F_CONTACT_ROUTE`,
`EVER_RECOVERY` and the blend are **held**, with reasons in §4.

---

## 4. The signals

The target decomposes, following Gibbons (M5), into **under-ascertainment** (never reaches the
system) × **underreporting** (reaches it, never recorded as confirmed). Six routes estimate the
case reporting rate ρ_c and one mechanistic build estimates the death reporting rate ρ_d; ρ_d also
enters four of the case routes, so the two metrics are coherent by construction rather than by
assertion.

### 4.1 D1 — delay-adjusted CFR versus the BDBV benchmark (→ **cases**)

**Signal: an elevated apparent CFR means missing non-fatal cases.** M6: "the CFR will typically be
higher among detected cases than among the entire population of cases."

**Why it is not just reporting delay.** The naive crude CFR 6332/12 758 = 0.49632 understates the
CFR among *resolved* cases because deaths among recent cases have not yet happened or been
reported. The M1 (Nishiura) estimator corrects exactly that: with the B1 hospitalisation→death pmf
(mean 4.2 d, sd 6.4 d), the known-outcome fraction is **u_T = 0.9801**, so

> p_obs = (D/C)/u_T = 0.49632 / 0.9801 = **0.5064**.

Delay is therefore *removed* before any ascertainment inference, which is what keeps this task
separate from the late-reporting task.

**Corroboration of p_obs, and why its interval widened.**

| Control | Value | Reading |
|---|---|---|
| Nishiura M1 at the anchor | **0.5064** | the applied value |
| Joint deaths+recoveries Poisson MLE (κ̂ = 0.6063) | **0.5064** | agrees to **four decimals**, an **eighth** consecutive run |
| Free-delay Poisson back-calculation, eight windows | θ ∈ **0.511 – 0.542**, identified in **7 of 8** | **no longer brackets** the estimate — it sits entirely *above* it (last run 0.502–0.524 around 0.5019). Span 0.022 → **0.031** |
| Same estimator at last run's anchor (2026-11-29) | **0.5019** | reproduces the 2026-12-01 publication exactly |
| Delay-pmf battery | 0.5020 (fast 2.5/4.0) – **0.5064** (central) – 0.5191 (slow 9.0/5.0); onset-basis 7.5/6.8 → 0.5151 | spread −0.004 / +0.013 |
| Post-mortem-confirmation mixture, φ = 0.2 / 0.35 / 0.5 | 0.5046 / 0.5033 / 0.5020 | at most −0.004 |
| Expanding window, last seven readings (11-29 →) | 0.5019 → 0.5026 → 0.5033 → 0.5045 → 0.5058 → 0.5059 → **0.5064** | **monotone up**, range **0.0045** (0.0016 last run) |
| X1's independent delay-corrected confirmed-case CFR | **48.3% (90% CrI 45.2–51.4%)** | centre **2.3 pp below** (2.5 pp last run) — the two independent estimators moved **together** |

`P_OBS_LOGIT_SD` **widened 0.178 → 0.182**, its first widening since 2026-10-27. The narrowing
considerations are real (an eighth four-decimal MLE agreement; a fourth zero-gap week; three
external sources matching three different ledger rows exactly; X1's independent figure converging
on this one) but they are about *provenance* and *agreement in level*, whereas what changed is that
the estimator stopped being a plateau: the expanding window tripled its span and moved monotonically
in one direction, and the free-delay back-calculation — which can read the recent period while a
cumulative estimator cannot — now sits entirely above the applied value. Both say the same thing:
the cumulative figure is being pulled upward by a recent period whose severity among *ascertained*
cases is genuinely higher, and it will keep being pulled if that persists.

**The benchmark.** p_bench ~ Beta(mean **0.370**, sd **0.082**) — the BDBV CFR that *complete*
ascertainment would show. The mean rests on **B3g**, the only ascertainment-adjusted BDBV CFR
(0.314 pre-intervention, 0.251 post, ~15% under-ascertainment), which pools the two primary BDBV
investigations at (39+34)/((116+62)/0.85) = **0.349** rather than their uncorrected 73/178 = 0.410;
it is held up from there by B3c's in-ETC 0.50 and B3f's +3.8 pp/day diagnostic-delay coefficient,
and kept near the case-weighted pool rather than the outbreak-level pools (B3d 0.328, B3e 0.34,
B3f 0.248). **Held for a tenth run**: no new BDBV CFR evidence of any kind exists. DON632's
restatement that the 2007 and 2012 BDBV outbreaks "were 30% and 50%, respectively" brackets this
prior's mean and its upper support but is a restatement, not a measurement.

**The identity (M2, generalised).** Russell's form assumes perfect death ascertainment; here

> **ρ_c = ρ_d · p_bench / p_obs**, with p_bench/p_obs = 0.370/0.5064 = **0.7306**
> (last run 0.370/0.5019 = 0.7372).

At the drawn medians this route gives **D1 = 0.511** (50% 0.419–0.613; 90% 0.306–0.780).

### 4.2 D1b — the same identity per 4-week window (→ **cases**)

Applying one cumulative cCFR to 29 weeks assumes ascertainment was constant; B6 measured the
opposite. The identity is therefore applied per 4-week window and recombined as a **true-case-
weighted harmonic mean**, which is what "reported ÷ true" means for a cumulative total.

| window | ΔC | p_obs,w | ρ_c,w/ρ_d |
|---|---|---|---|
| 2026-05-24 … 06-20 | 902 | **0.3024** | **1.0000 (CLIPPED)** |
| 2026-06-21 … 07-18 | 1341 | 0.5407 | 0.6843 |
| 2026-07-19 … 08-15 | 2601 | 0.5636 | 0.6565 |
| 2026-08-16 … 09-12 | 2255 | 0.5049 | 0.7329 |
| 2026-09-13 … 10-10 | 1778 | 0.4647 | 0.7961 |
| 2026-10-11 … 11-07 | 1942 | 0.5083 | 0.7280 |
| **2026-11-08 … 12-05** | **1838** | **0.5513** | **0.6712** |

Harmonic recombination = **0.7216** clipped (0.7285 unclipped). The cumulative form (D1) is 0.7306,
so D1b sits **1.2% below D1**.

The grid covers **12 657 of 12 758 cases (99.2%)**. The **last window's p_obs,w = 0.5513 is the
highest of any window since 2026-08-15** — this is the week's ledger signal localised in time, and
it is the reason D1b is the only route that can say *where* the CFR excess arose rather than merely
that the cumulative average moved. The **first window clips** again (902 cases, 7.1% of the total,
p_obs,w = 0.3024 < p_bench), assigning the *upper bound* ρ_c,w = ρ_d to the outbreak's
least-ascertained phase, so the residual bias is still **upward**, explicit and bounded.

At the drawn medians, **D1b = 0.505** (50% 0.417–0.599; 90% 0.305–0.734).

### 4.3 D2 — community deaths, unsafe burials, the confirmed-only ledger (→ **deaths**)

ρ_d is built mechanistically as Gibbons' two legs:

> ρ_d = (confirmed / known) × (known / true), then a logit-scale structural shock.

**Leg 1 — confirmed/known.** Deaths inside a treatment centre are confirmed by construction. With
`s` = the share of **confirmed** deaths occurring **outside** a centre, `q` = P(a known
out-of-centre death is **ever** confirmed) and `a` = the centre share of **known** deaths,

> (1−a)q / (a + (1−a)q) = s  ⟹  a = q(1−s)/(s + q(1−s)),  confirmed/known = a + (1−a)q.

**`s` is rebuilt this run.** Its **weights are the repository's own confirmed-death increments**;
only the **shares** are external. Every denominator is cross-walked against the repository's
confirmed-death column (evidence §9), and all five still hold at the new anchor:

* **X22 (NEW):** AFRO15's "302 confirmed deaths … during the last seven days" against the ledger's
  D(2026-08-23) − D(2026-08-16) = **302** — **exact**;
* D(2026-10-06) = 4205; 4205 − 372 = **3833** = D(2026-09-24) → DON619's window, **exact**;
* D(2026-10-20) = 4687; 4687 − 4205 = **482** → DON622's window, **exact**;
* DON625's 512 deaths "since 21 October" against the ledger's D(11-03) − D(10-20) = **511** — off by **1**;
* DON630's 720 deaths "since 28 October" against the ledger's D(11-17) − D(10-27) = **718** — off by **2**.

**DON630's window overlaps DON625's**, so it is deconvolved rather than used raw (unchanged, re-derived):

> overlap (2026-10-28 … 11-03) = D(11-03) − D(10-27) = **238** deaths
> community in the overlap, at DON625's measured share = 238 × 0.65558 = **156.0**
> residual (2026-11-04 … 11-17) = 718 − 238 = **480** deaths; community = 452 − 156.0 = **296.0**
> ⟹ derived share for 2026-11-04 … 11-17 = 296.0/480 = **0.61661**

**The late-August level is now measured twice.** S1's 0.590 ("as of 2026-08-21") and X22's
171/302 = **0.56623** (the 7 days to 2026-08-23) are two readings of the same current-period
quantity, two days apart, with the *same* definition (confirmed deaths outside a BVD treatment
facility; X22 states it explicitly). Their mean is **0.57811**. The pre-window extrapolation is
anchored on that mean instead of on the single MMWR snapshot, and `S_EARLY_UPLIFT` is **held at
0.03** — the structural argument for the first 2378 deaths having a higher out-of-centre share than
late August is unchanged (S2's "critical four-week detection gap"; S4's ~40 tests/day against the
**22 testing laboratories** X22 reports by 2026-08-23; S1's 49% SDB coverage; far lower treatment
capacity early on, against X22's **1308 beds at 64.7% occupancy**). Re-basing the level while
holding the uplift is the *conservative* reading: it moves the pre-window share 0.62000 → **0.60811**
rather than discarding the judgement.

| segment | confirmed deaths | share | basis |
|---|---|---|---|
| start … 2026-08-16 | 2378 | **0.60811** | extrapolated: two-source late-Aug base 0.57811 + uplift 0.03 |
| **2026-08-17 … 2026-08-23** | **302** | **0.56623** | **MEASURED — X22, denominator exact** |
| 2026-08-24 … 2026-09-24 | 1153 | **0.63795** | interpolated: midpoint of X22 (left) and DON619 (right) — **both measured** |
| 2026-09-25 … 2026-10-06 | 372 | **0.70968** | measured, DON619 |
| 2026-10-07 … 2026-10-20 | 482 | **0.63693** | measured, DON622 |
| 2026-10-21 … 2026-11-03 | 511 | **0.65558** | measured, DON625 |
| 2026-11-04 … 2026-11-17 | 480 | **0.61661** | derived (deconvolved) from DON630 |
| 2026-11-18 … 2026-12-05 | **654** | **0.61661** | carried — **unmeasured, 18 days** |
| **total** | **6332** | **s = 0.62506** | (prior run 0.63837; last run's rule on *this* data would give 0.63751) |

Coverage: **directly measured 26.3%** of cumulative deaths (22.5% last run), derived 7.6%,
interpolated-between-measurements 18.2%, extrapolated 37.6%, carried 10.3%. On last run's
definition ("unmeasured" = gap + tail) the figure **rises 26.8% → 28.5%**, because DON632 published
no death-location split and the tail grew from 404 deaths over 12 days to **654 over 18**.

X23's chart label "~65%" for the 7 days to 2026-11-10, Africa CDC's "over 65%" (X20) and the WHO
DG's "two-thirds" (X12) all sit **above** this cumulative figure — which is exactly what a
cumulative average should show when the earliest measured periods (0.566, 0.608) are the lowest.
The one tension is that X23's "~65%" also sits 3.3 pp above DON630's deconvolved **0.61661** for an
overlapping window; that is within chart-label precision and may reflect a wider death denominator,
so it is used as a check and as a reason not to cut this leg's sd further.

Then with **q = 0.775** (S1's measured 72% of validated alerts laboratory-tested, shaded **up** by
0.05 because the target is *ever* confirmed and fatal alerts attract post-mortem swabbing, shaded
**down** from anything higher by S1's 49% SDB coverage and B13's 1.73× insecurity odds of an
unsuccessful burial; **raised +0.005 on X23**, see below):

* a = 0.775 × 0.37494 / (0.62506 + 0.775 × 0.37494) = 0.29058 / 0.91564 = **0.31735**
* confirmed/known (mechanistic) = 0.31735 + 0.68265 × 0.775 = **0.84640**
* blended 0.75 / 0.25 with the mature-response analogue **0.878** = **0.85430**
* published centre = 0.85430 − 0.005 = **0.849** (prior run 0.844)

**Attribution of that +0.005** (generator's own grid, printed by
`underreporting_nowcast_2026-12-08.py`): last run's published `s` = 0.63837 with last run's
`q` = 0.770 gives **0.844**; this run's `s` = 0.62506 with last run's `q` gives **0.847**; both new
gives **0.849**. So the rebuilt `s` contributes **+0.003** and `q` contributes **+0.002**.
(The attribution script, which re-applies last run's *segmentation rule* to this week's longer
ledger rather than reusing last run's published number, gets `s` = 0.63751 → 0.845 as its baseline;
the two baselines differ by the 0.0009 the growing tail alone would have cost under the old rule.)

**Why `q` moved at all, and why only by 0.005.** X23 is the first reading of the alert pipeline in
**106 days**: "% of alerts investigated has risen from ~80% in September to ~100% in recent weeks";
"% of validated alerts that are detected as deaths has decreased to ~5% in epi week 45"; "test
positivity among all new samples has decreased to 12% in epi week 45". All three point the same
way — more alerts worked through, fewer arriving already dead, more specimens per true case — and
X12's "two laboratories … today there are more than two dozen" is the matching capacity statement.
But X23 measures alert **investigation**, whereas `q` describes the **laboratory-confirmation**
step, whose only reading remains S1's 72%. +0.005 on `q` corresponds to moving the implied
alert-testing rate 0.720 → 0.725, far less than the re-measured indicator actually moved.

**sd CUT 0.074 → 0.072.**

1. **−0.004 UNCERTAINTY #5 IS CLOSED, FROM THE PRIMARY DOCUMENT, AND ACTED ON.** It was named
   explicitly in last run's "not released" list for this parameter. The attribution is verified, its
   denominator cross-walks exactly, the build has moved in its direction, and the gap segment is now
   bracketed by measurements at **both** ends rather than one. Directly measured segments rise
   22.5% → 26.3%.
2. **+0.002 THE TAIL GREW.** 404 deaths / 12 d → **654 / 18 d** (6.6% → 10.3% of cumulative);
   newest measured share 18 days stale; gap+tail 26.8% → 28.5%.
3. **0.000 THE VALIDATION CREDIT IS KEPT.** The carried-forward rule was scored on 2026-11-24 at
   **+0.00228** (0.36% relative) over 881 deaths — a permanent fact about a rule applied again here.

**Not released, which is why the cut stops at 0.072:** the X23-vs-DON630 +3.3 pp tension; `q` is
still a shaded judgement whose own step is 106 days unmeasured; ECDC still says DRC data are "under
continuous review and harmonisation"; the two newest DON denominators are off the ledger by 1 and 2.

**Leg 2 — known/true, raised 0.835 → 0.836 (sd 0.084 held).** Deaths that never generate any alert
at all.

* **UP (+0.0015).** X1's `death_confirmation` **reversed up decisively**: 30% 0.349–0.442 →
  **0.368–0.462**, 90% 0.237–0.643 → **0.256–0.680** — the largest single-vintage move it has made.
  Last run took −0.0025 when it resumed its decline; part of that is handed back, applying
  symmetrically the same "one vintage is one vintage" rule. (`death_ascertainment` is marginally
  down, 0.878–0.915 → 0.877–0.912; still above this build, still not an input.)
* **UP (+0.0010).** X23: "% of validated alerts that are detected as deaths has decreased to ~5% in
  epi week 45". Fewer alerts arriving already dead is the exact mechanism this leg measures.
* **DOWN (−0.0010).** **The epidemic's centre of gravity has moved into the province with the worst
  surveillance.** DON632: in the preceding 21 days Nord-Kivu reported the **highest** number of cases
  (671 against Ituri's 576) — the first time it has led — and took **57.4%** of newly reported
  deaths; weekly contact follow-up has run 79–84% for eight weeks "with the lowest performance in
  Nord Kivu", whose DON630 provincial follow-up was 77% against Ituri's 86%. Ituri's cumulative case
  share falls 67.71% → **66.46%**. Insecurity, displacement, transport and connectivity "continue to
  constrain surveillance and response operations". The penalty is **smaller** on the death side than
  the case side because S9 finds Nord-Kivu zones have *higher* adjusted odds of a reported death than
  Ituri zones (OR 1.46, 95% CrI 0.99–2.14, ~1.25-fold on the death:case ascertainment ratio).
* **DOWN (−0.0005).** ECDC's twelfth follow-up reading is **81.2%** against 85.1%, taking the
  seven-reading post-dip level 82.65% → **82.44%**.

Held up structurally by X3's "Deaths are considered a more reliable indicator of epidemic growth,
given higher relative ascertainment of fatal outcomes", and by the fact that ~57–71% of *confirmed*
deaths are community deaths — which proves community deaths reach and pass through the system at
scale rather than vanishing.

**Net +0.001.** There is still **no direct measurement** of this quantity, which is why its sd
stays the widest in the build.

**Structural shock `RHO_D_SHOCK_SD` cut 0.094 → 0.092** — the best corroboration week in the series:
three independent external sources each matching a **different** ledger row exactly, both provincial
splits summing exactly, a fourth zero-day frontier gap with an empty `insp_fallback`, an eighth
clean retrospective validation, zero monotonicity breaks, and 29 days without a mirror-vs-scrape
conflict. The cut is only 0.002 because ECDC still repeats the "continuous review and harmonisation"
caveat.

**Result: ρ_d median 0.716** (50% 0.648–0.779; 90% 0.542–0.854) → factor **1.40** (90% 1.17–1.85).

### 4.4 D3 — funnel pressure, testing backlog, contact-tracing gaps, access (shape the shocks)

Not a route of its own; it sets the structural shocks and bounds D5.

* **Contact follow-up — now twelve readings.** ECDC: **87.2 (10-30) → 84.0 → 83.9 → 82.7 → 69.8
  (11-09) → 79.7 → 85.5 → 80.9 → 83.1 → 81.6 → 85.1 → 81.2 (12-03)**. The 69.8% now sits **5.96 sd**
  below the mean of the other eleven. The robust level is the mean of the **seven** post-dip
  readings, **82.44%** (82.65% on six last run). WHO's separately defined indicator reads **81%** at
  DON632 — though its averaging window changed from 14 days to 21 — and DON632 adds that weekly
  rates have run **79–84%** for eight weeks.
* **The alert pipeline is re-measured for the first time in 106 days.** X23 (above). This is the
  single most useful new surveillance fact of the run and it points **up**.
* **Suspected cases never tested.** S1's 72% of validated alerts laboratory-tested (target >90%) is
  still the only measurement of that step, now **15 weeks** old. The ledger's own suspected-case
  columns have been dark for 122–147 days, so **this signal cannot be re-measured from the
  repository** — recorded as a limitation, not estimated.
* **In-repo proxy — the census stayed drained, and the discriminating test is passed.** Funnel ratio
  (census ÷ 7-day confirmation rate) over the last 17 days: 31.0, 32.0, **34.7 (peak)**, 32.7, 18.0,
  18.7, 21.4, 18.3, 16.5, 17.2, 17.4, 17.8, 18.8, 18.1, 17.7, 18.2, **16.21** at the anchor, on a
  census that went 2208 → **1019** (−54%). Last run's stated caveat was that the fall was
  concentrated in one day and might be an administrative re-count; that reading predicts a step
  followed by a flat level. Instead the census has continued to fall smoothly (no single-day step ≥
  100 over the last six days). The caveat is weakened, though not eliminated — a suspect discharged
  as **negative** was never a missed case, so this census identifies ascertainment only weakly in
  either direction.
* **Access and insecurity.** X17's 94 WHO-verified attacks on health care stands (a count with no
  denominator); DON632 restates insecurity, displacement, transport and connectivity as active
  constraints on surveillance; X12's Cantine-Aloya attack (>1000 contacts lost) stands; earlier,
  S2's 273 403 displaced in Ituri and S3's mining communities, informal settlements and IDP sites.
  DON632 adds that "In Ituri alone, 1.2 million people need health assistance."
* **Count harmonization.** ECDC still says DRC data are "under continuous review and harmonisation",
  but the one concrete episode (+314 then −314 Ituri deaths) has **not repeated in 29 days**.

### 4.5 The M7 test — is the ledger's movement real, or is ascertainment changing?

Nyenswah's test: if independent streams move together, the change is real; if they diverge,
ascertainment may be moving. Two weeks before the anchor → at the anchor:

| stream | 2026-11-21 | 2026-12-05 | change |
|---|---|---|---|
| confirmed cases/day | 63.6 | 62.9 | **−1.1%** |
| confirmed deaths/day | 34.6 | 39.4 | **+14.0%** |
| recoveries/day (lagging) | 26.0 | 27.1 | +4.4% |
| isolation census | 2208 | 1019 | **−53.8%** |

**The two incidence streams DIVERGED**, for the first time in this build's run of M7 tests. There
are two readings and the permitted evidence cannot separate them:

1. **The case curve has turned over and the death curve still lags it.** Cases/day peaked around
   66.9 (14-day) and are now 62.9; deaths lag cases by roughly a week on the B1 pmf, so deaths/day
   rising while cases/day falls is exactly what a turning epidemic produces. On this reading the CFR
   rise is arithmetic, not ascertainment, and it will unwind.
2. **Case ascertainment is deteriorating** — mild cases are being missed at a higher rate, so the
   CFR among those ascertained rises. The composition shift into Nord-Kivu (§4.3) is a mechanism
   that would produce exactly this.

The build **takes the direction** (p_obs rises, ρ_c falls) because the M1 estimator is the agreed
instrument and it has moved; but it **releases none of the uncertainty**, and `P_OBS_LOGIT_SD` is
widened rather than cut. This is also why the 0.01 of weight moved to D6 comes **out of D1**: D1 is
the route most exposed to a question the ledger has opened and cannot answer.

### 4.6 D4 — external analogue prior on the EVD case reporting rate (→ **cases**)

Beta(mean **0.608**, sd **0.133**), mean **held for a fifteenth run**; weight **held at 0.17**.
Anchors: Gignoux capture–recapture 0.26 (0.34 on the union of lists); CDC/Meltzer 0.40; B6's Sierra
Leone districts 0.27–0.68 in Oct 2014 rising to ≥0.83 by Mar 2015; Scarpino 0.83; B12's DRC-specific
0.68–0.96; B9's 6% unrecognised symptomatic EVD; B3g's species-matched 0.85 (95% CrI 0.68–0.97)
with a serosurvey cross-check at 0.79. B6's "maturing response" premise — the main reason the mean
sits as high as 0.608 — is pulled **both** ways again this week (the alert pipeline's first fresh
reading in 106 days points up, against the epicentre moving into the worst-followed province), and
both of those are *this outbreak's* evidence, which belongs in D5 and in the shocks. Drawn median
**0.614**.

### 4.7 D5 and D6 — this outbreak's own funnel, and the external estimate of its ascertainment

**D5 — the measured surveillance funnel, two Gibbons legs.**

*Leg A* = P(a true symptomatic case ever becomes a validated alert), re-derived by the **same
established formula** on a twelfth reading and landing at Beta(**0.743**, 0.117):

> `CONTACT_FU_NOW` = mean(0.797, 0.855, 0.809, 0.831, 0.816, 0.851, **0.812**) = **0.82443**
> follow-up ratio = 0.82443 / 0.8720 = **0.94545**  *(last run 0.94782)*
> follow-up multiplier = 1 − (1 − `EVER_RECOVERY`) × `F_CONTACT_ROUTE` × (1 − ratio)
> = 1 − 0.5 × 0.20 × 0.05455 = **0.99454**
>
> security share = 1000 contacts lost (X12) / 30 130 under follow-up (X7) = **0.03319** (unchanged)
> security multiplier = 1 − 0.5 × 0.20 × 0.03319 = **0.99668**
>
> leg A mean = 0.750 × 0.99454 × 0.99668 = **0.743**

with `CONTACT_FU_PREV` = 0.872 (ECDC 2026-10-30, the reading the original 0.750 was set against),
`F_CONTACT_ROUTE` = 0.20 (X3, re-measured by X16, now 27 days stale) and `EVER_RECOVERY` = 0.50.
For comparison: without the security term leg A would be **0.7459**; undamped (`EVER_RECOVERY` = 0)
**0.7369**; scaling the whole funnel by the follow-up ratio **0.7091**.

Leg A's **sd is HELD at 0.117** — two considerations that cancel. Narrowing: the indicator has now
produced **seven** post-dip readings inside a 79.7–85.5 band, and WHO's own separately defined
series corroborates the level at 81%. Widening: the national figure is hiding a **worsening
composition** — DON632 puts Nord-Kivu ahead of Ituri on 21-day cases for the first time while naming
it the lowest performer on contact follow-up — and X16's framing (more than 80% of new infections
found *outside* contact lists) says detection is overwhelmingly reactive, which is exactly the part
of leg A that nothing measures.

*Leg B* = P(ever confirmed | validated alert) ~ Beta(**0.785**, **0.073**): mean **+0.005**, sd
**−0.002**. The mean moves for the same reason and with the same cap as `q`: X23 is the first
re-measurement of the alert pipeline in 106 days and it points up, but it measures alert
*investigation* rather than laboratory *confirmation*. The sd moves because the census direction
assignment has now held for a **second** week and has held in the way that discriminates against the
administrative-re-count reading (§4.4); the cut stops at 0.002 because the left-hand funnel is still
dark so the *inflow* cannot be observed.

Drawn median of the product **0.588** (was 0.585). **Weight held at 0.15.**

**D6 — the external model-based ascertainment estimate for this outbreak.** X1 at its tenth
vintage (cut-off **2026-12-04**, pages updated 2026-12-08). **Only the ratio is used.**

> M_median = midpoint of the 30% interval ÷ X1's own confirmed denominator
> = (24 565 + 29 106)/2 ÷ 12 668 = 26 835.5 / 12 668 = **2.1184×**
> M_90%low = 18 602 / 12 668 = **1.4684×**;  M_90%high = 38 353 / 12 668 = **3.0275×**
> log-sd from the tails: (ln 2.1184 − ln 1.4684)/1.645 = 0.2228 and
> (ln 3.0275 − ln 2.1184)/1.645 = 0.2171 → X1's own implied **≈ 0.2200** (0.2241 last vintage)

**Target alignment.** X1's ratio is (confirmed *by the cut-off*) / (infections *to date*); the
target here is (*ever* confirmed) / (true cases with *onset* by the anchor). Two corrections, both
raising the ratio: (i) cases already onset but not yet confirmed will still be confirmed — at the
anchor confirmation rate of 62.9/day the in-transit pool is 3.4% (7 d), 4.9% (10 d) or 6.9% (14 d)
of the confirmed total; (ii) X1's denominator includes people infected but not yet symptomatic,
~2.5–3.5% at a ~7-day incubation. Combined (1+0.034…0.069)/(1−0.025…0.035) = **1.061–1.108**,
midpoint 1.084, applied as Normal(**1.08**, 0.05) truncated to [1.00, 1.20]. This is
**re-derived down from 1.09** purely because the anchor confirmation rate fell 68.6 → 62.9/day,
which shrinks the in-transit pool. Drawn median **D6 = 0.510** (was 0.531).

**log-sd 0.272 → 0.262.** The extra (non-X1) component is cut **0.154 → 0.143**, giving back most
of last run's +0.014 for reasons that mirror the reasons last run gave for adding it: the
**stationarity assumption is almost gone** (vintage lag 5 d → **1 d**), and **convergence is flat to
slightly better** on the cited diagnostics (R-hat 1.022 → **1.017**, lowest tail ESS 92 → **97**,
divergences 0 → 0, against lowest bulk ESS 60 → **58**; the page still says "passes … with
warnings"). The cut stops at 0.143 rather than returning to 0.140 because **the multiplier itself
jumped**: ten vintages now run 2.242 → 2.204 → 2.226 → 2.250 → 2.027 → 2.071 → 1.977 → 2.056 →
2.051 → **2.118**, so the five readings that had settled around ~2.04 at a log-sd of ~0.019 are now
six readings around ~2.05 at ~0.026. The level-shift reading survives but is looser. Also not
released: X1's own limitations (re-read 2026-12-08) — "not a measurement", posteriors that "largely
track" weakly-informed priors, ascertainment fitted as "one value over the window" although it
"probably rose", and "We do not have a line list, information on case definitions or reporting
completeness". Total √(0.2200² + 0.143²) = **0.2624**. At 0.262 the implied 90% multiplier range is
**1.38–3.26×**, which still reaches X3's "three- to four-fold" at its upper edge.

**Weights: 0.26 D1 / 0.17 D1b / 0.17 D4 / 0.15 D5 / 0.25 D6.** D6 is **raised 0.24 → 0.25**,
reversing last run's cut on exactly the two grounds last run named and that have now reversed back
(vintage lag, convergence). The move is symmetric with last run's and is taken for the same reasons
in reverse, **not** for the direction the multiplier moved. The 0.01 comes from **D1**, the route
most exposed to the question §4.5 opened. The sensitivity grid shows the weight lever is nearly flat
anyway (ρ_c runs 0.551 → 0.537 from weight 0 to 0.50).

Routes are combined on the **logit** scale, then a `RHO_C_SHOCK_SD = 0.170` logit-scale shock
(**cut from 0.173**). Three items from last run's own widening list have been retired — the AFRO
channel is open, the alert pipeline is re-measured, D6's vintage lag is one day — and the
corroboration and census positions both improved. The cut stops at 0.003 because the composition
shift into Nord-Kivu is new and adverse, because §4.5's question is new and unanswerable from the
permitted evidence, because the left-hand funnel is dark for 122–147 days, because D1b's first
window clips again, and because the ρ_d cross-check bracket loosened from 0.010 to 0.018 with a
sign flip. Everything is capped at `RHO_MAX = 0.97`.

---

## 5. Combination, cross-check and sensitivity

| route | weight | median ρ_c | 50% | 90% |
|---|---|---|---|---|
| D1 CFR-ratio | 0.26 | 0.511 | 0.419–0.613 | 0.306–0.780 |
| D1b window-decomposed | 0.17 | 0.505 | 0.417–0.599 | 0.305–0.734 |
| D4 external analogue | 0.17 | 0.614 | 0.517–0.705 | 0.378–0.817 |
| D5 surveillance funnel | 0.15 | 0.588 | 0.512–0.660 | 0.400–0.752 |
| D6 external model | 0.25 | 0.510 | 0.426–0.610 | 0.329–0.791 |
| **combined ρ_c** | | **0.547** | 0.487–0.609 | 0.407–0.707 |
| **ρ_d (D2 build)** | | **0.716** | 0.648–0.779 | 0.542–0.854 |

**Coherence.**

* realised ρ_d/ρ_c (median of the ratio) = **1.291**; the pure identity would require
  p_obs/p_bench = **1.369**. The combined estimate is therefore slightly *less* case-pessimistic
  than the CFR identity alone (the pure CFR route would give ρ_c = 0.523), because D4 and D5 sit
  above it while D1b and D6 sit below.
* The implied **effective complete-ascertainment CFR** is 0.5064 × 0.547/0.716 = **0.387**, against
  the p_bench prior mean 0.370 — inside the p_bench distribution, on its upper side.
* **Non-circular cross-checks on ρ_d** (invert the identity using a route that does *not* use ρ_d):
  via D4 → 0.608 × 0.5064/0.370 = **0.832**; via D6 → **0.698**; the D2 mechanistic build
  **0.716**. The D6 inversion sits **0.018 below** the mechanistic build, where last week it sat
  0.010 above — a sign flip, because ρ_c fell while ρ_d rose. Still small in relative terms (2.5%),
  so no parameter moves on it, but it is one reason the case shock cut stops at 0.003. The D4
  inversion remains well above, as it has throughout, because D4 is an analogue prior with no BDBV-
  or DRC-2026-specific content.
* **Implied totals** (context only; the CSV reports rates and factors): true cases ≈ **23 334**
  (90% 18 047 – 31 329), ~10 576 never reported; true deaths ≈ **8 839** (90% 7 412 – 11 688),
  ~2 507 never reported; implied true crude CFR **0.379** against the reported 0.4963.
* **External scale check.** X1's infection median at its 2026-12-04 cut-off is **26 835**; this
  estimate's true-*case* median at that same date (12 668 ÷ 0.547) is **23 169**. Lower, as it must
  be, because this task's denominator excludes asymptomatic and pre-symptomatic infection
  (B14/B15). At the anchor itself the true-case median is 23 334.
* **The three external community-death statements** — X23's "~65%", X20's Africa CDC "over 65%",
  X12's "two-thirds" — all sit above the death-weighted cumulative `s` = 0.625, which is what a
  cumulative average should show when its earliest measured segments (0.566, 0.608) are its lowest.

**Sensitivity (medians, from the generator's own grid).**

| lever | value → ρ_c |
|---|---|
| p_bench | 0.248→0.472 · 0.314→0.515 · 0.349→0.536 · **0.370→0.549** · 0.410→0.573 · 0.490→0.622 · 0.518 (X1's structural CFR/infection midpoint)→0.639 |
| p_obs | 0.460→0.567 · 0.4918 (last run's crude)→0.552 · 0.4963 (this run's crude)→0.550 · 0.5019 (last run)→0.548 · **0.5064→0.546** · 0.5151→0.542 · 0.5191→0.540 · 0.542 (top of the back-calculation range)→0.531 |
| D6 multiplier | 1.40→0.613 · 1.4684→0.602 · 1.80→0.564 · 2.0508 (last run)→0.546 · **2.1184→0.541** · 2.25→0.534 · 3.0275→0.502 · 3.50→0.489 · 4.00→0.477 |
| D4 mean | 0.50→0.526 · 0.55→0.535 · **0.608→0.545** · 0.70→0.562 · 0.79→0.582 · 0.85→0.599 |
| D5 leg A mean | 0.550→0.523 · 0.650→0.535 · 0.7091 (indicator at face value)→0.542 · 0.735→0.545 · **0.743→0.546** · 0.744 (last run)→0.546 · 0.750 (pre-dip anchor)→0.547 · 0.800→0.553 |
| D5 leg B mean | 0.72→0.539 · 0.75→0.542 · 0.78 (last run / S1 at face value)→0.546 · **0.785→0.546** · 0.80→0.548 · 0.85→0.554 |
| D6 weight | 0.00→0.551 · 0.12→0.550 · 0.24 (last run)→0.547 · **0.25→0.547** · 0.35→0.543 · 0.50→0.537 |

| lever | value → ρ_d |
|---|---|
| s (out-of-centre share) | 0.566 (AFRO15 alone)→0.729 · 0.590 (S1 alone)→0.725 · 0.605→0.723 · **0.62506→0.720** · 0.63837 (last run)→0.718 · 0.65→0.717 · 0.70→0.711 · 0.75→0.704 |
| q (ever-confirmed, known out-of-centre death) | 0.720 (S1 unshaded)→0.694 · 0.750→0.708 · 0.770 (last run)→0.718 · **0.775→0.720** · 0.800→0.732 · 0.850→0.755 |
| confirmed/known | 0.800→0.678 · 0.820→0.695 · 0.835→0.708 · 0.844 (last run)→0.716 · **0.849→0.720** · 0.878→0.745 · 0.930→0.789 |
| known/true | 0.760→0.652 · 0.800→0.686 · 0.835 (last run)→0.717 · **0.836→0.717** · 0.880→0.755 · 0.895 (X1's `death_ascertainment` 30% midpoint)→0.768 · 0.910→0.781 |
| `CONF_KNOWN_SD` (this run's one death-side interval move) | 0.070 → ρ_d 90% [0.544, 0.853], width **0.308** · **0.072 (applied) → [0.541, 0.854], width 0.313** · 0.074 (last run) → [0.540, 0.856], width 0.316 · 0.078 → [0.536, 0.859], width 0.323 |

(The single-lever ρ_c/ρ_d values differ from the published medians by ≤0.003 because each lever is
re-drawn with the shock resampled; the published figures are the full joint draw.)

Three readings worth stating. First, **ρ_c is still far more sensitive to p_bench than to anything
measured**: the defensible span 0.248–0.518 moves ρ_c from 0.472 to 0.639. Second, **for the first
time in five weeks the ledger itself moved the case estimate** — the p_obs lever alone is worth
−0.002, and D6 (whose multiplier is driven by the same ledger) another −0.005. Third, **the two
metrics moved in opposite directions and for entirely separate reasons**: the case side fell on the
CFR and on an external model, the death side rose on a primary document that finally settled a
three-run-old question about the first 2378 deaths.

---

## 6. What changed versus the 2026-12-01 run — and an explicit attribution

| Quantity | 2026-12-01 | 2026-12-08 | Why |
|---|---|---|---|
| anchor_date / values | 2026-11-29, 12 366 / 6 082 (mirror, 0 d gap) | **2026-12-05, 12 758 / 6 332 (mirror, 0 d gap)** | Ledger. Fourth consecutive zero-gap, mirror-carried anchor |
| p_obs | 0.5019 (logit sd 0.178) | **0.5064 (sd 0.182)** | Series. Seven-reading span 0.0016 → **0.0045, monotone up**; eighth four-decimal MLE agreement at κ̂ 0.6063; back-calculation range widened 0.022 → 0.031 and no longer brackets; X1's independent figure now 2.3 pp below (was 2.5) |
| p_bench | 0.370 (sd 0.082) | **0.370 (sd 0.082)** | Held. No new BDBV CFR evidence of any kind |
| `s` (out-of-centre share) | 0.63837, tail 404 deaths / 12 d | **0.62506, tail 654 deaths / 18 d** | **X22 verified and acted on**: AFRO15's 0.56623 becomes a measured segment, the late-August base becomes a two-source mean, the gap is bracketed at both ends. DON632 published no split, so the tail grew |
| q | 0.770 | **0.775** | X23: alerts investigated ~80% (Sep) → ~100%; validated alerts detected as deaths ~5%; test positivity 12%. Capped because it measures investigation, not confirmation |
| confirmed/known | 0.844 (sd 0.074) | **0.849 (sd 0.072)** | Centre re-derived: `s` +0.003, `q` +0.002. sd −0.004 as uncertainty #5 closed, +0.002 as the tail grew |
| known/true | 0.835 (sd 0.084) | **0.836 (sd 0.084)** | `death_confirmation` reversed up; X23's ~5% dead-on-arrival alerts — offset by the Nord-Kivu composition shift and the slipped follow-up level |
| ρ_d shock | 0.094 | **0.092** | Three external sources matching three different ledger rows exactly; both provincial splits sum exactly; eighth clean validation |
| **ρ_d** | 0.711, 90% 0.535–0.851, factor 1.41 | **0.716, 90% 0.542–0.854, factor 1.40** | Centre **+0.005**; the 90% width **0.316 → 0.313** |
| D4 | 0.608 (sd 0.133), weight 0.17 | **held** | Nothing external to this outbreak changed |
| D5 legs | A 0.744 (0.117), B 0.78 (0.075), weight 0.15 | **A 0.743 (0.117), B 0.785 (0.073), weight 0.15** | A: same formula on a twelfth reading; sd held (stability vs composition). B: X23 on the mean, the second clean census week on the sd |
| **D6** | 0.531 (M 2.0508, log-sd 0.272, transit 1.09, weight 0.24) | **0.510 (M 2.1184, log-sd 0.262, transit 1.08, weight 0.25)** | Tenth vintage **+3.3%**; vintage lag 5 → **1 d**; R-hat and tail ESS better, bulk ESS marginally worse; transit re-derived as the confirmation rate fell |
| Route weights | 0.27 / 0.17 / 0.17 / 0.15 / 0.24 | **0.26 / 0.17 / 0.17 / 0.15 / 0.25** | D6 +0.01 from D1, reversing last run's move on exactly the grounds that reversed back |
| Case shock | 0.173 | **0.170** | AFRO channel opened; alert pipeline re-measured; D6 lag 1 d; best corroboration week; census settled — against the Nord-Kivu shift and §4.5's new open question |
| **ρ_c** | 0.553, 90% 0.410–0.721, factor 1.81 | **0.547, 90% 0.407–0.707, factor 1.83** | Centre **−0.006**; the 90% width **0.312 → 0.300** |
| New sources | X1 9th vintage, WHO RRA v5, WHO news release, ECDC 11-26, CASRAI, medRxiv S9, the DON probe | **WHO AFRO sitrep 15 (X22, primary PDF), WHO EPI-WIN 2026-11-12 (X23, primary PDF), WHO DON632 (X21), ECDC 2026-12-03 (X24), X1 10th vintage + limitations re-read, the re-run DON probe** | §1.6 |

**Attribution (`reasoning/code/underreporting_attrib_2026-12-08.py`, same algebra throughout).**

| Run | ρ_c median [90%] | ρ_d median [90%] |
|---|---|---|
| **A\*** last run's parameters, last run's data, **last run's seed** — must reproduce the 2026-12-01 publication | **0.553 [0.410, 0.721]** | **0.711 [0.535, 0.851]** |
| **A** last run's parameters, last run's data, this run's seed | 0.553 [0.410, 0.723] | 0.711 [0.536, 0.851] |
| **B** last run's parameters, **this** run's data | 0.551 [0.408, 0.719] | 0.712 [0.537, 0.852] |
| **C** this run's parameters, this run's data (**published**) | 0.547 [0.407, 0.707] | 0.716 [0.542, 0.854] |

A\* reproduces the 2026-12-01 publication exactly in the median and both 90% bounds; A vs A\* is
pure Monte-Carlo noise at N = 400 000 (≤0.0004), and A/B/C are draw-comparable with one another.
C reproduces this run's CSV exactly.

**The data move is −0.0022 on ρ_c and +0.0007 on ρ_d; the judgement move is −0.0041 on ρ_c and
+0.0046 on ρ_d.** Six days, 392 new confirmed cases and 250 new confirmed deaths. The case-side data
move is three times larger than in any of the previous four weeks and is the first negative one
since 2026-11-03 — the four-week "the ledger tells us nothing" streak has ended.

One-at-a-time swaps out of B:

| swap | ρ_c [90%] | ρ_d [90%] |
|---|---|---|
| `s` segmentation: AFRO15 promoted + two-source late-Aug base | 0.551 | **0.714 [0.538, 0.854]** |
| q 0.770 → 0.775 | 0.551 | **0.714 [0.538, 0.854]** |
| conf/known sd 0.074 → 0.072 | 0.551 | 0.712 **[0.539, 0.850]** |
| known/true 0.835 → 0.836 | 0.551 | 0.713 |
| ρ_d shock 0.094 → 0.092 | 0.551 | 0.712 [0.537, 0.852] |
| **D6 2.0508×/0.272 → 2.1184×/0.262** | **0.546 [0.405, 0.707]** | 0.712 |
| D6 transit adj 1.09 → 1.08 | **0.550 [0.407, 0.716]** | 0.712 |
| D5 leg B 0.780/0.075 → 0.785/0.073 | 0.551 [0.409, 0.719] | 0.712 |
| p_obs logit sd 0.178 → 0.182 | 0.551 | 0.712 |
| weights → 0.26/0.17/0.17/0.15/0.25 | 0.551 [0.409, 0.719] | 0.712 |
| ρ_c shock 0.173 → 0.170 | 0.551 **[0.409, 0.718]** | 0.712 |

and the counterfactuals out of C: holding D6 at last week's 2.0508×/0.272 gives ρ_c **0.552
[0.410, 0.718]** — i.e. **D6's new vintage alone accounts for essentially the whole of the case
median's fall**; holding only D6's log-sd at 0.272 gives 0.547 [0.407, 0.710]; holding the transit
adjustment at 1.09 gives 0.548 [0.408, 0.709]; holding the `s` segmentation at last run's rule gives
ρ_d **0.714 [0.541, 0.853]**; holding `q` at 0.770 gives ρ_d **0.714**; holding `CONF_KNOWN_SD` at
0.074 gives ρ_d 0.716 [0.540, 0.856]; holding `known/true` at 0.835 gives ρ_d 0.715; holding leg B
at 0.780/0.075 gives ρ_c 0.546; holding the ρ_c shock at 0.173 gives 0.547 [0.407, 0.707]; holding
last run's weights gives ρ_c 0.547 [0.406, 0.708]. 90% widths: ρ_c 0.312 → **0.300** and ρ_d
0.316 → **0.313** — **both narrowed**, the case side because D6's own interval narrowed and the
shock was cut, the death side because uncertainty #5 closed by more than the growing tail cost.

**Four honest observations.** First, **the week's best evidence was primary and old**: two documents
that had existed for weeks (one for fifteen) became readable, and one of them overturned a judgement
the build had been applying to 43% of the death weight. The lesson is about retrieval, not about the
outbreak. Second, **the ledger finally spoke, and what it said is ambiguous**: the CFR rise is
equally consistent with deteriorating case ascertainment and with an epidemic turning over, and this
build cannot tell which — so it takes the direction and keeps the uncertainty. Third, **D6 alone
still accounts for essentially the whole of the case median's move**, the same concentration risk
flagged for six runs. Fourth, **the composition shift is the first genuinely new adverse structural
fact in weeks**: the epicentre has moved into the province WHO itself names as the worst performer
on contact follow-up, and a cumulative national ascertainment estimate cannot track that.

---

## 7. Main uncertainties

1. **p_bench remains the single most influential assumption.** Its supported range is 0.248 (B3f)
   to 0.50 (B3c in-ETC) — and to ~0.518 if X1's structural CFR per infection is taken literally —
   moving ρ_c from **0.472** to **0.639**. B3g is the best available anchor (species-matched,
   explicitly ascertainment-adjusted) but it is one paper on one 130-case outbreak. X1's structural
   CFR per infection, 30% 0.49–0.54, still implies essentially *no* CFR excess; if that were right,
   the CFR-ratio routes would be badly biased down and the true ρ_c would sit near 0.62–0.64. It is
   not adopted because X1's own limitations page says its posteriors largely track weakly-informed
   priors, but it remains the largest single risk to this estimate's direction.
2. **The CFR rise is ambiguous, and it is now the largest week-to-week risk on the case side.**
   p_obs broke a seven-week plateau and the M7 streams diverged (§4.5). If the case curve has simply
   turned over, the rise will unwind and ρ_c has been pushed down for an arithmetic reason; if case
   ascertainment is deteriorating, ρ_c has not been pushed down enough. The permitted evidence
   cannot separate them, and nothing in the repository or in any external source published by the
   cutoff resolves it.
3. **The composition shift into Nord-Kivu is new, adverse and unquantified at the level that
   matters.** DON632 puts Nord-Kivu ahead of Ituri on 21-day cases for the first time (671 vs 576)
   and gives it 57.4% of newly reported deaths, while naming it the lowest performer on contact
   follow-up (77% vs Ituri's 86% at DON630). S9 says the death:case ascertainment ratio differs
   between the provinces by ~1.25-fold but its estimate is unstable (OR 1.46, 95% CrI 0.99–2.14,
   ranging 1.46–2.54 across five cut-offs). A cumulative national estimate is being read across a
   system whose epicentre is moving.
4. **The unmeasured tail of `s` grows every week WHO does not publish a death-location split.** It
   is now 654 deaths over 18 days, 10.3% of the cumulative total, on top of the 1153-death
   interpolated gap — 28.5% on last run's definition. DON632 exists and matches the ledger on all
   four columns but publishes no split; DON633+ are verified absent. If the next split shows the
   out-of-centre share moving sharply, `s` and therefore ρ_d move with it (the lever runs
   0.704 → 0.729 over s ∈ [0.75, 0.566]).
5. **`q` and leg B still rest on S1's 72%, now 106 days old.** X23 re-measured alert
   *investigation*, not laboratory *confirmation*, which is why both moves were capped at +0.005.
   If the testing step actually tracked the investigation step, `q` would be nearer 0.85 and ρ_d
   nearer 0.755; if it did not move at all, ρ_d is overstated by ~0.002.
6. **X23's "~65%" sits 3.3 pp above DON630's deconvolved 0.6166 for an overlapping window.** It is
   a chart label with no numerator or denominator and possibly a wider death denominator, so it
   cannot settle the question — but if it is right about *confirmed* deaths, `s` is understated and
   ρ_d is overstated.
7. **`known/true` for deaths — the single largest unmeasured quantity in the whole build.** No
   source measures it. X1's `death_ascertainment` brackets it from above at seven vintages. Its span
   0.760–0.910 moves ρ_d 0.652 → 0.781. This week's +0.001 is a direction, not a measurement.
8. **D6 is one model and it still supplies essentially the whole of the case median's move.** Ten
   vintages: 2.242 → 2.204 → 2.226 → 2.250 → 2.027 → 2.071 → 1.977 → 2.056 → 2.051 → 2.118. Its
   vintage lag is now one day and its convergence is flat-to-better, which is why its weight rose —
   but a single external model driving the published centre is a standing concentration risk, and
   the +3.3% jump this vintage loosens the level-shift reading that justified narrowing it.
9. **Insecurity is still quantified only as a count of attacks.** X17's "at least 94 attacks on
   health care" has no denominator in contacts, cases or deaths, so it cannot be turned into a share
   and it moves no mean directly. DON632 restates insecurity as an active constraint on surveillance
   without quantifying it. If insecurity is degrading *detection* rather than just *follow-up*, both
   metrics are overstated.
10. **Denominator mismatch.** X1's denominator is *infections*; this task's is *symptomatic cases*.
    B14 (~25% asymptomatic) and B15 (3.3% seropositive asymptomatic contacts) bracket the adjustment
    far too loosely for a point correction, so none is applied beyond the pre-symptomatic part of
    the transit adjustment.
11. **The ledger is administratively volatile even if four fortnights have been quiet.** DRC
    published and withdrew 314 Ituri deaths (6.2% of the then-cumulative total) within days; ECDC
    still says review and harmonisation are continuing.
12. **D1b's first window clips again** (902 cases, 7.1%), assigning the upper bound ρ_c,w = ρ_d to
    the outbreak's least-ascertained phase. The residual bias is still **upward**, explicit and
    bounded.
13. **The funnel step cannot be separated into delay and never-confirmed** from the repository,
    which is why the census reading is a judgement rather than a measurement — and a suspect
    discharged as *negative* was never a missed case.
14. **No capture–recapture, no serosurvey, no line list** exists for this outbreak (S5 states this
    explicitly; X1's limitations page says "We do not have a line list, information on case
    definitions or reporting completeness"). Every number here is an indirect inference.
15. **The evidence-gathering blind spot is now closed on every named channel — which is itself a
    warning.** The DON channel is probed directly; the AFRO sitrep channel and the EPI-WIN channel
    were both opened this run after being declared unreadable. Two of those three yielded material
    that changed the estimate. There is no guarantee the set of named channels is complete.
16. **Signals the permitted evidence does not let me assess at all this run:** suspected cases never
    tested as a *rate* (the ledger's suspected columns are 122–147 days dark, and S1's 72% is the
    last reading of the testing step); zone-level ascertainment *levels* (S5: "no zone-specific
    ascertainment data"); abscondment rates from treatment centres (no source publishes them for
    this outbreak); and the current share of community deaths actually swabbed (S1's 49% SDB
    coverage is the last measurement, 15 weeks old).

*(Last run's uncertainty #5 — the unverified AFRO attribution — is **CLOSED**, and it was right.
Last run's #15 — the unretrievable AFRO channel — is **CLOSED** and restated as #15 above. Last
run's #4 — the census direction — is **resolved** in the direction that reduces risk. Last run's #2
— the growing tail of `s` — **worsened** and is restated as #4. New this run: #2 (the ambiguous CFR
rise) and #3 (the composition shift).)*

---

## 8. Self-check

`reasoning/code/underreporting_selfcheck_2026-12-08.py` — **423 checks run, 0 failed.** It does not
import the generator or the evidence script; it re-derives everything it needs from the CSV.

* `reporting_rate` ∈ (0,1], `underreporting_rate` ∈ [0,1), `underreporting_factor` ≥ 1 on **every**
  row and every column — checked individually, 114 range checks. ✔
* Per metric the three quantities are **the same distribution** under the monotone transforms, for
  the median and **every** bound, with the bounds swapping sides
  (`underreporting_rate[loX] = 1 − reporting_rate[hiX]`,
  `underreporting_factor[hiX] = 1 / reporting_rate[loX]`), within rounding. Rounding is done
  **once**, on `reporting_rate`, and the other two rows are derived from the rounded values, so the
  identity holds exactly at the printed precision. ✔ (e.g. cases: 1 − 0.707 = 0.293 and
  1/0.707 = 1.41; 1 − 0.407 = 0.593 and 1/0.407 = 2.46; deaths: 1/0.716 = 1.40.)
* Ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all six rows. ✔
* **6 data rows**, header matches the specification exactly (24 columns) and matches the
  2026-12-01 file's header, no `horizon` or `days_from_anchor` column, the same row ordering as the
  2026-12-01 file, no duplicate (metric, quantity) pair, rates to 3 dp and the factor to 2 dp **as
  printed**. ✔
* `forecast_date` = 2026-12-08, `country` = DRC, `anchor_date` = 2026-12-05 on every row, matching
  the **independently re-derived** anchor (12 758 / 6 332). ✔
* **Every arithmetic step in §4 is re-derived from the ledger by the self-check**, independently of
  the generator: the AFRO15 cross-walk (302 = D(08-23) − D(08-16)), the measured share 0.56623, the
  two-source base 0.57811, the DON619/622/625/630 cross-walks, the DON630 deconvolution (0.61661),
  the eight segment weights (summing to 6 332), `s` = 0.62506, confirmed/known = 0.849, the
  seven-reading follow-up level 82.44%, the follow-up ratio 0.94545, leg A = 0.743, the D6
  multiplier 2.1184× and its one-day vintage lag. ✔
* **Every current-outbreak figure traces to an in-repo file.** The three external row-level claims
  (ECDC 2026-12-01, DON632 2026-12-02, X1 2026-12-04) are each checked *against* the ledger, never
  imported into it; both provincial splits are checked to sum to the rows they belong to. Every web
  input is cited with URL and fetch date in §1.4–§1.6. ✔
* **Case/death difference justified:** ρ_c median 0.547 < ρ_d median 0.716, and the case factor
  1.83 > the death factor 1.40. Deaths are better ascertained because (a) death is the severe end of
  the spectrum that the CFR excess itself measures (M6), (b) ~57–71% of confirmed deaths are already
  community deaths, proving community deaths pass through the system at scale, and (c) X3 states
  deaths are "a more reliable indicator … given higher relative ascertainment of fatal outcomes".
  The two metrics moved in **opposite directions** this week and for **different reasons**: cases
  −0.006 (the delay-adjusted CFR broke its plateau, and X1's multiplier rose; the composition shift
  damages the case side more than the death side, per S9), deaths +0.005 (a verified primary
  document lowered `s` and a re-measured alert pipeline raised `q`). ✔
* The 2026-12-01 CSV is present, unmodified, and still publishes a case reporting-rate median of
  0.553. ✔
