# Cross-border spillover forecast — 2026 Bundibugyo virus (BDBV) outbreak

**forecast_date:** 2026-08-18 (run context)
**anchor_date:** 2026-08-15 (Saturday) — latest reliable DRC national sitrep figure in `data/processed/`
**anchor value:** DRC cumulative **4,945 laboratory-confirmed cases / 2,325 confirmed deaths**
(1,040 recovered) → **1,580 unresolved confirmed cases**
**source (affected) countries:** `DRC;Uganda`
**forecast targets:** the nine land-border neighbours of DRC ∪ Uganda, minus the affected countries

**outputs**
- forecast CSV: `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/spread/2026-08-18_full.csv` (80 rows)
- model script: `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/spread/2026-08-18_spillover_model.py`
- model input (country capacity): `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/spread/2026-08-04_spar_capacities.json` (WHO e-SPAR 2024, unchanged — reused)
- evidence / back-test / sensitivity: `/home/user/Ebola-Forecast-Claude-Numbers-Full/scripts/spread_forecast_evidence_2026-08-18.py`
- independent CSV self-check: `/home/user/Ebola-Forecast-Claude-Numbers-Full/scripts/spread_forecast_selfcheck_2026-08-18.py`

**prior:** `reasoning/2026-08-11_spread-forecast-full.md` + `forecasts/spread/2026-08-11_full.csv` +
`forecasts/spread/2026-08-11_spillover_model.py`. Read and used as a prior only; §8 documents the five
material revisions. The architecture is retained unchanged — the two independent calibration routes still
agree — but **the prior run's central epidemiological claim did not survive the week**, and §1.1 is
mostly about that.

---

## 1. Evidence base

### 1.1 In-repo outbreak data — the only source of outbreak and risk figures

**DRC** — `data/processed/DRC_numerical_data_daily.csv` (85 dated rows, 2026-05-14 → 2026-08-15; 84 carry
a confirmed-case value, 83 usable after hygiene). Provenance in `DRC_numerical_data_daily_metadata.json`: INSP situation reports, mirrored
via `https://github.com/INRB-UMIE/BDBV2026-Data` and, for the newest days, taken directly from the INSP
posts. The anchor row is recorded there as INSP **SitRep N°93 of 2026-08-15**
(`https://insp.cd/sitrep-n093-mvebdb-15-08-2026/`), values
`confirmed 4945 / deaths 2325 / recovered 1040`.

*Data hygiene.* The **2026-08-06** row remains a corrupt extraction (cumulative confirmed `5` between
3,973 and 4,209) and is dropped by the monotonicity filter — the only row dropped. A second, subtler
issue is fixed this week (V1): the model's week-ending lookup used to walk **backwards** to the last
observed value when a Sunday had no row, which mis-attributes an increment to the wrong week.
2026-06-28 has no row (06-27 = 1,274, 06-29 = 1,333); it is now linearly interpolated to 1,303.5. All
other Sunday week-endings in the fit window are observed directly.

*Sitreps N°90–92 (2026-08-12/13/14) carry a column-mapping fault.* The metadata's `insp_gap_fallbacks`
block assigns `recovered = 2184 / 2214 / 2272` and `deaths = 634 / 749 / 777` for those three days, which
is inconsistent in both directions with the observed neighbours 08-11 (deaths 2,128, recovered 918) and
08-15 (deaths 2,325, recovered 1,040) — the two fields are evidently transposed on those rows. **This
model uses only the cumulative confirmed-case series**, which is monotone and internally consistent
across all four days, so nothing downstream depends on the faulty columns. Deaths are quoted above only
from the clean 08-15 row.

| as-of | cum. confirmed | cum. confirmed deaths | recovered |
|---|---|---|---|
| 2026-08-08 (prior anchor) | 4,209 | 1,916 | 828 |
| **2026-08-15 (this anchor)** | **4,945** | **2,325** | **1,040** |

**The decline the prior run called did not happen.** This is the single most important change this week.

| week ending (Sunday) | 06-28 | 07-05 | 07-12 | 07-19 | 07-26 | 08-02 | 08-09 | 08-16* |
|---|---|---|---|---|---|---|---|---|
| raw new confirmed | — | 320 | 339 | 460 | **839** | 540 | **579** | **658*** |
| backlog-adjusted | — | 406 | 430 | 583 | 540 | 540 | **579** | **658** |

\* six observed days (2026-08-09 → 2026-08-15, **+564**, ≈94/day), pro-rated ×7/6.

The 08-11 run had only six days of its anchor week and read it as ~475, concluding
`540 → 540 → 475` — "incidence has turned down". With **2026-08-09 now published (4,381)** the realised
week ending 08-09 is **579**, and the current partial week is running at ~94/day. The backlog-adjusted
series therefore reads **540 → 540 → 579 → 658**: after a three-week plateau, incidence **resumed
growth**, at roughly +7%/week on the fitted trend and +13.6% on the last step.

The backlog adjustment is unchanged: the 2026-07-22 sitrep raised cumulative confirmed 2,536 → 2,905 in
one day (**+369** against a ~60–80/day background) and the excess (369 − 70 = 299) is redistributed over
the preceding weeks. Note that this week the backlog week has aged to the **edge** of the five-week fit
window, so the raw and adjusted readings have converged (four-week totals 2,785 vs 2,637, a 5% spread) —
the choice of `W_ADJ` is now nearly immaterial (V2).

*Back-test of the three prior rounds* (`scripts/spread_forecast_evidence_2026-08-18.py` §2; each run's
own +1 window, anchor → +1 horizon, with its published +1 projection):

| run | +1 window | span | projected | realised | proj/real |
|---|---|---|---|---|---|
| 2026-07-28 | 07-25 → 08-02 | 8 d | 877 | 602 | 1.46 (over) |
| 2026-08-04 | 08-02 → 08-09 | 7 d | 688 | 579 | 1.19 (over) |
| **2026-08-11** | 08-08 → 08-16 | 8 d | **654** | **736 in 7 of 8 days** | **0.89 (under)** |

Two consecutive over-projections were followed by a clear under-projection. That reversal is the reason
this run does not push the "raw fit runs hot" correction any further.

*Other in-repo signals, and their limits.* `national_suspected_cases_in_isolation` last reads **570**
(2026-08-11), against 595 (08-08) and 773 (07-25) — still consistent with faster case resolution.
`national_suspected_cases_under_investigation` last reads **14,673** (2026-08-05) and has had **no value
since**; the 08-11 run used its growth to justify holding the erosion regime weight, and that argument
can no longer be refreshed. Both fields are blank on every row from 08-12 onward, so the anchor week is
observed on the confirmed-case series alone.

**Uganda** — `data/processed/uganda/numerical_data_uganda_cases.csv` (daily, 2026-05-15 → 2026-07-28) and
`numerical_data_uganda_numerical_values.csv` (MoH dashboard snapshot, as-of 2026-07-28, per
`numerical_data_uganda_metadata.json`). **Both files are byte-identical to the 08-04 and 08-11 rounds** —
the snapshot is now **21 days stale**:

- cumulative confirmed **20** — of which **15 imported** and **5 locally acquired**; 2 deaths; 18 recoveries
- **last confirmed case 2026-06-21** → **58 days** before `forecast_date` (63 by the +1 horizon)
- **0 active contacts under follow-up**; 821 of 831 listed contacts completed 21-day follow-up; **0 current admissions**
- 5,465 travellers screened; 2,105 inbound / 1,714 outbound travellers; 604 alerts (594 verified); 2,482 persons tested
- case-free days **verifiable in-repo**: 37 (2026-06-21 → 2026-07-28); the further 21 days are unobserved

Uganda contributes three things, all in-repo, none of them forward hazard:

1. **Realized importation precedent** — 15 detected importations of this exact virus in this exact
   outbreak. Nothing else in the evidence base is as directly relevant.
2. **Realized onward-transmission ratio** — 15 imported produced 5 locally acquired cases, a crude
   **R_eff ≈ 5/15 = 0.33** for an introduced case under a competent, activated response. This anchors the
   model's `R` parameter (§4.4); it matches Toth et al.'s controlled R_c ≈ 0.3 (S2) and is corroborated
   independently by S17 (both 2019 Kivu-era importations into Uganda contained with no sustained
   transmission).
3. **Realized effect of a hardened corridor** — 37 verifiable case-free days and 2,312 further DRC
   confirmed cases with **zero** further importations (§3.2, phase 2).

**No neighbour data exists in the repository.** Consistent with the task framing (DRC + Uganda are the
currently affected countries; all nine neighbours are unaffected forecast targets), the model treats
**zero confirmed BDBV cases in any of the nine neighbours** as the observed state at the anchor. This is
a framing-derived constraint rather than a positive in-repo datum — flagged again in §9 — but it is the
single most informative fact available, and §3.1 uses it directly.

### 1.2 Web sources — methods, parameters and static reference only

No current-outbreak case, death or risk figure below comes from the web. S1–S16 are carried forward from
the 08-04 and 08-11 runs; **S17–S20 are new this week** (accessed 2026-08-18).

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
| S14 | Kramer AM et al. *Spatial spread of the West Africa Ebola epidemic.* R Soc Open Sci 2016;3:160294. <https://pmc.ncbi.nlm.nih.gov/articles/PMC5108957/> | Generalized gravity model fitted to observed EVD spread; **β₃ ≈ 0.17 — an international border cuts the between-location transmission probability ~six-fold** |
| S15 | Gomes MFC et al. *Assessing the International Spreading Risk Associated with the 2014 West African Ebola Outbreak.* PLoS Curr Outbreaks 2014. <https://pmc.ncbi.nlm.nih.gov/articles/PMC4169359/> | GLEAM magnitude check: **most African countries outside the affected region carried <5% short-term importation probability** even in the uncontrolled 2014 epoch |
| S16 | ECDC. *Epidemiological update: outbreak of EVD in West Africa, 23 October 2014.* <https://www.ecdc.europa.eu/en/news-events/epidemiological-update-outbreak-ebola-virus-disease-west-africa-23-october-2014> | WHO-reported **9,936 cases** as of **2014-10-19**; **Nigeria 20 cases**, **Senegal 1 imported case**, **Mali first case 2014-10-23** → the uncontrolled-regime precedent rate bounding §4.5 |
| **S17** | **Potter C, Mullen L, Ssendagire S, et al. *Retrospective identification of key activities in Uganda's preparedness measures related to the 2018–2020 EVD outbreak in eastern DRC…* PLOS Glob Public Health 2022;2(5):e0000428.** <https://journals.plos.org/globalpublichealth/article?id=10.1371/journal.pgph.0000428> | **New.** Uganda's Kivu-era importations: **two importation events** (June 2019, August 2019); **point-of-entry screening detected one of the two** — it "did not identify the symptomatic family crossing the border" in June but did identify the symptomatic girl in August; and **no sustained in-country transmission followed either**, attributed to long-term preparedness investment. Two uses: (a) a *realized* ~50% PoE detection rate, independently confirming S3's basis for weighting PoE least in the detection composite; (b) 0 of 2 introductions producing sustained transmission in a prepared neighbour, corroborating the low `q` anchored on this outbreak's own Uganda record rather than on 2014 |
| **S18** | **Dudas G et al. *Virus genomes reveal factors that spread and sustained the Ebola epidemic.* Nature 2017;544(7650):309–315.** <https://www.nature.com/articles/nature22040> / <https://pubmed.ncbi.nlm.nih.gov/28405027/> | **New.** 1,610 EBOV genomes (>5% of known cases). Viral movement follows "a classic 'gravity' model, with intense dispersal between larger and closer populations"; border closures produced only "attenuation of international dispersal" *after* cross-border transmission had already occurred; and, decisively for this model's structure, the surrounding countries "were **susceptible to substantial outbreaks but at lower risk of introductions**". That is precisely the asymmetry the model encodes: a small importation hazard multiplied by a **not**-small conditional onward-transmission probability |
| **S19** | **Tuite AR, Watts AG, Khan K, Bogoch II. *Ebola virus outbreak in North Kivu and Ituri provinces, DRC, and the potential for further transmission through commercial air travel.* J Travel Med 2019;26(7):taz063.** <https://academic.oup.com/jtm/article-abstract/26/7/taz063/5550274> | **New.** IATA itinerary data, Jul–Oct 2018: from Beni/Bunia/Goma, **72.4% of passengers' final destinations were within the DRC**; adding Kigali, the **most frequent destinations were Nairobi, Kinshasa and Entebbe**; "eight of the 10 destinations with greatest passenger volumes are to countries with IDVI scores less than 0.4". Empirical anchor for the `A_i` ordering (Kenya highest; Republic of the Congo and Rwanda next) and for keeping the air term a small minority (~11%) of total weight |
| **S20** | **Brockmann D, Helbing D. *The hidden geometry of complex, network-driven contagion phenomena.* Science 2013;342(6164):1337–1342.** <https://www.science.org/doi/abs/10.1126/science.1245200> | **New.** *Effective distance* — replacing geographic distance by a mobility-derived distance turns complex spread patterns into simple wave propagation and predicts arrival times, "even if epidemiological parameters are unknown". Methodological justification for defining `C_i` on corridor **flow volume discounted by travel distance to the active zone** rather than on adjacency or border length |

**Deliberately not used.** Search again surfaced 2026-dated current-outbreak risk products — the Fanelli
medRxiv country rankings (S13, used for structure only), a companion medRxiv preprint on BDBV importation
risk to Europe, and news coverage of neighbouring states' border measures. **None of their outbreak
figures, importation probabilities, country rankings or risk levels were used as inputs.** Data
discipline reserves outbreak and risk figures to in-repo files, and adopting another forecaster's
probabilities would not be an independent estimate. Two consequences, stated plainly:

- **WHO's overall regional risk level is not quoted.** It is a risk figure, and no WHO assessment exists
  in the repository, so this driver is carried **structurally** — via the three-regime mixture (§4.5) and
  the air term — rather than as a cited level. This is a deliberate, and imperfect, discipline call, and
  it is the one place where the task's list of drivers is answered by construction rather than by
  evidence.
- Repeated independent references to **Ituri Province** in 2026 literature *titles* are treated as
  **corroboration** of the geographic structural prior in §4.1 — not as an input. The prior would be
  unchanged if they did not exist.

---

## 2. Frame

**Source (affected) countries:** `DRC;Uganda`. Both are *sources* of spillover and **never appear as
`neighbour_country`**.

*The Uganda call.* Uganda is now **58 days** past its last confirmed case with zero contacts under
follow-up — well past the 42-day EVD threshold. Dropping it would move Uganda **into** the neighbour set
as, by a wide margin, its highest-risk member. I keep Uganda as a source, for the same three reasons as
last week, now slightly sharper:

1. **No end-of-outbreak declaration exists in the repository.** The 42-day clock is a *precondition* for
   a declaration, not the declaration itself. Inferring one would be exactly the kind of
   remembered/invented fact the data discipline forbids.
2. **The in-repo Uganda observation window ends 2026-07-28.** Only **37** case-free days are verifiable
   from the repository; the further 21 days to `forecast_date` are simply unobserved, and the file has
   not moved in three weeks. A 42-day clock cannot be closed on 37 observed days.
3. The task's specified neighbour set corresponds to DRC + Uganda as sources, and nothing in-repo
   contradicts it.

Uganda's *forward* source pressure is nonetheless set to **zero** in the model (§4.1): 58 days case-free,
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
2018–20 (S6), with Kenya substituted in place of Uganda.

**Horizons.** Weekly reporting week-endings are **Sundays**, verified against the newest in-repo dates:
2026-08-02 and 2026-08-09 are both present in `DRC_numerical_data_daily.csv` and both Sundays; Uganda's
last case date 2026-06-21 is also a Sunday. The four Sunday week-endings on/after `forecast_date`
2026-08-18 (derived independently in the self-check script):

| horizon | horizon_date | weekday | days_from_anchor | window length |
|---|---|---|---|---|
| +1 | 2026-08-23 | Sunday | 8 | 8 days |
| +2 | 2026-08-30 | Sunday | 15 | 7 days |
| +3 | 2026-09-06 | Sunday | 22 | 7 days |
| +4 | 2026-09-13 | Sunday | 29 | 7 days |

The anchor is a **Saturday**, so the +1 window is 8 days; the model scales that week's source pressure by
8/7. Probabilities are **cumulative** — the chance the event has been observed by the end of the week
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

> **4,957 source confirmed cases** (DRC incident confirmed 2026-05-14 → 2026-08-15 = 4,945 − 8 = 4,937,
> plus Uganda's 20)

and have produced **zero** confirmed BDBV cases. Treating detected appearances as Poisson in source
cases, the Jeffreys Gamma(0.5, 4957) posterior on the pooled rate is

| quantity | value (per source confirmed case) | prior run (n = 4,221) |
|---|---|---|
| posterior mean | **1.009 × 10⁻⁴** | 1.185 × 10⁻⁴ |
| 95th percentile | 3.875 × 10⁻⁴ | 4.550 × 10⁻⁴ |
| rule of three, 3/n (S4) | 6.052 × 10⁻⁴ | 7.107 × 10⁻⁴ |

A further 736 source cases with still no neighbour detection pulls the posterior mean down ~15%. This is
the mechanical counterweight to the source-pressure increase in §4.1, and it is why the headline moves
only slightly despite a 13% larger epidemic projection.

### 3.2 Route (i) — Uganda-corridor extrapolation

| phase | window | DRC new confirmed (in-repo) | Uganda importations (in-repo) | detected rate per source case |
|---|---|---|---|---|
| 1 — pre/early border hardening | 2026-05-14 → 06-21 | 1,040 | 15 | **0.0144** |
| 2 — hardened borders, PoE screening | 2026-06-21 → **07-28** | **2,394** | **0** | Jeffreys mean **2.089 × 10⁻⁴** (95th pct 8.02 × 10⁻⁴) |

Phase 2 is deliberately **not** extended to the anchor: the repository carries no Uganda observation
after 2026-07-28, so route (i) gains no new *Uganda* information this week. Its denominator moves only
because V1's interpolation now evaluates the 2026-07-28 endpoint properly (2,312 → 2,394; 07-28 has no
row and lies between 07-27 = 3,360 and 07-30 = 3,605). Phase 1's rate applied to phase 2 would have
predicted **35** importations into Uganda; **0** occurred.

Converting to an event rate with the reference eventual-detection probability `d_eff(Uganda) = 0.782`
gives `kappa_Uganda = 2.670 × 10⁻⁴` importation events per source case per unit corridor weight (Uganda's
weight = 1.0 by construction). Applying the §4.2 allocation weights and each neighbour's own eventual
detection (Σᵢ wᵢ·d_effᵢ = 0.5393) extrapolates to a pooled neighbour detected rate of
**1.440 × 10⁻⁴** per source case.

### 3.3 Blend

The two routes remain **independent**. They now differ by 43% (1.009 vs 1.440 × 10⁻⁴) — a wider gap than
last week's 12%, and in the expected direction: route (ii) keeps falling as the DRC denominator grows,
while route (i) is frozen at the 2026-07-28 Uganda endpoint. Blended 50/50:

> **pooled detected-appearance rate = 1.224 × 10⁻⁴ per source confirmed case**
> → `kappa = 2.270 × 10⁻⁴` importation **events** per source case per unit allocation weight

### 3.4 Four independent readings of the same quantity

| reading | rate per reported source case | ratio to blended | control context |
|---|---|---|---|
| **This outbreak, pooled zero-count** (§3.1) | 1.009 × 10⁻⁴ | 0.8× | hardened, active response |
| **This outbreak, Uganda corridor phase 2** (§3.2) | 1.440 × 10⁻⁴ | 1.2× | hardened, active response |
| **2018–20 Kivu, zero-count on these same nine** (S12) | 1.441 × 10⁻⁴ | 1.2× | active response |
| **2014–16 West Africa, realized importations** (S16) | **3.019 × 10⁻⁴** | **2.5×** | essentially uncontrolled |
| this outbreak, Uganda corridor **phase 1** (§3.2) | 1.44 × 10⁻² | 118× | pre-hardening, adjacent corridor |

The 2014–16 reading prices the *uncontrolled* regime from realized events rather than from assertion:
three detected regional importations — **Nigeria 2014-07-20** (by air), **Senegal 2014-08-29** and
**Mali 2014-10-23** (by land) — had occurred by 2014-10-23, against the **9,936** cases WHO had reported
in Guinea, Liberia and Sierra Leone as of 2014-10-19 (S16). Both sides use reported-case denominators,
so 2014's under-ascertainment does not break the comparison. The blended central rate is **0.41×** the
fully-uncontrolled 2014 rate — a plausible place for a hardened-border regime to sit.

S14 supports the level from a different direction (an international border multiplies between-location
EVD transmission probability by β₃ ≈ 0.17, a ~six-fold reduction), and S18 supports it from a third: the
genomic reconstruction of the same epidemic found the surrounding countries were at **lower risk of
introductions** than their internal susceptibility would suggest. Cross-border spread of this pathogen is
empirically, strongly suppressed relative to within-country spread — which is what a pooled rate of
~10⁻⁴ per source case expresses.

---

## 4. Model

Script: `forecasts/spread/2026-08-18_spillover_model.py` (pure standard library, re-runnable, prints its
full derivation). Poisson importation hazard (per source case) → negative-binomial branching process for
onward transmission → detection/recognition lags → undetected-pipeline term → three-regime control
mixture.

### 4.1 Source pressure `N_w` — and where transmission is

Uganda's forward contribution is **zero** (58 days case-free, 0 contacts, 0 admissions). Two log-linear
fits to the last five weekly increments, damped (damp 0.93, growth cap 1.45):

| treatment | fitted weekly growth | projection +1…+4 | 4-week total |
|---|---|---|---|
| raw (takes the 07-22 jump at face value) | 1.035 | 667 / 687 / 706 / 725 | 2,785 |
| backlog-adjusted (§1.1) | 1.032 | 634 / 651 / 668 / 684 | 2,637 |
| **blended, 0.65 adjusted / 0.35 raw** | — | **645 / 664 / 681 / 698** | **2,688** |
| **after 8/7 scaling of the +1 window** | — | **738 / 664 / 681 / 698** | **2,781** |

`W_ADJ` moves 0.70 → 0.65. The justification is not that either reading won: it is that the 2026-07-22
backlog week has reached the edge of the five-week fit window, so the two readings have converged
(2,785 vs 2,637, a 5% spread against last week's 30%) and the weight is nearly immaterial. Against the
prior run's 2,504, the 4-week source total rises **+11%**.

Note the projection is *conservative* relative to the last observed step: the fit puts weekly growth at
~+3.3%, while 579 → 658 is +13.6%. The damped log-linear fit deliberately does not chase one step. §9
lists sustained +13%/week as an upside scenario, and
`scripts/spread_forecast_evidence_2026-08-18.py` §5 prices it (ANY `imported_case` +4: 0.394 → 0.428).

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

Unchanged numerically from 08-04, but two of the three terms gain evidential support this week.

- `C_i` — land-corridor connectivity to the presumed active zone, Uganda corridor = 1.0 (*structural
  prior*, anchored on S7–S11). S20 supplies the methodological warrant for its **form**: effective
  distance — mobility flow discounted by travel distance — rather than adjacency or shared border length,
  is what predicts contagion arrival. That is exactly how `C_i` is constructed (e.g. Rwanda carries the
  region's largest flow but is discounted ~250–500 road-km from the presumed focus).
- `S_i = (100 − C11_i)/(100 − C11_Uganda)` — residual porosity from WHO e-SPAR 2024 C11 (S5).
- `A_i` — air-mediated component (*structural prior*, motivated by S13), summing to ~11% of total weight
  so land routes stay dominant. S19 now supplies the empirical ordering: from Beni/Bunia/Goma/Kigali the
  most frequent destinations were **Nairobi, Kinshasa and Entebbe**, which is why Kenya carries the
  largest `A_i` (0.030) and the Republic of the Congo the second (0.025, Brazzaville facing Kinshasa);
  and the finding that **72.4% of DRC-airport passengers stay inside the DRC** is why the air term is a
  small minority of total weight rather than a co-equal channel.

Only *relative* weights matter, because `kappa` is calibrated (§3.3) to reproduce the pooled hazard.

### 4.3 Detection `d_i` and recognition `sv_i`

```
d_i = 0.75 · ( score_i / score_Uganda )^2.5 · E_i ,   clipped to [0.15, 0.80]
score = 0.25·C11(PoE) + 0.45·C6(surveillance) + 0.30·C5(laboratory)
```

PoE gets the *smallest* weight for two now-independent reasons: S3 shows syndromic screening misses
roughly half of infected travellers for a long-incubation pathogen, and S17 records that in the two
*realized* Kivu-era importations into Uganda, PoE screening caught **one of two** — the June 2019 event
crossed undetected and was found at a hospital. Most real detections come from health-facility
surveillance plus laboratory confirmation, which is what the 0.45/0.30 weights encode. `E_i` is a
documented EVD-specific readiness multiplier tempering the self-reports, from S6 and S7 (Rwanda 1.05,
Kenya 1.00, Burundi 0.95, Zambia 0.90, South Sudan 0.85, Republic of the Congo 0.75, Tanzania 0.72,
CAR 0.70, Angola 0.65).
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
introductions into Nigeria, Senegal and Mali (Mali had two), **two produced onward generations** —
Nigeria's 19 secondary cases and the Bamako cluster — implying ~50% versus this model's `q` of 0.19–0.35.
Against that, S17 (new this week) records **0 of 2** Kivu-era importations into Uganda producing
sustained transmission. The 2014 receiving countries had no EVD experience, no alert and no preparedness
programme; today's neighbours have had eight years of targeted EVD preparedness (S6) and are on alert
during an active regional outbreak, which is the situation S17 describes. The model therefore stays
anchored on the current outbreak's own realized record, with the 2014 bracket represented by the erosion
regimes rather than by raising `q`. S18's "susceptible to substantial outbreaks but at lower risk of
introductions" is the reason `q` is nonetheless kept well clear of zero: the low number in this model is
the *importation* hazard, not the conditional consequence. This remains a genuine upside risk on
`local_transmission`, listed in §9.

### 4.5 Three-regime control mixture

A single point rate cannot represent leakage *stepping up* during the window (control fatigue, a
displacement event, the epidemic reaching a new border area). Probabilities are computed **within** each
regime and then mixed:

| regime | weight | rate multiplier | implied pooled rate | vs 2014 uncontrolled rate (S16) |
|---|---|---|---|---|
| controls hold | 0.83 | ×1 | 1.22 × 10⁻⁴ | 0.41× |
| partial erosion / new front | **0.15** | ×4 | 4.90 × 10⁻⁴ | 1.62× |
| control collapse / major new corridor | 0.02 | ×8 | 9.80 × 10⁻⁴ | 3.24× |

Implied mean multiplier **1.59** (was 1.56), placing the central pooled rate at 1.95 × 10⁻⁴ per source
case — 0.64× the fully-uncontrolled 2014 rate and 0.32× the rule-of-three upper bound, i.e. above a
constant-rate point estimate but comfortably inside the zero-observation posterior. The **erosion weight
rises 0.14 → 0.15**: incidence resuming growth after a three-week plateau is exactly the signal a control
mixture exists to price, since a re-expanding epidemic reaches new territory and stretches the response —
and the corroborating indicator the 08-11 run relied on (`suspected_cases_under_investigation`) has
stopped reporting, so that argument can no longer be refreshed either way. The collapse weight and its
×8 multiplier are **held**: a thirteenth week has passed with zero detected neighbour cases, which argues
against the tail, and ×8 already implies 3.2× a fully-uncontrolled 2014 epidemic. Mixing after computing
each regime's probability, rather than evaluating one Poisson at an inflated mean rate, correctly avoids
overstating P(≥1 event) through the concavity of `1 − e^(−Λ)`.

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
both non-decreasing in *k*. Weeks earlier than −2 contribute nothing because `g` is capped at Δ = 3.

**V3 this week:** the pipeline now consumes **realized** counts rather than the pro-rated weekly figures
used for forward projection — 564 actual confirmed cases over the six days 2026-08-09 → 08-15, and 579
for the full week ending 08-09. These importations either happened or did not; pro-rating a six-day
observation up to seven days would invent 94 source cases that were never reported. Pipeline events
contribute **0.236 of the 1.040** expected controls-hold importation events in the window (23%).

A mild internal conservatism is worth naming: route (ii)'s denominator (§3.1) includes the most recent
source cases, whose importations could not yet have surfaced, which biases the calibrated rate slightly
*down*. The pipeline term is the correct forward-side counterpart, so the two partly cancel.

Post-processing: round to 2 dp, apply a **0.01 rare-event floor** (these are rare events, not impossible
ones), then re-impose monotonicity and `local ≤ imported`.

### 4.7 Resulting parameters and expected importation events

| neighbour | C | S (SPAR C11) | A | w | d | R | q | sv | d_eff | forecast events | pipeline events | **total** |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| South Sudan | 0.200 | 2.21 (27) | 0.010 | **0.452** | 0.33 | 0.64 | 0.24 | 0.68 | 0.41 | 0.286 | 0.085 | **0.371** |
| Burundi | 0.070 | 2.42 (20) | 0.010 | 0.180 | 0.26 | 0.68 | 0.25 | 0.57 | 0.34 | 0.113 | 0.036 | 0.150 |
| Rwanda | 0.150 | 1.00 (67) | 0.022 | 0.172 | 0.54 | 0.51 | 0.21 | 0.63 | 0.58 | 0.109 | 0.026 | 0.134 |
| Central African Republic | 0.060 | 2.42 (20) | 0.006 | 0.151 | 0.15 | 1.78 | 0.35 | 0.35 | 0.23 | 0.096 | 0.034 | 0.130 |
| Republic of the Congo | 0.040 | 2.03 (33) | 0.025 | 0.106 | 0.25 | 1.38 | 0.32 | 0.45 | 0.33 | 0.067 | 0.022 | 0.089 |
| Kenya | 0.035 | 1.21 (60) | 0.030 | 0.072 | 0.58 | 0.39 | 0.19 | 0.80 | 0.63 | 0.046 | 0.010 | 0.056 |
| Tanzania | 0.040 | 1.00 (67) | 0.012 | 0.052 | 0.45 | 0.69 | 0.25 | 0.58 | 0.51 | 0.033 | 0.009 | 0.041 |
| Angola | 0.020 | 1.61 (47) | 0.018 | 0.050 | 0.48 | 0.99 | 0.29 | 0.78 | 0.57 | 0.032 | 0.008 | 0.040 |
| Zambia | 0.025 | 1.00 (67) | 0.012 | 0.037 | 0.49 | 0.57 | 0.23 | 0.72 | 0.55 | 0.023 | 0.006 | 0.029 |
| **total** | | | | **1.273** | | | | | | **0.804** | **0.236** | **1.040** |

Under the mixture the expected total is 1.040 × 1.59 ≈ **1.65 importation events** into the nine
neighbours over the window, of which ~0.5 would be expected to surface as a confirmed case inside it.

---

## 5. Per-neighbour assessment and probabilities

Cumulative `imported_case` / `local_transmission`, +1 → +4 (as emitted):

| neighbour | imp +1 | +2 | +3 | **+4** | loc +1 | +2 | +3 | **+4** |
|---|---|---|---|---|---|---|---|---|
| **South Sudan** | 0.04 | 0.08 | 0.12 | **0.16** | 0.01 | 0.02 | 0.03 | **0.04** |
| **Rwanda** | 0.02 | 0.05 | 0.07 | **0.09** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Burundi** | 0.01 | 0.03 | 0.04 | **0.06** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Kenya** | 0.01 | 0.02 | 0.03 | **0.04** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Republic of the Congo** | 0.01 | 0.02 | 0.02 | **0.03** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Central African Republic** | 0.01 | 0.02 | 0.02 | **0.03** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Angola** | 0.01 | 0.01 | 0.02 | **0.03** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Tanzania** | 0.01 | 0.01 | 0.02 | **0.03** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Zambia** | 0.01 | 0.01 | 0.01 | **0.02** | 0.01 | 0.01 | 0.01 | **0.01** |
| **ANY_NEIGHBOUR** | 0.11 | 0.22 | 0.31 | **0.39** | 0.02 | 0.04 | 0.07 | **0.10** |

Because these are rare events, eight of the nine `local_transmission` values collapse onto the 0.01 floor
at 2 dp. The unrounded model ordering (printed by the script) is documented so the ranking is not lost:

| unrounded, +4 | imported_case | local_transmission |
|---|---|---|
| South Sudan | 0.1552 | 0.0416 |
| Rwanda | 0.0899 | 0.0126 |
| Burundi | 0.0557 | 0.0149 |
| Kenya | 0.0424 | 0.0058 |
| Republic of the Congo | 0.0326 | 0.0092 |
| Central African Republic | 0.0316 | 0.0114 |
| Angola | 0.0267 | 0.0062 |
| Tanzania | 0.0250 | 0.0042 |
| Zambia | 0.0195 | 0.0034 |

Note that the `local_transmission` ordering is **not** the `imported_case` ordering: Burundi and CAR
outrank Rwanda and Kenya on the conditional event despite lower importation probabilities, because their
control indices are weaker. That inversion is the S18 asymmetry made explicit.

*Magnitude check against S15.* In the uncontrolled 2014 epidemic, GLEAM put most African countries
outside the affected region below **5%** short-term importation probability. Seven of the nine here sit
at or below 5% at +4; the two above (South Sudan 0.16, Rwanda 0.09) are direct land neighbours of the
active zone, the analogue of the countries GLEAM did *not* place in that bracket.

**South Sudan — highest, 0.16 by +4 (was 0.15).** The only neighbour combining direct adjacency to the
presumed active zone (Ituri's Aru territory abuts Morobo/Yei; Haut-Uele abuts Ezo/Yambio) with weak
countervailing controls: SPAR C11 = 27, the second-lowest PoE score in the set, conflict-affected
borders, and long-standing Congolese refugee, trade and healthcare movement (all four of S10's drivers
apply). Its allocation weight (0.452) is 2.5× the next country's. Traffic is an order of magnitude below
the Uganda corridor (S8 ratio 0.145, and DRC-side roads are worse), which is why `C` is 0.20 rather than
1.0, but porosity multiplies 2.21× of that back. Detection is the binding constraint on the *observable*
event: 0.371 expected events translate into only 0.16 because `d` = 0.33. It is also the only neighbour
whose `local_transmission` clears the floor at 2 dp (0.04) — driven by hazard volume rather than by weak
control, since SPAR gives it a mid-range control index.

**Rwanda — 0.09 by +4 (unchanged).** By raw volume the region's largest cross-border flow
(20,000–50,000 crossings/day at Goma–Gisenyi, S9); on flow alone Rwanda would rank first. Three things
pull it down, and S20 explains why the first of them is decisive rather than a fudge: under an effective-
distance view what matters is flow *to the source of infection*, and the Goma crossings sit ~250–500
road-km from the presumed Ituri/North Kivu focus. Second, Rwanda's control posture is among the strongest
of the nine (SPAR C11 = 67, readiness multiplier 1.05 from its documented cross-border MoUs and
surveillance meetings, S6). Third, Rwanda recorded **zero** importations across the entire 2018–20 Kivu
outbreak (S12) despite Goma itself reporting cases. Its high detection (`d` = 0.54) means an importation
would very likely be *caught*, so its `imported_case` sits high relative to its hazard while
`local_transmission` stays at the floor (R = 0.51).

**Burundi — 0.06 by +4 (was 0.05).** WHO Priority One in 2018–20 (S6) and the **weakest PoE score in the
set** (SPAR C11 = 20), giving it the second-highest allocation weight (0.180) — marginally above
Rwanda's. It nonetheless ranks *third* on `imported_case` because its detection (0.26) is less than half
Rwanda's: the same evidence that raises Burundi's true importation risk lowers its probability of being
*seen*. The Uvira–Gatumba crossing carries dense daily trade traffic and Bujumbura sits ~20 km from the
DRC border, but South Kivu is well away from the presumed active zone. Burundi's unrounded
`local_transmission` (0.0149) is the **second highest** of the nine, above Rwanda's despite a lower
`imported_case`.

**Kenya — 0.04 by +4 (unchanged).** No DRC land border. Its land route is Uganda-mediated and that route
is dormant (Uganda 58 days case-free, **0 contacts under follow-up**, in-repo); what remains is largely
the Nairobi air hub, and S19 confirms Nairobi as the single most frequent destination from the
Beni/Bunia/Goma/Kigali airport set — which is why Kenya carries the largest `A_i` (0.030). It also has
the highest detection (0.58) and the strongest control (R = 0.39) of the nine, so it is the clearest case
where the probability of *detecting* an importation far exceeds the probability of a chain — its
unrounded local/imported ratio (**0.137**) is the lowest in the set.

**Republic of the Congo — 0.03 / Central African Republic — 0.03 by +4.** SPAR C11 of 33 and 20 and the
S6 finding that both received "negligible" preparedness funding make them the leakiest of the low-volume
neighbours, and both have the weakest control of the nine (R = 1.38 and 1.78 → q = 0.32 and 0.35). CAR's
Bas-Uele / Haut-Uele / Nord-Ubangi borders are among the least surveilled in the region; the Republic of
the Congo's exposure is dominated by Kinshasa–Brazzaville, one of the world's busiest river crossings —
and S19's finding that 72.4% of air passengers from the eastern DRC airports end their journey **inside
the DRC, primarily in Kinshasa**, is the mechanism by which that exposure would switch on. It still
requires the epidemic to reach Kinshasa first, a tail scenario over four weeks, which is what `A_i` and
the mixture represent. CAR carries the **highest** local-to-imported ratio of the nine (0.36 unrounded,
vs 0.27 for South Sudan and 0.137 for Kenya): an importation into CAR is the one most likely to be found
late, as a cluster rather than as an index case.

**Angola — 0.03 / Tanzania — 0.03 / Zambia — 0.02 by +4.** Tanzania's DRC border is Lake Tanganyika
(Kalemie–Kigoma boat traffic), remote from the active zone; it also borders Uganda. S7 is why its
detection (0.45) sits below its self-reported capacity: 12 of 20 Kigoma PoEs are unofficial and PoE
detection capacity there is documented as low. Kasumbalesa (Zambia) is a very high-volume trucking
corridor (500–700 trucks/day, S11) and Angola's Kasai/Kwango borders are porous (SPAR C11 = 47), but both
are >1,000 km from the presumed active zone with no in-repo evidence of transmission in Haut-Katanga,
Tanganyika, Kasai or Kwango. These three are the values most sensitive to the geographic prior being
wrong, and are held above zero mainly by the air term. Tanzania crosses from 0.02 to 0.03 this week
purely on the larger source projection; the ordering within this trio is inside rounding noise
(unrounded 0.0267 / 0.0250 / 0.0195).

---

## 6. `ANY_NEIGHBOUR`

Computed as specified: `ANY = 1 − Πᵢ(1 − pᵢ)` over the nine neighbours, evaluated on the **unrounded**
mixture probabilities under an explicit **approximate-independence** assumption, then clamped into
`[maxᵢ pᵢ, Σᵢ pᵢ]` of the published 2-dp values so the aggregate stays coherent with the emitted
per-neighbour rows.

| event | horizon | maxᵢ pᵢ | **published ANY** | Σᵢ pᵢ | independence (unrounded) | regime-consistent |
|---|---|---|---|---|---|---|
| imported_case | +1 | 0.04 | **0.11** | 0.13 | 0.113 | 0.109 |
| imported_case | +2 | 0.08 | **0.22** | 0.25 | 0.220 | 0.208 |
| imported_case | +3 | 0.12 | **0.31** | 0.35 | 0.312 | 0.288 |
| imported_case | +4 | 0.16 | **0.39** | 0.49 | 0.394 | 0.359 |
| local_transmission | +1 | 0.01 | **0.02** | 0.09 | 0.016 | 0.016 |
| local_transmission | +2 | 0.02 | **0.04** | 0.10 | 0.042 | 0.041 |
| local_transmission | +3 | 0.03 | **0.07** | 0.11 | 0.073 | 0.071 |
| local_transmission | +4 | 0.04 | **0.10** | 0.12 | 0.105 | 0.101 |

Independence is an approximation and biases the aggregate **upward**, because all nine hazards share the
same source term `N_w` *and* the same control regime. The last column is the regime-correlated
counterpart — aggregating within each control regime and then mixing. At +4 it is **0.36** rather than
0.39 for `imported_case`; a reader who prefers the correlated treatment should shade the aggregate down
by ~0.03 at +3/+4. The independence figure is published as specified; the correlated figure is printed by
the model script.

---

## 7. Leading indicators to watch

1. **DRC weekly confirmed incidence** in `data/processed/DRC_numerical_data_daily.csv`. Every probability
   is close to linear in the projected 4-week case total (sensitivity §5 of the evidence script:
   ±25% on source pressure moves ANY `imported_case` +4 across 0.32–0.46). The backlog-adjusted series
   has gone 540 → 540 → 579 → 658. **A third rising week would confirm the re-acceleration** and justify
   dropping the damping; a fall back to ~540 would restore the 08-11 reading.
2. **The 2026-08-16 and 2026-08-23 Sunday values.** The +1 window (08-15 → 08-23) is the first place the
   re-acceleration can be confirmed or falsified against this forecast.
3. **`national_suspected_cases_under_investigation`** — 14,673 (2026-08-05) and **not reported since**.
   Its return is the cleanest independent read on whether geographic reach is still widening; its
   continued absence is itself a reason to keep the erosion weight where it is rather than cut it.
4. **`national_suspected_cases_in_isolation`** — 570 (2026-08-11), also not reported since. A resumed
   rise alongside rising confirmed incidence would mean the response is falling behind.
5. **Data integrity of the INSP feed.** Four of the last eleven daily rows carry extraction faults
   (08-06 corrupt; 08-12/13/14 deaths and recovered transposed), and 08-05 carries a single field. If
   failures reach the confirmed-case column,
   the anchor ages and the pipeline term (§4.6) carries more of the near-term probability than it should.
6. **Uganda's status.** 58 days past its last case with 0 contacts under follow-up, and the in-repo file
   has not moved in three weeks. A **formal end-of-outbreak declaration** would remove one source country
   and move Uganda into the neighbour set as its highest-risk member (§9). A **new Uganda case** would do
   the opposite and would invalidate the §3.2 phase-2 calibration outright.
7. **First appearance of a province breakdown** in the INSP sitreps. The geographic prior in §4.1 is the
   largest single lever on the ranking; provincial data would replace it with evidence.
8. **Any confirmed case in a neighbour.** The first detected importation anywhere sets
   `ANY_NEIGHBOUR imported_case` to 1.0 and moves the whole question to `local_transmission`.
9. **Border-measure changes on the Rwanda and South Sudan corridors.** Per S10 a closure *displaces* flow
   to less-monitored routes, and per S18 border closures in 2014–16 attenuated international dispersal
   only after cross-border transmission had already occurred — so hardening can raise the undetected
   share while lowering the detected count. It cuts both ways for `imported_case`.

---

## 8. Material revisions vs the 2026-08-11 prior

`ANY_NEIGHBOUR imported_case` at +4 went **0.38 → 0.39**; South Sudan **0.15 → 0.16**; Burundi
**0.05 → 0.06**; Tanzania **0.02 → 0.03**; `local_transmission` is unchanged at every neighbour and
horizon. The small net move hides two large, opposing revisions (V2 up, V5 down).

| # | Revision | Effect |
|---|---|---|
| **V1** | **Week-ending interpolation (§1.1).** The prior model's lookup walked backwards to the last observed value when a Sunday week-ending had no row, mis-attributing an increment to the wrong week (2026-06-28: 1,274 used instead of 1,303.5). Week-endings are now linearly interpolated between bracketing observations; the monotonicity filter still drops the corrupt 08-06 row. | Small; corrects one week of the fit and the route-(i) phase-2 denominator (2,312 → 2,394) |
| **V2** | **The decline did not happen — source pressure +11% (§4.1).** With 2026-08-09 published (4,381), the week the prior run read as ~475 was really 579, and the anchor week is running at ~94/day (658 pro-rated). Backlog-adjusted: 540 → 540 → 579 → 658. The prior run's own +1 projection (654 over 8 days) was beaten by 736 in seven. 4-week source total 2,504 → 2,781. `W_ADJ` 0.70 → 0.65 — not because a reading won, but because the 07-22 backlog week has aged to the edge of the fit window and the two readings have converged (5% apart). | **Largest upward driver, ~+11% on every hazard** |
| **V3** | **Pipeline uses realized, not pro-rated, counts (§4.6).** The two pre-anchor weeks enter at 564 (six observed days) and 579, rather than at the pro-rated weekly figure. Pro-rating would invent 94 source cases that were never reported. | ~−2% at +1/+2; a correctness fix, not a judgment call |
| **V4** | **Erosion regime weight 0.14 → 0.15 (§4.5).** Incidence resuming growth after a three-week plateau is the signal a control mixture prices; the indicator the prior run used to justify holding it (`suspected_cases_under_investigation`) has stopped reporting. Collapse held at 0.02 / ×8. Mean multiplier 1.56 → 1.59. | ~+2% |
| **V5** | **Calibration refreshed (§3.1).** 736 more source cases with still zero neighbour detections: pooled zero-observation mean 1.185 → 1.009 × 10⁻⁴. Blended pooled rate 1.338 → 1.224 × 10⁻⁴. The routes now differ by 43% rather than 12%, because route (i) is frozen at the stale Uganda endpoint. | **Largest downward driver, ~−9%** |

Four things did **not** change: the neighbour set (§2), the geographic structural prior (§4.1), the
`C_i` / `A_i` / SPAR-derived parameters, and the `R`/`q` anchor. S17–S20 arrived as *corroboration* of
existing parameter choices (S17 → the PoE weight and the `q` anchor; S18 → the imported/local asymmetry;
S19 → the `A_i` ordering; S20 → the functional form of `C_i`), not as grounds to move them. Adjusting a
parameter because a new source agrees with it would be double-counting.

---

## 9. Key uncertainties

- **Is the re-acceleration real?** The whole upward revision rests on the week ending 2026-08-09 (579)
  and six days of the anchor week (~94/day). One day inside that window, **2026-08-09 alone, added 172**
  against a 60–120/day background — if that is a reporting catch-up after the 08-06/08-07 feed failures
  rather than incidence, the true recent level is nearer 85/day and the source projection is ~10% too
  high. The Sunday-aligned reading used here is the conservative one (658/week, versus 736 for the
  trailing seven days that include the 172).
- **The projection may be too conservative in the other direction.** The damped log-linear fit puts
  weekly growth at +3.3% while the last observed step is +13.6%. Sustained +13%/week gives a 4-week total
  of ~3,114 and ANY `imported_case` +4 of **0.43** rather than 0.39 (evidence script §5).
- **The Uganda framing call (§2)** remains the largest structural uncertainty. Uganda is 58 days past its
  last case with zero contacts under follow-up, but only **37** case-free days are verifiable in-repo. If
  it is in fact no longer affected, the correct neighbour set is **ten** countries and Uganda would be
  its highest-risk member by a wide margin — busiest corridor into the active zone (S8: 190,032 movements
  at 15 FMPs) and 15 realized importations already. Nothing in this CSV covers that scenario.
- **Route (i) is now stale as well as biased low.** Its phase-2 window has not moved since 2026-07-28
  because the Uganda file has not moved, so half the calibration blend is frozen three weeks in the past
  while route (ii) keeps updating. The 43% gap between the routes (§3.3) is mostly this. If the Uganda
  dashboard resumes and still shows zero importations, route (i) will fall and the blend with it.
- **Location of active transmission (structural prior, §4.1)** — the dominant modelling uncertainty.
  In-repo data are national only. The Ituri / North Kivu assumption drives South Sudan's rank; a westward
  or southward shift would re-order the table and raise CAR / Republic of the Congo / Zambia / Angola.
- **The zero-neighbour-case state is framing-derived, not an in-repo datum (§1.1).** The repository
  tracks only DRC and Uganda. If any neighbour has in fact already detected a case, its `imported_case`
  values are a floor and the §3.1 calibration is too low. This remains the single assumption most worth
  verifying against a WHO situation report before the forecast is used.
- **`local_transmission` may be too low.** The 2014 precedent implies ~50% of introductions produced
  onward generations (§4.4) versus this model's 19–35%; S17's 0-of-2 in a prepared Uganda implies less.
  The model anchors on the current outbreak's own record. If a neighbour with weak control (CAR,
  Republic of the Congo) is the one that receives an importation, the 2014 figure is the better guide and
  these values are roughly half what they should be. S18's finding that neighbouring countries were
  "susceptible to substantial outbreaks but at lower risk of introductions" is a direct warning that the
  small number here belongs to the importation step, not to the consequence.
- **Rounding destroys the `local_transmission` ranking.** Eight of nine values sit on the 0.01 floor at
  2 dp. The unrounded table in §5 is the usable ordering, and it is *not* the `imported_case` ordering —
  Burundi and CAR outrank Rwanda and Kenya.
- **Detection asymmetry.** `imported_case` is an *observation* event, so the ranking partly measures
  surveillance capacity, not just true risk. True importation hazard into CAR (0.130 expected events) is
  essentially equal to Rwanda's (0.134, but with 3.6× the detection probability), yet CAR's published
  `imported_case` is a third of Rwanda's. **Preparedness priorities should follow the `w` and
  expected-event columns of §4.7, not the probability columns.**
- **Regime weights (0.83 / 0.15 / 0.02) are structural priors**; the multipliers (×1 / ×4 / ×8) are
  bounded by the S16 precedent but the choice within that bound remains judgment. Sensitivity: erosion
  weight 0.10 gives ANY `imported_case` +4 = 0.37, erosion 0.25 gives 0.46.
- **`C_i` and `A_i` are structural priors**, anchored on static mobility references (S7–S11, S13, S19)
  and given their functional form by S20, rather than fitted. They are the intended place to intervene as
  provincial or mobility evidence arrives.
- **SPAR scores are self-reported** and compressed (32–63 on the detection composite across this set).
  The `E_i` multipliers, the 2.5 stretch exponent and the detection/recognition floors are structural
  priors compensating for that. Where SPAR and documented field evidence conflict — Tanzania's C11 = 67
  versus S7's "low detection capacity … 12 of 20 Kigoma PoEs unofficial" — the field evidence wins via
  `E_i`.
- **Independence in `ANY_NEIGHBOUR` (§6)** biases the aggregate up by ~0.03 at +4.
- **Two of the model's input columns are corrupt in the newest sitreps** (deaths/recovered transposed on
  08-12/13/14). The confirmed-case series, which is all this model uses, is clean — but the fault rate in
  the feed is rising.
- **WHO's regional risk level is not an input (§1.2).** No WHO assessment exists in the repository and
  data discipline reserves risk figures to in-repo files, so this driver is represented structurally. If
  an authoritative WHO regional risk level is available to the reader and it is "high", the erosion
  regime weight in §4.5 is the right place to raise — §5 of the evidence script prices that move.
