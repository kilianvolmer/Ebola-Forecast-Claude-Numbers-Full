# Underreporting (ascertainment) nowcast — 2026 Bundibugyo Ebola outbreak, DR Congo

**forecast_date 2026-12-01 · information cutoff 2026-12-01T01:00Z · country DRC · anchor_date 2026-11-29**

**Output:** `forecasts/underreporting/2026-12-01_full.csv` — 6 rows (2 metrics × 3 quantities), no
horizon columns. This is a **present-state nowcast** of the share of true cases/deaths that is
**never** reported as confirmed. It is *not* a four-week forecast of counts, and it is *not* the
reporting-delay (backfill) object, which is the separate late-reporting task: reports still in
transit count as **reported** here.

| metric | quantity | median | 50% | 90% |
|---|---|---|---|---|
| cases | reporting_rate | **0.553** | 0.492 – 0.617 | 0.410 – 0.721 |
| cases | underreporting_rate | **0.447** | 0.383 – 0.508 | 0.279 – 0.590 |
| cases | underreporting_factor | **1.81×** | 1.62 – 2.03 | 1.39 – 2.44 |
| deaths | reporting_rate | **0.711** | 0.642 – 0.774 | 0.535 – 0.851 |
| deaths | underreporting_rate | **0.289** | 0.226 – 0.358 | 0.149 – 0.465 |
| deaths | underreporting_factor | **1.41×** | 1.29 – 1.56 | 1.18 – 1.87 |

Implied for context (not published as counts): true symptomatic cases to 2026-11-29
≈ **22 348** (90% 17 145 – 30 186), i.e. ~9 982 never reported; true deaths ≈ **8 550**
(90% 7 146 – 11 367), i.e. ~2 468 never reported; implied true crude CFR **0.383** against the
reported **0.4918**.

**The headline of this run is that two of last run's three open questions were settled by the
evidence, and both settled in the direction that *reduces* risk — while the two inputs that pay
for the result both got slightly worse.** (i) The isolation-census surge that last run *assigned*
to delay rather than to never-confirmed has **drained 46%**, from 2208 to 1194, which is what a
delay pool does and not what an accumulating never-confirmed pool does. (ii) The DON blind spot
that forced `RHO_C_SHOCK_SD` to be held for three runs has been **closed and tested**: probing DON
item URLs directly returns HTTP 200 for DON626–630 and **404 for DON631–638**, so "no newer DON"
is now a verified fact rather than an assumption. (iii) A parameter stale for thirteen weeks,
`F_CONTACT_ROUTE`, was **independently re-measured** by WHO's Rapid Risk Assessment v5. Against
that: **no new death-location split arrived**, so the unmeasured tail of `s` grew from 97 deaths
to **404** and part of last run's `CONF_KNOWN_SD` cut is handed back; and the external model D6's
cut-off **fell five days behind the anchor again** (zero last run) with its bulk/tail ESS dropping
below the convergence threshold, so D6's log-sd is widened and the +0.01 of weight last run gave
it is taken back. The centre of the case estimate therefore barely moves (0.552 → **0.553**) while
the death estimate steps down (0.713 → **0.711**), and **both 90% intervals widen slightly**
(0.306 → 0.312 and 0.310 → 0.316).

---

## 1. Sources

### 1.1 In-repository — the only source of current-outbreak case and death figures

| File | Used for |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | The DRC daily series. Every case and death figure in this document is read from it. 191 rows, 2026-05-14 → **2026-11-29** |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance: the authoritative GitHub-mirror frontier per indicator, `insp_fallback` / `insp_gap_fallbacks` (SitRep-grid scrapes), `github_parser_conflicts`, `parser_preferred_dates` |
| `data/processed/outdated_INSP_reports.csv` | The superseded-SitRep ledger (5 entries, unchanged this run) |
| `scripts/underreporting_cfr_deconv_2026-09-15.py` | The **vetted** delay-adjusted-CFR estimator, imported **unmodified** (read only); only its three date constants are overridden |
| `forecasts/underreporting/2026-11-24_full.csv`, `reasoning/2026-11-24_underreporting-full.md` | The prior round, used as a prior and scored in §3. (No `prior_forecasts/` mount exists this round; the in-repo prior round serves that role) |

### 1.2 Data-quality findings this run

**(a) A third consecutive zero-day frontier gap.** All four live indicators run to **2026-11-29**
(C 12 366 / D 6 082 / R 3 421 / I 1 194), two days dark at `forecast_date`. The anchor row is
**mirror-carried**: the frontier gap is **0 days** for a third week. There is **no SitRep-grid
scrape row anywhere at or beyond the frontier** — the newest scrape row in the metadata is still
2026-10-23 — and the standing `insp_fallback` entry (2026-11-29, SitRep **n.199**,
`https://insp.cd/sitrep-n199-mve-bdbv-29-11-2026/`) carries an **empty `values` dict**, because the
three columns it was asked for are the long-dark suspected columns.

**(b) Seventh consecutive clean retrospective validation.** The 2026-11-24 run's anchor row
(2026-11-20) still reads **11 762 / 5 775 / 3 240 / 2 036 — identical in all four columns**. Every
intervening day (11-21 … 11-28) is mirror-carried too, and 2026-10-31 (10 467 / 5 103),
2026-11-07 (10 920 / 5 323) and 2026-11-14 (11 376 / 5 568) are unchanged. No value anywhere in
the series was revised.

**(c) The 314-death harmonisation episode has not repeated for 23 days.** The 2026-10-30 cell
still reads **5058**, `github_parser_conflicts` still logs `mirror 5058 vs scrape 5372 ->
github_retained`, and 5372 − 5058 = **314**. **No new mirror-vs-scrape conflict of any kind has
been recorded since 2026-11-06.**

**(d) The isolation census surge has REVERSED.** The census reads
**2079, 2036, 2208, 2124, 1161, 1092, 1248, 1183, 1160, 1222, 1194** over 2026-11-19 … 11-29:
a peak of 2208 on 2026-11-21 and a **46% drawdown** to 1194 at the anchor, with most of the fall on
a single day (2026-11-22 → 23, 2124 → 1161). The funnel ratio (census ÷ 7-day confirmation rate)
fell **31.96 d → 17.41 d** while confirmations ran at **67.1/day** over 2026-11-20 … the anchor
against 63.7/day the week before. §4.4 and §4.7 score last run's direction assignment against this.

**(e) 2026-11-02 still carries no row at all** and is interpolated onto the daily grid by the
vetted loader, as are eight earlier dates (2026-05-15/16, 06-12, 06-26, 06-28, 07-16, 07-28,
07-29).

**(f) ECDC matches the repository row-for-row for a second consecutive week, and its provincial
splits sum exactly to that row.** ECDC's update of **2026-11-26** states DRC **12 021** confirmed
cases, **5 904** deaths, **1 092** hospitalised in isolation and **3 332** recovered, "data up to
24 November" — **all four columns of the repository's 2026-11-24 row**. Its eight-province case
split sums to **12 021** and its death split to **5 904**. epiforecasts' stated denominator at its
**2026-11-24** cut-off, **12 021**, is the same row. **No external count enters any arithmetic**
(evidence script §11).

**(g) The left-hand side of the funnel is still dark.** `national_cumulative_suspected_cases`
(270, 2026-08-04, **119 days**), `national_cumulative_suspected_deaths` (91, 2026-07-11, **143
days**), `national_suspected_cases_under_investigation` (13 393, 2026-08-04, **119 days**). The
"suspected cases never tested" signal therefore **cannot be assessed directly from the ledger**.

### 1.3 What the ledger says about itself, at the anchor

| Indicator | Value (2026-11-29) | Prior run (anchor 2026-11-20) |
|---|---|---|
| anchor confirmed cases / deaths | **12 366 / 6 082** | 11 762 / 5 775 |
| crude CFR | 6082 / 12366 = **0.4918** | 0.4910 |
| outcome-resolved share (D+R)/C | (6082 + 3421)/12366 = **0.7685** | 0.7665 |
| deaths / resolved outcomes D/(D+R) | 6082 / 9503 = **0.6400** | 0.6406 |
| suspect-isolation census | **1 194** (1092–1248 over 7 d; peak 2208 on 11-21) | 2 036 |
| funnel ratio (census ÷ 7-day confirmation rate) | **17.41 d** | 31.96 d |
| 7-day rates | **68.6 cases/day, 35.7 deaths/day** | 63.7 / 34.7 |
| incremental CFR, last 7 / 14 / 21 / 28 d | **0.5208 / 0.5236 / 0.5291 / 0.5213** | 0.5448 / 0.5351 / 0.5319 / 0.5154 |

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

Unchanged from the 2026-11-24 run. A targeted search on **2026-12-01** again found **no new BDBV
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
| **X1** | **epiforecasts, "Estimating the current size of the 2026 DRC Bundibugyo virus outbreak"**, dev build — <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/summary>, <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/national>, <https://epiforecasts.io/BVDOutbreakSize/dev/limitations> (**all fetched 2026-12-01**) | **Re-read at a NEW (ninth) vintage: data cut-off 2026-11-24, pages updated 2026-11-30 — a FIVE-day vintage lag behind this anchor, against zero last run.** Verified: infections to date, reported and unreported, **30% 22 492–26 813, 60% 20 297–29 698, 90% 17 228–36 013**; **12 021** laboratory-confirmed cases by the cut-off; "roughly **1.4–3.0×** as many infections" (1.5–3.0× last vintage); `p_drc_national` 30% **0.508–0.620**, 60% 0.459–0.689, 90% **0.372–0.813**; `death_ascertainment` 30% **0.878–0.915**, 60% 0.849–0.932, 90% **0.787–0.954**; `death_confirmation` 30% **0.349–0.442**, 60% 0.303–0.500, 90% 0.237–0.643; **structural CFR per infection median 51.6% (90% CrI 40.2–62.9%)**, 30% 0.49–0.55; **delay-corrected confirmed-case CFR 47.7% (90% CrI 44.6–51.0%)**. **Convergence (joint fit):** worst R-hat **1.022**, lowest bulk ESS **60**, lowest tail ESS **92**, **0 divergent transitions** in 2000 draws; the page now states the joint fit "passes the convergence checks **with warnings**", the ESS values being below the 100 threshold. Limitations (re-verified 2026-12-01): "every estimate is a model-based extrapolation under strong assumptions, not a measurement"; most quantities "rest on weakly-informed priors, often from other outbreaks" and "their posteriors largely track those priors"; "the testing fraction and the specimens analysed per suspect are each one value over the window" although "ascertainment probably rose"; the model is "fitted to aggregate counts, with no line list or reporting-completeness data" |
| **X16** | **WHO, *Rapid Risk Assessment — Ebola disease caused by Bundibugyo virus, DRC, v5***, published **2026-11-25**, data cut-off **2026-11-08** — <https://www.who.int/publications/m/item/who-rapid-risk-assessment-ebola-disease-caused-by-bundibugyo-virus--democratic-republic-of-the-congo-v5> (fetched 2026-12-01) | **NEW and load-bearing.** "**More than 80% of newly reported infections continue to be detected outside known contact lists**"; "important gaps persist" in surveillance and contact tracing; overall risk in DRC "**very high**". This is the first re-measurement of the contact-ROUTE detection share since X3 (2026-08-28) and is what takes `F_CONTACT_ROUTE` from 92 days stale to 21 |
| **X17** | **WHO news release, "WHO issues updated Ebola response recommendations, calling for improved security and accelerated research"**, **2026-11-27** — <https://www.who.int/news/item/27-11-2026-who-issues-updated-ebola-response-recommendations--calling-for-improved-security-and-accelerated-research> (fetched 2026-12-01) | **NEW.** The third IHR Emergency Committee's temporary recommendations were issued **2026-11-25**; the **PHEIC is MAINTAINED** ("continues to constitute a PHEIC"). "**Insecurity remains a significant obstacle to efforts to contain the outbreak**"; WHO has verified "**at least 94 attacks on health care in the DRC**"; the Committee Chair cited "the high number of Ebola-related deaths". "Over 12 000 cases of Ebola and 5900 deaths had been reported in the DRC as of 24 November" — a **reported** figure, used as corroboration only |
| **X18** | **WHO, *PHEIC — temporary recommendations, November 2026***, published **2026-11-25** — <https://www.who.int/publications/m/item/pheic-epidemic-of-ebola-bundibugyo-virus-disease-in-the-democratic-republic-of-the-congo-temporary-recommendations-november-2026> (fetched 2026-12-01) | **NEW but contributes no number.** Gives guidance headings only ("surveillance, case detection and investigation", "securing safe response corridors"); publishes **no** under-ascertainment, contact-follow-up, community-death or alert-testing figure. **Recorded as an abstention** |
| **X19** | **ECDC event page, update of 2026-11-26** — <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-11-26> (fetched 2026-12-01) | **NEW.** DRC **12 021 / 5 904 / 1 092 / 3 332** "data up to 24 November"; "**85.1%** of identified case contacts under follow-up in the affected provinces" — the eleventh reading of this indicator; eight provinces, **69 of 178 health zones**; provincial split Ituri 8 140/3 843, Nord-Kivu 3 181/1 779, Haut-Uélé 561/240, Tshopo 111/35, Bas-Uélé 13/4, Nord-Ubangi 10/1, Sud-Kivu 3/1, Sud-Ubangi 2/1; DRC data remain "under continuous review and harmonisation"; "given gaps in epidemiological information and limited contact follow-up, the outbreak in DRC is likely larger than currently reported"; community transmission ongoing |
| **S9** | **"Reported fatality ratios and surveillance data readiness: a test applied to health zones in the 2026 Bundibugyo virus disease epidemic, DRC"**, medRxiv **2026.07.28.26359162v2** — <https://www.medrxiv.org/content/10.64898/2026.07.28.26359162v2> (fetched 2026-12-01) | **NEW this run** (not previously assessed). Public cumulative confirmed cases and deaths to 2026-10-06 (8 728 / 4 205). Across 41 health zones with ≥10 cases, **Nord-Kivu zones have higher adjusted odds of a reported death than Ituri zones, OR 1.46 (95% CrI 0.99–2.14)**; "a **1.25-fold** difference in the ratio of death to case ascertainment between the provinces would suffice"; the OR ran **1.46–2.54** across five refit cut-offs and its lower limit crossed 1 at the latest; conclusion "**zone-level ratios are not yet interpretable as fatality**"; it "relies on public aggregate counts rather than individual patient records". **No absolute ascertainment level**; it supplies a RELATIVE, unstable, between-province quantity only |
| X3 | IHR Emergency Committee (second meeting, 2026-08-28) | "only approximately **20%** of BVD cases being identified through the follow up of listed contacts"; "three- to four-fold" under-ascertainment; "Deaths are considered a more reliable indicator of epidemic growth, given higher relative ascertainment of fatal outcomes" |
| X4 / X7 / X10 / X11 | WHO DON **619** (2026-10-08), **622** (2026-10-23), **625** (2026-11-06), **630** (2026-11-20) — e.g. <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON630> | The four death-location splits: 264 of 372; 307 of 482; 335 of 512; 452 of 720. DON630 also gives contacts seen 81% (threshold 95%), provincial follow-up Bas-Uélé 100 / Nord-Ubangi 99 / Haut-Uélé 86 / Ituri 86 / Nord-Kivu 77 / Tshopo 68 / Sud-Ubangi 63, and "ongoing undetected transmission". DON622 gives the national contact pool, **30 130** under follow-up |
| X12 | WHO Director-General's opening remarks, third IHR EC, **2026-11-17** — <https://www.who.int/news-room/speeches/item/who-director-general-s-opening-remarks-at-the-third-ihr-emergency-committee-meeting-on-bundibugyo-virus-disease-epidemic-in-the-democratic-republic-of-the-congo---17-november-2026> | "Insecurity is now one of the greatest obstacles to the response"; the Cantine-Aloya attack "killed 66 civilians, including three health workers"; "more than **1000 contacts were lost to follow-up**"; "two-thirds of confirmed deaths are still occurring outside of Ebola treatment centres, which tells us that infections are being identified too late"; "at the start of the outbreak, two laboratories could test for the virus. Today there are more than two dozen" |
| X20 | CASRAI news summary of DON630 and the third EC, **2026-11-21** — <https://casrai.org/news/who-keeps-bundibugyo-ebola-pheic-third-emergency-committee-2026> (fetched 2026-12-01) | Africa CDC's Director-General: "**over 65% of deaths occur in the community**" and "more than 80% of new cases emerge outside contact lists"; Dr Chikwe Ihekweazu: "about **400 to 500 cases** still identified each week". Used as **qualitative corroboration only** |
| S1 | Kabasele D. et al., *MMWR* 2026;75:554–556, indicators as of **2026-08-21** | "**59%** of confirmed Ebola deaths are occurring outside an ETU (target 0%)"; **72%** of validated alerts laboratory-tested (target >90%); 83% of alerts investigated within 24 h; **49%** SDB-team coverage of affected health zones; 15–20% of cases among known contacts |
| S2 / S3 / S4 / S5 / S6 | Earlier situational and modelling sources carried from previous runs | S2 the "critical four-week detection gap" and 273 403 displaced in Ituri; S3 mining communities, informal settlements, IDP sites; S4 ~40 tests/day early capacity; S5 (Verheyden et al., medRxiv 2026.08.19.26360792v2) "**no zone-specific ascertainment data** with which to test this directly"; S6 (*MMWR* 2026;75(22)) "the true number of BVD deaths … is **unknown**" |

**Abstentions and non-use, recorded this run.**
(i) **The "no newer DON" abstention is now VERIFIED, not assumed** (evidence §15). DON item URLs
were probed directly: `2026-DON626`…`630` return HTTP 200 (626 MERS–Qatar, 627 chikungunya–
Switzerland, 628 cVDPV1–Syria, 629 A(H5N1)–USA, **630 the BDBV outbreak**), and
`2026-DON631`…`638` return **HTTP 404**. DON630 (data as of 2026-11-17) therefore remains the
newest death-location split.
(ii) **The third EC's temporary recommendations (X18) contain no quantitative ascertainment
statement**, so X3's "three- to four-fold" from the *second* EC remains the latest EC
under-ascertainment statement, and it is **not** given its own route (it would double-count X1);
it enters only as the upper-edge reference in the D6 sensitivity grid.
(iii) **No new BDBV CFR study, serosurvey or capture–recapture analysis** of any kind. S9 is new
to this build but supplies only a relative, unstable between-province quantity.
(iv) **A WHO AFRO weekly sitrep still could not be used.** Search indicates Weekly External
Situation Report **27** (data as of 2026-11-15) reporting 442 confirmed cases and 239 confirmed
deaths in epi-week 46, but the primary document could not be retrieved, and the August AFRO
attribution flagged last run ("171 of 302, 56.6% community") is still unverified. Carried as
uncertainty #5; it moves nothing.
(v) From X1 only the **ratio** enters the arithmetic. Its `p_drc_national`, `death_ascertainment`,
`death_confirmation`, structural CFR and delay-corrected CFR enter only as **controls**.
(vi) X11's "452 of 720", X10's "335 of 512", X7's "307 of 482", X4's "264 of 372" and S1's "59%"
are **composition shares**; the contact-follow-up readings are **percentages**; X12's "1000
contacts lost" over X7's "30 130 contacts under follow-up" is a **contact-pool share**; X3's and
X16's "20%" / "more than 80%" are **route shares**; X17's "94 attacks" is a count of **attacks**
with no case or death denominator and enters nothing — **no external count enters any cumulative
total**. §4.3 uses the repository's own confirmed-death column to validate every DON denominator.
(vii) The preprints.org cascade preprint (202609.0256) and the Lancet ID Ituri stochastic-modelling
study remain **HTTP 403** and contribute nothing, as in every run since 2026-10-06.

### 1.7 Analysis scripts (this run)

| Script | Purpose |
|---|---|
| `reasoning/code/underreporting_evidence_2026-12-01.py` | Provenance audit; **independent derivation of `anchor_date` from the CSV text**; validation of every previous run's anchor; the M1 delay-adjusted CFR with the full delay / post-mortem / κ / free-delay-back-calculation battery; the M4 window decomposition; the M7 multi-stream test; the funnel ratio; the in-transit pool; the dark-indicator census; a monotonicity audit; §9 the four-DON death-location cross-walk and the DON630-vs-DON625 deconvolution; §9b the standing score of the carried-forward rule and the cost of this run's longer tail; §10 the 2026-10-30 harmonisation event; §11 external row-level corroboration (ECDC, WHO DON630, X1); §12 the eleven-reading ECDC contact-follow-up series, WHO's separate series, DON630's provincial spread and the ECDC provincial diffusion split; §13 the security share, the 94 verified attacks and **the WHO RRA v5 re-measurement of `F_CONTACT_ROUTE`**; **§14 the SCORING of last run's isolation-census direction assignment**; **§15 the DON item-URL probe**. Imports `scripts/underreporting_cfr_deconv_2026-09-15.py` **unmodified** and overrides only its three date constants |
| `reasoning/code/underreporting_nowcast_2026-12-01.py` | 400 000-draw Monte Carlo (seed 20261201). Every judgement call is a named, documented constant in its PARAMETERS block. **Writes the CSV** and prints the leg-1 and leg-A arithmetic and the sensitivity grid reproduced in §5 |
| `reasoning/code/underreporting_attrib_2026-12-01.py` | Attribution: the identical combination under last run's parameters on last run's data (both with last run's seed, for exact reproduction, and with this run's seed, for draw-comparability), last run's parameters on **this** run's data, and this run's parameters on this run's data, plus nine one-at-a-time swaps and seven counterfactuals (§6) |
| `reasoning/code/underreporting_selfcheck_2026-12-01.py` | **522** automated validity / coherence / schema / precision / provenance checks on the output CSV — all pass (§8). It does not import the generator |

Run with `/usr/local/bin/python3` (3.11.18, numpy 2.4.6, scipy 1.17.1). No file outside
`forecasts/underreporting/`, `reasoning/code/` and this document was created or modified. No
state-changing `git` command was run.

---

## 2. Frame

* `forecast_date` = **2026-12-01**; information cutoff **2026-12-01T01:00Z**; nothing published
  after it is used.
* Country = **DRC** only. Other countries enter only through the spillover forecast.
* **`anchor_date` = 2026-11-29**: the latest date on or before the cutoff on which the DRC series
  reports either cumulative confirmed cases or deaths. On that date it reports both, and it is also
  the series end. `anchor` = **12 366 confirmed cases, 6 082 confirmed deaths**. Derived from the
  CSV text by the evidence script and re-derived independently by the self-check script.
* **Target.** Of all true BDBV cases (by symptom onset) and deaths (by date of death) in DRC up to
  2026-11-29, whether or not ever tested, the fraction **ever** reported as a confirmed case or
  confirmed death — *including reports that arrive after the anchor*. Cases and deaths still in
  transit through the funnel are **not** underreporting here; they belong to the late-reporting task.
* **"True cases"** means symptomatic BDBV disease meeting the case definition. Asymptomatic and
  paucisymptomatic infection is deliberately excluded (§4.7, uncertainty #10).

---

## 3. Evaluation of the 2026-11-24 forecast against what has since been reported

Ascertainment is never directly observed, so "evaluation" means: did the ledger's subsequent
evolution behave as that run's reasoning said it would, and were its stated premises confirmed?

| The 2026-11-24 run said | What the ledger / the literature now shows | Verdict |
|---|---|---|
| uncertainty #4: "The isolation census has been given a direction, and the direction could be wrong… If the census is instead an unresolved backlog that ends in alerts never confirmed, leg B is too high and ρ_c is overstated" | The census **drained**: peak 2208 (2026-11-21) → **1194** at the anchor, a **46%** drawdown; funnel ratio 31.96 d → **17.41 d**; confirmations over the same nine days ran at **67.1/day** against 63.7/day the week before. A never-confirmed pool accumulates or is written off; it does not drain back to its pre-surge level while confirmations continue | **CONFIRMED, with a caveat.** The pessimistic reading is excluded. But most of the fall came in ONE day (2124 → 1161), which is as consistent with an administrative re-count as with a backlog clearing, and a suspect discharged as NEGATIVE was never a missed case. → leg B sd 0.078 → **0.075**; `RHO_C_SHOCK_SD` 0.177 → **0.173** |
| uncertainty #2: "This build has a demonstrated evidence-gathering blind spot… DON discovery depends on item-level search. There is no guarantee this is the only source being missed" | The remedy was **run**: DON item URLs probed directly. DON626–630 return HTTP 200 (only 630 is this outbreak), **DON631–638 return 404**. The absence of a newer split is now a measured fact | **CLOSED AND TESTED** for the DON channel → the single largest reason last run gave for holding `RHO_C_SHOCK_SD` no longer applies. (AFRO's sitreps remain the unresolved channel — uncertainty #2 is narrowed, not closed) |
| uncertainty #11: "Surveillance-performance indicators are thirteen weeks old apart from contact follow-up… `q` and D5's leg B rest on [S1]" | **Partly answered.** WHO's Rapid Risk Assessment v5 (2026-11-25, cut-off 2026-11-08) states "more than 80% of newly reported infections continue to be detected outside known contact lists", re-measuring `F_CONTACT_ROUTE` at ≤0.20 — the value in use. Africa CDC independently says "more than 80% of new cases emerge outside contact lists". **`q` and leg B's alert-testing anchor are still only S1, now fourteen weeks old** | **PARTLY RESOLVED** → leg A's sd 0.120 → **0.117**; `q` and leg B's **mean** held |
| "`s` is rebuilt on five measured segments… the unmeasured share of `s` falls 37.9% → 22.9%, and the newest measured share is 3 days stale instead of 25" — the basis of the −0.007 `CONF_KNOWN_SD` cut | **No new DON arrived.** The unmeasured share rises **22.9% → 26.8%** (1631 of 6082) and the newest measured share is **12 days** stale. The carried-forward tail grows from 97 deaths to **404** | **PARTLY REVERSED** → `CONF_KNOWN_SD` 0.071 → **0.074**. The validation credit (the rule was right to 0.36%) is **kept**; the coverage and staleness credits are handed back by half |
| "D6 … its vintage lag fell from 5 days to **zero** … its joint-fit convergence improved on every diagnostic. This is the first vintage requiring no stationarity assumption at all" — the basis of the +0.01 weight and the 0.165 → 0.140 cut | The ninth vintage's cut-off is **2026-11-24**, **five days** behind this anchor; the joint fit's lowest **bulk ESS fell 94 → 60** and **tail ESS 127 → 92**, both now below the 100 threshold, and the page says it "passes … with warnings" (divergences did fall 1 → 0, R-hat 1.02 → 1.022). The multiplier itself is **almost unchanged**, 2.0558 → **2.0508** | **BOTH GROUNDS REVERSED** → D6 weight **0.25 → 0.24** (back to D1) and its extra log-sd **0.140 → 0.154** (total 0.258 → **0.272**). The level-shift reading is *further confirmed* by a fifth reading near ~2.04, which is why the widening stops there |
| "`death_confirmation` reversed, 30% 0.356–0.443 → 0.36–0.45, ending three downward vintages" — worth +0.0005 on `known/true` | It **resumed its decline**: 30% **0.349–0.442**, 90% 0.237–0.643. Four of the last five vintages point down | **FALSIFIED** → that credit is withdrawn and a further step taken (part of the −0.002 on `known/true`) |
| "P_OBS_LOGIT_SD held at 0.180 … the back-calculation span widened to 0.023" | p_obs 0.5010 → **0.5019**; the joint MLE agrees to **four decimals** for a **seventh** run (κ̂ 0.5909); the back-calculation span **narrowed** to 0.502–0.524 (0.022) and is identified in **7 of 8** windows; the seven-reading expanding window again spans **0.0016**. Against that, X1's independent delay-corrected CFR moved 47.8% → 47.7% while this estimator rose, so the gap **widened** 2.3 → 2.5 pp | **Mostly confirmed** → `P_OBS_LOGIT_SD` cut 0.180 → **0.178** |
| uncertainty #12: "the re-cut 28-day grid **drops** the 488 cases before 2026-06-06 (4.1%)… the residual bias is still upward" | The grid re-cut again and now starts **2026-05-18**, covering **12 353 of 12 366 cases (99.9%)**. Only 13 cases are dropped — the omission bias is essentially **gone**. In its place the **first window clips again** (795 cases, 6.4%, p_obs,w = 0.2793 < p_bench) | **CHANGES FORM AGAIN.** The bias is still **up**, but it is now explicit and bounded (the clip caps that window at ρ_c,w = ρ_d) rather than an invisible omission |
| "the ρ_d cross-check bracket has essentially closed: the D6 inversion fell to 0.718 against the build's 0.713" | The D6 inversion now reads **0.721** against the build's **0.711** — a gap of 0.010, against 0.005 last week. The D4 inversion is **0.825** | **STILL ESSENTIALLY CLOSED**, slightly looser; no parameter moves on it |
| Seven days of data | 604 new confirmed cases, 307 new confirmed deaths. **Attribution: the data move is +0.0007 on ρ_c and +0.0000 on ρ_d** | **Effectively nil for a FOURTH consecutive week** |

**What changed as a result.** (i) **`RHO_C_SHOCK_SD` cut 0.177 → 0.173**, the first move since
2026-11-03, on the closed blind spot and the settled census. (ii) **`CONF_KNOWN_SD` widened 0.071 →
0.074** as the unmeasured tail grew. (iii) **D6 re-read at 2.0508× with log-sd 0.272** and its
weight cut 0.25 → 0.24. (iv) **`KNOWN_TRUE_MEAN` cut 0.837 → 0.835.** (v) **D5 leg A raised
0.743 → 0.744 with sd cut 0.120 → 0.117**; **leg B sd cut 0.078 → 0.075.** (vi)
**`P_OBS_LOGIT_SD` cut 0.180 → 0.178** and **`RHO_D_SHOCK_SD` cut 0.095 → 0.094.** (vii) p_bench,
`q`, `S_EARLY_UPLIFT`, D4, leg B's mean, the transit adjustment and `s`'s construction are
**held**, with reasons in §4.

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

**Why it is not just reporting delay.** The naive crude CFR 6082/12366 = 0.4918 understates the
CFR among *resolved* cases because deaths among recent cases have not yet happened or been
reported. The M1 (Nishiura) estimator corrects exactly that: with the B1 hospitalisation→death pmf
(mean 4.2 d, sd 6.4 d), the known-outcome fraction is **u_T = 0.9800**, so

> p_obs = (D/C)/u_T = 0.4918 / 0.9800 = **0.5019**.

Delay is therefore *removed* before any ascertainment inference, which is what keeps this task
separate from the late-reporting task.

**Corroboration of p_obs.**

| Control | Value | Reading |
|---|---|---|
| Nishiura M1 at the anchor | **0.5019** | the applied value |
| Joint deaths+recoveries Poisson MLE (κ̂ = 0.5909) | **0.5019** | agrees to **four decimals**, a **seventh** consecutive run |
| Free-delay Poisson back-calculation, eight windows | θ ∈ **0.502 – 0.524**, identified in **7 of 8** | **brackets** the estimate; span **0.022** (0.023 last run — *narrower*) |
| Mirror-frontier control | **= the applied value** | the frontier *is* the anchor; the control collapses into the estimate |
| Same estimator at last run's anchor (2026-11-20) | **0.5010** | reproduces the 2026-11-24 publication exactly |
| Delay-pmf battery | 0.4974 (fast 2.5/4.0) – **0.5019** (central) – 0.5152 (slow 9.0/5.0); onset-basis 7.5/6.8 → 0.5108 | spread −0.005 / +0.013 |
| Post-mortem-confirmation mixture, φ = 0.2 / 0.35 / 0.5 | 0.5000 / 0.4987 / 0.4973 | at most −0.005 |
| Expanding window, last seven readings (11-23 →) | 0.5009 → 0.5013 → 0.5018 → 0.5016 → 0.5025 → 0.5022 → **0.5019** | range **0.0016** |
| X1's independent delay-corrected confirmed-case CFR | **47.7% (90% CrI 44.6–51.0%)** | centre 2.5 pp **below** (2.3 pp last run); interval still covers |

`P_OBS_LOGIT_SD` **cut 0.180 → 0.178**: three narrowing considerations (a third zero-gap week, a
seventh four-decimal MLE agreement, a *narrower* back-calculation span identified in 7 of 8
windows, plus ECDC matching all four columns of a ledger row) against one widening one (X1's
independent figure moved 0.1 pp further away while this estimator rose 0.0009, so the gap widened
2.3 → 2.5 pp, and the expanding window has drifted gently up inside its 0.0016 range).

**The benchmark.** p_bench ~ Beta(mean **0.370**, sd **0.082**) — the BDBV CFR that *complete*
ascertainment would show. The mean rests on **B3g**, the only ascertainment-adjusted BDBV CFR
(0.314 pre-intervention, 0.251 post, ~15% under-ascertainment), which pools the two primary BDBV
investigations at (39+34)/((116+62)/0.85) = **0.349** rather than their uncorrected 73/178 = 0.410;
it is held up from there by B3c's in-ETC 0.50 and B3f's +3.8 pp/day diagnostic-delay coefficient,
and kept near the case-weighted pool rather than the outbreak-level pools (B3d 0.328, B3e 0.34,
B3f 0.248). **Held for a ninth run**: no new BDBV CFR evidence of any kind exists, and S9 supplies
only a relative between-province quantity.

**The identity (M2, generalised).** Russell's form assumes perfect death ascertainment; here

> **ρ_c = ρ_d · p_bench / p_obs**, with p_bench/p_obs = 0.370/0.5019 = **0.7372**.

At the drawn medians this route gives **D1 = 0.512** (50% 0.420–0.615; 90% 0.306–0.782).

### 4.2 D1b — the same identity per 4-week window (→ **cases**)

Applying one cumulative cCFR to 28 weeks assumes ascertainment was constant; B6 measured the
opposite. The identity is therefore applied per 4-week window and recombined as a **true-case-
weighted harmonic mean**, which is what "reported ÷ true" means for a cumulative total.

| window | ΔC | p_obs,w | ρ_c,w/ρ_d |
|---|---|---|---|
| 2026-05-18 … 06-14 | 795 | **0.2793** | **1.0000 (CLIPPED)** |
| 2026-06-15 … 07-12 | 1155 | 0.4731 | 0.7821 |
| 2026-07-13 … 08-09 | 2418 | 0.5687 | 0.6506 |
| 2026-08-10 … 09-06 | 2305 | 0.5262 | 0.7031 |
| 2026-09-07 … 10-04 | 1917 | 0.4686 | 0.7896 |
| 2026-10-05 … 11-01 | 1929 | 0.5068 | 0.7301 |
| 2026-11-02 … 11-29 | 1834 | 0.5181 | 0.7141 |

Harmonic recombination = **0.7308** clipped (0.7393 unclipped). The cumulative form (D1) is 0.7372,
so D1b sits **0.9% below D1**.

**Uncertainty #12 changes form again, and on balance improves.** The grid now starts at 2026-05-18
and covers **12 353 of 12 366 cases (99.9%)**, against 95.9% last run: the omission bias that last
run carried is **gone** (13 cases). In its place the **first window clips**, assigning the *upper
bound* ρ_c,w = ρ_d to the outbreak's least-ascertained phase (795 cases, 6.4% of the total). The
residual bias is therefore still **upward**, but it is now explicit, bounded and visible in the
table rather than invisible in an omission. The remedy is *not* to shift weight to D1, which
applies no ascertainment-drift correction at all, so the D1/D1b pair keeps a combined weight of
0.44 and the bias is carried as a stated uncertainty.

At the drawn medians, **D1b = 0.507** (50% 0.419–0.602; 90% 0.307–0.736).

### 4.3 D2 — community deaths, unsafe burials, the confirmed-only ledger (→ **deaths**)

ρ_d is built mechanistically as Gibbons' two legs:

> ρ_d = (confirmed / known) × (known / true), then a logit-scale structural shock.

**Leg 1 — confirmed/known.** Deaths inside a treatment centre are confirmed by construction. With
`s` = the share of **confirmed** deaths occurring **outside** a centre, `q` = P(a known
out-of-centre death is **ever** confirmed) and `a` = the centre share of **known** deaths,

> (1−a)q / (a + (1−a)q) = s  ⟹  a = q(1−s)/(s + q(1−s)),  confirmed/known = a + (1−a)q.

`s` is a **confirmed-death-weighted cumulative** average. Its **weights are the repository's own
confirmed-death increments**; only the **shares** are external. All four DON denominators are
cross-walked against the repository's confirmed-death column (evidence §9), and all four still
hold at the new anchor:

* D(2026-10-06) = 4205; 4205 − 372 = **3833** = D(2026-09-24) → DON619's window, **exact**;
* D(2026-10-20) = 4687; 4687 − 482 = **4205** = D(2026-10-06) → DON622's window, **exact**;
* DON625's 512 deaths "since 21 October" against the ledger's D(11-03) − D(10-20) = **511** — off by **1**;
* DON630's 720 deaths "since 28 October" against the ledger's D(11-17) − D(10-27) = **718** — off by **2**.

**DON630's window overlaps DON625's**, so it is deconvolved rather than used raw (unchanged from
last run, re-derived here):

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
| 2026-10-21 … 2026-11-03 | 511 | **0.65558** | measured, DON625 |
| 2026-11-04 … 2026-11-17 | 480 | **0.61661** | derived (deconvolved) from DON630 |
| 2026-11-18 … 2026-11-29 | **404** | **0.61661** | **unmeasured** — carries the DON630 residual (**12 days**) |
| **total** | **6082** | **s = 0.63837** | (prior run 0.63953) |

`s` **falls** 0.63953 → 0.63837 purely because the growing tail carries the *lower* DON630
residual share. Africa CDC's "over 65%" (X20) and the WHO DG's "two-thirds" (X12) both sit just
**above** this cumulative figure, which is what a cumulative average of a risen-then-fallen series
should do. Then with **q = 0.77** (S1's measured 72% of validated alerts laboratory-tested, shaded
**up** by 0.05 because the target is *ever* confirmed and fatal alerts attract post-mortem
swabbing, shaded **down** from anything higher by S1's 49% SDB coverage and B13's 1.73× insecurity
odds of an unsuccessful burial; **held**, and now **fourteen weeks** stale):

* a = 0.77 × 0.36163 / (0.63837 + 0.77 × 0.36163) = 0.27846 / 0.91683 = **0.30372**
* confirmed/known (mechanistic) = 0.30372 + 0.69628 × 0.77 = **0.83986**
* blended 0.75 / 0.25 with the mature-response analogue **0.878** = **0.84939**
* published centre = 0.84939 − 0.005 = **0.844** (unchanged for a sixth run, re-derived each time)

**sd WIDENED 0.071 → 0.074.** Last run's −0.007 cut had three named components; two of them are
properties of the *current* evidence and decay as the tail grows, while the third is permanent:

1. **+0.002 COVERAGE REVERSES.** The share of cumulative confirmed deaths in **unmeasured**
   segments rises 22.9% → **26.8%** (1631 of 6082: the 1227-death interpolated gap plus a
   404-death, twelve-day tail). It is still far better than the 37.9% that preceded last run's
   cut, so only half of that −0.004 is returned.
2. **+0.001 STALENESS REVERSES.** The newest **measured** share is **12 days** stale at the anchor,
   against 3 days last run (and 25 the run before).
3. **0.000 VALIDATION IS KEPT.** The carried-forward rule was scored last run — the 2026-11-17 run
   carried DON622's 0.63693 across 881 deaths and the two reports that then arrived measured that
   ground at 0.63921, an error of **+0.00228** (0.36% relative). That is a permanent fact about the
   rule, which is being applied again here, so its −0.001 is not handed back.
4. **Not reinstated at all:** none of the "we may simply have missed a DON" widening that the
   2026-10-27 … 2026-11-17 runs applied, because the absence is now **verified** (§1.6(i)).

**Not released, which is why the sd stays at 0.074 rather than returning to 0.078:** `q = 0.77` is
a shaded judgement, fourteen weeks unmeasured, and the single largest contributor to this leg's
spread; `S_EARLY_UPLIFT` is a judgement applied to 2606 deaths (43% of the weight) with an
unverified August AFRO attribution pointing the other way (uncertainty #5); ECDC still says DRC
data are "under continuous review and harmonisation"; and the two newest DON denominators are off
the ledger by 1 and 2 deaths.

**Leg 2 — known/true, cut 0.837 → 0.835 (sd 0.084 held).** Deaths that never generate any alert
at all.

* **DOWN (−0.0025).** X1's `death_confirmation` **resumed its decline**: 30% 0.36–0.45 →
  **0.349–0.442**, 90% 0.249–0.636 → 0.237–0.643. Last run recorded this parameter as having
  reversed after three downward vintages and took +0.0005 for it; that credit is **withdrawn** and
  a further step taken, because four of the last five vintages now point the same way.
  `death_ascertainment` is flat (0.878–0.914 → 0.878–0.915); it still sits **above** this build and
  is still **not** used as an input.
* **DOWN (−0.0025).** The security picture is now quantified at national level for the first time:
  WHO has verified **at least 94 attacks on health care in the DRC** and states that "insecurity
  remains a significant obstacle" (X17, 2026-11-27); the PHEIC was **maintained** on 2026-11-25
  with the Committee Chair citing "the high number of Ebola-related deaths". B13 quantifies the
  burial consequence (1.73× odds of an unsuccessful burial). Diffusion continues into the
  worst-followed ground: Ituri's share of cumulative confirmed cases **68.8% → 67.71%**, Nord-Kivu
  **26.46%** and growing with contact follow-up 77% against Ituri's 86%, and **69 of 178** health
  zones affected against 68 last run (X19).
* **UP (+0.0015).** Contact follow-up printed its best post-dip reading, **85.1%** (X19) — the
  highest since the 2026-10-30 baseline — lifting the six-reading post-dip level to 82.65%.
* **UP (+0.0015).** **S9** finds Nord-Kivu zones have *higher* adjusted odds of a reported death
  than Ituri zones (OR 1.46, 95% CrI 0.99–2.14), consistent with a ~1.25-fold difference in the
  **death-to-case** ascertainment ratio. If that is the mechanism, the diffusion into Nord-Kivu
  penalised above damages the **case** side more than the **death** side, so part of the diffusion
  penalty does not belong on this leg. The estimate is unstable across cut-offs (its CrI crosses 1
  at the latest), so it offsets rather than reverses.

Held up structurally by X3's "Deaths are considered a more reliable indicator of epidemic growth,
given higher relative ascertainment of fatal outcomes", and by the fact that ~62–71% of *confirmed*
deaths are community deaths — which proves community deaths reach and pass through the system at
scale rather than vanishing.

**Net −0.002.** There is still **no direct measurement** of this quantity, which is why its sd
stays the widest in the build.

**Structural shock `RHO_D_SHOCK_SD` cut 0.095 → 0.094** — the provenance of the *counts* is the
best it has been: a third consecutive zero-day frontier gap with an empty `insp_fallback`; a
seventh clean retrospective validation; ECDC matching all four columns of the 2026-11-24 row for a
second consecutive week, with its eight-province case and death splits summing **exactly** to that
row; X1's denominator the same row; 23 days without a mirror-vs-scrape conflict. The cut is only
0.001 because ECDC still repeats the "continuous review and harmonisation" caveat and, unlike last
week, the external corroboration sits **5 days behind** the anchor, so the anchor row itself is
uncorroborated.

**Result: ρ_d median 0.711** (50% 0.642–0.774; 90% 0.535–0.851) → factor **1.41** (90% 1.18–1.87).

### 4.4 D3 — funnel pressure, testing backlog, contact-tracing gaps, access (shape the shocks)

Not a route of its own; it sets the structural shocks and bounds D5.

* **Contact follow-up — now eleven readings, and at its best post-dip level.** ECDC:
  **87.2 (10-30) → 84.0 → 83.9 → 82.7 → 69.8 (11-09) → 79.7 → 85.5 → 80.9 → 83.1 → 81.6 →
  85.1 (11-26)**. The 69.8% now sits **6.00 sd** below the mean of the other ten (83.4%, sd
  2.3 pp). The robust level is the mean of the **six** post-dip readings, **82.65%** (82.16% on
  five last run). WHO's separately defined "proportion of contacts seen daily over the previous
  14 days" reads **80.4 → 79.7 → 86 → 81%** across DON619, 622, 625 and 630.
* **The contact-ROUTE share is re-measured.** X16 (WHO RRA v5, 2026-11-25, cut-off 2026-11-08):
  "more than 80% of newly reported infections continue to be detected outside known contact lists",
  i.e. **at most 20%** through the contact route — the value `F_CONTACT_ROUTE` has carried from X3
  since 2026-08-28. Africa CDC says the same thing independently (X20). The parameter is held; what
  changes is that it is **21 days** stale instead of 92.
* **Suspected cases never tested.** S1's 72% of validated alerts laboratory-tested (target >90%) is
  still the only measurement, now **fourteen weeks** old. The ledger's own suspected-case columns
  have been dark for 119–143 days, so **this signal cannot be re-measured from the repository** —
  recorded as a limitation, not estimated.
* **In-repo proxy — the census surge REVERSED, and last run's direction assignment is scored.**
  Census ÷ 7-day confirmation rate: 25.80 (11-14) → 26.41 → 24.45 → 24.96 → 31.03 → 31.96 (11-20)
  → **34.73 (11-21, peak)** → 32.75 → 18.02 → 18.74 → 21.36 → 18.28 → 16.50 → 17.21 →
  **17.41 d** at the anchor, on a census that went 2208 → **1194**. Over 2026-11-20 … the anchor
  the census fell 842 while confirmations ran at **67.1/day** against 63.7/day the week before: the
  pool drained **partly into confirmations and partly out of the system**. What last run's
  pessimistic reading required — a pool accumulating towards never being confirmed — is
  **excluded**. *Caveat, and the reason only a small credit is taken:* most of the fall came on a
  single day (2026-11-22 → 23, 2124 → 1161, −45%), as consistent with an administrative re-count
  as with a backlog clearing; and a suspect discharged as **negative** was never a missed case, so
  this census identifies ascertainment only weakly in either direction. Consequences in §4.7.
* **Access and insecurity.** X17's 94 WHO-verified attacks on health care is the first national
  quantification; X12's Cantine-Aloya attack (66 civilians killed, >1000 contacts lost) and
  "insecurity is now one of the greatest obstacles" stand. Earlier: X2's "conflict, insecurity,
  displacement, and limited access"; X3's "some affected areas remain outside government control";
  S3's mining communities, informal settlements and IDP sites; S2's 273 403 displaced in Ituri.
* **Count harmonization.** ECDC still says DRC data are "under continuous review and
  harmonisation", but the one concrete episode (+314 then −314 Ituri deaths) has **not repeated in
  23 days**. Carried in `CONF_KNOWN_SD` and in both shocks.

### 4.5 The M7 test — is the ledger's movement real, or is ascertainment changing?

Nyenswah's test: if independent streams move together, the change is real; if they diverge,
ascertainment is moving. Two weeks before the anchor → at the anchor:

| stream | 2026-11-15 | 2026-11-29 | change |
|---|---|---|---|
| confirmed cases/day | 63.1 | 68.6 | **+8.6%** |
| confirmed deaths/day | 34.1 | 35.7 | **+4.6%** |
| recoveries/day (lagging) | 22.6 | 19.9 | **−12.0%** |
| isolation census | 1681 | 1194 | **−29.0%** |

The two incidence streams moved **up together and by similar amounts**, which reads as a genuine
(modest) re-acceleration rather than an ascertainment artefact. The two *stock/throughput* streams
both fell, consistent with the census surge draining. The incremental CFR **fell**: 0.5448 →
**0.5208** over 7 days, and after the delay correction the CFR is essentially flat (p_obs 0.5010 →
0.5019, **+0.0009**), so almost all of the incremental move is composition — as it has been for a
month. This is one reason `RHO_C_SHOCK_SD` is cut by only 0.004 rather than more.

### 4.6 D4 — external analogue prior on the EVD case reporting rate (→ **cases**)

Beta(mean **0.608**, sd **0.133**), mean **held for a fourteenth run**; weight **held at 0.17**.
Anchors: Gignoux capture–recapture 0.26 (0.34 on the union of lists); CDC/Meltzer 0.40; B6's Sierra
Leone districts 0.27–0.68 in Oct 2014 rising to ≥0.83 by Mar 2015; Scarpino 0.83; B12's
DRC-specific 0.68–0.96; B9's 6% unrecognised symptomatic EVD; B3g's species-matched 0.85 (95% CrI
0.68–0.97) with a serosurvey cross-check at 0.79. B6's "maturing response" premise — the main
reason the mean sits as high as 0.608 — is pulled **both** ways again this week (the best contact-
follow-up reading since 2026-10-30 against 94 WHO-verified attacks), and both of those are *this
outbreak's* evidence, which belongs in D5 and in the death legs. Drawn median **0.615**.

### 4.7 D5 and D6 — this outbreak's own funnel, and the external estimate of its ascertainment

**D5 — the measured surveillance funnel, two Gibbons legs.**

*Leg A* = P(a true symptomatic case ever becomes a validated alert), **raised Beta(0.743, 0.120) →
Beta(0.744, 0.117)** by the established follow-up formula on an eleventh reading:

> `CONTACT_FU_NOW` = mean(0.797, 0.855, 0.809, 0.831, 0.816, **0.851**) = **0.8265**
> follow-up ratio = 0.8265 / 0.8720 = **0.94782**  *(last run 0.94220)*
> follow-up multiplier = 1 − (1 − `EVER_RECOVERY`) × `F_CONTACT_ROUTE` × (1 − ratio)
> = 1 − 0.5 × 0.20 × 0.05218 = **0.99478**
>
> security share = 1000 contacts lost (X12) / 30 130 under follow-up (X7) = **0.03319** (unchanged)
> security multiplier = 1 − 0.5 × 0.20 × 0.03319 = **0.99668**
>
> leg A mean = 0.750 × 0.99478 × 0.99668 = **0.744**

with `CONTACT_FU_PREV` = 0.872 (ECDC 2026-10-30, the reading the original 0.750 was set against),
`F_CONTACT_ROUTE` = 0.20 (X3, now re-measured by X16) and `EVER_RECOVERY` = 0.50 (half the loss
recovered because the target is *ever* becoming a validated alert). For comparison: without the
security term leg A would be **0.7461**; undamped (`EVER_RECOVERY` = 0) **0.7372**; scaling the
whole funnel by the follow-up ratio **0.7109**. The **94 verified attacks are deliberately not
turned into a leg-A term**: they are a cumulative count of attacks with no denominator in contacts,
cases or deaths, and this build does not move means on quantities it cannot express as a share;
they are carried on the death side and in `RHO_C_SHOCK_SD`.

Leg A's **sd is cut 0.120 → 0.117**, deliberately small, with two named reasons: **−0.002**
because `F_CONTACT_ROUTE`, the lever this whole adjustment runs through, has been independently
re-measured by X16 and agrees with the value in use (it was the stalest input in the build);
**−0.001** because the indicator has produced six post-dip readings in a 79.7–85.5 band, the newest
the highest since the pre-dip baseline. **Not released:** DON630's provincial spread (63% to 100%)
is dispersion the national figure hides entirely and the outbreak is diffusing into the
worst-followed provinces; and X16's own framing — more than 80% of new infections found *outside*
contact lists — says detection is overwhelmingly reactive, which is exactly the part of leg A that
nothing measures. Leg A remains bounded above because BDBV disease is severe enough that most
symptomatic cases eventually seek care, and B9 found unrecognised symptomatic EVD equal to only 6%
of an intensively followed cohort; it is held down by X3/X16's ~20% contact-derived detection,
S1's 15–20% known-contact share, DON630's "ongoing undetected transmission", and ECDC's standing
judgement that the outbreak is "likely larger than currently reported".

*Leg B* = P(ever confirmed | validated alert) ~ Beta(0.78, **0.075**): **mean held, sd cut from
0.078**. This is where the census scoring lands. The pessimistic reading of the surge — an
unresolved backlog ending in alerts never confirmed — is **excluded** by the 46% drawdown, so the
sd that was held wide for it can be narrowed; but only by 0.003, because the fall was concentrated
in one day (possibly administrative), a suspect discharged as negative was never a missed case,
and the left-hand funnel remains dark so the *inflow* still cannot be observed. The **mean** does
not move: S1 is fourteen weeks old and nothing re-measures alert testing.

Drawn median of the product **0.585** (was 0.584). **Weight held at 0.15.**

**D6 — the external model-based ascertainment estimate for this outbreak.** X1 at its ninth
vintage (cut-off **2026-11-24**, pages updated 2026-11-30). **Only the ratio is used.**

> M_median = midpoint of the 30% interval ÷ X1's own confirmed denominator
> = (22 492 + 26 813)/2 ÷ 12 021 = 24 652.5 / 12 021 = **2.0508×**
> M_90%low = 17 228 / 12 021 = **1.4332×**;  M_90%high = 36 013 / 12 021 = **2.9958×**
> lognormal log-median ln 2.0508 = 0.71821; log-sd from the tails (0.71821−0.35986)/1.645 = 0.2178
> and (1.09722−0.71821)/1.645 = 0.2304 → X1's own implied **≈ 0.2241** (0.2172 last vintage)

**Target alignment.** X1's ratio is (confirmed *by the cut-off*) / (infections *to date*); the
target here is (*ever* confirmed) / (true cases with *onset* by the anchor). Two corrections, both
raising the ratio: (i) cases already onset but not yet confirmed will still be confirmed — at the
anchor confirmation rate of 68.6/day the in-transit pool is 3.9% (7 d), 5.5% (10 d) or 7.8% (14 d)
of the confirmed total; (ii) X1's denominator includes people infected but not yet symptomatic,
~2.5–3.5% at a ~7-day incubation. Combined (1+0.039…0.078)/(1−0.025…0.035) = **1.066–1.117**,
midpoint 1.092, applied as Normal(**1.09**, 0.05) truncated to [1.00, 1.20] — **held**. Because
the vintage lag is **five days** again, this is once more a definitional translation *plus* a
stationarity assumption; the latter is priced in the log-sd, not here. Drawn median **D6 = 0.531**
(was 0.530).

**log-sd 0.258 → 0.272.** The extra (non-X1) component is widened **0.140 → 0.154**, reversing
most of last run's cut for reasons that are the exact mirror images of the reasons given for it:
the **five-day stationarity assumption is back** (zero lag last run); **convergence deteriorated on
the two diagnostics that were cited** — lowest bulk ESS 94 → **60**, lowest tail ESS 127 → **92**,
both now below the 100 threshold, with the page itself saying the joint fit "passes … with
warnings" (against which divergences fell 1 → 0 and R-hat is unchanged at 1.022). The one reason
*not* to widen further is that the **level-shift reading is further confirmed**: nine vintages
2.242 → 2.204 → 2.226 → 2.250 → 2.027 → 2.071 → 1.977 → 2.056 → **2.051**, with the last five
around ~2.04 at a log-sd of ~0.019. Not released either: X1's "not a measurement" caveat, its
fitting of DRC ascertainment as a single value across the window although "ascertainment probably
rose", and its being fitted to aggregate counts "with no line list or reporting-completeness data".
Total √(0.2241² + 0.154²) = **0.2719**. At 0.272 the implied 90% multiplier range is
**1.31–3.21×**, which still reaches X3's "three- to four-fold" at its upper edge.

**Weights: 0.27 D1 / 0.17 D1b / 0.17 D4 / 0.15 D5 / 0.24 D6.** D6 is **lowered 0.25 → 0.24**,
giving back exactly the +0.01 last run granted it. Last run's two stated grounds were a zero
vintage lag and improved joint-fit convergence; **both have reversed**. The move is symmetric with
last run's and is taken for the same reasons in reverse, *not* for the direction the multiplier
moved — which is almost nil (2.0558 → 2.0508). The 0.01 goes back to **D1**. The sensitivity grid
shows the weight is nearly flat anyway (ρ_c runs 0.552 → 0.548 from weight 0 to 0.50).

Routes are combined on the **logit** scale, then a `RHO_C_SHOCK_SD = 0.173` logit-scale shock
(**cut from 0.177**, the first move since 2026-11-03). The narrowing rests on the two questions
that settled: the demonstrated blind spot is **closed and tested**, and the census question
resolved in the direction that reduces risk; plus the re-measurement of `F_CONTACT_ROUTE` and the
best provenance week in the series. The cut stops at 0.004 because S9 has now put a number on
**zone-level ascertainment heterogeneity** (OR 1.46, 95% CrI 0.99–2.14; "zone-level ratios are not
yet interpretable as fatality") while S5 confirms there is no zone-level ascertainment data to
resolve it; X16 says detection is overwhelmingly reactive; 94 attacks on health care are verified;
the left-hand funnel is dark for 119–143 days; D6's vintage lag is back to five days; and D1b's
first window clips again. Everything is capped at `RHO_MAX = 0.97`.

---

## 5. Combination, cross-check and sensitivity

| route | weight | median ρ_c | 50% | 90% |
|---|---|---|---|---|
| D1 CFR-ratio | 0.27 | 0.512 | 0.420–0.615 | 0.306–0.782 |
| D1b window-decomposed | 0.17 | 0.507 | 0.419–0.602 | 0.307–0.736 |
| D4 external analogue | 0.17 | 0.615 | 0.518–0.706 | 0.379–0.817 |
| D5 surveillance funnel | 0.15 | 0.585 | 0.508–0.657 | 0.396–0.750 |
| D6 external model | 0.24 | 0.531 | 0.442–0.640 | 0.338–0.836 |
| **combined ρ_c** | | **0.553** | 0.492–0.617 | 0.410–0.721 |
| **ρ_d (D2 build)** | | **0.711** | 0.642–0.774 | 0.535–0.851 |

**Coherence.**

* realised ρ_d/ρ_c (median of the ratio) = **1.267**; the pure identity would require
  p_obs/p_bench = **1.356**. The combined estimate is therefore slightly *less* case-pessimistic
  than the CFR identity alone (the pure CFR route would give ρ_c = 0.524), because D4 and D5 sit
  above it while D6 sits just below.
* The implied **effective complete-ascertainment CFR** is 0.5019 × 0.553/0.711 = **0.390**, against
  the p_bench prior mean 0.370 — inside the p_bench distribution, on its upper side.
* **Non-circular cross-checks on ρ_d** (invert the identity using a route that does *not* use ρ_d):
  via D4 → 0.608 × 0.5019/0.370 = **0.825**; via D6 → **0.721**; the D2 mechanistic build
  **0.711**. The D6 inversion sits 0.010 above the mechanistic build (0.005 last week) — still
  essentially agreeing, so no parameter moves on it. The D4 inversion remains well above, as it
  has throughout, because D4 is an analogue prior with no BDBV- or DRC-2026-specific content.
* **Implied totals** (context only; the CSV reports rates and factors): true cases ≈ **22 348**
  (90% 17 145 – 30 186), ~9 982 never reported; true deaths ≈ **8 550** (90% 7 146 – 11 367),
  ~2 468 never reported; implied true crude CFR **0.383**.
* **External scale check.** X1's infection median at its 2026-11-24 cut-off is **24 652**; this
  estimate's true-*case* median at that same date (12 021 ÷ 0.553) is **21 725**. Lower, as it must
  be, because this task's denominator excludes asymptomatic and pre-symptomatic infection
  (B14/B15). At the anchor itself the true-case median is 22 348.
* **X12's "two-thirds of confirmed deaths are still occurring outside of Ebola treatment centres"**
  and **X20's Africa CDC "over 65%"** both corroborate the death-weighted cumulative `s` = 0.6384
  from just above, which is what a cumulative average should show when the most recent measured
  window (0.6166) is below the earlier ones.

**Sensitivity (medians, from the generator's own grid).**

| lever | value → ρ_c |
|---|---|
| p_bench | 0.248→0.477 · 0.314→0.520 · 0.349→0.542 · **0.370→0.555** · 0.410→0.580 · 0.490→0.630 · 0.518 (X1's structural CFR/infection)→0.647 |
| p_obs | 0.460→0.573 · 0.4918 (crude)→0.557 · 0.4974→0.554 · 0.5010 (last run)→0.553 · **0.5019→0.552** · 0.5108→0.548 · 0.5152→0.547 · 0.540→0.537 |
| D6 multiplier | 1.40→0.613 · 1.4332→0.607 · 1.80→0.565 · 2.0558 (last run)→0.547 · **2.0508→0.547** · 2.25→0.536 · 2.9958→0.506 · 3.50→0.492 · 4.00→0.481 |
| D4 mean | 0.50→0.533 · 0.55→0.541 · **0.608→0.551** · 0.70→0.569 · 0.79→0.588 · 0.85→0.605 |
| D5 leg A mean | 0.550→0.530 · 0.650→0.541 · 0.7109 (indicator at face value)→0.549 · 0.735→0.552 · 0.743 (last run)→0.553 · **0.744→0.553** · 0.750 (pre-dip anchor)→0.554 · 0.800→0.560 |
| D6 weight | 0.00→0.552 · 0.12→0.554 · **0.24→0.553** · 0.25 (last run)→0.553 · 0.35→0.552 · 0.50→0.548 |

| lever | value → ρ_d |
|---|---|
| s (out-of-centre share) | 0.59→0.722 · 0.6206→0.717 · **0.63837→0.715** · 0.63953 (last run)→0.715 · 0.65→0.714 · 0.669→0.711 · 0.70→0.707 · 0.75→0.700 |
| confirmed/known | 0.800→0.677 · 0.820→0.694 · 0.835→0.707 · **0.844→0.715** · 0.878→0.744 · 0.930→0.788 |
| known/true | 0.760→0.648 · 0.800→0.683 · **0.835→0.713** · 0.837 (last run)→0.715 · 0.880→0.751 · 0.896 (X1's `death_ascertainment` 30% midpoint)→0.765 · 0.910→0.777 |
| `CONF_KNOWN_SD` (this run's one death-side interval move) | 0.071 (last run) → ρ_d 90% [0.538, 0.848], width **0.310** · **0.074 (applied) → [0.536, 0.850], width 0.315** · 0.078 → [0.531, 0.854], width 0.323 |

(The single-lever ρ_c/ρ_d values differ from the published medians by ≤0.003 because each lever is
re-drawn with the shock resampled; the published figures are the full joint draw.)

Three readings worth stating. First, **ρ_c is still far more sensitive to p_bench than to anything
measured**: the defensible span 0.248–0.518 moves ρ_c from 0.477 to 0.647. Second, **the whole of
this week's case-side evidence is worth almost nothing to the centre** — the leg-A lever moves ρ_c
by 0.000 over the change actually applied, and the D6 weight lever by 0.000 — which is why the
case median moved +0.001; what this week's evidence actually bought was a **re-shaping of the
interval**. Third, **the two interval moves point in opposite directions and both are visible**:
`CONF_KNOWN_SD` adds 0.005 to ρ_d's 90% width while `RHO_C_SHOCK_SD` removes ~0.007 from ρ_c's,
which D6's wider log-sd then more than replaces.

---

## 6. What changed versus the 2026-11-24 run — and an explicit attribution

| Quantity | 2026-11-24 | 2026-12-01 | Why |
|---|---|---|---|
| anchor_date / values | 2026-11-20, 11 762 / 5 775 (mirror, 0 d gap) | **2026-11-29, 12 366 / 6 082 (mirror, 0 d gap)** | Ledger. Third consecutive zero-gap, mirror-carried anchor |
| p_obs | 0.5010 (logit sd 0.180) | **0.5019 (sd 0.178)** | Series. Seven-reading range 0.0016; seventh four-decimal MLE agreement at κ̂ 0.5909; back-calculation span narrowed 0.023 → 0.022, identified 7/8; X1's independent figure now 2.5 pp below (was 2.3) |
| p_bench | 0.370 (sd 0.082) | **0.370 (sd 0.082)** | Held. No new BDBV CFR evidence of any kind |
| `s` (out-of-centre share) | 0.63953, tail 97 deaths / 3 d | **0.63837, tail 404 deaths / 12 d** | **No new DON** (verified absence). The growing tail carries the lower DON630 residual share |
| confirmed/known | 0.844 (sd 0.071) | **0.844 (sd 0.074)** | Centre re-derived unchanged; sd +0.003 as coverage (22.9 → 26.8% unmeasured) and staleness (3 → 12 d) reverse; the validation credit is kept |
| known/true | 0.837 (sd 0.084) | **0.835 (sd 0.084)** | `death_confirmation` resumed its decline; 94 WHO-verified attacks; diffusion into Nord-Kivu — offset by the best contact-follow-up reading and by S9's relative death-vs-case ascertainment finding |
| ρ_d shock | 0.095 | **0.094** | Best provenance week in the series, minus the fact that the corroboration now sits 5 d behind the anchor |
| **ρ_d** | 0.713, 90% 0.539–0.850, factor 1.40 | **0.711, 90% 0.535–0.851, factor 1.41** | Centre −0.002; the 90% width **0.310 → 0.316** |
| D4 | 0.608 (sd 0.133), weight 0.17 | **held** | Nothing external to this outbreak changed |
| D5 legs | A 0.743 (0.120), B 0.78 (0.078), weight 0.15 | **A 0.744 (0.117), B 0.78 (0.075), weight 0.15** | A: same formula on an eleventh reading; sd cut on the X16 re-measurement. B: census scored, pessimistic reading excluded; mean held |
| **D6** | 0.530 (M 2.0558, log-sd 0.258, weight 0.25) | **0.531 (M 2.0508, log-sd 0.272, weight 0.24)** | Ninth vintage −0.2%; vintage lag 0 → **5 d**; bulk/tail ESS below threshold; level shift further confirmed |
| Route weights | 0.26 / 0.17 / 0.17 / 0.15 / 0.25 | **0.27 / 0.17 / 0.17 / 0.15 / 0.24** | D6 −0.01 back to D1, reversing last run's rise on exactly the grounds that reversed |
| Case shock | 0.177 | **0.173** | Blind spot closed and tested; census question settled; `F_CONTACT_ROUTE` re-measured |
| **ρ_c** | 0.552, 90% 0.410–0.716, factor 1.81 | **0.553, 90% 0.410–0.721, factor 1.81** | Centre +0.001; the 90% width **0.306 → 0.312** |
| New sources | X1 8th vintage, WHO DON625, DON630, DG's third-EC remarks, ECDC 11-19 | **X1 9th vintage + limitations re-read, WHO RRA v5 (X16), WHO news release + temporary recommendations (X17/X18), ECDC 11-26 (X19), CASRAI/Africa CDC (X20), medRxiv S9, the DON item-URL probe** | §1.6 |

**Attribution (`reasoning/code/underreporting_attrib_2026-12-01.py`, same algebra throughout).**

| Run | ρ_c median [90%] | ρ_d median [90%] |
|---|---|---|
| **A\*** last run's parameters, last run's data, **last run's seed** — must reproduce the 2026-11-24 publication | **0.552 [0.410, 0.716]** | **0.713 [0.539, 0.850]** |
| **A** last run's parameters, last run's data, this run's seed | 0.553 [0.410, 0.716] | 0.713 [0.540, 0.850] |
| **B** last run's parameters, **this** run's data | 0.553 [0.411, 0.716] | 0.713 [0.540, 0.850] |
| **C** this run's parameters, this run's data (**published**) | 0.553 [0.410, 0.721] | 0.711 [0.535, 0.851] |

A\* reproduces the 2026-11-24 publication exactly in the median and both 90% bounds; A vs A\* is
pure Monte-Carlo noise at N = 400 000 (≤0.001), and A/B/C are draw-comparable with one another.
C reproduces this run's CSV exactly.

**The data move is +0.0007 on ρ_c and +0.0000 on ρ_d — for the fourth consecutive week,
effectively nil.** Seven days, 604 new confirmed cases and 307 new confirmed deaths moved the
estimate by nothing measurable. The judgement move is **+0.0001** on ρ_c and **−0.0017** on ρ_d.

One-at-a-time swaps out of B:

| swap | ρ_c [90%] | ρ_d [90%] |
|---|---|---|
| D6 2.0558×/0.258 → 2.0508×/0.272 | **0.554 [0.410, 0.722]** | 0.713 |
| D5 leg A 0.743/0.120 → 0.744/0.117 | 0.553 [0.411, 0.716] | 0.713 |
| known/true 0.837 → 0.835 | 0.553 | **0.711 [0.538, 0.848]** |
| conf/known sd 0.071 → 0.074 | 0.553 | 0.713 **[0.536, 0.853]** |
| D5 leg B sd 0.078 → 0.075 | 0.553 | 0.713 |
| ρ_c shock 0.177 → 0.173 | 0.553 **[0.412, 0.716]** | 0.713 |
| ρ_d shock 0.095 → 0.094 | 0.553 | 0.713 |
| p_obs logit sd 0.180 → 0.178 | 0.553 | 0.713 |
| weights → 0.27/0.17/0.17/0.15/0.24 | 0.553 [0.410, 0.717] | 0.713 |

and the counterfactuals out of C: holding D6 at last week's 2.0558×/0.258 gives ρ_c **0.552
[0.410, 0.715]**; holding only D6's log-sd at 0.258 gives 0.553 [0.410, 0.716]; holding
`CONF_KNOWN_SD` at 0.071 (ignoring the growing tail) gives ρ_d 0.711 with a 90% of
[0.539, 0.848]; holding `known/true` at 0.837 gives ρ_d **0.713 [0.536, 0.853]**; holding the
ρ_c shock at 0.177 gives ρ_c 0.553 [0.409, 0.722]; holding leg A at 0.743/0.120 gives ρ_c 0.553;
holding last run's weights gives ρ_c 0.554. 90% widths: ρ_c 0.306 → **0.312** and ρ_d 0.310 →
**0.316** — **both widened**, the case side because D6's own interval widened by more than the
shock cut removed, the death side because no new DON arrived.

**Four honest observations.** First, **the week's two best pieces of news were both about this
build's own process, not about the outbreak**: a search method that works, and a direction
assignment that held. Both reduce *epistemic* risk and both were paid for in `RHO_C_SHOCK_SD`.
Second, **the ledger told us nothing again — for the fourth consecutive week.** 604 cases and 307
deaths moved ρ_c by +0.0007. Third, **the single biggest driver this week is once more one external
model**: D6's widened log-sd alone accounts for the whole of the case interval's widening, which is
the same concentration risk flagged for five runs. Fourth, **the growing unmeasured tail is a
standing structural cost of WHO's publication cadence**: at the anchor death rate of
35.7/day, every week without a new split adds ~250 deaths to the unmeasured tail and pushes
`CONF_KNOWN_SD` back up. The absence is verified, but a verified
absence is still an absence.

---

## 7. Main uncertainties

1. **p_bench remains the single most influential assumption.** Its supported range is 0.248 (B3f)
   to 0.50 (B3c in-ETC) — and to 0.518 if X1's structural CFR per infection is taken literally —
   moving ρ_c from **0.477** to **0.647**. B3g is the best available anchor (species-matched,
   explicitly ascertainment-adjusted) but it is one paper on one 130-case outbreak. X1's structural
   CFR per infection, 51.6% (90% CrI 40.2–62.9%), still implies essentially *no* CFR excess; if that
   were right, the CFR-ratio routes would be badly biased down and the true ρ_c would sit near
   0.63–0.65. It is not adopted because X1's own limitations page says its posteriors largely track
   weakly-informed priors, but it remains the largest single risk to this estimate's direction.
2. **The unmeasured tail of `s` grows every week WHO does not publish a split.** It is now 404
   deaths over 12 days, 6.6% of the cumulative total, on top of the 1227-death interpolated gap —
   26.8% unmeasured in all. The absence is verified (DON631–638 return 404), but if the next DON
   shows the out-of-centre share moving sharply, `s` and therefore ρ_d move with it (the lever runs
   0.700 → 0.722 over s ∈ [0.75, 0.59]).
3. **D6 is one model and it supplies the whole of this week's interval widening.** Nine vintages:
   2.242 → 2.204 → 2.226 → 2.250 → 2.027 → 2.071 → 1.977 → 2.056 → 2.051. Its vintage lag went back
   to five days and its bulk/tail ESS fell below the convergence threshold, which is why its weight
   fell — but a single external model driving the published interval is a standing concentration
   risk.
4. **The census direction assignment held, but the census itself is a weak instrument.** The 46%
   drawdown excludes the pessimistic reading, yet most of it came in one day and a suspect
   discharged as negative was never a missed case. If the drop is an administrative re-definition,
   it says nothing at all and leg B's 0.003 sd cut was unearned.
5. **`S_EARLY_UPLIFT` = 0.03 is applied to 2606 deaths — 43% of `s`'s weight — and the evidence
   pointing the other way is still unverified.** A search snippet attributes to an August WHO AFRO
   sitrep "171 of 302 (56.6%)" weekly confirmed deaths in the community, *below* S1's 0.59 and well
   below the uplifted 0.62; the primary PDF would not decode, and this run could not retrieve the
   AFRO weekly series either. If that figure is right, `s` is too high and ρ_d is understated
   (s = 0.59 gives ρ_d 0.722 against the published 0.711).
6. **`known/true` for deaths — the single largest unmeasured quantity in the whole build.** No
   source measures it. X1's `death_ascertainment` brackets it from above at six vintages. Its span
   0.760–0.910 moves ρ_d 0.648 → 0.777. This week's −0.002 is a direction, not a measurement.
7. **Insecurity is now quantified only as a count of attacks.** X17's "at least 94 attacks on health
   care" is the first national number, but it has no denominator in contacts, cases or deaths, so it
   cannot be turned into a share and it moves no mean directly. If insecurity is degrading
   *detection* rather than just *follow-up*, both metrics are overstated.
8. **The ledger is administratively volatile even if three fortnights have been quiet.** DRC
   published and withdrew 314 Ituri deaths (6.2% of the then-cumulative total) within days; ECDC
   still says review and harmonisation are continuing.
9. **The funnel step cannot be separated into delay and never-confirmed** from the repository,
   which is precisely why #4 is a judgement rather than a measurement.
10. **Denominator mismatch.** X1's denominator is *infections*; this task's is *symptomatic cases*.
    B14 (~25% asymptomatic) and B15 (3.3% seropositive asymptomatic contacts) bracket the
    adjustment far too loosely for a point correction, so none is applied beyond the pre-symptomatic
    part of the transit adjustment.
11. **`q` and alert testing are still S1 and fourteen weeks old.** X16 re-measured the contact-ROUTE
    share but **not** the alert-completion rate, the SDB coverage or the contacts-per-case figures.
    `q = 0.77` and leg B's mean rest on S1 alone and are the dominant contributors to the death
    side's spread.
12. **D1b's bias changed form again.** The grid now covers 99.9% of cases, so the omission bias is
    gone; but the first window (795 cases, 6.4%) **clips**, assigning the upper bound ρ_c,w = ρ_d to
    the outbreak's least-ascertained phase. The residual bias is still **upward** and still
    unquantified — but it is now explicit and bounded rather than invisible.
13. **No capture–recapture, no serosurvey, no line list** exists for this outbreak (S5 states this
    explicitly; X1's limitations page says it is fitted to aggregate counts "with no line list or
    reporting-completeness data"). Every number here is an indirect inference.
14. **Zone-level ascertainment heterogeneity now has a number, and it is unstable.** S9 puts the
    Nord-Kivu-vs-Ituri adjusted odds of a reported death at 1.46 (95% CrI 0.99–2.14), consistent
    with a ~1.25-fold difference in the death-to-case ascertainment ratio, but the estimate ran
    1.46–2.54 across five refit cut-offs and the authors conclude zone-level ratios are "not yet
    interpretable as fatality". Meanwhile the composition keeps shifting (Ituri 68.8% → 67.71% of
    cumulative cases; 69 of 178 health zones), so a *cumulative-to-date* national estimate is being
    read across a changing system, biasing it up.
15. **The evidence-gathering blind spot is narrowed, not closed.** The DON channel is now probed
    directly and verified. AFRO's weekly sitreps remain unretrievable and their listing gives
    mutually inconsistent report numbers across fetches; report 27 (data to 2026-11-15) is known to
    exist only through a search snippet.
16. **Signals the permitted evidence does not let me assess at all this run:** suspected cases never
    tested (the ledger's suspected columns are 119–143 days dark, and no external source republishes
    alert-testing); zone-level ascertainment *levels* (S5: "no zone-specific ascertainment data");
    abscondment rates from treatment centres (no source publishes them for this outbreak); and the
    current share of community deaths actually swabbed (S1's 49% SDB coverage is the last
    measurement, fourteen weeks old).

*(Last run's uncertainty #4 — the census direction — is **largely resolved** in the direction that
reduces risk. Last run's #2 — the demonstrated blind spot — is **closed for the DON channel** and
restated as #15. Last run's #5 — the unmeasured share of `s` — **worsened** from 22.9% to 26.8% and
is restated as #2.)*

---

## 8. Self-check

`reasoning/code/underreporting_selfcheck_2026-12-01.py` — **522 checks run, 0 failed.** It does not
import the generator.

* `reporting_rate` ∈ (0,1], `underreporting_rate` ∈ [0,1), `underreporting_factor` ≥ 1 on **every**
  row and every column — checked individually, 114 range checks. ✔
* Per metric the three quantities are **the same distribution** under the monotone transforms, for
  the median and **every** bound, with the bounds swapping sides
  (`underreporting_rate[loX] = 1 − reporting_rate[hiX]`,
  `underreporting_factor[hiX] = 1 / reporting_rate[loX]`), within rounding. Rounding is done
  **once**, on `reporting_rate`, and the other two rows are derived from the rounded values, so the
  identity holds exactly at the printed precision. ✔ (e.g. cases: 1 − 0.721 = 0.279 and
  1/0.721 = 1.39; 1 − 0.410 = 0.590 and 1/0.410 = 2.44; deaths: 1/0.711 = 1.41.)
* Ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all six rows. ✔
* **6 data rows**, header matches the specification exactly (24 columns) and matches the
  2026-11-24 file's header, no `horizon` or `days_from_anchor` column, no duplicate
  (metric, quantity) pair, rates to 3 dp and the factor to 2 dp **as printed**. ✔
* `forecast_date` = 2026-12-01, `country` = DRC, `anchor_date` = 2026-11-29 on every row, matching
  the **independently re-derived** anchor (12 366 / 6 082). ✔
* **Case/death difference justified:** ρ_c median 0.553 < ρ_d median 0.711, and the case factor
  1.81 > the death factor 1.41. Deaths are better ascertained because (a) death is the severe end
  of the spectrum that the CFR excess itself measures (M6), (b) ~62–71% of confirmed deaths are
  already community deaths, proving community deaths pass through the system at scale, and (c) X3
  states deaths are "a more reliable indicator … given higher relative ascertainment of fatal
  outcomes". The two metrics moved in **opposite directions** this week and for **different
  reasons**: cases +0.001 (the only case-side mean inputs that moved — leg A's eleventh follow-up
  reading and D6's almost-flat ninth vintage — nearly cancel), deaths −0.002 (`death_confirmation`
  resuming its decline, 94 verified attacks and continued diffusion, net of the follow-up
  improvement and S9's relative finding). The week's common evidence was applied **asymmetrically
  and by mechanism**: the security and diffusion evidence lands on the **death** side
  (`known/true`, −0.24% relative) because a death in a zone the response cannot enter is
  permanently missed, whereas a case missed today can still present later; the contact-follow-up
  improvement lands on the **case** side (leg A, +0.13% relative) because that is the route it
  measures; and S9's finding that Nord-Kivu's death ascertainment is relatively *better* than its
  case ascertainment is the explicit reason part of the diffusion penalty was kept off the death
  leg. The case interval is **relatively** wider (1.76× vs 1.59×) because the case side rests on
  five routes with an unmeasured benchmark, a model that disclaims measurement status and now sits
  five days stale, and a window decomposition whose earliest window clips; the death side rests on
  one mechanistic build with five measured composition shares covering 73.2% of cumulative deaths.
  The absolute widths, 0.312 and 0.316, both **widened** from 0.306 and 0.310 — the case side
  because D6's log-sd rose by more than the shock cut removed, the death side because no new
  death-location split arrived. ✔
* **Every current-outbreak figure traces to an in-repo file** — `DRC_numerical_data_daily.csv` and
  its metadata, read by the evidence script and re-read independently by the self-check. **Every
  web input is cited** with a URL and a fetch date in §1.4–§1.6, and the only external *numbers*
  entering arithmetic are: five death-location **shares** (0.59, 264/372, 307/482, 335/511,
  452/720 deconvolved), seven contact-follow-up **percentages** (0.872 baseline; 0.797/0.855/0.809/
  0.831/0.816/0.851 post-dip), one contact-pool **share** (1000/30 130), one case-detection **route
  share** (0.20, X3 and re-confirmed by X16), one infection **ratio** and its quantiles (X1), and
  the literature benchmarks behind p_bench, q, the analogue 0.878 and D4. **No external count
  enters any total.** ✔
* **Provenance:** the anchor row is mirror-carried with the frontier equal to the anchor; the
  standing SitRep n.199 entry supplied no values and no scrape row sits at or beyond the frontier;
  the previous run's anchor row (2026-11-20) is unchanged in all four columns and so are
  2026-10-31, 2026-11-07 and 2026-11-14; all three cumulative series are monotone; the 2026-10-30
  cell still reads 5058 with the rejected-minus-carried difference re-derived as exactly 314 and
  **no new conflict since 2026-11-06**; all four DON cross-walks, the DON630-vs-DON625
  deconvolution, the full `s` → confirmed/known chain, the carried-forward rule's score, the D6
  multiplier, the D5 leg-A lever (including the outlier z-score and the security share), ECDC's
  four-column match and the internal consistency of its provincial splits, and the isolation
  census's drawdown are each re-derived from source without importing the generator. ✔
* **Scope:** this is a present-state nowcast of the share of cases/deaths **never** reported,
  keyed to `anchor_date`. It is distinct from reporting delay (the late-reporting task) and is not
  a four-week forecast of counts, regime or spillover. ✔
