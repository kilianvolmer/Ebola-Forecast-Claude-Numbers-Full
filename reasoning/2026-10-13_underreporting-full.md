# Underreporting (ascertainment) nowcast — 2026 Bundibugyo Ebola outbreak, DR Congo

**forecast_date:** 2026-10-13  **Information cutoff:** 2026-10-13T01:00Z
**Output CSV:** `forecasts/underreporting/2026-10-13_full.csv` — **6 rows** = 1 country × 2 metrics × 3 quantities
**Prior run (used as a prior, explicitly revised, not copied):** `reasoning/2026-10-06_underreporting-full.md` / `forecasts/underreporting/2026-10-06_full.csv`
**`prior_forecasts/` is not mounted in this session** (`ls prior_forecasts` → no such directory), so the previous forecast was read from the repository itself; §3 scores it.

This is a **present-state nowcast of the permanent undercount** — the share of true cases and
deaths that is **never** reported as confirmed — keyed to `anchor_date`. It is **not** the
late-reporting / backfill estimate (reports that will arrive later; that is the separate
late-reporting task), and **not** a +1..+4-week forecast of counts, regime or spillover.
There are no horizon columns.

**Headline.** DRC, anchored 2026-10-10 at **8978 confirmed cases / 4336 confirmed deaths**:
case reporting rate **0.545** (90% 0.402–0.707), underreporting factor **1.83** (90% 1.41–2.49);
death reporting rate **0.709** (90% 0.531–0.850), underreporting factor **1.41** (90% 1.18–1.88).

---

## 1. Sources

### 1.1 In-repository — the only source of current-outbreak case and death figures

| File | What is used |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC national daily cumulative **confirmed cases / confirmed deaths / recovered / suspected cases / suspected deaths / suspected-in-isolation / suspected-under-investigation**, 2026-05-14 → **2026-10-10** |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance. Three layers: (i) the `INRB-UMIE/BDBV2026-Data` GitHub per-indicator CSVs mirroring the INSP RDC daily SitReps — **authoritative**, and this run stopping at **2026-10-06** for cases (8728), deaths (4205), recovered (2269) and isolation (1066); (ii) `insp_gap_fallbacks` SitRep-grid scrapes — **20 entries, the latest 2026-10-10**, with **four of them after the mirror frontier** (10-07, 10-08, 10-09, 10-10); (iii) `insp_parser_preferred_overrides` on 2026-08-08 and 2026-08-25. The standing `insp_fallback` entry (2026-10-10, SitRep n°149) supplied the anchor row |
| `data/processed/outdated_INSP_reports.csv` | Superseded-SitRep ledger, **5 entries, unchanged since the last run** (the newest is still the 2026-10-01 n°140 → n°141 replacement, which affects a pre-anchor row that is mirror-carried) |
| `data/processed/README_bdbv2026_mobility_data.md` | Context only for the access/mobility channel (7 DRC health zones with a Uganda point of entry, 4 357 mean daily passengers; a 44 × 44 IOM DTM displacement history for Ituri/Nord-Kivu). Contains no case or death figure and enters no arithmetic |

**No current-outbreak case or death count in this document comes from the web.** Web sources
supply (a) methods, (b) historical benchmarks, (c) this outbreak's **surveillance-performance
indicators and qualitative response context**, and (d) **existing external ascertainment
estimates**, which the task explicitly permits. Each is cited below with a URL and the date it
was fetched (**all web sources fetched 2026-10-13** unless the row says otherwise).

### 1.2 Data-quality findings this run — the anchor is scrape-supplied again, but externally corroborated

**(a) The mirror frontier is 2026-10-06; the anchor is 2026-10-10.** The authoritative GitHub
mirror stops at **2026-10-06** (C 8728, D 4205, R 2269, I 1066) for all four live indicators.
The four rows after it are SitRep-grid scrapes. So the anchor row is **scrape-provisional** —
the provenance caveat the 2026-10-06 run was able to retire has re-opened.

**(b) Two of those four scrapes returned garbage in the case and death columns, and the ingest
pipeline rejected it.** `insp_gap_fallbacks` records, for **2026-10-07** and **2026-10-08**,
`national_cumulative_confirmed_cases = "4"` and `national_cumulative_confirmed_deaths = "2"` —
the same parser artefact the mirror overrode on 2026-10-01, 10-04, 10-05 and 10-06
(`github_parser_conflicts`, each resolved `github_retained`). With no mirror value to override
them, those two cells were **dropped**, which is why the combined CSV carries blanks for cases
and deaths on 10-07 and 10-08 while still carrying recovered (2292 / 2320) and isolation
(980 / 950). On **2026-10-09** and **2026-10-10** the same scraper returned plausible, monotone
values (8914/4315 and 8978/4336) and they were accepted. Verified by
`reasoning/code/underreporting_evidence_2026-10-13.py` §1.

**(c) Three independent checks de-risk the scrape-supplied anchor.**

1. **Internal consistency.** Over 2026-10-06 → 2026-10-10 the accepted rows imply **62.5 cases/day
   and 32.8 deaths/day**, against a **mirror-carried** 14-day mean to 2026-10-06 of **64.9** and
   **30.4** — ratios of **0.96×** and **1.08×**. No step, no implausible jump; all three cumulative
   series remain monotone non-decreasing.
2. **The CFR routes barely use them.** Re-running the delay-adjusted-CFR estimator stopped at the
   **mirror frontier** (using no scrape row at all) gives **p_obs = 0.4962** against the anchor's
   **0.4966** — a difference of **0.0004**. Whatever the four scrape rows are worth, D1 and D1b do
   not depend on them.
3. **External corroboration of the anchor value.** X1 (below), an independent consumer of the same
   national ledger with a data cut-off of exactly **2026-10-10**, states "**8978** laboratory-confirmed
   cases by the cut-off" — identical to the repository's scrape-derived anchor. **This is recorded
   as corroboration of provenance, not as an input**: the anchor value in this document is read
   from `data/processed/DRC_numerical_data_daily.csv`.

**(d) The previous run's anchor row is confirmed unrevised in all four columns.** At 2026-10-02
the repository still carries `C = 8442, D = 4080, R = 2213, I = 846`, exactly as published.

### 1.3 What the ledger says about itself, at the anchor

| Indicator | Value | Prior run (anchor 2026-10-02) |
|---|---|---|
| anchor confirmed cases / deaths | **8978 / 4336** (2026-10-10) | 8442 / 4080 |
| crude CFR | 4336 / 8978 = **0.4830** | 0.4833 |
| outcome-resolved share (D+R)/C | (4336 + 2356)/8978 = **0.7454** | 0.7454 (**flat**, after the largest weekly gain of the outbreak) |
| deaths / resolved outcomes D/(D+R) | 4336 / 6692 = **0.6479** | 0.6483 |
| suspect-isolation census | **945** (2026-10-10); series high **1066** on 2026-10-06 | 846 |
| funnel ratio (census ÷ 7-day confirmation rate) | **14.52 d** (14.81 d on 10-06) | 13.07 d |
| 7-day confirmation rate | **65.1 cases/day**, **31.7 deaths/day** | 64.7 / 32.6 |
| `national_cumulative_suspected_cases` | 270 (2026-08-04) | dark **70 days** |
| `national_cumulative_suspected_deaths` | 91 (2026-07-11) | dark **94 days** |
| `national_suspected_cases_under_investigation` | 13 393 (2026-08-04) | dark **70 days**; 13 393/3973 = **3.37** pending investigations per confirmed case at that date |

### 1.4 Method sources (web — methods only)

| # | Source | Used for |
|---|---|---|
| M1 | Nishiura H., Klinkenberg D., Roberts M., Heesterbeek J.A.P. 2009, *PLoS ONE* 4(8):e6852, delay-adjusted CFR in the Epiverse-TRACE `cfr` form — <https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html> | `u_t = Σ_i Σ_j c_{i−j} f_j / Σ_i c_i`; cCFR = (D_t/C_t)/u_t |
| M2 | Russell T.W., Golding N., Hellewell J., et al. 2020, *BMC Medicine* 18:332 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC7577796/> | "the ratio of this baseline CFR to our estimate of the dCFR for a given country can be used to derive a crude estimate of the proportion of symptomatic cases that go unreported". Their form fixes ρ_d = 1; generalised here to **ρ_c = ρ_d · p_bench / p_obs** |
| M4 | The M2 identity per 4-week window, recombined | ρ_c,w = clip(ρ_d·p_bench/p_obs,w ≤ 1); ρ_c = Σ_w ΔC_w / Σ_w (ΔC_w/ρ_c,w) — the true-case-weighted (harmonic) mean, which is what "reported ÷ true" means for a cumulative total |
| M5 | Gibbons C.L., Mangen M.-J.J., Plass D., Havelaar A.H., et al. 2014, *BMC Public Health* 14:147 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC4015559/> | The surveillance pyramid: **under-ascertainment** (never reaches care) × **underreporting** (reaches care, never recorded); and "MF = 100/(percentage reported or ascertained or estimated)", which is literally the CSV's `underreporting_factor` |
| M6 | Lipsitch M., Donnelly C.A., Fraser C., et al. 2015, *PLOS NTD* 9(7):e0003846 — <https://journals.plos.org/plosntds/article?id=10.1371%2Fjournal.pntd.0003846> | "**The CFR will typically be higher among detected cases than among the entire population of cases**" — why the CFR excess measures missing mild cases |
| M7 | Nyenswah T.G., et al., *MMWR* 2014;63(46):1072–6 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC5779509/> | The **multi-stream test** of whether an observed change is real or an ascertainment artefact. Implemented in §4.5 |
| M3 | Jarvis C.I., et al. 2022, *PLOS Comput Biol* 18(5):e1008800 | Cited as a method that **cannot** be applied: it needs case-investigation records naming infectors, which the repository does not hold |
| B1 | WHO Ebola Response Team, *NEJM* 2014;371:1481–95 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC4235004/> | Delay pmfs: onset→hospitalisation 5.0 ± 4.7 d; hospitalisation→**death 4.2 ± 6.4 d**; hospitalisation→**discharge 11.8 ± 6.1 d** |

### 1.5 Benchmark sources (web — historical outbreaks and CFR/serosurvey benchmarks)

Unchanged from the 2026-10-06 run; no new BDBV CFR evidence appeared this week. Reproduced in
full because every one of them is load-bearing somewhere below.

| # | Source | Verified content |
|---|---|---|
| B3g | de Padua B., Akhmetzhanov A.R., "Estimated Transmissibility and Case Fatality Rate of Bundibugyo Virus, Uganda, 2007", *Emerg Infect Dis* 2026;**32(10)** — <https://wwwnc.cdc.gov/eid/article/32/10/26-1175_article> (fetched 2026-09-29) | The only **ascertainment-adjusted** BDBV CFR: **31.4% (95% CrI 21.8–42.8)** pre-intervention, **25.1% (16.3–34.6)** post; ~**15%** of cases under-ascertained; a **serosurvey cross-check implying 21.0%** of symptomatic infections were unascertained (reporting rate 0.79); R_t 1.55 → 0.50 |
| B3a | Wamala J.F. et al., *Emerg Infect Dis* 2010;16(7) — <https://wwwnc.cdc.gov/eid/article/16/7/09-1525_article> | Uganda 2007 BDBV: **39 of 116 confirmed-and-probable died (CFR 34%)** |
| B3b | MacNeil A. et al., *Emerg Infect Dis* 2010;16(12) — <https://wwwnc.cdc.gov/eid/article/16/12/10-0627_article> | "Of the 43 cases confirmed from acute-phase samples, **17 deaths occurred, for a proportion of 40%**" |
| B3c | Kratz T. et al., *PLOS One* 2015 (2012 Isiro, DRC BDBV) — <https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0129333> | "36 confirmed, 21 probable and 5 suspect cases, including **34 fatalities (CFR 54,8%)**"; community-case CFR 55.9%, **93.8% for probable**; "**CFR of ETC cases (all confirmed) was 50.0%**" |
| B3d | Izudi J., Bajunirwe F., *J Infect Public Health* 2024;17(1):25–34 | Species-specific pooled CFR, 42 outbreaks: **Bundibugyo 32.8% (25.8–40.2)**; Zaire 66.6%; Sudan 48.5% |
| B3e | Nyakarahuka L. et al., *BMC Infect Dis* 2016;16:708 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC5124280/> | "*Bundibugyo ebolavirus* was the least severe" at **34%** |
| B3f | Paasi G., Okware S., Olupot-Olupot P. 2025, *J Epidemiol Glob Health* 15(1):130 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12605935/> | Pooled Uganda CFR **45.4%**; by species **Bundibugyo 24.8%**; each day from first case report to specimen collection raises CFR, β = 0.142 ≈ **+3.8 pp/day** |
| B2 | CEPI, *Bundibugyo Virus — What it is and what it is not* — <https://cepi.net/bundibugyo-virus-what-it-and-what-it-not> | "case fatality rates of **between 30 percent and 50 percent**" |
| B4 | WHO, 2018–2020 North Kivu–Ituri final tally — <https://www.who.int/emergencies/situations/Ebola-2019-drc-> | "3481 cases (3323 confirmed, 158 probable) … 2299 people died" → confirmed share of known deaths ≥ (2299−158)/2299 = **0.931**, a strict lower bound by B5 |
| B5 | Medley A.M., et al., *MMWR* 2020;69:14–19 — <https://www.cdc.gov/mmwr/volumes/69/wr/mm6901a4.htm> | DRC's *probable* class includes "Suspected case in a person who is **dead** and has an epidemiologic link to Ebola" — unswabbed community deaths are excluded from the confirmed column **by construction** |
| B6 | Dalziel B.D., Lau M.S.Y., Tiffany A., et al., *PLoS NTD* 2018;12(1):e0006161 — <https://journals.plos.org/plosntds/article?id=10.1371%2Fjournal.pntd.0006161> | District reporting rates **0.27–0.68** in Oct 2014, rising to "at or above" **0.83** in all districts by 30 Mar 2015 |
| B8b | Polonsky J. et al., *Emerg Infect Dis* 2021;27(12) — <https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article> | DRC 2018–2020 unilist capture–recapture: contact tracing found **99%** of case-patients with any contacts but only **48%** of case-patients whose contacts became infected |
| B9 | Gayedyu-Dennis D. et al. (PREVAIL), *J Infect Dis* 2022 | Unrecognised symptomatic EVD equal to **6%** of a followed household-contact cohort |
| B10 | WHO DON 2019-05-16 | "approximately two thirds (68%)" of listed DRC EVD deaths occurred outside ETCs |
| B12 | Worden L. et al., *PLOS NTD* 2019;13(8):e0007512 | DRC-specific: reported proportion of all known cases "from a low of **68%** to a high of **96%**" |
| B13 | Warsame A. et al., *BMC Medicine* 2023;21:484 (Red Cross SDB, eastern DRC 2018-19) | Oral-swab collection **93.6%** complete for community deaths; only 61% of SDBs fully successful; insecurity raises the odds of an unsuccessful burial **1.73× (1.47–2.03)** |
| B14 | Dean N.E., Halloran M.E., Yang Y., Longini I.M., *Clin Infect Dis* 2016 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC4845791/> | Roughly **one quarter of Ebola infections are asymptomatic** |
| B15 | Bower H., Glynn J.R., *Scientific Data* 2017 — <https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5283061/> | **Seroprevalence in contacts with no reported symptoms 3.3% (95% CI 2.4–4.4)** |

B14/B15 serve one narrow purpose: to bound how far an external estimate whose denominator is
*infections* can be read as an estimate of this task's denominator, *symptomatic cases* (§4.7).
They bracket the asymptomatic share between ~3% and ~25% and are too heterogeneous to support a
point adjustment, which is why §4.7 applies none and carries the mismatch as uncertainty.

### 1.6 This outbreak's surveillance indicators, external ascertainment estimates and context (web)

These are **not case or death counts**, with the exception noted at the end of this section.

| # | Source | Verified content used |
|---|---|---|
| **X1** | **epiforecasts, "Estimating the current size of the 2026 DRC Bundibugyo virus outbreak"**, dev build, **data cut-off 2026-10-10 — exactly this run's `anchor_date`** — <https://epiforecasts.io/BVDOutbreakSize/dev/>, <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/national>, <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/summary>, <https://epiforecasts.io/BVDOutbreakSize/dev/limitations> (all fetched 2026-10-13) | **Updated this run, and now contemporaneous with the anchor.** A real-time joint Bayesian renewal model fitted to *this* ledger. Verified: "**30% 18051–21533, 60% 16340–24183, 90% 14026–29234 infections to date, reported and unreported**"; "**8978 laboratory-confirmed cases by the cut-off**"; "**roughly 1.6–3.3× as many infections**"; `p_drc` **30% 0.507–0.619, 60% 0.452–0.687, 90% 0.365–0.823**; `death_confirmation` **30% 0.413–0.51, 60% 0.364–0.58, 90% 0.293–0.707**; case-fatality ratio **30% 0.47–0.52, 60% 0.43–0.55, 90% 0.39–0.6**. Limitations page, re-verified verbatim: "**Provincial testing enters the prior, not the likelihood**, so the deaths do most of the work in separating a province's incidence from its case-finding"; most quantities including the CFR rest on weakly-informed priors and "**their posteriors largely track those priors**"; "**every estimate is a model-based extrapolation under strong assumptions, not a measurement**" |
| **X4** | **WHO Disease Outbreak News 2026-DON619**, report date **2026-10-08** — <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON619> (fetched 2026-10-13) | **NEW and the most consequential of the run for deaths.** "Since the last Disease Outbreak News, **264 of the 372 reported deaths occurred in communities and 108 in treatment centres**" (264/372 = **0.710**; the Description section reports **379 confirmed deaths** over the same interval, an unexplained 7-unit gap). Contact follow-up: **87.6% on 16 September**, **74.7% by 25 September**, **82.0% on 27 September**, and "**80.4% in the latest reporting period, with 23 741 of 29 535 contacts reached as of 4 October**", against an **85% target**; "a persistent gap in the ability to monitor exposed people consistently throughout the **21-day follow-up period**"; "Contact follow-up remains a major operational pressure and has fluctuated below the response target in recent weeks". "Confirmed cases have now been identified in **64 health zones across seven provinces**". High mortality and deaths outside treatment centres "continues to point to **delays in identifying illness and reaching appropriate care**". Risk: **very high** in DRC, **high** for bordering countries, **low** elsewhere |
| **X5** | Kenya Ministry of Health / WHO, first imported BVD case confirmed **2026-10-06** — <https://www.kenyanews.go.ke/who-supports-kenyas-response-to-first-imported-bundibugyo-virus-case/>, <https://citizen.digital/article/duale-kenya-haso-ebola-outbreak-case-was-imported-n391579> (fetched 2026-10-13) | **NEW, qualitative only, n = 1.** A man who had lived in DRC for ~7 years became symptomatic in DRC, travelled by road via **Beni** to **Kampala** (1–2 October) and flew to **Nairobi** (3 October), and was confirmed only **after death abroad** (died 5 October). Sources differ on the route. Used only as a single, concrete illustration that a symptomatic BDBV case can move across DRC without entering its confirmed column; it widens and shades D5's leg A, it does not drive it. **No count from this source enters any arithmetic** |
| **X2** | WHO DON 2026-DON618, report date 2026-09-25 — <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618> (fetched 2026-10-06) | "**83.4%** of identified contacts were successfully monitored … **26 980 contacts seen out of 32 342** requiring follow up"; "the continuously high CFR, and especially the **continuous high rate of deaths occurring in communities**, highlights … the persistent challenges in **timely case detection**"; "**conflict, insecurity, displacement, and limited access to basic services** continue to affect outbreak control … hamper **surveillance, case finding, contact tracing**"; 63 health zones across seven provinces |
| **X3** | WHO, "Second meeting of the IHR Emergency Committee …", **2026-08-28** — <https://www.who.int/news/item/28-08-2026-second-meeting-of-the-ihr-emergency-committee-on-the-epidemic-of-ebola-bundibugyo-virus-disease-in-the-democratic-republic-of-the-congo---meeting-report> (fetched 2026-10-06) | "Available modelling suggests that **substantial under-ascertainment may be occurring, with the true number of infections potentially three- to four-fold higher**"; "**Deaths are considered a more reliable indicator of epidemic growth, given higher relative ascertainment of fatal outcomes**"; "**only approximately 20% of BVD cases being identified through the follow up of listed contacts, and 40% of the BVD cases eventually linked to a chain of transmission**"; "the **average of 13 listed contacts per BVD case**"; "some affected areas remain **outside government control**". A search for a **third** EC meeting found none, so this remains the EC's current statement |
| S1 | Kabasele D., Meyer E., Kabore I., et al., *MMWR* 2026;75:554–556, published 2026-09-10, **indicators as of 2026-08-21** — <https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm> (fetched 2026-09-29) | "An average of **10.6 contacts were identified per confirmed case (target ≥20)**"; new cases previously identified as known contacts **15%–20% (target >90%)**; alerts investigated within 24 h **83%**; "**Laboratory testing was performed for 72% of validated alerts (target >90%)**"; "**59%** of confirmed Ebola deaths are occurring **outside an ETU** (target = 0%)"; "**49%** of affected health zones had at least one **SDB team**" |
| S2 | WHO DON 2026-DON602, 2026-05-16 (fetched 2026-09-29) | "a critical **four-week detection gap**"; "**a large number of community deaths** … potentially associated with unsafe burial practices"; 273 403 displaced persons in Ituri |
| S3 | WHO DON 2026-DON617, 2026-09-10 (fetched 2026-09-29) | "**85.3%** … **21 359 contacts seen out of 24 719** requiring follow up"; restricted healthcare access in "mining communities, informal settlements and sites for internally displaced persons" |
| S4 | Fujiwara S., Nishiura H., *New Microbes New Infect* 2026;72:101811 (fetched 2026-09-29) | R₀ from suspected **and** confirmed **3.26** vs **8.90** from confirmed only; "the actual incidence is **substantially greater than reported count**"; RT-PCR capacity "as small as **40 testing per day** by early June 2026" |
| S5 | Verheyden J.G.L., et al., medRxiv 2026.08.19.26360792 v2 (fetched 2026-09-29) | "**no zone-specific ascertainment data** with which to test this directly" |
| S6 | Mooring E.Q., et al., *MMWR* 2026;75(22):285–289 (fetched 2026-09-29) | "the true number of BVD deaths … is **unknown**. Some deaths from BVD **might not have been confirmed**" |
| S7 | *Cureus* editorial, July 2026 (fetched 2026-09-29) | "contact follow-up in Ituri province is only 21%". **Recorded as a conflict with X2/X4/S3's national figures, not used**; it widens rather than moves |

**Abstentions and non-use, recorded.** (i) The ESCMID "EIS EVD Bundibugyo Situation Update" PDF
was retrieved and its text extracted locally; it is dated **19 May 2026** and carries no
surveillance-performance indicator, so it contributed nothing. (ii) No serosurvey or
capture–recapture study for the 2026 outbreak exists; a targeted search returned only
model-based size estimates from May–August (Imperial MRC-GIDA, BlueDot), all superseded by X1 and
none used. (iii) Several fetched pages display current case and death totals — X1 quotes 8978
confirmed at its 2026-10-10 cut-off, and a secondary aggregator quotes 8728/4205 at 2026-10-06.
**No case or death figure was taken from any of them.** That X1's 8978 matches this repository's
anchor row exactly is recorded as external corroboration of a scrape-supplied row (§1.2c), not as
an input. (iv) From X1 only the **ratio** (and its 30%/60%/90% infection quantiles, used as a
ratio against its own stated confirmed denominator) enters the arithmetic. (v) X4's "264 of 372"
is used as a **composition indicator** (a share), exactly as S1's "59%" was in previous runs; no
count from it enters any arithmetic, and the in-repo series remains the sole source of counts.

### 1.7 Analysis scripts (this run)

| Script | Purpose |
|---|---|
| `reasoning/code/underreporting_evidence_2026-10-13.py` | Provenance audit including the four post-frontier scrape rows and what the pipeline accepted or dropped; validation of the previous run's anchor; the M1 delay-adjusted CFR with the full delay / post-mortem / κ / free-delay-back-calculation battery, **plus a mirror-frontier re-run as a provenance control**; the M4 window decomposition; the M7 multi-stream test; the in-transit pool used by §4.7; the dark-indicator census; a monotonicity audit. Imports `scripts/underreporting_cfr_deconv_2026-09-15.py` **unmodified** (read only) and overrides only its three date constants, so the estimator is the vetted one driven to this week's dates |
| `reasoning/code/underreporting_nowcast_2026-10-13.py` | 400 000-draw Monte Carlo (seed 20261013). Every judgement call is a named, documented constant in its PARAMETERS block; the ρ_d leg-1 mapping is a named function of (s, q). Writes the CSV and prints the sensitivity grid reproduced in §5 |
| `reasoning/code/underreporting_selfcheck_2026-10-13.py` | **475** automated validity / coherence / schema / precision / anchor-provenance checks on the output CSV — all pass (§8). It re-derives `anchor_date` and the anchor values from `data/processed/` **without importing the generator** |

Run with `/usr/bin/python3.13` (the interpreter on this host that carries numpy 2.5.3).
No file outside `forecasts/underreporting/`, `reasoning/code/` and this document was created or
modified. No `git` command was run.

---

## 2. Frame

* `forecast_date` = **2026-10-13**; information cutoff **2026-10-13T01:00Z**; nothing published
  after it is used.
* Country = **DRC** only. Other countries enter only through the spillover forecast. (The Kenyan
  imported case X5 is used only as qualitative evidence about *DRC* case detection.)
* **`anchor_date` = 2026-10-10**: the latest date on or before the cutoff on which the DRC series
  reports either cumulative confirmed cases or deaths. On that date it reports both, and it is also
  the series end. `anchor` = **8978 confirmed cases, 4336 confirmed deaths**. Re-derived
  independently by the self-check script from `data/processed/DRC_numerical_data_daily.csv`.
  Note the two intervening dates 2026-10-07 and 2026-10-08 report *neither* cases nor deaths
  (§1.2b), so they cannot be the anchor; 2026-10-09 reports both but is earlier.
* **Target.** Of all true BDBV cases (by symptom onset) and deaths (by date of death) in DRC up to
  2026-10-10, whether or not ever tested, the fraction **ever** reported as a confirmed case or
  confirmed death — *including reports that arrive after the anchor*. Cases and deaths still in
  transit through the funnel are **not** underreporting here; they belong to the late-reporting task.
* **"True cases"** means symptomatic BDBV disease meeting the case definition. Asymptomatic and
  paucisymptomatic infection is deliberately excluded (see §4.7 and §7.9).

---

## 3. Evaluation of the 2026-10-06 forecast against what has since been reported

Ascertainment is never directly observed, so "evaluation" means: did the ledger's subsequent
evolution behave as that run's reasoning said it would, and were its stated premises confirmed?

| The 2026-10-06 run said | What the ledger / the literature now shows | Verdict |
|---|---|---|
| ρ_c 0.551 (90% 0.408–0.715), factor 1.81 | X1's new vintage (cut-off 2026-10-10) puts the confirmed share at 1/2.2045 = **0.454** before target alignment, 0.498 after — essentially where that run put D6, and inside its 90% interval | **Not falsified; centre holds** |
| ρ_d 0.727 (90% 0.551–0.863), factor 1.38 | X4 (2026-10-08) now measures the community share of reported deaths at **264/372 = 71%**, well above the **59%** (S1, 2026-08-21) on which that run's confirmed/known leg was built. Mechanically that lowers confirmed/known from 0.850 to 0.825–0.827 at the same q | **The level is contested by new evidence and is lowered this run** |
| "the contact net is measurably widening — 10.6 → 13 contacts per case, +31% contacts under follow-up in a fortnight of falling incidence", used to *offset* a downward move in D5 leg A | **Reversed.** X4: contacts requiring follow-up **32 342 → 29 535 (−8.7%)** in a fortnight in which confirmed incidence *rose* 56.4 → 65.1/day; coverage **83.4% → 80.4%**, below the 85% target, having dipped to 74.7% on 25 September | **Wrong, and the offset is withdrawn** |
| "p_obs = 0.4978 … the expanding-window cCFR has declined for a sixth consecutive reading … decelerating" | A seventh reading fell to 0.4962 (10-06) and the eighth **rose** to **0.4966** (10-10). The six-run drift has **stopped** | **Correct, and the deceleration completed into a plateau** |
| "the outcome-resolved share posted its largest weekly gain, 0.7327 → 0.7454" | **Flat at 0.7454**; D/(D+R) 0.6483 → 0.6479 | **Held, but no further gain banked** |
| "anchor_date = the authoritative mirror frontier = the series end, so there is no anchor-provenance caveat" — and the shocks were narrowed partly on that | **Did not persist.** The mirror frontier is 2026-10-06 and the anchor is 2026-10-10, four scrape rows beyond it, two of which returned `4`/`2` garbage in the case and death columns | **Superseded**; the caveat returns, though three independent checks largely defuse it (§1.2c) |
| "the non-circular cross-check on ρ_d is no longer one-sided … D2's 0.727 sits almost exactly between" | Still two-sided: via D4 **0.816** above, via D6 **0.669** below, D2 build **0.709** between — though D2 now sits nearer the D6 side than the midpoint | **Correct, and still holds** |
| "the routes disagree more among themselves (D4 0.614 against D6 0.490)" | Dispersion essentially unchanged: **0.498 (D6) – 0.614 (D4)** | **Correct and stable** |
| "the whole span of the EC's three- to four-fold scenario moves the combined median only from 0.551 to 0.491–0.502" | Reproduced on this run's grid: 3.5× → **0.490**, 4.0× → **0.477** | **Correct** |

**What changed as a result.** The confirmed/known death leg is **lowered 0.852 → 0.835** on X4's
264/372, which is the largest single move of the run and the reason the death reporting rate falls
0.727 → 0.709. D5's leg A loses the "widening net" offset the previous run credited and falls
0.76 → 0.75. D6's multiplier is re-read off X1's new vintage (2.242× → 2.204×) and its widening is
reduced; its weight rises because its cut-off is now the anchor date itself. p_obs's spread
narrows because the cCFR drift stopped and because the scrape rows are shown not to move it.
§6 tabulates every move.

---

## 4. The signals

All arithmetic below is reproduced by the scripts in §1.7.

### 4.1 D1 — delay-adjusted CFR versus the BDBV benchmark (→ **cases**)

The crude CFR (0.4830) is biased **down** because 25.5% of confirmed cases still have no recorded
outcome; the naive resolved CFR is biased **up** because deaths resolve faster than discharges.
M6 states why the corrected figure is informative at all: a CFR measured on detected cases exceeds
the population CFR because the undetected are disproportionately mild. Deconvolving the
repository's own daily series against the B1 delay pmfs:

| Estimator | Adjusted CFR among **ascertained** cases |
|---|---|
| **Nishiura (M1), B1 central delays, u_T = 0.9725** | **0.4966** |
| Joint deaths+recoveries Poisson MLE at κ̂ = **0.5679** | **0.4966** (agreement to 4 dp) |
| **Same estimator stopped at the MIRROR FRONTIER 2026-10-06 (no scrape row)** | **0.4962** |
| Free-delay back-calculation, full series | 0.504 *(sd pegs the bound)* |
| … mature (06-13) — delay sd 3.45 d, **identified** | 0.508 |
| … 12 wk (07-18) — sd 2.20 d, **identified** | 0.513 |
| … 9 wk (08-08) — sd 1.53 d, **identified** | 0.506 |
| … 7 wk (08-22) — sd 2.95 d, **identified** | 0.487 |
| … 5 wk (09-05) — sd 1.52 d, **identified** | 0.486 |
| … 4 wk (09-12) | 0.466 *(sd pegs)* |
| … 3 wk (09-19) | 0.471 *(sd pegs)* |
| Delay sensitivity: fast 2.5/4.0 · onset-basis 7.5/6.8 · slow 9.0/5.0 | 0.4905 · 0.5087 · 0.5148 |
| Post-mortem-confirmation mixture φ = 0.2 / 0.35 / 0.5 | 0.4941 / 0.4923 / 0.4905 |

Expanding-window cCFR, the drift diagnostic: 0.5084 (09-02) → 0.5056 → 0.5020 → 0.4999 → 0.4986
→ 0.4978 (10-02) → 0.4962 (10-06) → **0.4966 (10-10)**. The six-reading monotone decline that
widened this term for six runs has **stopped**.

→ **p_obs = 0.4966, logit-normal sd 0.196** (narrowed from 0.200; draws: median 0.497, 90%
0.417–0.577). The interval covers the crude 0.4830, the mirror-frontier reading 0.4962, the
post-mortem floor 0.4905, the fast-delay case 0.4905, the identified back-calculations 0.486–0.513
and the slow-delay ceiling 0.5148.

**p_bench — the CFR under complete ascertainment. HELD at mean 0.370, sd 0.082.** Draws: median
0.368, 50% [0.313, 0.425], 90% [0.239, 0.509].

The mean rests on B3g, the only ascertainment-*adjusted* BDBV CFR: 0.314 (95% CrI 0.218–0.428)
pre-intervention, with a measured ~15% under-ascertainment that, applied symmetrically to the two
primary BDBV investigations, pools them at `(39+34)/((116+62)/0.85) = 73/209.4 = 0.349` against
their uncorrected `73/178 = 0.410`. It is held up from 0.349/0.314 by B3c's in-ETC 0.50, by B3f's
+3.8 pp/day diagnostic-delay coefficient applied to a far more delayed and insecure setting, and by
the fact that a per-case probability is properly **case-weighted** (keeping the centre nearer the
pool than the outbreak-level meta-analytic figures B3d 0.328, B3e 0.34, B3f 0.248). Both mean and
sd are held because **no new BDBV CFR evidence arrived**; the sd stays at the widened 0.082
because X1's CFR posterior for this outbreak ticked up again (30% 0.46–0.51 → **0.47–0.52**; 90%
0.37–0.59 → **0.39–0.60**), i.e. it still sits at ≈0.495 — essentially the observed confirmed-case
CFR, implying **no CFR excess at all** — and that reading belongs in the upper tail even though
X1's own limitations page says the CFR posterior largely tracks its weakly-informed prior.

**Arithmetic.** With ρ the reporting rate, `p_obs = (ρ_d/ρ_c)·p_true`, so (M2 generalised)

> **ρ_c = ρ_d × p_bench / p_obs = ρ_d × 0.370 / 0.4966 = 0.7451 · ρ_d.**

The **34.2% CFR excess** over benchmark (0.4966 / 0.370 = **1.342**) is the arithmetic signature of
missing **milder** cases: a missed mild case removes a survivor from the denominator only.

→ **D1 ρ_c = 0.516, 50% [0.422, 0.622], 90% [0.306, 0.794].**

### 4.2 D1b — the same identity per 4-week window (→ **cases**)

Applying one cumulative cCFR to a 21-week ledger assumes constant ascertainment; B6 measured the
opposite. Method M4, recombined as a true-case-weighted harmonic mean (printed verbatim by the
generator):

| window | ΔC | ΔD | raw ΔD/ΔC | **p_obs,w** | ρ_c,w/ρ_d at p_bench 0.370 |
|---|---|---|---|---|---|
| 2026-05-24 … 06-20 | 902 | 244 | 0.271 | **0.3024** | 1.0000 *(clipped at 1)* |
| 2026-06-21 … 07-18 | 1341 | 676 | 0.504 | **0.5407** | 0.6843 |
| 2026-07-19 … 08-15 | 2601 | 1395 | 0.536 | **0.5636** | 0.6565 |
| 2026-08-16 … 09-12 | 2255 | 1150 | 0.510 | **0.5049** | 0.7329 |
| 2026-09-13 … 10-10 | 1778 | 861 | 0.484 | **0.4649** | 0.7959 |

Recombined: `8877 / (902/1.0 + 1341/0.6843 + 2601/0.6565 + 2255/0.7329 + 1778/0.7959) =
8877 / 12134 = **0.7316**`, against the cumulative form's 0.370/0.4966 = **0.7451** — a **1.8%
downward** correction (1.4% last run). The informative content is the **profile**: the CFR excess
peaked in the 07-19…08-15 window and has eased monotonically since (0.5636 → 0.5049 → **0.4649**),
i.e. case ascertainment has been improving relative to death ascertainment through the autumn.
The first window's p_obs,w of 0.3024 **clips at 1** (a known upward bias in this route: the
earliest and least-ascertained phase is forced to ρ_c,w = ρ_d), which is one reason D1b is given
less weight than D1. Window edges move with the anchor, so individual `p_obs,w` values are not
comparable week to week.

→ **D1b ρ_c = 0.506, 50% [0.418, 0.600], 90% [0.305, 0.733].** D1 and D1b share the same
delay/model shock draw-by-draw (the generator shifts every `p_obs,w` by the same logit deviation
as the cumulative `p_obs`), so they are coherent rather than two independent guesses.

### 4.3 D2 — community deaths, unsafe burials, the confirmed-only ledger (→ **deaths**)

ρ_d is built as **(confirmed ÷ known) × (known ÷ true)** — Gibbons' two-level pyramid (M5), where
*known/true* is **under-ascertainment** (a death that never reaches any part of the system) and
*confirmed/known* is **underreporting** (a death the system knows of but never swabs, so it never
enters the confirmed column). `underreporting_factor` in the CSV *is* Gibbons' MF.

* **confirmed/known — Beta(0.835, sd 0.075). LOWERED from 0.852; sd widened from 0.072.
  This is the largest single move of the run.**

  The structure is unchanged. Deaths inside a treatment centre are confirmed by construction. Let
  `s` = the share of **confirmed** deaths occurring **outside** a treatment centre, `a` = the
  treatment-centre share of **known** deaths, and `q = P(a known out-of-centre death is ever
  confirmed)`. Then `(1−a)q / (a + (1−a)q) = s`, so

  > `a = q(1−s) / (s + q(1−s))`,  `confirmed/known = a + (1−a)q`.

  **What changed is `s`.** The previous runs used S1 (MMWR, indicators as of 2026-08-21): "**59%**
  of confirmed Ebola deaths are occurring outside an ETU". X4 (WHO DON619, 2026-10-08) now states,
  for the fortnight since DON618: "**264 of the 372 reported deaths occurred in communities and
  108 in treatment centres**" — **264/372 = 0.710**, with an explicit numerator and denominator,
  measured over the anchor period itself. A *higher* out-of-centre share *lowers* confirmed/known
  at fixed `q`, because a smaller slice of known deaths is confirmed "for free" inside a centre.

  | s | a (at q = 0.77) | confirmed/known (mechanistic) | blended 0.75/0.25 with 0.878 |
  |---|---|---|---|
  | 0.59 (S1, 2026-08-21) | 0.3486 | 0.8502 | 0.8571 |
  | 0.65 | 0.2931 | 0.8374 | 0.8476 |
  | 0.68 (≈ B10's two-thirds) | 0.2660 | 0.8312 | 0.8429 |
  | **0.70 (applied)** | **0.2481** | **0.8271** | **0.8398** |
  | 0.71 (X4 verbatim) | 0.2393 | 0.8250 | 0.8383 |
  | 0.75 | 0.2042 | 0.8170 | 0.8322 |

  Worked at the applied value: `a = 0.77 × 0.30 / (0.70 + 0.77 × 0.30) = 0.231/0.931 = 0.2481`;
  `confirmed/known = 0.2481 + 0.7519 × 0.77 = 0.8271`. The generator prints the `mech` and
  `blend` columns of this grid verbatim.

  **`s` is set to 0.70, not X4's 0.710 verbatim**, for two documented reasons. (i) X4 says
  "reported deaths" without a case classification, while its own Description reports **379
  confirmed** deaths over the same interval — an unexplained 7-unit gap — and by B5 the DRC
  "probable" class consists of unswabbed, epidemiologically-linked **deaths**, which are community
  deaths by construction and would inflate `s` if any sit inside the 372. (ii) S1's 59% is six
  weeks older but is explicitly about *confirmed* deaths. The two are a genuine source conflict —
  WHO AFRO statements of "around two thirds" (July) and "60 to 70 per cent" (August) sit between
  them, as does B10's 68% benchmark — which is why the **sd widens** rather than the centre moving
  the full distance.

  `q = 0.77` is **held**: S1's measured 72% of validated alerts laboratory-tested, shaded **up** by
  0.05 because the target here is *ever* confirmed (an alert untested on the day may be tested
  later, and fatal alerts attract post-mortem swabbing), and shaded **down** from anything higher
  by S1's 49% SDB-team coverage and B13's 1.73× insecurity odds of burial failure. Nothing
  published since re-measures alert testing or burial-team coverage.

  Blended 0.75/0.25 with the mature-response analogue 0.878 (B4's ≥0.931 strict bound, B13's 93.6%
  swab completion): `0.75 × 0.8271 + 0.25 × 0.878 = 0.8398`, published at **0.835** (the same
  −0.005 shade the previous runs applied, to keep the published value on the mechanistic side).

* **known/true — Beta(0.842, sd 0.084)**, nudged down from 0.845 and widened from 0.082.

  Deaths that never generate any alert at all. *Down a little, and wider on the low side:* X4's
  contact-tracing reversal — coverage **80.4%** (23 741 of 29 535 as of 2026-10-04), below the 85%
  target and down from 83.4%, having swung 87.6% (09-16) → 74.7% (09-25) → 82.0% (09-27) → 80.4%;
  the roster of contacts requiring follow-up **shrinking 8.7%** while confirmed incidence rose 15%;
  X4's "persistent gap in the ability to monitor exposed people consistently throughout the 21-day
  follow-up period" and its finding that deaths outside treatment centres "continues to point to
  delays in identifying illness and reaching appropriate care"; the spread to a **64th** health
  zone; and the standing X2/X3 statements on conflict, insecurity, displacement and areas outside
  government control.
  *Limiting the move, and the reason it is only 0.003:* X3's explicit "**higher relative
  ascertainment of fatal outcomes**" for this outbreak; the fact that ~70% of **confirmed** deaths
  are community deaths, which proves community deaths reach and pass through the system at scale
  rather than vanishing; and the in-repo suspect-isolation census, which hit a **series high 1066**
  on 2026-10-06 and stands at 945 at the anchor (**+22%** over the fortnight) — the alert pipeline
  is loading, not emptying.
  The move is deliberately small because the *community-death share* is consumed by leg 1; leg 2
  moves only on evidence about deaths that never become known at all. There is still **no
  measurement** of this quantity anywhere, so the sd stays wide.

* Product mean `0.835 × 0.842 = 0.7031`, plus a logit-scale structural shock **widened 0.105 →
  0.106**. *Widening:* the anchor row is scrape-supplied again; and X1's `death_confirmation`
  posterior drifted **down** this vintage (30% 0.432–0.544 → **0.413–0.51**; 90% 0.305–0.730 →
  **0.293–0.707**), firming the pessimistic external tail for deaths. *Narrowing, almost
  offsetting:* the previous anchor row is unrevised in all four columns; the post-frontier rows
  pass the internal-consistency check (0.96× / 1.08×); and X1 independently reports 8978 confirmed
  at a 2026-10-10 cut-off, matching the scrape-derived anchor exactly.

→ **ρ_d = 0.709, 50% [0.639, 0.773], 90% [0.531, 0.850]** (was 0.727, 90% 0.551–0.863).

### 4.4 D3 — funnel pressure, testing backlog, contact-tracing gaps, access (shape the shocks)

*The funnel loaded.* Census ÷ 7-day confirmation rate: 13.70 d (09-26) → 13.07 (10-02) → 12.61
(10-05) → **14.81** (10-06, on a series-high census of 1066) → 14.00 → 13.97 → 14.03 → **14.52 d**
(10-10). The census rose 846 → 945–1066 while confirmations held at ~65/day. More alerts are
sitting in the pipeline per day of confirmations than at any point since 2026-09-22. That is
mostly a **delay** signal — the late-reporting task's object — so it widens D5's leg B rather than
lowering it; but it is also why leg B is not raised.

*Contact tracing — measured again, and the previous run's optimism is withdrawn.* X4 (2026-10-08):
coverage **80.4%**, **23 741 of 29 535** contacts reached as of 2026-10-04, against an 85% target,
after 87.6% (09-16), 74.7% (09-25) and 82.0% (09-27). The roster itself **shrank**: 32 342 (X2,
09-25) → **29 535** (X4, 10-04), **−8.7%**, in a fortnight in which confirmed incidence *rose*
(56.4 → 65.1/day), so contacts listed per case fell sharply — the opposite of the widening net the
2026-10-06 run credited. The yield was already poor and nothing re-measured it: X3's "only
approximately **20%** of BVD cases identified through follow-up of listed contacts, and **40%**
eventually linked to a chain of transmission" (i.e. **60% of confirmed cases cannot be linked to
any chain**) and S1's "15–20% previously identified as known contacts" still stand. Read with B8b
(contact tracing in a *better*-resourced DRC outbreak found 99% of case-patients with any contacts
but only 48% of those whose contacts became infected), detection remains overwhelmingly
presentation-driven. S7's "21% in Ituri" is irreconcilable with the national figures without both
denominators and is used only to widen.

*Suspected cases never tested.* S1: **72%** of validated alerts laboratory-tested (target >90%),
**83%** of alerts investigated within 24 h. S4 gives the upstream reason for the early phase:
testing capacity "as small as 40 per day by early June 2026". **Seven weeks old and unrefreshed**;
carried in D5's leg B and in ρ_d's `q`.

*Access and care-seeking.* X4 is the current statement: 64 health zones across seven provinces;
deaths outside treatment centres pointing to "delays in identifying illness and reaching
appropriate care"; risk still **very high** nationally. X2/X3 add conflict, insecurity,
displacement, limited access to basic services and areas outside government control; S2/S3 add the
four-week detection gap, 273 403 displaced persons in Ituri, and restricted healthcare access in
mining communities, informal settlements and IDP sites. **X5** — the Kenyan imported case — is a
single concrete instance of the failure mode: a man symptomatic in DRC who travelled by road via
Beni to Kampala and on to Nairobi and was confirmed only after death abroad. None of this enters
the arithmetic; it shapes the shocks and shades D5's leg A.

*Still unresolvable.* No capture–recapture, no transmission-chain estimator (M3) and no
sub-national breakdown is possible from the repository: aggregate national series only, no line
list, no second overlapping list, no infector attribution. S5 confirms nobody has zone-specific
ascertainment data; X1's provincial *relative* ascertainment is the only quantification of the
heterogeneity and it is relative, not absolute. The left-hand side of the funnel is dark:
suspected-under-investigation and cumulative-suspected-cases for **70 days**, suspected deaths for
**94 days**.

### 4.5 The M7 test — is the ledger's movement real, or is ascertainment changing?

| stream | two weeks before the anchor (2026-09-26) | at the anchor (2026-10-10) | change |
|---|---|---|---|
| confirmed cases / day (7-day) | 56.4 | **65.1** | **+15.3%** |
| confirmed deaths / day (7-day) | 28.9 | **31.7** | **+9.9%** |
| recoveries / day (a *lagging* stream) | 27.3 | **18.9** | **−30.9%** |
| suspect-isolation census | 773 | **945** | **+22.3%** |

Reading: three of four streams move **up** together and the untested-suspect census rises with
them. That is the opposite of an ascertainment collapse, which would drag cases and deaths down
*while* the untested census piled up. Week-on-week case rates run 85.1 → 67.4 → 56.4 → 65.1 →
**65.1**/day: the late-September dip did not persist, and the series is oscillating around ~65/day
rather than trending. Incremental CFR over the last 7, 14, 21 and 28 days is 0.487 / 0.478 / 0.488
/ 0.484 — flat, and essentially equal to the crude CFR, so the case and death streams are moving
proportionately.

**The one dissonant stream is recoveries (−30.9%)**, and it is the stream most exposed to the
scrape rows (its 10-07…10-10 values 2292/2320/2338/2356 are all scrape-supplied). Two innocent
readings: recoveries lag onsets by roughly B1's 5.0 + 11.8 ≈ 17 days, so they are reflecting the
mid-/late-September case trough; and D/(D+R) is essentially unchanged (0.6483 → 0.6479), so there
is no shift in the composition of resolved outcomes. **Conclusion: no ascertainment collapse and no
ascertainment surge; the response is holding roughly level while the epidemic is not declining.**
The consequence for this task is that B6's "maturing-response" premise behind D4 is again only
partly met, which is why D4's mean is held rather than raised.

### 4.6 D4 — external analogue prior on the EVD case reporting rate (→ **cases**)

**HELD at Beta(0.608, sd 0.133)** for a seventh run, with its weight trimmed **0.18 → 0.17**.

Anchors: Gignoux capture–recapture **0.26** (0.34 on the union of lists); CDC/Meltzer **0.40**;
B6's districts **0.27–0.68** in Oct 2014 rising to ≥**0.83** by Mar 2015; Scarpino 0.83; B12's
DRC-specific **0.68–0.96**; B9's 6% unrecognised symptomatic EVD as a floor-side reminder; and
B3g's species-matched **0.85 (95% CrI 0.68–0.97)** with a **serosurvey cross-check implying 0.79**.

The mean is held because D4 is by construction an **external** analogue, quasi-independent of this
outbreak's own data, and nothing external to this outbreak changed. The argument that would push
it up — B6's maturation — remains only partly met (§4.5). The weight is trimmed because the
outbreak-specific evidence improved this week and a historical analogue should not hold ground it
no longer needs to.

→ **D4 ρ_c = 0.614, 50% [0.517, 0.705], 90% [0.380, 0.817].**

### 4.7 D5 and D6 — this outbreak's own funnel, and the external estimate of its ascertainment

**D5 — the measured surveillance funnel (→ cases).** Two Gibbons-style legs:

* **leg B = P(ever confirmed | validated alert) ~ Beta(0.78, 0.072).** Mean **held**, sd widened
  from 0.070. Anchored on S1's measured 72% of validated alerts laboratory-tested, shaded **up**
  because the target is *ever* reported, shaded **down** because a test performed is not the same
  as a result entering the national confirmed column and only 83% of alerts are investigated within
  24 h. No new measurement, and S1 is now **seven weeks old**; the funnel ratio rose to 14.52 d on a
  near-record census, which is a delay signal and therefore widens rather than lowers this leg.
* **leg A = P(a true symptomatic BDBV case ever becomes a validated alert / reaches care) ~
  Beta(0.75, 0.115).** LOWERED from 0.76 and widened from 0.11.
  *Down:* X4's contact-tracing reversal (§4.4). The 2026-10-06 run lowered leg A on X3's chain-linkage
  finding but gave part of the move back for a "measurably widening net"; that offset is now
  **withdrawn**, because the net demonstrably narrowed.
  *Down, qualitatively and with n = 1:* X5, the Kenyan imported case — a symptomatic BDBV case that
  crossed the country and two borders without entering DRC's confirmed column. One case is an
  anecdote; it widens and shades, it does not drive.
  *Bounded above:* BDBV disease is severe enough that most symptomatic cases eventually seek care;
  the in-repo alert pipeline is large and **loading** (census at a series high 1066 on 10-06, 945 at
  the anchor, +22% over the fortnight; 3.37 pending investigations per confirmed case when that
  indicator was last published); and B9 found unrecognised symptomatic EVD equal to only 6% of an
  intensively followed contact cohort.

  → **D5 ρ_c = 0.589, 50% [0.514, 0.660], 90% [0.404, 0.750]** (was 0.597).

**D6 — an external model-based ascertainment estimate for this outbreak (→ cases).**
X1 is a real-time joint Bayesian renewal model fitted to the same INSP/INRB-UMIE ledger this
repository mirrors. Its data cut-off is now **2026-10-10 — exactly this run's `anchor_date`**,
against a five-day lag last run. Its verified statement is "roughly **1.6–3.3×** as many
infections" than the "8978 laboratory-confirmed cases by the cut-off", with the infection posterior
30% **18 051–21 533**, 60% 16 340–24 183, 90% **14 026–29 234**. **Only the ratio is used.**

* Multiplier `M = infections / confirmed-by-cut-off`, formed from X1's own two numbers:
  median `(18051+21533)/2 ÷ 8978 = 19792/8978 = **2.2045**`; 90% low `14026/8978 = 1.5623`,
  90% high `29234/8978 = 3.2562`. Lognormal fit: log-median 0.7904; log-sd implied by the two tails
  `(0.7904−0.4461)/1.645 = 0.209` and `(1.1807−0.7904)/1.645 = 0.237`, i.e. ≈**0.223** (last
  vintage 0.230 — X1's own posterior has tightened slightly).
* **`D6_MULT_LOGSD` is set to 0.260**, down from 0.270, so that D6 still spans most of the
  **vintage disagreement inside this modelling family**: X3 (2026-08-28) summarised "available
  modelling" as "the true number of infections potentially **three- to four-fold** higher". At
  log-sd 0.260 the implied 90% multiplier range is **1.43–3.38×**, still reaching most of the way to
  the EC's lower bound. The widening is *reduced* because the EC statement is now six weeks old and
  has been superseded **twice** by the same family (2.242× on the 09-27 cut-off, **2.204×** on the
  10-10 cut-off), and because those two vintages agree closely — vintage-to-vintage stability is
  itself evidence. The EC statement is deliberately **not** given its own route: it would
  double-count X1.
* **Target alignment — `D6_TRANSIT_ADJ` ~ N(1.10, 0.05) truncated to [1.00, 1.20].** X1's ratio is
  (confirmed **by** the cut-off) / (infections to date); this task's target is (**ever** confirmed) /
  (true cases with **onset** by the anchor). Two corrections, both raising the ratio: (i) cases
  already onset but not yet confirmed will still be confirmed — the evidence script puts the
  in-transit pool at **5.1%** (7 d), **7.2%** (10 d) or **10.1%** (14 d) of the confirmed total at
  the anchor confirmation rate of 65.1/day; (ii) X1's "infections to date" includes people infected
  but not yet symptomatic, which an onset-based denominator excludes — roughly 2.5–3.5% at a ~7-day
  incubation. Combined `(1 + 0.051…0.101)/(1 − 0.025…0.035) = 1.08…1.14`, centred at 1.10. This is
  the **one** place where the late-reporting task's object enters this one, and only to translate an
  external quantity.
* **A third mismatch is deliberately left unadjusted.** X1's denominator is *infections*; this
  task's is *symptomatic cases*. B14 (≈25% of Ebola infections asymptomatic) and B15 (3.3%
  seroprevalence in asymptomatic contacts) bracket the asymptomatic share between ~3% and ~25% and
  are far too heterogeneous to support a point correction; moreover X1's observation model maps
  infections to onsets through an incubation convolution. Any such correction would only *raise*
  D6, so leaving it out is the conservative choice for the case reporting rate. Recorded as
  uncertainty §7.9, not as arithmetic.

  → **D6 ρ_c = 0.498, 50% [0.417, 0.595], 90% [0.323, 0.768]** (was 0.490).

---

## 5. Combination, cross-check and sensitivity

400 000 Monte-Carlo draws, seed 20261013
(`reasoning/code/underreporting_nowcast_2026-10-13.py`). ρ_d is D2 alone. The five case routes are
averaged on the **logit** scale with weights **0.26 (D1) / 0.17 (D1b) / 0.17 (D4) / 0.14 (D5) /
0.26 (D6)**, plus a logit-normal structural shock (sd **0.182**, from 0.180), clipped at ≤0.97.

| Signal | median | 50% | 90% |
|---|---|---|---|
| p_obs cumulative (M1) | 0.497 | 0.464 – 0.530 | 0.417 – 0.577 |
| p_bench (BDBV, complete ascertainment) | 0.368 | 0.313 – 0.425 | 0.239 – 0.509 |
| confirmed/known (deaths) | 0.844 | 0.789 – 0.891 | 0.697 – 0.940 |
| known/true (deaths) | 0.855 | 0.792 – 0.905 | 0.684 – 0.955 |
| D1 CFR-ratio ρ_c | 0.516 | 0.422 – 0.622 | 0.306 – 0.794 |
| D1b window-decomposed ρ_c | 0.506 | 0.418 – 0.600 | 0.305 – 0.733 |
| D4 analogue ρ_c | 0.614 | 0.517 – 0.705 | 0.380 – 0.817 |
| D5 surveillance-funnel ρ_c | 0.589 | 0.514 – 0.660 | 0.404 – 0.750 |
| D6 external model ρ_c | 0.498 | 0.417 – 0.595 | 0.323 – 0.768 |
| **Combined ρ_c (cases)** | **0.545** | **0.484 – 0.608** | **0.402 – 0.707** |
| **ρ_d (deaths)** | **0.709** | **0.639 – 0.773** | **0.531 – 0.850** |

**Why the weights moved.** D6 rises **0.24 → 0.26**: its data cut-off is now *exactly* the anchor
date (zero vintage lag, against five days last run), and its ratio has proved stable across two
independent vintages (2.242× → 2.204×, a 1.7% move while the confirmed total grew 10.6%). It does
not go higher because its authors still state that provincial testing "enters the prior, not the
likelihood", that the nuisance posteriors "largely track those priors", and that "every estimate is
a model-based extrapolation under strong assumptions, not a measurement". D4 and D5 each give up
0.01 to fund it: D4 because it is a *historical* analogue in a week when outbreak-specific evidence
improved, D5 because its leg B rests on S1, now seven weeks old. The CFR family holds at 0.43.

**Why the shocks barely moved.** *Opened:* the anchor row is scrape-supplied again, and every
measured surveillance indicator that moved this week moved the wrong way. *Closed or holding:*
the five routes disagree no more than last week (0.498–0.614 against 0.490–0.614); the
non-circular cross-check on ρ_d remains **two-sided** — inverting the CFR identity through D4 gives
`0.608 × 0.4966/0.370 = 0.816` **above** the mechanistic D2, through D6 it gives `0.498 × 1.342 =
0.669` **below** it, and D2's **0.709** sits between them (though nearer the D6 side than last
week); the previous anchor row is unrevised; and the CFR routes are shown to be essentially
provenance-free (p_obs at the mirror frontier differs by 0.0004). Net: case shock 0.180 → **0.182**,
death shock 0.105 → **0.106**.

**Coherence of the published pair.** The realised median ratio is ρ_d/ρ_c = **1.282** against the
identity's required `p_obs/p_bench = 0.4966/0.370 = 1.342`, so the published pair implies an
*effective* complete-ascertainment CFR of `0.4966 × 0.545/0.709 = **0.381**` — 0.011 above the
p_bench prior mean of 0.370 (last week 0.377, i.e. 0.007 above). The gap widened because ρ_d fell
on evidence (X4) that is specific to **deaths** and does not touch the case routes D4, D5 and D6,
which hold ρ_c up. That is the intended behaviour: the identity binds D1 and D1b, not the
combination, and a combination forced onto the identity would simply be the CFR route under another
name. The residual 3% discrepancy is recorded as uncertainty §7.3.

**Implied corrected totals (context only — the CSV reports rates and factors, not counts).**
True cases ≈ **16 500** (90% 12 700 – 22 350) against 8978 reported, i.e. roughly **7 500
unascertained cases**; true deaths ≈ **6 120** (90% 5 100 – 8 170) against 4336 reported, i.e.
roughly **1 780 unascertained deaths**. Implied true crude CFR ≈ **0.371** against a reported crude
of 0.4830. For comparison, X1's infection median at the same cut-off is **19 792** — about 20%
above this estimate's case median and inside this estimate's own 90% interval, while this estimate
sits comfortably inside X1's 90% range of 14 026–29 234.

**Sensitivity (all medians, from the generator's own grid).** Each row re-runs the combination
with one input pinned to a constant, drawing fresh shocks; pinning removes that input's variance,
so the "applied" entry of each row lands within a few thousandths of the published 0.545 / 0.709
rather than exactly on it. Read the rows as *differences*, not as restatements of the headline.

| Lever | Values → combined ρ_c (or ρ_d) |
|---|---|
| p_bench | 0.248 (B3f) → **0.470**; 0.286 → 0.495; 0.314 (B3g adjusted) → **0.513**; 0.349 (B3g-corrected pool) → 0.534; **0.370 (applied) → 0.547**; 0.390 → 0.559; 0.410 (uncorrected pool) → 0.571; 0.450 → 0.595; **0.495 (X1's CFR) → 0.623**; 0.500 (B3c in-ETC) → 0.626 |
| p_obs | 0.460 → 0.560; 0.4830 (crude) → 0.549; **0.4966 → 0.543**; 0.5148 (slow delays) → 0.536; 0.540 → 0.526 |
| D6 multiplier (infections ÷ confirmed) | 1.5× → **0.604**; 1.6× (X1 low) → 0.590; 2.0× → 0.553; **2.2045× (applied) → 0.540**; 2.6× → 0.520; 3.3× (X1 high) → 0.495; **3.5× (IHR EC low end) → 0.490**; **4.0× (IHR EC high end) → 0.477** |
| D4 mean | 0.500 → 0.524; 0.550 → 0.533; **0.608 → 0.543**; 0.700 → 0.560; 0.790 (B3g serosurvey) → 0.580; 0.850 (B3g headline) → **0.597** |
| D6 weight | 0.00 → **0.554**; 0.13 → 0.550; **0.26 → 0.545**; 0.35 → 0.540; 0.50 → **0.532** |
| **s, out-of-centre share of confirmed deaths → ρ_d** | 0.59 (S1) → conf/known 0.852 → **ρ_d 0.728**; 0.65 → 0.843 → 0.720; **0.70 (applied) → 0.835 → 0.713**; 0.71 (X4 verbatim) → 0.833 → 0.712; 0.75 → 0.827 → 0.706 |
| confirmed/known → ρ_d | 0.800 → **0.683**; **0.836 → 0.714**; 0.852 (last run) → 0.728; 0.878 → 0.750; 0.930 → 0.795 |
| known/true → ρ_d | 0.760 → **0.641**; 0.800 → 0.675; **0.842 → 0.710**; 0.880 → 0.743; 0.910 → 0.768 |

Note that the whole span of the EC's "three- to four-fold" scenario, applied through D6 alone,
moves the combined median only from 0.545 to 0.477–0.490 — because four other routes hold it up.
A reader who believes that scenario outright should read the combination at a D6 weight of 0.50
*and* a 3.5× multiplier, which is below this CSV's `lo80`. Note also that the whole
s = 0.59 → 0.75 span moves ρ_d only from 0.728 to 0.706: the death metric is far more sensitive to
the *unmeasured* known/true leg (0.641–0.768 over its plausible range) than to the newly measured
community-death share.

---

## 6. What changed versus the 2026-10-06 run

| Quantity | 2026-10-06 | 2026-10-13 | Why |
|---|---|---|---|
| anchor_date / values | 2026-10-02, 8442 / 4080 (mirror-carried) | **2026-10-10, 8978 / 4336 (scrape-supplied)** | Ledger; the mirror frontier is 2026-10-06, so the anchor is four scrape rows beyond it. Corroborated externally and internally (§1.2c) |
| p_obs | 0.4978 (logit sd 0.200) | **0.4966 (sd 0.196)** | The six-reading cCFR decline **stopped** (0.4962 → 0.4966); joint MLE agrees to 4 dp at κ̂ 0.5679; back-calc θ narrowed to 0.466–0.513 on 5/8 identified windows; the mirror-frontier control differs by 0.0004 |
| p_bench | 0.370 (sd 0.082) | **0.370 (sd 0.082)** | Held. No new BDBV CFR evidence; X1's CFR per infection ticked up to ≈0.495 but remains a prior-tracking posterior, so it stays an upper tail |
| **confirmed/known** | 0.852 (sd 0.072) | **0.835 (sd 0.075)** | **X4 (DON619, 2026-10-08): 264/372 = 71% of reported deaths in communities**, against S1's 59%. `s` set to 0.70 (shaded for the unexplained 372-vs-379 gap and B5's probable-death class); sd widened for the S1/X4 conflict |
| known/true | 0.845 (sd 0.082) | **0.842 (sd 0.084)** | Nudged down on X4's contact-tracing reversal, the 21-day monitoring gap and the 64th health zone; held up by X3's "higher relative ascertainment of fatal outcomes" and by the loading alert pipeline |
| ρ_d shock | 0.105 | **0.106** | Scrape-supplied anchor and X1's lower `death_confirmation` widen; the unrevised prior anchor, the consistency check and X1's matching 8978 narrow |
| **ρ_d** | 0.727, 90% 0.551–0.863, factor 1.38 | **0.709, 90% 0.531–0.850, factor 1.41** | Almost entirely the confirmed/known move |
| D4 | 0.608 (sd 0.133), weight 0.18 | **held 0.608, weight 0.17** | External analogue; nothing external changed; weight trimmed as outbreak-specific evidence improved |
| D5 leg A | 0.76 (sd 0.11) | **0.75 (sd 0.115)** | The "widening net" offset is withdrawn — contacts under follow-up fell 8.7% while incidence rose 15%, coverage 83.4% → 80.4%; X5 shades and widens |
| D5 leg B | 0.78 (sd 0.070) | **0.78 (sd 0.072)** | Held; widened for S1's seven-week staleness and the loaded funnel (14.52 d) |
| D6 | 0.490 (M 2.2419, log-sd 0.270), weight 0.24 | **0.498 (M 2.2045, log-sd 0.260), weight 0.26** | X1 re-read at a cut-off equal to the anchor; two stable vintages; the EC-driven widening trimmed |
| Route weights | 0.26 / 0.17 / 0.18 / 0.15 / 0.24 | **0.26 / 0.17 / 0.17 / 0.14 / 0.26** | D6 up 0.02, funded by D4 and D5 |
| Case shock | 0.180 | **0.182** | Scrape anchor and worsening indicators open; route agreement, the two-sided ρ_d cross-check and the stopped cCFR drift hold |
| **ρ_c** | 0.551, 90% 0.408–0.715, factor 1.81 | **0.545, 90% 0.402–0.707, factor 1.83** | D1/D1b fall with ρ_d; D6 rises slightly and gains weight; D5 falls |
| New sources | X1, X2, X3, B14/B15 | **X4** (WHO DON619), **X5** (Kenya imported case), **X1 re-read at a new cut-off** | §1.6 |

**Direction of travel.** The case median edged down (0.551 → 0.545; factor 1.81 → **1.83**) and the
case band is essentially unchanged (90% width 0.307 → 0.305). The **death** estimate moved
materially for the first time in four runs (0.727 → **0.709**; factor 1.38 → **1.41**), and it
moved because a *measurement* arrived: WHO's own count of where deaths occurred over the anchor
fortnight is 71% in communities, not the 59% this analysis had been carrying since August. On the
factor scale the case interval remains clearly wider than the death one — **1.41–2.49** (a 1.76×
span) against **1.18–1.88** (a 1.60× span) — while the absolute reporting-rate spans are near-equal
(0.305 vs 0.319), for the scale reason set out in the 2026-10-06 document §6.

---

## 7. Main uncertainties

1. **p_bench remains the single most influential assumption.** Its supported range is 0.248 (B3f)
   to 0.50 (B3c in-ETC) — and arguably to 0.60 if X1's CFR posterior is taken literally — moving
   ρ_c from **0.470** to **0.626**. B3g is the best available anchor (species-matched, explicitly
   ascertainment-adjusted) but it is one paper on one 130-case outbreak.
2. **X4's 264/372 is one fortnight's composition, not a cumulative measurement, and its case
   classification is unstated.** The same DON reports 379 *confirmed* deaths over the same interval
   — a 7-unit gap it does not explain — and by B5 the DRC "probable" class is made of unswabbed
   community deaths, which would inflate the community share if any sit inside the 372. If the true
   confirmed-only share is still S1's 0.59, ρ_d is **0.728** rather than 0.709 and the death factor
   is 1.37 rather than 1.41. This is the single most consequential new judgement of the run.
3. **The published pair implies an effective complete-ascertainment CFR of 0.381 against a
   p_bench prior of 0.370** — a 3% discrepancy, up from 2% last week, because ρ_d fell on
   death-specific evidence while the non-CFR case routes held ρ_c up. The identity binds D1/D1b,
   not the combination, but a reader who insists on exact coherence should read ρ_c at
   `0.709 × 0.7451 = 0.528` (the pure CFR route) rather than 0.545.
4. **The anchor row is scrape-supplied.** Three checks defuse it — internal consistency (0.96×/1.08×),
   the 0.0004 mirror-frontier control on p_obs, and X1's independent 8978 at the same cut-off — but
   the scraper demonstrably produced garbage (`4`/`2`) on two of the four post-frontier dates, and
   the recovered series, which is entirely scrape-supplied over 10-07…10-10, is the one M7 stream
   pointing the wrong way.
5. **X1 is weakly identified by its own account.** Provincial testing "enters the prior, not the
   likelihood"; the nuisance posteriors "largely track those priors"; "every estimate is a
   model-based extrapolation under strong assumptions, not a measurement". Its weight of 0.26 is a
   judgement; at weight 0 the answer is 0.554 and at 0.50 it is 0.532.
6. **X1 and this analysis still disagree structurally about deaths.** X1's CFR per infection of
   ≈0.495 equals the observed confirmed-case CFR, which forces ρ_d ≈ ρ_c; its `death_confirmation`
   posterior (30% 0.413–0.51) sits below this CSV's `lo90` of 0.531. That structure contradicts M6
   and every BDBV benchmark in §1.5, and X3 contradicts it directly, so it is carried as a tail.
   **If X1's CFR is right, the death metric here is too optimistic by about a third.**
7. **The IHR Emergency Committee's "three- to four-fold" scenario (X3, 2026-08-28) lies below this
   CSV's 90% interval for cases** (a factor of roughly 2.7–3.6 against this CSV's `hi90` of 2.49).
   It is hedged, now six weeks old, about *infections*, and superseded twice by the same modelling
   family. A search for a third EC meeting found none, so it has not been formally revised.
8. **S1's surveillance indicators are single-source and now seven weeks old** (as of 2026-08-21).
   `q`, D5's leg B and the 49%-SDB-coverage argument all rest on them. Sensitivity:
   confirmed/known 0.878 → ρ_d **0.750**; 0.930 → **0.795**; 0.800 → **0.683**.
9. **known/true for deaths has no measurement anywhere** and is now the dominant lever on ρ_d:
   0.760 → **0.641**; 0.910 → **0.768** — a far wider span than the whole measured range of `s`.
10. **"True cases" excludes asymptomatic infection, and the asymptomatic share is wildly uncertain**
    (B14 ≈25% of infections, B15 3.3% among asymptomatic contacts). This matters only for reading
    X1's infection-denominated ratio into this task's case-denominated target (§4.7); no correction
    was applied, which is the conservative direction for the case reporting rate.
11. **Between-district heterogeneity is barely measured.** S5 states nobody has zone-specific
    ascertainment data. A national ρ_c of 0.545 is equally consistent with a uniform 0.545 and with
    0.75/0.36 across served and insecure zones — and X4's expansion to a 64th health zone across
    seven provinces makes the uniform reading less likely, not more.
12. **Delay pmfs are Zaire-ebolavirus, West-Africa-2014 parameters (B1)** applied to a report-date
    series for a different species in a different health system. The free-delay back-calculation
    again prefers a delay *mean of about one day* on several windows, which would put p_obs at the
    crude 0.4830 (→ ρ_c **0.549**). The B1-based 0.4966 is retained because a one-day case→death
    reporting delay is implausible clinically and more likely reflects cases and deaths being
    published from the same SitRep row.
13. **Backfill and permanent undercount remain entangled**, and this run makes the entanglement
    explicit by using the in-transit pool inside `D6_TRANSIT_ADJ`. The funnel ratio rose to 14.52 d
    on a near-record census, so if the real onset→confirmation lag is longer than 7–14 days, D6 is
    too low and the case median too pessimistic. Quantifying the transit portion is the
    *late-reporting* task, not this one.
14. **D1b's first window clips at ρ_c,w = ρ_d**, forcing the earliest and least-ascertained phase to
    the same ascertainment as deaths and biasing that route **up**. It is why D1b carries less
    weight than D1.
15. **No capture–recapture or transmission-chain estimator is possible** on the 2026 data, and a
    targeted search this run confirmed that no serosurvey or capture–recapture study for this
    outbreak exists. B8b, B12 and M3 enter as external priors, never as estimators applied here.
16. **Source-verification instability persists.** The UK outbreaks-under-monitoring week-41 page
    returned HTTP 404; the ESCMID situation update is a May document with no indicators; X4's
    contact figures and its 372-vs-379 death figures are internally inconsistent by small amounts.
    Any single quoted benchmark digit should be treated as provisional.

---

## 8. Self-check

`reasoning/code/underreporting_selfcheck_2026-10-13.py` — **475 / 475 checks pass** (exit 0).
Specifically confirmed:

* **Header matches exactly**
  `forecast_date,anchor_date,country,metric,quantity,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90`
  — 24 columns, **no `horizon` and no `days_from_anchor`**.
* **Exactly 6 data rows**; `country` = `DRC` on every row; the six metric × quantity combinations
  each appear exactly once; `forecast_date` = 2026-10-13 and `anchor_date` = 2026-10-10 on all six.
* **`reporting_rate` ∈ (0,1] on every row and every column** (min 0.402, max 0.850);
  **`underreporting_rate` ∈ [0,1)** (min 0.150, max 0.598);
  **`underreporting_factor` ≥ 1** (min 1.18, max 2.49).
* **Per metric the three quantities are the same distribution under the monotone transforms, for
  the median and every bound.** Checked column by column with the bounds swapped:
  `underreporting_rate[loX] = 1 − reporting_rate[hiX]` and
  `underreporting_factor[hiX] = 1 / reporting_rate[loX]`, within rounding. This holds exactly
  because rounding is applied **once**, to `reporting_rate`, and the other two rows are derived
  from those rounded values.
* **Ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90`** on all six rows.
* **Precision**: rates to 3 decimals, factor to 2 decimals, on every printed cell.
* **Anchor provenance**: `anchor_date` = 2026-10-10 is re-derived independently from
  `data/processed/DRC_numerical_data_daily.csv` as the last date on or before the cutoff reporting
  cases **or** deaths (2026-10-07 and 2026-10-08 report neither and are correctly skipped), and the
  anchor values 8978 / 4336 are re-read from that file. The self-check does **not** import the
  generator.
* **Case/death asymmetry is in the stated direction and justified** (§4.3, §4.7, X3, X4): the case
  reporting-rate median (0.545) is below the death one (0.709), the case factor (1.83) exceeds the
  death factor (1.41), and the case 90% interval is **relatively** wider (1.759× span against
  1.601×) while the absolute reporting-rate spans are near-equal (0.305 vs 0.319).
* **Every CSV value is traceable**: the three scripts in §1.7 reproduce the file end to end from
  `data/processed/` plus the named parameter constants, each documented in the generator's
  PARAMETERS block and in §4 above.
* **Every current-outbreak case and death figure traces to an in-repo file**; every web input is
  cited in §1.4–§1.6 with a URL and a fetch date, and no web source supplied a case or death count
  that enters any calculation.
