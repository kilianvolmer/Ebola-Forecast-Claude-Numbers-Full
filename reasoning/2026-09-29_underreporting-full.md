# Underreporting (ascertainment) nowcast — 2026 Bundibugyo Ebola outbreak, DR Congo

**forecast_date:** 2026-09-29 **Information cutoff:** 2026-09-29T01:00Z
**Output CSV:** `forecasts/underreporting/2026-09-29_full.csv` — **6 rows** = 1 country × 2 metrics × 3 quantities
**Prior run (used as a prior, explicitly revised, not copied):** `reasoning/2026-09-22_underreporting-full.md` / `forecasts/underreporting/2026-09-22_full.csv`

This is a **present-state nowcast of the permanent undercount** — the share of true cases and
deaths that is **never** reported as confirmed — keyed to `anchor_date`. It is **not** the
late-reporting / backfill estimate (reports that will arrive later; that is the separate
late-reporting task), and **not** a +1..+4-week forecast of counts, regime or spillover.
There are no horizon columns.

**Scope change from the previous run:** DRC only. Uganda is out of scope for this task now
(other countries enter only through the spillover forecast), so the 12-row two-country CSV of
2026-09-22 is not the shape of this output. The schema is the new one in full deciles.

---

## 1. Sources

### 1.1 In-repository — the only source of current-outbreak case and death figures

| File | What is used |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC national daily cumulative **confirmed cases / confirmed deaths / recovered / suspected cases / suspected deaths / suspected-in-isolation / suspected-under-investigation**, 2026-05-14 → **2026-09-26** (127 rows carrying cases, 126 carrying deaths, 102 carrying recovered) |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance. Three layers: (i) the `INRB-UMIE/BDBV2026-Data` GitHub per-indicator CSVs mirroring the INSP RDC daily SitReps — **authoritative**, this run running to **2026-09-21** for cases (7773), deaths (3759), recovered (1935) and isolation (839); (ii) `insp_gap_fallbacks` / `insp_fallback` SitRep-grid scrapes on dates the mirror lacks — **five new this run: 2026-09-22 … 2026-09-26**, the last being SitRep n°135, <https://insp.cd/sitrep-n135-mve-bdbv-26-09-2026/>; (iii) `insp_parser_preferred_overrides` on 2026-08-08 and 2026-08-25 |
| `data/processed/outdated_INSP_reports.csv` | Superseded-SitRep ledger (3 entries, all ≤ 2026-07-02); nothing anchor-relevant superseded |
| `data/processed/README_bdbv2026_mobility_data.md` | Context only for the access/mobility channel (7 DRC health zones with a Uganda point of entry, 4 357 mean daily passengers; a 44 × 44 IOM DTM displacement history for Ituri/Nord-Kivu). Contains no case or death figure and enters no arithmetic |

**No current-outbreak case or death count in this document comes from the web.** Web sources
supply (a) methods, (b) historical benchmarks, and (c) this outbreak's **surveillance-performance
indicators and qualitative response context** — none of which is a case or death count. Each is
cited below with a URL and the date it was fetched (**all fetched 2026-09-29**).

### 1.2 Data-quality findings this run

**(a) The mirror advanced five days (09-16 → 09-21) and revised nothing.** Every row that was
scrape-provisional a week ago is carried unchanged: 09-11 (7113/3437), 09-12 (7200/3475), 09-14
(7345/3545), 09-17 (7541/3639), 09-18 (7614/3676), 09-20 (7733/3732) — **6 of 6 unrevised**. All
three cumulative series remain monotone non-decreasing. This retires, for a second week running,
the hypothesis that the scrape layer garbles the case and death columns.

**(b) But the previous run's anchor row lost a cell.** The 2026-09-22 run anchored at 2026-09-16
on `C = 7475, D = 3605, R = 1798, iso = 905` and reported 4-of-4 stability at *its* predecessor's
anchor. The repository as it now stands carries **no confirmed-deaths value at all on 2026-09-16**
— cases 7475, recovered 1798 and isolation 905 are unchanged, but the deaths cell is empty. That
is **3 of 4 unchanged and 1 withdrawn**. The estimator's interpolated grid value there is 3608
(between 3577 on 09-15 and 3639 on 09-17), within 3 of the 3605 the prior run published, so
nothing material turns on it — but it is a direct argument for this run's anchor rule, which
requires the anchor date to actually *report* the metric.

**(c) The scrape layer's recovered column failed again, and this time it took the isolation
census with it.** The 09-22 scrape is clean (C 7820, D 3779, R 1951, iso 885 — R continues the
series from 1935). The **09-23, 09-24 and 09-25** scrapes claim `recovered = 70, 56, 43` against a
series standing at **1951**; the ingest pipeline rejected all three (the CSV carries no recovered
value on those dates), exactly as it rejected `recovered = 7` twice in September. But the *same
three rows* also claim `national_suspected_cases_in_isolation = 453, 446, 474` against a census
that had run 839–938 for three weeks — a 49% overnight halving — and the pipeline **accepted**
those, because the isolation census is not monotone and no admissibility rule catches it. Two
indicators from one scrape, one demonstrably garbage: **the census halving is treated as
unverified**, the last trustworthy census reading is 885 on 2026-09-22, and both readings are
carried through §4.4 rather than one being picked. This is the one place where a repository value
is used with an explicit caveat rather than at face value.

### 1.3 What the ledger says about itself, at the anchor

| Indicator | Value | Note |
|---|---|---|
| anchor confirmed cases / deaths | **8067 / 3901** (2026-09-26) | both reported on that date |
| crude CFR | 3901 / 8067 = **0.4836** | 0.4823 at the prior anchor |
| outcome-resolved share | (3779 + 1951) / 7820 = **0.7327** (2026-09-22, last recovered) | **+0.0099** on the prior run's 0.7228, resuming after last week's stall (+0.0009) |
| deaths / resolved outcomes | 3779 / 5730 = **0.6595** | falling again (0.6672) |
| suspect-isolation census | **885** (2026-09-22, last trustworthy) | vs 905 at the prior anchor and a series high of 938 on 09-14 |
| pending investigations per confirmed case | 13 393 / 3973 ≈ **3.37** | both 2026-08-04; that column is now dark **56 days** |
| `national_cumulative_suspected_cases` | 270 (2026-08-04) | dark **56 days** |
| `national_cumulative_suspected_deaths` | 91 (2026-07-11) | dark **80 days** |

### 1.4 Method sources (web — methods only)

| # | Source | Used for |
|---|---|---|
| M1 | Nishiura H., Klinkenberg D., Roberts M., Heesterbeek J.A.P. 2009, *PLoS ONE* 4(8):e6852, delay-adjusted CFR in the Epiverse-TRACE `cfr` form — <https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html> | `u_t = Σ_i Σ_j c_{i−j} f_j / Σ_i c_i`; cCFR = (D_t/C_t)/u_t |
| M2 | Russell T.W., Golding N., Hellewell J., et al. 2020, *BMC Medicine* 18:332 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC7577796/> | "the ratio of this baseline CFR to our estimate of the dCFR for a given country can be used to derive a crude estimate of the proportion of symptomatic cases that go unreported". Their form fixes ρ_d = 1; generalised here to **ρ_c = ρ_d · p_bench / p_obs** |
| M4 | The M2 identity per 4-week window, recombined | ρ_c,w = clip(ρ_d·p_bench/p_obs,w ≤ 1); ρ_c = Σ_w ΔC_w / Σ_w (ΔC_w/ρ_c,w) — the true-case-weighted (harmonic) mean, which is what "reported ÷ true" means for a cumulative total |
| M5 | Gibbons C.L., Mangen M.-J.J., Plass D., Havelaar A.H., et al. 2014, *BMC Public Health* 14:147 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC4015559/> | The surveillance pyramid: **under-ascertainment** (never reaches care) × **underreporting** (reaches care, never recorded); and **"MF = 100/(percentage reported or ascertained or estimated)"**, which is literally the CSV's `underreporting_factor`. Also, on uncertainty: "even small degrees of uncertainty in measuring individual components of UE can lead to wide ranges in incidence estimates and MFs" |
| M6 | Lipsitch M., Donnelly C.A., Fraser C., et al. 2015, *PLOS NTD* 9(7):e0003846 — <https://journals.plos.org/plosntds/article?id=10.1371%2Fjournal.pntd.0003846> | "**The CFR will typically be higher among detected cases than among the entire population of cases**" — the formal statement of why the CFR excess measures missing mild cases, and why every historical benchmark leans high as an estimate of the complete-ascertainment CFR |
| **M7** | **NEW this run.** Nyenswah T.G., et al. "Evidence for Declining Numbers of Ebola Cases — Montserrado County, Liberia, June–October 2014", *MMWR* 2014;63(46):1072–6 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC5779509/> (fetched 2026-09-29) | The **multi-stream test of whether an observed decline is real or an ascertainment collapse**. Verified: ETU admissions "declined by 67%", RT-PCR positivity "from a maximum of 79% positive at week 34 … to 51% positive by week 43", body collection "peaked at 380 bodies in week 38 … declined to 160 by week 43"; and, on the counter-hypothesis, "refusal of an unknown number of persons to report cases or burials" but "no increase in frequency of such secret burials … to account for the recorded decrease". Implemented in §4.5 |
| M3 | Jarvis C.I., et al. 2022, *PLOS Comput Biol* 18(5):e1008800 | Cited as a method that **cannot** be applied: it needs case-investigation records naming infectors, which the repository does not hold |
| B1 | WHO Ebola Response Team, *NEJM* 2014;371:1481–95 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC4235004/> | Delay pmfs: onset→hospitalisation 5.0 ± 4.7 d; hospitalisation→**death 4.2 ± 6.4 d**; hospitalisation→**discharge 11.8 ± 6.1 d**. Also the qualitative three-channel statement that "The true numbers of cases and deaths are certainly higher" |

### 1.5 Benchmark sources (web — historical outbreaks)

| # | Source | Verified content |
|---|---|---|
| **B3g** | **NEW and the most consequential of the run.** de Padua B., Akhmetzhanov A.R., "Estimated Transmissibility and Case Fatality Rate of Bundibugyo Virus, Uganda, 2007", *Emerg Infect Dis* 2026;**32(10)**, **early release 2026-09-16** — <https://wwwnc.cdc.gov/eid/article/32/10/26-1175_article> (fetched 2026-09-29) | An **ascertainment-adjusted** re-analysis of the only other well-documented BDBV outbreak. Verified: adjusted pre-intervention CFR **"31.4% (95% CrI 21.8%–42.8%)"**, "decreased to **25.1% (95% CrI 16.3%–34.6%)**" post-intervention; approximately **"15% (95% CrI 2.7%–31.7%) of cases were under ascertained"**, i.e. "**20 (95% CrI 3–51) cases predicted to be missed**"; a serosurvey cross-check implying "**21.0% of symptomatic infections were unascertained**"; R_t **1.55 (1.02–2.36)** falling to **0.50 (0.17–1.15)** after intervention |
| B3a | Wamala J.F. et al., *Emerg Infect Dis* 2010;16(7) — <https://wwwnc.cdc.gov/eid/article/16/7/09-1525_article> | Uganda 2007 BDBV: 192 suspected, 42 laboratory positive, 74 probable; **39 of 116 confirmed-and-probable died (CFR 34%)** → 0.336 |
| B3b | MacNeil A. et al., *Emerg Infect Dis* 2010;16(12) — <https://wwwnc.cdc.gov/eid/article/16/12/10-0627_article> | "Of the 43 cases confirmed from acute-phase samples, **17 deaths occurred, for a proportion of 40%**" → 0.395 |
| B3c | Kratz T. et al., *PLOS One* 2015 (2012 Isiro, DRC BDBV) — <https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0129333> (re-fetched and re-verified 2026-09-29) | "**36 confirmed, 21 probable and 5 suspect cases, including 34 fatalities (CFR 54,8%)**" → 34/62 = 0.548; "The CFR for community cases was 55.9%", "**93.8% for probable**", "**22.2% for confirmed**"; "**CFR of ETC cases (all confirmed) was 50.0%**" |
| B3d | Izudi J., Bajunirwe F., *J Infect Public Health* 2024;17(1):25–34 | Species-specific pooled CFR, 42 outbreaks: **Bundibugyo 32.8% (95% CI 25.8–40.2)**; Zaire 66.6%; Sudan 48.5% |
| B3e | Nyakarahuka L. et al., *BMC Infect Dis* 2016;16:708 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC5124280/> | "*Bundibugyo ebolavirus* was the least severe" at **34%** |
| B3f | Paasi G., Okware S., Olupot-Olupot P. 2025, *J Epidemiol Glob Health* 15(1):130 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12605935/> | Pooled CFR across seven Uganda outbreaks **45.4% (26.2–65.2)**; by species **Bundibugyo 24.8%**; and — cutting the other way — each additional day from first case report to specimen collection raises CFR, **β = 0.142** (p = 0.025), ≈ **+3.8 percentage points per day** at a 45% baseline |
| B2 | CEPI, *Bundibugyo Virus — What it is and what it is not* — <https://cepi.net/bundibugyo-virus-what-it-and-what-it-not> | "case fatality rates of **between 30 percent and 50 percent**" |
| B4 | WHO, 2018-2020 North Kivu–Ituri final tally — <https://www.who.int/emergencies/situations/Ebola-2019-drc-> | "3481 cases (3323 confirmed, 158 probable) … 2299 people died" → confirmed share of known deaths ≥ (2299−158)/2299 = **0.931**, a **strict** lower bound by B5 |
| B5 | Medley A.M., et al., *MMWR* 2020;69:14–19 — <https://www.cdc.gov/mmwr/volumes/69/wr/mm6901a4.htm> | DRC's probable class includes "Suspected case in a person who is **dead** and has an epidemiologic link to Ebola" — unswabbed community deaths are excluded from the confirmed column by construction |
| B6 | Dalziel B.D., Lau M.S.Y., Tiffany A., et al., *PLoS NTD* 2018;12(1):e0006161 — <https://journals.plos.org/plosntds/article?id=10.1371%2Fjournal.pntd.0006161> | District reporting rates 0.27–0.68 in Oct 2014, rising to "at or above" 0.83 in all districts by 30 March 2015; Western Area Urban 0.96 by 5 January 2015 |
| B8b | Polonsky J. et al., *Emerg Infect Dis* 2021;27(12) — <https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article> | DRC 2018–2020 unilist capture–recapture: contact tracing found **99%** of case-patients with any contacts but only **48%** of case-patients whose contacts became infected |
| B9 | Gayedyu-Dennis D. et al. (PREVAIL), *J Infect Dis* 2022 | Unrecognised symptomatic EVD equal to **6%** of a followed household-contact cohort — even intensive follow-up misses cases |
| B10 | WHO DON 2019-05-16 | "approximately two thirds (68%)" of listed DRC EVD deaths occurred outside ETCs |
| B12 | Worden L. et al., *PLOS NTD* 2019;13(8):e0007512 | DRC-specific: reported proportion of all known cases "from a low of 68% to a high of 96%" |
| B13 | Warsame A. et al., *BMC Medicine* 2023;21:484 (Red Cross SDB, eastern DRC 2018-19) | Oral-swab collection **93.6%** complete for community deaths; but only 61% of SDBs fully successful, and insecurity events raise the odds of an unsuccessful burial **1.73× (95% CI 1.47–2.03)** |

### 1.6 This outbreak's surveillance-performance indicators and qualitative context (web)

These are **not case or death counts**. They are programmatic surveillance indicators and
qualitative response context for the 2026 DRC outbreak, which this run's task explicitly permits
and which — for the first time — let several signals be *measured* rather than assumed.

| # | Source | Verified content used |
|---|---|---|
| **S1** | **Kabasele D., Meyer E., Kabore I., et al.**, "Notes from the Field: Characteristics and Monitoring of the 2026 Outbreak of Ebola Disease Caused by Bundibugyo Virus — Democratic Republic of the Congo, August 2026", ***MMWR* 2026;75:554–556**, published **2026-09-10**, indicators **as of 2026-08-21** — <https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm> (fetched 2026-09-29, verbatim on a second targeted re-fetch) | "An average of **10.6 contacts were identified per confirmed case (target = ≥20)**"; "The percentage of confirmed new cases previously identified as known contacts (last reported July 12, 2026) was **15%–20% (target = >90%)**"; "The average percentage of alerts investigated within 24 hours (last reported August 5, 2026) was **83% (target = >90%)**"; "**Laboratory testing was performed for 72% of validated alerts (target = >90%)**"; "more than one half (**59%**) of confirmed Ebola deaths are occurring **outside an Ebola treatment unit** (ETU) (target = 0%)"; "Fewer than one half (**49%**) of affected health zones had at least one **SDB team** (target = 100%)"; and the interpretive sentence "An average of 10.6 contacts were identified per case … **suggesting underreporting and underascertainment** of case contacts" |
| **S2** | **WHO Disease Outbreak News 2026-DON602**, published **2026-05-16** — <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON602> (fetched 2026-09-29) | "a critical four-week detection gap between the onset of symptoms of the presumed index case … and the laboratory confirmation of the outbreak"; "**a large number of community deaths has been reported potentially associated with unsafe burial practices**"; "Ongoing conflict in Ituri province **restricts the movement of surveillance teams**, limits the deployment of Rapid Response Teams"; contact tracing faces "**difficult access and highly mobile populations, increasing the risk of high-risk contacts being lost to follow up or never identified**"; Ituri hosts **273 403 displaced persons** |
| **S3** | **WHO Disease Outbreak News 2026-DON617**, published **2026-09-10** — <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON617> (fetched 2026-09-29) | "**85.3%** of identified contacts were successfully monitored during the previous 24 hours with **21 359 contacts seen out of 24 719** requiring follow up"; the outbreak sits in "a complex humanitarian setting characterized by insecurity, armed conflict, and widespread population displacement" which "impede[s] surveillance, case investigation and contact tracing activities"; "restricted access to healthcare in **mining communities, informal settlements and sites for internally displaced persons** further undermine early case detection" |
| **S4** | **Fujiwara S., Nishiura H.**, "R0 of Bundibugyo virus disease and the critical issue of case ascertainment in the Democratic Republic of the Congo", *New Microbes New Infect* **2026;72:101811**, published **2026-07-07** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC13380055/> (fetched 2026-09-29) | R₀ from suspected **and** confirmed cases **3.26 (95% CI 3.01–3.52)** against **8.90 (7.17–10.87)** from confirmed cases only; "the actual incidence is substantially greater than reported count"; RT-PCR capacity "as small as **40 testing per day** by early June 2026"; "This is the **first ebolavirus outbreak in which suspected cases continued to substantially dominate all diagnosed cases for the first month** of the outbreak" |
| S5 | Verheyden J.G.L., Nzanzu Mudogo C., Jacquet W., medRxiv 2026.08.19.26360792 v2, posted **2026-09-11** — <https://www.medrxiv.org/content/10.64898/2026.08.19.26360792v2.full> (fetched 2026-09-29) | Reports **no** ascertainment parameter, and states the limitation directly: "zones vary in laboratory access, health-facility density, and reporting infrastructure, and a zone with weaker case-finding could show an artefactually low Rt", with "**no zone-specific ascertainment data** with which to test this directly". Cited as confirmation that sub-national ascertainment heterogeneity remains unmeasured by anyone, not just by this repository |
| S6 | Mooring E.Q., et al., "Modeled Scenario Projections for the Ebola Disease Outbreak Caused by Bundibugyo Virus, 2026", *MMWR* 2026;75(22):285–289, published **2026-06-11** — <https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm> (fetched 2026-09-29) | "the true number of BVD deaths that occurred through May 24, 2026, is unknown. Some deaths from BVD might not have been confirmed"; the authors therefore modelled **three** assumed cumulative death counts spanning a 4× range. Cited as an independent acknowledgement that death ascertainment in this outbreak was materially incomplete early on |
| S7 | *Cureus* editorial, "Closing Critical Gaps in the 2026 Bundibugyo Ebola Response: Five Actionable Priorities", July 2026 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC13427566/> (fetched 2026-09-29) | States "contact follow-up in Ituri province is only 21%". **Recorded as a conflict, not used.** It cannot be reconciled with S3's national 85.3% monitored-in-24 h without knowing the two denominators, and an editorial is weaker evidence than a WHO DON or an MMWR field report. Its existence widens, rather than moves, the contact-tracing judgement |

**One abstention, recorded.** Search results surfaced further 2026 publications about this
outbreak carrying *case and death totals* (a Lancet ID recalibrated modelling study — page
returned HTTP 403 — a Nature Health cross-border paper, an NEJM review, Wikipedia). **No case or
death figure was taken from any of them.** Where a fetched page did display counts (S1 quotes
5458 confirmed cases / 2606 deaths as of 2026-08-21), the figure was **not used**; it is noted
only because it matches the repository row for 2026-08-21 exactly (`C = 5458, D = 2606`), which
is an external corroboration that the in-repo series is the national ledger and not a derived
or stale copy.

### 1.7 Analysis scripts (this run)

| Script | Purpose |
|---|---|
| `reasoning/code/underreporting_current_evidence_2026-09-29.py` | Provenance audit; validation of the previous run's anchor; the M1 delay-adjusted CFR with the full delay / post-mortem / κ / free-delay-back-calculation sensitivity battery; the M4 window decomposition; the M7 multi-stream decline test; the dark-indicator census; a monotonicity audit. Imports `scripts/underreporting_cfr_deconv_2026-09-15.py` **unmodified** (read only) and overrides only its three date constants, so the estimator is last week's vetted code driven to this week's dates |
| `reasoning/code/underreporting_current_nowcast_2026-09-29.py` | 400 000-draw Monte Carlo (seed 20260929). Every judgement call is a named, documented constant in its PARAMETERS block. Writes the CSV and prints the sensitivity grid reproduced in §5 |
| `reasoning/code/underreporting_current_selfcheck_2026-09-29.py` | **361** automated validity / coherence / schema / precision / anchor-provenance checks on the output CSV — all pass (§8) |

No file outside `forecasts/underreporting/`, `reasoning/code/` and this document was created or
modified. No git command was run.

---

## 2. Frame

* `forecast_date` = **2026-09-29**; information cutoff **2026-09-29T01:00Z**; nothing published
  after it is used.
* Country = **DRC** only.
* **`anchor_date` = 2026-09-26**, applying this run's rule literally: the latest date on or before
  the cutoff on which the DRC series reports **either** cumulative confirmed cases or deaths. On
  that date it reports **both**. `anchor` = **8067 confirmed cases, 3901 confirmed deaths**.
* **Target.** Of all true BDBV cases (by symptom onset) and deaths (by date of death) in DRC up to
  2026-09-26, whether or not ever tested, the fraction **ever** reported as a confirmed case or
  confirmed death — *including reports that arrive after the anchor*. Cases and deaths still in
  transit through the funnel are **not** underreporting here.

**Note on the anchor rule versus the previous runs'.** Runs up to 2026-09-22 anchored at the last
*mirror-carried* date. That rule would have given 2026-09-21 (`C = 7773, D = 3759`). This run
follows the task's explicit rule instead. The choice is immaterial and measured, not asserted:
`p_obs` is **0.4986** at 09-26 against **0.4999** at 09-21, and the combined case reporting rate
is **0.573** against **0.572** — a 0.001 difference against a 90% width of 0.333. The 09-26 row is
scrape-supplied, but its two values pass the independent mutually-unique admissibility test, the
mirror has now twice overtaken earlier scrape rows without revising any of them, and — see §1.2(b)
— the mirror-frontier rule would this week have anchored the *deaths* metric on a date whose
deaths cell has since been withdrawn.

---

## 3. Evaluation of the 2026-09-22 forecast against what has since been reported

Ascertainment is never directly observed, so "evaluation" means: did the ledger's subsequent
evolution behave as that run's reasoning said it would, and were its stated premises confirmed?

| The 2026-09-22 run said | What the ledger now shows | Verdict |
|---|---|---|
| ρ_c 0.598 (90% 0.418–0.793), factor 1.67 | Not directly observable. Under a constant ρ_c its implied never-reported pool grows from ≈5 030 at its anchor to ≈5 420 at this one; nothing in the data contradicts it | Not falsified |
| ρ_d 0.765 (90% 0.597–0.888), factor 1.31 | As above | Not falsified, but see the row below |
| p_obs = 0.5020, "widened because the expanding-window cCFR has declined three readings" | 0.4986 at the new anchor. The decline extended to **five** consecutive readings (0.5084 → 0.5056 → 0.5024 → 0.4999 → 0.4986) | **Correct call.** The drift was real, and widening rather than re-centring was the right response |
| "Deaths are decelerating cleanly for the first time"; cases "still flat and oscillating, not trending" | Deaths kept decelerating (36.6 → **28.9**/day, −21%). **Cases broke the oscillation**: 85.1 → 67.4 → **56.4**/day, with 7 < 14 < 21 < 28-day rates monotone (56.4 < 61.9 < 69.7 < 72.4) and the 7-day rate at its lowest since **2026-07-17** | Half right. The case call was correctly cautious and has now been overtaken |
| "The incremental CFR has been below the crude for two consecutive weeks … carried as an open direction, not banked" | The 7-day incremental CFR is back to **0.5114**, above the crude 0.4836; week-on-week it reads 0.469, 0.503, 0.475, 0.511 | **The caution was right.** The pattern was oscillation, and nothing was banked on it |
| "The confirmation funnel re-congested to 11.89 d … suspects are accumulating faster than they are being confirmed" | The ratio rose further, to **14.89 d** at 09-22 — but almost entirely through the *denominator*: the census fell 905 → 885 while confirmations fell 76.1 → 59.4/day. A census falling alongside throughput is not accumulation | **Partly falsified in mechanism.** The number moved as predicted; the interpretation ("suspects accumulating") did not survive the decomposition |
| "4 of 4 anchor values unrevised" (at *its* predecessor's anchor) | At *its own* anchor, 3 of 4 hold and the **deaths cell at 2026-09-16 has been withdrawn** | A caution about treating mirror-carriage as permanence |
| "An external current-outbreak underreporting estimate exists and was deliberately not used" | This run's task explicitly permits existing ascertainment estimates and surveillance context as cited web input. Opening that material produced **S1–S4**, which measure four signals every previous run listed as unassessable | **The abstention cost real information.** It is reversed here, within the rule that case and death *counts* still come only from the repository |

**What changed as a result.** Three parameters moved and one new signal was added — §7 lists them
with magnitudes. In short: `p_bench` down (a new BDBV-specific, ascertainment-adjusted CFR),
both ρ_d legs down (the first outbreak-specific measurements of SDB coverage, alert testing and
contact-tracing yield), a new route D5 built from those measurements, and the case band widened
because the two families of evidence now disagree about the *level* more than they ever have.

---

## 4. The signals

All arithmetic below is reproduced by the two scripts in §1.7.

### 4.1 D1 — delay-adjusted CFR versus the BDBV benchmark (→ **cases**)

The crude CFR (0.4836) is biased **down** because only 73.3% of confirmed cases have a recorded
outcome; the naive resolved CFR is biased **up** because deaths resolve faster than discharges.
M6 states why the corrected figure is informative at all: a CFR measured on detected cases exceeds
the population CFR because the undetected are disproportionately mild. Deconvolving the
repository's own daily series against the B1 delay pmfs:

| Estimator | Adjusted CFR among **ascertained** cases |
|---|---|
| **Nishiura (M1), B1 central delays, u_T = 0.9698** | **0.4986** |
| Joint deaths+recoveries Poisson MLE at κ̂ = **0.5513** | 0.4988 |
| κ fixed at 0.4 / 0.5 / 0.6 / 0.8 / 1.0 | 0.454 / 0.483 / 0.514 / 0.577 / 0.639 |
| Free-delay back-calculation, full series | 0.508 *(sd pegs the bound)* |
| … mature (06-13) — delay sd 5.66 d, **identified** | 0.513 |
| … 12 wk (07-10) | 0.522 *(sd pegs)* |
| … 9 wk (07-31) — sd 1.64 d, **identified** | 0.517 |
| … 7 wk (08-14) — sd 1.32 d, **identified** | 0.504 |
| … 5 wk (08-28) — sd 1.25 d, **identified** | 0.488 |
| … 4 wk (09-04) — sd 0.77 d, **identified** | 0.491 |
| … 3 wk (09-11) | 0.465 *(sd pegs)* |
| Delay sensitivity: fast 2.5/4.0 · onset-basis 7.5/6.8 · slow 9.0/5.0 | 0.4917 · 0.5117 · 0.5170 |
| Post-mortem-confirmation mixture φ = 0.2 / 0.35 / 0.5 | 0.4959 / 0.4939 / 0.4919 |
| Convolution LS, deaths only (upper outlier, not weighted) | 0.5407 |

Four diagnostics, and this week **three of them favour the estimator**:

1. **Identification improved sharply.** Five of the eight back-calculation windows are now
   identified (delay sds 0.77–5.66 d) where last week the four most recent were weakly identified
   in a flat-incidence regime; θ narrowed to **0.465–0.522** from 0.459–0.525. The mechanism is
   the epidemic turning: a convolution is only informative about a delay when incidence varies.
2. **κ̂ reversed back up**, 0.549 → **0.5513**, undoing last week's reversal, and the joint MLE's
   θ (0.4988) now agrees with the Nishiura value to three decimals.
3. **The outcome-resolved share resumed rising**, +0.0099 to 0.7327 after last week's +0.0009
   stall, and D/(D+R) fell again to 0.6595.
4. **Against:** the expanding-window cCFR has now declined for **five** consecutive readings.
   That is drift, not a plateau. It is small (−0.0098 over five weeks) and smooth, and for a
   **cumulative** target the cumulative-ledger value is still the right centre — but it is why the
   spread is only modestly narrowed. A second unresolved pull: the newly identified delay *means*
   are ≈1 day, which would put `p_obs` at the crude **0.4836**, at the bottom of the band.

→ **p_obs = 0.4986, logit-normal sd 0.205** (narrowed from 0.210; 90% ≈ 0.415–0.582). The
interval covers the crude (0.4836), the post-mortem floor (0.4919), the fast-delay case (0.4917),
the identified back-calculations (0.488–0.517) and the slow-delay ceiling (0.5170).

**p_bench — the CFR under complete ascertainment. MOVED to Beta(mean 0.370, sd 0.078)** from
Beta(0.390, 0.074). Draws: median 0.367, 50% [0.315, 0.422], 90% [0.246, 0.503].

The move is driven by **B3g**, which is the first BDBV estimate that is *itself* corrected for
under-ascertainment — i.e. the first one that estimates the quantity p_bench is defined to be:

> **Down.** B3g's adjusted pre-intervention CFR is **0.314 (95% CrI 0.218–0.428)**, below the
> 0.336 crude figure the Uganda-2007 arm has contributed until now, and its measured
> under-ascertainment of **15%** implies the same correction should be applied to the other arm.
> Applying it symmetrically to the case-weighted pool of the two primary investigations:
> Uganda 39/(116/0.85) = **0.286**, Isiro 34/(62/0.85) = **0.466**, pooled
> (39+34)/(136.5+72.9) = **0.349** — against the uncorrected pool of 73/178 = **0.410** that the
> previous runs used as their primary estimator. M6 says the same thing generically: every
> detected-case CFR leans high as an estimate of the complete-ascertainment CFR. Previous runs
> shaded 0.410 → 0.390 for exactly this reason **by judgement**; B3g measures the shading and it
> is larger than the judgement was.
>
> **Up, and why the mean stops at 0.370 rather than going to 0.349 or 0.314.** B3c's in-ETC CFR of
> **50.0%** among all-confirmed Isiro patients is itself a complete-ascertainment figure at the
> top of the range. B3f measures that **diagnostic delay raises outbreak-level CFR by ≈3.8
> percentage points per day** (β = 0.142, p = 0.025) — and DRC 2026 is vastly larger, more
> delayed and more insecure than Uganda 2007 (S2: a four-week detection gap before the outbreak
> was even recognised; S4: RT-PCR capacity of ~40 tests/day in early June). B3g's own figure falls
> from 31.4% to 25.1% *after* intervention, and DRC 2026 has had ETCs running for months, which
> cuts down again — the two adjustments partially offset. Finally, a per-case probability is
> properly estimated by **case-weighting**, which keeps the centre nearer the pool than the
> outbreak-level meta-analytic pools (B3d 0.328, B3e 0.34, B3f 0.248).
>
> sd widened 0.074 → **0.078** because the supported range widened at both ends: B3g's CrI floor
> of 0.218 and B3f's 0.248 below, B3c's in-ETC 0.50 above, all inside CEPI's verified 0.30–0.50
> band for the centre.

**Arithmetic.** With ρ the reporting rate, `p_obs = (ρ_d/ρ_c) · p_true`, so (M2 generalised)

> **ρ_c = ρ_d × p_bench / p_obs = ρ_d × 0.370 / 0.4986 = 0.7421 · ρ_d.**

The **34.8% CFR excess** over benchmark (0.4986 / 0.370 = **1.3476**, up from 1.287 last week
purely because the benchmark moved) is the arithmetic signature of missing **milder** cases: a
missed mild case removes a survivor from the denominator only.

→ **D1 ρ_c (Monte-Carlo median of the ratio) = 0.529, 50% [0.437, 0.632], 90% [0.324, 0.802].**

### 4.2 D1b — the same identity per 4-week window (→ **cases**)

Applying one cumulative cCFR to a 19-week ledger assumes constant ascertainment; B6 measured the
opposite. Method M4, recombined as a true-case-weighted harmonic mean:

| window | ΔC | ΔD | raw ΔD/ΔC | **p_obs,w** | ρ_c,w/ρ_d at p_bench 0.370 |
|---|---|---|---|---|---|
| 2026-06-07 … 07-04 | 1046 | 415 | 0.397 | **0.4102** | 0.902 |
| 2026-07-05 … 08-01 | 2187 | 1151 | 0.526 | **0.5720** | 0.647 |
| 2026-08-02 … 08-29 | 2293 | 1254 | 0.547 | **0.5433** | 0.681 |
| 2026-08-30 … 09-26 | 2026 | 990 | 0.489 | **0.4742** | 0.780 |

Recombined: **7552 / (1046/0.902 + 2187/0.6469 + 2293/0.6810 + 2026/0.7803) = 7552 / 10 504 =
0.7190**, against the cumulative form's 0.370/0.4986 = **0.7421** — a **3.1% downward** correction
(3.5% last run). **A new feature this run:** with p_bench at 0.370 the first window no longer
clips at 1.0 (its p_obs,w of 0.4102 now exceeds p_bench), so the harmonic penalty is no longer
partly cancelled by a clip, and the route is a genuine — if still small — lever rather than a
formality. The profile reads: the CFR excess peaked in July and has eased monotonically across the
last two windows (0.5720 → 0.5433 → 0.4742).

Caveat retained: window edges move with the anchor, so individual `p_obs,w` values are not
comparable week to week; the *profile* is.

→ **D1b ρ_c = 0.513, 50% [0.424, 0.612], 90% [0.314, 0.774].** D1 and D1b share the same
delay/model shock draw-by-draw, so they are coherent rather than two independent guesses.

### 4.3 D2 — community deaths, unsafe burials, the confirmed-only ledger (→ **deaths**)

ρ_d is built as **(confirmed ÷ known) × (known ÷ true)** — Gibbons' two-level pyramid (M5), where
*known/true* is **under-ascertainment** (a death that never reaches any part of the system) and
*confirmed/known* is **underreporting** (a death the system knows of but never swabs, so it never
enters the confirmed column). `underreporting_factor` in the CSV *is* Gibbons' MF.

**Both legs move DOWN this week.** This is the largest substantive revision of the run and it
rests on **S1**, which measures for this outbreak the things every previous run had to borrow.

* **confirmed/known — Beta(0.852, sd 0.070)**, from Beta(0.878, 0.066).

  *Route B (new, outbreak-specific).* Deaths inside an ETU are confirmed by construction. Let
  q = P(a **known** out-of-ETU death is ever confirmed) and a = the ETU share of **known** deaths.
  S1's "59% of confirmed Ebola deaths are occurring outside an ETU" is a statement about the
  composition of the *confirmed* column, so
  `(1−a)q / (a + (1−a)q) = 0.59` ⟹ `a = 0.41q / (0.59 + 0.41q)`, and
  `confirmed/known = a + (1−a)q`:

  | q | a | confirmed/known |
  |---|---|---|
  | 0.65 | 0.311 | 0.759 |
  | 0.72 (S1's measured alert-testing rate, applied unshaded) | 0.334 | 0.813 |
  | **0.77 (applied)** | **0.349** | **0.850** |
  | 0.85 | 0.371 | 0.906 |
  | 0.90 | 0.385 | 0.939 |

  **q = 0.77** is S1's measured "Laboratory testing was performed for **72%** of validated alerts
  (target = >90%)", shaded **up** by 0.05 for three reasons: the target here is *ever* confirmed
  and an alert untested on the day may be tested later; fatal alerts are prioritised for
  post-mortem swabbing where an SDB team exists; and the indicator is as of 2026-08-21 while the
  death-confirmation load has since fallen 33% (43.3 → 28.9/day), easing the binding constraint.
  Shaded **down** from anything higher by S1's "Fewer than one half (49%) of affected health zones
  had at least one SDB team (target = 100%)" and by B13's insecurity odds ratio of 1.73 for burial
  failure.

  *Route A (the previous runs' mature-response analogue) = 0.878*, from B4's strict ≥0.931 bound
  and B13's 93.6% swab completion, already shaded hard.

  *Published value:* **0.75 × 0.850 + 0.25 × 0.878 = 0.857 → 0.852**, rounded down within the
  blend's noise. Route B carries three quarters of the weight because it is measured on **this**
  outbreak, over the window in which two thirds of the cumulative burden accrued
  (5458/8067 = 68% of anchor cases had occurred by the indicators' as-of date), whereas Route A is
  an analogue from a response that had SDB teams everywhere. sd widened 0.066 → 0.070 because the
  two routes disagree by 0.028 and q is itself a judgement spanning 0.759–0.906.

* **known/true — Beta(0.848, sd 0.078)**, from Beta(0.862, 0.075).

  Deaths that never generate any alert at all. *Down:* S2's "a large number of community deaths
  has been reported potentially associated with unsafe burial practices" and conflict that
  "restricts the movement of surveillance teams"; S3's insecurity/displacement impeding
  "surveillance, case investigation and contact tracing" and "restricted access to healthcare in
  mining communities, informal settlements and sites for internally displaced persons"; S1's 49%
  SDB coverage (a burial team is often the route by which a community death becomes *known*, not
  merely swabbed) and "10.6 contacts … per confirmed case (target = ≥20) … suggesting underreporting
  and underascertainment"; B10's two-thirds-outside-ETC benchmark; B3c's finding that community
  BDBV deaths escaping testing carry a 93.8% CFR, i.e. they are real deaths.
  *Limiting the move:* 59% of **confirmed** deaths occur outside an ETU, which proves community
  deaths reach and pass through the system at scale rather than vanishing; and the in-repo alert
  pipeline is large (isolation census 839–938/day; 3.37 pending investigations per confirmed case
  at 2026-08-04). There is still **no in-repo measurement** of this quantity, so the sd stays
  deliberately wide and is widened again to 0.078.

* Product mean 0.852 × 0.848 = **0.7225**, plus a logit-scale structural shock **held at 0.100**
  (two legs are now pinned to measurement rather than analogy, which narrows; the unexplained
  09-23/25 census anomaly and the single-source, as-of-08-21 nature of S1 widen; net zero).

→ **ρ_d = 0.729, 50% [0.663, 0.789], 90% [0.560, 0.861]** (was 0.765, 90% 0.597–0.888).

### 4.4 D3 — funnel pressure, testing backlog, contact-tracing gaps, access (widens both)

*The funnel ratio rose again, but the mechanism changed.* Census ÷ 7-day confirmation rate:

| date | isolation census | 7-day confirmation rate | census in days of confirmations |
|---|---|---|---|
| 2026-08-28 | 896 | 69.6/d | 12.88 d |
| 2026-09-16 (prior anchor) | 905 | 76.1/d | 11.89 d |
| 2026-09-19 | 886 | 67.4/d | 13.14 d |
| 2026-09-21 (mirror) | 839 | 61.1/d | 13.72 d |
| **2026-09-22 (last trustworthy)** | **885** | **59.4/d** | **14.89 d** ← series high |
| *2026-09-23 / 24 / 25* | *453 / 446 / 474* | *59.3 / 57.9 / 53.6* | *7.64 / 7.71 / 8.85 d* |

The ratio reached a series high of **14.89 d**, above the 08-28 peak — but where last week both
channels moved adversely (census up 8%, confirmations down 9%), this week the census is **flat to
falling** (905 → 886 → 839 → 885) while confirmations fell 22%. A census shrinking alongside
throughput is the signature of a **shrinking epidemic**, not of a jammed pipeline; last week's
reading ("suspects are accumulating faster than they are being confirmed") does not survive the
decomposition. The three italicised rows would say the funnel has *un*congested to its least
congested state ever, but they come from the scrapes whose recovered values were garbage (§1.2c)
and are not relied on. Both readings are carried in the widened shocks.

*Contact tracing — measured for the first time.* S1: **10.6 contacts identified per confirmed
case** against a target of ≥20; and **only 15%–20% of confirmed new cases had previously been
identified as known contacts**, against a target of >90%. S3: **85.3%** of identified contacts
monitored in the previous 24 hours (21 359 / 24 719). S7 says Ituri follow-up is "only 21%" —
irreconcilable with S3 without both denominators, so recorded as a conflict and used only to widen.
Read together with B8b (contact tracing in a *better*-resourced DRC outbreak found 99% of
case-patients with any contacts but only **48%** of those whose contacts became infected), the
active-surveillance arm in this outbreak is catching a small minority of cases prospectively, and
detection is overwhelmingly presentation-driven. This is the single most adverse piece of new
case-side evidence and it is carried explicitly in D5's leg A.

*Suspected cases never tested — also measured for the first time.* S1: **laboratory testing was
performed for 72% of validated alerts** (target >90%), and **83% of alerts were investigated
within 24 hours** (target >90%). S4 gives the upstream reason for the early phase: RT-PCR capacity
"as small as 40 testing per day by early June 2026", and this being "the first ebolavirus outbreak
in which suspected cases continued to substantially dominate all diagnosed cases for the first
month". This is carried in D5's leg B and in ρ_d's Route B.

*Access and care-seeking.* S2 and S3 supply the qualitative channel: a four-week detection gap
before the outbreak was recognised; conflict restricting surveillance-team movement; "highly
mobile populations, increasing the risk of high-risk contacts being lost to follow up or never
identified"; 273 403 displaced persons in Ituri; and restricted healthcare access in mining
communities, informal settlements and IDP sites "undermin[ing] early case detection". The in-repo
mobility README independently documents 4 357 mean daily cross-border passengers from seven
affected health zones and a 44 × 44 IOM DTM displacement matrix — the conditions under which a
case presents somewhere other than where it would be counted, or not at all. Neither enters the
arithmetic.

*Still unresolvable.* No capture–recapture, no transmission-chain estimator (M3) and no
sub-national breakdown is possible: the repository holds aggregate national series only, with no
line list, no second overlapping list and no infector attribution. S5 confirms that **nobody** has
zone-specific ascertainment data for this outbreak — "we have no zone-specific ascertainment data
with which to test this directly" — so between-district heterogeneity remains the largest thing
that cannot be resolved by anyone. A national ρ_c of 0.57 is equally consistent with a uniform
0.57 and with 0.78/0.38 across served and insecure zones. The whole left-hand side of the funnel
is dark: suspected-under-investigation and cumulative-suspected-cases for **56 days**,
suspected deaths for **80 days**.

### 4.5 The M7 test — is the observed decline real, or is ascertainment collapsing?

This matters directly: if confirmed cases are falling because *testing and reporting* are falling,
then ascertainment is deteriorating and ρ_c should be cut, not credited. Nyenswah et al. (M7)
answered the same question in Montserrado 2014 by requiring the decline to appear in **multiple
independent streams**. The repository supports a partial version:

| stream | two weeks before the anchor | at/near the anchor | change |
|---|---|---|---|
| confirmed cases / day | 85.1 | **56.4** | **−33.7%** |
| confirmed deaths / day | 42.9 | **28.9** | **−32.7%** |
| recoveries / day (a *lagging* stream) | 22.8 | **25.0** (to 09-22) | **+9.6%** |
| suspect-isolation census | 905 (09-13) | 885 (09-22) | −2.2% |

Reading: cases and deaths fall together and by almost the same proportion; the lagging stream
(recoveries) is still **rising**, which is what a genuine recent turn looks like and is *not* what
a reporting collapse looks like — a reporting collapse would drag every stream down at once, and
would show up as a *rising* suspect census (untested suspects piling up), which is not observed.
The 7-day case rate of 56.4/day is the lowest since 2026-07-17. **Conclusion: the decline is
mostly real, not an ascertainment artefact.** It cannot be proved so from a national aggregate —
a simultaneous, proportionate fall in *both* case and death confirmation would mimic it — which is
why the finding supports holding D4 rather than raising it, and why the residual ambiguity is
carried in the widened case shock.

### 4.6 D4 — external analogue prior on the EVD case reporting rate (→ **cases**)

**HELD at Beta(0.608, sd 0.133)** for a fifth run — this time because two genuinely large,
genuinely opposite arguments arrived together.

Anchors: Gignoux capture–recapture **0.26** (0.34 on the union of lists); CDC/Meltzer **0.40**;
B6's districts 0.27–0.68 in Oct 2014 rising to ≥0.83 by Mar 2015; Scarpino 0.83; B12's DRC-specific
**0.68–0.96**; B9's 6% unrecognised symptomatic EVD as a floor-side reminder; and, **new**,
B3g's BDBV-specific **0.85 (95% CrI 0.68–0.97)** with a serosurvey cross-check implying **0.79**.

* **Up:** B3g is the first *species-matched* ascertainment estimate available to this task, and it
  sits at the top of the range. And the epidemic is declining for the first time (§4.5), so B6's
  maturation premise — declined by every previous run on the explicit ground that the epidemic was
  not declining — is finally at least partly met.
* **Down:** every measured surveillance indicator for *this* outbreak misses its target by a wide
  margin (S1: 10.6/≥20 contacts per case; 15–20%/>90% of cases previously known as contacts;
  83%/>90% alerts investigated in 24 h; 72%/>90% alerts tested), which is markedly weaker than the
  DRC 2018-19 response behind B12's 0.68–0.96. S4 states outright that "the actual incidence is
  substantially greater than reported count", and its R₀ pair — **3.26** from suspected +
  confirmed against **8.90** from confirmed only — is a direct demonstration that the confirmed
  series alone gives a badly distorted picture of this outbreak.
* B3g's 0.85 is also from a **130-case** outbreak in a country with strong surveillance and an
  effective intervention; DRC 2026 is ~60× larger in an insecure, displaced setting.

The outbreak-specific adverse evidence is **not** used to push D4 down, because that would destroy
what D4 is for — an *external* analogue, quasi-independent of this outbreak's own data. It is
carried instead by the new route D5.

→ **D4 ρ_c = 0.614, 50% [0.517, 0.705], 90% [0.379, 0.817].**

### 4.7 D5 (NEW) — this outbreak's own surveillance funnel (→ **cases**)

Three signals the previous runs listed as *unassessable from the permitted evidence* — suspected
cases never tested, contact-follow-up gaps, and alert investigation — are now measured (S1, S3).
They get their own Gibbons-style two-leg route rather than being absorbed into a shock:

* **leg B = P(ever confirmed | validated alert) ~ Beta(0.78, 0.07).** Anchored on S1's *"Laboratory
  testing was performed for 72% of validated alerts (target = >90%)"*, shaded **up** because the
  target here is *ever* reported (an alert untested on the day may be tested later, and fatal
  alerts attract post-mortem swabbing), shaded **down** because a test performed is not the same
  as a result entering the national confirmed column, and because only 83% of alerts are even
  investigated within 24 h.
* **leg A = P(a true symptomatic BDBV case ever becomes a validated alert / reaches care) ~
  Beta(0.78, 0.10).** The active arm is demonstrably weak (only 15–20% of confirmed cases were
  previously known contacts; 10.6 contacts listed per case), so detection is presentation-driven,
  and S2/S3 document insecurity, displacement and restricted healthcare access in mining
  communities, informal settlements and IDP sites as barriers to presenting at all. Bounded above
  because BDBV disease is severe enough that most symptomatic cases eventually seek care, because
  the in-repo alert pipeline is large, and because B9 found unrecognised symptomatic EVD equal to
  only 6% of an intensively followed contact cohort. The wider sd: this leg has no direct
  measurement anywhere.

→ **D5 ρ_c = 0.612, 50% [0.545, 0.676], 90% [0.445, 0.759].** That it lands within 0.002 of D4, by
an entirely different construction, is a useful coherence check: the external analogue prior and
this outbreak's own measured funnel agree.

---

## 5. Combination, cross-check and sensitivity

400 000 Monte-Carlo draws, seed 20260929
(`reasoning/code/underreporting_current_nowcast_2026-09-29.py`). ρ_d is D2 alone. The four case
routes are averaged on the **logit** scale with weights **0.30 (D1) / 0.20 (D1b) / 0.35 (D4) /
0.15 (D5)** — the CFR route's total drops 0.60 → **0.50**, split 60/40 between its cumulative and
window forms, because its level now depends on ρ_d, which moved materially, and because p_bench is
the single most influential assumption in the analysis; the analogue prior drops 0.40 → 0.35 to
make room for D5's 0.15 — plus a logit-normal structural shock (sd **widened 0.182 → 0.186**),
clipped at ≤ 0.97.

| Signal | median | 50% | 90% |
|---|---|---|---|
| p_obs cumulative (M1) | 0.498 | 0.464 – 0.533 | 0.415 – 0.582 |
| p_bench (BDBV, complete ascertainment) | 0.367 | 0.315 – 0.422 | 0.246 – 0.503 |
| confirmed/known (deaths) | 0.862 | 0.810 – 0.904 | 0.723 – 0.949 |
| known/true (deaths) | 0.860 | 0.802 – 0.907 | 0.702 – 0.954 |
| D1 CFR-ratio ρ_c | 0.529 | 0.437 – 0.632 | 0.324 – 0.802 |
| D1b window-decomposed ρ_c | 0.513 | 0.424 – 0.612 | 0.314 – 0.774 |
| D4 analogue ρ_c | 0.614 | 0.517 – 0.705 | 0.379 – 0.817 |
| D5 surveillance-funnel ρ_c | 0.612 | 0.545 – 0.676 | 0.445 – 0.759 |
| **Combined ρ_c (cases)** | **0.573** | **0.505 – 0.642** | **0.412 – 0.745** |
| **ρ_d (deaths)** | **0.729** | **0.663 – 0.789** | **0.560 – 0.861** |

**Why the case shock widened.** *Closed this week:* the two-week sub-crude incremental-CFR pattern
did not extend; the back-calculation is identified on 5 of 8 windows with a narrower θ range; κ̂'s
reversal reversed; the mirror advanced and revised nothing; and four previously unassessable
signals are now measured. *Opened, and larger:* the **non-circular cross-check gap widened from
0.019 to 0.092** — the largest in the run history. Inverting the CFR identity through the
*analogue* prior gives ρ_d = ρ_c^D4 · p_obs/p_bench = median **0.821**, against the D2 mechanistic
build of **0.729**. Two routes built from disjoint evidence now disagree about the **level** of
ascertainment by nearly a tenth, because a lower BDBV benchmark (raising the identity's required
ρ_d/ρ_c ratio to 1.3476) and outbreak-specific indicators (pulling ρ_d down) push them apart. That
is real structural disagreement and it belongs in the band, not in a footnote. Also opened: the
unexplained 09-23/25 census halving, and the residual possibility that part of the case decline is
itself a reporting artefact (§4.5 says mostly not, but cannot settle it).

**What the published pair implies about the benchmark.** The realised ratio is
ρ_d/ρ_c = 0.729/0.573 = **1.272**, so the published pair implies an *effective* complete-
ascertainment CFR of p_obs × ρ_c/ρ_d = 0.4986 × 0.786 = **0.392** — essentially the previous runs'
0.390, not this run's 0.370 prior mean. That is the honest summary of the combination: the CFR
route (weight 0.50) pulls towards the new lower benchmark, and the two analogue/funnel routes
(weight 0.50) pull back, and the output sits between them. A reader who believes B3g outright
should read the p_bench = 0.314 row of the sensitivity grid (ρ_c = **0.535**); one who rejects it
should read the 0.410 row (ρ_c = **0.605**).

**Implied corrected totals (context only — the CSV reports rates and factors, not counts).**
True cases ≈ **14 100** (90% 10 800 – 19 600) against 8067 reported, i.e. roughly **6 000
unascertained cases**; true deaths ≈ **5 350** (90% 4 530 – 6 970) against 3901 reported, i.e.
roughly **1 450 unascertained deaths**. Implied true crude CFR ≈ **0.380** against a reported crude
of 0.4836 — close to, and slightly above, the p_bench prior mean of 0.370, as the effective-
benchmark arithmetic above predicts.

**Sensitivity (all medians, from the generator's own grid):**

| Lever | Values → combined ρ_c |
|---|---|
| p_bench | 0.248 (B3f) → **0.485**; 0.286 (B3g-corrected Uganda arm) → 0.514; **0.314 (B3g adjusted) → 0.535**; 0.349 (B3g-corrected pool) → 0.560; **0.370 (applied) → 0.575**; 0.390 (previous runs) → **0.590**; 0.410 (uncorrected pool) → 0.605; 0.450 → 0.635; 0.500 → 0.674 |
| p_obs | 0.460 → 0.595; 0.4836 (crude) → 0.581; **0.4986 → 0.573**; 0.5170 (slow delays) → 0.564; 0.540 → 0.553 |
| D4 mean | 0.500 → 0.532; 0.550 → 0.551; **0.608 → 0.573**; 0.650 → 0.590; 0.700 → 0.612; 0.790 (B3g serosurvey) → **0.660**; 0.850 (B3g headline) → **0.707** |
| D5 leg B (P(confirmed \| validated alert)) | 0.72 (S1 unshaded) → **0.565**; **0.78 → 0.573**; 0.85 → 0.582; 0.90 → 0.590 |
| CFR-route total weight | 0.00 → 0.614; 0.25 → 0.596; **0.50 → 0.573**; 0.70 → 0.553 |
| confirmed/known → ρ_d | 0.813 (Route B at q = 0.72) → **0.694**; **0.852 → 0.729**; 0.878 (previous run) → **0.752**; 0.930 → 0.800 |
| known/true → ρ_d | 0.800 → 0.686; **0.848 → 0.729**; 0.862 (previous run) → 0.742; 0.910 → 0.786 |
| **anchor choice** | 2026-09-26, task rule (p_obs 0.4986) → **0.573**; 2026-09-21 mirror frontier (p_obs 0.4999) → **0.572** |

---

## 6. Why cases and deaths differ

* **Deaths are better ascertained than cases** (0.729 vs 0.573; factor 1.37 vs 1.75). A death is a
  salient, alert-generating, burial-team-visible event actively sought by post-mortem swabbing;
  a mild or atypical case that recovers at home never enters the system (B9). In Gibbons' (M5)
  terms the two metrics fail at different levels of the pyramid: **cases** are lost mainly to
  **under-ascertainment** (people who never present — mild illness, distrust, insecurity, mobility,
  IDP sites and mining camps per S3), **deaths** mainly to **underreporting** (the system knows of
  the death but never swabs it — 49% SDB coverage, 72% alert testing, and a confirmed-only ledger
  which by DRC's own probable-case criterion, B5, excludes unswabbed community deaths).
* **The gap is measured, not assumed.** The D1 identity forces ρ_d/ρ_c = p_obs/p_bench =
  0.4986/0.370 = **1.348** from this outbreak's own ledger; the realised median ratio in the CSV is
  **1.272**, slightly smaller because the combination blends the CFR routes (0.50) with the
  analogue and funnel routes (0.50) and a median of ratios is not a ratio of medians.
* **The case interval is much wider** (90% width 0.333 vs 0.301, and far wider on the factor scale:
  1.34–2.43 against 1.16–1.79), because the case estimate carries p_bench and delay-pmf uncertainty
  on top of everything the death estimate carries — and, this week, the 0.092 cross-check gap.
* **Both metrics moved in the same direction this week** (worse), because the new evidence is
  common to both: a lower BDBV benchmark hurts cases, and the SDB/testing gaps hurt deaths, and the
  identity ties the two together.

---

## 7. What changed versus the 2026-09-22 run

| Quantity | 2026-09-22 | 2026-09-29 | Why |
|---|---|---|---|
| Scope / schema | 12 rows, DRC + Uganda, 5 quantile columns | **6 rows, DRC only, full deciles lo90…hi90** | Task scope and schema change |
| anchor_date | 2026-09-16 (last mirror-carried date) | **2026-09-26** (last date reporting cases or deaths) | This run's explicit rule; costs 0.001 on ρ_c (§2) |
| anchor values | 7475 / 3605 | **8067 / 3901** | Ledger |
| p_obs | 0.5020 (logit sd 0.210) | **0.4986 (sd narrowed to 0.205)** | Expanding-window cCFR down a 5th reading; but back-calculation identified on 5 of 8 windows, θ range narrowed, κ̂ reversal reversed, resolved share resumed rising |
| **p_bench** | 0.390 (sd 0.074) | **0.370 (sd 0.078)** | **B3g** — the first ascertainment-*adjusted* BDBV CFR (0.314, 95% CrI 0.218–0.428) and a measured 15% under-ascertainment implying the two primary arms pool at 0.349 rather than 0.410. Offset upward by B3c's in-ETC 0.50 and B3f's +3.8 pp/day delay coefficient |
| **confirmed/known** | 0.878 (sd 0.066) | **0.852 (sd 0.070)** | **S1**: 49% SDB coverage, 72% alert testing, 59% of confirmed deaths out-of-ETU → a new outbreak-specific derivation giving 0.850 at q = 0.77, blended 0.75/0.25 with the mature-response analogue |
| **known/true** | 0.862 (sd 0.075) | **0.848 (sd 0.078)** | S2/S3 on community deaths, unsafe burials, insecurity, displacement and healthcare access; S1's contact-net density at half target. Limited by the fact that out-of-ETU deaths demonstrably do get confirmed at scale |
| **ρ_d** | 0.765, 90% 0.597–0.888, factor 1.31 | **0.729, 90% 0.560–0.861, factor 1.37** | Both legs down on outbreak-specific measurement; shock held at 0.100 |
| D4 | 0.608 (sd 0.133) | **held 0.608 (sd 0.133)** | Up: B3g's species-matched 0.85 (0.68–0.97) and a genuinely declining epidemic meeting B6's maturation premise for the first time. Down: every S1 indicator missing its target, and S4's R₀ 3.26-vs-8.90 demonstration. Cancel |
| **New signal D5** | — | **0.612, weight 0.15** | Three signals previous runs called unassessable are now measured (S1, S3); they get their own route rather than a shock |
| Route weights | 0.36 / 0.24 / 0.40 | **0.30 / 0.20 / 0.35 / 0.15** | CFR total 0.60 → 0.50; D5 added at 0.15 |
| Case shock | 0.182 | **0.186 (widened)** | Four things closed, but the non-circular cross-check gap widened 0.019 → **0.092**, the largest ever, plus the census anomaly and the decline-artefact residual |
| **ρ_c** | 0.598, 90% 0.418–0.793, factor 1.67 | **0.573, 90% 0.412–0.745, factor 1.75** | Lower p_bench and lower ρ_d both push D1/D1b down; D4 held and D5 (0.612) push back |
| New methods / sources | M6, B3f | **M7** (Nyenswah decline test), **B3g** (de Padua BDBV CFR + ascertainment), **S1–S7** (this outbreak's surveillance indicators and qualitative context) | §1.4–§1.6 |

**Direction of travel.** Unlike the last two runs, where the point estimates barely moved and only
the uncertainty learned anything, **this week the point estimates moved and the case band widened
as well**. Both medians fell — cases 0.598 → 0.573 (factor 1.67 → **1.75**), deaths 0.765 → 0.729
(factor 1.31 → **1.37**) — because for the first time the analysis has outbreak-specific
measurements of surveillance performance, and they are uniformly worse than the mature-response
analogues that had been standing in for them, and because the only BDBV CFR benchmark that is
itself corrected for under-ascertainment is lower than the uncorrected pool the benchmark had
rested on. The case interval is *narrower* at the top (0.793 → 0.745) and essentially unchanged at
the bottom, which is what happens when evidence rules out the optimistic tail without ruling in
the pessimistic one.

---

## 8. Main uncertainties

1. **p_bench remains the single most influential assumption**, and its supported range is now
   wider and more two-sided than ever: 0.248 (B3f) to 0.50 (B3c in-ETC), moving ρ_c from **0.485**
   to **0.674**. The new evidence (B3g) is the best available — species-matched and explicitly
   ascertainment-adjusted — but it is one paper, on one 130-case outbreak, with a pre/post-
   intervention split (0.314 vs 0.251) whose relevance to a months-long ETC-equipped response is
   itself a judgement, and it is contradicted by Isiro's 0.548 crude / 0.50 in-ETC.
2. **The CFR route and the analogue/funnel routes now disagree about the level by 0.092** (the
   D4-implied ρ_d of 0.821 against D2's 0.729). The published pair implies an effective benchmark
   of 0.392, i.e. the combination is *not* fully honouring this run's lower p_bench. This is the
   dominant structural uncertainty and the main reason the case shock was widened rather than
   narrowed.
3. **S1's indicators are single-source and as of 2026-08-21.** They are the load-bearing new
   evidence for both ρ_d legs and for D5's leg B. They cover the period in which 68% of the
   cumulative burden accrued, which is the right window for a cumulative target — but if SDB
   coverage or alert testing has improved substantially since (the death load has fallen 33%,
   which suggests some easing), both ρ_d legs are too low. Sensitivity: confirmed/known 0.878 →
   ρ_d **0.752**; 0.930 → **0.800**.
4. **q, the probability that a known out-of-ETU death is ever confirmed, is a judgement.** Taking
   S1's 72% unshaded gives confirmed/known = 0.813 and ρ_d = **0.694**; the applied 0.77 gives
   0.850 and ρ_d = 0.729; 0.85 would give 0.906. The shading up from the measured 72% rests on the
   *ever*-reported target and on the prioritisation of fatal alerts, neither of which is measured.
5. **Whether the case decline is partly a reporting artefact.** §4.5 finds it is mostly real —
   cases and deaths fall proportionately while the lagging recovery stream still rises and the
   suspect census is not piling up — but a simultaneous, proportionate fall in both case *and*
   death confirmation would be indistinguishable from it in a national aggregate. If that is what
   is happening, both medians are too high.
6. **The 2026-09-23/24/25 isolation-census values (453/446/474) are unverified.** They come from
   scrapes whose recovered values on the same rows were rejected as garbage. Believing them turns a
   series-high funnel ratio (14.89 d) into a series low (7.6 d) — opposite conclusions about
   pipeline congestion from the same three rows.
7. **known/true for deaths has no measurement anywhere**, in this outbreak or in the repository.
   It rests on B10's two-thirds-outside-ETC benchmark, S1's 49% SDB coverage, S2/S3's qualitative
   access and insecurity statements, and a deliberately wide Beta(0.848, 0.078). Sensitivity:
   0.80 → ρ_d **0.686**; 0.91 → **0.786**.
8. **S7 conflicts with S3 on contact follow-up** (21% in Ituri vs 85.3% monitored nationally in
   24 h). The conflict was used to widen, not to move; but if the Ituri figure is the right one for
   the province holding most of the burden, D5's leg A is too generous.
9. **Between-district heterogeneity is unresolvable by anyone.** S5 states it explicitly for this
   outbreak. A national ρ_c of 0.573 is equally consistent with a uniform 0.573 and with
   0.78/0.38 across served and insecure zones.
10. **Delay pmfs are Zaire-ebolavirus, West-Africa 2014 parameters (B1)** applied to a report-date
    series for a different species in a different health system. This week's free-delay
    back-calculation, better identified than ever, prefers a delay *mean of about one day*, which
    would put p_obs at the crude 0.4836 (→ ρ_c **0.581**). The B1-based 0.4986 is retained as the
    centre because a one-day case→death reporting delay is implausible clinically and more likely
    reflects cases and deaths being published from the same SitRep row.
11. **Backfill and permanent undercount remain entangled.** The congested funnel and the
    2026-07-22 harmonisation batch (+369 cases / +236 deaths, batch CFR 0.640) both show cases and
    deaths in transit. The medians are conservative if part of that congestion resolves into
    confirmations this nowcast has already counted as "true but unreported", and optimistic if it
    never resolves. Quantifying the transit portion is the *late-reporting* task, not this one.
12. **"True cases" means symptomatic BDBV disease meeting the case definition.** Asymptomatic and
    paucisymptomatic infection is deliberately excluded; including it would push the case reporting
    rate lower.
13. **Source-verification instability recurred.** B3a's suspected/confirmed/probable/negative
    breakdown remains internally inconsistent by one across fetches; the Lancet ID page returned
    HTTP 403; the first fetch of S1 conflated it with a separate editorial's framing and had to be
    re-fetched with a verbatim-quote prompt before its numbers were trusted. Any single quoted
    benchmark digit should be treated as provisional.
14. **No capture–recapture or transmission-chain estimator is possible** on the 2026 data (§4.4).
    B8b, B12 and M3 enter as external priors, never as estimators applied to this outbreak.

---

## 9. Self-check

`reasoning/code/underreporting_current_selfcheck_2026-09-29.py` — **361 / 361 checks pass**
(exit 0). Specifically confirmed:

* **Header matches exactly**
  `forecast_date,anchor_date,country,metric,quantity,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90`
  — 24 columns, **no `horizon` and no `days_from_anchor`**.
* **Exactly 6 data rows**; `country` = `DRC` on every row; the six metric × quantity combinations
  each appear exactly once.
* **`reporting_rate` ∈ (0,1] on every row and every column** (min 0.412, max 0.861);
  **`underreporting_rate` ∈ [0,1)** (min 0.139, max 0.588);
  **`underreporting_factor` ≥ 1** (min 1.16, max 2.43).
* **Per metric the three quantities are the same distribution under the monotone transforms, for
  the median and every bound.** Checked column by column with the bounds swapped:
  `underreporting_rate[loX] = 1 − reporting_rate[hiX]` and
  `underreporting_factor[hiX] = 1 / reporting_rate[loX]`, within rounding. This holds exactly
  because rounding is applied **once**, to `reporting_rate`, and the other two rows are derived
  from those rounded values.
* **Ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90`** on all six rows.
* **Precision**: rates to 3 decimals, factor to 2 decimals, on every cell.
* **Anchor provenance**: `anchor_date` = 2026-09-26 is re-derived independently from
  `data/processed/DRC_numerical_data_daily.csv` as the last date on or before the cutoff reporting
  cases or deaths, and the anchor values 8067 / 3901 are re-read from that file.
* **Case/death asymmetry is in the stated direction and justified** (§6): the case reporting-rate
  median is below the death one, the case factor exceeds the death factor, and the case 90%
  interval is wider.
* **Every CSV value is traceable**: the two scripts in §1.7 reproduce the file end to end from
  `data/processed/` plus the named parameter constants, each of which is documented in its
  PARAMETERS block and in §4 above.
* **Every current-outbreak case and death figure traces to an in-repo file**; every web input is
  cited in §1.4–§1.6 with a URL and its 2026-09-29 fetch date, and no web source supplied a case or
  death count.

**Headline.** DRC, anchored 2026-09-26 at **8067 confirmed cases / 3901 confirmed deaths**:
case reporting rate **0.573** (90% 0.412–0.745), underreporting factor **1.75** (90% 1.34–2.43);
death reporting rate **0.729** (90% 0.560–0.861), underreporting factor **1.37** (90% 1.16–1.79).
