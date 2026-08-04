# Cross-border spillover forecast — 2026 Bundibugyo virus (BDBV) outbreak

**forecast_date:** 2026-08-04 (run context)
**anchor_date:** 2026-08-02 (Sunday) — latest DRC national sitrep figure in `data/processed/`
**anchor value:** DRC cumulative **3,802 laboratory-confirmed cases / 1,707 confirmed deaths** (727 recovered;
707 suspected in isolation; 14,466 suspected cases under investigation) → **1,368 unresolved confirmed cases**
**source (affected) countries:** `DRC;Uganda`
**forecast targets:** the nine land-border neighbours of DRC ∪ Uganda, minus the affected countries

**outputs**
- forecast CSV: `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/spread/2026-08-04_full.csv` (80 rows)
- model script: `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/spread/2026-08-04_spillover_model.py`
- model input (country capacity): `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/spread/2026-08-04_spar_capacities.json`
- independent CSV self-check: `/home/user/Ebola-Forecast-Claude-Numbers-Full/scripts/spread_forecast_selfcheck_2026-08-04.py`

**prior:** `reasoning/2026-07-28_spread-forecast-full.md` + `forecasts/spread/2026-07-28_full.csv` +
`forecasts/spread/2026-07-28_spillover_model.py`. Read and used as a prior only. §8 documents the four
material revisions and why every probability moved **down**.

---

## 1. Evidence base

### 1.1 In-repo outbreak data — the only source of outbreak and risk figures

**DRC** — `data/processed/DRC_numerical_data_daily.csv` (74 daily rows, 2026-05-14 → 2026-08-02).
Provenance in `DRC_numerical_data_daily_metadata.json`: INSP situation reports mirrored via
`https://github.com/INRB-UMIE/BDBV2026-Data`; the anchor row traces to INSP SitRep **N°080** of
2026-08-02 (`https://insp.cd/sitrep-n080-mve-b_02-08-2026/`).

| as-of | cum. confirmed | cum. confirmed deaths | recovered | susp. in isolation | susp. under investigation |
|---|---|---|---|---|---|
| 2026-07-25 (prior anchor) | 3,200 | 1,405 | 571 | 773 | 12,010 |
| **2026-08-02 (this anchor)** | **3,802** | **1,707** | **727** | **707** | **14,466** |

Weekly *new* confirmed cases, on Sunday week-endings (computed by the model script from the in-repo series):

| week ending | 06-28 | 07-05 | 07-12 | 07-19 | 07-26 | 08-02 |
|---|---|---|---|---|---|---|
| raw new confirmed | 226 | 350 | 339 | 460 | **839** | **540** |
| backlog-adjusted | 275 | 426 | 413 | 560 | 540 | 540 |

The 2026-07-22 sitrep raised cumulative confirmed 2,536 → 2,905 in a single day (**+369** against a
~60–80/day background). The model treats the excess (369 − 70 = 299) as a reconciliation belonging to
earlier weeks and redistributes it proportionally. **After adjustment, incidence has been flat at
~540/week for three consecutive weeks** — the single most important new signal this week, and it is
corroborated without any adjustment by the raw latest week (540).

Reporting-calendar check: 2026-08-02, 07-26, 07-19, 07-12 and 07-05 are all Sundays, confirming the
Sunday week-ending convention; 2026-06-21 (Uganda's last case) is also a Sunday.

**Uganda** — `data/processed/uganda/numerical_data_uganda_cases.csv` (daily, 2026-05-15 → 2026-07-28)
and `numerical_data_uganda_numerical_values.csv` (MoH dashboard snapshot, `dashboard_as_of_date`
2026-07-28 per `numerical_data_uganda_metadata.json`):

- cumulative confirmed **20** — of which **15 imported** and **5 locally acquired**; 2 deaths; 18 recoveries
- **last confirmed case 2026-06-21** → **44 days** before `forecast_date` (49 by the +1 horizon)
- **0 active contacts under follow-up**; 821 of 831 listed contacts completed 21-day follow-up; **0 current admissions**
- 5,465 travellers screened; 2,105 inbound / 1,714 outbound travellers; 604 alerts (594 verified); 2,482 persons tested

Uganda carries **three** distinct pieces of information for this forecast, all in-repo:

1. **Realized importation precedent** — 15 detected importations of this exact virus in this exact
   outbreak. Nothing else in the evidence base is as directly relevant.
2. **Realized onward-transmission ratio** — 15 imported produced 5 locally acquired cases, a crude
   **R_eff ≈ 5/15 = 0.33** for an introduced case under a competent, activated response. This is now
   the anchor for the model's `R` parameter (§4.4) and it independently matches Toth et al.'s
   controlled value R_c ≈ 0.3 (S2).
3. **Realized effect of a hardened corridor** — 38 days and 2,312 further DRC confirmed cases with
   **zero** further importations (§3.1, phase 2).

Uganda's *forward* contribution to neighbour hazard is now effectively nil: 44 days case-free, zero
contacts under follow-up, zero admissions. Source pressure in the model is therefore DRC-driven, which
is a genuine **downward** revision for the Uganda-mediated routes (Kenya above all).

**No neighbour data exists in the repository.** Consistent with the task framing (DRC + Uganda are the
*currently affected* countries; all nine neighbours are unaffected forecast targets), the model treats
**zero confirmed BDBV cases in any of the nine neighbours** as the observed state at the anchor. This is
a framing-derived constraint rather than a positive in-repo datum — flagged as such in §7 — but it is by
far the most informative single fact available, and §3.1 uses it directly.

### 1.2 Web sources — methods, parameters and static reference only

No current-outbreak case, death or risk figure below comes from the web. All accessed 2026-08-04.

| # | Source | What was taken |
|---|---|---|
| S1 | Althaus CL. *Ebola superspreading.* Lancet Infect Dis 2015. <https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(15)70135-0/fulltext> | Negative-binomial offspring dispersion **k = 0.18** |
| S2 | Toth DJA et al. *Estimates of Outbreak Risk from New Introductions of Ebola with Immediate and Delayed Transmission Control.* Emerg Infect Dis 2015;21(8). <https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article> | Branching-process framework for P(outbreak \| one introduction); R ≈ 2.9 for an uncontrolled infected traveller, **R_c ≈ 0.3** under control |
| S3 | Gostic KM, Kucharski AJ, Lloyd-Smith JO. *Effectiveness of traveller screening for emerging pathogens.* eLife 2015;4:e05564. <https://elifesciences.org/articles/05564> | Syndromic screening misses roughly half of infected travellers for long-incubation pathogens → PoE capacity is weighted **least** in the detection composite (§4.3) |
| S4 | Hanley JA, Lippman-Hand A. *If nothing goes wrong, is everything all right?* JAMA 1983. <https://jhanley.biostat.mcgill.ca/c607/ch08/zero_numerator.pdf> · <https://en.wikipedia.org/wiki/Rule_of_three_(statistics)> | Rule of three for a zero numerator: 95% UB ≈ 3/n. Used alongside the Jeffreys Gamma(0.5, n) posterior in §3.1 |
| S5 | **WHO e-SPAR 2024** (IHR States Parties Self-Assessment Annual Reporting), one page per country, e.g. <https://extranet.who.int/sph/spar-south-sudan-submitted2024>, <https://extranet.who.int/sph/spar-rwanda-submitted2024> | Capacity scores C5 laboratory, C6 surveillance, C8 national health-emergency framework, C9 health-service provision, **C11 points of entry** for all nine neighbours plus Uganda and DRC. Extracted to `forecasts/spread/2026-08-04_spar_capacities.json`; these replace the prior run's hand-set `S`, `d`, `R`, `sv` |
| S6 | Ngwa MC et al. *Sustainable strategies for Ebola virus disease outbreak preparedness in Africa: lessons learnt in countries neighbouring the DRC.* Infect Dis Poverty, 2 Dec 2022. <https://pmc.ncbi.nlm.nih.gov/articles/PMC9716502/> | WHO's own tiering of the nine DRC neighbours in 2018–20: **Priority One = Burundi, Rwanda, South Sudan, Uganda**; **Priority Two = Angola, CAR, Republic of the Congo, Tanzania, Zambia**. Uganda most prepared (six EVD outbreaks 2000–2019); Rwanda strong cross-border MoUs and surveillance meetings; South Sudan and CAR conflict-affected with "highly fragile health systems"; Republic of the Congo and CAR received "negligible" preparedness funding |
| S7 | Mboussou F et al. *Estimating Risk of Introduction of EVD from the DRC to Tanzania: A Qualitative Assessment.* Epidemiologia 2022;3(1):7, 11 Feb 2022. <https://www.mdpi.com/2673-3986/3/1/7> | Land crossings the most likely entry pathway; **15,000+ arrivals from DRC in 2018**; Kigoma has 20 PoEs of which **12 unofficial**; "low detection capacity at the ports of entry" in Kigoma/Mwanza/Dar es Salaam — used to penalise Tanzania's optimistic self-reported PoE score |
| S8 | IOM DTM Uganda flow-monitoring dashboards. <https://dtm.iom.int/report-product-series/flow-monitoring-dashboard-ugandadrc-border>, <https://dtm.iom.int/uganda> | **190,032** movements at 15 FMPs on the DRC border vs **27,534** at 6 FMPs on the South Sudan border (ratio ≈ **0.145**) — anchors South Sudan's land connectivity |
| S9 | SSHAP. *Cross-border dynamics: Rwanda–DRC*, April 2019. <https://reliefweb.int/sites/reliefweb.int/files/resources/SSHAP%20-%20Cross-border%20dynamics%2C%20Rwanda-DRC.PDF> | Goma–Gisenyi (Petite Barrière) volume **20,000–30,000/day** (World Bank 2015) to **~50,000/day** (border officials 2019) |
| S10 | Nakiire L et al. *Population Movement Patterns Among the DRC, Rwanda, and Uganda During an Outbreak of EVD.* MMWR 2020;69(1):10–13. <https://pmc.ncbi.nlm.nih.gov/articles/PMC6973344/> | Cross-border movement drivers (refuge, trade, healthcare, family); **closing a crossing displaces flow** to less-monitored routes (Goma→Bunagana after Rwanda closed Cyanika) |
| S11 | Logistics Cluster / ZRA / Zambia Monitor on Kasumbalesa. <https://lca.logcluster.org/232-zambia-border-crossing-kasumbulesa> · <https://www.zra.org.zm/zambia-and-drc-resolve-kasumbalesa-impasse/> | Kasumbalesa clears **~500–700 trucks/day** — high-volume trucking corridor but in Haut-Katanga |
| S12 | CDC. *History of Ebola Outbreaks.* <https://www.cdc.gov/ebola/outbreaks/index.html> | 2018–20 Kivu comparator: 3,470 cases, 2,287 deaths, declared over 25 June 2020, importations detected in exactly one neighbour (Uganda, 2019) |
| S13 | Fanelli et al. *Importation risk and preparedness priorities across Africa in the 2026 Bundibugyo Ebola outbreak.* medRxiv preprint, July 2026. <https://www.evmodelers.org/publication/26fanimp/> | **Method/structure only**: an integrated spatial framework combining epidemic and population data, **air and land** mobility, geographical accessibility and conflict-adjusted travel times; structural finding that **neighbouring countries account for ~85% of continental importation risk**, with high-risk destinations extending beyond immediate neighbours. Motivates the explicit air-mediated term `A_i` (§4.2) |

**Deliberately not used.** Search repeatedly surfaced 2026-dated current-outbreak risk assessments — a
recalibrated stochastic spillover-modelling study naming Ituri Province (Lancet Infect Dis 2026,
`PIIS1473-3099(26)00320-8`), the Fanelli medRxiv preprint's country risk rankings, and WHO Disease
Outbreak News items 2026-DON602 / 2026-DON607 for this outbreak. **None of their outbreak figures,
importation probabilities, country rankings or risk levels were used as inputs.** Data discipline
reserves outbreak and risk figures to in-repo files, and adopting another forecaster's probabilities
would not be an independent estimate. Two consequences worth stating plainly:

- **WHO's overall regional risk level is not quoted.** It is a risk figure and no WHO assessment exists
  in the repository, so this driver is carried **structurally** (via the three-regime mixture in §4.5
  and the air term) rather than as a cited level. This is a deliberate, and imperfect, discipline call.
- The Lancet title's reference to **Ituri Province** and Fanelli's neighbour-concentration result are
  treated as *corroboration* of the geographic structural prior in §4.1 — not as inputs. One published
  parameter set (travel-while-infectious proportions ordered South Sudan > Uganda > Rwanda ≈ Burundi)
  is noted only because it points the same way as `C_i × S_i`; the model does not use those numbers.

---

## 2. Frame

**Source (affected) countries:** `DRC;Uganda`. Both are *sources* of spillover and **never appear as
`neighbour_country`**. This set is unchanged from the prior run: although Uganda is 44 days past its
last confirmed case, nothing in the repository records an end-of-outbreak declaration, so it remains
nominally affected — but its forward source pressure is treated as ~0 (§1.1).

**Neighbour set (9)** — the union of DRC's and Uganda's land-border neighbours minus the affected
countries. Static border geography is used only to enumerate the set:

> Republic of the Congo · Central African Republic · South Sudan · Rwanda · Burundi · Tanzania ·
> Zambia · Angola · Kenya

*Exclusions.* DRC and Uganda (sources, not targets). Countries with only isolated imported or medevac
cases and no border adjacency (e.g. France, Germany) are **not** neighbours. Sudan is excluded — it
borders South Sudan and CAR, not DRC or Uganda. Kenya has no DRC land border but is retained because it
borders Uganda and is the region's principal air hub. This is exactly the nine-country set WHO itself
prioritised in 2018–20 (S6), with Kenya substituted in place of Uganda.

**Horizons.** Weekly reporting week-endings are **Sundays** in this outbreak, verified against the
newest in-repo dates (§1.1). The four Sunday week-endings on/after `forecast_date` 2026-08-04:

| horizon | horizon_date | weekday | days_from_anchor |
|---|---|---|---|
| +1 | 2026-08-09 | Sunday | 7 |
| +2 | 2026-08-16 | Sunday | 14 |
| +3 | 2026-08-23 | Sunday | 21 |
| +4 | 2026-08-30 | Sunday | 28 |

Anchor and horizons are now week-aligned (the prior run's anchor, 2026-07-25, was a Saturday, giving
8/15/22/29-day offsets). Probabilities are **cumulative** — the chance the event has been observed by
the end of the week ending `horizon_date`.

**Events.**
- `imported_case` — ≥1 laboratory-confirmed BDBV case detected in the country (importation / onset).
- `local_transmission` — sustained local transmission (≥1 onward generation beyond an imported case)
  established *and observed* in the country.

---

## 3. Calibration: how much spillover hazard is there in total?

This is the structural change that matters most. The prior run calibrated on the Uganda corridor and
then extrapolated outward. This run calibrates the **pooled nine-neighbour hazard directly**, and uses
the corridor model only to *allocate* that pooled hazard between the nine.

### 3.1 Route (ii) — the pooled zero-observation constraint (new)

Over the whole outbreak to date the nine neighbours have collectively absorbed the exposure generated by

> **3,814 source confirmed cases** (DRC incident confirmed 2026-05-14 → 2026-08-02 = 3,802 − 8 = 3,794,
> plus Uganda's 20)

and have produced **zero** confirmed BDBV cases. Treating detected appearances as Poisson in source
cases, the Jeffreys Gamma(0.5, 3814) posterior on the pooled detected-appearance rate is

| quantity | value (per source confirmed case) |
|---|---|
| posterior mean | **1.311 × 10⁻⁴** |
| 95th percentile | 5.036 × 10⁻⁴ |
| rule of three, 3/n (S4) | 7.866 × 10⁻⁴ |

### 3.2 Route (i) — Uganda-corridor extrapolation (retained, updated)

| phase | window | DRC new confirmed (in-repo) | Uganda importations detected (in-repo) | detected rate per source case |
|---|---|---|---|---|
| 1 — pre/early border hardening | 2026-05-14 → 06-21 | 1,040 | 15 | **0.0144** |
| 2 — hardened borders, PoE screening | 2026-06-21 → **07-28** | **2,312** | **0** | Jeffreys mean **2.163 × 10⁻⁴** (95th pct 8.31 × 10⁻⁴) |

Phase 2 is now 38 days and 2,312 source cases (was 30 days / 1,488 at the prior run), so the posterior
mean has fallen from 3.36 × 10⁻⁴ to 2.16 × 10⁻⁴. Phase 1's rate applied to phase 2 would have predicted
**33** importations into Uganda; **0** occurred.

Converting to an event rate with the reference eventual-detection probability `d_eff(Uganda) = 0.782`
gives `kappa_Uganda = 2.765 × 10⁻⁴` importation events per source case per unit corridor weight
(Uganda's weight = 1.0 by construction). Applying the allocation weights of §4.2 and each neighbour's
own eventual detection (Σᵢ wᵢ·d_effᵢ = 0.5393) extrapolates to a pooled neighbour detected rate of
**1.491 × 10⁻⁴** per source case.

### 3.3 Blend

The two routes are **independent** and agree to within 14% (1.311 vs 1.491 × 10⁻⁴). That agreement is
the strongest internal validation in this forecast: a direct zero-count on the nine neighbours and an
extrapolation from a single hardened corridor land in the same place. Blended 50/50:

> **pooled detected-appearance rate = 1.401 × 10⁻⁴ per source confirmed case**
> → `kappa = 2.598 × 10⁻⁴` importation **events** per source case per unit allocation weight

Sanity checks on that number:
- The **phase-1 Uganda corridor rate is 103×** the blended pooled rate. Early-outbreak leakage into one
  well-connected border was two orders of magnitude worse than the current whole-region rate.
- **Kivu base rate (S12) — a third, fully independent zero-count on the *same nine countries*.** The
  2018–20 Kivu outbreak ran 3,470 cases over ~23 months and produced detected importations into exactly
  one neighbour: **Uganda**. Uganda is a *source* in this forecast, not a member of the neighbour set, so
  for the nine countries forecast here Kivu is another zero: **0 detected importations over ~3,470 source
  cases**, Jeffreys mean **1.44 × 10⁻⁴** per case. That is within 10% of §3.1's 1.31 × 10⁻⁴ from the
  current outbreak. Two different outbreaks, two independent zero-counts on the same nine countries, the
  same rate. This is the strongest external validation available for the level of the pooled hazard.
  The caution attached to it: the present outbreak has exported into Uganda far more intensely per unit
  time than Kivu did (15 detected exports in ~5 weeks vs ~4 across ~23 months), so if the nine
  neighbours' corridors behave like this outbreak's Uganda corridor rather than like Kivu's, the pooled
  rate is too low — which is what the erosion regimes in §4.5 exist to cover.

---

## 4. Model

Script: `forecasts/spread/2026-08-04_spillover_model.py` (pure standard library, re-runnable, prints
its full derivation). Poisson importation hazard (per source case) → negative-binomial branching process
for onward transmission → detection/recognition lags → three-regime control mixture.

### 4.1 Source pressure `N_w` — and where transmission is

Two log-linear fits to the last five weekly increments, damped (damp 0.93, growth cap 1.45):

| treatment | fitted weekly growth | smoothed current week | projection +1…+4 | 4-week total |
|---|---|---|---|---|
| raw (takes the 07-22 jump at face value) | 1.194 | 680 | 803 / 938 / 1,084 / 1,242 | 4,067 |
| backlog-adjusted (§1.1) | 1.077 | 570 | 611 / 652 / 692 / 732 | 2,687 |
| **blended, 0.60 adjusted / 0.40 raw** | — | — | **688 / 766 / 849 / 936** | **3,239** |

The adjusted fit is the more defensible treatment of a known reconciliation artefact, and its smoothed
level (570) matches the artefact-free latest week (540). The 40% weight on the raw fit hedges the
possibility that the 07-22 jump was a genuine surge rather than a backlog. Compare the prior run, which
projected **877** new confirmed for the week ending 2026-08-02 against a realised **602** — a 1.46×
over-prediction. That miss is why source pressure is cut ~36% (5,070 → 3,239) this week.

*Geographic prior — labelled structural, and still the largest single lever.* The repository carries
**national** DRC totals only; no province breakdown exists in-repo, so the location of active
transmission is not an in-repo fact. Two in-repo signals point to an eastern, Uganda-facing focus:
(i) 15 detected importations into Uganda, and (ii) the virus is Bundibugyo ebolavirus, first described
in the Ugandan border district of that name. Independent 2026 literature titles referencing Ituri
Province are consistent (S13 and the Lancet title in §1.2) but are *not* inputs. The `C_i` values below
assume an **Ituri / North Kivu axis** — adjacent to Uganda and South Sudan, ~250–500 road-km from the
Rwanda crossings, and >1,000 km from the Zambian, Angolan and Congo-river borders. **If transmission is
established further west or south, the CAR / Republic of the Congo / Zambia / Angola numbers are too low
and South Sudan's is too high.**

### 4.2 Allocation weight `w_i = C_i · S_i + A_i`

- **`C_i` — land-corridor connectivity** to the presumed active zone, Uganda corridor = 1.0
  (*structural prior*), anchored on S7–S11: the DTM ratio 27,534/190,032 = 0.145 for South Sudan;
  Goma–Gisenyi's 20–50k/day discounted for road distance from the Ituri axis (Rwanda) and further for
  South Kivu (Burundi); 15,000+ 2018 arrivals via the Kigoma lake route (Tanzania); Kasumbalesa's
  500–700 trucks/day but >1,500 km away (Zambia); Kinshasa–Brazzaville high-volume but requiring the
  epidemic to reach Kinshasa first (Republic of the Congo).
- **`S_i` — residual porosity**, now *derived* from WHO e-SPAR 2024 C11 (points of entry), S5:
  `S_i = (100 − C11_i) / (100 − C11_Uganda)` with C11_Uganda = 67.
- **`A_i` — air-mediated component** (*structural prior*), motivated by S13's finding that both air and
  land pathways shape regional dissemination. Sums to ~11% of total weight, so land routes stay
  dominant. This term is what keeps the most remote neighbours interior rather than at zero, and it
  concentrates residual risk in the regional hubs (Nairobi, Brazzaville/Kinshasa, Kigali, Luanda)
  rather than spreading it uniformly as the prior run's flat floor did.

Only *relative* weights matter, because `kappa` is calibrated (§3.3) to reproduce the pooled hazard.

### 4.3 Detection `d_i` and recognition `sv_i`

`d_i` = P(an importation is promptly detected **and** laboratory-confirmed):

```
d_i = 0.75 · ( score_i / score_Uganda )^2.5 · E_i ,   clipped to [0.15, 0.80]
score = 0.25·C11(PoE) + 0.45·C6(surveillance) + 0.30·C5(laboratory)
```

PoE gets the *smallest* weight because S3 shows syndromic screening misses roughly half of infected
travellers for a long-incubation pathogen — most real detections come from health-facility surveillance
plus laboratory confirmation. The exponent 2.5 stretches the compressed, self-reported SPAR range
(32–63 across this set); the floors guard against over-extrapolating a low self-report when the country
nonetheless has a national reference laboratory (CAR: C5 = 60).

`E_i` is a documented **EVD-specific readiness multiplier** tempering the self-reports, from S6 and S7:
Rwanda 1.05 (Priority One, cross-border MoUs and surveillance meetings), Kenya 1.00, Burundi 0.95
(Priority One), Zambia 0.90, South Sudan 0.85 (Priority One investment but conflict-affected, fragile),
Republic of the Congo 0.75 ("negligible" preparedness funding), **Tanzania 0.72** (Priority Two, and S7
documents *low* PoE detection capacity with 12 of 20 Kigoma PoEs unofficial — direct evidence against
its self-reported C11 = 67), CAR 0.70 ("negligible" funding, fragile, conflict), Angola 0.65
(Priority Two, no EVD experience, optimistic self-report).

`sv_i = max(0.35, (C6_i / C6_Uganda) · E_i)` scales the chain-recognition curve
`g(Δ) = min(sv · {0: 0.03, 1: 0.22, 2: 0.55, 3: 0.75}, 0.92)`, Δ in weeks since importation.
`a(Δ) = {0: 0.55, ≥1: 1.0}` is the importation-confirmation curve.

### 4.4 Onward transmission `R_i`, `q_i`

`R_i` is anchored on Uganda's **realized in-repo record** — 15 imported cases produced 5 locally
acquired cases, so R_eff(Uganda) ≈ **0.33**, matching Toth et al.'s R_c ≈ 0.3 (S2) — and scaled by
control capacity relative to Uganda's:

```
R_i = 0.33 · ( ci_Uganda / ci_i )^2 ,   clipped to [0.30, 2.0]
ci  = (0.40·C6 + 0.30·C8 + 0.30·C9)/100 · E_i
q_i = 1 − (1 + R_i/k)^(−k),  k = 0.18  (S1)   = P(≥1 onward generation per introduction)
```

This replaced a hand-set `R` in the prior run (Rwanda/Kenya 0.4, South Sudan/CAR 1.6). It is the reason
the ordering of `local_transmission` risk now differs from the prior run: CAR (R = 1.78) and Republic of
the Congo (R = 1.38) are the countries least able to stop an introduced case, while Kenya (0.39) and
Rwanda (0.51) are the most able.

### 4.5 Three-regime control mixture

A single point rate cannot represent the possibility that cross-border leakage *steps up* during the
window (control fatigue, a displacement event, or the epidemic reaching a new border area). Probabilities
are therefore computed **within** each regime and then mixed (*structural prior* on weights):

| regime | weight | rate multiplier |
|---|---|---|
| controls hold | 0.83 | ×1 |
| partial erosion / new front | 0.14 | ×4 |
| control collapse / major new corridor | 0.03 | ×12 |

Implied mean multiplier **1.75**, placing the central pooled rate at ~2.45 × 10⁻⁴ per source case — near
the ~70th percentile of the §3.1 zero-observation posterior. Above a constant-rate point estimate
(justified: the epidemic is ~3× larger than at the phase boundary and the investigation backlog has
grown 12,010 → 14,466) but comfortably inside the rule-of-three upper bound. Even the ×12 collapse
regime remains ~9× *below* the observed phase-1 Uganda-corridor rate. Mixing after computing each
regime's probability, rather than evaluating one Poisson at an inflated mean rate, correctly avoids
overstating P(≥1 event) through the concavity of `1 − e^(−Λ)`.

### 4.6 From hazard to the two events

For neighbour *i* with weekly event hazard `m_w = N_w · kappa · w_i`, regime multiplier `μ`:

```
P_imported(k | μ) = 1 − exp( −Σ_{w≤k} m_w·μ · [1 − (1 − d_i·a(k−w))·(1 − q_i·g_i(k−w))] )
P_local(k | μ)    = 1 − exp( −Σ_{w≤k} m_w·μ · q_i · g_i(k−w) )
P(k) = Σ_regimes weight · P(k | μ)
```

`P_imported` counts a country as having a confirmed case either because the importation itself was
caught, **or** because a chain it started was later recognised — so `P_local ≤ P_imported` holds by
construction, regime-wise and hence after mixing, and both are non-decreasing in *k*. The `g(Δ)` lag is
why local transmission stays near the floor at +1/+2: an introduction this week cannot be *confirmed*
as sustained local transmission before roughly one BDBV generation (~2 weeks) has elapsed.

Post-processing: round to 2 dp, apply a **0.01 rare-event floor** (these are rare events, not impossible
ones), then re-impose monotonicity and `local ≤ imported`.

### 4.7 Resulting parameters and expected importation events

| neighbour | C | S (SPAR C11) | A | w | d | R | q | sv | d_eff | expected import **events**, 4 wks (controls-hold regime) |
|---|---|---|---|---|---|---|---|---|---|---|
| South Sudan | 0.200 | 2.21 (27) | 0.010 | **0.452** | 0.33 | 0.64 | 0.24 | 0.68 | 0.41 | **0.381** |
| Burundi | 0.070 | 2.42 (20) | 0.010 | 0.180 | 0.26 | 0.68 | 0.25 | 0.57 | 0.34 | 0.151 |
| Rwanda | 0.150 | 1.00 (67) | 0.022 | 0.172 | 0.54 | 0.51 | 0.21 | 0.63 | 0.58 | 0.145 |
| Central African Republic | 0.060 | 2.42 (20) | 0.006 | 0.151 | 0.15 | 1.78 | 0.35 | 0.35 | 0.23 | 0.127 |
| Republic of the Congo | 0.040 | 2.03 (33) | 0.025 | 0.106 | 0.25 | 1.38 | 0.32 | 0.45 | 0.33 | 0.089 |
| Kenya | 0.035 | 1.21 (60) | 0.030 | 0.072 | 0.58 | 0.39 | 0.19 | 0.80 | 0.63 | 0.061 |
| Tanzania | 0.040 | 1.00 (67) | 0.012 | 0.052 | 0.45 | 0.69 | 0.25 | 0.58 | 0.51 | 0.044 |
| Angola | 0.020 | 1.61 (47) | 0.018 | 0.050 | 0.48 | 0.99 | 0.29 | 0.78 | 0.57 | 0.042 |
| Zambia | 0.025 | 1.00 (67) | 0.012 | 0.037 | 0.49 | 0.57 | 0.23 | 0.72 | 0.55 | 0.031 |
| **total** | | | | **1.272** | | | | | | **1.072** |

Under the mixture the expected total is 1.072 × 1.75 ≈ **1.9 importation events** into the nine
neighbours over four weeks, of which ~0.6 would be expected to surface as a confirmed case inside the
window.

---

## 5. Per-neighbour assessment and probabilities

Cumulative `imported_case` / `local_transmission`, +1 → +4 (as emitted):

| neighbour | imp +1 | +2 | +3 | **+4** | loc +1 | +2 | +3 | **+4** |
|---|---|---|---|---|---|---|---|---|
| **South Sudan** | 0.03 | 0.07 | 0.12 | **0.18** | 0.01 | 0.01 | 0.02 | **0.04** |
| **Rwanda** | 0.02 | 0.04 | 0.08 | **0.11** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Burundi** | 0.01 | 0.02 | 0.04 | **0.07** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Kenya** | 0.01 | 0.02 | 0.04 | **0.05** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Republic of the Congo** | 0.01 | 0.01 | 0.03 | **0.04** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Central African Republic** | 0.01 | 0.01 | 0.02 | **0.04** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Tanzania** | 0.01 | 0.01 | 0.02 | **0.03** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Angola** | 0.01 | 0.01 | 0.02 | **0.03** | 0.01 | 0.01 | 0.01 | **0.01** |
| **Zambia** | 0.01 | 0.01 | 0.02 | **0.02** | 0.01 | 0.01 | 0.01 | **0.01** |
| **ANY_NEIGHBOUR** | 0.07 | 0.20 | 0.33 | **0.45** | 0.01 | 0.02 | 0.05 | **0.09** |

Because these are rare events, eight of the nine `local_transmission` values collapse onto the 0.01
floor at 2 dp. The unrounded model ordering (also printed by the script) is documented so the ranking
is not lost:

| unrounded, +4 | imported_case | local_transmission |
|---|---|---|
| South Sudan | 0.1758 | 0.0369 |
| Rwanda | 0.1085 | 0.0120 |
| Burundi | 0.0651 | 0.0130 |
| Kenya | 0.0526 | 0.0056 |
| Republic of the Congo | 0.0383 | 0.0080 |
| Central African Republic | 0.0358 | 0.0096 |
| Angola | 0.0325 | 0.0058 |
| Tanzania | 0.0309 | 0.0039 |
| Zambia | 0.0242 | 0.0032 |

**South Sudan — highest, 0.18 by +4 (was 0.43).** The only neighbour combining direct adjacency to the
presumed active zone (Ituri's Aru territory abuts Morobo/Yei; Haut-Uele abuts Ezo/Yambio) with weak
countervailing controls: SPAR C11 = 27, the second-lowest PoE score in the set, conflict-affected
borders, and long-standing Congolese refugee, trade and healthcare movement (all four of S10's drivers
apply). Its allocation weight (0.452) is 2.5× the next country's. Traffic is an order of magnitude below
the Uganda corridor (S8 ratio 0.145, and DRC-side roads are worse), which is why `C` is 0.20 rather
than 1.0, but porosity multiplies 2.21× of that back. Detection is the binding constraint on the
*observable* event: 0.38 expected events in the controls-hold regime translate into only 0.18 because
`d` = 0.33. It also has the highest `local_transmission` (0.04) — driven by hazard volume rather than by
weak control, since SPAR gives it a mid-range control index.

**Rwanda — 0.11 by +4 (was 0.19).** By raw volume the region's largest cross-border flow
(20,000–50,000 crossings/day at Goma–Gisenyi, S9); that alone would rank Rwanda first. Three things pull
it down: the Goma crossings are 250–500 road-km from the presumed Ituri/North Kivu focus; Rwanda's
control posture is among the strongest of the nine (SPAR C11 = 67, EVD readiness multiplier 1.05 from
its documented cross-border MoUs and surveillance meetings, S6); and Rwanda recorded **zero**
importations across the entire 2018–20 Kivu outbreak (S12) despite Goma itself reporting cases. Its high
detection (`d` = 0.54) means an importation would very likely be *caught*, so its `imported_case` is
high relative to its hazard while `local_transmission` stays at the floor (R = 0.51).

**Burundi — 0.07 by +4 (was 0.15).** WHO Priority One in 2018–20 (S6) and the **weakest PoE score in the
set** (SPAR C11 = 20), giving it the second-highest allocation weight (0.180) — marginally above
Rwanda's. It nonetheless ranks *third* on `imported_case` because its detection (0.26) is less than half
Rwanda's: the same evidence that raises Burundi's true importation risk lowers its probability of being
*seen*. The Uvira–Gatumba crossing carries dense daily trade traffic and Bujumbura sits ~20 km from the
DRC border, but South Kivu is well away from the presumed active zone. Burundi's unrounded
`local_transmission` (0.0130) is the second highest of the nine.

**Kenya — 0.05 by +4 (was 0.10).** No DRC land border. Its land route is Uganda-mediated and that route
is now close to dormant (Uganda 44 days case-free, **0 contacts under follow-up**, in-repo), which is
why `C` was cut 0.05 → 0.035; what remains is largely the Nairobi air hub, where Kenya carries the
largest `A_i` (0.030). It also has the highest detection (0.58) and the strongest control (R = 0.39) of
the nine, so it is the clearest case where the probability of *detecting* an importation far exceeds the
probability of a chain — its unrounded local/imported ratio (**0.11**) is the lowest in the set.

**Republic of the Congo — 0.04 / Central African Republic — 0.04 by +4.** Both moved *up* in rank
relative to the prior run's ordering of the tail, for the same evidence-based reason: SPAR C11 of 33 and
20 and the S6 finding that both received "negligible" preparedness funding make them the leakiest of the
low-volume neighbours, and both have the weakest control of the nine (R = 1.38 and 1.78 → q = 0.32 and
0.35). CAR's Bas-Uele / Haut-Uele / Nord-Ubangi borders are among the least surveilled in the region;
the Republic of the Congo's exposure is dominated by Kinshasa–Brazzaville, one of the world's busiest
river crossings, but that requires the epidemic to reach Kinshasa first — a tail scenario over four
weeks, which is what `A_i` and the mixture represent. CAR carries the **highest**
local-transmission-to-imported-case ratio of the nine (0.27 unrounded, vs 0.21 for both South Sudan and
the Republic of the Congo and 0.11 for Kenya): an importation into CAR is the one most likely to be found
late, as a cluster rather than as an index case.

**Tanzania — 0.03 / Angola — 0.03 / Zambia — 0.02 by +4.** Tanzania's DRC border is Lake Tanganyika
(Kalemie–Kigoma boat traffic), remote from the active zone; it also borders Uganda. S7 is the reason its
detection (0.45) sits below its self-reported capacity: 12 of 20 Kigoma PoEs are unofficial and PoE
detection capacity there is documented as low. Kasumbalesa (Zambia) is a very high-volume trucking
corridor (500–700 trucks/day, S11) and Angola's Kasai/Kwango borders are porous (SPAR C11 = 47), but
both are >1,000 km from the presumed active zone with no in-repo evidence of transmission in
Haut-Katanga, Tanganyika, Kasai or Kwango. These three are the values most sensitive to the geographic
prior being wrong.

---

## 6. `ANY_NEIGHBOUR`

Computed as specified: `ANY = 1 − Πᵢ(1 − pᵢ)` over the nine neighbours, evaluated on the **unrounded**
mixture probabilities under an explicit **approximate-independence** assumption, then clamped into
`[maxᵢ pᵢ, Σᵢ pᵢ]` of the published 2-dp values so the aggregate stays coherent with the emitted
per-neighbour rows.

| event | horizon | maxᵢ pᵢ | **published ANY** | Σᵢ pᵢ | independence (unrounded) | regime-consistent |
|---|---|---|---|---|---|---|
| imported_case | +1 | 0.03 | **0.07** | 0.12 | 0.075 | 0.072 |
| imported_case | +2 | 0.07 | **0.20** | 0.20 | 0.204 | 0.187 |
| imported_case | +3 | 0.12 | **0.33** | 0.39 | 0.331 | 0.293 |
| imported_case | +4 | 0.18 | **0.45** | 0.57 | 0.448 | 0.390 |
| local_transmission | +1 | 0.01 | **0.01** | 0.09 | 0.002 | 0.002 |
| local_transmission | +2 | 0.01 | **0.02** | 0.09 | 0.015 | 0.015 |
| local_transmission | +3 | 0.02 | **0.05** | 0.10 | 0.048 | 0.047 |
| local_transmission | +4 | 0.04 | **0.09** | 0.12 | 0.094 | 0.090 |

Independence is an approximation and biases the aggregate **upward**, because all nine hazards share the
same source term `N_w` *and* the same control regime. The last column is the regime-correlated
counterpart — aggregating within each control regime and then mixing. At +4 it is **0.39** rather than
0.45 for `imported_case`; a reader who prefers the correlated treatment should shade the aggregate down
by ~0.05–0.06 at +3/+4. The independence figure is published as specified, and the correlated figure is
printed by the model script for transparency.

---

## 7. Leading indicators to watch

1. **DRC weekly confirmed incidence** in `data/processed/DRC_numerical_data_daily.csv`. Every
   probability is close to linear in the projected 4-week case total. Three consecutive backlog-adjusted
   weeks at ~540 is the key new signal; a fourth would justify dropping the raw-fit weight and cutting
   the aggregate by roughly a fifth, while a return to 800+/week would raise it comparably.
2. **`national_suspected_cases_under_investigation`** — 14,466 at anchor, up from 12,010 at the prior
   anchor. A rising investigation backlog signals both wider geographic reach and slower isolation, and
   is the main argument for the erosion regimes in §4.5.
3. **Uganda's 42-day clock.** Last case 2026-06-21; 44 days at `forecast_date`, 49 at the +1 horizon,
   with 0 contacts under follow-up and 0 admissions. A formal end-of-outbreak declaration would remove
   one source country, further cut the Kenya/Tanzania/Rwanda Uganda-mediated component, and end the
   phase-2 calibration window. A **new Uganda case** would do the opposite and would invalidate the
   phase-2 calibration outright.
4. **First appearance of a province breakdown** in the INSP sitreps. The geographic prior in §4.1 is the
   largest single lever on the ranking; provincial data would replace it with evidence.
5. **Any confirmed case in a neighbour.** The first detected importation anywhere sets
   `ANY_NEIGHBOUR imported_case` to 1.0 and moves the whole question to `local_transmission`.
6. **Border-measure changes on the Rwanda and South Sudan corridors.** Per S10 a closure *displaces*
   flow to less-monitored routes, so a hardening can raise the undetected share while lowering the
   detected count — it cuts both ways for `imported_case`.
7. **Alert and traveller-screening volumes** in the Uganda snapshot (5,465 screened; 604 alerts) as a
   proxy for whether regional PoE posture is being sustained or eroding.

---

## 8. Material revisions vs the 2026-07-28 prior

Every probability fell. `ANY_NEIGHBOUR imported_case` at +4 went **0.78 → 0.45**; South Sudan
**0.43 → 0.18**; Rwanda **0.19 → 0.11**. Four causes, in order of size:

| # | Revision | Effect |
|---|---|---|
| **R1** | **Pooled zero-observation calibration (new, §3.1).** The prior run calibrated only on the Uganda corridor and extrapolated. The direct constraint — 3,814 source confirmed cases, 11 weeks, **zero** confirmed cases in any of the nine neighbours — was not used. It is the strongest single piece of evidence available, and it independently corroborates the corridor extrapolation to within 14%. | Largest single downward driver; also raises confidence, since two independent routes now agree |
| **R2** | **Source pressure cut 36% (§4.1).** The prior run projected 877 new confirmed for the week ending 2026-08-02; the realised figure was **602** (1.46× over-prediction). Backlog-adjusting the 07-22 reconciliation shows incidence flat at ~540/week for three weeks rather than growing at 1.31/week. 4-week projection 5,070 → 3,239. | ~−36% on every hazard |
| **R3** | **SPAR-derived country parameters (§4.2–4.4).** `S`, `d`, `R` and `sv` are no longer hand-set: they come from WHO e-SPAR 2024 C5/C6/C8/C9/C11 (S5), tempered by a documented EVD-readiness multiplier from S6/S7, with `R` anchored on Uganda's realised 15-imported → 5-local record. | Re-ordered the tail. Burundi's PoE score (20, the weakest) raised its true hazard above Rwanda's; CAR and the Republic of the Congo became the least able to contain an introduction (R 1.78, 1.38); Tanzania's self-reported PoE score was discounted on S7's direct contrary evidence; Kenya's Uganda-mediated corridor was cut because Uganda is now quiescent |
| **R4** | **Three-regime control mixture replaces a point rate ×2 fudge (§4.5).** The prior run doubled the Uganda posterior mean as a blanket "control erosion" allowance and evaluated one Poisson at that inflated rate. This run computes probabilities within each of three regimes and mixes them, with an implied mean multiplier of 1.75. | Slightly lower centrally (concavity is handled correctly) but with a genuine fat tail (3% weight on a ×12 rate) |

Two things did **not** change: the neighbour set (§2) and the geographic structural prior (§4.1).

---

## 9. Key uncertainties

- **Location of active transmission (structural prior, §4.1)** — the dominant uncertainty. In-repo data
  are national only. The Ituri / North Kivu assumption drives South Sudan's rank; a westward or
  southward shift would re-order the table and raise CAR / Republic of the Congo / Zambia / Angola.
- **The zero-neighbour-case state is framing-derived, not an in-repo datum (§1.1).** The repository
  tracks only DRC and Uganda. If any neighbour has in fact already detected a case, its
  `imported_case` values are a floor and the §3.1 calibration is too low. This is the single assumption
  most worth verifying against a WHO situation report before the forecast is used.
- **Route (i) is biased low.** Uganda's phase-2 zero reflects an *actively responding, hardened*
  country (5,465 travellers screened). The neighbours are not in that state, so extrapolating from the
  Uganda corridor understates their rate. The 50/50 blend with route (ii), which contains no such bias,
  limits but does not remove this.
- **Source projection.** The 0.60/0.40 adjusted/raw blend is a judgment call. Pure raw would raise the
  4-week total 26% (3,239 → 4,067) and every probability by roughly a fifth; pure adjusted would lower
  it 17%.
- **SPAR scores are self-reported** and compressed (32–63 on the detection composite across this set).
  The `E_i` multipliers, the 2.5 stretch exponent and the detection/recognition floors are all
  structural priors compensating for that. Where SPAR and documented field evidence conflict —
  Tanzania's C11 = 67 versus S7's "low detection capacity … 12 of 20 Kigoma PoEs unofficial" — the field
  evidence was allowed to win via `E_i`.
- **Detection asymmetry.** `imported_case` is an *observation* event, so the ranking partly measures
  surveillance capacity, not just true risk. True importation hazard into CAR (0.127 expected events) is
  above Rwanda's (0.145 events but with 3.6× the detection probability), yet CAR's published
  `imported_case` is a third of Rwanda's. **Preparedness priorities should follow the `w` and event
  columns of §4.7, not the probability columns.**
- **Regime weights (0.83 / 0.14 / 0.03) and multipliers (×1 / ×4 / ×12) are structural priors.** They
  are the main lever on the tail and are transparent at the top of the model script.
- **`C_i` and `A_i` are structural priors**, anchored on static mobility references (S7–S11, S13) rather
  than fitted. They are the intended place to intervene as provincial or mobility evidence arrives.
- **Independence in `ANY_NEIGHBOUR` (§6)** biases the aggregate up by ~0.05–0.06 at +4.
- **Uganda snapshot staleness** — the dashboard is as-of 2026-07-28, seven days before `forecast_date`;
  an importation in that gap would not be visible in-repo.
- **WHO's regional risk level is not an input (§1.2).** No WHO assessment exists in the repository and
  data discipline reserves risk figures to in-repo files, so this driver is represented structurally.
  If an authoritative WHO regional risk level is available to the reader and it is "high", the erosion
  regime weights in §4.5 are the right place to raise.
