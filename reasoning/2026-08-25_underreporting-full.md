# Underreporting (ascertainment) nowcast — 2026 Bundibugyo Ebola outbreak

**forecast_date:** 2026-08-25
**Output CSV:** `forecasts/underreporting/2026-08-25_full.csv` (12 rows = 2 countries × 2 metrics × 3 quantities)
**Prior run:** `reasoning/2026-08-18_underreporting-full.md` / `forecasts/underreporting/2026-08-18_full.csv`
— used as a prior and explicitly revised (see §8), not copied.

This is a **present-state nowcast of the permanent undercount** — cases and deaths that will *never*
be captured by the confirmed-case ledger — keyed to `anchor_date`. It is **not** a late-reporting /
backfill estimate (counts that will arrive later), and **not** a +1..+4-week forecast of counts,
regime, or spillover.

---

## 1. Sources

### In-repository outbreak data (the only source of outbreak figures)

| File | Content used |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC national daily cumulative **confirmed cases / confirmed deaths / recovered / suspected cases / suspected deaths / suspected in isolation / suspected under investigation**, 2026-05-14 → **2026-08-22** |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance. Two layers: (i) the `INRB-UMIE/BDBV2026-Data` GitHub per-indicator CSVs mirroring the **INSP RDC** daily SitReps — **authoritative**, now running to **2026-08-20** for cases (5375), deaths (2557), recovered (1167) and suspected-in-isolation (737); (ii) `insp_gap_fallbacks` / `insp_fallback` HTML SitRep-grid scrapes filling the 13 dates the mirror still lacks, the newest being <https://insp.cd/sitrep-n0100-mvebdb-22-08-2026/> |
| `data/processed/outdated_INSP_reports.csv` | Superseded-SitRep ledger (3 entries, all ≤ 2026-07-02); no anchor-relevant report has been superseded |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda MoH dashboard snapshots for **2026-07-21** and **2026-07-28** |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new/cumulative confirmed cases, 2026-05-15 → 2026-07-28; **last new case 2026-06-21** |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | `dashboard_as_of_date = 2026-07-28`; `dashboard_updated_relative = "Updated 28 days ago"` (was "21 days ago" last run); `latest_cumulative_confirmed_cases = 20`; `latest_total_persons_tested = 3525` |

Both DRC (INSP/MoH SitRep, via the INRB mirror) and Uganda (national MoH dashboard) are
**national-authority** sources, so no aggregator reconciliation was required. The two countries'
latest reliable dates differ, so **anchors are per-country** (§3).
**No current-outbreak figure in this document comes from the web.** (A web search run for *methods*
returned incidental current-outbreak counts for this outbreak; they were deliberately discarded and
are nowhere in this analysis.)

### Cross-source reconciliation on a matching date (new, and it validates last run)

`2026-08-15` was a SitRep-grid **fallback** at the previous run (SitRep n°93 → 4945 / 2325 / 1040).
It is now carried by the **GitHub authoritative mirror** and reads **4945 / 2325 / 1040** — exact
agreement between the two provenance layers on a matching date. `2026-08-15` no longer appears in
`insp_gap_fallbacks`. This both confirms the mirror is faithful to the SitReps and retrospectively
validates the previous run's anchor and its deaths/recovered repair (see next).

### Data-quality repair: the SitRep-grid "column slot" problem — now solved mechanically

The grid scraper maps the indicator tiles it finds **positionally** into the leading column slots, so
whenever a scrape finds fewer tiles than the full set, the *labels* on that row are unreliable.
As written, the CSV's last two rows are impossible:

| date | as-written `…confirmed_cases` | as-written `…recovered_cases` | source |
|---|---|---|---|
| 2026-08-20 | **5375** | **1167** (deaths 2557, isolation 737) | GitHub mirror — authoritative |
| 2026-08-21 | 2606 | 5458 | SitRep n°99 grid scrape |
| 2026-08-22 | 2642 | 1200 | SitRep n°100 grid scrape (`insp_fallback`) |

Cumulative confirmed cases cannot fall 5375 → 2606, and cumulative recoveries cannot jump
1167 → 5458 → 1200.

Rather than hard-code a fix, `scripts/underreporting_cfr_deconv_2026-08-25.py` **re-identifies** every
fallback row's values mechanically, for the three monotone cumulative series only (C, D, R). A value
`v` at date `d` is *admissible* for series `k` iff `L_k ≤ v ≤ U_k`, where `L_k` is the most recent
already-established value of `k` and `U_k` is either the next established value after `d`, or — when
none exists — `L_k + (d − d_prev) × maxinc_k × 2`, with `maxinc_k` the largest per-day increment of
`k` over its preceding 21 days. An assignment is accepted **only when mutually unique** (the value is
admissible for exactly one series, and that series is admissible for exactly one value on the row).
Dates are processed chronologically, so 08-21's assignment anchors 08-22.
`national_suspected_cases_in_isolation` is a *prevalence* indicator, not a cumulative, and is never
re-identified — it is read only where the scrape itself labelled it.

Every ambiguous row resolves uniquely:

```
2026-07-12  ['1963','719','333']   -> C=1963, D=719,  R=333      (labels were already right)
2026-07-14  ['2073','796','377']   -> C=2073, D=796,  R=377
2026-07-21  ['2536','1033','506']  -> C=2536, D=1033, R=506
2026-07-24  ['3075','1354','556']  -> C=3075, D=1354, R=556
2026-08-06  ['53','5','3']         -> (none)                     <- parse artefact, discarded
2026-08-12  ['4665','2184','634']  -> C=4665, D=2184             <- 634 unassigned
2026-08-13  ['4727','2214','749']  -> C=4727, D=2214             <- 749 unassigned
2026-08-14  ['4843','2272','777']  -> C=4843, D=2272             <- 777 unassigned
2026-08-16  ['5021','1061']        -> C=5021, R=1061             (labels were already right)
2026-08-18  ['5208','2476']        -> C=5208, D=2476             <- labelled "recovered"
2026-08-21  ['5458','2606']        -> C=5458, D=2606             <- both labels wrong
2026-08-22  ['2642','1200']        -> D=2642, R=1200             <- no case value on this row
```

Three consequences worth stating:

1. **The 2026-08-06 row (5 / 53 / 3 / 4 / 2) is discarded by the rule itself**, not by a bespoke
   filter: no value is admissible for any cumulative series. These are new-in-24 h style numbers
   mis-parsed out of SitRep n°84.
2. **The previous run's manual deaths/recovered transposition repair for 08-12/13/14 is exactly
   reproduced** (D = 2184 / 2214 / 2272) by an independent mechanical rule. The residual values
   634 / 749 / 777 remain unassignable to any cumulative series and sit in the observed range of
   `suspected_cases_in_isolation` — consistent with last run's reading, but they are used for nothing.
3. **2026-08-22 carries no confirmed-case value at all.** The last date with a directly reported
   value for *both* metrics is 2026-08-21 (5458 / 2606).

### Method and benchmark sources (web — methods and benchmarks only, never current-outbreak counts)

Every source below was **fetched and verified this run**.

| # | Source | What is taken from it |
|---|---|---|
| M1 | Nishiura H. et al. 2009, *PLoS ONE* 4(8):e6852, delay-adjusted CFR, in the form implemented by the Epiverse-TRACE `cfr` package — <https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html> | `u_t = Σ_i Σ_j c_{i−j} f_j / Σ_i c_i`; cCFR = (D_t/C_t)/u_t |
| M2 | Russell T.W. et al. 2020, *BMC Medicine* — <https://pmc.ncbi.nlm.nih.gov/articles/PMC7577796/> | Verified quote: "the ratio of this baseline CFR to our estimate of the dCFR for a given country can be used to derive a crude estimate of the proportion of symptomatic cases that go unreported". This is the published form of the D1 route; their version fixes ρ_d = 1, mine generalises it to ρ_c = ρ_d·p_bench/p_obs |
| B1 | WHO Ebola Response Team, *NEJM* 2014;371:1481–95, Table 2 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC4235004/> | Verified: onset→hospitalisation **5.0 ± 4.7 d**; hospitalisation→**death 4.2 ± 6.4 d**; hospitalisation→**discharge 11.8 ± 6.1 d**; CFR among cases with definitive outcome **70.8% (95% CI 68.6–72.8)** |
| B2 | CEPI, *Bundibugyo Virus — What it is and what it is not* — <https://cepi.net/bundibugyo-virus-what-it-and-what-it-not> | Verified: "Previous Bundibugyo outbreaks have had case fatality rates of **between 30 percent and 50 percent**"; comparable lethality to Zaire ebolavirus |
| B3a | Wamala J.F. et al., *Emerg Infect Dis* 2010;16(7) (Uganda 2007 BDBV) — <https://wwwnc.cdc.gov/eid/article/16/7/09-1525_article> | Verified: "192 persons met the definition for suspected EHF. Of these, **42 (22%) were laboratory confirmed** … **74 (38%) remained probable**"; "**39 of the 116 persons with confirmed and probable EHF died (CFR 34%)**" |
| B3b | MacNeil A. et al., *Emerg Infect Dis* 2010;16(12) (Uganda 2007 BDBV) — <https://wwwnc.cdc.gov/eid/article/16/12/10-0627_article> | Verified: "**Fifty-six confirmed cases** … **43** of these were diagnosed on the basis of positive test results from **acute-phase** specimens"; "Of the 43 cases confirmed from acute-phase samples, **17 deaths** occurred, for a proportion of **40%**"; 26 convalescent-IgG positive, 13 of them also acute-positive |
| B3c | Kratz T. et al., *PLOS One* 2015 (2012 Isiro, DRC BDBV) — <https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0129333> | Verified: "**36 confirmed, 21 probable and 5 suspect cases, including 34 fatalities (CFR 54,8%)**"; ETC CFR **50.0%**; "CFR of community cases was 55.9%, i.e. **93.8% for probable** and **22.2% for confirmed** cases"; "Probable community cases included those who died and had been buried, **preventing further laboratory testing**" |
| B4 | WHO, *Ebola 2018-2020 North Kivu–Ituri* final tally — <https://www.who.int/emergencies/situations/Ebola-2019-drc-> | Verified: "Total of **3481 cases (3323 confirmed, 158 probable)**. Of these, **2299 people died** and **1162 survived**" → confirmed share of known deaths ≥ (2299−158)/2299 = **0.931** |
| B5 | WHO EVD case definition (via ECDC) — <https://www.ecdc.europa.eu/en/topics-z/ebola-disease/surveillance-and-updates/ebola-outbreak-democratic-republic-congo-and-3> | "Probable case … any **deceased** suspected case where it has not been possible to collect specimens" — a confirmed-only death ledger *structurally* excludes unswabbed community deaths |
| B6 | Dalziel B. et al., *PLoS NTD* 2018 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC5806896/> | Verified: Oct-2014 district reporting rates **W. Area Urban 0.68, W. Area Rural 0.55, Bo 0.33, Bombali 0.27**; prior literature **Gignoux 0.33, CDC 0.40, Scarpino 0.83**; "reporting rates **increased over the course of the epidemic in all districts**"; W. Area Urban **0.96 by 2015-01-05**; all districts **at or above 0.83 by 2015-03-30** |
| B7 | Meltzer M. et al., *MMWR Suppl* 2014;63(3) — <https://www.cdc.gov/mmwr/preview/mmwrhtml/su6303a1.htm> | Verified: "A correction factor of approximately **2.5** was calculated for Liberia" (modelled bed demand vs expert bed counts) → reporting rate 0.40 |
| B8 | Gignoux E. et al., *Emerg Infect Dis* 2015 (Montserrado capture–recapture) — <https://pmc.ncbi.nlm.nih.gov/articles/PMC4672419/> | Verified: **227** MOHSW + **99** ETU records, **25** overlapping; Chapman estimate **876 (95% CI 608–1143)** → reporting rate ≈ **0.26**; "at least **3-fold higher** than that reported" |
| B8b | Bulterys P. et al. (unilist capture–recapture on contact tracing), *Emerg Infect Dis* 2021;27(12) — <https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article> | Verified: DRC 2018–2020 Beni, **913 confirmed + 10 probable** case-patients, **74 181** contacts to trace; "contact tracing efforts identified almost all (n = 792, **99%**) of case-patients with any contacts but only half (n = 207, **48%**) of case-patients with infected contacts" |
| B9 | *J Infect Dis* 2022 (PREVAIL, Liberia) — <https://pmc.ncbi.nlm.nih.gov/articles/PMC10319948/> | Verified: of **1909** household contacts, **222 (12%)** infected and **107 (6%) had unrecognised EVD** → 107/623 ≈ **17%** of symptomatic contacts, an ≈0.83 ascertainment ceiling even inside a followed cohort |
| B10 | WHO Disease Outbreak News, 16 May 2019 (DRC EVD) — <https://www.who.int/emergencies/disease-outbreak-news/item/16-may-2019-ebola-drc-en> | Verified: "approximately **two-thirds (68%) of total deaths occurred outside of Ebola Treatment Centres**"; community death = "all EVD (confirmed and probable) cases who died outside of an ETC/TC … at home, as well as those who die within public/private hospitals and other health centres" |
| B11 | Bower H. / Glynn J., seroprevalence meta-analysis — <https://pmc.ncbi.nlm.nih.gov/articles/PMC5283061/> | Verified: "an overall estimate of seroprevalence in asymptomatic people with known case-contact of **3.3% (95% CI 2.4–4.4)**" — asymptomatic infection is **excluded** from the "true cases" target (§7.7) |
| B12 | *PLOS NTD* 2019, DRC North Kivu vaccination-impact projections — <https://journals.plos.org/plosntds/article?id=10.1371%2Fjournal.pntd.0007512> | Verified: "we estimated the proportion of reported cases (out of all known cases) in DRC to range from a low of **68%** to a high of **96%**, as extremes of the best known range of estimates" |
| **B13** | **Red Cross safe-and-dignified-burial (SDB) performance, eastern DRC 2018–2019 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC10696665/>** | **NEW this run.** Verified: "**14,624 dispatch alerts** were recorded … between 6 August 2018 and 10 October 2019"; "**99% were responded to**"; "**61% of SDBs were successful**, somewhat below target (80%)"; "**89%** of SDB responses were completed within 24 h"; "Collection of oral swabs was near target at **94% completion**" for community deaths; "**12.5% (1754/14,035)**" of alerts involved community or family non-acceptance; failures clustered during high-insecurity periods (Feb–May 2019) |

### Analysis scripts (this run)

| Script | Purpose |
|---|---|
| `scripts/underreporting_cfr_deconv_2026-08-25.py` | Mechanical column re-identification + Nishiura (M1) delay-adjusted CFR + convolution LS + joint deaths/recoveries Poisson MLE with a recovery-completeness nuisance + free-delay Poisson back-calculation + expanding-window drift + delay / post-mortem / κ sensitivity |
| `scripts/underreporting_mc_2026-08-25.py` | 400 000-draw Monte-Carlo synthesis (seed 20260825); anchors read back from `data/processed/`; CSV writer; p_bench / p_obs / D4 / confirmed-known sensitivity grid |
| `scripts/underreporting_selfcheck_2026-08-25.py` | **220** automated validity / coherence checks on the output CSV, including re-derivation of both anchors and a mechanical proof that the 08-21 re-identification is forced |

---

## 2. Countries included / excluded

* **DRC — INCLUDED.** Active, ongoing transmission, now running **flat rather than accelerating**.
  Confirmed cases rose **4727 → 5375** between 2026-08-13 and the anchor (**+648 = 92.6/day**);
  deaths **2214 → 2557** (+343 = **49.0/day**). All four windows now agree closely — 92.6 (7 d),
  91.7 (14 d), 84.3 (21 d), 85.8 (28 d) cases/day — a spread of 8.3/day, against a 22/day spread last
  run. The 105.1/day week that ended at the previous anchor was a local peak, not a new regime.
* **Uganda — INCLUDED**, with the caveat stated plainly. It is a genuine cross-border outbreak, **not**
  a medevac artefact: of 20 confirmed cases, **15 imported and 5 locally acquired**
  (`numerical_data_uganda_numerical_values.csv`), so autochthonous transmission did occur. But
  transmission is almost certainly **interrupted**: last new confirmed case **2026-06-21**, i.e.
  **37 days** before the Uganda anchor and **65 days** before `forecast_date` — more than 1.5× the
  42-day (two-incubation-period) rule — with `current_admissions = 0`,
  `active_contacts_under_follow_up = 0`, 821/831 contacts (98.8%) having completed 21-day follow-up,
  and all 20 outcomes resolved (18 recoveries + 2 deaths). The estimate therefore applies to Uganda's
  **cumulative outbreak totals**, not to ongoing incidence. No end-of-outbreak declaration appears in
  the repository, so Uganda is retained rather than dropped.
* **Excluded: none.** The repository contains no other country's series — in particular **no
  single-imported / medevac-only case record** — so no country had to be dropped on that ground.

---

## 3. Anchor

| Country | anchor_date | Anchor values (reported, **confirmed**) |
|---|---|---|
| **DRC** | **2026-08-20** | **5375 confirmed cases, 2557 confirmed deaths** (also 1167 recovered, 737 suspected cases in isolation) — all four from the GitHub authoritative mirror, no re-identification required |
| **Uganda** | **2026-07-28** | **20 confirmed cases, 2 confirmed deaths** (also 18 recoveries; 0 admissions; 0 active contacts; **3525 persons tested**; 604 alerts / 594 verified; 831 contacts listed / 821 completed; 5465 travellers screened; 15 imported / 5 local) — MoH dashboard |

**Why 2026-08-20 and not 2026-08-21/22 for DRC.** 08-20 is the last date on which the *authoritative*
per-indicator mirror carries **every** indicator with its own label — no inference of any kind. The
08-21 row (5458 cases / 2606 deaths) is reliable only after the re-identification of §1, and the
08-22 row carries **no case value at all**, so it cannot anchor a case estimate. The choice is
immaterial to the result: crude CFR is **0.4757** at 08-20 against **0.4775** at 08-21, a difference
of 0.0017. The repaired 08-21 and 08-22 values *are* used in the deconvolution series and as
corroborating trend evidence, just not as the anchor. The DRC anchor is 5 days before
`forecast_date`; Uganda's is 28 days before.

Derived anchor quantities (DRC): crude CFR **2557/5375 = 0.4757** (was 0.4702); outcome-resolved
share **(2557+1167)/5375 = 0.6928** (was 0.680); naive resolved CFR **2557/3724 = 0.6866** (was
0.691); pending investigations per confirmed case **13 393/3973 ≈ 3.37** (both from 2026-08-04, the
last date `suspected_cases_under_investigation` was populated).

---

## 4. DRC

### 4.1 Signal D1 — delay-adjusted CFR vs the BDBV benchmark (→ **cases**)

The reported crude CFR (0.476) is biased **down** because only 69.3% of confirmed cases have a
recorded outcome; the naive resolved CFR (0.687) is biased **up** because deaths resolve faster than
discharges. I deconvolved the repository's own daily series (re-identified as in §1, gaps linearly
interpolated, cumulatives monotone-enforced) against the B1 delay pmfs discretised as gammas:

| Estimator | Adjusted CFR among **ascertained** cases |
|---|---|
| Nishiura (M1), deaths-only, B1 central delays (u_T = **0.9375**) | **0.5074** |
| Joint deaths+recoveries Poisson MLE at κ̂ = **0.543** | **0.5074** |
| Poisson back-calculation, delay **estimated from the data**, full series | 0.511 |
| … mature series (from 2026-06-13) | 0.525 |
| … last 5 weeks (from 2026-07-02) | **0.538** |
| … last 3 weeks (from 2026-07-16) | 0.532 |
| … same joint MLE with κ fixed at 0.4 / 0.5 / 0.6 / 0.8 / 1.0 | 0.467 / 0.495 / 0.525 / 0.586 / 0.645 |
| Convolution LS, deaths only | 0.578 |
| Joint LS, no κ nuisance | 0.644 |
| Nishiura, faster confirm→outcome (2.5/4.0 d) | 0.493 |
| Nishiura, longer onset-basis delays (7.5/6.8 d) | 0.538 |
| Nishiura, slow delays (9.0/5.0 d) | 0.555 |
| Post-mortem-confirmation mixture (φ = 0.2 / 0.35 / 0.5) | 0.501 / 0.496 / 0.491 |

Three diagnostics matter this run.

1. **The expanding-window cCFR plateau has now held for five weekly readings and is flat, not
   rising:** 0.215 (06-03) → 0.299 (06-17) → 0.386 (07-08) → 0.426 (07-15) → 0.508 (07-22) →
   0.489 (07-29) → 0.490 (08-05) → 0.505 (08-12) → 0.508 (08-19) → **0.507 (08-20, anchor)**
   (0.510 at 08-22 post-anchor). The band is 0.489–0.508 and the last three readings differ by 0.003.
2. **The raw incremental CFR has tightened further and eased slightly.** Last 7/14/21/28 days:
   **0.529 / 0.544 / 0.548 / 0.520**, spread **0.028**, centre ≈0.535. Last run the same four windows
   read 0.556 / 0.558 / 0.527 / 0.536 (spread 0.031, centre ≈0.544). Recently-ledgered cases are
   still dying at well above the cumulative crude (0.476), so the "missing mild cases" signal is
   intact, but it is no longer strengthening.
3. **The free-delay back-calculation again drives the delay SD to its upper bound (30 d)** on every
   window, and the fitted mean delay collapses to the 0.30 d floor on the recent windows. The data
   want a far more dispersed case→death *reporting* delay than B1's clinical pmf supplies — i.e. a
   long backfill tail, not a clinical delay. Unchanged from last run: the assumed pmf is genuinely
   misspecified, which is why the delay sensitivity band (0.491–0.555) is propagated in full.

The nowcast target is the **cumulative** undercount, so the cumulative-ledger cCFR (0.507) is the
right centre and the recent incremental value (~0.535) is an upward pull, not a replacement.

→ **p_obs (delay-adjusted CFR among ascertained cases) = 0.513, 90% ≈ 0.425–0.600** (logit-normal,
sd 0.215). Nudged down from 0.515 and tightened from sd 0.222: the plateau has now held for five
weekly readings, the incremental band tightened from 0.031 to 0.028, and its centre eased from 0.544
to 0.535. The interval still covers the Nishiura/joint-MLE centre (0.507), the mature and late
back-calculations (0.525/0.538/0.532), the κ = 0.6–0.8 band, the post-mortem-mixture floor (0.491)
and the slow-delay ceiling (0.555).

Side finding: **κ̂ rose 0.535 → 0.543** and the outcome-resolved share **0.680 → 0.693** — a third
consecutive week of genuine outcome-data completeness gains.

**Benchmark p_bench** — the CFR that would be observed under complete ascertainment. **Applied
benchmark: pooled CFR of the two prior Bundibugyo-virus outbreaks from their primary investigations,
both re-verified this run:**

> Uganda 2007 (B3a Wamala, *EID* 2010;16(7)): **39 deaths / 116 confirmed+probable = 33.6%**
> DRC 2012 Isiro (B3c Kratz, *PLOS One* 2015): **34 deaths / 62 cases (36 confirmed + 21 probable + 5 suspect) = 54.8%**
> Pooled: **(39+34)/(116+62) = 73/178 = 0.410**

Corroborated by CEPI's 30–50% range (B2) and MacNeil's 40% among acute-confirmed 2007 cases (B3b).
Carried as **Beta(mean 0.400, sd 0.065)** → 90% **0.295–0.509**, essentially the full CEPI range. The
mean is shaded slightly *below* the pooled 0.410 because those historical ledgers were themselves
incomplete and their probable class was dominated by fatal community cases (B3c: probable community
CFR 93.8%), so the pooled figure leans high as an estimate of the CFR under *complete* ascertainment.
**Unchanged from last run.**

**Arithmetic.** With ρ the reporting rate, p_obs = (ρ_d/ρ_c)·p_true, so

> **ρ_c = ρ_d × p_bench / p_obs = ρ_d × 0.400/0.513 = 0.7797 · ρ_d.**

This is the M2 (Russell) identity generalised to imperfect death ascertainment. The **28.3%** CFR
excess over benchmark (0.513/0.400 = 1.283) is the direct arithmetic signature of missing **milder**
cases: a missed mild case removes a survivor from the denominator only, inflating the apparent CFR.
→ **D1 ρ_c = 0.576, 50% [0.491, 0.670], 90% [0.384, 0.823].**

### 4.2 Signal D2 — community deaths, unsafe burials, confirmed-only ledger (→ **deaths**)

ρ_d is built as (confirmed ÷ known deaths) × (known ÷ true deaths):

* **confirmed/known — Beta(mean 0.870, sd 0.066)**, revised **up** from 0.863 (sd 0.068).
  The reported column is `national_cumulative_confirmed_deaths`, and by B5 the "probable" class *is*
  the unswabbed-death class, so probable deaths are excluded by construction. Empirical anchors:

  | Anchor | Value | Basis |
  |---|---|---|
  | DRC 2018-20, modern & mature (B4) | **≥ 0.931** | at most 158 probable among 2299 deaths |
  | **NEW — DRC 2018-19 SDB swabbing (B13)** | **≈ 0.94** | "Collection of oral swabs was near target at **94% completion**" for community deaths; 99% of 14 624 dispatch alerts responded to |
  | Uganda 2007 BDBV (B3a+B3b) | **0.436** | 17 deaths among the 43 acute-confirmed, over 39 confirmed+probable deaths |
  | DRC 2012 Isiro BDBV (B3c) | **0.382** | ETC-confirmed 9/18 died + community-confirmed 4/18 died = 13, over 34 total fatalities |

  B13 is the first **direct, DRC-specific, mechanism-matched** measurement of the post-mortem
  swabbing leg, and it corroborates B4's 0.931 from an entirely different data source (burial
  operations records vs the outbreak case ledger). Two independent measurements of the same quantity
  in the same outbreak agreeing at 0.93–0.94 is a real strengthening of the upper anchor.
  **Why up this week:** last run cut 0.870 → 0.863 on two premises — *"incidence re-accelerated to
  105.1 cases/day"* and *"the pipeline columns have gone dark"*. **Both have reversed.** The ledger
  now runs at 92.6 cases/day (7 d) / 91.7 (14 d) — flat-to-down from the 105/day peak week — and
  deaths at 49.0/day against 58.4/day last run; and `suspected_cases_in_isolation` is reporting again
  (730 on 08-15, 782, 837, 737 on 08-20). Add the third consecutive week of completeness gains
  (κ̂ 0.535 → 0.543, resolved share 0.680 → 0.693) and B13, and reverting the cut is symmetric, not a
  ratchet. Held well **below** the 0.93 modern anchor because: the 2026 case load is **~18×** and the
  death load **~15×** the 2018-20 daily average (3481 cases / 2299 deaths over 694 days = 5.0
  cases/day and 3.3 deaths/day); the zone is insecure / M23-affected, and B13 explicitly found SDB
  failures clustering in high-insecurity periods; only 61% of SDBs met the full "successful"
  definition and 12.5% of alerts met community or family non-acceptance; and the ledger is
  confirmed-only.
* **known/true — Beta(mean 0.855, sd 0.075)**, shaded up from 0.850, sd unchanged.
  Deaths that never generate any alert at all: concealed or unsafe burials, distrust-driven
  avoidance, deaths in insecure/M23-affected zones. B10 shows **68%** of DRC EVD deaths occur outside
  ETCs, i.e. exactly where an alert is optional; B3c shows community BDBV deaths escaping testing
  carry a **93.8%** CFR, so they are real deaths rather than misclassification. The small upward
  shade reflects B13's evidence that a mature DRC response runs a very **broad** community-death
  alert net — 14 624 dispatch alerts against 2299 EVD deaths over the same outbreak, i.e. the net was
  cast far wider than EVD itself — plus the easing of the death load from 58.4 to 49.0/day. There is
  still **no in-repo measurement** of this quantity, so sd stays deliberately wide at 0.075.
* Product (mean ≈ 0.744) plus a logit-scale structural shock (sd 0.10) for model error →
  **ρ_d = 0.751, 50% [0.687, 0.808], 90% [0.586, 0.876].**

### 4.3 Signal D3 — testing/investigation backlog, harmonisation batches, contact-tracing gaps (widens both)

* **Pipeline visibility is partly restored.** `national_suspected_cases_in_isolation` has resumed
  reporting after going dark at 08-11: **570 (08-11) → 730 (08-15) → 782 (08-17) → 837 (08-19) →
  737 (08-20)**, against 674 on 08-04. The isolation census is *higher* than at the previous anchor
  and peaked at 837 before easing — the pipeline is carrying more suspects than a month ago, which
  cuts both ways (more suspects detected and held, but more pressure on sampling capacity). Being
  able to observe it at all is a reason to widen slightly *less* than last run.
  `national_suspected_cases_under_investigation` is **still dark since 2026-08-04** (13 393, ≈3.37
  pending investigations per confirmed case). Most alerts are non-EVD, but a nonzero fraction of that
  pool is lost **permanently** (abscondment, death and burial before sampling, loss to follow-up)
  rather than merely resolved late.
* **Contact-follow-up gap (B8b).** The best DRC-specific measurement of this mechanism is a unilist
  capture–recapture on the 2018–2020 outbreak: contact tracing detected **99%** of case-patients with
  any contacts but only **48%** (207 of an estimated 434) of case-patients whose contacts became
  infected. Even in an outbreak whose *overall* ascertainment was good, the contact-tracing arm alone
  missed roughly half of the transmission-relevant cases; those had to be recovered by alerts, ETC
  presentation or death investigation. At ~90 confirmed cases/day the case load per tracer is far
  higher here, which bounds how much credit the contact-tracing arm can be given and is a key reason
  ρ_c's 90% interval extends down to 0.42.
* **No direct capture–recapture is possible on the 2026 data.** The repository holds only aggregate
  national time series — no line list and no second, overlapping case list — so the Chapman/unilist
  estimators of B8 and B8b cannot be applied to this outbreak directly. They enter only as priors on
  the analogue route (D4), which is stated here so the method is not over-claimed.
* **The 2026-07-21 → 07-22 step** — cases 2536 → 2905 (+369, **+14.6%**) with deaths 1033 → 1269
  (+236, **+22.8%**), an implied **batch CFR of 0.640** — was a retrospective harmonisation of a
  death-heavy tranche. Most of that is *backfill* (out of scope here), but a batch that death-heavy
  is direct evidence that community deaths enter the ledger late, and that some never enter at all.
  It is also visible in the expanding-window cCFR as the 07-22 spike to 0.508.
* Recent incremental CFR (0.520–0.548 across all four windows, §4.1) is the same signal, now stable.
* D3/B8b otherwise **widen** intervals (the logit shocks in §4.5) rather than move medians. The
  structural shock is reduced 0.18 → **0.175** on the restored isolation visibility.

### 4.4 Signal D4 — analogue prior on EVD case reporting rate (→ **cases**)

Independent of the CFR route. Anchors: B8 capture–recapture 0.26 (227/876; cited as 0.33 by B6,
early-epidemic worst case); B7 CDC 0.40; B6 districts 0.27–0.68 in Oct-2014 rising to **≥0.83 in all
districts by March 2015**; Scarpino 0.83; B9's ≈0.83 ceiling even inside a followed contact cohort;
and B12's DRC-specific **0.68–0.96** for North Kivu 2018-19.

DRC 2026 is adjusted **upward** from the West-Africa early-epidemic mass (standing INRB/INSP EVD
surveillance and laboratory architecture, daily national SitReps, a large visible alert pipeline) but
**downward** from B12's DRC-2018-19 range, because the 2026 case load is ~18× the 2018-20 daily
average and the zone is insecure.

**Nudged 0.600 → 0.605** (sd 0.135 → 0.132). Last run held at 0.600 because B6's maturation effect
was observed *alongside a declining epidemic*, and DRC incidence was then at its highest sustained
level, so the co-justification had reversed. It has now **partly returned**: incidence has been flat
to slightly declining for two weeks, the response is ~14 weeks old, this is the third consecutive
week of rising outcome-resolution, and isolation-pipeline visibility is back. Only *partly*, so the
nudge is deliberately small — B6's districts reached ≥0.83 while incidence was collapsing, which is
not this situation. → **ρ_c^D4 ~ Beta(mean 0.605, sd 0.132)** → **0.611, 50% [0.515, 0.702],
90% [0.378, 0.813]**.

### 4.5 Combination (DRC)

400 000 Monte-Carlo draws, seed 20260825. ρ_d as in §4.2. For cases, D1 and D4 were averaged on the
logit scale with weights **0.60 (D1, the outbreak-specific signal) / 0.40 (D4, the analogue prior)**,
plus a logit-normal structural shock (sd 0.175) for benchmark / delay-pmf / model choice and the
D3+B8b widening; clipped at ≤0.97.

| Signal | median | 50% | 90% |
|---|---|---|---|
| D1 CFR-ratio ρ_c | 0.576 | 0.491 – 0.670 | 0.384 – 0.823 |
| D4 analogue ρ_c | 0.611 | 0.515 – 0.702 | 0.378 – 0.813 |
| **Combined ρ_c** | **0.595** | **0.523 – 0.669** | **0.424 – 0.780** |
| **ρ_d** | **0.751** | **0.687 – 0.808** | **0.586 – 0.876** |

**Non-circular cross-check.** Inverting the CFR identity through the *analogue* prior gives an
independent read on deaths: ρ_d = ρ_c^D4 × p_obs/p_bench → median **0.776**, against the D2
mechanistic build of **0.751**. Two routes built from disjoint evidence (D2 from probable-death
shares, the SDB swabbing rate and community-death benchmarks; D4 from external reporting-rate
studies propagated through this outbreak's own CFR) agree to within **0.025** — narrower than last
run's 0.032, because D2 moved up while p_obs eased. The gap is well inside ρ_d's 50% interval and is
carried as uncertainty. ρ_d in the CSV comes from **D2 alone**, so the primary path is not circular.

**Implied corrected totals (context only, not an output):** true cases ≈ **9 034**
(90% 6 888–12 675) vs 5375 reported; true deaths ≈ **3 405** (90% 2 920–4 363) vs 2557 reported.
Implied *true* crude CFR ≈ **0.383** (median of the ratio; 0.377 from the ratio of medians) against a
reported crude 0.476 — and 0.383 × (0.513/0.4757) = **0.413 ≈ p_bench** (pooled 0.410), confirming
internal coherence.

---

## 5. Uganda

### 5.1 Cases

* **The CFR route points the opposite way and is therefore not used as a multiplier.** All 20
  confirmed cases have resolved outcomes (18 recoveries + 2 deaths), so no delay adjustment is
  needed: **p_obs = 2/20 = 0.100** (Clopper–Pearson 95% CI **0.012–0.317**). Against p_bench = 0.400
  the ratio p_bench/p_obs = 4.0, and it stays above 1 even at the upper CI bound
  (0.400/0.317 = **1.26**). Uganda's CFR is also far below the 40% among acute-confirmed BDBV cases
  in Uganda 2007 (B3b) and the 33.6% for the whole 2007 outbreak (B3a). The CFR identity therefore
  provides **no evidence of case under-ascertainment** — it indicates Uganda captured mild cases
  and/or treated early — and is used as a qualitative upward signal only.
* **Surveillance-performance signals (all in-repo):** 594/604 alerts verified (**98.3%**); 821/831
  contacts completed 21-day follow-up (**98.8%**); 0 active contacts; 0 current admissions;
  5465 travellers screened; 15 imported / 5 locally acquired.
* **One concrete new datum, and it is a genuine informative negative.** `total_persons_tested` rose
  **2482 (2026-07-21) → 3525 (2026-07-28)** — **1043 additional persons tested with zero additional
  confirmed cases**, taking testing intensity to **3525/20 = 176 tests per confirmed case** (the
  previous run recorded 2482, i.e. 124/case). *Every other field in the two dashboard snapshots is
  identical.* A thousand negative tests inside the affected districts is real evidence against a
  large pool of undetected symptomatic cases.
* **Offsetting negatives.** (i) The dashboard has now been static for **28 days**
  (`dashboard_updated_relative = "Updated 28 days ago"`, up from "21 days ago"), so "no new cases"
  and "no new updates" remain observationally indistinguishable. (ii) DRC-side importation pressure
  stays high — ~90 confirmed cases/day across a border with 2105 recorded inbound travellers — into a
  country where 15 of 20 cases were imported from a setting whose own case ascertainment is ~0.60.
* **Residual risk:** mild or self-resolving cases that never presented would not show up in any of
  these metrics; B9's ~17% of symptomatic contacts with unrecognised EVD applies even to
  well-followed cohorts, implying an ≈0.83 ceiling on what contact follow-up alone can achieve.
* → **ρ_c ~ Beta(mean 0.880, sd 0.087)** → **median 0.899, 50% [0.834, 0.946], 90% [0.709, 0.984]**.
  Up **+0.005** on the 1043 negative tests, with sd held at 0.087 for the staleness. Deliberately
  **not** 1.0: near-perfect metrics constrain but do not prove complete ascertainment, and a
  dashboard frozen for four weeks is not the same as an actively confirmed zero. This is a small,
  evidence-backed move, not a continuation of the weekly elapsed-time ratchet the previous run
  correctly stopped — Uganda's undercount is a **permanent, May–June-phase quantity** (mild cases
  that never presented while transmission was live), and 58 → 65 days since the last case adds
  nothing to it.

### 5.2 Deaths

Death ascertainment *among known cases* is complete (all 20 outcomes recorded). Missed deaths can
therefore only come from entirely missed cases, and those are selected towards mild illness — a fatal
VHF in a district under declared-outbreak surveillance is very likely to generate one of the 604
alerts. Modelled explicitly:

```
missed_cases  = 20 × (1/ρ_c − 1)
CFR among missed cases                         ~ Beta(mean 0.20, sd 0.08)   # below the 0.40 BDBV benchmark: fatal cases alert
P(missed case's death still found post mortem) ~ Beta(mean 0.55, sd 0.15)
missed_deaths = missed_cases × CFR_missed × (1 − P_found)
ρ_d           = 2 / (2 + missed_deaths)
```

→ **ρ_d median 0.922, 50% [0.853, 0.963], 90% [0.702, 0.990]**. The median sits **above** the case
rate but with a **fatter left tail**: with only 2 reported deaths, a single missed death drops ρ_d to
0.67, which is what the 90% lower bound encodes.

**Implied corrected totals (context only):** true cases ≈ **22.2** (90% 20.3–28.2) vs 20 reported;
true deaths ≈ **2.2** (90% 2.0–2.8) vs 2 reported.

---

## 6. Why cases and deaths differ, and why the countries differ

* **Deaths are better ascertained than cases in both countries** (DRC 0.751 vs 0.595; Uganda 0.922 vs
  0.899). A death is a salient, alert-generating, burial-team-visible event actively sought by
  post-mortem swabbing — B13 measures that swabbing at **94% completion** in a mature DRC response —
  whereas a mild or atypical case that recovers at home never enters the system (B9). The elevated
  delay-adjusted CFR in DRC (0.513 against a 0.400 benchmark) **is** the arithmetic footprint of that
  asymmetry: the D1 identity forces ρ_d/ρ_c = p_obs/p_bench = 0.513/0.400 = **1.283**, which is not
  an assumption but a measurement from this outbreak's own ledger. The *realised* median ratio in the
  CSV is slightly smaller, 0.751/0.595 = **1.262**, because the combined ρ_c blends the D1 route
  (weight 0.60) with the D4 analogue prior (0.40) and a structural shock, and a median of ratios is
  not the ratio of medians. The two mechanisms are genuinely different: cases are lost mainly to
  **non-presentation** (mild illness, distrust, access, insecure zones), deaths mainly to
  **non-swabbing** (community death, burial before sampling, the confirmed-only ledger definition).
* **DRC is far worse ascertained than Uganda** on both metrics: ~90 confirmed cases/day into a system
  with ~3.4 pending investigations per confirmed case, ~68% of EVD deaths occurring outside ETCs,
  unsafe burials, insecure/M23-affected zones, a confirmed-only death ledger that structurally omits
  probable deaths (B5), a contact-tracing arm that even in a better-resourced DRC outbreak found only
  ~48% of transmission-relevant cases (B8b), and visible harmonisation batches. Uganda has 20
  cumulative cases, 176 tests per case, 98%+ alert verification and contact follow-up, and no case
  for 65 days.
* **Uganda's death gap is narrower than its case gap at the median but wider in the tail**, driven
  purely by small-number granularity (2 deaths).

---

## 7. Main uncertainties

1. **p_bench (BDBV expected CFR) remains the single most influential assumption** for DRC cases.
   Applied benchmark: **pooled primary-literature BDBV CFR 73/178 = 41.0%** (B3a Uganda 2007
   39/116 = 33.6%; B3c Isiro 2012 34/62 = 54.8%), carried as Beta(0.400, sd 0.065) spanning CEPI's
   0.30–0.50 (B2). Fixing p_bench and re-running the synthesis: p_bench = 0.30 → combined DRC ρ_c
   **0.508** (D1 route alone 0.437); 0.35 → **0.553**; 0.40 → **0.597**; 0.45 → **0.643**;
   0.50 → **0.690** (D1 alone 0.729). The whole CEPI range therefore moves the case reporting rate by
   roughly −0.09/+0.10 around the central 0.595, the D4 analogue prior damping the swing. Note the
   historical benchmark is itself a CFR among *ascertained* cases in earlier outbreaks, and B3a shows
   those ledgers were heavily incomplete (only 42 of 192 suspected cases were lab-positive in Uganda
   2007); if their probable class was skewed towards fatal community cases — B3c says exactly that,
   probable community CFR 93.8% — the benchmark is **inflated** and the true DRC ρ_c is **lower**
   than estimated here.
2. **The column re-identification (§1) is now mechanical, but it is still an inference.** It is
   forced in the sense that no other assignment keeps all three cumulative series monotone and within
   plausible daily increments, and it independently reproduces the previous run's manual repair for
   08-12/13/14. The 2026-08-20 **anchor row itself needs no re-identification at all** — it comes
   straight from the authoritative mirror with its own labels — which is the main reason 08-20 was
   preferred to 08-21/22 as the anchor. If the re-identification were wrong for 08-21/22 it would
   change trend diagnostics slightly but not the anchor or the estimate.
3. **Delay pmfs are Zaire-ebolavirus, West-Africa 2014 parameters (B1)** applied to a report-date
   (not onset-date) series for a different species in a different health system. The free-delay
   back-calculation again pushed the delay SD to its 30-day bound and the mean to its floor on the
   recent windows — the assumed pmf is genuinely misspecified. The mixture and sensitivity runs bound
   p_obs at 0.49–0.64 and that spread is propagated. Sensitivity: p_obs = 0.47 → ρ_c **0.628**;
   0.513 → **0.595**; 0.55 → **0.572**; 0.60 → **0.544**.
4. **The known/true death fraction for DRC has no in-repo measurement.** It rests on the qualitative
   two-thirds-community-deaths benchmark (B10), the probable-death shares from B4/B3a+b/B3c, and now
   B13's evidence of a broad alert net, with a deliberately wide Beta(0.855, 0.075). Sensitivity on
   the *other* leg: confirmed/known = 0.82 → ρ_d **0.706**; 0.87 → **0.751**; 0.93 → **0.806**.
5. **B13 is from a different virus, outbreak and scale.** Its 94% swab-completion rate is measured on
   community deaths that *reached the SDB system*, in Zaire-ebolavirus North Kivu at ~3.3 deaths/day.
   It says nothing about deaths that never alert, and its own caveats — only 61% of SDBs "successful",
   12.5% of alerts meeting non-acceptance, failures clustering in high-insecurity periods — are why
   confirmed/known is set at 0.870 rather than at the 0.93–0.94 the headline numbers would suggest.
6. **Pipeline visibility is only partly restored.** `suspected_cases_in_isolation` is reporting again
   (737 at the anchor), but `suspected_cases_under_investigation` has not been populated since
   2026-08-04 (13 393). The single indicator that best shows whether the testing backlog is growing
   or draining is still dark, which is why D3 widens rather than moves medians.
7. **Backfill vs permanent undercount are entangled in this ledger.** The 07-22 step (+369
   cases / +236 deaths, batch CFR 0.640), the plateau of the expanding-window cCFR, and the stable
   incremental CFR of 0.52–0.55 all show the system is still integrating death-heavy tranches. The
   medians may be conservative if a similar unintegrated pool exists at the anchor and part of it is
   never recovered.
8. **Definition of "true cases".** The target is *symptomatic* BDBV disease meeting the case
   definition. Asymptomatic / paucisymptomatic infection (B11: 3.3% seroprevalence in symptom-free
   contacts; 6% of contacts in B9) is deliberately excluded; including it would push both countries'
   case reporting rates lower.
9. **The D4 analogue prior mean (0.605) is a judgement call** anchored on studies from other
   outbreaks and other species. Sensitivity: D4 mean 0.50 → combined ρ_c **0.551**; 0.605 →
   **0.595**; 0.70 → **0.640**.
10. **No capture–recapture is possible on the 2026 data** (§4.3): the repository holds aggregate
    national series only, with no line list or second overlapping list. B8 and B8b therefore enter as
    external priors, not as estimators applied to this outbreak.
11. **Uganda's 2-death denominator** makes ρ_d fundamentally discrete; the continuous distribution
    used here smooths it. Uganda's `cfr_missed` (0.20) and `p_found` (0.55) priors are assumptions
    with no in-repo evidence.
12. **Uganda's dashboard has not advanced its as-of date since 2026-07-28** and its own metadata says
    it was last updated 28 days before the scrape. Interpreted as a genuine plateau (consistent with
    0 active contacts, 0 admissions and all outcomes resolved), but a stalled dashboard would look
    identical; reflected in the wide sd and in the very small size of the upward move.
13. **The DRC anchor is 5 days before `forecast_date` and Uganda's is 28 days before.** These are
    present-state estimates keyed to those anchors, not to 2026-08-25.

---

## 8. Material revisions vs the 2026-08-18 run

| Quantity | 2026-08-18 | 2026-08-25 | Why |
|---|---|---|---|
| DRC anchor | 2026-08-15 (4945 / 2325) | **2026-08-20 (5375 / 2557)** | GitHub authoritative mirror now runs to 08-20 with every indicator labelled; 08-21/22 need re-identification and 08-22 has no case value |
| Repair method | manual D/R transposition argument for 3 dates | **mechanical, mutually-unique admissibility test over all 13 fallback dates** | Reproduces last run's repair independently; also catches 08-18 (2476 = deaths, not recovered) and both new rows; discards the 08-06 artefact by the same rule |
| Cross-source check | none possible | **08-15 GitHub = SitRep n°93 exactly (4945/2325/1040)** | The date that was a grid scrape last run is now mirrored; the two layers agree, validating both |
| DRC incidence read | "105.1/day (7 d), highest of all windows" | **92.6 (7 d), 91.7 (14 d), 84.3 (21 d), 85.8 (28 d)** | The 105/day week was a local peak. Window spread fell 22 → 8.3 cases/day: flat, not accelerating. Deaths 58.4 → 49.0/day |
| DRC p_obs | 0.515 (sd 0.222) | **0.513 (sd 0.215)** | Nishiura 0.506 → 0.507; expanding-window plateau now five readings within 0.489–0.508 (last three within 0.003); incremental band tightened 0.031 → 0.028 and eased 0.544 → 0.535 |
| DRC ρ_d | 0.740 | **0.751** (+0.011) | confirmed/known 0.863 → **0.870** and known/true 0.850 → **0.855**. Last week's cut rested on re-acceleration + dark pipeline columns; both premises reversed. Plus **B13**, a new direct DRC measurement of post-mortem swabbing at 94%, corroborating B4's 0.931 |
| DRC ρ_c | 0.587 | **0.595** (+0.008) | Follows from a higher ρ_d and a slightly lower p_obs in the D1 route, plus the small D4 nudge |
| DRC D4 | 0.600, held | **0.605** (sd 0.132) | B6's maturation co-justification (declining incidence) has partly returned; nudge kept small because incidence is flat, not collapsing |
| D3 shock sd | 0.18 | **0.175** | `suspected_cases_in_isolation` is reporting again |
| Uganda ρ_c | 0.876 → med 0.894 | **0.880 → med 0.899** (+0.005) | One concrete new datum: persons tested 2482 → 3525 (+1043) with cases frozen at 20 = 176 tests/case. Offset by the dashboard now being 28 days stale |
| Uganda ρ_d | med 0.917 | **med 0.922** | Follows mechanically from ρ_c through the missed-death model |
| New benchmark | — | **B13 SDB performance, eastern DRC 2018-19** | First direct, DRC-specific, mechanism-matched measurement of the post-mortem swabbing leg of ρ_d |

Direction of travel: **DRC improved modestly on both metrics; Uganda improved marginally.** DRC's
case undercount factor moved 1.70 → **1.68** and its death undercount factor 1.35 → **1.33**. The
driver is not a change of method but that the newest week reverses last week's two central premises —
incidence did not keep accelerating (it has been flat at ~90/day for two weeks) and the surveillance
pipeline is visible again — reinforced by a new, directly mechanism-matched benchmark for death
ascertainment. The moves are small relative to the intervals, which is appropriate: nothing in a
single week's aggregate national series can justify a large revision to a cumulative undercount.

---

## 9. Self-check

`scripts/underreporting_selfcheck_2026-08-25.py` — **220/220 checks pass**:

* header matches the schema exactly and contains **no `horizon` / `days_from_anchor` column**;
  12 rows, 6 per country, 4 per quantity; `forecast_date = 2026-08-25` and the correct per-country
  anchor on every row;
* `reporting_rate ∈ (0,1]` with no median at 1.0; `underreporting_rate ∈ [0,1)`;
  `underreporting_factor ≥ 1` on every row;
* `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on all 12 rows;
* cross-quantity coherence for all four country × metric pairs: `underreporting_rate = 1 −
  reporting_rate` to ≤5e-4 and `underreporting_factor = 1/reporting_rate` to ≤5e-3, **with the tails
  flipped** (lo50 ↔ hi50, lo90 ↔ hi90);
* rates printed to exactly 3 dp and factors to exactly 2 dp;
* substantive orderings: deaths better ascertained than cases within each country; DRC worse than
  Uganda on both metrics; DRC's case 90% interval genuinely wide (>0.25); Uganda's death left tail
  fatter than its case left tail;
* **both anchors re-derived straight from `data/processed/`** — DRC 2026-08-20 = 5375 / 2557 / 1167
  with crude CFR 0.4757, Uganda 2026-07-28 = 20 / 2 / 18 recoveries / 3525 tested / 0 active contacts
  / 0 admissions, with 18 + 2 = 20 confirming full outcome resolution;
* all three repaired cumulative series asserted monotone;
* a **mechanical proof that the 08-21 re-identification is forced**: the as-written
  `national_cumulative_confirmed_cases` label on 2026-08-21 reads 2606, which is below the
  authoritative 08-20 value of 5375, so the as-written labels are impossible; the re-identified
  values 5458 / 2606 are asserted, along with 08-22 = deaths 2642 / recovered 1200 and **no** case
  value, 08-18 = deaths 2476, 08-12 = deaths 2184, and the discard of 2026-08-06;
* the **08-15 cross-source reconciliation** (4945 / 2325 / 1040 from the mirror, matching last run's
  SitRep n°93 grid scrape);
* the implied corrected totals quoted in §4.5 re-derived from the CSV medians.

`underreporting_rate` and `underreporting_factor` are computed from the **rounded** `reporting_rate`
quantiles with the tails flipped, so the three rows agree exactly at the printed precision.
