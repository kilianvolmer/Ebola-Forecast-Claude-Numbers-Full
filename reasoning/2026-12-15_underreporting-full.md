# Underreporting (ascertainment) nowcast — 2026 Bundibugyo Ebola outbreak, DR Congo

**forecast_date 2026-12-15 · information cutoff 2026-12-15T00:00Z · country DRC · anchor_date 2026-12-12**

**Output:** `forecasts/underreporting/2026-12-15_full.csv` — 6 rows (2 metrics × 3 quantities), no
horizon columns. This is a **present-state nowcast** of the share of true cases/deaths that is
**never** reported as confirmed. It is *not* a four-week forecast of counts, and it is *not* the
reporting-delay (backfill) object, which is the separate late-reporting task: reports still in
transit count as **reported** here.

| metric | quantity | median | 50% | 90% |
|---|---|---|---|---|
| cases | reporting_rate | **0.548** | 0.488 – 0.611 | 0.407 – 0.710 |
| cases | underreporting_rate | **0.452** | 0.389 – 0.512 | 0.290 – 0.593 |
| cases | underreporting_factor | **1.82×** | 1.64 – 2.05 | 1.41 – 2.46 |
| deaths | reporting_rate | **0.725** | 0.657 – 0.787 | 0.549 – 0.862 |
| deaths | underreporting_rate | **0.275** | 0.213 – 0.343 | 0.138 – 0.451 |
| deaths | underreporting_factor | **1.38×** | 1.27 – 1.52 | 1.16 – 1.82 |

Implied for context (not published as counts): true symptomatic cases to 2026-12-12
≈ **24 097** (90% 18 599 – 32 441), i.e. ~10 887 never reported; true deaths ≈ **9 095**
(90% 7 658 – 12 014), i.e. ~2 497 never reported; implied true crude CFR **0.377** against the
reported **0.4995**.

**The headline of this run is that the AFRO channel — unretrievable for five runs, opened last run
on a fifteen-week-old document — delivered a current one, and it measures the death side of the
funnel for the first time.** WHO AFRO Weekly External Situation Report 29 (data as of 2026-11-29)
gives (i) **two measured community-death shares** (week 47: 158/241; week 48: **157/250 = 62.8%**),
the first since DON630's data cut-off of 2026-11-17, with week 48's death denominator and the
report's whole cumulative row cross-walking **exactly** to the ledger; (ii) the **first measurement
with published denominators of the death-side pipeline** — safe-and-dignified-burial completion
**1236/1374 (90.0%)** in week 48 after **1241/1312 (94.6%)** in week 47, and **871 post-mortem swabs
tested** in the week — which supersedes the August "49% SDB coverage" that had held `q` down for
fifteen runs; (iii) a **direct answer to the question last run's ledger opened**: the share of
confirmed *cases* first identified at death is 32% / 35% / 33% in weeks 46 / 47 / 48 and "has not
improved since October", i.e. **stable**, so the CFR's rise is not a detection-composition artefact
of that size; and (iv) the finding that **contact follow-up deteriorated** (80.8% → 79.1% of
contacts seen, Nord-Kivu 73.2%). Separately, the repository produced its strongest row-level
corroboration yet: the **seven new mirror-vs-scrape "conflicts" all reconcile** — 14 of 14 rejected
parser values equal the ledger's own daily increments.

**Net: the death reporting rate rises 0.716 → 0.725, almost all of it `q`; the case reporting rate
is essentially unchanged at 0.547 → 0.548. The death 90% interval narrowed slightly (0.313 →
0.312) and the case 90% interval widened slightly (0.300 → 0.303), because X1 did not publish a new
vintage and D6's log-sd had to widen by more than the case shock was cut.**

---

## 1. Sources

### 1.1 In-repository — the only source of current-outbreak case and death figures

| File | Used for |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | The DRC daily series. **Every case and death figure in this document is read from it.** 204 DRC rows, 2026-05-14 → **2026-12-12** |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance: the authoritative GitHub-mirror frontier per indicator, `insp_fallback` / `insp_gap_fallbacks` (SitRep-grid scrapes), `github_parser_conflicts`, `parser_preferred_dates` |
| `data/processed/outdated_INSP_reports.csv` | The superseded-SitRep ledger (unchanged this run) |
| `scripts/underreporting_cfr_deconv_2026-09-15.py` | The **vetted** delay-adjusted-CFR estimator and loader, imported **unmodified** (read only); only its three date constants are overridden |
| `forecasts/underreporting/2026-12-08_full.csv`, `reasoning/2026-12-08_underreporting-full.md` | The prior round, used as a prior and scored in §3. (No `prior_forecasts/` mount exists this round; the in-repo prior round serves that role) |
| `data/processed/uganda/` | Checked; Uganda's outbreak was declared over on 2026-07-28 and contributes nothing to a DRC-only ascertainment nowcast. Recorded as a non-use |

### 1.2 Data-quality findings this run

**(a) A fifth consecutive zero-day frontier gap.** All four live indicators run to **2026-12-12**
(C 13 210 / D 6 598 / R 3 721 / I 1 082), three days dark at `forecast_date`. The anchor row is
**mirror-carried**: the frontier gap is **0 days** for a fifth week. The newest SitRep-grid scrape
row anywhere in the metadata is still 2026-10-23, and the standing `insp_fallback` (2026-12-12,
SitRep **n.212**, `https://insp.cd/sitrep-n212-mve-bdbv-12-12-2026/`) again carries an **empty
`values` dict**, because the three columns it was asked for are the long-dark suspected columns. No
scrape value enters this run's series at all.

**(b) *** SEVEN NEW mirror-vs-scrape conflicts — AND THEY ALL RECONCILE. ***** `github_parser_conflicts`
gains entries for **2026-12-06 … 2026-12-12** (SitRep n.206 … n.212), each rejecting a parser value
for the confirmed-case and confirmed-death columns. These are **not disagreements about the level**.
Every one of the **fourteen** rejected values equals the ledger's **own daily increment** for that
column and date, exactly:

| date | rejected cases | ledger ΔC | rejected deaths | ledger ΔD |
|---|---|---|---|---|
| 2026-12-06 | 82 | **82** | 52 | **52** |
| 2026-12-07 | 48 | **48** | 32 | **32** |
| 2026-12-08 | 68 | **68** | 29 | **29** |
| 2026-12-09 | 81 | **81** | 50 | **50** |
| 2026-12-10 | 68 | **68** | 50 | **50** |
| 2026-12-11 | 53 | **53** | 30 | **30** |
| 2026-12-12 | 52 | **52** | 23 | **23** |

The SitRep grid published *new* cases and *new* deaths where the parser expected cumulative totals.
So an **independent parse of seven primary INSP SitRep PDFs reproduces the GitHub mirror's
increments 14 times out of 14**, over the seven most recent days — four of them *after* the newest
external publication. Every previous corroboration in this build matched **cumulative** totals,
which a shared upstream could explain; matching **increments** day by day is a far stronger test.
Harmonisation-type (level) conflicts since 2026-11-06: **zero**.

**(c) Ninth consecutive clean retrospective validation.** The 2026-12-08 run's anchor row
(2026-12-05) still reads **12 758 / 6 332 / 3 596 / 1 019 — identical in all four columns**. Seven
other spot dates (2026-10-31, 11-07, 11-14, 11-20, 11-21, 11-29, 12-01, 12-02) are unchanged, all
seven new days are mirror-carried, and the three cumulative columns have **zero backward steps**.

**(d) The 314-death harmonisation episode has not repeated for 43 days.** The 2026-10-30 cell still
reads **5058**; `github_parser_conflicts` still logs `mirror 5058 vs scrape 5372 -> github_retained`;
5372 − 5058 = **314**.

**(e) The isolation census has held a drained plateau for a third week.** 970, 1013, 1073, 1082,
1053, 1083, **1082** over 2026-12-06 … 12-12, against the 2026-11-21 peak of **2208** (−51%), with
the funnel ratio (census ÷ 7-day confirmation rate) at **16.76 d** against 34.73 d at the peak and
16.21 d at last run's anchor. No single-day step in the last seven days exceeds 100.

**(f) The ledger's CFR rose, but its *recent* CFR fell.** Crude CFR 6598/13 210 = **0.4995**
(0.49632 last run). 7-day incremental CFR **0.5885** — *down* from 0.6273; 14-day 0.6076; 21-day
0.5673; 28-day 0.5616. Cases/day **64.6** (62.9 last run); deaths/day **38.0** (39.4).

**(g) 2026-11-02 still carries no row at all** and is interpolated onto the daily grid by the vetted
loader, as are eight earlier dates (2026-05-15/16, 06-12, 06-26, 06-28, 07-16, 07-28, 07-29).

**(h) The left-hand side of the funnel is still dark.** `national_cumulative_suspected_cases` (last
2026-08-05, **129 days**), `national_cumulative_suspected_deaths` (2026-07-11, **154 days**),
`national_suspected_cases_under_investigation` (2026-08-05, **129 days**). The "suspected cases
never tested" signal therefore **cannot be assessed directly from the ledger**.

### 1.3 What the ledger says about itself, at the anchor

| Indicator | Value (2026-12-12) | Prior run (anchor 2026-12-05) |
|---|---|---|
| anchor confirmed cases / deaths | **13 210 / 6 598** | 12 758 / 6 332 |
| crude CFR | 6598 / 13 210 = **0.4995** | 0.49632 |
| outcome-resolved share (D+R)/C | (6598 + 3721)/13 210 = **0.7812** | 0.77818 |
| deaths / resolved outcomes D/(D+R) | 6598 / 10 319 = **0.6394** | 0.63779 |
| suspect-isolation census | **1 082** (1053–1083 over 7 d) | 1 019 |
| funnel ratio (census ÷ 7-day confirmation rate) | **16.76 d** | 16.21 d |
| 7-day rates | **64.6 cases/day, 38.0 deaths/day** | 62.9 / 39.4 |
| incremental CFR, last 7 / 14 / 21 / 28 d | **0.5885 / 0.6076 / 0.5673 / 0.5616** | 0.6273 / 0.5571 / 0.5528 / 0.5490 |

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

Unchanged. A targeted search on **2026-12-15** again found **no new BDBV CFR study, no serosurvey
and no capture–recapture analysis** for this outbreak, and **no WHO RRA v6**. Reproduced because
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
| **X25** | **WHO AFRO, *Ebola virus disease outbreak, Democratic Republic of the Congo \| Kenya \| Nigeria — Weekly External Situation Report 29, data as of 29 November 2026*** — listing page <https://afro.who.int/countries/democratic-republic-of-congo/publication/ebola-virus-disease-outbreak-drc-kenya-nigeria-weekly-external-situation-report-29-data-29-november>, PDF <https://iris.who.int/bitstreams/724b2c0a-50d7-4d1c-99cc-51f2fb5c43e2/download> (**retrieved and decoded 2026-12-15**) | ***NEW, PRIMARY, AND THE LARGEST SINGLE CHANGE THIS RUN.*** Verbatim: "The proportion of deaths occurring in the community was **63% (157 of 250)**, after 66% in week 47"; "Community deaths were stable, **157 in week 48 against 158 in week 47**, while deaths in treatment facilities rose from 83 to 93, so that the proportion of deaths occurring in the community fell from **65.6% to 62.8%**"; "Measured against all confirmed cases rather than against deaths, community deaths represented **33% of the cases reported in week 48 (35% in week 47 and 32% in week 46): about one confirmed case in three is still identified only after death, a share that has not improved since October**". Weekly confirmed deaths wk43–48: 286, 239, 228, 239, 241, 250. Cumulative row as of 2026-11-29: "**12 366** confirmed cases, including **6082** confirmed deaths (crude CFR 49.2%)", **3 421** recovered, **1 194** active cases in isolation, **49.7%** bed occupancy, **38 832** contacts under follow-up, **32** testing laboratories, 69 health zones affected / 44 with active transmission. Surveillance: "a total of **28 967 alerts** were reported … **All alerts were verified**. A total of **3149 alerts (10.9%)** were validated and investigated as suspected cases"; "**1172 of 2368** investigated suspected cases (**49.5%**) were isolated and transferred to a treatment centre within 24 hours, compared with **50.6% (1713 of 3384)** in week 47 … which remains the main weakness of the alert-management cascade". Contacts: "Follow-up performance deteriorated further, from **80.8%** of contacts seen in week 47 to **79.1%** … on 29 November, **30 216 of the 38 832** contacts under follow-up … were seen (77.8%) … **Nord-Kivu remained the weakest province, with 73.2%** … Ituri reached 83.1%, Haut-Uélé 86.6%, Tshopo 87.8% … more than one in five contacts was not reached each day". Burials: "**Safe and dignified burial (SDB) completion fell during week 48, with 1236 of 1374 requests (90.0%) completed, compared with 1241 of 1312 (94.6%) in week 47, while refusals rose from 63 to 83**"; Ituri 562/577 (97.4%), Nord-Kivu 610/689 (88.5%), Haut-Uélé 30/41, Bas-Uélé 18/24, Tshopo 16/43 (37.2%); "in Ituri, **60 of 65 death alerts (92%)** led to a safe burial". Laboratory: "from two laboratories at the onset … to **32 laboratories** … over 5300 samples per day"; in the week "**4 167 samples** of all types were tested and **736 (17.7%)** were positive … **21.9% (191/871) among post-mortem swabs**", 15.2% (335/2 210) among new samples from live patients. Composition: "**Nord-Kivu reported more cases than Ituri for the second consecutive week (255 against 185)** and accounted for **55% of the deaths** reported over the last three epidemiological weeks"; Ituri 66.8% of cumulative cases. Constraints: insecurity around Beni (attempted arson at the Ngongolyo health centre, 29 Nov), closed points of control, "delays in the payment of field workers' allowances", "community resistance to screening, swabbing, safe burials and the transfer of suspected cases", "at least **94 attacks on health care**" |
| **X26** | **ECDC event page, update of 2026-12-10** — <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-10> (fetched 2026-12-15) | **NEW.** DRC **12 956 / 6 445 / 1 073 / 3 658**, data "up until 8 December"; "**81.6%** of identified case contacts are under follow-up in the affected provinces" — the thirteenth reading of this indicator; **69 of 178** health zones, eight provinces; provincial split Ituri 8 491/4 032 (28 of 36 zones), Nord-Kivu 3 716/2 116 (18 of 34), Haut-Uélé 601/252, Tshopo 120/38, Bas-Uélé 13/4, Nord-Ubangi 10/1, Sud-Kivu 3/1, Sud-Ubangi 2/1; "Data reported by DRC on confirmed cases and deaths are **under continuous review and harmonisation**"; "given gaps in epidemiological information and limited contact follow-up, **it is likely that the outbreak is larger than currently reported**" |
| X1 | **epiforecasts, "Estimating the current size of the 2026 DRC Bundibugyo virus outbreak"**, dev build — <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/summary>, <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/national> (**both re-fetched 2026-12-15**) | **RE-READ AND UNCHANGED — still the TENTH vintage, data cut-off 2026-12-04, pages last updated 2026-12-08. No eleventh vintage exists at this cutoff, so the vintage lag grows 1 d → 8 d.** Verified: infections to date, reported and unreported, **30% 24 565–29 106, 60% 22 120–32 170, 90% 18 602–38 353**; **12 668** laboratory-confirmed cases by the cut-off; "roughly **1.5–3.0×** as many infections"; `p_drc_national` 30% 0.509–0.615, 90% 0.374–0.830; `death_ascertainment` 30% 0.877–0.912; `death_confirmation` 30% 0.368–0.462, 90% 0.256–0.680; structural CFR per infection 30% 0.49–0.54, 90% 0.41–0.62; **delay-corrected confirmed-case CFR median 48.3% (90% CrI 45.2–51.4%)**; convergence worst R-hat **1.017**, lowest bulk ESS **58**, lowest tail ESS **97**, **0 divergences** of 2000 draws, "passes the convergence checks with warnings" |
| X21 | WHO, Disease Outbreak News, *2026-DON632*, published 2026-12-04, data as of 2026-12-02 — <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON632> | Still the **newest BDBV DON** (DON633–645 probed at this cutoff: all HTTP 404). "cumulative confirmed cases had reached **12 550**, including **6209** confirmed deaths and **3512** recoveries … **1194** patients are in isolation"; eight provinces, 69 of 178 zones, 44 of 69 with active transmission; contacts seen (21-day average) **81%**, weekly 79–84% "with the lowest performance in Nord Kivu"; "ongoing undetected transmission, community deaths"; **no death-location split** |
| X23 | WHO EPI-WIN webinar, *Bundibugyo virus disease — DRC*, 12 November 2026, data as of 10 November 2026 — <https://cdn.who.int/media/docs/default-source/crs-crr/epi-win-bvd-epi-update-12-nov.pdf> | "% of alerts investigated has risen from ~80% in September to ~100% in recent weeks"; "% of validated alerts that are detected as deaths has decreased to ~5% in epi week 45"; "Test positivity among all new samples has decreased to 12% in epi week 45"; "% of all deaths that are community deaths **stable at ~65%**" (7 d to 2026-11-10). **Its ~65% chart label is now vindicated by X25's measured 65.6% / 62.8%** |
| X22 | WHO AFRO, *Weekly External Situation Report 15, data as of 23 August 2026* — <https://www.afro.who.int/sites/default/files/2026-08/Wk_Ext_SitRep_1523082026_0.pdf> | "302 confirmed deaths reported during the last seven days, including **171 (56.6%)** in the community and 131 (43.4%) in BVD treatment facilities" (community = "both deaths at home and at non-BVD health facilities"). Denominator cross-walks exactly: D(08-23) − D(08-16) = **302** |
| X16 | WHO *Rapid Risk Assessment v5*, published 2026-11-25, cut-off 2026-11-08 — <https://www.who.int/publications/m/item/who-rapid-risk-assessment-ebola-disease-caused-by-bundibugyo-virus--democratic-republic-of-the-congo-v5> | "**More than 80%** of newly reported infections continue to be detected outside known contact lists"; risk in DRC "very high". Still the newest RRA — a targeted search on 2026-12-15 found no v6. Now **34 days** stale |
| X17 | WHO news release, 2026-11-27 — <https://www.who.int/news/item/27-11-2026-who-issues-updated-ebola-response-recommendations--calling-for-improved-security-and-accelerated-research> | PHEIC **maintained**; "Insecurity remains a significant obstacle"; "at least **94 attacks on health care**" (restated by X25) |
| X3 | IHR Emergency Committee (second meeting, 2026-08-28) | "only approximately **20%** of BVD cases being identified through the follow up of listed contacts"; "three- to four-fold" under-ascertainment; "Deaths are considered a more reliable indicator of epidemic growth, given higher relative ascertainment of fatal outcomes" |
| X4 / X7 / X10 / X11 | WHO DON **619** (2026-10-08), **622** (2026-10-23), **625** (2026-11-06), **630** (2026-11-20) | The four death-location splits: 264 of 372; 307 of 482; 335 of 512; 452 of 720. DON622 gives the national contact pool, **30 130** under follow-up |
| X12 | WHO Director-General's opening remarks, third IHR EC, 2026-11-17 | "more than **1000 contacts were lost to follow-up**"; "two-thirds of confirmed deaths are still occurring outside of Ebola treatment centres"; "at the start of the outbreak, two laboratories could test for the virus. Today there are more than two dozen" |
| X20 | CASRAI summary of DON630 and the third EC, 2026-11-21 — <https://casrai.org/news/who-keeps-bundibugyo-ebola-pheic-third-emergency-committee-2026> | Africa CDC: "**over 65% of deaths occur in the community**"; "more than 80% of new cases emerge outside contact lists" |
| S9 | medRxiv **2026.07.28.26359162v2** — <https://www.medrxiv.org/content/10.64898/2026.07.28.26359162v2> | Nord-Kivu zones have higher adjusted odds of a reported death than Ituri zones, **OR 1.46 (95% CrI 0.99–2.14)**; "a **1.25-fold** difference in the ratio of death to case ascertainment between the provinces would suffice". A RELATIVE quantity only |
| S1 | Kabasele D. et al., *MMWR* 2026;75:554–556, indicators as of **2026-08-21** | "**59%** of confirmed Ebola deaths are occurring outside an ETU"; **72%** of validated alerts laboratory-tested (target >90%); 83% of alerts investigated within 24 h; **49% SDB-team coverage**; 15–20% of cases among known contacts |
| S2–S6 | Earlier situational and modelling sources carried from previous runs | S2 the "critical four-week detection gap" and 273 403 displaced in Ituri; S3 mining communities, informal settlements, IDP sites; S4 ~40 tests/day early capacity; S5 (Verheyden et al., medRxiv 2026.08.19.26360792v2) "**no zone-specific ascertainment data** with which to test this directly"; S6 (*MMWR* 2026;75(22)) "the true number of BVD deaths … is **unknown**" |

**Abstentions and non-use, recorded this run.**
(i) **The DON item-URL probe was re-run at this cutoff.** `2026-DON632` returns HTTP 200;
`2026-DON633`…`645` return **HTTP 404** (641 and 644 first answered HTTP 500 and returned 404 on an
immediate re-probe). DON632 is therefore still the newest BDBV DON, it carries no death-location
split, and the newest such split now comes from the **AFRO** channel.
(ii) **No AFRO SitRep 30 exists at this cutoff.** The AFRO listing and the DRC publications page
show 15, 21, 23, 25, 26, 27 and **29**; SitRep 29 itself refers to a "#28 (data as of 22 November)"
that is not listed. SitRep 29 (data to 2026-11-29) is the newest retrievable.
(iii) **X25's SDB and post-mortem-swab figures are counts of BURIAL REQUESTS and of SAMPLES**, not
of cases or deaths. They enter only as a **rate** (completion) and as **ratios to the ledger's own
confirmed-death increment**; no external count enters any cumulative total.
(iv) **X25's "33% of cases identified only after death" is used as a DISCRIMINATOR, not as an
input.** It enters no arithmetic; it is the reason the weight moved back to D1 and the reason the
case shock was cut (§4.5).
(v) From X1 only the **ratio** enters the arithmetic. Its `p_drc_national`, `death_ascertainment`,
`death_confirmation`, structural CFR and delay-corrected CFR enter only as **controls**.
(vi) **No new BDBV CFR study, serosurvey or capture–recapture analysis** of any kind; no WHO RRA v6;
no new EPI-WIN deck. `p_bench` is therefore held for an eleventh run.
(vii) The preprints.org cascade preprint (202609.0256) still returns a bot-protection block; the
Lancet ID Ituri stochastic-modelling study remains HTTP 403.
(viii) `data/processed/uganda/` was read. Uganda's outbreak ended 2026-07-28; it contributes nothing
to a DRC-only ascertainment nowcast and enters only the spillover task.

### 1.7 Analysis scripts (this run)

| Script | Purpose |
|---|---|
| `reasoning/code/underreporting_evidence_2026-12-15.py` | Provenance audit; **independent derivation of `anchor_date` from the CSV text**; validation of the previous run's anchor and seven spot dates; the M1 delay-adjusted CFR with the full delay / post-mortem / κ / free-delay-back-calculation battery; the M4 window decomposition; the M7 multi-stream test; the in-transit pool; the dark-indicator census; a monotonicity audit; §9 **the AFRO29 cross-walks, the SECOND deconvolution of DON630 and the rebuilt `s`**; §9b **the second scoring of the carried-forward rule**; §10 the 2026-10-30 harmonisation event and §10b **the 14/14 increment reconciliation**; §11 external row-level corroboration (ECDC, DON632, AFRO29, X1) and provincial-split consistency; §12 the thirteen-reading ECDC follow-up series, AFRO's independent series, **the death-side pipeline**, the case-detection share, the alert cascade and the composition shift; §13 security, access and the funnel; §15 the DON item-URL probe. Imports `scripts/underreporting_cfr_deconv_2026-09-15.py` **unmodified** and overrides only its three date constants |
| `reasoning/code/underreporting_nowcast_2026-12-15.py` | 400 000-draw Monte Carlo (seed 20261215). Every judgement call is a named, documented constant in its PARAMETERS block. **Writes the CSV** and prints the leg-1 and leg-A arithmetic and the sensitivity grid reproduced in §5 |
| `reasoning/code/underreporting_attrib_2026-12-15.py` | Attribution: the identical combination under last run's parameters on last run's data (both seeds), last run's parameters on **this** run's data, and this run's parameters on this run's data, plus ten one-at-a-time swaps and eleven counterfactuals (§6). It pins the prior evidence module's cutoff back to 2026-12-05 so "last run's data" really is last run's data |
| `reasoning/code/underreporting_selfcheck_2026-12-15.py` | **446** automated validity / coherence / schema / precision / provenance checks on the output CSV — all pass (§8). It does not import the generator or the evidence script; it re-derives everything it needs from the CSV and the repository |

Run with `/usr/local/bin/python3`. No file outside `forecasts/underreporting/`,
`reasoning/code/` and this document was created or modified. No `git` command was run.

---

## 2. Frame

* `forecast_date` = **2026-12-15**; information cutoff **2026-12-15T00:00Z**; nothing published
  after it is used.
* Country = **DRC** only. Other countries enter only through the spillover forecast.
* **`anchor_date` = 2026-12-12**: the latest date on or before the cutoff on which the DRC series
  reports either cumulative confirmed cases or deaths. On that date it reports both, and it is also
  the series end. `anchor` = **13 210 confirmed cases, 6 598 confirmed deaths**. Derived from the
  CSV text by the evidence script and re-derived independently by the self-check script.
* **Target.** Of all true BDBV cases (by symptom onset) and deaths (by date of death) in DRC up to
  2026-12-12, whether or not ever tested, the fraction **ever** reported as a confirmed case or
  confirmed death — *including reports that arrive after the anchor*. Cases and deaths still in
  transit through the funnel are **not** underreporting here; they belong to the late-reporting task.
* **"True cases"** means symptomatic BDBV disease meeting the case definition. Asymptomatic and
  paucisymptomatic infection is deliberately excluded (§4.7, uncertainty #10).

---

## 3. Evaluation of the 2026-12-08 forecast against what has since been reported

Ascertainment is never directly observed, so "evaluation" means: did the ledger's subsequent
evolution behave as that run's reasoning said it would, and were its stated premises confirmed?

| The 2026-12-08 run said | What the ledger / the literature now shows | Verdict |
|---|---|---|
| "the 2026-11-18 … anchor tail (654 deaths, 10.3%, EIGHTEEN days) has no measurement and **carries the DON630 residual**" — scored on 2026-11-24 at +0.00228 | **WHO AFRO SitRep 29 measures the first 404 deaths of that very tail.** Ledger weights: 154 deaths (11-18…11-22) at week 47's **0.65560** and 250 (11-23…11-29) at week 48's **0.62800** → **0.63852** against the **0.61661** carried | **THE RULE ERRED, AND IT ERRED IN THE SAME DIRECTION AS BEFORE.** Error **+0.02191** (3.55% relative), **ten times** the first scoring. The carried share was too LOW both times → `CONF_KNOWN_SD` is cut by only 0.001, and the +0.003 that this costs is stated explicitly in the parameter block |
| uncertainty: "the X23-vs-DON630 **+3.3 pp tension** … a chart label with no numerator cannot settle it … a reason **not** to cut `CONF_KNOWN_SD` further" | SitRep 29 measures the weeks either side at **65.6%** and **62.8%**, i.e. EPI-WIN's "~65%" chart label was **right** and DON630's deconvolved 61.7% was low | **RESOLVED in the chart label's favour** → one of the two reasons for the cut to this leg's sd |
| uncertainty #11/#16: "`q` is still a shaded judgement whose own step is 106 days unmeasured"; q held down explicitly by "S1's **49% SDB coverage**" | SitRep 29 measures SDB **completion** at **1241/1312 = 94.6%** (wk 47) and **1236/1374 = 90.0%** (wk 48), with **871 post-mortem swabs tested** in the week (3.48 per confirmed death) and 1374 burial requests (5.50 per confirmed death) | **ANSWERED, UPWARD, AND ACTED ON** → `q` **0.775 → 0.790**, the largest move this parameter has made, still capped far below the measured level (§4.3) |
| §4.5: "the ledger has opened a question it cannot answer — is the CFR rise deteriorating case ascertainment, or a case curve turning over ahead of its death curve? … the build takes the direction and **releases none of the uncertainty**" | SitRep 29 measures the share of confirmed cases first identified at death: **32% / 35% / 33%** in weeks 46/47/48, "a share that **has not improved since October**" — **stable**. And the 7-day incremental CFR **FELL** 0.6273 → 0.5885 while the expanding window's seven-reading span **halved** to 0.0022 and stopped being monotone | **PARTLY ANSWERED, from a primary document** → the 0.01 weight moves **back** to D1, `P_OBS_LOGIT_SD` is cut 0.182 → 0.180 and `RHO_C_SHOCK_SD` 0.170 → 0.168 |
| "D6's vintage lag is **ONE day** … the stationarity assumption is almost gone → extra log-sd cut 0.154 → 0.143, weight raised 0.24 → **0.25**" | **X1 did not update.** Same tenth vintage, same cut-off 2026-12-04, same multiplier 2.1184×; the lag is now **EIGHT days** across a week in which the ledger added 542 cases and 266 deaths | **REVERSED** → extra log-sd **0.143 → 0.155** (total 0.262 → 0.269) and weight **0.25 → 0.24**, symmetric with last run's move and for the same stated reason |
| "the composition shift is the first genuinely new adverse structural fact in weeks … Nord-Kivu ahead of Ituri on 21-day cases **for the first time**" | **It intensified and is now measured on both streams.** Between ECDC's 2026-12-03 and 2026-12-10 updates Nord-Kivu took **285 of 472** new cases (60.4%) and **175 of 283** new deaths (61.8%) against Ituri's 171 and 100; SitRep 29 has it ahead on week-48 cases (255 vs 185) for a **second** week and gives it 55% of three weeks' deaths; it is worst on contact follow-up (73.2%) and has now fallen **below Ituri on SDB completion** (88.5% vs 97.4%) | **CONFIRMED AND WORSE** → `known/true` takes −0.0015 of its +0.0035, leg A's sd is held rather than cut, and the case-shock cut stops at 0.002 |
| "`CONTACT_FU_NOW` … seven post-dip readings, 82.44%"; leg A 0.743 | ECDC's thirteenth reading is **81.6%**, taking the eight-reading level to **82.34%**; and WHO AFRO independently measures the same construct at **80.8% → 79.1%**, with its own denominators (30 216 of 38 832 seen on 29 Nov) | **CONFIRMED IN LEVEL (3.2 pp apart) AND IN DIRECTION (both down)** → leg A re-derives to **0.743** again; the two-source alternative would give 0.742, a 0.001 move, so the ECDC-only ratio is kept |
| "`P_OBS_LOGIT_SD` **widened** 0.178 → 0.182 … the estimator stopped being a plateau: the expanding window tripled its span and moved monotonically" | p_obs **0.5064 → 0.5088**; the seven newest readings span **0.0022** (0.0045 last run) and are **not** monotone (0.5095 on 12-10, 0.5088 at the anchor); the joint MLE agrees to **four decimals** for a **ninth** run (κ̂ 0.6073); but the free-delay back-calculation **widened** to 0.513–0.559 and still sits **entirely above** the applied value | **HALF-REVERSED** → `P_OBS_LOGIT_SD` cut 0.182 → **0.180**, a deliberate partial give-back |
| "the ledger finally spoke … the data move is −0.0022 on ρ_c and +0.0007 on ρ_d" | Seven days, 452 new confirmed cases and 266 new confirmed deaths. **Attribution: the data move is −0.0015 on ρ_c and +0.0000 on ρ_d** | **SMALLER, SAME SIGN.** The judgement move dominates this week: +0.0033 on ρ_c and **+0.0088** on ρ_d |

**What changed as a result.** (i) **`s` rebuilt on two MEASURED AFRO29 weeks and a second
deconvolution of DON630**, rising 0.62506 → **0.62695**; measured coverage 26.3% → **32.7%**; the
carried tail 654 d/18 d → **516 d/13 d**. (ii) **`q` 0.775 → 0.790** on the measured SDB completion.
(iii) **`CONF_KNOWN_SD` 0.072 → 0.071** (coverage gain, less the carry-rule error). (iv)
**`KNOWN_TRUE_MEAN` 0.836 → 0.838.** (v) **`RHO_D_SHOCK_SD` 0.092 → 0.089** on the 14/14 increment
reconciliation and four exact external row matches. (vi) **D6's log-sd 0.262 → 0.269 and its weight
0.25 → 0.24** on the eight-day vintage lag; the 0.01 goes back to **D1**. (vii) **`P_OBS_LOGIT_SD`
0.182 → 0.180.** (viii) **D5 leg B 0.785/0.073 → 0.790/0.071.** (ix) **`RHO_C_SHOCK_SD` 0.170 →
0.168.** (x) `p_bench`, `S_EARLY_UPLIFT`, D4, leg A's formula, mean and sd, `F_CONTACT_ROUTE`,
`EVER_RECOVERY`, the transit adjustment and the blend are **held**, with reasons in §4.

---

## 4. The signals

The target decomposes, following Gibbons (M5), into **under-ascertainment** (never reaches the
system) × **underreporting** (reaches it, never recorded as confirmed). Five routes estimate the
case reporting rate ρ_c and one mechanistic build estimates the death reporting rate ρ_d; ρ_d also
enters two of the case routes, so the two metrics are coherent by construction rather than by
assertion.

### 4.1 D1 — delay-adjusted CFR versus the BDBV benchmark (→ **cases**)

**Signal: an elevated apparent CFR means missing non-fatal cases.** M6: "the CFR will typically be
higher among detected cases than among the entire population of cases."

**Why it is not just reporting delay.** The naive crude CFR 6598/13 210 = 0.4995 understates the
CFR among *resolved* cases because deaths among recent cases have not yet happened or been
reported. The M1 (Nishiura) estimator corrects exactly that: with the B1 hospitalisation→death pmf
(mean 4.2 d, sd 6.4 d), the known-outcome fraction is **u_T = 0.9817**, so

> p_obs = (D/C)/u_T = 0.4995 / 0.9817 = **0.5088**.

Delay is therefore *removed* before any ascertainment inference, which is what keeps this task
separate from the late-reporting task.

**Corroboration of p_obs, and why its interval narrowed.**

| Control | Value | Reading |
|---|---|---|
| Nishiura M1 at the anchor | **0.5088** | the applied value |
| Joint deaths+recoveries Poisson MLE (κ̂ = 0.6073) | **0.5088** | agrees to **four decimals**, a **ninth** consecutive run |
| Same estimator at last run's anchor (2026-12-05) | **0.5064** | reproduces the 2026-12-08 publication exactly |
| Expanding window, last seven readings (12-06 →) | 0.5076, 0.5076, 0.5073, 0.5083, 0.5095, 0.5094, **0.5088** | **span 0.0022** (0.0045 last run) and **no longer monotone** — the drift decelerated and turned |
| 7-day incremental CFR | **0.5885** (0.6273 last run) | the quantity pulling the cumulative estimator up has **eased** |
| Free-delay Poisson back-calculation, eight windows | θ ∈ **0.513 – 0.559**, identified in **7 of 8** | still **entirely above** the applied value, and the span **widened** 0.031 → 0.046; the three shortest windows read 0.540 / 0.549 / 0.559 |
| Delay-pmf battery | 0.5046 (fast 2.5/4.0) – **0.5088** (central) – 0.5212 (slow 9.0/5.0); onset-basis 7.5/6.8 → 0.5171 | spread −0.004 / +0.012 |
| Post-mortem-confirmation mixture, φ = 0.2 / 0.35 / 0.5 | 0.5071 / 0.5058 / 0.5046 | at most −0.004 |
| X1's independent delay-corrected confirmed-case CFR | **48.3% (90% CrI 45.2–51.4%)** | centre 2.6 pp below — but the vintage is unchanged, so this is not an independent re-measurement this week |

`P_OBS_LOGIT_SD` **cut 0.182 → 0.180**, a partial give-back of last run's widening. The thing that
was widened for — "the estimator stopped being a plateau" — has half-resolved: the expanding window
halved its span and turned, and the recent-period CFR fell. What has **not** resolved is the
back-calculation disagreement, which widened; the short windows can read the recent period while a
cumulative estimator cannot, and they say the recent severity among *ascertained* cases is higher
than the cumulative figure. Hence 0.002, not more.

**The benchmark.** p_bench ~ Beta(mean **0.370**, sd **0.082**) — the BDBV CFR that *complete*
ascertainment would show. The mean rests on **B3g**, the only ascertainment-adjusted BDBV CFR
(0.314 pre-intervention, 0.251 post, ~15% under-ascertainment), which pools the two primary BDBV
investigations at (39+34)/((116+62)/0.85) = **0.349** rather than their uncorrected 73/178 = 0.410;
it is held up from there by B3c's in-ETC 0.50 and B3f's +3.8 pp/day diagnostic-delay coefficient,
and kept near the case-weighted pool rather than the outbreak-level pools (B3d 0.328, B3e 0.34,
B3f 0.248). **Held for an eleventh run**: no new BDBV CFR evidence of any kind exists. SitRep 29's
restatements of *this* outbreak's crude CFR (49.2%) and resolved-outcome CFR (64.0%) are quantities
this build already computes from the ledger, not complete-ascertainment benchmarks.

**The identity (M2, generalised).** Russell's form assumes perfect death ascertainment; here

> **ρ_c = ρ_d · p_bench / p_obs**, with p_bench/p_obs = 0.370/0.5088 = **0.7272**
> (last run 0.370/0.5064 = 0.7306).

At the drawn medians this route gives **D1 = 0.514** (50% 0.422–0.618; 90% 0.308–0.784).

### 4.2 D1b — the same identity per 4-week window (→ **cases**)

Applying one cumulative cCFR to 29 weeks assumes ascertainment was constant; B6 measured the
opposite. The identity is therefore applied per 4-week window and recombined as a **true-case-
weighted harmonic mean**, which is what "reported ÷ true" means for a cumulative total. The grid is
re-cut each run and now starts 2026-05-31.

| window | ΔC | p_obs,w | ρ_c,w/ρ_d |
|---|---|---|---|
| 2026-05-31 … 06-27 | 992 | **0.3387** | **1.0000 (CLIPPED)** |
| 2026-06-28 … 07-25 | 1926 | 0.6215 | 0.5953 |
| 2026-07-26 … 08-22 | 2314 | 0.5189 | 0.7130 |
| 2026-08-23 … 09-19 | 2158 | 0.4818 | 0.7680 |
| 2026-09-20 … 10-17 | 1783 | 0.4746 | 0.7796 |
| 2026-10-18 … 11-14 | 1921 | 0.5249 | 0.7049 |
| **2026-11-15 … 12-12** | **1834** | **0.5604** | **0.6603** |

Harmonic recombination = **0.7153** clipped (0.7187 unclipped). The cumulative form (D1) is 0.7272,
so D1b sits **1.6% below D1**. The grid covers **12 928 of 13 210 cases (97.9%)**. The **last
window's p_obs,w = 0.5604 is the highest of any window since the outbreak's second** — the ledger's
severity signal, localised in time. The **first window clips** (992 cases, 7.5% of the total,
p_obs,w = 0.3387 < p_bench), assigning the *upper bound* ρ_c,w = ρ_d to the outbreak's
least-ascertained phase, so the residual bias is still **upward**, explicit and bounded.

At the drawn medians, **D1b = 0.505** (50% 0.417–0.600; 90% 0.305–0.733).

### 4.3 D2 — community deaths, unsafe burials, the confirmed-only ledger (→ **deaths**)

ρ_d is built mechanistically as Gibbons' two legs:

> ρ_d = (confirmed / known) × (known / true), then a logit-scale structural shock.

**Leg 1 — confirmed/known.** Deaths inside a treatment centre are confirmed by construction. With
`s` = the share of **confirmed** deaths occurring **outside** a centre, `q` = P(a known
out-of-centre death is **ever** confirmed) and `a` = the centre share of **known** deaths,

> (1−a)q / (a + (1−a)q) = s  ⟹  a = q(1−s)/(s + q(1−s)),  confirmed/known = a + (1−a)q.

**`s` gains two MEASURED segments and a second deconvolution.** Its **weights are the repository's
own confirmed-death increments**; only the **shares** are external. Every denominator is
cross-walked against the repository's confirmed-death column (evidence §9):

* **X25 week 48:** "157 of 250" against the ledger's D(2026-11-29) − D(2026-11-22) = **250** — **exact**;
* **X25 week 47:** "158 of 241" against the ledger's D(11-22) − D(11-15) = **239** — off by **2**, so the *share* is used with the *ledger's* weight (the standing rule);
* X22: 171 of 302 against D(08-23) − D(08-16) = **302** — exact;
* DON619's 372-death window — exact; DON622's 482 — exact; DON625's 512 against **511** — off by 1; DON630's 720 against **718** — off by 2.

**The second deconvolution.** SitRep 29's week 47 (11-16 … 11-22) overlaps DON630's residual window
(11-04 … 11-17) by two days, so the residual is deconvolved again, exactly as it was against DON625:

> sub-overlap (2026-11-16 … 11-17) = D(11-17) − D(11-15) = **85** deaths
> community in the sub-overlap, at week 47's measured share = 85 × 0.65560 = **55.7**
> residual (2026-11-04 … 11-15) = 480 − 85 = **395** deaths; community = 296.0 − 55.7 = **240.2**
> ⟹ derived share for 2026-11-04 … 11-15 = 240.2/395 = **0.60822** (was 0.61661 over 480 deaths)

| segment | confirmed deaths | share | basis |
|---|---|---|---|
| start … 2026-08-16 | 2378 | **0.60811** | extrapolated: two-source late-Aug base 0.57811 + uplift 0.03 |
| 2026-08-17 … 2026-08-23 | 302 | **0.56623** | MEASURED — X22, denominator exact |
| 2026-08-24 … 2026-09-24 | 1153 | **0.63795** | interpolated: midpoint of X22 (left) and DON619 (right) |
| 2026-09-25 … 2026-10-06 | 372 | **0.70968** | measured, DON619 |
| 2026-10-07 … 2026-10-20 | 482 | **0.63693** | measured, DON622 |
| 2026-10-21 … 2026-11-03 | 511 | **0.65558** | measured, DON625 |
| 2026-11-04 … 2026-11-15 | 395 | **0.60822** | derived — DON630, deconvolved **twice** |
| **2026-11-16 … 2026-11-22** | **239** | **0.65560** | **MEASURED — X25 week 47 (NEW)** |
| **2026-11-23 … 2026-11-29** | **250** | **0.62800** | **MEASURED — X25 week 48, denominator exact (NEW)** |
| 2026-11-30 … 2026-12-12 | **516** | **0.62800** | carried — **unmeasured, 13 days** |
| **total** | **6598** | **s = 0.62695** | (prior run 0.62506; last run's rule on *this* data gives 0.62472) |

Coverage: **directly measured 32.7%** of cumulative deaths (26.3% last run), derived 6.0%,
interpolated-between-measurements 17.5%, extrapolated 36.0%, carried 7.8%. "Unmeasured"
(gap + tail) falls **28.5% → 25.3%**, and the newest measured share is **13 days** stale (18 last
run).

Then with **q = 0.790** (prior 0.775):

* a = 0.790 × 0.37305 / (0.62695 + 0.790 × 0.37305) = 0.29471 / 0.92166 = **0.31976**
* confirmed/known (mechanistic) = 0.31976 + 0.68024 × 0.790 = **0.85715**
* blended 0.75 / 0.25 with the mature-response analogue **0.878** = **0.86236**
* published centre = 0.86236 − 0.005 = **0.857** (prior run 0.849)

**Attribution of that +0.008** (generator's own grid): last run's `s` and `q` → 0.849; this run's
`s` with last run's `q` → **0.849**; both new → **0.857**. So **`q` contributes the whole +0.008 and
the re-segmentation of `s` contributes +0.000** — the two newly measured shares (0.656, 0.628) sit
*above* the 0.61661 that was carried, which pushes `s` up and ρ_d marginally down, almost exactly
cancelling the shorter tail.

**Why `q` moved, and why it is still capped.** For fifteen runs `q` rested on S1 (2026-08-21): 72%
of validated alerts laboratory-tested, shaded **up** 0.05 for "ever", and shaded **down** explicitly
by "S1's **49% SDB coverage**". X25 measures the death-side branch directly, with denominators:
SDB completion **94.6%** (wk 47) and **90.0%** (wk 48), two-week pooled **92.2%**; **871 post-mortem
swabs tested** in week 48 (191 positive) against **250** confirmed deaths — 3.48 post-mortem swabs
and 5.50 burial requests per confirmed death; "All alerts were verified"; 32 laboratories. The move
is capped at **+0.015**, far less than the indicator moved, because (a) SDB completion is
conditional on a *request*; (b) completed burial ≠ swabbed ≠ result linked into the national ledger
(X25 records a body "neither swabbed nor secured" on 29 November); and (c) **the direction inside
the measurement is down** — 94.6% → 90.0%, refusals 63 → 83, Tshopo 37.2%, Haut-Uélé 73.2%, and
Nord-Kivu (60% of the week's cases and deaths) at 88.5% against Ituri's 97.4%. Taking the pooled
92.2% at face value would give q = 0.922, conf/known 0.927 and **ρ_d = 0.788** — §5 prices it.

**sd CUT 0.072 → 0.071.**

1. **−0.004 THE MEASUREMENT BASE IMPROVED ON EVERY AXIS.** Measured coverage 26.3% → 32.7%;
   staleness 18 d → 13 d; carried tail 654/18 d → 516/13 d (10.3% → 7.8% of weight); unmeasured
   28.5% → 25.3%; the EPI-WIN-vs-DON630 +3.3 pp tension **resolved**; and `q` moves off a 113-day-old
   proxy onto a primary measurement with denominators.
2. **+0.003 THE CARRIED-FORWARD RULE ERRED.** Carried 0.61661; measured **0.63852** over 404 deaths
   → **+0.02191** (3.55% relative), ten times the first scoring and in the same direction. Two
   scorings now average **+0.0121**. This is a direct measurement of the residual risk in the one
   rule still applied to 7.8% of the weight.
3. **0.000 SDB completion is falling inside its own measurement.**

**Not released, which is why the cut stops at 0.001:** ECDC still says DRC data are "under
continuous review and harmonisation"; three denominators are off the ledger by 2, 1 and 2 deaths;
**36.0%** of `s`'s weight is still a pre-window extrapolation resting on a 0.03 uplift judgement;
and the step `q` describes end to end — swab → laboratory result → linkage into the national
confirmed-death column — is still not measured end to end.

**Leg 2 — known/true, raised 0.836 → 0.838 (sd 0.084 held).** Deaths that never generate any alert.

* **UP (+0.0035).** **The mortality-surveillance net is quantified for the first time.** X25, week
  48: **1374** burial requests and **871** post-mortem swabs tested against **250** confirmed
  deaths, with **28 967** alerts reported and all of them verified. This leg asks what fraction of
  true deaths ever enters the system at all, and until now *nothing* measured it. A system
  examining three and a half times as many bodies as it confirms is casting a wide net. Capped well
  below what the raw ratios suggest, because the denominator (true BVD deaths) is unknown and most
  of those swabs are negative by construction.
* **DOWN (−0.0015).** **The composition shift intensified and is measured on both streams.**
  Nord-Kivu took **285 of 472** new cases (60.4%) and **175 of 283** new deaths (61.8%) between the
  two ECDC readings; it leads week-48 cases 255 vs 185 for a second week and takes 55% of three
  weeks' deaths; it is worst on contact follow-up (73.2%) and now below Ituri on SDB (88.5% vs
  97.4%). Ituri's cumulative case share falls 66.46% → **65.54%**. Smaller on the death side than
  the case side because S9 finds Nord-Kivu zones have *higher* adjusted odds of a reported death
  (OR 1.46, 95% CrI 0.99–2.14, ~1.25-fold on the death:case ascertainment ratio).
* **DOWN (−0.0005).** **Contact follow-up deteriorated on both independent series** (AFRO 80.8% →
  79.1%; ECDC post-dip level 82.65% → 82.34%), with strikes and unpaid field-worker allowances,
  community refusals of swabbing and burial, and an attempted arson at a health centre in Beni.

Held up structurally by X3's "Deaths are considered a more reliable indicator of epidemic growth,
given higher relative ascertainment of fatal outcomes", and by the fact that ~57–71% of *confirmed*
deaths are community deaths — which proves community deaths reach and pass through the system at
scale rather than vanishing. **Net +0.002.** The sd is **held**: the new evidence bounds the
*width* of the alert net but still does not measure its *denominator*, and the composition risk grew.

**Structural shock `RHO_D_SHOCK_SD` cut 0.094 → 0.092 → 0.089** — the largest cut this parameter has
taken, on the 14/14 increment reconciliation (§1.2b), four external sources each matching a
different ledger row exactly (ECDC's 2026-12-08 row on all four columns for a fourth week; DON632's
2026-12-02 row on all four; AFRO SitRep 29's 2026-11-29 row on all four **plus** both of its weekly
case counts against the ledger's own increments; X1's denominator at 2026-12-04), ECDC's
eight-province split summing exactly to 12 956 / 6 445, a fifth zero-gap week with an empty
`insp_fallback`, a ninth clean retrospective validation, zero monotonicity breaks and 43 days
without a level conflict. The cut stops at 0.003 because ECDC still repeats the harmonisation
caveat and because the non-circular cross-check **loosened again** (§5).

**Result: ρ_d median 0.725** (50% 0.657–0.787; 90% 0.549–0.862) → factor **1.38** (90% 1.16–1.82).

### 4.4 D3 — funnel pressure, testing backlog, contact-tracing gaps, access (shape the shocks)

Not a route of its own; it sets the structural shocks and bounds D5.

* **Contact follow-up — now thirteen ECDC readings AND an independent AFRO series.** ECDC: 87.2
  (10-30) → 84.0 → 83.9 → 82.7 → **69.8 (11-09)** → 79.7 → 85.5 → 80.9 → 83.1 → 81.6 → 85.1 → 81.2
  → **81.6 (12-10)**. The 69.8% now sits **6.05 sd** below the mean of the other twelve; the robust
  level is the mean of the **eight** post-dip readings, **82.34%**. WHO AFRO measures the same
  construct with its own denominators: **80.8%** (wk 47) → **79.1%** (wk 48), 30 216 of 38 832 seen
  on 29 November, Nord-Kivu **73.2%** on a contact workload comparable to Ituri's, "more than one in
  five contacts was not reached each day". Two independent systems, 3.2 pp apart, both falling.
* **The alert cascade, re-measured with denominators.** 28 967 alerts in week 48, **all verified**;
  3149 (10.9%) validated and investigated as suspected cases — which corroborates EPI-WIN's "~100%
  of alerts investigated" three weeks later. But **only 49.5% of investigated suspects were isolated
  and transferred within 24 hours** (50.6% in week 47), "the main weakness of the alert-management
  cascade".
* **Suspected cases never tested.** S1's 72% of validated alerts laboratory-tested (target >90%) is
  still the only measurement of that step, now **16 weeks** old; the ledger's suspected-case columns
  have been dark for 129–154 days, so **this signal cannot be re-measured from the repository**.
* **In-repo proxy — the census held its drained plateau for a third week.** Funnel ratio over the
  last 17 days: 18.3, 16.5, 17.2, 17.4, 17.8, 18.8, 18.1, 17.7, 18.2, 16.2, 14.3, 15.3, 15.9, 15.6,
  15.1, 15.5, **16.76**, on a census of 1082 against the 2026-11-21 peak of 2208 (−51%). A plateau
  at a drained level is throughput; an administrative re-definition would have left a step and then
  a flat level at the *old* ratio.
* **Access and insecurity.** X25: insecurity around Beni (attempted arson at the Ngongolyo health
  centre, 29 November), Avakubi / Butuhe / Iga-Barrière control points closed or intermittently
  closed, delays in field-worker allowances and strikes, community resistance to screening,
  swabbing, safe burials and transfer; 94 WHO-verified attacks on health care (a count with no
  denominator). Earlier: X12's Cantine-Aloya attack (>1000 contacts lost), S2's 273 403 displaced in
  Ituri, S3's mining communities, informal settlements and IDP sites.
* **Count harmonization.** ECDC still says DRC data are "under continuous review and harmonisation",
  but the one concrete episode (+314 then −314 Ituri deaths) has **not repeated in 43 days**, and
  the seven new parser conflicts are a cumulative-vs-incremental read, not a level disagreement.

### 4.5 The M7 test — is the ledger's movement real, or is ascertainment changing?

Nyenswah's test: if independent streams move together, the change is real; if they diverge,
ascertainment may be moving. Two weeks before the anchor → at the anchor:

| stream | 2026-11-28 | 2026-12-12 | change |
|---|---|---|---|
| confirmed cases/day | 71.0 | 64.6 | **−9.1%** |
| confirmed deaths/day | 35.1 | 38.0 | **+8.1%** |
| recoveries/day (lagging) | 20.1 | 17.9 | −11.3% |
| isolation census | 1222 | 1082 | −11.5% |

**The two incidence streams diverged again, in the same direction.** Last run the build could not
separate the two readings — a case curve turning over ahead of its death curve, versus deteriorating
case ascertainment — and released none of the uncertainty. **This week a primary document
discriminates between them.** X25 measures the share of confirmed cases first identified at death:
**32% (wk 46), 35% (wk 47), 33% (wk 48)**, "a share that has not improved since October". If case
ascertainment were deteriorating fast enough to lift the cumulative CFR, the *mix* of ascertained
cases would be shifting toward the fatal end and this share would be **rising**. It is flat. Add
that the 7-day incremental CFR **fell** 0.6273 → 0.5885 and that the expanding window's drift
decelerated and turned, and the "turning case curve" reading is the better supported one. The build
therefore (i) moves the 0.01 weight back to **D1**, (ii) cuts `P_OBS_LOGIT_SD` by 0.002, and (iii)
cuts `RHO_C_SHOCK_SD` by 0.002 — but it does **not** reverse the direction p_obs has moved, because
the back-calculation's short windows still read 0.54–0.56.

### 4.6 D4 — external analogue prior on the EVD case reporting rate (→ **cases**)

Beta(mean **0.608**, sd **0.133**), mean **held for a sixteenth run**; weight **held at 0.17**.
Anchors: Gignoux capture–recapture 0.26 (0.34 on the union of lists); CDC/Meltzer 0.40; B6's Sierra
Leone districts 0.27–0.68 in Oct 2014 rising to ≥0.83 by Mar 2015; Scarpino 0.83; B12's DRC-specific
0.68–0.96; B9's 6% unrecognised symptomatic EVD; B3g's species-matched 0.85 (95% CrI 0.68–0.97) with
a serosurvey cross-check at 0.79. B6's "maturing response" premise — the main reason the mean sits
as high as 0.608 — is pulled **both** ways again (laboratories 2 → 32, all alerts verified, SDB
completion ~90–95%, against the epicentre moving into the worst-surveilled province and contact
follow-up deteriorating on two independent series), and both of those are *this outbreak's*
evidence, which belongs in D5 and in the shocks. Drawn median **0.614**.

### 4.7 D5 and D6 — this outbreak's own funnel, and the external estimate of its ascertainment

**D5 — the measured surveillance funnel, two Gibbons legs.**

*Leg A* = P(a true symptomatic case ever becomes a validated alert), re-derived by the **same
established formula** on a thirteenth reading and landing at Beta(**0.743**, 0.117):

> `CONTACT_FU_NOW` = mean(0.797, 0.855, 0.809, 0.831, 0.816, 0.851, 0.812, **0.816**) = **0.82338**
> follow-up ratio = 0.82338 / 0.8720 = **0.94424**  *(last run 0.94545)*
> follow-up multiplier = 1 − (1 − `EVER_RECOVERY`) × `F_CONTACT_ROUTE` × (1 − ratio)
> = 1 − 0.5 × 0.20 × 0.05576 = **0.99442**
>
> security share = 1000 contacts lost (X12) / 30 130 under follow-up (X7) = **0.03319** (unchanged)
> security multiplier = 1 − 0.5 × 0.20 × 0.03319 = **0.99668**
>
> leg A mean = 0.750 × 0.99442 × 0.99668 = **0.743**

with `CONTACT_FU_PREV` = 0.872 (ECDC 2026-10-30, the reading the original 0.750 was set against),
`F_CONTACT_ROUTE` = 0.20 (X3, re-measured by X16, now 34 days stale) and `EVER_RECOVERY` = 0.50.
For comparison: without the security term **0.7458**; undamped (`EVER_RECOVERY` = 0) **0.7367**;
scaling the whole funnel by the follow-up ratio **0.7082**. **AFRO's independent series is used as
corroboration, not as an input**, because `CONTACT_FU_PREV` is an ECDC reading and mixing sources
across a ratio's numerator and denominator would bias it; substituting a two-source "now" of 80.72%
would give leg A **0.742**, a **0.001** move (the damping factor is 0.5 × 0.20 = 0.1).

Leg A's **sd is HELD at 0.117** for a third run — two considerations that cancel. Narrowing: eight
post-dip readings inside a 79.7–85.5 band, and a *separate* measurement system with its own
denominators only 3.2 pp away. Widening: both series point **down**, the national figure hides a
worsening composition (Nord-Kivu 60.4% of the week's cases at 73.2% of contacts seen), and X25 adds
a weakness the ECDC indicator cannot see — only 49.5% of investigated suspects reach isolation
within 24 hours.

*Leg B* = P(ever confirmed | validated alert) ~ Beta(**0.790**, **0.071**): mean **+0.005**, sd
**−0.002**. The mean moves for the same reason and with the same cap as `q`, but now on a
measurement rather than an adjacent indicator: all 28 967 week-48 alerts verified, 3149 investigated
as suspected cases, 4167 samples tested across 32 laboratories, SDB completion 90–95%. Capped at
+0.005 because the cascade's measured weak point has **moved rather than closed** (49.5% isolated
within 24 h) and S1's 72%-tested is still the only direct reading of the live-patient testing step.
The sd moves because the census direction assignment has now held for a **third** week.

Drawn median of the product **0.592** (was 0.588). **Weight held at 0.15.**

**D6 — the external model-based ascertainment estimate for this outbreak.** X1 at its **tenth
vintage, unchanged** (cut-off 2026-12-04, pages updated 2026-12-08). **Only the ratio is used.**

> M_median = midpoint of the 30% interval ÷ X1's own confirmed denominator
> = (24 565 + 29 106)/2 ÷ 12 668 = 26 835.5 / 12 668 = **2.1184×**
> M_90%low = 18 602 / 12 668 = **1.4684×**;  M_90%high = 38 353 / 12 668 = **3.0275×**
> X1's own implied log-sd from the tails ≈ **0.2200**

**Target alignment.** X1's ratio is (confirmed *by the cut-off*) / (infections *to date*); the
target here is (*ever* confirmed) / (true cases with *onset* by the anchor). Two corrections, both
raising the ratio: (i) cases already onset but not yet confirmed will still be confirmed — at the
anchor confirmation rate of 64.6/day the in-transit pool is 3.4% (7 d), 4.9% (10 d) or 6.8% (14 d)
of the confirmed total; (ii) X1's denominator includes people infected but not yet symptomatic,
~2.5–3.5% at a ~7-day incubation. Combined (1+0.034…0.068)/(1−0.025…0.035) = **1.061–1.107**,
midpoint 1.084, applied as Normal(**1.08**, 0.05) truncated to [1.00, 1.20] — **held**, because the
anchor confirmation rate moved only 62.9 → 64.6/day. Drawn median **D6 = 0.510**.

**log-sd 0.262 → 0.269.** The extra (non-X1) component is **widened 0.143 → 0.155**, reversing last
run's cut on exactly the ground last run named: **X1 did not update**, so the stationarity
assumption is back and worse than it was — the lag is **eight days** instead of one, across a week
in which the ledger added 542 confirmed cases (+4.3%) and 266 deaths. That is worse than the
five-day lag that earned +0.014 two runs ago; it is held slightly below the 0.154 then applied
because the convergence diagnostics are unchanged-and-acceptable rather than deteriorating. Total
√(0.2200² + 0.155²) = **0.2691**. At 0.269 the implied 90% multiplier range is **1.36–3.30×**, which
still reaches X3's "three- to four-fold" at its upper edge. Also not released: X1's own limitations
— "not a measurement", posteriors that "largely track" weakly-informed priors, ascertainment fitted
as "one value over the window" although it "probably rose", "We do not have a line list, information
on case definitions or reporting completeness".

**Weights: 0.27 D1 / 0.17 D1b / 0.17 D4 / 0.15 D5 / 0.24 D6.** D6 is **cut 0.25 → 0.24**, reversing
last run's rise on exactly the ground that has reversed (vintage lag 1 d → 8 d), and the 0.01 goes
back to **D1** for a second, independent reason: §4.5's question against D1 has been partly answered
by a primary document. The sensitivity grid shows the lever is nearly flat anyway (ρ_c runs
0.553 → 0.538 from weight 0 to 0.50).

Routes are combined on the **logit** scale, then a `RHO_C_SHOCK_SD = 0.168` logit-scale shock
(**cut from 0.170**). Narrowing: §4.5's question is partly answered from a primary document; the
provenance base is the strongest it has been (14/14 increments, four exact external rows, a fifth
zero-gap week, a ninth clean validation, 43 days without a level conflict); the alert cascade is
re-measured with denominators; the census plateau has held a third week. Widening, and why the cut
stops at 0.002: the composition shift intensified and is now measured on both streams; contact
follow-up deteriorated on both independent series; only 49.5% of investigated suspects reach
isolation within 24 h; the back-calculation still sits entirely above p_obs and widened; the
left-hand funnel is dark for 129–154 days; D1b's first window clips again; S9's zone-level
heterogeneity is unresolved. Everything is capped at `RHO_MAX = 0.97`.

---

## 5. Combination, cross-check and sensitivity

| route | weight | median ρ_c | 50% | 90% |
|---|---|---|---|---|
| D1 CFR-ratio | 0.27 | 0.514 | 0.422–0.618 | 0.308–0.784 |
| D1b window-decomposed | 0.17 | 0.505 | 0.417–0.600 | 0.305–0.733 |
| D4 external analogue | 0.17 | 0.614 | 0.517–0.705 | 0.378–0.817 |
| D5 surveillance funnel | 0.15 | 0.592 | 0.516–0.663 | 0.403–0.755 |
| D6 external model | 0.24 | 0.510 | 0.424–0.613 | 0.325–0.798 |
| **combined ρ_c** | | **0.548** | 0.488–0.611 | 0.407–0.710 |
| **ρ_d (D2 build)** | | **0.725** | 0.657–0.787 | 0.549–0.862 |

**Coherence.**

* realised ρ_d/ρ_c (median of the ratio) = **1.302**; the pure identity would require
  p_obs/p_bench = **1.375**. The combined estimate is therefore slightly *less* case-pessimistic
  than the CFR identity alone (the pure CFR route would give ρ_c = 0.528), because D4 and D5 sit
  above it while D1b and D6 sit below.
* The implied **effective complete-ascertainment CFR** is 0.5088 × 0.548/0.725 = **0.384**, against
  the p_bench prior mean 0.370 — inside the p_bench distribution, on its upper side.
* **Non-circular cross-checks on ρ_d** (invert the identity using a route that does *not* use ρ_d):
  via D4 → 0.608 × 0.5088/0.370 = **0.836**; via D6 → **0.701**; the D2 mechanistic build
  **0.725**. The D6 inversion sits **0.024 below** the build, where last week it sat 0.018 below and
  the week before 0.010 above — the gap has widened for a second run, because ρ_d rose while ρ_c did
  not. Still small in relative terms (3.3%), so no parameter moves on it, but it is named as the
  reason the ρ_d shock cut stops at 0.003.
* **A new external coherence check.** X25 states that community deaths were **33%** of all confirmed
  cases reported in week 48. The ledger's own week-48 numbers are 480 confirmed cases and 157
  community deaths → 157/480 = **32.7%**, so the report's case-side statement reconciles with the
  repository to within rounding. That one in three *ascertained* cases is found only at death is
  qualitatively exactly what a build with ρ_d/ρ_c = 1.30 describes: fatal cases are caught far more
  reliably than non-fatal ones.
* **Implied totals** (context only; the CSV reports rates and factors): true cases ≈ **24 097**
  (90% 18 599 – 32 441), ~10 887 never reported; true deaths ≈ **9 095** (90% 7 658 – 12 014),
  ~2 497 never reported; implied true crude CFR **0.377** against the reported 0.4995.
* **External scale check.** X1's infection median at its 2026-12-04 cut-off is **26 835**; this
  estimate's true-*case* median at that same date (12 668 ÷ 0.548) is **23 108**. Lower, as it must
  be, because this task's denominator excludes asymptomatic and pre-symptomatic infection
  (B14/B15). At the anchor itself the true-case median is 24 097.
* **The external community-death statements now bracket the measurements.** X23's "~65%", X20's
  "over 65%" and X12's "two-thirds" sit above the death-weighted cumulative `s` = 0.627 — which is
  what a cumulative average should show when its earliest measured segments (0.566, 0.608) are its
  lowest — and X25's two measured weeks (0.656, 0.628) land right where X23's chart label said.

**Sensitivity (medians, from the generator's own grid).**

| lever | value → ρ_c |
|---|---|
| p_bench | 0.248→0.472 · 0.314→0.515 · 0.349→0.537 · **0.370→0.550** · 0.410→0.575 · 0.490→0.626 · 0.518 (X1's structural CFR/infection midpoint)→0.643 |
| p_obs | 0.460→0.571 · 0.4963 (last run's crude)→0.553 · 0.4995 (this run's crude)→0.551 · 0.5046 (fast pmf)→0.549 · 0.5064 (last run)→0.548 · **0.5088→0.548** · 0.5171 (onset basis)→0.544 · 0.5212 (slow pmf)→0.542 · 0.559 (top of the back-calculation range)→0.527 |
| D6 multiplier | 1.40→0.612 · 1.4684→0.601 · 1.80→0.565 · 2.0508 (ninth vintage)→0.547 · **2.1184→0.543** · 2.25→0.536 · 3.0275→0.506 · 3.50→0.492 · 4.00→0.481 |
| D4 mean | 0.50→0.528 · 0.55→0.536 · **0.608→0.546** · 0.70→0.563 · 0.79→0.583 · 0.85→0.600 |
| D5 leg A mean | 0.550→0.525 · 0.650→0.536 · 0.7082 (indicator at face value)→0.543 · 0.735→0.547 · 0.742 (two-source ECDC+AFRO)→0.548 · **0.743→0.548** · 0.750 (pre-dip anchor)→0.549 · 0.800→0.555 |
| D5 leg B mean | 0.72→0.540 · 0.75→0.543 · 0.785 (last run)→0.547 · **0.790→0.548** · 0.80→0.549 · 0.85→0.555 |
| D6 weight | 0.00→0.553 · 0.12→0.551 · **0.24→0.548** · 0.25 (last run)→0.548 · 0.35→0.544 · 0.50→0.538 |

| lever | value → ρ_d |
|---|---|
| s (out-of-centre share) | 0.566 (X22 alone)→0.736 · 0.590 (S1 alone)→0.734 · 0.62506 (last run)→0.730 · **0.62695→0.729** · 0.64→0.727 · 0.65→0.726 · 0.70→0.720 · 0.75→0.714 |
| q (ever-confirmed, known out-of-centre death) | 0.720 (S1 unshaded)→0.695 · 0.750→0.710 · 0.775 (last run)→0.722 · **0.790→0.729** · 0.800→0.734 · 0.850→0.757 · **0.922 (SitRep 29's two-week SDB completion at face value)→0.788** |
| confirmed/known | 0.800→0.680 · 0.820→0.697 · 0.835→0.710 · 0.849 (last run)→0.722 · **0.857→0.729** · 0.878→0.747 · 0.930→0.791 |
| known/true | 0.760→0.658 · 0.800→0.693 · 0.836 (last run)→0.725 · **0.838→0.726** · 0.880→0.763 · 0.895 (X1's `death_ascertainment` 30% midpoint)→0.776 · 0.910→0.789 |
| `CONF_KNOWN_SD` | 0.068 → ρ_d 90% [0.553, 0.859], width **0.307** · **0.071 (applied) → [0.550, 0.862], width 0.312** · 0.072 (last run) → [0.549, 0.862], width 0.314 · 0.076 → [0.545, 0.866], width 0.321 |

(The single-lever ρ_c/ρ_d values differ from the published medians by ≤0.003 because each lever is
re-drawn with the shock resampled; the published figures are the full joint draw.)

Three readings worth stating. First, **ρ_c is still far more sensitive to p_bench than to anything
measured**: the defensible span 0.248–0.518 moves ρ_c from 0.472 to 0.643. Second, **the death side
is now dominated by one parameter with one new measurement**: `q` alone spans ρ_d from 0.695 to
0.788 across its defensible range, and the published 0.790 sits deliberately near the bottom of what
the SDB measurement would support. Third, **the case side barely moved**, and what did move came
from two offsetting directions — a higher p_obs pushing down, a higher ρ_d pulling D1 and D1b up.

---

## 6. What changed versus the 2026-12-08 run — and an explicit attribution

| Quantity | 2026-12-08 | 2026-12-15 | Why |
|---|---|---|---|
| anchor_date / values | 2026-12-05, 12 758 / 6 332 (mirror, 0 d gap) | **2026-12-12, 13 210 / 6 598 (mirror, 0 d gap)** | Ledger. Fifth consecutive zero-gap, mirror-carried anchor |
| p_obs | 0.5064 (logit sd 0.182) | **0.5088 (sd 0.180)** | Series. Seven-reading span 0.0045 → **0.0022 and no longer monotone**; 7-day incremental CFR 0.6273 → **0.5885**; ninth four-decimal MLE agreement (κ̂ 0.6073); against a back-calculation range that widened to 0.513–0.559 and still sits entirely above |
| p_bench | 0.370 (sd 0.082) | **held** | No new BDBV CFR evidence of any kind; no RRA v6 |
| `s` | 0.62506, tail 654 deaths / 18 d | **0.62695, tail 516 / 13 d** | **AFRO SitRep 29**: weeks 47 and 48 become MEASURED segments, DON630 is deconvolved a second time (0.61661 → 0.60822 over 395 deaths), measured coverage 26.3% → **32.7%** |
| q | 0.775 | **0.790** | **SDB completion measured: 94.6% / 90.0%, pooled 92.2%**, with 871 post-mortem swabs tested in the week. Capped at +0.015 against a face value of 0.922 |
| confirmed/known | 0.849 (sd 0.072) | **0.857 (sd 0.071)** | Centre: `q` **+0.008**, `s` **+0.000**. sd −0.004 for the coverage gain, +0.003 for the carry rule's measured error |
| known/true | 0.836 (sd 0.084) | **0.838 (sd 0.084)** | Mortality-surveillance volumes quantified (+0.0035) against the intensified composition shift (−0.0015) and deteriorating follow-up (−0.0005) |
| ρ_d shock | 0.092 | **0.089** | 14/14 increment reconciliation; four external sources matching four different rows exactly; ninth clean validation; 43 days without a level conflict |
| **ρ_d** | 0.716, 90% 0.542–0.854, factor 1.40 | **0.725, 90% 0.549–0.862, factor 1.38** | Centre **+0.009**; the 90% width **0.313 → 0.312** |
| D4 | 0.608 (sd 0.133), weight 0.17 | **held** | Nothing external to this outbreak changed |
| D5 legs | A 0.743 (0.117), B 0.785 (0.073), weight 0.15 | **A 0.743 (0.117), B 0.790 (0.071), weight 0.15** | A: same formula on a thirteenth reading; sd held (two-system corroboration vs deterioration). B: the alert cascade re-measured with denominators; the census plateau's third week |
| **D6** | 0.510 (M 2.1184, log-sd 0.262, weight 0.25) | **0.510 (M 2.1184, log-sd 0.269, weight 0.24)** | **X1 did not update**: vintage lag 1 d → **8 d**, so the extra log-sd goes 0.143 → 0.155 and the weight returns to 0.24 |
| Route weights | 0.26 / 0.17 / 0.17 / 0.15 / 0.25 | **0.27 / 0.17 / 0.17 / 0.15 / 0.24** | D6 −0.01 (stale vintage) → D1 +0.01 (its open question partly answered) |
| Case shock | 0.170 | **0.168** | §4.5 partly answered from a primary document; best provenance week yet — against an intensified composition shift and deteriorating follow-up on two series |
| **ρ_c** | 0.547, 90% 0.407–0.707, factor 1.83 | **0.548, 90% 0.407–0.710, factor 1.82** | Centre **+0.001**; the 90% width **0.300 → 0.303** |
| New sources | AFRO sitrep 15, EPI-WIN, DON632, ECDC 12-03, X1 10th vintage | **WHO AFRO Weekly External Situation Report 29 (X25, primary PDF via IRIS), ECDC 2026-12-10 (X26), X1 re-read and unchanged, the re-run DON probe, the AFRO sitrep-30 probe** | §1.6 |

**Attribution (`reasoning/code/underreporting_attrib_2026-12-15.py`, same algebra throughout).**

| Run | ρ_c median [90%] | ρ_d median [90%] |
|---|---|---|
| **A\*** last run's parameters, last run's data, **last run's seed** — must reproduce the 2026-12-08 publication | **0.547 [0.407, 0.707]** | **0.716 [0.542, 0.854]** |
| **A** last run's parameters, last run's data, this run's seed | 0.546 [0.406, 0.705] | 0.717 [0.542, 0.854] |
| **B** last run's parameters, **this** run's data | 0.545 [0.405, 0.703] | 0.717 [0.542, 0.854] |
| **C** this run's parameters, this run's data (**published**) | 0.548 [0.407, 0.710] | 0.725 [0.549, 0.862] |

A\* reproduces the 2026-12-08 publication exactly in the median and both 90% bounds; A vs A\* is
pure Monte-Carlo noise at N = 400 000 (≤0.0003), and A/B/C are draw-comparable with one another.
C reproduces this run's CSV exactly.

**The data move is −0.0015 on ρ_c and +0.0000 on ρ_d; the judgement move is +0.0033 on ρ_c and
+0.0088 on ρ_d.** Seven days, 452 new confirmed cases and 266 new confirmed deaths.

One-at-a-time swaps out of B:

| swap | ρ_c [90%] | ρ_d [90%] |
|---|---|---|
| `s`: AFRO29 weeks 47/48 measured + DON630 re-deconvolved | 0.545 | 0.717 [0.542, 0.854] |
| **q 0.775 → 0.790** | **0.547 [0.407, 0.708]** | **0.724 [0.548, 0.862]** |
| conf/known sd 0.072 → 0.071 | 0.545 | 0.716 [0.543, 0.853] |
| known/true 0.836 → 0.838 | 0.545 | **0.718 [0.543, 0.856]** |
| ρ_d shock 0.092 → 0.089 | 0.545 | 0.717 [0.542, 0.854] |
| D6 log-sd 0.262 → 0.269 | 0.545 **[0.404, 0.705]** | 0.717 |
| D5 leg B 0.785/0.073 → 0.790/0.071 | 0.545 [0.406, 0.704] | 0.717 |
| p_obs logit sd 0.182 → 0.180 | 0.545 | 0.717 |
| weights → 0.27/0.17/0.17/0.15/0.24 | 0.545 [0.404, 0.704] | 0.717 |
| ρ_c shock 0.170 → 0.168 | 0.545 [0.405, 0.703] | 0.717 |

and the counterfactuals out of C: holding `q` at 0.775 gives ρ_d **0.718** — i.e. **`q` alone
accounts for essentially the whole of the death median's rise**; taking the SDB measurement at face
value (q = 0.922) would give ρ_d **0.788 [0.595, 0.918]** and ρ_c 0.568, which is the single largest
lever anywhere in this build and the reason the move was capped; holding the `s` segmentation at
last run's rule gives ρ_d **0.726** (so the newly *measured* shares cost −0.001, because they came
in *above* what was carried); holding `known/true` at 0.836 gives 0.723; holding `CONF_KNOWN_SD` at
0.072 gives 90% [0.549, 0.863]; holding D6's log-sd at 0.262 gives ρ_c 0.548 [0.408, 0.708]; holding
the ρ_c shock at 0.170 gives [0.407, 0.711]; holding last run's weights gives [0.408, 0.710]. 90%
widths: ρ_c 0.300 → **0.303** and ρ_d 0.313 → **0.312**.

**Four honest observations.** First, **the death side moved on one parameter and one document**: q
is 93% of the ρ_d change, and the document that moved it is a single weekly situation report. That
is a concentration risk of exactly the kind this build has flagged for D6 on the case side. Second,
**the newly measured community-death shares came in ABOVE the value that had been carried** — the
carry rule has now erred twice, both times low, by +0.00228 and +0.02191 — so the part of `s` that
is still carried (7.8%) is more likely too low than too high. Third, **the case side is becoming
hard to move**: the last four weekly moves in ρ_c are −0.008, +0.001, −0.006 and +0.001, with the
data and judgement moves pulling against each other almost every week, while ρ_d has just set the
highest value this build has published (0.725 against a previous maximum of 0.716). Fourth, **the single most valuable thing that happened this week was a
retrieval, not an event**: the AFRO channel, declared unretrievable for five runs, has now supplied
the newest death-location split *and* the only measurement of the death-side pipeline since August.

---

## 7. Main uncertainties

1. **p_bench remains the single most influential assumption.** Its supported range is 0.248 (B3f)
   to 0.50 (B3c in-ETC) — and to ~0.518 if X1's structural CFR per infection is taken literally —
   and that span moves ρ_c from 0.472 to 0.643, far more than anything measured this week. Eleven
   runs without a new BDBV CFR study.
2. **`q` is now the death side's dominant lever, and its new evidence is one document.** SDB
   completion (90.0–94.6%) measures *requests completed*, not *true out-of-centre deaths confirmed*.
   The build moved +0.015 where face value would have been +0.147 (ρ_d 0.788). If the SDB figure is
   closer to the truth than the cap allows, ρ_d is understated by up to 0.06.
3. **The carried-forward rule has now erred twice, both times low** (+0.00228, +0.02191). It is
   applied again to 516 deaths (7.8% of the weight) at week 48's 0.628, on a series whose last two
   measured weeks moved *down* (0.656 → 0.628). Direction unknown; magnitude bounded by ~0.002 on
   `s`.
4. **36.0% of `s`'s weight is a pre-window extrapolation** resting on `S_EARLY_UPLIFT` = 0.03 over
   the first 2378 deaths. It is the largest single unmeasured block in the death build and nothing
   this week touched it.
5. **D6 is one model, it did not update, and it is 8 days stale.** Its multiplier alone spans ρ_c
   from 0.612 (1.40×) to 0.481 (4.00×). The build widened its interval for the staleness but kept
   its weight at 0.24; if X1's next vintage moves materially, so will ρ_c.
6. **The composition shift is adverse, measured, and untracked by a cumulative estimate.** Nord-Kivu
   is now 60%+ of new cases and deaths while being the worst province on contact follow-up (73.2%)
   and now below Ituri on burial completion. A national cumulative ascertainment figure averages
   over a system whose epicentre has moved into its weakest part; S9 says the death:case
   ascertainment ratio differs by ~1.25-fold between the two provinces, and S5 confirms there is no
   zone-level ascertainment data with which to resolve it.
7. **The left-hand funnel is dark for 129–154 days.** "Suspected cases never tested" cannot be
   assessed from the repository; S1's 72%-tested is 16 weeks old and is still the only direct
   reading of the live-patient testing step.
8. **The non-circular cross-check on ρ_d has loosened for a second run** (D6 inversion 0.701 vs the
   build's 0.725; 0.010 above two runs ago, 0.018 below last run, 0.024 below now). Either ρ_d is a
   little high or D6 is a little low; the build does not move on it but names it.
9. **The M7 divergence is only partly resolved.** X25's stable post-mortem-detection share argues
   against a large ascertainment shift, but the free-delay back-calculation's short windows still
   read 0.54–0.56 against an applied 0.5088. If the recent period's true ascertained CFR is that
   high, ρ_c is overstated by ~0.02.
10. **Denominator mismatch with X1.** X1's denominator is *infections*; this task's is *symptomatic
    cases*. B14/B15 bracket the asymptomatic share between ~3% and ~25% — too heterogeneous for a
    point adjustment, so only a transit/incubation correction of 1.08 is applied.
11. **Week 47's denominator is off the ledger by 2 deaths**, as DON625's is by 1 and DON630's by 2.
    Shares are therefore applied to ledger weights; the residual inconsistency is small but real.
12. **Nothing in this build measures `known/true` directly.** The new volumes (5.50 burial requests
    and 3.48 post-mortem swabs per confirmed death) bound the *width* of the alert net, not the
    fraction of true deaths inside it. Its sd stays the widest in the build for that reason.

---

## 8. Self-check

`reasoning/code/underreporting_selfcheck_2026-12-15.py` runs **446** checks against the published
file and the repository, without importing the generator or the evidence script. **All 446 pass.**

* `reporting_rate` ∈ (0,1], `underreporting_rate` ∈ [0,1), `underreporting_factor` ≥ 1 on **every**
  row and every column.
* Per metric the three quantities are the **same distribution** under the monotone transforms, for
  the median **and every bound**, with the bounds swapping sides:
  `underreporting_rate[loX] = 1 − reporting_rate[hiX]` and
  `underreporting_factor[hiX] = 1 / reporting_rate[loX]`, exact at the printed precision because
  rounding is done **once**, on `reporting_rate`.
* Ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` holds on all six rows.
* Rates to 3 dp, factor to 2 dp; 6 rows; header matches the specification exactly (24 columns, no
  `horizon` / `days_from_anchor`), identical to the 2026-12-08 file's.
* `anchor_date` = **2026-12-12** re-derived independently from the CSV text; anchor values
  **13 210 / 6 598** re-read from the repository; the anchor is at or before the cutoff.
* Case/death difference justified: ρ_c **0.548** < ρ_d **0.725** because the two metrics are missed
  by different mechanisms — fatal cases are caught by mortality surveillance (5.50 burial requests
  and 3.48 post-mortem swabs per confirmed death; 90–95% burial completion), while non-fatal cases
  must present and be swabbed alive (only 49.5% of investigated suspects isolated within 24 h, one
  confirmed case in three found only at death, >80% of infections detected outside contact lists).
* Every CSV value traces to the method: the quantiles are the Monte-Carlo output of
  `underreporting_nowcast_2026-12-15.py`, whose every judgement is a named constant documented in
  its PARAMETERS block and reproduced in §4; the arithmetic for `s`, `q`, conf/known, leg A, leg B
  and D6 is printed by that script and reproduced in §4.3 and §4.7; the attribution script
  reproduces the published numbers exactly from the same algebra.
* Every current-outbreak figure traces to `data/processed/DRC_numerical_data_daily.csv` (or its
  metadata sidecar); every web input is cited in §1.4–§1.6 with a URL and a fetch date, and enters
  only as a benchmark, a composition share, a surveillance indicator, a contact-pool share or an
  external model ratio — **no external count enters any cumulative total**.

**This is a present-state nowcast of the share of cases and deaths never reported. It is distinct
from reporting delay (the late-reporting task) and it is not a four-week forecast of counts, regime
or spillover.**
