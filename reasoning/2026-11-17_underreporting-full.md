# Underreporting (ascertainment) nowcast — 2026 Bundibugyo Ebola outbreak, DR Congo

**forecast_date 2026-11-17 · information cutoff 2026-11-17T00:00Z · country DRC · anchor_date 2026-11-14**

**Output:** `forecasts/underreporting/2026-11-17_full.csv` — 6 rows (2 metrics × 3 quantities), no
horizon columns. This is a **present-state nowcast** of the share of true cases/deaths that is
**never** reported as confirmed. It is *not* a four-week forecast of counts, and it is *not* the
reporting-delay (backfill) object, which is the separate late-reporting task: reports still in
transit count as **reported** here.

| metric | quantity | median | 50% | 90% |
|---|---|---|---|---|
| cases | reporting_rate | **0.560** | 0.497 – 0.625 | 0.413 – 0.737 |
| cases | underreporting_rate | **0.440** | 0.375 – 0.503 | 0.263 – 0.587 |
| cases | underreporting_factor | **1.79×** | 1.60 – 2.01 | 1.36 – 2.42 |
| deaths | reporting_rate | **0.716** | 0.644 – 0.781 | 0.534 – 0.858 |
| deaths | underreporting_rate | **0.284** | 0.219 – 0.356 | 0.142 – 0.466 |
| deaths | underreporting_factor | **1.40×** | 1.28 – 1.55 | 1.17 – 1.87 |

Implied for context (not published as counts): true symptomatic cases to 2026-11-14
≈ **20 320** (90% 15 440 – 27 550), i.e. ~8 940 never reported; true deaths ≈ **7 780**
(90% 6 490 – 10 420), i.e. ~2 210 never reported; implied true crude CFR **0.383** against the
reported **0.4895**.

**The headline of this run is a correction, not a discovery.** Last week's single largest
judgement move — cutting the case-funnel leg from 0.750 to 0.735 because ECDC's contact-follow-up
indicator fell to 69.8% — rested on one reading. That write-up flagged it (uncertainty #5: *"If
that step is a data artefact, leg A should not have moved"*). Four further ECDC readings have since
been published (79.7, 85.5, 80.9, 83.1%); the 69.8% sits **5.68 sd** below the mean of the other
eight. It was an outlier, and the move is largely reversed — by the **same named formula**, now
driven by a mean of four readings instead of one reading. The spread that widening earned is
**kept**, because what the episode established is that this indicator is noisy, not that the funnel
is sound.

---

## 1. Sources

### 1.1 In-repository — the only source of current-outbreak case and death figures

| File | Used for |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | The DRC daily series. Every case and death figure in this document is read from it. 176 rows, 2026-05-14 → **2026-11-14** |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance: the authoritative GitHub-mirror frontier per indicator, `insp_fallback` / `insp_gap_fallbacks` (SitRep-grid scrapes), `github_parser_conflicts`, `parser_preferred_dates` |
| `data/processed/outdated_INSP_reports.csv` | The superseded-SitRep ledger (5 entries, unchanged this run) |
| `scripts/underreporting_cfr_deconv_2026-09-15.py` | The **vetted** delay-adjusted-CFR estimator, imported **unmodified** (read only); only its three date constants are overridden |
| `forecasts/underreporting/2026-11-10_full.csv`, `reasoning/2026-11-10_underreporting-full.md` | The prior round, used as a prior and scored in §3. (No `prior_forecasts/` mount exists this round; the in-repo prior rounds serve that role) |

### 1.2 Data-quality findings this run

**(a) The mirror reached the anchor. This is the strongest provenance position in the series.**
All four live indicators now run to **2026-11-14** (C 11 376 / D 5 568 / R 3 083 / I 1 681), three
days dark at `forecast_date`. The anchor row is therefore **mirror-carried**, not scrape-supplied,
for the first time since 2026-09-15: the frontier gap is **0 days** (1 last run, 2 before, 3
before that). There is **no SitRep-grid scrape row anywhere at or beyond the frontier** — the
newest scrape row in the metadata is 2026-10-23 — and the standing `insp_fallback` entry
(2026-11-14, SitRep **n.184**, `https://insp.cd/sitrep-n184-mve-bdbv-14-11-2026/`) carries an
**empty `values` dict**: the grid scrape supplied nothing at all, and the three columns it was
asked for are the long-dark suspected columns.

**(b) Fifth consecutive clean retrospective validation.** The 2026-11-10 run's anchor row
(2026-11-07) was scrape-supplied then; the mirror has since passed it and the repository now
carries **10 920 / 5 323 / 2 940 / 1 010 — identical in all four columns**. Every intervening day
(11-08 … 11-13) is mirror-carried too, and 2026-10-31 (10 467 / 5 103) is still unchanged. No value
anywhere in the series was revised.

**(c) The 314-death harmonisation episode has not repeated.** The 2026-10-30 cell still reads
**5058**, `github_parser_conflicts` still logs `mirror 5058 vs scrape 5372 -> github_retained`, and
5372 − 5058 = **314** — exactly the Ituri deaths ECDC says the 31 October situation report added by
harmonisation and then withdrew. **No new mirror-vs-scrape conflict of any kind has been recorded
since 2026-11-06.** That matters for §4.3: the administrative-volatility component of last week's
widening is partly released, while the *standing* caveat (ECDC still says DRC data are "under
continuous review and harmonisation") is not.

**(d) The isolation census roughly doubled, and is extremely volatile.** The in-repo
suspect-isolation census over the last week reads **966, 651, 981, 1676, 1538, 1055, 1681** against
a fortnight-long level near 1 000. Three of the last four readings are above 1 500. The funnel
ratio (census ÷ 7-day confirmation rate) jumps from 15.61 d at last week's anchor to **25.80 d**,
on confirmations that are flat (64.7 → 65.1/day). This is the one genuinely new in-repo signal this
week, and §4.4 explains why its **direction is not identifiable** from the repository.

**(e) 2026-11-02 carries no row at all** and is interpolated onto the daily grid by the vetted
loader, as are eight earlier dates (2026-05-15/16, 06-12, 06-26, 06-28, 07-16, 07-28, 07-29).

**(f) External rows match the repository exactly, including the anchor row itself, for a second
consecutive week.** ECDC's update of **2026-11-16** states DRC 11 376 confirmed cases, 5 568
deaths, 1 681 hospitalised in isolation and 3 083 recovered, "data up until 14 November" — **all
four of the anchor row's values, on the anchor date**, and this time against a *mirror-carried*
row. WHO AFRO sitrep **25** says "close to **390** confirmed cases were added" between its
2026-11-01 and 2026-11-07 data dates; the repository's own increment is **388**. epiforecasts'
stated denominator at its 2026-11-09 cut-off, **11 042**, is exactly the repository's 2026-11-09
row. **No external count enters any arithmetic** (evidence script §11).

**(g) The left-hand side of the funnel is still dark.** `national_cumulative_suspected_cases`
(270, 2026-08-04, **105 days**), `national_cumulative_suspected_deaths` (91, 2026-07-11, **129
days**), `national_suspected_cases_under_investigation` (13 393, 2026-08-04, **105 days**). The
"suspected cases never tested" signal therefore **cannot be assessed directly from the ledger**;
only the isolation census survives as a proxy, and this week it is behaving oddly (d).

### 1.3 What the ledger says about itself, at the anchor

| Indicator | Value (2026-11-14) | Prior run (anchor 2026-11-07) |
|---|---|---|
| anchor confirmed cases / deaths | **11 376 / 5 568** | 10 920 / 5 323 |
| crude CFR | 5568 / 11376 = **0.4895** | 0.4875 |
| outcome-resolved share (D+R)/C | (5568 + 3083)/11376 = **0.7605** | 0.7567 |
| deaths / resolved outcomes D/(D+R) | 5568 / 8651 = **0.6436** | 0.6442 |
| suspect-isolation census | **1 681** (966–1681 over 7 d) | 1 010 |
| funnel ratio (census ÷ 7-day confirmation rate) | **25.80 d** (10.31–25.80 d over the last week) | 15.61 d |
| 7-day rates | **65.1 cases/day, 35.0 deaths/day** | 64.7 / 31.4 |
| incremental CFR, last 7 / 14 / 21 / 28 d | **0.5373 / 0.5116 / 0.5149 / 0.5242** | 0.4857 / 0.5042 / 0.5201 / 0.5082 |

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

Unchanged from the 2026-11-10 run. A targeted search on **2026-11-17** again found **no new BDBV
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
| **X1** | **epiforecasts, "Estimating the current size of the 2026 DRC Bundibugyo virus outbreak"**, dev build — <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/summary>, <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/national>, <https://epiforecasts.io/BVDOutbreakSize/dev/limitations> (**all fetched 2026-11-17**) | **Re-read at a NEW (seventh) vintage: data cut-off 2026-11-09, pages updated 2026-11-16 — FIVE days behind this anchor, against three last run.** Verified: infections to date, reported and unreported, **30% 19 915–23 745, 60% 18 079–26 500, 90% 15 800–32 172**; **11 042** laboratory-confirmed cases by the cut-off; "roughly **1.4–2.9×** as many infections"; `p_drc_national` 30% **0.530–0.642**, 60% 0.473–0.713, 90% **0.384–0.840**; `death_ascertainment` 30% **0.879–0.916**, 60% 0.854–0.933, 90% **0.798–0.954**; `death_confirmation` 30% **0.356–0.443**, 90% 0.247–0.666; **structural CFR per infection 52.2% (90% CrI 41.1–63.4%)**, 30% 0.50–0.55; **delay-corrected confirmed-case CFR 47.4% (90% CrI 44.1–50.9%)** against a naive 48.8%. **Convergence:** joint fit worst R-hat **1.05**, lowest bulk ESS **34**, lowest tail ESS 71, **1 divergent transition** in 2000 draws, "passes the convergence checks with warnings"; across all 12 fits the worst R-hat is **1.11** (deaths DRC), lowest bulk ESS **23** (exports). Limitations (re-verified this run): "every estimate is a model-based extrapolation under strong assumptions, not a measurement"; nearly all quantities including "the case-fatality ratio … rest on weakly-informed priors, often from other outbreaks, and their posteriors largely track those priors"; "14 of 25 data streams stopped reporting before the cut-off and are carried frozen" |
| **X8** | **ECDC, public-health event 2026-EIP-00026, update dated 2026-11-16 (DRC data as of 15 November, case data up until 14 November)** — <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-11-16> (**fetched 2026-11-17**) | DRC 11 376 confirmed cases / 5 568 deaths; 1 681 hospitalised in isolation; 3 083 recovered — **all four are this run's anchor-row values**. **68 of 178 health zones** across **eight provinces**. Provincial split: Ituri 7 858 cases / 3 715 deaths (**69.1%** of cumulative cases, down from 69.7%), Nord-Kivu 2 860/1 590 (**+6.0%** on the week against a national +4.2%), Haut-Uélé 523/223, Tshopo 107/33, Bas-Uélé 13/4, Nord Ubangi 10/1, Sud-Kivu 3/1, Sud Ubangi 2/1. **"83.1% of identified case contacts were under follow-up in the affected provinces."** Judgement unchanged: given "gaps in epidemiological information and limited contact follow-up", "the outbreak in DRC is likely larger than currently reported" in both cases and affected areas; community transmission ongoing; clusters of community deaths including among healthcare workers; "Data reported by DRC on confirmed cases and deaths are under continuous review and harmonisation". **No count from it enters any arithmetic** |
| **X8b** | **ECDC updates of 2026-11-11, 2026-11-12 and 2026-11-13** — <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-11-11>, `/2026-11-12`, `/2026-11-13` (**all fetched 2026-11-17**) | **NEW this run — four further readings of the contact-follow-up indicator, which RETRACED:** 2026-11-11 **79.7%**, 2026-11-12 **85.5%**, 2026-11-13 **80.9%**, plus X8's 2026-11-16 **83.1%**. With the earlier five (10-30 87.2, 11-03 84.0, 11-05 83.9, 11-06 82.7, 11-09 69.8) the series is **no longer monotone non-increasing** and the 69.8% reading sits **5.68 sd** below the mean of the other eight (83.4%, sd 2.4 pp). These updates also carry the provincial splits used above |
| **X9c** | **WHO AFRO, Bundibugyo virus disease outbreak (DRC \| Kenya \| Nigeria), Weekly External Situation Report 25, data as of 2026-11-07** — listed on <https://www.afro.who.int/countries/democratic-republic-of-congo/publications> (**fetched 2026-11-17**) | **NEW this run.** "close to **390** confirmed cases were added" since sitrep 24 (data as of 2026-11-01); "the outbreak continues at a high, sustained level of transmission". The repository's own 2026-11-01 → 2026-11-07 increment is **388**. **The report PDF itself was not read** and the listing publishes **no** death-location split, contact-follow-up rate, SDB, alert-testing or swabbing indicator. Corroboration only, and of a **difference**, not a count |
| **X7** | WHO Disease Outbreak News **2026-DON622**, published 2026-10-23, DRC data as of 2026-10-20 — <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON622> (fetched 2026-10-27; **still the latest DON** — searches on 2026-11-17 found none after it, and no DON623/624/625 exists) | "Of the **482 deaths** reported since the 8 October update, **307 occurred in communities and 175 in treatment centres**" (307/482 = **0.6369**). Contact follow-up: "**30 130 contacts** … under follow-up across six provinces", "**24 017 were seen in the previous 24 hours**, a follow-up rate of **79.7%** against a required threshold of **95.0%**". "sustained, high-level transmission"; the high community-death share shows "challenges in **early case detection and timely access to appropriate care**"; a "concurrent humanitarian crisis" |
| **X4** | WHO DON **2026-DON619**, report date 2026-10-08 — <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON619> (fetched 2026-10-13) | "**264 of the 372 reported deaths occurred in communities** and 108 in treatment centres" (264/372 = **0.7097**). Contact follow-up 80.4%; "a persistent gap in the ability to monitor exposed people consistently throughout the 21-day follow-up period" |
| **X3** | WHO, "Second meeting of the IHR Emergency Committee …", 2026-08-28 — <https://www.who.int/news/item/28-08-2026-second-meeting-of-the-ihr-emergency-committee-on-the-epidemic-of-ebola-bundibugyo-virus-disease-in-the-democratic-republic-of-the-congo---meeting-report> (fetched 2026-10-06; a search on **2026-11-17** again found **no third EC meeting**, so this remains current at **twelve weeks** old) | "substantial under-ascertainment may be occurring, with the true number of infections potentially **three- to four-fold higher**"; "**Deaths are considered a more reliable indicator of epidemic growth, given higher relative ascertainment of fatal outcomes**"; "only approximately **20% of BVD cases being identified through the follow up of listed contacts**, and 40% … eventually linked to a chain of transmission"; "some affected areas remain **outside government control**" |
| **X5** | Kenya MoH / WHO AFRO — first imported BVD case confirmed 2026-10-06; third case found in quarantine 2026-10-16 (<https://www.afro.who.int/countries/kenya/news/who-supports-kenyas-ebola-response-third-case-found-early-quarantine>, fetched 2026-10-20); X7 reports nine Kenyan cases to 2026-10-20 and one imported case in Nigeria | **Qualitative only, n small.** The Kenyan index case became symptomatic in DRC, travelled by road and air, and was confirmed only after death abroad — one concrete instance of a symptomatic BDBV case leaving DRC without entering its confirmed column. Shades D5 leg A; moves nothing by itself |
| **X2** | WHO DON 2026-DON618, 2026-09-25 | "**83.4%** of identified contacts were successfully monitored … 26 980 of 32 342"; "**conflict, insecurity, displacement, and limited access to basic services**" |
| S1 | Kabasele D., Meyer E., Kabore I., et al., *MMWR* 2026;75:554–556, published 2026-09-10, **indicators as of 2026-08-21** — <https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm> (fetched 2026-09-29) | "**10.6 contacts identified per confirmed case (target ≥20)**"; new cases previously known as contacts **15%–20% (target >90%)**; alerts investigated within 24 h **83%**; "**Laboratory testing was performed for 72% of validated alerts (target >90%)**"; "**59%** of confirmed Ebola deaths are occurring **outside an ETU** (target = 0%)"; "**49%** of affected health zones had at least one **SDB team**". **Now twelve weeks old** |
| S2 | WHO DON 2026-DON602, 2026-05-16 | "a critical **four-week detection gap**"; "**a large number of community deaths** … potentially associated with unsafe burial practices"; 273 403 displaced persons in Ituri |
| S3 | WHO DON 2026-DON617, 2026-09-10 | "**85.3%** … 21 359 of 24 719 contacts seen"; restricted healthcare access in "mining communities, informal settlements and sites for internally displaced persons" |
| S4 | Fujiwara S., Nishiura H., *New Microbes New Infect* 2026;72:101811 | R₀ from suspected **and** confirmed **3.26** vs **8.90** from confirmed only; "the actual incidence is **substantially greater than reported count**"; RT-PCR capacity "as small as **40 testing per day**" by early June 2026 |
| S5 | Verheyden J.G.L., et al., medRxiv 2026.08.19.26360792 v2 | "**no zone-specific ascertainment data** with which to test this directly" |
| S6 | Mooring E.Q., et al., *MMWR* 2026;75(22):285–289 | "the true number of BVD deaths … is **unknown**. Some deaths from BVD **might not have been confirmed**" |
| S7 | *Cureus* editorial, July 2026 | "contact follow-up in Ituri province is only 21%". **Recorded as a conflict with the national figures, not used**; it widens rather than moves |

**Abstentions and non-use, recorded this run.**
(i) **No WHO DON has appeared after DON622** (searched 2026-11-17; DON623/624/625 do not exist) —
a **third** consecutive week, so **no new death-location split arrived**. The practical consequence
is in §4.3: the unmeasured tail of `s` grew from 636 to **881** confirmed deaths and the unmeasured
share of `s` from 35.0% to **37.9%**; DON622 is now **25 days** stale at the anchor.
(ii) **No third IHR Emergency Committee meeting**, and **no new MMWR** on this outbreak since S1.
(iii) **No new BDBV CFR study, serosurvey or capture–recapture analysis** of any kind.
(iv) WHO AFRO sitrep **25** was located only through the DRC publications listing; the PDF was not
read, and the listing publishes no surveillance-performance indicator. Its "close to 390" is used
only to corroborate a **difference** already computed from the repository.
(v) From X1 only the **ratio** enters the arithmetic. Its `p_drc_national`, `death_ascertainment`,
`death_confirmation`, structural CFR and delay-corrected CFR enter only as **controls**.
(vi) X7's "307 of 482", X4's "264 of 372" and S1's "59%" are **composition shares**; ECDC's
contact-follow-up readings are **percentages**; X3's "20%" is a **route share** — **no external
count enters any cumulative total**. §4.3 uses the repository's own confirmed-death column to
validate the DON denominators.
(vii) The preprints.org cascade preprint (202609.0256) and the Lancet ID Ituri stochastic-modelling
study remain **HTTP 403** and contribute nothing, as in every run since 2026-10-06.

### 1.7 Analysis scripts (this run)

| Script | Purpose |
|---|---|
| `reasoning/code/underreporting_evidence_2026-11-17.py` | Provenance audit; **independent derivation of `anchor_date` from the CSV text**; validation of every previous run's anchor; the M1 delay-adjusted CFR with the full delay / post-mortem / κ / free-delay-back-calculation battery; the M4 window decomposition; the M7 multi-stream test; the funnel ratio and the census-volatility diagnostic; the in-transit pool; the dark-indicator census; a monotonicity audit; §9 the DON death-location cross-walk and the death-weighted segment weights; §10 the 2026-10-30 harmonisation event (resolved, **not repeated**); §11 external row-level corroboration (ECDC, AFRO 25, X1); **§12 the nine-reading ECDC contact-follow-up series, the outlier test on 2026-11-09 and the robust level**. Imports `scripts/underreporting_cfr_deconv_2026-09-15.py` **unmodified** and overrides only its three date constants |
| `reasoning/code/underreporting_nowcast_2026-11-17.py` | 400 000-draw Monte Carlo (seed 20261117). Every judgement call is a named, documented constant in its PARAMETERS block. **Writes the CSV** and prints the leg-A arithmetic and the sensitivity grid reproduced in §5 |
| `reasoning/code/underreporting_attrib_2026-11-17.py` | Attribution: the identical combination under last run's parameters on last run's data, last run's parameters on **this** run's data, and this run's parameters on this run's data, plus seven one-at-a-time swaps and four counterfactuals (§6) |
| `reasoning/code/underreporting_selfcheck_2026-11-17.py` | **1038** automated validity / coherence / schema / precision / provenance checks on the output CSV — all pass (§8). It does not import the generator |

Run with `/usr/local/bin/python3.13` (numpy 2.5.3, scipy 1.18.1 — scipy was installed into the
interpreter this session; the vetted estimator needs it). No file outside
`forecasts/underreporting/`, `reasoning/code/` and this document was created or modified. No `git`
command was run.

---

## 2. Frame

* `forecast_date` = **2026-11-17**; information cutoff **2026-11-17T00:00Z**; nothing published
  after it is used.
* Country = **DRC** only. Other countries enter only through the spillover forecast. (The Kenyan
  and Nigerian cases X5 are used only as qualitative evidence about *DRC* case detection.)
* **`anchor_date` = 2026-11-14**: the latest date on or before the cutoff on which the DRC series
  reports either cumulative confirmed cases or deaths. On that date it reports both, and it is also
  the series end. `anchor` = **11 376 confirmed cases, 5 568 confirmed deaths**. Derived from the
  CSV text by the evidence script and re-derived independently by the self-check script.
* **Target.** Of all true BDBV cases (by symptom onset) and deaths (by date of death) in DRC up to
  2026-11-14, whether or not ever tested, the fraction **ever** reported as a confirmed case or
  confirmed death — *including reports that arrive after the anchor*. Cases and deaths still in
  transit through the funnel are **not** underreporting here; they belong to the late-reporting task.
* **"True cases"** means symptomatic BDBV disease meeting the case definition. Asymptomatic and
  paucisymptomatic infection is deliberately excluded (§4.7, uncertainty #10).

---

## 3. Evaluation of the 2026-11-10 forecast against what has since been reported

Ascertainment is never directly observed, so "evaluation" means: did the ledger's subsequent
evolution behave as that run's reasoning said it would, and were its stated premises confirmed?

| The 2026-11-10 run said | What the ledger / the literature now shows | Verdict |
|---|---|---|
| "the anchor is ONE scrape day past the frontier — the tightest gap in the series … the row is still not mirror-carried" (uncertainty #14) | The mirror advanced to **2026-11-14**, the anchor date itself. That row (2026-11-07) is now **mirror-carried with identical values in all four columns** (10 920 / 5 323 / 2 940 / 1 010), every day 11-08 … 11-13 is mirror-carried, and this run's anchor is mirror-carried with a **zero-day** frontier gap | **Premise confirmed a fifth time; the uncertainty has closed** |
| "the ECDC contact-follow-up series … five readings, monotone non-increasing, ratio 0.8005" → D5 leg A cut 0.750 → **0.735**; uncertainty #5: "its decisive step is a single reading … if that step is a data artefact, leg A should not have moved" | **The dip was an artefact.** Four further readings: 79.7 (11-11), 85.5 (11-12), 80.9 (11-13), 83.1 (11-16). The series is no longer monotone; 69.8% sits **5.68 sd** below the mean of the other eight (83.4%, sd 2.4 pp) | **FALSIFIED. The stated contingency fires** → leg A re-raised to **0.746** by the same formula on a robust level (§4.7) |
| "`known/true` lowered 0.842 → 0.838 … first one-sided week, four signals down and none up" | **Two of the four reversed.** Contact follow-up retraced (above); X1's `death_ascertainment` eased *up*, 0.874–0.914 → **0.879–0.916**. Two continue down: `death_confirmation` slipped a third time, 0.377–0.475 → **0.356–0.443**, and diffusion continues (Ituri 69.7% → **69.1%**) though at half last week's pace (Nord-Kivu +6.0% vs national +4.2%, against +12.8% vs +6.3%) | **Half-falsified** → `known/true` raised back **0.838 → 0.840**, i.e. half the move returned |
| "`P_OBS_LOGIT_SD` 0.190 → 0.185 … a genuine plateau, now visible from both sides" | Holds and improves: p_obs 0.4987 → **0.5003**; the joint MLE agrees to **four decimals** for a **fifth** run (κ̂ 0.5797); the expanding window spans **0.0016** across seven readings; the back-calculation span **narrowed**, 0.493–0.518 → **0.499–0.519** | **Confirmed** → a second cut, 0.185 → **0.180** |
| "the 7-day incremental CFR FELL to 0.4857, below the crude … the main counter-signal to the contact-follow-up story … it is weak" | The iCFR has **jumped back** to **0.5373**, the largest weekly value in the series, on deaths/day 31.4 → 35.0 against cases/day 64.7 → 65.1. But delay-adjusted p_obs moved only **+0.0016**, so again almost all of it is composition | **Reversed, and still weak — exactly as characterised** |
| "the funnel ratio deteriorated as a step … 15.3–15.8 d band" | It stepped again, and much further: the census ran 966, 651, 981, **1676**, 1538, 1055, **1681** and the ratio reached **25.80 d**. But the week's range is **2.58×**, so the series is now volatile rather than simply elevated | **Superseded by a larger and less interpretable move** (§4.4) |
| "`CONF_KNOWN_SD` widened 0.074 → 0.077 … (ii) the 314-death harmonisation" | The harmonisation episode has **not repeated**: no new mirror-vs-scrape conflict since 2026-11-06, eight clean mirror days through the anchor. But the unmeasured share of `s` rose again, 35.0% → **37.9%** | **One reason released, one reason grown** → net 0.077 → **0.078** |
| "D6 … the 9.9% break has partially retraced but not reversed"; weight held at 0.24 | The **seventh** vintage reads **1.9770×**, −4.5% on the sixth. Three consecutive downward readings is a **drift**, not noise: the model now sits 12% below its own four-vintage plateau. Its own interval narrowed (log-sd 0.2256 → 0.2162) while its vintage lag worsened 3 d → 5 d | **Partly falsified** → the non-X1 spread component raised 0.155 → 0.165, net log-sd ≈ held at 0.272; weight held |
| uncertainty #15: "one more downward D6 vintage would make the D2 build the lowest of the three, at which point ρ_d would need re-examination" | **It happened.** Inverting the identity now gives **0.822 via D4** and **0.746 via D6**, both *above* the D2 build's **0.716** | **Fired.** Recorded as this run's #1 uncertainty; the published ρ_d is now the **lowest** of the three and therefore on the conservative (death-pessimistic) side (§5) |

**What changed as a result.** (i) **D5 leg A is raised 0.735 → 0.746**, by the same named formula
driven by the **mean of the four post-dip readings** instead of one reading — a stated methodological
change. Its sd is **kept** at the widened 0.120. (ii) **`known/true` is raised 0.838 → 0.840**, half
of last week's cut. (iii) **`CONF_KNOWN_SD` 0.077 → 0.078** (unmeasured `s` up, harmonisation not
repeated). (iv) **`RHO_D_SHOCK_SD` cut 0.100 → 0.097** on a mirror-carried anchor. (v)
**`P_OBS_LOGIT_SD` cut 0.185 → 0.180**. (vi) **D6 re-read at 1.9770×** with log-sd 0.272; its
median rises to 0.551 because the multiplier fell. (vii) **D5 leg B sd 0.076 → 0.078** on the
census step. (viii) p_bench, `s`'s construction and centre, `q`, D4, the transit adjustment, all
five route weights and `RHO_C_SHOCK_SD` are **held**, with reasons in §4.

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

**Why it is not just reporting delay.** The naive crude CFR 5568/11376 = 0.4895 understates the
CFR among *resolved* cases because deaths among recent cases have not yet happened or been
reported. The M1 (Nishiura) estimator corrects exactly that: with the B1 hospitalisation→death pmf
(mean 4.2 d, sd 6.4 d), the known-outcome fraction is **u_T = 0.9784**, so

> p_obs = (D/C)/u_T = 0.4895 / 0.9784 = **0.5003**.

Delay is therefore *removed* before any ascertainment inference, which is what keeps this task
separate from the late-reporting task.

**Corroboration of p_obs.**

| Control | Value | Reading |
|---|---|---|
| Nishiura M1 at the anchor | **0.5003** | the applied value |
| Joint deaths+recoveries Poisson MLE (κ̂ = 0.5797) | **0.5003** | agrees to **four decimals**, a fifth consecutive run |
| Free-delay Poisson back-calculation, eight windows | θ ∈ **0.499 – 0.519**, identified in **5 of 8** | **brackets** the estimate; span **0.020** (0.025 last run) |
| Mirror-frontier control | **= the applied value** | the frontier *is* the anchor; the control collapses into the estimate |
| Same estimator at last run's anchor (2026-11-07) | **0.4987** | reproduces the 2026-11-10 publication exactly |
| Delay-pmf battery | 0.4954 (fast 2.5/4.0) – **0.5003** (central) – 0.5142 (slow 9.0/5.0); onset-basis 7.5/6.8 → 0.5098 | spread ±0.010 |
| Post-mortem-confirmation mixture, φ = 0.2 / 0.35 / 0.5 | 0.4983 / 0.4969 / 0.4954 | at most −0.005 |
| Expanding window, last seven readings | 0.4995 (11-06) → 0.4987 → 0.4988 → 0.5002 → 0.5003 → 0.4999 → **0.5003** | range **0.0016** |
| X1's independent delay-corrected confirmed-case CFR | **47.4% (90% CrI 44.1–50.9%)** | centre 2.6 pp **below**, interval covers |

`P_OBS_LOGIT_SD` cut **0.185 → 0.180**: the one provenance caveat this parameter carried — a
scrape-supplied anchor beyond the mirror frontier — has **closed**, and the back-calculation span
narrowed. Against that, the centre drifted up 0.0016 rather than standing still, and X1's
independent figure sits slightly further below. The narrowing wins.

**The benchmark.** p_bench ~ Beta(mean **0.370**, sd **0.082**) — the BDBV CFR that *complete*
ascertainment would show. The mean rests on **B3g**, the only ascertainment-adjusted BDBV CFR
(0.314 pre-intervention, 0.251 post, ~15% under-ascertainment), which pools the two primary BDBV
investigations at (39+34)/((116+62)/0.85) = **0.349** rather than their uncorrected 73/178 = 0.410;
it is held up from there by B3c's in-ETC 0.50 and B3f's +3.8 pp/day diagnostic-delay coefficient,
and kept near the case-weighted pool rather than the outbreak-level pools (B3d 0.328, B3e 0.34,
B3f 0.248). **Held for a seventh run**: no new BDBV CFR evidence of any kind exists.

**The identity (M2, generalised).** Russell's form assumes perfect death ascertainment; here

> **ρ_c = ρ_d · p_bench / p_obs**, with p_bench/p_obs = 0.370/0.5003 = **0.7396**.

At the drawn medians this route gives **D1 = 0.516** (50% 0.422–0.621; 90% 0.306–0.790).

### 4.2 D1b — the same identity per 4-week window (→ **cases**)

Applying one cumulative cCFR to 25 weeks assumes ascertainment was constant; B6 measured the
opposite. The identity is therefore applied per 4-week window and recombined as a **true-case-
weighted harmonic mean**, which is what "reported ÷ true" means for a cumulative total.

| window | ΔC | p_obs,w | ρ_c,w/ρ_d |
|---|---|---|---|
| 2026-05-31 … 06-27 | 992 | **0.3387** | **1.0000 (CLIPPED from 1.0926)** |
| 2026-06-28 … 07-25 | 1926 | 0.6215 | 0.5953 |
| 2026-07-26 … 08-22 | 2314 | 0.5189 | 0.7130 |
| 2026-08-23 … 09-19 | 2158 | 0.4818 | 0.7680 |
| 2026-09-20 … 10-17 | 1783 | 0.4746 | 0.7796 |
| 2026-10-18 … 11-14 | 1921 | 0.5249 | 0.7049 |

Harmonic recombination (clipped) = **0.7253**; unclipped it would be 0.7294; the cumulative form
(D1) is 0.7396. So D1b sits **1.9% below D1**.

**Uncertainty #14 stays open, but keeps shrinking.** Window 1's p_obs,w of 0.3387 is below
p_bench, so the identity would read that phase as *better* than complete ascertainment and the clip
caps it at ρ_c,w = ρ_d. In that phase the response was at its weakest (S2's "critical four-week
detection gap", S4's ~40 tests/day), so true ascertainment was almost certainly **much worse** than
ρ_d, and **D1b remains biased up by an amount the clip cannot remove**. The clip is *milder* again
(unclipped 1.0926, against 1.2235 last run and 1.3430 before) because the 28-day grid re-cut, so
the bias is smaller than it was, but its direction is unchanged. The remedy is *not* to shift
weight to D1, which applies no ascertainment-drift correction at all, so the D1/D1b pair keeps its
combined weight of 0.44 and the bias is carried as a stated uncertainty.

At the drawn medians, **D1b = 0.505** (50% 0.416–0.600; 90% 0.302–0.733).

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
| 2026-10-21 … 2026-11-14 | **881** | **0.6369** | **unmeasured** — carries DON622, the nearest |
| **total** | **5568** | **s = 0.6400** | (prior run 0.6402) |

Then with **q = 0.77** (S1's measured 72% of validated alerts laboratory-tested, shaded **up** by
0.05 because the target is *ever* confirmed and fatal alerts attract post-mortem swabbing, shaded
**down** from anything higher by S1's 49% SDB coverage and B13's 1.73× insecurity odds of an
unsuccessful burial; **held**, and now **twelve weeks** stale):

* a = 0.77 × 0.3600 / (0.6400 + 0.77 × 0.3600) = 0.27720 / 0.91720 = **0.3022**
* confirmed/known (mechanistic) = 0.3022 + 0.6978 × 0.77 = **0.8395**
* blended 0.75 / 0.25 with the mature-response analogue **0.878** = **0.8491**
* published centre = 0.8491 − 0.005 = **0.844** (unchanged for a fourth run)

**sd widened 0.077 → 0.078** — a small *net* of two opposing moves on the same leg:

1. *Widening.* The share of cumulative confirmed deaths in **unmeasured** segments rose again,
   32.2% → 35.0% → **37.9%** (2108 of 5568: the 1227-death interpolated gap plus a tail that grew
   636 → 881), because a **third** week passed with no WHO DON while the ledger added 245 deaths.
   DON622 is now **25 days** stale at the anchor, and `q` is unmeasured for twelve weeks. This is
   the component that mechanically widens every silent week.
2. *Narrowing.* The 314-death harmonisation episode that widened this leg last week has **not
   recurred**: the metadata records **no new death-column conflict at all** since 2026-11-06, the
   mirror has carried eight consecutive clean days through the anchor, and the death path
   5026 → 5058 → 5103 reads monotone. The administrative-volatility component is therefore partly
   released — though ECDC's standing statement that DRC data are "under continuous review and
   harmonisation" is a property of the ledger, not a resolved event, so it is not released fully.

Net **+0.001**. The centre is not moved: it is re-derived from this anchor's own weights and lands
on 0.844 again.

**Leg 2 — known/true, raised 0.838 → 0.840 (sd 0.084 held).** Deaths that never generate any alert
at all. Last week's cut rested on four signals; **two have reversed**:

* **Reversed.** ECDC's contact follow-up retraced from 69.8% to a four-reading level of **82.3%**
  (§4.7) — the dip that supplied one quarter of last week's rationale was an outlier.
* **Reversed (slightly).** X1's `death_ascertainment` eased up, 30% 0.874–0.914 → **0.879–0.916**
  (midpoint 0.894 → 0.8975). It still sits **above** 0.840, so this build remains the conservative
  one, and it is still **not** used as an input (X1's own convergence table and its "not a
  measurement" caveat).
* **Continues down.** X1's `death_confirmation` slipped for a **third** consecutive vintage,
  0.377–0.475 → **0.356–0.443**.
* **Continues, more slowly.** Ituri's share of cumulative confirmed cases fell again, 69.7% →
  **69.1%**; Nord-Kivu grew **+6.0%** against a national **+4.2%**, against +12.8% vs +6.3% a week
  ago — the divergence roughly halved. 68 of 178 health zones, eight provinces.

Held up structurally, as before, by X3's "Deaths are considered a more reliable indicator of
epidemic growth, given higher relative ascertainment of fatal outcomes", and by the fact that
~64–71% of *confirmed* deaths are community deaths — which proves community deaths reach and pass
through the system at scale rather than vanishing.

**The move is +0.002, exactly half of last week's −0.004, because two of the four signals
reversed.** It is deliberately *not* restored to 0.842: the two that still point down
(`death_confirmation`, and continuing geographic diffusion) are the two that bear most directly on
whether a death is ever *recognised* at all. There is still **no direct measurement** of this
quantity, which is why its sd stays the widest in the build.

**Structural shock `RHO_D_SHOCK_SD` cut 0.100 → 0.097** — the largest cut this parameter has taken,
on the strongest provenance week in the series: the mirror reached the anchor (frontier gap **0**),
no scrape row exists at or beyond it and the standing SitRep entry supplied nothing; a **fifth**
consecutive clean retrospective validation, with every previous anchor unchanged; ECDC publishing
all four anchor-row values on the anchor date for a **second** consecutive week, this time against
a mirror-carried row; AFRO sitrep 25's increment consistent with the ledger's own; X1's denominator
exactly the ledger's 2026-11-09 row; and **no new mirror-vs-scrape conflict since 2026-11-06**. The
widening considerations (continuous harmonisation, a third silent DON week, 37.9% of `s`
unmeasured) all land on the confirmed/known **boundary** and are carried there. What is left for
this shock is pure provenance, and provenance is now as good as this pipeline can make it.

**Result: ρ_d median 0.716** (50% 0.644–0.781; 90% 0.534–0.858) → factor **1.40** (90% 1.17–1.87).

### 4.4 D3 — funnel pressure, testing backlog, contact-tracing gaps, access (shape the shocks)

Not a route of its own; it sets the structural shocks and bounds D5.

* **Contact follow-up — the indicator that moved last week, and moved back this week.** Nine
  consecutive readings of the same ECDC indicator: **87.2 (10-30) → 84.0 → 83.9 → 82.7 → 69.8
  (11-09) → 79.7 → 85.5 → 80.9 → 83.1 (11-16)**. The 69.8% sits 5.68 sd below the mean of the other
  eight (83.4%, sd 2.4 pp); the robust current level is the mean of the four post-dip readings,
  **82.3%**, giving a ratio against the 87.2% baseline of **0.9438** (last run applied 0.8005). The
  separately defined WHO "seen in the previous 24 hours" series last read 79.7% (X7). X3 remains
  the bound on how much this can matter: only ~**20%** of cases are identified through follow-up of
  listed contacts. S1: 10.6 contacts per case against a target ≥20; 15–20% of new cases previously
  known as contacts against a target >90%.
* **Suspected cases never tested.** S1's 72% of validated alerts laboratory-tested (target >90%) is
  the only measurement, and it is twelve weeks old. The ledger's own suspected-case columns have
  been dark for 105–129 days, so **this signal cannot be re-measured from the repository** —
  recorded as a limitation, not estimated.
* **In-repo proxy — a large step, and an uninterpretable one.** The isolation census ÷ 7-day
  confirmation rate: 15.61 (11-07) → 14.76 → 10.31 → 15.40 → 25.73 → 23.87 → 16.86 → **25.80 d** at
  the anchor, on a census that ran 966, 651, 981, 1676, 1538, 1055, **1681** while confirmations
  stayed flat (64.7 → 65.1/day). Three of the last four readings are above 1 500 against a
  fortnight-long level near 1 000, so this is **more replicated** than last week's contact-follow-up
  dip was — but its **direction is not identifiable from the repository**: a bigger alert pool at
  constant throughput can mean *more true cases are entering the funnel* (leg A better) or *alerts
  are piling up unresolved* (leg B worse, and mostly as **delay**, which is the other task's
  object). The week's 2.58× internal range is itself a warning. Because the two readings push
  opposite ways and neither is measurable here, **both D5 means are held** and only leg B's sd is
  widened. Uncertainty #9.
* **Access and insecurity.** X2's "conflict, insecurity, displacement, and limited access"; X3's
  "some affected areas remain outside government control"; X7's "concurrent humanitarian crisis";
  S3's mining communities, informal settlements and IDP sites; S2's 273 403 displaced in Ituri.
  B13 quantifies the burial consequence: insecurity raises the odds of an unsuccessful burial
  **1.73×**. ECDC 2026-11-16 adds clusters of community deaths including among healthcare workers.
* **Count harmonization.** ECDC still says DRC data are "under continuous review and harmonisation",
  but the one concrete episode (+314 then −314 Ituri deaths) has **not repeated** in eleven days.
  Carried in `CONF_KNOWN_SD` and in both shocks.

### 4.5 The M7 test — is the ledger's movement real, or is ascertainment changing?

Nyenswah's test: if independent streams move together, the change is real; if they diverge,
ascertainment is moving. Two weeks before the anchor → at the anchor:

| stream | 2026-10-31 | 2026-11-14 | change |
|---|---|---|---|
| confirmed cases/day | 71.9 | 65.1 | **−9.3%** |
| confirmed deaths/day | 37.4 | 35.0 | **−6.5%** |
| recoveries/day (lagging) | 22.0 | 20.4 | **−7.1%** |
| isolation census | 980 | 1681 | **+71.5%** |

**All three flow streams fell together again**, by similar amounts, which reads as a genuine,
modest deceleration rather than an ascertainment artefact. The wrinkle is the census, which is both
enormous and volatile (§4.4).

The incremental CFR **jumped**: 0.4857 → **0.5373** over 7 days, now well *above* the crude 0.4895,
exactly reversing last week's counter-signal. Read naively that is evidence *for* a deteriorating
case ascertainment. But it is weak in the same way the opposite reading was weak last week: after
the delay correction the CFR is essentially flat (p_obs 0.4987 → 0.5003, +0.0016), so almost all of
the incremental move is a composition artefact. A signal that flipped sign in one week on a
delay-adjusted base that did not move is not information about ascertainment; it is noise. This is
the main reason `RHO_C_SHOCK_SD` is **not narrowed** despite an otherwise excellent week.

### 4.6 D4 — external analogue prior on the EVD case reporting rate (→ **cases**)

Beta(mean **0.608**, sd **0.133**), mean **held for a twelfth run**; weight **held at 0.17**.
Anchors: Gignoux capture–recapture 0.26 (0.34 on the union of lists); CDC/Meltzer 0.40; B6's Sierra
Leone districts 0.27–0.68 in Oct 2014 rising to ≥0.83 by Mar 2015; Scarpino 0.83; B12's DRC-specific
0.68–0.96; B9's 6% unrecognised symptomatic EVD; B3g's species-matched 0.85 (95% CrI 0.68–0.97) with
a serosurvey cross-check at 0.79. B6's "maturing response" premise — the main reason the mean sits
as high as 0.608 — is no *worse* met than last week now the contact-follow-up scare has retraced;
the census step is this outbreak's own evidence and belongs in D5. Drawn median **0.615**.

### 4.7 D5 and D6 — this outbreak's own funnel, and the external estimate of its ascertainment

**D5 — the measured surveillance funnel, two Gibbons legs. This is where last week's error is
corrected.**

*Leg A* = P(a true symptomatic case ever becomes a validated alert), **raised Beta(0.735, 0.120) →
Beta(0.746, 0.120)**. The arithmetic is the **same formula as last week**, with one stated
methodological change — the indicator level is now a **mean of four readings**, not one reading:

> `CONTACT_FU_NOW` = mean(0.797, 0.855, 0.809, 0.831) = **0.8230**
> ratio = 0.8230 / 0.8720 = **0.9438**
> multiplier = 1 − (1 − `EVER_RECOVERY`) × `F_CONTACT_ROUTE` × (1 − ratio)
> = 1 − (1 − 0.50) × 0.20 × (1 − 0.9438) = 1 − 0.5 × 0.20 × 0.0562 = **0.99438**
> leg A mean = 0.750 × 0.99438 = **0.746**

with `CONTACT_FU_PREV` = 0.872 (ECDC 2026-10-30, the reading the original 0.750 was set against),
`F_CONTACT_ROUTE` = 0.20 (X3: "only approximately 20% of BVD cases being identified through the
follow up of listed contacts" — degrading that route cannot degrade the other four-fifths), and
`EVER_RECOVERY` = 0.50, the judgement that half the loss is recovered because the target is *ever*
becoming a validated alert. For comparison: undamped (`EVER_RECOVERY` = 0) the mean would be
**0.742**; scaling the whole funnel by the ratio would give **0.708**; last week's single-reading
value was **0.735**; the pre-dip anchor is **0.750**.

Two things are worth saying plainly. First, **the damping is what limited the damage**: taking the
69.8% reading at face value last week would have put leg A at 0.600 and ρ_c at ~0.536, against the
0.735/0.552 actually published and the 0.746/0.560 now; the error that had to be unwound was 0.002
on ρ_c, not 0.017. Second, **the sd is kept at the widened 0.120 even though the mean is given
back**, because the episode established that this indicator is noisy — eight readings in an
82.3–87.2 band plus one at 69.8 — and a noisy indicator justifies a wide leg whichever way it
points.

Leg A remains bounded above because BDBV disease is severe enough that most symptomatic cases
eventually seek care, the in-repo alert pipeline is large and loaded (census 1 681 at the anchor;
3.37 pending investigations per confirmed case when last published), and B9 found unrecognised
symptomatic EVD equal to only 6% of an intensively followed cohort. It is held down by X3's ~20%
contact-derived detection, S1's 15–20% known-contact share, X5's Kenyan index case leaving DRC
undetected, and ECDC's standing judgement that the outbreak is "likely larger than currently
reported".

*Leg B* = P(ever confirmed | validated alert) ~ **Beta(0.78, 0.078)**, mean **held**, sd widened
from 0.076. Anchored on S1's 72% of validated alerts tested, shaded up for "ever" and down because
a test performed is not a result entering the national confirmed column and only 83% of alerts are
investigated within 24 h — now twelve weeks stale. The census/funnel step (§4.4) is large and
partly a *delay* signal, and its direction is not identifiable, so the mean is held and only the sd
widened.

Drawn median of the product **0.586** (was 0.577). **Weight held at 0.15.** The 0.01 D5 gained last
week was given for "a route that has just been re-measured", and the re-measurement turned out to
be an outlier — but the route now carries **nine** readings of that indicator plus a robust level,
which is strictly more information than the four it had last week. What the episode argues against
is reading a *single* reading, not holding the weight.

**D6 — the external model-based ascertainment estimate for this outbreak.** X1 at its seventh
vintage (cut-off **2026-11-09**, pages updated 2026-11-16). **Only the ratio is used.**

> M_median = midpoint of the 30% interval ÷ X1's own confirmed denominator
> = (19 915 + 23 745)/2 ÷ 11 042 = 21 830 / 11 042 = **1.9770×**
> M_90%low = 15 800 / 11 042 = **1.4309×**;  M_90%high = 32 172 / 11 042 = **2.9136×**
> lognormal log-median ln 1.9770 = 0.6816; log-sd from the tails (0.6816−0.3583)/1.645 = 0.1965 and
> (1.0694−0.6816)/1.645 = 0.2358 → X1's own implied **≈ 0.2162** (was 0.2256)

**Target alignment.** X1's ratio is (confirmed *by the cut-off*) / (infections *to date*); the
target here is (*ever* confirmed) / (true cases with *onset* by the anchor). Two corrections, both
raising the ratio: (i) cases already onset but not yet confirmed will still be confirmed — at the
anchor confirmation rate of 65.1/day the in-transit pool is 4.0% (7 d), 5.7% (10 d) or 8.0% (14 d)
of the confirmed total, essentially unchanged; (ii) X1's denominator includes people infected but
not yet symptomatic, ~2.5–3.5% at a ~7-day incubation. Combined (1+0.040…0.080)/(1−0.025…0.035) =
**1.067–1.119**, midpoint 1.093, applied as Normal(**1.09**, 0.05) truncated to [1.00, 1.20] —
**held**. Drawn median **D6 = 0.551** (was 0.526).

**log-sd 0.274 → 0.272, i.e. effectively held, as the net of two opposing moves.** The seven
vintages read 2.242 → 2.204 → 2.226 → 2.250 → 2.027 → 2.071 → **1.977**. A 9.9% break, a 2.2%
retrace and now a further **−4.5%** is a **drift**, not noise: the model sits 12% below its own
four-vintage plateau, and the sample log-sd of the vintage medians rose 0.0449 → **0.0538**. A
drifting central estimate is worse, for a quantity being read as stationary, than a noisy one. So
although X1's own implied log-sd narrowed (0.2256 → 0.2162) and would pull the total down, the
extra (non-X1) component is **raised 0.155 → 0.165** to carry the established drift, the
**five**-day stationarity assumption (three last run) and X1's "not a measurement" caveat:
√(0.2162² + 0.165²) = **0.272**. At 0.272 the implied 90% multiplier range is **1.26–3.09×**, which
still reaches X3's "three- to four-fold" at its upper edge. The EC statement is **not** given its
own route: it would double-count X1. **Weight held at 0.24** — a model whose lag worsened and whose
centre has drifted three vintages running earns neither a rise nor a cut.

**Weights: 0.27 D1 / 0.17 D1b / 0.17 D4 / 0.15 D5 / 0.24 D6** (all held).

Routes are combined on the **logit** scale, then a `RHO_C_SHOCK_SD = 0.177` logit-scale shock
(**held**; see §4.5 and the generator's comment block — the provenance of the *counts* improved
while the interpretability of the *signals* got worse, and a build that has just been shown to
over-read one dramatic reading should not respond with a tighter interval). Everything is capped at
`RHO_MAX = 0.97`.

---

## 5. Combination, cross-check and sensitivity

| route | weight | median ρ_c | 50% | 90% |
|---|---|---|---|---|
| D1 CFR-ratio | 0.27 | 0.516 | 0.422–0.621 | 0.306–0.790 |
| D1b window-decomposed | 0.17 | 0.505 | 0.416–0.600 | 0.302–0.733 |
| D4 external analogue | 0.17 | 0.615 | 0.517–0.706 | 0.378–0.817 |
| D5 surveillance funnel | 0.15 | 0.586 | 0.508–0.661 | 0.392–0.756 |
| D6 external model | 0.24 | 0.551 | 0.457–0.663 | 0.350–0.866 |
| **combined ρ_c** | | **0.560** | 0.497–0.625 | 0.413–0.737 |
| **ρ_d (D2 build)** | | **0.716** | 0.644–0.781 | 0.534–0.858 |

**Coherence.**

* realised ρ_d/ρ_c (median of the ratio) = **1.259**; the pure identity would require
  p_obs/p_bench = **1.352**. The combined estimate is therefore slightly *less* case-pessimistic
  than the CFR identity alone (the pure CFR route would give ρ_c = 0.529), because D4, D5 and now
  D6 all sit above it.
* The implied **effective complete-ascertainment CFR** is 0.5003 × 0.560/0.716 = **0.391**, against
  the p_bench prior mean 0.370 — inside the p_bench distribution, on its upper side.
* **Non-circular cross-checks on ρ_d** (invert the identity using a route that does *not* use ρ_d):
  via D4 → 0.608 × 0.5003/0.370 = **0.822**; via D6 → **0.746**; the D2 mechanistic build
  **0.716**. **The bracket predicted by last week's uncertainty #15 has closed**: both inversions
  now sit *above* the mechanistic build, which is therefore the lowest of the three. The published
  ρ_d is consequently on the **conservative** (death-pessimistic) side, and this is this run's #1
  uncertainty. It was not "corrected" by raising ρ_d, because the move that closed the bracket came
  entirely from D6's *case* multiplier falling: the inversion is a consistency statement under the
  CFR identity, not independent evidence about deaths. The direction of the implied bias is stated
  rather than engineered away.
* **Implied totals** (context only; the CSV reports rates and factors): true cases ≈ **20 320**
  (90% 15 440 – 27 550), ~8 940 never reported; true deaths ≈ **7 780** (90% 6 490 – 10 420),
  ~2 210 never reported; implied true crude CFR **0.383**.
* **External scale check.** X1's infection median at its 2026-11-09 cut-off is 21 830; this
  estimate's true-*case* median rescaled to the same date is **19 724** — lower, as it must be,
  because this task's denominator excludes asymptomatic and pre-symptomatic infection (B14/B15).

**Sensitivity (medians, from the generator's own grid).**

| lever | value → ρ_c |
|---|---|
| p_bench | 0.248→0.483 · 0.314→0.526 · 0.349→0.549 · **0.370→0.562** · 0.410→0.586 · 0.490→0.636 · 0.522→0.656 |
| p_obs | 0.460→0.578 · 0.4895→0.564 · 0.4954→0.561 · 0.4987 (last run)→0.559 · **0.5003→0.559** · 0.5098→0.554 · 0.5142→0.553 · 0.540→0.542 |
| D6 multiplier | 1.40→0.614 · 1.431→0.609 · 1.80→0.566 · **1.977→0.553** · 2.071 (last run)→0.547 · 2.25→0.537 · 2.914→0.510 · 3.50→0.493 · 4.00→0.482 |
| D4 mean | 0.50→0.539 · 0.55→0.547 · **0.608→0.557** · 0.70→0.574 · 0.79→0.594 · 0.85→0.611 |
| **D5 leg A mean** | 0.550→0.536 · 0.650→0.548 · 0.708 (indicator at face value)→0.554 · 0.735 (last run, on the outlier)→0.558 · **0.746→0.559** · 0.750 (pre-dip anchor)→0.559 · 0.800→0.565 |
| D6 weight | 0.00→0.553 · 0.12→0.558 · **0.24→0.559** · 0.35→0.560 · 0.50→0.559 |

| lever | value → ρ_d |
|---|---|
| s (out-of-centre share) | 0.59→0.726 · 0.6206→0.722 · **0.6400→0.719** · 0.669→0.716 · 0.70→0.711 · 0.75→0.705 |
| confirmed/known | 0.800→0.681 · 0.820→0.698 · 0.835→0.711 · **0.844→0.719** · 0.878→0.748 · 0.930→0.793 |
| known/true | 0.760→0.649 · 0.800→0.684 · 0.838 (last run)→0.716 · **0.840→0.718** · 0.880→0.752 · 0.8975 (X1's `death_ascertainment` 30% midpoint)→0.767 · 0.910→0.778 |

(The single-lever ρ_c/ρ_d values differ from the published medians by ≤0.003 because each lever is
re-drawn with the shock resampled; the published figures are the full joint draw.)

Three readings worth stating. First, **ρ_c is still far more sensitive to p_bench than to anything
measured**: the defensible span 0.248–0.522 moves ρ_c from 0.483 to 0.656. Second, **the
contact-follow-up lever is small in both directions** — the whole journey from last week's
single-reading 0.735 to this week's robust 0.746 is worth 0.001 on ρ_c, and even the face-value
0.708 would only reach 0.554; the lesson of the episode is about method, not magnitude. Third, the
D6 weight is almost **flat** (0.553–0.560 from weight 0 to 0.50), because D6's median now sits very
close to the combined median.

---

## 6. What changed versus the 2026-11-10 run — and an explicit attribution

| Quantity | 2026-11-10 | 2026-11-17 | Why |
|---|---|---|---|
| anchor_date / values | 2026-11-07, 10 920 / 5 323 (scrape, 1 d past the frontier) | **2026-11-14, 11 376 / 5 568 (MIRROR-carried, 0 d gap)** | Ledger; the mirror reached the anchor. The previous anchor is now mirror-carried and identical |
| p_obs | 0.4987 (logit sd 0.185) | **0.5003 (sd 0.180)** | Series. Seven-reading range 0.0016; joint MLE agrees to 4 dp at κ̂ 0.5797; back-calculation span narrowed 0.025 → 0.020; the frontier control collapsed into the estimate |
| p_bench | 0.370 (sd 0.082) | **0.370 (sd 0.082)** | Held. No new BDBV CFR evidence of any kind |
| `s` (out-of-centre share) | 0.6402 | **0.6400** | Same construction, this anchor's weights. No new DON for a third week |
| confirmed/known | 0.844 (sd 0.077) | **0.844 (sd 0.078)** | Centre re-derived unchanged; sd net +0.001 (unmeasured share 35.0% → 37.9%, against a harmonisation episode that did not repeat) |
| known/true | 0.838 (sd 0.084) | **0.840 (sd 0.084)** | Half of last week's cut returned: two of its four signals reversed |
| ρ_d shock | 0.100 | **0.097** | Zero frontier gap, a mirror-carried anchor, a fifth clean validation, a same-date four-column ECDC match, no new conflicts |
| **ρ_d** | 0.714, 90% 0.533–0.856, factor 1.40 | **0.716, 90% 0.534–0.858, factor 1.40** | Centre +0.002; the 90% width 0.322 → 0.324 |
| D4 | 0.608 (sd 0.133), weight 0.17 | **held** | Nothing external to this outbreak changed |
| D5 legs | A 0.735 (0.120), B 0.78 (0.076), weight 0.15 | **A 0.746 (0.120), B 0.78 (0.078), weight 0.15** | The contact-follow-up dip retraced (same formula, robust level); census/funnel step widens leg B |
| **D6** | 0.526 (M 2.0712, log-sd 0.274, transit 1.09) | **0.551 (M 1.9770, log-sd 0.272, transit 1.09)** | Seventh vintage −4.5%; X1's own interval narrowed but the drift is now established; lag 3 d → 5 d |
| Route weights | 0.27 / 0.17 / 0.17 / 0.15 / 0.24 | **unchanged** | No route earned a move |
| Case shock | 0.177 | **0.177** | Held. Count provenance improved; signal interpretability worsened |
| **ρ_c** | 0.552, 90% 0.407–0.723, factor 1.81 | **0.560, 90% 0.413–0.737, factor 1.79** | Mostly D6's new vintage, plus the leg-A correction |
| New sources | X1 6th vintage, ECDC 11-09 + the series, AFRO 24 | **X1 7th vintage + limitations re-read, ECDC 11-11/11-12/11-13/11-16, AFRO sitrep 25** | §1.6 |

**Attribution (`reasoning/code/underreporting_attrib_2026-11-17.py`, same algebra, same seed
throughout, so A/B/C are draw-comparable; A reproduces the 2026-11-10 median exactly and its bounds
to within one Monte-Carlo unit).**

| Run | ρ_c median [90%] | ρ_d median [90%] |
|---|---|---|
| **A** last run's parameters, last run's data (reproduces the 2026-11-10 publication) | 0.552 [0.407, 0.724] | 0.714 [0.534, 0.856] |
| **B** last run's parameters, **this** run's data | 0.551 [0.406, 0.722] | 0.714 [0.534, 0.856] |
| **C** this run's parameters, this run's data (**published**) | 0.560 [0.413, 0.737] | 0.716 [0.534, 0.858] |

**The data move is −0.0013 on ρ_c and +0.0000 on ρ_d — again effectively nil.** Seven days, 456
new confirmed cases and 245 new confirmed deaths moved the estimate by nothing measurable: p_obs
went 0.4987 → 0.5003 (which lowers ρ_c slightly) and the 28-day window grid re-cut (which raises it
slightly). The judgement move is **+0.0087** on ρ_c and **+0.0018** on ρ_d.

One-at-a-time swaps out of B:

| swap | ρ_c | ρ_d |
|---|---|---|
| D6 multiplier 2.0712/0.274 → 1.9770/0.272 | **0.558 (+0.007)** | 0.714 |
| D5 leg A 0.735 → 0.746 (the dip retraced) | 0.552 (+0.001) | 0.714 |
| known/true 0.838 → 0.840 | 0.551 | **0.716 (+0.002)** |
| conf_known sd 0.077 → 0.078 | 0.551 | 0.714, 90% [0.533, 0.857] |
| ρ_d shock 0.100 → 0.097 · p_obs sd 0.185 → 0.180 · D5 leg B sd 0.076 → 0.078 | 0.551 each | 0.714 each |

and the counterfactuals out of C: holding D6 at last week's 2.0712× gives ρ_c **0.553**; holding
leg A at last week's 0.735 gives **0.558**; putting leg A at the pre-dip 0.750 gives **0.560**;
holding known/true at 0.838 gives ρ_c 0.559 and ρ_d 0.714. 90% widths: ρ_c 0.316 → **0.324** and
ρ_d 0.322 → **0.324** — both widened, the case side because D6's higher median lifts the upper tail
more than the lower, the death side because `CONF_KNOWN_SD` grew.

**Four honest observations.** First, **I was wrong last week, in the way last week's document said
I might be.** The contact-follow-up cut was made on one reading; the reading was an outlier; the
move is reversed. The damping (`EVER_RECOVERY` = 0.50) is what kept the error to 0.002 on ρ_c
rather than 0.017, and it is held for that reason. The method has changed accordingly: this
indicator is now read as a **mean of the readings since the last structural break**, not as its
latest value. Second, **the ledger told us nothing again.** The entire +0.009 on ρ_c is judgement,
and **+0.007 of it is one external number** — X1's seventh vintage — which is the same concentration
risk flagged two runs ago. Third, **a second dramatic single-source reading arrived this week** (the
isolation census doubling) and it has deliberately *not* been allowed to move any mean, because its
direction is not identifiable; that is the lesson of the first one applied immediately. Fourth,
**the ρ_d cross-check bracket has closed** (§5): the mechanistic death build is now the lowest of
the three available reads, so if the CFR identity is right, death underreporting here is more
likely overstated than understated.

---

## 7. Main uncertainties

1. **NEW #1 — the ρ_d cross-check bracket has closed, and it closed on the side that matters.**
   Inverting the CFR identity gives **0.822 via D4** and **0.746 via D6** against the D2 build's
   **0.716**: both are now *above*. Last week's #15 predicted exactly this and said ρ_d "would need
   re-examination rather than a small nudge". The re-examination is this: the closure was caused by
   D6's *case* multiplier falling 4.5%, not by any death evidence, so it is a consistency statement
   under the identity rather than independent information, and raising ρ_d on it would import the
   case side's movement into the death side. The centre is therefore held at the mechanistic build
   and the **direction of the implied bias is stated: ρ_d is probably on the low side, i.e. death
   underreporting is more likely overstated than understated.** If an eighth X1 vintage drops
   further, or any direct death-ascertainment measurement appears, this must be revisited properly.
2. **p_bench remains the single most influential assumption.** Its supported range is 0.248 (B3f)
   to 0.50 (B3c in-ETC) — and to 0.522 if X1's structural CFR per infection is taken literally —
   moving ρ_c from **0.483** to **0.656**. B3g is the best available anchor (species-matched,
   explicitly ascertainment-adjusted) but it is one paper on one 130-case outbreak. X1's structural
   CFR per infection, 52.2% (90% CrI 41.1–63.4%), still implies essentially *no* CFR excess; if that
   were right, the CFR-ratio routes would be badly biased down and the true ρ_c would sit near
   0.64–0.66. It is not adopted because X1's own limitations page says its posteriors largely track
   weakly-informed priors, but it is the largest single risk to this estimate's direction.
3. **D6 is one model, it now has a demonstrated downward DRIFT, and it supplies +0.007 of this
   week's +0.009.** Seven vintages: 2.242 → 2.204 → 2.226 → 2.250 → 2.027 → 2.071 → 1.977. Three
   consecutive downward readings is no longer noise. Its weight is held at 0.24 and its log-sd at
   0.272, but a single external model moving the published figure more than everything else combined
   is a standing concentration risk.
4. **The isolation-census doubling is unexplained and its direction is unidentifiable.** 966 → 651
   → 981 → 1676 → 1538 → 1055 → 1681, with confirmations flat; the funnel ratio reached 25.80 d. It
   could mean better alert capture (leg A up), a growing unresolved backlog (leg B down, mostly as
   delay), or a definitional/reporting change. No mean was moved on it. If it persists at ~1 500+
   with confirmations still flat, next week it must be assigned a direction.
5. **The cumulative `s` now rests on two unmeasured segments covering 37.9% of all deaths** — 2108
   of 5568, up from 35.0% and 32.2%. S1's 0.59 is extrapolated back across 2606 deaths on a
   judgement about its wording, corrected only by a named +0.03 uplift, and the newest measured
   share is **25 days** stale. Over the whole defensible span (s = 0.59 to 0.75) ρ_d runs
   0.726 → 0.705, so the lever is real but bounded. **Every further week without a WHO DON widens
   this**, and three have now passed.
6. **`known/true` for deaths — the single largest unmeasured quantity in the whole build.** No
   source measures it. X1's `death_ascertainment` brackets it from above at four vintages. Its span
   0.760–0.910 moves ρ_d 0.649 → 0.778. This week's +0.002 is a direction, not a measurement.
7. **The contact-follow-up indicator is noisy, and I have now mis-read it once.** Nine readings:
   eight in an 82.3–87.2 band and one at 69.8. The new rule (mean of the readings since the last
   structural break) is itself a judgement with no external validation, and `EVER_RECOVERY` = 0.50
   still has no measurement behind it.
8. **The ledger is administratively volatile even if this week was quiet.** DRC published and
   withdrew 314 Ituri deaths (6.2% of the then-cumulative total) within days a fortnight ago; ECDC
   still says review and harmonisation are continuing. A future harmonisation could move the
   confirmed columns for reasons unrelated to ascertainment — in either direction.
9. **The funnel step cannot be separated into delay and never-confirmed**, and this week the
   separation matters more than ever because the step is so large. How much of a slower-clearing,
   larger alert pool ends in a confirmation that merely arrives late (the other task) and how much
   ends in no confirmation at all (this task) is not identifiable from the repository.
10. **Denominator mismatch.** X1's denominator is *infections*; this task's is *symptomatic cases*.
    B14 (~25% asymptomatic) and B15 (3.3% seropositive asymptomatic contacts) bracket the
    adjustment far too loosely for a point correction, so none is applied beyond the pre-symptomatic
    part of the transit adjustment.
11. **Surveillance-performance indicators are twelve weeks old** apart from contact follow-up. S1
    (2026-08-21) is still the only measurement of alert testing, SDB coverage, contacts per case and
    known-contact yield. `q` and D5's leg B rest on it, and neither DON622, nor ECDC, nor AFRO
    sitreps 24/25 republishes any of them.
12. **D1b's first window clips again (uncertainty #14).** Window 1's p_obs,w of 0.3387 forces
    ρ_c,w = ρ_d for the outbreak's least-ascertained phase. The clip lowers the route by only 0.5%
    now (1.1% last run), but the residual bias is **upward** and unquantified. It is carried, not
    corrected.
13. **No capture–recapture, no serosurvey, no line list** exists for this outbreak (S5 states this
    explicitly). Every number here is an indirect inference.
14. **The epidemic is still spreading geographically** — 68 of 178 health zones, eight provinces,
    Ituri's share of cumulative cases falling 71.2% → 69.7% → 69.1% — so a *cumulative-to-date*
    ascertainment estimate is being read across a system whose composition is changing. New
    provinces are likely to be ascertained worse than Ituri, biasing the cumulative estimate up.
15. **`q` = 0.77 is a shaded judgement, not a measurement**, and it is the dominant contributor to
    leg 1's spread.
16. **Signals the permitted evidence does not let me assess at all this run:** suspected cases never
    tested (the ledger's suspected columns are 105–129 days dark, and no external source republishes
    alert-testing); zone-level ascertainment heterogeneity (S5: "no zone-specific ascertainment
    data"); abscondment rates from treatment centres (no source publishes them for this outbreak);
    and the current share of community deaths actually swabbed (S1's 49% SDB coverage is the last
    measurement, twelve weeks old).

*(Last run's uncertainty #14, "the anchor is scrape-supplied", has CLOSED: the anchor is
mirror-carried with a zero-day frontier gap.)*

---

## 8. Self-check

`reasoning/code/underreporting_selfcheck_2026-11-17.py` — **1038 checks run, 0 failed.** It does not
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
  2026-11-10 file's header, no `horizon` or `days_from_anchor` column, no duplicate
  (metric, quantity) pair, rates to 3 dp and the factor to 2 dp **as printed**. ✔
* `forecast_date` = 2026-11-17, `country` = DRC, `anchor_date` = 2026-11-14 on every row, matching
  the **independently re-derived** anchor (11 376 / 5 568). ✔
* **Case/death difference justified:** ρ_c median 0.560 < ρ_d median 0.716, and the case factor
  1.79 > the death factor 1.40. Deaths are better ascertained because (a) death is the severe end
  of the spectrum that the CFR excess itself measures (M6), (b) ~64–71% of confirmed deaths are
  already community deaths, proving community deaths pass through the system at scale, and (c) X3
  states deaths are "a more reliable indicator … given higher relative ascertainment of fatal
  outcomes". This week's common signal — the contact-follow-up retracement — was applied **more
  than six times harder to cases than to deaths** (+1.50% relative on leg A, 0.735 → 0.746, against
  +0.24% relative on known/true, 0.838 → 0.840), the mirror image of last week's asymmetry and for the same stated reason: a death
  generates an alert far more readily than a mild case does, so the same surveillance movement must
  bite less on the death side in either direction. The case interval is **relatively** wider
  (1.79× vs 1.61×) because the case side rests on five routes with an unmeasured benchmark, a model
  whose multiplier has now drifted three vintages, a clipped window and a surveillance indicator
  that has just been shown to be noisy; the death side rests on one mechanistic build with three
  measured composition shares. The absolute widths are equal to three decimals (0.324 each), because
  the death side's dominant leg (`known/true`) is wholly unmeasured and its confirmed/known sd
  widened again. ✔
* **Every current-outbreak figure traces to an in-repo file** — `DRC_numerical_data_daily.csv` and
  its metadata, read by the evidence script and re-read independently by the self-check. **Every
  web input is cited** with a URL and a fetch date in §1.4–§1.6, and the only external *numbers*
  entering arithmetic are: three death-location **shares** (0.59, 264/372, 307/482), five contact-
  follow-up **percentages** (0.872 baseline; 0.797/0.855/0.809/0.831 post-dip), one case-detection
  **route share** (X3's 0.20), one infection **ratio** and its quantiles (X1), and the literature
  benchmarks behind p_bench, q, the analogue 0.878 and D4. **No external count enters any total.** ✔
* **Provenance:** the anchor row is mirror-carried with the frontier equal to the anchor, the
  standing SitRep n.184 entry supplied no values and no scrape row sits at or beyond the frontier;
  the previous run's anchor row (2026-11-07) is unchanged in all three cumulative columns and so is
  2026-10-31; all three cumulative series are monotone; the 2026-10-30 cell still reads 5058 with
  the rejected-minus-carried difference re-derived as exactly 314 and **no new conflict since
  2026-11-06**; the DON cross-walk, the full `s` → confirmed/known chain, the D6 multiplier and the
  D5 leg-A lever (including the outlier z-score) are each re-derived from source without importing
  the generator; ECDC's 2026-11-16 figures are checked against the anchor row in all four columns;
  the 2026-11-10 CSV is present and unaltered. ✔
* **Scope:** this is a present-state nowcast of the share of cases/deaths **never** reported,
  keyed to `anchor_date`. It is distinct from reporting delay (the late-reporting task) and is not
  a four-week forecast of counts, regime or spillover. ✔
