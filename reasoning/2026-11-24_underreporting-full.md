# Underreporting (ascertainment) nowcast — 2026 Bundibugyo Ebola outbreak, DR Congo

**forecast_date 2026-11-24 · information cutoff 2026-11-24T01:00Z · country DRC · anchor_date 2026-11-20**

**Output:** `forecasts/underreporting/2026-11-24_full.csv` — 6 rows (2 metrics × 3 quantities), no
horizon columns. This is a **present-state nowcast** of the share of true cases/deaths that is
**never** reported as confirmed. It is *not* a four-week forecast of counts, and it is *not* the
reporting-delay (backfill) object, which is the separate late-reporting task: reports still in
transit count as **reported** here.

| metric | quantity | median | 50% | 90% |
|---|---|---|---|---|
| cases | reporting_rate | **0.552** | 0.492 – 0.615 | 0.410 – 0.716 |
| cases | underreporting_rate | **0.448** | 0.385 – 0.508 | 0.284 – 0.590 |
| cases | underreporting_factor | **1.81×** | 1.63 – 2.03 | 1.40 – 2.44 |
| deaths | reporting_rate | **0.713** | 0.644 – 0.775 | 0.539 – 0.850 |
| deaths | underreporting_rate | **0.287** | 0.225 – 0.356 | 0.150 – 0.461 |
| deaths | underreporting_factor | **1.40×** | 1.29 – 1.55 | 1.18 – 1.86 |

Implied for context (not published as counts): true symptomatic cases to 2026-11-20
≈ **21 294** (90% 16 434 – 28 723), i.e. ~9 530 never reported; true deaths ≈ **8 102**
(90% 6 798 – 10 710), i.e. ~2 330 never reported; implied true crude CFR **0.381** against the
reported **0.4910**.

**The headline of this run is that three consecutive runs widened a parameter on a premise that
was false.** Every run since 2026-10-27 recorded "no WHO DON has appeared after DON622" and
widened the confirmed/known leg for the growing unmeasured tail that supposedly implied. **WHO
DON 2026-DON625 was published on 2026-11-06** — ten days before the previous run's cutoff — and
carries a death-location split; **DON630** (2026-11-20) carries another. The cumulative
out-of-centre share `s` is rebuilt on **five** measured segments instead of three, the unmeasured
share of `s` falls **37.9% → 22.9%**, and the newest measured share is **3 days** stale instead of
25. The part that matters most is the score: the share the previous run had to **guess** over
2026-10-21 … 2026-11-14 (0.63693, carried from DON622) is now measured at **0.63921** — an error of
**+0.0023**. The *construction* was right; the *uncertainty attached to it* was too wide.
`CONF_KNOWN_SD` is therefore cut by more than it has ever moved (0.078 → 0.071). Against that, the
case side is pushed down by a worse external multiplier and by the first genuinely severe security
evidence of the outbreak.

---

## 1. Sources

### 1.1 In-repository — the only source of current-outbreak case and death figures

| File | Used for |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | The DRC daily series. Every case and death figure in this document is read from it. 182 rows, 2026-05-14 → **2026-11-20** |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance: the authoritative GitHub-mirror frontier per indicator, `insp_fallback` / `insp_gap_fallbacks` (SitRep-grid scrapes), `github_parser_conflicts`, `parser_preferred_dates` |
| `data/processed/outdated_INSP_reports.csv` | The superseded-SitRep ledger (5 entries, unchanged this run) |
| `scripts/underreporting_cfr_deconv_2026-09-15.py` | The **vetted** delay-adjusted-CFR estimator, imported **unmodified** (read only); only its three date constants are overridden |
| `forecasts/underreporting/2026-11-17_full.csv`, `reasoning/2026-11-17_underreporting-full.md` | The prior round, used as a prior and scored in §3. (No `prior_forecasts/` mount exists this round; the in-repo prior round serves that role) |

### 1.2 Data-quality findings this run

**(a) A second consecutive zero-day frontier gap.** All four live indicators run to **2026-11-20**
(C 11 762 / D 5 775 / R 3 240 / I 2 036), four days dark at `forecast_date`. The anchor row is
**mirror-carried**: the frontier gap is **0 days** for a second week. There is **no SitRep-grid
scrape row anywhere at or beyond the frontier** — the newest scrape row in the metadata is
2026-10-23 — and the standing `insp_fallback` entry (2026-11-20, SitRep **n.190**,
`https://insp.cd/sitrep-n190-mve-bdbv-20-11-2026/`) carries an **empty `values` dict**: the three
columns it was asked for are the long-dark suspected columns, so the grid scrape supplied nothing.

**(b) Sixth consecutive clean retrospective validation.** The 2026-11-17 run's anchor row
(2026-11-14) still reads **11 376 / 5 568 / 3 083 / 1 681 — identical in all four columns**. Every
intervening day (11-15 … 11-19) is mirror-carried too, and 2026-10-31 (10 467 / 5 103) and
2026-11-07 (10 920 / 5 323) are unchanged. No value anywhere in the series was revised.

**(c) The 314-death harmonisation episode has not repeated for a second fortnight.** The
2026-10-30 cell still reads **5058**, `github_parser_conflicts` still logs
`mirror 5058 vs scrape 5372 -> github_retained`, and 5372 − 5058 = **314**. **No new
mirror-vs-scrape conflict of any kind has been recorded since 2026-11-06.**

**(d) The isolation census stepped again and has now PERSISTED.** The census reads
**1681, 1681, 1743, 1743, 1722, 2079, 2036** over the last week — every reading since 2026-11-14 is
above 1600, against a fortnight-long level near 1 000 three weeks ago. Internal range 1.24× (2.58×
last run), so it is no longer *volatile*, it is *elevated*. The funnel ratio (census ÷ 7-day
confirmation rate) rose **25.80 d → 31.96 d** on confirmations that fell 65.1 → **63.7**/day.
Last run's uncertainty #4 said that if this persisted "it must be assigned a direction". §4.4 and
§4.7 assign one.

**(e) 2026-11-02 carries no row at all** and is interpolated onto the daily grid by the vetted
loader, as are eight earlier dates (2026-05-15/16, 06-12, 06-26, 06-28, 07-16, 07-28, 07-29).

**(f) Three independent external sources now match the repository row-for-row, on three different
rows.** ECDC's update of **2026-11-19** states DRC 11 504 confirmed cases, 5 630 deaths, 1 743
hospitalised in isolation and 3 142 recovered, "data up until 16 November" — **all four columns of
the repository's 2026-11-16 row**. **WHO DON630** states 11 613 / 5 678 / 3 148 as of 2026-11-17 —
**all three of the repository's 2026-11-17 row**, and the first time in this series that a WHO
primary source matches the ledger row-for-row. epiforecasts' stated denominator at its
**2026-11-20** cut-off, **11 762**, is exactly the **anchor row**. **No external count enters any
arithmetic** (evidence script §11).

**(g) The left-hand side of the funnel is still dark.** `national_cumulative_suspected_cases`
(270, 2026-08-04, **112 days**), `national_cumulative_suspected_deaths` (91, 2026-07-11, **136
days**), `national_suspected_cases_under_investigation` (13 393, 2026-08-04, **112 days**). The
"suspected cases never tested" signal therefore **cannot be assessed directly from the ledger**.

### 1.3 What the ledger says about itself, at the anchor

| Indicator | Value (2026-11-20) | Prior run (anchor 2026-11-14) |
|---|---|---|
| anchor confirmed cases / deaths | **11 762 / 5 775** | 11 376 / 5 568 |
| crude CFR | 5775 / 11762 = **0.4910** | 0.4895 |
| outcome-resolved share (D+R)/C | (5775 + 3240)/11762 = **0.7665** | 0.7605 |
| deaths / resolved outcomes D/(D+R) | 5775 / 9015 = **0.6406** | 0.6436 |
| suspect-isolation census | **2 036** (1681–2079 over 7 d) | 1 681 |
| funnel ratio (census ÷ 7-day confirmation rate) | **31.96 d** | 25.80 d |
| 7-day rates | **63.7 cases/day, 34.7 deaths/day** | 65.1 / 35.0 |
| incremental CFR, last 7 / 14 / 21 / 28 d | **0.5448 / 0.5351 / 0.5319 / 0.5154** | 0.5373 / 0.5116 / 0.5149 / 0.5242 |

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

Unchanged from the 2026-11-17 run. A targeted search on **2026-11-24** again found **no new BDBV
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
| **X1** | **epiforecasts, "Estimating the current size of the 2026 DRC Bundibugyo virus outbreak"**, dev build — <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/summary>, <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/national>, <https://epiforecasts.io/BVDOutbreakSize/dev/limitations> (**all fetched 2026-11-24**) | **Re-read at a NEW (eighth) vintage: data cut-off 2026-11-20, pages updated 2026-11-23 — the cut-off IS THIS ANCHOR, a ZERO-day vintage lag against five last run.** Verified: infections to date, reported and unreported, **30% 22 153–26 208, 60% 20 050–29 196, 90% 17 175–35 092**; **11 762** laboratory-confirmed cases by the cut-off; "roughly **1.5–3.0×** as many infections"; `p_drc_national` 30% **0.513–0.617**, 60% 0.458–0.688, 90% **0.371–0.799**; `death_ascertainment` 30% **0.878–0.914**, 60% 0.853–0.931, 90% **0.796–0.954**; `death_confirmation` 30% **0.36–0.45**, 90% 0.249–0.636; **structural CFR per infection median 51.8% (90% CrI 40.3–63.5%)**, 30% 0.49–0.54; **delay-corrected confirmed-case CFR 47.8% (90% CrI 44.7–51.1%)**. **Convergence (joint fit, much improved):** worst R-hat **1.02**, lowest bulk ESS **94**, lowest tail ESS **127**, **1 divergent transition** in 2000 draws; across all 12 fits the worst R-hat is **1.21** and the lowest bulk ESS **11** (both *worse* than last run's 1.11 / 23), but only the joint fit is held to the thresholds. Limitations (re-verified): "every estimate is a model-based extrapolation under strong assumptions, not a measurement"; most quantities "including nearly all delays, the case-fatality ratio, and the laboratory assumptions, rest on weakly-informed priors, often from other outbreaks" and "their posteriors largely track those priors"; "DRC ascertainment, the testing fraction, and specimens analysed per suspect are each a single value across the window … although ascertainment probably rose" |
| **X11** | **WHO Disease Outbreak News 2026-DON630**, published **2026-11-20**, DRC data as of 2026-11-17 — <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON630> (**fetched 2026-11-24**) | **NEW.** DRC **11 613** confirmed cases, **5 678** deaths (crude CFR 48.9%), **3 148** recoveries, **68 health zones** across **eight provinces** — all three count columns match the repository's 2026-11-17 row exactly. **Death location: "Of 720 deaths reported since 28 October, 452 occurred in communities and 268 in treatment centres"** (452/720 = 0.6278). Contact follow-up: "the average proportion of contacts seen daily over the previous 14 days was **81%**", below the 95% threshold; by province **Bas-Uélé 100%, Nord-Ubangi 99%, Haut-Uélé 86%, Ituri 86%, Nord-Kivu 77%, Tshopo 68%, Sud-Ubangi 63%**. Describes "**ongoing undetected transmission**", "challenges in early case detection", a "high proportion of deaths occurring in communities", especially among young children. The PHEIC was maintained on 18 November |
| **X10** | **WHO Disease Outbreak News 2026-DON625**, published **2026-11-06**, DRC data as of 2026-11-03 — <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON625> (**fetched 2026-11-24**) | **NEW TO THIS BUILD, BUT PUBLISHED BEFORE THE PREVIOUS RUN'S CUTOFF — see §3.** DRC 10 668 / 5 198 (crude CFR 48.7%). **Death location: "Of the 512 deaths reported since 21 October, 335 occurred in communities and 177 in treatment centres"** (335/512 = 0.6543). Contact follow-up: average daily proportion seen over the prior 14 days **86%**, with Haut-Uélé, Ituri, Tshopo and Nord-Kivu below threshold. The high community-death share "continues to highlight challenges in early case detection and timely access to appropriate care"; "critical funding gaps"; unsafe burial practices amplify transmission |
| **X12** | **WHO Director-General's opening remarks, THIRD IHR Emergency Committee meeting on BVD in DRC, 2026-11-17** — <https://www.who.int/news-room/speeches/item/who-director-general-s-opening-remarks-at-the-third-ihr-emergency-committee-meeting-on-bundibugyo-virus-disease-epidemic-in-the-democratic-republic-of-the-congo---17-november-2026> (**fetched 2026-11-24**) | **NEW, and the week's main qualitative evidence.** "**Two-thirds of confirmed deaths are still occurring outside of Ebola treatment centres**", which tells us "infections are being identified too late"; "Contact follow-up remains below target"; "**Insecurity is now one of the greatest obstacles to the response**" — an attack on Cantine-Aloya "killed 66 civilians, including three health workers", health facilities were "looted and burned", and "**more than 1000 contacts were lost to follow-up**"; two weeks earlier a nurse was killed and another health worker badly injured in Tshopo; "these incidents restrict humanitarian access … the virus can freely move while the response is restricted". Also: "At the start of the outbreak, **two laboratories** could test for the virus. Today there are **more than two dozen**"; "Between **400 and 500** new cases are still reported every week"; children are "more than a quarter of confirmed cases and one third of deaths"; "Rapid transmission has been halted in most of the early epicentres" but "the outbreak is still expanding in some areas". **Makes NO under-ascertainment multiplier statement**, so X3's "three- to four-fold" is not replaced |
| **X8** | **ECDC, public-health event 2026-EIP-00026, update dated 2026-11-19 (DRC data as of 17 November, case data up until 16 November)** — <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-11-19> and the event listing <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026> (**fetched 2026-11-24**) | DRC 11 504 confirmed cases / 5 630 deaths; 1 743 hospitalised in isolation; 3 142 recovered — **all four of the repository's 2026-11-16 row**. **68 of 178 health zones** across **eight provinces**. Provincial split: Ituri 7 911 cases / 3 738 deaths (**68.8%** of cumulative cases, down from 69.1%), Nord-Kivu 2 925/1 623, Haut-Uélé 532/229, Tshopo 108/33, Bas-Uélé 13/4, Nord Ubangi 10/1, Sud-Kivu 3/1, Sud Ubangi 2/1. **"81.6% of identified case contacts were under follow-up in the affected provinces."** Judgement unchanged: "it is likely that the outbreak in DRC is larger than currently reported in terms of the number of affected cases/areas"; community transmission ongoing; "Data reported by DRC on confirmed cases and deaths are under continuous review and harmonisation". **No count from it enters any arithmetic.** No ECDC entry exists after 2026-11-19 (the `/2026-11-20` and `/2026-11-23` pages return HTTP 404) |
| **X7** | WHO DON **2026-DON622**, published 2026-10-23, DRC data as of 2026-10-20 — <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON622> (fetched 2026-10-27) | "Of the **482 deaths** reported since the 8 October update, **307 occurred in communities and 175 in treatment centres**" (307/482 = **0.6369**). "**30 130 contacts** … under follow-up across six provinces", "**24 017 were seen in the previous 24 hours**, a follow-up rate of **79.7%** against a required threshold of **95.0%**". The 30 130 is the denominator of the security share in §4.7 |
| **X4** | WHO DON **2026-DON619**, report date 2026-10-08 — <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON619> (fetched 2026-10-13) | "**264 of the 372 reported deaths occurred in communities** and 108 in treatment centres" (264/372 = **0.7097**). Contact follow-up 80.4% |
| **X3** | WHO, "Second meeting of the IHR Emergency Committee …", 2026-08-28 — <https://www.who.int/news/item/28-08-2026-second-meeting-of-the-ihr-emergency-committee-on-the-epidemic-of-ebola-bundibugyo-virus-disease-in-the-democratic-republic-of-the-congo---meeting-report> (fetched 2026-10-06) | "substantial under-ascertainment may be occurring, with the true number of infections potentially **three- to four-fold higher**"; "**Deaths are considered a more reliable indicator of epidemic growth, given higher relative ascertainment of fatal outcomes**"; "only approximately **20% of BVD cases being identified through the follow up of listed contacts**". **A third EC meeting HAS now happened (X12, 2026-11-17) but its full report and temporary recommendations were "to be issued in the coming days" and do not exist at this cutoff**, so X3's multiplier statement is still the latest, now thirteen weeks old |
| **X5** | Kenya MoH / WHO AFRO — first imported BVD case confirmed 2026-10-06; X12 reports nine Kenyan cases including two deaths, and one imported case in Nigeria | **Qualitative only, n small.** The Kenyan index case became symptomatic in DRC, travelled, and was confirmed only after death abroad — one concrete instance of a symptomatic BDBV case leaving DRC without entering its confirmed column. Shades D5 leg A; moves nothing by itself |
| **X2** | WHO DON 2026-DON618, 2026-09-25 | "**83.4%** of identified contacts were successfully monitored … 26 980 of 32 342"; "**conflict, insecurity, displacement, and limited access to basic services**" |
| S1 | Kabasele D., Meyer E., Kabore I., et al., *MMWR* 2026;75:554–556, published 2026-09-10, **indicators as of 2026-08-21** — <https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm> (fetched 2026-09-29) | "**10.6 contacts identified per confirmed case (target ≥20)**"; new cases previously known as contacts **15%–20% (target >90%)**; alerts investigated within 24 h **83%**; "**Laboratory testing was performed for 72% of validated alerts (target >90%)**"; "**59%** of confirmed Ebola deaths are occurring **outside an ETU** (target = 0%)"; "**49%** of affected health zones had at least one **SDB team**". **Now thirteen weeks old** |
| S2 | WHO DON 2026-DON602, 2026-05-16 | "a critical **four-week detection gap**"; "**a large number of community deaths** … potentially associated with unsafe burial practices"; 273 403 displaced persons in Ituri |
| S3 | WHO DON 2026-DON617, 2026-09-10 | "**85.3%** … 21 359 of 24 719 contacts seen"; restricted healthcare access in "mining communities, informal settlements and sites for internally displaced persons" |
| S4 | Fujiwara S., Nishiura H., *New Microbes New Infect* 2026;72:101811 | R₀ from suspected **and** confirmed **3.26** vs **8.90** from confirmed only; "the actual incidence is **substantially greater than reported count**"; RT-PCR capacity "as small as **40 testing per day**" by early June 2026 |
| S5 | Verheyden J.G.L., et al., medRxiv 2026.08.19.26360792 v2 | "**no zone-specific ascertainment data** with which to test this directly" |
| S6 | Mooring E.Q., et al., *MMWR* 2026;75(22):285–289 | "the true number of BVD deaths … is **unknown**. Some deaths from BVD **might not have been confirmed**" |
| S8 | Al Jazeera, "Africa CDC says Ebola outbreak in DR Congo still not under control", 2026-11-15 — <https://www.aljazeera.com/news/2026/11/15/africa-cdc-says-ebola-outbreak-in-dr-congo-still-not-under-control> (surfaced 2026-11-24) | **Qualitative context only.** Corroborates X12's "still expanding in some areas"; contributes no number |
| S7 | *Cureus* editorial, July 2026 | "contact follow-up in Ituri province is only 21%". **Recorded as a conflict with the national figures, not used** |

**Abstentions and non-use, recorded this run.**
(i) **The previous runs' abstention "no WHO DON after DON622" was FALSE** — see §3. This run located
DON625 and DON630 by searching the DON item space directly rather than by the WHO DON listing page,
which returns "Unfortunately we don't have any results matching your criteria" and lists nothing.
(ii) **The third IHR Emergency Committee met on 2026-11-17** (X12) but its **meeting report and
temporary recommendations do not exist at this cutoff**. X3's "three- to four-fold" therefore
stands as the latest EC under-ascertainment statement and is **not** given its own route (it would
double-count X1); it enters only as the upper-edge reference in the D6 sensitivity grid.
(iii) **No new BDBV CFR study, serosurvey or capture–recapture analysis** of any kind.
(iv) **A WHO AFRO weekly sitrep could not be used.** The AFRO publications listing returns
inconsistent report numbering across fetches (it now dates report 25 to 1 November and report 26 to
7 November, whereas last run's read put report 25 at 7 November). A search snippet attributes to an
**August** AFRO sitrep the figures "302 confirmed deaths in the last seven days, including 171
(56.6%) in the community" — which, if true, would argue `S_EARLY_UPLIFT` is **too high** — but the
primary PDF would not decode when fetched, so **the figure is not used**, exactly as this build's
own rule about single unreplicated readings requires. It is carried as uncertainty #5.
(v) From X1 only the **ratio** enters the arithmetic. Its `p_drc_national`, `death_ascertainment`,
`death_confirmation`, structural CFR and delay-corrected CFR enter only as **controls**.
(vi) X11's "452 of 720", X10's "335 of 512", X7's "307 of 482", X4's "264 of 372" and S1's "59%"
are **composition shares**; the contact-follow-up readings are **percentages**; X12's "1000
contacts lost" over X7's "30 130 contacts under follow-up" is a **contact-pool share**; X3's "20%"
is a **route share** — **no external count enters any cumulative total**. §4.3 uses the
repository's own confirmed-death column to validate every DON denominator.
(vii) The preprints.org cascade preprint (202609.0256) and the Lancet ID Ituri stochastic-modelling
study remain **HTTP 403** and contribute nothing, as in every run since 2026-10-06.

### 1.7 Analysis scripts (this run)

| Script | Purpose |
|---|---|
| `reasoning/code/underreporting_evidence_2026-11-24.py` | Provenance audit; **independent derivation of `anchor_date` from the CSV text**; validation of every previous run's anchor; the M1 delay-adjusted CFR with the full delay / post-mortem / κ / free-delay-back-calculation battery; the M4 window decomposition; the M7 multi-stream test; the funnel ratio; the in-transit pool; the dark-indicator census; a monotonicity audit; **§9 the FOUR-DON death-location cross-walk and the DON630-vs-DON625 deconvolution**; **§9b the score of the previous run's carried tail share**; §10 the 2026-10-30 harmonisation event; §11 external row-level corroboration (ECDC, WHO DON630, X1); §12 the ten-reading ECDC contact-follow-up series plus WHO's separate series and DON630's provincial spread; **§13 the security contact-loss share**; **§14 the direction assignment for the isolation census**. Imports `scripts/underreporting_cfr_deconv_2026-09-15.py` **unmodified** and overrides only its three date constants |
| `reasoning/code/underreporting_nowcast_2026-11-24.py` | 400 000-draw Monte Carlo (seed 20261124). Every judgement call is a named, documented constant in its PARAMETERS block. **Writes the CSV** and prints the leg-1 and leg-A arithmetic and the sensitivity grid reproduced in §5 |
| `reasoning/code/underreporting_attrib_2026-11-24.py` | Attribution: the identical combination under last run's parameters on last run's data, last run's parameters on **this** run's data, and this run's parameters on this run's data, plus six one-at-a-time swaps and six counterfactuals (§6) |
| `reasoning/code/underreporting_selfcheck_2026-11-24.py` | **507** automated validity / coherence / schema / precision / provenance checks on the output CSV — all pass (§8). It does not import the generator |

Run with `/usr/local/bin/python3.13` (numpy 2.5.3, scipy 1.18.1 — scipy was installed into the
interpreter this session; the vetted estimator needs it). No file outside
`forecasts/underreporting/`, `reasoning/code/` and this document was created or modified. No `git`
command was run.

---

## 2. Frame

* `forecast_date` = **2026-11-24**; information cutoff **2026-11-24T01:00Z**; nothing published
  after it is used.
* Country = **DRC** only. Other countries enter only through the spillover forecast. (The Kenyan
  and Nigerian cases X5 are used only as qualitative evidence about *DRC* case detection.)
* **`anchor_date` = 2026-11-20**: the latest date on or before the cutoff on which the DRC series
  reports either cumulative confirmed cases or deaths. On that date it reports both, and it is also
  the series end. `anchor` = **11 762 confirmed cases, 5 775 confirmed deaths**. Derived from the
  CSV text by the evidence script and re-derived independently by the self-check script.
* **Target.** Of all true BDBV cases (by symptom onset) and deaths (by date of death) in DRC up to
  2026-11-20, whether or not ever tested, the fraction **ever** reported as a confirmed case or
  confirmed death — *including reports that arrive after the anchor*. Cases and deaths still in
  transit through the funnel are **not** underreporting here; they belong to the late-reporting task.
* **"True cases"** means symptomatic BDBV disease meeting the case definition. Asymptomatic and
  paucisymptomatic infection is deliberately excluded (§4.7, uncertainty #10).

---

## 3. Evaluation of the 2026-11-17 forecast against what has since been reported

Ascertainment is never directly observed, so "evaluation" means: did the ledger's subsequent
evolution behave as that run's reasoning said it would, and were its stated premises confirmed?

| The 2026-11-17 run said | What the ledger / the literature now shows | Verdict |
|---|---|---|
| **"No WHO DON has appeared after DON622 (searched 2026-11-17; DON623/624/625 do not exist)"** — a third consecutive week of this abstention, used to widen `CONF_KNOWN_SD` | **DON625 was published 2026-11-06**, ten days before that cutoff, and carries a death-location split (335 of 512 in communities). **DON630** has since followed (2026-11-20, 452 of 720). Three consecutive runs widened a parameter on an absence that was not real | **FALSIFIED — a search failure, not a data failure.** `s` is rebuilt on five measured segments; the unmeasured share falls 37.9% → **22.9%**; `CONF_KNOWN_SD` is cut 0.078 → **0.071** |
| "the 2026-10-21 … anchor tail (881 deaths) carries DON622's **0.6369**, the nearest measured share" — the largest single unmeasured judgement in the death build | **Now measurable.** Over exactly that ground (2026-10-21 … 2026-11-14, 881 deaths) the two new reports give **0.63921**. The error is **+0.00228**, i.e. **0.36% relative** | **CONFIRMED, and quantitatively.** The carried-forward rule has been tested once and held; this is one of the three named components of the sd cut |
| "the contact-follow-up episode … what the episode established is that this indicator is noisy, not that the funnel is sound"; leg A re-raised to 0.746 on the four post-dip readings | A tenth reading arrived: ECDC 2026-11-19 **81.6%**. The five post-dip readings now average **82.16%** against last run's four-reading **82.30%** — the level is stable. WHO's separately defined indicator independently reads **81%** at DON630 | **CONFIRMED.** Leg A's follow-up multiplier barely moves (ratio 0.94381 → 0.94220) |
| uncertainty #4: "If [the census] persists at ~1 500+ with confirmations still flat, next week it **must** be assigned a direction" | **It persisted and grew**: 1681, 1681, 1743, 1743, 1722, 2079, 2036, with confirmations 65.1 → 63.7/day and the funnel ratio at **31.96 d** | **FIRED.** §4.4 and §4.7 assign the direction to **delay**, not to never-confirmed, on three co-moving streams |
| uncertainty #3: "D6 … has a demonstrated downward DRIFT … three consecutive downward readings is no longer noise"; the non-X1 spread component raised to 0.165 | **The drift premise broke.** The eighth vintage reads **2.0558×**, **+4.0%**. The series 2.242 → 2.204 → 2.226 → 2.250 → 2.027 → 2.071 → 1.977 → 2.056 now reads as a **level shift** in late October from ~2.23 to ~2.03 with noise (log-sd of the last four vintages 0.021). Its vintage lag fell **5 d → 0 d**; its joint-fit convergence improved on every diagnostic (R-hat 1.05 → **1.02**, bulk ESS 34 → **94**) | **PARTLY FALSIFIED** → the non-X1 component is cut 0.165 → **0.140**, total log-sd 0.272 → **0.258**, and D6's weight is raised 0.24 → **0.25** on the lag and convergence |
| uncertainty #1: "the ρ_d cross-check bracket has closed … inverting the identity gives 0.822 via D4 and 0.746 via D6 against the D2 build's 0.716 … ρ_d is probably on the low side" | The D6 inversion has come **down to 0.718** against the D2 build's **0.713** — a gap of 0.005, against 0.030 last week. The D4 inversion is unchanged at 0.823 | **LARGELY RESOLVED.** The identity-based cross-check and the mechanistic build now essentially agree; the implied bias on ρ_d is no longer material (§5) |
| "known/true raised 0.838 → 0.840 … the two that still point down (`death_confirmation`, continuing geographic diffusion) are the two that bear most directly on whether a death is ever recognised" | **`death_confirmation` reversed**, 30% 0.356–0.443 → **0.36–0.45**, ending three downward vintages. **Diffusion continues**: Ituri 69.1% → **68.8%**. And a new, severe negative appeared: X12's security escalation | **Mixed** → known/true **cut 0.840 → 0.837**: −0.004 for the security escalation and the diffusion into worse-followed provinces, +0.001 for `death_confirmation` and the falling out-of-centre share |
| "P_OBS_LOGIT_SD cut to 0.180 … the back-calculation span narrowed, 0.499–0.519" | p_obs 0.5003 → **0.5010**; the joint MLE agrees to **four decimals** for a **sixth** run (κ̂ 0.5884); the expanding window again spans **0.0016** over seven readings; X1's independent delay-corrected CFR moved **closer** (47.4% → 47.8%, gap 2.6 → 2.3 pp). But the back-calculation span **widened**, 0.501–0.524 (0.023) | **Mostly confirmed, one premise reversed** → `P_OBS_LOGIT_SD` **held** at 0.180 |
| uncertainty #12: "D1b's first window CLIPS again … the residual bias is upward" | **The clip is inactive.** The 28-day grid re-cut to 2026-06-06 … 07-03, where p_obs,w = **0.4039 > p_bench 0.370**, so no window clips for the first time since 2026-09-22 | **CHANGES FORM, does not close:** the re-cut **drops** the 488 cases before 2026-06-06 (4.1% of the cumulative total), the outbreak's least-ascertained, so D1b is still biased **up**, now by omission rather than by clipping |

**What changed as a result.** (i) **`CONF_KNOWN_SD` cut 0.078 → 0.071**, the largest move this
parameter has made, in three named components (§4.3). (ii) **`KNOWN_TRUE_MEAN` cut 0.840 → 0.837**
on the security escalation and the diffusion, partly offset. (iii) **D6 re-read at 2.0558× with
log-sd 0.258** and its weight raised 0.24 → 0.25, the 0.01 taken from D1. (iv) **D5 leg A lowered
0.746 → 0.743** by the same follow-up formula plus **one new named security multiplier**. (v)
**`RHO_D_SHOCK_SD` cut 0.097 → 0.095.** (vi) `P_OBS_LOGIT_SD`, p_bench, `s`'s construction and
centre, `q`, D4, D5 leg B, the transit adjustment and `RHO_C_SHOCK_SD` are **held**, with reasons
in §4.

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

**Why it is not just reporting delay.** The naive crude CFR 5775/11762 = 0.4910 understates the
CFR among *resolved* cases because deaths among recent cases have not yet happened or been
reported. The M1 (Nishiura) estimator corrects exactly that: with the B1 hospitalisation→death pmf
(mean 4.2 d, sd 6.4 d), the known-outcome fraction is **u_T = 0.9799**, so

> p_obs = (D/C)/u_T = 0.4910 / 0.9799 = **0.5010**.

Delay is therefore *removed* before any ascertainment inference, which is what keeps this task
separate from the late-reporting task.

**Corroboration of p_obs.**

| Control | Value | Reading |
|---|---|---|
| Nishiura M1 at the anchor | **0.5010** | the applied value |
| Joint deaths+recoveries Poisson MLE (κ̂ = 0.5884) | **0.5010** | agrees to **four decimals**, a **sixth** consecutive run |
| Free-delay Poisson back-calculation, eight windows | θ ∈ **0.501 – 0.524**, identified in **7 of 8** | **brackets** the estimate; span **0.023** (0.020 last run — *wider*) |
| Mirror-frontier control | **= the applied value** | the frontier *is* the anchor; the control collapses into the estimate |
| Same estimator at last run's anchor (2026-11-14) | **0.5003** | reproduces the 2026-11-17 publication exactly |
| Delay-pmf battery | 0.4964 (fast 2.5/4.0) – **0.5010** (central) – 0.5147 (slow 9.0/5.0); onset-basis 7.5/6.8 → 0.5101 | spread ±0.010 |
| Post-mortem-confirmation mixture, φ = 0.2 / 0.35 / 0.5 | 0.4992 / 0.4978 / 0.4964 | at most −0.005 |
| Expanding window, last seven readings | 0.5003 (11-14) → 0.4998 → 0.5001 → 0.5007 → 0.5008 → 0.5014 → **0.5010** | range **0.0016** |
| X1's independent delay-corrected confirmed-case CFR | **47.8% (90% CrI 44.7–51.1%)** | centre 2.3 pp **below** (2.6 pp last run), interval covers |

`P_OBS_LOGIT_SD` **held at 0.180**: two narrowing considerations (a second zero-gap week, a sixth
four-decimal MLE agreement, X1 moving closer) against one widening one of comparable size (the
back-calculation span widened to 0.023, with the 4-week window reading 0.524).

**The benchmark.** p_bench ~ Beta(mean **0.370**, sd **0.082**) — the BDBV CFR that *complete*
ascertainment would show. The mean rests on **B3g**, the only ascertainment-adjusted BDBV CFR
(0.314 pre-intervention, 0.251 post, ~15% under-ascertainment), which pools the two primary BDBV
investigations at (39+34)/((116+62)/0.85) = **0.349** rather than their uncorrected 73/178 = 0.410;
it is held up from there by B3c's in-ETC 0.50 and B3f's +3.8 pp/day diagnostic-delay coefficient,
and kept near the case-weighted pool rather than the outbreak-level pools (B3d 0.328, B3e 0.34,
B3f 0.248). **Held for an eighth run**: no new BDBV CFR evidence of any kind exists.

**The identity (M2, generalised).** Russell's form assumes perfect death ascertainment; here

> **ρ_c = ρ_d · p_bench / p_obs**, with p_bench/p_obs = 0.370/0.5010 = **0.7385**.

At the drawn medians this route gives **D1 = 0.514** (50% 0.422–0.617; 90% 0.308–0.785).

### 4.2 D1b — the same identity per 4-week window (→ **cases**)

Applying one cumulative cCFR to 25 weeks assumes ascertainment was constant; B6 measured the
opposite. The identity is therefore applied per 4-week window and recombined as a **true-case-
weighted harmonic mean**, which is what "reported ÷ true" means for a cumulative total.

| window | ΔC | p_obs,w | ρ_c,w/ρ_d |
|---|---|---|---|
| 2026-06-06 … 07-03 | 1040 | **0.4039** | **0.9161** (no clip) |
| 2026-07-04 … 07-31 | 2146 | 0.5736 | 0.6451 |
| 2026-08-01 … 08-28 | 2271 | 0.5387 | 0.6869 |
| 2026-08-29 … 09-25 | 2044 | 0.4702 | 0.7870 |
| 2026-09-26 … 10-23 | 1887 | 0.5085 | 0.7276 |
| 2026-10-24 … 11-20 | 1886 | 0.5118 | 0.7229 |

Harmonic recombination = **0.7242** (clipped and unclipped are identical — **no window clips this
run**, the first time since 2026-09-22). The cumulative form (D1) is 0.7385, so D1b sits **1.9%
below D1**.

**Uncertainty #12 changes form rather than closing.** The clip that biased this route up in every
previous run is gone, but the 28-day grid now starts at 2026-06-06 and the **488 cases before it
(4.1% of the cumulative total) are dropped entirely**. Those are the outbreak's least-ascertained
cases — S2's "critical four-week detection gap", S4's ~40 tests/day. Omitting them biases D1b **up**
in exactly the direction the clip used to. The remedy is *not* to shift weight to D1, which applies
no ascertainment-drift correction at all, so the D1/D1b pair keeps a combined weight of 0.43 and
the bias is carried as a stated uncertainty.

At the drawn medians, **D1b = 0.503** (50% 0.414–0.599; 90% 0.302–0.733).

### 4.3 D2 — community deaths, unsafe burials, the confirmed-only ledger (→ **deaths**)

ρ_d is built mechanistically as Gibbons' two legs:

> ρ_d = (confirmed / known) × (known / true), then a logit-scale structural shock.

**Leg 1 — confirmed/known.** Deaths inside a treatment centre are confirmed by construction. With
`s` = the share of **confirmed** deaths occurring **outside** a centre, `q` = P(a known
out-of-centre death is **ever** confirmed) and `a` = the centre share of **known** deaths,

> (1−a)q / (a + (1−a)q) = s  ⟹  a = q(1−s)/(s + q(1−s)),  confirmed/known = a + (1−a)q.

`s` is a **confirmed-death-weighted cumulative** average. Its **weights are the repository's own
confirmed-death increments**; only the **shares** are external. All four DON denominators are
cross-walked against the repository's confirmed-death column (evidence §9):

* D(2026-10-06) = 4205; 4205 − 372 = **3833** = D(2026-09-24) → DON619's window, **exact**;
* D(2026-10-20) = 4687; 4687 − 482 = **4205** = D(2026-10-06) → DON622's window, **exact**;
* DON625 says 512 deaths "since 21 October"; the ledger's own D(2026-11-03) − D(2026-10-20) =
  **511** — off by **1**;
* DON630 says 720 deaths "since 28 October"; the ledger's own D(2026-11-17) − D(2026-10-27) =
  **718** — off by **2**.

**DON630's window overlaps DON625's**, so it is deconvolved rather than used raw:

> overlap (2026-10-28 … 11-03) = D(11-03) − D(10-27) = **238** deaths
> community in the overlap, at DON625's measured share = 238 × 0.65558 = **156.0**
> residual (2026-11-04 … 11-17) = 718 − 238 = **480** deaths; community = 452 − 156.0 = **296.0**
> ⟹ derived share for 2026-11-04 … 11-17 = 296.0/480 = **0.61661**

| segment | confirmed deaths | share | source |
|---|---|---|---|
| start … 2026-08-21 | 2606 | **0.6200** | S1's 0.59 + a named `S_EARLY_UPLIFT` of 0.03 |
| 2026-08-22 … 2026-09-24 | 1227 | **0.66484** | **unmeasured** — midpoint of 0.6200 and 0.70968 |
| 2026-09-25 … 2026-10-06 | 372 | **0.70968** | measured, DON619 |
| 2026-10-07 … 2026-10-20 | 482 | **0.63693** | measured, DON622 |
| 2026-10-21 … 2026-11-03 | **511** | **0.65558** | **measured, DON625 — NEW** |
| 2026-11-04 … 2026-11-17 | **480** | **0.61661** | **derived from DON630 — NEW** |
| 2026-11-18 … 2026-11-20 | 97 | **0.61661** | **unmeasured** — carries the DON630 residual (3 days) |
| **total** | **5775** | **s = 0.63953** | (prior run 0.6400) |

Then with **q = 0.77** (S1's measured 72% of validated alerts laboratory-tested, shaded **up** by
0.05 because the target is *ever* confirmed and fatal alerts attract post-mortem swabbing, shaded
**down** from anything higher by S1's 49% SDB coverage and B13's 1.73× insecurity odds of an
unsuccessful burial; **held**, and now **thirteen weeks** stale):

* a = 0.77 × 0.36047 / (0.63953 + 0.77 × 0.36047) = 0.27756 / 0.91709 = **0.30266**
* confirmed/known (mechanistic) = 0.30266 + 0.69734 × 0.77 = **0.83961**
* blended 0.75 / 0.25 with the mature-response analogue **0.878** = **0.84921**
* published centre = 0.84921 − 0.005 = **0.844** (unchanged for a fifth run, re-derived each time)

**sd CUT 0.078 → 0.071** — a −0.007 move against weekly moves of ±0.001 to ±0.003 in every previous
run. Three named components, all pointing the same way:

1. **−0.004 COVERAGE.** The share of cumulative confirmed deaths in **unmeasured** segments fell
   37.9% → **22.9%** (1324 of 5775: the 1227-death interpolated gap plus a 97-death, three-day
   tail). The three previous runs each widened this leg for the opposite reason; the whole of that
   accumulated widening is released, and then some, because coverage is now better than it was when
   the widening began.
2. **−0.002 STALENESS.** The newest **measured** share is **3 days** stale at the anchor, against
   25 days last run.
3. **−0.001 VALIDATION.** Evidence §9b scores the share the previous run had to guess. It carried
   DON622's **0.63693** across 881 deaths (2026-10-21 … 11-14); the two new reports now measure
   that same ground at **0.63921** — an error of **+0.00228**, 0.36% relative.

**Not released, which is why the cut stops at 0.071:** `q = 0.77` is a shaded judgement, thirteen
weeks unmeasured, and the single largest contributor to this leg's spread; `S_EARLY_UPLIFT` is a
judgement applied to 2606 deaths (45% of the weight) and this run found an unverified secondary
attribution pointing the other way (uncertainty #5); ECDC still says DRC data are "under continuous
review and harmonisation"; and the two new DON denominators are off the ledger by 1 and 2 deaths,
so even the measured shares are not exact.

**Leg 2 — known/true, cut 0.840 → 0.837 (sd 0.084 held).** Deaths that never generate any alert
at all.

* **DOWN (−0.004), and this is the week's main new qualitative evidence.** X12 escalates the
  security picture in terms no previous source used: "Insecurity is now one of the greatest
  obstacles to the response"; an attack on Cantine-Aloya "killed 66 civilians, including three
  health workers"; health facilities were "looted and burned"; "more than 1000 contacts were lost
  to follow-up"; a nurse was killed in Tshopo two weeks earlier; "these incidents restrict
  humanitarian access … the virus can freely move while the response is restricted". B13 quantifies
  the burial consequence: insecurity raises the odds of an **unsuccessful** burial **1.73×
  (1.47–2.03)**. A death in a zone the response cannot enter is the paradigm case of a death that
  never generates an alert. DON630 adds the provincial follow-up spread — **Sud-Ubangi 63%, Tshopo
  68%, Nord-Kivu 77%** against Ituri 86% — and Nord-Kivu is the fastest-growing province, so the
  diffusion is **into** the worst-followed ground. Ituri's share of cumulative confirmed cases fell
  again, 69.1% → **68.8%**.
* **UP (+0.0005).** X1's `death_confirmation` eased up, 30% 0.356–0.443 → **0.36–0.45**, **ending
  three consecutive downward vintages** — the second of the two signals behind the 2026-11-10 cut
  has now reversed as well. `death_ascertainment` is flat (0.879–0.916 → 0.878–0.914); it still
  sits **above** this build and is still **not** used as an input.
* **UP (+0.0005).** The measured out-of-centre share fell across the two newest windows
  (0.65558 → 0.61661): more of the people who die are dying inside the formal system, which is a
  detection improvement at the same margin.

Held up structurally by X3's "Deaths are considered a more reliable indicator of epidemic growth,
given higher relative ascertainment of fatal outcomes", and by the fact that ~62–71% of *confirmed*
deaths are community deaths — which proves community deaths reach and pass through the system at
scale rather than vanishing. X12's "two-thirds of confirmed deaths are still occurring outside of
Ebola treatment centres" independently corroborates the level of `s` (0.640) to within rounding.

**Net −0.003.** There is still **no direct measurement** of this quantity, which is why its sd
stays the widest in the build.

**Structural shock `RHO_D_SHOCK_SD` cut 0.097 → 0.095** — the provenance of the *counts* is now
corroborated by three independent external sources on three different ledger rows: ECDC matches the
2026-11-16 row in all four columns; WHO DON630 matches the 2026-11-17 row in all three count
columns (a WHO primary source matching row-for-row for the first time in this series); X1's
denominator is exactly the anchor row. Add a zero-day frontier gap for a second week, a sixth clean
retrospective validation, and no new mirror-vs-scrape conflict for a second fortnight. The cut is
only 0.002 because ECDC still repeats that DRC data are "under continuous review and
harmonisation", which is a standing property of the ledger rather than a resolved event.

**Result: ρ_d median 0.713** (50% 0.644–0.775; 90% 0.539–0.850) → factor **1.40** (90% 1.18–1.86).

### 4.4 D3 — funnel pressure, testing backlog, contact-tracing gaps, access (shape the shocks)

Not a route of its own; it sets the structural shocks and bounds D5.

* **Contact follow-up — now ten readings, and stable.** ECDC: **87.2 (10-30) → 84.0 → 83.9 → 82.7
  → 69.8 (11-09) → 79.7 → 85.5 → 80.9 → 83.1 → 81.6 (11-19)**. The 69.8% still sits **5.79 sd**
  below the mean of the other nine (83.2%, sd 2.3 pp). The robust level is the mean of the **five**
  post-dip readings, **82.16%** (82.30% on four last run). WHO's separately defined "proportion of
  contacts seen daily over the previous 14 days" reads **80.4 → 79.7 → 86 → 81%** across DON619,
  622, 625 and 630 — an independent series landing on the same level. X3 remains the bound on how
  much this can matter: only ~**20%** of cases are identified through follow-up of listed contacts.
* **Suspected cases never tested.** S1's 72% of validated alerts laboratory-tested (target >90%) is
  the only measurement, and it is thirteen weeks old. The ledger's own suspected-case columns have
  been dark for 112–136 days, so **this signal cannot be re-measured from the repository** —
  recorded as a limitation, not estimated. X12's "two laboratories at the start … more than two
  dozen today" is a capacity statement, not an alert-completion rate.
* **In-repo proxy — the census step has persisted, and is given a direction.** Census ÷ 7-day
  confirmation rate: 15.61 (11-07) → … → 25.80 (11-14) → 26.62 → 26.41 → 24.45 → 24.96 → 31.03 →
  **31.96 d** at the anchor, on a census of 1681, 1681, 1743, 1743, 1722, 2079, **2036** while
  confirmations fell 65.1 → 63.7/day. Three independent readings bear on the direction (evidence
  §14): **(a)** testing capacity has gone from two laboratories to more than two dozen (X12), so a
  pure testing-*throughput* bottleneck is less likely than it was; **(b)** the measured out-of-centre
  death share **fell**, 0.65558 → 0.61661, i.e. the in-centre share rose 0.3444 → 0.3834; **(c)**
  recoveries accelerated sharply over the same fortnight, **16.6 → 24.4/day (+47%)**. Under M7,
  (a), (b) and (c) move together and all three read as **more people entering and being managed
  inside the formal system**, not as alerts failing to be confirmed. **Direction assigned: the
  census step is predominantly a DELAY signal — the late-reporting task's object — and not a
  never-confirmed signal.** Consequences in §4.7.
* **Access and insecurity — materially worse.** X12 (above) is the strongest statement on this in
  the outbreak to date. Earlier: X2's "conflict, insecurity, displacement, and limited access";
  X3's "some affected areas remain outside government control"; S3's mining communities, informal
  settlements and IDP sites; S2's 273 403 displaced in Ituri. B13 quantifies the burial consequence.
* **Count harmonization.** ECDC still says DRC data are "under continuous review and harmonisation",
  but the one concrete episode (+314 then −314 Ituri deaths) has **not repeated in eighteen days**.
  Carried in `CONF_KNOWN_SD` and in both shocks.

### 4.5 The M7 test — is the ledger's movement real, or is ascertainment changing?

Nyenswah's test: if independent streams move together, the change is real; if they diverge,
ascertainment is moving. Two weeks before the anchor → at the anchor:

| stream | 2026-11-06 | 2026-11-20 | change |
|---|---|---|---|
| confirmed cases/day | 66.3 | 63.7 | **−3.9%** |
| confirmed deaths/day | 34.9 | 34.7 | **−0.4%** |
| recoveries/day (lagging) | 16.6 | 24.4 | **+47.4%** |
| isolation census | 1016 | 2036 | **+100.4%** |

The two incidence streams are **flat**, which reads as a genuine plateau rather than an
ascertainment artefact. The two *stock/throughput* streams both surged, and they surged **together**
— which is why §4.4 reads them as more people entering the formal system rather than as a
confirmation failure.

The incremental CFR rose again: 0.5373 → **0.5448** over 7 days, well above the crude 0.4910. Read
naively that is evidence *for* deteriorating case ascertainment. But it is weak in the same way it
has been for three weeks: after the delay correction the CFR is essentially flat (p_obs 0.5003 →
0.5010, **+0.0007**), so almost all of the incremental move is composition. This is one reason
`RHO_C_SHOCK_SD` is **not narrowed** despite an otherwise excellent week.

### 4.6 D4 — external analogue prior on the EVD case reporting rate (→ **cases**)

Beta(mean **0.608**, sd **0.133**), mean **held for a thirteenth run**; weight **held at 0.17**.
Anchors: Gignoux capture–recapture 0.26 (0.34 on the union of lists); CDC/Meltzer 0.40; B6's Sierra
Leone districts 0.27–0.68 in Oct 2014 rising to ≥0.83 by Mar 2015; Scarpino 0.83; B12's DRC-specific
0.68–0.96; B9's 6% unrecognised symptomatic EVD; B3g's species-matched 0.85 (95% CrI 0.68–0.97) with
a serosurvey cross-check at 0.79. B6's "maturing response" premise — the main reason the mean sits
as high as 0.608 — is pulled **both** ways this week (two dozen laboratories against two at the
outset; insecurity now "one of the greatest obstacles"), and both of those are *this outbreak's*
evidence, which belongs in D5. Drawn median **0.614**.

### 4.7 D5 and D6 — this outbreak's own funnel, and the external estimate of its ascertainment

**D5 — the measured surveillance funnel, two Gibbons legs.**

*Leg A* = P(a true symptomatic case ever becomes a validated alert), **lowered Beta(0.746, 0.120) →
Beta(0.743, 0.120)** by the established follow-up formula **plus one new named security
multiplier**:

> `CONTACT_FU_NOW` = mean(0.797, 0.855, 0.809, 0.831, 0.816) = **0.8216**
> follow-up ratio = 0.8216 / 0.8720 = **0.94220**  *(last run 0.94381)*
> follow-up multiplier = 1 − (1 − `EVER_RECOVERY`) × `F_CONTACT_ROUTE` × (1 − ratio)
> = 1 − 0.5 × 0.20 × 0.05780 = **0.99422**
>
> **NEW** security share = 1000 contacts lost (X12) / 30 130 under follow-up (X7) = **0.03319**
> security multiplier = 1 − (1 − `EVER_RECOVERY`) × `F_CONTACT_ROUTE` × 0.03319 = **0.99668**
>
> leg A mean = 0.750 × 0.99422 × 0.99668 = **0.743**

with `CONTACT_FU_PREV` = 0.872 (ECDC 2026-10-30, the reading the original 0.750 was set against),
`F_CONTACT_ROUTE` = 0.20 (X3: "only approximately 20% of BVD cases being identified through the
follow up of listed contacts" — degrading that route cannot degrade the other four-fifths), and
`EVER_RECOVERY` = 0.50 (half the loss recovered because the target is *ever* becoming a validated
alert). For comparison: without the security term leg A would be **0.7457**; undamped
(`EVER_RECOVERY` = 0) **0.7364**; scaling the whole funnel by the follow-up ratio **0.7067**.

The security term is deliberately **small** (−0.0025 on leg A). The qualitative escalation is
severe, but the only published quantity that can be turned into a share is the contact loss, and
this build does not move means on unquantified narrative. The rest of the security evidence is
carried on the **death** side (`KNOWN_TRUE_MEAN`, §4.3) and in `RHO_C_SHOCK_SD`.

Leg A's **sd is held at 0.120**. The indicator has stabilised in an 81.6–85.5 band across five
post-dip readings, which argues for narrowing; against that, DON630 now publishes the **provincial**
spread the national figure hides entirely (63% to 100%), and the security regime has visibly
worsened. Leg A remains bounded above because BDBV disease is severe enough that most symptomatic
cases eventually seek care, the in-repo alert pipeline is large and loaded (census 2 036 at the
anchor; 3.37 pending investigations per confirmed case when last published), and B9 found
unrecognised symptomatic EVD equal to only 6% of an intensively followed cohort. It is held down by
X3's ~20% contact-derived detection, S1's 15–20% known-contact share, X5's Kenyan index case
leaving DRC undetected, DON630's "ongoing undetected transmission", and ECDC's standing judgement
that the outbreak is "likely larger than currently reported".

*Leg B* = P(ever confirmed | validated alert) ~ **Beta(0.78, 0.078)**, both **held**. This is where
the census direction assignment lands. Because the three co-moving streams (§4.4) read the census as
**delay** rather than as never-confirmed, the pessimistic reading is **rejected** (the mean is not
cut) and the optimistic reading is **not banked** (the sd is not narrowed), because the left-hand
funnel is dark and the inflow cannot be observed. No leg-A credit is taken for the falling
out-of-centre death share either, because that is one step in a noisy four-point series
(0.290 → 0.363 → 0.344 → 0.383 in-centre).

Drawn median of the product **0.584** (was 0.586). **Weight held at 0.15.**

**D6 — the external model-based ascertainment estimate for this outbreak.** X1 at its eighth
vintage (cut-off **2026-11-20** = **this anchor**, pages updated 2026-11-23). **Only the ratio is
used.**

> M_median = midpoint of the 30% interval ÷ X1's own confirmed denominator
> = (22 153 + 26 208)/2 ÷ 11 762 = 24 180.5 / 11 762 = **2.0558×**
> M_90%low = 17 175 / 11 762 = **1.4602×**;  M_90%high = 35 092 / 11 762 = **2.9835×**
> lognormal log-median ln 2.0558 = 0.7207; log-sd from the tails (0.7207−0.3785)/1.645 = 0.2080 and
> (1.0931−0.7207)/1.645 = 0.2264 → X1's own implied **≈ 0.2172** (0.2162 last vintage)

**Target alignment.** X1's ratio is (confirmed *by the cut-off*) / (infections *to date*); the
target here is (*ever* confirmed) / (true cases with *onset* by the anchor). Two corrections, both
raising the ratio: (i) cases already onset but not yet confirmed will still be confirmed — at the
anchor confirmation rate of 63.7/day the in-transit pool is 3.8% (7 d), 5.4% (10 d) or 7.6% (14 d)
of the confirmed total; (ii) X1's denominator includes people infected but not yet symptomatic,
~2.5–3.5% at a ~7-day incubation. Combined (1+0.038…0.076)/(1−0.025…0.035) = **1.065–1.115**,
midpoint 1.090, applied as Normal(**1.09**, 0.05) truncated to [1.00, 1.20] — **held**. With the
vintage lag now **zero**, this is a pure definitional translation rather than a translation *plus*
an extrapolation. Drawn median **D6 = 0.530** (was 0.551).

**log-sd 0.272 → 0.258.** The extra (non-X1) component is cut **0.165 → 0.140** for three stated
reasons: the **five-day stationarity assumption** that half of last run's 0.165 was carrying has
**disappeared** (zero vintage lag); the **drift premise broke** (eighth vintage +4.0%; the eight
readings now read as a late-October level shift from ~2.23 to ~2.03 with log-sd 0.021 around the
new level, not a drift); and the joint fit's convergence improved on every diagnostic (R-hat
1.05 → **1.02**, bulk ESS 34 → **94**, tail ESS 71 → **127**, still 1 divergent transition). Not
released, and what the remaining 0.140 carries: X1's own "not a measurement" caveat, its fitting of
DRC ascertainment as "a single value across the window" although "ascertainment probably rose", and
the fact that across all 12 fits the worst R-hat is **1.21** with a lowest bulk ESS of **11** —
both *worse* than last run — though only the joint fit is held to the thresholds. Total
√(0.2172² + 0.140²) = **0.2584**. At 0.258 the implied 90% multiplier range is **1.34–3.14×**,
which still reaches X3's "three- to four-fold" at its upper edge.

**Weights: 0.26 D1 / 0.17 D1b / 0.17 D4 / 0.15 D5 / 0.25 D6.** D6 is raised 0.24 → 0.25 on grounds
**independent of the direction its multiplier moved**: its vintage lag fell from 5 days to **zero**
(its cut-off is the anchor and its denominator is the anchor row exactly) and its joint-fit
convergence improved on every diagnostic. This is the first vintage requiring no stationarity
assumption at all. The rise is held to +0.01 because D6 remains **one** model that disclaims
measurement status, and the sensitivity grid shows the weight is nearly flat anyway (ρ_c runs
0.552 → 0.548 from weight 0 to 0.50). The 0.01 is taken from **D1**, because D1 applies no
ascertainment-drift correction and is the route most exposed to p_bench, this build's least-measured
input.

Routes are combined on the **logit** scale, then a `RHO_C_SHOCK_SD = 0.177` logit-scale shock
(**held**). The narrowing case this week is strong, but the decisive consideration against it is
that **this run discovered that the previous three runs' central abstention was false**: a
published WHO DON sat inside two information windows and was missed, and three consecutive runs
widened a parameter on its supposed absence. That is a demonstrated blind spot in evidence
gathering, and the right response to a demonstrated blind spot is not a tighter interval.
Substantively, insecurity is now "one of the greatest obstacles to the response", DON630 reports
"ongoing undetected transmission" and provincial follow-up as low as 63–68% in growing provinces,
the left-hand funnel is dark for 112–136 days, and S1's alert indicators are thirteen weeks old.
Everything is capped at `RHO_MAX = 0.97`.

---

## 5. Combination, cross-check and sensitivity

| route | weight | median ρ_c | 50% | 90% |
|---|---|---|---|---|
| D1 CFR-ratio | 0.26 | 0.514 | 0.422–0.617 | 0.308–0.785 |
| D1b window-decomposed | 0.17 | 0.503 | 0.414–0.599 | 0.302–0.733 |
| D4 external analogue | 0.17 | 0.614 | 0.517–0.705 | 0.378–0.817 |
| D5 surveillance funnel | 0.15 | 0.584 | 0.505–0.658 | 0.390–0.754 |
| D6 external model | 0.25 | 0.530 | 0.444–0.632 | 0.345–0.816 |
| **combined ρ_c** | | **0.552** | 0.492–0.615 | 0.410–0.716 |
| **ρ_d (D2 build)** | | **0.713** | 0.644–0.775 | 0.539–0.850 |

**Coherence.**

* realised ρ_d/ρ_c (median of the ratio) = **1.272**; the pure identity would require
  p_obs/p_bench = **1.354**. The combined estimate is therefore slightly *less* case-pessimistic
  than the CFR identity alone (the pure CFR route would give ρ_c = 0.526), because D4 and D5 sit
  above it while D6 now sits just below it.
* The implied **effective complete-ascertainment CFR** is 0.5010 × 0.552/0.713 = **0.388**, against
  the p_bench prior mean 0.370 — inside the p_bench distribution, on its upper side.
* **Non-circular cross-checks on ρ_d** (invert the identity using a route that does *not* use ρ_d):
  via D4 → 0.608 × 0.5010/0.370 = **0.823**; via D6 → **0.718**; the D2 mechanistic build
  **0.713**. **Last run's #1 uncertainty is largely resolved**: the D6 inversion has come down from
  0.746 to 0.718 and now sits only **0.005** above the mechanistic build, against a 0.030 gap last
  week. The identity-based cross-check and the mechanistic build essentially agree, so the implied
  bias on ρ_d is no longer material. The D4 inversion remains well above, as it has throughout,
  because D4 is an analogue prior with no BDBV- or DRC-2026-specific content.
* **Implied totals** (context only; the CSV reports rates and factors): true cases ≈ **21 294**
  (90% 16 434 – 28 723), ~9 530 never reported; true deaths ≈ **8 102** (90% 6 798 – 10 710),
  ~2 330 never reported; implied true crude CFR **0.381**.
* **External scale check.** X1's infection median at its 2026-11-20 cut-off — **the same date as
  this anchor** — is **24 181**; this estimate's true-*case* median is **21 294**. Lower, as it must
  be, because this task's denominator excludes asymptomatic and pre-symptomatic infection (B14/B15).
  This is the first run in which the two can be compared at the same date with no rescaling.
* **X12's "two-thirds of confirmed deaths are still occurring outside of Ebola treatment centres"**
  independently corroborates the death-weighted cumulative `s` = **0.6395** to within rounding.

**Sensitivity (medians, from the generator's own grid).**

| lever | value → ρ_c |
|---|---|
| p_bench | 0.248→0.477 · 0.314→0.520 · 0.349→0.541 · **0.370→0.554** · 0.410→0.579 · 0.490→0.628 · 0.518 (X1's structural CFR/infection)→0.645 |
| p_obs | 0.460→0.571 · 0.4910 (crude)→0.556 · 0.5003 (last run)→0.552 · **0.5010→0.551** · 0.5101→0.547 · 0.5147→0.545 · 0.540→0.535 |
| D6 multiplier | 1.40→0.616 · 1.4602→0.605 · 1.80→0.566 · 1.9770 (last run)→0.552 · **2.0558→0.547** · 2.25→0.535 · 2.9835→0.505 · 3.50→0.489 · 4.00→0.478 |
| D4 mean | 0.50→0.532 · 0.55→0.541 · **0.608→0.550** · 0.70→0.567 · 0.79→0.587 · 0.85→0.604 |
| **D5 leg A mean** | 0.550→0.529 · 0.650→0.540 · 0.7067 (indicator at face value)→0.547 · 0.735→0.551 · **0.743→0.552** · 0.746 (last run)→0.552 · 0.750 (pre-dip anchor)→0.552 · 0.800→0.559 |
| D6 weight | 0.00→0.552 · 0.12→0.553 · 0.24 (last run)→0.552 · **0.25→0.552** · 0.35→0.551 · 0.50→0.548 |

| lever | value → ρ_d |
|---|---|
| s (out-of-centre share) | 0.59→0.723 · 0.6206→0.719 · **0.63953→0.717** · 0.65→0.715 · 0.669→0.713 · 0.70→0.709 · 0.75→0.702 |
| confirmed/known | 0.800→0.679 · 0.820→0.696 · 0.835→0.709 · **0.844→0.716** · 0.878→0.746 · 0.930→0.790 |
| known/true | 0.760→0.648 · 0.800→0.682 · **0.837→0.714** · 0.840 (last run)→0.716 · 0.880→0.750 · 0.896 (X1's `death_ascertainment` 30% midpoint)→0.764 · 0.910→0.776 |
| `CONF_KNOWN_SD` (this run's largest move) | 0.071 (applied) → ρ_d 90% [0.539, 0.850], width **0.311** · 0.078 (last run) → [0.532, 0.855], width **0.323** |

(The single-lever ρ_c/ρ_d values differ from the published medians by ≤0.003 because each lever is
re-drawn with the shock resampled; the published figures are the full joint draw.)

Three readings worth stating. First, **ρ_c is still far more sensitive to p_bench than to anything
measured**: the defensible span 0.248–0.518 moves ρ_c from 0.477 to 0.645. Second, **the leg-A
lever is small in both directions** — the entire span from 0.550 to 0.800 moves ρ_c by 0.030, and
this week's security term is worth 0.001; the security evidence matters through `known/true` and
through what is *not* narrowed, not through leg A's mean. Third, **the `CONF_KNOWN_SD` cut is the
week's one visible interval move**: it takes 0.012 off ρ_d's 90% width on its own.

---

## 6. What changed versus the 2026-11-17 run — and an explicit attribution

| Quantity | 2026-11-17 | 2026-11-24 | Why |
|---|---|---|---|
| anchor_date / values | 2026-11-14, 11 376 / 5 568 (mirror, 0 d gap) | **2026-11-20, 11 762 / 5 775 (mirror, 0 d gap)** | Ledger. Second consecutive zero-gap, mirror-carried anchor |
| p_obs | 0.5003 (logit sd 0.180) | **0.5010 (sd 0.180)** | Series. Seven-reading range 0.0016; sixth four-decimal MLE agreement at κ̂ 0.5884; X1's independent figure 2.3 pp below (was 2.6); back-calculation span widened 0.020 → 0.023 |
| p_bench | 0.370 (sd 0.082) | **0.370 (sd 0.082)** | Held. No new BDBV CFR evidence of any kind |
| `s` (out-of-centre share) | 0.6400, on **3** measured segments | **0.63953, on 5 measured segments** | **DON625 + DON630.** Unmeasured 37.9% → 22.9%; newest measured share 25 d → 3 d stale |
| confirmed/known | 0.844 (sd 0.078) | **0.844 (sd 0.071)** | Centre re-derived unchanged; sd −0.007 in three named components (coverage, staleness, validation) |
| known/true | 0.840 (sd 0.084) | **0.837 (sd 0.084)** | Security escalation (X12) and diffusion into worse-followed provinces, partly offset by `death_confirmation` reversing and the out-of-centre share falling |
| ρ_d shock | 0.097 | **0.095** | ECDC (4 columns), WHO DON630 (3 columns) and X1 (denominator) each matching a different ledger row; sixth clean validation; second silent fortnight on conflicts |
| **ρ_d** | 0.716, 90% 0.534–0.858, factor 1.40 | **0.713, 90% 0.539–0.850, factor 1.40** | Centre −0.003; the 90% width **0.324 → 0.310** |
| D4 | 0.608 (sd 0.133), weight 0.17 | **held** | Nothing external to this outbreak changed |
| D5 legs | A 0.746 (0.120), B 0.78 (0.078), weight 0.15 | **A 0.743 (0.120), B 0.78 (0.078), weight 0.15** | A: same follow-up formula on a five-reading level, plus a new named security multiplier. B: census direction assigned to **delay**, so neither mean nor sd moves |
| **D6** | 0.551 (M 1.9770, log-sd 0.272, weight 0.24) | **0.530 (M 2.0558, log-sd 0.258, weight 0.25)** | Eighth vintage +4.0%; vintage lag 5 d → **0 d**; convergence improved; the drift premise broke |
| Route weights | 0.27 / 0.17 / 0.17 / 0.15 / 0.24 | **0.26 / 0.17 / 0.17 / 0.15 / 0.25** | D6 +0.01 on lag and convergence, taken from D1 |
| Case shock | 0.177 | **0.177** | Held — a demonstrated evidence-gathering blind spot is not a reason to narrow |
| **ρ_c** | 0.560, 90% 0.413–0.737, factor 1.79 | **0.552, 90% 0.410–0.716, factor 1.81** | Almost entirely D6's new vintage; the 90% width **0.324 → 0.306** |
| New sources | X1 7th vintage, ECDC 11-11/12/13/16, AFRO 25 | **X1 8th vintage + limitations re-read, WHO DON625 (previously missed), WHO DON630, the DG's third-EC remarks, ECDC 11-19** | §1.6 |

**Attribution (`reasoning/code/underreporting_attrib_2026-11-24.py`, same algebra, same seed
throughout, so A/B/C are draw-comparable; A reproduces the 2026-11-17 publication exactly, median
and both 90% bounds).**

| Run | ρ_c median [90%] | ρ_d median [90%] |
|---|---|---|
| **A** last run's parameters, last run's data (reproduces the 2026-11-17 publication) | 0.560 [0.413, 0.737] | 0.716 [0.534, 0.858] |
| **B** last run's parameters, **this** run's data | 0.559 [0.413, 0.737] | 0.716 [0.534, 0.858] |
| **C** this run's parameters, this run's data (**published**) | 0.552 [0.410, 0.716] | 0.713 [0.539, 0.850] |

**The data move is −0.0003 on ρ_c and +0.0000 on ρ_d — for the third consecutive week,
effectively nil.** Seven days, 386 new confirmed cases and 207 new confirmed deaths moved the
estimate by nothing measurable. The judgement move is **−0.0071** on ρ_c and **−0.0031** on ρ_d.

One-at-a-time swaps out of B:

| swap | ρ_c | ρ_d |
|---|---|---|
| D6 multiplier 1.9770×/0.272 → 2.0558×/0.258 | **0.553 (−0.006)** | 0.716 |
| D5 leg A 0.746 → 0.743 (the new security term) | 0.559 | 0.716 |
| known/true 0.840 → 0.837 | 0.559 | **0.713 (−0.003)** |
| conf/known sd 0.078 → 0.071 (the two new DON splits) | 0.559, 90% [0.414, 0.735] | 0.716, 90% **[0.541, 0.852]** (width 0.324 → 0.311) |
| ρ_d shock 0.097 → 0.095 | 0.559 | 0.716 |
| weights → 0.26/0.17/0.17/0.15/0.25 | 0.560 (+0.001) | 0.716 |

and the counterfactuals out of C: holding D6 at last week's 1.9770×/0.272 gives ρ_c **0.559**;
holding only D6's log-sd at 0.272 gives **0.553** with a wider upper tail; ignoring the two new DONs
(`CONF_KNOWN_SD` back to 0.078) gives ρ_d 0.713 with a 90% of [0.533, 0.855]; ignoring the security
escalation (`known/true` back to 0.840) gives ρ_d **0.716**; dropping the security term from leg A
gives ρ_c 0.553; holding last run's weights gives ρ_c 0.552. 90% widths: ρ_c 0.324 → **0.306** and
ρ_d 0.324 → **0.310** — **both narrowed**, the death side because of the DON evidence, the case side
because D6's own interval narrowed.

**Four honest observations.** First, **the most important thing this run did was find evidence that
three previous runs missed.** DON625 was public on 2026-11-06; three consecutive write-ups asserted
it did not exist and widened a parameter on that assertion. The arithmetic was never wrong; the
search was. The practical lesson — recorded as a method change — is that the WHO DON **listing
page** is unusable (it returns no results at all) and DON items must be searched for directly.
Second, **the missed evidence turned out to vindicate the construction it was supposed to
constrain**: the carried-forward share was right to 0.36%. The cost of the miss was therefore an
interval that was too wide, not a centre that was wrong. Third, **the ledger told us nothing
again** — the entire −0.007 on ρ_c is judgement, and −0.006 of it is one external number (X1's
eighth vintage), which is the same concentration risk flagged for four runs. Fourth, **the ρ_d
cross-check bracket has essentially closed from the other side**: D6's inversion fell to 0.718
against the build's 0.713, so last week's "ρ_d is probably on the low side" no longer holds with any
force.

---

## 7. Main uncertainties

1. **p_bench remains the single most influential assumption.** Its supported range is 0.248 (B3f)
   to 0.50 (B3c in-ETC) — and to 0.518 if X1's structural CFR per infection is taken literally —
   moving ρ_c from **0.477** to **0.645**. B3g is the best available anchor (species-matched,
   explicitly ascertainment-adjusted) but it is one paper on one 130-case outbreak. X1's structural
   CFR per infection, 51.8% (90% CrI 40.3–63.5%), still implies essentially *no* CFR excess; if that
   were right, the CFR-ratio routes would be badly biased down and the true ρ_c would sit near
   0.63–0.65. It is not adopted because X1's own limitations page says its posteriors largely track
   weakly-informed priors, but it is the largest single risk to this estimate's direction.
2. **This build has a demonstrated evidence-gathering blind spot.** A published WHO DON sat inside
   two information windows undetected, and three runs widened a parameter on its supposed absence.
   The WHO DON listing page returns nothing at all, so DON discovery depends on item-level search.
   There is no guarantee this is the only source being missed; AFRO's weekly sitreps, whose listing
   gives mutually inconsistent report numbers across fetches, are the obvious next candidate.
3. **D6 is one model and it supplies −0.006 of this week's −0.007.** Eight vintages: 2.242 → 2.204
   → 2.226 → 2.250 → 2.027 → 2.071 → 1.977 → 2.056. Its vintage lag is now zero and its joint-fit
   convergence improved, which is why its weight rose — but a single external model moving the
   published figure more than everything else combined is a standing concentration risk, and across
   all 12 of its fits the worst R-hat (1.21) and lowest bulk ESS (11) both got *worse*.
4. **The isolation census has been given a direction, and the direction could be wrong.** 1681 →
   2036 with confirmations flat and the funnel ratio at 31.96 d. The assignment to *delay* rests on
   three co-moving streams (lab capacity, the falling out-of-centre death share, surging
   recoveries), none of which measures the alert pool directly, and the left-hand funnel is dark. If
   the census is instead an unresolved backlog that ends in alerts never confirmed, leg B is too
   high and ρ_c is overstated.
5. **`S_EARLY_UPLIFT` = 0.03 is applied to 2606 deaths — 45% of `s`'s weight — and this run found
   evidence pointing the other way that it could not verify.** A search snippet attributes to an
   August WHO AFRO sitrep "171 of 302 (56.6%)" weekly confirmed deaths in the community, *below*
   S1's 0.59 and well below the uplifted 0.62. The primary PDF would not decode. If that figure is
   right, `s` is too high and ρ_d is understated (s = 0.59 gives ρ_d 0.723 against the published
   0.713).
6. **`known/true` for deaths — the single largest unmeasured quantity in the whole build.** No
   source measures it. X1's `death_ascertainment` brackets it from above at five vintages. Its span
   0.760–0.910 moves ρ_d 0.648 → 0.776. This week's −0.003 is a direction, not a measurement.
7. **Insecurity is now the dominant qualitative risk and it is barely quantified.** X12's statements
   are categorical ("one of the greatest obstacles"), but the only number that can be turned into a
   share is 1000 lost contacts, worth −0.0025 on leg A. B13's 1.73× odds ratio for unsuccessful
   burials is the only external quantification available and is not outbreak-specific. If insecurity
   is degrading *detection* rather than just *follow-up*, both metrics are overstated.
8. **The ledger is administratively volatile even if two fortnights have been quiet.** DRC published
   and withdrew 314 Ituri deaths (6.2% of the then-cumulative total) within days; ECDC still says
   review and harmonisation are continuing.
9. **The funnel step cannot be separated into delay and never-confirmed** from the repository, which
   is precisely why #4 is a judgement rather than a measurement.
10. **Denominator mismatch.** X1's denominator is *infections*; this task's is *symptomatic cases*.
    B14 (~25% asymptomatic) and B15 (3.3% seropositive asymptomatic contacts) bracket the
    adjustment far too loosely for a point correction, so none is applied beyond the pre-symptomatic
    part of the transit adjustment.
11. **Surveillance-performance indicators are thirteen weeks old** apart from contact follow-up. S1
    (2026-08-21) is still the only measurement of alert testing, SDB coverage, contacts per case and
    known-contact yield. `q` and D5's leg B rest on it, and neither DON625, DON630, ECDC nor the DG's
    remarks republishes any of them.
12. **D1b's bias changed form rather than closing.** No window clips this run, but the re-cut 28-day
    grid **drops** the 488 cases before 2026-06-06 (4.1% of the cumulative total), which are the
    outbreak's least-ascertained. The residual bias is still **upward** and still unquantified.
13. **No capture–recapture, no serosurvey, no line list** exists for this outbreak (S5 states this
    explicitly). Every number here is an indirect inference.
14. **The epidemic is still spreading geographically** — 68 of 178 health zones, eight provinces,
    Ituri's share of cumulative cases 71.2% → 69.7% → 69.1% → **68.8%** — so a *cumulative-to-date*
    ascertainment estimate is being read across a system whose composition is changing. DON630's
    provincial follow-up rates (63–77% in the growing provinces against 86% in Ituri) say explicitly
    that the new ground is ascertained worse, biasing the cumulative estimate up.
15. **`q` = 0.77 is a shaded judgement, not a measurement**, and it remains the dominant contributor
    to leg 1's spread even after this week's cut.
16. **Signals the permitted evidence does not let me assess at all this run:** suspected cases never
    tested (the ledger's suspected columns are 112–136 days dark, and no external source republishes
    alert-testing); zone-level ascertainment heterogeneity (S5: "no zone-specific ascertainment
    data"); abscondment rates from treatment centres (no source publishes them for this outbreak);
    and the current share of community deaths actually swabbed (S1's 49% SDB coverage is the last
    measurement, thirteen weeks old).

*(Last run's uncertainty #1 — "the ρ_d cross-check bracket has closed on the side that matters" —
has **largely resolved**: the D6 inversion fell from 0.746 to 0.718 against the build's 0.713.
Last run's #5 — "the cumulative `s` rests on two unmeasured segments covering 37.9% of all deaths"
— is **much reduced**, to 22.9%, and the carried rule was validated to 0.36%.)*

---

## 8. Self-check

`reasoning/code/underreporting_selfcheck_2026-11-24.py` — **507 checks run, 0 failed.** It does not
import the generator.

* `reporting_rate` ∈ (0,1], `underreporting_rate` ∈ [0,1), `underreporting_factor` ≥ 1 on **every**
  row and every column — checked individually, 114 range checks. ✔
* Per metric the three quantities are **the same distribution** under the monotone transforms, for
  the median and **every** bound, with the bounds swapping sides
  (`underreporting_rate[loX] = 1 − reporting_rate[hiX]`,
  `underreporting_factor[hiX] = 1 / reporting_rate[loX]`), within rounding. Rounding is done
  **once**, on `reporting_rate`, and the other two rows are derived from the rounded values, so the
  identity holds exactly at the printed precision. ✔
* Ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all six rows. ✔
* **6 data rows**, header matches the specification exactly (24 columns) and matches the
  2026-11-17 file's header, no `horizon` or `days_from_anchor` column, no duplicate
  (metric, quantity) pair, rates to 3 dp and the factor to 2 dp **as printed**. ✔
* `forecast_date` = 2026-11-24, `country` = DRC, `anchor_date` = 2026-11-20 on every row, matching
  the **independently re-derived** anchor (11 762 / 5 775). ✔
* **Case/death difference justified:** ρ_c median 0.552 < ρ_d median 0.713, and the case factor
  1.81 > the death factor 1.40. Deaths are better ascertained because (a) death is the severe end
  of the spectrum that the CFR excess itself measures (M6), (b) ~62–71% of confirmed deaths are
  already community deaths, proving community deaths pass through the system at scale, and (c) X3
  states deaths are "a more reliable indicator … given higher relative ascertainment of fatal
  outcomes". The two metrics moved **in the same direction but by different amounts and for
  different reasons** this week: cases −0.008, almost entirely one external model's new vintage;
  deaths −0.003, from the security escalation net of two reversing signals. The week's common
  signal — the security escalation — was applied **on the death side only** (−0.004 on `known/true`,
  i.e. −0.48% relative) and, on the case side, only through the one part of it that could be turned
  into a published share (−0.0025 on leg A, i.e. −0.34% relative, worth 0.001 on ρ_c): a death in an
  inaccessible zone is far more likely to be *permanently* missed than a mild case is to be
  *permanently* missed given that the case can still present later. The case interval is
  **relatively** wider (1.75× vs 1.58×) because the case side rests on five routes with an
  unmeasured benchmark, a model that disclaims measurement status, and a window decomposition that
  omits its earliest phase; the death side now rests on one mechanistic build with **five** measured
  composition shares covering 77.1% of the cumulative deaths. The absolute widths, 0.306 and 0.310,
  both narrowed from 0.324 — the death side because of the two new DON splits, the case side because
  D6's own interval narrowed. ✔
* **Every current-outbreak figure traces to an in-repo file** — `DRC_numerical_data_daily.csv` and
  its metadata, read by the evidence script and re-read independently by the self-check. **Every
  web input is cited** with a URL and a fetch date in §1.4–§1.6, and the only external *numbers*
  entering arithmetic are: five death-location **shares** (0.59, 264/372, 307/482, 335/511,
  452/720 deconvolved), six contact-follow-up **percentages** (0.872 baseline; 0.797/0.855/0.809/
  0.831/0.816 post-dip), one contact-pool **share** (1000/30 130), one case-detection **route
  share** (X3's 0.20), one infection **ratio** and its quantiles (X1), and the literature
  benchmarks behind p_bench, q, the analogue 0.878 and D4. **No external count enters any total.** ✔
* **Provenance:** the anchor row is mirror-carried with the frontier equal to the anchor, the
  standing SitRep n.190 entry supplied no values and no scrape row sits at or beyond the frontier;
  the previous run's anchor row (2026-11-14) is unchanged in all four columns and so are 2026-10-31
  and 2026-11-07; all three cumulative series are monotone; the 2026-10-30 cell still reads 5058
  with the rejected-minus-carried difference re-derived as exactly 314 and **no new conflict since
  2026-11-06**; all four DON cross-walks, the DON630-vs-DON625 deconvolution, the full `s` →
  confirmed/known chain, the §9b score of the previous run's carried share, the D6 multiplier and
  the D5 leg-A lever (including the outlier z-score and the security share) are each re-derived
  from source without importing the generator; ECDC's 2026-11-19 figures are checked against the
  2026-11-16 row in all four columns and WHO DON630's against the 2026-11-17 row; the 2026-11-17 CSV
  is present and unaltered. ✔
* **Scope:** this is a present-state nowcast of the share of cases/deaths **never** reported,
  keyed to `anchor_date`. It is distinct from reporting delay (the late-reporting task) and is not
  a four-week forecast of counts, regime or spillover. ✔
