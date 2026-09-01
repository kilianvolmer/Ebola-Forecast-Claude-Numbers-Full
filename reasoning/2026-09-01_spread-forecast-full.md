# Cross-border spillover forecast — 2026 Bundibugyo virus (BDBV) outbreak

**forecast_date:** 2026-09-01 (Tuesday, run context)
**anchor_date:** 2026-08-30 (Sunday) — newest DRC date whose cumulative confirmed-case figure is
*determined* from `data/processed/` (§1.1, V1)
**anchor value:** DRC cumulative **6,100 laboratory-confirmed cases**; the corroborating doubly-pathed
2026-08-28 row reads **5,945 confirmed / 2,862 confirmed deaths / 1,327 recovered / 896 suspected in
isolation**
**source (affected) countries:** `DRC;Uganda`
**forecast targets:** the nine land-border neighbours of DRC ∪ Uganda, minus the affected countries

**outputs**
- forecast CSV: `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/spread/2026-09-01_full.csv` (80 rows)
- model script: `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/spread/2026-09-01_spillover_model.py`
- model input (country capacity): `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/spread/2026-08-04_spar_capacities.json` (WHO e-SPAR 2024, unchanged — reused)
- evidence / uniqueness proof / back-test / sensitivity: `/home/user/Ebola-Forecast-Claude-Numbers-Full/scripts/spread_forecast_evidence_2026-09-01.py`
- independent CSV self-check: `/home/user/Ebola-Forecast-Claude-Numbers-Full/scripts/spread_forecast_selfcheck_2026-09-01.py`

**prior:** `reasoning/2026-08-25_spread-forecast-full.md` + `forecasts/spread/2026-08-25_full.csv` +
`forecasts/spread/2026-08-25_spillover_model.py`. Read and used as a prior only; §8 documents the seven
material revisions. The architecture is retained unchanged.

**headline:** `ANY_NEIGHBOUR imported_case` at +4 goes **0.36 → 0.27**. Three things drive it: the DRC
epidemic has **turned** (weekly confirmed 640 → 564 → 515, the first two consecutive declines of the
outbreak); the anchor is a Sunday so the +1 window is 7 days rather than last week's 10; and a five-run
back-test of this model's own source projections shows a persistent ~15% over-projection that is now
corrected. Partly offsetting, the erosion regime weight rises on WHO's 2026-08-28 finding of "continued
expansion of the outbreak into new health zones" and a new in-repo maximum in suspected-case isolation
load. Separately, the *ranking* is materially re-cut for the first time: WHO's naming of the six affected
provinces replaces what had been an unevidenced guess about where transmission is, moving **Central
African Republic up 44%** and **Rwanda down 20%** on the underlying hazard.

---

## 1. Evidence base

### 1.1 In-repo outbreak data — the source of every case, death and incidence figure

**DRC** — `data/processed/DRC_numerical_data_daily.csv` (100 dated rows, 2026-05-14 → 2026-08-30).
Provenance in `DRC_numerical_data_daily_metadata.json`: INSP situation reports, mirrored per-indicator via
`https://github.com/INRB-UMIE/BDBV2026-Data` and, for days the mirror has not yet absorbed, scraped
directly from the INSP post grid.

**V1 — the column-fault problem, now solved and validated.** The scrape path mis-assigns extracted values
to indicator labels on a growing share of rows. Nine rows are faulted; `scripts/spread_forecast_evidence_2026-09-01.py`
§1 re-derives every one by exhaustive enumeration of all injective assignments of the extracted values to
{confirmed, deaths, recovered}, keeping only those that satisfy

1. the bracket set by the nearest **trusted** rows either side of the faulted date,
2. `deaths ≤ confirmed` and `recovered ≤ confirmed`,
3. a rate cap: no value may exceed the previous trusted value by more than **three times the largest daily
   rise ever observed** in that indicator.

Exactly one maximal assignment survives for every faulted row:

| row (INSP SitRep) | as labelled | forced assignment | unassignable |
|---|---|---|---|
| 2026-08-12 (N°90) | conf 4,665 · deaths 634 · rec 2,184 | conf **4,665**, deaths **2,184** | 634 |
| 2026-08-13 (N°91) | conf 4,727 · deaths 749 · rec 2,214 | conf **4,727**, deaths **2,214** | 749 |
| 2026-08-14 (N°92) | conf 4,843 · deaths 777 · rec 2,272 | conf **4,843**, deaths **2,272** | 777 |
| 2026-08-18 (N°96) | conf 5,208 · rec 2,476 | conf **5,208**, deaths **2,476** | — |
| 2026-08-21 (N°99) | conf 2,606 · rec 5,458 | conf **5,458**, deaths **2,606** | — |
| 2026-08-23 (N°101) | conf 2,680 · rec 1,215 | deaths **2,680**, rec **1,215** | — |
| 2026-08-27 (N°105) | conf 2,824 · rec 1,318 | deaths **2,824**, rec **1,318** | — |
| 2026-08-29 (N°107) | conf 2,911 · rec 1,366 | deaths **2,911**, rec **1,366** | — |
| **2026-08-30 (N°108)** | **conf 39 · rec 6,100** | **conf 6,100** | **39** |

The three unassignable values (634, 749, 777) sit squarely inside the August range of the *point-in-time*
`national_suspected_cases_in_isolation` column (570–896), which is where they almost certainly belong. The
value **39** matches nothing and is discarded. The 2026-08-06 row (SitRep N°84) is dropped outright: its
grid returned daily deltas, not cumulatives (confirmed "5", deaths "53", recovered "3").

**The anchor row, 2026-08-30, in detail.** Brackets alone leave 6,100 ambiguous — it clears the lower
bound of all three cumulative series. The rate cap resolves it. Largest daily rise ever observed in each
indicator: confirmed **369**, deaths **236**, recovered **54** (all on trusted rows). Calling 6,100
*deaths* would mean **+3,238 over two days = 1,619/day, 6.9× that maximum**, and would put deaths above
confirmed (a CFR near 100% against the ~48% the series carries). Calling it *recovered* would mean
**+4,773 = 2,386/day, 44× the maximum**. Only *confirmed* survives, at **+155 over two days = 77.5/day —
0.2× its own maximum**, against the **73.6/day** that same week actually ran at.

**Why the reconstruction is now trusted enough to anchor on.** The 08-25 run reconstructed 08-21 and 08-22
by the same rule and used the result *only* as a corroborating check. This week's file carries an
**intact** 08-22 row — **5,514 confirmed / 2,642 deaths / 1,200 recovered**. Last week's reconstruction of
that row (deaths 2,642, recovered 1,200) is an **exact match**, and its reconstruction of 08-21 (confirmed
5,458) falls correctly inside the now-observable bracket (5,375, 5,514). That is a clean out-of-sample
test, and it is why the rule is promoted from check to evidence this week.

*Corroboration of the anchor.* The 2026-08-28 row is carried by **both** in-repo paths — the combined
daily CSV *and* the INRB-UMIE per-column mirror recorded in the metadata
(`github.files[...].latest_date = 2026-08-28`; confirmed 5,945, deaths 2,862, recovered 1,327, isolation
896). The anchor is two days beyond it, on a single path, and the implied 77.5/day rate between them is
consistent with everything around it.

*Weekly confirmed incidence.* Week-endings are Sundays (verified: 2026-08-09, 08-16 and 08-30 are all
present in the file and all Sundays). The anchor **is** a Sunday, so — unlike the last five rounds — there
is no partial anchor week to pro-rate.

| week ending (Sunday) | 07-19 | 07-26 | 08-02 | 08-09 | 08-16 | 08-23 | **08-30** |
|---|---|---|---|---|---|---|---|
| raw new confirmed | 460 | **839** | 540 | 579 | **640** | 564 | **515** |
| backlog-adjusted | 759 | 540 | 540 | 579 | 640 | 564 | 515 |
| per day | 65.7 | 119.9 | 77.1 | 82.7 | 91.4 | 80.6 | **73.6** |

**V2 — the epidemic has turned.** The series peaked at **640** in the week ending 08-16 and has fallen
twice since: −12% to 564, then −9% to 515. These are the first consecutive weekly declines of the
outbreak. The log-linear fit over the last five weeks now reads **−1.2%/week**, where last week it read
+4.6%/week. The 2026-07-22 backlog week (cumulative confirmed 2,536 → 2,905 in one day, +369 against a
60–80/day background) has aged **out** of the five-week fit window entirely, so the raw and
backlog-adjusted fits are now identical and the `W_ADJ` weight that mattered so much last week is
immaterial this week.

*Back-test of all five completed prior rounds* (`scripts/spread_forecast_evidence_2026-09-01.py` §3; each
run's own +1 window, anchor → +1 horizon, realised increment read from the current de-transposed series):

| run | +1 window | span | projected | realised | proj/real |
|---|---|---|---|---|---|
| 2026-07-28 | 07-25 → 08-02 | 8 d | 877 | 602 | 1.46 |
| 2026-08-04 | 08-02 → 08-09 | 7 d | 688 | 579 | 1.19 |
| 2026-08-11 | 08-08 → 08-16 | 8 d | 654 | **812** | **0.81** |
| 2026-08-18 | 08-15 → 08-23 | 8 d | 738 | 640 | 1.15 |
| 2026-08-25 | 08-20 → 08-30 | 10 d | 886 | 725 | 1.22 |

Geometric mean **1.145**, arithmetic mean 1.165 — four overs, one under, and the last three rounds have
all over-projected. That is the basis of **V3** (§4.1).

*Other in-repo signals.* `national_suspected_cases_in_isolation` reads 737 (08-20) → 808 (08-22) → 792
(08-24) → 770 (08-25) → 843 (08-26) → **896 (08-28, a new series maximum**, above the previous 837 on
08-19). `national_suspected_cases_under_investigation` still reads **14,673 (2026-08-05)** and has had no
value for 25 days.

**Uganda** — `data/processed/uganda/numerical_data_uganda_cases.csv` (daily, 2026-05-15 → 2026-07-28) and
`numerical_data_uganda_numerical_values.csv` (MoH dashboard snapshot, as-of 2026-07-28, per
`numerical_data_uganda_metadata.json`, whose `dashboard_updated_relative` field now reads "Updated 35 days
ago"). **Both files are byte-identical to the 08-04, 08-11, 08-18 and 08-25 rounds** — a fifth week
frozen:

- cumulative confirmed **20** — of which **15 imported** and **5 locally acquired**; 2 deaths; 18 recoveries
- **last confirmed case 2026-06-21** → **72 days** before `forecast_date`
- **0 active contacts under follow-up**; 821 of 831 listed contacts completed 21-day follow-up; **0 current admissions**
- 5,465 travellers screened; 2,105 inbound / 1,714 outbound; 604 alerts (594 verified); 3,525 persons tested
- case-free days **verifiable in-repo**: **37** (2026-06-21 → 2026-07-28)

Uganda contributes three things, all in-repo, none of them forward hazard: the **realized importation
precedent** (15 detected importations of this exact virus in this exact outbreak — nothing else in the
evidence base is as directly relevant); the **realized onward-transmission ratio** (15 imported → 5 locally
acquired, a crude R_eff ≈ **0.33** for an introduced case under a competent activated response, which
anchors the model's `R` parameter and matches Toth et al.'s controlled R_c ≈ 0.3); and the **realized
effect of a hardened corridor** (37 verifiable case-free days across 2,394 further DRC confirmed cases
with zero further importations — route (i) of the calibration).

### 1.2 Web sources — methods, parameters, precedent, and (newly, and explicitly) geography

**No current-outbreak case, death, incidence or risk *probability* below comes from the web.** S1–S25 are
carried forward from earlier rounds (full annotations there and in the model docstring). **S26–S30 are new
this week, all accessed 2026-09-01.**

Three of this week's revisions do take something from the web that earlier rounds did not, and it is worth
being exact about what: **V4** takes the *geography* of the outbreak (which provinces are affected), **V5**
takes the *international case-distribution state* (which countries have reported a case), and **V6** takes
WHO's *qualitative risk posture*. None is a numeric outbreak figure, all three come from a single
authoritative source (WHO Disease Outbreak News), and none is converted into a probability by anything
other than my own documented judgment. The justification for using them at all is that they replace
assumptions the 08-25 run had itself flagged as its two largest unevidenced weaknesses (§9 of that file:
"location of active transmission (structural prior)" and "the zero-neighbour-case state is framing-derived,
not an in-repo datum … the single assumption most worth verifying"). Deliberately **not** used: the
current-outbreak spillover *probabilities* and country rankings published by other forecasters — a Lancet
Infectious Diseases stochastic modelling study of this exact question, a medRxiv airline-importation
assessment, and an epistorm dissemination report all surfaced in search. Adopting another forecaster's
numbers would not be an independent estimate. (**S13** — the Fanelli medRxiv preprint, carried in earlier
rounds for structure only — is dropped from the list below for the same reason, and nothing in this model
depends on it; the numbering is left unchanged so earlier rounds' citations still resolve.)

| # | Source | What was taken |
|---|---|---|
| S1 | Althaus CL. *Ebola superspreading.* Lancet Infect Dis 2015. <https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(15)70135-0/fulltext> | NB offspring dispersion **k = 0.18** |
| S2 | Toth DJA et al. Emerg Infect Dis 2015;21(8). <https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article> | Branching-process P(outbreak \| one introduction); **R_c ≈ 0.3** controlled |
| S3 | Gostic KM et al. eLife 2015;4:e05564. <https://elifesciences.org/articles/05564> | Syndromic screening misses ~half of infected travellers → PoE weighted least in the detection composite |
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
| S22 | Djaafara BA et al. Am J Epidemiol 2021;190(4):642–651. doi:10.1093/aje/kwaa212. <https://pmc.ncbi.nlm.nih.gov/articles/PMC8024054/> | The 42-day criterion corresponds to end-of-outbreak confidence **well below 95%**; incomplete ascertainment lengthens the wait |
| S23 | McGough SF et al. PLOS Comput Biol 2020;16(4):e1007735. <https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1007735> | Warrant for down-weighting stale surveillance: "the delay distribution of **very old reports is no longer relevant** to inform current reports" |
| S24 | WHO DON 2023-DON433. <https://www.who.int/emergencies/disease-outbreak-news/item/2023-DON433> | Uganda SVD 2022-23: 164 cases, nine districts incl. Kampala, **314,603 travellers screened at PoE → four suspected, all negative**, no exports |
| S25 | WHO DON 2024-DON548. <https://www.who.int/emergencies/disease-outbreak-news/item/2024-DON548> ; CDC. <https://archive.cdc.gov/www_cdc_gov/marburg/outbreaks/rwanda-2024.html> | Rwanda Marburg 2024: 66 cases, districts incl. **Rubavu** (facing Goma), risk assessed "low", no exports |
| **S26** | **Rumack A, Tibshirani RJ, Rosenfeld R. *Recalibrating probabilistic forecasts of epidemics.* PLOS Comput Biol 2022;18(12):e1010771. doi:10.1371/journal.pcbi.1010771.** <https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1010771> | **New.** A recalibration "can be applied to a **black-box forecaster given retrospective forecasts and observations**". Their ensemble deliberately includes a **"null" (no-correction) component** which "prevents overfitting and decreases variance", and they note the parametric method needs only two training seasons while the nonparametric needs four. Warrant for **V3**, and specifically for applying it at **half** strength on five points. *Honest caveat:* they recalibrate whole predictive **distributions** via a PIT transform; V3 is a plain multiplicative correction to a **point** projection. The principle is theirs, the specific form is mine |
| **S27** | **Otsuki S, Nishiura H. *Reduced Risk of Importing Ebola Virus Disease because of Travel Restrictions in 2014.* PLOS ONE 2016;11(9):e0163418. doi:10.1371/journal.pone.0163418.** <https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0163418> | **New.** Importation hazard modelled as **λ_i = β / D_eff**, an inverse function of effective distance — independent corroboration of the functional form of `C_i` (S20). And: 2014's travel restrictions produced a median **absolute** risk reduction of **0.6%** and a **relative** reduction of only **~20%**. That is the quantitative reason PoE and border measures enter as a *weak* countervailing driver rather than a switch (§3, §5) |
| **S28** | **WHO DON 2025-DON566** <https://www.who.int/emergencies/disease-outbreak-news/item/2025-DON566> | **New, historical.** Uganda SVD Jan–Apr 2025: **14 cases (12 confirmed, 2 probable), 4 deaths**, last confirmed case 2025-03-14, declared over **2025-04-26**; **no exported cases**. Extends the modern basket |
| **S29** | **WHO DON 2025-DON589** <https://www.who.int/emergencies/disease-outbreak-news/item/2025-DON589> | **New, historical.** DRC Kasai / Bulape Health Zone EBOV 2025 (the 16th DRC outbreak): **64 cases (53 confirmed, 11 probable), 45 deaths, CFR 70.3%**, declared 2025-09-04, over **2025-12-01**; **no exported cases**. Extends the modern basket |
| **S30** | **WHO Disease Outbreak News 2026-DON616, published 2026-08-28** <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON616> ; corroborated on geography by **CDC Travel Health Notice, Level 3, last reviewed 2026-08-04** <https://wwwnc.cdc.gov/travel/notices/level3/ebola-democratic-republic-of-the-congo> | **New, and the source of V4/V5/V6.** Three things, none of them a numeric outbreak figure: **(a) geography** — six affected DRC provinces with their affected-health-zone counts: **Ituri (28), North Kivu (15, incl. Biena, Manguredjipa, Mutwanga), Tshopo (7), Haut-Uélé (6), Bas-Uélé (3, incl. Ganga, Viadana), South Kivu (1)**; **(b) international state** — confirmed cases reported in DRC, Uganda, **France (1)** and **Germany (2, diagnosed in DRC and treated in Germany)**, and in **no other country**; **(c) risk posture** — DRC risk "**very high** due to ongoing transmission and the **continued expansion of the outbreak into new health zones**", bordering countries "**high** due to sustained population mobility linked to cross-border trade and mining activities", rest of Africa and global "**low**"; "**Uganda, the Central African Republic and South Sudan are of particular concern for importation** given their proximity, high population mobility and connectivity", with CAR and South Sudan "further compounded by high humanitarian needs, population displacement, insecurity and underlying limitations in health-system capacity"; and "entry and exit health screening … in place at airports, ports and official land border crossings" while "movement through **informal border crossing routes** may occur". The CDC notice independently names Haut-Uélé and Tshopo at Level 3 with Ituri and North Kivu at a higher alert level |

*A reconciliation check, not an input.* WHO DON 2026-DON616 (published 2026-08-28) reports DRC cumulative
confirmed at **5,794**, which is exactly the in-repo 2026-08-26 value. The two independent records agree
to the case on a matching date. That materially raises confidence in the in-repo series generally and in
the de-transposition specifically — but the model's figures remain the in-repo ones.

---

## 2. Frame

**Source (affected) countries:** `DRC;Uganda`. Both are *sources* of spillover and **never appear as
`neighbour_country`**.

### 2.1 The Uganda end-of-outbreak declaration — the most material frame development of the round

**WHO declared the Uganda arm of this outbreak over on 2026-08-26**, six days before `forecast_date`,
after a 42-day countdown; Uganda's Ministry of Health had declared it over on 2026-07-28. Last confirmed
case 2026-06-21; last patient discharged from the Mulago National Referral Isolation Centre 2026-07-16.
Every figure in the declaration matches the in-repo Uganda files **exactly** — 20 confirmed, 15 imported,
5 locally acquired, 18 recoveries, 2 deaths, last case 2026-06-21. This resolves, in the affirmative, the
top-listed uncertainty of the 08-25 run.

**The published CSV nonetheless keeps the specified frame** (`source_countries = DRC;Uganda`, nine
neighbours), for three reasons:

1. The task specifies the source set and enumerates the nine-country neighbour set explicitly.
2. The **repository is the designated source of outbreak data**, and it carries no declaration — the
   Uganda files have not moved since 2026-07-28. Re-cutting the deliverable's country set on
   web-sourced status information would invert the stated data discipline on the one decision where it
   matters most.
3. **It makes no difference to the numbers.** Uganda's forward source pressure is zero under either frame
   (72 days case-free, 0 active contacts, 0 admissions), so the entire hazard is DRC-driven either way.

What the alternative frame *would* change is the **target set**, and that change is large. The model
computes it and the script prints it (§6.1): sources = DRC alone; **Uganda enters as a neighbour and is by
a wide margin the highest-risk one**; and **Kenya leaves the set entirely**, because Kenya borders Uganda,
not DRC. This is the top item for the next round and for the parent process to rule on.

### 2.2 Neighbour set

The union of DRC's and Uganda's land-border neighbours minus the affected countries. Static border
geography is used only to enumerate the set:

> Republic of the Congo · Central African Republic · South Sudan · Rwanda · Burundi · Tanzania ·
> Zambia · Angola · Kenya

*Exclusions.* DRC and Uganda (sources, not targets). **France (1 confirmed case) and Germany (2 confirmed,
diagnosed in DRC and treated in Germany)** are excluded exactly as the task framing directs — isolated
imported/medevac cases with no border adjacency. Sudan is excluded: it borders South Sudan and CAR, not
DRC or Uganda. Kenya has no DRC land border but is retained because it borders Uganda and is the region's
principal air hub (S19: Nairobi is the top destination from the Beni/Bunia/Goma/Kigali airport set). This
is the nine-country set WHO itself prioritised in 2018–20 (S6) with Kenya substituted for Uganda.

**Horizons.** Weekly reporting week-endings are **Sundays** (verified against the in-repo dates; 08-09,
08-16 and 08-30 are all present and all Sundays). The anchor is itself a Sunday, so all four windows are
exactly 7 days — the first time in six rounds that no window needs pro-rating. Derived independently in
`scripts/spread_forecast_evidence_2026-09-01.py` §2:

| horizon | horizon_date | weekday | days_from_anchor | window length |
|---|---|---|---|---|
| +1 | 2026-09-06 | Sunday | 7 | 7 days |
| +2 | 2026-09-13 | Sunday | 14 | 7 days |
| +3 | 2026-09-20 | Sunday | 21 | 7 days |
| +4 | 2026-09-27 | Sunday | 28 | 7 days |

Last week's +1 window was **10 days**; this week's is 7. That alone accounts for a large part of the fall
in the +1 aggregate (0.10 → 0.07) and should not be read as a change in weekly hazard.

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
| **proximity of active transmission to the border** | S30: six named affected provinces with health-zone counts (previously an unevidenced prior) | `C_i`, §4.2 |
| **days since last case** | in-repo: Uganda 72 d (37 verifiable); DRC transmission ongoing | Uganda forward pressure = 0; route (i) staleness |
| **movement / trade / mining / displacement corridors, border porosity** | S8, S9, S7, S11 for volumes; SPAR C11 for residual porosity; S30 names "cross-border trade and **mining** activities" and warns of "**informal border crossing routes**" | `C_i · S_i`, §4.2 |
| **realized importation precedent** | in-repo: Uganda 15 imported / 5 local. Modern era: eight post-2018 African filovirus outbreaks, **3,824 source cases, zero** detected importations into these nine (S12, S24, S25, S28, S29) | route (i); §4.4; comparators §3.4 |
| **countervailing PoE / border controls, preparedness** | S3 (screening misses ~half), S24 (314,603 screened → 4 suspected, all negative), S17 (1 of 2 caught), **S27 (travel restrictions ≈ 20% relative, 0.6% absolute risk reduction)**, S30 (screening in place at official crossings only), SPAR C5/C6/C8/C9/C11, S6 readiness tiering | `d_i` (detection), `R_i` / `q_i` (control), `S_i` (porosity) |
| **WHO's overall regional risk level** | S30, 2026-08-28: DRC **very high**; bordering countries **high**; rest of Africa and global **low**; PHEIC in force since 2026-05-17 | the three-regime control mixture, §4.5 — **not** converted into a probability |

**On WHO's risk level specifically.** It is a qualitative posture statement, not a calibrated probability,
and the historical record here is decisive: WHO rated the regional risk of the 2022–23 Uganda SVD outbreak
**high** (S24) and of the 2024 Rwanda Marburg outbreak **low** (S25), and **neither produced a single
cross-border case**. So the "high" for bordering countries is used the way it should be — as a reason to
weight the erosion regime up (V6), not as a number.

---

## 4. Model

Unchanged in architecture from the 08-25 run. `forecasts/spread/2026-09-01_spillover_model.py`.

### 4.1 Source pressure `N_w`

Log-linear fit to the last five Sunday-to-Sunday confirmed increments, projected forward with a damping
factor of 0.93 that pulls the weekly growth factor toward 1 — so a fitted *decline* flattens rather than
compounding, which is the conservative direction.

- fitted weekly growth **0.988** (−1.2%/week), base 553
- projection +1..+4: **546, 541, 535, 531** (total 2,153)
- **V3** bias correction ×0.935 → **511, 505, 500, 496** (total **2,012** = **71.9/day**)
- pipeline weeks, at realised counts: week ending 08-30 = **515**, week ending 08-23 = **564**

The corrected projection lands essentially on the most recently *realised* rate (73.6/day), which is the
point of the correction: the uncorrected fit's base (553) sits above the last observation (515) because
the smoother is still carrying the memory of the 640 peak.

**Uganda contributes zero forward source pressure** — 72 days case-free, 0 active contacts, 0 admissions.

### 4.2 Allocation weight `w_i = C_i · S_i + A_i` — **V4, the ranking revision**

Until this week the location of active transmission was an explicitly-labelled structural prior ("presumed
Ituri / North Kivu axis") and the 08-25 run named it the dominant uncertainty for the ranking. S30 replaces
it with sourced geography: **Ituri (28 affected health zones), North Kivu (15), Tshopo (7), Haut-Uélé (6),
Bas-Uélé (3), South Kivu (1)**. Two of those provinces — **Bas-Uélé** and **South Kivu** — were not in the
prior at all, and Bas-Uélé borders CAR.

The health-zone counts are used **ordinally** (which provinces, and which is dominant), not as numeric
weights; the flow evidence (S7–S11) still sets the scale. Only the *shares* carry meaning: κ is calibrated
against Σᵢ wᵢ·d_effᵢ, so a uniform rescaling of the whole weight vector cancels — but a rescaling of `C`
alone does not, because it changes the C:A ratio. `C` is therefore rescaled after re-cutting so the **air
term keeps 11.4% of total weight**, exactly its value in every prior run, where S19 justifies it. On that
common scale:

| neighbour | C (08-25) | **C (now)** | why |
|---|---|---|---|
| South Sudan | 0.200 | **0.222** | **Two** affected provinces abut it — Ituri (the dominant focus; Aru territory faces Morobo/Kajo-Keji) and Haut-Uélé (facing Ezo/Yambio/Tambura) |
| Rwanda | 0.150 | **0.111** | North Kivu is affected, but the *named* health zones (Biena, Manguredjipa, Mutwanga) are the Beni/Lubero/Rwenzori belt, ~250–350 road-km north of Goma–Gisenyi. The centre of gravity is north of the Rwanda corridor |
| Central African Republic | 0.060 | **0.086** | **Bas-Uélé is newly named affected** and borders CAR's Mbomou / Haut-Mbomou. The single largest proportional move, and the only one that is a genuine *addition* rather than a re-weighting |
| Burundi | 0.070 | **0.052** | South Kivu is affected, but by **one** health zone, unnamed |
| Republic of the Congo | 0.040 | **0.042** | Tshopo (7 HZ, Kisangani) sits on the Congo River — the corridor toward Kinshasa–Brazzaville is one province nearer than assumed |
| Tanzania | 0.040 | **0.031** | South Kivu marginal; Tanganyika province (Kalemie, facing Kigoma) not affected |
| Kenya | 0.035 | **0.029** | No DRC land border; unchanged in kind, its exposure lives in `A_i` |
| Zambia | 0.025 | **0.017** | Haut-Katanga still unaffected; the focus has moved further north |
| Angola | 0.020 | **0.013** | Kasai / Kwango still unaffected |

**Independent corroboration, deliberately not double-counted.** The same DON names **"Uganda, the Central
African Republic and South Sudan … of particular concern for importation"** — the same two countries the
province geography pushes up, arrived at by a different route, and notably *not* Rwanda. Following the
08-25 run's own rule ("adjusting a parameter because a new source agrees with it would be
double-counting"), that agreement is recorded but not used to move the values a second time.

`S_i` (residual porosity, from SPAR C11) and `A_i` (air) are unchanged.

### 4.3 Detection `d_i`, recognition `sv_i`, control `R_i`, `q_i`

All unchanged. `d_i` is a SPAR composite weighting PoE screening (C11) least, at 25%, on S3, S17, S24 and
now **S27**: if the full apparatus of 2014's travel restrictions bought only a ~20% relative reduction in
importation risk, a syndromic screening line at a land crossing is not a barrier that should carry much
weight. `R_i` is anchored on Uganda's realised 5/15 ≈ 0.33 and scaled by SPAR-derived control capacity;
`q_i = 1 − (1 + R/k)^(−k)` with k = 0.18 (S1).

Resulting parameters:

| neighbour | C | S | A | **w** | d | R | q | dEff |
|---|---|---|---|---|---|---|---|---|
| South Sudan | 0.222 | 2.21 | 0.010 | **0.501** | 0.33 | 0.64 | 0.24 | 0.41 |
| Central African Republic | 0.086 | 2.42 | 0.006 | **0.214** | 0.15 | 1.78 | 0.35 | 0.23 |
| Burundi | 0.052 | 2.42 | 0.010 | **0.136** | 0.26 | 0.68 | 0.25 | 0.34 |
| Rwanda | 0.111 | 1.00 | 0.022 | **0.133** | 0.54 | 0.51 | 0.21 | 0.58 |
| Republic of the Congo | 0.042 | 2.03 | 0.025 | **0.110** | 0.25 | 1.38 | 0.32 | 0.33 |
| Kenya | 0.029 | 1.21 | 0.030 | **0.065** | 0.58 | 0.39 | 0.19 | 0.63 |
| Tanzania | 0.031 | 1.00 | 0.012 | **0.043** | 0.45 | 0.69 | 0.25 | 0.51 |
| Angola | 0.013 | 1.61 | 0.018 | **0.039** | 0.48 | 0.99 | 0.29 | 0.57 |
| Zambia | 0.017 | 1.00 | 0.012 | **0.029** | 0.49 | 0.57 | 0.23 | 0.55 |

**Read the `w` column and the `dEff` column together.** On raw hazard, CAR is now **second** (w = 0.214,
above Rwanda's 0.133). On the *observable* event it is third, because its detection probability is the
lowest of the nine (d = 0.15, dEff = 0.23 against Rwanda's 0.54 / 0.58). The same evidence that raises
CAR's true importation risk lowers its probability of being seen. This is the S18 asymmetry, and it is the
single most important thing to understand about the table in §5.

### 4.4 Calibration of κ

Two routes to the pooled nine-neighbour *detected-appearance* rate per source confirmed case:

- **Route (ii), pooled zero-observation.** 6,112 source confirmed cases (DRC 6,100 − 8 at outbreak start,
  plus Uganda's 20), **zero** detected neighbour cases — a state now **verified** (V5, S30) rather than
  assumed. Jeffreys Gamma(0.5, n) mean **8.18 × 10⁻⁵**/case; 95th percentile 3.14 × 10⁻⁴; Hanley
  rule-of-three bound 4.91 × 10⁻⁴.
- **Route (i), Uganda-corridor extrapolation.** Phase 1 (to 2026-06-21): 1,040 DRC source cases → 15
  detected importations = 1.44 × 10⁻²/case. Phase 2 (2026-06-21 → 2026-07-28, post-hardening): 2,394
  source cases → **0** importations, Jeffreys mean 2.09 × 10⁻⁴. Divided by the reference d_eff (0.782)
  and multiplied over the nine countries' Σ w·d_eff (0.518) gives a pooled 1.38 × 10⁻⁴/case.
- **Staleness-discounted blend.** The Uganda observation window has now been frozen for **35 days**;
  w_route_i = 0.5·exp(−35/42) = **0.217** (was 0.257 at 28 days), w_route_ii = 0.783. τ = 42 d from S21;
  the exponential form is a labelled structural prior with the principle from S23.

**Blended pooled rate 9.41 × 10⁻⁵/case → κ = 1.82 × 10⁻⁴ per unit weight.**

*Five independent readings of the same quantity, for scale:*

| reading | rate per source case | ratio to central |
|---|---|---|
| this model, controls-hold regime | 9.41 × 10⁻⁵ | 1.0× |
| **this model, regime mixture (published)** | **1.58 × 10⁻⁴** | **1.68×** |
| post-2018 filovirus era, Jeffreys on a 3,824-case zero | 1.31 × 10⁻⁴ | 1.4× |
| 2014–16 West Africa, *realised* (uncontrolled) | 3.02 × 10⁻⁴ | 3.2× |
| this outbreak, Uganda corridor phase 1 (pre-hardening) | 1.44 × 10⁻² | 153× |

The published central rate sits at **0.52× the realised 2014 uncontrolled rate** and **0.32× the
rule-of-three upper bound** — i.e. below an uncontrolled epidemic but comfortably above zero, which is
where a PHEIC-level outbreak with an activated regional response belongs.

**V7 — modern precedent basket, now eight outbreaks.** DRC N. Kivu/Ituri 2018–20 (3,470), Guinea 2021
(23), DRC N. Kivu Feb–May 2021 (12), DRC Beni Oct–Dec 2021 (11), Uganda SVD 2022–23 (164), Rwanda Marburg
2024 (66), **Uganda SVD Jan–Apr 2025 (14, S28)**, **DRC Kasai/Bulape 2025 (64, S29)**. **3,824 source
cases, zero detected importations into any of these nine countries.** Comparator only, never blended into
κ — the control contexts differ and this outbreak is already ~1.6× the size of the largest of them.

### 4.5 Three-regime control mixture — **V6**

| regime | weight | hazard multiplier |
|---|---|---|
| controls hold | 0.80 (was 0.83) | ×1 |
| partial erosion / new front | **0.18** (was 0.15) | ×4 |
| control collapse / major new corridor | 0.02 | ×8 |

Mean multiplier **1.68** (was 1.59). This is a genuinely two-sided call and it went *up* in a week when
incidence went *down*:

- **Against raising it:** national confirmed incidence has declined for two consecutive weeks, the first
  such run of the outbreak.
- **For raising it:** `national_suspected_cases_in_isolation` hit **896 on 2026-08-28**, a new series
  maximum; WHO's 2026-08-28 assessment describes the DRC risk as very high "due to ongoing transmission
  and the **continued expansion of the outbreak into new health zones**"; six provinces are now affected
  including two peripheral ones; bordering-country risk is rated **high**; the PHEIC remains in force.

A *national* decline coexisting with *continued geographic expansion* is precisely what the "new front"
regime describes — a shrinking core focus alongside new peripheral introductions. Note that this is also
the model's largest single lever: §7 of the evidence script puts ANY +4 at 0.23 (w = 0.08) to 0.29
(w = 0.25).

### 4.6 From hazard to the two events

Per importation event: prompt detection and confirmation with probability `d_i`; the event sparks ≥1
onward generation with probability `q_i`; a sparked chain is recognised within D weeks with probability
`g_i(D)`. Summing over forecast weeks w ≥ 0 and pipeline weeks w ∈ {−1, −2} (the latter conditioned on
having escaped surfacing by the anchor):

`P_imported(k|r) = 1 − exp(−Σ_w m_w·μ_r·F_i(w,k))`, `P_local(k|r) = 1 − exp(−Σ_w m_w·μ_r·L_i(w,k))`

with `L ≤ F` by construction in both branches, so `local ≤ imported` and both are non-decreasing in k
regime-wise and therefore after mixing. Expected importation *events* into the nine over the window:
0.645 under "controls hold", **1.085** under the regime mixture. (That an expected event count above 1
yields an aggregate detection probability of only 0.27 is the detection filter doing its work — the
weight is concentrated in South Sudan and CAR, whose dEff are 0.41 and 0.23.)

---

## 5. Per-neighbour assessment and probabilities

Cumulative `imported_case` / `local_transmission`, +1 → +4 (as emitted):

| neighbour | imp +1 | +2 | +3 | **+4** | loc +1 | +2 | +3 | **+4** |
|---|---|---|---|---|---|---|---|---|
| **South Sudan** | 0.03 | 0.06 | 0.09 | **0.11** | 0.01 | 0.01 | 0.02 | **0.03** |
| **Rwanda** | 0.01 | 0.02 | 0.03 | **0.05** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Central African Republic** | 0.01 | 0.01 | 0.02 | **0.03** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Burundi** | 0.01 | 0.01 | 0.02 | **0.03** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Republic of the Congo** | 0.01 | 0.01 | 0.02 | **0.02** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Kenya** | 0.01 | 0.01 | 0.02 | **0.02** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Tanzania** | 0.01 | 0.01 | 0.01 | **0.01** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Zambia** | 0.01 | 0.01 | 0.01 | **0.01** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Angola** | 0.01 | 0.01 | 0.01 | **0.01** | 0.01 | 0.01 | 0.01 | **0.01** |
| **ANY_NEIGHBOUR** | 0.07 | 0.14 | 0.21 | **0.27** | 0.01 | 0.03 | 0.05 | **0.07** |

Because these are rare events, most values collapse onto the 0.01 floor at 2 dp. The unrounded model
values are documented so the ranking is not lost:

| unrounded, +4 | imported_case | local_transmission | loc/imp |
|---|---|---|---|
| South Sudan | 0.1143 | 0.0312 | 0.273 |
| Rwanda | 0.0458 | 0.0065 | 0.141 |
| Central African Republic | 0.0290 | 0.0110 | **0.378** |
| Burundi | 0.0277 | 0.0076 | 0.276 |
| Kenya | 0.0245 | 0.0034 | 0.141 |
| Republic of the Congo | 0.0219 | 0.0065 | 0.294 |
| Angola | 0.0133 | 0.0032 | 0.241 |
| Tanzania | 0.0133 | 0.0023 | 0.173 |
| Zambia | 0.0098 | 0.0017 | 0.178 |

*Magnitude check against S15.* GLEAM put most African countries outside the affected region below **5%**
short-term importation probability in the uncontrolled 2014 epidemic. Eight of the nine here sit at or
below 5% at +4; the one above (South Sudan, 0.11) is the country with two affected provinces on its
border — the analogue of the countries GLEAM did *not* place in that bracket.

**South Sudan — highest, 0.11 by +4 (was 0.14).**
*Proximity:* the only neighbour abutting **two** of the six affected provinces — Ituri, which carries 28 of
the 60 affected health zones, and Haut-Uélé (S30). Ituri's Aru territory faces Morobo/Kajo-Keji;
Haut-Uélé faces Ezo/Yambio/Tambura.
*Corridor:* Congolese refugee, trade and healthcare movement across a conflict-affected border. Traffic is
an order of magnitude below the Uganda corridor (S8 ratio 0.145, and DRC-side roads are worse), which is
why `C` = 0.222 rather than 1.0 — but porosity multiplies 2.21× of that back: SPAR C11 = 27 is the
second-lowest PoE score in the set, and S6 places South Sudan in WHO's Priority One tier. WHO names it "of
particular concern for importation", compounded by "high humanitarian needs, population displacement,
insecurity".
*Countervailing:* detection is the binding constraint on the *observable* event — 0.254 expected
importation events translate into only 0.11 because `d` = 0.33. Its allocation weight (0.501) is 2.3× the
next country's.
*Local transmission:* the only neighbour clearing the floor at 2 dp (0.03), driven by hazard volume rather
than weak control (SPAR gives it a mid-range control index, R = 0.64).
*Movement this week:* −0.03, entirely from the source-pressure and window changes; on the hazard side V4
moved it **up** 12.5%.

**Rwanda — 0.05 by +4 (was 0.08). The largest downgrade of the round.**
*Corridor:* by raw volume still the region's largest cross-border flow (20,000–50,000 crossings/day at
Goma–Gisenyi, S9).
*Proximity — this is what changed:* North Kivu is an affected province (15 health zones), but the health
zones WHO names are **Biena, Manguredjipa and Mutwanga** — the Beni/Lubero/Rwenzori belt, roughly 250–350
road-km north of Goma. Under an effective-distance view (S20, S27) what matters is flow *to the source of
infection*, and the enormous Goma–Gisenyi flow is not currently pointed at it. South Kivu contributes one
health zone. `C` falls 0.150 → 0.111 and the unrounded probability falls ~20%.
*Countervailing:* Rwanda's control posture is among the strongest of the nine (SPAR C11 = 67, readiness
multiplier 1.05 from its documented cross-border MoUs). WHO's list of countries "of particular concern"
names Uganda, CAR and South Sudan — **not** Rwanda.
*Precedent:* Rwanda recorded **zero** importations across the entire 2018–20 Kivu outbreak (S12) despite
Goma itself reporting cases; and in 2024 its **own** Marburg outbreak reached **Rubavu**, the district
facing Goma, and exported **nothing** into DRC (S25). The busiest corridor in the region has failed to
carry a filovirus in *both* directions inside two years.
*Detection:* high (`d` = 0.54), so an importation would very likely be *caught* — its `imported_case`
stays second-highest despite its hazard now ranking fourth, while `local_transmission` sits at the floor.

**Central African Republic — 0.03 by +4 (unchanged at 2 dp, but +44% unrounded — the largest upgrade).**
*Proximity — new evidence:* **Bas-Uélé is a newly named affected province** (3 health zones, incl. Ganga
and Viadana) and it borders CAR's Mbomou / Haut-Mbomou prefectures. Last week's model had no affected
province anywhere near CAR; the outbreak's northwestward extension along the Uélé axis changes that.
*Corroboration:* WHO names CAR alongside South Sudan as "of particular concern for importation", with risk
"further compounded by high humanitarian needs, population displacement, insecurity and underlying
limitations in health-system capacity".
*Porosity and preparedness:* SPAR C11 = 20, tied for the weakest PoE score in the set; S6 records
"negligible" preparedness funding to CAR in 2018–20. `S` = 2.42, the joint-highest porosity multiplier.
Its allocation weight (0.214) is now **second of the nine**, above Rwanda's.
*Why the published number moves so little:* detection. `d` = 0.15 — the floor — and dEff = 0.23, the
lowest of the nine. **CAR is the clearest case in this forecast where the true risk and the observable
risk diverge**: it is second on hazard and third on detected importation, and it carries the **highest
local-to-imported ratio of the nine (0.378)**. An importation into CAR is the one most likely to be found
late, as a cluster rather than as an index case.

**Burundi — 0.03 by +4 (was 0.05).**
*Corridor:* the Uvira–Gatumba crossing carries dense daily trade traffic and Bujumbura sits ~20 km from
the DRC border.
*Proximity:* South Kivu now appears as an affected province for the first time — but with **one** health
zone, unnamed. That is enough to keep Burundi above the far countries and not enough to sustain last
week's `C` = 0.07; it falls to 0.052.
*Porosity:* SPAR C11 = 20, the weakest PoE score in the set, and WHO Priority One in 2018–20 (S6), giving
it the third-highest allocation weight (0.136).
*Detection:* it ranks fourth on `imported_case` despite ranking third on hazard, because its detection
(0.26) is less than half Rwanda's.

**Republic of the Congo — 0.02 by +4 (was 0.03), the one far country that moved up on hazard.**
*Proximity:* **Tshopo** (7 affected health zones) contains Kisangani, the head of navigation on the Congo
River and the corridor toward Kinshasa–Brazzaville. The mechanism the 08-25 run described as "requires the
epidemic to reach Kinshasa first" is now one province closer, and S19's finding that 72.4% of air
passengers from the eastern DRC airports end their journey **inside the DRC, primarily in Kinshasa**, is
how that exposure would switch on.
*Porosity and preparedness:* SPAR C11 = 33 and "negligible" 2018–20 preparedness funding (S6); its
control index is the second-weakest of the nine (R = 1.38 → q = 0.32), so its loc/imp ratio (0.294) is
second-highest.

**Kenya — 0.02 by +4 (was 0.04).**
*Corridor:* no DRC land border. Its land route is Uganda-mediated and that route is now not merely dormant
but formally closed — Uganda is 72 days case-free with 0 contacts under follow-up, and WHO declared its
outbreak over on 2026-08-26. What remains is essentially the Nairobi air hub, and S19 confirms Nairobi as
the single most frequent destination from the Beni/Bunia/Goma/Kigali airport set — which is why Kenya
carries the largest `A_i` (0.030), now **46% of its total weight**.
*Countervailing:* the highest detection (0.58) and strongest control (R = 0.39) of the nine, so it is the
clearest case where the probability of *detecting* an importation far exceeds the probability of a chain
(loc/imp = 0.141, joint-lowest).

**Tanzania — 0.01 / Zambia — 0.01 / Angola — 0.01 by +4 (each −0.01).**
*Corridors:* Tanzania's DRC border is Lake Tanganyika (Kalemie–Kigoma boat traffic); S7 is why its
detection (0.45) sits below its self-reported capacity — 12 of 20 Kigoma PoEs are unofficial. Kasumbalesa
(Zambia) is a very high-volume trucking corridor (500–700 trucks/day, S11) and Angola's Kasai/Kwango
borders are porous (SPAR C11 = 47). But **none of Tanganyika, Haut-Katanga, Kasai or Kwango appears in
WHO's affected-province list**, and the outbreak's movement this month has been northwest, away from all
three. All three fall to the floor and are now held above zero mainly by the air term.

---

## 6. `ANY_NEIGHBOUR`

`ANY = 1 − ∏ᵢ(1 − pᵢ)` evaluated on the **unrounded** per-country probabilities, then clamped into
`[maxᵢ pᵢ, Σᵢ pᵢ]` of the published 2-dp values.

| event | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| `imported_case` | 0.07 | 0.14 | 0.21 | **0.27** |
| bounds `[max, Σ]` | [0.03, 0.11] | [0.06, 0.15] | [0.09, 0.23] | [0.11, 0.29] |
| `local_transmission` | 0.01 | 0.03 | 0.05 | **0.07** |
| bounds `[max, Σ]` | [0.01, 0.09] | [0.01, 0.09] | [0.02, 0.10] | [0.03, 0.11] |

**The independence assumption, stated.** Approximate independence across neighbours is what the task
specifies. It is not literally true — a regional surge, a control collapse, or a westward shift of the
front would raise several countries together. The model quantifies exactly that: aggregating *within* each
control regime and then mixing (the regime-correlated counterpart) gives **0.249** at +4 rather than the
independence value 0.266, so the correlation-induced overstatement is about **0.017**, well inside the
2-dp rounding. Both are printed by the model script.

Note also that `ANY` cannot be reproduced from the *published* column: with eight or nine of nine values
resting on the 0.01 rounding floor, naive independence over the published figures reads 0.105 for
`local_transmission` +4 against a true 0.071. The floor is an artefact of two-decimal reporting, not a
probability. The independent self-check therefore tests the specification's `max ≤ ANY ≤ Σ` bound as a
hard constraint, plus a floor-free lower bound (independence over only the countries clearing the floor),
and reports the naive figure for information.

### 6.1 The alternative frame (§2.1), computed but not published

If Uganda is reclassified out of the source set on its 2026-08-26 declaration, sources = DRC alone, Uganda
enters as a neighbour at the reference corridor (`C` = 1.0) and **Kenya leaves the set** (it borders
Uganda, not DRC). κ is deliberately *not* re-derived over the enlarged target set — doing so would spread a
rate calibrated on the nine countries' zero count across a weight base that nearly doubles, mechanically
diluting the other eight. Instead the eight shared neighbours keep their published values and Uganda is
priced off route (i)'s **own** direct estimate (κ_UG = 2.67 × 10⁻⁴, from Uganda's realised phase-2 record
of zero importations across 2,394 DRC source cases):

| alt-frame neighbour | imp +1 | +2 | +3 | **+4** |
|---|---|---|---|---|
| **Uganda** | 0.17 | 0.29 | 0.39 | **0.46** |
| South Sudan | 0.03 | 0.06 | 0.09 | 0.11 |
| Rwanda | 0.01 | 0.02 | 0.03 | 0.05 |
| *(others unchanged; Kenya removed)* | | | | |
| **ANY_NEIGHBOUR (alt)** | 0.22 | 0.39 | 0.51 | **0.60** |

**Read Uganda's 0.46 with care** — it is the most extrapolated number produced anywhere in this run. It
applies a Jeffreys-mean rate estimated from a *zero* count over 2,394 source cases forward across a
window carrying ~3,090 source cases, and multiplies by the 1.68 regime factor. The maximum-likelihood
reading of the same evidence is 0. It is published here as a scenario precisely because it is not robust
enough to publish as a forecast — but it does establish the order of magnitude of what the frame decision
is worth: the aggregate more than doubles.

---

## 7. Leading indicators to watch

1. **Whether the DRC decline holds.** Two weeks (640 → 564 → 515) is a turn, not yet a trend; the 08-11
   round is a live reminder that a partial read can mislead badly in the other direction. Every
   probability is close to linear in the projected 4-week total: ±25% moves ANY `imported_case` +4 across
   **0.21–0.32**. The value to watch is the **2026-09-06 Sunday cumulative**, which also closes this run's
   +1 window.
2. **`national_suspected_cases_in_isolation`** — **896 on 2026-08-28, a new series maximum**. This is the
   model's single most informative surveillance-side indicator and it is currently pointing the *opposite*
   way to confirmed incidence. A sustained run above 850 alongside falling confirmed incidence would
   justify raising the erosion weight further; a fall into the 600s would justify reversing V6.
3. **`national_suspected_cases_under_investigation`** — still 14,673 (2026-08-05), no value for 25 days.
   Its return is the cleanest in-repo read on whether geographic reach is still widening — the question
   WHO has now answered qualitatively ("continued expansion into new health zones") but the repository
   has not.
4. **The affected-province list.** V4 rests on it. Any addition — particularly **Bas-Uélé growing beyond
   three health zones** (CAR), **Tanganyika** (Tanzania, Zambia), or **South Kivu beyond one zone**
   (Burundi, Rwanda) — should move the corresponding `C` immediately. A named health zone in Rutshuru or
   Nyiragongo would restore Rwanda to the top two at once.
5. **Data integrity of the INSP feed.** The fault rate is now very high: **nine of the last nineteen rows
   are column-faulted**, and the two newest confirmed-case values (08-29, 08-30) came only from the scrape
   path. The de-transposition rule is validated but it is a repair, not a fix. Watch whether the
   INRB-UMIE per-column mirror catches up past 2026-08-28; if the confirmed-case column itself starts
   failing, the anchor ages and the pipeline term carries more of the near-term probability than it should.
6. **Uganda's status in the repository.** The dashboard has been frozen for five weeks. A resumed feed,
   even showing nothing new, resets the staleness discount and raises the blend back toward 50/50 (worth
   about **+0.03** on ANY +4). A **new Uganda case** would reverse the declaration, invalidate the §4.4
   phase-2 calibration outright, and be the strongest possible signal on the whole corridor question.
7. **Any confirmed case in a neighbour.** The first detected importation anywhere sets `ANY_NEIGHBOUR
   imported_case` to 1.0 and moves the whole question to `local_transmission`. Given §4.3, the country
   most likely to *have* one without it yet being detected is CAR, not South Sudan.
8. **Border-measure changes on the South Sudan and Uélé corridors.** Per S10 a closure *displaces* flow to
   less-monitored routes, and per S27 the whole apparatus of travel restriction bought only ~20% relative
   risk reduction in 2014. Hardening can raise the undetected share while lowering the detected count —
   it cuts both ways for `imported_case`.

---

## 8. Material revisions vs the 2026-08-25 prior

`ANY_NEIGHBOUR imported_case` at +4 goes **0.36 → 0.27**; +3 0.28 → 0.21; +2 0.20 → 0.14; +1 0.10 → 0.07.
`local_transmission` +4 goes 0.09 → 0.07. South Sudan **0.14 → 0.11**; Rwanda **0.08 → 0.05**; Burundi
**0.05 → 0.03**; Kenya **0.04 → 0.02**; Republic of the Congo **0.03 → 0.02**; Tanzania, Zambia and Angola
**→ 0.01**; **CAR unchanged at 0.03 — the only neighbour that did not fall.**

| # | Revision | Effect on ANY imp +4 |
|---|---|---|
| **V1** | **De-transposition validated out-of-sample and promoted (§1.1).** Last week's reconstruction of the 08-22 row is an exact match against this week's intact row. The rule now supplies the anchor: **2026-08-30, confirmed 6,100**, a Sunday, so every horizon window is 7 days rather than the 10 last week's Thursday anchor forced. Nine faulted rows are repaired by a uniqueness proof (bracket + ratio + rate-cap constraints), and four earlier rows' deaths values are corrected as a by-product | large on **+1** (window 10 d → 7 d); anchoring on 08-28 instead would give **0.28** |
| **V2** | **The epidemic has turned (§4.1).** 640 → 564 → 515; fitted growth +4.6%/week → **−1.2%/week**. The 07-22 backlog week has aged out of the fit window, so `W_ADJ` is immaterial this week | the dominant downward driver |
| **V3** | **Retrospective multiplicative bias correction (§4.1), warrant S26.** Five completed back-tests give geometric-mean proj/real = **1.145**; applied at half strength (×0.935) on S26's null-component reasoning. Lands the projection on the realised 71.9 vs 73.6/day | **−0.01** (uncorrected 0.28; full correction would give 0.25) |
| **V4** | **Geographic prior replaced by sourced geography (§4.2), source S30.** Six named affected provinces with health-zone counts replace "presumed Ituri / North Kivu axis". CAR **+44%**, South Sudan **+12.5%**, Republic of the Congo **+6.6%**; Rwanda **−20%**, Burundi **−22%**, Angola **−20%**, Zambia **−19%**, Tanzania **−15%**, Kenya **−7%** | **0.00 on the aggregate** — κ re-normalises. This is a **ranking** revision, not a level revision |
| **V5** | **Zero-neighbour-case state verified (§4.4), source S30.** Confirmed cases exist in DRC, Uganda, France (1) and Germany (2, medevac) and nowhere else; none of the nine has a case. The 08-25 run's largest flagged assumption becomes evidence | 0 on the numbers; removes a stated uncertainty |
| **V6** | **Erosion regime weight 0.15 → 0.18 (§4.5).** WHO 2026-08-28: "continued expansion of the outbreak into new health zones", bordering-country risk **high**, PHEIC in force; plus a new in-repo isolation-load maximum (896). Against two weeks of falling incidence. Mean multiplier 1.59 → 1.68 | **+0.02** |
| **V7** | **Precedent basket extended to eight outbreaks (§4.4).** Uganda 2025 SVD (14, S28) and DRC Kasai/Bulape 2025 (64, S29) added: 3,824 modern source cases, still zero detected importations into the nine | 0; tightens the comparator bracket |

Also: the pooled zero-observation denominator grew 5,387 → **6,112**, pulling the route-(ii) mean down 12%
(0.928 → 0.818 × 10⁻⁴); the staleness discount deepened as Uganda's file passed 35 days frozen
(w_route_i 0.257 → 0.217, worth about −0.01); and source pressure per day fell **95.0 → 71.9**.

Four things did **not** change: the neighbour set (§2.2), the `A_i` air vector and its 11.4% share of
total weight, the SPAR-derived `S_i` / `d_i` / `R_i` parameters, and the `R`/`q` anchor on Uganda's
realised 5/15.

---

## 9. Key uncertainties

- **The frame (§2.1) is now the largest structural uncertainty, and it has flipped from hypothetical to
  live.** WHO declared the Uganda arm over on 2026-08-26. The published CSV keeps the specified
  `DRC;Uganda` frame because the repository — the designated source of outbreak data — carries no
  declaration and the task enumerates the nine-country set. But under the alternative frame the correct
  target set is **Uganda plus eight** (Kenya drops out), Uganda is the highest-risk member by a wide
  margin, and the aggregate more than doubles to ~0.60 at +4 (§6.1). **Nothing in the published CSV
  covers that scenario.** This should be settled before the next round.
- **Is the turn real, or a lull?** Two consecutive declines rest partly on a de-transposed anchor value.
  The 08-11 round under-projected its window by 24%, so the series has surprised upward within the last
  month. At +10%/week instead the 4-week total is ~2,500 and ANY +4 is **0.32**; at a continued −10%/week
  it is ~1,800 and ANY +4 is about **0.24**.
- **The anchor is single-path.** 6,100 is uniquely determined and the reconstruction rule is validated,
  but 2026-08-30 is carried only by the INSP scrape, not by the INRB-UMIE mirror, and "6,100" is a
  suspiciously round number. The doubly-pathed alternative (2026-08-28, 5,945) gives ANY +4 = **0.28**, so
  the exposure to this choice is one point.
- **V4 uses web-sourced current-outbreak geography (§1.2).** This is a deliberate, flagged departure from
  the prior rounds' repository-only stance, justified because it replaces an assumption the prior run
  itself identified as its dominant unevidenced weakness, and because the repository contains no
  sub-national data at all. It is *geography*, not a case count or a risk probability, and it moved the
  ranking without moving the level (§8, V4). A reader who rejects the departure should read the ranking
  from the old C vector: South Sudan 0.102, Rwanda 0.057, Burundi 0.035, Kenya 0.027, RoC 0.021, CAR 0.020
  — that is, Rwanda second and CAR seventh instead of Rwanda second and CAR third-on-detection /
  second-on-hazard.
- **V3 is fitted on five points, all from one epidemic phase.** Four of the five over-projections come
  from a period when the fit was chasing an accelerating series; now that the series is declining, the
  same correction may over-correct. Half strength is the hedge (S26's null component is the warrant), and
  the sensitivity spans 0.25 (full) to 0.28 (off).
- **`local_transmission` may still be too low.** The 2014 precedent implies ~50% of introductions produced
  onward generations against this model's 14–38%; S17's 0-of-2 in a prepared Uganda implies less. If the
  neighbour that receives an importation is one of the weak-control pair (CAR at loc/imp 0.378, Republic
  of the Congo at 0.294), the 2014 figure is the better guide and these values are roughly half what they
  should be. S18's "susceptible to substantial outbreaks but at lower risk of introductions" is a direct
  warning that the small number here belongs to the importation step, not to the consequence.
- **Detection dominates the published ordering, and detection is self-reported.** `d_i` derives from WHO
  e-SPAR scores that countries score themselves. If CAR's true detection is even weaker than SPAR implies,
  its published 0.03 is too high and its true hazard rank (second) is the number that matters; if it is
  stronger, the reverse. The gap between hazard rank and detected-event rank is the widest it has been in
  any round of this series.
- **Rounding destroys most of the `local_transmission` ranking** — eight of nine values sit on the 0.01
  floor at 2 dp. The unrounded table in §5 is the usable ordering, and it is **not** the `imported_case`
  ordering.
- **τ = 42 d and the exponential staleness form remain a labelled structural prior.** The defensible range
  spans ANY +4 = 0.25 (τ = 21 d) to 0.30 (no discount). Note one new tension: WHO's declaration
  substantively *confirms* that Uganda recorded no further cases through 2026-08-26, which argues the
  frozen observation is not stale in substance. Applying that would raise route (i)'s weight toward 0.43
  while simultaneously lowering its level (a larger phase-2 denominator), so the net effect is small and
  ambiguous; the in-repo-only computation is kept as the headline.

---

## 10. Self-check

`scripts/spread_forecast_selfcheck_2026-09-01.py` re-derives every expectation from the specification and
from `data/processed/` **without importing the model**, so a shared bug cannot pass unnoticed. **129
checks passed, 0 failed:**

- header matches the specified column list exactly; 80 rows; **8 rows per neighbour + 8 `ANY_NEIGHBOUR`**
- horizon dates independently re-derived as the next four Sundays on/after `forecast_date`;
  `days_from_anchor` = 7/14/21/28 consistent with the anchor
- anchor is the newest date in `DRC_numerical_data_daily.csv`, is a Sunday, and precedes `forecast_date`
- country set is exactly the nine neighbours plus the aggregate; **DRC, Uganda, France, Germany and Sudan
  all confirmed absent** as `neighbour_country`
- every probability ∈ (0, 1), strictly interior — no 0.00 and no 1.00 anywhere
- non-decreasing across +1 → +4 for every neighbour and event
- `local_transmission ≤ imported_case` at every neighbour × horizon
- `maxᵢ pᵢ ≤ ANY ≤ Σᵢ pᵢ` for both events at all four horizons, plus a floor-free independence lower bound

The model script additionally runs the uniqueness proof for all nine de-transposed rows
(`spread_forecast_evidence_2026-09-01.py` §1: every faulted row uniquely determined **and** matching the
model — PASS) and confirms the out-of-sample validation of last week's reconstruction.
