# Cross-border spillover forecast — 2026 Bundibugyo virus (BDBV) outbreak

**forecast_date:** 2026-08-11 (run context)
**anchor_date:** 2026-08-08 (Saturday) — latest *reliable* DRC national sitrep figure in `data/processed/`
**anchor value:** DRC cumulative **4,209 laboratory-confirmed cases / 1,916 confirmed deaths**
(828 recovered; 595 suspected in isolation; 14,673 suspected under investigation as of 2026-08-05)
→ **1,465 unresolved confirmed cases**
**source (affected) countries:** `DRC;Uganda`
**forecast targets:** the nine land-border neighbours of DRC ∪ Uganda, minus the affected countries

**outputs**
- forecast CSV: `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/spread/2026-08-11_full.csv` (80 rows)
- model script: `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/spread/2026-08-11_spillover_model.py`
- model input (country capacity): `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/spread/2026-08-04_spar_capacities.json` (WHO e-SPAR 2024, unchanged — reused)
- independent CSV self-check: `/home/user/Ebola-Forecast-Claude-Numbers-Full/scripts/spread_forecast_selfcheck_2026-08-11.py`

**prior:** `reasoning/2026-08-04_spread-forecast-full.md` + `forecasts/spread/2026-08-04_full.csv` +
`forecasts/spread/2026-08-04_spillover_model.py`. Read and used as a prior only; §8 documents the five
material revisions. The 08-04 architecture (pooled zero-observation calibration, SPAR-derived country
parameters, backlog-robust source projection, three-regime control mixture) is retained because its two
independent calibration routes still agree; what changed is the data, one modelling gap, and two
parameters that new external evidence lets me pin down rather than assert.

---

## 1. Evidence base

### 1.1 In-repo outbreak data — the only source of outbreak and risk figures

**DRC** — `data/processed/DRC_numerical_data_daily.csv` (78 dated rows, 2026-05-14 → 2026-08-08).
Provenance in `DRC_numerical_data_daily_metadata.json`: INSP situation reports mirrored via
`https://github.com/INRB-UMIE/BDBV2026-Data`; the metadata block records `latest_date` 2026-08-08,
`latest_value` 4209 for the confirmed-case series, and an INSP sitrep **N°085** of 2026-08-07
(`https://insp.cd/sitrep-n085-mvebdb-07-08-2026/`) whose grid extraction failed.

*Data hygiene (new this week).* The **2026-08-06** row carries a corrupt extraction — cumulative
confirmed `5`, deaths `53`, recovered `3`, isolation `2` — sitting between 3,973 (08-04) and 4,209
(08-08). Those are plainly not cumulative national figures. The model now drops any row that breaks
monotonicity of the cumulative confirmed series; 08-06 is the only row dropped. **2026-08-07** has no
confirmed-case value at all (the INSP fallback in the metadata reports `values: {}`). The latest
reliable row is therefore **2026-08-08**, and that is the anchor.

| as-of | cum. confirmed | cum. confirmed deaths | recovered | susp. in isolation | susp. under investigation |
|---|---|---|---|---|---|
| 2026-08-02 (prior anchor) | 3,802 | 1,707 | 727 | 707 | 14,050 |
| **2026-08-08 (this anchor)** | **4,209** | **1,916** | **828** | **595** | 14,673 (as of 08-05) |

Weekly *new* confirmed cases on Sunday week-endings, computed by the model script from the in-repo
series. The final entry is the **partial** anchor week 2026-08-02 → 2026-08-08: **+407 over six days**,
pro-rated to 475 for a seven-day week.

| week ending | 06-28 | 07-05 | 07-12 | 07-19 | 07-26 | 08-02 | 08-09* |
|---|---|---|---|---|---|---|---|
| raw new confirmed | 226 | 350 | 339 | 460 | **839** | 540 | **475*** |
| backlog-adjusted | 275 | 426 | 413 | 560 | 540 | 540 | **475** |

\* six days observed (08-02 → 08-08), pro-rated ×7/6.

The backlog adjustment is unchanged from the prior run: the 2026-07-22 sitrep raised cumulative
confirmed 2,536 → 2,905 in a single day (**+369** against a ~60–80/day background), and the excess
(369 − 70 = 299) is redistributed over the preceding weeks as a reconciliation.

**Two signals dominate this week.** First, the backlog-adjusted series has now gone
540 → 540 → **475**: after three flat weeks, incidence has **turned down**. Second, the prior run
projected **688** new confirmed for the week ending 2026-08-09 against a realised ~475 — a 1.45×
over-prediction, and the *second consecutive* over-prediction (the 07-28 run projected 877 against a
realised 602). Both misses came from the raw fit, which still carries the 07-22 spike; the
backlog-adjusted reading has tracked. Corroborating: `national_suspected_cases_in_isolation` has fallen
773 (07-25) → 707 (08-02) → **595** (08-08), its lowest since early July.

Reporting-calendar check: 2026-08-02, 07-26, 07-19, 07-12, 07-05 are all Sundays, confirming the Sunday
week-ending convention; 2026-06-21 (Uganda's last case) is also a Sunday. The anchor 2026-08-08 is a
**Saturday**, so horizon offsets are 8/15/22/29 days rather than 7/14/21/28.

**Uganda** — `data/processed/uganda/numerical_data_uganda_cases.csv` (daily, 2026-05-15 → 2026-07-28)
and `numerical_data_uganda_numerical_values.csv` (MoH dashboard snapshot, as-of 2026-07-28):

- cumulative confirmed **20** — of which **15 imported** and **5 locally acquired**; 2 deaths; 18 recoveries
- **last confirmed case 2026-06-21** → **51 days** before `forecast_date` (56 by the +1 horizon)
- **0 active contacts under follow-up**; 821 of 831 listed contacts completed 21-day follow-up; **0 current admissions**
- 5,465 travellers screened; 2,105 inbound / 1,714 outbound travellers; 604 alerts (594 verified); 2,482 persons tested
- **the file has not moved since the 08-04 run** — the snapshot is now 14 days stale

Uganda contributes three things, all in-repo, and none of them is forward hazard:

1. **Realized importation precedent** — 15 detected importations of this exact virus in this exact
   outbreak. Nothing else in the evidence base is as directly relevant.
2. **Realized onward-transmission ratio** — 15 imported produced 5 locally acquired cases, a crude
   **R_eff ≈ 5/15 = 0.33** for an introduced case under a competent, activated response. This anchors
   the model's `R` parameter (§4.4) and independently matches Toth et al.'s controlled R_c ≈ 0.3 (S2).
3. **Realized effect of a hardened corridor** — 37 days and 2,312 further DRC confirmed cases with
   **zero** further importations (§3.2, phase 2).

**No neighbour data exists in the repository.** Consistent with the task framing (DRC + Uganda are the
currently affected countries; all nine neighbours are unaffected forecast targets), the model treats
**zero confirmed BDBV cases in any of the nine neighbours** as the observed state at the anchor. This is
a framing-derived constraint rather than a positive in-repo datum — flagged again in §9 — but it is the
single most informative fact available, and §3.1 uses it directly.

### 1.2 Web sources — methods, parameters and static reference only

No current-outbreak case, death or risk figure below comes from the web. S1–S13 are carried forward from
the 08-04 run (all accessed 2026-08-04); S14–S16 are **new this week** (accessed 2026-08-11) and are what
let §4.5's regime multipliers stop being pure assertion.

| # | Source | What was taken |
|---|---|---|
| S1 | Althaus CL. *Ebola superspreading.* Lancet Infect Dis 2015. <https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(15)70135-0/fulltext> | Negative-binomial offspring dispersion **k = 0.18** |
| S2 | Toth DJA et al. *Estimates of Outbreak Risk from New Introductions of Ebola…* Emerg Infect Dis 2015;21(8). <https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article> | Branching-process framework for P(outbreak \| one introduction); R ≈ 2.9 uncontrolled, **R_c ≈ 0.3** controlled |
| S3 | Gostic KM et al. *Effectiveness of traveller screening for emerging pathogens.* eLife 2015;4:e05564. <https://elifesciences.org/articles/05564> | Syndromic screening misses ~half of infected travellers for long-incubation pathogens → PoE weighted **least** in the detection composite (§4.3) |
| S4 | Hanley JA, Lippman-Hand A. *If nothing goes wrong, is everything all right?* JAMA 1983. <https://jhanley.biostat.mcgill.ca/c607/ch08/zero_numerator.pdf> | Rule of three for a zero numerator: 95% UB ≈ 3/n, used alongside the Jeffreys Gamma(0.5, n) posterior in §3.1 |
| S5 | **WHO e-SPAR 2024**, one page per country, e.g. <https://extranet.who.int/sph/spar-south-sudan-submitted2024> | Capacities C5 lab, C6 surveillance, C8 emergency framework, C9 health-service provision, **C11 points of entry** for all nine neighbours plus Uganda and DRC → `forecasts/spread/2026-08-04_spar_capacities.json` |
| S6 | Ngwa MC et al. *Sustainable strategies for EVD outbreak preparedness in Africa…* Infect Dis Poverty 2022. <https://pmc.ncbi.nlm.nih.gov/articles/PMC9716502/> | WHO's tiering of the nine DRC neighbours 2018–20: **Priority One = Burundi, Rwanda, South Sudan, Uganda**; **Priority Two** the rest; "negligible" preparedness funding to Republic of the Congo and CAR |
| S7 | Mboussou F et al. *Estimating Risk of Introduction of EVD from the DRC to Tanzania.* Epidemiologia 2022;3(1):7. <https://www.mdpi.com/2673-3986/3/1/7> | Land crossings the likeliest entry pathway; **15,000+ arrivals from DRC in 2018**; Kigoma has 20 PoEs of which **12 unofficial**; "low detection capacity at the ports of entry" |
| S8 | IOM DTM Uganda flow monitoring. <https://dtm.iom.int/report-product-series/flow-monitoring-dashboard-ugandadrc-border> | **190,032** movements at 15 FMPs on the DRC border vs **27,534** at 6 FMPs on the South Sudan border (ratio ≈ **0.145**) |
| S9 | SSHAP. *Cross-border dynamics: Rwanda–DRC*, 2019. <https://reliefweb.int/sites/reliefweb.int/files/resources/SSHAP%20-%20Cross-border%20dynamics%2C%20Rwanda-DRC.PDF> | Goma–Gisenyi (Petite Barrière) volume **20,000–50,000/day** |
| S10 | Nakiire L et al. *Population Movement Patterns Among the DRC, Rwanda, and Uganda…* MMWR 2020;69(1):10–13. <https://pmc.ncbi.nlm.nih.gov/articles/PMC6973344/> | Cross-border movement drivers; **closing a crossing displaces flow** to less-monitored routes |
| S11 | Logistics Cluster / ZRA on Kasumbalesa. <https://lca.logcluster.org/232-zambia-border-crossing-kasumbulesa> | Kasumbalesa clears **~500–700 trucks/day** |
| S12 | CDC. *History of Ebola Outbreaks.* <https://www.cdc.gov/ebola/outbreaks/index.html> | 2018–20 Kivu comparator: 3,470 cases, importations detected in exactly one neighbour (Uganda, 2019) |
| S13 | Fanelli et al. *Importation risk and preparedness priorities across Africa in the 2026 Bundibugyo Ebola outbreak.* medRxiv 2026. <https://www.evmodelers.org/publication/26fanimp/> | **Method/structure only**: air + land mobility, geographical accessibility, conflict-adjusted travel times; neighbours carry ~85% of continental importation risk → motivates the explicit air term `A_i` |
| **S14** | **Kramer AM et al. *Spatial spread of the West Africa Ebola epidemic.* R Soc Open Sci 2016;3:160294.** <https://pmc.ncbi.nlm.nih.gov/articles/PMC5108957/> | **New.** Generalized gravity model fitted to observed EVD spatial spread: `P_ij = β₃/(1+exp(β₀+β₁·d_ij/(p_i·p_j)^β₂))` when the pair straddles an international border, without `β₃` otherwise. **β₃ ≈ 0.17 — an international border cuts the between-location transmission probability roughly six-fold.** This is an *empirically fitted* border-friction estimate for Ebola specifically, and it is the strongest external support for the very low pooled cross-border rate this model calibrates (§3.4) |
| **S15** | **Gomes MFC et al. *Assessing the International Spreading Risk Associated with the 2014 West African Ebola Outbreak.* PLoS Curr Outbreaks 2014.** <https://pmc.ncbi.nlm.nih.gov/articles/PMC4169359/> | **New.** GLEAM structure: 3,362 subpopulations, IATA/OAG air flows plus short-range commuting, S-E-I-H-F-R with community/hospital/funeral transmission (R₀ 1.5–2.0; R_I 0.8, R_H 0.4, R_F 0.6); importation probability from 1,000 stochastic microsimulations tracking daily arrivals. Magnitude check: **most African countries outside the affected region carried <5% short-term importation probability** even in the uncontrolled 2014 epoch (§5) |
| **S16** | **ECDC. *Epidemiological update: outbreak of EVD in West Africa, 23 October 2014.*** <https://www.ecdc.europa.eu/en/news-events/epidemiological-update-outbreak-ebola-virus-disease-west-africa-23-october-2014> | **New.** WHO-reported **9,936 cases** in West Africa as of **2014-10-19** (Guinea 1,540 / Liberia 4,665 / Sierra Leone 3,706); **Nigeria 20 cases, 8 deaths**; **Senegal 1 imported case**; **Mali first confirmed case 2014-10-23** (child arrived from Guinea). Supplies the historical spillover precedent rate used to bound the erosion/collapse regimes (§4.5) |

Supporting date attributions taken from search-result summaries rather than a direct fetch, and used
only for the *timing* of the three 2014 importations, not for any count: Nigeria's index case arrived in
Lagos **2014-07-20** (CDC MMWR 2014;63(39), <https://www.cdc.gov/mmwr/preview/mmwrhtml/mm6339a5.htm>);
Senegal's imported case was confirmed **2014-08-29**; Mali experienced **two separate introductions**
(Kayes, then a Bamako cluster from a second index), with all contacts completing follow-up by December
2014 (WHO, <https://apps.who.int/mediacentre/news/ebola/10-november-2014-mali/en/index.html>).

**Deliberately not used.** Search again surfaced 2026-dated current-outbreak risk assessments — a
recalibrated stochastic spillover-modelling study naming Ituri Province (Lancet Infect Dis 2026,
`PIIS1473-3099(26)00320-8`, and its SSRN preprint), the Fanelli medRxiv country rankings, and a public
"Spread Risk Assessment" dashboard for this outbreak. **None of their outbreak figures, importation
probabilities, country rankings or risk levels were used as inputs.** Data discipline reserves outbreak
and risk figures to in-repo files, and adopting another forecaster's probabilities would not be an
independent estimate. Two consequences, stated plainly:

- **WHO's overall regional risk level is not quoted.** It is a risk figure and no WHO assessment exists
  in the repository, so this driver is carried **structurally** (via the three-regime mixture in §4.5
  and the air term) rather than as a cited level. This is a deliberate, and imperfect, discipline call.
- Repeated independent references to **Ituri Province** in 2026 literature *titles* are treated as
  **corroboration** of the geographic structural prior in §4.1 — not as an input. The prior would be
  unchanged if they did not exist.

---

## 2. Frame

**Source (affected) countries:** `DRC;Uganda`. Both are *sources* of spillover and **never appear as
`neighbour_country`**.

*The Uganda call, made explicitly this week.* Uganda is 51 days past its last confirmed case with zero
contacts under follow-up — past the 42-day EVD threshold. It is a live question whether it should still
be counted as affected, and the answer matters: dropping it would move Uganda **into** the neighbour set
as, by a wide margin, its highest-risk member. I keep Uganda as a source, for three reasons, and flag it
as the largest framing uncertainty (§9):

1. **No end-of-outbreak declaration exists in the repository.** The 42-day clock is a *precondition* for
   a declaration, not the declaration itself, and a declaration is an authoritative act I have no
   in-repo record of. Inferring one would be exactly the kind of remembered/invented fact the data
   discipline forbids.
2. **The in-repo Uganda observation window ends 2026-07-28.** I can verify 37 case-free days from the
   repository; the remaining 14 days to `forecast_date` are simply unobserved. The file has not updated
   in a week.
3. The task's specified neighbour set corresponds to DRC + Uganda as sources, and nothing in-repo
   contradicts it.

Uganda's *forward* source pressure is nonetheless set to **zero** in the model (§4.1): 51 days case-free,
0 active contacts, 0 admissions. So the frame is conservative in name only — the hazard is DRC-driven.

**Neighbour set (9)** — the union of DRC's and Uganda's land-border neighbours minus the affected
countries. Static border geography is used only to enumerate the set:

> Republic of the Congo · Central African Republic · South Sudan · Rwanda · Burundi · Tanzania ·
> Zambia · Angola · Kenya

*Exclusions.* DRC and Uganda (sources, not targets). Countries with only isolated imported or medevac
cases and no border adjacency (e.g. France, Germany) are **not** neighbours. Sudan is excluded — it
borders South Sudan and CAR, not DRC or Uganda. Kenya has no DRC land border but is retained because it
borders Uganda and is the region's principal air hub. This is exactly the nine-country set WHO itself
prioritised in 2018–20 (S6), with Kenya substituted in place of Uganda.

**Horizons.** Weekly reporting week-endings are **Sundays**, verified against the newest in-repo dates
(§1.1). The four Sunday week-endings on/after `forecast_date` 2026-08-11:

| horizon | horizon_date | weekday | days_from_anchor | window length |
|---|---|---|---|---|
| +1 | 2026-08-16 | Sunday | 8 | 8 days |
| +2 | 2026-08-23 | Sunday | 15 | 7 days |
| +3 | 2026-08-30 | Sunday | 22 | 7 days |
| +4 | 2026-09-06 | Sunday | 29 | 7 days |

Because the anchor is a Saturday, the +1 window is 8 days; the model scales that week's source pressure
by 8/7. Probabilities are **cumulative** — the chance the event has been observed by the end of the week
ending `horizon_date`.

**Events.**
- `imported_case` — ≥1 laboratory-confirmed BDBV case detected in the country (importation / onset).
- `local_transmission` — sustained local transmission (≥1 onward generation beyond an imported case)
  established *and observed* in the country.

---

## 3. Calibration: how much spillover hazard is there in total?

Two independent routes to the **pooled nine-neighbour** detected-appearance rate per source confirmed
case, blended 50/50; the corridor model then only *allocates* that pooled hazard between the nine. Two
further historical precedents are computed as comparators (§3.4) and used to bound the regime
multipliers, not to set the central rate.

### 3.1 Route (ii) — the pooled zero-observation constraint

Over the outbreak to date the nine neighbours have collectively absorbed the exposure generated by

> **4,221 source confirmed cases** (DRC incident confirmed 2026-05-14 → 2026-08-08 = 4,209 − 8 = 4,201,
> plus Uganda's 20)

and have produced **zero** confirmed BDBV cases. Treating detected appearances as Poisson in source
cases, the Jeffreys Gamma(0.5, 4221) posterior on the pooled rate is

| quantity | value (per source confirmed case) | prior run (n = 3,814) |
|---|---|---|
| posterior mean | **1.185 × 10⁻⁴** | 1.311 × 10⁻⁴ |
| 95th percentile | 4.550 × 10⁻⁴ | 5.036 × 10⁻⁴ |
| rule of three, 3/n (S4) | 7.107 × 10⁻⁴ | 7.866 × 10⁻⁴ |

A further 407 source cases with still no neighbour detection pulls the posterior mean down ~10%.

### 3.2 Route (i) — Uganda-corridor extrapolation

| phase | window | DRC new confirmed (in-repo) | Uganda importations (in-repo) | detected rate per source case |
|---|---|---|---|---|
| 1 — pre/early border hardening | 2026-05-14 → 06-21 | 1,040 | 15 | **0.0144** |
| 2 — hardened borders, PoE screening | 2026-06-21 → **07-28** | **2,312** | **0** | Jeffreys mean **2.163 × 10⁻⁴** (95th pct 8.31 × 10⁻⁴) |

Phase 2 is deliberately **not** extended to the anchor: the repository carries no Uganda observation
after 2026-07-28, so route (i) gains no information this week and is unchanged. Phase 1's rate applied to
phase 2 would have predicted **33** importations into Uganda; **0** occurred.

Converting to an event rate with the reference eventual-detection probability `d_eff(Uganda) = 0.782`
gives `kappa_Uganda = 2.765 × 10⁻⁴` importation events per source case per unit corridor weight (Uganda's
weight = 1.0 by construction). Applying the §4.2 allocation weights and each neighbour's own eventual
detection (Σᵢ wᵢ·d_effᵢ = 0.5393) extrapolates to a pooled neighbour detected rate of
**1.491 × 10⁻⁴** per source case.

### 3.3 Blend

The two routes remain **independent** and now agree to within 12% (1.185 vs 1.491 × 10⁻⁴). Blended 50/50:

> **pooled detected-appearance rate = 1.338 × 10⁻⁴ per source confirmed case**
> → `kappa = 2.481 × 10⁻⁴` importation **events** per source case per unit allocation weight

### 3.4 Four independent readings of the same quantity

| reading | rate per reported source case | ratio to blended | control context |
|---|---|---|---|
| **This outbreak, pooled zero-count** (§3.1) | 1.185 × 10⁻⁴ | 0.9× | hardened, active response |
| **This outbreak, Uganda corridor phase 2** (§3.2) | 1.491 × 10⁻⁴ | 1.1× | hardened, active response |
| **2018–20 Kivu, zero-count on these same nine** (S12) | 1.441 × 10⁻⁴ | 1.1× | active response |
| **2014–16 West Africa, realized importations** (S16) | **3.019 × 10⁻⁴** | **2.3×** | essentially uncontrolled |
| this outbreak, Uganda corridor **phase 1** (§3.2) | 1.44 × 10⁻² | 108× | pre-hardening, adjacent corridor |

The 2014–16 reading is the new one and it is the most useful, because it prices the *uncontrolled*
regime from realized events rather than from assertion. Three detected regional importations —
**Nigeria 2014-07-20** (by air), **Senegal 2014-08-29** and **Mali 2014-10-23** (by land) — had occurred
by 2014-10-23, against the **9,936** cases WHO had reported in Guinea, Liberia and Sierra Leone as of
2014-10-19 (S16). That is 3.0 × 10⁻⁴ per *reported* source case, or 2.0 × 10⁻⁴ on the strictly
as-of-19-October count of two. Both sides of the comparison use reported-case denominators, so 2014's
under-ascertainment does not break it.

Two things follow. (a) The blended central rate is 0.44× the fully-uncontrolled 2014 rate — a plausible
place for a hardened-border regime to sit, not an implausibly small number. (b) **A ×12 collapse
multiplier, as used on 08-04, would have implied 5.3× the fully-uncontrolled 2014 rate.** That is not a
credible four-week scenario, and §4.5 tempers it.

S14 supports the level from a completely different direction: fitting a gravity model to observed West
African EVD spread, an international border multiplied the between-location transmission probability by
**β₃ ≈ 0.17**, a ~six-fold reduction. Cross-border spread of this pathogen is empirically, strongly
suppressed relative to within-country spread — which is what a pooled rate of ~10⁻⁴ per source case
expresses.

---

## 4. Model

Script: `forecasts/spread/2026-08-11_spillover_model.py` (pure standard library, re-runnable, prints its
full derivation). Poisson importation hazard (per source case) → negative-binomial branching process for
onward transmission → detection/recognition lags → three-regime control mixture, now with an
undetected-pipeline term.

### 4.1 Source pressure `N_w` — and where transmission is

Uganda's forward contribution is **zero** (51 days case-free, 0 contacts, 0 admissions). Two log-linear
fits to the last five weekly increments, damped (damp 0.93, growth cap 1.45):

| treatment | fitted weekly growth | projection +1…+4 | 4-week total |
|---|---|---|---|
| raw (takes the 07-22 jump at face value) | 1.087 | 648 / 696 / 745 / 794 | 2,883 |
| backlog-adjusted (§1.1) | 1.025 | 540 / 551 / 562 / 572 | 2,225 |
| **blended, 0.70 adjusted / 0.30 raw** | — | **572 / 595 / 617 / 639** | **2,423** |
| **after 8/7 scaling of the +1 window** | — | **654 / 595 / 617 / 639** | **2,504** |

`W_ADJ` rises 0.60 → 0.70. The raw fit has now over-projected twice running (877 vs 602; 688 vs ~475)
while the adjusted reading tracked; a third of the weight is still held back in case the 07-22 jump was
a genuine surge. Against the prior run's 3,239, the 4-week source total falls **23%**.

*Geographic prior — labelled structural, and still the largest single lever.* The repository carries
**national** DRC totals only; no province breakdown exists in-repo, so the location of active
transmission is not an in-repo fact. Two in-repo signals point to an eastern, Uganda-facing focus:
(i) 15 detected importations into Uganda, and (ii) the virus is Bundibugyo ebolavirus, first described in
the Ugandan border district of that name. Independent 2026 literature titles referencing Ituri Province
are consistent but are *not* inputs (§1.2). The `C_i` values below assume an **Ituri / North Kivu axis**
— adjacent to Uganda and South Sudan, ~250–500 road-km from the Rwanda crossings, and >1,000 km from the
Zambian, Angolan and Congo-river borders. **If transmission is established further west or south, the
CAR / Republic of the Congo / Zambia / Angola numbers are too low and South Sudan's is too high.**

### 4.2 Allocation weight `w_i = C_i · S_i + A_i`

Unchanged from 08-04. `C_i` is land-corridor connectivity to the presumed active zone with the Uganda
corridor = 1.0 (*structural prior*, anchored on S7–S11); `S_i = (100 − C11_i)/(100 − C11_Uganda)` is
residual porosity derived from WHO e-SPAR 2024 C11 (S5); `A_i` is an air-mediated component
(*structural prior*, motivated by S13) summing to ~11% of total weight so land routes stay dominant.
Only *relative* weights matter, because `kappa` is calibrated (§3.3) to reproduce the pooled hazard.

### 4.3 Detection `d_i` and recognition `sv_i`

```
d_i = 0.75 · ( score_i / score_Uganda )^2.5 · E_i ,   clipped to [0.15, 0.80]
score = 0.25·C11(PoE) + 0.45·C6(surveillance) + 0.30·C5(laboratory)
```

PoE gets the *smallest* weight because S3 shows syndromic screening misses roughly half of infected
travellers for a long-incubation pathogen — most real detections come from health-facility surveillance
plus laboratory confirmation. `E_i` is a documented EVD-specific readiness multiplier tempering the
self-reports, from S6 and S7 (Rwanda 1.05, Kenya 1.00, Burundi 0.95, Zambia 0.90, South Sudan 0.85,
Republic of the Congo 0.75, Tanzania 0.72, CAR 0.70, Angola 0.65).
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

*A precedent that pulls the other way, and why it is not adopted.* Of the ~4 distinct 2014 introductions
into Nigeria, Senegal and Mali (Mali had two), **two produced onward generations** — Nigeria's 19
secondary cases and the Bamako cluster — implying ~50% versus this model's `q` of 0.19–0.35. Those
countries had no EVD experience, no alert and no preparedness programme; today's neighbours have had
eight years of targeted EVD preparedness (S6) and are on alert during an active regional outbreak. The
model stays anchored on the current outbreak's own realized record, which is the more relevant evidence,
and the 2014 bracket is represented by the erosion regimes rather than by raising `q`. This is a genuine
upside risk on `local_transmission`, listed in §9.

### 4.5 Three-regime control mixture

A single point rate cannot represent leakage *stepping up* during the window (control fatigue, a
displacement event, the epidemic reaching a new border area). Probabilities are computed **within** each
regime and then mixed:

| regime | weight | rate multiplier | implied pooled rate | vs 2014 uncontrolled rate (S16) |
|---|---|---|---|---|
| controls hold | 0.84 | ×1 | 1.34 × 10⁻⁴ | 0.44× |
| partial erosion / new front | 0.14 | ×4 | 5.35 × 10⁻⁴ | 1.77× |
| control collapse / major new corridor | **0.02** | **×8** | 1.07 × 10⁻³ | **3.54×** |

Implied mean multiplier **1.56** (was 1.75), placing the central pooled rate at 2.09 × 10⁻⁴ per source
case — 0.69× the fully-uncontrolled 2014 rate and 0.29× the rule-of-three upper bound, i.e. above a
constant-rate point estimate but comfortably inside the zero-observation posterior. The collapse
multiplier moves ×12 → ×8 for the reason in §3.4: ×12 implied 5.3× a fully-uncontrolled epidemic, which
is not a credible four-week scenario, whereas ×8 still allows 3.5× and keeps a genuine fat tail. The
collapse **weight** moves 0.03 → 0.02 as a twelfth week passes with zero detected neighbour cases and
DRC incidence turns down; the erosion weight is **held** at 0.14 because
`national_suspected_cases_under_investigation` is still growing (14,673 on 08-05), which signals wide
geographic reach and slow isolation. Mixing after computing each regime's probability, rather than
evaluating one Poisson at an inflated mean rate, correctly avoids overstating P(≥1 event) through the
concavity of `1 − e^(−Λ)`.

### 4.6 From hazard to the two events, with an undetected pipeline (new)

For neighbour *i*, week *w* and regime multiplier μ, the weekly event hazard is
`m_w = N_w · kappa · w_i`, and

```
P_imported(k | μ) = 1 − exp( −Σ_w m_w·μ·F_i(w,k) )
P_local(k | μ)    = 1 − exp( −Σ_w m_w·μ·L_i(w,k) )
P(k) = Σ_regimes weight · P(k | μ)
```

For **forecast weeks** `w ≥ 0` (lag Δ = k − w) this is the 08-04 formulation:
`F = 1 − (1 − d·a(Δ))(1 − q·g(Δ))`, `L = q·g(Δ)`.

The **new pipeline term** covers `w ∈ {−1, −2}` — importations that already occurred in the two weeks
before the anchor and have *not yet surfaced*. The 08-04 model ignored these, which understated
near-term risk and, in particular, forced `local_transmission` at +1/+2 onto the rare-event floor by
construction: a fresh introduction cannot be confirmed as sustained transmission inside a week, but a
two-week-old undetected one can. Those events are carried forward **thinned** by the probability they
escaped surfacing by the anchor, `u = (1 − d·a(Δ₀))(1 − q·g(Δ₀))` with Δ₀ = −w − 1, and then
**re-conditioned** on that survival:

```
F(w,k) = 1 − A·B ,  L(w,k) = 1 − B ,
A = (1 − d·a(Δ))/(1 − d·a(Δ₀)) ≤ 1 ,   B = (1 − q·g(Δ))/(1 − q·g(Δ₀)) ≤ 1
```

so `L ≤ F` holds in this branch too, and hence `P_local ≤ P_imported` regime-wise and after mixing, with
both non-decreasing in *k*. Weeks earlier than −2 contribute nothing because `g` is capped at Δ = 3.
Pipeline source cases are the backlog-adjusted 475 (week ending 08-08) and 540 (week ending 08-01), and
they contribute **0.228 of the 1.019** expected controls-hold importation events in the window (22%).

There is a mild internal conservatism worth naming: route (ii)'s denominator (§3.1) includes the most
recent source cases, whose importations could not yet have surfaced, which biases the calibrated rate
slightly *down*. The pipeline term is the correct forward-side counterpart, so the two partly cancel.

Post-processing: round to 2 dp, apply a **0.01 rare-event floor** (these are rare events, not impossible
ones), then re-impose monotonicity and `local ≤ imported`.

### 4.7 Resulting parameters and expected importation events

| neighbour | C | S (SPAR C11) | A | w | d | R | q | sv | d_eff | forecast events | pipeline events | **total** |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| South Sudan | 0.200 | 2.21 (27) | 0.010 | **0.452** | 0.33 | 0.64 | 0.24 | 0.68 | 0.41 | 0.281 | 0.082 | **0.363** |
| Burundi | 0.070 | 2.42 (20) | 0.010 | 0.180 | 0.26 | 0.68 | 0.25 | 0.57 | 0.34 | 0.112 | 0.035 | 0.147 |
| Rwanda | 0.150 | 1.00 (67) | 0.022 | 0.172 | 0.54 | 0.51 | 0.21 | 0.63 | 0.58 | 0.107 | 0.025 | 0.131 |
| Central African Republic | 0.060 | 2.42 (20) | 0.006 | 0.151 | 0.15 | 1.78 | 0.35 | 0.35 | 0.23 | 0.094 | 0.033 | 0.127 |
| Republic of the Congo | 0.040 | 2.03 (33) | 0.025 | 0.106 | 0.25 | 1.38 | 0.32 | 0.45 | 0.33 | 0.066 | 0.021 | 0.087 |
| Kenya | 0.035 | 1.21 (60) | 0.030 | 0.072 | 0.58 | 0.39 | 0.19 | 0.80 | 0.63 | 0.045 | 0.010 | 0.055 |
| Tanzania | 0.040 | 1.00 (67) | 0.012 | 0.052 | 0.45 | 0.69 | 0.25 | 0.58 | 0.51 | 0.032 | 0.008 | 0.041 |
| Angola | 0.020 | 1.61 (47) | 0.018 | 0.050 | 0.48 | 0.99 | 0.29 | 0.78 | 0.57 | 0.031 | 0.008 | 0.039 |
| Zambia | 0.025 | 1.00 (67) | 0.012 | 0.037 | 0.49 | 0.57 | 0.23 | 0.72 | 0.55 | 0.023 | 0.006 | 0.029 |
| **total** | | | | **1.273** | | | | | | **0.791** | **0.228** | **1.019** |

Under the mixture the expected total is 1.019 × 1.56 ≈ **1.6 importation events** into the nine
neighbours over the window, of which ~0.5 would be expected to surface as a confirmed case inside it.

---

## 5. Per-neighbour assessment and probabilities

Cumulative `imported_case` / `local_transmission`, +1 → +4 (as emitted):

| neighbour | imp +1 | +2 | +3 | **+4** | loc +1 | +2 | +3 | **+4** |
|---|---|---|---|---|---|---|---|---|
| **South Sudan** | 0.04 | 0.08 | 0.11 | **0.15** | 0.01 | 0.02 | 0.03 | **0.04** |
| **Rwanda** | 0.02 | 0.04 | 0.07 | **0.09** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Burundi** | 0.01 | 0.03 | 0.04 | **0.05** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Kenya** | 0.01 | 0.02 | 0.03 | **0.04** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Republic of the Congo** | 0.01 | 0.02 | 0.02 | **0.03** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Central African Republic** | 0.01 | 0.01 | 0.02 | **0.03** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Angola** | 0.01 | 0.01 | 0.02 | **0.03** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Tanzania** | 0.01 | 0.01 | 0.02 | **0.02** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Zambia** | 0.01 | 0.01 | 0.01 | **0.02** | 0.01 | 0.01 | 0.01 | **0.01** |
| **ANY_NEIGHBOUR** | 0.11 | 0.21 | 0.30 | **0.38** | 0.02 | 0.04 | 0.07 | **0.10** |

Because these are rare events, eight of the nine `local_transmission` values collapse onto the 0.01 floor
at 2 dp. The unrounded model ordering (printed by the script) is documented so the ranking is not lost:

| unrounded, +4 | imported_case | local_transmission |
|---|---|---|
| South Sudan | 0.1493 | 0.0396 |
| Rwanda | 0.0863 | 0.0120 |
| Burundi | 0.0534 | 0.0142 |
| Kenya | 0.0407 | 0.0055 |
| Republic of the Congo | 0.0313 | 0.0088 |
| Central African Republic | 0.0303 | 0.0109 |
| Angola | 0.0256 | 0.0059 |
| Tanzania | 0.0240 | 0.0040 |
| Zambia | 0.0187 | 0.0032 |

*Magnitude check against S15.* In the uncontrolled 2014 epidemic, GLEAM put most African countries
outside the affected region below **5%** short-term importation probability. Seven of the nine here sit
at or below 5% at +4; the two above (South Sudan 0.15, Rwanda 0.09) are direct land neighbours of the
active zone, the analogue of the countries GLEAM did *not* place in that bracket. The ordering of
magnitudes is consistent.

**South Sudan — highest, 0.15 by +4 (was 0.18).** The only neighbour combining direct adjacency to the
presumed active zone (Ituri's Aru territory abuts Morobo/Yei; Haut-Uele abuts Ezo/Yambio) with weak
countervailing controls: SPAR C11 = 27, the second-lowest PoE score in the set, conflict-affected
borders, and long-standing Congolese refugee, trade and healthcare movement (all four of S10's drivers
apply). Its allocation weight (0.452) is 2.5× the next country's. Traffic is an order of magnitude below
the Uganda corridor (S8 ratio 0.145, and DRC-side roads are worse), which is why `C` is 0.20 rather than
1.0, but porosity multiplies 2.21× of that back. Detection is the binding constraint on the *observable*
event: 0.363 expected events translate into only 0.15 because `d` = 0.33. It is also the only neighbour
whose `local_transmission` clears the floor at 2 dp (0.04) — driven by hazard volume rather than by weak
control, since SPAR gives it a mid-range control index.

**Rwanda — 0.09 by +4 (was 0.11).** By raw volume the region's largest cross-border flow
(20,000–50,000 crossings/day at Goma–Gisenyi, S9); that alone would rank Rwanda first. Three things pull
it down: the Goma crossings are 250–500 road-km from the presumed Ituri/North Kivu focus; Rwanda's
control posture is among the strongest of the nine (SPAR C11 = 67, readiness multiplier 1.05 from its
documented cross-border MoUs and surveillance meetings, S6); and Rwanda recorded **zero** importations
across the entire 2018–20 Kivu outbreak (S12) despite Goma itself reporting cases. Its high detection
(`d` = 0.54) means an importation would very likely be *caught*, so its `imported_case` sits high
relative to its hazard while `local_transmission` stays at the floor (R = 0.51).

**Burundi — 0.05 by +4 (was 0.07).** WHO Priority One in 2018–20 (S6) and the **weakest PoE score in the
set** (SPAR C11 = 20), giving it the second-highest allocation weight (0.180) — marginally above
Rwanda's. It nonetheless ranks *third* on `imported_case` because its detection (0.26) is less than half
Rwanda's: the same evidence that raises Burundi's true importation risk lowers its probability of being
*seen*. The Uvira–Gatumba crossing carries dense daily trade traffic and Bujumbura sits ~20 km from the
DRC border, but South Kivu is well away from the presumed active zone. Burundi's unrounded
`local_transmission` (0.0142) is the **second highest** of the nine, above Rwanda's despite a lower
`imported_case`.

**Kenya — 0.04 by +4 (was 0.05).** No DRC land border. Its land route is Uganda-mediated and that route
is now dormant (Uganda 51 days case-free, **0 contacts under follow-up**, in-repo); what remains is
largely the Nairobi air hub, where Kenya carries the largest `A_i` (0.030). It also has the highest
detection (0.58) and the strongest control (R = 0.39) of the nine, so it is the clearest case where the
probability of *detecting* an importation far exceeds the probability of a chain — its unrounded
local/imported ratio (**0.135**) is the lowest in the set.

**Republic of the Congo — 0.03 / Central African Republic — 0.03 by +4.** SPAR C11 of 33 and 20 and the
S6 finding that both received "negligible" preparedness funding make them the leakiest of the low-volume
neighbours, and both have the weakest control of the nine (R = 1.38 and 1.78 → q = 0.32 and 0.35). CAR's
Bas-Uele / Haut-Uele / Nord-Ubangi borders are among the least surveilled in the region; the Republic of
the Congo's exposure is dominated by Kinshasa–Brazzaville, one of the world's busiest river crossings,
but that requires the epidemic to reach Kinshasa first — a tail scenario over four weeks, which is what
`A_i` and the mixture represent. CAR carries the **highest** local-to-imported ratio of the nine (0.36
unrounded, vs 0.27 for South Sudan and 0.135 for Kenya): an importation into CAR is the one most likely
to be found late, as a cluster rather than as an index case.

**Angola — 0.03 / Tanzania — 0.02 / Zambia — 0.02 by +4.** Tanzania's DRC border is Lake Tanganyika
(Kalemie–Kigoma boat traffic), remote from the active zone; it also borders Uganda. S7 is why its
detection (0.45) sits below its self-reported capacity: 12 of 20 Kigoma PoEs are unofficial and PoE
detection capacity there is documented as low. Kasumbalesa (Zambia) is a very high-volume trucking
corridor (500–700 trucks/day, S11) and Angola's Kasai/Kwango borders are porous (SPAR C11 = 47), but both
are >1,000 km from the presumed active zone with no in-repo evidence of transmission in Haut-Katanga,
Tanganyika, Kasai or Kwango. These three are the values most sensitive to the geographic prior being
wrong, and are held above zero mainly by the air term.

---

## 6. `ANY_NEIGHBOUR`

Computed as specified: `ANY = 1 − Πᵢ(1 − pᵢ)` over the nine neighbours, evaluated on the **unrounded**
mixture probabilities under an explicit **approximate-independence** assumption, then clamped into
`[maxᵢ pᵢ, Σᵢ pᵢ]` of the published 2-dp values so the aggregate stays coherent with the emitted
per-neighbour rows.

| event | horizon | maxᵢ pᵢ | **published ANY** | Σᵢ pᵢ | independence (unrounded) | regime-consistent |
|---|---|---|---|---|---|---|
| imported_case | +1 | 0.04 | **0.11** | 0.13 | 0.106 | 0.103 |
| imported_case | +2 | 0.08 | **0.21** | 0.23 | 0.210 | 0.198 |
| imported_case | +3 | 0.11 | **0.30** | 0.34 | 0.300 | 0.278 |
| imported_case | +4 | 0.15 | **0.38** | 0.46 | 0.381 | 0.348 |
| local_transmission | +1 | 0.01 | **0.02** | 0.09 | 0.015 | 0.015 |
| local_transmission | +2 | 0.02 | **0.04** | 0.10 | 0.039 | 0.039 |
| local_transmission | +3 | 0.03 | **0.07** | 0.11 | 0.069 | 0.067 |
| local_transmission | +4 | 0.04 | **0.10** | 0.12 | 0.100 | 0.097 |

Independence is an approximation and biases the aggregate **upward**, because all nine hazards share the
same source term `N_w` *and* the same control regime. The last column is the regime-correlated
counterpart — aggregating within each control regime and then mixing. At +4 it is **0.35** rather than
0.38 for `imported_case`; a reader who prefers the correlated treatment should shade the aggregate down
by ~0.03 at +3/+4 (the gap is smaller than the prior run's ~0.06 because the collapse regime, which
drove most of the correlation, now carries less weight and a smaller multiplier). The independence
figure is published as specified; the correlated figure is printed by the model script.

---

## 7. Leading indicators to watch

1. **DRC weekly confirmed incidence** in `data/processed/DRC_numerical_data_daily.csv`. Every probability
   is close to linear in the projected 4-week case total. The backlog-adjusted series has gone
   540 → 540 → 475; a second declining week would justify dropping the raw-fit weight further and cutting
   the aggregate by roughly a fifth, while a return to 800+/week would raise it comparably.
2. **`national_suspected_cases_in_isolation`** — 595 at anchor, down from 773 on 07-25. A sustained fall
   is the cleanest independent corroboration that the turn in confirmed incidence is real and not a
   reporting artefact.
3. **`national_suspected_cases_under_investigation`** — 14,673 (08-05), still climbing. A rising
   investigation backlog signals wider geographic reach and slower isolation, and is the main argument
   for holding the erosion regime weight at 0.14.
4. **Data integrity of the INSP feed.** Two of the last five daily rows were unusable (08-06 corrupt,
   08-07 missing). If extraction failures persist, the anchor ages and the pipeline term (§4.6) carries
   more of the near-term probability than it should.
5. **Uganda's status.** 51 days past its last case with 0 contacts under follow-up, and the in-repo file
   is 14 days stale. A **formal end-of-outbreak declaration** would remove one source country and move
   Uganda into the neighbour set as its highest-risk member (§9). A **new Uganda case** would do the
   opposite and would invalidate the §3.2 phase-2 calibration outright.
6. **First appearance of a province breakdown** in the INSP sitreps. The geographic prior in §4.1 is the
   largest single lever on the ranking; provincial data would replace it with evidence.
7. **Any confirmed case in a neighbour.** The first detected importation anywhere sets
   `ANY_NEIGHBOUR imported_case` to 1.0 and moves the whole question to `local_transmission`.
8. **Border-measure changes on the Rwanda and South Sudan corridors.** Per S10 a closure *displaces* flow
   to less-monitored routes, so hardening can raise the undetected share while lowering the detected
   count — it cuts both ways for `imported_case`.

---

## 8. Material revisions vs the 2026-08-04 prior

`ANY_NEIGHBOUR imported_case` at +4 went **0.45 → 0.38**; South Sudan **0.18 → 0.15**; Rwanda
**0.11 → 0.09**. But the curve also **flattened**: at +1 the aggregate rose **0.07 → 0.11**, and
`local_transmission` rose at every horizon (+4: 0.09 → 0.10). Five revisions:

| # | Revision | Effect |
|---|---|---|
| **V1** | **Data hygiene (§1.1).** The 2026-08-06 row is a corrupt extraction (cumulative confirmed 5 between 3,973 and 4,209) and 08-07 is missing. Rows breaking monotonicity are dropped; the anchor is 2026-08-08, a Saturday, so horizon offsets are 8/15/22/29 days and the +1 window is 8 days. | Prevents a spurious negative weekly increment; mildly *raises* +1 via the longer first window |
| **V2** | **Source pressure cut 23%, backlog reading upweighted (§4.1).** The prior projected 688 new confirmed for the week ending 08-09 against a realised ~475 — the second consecutive raw-fit over-projection. `W_ADJ` 0.60 → 0.70; 4-week projection 3,239 → 2,504 (after the 8/7 scaling). | Largest single downward driver, ~−23% on every hazard |
| **V3** | **Undetected-pipeline term (new, §4.6).** Importations from the two pre-anchor weeks that have not yet surfaced are carried into the window, thinned by their probability of having escaped detection and re-conditioned on that survival. | Adds 22% to expected events, concentrated at +1/+2; the reason `local_transmission` is no longer floor-pinned at short horizons and the reason +1 rose despite everything else falling |
| **V4** | **Collapse multiplier ×12 → ×8, weight 0.03 → 0.02, on historical precedent (§3.4, S16).** The 2014–16 West Africa outbreak produced ~3.0 × 10⁻⁴ detected regional importations per reported source case in an essentially uncontrolled epoch; ×12 would have implied 5.3× that, which is not a credible four-week scenario. Mean multiplier 1.75 → 1.56. | ~−11% on every probability, and a much smaller independence-vs-correlated gap in `ANY_NEIGHBOUR` |
| **V5** | **Calibration refreshed (§3.1).** 407 more source cases with still zero neighbour detections: pooled zero-observation mean 1.311 → 1.185 × 10⁻⁴. Route (i) unchanged (no new Uganda observation). Blended pooled rate 1.401 → 1.338 × 10⁻⁴. | ~−5% |

Two things did **not** change: the neighbour set (§2) and the geographic structural prior (§4.1). The
`C_i`, `A_i` and SPAR-derived parameters are also unchanged — no new evidence bearing on them arrived.

---

## 9. Key uncertainties

- **The Uganda framing call (§2)** is the largest structural uncertainty this week and it is new. Uganda
  is 51 days past its last case with zero contacts under follow-up. If it is in fact no longer affected,
  the correct neighbour set is **ten** countries and Uganda would be the highest-risk member of it by a
  wide margin — it has the busiest corridor into the active zone (S8: 190,032 movements at 15 FMPs) and
  15 realized importations already. Its `imported_case` at +4 would plausibly be several times South
  Sudan's. Nothing in this CSV covers that scenario. Resolving it requires an authoritative
  end-of-outbreak declaration, which is not in the repository.
- **Location of active transmission (structural prior, §4.1)** — the dominant modelling uncertainty.
  In-repo data are national only. The Ituri / North Kivu assumption drives South Sudan's rank; a westward
  or southward shift would re-order the table and raise CAR / Republic of the Congo / Zambia / Angola.
- **The zero-neighbour-case state is framing-derived, not an in-repo datum (§1.1).** The repository tracks
  only DRC and Uganda. If any neighbour has in fact already detected a case, its `imported_case` values
  are a floor and the §3.1 calibration is too low. This remains the single assumption most worth
  verifying against a WHO situation report before the forecast is used.
- **`local_transmission` may be too low.** The 2014 precedent implies ~50% of introductions produced
  onward generations (§4.4) versus this model's 19–35%. The model deliberately anchors on Uganda's
  realized record instead, because 2014's receiving countries had no EVD preparedness; but if a neighbour
  with weak control (CAR, Republic of the Congo) is the one that receives an importation, the 2014 figure
  is the better guide and these values are roughly halved-too-low.
- **Route (i) is biased low.** Uganda's phase-2 zero reflects an *actively responding, hardened* country
  (5,465 travellers screened). The neighbours are not in that state, so extrapolating from the Uganda
  corridor understates their rate. The 50/50 blend with route (ii), which carries no such bias, limits
  but does not remove this.
- **The turn in incidence may be a reporting artefact.** The anchor week is six observed days pro-rated to
  seven, in a week where two of five daily rows failed extraction. If the 475 is an artefact of a
  degraded feed rather than a real decline, source pressure — and every probability — is ~20% too low.
- **Pipeline depth (structural prior).** Two pre-anchor weeks are carried. Deeper lags contribute nothing
  only because `g(Δ)` is capped at Δ = 3; a slower real recognition curve would extend the pipeline and
  raise near-term probabilities.
- **SPAR scores are self-reported** and compressed (32–63 on the detection composite across this set). The
  `E_i` multipliers, the 2.5 stretch exponent and the detection/recognition floors are structural priors
  compensating for that. Where SPAR and documented field evidence conflict — Tanzania's C11 = 67 versus
  S7's "low detection capacity … 12 of 20 Kigoma PoEs unofficial" — the field evidence wins via `E_i`.
- **Detection asymmetry.** `imported_case` is an *observation* event, so the ranking partly measures
  surveillance capacity, not just true risk. True importation hazard into CAR (0.127 expected events) is
  close to Rwanda's (0.131, but with 3.6× the detection probability), yet CAR's published `imported_case`
  is a third of Rwanda's. **Preparedness priorities should follow the `w` and expected-event columns of
  §4.7, not the probability columns.**
- **Regime weights (0.84 / 0.14 / 0.02) are structural priors**; the multipliers (×1 / ×4 / ×8) are now
  bounded by the S16 precedent but the choice of ×4 and ×8 within that bound remains judgment. They are
  the main lever on the tail and are transparent at the top of the model script.
- **`C_i` and `A_i` are structural priors**, anchored on static mobility references (S7–S11, S13) rather
  than fitted. They are the intended place to intervene as provincial or mobility evidence arrives.
- **Independence in `ANY_NEIGHBOUR` (§6)** biases the aggregate up by ~0.03 at +4.
- **Uganda snapshot staleness** — the dashboard is as-of 2026-07-28, 14 days before `forecast_date`; an
  importation in that gap would not be visible in-repo.
- **WHO's regional risk level is not an input (§1.2).** No WHO assessment exists in the repository and
  data discipline reserves risk figures to in-repo files, so this driver is represented structurally. If
  an authoritative WHO regional risk level is available to the reader and it is "high", the erosion
  regime weight in §4.5 is the right place to raise.
