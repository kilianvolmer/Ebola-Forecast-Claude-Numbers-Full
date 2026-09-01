# Underreporting (ascertainment) nowcast — 2026 Bundibugyo Ebola outbreak

**forecast_date:** 2026-09-01
**Output CSV:** `forecasts/underreporting/2026-09-01_full.csv` (12 rows = 2 countries × 2 metrics × 3 quantities)
**Prior run:** `reasoning/2026-08-25_underreporting-full.md` / `forecasts/underreporting/2026-08-25_full.csv`
— used as a prior and explicitly revised (see §8), not copied.

This is a **present-state nowcast of the permanent undercount** — cases and deaths that will
*never* be captured by the confirmed-case ledger — keyed to `anchor_date`. It is **not** a
late-reporting / backfill estimate (counts that will arrive later), and **not** a +1..+4-week
forecast of counts, regime, or spillover.

---

## 1. Sources

### In-repository outbreak data (the only source of outbreak figures)

| File | Content used |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC national daily cumulative **confirmed cases / confirmed deaths / recovered / suspected cases / suspected deaths / suspected in isolation / suspected under investigation**, 2026-05-14 → **2026-08-30** (99 report rows) |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance. Two layers: (i) the `INRB-UMIE/BDBV2026-Data` GitHub per-indicator CSVs mirroring the **INSP RDC** daily SitReps — **authoritative**, now running to **2026-08-28** for cases (**5945**), deaths (**2862**), recovered (**1327**) and suspected-in-isolation (**896**); (ii) `insp_gap_fallbacks` / `insp_fallback` HTML SitRep-grid scrapes filling the 16 dates the mirror still lacks, the newest being SitRep n°108, <https://insp.cd/sitrep-n108-mvebdb-30-08-2026/> |
| `data/processed/outdated_INSP_reports.csv` | Superseded-SitRep ledger (3 entries, all ≤ 2026-07-02); no anchor-relevant report has been superseded |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda MoH dashboard snapshots for **2026-07-21** and **2026-07-28** |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new/cumulative confirmed cases, 2026-05-15 → 2026-07-28; **last new case 2026-06-21** |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | `dashboard_as_of_date = 2026-07-28`; `dashboard_updated_relative = "Updated 35 days ago"` (was "28 days ago" last run); `latest_cumulative_confirmed_cases = 20`; `latest_total_persons_tested = 3525` |

Both DRC (INSP/MoH SitRep, via the INRB mirror) and Uganda (national MoH dashboard) are
**national-authority** sources, so no aggregator reconciliation was required. The two
countries' latest reliable dates differ, so **anchors are per-country** (§3).
**No current-outbreak figure in this document comes from the web.** Web use was confined
to *methods and benchmarks* (§1.4), every one of which was re-fetched and re-verified this
run.

### 1.2 Cross-source reconciliation on a matching date — and it validates last run

`2026-08-22` was a SitRep-grid **fallback** at the previous run. The mechanical
re-identification then assigned it `deaths = 2642`, `recovered = 1200`, and **no case
value** (the scrape had found only two tiles). It is now carried by the **authoritative
GitHub mirror**, which reads:

| date | cases | deaths | recovered | isolation |
|---|---|---|---|---|
| 2026-08-22 (mirror, this run) | **5514** | **2642** | **1200** | 808 |
| 2026-08-22 (re-identified last run) | *(none — correctly declined)* | **2642** | **1200** | — |

Both re-identified values match **exactly**, the rule correctly refused to invent a case
value, and the mirror now supplies it (5514). This is the second consecutive week in which
a date that was a grid scrape has been superseded by the mirror and agreed with it exactly
(last run: 2026-08-15 → 4945 / 2325 / 1040). It is direct evidence that the repair rule is
faithful rather than merely self-consistent.

### 1.3 Data-quality repair: the SitRep-grid "column slot" problem

**This is the garbling the run brief flags** (e.g. the 2026-08-30 row showing 39 in the
cases column and 6100 in the recovered column). Its cause is visible in the metadata: when
the HTML grid scraper finds **fewer indicator tiles than the full set**, it maps the values
it did find **positionally** into the leading column slots, so the *labels* on those rows
are unreliable. As written, several rows are arithmetically impossible (cumulative
confirmed cases falling 5945 → 39; cumulative recoveries jumping 1327 → 6100).

`scripts/underreporting_cfr_deconv_2026-09-01.py` **re-identifies** every fallback row's
values mechanically rather than hard-coding a fix, for the three monotone cumulative series
only (C, D, R). A value `v` at date `d` is *admissible* for series `k` iff `L_k ≤ v ≤ U_k`,
where `L_k` is the most recent already-established value of `k` and `U_k` is either the next
established value after `d`, or — when none exists — `L_k + (d − d_prev) × maxinc_k × 2`,
with `maxinc_k` the largest per-day increment of `k` over its preceding 21 days. An
assignment is accepted **only when mutually unique** (the value is admissible for exactly
one series, and that series is admissible for exactly one value on the row). Dates are
processed chronologically. `national_suspected_cases_in_isolation` is a *prevalence*
indicator, not a cumulative, and is never re-identified — it is read only where the scrape
itself labelled it.

All 16 fallback rows resolve without ambiguity:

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
2026-08-23  ['2680','1215']        -> D=2680, R=1215             <- no case value on this row
2026-08-27  ['2824','1318']        -> D=2824, R=1318             <- no case value on this row
2026-08-29  ['2911','1366']        -> D=2911, R=1366             <- no case value on this row
2026-08-30  ['6100','39']          -> C=6100                     <- 39 unassigned
```

Treatment of the specific rows the brief names, and their consequences:

1. **2026-08-30 (`39` in cases, `6100` in recovered).** `6100` is admissible for the case
   series only (mirror value 5945 on 08-28; two days at ≤ 2× the 21-day maximum daily
   increment allows up to ≈6633) and for nothing else — cumulative deaths would have to
   more than double and recoveries more than quadruple. `39` is **below the running total
   of every cumulative series** and is admissible for nothing; it is discarded by the rule,
   not by a bespoke filter. Its magnitude is consistent with a new-in-24 h figure
   mis-parsed out of SitRep n°108, but nothing in the repository pins that down, so it is
   used for nothing.
2. **2026-08-21 (`2606` in cases, `5458` in recovered).** Both labels are wrong. 5458 is
   now bracketed by the mirror on both sides (5375 on 08-20, 5514 on 08-22) and 2606 by
   (2557, 2642): the assignment is arithmetically forced.
3. **2026-08-23 / 08-27 / 08-29** carry a death and a recovery value but **no case value**.
   They cannot anchor a case estimate.
4. **2026-08-06** (`5 / 53 / 3 / 4 / 2`) is discarded in its entirety by the same rule.
   New this run, its `suspected_cases_in_isolation` reading (`2`) is dropped with it,
   instead of being left to distort the isolation prevalence series — a value of 2 against
   a series that otherwise runs 570–896 was an obvious artefact of the same mis-parse.
5. The residual values **634 / 749 / 777** on 08-12/13/14 remain unassignable to any
   cumulative series and sit inside the observed range of `suspected_cases_in_isolation`;
   they are used for nothing.

**The anchor row itself needs no re-identification of any kind** — 2026-08-28 comes
straight from the authoritative mirror with all four indicators carrying their own labels.
That is the main reason it was preferred to 08-29/08-30 (§3).

### 1.4 Method and benchmark sources (web — methods and benchmarks only, never current-outbreak counts)

Every source below was **fetched and verified this run**; quotes are verbatim.

| # | Source | What is taken from it |
|---|---|---|
| M1 | Nishiura H., Klinkenberg D., Roberts M., Heesterbeek J.A.P. 2009, *PLoS ONE* 4(8):e6852, delay-adjusted CFR, in the form implemented by the Epiverse-TRACE `cfr` package — <https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html> | `u_t = Σ_i Σ_j c_{i−j} f_j / Σ_i c_i`; cCFR = (D_t/C_t)/u_t |
| M2 | Russell T.W., Golding N., Hellewell J., et al. 2020, *BMC Medicine* 18:332 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC7577796/> | Verified quote: "The ratio of this baseline CFR to our estimate of the dCFR for a given country can be used to derive a crude estimate of the proportion of symptomatic cases that go unreported for this country." Their version fixes ρ_d = 1; generalised here to ρ_c = ρ_d·p_bench/p_obs |
| M3 | **NEW this run.** Jarvis C.I., Gimma A., Finger F., et al. 2022, *PLOS Comput Biol* 18(5):e1008800 — <https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1008800> | Reporting estimator `π̂ = n_k/(n_k + n_u)` from transmission-chain data, "originally developed for the response to Ebola in Eastern Democratic Republic of the Congo (DRC), 2018–2020". **Cited as a method that could NOT be applied** (§4.3): its results are "entirely from simulated outbreaks", and it needs case-investigation data on known infectors, which the repository does not hold |
| B1 | WHO Ebola Response Team, *NEJM* 2014;371:1481–95 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC4235004/> | Verified: onset→hospitalisation **5.0 ± 4.7 d**; hospitalisation→**death 4.2 ± 6.4 d**; hospitalisation→**discharge 11.8 ± 6.1 d**; CFR among cases with definitive outcome **70.8% (95% CI 68.6–72.8)**. Also, verified verbatim, the mechanism statement: "The true numbers of cases and deaths are certainly higher. There are numerous reports of symptomatic persons evading diagnosis and treatment, of laboratory diagnoses that have not been included in national databases, and of persons with suspected EVD who were buried without a diagnosis having been made." |
| B2 | CEPI, *Bundibugyo Virus — What it is and what it is not* — <https://cepi.net/bundibugyo-virus-what-it-and-what-it-not> | Verified: "Previous Bundibugyo outbreaks have had case fatality rates of **between 30 percent and 50 percent**" |
| B3a | Wamala J.F. et al., *Emerg Infect Dis* 2010;16(7) (Uganda 2007 BDBV) — <https://wwwnc.cdc.gov/eid/article/16/7/09-1525_article> | Verified: "192 suspected cases, of which **42 (22%) were laboratory positive** for the novel species; **74 (38%) were probable**, and 77 (40%) were negative"; "Overall, **39 of the 116 persons with confirmed and probable EHF died (CFR 34%)**" |
| B3b | MacNeil A. et al., *Emerg Infect Dis* 2010;16(12) (Uganda 2007 BDBV) — <https://wwwnc.cdc.gov/eid/article/16/12/10-0627_article> | 56 confirmed cases, 43 diagnosed from acute-phase specimens, **17 deaths among those 43 (40%)** |
| B3c | Kratz T. et al., *PLOS One* 2015 (2012 Isiro, DRC BDBV) — <https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0129333> | Verified: "**36 confirmed, 21 probable and 5 suspect cases, including 34 fatalities (CFR 54,8%)**"; "The CFR for community cases was 55.9%, i.e. **93.8% for probable** and **22.2% for confirmed** cases"; "Probable community cases included those who died and had been buried, **preventing further laboratory testing**" |
| B4 | WHO, *Ebola 2018-2020 North Kivu–Ituri* final tally — <https://www.who.int/emergencies/situations/Ebola-2019-drc-> | Verified: "Total of **3481 cases (3323 confirmed, 158 probable)**. Of these, **2299 people died** and **1162 survived**" → confirmed share of known deaths ≥ (2299−158)/2299 = **0.931** |
| B5 | WHO EVD case definition (via ECDC) — <https://www.ecdc.europa.eu/en/topics-z/ebola-disease/surveillance-and-updates/ebola-outbreak-democratic-republic-congo-and-3> | "Probable case … any **deceased** suspected case where it has not been possible to collect specimens" — a confirmed-only death ledger *structurally* excludes unswabbed community deaths |
| B6 | Dalziel B.D. et al., *PLoS NTD* 2018;12(1):e0006161 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC5806896/> | Verified: 2014-10-20 district reporting rates **W. Area Urban 0.68, W. Area Rural 0.55, Bo 0.33, Bombali 0.27**; prior literature **Gignoux 0.33, CDC 0.40, Scarpino 0.83**; "Reporting rates **increased over the course of the epidemic in all districts** in the data, so that by March 30, 2015, reporting rates in all districts were estimated to be at or above Scarpino et al.'s estimate of **0.83**"; W. Area Urban **0.96** by early January 2015, while Bo and Bombali "remained close to their initial values" |
| B7 | Meltzer M. et al., *MMWR Suppl* 2014;63(3) — <https://www.cdc.gov/mmwr/preview/mmwrhtml/su6303a1.htm> | Correction factor ≈ **2.5** for Liberia → reporting rate 0.40 |
| B8 | Gignoux E. et al., *Emerg Infect Dis* 2015 (Montserrado capture–recapture) — <https://pmc.ncbi.nlm.nih.gov/articles/PMC4672419/> | 227 MOHSW + 99 ETU records, 25 overlapping; Chapman estimate **876 (95% CI 608–1143)** → reporting rate ≈ **0.26** |
| B8b | **Corrected attribution this run.** Polonsky J.A., Böhning D., Keita M., et al., *Emerg Infect Dis* 2021;27(12):3063–3072 — <https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article> | Verified: DRC 2018–2020, "**923 confirmed and 10 probable** EVD case-patients", **74 181 contacts to trace**; contact tracing "identified almost all (n = 792, **99%**) of case-patients with any contacts but only half (n = 207, **48%**) of case-patients with infected contacts". *(The previous run attributed this to "Bulterys P. et al." with 913 confirmed cases; both the authorship and the count are corrected here.)* |
| B9 | *J Infect Dis* 2022 (PREVAIL, Liberia) — <https://pmc.ncbi.nlm.nih.gov/articles/PMC10319948/> | Of 1909 household contacts, 222 (12%) infected and **107 (6%) had unrecognised EVD** → 107/623 ≈ **17%** of symptomatic contacts, an ≈0.83 ascertainment ceiling inside a followed cohort |
| B10 | WHO Disease Outbreak News, 16 May 2019 (DRC EVD) — <https://www.who.int/emergencies/disease-outbreak-news/item/16-may-2019-ebola-drc-en> | Verified: "Of the total deaths (1147) currently listed in surveillance systems, approximately **two thirds (68%) occurred outside of ETCs**"; community death = cases "who died outside of an ETC/TC … at home, as well as those who die within public/private hospitals and other health centres" |
| B11 | Bower H. / Glynn J., seroprevalence meta-analysis — <https://pmc.ncbi.nlm.nih.gov/articles/PMC5283061/> | Seroprevalence in asymptomatic known case-contacts **3.3% (95% CI 2.4–4.4)** — asymptomatic infection is **excluded** from the "true cases" target (§7.8) |
| B12 | *PLOS NTD* 2019, DRC North Kivu vaccination-impact projections — <https://journals.plos.org/plosntds/article?id=10.1371%2Fjournal.pntd.0007512> | Verified: "we estimated the proportion of reported cases (out of all known cases) in DRC to range from a low of **68%** to a high of **96%**" |
| B13 | **Attribution completed this run.** Warsame A., Eamer G., Kai A., et al., *BMC Medicine* 2023;21:484 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC10696665/> | Verified: "A total of **14,624 dispatch alerts** were recorded in the Red Cross SDB database between 6 August 2018 and 10 October 2019"; "**99% were responded to**", "**89% within 24 h**"; "**61% of SDBs were successful**, somewhat below target (80%)" overall but **90.5%** for confirmed cases; oral-swab collection **93.6%** complete for community deaths; "**12.5% (1754/14,035)**" of alerts involved community and/or family non-acceptance; performance declined markedly **February–May 2019** amid "high-profile killings of EVD responders" and "attacks against treatment centres" |

### 1.5 Analysis scripts (this run)

| Script | Purpose |
|---|---|
| `scripts/underreporting_cfr_deconv_2026-09-01.py` | Mechanical column re-identification + Nishiura (M1) delay-adjusted CFR + convolution LS + joint deaths/recoveries Poisson MLE with a recovery-completeness nuisance + free-delay Poisson back-calculation + expanding-window drift + delay / post-mortem / κ sensitivity + **new: the confirmation-funnel diagnostic** |
| `scripts/underreporting_mc_2026-09-01.py` | 400 000-draw Monte-Carlo synthesis (seed 20260901); anchors read back from `data/processed/`; CSV writer; p_bench / p_obs / D4 / confirmed-known / known-true sensitivity grid |
| `scripts/underreporting_selfcheck_2026-09-01.py` | **263** automated validity / coherence checks on the output CSV, including re-derivation of both anchors, a mechanical proof that the 08-21 and 08-30 re-identifications are forced, and the 08-22 cross-source reconciliation |

---

## 2. Countries included / excluded

* **DRC — INCLUDED.** Active, ongoing transmission, and now **decelerating** rather than
  flat. Confirmed cases rose 5458 → 5945 in the seven days to the anchor (**+487 =
  69.6/day**) and deaths 2606 → 2862 (**+256 = 36.6/day**). The four windows are now
  monotonically ordered — **69.6 (7 d) < 78.7 (14 d) < 85.5 (21 d)**, with 81.1 over 28 d —
  i.e. the most recent week is the slowest of the outbreak's last month, against a
  flat 92.6/91.7/84.3/85.8 pattern last run. Week-on-week: 85.6 → 68.0 → 99.0 → 87.9 →
  **69.6** cases/day. The post-anchor repaired points (6100 cases on 08-30, 2911 deaths on
  08-29) are consistent with that.
* **Uganda — INCLUDED**, with the caveat stated plainly. It is a genuine cross-border
  outbreak, **not** a medevac artefact: of 20 confirmed cases, **15 imported and 5 locally
  acquired** (`numerical_data_uganda_numerical_values.csv`), so autochthonous transmission
  did occur. But transmission is almost certainly **interrupted**: last new confirmed case
  **2026-06-21**, i.e. **37 days** before the Uganda anchor and **72 days** before
  `forecast_date` — more than 1.7× the 42-day (two-incubation-period) rule — with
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
| **DRC** | **2026-08-28** | **5945 confirmed cases, 2862 confirmed deaths** (also 1327 recovered, **896** suspected cases in isolation) — all four from the GitHub authoritative mirror, no re-identification required |
| **Uganda** | **2026-07-28** | **20 confirmed cases, 2 confirmed deaths** (also 18 recoveries; 0 admissions; 0 active contacts; **3525 persons tested**; 604 alerts / 594 verified; 831 contacts listed / 821 completed; 5465 travellers screened; 15 imported / 5 local) — MoH dashboard |

**Why 2026-08-28 and not 08-29 or 08-30 for DRC.** 08-28 is the last date on which the
*authoritative* mirror carries every indicator with its own label — no inference of any
kind. 08-29 carries a death value (2911) and a recovery value (1366) but **no case value**;
08-30 carries a case value (6100, after re-identification) but **no death value**. Neither
can anchor a joint case-and-death estimate. The choice is immaterial to the result: crude
CFR is **0.4814** at the anchor against **0.4772** using the 08-30 case value with the
08-29 death value. The repaired 08-29/08-30 values *are* used in the deconvolution series
and as corroborating trend evidence, just not as the anchor. The DRC anchor is 4 days
before `forecast_date`; Uganda's is 35 days before.

Derived anchor quantities (DRC): crude CFR **2862/5945 = 0.4814** (was 0.4757);
outcome-resolved share **(2862+1327)/5945 = 0.7046** (was 0.6928); naive resolved CFR
**2862/4189 = 0.6832** (was 0.6866); pending investigations per confirmed case
**13 393/3973 ≈ 3.37** (both from 2026-08-04, the last date
`suspected_cases_under_investigation` was populated).

---

## 4. DRC

### 4.1 Signal D1 — delay-adjusted CFR vs the BDBV benchmark (→ **cases**)

The reported crude CFR (0.481) is biased **down** because only 70.5% of confirmed cases
have a recorded outcome; the naive resolved CFR (0.683) is biased **up** because deaths
resolve faster than discharges. I deconvolved the repository's own daily series
(re-identified as in §1.3, gaps linearly interpolated, cumulatives monotone-enforced)
against the B1 delay pmfs discretised as gammas:

| Estimator | Adjusted CFR among **ascertained** cases |
|---|---|
| Nishiura (M1), deaths-only, B1 central delays (u_T = **0.9506**) | **0.5064** |
| Joint deaths+recoveries Poisson MLE at κ̂ = **0.531** | **0.5064** |
| Poisson back-calculation, delay **estimated from the data**, full series | 0.515 |
| … mature series (from 2026-06-13) | 0.529 |
| … last 8 weeks (from 2026-07-10) | 0.538 |
| … last 6 weeks (from 2026-07-24) | 0.534 |
| … last 4 weeks (from 2026-08-07) | **0.542** |
| … same joint MLE with κ fixed at 0.4 / 0.5 / 0.6 / 0.8 / 1.0 | 0.468 / 0.497 / 0.528 / 0.591 / 0.651 |
| Convolution LS, deaths only | 0.569 |
| Joint LS, no κ nuisance | 0.645 |
| Nishiura, faster confirm→outcome (2.5/4.0 d) | 0.495 |
| Nishiura, longer onset-basis delays (7.5/6.8 d) | 0.530 |
| Nishiura, slow delays (9.0/5.0 d) | 0.540 |
| Post-mortem-confirmation mixture (φ = 0.2 / 0.35 / 0.5) | 0.501 / 0.497 / 0.494 |

Three diagnostics matter this run.

1. **The expanding-window cCFR plateau has now held for six weekly readings and is easing
   at the tail:** 0.215 (06-03) → 0.299 (06-17) → 0.386 (07-08) → 0.426 (07-15) →
   0.508 (07-22) → 0.489 (07-29) → 0.490 (08-05) → 0.505 (08-12) → 0.508 (08-19) →
   0.507 (08-26) → **0.506 (08-28, anchor)** → 0.501 (08-30, post-anchor). The band is
   0.489–0.508, the last four readings differ by 0.003, and the direction has turned very
   slightly down.
2. **The raw incremental CFR has tightened again and is falling.** Last 7/14/21/28 days:
   **0.526 / 0.535 / 0.543 / 0.546**, spread **0.020** (was 0.028), and now monotone in
   window length — the shorter the window, the lower the CFR. Week-on-week the incremental
   CFR has fallen three weeks running: 0.559 → 0.555 → 0.543 → **0.526**. Recently
   ledgered cases are still dying at above the cumulative crude (0.481), so the "missing
   mild cases" signal is intact, but it is now **weakening**, not merely stable.
3. **The free-delay back-calculation converged for the first time on the recent window.**
   On the full/mature/8-week/6-week windows it again drives the delay SD to its 30-day
   bound (a long backfill tail, not a clinical delay), but on the **last 4 weeks** it
   settled at an identified mean 0.53 d / sd 0.50 d with θ = 0.542 — i.e. over the most
   recent month, deaths and cases are entering the ledger essentially contemporaneously.
   That slightly reduces (without removing) the delay-misspecification worry, so the
   sensitivity band 0.494–0.569 is still propagated in full.

The nowcast target is the **cumulative** undercount, so the cumulative-ledger cCFR (0.506)
is the right centre and the recent incremental value (~0.535) is an upward pull, not a
replacement.

→ **p_obs (delay-adjusted CFR among ascertained cases) = 0.511, 90% ≈ 0.424–0.597**
(logit-normal, sd 0.212). Nudged down from 0.513 and tightened from sd 0.215: the Nishiura
centre eased 0.5074 → 0.5064, the plateau has now held six readings and turned down, the
incremental band tightened 0.028 → 0.020 with three consecutive weekly declines, and the
4-week back-calculation is identified for the first time. The interval still covers the
Nishiura/joint-MLE centre (0.506), the back-calculations (0.515–0.542), the κ = 0.6–0.8
band, the post-mortem-mixture floor (0.494) and the slow-delay ceiling (0.540).

Side finding: the **outcome-resolved share rose again, 0.693 → 0.705** — a fourth
consecutive week of gains — but **κ̂ fell 0.543 → 0.531**. Recorded outcomes are becoming
more complete overall while the *recovery* column specifically lags the death column
slightly more than a week ago. Both are small and they partly offset; neither is given
weight beyond the κ sensitivity row above.

**Benchmark p_bench** — the CFR that would be observed under complete ascertainment.
**Applied benchmark: pooled CFR of the two prior Bundibugyo-virus outbreaks from their
primary investigations, both re-verified this run:**

> Uganda 2007 (B3a Wamala, *EID* 2010;16(7)): **39 deaths / 116 confirmed+probable = 33.6%**
> DRC 2012 Isiro (B3c Kratz, *PLOS One* 2015): **34 deaths / 62 cases (36 confirmed + 21 probable + 5 suspect) = 54.8%**
> Pooled: **(39+34)/(116+62) = 73/178 = 0.410**

Corroborated by CEPI's 30–50% range (B2) and MacNeil's 40% among acute-confirmed 2007 cases
(B3b). Carried as **Beta(mean 0.400, sd 0.065)** → 90% **0.295–0.509**, essentially the full
CEPI range. The mean is shaded slightly *below* the pooled 0.410 because those historical
ledgers were themselves incomplete and their probable class was dominated by fatal community
cases (B3c: probable community CFR 93.8%), so the pooled figure leans high as an estimate of
the CFR under *complete* ascertainment. **Unchanged from the previous two runs.**

**Arithmetic.** With ρ the reporting rate, p_obs = (ρ_d/ρ_c)·p_true, so

> **ρ_c = ρ_d × p_bench / p_obs = ρ_d × 0.400/0.511 = 0.7828 · ρ_d = 0.7828 × 0.754 = 0.590.**

This is the M2 (Russell) identity generalised to imperfect death ascertainment. The
**27.8%** CFR excess over benchmark (0.511/0.400 = 1.278) is the direct arithmetic
signature of missing **milder** cases: a missed mild case removes a survivor from the
denominator only, inflating the apparent CFR.
→ **D1 ρ_c (full Monte-Carlo, median of the ratio) = 0.581, 50% [0.496, 0.676],
90% [0.387, 0.831].**

### 4.2 Signal D2 — community deaths, unsafe burials, confirmed-only ledger (→ **deaths**)

ρ_d is built as (confirmed ÷ known deaths) × (known ÷ true deaths):

* **confirmed/known — Beta(mean 0.872, sd 0.066)**, nudged up from 0.870 (+0.002 only).
  The reported column is `national_cumulative_confirmed_deaths`, and by B5 the "probable"
  class *is* the unswabbed-death class, so probable deaths are excluded by construction.
  Empirical anchors:

  | Anchor | Value | Basis |
  |---|---|---|
  | DRC 2018-20, modern & mature (B4) | **≥ 0.931** | at most 158 probable among 2299 deaths |
  | DRC 2018-19 SDB swabbing (B13) | **0.936** | "Collection of oral swabs was near target at 93.6% completion" for community deaths; 99% of 14 624 dispatch alerts responded to |
  | Uganda 2007 BDBV (B3a+B3b) | **0.436** | 17 deaths among the 43 acute-confirmed, over 39 confirmed+probable deaths |
  | DRC 2012 Isiro BDBV (B3c) | **0.382** | ETC-confirmed 9/18 died + community-confirmed 4/18 died = 13, over 34 total fatalities |

  **Why up, and why only +0.002.** In favour: the confirmed-death load eased **25%**
  week-on-week (49.0 → **36.6** deaths/day), and burial-team and post-mortem-swab capacity
  is the binding constraint on this leg; outcome resolution rose for a fourth week
  (0.693 → 0.705); and the 08-22 mirror row (§1.2) confirms SitRep fidelity. Against: the
  new confirmation-funnel counter-signal (§4.3) — a confirmed *death* also requires a
  positive swab, so if throughput rather than epidemiology is what slowed the ledger, this
  leg is not improving at all. Held far **below** the 0.93 modern anchor because the 2026
  death load is still ~**11×** the 2018-20 daily average (2299 deaths / 694 days =
  3.3/day), the zone is insecure / M23-affected — B13 found SDB failures clustering in
  high-insecurity periods — only 61% of SDBs met the full "successful" definition,
  12.5% of alerts met community or family non-acceptance, and the ledger is confirmed-only.
  sd held at 0.066 (no new benchmark this run).
* **known/true — Beta(mean 0.857, sd 0.075)**, nudged up from 0.855.
  Deaths that never generate any alert at all: concealed or unsafe burials, distrust-driven
  avoidance, deaths in insecure/M23-affected zones. B10 shows **68%** of DRC EVD deaths
  occur outside ETCs, i.e. exactly where an alert is optional; B3c shows community BDBV
  deaths escaping testing carry a **93.8%** CFR, so they are real deaths rather than
  misclassification. The small upward shade reflects the isolation census reaching a
  **series high of 896** while confirmed incidence decelerated: whatever else it means, the
  alert-and-isolate net is being cast *wider* than the confirmed ledger, and community-death
  alerts are the main entry route for known-but-unconfirmed deaths. There is still **no
  in-repo measurement** of this quantity, so sd stays deliberately wide at 0.075.
* Product (mean ≈ 0.7473) plus a logit-scale structural shock **(sd 0.100 → 0.105)** for
  model error and the new funnel ambiguity →
  **ρ_d = 0.754, 50% [0.690, 0.812], 90% [0.588, 0.879].**

### 4.3 Signal D3 — confirmation-funnel pressure, testing backlog, harmonisation batches, contact-tracing gaps (widens both)

**New and dominant this run: the confirmation funnel is under more pressure, and the
direction of the implied ascertainment change is genuinely ambiguous.**
`national_suspected_cases_in_isolation` reached a **series high of 896** at the anchor
while the 7-day confirmation rate fell to 69.6/day. Expressing the census in days of
confirmations (isolation ÷ 7-day confirmed-case rate) makes the move explicit:

| date | isolation census | 7-day confirmation rate | census in days of confirmations |
|---|---|---|---|
| 2026-08-15 | 730 | 105.1/d | 6.94 d |
| 2026-08-19 | 837 | 89.3/d | 9.37 d |
| **2026-08-20** (last anchor) | 737 | 92.6/d | **7.96 d** |
| 2026-08-22 | 808 | 81.3/d | 9.94 d |
| 2026-08-25 | 770 | 72.1/d | 10.67 d |
| 2026-08-26 | 843 | 72.0/d | 11.71 d |
| **2026-08-28** (anchor) | **896** | **69.6/d** | **12.88 d** |

The ratio rose **monotonically from 7.96 to 12.88 days in eight days**, back to its
mid-July level. Two readings fit equally well:

* **Reading A** — real epidemiological decline, with the alert net staying broad (most
  suspects are not EVD). Ascertainment stable or improving.
* **Reading B** — confirmation throughput is now the binding constraint: suspects
  accumulate in isolation faster than they are being tested and classified, so the
  confirmed ledger is falling behind true incidence. Most of that would resolve as
  *backfill* (out of scope here), but a nonzero fraction is lost **permanently** —
  abscondment, death and burial before sampling, loss to follow-up.

Nothing in an aggregate national series can separate them. They point in **opposite
directions**, so the correct response is to **widen, not move**: the case-side structural
shock goes **0.175 → 0.185** and the death-side shock **0.100 → 0.105**. This is the main
reason the D4 and ρ_d nudges below are deliberately tiny despite a headline week of
"improving" indicators.

Other D3 components, unchanged in substance:

* `national_suspected_cases_under_investigation` is **still dark since 2026-08-04**
  (13 393, ≈3.37 pending investigations per confirmed case). The single indicator that
  would best discriminate Reading A from Reading B is exactly the one not being published.
* **Contact-follow-up gap (B8b).** The best DRC-specific measurement of this mechanism is a
  unilist capture–recapture on the 2018–2020 outbreak (Polonsky et al.): contact tracing
  detected **99%** of case-patients with any contacts but only **48%** (207 of an estimated
  434) of case-patients whose contacts became infected. Even in an outbreak whose *overall*
  ascertainment was good, the contact-tracing arm alone missed roughly half of the
  transmission-relevant cases; those had to be recovered by alerts, ETC presentation or
  death investigation. At ~70–90 confirmed cases/day the case load per tracer is far higher
  here, which bounds how much credit the contact-tracing arm can be given and is a key
  reason ρ_c's 90% interval extends down to 0.43.
* **No capture–recapture, and no transmission-chain estimator, is possible on the 2026
  data.** The repository holds only aggregate national time series — no line list, no second
  overlapping case list, and no case-investigation records naming infectors. The
  Chapman/unilist estimators of B8/B8b therefore cannot be applied to this outbreak
  directly, and neither can the Jarvis et al. reporting estimator (M3), whose input is "the
  proportion of investigated cases with a known, reported infector" and whose own published
  results are simulation-only. Both enter as priors on the analogue route (D4). This is
  stated so the method is not over-claimed.
* **The 2026-07-21 → 07-22 step** — cases 2536 → 2905 (+369, **+14.6%**) with deaths
  1033 → 1269 (+236, **+22.8%**), an implied **batch CFR of 0.640** — was a retrospective
  harmonisation of a death-heavy tranche. Most of that is *backfill* (out of scope here),
  but a batch that death-heavy is direct evidence that community deaths enter the ledger
  late, and that some never enter at all. It is still visible in the expanding-window cCFR
  as the 07-22 spike to 0.508.
* B1's own verified mechanism statement — symptomatic persons "evading diagnosis and
  treatment", laboratory diagnoses "not … included in national databases", and suspected
  EVD cases "buried without a diagnosis having been made" — is the qualitative
  three-channel description of exactly what D3 is widening for.

### 4.4 Signal D4 — analogue prior on EVD case reporting rate (→ **cases**)

Independent of the CFR route. Anchors: B8 capture–recapture 0.26 (227/876; cited as 0.33 by
B6, early-epidemic worst case); B7 CDC 0.40; B6 districts 0.27–0.68 in Oct-2014 rising to
**≥0.83 in all districts by 30 March 2015**; Scarpino 0.83; B9's ≈0.83 ceiling even inside a
followed contact cohort; and B12's DRC-specific **0.68–0.96** for North Kivu 2018-19.

DRC 2026 is adjusted **upward** from the West-Africa early-epidemic mass (standing
INRB/INSP EVD surveillance and laboratory architecture, daily national SitReps, a large
visible alert pipeline) but **downward** from B12's DRC-2018-19 range, because the 2026 case
load is still ~**14×** the 2018-20 daily average (3481 cases / 694 days = 5.0/day) and the
zone is insecure.

**Nudged 0.605 → 0.608** (sd 0.132 → 0.133). The previous run withheld a larger move because
B6's maturation effect was observed *alongside a declining epidemic*, which DRC 2026 was not
having. That condition has now arrived: confirmed incidence is monotonically decreasing
across windows (69.6/d over 7 d < 78.7 over 14 d < 85.5 over 21 d), the response is ~15 weeks
old, and outcome resolution has risen four weeks running. The nudge is nonetheless kept to
+0.003 — and the sd *widened* — precisely because §4.3 shows part of that "decline" may be
throughput rather than epidemiology, in which case the maturation argument runs backwards.
→ **ρ_c^D4 ~ Beta(mean 0.608, sd 0.133)** → **0.614, 50% [0.517, 0.705], 90% [0.379, 0.817]**.

### 4.5 Combination (DRC)

400 000 Monte-Carlo draws, seed 20260901. ρ_d as in §4.2. For cases, D1 and D4 were averaged
on the logit scale with weights **0.60 (D1, the outbreak-specific signal) / 0.40 (D4, the
analogue prior)**, plus a logit-normal structural shock (sd 0.185) for benchmark / delay-pmf
/ model choice and the D3 widening; clipped at ≤0.97.

| Signal | median | 50% | 90% |
|---|---|---|---|
| D1 CFR-ratio ρ_c | 0.581 | 0.496 – 0.676 | 0.387 – 0.831 |
| D4 analogue ρ_c | 0.614 | 0.517 – 0.705 | 0.379 – 0.817 |
| **Combined ρ_c** | **0.600** | **0.526 – 0.675** | **0.426 – 0.787** |
| **ρ_d** | **0.754** | **0.690 – 0.812** | **0.588 – 0.879** |

**Non-circular cross-check.** Inverting the CFR identity through the *analogue* prior gives
an independent read on deaths: ρ_d = ρ_c^D4 × p_obs/p_bench → median **0.776**, against the
D2 mechanistic build of **0.754**. Two routes built from disjoint evidence (D2 from
probable-death shares, the SDB swabbing rate and community-death benchmarks; D4 from external
reporting-rate studies propagated through this outbreak's own CFR) agree to within **0.022** —
narrower than last run's 0.025. The gap is well inside ρ_d's 50% interval and is carried as
uncertainty. ρ_d in the CSV comes from **D2 alone**, so the primary path is not circular.

**Implied corrected totals (context only, not an output):** true cases ≈ **9 910**
(90% 7 553–13 964) vs 5945 reported; true deaths ≈ **3 796** (90% 3 255–4 864) vs 2862
reported — i.e. roughly **4 000 unascertained cases and 930 unascertained deaths**. Implied
*true* crude CFR ≈ **0.383** (median of the ratio; 0.383 from the ratio of rounded medians)
against a reported crude 0.481 — and 0.383 × (0.511/0.4814) = **0.407 ≈ p_bench** (pooled
0.410), confirming internal coherence.

---

## 5. Uganda

**Deliberately HELD, unchanged, at the previous run's parameterisation.** The Uganda inputs
are byte-identical to last week: `numerical_data_uganda_cases.csv` and
`numerical_data_uganda_numerical_values.csv` are unchanged, and the only change anywhere in
the Uganda folder is the metadata string `dashboard_updated_relative`, "Updated 28 days ago"
→ "Updated 35 days ago". **Elapsed time is not evidence about this quantity.** The target is
a *permanent, May–June-phase* undercount — mild cases that never presented while transmission
was live — of a ledger frozen at the 2026-07-28 anchor. Seven more days of a stale dashboard
neither adds nor removes any of those cases. Both the mean and the sd are therefore held; the
weekly elapsed-time ratchet the 2026-08-18 run correctly stopped is not restarted.

### 5.1 Cases

* **The CFR route points the opposite way and is therefore not used as a multiplier.** All 20
  confirmed cases have resolved outcomes (18 recoveries + 2 deaths), so no delay adjustment
  is needed: **p_obs = 2/20 = 0.100** (Clopper–Pearson 95% CI **0.012–0.317**). Against
  p_bench = 0.400 the ratio p_bench/p_obs = 4.0, and it stays above 1 even at the upper CI
  bound (0.400/0.317 = **1.26**). Uganda's CFR is also far below the 40% among acute-confirmed
  BDBV cases in Uganda 2007 (B3b) and the 33.6% for the whole 2007 outbreak (B3a). The CFR
  identity therefore provides **no evidence of case under-ascertainment** — it indicates
  Uganda captured mild cases and/or treated early — and is used as a qualitative upward signal
  only.
* **Surveillance-performance signals (all in-repo):** 594/604 alerts verified (**98.3%**);
  821/831 contacts completed 21-day follow-up (**98.8%**); 0 active contacts; 0 current
  admissions; **3525 persons tested = 176 per confirmed case**; 5465 travellers screened;
  15 imported / 5 locally acquired.
* **Offsetting negatives.** (i) The dashboard has now been static for **35 days**, so "no new
  cases" and "no new updates" remain observationally indistinguishable. (ii) DRC-side
  importation pressure remains material — ~70 confirmed cases/day across a border with 2105
  recorded inbound travellers — into a country where 15 of 20 cases were imported from a
  setting whose own case ascertainment is ~0.60. (Note this bears on *future* risk, not on the
  ascertainment of the 2026-07-28 ledger.)
* **Residual risk:** mild or self-resolving cases that never presented would not show up in any
  of these metrics; B9's ~17% of symptomatic contacts with unrecognised EVD applies even to
  well-followed cohorts, implying an ≈0.83 ceiling on what contact follow-up alone can achieve.
* → **ρ_c ~ Beta(mean 0.880, sd 0.087)** → **median 0.899, 50% [0.834, 0.946],
  90% [0.709, 0.984]**. Deliberately **not** 1.0: near-perfect metrics constrain but do not
  prove complete ascertainment, and a dashboard frozen for five weeks is not the same as an
  actively confirmed zero.

### 5.2 Deaths

Death ascertainment *among known cases* is complete (all 20 outcomes recorded). Missed deaths
can therefore only come from entirely missed cases, and those are selected towards mild illness
— a fatal VHF in a district under declared-outbreak surveillance is very likely to generate one
of the 604 alerts. Modelled explicitly:

```
missed_cases  = 20 × (1/ρ_c − 1)
CFR among missed cases                         ~ Beta(mean 0.20, sd 0.08)   # below the 0.40 BDBV benchmark: fatal cases alert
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

* **Deaths are better ascertained than cases in both countries** (DRC 0.754 vs 0.600; Uganda
  0.921 vs 0.899). A death is a salient, alert-generating, burial-team-visible event actively
  sought by post-mortem swabbing — B13 measures that swabbing at **93.6%** completion in a
  mature DRC response — whereas a mild or atypical case that recovers at home never enters the
  system (B9). The elevated delay-adjusted CFR in DRC (0.511 against a 0.400 benchmark) **is**
  the arithmetic footprint of that asymmetry: the D1 identity forces
  ρ_d/ρ_c = p_obs/p_bench = 0.511/0.400 = **1.278**, which is not an assumption but a
  measurement from this outbreak's own ledger. The *realised* median ratio in the CSV is
  slightly smaller, 0.754/0.600 = **1.257**, because the combined ρ_c blends the D1 route
  (weight 0.60) with the D4 analogue prior (0.40) and a structural shock, and a median of
  ratios is not the ratio of medians. The two mechanisms are genuinely different: cases are
  lost mainly to **non-presentation** (mild illness, distrust, access, insecure zones), deaths
  mainly to **non-swabbing** (community death, burial before sampling, the confirmed-only
  ledger definition).
* **DRC is far worse ascertained than Uganda** on both metrics: ~70–90 confirmed cases/day into
  a system with ~3.4 pending investigations per confirmed case and a suspect-isolation census
  at a series high, ~68% of EVD deaths occurring outside ETCs, unsafe burials, insecure/
  M23-affected zones, a confirmed-only death ledger that structurally omits probable deaths
  (B5), a contact-tracing arm that even in a better-resourced DRC outbreak found only ~48% of
  transmission-relevant cases (B8b), and visible harmonisation batches. Uganda has 20 cumulative
  cases, 176 tests per case, 98%+ alert verification and contact follow-up, and no case for
  72 days.
* **Uganda's death gap is narrower than its case gap at the median but wider in the tail**,
  driven purely by small-number granularity (2 deaths).
* **DRC's case interval is much wider than its death interval** (90% width 0.361 vs 0.291),
  because the case estimate carries the p_bench and delay-pmf uncertainty on top of everything
  the death estimate carries.

---

## 7. Main uncertainties

1. **p_bench (BDBV expected CFR) remains the single most influential assumption** for DRC
   cases. Applied benchmark: **pooled primary-literature BDBV CFR 73/178 = 41.0%** (B3a Uganda
   2007 39/116 = 33.6%; B3c Isiro 2012 34/62 = 54.8%), carried as Beta(0.400, sd 0.065)
   spanning CEPI's 0.30–0.50 (B2). Fixing p_bench and re-running the synthesis:
   p_bench = 0.30 → combined DRC ρ_c **0.512** (D1 route alone 0.441); 0.35 → **0.557**;
   0.40 → **0.602**; 0.45 → **0.647**; 0.50 → **0.696** (D1 alone 0.735). The whole CEPI range
   therefore moves the case reporting rate by roughly −0.09/+0.10 around the central 0.600, the
   D4 analogue prior damping the swing. Note the historical benchmark is itself a CFR among
   *ascertained* cases in earlier outbreaks, and B3a shows those ledgers were heavily incomplete
   (only 42 of 192 suspected cases were lab-positive in Uganda 2007); if their probable class was
   skewed towards fatal community cases — B3c says exactly that, probable community CFR 93.8% —
   the benchmark is **inflated** and the true DRC ρ_c is **lower** than estimated here.
2. **The confirmation-funnel ambiguity (§4.3) is the largest *new* uncertainty and it is
   directional.** If Reading A holds, ρ_c is if anything above the median here; if Reading B
   holds, the recent slowdown is a widening ascertainment gap and ρ_c is below it. The estimate
   splits the difference and widens; it does not pick a side. The indicator that would settle it
   — `suspected_cases_under_investigation` — has not been published since 2026-08-04.
3. **The column re-identification (§1.3) is mechanical, but it is still an inference.** It is
   forced in the sense that no other assignment keeps all three cumulative series monotone and
   within plausible daily increments, and this run it was independently **validated** on
   2026-08-22 by the authoritative mirror (§1.2). The 2026-08-28 **anchor row itself needs no
   re-identification at all**. If the re-identification were wrong for 08-21/23/27/29/30 it
   would change trend diagnostics slightly but not the anchor or the estimate.
4. **Delay pmfs are Zaire-ebolavirus, West-Africa 2014 parameters (B1)** applied to a
   report-date (not onset-date) series for a different species in a different health system.
   The free-delay back-calculation still pushes the delay SD to its 30-day bound on the longer
   windows, though it converged on the last 4 weeks. The mixture and sensitivity runs bound
   p_obs at 0.494–0.645 and that spread is propagated. Sensitivity: p_obs = 0.47 → ρ_c
   **0.631**; 0.511 → **0.600**; 0.55 → **0.575**; 0.60 → **0.547**.
5. **The known/true death fraction for DRC has no in-repo measurement.** It rests on the
   qualitative two-thirds-community-deaths benchmark (B10), the probable-death shares from
   B4/B3a+b/B3c, and B13's evidence of a broad alert net, with a deliberately wide
   Beta(0.857, 0.075). Sensitivity: known/true = 0.80 → ρ_d **0.703**; 0.857 → **0.755**;
   0.91 → **0.804**. On the *other* leg: confirmed/known = 0.82 → ρ_d **0.708**; 0.872 →
   **0.754**; 0.93 → **0.808**.
6. **B13 is from a different virus, outbreak and scale.** Its 93.6% swab-completion rate is
   measured on community deaths that *reached the SDB system*, in Zaire-ebolavirus North Kivu at
   ~3.3 deaths/day. It says nothing about deaths that never alert, and its own caveats — only
   61% of SDBs "successful", 12.5% of alerts meeting non-acceptance, failures clustering in
   high-insecurity periods — are why confirmed/known is set at 0.872 rather than at the
   0.93–0.94 the headline numbers would suggest.
7. **Backfill vs permanent undercount are entangled in this ledger.** The 07-22 step (+369
   cases / +236 deaths, batch CFR 0.640), the plateau of the expanding-window cCFR, the record
   isolation census, and the incremental CFR of 0.53–0.55 all show the system is still
   integrating death-heavy tranches. The medians may be conservative if a similar unintegrated
   pool exists at the anchor and part of it is never recovered.
8. **Definition of "true cases".** The target is *symptomatic* BDBV disease meeting the case
   definition. Asymptomatic / paucisymptomatic infection (B11: 3.3% seroprevalence in
   symptom-free contacts; 6% of contacts in B9) is deliberately excluded; including it would
   push both countries' case reporting rates lower.
9. **The D4 analogue prior mean (0.608) is a judgement call** anchored on studies from other
   outbreaks and other species. Sensitivity: D4 mean 0.50 → combined ρ_c **0.553**; 0.608 →
   **0.600**; 0.70 → **0.643**.
10. **No capture–recapture and no transmission-chain estimator is possible on the 2026 data**
    (§4.3): the repository holds aggregate national series only, with no line list, no second
    overlapping list, and no infector-attribution records. B8, B8b and M3 therefore enter as
    external priors, not as estimators applied to this outbreak.
11. **κ̂ fell (0.543 → 0.531) while the outcome-resolved share rose (0.693 → 0.705).** These
    two completeness indicators disagreed for the first time. Neither is given weight beyond the
    κ sensitivity band (θ = 0.468 at κ = 0.4 to 0.651 at κ = 1.0), which is fully propagated
    through p_obs's sd.
12. **Uganda's 2-death denominator** makes ρ_d fundamentally discrete; the continuous
    distribution used here smooths it. Uganda's `cfr_missed` (0.20) and `p_found` (0.55) priors
    are assumptions with no in-repo evidence.
13. **Uganda's dashboard has not advanced its as-of date since 2026-07-28** and its own metadata
    says it was last updated 35 days before the scrape. Interpreted as a genuine plateau
    (consistent with 0 active contacts, 0 admissions and all outcomes resolved), but a stalled
    dashboard would look identical; reflected in the wide sd and in the decision to hold rather
    than move.
14. **The DRC anchor is 4 days before `forecast_date` and Uganda's is 35 days before.** These
    are present-state estimates keyed to those anchors, not to 2026-09-01.

---

## 8. Material revisions vs the 2026-08-25 run

| Quantity | 2026-08-25 | 2026-09-01 | Why |
|---|---|---|---|
| DRC anchor | 2026-08-20 (5375 / 2557) | **2026-08-28 (5945 / 2862)** | Authoritative mirror now runs to 08-28 with every indicator labelled; 08-29 has no case value and 08-30 no death value |
| Cross-source check | 08-15 mirror = SitRep n°93 | **08-22 mirror = last run's re-identification exactly (D=2642, R=1200), and supplies the case value 5514 the scrape had dropped** | Second consecutive independent validation of the repair rule |
| Garbling repair | 13 fallback dates | **16**, incl. the 08-30 row the brief flags (39 / 6100 → C=6100, 39 discarded) | Same mechanical rule; new: the 08-06 artefact row's isolation reading is now dropped with the rest of that row rather than distorting the prevalence series |
| DRC incidence read | "flat at ~92/day" | **69.6 (7 d) < 78.7 (14 d) < 85.5 (21 d)** cases/day; deaths 36.6 (7 d) vs 49.0 last run | The ledger is now decelerating, not flat — the first clearly ordered decline of the outbreak |
| **New diagnostic** | — | **Confirmation-funnel pressure**: isolation census 896 (series high) ÷ 69.6/day = **12.88 days** of confirmations, up monotonically from 7.96 d on 08-20 | Ambiguous by construction (real decline vs throughput constraint); drives the widening below |
| DRC p_obs | 0.513 (sd 0.215) | **0.511 (sd 0.212)** | Nishiura 0.5074 → 0.5064; six-reading plateau now easing (0.508 → 0.507 → 0.506); incremental band tightened 0.028 → 0.020 with three consecutive weekly declines (0.555 → 0.543 → 0.526); 4-week back-calculation identified for the first time |
| DRC ρ_d | 0.751 | **0.754** (+0.003) | confirmed/known 0.870 → **0.872** (death load eased 25%, 49.0 → 36.6/day; fourth week of rising outcome resolution), known/true 0.855 → **0.857** (alert/isolation net at a series high). Nudges held tiny and the shock **widened** 0.100 → 0.105 because a confirmed death also needs a swab, so Reading B would undo them |
| DRC ρ_c | 0.595 | **0.600** (+0.005) | Follows from a higher ρ_d and a slightly lower p_obs in the D1 route, plus the small D4 nudge |
| DRC D4 | 0.605 (sd 0.132) | **0.608 (sd 0.133)** | The declining-epidemic co-condition B6 requires has finally arrived — but the funnel diagnostic says part of the decline may be throughput, so the nudge is +0.003 and the sd *widens* |
| D3 case shock sd | 0.175 | **0.185** | The funnel ambiguity is new, genuine, and directional |
| Uganda ρ_c, ρ_d | 0.880 → med 0.899; med 0.922 | **held: 0.880 → med 0.899; med 0.921** | Inputs byte-identical; only `dashboard_updated_relative` changed (28 → 35 days). Elapsed time is not evidence about a fixed past quantity, so nothing moves (the 0.001 shift in ρ_d is Monte-Carlo noise from the new seed) |
| Source corrections | B8b as "Bulterys P. et al.", 913 confirmed cases; B13 swabbing "≈94%" | **B8b = Polonsky J.A., Böhning D., Keita M., et al., *EID* 2021;27(12):3063–3072, 923 confirmed + 10 probable**; **B13 = Warsame A. et al., *BMC Med* 2023;21:484, swab completion 93.6%** | Re-verification this run found the previous attribution and two figures wrong; corrected |
| New method cited | — | **M3 Jarvis et al. 2022 reporting estimator** | Cited explicitly as **not applicable**: it needs infector-attribution data the repository does not hold, and its published results are simulation-only |

Direction of travel: **DRC improved marginally on both metrics; Uganda unchanged.** DRC's case
undercount factor moved 1.68 → **1.67** and its death undercount factor is unchanged at
**1.33** (0.751 → 0.754 rounds to the same factor). The intervals **widened** on the case side.
That combination is the honest reading of the week: the headline indicators all improved
(incidence down, deaths down 25%, outcome resolution up for a fourth week, the repair rule
validated again), but the single most informative new number — a record suspect-isolation
census against the slowest confirmation week of the month — is compatible with either genuine
epidemiological decline or a confirmation bottleneck, and those imply opposite ascertainment
changes. Small median moves with a wider interval is what that evidence supports; a large
upward revision would be reading only the favourable half of it.

---

## 9. Self-check

`scripts/underreporting_selfcheck_2026-09-01.py` — **263/263 checks pass**:

* header matches the schema exactly and contains **no `horizon` / `days_from_anchor` column**;
  12 rows, 6 per country, 3 per country × metric, 4 per quantity; `forecast_date = 2026-09-01`
  and the correct per-country anchor on every row; no duplicate country × metric × quantity;
* `reporting_rate ∈ (0,1]` with no median at 1.0; `underreporting_rate ∈ [0,1)`;
  `underreporting_factor ≥ 1` on every row;
* `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on all 12 rows;
* cross-quantity coherence for all four country × metric pairs: `underreporting_rate = 1 −
  reporting_rate` to ≤5e-4 and `underreporting_factor = 1/reporting_rate` to ≤5e-3, **with the
  tails flipped** (lo50 ↔ hi50, lo90 ↔ hi90);
* rates printed to exactly 3 dp and factors to exactly 2 dp;
* substantive orderings: deaths better ascertained than cases within each country; DRC worse
  than Uganda on both metrics; DRC's case 90% interval genuinely wide (>0.25) and wider than its
  death interval; Uganda's death left tail fatter than its case left tail;
* **both anchors re-derived straight from `data/processed/`** — DRC 2026-08-28 = 5945 / 2862 /
  1327 / iso 896 with crude CFR 0.4814 and resolved share 0.7046, cross-checked against
  `metadata['github']['files'][*]['latest_value']` and asserted **not** to be a fallback date;
  Uganda 2026-07-28 = 20 / 2 / 18 recoveries / 3525 tested / 0 active contacts / 0 admissions /
  15 imported / 5 local, with 18 + 2 = 20 confirming full outcome resolution and the last new
  case on 2026-06-21, 72 days before `forecast_date`;
* all three repaired cumulative series asserted monotone;
* a **mechanical proof that the re-identifications are forced**: the as-written 08-21
  `national_cumulative_confirmed_cases` label reads 2606, below the authoritative 08-20 value
  5375, so the as-written labels are impossible; 5458 and 2606 are asserted to be bracketed by
  the mirror on both sides (5375 < 5458 < 5514; 2557 < 2606 < 2642); 08-30's as-written labels
  (39 cases / 6100 recovered) are asserted, along with 6100 → cases, 6100 **removed** from the
  recovered series, no death value on 08-30, 39 discarded, and 08-23/27/29 carrying deaths and
  recoveries but **no** case value; the 08-06 row discarded including its isolation reading;
* the **08-22 cross-source reconciliation**: 08-22 is no longer a fallback date, and the mirror's
  values (2642 deaths, 1200 recovered) equal last run's re-identification exactly, with the case
  value 5514 newly supplied;
* the **confirmation-funnel figures quoted in §4.3** re-derived: 7-day confirmation rate 69.57/d
  at the anchor, funnel ratio 12.88 d at the anchor vs 7.96 d on 08-20, and the anchor isolation
  census asserted to be the maximum of the observed series;
* the implied corrected totals quoted in §4.5 and §5.2 re-derived from the CSV medians;
* the D1 identity ratio p_obs/p_bench = 0.511/0.400 = 1.278 and the realised ρ_d/ρ_c > 1.

`underreporting_rate` and `underreporting_factor` are computed from the **rounded**
`reporting_rate` quantiles with the tails flipped, so the three rows agree exactly at the
printed precision.
