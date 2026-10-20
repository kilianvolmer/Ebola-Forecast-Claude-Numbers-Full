# Underreporting (ascertainment) nowcast — 2026 Bundibugyo Ebola outbreak, DR Congo

**forecast_date:** 2026-10-20  **Information cutoff:** 2026-10-20T01:00Z
**Output CSV:** `forecasts/underreporting/2026-10-20_full.csv` — **6 rows** = 1 country × 2 metrics × 3 quantities
**Prior run (used as a prior, explicitly scored and revised, not copied):**
`reasoning/2026-10-13_underreporting-full.md` / `forecasts/underreporting/2026-10-13_full.csv`
**`prior_forecasts/` is not mounted in this session** (`ls prior_forecasts` → no such directory), so the
previous forecast was read from the repository itself; §3 scores it against what the ledger and the
literature now show.

This is a **present-state nowcast of the permanent undercount** — the share of true cases and deaths
that is **never** reported as confirmed — keyed to `anchor_date`. It is **not** the late-reporting /
backfill estimate (reports that will arrive later; that is the separate late-reporting task), and
**not** a +1..+4-week forecast of counts, regime or spillover. There are no horizon columns.

**Headline.** DRC, anchored 2026-10-18 at **9552 confirmed cases / 4602 confirmed deaths**:
case reporting rate **0.545** (90% 0.401–0.709), underreporting factor **1.83** (90% 1.41–2.49);
death reporting rate **0.710** (90% 0.532–0.850), underreporting factor **1.41** (90% 1.18–1.88).
Both medians are within 0.001 of last week's. **That stability is a result, not an omission**: the
week produced no new external surveillance measurement, the ledger's own ascertainment diagnostics
moved by less than a percentage point, and the one genuinely new piece of evidence — the
authoritative mirror catching up with and exactly confirming last week's scrape-supplied anchor —
is epistemic and lands in the spread, not the centre (§3, §6).

---

## 1. Sources

### 1.1 In-repository — the only source of current-outbreak case and death figures

| File | What is used |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC national daily cumulative **confirmed cases / confirmed deaths / recovered / suspected cases / suspected deaths / suspected-in-isolation / suspected-under-investigation**, 2026-05-14 → **2026-10-18** |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance. Three layers: (i) the `INRB-UMIE/BDBV2026-Data` GitHub per-indicator CSVs mirroring the INSP RDC daily SitReps — **authoritative**, this run running to **2026-10-16** for cases (9415), deaths (4536), recovered (2522) and isolation (916); (ii) `insp_gap_fallbacks` SitRep-grid scrapes — **21 entries**, of which **2026-10-15, 2026-10-17 and 2026-10-18** are the live ones; (iii) `insp_parser_preferred_overrides` on 2026-08-08 and 2026-08-25. The standing `insp_fallback` entry (**2026-10-18, SitRep n°157**, <https://insp.cd/sitrep-n157-mve-bdbv-18-10-2026/>) supplied the anchor row |
| `data/processed/outdated_INSP_reports.csv` | Superseded-SitRep ledger, **5 entries, unchanged again** (newest move still 2026-10-05, the n°140 → n°141 replacement on 2026-10-01, a pre-anchor row that is mirror-carried) |
| `data/processed/README_bdbv2026_mobility_data.md` | Context only for the access/mobility channel (7 DRC health zones with a Uganda point of entry, 4 357 mean daily passengers; a 44 × 44 IOM DTM displacement history for Ituri/Nord-Kivu). Contains no case or death figure and enters no arithmetic |

**No current-outbreak case or death count in this document comes from the web.** Web sources supply
(a) methods, (b) historical benchmarks, (c) this outbreak's surveillance-performance indicators and
qualitative response context, and (d) existing external ascertainment estimates, all of which the
task explicitly permits. Each is cited below with a URL and the date it was fetched (**all web
sources fetched 2026-10-20** unless the row says otherwise).

### 1.2 Data-quality findings this run — the scrape layer was tested against the mirror and passed

Verified by `reasoning/code/underreporting_evidence_2026-10-20.py` §1–§2 (printed output reproduced
in the bullets below).

**(a) The mirror advanced six days, from 2026-10-06 to 2026-10-16.** All four live indicators now
run to 2026-10-16 (C 9415, D 4536, R 2522, I 916).

**(b) The previous run's anchor row is now mirror-carried, with identical values.** 2026-10-10 was
*scrape-supplied* when the 2026-10-13 forecast was keyed to it; it is no longer in the metadata's
fallback set, and the repository carries **C 8978, D 4336, R 2356, I 945** — exactly what that run
published, in all four columns. The standing caveat of the last four runs has therefore been
*tested on the exact row it applied to*, and passed.

**(c) The only mirror-vs-scrape conflict in the whole October window is one case in 9066.**
`github_parser_conflicts` records 2026-10-11: mirror **9066**, scrape **9065**, resolved
`github_retained` — a 0.011% discrepancy. The parser's catastrophic failure mode (cases=`4`,
deaths=`2`) did **not** recur on any date after 2026-10-08.

**(d) No value anywhere in the series was revised.** The only structural change to pre-anchor data
is that a previously missing date, **2026-10-03**, was **filled in** by the mirror (C 8544, D 4114,
R 2229, I 824). That matters for one diagnostic only: last run's 7-day case rate at its anchor
(65.1/day) was computed across an interpolated 10-03; recomputed on the now-complete series it is
62.0/day. No published quantity of that run depended on it.

**(e) This run's anchor is again a scrape row, but a mild one.** 2026-10-17 and 2026-10-18 sit two
days past the frontier; both returned plausible, monotone values for all four indicators. Their
implied increments (**68.5 cases/day, 33.0 deaths/day**) match the mirror-carried fortnight before
them (**69.5, 32.6**) at **0.99×** and **1.01×**. All three cumulative series remain monotone
non-decreasing. 2026-10-07 and 2026-10-08 remain blank for cases and deaths (their `4`/`2` scrapes
were correctly dropped), so neither can be the anchor and neither enters the series.

**(f) External corroboration of the ledger, recorded but not used as input.** Three independent
consumers of the same national data quote totals that match the repository exactly at matching
dates: WHO AFRO's external situation report 21 (data as of 2026-10-04) quotes 8 603 / 4 148, and the
repository carries 8603 / 4148 on that date; the UK Health Security Agency's week-41 monitoring page
(published 2026-10-15) quotes 9 066 / 4 381 as of 2026-10-11, and the repository carries 9066 / 4381;
X1 quotes "8978 laboratory-confirmed cases" at its 2026-10-10 cut-off, and the repository carries
8978. **There is no disagreement to report between the series and any external source this week,
and no count was taken from any of them.**

### 1.3 What the ledger says about itself, at the anchor

| Indicator | Value (2026-10-18) | Prior run (anchor 2026-10-10) |
|---|---|---|
| anchor confirmed cases / deaths | **9552 / 4602** | 8978 / 4336 |
| crude CFR | 4602 / 9552 = **0.4818** | 0.4830 |
| outcome-resolved share (D+R)/C | (4602 + 2550)/9552 = **0.7487** | 0.7454 |
| deaths / resolved outcomes D/(D+R) | 4602 / 7152 = **0.6435** | 0.6479 |
| suspect-isolation census | **937** | 945 |
| funnel ratio (census ÷ 7-day confirmation rate) | **13.50 d** | 15.24 d (recomputed on the now-complete series) |
| 7-day rates | **69.4 cases/day, 31.6 deaths/day** | 62.0 / 31.7 (recomputed) |
| incremental CFR, last 7 / 14 / 21 / 28 d | **0.4547 / 0.4784 / 0.4721 / 0.4783** | 0.487 / 0.478 / 0.488 / 0.484 |
| `national_cumulative_suspected_cases` | 270 (2026-08-04) | dark **77 days** |
| `national_cumulative_suspected_deaths` | 91 (2026-07-11) | dark **101 days** |
| `national_suspected_cases_under_investigation` | 13 393 (2026-08-04) | dark **77 days**; 13 393/3973 = **3.37** pending investigations per confirmed case at that date |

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

Unchanged from the 2026-10-13 run; a targeted search this week found **no new BDBV CFR study, no
serosurvey and no capture–recapture analysis for this outbreak**. Reproduced because each is
load-bearing somewhere below.

| # | Source | Verified content |
|---|---|---|
| B3g | de Padua B., Akhmetzhanov A.R., "Estimated Transmissibility and Case Fatality Rate of Bundibugyo Virus, Uganda, 2007", *Emerg Infect Dis* 2026;**32(10)** — <https://wwwnc.cdc.gov/eid/article/32/10/26-1175_article> (fetched 2026-09-29) | The only **ascertainment-adjusted** BDBV CFR: **31.4% (95% CrI 21.8–42.8)** pre-intervention, **25.1% (16.3–34.6)** post; ~**15%** of cases under-ascertained; a serosurvey cross-check implying **21.0%** of symptomatic infections unascertained (reporting rate 0.79); R_t 1.55 → 0.50 |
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
*infections* can be read as an estimate of this task's denominator, *symptomatic cases* (§4.7). They
bracket the asymptomatic share between ~3% and ~25% and are too heterogeneous to support a point
adjustment, which is why §4.7 applies none and carries the mismatch as uncertainty.

### 1.6 This outbreak's surveillance indicators, external ascertainment estimates and context (web)

| # | Source | Verified content used |
|---|---|---|
| **X1** | **epiforecasts, "Estimating the current size of the 2026 DRC Bundibugyo virus outbreak"**, dev build — <https://epiforecasts.io/BVDOutbreakSize/dev/>, <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/national>, <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/summary> (all fetched 2026-10-20) | **Re-read this run. The page was UPDATED on 2026-10-16 but its DATA CUT-OFF is still 2026-10-10 — eight days behind this run's anchor**, against zero lag last run. Verified this vintage: infections to date, reported and unreported, **30% 18 406–21 567, 60% 16 546–23 965, 90% 14 028–29 258**; "**8978 laboratory-confirmed cases by the cut-off**"; "**roughly 1.6–3.3× as many infections**"; `p_drc` 30% **0.508–0.616**, 60% 0.455–0.686, 90% **0.372–0.824**; `death_confirmation` 30% **0.414–0.512**, 60% 0.368–0.572, 90% **0.299–0.705**; structural case-fatality ratio **48.9% (90% CrI 38.6–60.0%)**; and **new this vintage**, a **delay-corrected confirmed-case CFR of 46.5% (90% CrI 42.7–50.6%)** against a naive confirmed ratio of 48.3%. **Also new: a disclosed convergence warning — "worst R-hat 1.04", "lowest bulk effective sample size 43".** Limitations, re-verified: "**Provincial testing enters the prior, not the likelihood**"; most posteriors "**largely track those priors**"; "**every estimate is a model-based extrapolation under strong assumptions, not a measurement**" |
| **X4** | **WHO Disease Outbreak News 2026-DON619**, report date **2026-10-08** — <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON619> (fetched 2026-10-13, re-checked 2026-10-20 as still the current DON) | "**264 of the 372 reported deaths occurred in communities and 108 in treatment centres**" (264/372 = **0.710**; the Description section reports **379 confirmed deaths** over the same interval, an unexplained 7-unit gap). Contact follow-up **87.6% (16 Sep) → 74.7% (25 Sep) → 82.0% (27 Sep) → 80.4% with 23 741 of 29 535 contacts reached as of 4 Oct**, against an **85% target**; "a persistent gap in the ability to monitor exposed people consistently throughout the **21-day follow-up period**"; "Confirmed cases have now been identified in **64 health zones across seven provinces**"; deaths outside treatment centres "continues to point to **delays in identifying illness and reaching appropriate care**". Risk: **very high** in DRC |
| **X6** | **WHO AFRO, "EBOLA BUNDIBUGYO VIRUS DISEASE OUTBREAK … Weekly External Situation Report 21, Data as of 04 October 2026"** — <https://www.afro.who.int/countries/democratic-republic-of-congo/publication/ebola-bundibugyo-virus-disease-outbreak-5> (fetched 2026-10-20) | **NEW this run, and used for one thing only: geographic concentration.** "bringing the total number affected since the start of the outbreak to **64 health zones across seven provinces**"; **Ituri accounts for 75.0% of cumulative confirmed cases**. The page also displays cumulative counts; **no count from it enters any arithmetic** (§1.2f records only that they match the repository). It carries **no** contact-tracing, alert-testing or community-death indicator, and no situation report with a later data date exists as of the cutoff |
| **X5** | Kenya Ministry of Health / WHO — first imported BVD case confirmed **2026-10-06** (<https://www.kenyanews.go.ke/who-supports-kenyas-response-to-first-imported-bundibugyo-virus-case/>, fetched 2026-10-13); **WHO AFRO, "WHO supports Kenya's Ebola response as third case is found early in quarantine", 2026-10-16** (<https://www.afro.who.int/countries/kenya/news/who-supports-kenyas-ebola-response-third-case-found-early-quarantine>, fetched 2026-10-20) | **Qualitative only, n small.** The index case became symptomatic in DRC, travelled by road via Beni to Kampala and flew to Nairobi, and was confirmed only after death abroad — one concrete instance of a symptomatic BDBV case moving across DRC without entering its confirmed column. The later Kenyan cases were found *in quarantine at the destination*, which is evidence about Kenya's response, not DRC's. **No count from these sources enters any arithmetic**; they shade and widen D5's leg A and do not move it this run |
| **X3** | WHO, "Second meeting of the IHR Emergency Committee …", **2026-08-28** — <https://www.who.int/news/item/28-08-2026-second-meeting-of-the-ihr-emergency-committee-on-the-epidemic-of-ebola-bundibugyo-virus-disease-in-the-democratic-republic-of-the-congo---meeting-report> (fetched 2026-10-06; a search on 2026-10-20 again found **no third EC meeting**, so this remains the EC's current statement, now eight weeks old) | "Available modelling suggests that **substantial under-ascertainment may be occurring, with the true number of infections potentially three- to four-fold higher**"; "**Deaths are considered a more reliable indicator of epidemic growth, given higher relative ascertainment of fatal outcomes**"; "**only approximately 20% of BVD cases being identified through the follow up of listed contacts, and 40% of the BVD cases eventually linked to a chain of transmission**"; "the **average of 13 listed contacts per BVD case**"; "some affected areas remain **outside government control**" |
| **X2** | WHO DON 2026-DON618, 2026-09-25 (fetched 2026-10-06) | "**83.4%** of identified contacts were successfully monitored … **26 980 contacts seen out of 32 342**"; "the continuously high CFR, and especially the **continuous high rate of deaths occurring in communities**, highlights … the persistent challenges in **timely case detection**"; "**conflict, insecurity, displacement, and limited access to basic services** continue to affect outbreak control" |
| S1 | Kabasele D., Meyer E., Kabore I., et al., *MMWR* 2026;75:554–556, published 2026-09-10, **indicators as of 2026-08-21** — <https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm> (fetched 2026-09-29) | "An average of **10.6 contacts were identified per confirmed case (target ≥20)**"; new cases previously identified as known contacts **15%–20% (target >90%)**; alerts investigated within 24 h **83%**; "**Laboratory testing was performed for 72% of validated alerts (target >90%)**"; "**59%** of confirmed Ebola deaths are occurring **outside an ETU** (target = 0%)"; "**49%** of affected health zones had at least one **SDB team**". **Now eight weeks old** |
| S2 | WHO DON 2026-DON602, 2026-05-16 (fetched 2026-09-29) | "a critical **four-week detection gap**"; "**a large number of community deaths** … potentially associated with unsafe burial practices"; 273 403 displaced persons in Ituri |
| S3 | WHO DON 2026-DON617, 2026-09-10 (fetched 2026-09-29) | "**85.3%** … **21 359 contacts seen out of 24 719**"; restricted healthcare access in "mining communities, informal settlements and sites for internally displaced persons" |
| S4 | Fujiwara S., Nishiura H., *New Microbes New Infect* 2026;72:101811 (fetched 2026-09-29) | R₀ from suspected **and** confirmed **3.26** vs **8.90** from confirmed only; "the actual incidence is **substantially greater than reported count**"; RT-PCR capacity "as small as **40 testing per day** by early June 2026" |
| S5 | Verheyden J.G.L., et al., medRxiv 2026.08.19.26360792 v2 (fetched 2026-09-29) | "**no zone-specific ascertainment data** with which to test this directly" |
| S6 | Mooring E.Q., et al., *MMWR* 2026;75(22):285–289 (fetched 2026-09-29) | "the true number of BVD deaths … is **unknown**. Some deaths from BVD **might not have been confirmed**" |
| S7 | *Cureus* editorial, July 2026 (fetched 2026-09-29) | "contact follow-up in Ituri province is only 21%". **Recorded as a conflict with X2/X4/S3's national figures, not used**; it widens rather than moves |

**Abstentions and non-use, recorded this run.**
(i) A preprint that would be directly on point — "Active Case Finding, Surveillance Cascade and
Response Bottlenecks During the 2026 Bundibugyo Virus Disease Outbreak in the DRC", preprints.org
202609.0256, posted 2026-09-03 — **could not be retrieved**: both
<https://www.preprints.org/manuscript/202609.0256> and its `/v1` page returned **HTTP 403**. Its
cascade figures are therefore **unverified and unused**; it is recorded as a known gap (§7.16).
(ii) No new WHO Disease Outbreak News has been published since DON619; no third IHR Emergency
Committee meeting exists; no WHO AFRO external situation report later than no.21 (data as of
2026-10-04) exists as of the cutoff; no new MMWR. **No surveillance-performance indicator was
re-measured anywhere this week.**
(iii) The UK Health Security Agency's week-41 outbreaks-under-monitoring page (published 2026-10-15)
and WHO AFRO's 2026-10-19 PDX press release were read for qualitative context only; the former
quotes counts that match the repository (§1.2f) and the latter contains none.
(iv) From X1 only the **ratio** (and its 30%/90% infection quantiles, read against its own stated
confirmed denominator) enters the arithmetic; its delay-corrected CFR enters only as a **control**
on p_obs, never as a value.
(v) X4's "264 of 372" remains a **composition indicator** (a share), exactly as S1's "59%" was; no
count from it enters any arithmetic.

### 1.7 Analysis scripts (this run)

| Script | Purpose |
|---|---|
| `reasoning/code/underreporting_evidence_2026-10-20.py` | Provenance audit (mirror frontier, the three live scrape rows, the retrospective validation of the rows the mirror has since absorbed, the conflict ledger, the superseded-SitRep ledger); validation of the previous run's anchor; the M1 delay-adjusted CFR with the full delay / post-mortem / κ / free-delay-back-calculation battery **plus a mirror-frontier re-run as a provenance control**; the M4 window decomposition; the M7 multi-stream test; the funnel ratio; the in-transit pool used by §4.7; the dark-indicator census; a monotonicity audit. Imports `scripts/underreporting_cfr_deconv_2026-09-15.py` **unmodified** (read only) and overrides only its three date constants, so the estimator is the vetted one driven to this week's dates |
| `reasoning/code/underreporting_nowcast_2026-10-20.py` | 400 000-draw Monte Carlo (seed 20261020). Every judgement call is a named, documented constant in its PARAMETERS block; the ρ_d leg-1 mapping is a named function of (s, q). **Writes the CSV** and prints the sensitivity grid reproduced in §5 |
| `reasoning/code/underreporting_attrib_2026-10-20.py` | Attribution: re-runs the identical combination under last run's parameters on last run's data, last run's parameters on **this** run's data, and this run's parameters on this run's data, plus one-at-a-time parameter swaps — so the (tiny) move between the two publications can be split into data and judgement (§6) |
| `reasoning/code/underreporting_selfcheck_2026-10-20.py` | **913** automated validity / coherence / schema / precision / provenance checks on the output CSV — all pass (§8). It re-derives `anchor_date` and the anchor values from `data/processed/` **without importing the generator**, and additionally checks the anchor against the metadata's SitRep entry and the previous anchor row for revision |

Run with `/usr/bin/python3.13` (the interpreter on this host carrying numpy). No file outside
`forecasts/underreporting/`, `reasoning/code/` and this document was created or modified. No `git`
command was run.

---

## 2. Frame

* `forecast_date` = **2026-10-20**; information cutoff **2026-10-20T01:00Z**; nothing published after
  it is used.
* Country = **DRC** only. Other countries enter only through the spillover forecast. (The Kenyan
  cases X5 are used only as qualitative evidence about *DRC* case detection.)
* **`anchor_date` = 2026-10-18**: the latest date on or before the cutoff on which the DRC series
  reports either cumulative confirmed cases or deaths. On that date it reports both, and it is also
  the series end. `anchor` = **9552 confirmed cases, 4602 confirmed deaths**. Re-derived
  independently by the self-check script from `data/processed/DRC_numerical_data_daily.csv`.
* **Target.** Of all true BDBV cases (by symptom onset) and deaths (by date of death) in DRC up to
  2026-10-18, whether or not ever tested, the fraction **ever** reported as a confirmed case or
  confirmed death — *including reports that arrive after the anchor*. Cases and deaths still in
  transit through the funnel are **not** underreporting here; they belong to the late-reporting task.
* **"True cases"** means symptomatic BDBV disease meeting the case definition. Asymptomatic and
  paucisymptomatic infection is deliberately excluded (see §4.7 and §7.10).

---

## 3. Evaluation of the 2026-10-13 forecast against what has since been reported

Ascertainment is never directly observed, so "evaluation" means: did the ledger's subsequent
evolution behave as that run's reasoning said it would, and were its stated premises confirmed?
This week is unusually informative on that question, because the authoritative mirror advanced past
that run's anchor.

| The 2026-10-13 run said | What the ledger / the literature now shows | Verdict |
|---|---|---|
| "the anchor row is **scrape-provisional**; three checks defuse it but the caveat returns" (and both shocks were widened partly for it) | The mirror advanced to 2026-10-16, so that row is now **mirror-carried with identical values in all four columns** (8978 / 4336 / 2356 / 945). The only mirror-vs-scrape conflict in the October window is 2026-10-11, 9066 vs 9065 | **Premise confirmed; the caveat was correct to carry and is now retired empirically.** Both shocks narrow this run |
| ρ_c 0.545 (90% 0.402–0.707), factor 1.83 | X1's new vintage puts the confirmed share at 1/2.2262 = **0.449** before target alignment and 1.10/2.2262 = **0.494** after (drawn median 0.493) — inside that run's 50% interval. The ledger's own CFR excess barely moved (1.342 → **1.339**) | **Not falsified; centre holds** |
| ρ_d 0.709 (90% 0.531–0.863), factor 1.41, lowered on X4's 264/372 = 71% community deaths | **Nothing re-measured it.** No new DON, no new AFRO situation report with indicators, no third EC meeting, no MMWR. X1's `death_confirmation` posterior barely moved (30% 0.413–0.51 → **0.414–0.512**) and still sits below this CSV's `lo90` | **Unchallenged and unconfirmed; held** |
| "the six-reading cCFR decline has **stopped** … plateau" (and p_obs's spread was narrowed on it) | 0.4966 (10-10) → 0.4966 (10-14) → **0.4955** (10-16, 10-18). The plateau held for a week, then a mild decline resumed | **Half right.** It is a slow drift, not a settled plateau — which is why p_obs's spread narrows only from 0.196 to 0.190 |
| "the one dissonant stream is **recoveries (−30.9%)**, and it is the stream most exposed to the scrape rows; two innocent readings are available" | Recoveries are **+9.5%** over the fortnight to the anchor, and the outcome-resolved share rose 0.7454 → **0.7487** | **The innocent reading was right**; the M7 streams are now mutually consistent |
| "the funnel **loaded** — 14.52 d of confirmations sitting in the census, on a near-record census" | The funnel **eased to 13.50 d** (12.80–13.57 d over 10-15…10-18): confirmations rose to 69.4/day against a steady census of 916–937 | **Transient, as that run's "mostly a delay signal" reading implied** |
| D6 read off X1 at 2.2045×, with the comment that vintage-to-vintage stability is itself evidence | A third vintage lands at **2.2262×** (2.242 at the 09-27 cut-off → 2.204 at 10-10 → 2.226 at 10-10 refreshed: a 1.7% band across three vintages, while the confirmed total at those cut-offs grew 10.6%) | **Correct, and now on three vintages** |
| "D6's weight rises to 0.26 **because its data cut-off is now exactly the anchor date**" | X1 refreshed its page on 2026-10-16 but **kept the 2026-10-10 cut-off**, so the lag is back at eight days — and this vintage discloses marginal convergence (R-hat 1.04, bulk ESS 43) | **The justification lapsed**, so the weight is given back (0.26 → 0.24) |
| "the non-circular cross-check on ρ_d is two-sided: D4 0.816 above, D6 0.669 below, D2 0.709 between" | Still two-sided: **D4 0.814 above, D6 0.661 below, D2 0.710 between** | **Holds** |

**What changed as a result.** (i) The provenance caveat is retired empirically: `RHO_D_SHOCK_SD`
0.106 → **0.102** and `RHO_C_SHOCK_SD` 0.182 → **0.177**. (ii) `P_OBS_LOGIT_SD` 0.196 → **0.190**,
because the mirror-frontier control is now *identical* to the anchor reading (0.4955 vs 0.4955), the
joint MLE agrees to four decimals, the back-calculation range narrowed, and an independent external
deconvolution of the same ledger (X1's 46.5%, 90% 42.7–50.6%) brackets this estimator's value.
(iii) D6's multiplier is re-read at **2.2262×**, its log-sd **widened 0.260 → 0.275** for the
returning vintage lag and the convergence disclosure, and its weight cut **0.26 → 0.24**, funding
+0.01 to D1 and +0.01 to D5. (iv) **Every parameter on the death side is held**, because nothing
re-measured either leg. §6 tabulates every move and attributes the net effect.

---

## 4. The signals

All arithmetic below is reproduced by the scripts in §1.7.

### 4.1 D1 — delay-adjusted CFR versus the BDBV benchmark (→ **cases**)

The crude CFR (0.4818) is biased **down** because 25.1% of confirmed cases still have no recorded
outcome; the naive resolved CFR (0.6435) is biased **up** because deaths resolve faster than
discharges. M6 states why the corrected figure is informative at all: a CFR measured on detected
cases exceeds the population CFR because the undetected are disproportionately mild. Deconvolving
the repository's own daily series against the B1 delay pmfs:

| Estimator | Adjusted CFR among **ascertained** cases |
|---|---|
| **Nishiura (M1), B1 central delays, u_T = 0.9724** | **0.4955** |
| Joint deaths+recoveries Poisson MLE at κ̂ = **0.5760** | **0.4955** (agreement to 4 dp) |
| **Same estimator stopped at the MIRROR FRONTIER 2026-10-16 (no scrape row)** | **0.4955** (difference **0.0000**) |
| Free-delay back-calculation, full series | 0.502 *(sd pegs the bound)* |
| … mature (06-13) — **identified** | 0.505 |
| … 12 wk (07-25) — **identified** | 0.497 |
| … 9 wk (08-15) — **identified** | 0.492 |
| … 7 wk (08-29) — **identified** | 0.482 |
| … 5 wk (09-12) / 4 wk (09-19) / 3 wk (09-26) | 0.465 / 0.467 / 0.479 *(sd pegs)* |
| Delay sensitivity: fast 2.5/4.0 · onset-basis 7.5/6.8 · slow 9.0/5.0 | 0.4895 · 0.5075 · 0.5133 |
| Post-mortem-confirmation mixture φ = 0.2 / 0.35 / 0.5 | 0.4931 / 0.4913 / 0.4895 |
| *External control (not an input):* X1's delay-corrected **confirmed-case** CFR | *0.465 (90% CrI 0.427–0.506)* |

Expanding-window cCFR: 0.5084 (09-02) → 0.5020 (09-16) → 0.4986 (09-26) → 0.4978 (10-02) → 0.4962
(10-06) → 0.4966 (10-10) → 0.4966 (10-14) → **0.4955 (10-16 and 10-18)**.

→ **p_obs = 0.4955, logit-normal sd 0.190** (narrowed from 0.196; draws: median 0.495, 50%
0.464–0.527, 90% 0.418–0.573). The interval covers the crude 0.4818, the post-mortem floor 0.4895,
the fast-delay case 0.4895, the identified back-calculations 0.482–0.505, the slow-delay ceiling
0.5133 **and X1's independent 0.465 (90% 0.427–0.506)**.

**p_bench — the CFR under complete ascertainment. HELD at mean 0.370, sd 0.082.** Draws: median
0.368, 50% [0.312, 0.425], 90% [0.239, 0.510].

The mean rests on B3g, the only ascertainment-*adjusted* BDBV CFR: 0.314 (95% CrI 0.218–0.428)
pre-intervention, with a measured ~15% under-ascertainment that, applied symmetrically to the two
primary BDBV investigations, pools them at `(39+34)/((116+62)/0.85) = 73/209.4 = 0.349` against
their uncorrected `73/178 = 0.410`. It is held up from 0.349/0.314 by B3c's in-ETC 0.50, by B3f's
+3.8 pp/day diagnostic-delay coefficient applied to a far more delayed and insecure setting, and by
the fact that a per-case probability is properly **case-weighted** (keeping the centre nearer the
pool than the outbreak-level meta-analytic figures B3d 0.328, B3e 0.34, B3f 0.248). Both mean and
sd are held because **no new BDBV CFR evidence arrived**; the sd stays at 0.082 because X1's
structural CFR per *infection* for this outbreak is **48.9% (90% 38.6–60.0%)** — essentially the
observed confirmed-case CFR, implying **no CFR excess at all** — and that reading belongs in the
upper tail, not the centre, both because X1's own limitations page says its CFR posterior largely
tracks a weakly-informed prior and because this vintage discloses marginal convergence.

**Arithmetic.** With ρ the reporting rate, `p_obs = (ρ_d/ρ_c)·p_true`, so (M2 generalised)

> **ρ_c = ρ_d × p_bench / p_obs = ρ_d × 0.370 / 0.4955 = 0.7468 · ρ_d.**

The **33.9% CFR excess** over benchmark (0.4955 / 0.370 = **1.339**) is the arithmetic signature of
missing **milder** cases: a missed mild case removes a survivor from the denominator only.

→ **D1 ρ_c = 0.517, 50% [0.423, 0.623], 90% [0.308, 0.795].**

### 4.2 D1b — the same identity per 4-week window (→ **cases**)

Applying one cumulative cCFR to a 22-week ledger assumes constant ascertainment; B6 measured the
opposite. Method M4, recombined as a true-case-weighted harmonic mean (printed verbatim by the
generator; window edges move with the anchor, so individual `p_obs,w` values are not comparable week
to week):

| window | ΔC | ΔD | raw ΔD/ΔC | **p_obs,w** | ρ_c,w/ρ_d at p_bench 0.370 |
|---|---|---|---|---|---|
| 2026-06-01 … 06-28 | 982 | 332 | 0.337 | **0.3519** | 1.0000 *(clipped at 1)* |
| 2026-06-29 … 07-26 | 1958 | 1058 | 0.540 | **0.6093** | 0.6073 |
| 2026-07-27 … 08-23 | 2322 | 1243 | 0.535 | **0.5240** | 0.7061 |
| 2026-08-24 … 09-20 | 2149 | 1052 | 0.490 | **0.4815** | 0.7685 |
| 2026-09-21 … 10-18 | 1819 | 870 | 0.478 | **0.4765** | 0.7765 |

Recombined: `9230 / (982/1.0 + 1958/0.6073 + 2322/0.7061 + 2149/0.7685 + 1819/0.7765) =
9230 / 12633 = **0.7306**`, against the cumulative form's 0.370/0.4955 = **0.7468** — a **2.2%
downward** correction (1.8% last run). The informative content is the **profile**: the CFR excess
peaked in the 06-29…07-26 window and has eased monotonically since (0.6093 → 0.5240 → 0.4815 →
**0.4765**), i.e. case ascertainment has been improving relative to death ascertainment, and
continued to do so in the window that ends at this anchor. The first window's `p_obs,w` of 0.3519
**clips at 1** (a known upward bias in this route: the earliest and least-ascertained phase is
forced to ρ_c,w = ρ_d), which is one reason D1b is given less weight than D1.

→ **D1b ρ_c = 0.505, 50% [0.415, 0.599], 90% [0.303, 0.729].** D1 and D1b share the same
delay/model shock draw-by-draw (the generator shifts every `p_obs,w` by the same logit deviation as
the cumulative `p_obs`), so they are coherent rather than two independent guesses.

### 4.3 D2 — community deaths, unsafe burials, the confirmed-only ledger (→ **deaths**)

ρ_d is built as **(confirmed ÷ known) × (known ÷ true)** — Gibbons' two-level pyramid (M5), where
*known/true* is **under-ascertainment** (a death that never reaches any part of the system) and
*confirmed/known* is **underreporting** (a death the system knows of but never swabs, so it never
enters the confirmed column). `underreporting_factor` in the CSV *is* Gibbons' MF.

* **confirmed/known — Beta(0.835, sd 0.075). HELD, both parameters.**

  Deaths inside a treatment centre are confirmed by construction. With `s` = the share of
  **confirmed** deaths occurring **outside** a treatment centre, `a` = the treatment-centre share of
  **known** deaths and `q = P(a known out-of-centre death is ever confirmed)`:

  > `a = q(1−s) / (s + q(1−s))`,  `confirmed/known = a + (1−a)q`.

  Worked at the applied values `s = 0.70`, `q = 0.77`:
  `a = 0.77 × 0.30 / (0.70 + 0.77 × 0.30) = 0.231/0.931 = 0.2481`;
  `confirmed/known = 0.2481 + 0.7519 × 0.77 = 0.8271`; blended 0.75/0.25 with the mature-response
  analogue 0.878 → `0.75 × 0.8271 + 0.25 × 0.878 = 0.8398`; published at **0.835** (the standing
  −0.005 shade onto the mechanistic side).

  | s | a (at q = 0.77) | confirmed/known (mechanistic) | blended 0.75/0.25 with 0.878 |
  |---|---|---|---|
  | 0.59 (S1, 2026-08-21) | 0.3486 | 0.8502 | 0.8571 |
  | 0.65 | 0.2931 | 0.8374 | 0.8476 |
  | 0.68 (≈ B10's two-thirds) | 0.2660 | 0.8312 | 0.8429 |
  | **0.70 (applied)** | **0.2481** | **0.8271** | **0.8398** |
  | 0.71 (X4 verbatim) | 0.2393 | 0.8250 | 0.8383 |
  | 0.75 | 0.2042 | 0.8170 | 0.8322 |

  `s = 0.70` was set last run from X4's 264/372 = 0.710, shaded because X4 says "reported deaths"
  without a case classification while its own Description reports 379 *confirmed* deaths over the
  same interval, and because by B5 the DRC "probable" class is made of unswabbed,
  epidemiologically-linked **deaths**. **Nothing published this week touches it** — DON619 is still
  the current DON, AFRO situation report 21 carries no death-location indicator, and there is no
  third EC meeting — so the S1 (0.59) / X4 (0.71) conflict is unresolved and the sd stays at the
  widened 0.075 instead of narrowing. `q = 0.77` is likewise held (S1's 72% of validated alerts
  laboratory-tested, shaded **up** by 0.05 because the target here is *ever* confirmed and fatal
  alerts attract post-mortem swabbing, shaded **down** from anything higher by S1's 49% SDB-team
  coverage and B13's 1.73× insecurity odds of burial failure).

* **known/true — Beta(0.842, sd 0.084). HELD, both parameters.**

  Deaths that never generate any alert at all. The last measurement bearing on it remains X4's
  contact follow-up at **80.4%** (23 741 of 29 535 as of 2026-10-04) on a roster that had shrunk
  8.7% in a fortnight — the reversal on which the previous run lowered this leg from 0.845 to 0.842.
  No newer coverage figure exists, so that move stands and is **not repeated**: lowering again on
  the same evidence would be double-counting.
  The in-repo streams argue mildly the other way and are why this leg is not lowered further: the
  isolation census is stable and slightly up (896 → **937**, +4.6% over the fortnight), the funnel
  ratio **eased** from 15.24 d to 13.50 d because confirmations rose against a steady census, and
  the recoveries stream reversed from −30.9% to **+9.5%**. The pipeline is both loading and
  clearing. Held up structurally, as before, by X3's "higher relative ascertainment of fatal
  outcomes" and by the fact that ~70% of **confirmed** deaths are community deaths, which proves
  community deaths reach and pass through the system at scale rather than vanishing. There is still
  **no measurement** of this quantity anywhere, so the sd stays wide.

* Product mean `0.835 × 0.842 = 0.7031`, plus a logit-scale structural shock **narrowed 0.106 →
  0.102**. *Narrowing:* the scrape-provenance caveat tested and passed (§1.2b–e); the anchor sits
  two days past the frontier rather than four; no value anywhere in the series was revised; the
  superseded-SitRep ledger is unchanged. *Holding it back from a larger narrowing:* X1's
  `death_confirmation` posterior is unchanged and still far below this estimate (30% 0.414–0.512),
  and now carries a convergence warning; and **both legs are now carried on evidence one to eight
  weeks old**, with nothing re-measured this week.

→ **ρ_d = 0.710, 50% [0.640, 0.773], 90% [0.532, 0.850]** (was 0.709, 90% 0.531–0.850).

### 4.4 D3 — funnel pressure, testing backlog, contact-tracing gaps, access (shape the shocks)

*The funnel eased.* Census ÷ 7-day confirmation rate: 13.70 d (09-26) → 13.07 (10-02) → 14.81
(10-06) → 15.24 (10-10) → 13.06 (10-13) → 12.93 (10-15) → 12.80 (10-16) → 13.57 (10-17) →
**13.50 d** (10-18). Confirmations rose to ~69/day while the census held at 916–937. Last week's
"loading funnel" reading was transient; throughput improved. That is mostly a **delay** signal — the
late-reporting task's object — so it holds D5's leg B up rather than raising it, and it is one
reason D5's weight rises by 0.01.

*Contact tracing — not re-measured.* X4 (2026-10-08) remains the current statement: coverage
**80.4%**, **23 741 of 29 535** as of 2026-10-04, against an 85% target, after 87.6% (09-16), 74.7%
(09-25) and 82.0% (09-27); roster down 8.7% in a fortnight. Yield remains poor and unrefreshed:
X3's "only approximately **20%** of BVD cases identified through follow-up of listed contacts, and
**40%** eventually linked to a chain of transmission" (i.e. 60% of confirmed cases cannot be linked
to any chain) and S1's "15–20% previously identified as known contacts" still stand. Read with B8b
(contact tracing in a *better*-resourced DRC outbreak found 99% of case-patients with any contacts
but only 48% of those whose contacts became infected), detection remains overwhelmingly
presentation-driven. S7's "21% in Ituri" is irreconcilable with the national figures without both
denominators and is used only to widen.

*Suspected cases never tested.* S1: **72%** of validated alerts laboratory-tested (target >90%),
**83%** of alerts investigated within 24 h. S4 gives the upstream reason for the early phase:
testing capacity "as small as 40 per day by early June 2026". **Eight weeks old and unrefreshed**;
carried in D5's leg B and in ρ_d's `q`.

*Access, care-seeking and geography.* X6 (AFRO situation report 21) is the current geographic
statement: **64 health zones across seven provinces**, with **Ituri at 75.0% of cumulative confirmed
cases** — a concentration that matters for §7.11, because a national rate of 0.545 is being carried
across a very uneven surveillance landscape. X4 adds that deaths outside treatment centres point to
"delays in identifying illness and reaching appropriate care" and keeps the national risk rating at
**very high**; X2/X3 add conflict, insecurity, displacement and areas outside government control;
S2/S3 add the four-week detection gap, 273 403 displaced persons in Ituri, and restricted healthcare
access in mining communities, informal settlements and IDP sites. **X5** — the Kenyan chain — is a
concrete instance of the leak: a man symptomatic in DRC, confirmed only after death abroad. None of
this enters the arithmetic; it shapes the shocks and shades D5's leg A.

*Still unresolvable.* No capture–recapture, no transmission-chain estimator (M3) and no sub-national
breakdown is possible from the repository: aggregate national series only, no line list, no second
overlapping list, no infector attribution. S5 confirms nobody has zone-specific ascertainment data.
The left-hand side of the funnel is dark: suspected-under-investigation and cumulative-suspected
cases for **77 days**, suspected deaths for **101 days**.

### 4.5 The M7 test — is the ledger's movement real, or is ascertainment changing?

| stream | two weeks before the anchor (2026-10-04) | at the anchor (2026-10-18) | change |
|---|---|---|---|
| confirmed cases / day (7-day) | 69.6 | **69.4** | **−0.2%** |
| confirmed deaths / day (7-day) | 32.0 | **31.6** | **−1.3%** |
| recoveries / day (a *lagging* stream) | 21.0 | **23.0** | **+9.5%** |
| suspect-isolation census | 896 | **937** | **+4.6%** |

Reading: all four streams are within ±10% over the fortnight, and the one stream that pointed the
wrong way last run (recoveries, −30.9%) has reversed. There is no sign of an ascertainment collapse
(which would drag cases and deaths down *while* the untested census piled up) and none of an
ascertainment surge (which would spike cases against flat deaths and drain the census). Week-on-week
case rates run 67.9 → 54.7 → 69.6 → 66.1 → **69.4**/day: oscillation around ~67/day, not a trend.
Incremental CFR over the last 7, 14, 21 and 28 days is **0.455 / 0.478 / 0.472 / 0.478** against a
crude 0.482 — a mild downward tilt in the most recent week, consistent with the D1b window profile
(case ascertainment improving slowly *relative to* deaths) but too small, and too exposed to the
case→death lag in a week when cases rose, to move a cumulative-to-date estimate on its own.

**Conclusion: no ascertainment collapse and no ascertainment surge; the response is holding level
while the epidemic is neither growing nor declining.** B6's "maturing-response" premise behind D4
is now *partly* met (throughput improved, resolved-outcome share rose) rather than barely met, which
is why D4's mean is held rather than lowered — but one week of throughput is not the sustained
district-level maturation B6 measured, which is why it is not raised either.

### 4.6 D4 — external analogue prior on the EVD case reporting rate (→ **cases**)

**HELD at Beta(0.608, sd 0.133)** for an eighth run, weight held at **0.17**.

Anchors: Gignoux capture–recapture **0.26** (0.34 on the union of lists); CDC/Meltzer **0.40**;
B6's districts **0.27–0.68** in Oct 2014 rising to ≥**0.83** by Mar 2015; Scarpino 0.83; B12's
DRC-specific **0.68–0.96**; B9's 6% unrecognised symptomatic EVD as a floor-side reminder; and
B3g's species-matched **0.85 (95% CrI 0.68–0.97)** with a **serosurvey cross-check implying 0.79**.

The mean is held because D4 is by construction an **external** analogue, quasi-independent of this
outbreak's own data, and nothing external to this outbreak changed. The weight is held because the
argument that trimmed it last week (outbreak-specific evidence improving) did not repeat: no
outbreak-specific surveillance indicator was re-measured this week at all.

→ **D4 ρ_c = 0.613, 50% [0.517, 0.705], 90% [0.378, 0.817].**

### 4.7 D5 and D6 — this outbreak's own funnel, and the external estimate of its ascertainment

**D5 — the measured surveillance funnel (→ cases).** Two Gibbons-style legs, **both held**:

* **leg B = P(ever confirmed | validated alert) ~ Beta(0.78, 0.072).** Anchored on S1's measured 72%
  of validated alerts laboratory-tested, shaded **up** because the target is *ever* reported, shaded
  **down** because a test performed is not the same as a result entering the national confirmed
  column and only 83% of alerts are investigated within 24 h. Two offsetting moves: the in-repo
  funnel ratio improved (15.24 d → 12.80–13.57 d) on a census that did not fall, which is throughput
  evidence pointing up; against which S1 is now **eight weeks old** and nothing re-measured alert
  testing. Net: held, spread kept wide.
* **leg A = P(a true symptomatic BDBV case ever becomes a validated alert / reaches care) ~
  Beta(0.75, 0.115).** Lowered last run on X4's contact-tracing reversal and shaded by X5; neither
  has been re-measured, so that move stands and is not repeated. The later Kenyan cases (found in
  quarantine at the destination, 2026-10-16) are evidence about *Kenya's* response, not DRC's, and
  do not move this leg. *Bounded above:* BDBV disease is severe enough that most symptomatic cases
  eventually seek care; the in-repo alert pipeline is large and still loaded (census 937 at the
  anchor; 3.37 pending investigations per confirmed case when that indicator was last published);
  and B9 found unrecognised symptomatic EVD equal to only 6% of an intensively followed
  household-contact cohort.

  → **D5 ρ_c = 0.590, 50% [0.515, 0.660], 90% [0.404, 0.750]** (was 0.589). Weight **0.14 → 0.15**:
  its one outbreak-specific input that moved this week moved favourably, and it is the only route
  built on *this* outbreak's own measured surveillance performance.

**D6 — an external model-based ascertainment estimate for this outbreak (→ cases).**
X1 is a real-time joint Bayesian renewal model fitted to the same INSP/INRB-UMIE ledger this
repository mirrors. Its page was refreshed on 2026-10-16 but its **data cut-off is still
2026-10-10**, eight days behind this anchor. Verified statement: "roughly **1.6–3.3×** as many
infections" than the "8978 laboratory-confirmed cases by the cut-off", with the infection posterior
30% **18 406–21 567**, 60% 16 546–23 965, 90% **14 028–29 258**. **Only the ratio is used.**

* Multiplier `M = infections / confirmed-by-cut-off`, formed from X1's own two numbers:
  median `(18406+21567)/2 ÷ 8978 = 19986.5/8978 = **2.2262**`; 90% low `14028/8978 = 1.5625`,
  90% high `29258/8978 = 3.2589`. Lognormal fit: log-median 0.8003; log-sd implied by the two tails
  `(0.8003−0.4463)/1.645 = 0.215` and `(1.1815−0.8003)/1.645 = 0.232`, i.e. ≈**0.223**.
* **`D6_MULT_LOGSD` is set to 0.275**, up from 0.260, for three reasons: the **eight-day vintage
  lag** (its ratio is measured at 2026-10-10 and applied at 2026-10-18 — legitimate only to the
  extent ascertainment is stationary over those eight days, which §4.5 supports but does not prove);
  this vintage's **disclosed convergence warnings** (worst R-hat 1.04, lowest bulk ESS 43); and
  keeping D6 spanning most of the **vintage disagreement inside this modelling family** — X3's
  "three- to four-fold". At log-sd 0.275 the implied 90% multiplier range is **1.42–3.50×**, which
  now just reaches the EC's lower bound. The EC statement is deliberately **not** given its own
  route: it would double-count X1.
* **Target alignment — `D6_TRANSIT_ADJ` ~ N(1.10, 0.05) truncated to [1.00, 1.20].** X1's ratio is
  (confirmed **by** the cut-off) / (infections to date); this task's target is (**ever** confirmed) /
  (true cases with **onset** by the anchor). Two corrections, both raising the ratio: (i) cases
  already onset but not yet confirmed will still be confirmed — the evidence script puts the
  in-transit pool at **5.1%** (7 d), **7.3%** (10 d) or **10.2%** (14 d) of the confirmed total at
  the anchor confirmation rate of 69.4/day; (ii) X1's "infections to date" includes people infected
  but not yet symptomatic, which an onset-based denominator excludes — roughly 2.5–3.5% at a ~7-day
  incubation. Combined `(1 + 0.051…0.102)/(1 − 0.025…0.035) = 1.08…1.14`, centred at 1.10. This is
  the **one** place where the late-reporting task's object enters this one, and only to translate an
  external quantity.
* **A third mismatch is deliberately left unadjusted.** X1's denominator is *infections*; this
  task's is *symptomatic cases*. B14 (≈25% of Ebola infections asymptomatic) and B15 (3.3%
  seroprevalence in asymptomatic contacts) bracket the asymptomatic share between ~3% and ~25% and
  are far too heterogeneous to support a point correction. Any such correction would only *raise*
  D6, so leaving it out is the conservative choice for the case reporting rate. Recorded as
  uncertainty §7.10, not as arithmetic.

  → **D6 ρ_c = 0.493, 50% [0.409, 0.595], 90% [0.312, 0.781]** (was 0.498). Weight **0.26 → 0.24**.

---

## 5. Combination, cross-check and sensitivity

400 000 Monte-Carlo draws, seed 20261020 (`reasoning/code/underreporting_nowcast_2026-10-20.py`).
ρ_d is D2 alone. The five case routes are averaged on the **logit** scale with weights **0.27 (D1) /
0.17 (D1b) / 0.17 (D4) / 0.15 (D5) / 0.24 (D6)**, plus a logit-normal structural shock
(sd **0.177**, from 0.182), clipped at ≤0.97.

| Signal | median | 50% | 90% |
|---|---|---|---|
| p_obs cumulative (M1) | 0.495 | 0.464 – 0.527 | 0.418 – 0.573 |
| p_bench (BDBV, complete ascertainment) | 0.368 | 0.312 – 0.425 | 0.239 – 0.510 |
| confirmed/known (deaths) | 0.845 | 0.790 – 0.891 | 0.697 – 0.940 |
| known/true (deaths) | 0.855 | 0.792 – 0.905 | 0.684 – 0.955 |
| D1 CFR-ratio ρ_c | 0.517 | 0.423 – 0.623 | 0.308 – 0.795 |
| D1b window-decomposed ρ_c | 0.505 | 0.415 – 0.599 | 0.303 – 0.729 |
| D4 analogue ρ_c | 0.613 | 0.517 – 0.705 | 0.378 – 0.817 |
| D5 surveillance-funnel ρ_c | 0.590 | 0.515 – 0.660 | 0.404 – 0.750 |
| D6 external model ρ_c | 0.493 | 0.409 – 0.595 | 0.312 – 0.781 |
| **Combined ρ_c (cases)** | **0.545** | **0.484 – 0.608** | **0.401 – 0.709** |
| **ρ_d (deaths)** | **0.710** | **0.640 – 0.773** | **0.532 – 0.850** |

**Coherence of the published pair.** The realised median ratio is ρ_d/ρ_c = **1.283** against the
identity's required `p_obs/p_bench = 0.4955/0.370 = 1.339`, so the published pair implies an
*effective* complete-ascertainment CFR of `0.4955 × 0.545/0.710 = **0.380**` — 0.010 above the
p_bench prior mean of 0.370 (last week 0.011 above). The gap persists because ρ_d is pinned by
death-specific evidence (X4) that does not touch the case routes D4, D5 and D6, which hold ρ_c up.
That is the intended behaviour: the identity binds D1 and D1b, not the combination, and a
combination forced onto the identity would simply be the CFR route under another name. A reader who
insists on exact coherence should read ρ_c at the pure CFR route, **0.530** (= 0.710 × 0.7468),
rather than 0.545. Recorded as uncertainty §7.3.

**Non-circular cross-check on ρ_d, still two-sided.** Inverting the CFR identity through D4 gives
`0.608 × 0.4955/0.370 = **0.814**`, **above** the mechanistic D2 build; through D6 it gives
`0.493 × 1.339 = **0.661**`, **below** it; and D2's **0.710** sits between them.

**Implied corrected totals (context only — the CSV reports rates and factors, not counts).**
From the published (rounded) CSV values: true cases ≈ **17 530** (90% 13 470 – 23 820) against 9552
reported, i.e. roughly **8 000 unascertained cases**; true deaths ≈ **6 480** (90% 5 410 – 8 650)
against 4602 reported, i.e. roughly **1 880 unascertained deaths**. Implied true crude CFR ≈
**0.370** against a reported crude of 0.4818. For comparison, X1's infection median at its own
2026-10-10 cut-off is **19 987**, against this estimate's true-case total rescaled to the same date
(**16 486** at the unrounded ρ_c median; 16 473 at the published 0.545): this estimate is ~18% below X1's infection median — expected, since X1
counts infections and this counts symptomatic cases — and sits comfortably inside X1's 90% range of
14 028–29 258.

**Sensitivity (all medians, from the generator's own grid).** Each row re-runs the combination with
one input pinned to a constant, drawing fresh shocks; pinning removes that input's variance, so the
"applied" entry of each row lands within a few thousandths of the published 0.545 / 0.710 rather
than exactly on it. Read the rows as *differences*.

| Lever | Values → combined ρ_c (or ρ_d) |
|---|---|
| p_bench | 0.248 (B3f) → **0.468**; 0.286 → 0.494; 0.314 (B3g adjusted) → **0.511**; 0.349 (B3g-corrected pool) → 0.534; **0.370 (applied) → 0.547**; 0.390 → 0.559; 0.410 (uncorrected pool) → 0.572; 0.450 → 0.596; **0.489 (X1's structural CFR) → 0.621**; 0.500 (B3c in-ETC) → 0.628 |
| p_obs | 0.460 → 0.560; **0.465 (X1's delay-corrected confirmed CFR) → 0.558**; 0.4818 (crude) → 0.550; **0.4955 (applied) → 0.544**; 0.5133 (slow delays) → 0.536; 0.540 → 0.525 |
| D6 multiplier (infections ÷ confirmed) | 1.5× → **0.601**; 1.6× (X1 low) → 0.588; 2.0× → 0.553; **2.2262× (applied) → 0.540**; 2.6× → 0.523; 3.3× (X1 high) → 0.500; **3.5× (IHR EC low end) → 0.494**; **4.0× (IHR EC high end) → 0.483** |
| D4 mean | 0.500 → 0.524; 0.550 → 0.533; **0.608 → 0.543**; 0.700 → 0.560; 0.790 (B3g serosurvey) → 0.580; 0.850 (B3g headline) → **0.596** |
| D6 weight | 0.00 → **0.553**; 0.12 → 0.550; **0.24 → 0.545**; 0.35 → 0.539; 0.50 → **0.530** |
| **s, out-of-centre share of confirmed deaths → ρ_d** | 0.59 (S1) → conf/known 0.852 → **ρ_d 0.728**; 0.65 → 0.843 → 0.720; **0.70 (applied) → 0.835 → 0.713**; 0.71 (X4 verbatim) → 0.833 → 0.711; 0.75 → 0.827 → 0.706 |
| confirmed/known → ρ_d | 0.800 → **0.683**; **0.835 → 0.713**; 0.852 → 0.728; 0.878 → 0.750; 0.930 → 0.795 |
| known/true → ρ_d | 0.760 → **0.641**; 0.800 → 0.675; **0.842 → 0.711**; 0.880 → 0.743; 0.910 → 0.769 |

Note that the whole span of the EC's "three- to four-fold" scenario, applied through D6 alone, moves
the combined median only from 0.545 to 0.483–0.494, because four other routes hold it up; a reader
who believes that scenario outright should read the combination at a D6 weight of 0.50 *and* a 3.5×
multiplier, which is below this CSV's `lo80`. Note also that the whole s = 0.59 → 0.75 span moves
ρ_d only from 0.728 to 0.706: the death metric remains far more sensitive to the *unmeasured*
known/true leg (0.641–0.769 over its plausible range) than to the measured community-death share.

---

## 6. What changed versus the 2026-10-13 run — and an explicit attribution

| Quantity | 2026-10-13 | 2026-10-20 | Why |
|---|---|---|---|
| anchor_date / values | 2026-10-10, 8978 / 4336 (scrape-supplied **then**) | **2026-10-18, 9552 / 4602 (scrape-supplied, 2 d past the frontier)** | Ledger; mirror frontier 2026-10-16. The previous anchor is now mirror-carried and identical |
| p_obs | 0.4966 (logit sd 0.196) | **0.4955 (sd 0.190)** | Mirror-frontier control now identical (Δ 0.0000); joint MLE agrees to 4 dp at κ̂ 0.5760; back-calc θ narrowed to 0.465–0.505; X1's independent delay-corrected confirmed CFR 0.465 (90% 0.427–0.506) brackets it |
| p_bench | 0.370 (sd 0.082) | **0.370 (sd 0.082)** | Held. No new BDBV CFR evidence of any kind |
| confirmed/known | 0.835 (sd 0.075) | **0.835 (sd 0.075)** | Held. X4's 264/372 is still the only measurement and nothing re-measured it |
| known/true | 0.842 (sd 0.084) | **0.842 (sd 0.084)** | Held. The contact-tracing reversal was already priced in last run; repeating the move would double-count it. In-repo streams argue mildly the other way |
| ρ_d shock | 0.106 | **0.102** | Scrape layer tested against the mirror and passed; no value revised anywhere; anchor only 2 d past the frontier |
| **ρ_d** | 0.709, 90% 0.531–0.850, factor 1.41 | **0.710, 90% 0.532–0.850, factor 1.41** | Essentially unchanged: nothing re-measured either leg |
| D4 | 0.608 (sd 0.133), weight 0.17 | **held 0.608, weight 0.17** | Nothing external changed |
| D5 legs | A 0.75 (0.115), B 0.78 (0.072), weight 0.14 | **held; weight 0.15** | Funnel throughput improved (15.24 d → 13.50 d) against stale S1 |
| D6 | 0.498 (M 2.2045, log-sd 0.260), weight 0.26 | **0.493 (M 2.2262, log-sd 0.275), weight 0.24** | X1 refreshed but kept its 2026-10-10 cut-off → eight-day vintage lag returns; convergence warnings disclosed (R-hat 1.04, bulk ESS 43); third stable vintage (2.242 → 2.204 → 2.226, a 1.7% band) |
| Route weights | 0.26 / 0.17 / 0.17 / 0.14 / 0.26 | **0.27 / 0.17 / 0.17 / 0.15 / 0.24** | D6 gives back the 0.02 it gained when its cut-off was the anchor; D1 and D5 take 0.01 each |
| Case shock | 0.182 | **0.177** | Provenance caveat retired; M7 streams now mutually consistent |
| **ρ_c** | 0.545, 90% 0.402–0.707, factor 1.83 | **0.545, 90% 0.401–0.709, factor 1.83** | The moves offset almost exactly (see attribution) |
| New sources | X4, X5, X1 re-read | **X6** (AFRO situation report 21), **X1 re-read at a new vintage**, **X5 extended**; one preprint attempted and **unretrievable** | §1.6 |

**Attribution (`reasoning/code/underreporting_attrib_2026-10-20.py`, same algebra, same seed).**

| Run | ρ_c median [90%] | ρ_d median [90%] |
|---|---|---|
| **A** last run's parameters, last run's data (reproduces the 2026-10-13 publication) | 0.545 [0.402, 0.707] | 0.710 [0.532, 0.850] |
| **B** last run's parameters, **this** run's data | 0.545 [0.401, 0.707] | 0.710 [0.532, 0.850] |
| **C** this run's parameters, this run's data (**published**) | 0.545 [0.401, 0.709] | 0.710 [0.532, 0.850] |

Data move **−0.0001** on ρ_c and **+0.0000** on ρ_d; judgement move **+0.0000** on both. One-at-a-time
swaps from B: narrowing `p_obs` sd 0.196 → 0.190 changes the ρ_c 90% width 0.306 → 0.305; narrowing
the ρ_d shock 0.106 → 0.102 changes the ρ_d width 0.318 → 0.317; re-reading D6 (2.2045/0.260 →
2.2262/0.275) **widens** ρ_c's 90% width to 0.310 and pulls the median to 0.544; the weight change
alone lifts it to 0.546; narrowing the ρ_c shock 0.182 → 0.177 tightens the width to 0.304.

**Two honest observations about this.** First, the published intervals barely moved — and the case
interval is in fact marginally *wider* (ρ_c 90% width 0.305 → 0.308; ρ_d 0.319 → 0.318) — *even though* the provenance caveat that had widened them
was retired. That is because both structural shocks are **second-order** next to the parameter
variances they sit on top of: ρ_d's spread is dominated by the two Beta legs (whose logit-scale sd
is **0.478** against the shock's 0.102, so the whole 0.106 → 0.102 move takes the combined logit sd
only from 0.489 to 0.488), and on the case side the shock narrowing was offset almost
exactly by D6's deliberately widened multiplier. Second, the centre did not move because this week
delivered **no new measurement of anything this nowcast consumes** — the ledger's own ascertainment
diagnostics moved by less than a percentage point, and every external surveillance indicator is the
same one as last week, a week older. A nowcast of a *cumulative-to-date* quantity should be stable
under those conditions; moving it would be noise-chasing.

---

## 7. Main uncertainties

1. **p_bench remains the single most influential assumption.** Its supported range is 0.248 (B3f) to
   0.50 (B3c in-ETC) — and arguably to 0.60 if X1's structural CFR is taken literally — moving ρ_c
   from **0.468** to **0.628**. B3g is the best available anchor (species-matched, explicitly
   ascertainment-adjusted) but it is one paper on one 130-case outbreak.
2. **X4's 264/372 is one fortnight's composition, not a cumulative measurement, its case
   classification is unstated, and it is now the oldest load-bearing death input.** The same DON
   reports 379 *confirmed* deaths over the same interval — a 7-unit gap it does not explain — and by
   B5 the DRC "probable" class is made of unswabbed community deaths, which would inflate the
   community share if any sit inside the 372. If the true confirmed-only share is still S1's 0.59,
   ρ_d is **0.728** rather than 0.710 and the death factor is 1.37 rather than 1.41.
3. **The published pair implies an effective complete-ascertainment CFR of 0.380 against a p_bench
   prior of 0.370** — a 2.7% discrepancy. The identity binds D1/D1b, not the combination, but a
   reader who insists on exact coherence should read ρ_c at `0.710 × 0.7468 = 0.530`.
4. **The anchor row is still scrape-supplied** (two days past the mirror frontier), even though the
   scrape layer was tested on the previous anchor and passed exactly. The scraper demonstrably
   produced garbage (`4`/`2`) on 2026-10-07 and 2026-10-08, and those two dates remain blank, so the
   series has a two-day hole eleven days before the anchor that the mirror has never filled.
5. **X1 is weakly identified by its own account, and this vintage says so more loudly.** Provincial
   testing "enters the prior, not the likelihood"; the nuisance posteriors "largely track those
   priors"; "every estimate is a model-based extrapolation under strong assumptions, not a
   measurement"; and the joint fit now reports a worst R-hat of 1.04 and a lowest bulk ESS of 43.
   Its weight of 0.24 is a judgement; at weight 0 the answer is 0.553 and at 0.50 it is 0.530.
6. **X1 and this analysis still disagree structurally about deaths.** X1's CFR per infection of
   ≈0.489 is essentially the observed confirmed-case CFR, which forces ρ_d ≈ ρ_c; its
   `death_confirmation` posterior (30% 0.414–0.512) sits below this CSV's `lo90` of 0.532. That
   structure contradicts M6 and every BDBV benchmark in §1.5, and X3 contradicts it directly, so it
   is carried as a tail. **If X1's CFR is right, the death metric here is too optimistic by about a
   third.**
7. **The IHR Emergency Committee's "three- to four-fold" scenario (X3, 2026-08-28) still lies below
   this CSV's 90% interval for cases** (a factor of roughly 2.7–3.6 against this CSV's `hi90` of
   2.49). It is hedged, now eight weeks old, about *infections*, and superseded three times by the
   same modelling family. A search this week again found no third EC meeting, so it has not been
   formally revised.
8. **Every surveillance indicator this nowcast consumes is stale.** S1's indicators are as of
   2026-08-21 (**eight weeks**); X4's contact and community-death figures are as of 2026-10-04
   (**two weeks**); X3 is eight weeks old; S4's testing-capacity figure is from early June. `q`,
   D5's leg B and the 49%-SDB-coverage argument all rest on S1. This is the dominant *epistemic*
   weakness of the current estimate, and it grew this week rather than shrinking.
9. **known/true for deaths has no measurement anywhere** and remains the dominant lever on ρ_d:
   0.760 → **0.641**; 0.910 → **0.769** — a far wider span than the whole measured range of `s`.
10. **"True cases" excludes asymptomatic infection, and the asymptomatic share is wildly uncertain**
    (B14 ≈25% of infections, B15 3.3% among asymptomatic contacts). This matters only for reading
    X1's infection-denominated ratio into this task's case-denominated target (§4.7); no correction
    was applied, which is the conservative direction for the case reporting rate.
11. **Between-district heterogeneity is barely measured, and X6 sharpens the point.** Ituri now
    accounts for **75.0%** of cumulative confirmed cases across **64 health zones in seven
    provinces**, and S5 states nobody has zone-specific ascertainment data. A national ρ_c of 0.545
    is equally consistent with a uniform 0.545 and with 0.75/0.36 across served and insecure zones.
12. **Delay pmfs are Zaire-ebolavirus, West-Africa-2014 parameters (B1)** applied to a report-date
    series for a different species in a different health system. The free-delay back-calculation
    again prefers a delay *mean of about one to three days* on the identified windows, which would
    put p_obs nearer the crude 0.4818 (→ ρ_c **0.550**). The B1-based 0.4955 is retained because a
    one-day case→death reporting delay is implausible clinically and more likely reflects cases and
    deaths being published from the same SitRep row.
13. **Backfill and permanent undercount remain entangled**, and this run makes the entanglement
    explicit by using the in-transit pool inside `D6_TRANSIT_ADJ`. If the real onset→confirmation
    lag is longer than 7–14 days, D6 is too low and the case median too pessimistic. Quantifying the
    transit portion is the *late-reporting* task, not this one.
14. **D1b's first window clips at ρ_c,w = ρ_d**, forcing the earliest and least-ascertained phase to
    the same ascertainment as deaths and biasing that route **up**. It is why D1b carries less weight
    than D1. Window edges also move with the anchor, so the per-window values are not a week-to-week
    time series.
15. **No capture–recapture or transmission-chain estimator is possible** on the 2026 data, and a
    targeted search this week again confirmed that no serosurvey or capture–recapture study for this
    outbreak exists. B8b, B12 and M3 enter as external priors, never as estimators applied here.
16. **One directly relevant source could not be read.** The preprint "Active Case Finding,
    Surveillance Cascade and Response Bottlenecks During the 2026 Bundibugyo Virus Disease Outbreak
    in the DRC" (preprints.org 202609.0256, posted 2026-09-03) returned **HTTP 403** on both its
    landing and `/v1` pages. If its cascade figures (alerts → investigated → tested → confirmed) are
    recoverable in a later run they would bear directly on D5's two legs and on `q`, and could move
    the case estimate materially in either direction.

---

## 8. Self-check

`reasoning/code/underreporting_selfcheck_2026-10-20.py` — **913 / 913 checks pass** (exit 0).
Specifically confirmed:

* **Header matches exactly**
  `forecast_date,anchor_date,country,metric,quantity,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90`
  — 24 columns, **no `horizon` and no `days_from_anchor`**.
* **Exactly 6 data rows**; `country` = `DRC` on every row; the six metric × quantity combinations
  each appear exactly once; `forecast_date` = 2026-10-20 and `anchor_date` = 2026-10-18 on all six.
* **`reporting_rate` ∈ (0,1] on every row and every column** (min 0.401, max 0.850);
  **`underreporting_rate` ∈ [0,1)** (min 0.150, max 0.599);
  **`underreporting_factor` ≥ 1** (min 1.18, max 2.49).
* **Per metric the three quantities are the same distribution under the monotone transforms, for the
  median and every bound.** Checked column by column with the bounds swapped:
  `underreporting_rate[loX] = 1 − reporting_rate[hiX]` and
  `underreporting_factor[hiX] = 1 / reporting_rate[loX]`, within rounding. This holds exactly because
  rounding is applied **once**, to `reporting_rate`, and the other two rows are derived from those
  rounded values.
* **Ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90`** on all six rows.
* **Precision**: rates to 3 decimals, factor to 2 decimals, on every printed cell.
* **Anchor provenance**: `anchor_date` = 2026-10-18 is re-derived independently from
  `data/processed/DRC_numerical_data_daily.csv` as the last date on or before the cutoff reporting
  cases **or** deaths, the anchor values 9552 / 4602 are re-read from that file, and they are checked
  against the metadata's `insp_fallback` entry (**SitRep n°157**). The previous run's anchor row
  (2026-10-10 → 8978 / 4336 / 2356) is checked for revision and is unchanged; all three cumulative
  series are checked monotone over the whole file. The self-check does **not** import the generator.
* **Case/death asymmetry is in the stated direction and justified** (§4.1, §4.3, §4.7, X3, X4): the
  case reporting-rate median (0.545) is below the death one (0.710), the case factor (1.83) exceeds
  the death factor (1.41), and the case 90% interval is **relatively** wider (1.768× span against
  1.598×) while the absolute reporting-rate spans are near-equal (0.308 vs 0.318). The mechanisms
  differ: cases are lost mainly to mild presentation and non-presentation (measured through the CFR
  excess, M6), deaths mainly to community death without a swab (measured through the Gibbons legs,
  M5) — and deaths are the better-ascertained stream, which X3 states outright for this outbreak.
* **Every CSV value is traceable**: the four scripts in §1.7 reproduce the file end to end from
  `data/processed/` plus the named parameter constants, each documented in the generator's
  PARAMETERS block and in §4 above.
* **Every current-outbreak case and death figure traces to an in-repo file**; every web input is
  cited in §1.4–§1.6 with a URL and a fetch date, and no web source supplied a case or death count
  that enters any calculation. Where external sources quote counts, §1.2f records that they agree
  with the series exactly at matching dates.
