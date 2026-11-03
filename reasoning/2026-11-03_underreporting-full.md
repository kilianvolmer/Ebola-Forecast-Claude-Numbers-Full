# Underreporting (ascertainment) nowcast — 2026 Bundibugyo Ebola outbreak, DR Congo

**forecast_date 2026-11-03 · information cutoff 2026-11-03T00:00Z · country DRC · anchor_date 2026-10-31**

**Output:** `forecasts/underreporting/2026-11-03_full.csv` — 6 rows (2 metrics × 3 quantities), no
horizon columns. This is a **present-state nowcast** of the share of true cases/deaths that is
**never** reported as confirmed. It is *not* a four-week forecast of counts, and it is *not* the
reporting-delay (backfill) object, which is the separate late-reporting task: reports still in
transit count as **reported** here.

| metric | quantity | median | 50% | 90% |
|---|---|---|---|---|
| cases | reporting_rate | **0.560** | 0.498 – 0.626 | 0.414 – 0.736 |
| cases | underreporting_rate | **0.440** | 0.374 – 0.502 | 0.264 – 0.586 |
| cases | underreporting_factor | **1.79×** | 1.60 – 2.01 | 1.36 – 2.42 |
| deaths | reporting_rate | **0.718** | 0.648 – 0.781 | 0.539 – 0.857 |
| deaths | underreporting_rate | **0.282** | 0.219 – 0.352 | 0.143 – 0.461 |
| deaths | underreporting_factor | **1.39×** | 1.28 – 1.54 | 1.17 – 1.86 |

Implied for context (not published as counts): true symptomatic cases to 2026-10-31
≈ **18 700** (90% 14 200 – 25 300), i.e. ~8 200 never reported; true deaths ≈ **7 100**
(90% 5 950 – 9 470), i.e. ~2 000 never reported; implied true crude CFR **0.38** against the
reported **0.488**.

---

## 1. Sources

### 1.1 In-repository — the only source of current-outbreak case and death figures

| File | Used for |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | The DRC daily series. Every case and death figure in this document is read from it. 164 lines, 2026-05-14 → **2026-10-31** |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance: the authoritative GitHub-mirror frontier per indicator, `insp_fallback` / `insp_gap_fallbacks` (SitRep-grid scrapes), `github_parser_conflicts`, `parser_preferred_dates` |
| `data/processed/outdated_INSP_reports.csv` | The superseded-SitRep ledger (5 entries, unchanged this run) |
| `scripts/underreporting_cfr_deconv_2026-09-15.py` | The **vetted** delay-adjusted-CFR estimator, imported **unmodified** (read only); only its three date constants are overridden |
| `forecasts/underreporting/2026-10-27_full.csv`, `reasoning/2026-10-27_underreporting-full.md` | The prior round, used as a prior and scored in §3. (No `prior_forecasts/` mount exists this round; the in-repo prior rounds serve that role) |

### 1.2 Data-quality findings this run

**(a) The mirror advanced 2026-10-21 → 2026-10-29.** All four live indicators now run to
2026-10-29 (C 10 351 / D 5 026 / R 2 788 / I 1 101), five days dark at `forecast_date`.

**(b) The anchor is two scrape days past the frontier.** 2026-10-30 and 2026-10-31 come from the
INSP SitRep-grid scrape layer. The anchor row traces to **SitRep n.170**
(`https://insp.cd/sitrep-n170-mve-bdbv-31-10-2026/`), recorded in `insp_fallback`.

**(c) Third consecutive clean retrospective validation.** The 2026-10-27 run's anchor row
(2026-10-24) was scrape-supplied then; the mirror has since passed it and the repository now
carries **9964 / 4841 / 2670 / 1008 — identical in all four columns**. No value anywhere in the
series was revised. (2026-10-22 and 2026-10-23 remain scrape-filled holes *inside* the mirror's
range: the mirror still lacks those two dates.)

**(d) NEW — the 2026-10-30 death-column scrape anomaly.** The 2026-10-30 grid scrape claimed
`national_cumulative_confirmed_deaths = 5372`. That **exceeds the 2026-10-31 value of 5103 by
269**, so it is inadmissible on monotonicity and the upstream pipeline dropped it; the CSV carries
a **blank** death cell on 2026-10-30 (the other three columns on that row were accepted:
C 10 414, R 2 803, I 1 002). Had it been accepted the death path would have read
5026 → 5372 → 5103, i.e. +346 then −269. This is the **first death-column scrape failure in the
October window** and it lands directly on the death metric; it is read as a provenance **widener**
on the death side (§4.3). The anchor's own death value is a reported value, not an interpolation.

**(e) A second new conflict entry, on the isolation column.** `github_parser_conflicts` now
records 2026-10-27 `national_suspected_cases_in_isolation`: mirror **936** vs scrape **36**
(`github_retained`) — a positional garble of the kind seen before. It touches only the isolation
census (D5's in-repo proxy), not cases or deaths. The only other October conflict remains the
single case in 9066 on 2026-10-11.

**(f) External rows match the repository exactly.** ECDC's update of 2026-10-30 (data to
2026-10-28) states 10 274 confirmed cases, 4 992 deaths, 1 052 in isolation, 2 766 recovered —
**all four match** the repository's own 2026-10-28 row. epiforecasts' stated denominator at its
2026-10-25 cut-off, 10 060, **matches** the repository's 2026-10-25 row. Recorded as corroboration
that the external sources read the same ledger; **no external count enters any arithmetic**
(evidence script §11).

**(g) The left-hand side of the funnel is still dark.** `national_cumulative_suspected_cases`
(270, 2026-08-04, **91 days** dark), `national_cumulative_suspected_deaths` (91, 2026-07-11, **115
days**), `national_suspected_cases_under_investigation` (13 393, 2026-08-04, **91 days**). The
"suspected cases never tested" signal therefore **cannot be assessed directly from the ledger**;
only the isolation census survives as a proxy.

### 1.3 What the ledger says about itself, at the anchor

| Indicator | Value (2026-10-31) | Prior run (anchor 2026-10-24) |
|---|---|---|
| anchor confirmed cases / deaths | **10 467 / 5 103** | 9 964 / 4 841 |
| crude CFR | 5103 / 10467 = **0.4875** | 0.4858 |
| outcome-resolved share (D+R)/C | (5103 + 2824)/10467 = **0.7573** | 0.7538 |
| deaths / resolved outcomes D/(D+R) | 5103 / 7927 = **0.6437** | 0.6445 |
| suspect-isolation census | **980** (peak 1130 on 10-22) | 1008 |
| funnel ratio (census ÷ 7-day confirmation rate) | **13.64 d** (13.04–14.47 d over the last 8 days) | 13.86 d (12.80–16.90 d over 11 days) |
| 7-day rates | **71.9 cases/day, 37.4 deaths/day** | 72.7 / 40.0 |
| incremental CFR, last 7 / 14 / 21 / 28 d | **0.5209 / 0.5356 / 0.5151 / 0.5143** | 0.5501 / 0.5122 / 0.5120 / 0.4955 |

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

Unchanged from the 2026-10-27 run. A targeted search on **2026-11-03** again found **no new BDBV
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
| **X1** | **epiforecasts, "Estimating the current size of the 2026 DRC Bundibugyo virus outbreak"**, dev build — <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/summary>, <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/national> (**fetched 2026-11-03**) | **Re-read at a NEW vintage: data cut-off 2026-10-25, page updated 2026-10-30/31 — six days behind this anchor, against four last run.** Verified: infections to date, reported and unreported, **30% 18 572–22 214, 60% 16 875–24 698, 90% 14 455–29 685**; **10 060** laboratory-confirmed cases at the cut-off; "roughly **1.4–3.0×** as many infections"; `p_drc_national` 30% **0.531–0.639**, 60% 0.470–0.711, 90% **0.394–0.825**; `death_ascertainment` 30% **0.882–0.917**, 60% 0.852–0.933, 90% **0.789–0.955**; `death_confirmation` 30% **0.398–0.497**, 90% 0.285–0.692; **CFR per infection 30% 0.50–0.55, 90% 0.41–0.64** (structural 52.3%, 90% CrI 41.0–64.1); **delay-corrected confirmed-case CFR 47.2% (90% CrI 43.5–51.3%)** against a naive 48.6%. **Convergence:** joint fit worst R-hat **1.042**, lowest bulk ESS **56**, 2 divergent transitions in 2000 draws, "passes the convergence checks with warnings"; across all 12 fits the worst R-hat is **1.56** (was 2.19), in the deaths (DRC) fit, whose lowest bulk ESS is **6** and lowest tail ESS **14**. Limitations (carried from the earlier read, unchanged): "Provincial testing enters the prior, not the likelihood"; most posteriors "largely track those priors"; "every estimate is a model-based extrapolation under strong assumptions, not a measurement" |
| **X8** | **ECDC, public-health event 2026-EIP-00026, update dated 2026-10-30 (DRC data as of 2026-10-29, case data to 2026-10-28)** — <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-10-30> (**fetched 2026-11-03**) | **NEW this run.** DRC 10 274 confirmed cases / 4 992 deaths; 1 052 hospitalised in isolation; 2 766 recovered; +78 cases and +32 deaths since the previous update. **67 of 178 health zones** across **eight provinces**, with **Yakoma (Nord Ubangi)** newly affected. Provincial split: Ituri 7 318 cases / 3 418 deaths (**71.2%** of cumulative cases, down from 72.5%), Nord-Kivu 2 391/1 341, Haut-Uélé 450/199, Tshopo 91/27, Bas-Uélé 13/4, Nord Ubangi 6/1, Sud-Kivu 3/1, Sud Ubangi 2/1. **"87.2% of identified case contacts are under follow-up"** — a *different* indicator from DON622's "seen in the previous 24 hours", so **not** treated as a like-for-like improvement. Judgement unchanged: given "gaps in epidemiological information and limited contact follow-up", the DRC outbreak **"is likely larger than is currently being reported"**, in cases and in affected areas; DRC case and death data remain "under continuous review and harmonisation". **No count from it enters any arithmetic** (§1.2f records only that its four columns match the repository) |
| **X7** | WHO Disease Outbreak News **2026-DON622**, published 2026-10-23, DRC data as of 2026-10-20 — <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON622> (fetched 2026-10-27; **still the latest DON** — a search on 2026-11-03 found no DON after it) | "Of the **482 deaths** reported since the 8 October update, **307 occurred in communities and 175 in treatment centres**" (307/482 = **0.6369**). Contact follow-up: "**30 130 contacts** … under follow-up across six provinces", "**24 017 were seen in the previous 24 hours**, a follow-up rate of **79.7%** against a required threshold of **95.0%**"; two provinces met the threshold, four did not. "**66 health zones across eight provinces**". "sustained, high-level transmission"; the high community-death share shows "challenges in **early case detection and timely access to appropriate care**"; a "concurrent humanitarian crisis". No alert-testing or SDB indicator for DRC |
| **X4** | WHO DON **2026-DON619**, report date 2026-10-08 — <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON619> (fetched 2026-10-13) | "**264 of the 372 reported deaths occurred in communities** and 108 in treatment centres" (264/372 = **0.7097**). Contact follow-up 80.4% with 23 741 of 29 535 contacts reached as of 2026-10-04; "a persistent gap in the ability to monitor exposed people consistently throughout the 21-day follow-up period" |
| **X9** | WHO AFRO, DRC/Uganda **Weekly External Situation Report No. 23**, data as of 2026-10-19, confirmed as existing on the AFRO DRC publications index — <https://www.afro.who.int/countries/democratic-republic-of-congo/publications> (**fetched 2026-11-03**) | **Located this run** (its landing page 404'd last run). Its index entry and search-result summary give 66 health zones / eight provinces, cumulative **9 637 confirmed cases and 4 646 confirmed deaths at 2026-10-19** — which **matches the repository's 2026-10-19 row exactly** — and Ituri ~72.7% of cumulative cases. **The report PDF itself was not read**, and the nearest AFRO page that was read (sitrep 19) publishes **no** alert-testing, SDB, swabbing or known-contact-yield indicator. Treated as **corroboration only**; it moves no parameter and no figure from it enters any arithmetic |
| **X3** | WHO, "Second meeting of the IHR Emergency Committee …", 2026-08-28 — <https://www.who.int/news/item/28-08-2026-second-meeting-of-the-ihr-emergency-committee-on-the-epidemic-of-ebola-bundibugyo-virus-disease-in-the-democratic-republic-of-the-congo---meeting-report> (fetched 2026-10-06; a search on **2026-11-03** again found **no third EC meeting**, so this remains current at **ten weeks** old) | "substantial under-ascertainment may be occurring, with the true number of infections potentially **three- to four-fold higher**"; "**Deaths are considered a more reliable indicator of epidemic growth, given higher relative ascertainment of fatal outcomes**"; "only approximately **20% of BVD cases being identified through the follow up of listed contacts**, and 40% … eventually linked to a chain of transmission"; "some affected areas remain **outside government control**" |
| **X5** | Kenya MoH / WHO AFRO — first imported BVD case confirmed 2026-10-06; third case found in quarantine 2026-10-16 (<https://www.afro.who.int/countries/kenya/news/who-supports-kenyas-ebola-response-third-case-found-early-quarantine>, fetched 2026-10-20); X7 reports nine Kenyan cases to 2026-10-20 and one imported case in Nigeria | **Qualitative only, n small.** The Kenyan index case became symptomatic in DRC, travelled by road via Beni to Kampala, flew to Nairobi and was confirmed only after death abroad — one concrete instance of a symptomatic BDBV case leaving DRC without entering its confirmed column. Shades D5 leg A; moves nothing this run |
| **X2** | WHO DON 2026-DON618, 2026-09-25 | "**83.4%** of identified contacts were successfully monitored … 26 980 of 32 342"; "the continuous high rate of deaths occurring in communities highlights … persistent challenges in **timely case detection**"; "**conflict, insecurity, displacement, and limited access to basic services**" |
| S1 | Kabasele D., Meyer E., Kabore I., et al., *MMWR* 2026;75:554–556, published 2026-09-10, **indicators as of 2026-08-21** — <https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm> (fetched 2026-09-29) | "**10.6 contacts identified per confirmed case (target ≥20)**"; new cases previously known as contacts **15%–20% (target >90%)**; alerts investigated within 24 h **83%**; "**Laboratory testing was performed for 72% of validated alerts (target >90%)**"; "**59%** of confirmed Ebola deaths are occurring **outside an ETU** (target = 0%)"; "**49%** of affected health zones had at least one **SDB team**". **Now ten weeks old** |
| S2 | WHO DON 2026-DON602, 2026-05-16 | "a critical **four-week detection gap**"; "**a large number of community deaths** … potentially associated with unsafe burial practices"; 273 403 displaced persons in Ituri |
| S3 | WHO DON 2026-DON617, 2026-09-10 | "**85.3%** … 21 359 of 24 719 contacts seen"; restricted healthcare access in "mining communities, informal settlements and sites for internally displaced persons" |
| S4 | Fujiwara S., Nishiura H., *New Microbes New Infect* 2026;72:101811 | R₀ from suspected **and** confirmed **3.26** vs **8.90** from confirmed only; "the actual incidence is **substantially greater than reported count**"; RT-PCR capacity "as small as **40 testing per day**" by early June 2026 |
| S5 | Verheyden J.G.L., et al., medRxiv 2026.08.19.26360792 v2 | "**no zone-specific ascertainment data** with which to test this directly" |
| S6 | Mooring E.Q., et al., *MMWR* 2026;75(22):285–289 | "the true number of BVD deaths … is **unknown**. Some deaths from BVD **might not have been confirmed**" |
| S7 | *Cureus* editorial, July 2026 | "contact follow-up in Ituri province is only 21%". **Recorded as a conflict with the national figures, not used**; it widens rather than moves |

**Abstentions and non-use, recorded this run.**
(i) **No WHO DON has appeared after DON622** (searched 2026-11-03), so **no new death-location
split arrived**. The practical consequence is in §4.3: the unmeasured tail of `s` grew from 154 to
**416** confirmed deaths.
(ii) **No third IHR Emergency Committee meeting**, and **no new MMWR** on this outbreak since S1.
(iii) **No new BDBV CFR study, serosurvey or capture–recapture analysis** of any kind.
(iv) WHO AFRO situation reports **past no. 23** could not be retrieved, and no. 23 carries no
surveillance-performance indicators.
(v) From X1 only the **ratio** enters the arithmetic. Its `p_drc_national`, `death_ascertainment`,
`death_confirmation`, structural CFR and delay-corrected CFR enter only as **controls**.
(vi) X7's "307 of 482", X4's "264 of 372" and S1's "59%" are **composition shares**; no count from
them enters any cumulative total — §4.3 uses the repository's own confirmed-death column to
validate their denominators.
(vii) The preprints.org cascade preprint (202609.0256) and the Lancet ID Ituri stochastic-modelling
study remain **HTTP 403** and contribute nothing, as in every run since 2026-10-06.

### 1.7 Analysis scripts (this run)

| Script | Purpose |
|---|---|
| `reasoning/code/underreporting_evidence_2026-11-03.py` | Provenance audit; **independent derivation of `anchor_date` from the CSV text**; validation of the previous run's anchor; the M1 delay-adjusted CFR with the full delay / post-mortem / κ / free-delay-back-calculation battery plus a mirror-frontier control; the M4 window decomposition; the M7 multi-stream test; the funnel ratio; the in-transit pool; the dark-indicator census; a monotonicity audit; §9 the DON death-location cross-walk and the death-weighted segment weights; **new §10 the 2026-10-30 death-column scrape anomaly**; **new §11 external row-level corroboration**. Imports `scripts/underreporting_cfr_deconv_2026-09-15.py` **unmodified** and overrides only its three date constants |
| `reasoning/code/underreporting_nowcast_2026-11-03.py` | 400 000-draw Monte Carlo (seed 20261103). Every judgement call is a named, documented constant in its PARAMETERS block. **Writes the CSV** and prints the sensitivity grid reproduced in §5 |
| `reasoning/code/underreporting_attrib_2026-11-03.py` | Attribution: the identical combination under last run's parameters on last run's data, last run's parameters on **this** run's data, and this run's parameters on this run's data, plus one-at-a-time swaps (§6) |
| `reasoning/code/underreporting_selfcheck_2026-11-03.py` | **974** automated validity / coherence / schema / precision / provenance checks on the output CSV — all pass (§8). It re-derives `anchor_date` and the anchor values from `data/processed/` **without importing the generator**, re-derives the DON cross-walk and the whole `s` → confirmed/known chain, re-derives the D6 multiplier from X1's published numbers, verifies the 2026-10-30 blank death cell against the metadata claim, and confirms the previous round's output file is untouched |

Run with `/usr/bin/python3.13` (numpy 2.5.3; `scipy` 1.18.1 was installed into the host interpreter
because the vetted deconvolution module imports it and it was absent — no repository file was
changed to accommodate that). No file outside `forecasts/underreporting/`, `reasoning/code/` and
this document was created or modified. No `git` command was run.

---

## 2. Frame

* `forecast_date` = **2026-11-03**; information cutoff **2026-11-03T00:00Z**; nothing published
  after it is used.
* Country = **DRC** only. Other countries enter only through the spillover forecast. (The Kenyan
  and Nigerian cases X5 are used only as qualitative evidence about *DRC* case detection.)
* **`anchor_date` = 2026-10-31**: the latest date on or before the cutoff on which the DRC series
  reports either cumulative confirmed cases or deaths. On that date it reports both, and it is also
  the series end. `anchor` = **10 467 confirmed cases, 5 103 confirmed deaths**. Derived from the
  CSV text by the evidence script and re-derived independently by the self-check script.
  (2026-10-30 reports cases but not deaths — §1.2d — so it is not the anchor for either metric.)
* **Target.** Of all true BDBV cases (by symptom onset) and deaths (by date of death) in DRC up to
  2026-10-31, whether or not ever tested, the fraction **ever** reported as a confirmed case or
  confirmed death — *including reports that arrive after the anchor*. Cases and deaths still in
  transit through the funnel are **not** underreporting here; they belong to the late-reporting task.
* **"True cases"** means symptomatic BDBV disease meeting the case definition. Asymptomatic and
  paucisymptomatic infection is deliberately excluded (§4.7, uncertainty #10).

---

## 3. Evaluation of the 2026-10-27 forecast against what has since been reported

Ascertainment is never directly observed, so "evaluation" means: did the ledger's subsequent
evolution behave as that run's reasoning said it would, and were its stated premises confirmed?

| The 2026-10-27 run said | What the ledger / the literature now shows | Verdict |
|---|---|---|
| "the anchor row is scrape-supplied (3 d past the frontier) but the scrape layer has been tested and passed twice" | The mirror advanced to 2026-10-29, so that row (2026-10-24) is now **mirror-carried with identical values in all four columns** (9964 / 4841 / 2670 / 1008). **Three** consecutive anchors validated this way | **Premise confirmed a third time** |
| "the scrape layer is reliable" | **Partly falsified.** The 2026-10-30 scrape claimed **5372** confirmed deaths, 269 above the anchor's 5103; it was correctly rejected, but it is the **first death-column scrape failure** in the October window. A second new conflict entry (10-27 isolation 936 vs 36) also appeared | **A genuine new provenance failure, caught by the pipeline** → ρ_d shock held rather than cut (§4.3) |
| ρ_c 0.543 (90% 0.400–0.707), factor 1.84 | X1's **new** vintage puts the confirmed share at 1/2.0271 = **0.4933** before target alignment and 1.10/2.0271 = **0.5426** after — **above** that run's median, inside its 50% interval. X1's own `p_drc_national` also rose, 30% 0.490–0.604 → **0.531–0.639** | **Not falsified, but the external route moved up**; published ρ_c rises to 0.560 |
| D6 read at 2.2503×, "a fourth consecutive vintage lands in the same place … a 2.1% band", and its weight was raised 0.24 → 0.25 on that stability plus a halved vintage lag | **Falsified.** The fifth vintage reads **2.0271×**, **9.9% below** the fourth; and the lag went back **up**, 4 d → 6 d. The five vintages now read 2.242 → 2.204 → 2.226 → 2.250 → **2.027** | **Both reasons for last run's +0.01 have reversed** → the 0.01 is taken back and the log-sd restored 0.270 → 0.275 (§4.7) |
| "the first D1b window no longer clips … which removes the known upward bias flagged as uncertainty #14 for the last five runs" | With the windows re-cut to this anchor there are now **six** of them, and window 1 (2026-05-17 … 06-13) has `p_obs,w` = **0.2755**, well below p_bench 0.370, so it **clips again** (0.370/0.2755 = 1.343 → 1.0) | **Wrong — the retirement was premature.** Uncertainty #14 is **reopened** (§4.2) |
| "the expanding-window cCFR **reversed** … 0.4955 → 0.4975 → 0.4990" and p_obs's spread was held on that reading | The rise **continued but flattened**: 0.4990 (10-24) → 0.4997 (10-27) → 0.4989 (10-29) → **0.4999** (10-31), i.e. **+0.0009** over this week against +0.0035 over the week before | **Direction right, magnitude decaying.** `P_OBS_LOGIT_SD` held again at 0.190 |
| "the funnel indicator is **oscillating** (12.80–16.90 d over eleven days), not trending" and D5's weight was cut to 0.14 on it | The oscillation **damped**: 13.86 → 13.88 → 13.40 → 14.47 → 14.41 → 13.04 → **13.64 d**, a 1.4-day band, on a census that has come off its 1130 peak to 980 | **Settled, but at the same level.** D5 is **not** given the 0.01 back (§4.7) |
| "ρ_d 0.718 with `s` = 0.6405 built as a death-weighted cumulative share over five segments" | No new WHO DON arrived, so no new share. The same construction on this anchor's weights gives **s = 0.6403** and the same published confirmed/known **0.844**. But the **unmeasured** share of `s` rose from **28.5% to 32.2%** as the tail grew 154 → 416 deaths | **Centre confirmed, evidence base thinner** → `CONF_KNOWN_SD` widened 0.072 → 0.074 |
| "X1's new `death_ascertainment` (0.880–0.916 at 30%) brackets this leg from above, so it is not lowered" | A **second** vintage essentially unmoved: **0.882–0.917** (30%), 0.789–0.955 (90%), still above this build's 0.842; the deaths-fit worst R-hat improved 2.19 → **1.56** but its bulk ESS is still **6** | **Holds; still not used as an input** |
| "the non-circular cross-check on ρ_d is two-sided: D4 0.820 above, D6 0.658 below, D2 0.718 between" | Still two-sided: **D4 0.822 above, D6 0.732 below, D2 0.718 between** — but the bracket has **narrowed** because D6 moved up | **Holds, tighter** |

**What changed as a result.** (i) **D6 is re-read at 2.0271×** with its log-sd restored to **0.275**
and its weight taken back to **0.24**; the 0.01 goes to **D4 (0.17 → 0.18)**, the one route that
imports neither p_bench nor X1. (ii) `CONF_KNOWN_SD` is **widened 0.072 → 0.074** because a third
of the cumulative death-location weight now sits in unmeasured segments. (iii) **Uncertainty #14 is
reopened** and quantified rather than fixed by a weight move. (iv) Everything else — p_bench,
`s`'s construction and its centre, `q`, known/true, D4's mean, both D5 legs, both structural shocks,
`P_OBS_LOGIT_SD`, the transit adjustment — is **held**, with reasons given in §4.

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

**Why it is not just reporting delay.** The naive crude CFR 5103/10467 = 0.4875 understates the
CFR among *resolved* cases because deaths among recent cases have not yet happened or been
reported. The M1 (Nishiura) estimator corrects exactly that: with the B1 hospitalisation→death pmf
(mean 4.2 d, sd 6.4 d), the known-outcome fraction is **u_T = 0.9752**, so

> p_obs = (D/C)/u_T = 0.4875 / 0.9752 = **0.4999**.

Delay is therefore *removed* before any ascertainment inference, which is what keeps this task
separate from the late-reporting task.

**Corroboration of p_obs, this run the strongest it has been.**

| Control | Value | Reading |
|---|---|---|
| Nishiura M1 at the anchor | **0.4999** | the applied value |
| Joint deaths+recoveries Poisson MLE (κ̂ = 0.5837) | **0.4999** | agrees to **four decimals**, a third consecutive run |
| Free-delay Poisson back-calculation, eight windows | θ ∈ **0.492 – 0.512**, identified in **7 of 8** | **brackets** the estimate (6 of 8 last run) |
| Mirror-frontier control (2026-10-29, no post-frontier scrape row) | **0.4989** | differs by **0.0011** at a two-day gap (0.0015 at three days last run) |
| Same estimator at last run's anchor | **0.4990** | reproduces the 2026-10-27 publication exactly |
| Delay-pmf battery | 0.4943 (fast 2.5/4.0) – **0.4999** (central) – 0.5169 (slow 9.0/5.0); onset-basis 7.5/6.8 → 0.5112 | spread ±0.013 |
| Post-mortem-confirmation mixture, φ = 0.2 / 0.35 / 0.5 | 0.4977 / 0.4960 / 0.4943 | at most −0.006 |
| Expanding window, last six readings | 0.4955 (10-18) → 0.4975 → 0.4990 → 0.4997 → 0.4989 → **0.4999** | drift **flattening**: +0.0009 this week vs +0.0035 last |
| X1's independent delay-corrected confirmed-case CFR | **47.2% (90% CrI 43.5–51.3%)** | centre 2.8 pp **below**, interval covers |

`P_OBS_LOGIT_SD = 0.190` (held): the tightening controls are offset by a marginally wider
back-calculation span (0.020 vs 0.017) and by X1's lower independent centre.

**The benchmark.** p_bench ~ Beta(mean **0.370**, sd **0.082**) — the BDBV CFR that *complete*
ascertainment would show. The mean rests on **B3g**, the only ascertainment-adjusted BDBV CFR
(0.314 pre-intervention, 0.251 post, ~15% under-ascertainment), which pools the two primary BDBV
investigations at (39+34)/((116+62)/0.85) = **0.349** rather than their uncorrected 73/178 = 0.410;
it is held up from there by B3c's in-ETC 0.50 and B3f's +3.8 pp/day diagnostic-delay coefficient,
and kept near the case-weighted pool rather than the outbreak-level pools (B3d 0.328, B3e 0.34,
B3f 0.248). **Held for a fifth run**: no new BDBV CFR evidence of any kind exists.

**The identity (M2, generalised).** Russell's form assumes perfect death ascertainment; here

> **ρ_c = ρ_d · p_bench / p_obs**, with p_bench/p_obs = 0.370/0.4999 = **0.740**.

At the drawn medians this route gives **D1 = 0.519** (50% 0.425–0.623; 90% 0.310–0.795).

### 4.2 D1b — the same identity per 4-week window (→ **cases**)

Applying one cumulative cCFR to 24 weeks assumes ascertainment was constant; B6 measured the
opposite. The identity is therefore applied per 4-week window and recombined as a **true-case-
weighted harmonic mean**, which is what "reported ÷ true" means for a cumulative total.

| window | ΔC | p_obs,w | ρ_c,w/ρ_d |
|---|---|---|---|
| 2026-05-17 … 06-13 | 771 | **0.2755** | **1.0000 (CLIPPED from 1.3430)** |
| 2026-06-14 … 07-11 | 1144 | 0.4721 | 0.7838 |
| 2026-07-12 … 08-08 | 2368 | 0.5640 | 0.6560 |
| 2026-08-09 … 09-05 | 2310 | 0.5258 | 0.7037 |
| 2026-09-06 … 10-03 | 1940 | 0.4737 | 0.7811 |
| 2026-10-04 … 10-31 | 1923 | 0.5123 | 0.7223 |

Harmonic recombination (clipped) = **0.7328**; unclipped it would be 0.7430; the cumulative form
(D1) is 0.7401. So D1b sits **1.0% below D1**.

**Uncertainty #14 is reopened.** The anchor moved seven days, so the 28-day grid re-cut and the
earliest phase became its own window. Its p_obs,w of 0.2755 is far below p_bench, which the
identity would read as *more* than complete ascertainment; clipping at 1 caps it at ρ_c,w = ρ_d.
But in that phase the response was at its weakest (S2's "critical four-week detection gap", S4's
~40 tests/day), so true ascertainment was almost certainly **much worse** than ρ_d, not equal to
it. **D1b is therefore biased up by an amount the clip cannot remove.** The remedy is *not* to
shift weight to D1, which applies no ascertainment-drift correction at all, so the D1/D1b pair
keeps its combined weight of 0.44 and the bias is carried as a stated uncertainty.

At the drawn medians, **D1b = 0.513** (50% 0.424–0.609; 90% 0.311–0.744).

### 4.3 D2 — community deaths, unsafe burials, the confirmed-only ledger (→ **deaths**)

ρ_d is built mechanistically as Gibbons' two legs:

> ρ_d = (confirmed / known) × (known / true), then a logit-scale structural shock.

**Leg 1 — confirmed/known.** Deaths inside a treatment centre are confirmed by construction. With
`s` = the share of **confirmed** deaths occurring **outside** a centre, `q` = P(a known
out-of-centre death is **ever** confirmed) and `a` = the centre share of **known** deaths,

> (1−a)q / (a + (1−a)q) = s  ⟹  a = q(1−s)/(s + q(1−s)),  confirmed/known = a + (1−a)q.

`s` is a **confirmed-death-weighted cumulative** average. Its **weights are the repository's own
confirmed-death increments**; only the **shares** are external. Both WHO DON denominators are
**exact** increments of the repository's confirmed-death column (evidence §9):

* D(2026-10-06) = 4205; 4205 − 372 = **3833** = D(2026-09-24) → DON619's window;
* D(2026-10-20) = 4687; 4687 − 482 = **4205** = D(2026-10-06) → DON622's window; the two tile
  without gap or overlap.

| segment | confirmed deaths | share | source |
|---|---|---|---|
| start … 2026-08-21 | 2606 | **0.620** | S1's 0.59 + a named `S_EARLY_UPLIFT` of 0.03 |
| 2026-08-22 … 2026-09-24 | 1227 | **0.6648** | **unmeasured** — midpoint of 0.620 and 0.70968 |
| 2026-09-25 … 2026-10-06 | 372 | **0.7097** | measured, DON619 |
| 2026-10-07 … 2026-10-20 | 482 | **0.6369** | measured, DON622 |
| 2026-10-21 … 2026-10-31 | **416** | **0.6369** | **unmeasured** — carries DON622, the nearest |
| **total** | **5103** | **s = 0.6403** | (prior run 0.6405) |

The uplift on the first segment is a direction, not a measurement: S1's wording ("59% of confirmed
Ebola deaths *are occurring* outside an ETU") reads as a current-period indicator, and the earliest
phase carried S2's detection gap, S2's "large number of community deaths … potentially associated
with unsafe burial practices", S4's ~40 tests/day capacity and S1's own 49% SDB-team coverage.

Then with **q = 0.77** (S1's measured 72% of validated alerts laboratory-tested, shaded **up** by
0.05 because the target is *ever* confirmed and fatal alerts attract post-mortem swabbing, shaded
**down** from anything higher by S1's 49% SDB coverage and B13's 1.73× insecurity odds of an
unsuccessful burial; **held**, and now **ten weeks** stale):

* a = 0.77 × 0.3597 / (0.6403 + 0.77 × 0.3597) = 0.27697 / 0.91727 = **0.3020**
* confirmed/known (mechanistic) = 0.3020 + 0.6980 × 0.77 = **0.8394**
* blended 0.75 / 0.25 with the mature-response analogue **0.878** (B4's ≥0.931 strict bound,
  B13's 93.6% oral-swab completion) = **0.8491**
* published centre = 0.8491 − 0.005 = **0.844** (unchanged from last run)

**sd widened 0.072 → 0.074.** Last run's cut rested on the cross-walk resolving the classification
ambiguity (still true) and on there being three readings rather than two (still true). But **no new
DON arrived** while the ledger added 262 deaths, so the share of cumulative confirmed deaths in
**unmeasured** segments rose from **28.5% to 32.2%** (1643 of 5103: the 1227-death interpolated gap
plus a tail that grew 154 → 416), the newest measurement is 11 days stale at the anchor, and `q` is
unmeasured for ten weeks. Widening by 0.002 is the symmetric counterpart of last run's narrowing.

**Leg 2 — known/true = 0.842 (sd 0.084), held.** Deaths that never generate any alert at all. Two-sided:

* *Up*: X1's `death_ascertainment` at a **second** vintage is essentially unmoved (30%
  **0.882–0.917**, 90% 0.789–0.955) and still sits **above** 0.842, so this build is the
  conservative one. It is **not** used as an input — it comes from the fit with the worst
  disclosed diagnostics in X1's battery (lowest bulk ESS 6, lowest tail ESS 14), even though its
  worst R-hat improved 2.19 → 1.56. ECDC's "87.2% of identified case contacts under follow-up" is
  a *different* indicator from DON622's 79.7% seen-in-24-hours and is **not** read as improvement.
* *Down*: the outbreak keeps spreading into less-surveilled ground — **67 of 178** health zones
  across eight provinces with a newly affected zone (Yakoma, Nord Ubangi) and Ituri's share of
  cumulative cases down again 72.5% → **71.2%**; X1's `death_confirmation` slipped (30%
  0.416–0.517 → **0.398–0.497**); ECDC's standing judgement is unchanged.
* Held up structurally by X3's "Deaths are considered a more reliable indicator of epidemic growth,
  given higher relative ascertainment of fatal outcomes", and by the fact that ~64–71% of
  *confirmed* deaths are community deaths — which proves community deaths reach and pass through
  the system at scale rather than vanishing.
* There is still **no direct measurement** of this quantity, which is why its sd stays the widest
  in the build.

**Structural shock `RHO_D_SHOCK_SD = 0.102`, held.** Narrowing: a third consecutive clean
retrospective validation; the anchor two scrape days past the frontier rather than three, with
those days implying 38.5 deaths/day against the mirror-carried fortnight's 36.9 (**1.04×**, against
1.10× last run); ECDC's independent row for 2026-10-28 matching the repository in **all four**
columns. Widening: the **2026-10-30 death-column scrape failure** (§1.2d), landing directly on this
metric; the unmeasured share of `s` at 32.2%; no new DON; and an M7 test that is no longer clean.

**Result: ρ_d median 0.718** (50% 0.648–0.781; 90% 0.539–0.857) → factor **1.39** (90% 1.17–1.86).

### 4.4 D3 — funnel pressure, testing backlog, contact-tracing gaps, access (shape the shocks)

Not a route of its own; it sets the structural shocks and bounds D5.

* **Contact follow-up.** DON622: 30 130 contacts under follow-up, 24 017 seen in 24 h = **79.7%**
  against a **95.0%** requirement, four of six provinces below it. X3: only ~**20%** of cases found
  through follow-up of listed contacts, 40% ever linked to a chain. S1: 10.6 contacts per case
  against a target ≥20; 15–20% of new cases previously known as contacts against a target >90%.
  These are the strongest quantitative statements that the case funnel leaks at the top.
* **Suspected cases never tested.** S1's 72% of validated alerts laboratory-tested (target >90%) is
  the only measurement, and it is ten weeks old. The ledger's own suspected-case columns have been
  dark for 91–115 days, so **this signal cannot be re-measured from the repository** — recorded as
  a limitation, not estimated.
* **In-repo proxy.** The isolation census ÷ 7-day confirmation rate: 13.86 (10-24) → 13.88 → 13.40
  → 14.47 → 14.41 → 13.04 → **13.64 d** at the anchor. A **1.4-day** band over eight days against a
  4.1-day band last run: the indicator has **settled**, at essentially the same level, on a census
  off its 1130 peak at 980. Settling is not improving, so it moves nothing.
* **Access and insecurity.** X2's "conflict, insecurity, displacement, and limited access"; X3's
  "some affected areas remain outside government control"; X7's "concurrent humanitarian crisis";
  S3's mining communities, informal settlements and IDP sites; S2's 273 403 displaced in Ituri.
  B13 quantifies the burial consequence: insecurity raises the odds of an unsuccessful burial
  **1.73×**.
* **Count harmonization.** ECDC again states DRC data are "under continuous review and
  harmonisation" — a reason the ledger can move for non-epidemiological reasons, carried in the
  shocks.

### 4.5 The M7 test — is the ledger's movement real, or is ascertainment changing?

Nyenswah's test: if independent streams move together, the change is real; if they diverge,
ascertainment is moving. Two weeks before the anchor → at the anchor:

| stream | 2026-10-17 | 2026-10-31 | change |
|---|---|---|---|
| confirmed cases/day | 68.1 | 71.9 | **+5.5%** |
| confirmed deaths/day | 32.1 | 37.4 | **+16.4%** |
| recoveries/day (lagging) | 24.9 | 22.0 | **−11.5%** |
| isolation census | 925 | 980 | **+5.9%** |

**Not clean this week.** Three streams rose and one fell. Recoveries lag by ~12 days (B1's
11.8-day hospitalisation→discharge) and are the noisiest column, so the divergence is weak
evidence; but last run all four moved together and this run they do not, which is a reason **not**
to narrow the case-side shock. The deaths/cases ratio continues to run hot (incremental CFR 0.521
over 7 days, **0.536** over 14, against the crude 0.4875) — consistent either with a real severity
step or with case ascertainment deteriorating relative to death ascertainment; the model cannot
separate them, which is exactly what `RHO_C_SHOCK_SD` is for.

### 4.6 D4 — external analogue prior on the EVD case reporting rate (→ **cases**)

Beta(mean **0.608**, sd **0.133**), **held for a tenth run**; weight **raised 0.17 → 0.18** (§4.7).
Anchors: Gignoux capture–recapture 0.26 (0.34 on the union of lists); CDC/Meltzer 0.40; B6's Sierra
Leone districts 0.27–0.68 in Oct 2014 rising to ≥0.83 by Mar 2015; Scarpino 0.83; B12's
DRC-specific 0.68–0.96; B9's 6% unrecognised symptomatic EVD; B3g's species-matched 0.85 (95% CrI
0.68–0.97) with a serosurvey cross-check at 0.79. Nothing external to this outbreak changed this
week, so the mean is held. Drawn median **0.614**.

### 4.7 D5 and D6 — this outbreak's own funnel, and the external estimate of its ascertainment

**D5 — the measured surveillance funnel, two Gibbons legs, both held.**
*Leg A* = P(a true symptomatic case ever becomes a validated alert) ~ Beta(0.75, 0.115). Bounded
above because BDBV disease is severe enough that most symptomatic cases eventually seek care, the
in-repo alert pipeline is large and loaded (census 980, peak 1130; 3.37 pending investigations per
confirmed case when last published), and B9 found unrecognised symptomatic EVD equal to only 6% of
an intensively followed cohort. Held down by X3's ~20% contact-derived detection, S1's 15–20%
known-contact share, X5's Kenyan index case leaving DRC undetected, and ECDC's standing judgement
that the outbreak is "likely larger than is currently being reported".
*Leg B* = P(ever confirmed | validated alert) ~ Beta(0.78, 0.072), anchored on S1's 72% of
validated alerts tested, shaded up for "ever" and down because a test performed is not a result
entering the national confirmed column and only 83% of alerts are investigated within 24 h.
Drawn median of the product **0.590**.

**D6 — the external model-based ascertainment estimate for this outbreak.** X1 at its new vintage
(cut-off **2026-10-25**, page updated 2026-10-30/31). **Only the ratio is used.**

> M_median = midpoint of the 30% interval ÷ X1's own confirmed denominator
> = (18 572 + 22 214)/2 ÷ 10 060 = 20 393 / 10 060 = **2.0271×**
> M_90%low = 14 455 / 10 060 = **1.4369×**;  M_90%high = 29 685 / 10 060 = **2.9508×**
> lognormal log-median ln 2.0271 = 0.7066; log-sd from the tails (0.7066−0.3624)/1.645 = 0.2093 and
> (1.0821−0.7066)/1.645 = 0.2283 → X1's own implied **≈ 0.219** (was 0.240)

**Target alignment.** X1's ratio is (confirmed *by the cut-off*) / (infections *to date*); the
target here is (*ever* confirmed) / (true cases with *onset* by the anchor). Two corrections, both
raising the ratio: (i) cases already onset but not yet confirmed will still be confirmed — at the
anchor confirmation rate of 71.9/day the in-transit pool is 4.8% (7 d), 6.9% (10 d) or 9.6% (14 d)
of the confirmed total; (ii) X1's denominator includes people infected but not yet symptomatic,
~2.5–3.5% at a ~7-day incubation. Combined (1+0.048…0.096)/(1−0.025…0.035) = **1.07–1.14**, applied
as Normal(1.10, 0.05) truncated to [1.00, 1.20] — **held**, the fractions being within 0.6 pp of
last run's. This is the one place the late-reporting task's object enters this one, and only to
translate an external quantity. Drawn median **D6 = 0.542** (was 0.488).

**log-sd restored 0.270 → 0.275.** Symmetric reversal: last run's cut rested on exactly two claims
and **both have reversed** — the vintage lag went back up 4 d → 6 d, and the four-vintage stability
broke (2.242 → 2.204 → 2.226 → 2.250 → **2.027**, the fifth 9.9% below the fourth; the log-scale sd
of the five vintage medians is **0.044**). Against that, X1's own interval narrowed (0.240 → 0.219)
and its convergence disclosure improved (worst R-hat across 12 fits 2.19 → 1.56). Arithmetically
√(0.219² + 0.165²) = **0.274**, where 0.165 carries the vintage instability, the six-day
stationarity assumption and X1's own "not a measurement" caveat; last run the same decomposition
read √(0.240² + 0.124²) = 0.270. At 0.275 the implied 90% multiplier range is **1.29–3.19×**, which
still reaches into X3's "three- to four-fold". The EC statement is **not** given its own route: it
would double-count X1.

**Weights: 0.27 D1 / 0.17 D1b / 0.18 D4 / 0.14 D5 / 0.24 D6** (one 0.01 transfer, D6 → D4).
D6 loses the 0.01 it was given last run because both of that increase's stated reasons reversed; it
is not cut further, because its own interval narrowed, its convergence improved, and it remains the
only model-based ascertainment estimate built for *this* outbreak. D4 is the recipient because it
is the one route importing neither p_bench nor X1, so the transfer diversifies rather than
concentrates. D5 is **not** given its 0.01 back: the funnel indicator that cost it has stopped
oscillating but has not improved. D1 and D1b are held (§4.2).

Routes are combined on the **logit** scale, then a `RHO_C_SHOCK_SD = 0.177` logit-scale shock
(held: the p_obs corroboration, the settled funnel, the ECDC four-column match and the third clean
retrospective validation all narrow; the reopened D1b clip, the unclean M7 test, X1's 9.9% vintage
move, ten-week-old surveillance indicators and continuing geographic spread all widen). Everything
is capped at `RHO_MAX = 0.97`.

---

## 5. Combination, cross-check and sensitivity

| route | weight | median ρ_c | 50% | 90% |
|---|---|---|---|---|
| D1 CFR-ratio | 0.27 | 0.519 | 0.425–0.623 | 0.310–0.795 |
| D1b window-decomposed | 0.17 | 0.513 | 0.424–0.609 | 0.311–0.744 |
| D4 external analogue | 0.18 | 0.614 | 0.517–0.705 | 0.380–0.817 |
| D5 surveillance funnel | 0.14 | 0.590 | 0.515–0.660 | 0.405–0.750 |
| D6 external model | 0.24 | 0.542 | 0.449–0.654 | 0.343–0.858 |
| **combined ρ_c** | | **0.560** | 0.498–0.626 | 0.414–0.736 |
| **ρ_d (D2 build)** | | **0.718** | 0.648–0.781 | 0.539–0.857 |

**Coherence.**

* realised ρ_d/ρ_c (median of the ratio) = **1.262**; the pure identity would require
  p_obs/p_bench = **1.351**. The combined estimate is therefore slightly *less* case-pessimistic
  than the CFR identity alone (pure CFR route would give ρ_c = 0.531), because D4, D5 and D6 all
  sit above it.
* The implied **effective complete-ascertainment CFR** is 0.4999 × 0.560/0.718 = **0.390**, against
  the p_bench prior mean 0.370 — inside the p_bench distribution, on its upper side.
* **Non-circular cross-checks on ρ_d** (invert the identity using a route that does *not* use ρ_d):
  via D4 → 0.608 × 0.4999/0.370 = **0.822** (above), via D6 → **0.732** (below), the D2 mechanistic
  build **0.718** (between). Two-sided, and tighter than last run's 0.820/0.658 bracket.
* **Implied totals** (context only; the CSV reports rates and factors): true cases ≈ **18 685**
  (90% 14 215 – 25 291), ~8 218 never reported; true deaths ≈ **7 111** (90% 5 954 – 9 460),
  ~2 008 never reported; implied true crude CFR **0.381**.
* **External scale check.** X1's infection median at its 2026-10-25 cut-off is 20 393; this
  estimate's true-*case* median rescaled to the same date is **17 958** — lower, as it must be,
  because this task's denominator excludes asymptomatic and pre-symptomatic infection (B14/B15).

**Sensitivity (medians, from the generator's own grid).**

| lever | value → ρ_c |
|---|---|
| p_bench | 0.248→0.483 · 0.314→0.527 · 0.349→0.549 · **0.370→0.562** · 0.410→0.587 · 0.490→0.637 · 0.520→0.656 |
| p_obs | 0.460→0.578 · 0.472→0.572 · 0.4875→0.565 · 0.4990→0.559 · **0.4999→0.559** · 0.5112→0.554 · 0.540→0.542 |
| D6 multiplier | 1.40→0.619 · 1.437→0.612 · 1.80→0.570 · **2.0271→0.554** · 2.25→0.541 · 2.951→0.512 · 3.50→0.497 · 4.00→0.485 |
| D4 mean | 0.50→0.539 · 0.55→0.548 · **0.608→0.558** · 0.70→0.576 · 0.79→0.597 · 0.85→0.615 |
| D6 weight | 0.00→0.557 · 0.12→0.560 · **0.24→0.560** · 0.35→0.559 · 0.50→0.557 |

| lever | value → ρ_d |
|---|---|
| s (out-of-centre share) | 0.59→0.728 · 0.6206→0.724 · **0.6403→0.721** · 0.669→0.718 · 0.70→0.714 · 0.75→0.707 |
| confirmed/known | 0.800→0.684 · 0.835→0.714 · **0.844→0.721** · 0.878→0.751 · 0.930→0.795 |
| known/true | 0.760→0.648 · 0.800→0.683 · **0.842→0.719** · 0.880→0.751 · 0.899→0.768 (X1's `death_ascertainment` 30% midpoint) · 0.910→0.777 |

Two readings worth stating. First, **ρ_c is far more sensitive to p_bench than to anything
measured**: the defensible p_bench span 0.248–0.520 moves ρ_c from 0.483 to 0.656. Second, the D6
weight is almost **flat** (0.557–0.560 from weight 0 to 0.50) because D6's median now sits very
close to the combined median — this week's case move comes from D6's *value*, not from its weight.

---

## 6. What changed versus the 2026-10-27 run — and an explicit attribution

| Quantity | 2026-10-27 | 2026-11-03 | Why |
|---|---|---|---|
| anchor_date / values | 2026-10-24, 9964 / 4841 | **2026-10-31, 10 467 / 5 103** (scrape, 2 d past the frontier) | Ledger; mirror frontier 2026-10-29. The previous anchor is now mirror-carried and identical |
| p_obs | 0.4990 (logit sd 0.190) | **0.4999 (sd 0.190 held)** | Series. Drift flattening; joint MLE agrees to 4 dp at κ̂ 0.5837; back-calc 0.492–0.512 brackets; mirror-frontier control 0.0011 |
| p_bench | 0.370 (sd 0.082) | **0.370 (sd 0.082)** | Held. No new BDBV CFR evidence of any kind |
| `s` (out-of-centre share) | 0.6405 | **0.6403** | Same construction, this anchor's weights. No new DON arrived |
| confirmed/known | 0.844 (sd 0.072) | **0.844 (sd 0.074)** | Centre re-derived unchanged; sd widened because the unmeasured share of `s` rose 28.5% → 32.2% |
| known/true | 0.842 (sd 0.084) | **0.842 (sd 0.084)** | Held. X1's `death_ascertainment` unmoved above; geographic spread continues below |
| ρ_d shock | 0.102 | **0.102** | Held. Third clean retrospective validation and an exact ECDC four-column match, against the first death-column scrape failure |
| **ρ_d** | 0.718, 90% 0.542–0.855, factor 1.39 | **0.718, 90% 0.539–0.857, factor 1.39** | Centre unmoved; the interval widens 0.314 → 0.318 |
| D4 | 0.608 (sd 0.133), weight 0.17 | **held 0.608, weight 0.18** | Nothing external changed; receives D6's 0.01 |
| D5 legs | A 0.75 (0.115), B 0.78 (0.072), weight 0.14 | **held, weight 0.14** | The funnel settled but did not improve |
| **D6** | 0.488 (M 2.2503, log-sd 0.270), weight 0.25 | **0.542 (M 2.0271, log-sd 0.275), weight 0.24** | Fifth vintage 9.9% below the fourth; lag 4 d → 6 d; X1's own interval narrowed; convergence improved |
| Route weights | 0.27 / 0.17 / 0.17 / 0.14 / 0.25 | **0.27 / 0.17 / 0.18 / 0.14 / 0.24** | One symmetric 0.01 transfer, D6 → D4 |
| Case shock | 0.177 | **0.177** | Held. Reopened D1b clip and an unclean M7 test offset by a well-corroborated p_obs and a settled funnel |
| **ρ_c** | 0.543, 90% 0.400–0.707, factor 1.84 | **0.560, 90% 0.414–0.736, factor 1.79** | Almost entirely the D6 re-read |
| New sources | X7, X8, X1 4th vintage | **X1 5th vintage, X8 (ECDC 2026-10-30), X9 (AFRO sitrep 23, retrieved at last)** | §1.6 |

**Attribution (`reasoning/code/underreporting_attrib_2026-11-03.py`, same algebra, same seed).**

| Run | ρ_c median [90%] | ρ_d median [90%] |
|---|---|---|
| **A** last run's parameters, last run's data (reproduces the 2026-10-27 publication exactly) | 0.543 [0.400, 0.708] | 0.718 [0.541, 0.856] |
| **B** last run's parameters, **this** run's data | 0.544 [0.401, 0.708] | 0.718 [0.541, 0.856] |
| **C** this run's parameters, this run's data (**published**) | 0.560 [0.414, 0.736] | 0.718 [0.539, 0.857] |

Data move **+0.0010** on ρ_c and **+0.0000** on ρ_d; judgement move **+0.0157** on ρ_c and
**−0.0001** on ρ_d. One-at-a-time swaps out of B: the **D6 re-read alone** takes ρ_c to **0.560**
(+0.016); the **weight transfer alone** takes it to **0.546** (+0.002); the `confirmed/known` sd
widening alone leaves ρ_c at 0.544 and widens ρ_d's 90% to [0.539, 0.857]. The counterfactual
"this run's parameters but last week's D6 multiplier" lands at **0.546**, so the D6 re-read
accounts for **+0.014** of the published figure and everything else for +0.002. (The swaps are not
exactly additive, because the routes combine on the logit scale.)

**Essentially the entire case move is one external number being re-read**, and — stated plainly —
**the weight cut I made in response does not damp it**. Trimming D6 from 0.25 to 0.24 in favour of
D4 moves ρ_c *up* by 0.002, because D4's median (0.614) sits above D6's (0.542) either way. The
cut is still the right symmetric response to D6's demonstrated vintage instability, but it buys
robustness (a smaller stake in one model), not a smaller move. 90% widths: ρ_c 0.307 → **0.322**,
ρ_d 0.314 → **0.318** — both wider, as the two parameter changes imply, and that widening is where
the added caution actually lands.

**Three honest observations.** First, **the case metric moved and the death metric did not, and
that is the right asymmetry this week**: the only genuinely new quantitative input is X1's new
vintage, which bears on cases; on the death side no new measurement arrived at all. Second, the
case move is **borrowed confidence**: it is one model's revision, not an observation, and the same
model's own history now shows it can move 10% in five days — which is precisely why its weight was
cut and its spread restored rather than the move being taken at face value. Third, **I retired
uncertainty #14 too early last week.** The clip's absence was an artefact of where the 28-day
window grid happened to fall, not a property of the data; it has returned with the grid, and it is
now carried as a stated bias rather than declared fixed.

---

## 7. Main uncertainties

1. **p_bench remains the single most influential assumption.** Its supported range is 0.248 (B3f)
   to 0.50 (B3c in-ETC) — and to 0.52 if X1's structural CFR per infection is taken literally —
   moving ρ_c from **0.483** to **0.656**. B3g is the best available anchor (species-matched,
   explicitly ascertainment-adjusted) but it is one paper on one 130-case outbreak. **This vintage
   X1's structural CFR rose** to 30% 0.50–0.55 (90% 0.41–0.64), i.e. it now implies essentially
   *no* CFR excess at all; if that were right, the CFR-ratio routes would be badly biased down and
   the true ρ_c would sit near 0.63–0.66. It is not adopted because X1's own limitations page says
   its posteriors largely track weakly-informed priors, but it is the largest single risk to this
   estimate's direction.
2. **D1b's first window clips again (uncertainty #14, reopened).** Window 1's p_obs,w of 0.2755
   forces ρ_c,w = ρ_d for the outbreak's least-ascertained phase. The clip itself lowers the route
   by 1.4%, but the residual bias is **upward** and unquantified. It is carried, not corrected.
3. **The cumulative `s` now rests on two unmeasured segments covering a third of all deaths.**
   1643 of 5103 confirmed deaths (**32.2%**) sit in segments with no measurement, up from 28.5%;
   S1's 0.59 is extrapolated back across 2606 deaths on a judgement about its wording, corrected
   only by a named +0.03 uplift. Over the whole defensible span (s = 0.59 to 0.75) ρ_d runs
   0.728 → 0.707, so the lever is real but bounded. **Every further week without a WHO DON widens
   this.**
4. **`known/true` for deaths — the single largest unmeasured quantity in the whole build.** No
   source measures it. X1's `death_ascertainment` brackets it from above at two vintages, but from
   the worst-converged fit in X1's battery (bulk ESS 6). Its span 0.760–0.910 moves ρ_d
   0.648 → 0.777.
5. **D6 is one model, and it has now demonstrated vintage instability.** Four stable vintages were
   used last week as a reason to narrow and upweight it; the fifth moved 9.9%. The log-sd has been
   restored and the weight cut, but the route still carries 0.24 and its median moved the published
   case figure by +0.016 on its own.
6. **The anchor is scrape-supplied, two days past the authoritative mirror, and the scrape layer
   failed on the death column this week** (§1.2d). The pipeline caught it on monotonicity, and the
   anchor row itself is internally consistent and corroborated by the SitRep metadata — but this is
   the first such failure in the October window and it reduces the credit the scrape layer had
   earned over three clean retrospective validations.
7. **Surveillance-performance indicators are ten weeks old.** S1 (2026-08-21) is still the only
   measurement of alert testing, SDB coverage, contacts per case and known-contact yield. `q` and
   D5's leg B rest on it. Neither DON622, nor ECDC, nor AFRO sitrep 23 republishes any of them.
8. **The M7 test is no longer clean.** Recoveries fell 11.5% over the fortnight while deaths rose
   16.4%, so the model cannot cleanly separate "severity rose" from "case ascertainment fell
   relative to death ascertainment". The incremental CFR over 14 days is 0.536 against a crude
   0.4875.
9. **The epidemic is still spreading geographically** — 67 of 178 health zones, eight provinces, a
   newly affected zone, Ituri's share falling 72.5% → 71.2% — so a *cumulative-to-date*
   ascertainment estimate is being read across a system whose composition is changing. New
   provinces are likely to be ascertained worse than Ituri, biasing the cumulative estimate up.
10. **Denominator mismatch.** X1's denominator is *infections*; this task's is *symptomatic cases*.
    B14 (~25% asymptomatic) and B15 (3.3% seropositive asymptomatic contacts) bracket the
    adjustment far too loosely for a point correction, so none is applied beyond the
    pre-symptomatic part of the transit adjustment. If the asymptomatic share is nearer 25% than
    3%, D6 understates ρ_c materially.
11. **No capture–recapture, no serosurvey, no line list** exists for this outbreak (S5 states this
    explicitly). Every number here is an indirect inference.
12. **Count harmonisation.** ECDC again notes DRC data are "under continuous review and
    harmonisation"; a future harmonisation could move the confirmed columns for reasons unrelated
    to ascertainment.
13. **`q` = 0.77 is a shaded judgement, not a measurement**, and it is the dominant contributor to
    leg 1's spread.
14. **Signals the permitted evidence does not let me assess at all this run:** suspected cases
    never tested (the ledger's suspected columns are 91–115 days dark, and no external source
    republishes alert-testing); zone-level ascertainment heterogeneity (S5: "no zone-specific
    ascertainment data"); abscondment rates from treatment centres (no source publishes them for
    this outbreak); and the current share of community deaths actually swabbed (S1's 49% SDB
    coverage is the last measurement, ten weeks old).

---

## 8. Self-check

`reasoning/code/underreporting_selfcheck_2026-11-03.py` — **974 checks run, 0 failed.** It does not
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
* **6 data rows**, header matches the specification exactly (24 columns), no `horizon` or
  `days_from_anchor` column, no duplicate (metric, quantity) pair, rates to 3 dp and the factor to
  2 dp **as printed**. ✔
* `forecast_date` = 2026-11-03, `country` = DRC, `anchor_date` = 2026-10-31 on every row, matching
  the **independently re-derived** anchor (10 467 / 5 103). ✔
* **Case/death difference justified:** ρ_c median 0.560 < ρ_d median 0.718, and the case factor
  1.79 > the death factor 1.39. Deaths are better ascertained because (a) death is the severe end
  of the spectrum that the CFR excess itself measures (M6), (b) ~64–71% of confirmed deaths are
  already community deaths, proving community deaths pass through the system at scale, and (c) X3
  states deaths are "a more reliable indicator … given higher relative ascertainment of fatal
  outcomes". The case interval is **relatively** wider (1.78× vs 1.59×) because the case side rests
  on five routes with an unmeasured benchmark, a model whose multiplier just moved 10%, and a
  clipped window; the death side rests on one mechanistic build with three measured composition
  shares. The absolute widths are close (0.322 vs 0.318) because the death side's dominant leg
  (`known/true`) is wholly unmeasured. ✔
* **Every current-outbreak figure traces to an in-repo file** — `DRC_numerical_data_daily.csv` and
  its metadata, read by the evidence script and re-read independently by the self-check. **Every
  web input is cited** with a URL and a fetch date in §1.4–§1.6, and the only external *numbers*
  entering arithmetic are: three death-location **shares** (0.59, 264/372, 307/482), one infection
  **ratio** and its quantiles (X1), and the literature benchmarks behind p_bench, q, the analogue
  0.878 and D4. **No external count enters any total.** ✔
* **Provenance:** the anchor row traces to INSP SitRep n.170; the previous run's anchor row
  (2026-10-24) is unchanged in all four columns; all three cumulative series are monotone; the
  2026-10-30 death cell is blank and the metadata's rejected claim of 5372 does exceed the anchor;
  the DON cross-walk, the full `s` → confirmed/known chain and the D6 multiplier are each
  re-derived from source without importing the generator; the 2026-10-27 CSV is present and
  unaltered. ✔
* **Scope:** this is a present-state nowcast of the share of cases/deaths **never** reported,
  keyed to `anchor_date`. It is distinct from reporting delay (the late-reporting task) and is not
  a four-week forecast of counts, regime or spillover. ✔
