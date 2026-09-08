# Cross-border spillover forecast — 2026 Bundibugyo virus (BDBV) outbreak

**forecast_date:** 2026-09-08 (Tuesday, run context)
**anchor_date:** 2026-09-05 (Saturday) — newest DRC date in `data/processed/`
**anchor value:** DRC cumulative **6,604 laboratory-confirmed cases**, 3,175 confirmed deaths (CFR 48.1%),
1,548 recovered, 851 suspected cases in isolation — and, new this week, **all four values are carried by
both in-repo paths** (§1.1)
**source (affected) countries:** `DRC;Uganda`
**forecast targets:** the nine land-border neighbours of DRC ∪ Uganda, minus the affected countries

**outputs**
- forecast CSV: `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/spread/2026-09-08_full.csv` (80 rows)
- model script: `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/spread/2026-09-08_spillover_model.py`
- model input (country capacity): `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/spread/2026-08-04_spar_capacities.json` (WHO e-SPAR 2024, unchanged — reused)
- evidence / validation / sensitivity: `/home/user/Ebola-Forecast-Claude-Numbers-Full/scripts/spread_forecast_evidence_2026-09-08.py` (40 checks, 0 failed)
- independent CSV self-check: `/home/user/Ebola-Forecast-Claude-Numbers-Full/scripts/spread_forecast_selfcheck_2026-09-08.py` (898 checks, 0 failed)

**prior:** `reasoning/2026-09-01_spread-forecast-full.md` + `forecasts/spread/2026-09-01_full.csv` +
`forecasts/spread/2026-09-01_spillover_model.py`. Read and used as a prior only; §8 documents the six
material revisions. The architecture is retained unchanged.

**headline:** `ANY_NEIGHBOUR imported_case` at +4 goes **0.27 → 0.25**, and the ranking is stable. Three
things are worth reading together. First, **the repository's data problem is fixed**: after six rounds of
column-transposed rows the file is clean and the anchor is doubly pathed, and every one of last week's
nine reconstructions — including the anchor value that run had to *infer* — is confirmed exactly (§1.1).
Second, **the epidemic's "turn" has not held**: with the partial anchor week nowcast by a day-of-week
completion factor, weekly confirmed incidence reads 640 → 563 → 516 → **577**, a +11.8% rebound (§4.1).
Third — and this is what moves the number down despite the rebound — **another week of zero neighbour
cases across ~500 more source cases mechanically lowers the estimated per-case spillover rate** (§4.4).
The rebound is one week at +12% on a damped four-week projection; the zero-observation denominator growing
6,112 → 6,616 is worth −7.6% on the calibration on its own, and the staleness discount on the Uganda route
has now reached exactly one τ. Separately, **CAR's detection floor is lifted for the first time** on a
sourced, deployed diagnostic asset at the corridor this model itself identified (§4.3, V5).

---

## 1. Evidence base

### 1.1 In-repo outbreak data — the source of every case, death and incidence figure

**DRC** — `data/processed/DRC_numerical_data_daily.csv` (107 dated rows, 2026-05-14 → 2026-09-05).
Provenance in `DRC_numerical_data_daily_metadata.json`: INSP situation reports, mirrored per-indicator via
`https://github.com/INRB-UMIE/BDBV2026-Data` and, for days the mirror has not absorbed, scraped directly
from the INSP post grid.

**V1 — the feed is repaired, and last week's repair is vindicated.** For six consecutive rounds the scrape
path mis-assigned extracted values across indicator labels, and the 09-01 run had to reconstruct **nine**
rows by an exhaustive uniqueness proof (bracket + ratio + rate-cap constraints) in order to anchor at all.
**This week no de-transposition is applied.** `DETRANSPOSED` is empty in the model script, and
`scripts/spread_forecast_evidence_2026-09-08.py` §1a re-runs the audit that would have caught a fault:

| audit | result |
|---|---|
| cumulative confirmed / deaths / recovered monotone non-decreasing | **no violations** |
| `deaths ≤ confirmed` on every shared row | **pass** |
| `recovered ≤ confirmed` on every shared row | **pass** |
| implied CFR within (0.40, 0.52) on all 35 rows from 2026-08-01 | **pass** (min 0.442, max 0.486) |

The CFR test is the sharpest of the four — a value transposed between the confirmed and deaths columns
cannot leave the ratio inside a 4.4-point band. It is applied only from 2026-08-01 because deaths lag
cases early in an outbreak (the pre-August range is legitimately 0.078–0.500), which is itself worth
recording: the ratio is a fault detector only once it has settled.

**Out-of-sample verification of the 09-01 run's nine reconstructions.** Every one of the seventeen
reconstructed values is now directly observable, and every one matches:

| row (INSP SitRep) | 09-01 reconstruction | repaired file carries |
|---|---|---|
| 2026-08-12 | conf 4,665 · deaths 2,184 | **4,665 · 2,184** |
| 2026-08-13 | conf 4,727 · deaths 2,214 | **4,727 · 2,214** |
| 2026-08-14 | conf 4,843 · deaths 2,272 | **4,843 · 2,272** |
| 2026-08-18 | conf 5,208 · deaths 2,476 | **5,208 · 2,476** |
| 2026-08-21 | conf 5,458 · deaths 2,606 | **5,458 · 2,606** |
| 2026-08-23 | deaths 2,680 · rec 1,215 | **2,680 · 1,215** |
| 2026-08-27 | deaths 2,824 · rec 1,318 | **2,824 · 1,318** |
| 2026-08-29 | deaths 2,911 · rec 1,366 | **2,911 · 1,366** |
| **2026-08-30** | **conf 6,100** (the anchor, *inferred*) | **6,100** |

17 of 17. The last line matters most: the 09-01 run's headline uncertainty was that its anchor rested on a
single scrape path and on a value it had derived rather than read ("6,100 is a suspiciously round
number"). It was right. The de-transposition rule is now validated twice over — once on the 08-22 row last
week, once on all nine this week — and can be retired rather than carried forward.

**The anchor row, 2026-09-05, is doubly pathed.** The INRB-UMIE per-column mirror has caught up from
2026-08-28 to the anchor itself. From `DRC_numerical_data_daily_metadata.json` → `github.files`:

| mirror column | latest_date | latest_value | combined CSV at 2026-09-05 |
|---|---|---|---|
| `national_cumulative_confirmed_cases` | 2026-09-05 | 6,604 | 6,604 |
| `national_cumulative_confirmed_deaths` | 2026-09-05 | 3,175 | 3,175 |
| `national_cumulative_recovered_cases` | 2026-09-05 | 1,548 | 1,548 |
| `national_suspected_cases_in_isolation` | 2026-09-05 | 851 | 851 |

Two independent in-repo records agree to the case on all four indicators at the anchor date. The two
suspected-case columns are still stale (`national_cumulative_suspected_cases` and
`…_under_investigation` both last read 2026-08-04, at 270 and 13,393) and are not used.

*Weekly confirmed incidence.* Week-endings are Sundays (verified: 2026-08-09, 08-16, 08-23 and 08-30 are
all present and all Sundays). The anchor is a **Saturday**, so the week ending 2026-09-06 is six-sevenths
observed and is nowcast — see V2, §4.1.

| week ending (Sunday) | 07-26 | 08-02 | 08-09 | 08-16 | 08-23 | 08-30 | **09-06** |
|---|---|---|---|---|---|---|---|
| new confirmed | 839* | 540 | 579 | 640 | 563 | 516 | **577 (nowcast)** |
| per day | 119.9 | 77.1 | 82.7 | 91.4 | 80.4 | 73.7 | **82.4** |

\* the 2026-07-22 backlog week (cumulative confirmed 2,536 → 2,905 in one day, +369 against a 60–80/day
background). It is the oldest of the seven and lies **outside** the five-week fit window, so raw and
backlog-adjusted fits are identical and `W_ADJ` is immaterial again this week.

*Other in-repo signals.* `national_suspected_cases_in_isolation`: 814 (08-30) → 830 → 869 → 770 → 738 →
817 → **851 (09-05)**; the series maximum remains **896 on 2026-08-28** and the seven-day mean is **813**.
The load is still historically high but has come off its peak — one of the two specific bases for last
week's V6 (§4.5).

**Uganda** — `data/processed/uganda/numerical_data_uganda_cases.csv` (daily, 2026-05-15 → 2026-07-28) and
`numerical_data_uganda_numerical_values.csv` (MoH dashboard snapshot, as-of 2026-07-28 per
`numerical_data_uganda_metadata.json`). **Both files are byte-identical to the 08-04, 08-11, 08-18, 08-25
and 09-01 rounds** — a sixth week frozen:

- cumulative confirmed **20** — of which **15 imported** and **5 locally acquired**; 2 deaths; 18 recoveries
- **last confirmed case 2026-06-21** → **79 days** before `forecast_date`
- **0 active contacts under follow-up**; 821 of 831 listed contacts completed 21-day follow-up; **0 current admissions**
- 5,465 travellers screened; 2,105 inbound / 1,714 outbound; 604 alerts (594 verified); 3,525 persons tested
- case-free days **verifiable in-repo**: **37** (2026-06-21 → 2026-07-28)

Uganda contributes three things, all in-repo, none of them forward hazard: the **realized importation
precedent** (15 detected importations of this exact virus in this exact outbreak — nothing else in the
evidence base is as directly relevant); the **realized onward-transmission ratio** (15 imported → 5 locally
acquired, a crude R_eff ≈ **0.33** for an introduced case under a competent activated response, which
anchors the model's `R` and matches Toth et al.'s controlled R_c ≈ 0.3); and the **realized effect of a
hardened corridor** (37 verifiable case-free days across 2,394 further DRC confirmed cases with zero
further importations — route (i) of the calibration).

### 1.2 Web sources — methods, parameters, precedent, geography, preparedness

**No current-outbreak case, death or incidence figure, and no risk *probability*, comes from the web.**
S1–S30 are carried forward from earlier rounds (full annotations there and in the model docstring).
**S31–S35 are new this week, accessed 2026-09-08.** As in the 09-01 round, the web is also allowed to
supply current-outbreak **geography**, the international case-distribution **state**, WHO's qualitative
**risk posture** and — new this week — named **preparedness deployments**. All four are flagged; none is a
numeric outbreak figure; none becomes a probability except through my own documented judgment.

Deliberately **not** used: the current-outbreak spillover probabilities and country rankings published by
other forecasters. A *Lancet Infectious Diseases* recalibrated stochastic modelling study of this exact
question (Chamla et al., doi:10.1016/S1473-3099(26)00320-8, PMID 42349475) surfaced again in search, as
did a medRxiv airline-importation assessment and an epistorm dissemination report. Adopting another
forecaster's numbers would not be an independent estimate. What is worth recording — because it is
convergent validation of *architecture*, not of numbers — is that the Lancet study's published method
summary describes exactly this decomposition: "a linked spillover model estimated the probability of
importation into neighbouring countries using **mobility volumes, infectious prevalence, and residual
undetected border-crossing** assumptions". That is `C_i·S_i` × `N_w` × the undetected-pipeline term. Two
independent teams reaching the same factorisation is mild evidence the factorisation is right; it is not
evidence about the values, and no value is taken from it.

| # | Source | What was taken |
|---|---|---|
| S1 | Althaus CL. Lancet Infect Dis 2015. <https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(15)70135-0/fulltext> | NB offspring dispersion **k = 0.18** |
| S2 | Toth DJA et al. Emerg Infect Dis 2015;21(8). <https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article> | Branching-process P(outbreak \| one introduction); **R_c ≈ 0.3** controlled |
| S3 | Gostic KM et al. eLife 2015;4:e05564. <https://elifesciences.org/articles/05564> | Syndromic screening misses ~half of infected travellers → PoE weighted least in `d_i` |
| S4 | Hanley JA, Lippman-Hand A. JAMA 1983. <https://jhanley.biostat.mcgill.ca/c607/ch08/zero_numerator.pdf> | Rule of three for a zero numerator, alongside the Jeffreys Gamma(0.5, n) posterior |
| S5 | **WHO e-SPAR 2024**, one page per country, e.g. <https://extranet.who.int/sph/spar-south-sudan-submitted2024> | Capacities C5, C6, C8, C9, **C11** → `forecasts/spread/2026-08-04_spar_capacities.json` |
| S6 | Ngwa MC et al. Infect Dis Poverty 2022. <https://pmc.ncbi.nlm.nih.gov/articles/PMC9716502/> | WHO's 2018–20 tiering: **Priority One = Burundi, Rwanda, South Sudan, Uganda**; "negligible" funding to Republic of the Congo and CAR |
| S7 | Mboussou F et al. Epidemiologia 2022;3(1):7. <https://www.mdpi.com/2673-3986/3/1/7> | Land crossings the likeliest pathway; **15,000+ arrivals from DRC in 2018**; Kigoma **12 of 20 PoEs unofficial** |
| S8 | IOM DTM Uganda flow monitoring. <https://dtm.iom.int/report-product-series/flow-monitoring-dashboard-ugandadrc-border> | **190,032** movements at 15 DRC-border FMPs vs **27,534** at 6 South Sudan FMPs (ratio ≈ **0.145**) |
| S9 | SSHAP. *Cross-border dynamics: Rwanda–DRC*, 2019. <https://reliefweb.int/sites/reliefweb.int/files/resources/SSHAP%20-%20Cross-border%20dynamics%2C%20Rwanda-DRC.PDF> | Goma–Gisenyi volume **20,000–50,000/day** |
| S10 | Nakiire L et al. MMWR 2020;69(1):10–13. <https://pmc.ncbi.nlm.nih.gov/articles/PMC6973344/> | **Closing a crossing displaces flow** to less-monitored routes |
| S11 | Logistics Cluster / ZRA, Kasumbalesa. <https://lca.logcluster.org/232-zambia-border-crossing-kasumbulesa> | **~500–700 trucks/day** |
| S12 | CDC. *History of Ebola Outbreaks.* <https://www.cdc.gov/ebola/outbreaks/index.html> | Post-2018 outbreak sizes and which had exported cases |
| S14 | Kramer AM et al. R Soc Open Sci 2016;3:160294. <https://pmc.ncbi.nlm.nih.gov/articles/PMC5108957/> | **β₃ ≈ 0.17** — an international border cuts between-location EVD transmission ~six-fold |
| S15 | Gomes MFC et al. PLoS Curr Outbreaks 2014. <https://pmc.ncbi.nlm.nih.gov/articles/PMC4169359/> | GLEAM: **most African countries outside the affected region <5%** short-term importation probability in 2014 |
| S16 | ECDC epidemiological update, 23 Oct 2014. <https://www.ecdc.europa.eu/en/news-events/epidemiological-update-outbreak-ebola-virus-disease-west-africa-23-october-2014> | **9,936 cases** as of 2014-10-19; Nigeria 20, Senegal 1, Mali first case 2014-10-23 → the uncontrolled-regime precedent rate |
| S17 | Potter C et al. PLOS Glob Public Health 2022;2(5):e0000428. <https://journals.plos.org/globalpublichealth/article?id=10.1371/journal.pgph.0000428> | Uganda's **two** Kivu-era importation events; **PoE screening detected one of two**; **no sustained transmission** followed |
| S18 | Dudas G et al. Nature 2017;544:309–315. <https://www.nature.com/articles/nature22040> | Gravity-like viral movement; surrounding countries "**susceptible to substantial outbreaks but at lower risk of introductions**" |
| S19 | Tuite AR et al. J Travel Med 2019;26(7):taz063. <https://academic.oup.com/jtm/article-abstract/26/7/taz063/5550274> | **72.4%** of Beni/Bunia/Goma passengers stayed inside the DRC; top destinations **Nairobi, Kinshasa, Entebbe** → the `A_i` ordering and its 11.4% share |
| S20 | Brockmann D, Helbing D. Science 2013;342:1337–1342. <https://www.science.org/doi/abs/10.1126/science.1245200> | **Effective distance** — mobility-weighted distance predicts arrival; the functional form of `C_i` |
| S21 | WHO. *Recommended criteria for declaring the end of an EVD outbreak.* <https://www.who.int/docs/default-source/inaugural-who-partners-forum/who-recommended-criteria-for-declaring-the-end-of-the-ebola-virus-disease-outbreak.pdf> | **42 days** = two maximal incubation periods → supplies **τ = 42 d** |
| S22 | Djaafara BA et al. Am J Epidemiol 2021;190(4):642–651. <https://pmc.ncbi.nlm.nih.gov/articles/PMC8024054/> | The 42-day criterion corresponds to end-of-outbreak confidence **well below 95%** |
| S23 | McGough SF et al. PLOS Comput Biol 2020;16(4):e1007735. <https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1007735> | Warrant for down-weighting stale surveillance: "the delay distribution of **very old reports is no longer relevant**" |
| S24 | WHO DON 2023-DON433. <https://www.who.int/emergencies/disease-outbreak-news/item/2023-DON433> | Uganda SVD 2022-23: 164 cases, **314,603 travellers screened at PoE → four suspected, all negative**, no exports |
| S25 | WHO DON 2024-DON548. <https://www.who.int/emergencies/disease-outbreak-news/item/2024-DON548> ; CDC. <https://archive.cdc.gov/www_cdc_gov/marburg/outbreaks/rwanda-2024.html> | Rwanda Marburg 2024: 66 cases, districts incl. **Rubavu** (facing Goma), risk "low", no exports |
| S26 | Rumack A, Tibshirani RJ, Rosenfeld R. PLOS Comput Biol 2022;18(12):e1010771. <https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1010771> | Recalibrate a **black-box forecaster from retrospective forecast/observation pairs**; the deliberate **"null" (no-correction) ensemble component** "prevents overfitting and decreases variance" on few training points → warrant for **V3 at half strength** |
| S27 | Otsuki S, Nishiura H. PLOS ONE 2016;11(9):e0163418. <https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0163418> | Importation hazard **λ_i = β / D_eff** corroborating the form of `C_i`; 2014's travel restrictions gave only **~20% relative / 0.6% absolute** risk reduction → PoE enters as a *weak* countervailing driver |
| S28 | WHO DON 2025-DON566. <https://www.who.int/emergencies/disease-outbreak-news/item/2025-DON566> | Uganda SVD Jan–Apr 2025: 14 cases, over 2025-04-26, **no exports** |
| S29 | WHO DON 2025-DON589. <https://www.who.int/emergencies/disease-outbreak-news/item/2025-DON589> | DRC Kasai/Bulape 2025 EBOV: 64 cases, CFR 70.3%, over 2025-12-01, **no exports** |
| S30 | **WHO DON 2026-DON616, published 2026-08-28** <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON616> | Re-fetched 2026-09-08 and **still the newest DON**. **(a) geography** — six affected provinces with affected/total health zones: **Ituri 28/36, North Kivu 15/34, Tshopo 7/23, Haut-Uélé 6/13, Bas-Uélé 3/11, South Kivu 1/34** (60 health zones); **(b) risk posture** — DRC "**very high** … ongoing transmission and the continued expansion of the outbreak into new health zones", bordering countries "**high** … sustained population mobility linked to cross-border trade and mining activities", regional and global "**low**"; "**Uganda, the Central African Republic and South Sudan are of particular concern for importation** given their proximity, high population mobility and connectivity", CAR and South Sudan "further compounded by high humanitarian needs, population displacement, insecurity and underlying limitations in health-system capacity"; screening "in place at airports, ports and official land border crossings" while movement through "**informal border crossing routes** may occur" |
| **S31** | **Buckingham-Jeffery E, Morbey R, House T, Elliot AJ, Harcourt S, Smith GE. *Correcting for day of the week and public holiday effects: improving a national daily syndromic surveillance service for detecting public health threats.* BMC Public Health 2017;17:477. doi:10.1186/s12889-017-4372-y.** <https://pmc.ncbi.nlm.nih.gov/articles/PMC5438549/> | **New.** Per-day scaling factors ("extended working day moving average") rather than treating weekdays uniformly, and the finding that "the day of the week effect is **consistent** throughout the year"; "failure to adjust for such reporting biases … could lead to misinterpretations including false alarms or delays". Warrant for **V2** — the completion factor for the partial anchor week |
| **S32** | **Chowell G, Luo R. *Ensemble bootstrap methodology for forecasting dynamic growth processes using differential equations: application to epidemic outbreaks.* BMC Med Res Methodol 2021;21:34. doi:10.1186/s12874-021-01226-9.** <https://pmc.ncbi.nlm.nih.gov/articles/PMC7882252/> | **New.** Parametric bootstrap: generate B replicate datasets from the fitted model (Poisson or **negative binomial**), **refit each** to obtain an empirical parameter distribution, and build the projection ensemble from it — "rather than relying on potentially underestimated point estimates". Warrant for **V4** |
| **S33** | **WHO AFRO news, 2026-08-14, "Central African Republic hosts cross-border consultation on the risk of Bundibugyo virus disease".** <https://www.afro.who.int/countries/central-african-republic/news/central-african-republic-hosts-cross-border-consultation-risk-bundibugyo-virus-disease> | **New, and the source of V5.** A *preparedness deployment*, not a case figure: "The Central African Republic highlighted that a **mobile laboratory has been deployed in Obo**, near the borders with the Democratic Republic of the Congo and South Sudan." Participants: **CAR, DRC, Republic of the Congo, South Sudan, Uganda**. Also enhanced surveillance, community engagement and IPC |
| **S34** | **ECDC, "Ebola disease outbreak in the Democratic Republic of the Congo and Uganda", updated 2026-09-07 14:25.** <https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda> | **New.** Re-verifies the **zero-neighbour-case state one day before `forecast_date`**, from a second authority: countries with confirmed cases are DRC, Uganda, France, Germany and the United States, and **no neighbouring African country**. Also: "On 25 August, WHO declared the end of the outbreak following 42 days without a new confirmed case being reported" (Uganda) |
| **S35** | **CDC, "Ebola Outbreak: Current Situation", reviewed 2026-08-28** <https://www.cdc.gov/ebola/situation-summary/index.html> ; CNN, 2026-07-11 <https://www.cnn.com/2026/07/11/africa/us-citizen-tests-positive-ebola-bundibugyo-drc-hnk-intl> | **New, and it prevented a mistake.** ECDC's "United States" entry is **not** an importation onto US soil: CDC states "**no Ebola cases associated with this outbreak have been reported in the United States**", and the case is a US national infected while working in the DRC (positive 2026-07-10) and **medically evacuated to Germany** (2026-07-13) — i.e. one of DON616's two "diagnosed in the DRC and treated in Germany" cases, counted by nationality. So the record of *spontaneous* air importation still stands at exactly one (France), and the `A_i` air weight is **not** raised (§4.2). CDC also records that travellers "who have been in DRC within 21 days of their flight will not be allowed to board commercial flights with U.S. destinations", and that arrivals from **Uganda or South Sudan** must use designated airports for enhanced screening |

*A reconciliation check, not an input.* Search results dated 2026-09-06/07 quote a DRC cumulative of
**6,604 confirmed and 3,175 deaths** — exactly the in-repo 2026-09-05 anchor values on both indicators.
Two independent records agree to the case. The model's figures remain the in-repo ones.

---

## 2. Frame

**Source (affected) countries:** `DRC;Uganda`. Both are *sources* of spillover and **never appear as
`neighbour_country`**.

### 2.1 The Uganda end-of-outbreak declaration — still the largest structural uncertainty

The Uganda arm has been declared over. ECDC's tracker (S34, updated 2026-09-07) records "On 25 August, WHO
declared the end of the outbreak following 42 days without a new confirmed case"; the 09-01 round dated the
WHO declaration 2026-08-26 and Uganda's own MoH declaration 2026-07-28. The one-day discrepancy between
authorities is immaterial here and is not reconciled further because **nothing in the published CSV turns
on it**.

**The published CSV keeps the specified frame** (`source_countries = DRC;Uganda`, nine neighbours), for the
same three reasons as last week:

1. The task specifies the source set and enumerates the nine-country neighbour set explicitly.
2. The **repository is the designated source of outbreak data**, and it carries no declaration — the
   Uganda files have not moved since 2026-07-28, now 42 days. Re-cutting the deliverable's country set on
   web-sourced status information would invert the stated data discipline on the one decision where it
   matters most.
3. **It makes no difference to the numbers.** Uganda's forward source pressure is zero under either frame
   (79 days case-free, 0 active contacts, 0 admissions — verified in the evidence script §7), so the
   entire hazard is DRC-driven either way.

What the alternative frame *would* change is the **target set**, and that change is large. The model
computes it and the script prints it (§6.1): sources = DRC alone; **Uganda enters as a neighbour and is by
a wide margin the highest-risk one** (0.46 at +4); and **Kenya leaves the set entirely**, because Kenya
borders Uganda, not DRC. `ANY_NEIGHBOUR imported_case` +4 would read **0.59** instead of 0.25. This
remains the top item for the parent process to rule on — it is now the second consecutive round in which
the published CSV covers a frame that the outside world has moved past.

### 2.2 Neighbour set

The union of DRC's and Uganda's land-border neighbours minus the affected countries. Static border
geography is used only to enumerate the set:

> Republic of the Congo · Central African Republic · South Sudan · Rwanda · Burundi · Tanzania ·
> Zambia · Angola · Kenya

*Exclusions.* DRC and Uganda (sources, not targets). **France (1 travel-associated confirmed case) and
Germany (2 confirmed, diagnosed in the DRC and treated in Germany)** are excluded exactly as the task
framing directs — isolated imported/medevac cases with no border adjacency. The **United States** appears
in ECDC's country list this week and is excluded for the same reason and one stronger: per CDC there has
been **no case on US soil**; the entry is a US national infected in the DRC and medevaced to Germany
(S34/S35). Sudan is excluded: it borders South Sudan and CAR, not DRC or Uganda. Kenya has no DRC land
border but is retained because it borders Uganda and is the region's principal air hub (S19: Nairobi is
the top destination from the Beni/Bunia/Goma/Kigali airport set). This is the nine-country set WHO itself
prioritised in 2018–20 (S6) with Kenya substituted for Uganda.

**Horizons.** Weekly reporting week-endings are **Sundays** (verified against the in-repo dates). The
anchor is a **Saturday**, so the +1 window spans 8 days. Derived independently in the evidence script §2:

| horizon | horizon_date | weekday | days_from_anchor | window length |
|---|---|---|---|---|
| +1 | 2026-09-13 | Sunday | 8 | 8 days |
| +2 | 2026-09-20 | Sunday | 15 | 7 days |
| +3 | 2026-09-27 | Sunday | 22 | 7 days |
| +4 | 2026-10-04 | Sunday | 29 | 7 days |

**Events.**
- `imported_case` — ≥1 laboratory-confirmed BDBV case detected in the country (importation / onset).
- `local_transmission` — sustained local transmission (≥1 onward generation beyond an imported case)
  established *and observed* in the country.

Probabilities are **cumulative** — the chance the event has been observed by the end of the week ending
`horizon_date`.

---

## 3. The drivers, and how each enters

| driver (as specified) | evidence | where it acts |
|---|---|---|
| **proximity of active transmission to the border** | S30: six named affected provinces with affected/total health-zone counts, **unchanged** since 2026-08-28 | `C_i`, §4.2 |
| **days since last case** | in-repo: Uganda 79 d (37 verifiable); DRC transmission ongoing and rebounding | Uganda forward pressure = 0; route (i) staleness |
| **movement / trade / mining / displacement corridors, border porosity** | S8, S9, S7, S11 for volumes; SPAR C11 for residual porosity; S30 names "cross-border trade and **mining** activities" and warns of "**informal border crossing routes**" | `C_i · S_i`, §4.2 |
| **realized importation precedent** | in-repo: Uganda 15 imported / 5 local. Modern era: eight post-2018 African filovirus outbreaks, **3,824 source cases, zero** detected importations into these nine (S12, S24, S25, S28, S29) | route (i); §4.4 |
| **countervailing PoE / border controls, preparedness** | S3, S17, S24, **S27 (≈20% relative, 0.6% absolute risk reduction)**, S30 (screening at official crossings only), **S33 (CAR mobile lab at Obo; five-country cross-border consultation)**, **S35 (US flight ban; designated-airport screening for South Sudan arrivals)**, SPAR C5/C6/C8/C9/C11, S6 readiness tiering | `d_i` incl. the **V5 uplift**, `R_i`/`q_i`, `S_i` |
| **WHO's overall regional risk level** | S30, 2026-08-28: DRC **very high**; bordering countries **high**; regional and global **low**; PHEIC in force since 2026-05-17 | the three-regime control mixture, §4.5 — **not** converted into a probability |

**On WHO's risk level specifically.** It is a qualitative posture statement, not a calibrated probability,
and the historical record here is decisive: WHO rated the regional risk of the 2022–23 Uganda SVD outbreak
**high** (S24) and of the 2024 Rwanda Marburg outbreak **low** (S25), and **neither produced a single
cross-border case**. So "high" for bordering countries is used the way it should be — as an input to the
erosion-regime weight, not as a number.

---

## 4. Model

Unchanged in architecture from the 09-01 run. `forecasts/spread/2026-09-08_spillover_model.py`.

### 4.1 Source pressure `N_w` — **V2, V3, V4**

**V2 — the day-of-week completion factor.** The anchor is a Saturday, so the reporting week ending
2026-09-06 is observed for Mon 08-31 → Sat 09-05 (+504 confirmed). Pro-rating ×7/6 assumes every weekday
carries an equal share of a week's reported confirmations. It does not. A Poisson log-linear fit to the
daily increments (trend + day-of-week factors, normalised to mean 1, the 2026-07-22 backlog spike
excluded) makes **Sunday the lowest reporting day**, and the estimate is stable across three windows:

| fit window | n | Mon | Tue | Wed | Thu | Fri | Sat | **Sun** | Mon–Sat share |
|---|---|---|---|---|---|---|---|---|---|
| from 2026-07-13 | 47 | 0.921 | 1.023 | 1.013 | 0.940 | 1.122 | 1.098 | **0.882** | **0.8740** ← published |
| from 2026-08-06 | 30 | 0.935 | 1.034 | 1.079 | 0.951 | 1.102 | 1.024 | **0.875** | 0.8749 |
| from 2026-08-16 | 21 | 1.019 | 0.944 | 1.076 | 1.047 | 1.061 | 0.990 | **0.863** | 0.8767 |

The three factors span 0.8740–0.8767 — a 0.3% spread, which is what S31 means by the day-of-week effect
being consistent. The **missing day is the small one**, so the naive 6/7 = 0.8571 *understates* what has
already been observed. Nowcast for the week ending 2026-09-06: **504 / 0.8740 = 577** (naive pro-rate 588).
The widest window is published because it has the most data and the most conservative (lowest) factor,
hence the lowest nowcast of the three.

**The turn has not held.** Sunday-to-Sunday increments now read 540 → 579 → 640 → 563 → 516 → **577**. The
09-01 run's headline was two consecutive declines (−12%, −9%); the nowcast week **rebounds +11.8%** and
returns to the level of the week ending 08-09. The five-week log-linear fit still reads **−2.2%/week**
because three of its five points predate the rebound, and the damping factor (0.93, pulling the growth
factor toward 1) flattens the decline rather than compounding it:

- fitted weekly growth **0.978** (−2.2%/week), base 549
- projection +1..+4: **537, 527, 518, 509**
- **V3** bias correction ×0.946 → 508, 499, 490, 482
- window-scaled (8, 7, 7, 7 days): **581, 499, 490, 482** = total **2,051 over 29 days = 70.7/day**

That projected rate sits **below** both the last observed full week (73.7/day) and the nowcast current
week (82.4/day). That is a deliberate, and the most questionable, feature of this round — see §9 and the
"flat at the nowcast rate" sensitivity, which moves ANY +4 from 0.25 to **0.28**.

**V3 — the back-test now has six points and the bias shrinks.** The 09-01 run projected 511 confirmed for
its +1 window (2026-08-30 → 2026-09-06); the V2 nowcast of that window is 577, a ratio of **0.886** — the
second under-projection of six. Realised values are all re-read from the *repaired* series:

| run | +1 window | span | projected | realised | source | proj/real |
|---|---|---|---|---|---|---|
| 2026-07-28 | 07-25 → 08-02 | 8 d | 877 | 602 | observed | 1.457 |
| 2026-08-04 | 08-02 → 08-09 | 7 d | 688 | 579 | observed | 1.188 |
| 2026-08-11 | 08-08 → 08-16 | 8 d | 654 | **727** | observed | **0.900** |
| 2026-08-18 | 08-15 → 08-23 | 8 d | 738 | 639 | observed | 1.155 |
| 2026-08-25 | 08-20 → 08-30 | 10 d | 886 | 725 | observed | 1.222 |
| **2026-09-01** | 08-30 → 09-06 | 7 d | 511 | **577** | **V2 nowcast** | **0.886** |

Geometric mean **1.118** over six points, against 1.171 for the same five windows re-read off the repaired
series (the 09-01 run published 1.145 from its own de-transposed reads — the difference is the repair, not
a change of method). Half strength gives **×0.946**, where last week's factor was 0.935.

*The sign does not depend on the nowcast.* Truncating the 09-01 window to its six observed days gives
projected 438 against realised 504 — ratio **0.869**, the same direction and slightly larger. The six-point
geometric mean under that variant is 1.114 rather than 1.118.

**V4 — source-pressure uncertainty is propagated, and it turns out not to matter here.** Every prior round
pushed a single point projection through the hazard. `P = 1 − exp(−λ)` is concave in λ, so evaluating at
the mean λ overstates the mean probability (Jensen). Following S32, 4,000 replicate five-week series are
drawn from a negative binomial around the fitted values with the Pearson dispersion estimated from those
same points (**φ = 3.61**, i.e. substantially overdispersed relative to Poisson), each replicate is
**refitted** and re-projected through the identical damping / cap / bias-correction pipeline, and the
probabilities are averaged over the ensemble × the three control regimes.

| 4-week window total confirmed | value |
|---|---|
| point projection | 2,051 |
| ensemble mean | 2,054 |
| ensemble median | 2,038 |
| ensemble 90% interval | **[1,708, 2,456]** |

**The Jensen correction is −0.1% or less on every published probability** and the sensitivity table shows
ANY +4 identical to 3 dp with and without the ensemble. That is not a failure of the method, it is the
regime: `1 − exp(−λ) ≈ λ` for λ ≪ 1, and every per-country hazard here is well under 0.15. The evidence
script prints the correction at three hazard levels (−0.00% at λ = 0.005, −0.03% at λ = 0.05, −0.24% at
λ = 0.5) to make the scaling explicit. **What the ensemble does buy is the honest interval** — ±18% on the
four-week source total at 90%, which maps onto ANY imported +4 of roughly 0.21–0.29 and is a better
statement of the uncertainty than the point value alone. The ensemble is kept, and the point projection is
now known to be adequate at these probability levels.

**Uganda contributes zero forward source pressure** — 79 days case-free, 0 active contacts, 0 admissions.

*Pipeline.* The two weeks immediately before the anchor enter at their **realised** counts, because only
realised source cases can carry an already-occurred importation: `{−1: 504` (the six observed days),
`−2: 516}`. The nowcast is deliberately **not** used here.

### 4.2 Allocation weight `w_i = C_i · S_i + A_i` — unchanged

`C_i` is unchanged from the 09-01 run. WHO DON 2026-DON616 was re-fetched on 2026-09-08 and is **still the
newest DON**; its affected-province geography has not been revised (Ituri 28/36 health zones, North Kivu
15/34, Tshopo 7/23, Haut-Uélé 6/13, Bas-Uélé 3/11, South Kivu 1/34 — 60 health zones across six
provinces). Counts are used **ordinally**; the flow evidence (S7–S11) sets the scale; `C` is on the scale
that holds the air term at 11.4% of total weight (S19).

`A_i` is also unchanged, and this is a decision rather than an omission. ECDC now lists a fifth country
with confirmed cases, which on its face argues that this outbreak's export pathway is air rather than land
and that the air share should rise. It does not: per S35 the "United States" entry is a US national
infected in the DRC and **medevaced** to Germany, so it is one of DON616's two Germany-treated cases
counted by nationality, and CDC confirms no case has occurred on US soil. The record of *spontaneous* air
importation stands at exactly one (France, travel-associated) against 15 realised land importations into
Uganda. Nothing has changed, and the air share stays at 11.4%.

`S_i` (residual porosity, from SPAR C11) is unchanged.

### 4.3 Detection `d_i`, recognition `sv_i`, control `R_i`, `q_i` — **V5**

`d_i` is a SPAR composite weighting PoE screening (C11) least, at 25%, on S3, S17, S24 and S27. `R_i` is
anchored on Uganda's realised 5/15 ≈ 0.33 and scaled by SPAR-derived control capacity;
`q_i = 1 − (1 + R/k)^(−k)` with k = 0.18 (S1). All of that is unchanged.

**V5 — the targeted detection uplift.** The 09-01 run identified CAR's detection probability — pinned at
the model floor `d = 0.15` — as the single reason its published importation probability sat far below its
hazard rank, and called the divergence "the most important thing to understand about the table". S33 is
directly responsive: on 2026-08-14 CAR hosted a five-country cross-border consultation on BDBV risk (with
DRC, Republic of the Congo, South Sudan and Uganda) and "highlighted that a **mobile laboratory has been
deployed in Obo**, near the borders with the Democratic Republic of the Congo and South Sudan". **Obo is in
Haut-Mbomou** — the CAR prefecture facing exactly the Bas-Uélé / Haut-Uélé corridor that the 09-01 run's
V4 identified as CAR's new exposure. A diagnostic asset deployed *during this outbreak* at the corridor
this model itself flagged is a detection capability that 2024 self-reported SPAR scores cannot contain.

Mechanically the uplift is applied **after** the floor clip (otherwise it cannot move a floored country at
all) and to `d` **only** — not to the chain-recognition term `sv`, not to the control index. That is
deliberate and conservative in a specific way: it raises the probability that an importation into CAR is
*seen*, without crediting CAR with better transmission *control*, so `local_transmission` is unaffected by
it and CAR's high loc/imp ratio is preserved.

| neighbour | uplift | reason | `d` before → after |
|---|---|---|---|
| Central African Republic | **1.25** | named, deployed mobile laboratory at the named corridor (Obo) | 0.150 → **0.188** |
| South Sudan | 1.05 | participation in the same cross-border consultation; separately, CDC singles out South Sudan arrivals for designated-airport screening (S35) | 0.332 → **0.349** |
| Republic of the Congo | 1.05 | participation in the same cross-border consultation | 0.250 → **0.263** |
| all others | 1.00 | — | unchanged |

**The magnitudes are my judgment**, and the asymmetry is the point: a physical asset at the right place
earns 25%; attending a coordination meeting earns a token 5%. Removing the uplift entirely moves ANY
imported +4 from 0.251 to 0.245 (sensitivity, §4.6) — the uplift mostly *redistributes* rather than
raises, because κ is calibrated against Σᵢ wᵢ·d_effᵢ, so raising three countries' detection lowers κ and
the six un-uplifted countries edge down.

Resulting parameters:

| neighbour | C | S | A | **w** | d (pre) | uplift | **d** | R | q | sv | dEff |
|---|---|---|---|---|---|---|---|---|---|---|---|
| South Sudan | 0.222 | 2.21 | 0.010 | **0.501** | 0.332 | 1.05 | **0.349** | 0.64 | 0.24 | 0.68 | 0.43 |
| Central African Republic | 0.086 | 2.42 | 0.006 | **0.214** | 0.150 | 1.25 | **0.188** | 1.78 | 0.35 | 0.35 | 0.26 |
| Burundi | 0.052 | 2.42 | 0.010 | **0.136** | 0.264 | 1.00 | 0.264 | 0.68 | 0.25 | 0.57 | 0.34 |
| Rwanda | 0.111 | 1.00 | 0.022 | **0.133** | 0.537 | 1.00 | 0.537 | 0.51 | 0.21 | 0.63 | 0.58 |
| Republic of the Congo | 0.042 | 2.03 | 0.025 | **0.110** | 0.250 | 1.05 | **0.263** | 1.38 | 0.32 | 0.45 | 0.34 |
| Kenya | 0.029 | 1.21 | 0.030 | **0.065** | 0.578 | 1.00 | 0.578 | 0.39 | 0.19 | 0.80 | 0.63 |
| Tanzania | 0.031 | 1.00 | 0.012 | **0.043** | 0.449 | 1.00 | 0.449 | 0.69 | 0.25 | 0.58 | 0.51 |
| Angola | 0.013 | 1.61 | 0.018 | **0.039** | 0.478 | 1.00 | 0.478 | 0.99 | 0.29 | 0.78 | 0.57 |
| Zambia | 0.017 | 1.00 | 0.012 | **0.029** | 0.492 | 1.00 | 0.492 | 0.57 | 0.23 | 0.72 | 0.55 |

**Read the `w` column and the `dEff` column together.** On raw hazard CAR is **second** (w = 0.214, above
Rwanda's 0.133). On the *observable* event it is third, because its detection probability is still the
lowest of the nine (dEff = 0.26 against Rwanda's 0.58). The same evidence that raises CAR's true
importation risk lowers its probability of being seen. This is the S18 asymmetry, and V5 has narrowed the
gap without closing it.

### 4.4 Calibration of κ — the dominant driver of this week's change

Two routes to the pooled nine-neighbour *detected-appearance* rate per source confirmed case:

- **Route (ii), pooled zero-observation.** 6,616 source confirmed cases (DRC 6,604 − 8 at outbreak start,
  plus Uganda's 20), **zero** detected neighbour cases — a state re-verified by S34 one day before
  `forecast_date`. Jeffreys Gamma(0.5, n) mean **7.557 × 10⁻⁵**/case; 95th percentile 2.903 × 10⁻⁴;
  Hanley rule-of-three bound 4.534 × 10⁻⁴. **The denominator grew 6,112 → 6,616, pulling this mean down
  7.6%.**
- **Route (i), Uganda-corridor extrapolation.** Phase 1 (to 2026-06-21): 1,040 DRC source cases → 15
  detected importations = 1.442 × 10⁻²/case. Phase 2 (2026-06-21 → 2026-07-28, post-hardening): 2,394
  source cases → **0** importations, Jeffreys mean 2.089 × 10⁻⁴. Divided by the reference d_eff (0.782)
  and multiplied over Σ w·d_eff (0.5334) gives a pooled **1.424 × 10⁻⁴**/case.
- **Staleness-discounted blend.** The Uganda observation window has now been frozen for **exactly 42 days
  = one τ**, so `w_route_i = 0.5·exp(−1) = 0.1839` (was 0.217 at 35 days), `w_route_ii = 0.8161`. τ = 42 d
  from S21; the exponential form is a labelled structural prior with the principle from S23.

**Blended pooled rate 8.787 × 10⁻⁵/case → κ = 1.647 × 10⁻⁴ per unit weight** (was 9.41 × 10⁻⁵ and
1.82 × 10⁻⁴). The 6.6% fall in the pooled rate is the single largest contributor to this week's headline
move, and it decomposes cleanly: a larger zero-observation denominator (−7.6% on route (ii)) plus a deeper
staleness discount shifting weight away from the higher route-(i) estimate. **This is the correct response
to the evidence.** The rebound in DRC incidence is one week at +12% on a four-week damped projection;
another ~500 source cases with no neighbour case is a direct, repeated observation about the quantity being
estimated.

*Five independent readings of the same quantity, for scale:*

| reading | rate per source case | ratio to central |
|---|---|---|
| this model, controls-hold regime | 8.79 × 10⁻⁵ | 1.0× |
| **this model, regime mixture (published)** | **1.45 × 10⁻⁴** | **1.65×** |
| post-2018 filovirus era, Jeffreys on a 3,824-case zero | 1.31 × 10⁻⁴ | 1.5× |
| 2014–16 West Africa, *realised* (uncontrolled) | 3.02 × 10⁻⁴ | 3.4× |
| this outbreak, Uganda corridor phase 1 (pre-hardening) | 1.44 × 10⁻² | 164× |

The published central rate sits at **0.48× the realised 2014 uncontrolled rate** and **0.32× the
rule-of-three upper bound** — i.e. below an uncontrolled epidemic but comfortably above zero, which is
where a PHEIC-level outbreak with an activated regional response belongs.

**Modern precedent basket, eight outbreaks.** DRC N. Kivu/Ituri 2018–20 (3,470), Guinea 2021 (23), DRC
N. Kivu Feb–May 2021 (12), DRC Beni Oct–Dec 2021 (11), Uganda SVD 2022–23 (164), Rwanda Marburg 2024 (66),
Uganda SVD Jan–Apr 2025 (14), DRC Kasai/Bulape 2025 (64). **3,824 source cases, zero detected importations
into any of these nine countries.** Comparator only, never blended into κ — the control contexts differ
and this outbreak is already ~1.9× the size of the largest of them.

### 4.5 Three-regime control mixture — **V6**

| regime | weight | hazard multiplier |
|---|---|---|
| controls hold | **0.81** (was 0.80) | ×1 |
| partial erosion / new front | **0.17** (was 0.18) | ×4 |
| control collapse / major new corridor | 0.02 | ×8 |

Mean multiplier **1.64** (was 1.68). This is a **partial reversal** of last week's V6, and it is worth
being precise about why, because the superficial reading — incidence rebounded, so raise the erosion
weight — is wrong.

Last week's rise rested on two specific findings, and both have weakened:

- **(a) "a national decline coexisting with continued geographic expansion."** That was a genuinely
  distinctive diagnosis: a shrinking core focus alongside new peripheral introductions is exactly what the
  "new front" regime describes. It no longer applies — national incidence is not declining. What the data
  now show is a **plateau at a high level**, which is not diagnostic of anything about control quality.
- **(b) a new series maximum in `national_suspected_cases_in_isolation` (896 on 2026-08-28).** The load has
  come off its maximum: 851 at the anchor, seven-day mean 813.

And crucially: **the rebound is already priced through source pressure `N_w`, where it belongs.** The
regime multiplier is about *control quality and new corridors*, not case volume. Double-counting the
rebound by also raising the erosion weight would be exactly the error the 08-25 round warned against.

Against the reduction: WHO's risk posture is unchanged (bordering countries **high**, PHEIC in force), and
the "continued expansion into new health zones" language still stands. But the affected-province geography
has **not** been revised upward since 2026-08-28 — there is no *new* expansion evidence this week — while
the zero-neighbour-case state has held through another ~500 source cases and regional preparedness is
demonstrably stronger (V5, S33). On balance a one-point reduction. It remains the model's largest single
lever: §4.6 puts ANY +4 at 0.244 (w = 0.15) to 0.282 (w = 0.25).

### 4.6 From hazard to the two events, and sensitivity

Per importation event: prompt detection and confirmation with probability `d_i`; the event sparks ≥1 onward
generation with probability `q_i`; a sparked chain is recognised within D weeks with probability `g_i(D)`.
Summing over forecast weeks w ≥ 0 and pipeline weeks w ∈ {−1, −2} (the latter conditioned on having
escaped surfacing by the anchor), inside each (regime, bootstrap replicate) cell:

`P_imported(k|r,e) = 1 − exp(−Σ_w m_w(e)·μ_r·F_i(w,k))`, `P_local(k|r,e) = 1 − exp(−Σ_w m_w(e)·μ_r·L_i(w,k))`

with `L ≤ F` by construction in both branches, so `local ≤ imported` and both are non-decreasing in k
inside every cell and therefore after averaging. Expected importation *events* into the nine over the
window: **0.583** under "controls hold", **0.961** under the regime mixture. (That an expected event count
near 1 yields an aggregate detection probability of only 0.25 is the detection filter doing its work — the
weight is concentrated in South Sudan and CAR, whose dEff are 0.43 and 0.26.)

**Sensitivity on `ANY_NEIGHBOUR imported_case` +4:**

| variant | ANY imp +4 |
|---|---|
| **published (V4 ensemble)** | **0.251** |
| point projection, no V4 ensemble | 0.251 |
| erosion weight 0.15 (two rounds ago) | 0.244 |
| erosion weight 0.18 (last week's V6) | 0.255 |
| erosion weight 0.25 | 0.282 |
| no V3 bias correction | 0.263 |
| full-strength V3 bias correction | 0.240 |
| no V5 detection uplift | 0.245 |
| naive 6/7 pro-rate instead of V2 | 0.255 |
| **flat at the nowcast rate (82.4/day) — if the rebound is the trend** | **0.280** |
| source pressure −25% / +25% | 0.206 / 0.294 |

---

## 5. Per-neighbour assessment and probabilities

Cumulative `imported_case` / `local_transmission`, +1 → +4 (as emitted):

| neighbour | imp +1 | +2 | +3 | **+4** | loc +1 | +2 | +3 | **+4** |
|---|---|---|---|---|---|---|---|---|
| **South Sudan** | 0.03 | 0.06 | 0.08 | **0.11** | 0.01 | 0.01 | 0.02 | **0.03** |
| **Rwanda** | 0.01 | 0.02 | 0.03 | **0.04** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Central African Republic** | 0.01 | 0.02 | 0.02 | **0.03** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Burundi** | 0.01 | 0.01 | 0.02 | **0.03** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Republic of the Congo** | 0.01 | 0.01 | 0.02 | **0.02** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Kenya** | 0.01 | 0.01 | 0.02 | **0.02** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Tanzania** | 0.01 | 0.01 | 0.01 | **0.01** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Zambia** | 0.01 | 0.01 | 0.01 | **0.01** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Angola** | 0.01 | 0.01 | 0.01 | **0.01** | 0.01 | 0.01 | 0.01 | **0.01** |
| **ANY_NEIGHBOUR** | 0.07 | 0.14 | 0.20 | **0.25** | 0.01 | 0.03 | 0.05 | **0.06** |

Because these are rare events, most values collapse onto the 0.01 floor at 2 dp. The unrounded model
values are documented so the ranking is not lost:

| unrounded, +4 | imported_case | local_transmission | loc/imp |
|---|---|---|---|
| South Sudan | 0.1079 | 0.0282 | 0.261 |
| Rwanda | 0.0417 | 0.0059 | 0.142 |
| Central African Republic | 0.0302 | 0.0098 | **0.323** |
| Burundi | 0.0251 | 0.0069 | 0.275 |
| Kenya | 0.0223 | 0.0031 | 0.141 |
| Republic of the Congo | 0.0206 | 0.0058 | 0.283 |
| Angola | 0.0121 | 0.0029 | 0.242 |
| Tanzania | 0.0120 | 0.0021 | 0.173 |
| Zambia | 0.0089 | 0.0016 | 0.179 |

*Magnitude check against S15.* GLEAM put most African countries outside the affected region below **5%**
short-term importation probability in the uncontrolled 2014 epidemic. Eight of the nine here sit at or
below 4.2% at +4; the one above (South Sudan, 0.11) is the country with two affected provinces on its
border — the analogue of the countries GLEAM did *not* place in that bracket.

**South Sudan — highest, 0.11 by +4 (was 0.11).**
*Proximity:* the only neighbour abutting **two** of the six affected provinces — Ituri, which carries 28 of
the 60 affected health zones, and Haut-Uélé (S30). Ituri's Aru territory faces Morobo/Kajo-Keji;
Haut-Uélé faces Ezo/Yambio/Tambura.
*Corridor:* Congolese refugee, trade and healthcare movement across a conflict-affected border. Traffic is
an order of magnitude below the Uganda corridor (S8 ratio 0.145, and DRC-side roads are worse), which is
why `C` = 0.222 rather than 1.0 — but porosity multiplies 2.21× of that back: SPAR C11 = 27 is the
second-lowest PoE score in the set, and S6 places South Sudan in WHO's Priority One tier. WHO names it "of
particular concern for importation", compounded by "high humanitarian needs, population displacement,
insecurity".
*Countervailing:* detection is the binding constraint on the *observable* event — 0.229 expected
importation events translate into only 0.11 because `d` = 0.35 (up from 0.33 on V5). Its allocation weight
(0.501) is 2.3× the next country's. Independently, CDC now requires arrivals from South Sudan to enter the
US only through designated airports for enhanced screening (S35) — a *US-side* measure, but it is a second
authority independently ranking South Sudan alongside Uganda as the corridor to watch.
*Local transmission:* the only neighbour clearing the floor at 2 dp (0.03), driven by hazard volume rather
than weak control (SPAR gives it a mid-range control index, R = 0.64).
*Movement this week:* the V5 detection uplift and the 8-day +1 window roughly offset the fall in κ, leaving
it flat at 0.11 — the only neighbour that did not move.

**Rwanda — 0.04 by +4 (was 0.05).**
*Corridor:* by raw volume still the region's largest cross-border flow (20,000–50,000 crossings/day at
Goma–Gisenyi, S9).
*Proximity:* North Kivu is an affected province (15 of 34 health zones), but the health zones WHO names are
**Biena, Manguredjipa and Mutwanga** — the Beni/Lubero/Rwenzori belt, roughly 250–350 road-km north of
Goma. Under an effective-distance view (S20, S27) what matters is flow *to the source of infection*, and
the enormous Goma–Gisenyi flow is not currently pointed at it. South Kivu contributes one health zone.
*Countervailing:* Rwanda's control posture is among the strongest of the nine (SPAR C11 = 67, readiness
multiplier 1.05 from its documented cross-border MoUs). WHO's list of countries "of particular concern"
names Uganda, CAR and South Sudan — **not** Rwanda.
*Precedent:* Rwanda recorded **zero** importations across the entire 2018–20 Kivu outbreak (S12) despite
Goma itself reporting cases; and in 2024 its **own** Marburg outbreak reached **Rubavu**, the district
facing Goma, and exported **nothing** into DRC (S25). The busiest corridor in the region has failed to
carry a filovirus in *both* directions inside two years.
*Detection:* high (`d` = 0.54), so an importation would very likely be *caught* — its `imported_case`
stays second-highest despite its hazard ranking fourth, while `local_transmission` sits at the floor. It
receives no V5 uplift, so it absorbs the full fall in κ.

**Central African Republic — 0.03 by +4 (unchanged at 2 dp; the detection gap narrows for the first time).**
*Proximity:* **Bas-Uélé** (3 of 11 health zones affected, incl. Ganga and Viadana) borders CAR's Mbomou /
Haut-Mbomou prefectures. Its allocation weight (0.214) is **second of the nine**, above Rwanda's.
*Corroboration:* WHO names CAR alongside South Sudan as "of particular concern for importation", with risk
"further compounded by high humanitarian needs, population displacement, insecurity and underlying
limitations in health-system capacity".
*Porosity and preparedness — this is what changed:* SPAR C11 = 20, tied for the weakest PoE score in the
set, and S6 records "negligible" preparedness funding to CAR in 2018–20; `S` = 2.42, the joint-highest
porosity multiplier. But CAR has now deployed a **mobile laboratory at Obo**, in Haut-Mbomou, facing
exactly this corridor, and hosted a five-country cross-border consultation (S33). V5 lifts `d` off the
floor for the first time in this forecast series, 0.150 → 0.188, and dEff 0.23 → 0.26.
*Why the published number still moves so little:* detection is still the lowest of the nine. **CAR remains
the clearest case where the true risk and the observable risk diverge**: second on hazard, third on
detected importation, and the **highest local-to-imported ratio of the nine (0.323**, down from 0.378 —
the uplift acts on `d` but not on `sv`, so it shifts weight from late cluster-detection toward prompt
index-case detection, which is precisely the intended effect). An importation into CAR is still the one
most likely to be found late, as a cluster rather than as an index case — just less so than last week.

**Burundi — 0.03 by +4 (was 0.03).**
*Corridor:* the Uvira–Gatumba crossing carries dense daily trade traffic and Bujumbura sits ~20 km from
the DRC border.
*Proximity:* South Kivu is an affected province, but with **one** of 34 health zones, unnamed. Enough to
keep Burundi above the far countries, not enough to lift it further.
*Porosity:* SPAR C11 = 20, the weakest PoE score in the set, and WHO Priority One in 2018–20 (S6), giving
it the third-highest allocation weight (0.136).
*Detection:* it ranks fourth on `imported_case` despite ranking third on hazard, because its detection
(0.26) is less than half Rwanda's. It received no V5 uplift — Burundi was not among the five countries at
the CAR consultation — which is the main reason it now sits level with CAR at 2 dp rather than below it.

**Republic of the Congo — 0.02 by +4 (was 0.02).**
*Proximity:* **Tshopo** (7 of 23 health zones) contains Kisangani, the head of navigation on the Congo
River and the corridor toward Kinshasa–Brazzaville. S19's finding that 72.4% of air passengers from the
eastern DRC airports end their journey **inside the DRC, primarily in Kinshasa**, is how that exposure
would switch on.
*Porosity and preparedness:* SPAR C11 = 33 and "negligible" 2018–20 preparedness funding (S6); its control
index is the second-weakest of the nine (R = 1.38 → q = 0.32), so its loc/imp ratio (0.283) is
second-highest. It took part in the CAR cross-border consultation (S33) and receives the token 1.05 uplift.

**Kenya — 0.02 by +4 (was 0.02).**
*Corridor:* no DRC land border. Its land route is Uganda-mediated and that route is now formally closed —
Uganda is 79 days case-free with 0 contacts under follow-up and its outbreak declared over. What remains is
essentially the Nairobi air hub, and S19 confirms Nairobi as the single most frequent destination from the
Beni/Bunia/Goma/Kigali airport set — which is why Kenya carries the largest `A_i` (0.030), **46% of its
total weight**.
*Countervailing:* the highest detection (0.58) and strongest control (R = 0.39) of the nine, so it is the
clearest case where the probability of *detecting* an importation far exceeds the probability of a chain
(loc/imp = 0.141, joint-lowest).
*One thing to watch:* CDC's ban on commercial boarding to US destinations for anyone in the DRC within 21
days (S35) could, per S10's displacement logic, push routings through regional hubs — Nairobi first among
them. That is speculative, it is not evidence about BDBV movement, and no parameter is moved for it. It is
listed in §7 instead.

**Tanzania — 0.01 / Angola — 0.01 / Zambia — 0.01 by +4 (all unchanged).**
*Corridors:* Tanzania's DRC border is Lake Tanganyika (Kalemie–Kigoma boat traffic); S7 is why its
detection (0.45) sits below its self-reported capacity — 12 of 20 Kigoma PoEs are unofficial. Kasumbalesa
(Zambia) is a very high-volume trucking corridor (500–700 trucks/day, S11) and Angola's Kasai/Kwango
borders are porous (SPAR C11 = 47). But **none of Tanganyika, Haut-Katanga, Kasai or Kwango appears in
WHO's affected-province list**, and the outbreak's geographic centre of gravity remains the Ituri /
North Kivu / Uélé axis. All three rest on the floor and are held above zero mainly by the air term.

---

## 6. `ANY_NEIGHBOUR`

`ANY = 1 − ∏ᵢ(1 − pᵢ)` evaluated on the **unrounded** per-country probabilities, then clamped into
`[maxᵢ pᵢ, Σᵢ pᵢ]` of the published 2-dp values.

| event | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| `imported_case` | 0.07 | 0.14 | 0.20 | **0.25** |
| bounds `[max, Σ]` | [0.03, 0.11] | [0.06, 0.16] | [0.08, 0.22] | [0.11, 0.28] |
| `local_transmission` | 0.01 | 0.03 | 0.05 | **0.06** |
| bounds `[max, Σ]` | [0.01, 0.09] | [0.01, 0.09] | [0.02, 0.10] | [0.03, 0.11] |

**The independence assumption, stated.** Approximate independence across neighbours is what the task
specifies. It is not literally true — a regional surge, a control collapse, or a westward shift of the
front would raise several countries together. The model quantifies exactly that: aggregating *within* each
control regime and then mixing (the regime-correlated counterpart) gives **0.235** at +4 rather than the
independence value 0.251, so the correlation-induced overstatement is about **0.016**, just inside the 2-dp
rounding. Both are printed by the model script, at all four horizons and for both events.

Note also that `ANY` cannot be reproduced from the *published* column: with eight or nine of nine values
resting on the 0.01 rounding floor, naive independence over the published figures reads 0.105 for
`local_transmission` +4 against a true 0.065. The floor is an artefact of two-decimal reporting, not a
probability. The independent self-check therefore tests the specification's `max ≤ ANY ≤ Σ` bound as a hard
constraint, plus a **floor-free** lower bound (independence over only the countries clearing the floor),
and reports the naive figure for information.

### 6.1 The alternative frame (§2.1), computed but not published

If Uganda is reclassified out of the source set on its end-of-outbreak declaration, sources = DRC alone,
Uganda enters as a neighbour at the reference corridor (`C` = 1.0) and **Kenya leaves the set** (it borders
Uganda, not DRC). κ is deliberately *not* re-derived over the enlarged target set — doing so would spread a
rate calibrated on the nine countries' zero count across a weight base that nearly doubles, mechanically
diluting the other eight. Instead the eight shared neighbours keep their published values and Uganda is
priced off route (i)'s **own** direct estimate (κ_UG = 2.670 × 10⁻⁴, from Uganda's realised phase-2 record
of zero importations across 2,394 DRC source cases):

| alt-frame neighbour | imp +1 | +2 | +3 | **+4** |
|---|---|---|---|---|
| **Uganda** | 0.17 | 0.30 | 0.39 | **0.46** |
| South Sudan | 0.03 | 0.06 | 0.08 | 0.11 |
| Rwanda | 0.01 | 0.02 | 0.03 | 0.04 |
| *(others unchanged; Kenya removed)* | | | | |
| **ANY_NEIGHBOUR (alt)** | 0.23 | 0.39 | 0.50 | **0.59** |

**Read Uganda's 0.46 with care** — it is the most extrapolated number produced anywhere in this run. It
applies a Jeffreys-mean rate estimated from a *zero* count over 2,394 source cases forward across a window
carrying ~2,050 source cases, and multiplies by the 1.64 regime factor. The maximum-likelihood reading of
the same evidence is 0, and the declaration itself is direct evidence that the corridor has stopped
carrying the virus. It is published here as a scenario precisely because it is not robust enough to publish
as a forecast — but it establishes the order of magnitude of what the frame decision is worth: the
aggregate more than doubles, 0.25 → 0.59.

---

## 7. Leading indicators to watch

1. **Whether the rebound is a blip or the trend.** This is now the top item. The nowcast week (577,
   82.4/day) sits above the projection's own first week (581 over 8 days = 72.6/day). If incidence simply
   holds at 82.4/day, ANY `imported_case` +4 is **0.28** rather than 0.25; at −25% it is 0.21. The value to
   watch is the **2026-09-13 Sunday cumulative**, which also closes this run's +1 window and will be the
   first full week to test the day-of-week nowcast against a realised value.
2. **Whether the day-of-week factor holds.** V2 rests on it, and it is now a standing part of the method
   whenever the anchor is not a Sunday. Re-estimating it each week is cheap; a Sunday factor drifting toward
   1.0 (reporting becoming uniform) would remove the correction, and a deepening one would enlarge it. The
   naive-pro-rate sensitivity spans 0.251 → 0.255, so the exposure is small but the diagnostic value is
   high.
3. **`national_suspected_cases_in_isolation`** — 851 at the anchor, series maximum 896 on 2026-08-28,
   seven-day mean 813. This is the model's single most informative surveillance-side indicator. A sustained
   run back above 880 alongside the incidence rebound would justify reversing V6 and then some; a fall into
   the 600s would justify going further down.
4. **The two suspected-case columns, which are the only in-repo indicators still stale.**
   `national_suspected_cases_under_investigation` last reads **14,673 on 2026-08-05** in the combined CSV
   (34 days before `forecast_date`), and the mirror's own last value is 13,393 on 2026-08-04;
   `national_cumulative_suspected_cases` last reads 1,282 on 2026-08-08 (31 days). Their return is the
   cleanest in-repo read on whether geographic reach is still widening — the question WHO has answered only
   qualitatively.
5. **The affected-province list.** `C_i` rests on it and it has now been static for eleven days. Any
   addition — particularly **Bas-Uélé growing beyond three health zones** (CAR), **Tanganyika** (Tanzania,
   Zambia), or **South Kivu beyond one zone** (Burundi, Rwanda) — should move the corresponding `C`
   immediately. A named health zone in Rutshuru or Nyiragongo would restore Rwanda to the top two at once.
   Equally: DON616 is now eleven days old, and the *absence* of an update is itself becoming information —
   a newer DON that still lists six provinces would justify a further cut to the erosion weight.
6. **Data integrity of the INSP feed.** The fault rate went from nine of the last nineteen rows to **zero**,
   and the mirror caught up from 08-28 to the anchor. That is the single biggest quality improvement of the
   series, and it should be monitored for regression: watch whether the mirror's `latest_date` keeps pace
   with the combined CSV, and re-run the §1a coherence audit every round.
7. **Uganda's status in the repository.** The dashboard has been frozen for six weeks and the staleness
   discount has now reached exactly one τ, where it will keep decaying. A resumed feed, even showing
   nothing new, resets the discount and raises the blend back toward 50/50. A **new Uganda case** would
   reverse the declaration and invalidate the §4.4 phase-2 calibration outright.
8. **Any confirmed case in a neighbour.** The first detected importation anywhere sets `ANY_NEIGHBOUR
   imported_case` to 1.0 and moves the whole question to `local_transmission`. Given §4.3, the country most
   likely to *have* one without it yet being detected is still CAR — though less so than last week.
9. **Border-measure changes, in both directions.** Per S10 a closure *displaces* flow to less-monitored
   routes, and per S27 the whole apparatus of travel restriction bought only ~20% relative risk reduction in
   2014. Two live items: CDC's commercial-boarding ban for anyone in the DRC within 21 days (S35), whose
   displacement effect would land on regional hubs — Nairobi first; and any hardening on the South Sudan
   and Uélé corridors, which can raise the undetected share while lowering the detected count.
10. **Further targeted diagnostic deployments.** V5 is the first time this model has moved a detection
    parameter on a specific deployed asset. More such deployments — a second mobile lab, a new BDBV testing
    site on the Aru–Morobo or Uvira–Gatumba axis — would move `d` again, and would *raise* published
    `imported_case` for the recipient while lowering the pooled κ for everyone else.

---

## 8. Material revisions vs the 2026-09-01 prior

`ANY_NEIGHBOUR imported_case` at +4 goes **0.27 → 0.25**; +3 0.21 → 0.20; +2 0.14 → 0.14; +1 0.07 → 0.07.
`local_transmission` +4 goes 0.07 → 0.06. **South Sudan holds at 0.11**; Rwanda **0.05 → 0.04**; CAR,
Burundi, Republic of the Congo, Kenya, Tanzania, Zambia and Angola all **unchanged at 2 dp**. The ranking
is unchanged. This is the most stable round of the series so far, which is itself worth noting after five
rounds of large moves.

| # | Revision | Effect on ANY imp +4 |
|---|---|---|
| **V1** | **The INSP feed is repaired and the anchor is doubly pathed (§1.1).** No de-transposition is applied for the first time in six rounds; the coherence audit finds no violations; all 17 of last week's reconstructed values — including the anchor value that run had to *infer* — are confirmed exactly; the mirror caught up from 08-28 to the anchor on all four indicators | 0 on the numbers; **retires the largest data uncertainty of the series** |
| **V2** | **Day-of-week completion factor for the partial anchor week (§4.1), warrant S31.** Sunday is the low reporting day (0.863–0.882 across three windows) and it is the missing day, so Mon–Sat carries 0.8740 of a week, not 6/7 = 0.8571. Week ending 09-06 nowcasts to **577**, not 588. **The two-week decline is broken by a +11.8% rebound** | **−0.004** vs the naive pro-rate; the rebound itself is the largest upward pressure of the round |
| **V3** | **Back-test extended to six points (§4.1).** The 09-01 run under-projected (511 vs 577, ratio 0.886), the second under of six. Geometric mean 1.171 → **1.118**; half-strength factor 0.935 → **0.946**. Nowcast-free cross-check gives ratio 0.869, same sign | **+0.002** (a weaker correction than last week's) |
| **V4** | **Source-pressure uncertainty propagated by parametric bootstrap (§4.1), warrant S32.** 4,000 NB replicates (φ = 3.61), each refitted; 90% interval on the four-week total **[1,708, 2,456]**. The Jensen correction is **< 0.1%** because P ≈ λ at these hazards — an honest null result, and now a known one | **0.000**; supplies the interval, not a shift |
| **V5** | **Targeted detection uplift (§4.3), source S33.** CAR's mobile laboratory at **Obo** (Haut-Mbomou, facing the Bas-Uélé/Haut-Uélé corridor) lifts its `d` off the model floor for the first time, 0.150 → 0.188; South Sudan and Republic of the Congo get a token 1.05 for consultation participation. Applied post-clip and to `d` only, so `local_transmission` is untouched and CAR's loc/imp falls 0.378 → 0.323 | **+0.006**, and it *redistributes*: the three uplifted countries up, the six others slightly down as κ falls |
| **V6** | **Erosion regime weight 0.18 → 0.17 (§4.5), a partial reversal.** Both of last week's specific bases have weakened — national incidence is no longer declining (so "shrinking core + new fronts" is no longer the distinctive reading, and the rebound belongs in `N_w`, not here), and isolation load is off its 896 maximum. Geography unrevised since 08-28; another ~500 source cases with no neighbour case; regional preparedness stronger. Mean multiplier 1.68 → **1.64** | **−0.004** |

Also, and dominant: **the pooled calibration fell 6.6%** (9.41 → 8.79 × 10⁻⁵/case). The zero-observation
denominator grew 6,112 → **6,616**, pulling route (ii)'s mean down 7.6%; and the staleness discount reached
exactly one τ (w_route_i 0.217 → **0.184**), shifting weight away from the higher route-(i) estimate.
Together these are worth about **−0.02** on ANY +4 and are the reason the aggregate falls in a week when
incidence rose.

Four things did **not** change: the neighbour set (§2.2), the `C_i` land-corridor vector and the affected-
province geography behind it, the `A_i` air vector and its 11.4% share (deliberately — see §4.2 on the US
medevac), and the `R`/`q` anchor on Uganda's realised 5/15.

---

## 9. Key uncertainties

- **The projection is below the most recent observation, and that is the biggest single judgment in this
  round.** The five-week fit reads −2.2%/week and projects 70.7/day, against 73.7/day realised in the last
  full week and 82.4/day nowcast in the current one. Three of the five fit points predate the rebound, and
  the damping is designed to flatten rather than compound a fitted decline — but the net effect is a
  projection that the newest data already contradict. If the rebound is the trend, ANY +4 is **0.28**; if
  the decline resumes at −10%/week it is about **0.22**. I have kept the fit rather than overriding it
  because one week is one week and the 08-11 round is a live reminder that a partial read can mislead
  badly — but a second rising week should move the level, not just the fit.
- **The frame (§2.1) remains the largest structural uncertainty, and this is the second round it has been
  live.** The Uganda arm has been declared over (S34, 25 August). The published CSV keeps the specified
  `DRC;Uganda` frame because the repository — the designated source of outbreak data — carries no
  declaration and the task enumerates the nine-country set. But under the alternative frame the correct
  target set is **Uganda plus eight** (Kenya drops out), Uganda is the highest-risk member by a wide
  margin, and the aggregate more than doubles to ~0.59 at +4 (§6.1). **Nothing in the published CSV covers
  that scenario.**
- **V2's completion factor is estimated from the same series it corrects.** The day-of-week factors come
  from 47 daily increments of this outbreak's own reporting, so a change in reporting practice would be
  absorbed into the "effect" rather than detected. S31's finding that the effect is stable over time is
  reassuring but is about English GP consultations, not INSP situation reports. The exposure is small
  (0.251 vs 0.255 for the naive alternative) and the direction is defensible — the missing day is
  demonstrably the low one in all three windows — but it is a correction fitted on n = 21–47.
- **V5's magnitudes are my judgment, and detection now carries even more of the ordering.** A 1.25 uplift
  for a deployed mobile laboratory and 1.05 for meeting attendance are not derived from anything; they are
  calibrated only by the constraint that a physical asset should count for several times more than a
  meeting. Underlying `d_i` still derives from **self-reported** WHO e-SPAR scores. If CAR's true detection
  is weaker than SPAR + uplift implies, its published 0.03 is too high and its true hazard rank (second) is
  the number that matters; if stronger, the reverse.
- **V4 delivered a null result, and that is worth stating plainly rather than burying.** The parametric
  bootstrap was implemented to correct a concavity bias that turns out to be under 0.1% at these
  probability levels. The work is not wasted — it produces the 90% interval and it establishes that the
  point projection is adequate here — but anyone reading V4 as a material improvement to the central
  estimate would be over-reading it. It would matter if the probabilities were an order of magnitude
  larger, e.g. for Uganda in the alternative frame (§6.1), where the Jensen term reaches ~0.24%.
- **`local_transmission` may still be too low.** The 2014 precedent implies ~50% of introductions produced
  onward generations against this model's 14–32%; S17's 0-of-2 in a prepared Uganda implies less. If the
  neighbour that receives an importation is one of the weak-control pair (CAR at loc/imp 0.323, Republic of
  the Congo at 0.283), the 2014 figure is the better guide and these values are roughly half what they
  should be. S18's "susceptible to substantial outbreaks but at lower risk of introductions" is a direct
  warning that the small number here belongs to the importation step, not to the consequence.
- **Rounding destroys most of the `local_transmission` ranking** — eight of nine values sit on the 0.01
  floor at 2 dp, and CAR and Burundi are now tied with Rwanda and Republic of the Congo on
  `imported_case` +4 at 0.03/0.02 where the unrounded values differ by 20%. The unrounded table in §5 is
  the usable ordering, and it is **not** the `imported_case` ordering.
- **τ = 42 d and the exponential staleness form remain a labelled structural prior**, and the discount has
  now reached exactly one τ, so its influence will keep shrinking whatever happens. The defensible range
  spans ANY +4 = **0.23** (τ = 21 d, w_route_i 0.068), through 0.251 published (τ = 42 d, w_route_i 0.184),
  to **0.30** (no discount at all, the 50/50 blend); dropping route (i) entirely gives 0.22. One standing
  tension: the WHO declaration
  substantively *confirms* Uganda recorded no further cases through 25 August, which argues the frozen
  observation is not stale in substance. Applying that would raise route (i)'s weight while simultaneously
  lowering its level (a larger phase-2 denominator), so the net effect is small and ambiguous; the
  in-repo-only computation is kept as the headline for data discipline.
- **The zero-neighbour-case state is now verified from two authorities but is still a web-sourced input.**
  The repository contains no neighbour-country data at all, so route (ii)'s zero numerator cannot be
  established in-repo. S30 (WHO, 2026-08-28) and S34 (ECDC, 2026-09-07) agree, and the state is a
  *negative* one that would be widely reported if it changed — but it is not an in-repo datum and is
  flagged as such.
- **Structural priors, labelled as such:** the `A_i` air vector and its 11.4% share; the exponential
  staleness form and τ; the three regime multipliers (×1, ×4, ×8) and their weights; the V5 uplift
  magnitudes; the 0.93 damping factor and 1.45 growth cap; the half-strength choice for V3; the
  `E_READY` readiness multipliers; and the 0.01 reporting floor. None of these is derived from
  current-outbreak data.

---

## 10. Self-check

`scripts/spread_forecast_selfcheck_2026-09-08.py` re-derives every expectation from the specification and
from `data/processed/` **without importing the model**, so a shared bug cannot pass unnoticed. **898
checks passed, 0 failed:**

- header matches the specified column list exactly; **80 rows**; **8 rows per neighbour + 8 `ANY_NEIGHBOUR`**
- horizon dates independently re-derived as the next four Sundays on/after `forecast_date` (2026-09-13,
  09-20, 09-27, 10-04); `days_from_anchor` = **8/15/22/29**, each re-checked against the anchor
- anchor is the newest dated confirmed-case row in `DRC_numerical_data_daily.csv` and precedes `forecast_date`
- `forecast_date`, `anchor_date` and `source_countries` correct on every row; every probability written to
  exactly 2 dp
- country set is exactly the nine neighbours plus the aggregate; **DRC, Democratic Republic of the Congo,
  Uganda, France, Germany, United States and Sudan all confirmed absent** as `neighbour_country`
- every probability ∈ [0,1] and strictly interior — no 0.00 and no 1.00 anywhere
- non-decreasing across +1 → +4 for every neighbour and event, aggregate included
- `local_transmission ≤ imported_case` at every neighbour × horizon
- `maxᵢ pᵢ ≤ ANY ≤ Σᵢ pᵢ` for both events at all four horizons, plus a floor-free independence lower bound

`scripts/spread_forecast_evidence_2026-09-08.py` additionally runs **40 checks, 0 failed**: the coherence
audit that would catch a column fault, the 17-value out-of-sample verification of last week's
reconstructions, the doubly-pathed anchor, the horizon derivation, the day-of-week factor's stability
across three windows, the six-point back-test with and without the nowcast, the ensemble's containment of
the point projection, and the Uganda in-repo record including the realised 5/15 that anchors `R`.
