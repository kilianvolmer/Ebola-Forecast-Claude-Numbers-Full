# Underreporting (ascertainment) nowcast — 2026 Bundibugyo Ebola outbreak, DR Congo

**forecast_date:** 2026-10-06  **Information cutoff:** 2026-10-06T01:00Z
**Output CSV:** `forecasts/underreporting/2026-10-06_full.csv` — **6 rows** = 1 country × 2 metrics × 3 quantities
**Prior run (used as a prior, explicitly revised, not copied):** `reasoning/2026-09-29_underreporting-full.md` / `forecasts/underreporting/2026-09-29_full.csv`

This is a **present-state nowcast of the permanent undercount** — the share of true cases and
deaths that is **never** reported as confirmed — keyed to `anchor_date`. It is **not** the
late-reporting / backfill estimate (reports that will arrive later; that is the separate
late-reporting task), and **not** a +1..+4-week forecast of counts, regime or spillover.
There are no horizon columns.

**Headline.** DRC, anchored 2026-10-02 at **8442 confirmed cases / 4080 confirmed deaths**:
case reporting rate **0.551** (90% 0.408–0.715), underreporting factor **1.81** (90% 1.40–2.45);
death reporting rate **0.727** (90% 0.551–0.863), underreporting factor **1.38** (90% 1.16–1.81).

---

## 1. Sources

### 1.1 In-repository — the only source of current-outbreak case and death figures

| File | What is used |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC national daily cumulative **confirmed cases / confirmed deaths / recovered / suspected cases / suspected deaths / suspected-in-isolation / suspected-under-investigation**, 2026-05-14 → **2026-10-02** |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance. Three layers: (i) the `INRB-UMIE/BDBV2026-Data` GitHub per-indicator CSVs mirroring the INSP RDC daily SitReps — **authoritative**, and this run running all the way to **2026-10-02** for cases (8442), deaths (4080), recovered (2213) and isolation (846); (ii) `insp_gap_fallbacks` SitRep-grid scrapes — **16 entries, the latest 2026-08-29**, i.e. **none at all after 2026-08-29**; (iii) `insp_parser_preferred_overrides` on 2026-08-08 and 2026-08-25. The standing `insp_fallback` entry (2026-10-01, SitRep n°141) extracted **no values** and supplied nothing |
| `data/processed/outdated_INSP_reports.csv` | Superseded-SitRep ledger, **5 entries**. One is new and falls inside the anchor week: `2026-10-01_INSP_report.pdf` (n°140) was moved on **2026-10-05** and superseded by `2026-10-01_n141_INSP_report.pdf`. It affects the **2026-10-01** row, not the anchor row, and that row is mirror-carried in any case; the anchor values are unaffected |
| `data/processed/README_bdbv2026_mobility_data.md` | Context only for the access/mobility channel (7 DRC health zones with a Uganda point of entry, 4 357 mean daily passengers; a 44 × 44 IOM DTM displacement history for Ituri/Nord-Kivu). Contains no case or death figure and enters no arithmetic |

**No current-outbreak case or death count in this document comes from the web.** Web sources
supply (a) methods, (b) historical benchmarks, (c) this outbreak's **surveillance-performance
indicators and qualitative response context**, and (d) — new this run — **existing external
ascertainment estimates**, which the task explicitly permits. Each is cited below with a URL and
the date it was fetched (**all web sources fetched 2026-10-06** unless the row says otherwise).

### 1.2 Data-quality findings this run — three caveats closed

**(a) The anchor is, for the first time since mid-September, fully authoritative.**
`anchor_date` = the mirror frontier = the series end = **2026-10-02**. The metadata records no
SitRep-grid scrape row after **2026-08-29**, so every row from 2026-08-30 onwards — the whole
final five weeks, including the anchor — is mirror-carried. The anchor-provenance caveat that
the last four runs had to carry does not arise.

**(b) The 2026-09-23/24/25 isolation-census "halving" was a scrape artefact, exactly as the
previous run suspected but could not prove.** That run recorded `national_suspected_cases_in_isolation`
= **453 / 446 / 474** on those three dates, against a census that had run 839–938 for three weeks,
flagged them as **UNVERIFIED** because the *recovered* values on the same three scrape rows
(70/56/43 against a series standing at 1951) were rejected as garbage by the ingest pipeline, and
carried **both** readings through the uncertainty rather than choosing. The mirror has now
overwritten all three: the repository carries **893 / 848 / 828**, and the recovered cells are
filled at **1966 / 2001 / 2033**, continuing the series. Verified by
`reasoning/code/underreporting_evidence_2026-10-06.py` §2. **Uncertainty #6 of the 2026-09-29 run
is closed, in favour of the reading that run preferred** (no congestion collapse; the funnel ratio
was ~14 days, not ~8). Because that run deliberately did *not* lean on the halving — it widened
rather than moved — **no published number has to be corrected**; what changes is that the
corresponding slice of the structural shock can now be released (§5).

**(c) The previous run's anchor row is confirmed unrevised, and its gaps are filled.**
At 2026-09-26 the repository still carries `C = 8067, D = 3901, I = 773` exactly as published, and
now additionally `R = 2070`, which that run did not have. The 2026-09-16 confirmed-deaths cell that
had been *withdrawn* at the last run is back at **3605**, matching what the 2026-09-22 run had
published. All three cumulative series are monotone non-decreasing.

### 1.3 What the ledger says about itself, at the anchor

| Indicator | Value | Prior run (anchor 2026-09-26) |
|---|---|---|
| anchor confirmed cases / deaths | **8442 / 4080** (2026-10-02) | 8067 / 3901 |
| crude CFR | 4080 / 8442 = **0.4833** | 0.4836 |
| outcome-resolved share (D+R)/C | (4080 + 2213)/8442 = **0.7454** | 0.7327 (**+0.0127**, the largest weekly gain of the outbreak) |
| deaths / resolved outcomes D/(D+R) | 4080 / 6293 = **0.6483** | 0.6595 |
| suspect-isolation census | **846** (2026-10-02) | 773 |
| funnel ratio (census ÷ 7-day confirmation rate) | **13.07 d** | 13.70 d (series high 14.89 d on 09-22) |
| `national_cumulative_suspected_cases` | 270 (2026-08-04) | dark **63 days** |
| `national_cumulative_suspected_deaths` | 91 (2026-07-11) | dark **87 days** |
| `national_suspected_cases_under_investigation` | 13 393 (2026-08-04) | dark **63 days**; 13 393/3973 = **3.37** pending investigations per confirmed case at that date |

### 1.4 Method sources (web — methods only)

| # | Source | Used for |
|---|---|---|
| M1 | Nishiura H., Klinkenberg D., Roberts M., Heesterbeek J.A.P. 2009, *PLoS ONE* 4(8):e6852, delay-adjusted CFR in the Epiverse-TRACE `cfr` form — <https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html> | `u_t = Σ_i Σ_j c_{i−j} f_j / Σ_i c_i`; cCFR = (D_t/C_t)/u_t |
| M2 | Russell T.W., Golding N., Hellewell J., et al. 2020, *BMC Medicine* 18:332 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC7577796/> | "the ratio of this baseline CFR to our estimate of the dCFR for a given country can be used to derive a crude estimate of the proportion of symptomatic cases that go unreported". Their form fixes ρ_d = 1; generalised here to **ρ_c = ρ_d · p_bench / p_obs** |
| M4 | The M2 identity per 4-week window, recombined | ρ_c,w = clip(ρ_d·p_bench/p_obs,w ≤ 1); ρ_c = Σ_w ΔC_w / Σ_w (ΔC_w/ρ_c,w) — the true-case-weighted (harmonic) mean, which is what "reported ÷ true" means for a cumulative total |
| M5 | Gibbons C.L., Mangen M.-J.J., Plass D., Havelaar A.H., et al. 2014, *BMC Public Health* 14:147 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC4015559/> | The surveillance pyramid: **under-ascertainment** (never reaches care) × **underreporting** (reaches care, never recorded); and "MF = 100/(percentage reported or ascertained or estimated)", which is literally the CSV's `underreporting_factor` |
| M6 | Lipsitch M., Donnelly C.A., Fraser C., et al. 2015, *PLOS NTD* 9(7):e0003846 — <https://journals.plos.org/plosntds/article?id=10.1371%2Fjournal.pntd.0003846> | "**The CFR will typically be higher among detected cases than among the entire population of cases**" — why the CFR excess measures missing mild cases |
| M7 | Nyenswah T.G., et al., *MMWR* 2014;63(46):1072–6 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC5779509/> | The **multi-stream test** of whether an observed decline is real or an ascertainment collapse. Implemented in §4.5 |
| M3 | Jarvis C.I., et al. 2022, *PLOS Comput Biol* 18(5):e1008800 | Cited as a method that **cannot** be applied: it needs case-investigation records naming infectors, which the repository does not hold |
| B1 | WHO Ebola Response Team, *NEJM* 2014;371:1481–95 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC4235004/> | Delay pmfs: onset→hospitalisation 5.0 ± 4.7 d; hospitalisation→**death 4.2 ± 6.4 d**; hospitalisation→**discharge 11.8 ± 6.1 d** |

### 1.5 Benchmark sources (web — historical outbreaks and CFR/serosurvey benchmarks)

| # | Source | Verified content |
|---|---|---|
| B3g | de Padua B., Akhmetzhanov A.R., "Estimated Transmissibility and Case Fatality Rate of Bundibugyo Virus, Uganda, 2007", *Emerg Infect Dis* 2026;**32(10)**, early release 2026-09-16 — <https://wwwnc.cdc.gov/eid/article/32/10/26-1175_article> (fetched 2026-09-29) | The only **ascertainment-adjusted** BDBV CFR: **31.4% (95% CrI 21.8–42.8)** pre-intervention, **25.1% (16.3–34.6)** post; ~**15% (2.7–31.7)** of cases under-ascertained ("20 (3–51) cases predicted to be missed"); a **serosurvey cross-check implying 21.0% of symptomatic infections were unascertained** (i.e. a reporting rate of 0.79); R_t 1.55 → 0.50 |
| B3a | Wamala J.F. et al., *Emerg Infect Dis* 2010;16(7) — <https://wwwnc.cdc.gov/eid/article/16/7/09-1525_article> | Uganda 2007 BDBV: **39 of 116 confirmed-and-probable died (CFR 34%)** → 0.336 |
| B3b | MacNeil A. et al., *Emerg Infect Dis* 2010;16(12) — <https://wwwnc.cdc.gov/eid/article/16/12/10-0627_article> | "Of the 43 cases confirmed from acute-phase samples, **17 deaths occurred, for a proportion of 40%**" |
| B3c | Kratz T. et al., *PLOS One* 2015 (2012 Isiro, DRC BDBV) — <https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0129333> | "36 confirmed, 21 probable and 5 suspect cases, including **34 fatalities (CFR 54,8%)**" → 34/62 = 0.548; community-case CFR 55.9%, **93.8% for probable**, 22.2% for confirmed; "**CFR of ETC cases (all confirmed) was 50.0%**" |
| B3d | Izudi J., Bajunirwe F., *J Infect Public Health* 2024;17(1):25–34 | Species-specific pooled CFR, 42 outbreaks: **Bundibugyo 32.8% (25.8–40.2)**; Zaire 66.6%; Sudan 48.5% |
| B3e | Nyakarahuka L. et al., *BMC Infect Dis* 2016;16:708 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC5124280/> | "*Bundibugyo ebolavirus* was the least severe" at **34%** |
| B3f | Paasi G., Okware S., Olupot-Olupot P. 2025, *J Epidemiol Glob Health* 15(1):130 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12605935/> | Pooled Uganda CFR **45.4% (26.2–65.2)**; by species **Bundibugyo 24.8%**; each day from first case report to specimen collection raises CFR, β = 0.142 (p = 0.025) ≈ **+3.8 pp/day** |
| B2 | CEPI, *Bundibugyo Virus — What it is and what it is not* — <https://cepi.net/bundibugyo-virus-what-it-and-what-it-not> | "case fatality rates of **between 30 percent and 50 percent**" |
| B4 | WHO, 2018–2020 North Kivu–Ituri final tally — <https://www.who.int/emergencies/situations/Ebola-2019-drc-> | "3481 cases (3323 confirmed, 158 probable) … 2299 people died" → confirmed share of known deaths ≥ (2299−158)/2299 = **0.931**, a strict lower bound by B5 |
| B5 | Medley A.M., et al., *MMWR* 2020;69:14–19 — <https://www.cdc.gov/mmwr/volumes/69/wr/mm6901a4.htm> | DRC's *probable* class includes "Suspected case in a person who is **dead** and has an epidemiologic link to Ebola" — unswabbed community deaths are excluded from the confirmed column **by construction** |
| B6 | Dalziel B.D., Lau M.S.Y., Tiffany A., et al., *PLoS NTD* 2018;12(1):e0006161 — <https://journals.plos.org/plosntds/article?id=10.1371%2Fjournal.pntd.0006161> | District reporting rates **0.27–0.68** in Oct 2014, rising to "at or above" **0.83** in all districts by 30 Mar 2015 |
| B8b | Polonsky J. et al., *Emerg Infect Dis* 2021;27(12) — <https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article> | DRC 2018–2020 unilist capture–recapture: contact tracing found **99%** of case-patients with any contacts but only **48%** of case-patients whose contacts became infected |
| B9 | Gayedyu-Dennis D. et al. (PREVAIL), *J Infect Dis* 2022 | Unrecognised symptomatic EVD equal to **6%** of a followed household-contact cohort |
| B10 | WHO DON 2019-05-16 | "approximately two thirds (68%)" of listed DRC EVD deaths occurred outside ETCs |
| B12 | Worden L. et al., *PLOS NTD* 2019;13(8):e0007512 | DRC-specific: reported proportion of all known cases "from a low of **68%** to a high of **96%**" |
| B13 | Warsame A. et al., *BMC Medicine* 2023;21:484 (Red Cross SDB, eastern DRC 2018-19) | Oral-swab collection **93.6%** complete for community deaths; only 61% of SDBs fully successful; insecurity raises the odds of an unsuccessful burial **1.73× (1.47–2.03)** |
| B14 | Dean N.E., Halloran M.E., Yang Y., Longini I.M., "Transmissibility and Pathogenicity of Ebola Virus: A Systematic Review and Meta-analysis of Household Secondary Attack Rate and Asymptomatic Infection", *Clin Infect Dis* 2016 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC4845791/> | Meta-analytic finding that roughly **one quarter of Ebola infections are asymptomatic** |
| B15 | Bower H., Glynn J.R., "A systematic review and meta-analysis of seroprevalence surveys of ebolavirus infection", *Scientific Data* 2017 — <https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5283061/> | Eight contact studies; **seroprevalence in contacts with no reported symptoms 3.3% (95% CI 2.4–4.4)**, with substantial heterogeneity |

B14/B15 are **new this run** and are used for one narrow purpose only: to bound how far an
external estimate whose denominator is *infections* can be read as an estimate of this task's
denominator, *symptomatic cases* (§4.7). They bracket the asymptomatic share between ~3% and ~25%
and are too heterogeneous to support a point adjustment, which is why §4.7 applies none and
carries the mismatch as uncertainty instead.

### 1.6 This outbreak's surveillance indicators, external ascertainment estimates and context (web)

These are **not case or death counts**, with the one exception noted at the end of this section.

| # | Source | Verified content used |
|---|---|---|
| **X1** | **epiforecasts, "Estimating the current size of the 2026 DRC Bundibugyo virus outbreak: a joint Bayesian re-analysis of the McCabe et al. report"**, dev build, **data cut-off 2026-09-27** — <https://epiforecasts.io/BVDOutbreakSize/dev/>, <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/national>, <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/summary>, <https://epiforecasts.io/BVDOutbreakSize/dev/limitations>, <https://epiforecasts.io/BVDOutbreakSize/dev/lib/observations> (all fetched 2026-10-06) | **NEW and the most consequential of the run.** A real-time joint Bayesian renewal model fitted to *this* ledger (it links `INRB-UMIE/BDBV2026-Data`). Verified: the outbreak "is estimated to have caused **30% 16574–19815, 60% 14885–21957, 90% 12371–26103 infections to date**"; "Against the 8116 laboratory-confirmed cases by the cut-off **that is roughly 1.5–3.2× as many infections**, so confirmed cases are estimated to capture only a small share of the outbreak"; `p_drc` (defined on the observation-model page as "the fraction of latent symptom onsets that are ascertained and reported as suspected cases") **30% 0.478–0.575, 90% 0.344–0.785**; a `death_confirmation` probability **30% 0.432–0.544, 90% 0.305–0.730**; a **case-fatality ratio of 30% 0.46–0.51, 60% 0.42–0.54, 90% 0.37–0.59** with the denominator being infections; provincial **relative ascertainment 0.74–1.24**. And, on its own limits: ascertainment "enters the prior, not the likelihood"; the nuisance posteriors "largely track their priors"; "every estimate is a model-based extrapolation under strong assumptions, **not a measurement**" |
| **X2** | **WHO Disease Outbreak News 2026-DON618**, report date **2026-09-25** — <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618> (fetched 2026-10-06) | "**83.4% of identified contacts were successfully monitored during the previous 24 hours with 26 980 contacts seen out of 32 342** requiring follow up"; "the continuously high CFR, and especially the **continuous high rate of deaths occurring in communities**, highlights the seriousness of the disease and the persistent challenges in **timely case detection** and access to early and adequate patient care"; "**conflict, insecurity, displacement, and limited access to basic services** continue to affect outbreak control … These constraints continue to hamper **surveillance, case finding, contact tracing**, infection prevention and control, and timely access to appropriate care"; 63 health zones across seven provinces, 48 reporting in the preceding 21 days |
| **X3** | **WHO, "Second meeting of the IHR Emergency Committee on the epidemic of Ebola Bundibugyo virus disease in the Democratic Republic of the Congo — meeting report", 2026-08-28** — <https://www.who.int/news/item/28-08-2026-second-meeting-of-the-ihr-emergency-committee-on-the-epidemic-of-ebola-bundibugyo-virus-disease-in-the-democratic-republic-of-the-congo---meeting-report> (fetched 2026-10-06) | **NEW.** "Available modelling suggests that **substantial under-ascertainment may be occurring, with the true number of infections potentially three- to four-fold higher**"; "**Deaths are considered a more reliable indicator of epidemic growth, given higher relative ascertainment of fatal outcomes**"; "**only approximately 20% of BVD cases being identified through the follow up of listed contacts, and 40% of the BVD cases eventually linked to a chain of transmission**"; "the **average of 13 listed contacts per BVD case** is far lower than that observed in previous viral hemorrhagic fever outbreaks"; "some affected areas remain **outside government control or are subject to insecurity** limiting surveillance and response operations" |
| S1 | Kabasele D., Meyer E., Kabore I., et al., "Notes from the Field: Characteristics and Monitoring of the 2026 Outbreak of Ebola Disease Caused by Bundibugyo Virus — DRC, August 2026", *MMWR* 2026;75:554–556, published 2026-09-10, **indicators as of 2026-08-21** — <https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm> (fetched 2026-09-29) | "An average of **10.6 contacts were identified per confirmed case (target ≥20)**"; confirmed new cases previously identified as known contacts **15%–20% (target >90%)**; alerts investigated within 24 h **83% (target >90%)**; "**Laboratory testing was performed for 72% of validated alerts (target >90%)**"; "**59%** of confirmed Ebola deaths are occurring **outside an ETU** (target = 0%)"; "**49%** of affected health zones had at least one **SDB team** (target 100%)" |
| S2 | WHO DON 2026-DON602, 2026-05-16 — <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON602> (fetched 2026-09-29) | "a critical **four-week detection gap**"; "**a large number of community deaths has been reported potentially associated with unsafe burial practices**"; conflict "restricts the movement of surveillance teams"; contacts "lost to follow up or never identified"; 273 403 displaced persons in Ituri |
| S3 | WHO DON 2026-DON617, 2026-09-10 — <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON617> (fetched 2026-09-29) | "**85.3%** of identified contacts were successfully monitored … **21 359 contacts seen out of 24 719** requiring follow up"; insecurity/displacement "impede[s] surveillance, case investigation and contact tracing"; "restricted access to healthcare in **mining communities, informal settlements and sites for internally displaced persons**" |
| S4 | Fujiwara S., Nishiura H., *New Microbes New Infect* 2026;72:101811, 2026-07-07 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC13380055/> (fetched 2026-09-29) | R₀ from suspected **and** confirmed **3.26 (3.01–3.52)** vs **8.90 (7.17–10.87)** from confirmed only; "the actual incidence is **substantially greater than reported count**"; RT-PCR capacity "as small as **40 testing per day** by early June 2026" |
| S5 | Verheyden J.G.L., et al., medRxiv 2026.08.19.26360792 v2, 2026-09-11 (fetched 2026-09-29) | "**no zone-specific ascertainment data** with which to test this directly" — sub-national heterogeneity is unmeasured by anyone |
| S6 | Mooring E.Q., et al., *MMWR* 2026;75(22):285–289, 2026-06-11 — <https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm> (fetched 2026-09-29) | "the true number of BVD deaths that occurred through May 24, 2026, is **unknown**. Some deaths from BVD **might not have been confirmed**"; three assumed cumulative death counts spanning a 4× range |
| S7 | *Cureus* editorial, July 2026 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC13427566/> (fetched 2026-09-29) | "contact follow-up in Ituri province is only 21%". **Recorded as a conflict with X2/S3's national 83.4%/85.3%, not used**; it widens rather than moves the contact-tracing judgement |

**Abstentions and non-use, recorded.** (i) The Lancet ID recalibrated stochastic modelling study
(Ituri spillover; <https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(26)00320-8/fulltext>)
returned **HTTP 403** again this run and contributed nothing. (ii) Several fetched pages display
current case and death totals (X1 quotes 8116 confirmed at its 2026-09-27 cut-off; X2 quotes
7890/3799 at 2026-09-23). **No case or death figure was taken from any of them.** That X1's 8116
and X2's 7890/3799 match this repository's rows for those dates exactly is recorded as external
corroboration that the in-repo series *is* the national ledger — not as an input. (iii) From X1
only the **ratio** 1.5–3.2× (and its 30%/60%/90% infection quantiles, used as a ratio against its
own stated confirmed denominator) enters the arithmetic.

### 1.7 Analysis scripts (this run)

| Script | Purpose |
|---|---|
| `reasoning/code/underreporting_evidence_2026-10-06.py` | Provenance audit; validation of the previous run's anchor and of its five scrape-provisional rows; the M1 delay-adjusted CFR with the full delay / post-mortem / κ / free-delay-back-calculation battery; the M4 window decomposition; the M7 multi-stream decline test; the in-transit pool used by §4.7; the dark-indicator census; a monotonicity audit. Imports `scripts/underreporting_cfr_deconv_2026-09-15.py` **unmodified** (read only) and overrides only its three date constants, so the estimator is the vetted one driven to this week's dates |
| `reasoning/code/underreporting_nowcast_2026-10-06.py` | 400 000-draw Monte Carlo (seed 20261006). Every judgement call is a named, documented constant in its PARAMETERS block. Writes the CSV and prints the sensitivity grid reproduced in §5 |
| `reasoning/code/underreporting_selfcheck_2026-10-06.py` | **469** automated validity / coherence / schema / precision / anchor-provenance checks on the output CSV — all pass (§8) |

No file outside `forecasts/underreporting/`, `reasoning/code/` and this document was created or
modified. No `git` command was run.

---

## 2. Frame

* `forecast_date` = **2026-10-06**; information cutoff **2026-10-06T01:00Z**; nothing published
  after it is used.
* Country = **DRC** only. Other countries enter only through the spillover forecast.
* **`anchor_date` = 2026-10-02**: the latest date on or before the cutoff on which the DRC series
  reports either cumulative confirmed cases or deaths. On that date it reports both, and it is
  also the authoritative mirror frontier and the series end. `anchor` = **8442 confirmed cases,
  4080 confirmed deaths**. Re-derived independently by the self-check script from
  `data/processed/DRC_numerical_data_daily.csv`.
* **Target.** Of all true BDBV cases (by symptom onset) and deaths (by date of death) in DRC up to
  2026-10-02, whether or not ever tested, the fraction **ever** reported as a confirmed case or
  confirmed death — *including reports that arrive after the anchor*. Cases and deaths still in
  transit through the funnel are **not** underreporting here; they belong to the late-reporting task.
* **"True cases"** means symptomatic BDBV disease meeting the case definition. Asymptomatic and
  paucisymptomatic infection is deliberately excluded (see §4.7 and §7.9).

---

## 3. Evaluation of the 2026-09-29 forecast against what has since been reported

Ascertainment is never directly observed, so "evaluation" means: did the ledger's subsequent
evolution behave as that run's reasoning said it would, and were its stated premises confirmed?

| The 2026-09-29 run said | What the ledger / the literature now shows | Verdict |
|---|---|---|
| ρ_c 0.573 (90% 0.412–0.745), factor 1.75 | Not directly observable. But an external model fitted to the same ledger (X1, cut-off 2026-09-27) now exists and puts the confirmed-by-cut-off share at **1/(1.5–3.2)**, median ≈ 0.446 — **below** that run's median of 0.573, though comfortably inside its 90% interval of 0.412–0.745 | **Not falsified, but pulled down.** The interval covered the new evidence; the centre did not sit on it |
| ρ_d 0.729 (90% 0.560–0.861), factor 1.37 | X3 (2026-08-28) states independently that fatal outcomes have "**higher relative ascertainment**" — the asymmetry that run asserted is now externally corroborated for *this* outbreak. X1 at face value implies ~0.45, below the interval's floor | **Direction confirmed, level contested** |
| "the 09-23/24/25 census values (453/446/474) are **unverified** … believing them turns a series-high funnel ratio into a series low" | The mirror now carries **893/848/828** and fills the recovered cells. The scrape was the artefact; the census never halved | **Correct call, and the right handling.** It widened rather than moved, so nothing published has to be corrected |
| "p_obs = 0.4986 … the expanding-window cCFR has declined for five consecutive readings" | A **sixth** decline, to **0.4978**, but decelerating (−0.0008 vs −0.0013) | **Correct, and the drift is flattening** |
| "the outcome-resolved share resumed rising, +0.0099 to 0.7327" | **+0.0127 to 0.7454**, the largest weekly gain of the outbreak; D/(D+R) 0.6595 → 0.6483 | **Correct and strengthening** |
| "the decline is mostly real, not an ascertainment artefact" (M7) | The decline **stalled**: the 7-day case rate went 84.4 → 71.6 → 53.6 → **64.7**/day. Deaths 43.3 → 34.1 → 25.1 → **32.6**. Recoveries still rising, census roughly flat | **Half right.** No ascertainment collapse (all streams moved together, the lagging stream still rises), but the "genuine turn" reading was premature — it is oscillation again |
| "the non-circular cross-check gap widened to **0.092**, the largest in the run history … that is real structural disagreement and it belongs in the band" | The gap is now **two-sided**: inverting the identity through D4 gives ρ_d = **0.818** (above), through the new D6 gives **0.660** (below), and the mechanistic D2 build sits at **0.727**, almost exactly between them | **Resolved into a bracket.** This is the main reason the case shock could be narrowed rather than widened |
| "every measured surveillance indicator misses its target by a wide margin" | Still true, but **two of them are improving**: contacts listed per case 10.6 (S1, 08-21) → **13** (X3, 08-28); contacts requiring follow-up 24 719 (S3, 09-10) → **32 342** (X2, 09-25), **+31%** over a fortnight in which confirmed incidence *fell* | **Partly superseded** — the contact net is widening even as its yield stays poor |

**What changed as a result.** One new route (D6) built from the first external, outbreak-specific,
model-based ascertainment estimate; the analogue prior's weight cut by nearly half; D5's leg A
lowered on X3's transmission-chain finding; both ρ_d legs essentially held but widened; and the
case shock narrowed because four named uncertainties closed. §6 tabulates every move.

---

## 4. The signals

All arithmetic below is reproduced by the scripts in §1.7.

### 4.1 D1 — delay-adjusted CFR versus the BDBV benchmark (→ **cases**)

The crude CFR (0.4833) is biased **down** because 25.5% of confirmed cases still have no recorded
outcome; the naive resolved CFR is biased **up** because deaths resolve faster than discharges.
M6 states why the corrected figure is informative at all: a CFR measured on detected cases exceeds
the population CFR because the undetected are disproportionately mild. Deconvolving the
repository's own daily series against the B1 delay pmfs:

| Estimator | Adjusted CFR among **ascertained** cases |
|---|---|
| **Nishiura (M1), B1 central delays, u_T = 0.9709** | **0.4978** |
| Joint deaths+recoveries Poisson MLE at κ̂ = **0.5696** | **0.4978** (agreement to 4 dp) |
| Free-delay back-calculation, full series | 0.506 *(sd pegs the bound)* |
| … mature (06-13) — delay sd 4.11 d, **identified** | 0.510 |
| … 12 wk (07-10) | 0.519 *(sd pegs)* |
| … 9 wk (07-31) — sd 2.53 d, **identified** | 0.512 |
| … 7 wk (08-14) — sd 1.58 d, **identified** | 0.501 |
| … 5 wk (08-28) — sd 1.48 d, **identified** | 0.487 |
| … 4 wk (09-04) — sd 1.20 d, **identified** | 0.488 |
| … 3 wk (09-11) | 0.464 *(sd pegs)* |
| Delay sensitivity: fast 2.5/4.0 · onset-basis 7.5/6.8 · slow 9.0/5.0 | 0.4913 · 0.5103 · 0.5157 |
| Post-mortem-confirmation mixture φ = 0.2 / 0.35 / 0.5 | 0.4952 / 0.4933 / 0.4914 |

Diagnostics: the joint MLE now agrees with the Nishiura estimator **to four decimal places** (the
closest of the run history); κ̂ rose again (0.5513 → 0.5696); the back-calculation is identified on
**5 of 8** windows with θ ∈ **0.464–0.519** (narrowed from 0.465–0.522); and the outcome-resolved
share posted its largest weekly gain. Against: the expanding-window cCFR has declined for a
**sixth** consecutive reading (0.5084 → 0.4978), though at a decelerating rate.

→ **p_obs = 0.4978, logit-normal sd 0.200** (narrowed from 0.205; draws: median 0.498, 90%
0.416–0.579). The interval covers the crude 0.4833, the post-mortem floor 0.4914, the fast-delay
case 0.4913, the identified back-calculations 0.487–0.512 and the slow-delay ceiling 0.5157.

**p_bench — the CFR under complete ascertainment. Mean HELD at 0.370; sd widened 0.078 → 0.082.**
Draws: median 0.368, 50% [0.312, 0.425], 90% [0.240, 0.510].

The mean rests on B3g, the only ascertainment-*adjusted* BDBV CFR: 0.314 (95% CrI 0.218–0.428)
pre-intervention, with a measured ~15% under-ascertainment that, applied symmetrically to the two
primary BDBV investigations, pools them at `(39+34)/(116/0.85 + 62/0.85) = 73/209.4 = 0.349`
against their uncorrected `73/178 = 0.410`. It is held up from 0.349/0.314 by B3c's in-ETC 0.50,
by B3f's +3.8 pp/day diagnostic-delay coefficient applied to a far more delayed and insecure
setting, and by the fact that a per-case probability is properly **case-weighted** (keeping the
centre nearer the pool than the outbreak-level meta-analytic figures B3d 0.328, B3e 0.34,
B3f 0.248). The sd is **widened** because X1 now puts a current, outbreak-specific CFR *per
infection* at **0.46–0.51 (30% CrI), 0.37–0.59 (90%)** — i.e. essentially the observed
confirmed-case CFR, implying **no CFR excess at all**. X1's own limitations page says that
posterior "largely track[s]" its prior, so it does not move the mean; but it is a serious source
sitting at ≈0.485 and it belongs in the upper tail.

**Arithmetic.** With ρ the reporting rate, `p_obs = (ρ_d/ρ_c)·p_true`, so (M2 generalised)

> **ρ_c = ρ_d × p_bench / p_obs = ρ_d × 0.370 / 0.4978 = 0.7433 · ρ_d.**

The **34.5% CFR excess** over benchmark (0.4978 / 0.370 = **1.345**) is the arithmetic signature of
missing **milder** cases: a missed mild case removes a survivor from the denominator only.

→ **D1 ρ_c = 0.528, 50% [0.432, 0.635], 90% [0.314, 0.809].**

### 4.2 D1b — the same identity per 4-week window (→ **cases**)

Applying one cumulative cCFR to a 20-week ledger assumes constant ascertainment; B6 measured the
opposite. Method M4, recombined as a true-case-weighted harmonic mean (printed verbatim by the
generator):

| window | ΔC | ΔD | raw ΔD/ΔC | **p_obs,w** | ρ_c,w/ρ_d at p_bench 0.370 |
|---|---|---|---|---|---|
| 2026-05-16 … 06-12 | 726 | 156 | 0.215 | **0.2579** | 1.0000 *(clipped at 1)* |
| 2026-06-13 … 07-10 | 1138 | 512 | 0.450 | **0.4676** | 0.7913 |
| 2026-07-11 … 08-07 | 2336 | 1244 | 0.533 | **0.5668** | 0.6528 |
| 2026-08-08 … 09-04 | 2313 | 1218 | 0.527 | **0.5268** | 0.7023 |
| 2026-09-05 … 10-02 | 1920 | 946 | 0.493 | **0.4767** | 0.7761 |

Recombined: `8433 / (726/1.0 + 1138/0.7913 + 2336/0.6528 + 2313/0.7023 + 1920/0.7761) =
8433 / 11509 = **0.7327**`, against the cumulative form's 0.370/0.4978 = **0.7433** — a **1.4%
downward** correction (3.1% last run). The correction is *smaller* than last week only because the
28-day grid, which walks back from the anchor, has absorbed a fifth, very early window whose
p_obs,w of 0.2579 **clips at 1** and dilutes the harmonic penalty. That clip is a known upward
bias in this route (the earliest, least-ascertained phase is forced to ρ_c,w = ρ_d), and it is
one reason D1b is given less weight than D1. The informative content is the **profile**: the CFR
excess peaked in July and has eased monotonically since (0.5668 → 0.5268 → 0.4767). Window edges
move with the anchor, so individual `p_obs,w` values are not comparable week to week.

→ **D1b ρ_c = 0.520, 50% [0.430, 0.616], 90% [0.316, 0.749].** D1 and D1b share the same
delay/model shock draw-by-draw (the generator shifts every `p_obs,w` by the same logit deviation
as the cumulative `p_obs`), so they are coherent rather than two independent guesses.

### 4.3 D2 — community deaths, unsafe burials, the confirmed-only ledger (→ **deaths**)

ρ_d is built as **(confirmed ÷ known) × (known ÷ true)** — Gibbons' two-level pyramid (M5), where
*known/true* is **under-ascertainment** (a death that never reaches any part of the system) and
*confirmed/known* is **underreporting** (a death the system knows of but never swabs, so it never
enters the confirmed column). `underreporting_factor` in the CSV *is* Gibbons' MF.

* **confirmed/known — Beta(0.852, sd 0.072)**, mean **HELD**, sd widened from 0.070.

  The derivation is unchanged from last run and rests on S1. Deaths inside an ETU are confirmed by
  construction. Let `q = P(a known out-of-ETU death is ever confirmed)` and `a` = the ETU share of
  **known** deaths. S1's "59% of confirmed Ebola deaths are occurring outside an ETU" is a
  statement about the composition of the *confirmed* column, so
  `(1−a)q / (a + (1−a)q) = 0.59` ⟹ `a = 0.41q/(0.59 + 0.41q)`, and `confirmed/known = a + (1−a)q`:

  | q | a | confirmed/known |
  |---|---|---|
  | 0.65 | 0.311 | 0.759 |
  | 0.72 (S1's measured alert-testing rate, unshaded) | 0.334 | 0.813 |
  | **0.77 (applied)** | **0.349** | **0.850** |
  | 0.85 | 0.371 | 0.906 |
  | 0.90 | 0.385 | 0.939 |

  `q = 0.77` is S1's measured 72% of validated alerts laboratory-tested, shaded **up** by 0.05
  because the target here is *ever* confirmed (an alert untested on the day may be tested later,
  and fatal alerts attract post-mortem swabbing), and shaded **down** from anything higher by S1's
  49% SDB-team coverage and B13's 1.73× insecurity odds of burial failure. Blended 0.75/0.25 with
  the mature-response analogue 0.878 (B4's ≥0.931 strict bound, B13's 93.6% swab completion):
  `0.75 × 0.850 + 0.25 × 0.878 = 0.857`, published at **0.852**.

  **Held, not moved,** because nothing published since re-measures SDB coverage or alert testing.
  **Widened** because S1's indicators are now **six weeks old** (as of 2026-08-21 against an anchor
  of 2026-10-02), and X2 (2026-09-25) re-states "the **continuous high rate of deaths occurring in
  communities**" without putting a number on confirmation — it confirms the level rather than
  moving it.

* **known/true — Beta(0.845, sd 0.082)**, nudged down from 0.848 and widened from 0.078.

  Deaths that never generate any alert at all. *Down a little, and wider on the low side:* X2's
  continued high community-death rate and "persistent challenges in timely case detection";
  X2/X3 on conflict, insecurity and displacement hampering "surveillance, case finding, contact
  tracing", with X3 adding that "some affected areas remain outside government control"; S1's 49%
  SDB coverage (a burial team is often the route by which a community death becomes *known*, not
  merely swabbed); B10's two-thirds-outside-ETC benchmark; B3c's finding that community BDBV deaths
  escaping testing carry a 93.8% CFR, i.e. they are real deaths.
  *Limiting the move, and the reason it is small:* X3 states for this outbreak that "**Deaths are
  considered a more reliable indicator of epidemic growth, given higher relative ascertainment of
  fatal outcomes**" — the first external, outbreak-specific corroboration of the case/death
  asymmetry this task asserts; and 59% of **confirmed** deaths occur outside an ETU, which proves
  community deaths reach and pass through the system at scale rather than vanishing.
  There is still **no measurement** of this quantity anywhere, so the sd stays deliberately wide.

* Product mean `0.852 × 0.845 = 0.7199`, plus a logit-scale structural shock **widened 0.100 →
  0.105**. *Narrowing:* the census anomaly resolved and the previous anchor row confirmed
  unrevised. *Widening, and by more:* X1 implies, at face value, a death reporting rate near
  **0.45** (its CFR per infection of ≈0.485 against ≈18 200 estimated infections, against ~4 040
  confirmed at its cut-off). That implication is **derivative** — it follows from assuming the true
  CFR equals the observed one, i.e. zero CFR excess, which contradicts M6 and every BDBV benchmark
  in §1.5 — so it does not move the centre, but it is a live pessimistic tail.

→ **ρ_d = 0.727, 50% [0.657, 0.788], 90% [0.551, 0.863]** (was 0.729, 90% 0.560–0.861).

### 4.4 D3 — funnel pressure, testing backlog, contact-tracing gaps, access (shape the shocks)

*The funnel eased.* Census ÷ 7-day confirmation rate: 14.89 d (09-22, series high) → 13.70 (09-26)
→ 14.75 (09-29) → 14.38 → 14.15 → **13.07 d** (10-02). The census itself is flat to rising
(773 → 846) while confirmations recovered (56.4 → 64.7/day). Neither a jam nor a collapse.

*Contact tracing — measured again, and moving in two directions at once.* The **net is widening**:
contacts listed per confirmed case 10.6 (S1, as of 08-21) → **13** (X3, 08-28); contacts requiring
follow-up **24 719** (S3, 09-10) → **32 342** (X2, 09-25), **+31%** in a fortnight in which
confirmed incidence *fell*, so contacts per case rose substantially. Monitoring coverage is roughly
held (85.3% → **83.4%** seen in the previous 24 h). The **yield is still poor**: X3 reports "only
approximately **20%** of BVD cases being identified through the follow up of listed contacts, and
**40%** of the BVD cases eventually linked to a chain of transmission" — i.e. **60% of confirmed
cases cannot be linked to any chain at all**, which is direct evidence of missing intermediate
cases, and a harder number than S1's "15–20% previously identified as known contacts". Read with
B8b (contact tracing in a *better*-resourced DRC outbreak found 99% of case-patients with any
contacts but only 48% of those whose contacts became infected), detection remains overwhelmingly
presentation-driven. S7's "21% in Ituri" is irreconcilable with X2/S3's national figures without
both denominators and is used only to widen.

*Suspected cases never tested.* S1: **72%** of validated alerts laboratory-tested (target >90%),
**83%** of alerts investigated within 24 h. S4 gives the upstream reason for the early phase:
RT-PCR capacity "as small as 40 testing per day by early June 2026". Unchanged this run; carried
in D5's leg B and in ρ_d's Route B.

*Access and care-seeking.* X2 and X3 are the current statements: conflict, insecurity, displacement
and limited access to basic services "hamper surveillance, case finding, contact tracing"; areas
"outside government control"; 63 health zones across seven provinces, now including Sud-Ubangi and
Haut-Uélé. S2/S3 add the four-week detection gap, 273 403 displaced persons in Ituri, and
restricted healthcare access in mining communities, informal settlements and IDP sites. The in-repo
mobility README independently documents 4 357 mean daily cross-border passengers and a 44 × 44 IOM
DTM displacement matrix. None of this enters the arithmetic; it shapes the shocks.

*Still unresolvable.* No capture–recapture, no transmission-chain estimator (M3) and no
sub-national breakdown is possible from the repository: aggregate national series only, no line
list, no second overlapping list, no infector attribution. S5 confirms nobody has zone-specific
ascertainment data; X1's provincial **relative** ascertainment spread of **0.74–1.24** is the first
quantification of the heterogeneity, and it is relative, not absolute. The left-hand side of the
funnel is dark: suspected-under-investigation and cumulative-suspected-cases for **63 days**,
suspected deaths for **87 days**.

### 4.5 The M7 test — is the observed decline real, or is ascertainment collapsing?

| stream | two weeks before the anchor (2026-09-18) | at the anchor (2026-10-02) | change |
|---|---|---|---|
| confirmed cases / day (7-day) | 71.6 | **64.7** | **−9.6%** |
| confirmed deaths / day (7-day) | 34.1 | **32.6** | **−4.6%** |
| recoveries / day (a *lagging* stream) | 24.6 | **25.7** | **+4.7%** |
| suspect-isolation census | 909 | **846** | −6.9% |

Reading: all four streams move modestly and together; the lagging stream still **rises**; the
suspect census is not piling up. That is not what a reporting collapse looks like — a collapse
would drag every stream down at once and show a *rising* untested-suspect census. But the clean
decline the previous run reported has **stalled**: week-on-week case rates run 84.4 → 71.6 → 53.6
→ **64.7**/day, and the 7-day rate at the anchor was last seen at or below only four days earlier
(2026-09-28). **Conclusion: no ascertainment collapse, but no established turn either** — this is
oscillation around a slowly declining level. The consequence for this task is that D4's
"maturing-response" premise (B6: district reporting rates rise as a response matures) is again only
partly met, which is one reason D4's weight falls rather than its mean rising.

### 4.6 D4 — external analogue prior on the EVD case reporting rate (→ **cases**)

**HELD at Beta(0.608, sd 0.133)** for a sixth run, with its **weight cut 0.35 → 0.18**.

Anchors: Gignoux capture–recapture **0.26** (0.34 on the union of lists); CDC/Meltzer **0.40**;
B6's districts **0.27–0.68** in Oct 2014 rising to ≥**0.83** by Mar 2015; Scarpino 0.83; B12's
DRC-specific **0.68–0.96**; B9's 6% unrecognised symptomatic EVD as a floor-side reminder; and
B3g's species-matched **0.85 (95% CrI 0.68–0.97)** with a **serosurvey cross-check implying 0.79**.

The mean is held because D4 is by construction an **external** analogue, quasi-independent of this
outbreak's own data, and nothing external to this outbreak changed. The one argument that was
pushing it up last week has weakened: the case decline stalled (§4.5), so B6's maturation premise
is again only partly met. What changes instead is the **weight**: an external historical analogue
was carrying 0.35 only because nothing estimated ascertainment for *this* outbreak. Something now
does (§4.7).

→ **D4 ρ_c = 0.614, 50% [0.517, 0.705], 90% [0.379, 0.817].**

### 4.7 D5 and D6 — this outbreak's own funnel, and the first external estimate of its ascertainment

**D5 — the measured surveillance funnel (→ cases).** Two Gibbons-style legs:

* **leg B = P(ever confirmed | validated alert) ~ Beta(0.78, 0.07). HELD.** Anchored on S1's
  measured 72% of validated alerts laboratory-tested, shaded **up** because the target is *ever*
  reported, shaded **down** because a test performed is not the same as a result entering the
  national confirmed column and only 83% of alerts are investigated within 24 h. No new measurement.
* **leg A = P(a true symptomatic BDBV case ever becomes a validated alert / reaches care) ~
  Beta(0.76, 0.11).** LOWERED from 0.78 and widened from 0.10.
  *Down:* X3's "only approximately 20% of BVD cases being identified through the follow up of
  listed contacts, and **40% of the BVD cases eventually linked to a chain of transmission**".
  Sixty per cent of confirmed cases unlinked to any chain is direct evidence of missing intermediate
  cases.
  *Up, partially offsetting:* the contact net is measurably growing (§4.4) — 10.6 → 13 contacts
  listed per case, and +31% contacts under follow-up in a fortnight of falling incidence.
  *Bounded above:* BDBV disease is severe enough that most symptomatic cases eventually seek care,
  the in-repo alert pipeline is large (isolation census 773–938 for weeks; 3.37 pending
  investigations per confirmed case at 2026-08-04), and B9 found unrecognised symptomatic EVD equal
  to only 6% of an intensively followed contact cohort.

  → **D5 ρ_c = 0.597, 50% [0.526, 0.665], 90% [0.419, 0.752]** (was 0.612).

**D6 (NEW) — an external model-based ascertainment estimate for this outbreak (→ cases).**
X1 is a real-time joint Bayesian renewal model fitted to the same INSP/INRB-UMIE ledger this
repository mirrors, with a data cut-off of **2026-09-27**, five days before the anchor. Its
verified statement is that against its laboratory-confirmed denominator the outbreak is
"roughly **1.5–3.2×** as many infections", with the infection posterior 30% 16 574–19 815,
60% 14 885–21 957, 90% 12 371–26 103. **Only the ratio is used.**

* Multiplier `M = infections / confirmed-by-cut-off`: median `18194.5 / 8116 = 2.242`,
  90% interval **[1.5, 3.2]**. Lognormal fit: log-median 0.8074; log-sd implied by the two tails
  `(0.8074−0.4055)/1.645 = 0.244` and `(1.1632−0.8074)/1.645 = 0.216`, i.e. ≈0.230.
* **`D6_MULT_LOGSD` is set to 0.270, not 0.230**, so that D6 spans the **vintage disagreement
  inside this same modelling family** rather than only X1's own posterior: X3 (2026-08-28)
  summarised "available modelling" as "the true number of infections potentially **three- to
  four-fold** higher". Newer supersedes older, so the median is **not** moved toward it; but a 90%
  interval that excluded a WHO Emergency Committee's own stated scenario would be overconfident.
  At log-sd 0.270 the implied 90% multiplier range is **1.44–3.50×**, which reaches the bottom of
  the EC's range. The EC statement is deliberately **not** given its own route, because it is a
  summary of the same modelling family and would double-count X1.
* **Target alignment — `D6_TRANSIT_ADJ` ~ N(1.10, 0.05) truncated to [1.00, 1.20].** X1's ratio is
  (confirmed **by** the cut-off) / (infections to date); this task's target is (**ever** confirmed)
  / (true cases with **onset** by the anchor). Two corrections, both raising the ratio:
  (i) cases already onset but not yet confirmed will still be confirmed — the evidence script puts
  the in-transit pool at **5.4%** (7 d), **7.7%** (10 d) or **10.7%** (14 d) of the confirmed total
  at the anchor confirmation rate of 64.7/day; (ii) X1's "infections to date" includes people
  infected but not yet symptomatic, which an onset-based denominator excludes — roughly 2.5–3.5% at
  a ~7-day incubation. Combined `(1 + 0.054…0.107)/(1 − 0.025…0.035) = 1.08…1.15`, centred at 1.10.
  This is the **one** place where the late-reporting task's object enters this one, and only to
  translate an external quantity.
* **A third mismatch is deliberately left unadjusted.** X1's denominator is *infections*; this
  task's is *symptomatic cases*. B14 (≈25% of Ebola infections asymptomatic) and B15 (3.3%
  seroprevalence in asymptomatic contacts) bracket the asymptomatic share between ~3% and ~25% and
  are far too heterogeneous to support a point correction; moreover X1's observation model maps
  infections to onsets through an incubation convolution, which suggests its "infections" are
  already onset-bound. Any such correction would only raise D6 (fewer true *cases* than true
  *infections*), so leaving it out is the conservative choice for the case reporting rate. It is
  recorded as uncertainty §7.9, not as arithmetic.

  → **D6 ρ_c = 0.490, 50% [0.408, 0.589], 90% [0.312, 0.769].**

---

## 5. Combination, cross-check and sensitivity

400 000 Monte-Carlo draws, seed 20261006
(`reasoning/code/underreporting_nowcast_2026-10-06.py`). ρ_d is D2 alone. The five case routes are
averaged on the **logit** scale with weights **0.26 (D1) / 0.17 (D1b) / 0.18 (D4) / 0.15 (D5) /
0.24 (D6)**, plus a logit-normal structural shock (sd **narrowed 0.186 → 0.180**), clipped at ≤0.97.

| Signal | median | 50% | 90% |
|---|---|---|---|
| p_obs cumulative (M1) | 0.498 | 0.464 – 0.532 | 0.416 – 0.579 |
| p_bench (BDBV, complete ascertainment) | 0.368 | 0.312 – 0.425 | 0.240 – 0.510 |
| confirmed/known (deaths) | 0.862 | 0.809 – 0.906 | 0.718 – 0.951 |
| known/true (deaths) | 0.857 | 0.796 – 0.906 | 0.691 – 0.955 |
| D1 CFR-ratio ρ_c | 0.528 | 0.432 – 0.635 | 0.314 – 0.809 |
| D1b window-decomposed ρ_c | 0.520 | 0.430 – 0.616 | 0.316 – 0.749 |
| D4 analogue ρ_c | 0.614 | 0.517 – 0.705 | 0.379 – 0.817 |
| D5 surveillance-funnel ρ_c | 0.597 | 0.526 – 0.665 | 0.419 – 0.752 |
| **D6 external model ρ_c (new)** | **0.490** | **0.408 – 0.589** | **0.312 – 0.769** |
| **Combined ρ_c (cases)** | **0.551** | **0.491 – 0.615** | **0.408 – 0.715** |
| **ρ_d (deaths)** | **0.727** | **0.657 – 0.788** | **0.551 – 0.863** |

**Why the weights moved.** The CFR family falls 0.50 → 0.43: it is the leg most exposed to
p_bench, the single most influential assumption, and it is tied to ρ_d. D4 falls 0.35 → 0.18
because an external *historical* analogue was carrying most of the weight only while nothing
estimated ascertainment for *this* outbreak. D5 holds at 0.15. D6 enters at **0.24** — high,
because it is outbreak-specific, current (cut-off five days before the anchor), fitted to this very
ledger and estimates exactly the target quantity; but not higher, because its authors state that
ascertainment is weakly identified ("Provincial testing enters the prior, not the likelihood"),
that the nuisance posteriors "largely track their priors", and that "every estimate is a
model-based extrapolation under strong assumptions, not a measurement".

**Why the case shock narrowed.** *Closed:* (a) the isolation-census anomaly resolved as a scrape
artefact; (b) `anchor_date` = the authoritative mirror frontier = the series end, so there is no
anchor-provenance caveat; (c) the previous anchor row is unrevised and its gaps filled; (d) the
non-circular cross-check on ρ_d is **no longer one-sided**. Inverting the CFR identity through D4
gives ρ_d = `0.608 × 0.4978/0.370 = 0.818` **above** the mechanistic D2; through D6 it gives
`0.490 × 1.345 = 0.660` **below** it; D2's **0.727** sits almost exactly between them. Last week
the only available cross-check sat 0.092 above, which is why the shock was widened then.
*Opened:* the routes disagree more among themselves (D4 0.614 against D6 0.490), and the case
decline stalled — but that route dispersion is now represented **explicitly** by a weighted route
rather than implicitly by a shock, which is precisely why the shock comes down rather than up.

**Coherence of the published pair.** The realised median ratio is ρ_d/ρ_c = **1.297** against the
identity's required `p_obs/p_bench = 0.4978/0.370 = 1.345`, so the published pair implies an
*effective* complete-ascertainment CFR of `0.4978 × 0.551/0.727 = **0.377**` — within 0.007 of the
p_bench prior mean of 0.370. Last week the same calculation gave 0.392 against a 0.370 prior, i.e.
the combination was visibly *not* honouring its own benchmark. **It now does.**

**Implied corrected totals (context only — the CSV reports rates and factors, not counts).**
True cases ≈ **15 300** (90% 11 800 – 20 700) against 8442 reported, i.e. roughly **6 900
unascertained cases**; true deaths ≈ **5 620** (90% 4 730 – 7 410) against 4080 reported, i.e.
roughly **1 540 unascertained deaths**. Implied true crude CFR ≈ **0.367** against a reported
crude of 0.4833. For comparison, X1's infection median scaled from its cut-off to the anchor is
≈18 900 (18 194.5 × 8442/8116) — about 24% above this estimate and inside this estimate's own 90%
interval, while this estimate is comfortably inside X1's (12 900–27 200 on the same scaling).

**Sensitivity (all medians, from the generator's own grid):**

| Lever | Values → combined ρ_c (or ρ_d) |
|---|---|
| p_bench | 0.248 (B3f) → **0.476**; 0.286 (B3g-corrected Uganda arm) → 0.501; 0.314 (B3g adjusted) → **0.519**; 0.349 (B3g-corrected pool) → 0.540; **0.370 (applied) → 0.553**; 0.390 (previous runs) → 0.566; 0.410 (uncorrected pool) → 0.578; 0.450 → 0.603; **0.485 (X1's CFR) → 0.626**; 0.500 (B3c in-ETC) → 0.635 |
| p_obs | 0.460 → 0.568; 0.4833 (crude) → 0.557; **0.4978 → 0.550**; 0.5157 (slow delays) → 0.542; 0.540 → 0.533 |
| D6 multiplier (infections ÷ confirmed) | 1.5× → **0.608**; 2.0× → 0.561; **2.242× (applied) → 0.547**; 2.6× → 0.530; 3.2× → 0.510; **3.5× (IHR EC low end) → 0.502**; **4.0× (IHR EC high end) → 0.491** |
| D4 mean | 0.500 → 0.530; 0.550 → 0.539; **0.608 → 0.549**; 0.700 → 0.568; 0.790 (B3g serosurvey) → 0.589; 0.850 (B3g headline) → **0.606** |
| D6 weight | 0.00 → **0.564**; 0.12 → 0.558; **0.24 → 0.551**; 0.35 → 0.544; 0.50 → **0.533** |
| confirmed/known → ρ_d | 0.813 (Route B at q = 0.72) → **0.696**; **0.852 → 0.730**; 0.878 (two runs ago) → 0.752; 0.930 → 0.797 |
| known/true → ρ_d | 0.760 → **0.654**; 0.800 → 0.689; **0.845 → 0.728**; 0.880 → 0.758; 0.910 → 0.784 |

Note that the whole span of the EC's "three- to four-fold" scenario, applied through D6 alone,
moves the combined median only from 0.551 to 0.491–0.502 — because four other routes hold it up.
A reader who believes that scenario outright should read the combination at a D6 weight of 0.50
*and* a 3.5× multiplier, which is below this CSV's `lo80`.

---

## 6. What changed versus the 2026-09-29 run

| Quantity | 2026-09-29 | 2026-10-06 | Why |
|---|---|---|---|
| anchor_date / values | 2026-09-26, 8067 / 3901 (scrape-supplied) | **2026-10-02, 8442 / 4080 (mirror-carried)** | Ledger; and the anchor is now the authoritative frontier |
| p_obs | 0.4986 (logit sd 0.205) | **0.4978 (sd 0.200)** | 6th consecutive cCFR decline but decelerating; joint MLE agrees to 4 dp; κ̂ 0.5513 → 0.5696; resolved share +0.0127 (largest ever); 5/8 back-calc windows identified |
| p_bench | 0.370 (sd 0.078) | **0.370 (sd 0.082)** | Mean held (no new BDBV CFR evidence). Widened: X1 posts a CFR per infection of 0.46–0.51 for this outbreak, implying no CFR excess — prior-driven by its authors' own account, so upper tail only |
| confirmed/known | 0.852 (sd 0.070) | **0.852 (sd 0.072)** | Held; widened for the 6-week staleness of S1's indicators |
| known/true | 0.848 (sd 0.075… 0.078) | **0.845 (sd 0.082)** | Nudged down on X2/X3's community-death and access findings; held up by X3's explicit "higher relative ascertainment of fatal outcomes" |
| ρ_d shock | 0.100 | **0.105** | Census anomaly closed (narrows) but X1's face-value ρ_d ≈ 0.45 is a live pessimistic tail (widens more) |
| **ρ_d** | 0.729, 90% 0.560–0.861, factor 1.37 | **0.727, 90% 0.551–0.863, factor 1.38** | Essentially held; the new evidence about under-ascertainment is overwhelmingly about *cases*, and X3 says so explicitly |
| D4 | 0.608 (sd 0.133), weight 0.35 | **held 0.608, weight 0.18** | Mean held (external analogue, nothing external changed; the stalled decline weakens the maturation argument). Weight cut because the outbreak now has its own estimate |
| D5 leg A | 0.78 (sd 0.10) | **0.76 (sd 0.11)** | X3: only 40% of cases ever linked to a transmission chain; offset by the measurably widening contact net (10.6 → 13 per case; +31% contacts under follow-up) |
| **New route D6** | — | **0.490, weight 0.24** | X1 — the first external, outbreak-specific, model-based ascertainment estimate, fitted to this ledger, cut-off 2026-09-27 |
| Route weights | 0.30 / 0.20 / 0.35 / 0.15 | **0.26 / 0.17 / 0.18 / 0.15 / 0.24** | CFR family 0.50 → 0.43; D4 0.35 → 0.18; D6 new at 0.24 |
| Case shock | 0.186 | **0.180** | Four named uncertainties closed; route dispersion now explicit rather than implicit |
| **ρ_c** | 0.573, 90% 0.412–0.745, factor 1.75 | **0.551, 90% 0.408–0.715, factor 1.81** | D6 pulls down and takes weight from D4; D1/D1b roughly unchanged |
| New sources | M7, B3g, S1–S7 | **X1** (epiforecasts), **X2** (DON618), **X3** (IHR EC 2nd meeting), **B14/B15** (asymptomatic-fraction bracket) | §1.5–§1.6 |

**Direction of travel.** The case median fell again (0.573 → 0.551; factor 1.75 → **1.81**) and the
case band **narrowed** (90% width 0.333 → 0.307) for the first time in four runs. That combination
— centre down, band tighter — is what happens when a new, directly relevant measurement arrives
that sits inside the old interval but below its centre, while several *provenance* uncertainties
are simultaneously retired. The death estimate barely moved (0.729 → **0.727**) and widened
slightly, because the week's new evidence is overwhelmingly about cases and because the only
authoritative statement about deaths (X3) **supports** the level this analysis already had.

**Correction of a claim in the previous run.** §6 of the 2026-09-29 document asserted that "the
case interval is much wider" than the death interval on the reporting-rate scale. That comparison
is scale-dependent and this run it reverses: the 90% reporting-rate spans are now cases **0.307**
and deaths **0.312**, nearly equal, because a distribution centred higher maps the *same* relative
spread onto a *wider* absolute band. The meaningful comparison for an under-ascertainment estimate
is relative, and on the factor scale the case interval remains clearly wider: **1.40–2.45**
(a 1.75× span) against **1.16–1.81** (a 1.56× span). The self-check now tests the relative version
and prints both.

---

## 7. Main uncertainties

1. **p_bench remains the single most influential assumption.** Its supported range is 0.248 (B3f)
   to 0.50 (B3c in-ETC) — and now arguably to 0.59 if X1's CFR posterior is taken literally —
   moving ρ_c from **0.476** to **0.635**. B3g is the best available anchor (species-matched,
   explicitly ascertainment-adjusted) but it is one paper on one 130-case outbreak.
2. **X1 is weakly identified by its own account.** Its ascertainment "enters the prior, not the
   likelihood"; the nuisance posteriors "largely track their priors"; and its case prior is
   Normal(logit(0.75), 1.0), i.e. centred *above* this analysis, while its posterior came out
   *below* it — which is informative (the data moved it) but not a measurement. Its weight of 0.24
   is a judgement; at weight 0 the answer is 0.564 and at 0.50 it is 0.533.
3. **X1 and this analysis disagree structurally about deaths.** X1's CFR per infection of ≈0.485
   equals the observed confirmed-case CFR, which forces ρ_d ≈ ρ_c and implies ρ_d ≈ 0.45 — below
   this CSV's `lo90` of 0.551. That structure contradicts M6 and every BDBV benchmark in §1.5, and
   X3 contradicts it directly ("higher relative ascertainment of fatal outcomes"), so it is carried
   as a tail and not as a centre. **If X1's CFR is right, the death metric here is too optimistic
   by about a third.**
4. **The IHR Emergency Committee's "three- to four-fold" scenario (X3, 2026-08-28) lies below this
   CSV's 90% interval for cases** (it corresponds to a factor of roughly 2.7–3.6 against this CSV's
   `hi90` of 2.45). It is hedged ("may", "potentially"), six weeks old, about *infections*, and
   superseded by the same modelling family's current 1.5–3.2×. D6's log-sd was widened to 0.270
   specifically so that the *route* reaches 3.5×; the *combination* does not, because four other
   routes hold it up. This is the single most consequential place where a reader could reasonably
   disagree with the published band.
5. **S1's surveillance indicators are single-source and now six weeks old** (as of 2026-08-21).
   They are load-bearing for both ρ_d legs and for D5's leg B. Sensitivity: confirmed/known 0.878 →
   ρ_d **0.752**; 0.930 → **0.797**; 0.813 → **0.696**.
6. **q, the probability that a known out-of-ETU death is ever confirmed, is a judgement.** Taking
   S1's 72% unshaded gives confirmed/known = 0.813 and ρ_d = **0.696**; the applied 0.77 gives
   0.850 and ρ_d = 0.730.
7. **known/true for deaths has no measurement anywhere.** It rests on B10, S1's 49% SDB coverage,
   X2/X3's access statements and a deliberately wide Beta(0.845, 0.082). Sensitivity: 0.760 →
   ρ_d **0.654**; 0.910 → **0.784**.
8. **The epidemic's direction is unsettled again.** The previous run's "genuine turn" did not hold
   (53.6 → 64.7 cases/day). §4.5 finds no ascertainment collapse, but a simultaneous, proportionate
   fall in *both* case and death confirmation would be indistinguishable from a real decline in a
   national aggregate.
9. **"True cases" excludes asymptomatic infection, and the asymptomatic share is wildly uncertain**
   — B14 ≈25% of infections, B15 3.3% seroprevalence among asymptomatic contacts. This matters only
   for reading X1's infection-denominated ratio into this task's case-denominated target (§4.7);
   no correction was applied, which is the conservative direction for the case reporting rate.
10. **Between-district heterogeneity is barely measured.** S5 states nobody has zone-specific
    ascertainment data; X1's provincial *relative* ascertainment spread of 0.74–1.24 is the first
    quantification and is relative only. A national ρ_c of 0.551 is equally consistent with a
    uniform 0.551 and with 0.75/0.37 across served and insecure zones.
11. **Delay pmfs are Zaire-ebolavirus, West-Africa-2014 parameters (B1)** applied to a report-date
    series for a different species in a different health system. The free-delay back-calculation
    again prefers a delay *mean of about one day*, which would put p_obs at the crude 0.4833
    (→ ρ_c **0.557**). The B1-based 0.4978 is retained because a one-day case→death reporting delay
    is implausible clinically and more likely reflects cases and deaths being published from the
    same SitRep row.
12. **Backfill and permanent undercount remain entangled**, and this run makes the entanglement
    explicit by using the in-transit pool inside `D6_TRANSIT_ADJ`. If the real onset→confirmation
    lag is much longer than 7–14 days, D6 is too low and the case median too pessimistic.
    Quantifying the transit portion is the *late-reporting* task, not this one.
13. **D1b's first window clips at ρ_c,w = ρ_d**, forcing the earliest and least-ascertained phase
    to the same ascertainment as deaths and biasing that route **up**. The clip is a property of
    the vetted M4 implementation; it is why D1b carries less weight than D1.
14. **No capture–recapture or transmission-chain estimator is possible** on the 2026 data. B8b,
    B12 and M3 enter as external priors, never as estimators applied to this outbreak.
15. **Source-verification instability persists.** The Lancet ID page returned HTTP 403 again;
    several X1 sub-pages 404 or truncate and had to be reached by different paths; B3a's
    suspected/confirmed/probable breakdown remains internally inconsistent by one across fetches.
    Any single quoted benchmark digit should be treated as provisional.

---

## 8. Self-check

`reasoning/code/underreporting_selfcheck_2026-10-06.py` — **469 / 469 checks pass** (exit 0).
Specifically confirmed:

* **Header matches exactly**
  `forecast_date,anchor_date,country,metric,quantity,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90`
  — 24 columns, **no `horizon` and no `days_from_anchor`**.
* **Exactly 6 data rows**; `country` = `DRC` on every row; the six metric × quantity combinations
  each appear exactly once; `forecast_date` = 2026-10-06 and `anchor_date` = 2026-10-02 on all six.
* **`reporting_rate` ∈ (0,1] on every row and every column** (min 0.408, max 0.863);
  **`underreporting_rate` ∈ [0,1)** (min 0.137, max 0.592);
  **`underreporting_factor` ≥ 1** (min 1.16, max 2.45).
* **Per metric the three quantities are the same distribution under the monotone transforms, for
  the median and every bound.** Checked column by column with the bounds swapped:
  `underreporting_rate[loX] = 1 − reporting_rate[hiX]` and
  `underreporting_factor[hiX] = 1 / reporting_rate[loX]`, within rounding. This holds exactly
  because rounding is applied **once**, to `reporting_rate`, and the other two rows are derived
  from those rounded values.
* **Ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90`** on all six rows.
* **Precision**: rates to 3 decimals, factor to 2 decimals, on every cell.
* **Anchor provenance**: `anchor_date` = 2026-10-02 is re-derived independently from
  `data/processed/DRC_numerical_data_daily.csv` as the last date on or before the cutoff reporting
  cases or deaths, and the anchor values 8442 / 4080 are re-read from that file.
* **Case/death asymmetry is in the stated direction and justified** (§4.3, §4.7, X3): the case
  reporting-rate median is below the death one, the case factor exceeds the death factor, and the
  case 90% interval is **relatively** wider (1.75× span against 1.56×) — the absolute
  reporting-rate spans are nearly equal (0.307 vs 0.312), for the scale reason set out in §6.
* **Every CSV value is traceable**: the three scripts in §1.7 reproduce the file end to end from
  `data/processed/` plus the named parameter constants, each documented in the generator's
  PARAMETERS block and in §4 above.
* **Every current-outbreak case and death figure traces to an in-repo file**; every web input is
  cited in §1.4–§1.6 with a URL and a fetch date, and no web source supplied a case or death count
  that enters any calculation.
