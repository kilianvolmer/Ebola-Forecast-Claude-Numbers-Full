# Underreporting (ascertainment) nowcast — 2026 Bundibugyo Ebola outbreak, DR Congo

**forecast_date 2026-11-10 · information cutoff 2026-11-10T00:00Z · country DRC · anchor_date 2026-11-07**

**Output:** `forecasts/underreporting/2026-11-10_full.csv` — 6 rows (2 metrics × 3 quantities), no
horizon columns. This is a **present-state nowcast** of the share of true cases/deaths that is
**never** reported as confirmed. It is *not* a four-week forecast of counts, and it is *not* the
reporting-delay (backfill) object, which is the separate late-reporting task: reports still in
transit count as **reported** here.

| metric | quantity | median | 50% | 90% |
|---|---|---|---|---|
| cases | reporting_rate | **0.552** | 0.490 – 0.617 | 0.407 – 0.723 |
| cases | underreporting_rate | **0.448** | 0.383 – 0.510 | 0.277 – 0.593 |
| cases | underreporting_factor | **1.81×** | 1.62 – 2.04 | 1.38 – 2.46 |
| deaths | reporting_rate | **0.714** | 0.643 – 0.778 | 0.533 – 0.856 |
| deaths | underreporting_rate | **0.286** | 0.222 – 0.357 | 0.144 – 0.467 |
| deaths | underreporting_factor | **1.40×** | 1.29 – 1.56 | 1.17 – 1.88 |

Implied for context (not published as counts): true symptomatic cases to 2026-11-07
≈ **19 770** (90% 15 100 – 26 830), i.e. ~8 850 never reported; true deaths ≈ **7 460**
(90% 6 220 – 9 990), i.e. ~2 135 never reported; implied true crude CFR **0.377** against the
reported **0.4875**.

---

## 1. Sources

### 1.1 In-repository — the only source of current-outbreak case and death figures

| File | Used for |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | The DRC daily series. Every case and death figure in this document is read from it. 170 lines, 2026-05-14 → **2026-11-07** |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance: the authoritative GitHub-mirror frontier per indicator, `insp_fallback` / `insp_gap_fallbacks` (SitRep-grid scrapes), `github_parser_conflicts`, `parser_preferred_dates` |
| `data/processed/outdated_INSP_reports.csv` | The superseded-SitRep ledger (5 entries, unchanged this run) |
| `scripts/underreporting_cfr_deconv_2026-09-15.py` | The **vetted** delay-adjusted-CFR estimator, imported **unmodified** (read only); only its three date constants are overridden |
| `forecasts/underreporting/2026-11-03_full.csv`, `reasoning/2026-11-03_underreporting-full.md` | The prior round, used as a prior and scored in §3. (No `prior_forecasts/` mount exists this round; the in-repo prior rounds serve that role) |

### 1.2 Data-quality findings this run

**(a) The mirror advanced 2026-10-29 → 2026-11-06.** All four live indicators now run to
2026-11-06 (C 10 878 / D 5 302 / R 2 919 / I 1 016), four days dark at `forecast_date`.

**(b) The anchor is ONE scrape day past the frontier — the tightest gap in the series.** The
anchor row traces to **SitRep n.177** (`https://insp.cd/sitrep-n177-mve-bdbv-07-11-2026/`),
recorded in `insp_fallback` with C 10 920 / D 5 323 / R 2 940 / I 1 010. Last run the gap was two
days, the run before three.

**(c) Fourth consecutive clean retrospective validation.** The 2026-11-03 run's anchor row
(2026-10-31) was scrape-supplied then; the mirror has since passed it and the repository now
carries **10 467 / 5 103 / 2 824 / 980 — identical in all four columns**. 2026-11-01 and 2026-11-03
also promoted cleanly. No value anywhere in the series was revised.

**(d) The 2026-10-30 death-column event is RESOLVED — and it was not a scrape garble.** Last run
the 2026-10-30 death cell was blank because the SitRep-grid scrape claimed **5372**, which exceeds
the then-anchor 5103 and was rejected on monotonicity. The mirror has now reached that date and
carries **5058**; `github_parser_conflicts` logs `2026-10-30 national_cumulative_confirmed_deaths:
mirror 5058 vs scrape 5372 -> github_retained`, and the death path reads a clean
5026 → 5058 → 5103.

> **5372 − 5058 = 314**, and ECDC (updates of 2026-11-03/05/06/09) states: *"Following data
> harmonisation, the 31 October situation report added 314 deaths to the cumulative totals. These
> deaths were reported to be from Ituri and were not reflected in the subsequent reports."*

So the rejected value was a **real, briefly published harmonisation figure** that DRC itself then
withdrew, not a parser error. Two consequences, both carried in §4.3: the pipeline's rejection was
exactly right (a provenance **narrowing**), and the confirmed-death column is subject to disclosed
±6%-of-cumulative administrative movement (a **widening**, on the confirmed/known boundary).

**(e) Two new minor conflicts, both on 2026-11-06.** Cases mirror 10 878 vs scrape 10 879 (one
case); recovered mirror 2 919 vs scrape 2 935. Both `github_retained`. Neither touches the anchor.

**(f) External rows match the repository exactly, including the anchor row itself.** ECDC's update
of **2026-11-09** states DRC 10 920 confirmed cases, 5 323 deaths, 1 010 hospitalised in isolation
and 2 940 recovered, "data up to 7 November" — **all four of the anchor row's values, on the anchor
date**. WHO AFRO Weekly External Situation Report **24** (data as of 2026-11-01) states 10 532 /
5 126, matching the repository's 2026-11-01 row. epiforecasts' stated denominator at its 2026-11-04
cut-off, 10 741, matches the repository's 2026-11-04 row. **No external count enters any
arithmetic** (evidence script §11); this is recorded only as corroboration that the external
sources read the same ledger.

**(g) The left-hand side of the funnel is still dark.** `national_cumulative_suspected_cases`
(270, 2026-08-04, **98 days**), `national_cumulative_suspected_deaths` (91, 2026-07-11, **122
days**), `national_suspected_cases_under_investigation` (13 393, 2026-08-04, **98 days**). The
"suspected cases never tested" signal therefore **cannot be assessed directly from the ledger**;
only the isolation census survives as a proxy. 2026-11-02 carries no row at all and is interpolated
onto the daily grid by the vetted loader.

### 1.3 What the ledger says about itself, at the anchor

| Indicator | Value (2026-11-07) | Prior run (anchor 2026-10-31) |
|---|---|---|
| anchor confirmed cases / deaths | **10 920 / 5 323** | 10 467 / 5 103 |
| crude CFR | 5323 / 10920 = **0.4875** | 0.4875 |
| outcome-resolved share (D+R)/C | (5323 + 2940)/10920 = **0.7567** | 0.7573 |
| deaths / resolved outcomes D/(D+R) | 5323 / 8263 = **0.6442** | 0.6437 |
| suspect-isolation census | **1 010** | 980 |
| funnel ratio (census ÷ 7-day confirmation rate) | **15.61 d** (15.33–15.80 d over the last five days) | 13.64 d |
| 7-day rates | **64.7 cases/day, 31.4 deaths/day** | 71.9 / 37.4 |
| incremental CFR, last 7 / 14 / 21 / 28 d | **0.4857 / 0.5042 / 0.5201 / 0.5082** | 0.5209 / 0.5356 / 0.5151 / 0.5143 |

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

Unchanged from the 2026-11-03 run. A targeted search on **2026-11-10** again found **no new BDBV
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
| **X1** | **epiforecasts, "Estimating the current size of the 2026 DRC Bundibugyo virus outbreak"**, dev build — <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/summary>, <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/national> (**fetched 2026-11-10**) | **Re-read at a NEW vintage: data cut-off 2026-11-04, pages updated 2026-11-06/07 — THREE days behind this anchor, against six last run.** Verified: infections to date, reported and unreported, **30% 20 186–24 307, 60% 18 174–27 106, 90% 15 508–32 571**; **10 741** laboratory-confirmed cases by the cut-off; "roughly **1.4–3.0×** as many infections"; `p_drc_national` 30% **0.523–0.643**, 60% 0.467–0.716, 90% **0.384–0.839**; `death_ascertainment` 30% **0.874–0.914**, 60% 0.847–0.931, 90% **0.793–0.954**; `death_confirmation` 30% **0.377–0.475**, 90% 0.263–0.669; **structural CFR per infection 51.6% (90% CrI 40.0–62.7%)**, 30% 0.49–0.54; **delay-corrected confirmed-case CFR 47.5% (90% CrI 44.1–51.3%)** against a naive 48.7%. **Convergence:** joint fit worst R-hat **1.064**, lowest bulk ESS **84**, lowest tail ESS 46, **0 divergent transitions** in 2000 draws, "passes the convergence checks with warnings"; across all 12 fits the worst R-hat is **2.19**, now in the **onsets (DRC)** fit, whose lowest bulk ESS is **5** and lowest tail ESS **14**. Limitations (carried, unchanged): "Provincial testing enters the prior, not the likelihood"; most posteriors "largely track those priors"; "every estimate is a model-based extrapolation under strong assumptions, not a measurement" |
| **X8** | **ECDC, public-health event 2026-EIP-00026, update dated 2026-11-09 (DRC data as of 8 November, case data up to 7 November)** — <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-11-09> (**fetched 2026-11-10**) | DRC 10 920 confirmed cases / 5 323 deaths; 1 010 hospitalised in isolation; 2 940 recovered — **all four are this run's anchor-row values**. **67 of 178 health zones** across **eight provinces**. Provincial split: Ituri 7 614 cases / 3 594 deaths (**69.7%** of cumulative cases, down from 71.2%), Nord-Kivu 2 697/1 478 (**+12.8%** on the week against a national +6.3%), Haut-Uélé 486/213, Tshopo 96/31, Bas-Uélé 13/4, Nord Ubangi 9/1, Sud-Kivu 3/1, Sud Ubangi 2/1. **"In total, 69.8% of identified case contacts were under follow-up in the affected provinces."** Judgement unchanged: given "gaps in epidemiological information and limited follow-up of contacts", "it is likely that the outbreak in DRC is larger than currently reported in terms of the number of affected cases/areas"; and "Data reported by DRC on confirmed cases and deaths are under continuous review and harmonisation". **No count from it enters any arithmetic** |
| **X8b** | **ECDC updates of 2026-10-30, 2026-11-03, 2026-11-05 and 2026-11-06** — <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-10-30>, `/2026-11-03`, `/2026-11-05`, `/2026-11-06` (**all fetched 2026-11-10**) | **NEW this run — the same contact-follow-up indicator, five consecutive readings:** 2026-10-30 **87.2%**, 2026-11-03 **84.0%**, 2026-11-05 **83.9%**, 2026-11-06 **82.7%**, 2026-11-09 **69.8%**. Monotone non-increasing; ratio last/first **0.8005**. The 2026-11-03 and 2026-11-06 updates also carry the **314-death harmonisation** disclosure quoted in §1.2d |
| **X9b** | **WHO AFRO, Bundibugyo Virus Disease Outbreak, DRC \| Kenya \| Nigeria, Weekly External Situation Report 24, data as of 2026-11-01** — landing page via <https://www.afro.who.int/countries/democratic-republic-of-congo/publications> (**fetched 2026-11-10**) | **NEW this run.** States a cumulative **10 532 confirmed cases and 5 126 confirmed deaths** at 2026-11-01 (crude CFR 48.7%), which **matches the repository's 2026-11-01 row exactly**; 67 health zones, eight provinces, Yakoma (Nord-Ubangi) added 2026-10-28. **The report PDF itself was not read**, and the landing page publishes **no** death-location split, contact-follow-up rate, SDB, alert-testing or swabbing indicator. Corroboration only |
| **X7** | WHO Disease Outbreak News **2026-DON622**, published 2026-10-23, DRC data as of 2026-10-20 — <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON622> (fetched 2026-10-27; **still the latest DON** — searches on 2026-11-10 found none after it) | "Of the **482 deaths** reported since the 8 October update, **307 occurred in communities and 175 in treatment centres**" (307/482 = **0.6369**). Contact follow-up: "**30 130 contacts** … under follow-up across six provinces", "**24 017 were seen in the previous 24 hours**, a follow-up rate of **79.7%** against a required threshold of **95.0%**". "sustained, high-level transmission"; the high community-death share shows "challenges in **early case detection and timely access to appropriate care**"; a "concurrent humanitarian crisis" |
| **X4** | WHO DON **2026-DON619**, report date 2026-10-08 — <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON619> (fetched 2026-10-13) | "**264 of the 372 reported deaths occurred in communities** and 108 in treatment centres" (264/372 = **0.7097**). Contact follow-up 80.4%; "a persistent gap in the ability to monitor exposed people consistently throughout the 21-day follow-up period" |
| **X3** | WHO, "Second meeting of the IHR Emergency Committee …", 2026-08-28 — <https://www.who.int/news/item/28-08-2026-second-meeting-of-the-ihr-emergency-committee-on-the-epidemic-of-ebola-bundibugyo-virus-disease-in-the-democratic-republic-of-the-congo---meeting-report> (fetched 2026-10-06; a search on **2026-11-10** again found **no third EC meeting**, so this remains current at **eleven weeks** old) | "substantial under-ascertainment may be occurring, with the true number of infections potentially **three- to four-fold higher**"; "**Deaths are considered a more reliable indicator of epidemic growth, given higher relative ascertainment of fatal outcomes**"; "only approximately **20% of BVD cases being identified through the follow up of listed contacts**, and 40% … eventually linked to a chain of transmission"; "some affected areas remain **outside government control**" |
| **X5** | Kenya MoH / WHO AFRO — first imported BVD case confirmed 2026-10-06; third case found in quarantine 2026-10-16 (<https://www.afro.who.int/countries/kenya/news/who-supports-kenyas-ebola-response-third-case-found-early-quarantine>, fetched 2026-10-20); X7 reports nine Kenyan cases to 2026-10-20 and one imported case in Nigeria | **Qualitative only, n small.** The Kenyan index case became symptomatic in DRC, travelled by road and air, and was confirmed only after death abroad — one concrete instance of a symptomatic BDBV case leaving DRC without entering its confirmed column. Shades D5 leg A; moves nothing by itself |
| **X2** | WHO DON 2026-DON618, 2026-09-25 | "**83.4%** of identified contacts were successfully monitored … 26 980 of 32 342"; "**conflict, insecurity, displacement, and limited access to basic services**" |
| S1 | Kabasele D., Meyer E., Kabore I., et al., *MMWR* 2026;75:554–556, published 2026-09-10, **indicators as of 2026-08-21** — <https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm> (fetched 2026-09-29) | "**10.6 contacts identified per confirmed case (target ≥20)**"; new cases previously known as contacts **15%–20% (target >90%)**; alerts investigated within 24 h **83%**; "**Laboratory testing was performed for 72% of validated alerts (target >90%)**"; "**59%** of confirmed Ebola deaths are occurring **outside an ETU** (target = 0%)"; "**49%** of affected health zones had at least one **SDB team**". **Now eleven weeks old** |
| S2 | WHO DON 2026-DON602, 2026-05-16 | "a critical **four-week detection gap**"; "**a large number of community deaths** … potentially associated with unsafe burial practices"; 273 403 displaced persons in Ituri |
| S3 | WHO DON 2026-DON617, 2026-09-10 | "**85.3%** … 21 359 of 24 719 contacts seen"; restricted healthcare access in "mining communities, informal settlements and sites for internally displaced persons" |
| S4 | Fujiwara S., Nishiura H., *New Microbes New Infect* 2026;72:101811 | R₀ from suspected **and** confirmed **3.26** vs **8.90** from confirmed only; "the actual incidence is **substantially greater than reported count**"; RT-PCR capacity "as small as **40 testing per day**" by early June 2026 |
| S5 | Verheyden J.G.L., et al., medRxiv 2026.08.19.26360792 v2 | "**no zone-specific ascertainment data** with which to test this directly" |
| S6 | Mooring E.Q., et al., *MMWR* 2026;75(22):285–289 | "the true number of BVD deaths … is **unknown**. Some deaths from BVD **might not have been confirmed**" |
| S7 | *Cureus* editorial, July 2026 | "contact follow-up in Ituri province is only 21%". **Recorded as a conflict with the national figures, not used**; it widens rather than moves |

**Abstentions and non-use, recorded this run.**
(i) **No WHO DON has appeared after DON622** (searched 2026-11-10) — a **second** consecutive week,
so **no new death-location split arrived**. The practical consequence is in §4.3: the unmeasured
tail of `s` grew from 416 to **636** confirmed deaths and the unmeasured share of `s` from 32.2% to
**35.0%**.
(ii) **No third IHR Emergency Committee meeting**, and **no new MMWR** on this outbreak since S1.
(iii) **No new BDBV CFR study, serosurvey or capture–recapture analysis** of any kind.
(iv) WHO AFRO sitrep **24** was located but only its landing page was read; it publishes no
surveillance-performance indicator, and no sitrep past 24 exists.
(v) From X1 only the **ratio** enters the arithmetic. Its `p_drc_national`, `death_ascertainment`,
`death_confirmation`, structural CFR and delay-corrected CFR enter only as **controls**.
(vi) X7's "307 of 482", X4's "264 of 372" and S1's "59%" are **composition shares**; ECDC's
contact-follow-up readings are **percentages**; ECDC's "314 deaths" is used **qualitatively**, to
identify what the rejected 2026-10-30 value was and to scale it against the implied pool — **no
external count enters any cumulative total**. §4.3 uses the repository's own confirmed-death column
to validate the DON denominators.
(vii) The preprints.org cascade preprint (202609.0256) and the Lancet ID Ituri stochastic-modelling
study remain **HTTP 403** and contribute nothing, as in every run since 2026-10-06.

### 1.7 Analysis scripts (this run)

| Script | Purpose |
|---|---|
| `reasoning/code/underreporting_evidence_2026-11-10.py` | Provenance audit; **independent derivation of `anchor_date` from the CSV text**; validation of the previous run's anchor; the M1 delay-adjusted CFR with the full delay / post-mortem / κ / free-delay-back-calculation battery plus a mirror-frontier control; the M4 window decomposition; the M7 multi-stream test; the funnel ratio; the in-transit pool; the dark-indicator census; a monotonicity audit; §9 the DON death-location cross-walk and the death-weighted segment weights; **§10 the RESOLUTION of the 2026-10-30 death-column event and the exact-314 test**; §11 external row-level corroboration (ECDC, AFRO 24, X1); **new §12 the ECDC contact-follow-up series and the ledger's counter-signal**. Imports `scripts/underreporting_cfr_deconv_2026-09-15.py` **unmodified** and overrides only its three date constants |
| `reasoning/code/underreporting_nowcast_2026-11-10.py` | 400 000-draw Monte Carlo (seed 20261110). Every judgement call is a named, documented constant in its PARAMETERS block. **Writes the CSV** and prints the leg-A arithmetic and the sensitivity grid reproduced in §5 |
| `reasoning/code/underreporting_attrib_2026-11-10.py` | Attribution: the identical combination under last run's parameters on last run's data, last run's parameters on **this** run's data, and this run's parameters on this run's data, plus nine one-at-a-time swaps and three counterfactuals (§6) |
| `reasoning/code/underreporting_selfcheck_2026-11-10.py` | **1004** automated validity / coherence / schema / precision / provenance checks on the output CSV — all pass (§8). It does not import the generator |

Run with `/usr/bin/env python3.13` (`/usr/local/bin/python3.13`, numpy 2.5.3, scipy 1.18.1). No file
outside `forecasts/underreporting/`, `reasoning/code/` and this document was created or modified.
No `git` command was run.

---

## 2. Frame

* `forecast_date` = **2026-11-10**; information cutoff **2026-11-10T00:00Z**; nothing published
  after it is used.
* Country = **DRC** only. Other countries enter only through the spillover forecast. (The Kenyan
  and Nigerian cases X5 are used only as qualitative evidence about *DRC* case detection.)
* **`anchor_date` = 2026-11-07**: the latest date on or before the cutoff on which the DRC series
  reports either cumulative confirmed cases or deaths. On that date it reports both, and it is also
  the series end. `anchor` = **10 920 confirmed cases, 5 323 confirmed deaths**. Derived from the
  CSV text by the evidence script and re-derived independently by the self-check script.
* **Target.** Of all true BDBV cases (by symptom onset) and deaths (by date of death) in DRC up to
  2026-11-07, whether or not ever tested, the fraction **ever** reported as a confirmed case or
  confirmed death — *including reports that arrive after the anchor*. Cases and deaths still in
  transit through the funnel are **not** underreporting here; they belong to the late-reporting task.
* **"True cases"** means symptomatic BDBV disease meeting the case definition. Asymptomatic and
  paucisymptomatic infection is deliberately excluded (§4.7, uncertainty #10).

---

## 3. Evaluation of the 2026-11-03 forecast against what has since been reported

Ascertainment is never directly observed, so "evaluation" means: did the ledger's subsequent
evolution behave as that run's reasoning said it would, and were its stated premises confirmed?

| The 2026-11-03 run said | What the ledger / the literature now shows | Verdict |
|---|---|---|
| "the anchor row is scrape-supplied (2 d past the frontier) … the scrape layer has been tested and passed three times" | The mirror advanced to 2026-11-06, so that row (2026-10-31) is now **mirror-carried with identical values in all four columns** (10 467 / 5 103 / 2 824 / 980). **Four** consecutive anchors validated this way; 2026-11-01 and 2026-11-03 promoted cleanly too | **Premise confirmed a fourth time** |
| "the 2026-10-30 scrape claimed 5372 … the **first death-column scrape failure**" and the ρ_d shock was held on it | **Reinterpreted, not merely resolved.** The mirror now carries **5058**, and 5372 − 5058 = **314** — exactly the Ituri deaths ECDC says the 31 October situation report added by harmonisation and then withdrew. It was never a parser failure; it was a real figure DRC published and retracted | **The rejection was right; the diagnosis was wrong.** The event moves from "scrape reliability" to "ledger harmonisation volatility" — see §4.3 |
| ρ_c 0.560 (90% 0.414–0.736), factor 1.79, "almost entirely the D6 re-read … borrowed confidence" | X1's **sixth** vintage reads **2.0712×**, **+2.2%** on the fifth: the 9.9% drop has partially retraced but not reversed. Nothing in the ledger contradicted the published figure | **Not falsified; the model that moved it last week moved back a fifth of the way** |
| "the case metric moved and the death metric did not, and that is the right asymmetry this week … the only genuinely new quantitative input is X1's new vintage" | This week the position is the opposite: a **new, repeated, outbreak-specific surveillance measurement** arrived (ECDC's contact-follow-up series, five readings) and it bears on **both** metrics | **Superseded by better evidence** → D5 leg A and `known/true` both move, asymmetrically (§4.3, §4.7) |
| "D5 is **not** given the 0.01 back: the funnel indicator … has stopped oscillating but has not improved" | The funnel ratio **deteriorated as a step**: 13.64 d at that anchor, then 14.25, 15.56, 15.38, 15.80, 15.33, **15.61 d** — seven readings in a 15.3–15.8 d band against the previous 13.0–14.5 d band, on a census that is flat (1008 → 1010) while confirmations fell 71.9 → 64.7/d | **The wait-and-see was vindicated and has now resolved — downward.** D5's legs are widened and leg A lowered; its weight is raised to 0.15 |
| "`P_OBS_LOGIT_SD` held at 0.190 … the expanding-window drift flattened to +0.0009" | The drift has **reversed and shrunk**: 0.4999 (10-31) → 0.4994 → 0.4995 → **0.4987** (anchor), a 0.0012 range; the joint MLE agrees to **four decimals** for a fourth run; the mirror-frontier control is within **0.0008** at a one-day gap | **A genuine plateau, now visible from both sides** → the first cut, 0.190 → 0.185 |
| "the M7 test is no longer clean (three streams rose and one fell)" | This week **all three flow streams fell together** — cases −11.0%, deaths −21.4%, recoveries −17.1% — with the census flat (+0.2%). A coherent deceleration, not an ascertainment artefact; but a flat alert pool against falling confirmations is the funnel-loading signal above | **Cleaner on direction, with a new wrinkle** |
| "ρ_d 0.718 … `s` = 0.6403; `CONF_KNOWN_SD` widened 0.072 → 0.074 because the unmeasured share rose to 32.2%" | No new WHO DON for a **second** week, so no new share. The same construction on this anchor's weights gives **s = 0.6402** and the same published confirmed/known **0.844**. The unmeasured share rose again to **35.0%** | **Centre confirmed, evidence base thinner again** → `CONF_KNOWN_SD` widened 0.074 → 0.077 |
| "X1's `death_ascertainment` … brackets this leg from above, so it is not lowered"; `known/true` held at 0.842 for a third run | Four signals now point **down** and none up: Ituri's share of cumulative cases 71.2% → **69.7%**; `death_ascertainment` eased 0.882–0.917 → **0.874–0.914**; `death_confirmation` slipped a **second** time, 0.398–0.497 → **0.377–0.475**; contact follow-up fell 87.2% → 69.8% | **First one-sided week** → `known/true` lowered 0.842 → 0.838 |
| "the non-circular cross-check on ρ_d is two-sided: D4 0.822 above, D6 0.732 below, D2 0.718 between" | Still two-sided: **D4 0.819 above, D6 0.709 below, D2 0.714 between** — but the lower side has narrowed to 0.005 | **Holds, but only just on the lower side** (uncertainty #15, new) |

**What changed as a result.** (i) **D5 leg A is lowered 0.750 → 0.735** by an explicit, named
calculation on ECDC's contact-follow-up series, with its sd widened 0.115 → 0.120; **leg B's sd is
widened 0.072 → 0.076** on the funnel-ratio step; and **D5's weight rises 0.14 → 0.15**, the 0.01
coming back from D4. (ii) **`known/true` is lowered 0.842 → 0.838** — one quarter of the relative
move applied to leg A, because a death generates an alert far more readily than a mild case does.
(iii) **`CONF_KNOWN_SD` is widened 0.074 → 0.077** and **`RHO_D_SHOCK_SD` cut 0.102 → 0.100**: the
harmonisation volatility is put on the confirmed/known boundary where it belongs, and the pure
provenance shock is cut because provenance improved on every available test. (iv) **`P_OBS_LOGIT_SD`
is cut 0.190 → 0.185** on a plateau now visible from both sides. (v) **D6 is re-read at 2.0712×**
with log-sd 0.274 and weight held at 0.24; its transit adjustment falls 1.10 → 1.09 as confirmations
slowed. (vi) p_bench, `s`'s construction and centre, `q`, D4's mean, both structural-shock-free
blends and `RHO_C_SHOCK_SD` are **held**, with reasons given in §4.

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

**Why it is not just reporting delay.** The naive crude CFR 5323/10920 = 0.4875 understates the
CFR among *resolved* cases because deaths among recent cases have not yet happened or been
reported. The M1 (Nishiura) estimator corrects exactly that: with the B1 hospitalisation→death pmf
(mean 4.2 d, sd 6.4 d), the known-outcome fraction is **u_T = 0.9774**, so

> p_obs = (D/C)/u_T = 0.4875 / 0.9774 = **0.4987**.

Delay is therefore *removed* before any ascertainment inference, which is what keeps this task
separate from the late-reporting task.

**Corroboration of p_obs.**

| Control | Value | Reading |
|---|---|---|
| Nishiura M1 at the anchor | **0.4987** | the applied value |
| Joint deaths+recoveries Poisson MLE (κ̂ = 0.5768) | **0.4987** | agrees to **four decimals**, a fourth consecutive run |
| Free-delay Poisson back-calculation, eight windows | θ ∈ **0.493 – 0.518**, identified in **7 of 8** | **brackets** the estimate; span 0.025 (0.020 last run) |
| Mirror-frontier control (2026-11-06, no post-frontier scrape row) | **0.4995** | differs by **0.0008** at a **one-day** gap |
| Same estimator at last run's anchor | **0.4999** | reproduces the 2026-11-03 publication exactly |
| Delay-pmf battery | 0.4935 (fast 2.5/4.0) – **0.4987** (central) – 0.5136 (slow 9.0/5.0); onset-basis 7.5/6.8 → 0.5088 | spread ±0.010 |
| Post-mortem-confirmation mixture, φ = 0.2 / 0.35 / 0.5 | 0.4966 / 0.4951 / 0.4936 | at most −0.005 |
| Expanding window, last six readings | 0.4990 (10-24) → 0.4997 → 0.4989 → 0.4999 → 0.4994 → 0.4995 → **0.4987** | drift **reversed and tiny**: range 0.0012 this week |
| X1's independent delay-corrected confirmed-case CFR | **47.5% (90% CrI 44.1–51.3%)** | centre 2.4 pp **below**, interval covers |

`P_OBS_LOGIT_SD` cut **0.190 → 0.185**: the plateau is now visible from both sides and the
frontier gap is one day, against a back-calculation span widened only by the shortest, noisiest
window.

**The benchmark.** p_bench ~ Beta(mean **0.370**, sd **0.082**) — the BDBV CFR that *complete*
ascertainment would show. The mean rests on **B3g**, the only ascertainment-adjusted BDBV CFR
(0.314 pre-intervention, 0.251 post, ~15% under-ascertainment), which pools the two primary BDBV
investigations at (39+34)/((116+62)/0.85) = **0.349** rather than their uncorrected 73/178 = 0.410;
it is held up from there by B3c's in-ETC 0.50 and B3f's +3.8 pp/day diagnostic-delay coefficient,
and kept near the case-weighted pool rather than the outbreak-level pools (B3d 0.328, B3e 0.34,
B3f 0.248). **Held for a sixth run**: no new BDBV CFR evidence of any kind exists.

**The identity (M2, generalised).** Russell's form assumes perfect death ascertainment; here

> **ρ_c = ρ_d · p_bench / p_obs**, with p_bench/p_obs = 0.370/0.4987 = **0.7419**.

At the drawn medians this route gives **D1 = 0.516** (50% 0.422–0.622; 90% 0.308–0.792).

### 4.2 D1b — the same identity per 4-week window (→ **cases**)

Applying one cumulative cCFR to 25 weeks assumes ascertainment was constant; B6 measured the
opposite. The identity is therefore applied per 4-week window and recombined as a **true-case-
weighted harmonic mean**, which is what "reported ÷ true" means for a cumulative total.

| window | ΔC | p_obs,w | ρ_c,w/ρ_d |
|---|---|---|---|
| 2026-05-24 … 06-20 | 902 | **0.3024** | **1.0000 (CLIPPED from 1.2235)** |
| 2026-06-21 … 07-18 | 1341 | 0.5407 | 0.6843 |
| 2026-07-19 … 08-15 | 2601 | 0.5636 | 0.6565 |
| 2026-08-16 … 09-12 | 2255 | 0.5049 | 0.7329 |
| 2026-09-13 … 10-10 | 1778 | 0.4647 | 0.7961 |
| 2026-10-11 … 11-07 | 1942 | 0.5083 | 0.7280 |

Harmonic recombination (clipped) = **0.7310**; unclipped it would be 0.7392; the cumulative form
(D1) is 0.7419. So D1b sits **1.5% below D1**.

**Uncertainty #14 stays open.** Window 1's p_obs,w of 0.3024 is below p_bench, so the identity
would read that phase as *better* than complete ascertainment and the clip caps it at ρ_c,w = ρ_d.
In that phase the response was at its weakest (S2's "critical four-week detection gap", S4's ~40
tests/day), so true ascertainment was almost certainly **much worse** than ρ_d, and **D1b remains
biased up by an amount the clip cannot remove**. The clip is *milder* than last run (unclipped
1.2235 against 1.3430) because the 28-day grid re-cut, but the direction is unchanged. The remedy
is *not* to shift weight to D1, which applies no ascertainment-drift correction at all, so the
D1/D1b pair keeps its combined weight of 0.44 and the bias is carried as a stated uncertainty.

At the drawn medians, **D1b = 0.508** (50% 0.419–0.604; 90% 0.307–0.739).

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
| 2026-10-21 … 2026-11-07 | **636** | **0.6369** | **unmeasured** — carries DON622, the nearest |
| **total** | **5323** | **s = 0.6402** | (prior run 0.6403) |

Then with **q = 0.77** (S1's measured 72% of validated alerts laboratory-tested, shaded **up** by
0.05 because the target is *ever* confirmed and fatal alerts attract post-mortem swabbing, shaded
**down** from anything higher by S1's 49% SDB coverage and B13's 1.73× insecurity odds of an
unsuccessful burial; **held**, and now **eleven weeks** stale):

* a = 0.77 × 0.3598 / (0.6402 + 0.77 × 0.3598) = 0.27706 / 0.91726 = **0.3021**
* confirmed/known (mechanistic) = 0.3021 + 0.6979 × 0.77 = **0.8395**
* blended 0.75 / 0.25 with the mature-response analogue **0.878** = **0.8491**
* published centre = 0.8491 − 0.005 = **0.844** (unchanged for a third run)

**sd widened 0.074 → 0.077**, for two reasons that both land on *this* leg:

1. The share of cumulative confirmed deaths in **unmeasured** segments rose again, 32.2% → **35.0%**
   (1863 of 5323: the 1227-death interpolated gap plus a tail that grew 416 → 636), because a
   **second** week passed with no WHO DON while the ledger added 220 deaths. DON622 is now 18 days
   stale at the anchor, and `q` is unmeasured for eleven weeks.
2. The **314-death harmonisation event** (§1.2d) is a disclosed, administrative movement of the
   confirmed-death column worth **314/5058 = 6.2%** of the then-cumulative total, and it lands
   precisely on the confirmed/known boundary this leg models.

**The centre is not moved by (2), and here is the arithmetic for why.** At the anchor this leg's
0.844 already posits (1 − 0.844)/0.844 × 5323 ≈ **984** known-but-unconfirmed deaths. The 314 Ituri
deaths that harmonisation located and then withdrew are **~32% of that implied pool** — a partial,
observed instance of exactly the gap the leg models, not evidence the gap is larger. The episode
therefore **corroborates the size of the centre**; its information content is about variance, so it
goes into the sd. (Had those deaths been re-added rather than withdrawn they would be *backfill* —
the late-reporting task's object, not underreporting; they were not.)

**Leg 2 — known/true, lowered 0.842 → 0.838 (sd 0.084 held).** Deaths that never generate any alert
at all. For the first time in four runs the week's evidence is **one-sided**, with four signals down
and none up:

* Ituri's share of cumulative confirmed cases fell again, 72.5% → 71.2% → **69.7%**, while
  Nord-Kivu grew **+12.8%** on the week against a national **+6.3%** — the epidemic keeps moving
  into less-surveilled ground. 67 of 178 health zones, eight provinces.
* X1's `death_ascertainment` eased, 30% 0.882–0.917 → **0.874–0.914** (midpoint 0.8995 → 0.894). It
  still sits **above** 0.838, so this build remains the conservative one, and it is still **not**
  used as an input: across X1's 12 fits the worst R-hat is now **2.19** with lowest bulk ESS **5**.
* X1's `death_confirmation` slipped for a **second** consecutive vintage, 0.398–0.497 →
  **0.377–0.475**.
* ECDC's contact follow-up fell across five readings, 87.2% → **69.8%**: fewer monitored contacts
  means more deaths occurring with no alert attached to them.

Held up structurally, as before, by X3's "Deaths are considered a more reliable indicator of
epidemic growth, given higher relative ascertainment of fatal outcomes", and by the fact that
~64–71% of *confirmed* deaths are community deaths — which proves community deaths reach and pass
through the system at scale rather than vanishing.

**The move is deliberately small: −0.004, i.e. 0.5% relative, against the 2.0% relative cut applied
to the case-side funnel leg (D5 leg A) on the same contact-follow-up signal.** The asymmetry is the
point: a death is far more likely than a mild case to generate an alert whether or not the decedent
was a monitored contact, so the same surveillance degradation must bite less here. There is still
**no direct measurement** of this quantity, which is why its sd stays the widest in the build.

**Structural shock `RHO_D_SHOCK_SD` cut 0.102 → 0.100.** Narrowing, and this is the strongest
provenance week in the series: a **fourth** consecutive clean retrospective validation; the anchor
**one** day past the frontier; **ECDC publishing all four anchor-row values on the anchor date**
(no previous run has had a same-date external match of a scrape-supplied anchor row); AFRO sitrep
24 matching 2026-11-01; and last week's rejected death value resolved in the pipeline's favour.
Widening: the reason the rejection was right is itself new information — the ledger published and
withdrew 314 deaths, and ECDC repeats that DRC data are "under continuous review and
harmonisation"; no new DON for a second week; 35.0% of `s` unmeasured. The widening is real but it
is about the confirmed/known **boundary**, which is where it has been put; what is left for this
shock is pure provenance, and provenance improved on every available test — hence a 0.002 cut, not
a larger one.

**Result: ρ_d median 0.714** (50% 0.643–0.778; 90% 0.533–0.856) → factor **1.40** (90% 1.17–1.88).

### 4.4 D3 — funnel pressure, testing backlog, contact-tracing gaps, access (shape the shocks)

Not a route of its own; it sets the structural shocks and bounds D5.

* **Contact follow-up — the one indicator that moved this week.** ECDC's "% of identified case
  contacts under follow-up in the affected provinces", five consecutive readings of the same
  indicator from the same source: **87.2% (10-30) → 84.0% (11-03) → 83.9% (11-05) → 82.7% (11-06)
  → 69.8% (11-09)**; monotone non-increasing, ratio 0.8005, of which 0.9484 is the gradual part and
  0.8440 the final three-day step. The separately defined WHO "seen in the previous 24 hours"
  series is also falling (85.3% → 83.4% → 80.4% → 79.7%), so two differently defined indicators
  agree on direction. X3 remains the bound on how much this can matter: only ~**20%** of cases are
  identified through follow-up of listed contacts. S1: 10.6 contacts per case against a target ≥20;
  15–20% of new cases previously known as contacts against a target >90%.
* **Suspected cases never tested.** S1's 72% of validated alerts laboratory-tested (target >90%) is
  the only measurement, and it is eleven weeks old. The ledger's own suspected-case columns have
  been dark for 98–122 days, so **this signal cannot be re-measured from the repository** — recorded
  as a limitation, not estimated.
* **In-repo proxy — a clear step, not a wobble.** The isolation census ÷ 7-day confirmation rate:
  13.64 (10-31) → 14.25 → 15.56 → 15.38 → 15.80 → 15.33 → **15.61 d** at the anchor. Seven readings
  in a 15.3–15.8 d band against last week's 13.0–14.5 d band, on a census that is flat
  (1008 → 1010 over the fortnight) while confirmations fell 71.9 → 64.7/day. A flat alert pool
  clearing more slowly is **predominantly a delay signal**, and delay belongs to the late-reporting
  task — which is why D5 leg B's *mean* is held and only its sd widened.
* **Access and insecurity.** X2's "conflict, insecurity, displacement, and limited access"; X3's
  "some affected areas remain outside government control"; X7's "concurrent humanitarian crisis";
  S3's mining communities, informal settlements and IDP sites; S2's 273 403 displaced in Ituri.
  B13 quantifies the burial consequence: insecurity raises the odds of an unsuccessful burial
  **1.73×**.
* **Count harmonization.** No longer a generic caveat: ECDC discloses a concrete episode (+314 then
  −314 Ituri deaths) and repeats that DRC data are "under continuous review and harmonisation".
  Carried in `CONF_KNOWN_SD` and in both shocks.

### 4.5 The M7 test — is the ledger's movement real, or is ascertainment changing?

Nyenswah's test: if independent streams move together, the change is real; if they diverge,
ascertainment is moving. Two weeks before the anchor → at the anchor:

| stream | 2026-10-24 | 2026-11-07 | change |
|---|---|---|---|
| confirmed cases/day | 72.7 | 64.7 | **−11.0%** |
| confirmed deaths/day | 40.0 | 31.4 | **−21.4%** |
| recoveries/day (lagging) | 20.0 | 16.6 | **−17.1%** |
| isolation census | 1008 | 1010 | **+0.2%** |

**All three flow streams fell together**, which reads as a genuine deceleration rather than an
ascertainment artefact — cleaner on direction than last week, when three rose and one fell. The
wrinkle is the **flat census against falling confirmations**, which is the funnel-loading signal in
§4.4.

The incremental CFR **cooled**: 0.5209 → **0.4857** over 7 days, now *below* the crude 0.4875. Read
naively that is evidence *against* a deteriorating case ascertainment, and it is the main
counter-signal to the contact-follow-up story. But it is weak: after the delay correction the CFR
is essentially flat (p_obs 0.4999 → 0.4987), so most of the incremental move is a composition
artefact of decelerating incidence rather than information about ascertainment. Weak evidence on
both sides is exactly why the contact-follow-up move is **damped by half** (§4.7) and why
`RHO_C_SHOCK_SD` is **not narrowed**.

### 4.6 D4 — external analogue prior on the EVD case reporting rate (→ **cases**)

Beta(mean **0.608**, sd **0.133**), mean **held for an eleventh run**; weight **cut 0.18 → 0.17**
(§4.7). Anchors: Gignoux capture–recapture 0.26 (0.34 on the union of lists); CDC/Meltzer 0.40;
B6's Sierra Leone districts 0.27–0.68 in Oct 2014 rising to ≥0.83 by Mar 2015; Scarpino 0.83; B12's
DRC-specific 0.68–0.96; B9's 6% unrecognised symptomatic EVD; B3g's species-matched 0.85 (95% CrI
0.68–0.97) with a serosurvey cross-check at 0.79. B6's "maturing response" premise — the main
reason the mean sits as high as 0.608 — is *worse* met than last week, but that is this outbreak's
own evidence and belongs in D5, so the mean is held and the weight moved instead. Drawn median
**0.614**.

### 4.7 D5 and D6 — this outbreak's own funnel, and the external estimate of its ascertainment

**D5 — the measured surveillance funnel, two Gibbons legs. The only substantive new
outbreak-specific measurement in eleven weeks lands here.**

*Leg A* = P(a true symptomatic case ever becomes a validated alert), **lowered Beta(0.75, 0.115) →
Beta(0.735, 0.120)**. The arithmetic is explicit and reproduced by the self-check:

> multiplier = 1 − (1 − `EVER_RECOVERY`) × `F_CONTACT_ROUTE` × (1 − `CONTACT_FU_NOW`/`CONTACT_FU_PREV`)
> = 1 − (1 − 0.50) × 0.20 × (1 − 0.698/0.872) = 1 − 0.5 × 0.20 × 0.1995 = **0.9800**
> leg A mean = 0.750 × 0.9800 = **0.735**

with `CONTACT_FU_PREV` = 0.872 (ECDC 2026-10-30, the reading the prior mean was set on),
`CONTACT_FU_NOW` = 0.698 (ECDC 2026-11-09, data to the anchor date), `F_CONTACT_ROUTE` = 0.20 (X3:
"only approximately 20% of BVD cases being identified through the follow up of listed contacts" —
degrading that route cannot degrade the other four-fifths), and `EVER_RECOVERY` = 0.50, a stated
judgement that half the loss is recovered because the target is *ever* becoming a validated alert:
a case missed while a contact can still present later through the ordinary alert route. For
comparison, undamped (`EVER_RECOVERY` = 0) the mean would be **0.720**; scaling the whole funnel by
the indicator's ratio — taking it at face value — would give **0.600**. The damping is deliberately
generous to the status quo, because the final 12.9-pp step is large, unexplained and unreplicated,
and because the ledger's own counter-signal (§4.5) points the other way. sd widened to 0.120.

Leg A remains bounded above because BDBV disease is severe enough that most symptomatic cases
eventually seek care, the in-repo alert pipeline is large and loaded (census 1010; 3.37 pending
investigations per confirmed case when last published), and B9 found unrecognised symptomatic EVD
equal to only 6% of an intensively followed cohort. It is held down by X3's ~20% contact-derived
detection, S1's 15–20% known-contact share, X5's Kenyan index case leaving DRC undetected, and
ECDC's standing judgement that the outbreak is "likely larger than currently reported".

*Leg B* = P(ever confirmed | validated alert) ~ **Beta(0.78, 0.076)**, mean **held**, sd widened
from 0.072. Anchored on S1's 72% of validated alerts tested, shaded up for "ever" and down because
a test performed is not a result entering the national confirmed column and only 83% of alerts are
investigated within 24 h — now eleven weeks stale. The funnel-ratio step (§4.4) is predominantly a
*delay* signal and delay is the other task's object, so the mean is held; but a sustained
throughput shortfall does raise the never-confirmed share at the margin, so the sd is widened.

Drawn median of the product **0.577** (was 0.590). **Weight raised 0.14 → 0.15**: a route that has
just been re-measured, after ten weeks with no indicator at all, should carry more weight, not
less.

**D6 — the external model-based ascertainment estimate for this outbreak.** X1 at its new vintage
(cut-off **2026-11-04**, pages updated 2026-11-06/07). **Only the ratio is used.**

> M_median = midpoint of the 30% interval ÷ X1's own confirmed denominator
> = (20 186 + 24 307)/2 ÷ 10 741 = 22 246.5 / 10 741 = **2.0712×**
> M_90%low = 15 508 / 10 741 = **1.4438×**;  M_90%high = 32 571 / 10 741 = **3.0324×**
> lognormal log-median ln 2.0712 = 0.7281; log-sd from the tails (0.7281−0.3672)/1.645 = 0.2193 and
> (1.1094−0.7281)/1.645 = 0.2318 → X1's own implied **≈ 0.2256** (was 0.219)

**Target alignment.** X1's ratio is (confirmed *by the cut-off*) / (infections *to date*); the
target here is (*ever* confirmed) / (true cases with *onset* by the anchor). Two corrections, both
raising the ratio: (i) cases already onset but not yet confirmed will still be confirmed — at the
anchor confirmation rate of 64.7/day the in-transit pool is 4.1% (7 d), 5.9% (10 d) or 8.3% (14 d)
of the confirmed total, smaller than last run's 4.8/6.9/9.6% because confirmations slowed; (ii)
X1's denominator includes people infected but not yet symptomatic, ~2.5–3.5% at a ~7-day
incubation. Combined (1+0.041…0.083)/(1−0.025…0.035) = **1.068–1.122**, midpoint 1.095, applied as
Normal(**1.09**, 0.05) truncated to [1.00, 1.20] — lowered from 1.10. This is the one place the
late-reporting task's object enters this one, and only to translate an external quantity. Drawn
median **D6 = 0.526** (was 0.542).

**log-sd 0.275 → 0.274, i.e. effectively held.** The six vintages now read 2.242 → 2.204 → 2.226 →
2.250 → 2.027 → **2.071**: the sixth is **+2.2%** on the fifth, so the 9.9% break has partially
retraced but is not reversed, and the sample log-sd of the six vintage medians is **0.0449**
(0.044 for five). The one clear improvement is the vintage **lag, 6 d → 3 d**, which is why the
extra (non-X1) component is cut 0.165 → 0.155: √(0.2256² + 0.155²) = **0.274**, where 0.155 carries
the vintage instability, the three-day stationarity assumption and X1's own "not a measurement"
caveat. At 0.274 the implied 90% multiplier range is **1.32–3.25×**, which still reaches into X3's
"three- to four-fold". The EC statement is **not** given its own route: it would double-count X1.
**Weight held at 0.24** — neither a rise nor a cut is earned by a model whose multiplier moved 9.9%
and then 2.2% across two vintages.

**Weights: 0.27 D1 / 0.17 D1b / 0.17 D4 / 0.15 D5 / 0.24 D6** (one 0.01 transfer, D4 → D5, giving
back last week's move in the opposite direction, because this week's new information *is* specific
to this outbreak and D4 is the one route with no outbreak-specific content).

Routes are combined on the **logit** scale, then a `RHO_C_SHOCK_SD = 0.177` logit-scale shock
(**held**; see §4.5 and the generator's comment block — the provenance and p_obs narrowing is
offset by a degrading, partly unexplained case funnel, and the uncertainty the new signal creates
has been put in D5's own two legs rather than double-counted here). Everything is capped at
`RHO_MAX = 0.97`.

---

## 5. Combination, cross-check and sensitivity

| route | weight | median ρ_c | 50% | 90% |
|---|---|---|---|---|
| D1 CFR-ratio | 0.27 | 0.516 | 0.422–0.622 | 0.308–0.792 |
| D1b window-decomposed | 0.17 | 0.508 | 0.419–0.604 | 0.307–0.739 |
| D4 external analogue | 0.17 | 0.614 | 0.517–0.705 | 0.379–0.816 |
| D5 surveillance funnel | 0.15 | 0.577 | 0.500–0.651 | 0.386–0.746 |
| D6 external model | 0.24 | 0.526 | 0.437–0.635 | 0.333–0.830 |
| **combined ρ_c** | | **0.552** | 0.490–0.617 | 0.407–0.723 |
| **ρ_d (D2 build)** | | **0.714** | 0.643–0.778 | 0.533–0.856 |

**Coherence.**

* realised ρ_d/ρ_c (median of the ratio) = **1.272**; the pure identity would require
  p_obs/p_bench = **1.348**. The combined estimate is therefore slightly *less* case-pessimistic
  than the CFR identity alone (the pure CFR route would give ρ_c = 0.530), because D4 and D5 sit
  above it.
* The implied **effective complete-ascertainment CFR** is 0.4987 × 0.552/0.714 = **0.386**, against
  the p_bench prior mean 0.370 — inside the p_bench distribution, on its upper side.
* **Non-circular cross-checks on ρ_d** (invert the identity using a route that does *not* use ρ_d):
  via D4 → 0.608 × 0.4987/0.370 = **0.819** (above), via D6 → **0.709** (below), the D2 mechanistic
  build **0.714** (between). Still two-sided, but the lower side has narrowed from 0.060 to
  **0.005** — recorded as new uncertainty #15.
* **Implied totals** (context only; the CSV reports rates and factors): true cases ≈ **19 770**
  (90% 15 100 – 26 830), ~8 850 never reported; true deaths ≈ **7 460** (90% 6 220 – 9 990),
  ~2 135 never reported; implied true crude CFR **0.377**.
* **External scale check.** X1's infection median at its 2026-11-04 cut-off is 22 246; this
  estimate's true-*case* median rescaled to the same date is **19 445** — lower, as it must be,
  because this task's denominator excludes asymptomatic and pre-symptomatic infection (B14/B15).

**Sensitivity (medians, from the generator's own grid).**

| lever | value → ρ_c |
|---|---|
| p_bench | 0.248→0.475 · 0.314→0.519 · 0.349→0.541 · **0.370→0.554** · 0.410→0.579 · 0.490→0.630 · 0.520→0.649 |
| p_obs | 0.460→0.570 · 0.4875→0.556 · 0.4935→0.553 · **0.4987→0.551** · 0.4999→0.550 · 0.5088→0.547 · 0.540→0.534 |
| D6 multiplier | 1.40→0.613 · 1.444→0.606 · 1.80→0.565 · 2.027→0.549 · **2.071→0.546** · 2.25→0.536 · 3.032→0.505 · 3.50→0.492 · 4.00→0.481 |
| D4 mean | 0.50→0.532 · 0.55→0.540 · **0.608→0.550** · 0.70→0.567 · 0.79→0.587 · 0.85→0.604 |
| **D5 leg A mean** | 0.550→0.530 · 0.600 (indicator at face value)→0.536 · 0.650→0.541 · 0.720→0.550 · **0.735→0.551** · 0.750 (prior run)→0.553 · 0.800→0.559 |
| D6 weight | 0.00→0.552 · 0.12→0.553 · **0.24→0.552** · 0.35→0.550 · 0.50→0.546 |

| lever | value → ρ_d |
|---|---|
| s (out-of-centre share) | 0.59→0.724 · 0.6206→0.720 · **0.6402→0.717** · 0.669→0.714 · 0.70→0.710 · 0.75→0.703 |
| confirmed/known | 0.800→0.680 · 0.820→0.697 · 0.835→0.710 · **0.844→0.717** · 0.878→0.746 · 0.930→0.791 |
| known/true | 0.760→0.649 · 0.800→0.683 · **0.838→0.716** · 0.842 (prior run)→0.719 · 0.880→0.752 · 0.894 (X1's `death_ascertainment` 30% midpoint)→0.764 · 0.910→0.778 |

Three readings worth stating. First, **ρ_c is still far more sensitive to p_bench than to anything
measured**: the defensible span 0.248–0.520 moves ρ_c from 0.475 to 0.649. Second, **the new
contact-follow-up lever is modest even taken at face value** — scaling the whole funnel by 0.8005
would move ρ_c only 0.553 → 0.536, so this week's headline signal is worth at most ~0.017 and, as
applied, 0.002. Third, the D6 weight is almost **flat** (0.546–0.553 from weight 0 to 0.50),
because D6's median sits close to the combined median.

---

## 6. What changed versus the 2026-11-03 run — and an explicit attribution

| Quantity | 2026-11-03 | 2026-11-10 | Why |
|---|---|---|---|
| anchor_date / values | 2026-10-31, 10 467 / 5 103 | **2026-11-07, 10 920 / 5 323** (scrape, 1 d past the frontier) | Ledger; mirror frontier 2026-11-06. The previous anchor is now mirror-carried and identical |
| p_obs | 0.4999 (logit sd 0.190) | **0.4987 (sd 0.185)** | Series. Drift reversed and tiny; joint MLE agrees to 4 dp at κ̂ 0.5768; mirror-frontier control 0.0008 at a 1-day gap |
| p_bench | 0.370 (sd 0.082) | **0.370 (sd 0.082)** | Held. No new BDBV CFR evidence of any kind |
| `s` (out-of-centre share) | 0.6403 | **0.6402** | Same construction, this anchor's weights. No new DON for a second week |
| confirmed/known | 0.844 (sd 0.074) | **0.844 (sd 0.077)** | Centre re-derived unchanged; sd widened for the unmeasured share (32.2% → 35.0%) and the disclosed 314-death harmonisation |
| known/true | 0.842 (sd 0.084) | **0.838 (sd 0.084)** | First one-sided week: diffusion, both X1 death posteriors easing, contact follow-up falling |
| ρ_d shock | 0.102 | **0.100** | Fourth clean validation, a 1-day frontier gap, an exact same-date four-column ECDC match, and the 2026-10-30 rejection vindicated |
| **ρ_d** | 0.718, 90% 0.539–0.857, factor 1.39 | **0.714, 90% 0.533–0.856, factor 1.40** | Centre −0.004; the 90% interval widens 0.318 → 0.322 |
| D4 | 0.608 (sd 0.133), weight 0.18 | **held 0.608, weight 0.17** | Nothing external changed; gives the 0.01 back to D5 |
| D5 legs | A 0.75 (0.115), B 0.78 (0.072), weight 0.14 | **A 0.735 (0.120), B 0.78 (0.076), weight 0.15** | ECDC contact-follow-up series (five readings) and the funnel-ratio step |
| **D6** | 0.542 (M 2.0271, log-sd 0.275, transit 1.10) | **0.526 (M 2.0712, log-sd 0.274, transit 1.09)** | Sixth vintage +2.2%; lag 6 d → 3 d; in-transit pool smaller |
| Route weights | 0.27 / 0.17 / 0.18 / 0.14 / 0.24 | **0.27 / 0.17 / 0.17 / 0.15 / 0.24** | One symmetric 0.01 transfer, D4 → D5 |
| Case shock | 0.177 | **0.177** | Held. Provenance and p_obs narrowing offset by a degrading, partly unexplained funnel |
| **ρ_c** | 0.560, 90% 0.414–0.736, factor 1.79 | **0.552, 90% 0.407–0.723, factor 1.81** | Judgement, not data: D6's value, D5 leg A and the transit adjustment |
| New sources | X1 5th vintage, ECDC 2026-10-30, AFRO 23 | **X1 6th vintage, ECDC 2026-11-09 + the four-update contact-follow-up series and the 314-death disclosure, AFRO sitrep 24** | §1.6 |

**Attribution (`reasoning/code/underreporting_attrib_2026-11-10.py`, same algebra, same seed
throughout, so A/B/C are draw-comparable; A reproduces the 2026-11-03 median exactly and its
bounds to within one Monte-Carlo unit).**

| Run | ρ_c median [90%] | ρ_d median [90%] |
|---|---|---|
| **A** last run's parameters, last run's data (reproduces the 2026-11-03 publication) | 0.560 [0.413, 0.736] | 0.717 [0.540, 0.856] |
| **B** last run's parameters, **this** run's data | 0.560 [0.413, 0.736] | 0.717 [0.540, 0.856] |
| **C** this run's parameters, this run's data (**published**) | 0.552 [0.407, 0.723] | 0.714 [0.533, 0.856] |

**The data move is +0.0001 on ρ_c and +0.0000 on ρ_d — effectively nil.** Seven days and 453 new
confirmed cases and 220 new confirmed deaths moved the estimate by nothing measurable: p_obs went
0.4999 → 0.4987 and the 28-day window grid re-cut, and the two effects cancelled. The judgement
move is **−0.0076** on ρ_c and **−0.0033** on ρ_d.

One-at-a-time swaps out of B:

| swap | ρ_c | ρ_d |
|---|---|---|
| D6 multiplier 2.0271/0.275 → 2.0712/0.274 | 0.557 (−0.003) | 0.717 |
| D5 leg A 0.750/0.115 → 0.735/0.120 | 0.558 (−0.002) | 0.717 |
| D6 transit adjustment 1.10 → 1.09 | 0.559 (−0.001) | 0.717 |
| known/true 0.842 → 0.838 | 0.559 (−0.001) | **0.713 (−0.004)** |
| conf_known sd 0.074 → 0.077 | 0.560 | 0.717, 90% [0.536, 0.858] |
| weights D4 0.18→0.17, D5 0.14→0.15 | 0.560 (0.000) | 0.717 |
| ρ_d shock 0.102 → 0.100, p_obs sd 0.190 → 0.185, D5 leg B sd 0.072 → 0.076 | 0.560 each | 0.717 each |

and the counterfactuals out of C: holding D6 at last week's 2.0271× gives ρ_c 0.556; holding leg A
at 0.750 gives 0.554; holding known/true at 0.842 gives ρ_c 0.553 and ρ_d 0.717. 90% widths: ρ_c
0.323 → **0.316** (the p_obs cut), ρ_d 0.317 → **0.322** (the conf_known widening).

**Four honest observations.** First, **the ledger told us nothing this week.** The entire −0.008 on
ρ_c is judgement, and the three contributors are each worth 0.001–0.003; no single input dominates,
which is the opposite of last week, when one external number accounted for +0.014. Second, **I
diagnosed last week's data anomaly wrongly.** I called the 2026-10-30 value a scrape garble and
widened the death side on "scrape reliability". It was a real harmonisation figure that DRC
withdrew. The *action* (reject it, widen) was right; the *reason* was not, and the reason has now
been corrected — the widening has been moved onto the confirmed/known boundary and the pure
provenance shock cut. Third, **the week's headline signal is smaller than it looks.** A
contact-follow-up indicator falling 87.2% → 69.8% sounds decisive, but X3 caps the contact route at
~20% of case detection, so even taken wholly at face value it would move ρ_c by 0.017; as applied,
0.002. Reporting the big percentage without that bound would be misleading. Fourth, **the
case-side and death-side moves come from the same signal and are deliberately unequal** (2.0%
relative on leg A, 0.5% relative on known/true); that ratio is a judgement, stated as one, and it
is the single most arguable choice in this run.

---

## 7. Main uncertainties

1. **p_bench remains the single most influential assumption.** Its supported range is 0.248 (B3f)
   to 0.50 (B3c in-ETC) — and to 0.52 if X1's structural CFR per infection is taken literally —
   moving ρ_c from **0.475** to **0.649**. B3g is the best available anchor (species-matched,
   explicitly ascertainment-adjusted) but it is one paper on one 130-case outbreak. X1's structural
   CFR per infection, 51.6% (90% CrI 40.0–62.7%), still implies essentially *no* CFR excess; if
   that were right, the CFR-ratio routes would be badly biased down and the true ρ_c would sit near
   0.63–0.65. It is not adopted because X1's own limitations page says its posteriors largely track
   weakly-informed priors, but it is the largest single risk to this estimate's direction.
2. **D1b's first window clips again (uncertainty #14).** Window 1's p_obs,w of 0.3024 forces
   ρ_c,w = ρ_d for the outbreak's least-ascertained phase. The clip lowers the route by 1.1%, but
   the residual bias is **upward** and unquantified. It is carried, not corrected.
3. **The cumulative `s` now rests on two unmeasured segments covering 35.0% of all deaths** — 1863
   of 5323, up from 32.2%. S1's 0.59 is extrapolated back across 2606 deaths on a judgement about
   its wording, corrected only by a named +0.03 uplift, and the newest measured share is 18 days
   stale. Over the whole defensible span (s = 0.59 to 0.75) ρ_d runs 0.724 → 0.703, so the lever is
   real but bounded. **Every further week without a WHO DON widens this.**
4. **`known/true` for deaths — the single largest unmeasured quantity in the whole build.** No
   source measures it. X1's `death_ascertainment` brackets it from above at three vintages, but
   X1's worst-converged family now has a bulk ESS of 5. Its span 0.760–0.910 moves ρ_d
   0.649 → 0.778. This week's −0.004 is a direction, not a measurement.
5. **The contact-follow-up series is one source, and its decisive step is a single reading.** Four
   gradual declines (87.2 → 82.7) then a 12.9-pp step to 69.8 in three days. If that step is a data
   artefact, leg A should not have moved; if it is real and persists, the applied move is far too
   small (face value would be 0.600, not 0.735). The damping factor `EVER_RECOVERY` = 0.50 is a
   judgement with no measurement behind it, and it is the most arguable number in this run.
6. **The ledger is administratively volatile, and now demonstrably so.** DRC published and withdrew
   314 Ituri deaths (6.2% of the cumulative total) within days; ECDC says review and harmonisation
   are continuing. A future harmonisation could move the confirmed columns for reasons unrelated to
   ascertainment — in either direction.
7. **D6 is one model with demonstrated vintage instability**: 2.242 → 2.204 → 2.226 → 2.250 → 2.027
   → 2.071, a 9.9% break then a 2.2% retrace. Its weight is held at 0.24 and its spread at 0.274.
8. **Surveillance-performance indicators are eleven weeks old** apart from contact follow-up. S1
   (2026-08-21) is still the only measurement of alert testing, SDB coverage, contacts per case and
   known-contact yield. `q` and D5's leg B rest on it, and neither DON622, nor ECDC, nor AFRO
   sitrep 24 republishes any of them.
9. **The funnel-ratio step cannot be separated into delay and never-confirmed.** A flat census
   (1010) with confirmations down 10% means the alert pool clears more slowly; how much of that
   ends in a confirmation that merely arrives late (the other task) and how much ends in no
   confirmation at all (this task) is not identifiable from the repository.
10. **Denominator mismatch.** X1's denominator is *infections*; this task's is *symptomatic cases*.
    B14 (~25% asymptomatic) and B15 (3.3% seropositive asymptomatic contacts) bracket the
    adjustment far too loosely for a point correction, so none is applied beyond the
    pre-symptomatic part of the transit adjustment.
11. **No capture–recapture, no serosurvey, no line list** exists for this outbreak (S5 states this
    explicitly). Every number here is an indirect inference.
12. **The epidemic is still spreading geographically** — 67 of 178 health zones, eight provinces,
    Ituri's share of cumulative cases falling 72.5% → 71.2% → 69.7% — so a *cumulative-to-date*
    ascertainment estimate is being read across a system whose composition is changing. New
    provinces are likely to be ascertained worse than Ituri, biasing the cumulative estimate up.
13. **`q` = 0.77 is a shaded judgement, not a measurement**, and it is the dominant contributor to
    leg 1's spread.
14. **The anchor is scrape-supplied**, one day past the authoritative mirror. This is the smallest
    gap yet and the row is corroborated by ECDC in all four columns on the same date, so this is
    the weakest version of this uncertainty so far — but the row is still not mirror-carried.
15. **NEW — the ρ_d cross-check bracket has nearly closed on the lower side.** Inverting the
    identity gives 0.819 via D4 (above) and **0.709** via D6 (below) against the D2 build's 0.714:
    the lower margin fell from 0.060 to 0.005. The cross-check is still two-sided and so still
    informative, but one more downward D6 vintage would make the D2 build the *lowest* of the
    three, at which point the mechanistic death build would no longer be bracketed from below and
    ρ_d would need re-examination rather than a small nudge.
16. **Signals the permitted evidence does not let me assess at all this run:** suspected cases never
    tested (the ledger's suspected columns are 98–122 days dark, and no external source republishes
    alert-testing); zone-level ascertainment heterogeneity (S5: "no zone-specific ascertainment
    data"); abscondment rates from treatment centres (no source publishes them for this outbreak);
    and the current share of community deaths actually swabbed (S1's 49% SDB coverage is the last
    measurement, eleven weeks old).

---

## 8. Self-check

`reasoning/code/underreporting_selfcheck_2026-11-10.py` — **1004 checks run, 0 failed.** It does not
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
  2026-11-03 file's header, no `horizon` or `days_from_anchor` column, no duplicate
  (metric, quantity) pair, rates to 3 dp and the factor to 2 dp **as printed**. ✔
* `forecast_date` = 2026-11-10, `country` = DRC, `anchor_date` = 2026-11-07 on every row, matching
  the **independently re-derived** anchor (10 920 / 5 323). ✔
* **Case/death difference justified:** ρ_c median 0.552 < ρ_d median 0.714, and the case factor
  1.81 > the death factor 1.40. Deaths are better ascertained because (a) death is the severe end
  of the spectrum that the CFR excess itself measures (M6), (b) ~64–71% of confirmed deaths are
  already community deaths, proving community deaths pass through the system at scale, and (c) X3
  states deaths are "a more reliable indicator … given higher relative ascertainment of fatal
  outcomes". This week's common shock — the contact-follow-up decline — was applied **four times
  harder to cases than to deaths** (2.0% vs 0.5% relative), for the stated reason that a death
  generates an alert far more readily than a mild case does. The case interval is **relatively**
  wider (1.78× vs 1.61×) because the case side rests on five routes with an unmeasured benchmark, a
  model whose multiplier has moved twice, a clipped window and a surveillance indicator whose
  decisive step is unreplicated; the death side rests on one mechanistic build with three measured
  composition shares. The absolute widths are now close and have crossed (0.316 cases vs 0.322
  deaths), because the death side's dominant leg (`known/true`) is wholly unmeasured and its
  confirmed/known sd widened again. ✔
* **Every current-outbreak figure traces to an in-repo file** — `DRC_numerical_data_daily.csv` and
  its metadata, read by the evidence script and re-read independently by the self-check. **Every
  web input is cited** with a URL and a fetch date in §1.4–§1.6, and the only external *numbers*
  entering arithmetic are: three death-location **shares** (0.59, 264/372, 307/482), two contact-
  follow-up **percentages** (0.872, 0.698), one case-detection **route share** (X3's 0.20), one
  infection **ratio** and its quantiles (X1), and the literature benchmarks behind p_bench, q, the
  analogue 0.878 and D4. **No external count enters any total.** ✔
* **Provenance:** the anchor row traces to INSP SitRep n.177; the previous run's anchor row
  (2026-10-31) is unchanged in all three cumulative columns; all three cumulative series are
  monotone; the 2026-10-30 death cell now reads 5058 with the conflict logged as mirror-retained
  and the rejected-minus-carried difference re-derived as exactly 314; the DON cross-walk, the full
  `s` → confirmed/known chain, the D6 multiplier and the D5 leg-A lever are each re-derived from
  source without importing the generator; ECDC's 2026-11-09 figures are checked against the anchor
  row in all four columns; the 2026-11-03 CSV is present and unaltered. ✔
* **Scope:** this is a present-state nowcast of the share of cases/deaths **never** reported,
  keyed to `anchor_date`. It is distinct from reporting delay (the late-reporting task) and is not
  a four-week forecast of counts, regime or spillover. ✔
