# Underreporting (ascertainment) nowcast — 2026 Bundibugyo Ebola outbreak, DR Congo

**forecast_date 2026-12-22 · information cutoff 2026-12-22T00:58Z · country DRC · anchor_date 2026-12-18**

**Output:** `forecasts/underreporting/2026-12-22_full.csv` — 6 rows (2 metrics × 3 quantities), no
horizon columns. This is a **present-state nowcast** of the share of true cases/deaths that is
**never** reported as confirmed. It is *not* a four-week forecast of counts, and it is *not* the
reporting-delay (backfill) object, which is the separate late-reporting task: reports still in
transit count as **reported** here.

| metric | quantity | median | 50% | 90% |
|---|---|---|---|---|
| cases | reporting_rate | **0.542** | 0.483 – 0.605 | 0.401 – 0.703 |
| cases | underreporting_rate | **0.458** | 0.395 – 0.517 | 0.297 – 0.599 |
| cases | underreporting_factor | **1.85×** | 1.65 – 2.07 | 1.42 – 2.49 |
| deaths | reporting_rate | **0.713** | 0.643 – 0.776 | 0.535 – 0.853 |
| deaths | underreporting_rate | **0.287** | 0.224 – 0.357 | 0.147 – 0.465 |
| deaths | underreporting_factor | **1.40×** | 1.29 – 1.56 | 1.17 – 1.87 |

Implied for context (not published as counts): true symptomatic cases to 2026-12-18
≈ **25 013** (90% 19 300 – 33 809), i.e. ~11 447 never reported; true deaths ≈ **9 540**
(90% 7 970 – 12 711), i.e. ~2 740 never reported; implied true crude CFR **0.381** against the
reported **0.50125**.

**The headline of this run is that last run's key discriminator reversed, from its own source.**
WHO AFRO Weekly External Situation Report 30 (data as of 2026-12-06, published 2026-12-16, retrieved
2026-12-22) measures the share of confirmed *cases* first identified at death at **41% in week 49**,
against 33% (wk 48) and 35% (wk 47), and states verbatim that this is "the highest share since the
start of the outbreak … more than two confirmed cases in five were identified only after death
during the week, **a deterioration of case detection** that is independent of the quality of care
in treatment centres". Last run that share read 32 / 35 / 33 and its **stability** was the stated
reason the case shock was cut and 0.01 of weight was moved to D1. Both of those moves are reversed
here. The same report shows the **death-side pipeline deteriorating**: safe-and-dignified-burial
completion fell to **1017/1204 (84.5%)** after a *restated* 1260/1316 (95.7%) in week 48; Ituri's
death-alert → safe-burial conversion fell from 92% to **70%**; and **post-mortem sampling failures
are measured for the first time** (16 of 63 bodies swabbed in Ituri on 6 December). Separately, WHO
**DON636** and **ECDC** both put contacts seen at **74.4%** as of 2026-12-15, with denominators, the
lowest non-outlier reading of that series. Against all of this, the ledger itself is in the best
shape it has ever been — AFRO30, DON636 and ECDC each match a ledger row on **all four columns**, on
three different dates — and **X1 published an eleventh vintage**, so D6's weight is restored.

**Net: the case reporting rate falls 0.548 → 0.542 and the death reporting rate falls 0.725 →
0.713. The attribution is almost entirely judgement, not data: the new ledger days move ρ_c by
−0.0005 and ρ_d by +0.0000; the parameter changes move them by −0.0054 and −0.0122.**

---

## 1. Sources

### 1.1 In-repository — the only source of current-outbreak case and death figures

| File | Used for |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | The DRC daily series. **Every case and death figure in this document is read from it.** 211 DRC rows, 2026-05-14 → **2026-12-19** |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance: the per-indicator GitHub-mirror frontier, `insp_fallback`, `insp_gap_fallbacks`, `github_parser_conflicts`, `parser_preferred_dates` |
| `data/processed/outdated_INSP_reports.csv` | The superseded-SitRep ledger (unchanged this run) |
| `scripts/underreporting_cfr_deconv_2026-09-15.py` | The **vetted** delay-adjusted-CFR estimator and loader, imported **unmodified** (read only); only its three date constants are overridden |
| `forecasts/underreporting/2026-12-15_full.csv`, `reasoning/2026-12-15_underreporting-full.md` | The prior round, used as a prior and scored in §3 and §6. **No `prior_forecasts/` mount exists this round**; the in-repo prior round serves that role |
| `data/processed/uganda/` | Checked; Uganda's outbreak was declared over on 2026-07-28 and contributes nothing to a DRC-only ascertainment nowcast. Recorded as a non-use |

### 1.2 Data-quality findings this run

**(a) A sixth consecutive zero-day frontier gap on the confirmed columns.** The confirmed-case and
confirmed-death columns both run to **2026-12-18** (C 13 566 / D 6 800), so the anchor row is
**mirror-carried** and the frontier gap is **0 days** for a sixth week. Recovered and isolation run
one day further, to 2026-12-19 (R 3 849 / I 909).

**(b) The 2026-12-19 fallback offered the confirmed columns as INCREMENTS, and the pipeline
correctly refused them.** The standing `insp_fallback` is now **2026-12-19, SitRep n.219**
(`https://insp.cd/sitrep-n219-mve-bdbv-19-12-2026/`) and — unlike the last five weeks — it is **not
empty**. It carries `national_cumulative_confirmed_cases = 71` and
`national_cumulative_confirmed_deaths = 43`, which are three orders of magnitude below the
2026-12-18 cumulative levels: they are **daily increments mislabelled as cumulative totals**. The
pipeline left both confirmed columns blank for 2026-12-19, which is why **the anchor is 2026-12-18
and not 2026-12-19**. Its `recovered = 3849` and `isolation = 909` *are* level-plausible and *did*
enter the series — the first scrape values to enter in six weeks, and they touch neither confirmed
column. (Had 71/43 been accepted as cumulative, the series would have broken monotonicity; had they
been *added* to the cumulative totals they would imply C 13 637 / D 6 843 at 2026-12-19. Neither is
done: that is a late-reporting question, not an underreporting one.)

**(c) SIX new mirror-vs-scrape conflicts, and the increment test WEAKENED to 10/12.**
`github_parser_conflicts` gains entries for **2026-12-13 … 2026-12-18** (SitRep n.213 … n.218), each
rejecting a parser value on the confirmed-case and confirmed-death columns. Ten of the twelve
rejected values equal the ledger's **own daily increment** exactly — but two do not:

| date | rejected cases | ledger ΔC | rejected deaths | ledger ΔD |
|---|---|---|---|---|
| **2026-12-13** | **67** | **68** ✗ | **36** | **37** ✗ |
| 2026-12-14 | 68 | **68** ✓ | 43 | **43** ✓ |
| 2026-12-15 | 46 | **46** ✓ | 32 | **32** ✓ |
| 2026-12-16 | 53 | **53** ✓ | 31 | **31** ✓ |
| 2026-12-17 | 48 | **48** ✓ | 26 | **26** ✓ |
| 2026-12-18 | 73 | **73** ✓ | 33 | **33** ✓ |

2026-12-13 is off by exactly one on **both** columns. In addition, 2026-12-15 carries a third
rejected value, `recovered = 1135`, which is neither that column's level (3 782) nor its increment
(22) — it is the **isolation census's** level for the same date, i.e. a **column misread**, not a
disagreement about any level. So: **10 of 12** against last run's 14 of 14, plus one misread.
Harmonisation-type **level** conflicts: **zero**, for a 49th day.

**(d) Tenth consecutive clean retrospective validation.** The 2026-12-15 run's anchor row
(2026-12-12) still reads **13 210 / 6 598 / 3 721 / 1 082 — identical in all four columns**. The
three cumulative columns have **zero backward steps** over the whole series.

**(e) The 314-death harmonisation episode has not repeated for 49 days.** The 2026-10-30 cell still
reads 5058; `github_parser_conflicts` still logs the +314 scrape value as `github_retained`.

**(f) The ledger's cumulative CFR edged up; its *recent* CFR fell for a third week.** Crude CFR
6800/13 566 = **0.50125** (0.4995 last run). 7-day incremental CFR **0.5515** — down from 0.5885 and
0.6273; 14-day 0.5690; 21-day 0.5907; 28-day 0.5682. Cases/day **58.3** (64.6 last run); deaths/day
**32.1** (38.0).

**(g) The left-hand side of the funnel is still dark.** `national_cumulative_suspected_cases` (last
2026-08-05, **135 days**), `national_cumulative_suspected_deaths` (2026-07-11, **160 days**),
`national_suspected_cases_under_investigation` (2026-08-05, **135 days**). The "suspected cases
never tested" signal therefore **cannot be assessed directly from the ledger**.

### 1.3 What the ledger says about itself, at the anchor

| Indicator | Value (2026-12-18) | Prior run (anchor 2026-12-12) |
|---|---|---|
| anchor confirmed cases / deaths | **13 566 / 6 800** | 13 210 / 6 598 |
| crude CFR | 6800 / 13 566 = **0.50125** | 0.4995 |
| outcome-resolved share (D+R)/C | (6800 + 3815)/13 566 = **0.78247** | 0.7812 |
| deaths / resolved outcomes D/(D+R) | 6800 / 10 615 = **0.64060** | 0.6394 |
| suspect-isolation census | **1 036** (peak 1 143 three days earlier) | 1 082 |
| funnel ratio (census ÷ 7-day confirmation rate) | **17.77 d** | 16.76 d |
| 7-day rates | **58.3 cases/day, 32.1 deaths/day** | 64.6 / 38.0 |
| incremental CFR, last 7 / 14 / 21 / 28 d | **0.5515 / 0.5690 / 0.5907 / 0.5682** | 0.5885 / 0.6076 / 0.5673 / 0.5616 |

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
| B1 | WHO Ebola Response Team, *NEJM* 2014;371:1481–95, Table 2 | Delay pmfs: onset→hospitalisation 5.0 ± 4.7 d; hospitalisation→death **4.2 ± 6.4 d**; hospitalisation→discharge 11.8 ± 6.1 d |

### 1.5 Benchmark sources (web — historical outbreaks and CFR/serosurvey benchmarks)

Unchanged. A targeted search on **2026-12-22** again found **no new BDBV CFR study, no serosurvey
and no capture–recapture analysis** for this outbreak, and **no WHO RRA v6**. Reproduced because
each is load-bearing somewhere below.

| # | Source | Verified content |
|---|---|---|
| B3g | de Padua B., Akhmetzhanov A.R., *Emerg Infect Dis* 2026;**32(10)** — <https://wwwnc.cdc.gov/eid/article/32/10/26-1175_article> | The only **ascertainment-adjusted** BDBV CFR: **31.4% (95% CrI 21.8–42.8)** pre-intervention, **25.1%** post; ~**15%** of cases under-ascertained; a serosurvey cross-check implying a reporting rate of **0.79** |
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
| **X27** | **WHO AFRO, *Ebola virus disease outbreak, DRC \| Kenya \| Nigeria — Weekly External Situation Report 30, data as of 6 December 2026*** (published 2026-12-16) — listing page <https://afro.who.int/countries/nigeria/publication/democratic-republic-congo-kenya-nigeria-weekly-external-situation-report-30-data-6-december-2026>, PDF <https://iris.who.int/server/api/core/bitstreams/6ce445c7-f259-4196-b0d8-503bd9677e04/content> (**retrieved and text-extracted 2026-12-22**) | ***NEW, PRIMARY, AND THE LARGEST SINGLE CHANGE THIS RUN.*** Verbatim: "During epidemiological week 49 (30 November – 6 December 2026), **474 confirmed cases and 302 confirmed deaths** were reported, compared with 480 cases and 250 deaths in week 48"; "The proportion of deaths occurring in the community was **64% (194 of 302)**, after 63% in week 48"; "Community deaths rose from 157 in week 48 to **194** in week 49 and deaths in treatment facilities from 93 to 108, so that the proportion of deaths occurring in the community edged up from **62.8% to 64.2%**"; "On 6 December, **36 of the 52 confirmed deaths (69%)** occurred in the community"; "Measured against all confirmed cases rather than against deaths, community deaths represented **41% of the cases reported in week 49 (33% in week 48 and 35% in week 47), the highest share since the start of the outbreak: more than two confirmed cases in five were identified only after death during the week, a deterioration of case detection that is independent of the quality of care in treatment centres**". Cumulative row as of 2026-12-06: "**12 840** confirmed cases, including **6384** confirmed deaths (crude CFR 49.7%)", "**3612** recoveries", "**970** active cases in isolation", bed occupancy 54.1%, **31 078** contacts under follow-up, **32** testing laboratories, 69 health zones affected / 43 with active transmission. Weekly confirmed deaths wk44–49: 239, 228, 239, 241, 250, **302** — "the highest weekly count since week 33". Surveillance: "a total of **35 410 alerts** were reported, averaging 5059 alerts per day, an increase of 22.2% … **All alerts were verified**. A total of **3438 alerts (9.7%)** were validated and investigated as suspected cases"; "**1475 of 3005** investigated suspected cases (**49.1%**) were isolated and transferred to a treatment centre within 24 hours, compared with 49.2% (1548 of 3149) in week 48 … which remains the main weakness of the alert-management cascade". Contacts: "Follow-up performance improved slightly, from 80.8% [sic, 79.1%] of contacts seen in week 48 to **80.6%** … with the number listed falling from 39 496 on 1 December to 28 319 on 5 December as **Ituri reduced its list from more than 16 000 to fewer than 10 000 contacts** … on 6 December, **23 316 of the 31 078** contacts … were seen (**75.0%**) … **Nord-Kivu remained the weakest province, with 74.7%** … for a contact workload now **twice that of Ituri** (18 728 and 9530) … Ituri reached 89.0%, Haut-Uélé 79.0% and Tshopo 87.5% … one in five contacts was not reached each day". Burials: "**Safe and dignified burial (SDB) completion fell during week 49, with 1017 of 1204 requests (84.5%) completed on the six days with data, compared with 1260 of 1316 (95.7%) in week 48**, while refusals fell from 83 to 40. Completion remained high in Ituri (**461 of 495; 93.1%**) … but fell in Nord-Kivu (**491 of 627; 78.3%, from 98.1%**) and remained low in Tshopo (33 of 48; 68.8%). On 6 December, SDB teams in Nord-Kivu performed **71 burials for 78 death alerts but 90 burials were postponed**; in Ituri, **54 of 77 death alerts (70%)** led to a safe burial and **63 bodies were swabbed, with 16 sampling failures (19%)**… The national pillar lists the **backlog of safe burials in Nord-Kivu and Ituri and the post-mortem sampling failures as its main challenges**". Laboratory: "**4 107 samples** of all types were tested and **713 (17.4%)** were positive … **13.8% (290/2 099)** among new samples from live patients … and **24.0% (209/870)** among post-mortem swabs"; "the national pillar lists the **backlog of samples in Ituri and turnaround times** as its main challenge". Composition: "Nord-Kivu … reported more cases than Ituri **for the third consecutive week (271 against 187)** and accounted for **60% of the deaths** reported over the last three epidemiological weeks"; Ituri 65.8% of cumulative cases. Constraints: "two aid drivers were killed in overnight attacks by armed groups"; "fresh clashes displaced a further **74 000** people in Nord-Kivu and **40 000** in Ituri"; "**31 WHO personnel had to be evacuated or repositioned from seven health zones of Ituri cut off by the fighting**"; the Cantine-Aloya attacks "killed 94 people and displaced 34 000, including five confirmed patients and more than 1000 high-risk contacts"; Avakubi / Iga-Barrière / Butuhe control points "remain closed or intermittently closed"; "refusals of swabbing, of body bags and of transfer to treatment centres were again reported"; the Director-General warned "that if the violence does not stop, containing the Bundibugyo virus will become nearly impossible". Caveat: "The analysis is based on available data from SitRep and there might be some inconsistencies due to retrospective updates" |
| **X28** | **WHO, Disease Outbreak News, *2026-DON636*, published 2026-12-18, data as of 2026-12-15** — <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON636> (fetched 2026-12-22) | **NEW — the first BDBV DON since DON632.** Cumulative **13 392** confirmed cases, **6 710** confirmed deaths (crude CFR 50.1%), **3 782** recoveries, **1 135** patients in isolation. Contacts: "**31 873** across four provinces, with **23 713** seen (**74.4%**)", below the 95% threshold. Cites "ongoing undetected transmission" and states that displacement from attacks on health care makes it harder to locate and follow up suspected cases and contacts. **No death-location split.** A DON item-URL probe at this cutoff found DON633–638 live; of these only **DON636** is BDBV/DRC (DON637 is yellow fever, DON638 is MERS in China); **DON639–650 return HTTP 404**, so DON636 is the newest BDBV DON |
| **X29** | **ECDC event page, update of 2026-12-17** — <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-17> (fetched 2026-12-22) | **NEW.** DRC **13 392 / 6 710 / 1 135 / 3 782**, "as of 16 December 2026" with data "up until 15 December"; "**74.4%** of identified case contacts were under follow-up in the affected provinces" — the fourteenth reading of this indicator and the lowest non-outlier one; **69 of 178** health zones, eight provinces; provincial split Ituri 8 647/4 137, Nord-Kivu 3 982/2 273, Haut-Uélé 613/254, Tshopo 121/38, Bas-Uélé 13/4, Nord-Ubangi 11/2, Sud-Kivu 3/1, Sud-Ubangi 2/1 (sums **exactly** to 13 392/6 710); "Data reported by DRC on confirmed cases and deaths are **under continuous review and harmonisation**"; "given gaps in epidemiological information and limited follow-up of contacts, **it is likely that the outbreak in DRC is larger than currently reported**" |
| X1 | **epiforecasts, "Estimating the current size of the 2026 DRC Bundibugyo virus outbreak"**, dev build — <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/summary>, <https://epiforecasts.io/BVDOutbreakSize/dev/estimates/national> (**both re-fetched 2026-12-22**) | **ELEVENTH VINTAGE — X1 DID UPDATE. Data cut-off 2026-12-12; pages built 2026-12-15, so the vintage lag falls 8 d → 6 d.** Verified: infections to date, reported and unreported, **30% 25 429–30 796, 60% 23 042–34 069, 90% 19 562–40 869**; **13 210** laboratory-confirmed cases by the cut-off; "roughly **1.5–3.1×** as many infections"; `p_drc_national` 30% 0.510–0.617, 90% 0.372–0.808; `death_ascertainment` 30% 0.878–0.914, 90% 0.790–0.951; `death_confirmation` 30% 0.380–0.474; structural CFR per infection 30% 0.48–0.54, 90% 0.40–0.63; **delay-corrected confirmed-case CFR median 48.3% (90% CrI 45.4–51.2%)**. Diagnostics: joint fit "passes with warnings", worst R-hat **1.03**, lowest bulk ESS **99**, **0** divergences of 2000 draws. **NEW stated limitation: "Of 25 data streams, 14 stopped before the cut-off and are carried frozen."** |
| X25 | WHO AFRO *Weekly External Situation Report 29*, data as of 2026-11-29 — <https://iris.who.int/bitstreams/724b2c0a-50d7-4d1c-99cc-51f2fb5c43e2/download> | Carried from last run. Weeks 47 and 48 community-death shares (158/241 and **157/250**); week-48 SDB completion as *then* published, 1236/1374 (90.0%) and week 47 1241/1312 (94.6%) — **both restated by X27**; case-detection-at-death share 32/35/33% for weeks 46/47/48 |
| X21 | WHO DON *2026-DON632*, published 2026-12-04, data as of 2026-12-02 | Superseded as the newest BDBV DON by X28, but its contacts-seen figure ("average … **81%**" over 21 days) is restated inside X27 |
| X23 | WHO EPI-WIN webinar, *Bundibugyo virus disease — DRC*, 2026-11-12, data as of 2026-11-10 — <https://cdn.who.int/media/docs/default-source/crs-crr/epi-win-bvd-epi-update-12-nov.pdf> | "% of all deaths that are community deaths **stable at ~65%**"; "Test positivity among all new samples has decreased to 12% in epi week 45". No newer deck exists at this cutoff |
| X22 | WHO AFRO *Weekly External Situation Report 15*, data as of 2026-08-23 — <https://www.afro.who.int/sites/default/files/2026-08/Wk_Ext_SitRep_1523082026_0.pdf> | "302 confirmed deaths reported during the last seven days, including **171 (56.6%)** in the community". Denominator cross-walks exactly |
| X16 | WHO *Rapid Risk Assessment v5*, published 2026-11-25, cut-off 2026-11-08 — <https://www.who.int/publications/m/item/who-rapid-risk-assessment-ebola-disease-caused-by-bundibugyo-virus--democratic-republic-of-the-congo-v5> | "**More than 80%** of newly reported infections continue to be detected outside known contact lists"; risk in DRC "very high". Still the newest RRA — a targeted search on 2026-12-22 found no v6. Now **40 days** stale |
| X17 | WHO news release, 2026-11-27 — <https://www.who.int/news/item/27-11-2026-who-issues-updated-ebola-response-recommendations--calling-for-improved-security-and-accelerated-research> | PHEIC **maintained**; "Insecurity remains a significant obstacle"; "at least **94 attacks on health care**" |
| X3 | IHR Emergency Committee (second meeting, 2026-08-28) | "only approximately **20%** of BVD cases being identified through the follow up of listed contacts"; "three- to four-fold" under-ascertainment; "Deaths are considered a more reliable indicator of epidemic growth, given higher relative ascertainment of fatal outcomes" |
| X4 / X7 / X10 / X11 | WHO DON **619** (2026-10-08), **622** (2026-10-23), **625** (2026-11-06), **630** (2026-11-20) | The four earlier death-location splits: 264 of 372; 307 of 482; 335 of 512; 452 of 720. DON622 gives the national contact pool, **30 130** under follow-up |
| X12 | WHO Director-General's opening remarks, third IHR EC, 2026-11-17 | "more than **1000 contacts were lost to follow-up**"; "two-thirds of confirmed deaths are still occurring outside of Ebola treatment centres" |
| X20 | CASRAI summary of DON630 and the third EC, 2026-11-21 — <https://casrai.org/news/who-keeps-bundibugyo-ebola-pheic-third-emergency-committee-2026> | Africa CDC: "**over 65% of deaths occur in the community**"; "more than 80% of new cases emerge outside contact lists" |
| S9 | medRxiv **2026.07.28.26359162v2** — <https://www.medrxiv.org/content/10.64898/2026.07.28.26359162v2> | Nord-Kivu zones have higher adjusted odds of a reported death than Ituri zones, **OR 1.46 (95% CrI 0.99–2.14)**; "a **1.25-fold** difference in the ratio of death to case ascertainment between the provinces would suffice". A RELATIVE quantity only |
| S1 | Kabasele D. et al., *MMWR* 2026;75:554–556, indicators as of **2026-08-21** | "**59%** of confirmed Ebola deaths are occurring outside an ETU"; **72%** of validated alerts laboratory-tested (target >90%); 83% of alerts investigated within 24 h; **49% SDB-team coverage**; 15–20% of cases among known contacts |
| S2–S6 | Earlier situational and modelling sources carried from previous runs | S2 the "critical four-week detection gap" and 273 403 displaced in Ituri; S3 mining communities, informal settlements, IDP sites; S4 ~40 tests/day early capacity; S5 (Verheyden et al., medRxiv 2026.08.19.26360792v2) "**no zone-specific ascertainment data** with which to test this directly"; S6 (*MMWR* 2026;75(22)) "the true number of BVD deaths … is **unknown**" |

**Abstentions and non-use, recorded this run.**
(i) **No AFRO SitRep 31 exists at this cutoff.** The AFRO outbreaks-and-emergencies listing and the
DRC publications page show 15, 21, 23, 25, 26, 27, 29 and **30**; 30 (data to 2026-12-06, published
2026-12-16) is the newest retrievable. The IRIS `…/download` URL returns the DSpace SPA shell; the
REST content endpoint `…/server/api/core/bitstreams/<uuid>/content` returns the PDF, which is how
X27 was retrieved.
(ii) **The DON item-URL probe was re-run.** DON633–638 return HTTP 200; of these only **DON636** is
BDBV/DRC. DON639–650 return **HTTP 404**.
(iii) **X27's SDB, swab and alert figures are counts of BURIAL REQUESTS, SAMPLES and ALERTS**, not
of cases or deaths. They enter only as **rates** (completion, positivity, failure) and as **ratios
to the ledger's own confirmed-death increment**; no external count enters any cumulative total.
(iv) **X27's "41% of cases identified only after death" is used as a DISCRIMINATOR, not as an
input.** It enters no arithmetic; it is the reason the weight moved back off D1 and the reason the
case shock was widened (§4.5).
(v) From X1 only the **ratio** enters the arithmetic. Its `p_drc_national`, `death_ascertainment`,
`death_confirmation`, structural CFR and delay-corrected CFR enter only as **controls**.
(vi) **No new BDBV CFR study, serosurvey or capture–recapture analysis** of any kind; no WHO RRA v6;
no new EPI-WIN deck. `p_bench` is therefore held for a twelfth run.
(vii) The preprints.org cascade preprint (202609.0256) was probed again on 2026-12-22 and still
returns a bot-verification interstitial; it is **not** used.
(viii) `data/processed/uganda/` was read. Uganda's outbreak ended 2026-07-28; it contributes nothing
to a DRC-only ascertainment nowcast and enters only the spillover task.
(ix) The ECDC contact-follow-up readings dated before 2026-12-17 are **carried from this build's own
prior-run record**, not re-fetched; only the 2026-12-17 reading is new and independently verified.

### 1.7 Analysis scripts (this run)

| Script | Purpose |
|---|---|
| `reasoning/code/underreporting_evidence_2026-12-22.py` | Provenance audit; **independent derivation of `anchor_date` from the CSV text**; validation of the previous run's anchor row; the M1 delay-adjusted CFR with the full delay / post-mortem / joint-MLE / free-delay-back-calculation battery; the M4 window decomposition; the M7 multi-stream test; the dark-indicator census; a monotonicity audit; the increment-reconciliation and column-misread classification; the `s` segment table with **every external denominator cross-walked against the ledger**; the twice-deconvolved DON630 residual; the third scoring of the carried-forward rule; external row-level corroboration (AFRO30, DON636, ECDC, X1); the composition shift; the fourteen-reading ECDC follow-up series; the death-side pipeline; the alert cascade; security and access; and the D6 inputs. Imports `scripts/underreporting_cfr_deconv_2026-09-15.py` **unmodified** and overrides only its three date constants |
| `reasoning/code/underreporting_nowcast_2026-12-22.py` | 400 000-draw Monte Carlo (seed 20261222). Every judgement call is a named, documented constant in its PARAMETERS block. **Writes the CSV** and prints all the arithmetic and the sensitivity grid reproduced in §4 and §5 |
| `reasoning/code/underreporting_attrib_2026-12-22.py` | Attribution: the identical combination algebra under last run's parameters on last run's data (both seeds), last run's parameters on **this** run's data, and this run's parameters on this run's data, plus eleven one-at-a-time swaps and ten counterfactuals (§6). Both window grids are recomputed from the repository |
| `reasoning/code/underreporting_selfcheck_2026-12-22.py` | **225** automated validity / coherence / schema / precision / provenance checks on the output CSV — all pass (§8). It does not import the generator or the evidence script; it re-derives everything it needs from the CSV and the repository |

Run with `/usr/local/bin/python3` (numpy 2.5.3, scipy 1.18.1). No file outside
`forecasts/underreporting/`, `reasoning/code/` and this document was created or modified. No `git`
command was run.

---

## 2. Frame

* `forecast_date` = **2026-12-22**; information cutoff **2026-12-22T00:58Z**; nothing published
  after it is used.
* Country = **DRC** only. Other countries enter only through the spillover forecast.
* **`anchor_date` = 2026-12-18**: the latest date on or before the cutoff on which the DRC series
  reports either cumulative confirmed cases or deaths. On that date it reports both. The
  **2026-12-19 row carries recovered (3 849) and isolation (909) but neither confirmed column**, so
  it does not qualify — see §1.2(b). `anchor` = **13 566 confirmed cases, 6 800 confirmed deaths**.
  Derived from the CSV text by the evidence script and re-derived independently by the self-check
  script.
* **Target.** Of all true BDBV cases (by symptom onset) and deaths (by date of death) in DRC up to
  2026-12-18, whether or not ever tested, the fraction **ever** reported as a confirmed case or
  confirmed death — *including reports that arrive after the anchor*. Cases and deaths still in
  transit through the funnel are **not** underreporting here; they belong to the late-reporting task.
* **"True cases"** means symptomatic BDBV disease meeting the case definition. Asymptomatic and
  paucisymptomatic infection is deliberately excluded (§4.7, uncertainty #10).

---

## 3. Evaluation of the 2026-12-15 forecast against what has since been reported

Ascertainment is never directly observed, so "evaluation" means: did the ledger's subsequent
evolution behave as that run's reasoning said it would, and were its stated premises confirmed?

| The 2026-12-15 run said | What the ledger / the literature now shows | Verdict |
|---|---|---|
| "the share of confirmed cases first identified at death … is **stable** … so the CFR's rise is not a detection-composition artefact of that size", and cut the case shock partly on that basis | AFRO30 puts the share at **41%** in week 49 against 33% and 35%, "the highest share since the start of the outbreak … a deterioration of case detection". The ledger reproduces it (194/474 = 40.9%) | **WRONG — and it was the run's single most load-bearing qualitative claim.** Reversed here, with interest |
| `q` raised 0.775 → 0.790 on SDB completion of 94.6% / 90.0% (pooled 92.2%) | AFRO30 **restates** week 48 to 95.7% and measures week 49 at **84.5%**; Nord-Kivu fell to 78.3%; Ituri's death-alert→burial conversion fell 92% → 70%; post-mortem sampling failures 16/63 | **WRONG DIRECTION.** Reversed to 0.775 |
| The carried-forward rule "has now erred twice, both times low … the part of `s` that is still carried is more likely too low than too high" | It erred a **third** time, again low: carried 0.62800, measured **0.64238** over 302 deaths (+0.01438) | **CORRECT, and now a measured biased estimator** |
| "the 7-day incremental CFR **fell** … and the expanding window's drift decelerated and turned" | 7-day incremental CFR fell again, 0.5885 → **0.5515**; the expanding window's span halved again, 0.0022 → **0.0014**, still non-monotone | **CORRECT** |
| "X1 did NOT update … if X1's next vintage moves materially, so will ρ_c" | X1 published an **eleventh vintage** (cut-off 2026-12-12) and the multiplier moved **2.1184× → 2.1281×**, i.e. barely | **CORRECT premise, immaterial outcome.** D6's weight is restored, its level is not |
| "the M7 divergence is only partly resolved" (cases −9.1%, deaths +8.1%) | Both incidence streams now fall together: cases/day −1.4%, deaths/day −14.8%. **The divergence has closed** | **RESOLVED**, in the direction the run favoured |
| ρ_d 0.725 was "the highest value this build has published" and q was "93% of the change … a concentration risk" | The concentration risk materialised within one week: the same parameter, moved by the same channel, moved back | **The run named its own failure mode correctly** |
| Provenance: "14 of 14 rejected parser values equal the ledger's own daily increments" | This week: **10 of 12**, plus a column misread | **WEAKER**, hence the ρ_d shock is held rather than cut |

**The honest summary.** Last week's run made one large qualitative bet — that a single stable
indicator in a single weekly report settled the question of whether case ascertainment was
deteriorating — and the next issue of that same report contradicted it. The build's own structure
caught this: it had flagged "the death side moved on one parameter and one document" as a
concentration risk, and that is exactly what reversed. The lesson applied here is to **move more
slowly on single-document indicators and to widen rather than narrow when a series is swinging**,
which is why `q` is reversed only to its fifteen-run level rather than to the new face value, and
why three of the five dispersion parameters widen.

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

**Why it is not just reporting delay.** The naive crude CFR 6800/13 566 = 0.50125 understates the
CFR among *resolved* cases because deaths among recent cases have not yet happened or been
reported. The M1 (Nishiura) estimator corrects exactly that: with the B1 hospitalisation→death pmf
(mean 4.2 d, sd 6.4 d), the known-outcome fraction is **u_T = 0.9828**, so

> p_obs = (D/C)/u_T = 0.50125 / 0.9828 = **0.5100**.

Delay is therefore *removed* before any ascertainment inference, which is what keeps this task
separate from the late-reporting task.

**Corroboration of p_obs, and why its interval widened.**

| Control | Value | Reading |
|---|---|---|
| Nishiura M1 at the anchor | **0.5100** | the applied value |
| Joint deaths+recoveries Poisson MLE (κ̂ = 0.6050) | **0.5100** | agrees to **four decimals**, a **tenth** consecutive run |
| Same estimator at last run's anchor (2026-12-12) | **0.5088** | reproduces the 2026-12-15 publication exactly |
| Expanding window, last seven readings | 0.5088, 0.5091, 0.5098, 0.5100, 0.5102, 0.5100, **0.5100** | **span 0.0014** (0.0022 last run), **non-monotone** — it has flattened into a plateau |
| 7-day incremental CFR | **0.5515** (0.5885, then 0.6273) | the quantity pulling the cumulative estimator up has eased for a **third** week |
| Free-delay Poisson back-calculation, eight windows | θ ∈ **0.512 – 0.597**; span **widened** 0.046 → 0.085 | still **entirely above** the applied value; but **2 of 8** windows peg the delay sd at an optimiser bound (0.50 d), so the shortest windows are reading a near-contemporaneous death:case ratio, not a delay-adjusted CFR |
| Delay-pmf battery | 0.5061 (fast 2.5/4.0) – **0.5100** (central) – 0.5211 (slow 9.0/5.0); onset-basis 7.5/6.8 → 0.5176 | spread −0.004 / +0.011 |
| Post-mortem-confirmation mixture, φ = 0.2 / 0.35 / 0.5 | 0.5085 / 0.5073 / 0.5061 | at most −0.004 |
| X1's independent delay-corrected confirmed-case CFR | **48.3% (90% CrI 45.4–51.2%)** | centre 2.7 pp below, on a genuinely new vintage this time |

`P_OBS_LOGIT_SD` **widened 0.180 → 0.182**, a full give-back of last run's cut. Last run cut it on
two grounds. One **strengthened** (the expanding window flattened further; a tenth four-decimal MLE
agreement; the 7-day incremental CFR fell again). The other **reversed**: last run's second ground
was that the case-detection-at-death share was stable, so the CFR level was a severity signal rather
than a detection artefact. At 41% it is not stable, and when a larger fraction of ascertained cases
is ascertained *only at death*, p_obs is pushed up for a **detection** reason — making it a more
contaminated measure of severity-among-ascertained than it was. A third ground **worsened**: the
back-calculation range widened.

**The benchmark.** p_bench ~ Beta(mean **0.370**, sd **0.082**) — the BDBV CFR that *complete*
ascertainment would show. The mean rests on **B3g**, the only ascertainment-adjusted BDBV CFR
(0.314 pre-intervention, 0.251 post, ~15% under-ascertainment), which pools the two primary BDBV
investigations at (39+34)/((116+62)/0.85) = **0.349** rather than their uncorrected 73/178 = 0.410;
it is held up from there by B3c's in-ETC 0.50 and B3f's +3.8 pp/day diagnostic-delay coefficient,
and kept near the case-weighted pool rather than the outbreak-level pools (B3d 0.328, B3e 0.34,
B3f 0.248). **Held for a twelfth run**: no new BDBV CFR evidence of any kind exists. AFRO30's
restatements of *this* outbreak's crude CFR (49.7%) and resolved-outcome CFR (63.9%) are quantities
this build already computes from the ledger, not complete-ascertainment benchmarks.

**The identity (M2, generalised).** Russell's form assumes perfect death ascertainment; here

> **ρ_c = ρ_d · p_bench / p_obs**, with p_bench/p_obs = 0.370/0.5100 = **0.7254**
> (last run 0.370/0.5088 = 0.7272).

At the drawn medians this route gives **D1 = 0.504** (50% 0.413–0.606; 90% 0.301–0.771).

### 4.2 D1b — the same identity per 4-week window (→ **cases**)

Applying one cumulative cCFR to 30 weeks assumes ascertainment was constant; B6 measured the
opposite. The identity is therefore applied per 4-week window and recombined as a **true-case-
weighted harmonic mean**, which is what "reported ÷ true" means for a cumulative total. The grid is
re-cut each run and now starts 2026-06-06.

| window | ΔC | p_obs,w | ρ_c,w/ρ_d |
|---|---|---|---|
| 2026-06-06 … 07-03 | 1040 | **0.4039** | **0.9161** |
| 2026-07-04 … 07-31 | 2146 | 0.5736 | 0.6451 |
| 2026-08-01 … 08-28 | 2271 | 0.5387 | 0.6869 |
| 2026-08-29 … 09-25 | 2044 | 0.4702 | 0.7870 |
| 2026-09-26 … 10-23 | 1887 | 0.5085 | 0.7276 |
| 2026-10-24 … 11-20 | 1886 | 0.5118 | 0.7229 |
| **2026-11-21 … 12-18** | **1804** | **0.5674** | **0.6521** |

Harmonic recombination = **0.7133**. The cumulative form (D1) is 0.7254, so D1b sits **1.7% below
D1**. The grid covers **13 078 of 13 566 cases (96.4%)**.

**No window clips this run.** Last run's first window read p_obs,w = 0.3387 < p_bench and was
clipped at ρ_c,w = ρ_d, which imposed an explicit *upward* bias on 7.5% of the weight. The re-cut
grid's first window reads **0.4039 > p_bench**, so the clip is gone and the clipped and unclipped
recombinations are now **identical (0.7133)**. The last window's p_obs,w = 0.5674 remains the
ledger's severity signal localised in time.

At the drawn medians, **D1b = 0.495** (50% 0.406–0.591; 90% 0.296–0.727).

### 4.3 D2 — community deaths, unsafe burials, the confirmed-only ledger (→ **deaths**)

ρ_d is built mechanistically as Gibbons' two legs:

> ρ_d = (confirmed / known) × (known / true), then a logit-scale structural shock.

**Leg 1 — confirmed/known.** Deaths inside a treatment centre are confirmed by construction. With
`s` = the share of **confirmed** deaths occurring **outside** a centre, `q` = P(a known
out-of-centre death is **ever** confirmed) and `a` = the centre share of **known** deaths,

> (1−a)q / (a + (1−a)q) = s  ⟹  a = q(1−s)/(s + q(1−s)),  confirmed/known = a + (1−a)q.

**`s` gains a measured week 49.** Its **weights are the repository's own confirmed-death
increments**; only the **shares** are external. Every denominator is cross-walked against the
repository's confirmed-death column:

* **X27 week 49:** "194 of 302" against the ledger's D(2026-12-06) − D(2026-11-29) = **302** — **exact**;
* X25 week 48: 157 of 250 against **250** — exact; X25 week 47: 158 of 241 against **239** — off by 2;
* X22: 171 of 302 against **302** — exact; DON619's 372 — exact; DON622's 482 — exact;
  DON625's 512 against **511** — off by 1; DON630's 720 against **718** — off by 2.

**The DON630 residual, deconvolved twice, now entirely on ledger weights.** DON630's window
(2026-10-28 … 11-17) overlaps DON625's measured window by 2026-10-28 … 11-03 and AFRO29 week 47's by
2026-11-16 … 11-17, so both are removed:

> DON630 window: ledger **718** deaths × claimed share 0.62778 = **450.7** community
> − overlap 1 (10-28 … 11-03, DON625): **238** × 0.65430 = **155.7**
> − overlap 2 (11-16 … 11-17, AFRO29 wk47): **85** × 0.65560 = **55.7**
> ⟹ residual 2026-11-04 … 11-15 = **395** deaths, **239.3** community → **0.60581**

Last run published **0.60822** for this segment, mixing conventions at one step. Doing the whole
deconvolution on ledger weights is more defensible and moves the segment by −0.0024 on 5.8% of the
weight — a methodological tightening, declared here rather than buried.

**A convention harmonised, for the same reason.** Every segment now takes the report's **share**
(claimed community ÷ claimed denominator) and applies it to the **ledger's** weight. Last run
applied that rule to AFRO29's weeks 47–48 but took DON625's segment as the claimed *count* over the
ledger weight (335/511 = 0.65558) rather than its share (335/512 = 0.65430). The share convention
is used uniformly here. Both differences together move `s` by **+0.00024** if last run's
conventions are restored (s would read 0.62851 rather than 0.62827) and ρ_d by **<0.0001** — below
this build's publication resolution, but recorded so the segment table is reproducible line by line.

| segment | confirmed deaths | share | basis |
|---|---|---|---|
| start … 2026-08-16 | 2378 | **0.60811** | extrapolated: two-source late-Aug base 0.57811 + uplift 0.03 |
| 2026-08-17 … 08-23 | 302 | **0.56623** | MEASURED — X22, denominator exact |
| 2026-08-24 … 09-24 | 1153 | **0.63795** | interpolated: midpoint of X22 (left) and DON619 (right) |
| 2026-09-25 … 10-06 | 372 | **0.70968** | measured, DON619 |
| 2026-10-07 … 10-20 | 482 | **0.63693** | measured, DON622 |
| 2026-10-21 … 11-03 | 511 | **0.65430** | measured, DON625 |
| 2026-11-04 … 11-15 | 395 | **0.60581** | derived — DON630, deconvolved **twice**, ledger weights |
| 2026-11-16 … 11-22 | 239 | **0.65560** | MEASURED — X25 week 47 |
| 2026-11-23 … 11-29 | 250 | **0.62800** | MEASURED — X25 week 48, denominator exact |
| **2026-11-30 … 12-06** | **302** | **0.64238** | **MEASURED — X27 week 49, denominator exact (NEW)** |
| 2026-12-07 … 12-18 | **416** | **0.64238** | carried — **unmeasured, 12 days** |
| **total** | **6800** | **s = 0.62827** | (prior run 0.62695) |

Coverage: **directly measured 36.1%** of cumulative deaths (32.7% last run), derived 5.8%,
interpolated 17.0%, extrapolated 35.0%, carried 6.1%. "Unmeasured" (gap + tail) falls
**28.5% → 23.1%**, and the newest measured share is **12 days** stale (13 last run).

**The carried-forward rule, scored a THIRD time — and it erred again, again low.** Last run carried
week 48's 0.62800 over 2026-11-30 … 12-12. The measured value over the first 302 deaths of that
ground is **0.64238**, an error of **+0.01438** (+2.29% relative). Three scorings: **+0.00228,
+0.02191, +0.01438; mean +0.01286**, all in the same direction. The rule is now a *measured* biased
estimator. It is nonetheless applied again, unchanged, to 6.1% of the weight, because correcting it
would move `s` by at most 0.061 × 0.0129 = **+0.0008** and ρ_d by about **−0.0005** — below the
resolution at which this build publishes — and because changing the rule in the same week its bias
was measured would confound the two. The bias is named instead, as uncertainty #3.

**`q` is REVERSED, 0.790 → 0.775.** Last run moved q off its fifteen-run basis (S1's 72% of
validated alerts laboratory-tested, shaded up 0.05 for "ever" and down for S1's 49% SDB coverage)
onto AFRO29's measured SDB completion. AFRO30 both restates and supersedes that measurement, in the
adverse direction on every axis:

* week 48 is **restated** from 1236/1374 (90.0%) to **1260/1316 (95.7%)** — the indicator moved
  **+5.8 pp** one week later, which is itself evidence it is not a settled quantity;
* week 49 reads **1017/1204 = 84.5%**, so the trajectory is 94.6 → 95.7 (restated) → **84.5**;
* **Nord-Kivu** — 61.0% of the week's new cases and 59.2% of its new deaths — fell to **491/627 =
  78.3%** (restated from 98.1%), and Tshopo sits at 33/48 = 68.8%;
* **Ituri's death-alert → safe-burial conversion fell from 60/65 (92%) to 54/77 (70%)**;
* on 6 December Nord-Kivu performed **71 burials for 78 death alerts with 90 postponed**;
* and, for the first time, **a step inside `q` is measured directly**: of **63 bodies swabbed in
  Ituri on 6 December, 16 sampling failures (25%)**. A completed burial is not a successful swab,
  and a successful swab is not a result linked into the national confirmed-death column. The
  national pillar names "the backlog of safe burials in Nord-Kivu and Ituri and the post-mortem
  sampling failures" as its main challenges.

The move stops at a **clean reversal to the long-standing 0.775** rather than going lower, because
the two-week pooled completion is still **90.4%**, 870 post-mortem swabs were tested in the week,
all 35 410 alerts were verified, and 32 laboratories report. §5 prices the alternatives: q = 0.845
(week 49 at face value) gives ρ_d **0.746**; q = 0.904 (two-week pooled) gives **0.774**; q = 0.63
(burial completion × successful sampling, 0.845 × 0.75) gives **0.638**.

Then with **s = 0.62827** and **q = 0.775**:

* a = 0.775 × 0.37173 / (0.62827 + 0.775 × 0.37173) = 0.28809 / 0.91636 = **0.31439**
* confirmed/known (mechanistic) = 0.31439 + 0.68561 × 0.775 = **0.84574**
* blended 0.75 / 0.25 with the mature-response analogue **0.878** = **0.85380**
* published centre = 0.85380 − 0.005 = **0.849** (prior run 0.857)

**Attribution of that −0.008** (generator's own grid): last run's `s` and `q` → 0.857; this run's
`s` with last run's `q` → **0.857**; both new → **0.849**. So **`q` contributes the whole −0.008 and
the re-segmentation of `s` contributes +0.000** — the newly measured week-49 share (0.642) sits
*above* the 0.628 that was carried, which pushes `s` up and ρ_d marginally down, almost exactly
cancelling the shorter tail.

**sd WIDENED 0.071 → 0.073.** Narrowing: measured coverage 32.7% → 36.1%; the carried tail shortens
516/13 d → 416/12 d; staleness 13 → 12 d; week 49's denominator is exact. Widening, and it
dominates: (i) **the carry rule erred a third time, again low**, and is now a measured biased
estimator applied to 6.1% of the weight; (ii) **the death-side indicators are being restated between
reports** (+5.8 pp on week-48 SDB, 88.5% → 98.1% on Nord-Kivu); (iii) **`q` itself has now
round-tripped in two weeks** (+0.015 then −0.015) on successive issues of the same publication — a
parameter that does that is not as well identified as a single week's narrowing would suggest.

**Leg 2 — known/true, cut 0.838 → 0.832 (sd widened 0.084 → 0.086).** Deaths that never generate any
alert. Four named deltas:

| delta | value | basis |
|---|---|---|
| (a) security access gap | **−0.0030** | **7 of the 43 actively transmitting health zones (16.3%) were cut off by fighting during the week** and 31 WHO personnel evacuated or repositioned; two WHO-contracted drivers killed on 6 December; fresh clashes displaced 74 000 in Nord-Kivu and 40 000 in Ituri; Cantine-Aloya killed 94 and displaced 34 000 including 5 confirmed patients and >1000 high-risk contacts; three control points closed or intermittently closed. A death in a zone the response cannot reach generates no alert. Capped far below 0.163 because the cut-off lasted one week against a cumulative denominator of ~31 weeks, and mortality surveillance partly recovers retrospectively |
| (b) contact follow-up | **−0.0020** | ECDC robust level 82.34% → 81.46%, newest reading **74.4%**; WHO DON636 independently **23 713/31 873 = 74.4%**; AFRO's 6-December daily reading 75.0%. AFRO's *weekly* average rose to 80.6% — but the report attributes that to **Ituri cutting its contact list from >16 000 to <10 000**, a denominator reduction in the best-performing province |
| (c) composition shift | **−0.0015** | Nord-Kivu took 61.0% of the week's new cases and 59.2% of its new deaths, led cases for a **third** consecutive week (271 v 187), took 60% of three weeks' deaths, and is the weakest province on contact follow-up (74.7%) **and** on safe burial (78.3%), on twice Ituri's contact workload. Smaller on the death side than the case side because S9 finds Nord-Kivu zones have *higher* adjusted odds of a reported death (OR 1.46) |
| (d) alert net widened | **+0.0005** | Alerts rose 22.2% to 35 410 (5059/day), **all verified**; 870 post-mortem swabs tested and 1204 burial requests raised. Bounds the *width* of the net, not its denominator — and the per-confirmed-death ratios **fell** (3.48 → 2.88 swabs; 5.50 → 3.99 requests), which is why the credit is small |

> known/true = 0.838 − 0.0030 − 0.0020 − 0.0015 + 0.0005 = **0.832**

Held up structurally by X3's "Deaths are considered a more reliable indicator of epidemic growth,
given higher relative ascertainment of fatal outcomes", and by the fact that ~57–71% of *confirmed*
deaths are community deaths — which proves community deaths reach and pass through the system at
scale rather than vanishing. The **sd widens** because the new evidence makes this leg's
*denominator* less knowable, not more: a measured access gap tells us the net has holes but not how
many deaths fell through them, and the contact-list pruning shows the headline indicators can move
for administrative reasons.

**Structural shock `RHO_D_SHOCK_SD` HELD at 0.089.** Narrowing: **three external sources match a
ledger row on all four columns, on three different dates** — AFRO SitRep 30 (12 840 / 6384 / 3612 /
970 at 2026-12-06), WHO DON636 and ECDC (13 392 / 6710 / 3782 / 1135 at 2026-12-15) — and X1's
denominator matches at 2026-12-12. AFRO30's weekly confirmed **case** counts (480, 474) and **five
of six** weekly death counts match the ledger's own increments exactly; its 21-day death totals (791
and 706) match exactly. ECDC's eight-province split sums exactly. Tenth clean retrospective
validation; zero monotonicity breaks; zero level conflicts in 49 days. Widening: the increment test
weakened to 10/12 with a column misread; a scrape value entered the series for the first time in six
weeks; AFRO30 restates AFRO29's SDB figures materially and warns of "inconsistencies due to
retrospective updates"; ECDC repeats the harmonisation caveat. **Net: hold.**

**Result: ρ_d median 0.713** (50% 0.643–0.776; 90% 0.535–0.853) → factor **1.40** (90% 1.17–1.87).

### 4.4 D3 — funnel pressure, testing backlog, contact-tracing gaps, access (shape the shocks)

Not a route of its own; it sets the structural shocks and bounds D5.

* **Contact follow-up — fourteen ECDC readings, plus two corroborating channels.** ECDC: 87.2
  (10-30) → 84.0 → 83.9 → 82.7 → **69.8 (11-09)** → 79.7 → 85.5 → 80.9 → 83.1 → 81.6 → 85.1 → 81.2
  → 81.6 (12-10) → **74.4 (12-17)**. The 69.8% remains the verified outlier (now −3.95 sd from the
  mean of the other thirteen, where it was −6.05 sd — because the new low reading widened the
  spread). The robust level is the mean of the **nine** post-dip readings, **81.46%**. The newest
  reading is **not** an outlier: WHO DON636 measures the same construct with its own denominators at
  **23 713/31 873 = 74.4%**, and AFRO30's 6-December daily reading is **75.0%**.
* **The alert cascade, re-measured.** 35 410 alerts in week 49 (+22.2%), **all verified**; 3438
  (9.7%) validated and investigated. But **only 49.1% of investigated suspects were isolated and
  transferred within 24 hours** (49.2% in week 48), "the main weakness of the alert-management
  cascade" — unchanged for a second week.
* **The detection mix shifted toward death.** Test positivity among **new samples from live
  patients** fell **15.2% → 13.8%**, while **post-mortem swab positivity rose 21.9% → 24.0%**. The
  live branch of the funnel is returning relatively fewer confirmations.
* **Suspected cases never tested.** S1's 72% of validated alerts laboratory-tested (target >90%) is
  still the only measurement of that step, now **119 days** old; the ledger's suspected-case columns
  have been dark for 135–160 days, so **this signal cannot be re-measured from the repository**.
* **In-repo proxy — the census drained sharply at the anchor.** Funnel ratio over the last 17 days:
  18.1, 17.7, 18.2, 16.2, 14.3, 15.4, 15.9, 15.6, 15.1, 15.5, 16.8, 17.6, 16.9, 18.2, 19.5, 20.6,
  **17.8**. The census rose to 1 143 on 2026-12-17 and then fell 107 in a day to **1 036**, with the
  2026-12-19 scrape reading 909.
* **Access and insecurity.** See §4.3(a). X27 adds that "refusals of swabbing, of body bags and of
  transfer to treatment centres were again reported" and that arrears in field-worker allowances
  persist in several provinces.
* **Count harmonization.** ECDC still says DRC data are "under continuous review and harmonisation";
  AFRO30 adds "there might be some inconsistencies due to retrospective updates" and notes that
  retrospectively added cases enter cumulative totals only (its 1409-vs-ledger-1408 21-day case
  difference). The one concrete level episode (+314 then −314 Ituri deaths) has not repeated in
  **49 days**.

### 4.5 The M7 test — is the ledger's movement real, or is ascertainment changing?

Nyenswah's test: if independent streams move together, the change is real; if they diverge,
ascertainment may be moving. Two weeks before the anchor → at the anchor:

| stream | 2026-12-04 | 2026-12-18 | change |
|---|---|---|---|
| confirmed cases/day | 59.1 | 58.3 | **−1.4%** |
| confirmed deaths/day | 37.7 | 32.1 | **−14.8%** |
| recoveries/day (lagging) | 25.4 | 14.3 | −43.8% |
| isolation census | 1074 | 1036 | −3.5% |

**The two incidence streams now move in the same direction — last run's divergence has closed.** On
the ledger's own evidence, the "turning curve" reading has held.

**But the external discriminator has gone the other way, and it is the stronger evidence.** Last run
could not separate "a case curve turning over ahead of its death curve" from "deteriorating case
ascertainment", and resolved it in favour of the former using AFRO29's stable case-detection-at-death
share. AFRO30 measures that share at **41%** in week 49 — up from 33% and 35% — and states in terms
that it is "a deterioration of case detection that is independent of the quality of care in
treatment centres". The ledger reproduces the statement exactly: 194 community deaths over 474
week-49 confirmed cases = **40.9%**.

These two findings are not contradictory. A falling *reported* case count with a rising share of
cases found only at death is precisely what deteriorating live-case detection looks like: fewer
mild and moderate cases are being picked up, so reported incidence falls while the ascertained mix
shifts toward the fatal end. That reading is reinforced by live-patient test positivity falling
(15.2% → 13.8%) while post-mortem positivity rises (21.9% → 24.0%), and by contact follow-up falling
to 74.4%. The build therefore (i) moves the 0.01 weight **off** D1 and back to D6, (ii) widens
`P_OBS_LOGIT_SD` by 0.002, and (iii) **widens `RHO_C_SHOCK_SD` by 0.006** — it does *not* move the
ρ_c centre by fiat, because the share is one week of one indicator and the ledger's own streams have
stopped diverging.

### 4.6 D4 — external analogue prior on the EVD case reporting rate (→ **cases**)

Beta(mean **0.608**, sd **0.133**), mean **held for a seventeenth run**; weight **held at 0.17**.
Anchors: Gignoux capture–recapture 0.26 (0.34 on the union of lists); CDC/Meltzer 0.40; B6's Sierra
Leone districts 0.27–0.68 in Oct 2014 rising to ≥0.83 by Mar 2015; Scarpino 0.83; B12's DRC-specific
0.68–0.96; B9's 6% unrecognised symptomatic EVD; B3g's species-matched 0.85 (95% CrI 0.68–0.97) with
a serosurvey cross-check at 0.79. B6's "maturing response" premise — the main reason the mean sits
as high as 0.608 — is pulled **both** ways again (two laboratories at onset against 32 now, all
alerts verified, alert volume +22%, against the epicentre sitting in the worst-surveilled province,
seven health zones cut off by fighting and burial completion falling), and both of those are *this
outbreak's* evidence, which belongs in D5 and in the shocks. Drawn median **0.614**.

### 4.7 D5 and D6 — this outbreak's own funnel, and the external estimate of its ascertainment

**D5 — the measured surveillance funnel, two Gibbons legs.**

*Leg A* = P(a true symptomatic case ever becomes a validated alert), re-derived by the **same
established formula** on a fourteenth reading:

> `CONTACT_FU_NOW` = mean(0.797, 0.855, 0.809, 0.831, 0.816, 0.851, 0.812, 0.816, **0.744**) = **0.81456**
> follow-up ratio = 0.81456 / 0.872 = **0.93412**  *(last run 0.94424)*
> follow-up multiplier = 1 − (1 − `EVER_RECOVERY`) × `F_CONTACT_ROUTE` × (1 − ratio)
> = 1 − 0.5 × 0.20 × 0.06588 = **0.99341**
>
> security share = 1000 contacts lost (X12) / 30 130 under follow-up (X7) = **0.03319** (unchanged)
> security multiplier = 1 − 0.5 × 0.20 × 0.03319 = **0.99668**
>
> leg A mean = 0.750 × 0.99341 × 0.99668 = **0.7426**  *(last run 0.7433)*

with `CONTACT_FU_PREV` = 0.872 (ECDC 2026-10-30, the reading the original 0.750 was set against),
`F_CONTACT_ROUTE` = 0.20 (X3, re-measured by X16, now 40 days stale) and `EVER_RECOVERY` = 0.50.

**A judgement call, named.** The dip-robust "mean of post-dip readings" rule was adopted to absorb a
one-day artefact (the 69.8% of 2026-11-09). The 74.4% reading is *not* that: it is corroborated by
DON636 with its own denominators and by AFRO's 6-December daily figure. Averaging it into eight
older readings therefore damps a real level shift. The rule is nonetheless **held**, so that a
*rule* change is not confounded with a *data* move in the same week — and the cost is priced rather
than hidden: leg A on the **newest reading alone** would be **0.7365**, and on the **last three
post-dip readings** **0.7405**. The sensitivity grid shows both move ρ_c by at most **−0.001**
(0.542 → 0.541), because the damping factor is only 0.5 × 0.20 = 0.1. The deterioration is instead
carried where the primary evidence actually sits: in leg B, in `known/true` and in the case shock.

The **security term keeps its original measured ratio**. It is a measured *event* ratio at a point
in time, not a running level; updating its denominator to the current (smaller) contact pool would
*shrink* the term in a week when security got materially worse. This week's new security losses are
carried in `KT_D_SECURITY` and in `RHO_C_SHOCK_SD`.

Leg A's **sd is HELD at 0.117** for a fourth run — two considerations that cancel. Narrowing: a
separate measurement system with its own denominators lands within 0.6 pp of the newest ECDC
reading. Widening: the series has now fallen ~7 pp, the national figure hides a worsening
composition (Nord-Kivu at 74.7% on twice Ituri's workload), and the one indicator that improved did
so because a denominator was cut.

*Leg B* = P(ever confirmed | validated alert) ~ Beta(**0.782**, **0.074**): mean **−0.008**, sd
**+0.003**. Three named deltas:

| delta | value | basis |
|---|---|---|
| post-mortem sampling failures and the burial backlog | **−0.0040** | 16 of 63 bodies swabbed in Ituri on 6 December failed (25%); Ituri's death-alert → safe-burial conversion fell 92% → 70%; Nord-Kivu performed 71 burials for 78 alerts with 90 postponed |
| the laboratory step is congested | **−0.0025** | the national laboratory pillar lists "the backlog of samples in Ituri and turnaround times" as its main challenge; patients left isolation without laboratory results in Dakwa; Bas-Uélé recorded 14 unauthorized exits. S1's 72%-tested remains the only direct reading of the live-patient testing step, now 119 days old |
| the detection mix shifted toward death | **−0.0015** | live-patient test positivity 15.2% → 13.8% while post-mortem positivity rose 21.9% → 24.0% |

**Not credited, although it would push up:** alerts rose 22.2% to 35 410 and all were verified.
Alert *volume* is a leg-A quantity (does a case enter the system at all); this leg asks what happens
to an alert once validated, and every measured step of that is worse. The cascade's weak point is
unchanged at 49.1%.

Drawn median of the product **0.585** (was 0.592). **Weight held at 0.15.**

**D6 — the external model-based ascertainment estimate for this outbreak.** X1 at its **eleventh
vintage** (cut-off 2026-12-12, pages built 2026-12-15). **Only the ratio is used.**

> M_median = midpoint of the 30% interval ÷ X1's own confirmed denominator
> = (25 429 + 30 796)/2 ÷ 13 210 = 28 112.5 / 13 210 = **2.1281×**  *(tenth vintage 2.1184×)*
> M_90%low = 19 562 / 13 210 = **1.4808×**;  M_90%high = 40 869 / 13 210 = **3.0938×**
> X1's own implied log-sd from the tails = ln(3.0938/1.4808)/(2×1.645) = **0.2239**  *(was 0.2200)*

X1's denominator cross-walks **exactly** to the ledger at its cut-off (13 210).

**Target alignment.** X1's ratio is (confirmed *by the cut-off*) / (infections *to date*); the
target here is (*ever* confirmed) / (true cases with *onset* by the anchor). Two corrections, both
raising the ratio: (i) cases already onset but not yet confirmed will still be confirmed — at the
anchor confirmation rate of 58.3/day the in-transit pool is 3.0% (7 d), 4.3% (10 d) or 6.0% (14 d)
of the confirmed total; (ii) X1's denominator includes people infected but not yet symptomatic,
~2.5–3.5% at a ~7-day incubation. Combined (1+0.030…0.060)/(1−0.025…0.035) = **1.056–1.098**,
midpoint 1.077, applied as Normal(**1.08**, 0.05) truncated to [1.00, 1.20] — **held**.
Drawn median **D6 = 0.507**.

**log-sd 0.269 → 0.268.** The extra (non-X1) component is **cut 0.155 → 0.148**, giving back most of
last run's widening on exactly the ground last run named: X1 has published a new vintage and the lag
falls **8 d → 6 d**. It is held above the 0.143 that a one-day lag earned because six days is not
one — the ledger added 356 confirmed cases and 202 deaths across them — and because X1 states a
**new** limitation ("Of 25 data streams, 14 stopped before the cut-off and are carried frozen") with
a slightly worse worst R-hat (1.03 against 1.017). Total √(0.2239² + 0.148²) = **0.268**, at which
the implied 90% multiplier range is **1.37–3.31×**, still reaching X3's "three- to four-fold" at its
upper edge.

**Weights: 0.26 D1 / 0.17 D1b / 0.17 D4 / 0.15 D5 / 0.25 D6.** D6 is **restored 0.24 → 0.25** and
the 0.01 comes back **off D1** — the exact, symmetric reversal of last run's move, taken because
*both* of its grounds have reversed: X1 updated, and the case-detection share that had partly
answered the open question against D1 jumped to 41%. D1's input is **less** well identified than it
was last week, not more. The sensitivity grid shows the lever is nearly flat anyway (ρ_c runs
0.546 → 0.533 from D6 weight 0 to 0.50).

Routes are combined on the **logit** scale, then a `RHO_C_SHOCK_SD = 0.174` logit-scale shock
(**widened from 0.168**, past its pre-cut level of 0.170). Widening: the case-detection
discriminator reversed from its own source (41% against 33%/35%, WHO's own "deterioration of case
detection"); contact follow-up fell to 74.4% on two channels with denominators while the one series
that rose did so on a cut denominator; seven of 43 actively transmitting health zones were cut off;
the detection mix shifted toward death on both positivity streams; the back-calculation widened; the
left-hand funnel is dark for 135–160 days; S9's zone-level heterogeneity is unresolved. Narrowing,
and why the widening stops at 0.006: the ledger's provenance is the best it has been (three external
sources matching four columns on three dates, a tenth clean validation, zero level conflicts in 49
days); the expanding p_obs window has flattened into a plateau; the 7-day incremental CFR fell for a
third week; the M7 streams have stopped diverging; and D1b's grid no longer clips. Everything is
capped at `RHO_MAX = 0.97`.

---

## 5. Combination, cross-check and sensitivity

| route | weight | median ρ_c | 50% | 90% |
|---|---|---|---|---|
| D1 CFR-ratio | 0.26 | 0.504 | 0.413–0.606 | 0.301–0.771 |
| D1b window-decomposed | 0.17 | 0.495 | 0.406–0.591 | 0.296–0.727 |
| D4 external analogue | 0.17 | 0.614 | 0.517–0.705 | 0.379–0.817 |
| D5 surveillance funnel | 0.15 | 0.585 | 0.509–0.657 | 0.397–0.749 |
| D6 external model | 0.25 | 0.507 | 0.422–0.609 | 0.324–0.793 |
| **combined ρ_c** | | **0.542** | 0.483–0.605 | 0.401–0.703 |
| **ρ_d (D2 build)** | | **0.713** | 0.643–0.776 | 0.535–0.853 |

**Coherence.**

* realised ρ_d/ρ_c (median of the ratio) = **1.295**; the pure identity would require
  p_obs/p_bench = **1.378**. The combined estimate is therefore slightly *less* case-pessimistic
  than the CFR identity alone (the pure CFR route would give ρ_c = 0.517), because D4 and D5 sit
  above it while D1b and D6 sit below.
* The implied **effective complete-ascertainment CFR** is 0.5100 × 0.542/0.713 = **0.388**, against
  the p_bench prior mean 0.370 — inside the p_bench distribution, on its upper side.
* **Non-circular cross-checks on ρ_d** (invert the identity using a route that does *not* use ρ_d):
  via D4 → 0.608 × 0.5100/0.370 = **0.838**; via D6 → **0.699**; the D2 mechanistic build
  **0.713**. The D6 inversion sits **0.014 below** the build, where last week it sat 0.024 below and
  the week before 0.018 below — **the gap has NARROWED for the first time in three runs**, because
  ρ_d came down while ρ_c came down less. That is a genuine tightening and is the main reason the
  ρ_d shock is held rather than widened.
* **External coherence check.** X27 states that community deaths were **41%** of all confirmed cases
  reported in week 49. The ledger's own week-49 numbers are 474 confirmed cases and 194 community
  deaths → 194/474 = **40.9%**, so the report's case-side statement reconciles with the repository
  to within rounding. That more than two *ascertained* cases in five are found only at death is
  qualitatively exactly what a build with ρ_d/ρ_c = 1.30 describes — and the fact that it has risen
  is why the case interval moved down and the case shock widened.
* **Implied totals** (context only; the CSV reports rates and factors): true cases ≈ **25 013**
  (90% 19 300 – 33 809), ~11 447 never reported; true deaths ≈ **9 540** (90% 7 970 – 12 711),
  ~2 740 never reported; implied true crude CFR **0.381** against the reported 0.50125.
* **External scale check.** X1's infection median at its 2026-12-12 cut-off is **28 112**; this
  estimate's true-*case* median at that same date (13 210 ÷ 0.542) is **24 356**. Lower, as it must
  be, because this task's denominator excludes asymptomatic and pre-symptomatic infection
  (B14/B15). At the anchor itself the true-case median is 25 013.
* **The external community-death statements continue to bracket the measurements.** X23's "~65%",
  X20's "over 65%" and X12's "two-thirds" sit above the death-weighted cumulative `s` = 0.628 —
  which is what a cumulative average should show when its earliest measured segments (0.566, 0.606)
  are its lowest — and X27's week 49 (0.642) sits between them.

**Sensitivity (medians, from the generator's own grid).**

| lever | value → ρ_c |
|---|---|
| p_bench | 0.248→0.468 · 0.314→0.510 · 0.349→0.532 · **0.370→0.544** · 0.410→0.568 · 0.490→0.617 · 0.518 (X1's structural CFR/infection midpoint)→0.634 |
| p_obs | 0.460→0.565 · 0.5013 (crude)→0.545 · 0.5061 (fast pmf)→0.543 · 0.5088 (last run)→0.542 · **0.5100→0.541** · 0.5176 (onset basis)→0.538 · 0.5211 (slow pmf)→0.537 · 0.597 (top of the back-calculation)→0.509 |
| D6 multiplier | 1.40→0.610 · 1.4808→0.596 · 1.80→0.560 · 2.1184 (tenth vintage)→0.538 · **2.1281→0.537** · 2.25→0.530 · 3.0938→0.496 · 3.50→0.485 · 4.00→0.473 |
| D4 mean | 0.50→0.522 · 0.55→0.531 · **0.608→0.540** · 0.70→0.558 · 0.79→0.577 · 0.85→0.595 |
| D5 leg A mean | 0.550→0.519 · 0.650→0.531 · 0.700→0.537 · 0.7365 (newest ECDC reading alone)→0.541 · 0.7405 (last three post-dip)→0.541 · **0.7426→0.542** · 0.7433 (last run)→0.542 · 0.800→0.549 |
| D5 leg B mean | 0.72→0.535 · 0.75→0.538 · 0.775→0.541 · **0.782→0.542** · 0.790 (last run)→0.543 · 0.85→0.551 |
| D6 weight | 0.00→0.546 · 0.12→0.545 · 0.24 (last run)→0.543 · **0.25→0.543** · 0.35→0.539 · 0.50→0.533 |

| lever | value → ρ_d |
|---|---|
| s (out-of-centre share) | 0.566 (X22 alone)→0.722 · 0.590 (S1 alone)→0.718 · 0.62695 (last run)→0.713 · **0.62827→0.713** · 0.64→0.711 · 0.65→0.710 · 0.70→0.703 · 0.75→0.696 |
| **q (ever-confirmed, known out-of-centre death)** | **0.63 (burial completion × successful post-mortem sampling, 0.845 × 0.75)→0.638** · 0.70→0.675 · 0.72 (S1 unshaded)→0.685 · 0.750→0.700 · **0.775 (applied)→0.713** · 0.790 (last run)→0.720 · **0.845 (AFRO30 week-49 SDB at face value)→0.746** · **0.904 (AFRO30 two-week pooled SDB at face value)→0.774** |
| known/true | 0.760→0.652 · 0.800→0.687 · **0.832→0.714** · 0.838 (last run)→0.719 · 0.880→0.756 · 0.896 (X1's `death_ascertainment` 30% midpoint)→0.769 · 0.910→0.782 |
| `RHO_C_SHOCK_SD` → ρ_c 90% | 0.168 (last run) → [0.402, 0.702], width **0.299** · 0.170 → width 0.301 · **0.174 (applied) → [0.401, 0.703], width 0.301** · 0.180 → width 0.304 |

(The single-lever ρ_c/ρ_d values differ from the published medians by ≤0.003 because each lever is
re-drawn with the shock resampled; the published figures are the full joint draw.)

Three readings worth stating. First, **ρ_c is still far more sensitive to p_bench than to anything
measured**: the defensible span 0.248–0.518 moves ρ_c from 0.468 to 0.634, far more than any
indicator moved this week. Second, **the death side remains dominated by `q`, whose defensible range
widened rather than narrowed**: it now spans ρ_d from **0.638** (burial × sampling) to **0.774**
(pooled SDB at face value), where last week the same lever spanned 0.695–0.788. The published 0.775
sits deliberately near the middle of that range rather than at either face value. Third, **the
published 90% case width (0.302) is almost unchanged from last run's 0.303 even though the shock
widened**, because the probability-scale interval compresses at a lower median; on a like-for-like
basis the shock widening added **+0.002** of width (0.299 → 0.301 in the grid above).

---

## 6. What changed versus the 2026-12-15 run — and an explicit attribution

| Quantity | 2026-12-15 | 2026-12-22 | Why |
|---|---|---|---|
| anchor_date / values | 2026-12-12, 13 210 / 6 598 (mirror, 0 d gap) | **2026-12-18, 13 566 / 6 800 (mirror, 0 d gap)** | Ledger. Sixth consecutive zero-gap anchor; the 2026-12-19 row carries R and I only |
| p_obs | 0.5088 (logit sd 0.180) | **0.5100 (sd 0.182)** | Series. Expanding-window span 0.0022 → **0.0014**, still non-monotone; 7-day incremental CFR 0.5885 → **0.5515**; tenth four-decimal MLE agreement. sd widened back because last run's discriminator reversed and the back-calculation widened to 0.512–0.597 |
| p_bench | 0.370 (sd 0.082) | **held** | No new BDBV CFR evidence of any kind; no RRA v6 |
| `s` | 0.62695, tail 516 deaths / 13 d | **0.62827, tail 416 / 12 d** | **AFRO SitRep 30**: week 49 becomes a MEASURED segment (194/302, denominator exact); the DON630 residual is re-derived on ledger weights (0.60822 → 0.60581); measured coverage 32.7% → **36.1%** |
| q | 0.790 | **0.775** | **REVERSED.** SDB completion week 48 RESTATED 90.0% → 95.7% and week 49 measured at **84.5%**; Nord-Kivu 78.3%; Ituri death-alert→burial 92% → 70%; post-mortem sampling failures 16/63 measured for the first time |
| confirmed/known | 0.857 (sd 0.071) | **0.849 (sd 0.073)** | Centre: `q` **−0.008**, `s` **+0.000**. sd +0.002 for the third carry-rule error, the between-report restatements and q's two-week round trip |
| known/true | 0.838 (sd 0.084) | **0.832 (sd 0.086)** | Four named deltas: security access gap −0.0030, contact follow-up −0.0020, composition −0.0015, alert volume +0.0005 |
| ρ_d shock | 0.089 | **held** | Three external sources matching four columns on three dates, a tenth clean validation, zero level conflicts in 49 days — against a weaker increment test (10/12), a scrape value entering, and SDB restatements |
| **ρ_d** | 0.725, 90% 0.549–0.862, factor 1.38 | **0.713, 90% 0.535–0.853, factor 1.40** | Centre **−0.012**; the 90% width **0.313 → 0.318** |
| D4 | 0.608 (sd 0.133), weight 0.17 | **held** | Nothing external to this outbreak changed |
| D5 legs | A 0.7433 (0.117), B 0.790 (0.071), weight 0.15 | **A 0.7426 (0.117), B 0.782 (0.074), weight 0.15** | A: same formula on a fourteenth reading, sd held. B: three named deltas — swab failures −0.0040, lab backlog −0.0025, detection mix −0.0015 |
| **D6** | 0.510 (M 2.1184, log-sd 0.269, weight 0.24) | **0.507 (M 2.1281, log-sd 0.268, weight 0.25)** | **X1 published an ELEVENTH vintage**: lag 8 d → **6 d**, so the extra log-sd goes 0.155 → 0.148 and the weight is restored to 0.25 |
| Route weights | 0.27 / 0.17 / 0.17 / 0.15 / 0.24 | **0.26 / 0.17 / 0.17 / 0.15 / 0.25** | D6 +0.01 (fresh vintage) ← D1 −0.01 (its open question re-opened by the 41% reading) |
| Case shock | 0.168 | **0.174** | The case-detection discriminator reversed; contact follow-up fell to 74.4%; seven of 43 active zones cut off; the detection mix shifted toward death |
| **ρ_c** | 0.548, 90% 0.407–0.710, factor 1.82 | **0.542, 90% 0.401–0.703, factor 1.85** | Centre **−0.006**; the 90% width **0.303 → 0.302** |
| New sources | AFRO SitRep 29, ECDC 12-10, X1 10th vintage | **WHO AFRO Weekly External Situation Report 30 (X27, primary PDF via the IRIS REST endpoint), WHO DON636 (X28), ECDC 2026-12-17 (X29), X1's ELEVENTH vintage, the re-run DON probe, the AFRO sitrep-31 probe** | §1.6 |

**Attribution (`reasoning/code/underreporting_attrib_2026-12-22.py`, same algebra throughout).**

| Run | ρ_c median [90%] | ρ_d median [90%] |
|---|---|---|
| **A\*** last run's parameters, last run's data, **last run's seed** — must reproduce the 2026-12-15 publication | **0.548 [0.407, 0.710]** | **0.725 [0.549, 0.862]** |
| **A** last run's parameters, last run's data, this run's seed | 0.548 [0.407, 0.710] | 0.725 [0.549, 0.862] |
| **B** last run's parameters, **this** run's data | 0.548 [0.406, 0.710] | 0.725 [0.549, 0.862] |
| **C** this run's parameters, this run's data (**published**) | 0.542 [0.401, 0.703] | 0.713 [0.535, 0.853] |

A\* reproduces the 2026-12-15 publication exactly in the median and both 90% bounds; A vs A\* is
Monte-Carlo noise at N = 400 000; A/B/C are draw-comparable with one another. C reproduces this
run's CSV exactly.

**The data move is −0.0005 on ρ_c and +0.0000 on ρ_d; the judgement move is −0.0054 on ρ_c and
−0.0122 on ρ_d.** Six days, 356 new confirmed cases and 202 new confirmed deaths. **This is
overwhelmingly a judgement run**, and the judgements are responses to three primary documents, not
to the ledger.

One-at-a-time swaps out of B:

| swap | ρ_c [90%] | ρ_d [90%] |
|---|---|---|
| p_obs logit sd 0.180 → 0.182 | 0.548 | 0.725 |
| **conf/known 0.857 → 0.849 (q 0.790 → 0.775)** | **0.545 [0.405, 0.707]** | **0.718 [0.544, 0.855]** |
| conf/known sd 0.071 → 0.073 | 0.548 | 0.725 **[0.547, 0.863]** |
| **known/true 0.838 → 0.832** | **0.546 [0.405, 0.707]** | **0.720 [0.545, 0.857]** |
| known/true sd 0.084 → 0.086 | 0.548 | 0.725 [0.547, 0.863] |
| D5 leg A 0.743 → 0.7426 | 0.548 | 0.725 |
| D5 leg B 0.790 → 0.782 | 0.547 [0.406, 0.709] | 0.725 |
| D5 leg B sd 0.071 → 0.074 | 0.548 | 0.725 |
| D6 → the eleventh vintage (2.1281, 0.268) | 0.547 [0.406, 0.708] | 0.725 |
| weights → 0.26/0.17/0.17/0.15/0.25 | 0.548 [0.407, 0.709] | 0.725 |
| case shock 0.168 → 0.174 | 0.548 **[0.405, 0.711]** | 0.725 |

and the counterfactuals out of C: holding `q` at 0.790 gives ρ_d **0.720** and ρ_c 0.545 — i.e.
**`q` alone accounts for about 60% of the death median's fall**, with `known/true` supplying most of
the rest (holding it at 0.838 gives ρ_d 0.718); taking AFRO30's week-49 SDB completion at face value
(q = 0.845) would give ρ_d **0.754 [0.566, 0.892]**, and the burial × sampling product (q = 0.63)
would give **0.631 [0.470, 0.771]** — the two bracket a 0.12-wide range and are the reason the move
was a reversal rather than a re-levelling; holding the case shock at 0.168 gives ρ_c 90%
[0.403, 0.702]; holding last run's weights gives [0.401, 0.703]; running leg A on the newest ECDC
reading alone gives ρ_c 0.542 [0.401, 0.702], i.e. **no material change**, which is why the rule was
held; holding D6 at the tenth vintage gives ρ_c 0.543. 90% widths: ρ_c 0.303 → **0.302** and ρ_d
0.313 → **0.318**.

**Four honest observations.** First, **last week's build was wrong about the one thing it leaned on
hardest**, and the correction came from the next issue of the same publication. The structural
response is not just to move the parameters back but to **widen** — three of five dispersion
parameters widen this run, and the one that narrows (D6) narrows for a mechanical reason (a fresher
vintage), not an evidentiary one. Second, **`q` has now round-tripped**: 0.775 → 0.790 → 0.775 in
two weeks, on two issues of one weekly report whose own figures were restated by 5.8 pp between
them. The right conclusion is not that 0.775 is correct but that this parameter's evidence is
noisier than a single week's reading suggests, which the widened `CONF_KNOWN_SD` now reflects.
Third, **the death side fell more than the case side** (−0.012 against −0.006), which is unusual for
this build and reflects that the week's adverse evidence was concentrated on the burial-and-swab
pipeline. Fourth, **the non-circular cross-check on ρ_d narrowed for the first time in three runs**
(D6 inversion 0.699 against the build's 0.713, a gap of 0.014 against 0.024 last week) — a quiet
sign that bringing ρ_d down was the right direction independently of the SDB evidence.

---

## 7. Main uncertainties

1. **p_bench remains the single most influential assumption.** Its supported range is 0.248 (B3f)
   to 0.50 (B3c in-ETC) — and to ~0.518 if X1's structural CFR per infection is taken literally —
   and that span moves ρ_c from 0.468 to 0.634, far more than anything measured this week. Twelve
   runs without a new BDBV CFR study.
2. **`q` is the death side's dominant lever and its evidence base just proved unstable.** Its
   defensible range widened to ρ_d 0.638–0.774. SDB completion measures *requests completed*, not
   *true out-of-centre deaths confirmed*; the newly measured sampling-failure rate (25% on one day
   in one province) suggests the burial figure overstates the end-to-end step, but one day in one
   province cannot set a national parameter. If the sampling-failure rate is representative, ρ_d is
   overstated by up to 0.08.
3. **The carried-forward rule has now erred three times, every time low** (+0.00228, +0.02191,
   +0.01438; mean +0.01286). It is applied again to 416 deaths (6.1% of the weight) at week 49's
   0.64238. Correcting it would move ρ_d by about −0.0005, which is below this build's publication
   resolution — but the bias is now measured, not hypothesised.
4. **35.0% of `s`'s weight is a pre-window extrapolation** resting on `S_EARLY_UPLIFT` = 0.03 over
   the first 2378 deaths. It is the largest single unmeasured block in the death build and nothing
   this week touched it.
5. **The case-detection-at-death jump is one week of one indicator.** 41% against 33% and 35% is a
   large move, and WHO labels it a deterioration — but a single weekly observation could also be
   noise, or an artefact of the week's unusually high death count (302, the highest since week 33).
   The build responded by widening the case shock and re-weighting, **not** by moving the ρ_c centre
   by fiat. If the share reverts next week, this run will have been too pessimistic on the case
   interval; if it rises again, not pessimistic enough.
6. **The composition shift is adverse, measured, and untracked by a cumulative estimate.** Nord-Kivu
   is now ~60% of new cases and deaths while being the worst province on contact follow-up (74.7%)
   and on burial completion (78.3%), with twice Ituri's contact workload. A national cumulative
   ascertainment figure averages over a system whose epicentre has moved into its weakest part; S9
   says the death:case ascertainment ratio differs by ~1.25-fold between the two provinces, and S5
   confirms there is no zone-level ascertainment data with which to resolve it.
7. **The contact-follow-up indicator is now partly administrative.** AFRO30 states that the weekly
   figure improved because Ituri cut its contact list from >16 000 to <10 000. A denominator that
   moves 40% in a week makes the ratio a weak measure of reach; the build's leg-A rule damps this
   heavily (ρ_c moves ≤0.001 across the whole defensible range), which is both a strength and an
   admission that leg A is not doing much work.
8. **The left-hand funnel is dark for 135–160 days.** "Suspected cases never tested" cannot be
   assessed from the repository; S1's 72%-tested is 17 weeks old and is still the only direct
   reading of the live-patient testing step.
9. **D6 is one model.** Its multiplier alone spans ρ_c from 0.610 (1.40×) to 0.473 (4.00×). This
   week it updated and barely moved (2.1184× → 2.1281×), which is reassuring — but it now states
   that 14 of its 25 data streams are frozen before the cut-off.
10. **Denominator mismatch with X1.** X1's denominator is *infections*; this task's is *symptomatic
    cases*. B14/B15 bracket the asymptomatic share between ~3% and ~25% — too heterogeneous for a
    point adjustment, so only a transit/incubation correction of 1.08 is applied.
11. **Three external death denominators remain off the ledger** by 1, 2 and 2 deaths (DON625,
    DON630, AFRO29 wk47). Shares are therefore applied to ledger weights; the residual inconsistency
    is small but real. AFRO30's own 21-day case figure differs from the ledger by 1, which the
    report explains as retrospectively added cases.
12. **Nothing in this build measures `known/true` directly.** The week's volumes (3.99 burial
    requests and 2.88 post-mortem swabs per confirmed death) bound the *width* of the alert net, not
    the fraction of true deaths inside it, and the newly measured access gap (7 of 43 active zones)
    bounds the holes without counting what fell through them. Its sd stays the widest in the build.
13. **The security situation is deteriorating faster than any parameter here tracks.** Two aid
    drivers killed, 31 WHO staff evacuated from seven health zones, 114 000 newly displaced in a
    week, and the Director-General stating that containment "will become nearly impossible" if the
    violence does not stop. The build's security terms are a 0.0030 delta and a fixed 0.03319 ratio;
    if access collapses, ascertainment will fall much faster than those can express.

---

## 8. Self-check

`reasoning/code/underreporting_selfcheck_2026-12-22.py` runs **225** checks against the published
file and the repository, without importing the generator or the evidence script. **All 225 pass.**

* `reporting_rate` ∈ (0,1], `underreporting_rate` ∈ [0,1), `underreporting_factor` ≥ 1 on **every**
  row and every column.
* Per metric the three quantities are the **same distribution** under the monotone transforms, for
  the median **and every bound**, with the bounds swapping sides:
  `underreporting_rate[loX] = 1 − reporting_rate[hiX]` and
  `underreporting_factor[hiX] = 1 / reporting_rate[loX]`, exact at the printed precision because
  rounding is done **once**, on `reporting_rate`.
* Ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` holds on all six rows.
* Rates to 3 dp, factor to 2 dp; 6 rows; header matches the specification exactly (24 columns, no
  `horizon` / `days_from_anchor`), identical to the 2026-12-15 file's.
* `anchor_date` = **2026-12-18** re-derived independently from the CSV text; anchor values
  **13 566 / 6 800** re-read from the repository; the anchor is at or before the cutoff; and **no
  later row on or before the cutoff reports a confirmed case or death count** (2026-12-19 checked
  explicitly).
* Case/death difference justified: ρ_c **0.542** < ρ_d **0.713** because the two metrics are missed
  by different mechanisms — fatal cases are caught by mortality surveillance (3.99 burial requests
  and 2.88 post-mortem swabs per confirmed death; 84.5–95.7% burial completion; 870 post-mortem
  swabs tested weekly), while non-fatal cases must present and be swabbed alive (only 49.1% of
  investigated suspects isolated within 24 h, **more than two confirmed cases in five now found only
  after death**, live-patient test positivity falling while post-mortem positivity rises, >80% of
  infections detected outside contact lists). The gap narrowed slightly this week (ρ_d/ρ_c 1.302 →
  1.295) because the adverse evidence hit the death pipeline harder than the case pipeline.
* Every CSV value traces to the method: the quantiles are the Monte-Carlo output of
  `underreporting_nowcast_2026-12-22.py`, whose every judgement is a named constant documented in
  its PARAMETERS block and reproduced in §4; the arithmetic for `s`, `q`, conf/known, known/true,
  leg A, leg B and D6 is printed by that script and reproduced in §4.3 and §4.7; the attribution
  script reproduces both this run's and last run's published numbers from the same algebra.
* Every current-outbreak figure traces to `data/processed/DRC_numerical_data_daily.csv` (or its
  metadata sidecar); every web input is cited in §1.4–§1.6 with a URL and a fetch date, and enters
  only as a benchmark, a composition share, a surveillance indicator, a contact-pool share or an
  external model ratio — **no external count enters any cumulative total**.

**This is a present-state nowcast of the share of cases and deaths never reported. It is distinct
from reporting delay (the late-reporting task) and it is not a four-week forecast of counts, regime
or spillover.**
