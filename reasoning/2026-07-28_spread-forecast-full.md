# Cross-border spillover forecast — 2026 Bundibugyo virus (BDBV) outbreak

**forecast_date:** 2026-07-28 (run context)
**anchor_date:** 2026-07-25 — latest DRC national sitrep figure in `data/processed/`
**anchor value:** DRC cumulative **3,200 laboratory-confirmed cases / 1,405 confirmed deaths** (571 recovered)
**source (affected) countries:** `DRC;Uganda`
**forecast targets:** the nine land-border neighbours of DRC ∪ Uganda, minus the affected countries
**outputs:**
- `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/spread/2026-07-28_full.csv` (80 rows)
- model script: `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/spread/2026-07-28_spillover_model.py`

This is the **first** run — no prior `reasoning/*_spread-forecast-full.md` exists in the repository
(`git log --all --name-only` confirms only `data/processed/**` and `.claude/**` have ever been tracked),
so nothing was carried over from a previous forecast.

---

## 1. Evidence base

### 1.1 In-repo outbreak data (the only source of outbreak/risk figures)

**DRC** — `data/processed/DRC_numerical_data_daily.csv`
(provenance in `DRC_numerical_data_daily_metadata.json`: INSP sitreps, e.g.
`https://insp.cd/sitrep-n072-mvb_25-07-2026/`, mirrored via
`https://github.com/INRB-UMIE/BDBV2026-Data`; series 2026-05-14 → 2026-07-25, 67 daily rows).

| as-of | cum. confirmed | cum. confirmed deaths | recovered | suspected in isolation | suspected under investigation |
|---|---|---|---|---|---|
| 2026-07-25 (anchor) | 3,200 | 1,405 | 571 | 773 | 12,010 |

Unresolved (active) confirmed cases at anchor = 3,200 − 1,405 − 571 = **1,224**.

Weekly *new* confirmed cases (7-day steps back from the anchor, computed by the model script):

| week ending | 06-27 | 07-04 | 07-11 | 07-18 | 07-25 |
|---|---|---|---|---|---|
| new confirmed | 271 | 287 | 365 | 418 | **856** |

Log-linear fit → **weekly growth factor 1.31**, smoothed current-week incidence ≈ 682.
(The final week is inflated by a single-day jump of +369 confirmed on 2026-07-22, cum. 2,536 → 2,905,
which looks like a backlog reconciliation; the log-linear smoother damps it rather than taking it at face value.)
Damped projection of new confirmed cases: **877 / 1,109 / 1,383 / 1,701** for weeks +1…+4 (≈ 5,070 total).
The epidemic is **growing, not turning over** — this is the dominant driver of every probability below.

**Uganda** — `data/processed/uganda/numerical_data_uganda_cases.csv` and
`numerical_data_uganda_numerical_values.csv` (MoH dashboard snapshot, `dashboard_as_of_date` 2026-07-21):

- cumulative confirmed **20**, of which **15 imported and 5 locally acquired**; 2 deaths; 18 recoveries
- **last confirmed case 2026-06-21** → 37 days before `forecast_date`
- **0 active contacts under follow-up**, 821 of 831 listed contacts completed 21-day follow-up, 0 current admissions
- 5,465 travellers screened; 2,105 inbound / 1,714 outbound travellers; 604 alerts (594 verified); 2,482 persons tested

Uganda is therefore **the single most important piece of evidence in this forecast**: it is a *realized*
cross-border importation precedent for this exact virus and outbreak (15 detected importations), it
demonstrates that importation can produce onward transmission (5 local cases), and its subsequent
30-day run of zero importations quantifies how much a hardened, well-prepared border can suppress the
importation hazard.

### 1.2 Web sources — methods, parameters and historical precedent only

Per the data-discipline rule, the web was used **only** for how-to-forecast methodology, static
mobility references and historical spillover precedent. No current-outbreak figure below comes from
the web. All accessed 2026-07-28.

| # | Source | What was taken |
|---|---|---|
| S1 | Althaus CL. *Ebola superspreading.* Lancet Infect Dis 2015. <https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(15)70135-0/fulltext> | Negative-binomial offspring dispersion **k = 0.18** (95% CI 0.10–0.26), mean 0.95; 72% of cases generate no secondary case |
| S2 | Toth DJA et al. *Estimates of Outbreak Risk from New Introductions of Ebola with Immediate and Delayed Transmission Control.* Emerg Infect Dis 2015;21(8). <https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article> | Branching-process framework for P(outbreak \| single introduction); R = 2.9 for infected travellers, R_c = 0.3 under control, R = 0.3 for locally acquired cases under control |
| S3 | Gostic KM, Kucharski AJ, Lloyd-Smith JO. *Effectiveness of traveller screening for emerging pathogens…* eLife 2015;4:e05564. <https://elifesciences.org/articles/05564> | Structural result that syndromic screening for long-incubation pathogens such as Ebola misses roughly half of infected travellers; motivates PoE detection parameters < 1 |
| S4 | Nakiire L et al. *Population Movement Patterns Among the DRC, Rwanda, and Uganda During an Outbreak of Ebola Virus Disease.* MMWR 2020;69(1):10–13. <https://pmc.ncbi.nlm.nih.gov/articles/PMC6973344/> | Qualitative cross-border movement drivers (refuge, trade, healthcare, family); route substitution when a crossing is closed (Goma→Bunagana after Rwanda closed Cyanika) — i.e. **border closures displace rather than eliminate flow** |
| S5 | SSHAP. *Cross-border dynamics: Rwanda–DRC*, April 2019. <https://reliefweb.int/sites/reliefweb.int/files/resources/SSHAP%20-%20Cross-border%20dynamics%2C%20Rwanda-DRC.PDF> | Goma–Gisenyi (Petite Barrière) crossing volume: World Bank 2015 estimate 20,000–30,000 people/day; border officials 2019 estimate ~50,000/day |
| S6 | IOM DTM Uganda flow-monitoring dashboards (Uganda/DRC and Uganda/South Sudan border series). <https://dtm.iom.int/report-product-series/flow-monitoring-dashboard-ugandadrc-border>, <https://dtm.iom.int/report-product-series/flow-monitoring-dashboard-ugandasouth-sudan-border> | Order-of-magnitude flow **ratio**: ~190,032 movements at 15 FMPs on the DRC border vs ~29,118 at 6 FMPs on the South Sudan border (≈0.15); Mpondwe/Bunagana/Busanza ≈63% of DRC-border observations |
| S7 | CDC. *History of Ebola Outbreaks.* <https://www.cdc.gov/ebola/outbreaks/index.html> | 2018–2020 Kivu outbreak: 3,470 cases, 2,287 deaths, North Kivu/South Kivu/Ituri, declared over 25 June 2020 — the base-rate comparator |
| S8 | Nsio J et al. / Uganda 2019 importation response, PMC8673597. <https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8673597/> | June 2019: three Congolese family members confirmed with EVD in Kasese, Uganda — realized DRC→Uganda importation precedent with no sustained onward transmission |
| S9 | Retrospective evaluation of Uganda's 2018–2020 EVD preparedness. PLOS Glob Public Health 2022. <https://journals.plos.org/globalpublichealth/article?id=10.1371%2Fjournal.pgph.0000428> | Uganda's containment of 2019 importations attributed to sustained preparedness investment — justifies a low leakage/high detection parameter for the best-prepared neighbours |
| S10 | *Modeling Importations and Exportations of Infectious Diseases via Travelers.* PMID 26763222. <https://pubmed.ncbi.nlm.nih.gov/26763222/> | The Poisson importation-hazard formulation, P(importation) = 1 − exp(−Λ) with Λ = prevalence × travel volume × infectious-travel window |

**Deliberately not used.** Search incidentally surfaced 2026-dated, current-outbreak material
(a Lancet Infect Dis / SSRN stochastic spillover modelling study, an epistorm "international
dissemination" risk assessment, a medRxiv DTM-network importation study, and news of a Goma–Rwanda
border closure dated 2026-06-22). **None of their outbreak figures, probabilities or risk levels
were used** — the data-discipline rule reserves outbreak and risk figures to in-repo files, and
copying another forecaster's probabilities would not be an independent estimate. Two of those titles
do, however, corroborate the geographic prior in §3.1, and the border-closure report is logged as an
uncertainty in §7.

---

## 2. Frame

**Neighbour set (9)** — union of DRC's and Uganda's land-border neighbours minus the affected
countries (static border geography used only to enumerate the set):
Republic of the Congo, Central African Republic, South Sudan, Rwanda, Burundi, Tanzania, Zambia,
Angola, Kenya.

*Exclusions.* DRC and Uganda are the **sources** and never appear as `neighbour_country`.
Kenya has no DRC land border but is retained because it borders Uganda (and is the region's air hub).
Non-adjacent countries with only isolated imported/medevac cases (e.g. France, Germany) are excluded —
they are not neighbours. Sudan is excluded (borders South Sudan and CAR, not DRC or Uganda).

**Horizons** — weekly reporting week-endings are Sundays in this outbreak (the Uganda case series runs
to Tuesday 2026-07-21 daily; the DRC series is daily; Sunday week-endings are used as the reporting
convention). The four week-endings on/after `forecast_date` 2026-07-28:

| horizon | horizon_date | days_from_anchor |
|---|---|---|
| +1 | 2026-08-02 | 8 |
| +2 | 2026-08-09 | 15 |
| +3 | 2026-08-16 | 22 |
| +4 | 2026-08-23 | 29 |

Probabilities are **cumulative** — the chance the event has been observed by the end of that week.

**Assumed initial condition.** As of the anchor no neighbour country has a confirmed BDBV case
(the repository tracks only DRC and Uganda, and the task frames all nine as unaffected targets).
If any neighbour has in fact already detected a case, every number for that country is a floor.

---

## 3. Model

Script: `forecasts/spread/2026-07-28_spillover_model.py` (pure standard library; re-runnable).
It is a **Poisson importation-hazard model** (S10) coupled to a **negative-binomial branching
process** for onward transmission (S1, S2).

### 3.1 Source pressure and where it is

Weekly importation hazard into neighbour *i* in week *w*:

```
m_i(w) = N_w · k_ref · C_i · S_i  + floor
```

- `N_w` — projected DRC weekly confirmed incidence (877 / 1,109 / 1,383 / 1,701), from the in-repo
  series. Using *confirmed* cases keeps the calibration self-consistent: `k_ref` is also expressed
  per confirmed case, so a constant DRC ascertainment fraction cancels.
- `k_ref` — importation **events** per source confirmed case into the reference (maximally connected,
  currently hardened) corridor. Calibrated in §3.2.
- `C_i` — connectivity of neighbour *i* to the active transmission zone, Uganda corridor = 1.0
  (**structural prior**, §3.3).
- `S_i` — residual porosity, i.e. leakage relative to the Uganda corridor's *current* hardened state
  (**structural prior**, §3.3).
- `floor` = 0.0025/week of hazard for every neighbour — a **structural-uncertainty term** covering
  routes the corridor model does not represent (commercial air travel, westward spread of the DRC
  epidemic into provinces facing other borders, medevac/health-worker chains). It is what keeps the
  most remote neighbours at ~0.01–0.04 rather than at zero.

*Geographic prior (labelled structural).* The repository carries **national** DRC totals only — no
province breakdown — so the location of active transmission is not an in-repo fact. Two independent
in-repo signals point to an eastern, Uganda-facing focus: (i) 15 detected importations into Uganda,
(ii) the virus is Bundibugyo ebolavirus, first described in the Ugandan border district of the same
name. Independent 2026 modelling literature encountered in search (titles referencing "Ituri Province,
DR Congo") is consistent with this. The `C_i` values below assume an **Ituri / North Kivu axis** —
adjacent to Uganda and South Sudan, ~250–500 road-km from the Rwanda crossings, and >1,000 km from the
Zambian, Angolan and Congo-river borders. **This is the single most consequential assumption in the
forecast**; if transmission is established further west or south, the CAR / Republic of the Congo /
Zambia / Angola numbers are too low and the South Sudan number is too high.

### 3.2 Calibration of `k_ref` on the in-repo Uganda record

| phase | window | DRC new confirmed (in-repo) | Uganda importations detected (in-repo) | detected importations per source case |
|---|---|---|---|---|
| 1 — pre/early border hardening | 2026-05-14 → 06-21 | 1,040 | 15 | **0.0144** |
| 2 — hardened borders, PoE screening | 2026-06-21 → 07-21 | 1,488 | 0 | Jeffreys Gamma(0.5, 1488): mean **0.00034**, 95% UB **0.0020** |

Phase 1's rate applied to phase 2 would predict 1,488 × 0.0144 ≈ **21 importations**; **0** were
observed. That is decisive evidence of a ≥7-fold (point estimate ~40-fold) collapse in the effective
importation-and-detection rate into the region's busiest and best-prepared corridor — attributable to
PoE screening and border measures (5,465 travellers screened, in-repo), to Uganda's preparedness
track record (S9), and possibly in part to the focus of transmission sitting away from that border.

Forward central value: **`k_ref` (detected) = 0.00067 per source confirmed case** — twice the phase-2
posterior mean, allowing for erosion of controls under a ~3× larger case load, but still only ~5% of
the phase-1 rate. Dividing by the reference prompt-detection probability `d_UG = 0.75` gives an
**event** rate of **0.00090 per source confirmed case**.

*Base-rate cross-check (S7).* The 2018–2020 Kivu outbreak produced 3,470 cases over ~23 months and
recorded importations into exactly one neighbour (Uganda, 2019; S8) with no sustained onward
transmission anywhere. Zero South Sudan importations over ~3,600 Kivu cases implies a detected-import
rate < ~0.0008/case (95% UB) for that corridor. The present model assigns South Sudan ≈1.8 importation
*events* over 5,070 projected cases, i.e. ~0.00036 events/case — above the Kivu central estimate but
inside its upper bound. Being above the Kivu central estimate is justified: this outbreak has already
exported **15** detected cases in ~10 weeks versus **5** in ~23 months for Kivu, an exportation
intensity roughly 40× higher per unit time.

### 3.3 Per-neighbour parameters (structural priors)

`C` = connectivity to the active zone (Uganda = 1.0), anchored on the DTM flow ratio (S6),
Goma–Gisenyi volumes (S5) discounted for road distance from the Ituri/N-Kivu axis, and the Kivu
precedent (S7/S8). `S` = residual porosity vs. Uganda's current hardened state. `d` = P(an importation
is promptly detected *and* laboratory-confirmed) (informed by S3). `R` = effective reproduction number
acting on an introduced case (S2, scaled by response capacity). `q = 1 − (1 + R/k)^(−k)` with k = 0.18
(S1) = P(≥1 onward generation per introduction). `sv` scales the chain-recognition curve.

| neighbour | C | S | d | R | q | expected import **events**, 4 wks |
|---|---|---|---|---|---|---|
| South Sudan | 0.20 | 2.0 | 0.30 | 1.6 | 0.34 | 1.83 |
| Rwanda | 0.15 | 0.50 | 0.70 | 0.4 | 0.19 | 0.35 |
| Burundi | 0.07 | 1.3 | 0.40 | 0.8 | 0.26 | 0.42 |
| Central African Republic | 0.06 | 2.0 | 0.25 | 1.6 | 0.34 | 0.56 |
| Kenya | 0.05 | 0.8 | 0.65 | 0.4 | 0.19 | 0.19 |
| Tanzania | 0.04 | 1.2 | 0.45 | 0.7 | 0.25 | 0.23 |
| Republic of the Congo | 0.04 | 1.3 | 0.35 | 0.8 | 0.26 | 0.25 |
| Zambia | 0.025 | 1.2 | 0.45 | 0.7 | 0.25 | 0.15 |
| Angola | 0.02 | 1.3 | 0.35 | 0.8 | 0.26 | 0.13 |

### 3.4 From hazard to the two events

Chain-recognition curve `g(Δ)` = {0: 0.03, 1: 0.22, 2: 0.55, 3: 0.75} weeks after importation, scaled
by `sv` and capped at 0.92; importation-confirmation curve `a(Δ)` = {0: 0.55, ≥1: 1.0}. Then

```
P_imported(k)  = 1 − exp( −Σ_{w≤k} m_i(w) · [1 − (1 − d_i·a(k−w))·(1 − q_i·g_i(k−w))] )
P_local(k)     = 1 − exp( −Σ_{w≤k} m_i(w) · q_i · g_i(k−w) )
```

`P_imported` counts a country as having a confirmed case either because the importation itself was
caught, **or** because a chain it started was later recognised — so `P_local ≤ P_imported` holds by
construction, and both are non-decreasing in *k*. The `g(Δ)` lag is why local transmission stays near
the floor at +1/+2 and only becomes material at +3/+4: an introduction this week cannot be *confirmed*
as sustained local transmission before roughly one BDBV generation (~2 weeks) has elapsed.

Low-detection countries get a **lower** `imported_case` probability but a **relatively higher**
`local_transmission`-to-`imported_case` ratio — an undetected importation is exactly the one that
seeds a cluster. This is the mechanism that puts South Sudan and CAR above Rwanda on the
local-transmission ratio despite Rwanda's far larger raw traffic.

Post-processing: round to 2 dp, apply a **0.01 floor** (these are rare events, not impossible ones),
then re-impose monotonicity and `local ≤ imported`.

---

## 4. Per-neighbour assessment and resulting probabilities

`imported_case` / `local_transmission`, cumulative, +1 → +4:

| neighbour | imported +1 | +2 | +3 | +4 | local +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|---|---|---|
| **South Sudan** | 0.05 | 0.16 | 0.29 | **0.43** | 0.01 | 0.02 | 0.07 | 0.14 |
| **Rwanda** | 0.02 | 0.07 | 0.13 | **0.19** | 0.01 | 0.01 | 0.01 | 0.02 |
| **Burundi** | 0.02 | 0.05 | 0.10 | **0.15** | 0.01 | 0.01 | 0.02 | 0.03 |
| **Central African Republic** | 0.01 | 0.04 | 0.09 | **0.14** | 0.01 | 0.01 | 0.02 | 0.04 |
| **Kenya** | 0.01 | 0.04 | 0.07 | **0.10** | 0.01 | 0.01 | 0.01 | 0.01 |
| **Tanzania** | 0.01 | 0.03 | 0.06 | **0.09** | 0.01 | 0.01 | 0.01 | 0.02 |
| **Republic of the Congo** | 0.01 | 0.03 | 0.05 | **0.08** | 0.01 | 0.01 | 0.01 | 0.02 |
| **Zambia** | 0.01 | 0.02 | 0.04 | **0.06** | 0.01 | 0.01 | 0.01 | 0.01 |
| **Angola** | 0.01 | 0.01 | 0.03 | **0.04** | 0.01 | 0.01 | 0.01 | 0.01 |
| **ANY_NEIGHBOUR** | 0.14 | 0.38 | 0.60 | **0.78** | 0.01 | 0.04 | 0.14 | 0.27 |

**South Sudan — highest (0.43 by +4).** The only neighbour that combines direct adjacency to the
presumed active zone (Ituri's Aru territory abuts Morobo/Yei, and Haut-Uele abuts Ezo/Yambio) with the
weakest countervailing controls: limited PoE screening capacity, conflict-affected borders, and
long-standing Congolese refugee and trade movement (S4's drivers — refuge, trade, healthcare, family —
all apply). Traffic is an order of magnitude below the Uganda corridor (S6 ratio ≈0.15, and DRC-side
roads are worse), which is why `C` is 0.20 rather than 1.0, but `S` = 2.0 doubles the leakage back.
Detection is the binding constraint: ~1.8 expected importation *events* over four weeks translate into
only a 0.43 probability of a *confirmed* case because `d` = 0.30. Local transmission reaches 0.14 —
the highest of any neighbour, driven by weak isolation capacity (R ≈ 1.6 → q = 0.34).

**Rwanda — 0.19 by +4.** By raw volume this is the region's largest cross-border flow
(20,000–50,000 crossings/day at Goma–Gisenyi, S5), and that alone would put Rwanda first. Two factors
pull it down: the Goma crossings are 250–500 road-km from the presumed Ituri/North Kivu focus, and
Rwanda's control posture is the strongest of the nine (`S` = 0.5) with high detection (`d` = 0.70) and
rapid isolation (R ≈ 0.4). Rwanda recorded **zero** importations across the entire 2018–2020 Kivu
outbreak (S7/S8) despite Goma itself reporting cases — a strong empirical argument against putting
Rwanda first. Its high detection capacity also means an importation would very likely be *caught*, so
`imported_case` is relatively high while `local_transmission` stays at 0.02.

**Burundi — 0.15 by +4.** The Uvira–Gatumba crossing carries dense daily trade traffic and Bujumbura
sits ~20 km from the DRC border, but South Kivu is far from the presumed active zone. Moderate
detection and isolation capacity give an intermediate profile.

**Central African Republic — 0.14 by +4.** Lowest absolute traffic of the higher-risk group, but the
Bas-Uele/Haut-Uele/Nord-Ubangi borders are among the most porous and least-surveilled in Africa
(`S` = 2.0, `d` = 0.25, `sv` = 0.70). It carries the second-highest local-transmission-to-importation
ratio (0.04 / 0.14) for the same reason as South Sudan: an importation there is likely to be found
late, as a cluster.

**Kenya — 0.10 by +4.** No DRC land border; exposure runs through the Nairobi air hub and the
Malaba/Busia road corridor from Uganda. Uganda's outbreak has recorded no case for 37 days and has
**0 contacts under follow-up** (in-repo), so the Uganda-mediated route is close to dormant; the air
route from Kinshasa/Goma persists. Kenya's high detection capacity (`d` = 0.65) means a case would
likely be found quickly — this is a country where the probability of *detecting* an importation
exceeds the probability of a chain by a wide margin (local transmission 0.01).

**Tanzania — 0.09 / Republic of the Congo — 0.08 by +4.** Tanzania's DRC border is Lake Tanganyika
(Kalemie–Kigoma boat traffic), remote from the active zone; it also borders Uganda. The Republic of the
Congo's exposure is dominated by Kinshasa–Brazzaville, one of the world's busiest river crossings, but
that requires the epidemic to reach Kinshasa first — a tail scenario over four weeks, which is what the
structural floor represents.

**Zambia — 0.06 / Angola — 0.04 by +4.** Kasumbalesa (Zambia) is a very high-volume trucking corridor
and Angola's Kasai/Kwango borders are porous, but both are >1,000 km from the presumed active zone,
with no evidence in-repo of transmission in Haut-Katanga, Tanganyika, Kasai or Kwango. These values are
essentially the structural-uncertainty floor plus a small corridor term, and they are the numbers most
sensitive to being wrong about where transmission actually is.

---

## 5. `ANY_NEIGHBOUR`

`ANY = 1 − Π_i (1 − p_i)` over the nine neighbours, computed on the **unrounded** model
probabilities under an explicit **approximate-independence** assumption, then clamped into
`[max_i p_i, Σ_i p_i]` of the published 2-dp values so the aggregate stays coherent with the emitted
per-neighbour rows. Verified in the CSV:

| event | horizon | max_i | ANY | Σ_i |
|---|---|---|---|---|
| imported_case | +1 / +2 / +3 / +4 | 0.05 / 0.16 / 0.29 / 0.43 | **0.14 / 0.38 / 0.60 / 0.78** | 0.15 / 0.45 / 0.86 / 1.28 |
| local_transmission | +1 / +2 / +3 / +4 | 0.01 / 0.02 / 0.07 / 0.14 | **0.01 / 0.04 / 0.14 / 0.27** | 0.09 / 0.10 / 0.17 / 0.30 |

Independence is an approximation and biases the aggregate **upward**: the nine hazards share the same
source term `N_w`, so a faster-than-projected DRC surge raises all of them together. A modest positive
correlation would pull `ANY imported_case +4` down by roughly 0.05–0.10. The independence figure is
reported as specified.

---

## 6. Leading indicators to watch

1. **DRC weekly confirmed incidence** in `data/processed/DRC_numerical_data_daily.csv` — every
   probability is close to linear in the projected case total. If weekly growth falls below ~1.0
   the +4 aggregate drops by roughly a third; if the 856/week figure is real rather than a backlog
   artefact and growth holds at ~1.5, it rises comparably.
2. **`national_suspected_cases_under_investigation`** (12,010 at anchor, up from 8,382 on 07-13) —
   a rising investigation backlog signals both wider geographic reach and slower case isolation.
3. **Any new Uganda case after 2026-06-21** (currently 37 days clear, 0 contacts under follow-up).
   Uganda passing the 42-day mark (≈2026-08-02, on the +1 horizon, counting from last case date) would
   remove one source country and cut the Kenya/Tanzania/Rwanda Uganda-mediated component; a new Uganda
   case would do the opposite and would also invalidate the phase-2 calibration of `k_ref`.
4. **First appearance of a province breakdown** in the INSP sitreps — the geographic prior in §3.1 is
   the largest single lever on the ranking, and provincial data would replace it with evidence.
5. **Alert/traveller-screening volumes** in the Uganda snapshot (5,465 screened; 604 alerts) as a proxy
   for whether regional PoE posture is being sustained or is eroding.
6. **Any confirmed case in a neighbour** — the first detected importation anywhere raises
   `ANY_NEIGHBOUR imported_case` to 1.0 and shifts the question entirely to `local_transmission`.

---

## 7. Key uncertainties

- **Location of active transmission (structural prior, §3.1)** — the dominant uncertainty. In-repo data
  are national only. The Ituri/North Kivu assumption drives South Sudan's rank; a westward or southward
  shift would re-order the table.
- **`k_ref` calibration** — rests on a single 30-day window of zero Uganda importations. It is possible
  that importations occurred and were missed, or that Uganda's zero reflects Uganda-specific excellence
  that does not generalise. The phase-1/phase-2 spread (0.0144 vs 0.00034) is a factor of ~40; the
  chosen forward value sits near the low end, which is the main reason the numbers are moderate rather
  than alarming. Using the phase-2 95% upper bound instead would roughly triple every probability.
- **Uganda snapshot staleness** — the dashboard is as-of 2026-07-21, seven days before `forecast_date`;
  an importation in that gap would not be visible in-repo.
- **DRC projection** — the +856 week reflects a single-day +369 reconciliation on 07-22; the smoother
  treats it as partly artefactual. If the true incidence is nearer 600/week, all probabilities fall
  ~15–20%.
- **Border-control dynamics** — S4 documents that closing a crossing **displaces** flow to less-monitored
  routes rather than eliminating it, so a hardened official border can *raise* the undetected-importation
  share even while lowering the detected count. Search surfaced a 2026-dated report of a Goma–Rwanda
  crossing closure; it was **not used as a quantitative input** (data discipline), but if accurate it
  cuts both ways for Rwanda — lower total flow, higher informal share — and the `S` = 0.5 / `d` = 0.70
  pairing is intended to straddle that.
- **Detection asymmetry** — `imported_case` is an *observation* event, so the ranking partly measures
  surveillance capacity, not just true risk. True importation risk into South Sudan and CAR is higher
  than their `imported_case` probabilities suggest (1.8 and 0.6 expected events versus 0.43 and 0.14
  detection probabilities).
- **Independence in `ANY_NEIGHBOUR`** (§5) — biases the aggregate upward.
- **Parameters `C`, `S`, `d`, `R`, `sv` are structural priors**, not fitted quantities. They are
  transparent in the model script and are the intended place to intervene as evidence arrives.
