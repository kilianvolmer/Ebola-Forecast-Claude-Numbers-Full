# Cross-border spillover forecast — 2026 Bundibugyo virus (BDBV) outbreak

**forecast_date:** 2026-09-15 (Tuesday, run context)
**anchor_date:** 2026-09-12 (Saturday) — newest DRC date in `data/processed/`
**anchor value:** DRC cumulative **7,200 laboratory-confirmed cases**, 3,475 confirmed deaths (CFR 48.3%).
Unlike last week the anchor row is **single-pathed** — the per-column mirror stops two days short, at
2026-09-10 (§1.1)
**source (affected) countries:** `DRC;Uganda`
**forecast targets:** the nine land-border neighbours of DRC ∪ Uganda, minus the affected countries

**outputs**
- forecast CSV: `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/spread/2026-09-15_full.csv` (80 rows)
- model script: `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/spread/2026-09-15_spillover_model.py`
- model input (country capacity): `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/spread/2026-08-04_spar_capacities.json` (WHO e-SPAR 2024, unchanged — reused)
- evidence / validation: `/home/user/Ebola-Forecast-Claude-Numbers-Full/scripts/spread_forecast_evidence_2026-09-15.py` (53 checks, 0 failed)
- independent CSV self-check: `/home/user/Ebola-Forecast-Claude-Numbers-Full/scripts/spread_forecast_selfcheck_2026-09-15.py` (909 checks, 0 failed)

**prior:** `reasoning/2026-09-08_spread-forecast-full.md` + `forecasts/spread/2026-09-08_full.csv` +
`forecasts/spread/2026-09-08_spillover_model.py`. Read and used as a prior only; §8 documents the six
material revisions. The architecture is retained unchanged.

**headline:** `ANY_NEIGHBOUR imported_case` at +4 goes **0.25 → 0.26**, and one rank changes: **Rwanda
overtakes the Central African Republic and Burundi to become the second-highest neighbour on
`imported_case`, 0.04 → 0.05**. Three things deserve to be read together. First, **the epidemic's "turn"
is definitively gone**: the week ending 2026-09-06 closed at **586**, above the 577 the 09-08 run nowcast,
and the current week nowcasts to **589** — two consecutive weeks of a high plateau, not a decline.
Second, **the front has moved south**: WHO DON 2026-DON617 (2026-09-10) adds one health zone, **Kayna in
North Kivu**, in Lubero territory about 210 road-km from Goma against 250–350 km for the previously named
zones — the first time in this forecast series that active transmission has moved *toward* the region's
largest cross-border flow. Third — and this is the subtle point — **the aggregate rises even though the
expected number of importation events falls**. Expected events into the nine go 0.961 → **0.942**; what
rose is the probability that an event would be *seen*, because Σᵢ wᵢ·dEffᵢ went 0.533 → **0.570** on a
newly sourced regional detection programme (§4.3). This week's increase is a visibility effect, not a
hazard effect, and §5 says so for each country.

---

## 1. Evidence base

### 1.1 In-repo outbreak data — the source of every case, death and incidence figure

**DRC** — `data/processed/DRC_numerical_data_daily.csv` (113 dated confirmed-case rows,
2026-05-14 → 2026-09-12). Provenance in `DRC_numerical_data_daily_metadata.json`: INSP situation reports,
mirrored per-indicator via `https://github.com/INRB-UMIE/BDBV2026-Data` and, for days the mirror has not
absorbed, scraped directly from the INSP post grid.

**V1 — the column-transposition problem stays fixed; a narrower fault appears; the anchor loses its second
path.** Last week's headline was that six rounds of mis-assigned columns had been repaired *and* that the
anchor was carried by two independent in-repo paths. Half of that survives. The coherence audit
(`scripts/spread_forecast_evidence_2026-09-15.py` §1) finds nothing:

| audit | result |
|---|---|
| cumulative confirmed / deaths / recovered monotone non-decreasing | **no violations** (113 / 113 / 95 rows) |
| `deaths ≤ confirmed` on every shared row | **pass** |
| `recovered ≤ confirmed` on every shared row | **pass** |
| implied CFR within (0.40, 0.52) on all 42 rows from 2026-08-01 | **pass** (min 0.442, max 0.486) |

`DETRANSPOSED` is empty for the second round running. But two things did change, and both are the kind of
regression that indicator 6 of last week's watch-list named:

**(a) An extraction fault at the anchor itself.** The metadata's `insp_fallback` block — the record of the
scrape that produced the anchor row — reads:

```
date 2026-09-12, sitrep 121, https://insp.cd/sitrep-n121-mvebdb-12-09-2026/
values: confirmed 7200, deaths 3475, recovered 7
```

`recovered = 7` against **1,671 on 2026-09-10** is not a plausible value; it is a grid mis-read. **The
combined CSV correctly excluded it** — the recovered cell is blank on both 2026-09-11 and 2026-09-12 — so
the fault never reached any series this model uses. That is the pipeline working. It is recorded because
it shows the extraction is still capable of producing a nonsense number, and because it means the anchor
sitrep's *other* two values rest on the same read that got the third one wrong.

**(b) The anchor is single-pathed again.** The mirror's `latest_date` is **2026-09-10** on all four live
indicators. Where it does reach, it agrees with the combined CSV exactly:

| mirror column | latest_date | latest_value | combined CSV at that date |
|---|---|---|---|
| `national_cumulative_confirmed_cases` | 2026-09-10 | 7,022 | **7,022** |
| `national_cumulative_confirmed_deaths` | 2026-09-10 | 3,398 | **3,398** |
| `national_cumulative_recovered_cases` | 2026-09-10 | 1,671 | **1,671** |
| `national_suspected_cases_in_isolation` | 2026-09-10 | 837 | **837** |

So the **last doubly-pathed row is 2026-09-10**, two days before the anchor, and the anchor's 7,200 / 3,475
rests on the INSP fallback path alone. Out of sample, the **09-08 run's anchor (2026-09-05 = 6,604 /
3,175) is unchanged** in this week's file — one more confirmation that the repaired series is stable.

*Weekly confirmed incidence.* Week-endings are Sundays (verified: 2026-08-16, 08-23, 08-30 and 09-06 are
all present and all Sundays). The anchor is a **Saturday**, so the week ending 2026-09-13 is six-sevenths
observed and is nowcast — see §4.1.

| week ending (Sunday) | 07-26 | 08-02 | 08-09 | 08-16 | 08-23 | 08-30 | 09-06 | **09-13** |
|---|---|---|---|---|---|---|---|---|
| new confirmed | 839* | 540 | 579 | 640 | 563 | 516 | **586** | **589 (nowcast)** |
| per day | 119.9 | 77.1 | 82.7 | 91.4 | 80.4 | 73.7 | **83.7** | **84.2** |

\* the 2026-07-22 backlog week (cumulative confirmed 2,536 → 2,905 in one day, +369 against a 60–80/day
background). It is now eight weeks old, far outside the five-week fit window, so raw and backlog-adjusted
fits are identical and `W_ADJ` is immaterial again.

**The turn is gone.** The 09-08 run reported a rebound to a nowcast 577 and hedged on whether it was a blip.
It was not a blip, and it was slightly understated: the realised value is **586**, and the current week
nowcasts to **589**. Two consecutive weeks at ~586 is a **plateau at a high level**.

*Other in-repo signals.* `national_suspected_cases_in_isolation`: 851 (09-05) → 819 → 813 → 833 → 823 →
**837 (09-10)**; the series maximum remains **896 on 2026-08-28**, and the seven-day mean has risen
**812.9 → 827.6**. Still off the peak, but the direction reversed this week.

**Uganda** — `data/processed/uganda/numerical_data_uganda_cases.csv` (daily, 2026-05-15 → 2026-07-28) and
`numerical_data_uganda_numerical_values.csv` (MoH dashboard snapshot, as-of 2026-07-28 per
`numerical_data_uganda_metadata.json`). **Both files are byte-identical to the 08-04 … 09-08 rounds** — a
**seventh** frozen week:

- cumulative confirmed **20** — of which **15 imported** and **5 locally acquired**; 2 deaths; 18 recoveries
- **last confirmed case 2026-06-21** → **86 days** before `forecast_date`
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
S1–S32 and S35 are carried forward from earlier rounds (full annotations there and in the model docstring).
**S36–S39 are new this week, accessed 2026-09-15**, and **S30 is superseded by S36**. As in earlier rounds
the web is also allowed to supply current-outbreak **geography**, the international case-distribution
**state**, WHO's qualitative **risk posture** and named **preparedness deployments**. All four are flagged;
none is a numeric outbreak figure; none becomes a probability except through my own documented judgment.

Deliberately **not** used, again: the current-outbreak spillover probabilities and country rankings
published by other forecasters. The *Lancet Infectious Diseases* recalibrated stochastic modelling study of
this exact question (Chamla et al., doi:10.1016/S1473-3099(26)00320-8) surfaced again in search. Adopting
another forecaster's numbers would not be an independent estimate.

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
| S19 | Tuite AR et al. J Travel Med 2019;26(7):taz063. <https://academic.oup.com/jtm/article-abstract/26/7/taz063/5550274> | **72.4%** of Beni/Bunia/Goma passengers stayed inside the DRC; top destinations **Nairobi, Kinshasa, Entebbe** → the `A_i` ordering and its ~11% share |
| S20 | Brockmann D, Helbing D. Science 2013;342:1337–1342. <https://www.science.org/doi/abs/10.1126/science.1245200> | **Effective distance** — mobility-weighted distance predicts arrival; the functional form of `C_i` |
| S21 | WHO. *Recommended criteria for declaring the end of an EVD outbreak.* <https://www.who.int/docs/default-source/inaugural-who-partners-forum/who-recommended-criteria-for-declaring-the-end-of-the-ebola-virus-disease-outbreak.pdf> | **42 days** = two maximal incubation periods → supplies **τ = 42 d** |
| S22 | Djaafara BA et al. Am J Epidemiol 2021;190(4):642–651. <https://pmc.ncbi.nlm.nih.gov/articles/PMC8024054/> | The 42-day criterion corresponds to end-of-outbreak confidence **well below 95%** |
| S23 | McGough SF et al. PLOS Comput Biol 2020;16(4):e1007735. <https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1007735> | Warrant for down-weighting stale surveillance: "the delay distribution of **very old reports is no longer relevant**" — used for the staleness discount *and*, this week, for V3's recency weighting |
| S24 | WHO DON 2023-DON433. <https://www.who.int/emergencies/disease-outbreak-news/item/2023-DON433> | Uganda SVD 2022-23: 164 cases, **314,603 travellers screened at PoE → four suspected, all negative**, no exports |
| S25 | WHO DON 2024-DON548. <https://www.who.int/emergencies/disease-outbreak-news/item/2024-DON548> ; CDC. <https://archive.cdc.gov/www_cdc_gov/marburg/outbreaks/rwanda-2024.html> | Rwanda Marburg 2024: 66 cases, districts incl. **Rubavu** (facing Goma), risk "low", no exports |
| S26 | Rumack A, Tibshirani RJ, Rosenfeld R. PLOS Comput Biol 2022;18(12):e1010771. <https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1010771> | Recalibrate a **black-box forecaster from retrospective forecast/observation pairs**; the deliberate **"null" (no-correction) ensemble component** "prevents overfitting and decreases variance" on few training points → warrant for **V3 at half strength** |
| S27 | Otsuki S, Nishiura H. PLOS ONE 2016;11(9):e0163418. <https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0163418> | Importation hazard **λ_i = β / D_eff** corroborating the form of `C_i`; 2014's travel restrictions gave only **~20% relative / 0.6% absolute** risk reduction → PoE enters as a *weak* countervailing driver |
| S28 | WHO DON 2025-DON566. <https://www.who.int/emergencies/disease-outbreak-news/item/2025-DON566> | Uganda SVD Jan–Apr 2025: 14 cases, over 2025-04-26, **no exports** |
| S29 | WHO DON 2025-DON589. <https://www.who.int/emergencies/disease-outbreak-news/item/2025-DON589> | DRC Kasai/Bulape 2025 EBOV: 64 cases, CFR 70.3%, over 2025-12-01, **no exports** |
| S30 | WHO DON 2026-DON616, 2026-08-28. <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON616> | **Superseded by S36 this week.** Retained for the DON616→DON617 comparison (60 → 61 health zones) and for the "Uganda, CAR and South Sudan of particular concern for importation" sentence, which DON617 does **not** repeat |
| S31 | Buckingham-Jeffery E et al. BMC Public Health 2017;17:477. doi:10.1186/s12889-017-4372-y. <https://pmc.ncbi.nlm.nih.gov/articles/PMC5438549/> | Per-day scaling factors for day-of-week reporting effects, "**consistent** throughout the year". Warrant for **V2** |
| S32 | Chowell G, Luo R. BMC Med Res Methodol 2021;21:34. doi:10.1186/s12874-021-01226-9. <https://pmc.ncbi.nlm.nih.gov/articles/PMC7882252/> | Parametric-bootstrap ensemble that **refits each replicate**. Warrant for the source-pressure ensemble |
| S33 | WHO AFRO news, 2026-08-14. <https://www.afro.who.int/countries/central-african-republic/news/central-african-republic-hosts-cross-border-consultation-risk-bundibugyo-virus-disease> | "A **mobile laboratory has been deployed in Obo**, near the borders with the Democratic Republic of the Congo and South Sudan." Participants: CAR, DRC, Republic of the Congo, South Sudan, Uganda. Warrant for the **targeted** detection uplift, carried forward |
| S35 | CDC, "Ebola Outbreak: Current Situation", reviewed 2026-08-28. <https://www.cdc.gov/ebola/situation-summary/index.html> | "**No Ebola cases associated with this outbreak have been reported in the United States**" — the "United States" entry in some trackers is a US national infected in the DRC and medevaced to Germany. Also the US commercial-boarding ban for anyone in the DRC within 21 days, and designated-airport screening for arrivals from Uganda or South Sudan |
| **S36** | **WHO DON 2026-DON617, published 2026-09-10.** <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON617> | **New, supersedes S30, and the source of V4 and V6.** **(a) geography** — **Ituri 28/36, North Kivu 16/34, Tshopo 7/23, Haut-Uélé 6/13, Bas-Uélé 3/11, South Kivu 1/34 = 61 health zones** over six provinces; the single new zone is **Kayna, North Kivu**, "the most recent geographic expansion reported since the previous disease outbreak news (28 August 2026)". **(b) risk posture**, verbatim: "The risk in the Democratic Republic of the Congo was assessed as **very high**, the risk for countries sharing land borders with the Democratic Republic of the Congo was **again assessed as high**, and the risks for the rest of the African region and at the global level was **again assessed as low**." **(c)** "**travel through informal crossing routes persists and may facilitate virus exportation, importation, and subsequent transmission**"; screening remains operational at airports, ports and official land border crossings. **(d)** the country list with confirmed cases is DRC, Uganda, Germany (2, diagnosed in the DRC), France (1). **Note:** DON617 does **not** repeat DON616's sentence naming Uganda, CAR and South Sudan as "of particular concern for importation" |
| **S37** | **ECSA Health Community / World Bank HEPRR cross-border intervention, reported 2026-08-21.** <https://www.thecitizen.co.tz/tanzania/news/national/ecsa-health-community-launches-ebola-preparedness-measures-along-drc-borders-5566406> | **New, and the source of V5.** A six-month cross-border emergency intervention at **33 priority points of entry** along **16 major trade and migration corridors** on the DRC border. Countries covered: **Uganda, Rwanda, Burundi, South Sudan, Zambia, Tanzania, Kenya, Angola, Malawi, Mozambique** — **not CAR, not the Republic of the Congo**. Components: baseline readiness assessments, simulation exercises, harmonised SOPs, **event-based surveillance**, digital tracking, IPC and **laboratory readiness**. Named crossings: **Kasumbalesa and Sakania**. Rationale quoted: "cross-border Ebola risk is highest where people, goods and services move rapidly across connected corridors" |
| **S38** | **Hyndman RJ, Athanasopoulos G. *Forecasting: Principles and Practice* (3rd ed.), simple exponential smoothing.** <https://otexts.com/fpp3/ses.html> | **New.** "Forecasts are calculated using weighted averages, where the **weights decrease exponentially as observations come from further in the past**", with ŷ = αy_T + α(1−α)y_{T−1} + α(1−α)²y_{T−2} + … Warrant for **V3's recency weighting** of the back-test set |
| **S39** | **Early Action Review of Detection, Notification, and Response Timeliness during Cross-Border Bundibugyo Virus Disease Outbreak, Uganda, 2026. Emerg Infect Dis 2026;32(10), early release 2026-09-01. doi:10.3201/eid3210.261411.** <https://wwwnc.cdc.gov/eid/article/32/10/26-1411_article> | **New, and used as a check rather than as a parameter.** Uganda met all three 7-1-7 targets on this outbreak's cross-border importations: **detection 6 days** from the earliest cross-border case (8 May) to health-system documentation (14 May), **notification <1 day**, **response complete in 2 days**; 831 contacts identified, of whom 6 seroconverted. Recommendations: routine institutionalised cross-border collaboration, harmonised PoE screening, and closing "cross-border data-sharing gaps". A 6-day detection interval is **consistent with the model's `A_DET[0] = 0.55`** — roughly half of importations confirmed inside the reporting week in which they occur. **The parameter is not re-fitted on it**; this is corroboration, and it is the first external check this structural prior has ever received |
| **S40** | **ECDC, "Ebola disease outbreak in the Democratic Republic of the Congo and Uganda", updated 2026-09-14 13:30.** <https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda> | **New (replaces the 09-07 read).** Re-verifies the **zero-neighbour-case state one day before `forecast_date`**: "No confirmed cases reported in African countries neighbouring DRC or Uganda." Also repeats the Uganda end-of-outbreak declaration of 25 August, and states the EU/EEA importation risk "remains very low, according to ECDC modelling calculations" |

*A reconciliation check, not an input.* Search results dated 2026-09-13/14 quote a DRC cumulative of
**7,200 confirmed and 3,475 deaths** from a DRC situation update — exactly the in-repo 2026-09-12 anchor
values on both indicators. Two independent records agree to the case, which partly compensates for the
anchor being single-pathed *inside* the repository. The model's figures remain the in-repo ones.

*One low-authority item, recorded and not used.* Aggregator summaries state that Kenya has had three
suspected cases in this outbreak, all of which tested negative. That would be mildly reassuring about
Kenyan detection, but it traces to an encyclopaedia page rather than to a MoH or WHO record, so **no
parameter moves on it**. It is listed in §7 as something to confirm.

---

## 2. Frame

**Source (affected) countries:** `DRC;Uganda`. Both are *sources* of spillover and **never appear as
`neighbour_country`**.

### 2.1 The Uganda end-of-outbreak declaration — still the largest structural uncertainty

The Uganda arm has been declared over: ECDC's tracker (S40, updated 2026-09-14) repeats "On 25 August, WHO
declared the end of the outbreak following 42 days without a new confirmed case".

**The published CSV keeps the specified frame** (`source_countries = DRC;Uganda`, nine neighbours), for the
same three reasons as the last two rounds:

1. The task specifies the source set and enumerates the nine-country neighbour set explicitly.
2. The **repository is the designated source of outbreak data**, and it carries no declaration — the
   Uganda files have not moved since 2026-07-28, now **49 days**. Re-cutting the deliverable's country set
   on web-sourced status information would invert the stated data discipline on the one decision where it
   matters most.
3. **It makes no difference to the numbers.** Uganda's forward source pressure is zero under either frame
   (86 days case-free, 0 active contacts, 0 admissions — verified in the evidence script §7), so the
   entire hazard is DRC-driven either way.

What the alternative frame *would* change is the **target set**, and that change is large. The model
computes it and the script prints it (§6.1): sources = DRC alone; **Uganda enters as a neighbour and is by
a wide margin the highest-risk one** (0.49 at +4); and **Kenya leaves the set entirely**, because Kenya
borders Uganda, not DRC. `ANY_NEIGHBOUR imported_case` +4 would read **0.62** instead of 0.26. This is now
the **third consecutive round** in which the published CSV covers a frame the outside world has moved past,
and it remains the top item for the parent process to rule on.

### 2.2 Neighbour set

The union of DRC's and Uganda's land-border neighbours minus the affected countries. Static border
geography is used only to enumerate the set:

> Republic of the Congo · Central African Republic · South Sudan · Rwanda · Burundi · Tanzania ·
> Zambia · Angola · Kenya

*Exclusions.* DRC and Uganda (sources, not targets). **France (1 travel-associated confirmed case) and
Germany (2 confirmed, diagnosed in the DRC and treated in Germany)** are excluded exactly as the task
framing directs — isolated imported/medevac cases with no border adjacency; DON617's country list (S36) is
still exactly these four. The **United States** appears in ECDC's country list and is excluded for the same
reason and one stronger: per CDC there has been **no case on US soil** (S35). Sudan is excluded: it borders
South Sudan and CAR, not DRC or Uganda. **Malawi and Mozambique** appear in the ECSA-HC intervention's
country list (S37) and are likewise excluded — neither borders DRC or Uganda; the self-check tests for
their absence explicitly. Kenya has no DRC land border but is retained because it borders Uganda and is
the region's principal air hub (S19: Nairobi is the top destination from the Beni/Bunia/Goma/Kigali airport
set). This is the nine-country set WHO itself prioritised in 2018–20 (S6) with Kenya substituted for Uganda.

**Horizons.** Weekly reporting week-endings are **Sundays** (verified against the in-repo dates). The
anchor is a **Saturday**, so the +1 window spans 8 days. Derived independently in the evidence script §2:

| horizon | horizon_date | weekday | days_from_anchor | window length |
|---|---|---|---|---|
| +1 | 2026-09-20 | Sunday | 8 | 8 days |
| +2 | 2026-09-27 | Sunday | 15 | 7 days |
| +3 | 2026-10-04 | Sunday | 22 | 7 days |
| +4 | 2026-10-11 | Sunday | 29 | 7 days |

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
| **proximity of active transmission to the border** | S36: six affected provinces with affected/total health-zone counts, **revised this week** — North Kivu 15/34 → **16/34**, new zone **Kayna** (Lubero territory), 61 zones in total | `C_i`, §4.2 — **V4** |
| **days since last case** | in-repo: Uganda 86 d (37 verifiable); DRC transmission ongoing at a plateau | Uganda forward pressure = 0; route (i) staleness |
| **movement / trade / mining / displacement corridors, border porosity** | S8, S9, S7, S11 for volumes; SPAR C11 for residual porosity; S36 warns "travel through **informal crossing routes** persists"; S37 names 16 trade and migration corridors and 33 priority PoEs | `C_i · S_i`, §4.2 |
| **realized importation precedent** | in-repo: Uganda 15 imported / 5 local. Modern era: eight post-2018 African filovirus outbreaks, **3,824 source cases, zero** detected importations into these nine (S12, S24, S25, S28, S29) | route (i); §4.4 |
| **countervailing PoE / border controls, preparedness** | S3, S17, S24, **S27 (≈20% relative, 0.6% absolute risk reduction)**, S36 (screening at official crossings only), S33 (CAR mobile lab at Obo), **S37 (ECSA-HC at 33 PoEs / 16 corridors, seven of the nine covered)**, S35 (US flight ban; designated-airport screening for South Sudan arrivals), **S39 (Uganda met 7-1-7 on the realised importations)**, SPAR C5/C6/C8/C9/C11, S6 readiness tiering | `d_i` incl. the **V5 uplift**, `R_i`/`q_i`, `S_i` |
| **WHO's overall regional risk level** | S36, 2026-09-10: DRC **very high**; land-border neighbours **high** ("again assessed"); regional and global **low**; PHEIC in force since 2026-05-17 | the three-regime control mixture, §4.5 — **not** converted into a probability |

**On WHO's risk level specifically.** It is a qualitative posture statement, not a calibrated probability,
and the historical record here is decisive: WHO rated the regional risk of the 2022–23 Uganda SVD outbreak
**high** (S24) and of the 2024 Rwanda Marburg outbreak **low** (S25), and **neither produced a single
cross-border case**. So "high" for land-border neighbours is used the way it should be — as an input to the
erosion-regime weight, not as a number. One small textual change is worth recording and *not*
over-reading: DON617 drops DON616's sentence naming Uganda, CAR and South Sudan as "of particular concern
for importation". DON617 is a shorter update and the risk *levels* are explicitly unchanged ("again
assessed as high"), so the omission is treated as editorial, and no parameter moves on it.

---

## 4. Model

Unchanged in architecture from the 09-08 run. `forecasts/spread/2026-09-15_spillover_model.py`.

### 4.1 Source pressure `N_w` — **V2, V3**

**V2 — the completion factor passes its first out-of-sample test, and it is generalised.** The anchor is a
Saturday, so the reporting week ending 2026-09-13 is observed for Mon 09-07 → Sat 09-12 (+514 confirmed).
The Poisson log-linear fit to the daily increments (trend + day-of-week factors, normalised to mean 1, the
2026-07-22 backlog spike excluded) again makes **Sunday the lowest reporting day**, and the estimate is
now stable across **four** windows:

| fit window | n | Sun factor | Mon–Sat share |
|---|---|---|---|
| from 2026-07-13 | 54 | **0.893** | **0.8725** ← published |
| from 2026-08-06 | 37 | 0.897 | 0.8718 |
| from 2026-08-16 | 28 | 0.899 | 0.8716 |
| from 2026-08-23 | 21 | 0.900 | 0.8714 |

Spread 0.11 percentage points. Nowcast for the week ending 2026-09-13: **514 / 0.8725 = 589** (naive
pro-rate 600).

**The honest result of the out-of-sample test.** The 09-08 run nowcast the week ending 2026-09-06 at
**577**; that week is now fully observed at **586**. So V2 was **1.5% low**, and the naive 6/7 pro-rate,
which would have given 588, was **0.3% high** — i.e. **on this single test the naive factor was closer**.
The reason is visible in the data: that week's Sunday increment was 82 against a weekly mean of 83.7, a
realised Sunday factor of **0.98** rather than the fitted 0.89. One Sunday behaved like an average day.

I have kept V2, for three reasons, and flagged it in §9. The fitted Sunday factor is the lowest of the
seven in all four windows and is estimated from 54 daily increments, so one week's realisation is weak
evidence against it; both estimates were within 1.5% of truth, which is small next to every other
uncertainty here; and the **exposure on the published number is 0.003** (ANY imported +4 reads 0.260 with
V2 and 0.263 with the naive pro-rate), so V2 is the marginally *conservative* choice. But this is now a
correction that has been tested once and did not win, and a second miss in the same direction should
retire it.

**V2's generalisation.** This week the same machinery is needed for a window that is neither a whole week
nor a fraction of one — the 09-08 run's +1 window (2026-09-05 → 2026-09-13, 8 days) of which 7 days are
observed. `window_completion(a, b, obs_end)` is the sum of day-of-week multipliers over the observed part
of `(a, b]` divided by the sum over all of `(a, b]`; the weekly V2 factor is the special case, and the
evidence script checks that it reproduces it to 12 decimal places.

**The fit, and its now-familiar problem.** Sunday-to-Sunday increments read 540 → 579 → 640 → 563 → 516 →
**586** → **589**. The five-week log-linear fit reads **−1.2%/week** (against −2.2% last week) because two
of its five points are now post-rebound:

- fitted weekly growth **0.9875** (−1.2%/week), base 563
- projection +1..+4: **557, 551, 545, 540**
- **V3** bias correction ×0.994 → 553, 547, 541, 536
- window-scaled (8, 7, 7, 7 days): **632, 547, 541, 536** = total **2,257 over 29 days = 77.8/day**

That projected rate still sits **below** both the last observed full week (83.7/day) and the nowcast
current week (84.2/day) — the same criticism the 09-08 run levelled at itself, though the gap has narrowed
from 12 points to 6. The "flat at the nowcast rate" sensitivity moves ANY +4 from 0.260 to **0.275**.

**V3 — the back-test reaches seven points, and is recency-weighted.** The 09-08 run projected 581 for its
+1 window; that window is 7/8 observed at 596, which the generalised V2 factor completes to **672**, a
ratio of **0.865**. Realised values are all re-read from the current series, and note that the 09-01 run's
window — which last week needed a nowcast — is now **fully observed**, and its ratio re-reads as 0.872
rather than the 0.886 that was published:

| run | +1 window | span | projected | realised | source | proj/real | weight |
|---|---|---|---|---|---|---|---|
| 2026-07-28 | 07-25 → 08-02 | 8 d | 877 | 602 | observed | 1.457 | 0.250 |
| 2026-08-04 | 08-02 → 08-09 | 7 d | 688 | 579 | observed | 1.188 | 0.315 |
| 2026-08-11 | 08-08 → 08-16 | 8 d | 654 | **727** | observed | **0.900** | 0.397 |
| 2026-08-18 | 08-15 → 08-23 | 8 d | 738 | 639 | observed | 1.155 | 0.500 |
| 2026-08-25 | 08-20 → 08-30 | 10 d | 886 | 725 | observed | 1.222 | 0.630 |
| 2026-09-01 | 08-30 → 09-06 | 7 d | 511 | **586** | **now observed** | **0.872** | 0.794 |
| **2026-09-08** | 09-05 → 09-13 | 8 d | 581 | **672** | **7/8 d, V2-completed** | **0.865** | 1.000 |

**The seven ratios are not exchangeable, and that is the whole argument for V3's change.** The first five
belong to a growing epidemic, in which a growth-fit over-projects once incidence turns; the last two belong
to a plateau, in which a decline-fit under-projects. An unweighted geometric mean (**1.075**) averages the
two regimes and produces a correction that is wrong in both. Weighting the log-mean with exponentially
decaying weights — half-life 3 runs, the simple exponential-smoothing weighting of S38 — gives **1.013**,
and at half strength (S26) a factor of **0.994**, i.e. very nearly no correction at all. Last week's factor
was 0.935; the unweighted seven-point factor would be 0.965.

*The sign does not depend on the completion factor.* Truncating the 09-08 window to its seven observed days
gives 596 realised against 581 projected over 8 days — an under-projection on the observed part alone.

*Source-pressure uncertainty* is propagated as before by parametric bootstrap (S32): 4,000 replicate
five-week series drawn from a negative binomial around the fitted values with the Pearson dispersion
estimated from those same points (**φ = 4.28**), each replicate **refitted** and re-projected through the
identical pipeline.

| 4-week window total confirmed | value |
|---|---|
| point projection | 2,257 |
| ensemble mean | 2,264 |
| ensemble median | 2,254 |
| ensemble 90% interval | **[1,833, 2,737]** |

The Jensen correction is **−0.2% or less** on every published probability, because `1 − exp(−λ) ≈ λ` for
λ ≪ 1. What the ensemble buys is the honest interval — ±20% on the four-week source total at 90%, which
maps onto ANY imported +4 of roughly 0.22–0.30.

**Uganda contributes zero forward source pressure** — 86 days case-free, 0 active contacts, 0 admissions.

*Pipeline.* The two weeks immediately before the anchor enter at their **realised** counts, because only
realised source cases can carry an already-occurred importation: `{−1: 514` (the six observed days),
`−2: 586}`. The nowcast is deliberately **not** used here.

### 4.2 Allocation weight `w_i = C_i · S_i + A_i` — **V4**

**V4 — the North Kivu front moves south, and `C_Rwanda` rises.** WHO DON 2026-DON617 (S36, published
2026-09-10) supersedes DON616 and adds **one** health zone: **Kayna, North Kivu**, taking the outbreak to
**61 health zones across the same six provinces** (Ituri 28/36, North Kivu **16/34**, Tshopo 7/23,
Haut-Uélé 6/13, Bas-Uélé 3/11, South Kivu 1/34). Two things follow.

The ordinal count for North Kivu rises 15 → 16, worth ×1.067 on its own. But the more important fact is
**where** Kayna is. It sits in **Lubero territory**, on the RN2; Lubero lies roughly **210 road-km north of
Goma**, whereas the previously named North Kivu zones — Biena, Manguredjipa, Mutwanga — are the
Beni/Rwenzori belt **250–350 road-km** north of Goma. Under an effective-distance view (S20, S27) what
matters is flow *to the source of infection*, and the front has moved **down the main road toward the
largest cross-border flow in the region** (Goma–Gisenyi, 20,000–50,000 crossings/day, S9). This is the
first time in this forecast series that active transmission has moved toward, rather than away from, that
corridor.

`C_Rwanda` goes **0.111 → 0.128** (×1.153): roughly half the ordinal count, roughly half the
effective-distance reduction. **The split is my judgment**, and the road-distance figure is a static
geography reference, not an outbreak source. Turning V4 off entirely moves ANY imported +4 from 0.260 to
0.259 — the revision is about the *ranking*, not the aggregate. **No other `C_i` moves**: Kayna borders no
other neighbour and the five other provinces are unrevised.

`A_i` is unchanged. The record of *spontaneous* air importation still stands at exactly one (France,
travel-associated) against 15 realised land importations into Uganda, and the air term carries **11.3%** of
total weight, inside the S19 target band.

`S_i` (residual porosity, from SPAR C11) is unchanged.

### 4.3 Detection `d_i`, recognition `sv_i`, control `R_i`, `q_i` — **V5**

`d_i` is a SPAR composite weighting PoE screening (C11) least, at 25%, on S3, S17, S24 and S27. `R_i` is
anchored on Uganda's realised 5/15 ≈ 0.33 and scaled by SPAR-derived control capacity;
`q_i = 1 − (1 + R/k)^(−k)` with k = 0.18 (S1). All of that is unchanged, and S39 gives `A_DET[0] = 0.55`
its first external check (§1.2).

**V5 — the ECSA-HC uplift, and what it does to the ordering.** S37 records that the East, Central and
Southern Africa Health Community launched, on 2026-08-21, a **six-month World Bank HEPRR-funded
cross-border intervention at 33 priority points of entry along 16 trade and migration corridors** on the
DRC border. The covered countries are **Uganda, Rwanda, Burundi, South Sudan, Zambia, Tanzania, Kenya,
Angola, Malawi and Mozambique** — that is **seven of my nine neighbours**, and pointedly **not the Central
African Republic and not the Republic of the Congo**. The components go beyond points of entry (which this
model weights least anyway) to **event-based surveillance, digital tracking and laboratory readiness**.

The uplift is applied **after** the floor clip and to `d` **only** — not to `sv`, not to the control index
— so it raises the probability that an importation is *seen* without crediting better transmission control.
Uplifts multiply:

| neighbour | targeted (S33) | ECSA-HC (S37) | total | `d` before → after |
|---|---|---|---|---|
| Central African Republic | **1.25** (deployed mobile lab at Obo) | — | **1.25** | 0.150 → **0.188** |
| South Sudan | 1.05 (consultation) | **1.08** | **1.134** | 0.332 → **0.377** |
| Republic of the Congo | 1.05 (consultation) | — | **1.05** | 0.250 → **0.263** |
| Rwanda, Burundi, Tanzania, Zambia, Angola, Kenya | — | **1.08** | **1.08** | e.g. Rwanda 0.537 → **0.579** |

**The magnitude 1.08 is my judgment**, and the ordering is the argument: a deployed physical asset at the
exact corridor earns 25%; a funded, operational, multi-country programme with laboratory and surveillance
components earns 8%; attending a coordination meeting earns a token 5%. Sensitivities span 1.00 (0.257),
1.08 (0.260 published) and 1.15 (0.263).

**The direction matters more than the size.** Because κ is calibrated against Σᵢ wᵢ·dEffᵢ, raising seven
countries' detection **lowers κ** and pushes published probability *away* from the two uncovered countries.
CAR and the Republic of the Congo are exactly the two with the weakest control indices (R = 1.78 and 1.38),
so **the divergence between true risk and observable risk widens again** — which is epidemiologically
right, and uncomfortable.

Resulting parameters:

| neighbour | C | S | A | **w** | d (pre) | uplift | **d** | R | q | sv | dEff |
|---|---|---|---|---|---|---|---|---|---|---|---|
| South Sudan | 0.222 | 2.21 | 0.010 | **0.501** | 0.332 | 1.134 | **0.377** | 0.64 | 0.24 | 0.68 | 0.45 |
| Central African Republic | 0.086 | 2.42 | 0.006 | **0.214** | 0.150 | 1.250 | **0.188** | 1.78 | 0.35 | 0.35 | 0.26 |
| **Rwanda** | **0.128** | 1.00 | 0.022 | **0.150** | 0.537 | 1.080 | **0.579** | 0.51 | 0.21 | 0.63 | 0.62 |
| Burundi | 0.052 | 2.42 | 0.010 | **0.136** | 0.264 | 1.080 | **0.285** | 0.68 | 0.25 | 0.57 | 0.36 |
| Republic of the Congo | 0.042 | 2.03 | 0.025 | **0.110** | 0.250 | 1.050 | **0.263** | 1.38 | 0.32 | 0.45 | 0.34 |
| Kenya | 0.029 | 1.21 | 0.030 | **0.065** | 0.578 | 1.080 | **0.624** | 0.39 | 0.19 | 0.80 | 0.67 |
| Tanzania | 0.031 | 1.00 | 0.012 | **0.043** | 0.449 | 1.080 | **0.485** | 0.69 | 0.25 | 0.58 | 0.54 |
| Angola | 0.013 | 1.61 | 0.018 | **0.039** | 0.478 | 1.080 | **0.516** | 0.99 | 0.29 | 0.78 | 0.60 |
| Zambia | 0.017 | 1.00 | 0.012 | **0.029** | 0.492 | 1.080 | **0.532** | 0.57 | 0.23 | 0.72 | 0.59 |

Two rank changes in this table. **Rwanda passes Burundi on raw hazard** (w 0.150 vs 0.136) on V4, and
Σᵢ wᵢ·dEffᵢ rises **0.5334 → 0.5703** on V4 and V5 together. **Read the `w` column and the `dEff` column
together**: on raw hazard CAR is still **second**, but on the *observable* event it is fourth, because its
detection is the lowest of the nine (dEff 0.26 against Rwanda's 0.62). That is the S18 asymmetry, and this
week it widened.

### 4.4 Calibration of κ

Two routes to the pooled nine-neighbour *detected-appearance* rate per source confirmed case:

- **Route (ii), pooled zero-observation.** 7,212 source confirmed cases (DRC 7,200 − 8 at outbreak start,
  plus Uganda's 20), **zero** detected neighbour cases — a state re-verified by S40 one day before
  `forecast_date` and by S36 five days before. Jeffreys Gamma(0.5, n) mean **6.933 × 10⁻⁵**/case; 95th
  percentile 2.663 × 10⁻⁴; Hanley rule-of-three bound 4.160 × 10⁻⁴. **The denominator grew 6,616 → 7,212,
  pulling this mean down 8.3%.**
- **Route (i), Uganda-corridor extrapolation.** Phase 1 (to 2026-06-21): 1,040 DRC source cases → 15
  detected importations = 1.442 × 10⁻²/case. Phase 2 (2026-06-21 → 2026-07-28, post-hardening): 2,394
  source cases → **0** importations, Jeffreys mean 2.089 × 10⁻⁴. Divided by the reference d_eff (0.782)
  and multiplied over Σ w·d_eff (0.5703) gives a pooled **1.523 × 10⁻⁴**/case.
- **Staleness-discounted blend.** The Uganda observation window has now been frozen for **49 days =
  1.17 τ**, so `w_route_i = 0.5·exp(−49/42) = 0.1557` (was 0.1839 at 42 days), `w_route_ii = 0.8443`.
  τ = 42 d from S21; the exponential form is a labelled structural prior with the principle from S23.

**Blended pooled rate 8.225 × 10⁻⁵/case → κ = 1.442 × 10⁻⁴ per unit weight** (was 8.787 × 10⁻⁵ and
1.647 × 10⁻⁴). The 6.4% fall in the pooled rate decomposes cleanly: a larger zero-observation denominator
(−8.3% on route (ii)) plus a deeper staleness discount. κ falls further still (−12.4%) because the
denominator it is divided by, Σ w·d_eff, *rose* 6.9% on V4 and V5 — i.e. part of the fall in κ is an
accounting consequence of crediting better detection, not a change in the underlying rate.

*Five independent readings of the same quantity, for scale:*

| reading | rate per source case | ratio to central |
|---|---|---|
| this model, controls-hold regime | 8.23 × 10⁻⁵ | 1.0× |
| **this model, regime mixture (published)** | **1.38 × 10⁻⁴** | **1.68×** |
| post-2018 filovirus era, Jeffreys on a 3,824-case zero | 1.31 × 10⁻⁴ | 1.6× |
| 2014–16 West Africa, *realised* (uncontrolled) | 3.02 × 10⁻⁴ | 3.7× |
| this outbreak, Uganda corridor phase 1 (pre-hardening) | 1.44 × 10⁻² | 175× |

The published central rate sits at **0.46× the realised 2014 uncontrolled rate** and **0.33× the
rule-of-three upper bound** — i.e. below an uncontrolled epidemic but comfortably above zero, which is
where a PHEIC-level outbreak with an activated regional response belongs.

**Modern precedent basket, eight outbreaks.** DRC N. Kivu/Ituri 2018–20 (3,470), Guinea 2021 (23), DRC
N. Kivu Feb–May 2021 (12), DRC Beni Oct–Dec 2021 (11), Uganda SVD 2022–23 (164), Rwanda Marburg 2024 (66),
Uganda SVD Jan–Apr 2025 (14), DRC Kasai/Bulape 2025 (64). **3,824 source cases, zero detected importations
into any of these nine countries.** Comparator only, never blended into κ — the control contexts differ
and this outbreak is now ~2.1× the size of the largest of them.

### 4.5 Three-regime control mixture — **V6**

| regime | weight | hazard multiplier |
|---|---|---|
| controls hold | **0.80** (was 0.81) | ×1 |
| partial erosion / new front | **0.18** (was 0.17) | ×4 |
| control collapse / major new corridor | 0.02 | ×8 |

Mean multiplier **1.68** (was 1.64). This **restores** last week's cut, and it does so on the criterion
that run itself named. The 09-08 round wrote: *"the affected-province geography has **not** been revised
upward since 2026-08-28 — there is no *new* expansion evidence this week"*. DON617 supplies exactly that
evidence, and the expansion is **directional rather than random** — south, down the RN2, toward the busiest
corridor in the region. That is precisely what the "new front" regime describes.

Two supporting signals, neither decisive on its own: national incidence has **not** resumed declining (586
realised, 589 nowcast — a plateau now two weeks old), and the isolation load's seven-day mean has risen
812.9 → 827.6, reversing last week's fall.

Against the increase: another ~600 source cases with zero neighbour cases (which belongs in κ, where it is
already counted, **not** here — double-counting it would be the error the 08-25 round warned against);
WHO's risk posture is literally unchanged ("**again** assessed as high"); and regional preparedness is
materially stronger than it was a month ago (V5). On balance a one-point restoration, no more. It remains
the model's largest single lever: §4.6 puts ANY +4 at 0.248 (w = 0.15) to 0.287 (w = 0.25).

### 4.6 From hazard to the two events, and sensitivity

Per importation event: prompt detection and confirmation with probability `d_i`; the event sparks ≥1 onward
generation with probability `q_i`; a sparked chain is recognised within D weeks with probability `g_i(D)`.
Summing over forecast weeks w ≥ 0 and pipeline weeks w ∈ {−1, −2} (the latter conditioned on having
escaped surfacing by the anchor), inside each (regime, bootstrap replicate) cell:

`P_imported(k|r,e) = 1 − exp(−Σ_w m_w(e)·μ_r·F_i(w,k))`, `P_local(k|r,e) = 1 − exp(−Σ_w m_w(e)·μ_r·L_i(w,k))`

with `L ≤ F` by construction in both branches, so `local ≤ imported` and both are non-decreasing in k
inside every cell and therefore after averaging. Expected importation *events* into the nine over the
window: **0.561** under "controls hold", **0.942** under the regime mixture — both **slightly lower** than
last week's 0.583 / 0.961.

**Sensitivity on `ANY_NEIGHBOUR imported_case` +4:**

| variant | ANY imp +4 |
|---|---|
| **published (ensemble)** | **0.260** |
| point projection, no ensemble | 0.259 |
| erosion weight 0.15 | 0.248 |
| erosion weight 0.17 (last week's V6) | 0.256 |
| erosion weight 0.25 | 0.287 |
| **V3 unweighted (the 09-08 method)** | **0.254** |
| V3 half-life 2 runs / 5 runs | 0.262 / 0.258 |
| no V3 bias correction at all | 0.261 |
| **V4 off: `C_Rwanda` back to 0.111** | **0.259** |
| **V5 off: no ECSA-HC uplift** | **0.257** |
| V5 at 1.15 instead of 1.08 | 0.263 |
| no detection uplift of any kind | 0.255 |
| naive 6/7 pro-rate instead of V2 | 0.263 |
| **flat at the nowcast rate (84.2/day) — if the plateau holds** | **0.275** |
| source pressure −25% / +25% | 0.212 / 0.304 |
| τ = 21 d / τ = 84 d / no staleness discount | 0.236 / 0.286 / 0.331 |

---

## 5. Per-neighbour assessment and probabilities

Cumulative `imported_case` / `local_transmission`, +1 → +4 (as emitted):

| neighbour | imp +1 | +2 | +3 | **+4** | loc +1 | +2 | +3 | **+4** |
|---|---|---|---|---|---|---|---|---|
| **South Sudan** | 0.03 | 0.06 | 0.09 | **0.11** | 0.01 | 0.01 | 0.02 | **0.03** |
| **Rwanda** | 0.01 | 0.03 | 0.04 | **0.05** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Central African Republic** | 0.01 | 0.01 | 0.02 | **0.03** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Burundi** | 0.01 | 0.01 | 0.02 | **0.03** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Republic of the Congo** | 0.01 | 0.01 | 0.02 | **0.02** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Kenya** | 0.01 | 0.01 | 0.02 | **0.02** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Tanzania** | 0.01 | 0.01 | 0.01 | **0.01** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Zambia** | 0.01 | 0.01 | 0.01 | **0.01** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Angola** | 0.01 | 0.01 | 0.01 | **0.01** | 0.01 | 0.01 | 0.01 | **0.01** |
| **ANY_NEIGHBOUR** | 0.07 | 0.14 | 0.20 | **0.26** | 0.01 | 0.03 | 0.04 | **0.06** |

Because these are rare events, most values collapse onto the 0.01 floor at 2 dp. The unrounded model
values are documented so the ranking is not lost:

| unrounded, +4 | imported_case | local_transmission | loc/imp |
|---|---|---|---|
| South Sudan | 0.1107 | 0.0270 | 0.244 |
| Rwanda | 0.0485 | 0.0063 | 0.130 |
| Central African Republic | 0.0294 | 0.0094 | **0.321** |
| Burundi | 0.0258 | 0.0066 | 0.257 |
| Kenya | 0.0231 | 0.0030 | 0.129 |
| Republic of the Congo | 0.0200 | 0.0056 | 0.281 |
| Tanzania | 0.0125 | 0.0020 | 0.160 |
| Angola | 0.0124 | 0.0028 | 0.224 |
| Zambia | 0.0092 | 0.0015 | 0.164 |

*Magnitude check against S15.* GLEAM put most African countries outside the affected region below **5%**
short-term importation probability in the uncontrolled 2014 epidemic. Eight of the nine here sit at or
below 4.9% at +4; the one above (South Sudan, 0.11) is the country with two affected provinces on its
border — the analogue of the countries GLEAM did *not* place in that bracket.

**South Sudan — highest, 0.11 by +4 (was 0.11).**
*Proximity:* the only neighbour abutting **two** of the six affected provinces — Ituri, which carries 28 of
the 61 affected health zones, and Haut-Uélé (S36). Ituri's Aru territory faces Morobo/Kajo-Keji;
Haut-Uélé faces Ezo/Yambio/Tambura.
*Corridor:* Congolese refugee, trade and healthcare movement across a conflict-affected border. Traffic is
an order of magnitude below the Uganda corridor (S8 ratio 0.145, and DRC-side roads are worse), which is
why `C` = 0.222 rather than 1.0 — but porosity multiplies 2.21× of that back: SPAR C11 = 27 is the
second-lowest PoE score in the set, and S6 places South Sudan in WHO's Priority One tier. Its allocation
weight (0.501) is **2.3× the next country's** and has been the largest in every round of this series.
*Countervailing:* South Sudan is the only neighbour receiving **both** uplifts — the cross-border
consultation (S33) and the ECSA-HC programme (S37) — so `d` rises 0.33 → **0.377**, the largest detection
gain of the nine in absolute terms. CDC independently requires arrivals from South Sudan to enter the US
only through designated airports (S35), a second authority ranking it alongside Uganda as the corridor to
watch.
*Local transmission:* the only neighbour clearing the floor at 2 dp (0.03), driven by hazard volume rather
than weak control (SPAR gives it a mid-range control index, R = 0.64).
*Movement this week:* flat at 0.11 at 2 dp for the third round running, but note what is underneath — its
expected event count fell (κ down 12%) while its detection rose, and the two almost exactly cancelled. Its
`imported_case` +3 ticked 0.08 → 0.09.

**Rwanda — 0.05 by +4 (was 0.04), and now second. This is the week's substantive change.**
*Proximity — what changed:* North Kivu is an affected province, and until this week the health zones WHO
named there were **Biena, Manguredjipa and Mutwanga** — the Beni/Lubero/Rwenzori belt, 250–350 road-km
north of Goma — which is why the 09-08 round could write that "the enormous Goma–Gisenyi flow is not
currently pointed at it". DON617 adds **Kayna**, in Lubero territory on the RN2, roughly **210 road-km**
from Goma. The front is now measurably closer to the corridor, and it moved in the direction of the
corridor rather than away from it. `C` rises 0.111 → 0.128, lifting Rwanda past Burundi to **third on raw
hazard** and second on the observable event.
*Corridor:* by raw volume still the region's largest cross-border flow (20,000–50,000 crossings/day at
Goma–Gisenyi, S9). South Kivu contributes one health zone.
*Countervailing:* Rwanda's control posture is among the strongest of the nine (SPAR C11 = 67, readiness
multiplier 1.05 from its documented cross-border MoUs), and it is inside the ECSA-HC programme, so `d`
rises 0.537 → **0.579** — the highest but one.
*Precedent:* Rwanda recorded **zero** importations across the entire 2018–20 Kivu outbreak (S12) despite
Goma itself reporting cases; and in 2024 its **own** Marburg outbreak reached **Rubavu**, the district
facing Goma, and exported **nothing** into DRC (S25). The busiest corridor in the region has failed to
carry a filovirus in *both* directions inside two years. That precedent is why Rwanda is at 0.05 rather
than challenging South Sudan.
*Detection:* high, so an importation would very likely be *caught* — its `imported_case` is second-highest
while `local_transmission` sits at the floor (loc/imp 0.130, joint-lowest with Kenya).
*Caveat:* 210 road-km is still 210 road-km, and the distance figure is a static geography reference rather
than an outbreak source. A named health zone in **Kanyabayonga, Rutshuru or Nyiragongo** would be a
different order of event and would put Rwanda at or near the top of this table at once (§7).

**Central African Republic — 0.03 by +4 (unchanged at 2 dp; the detection gap widens again).**
*Proximity:* **Bas-Uélé** (3 of 11 health zones affected, incl. Ganga and Viadana) borders CAR's Mbomou /
Haut-Mbomou prefectures. Its allocation weight (0.214) is **second of the nine**, above Rwanda's 0.150.
*Corroboration:* DON616 named CAR alongside South Sudan as "of particular concern for importation", with
risk "further compounded by high humanitarian needs, population displacement, insecurity and underlying
limitations in health-system capacity". DON617 does not repeat the sentence; §3 explains why that is
treated as editorial.
*Porosity and preparedness — this is what changed, and not in CAR's favour:* SPAR C11 = 20, tied for the
weakest PoE score in the set, and S6 records "negligible" preparedness funding to CAR in 2018–20; `S` =
2.42, the joint-highest porosity multiplier. CAR keeps its 1.25 uplift for the **Obo mobile laboratory**
(S33) — but it is **not** in the ECSA-HC programme, so the seven countries that are have closed part of
the gap. CAR's dEff (0.26) is now less than half Rwanda's (0.62).
*Why the published number moves so little:* **CAR remains the clearest case where the true risk and the
observable risk diverge** — second on hazard, third on detected importation, and the **highest
local-to-imported ratio of the nine (0.321)**. The ranks are the same as last week but the *gap* widened:
Rwanda's unrounded `imported_case` +4 was 1.38× CAR's on 09-08 and is **1.65×** now, because Rwanda gained
on both V4 and V5 while CAR gained on neither. An importation into CAR is still the one most likely to be
found late, as a cluster rather than as an index case.

**Burundi — 0.03 by +4 (was 0.03).**
*Corridor:* the Uvira–Gatumba crossing carries dense daily trade traffic and Bujumbura sits ~20 km from
the DRC border.
*Proximity:* South Kivu is an affected province, but with **one** of 34 health zones, unnamed. Enough to
keep Burundi above the far countries, not enough to lift it further — and it has now been passed by
Rwanda on raw hazard.
*Porosity:* SPAR C11 = 20, the weakest PoE score in the set, and WHO Priority One in 2018–20 (S6), giving
it the fourth-highest allocation weight (0.136).
*Detection:* it is inside the ECSA-HC programme, so `d` rises 0.264 → 0.285 — still less than half
Rwanda's, and its loc/imp ratio (0.257) is third-highest. It sits fourth on both hazard and
`imported_case`; last week it was third on hazard, and V4 is what displaced it.

**Republic of the Congo — 0.02 by +4 (was 0.02).**
*Proximity:* **Tshopo** (7 of 23 health zones) contains Kisangani, the head of navigation on the Congo
River and the corridor toward Kinshasa–Brazzaville. S19's finding that 72.4% of air passengers from the
eastern DRC airports end their journey **inside the DRC, primarily in Kinshasa**, is how that exposure
would switch on; it carries the second-largest `A_i` (0.025) for the same reason.
*Porosity and preparedness:* SPAR C11 = 33 and "negligible" 2018–20 preparedness funding (S6); its control
index is the second-weakest of the nine (R = 1.38 → q = 0.32), so its loc/imp ratio (0.281) is
second-highest. It took part in the CAR cross-border consultation (S33) and keeps the token 1.05 uplift —
but, like CAR, it is **outside** the ECSA-HC programme, which is why it is one of the two countries whose
published probability is pushed down by V5.

**Kenya — 0.02 by +4 (was 0.02).**
*Corridor:* no DRC land border. Its land route is Uganda-mediated and that route is now formally closed —
Uganda is 86 days case-free with 0 contacts under follow-up and its outbreak declared over. What remains is
essentially the Nairobi air hub, and S19 confirms Nairobi as the single most frequent destination from the
Beni/Bunia/Goma/Kigali airport set — which is why Kenya carries the largest `A_i` (0.030), **46% of its
total weight**.
*Countervailing:* the highest detection of the nine (`d` = 0.624 after the ECSA-HC uplift) and the
strongest control (R = 0.39), so it is the clearest case where the probability of *detecting* an
importation far exceeds the probability of a chain (loc/imp = 0.129, lowest of the nine).
*One thing to watch:* CDC's ban on commercial boarding to US destinations for anyone in the DRC within 21
days (S35) could, per S10's displacement logic, push routings through regional hubs — Nairobi first among
them. That is speculative and no parameter is moved for it; it is listed in §7.

**Tanzania — 0.01 / Angola — 0.01 / Zambia — 0.01 by +4 (all unchanged).**
*Corridors:* Tanzania's DRC border is Lake Tanganyika (Kalemie–Kigoma boat traffic); S7 is why its
detection sits below its self-reported capacity — 12 of 20 Kigoma PoEs are unofficial. **Kasumbalesa and
Sakania** (Zambia) are high-volume trucking corridors — 500–700 trucks/day at Kasumbalesa (S11), and they
are the two crossings the ECSA-HC intervention names explicitly (S37) — and Angola's Kasai/Kwango borders
are porous (SPAR C11 = 47). But **none of Tanganyika, Haut-Katanga, Kasai or Kwango appears in WHO's
affected-province list**, and the outbreak's geographic centre of gravity remains the Ituri / North Kivu /
Uélé axis. All three rest on the floor and are held above zero mainly by the air term. That ECSA-HC's
named crossings are on the *least*-exposed border in this set is itself worth noting: the programme is
built around trade volume, and trade volume is not where this outbreak's risk currently is.

---

## 6. `ANY_NEIGHBOUR`

`ANY = 1 − ∏ᵢ(1 − pᵢ)` evaluated on the **unrounded** per-country probabilities, then clamped into
`[maxᵢ pᵢ, Σᵢ pᵢ]` of the published 2-dp values.

| event | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| `imported_case` | 0.07 | 0.14 | 0.20 | **0.26** |
| bounds `[max, Σ]` | [0.03, 0.11] | [0.06, 0.16] | [0.09, 0.24] | [0.11, 0.29] |
| `local_transmission` | 0.01 | 0.03 | 0.04 | **0.06** |
| bounds `[max, Σ]` | [0.01, 0.09] | [0.01, 0.09] | [0.02, 0.10] | [0.03, 0.11] |

**The independence assumption, stated.** Approximate independence across neighbours is what the task
specifies. It is not literally true — a regional surge, a control collapse, or a westward shift of the
front would raise several countries together. The model quantifies exactly that: aggregating *within* each
control regime and then mixing (the regime-correlated counterpart) gives **0.2428** at +4 rather than the
independence value **0.2598**, so the correlation-induced overstatement is about **0.017**, just outside
the 2-dp rounding this week. Both are printed by the model script, at all four horizons and for both
events. The published figure is the independence one, as specified; a reader who prefers the correlated
treatment should read 0.24 rather than 0.26.

Note also that `ANY` cannot be reproduced from the *published* column: with eight or nine of nine values
resting on the 0.01 rounding floor, naive independence over the published figures reads 0.105 for
`local_transmission` +4 against a true 0.063. The floor is an artefact of two-decimal reporting, not a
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
of zero importations across 2,394 DRC source cases); Uganda also receives the ECSA-HC uplift, since it is
in the covered list.

| alt-frame neighbour | imp +1 | +2 | +3 | **+4** |
|---|---|---|---|---|
| **Uganda** | 0.18 | 0.32 | 0.42 | **0.49** |
| South Sudan | 0.03 | 0.06 | 0.09 | 0.11 |
| Rwanda | 0.01 | 0.03 | 0.04 | 0.05 |
| *(others unchanged; Kenya removed)* | | | | |
| **ANY_NEIGHBOUR (alt)** | 0.24 | 0.41 | 0.53 | **0.62** |

**Read Uganda's 0.49 with care** — it is the most extrapolated number produced anywhere in this run. It
applies a Jeffreys-mean rate estimated from a *zero* count over 2,394 source cases forward across a window
carrying ~2,260 source cases, and multiplies by the 1.68 regime factor. The maximum-likelihood reading of
the same evidence is 0, and the declaration itself is direct evidence that the corridor has stopped
carrying the virus. It is published here as a scenario precisely because it is not robust enough to publish
as a forecast — but it establishes the order of magnitude of what the frame decision is worth: the
aggregate more than doubles, 0.26 → 0.62.

---

## 7. Leading indicators to watch

1. **Whether the plateau breaks, and in which direction.** This is the top item for the third week running,
   but the question has changed: it is no longer "was the rebound a blip" — two weeks at ~586 say it was
   not — but "is 586 the new level". The projection runs at 77.8/day against 83.7 realised and 84.2
   nowcast. If incidence simply holds at 84.2/day, ANY `imported_case` +4 is **0.275** rather than 0.26; at
   −25% it is 0.21. The value to watch is the **2026-09-20 Sunday cumulative**, which closes this run's +1
   window.
2. **Where the North Kivu front goes next.** V4 rests on a single new health zone, and the corridor
   arithmetic is steep in that direction. A named zone in **Kanyabayonga** (adjacent to Kayna, further
   south on the RN2), **Rutshuru** or **Nyiragongo** would put active transmission inside the Goma
   catchment and would move Rwanda to the top of this table immediately — a larger single-week move than
   anything in this forecast series so far. Equally, **Bas-Uélé growing beyond three health zones** (CAR),
   **Tanganyika** (Tanzania, Zambia) or **South Kivu beyond one zone** (Burundi, Rwanda) should move the
   corresponding `C` at once.
3. **Data integrity of the INSP feed — now a live regression.** The 2026-09-12 grid returned a nonsense
   recovered figure and the mirror has fallen two days behind, so the anchor is single-pathed. Watch
   whether the mirror's `latest_date` catches up, whether the recovered and isolation columns resume, and
   re-run the §1.1 coherence audit every round. A second consecutive week of a single-pathed anchor would
   justify widening the source-pressure interval.
4. **The two suspected-case columns, still the only in-repo indicators that are badly stale.** Both
   `national_cumulative_suspected_cases` and `…_under_investigation` last read **2026-08-04** (270 and
   13,393) — now 42 days. Their return is the cleanest in-repo read on whether geographic reach is still
   widening.
5. **`national_suspected_cases_in_isolation`** — 837 on 2026-09-10, series maximum 896 on 2026-08-28,
   seven-day mean 827.6 and rising. A sustained run back above 880 alongside the plateau would justify
   pushing the erosion weight past 0.20; a fall into the 600s would justify reversing V6.
6. **Uganda's status in the repository.** The dashboard has been frozen for seven weeks and the staleness
   discount has passed 1.17 τ. A resumed feed, even showing nothing new, resets the discount and raises the
   blend back toward 50/50 — worth **+0.07** on ANY +4 at the extreme (see the τ sensitivity). A **new
   Uganda case** would reverse the declaration and invalidate the §4.4 phase-2 calibration outright.
7. **Any confirmed case in a neighbour.** The first detected importation anywhere sets `ANY_NEIGHBOUR
   imported_case` to 1.0 and moves the whole question to `local_transmission`. Given §4.3, the country most
   likely to *have* one without it yet being detected is still CAR — more so than last week, not less.
8. **ECSA-HC programme milestones.** S37's intervention includes **baseline readiness assessments** per
   country. If those are published, they would replace the uniform 1.08 with a sourced, per-country
   detection input — the single most valuable thing that could arrive for this model's weakest parameter.
   The unconfirmed report that Kenya assesses itself "81% ready" with 450,000 travellers screened is the
   kind of figure to look for from an authoritative source.
9. **Border-measure changes, in both directions.** Per S10 a closure *displaces* flow to less-monitored
   routes, and per S27 the whole apparatus of travel restriction bought only ~20% relative risk reduction in
   2014. Two live items: CDC's commercial-boarding ban for anyone in the DRC within 21 days (S35), whose
   displacement effect would land on regional hubs — Nairobi first; and any hardening on the South Sudan
   and Uélé corridors, which can raise the undetected share while lowering the detected count.
10. **Whether V2 keeps under-nowcasting.** Its first out-of-sample test went marginally against it (§4.1).
    Re-estimating the day-of-week factors is cheap and the exposure is 0.003; a second miss in the same
    direction should retire the correction in favour of the naive pro-rate.

---

## 8. Material revisions vs the 2026-09-08 prior

`ANY_NEIGHBOUR imported_case` at +4 goes **0.25 → 0.26**; +3 0.20 → 0.20; +2 0.14 → 0.14; +1 0.07 → 0.07.
`local_transmission` +4 holds at 0.06. **Rwanda 0.04 → 0.05** and moves to second; **South Sudan holds at
0.11** (its +3 ticks 0.08 → 0.09); CAR, Burundi, Republic of the Congo, Kenya, Tanzania, Zambia and Angola
are **unchanged at 2 dp**. Seven of eighty published values moved.

**The single most important thing to understand about this round** is that the aggregate rose while the
underlying hazard fell. Expected importation events into the nine went **0.961 → 0.942** under the regime
mixture; what rose is Σᵢ wᵢ·dEffᵢ, **0.533 → 0.570**, because seven of the nine neighbours are inside a
newly sourced regional detection programme. **This week's increase is a visibility effect.**

| # | Revision | Effect on ANY imp +4 |
|---|---|---|
| **V1** | **A partial regression in the INSP feed (§1.1).** The column-transposition fix holds and the coherence audit finds nothing, but the 2026-09-12 grid returned `recovered = 7` (correctly excluded by the combined CSV) and the mirror has fallen two days behind, so **the anchor is single-pathed again**. Last week's anchor (6,604 / 3,175) is confirmed unchanged | 0 on the numbers; **restores a data uncertainty that last week retired** |
| **V2** | **The completion factor is generalised, and tested (§4.1), warrant S31.** Four fit windows now agree to 0.11 pp (Sunday 0.893–0.900, always the lowest day). Week ending 09-13 nowcasts to **589**. First out-of-sample test: the 09-08 nowcast of 577 against a realised **586** — V2 was 1.5% low and the naive pro-rate was 0.3% high, so **the naive factor won this round**. Kept, with the caveat, because the exposure is 0.003 and one week is one week | **−0.003** vs the naive pro-rate |
| **V3** | **Recency-weighted bias correction; the back-test reaches seven points (§4.1), warrants S26, S38, S23.** The 09-08 run under-projected (581 vs 672, ratio 0.865) — the third under of seven and the second in a row — and the 09-01 window, now fully observed, re-reads at 0.872. The seven ratios split cleanly into a growth phase that over-projected and a plateau phase that under-projects, so the log-mean is weighted with a 3-run half-life: **1.075 → 1.013**, half-strength factor **0.965 → 0.994** | **+0.006** vs the unweighted method |
| **V4** | **Geography moves south; `C_Rwanda` 0.111 → 0.128 (§4.2), source S36.** WHO DON 2026-DON617 (2026-09-10) adds **Kayna, North Kivu** — 60 → 61 health zones, North Kivu 15/34 → 16/34. Kayna is in Lubero territory on the RN2, ~210 road-km from Goma against 250–350 km for the previously named belt, so the front has moved **toward** the region's largest corridor. Rwanda passes Burundi on raw hazard and becomes second on `imported_case` | **+0.001** on the aggregate; **the ranking change is the point** |
| **V5** | **ECSA-HC detection uplift, 1.08 for seven of the nine (§4.3), source S37.** A six-month World Bank HEPRR-funded intervention at 33 priority PoEs along 16 corridors covers Rwanda, Burundi, South Sudan, Zambia, Tanzania, Kenya and Angola — **not CAR, not the Republic of the Congo**. Applied post-clip and to `d` only, so `local_transmission` is untouched. Σ w·dEff rises 0.533 → 0.570 | **+0.003**, and it *redistributes*: the seven covered countries up, CAR and the Republic of the Congo down as κ falls |
| **V6** | **Erosion regime weight 0.17 → 0.18 (§4.5), restoring the 09-08 cut.** That cut named its own reversal criterion — no new expansion evidence — and DON617 supplies it, directionally (south, down the RN2). Supporting: a two-week plateau rather than a resumed decline, and isolation load's 7-day mean up 813 → 828. Mean multiplier 1.64 → **1.68** | **+0.004** |

Also, and working the other way: **the pooled calibration fell 6.4%** (8.79 → 8.23 × 10⁻⁵/case). The
zero-observation denominator grew 6,616 → **7,212**, pulling route (ii)'s mean down 8.3%; and the staleness
discount deepened past 1.17 τ (w_route_i 0.184 → **0.156**). κ itself fell 12.4%, because Σ w·d_eff — the
quantity it is divided by — rose on V4 and V5. Together these are worth roughly **−0.005** on ANY +4, and
they are why the aggregate rose by only 0.009 when the revisions summed to +0.014.

Four things did **not** change: the neighbour set (§2.2), the `A_i` air vector and its ~11% share, the
`R`/`q` anchor on Uganda's realised 5/15, and `A_DET[0] = 0.55` — which received its first external check
from S39 (Uganda's realised 6-day detection interval) and was deliberately not re-fitted on it.

---

## 9. Key uncertainties

- **The projection is still below the most recent observation, for the second round running.** The
  five-week fit reads −1.2%/week and projects 77.8/day, against 83.7/day realised in the last full week and
  84.2/day nowcast in the current one. The gap has narrowed (it was 70.7 vs 82.4 last week) because V3's
  recency weighting removed most of the downward bias correction, but the sign is unchanged. If the plateau
  holds, ANY +4 is **0.275**; if a decline resumes at −10%/week it is about **0.23**. I have kept the fit
  rather than overriding it, because overriding a fit with the latest point is how a forecaster chases
  noise — but **three** consecutive under-projections would be a reason to change the projection method
  itself, not just its bias correction.
- **The frame (§2.1) remains the largest structural uncertainty, and this is the third round it has been
  live.** The Uganda arm has been declared over (S40, 25 August). The published CSV keeps the specified
  `DRC;Uganda` frame because the repository — the designated source of outbreak data — carries no
  declaration and the task enumerates the nine-country set. But under the alternative frame the correct
  target set is **Uganda plus eight** (Kenya drops out), Uganda is the highest-risk member by a wide
  margin, and the aggregate more than doubles to ~0.62 at +4 (§6.1). **Nothing in the published CSV covers
  that scenario.**
- **V3's half-life is a structural prior fitted on seven points, and it is doing real work.** The
  correction moves from ×0.965 (unweighted) to ×0.994 (half-life 3), worth +0.006 on the headline. Half-life
  2 gives 0.262 and half-life 5 gives 0.258, so the choice is worth ±0.004 inside a defensible range — but
  the *regime* argument that motivates it (growth phase over-projects, plateau under-projects) is an
  interpretation of seven numbers, and S26's whole point is that recalibration on few points overfits. The
  half-strength shrinkage is the guard; it may not be enough.
- **V2's first out-of-sample test went against it**, marginally (§4.1). The correction is retained on the
  strength of a 54-day fit in which Sunday is the lowest day in all four windows, but the one week that can
  be checked had a Sunday that behaved like an average day. The exposure is small (0.260 vs 0.263) and the
  direction is conservative, but this is a correction with a losing record of 0–1.
- **V4's magnitude is my judgment, and half of it rests on a road distance from a static geography
  reference**, not from an outbreak source. WHO named Kayna; nobody has published how far Kayna's cases are
  from the Goma–Gisenyi flow, or whether the Kayna cluster is connected to Goma-bound movement at all. If
  Kayna is an isolated introduction with no southward chain, `C_Rwanda` should not have moved; if it is the
  leading edge of a southward wave, +15% is far too small.
- **V5's magnitude is my judgment, and it moves the two most vulnerable countries down.** 1.08 for a
  programme in its first month is not derived from anything; it is calibrated only against 1.25 for a
  deployed asset and 1.05 for a meeting. And because κ is calibrated against Σ w·dEff, crediting seven
  countries mechanically demotes the two that are not covered — CAR and the Republic of the Congo — which
  are precisely the two with the weakest control. That is the right *direction* for the observable event
  and the wrong direction for the underlying risk, and readers should take CAR's raw hazard rank (second)
  at least as seriously as its published 0.03.
- **`local_transmission` may still be too low.** The 2014 precedent implies ~50% of introductions produced
  onward generations against this model's 13–32%; S17's 0-of-2 in a prepared Uganda implies less. If the
  neighbour that receives an importation is one of the weak-control pair (CAR at loc/imp 0.321, Republic of
  the Congo at 0.281), the 2014 figure is the better guide and these values are roughly half what they
  should be. S18's "susceptible to substantial outbreaks but at lower risk of introductions" is a direct
  warning that the small number here belongs to the importation step, not to the consequence.
- **Rounding destroys most of the `local_transmission` ranking** — eight of nine values sit on the 0.01
  floor at 2 dp, and CAR and Burundi are tied at 0.03 on `imported_case` +4 where the unrounded values
  differ by 14%. The unrounded table in §5 is the usable ordering, and it is **not** the `imported_case`
  ordering.
- **τ = 42 d and the exponential staleness form remain a labelled structural prior, and the range is now
  wide.** The discount has passed 1.17 τ and its influence keeps shrinking, but the defensible span is
  ANY +4 = **0.236** (τ = 21 d, w_route_i 0.048), through **0.260** published (τ = 42 d, w_route_i 0.156),
  to **0.331** (no discount, the 50/50 blend). One standing tension: the WHO declaration substantively
  *confirms* Uganda recorded no further cases through 25 August, which argues the frozen observation is not
  stale in substance. Applying that would raise route (i)'s weight while simultaneously lowering its level
  (a larger phase-2 denominator), so the net effect is small and ambiguous; the in-repo-only computation is
  kept as the headline for data discipline.
- **The zero-neighbour-case state is verified from two authorities but is still a web-sourced input.** The
  repository contains no neighbour-country data at all, so route (ii)'s zero numerator cannot be
  established in-repo. S36 (WHO, 2026-09-10) and S40 (ECDC, 2026-09-14) agree, and the state is a
  *negative* one that would be widely reported if it changed — but it is not an in-repo datum.
- **The anchor row is single-pathed and the sitrep behind it produced one demonstrably wrong value**
  (§1.1). The two values used (7,200 / 3,475) are corroborated by a same-week external reconciliation
  check, and they are coherent with the series, so the risk is low — but it is higher than last week.
- **Structural priors, labelled as such:** the `A_i` air vector and its ~11% share; the exponential
  staleness form and τ; the three regime multipliers (×1, ×4, ×8) and their weights; the V4 `C_Rwanda`
  split and the V5 uplift magnitudes; V3's 3-run half-life and half-strength shrinkage; the 0.93 damping
  factor and 1.45 growth cap; the `E_READY` readiness multipliers; `G_BASE`/`A_DET`; and the 0.01 reporting
  floor. None of these is derived from current-outbreak data.

---

## 10. Self-check

`scripts/spread_forecast_selfcheck_2026-09-15.py` re-derives every expectation from the specification and
from `data/processed/` **without importing the model**, so a shared bug cannot pass unnoticed. **909
checks passed, 0 failed:**

- header matches the specified column list exactly; **80 rows**; **8 rows per neighbour + 8 `ANY_NEIGHBOUR`**
- horizon dates independently re-derived as the next four Sundays on/after `forecast_date` (2026-09-20,
  09-27, 10-04, 10-11); `days_from_anchor` = **8/15/22/29**, each re-checked against the anchor
- anchor is the newest dated confirmed-case row in `DRC_numerical_data_daily.csv`, is a Saturday, and
  precedes `forecast_date`
- `forecast_date`, `anchor_date` and `source_countries` correct on every row; every probability written to
  exactly 2 dp
- country set is exactly the nine neighbours plus the aggregate; **DRC, Democratic Republic of the Congo,
  Uganda, France, Germany, United States, Sudan, Malawi and Mozambique all confirmed absent** as
  `neighbour_country`
- every probability ∈ [0,1] and strictly interior — no 0.00 and no 1.00 anywhere
- non-decreasing across +1 → +4 for every neighbour and event, aggregate included
- `local_transmission ≤ imported_case` at every neighbour × horizon
- `maxᵢ pᵢ ≤ ANY ≤ Σᵢ pᵢ` for both events at all four horizons, plus a floor-free independence lower bound
- **schema parity with the published prior**: header, `neighbour_country` ordering, `event` ordering,
  `horizon` ordering and the `days_from_anchor` column all match `forecasts/spread/2026-09-08_full.csv`
  row-for-row, and the seven values that moved are listed explicitly

`scripts/spread_forecast_evidence_2026-09-15.py` additionally runs **53 checks, 0 failed**: the coherence
and CFR-band audit, the recovered-cases extraction fault and its correct exclusion, the mirror's two-day
lag and its exact agreement where it reaches, the horizon derivation, the day-of-week factor's stability
across four windows, the generalised completion function's reduction to the weekly case, the out-of-sample
test of last week's nowcast, the seven-point back-test with and without recency weighting and with a
nowcast-free cross-check, the DON617 geography arithmetic behind `C_Rwanda`, the calibration recomputed
from scratch, and the Uganda in-repo record including the realised 5/15 that anchors `R`.
