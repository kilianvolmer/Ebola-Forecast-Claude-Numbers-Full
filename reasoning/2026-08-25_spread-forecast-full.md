# Cross-border spillover forecast — 2026 Bundibugyo virus (BDBV) outbreak

**forecast_date:** 2026-08-25 (run context)
**anchor_date:** 2026-08-20 (Thursday) — newest DRC date whose cumulative confirmed-case figure is
corroborated by **both** in-repo paths (see §1.1, V1)
**anchor value:** DRC cumulative **5,375 laboratory-confirmed cases / 2,557 confirmed deaths**
(1,167 recovered) → **1,651 unresolved confirmed cases**
**source (affected) countries:** `DRC;Uganda`
**forecast targets:** the nine land-border neighbours of DRC ∪ Uganda, minus the affected countries

**outputs**
- forecast CSV: `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/spread/2026-08-25_full.csv` (80 rows)
- model script: `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/spread/2026-08-25_spillover_model.py`
- model input (country capacity): `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/spread/2026-08-04_spar_capacities.json` (WHO e-SPAR 2024, unchanged — reused)
- evidence / back-test / sensitivity: `/home/user/Ebola-Forecast-Claude-Numbers-Full/scripts/spread_forecast_evidence_2026-08-25.py`
- independent CSV self-check: `/home/user/Ebola-Forecast-Claude-Numbers-Full/scripts/spread_forecast_selfcheck_2026-08-25.py`

**prior:** `reasoning/2026-08-18_spread-forecast-full.md` + `forecasts/spread/2026-08-18_full.csv` +
`forecasts/spread/2026-08-18_spillover_model.py`. Read and used as a prior only; §8 documents the five
material revisions. The architecture is retained unchanged.

**headline:** `ANY_NEIGHBOUR imported_case` at +4 goes **0.39 → 0.36**. Source pressure per day is
essentially flat (95.0/day projected against 95.9/day last week); the move is driven by the hazard *per
source case* continuing to fall as a fourteenth week passes with no detected neighbour case, and by
retiring a fixed 50/50 calibration blend that had been giving half its weight to an observation window
frozen since 2026-07-28.

---

## 1. Evidence base

### 1.1 In-repo outbreak data — the only source of outbreak and risk figures

**DRC** — `data/processed/DRC_numerical_data_daily.csv` (92 dated rows, 2026-05-14 → 2026-08-22; 91 carry
a confirmed-case value, **88 usable after hygiene**). Provenance in
`DRC_numerical_data_daily_metadata.json`: INSP situation reports, mirrored per-indicator via
`https://github.com/INRB-UMIE/BDBV2026-Data` and, for days the mirror has not yet absorbed, scraped
directly from the INSP post grid.

| as-of | cum. confirmed | cum. confirmed deaths | recovered |
|---|---|---|---|
| 2026-08-15 (prior anchor) | 4,945 | 2,325 | 1,040 |
| **2026-08-20 (this anchor)** | **5,375** | **2,557** | **1,167** |

**V1 — the anchor, and the column-mapping fault in the two newest rows.** The 2026-08-21 and 2026-08-22
rows carry the same fault seen on 08-12/13/14: the grid extractor labels cumulative confirmed as
**2,606** and **2,642**, both far *below* the 08-20 value of 5,375. Monotonicity of the three cumulative
series **uniquely** de-transposes them (derivation printed by
`scripts/spread_forecast_evidence_2026-08-25.py` §1):

| row | extracted, as labelled | forced assignment | why unique |
|---|---|---|---|
| 2026-08-21, INSP SitRep **N°99** (`https://insp.cd/sitrep-n099-mvebdb-21-08-2026/`) | confirmed 2,606; recovered 5,458 | **confirmed 5,458**, deaths 2,606, recovered not extracted | confirmed must be ≥ 5,375 → only 5,458 qualifies; recovered must be ≤ 1,200 (the 08-22 value) → neither number can be recovered |
| 2026-08-22, INSP SitRep **N°100** (`https://insp.cd/sitrep-n0100-mvebdb-22-08-2026/`) | confirmed 2,642; recovered 1,200 | deaths 2,642, **recovered 1,200**, confirmed not extracted | neither value clears the 08-21 confirmed level; deaths must be ≥ 2,606 → 2,642; recovered ≥ 1,167 → 1,200 |

The anchor therefore stays on **2026-08-20**, the newest date on which the confirmed-case figure is
carried by **two independent in-repo paths**: the combined daily CSV row *and* the INRB-UMIE per-column
mirror recorded in the metadata (`github.files[...].latest_date = 2026-08-20`, `latest_value = 5375`;
deaths 2,557; recovered 1,167; isolation 737). Where the two disagree — 08-21/08-22 exist only on the
scrape path and are internally inconsistent — the aggregation that reconciles across indicators is the
more reliable, and the scraped rows are dropped by the monotonicity filter alongside the long-standing
corrupt 2026-08-06 row (cumulative confirmed "5").

The de-transposed 08-21 value is used **only** as a corroborating check and in the sensitivity block. It
corroborates cleanly: 5,458 implies **87.4/day** over the five days since 08-16, against **88.5/day**
over the four days to the anchor. Adopting it as the anchor instead would move `ANY_NEIGHBOUR
imported_case` +4 from 0.359 to 0.349 — i.e. the conservative anchor choice is the *higher* of the two.

*Weekly confirmed incidence.* Week-endings are Sundays (verified: 2026-08-09 and 2026-08-16 are both
present in the file and both Sundays).

| week ending (Sunday) | 07-12 | 07-19 | 07-26 | 08-02 | 08-09 | 08-16 | partial* |
|---|---|---|---|---|---|---|---|
| raw new confirmed | 339 | 460 | **839** | 540 | 579 | **640** | 354 in 4 d |
| backlog-adjusted | 466 | 632 | 540 | 540 | 579 | 640 | → **620** pro-rated |

\* 2026-08-16 → 2026-08-20 (the anchor), **+354 over four days = 88.5/day**.

**The re-acceleration was real, and has now flattened at a high level.** Last week's run projected 658
for the week ending 08-16; the realised figure is **640**. The series reads **540 → 579 → 640**, then a
partial week running at 88.5/day against 91.4/day the week before. That is a plateau at roughly 90
confirmed cases per day, not a decline and not continued acceleration.

The backlog adjustment is unchanged: the 2026-07-22 sitrep raised cumulative confirmed 2,536 → 2,905 in
one day (**+369** against a ~60–80/day background) and the excess (369 − 70 = 299) is redistributed over
the preceding weeks.

*Back-test of the four prior rounds* (`scripts/spread_forecast_evidence_2026-08-25.py` §2; each run's own
+1 window, anchor → +1 horizon, against its published +1 projection):

| run | +1 window | span | projected | realised | proj/real |
|---|---|---|---|---|---|
| 2026-07-28 | 07-25 → 08-02 | 8 d | 877 | 602 | 1.46 (over) |
| 2026-08-04 | 08-02 → 08-09 | 7 d | 688 | 579 | 1.19 (over) |
| 2026-08-11 | 08-08 → 08-16 | 8 d | 654 | **812** | **0.81 (under)** |
| 2026-08-18 | 08-15 → 08-23 | 8 d | 738 | 688 (5 of 8 d observed) | 1.07 (modest over) |

The 08-11 round's under-projection is now confirmed on the full window (812, not the 736-in-seven-days
partial read last week). Two large overs, one large under, one modest over: no systematic bias large
enough to justify a further correction to the fitted level.

*Other in-repo signals.* **`national_suspected_cases_in_isolation` has returned and is at a series
high.** It reads 570 (08-11) → 730 (08-15) → 782 (08-17) → **837 (08-19, the highest value anywhere in
the series)** → 737 (08-20). Last week this field had stopped reporting after 08-11 and its low value
was read as faster case resolution; that reading is now reversed. A record suspected-case isolation load
alongside *flat* confirmed incidence is what a response under widening pressure looks like, and it is the
evidence on which the erosion regime weight is held (§4.5, V4).
`national_suspected_cases_under_investigation` still reads **14,673 (2026-08-05)** and has had no value
for twenty days.

**Uganda** — `data/processed/uganda/numerical_data_uganda_cases.csv` (daily, 2026-05-15 → 2026-07-28) and
`numerical_data_uganda_numerical_values.csv` (MoH dashboard snapshot, as-of 2026-07-28, per
`numerical_data_uganda_metadata.json`, whose `dashboard_updated_relative` field reads "Updated 28 days
ago"). **Both files are byte-identical to the 08-04, 08-11 and 08-18 rounds** — a fourth week frozen:

- cumulative confirmed **20** — of which **15 imported** and **5 locally acquired**; 2 deaths; 18 recoveries
- **last confirmed case 2026-06-21** → **65 days** before `forecast_date` (70 by the +1 horizon)
- **0 active contacts under follow-up**; 821 of 831 listed contacts completed 21-day follow-up; **0 current admissions**
- 5,465 travellers screened; 2,105 inbound / 1,714 outbound travellers; 604 alerts (594 verified); 2,482 persons tested
- case-free days **verifiable in-repo**: **37** (2026-06-21 → 2026-07-28); the further 28 days are unobserved

Uganda contributes three things, all in-repo, none of them forward hazard:

1. **Realized importation precedent** — 15 detected importations of this exact virus in this exact
   outbreak. Nothing else in the evidence base is as directly relevant.
2. **Realized onward-transmission ratio** — 15 imported produced 5 locally acquired cases, a crude
   **R_eff ≈ 5/15 = 0.33** for an introduced case under a competent, activated response. This anchors the
   model's `R` parameter (§4.4); it matches Toth et al.'s controlled R_c ≈ 0.3 (S2) and is corroborated
   by S17 (both 2019 Kivu-era importations into Uganda contained with no sustained transmission).
3. **Realized effect of a hardened corridor** — 37 verifiable case-free days and 2,394 further DRC
   confirmed cases with **zero** further importations (§3.2, phase 2).

What Uganda no longer contributes is *fresh* information. Route (i) of the calibration has been frozen at
the 2026-07-28 endpoint for four consecutive runs, while route (ii)'s denominator has grown by **1,933**
further source cases since that window closed (DRC cumulative 3,442 on 07-28 → 5,375 at the anchor). That asymmetry is what V3 corrects (§3.3).

**No neighbour data exists in the repository.** Consistent with the task framing (DRC + Uganda are the
currently affected countries; all nine neighbours are unaffected forecast targets), the model treats
**zero confirmed BDBV cases in any of the nine neighbours** as the observed state at the anchor. This is
a framing-derived constraint rather than a positive in-repo datum — flagged again in §9 — but it is the
single most informative fact available, and §3.1 uses it directly.

### 1.2 Web sources — methods, parameters and historical reference only

No current-outbreak case, death or risk figure below comes from the web. S1–S20 are carried forward from
the 08-04, 08-11 and 08-18 runs (full annotations in those files and in the model script docstring);
**S21–S25 are new this week, all accessed 2026-08-25.**

| # | Source | What was taken |
|---|---|---|
| S1 | Althaus CL. *Ebola superspreading.* Lancet Infect Dis 2015. <https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(15)70135-0/fulltext> | NB offspring dispersion **k = 0.18** |
| S2 | Toth DJA et al. Emerg Infect Dis 2015;21(8). <https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article> | Branching-process P(outbreak \| one introduction); **R_c ≈ 0.3** controlled |
| S3 | Gostic KM et al. eLife 2015;4:e05564. <https://elifesciences.org/articles/05564> | Syndromic screening misses ~half of infected travellers → PoE weighted least in the detection composite |
| S4 | Hanley JA, Lippman-Hand A. JAMA 1983. <https://jhanley.biostat.mcgill.ca/c607/ch08/zero_numerator.pdf> | Rule of three for a zero numerator, used alongside the Jeffreys Gamma(0.5, n) posterior |
| S5 | **WHO e-SPAR 2024**, one page per country, e.g. <https://extranet.who.int/sph/spar-south-sudan-submitted2024> | Capacities C5, C6, C8, C9, **C11** → `forecasts/spread/2026-08-04_spar_capacities.json` |
| S6 | Ngwa MC et al. Infect Dis Poverty 2022. <https://pmc.ncbi.nlm.nih.gov/articles/PMC9716502/> | WHO's 2018–20 tiering: **Priority One = Burundi, Rwanda, South Sudan, Uganda**; "negligible" funding to Republic of the Congo and CAR |
| S7 | Mboussou F et al. Epidemiologia 2022;3(1):7. <https://www.mdpi.com/2673-3986/3/1/7> | Land crossings the likeliest pathway; **15,000+ arrivals from DRC in 2018**; Kigoma **12 of 20 PoEs unofficial** |
| S8 | IOM DTM Uganda flow monitoring. <https://dtm.iom.int/report-product-series/flow-monitoring-dashboard-ugandadrc-border> | **190,032** movements at 15 DRC-border FMPs vs **27,534** at 6 South Sudan FMPs (ratio ≈ **0.145**) |
| S9 | SSHAP. *Cross-border dynamics: Rwanda–DRC*, 2019. <https://reliefweb.int/sites/reliefweb.int/files/resources/SSHAP%20-%20Cross-border%20dynamics%2C%20Rwanda-DRC.PDF> | Goma–Gisenyi volume **20,000–50,000/day** |
| S10 | Nakiire L et al. MMWR 2020;69(1):10–13. <https://pmc.ncbi.nlm.nih.gov/articles/PMC6973344/> | **Closing a crossing displaces flow** to less-monitored routes |
| S11 | Logistics Cluster / ZRA, Kasumbalesa. <https://lca.logcluster.org/232-zambia-border-crossing-kasumbulesa> | **~500–700 trucks/day** |
| S12 | CDC. *History of Ebola Outbreaks.* <https://www.cdc.gov/ebola/outbreaks/index.html> (re-checked 2026-08-25) | **Extended this week** — see S12′ below |
| S13 | Fanelli et al. medRxiv 2026. <https://www.evmodelers.org/publication/26fanimp/> | **Method/structure only**: neighbours carry ~85% of continental importation risk → motivates the air term `A_i`. No figure taken |
| S14 | Kramer AM et al. R Soc Open Sci 2016;3:160294. <https://pmc.ncbi.nlm.nih.gov/articles/PMC5108957/> | **β₃ ≈ 0.17** — an international border cuts between-location EVD transmission ~six-fold |
| S15 | Gomes MFC et al. PLoS Curr Outbreaks 2014. <https://pmc.ncbi.nlm.nih.gov/articles/PMC4169359/> | GLEAM: **most African countries outside the affected region <5%** short-term importation probability in 2014 |
| S16 | ECDC epidemiological update, 23 Oct 2014. <https://www.ecdc.europa.eu/en/news-events/epidemiological-update-outbreak-ebola-virus-disease-west-africa-23-october-2014> | **9,936 cases** as of 2014-10-19; Nigeria 20, Senegal 1, Mali first case 2014-10-23 → the uncontrolled-regime precedent rate |
| S17 | Potter C et al. PLOS Glob Public Health 2022;2(5):e0000428. <https://journals.plos.org/globalpublichealth/article?id=10.1371/journal.pgph.0000428> | Uganda's **two** Kivu-era importation events; **PoE screening detected one of two**; **no sustained transmission** followed either |
| S18 | Dudas G et al. Nature 2017;544:309–315. <https://www.nature.com/articles/nature22040> | Gravity-like viral movement; surrounding countries "**susceptible to substantial outbreaks but at lower risk of introductions**" |
| S19 | Tuite AR et al. J Travel Med 2019;26(7):taz063. <https://academic.oup.com/jtm/article-abstract/26/7/taz063/5550274> | **72.4%** of Beni/Bunia/Goma passengers stayed inside the DRC; top destinations **Nairobi, Kinshasa, Entebbe** → the `A_i` ordering |
| S20 | Brockmann D, Helbing D. Science 2013;342:1337–1342. <https://www.science.org/doi/abs/10.1126/science.1245200> | **Effective distance** — mobility-weighted distance predicts arrival; the functional form of `C_i` |
| **S21** | **WHO. *Recommended criteria for declaring the end of the Ebola virus disease outbreak.*** <https://www.who.int/docs/default-source/inaugural-who-partners-forum/who-recommended-criteria-for-declaring-the-end-of-the-ebola-virus-disease-outbreak.pdf> ; WHO AFRO countdown note <https://www.afro.who.int/countries/uganda/news/uganda-begins-countdown-end-ebola-outbreak> | **New.** An EVD outbreak is declared over after **42 days** without a new case — **two maximal incubation periods** (incubation 2–21 d). Two uses: (a) supplies **τ = 42 d**, the epidemiological timescale on which an unrefreshed EVD observation stops describing the present, for the V3 staleness discount (§3.3); (b) the benchmark against which Uganda's 65 case-free days are read (§2) |
| **S22** | **Djaafara BA, Imai N, Hamblion E, et al. *A Quantitative Framework for Defining the End of an Infectious Disease Outbreak: Application to Ebola Virus Disease.* Am J Epidemiol 2021;190(4):642–651. doi:10.1093/aje/kwaa212.** <https://pmc.ncbi.nlm.nih.gov/articles/PMC8024054/> | **New.** The WHO 42-day criterion corresponds to end-of-outbreak confidence **well below 95%** in most scenarios; **incomplete case ascertainment substantially lengthens the required waiting time**; the authors propose 63 days from symptom onset for a preliminary declaration plus 90 days of enhanced surveillance. This is the quantitative reason **not** to reclassify Uganda out of the source set on a day count alone (§2), and the reason the 42-day threshold is used as a *decay timescale* rather than as a switch |
| **S23** | **McGough SF, Johansson MA, Lipsitch M, Menzies NA. *Nowcasting by Bayesian Smoothing: A flexible, generalizable model for real-time epidemic tracking.* PLOS Comput Biol 2020;16(4):e1007735.** <https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1007735> | **New.** Methodological warrant for down-weighting stale surveillance observations: specifying a moving window "may be leveraged … to reflect the belief that the **delay distribution of very old reports is no longer relevant to inform current reports**". *Honest caveat:* the authors use **equal** weighting inside a hard window, not an exponential taper; the exponential form in V3 is my own structural choice, and τ comes from S21, not from S23 |
| **S24** | **WHO Disease Outbreak News, *Ebola disease caused by Sudan ebolavirus – Uganda*, 2023-DON433.** <https://www.who.int/emergencies/disease-outbreak-news/item/2023-DON433> ; descriptive epidemiology, Lancet Glob Health 2024 <https://pubmed.ncbi.nlm.nih.gov/39222652/> | **New, historical reference.** 2022–23 Uganda SVD outbreak: **164 cases (142 confirmed, 22 probable), 77 deaths**, nine of 146 districts **including Kampala**, 2022-08-08 → 2022-11-27, declared over **2023-01-11**. **314,603 travellers screened at international points of entry; four suspected SUDV cases detected, all tested negative.** WHO ran preparedness in eleven regional countries (Burundi, CAR, DRC, Djibouti, Ethiopia, Kenya, Somalia, South Sudan, Sudan, Rwanda, Tanzania). Two uses: the PoE-screening yield independently corroborates the low weight on `C11` in the detection composite (§4.3), and the outbreak enters the modern zero-spillover denominator (§3.4) |
| **S25** | **WHO Disease Outbreak News, *Marburg virus disease – Rwanda*, 2024-DON548** <https://www.who.int/emergencies/disease-outbreak-news/item/2024-DON548> ; **CDC, *Marburg Outbreak in Rwanda 2024*** <https://archive.cdc.gov/www_cdc_gov/marburg/outbreaks/rwanda-2024.html> | **New, historical reference.** **66 confirmed cases, 15 deaths**, last confirmed case 2024-10-30, declared over 2024-12-20; WHO assessed the risk as "**low at the national, regional and global levels**"; no exported cases reported by either source. CDC lists the affected districts as Gatsibo, Nyagatare, Gasabo, Kicukiro, Nyarugenge, **Rubavu**, Huye and Kamonyi — **Rubavu is the district facing Goma across the DRC border**. This is direct, *bidirectional* evidence on the single busiest corridor in the region (§5, Rwanda) |
| **S12′** | CDC, *History of Ebola Outbreaks* (S12, re-read 2026-08-25) | **Extended.** Post-2018 African filovirus outbreak sizes and exported-case status: DRC N. Kivu/Ituri 2018–20 **3,470 cases / 2,287 deaths, exported: Uganda (4 cases)**; Guinea 2021 **23 cases, exported: no**; DRC N. Kivu Feb–May 2021 **12 cases, no**; DRC Beni Oct–Dec 2021 **11 cases, no**; Uganda 2022–23 SUDV **164 cases, no** |

**Deliberately not used.** Search again surfaced 2026-dated current-outbreak risk products — the Fanelli
medRxiv country rankings (S13, structure only) and news coverage of neighbouring states' border measures.
**None of their outbreak figures, importation probabilities, country rankings or risk levels were used as
inputs.** Data discipline reserves outbreak and risk figures to in-repo files, and adopting another
forecaster's probabilities would not be an independent estimate.

**WHO's overall regional risk level for *this* outbreak is still not quoted** — it is a risk figure and no
WHO assessment for the 2026 BDBV outbreak exists in the repository, so the driver is carried
*structurally*, via the three-regime mixture (§4.5) and the air term. S24 and S25 do let me say something
useful about the driver in general, from *historical* assessments: WHO rated the regional risk of the
2022 Uganda SVD outbreak **high** and the 2024 Rwanda Marburg outbreak **low**, and **neither** produced
a single cross-border case. A WHO regional risk level is a qualitative posture statement, not a
calibrated probability, and it should not be converted into one. That is a further reason the mixture
weights — not a quoted level — carry this driver.

---

## 2. Frame

**Source (affected) countries:** `DRC;Uganda`. Both are *sources* of spillover and **never appear as
`neighbour_country`**.

*The Uganda call, now with a quantitative footing.* Uganda is **65 days** past its last confirmed case
with zero contacts under follow-up — well past the 42-day EVD threshold (S21). Dropping it would move
Uganda **into** the neighbour set as, by a wide margin, its highest-risk member. I keep Uganda as a
source, for four reasons:

1. **No end-of-outbreak declaration exists in the repository.** The 42-day clock is a *precondition* for
   a declaration, not the declaration itself. Inferring one would be exactly the kind of
   remembered/invented fact the data discipline forbids.
2. **The in-repo Uganda observation window ends 2026-07-28.** Only **37** case-free days are verifiable
   from the repository; the further 28 days are simply unobserved, and the file has not moved in four
   weeks. A 42-day clock cannot be closed on 37 observed days.
3. **New this week (S22):** even a *fully observed* 42 days corresponds to end-of-outbreak confidence
   **well below 95%**, and incomplete case ascertainment lengthens the required wait further. Djaafara et
   al. propose 63 days from symptom onset before even a preliminary declaration. On that standard,
   65 nominal days — of which 37 are verifiable — is not a basis for reclassification.
4. The task's specified neighbour set corresponds to DRC + Uganda as sources, and nothing in-repo
   contradicts it.

Uganda's *forward* source pressure is nonetheless set to **zero** in the model (§4.1): 65 days case-free,
0 active contacts, 0 admissions. The frame is therefore conservative in name only — the hazard is
entirely DRC-driven.

**Neighbour set (9)** — the union of DRC's and Uganda's land-border neighbours minus the affected
countries. Static border geography is used only to enumerate the set:

> Republic of the Congo · Central African Republic · South Sudan · Rwanda · Burundi · Tanzania ·
> Zambia · Angola · Kenya

*Exclusions.* DRC and Uganda (sources, not targets). Countries with only isolated imported or medevac
cases and no border adjacency (e.g. France, Germany) are **not** neighbours. Sudan is excluded — it
borders South Sudan and CAR, not DRC or Uganda. Kenya has no DRC land border but is retained because it
borders Uganda and is the region's principal air hub (S19: Nairobi is the top destination from the
Beni/Bunia/Goma/Kigali airport set). This is exactly the nine-country set WHO itself prioritised in
2018–20 (S6), with Kenya substituted in place of Uganda; and six of the nine appear again in the
eleven-country preparedness list WHO used for the 2022 Uganda SVD outbreak (S24).

**Horizons.** Weekly reporting week-endings are **Sundays**, verified against the newest in-repo dates
(2026-08-09 and 2026-08-16 are both present in `DRC_numerical_data_daily.csv` and both Sundays; Uganda's
last case date 2026-06-21 is also a Sunday). The four Sunday week-endings on/after `forecast_date`
2026-08-25 (derived independently in the self-check script):

| horizon | horizon_date | weekday | days_from_anchor | window length |
|---|---|---|---|---|
| +1 | 2026-08-30 | Sunday | 10 | **10 days** |
| +2 | 2026-09-06 | Sunday | 17 | 7 days |
| +3 | 2026-09-13 | Sunday | 24 | 7 days |
| +4 | 2026-09-20 | Sunday | 31 | 7 days |

The anchor is a **Thursday**, so the +1 window is **10 days** (last week it was 8); the model scales that
week's source pressure by 10/7. This is the main reason `ANY_NEIGHBOUR imported_case` at +1 falls only
0.11 → 0.10 while +4 falls 0.39 → 0.36 — the +1 window is 25% longer than last week's.

**Events.**
- `imported_case` — ≥1 laboratory-confirmed BDBV case detected in the country (importation / onset).
- `local_transmission` — sustained local transmission (≥1 onward generation beyond an imported case)
  established *and observed* in the country.

Probabilities are **cumulative** — the chance the event has been observed by the end of the week ending
`horizon_date`.

---

## 3. Calibration: how much spillover hazard is there in total?

Two routes to the **pooled nine-neighbour** detected-appearance rate per source confirmed case; the
corridor model then only *allocates* that pooled hazard between the nine. Historical precedents are
computed as comparators (§3.4) and used to bound the regime multipliers, not to set the central rate.

### 3.1 Route (ii) — the pooled zero-observation constraint

Over the outbreak to date the nine neighbours have collectively absorbed the exposure generated by

> **5,387 source confirmed cases** (DRC incident confirmed 2026-05-14 → 2026-08-20 = 5,375 − 8 = 5,367,
> plus Uganda's 20)

and have produced **zero** confirmed BDBV cases. Treating detected appearances as Poisson in source
cases, the Jeffreys Gamma(0.5, 5387) posterior on the pooled rate is

| quantity | value (per source confirmed case) | prior run (n = 4,957) |
|---|---|---|
| posterior mean | **9.282 × 10⁻⁵** | 1.009 × 10⁻⁴ |
| 95th percentile | 3.565 × 10⁻⁴ | 3.875 × 10⁻⁴ |
| rule of three, 3/n (S4) | 5.569 × 10⁻⁴ | 6.052 × 10⁻⁴ |

A further 430 source cases with still no neighbour detection pulls the posterior mean down ~8%. This is
the mechanical counterweight to source pressure, and the reason the headline falls despite an unchanged
per-day epidemic.

### 3.2 Route (i) — Uganda-corridor extrapolation

| phase | window | DRC new confirmed (in-repo) | Uganda importations (in-repo) | detected rate per source case |
|---|---|---|---|---|
| 1 — pre/early border hardening | 2026-05-14 → 06-21 | 1,040 | 15 | **0.01442** |
| 2 — hardened borders, PoE screening | 2026-06-21 → **07-28** | **2,394** | **0** | Jeffreys mean **2.089 × 10⁻⁴** (95th pct 8.02 × 10⁻⁴) |

Phase 2 is **frozen**: the repository carries no Uganda observation after 2026-07-28, so route (i) gains
no new information for a fourth consecutive run. Its numbers are byte-identical to last week's. Phase 1's
rate applied to phase 2 would have predicted **35** importations into Uganda; **0** occurred.

Converting to an event rate with the reference eventual-detection probability `d_eff(Uganda) = 0.782`
gives `kappa_Uganda = 2.670 × 10⁻⁴` importation events per source case per unit corridor weight (Uganda's
weight = 1.0 by construction). Applying the §4.2 allocation weights and each neighbour's own eventual
detection (Σᵢ wᵢ·d_effᵢ = 0.5393) extrapolates to a pooled neighbour detected rate of
**1.440 × 10⁻⁴** per source case.

### 3.3 Blend — V3, the staleness discount

The two routes remain **independent** in the sense that matters here: route (ii) is a direct
zero-observation on the estimand, route (i) an indirect extrapolation from a different, more-exposed
corridor. They now differ by **55%** (9.28 × 10⁻⁵ vs 1.440 × 10⁻⁴), a wider gap than last week's 43% and
the week before's 12% — and the gap is *entirely* an artefact of one route updating and the other not.

A fixed 50/50 blend gives half the weight to a window that ended 28 days ago and will keep giving it half
the weight indefinitely. That is wrong for a rate that is explicitly modelled as time-varying (the whole
point of §4.5's regime mixture). So the blend weight on route (i) now decays with the age of its
observation:

```
w_route_i  = 0.5 · exp( −Δ / τ ) ,   Δ = 28 d (2026-07-28 → forecast_date),  τ = 42 d
           = 0.5 × 0.513 = 0.257
w_route_ii = 0.743
```

- **τ = 42 days** is WHO's EVD end-of-outbreak interval — two maximal incubation periods (S21) — i.e. the
  natural epidemiological unit on which an unrefreshed EVD observation stops describing the present.
- **The principle** is standard nowcasting practice: old reports stop informing the current process
  (S23). *The exponential form and the choice of τ are a labelled structural prior*; S23 uses a hard
  moving window with equal weights, and a hard 42-day window would set `w_route_i` to 0.5 for another
  fortnight and then to 0 — a discontinuity with no epidemiological content. The taper is the smooth
  version of the same idea.

> **pooled detected-appearance rate = 1.060 × 10⁻⁴ per source confirmed case**
> → `kappa = 1.965 × 10⁻⁴` importation **events** per source case per unit allocation weight

Against last week's 1.224 × 10⁻⁴ this is −13.4%; about half of that is V3 and half is the larger
zero-observation denominator. Sensitivity (evidence script §4b): τ = 21 d → ANY +4 = 0.343; τ = 42 d →
0.359; τ = 84 d → 0.373; τ = ∞ (the old fixed 50/50) → 0.391.

### 3.4 Five independent readings of the same quantity

| reading | rate per reported source case | ratio to blended | control context |
|---|---|---|---|
| **This outbreak, pooled zero-count** (§3.1) | 9.28 × 10⁻⁵ | 0.9× | hardened, active response |
| **Post-2018 filovirus era, zero-count on these nine** (S12′, S24, S25) | 1.335 × 10⁻⁴ | 1.3× | active response |
| **This outbreak, Uganda corridor phase 2** (§3.2) | 1.440 × 10⁻⁴ | 1.4× | hardened, active response |
| **2014–16 West Africa, realized importations** (S16) | **3.019 × 10⁻⁴** | **2.8×** | essentially uncontrolled |
| this outbreak, Uganda corridor **phase 1** (§3.2) | 1.44 × 10⁻² | 136× | pre-hardening, adjacent corridor |

**The modern-era zero-count is new this week (V5)** and replaces the 08-18 run's Kivu-only comparator
with a properly pooled one. Six post-2018 African filovirus outbreaks, and the detected importations into
the nine countries forecast here:

| outbreak | source cases | detected importations into the nine |
|---|---|---|
| DRC North Kivu/Ituri 2018–20 (EBOV) — S12′ | 3,470 | 0 (the only exports were into **Uganda**, a *source* here: 2 events / 4 cases, S17) |
| Guinea 2021 (EBOV) — S12′ | 23 | 0 |
| DRC North Kivu Feb–May 2021 (EBOV) — S12′ | 12 | 0 |
| DRC Beni Oct–Dec 2021 (EBOV) — S12′ | 11 | 0 |
| **Uganda 2022–23 (SUDV) — S24** | **164** | **0**, despite nine districts *including Kampala*, WHO rating regional risk **high**, and 314,603 travellers screened at PoE |
| **Rwanda 2024 (Marburg) — S25** | **66** | **0**, despite cases in **Rubavu**, the district facing Goma |
| **pooled** | **3,746** | **0** → Jeffreys mean **1.335 × 10⁻⁴**, rule of three 8.01 × 10⁻⁴ |

Two of these are genuinely new information rather than more of the same: the 2022 Uganda outbreak
transmitted in a capital city with international air links and still exported nothing, and the 2024
Rwanda outbreak reached the *Goma-facing* district and still exported nothing into DRC. The Goma–Gisenyi
corridor — the region's largest by volume (S9) — has now failed to carry a filovirus in **both**
directions inside two years. That is the strongest single piece of evidence in this file for the model's
central structural claim: cross-border filovirus spread is empirically, strongly suppressed relative to
within-country spread, in line with S14's β₃ ≈ 0.17 and S18's finding that neighbours sit at *lower risk
of introductions* than their internal susceptibility would suggest.

The 2014–16 reading prices the *uncontrolled* regime from realized events: three detected regional
importations — Nigeria 2014-07-20 (air), Senegal 2014-08-29 and Mali 2014-10-23 (land) — against the
**9,936** cases WHO had reported as of 2014-10-19 (S16). Both sides use reported-case denominators, so
2014's under-ascertainment does not break the comparison. The blended central rate is **0.35×** the
fully-uncontrolled 2014 rate — a plausible place for a hardened-border regime to sit, and now bracketed
on the other side by a modern-era comparator 1.3× above it.

---

## 4. Model

Script: `forecasts/spread/2026-08-25_spillover_model.py` (pure standard library, re-runnable, prints its
full derivation). Poisson importation hazard (per source case) → negative-binomial branching process for
onward transmission → detection/recognition lags → undetected-pipeline term → three-regime control
mixture.

### 4.1 Source pressure `N_w` — and where transmission is

Uganda's forward contribution is **zero** (65 days case-free, 0 contacts, 0 admissions). Two log-linear
fits to the last five weekly increments, damped (damp 0.93, growth cap 1.45):

| treatment | five-week fit window | fitted weekly growth | projection +1…+4 | 4-week total |
|---|---|---|---|---|
| raw (takes the 07-22 jump at face value) | 839, 540, 579, 640, 620 | **0.957 (a decline)** | 560 / 539 / 520 / 504 | 2,123 |
| backlog-adjusted (§1.1) | 540, 540, 579, 640, 620 | 1.046 | 663 / 689 / 715 / 739 | 2,806 |
| **blended, 0.80 adjusted / 0.20 raw** | — | — | **643 / 659 / 676 / 692** | **2,670** |
| **after 10/7 scaling of the +1 window** | — | — | **918 / 659 / 676 / 692** | **2,945** |

**V2 — `W_ADJ` 0.65 → 0.80.** The 2026-07-22 backlog week (week ending 07-26, raw +839) has moved to the
**oldest** slot in the five-week window, where a log-linear fit gives it maximum leverage on the slope.
The consequence is stark: the raw fit now reads a *decline* (growth 0.957) purely from a known reporting
artefact, while the realised series is 540 → 579 → 640 and the current partial week is running at
88.5/day. Last week the two readings had converged to within 5% and the weight was immaterial; this week
they disagree about the **sign of the trend**, so the weight is material again and belongs on the reading
that removes the artefact. Sensitivity (evidence script §4a): W_ADJ 0.50 → ANY +4 = 0.342; 0.65 → 0.351;
**0.80 → 0.359**; 1.00 → 0.371. The choice is worth about 0.01–0.02 on the aggregate.

Per-day, the projection is **95.0 confirmed cases/day** over the 31-day window, against last week's
**95.9/day** over 29 days — i.e. essentially unchanged source pressure, with the 4-week total rising
2,781 → 2,945 only because the window is two days longer. Against the current partial week's 88.5/day the
projection sits ~7% hot, which is the damped fit declining to chase the flat step; the back-test
(§1.1) shows no systematic bias justifying a further correction.

*Geographic prior — labelled structural, and still the largest single lever on the ranking.* The
repository carries **national** DRC totals only; no province breakdown exists in-repo, so the location of
active transmission is not an in-repo fact. Two in-repo signals point to an eastern, Uganda-facing focus:
(i) 15 detected importations into Uganda, and (ii) the virus is Bundibugyo ebolavirus, first described in
the Ugandan border district of that name. The `C_i` values below assume an **Ituri / North Kivu axis** —
adjacent to Uganda and South Sudan, ~250–500 road-km from the Rwanda crossings, and >1,000 km from the
Zambian, Angolan and Congo-river borders. **If transmission is established further west or south, the
CAR / Republic of the Congo / Zambia / Angola numbers are too low and South Sudan's is too high.** This
is now priced explicitly (evidence script §4f): holding total corridor weight constant, a westward drift
moves ANY +4 only 0.359 → 0.356 but re-orders the top three to South Sudan 0.099 / CAR 0.064 / Republic
of the Congo 0.062; a southward drift gives 0.363 with Burundi 0.098 / Rwanda 0.088 / South Sudan 0.075.
**The geographic prior barely touches the aggregate and dominates the ranking** — which is exactly the
right way round for a reader who wants the aggregate, and exactly the wrong way round for a reader
prioritising countries.

### 4.2 Allocation weight `w_i = C_i · S_i + A_i`

Unchanged numerically since the 08-04 run.

- `C_i` — land-corridor connectivity to the presumed active zone, Uganda corridor = 1.0 (*structural
  prior*, anchored on S7–S11, functional form from S20: effective distance — mobility flow discounted by
  travel distance — rather than adjacency or shared border length).
- `S_i = (100 − C11_i)/(100 − C11_Uganda)` — residual porosity from WHO e-SPAR 2024 C11 (S5).
- `A_i` — air-mediated component (*structural prior*, motivated by S13), summing to ~11% of total weight
  so land routes stay dominant; ordering from S19 (Nairobi > Kinshasa/Brazzaville > Kigali).

**S25 is treated as corroboration of `C_Rwanda`, not as grounds to move it.** The 2024 Rwanda Marburg
outbreak reaching Rubavu without crossing to Goma supports the existing heavy discount on the
Goma–Gisenyi corridor; adjusting a parameter because a new source agrees with it would be
double-counting. Same discipline as S17–S20 last week.

Only *relative* weights matter, because `kappa` is calibrated (§3.3) to reproduce the pooled hazard.

### 4.3 Detection `d_i` and recognition `sv_i`

```
d_i = 0.75 · ( score_i / score_Uganda )^2.5 · E_i ,   clipped to [0.15, 0.80]
score = 0.25·C11(PoE) + 0.45·C6(surveillance) + 0.30·C5(laboratory)
```

PoE gets the *smallest* weight for three now-independent reasons: S3 (syndromic screening misses roughly
half of infected travellers for a long-incubation pathogen); S17 (PoE screening caught one of the two
*realized* Kivu-era importations into Uganda); and, new this week, **S24 — 314,603 travellers screened
during the 2022 Uganda SVD outbreak produced four suspected cases, all negative**, i.e. an enormous
screening effort with essentially zero true-positive yield. Most real detections come from
health-facility surveillance plus laboratory confirmation, which is what the 0.45/0.30 weights encode.
`E_i` is a documented EVD-specific readiness multiplier tempering the self-reports, from S6 and S7
(Rwanda 1.05, Kenya 1.00, Burundi 0.95, Zambia 0.90, South Sudan 0.85, Republic of the Congo 0.75,
Tanzania 0.72, CAR 0.70, Angola 0.65).
`sv_i = max(0.35, (C6_i/C6_Uganda)·E_i)` scales the chain-recognition curve
`g(Δ) = min(sv · {0: 0.03, 1: 0.22, 2: 0.55, 3: 0.75}, 0.92)`, Δ in weeks since importation, capped at
Δ = 3. `a(Δ) = {0: 0.55, ≥1: 1.0}` is the importation-confirmation curve.

### 4.4 Onward transmission `R_i`, `q_i`

`R_i` is anchored on Uganda's realized in-repo record (15 imported → 5 locally acquired, R_eff ≈ 0.33,
matching Toth et al.'s R_c ≈ 0.3) and scaled by control capacity relative to Uganda's:

```
R_i = 0.33 · ( ci_Uganda / ci_i )^2 ,   clipped to [0.30, 2.0]
ci  = (0.40·C6 + 0.30·C8 + 0.30·C9)/100 · E_i
q_i = 1 − (1 + R_i/k)^(−k),  k = 0.18  (S1)   = P(≥1 onward generation per introduction)
```

CAR (R = 1.78) and the Republic of the Congo (R = 1.38) are the countries least able to stop an
introduced case; Kenya (0.39) and Rwanda (0.51) the most able.

*Two precedents pull in opposite directions, and the anchor is unchanged.* Of the ~4 distinct 2014
introductions into Nigeria, Senegal and Mali (Mali had two), **two produced onward generations**
(Nigeria's 19 secondary cases; the Bamako cluster), implying ~50% versus this model's `q` of 0.19–0.35.
Against that, S17 records 0 of 2 Kivu-era importations into Uganda producing sustained transmission. The
2014 receiving countries had no EVD experience, no alert and no preparedness programme; today's
neighbours have had eight years of targeted EVD preparedness (S6) and are on alert during an active
regional outbreak. The model stays anchored on the current outbreak's own realized record, with the 2014
bracket represented by the erosion regimes rather than by raising `q`. S18's asymmetry is the reason `q`
is nonetheless kept well clear of zero: the low number in this model is the *importation* hazard, not the
conditional consequence. This remains a genuine upside risk on `local_transmission`, listed in §9.

### 4.5 Three-regime control mixture

A single point rate cannot represent leakage *stepping up* during the window (control fatigue, a
displacement event, the epidemic reaching a new border area). Probabilities are computed **within** each
regime and then mixed:

| regime | weight | rate multiplier | implied pooled rate | vs 2014 uncontrolled rate (S16) |
|---|---|---|---|---|
| controls hold | 0.83 | ×1 | 1.06 × 10⁻⁴ | 0.35× |
| partial erosion / new front | **0.15** | ×4 | 4.24 × 10⁻⁴ | 1.40× |
| control collapse / major new corridor | 0.02 | ×8 | 8.48 × 10⁻⁴ | 2.81× |

Implied mean multiplier **1.59** (unchanged), placing the central pooled rate at 1.685 × 10⁻⁴ per source
case — 0.56× the fully-uncontrolled 2014 rate and 0.30× the rule-of-three upper bound, i.e. above a
constant-rate point estimate but comfortably inside the zero-observation posterior. Mixing after
computing each regime's probability, rather than evaluating one Poisson at an inflated mean rate,
correctly avoids overstating P(≥1 event) through the concavity of `1 − e^(−Λ)`.

**V4 — the erosion weight is held at 0.15, and this is a genuine two-sided call.**

- *Down:* confirmed incidence has stopped accelerating. Last week's +13.6% step did not repeat
  (540 → 579 → 640 is +10.5%, then the partial week is −3% on a per-day basis). A plateau is not a
  re-expansion, and a re-expanding epidemic reaching new territory was the 08-18 run's stated reason for
  raising the weight to 0.15 in the first place.
- *Up:* `national_suspected_cases_in_isolation` has returned and reached **837 on 2026-08-19 — the
  highest value anywhere in the series** (previous high 782 on 08-17; the July range was 628–780 and the 1–11 August range 570–717).
  A record suspected-case load being held in isolation while confirmed incidence is flat means the
  response is triaging more, not less; that is the surveillance-side signature of widening geographic
  reach and a stretched response, which is precisely what the erosion regime prices.

The two offset. The collapse weight and its ×8 multiplier are **held**: a fourteenth week has passed with
zero detected neighbour cases, which argues against the tail, and ×8 already implies 2.8× a fully
uncontrolled 2014 epidemic. Sensitivity (evidence script §4c): erosion 0.08 → ANY +4 = 0.322;
**0.15 → 0.359**; 0.25 → 0.410. This is the largest single judgment lever in the model.

### 4.6 From hazard to the two events, with an undetected pipeline

For neighbour *i*, week *w* and regime multiplier μ, the weekly event hazard is
`m_w = N_w · kappa · w_i`, and

```
P_imported(k | μ) = 1 − exp( −Σ_w m_w·μ·F_i(w,k) )
P_local(k | μ)    = 1 − exp( −Σ_w m_w·μ·L_i(w,k) )
P(k) = Σ_regimes weight · P(k | μ)
```

For **forecast weeks** `w ≥ 0` (lag Δ = k − w): `F = 1 − (1 − d·a(Δ))(1 − q·g(Δ))`, `L = q·g(Δ)`.

The **pipeline term** covers `w ∈ {−1, −2}` — importations that already occurred in the two weeks before
the anchor and have *not yet surfaced*. Those events are carried forward **thinned** by the probability
they escaped surfacing by the anchor, `u = (1 − d·a(Δ₀))(1 − q·g(Δ₀))` with Δ₀ = −w − 1, and then
**re-conditioned** on that survival:

```
F(w,k) = 1 − A·B ,  L(w,k) = 1 − B ,
A = (1 − d·a(Δ))/(1 − d·a(Δ₀)) ≤ 1 ,   B = (1 − q·g(Δ))/(1 − q·g(Δ₀)) ≤ 1
```

so `L ≤ F` holds in this branch too, and hence `P_local ≤ P_imported` regime-wise and after mixing, with
both non-decreasing in *k*. The pipeline consumes **realized** counts (354 over the four days
2026-08-16 → 08-20, and 640 for the full week ending 08-16), not pro-rated figures — these importations
either happened or did not. Pipeline events contribute **0.172 of the 0.909** expected controls-hold
importation events in the window (19%; it was 23% last week, because a Thursday anchor leaves a shorter
pre-anchor partial week).

Post-processing: round to 2 dp, apply a **0.01 rare-event floor** (these are rare events, not impossible
ones), then re-impose monotonicity and `local ≤ imported`.

### 4.7 Resulting parameters and expected importation events

| neighbour | C | S (SPAR C11) | A | w | d | R | q | sv | d_eff | forecast events | pipeline events | **total** |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| South Sudan | 0.200 | 2.21 (27) | 0.010 | **0.452** | 0.33 | 0.64 | 0.24 | 0.68 | 0.41 | 0.262 | 0.062 | **0.324** |
| Burundi | 0.070 | 2.42 (20) | 0.010 | 0.180 | 0.26 | 0.68 | 0.25 | 0.57 | 0.34 | 0.104 | 0.027 | 0.131 |
| Rwanda | 0.150 | 1.00 (67) | 0.022 | 0.172 | 0.54 | 0.51 | 0.21 | 0.63 | 0.58 | 0.100 | 0.018 | 0.118 |
| Central African Republic | 0.060 | 2.42 (20) | 0.006 | 0.151 | 0.15 | 1.78 | 0.35 | 0.35 | 0.23 | 0.088 | 0.025 | 0.113 |
| Republic of the Congo | 0.040 | 2.03 (33) | 0.025 | 0.106 | 0.25 | 1.38 | 0.32 | 0.45 | 0.33 | 0.062 | 0.016 | 0.078 |
| Kenya | 0.035 | 1.21 (60) | 0.030 | 0.072 | 0.58 | 0.39 | 0.19 | 0.80 | 0.63 | 0.042 | 0.007 | 0.049 |
| Tanzania | 0.040 | 1.00 (67) | 0.012 | 0.052 | 0.45 | 0.69 | 0.25 | 0.58 | 0.51 | 0.030 | 0.006 | 0.036 |
| Angola | 0.020 | 1.61 (47) | 0.018 | 0.050 | 0.48 | 0.99 | 0.29 | 0.78 | 0.57 | 0.029 | 0.006 | 0.035 |
| Zambia | 0.025 | 1.00 (67) | 0.012 | 0.037 | 0.49 | 0.57 | 0.23 | 0.72 | 0.55 | 0.021 | 0.004 | 0.026 |
| **total** | | | | **1.273** | | | | | | **0.737** | **0.172** | **0.909** |

Under the mixture the expected total is 0.909 × 1.59 ≈ **1.44 importation events** into the nine
neighbours over the window (was 1.65), of which ~0.45 would be expected to surface as a confirmed case
inside it.

---

## 5. Per-neighbour assessment and probabilities

Cumulative `imported_case` / `local_transmission`, +1 → +4 (as emitted):

| neighbour | imp +1 | +2 | +3 | **+4** | loc +1 | +2 | +3 | **+4** |
|---|---|---|---|---|---|---|---|---|
| **South Sudan** | 0.03 | 0.07 | 0.11 | **0.14** | 0.01 | 0.01 | 0.02 | **0.04** |
| **Rwanda** | 0.02 | 0.04 | 0.06 | **0.08** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Burundi** | 0.01 | 0.03 | 0.04 | **0.05** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Kenya** | 0.01 | 0.02 | 0.03 | **0.04** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Republic of the Congo** | 0.01 | 0.01 | 0.02 | **0.03** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Central African Republic** | 0.01 | 0.01 | 0.02 | **0.03** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Angola** | 0.01 | 0.01 | 0.02 | **0.02** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Tanzania** | 0.01 | 0.01 | 0.02 | **0.02** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Zambia** | 0.01 | 0.01 | 0.01 | **0.02** | 0.01 | 0.01 | 0.01 | **0.01** |
| **ANY_NEIGHBOUR** | 0.10 | 0.20 | 0.28 | **0.36** | 0.01 | 0.03 | 0.06 | **0.09** |

Because these are rare events, eight of the nine `local_transmission` values collapse onto the 0.01 floor
at 2 dp. The unrounded model ordering (printed by the script) is documented so the ranking is not lost:

| unrounded, +4 | imported_case | local_transmission |
|---|---|---|
| South Sudan | 0.1396 | 0.0368 |
| Rwanda | 0.0805 | 0.0112 |
| Burundi | 0.0496 | 0.0131 |
| Kenya | 0.0378 | 0.0052 |
| Republic of the Congo | 0.0290 | 0.0081 |
| Central African Republic | 0.0280 | 0.0100 |
| Angola | 0.0237 | 0.0055 |
| Tanzania | 0.0222 | 0.0037 |
| Zambia | 0.0174 | 0.0030 |

The `local_transmission` ordering is **not** the `imported_case` ordering: Burundi and CAR outrank Rwanda
and Kenya on the conditional event despite lower importation probabilities, because their control indices
are weaker. That inversion is the S18 asymmetry made explicit.

*Magnitude check against S15.* In the uncontrolled 2014 epidemic, GLEAM put most African countries
outside the affected region below **5%** short-term importation probability. Seven of the nine here sit
at or below 5% at +4; the two above (South Sudan 0.14, Rwanda 0.08) are the ones with direct land
adjacency to the presumed active zone — the analogue of the countries GLEAM did *not* place in that
bracket.

**South Sudan — highest, 0.14 by +4 (was 0.16).**
*Proximity:* the only neighbour combining direct adjacency to the presumed active zone (Ituri's Aru
territory abuts Morobo/Yei; Haut-Uele abuts Ezo/Yambio) with weak countervailing controls.
*Corridor:* Congolese refugee, trade and healthcare movement across a conflict-affected border — all four
of S10's drivers apply. Traffic is an order of magnitude below the Uganda corridor (S8 ratio 0.145, and
DRC-side roads are worse), which is why `C` = 0.20 rather than 1.0, but porosity multiplies 2.21× of that
back: SPAR C11 = 27 is the second-lowest PoE score in the set (S5), and S6 places it in WHO's Priority
One tier.
*Countervailing:* detection is the binding constraint on the *observable* event — 0.324 expected
importation events translate into only 0.14 because `d` = 0.33. Its allocation weight (0.452) is 2.5× the
next country's.
*Local transmission:* the only neighbour whose `local_transmission` clears the floor at 2 dp (0.04),
driven by hazard volume rather than weak control — SPAR gives it a mid-range control index (R = 0.64).
*Movement this week:* −0.02, tracking the pooled-rate revision.

**Rwanda — 0.08 by +4 (was 0.09).**
*Corridor:* by raw volume the region's largest cross-border flow (20,000–50,000 crossings/day at
Goma–Gisenyi, S9); on flow alone Rwanda would rank first.
*Proximity:* under an effective-distance view (S20) what matters is flow *to the source of infection*,
and the Goma crossings sit ~250–500 road-km from the presumed Ituri/North Kivu focus — hence `C` = 0.15.
*Countervailing:* Rwanda's control posture is among the strongest of the nine (SPAR C11 = 67, readiness
multiplier 1.05 from its documented cross-border MoUs and surveillance meetings, S6).
*Precedent — the strongest single item this week:* Rwanda recorded **zero** importations across the
entire 2018–20 Kivu outbreak (S12) despite Goma itself reporting cases; and in 2024 its **own** Marburg
outbreak reached **Rubavu**, the district facing Goma, and exported **nothing** into DRC (S25). The
busiest corridor in the region has now failed to carry a filovirus in both directions inside two years.
*Detection:* high (`d` = 0.54), so an importation would very likely be *caught* — its `imported_case`
sits high relative to its hazard while `local_transmission` stays at the floor (R = 0.51).

**Burundi — 0.05 by +4 (was 0.06).**
*Corridor:* the Uvira–Gatumba crossing carries dense daily trade traffic and Bujumbura sits ~20 km from
the DRC border; but South Kivu is well away from the presumed active zone, so `C` = 0.07.
*Porosity:* the **weakest PoE score in the set** (SPAR C11 = 20) and WHO Priority One in 2018–20 (S6),
giving it the second-highest allocation weight (0.180) — marginally above Rwanda's.
*Detection:* it nonetheless ranks *third* on `imported_case` because its detection (0.26) is less than
half Rwanda's: the same evidence that raises Burundi's true importation risk lowers its probability of
being *seen*.
*Local transmission:* Burundi's unrounded value (0.0131) is the **second highest** of the nine, above
Rwanda's despite a lower `imported_case`.

**Kenya — 0.04 by +4 (unchanged).**
*Corridor:* no DRC land border. Its land route is Uganda-mediated and that route is dormant (Uganda 65
days case-free, **0 contacts under follow-up**, in-repo). What remains is largely the Nairobi air hub, and
S19 confirms Nairobi as the single most frequent destination from the Beni/Bunia/Goma/Kigali airport set
— which is why Kenya carries the largest `A_i` (0.030).
*Countervailing:* the highest detection (0.58) and strongest control (R = 0.39) of the nine, so it is the
clearest case where the probability of *detecting* an importation far exceeds the probability of a chain
— its unrounded local/imported ratio (**0.137**) is the lowest in the set.

**Republic of the Congo — 0.03 / Central African Republic — 0.03 by +4 (both unchanged).**
*Porosity and preparedness:* SPAR C11 of 33 and 20, and the S6 finding that both received "negligible"
preparedness funding, make them the leakiest of the low-volume neighbours; both have the weakest control
of the nine (R = 1.38 and 1.78 → q = 0.32 and 0.35).
*Corridors:* CAR's Bas-Uele / Haut-Uele / Nord-Ubangi borders are among the least surveilled in the
region; the Republic of the Congo's exposure is dominated by Kinshasa–Brazzaville, one of the world's
busiest river crossings — and S19's finding that 72.4% of air passengers from the eastern DRC airports
end their journey **inside the DRC, primarily in Kinshasa**, is the mechanism by which that exposure
would switch on. It still requires the epidemic to reach Kinshasa first, a tail scenario over four weeks,
which is what `A_i` and the mixture represent.
*Local transmission:* CAR carries the **highest** local-to-imported ratio of the nine (0.357 unrounded,
vs 0.264 for South Sudan and 0.137 for Kenya): an importation into CAR is the one most likely to be found
late, as a cluster rather than as an index case.

**Angola — 0.02 / Tanzania — 0.02 / Zambia — 0.02 by +4 (Angola and Tanzania each −0.01).**
*Corridors:* Tanzania's DRC border is Lake Tanganyika (Kalemie–Kigoma boat traffic), remote from the
active zone; it also borders Uganda. S7 is why its detection (0.45) sits below its self-reported capacity
— 12 of 20 Kigoma PoEs are unofficial and PoE detection capacity there is documented as low. Kasumbalesa
(Zambia) is a very high-volume trucking corridor (500–700 trucks/day, S11) and Angola's Kasai/Kwango
borders are porous (SPAR C11 = 47), but both are >1,000 km from the presumed active zone with no in-repo
evidence of transmission in Haut-Katanga, Tanganyika, Kasai or Kwango.
*Caveat:* these three are the values most sensitive to the geographic prior being wrong, and are held
above zero mainly by the air term. The ordering within the trio is inside rounding noise (unrounded
0.0237 / 0.0222 / 0.0174). Angola and Tanzania cross back from 0.03 to 0.02 purely on the pooled-rate
revision.

---

## 6. `ANY_NEIGHBOUR`

Computed as specified: `ANY = 1 − Πᵢ(1 − pᵢ)` over the nine neighbours, evaluated on the **unrounded**
mixture probabilities under an explicit **approximate-independence** assumption, then clamped into
`[maxᵢ pᵢ, Σᵢ pᵢ]` of the published 2-dp values so the aggregate stays coherent with the emitted
per-neighbour rows.

| event | horizon | maxᵢ pᵢ | **published ANY** | Σᵢ pᵢ | independence (unrounded) | regime-consistent |
|---|---|---|---|---|---|---|
| imported_case | +1 | 0.03 | **0.10** | 0.12 | 0.099 | 0.096 |
| imported_case | +2 | 0.07 | **0.20** | 0.21 | 0.202 | 0.191 |
| imported_case | +3 | 0.11 | **0.28** | 0.33 | 0.285 | 0.264 |
| imported_case | +4 | 0.14 | **0.36** | 0.43 | 0.359 | 0.329 |
| local_transmission | +1 | 0.01 | **0.01** | 0.09 | 0.013 | 0.013 |
| local_transmission | +2 | 0.01 | **0.03** | 0.09 | 0.034 | 0.034 |
| local_transmission | +3 | 0.02 | **0.06** | 0.10 | 0.063 | 0.062 |
| local_transmission | +4 | 0.04 | **0.09** | 0.12 | 0.093 | 0.090 |

Independence is an approximation and biases the aggregate **upward**, because all nine hazards share the
same source term `N_w` *and* the same control regime. The last column is the regime-correlated
counterpart — aggregating within each control regime and then mixing. At +4 it is **0.33** rather than
0.36 for `imported_case`; a reader who prefers the correlated treatment should shade the aggregate down
by ~0.03 at +3/+4. The independence figure is published as specified; the correlated figure is printed by
the model script.

---

## 7. Leading indicators to watch

1. **DRC weekly confirmed incidence** in `data/processed/DRC_numerical_data_daily.csv`. Every probability
   is close to linear in the projected 4-week case total (evidence script §4d: ±25% on source pressure
   moves ANY `imported_case` +4 across 0.29–0.43). The backlog-adjusted series has gone
   540 → 540 → 579 → 640, with the current partial week at 88.5/day. **A second flat week would confirm
   the plateau and justify cutting the projection's residual +4.6%/week growth;** a return to +10%/week
   would restore last week's higher numbers.
2. **The 2026-08-23 and 2026-08-30 Sunday values.** The 08-18 run's +1 window closed on 08-23 and is
   still only 5/8 observed; the 08-30 value closes this run's +1 window.
3. **`national_suspected_cases_in_isolation`** — 837 on 2026-08-19, the series maximum, easing to 737 on
   08-20. This is now the model's single most informative surveillance-side indicator (§4.5, V4). A
   sustained run above 800 alongside flat confirmed incidence would justify raising the erosion weight;
   a fall back to the 600s would justify cutting it.
4. **`national_suspected_cases_under_investigation`** — 14,673 (2026-08-05) and **not reported for twenty
   days**. Its return is the cleanest independent read on whether geographic reach is still widening.
5. **Data integrity of the INSP feed.** The fault rate is rising: 08-06 corrupt; 08-12/13/14 deaths and
   recovered transposed; 08-16 and 08-18 missing deaths; **08-21 and 08-22 both column-transposed**, which
   is why the anchor is 08-20 rather than 08-22. If the confirmed-case column itself starts failing, the
   anchor ages and the pipeline term (§4.6) carries more of the near-term probability than it should. The
   per-column INRB-UMIE mirror is the corroborating path and currently lags the scrape by two days.
6. **Uganda's status.** 65 days past its last case with 0 contacts under follow-up, and the in-repo file
   has not moved in four weeks. A **formal end-of-outbreak declaration** would remove one source country
   and move Uganda into the neighbour set as its highest-risk member (§9). A **new Uganda case** would do
   the opposite and would invalidate the §3.2 phase-2 calibration outright. A **resumed dashboard**, even
   showing nothing new, would reset the V3 staleness discount and raise the blend back toward 50/50
   (worth about +0.03 on ANY +4).
7. **First appearance of a province breakdown** in the INSP sitreps. The geographic prior in §4.1 drives
   the *ranking* almost entirely (evidence script §4f); provincial data would replace it with evidence.
8. **Any confirmed case in a neighbour.** The first detected importation anywhere sets
   `ANY_NEIGHBOUR imported_case` to 1.0 and moves the whole question to `local_transmission`.
9. **Border-measure changes on the Rwanda and South Sudan corridors.** Per S10 a closure *displaces* flow
   to less-monitored routes, and per S18 border closures in 2014–16 attenuated international dispersal
   only after cross-border transmission had already occurred — so hardening can raise the undetected
   share while lowering the detected count. It cuts both ways for `imported_case`.

---

## 8. Material revisions vs the 2026-08-18 prior

`ANY_NEIGHBOUR imported_case` at +4 went **0.39 → 0.36**; +3 0.31 → 0.28; +2 0.22 → 0.20; +1 0.11 → 0.10.
`local_transmission` +4 went 0.10 → 0.09. South Sudan **0.16 → 0.14**; Rwanda **0.09 → 0.08**; Burundi
**0.06 → 0.05**; Angola and Tanzania **0.03 → 0.02**; Kenya, Republic of the Congo, CAR and Zambia
unchanged.

| # | Revision | Effect |
|---|---|---|
| **V1** | **Anchor and column-transposition hygiene (§1.1).** The two newest rows (08-21 N°99, 08-22 N°100) carry a column-mapping fault; monotonicity de-transposes them uniquely. The anchor moves to **2026-08-20** (5,375), the newest date corroborated by both the combined CSV and the per-column INRB-UMIE mirror. The anchor is a Thursday, so the **+1 window is 10 days** rather than 8. | +1 probabilities held up by the longer window; adopting the de-transposed 08-21 anchor instead would give ANY +4 = 0.349 rather than 0.359, so the conservative choice is the higher one |
| **V2** | **`W_ADJ` 0.65 → 0.80 (§4.1).** The 2026-07-22 backlog week is now the oldest point in the five-week fit window, where it has maximum leverage on the slope: the raw fit reads a *decline* (0.957) from a pure reporting artefact while the adjusted fit reads +4.6%/week, matching the realised 540 → 579 → 640. Last week the two were 5% apart and the weight was immaterial; now they disagree about the sign. | **+0.008 on ANY +4** (0.351 → 0.359) |
| **V3** | **Route-(i) staleness discount replaces the fixed 50/50 blend (§3.3).** The Uganda observation window has been frozen at 2026-07-28 for four runs (28 days) while route (ii)'s denominator grew by 1,933 further source cases. Route (i) weight becomes `0.5·exp(−28/42) = 0.257`, τ from WHO's 42-day EVD interval (S21), principle from S23. | **Largest downward driver, −0.03 on ANY +4** (0.391 → 0.359 at fixed everything else) |
| **V4** | **Erosion regime weight held at 0.15 (§4.5)** — a genuine two-sided call. Incidence has stopped accelerating (argues down); `national_suspected_cases_in_isolation` hit **837 on 08-19, the series maximum** (argues up). Collapse held at 0.02 / ×8. Mean multiplier unchanged at 1.59. | 0 (but the largest available lever: 0.08 → 0.322, 0.25 → 0.410) |
| **V5** | **Precedent basket extended to a pooled modern-era zero-count (§3.4).** Six post-2018 African filovirus outbreaks, **3,746 source cases, zero detected importations into any of the nine** — now including the 2022 Uganda SVD outbreak (164 cases, Kampala transmission, 314,603 travellers screened, WHO regional risk rated *high*, zero exports) and the 2024 Rwanda Marburg outbreak (66 cases including **Rubavu**, the Goma-facing district, zero exports). Comparator only; not blended into `kappa`. | 0 on the numbers; brackets the central rate from above (1.3×) where previously only 2014 (2.8×) did |

Also: the pooled zero-observation denominator grew 4,957 → 5,387, pulling the route-(ii) mean down 8%
(1.009 → 0.928 × 10⁻⁴); source pressure per day is essentially unchanged (95.9 → 95.0/day).

Four things did **not** change: the neighbour set (§2), the geographic structural prior (§4.1), the
`C_i` / `A_i` / SPAR-derived parameters, and the `R`/`q` anchor. S21–S25 arrived as *corroboration* of
existing parameter choices (S21/S22 → the Uganda framing call; S23 → V3's form; S24 → the PoE weight;
S25 → `C_Rwanda`) or as new comparators, not as grounds to move a fitted parameter. Adjusting a parameter
because a new source agrees with it would be double-counting.

---

## 9. Key uncertainties

- **Is the plateau real, or a lull?** The whole source projection rests on 540 → 579 → 640 plus four days
  of the anchor week (88.5/day). Four days is thin, and the 08-11 back-test shows how badly a partial
  week can mislead (that run read its own anchor week as ~475 from six days where the truth was 579, and its +1 projection of 654 was beaten by 812). If the plateau breaks upward at
  +10%/week the 4-week total is ~3,240 and ANY `imported_case` +4 is **0.39** rather than 0.36; if it
  breaks downward to ~85/day the total is ~2,650 and ANY +4 is **0.33**.
- **V3's τ is a structural prior.** τ = 42 d has an epidemiological warrant (S21) but the exponential
  form is mine; S23 supports the *principle* of discarding stale observations, not this functional form.
  The whole range of defensible choices spans ANY +4 = 0.343 (τ = 21 d) to 0.391 (no discount at all),
  and V3 accounts for roughly the whole of this week's headline move. **A reader who thinks the Uganda
  corridor observation is still fully current should read the +4 aggregate as ~0.39, i.e. unchanged from
  last week.**
- **The Uganda framing call (§2)** remains the largest structural uncertainty. Uganda is 65 days past its
  last case with zero contacts under follow-up, but only **37** case-free days are verifiable in-repo,
  and S22 shows that even a fully observed 42 days is short of 95% confidence. If Uganda is in fact no
  longer affected, the correct neighbour set is **ten** countries and Uganda would be its highest-risk
  member by a wide margin — busiest corridor into the active zone (S8: 190,032 movements at 15 FMPs) and
  15 realized importations already. Nothing in this CSV covers that scenario.
- **Route (i) is stale *and* biased low, and V3 only partly fixes that.** Its phase-2 window has not moved
  since 2026-07-28. The discount reduces its weight but does not correct its level; if the Uganda
  dashboard resumes and still shows zero importations, route (i)'s own estimate will fall and the blend
  with it.
- **Location of active transmission (structural prior, §4.1)** — the dominant uncertainty for the
  *ranking*, though not for the aggregate. In-repo data are national only. Evidence script §4f: a
  westward drift puts CAR and the Republic of the Congo in the top three (ANY +4 barely moves, 0.356); a
  southward drift puts Burundi first (0.363). **The ordering in §5 is far less robust than the aggregate
  in §6.**
- **The zero-neighbour-case state is framing-derived, not an in-repo datum (§1.1).** The repository tracks
  only DRC and Uganda. If any neighbour has in fact already detected a case, its `imported_case` values
  are a floor and the §3.1 calibration is too low. This remains the single assumption most worth
  verifying against a WHO situation report before the forecast is used.
- **`local_transmission` may be too low.** The 2014 precedent implies ~50% of introductions produced
  onward generations (§4.4) versus this model's 19–35%; S17's 0-of-2 in a prepared Uganda implies less.
  If a neighbour with weak control (CAR, Republic of the Congo) is the one that receives an importation,
  the 2014 figure is the better guide and these values are roughly half what they should be. S18's
  "susceptible to substantial outbreaks but at lower risk of introductions" is a direct warning that the
  small number here belongs to the importation step, not to the consequence.
- **Rounding destroys the `local_transmission` ranking.** Eight of nine values sit on the 0.01 floor at
  2 dp. The unrounded table in §5 is the usable ordering, and it is *not* the `imported_case` ordering —
  Burundi and CAR outrank Rwanda and Kenya.
- **Detection asymmetry.** `imported_case` is an *observation* event, so the ranking partly measures
  surveillance capacity, not just true risk. True importation hazard into CAR (0.113 expected events) is
  close to Rwanda's (0.118, but with 3.6× the detection probability), yet CAR's published `imported_case`
  is a third of Rwanda's. **Preparedness priorities should follow the `w` and expected-event columns of
  §4.7, not the probability columns.**
- **Regime weights (0.83 / 0.15 / 0.02) are structural priors**; the multipliers (×1 / ×4 / ×8) are
  bounded by the S16 and S12′ precedents but the choice within that bound remains judgment, and it is the
  largest single lever (0.322 to 0.410 across a defensible range).
- **`C_i` and `A_i` are structural priors**, anchored on static mobility references (S7–S11, S13, S19)
  and given their functional form by S20, rather than fitted. They are the intended place to intervene as
  provincial or mobility evidence arrives.
- **SPAR scores are self-reported** and compressed (32–63 on the detection composite across this set).
  The `E_i` multipliers, the 2.5 stretch exponent and the detection/recognition floors are structural
  priors compensating for that. Where SPAR and documented field evidence conflict — Tanzania's C11 = 67
  versus S7's "low detection capacity … 12 of 20 Kigoma PoEs unofficial" — the field evidence wins via
  `E_i`.
- **The modern-era comparator (§3.4) pools across virus species** (Zaire ebolavirus, Sudan virus,
  Marburg) and across source countries. Their transmission and cross-border dynamics are similar but not
  identical, and pooling them is a judgment call. It is a comparator only — it does not enter `kappa`.
- **Independence in `ANY_NEIGHBOUR` (§6)** biases the aggregate up by ~0.03 at +4.
- **Two of the model's input columns are corrupt in the newest sitreps** (08-21 and 08-22 both
  transposed). The confirmed-case series, which is all this model uses, is clean through 08-20 — but the
  fault rate in the feed is now roughly one row in three over the last fortnight.
- **WHO's regional risk level for this outbreak is not an input (§1.2).** No WHO assessment for the 2026
  BDBV outbreak exists in the repository, so the driver is represented structurally. The historical
  record (S24, S25) is a caution against converting such a level into a probability: WHO rated regional
  risk *high* for the 2022 Uganda SVD outbreak and *low* for the 2024 Rwanda Marburg outbreak, and
  neither exported a case. If a reader has an authoritative current WHO level and it is "high", the
  erosion regime weight in §4.5 is the right place to raise — §4c of the evidence script prices that move.
