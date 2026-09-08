# Underreporting (ascertainment) nowcast — 2026 Bundibugyo Ebola outbreak

**forecast_date:** 2026-09-08
**Output CSV:** `forecasts/underreporting/2026-09-08_full.csv` (12 rows = 2 countries × 2 metrics × 3 quantities)
**Prior run:** `reasoning/2026-09-01_underreporting-full.md` / `forecasts/underreporting/2026-09-01_full.csv`
— used as a prior and explicitly revised (see §8), not copied.

This is a **present-state nowcast of the permanent undercount** — cases and deaths that will
*never* be captured by the confirmed-case ledger — keyed to `anchor_date`. It is **not** a
late-reporting / backfill estimate (counts that will arrive later), and **not** a +1..+4-week
forecast of counts, regime, or spillover.

---

## 1. Sources

### 1.1 In-repository outbreak data (the only source of outbreak figures)

| File | Content used |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC national daily cumulative **confirmed cases / confirmed deaths / recovered / suspected cases / suspected deaths / suspected in isolation / suspected under investigation**, 2026-05-14 → **2026-09-05** (106 report rows) |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance. Three layers: (i) the `INRB-UMIE/BDBV2026-Data` GitHub per-indicator CSVs mirroring the **INSP RDC** daily SitReps — **authoritative**, now running to **2026-09-05** for cases (**6604**), deaths (**3175**), recovered (**1548**) and suspected-in-isolation (**851**); (ii) `insp_gap_fallbacks` HTML SitRep-grid scrapes filling the 16 dates the mirror still lacks; (iii) `insp_parser_preferred_overrides` — two dates (2026-08-08, 2026-08-25) where the INSP PDF parser was preferred over a conflicting mirror value. Newest SitRep referenced: **n°114**, <https://insp.cd/sitrep-n114-mvebdb-06-09-2026/> |
| `data/processed/outdated_INSP_reports.csv` | Superseded-SitRep ledger (3 entries, all ≤ 2026-07-02); no anchor-relevant report has been superseded |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda MoH dashboard snapshots for **2026-07-21** and **2026-07-28** |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new/cumulative confirmed cases, 2026-05-15 → 2026-07-28; **last new case 2026-06-21** |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | `dashboard_as_of_date = 2026-07-28`; `dashboard_updated_relative = "Updated 42 days ago"` (was "35 days ago" last run); `latest_cumulative_confirmed_cases = 20`; `latest_total_persons_tested = 3525` |

Both DRC (INSP/MoH SitRep, via the INRB mirror) and Uganda (national MoH dashboard) are
**national-authority** sources, so no aggregator reconciliation was required. The two
countries' latest reliable dates differ, so **anchors are per-country** (§3).
**No current-outbreak figure in this document comes from the web.** Web use was confined
to *methods and benchmarks* (§1.4), every one of which was re-fetched and re-verified this
run — which turned up three corrections and two new benchmarks (§1.4, §8).

### 1.2 The data-quality story of this run: last week's mechanical repair is now fully validated

For five weeks the DRC series has arrived partly through an HTML SitRep-grid scraper that,
when it found fewer indicator tiles than the full set, mapped the values it *did* find
**positionally** into the leading column slots — so the column *labels* on those rows were
unreliable and several rows were arithmetically impossible (cumulative confirmed cases
falling 5945 → 39; cumulative recoveries jumping 1327 → 6100). The 2026-09-01 run repaired
those rows with a mechanical admissibility rule rather than a hard-coded fix.

**This week the upstream pipeline caught up and every one of those dates is now carried with
its own labels.** `scripts/underreporting_cfr_deconv_2026-09-08.py` section (0) compares the
two, and `scripts/underreporting_selfcheck_2026-09-08.py` asserts it:

| date | 2026-09-01 mechanical re-identification | repository now | |
|---|---|---|---|
| 2026-08-12 | C=4665, D=2184 | C=4665, D=2184 | exact |
| 2026-08-13 | C=4727, D=2214 | C=4727, D=2214 | exact |
| 2026-08-14 | C=4843, D=2272 | C=4843, D=2272 | exact |
| 2026-08-16 | C=5021, R=1061 | C=5021, R=1061 (+ D=2378 newly supplied) | exact |
| 2026-08-18 | C=5208, D=2476 | C=5208, D=2476 (+ R=1115) | exact |
| 2026-08-21 | C=5458, D=2606 | C=5458, D=2606 (+ R=1182) | exact |
| 2026-08-23 | D=2680, R=1215, *no case value* | C=5584, D=2680, R=1215 | exact |
| 2026-08-27 | D=2824, R=1318, *no case value* | C=5863, D=2824, R=1318 | exact |
| 2026-08-29 | D=2911, R=1366, *no case value* | C=6041, D=2911, R=1366 | exact |
| 2026-08-30 | C=6100, the value **39 discarded** | C=6100, D=2950, R=1383 | exact |

**19 of 19 re-identified values reproduced exactly, 0 mismatched.** Stronger still, the
three residual values the previous run could *not* assign to any cumulative series —
**634 / 749 / 777** on 08-12/13/14 — and about which it wrote only that they "sit inside the
observed range of `suspected_cases_in_isolation`", are now labelled as exactly that: the
isolation census on those three dates is 634, 749 and 777. The `39` on 08-30 was correctly
discarded (that date's isolation census is 814, so 39 was not that either).

Two smaller provenance findings this run:

* **A one-day mirror offset around 2026-08-06/08 has been corrected upstream.** What the
  mirror carried as 08-08 (4209 / 1916) is now dated **08-07**, and 08-08 carries the INSP
  SitRep n°86 values **4294 / 1960** via `insp_parser_preferred_overrides`. The previous run
  discarded the then-garbled 08-06 row entirely; that row now reads C=4120, D=1887.
* **2026-08-25 confirmed deaths were resolved 2755 → 2744** in favour of the INSP SitRep
  n°103 PDF over the mirror. INSP is the national authority and the mirror is a mirror of it,
  so parser-preferred is the more authoritative resolution; the CSV carries 2744.

**The anchor row needs no repair of any kind.** 2026-09-05 is carried by the authoritative
mirror for all four indicators (`latest_date` = 2026-09-05 with values 6604 / 3175 / 1548 /
851), and the `insp_fallback` entry for that date exists but has `values == {}` — it supplied
nothing. The re-identification rule is still run, because 2026-08-06/07 and 08-12/13/14
remain fallback-supplied, and it finds their labels already correct.

### 1.3 What the ledger says about itself, at the anchor

| Indicator | Value | Note |
|---|---|---|
| crude CFR | **3175 / 6604 = 0.4808** | was 0.4814 on 08-28 |
| outcome-resolved share | **(3175+1548)/6604 = 0.7152** | **fifth** consecutive weekly rise (0.65 → 0.671 → 0.693 → 0.705 → 0.715) |
| naive resolved CFR | 3175 / 4723 = 0.6722 | biased up: deaths resolve faster than discharges |
| deaths as a share of resolved outcomes | 0.672 | falling (0.683 on 08-26) |
| suspected cases in isolation | **851** | series high is 896, on 2026-08-28 |
| pending investigations per confirmed case | 13 393 / 3973 ≈ **3.37** | both from 2026-08-04, the last date `suspected_cases_under_investigation` was published — now dark for **35 days** |

### 1.4 Method and benchmark sources (web — methods and benchmarks only, never current-outbreak counts)

Every source below was **fetched and verified this run**; quotes are verbatim as returned.

| # | Source | What is taken from it |
|---|---|---|
| M1 | Nishiura H., Klinkenberg D., Roberts M., Heesterbeek J.A.P. 2009, *PLoS ONE* 4(8):e6852, delay-adjusted CFR, in the form implemented by the Epiverse-TRACE `cfr` package — <https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html> | Verified: `u_t = ∑_{i=0}^t ∑_{j=0}^∞ c_{i−j} f_j / ∑_{i=0} c_i`; cCFR = (D_t/C_t)/u_t |
| M2 | Russell T.W., Golding N., Hellewell J., et al. 2020, *BMC Medicine* 18:332 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC7577796/> | Verified: "the ratio of this baseline CFR to the dCFR estimate to produce daily estimates of the proportion of unreported cases". Their version fixes ρ_d = 1; generalised here to ρ_c = ρ_d·p_bench/p_obs |
| **M4** | **NEW this run.** The M2 identity applied per 4-week window and recombined, motivated by B6's measured time-variation in reporting | ρ_c,w = clip(ρ_d·p_bench/p_obs,w ≤ 1); ρ_c = Σ_w ΔC_w / Σ_w (ΔC_w/ρ_c,w) — the true-case-weighted (harmonic) mean, which is what "reported ÷ true" means for a cumulative total |
| M3 | Jarvis C.I., Gimma A., Finger F., et al. 2022, *PLOS Comput Biol* 18(5):e1008800 | Reporting estimator from transmission-chain data. **Cited as a method that could NOT be applied** (§4.4): it needs case-investigation records naming infectors, which the repository does not hold |
| B1 | WHO Ebola Response Team, *NEJM* 2014;371:1481–95 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC4235004/> | Verified: onset→hospitalisation **5.0 ± 4.7 d**; hospitalisation→**death 4.2 ± 6.4 d**; hospitalisation→**discharge 11.8 ± 6.1 d**; CFR among cases with definitive outcome **70.8% (95% CI 69 to 73)**. Also, verified verbatim, the mechanism statement: "The true numbers of cases and deaths are certainly higher. There are numerous reports of symptomatic persons evading diagnosis and treatment, of laboratory diagnoses that have not been included in national databases, and of persons with suspected EVD who were buried without a diagnosis having been made." |
| B2 | CEPI, *Bundibugyo Virus — What it is and what it is not* — <https://cepi.net/bundibugyo-virus-what-it-and-what-it-not> | Verified: "Previous Bundibugyo outbreaks have had case fatality rates of **between 30 percent and 50 percent**" |
| B3a | Wamala J.F. et al., *Emerg Infect Dis* 2010;16(7) (Uganda 2007 BDBV) — <https://wwwnc.cdc.gov/eid/article/16/7/09-1525_article> | Verified: of 192 suspected cases, "42 (22%) were laboratory confirmed as positive for a novel Ebola virus species (Bundibugyo ebolavirus); 74 (38%) remained probable, and **76 (40%)** were laboratory negative and classified as noncases"; "Overall, **39 of the 116 persons with confirmed and probable EHF died (CFR 34%)**". *(The previous run wrote "77 (40%) were negative"; 42+74+76 = 192, so 76 is correct.)* |
| B3b | MacNeil A. et al., *Emerg Infect Dis* 2010;16(12) (Uganda 2007 BDBV) | 56 confirmed cases, 43 diagnosed from acute-phase specimens, **17 deaths among those 43 (40%)** |
| B3c | Kratz T. et al., *PLOS One* 2015 (2012 Isiro, DRC BDBV) — <https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0129333> | Verified: "**36 confirmed, 21 probable and 5 suspect cases, including 34 fatalities (CFR 54,8%)**"; "The CFR for community cases was 55.9%, i.e. **93.8% for probable** and **22.2% for confirmed** cases"; "Probable community cases included those who died and had been buried, **preventing further laboratory testing**" |
| **B3d** | **NEW this run.** Izudi J., Bajunirwe F., *J Infect Public Health* 2024;17(1):25–34, "Case fatality rate for Ebola disease, 1976–2022: A meta-analysis of global data" — <https://pubmed.ncbi.nlm.nih.gov/37992431/> | Species-specific pooled CFR from 42 outbreaks in 16 countries: **Bundibugyo virus CFR = 32.8% (95% CI 25.8–40.2)**; Zaire 66.6% (55.9–76.8), Sudan 48.5% (38.6–58.4); overall pooled Ebola CFR 60.6% (95% CI 51.6–69.4) |
| **B3e** | **NEW this run.** Nyakarahuka L. et al., *BMC Infect Dis* 2016;16:708 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC5124280/> | Verified: "*Bundibugyo ebolavirus* was **34%**"; "The weighted average CFR of Ebola virus disease was estimated to be 65.0% [95% CI (54.0–76.0%)]" |
| B4 | WHO, *Ebola 2018-2020 North Kivu–Ituri* final tally — <https://www.who.int/emergencies/situations/Ebola-2019-drc-> | Verified: "Total of **3481 cases (3323 confirmed, 158 probable)**. Of these, **2299 people died** and **1162 survived**" → confirmed share of known deaths ≥ (2299−158)/2299 = **0.931** |
| B5 | Medley A.M., Mavila O., Makumbi I., et al., *MMWR* 2020;69:14–19 — <https://www.cdc.gov/mmwr/volumes/69/wr/mm6901a4.htm> | **Source upgraded this run** (was an ECDC page). The DRC 10th-outbreak classification defines a **probable** case as a "Suspected case in a person who is dead and has an epidemiologic link to Ebola", and **confirmed** as a "Suspected case of Ebola with an RT-PCR positive result". A confirmed-only death ledger therefore *structurally* excludes unswabbed community deaths |
| B6 | Dalziel B.D., Lau M.S.Y., Tiffany A., et al., *PLoS NTD* 2018;12(1):e0006161 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC5806896/> | Verified: "Midline estimated reporting rate in Western Area Urban on Oct 20, 2014 was 0.68 … estimates for the same date in other districts were significantly lower, at **0.55, 0.27 and 0.33**, for Western Area Rural, Bombali, and Bo respectively"; prior literature **Gignoux 0.33, CDC 0.40, Scarpino 0.83**; "**Reporting rates increased over the course of the epidemic in all districts** in the data, so that by March 30, 2015, reporting rates in all districts were estimated to be at or above Scarpino et al.'s estimate of **0.83**" |
| B7 | Meltzer M.I., Atkins C.Y., Santibanez S., et al., *MMWR* 2014;63(3):1–14 — <https://www.cdc.gov/mmwr/preview/mmwrhtml/su6303a1.htm> | Verified: "A potential underreporting **correction factor of 2.5** also was calculated" → reporting rate 0.40 |
| B8 | Gignoux E., Idowu R., Bawo L., et al., *Emerg Infect Dis* 2015;21(12):2265–2267 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC4672419/> | Verified: 227 MOHSW + 99 ETU records, 25 overlapping; Chapman estimate "**876 (95% CI 608–1,143)**" → 227/876 = **0.26** on the MOHSW list alone, 301/876 = **0.34** on the union |
| B8b | Polonsky J.A., Böhning D., Keita M., et al., *Emerg Infect Dis* 2021;27(12):3063–3072 — <https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article> | Verified: DRC 2018–2020, "**913 confirmed and 10 probable** EVD case-patients", "**74,181 contacts to trace**"; contact tracing "identified almost all (n = 792, **99%**) of case-patients with any contacts but only half (n = 207, **48%**) of case-patients with infected contacts". *(Re-verification gives **913**; the 2026-09-01 run "corrected" this to 923 — that correction was wrong and is reverted.)* |
| B9 | Gayedyu-Dennis D., Fallah M.P., Drew C., et al., *J Infect Dis* 2022;227(7):878–887 (PREVAIL, Liberia) — <https://pmc.ncbi.nlm.nih.gov/articles/PMC10319948/> | Verified: "Among the **1909 contacts**, 1687 (88%) were uninfected and **222 (12%) were infected**; **115 (6%)** had paucisymptomatic or asymptomatic EBOV infection and **107 (6%) had unrecognized EVD**". *(The previous run turned this into a "≈0.83 ascertainment ceiling" via a ratio 107/623 that the paper does not support. Corrected: it is a **direction-only** signal — unrecognised* symptomatic *EVD equal to 6% of a followed household-contact cohort.)* |
| B10 | WHO Disease Outbreak News, 16 May 2019 (DRC EVD) — <https://www.who.int/emergencies/disease-outbreak-news/item/16-may-2019-ebola-drc-en> | Verified: "Of the total deaths (1147) currently listed in surveillance systems, approximately **two thirds (68%) occurred outside of ETCs**"; "Community deaths denote all EVD (confirmed and probable) cases who died outside of an ETC/TC. This includes cases who die at home, as well as those who die within public/private hospitals and other health centres" |
| B11 | Bower H., Glynn J.R., *Scientific Data* 2017;4:160133 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC5283061/> | Verified: "an overall estimate of seroprevalence in asymptomatic people with known case-contact of **3.3% (95% CI 2.4–4.4**, P<0.001)" — asymptomatic infection is **excluded** from the "true cases" target (§7.8) |
| B12 | Worden L., Wannier R., Hoff N.A., et al., *PLOS NTD* 2019;13(8):e0007512 — <https://journals.plos.org/plosntds/article?id=10.1371%2Fjournal.pntd.0007512> | Verified: "we estimated the proportion of reported cases (out of all known cases) in DRC to range from a low of **68%** to a high of **96%**". *(Full attribution completed this run.)* |
| B13 | Warsame A., Eamer G., Kai A., et al., *BMC Medicine* 2023;21:484 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC10696665/> | Verified: "A total of **14,624 dispatch alerts** were recorded in the Red Cross SDB database between 6 August 2018 and 10 October 2019"; "**99%**" responded to, "**89% within 24 h**"; "**61% of SDBs were successful**" overall vs an 80% target, **90.5%** for confirmed cases; oral-swab collection **93.6%** complete for community deaths; "**12.5%**" of alerts involved community and/or family non-acceptance; "local insecurity and interruptions to the EVD response were associated with higher odds of failure" (Feb–May 2019, amid "attacks against treatment centres") |

### 1.5 Analysis scripts (this run)

| Script | Purpose |
|---|---|
| `scripts/underreporting_cfr_deconv_2026-09-08.py` | Provenance-aware loading (fallback rows identified only where a fallback actually supplied values, so the anchor is clean) + validation of the prior run's repair + Nishiura (M1) delay-adjusted CFR + convolution LS + joint deaths/recoveries Poisson MLE with a recovery-completeness nuisance + free-delay Poisson back-calculation + expanding-window drift + delay / post-mortem / κ sensitivity + confirmation-funnel diagnostic + **new: the window-decomposed CFR identity (M4)** and a death-side resolved-outcome diagnostic |
| `scripts/underreporting_mc_2026-09-08.py` | 400 000-draw Monte-Carlo synthesis (seed 20260908); every CFR input recomputed from `data/processed/`; CSV writer; p_bench / p_obs / D4 / route-weight / confirmed-known / known-true sensitivity grid |
| `scripts/underreporting_selfcheck_2026-09-08.py` | **283** automated validity / coherence checks on the output CSV, including re-derivation of both anchors, a proof that the anchor row is mirror-carried, and assertion of all 19 prior-run re-identifications |

---

## 2. Countries included / excluded

* **DRC — INCLUDED.** Active, ongoing transmission. Confirmed cases rose 6041 → 6604 in the
  seven days to the anchor (**+563 = 80.4/day**) and deaths 2911 → 3175 (**+264 = 37.7/day**).
  **The deceleration the previous run reported did not persist.** Case rates over
  7/14/21/28 days are **80.4 / 77.9 / 79.0 / 82.5** per day — flat within 4.6/day and no
  longer monotone in window length (last run: 69.6 < 78.7 < 85.5). Week-on-week:
  78.3 → 78.0 → 93.0 → 81.3 → 75.3 → **80.4** cases/day, i.e. the rate turned back **up**.
  Deaths, by contrast, are decelerating: 37.7 (7 d) < 38.1 (14 d) < 40.5 (21 d) < 43.4 (28 d).
* **Uganda — INCLUDED**, with the caveat stated plainly. It is a genuine cross-border
  outbreak, **not** a medevac artefact: of 20 confirmed cases, **15 imported and 5 locally
  acquired** (`numerical_data_uganda_numerical_values.csv`), so autochthonous transmission
  did occur. But transmission is almost certainly **interrupted**: last new confirmed case
  **2026-06-21**, i.e. **37 days** before the Uganda anchor and **79 days** before
  `forecast_date` — nearly 1.9× the 42-day (two-incubation-period) rule — with
  `current_admissions = 0`, `active_contacts_under_follow_up = 0`, 821/831 contacts (98.8%)
  having completed 21-day follow-up, and all 20 outcomes resolved (18 recoveries +
  2 deaths). The estimate therefore applies to Uganda's **cumulative outbreak totals**, not
  to ongoing incidence. No end-of-outbreak declaration appears in the repository, so Uganda
  is retained rather than dropped.
* **Excluded: none.** The repository contains no other country's series — in particular
  **no single-imported / medevac-only case record** — so no country had to be dropped on
  that ground.

---

## 3. Anchor

| Country | anchor_date | Anchor values (reported, **confirmed**) |
|---|---|---|
| **DRC** | **2026-09-05** | **6604 confirmed cases, 3175 confirmed deaths** (also 1548 recovered, **851** suspected cases in isolation) — all four from the authoritative GitHub mirror, **no re-identification of any kind** |
| **Uganda** | **2026-07-28** | **20 confirmed cases, 2 confirmed deaths** (also 18 recoveries; 0 admissions; 0 active contacts; **3525 persons tested**; 604 alerts / 594 verified; 831 contacts listed / 821 completed; 5465 travellers screened; 15 imported / 5 local) — MoH dashboard |

**Why 2026-09-05 for DRC.** It is the last date carried by the authoritative mirror, and it
carries **every** indicator with its own label: `metadata['github']['files'][*]` report
`latest_date = 2026-09-05` with values 6604 / 3175 / 1548 / 851, and the `insp_fallback`
entry for that date (SitRep n°114) supplied `values = {}`. Unlike last week there is no
trade-off between a date with a case value and a date with a death value: 08-30 onwards is
fully populated. The DRC anchor is **3 days** before `forecast_date`; Uganda's is 42 days
before.

---

## 4. DRC

### 4.1 Signal D1 — delay-adjusted CFR vs the BDBV benchmark (→ **cases**)

The reported crude CFR (0.481) is biased **down** because only 71.5% of confirmed cases have
a recorded outcome; the naive resolved CFR (0.672) is biased **up** because deaths resolve
faster than discharges. I deconvolved the repository's own daily series against the B1 delay
pmfs discretised as gammas:

| Estimator | Adjusted CFR among **ascertained** cases |
|---|---|
| Nishiura (M1), deaths-only, B1 central delays (u_T = **0.9531**) | **0.5045** |
| Joint deaths+recoveries Poisson MLE at κ̂ = **0.548** | **0.5045** |
| Poisson back-calculation, delay **estimated from the data**, full series | 0.517 |
| … mature series (from 2026-06-13) | 0.526 |
| … last 12 weeks (from 2026-07-10) | 0.529 |
| … last 9 weeks (from 2026-07-31) — *delay identified*, mean 2.56 d / sd 4.81 d | 0.526 |
| … last 7 weeks (from 2026-08-14) — *delay identified*, mean 2.13 d / sd 3.36 d | 0.512 |
| … last 5 weeks (from 2026-08-28) | 0.503 |
| … same joint MLE with κ fixed at 0.4 / 0.5 / 0.6 / 0.8 / 1.0 | 0.461 / 0.490 / 0.520 / 0.583 / 0.643 |
| Convolution LS, deaths only | 0.556 |
| Joint LS, no κ nuisance | 0.634 |
| Nishiura, faster confirm→outcome (2.5/4.0 d) | 0.494 |
| Nishiura, longer onset-basis delays (7.5/6.8 d) | 0.526 |
| Nishiura, slow delays (9.0/5.0 d) | 0.537 |
| Post-mortem-confirmation mixture (φ = 0.2 / 0.35 / 0.5) | 0.500 / 0.496 / 0.492 |

Four diagnostics matter this run.

1. **The expanding-window cCFR plateau has now held for eight weekly readings:**
   0.215 (06-03) → 0.299 (06-17) → 0.386 (07-08) → 0.426 (07-15) → **0.508 (07-22)** →
   0.489 (07-29) → 0.493 (08-05) → 0.504 (08-12) → 0.508 (08-19) → 0.507 (08-26) →
   0.508 (09-02) → **0.504 (09-05, anchor)**. The band is 0.489–0.508 and the last four
   readings sit inside 0.004 of each other. This is the most stable input in the whole model.
2. **The raw incremental CFR is now clearly falling, and has crossed below the cumulative
   crude for the first time.** Last 7/14/21/28 days: **0.469 / 0.489 / 0.512 / 0.526**, now
   monotone in window length. Week-on-week: 0.555 → 0.460 → 0.555 → 0.561 → 0.557 → 0.510 →
   **0.469**. The 7-day value (0.469) is **below** the cumulative crude CFR (0.4808) —
   something that has not happened before in this outbreak. Because incidence is flat
   (~80/day), ΔD/ΔC over a 7-day window is a meaningful cohort statistic rather than a
   growth artefact.
3. **The free-delay back-calculation is identified for the first time on two windows.** The
   9-week and 7-week windows settled at mean 2.56 d / sd 4.81 d and mean 2.13 d / sd 3.36 d
   — genuine short delays, not the 30-day bound the longer windows still hit (which reflects
   a long backfill tail rather than a clinical delay). The θ range narrowed from last run's
   0.515–0.542 to **0.503–0.529**, and the most recent windows give the *lowest* θ.
4. **Both completeness diagnostics rose and now agree.** The outcome-resolved share went
   0.705 → **0.7152** (fifth consecutive rise) and κ̂ went 0.531 → **0.548**, reversing last
   run's disagreement (its uncertainty #11). Deaths as a share of resolved outcomes fell
   0.683 → **0.672**.

The nowcast target is the **cumulative** undercount, so the cumulative-ledger cCFR (0.5045)
is the right centre; the recent decline is handled properly by the window decomposition in
§4.2 rather than by moving the centre.

→ **p_obs (delay-adjusted CFR among ascertained cases) = 0.5045 cumulative, with a
logit-normal sd of 0.208** (90% ≈ 0.420–0.589). The sd is **tightened** from 0.212 because
the plateau is now eight readings long, the back-calculation range narrowed and became
identified on two windows, and the two completeness diagnostics stopped disagreeing. The
interval still covers the post-mortem-mixture floor (0.492), the fast-delay case (0.494), the
back-calculations (0.503–0.529), the slow-delay ceiling (0.537) and the κ = 0.5–0.6 band.

**Benchmark p_bench** — the CFR that would be observed under complete ascertainment.
**Applied benchmark, moved down this run to Beta(mean 0.390, sd 0.068)** (90% ≈ 0.281–0.502),
built from four verified readings:

> **Case-weighted pool of the two primary BDBV investigations** (the primary estimator):
> Uganda 2007 (B3a) 39/116 = 0.336 and DRC 2012 Isiro (B3c) 34/62 = 0.548, pooled
> **(39+34)/(116+62) = 73/178 = 0.410**.
> **Species-specific meta-analytic pools** (new this run): Izudi & Bajunirwe 2024 (B3d)
> "Bundibugyo virus (CFR=**32.8%**, 95% CI 25.8–40.2)"; Nyakarahuka et al. 2016 (B3e)
> "*Bundibugyo ebolavirus* was **34%**".
> **Range check**: CEPI (B2) "between 30 percent and 50 percent".

A per-case probability is properly estimated by **case-weighting** (0.410), not by pooling
outbreak-level proportions (~0.33), so the case-weighted figure stays the primary estimator —
but two independently published pooled estimates at 0.328 and 0.34 are real downward pressure
that must be carried, and *every* one of these figures is a CFR among **ascertained** cases in
ledgers that were themselves incomplete and whose probable class was fatal-community-dominated
(B3c: probable community CFR **93.8%**), which biases them all **up** as estimates of the CFR
under *complete* ascertainment. Hence **0.390**, with the sd **widened** 0.065 → 0.068 to span
the genuine 0.33-vs-0.41 disagreement. This is the first change to p_bench in four runs, and
it moves ρ_c **down**.

**Arithmetic.** With ρ the reporting rate, p_obs = (ρ_d/ρ_c)·p_true, so

> **ρ_c = ρ_d × p_bench / p_obs = ρ_d × 0.390/0.5045 = 0.7730 · ρ_d = 0.7730 × 0.761 = 0.588.**

This is the M2 (Russell) identity generalised to imperfect death ascertainment. The
**29.4%** CFR excess over benchmark (0.5045/0.390 = 1.294) is the direct arithmetic signature
of missing **milder** cases: a missed mild case removes a survivor from the denominator only,
inflating the apparent CFR.
→ **D1 ρ_c (full Monte-Carlo, median of the ratio) = 0.578, 50% [0.489, 0.676],
90% [0.378, 0.834].**

### 4.2 Signal D1b — NEW: the same identity applied per 4-week window (→ **cases**)

Applying one cumulative cCFR to a 16-week ledger assumes ascertainment was constant over
those 16 weeks. B6 measured the opposite ("Reporting rates increased over the course of the
epidemic in all districts in the data"). So the identity is applied window by window
(method M4) and recombined as a **true-case-weighted harmonic mean**, which is what
"reported ÷ true" means for a cumulative total:

| window | ΔC | ΔD | raw ΔD/ΔC | **p_obs,w** (delay-adjusted) | ρ_c,w/ρ_d at p_bench 0.390 |
|---|---|---|---|---|---|
| 2026-05-17 … 06-13 | 771 | 177 | 0.230 | **0.276** | 1.000 (clipped) |
| 2026-06-14 … 07-11 | 1144 | 521 | 0.455 | **0.472** | 0.826 |
| 2026-07-12 … 08-08 | 2368 | 1258 | 0.531 | **0.564** | 0.691 |
| 2026-08-09 … 09-05 | 2310 | 1215 | 0.526 | **0.526** | 0.742 |

Recombined: **6593 / (771/1.000 + 1144/0.8261 + 2368/0.6914 + 2310/0.7419) = 6593/8694.7 =
0.7583**, against the cumulative form 0.390/0.5045 = **0.7730** — i.e. the window
decomposition implies an *effective* cumulative p_obs of 0.390/0.7583 = **0.5143** rather
than 0.5045, a **1.9% downward** correction to ρ_c. The mechanism: the badly-ascertained
middle windows carry more true cases than the cumulative average implies, and harmonic
weighting gives them their proper weight.

The profile also tells a clear story: the CFR excess **built up** through July
(0.276 → 0.472 → 0.564) and has **started to ease** in the most recent window (0.526). So the
falling incremental CFR of §4.1 is real, but it is one window out of four and does not
rewrite the cumulative undercount.

→ **D1b ρ_c = 0.580, 50% [0.493, 0.669], 90% [0.381, 0.809].** In the Monte Carlo, D1 and
D1b share the same delay/model shock draw-by-draw, so they are coherent rather than two
independent guesses. **Honest caveat: this route barely moves the answer.** The weight
sensitivity in §4.6 shows ρ_c = 0.598 at zero weight on D1b and 0.597 at full weight, because
the first window's ρ_c,w clips at 1.0 (its p_obs,w of 0.276 is *below* p_bench) and that clip
offsets the harmonic penalty. Its value here is as a **robustness check that the
cumulative-cCFR form is not materially biased by ascertainment drift**, not as a new lever.

### 4.3 Signal D2 — community deaths, unsafe burials, confirmed-only ledger (→ **deaths**)

ρ_d is built as (confirmed ÷ known deaths) × (known ÷ true deaths):

* **confirmed/known — Beta(mean 0.876, sd 0.066)**, nudged up from 0.872.
  The reported column is `national_cumulative_confirmed_deaths`, and by B5 the "probable"
  class *is* the dead-and-unswabbed class ("Suspected case in a person who is dead and has an
  epidemiologic link to Ebola"), so probable deaths are excluded by construction.
  Empirical anchors:

  | Anchor | Value | Basis |
  |---|---|---|
  | DRC 2018-20, modern & mature (B4) | **≥ 0.931** | at most 158 probable among 2299 deaths |
  | DRC 2018-19 SDB swabbing (B13) | **0.936** | oral-swab collection 93.6% complete for community deaths; 99% of 14 624 dispatch alerts responded to |
  | Uganda 2007 BDBV (B3a+B3b) | **0.436** | 17 deaths among the 43 acute-confirmed, over 39 confirmed+probable deaths |
  | DRC 2012 Isiro BDBV (B3c) | **0.382** | ETC-confirmed 9/18 died + community-confirmed 4/18 died = 13, over 34 total fatalities |

  **Why a larger nudge than last week's +0.002.** The evidence that was ambiguous a week ago
  has resolved in the favourable direction: the outcome-resolved share rose for a **fifth**
  consecutive week (0.705 → 0.7152); κ̂ **rose** 0.531 → 0.548 (last week it *fell* while the
  resolved share rose — the two now agree); deaths as a share of resolved outcomes fell
  0.683 → 0.672; and **19 of 19** values the previous run had to infer mechanically are now
  carried with their own labels and match exactly (§1.2), which is direct evidence of SitRep
  fidelity rather than mere self-consistency. Held far **below** the 0.93 modern anchor
  because the 2026 confirmed-death load is still ~**11×** the 2018-20 daily average
  (2299 deaths / 694 days = 3.3/day vs 37.7/day here), the zone is insecure / M23-affected —
  B13 found SDB failures clustering in high-insecurity periods — only 61% of SDBs met the
  full "successful" definition, 12.5% of alerts met community or family non-acceptance, and
  the ledger is confirmed-only. sd held at 0.066 (no new benchmark on this leg).
* **known/true — Beta(mean 0.860, sd 0.075)**, nudged up from 0.857.
  Deaths that never generate any alert at all: concealed or unsafe burials, distrust-driven
  avoidance, deaths in insecure/M23-affected zones. B10 shows **68%** of DRC EVD deaths occur
  outside ETCs, i.e. exactly where an alert is optional; B3c shows community BDBV deaths
  escaping testing carry a **93.8%** CFR, so they are real deaths rather than
  misclassification. The small upward shade reflects the alert net staying broad (isolation
  census 851, near its 896 series high) **while** the confirmation rate recovered from
  69.6 to 80.4/day — i.e. the late-August backlog *drained* rather than being written off.
  There is still **no in-repo measurement** of this quantity, so sd stays deliberately wide
  at 0.075.
* Product (mean ≈ 0.7534) plus a logit-scale structural shock **(sd 0.105 → 0.100)** →
  **ρ_d = 0.761, 50% [0.696, 0.818], 90% [0.594, 0.885].**

### 4.4 Signal D3 — funnel pressure, testing backlog, harmonisation batches, contact-tracing gaps (widens both)

**Last run's dominant new signal has half-resolved, and in the direction that says the
late-August "deceleration" was throughput, not epidemiology.** Expressing the suspect-isolation
census in days of confirmations (census ÷ 7-day confirmed-case rate):

| date | isolation census | 7-day confirmation rate | census in days of confirmations |
|---|---|---|---|
| 2026-08-20 | 737 | 92.6/d | 7.96 d |
| 2026-08-25 | 770 | 72.1/d | 10.67 d |
| **2026-08-28** (last anchor) | **896** (series high) | **69.6/d** | **12.88 d** ← peak |
| 2026-08-31 | 830 | 75.7/d | 10.96 d |
| 2026-09-03 | 738 | 81.9/d | 9.02 d |
| **2026-09-05** (anchor) | **851** | **80.4/d** | **10.58 d** |

The ratio peaked at 12.88 d on the previous anchor and has since eased to 10.58 d, with the
confirmation rate recovering **69.6 → 80.4/day** while the census stayed near its high. That
is the signature of a **confirmation-throughput backlog that drained** — last run's
"Reading B" — rather than of genuine epidemiological decline (last run's "Reading A"). Two
consequences: (i) the death-side and case-side structural shocks can narrow slightly, because
the *direction* ambiguity is largely settled; (ii) the D4 "maturing response in a declining
epidemic" nudge premised on that decline must not be extended (§4.5).

**A new three-way ambiguity replaces it, which is why the narrowing is only −0.005.** The
7-day incremental CFR has fallen 0.555 → 0.510 → **0.469** and is for the first time below
the cumulative crude (0.4808). With incidence flat, that is a real cohort signal — but it is
equally consistent with:

* **(i) better case ascertainment** — more mild survivors entering the denominator. Helps ρ_c.
* **(ii) a genuinely falling *true* CFR** from better or earlier care. Neutral for ρ_c
  directly, but it means p_bench (a 2007/2012 benchmark) should be lower still, which would
  push ρ_c **down**.
* **(iii) death ascertainment deteriorating** — fewer deaths reaching the confirmed column.
  Hurts ρ_d.

The rising κ̂ and resolved share argue against (iii). Nothing in an aggregate national series
separates (i) from (ii). The correct response is again to **widen relative to what the
favourable reading alone would justify**, not to bank it.

Other D3 components:

* `national_suspected_cases_under_investigation` is **dark for 35 days** (last value 13 393
  on 2026-08-04, ≈3.37 pending investigations per confirmed case). It is the one indicator
  that would settle the question above, and it is exactly the one not being published.
* **Contact-follow-up gap (B8b).** The best DRC-specific measurement of this mechanism is a
  unilist capture–recapture on 2018–2020 (Polonsky et al., 913 confirmed + 10 probable cases,
  74 181 contacts to trace): contact tracing detected **99%** of case-patients with any
  contacts but only **48%** (207 of an estimated 434) of case-patients whose contacts became
  infected. Even in an outbreak whose overall ascertainment was good, the contact-tracing arm
  alone missed roughly half of the transmission-relevant cases. At ~80 confirmed cases/day
  the load per tracer is far higher here, which bounds how much credit that arm can be given
  and is a key reason ρ_c's 90% interval extends down to 0.42.
* **No capture–recapture and no transmission-chain estimator is possible on the 2026 data.**
  The repository holds only aggregate national time series — no line list, no second
  overlapping case list, no case-investigation records naming infectors. The Chapman/unilist
  estimators of B8/B8b cannot be applied to this outbreak directly, and neither can the
  Jarvis et al. estimator (M3), whose input is the proportion of investigated cases with a
  known reported infector and whose published results are simulation-only. All three enter as
  external priors on the analogue route (D4). Stated so the method is not over-claimed.
* **The 2026-07-21 → 07-22 step** — cases 2536 → 2905 (+369, **+14.6%**) with deaths
  1033 → 1269 (+236, **+22.8%**), an implied **batch CFR of 0.640** — was a retrospective
  harmonisation of a death-heavy tranche. Most of that is *backfill* (out of scope here), but
  a batch that death-heavy is direct evidence that community deaths enter the ledger late,
  and that some never enter at all. It is still visible as the 07-22 spike to 0.508 and as
  the third window's p_obs,w of 0.564 in §4.2.
* B1's own verified mechanism statement — symptomatic persons "evading diagnosis and
  treatment", laboratory diagnoses "not … included in national databases", and suspected EVD
  cases "buried without a diagnosis having been made" — is the qualitative three-channel
  description of exactly what D3 is widening for.

### 4.5 Signal D4 — analogue prior on EVD case reporting rate (→ **cases**)

Independent of the CFR route. Anchors: B8 capture–recapture **0.26** on the MOHSW list alone
(0.34 on the union of both lists; cited as 0.33 by B6); B7 CDC **0.40**; B6 districts
0.27–0.68 in Oct-2014 rising to **≥ 0.83 in all districts by 30 March 2015**; Scarpino 0.83;
B12's DRC-specific **0.68–0.96** for North Kivu 2018-19; and B9's finding of unrecognised
symptomatic EVD equal to 6% of a followed household-contact cohort as a floor-side reminder
that even intensive follow-up misses cases.

DRC 2026 is adjusted **upward** from the West-Africa early-epidemic mass (standing INRB/INSP
EVD surveillance and laboratory architecture, daily national SitReps, a large visible alert
pipeline) but **downward** from B12's DRC-2018-19 range, because the 2026 case load is
~**16×** the 2018-20 daily average (3481 cases / 694 days = 5.0/day vs 80.4/day here) and the
zone is insecure.

**HELD at 0.608 (sd 0.133) — deliberately not nudged again.** Last run raised it +0.003 on the
explicit ground that B6's maturation effect requires a *declining* epidemic and one had
finally arrived (69.6/d over 7 d < 78.7 over 14 d < 85.5 over 21 d). **That premise did not
persist**: the ledger is flat at 80.4 / 77.9 / 79.0 / 82.5 cases/day over 7/14/21/28 days and
the week-on-week rate turned back up (75.3 → 80.4/d). What still stands is response maturity
*independent* of the trajectory — 16 weeks in, five consecutive weeks of rising outcome
resolution, κ̂ up, and a materially repaired data pipeline — which is why the level is held
rather than reverted to 0.605.
→ **ρ_c^D4 ~ Beta(mean 0.608, sd 0.133)** → **0.614, 50% [0.517, 0.705], 90% [0.378, 0.817]**.

### 4.6 Combination (DRC)

400 000 Monte-Carlo draws, seed 20260908. ρ_d as in §4.3. For cases, the three routes were
averaged on the logit scale with weights **0.36 (D1, cumulative CFR identity) / 0.24 (D1b,
window-decomposed) / 0.40 (D4, analogue prior)** — i.e. the outbreak-specific CFR route keeps
its total weight of 0.60, now split 60/40 between the cumulative and window forms — plus a
logit-normal structural shock (sd **0.180**, from 0.185) for benchmark / delay-pmf / model
choice and the D3 widening; clipped at ≤ 0.97.

| Signal | median | 50% | 90% |
|---|---|---|---|
| p_obs cumulative (M1) | 0.504 | 0.469 – 0.539 | 0.420 – 0.589 |
| p_bench (BDBV, complete ascertainment) | 0.388 | 0.343 – 0.436 | 0.280 – 0.504 |
| D1 CFR-ratio ρ_c | 0.578 | 0.489 – 0.676 | 0.378 – 0.834 |
| D1b window-decomposed ρ_c | 0.580 | 0.493 – 0.669 | 0.381 – 0.809 |
| D4 analogue ρ_c | 0.614 | 0.517 – 0.705 | 0.378 – 0.817 |
| **Combined ρ_c** | **0.597** | **0.524 – 0.672** | **0.422 – 0.783** |
| **ρ_d** | **0.761** | **0.696 – 0.818** | **0.594 – 0.885** |

**Non-circular cross-check.** Inverting the CFR identity through the *analogue* prior gives an
independent read on deaths: ρ_d = ρ_c^D4 × p_obs/p_bench → median **0.787**, against the D2
mechanistic build of **0.761**. Two routes built from disjoint evidence (D2 from probable-death
shares, the SDB swabbing rate and community-death benchmarks; D4 from external reporting-rate
studies propagated through this outbreak's own CFR) agree to within **0.026** — essentially
unchanged from last run's 0.022, and well inside ρ_d's 50% interval. ρ_d in the CSV comes from
**D2 alone**, so the primary path is not circular.

**Sensitivity (from `underreporting_mc_2026-09-08.py`):**

| Lever | Values → combined DRC ρ_c |
|---|---|
| p_bench | 0.300 → **0.518**; 0.328 (B3d) → **0.544**; 0.350 → **0.564**; **0.390 → 0.600**; 0.410 (case-weighted pool) → **0.618**; 0.450 → **0.654**; 0.500 → **0.703** |
| p_obs | 0.460 → **0.632**; 0.481 (crude) → **0.619**; **0.5045 → 0.597**; 0.530 → **0.559**; 0.560 → **0.535** |
| D4 mean | 0.500 → **0.551**; 0.550 → **0.572**; **0.608 → 0.597**; 0.650 → **0.616**; 0.700 → **0.640** |
| D1 vs D1b weight (total 0.60) | 0.60/0.00 → **0.598**; 0.48/0.12 → **0.598**; **0.36/0.24 → 0.598**; 0.24/0.36 → **0.597**; 0.00/0.60 → **0.597** |
| confirmed/known → ρ_d | 0.820 → **0.711**; **0.876 → 0.761**; 0.930 → **0.811** |
| known/true → ρ_d | 0.800 → **0.706**; **0.860 → 0.761**; 0.910 → **0.808** |

**Implied corrected totals (context only, not an output):** true cases ≈ **11 060**
(90% 8 433–15 644) vs 6604 reported; true deaths ≈ **4 172** (90% 3 588–5 344) vs 3175
reported — i.e. roughly **4 460 unascertained cases and 1 000 unascertained deaths**. Implied
*true* crude CFR ≈ **0.383** (median of the ratio; 0.377 from the ratio of rounded medians)
against a reported crude 0.4808 — and 0.383 × (0.5045/0.4808) = **0.402**, close to p_bench
0.390. The residual 0.012 gap is expected: the combined ρ_c blends the D1/D1b routes (weight
0.60) with the D4 analogue prior (0.40), and a median of ratios is not the ratio of medians.

---

## 5. Uganda

**Deliberately HELD, unchanged, at the previous run's parameterisation for the third week.**
The Uganda inputs are **byte-identical** to the last two runs: `numerical_data_uganda_cases.csv`
and `numerical_data_uganda_numerical_values.csv` are unchanged, and the only change anywhere in
the Uganda folder is the metadata string `dashboard_updated_relative`, "Updated 35 days ago"
→ "Updated 42 days ago". **Elapsed time is not evidence about this quantity.** The target is a
*permanent, May–June-phase* undercount — mild cases that never presented while transmission was
live — of a ledger frozen at the 2026-07-28 anchor. Seven more days of a stale dashboard neither
adds nor removes any of those cases. Both the mean and the sd are therefore held; the weekly
elapsed-time ratchet the 2026-08-18 run correctly stopped is not restarted.

The one substantive change is a **source correction, not a parameter change**: the previous runs
justified the median partly by a "≈0.83 ascertainment ceiling" derived from B9 as 107/623 of
symptomatic contacts. Re-verification shows the paper does not support that ratio — it reports
"Among the 1909 contacts … 222 (12%) were infected; 115 (6%) had paucisymptomatic or asymptomatic
EBOV infection and 107 (6%) had unrecognized EVD". B9 is therefore demoted to a
**direction-only** signal (unrecognised *symptomatic* EVD equal to 6% of a followed
household-contact cohort). It still argues against driving the median towards 1.0, which is
what it was doing, so the parameterisation stands on the same substantive footing.

### 5.1 Cases

* **The CFR route points the opposite way and is therefore not used as a multiplier.** All 20
  confirmed cases have resolved outcomes (18 recoveries + 2 deaths), so no delay adjustment is
  needed: **p_obs = 2/20 = 0.100** (Clopper–Pearson 95% CI **0.012–0.317**). Against
  p_bench = 0.390 the ratio p_bench/p_obs = 3.9, and it stays above 1 even at the upper CI bound
  (0.390/0.317 = **1.23**). Uganda's CFR is also far below the 40% among acute-confirmed BDBV
  cases in Uganda 2007 (B3b), the 33.6% for the whole 2007 outbreak (B3a) and the 32.8% species
  pooled estimate (B3d). The CFR identity therefore provides **no evidence of case
  under-ascertainment** — it indicates Uganda captured mild cases and/or treated early — and is
  used as a qualitative upward signal only.
* **Surveillance-performance signals (all in-repo):** 594/604 alerts verified (**98.3%**);
  821/831 contacts completed 21-day follow-up (**98.8%**); 0 active contacts; 0 current
  admissions; **3525 persons tested = 176 per confirmed case**; 5465 travellers screened;
  15 imported / 5 locally acquired.
* **Offsetting negatives.** (i) The dashboard has now been static for **42 days**, so "no new
  cases" and "no new updates" remain observationally indistinguishable. (ii) DRC-side
  importation pressure remains material — ~80 confirmed cases/day across a border with 2105
  recorded inbound travellers — into a country where 15 of 20 cases were imported from a setting
  whose own case ascertainment is ~0.60. (Note this bears on *future* risk, not on the
  ascertainment of the 2026-07-28 ledger.)
* **Residual risk:** mild or self-resolving cases that never presented would not show up in any
  of these metrics; B9 found unrecognised symptomatic EVD in a well-followed household-contact
  cohort.
* → **ρ_c ~ Beta(mean 0.880, sd 0.087)** → **median 0.899, 50% [0.834, 0.946],
  90% [0.709, 0.984]**. Deliberately **not** 1.0: near-perfect metrics constrain but do not
  prove complete ascertainment, and a dashboard frozen for six weeks is not the same as an
  actively confirmed zero.

### 5.2 Deaths

Death ascertainment *among known cases* is complete (all 20 outcomes recorded). Missed deaths
can therefore only come from entirely missed cases, and those are selected towards mild illness
— a fatal VHF in a district under declared-outbreak surveillance is very likely to generate one
of the 604 alerts. Modelled explicitly:

```
missed_cases  = 20 × (1/ρ_c − 1)
CFR among missed cases                         ~ Beta(mean 0.20, sd 0.08)   # below the BDBV benchmark: fatal cases alert
P(missed case's death still found post mortem) ~ Beta(mean 0.55, sd 0.15)
missed_deaths = missed_cases × CFR_missed × (1 − P_found)
ρ_d           = 2 / (2 + missed_deaths)
```

→ **ρ_d median 0.921, 50% [0.853, 0.963], 90% [0.702, 0.990]**. The median sits **above** the
case rate but with a **fatter left tail**: with only 2 reported deaths, a single missed death
drops ρ_d to 0.67, which is what the 90% lower bound encodes.

**Implied corrected totals (context only):** true cases ≈ **22.2** (90% 20.3–28.2) vs 20
reported; true deaths ≈ **2.2** (90% 2.0–2.8) vs 2 reported.

---

## 6. Why cases and deaths differ, and why the countries differ

* **Deaths are better ascertained than cases in both countries** (DRC 0.761 vs 0.597; Uganda
  0.921 vs 0.899). A death is a salient, alert-generating, burial-team-visible event actively
  sought by post-mortem swabbing — B13 measures that swabbing at **93.6%** completion in a
  mature DRC response — whereas a mild or atypical case that recovers at home never enters the
  system (B9). The elevated delay-adjusted CFR in DRC (0.5045 against a 0.390 benchmark) **is**
  the arithmetic footprint of that asymmetry: the D1 identity forces
  ρ_d/ρ_c = p_obs/p_bench = 0.5045/0.390 = **1.294**, which is not an assumption but a
  measurement from this outbreak's own ledger. The *realised* median ratio in the CSV is
  slightly smaller, 0.761/0.597 = **1.275**, because the combined ρ_c blends the CFR routes
  (total weight 0.60) with the D4 analogue prior (0.40) and a structural shock, and a median of
  ratios is not the ratio of medians. The two mechanisms are genuinely different: cases are lost
  mainly to **non-presentation** (mild illness, distrust, access, insecure zones), deaths mainly
  to **non-swabbing** (community death, burial before sampling, the confirmed-only ledger
  definition of B5).
* **DRC is far worse ascertained than Uganda** on both metrics: ~80 confirmed cases/day into a
  system with ~3.4 pending investigations per confirmed case and a suspect-isolation census
  worth 10.6 days of confirmations, ~68% of EVD deaths occurring outside ETCs, unsafe burials,
  insecure/M23-affected zones, a confirmed-only death ledger that structurally omits probable
  (i.e. dead-and-unswabbed) deaths, a contact-tracing arm that even in a better-resourced DRC
  outbreak found only ~48% of transmission-relevant cases (B8b), and visible harmonisation
  batches. Uganda has 20 cumulative cases, 176 tests per case, 98%+ alert verification and
  contact follow-up, and no case for 79 days.
* **Uganda's death gap is narrower than its case gap at the median but wider in the tail**,
  driven purely by small-number granularity (2 deaths).
* **DRC's case interval is much wider than its death interval** (90% width 0.361 vs 0.291),
  because the case estimate carries the p_bench and delay-pmf uncertainty on top of everything
  the death estimate carries.

---

## 7. Main uncertainties

1. **p_bench (BDBV expected CFR) remains the single most influential assumption** for DRC
   cases, and it moved this run. Applied benchmark: **Beta(0.390, sd 0.068)**, built from the
   case-weighted pool of the two primary BDBV investigations (**73/178 = 41.0%**; B3a
   39/116 = 33.6%, B3c 34/62 = 54.8%), shaded down towards the two species-specific
   meta-analytic pools found this run (**B3d Izudi & Bajunirwe 2024: 32.8%, 95% CI 25.8–40.2**;
   **B3e Nyakarahuka 2016: 34%**), and spanning CEPI's 0.30–0.50 (B2). The whole range moves ρ_c
   from 0.518 (p_bench 0.30) to 0.703 (0.50) — roughly −0.08/+0.11 around the central 0.597,
   the D4 analogue prior damping the swing. Direction of residual bias: every one of these
   benchmarks is a CFR among *ascertained* cases in an incomplete ledger whose probable class was
   fatal-community-dominated, so all of them lean **high** as estimates of the complete-
   ascertainment CFR, and the true DRC ρ_c could be **lower** than estimated here.
2. **The "why is the CFR falling?" ambiguity is the largest *new* uncertainty and it is
   directional (§4.4).** The 7-day incremental CFR has fallen to 0.469, below the cumulative
   crude for the first time. Better case ascertainment (ρ_c up), a genuinely falling true CFR
   from better care (p_bench should be lower, ρ_c down), and deteriorating death ascertainment
   (ρ_d down) all produce that signature. The rising κ̂ / resolved share argue against the
   third; nothing in an aggregate series separates the first two. The estimate splits the
   difference rather than banking the favourable reading. The indicator that would settle it —
   `suspected_cases_under_investigation` — has not been published for 35 days.
3. **Last run's deceleration did not persist, and the D4 nudge premised on it is not
   extended.** Case rates are flat (80.4 / 77.9 / 79.0 / 82.5 per day over 7/14/21/28 days) and
   the week-on-week rate turned back up. The confirmation-funnel ratio peaking at 12.88 d on the
   previous anchor and falling to 10.58 d as confirmations recovered 69.6 → 80.4/day is the
   signature of a drained throughput backlog, i.e. last run's "Reading B" was closer to right —
   a useful, if uncomfortable, calibration lesson about reading a one-week dip as an epidemic
   turn.
4. **Delay pmfs are Zaire-ebolavirus, West-Africa 2014 parameters (B1)** applied to a
   report-date (not onset-date) series for a different species in a different health system.
   The free-delay back-calculation is now identified on the 9-week and 7-week windows (mean
   2.56 d / sd 4.81 d; mean 2.13 d / sd 3.36 d) but still pegs the 30-day sd bound on the longer
   windows, which is a backfill tail rather than a clinical delay. Sensitivity: p_obs = 0.46 →
   ρ_c **0.632**; 0.5045 → **0.597**; 0.53 → **0.559**; 0.56 → **0.535**.
5. **The known/true death fraction for DRC has no in-repo measurement.** It rests on the
   qualitative two-thirds-community-deaths benchmark (B10), the probable-death shares from
   B4/B3a+b/B3c, and B13's evidence of a broad alert net, with a deliberately wide
   Beta(0.860, 0.075). Sensitivity: known/true = 0.80 → ρ_d **0.706**; 0.860 → **0.761**;
   0.91 → **0.808**. On the *other* leg: confirmed/known = 0.82 → ρ_d **0.711**; 0.876 →
   **0.761**; 0.93 → **0.811**.
6. **B13 is from a different virus, outbreak and scale.** Its 93.6% swab-completion rate is
   measured on community deaths that *reached* the SDB system, in Zaire-ebolavirus North Kivu at
   ~3.3 deaths/day. It says nothing about deaths that never alert, and its own caveats — only
   61% of SDBs "successful", 12.5% of alerts meeting non-acceptance, failures clustering in
   high-insecurity periods — are why confirmed/known is set at 0.876 rather than at the
   0.93–0.94 the headline numbers would suggest.
7. **Backfill vs permanent undercount are entangled in this ledger.** The 07-22 step (+369
   cases / +236 deaths, batch CFR 0.640), the eight-reading plateau of the expanding-window
   cCFR, the drained isolation backlog, and the third window's p_obs,w of 0.564 all show the
   system integrating death-heavy tranches. The medians may be conservative if a similar
   unintegrated pool exists at the anchor and part of it is never recovered.
8. **Definition of "true cases".** The target is *symptomatic* BDBV disease meeting the case
   definition. Asymptomatic / paucisymptomatic infection (B11: 3.3% seroprevalence in
   symptom-free contacts; B9: 115 of 1909 contacts, 6%) is deliberately excluded; including it
   would push both countries' case reporting rates lower.
9. **The D4 analogue prior mean (0.608) is a judgement call** anchored on studies from other
   outbreaks and other species. Sensitivity: D4 mean 0.50 → combined ρ_c **0.551**; 0.608 →
   **0.597**; 0.70 → **0.640**.
10. **No capture–recapture and no transmission-chain estimator is possible on the 2026 data**
    (§4.4): the repository holds aggregate national series only, with no line list, no second
    overlapping list, and no infector-attribution records. B8, B8b and M3 therefore enter as
    external priors, not as estimators applied to this outbreak.
11. **The window-decomposed route (D1b) is a robustness check, not a new lever.** It changes
    the combined median by ≤ 0.001 at any weight from 0 to 0.60 (§4.6), because the first
    window's ρ_c,w clips at 1.0 — its p_obs,w of 0.276 is *below* p_bench, which is itself
    implausible for the earliest phase of an EVD outbreak and more likely reflects deaths
    lagging fast case growth even after delay adjustment. Reported as such rather than as
    support for a move.
12. **Uganda's 2-death denominator** makes ρ_d fundamentally discrete; the continuous
    distribution used here smooths it. Uganda's `cfr_missed` (0.20) and `p_found` (0.55) priors
    are assumptions with no in-repo evidence.
13. **Uganda's dashboard has not advanced its as-of date since 2026-07-28** and its own
    metadata says it was last updated 42 days before the scrape. Interpreted as a genuine
    plateau (consistent with 0 active contacts, 0 admissions and all outcomes resolved), but a
    stalled dashboard would look identical; reflected in the wide sd and in the decision to
    hold rather than move.
14. **Source-verification instability is itself an uncertainty.** Re-fetching every benchmark
    this run reverted one figure the *previous* run had "corrected" (Polonsky's confirmed-case
    count is 913, not 923), removed a derived quantity the underlying paper does not support
    (B9's "0.83 ceiling"), and fixed a third (B3a's negative count is 76, not 77). None changes
    a median materially, but it argues for treating any single quoted benchmark digit as
    provisional.
15. **The DRC anchor is 3 days before `forecast_date` and Uganda's is 42 days before.** These
    are present-state estimates keyed to those anchors, not to 2026-09-08.

---

## 8. Material revisions vs the 2026-09-01 run

| Quantity | 2026-09-01 | 2026-09-08 | Why |
|---|---|---|---|
| DRC anchor | 2026-08-28 (5945 / 2862) | **2026-09-05 (6604 / 3175 / 1548 / iso 851)** | The authoritative mirror advanced 8 days and now carries every indicator labelled through 09-05; the `insp_fallback` entry for 09-05 supplied no values |
| Garbling repair | 16 fallback rows re-identified, incl. 08-30 (39/6100) | **Fully validated: 19 of 19 re-identified values now carried with their own labels and matching exactly**; the three "unassignable" residuals 634/749/777 are confirmed to be the isolation census | The upstream pipeline caught up. The rule is retained (08-06/07, 08-12/13/14 are still fallback-supplied) but now finds their labels already correct |
| Other provenance | — | **A one-day mirror offset around 08-06/08 corrected upstream** (08-08 now 4294/1960 from SitRep n°86 via `parser_preferred`); **08-25 deaths resolved 2755 → 2744** in favour of the INSP PDF | INSP is the national authority; the mirror is a mirror of it |
| DRC incidence read | "69.6 (7 d) < 78.7 (14 d) < 85.5 (21 d) — the first clearly ordered decline" | **Flat: 80.4 / 77.9 / 79.0 / 82.5 cases/day over 7/14/21/28 d; week-on-week turned back up 75.3 → 80.4** | The deceleration did not persist |
| Confirmation funnel | Series-high census 896 ÷ 69.6/d = **12.88 d**, ambiguous direction | **Eased to 10.58 d as confirmations recovered 69.6 → 80.4/day** with the census near its high | The late-August dip was a throughput backlog that drained — last run's "Reading B" |
| **New method** | — | **M4: the Russell identity applied per 4-week window and recombined as a true-case-weighted harmonic mean** (D1b). p_obs,w = 0.276 → 0.472 → 0.564 → 0.526 | Tests whether a 16-week constant-ascertainment assumption biases the cumulative cCFR form. Answer: by ≤ 0.001 — reported as a robustness check, not a lever |
| **New benchmarks** | — | **B3d Izudi & Bajunirwe, *J Infect Public Health* 2024;17(1):25–34 — BDBV CFR 32.8% (95% CI 25.8–40.2)**; **B3e Nyakarahuka, *BMC Infect Dis* 2016;16:708 — BDBV 34%** | Two independent species-specific meta-analytic pools, both below the case-weighted 0.410 |
| DRC p_bench | 0.400 (sd 0.065) | **0.390 (sd 0.068)** | First change in four runs. Shaded down towards B3d/B3e while keeping case-weighting as the primary estimator; sd widened to span the 0.33-vs-0.41 disagreement. **Pushes ρ_c down** |
| DRC p_obs | 0.511 (logit sd 0.215→0.212) | **0.5045 cumulative (logit sd 0.208)**, with the window profile carried separately | Nishiura 0.5064 → 0.5045; eight-reading plateau with the last four inside 0.004; back-calc range narrowed 0.515–0.542 → 0.503–0.529 and identified on two windows; κ̂ and resolved share now agree |
| DRC ρ_d | 0.754 | **0.761** (+0.007) | confirmed/known 0.872 → **0.876** (fifth week of rising outcome resolution; κ̂ up 0.531 → 0.548, reversing last run's disagreement; D/(D+R) down; 19/19 repair validation), known/true 0.857 → **0.860** (backlog drained, alert net stayed broad). Shock narrowed 0.105 → **0.100** |
| DRC ρ_c | 0.600 | **0.597** (−0.003) | Two opposing forces: ρ_d up and p_obs slightly down push ρ_c **up**; the lower p_bench and the window decomposition push it **down**. Net a small decline |
| DRC D4 | 0.608 (sd 0.133), nudged +0.003 on "the declining epidemic has arrived" | **held 0.608 (sd 0.133)** | The premise did not persist. Response maturity independent of the trajectory is why it is held, not reverted |
| D3 case shock sd | 0.185 | **0.180** | The funnel *direction* ambiguity is largely settled; a new three-way CFR-decline ambiguity replaces it, so the narrowing is small |
| Uganda ρ_c, ρ_d | 0.880 → med 0.899; med 0.921 | **held: 0.880 → med 0.899; med 0.921** | Inputs byte-identical for a third week; only `dashboard_updated_relative` changed (35 → 42 days). Elapsed time is not evidence about a fixed past quantity |
| Source corrections | B8b "corrected" to 923 confirmed cases; B9 read as a "0.83 ceiling" via 107/623; B3a "77 negative"; B5 via ECDC; B12 uncited | **B8b = 913** (last run's correction was wrong and is reverted); **B9 demoted to a direction-only signal** (the 107/623 ratio is unsupported); **B3a = 76 negative** (42+74+76 = 192); **B5 upgraded to Medley, *MMWR* 2020;69:14–19**, whose DRC probable definition is "Suspected case in a person who is dead and has an epidemiologic link to Ebola"; **B12 = Worden et al., *PLOS NTD* 2019;13(8):e0007512** | Every benchmark re-fetched and re-verified this run |

Direction of travel: **DRC's death ascertainment improved and its case ascertainment edged
down; Uganda unchanged.** The death undercount factor moved 1.33 → **1.31** and the case
factor 1.67 → **1.68**. The case-side result is the net of two genuinely opposing moves: a
higher ρ_d and a slightly lower p_obs would have lifted ρ_c to ~0.603, but a lower p_bench
(two new species-specific meta-analyses) and the window decomposition pulled it back below its
starting point. That is the honest reading: this week's *outbreak* news on the case side is
mildly good (the CFR excess is easing, the ledger is repaired, completeness indicators agree),
while this week's *benchmark* news is mildly bad, and the benchmark is the more influential
lever. Reporting a case-side improvement would have required ignoring the new literature; the
death-side improvement, by contrast, rests on five in-repo indicators all moving the same way.

---

## 9. Self-check

`scripts/underreporting_selfcheck_2026-09-08.py` — **283/283 checks pass**:

* header matches the schema exactly and contains **no `horizon` / `days_from_anchor` column**;
  12 rows, 6 per country, 3 per country × metric, 4 per quantity; `forecast_date = 2026-09-08`
  and the correct per-country anchor on every row; no duplicate country × metric × quantity;
* `reporting_rate ∈ (0,1]` with no median at 1.0; `underreporting_rate ∈ [0,1)`;
  `underreporting_factor ≥ 1` on every row;
* `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on all 12 rows;
* cross-quantity coherence for all four country × metric pairs: `underreporting_rate = 1 −
  reporting_rate` to ≤ 5e-4 and `underreporting_factor = 1/reporting_rate` to ≤ 5e-3, **with
  the tails flipped** (lo50 ↔ hi50, lo90 ↔ hi90);
* rates printed to exactly 3 dp and factors to exactly 2 dp;
* substantive orderings: deaths better ascertained than cases within each country; DRC worse
  than Uganda on both metrics; DRC's case 90% interval genuinely wide (> 0.25) and wider than
  its death interval; Uganda's death left tail fatter than its case left tail;
* **both anchors re-derived straight from `data/processed/`** — DRC 2026-09-05 = 6604 / 3175 /
  1548 / iso 851 with crude CFR 0.4808, resolved share 0.7152 and naive resolved CFR 0.6722,
  each cross-checked against `metadata['github']['files'][*]['latest_date']` and
  `['latest_value']`, asserted **not** to be a fallback-supplied date, and with the 09-05
  `insp_fallback` entry (SitRep n°114) asserted to carry `values == {}`; Uganda 2026-07-28 =
  20 / 2 / 18 recoveries / 3525 tested / 0 active contacts / 0 admissions / 15 imported /
  5 local, with 18 + 2 = 20 confirming full outcome resolution and the last new case on
  2026-06-21, **79** days before `forecast_date`;
* all three cumulative series asserted monotone; the two `parser_preferred_dates` asserted to
  carry the INSP values (08-08 cases 4294, 08-25 deaths 2744) rather than the mirror's;
* **the previous run's mechanical re-identification asserted value by value** — all 19 claims
  in `PRIOR_RUN_REIDENT` match the repository exactly, the three previously-unassignable
  values 634 / 749 / 777 are asserted to equal the isolation census on 08-12/13/14, and 08-30
  is asserted to be mirror-carried at 6100 cases / 2950 deaths with an isolation census of 814
  (so the discarded 39 was not that either);
* the diagnostics quoted in §4: u_T = 0.9531, cumulative cCFR = 0.5045, the 7/28-day case
  rates 80.4 and 82.5 per day asserted **flat** within 6/day and asserted **not** to satisfy
  last run's monotone deceleration, the 7-day incremental CFR 0.469 asserted **below** the
  cumulative crude 0.4808, the funnel ratio 12.88 d on 08-28 (a series-high census) easing to
  10.58 d at the anchor, the resolved share rising from 0.7046, and
  `suspected_cases_under_investigation` asserted still dark since 2026-08-04 (35 days);
* the implied corrected totals quoted in §4.6 and §5.2 re-derived from the CSV medians;
* the D1 identity ratio p_obs/p_bench = 0.5045/0.390 = 1.294, the realised ρ_d/ρ_c > 1, and
  the BDBV case-weighted pool 73/178 = 0.410 with p_bench asserted to sit between the
  meta-analytic 0.328 and that pool.

`underreporting_rate` and `underreporting_factor` are computed from the **rounded**
`reporting_rate` quantiles with the tails flipped, so the three rows agree exactly at the
printed precision.
