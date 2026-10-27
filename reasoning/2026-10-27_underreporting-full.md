# Underreporting (ascertainment) nowcast — 2026 Bundibugyo Ebola outbreak, DR Congo

**forecast_date:** 2026-10-27  **Information cutoff:** 2026-10-27T00:00Z
**Output CSV:** `forecasts/underreporting/2026-10-27_full.csv` — **6 rows** = 1 country × 2 metrics × 3 quantities
**Prior run (used as a prior, explicitly scored and revised, not copied):**
`reasoning/2026-10-20_underreporting-full.md` / `forecasts/underreporting/2026-10-20_full.csv`
**`prior_forecasts/` is not mounted in this session** (confirmed by the runtime contract), so the
previous forecast was read from the repository itself; §3 scores it against what the ledger and the
literature now show.

This is a **present-state nowcast of the permanent undercount** — the share of true cases and deaths
that is **never** reported as confirmed — keyed to `anchor_date`. It is **not** the late-reporting /
backfill estimate (reports that will arrive later; that is the separate late-reporting task), and
**not** a +1..+4-week forecast of counts, regime or spillover. There are no horizon columns.

**Headline.** DRC, anchored 2026-10-24 at **9964 confirmed cases / 4841 confirmed deaths**:
case reporting rate **0.543** (90% 0.400–0.707), underreporting factor **1.84** (90% 1.41–2.50);
death reporting rate **0.718** (90% 0.542–0.855), underreporting factor **1.39** (90% 1.17–1.85).
The case metric is within 0.002 of last week's; **the death metric moved up by 0.008**, almost
entirely from one change: a second WHO death-location measurement arrived, both DON denominators
were cross-walked against the repository's own confirmed-death column and matched **exactly**, and
the out-of-treatment-centre share is therefore now built as a **death-weighted cumulative** quantity
(0.6405) instead of being read off the single most recent fortnight (0.700). §4.3 and §6.

---

## 1. Sources

### 1.1 In-repository — the only source of current-outbreak case and death figures

| File | What is used |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC national daily cumulative **confirmed cases / confirmed deaths / recovered / suspected cases / suspected deaths / suspected-in-isolation / suspected-under-investigation**, 2026-05-14 → **2026-10-24** (157 lines) |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance. Three layers: (i) the `INRB-UMIE/BDBV2026-Data` GitHub per-indicator CSVs mirroring the INSP RDC daily SitReps — **authoritative**, this run running to **2026-10-21** for cases (9765), deaths (4727), recovered (2618) and isolation (1091); (ii) `insp_gap_fallbacks` SitRep-grid scrapes — **23 entries**, of which 2026-10-22 and 2026-10-23 are past the frontier and 2026-10-20 fills a hole inside the mirror's range; (iii) `insp_parser_preferred_overrides` on 2026-08-08 and 2026-08-25. The standing `insp_fallback` entry (**2026-10-24, SitRep n°163**, <https://insp.cd/sitrep-n163-mve-bdbv-24-10-2026/>) supplied the anchor row |
| `data/processed/outdated_INSP_reports.csv` | Superseded-SitRep ledger, **5 entries, unchanged for a third week** (newest move still 2026-10-05, the n°140 → n°141 replacement on 2026-10-01, a pre-anchor row that is mirror-carried) |
| `data/processed/README_bdbv2026_mobility_data.md` | Context only for the access/mobility channel (7 DRC health zones with a Uganda point of entry, 4 357 mean daily passengers; a 44 × 44 IOM DTM displacement history for Ituri/Nord-Kivu). Contains no case or death figure and enters no arithmetic |

**No current-outbreak case or death count in this document comes from the web.** Web sources supply
(a) methods, (b) historical benchmarks, (c) this outbreak's surveillance-performance indicators and
qualitative response context, and (d) existing external ascertainment estimates — all of which the
task explicitly permits. Each is cited below with a URL and the date it was fetched (**all web
sources fetched 2026-10-27** unless the row says otherwise).

### 1.2 Data-quality findings this run

Verified by `reasoning/code/underreporting_evidence_2026-10-27.py` §1–§2 (printed output reproduced
in the bullets below).

**(a) The mirror advanced five days, from 2026-10-16 to 2026-10-21.** All four live indicators now
run to 2026-10-21 (C 9765, D 4727, R 2618, I 1091). The three suspected-stream indicators are dark
for **84, 108 and 84 days** respectively.

**(b) The previous run's anchor row is now mirror-carried, with identical values — for the second
consecutive week.** 2026-10-18 was *scrape-supplied* when the 2026-10-20 forecast was keyed to it;
it is no longer in the metadata's fallback set, and the repository carries **C 9552, D 4602, R 2550,
I 937** — exactly what that run published, in all four columns. The scrape layer has now been
retrospectively validated on two consecutive anchors.

**(c) The only mirror-vs-scrape conflict in the whole October window is still one case in 9066.**
`github_parser_conflicts` records 2026-10-11: mirror **9066**, scrape **9065**, resolved
`github_retained` — a 0.011% discrepancy. The parser's catastrophic failure mode (cases=`4`,
deaths=`2`) has not recurred on any date after 2026-10-08.

**(d) No value anywhere in the series was revised, and no previously missing date was filled.** All
three cumulative series are monotone non-decreasing over the whole file.

**(e) This run's anchor is again a scrape row, and one day further out than last week's.**
2026-10-22, 2026-10-23 and 2026-10-24 sit **three** days past the frontier (two last run); all three
returned plausible, monotone values for all four indicators. Their implied increments (**66.3
cases/day, 38.0 deaths/day**) compare with the mirror-carried fortnight before them (**69.6, 34.7**)
at **0.95×** and **1.10×**. The 1.10× on deaths is the largest post-frontier divergence of the last
five runs; it is small in absolute terms (≈10 deaths over three days) and is consistent with the
genuine death-rate step documented in §4.5, but it is the main reason `RHO_D_SHOCK_SD` is held
rather than narrowed. 2026-10-07 and 2026-10-08 remain blank for cases and deaths.

**(f) External corroboration of the ledger, recorded but not used as input.** Three independent
consumers of the same national data quote totals that match the repository exactly at matching
dates: **WHO DON622** (published 2026-10-23) quotes 9 704 / 4 687 as of 2026-10-20 and the
repository carries 9704 / 4687 on that date; **ECDC's event page** (data to 2026-10-20) quotes
9 704 confirmed cases, 4 687 deaths, 1 041 in isolation and 2 595 recovered, and the repository
carries 9704 / 4687 / 1041 / 2595; **X1** quotes "9704 laboratory-confirmed cases" at its
2026-10-20 cut-off. **There is no disagreement to report between the series and any external source
this week, and no count was taken from any of them.**

**(g) NEW AND LOAD-BEARING — the two WHO death-location denominators are exact increments of the
repository's confirmed-death column.** Tested in evidence §9 against the repository alone:

* DON619 (report date 2026-10-08): `D(2026-10-06) − 372 = 4205 − 372 = 3833 = D(2026-09-24)` ✓
* DON622 (data as of 2026-10-20): `D(2026-10-20) − 482 = 4687 − 482 = 4205 = D(2026-10-06)` ✓

The two windows therefore **tile the confirmed-death column without gap or overlap**
(2026-09-25…2026-10-06 and 2026-10-07…2026-10-20). This retires last run's standing caveat that the
DON said "reported deaths" without a case classification, and the "unexplained 7-unit gap" recorded
as uncertainty #2 — the composition is over **confirmed** deaths, and by construction no B5
"probable" (unswabbed, epidemiologically-linked) death can be inside it. It is the strongest
alignment check between an external indicator and this ledger that this nowcast has had, and it is
why `s` is rebuilt in §4.3.

### 1.3 What the ledger says about itself, at the anchor

| Indicator | Value (2026-10-24) | Prior run (anchor 2026-10-18) |
|---|---|---|
| anchor confirmed cases / deaths | **9964 / 4841** | 9552 / 4602 |
| crude CFR | 4841 / 9964 = **0.4858** | 0.4818 |
| outcome-resolved share (D+R)/C | (4841 + 2670)/9964 = **0.7538** | 0.7487 |
| deaths / resolved outcomes D/(D+R) | 4841 / 7511 = **0.6445** | 0.6435 |
| suspect-isolation census | **1008** (peak 1130 on 10-22) | 937 |
| funnel ratio (census ÷ 7-day confirmation rate) | **13.86 d** (range 12.80–16.90 d over the last 11 days) | 13.50 d |
| 7-day rates | **72.7 cases/day, 40.0 deaths/day** | 69.4 / 31.6 |
| incremental CFR, last 7 / 14 / 21 / 28 d | **0.5501 / 0.5122 / 0.5120 / 0.4955** | 0.4547 / 0.4784 / 0.4721 / 0.4783 |
| `national_cumulative_suspected_cases` | 270 (2026-08-04) | dark **84 days** |
| `national_cumulative_suspected_deaths` | 91 (2026-07-11) | dark **108 days** |
| `national_suspected_cases_under_investigation` | 13 393 (2026-08-04) | dark **84 days**; 13 393/3973 = **3.37** pending investigations per confirmed case at that date |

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

Unchanged from the 2026-10-20 run; a targeted search this week again found **no new BDBV CFR study,
no serosurvey and no capture–recapture analysis for this outbreak**. Reproduced because each is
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
| **X7** | **WHO Disease Outbreak News 2026-DON622, "Ebola disease caused by Bundibugyo virus, Democratic Republic of the Congo, Kenya and Nigeria", published 2026-10-23, DRC data as of 2026-10-20** — <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON622> | **NEW and the most load-bearing source this run.** "Of the **482 deaths** reported since the 8 October update, **307 occurred in communities and 175 in treatment centres**" (307/482 = **0.6369**; no cumulative split given). Contact follow-up: "**30 130 contacts** were under follow-up across six provinces", of which "**24 017 were seen in the previous 24 hours**, a follow-up rate of **79.7%** against a **required threshold of 95.0%**"; **two provinces met the threshold and four did not**. Geography: "**66 health zones across eight provinces**", of which **50 reported a new case in the preceding 21 days**. "sustained, high-level transmission"; the high share of community deaths shows "challenges in **early case detection and timely access to appropriate care**"; a "concurrent humanitarian crisis". **No alert-testing, SDB or known-contact-yield indicator is given for DRC.** No count from it enters any arithmetic; the two **shares** do (§4.3), and §1.2g cross-walks the 482 to the ledger |
| **X1** | **epiforecasts, "Estimating the current size of the 2026 DRC Bundibugyo virus outbreak"**, dev build — <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/national>, <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/summary>, <https://epiforecasts.io/BVDOutbreakSize/dev/limitations>, <https://epiforecasts.io/BVDOutbreakSize/dev/methods> | **Re-read this run at a NEW vintage: data cut-off 2026-10-20, page updated 2026-10-23 — four days behind this anchor, against eight last run.** Verified this vintage: infections to date, reported and unreported, **30% 19 852–23 821, 60% 17 752–26 643, 90% 14 896–32 793**; **9 704** laboratory-confirmed cases at the cut-off; "roughly **1.5–3.4×** as many infections"; `p_drc` 30% **0.490–0.604**, 60% 0.435–0.673, 90% **0.343–0.815**; `death_confirmation` 30% **0.416–0.517**, 60% 0.367–0.591, 90% 0.290–0.717; **newly surfaced `death_ascertainment` 30% 0.880–0.916, 60% 0.851–0.932, 90% 0.788–0.954**; CFR 30% 0.46–0.52, 90% 0.38–0.60; **delay-corrected confirmed-case CFR 46.9% (90% CrI 43.3–50.8%)**. **Convergence:** the joint fit "passes the convergence checks with warnings" — worst R-hat **1.03**, lowest bulk ESS **60**, 1 divergent transition in 2000 draws (better than last vintage's 1.04 / 43); but **across all 12 fits the worst R-hat is 2.19 and the lowest bulk ESS is 6, both in the deaths (DRC) fit**. Limitations re-verified verbatim: "**Provincial testing enters the prior, not the likelihood**"; most quantities rest on weakly-informed priors and "**their posteriors largely track those priors**"; "**every estimate is a model-based extrapolation under strong assumptions, not a measurement**"; "We do not have a line list, information on case definitions or reporting completeness" |
| **X8** | **ECDC, public-health event 2026-EIP-00026, update dated 2026-10-22 (data to 2026-10-20)** — <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-10-22> | **NEW this run, used for geography and qualitative judgement only.** Provincial distribution of cumulative confirmed cases: **Ituri 7 040 (72.5% of 9 704)**, Nord-Kivu 2 146, Haut-Uélé 421, Tshopo 76, Bas-Uélé 13, Sud-Kivu 3, Nord Ubangi 3, Sud Ubangi 2; **66 of 178 health zones across eight provinces**; contact follow-up **79.7%**. Judgement: "Given the **gaps in epidemiological information and limited follow-up of contacts, it is likely that the outbreak in DRC is larger than is currently being reported**"; DRC case and death data are "**under continuous review and harmonisation**". **No count from it enters any arithmetic** (§1.2f records only that its totals match the repository) |
| **X4** | WHO Disease Outbreak News 2026-DON619, report date **2026-10-08** — <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON619> (fetched 2026-10-13; superseded by X7 on 2026-10-23) | "**264 of the 372 reported deaths occurred in communities and 108 in treatment centres**" (264/372 = **0.7097**). Contact follow-up **87.6% (16 Sep) → 74.7% (25 Sep) → 82.0% (27 Sep) → 80.4% with 23 741 of 29 535 contacts reached as of 4 Oct**; "a persistent gap in the ability to monitor exposed people consistently throughout the **21-day follow-up period**"; "Confirmed cases have now been identified in **64 health zones across seven provinces**". Risk: **very high** in DRC. Still used, now as the *earlier* of two tiling death-location measurements (§4.3) |
| **X5** | Kenya MoH / WHO AFRO — first imported BVD case confirmed **2026-10-06**; third case found in quarantine **2026-10-16** (<https://www.afro.who.int/countries/kenya/news/who-supports-kenyas-ebola-response-third-case-found-early-quarantine>, fetched 2026-10-20); X7 reports **nine** Kenyan cases to 2026-10-20 and one imported case in **Nigeria** confirmed 2026-10-20 | **Qualitative only, n small.** The Kenyan index case became symptomatic in DRC, travelled by road via Beni to Kampala and flew to Nairobi, and was confirmed only after death abroad — one concrete instance of a symptomatic BDBV case moving across DRC without entering its confirmed column. The Nigerian case was a traveller via Uganda. **No count from these sources enters any arithmetic**; they shade and widen D5's leg A and do not move it this run |
| **X3** | WHO, "Second meeting of the IHR Emergency Committee …", **2026-08-28** — <https://www.who.int/news/item/28-08-2026-second-meeting-of-the-ihr-emergency-committee-on-the-epidemic-of-ebola-bundibugyo-virus-disease-in-the-democratic-republic-of-the-congo---meeting-report> (fetched 2026-10-06; a search on 2026-10-27 again found **no third EC meeting**, so this remains the EC's current statement, now nine weeks old) | "Available modelling suggests that **substantial under-ascertainment may be occurring, with the true number of infections potentially three- to four-fold higher**"; "**Deaths are considered a more reliable indicator of epidemic growth, given higher relative ascertainment of fatal outcomes**"; "**only approximately 20% of BVD cases being identified through the follow up of listed contacts, and 40% of the BVD cases eventually linked to a chain of transmission**"; "the **average of 13 listed contacts per BVD case**"; "some affected areas remain **outside government control**" |
| **X2** | WHO DON 2026-DON618, 2026-09-25 (fetched 2026-10-06) | "**83.4%** of identified contacts were successfully monitored … **26 980 contacts seen out of 32 342**"; "the continuously high CFR, and especially the **continuous high rate of deaths occurring in communities**, highlights … the persistent challenges in **timely case detection**"; "**conflict, insecurity, displacement, and limited access to basic services** continue to affect outbreak control" |
| **X6** | WHO AFRO external situation report 21, data as of 2026-10-04 (fetched 2026-10-20) | "**64 health zones across seven provinces**"; **Ituri 75.0% of cumulative confirmed cases**. Superseded this run by X7/X8 for geography |
| S1 | Kabasele D., Meyer E., Kabore I., et al., *MMWR* 2026;75:554–556, published 2026-09-10, **indicators as of 2026-08-21** — <https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm> (fetched 2026-09-29) | "An average of **10.6 contacts were identified per confirmed case (target ≥20)**"; new cases previously identified as known contacts **15%–20% (target >90%)**; alerts investigated within 24 h **83%**; "**Laboratory testing was performed for 72% of validated alerts (target >90%)**"; "**59%** of confirmed Ebola deaths are occurring **outside an ETU** (target = 0%)"; "**49%** of affected health zones had at least one **SDB team**". **Now nine weeks old** |
| S2 | WHO DON 2026-DON602, 2026-05-16 (fetched 2026-09-29) | "a critical **four-week detection gap**"; "**a large number of community deaths** … potentially associated with unsafe burial practices"; 273 403 displaced persons in Ituri |
| S3 | WHO DON 2026-DON617, 2026-09-10 (fetched 2026-09-29) | "**85.3%** … **21 359 contacts seen out of 24 719**"; restricted healthcare access in "mining communities, informal settlements and sites for internally displaced persons" |
| S4 | Fujiwara S., Nishiura H., *New Microbes New Infect* 2026;72:101811 (fetched 2026-09-29) | R₀ from suspected **and** confirmed **3.26** vs **8.90** from confirmed only; "the actual incidence is **substantially greater than reported count**"; RT-PCR capacity "as small as **40 testing per day** by early June 2026" |
| S5 | Verheyden J.G.L., et al., medRxiv 2026.08.19.26360792 v2 (fetched 2026-09-29) | "**no zone-specific ascertainment data** with which to test this directly" |
| S6 | Mooring E.Q., et al., *MMWR* 2026;75(22):285–289 (fetched 2026-09-29) | "the true number of BVD deaths … is **unknown**. Some deaths from BVD **might not have been confirmed**" |
| S7 | *Cureus* editorial, July 2026 (fetched 2026-09-29) | "contact follow-up in Ituri province is only 21%". **Recorded as a conflict with X2/X4/X7/S3's national figures, not used**; it widens rather than moves |

**Abstentions and non-use, recorded this run.**
(i) The preprint "Active Case Finding, Surveillance Cascade and Response Bottlenecks During the 2026
Bundibugyo Virus Disease Outbreak in the DRC" (preprints.org 202609.0256) **again returned HTTP 403**
on its `/v1` page. Its cascade figures remain unverified and unused (§7.16).
(ii) The Lancet ID "recalibrated stochastic modelling study" of Ituri outbreak size
(<https://www.sciencedirect.com/science/article/abs/pii/S1473309926003208>) **again returned HTTP
403** and contributed nothing, as in the 2026-10-06 and 2026-10-13 runs.
(iii) **No WHO AFRO external situation report with surveillance indicators could be retrieved past
no. 21.** The AFRO DRC publications index lists a report **23 with data as of 2026-10-19**, but its
landing page returned HTTP 404 and no alternate node URL resolved to it; its indicators are
therefore **unused**, and X7 (DON622, data as of 2026-10-20, one day later) is the current
indicator source in any case.
(iv) **No third IHR Emergency Committee meeting exists** (searched 2026-10-27), and **no new MMWR**
on this outbreak has appeared since S1.
(v) From X1 only the **ratio** (and its 30%/90% infection quantiles, read against its own stated
confirmed denominator) enters the arithmetic; its delay-corrected CFR and its `death_ascertainment`
and `death_confirmation` posteriors enter only as **controls**, never as values.
(vi) X7's "307 of 482" and X4's "264 of 372" are **composition indicators** (shares), exactly as
S1's "59%" is; no count from them enters any cumulative total — §1.2g uses the repository's own
confirmed-death column to validate their denominators.

### 1.7 Analysis scripts (this run)

| Script | Purpose |
|---|---|
| `reasoning/code/underreporting_evidence_2026-10-27.py` | Provenance audit (mirror frontier, the post-frontier scrape rows, the retrospective validation of the rows the mirror has since absorbed, the conflict ledger, the superseded-SitRep ledger); **independent derivation of `anchor_date` from the CSV text**; validation of the previous run's anchor; the M1 delay-adjusted CFR with the full delay / post-mortem / κ / free-delay-back-calculation battery **plus a mirror-frontier re-run as a provenance control**; the M4 window decomposition; the M7 multi-stream test; the funnel ratio; the in-transit pool used by §4.7; the dark-indicator census; a monotonicity audit; and **new §9, the DON death-location cross-walk and the death-weighted segment weights**. Imports `scripts/underreporting_cfr_deconv_2026-09-15.py` **unmodified** (read only) and overrides only its three date constants, so the estimator is the vetted one driven to this week's dates |
| `reasoning/code/underreporting_nowcast_2026-10-27.py` | 400 000-draw Monte Carlo (seed 20261027). Every judgement call is a named, documented constant in its PARAMETERS block; the ρ_d leg-1 mapping is a named function of (s, q) and `s` itself is now a named function of the repository's segment weights and the external shares. **Writes the CSV** and prints the sensitivity grid reproduced in §5 |
| `reasoning/code/underreporting_attrib_2026-10-27.py` | Attribution: re-runs the identical combination under last run's parameters on last run's data, last run's parameters on **this** run's data, and this run's parameters on this run's data, plus one-at-a-time parameter swaps — so the move between the two publications splits into data and judgement (§6) |
| `reasoning/code/underreporting_selfcheck_2026-10-27.py` | **943** automated validity / coherence / schema / precision / provenance checks on the output CSV — all pass (§8). It re-derives `anchor_date` and the anchor values from `data/processed/` **without importing the generator**, checks the anchor against the metadata's SitRep entry, re-derives the DON cross-walk and the whole `s` → confirmed/known chain from the CSV alone, and confirms the previous round's output file is untouched |

Run with `/usr/bin/python3.13` (numpy 2.5.3; `scipy` 1.18.1 was installed into the host interpreter
this run because the vetted deconvolution module imports it and it was absent — no repository file
was changed to accommodate that). No file outside `forecasts/underreporting/`, `reasoning/code/` and
this document was created or modified. No `git` command was run.

---

## 2. Frame

* `forecast_date` = **2026-10-27**; information cutoff **2026-10-27T00:00Z**; nothing published after
  it is used.
* Country = **DRC** only. Other countries enter only through the spillover forecast. (The Kenyan and
  Nigerian cases X5 are used only as qualitative evidence about *DRC* case detection.)
* **`anchor_date` = 2026-10-24**: the latest date on or before the cutoff on which the DRC series
  reports either cumulative confirmed cases or deaths. On that date it reports both, and it is also
  the series end. `anchor` = **9964 confirmed cases, 4841 confirmed deaths**. Derived from the CSV
  text by the evidence script and re-derived independently by the self-check script.
* **Target.** Of all true BDBV cases (by symptom onset) and deaths (by date of death) in DRC up to
  2026-10-24, whether or not ever tested, the fraction **ever** reported as a confirmed case or
  confirmed death — *including reports that arrive after the anchor*. Cases and deaths still in
  transit through the funnel are **not** underreporting here; they belong to the late-reporting task.
* **"True cases"** means symptomatic BDBV disease meeting the case definition. Asymptomatic and
  paucisymptomatic infection is deliberately excluded (see §4.7 and §7.10).

---

## 3. Evaluation of the 2026-10-20 forecast against what has since been reported

Ascertainment is never directly observed, so "evaluation" means: did the ledger's subsequent
evolution behave as that run's reasoning said it would, and were its stated premises confirmed?

| The 2026-10-20 run said | What the ledger / the literature now shows | Verdict |
|---|---|---|
| "the anchor row is scrape-supplied (2 d past the frontier) but the scrape layer has been tested and passed" | The mirror advanced to 2026-10-21, so that row (2026-10-18) is now **mirror-carried with identical values in all four columns** (9552 / 4602 / 2550 / 937). Two consecutive anchors have now been validated this way | **Premise confirmed again** |
| ρ_c 0.545 (90% 0.401–0.709), factor 1.83 | X1's new vintage puts the confirmed share at 1/2.2503 = **0.4444** before target alignment and 1.10/2.2503 = **0.4888** after (drawn median 0.488) — inside that run's 50% interval. The ledger's own CFR excess moved from 1.339 to **1.349** | **Not falsified; centre holds** (published 0.543) |
| ρ_d 0.710 (90% 0.532–0.850), factor 1.41, with `s` fixed at 0.70 and the caveat that X4's "264/372" had an unstated case classification and an unexplained 7-unit gap | **X7 (DON622) arrived, and the cross-walk resolved the caveat.** Both DON denominators are exact confirmed-death increments (§1.2g), so the classification question is settled in the DON's favour; and the new fortnight reads **307/482 = 0.637**, below the previous 0.710. The cumulative, death-weighted share is **0.6405**, not 0.700 | **Partly falsified in the stated direction: `s` was too high, and reading it off one fortnight was the wrong construction.** ρ_d rises 0.710 → **0.718** |
| "the one unmeasured, dominant lever on ρ_d is known/true, with no measurement anywhere" | X1 now surfaces a **`death_ascertainment`** posterior, 30% **0.880–0.916**, 90% 0.788–0.954 — the first external estimate of anything resembling this leg. It sits **above** this build's 0.842 | **Still unmeasured directly, but newly bracketed from above** — which argues for holding, not lowering, the leg |
| "the six-reading cCFR decline has stopped … a slow drift" and p_obs's spread was narrowed on that reading | The drift **reversed**: 0.4955 (10-16, 10-18) → **0.4975** (10-21) → **0.4990** (10-24), on a 7-day death rate of 40.0/day against 31.7/day a fortnight earlier | **Wrong direction.** The narrowing is not extended; `P_OBS_LOGIT_SD` is held at 0.190 rather than cut again |
| "the funnel **eased** to 13.50 d — last week's loading was transient, throughput improved" and D5's weight was raised 0.14 → 0.15 on it | The funnel went back up: 14.81 (10-20), 15.65 (10-21), **16.90 (10-22)**, 15.46 (10-23), 13.86 d at the anchor, on a census that peaked at 1130 | **The indicator is oscillating (12.80–16.90 d over eleven days), not trending.** The 0.01 given to D5 on it is taken back (§4.7) |
| "D1b's first window **clips at 1**, biasing that route up — one reason it carries less weight" | With the windows re-cut to this anchor, window 1's `p_obs,w` is **0.4102**, above p_bench 0.370, so **nothing clips** and the recombination is now unbiased in that respect | **Caveat retired this run** (uncertainty #14 downgraded) |
| D6 read off X1 at 2.2262×, with an eight-day vintage lag as the reason to cut its weight | A fourth vintage lands at **2.2503×** with a **four-day** lag: 2.242 (09-27) → 2.204 (10-10) → 2.226 (10-10 refreshed) → **2.250** (10-20), a 2.1% band while the confirmed total at those cut-offs grew 19.6% | **Stability confirmed on four vintages; the lag argument that cut the weight has half-lapsed**, so 0.01 is given back |
| "the non-circular cross-check on ρ_d is two-sided: D4 0.814 above, D6 0.661 below, D2 0.710 between" | Still two-sided: **D4 0.820 above, D6 0.658 below, D2 0.718 between** | **Holds** |

**What changed as a result.** (i) `s` is rebuilt as a **death-weighted cumulative** share, 0.700 →
**0.6405**, lifting `confirmed/known` 0.835 → **0.844** and ρ_d 0.710 → **0.718**; its sd narrows
0.075 → **0.072** because the classification ambiguity is resolved and the apparent S1-vs-DON
conflict turns out to be two different periods. (ii) `P_OBS_LOGIT_SD` is **held** at 0.190 instead
of being narrowed again, because the cCFR drift reversed. (iii) D6 is re-read at **2.2503×** with
its log-sd narrowed 0.275 → **0.270** (lag halved, fourth stable vintage) and its weight restored
0.24 → **0.25**. (iv) D5's weight is returned 0.15 → **0.14**, symmetrically with the funnel
indicator that earned it. (v) Everything else — p_bench, known/true, D4, both D5 legs, `q`, both
structural shocks — is **held**, with reasons given in §4.

---

## 4. The signals

All arithmetic below is reproduced by the scripts in §1.7.

### 4.1 D1 — delay-adjusted CFR versus the BDBV benchmark (→ **cases**)

The crude CFR (0.4858) is biased **down** because 24.6% of confirmed cases still have no recorded
outcome; the naive resolved CFR (0.6445) is biased **up** because deaths resolve faster than
discharges. M6 states why the corrected figure is informative at all: a CFR measured on detected
cases exceeds the population CFR because the undetected are disproportionately mild. Deconvolving
the repository's own daily series against the B1 delay pmfs:

| Estimator | Adjusted CFR among **ascertained** cases |
|---|---|
| **Nishiura (M1), B1 central delays, u_T = 0.9736** | **0.4990** |
| Joint deaths+recoveries Poisson MLE at κ̂ = **0.5802** | **0.4990** (agreement to 4 dp) |
| Same estimator stopped at the MIRROR FRONTIER 2026-10-21 (no post-frontier scrape row) | 0.4975 (difference **0.0016**) |
| Free-delay back-calculation, full series | 0.506 *(sd pegs the bound)* |
| … mature (06-13) / 12 wk (08-01) — **identified** | 0.509 / 0.510 |
| … 9 wk (08-22) / 7 wk (09-05) — **identified** | 0.493 / 0.493 |
| … 5 wk (09-19) — **identified** | 0.495 |
| … 4 wk (09-26) | 0.499 *(sd pegs)* |
| … 3 wk (10-03) — **identified** | 0.506 |
| Delay sensitivity: fast 2.5/4.0 · onset-basis 7.5/6.8 · slow 9.0/5.0 | 0.4932 · 0.5106 · 0.5162 |
| Post-mortem-confirmation mixture φ = 0.2 / 0.35 / 0.5 | 0.4967 / 0.4949 / 0.4932 |
| *External control (not an input):* X1's delay-corrected **confirmed-case** CFR | *0.469 (90% CrI 0.433–0.508)* |

Expanding-window cCFR: 0.5084 (09-02) → 0.5020 (09-16) → 0.4986 (09-26) → 0.4962 (10-06) → 0.4966
(10-10) → 0.4955 (10-16, 10-18) → 0.4975 (10-21) → **0.4990 (10-24)**. The eight-reading decline has
**reversed**.

→ **p_obs = 0.4990, logit-normal sd 0.190** (held; draws: median 0.499, 50% 0.467–0.531, 90%
0.422–0.577). The interval covers the crude 0.4858, the post-mortem floor 0.4932, the fast-delay
case 0.4932, the whole identified back-calculation range 0.493–0.510, the slow-delay ceiling 0.5162
**and X1's independent 0.469 (90% 0.433–0.508)**.

**p_bench — the CFR under complete ascertainment. HELD at mean 0.370, sd 0.082.** Draws: median
0.368, 50% [0.313, 0.425], 90% [0.240, 0.509].

The mean rests on B3g, the only ascertainment-*adjusted* BDBV CFR: 0.314 (95% CrI 0.218–0.428)
pre-intervention, with a measured ~15% under-ascertainment that, applied symmetrically to the two
primary BDBV investigations, pools them at `(39+34)/((116+62)/0.85) = 73/209.4 = 0.349` against
their uncorrected `73/178 = 0.410`. It is held up from 0.349/0.314 by B3c's in-ETC 0.50, by B3f's
+3.8 pp/day diagnostic-delay coefficient applied to a far more delayed and insecure setting, and by
the fact that a per-case probability is properly **case-weighted** (keeping the centre nearer the
pool than the outbreak-level meta-analytic figures B3d 0.328, B3e 0.34, B3f 0.248). Both mean and sd
are held because **no new BDBV CFR evidence arrived**; the sd stays at 0.082 because X1's structural
CFR per *infection* for this outbreak is **0.46–0.52 (30%), 0.38–0.60 (90%)** — essentially the
observed confirmed-case CFR, implying **no CFR excess at all** — and that reading belongs in the
upper tail, not the centre, because X1's own limitations page says most posteriors "largely track"
weakly-informed priors and that "every estimate is a model-based extrapolation under strong
assumptions, not a measurement".

**Arithmetic.** With ρ the reporting rate, `p_obs = (ρ_d/ρ_c)·p_true`, so (M2 generalised)

> **ρ_c = ρ_d × p_bench / p_obs = ρ_d × 0.370 / 0.4990 = 0.7415 · ρ_d.**

The **34.9% CFR excess** over benchmark (0.4990 / 0.370 = **1.349**) is the arithmetic signature of
missing **milder** cases: a missed mild case removes a survivor from the denominator only.

→ **D1 ρ_c = 0.519, 50% [0.426, 0.624], 90% [0.310, 0.795].**

### 4.2 D1b — the same identity per 4-week window (→ **cases**)

Applying one cumulative cCFR to a 23-week ledger assumes constant ascertainment; B6 measured the
opposite. Method M4, recombined as a true-case-weighted harmonic mean (printed verbatim by the
generator; window edges move with the anchor, so individual `p_obs,w` values are not comparable week
to week):

| window | ΔC | ΔD | raw ΔD/ΔC | **p_obs,w** | ρ_c,w/ρ_d at p_bench 0.370 |
|---|---|---|---|---|---|
| 2026-06-07 … 07-04 | 1046 | 415 | 0.397 | **0.4102** | 0.9020 *(no longer clipped)* |
| 2026-07-05 … 08-01 | 2187 | 1151 | 0.526 | **0.5720** | 0.6468 |
| 2026-08-02 … 08-29 | 2293 | 1254 | 0.547 | **0.5433** | 0.6811 |
| 2026-08-30 … 09-26 | 2026 | 990 | 0.489 | **0.4742** | 0.7802 |
| 2026-09-27 … 10-24 | 1897 | 940 | 0.496 | **0.5007** | 0.7390 |

Recombined: `9449 / (1046/0.9020 + 2187/0.6468 + 2293/0.6811 + 2026/0.7802 + 1897/0.7390) =
9449 / 13070 = **0.7229**`, against the cumulative form's 0.370/0.4990 = **0.7415** — a **2.5%
downward** correction (2.2% last run). Two things changed in the profile. First, the **first window
no longer clips at ρ_c,w = ρ_d**, which retires the known upward bias in this route. Second, the
monotone easing of the CFR excess that held for four consecutive runs has **stopped**: the newest
window's `p_obs,w` of 0.5007 is above the previous window's 0.4742, i.e. case ascertainment stopped
improving relative to death ascertainment in the four weeks to this anchor.

→ **D1b ρ_c = 0.505, 50% [0.415, 0.602], 90% [0.303, 0.737].** D1 and D1b share the same
delay/model shock draw-by-draw (the generator shifts every `p_obs,w` by the same logit deviation as
the cumulative `p_obs`), so they are coherent rather than two independent guesses.

### 4.3 D2 — community deaths, unsafe burials, the confirmed-only ledger (→ **deaths**)

ρ_d is built as **(confirmed ÷ known) × (known ÷ true)** — Gibbons' two-level pyramid (M5), where
*known/true* is **under-ascertainment** (a death that never reaches any part of the system) and
*confirmed/known* is **underreporting** (a death the system knows of but never swabs, so it never
enters the confirmed column). `underreporting_factor` in the CSV *is* Gibbons' MF.

#### 4.3.1 confirmed/known — **rebuilt this run**: Beta(0.844, sd 0.072)

Deaths inside a treatment centre are confirmed by construction. With `s` = the share of **confirmed**
deaths occurring **outside** a treatment centre, `a` = the treatment-centre share of **known**
deaths and `q = P(a known out-of-centre death is ever confirmed)`:

> `a = q(1−s) / (s + q(1−s))`,  `confirmed/known = a + (1−a)q`.

**The change this run is in `s`, and it is both a new measurement and a better construction.**

*The measurement.* X7 (DON622) reports 307 of 482 deaths in communities over 2026-10-07…2026-10-20
= **0.6369**, against X4's 264/372 = **0.7097** over 2026-09-25…2026-10-06 and S1's **0.59** as of
2026-08-21. At these denominators the binomial standard errors are ±0.022 and ±0.024, so the
0.073 fall between the two DON windows is ≈2.3 SE — a real, if modest, improvement.

*The construction.* ρ_d is a **cumulative-to-date** quantity, so leg 1 needs the **cumulative**
out-of-centre share, not the latest fortnight's. The previous five runs used the latest reading as
a proxy, which is defensible only while the share is stable; three readings spanning the outbreak
now show it is not. Because §1.2g established that both DON denominators are exact increments of the
repository's confirmed-death column, the cumulative share can be built with **weights taken from the
ledger** and **shares taken from the three published measurements**:

| segment | confirmed deaths (from the repository) | share applied | source of the share |
|---|---|---|---|
| start … 2026-08-21 | **2606** | **0.620** | S1's 0.59 + `S_EARLY_UPLIFT` 0.03 |
| 2026-08-22 … 2026-09-24 | **1227** | **0.6648** | unmeasured — midpoint of the neighbours |
| 2026-09-25 … 2026-10-06 | **372** | **0.7097** | X4 (DON619), 264/372 |
| 2026-10-07 … 2026-10-20 | **482** | **0.6369** | X7 (DON622), 307/482 |
| 2026-10-21 … 2026-10-24 | **154** | **0.6369** | unmeasured — carries X7 |
| **total** | **4841** (= the anchor exactly) | **s = 0.6405** | |

`s = (2606×0.620 + 1227×0.6648 + 372×0.7097 + 482×0.6369 + 154×0.6369)/4841 = 3100.6/4841 =
**0.6405**`.

Two named judgements sit inside that table. **`S_EARLY_UPLIFT = 0.03`**: S1's wording ("59% of
confirmed Ebola deaths *are occurring* outside an ETU") reads as a current-period indicator, so
extrapolating it back across the first 2606 deaths probably *understates* a phase that carried S2's
"critical four-week detection gap", S2's "large number of community deaths … potentially associated
with unsafe burial practices", S4's ~40 tests/day capacity and S1's own 49% SDB-team coverage. The
uplift corrects the direction without pretending to a measurement; it is deliberately small, and
§5's sensitivity row shows the whole defensible span of `s` (0.59 to 0.75) moves ρ_d only from 0.728
to 0.706. **`S_GAP_RULE = "midpoint"`**: the 2026-08-22…2026-09-24 segment (1227 deaths, 25% of the
cumulative total) has no measurement at all and is interpolated between its neighbours.

Worked at the applied values `s = 0.6405`, `q = 0.77`:
`a = 0.77 × 0.3595 / (0.6405 + 0.77 × 0.3595) = 0.27683/0.91733 = **0.3018**`;
`confirmed/known (mechanistic) = 0.3018 + 0.6982 × 0.77 = **0.8394**`;
blended 0.75/0.25 with the mature-response analogue 0.878 →
`0.75 × 0.8394 + 0.25 × 0.878 = **0.8491**`; published at **0.844** (the standing −0.005 shade onto
the mechanistic side).

| s | a (at q = 0.77) | confirmed/known (mechanistic) | blended 0.75/0.25 with 0.878 |
|---|---|---|---|
| 0.59 (S1 verbatim) | 0.3486 | 0.8502 | 0.8571 |
| 0.6206 (no early uplift) | 0.3201 | 0.8436 | 0.8522 |
| **0.6405 (applied)** | **0.3018** | **0.8394** | **0.8491** |
| 0.6688 (the two DON windows alone) | 0.2766 | 0.8336 | 0.8447 |
| 0.70 (last run's applied value) | 0.2481 | 0.8271 | 0.8398 |
| 0.75 | 0.2042 | 0.8170 | 0.8322 |

`q = 0.77` is **held** (S1's 72% of validated alerts laboratory-tested, shaded **up** by 0.05 because
the target here is *ever* confirmed and fatal alerts attract post-mortem swabbing, shaded **down**
from anything higher by S1's 49% SDB-team coverage and B13's 1.73× insecurity odds of burial
failure). X7 carries **no** alert-testing or SDB indicator for DRC, so S1 is now nine weeks old.

The sd narrows **0.075 → 0.072**: the classification ambiguity is resolved by the cross-walk, the
apparent S1-vs-DON619 conflict turns out to be two different *periods* rather than two contradictory
measurements, and there are now three readings instead of two. It is not narrowed further because
1381 of the 4841 cumulative deaths (28.5%) sit in the two unmeasured segments, because the backward
extrapolation of S1 is an assumption, and because `q` — which dominates this leg's spread — is
unmeasured since 2026-08-21.

#### 4.3.2 known/true — Beta(0.842, sd 0.084). **HELD, both parameters.**

Deaths that never generate any alert at all. This week's evidence is two-sided and nets to a hold.

*Up.* The contact roster **recovered**: X7 reports **30 130** contacts under follow-up across six
provinces with **24 017** seen in the previous 24 h (**79.7%**), against X4's 29 535 listed / 23 741
seen (80.4%) as of 2026-10-04 — the roster is **+2.0%** after a fortnight in which it had fallen
8.7%, and coverage is essentially flat (−0.7 pp). The reversal on which the 2026-10-13 run lowered
this leg from 0.845 to 0.842 has itself reversed; re-raising on one fortnight would be
noise-chasing, so the move is simply not repeated. Independently, X1 now publishes a
**`death_ascertainment`** posterior (30% 0.880–0.916, 90% 0.788–0.954) — the closest thing that
exists to an external estimate of *this* leg — and it sits **above** 0.842, i.e. this build is the
conservative one. It is not used as an input: it comes from the fit whose disclosed diagnostics are
the worst in X1's entire battery (deaths (DRC) fit: worst R-hat **2.19**, lowest bulk ESS **6**).

*Down.* The outbreak keeps spreading into less-surveilled ground — **66 health zones across eight
provinces** (X7) against 64 across seven a fortnight ago, with **Ituri's share of cumulative
confirmed cases down from 75.0% to 72.5%** (X8) — and X7 restates the follow-up requirement as
**95.0%** (not the 85% target X4 quoted), with **four of six provinces below it**.

Held up structurally, as before, by X3's "higher relative ascertainment of fatal outcomes" and by
the fact that **64–71% of *confirmed* deaths are community deaths**, which proves community deaths
reach and pass through the system at scale rather than vanishing. There is still **no direct
measurement** of this quantity, so the sd stays wide.

#### 4.3.3 combination

Product mean `0.844 × 0.842 = 0.71065`, plus a logit-scale structural shock **held at 0.102**.
*Narrowing pressure:* the scrape layer passed its retrospective test for a second consecutive week;
no value was revised; the superseded-SitRep ledger is unchanged; and the DON cross-walk ties two
independent external composition indicators to the ledger exactly. *Holding it back:* the anchor
sits **three** scrape days past the frontier (two last run) and over those days the scrape rows
imply 38.0 deaths/day against the mirror-carried fortnight's 34.7 — a ratio of **1.10×**, the
largest post-frontier divergence of the last five runs; and the death stream changed level sharply
(7-day rate 31.6 → 40.0/day), which makes any cumulative composition read at the anchor less settled.

→ **ρ_d = 0.718, 50% [0.648, 0.780], 90% [0.542, 0.855]** (was 0.710, 90% 0.532–0.850).

### 4.4 D3 — funnel pressure, testing backlog, contact-tracing gaps, access (shape the shocks)

*The funnel oscillated, and last week's "improvement" did not hold.* Census ÷ 7-day confirmation
rate: 13.70 d (09-26) → 13.07 (10-02) → 14.81 (10-06) → 15.24 (10-10) → 13.06 (10-13) → 12.80
(10-16) → 13.50 (10-18) → 14.81 (10-20) → 15.65 (10-21) → **16.90 (10-22)** → 15.46 (10-23) →
**13.86 d** (anchor). The census peaked at **1130** on 10-22 against confirmations of ~66–73/day.
Over eleven days the ratio has ranged 12.80–16.90 d with no trend: the honest reading is that this
indicator is **noisy at weekly frequency**, which is why it moves neither D5's legs nor their spread
this run, and why the 0.01 of weight it earned last week is given back (§4.7).

*Contact tracing — re-measured, and roughly flat.* X7 (data as of 2026-10-20): coverage **79.7%**,
**24 017 of 30 130**, against a **95.0%** required threshold, with four of six provinces below;
X4 had 80.4%, 23 741 of 29 535 as of 2026-10-04. The roster recovered 2.0% after falling 8.7%.
Yield remains poor and unrefreshed: X3's "only approximately **20%** of BVD cases identified through
follow-up of listed contacts, and **40%** eventually linked to a chain of transmission" (i.e. 60% of
confirmed cases cannot be linked to any chain) and S1's "15–20% previously identified as known
contacts" still stand. Read with B8b (contact tracing in a *better*-resourced DRC outbreak found 99%
of case-patients with any contacts but only 48% of those whose contacts became infected), detection
remains overwhelmingly presentation-driven. S7's "21% in Ituri" is irreconcilable with the national
figures without both denominators and is used only to widen.

*Suspected cases never tested.* S1: **72%** of validated alerts laboratory-tested (target >90%),
**83%** of alerts investigated within 24 h. S4 gives the upstream reason for the early phase:
testing capacity "as small as 40 per day by early June 2026". **Nine weeks old and unrefreshed** —
X7 carries no alert indicator for DRC; carried in D5's leg B and in ρ_d's `q`.

*Access, care-seeking and geography.* X7/X8 are the current geographic statement: **66 health zones
across eight provinces**, 50 of them with a case in the preceding 21 days, with **Ituri at 72.5%**
of cumulative confirmed cases (7 040 of 9 704) and Nord-Kivu at 22.1% (2 146). The Ituri share has
fallen 75.0% → 72.5% in a fortnight: growth is now disproportionately outside the province where
the response is most concentrated, which matters for §7.11. X7 adds that the community-death share
points to "challenges in early case detection and timely access to appropriate care" amid a
"concurrent humanitarian crisis"; **X8 states outright that "it is likely that the outbreak in DRC
is larger than is currently being reported"** and that DRC's counts are "under continuous review and
harmonisation"; X2/X3 add conflict, insecurity, displacement and areas outside government control;
S2/S3 add the four-week detection gap, 273 403 displaced persons in Ituri, and restricted healthcare
access in mining communities, informal settlements and IDP sites. **X5** — the Kenyan chain, now
nine cases, plus one Nigerian importation — is a concrete instance of the leak. None of this enters
the arithmetic; it shapes the shocks and shades D5's leg A.

*Still unresolvable.* No capture–recapture, no transmission-chain estimator (M3) and no sub-national
breakdown is possible from the repository: aggregate national series only, no line list, no second
overlapping list, no infector attribution. S5 confirms nobody has zone-specific ascertainment data.
The left-hand side of the funnel is dark: suspected-under-investigation and cumulative-suspected
cases for **84 days**, suspected deaths for **108 days**.

### 4.5 The M7 test — is the ledger's movement real, or is ascertainment changing?

| stream | two weeks before the anchor (2026-10-10) | at the anchor (2026-10-24) | change |
|---|---|---|---|
| confirmed cases / day (7-day) | 62.0 | **72.7** | **+17.3%** |
| confirmed deaths / day (7-day) | 31.7 | **40.0** | **+26.1%** |
| recoveries / day (a *lagging* stream) | 18.1 | **20.0** | **+10.2%** |
| suspect-isolation census | 945 | **1008** (peak 1130 on 10-22) | **+6.7%** |

Reading: **all four streams moved in the same direction** over the fortnight. That is the signature
of real epidemic movement, not of changing ascertainment: an ascertainment collapse drags cases and
deaths down *while* the untested census piles up, and an ascertainment surge spikes cases against
flat deaths and drains the census. Neither pattern is present. Week-on-week case rates run 85.1 →
67.4 → 56.4 → 68.1 → 62.0 → 68.1 → **72.7**/day; death rates 42.9 → 32.0 → 28.9 → 30.4 → 31.7 →
32.1 → **40.0**/day. Incremental CFR over the last 7, 14, 21 and 28 days is **0.550 / 0.512 / 0.512
/ 0.496** against a crude 0.486 — an upward tilt concentrated in the most recent week.

**Conclusion: no ascertainment collapse and no ascertainment surge, but a genuine step up in the
death stream, which the deaths-rise-faster-than-cases pattern makes the dominant new fact of the
week.** Two readings of it are available and neither can be separated from the other on aggregate
data: (i) real severity/transmission growth, in which case p_obs's rise is signal; (ii) the ordinary
case→death lag catching up with the case surge of the preceding fortnight, in which case the rise is
transient. Because it cannot be resolved, it moves `p_obs` only through the series itself (0.4955 →
0.4990) and is otherwise carried as spread: `P_OBS_LOGIT_SD` is held at 0.190 rather than being cut
again, and `RHO_D_SHOCK_SD` is held at 0.102 rather than being narrowed.

### 4.6 D4 — external analogue prior on the EVD case reporting rate (→ **cases**)

**HELD at Beta(0.608, sd 0.133)** for a ninth run, weight held at **0.17**.

Anchors: Gignoux capture–recapture **0.26** (0.34 on the union of lists); CDC/Meltzer **0.40**;
B6's districts **0.27–0.68** in Oct 2014 rising to ≥**0.83** by Mar 2015; Scarpino 0.83; B12's
DRC-specific **0.68–0.96**; B9's 6% unrecognised symptomatic EVD as a floor-side reminder; and
B3g's species-matched **0.85 (95% CrI 0.68–0.97)** with a **serosurvey cross-check implying 0.79**.

The mean is held because D4 is by construction an **external** analogue, quasi-independent of this
outbreak's own data, and nothing external to this outbreak changed. B6's "maturing response" premise
is **not** better met this week than last — the funnel ratio went back up and the outbreak spread to
two more health zones and an eighth province — so the mean is not raised.

→ **D4 ρ_c = 0.614, 50% [0.517, 0.705], 90% [0.379, 0.817].**

### 4.7 D5 and D6 — this outbreak's own funnel, and the external estimate of its ascertainment

**D5 — the measured surveillance funnel (→ cases).** Two Gibbons-style legs, **both held**:

* **leg B = P(ever confirmed | validated alert) ~ Beta(0.78, 0.072).** Anchored on S1's measured 72%
  of validated alerts laboratory-tested, shaded **up** because the target is *ever* reported, shaded
  **down** because a test performed is not the same as a result entering the national confirmed
  column and only 83% of alerts are investigated within 24 h. X7 carries no alert indicator for DRC,
  so S1 is now **nine weeks old**; the one in-repo proxy (the funnel ratio) oscillated rather than
  moved. Net: held, spread kept wide.
* **leg A = P(a true symptomatic BDBV case ever becomes a validated alert / reaches care) ~
  Beta(0.75, 0.115).** The contact-tracing reversal that lowered it two runs ago has itself reversed
  (roster 29 535 → 30 130, +2.0%; coverage 80.4% → 79.7%), so the leg is neither lowered again nor
  restored: one fortnight in each direction is noise. *Bounded above:* BDBV disease is severe enough
  that most symptomatic cases eventually seek care; the in-repo alert pipeline is large and loaded
  (census 1008 at the anchor, peak 1130 two days earlier; 3.37 pending investigations per confirmed
  case when that indicator was last published); and B9 found unrecognised symptomatic EVD equal to
  only 6% of an intensively followed household-contact cohort. *Held down* by X3's 20%/40%
  contact-yield figures, S1's 15–20% of new cases previously known as contacts, and X8's standing
  judgement that the outbreak "is likely … larger than is currently being reported".

  → **D5 ρ_c = 0.589, 50% [0.515, 0.660], 90% [0.404, 0.750].** Weight **0.15 → 0.14**: the +0.01 it
  was given last run rested on exactly one outbreak-specific input moving favourably (the funnel
  ratio, 15.24 d → 13.50 d); that indicator has since gone the other way (16.90 d on 10-22, 13.86 d
  at the anchor). Taking the 0.01 back is the symmetric treatment of the same evidence.

**D6 — an external model-based ascertainment estimate for this outbreak (→ cases).**
X1 is a real-time joint Bayesian renewal model fitted to the same INSP/INRB-UMIE ledger this
repository mirrors. Its **data cut-off is now 2026-10-20**, four days behind this anchor (eight last
run). Verified statement: "roughly **1.5–3.4×** as many infections" than the 9 704 laboratory-confirmed
cases at the cut-off, with the infection posterior 30% **19 852–23 821**, 60% 17 752–26 643, 90%
**14 896–32 793**. **Only the ratio is used.**

* Multiplier `M = infections / confirmed-by-cut-off`, formed from X1's own two numbers:
  median `(19852+23821)/2 ÷ 9704 = 21836.5/9704 = **2.2503**`; 90% low `14896/9704 = 1.5350`,
  90% high `32793/9704 = 3.3793`. Lognormal fit: log-median 0.8110; log-sd implied by the two tails
  `(0.8110−0.4285)/1.645 = 0.2325` and `(1.2177−0.8110)/1.645 = 0.2472`, i.e. ≈**0.240** — wider
  than the previous vintage's ≈0.223.
* **`D6_MULT_LOGSD` is set to 0.270**, down from 0.275, netting four moves: *narrowing* — the
  **vintage lag halved** (8 d → 4 d), and a **fourth consecutive vintage** lands in the same place
  (2.242 → 2.204 → 2.226 → **2.250**, a 2.1% band while the confirmed total at those cut-offs grew
  19.6%); *widening* — X1's own 90% interval widened (implied log-sd 0.223 → 0.240), and this
  vintage discloses that **across all 12 fits the worst R-hat is 2.19 and the lowest bulk ESS is 6**
  (deaths (DRC) fit), although the joint fit from which the infection total comes improved (R-hat
  1.04 → 1.03, bulk ESS 43 → 60, 1 divergent transition in 2000 draws). At log-sd 0.270 the implied
  90% multiplier range is **1.44–3.51×**, which still just reaches the EC's lower bound. The EC
  statement is deliberately **not** given its own route: it would double-count X1.
* **Target alignment — `D6_TRANSIT_ADJ` ~ N(1.10, 0.05) truncated to [1.00, 1.20]. HELD.** X1's
  ratio is (confirmed **by** the cut-off) / (infections to date); this task's target is (**ever**
  confirmed) / (true cases with **onset** by the anchor). Two corrections, both raising the ratio:
  (i) cases already onset but not yet confirmed will still be confirmed — the evidence script puts
  the in-transit pool at **5.1%** (7 d), **7.3%** (10 d) or **10.2%** (14 d) of the confirmed total
  at the anchor confirmation rate of 72.7/day; (ii) X1's "infections to date" includes people
  infected but not yet symptomatic, which an onset-based denominator excludes — roughly 2.5–3.5% at
  a ~7-day incubation. Combined `(1 + 0.051…0.102)/(1 − 0.025…0.035) = 1.08…1.14`, centred at 1.10.
  This is the **one** place where the late-reporting task's object enters this one, and only to
  translate an external quantity.
* **A third mismatch is deliberately left unadjusted.** X1's denominator is *infections*; this
  task's is *symptomatic cases*. B14 (≈25% of Ebola infections asymptomatic) and B15 (3.3%
  seroprevalence in asymptomatic contacts) bracket the asymptomatic share between ~3% and ~25% and
  are far too heterogeneous to support a point correction. Any such correction would only *raise*
  D6, so leaving it out is the conservative choice for the case reporting rate. Recorded as
  uncertainty §7.10, not as arithmetic.

  → **D6 ρ_c = 0.488, 50% [0.406, 0.587], 90% [0.311, 0.765].** Weight **0.24 → 0.25**: the reason
  it was cut last run — an eight-day vintage lag reopening between its cut-off and the anchor — has
  halved. It is **not** restored to 0.26, because its authors still state that provincial testing
  "enters the prior, not the likelihood", that most posteriors "largely track those priors", and
  that "every estimate is a model-based extrapolation under strong assumptions, not a measurement",
  and because the cross-fit convergence disclosure got worse this vintage.

---

## 5. Combination, cross-check and sensitivity

400 000 Monte-Carlo draws, seed 20261027 (`reasoning/code/underreporting_nowcast_2026-10-27.py`).
ρ_d is D2 alone. The five case routes are averaged on the **logit** scale with weights **0.27 (D1) /
0.17 (D1b) / 0.17 (D4) / 0.14 (D5) / 0.25 (D6)**, plus a logit-normal structural shock
(sd **0.177**, held), clipped at ≤0.97.

| Signal | median | 50% | 90% |
|---|---|---|---|
| p_obs cumulative (M1) | 0.499 | 0.467 – 0.531 | 0.422 – 0.577 |
| p_bench (BDBV, complete ascertainment) | 0.368 | 0.313 – 0.425 | 0.240 – 0.509 |
| confirmed/known (deaths) | 0.853 | 0.801 – 0.897 | 0.711 – 0.944 |
| known/true (deaths) | 0.855 | 0.793 – 0.905 | 0.685 – 0.955 |
| D1 CFR-ratio ρ_c | 0.519 | 0.426 – 0.624 | 0.310 – 0.795 |
| D1b window-decomposed ρ_c | 0.505 | 0.415 – 0.602 | 0.303 – 0.737 |
| D4 analogue ρ_c | 0.614 | 0.517 – 0.705 | 0.379 – 0.817 |
| D5 surveillance-funnel ρ_c | 0.589 | 0.515 – 0.660 | 0.404 – 0.750 |
| D6 external model ρ_c | 0.488 | 0.406 – 0.587 | 0.311 – 0.765 |
| **Combined ρ_c (cases)** | **0.543** | **0.482 – 0.607** | **0.400 – 0.707** |
| **ρ_d (deaths)** | **0.718** | **0.648 – 0.780** | **0.542 – 0.855** |

**Coherence of the published pair.** The realised median ratio is ρ_d/ρ_c = **1.301** against the
identity's required `p_obs/p_bench = 0.4990/0.370 = 1.349`, so the published pair implies an
*effective* complete-ascertainment CFR of `0.4990 × 0.543/0.718 = **0.378**` — 0.008 above the
p_bench prior mean of 0.370 (0.010 last week, so the gap narrowed). The gap persists because ρ_d is
pinned by death-specific evidence (X7/X4/S1) that does not touch the case routes D4, D5 and D6,
which hold ρ_c up. That is the intended behaviour: the identity binds D1 and D1b, not the
combination, and a combination forced onto the identity would simply be the CFR route under another
name. A reader who insists on exact coherence should read ρ_c at the pure CFR route, **0.532**
(= 0.718 × 0.7415), rather than 0.543. Recorded as uncertainty §7.3.

**Non-circular cross-check on ρ_d, still two-sided.** Inverting the CFR identity through D4 gives
`0.608 × 0.4990/0.370 = **0.820**`, **above** the mechanistic D2 build; through D6 it gives
`0.488 × 1.349 = **0.658**`, **below** it; and D2's **0.718** sits between them.

**Implied corrected totals (context only — the CSV reports rates and factors, not counts).**
From the published (rounded) CSV values: true cases ≈ **18 350** (90% 14 090 – 24 910) against 9964
reported, i.e. roughly **8 390 unascertained cases**; true deaths ≈ **6 740** (90% 5 660 – 8 930)
against 4841 reported, i.e. roughly **1 900 unascertained deaths**. Implied true crude CFR ≈
**0.368** against a reported crude of 0.4858. For comparison, X1's infection median at its own
2026-10-20 cut-off is **21 836**, against this estimate's true-case total rescaled to the same date
(**17 868** at the unrounded ρ_c median): this estimate is ~18% below X1's infection median —
expected, since X1 counts infections and this counts symptomatic cases — and sits comfortably inside
X1's 90% range of 14 896–32 793.

**Sensitivity (all medians, from the generator's own grid).** Each row re-runs the combination with
one input pinned to a constant, drawing fresh shocks; pinning removes that input's variance, so the
"applied" entry of each row lands within a few thousandths of the published 0.543 / 0.718 rather
than exactly on it. Read the rows as *differences*.

| Lever | Values → combined ρ_c (or ρ_d) |
|---|---|
| p_bench | 0.248 (B3f) → **0.466**; 0.286 → 0.491; 0.314 (B3g adjusted) → **0.509**; 0.349 (B3g-corrected pool) → 0.532; **0.370 (applied) → 0.545**; 0.390 → 0.558; 0.410 (uncorrected pool) → 0.570; 0.450 → 0.596; **0.490 (X1's structural CFR) → 0.622**; 0.500 (B3c in-ETC) → 0.628 |
| p_obs | 0.460 → 0.561; **0.469 (X1's delay-corrected confirmed CFR) → 0.557**; 0.4858 (crude) → 0.548; 0.4955 (last run's value) → 0.544; **0.4990 (applied) → 0.542**; 0.5162 (slow delays) → 0.534; 0.540 → 0.525 |
| D6 multiplier (infections ÷ confirmed) | 1.50× → **0.603**; 1.535× (X1 90% low) → 0.598; 2.0× → 0.554; **2.2503× (applied) → 0.538**; 2.6× → 0.522; 3.379× (X1 90% high) → 0.496; **3.5× (IHR EC low end) → 0.492**; **4.0× (IHR EC high end) → 0.480** |
| D4 mean | 0.500 → 0.523; 0.550 → 0.531; **0.608 → 0.541**; 0.700 → 0.558; 0.790 (B3g serosurvey) → 0.578; 0.850 (B3g headline) → **0.595** |
| D6 weight | 0.00 → **0.554**; 0.12 → 0.549; **0.25 → 0.543**; 0.35 → 0.537; 0.50 → **0.528** |
| **s, cumulative out-of-centre share of confirmed deaths → ρ_d** | 0.59 (S1 verbatim) → conf/known 0.852 → **ρ_d 0.728**; 0.6206 (no early uplift) → 0.847 → 0.724; **0.6405 (applied) → 0.844 → 0.721**; 0.6688 (two DON windows alone) → 0.840 → 0.718; 0.70 (last run) → 0.835 → 0.713; 0.75 → 0.827 → 0.706 |
| confirmed/known → ρ_d | 0.800 → **0.683**; 0.835 (last run) → 0.713; **0.844 → 0.721**; 0.852 → 0.728; 0.878 → 0.750; 0.930 → 0.795 |
| known/true → ρ_d | 0.760 → **0.648**; 0.800 → 0.682; **0.842 → 0.718**; 0.880 → 0.751; 0.898 (X1's `death_ascertainment` median) → 0.766; 0.910 → 0.776 |

Note that the whole span of the EC's "three- to four-fold" scenario, applied through D6 alone, moves
the combined median only from 0.543 to 0.480–0.492, because four other routes hold it up; a reader
who believes that scenario outright should read the combination at a D6 weight of 0.50 *and* a 3.5×
multiplier, which is below this CSV's `lo80`. Note also that the **whole** defensible span of `s`
(0.59 → 0.75) moves ρ_d only from 0.728 to 0.706: even after this run's rebuild, the death metric
remains far more sensitive to the *unmeasured* known/true leg (0.648–0.776 over its plausible range)
than to the now twice-measured community-death share.

---

## 6. What changed versus the 2026-10-20 run — and an explicit attribution

| Quantity | 2026-10-20 | 2026-10-27 | Why |
|---|---|---|---|
| anchor_date / values | 2026-10-18, 9552 / 4602 (scrape-supplied **then**) | **2026-10-24, 9964 / 4841 (scrape-supplied, 3 d past the frontier)** | Ledger; mirror frontier 2026-10-21. The previous anchor is now mirror-carried and identical |
| p_obs | 0.4955 (logit sd 0.190) | **0.4990 (sd 0.190 held)** | Series. The expanding-window decline reversed; back-calc range narrowed to 0.493–0.510 and now brackets the estimate; joint MLE agrees to 4 dp at κ̂ 0.5802; mirror-frontier control now differs by 0.0016 (0.0000 last run) |
| p_bench | 0.370 (sd 0.082) | **0.370 (sd 0.082)** | Held. No new BDBV CFR evidence of any kind |
| **`s` (out-of-centre share)** | 0.700, read off the latest fortnight | **0.6405, death-weighted CUMULATIVE over five segments** | **X7 (DON622) 307/482 = 0.637; both DON denominators cross-walked to the ledger EXACTLY (§1.2g); the cumulative construction is what a cumulative ρ_d requires** |
| confirmed/known | 0.835 (sd 0.075) | **0.844 (sd 0.072)** | Follows from `s`; sd narrows because the classification ambiguity is resolved and the S1-vs-DON "conflict" is two periods, not two contradictions |
| known/true | 0.842 (sd 0.084) | **0.842 (sd 0.084)** | Held. Roster recovered +2.0% but coverage flat and spread widened to 8 provinces; X1's new `death_ascertainment` (0.880–0.916 at 30%) brackets this leg from above, so it is not lowered |
| ρ_d shock | 0.102 | **0.102** | Held. Provenance gains offset by a 3-day scrape gap at 1.10× on deaths and a sharp death-rate step |
| **ρ_d** | 0.710, 90% 0.532–0.850, factor 1.41 | **0.718, 90% 0.542–0.855, factor 1.39** | Essentially all of it from the `s` rebuild |
| D4 | 0.608 (sd 0.133), weight 0.17 | **held 0.608, weight 0.17** | Nothing external changed |
| D5 legs | A 0.75 (0.115), B 0.78 (0.072), weight 0.15 | **held; weight 0.14** | The funnel ratio that earned the +0.01 last run oscillated back (16.90 d on 10-22) |
| D6 | 0.493 (M 2.2262, log-sd 0.275), weight 0.24 | **0.488 (M 2.2503, log-sd 0.270), weight 0.25** | New vintage, cut-off 2026-10-20: lag 8 d → 4 d; fourth stable vintage (2.1% band); X1's own interval widened; worse cross-fit convergence disclosure |
| Route weights | 0.27 / 0.17 / 0.17 / 0.15 / 0.24 | **0.27 / 0.17 / 0.17 / 0.14 / 0.25** | One symmetric 0.01 transfer, D5 → D6 |
| Case shock | 0.177 | **0.177** | Held. D1b de-clipping and a clean M7 test offset a level change in the epidemic and stale surveillance indicators |
| **ρ_c** | 0.545, 90% 0.401–0.709, factor 1.83 | **0.543, 90% 0.400–0.707, factor 1.84** | Almost entirely the data move (p_obs 0.4955 → 0.4990) |
| New sources | X6, X1 re-read, X5 extended | **X7 (WHO DON622)**, **X8 (ECDC event page)**, **X1 at a fourth vintage**; AFRO sitrep 23 index-listed but unretrievable; two preprints still 403 | §1.6 |

**Attribution (`reasoning/code/underreporting_attrib_2026-10-27.py`, same algebra, same seed).**

| Run | ρ_c median [90%] | ρ_d median [90%] |
|---|---|---|
| **A** last run's parameters, last run's data (reproduces the 2026-10-20 publication to ≤0.001) | 0.545 [0.401, 0.709] | 0.710 [0.533, 0.850] |
| **B** last run's parameters, **this** run's data | 0.543 [0.399, 0.707] | 0.710 [0.533, 0.850] |
| **C** this run's parameters, this run's data (**published**) | 0.543 [0.400, 0.707] | 0.718 [0.542, 0.855] |

Data move **−0.0017** on ρ_c and **+0.0000** on ρ_d; judgement move **+0.0001** on ρ_c and
**+0.0078** on ρ_d. One-at-a-time swaps from B: the `confirmed/known` rebuild alone (0.835/0.075 →
0.844/0.072) takes ρ_d to **0.718** and ρ_c to 0.546; re-reading D6 (2.2262/0.275 → 2.2503/0.270)
alone takes ρ_c to 0.541; the weight transfer alone takes it to 0.542. The two case-side moves
therefore very nearly cancel, which is why the published case median lands within 0.002 of last
week's despite two parameter changes. 90% widths: ρ_c 0.308 → 0.307, ρ_d 0.317 → 0.313 — the death
interval narrows slightly, as the `confirmed/known` sd cut implies.

**Two honest observations.** First, **the death metric moved and the case metric did not, and that
is the right asymmetry this week**: every genuinely new measurement that arrived (X7's death-location
split, X7's contact roster, X1's `death_ascertainment`) bears on deaths, while on the case side the
only new input was a fourth vintage of a model whose answer has not moved. Second, the death move is
**not** a response to the new fortnight's number alone — it is roughly half new measurement and half
a correction to the *construction*, because reading a cumulative quantity off the latest fortnight
was wrong once three readings showed the share is time-varying. At last run's `s = 0.70` with this
run's data, ρ_d would still be 0.710.

---

## 7. Main uncertainties

1. **p_bench remains the single most influential assumption.** Its supported range is 0.248 (B3f) to
   0.50 (B3c in-ETC) — and arguably to 0.60 if X1's structural CFR is taken literally — moving ρ_c
   from **0.466** to **0.628**. B3g is the best available anchor (species-matched, explicitly
   ascertainment-adjusted) but it is one paper on one 130-case outbreak.
2. **The cumulative `s` rests on two unmeasured segments and one backward extrapolation.** 1381 of
   4841 cumulative deaths (28.5%) sit in segments with no measurement; S1's 0.59 is extrapolated
   back across 2606 deaths on the judgement that it reads as a current-period indicator, corrected
   only by a named +0.03 uplift. Over the whole defensible span (s = 0.59 to 0.75) ρ_d runs
   0.728 → 0.706, so the lever is real but bounded. The two DON windows themselves cover only 854
   deaths, 17.6% of the cumulative total.
3. **The published pair implies an effective complete-ascertainment CFR of 0.378 against a p_bench
   prior of 0.370** — a 2.2% discrepancy (2.7% last week). The identity binds D1/D1b, not the
   combination, but a reader who insists on exact coherence should read ρ_c at
   `0.718 × 0.7415 = 0.532`.
4. **The anchor row is still scrape-supplied, now three days past the mirror frontier**, and over
   those three days deaths accrue at 1.10× the mirror-carried fortnight's rate — the largest such
   divergence in five runs. The scraper demonstrably produced garbage (`4`/`2`) on 2026-10-07 and
   2026-10-08, and those two dates remain blank, so the series still has a two-day hole seventeen
   days before the anchor that the mirror has never filled.
5. **X1 is weakly identified by its own account.** Provincial testing "enters the prior, not the
   likelihood"; most posteriors "largely track those priors"; "every estimate is a model-based
   extrapolation under strong assumptions, not a measurement". The joint fit improved this vintage
   (R-hat 1.03, bulk ESS 60) but across all 12 fits the worst R-hat is **2.19** and the lowest bulk
   ESS is **6**. Its weight of 0.25 is a judgement; at weight 0 the answer is 0.554 and at 0.50 it is
   0.528.
6. **X1 and this analysis still disagree structurally about deaths, and the disagreement is now
   located precisely.** X1's `death_ascertainment` (30% 0.880–0.916) sits *above* this build's
   known/true of 0.842, but its `death_confirmation` (30% 0.416–0.517) sits far *below* this build's
   confirmed/known of 0.844; their product (≈0.42) is roughly 0.58× this CSV's ρ_d median and below
   its `lo90` of 0.542. A confirmed/known of 0.42 is hard to reconcile with 64–71% of *confirmed*
   deaths being community deaths, and X3 contradicts it directly; it also comes from the fit with
   R-hat 2.19 and bulk ESS 6. It is carried as a tail. **If X1's death side is right, the death
   metric here is too optimistic by roughly 40%.**
7. **The IHR Emergency Committee's "three- to four-fold" scenario (X3, 2026-08-28) still lies below
   this CSV's 90% interval for cases** (a factor of roughly 2.7–3.6 against this CSV's `hi90` of
   2.50). It is hedged, now nine weeks old, about *infections*, and superseded four times by the
   same modelling family. A search this week again found no third EC meeting.
8. **Most surveillance indicators this nowcast consumes are stale, though less so than last week.**
   S1's alert-testing, SDB-coverage and known-contact-yield indicators are as of 2026-08-21 (**nine
   weeks**); X3 is nine weeks old; S4's testing-capacity figure is from early June. `q` and D5's
   leg B rest entirely on S1. The death-location and contact-tracing inputs were refreshed this week
   (X7, data as of 2026-10-20, four days before the anchor), which is the one place the staleness
   problem improved. **No WHO AFRO external situation report could be retrieved past no. 21**
   (report 23 is index-listed with data as of 2026-10-19 but its page 404s), so any indicator it
   carries is unseen.
9. **known/true for deaths still has no direct measurement** and remains the dominant lever on ρ_d:
   0.760 → **0.648**; 0.910 → **0.776** — a far wider span than the whole measured range of `s`. The
   only external estimate of it (X1's `death_ascertainment`) comes from X1's worst-converged fit.
10. **"True cases" excludes asymptomatic infection, and the asymptomatic share is wildly uncertain**
    (B14 ≈25% of infections, B15 3.3% among asymptomatic contacts). This matters only for reading
    X1's infection-denominated ratio into this task's case-denominated target (§4.7); no correction
    was applied, which is the conservative direction for the case reporting rate.
11. **Between-district heterogeneity is barely measured, and the spread is widening.** X7/X8 put the
    outbreak in **66 health zones across eight provinces**, with Ituri's share of cumulative
    confirmed cases down from 75.0% to **72.5%** in a fortnight and Nord-Kivu at 22.1%; S5 states
    nobody has zone-specific ascertainment data. A national ρ_c of 0.543 is equally consistent with a
    uniform 0.543 and with 0.75/0.35 across served and insecure zones, and the mix is moving toward
    the latter.
12. **Delay pmfs are Zaire-ebolavirus, West-Africa-2014 parameters (B1)** applied to a report-date
    series for a different species in a different health system. The free-delay back-calculation
    again prefers a delay *mean of about one to five days* on the identified windows, which would
    put p_obs near the crude 0.4858 (→ ρ_c **0.548**). The B1-based 0.4990 is retained because a
    one-day case→death reporting delay is implausible clinically and more likely reflects cases and
    deaths being published from the same SitRep row.
13. **A genuine level change in the death stream arrived this week and cannot be decomposed.** The
    7-day death rate rose 31.7 → 40.0/day and the 7-day incremental CFR to 0.550. Real severity
    growth and a lagged catch-up to the preceding case surge are observationally equivalent on
    aggregate data; if it is the latter, p_obs is transiently too high and the case median
    correspondingly too low by roughly 0.005–0.010.
14. **Backfill and permanent undercount remain entangled**, and this run makes the entanglement
    explicit by using the in-transit pool inside `D6_TRANSIT_ADJ`. If the real onset→confirmation
    lag is longer than 7–14 days, D6 is too low and the case median too pessimistic. Quantifying the
    transit portion is the *late-reporting* task, not this one.
15. **No capture–recapture or transmission-chain estimator is possible** on the 2026 data, and a
    targeted search this week again confirmed that no serosurvey or capture–recapture study for this
    outbreak exists. B8b, B12 and M3 enter as external priors, never as estimators applied here.
16. **Two directly relevant sources could not be read, for the third and fourth time respectively.**
    The preprint "Active Case Finding, Surveillance Cascade and Response Bottlenecks During the 2026
    Bundibugyo Virus Disease Outbreak in the DRC" (preprints.org 202609.0256) and the Lancet ID
    recalibrated stochastic modelling study both returned **HTTP 403**. If the former's cascade
    figures (alerts → investigated → tested → confirmed) become recoverable they would bear directly
    on D5's two legs and on `q`, and could move the case estimate materially in either direction.
    *(Note: D1b's first-window clipping, carried as an uncertainty for five runs, is retired this
    run — `p_obs,w` = 0.4102 > p_bench, so nothing clips.)*

---

## 8. Self-check

`reasoning/code/underreporting_selfcheck_2026-10-27.py` — **943 / 943 checks pass** (exit 0).
Specifically confirmed:

* **Header matches exactly**
  `forecast_date,anchor_date,country,metric,quantity,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90`
  — 24 columns, **no `horizon` and no `days_from_anchor`**.
* **Exactly 6 data rows**; `country` = `DRC` on every row; the six metric × quantity combinations
  each appear exactly once; `forecast_date` = 2026-10-27 and `anchor_date` = 2026-10-24 on all six.
* **`reporting_rate` ∈ (0,1] on every row and every column** (min 0.400, max 0.855);
  **`underreporting_rate` ∈ [0,1)** (min 0.145, max 0.600);
  **`underreporting_factor` ≥ 1** (min 1.17, max 2.50).
* **Per metric the three quantities are the same distribution under the monotone transforms, for the
  median and every bound.** Checked column by column with the bounds swapped:
  `underreporting_rate[loX] = 1 − reporting_rate[hiX]` and
  `underreporting_factor[hiX] = 1 / reporting_rate[loX]`, within rounding. This holds exactly because
  rounding is applied **once**, to `reporting_rate`, and the other two rows are derived from those
  rounded values.
* **Ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90`** on all six rows.
* **Precision**: rates to 3 decimals, factor to 2 decimals, on every printed cell.
* **Anchor provenance**: `anchor_date` = 2026-10-24 is re-derived independently from
  `data/processed/DRC_numerical_data_daily.csv` as the last date on or before the cutoff reporting
  cases **or** deaths, the anchor values 9964 / 4841 are re-read from that file, and they are checked
  against the metadata's `insp_fallback` entry (**SitRep n°163**,
  <https://insp.cd/sitrep-n163-mve-bdbv-24-10-2026/>). The previous run's anchor row (2026-10-18 →
  9552 / 4602 / 2550) is checked for revision and is unchanged; all three cumulative series are
  checked monotone over the whole file. The self-check does **not** import the generator.
* **The DON cross-walk and the whole `s` → confirmed/known chain are re-derived from the CSV alone**,
  without importing the evidence module: D(2026-10-06) = 4205, D(2026-09-24) = 3833,
  D(2026-10-20) = 4687, D(2026-08-21) = 2606; 4205 − 372 = 3833 ✓; 4687 − 482 = 4205 ✓; the five
  segment weights sum to 4841 = the anchor deaths ✓; the re-derived `s` = 0.6405 and the re-derived
  `confirmed/known` = 0.844 match what the generator used ✓.
* **The previous round's CSV (`2026-10-20_full.csv`) is present and unaltered** (6 rows + header,
  forecast_date column intact), confirming that this run touched only its own output paths.
* **Case/death asymmetry is in the stated direction and justified** (§4.1, §4.3, §4.7, X3, X7): the
  case reporting-rate median (0.543) is below the death one (0.718), the case factor (1.84) exceeds
  the death factor (1.39), and the case 90% interval is **relatively** wider (1.767× span against
  1.577×) while the absolute reporting-rate spans are near-equal (0.307 vs 0.313). The mechanisms
  differ: cases are lost mainly to mild presentation and non-presentation (measured through the CFR
  excess, M6), deaths mainly to community death without a swab (measured through the Gibbons legs,
  M5, now with two tiling measurements of the community-death share) — and deaths are the better-
  ascertained stream, which X3 states outright for this outbreak.
* **Every CSV value is traceable**: the four scripts in §1.7 reproduce the file end to end from
  `data/processed/` plus the named parameter constants, each documented in the generator's
  PARAMETERS block and in §4 above.
* **Every current-outbreak case and death figure traces to an in-repo file**; every web input is
  cited in §1.4–§1.6 with a URL and a fetch date, and no web source supplied a case or death count
  that enters any calculation. Where external sources quote counts, §1.2f records that they agree
  with the series exactly at matching dates, and §1.2g uses the repository's own confirmed-death
  column — not the DON's — to validate the two composition denominators.
