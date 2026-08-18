# Underreporting (ascertainment) nowcast — 2026 Bundibugyo Ebola outbreak

**forecast_date:** 2026-08-18
**Output CSV:** `forecasts/underreporting/2026-08-18_full.csv` (12 rows = 2 countries × 2 metrics × 3 quantities)
**Prior run:** `reasoning/2026-08-11_underreporting-full.md` / `forecasts/underreporting/2026-08-11_full.csv`
— used as a prior and explicitly revised (see §8), not copied.

This is a **present-state nowcast of the permanent undercount** — cases and deaths that will *never*
be captured by the confirmed-case ledger — keyed to `anchor_date`. It is **not** a late-reporting/backfill
estimate (counts that will arrive later), and **not** a +1..+4-week forecast of counts, regime, or spillover.

---

## 1. Sources

### In-repository outbreak data (the only source of outbreak figures)

| File | Content used |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC national daily cumulative **confirmed cases / confirmed deaths / recovered / suspected cases / suspected deaths / suspected in isolation / suspected under investigation**, 2026-05-14 → **2026-08-15** |
| `data/processed/DRC_numerical_data_daily_metadata.json` | Provenance: `INRB-UMIE/BDBV2026-Data` mirror of **INSP RDC** daily SitReps. GitHub per-indicator CSVs run to **2026-08-11** (4566 cases / 2128 deaths / 918 recovered / 570 in isolation); rows 2026-08-12 → 2026-08-15 come from the `insp_gap_fallbacks` / `insp_fallback` SitRep-grid scrapes (n°90, n°91, n°92, n°93), the last being <https://insp.cd/sitrep-n093-mvebdb-15-08-2026/> |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda MoH dashboard snapshot, rows for 2026-07-21 and **2026-07-28** (values identical) |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new/cumulative confirmed cases, 2026-05-15 → 2026-07-28; **last new case 2026-06-21** |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | `dashboard_as_of_date = 2026-07-28`; `dashboard_updated_relative = "Updated 21 days ago"` (was "10 days ago" last run); `latest_cumulative_confirmed_cases = 20`; `latest_total_persons_tested = 2482` |

Both DRC (INSP/MoH SitRep) and Uganda (national MoH dashboard) are **national-authority** sources, so no
aggregator reconciliation was needed; the DRC GitHub mirror and the INSP SitRep fallback rows agree on every
overlapping date. The two countries' latest reliable dates differ, so **anchors are per-country** (§3).
**No current-outbreak figure in this document comes from the web.**

### Data-quality repairs (both derived from the repository's own metadata)

**(a) The 2026-08-06 row is a parse artefact — dropped (carried from last run).** It reads
`5 / 53 / 3 / 4 / 2`: new-in-24h style numbers mis-parsed out of the SitRep n°84 grid (the metadata's
`insp_gap_fallbacks` entry for 2026-08-06 confirms a grid-scrape fallback). It breaks the cumulative series
by ~3 900 cases. Rows whose cumulative confirmed cases fall more than 5% below the running maximum are
dropped and the gap interpolated linearly; this is the only row dropped.

**(b) NEW THIS RUN — the 2026-08-12 / 08-13 / 08-14 rows have DEATHS and RECOVERED transposed.**
As written the CSV says:

| date | cases | "deaths" | "recovered" | source |
|---|---|---|---|---|
| 2026-08-11 | 4566 | **2128** | **918** | GitHub per-indicator CSVs (authoritative) |
| 2026-08-12 | 4665 | 634 | 2184 | SitRep n°90 grid scrape |
| 2026-08-13 | 4727 | 749 | 2214 | SitRep n°91 grid scrape |
| 2026-08-14 | 4843 | 777 | 2272 | SitRep n°92 grid scrape |
| 2026-08-15 | 4945 | **2325** | **1040** | SitRep n°93 (`insp_fallback`) |

The labelled *deaths* column would have to fall **2128 → 634** and then jump back to 2325 — impossible for a
cumulative. The labelled *recovered* column (2184 / 2214 / 2272) is instead the **unique smooth monotone
interpolant of the deaths series between 2128 and 2325** (daily increments +56, +30, +58, +53 against +95,
+50, +67 on 08-09..08-11). Meanwhile 634 / 749 / 777 sit squarely inside the observed range of
`national_suspected_cases_in_isolation` (595 on 08-08, 704, 716, **570** on 08-11) — a prevalence indicator,
not a cumulative — so the n°90–n°92 scrapes evidently mapped the wrong grid cell into the deaths slot.

**Handling:** for those three dates the *recovered* value is read as the true cumulative confirmed deaths,
and *recovered* is treated as **missing** (its true value is not recoverable) and interpolated between the
08-11 and 08-15 anchors. The anchor row itself (2026-08-15) is unaffected — it is internally consistent and
monotone in all three columns. `scripts/underreporting_selfcheck_2026-08-18.py` asserts both halves of this
argument mechanically: the as-written deaths column is non-monotone, the repaired one is monotone.

Without the repair, the DRC series would show a −1494 death "revision" and the crude CFR would collapse to
0.136 at 08-14 — an artefact that would have driven every ascertainment signal in the wrong direction.

### Method and benchmark sources (web — methods/benchmarks only, never current-outbreak counts)

Every benchmark below was **re-fetched and re-verified this run** unless marked otherwise.

| # | Source | What is taken from it |
|---|---|---|
| M1 | Nishiura H. et al. 2009, *PLoS ONE* 4(8):e6852, delay-adjusted CFR, in the form implemented by the Epiverse-TRACE `cfr` package — <https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html> | Re-verified: `u_t = Σ_{i=0..t} Σ_{j=0..∞} c_{i−j} f_j / Σ_i c_i`; cCFR = (D_t/C_t)/u_t; binomial likelihood `log C(u_t·C_t, D_t) + D_t log θ + (u_t C_t − D_t) log(1−θ)` |
| **M2** | **Russell T.W. et al. 2020, *BMC Medicine*, "Reconstructing the early global dynamics of under-ascertained COVID-19 cases and infections" — <https://pmc.ncbi.nlm.nih.gov/articles/PMC7577796/>** | **NEW this run.** Verified: "the ratio of this baseline CFR to our estimate of the dCFR for a given country can be used to derive a crude estimate of the proportion of symptomatic cases that go unreported", i.e. ascertainment ≈ baseline CFR / delay-adjusted CFR. This is the published form of the D1 route used here (§4.1); their version fixes ρ_d = 1, mine generalises it to ρ_c = ρ_d·p_bench/p_obs |
| B1 | WHO Ebola Response Team, *NEJM* 2014;371:1481–95, Table 2 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC4235004/> | Re-verified: onset→hospitalisation **5.0 ± 4.7 d**; **hospitalisation→death 4.2 ± 6.4 d**; **hospitalisation→discharge 11.8 ± 6.1 d**. (The 7.5 ± 6.8 d "onset-basis" delay is a *sensitivity* variant, not a quoted Table-2 value) |
| B2 | CEPI, *Bundibugyo Virus — What it is and what it is not* — <https://cepi.net/bundibugyo-virus-what-it-and-what-it-not> | Re-verified quote: "Previous Bundibugyo outbreaks have had case fatality rates of **between 30 percent and 50 percent**"; BDBV has "around the same lethality as the Zaire ebolavirus strain" |
| B3a | Wamala J.F. et al., *Emerg Infect Dis* 2010;16(7) (Uganda 2007 BDBV) — <https://wwwnc.cdc.gov/eid/article/16/7/09-1525_article> | Re-verified: "**192 suspected cases**, of which **42 (22%) were laboratory positive** … **74 (38%) were probable**"; "Overall, **39 of the 116 persons with confirmed and probable EHF died (CFR 34%)**" |
| B3b | MacNeil A. et al., *Emerg Infect Dis* 2010;16(12) (Uganda 2007 BDBV) — <https://wwwnc.cdc.gov/eid/article/16/12/10-0627_article> | Re-verified: "**Fifty-six confirmed cases** … **43** of these were diagnosed on the basis of positive test results from **acute-phase** specimens"; "Of the 43 cases confirmed from acute-phase samples, **17 deaths** occurred, for a proportion of **40%**"; 26 positive on convalescent IgG, **13 of them also acute-positive** → 13 confirmed *only* on convalescent serology (survivors by construction). *Correction to the prior run, which said 26; the arithmetic used (17/39) is unchanged.* |
| B3c | Kratz T. et al., *PLOS One* 2015 (2012 Isiro, DRC BDBV) — <https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0129333> | Re-verified: "**36 confirmed, 21 probable and 5 suspect cases, including 34 fatalities (CFR 54,8%)**"; ETC CFR **50.0% (9/18)**; confirmed community cases **22.2% (4/18)**; **probable community CFR 93.8% (15/16)**; "Probable community cases included those who died and had been buried, preventing further laboratory testing" |
| B4 | WHO, *Ebola 2018-2020 North Kivu–Ituri* final tally — <https://www.who.int/emergencies/situations/Ebola-2019-drc-> | Re-verified: "Total of **3481 cases (3323 confirmed, 158 probable)**. Of these, **2299 people died** and **1162 survived**" → confirmed share of known deaths ≥ **93.1%** |
| B5 | WHO EVD case definition (via ECDC) — <https://www.ecdc.europa.eu/en/topics-z/ebola-disease/surveillance-and-updates/ebola-outbreak-democratic-republic-congo-and-3> | "Probable case … any **deceased** suspected case where it has not been possible to collect specimens" — a confirmed-only death ledger *structurally* excludes unswabbed community deaths (carried from prior runs; not re-fetched) |
| B6 | Dalziel B. et al., *PLoS NTD* 2018 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC5806896/> (= <https://journals.plos.org/plosntds/article?id=10.1371%2Fjournal.pntd.0006161>) | Re-verified: Oct-2014 district reporting rates **W. Area Urban 0.68 (CI 0.45–0.73), W. Area Rural 0.55, Bo 0.33, Bombali 0.27**; prior literature **Gignoux 0.33, Meltzer/CDC 0.40, Scarpino 0.83**; "reporting rates **increased over the course of the epidemic in all districts**"; W. Area Urban **0.96 (0.93–0.98) by 2015-01-05**, all districts **≥0.83 by 2015-03-30**. Method: 6491 Safe-and-Dignified-Burial records with post-mortem skin swabs over 25 weeks |
| B7 | Meltzer M. et al., *MMWR Suppl* 2014;63(3) — <https://www.cdc.gov/mmwr/preview/mmwrhtml/su6303a1.htm> | Underreporting **correction factor 2.5** → reporting rate 0.40 (corroborated inside B6 this run) |
| B8 | Gignoux E. et al., *Emerg Infect Dis* 2015 (Montserrado capture–recapture) — <https://pmc.ncbi.nlm.nih.gov/articles/PMC4672419/> | Re-verified: **227** MOHSW + **99** ETU records, **25** overlapping; Chapman estimate **876 (95% CI 608–1143)** → reporting rate ≈ **0.26**; "at least **3-fold higher** than that reported" |
| B8b | Bulterys P. et al. (unilist capture–recapture of contact tracing), *Emerg Infect Dis* 2021;27(12) — <https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article> | Re-verified: DRC 2018–2020 Beni, 923 confirmed+probable case-patients, 74 181 unique contacts traced. "contact tracing efforts identified almost all (n = 792, **99%**) of case-patients with any contacts" but "only half (n = 207, **48%**) of case-patients with infected contacts". Also: 80% of onward transmission from 13.9% of primary cases |
| B9 | *J Infect Dis* 2022 (PREVAIL, Liberia) — <https://pmc.ncbi.nlm.nih.gov/articles/PMC10319948/> | Re-verified: of **1909** household contacts, **222 (12%)** infected and **107 (6%) had unrecognised EVD** (seropositive + ≥1 symptom); 107/623 ≈ **17%** of symptomatic contacts → ≈0.83 ascertainment ceiling even inside a followed cohort |
| B10 | WHO Disease Outbreak News, 16 May 2019 (DRC EVD) — <https://www.who.int/emergencies/disease-outbreak-news/item/16-may-2019-ebola-drc-en> | Re-verified: "Of the total deaths (1147) currently listed in surveillance systems, approximately **two-thirds (68%) occurred outside of ETCs**"; community death = "all EVD (confirmed and probable) cases who died outside of an ETC/TC … at home, as well as those who die within public/private hospitals and other health centres" |
| B11 | Bower H./Glynn J. seroprevalence meta-analysis — <https://pmc.ncbi.nlm.nih.gov/articles/PMC5283061/> | Pooled seroprevalence in symptom-free contacts **3.3% (95% CI 2.4–4.4)** — asymptomatic infection is **excluded** from the "true cases" target (§7.5) (carried from prior runs; not re-fetched) |
| B12 | *PLOS NTD* 2019, DRC North Kivu vaccination-impact projections — <https://journals.plos.org/plosntds/article?id=10.1371%2Fjournal.pntd.0007512> | Re-verified: "we estimated the proportion of reported cases (out of all known cases) in DRC to range from a low of **68%** to a high of **96%**", based on a Sierra Leonean study from 2013–2016 |

### Analysis scripts (this run)

| Script | Purpose |
|---|---|
| `scripts/underreporting_cfr_deconv_2026-08-18.py` | Nishiura (M1) delay-adjusted CFR + convolution LS + joint deaths/recoveries Poisson MLE with a recovery-completeness nuisance; free-delay Poisson **back-calculation**; expanding-window drift; delay/post-mortem/κ sensitivity; **D/R transposition repair + parse-artefact filter** |
| `scripts/underreporting_mc_2026-08-18.py` | 400 000-draw Monte-Carlo synthesis (seed 20260818), anchor values read back from `data/processed/`, CSV writer, p_bench/p_obs/D4 sensitivity grid |
| `scripts/underreporting_selfcheck_2026-08-18.py` | 70 automated validity/coherence checks on the output CSV, including re-derivation of both anchors and mechanical proof of the transposition repair |

---

## 2. Countries included / excluded

* **DRC — INCLUDED.** Active, ongoing transmission, and **no longer decelerating**. Confirmed cases rose
  **4209 → 4945** between 2026-08-08 and 2026-08-15 (**+736 in 7 days = 105.1 confirmed cases/day**);
  deaths **1916 → 2325** (+409 = **58.4/day**). Longer windows: 85.5 cases/day over 14 d, 83.1 over 21 d,
  92.9 over 28 d. The 7-day rate is now the *highest* of the four windows — the deceleration reported at the
  2026-08-08 anchor (65.9/day) was an artefact of the 08-05..08-07 reporting gap and has not persisted.
* **Uganda — INCLUDED**, with the caveat stated plainly. It is a genuine cross-border outbreak, **not** a
  medevac artefact: of 20 confirmed cases, **15 imported and 5 locally acquired**
  (`numerical_data_uganda_numerical_values.csv`), i.e. autochthonous transmission did occur. But at
  `forecast_date` transmission is almost certainly **interrupted**: last new confirmed case **2026-06-21**,
  i.e. **37 days** before the Uganda anchor and **58 days** before `forecast_date` — well past the 42-day
  (two-incubation-period) mark — with `current_admissions = 0`, `active_contacts_under_follow_up = 0`, and
  821/831 contacts (98.8%) having completed 21-day follow-up. The estimate therefore applies to Uganda's
  **cumulative outbreak totals**, not to ongoing incidence. No end-of-outbreak declaration appears in the
  repository, so Uganda is retained rather than dropped.
* **Excluded:** none. The repository contains no other country's series — in particular **no
  single-imported / medevac-only case record** — so no country had to be dropped on that ground.

---

## 3. Anchor

| Country | anchor_date | Anchor values (reported, **confirmed**) |
|---|---|---|
| **DRC** | **2026-08-15** | **4945 confirmed cases, 2325 confirmed deaths** (also 1040 recovered; 570 suspected cases in isolation and 14 673 suspected under investigation at their last populated dates, 2026-08-11 and 2026-08-05) — INSP SitRep n°93 |
| **Uganda** | **2026-07-28** | **20 confirmed cases, 2 confirmed deaths** (also 18 recoveries; 0 admissions; 0 active contacts; 2482 persons tested; 604 alerts / 594 verified; 831 contacts listed / 821 completed; 5465 travellers screened; 15 imported / 5 local) — MoH dashboard |

Uganda's dashboard is **18 days older** than the DRC SitRep, byte-identical to the 2026-07-21 snapshot, and
its own metadata now says `"Updated 21 days ago"` — the dashboard has not moved since 2026-07-28. With zero
new cases for 37 days at the anchor the staleness is immaterial to the *level*, but a dashboard frozen for
three weeks is genuine evidence of a reduced reporting cadence and is reflected in §5.

Derived anchor quantities (DRC): crude CFR **2325/4945 = 0.470** (was 0.455); outcome-resolved share
**(2325+1040)/4945 = 0.680** (was 0.652); naive resolved CFR **2325/3365 = 0.691**; pending investigations
per confirmed case **14 673/4032 ≈ 3.6** (2026-08-05 investigation count against the interpolated case count
for the same day — this column has not been populated since).

---

## 4. DRC

### 4.1 Signal D1 — delay-adjusted CFR vs the BDBV benchmark (→ **cases**)

The reported crude CFR (0.470) is biased **down** because only 68.0% of confirmed cases have a recorded
outcome; the naive resolved CFR (0.691) is biased **up** because deaths resolve faster than discharges.
I deconvolved the repository's own daily series (D/R transposition repaired, parse-artefact row dropped,
linear interpolation across missing SitRep days, then monotone-enforced cumulatives) against the B1 delay
pmfs discretised as gammas:

| Estimator | Adjusted CFR among **ascertained** cases |
|---|---|
| Nishiura (M1), deaths-only, B1 central delays (u_T = **0.9296**) | **0.506** |
| Poisson back-calculation, delay **estimated from the data**, full series | 0.505 |
| Poisson back-calculation, mature series (from 2026-06-13) | **0.522** |
| Poisson back-calculation, last 5 weeks (from 2026-07-02) | **0.538** |
| Poisson back-calculation, last 3 weeks (from 2026-07-16) | 0.531 |
| Joint deaths+recoveries Poisson MLE at κ̂ = **0.535** | 0.506 |
| … same, with κ fixed at 0.6 / 0.8 / 1.0 | 0.525 / 0.586 / 0.646 |
| Convolution LS, deaths only | 0.585 |
| Nishiura, faster confirm→outcome (2.5/4.0 d) | 0.490 |
| Nishiura, longer onset-basis delays (7.5/6.8 d) | 0.540 |
| Nishiura, slow delays (9.0/5.0 d) | 0.558 |
| Post-mortem-confirmation mixture (φ = 0.2 / 0.35 / 0.5) | 0.498 / 0.493 / 0.487 |

Three diagnostics matter this run.

1. **The expanding-window cCFR plateau has held for four weeks but is ticking back up**:
   0.215 (06-03) → 0.299 (06-17) → 0.386 (07-08) → 0.426 (07-15) → 0.508 (07-22) → 0.489 (07-29) →
   0.490 (08-05) → 0.505 (08-12) → **0.506 (08-15)**. The plateau band is 0.489–0.508 and the anchor sits at
   its top edge.
2. **The raw incremental CFR has become tight and high.** Last 7/14/21/28 days: **0.556 / 0.558 / 0.527 /
   0.536**, against a cumulative crude of 0.470. Last run the same four windows read 0.562 / 0.506 / 0.529 /
   0.532 — noisy enough that the prior run explicitly used them only to *widen*. They now agree to within
   0.031 across all four windows, i.e. recently-ledgered cases are dying at ~0.54, stably. This is the
   single strongest new signal in the data and it points to *more* missed mild cases, not fewer.
3. **The free-delay back-calculation again drives the delay SD to its upper bound (30 d)** on every window —
   the data want a far more dispersed case→death reporting delay than B1 supplies, i.e. a long backfill tail
   rather than a clinical delay. Unchanged from last run; the assumed pmf is genuinely misspecified.

The nowcast target is the **cumulative** undercount, so the cumulative-ledger cCFR (0.506) is the right
centre and the recent incremental value (~0.54) is an upward pull, not a replacement.

→ **p_obs (delay-adjusted CFR among ascertained cases) = 0.515, 90% ≈ 0.425–0.605** (logit-normal,
sd 0.222), up from 0.508 last run. It covers the Nishiura plateau (0.506), the mature/late
back-calculations (0.522/0.538/0.531), the κ = 0.6–0.8 band, the post-mortem-mixture floor (0.487) and the
slow-delay ceiling (0.558).

Side finding: **κ̂ rose 0.480 → 0.535** — the recoveries column is now ~54% complete rather than ~48%.
Together with the outcome-resolved share rising 0.652 → 0.680, this is a genuine improvement in outcome-data
completeness and is the one thing pulling ascertainment *up* this week.

**Benchmark p_bench** — the CFR that would be observed under complete ascertainment. **Applied benchmark:
pooled CFR of the two prior Bundibugyo-virus outbreaks from their primary investigations, both re-verified
this run:**

> Uganda 2007 (B3a Wamala, *EID* 2010;16(7)): **39 deaths / 116 confirmed+probable = 33.6%**
> DRC 2012 Isiro (B3c Kratz, *PLOS One* 2015): **34 deaths / 62 cases (36 confirmed + 21 probable + 5 suspect) = 54.8%**
> Pooled: **(39+34)/(116+62) = 73/178 = 0.410**

Corroborated by CEPI's 30–50% range (B2) and MacNeil's 40% among acute-confirmed 2007 cases (B3b). Carried
as **Beta(mean 0.400, sd 0.065)** → 90% **0.295–0.509**, essentially the full CEPI range. The mean is shaded
slightly *below* the pooled 0.410 because those historical ledgers were themselves incomplete and their
probable class was dominated by fatal community cases (B3c: probable community CFR 93.8%), so the pooled
figure leans high as an estimate of the CFR under *complete* ascertainment. **Unchanged from last run.**

**Arithmetic.** With ρ the reporting rate, p_obs = (ρ_d/ρ_c)·p_true, so

> **ρ_c = ρ_d × p_bench / p_obs = ρ_d × 0.400/0.515 = 0.777 · ρ_d.**

This is the M2 (Russell) identity generalised to imperfect death ascertainment. The ~**29%** CFR excess over
benchmark (0.515/0.400 = 1.29) is the direct arithmetic signature of missing **milder** cases: a missed mild
case removes a survivor from the denominator only, inflating the apparent CFR.
→ **D1 ρ_c = 0.565, 50% [0.481, 0.659], 90% [0.375, 0.813].**

### 4.2 Signal D2 — community deaths, unsafe burials, confirmed-only ledger (→ **deaths**)

ρ_d is built as (confirmed ÷ known deaths) × (known ÷ true deaths):

* **confirmed/known — Beta(mean 0.863, sd 0.068)**, revised **down** from 0.870. The reported column is
  `national_cumulative_confirmed_deaths`, and by B5 the "probable" class *is* the unswabbed-death class, so
  probable deaths are excluded by construction. Three empirical anchors bracket the fraction:
  a modern, mature DRC response captured **≥93.1%** of known deaths as confirmed (B4: at most 158 probable
  of 2299 deaths), whereas the only two prior **BDBV** outbreaks captured far less — **17/39 = 43.6%** in
  Uganda 2007 (B3b's 17 deaths among the 43 acute-confirmed, over B3a's 39 confirmed+probable deaths) and
  **13/34 = 38.2%** in Isiro 2012 (B3c: ETC-confirmed 9/18 died + community-confirmed 4/18 died, against 34
  total fatalities). DRC 2026 is placed nearer the modern anchor — standing INRB/INSP laboratory network,
  daily national SitReps, routine post-mortem swabbing — but pulled down and widened.
  **Why down this week:** last run's nudge 0.860 → 0.870 rested on two claims, *"incidence is decelerating
  (65.9/day)"* and *"the isolation pipeline is decompressing (773 → 674 → 595)"*. The first is falsified —
  the ledger now runs at **105.1 cases/day (7 d)**, its highest sustained rate, roughly **21×** the 2018-20
  daily average (3481 cases over ~23 months ≈ 5/day). The second can no longer be observed: the
  `suspected_cases_in_isolation` column stops at 2026-08-11 (570) and
  `suspected_cases_under_investigation` at 2026-08-05 (14 673). Not reverted all the way to 0.860 because
  κ̂ (0.480 → 0.535) and the outcome-resolved share (0.652 → 0.680) are real completeness gains.
* **known/true — Beta(mean 0.850, sd 0.075)**, shaded down from 0.855 and slightly widened from sd 0.073.
  Deaths that never generate any alert at all: concealed or unsafe burials, distrust-driven avoidance, and
  deaths in insecure/M23-affected zones. B10 shows **68%** of DRC EVD deaths occur outside ETCs, i.e. in
  exactly the setting where an alert is optional; B3c shows that community BDBV deaths escaping testing carry
  a **93.8%** CFR, so they are real deaths rather than misclassification. At **58.4 deaths/day** this is the
  heaviest load yet on community burial and alert capacity, and the two pipeline columns that would show the
  strain have gone dark. There is **no in-repo measurement** of this quantity, so the prior stays
  deliberately wide.
* Product (mean ≈ 0.734) plus a logit-scale structural shock (sd 0.10) for model error →
  **ρ_d = 0.740, 50% [0.676, 0.798], 90% [0.575, 0.867].**

### 4.3 Signal D3 — testing/investigation backlog, harmonisation batches, contact-tracing gaps (widens both)

* **Pipeline visibility has degraded.** `national_suspected_cases_under_investigation` grew
  **8382 (07-13) → 12 010 (07-25) → 14 673 (08-05)** — ≈**3.6 pending investigations per confirmed case** —
  and has not been reported since; `national_suspected_cases_in_isolation` stops at **570 (08-11)**. Most
  alerts are non-EVD, but a nonzero fraction of this pool is lost **permanently** (abscondment, death and
  burial before sampling, loss to follow-up) rather than merely resolved late. Last run could watch the
  isolation count fall (773 → 674 → 595) and read it as decompression; that observation is no longer
  available, which is a reason to widen.
* **Suggestive but not load-bearing:** if my reading of §1(b) is right and the stray 634 / 749 / 777 values
  on 08-12..08-14 are `suspected_cases_in_isolation`, then isolation rose 570 → 634 → 749 → 777 over three
  days, i.e. the pipeline is **re-pressurising**. Because the column identity is an inference rather than a
  label, this is used only to **widen** and to justify not repeating last week's optimistic nudge — never as
  a quantitative input.
* **Contact-follow-up gap (B8b).** The best DRC-specific measurement of this mechanism is a unilist
  capture–recapture on the 2018–2020 outbreak: contact tracing detected **99%** of case-patients with any
  contacts but only **48%** (207 of an estimated 434) of case-patients whose contacts became infected. Even
  in an outbreak whose *overall* ascertainment was good, the contact-tracing arm alone missed roughly half
  of the transmission-relevant cases; those had to be recovered by alerts, ETC presentation or death
  investigation. In DRC 2026 the case load per tracer is far higher, so this bounds how much credit the
  contact-tracing arm can be given and is a key reason ρ_c's 90% interval extends down to 0.41.
* The **2026-07-21 → 07-22 step** — cases 2536 → 2905 (+369, +14.5%) with deaths 1033 → 1269 (+236, +22.8%),
  an implied **batch CFR of 64%** — was a retrospective harmonisation of a death-heavy tranche. Most of that
  is *backfill* (out of scope here), but a batch that death-heavy is direct evidence that community deaths
  enter the ledger late, and that some never enter at all.
* Recent incremental CFR (0.527–0.558 across all four windows, §4.1) is the same signal, now **stable** at
  the anchor rather than ambiguous. Because it tightened rather than pointed both ways, this run lets it
  contribute a small upward move to p_obs (0.508 → 0.515) in addition to widening.
* D3/B8b otherwise widen intervals (the logit shocks in §4.5) rather than move medians.

### 4.4 Signal D4 — analogue prior on EVD case reporting rate (→ **cases**)

Independent of the CFR route. Anchors: B8 capture–recapture 0.26 (227/876; cited as 0.33 by B6, early-epidemic
worst case); B7 CDC 0.40; B6 districts 0.27–0.68 in Oct-2014 rising to **≥0.83 in all districts by
March 2015**; Scarpino 0.83; B9's ≈0.83 ceiling even inside a followed contact cohort; and B12's
DRC-specific **0.68–0.96** for North Kivu 2018-19.

DRC 2026 is adjusted **upward** from the West-Africa early-epidemic mass (standing EVD surveillance and
laboratory architecture, daily national SitReps, a large visible alert pipeline) but **downward** from B12's
DRC-2018-19 range, because the 2026 case load is ~21× the 2018-20 daily average and the zone is insecure.

**Held at 0.600 this run** rather than nudged further up. Last run raised it 0.585 → 0.600 on B6's
maturation finding (reporting rates rose in *every* district as the response matured), justified by "this
response is ~12 weeks old, incidence is falling and the isolation backlog is shrinking". The maturation
credit is already banked and the response is now ~13 weeks old, but B6 observed maturation **alongside a
declining epidemic** — Sierra Leone's rates climbed as incidence collapsed. Here incidence is at its highest
sustained level, so the co-justification has reversed and no further credit is warranted. sd widened
0.132 → 0.135 for the loss of pipeline visibility. → **ρ_c^D4 ~ Beta(mean 0.600, sd 0.135)** →
**0.606, 50% [0.508, 0.699], 90% [0.368, 0.812]**.

### 4.5 Combination (DRC)

400 000 Monte-Carlo draws, seed 20260818. ρ_d as in §4.2. For cases, D1 and D4 were averaged on the logit
scale with weights **0.60 (D1, the outbreak-specific signal) / 0.40 (D4, the analogue prior)**, plus a
logit-normal structural shock (sd 0.18) for benchmark/delay-pmf/model choice and the D3+B8b widening;
clipped at ≤0.97.

| Signal | median | 50% | 90% |
|---|---|---|---|
| D1 CFR-ratio ρ_c | 0.565 | 0.481 – 0.659 | 0.375 – 0.813 |
| D4 analogue ρ_c | 0.606 | 0.508 – 0.699 | 0.368 – 0.812 |
| **Combined ρ_c** | **0.587** | **0.514 – 0.661** | **0.414 – 0.773** |
| **ρ_d** | **0.740** | **0.676 – 0.798** | **0.575 – 0.867** |

**Non-circular cross-check.** Inverting the CFR identity through the *analogue* prior gives an independent
read on deaths: ρ_d = ρ_c^D4 × p_obs/p_bench → median **0.772**, against the D2 mechanistic build of
**0.740**. Two routes built from disjoint evidence (D2 from probable-death shares and community-death
benchmarks; D4 from external reporting-rate studies, propagated through this outbreak's own CFR) agree to
within **0.032** — a wider gap than last run's 0.009, because p_obs rose while D4 was held flat. The
analogue route mildly suggests deaths may be *better* ascertained than the mechanistic build allows; the gap
is well inside ρ_d's 50% interval and is carried as uncertainty. ρ_d in the CSV comes from D2 alone, so the
primary path is not circular.

**Implied corrected totals (context only, not an output):** true cases ≈ **8 425**
(90% 6 400–11 934) vs 4945 reported; true deaths ≈ **3 142** (90% 2 682–4 042) vs 2325 reported. Implied
*true* crude CFR ≈ **0.378** against a reported crude 0.470 — and 0.378 × (0.515/0.470) = **0.414 ≈ p_bench**
(pooled 0.410), confirming internal coherence.

---

## 5. Uganda

### 5.1 Cases

* **The CFR route points the opposite way and is therefore not used as a multiplier.** All 20 confirmed
  cases have resolved outcomes (18 recoveries + 2 deaths), so no delay adjustment is needed:
  **p_obs = 2/20 = 0.100** (Clopper–Pearson 95% CI 0.012–0.317). Against p_bench = 0.400 the ratio
  p_bench/p_obs = 4.0, above 1 even at the upper CI bound (0.400/0.317 = 1.26). Uganda's CFR is also far
  below the 40% seen among acute-confirmed BDBV cases in Uganda 2007 (B3b) and the 33.6% for the whole
  2007 outbreak (B3a). The CFR therefore provides **no evidence of case under-ascertainment**; it indicates
  Uganda captured mild cases and/or treated early.
* **Surveillance-performance signals (all in-repo, all strong, all unchanged):** 594/604 alerts verified
  (**98.3%**); 821/831 contacts completed 21-day follow-up (**98.8%**); 0 active contacts; 0 current
  admissions; 2482 persons tested = **124 tests per confirmed case**; 5465 travellers screened at the border.
* **Held essentially FLAT this run — the weekly ratchet is deliberately stopped.** The prior three runs
  raised ρ_c by +0.010 and +0.011 on elapsed-time-since-last-case. That reasoning has now been largely
  exhausted, and continuing it would asymptote towards perfect ascertainment on no new information.
  Uganda's undercount is a **permanent, May–June-phase quantity**: mild cases that never presented while
  transmission was live. Elapsed time bounds only the probability of a large *ongoing* undetected chain, and
  that was already bounded when the 42-day mark passed last run; **51 → 58 days adds very little**.
* **Two new negatives offset the small gain.** (i) The dashboard has now been static for **21 days**
  (`dashboard_updated_relative = "Updated 21 days ago"`, up from "10 days ago"), so "no new cases" and "no
  new updates" are observationally indistinguishable. (ii) DRC-side importation pressure is at its highest
  yet — 105 cases/day across a border with 2105 recorded inbound travellers — and 15 of Uganda's 20 cases
  were imported from a setting whose own case ascertainment is only ~0.59.
* **Residual risk:** mild/self-resolving cases that never presented would not show up in any of these
  metrics; B9's ~17% of symptomatic contacts with unrecognised EVD applies even to well-followed cohorts,
  implying an ≈0.83 ceiling.
* → **ρ_c ~ Beta(mean 0.876, sd 0.087)** (sd widened from 0.085) → **median 0.894, 50% [0.829, 0.942],
  90% [0.707, 0.981]**. Deliberately **not** 1.0: near-perfect metrics constrain but do not prove complete
  ascertainment, and a dashboard frozen for three weeks is not the same as an actively confirmed zero.

### 5.2 Deaths

Death ascertainment *among known cases* is complete (all 20 outcomes recorded). Missed deaths can therefore
only come from entirely missed cases, and those are selected towards mild illness — a fatal VHF in a district
under declared-outbreak surveillance is very likely to generate one of the 604 alerts. Modelled explicitly:

```
missed_cases  = 20 × (1/ρ_c − 1)
CFR among missed cases                         ~ Beta(mean 0.20, sd 0.08)   # below the 0.40 BDBV benchmark: fatal cases alert
P(missed case's death still found post mortem) ~ Beta(mean 0.55, sd 0.15)
missed_deaths = missed_cases × CFR_missed × (1 − P_found)
ρ_d           = 2 / (2 + missed_deaths)
```

→ **ρ_d median 0.917, 50% [0.848, 0.960], 90% [0.698, 0.989]**. The median sits **above** the case rate but
with a **fatter left tail**: with only 2 reported deaths, a single missed death drops ρ_d to 0.67, which is
what the 90% lower bound encodes.

**Implied corrected totals (context only):** true cases ≈ **22.4** (90% 20.4–28.3) vs 20 reported;
true deaths ≈ **2.2** (90% 2.0–2.9) vs 2 reported.

---

## 6. Why cases and deaths differ, and why the countries differ

* **Deaths are better ascertained than cases in both countries** (DRC 0.740 vs 0.587; Uganda 0.917 vs 0.894).
  A death is a salient, alert-generating, burial-team-visible event actively sought by post-mortem swabbing;
  a mild or atypical case that recovers at home never enters the system (B9). The elevated delay-adjusted
  CFR in DRC (0.515 against a 0.400 benchmark) **is** the arithmetic footprint of that asymmetry: the D1
  identity forces ρ_d/ρ_c = p_obs/p_bench = 0.515/0.400 = **1.29**, which is not an assumption but a
  measurement from this outbreak's own ledger, and it widened from 1.27 last week. The *realised* median
  ratio in the CSV is slightly smaller, 0.740/0.587 = **1.26**, because the combined ρ_c blends the D1 route
  (weight 0.60) with the D4 analogue prior (0.40) and a structural shock, and a median of ratios is not the
  ratio of medians. The two mechanisms are genuinely different: cases are lost mainly to
  **non-presentation** (mild illness, distrust, access), deaths mainly to **non-swabbing** (community death,
  burial before sampling, the confirmed-only ledger definition).
* **DRC is far worse ascertained than Uganda** on both metrics: ~105 confirmed cases/day into a system with
  ~3.6 pending investigations per confirmed case, ~68% of EVD deaths occurring outside ETCs, unsafe burials,
  insecure/M23-affected zones, a confirmed-only death ledger that structurally omits probable deaths (B5),
  a contact-tracing arm that even in a better-resourced DRC outbreak found only ~48% of transmission-relevant
  cases (B8b), and visible harmonisation batches. Uganda has 20 cumulative cases, 124 tests per case, 98%+
  alert verification and contact follow-up, and no case for 58 days.
* **Uganda's death gap is narrower than its case gap at the median but wider in the tail**, driven purely by
  small-number granularity (2 deaths).

---

## 7. Main uncertainties

1. **p_bench (BDBV expected CFR) remains the single most influential assumption** for DRC cases. Applied
   benchmark: **pooled primary-literature BDBV CFR 73/178 = 41.0%** (B3a Uganda 2007 39/116 = 33.6%;
   B3c Isiro 2012 34/62 = 54.8%), carried as Beta(0.400, sd 0.065) spanning CEPI's 0.30–0.50 (B2). Fixing
   p_bench and re-running the synthesis: p_bench = 0.30 → combined DRC ρ_c **0.502** (D1 route alone 0.429);
   0.35 → **0.545**; 0.40 → **0.589**; 0.45 → **0.633**; 0.50 → **0.680** (D1 alone 0.715). The whole CEPI
   range therefore moves the case reporting rate by roughly ±0.09 around the central 0.587, the D4 analogue
   prior damping the swing. Note the historical benchmark is itself a CFR among *ascertained* cases in
   earlier outbreaks, and B3a shows those ledgers were heavily incomplete (only 42 of 192 suspected cases
   were lab-positive in Uganda 2007); if their probable cases were skewed towards fatal community cases —
   B3c says exactly that, probable community CFR 93.8% — the benchmark is **inflated** and the true DRC ρ_c
   is **lower** than estimated here.
2. **The D/R transposition repair (§1b) is a judgement call**, though a strongly supported one. If instead
   the 08-12..08-14 rows were genuine, the death ledger would have been restated downward by ~1500 and every
   estimate here would be wrong. The repair is defended by three independent facts: cumulative counts cannot
   fall by 70% and recover; the "recovered" values are the exact monotone interpolant of the deaths series
   between two authoritative endpoints (GitHub 08-11 and SitRep n°93 08-15); and the residual values
   (634/749/777) match a different indicator's observed range. The 08-15 anchor row itself is unaffected.
3. **Delay pmfs are Zaire-ebolavirus, West-Africa 2014 parameters (B1)** applied to a report-date (not
   onset-date) series for a different species in a different health system. The free-delay back-calculation
   again pushed the delay SD to its bound (30 d), i.e. the assumed pmf is genuinely misspecified; the mixture
   and sensitivity runs bound p_obs at 0.49–0.65 and that spread is propagated. Sensitivity: p_obs = 0.47 →
   ρ_c **0.621**; p_obs = 0.515 → **0.587**; p_obs = 0.55 → **0.565**; p_obs = 0.60 → **0.538**.
4. **The known/true death fraction for DRC has no in-repo measurement.** It rests on the qualitative
   two-thirds-community-deaths benchmark (B10) plus the probable-death shares from B4/B3a+b/B3c, with a
   deliberately wide Beta(0.850, 0.075).
5. **Pipeline visibility has degraded.** `suspected_cases_under_investigation` has not been reported since
   2026-08-05 and `suspected_cases_in_isolation` since 2026-08-11. The two columns that most directly show
   whether the response is decompressing or re-pressurising are dark at the anchor, which is why D3 widened
   rather than moved medians, and why last week's optimistic nudges were reversed rather than extended.
6. **Backfill vs permanent undercount are entangled in this ledger.** The 07-22 step (+369 cases/+236 deaths),
   the monotone rise then plateau of the expanding-window cCFR, and the stable incremental CFR of 0.53–0.56
   all show the system is still integrating death-heavy tranches. The medians may be conservative if a
   similar unintegrated pool exists at the anchor and part of it is never recovered.
7. **Definition of "true cases".** The target is *symptomatic* BDBV disease meeting the case definition.
   Asymptomatic/paucisymptomatic infection (B11: 3.3% seroprevalence in symptom-free contacts; 6% of contacts
   in B9) is deliberately excluded; including it would push both countries' case reporting rates lower.
8. **The D4 analogue prior mean (0.600) is a judgement call** anchored on studies from other outbreaks and
   other species. Sensitivity: D4 mean 0.50 → combined ρ_c **0.543**; D4 mean 0.70 → **0.634**.
9. **Uganda's 2-death denominator** makes ρ_d fundamentally discrete; the continuous distribution used here
   smooths it. Uganda's `cfr_missed` (0.20) and `p_found` (0.55) priors are assumptions with no in-repo
   evidence.
10. **Uganda's snapshot has not moved since 2026-07-21** and its metadata now says the dashboard itself was
    last updated 21 days before the scrape. Interpreted as a genuine plateau (consistent with 0 active
    contacts and 0 admissions), but a stalled dashboard would look identical; reflected in the widened sd and
    in the decision to hold the median flat.
11. **The D2 / D4 cross-check gap widened** from 0.009 to 0.032 (D4-implied ρ_d 0.772 vs D2 build 0.740).
    Still well inside the 50% interval, but it means the two routes are no longer near-coincident, and if the
    analogue route is right ρ_d is at the upper end of the reported band.

---

## 8. Material revisions vs the 2026-08-11 run

| Quantity | 2026-08-11 | 2026-08-18 | Why |
|---|---|---|---|
| DRC anchor | 2026-08-08 (4209 / 1916) | **2026-08-15 (4945 / 2325)** | SitRep n°93; 08-06 parse artefact excluded; **08-12..08-14 deaths/recovered transposition repaired** |
| Uganda anchor | 2026-07-28 (20 / 2) | **2026-07-28 (20 / 2)** | Dashboard unchanged; no newer snapshot exists in the repository |
| DRC incidence read | "decelerating, 65.9 cases/day (7 d)" | **105.1/day (7 d), 85.5 (14 d), 83.1 (21 d)** | The deceleration was an artefact of the 08-05..08-07 reporting gap. The 7-day rate is now the highest of all four windows |
| DRC p_obs | 0.508 | **0.515** | Nishiura rose 0.487 → **0.506** (crude CFR 0.455 → 0.470 against u_T 0.935 → 0.930); incremental CFR tightened to 0.527–0.558 across all four windows (was 0.506–0.562) |
| DRC ρ_d | 0.751 | **0.740** (−0.011) | confirmed/known reverted 0.870 → **0.863** and known/true 0.855 → **0.850**: last week's nudge rested on deceleration + a decompressing isolation pipeline, and both premises are now falsified or unobservable. Partly offset by κ̂ 0.480 → **0.535** and outcome-resolved share 0.652 → **0.680** |
| DRC ρ_c | 0.597 | **0.587** (−0.010) | Follows from a higher p_obs and a lower ρ_d in the D1 route; D4 held at 0.600 |
| DRC D4 | 0.600 (raised from 0.585) | **0.600, held** | B6's maturation effect was observed alongside a *declining* epidemic; with incidence at its highest sustained level the co-justification for a further nudge has reversed |
| Uganda ρ_c | 0.893 | **0.894** (flat) | Weekly ratchet deliberately stopped: the undercount is a fixed May–June-phase quantity, 51 → 58 days adds little, and the dashboard is now 21 days stale with importation pressure rising |
| Uganda ρ_d | 0.916 | **0.917** (flat) | Follows mechanically from ρ_c through the missed-death model |
| Method | Nishiura + back-calculation + κ sensitivity + B8b | **+ D/R transposition repair; + M2 (Russell) as the published form of the D1 identity; + 3-week back-calculation window** | The transposed rows would otherwise have inverted the entire death signal |

Direction of travel: **DRC reversed last week's modest improvement and is now slightly worse than the
2026-08-04 estimate on deaths; Uganda is flat.** DRC's case undercount factor moved 1.68 → **1.70** and its
death undercount factor 1.33 → **1.35**. The driver is not a change of method but the fact that the newest
week of data contradicts last week's central premise: incidence did not decelerate, it re-accelerated to the
highest sustained level of the outbreak, and the two surveillance-pipeline columns that would have shown
whether the response was keeping up have stopped reporting.

---

## 9. Self-check

`scripts/underreporting_selfcheck_2026-08-18.py` — **70/70 checks pass**:
header matches the schema exactly and contains no `horizon`/`days_from_anchor` column; 12 rows, 6 per
country, 4 per quantity; `forecast_date = 2026-08-18` and the per-country anchors on every row;
`reporting_rate ∈ (0,1]` with no median at 1.0; `underreporting_rate ∈ [0,1)`; `underreporting_factor ≥ 1`;
`lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on all 12 rows; cross-quantity coherence
(`underreporting_rate = 1 − reporting_rate` to ≤5e-4 and `underreporting_factor = 1/reporting_rate` to
≤5e-3, with tails flipped) for all four country × metric pairs; rates to 3 dp and factors to 2 dp; the
substantive orderings (deaths better ascertained than cases within each country; DRC worse than Uganda on
both metrics; DRC's case interval genuinely wide; Uganda's death left tail fatter than its case left tail);
a re-derivation of **both anchor rows straight from `data/processed/`** (DRC 2026-08-15 = 4945/2325 after
the artefact filter and transposition repair; Uganda 2026-07-28 = 20/2); and a **mechanical proof of the
transposition repair** — the as-written deaths column
`[1916, 2011, 2061, 2128, 634, 749, 777, 2325]` is asserted non-monotone while the repaired column
`[1916, 2011, 2061, 2128, 2184, 2214, 2272, 2325]` is asserted monotone.

`underreporting_rate` and `underreporting_factor` are computed from the **rounded** `reporting_rate`
quantiles with the tails flipped (lo50 ↔ hi50, lo90 ↔ hi90), so the three rows agree exactly at the printed
precision.
