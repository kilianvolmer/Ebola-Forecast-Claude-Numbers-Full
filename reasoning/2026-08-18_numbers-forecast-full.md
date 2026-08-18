# Four-week-ahead count forecast — 2026 Bundibugyo EVD outbreak (DRC + Uganda)

**forecast_date:** 2026-08-18 (Tuesday)
**Output CSV:** `forecasts/numbers/2026-08-18_full.csv` — 32 rows = 2 countries × 2 metrics × 2 types × 4 horizons
**Scripts:**
- `scripts/numbers_forecast_diagnostics_2026-08-18.py` — data-quality screen, column-swap repair, de-spiking, weekly/block aggregation, growth/CFR/dispersion reads, day-of-week test, leading indicators, back-test of the 2026-08-11 forecast
- `scripts/numbers_forecast_2026-08-18.py` — the 200,000-draw Monte-Carlo forecast and CSV emission (seed 20260818)
- `scripts/numbers_forecast_selfcheck_2026-08-18.py` — an **independent** validator that re-derives both anchors from `data/processed/` by its own rules and re-checks every constraint against the emitted CSV alone

**Target.** *Reported* **confirmed** cumulative cases and deaths, and the weekly increments, as they will
stand in the national reporting feeds at each horizon date. This is a forecast of **reported counts only**.
It is not a forecast of curve-shape change (`forecasts/turning_points/`), of cross-border spillover
(`forecasts/spread/`), or of true burden net of under-ascertainment (`forecasts/underreporting/`).

**Prior.** `reasoning/2026-08-11_numbers-forecast-full.md` + `forecasts/numbers/2026-08-11_full.csv` were read
as a prior and back-tested (§3). The architecture (damped growth + Monte-Carlo ensemble; Jeffreys importation
hazard for Uganda) is retained. **The prior's central claim — that the DRC curve had turned down — is
retracted: it was an artifact of a three-day reporting hole, and this week's data reject it at the 90%
level.** The central path is revised *up* by ~34% on the +4 cumulative and the growth read is re-estimated on
11-day blocks that span the hole. Nothing was copied.

---

## 1. Sources

### 1.1 Outbreak figures — repository only

| Item | File | Provenance |
|---|---|---|
| DRC daily cumulative confirmed cases / deaths / recovered / suspected / isolation / under-investigation, 2026-05-14 → **2026-08-15** | `data/processed/DRC_numerical_data_daily.csv` | INSP RDC daily SitReps, mirrored via `INRB-UMIE/BDBV2026-Data`. `DRC_numerical_data_daily_metadata.json` records raw base `https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/`, GitHub-mirror latest **2026-08-11 → 4566 cases / 2128 deaths / 918 recovered / 570 in isolation**, and INSP-scraper fallbacks for 2026-08-12…08-15 (SitReps #90–#93, e.g. `https://insp.cd/sitrep-n093-mvebdb-15-08-2026/`) |
| Uganda daily new/cumulative confirmed cases, 2026-05-15 → **2026-07-28** (66 rows, byte-identical for a third week) | `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda MoH dashboard |
| Uganda snapshot (deaths, recoveries, admissions, contacts, imported/local split, testing, screening) at **2026-07-21 and 2026-07-28** | `data/processed/uganda/numerical_data_uganda_numerical_values.csv`, `numerical_data_uganda_metadata.json` | Uganda MoH dashboard |
| Evidence that INSP SitReps get revised/superseded | `data/processed/outdated_INSP_reports.csv` (3 supersessions) | — |

Both feeds are **national-authority** sources (INSP RDC; Uganda MoH), so no WHO-vs-aggregator reconciliation
was required and none was performed. Anchors are kept **per country** and never mixed.
**No current-outbreak figure in this document or in the CSV comes from the web.**

*Revision check.* `git diff 94c18cb b9658ca -- data/processed/` shows **seven appended DRC rows (08-09 … 08-15)
and no back-revision of any existing value**. The only Uganda change is the metadata string
`dashboard_updated_relative` rolling from "Updated 10 days ago" to **"Updated 21 days ago"**, with
`dashboard_as_of_date` still 2026-07-28. So the confirmed cases/deaths series remains append-only, and the
Uganda dashboard remains frozen.

### 1.2 Data-quality screen — one row rejected, one column swap repaired

**(a) 2026-08-06 rejected again.** It is still the only row in the series where confirmed deaths exceed
confirmed cases and the only non-monotone pair (`5 cases / 53 deaths` between 3,973 and 4,209). The metadata
shows the INSP-scraper fallback path produced it (report #84, `https://insp.cd/sitrep-n084-mvebdb-06-08-2026/`,
`downloaded_report: false`). Excluded from every calculation. Together with the empty 2026-08-05 and the
missing 2026-08-07 this leaves a **three-day hole: the ledger jumps 2026-08-04 → 2026-08-08.** That hole is
the single most consequential feature of this week's analysis (§3, §4.1).

**(b) 2026-08-12/13/14 have the deaths and recovered columns transposed.** As stored:

```
2026-08-11   4566 cases   deaths 2128   recovered  918     <- GitHub mirror, clean
2026-08-12   4665         deaths  634   recovered 2184     <- scraper fallback, transposed
2026-08-13   4727         deaths  749   recovered 2214     <- scraper fallback, transposed
2026-08-14   4843         deaths  777   recovered 2272     <- scraper fallback, transposed
2026-08-15   4945         deaths 2325   recovered 1040     <- scraper fallback, clean
```

Deaths are 2,128 on 08-11 and 2,325 on 08-15, so **only the 2184/2214/2272 slot can be the deaths series** —
it is monotone between the two clean endpoints and its daily steps (+56/+30/+58/+53) carry within-step CFRs
of **0.566 / 0.484 / 0.500 / 0.520**, right on the outbreak's incremental CFR. The 634/749/777 slot is
incoherent with recovered = 918 (08-11) and 1,040 (08-15) in both directions, so **only the deaths half of
the swap is adopted and the recovered values on those three rows are discarded, not re-labelled.**
Sensitivity: dropping those three rows entirely instead of repairing them changes nothing that matters — both
endpoints of every segment read below (2,128 on 08-11 and 2,325 on 08-15) sit in unambiguous rows, so the
7-/14-/21-day death reads are identical either way (105.14/58.43, 85.50/47.71, 83.10/43.81 per day).

The independent self-check script reaches the same anchor by a different route: it applies "deaths ≤ cases"
and "both cumulative columns monotone" and lands on **2026-08-15, 4,945 / 2,325**.

### 1.3 Method / parameter sources — web, cited, re-verified 2026-08-18, no outbreak counts taken

| # | Source (accessed 2026-08-18) | What is used |
|---|---|---|
| M1 | WHO Ebola Response Team, *Ebola Virus Disease in West Africa — The First 9 Months of the Epidemic and Forward Projections*, **NEJM 2014;371:1481–95**. <https://www.nejm.org/doi/full/10.1056/NEJMoa1411100> · <https://pubmed.ncbi.nlm.nih.gov/25244186/> | Re-verified this week: **serial interval 15.3 days**; **CFR among persons with known clinical outcome 70.8% (95% CI 69–73)**. Serial interval used as the generation interval (§4.6 damping timescale, §6 R check); 70.8% is the benchmark for the resolved-case CFR read in §4.5. |
| M2 | Wallinga J. & Lipsitch M., *How generation intervals shape the relationship between growth rates and reproductive numbers*, **Proc R Soc B 2007;274:599–604**. <https://pubmed.ncbi.nlm.nih.gov/17476782/> | Gamma-GI form **R = (1 + r/b)^a**, with a = (μ/σ)² = **2.707** and b = μ/σ² = **0.1769 d⁻¹** from M1's 15.3 ± 9.3 d. Plausibility check on r only (§6). |
| M3 | Viboud C., Simonsen L., Chowell G., *A generalized-growth model to characterize the early ascending phase of infectious disease outbreaks*, **Epidemics 2016**. <https://pubmed.ncbi.nlm.nih.gov/27266847/> · <https://www.sciencedirect.com/science/article/pii/S1755436516000037> | Re-verified: GGM **C′(t) = r·C(t)^p**; for the largest West-African EVD district outbreaks the deceleration parameter had **mean p = 0.59, range 0.14–0.97**, i.e. sub-exponential growth is the norm. Justifies a *damped* growth term rather than extrapolating a constant r. |
| M4 | Viboud C. *et al.*, *The RAPIDD ebola forecasting challenge: synthesis and lessons learnt*, **Epidemics 2018**. <https://www.sciencedirect.com/science/article/pii/S1755436517301275> · <https://pubmed.ncbi.nlm.nih.gov/28958414/> | Re-verified: for weekly incidence targets, **Bayesian-average ensembles outperformed any individual model**; there was **no relationship between model complexity and accuracy**, and the best short-term models were **reactive models with few parameters fitted to a short and recent part of the outbreak**. Critically for this week: **the scenario "mirroring an uncontrolled Ebola outbreak with substantial data reporting noise was poorly predicted by all modeling teams"** — which is the regime this feed is in (§4.1), and the reason the bands are wider than last week's. |
| M5 | Funk S. *et al.*, *Assessing the performance of real-time epidemic forecasts: a case study of Ebola in the Western Area region of Sierra Leone, 2014-15*, **PLOS Comput Biol 2019;15(2):e1006785**. <https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1006785> · <https://pubmed.ncbi.nlm.nih.gov/30742608/> | Re-verified: "good probabilistic calibration was achievable at short time horizons of one or two weeks ahead but model predictions were increasingly unreliable at longer forecasting horizons"; best variants calibrated **up to 2–3 weeks ahead**. Supports the strong widening at +3/+4 and the caveat in §8.12. |
| M6 | **CDC, *History of Ebola Outbreaks*.** <https://www.cdc.gov/ebola/outbreaks/index.html> | Re-verified: prior Bundibugyo-virus outbreaks **Uganda 2007 — 131 cases / 42 deaths (32%)** and **DRC 2012 — 62 cases / 34 deaths (55%)**; pooled 76/193 = **39.4%**; CDC states BDBV "causes death in about 30% of people who contract it". Outer CFR sanity band only. |
| M7 | CEPI, *Bundibugyo virus — what it is and what it is not*. <https://cepi.net/bundibugyo-virus-what-it-and-what-it-not> | Re-verified: "Previous Bundibugyo outbreaks have had case fatality rates of between 30 percent and 50 percent"; "There are no licensed vaccines for Bundibugyo virus". No ring-vaccination brake ⇒ **no sharp truncation is engineered into the path**. |
| M8 | Lau M.S.Y. *et al.*, *Spatial and temporal dynamics of superspreading events in the 2014–2015 West Africa Ebola epidemic*, **PNAS 2017;114(9):2337–42**. <https://www.pnas.org/doi/10.1073/pnas.1614595114> | Offspring distribution NB with EVD **k ≈ 0.37**; k < 1 ⇒ substantial superspreading. Used for the Uganda importation-cluster size distribution (k = 0.40). |
| M9 | Hanley J.A. & Lippman-Hand A., *If nothing goes wrong, is everything all right?*, **JAMA 1983;249:1743–5**. <https://jhanley.biostat.mcgill.ca/c607/ch08/zero_numerator.pdf> | Rule of three: with 0 events in n, the 95% upper bound is 3/n. Cross-checks the Jeffreys posterior for Uganda's zero-importation window (§7.2). |
| M10 | WHO recommended criteria for declaring the end of an EVD outbreak. <https://www.who.int/docs/default-source/inaugural-who-partners-forum/who-recommended-criteria-for-declaring-the-end-of-the-ebola-virus-disease-outbreak.pdf> | **42 days = 2 × the 21-day maximum incubation period** after the last case's second negative test/discharge. Dates Uganda's end-of-outbreak clock. |
| M11 | **New this week.** Nowcasting / right-truncation literature: *Nowcast-It: a practical toolbox for real-time adjustment of reporting delays in epidemic surveillance*, medRxiv/PMC 2025. <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/> · and McGough S.F. *et al.*, *Nowcasting by Bayesian smoothing (NobBS)*, PLOS Comput Biol 2020. <https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7162546/> | Establishes that reporting delays **"distort accurate disease forecasting during epidemics"** and that the statistical treatment of right-truncated surveillance data traces to the actuarial/survival formulations of Taylor (1985) and Lawless (1994). Motivates the two structural changes this week: (i) estimating growth on **11-day non-overlapping blocks that span the reporting hole** rather than on gap-interpolated daily series (§4.2), and (ii) explicitly separating the catch-up day 2026-08-09 from the underlying rate (§4.3). No numeric parameter is taken from M11. |

---

## 2. Framing

**Affected countries (both included): DRC and Uganda.**

* **DRC** — active, currently **growing**, transmission. Included.
* **Uganda** — included as a **contained-but-not-closed** chain, not an excluded medevac/imported-only record:
  the MoH snapshot shows **15 imported and 5 locally acquired** among 20 confirmed, i.e. genuine autochthonous
  transmission occurred, with 2 deaths. Transmission is interrupted (last new confirmed case **2026-06-21**;
  0 current admissions; 0 active contacts; 821/831 contacts completed 21-day follow-up). The 42-day clock
  (M10) expired **2026-08-02**; at `forecast_date` it is **58 days** since the last case and **84 days** by +4.
  The repository contains no end-of-outbreak field, so the chain is treated as open but forecast at its
  frozen level.
* **Excluded:** none. `data/processed/` contains no other country.

**Anchors** (latest reliable cumulative *confirmed* figures per country, re-derived independently by the
self-check script directly from `data/processed/`)

| Country | anchor_date | cumulative confirmed cases | cumulative confirmed deaths | naive cumulative CFR |
|---|---|---|---|---|
| DRC | **2026-08-15** (Saturday) | **4,945** | **2,325** | 0.4702 |
| Uganda | **2026-07-28** (Tuesday) | **20** | **2** | 0.10 |

**Horizons.** Week-ending day verified as **Sunday** in both scripts; `forecast_date` 2026-08-18 is a Tuesday,
so 2026-08-16 (a Sunday) is *before* the forecast date and the first horizon is 2026-08-23.

| horizon | horizon_date | weekday | days_from_anchor (DRC) | days_from_anchor (Uganda) |
|---|---|---|---|---|
| +1 | 2026-08-23 | Sunday | **8** | **26** |
| +2 | 2026-08-30 | Sunday | 15 | 33 |
| +3 | 2026-09-06 | Sunday | 22 | 40 |
| +4 | 2026-09-13 | Sunday | 29 | 47 |

`+0` = anchor_date, so `cumulative(+k) = anchor + Σ new(+1..+k)`. The DRC anchor is a **Saturday**, so the
DRC `+1` window is **8 days** (2026-08-16 … 08-23) and +2/+3/+4 are clean 7-day weeks. Uganda's anchor is
21 days old, so its +1 window is 26 days and already contains **1,503 DRC confirmed cases reported
2026-07-28 → 08-15** as fixed, known importation exposure (DRC cumulative at 07-28 interpolated as 3,442
between 07-27 = 3,360 and 07-30 = 3,605).

---

## 3. Back-test of the 2026-08-11 forecast — the prior's turn call is rejected

The prior anchored on 2026-08-08 (4,209 / 1,916) and its +1 was **2026-08-16**, one day past the end of the
current feed. The 2026-08-15 observation of **4,945 / 2,325** is already a hard floor for 08-16; nowcasting
one day at the trailing-7 de-spiked rate (105.14 cases/day, 58.43 deaths/day) gives ≈ **5,050 / 2,383**.

| DRC, cumulative @ 2026-08-16 | forecast median | 50% | 90% | est. actual | error | inside? |
|---|---|---|---|---|---|---|
| confirmed cases | 4,684 | 4,617–4,766 | 4,532–**5,002** | **≈5,050** | **+366 (+7.8%)** | 50% ✗, **90% ✗** |
| confirmed deaths | 2,162 | 2,124–2,209 | 2,077–**2,366** | **≈2,383** | **+221 (+10.2%)** | 50% ✗, **90% ✗** |

Even the hard floor (4,945 / 2,325, i.e. *ignoring* 08-16 entirely) is outside the cases 50% interval and
above the deaths median. On the **increment**, which is what the model actually forecast, the miss is much
larger: realised 08-08 → 08-15 = **+736 cases / +409 deaths**, an 8-day-equivalent of 841 / 467 against
weekly-new medians of 475 / 246 → **realised/forecast = 1.771 / 1.900**.

**Diagnosis.** The prior's entire turn call rested on the segment 2026-08-02 → 08-08 reading 67.83 cases/day
against 77.14 the week before (×0.879). But that segment is 6 days long *because three days of reports are
missing*, and the reported cumulative at 08-08 evidently did not carry the whole of the missing period: the
very next day, Sunday 2026-08-09, added **+172 cases** — 2.84× its ±4-day local median, the largest single-day
step in the series apart from the 07-22 bulk reclassification. Splicing 08-04 → 08-09 instead gives **81.6
cases/day**, not 67.8, and the "decline" disappears. This is textbook right-truncation/reporting-delay
distortion (M11).

**Error history — three rounds, oscillating sign.** Realised/forecast on the weekly-new case increment:
**0.744** (2026-07-28 round), **0.848** (08-04), **1.771** (08-11). This is not a persistent bias to correct;
it is a model that has been **over-reacting to one week of signal in a noisy feed**, which is exactly the
failure mode M4 documents for uncontrolled outbreaks with substantial reporting noise. The response this week
is therefore *structural*, not just a shift of the centre:

1. growth is estimated on **11-day non-overlapping blocks** that each span the hole cleanly (§4.2), not on
   the gap-interpolated daily series whose short-window OLS is now wildly unstable (7-day −0.0405/d,
   10-day +0.0533/d, 14-day +0.0392/d — a 0.09/day swing across three nested windows);
2. the level is anchored on the **post-hole** rate rather than the trailing-7 mean, which the 08-09 catch-up
   day inflates (§4.3);
3. the predictive is **wider at every horizon** than last week's (§4.7).

---

## 4. DRC — evidence and arithmetic

### 4.1 What the feed actually did

```
   date        cum cases   cum deaths   daily step
   2026-08-04     3973        1801
   2026-08-05      ---         ---      no usable report (backlog column only)
   2026-08-06      ---         ---      scraper mis-parse, rejected
   2026-08-07      ---         ---      no report
   2026-08-08     4209        1916      +236 / +115  over 4 days = 59.0/day
   2026-08-09     4381        2011      +172 / +95   <-- catch-up day
   2026-08-10     4449        2061      + 68 / +50
   2026-08-11     4566        2128      +117 / +67
   2026-08-12     4665       (2184)     + 99 / +56
   2026-08-13     4727       (2214)     + 62 / +30
   2026-08-14     4843       (2272)     +116 / +58
   2026-08-15     4945        2325      +102 / +53
```

The outlier rule used since 2026-07-28 (step > 3× the ±4-day local median **and** excess > 100) still flags
**exactly one day in the whole series, 2026-07-22** (+369 cases / +236 deaths, local medians 72.5 / 37.0;
excess **+296 / +199**, within-step CFR **0.671** — a bulk reclassification, kept in the anchor because the
anchor is the *reported* figure, but removed from every growth estimate). **24 dump-free days have now passed.**
2026-08-09 is a deliberate **near-miss**: ratio 2.84 (< 3) with excess 112 (> 100), so it fails the rule and is
**not** de-spiked. It is instead handled structurally, by never letting a window that starts before 08-09
define the current level (§4.3).

### 4.2 Growth: 11-day blocks, the only reads the hole does not corrupt

Four non-overlapping 11-day blocks, each bounded by an actually reported cumulative pair, de-spiked for 07-22:

| block | cases/day | deaths/day | incremental CFR |
|---|---|---|---|
| 2026-07-02 → 07-13 | **46.27** | 25.55 | 0.552 |
| 2026-07-13 → 07-24 | **69.77** | 36.45 | 0.522 |
| 2026-07-24 → 08-04 | **81.64** | 40.64 | 0.498 |
| 2026-08-04 → **08-15** | **88.36** | 47.64 | 0.539 |

Block-to-block ratios **1.508 → 1.170 → 1.082**, i.e. **r = +0.0373 → +0.0143 → +0.0072 per day**. Growth is
unambiguously **positive but decelerating, with r roughly halving every 11 days** (implied damping timescale
τ = 11/ln(0.0143/0.0072) = **16.0 d** from the last pair, 11.5 d from the first pair — both close to M1's
15.3-day serial interval).

Fitting the damped form `I(t) = I₀·exp(r_inf·t + (r₀−r_inf)·τ·(1−e^(−t/τ)))` to the four block rates at their
midpoints (t = −38.5, −27.5, −16.5, −5.5 days from the anchor):

* free 4-parameter fit (exactly identified, rms 0): **I₀ = 90.97/day, r₀ = +0.00496/d, r_inf = +0.00404/d, τ = 9.3 d**
* constrained fit with **r_inf forced to 0** (a pure plateau): **I₀ = 89.57/day, r₀ = +0.00249/d, τ = 12.4 d**, rms(log) = **0.0042**

The constrained fit is essentially perfect, so **the data are fully consistent with the reported curve
flattening onto a plateau of ≈ 90 confirmed cases/day** and cannot distinguish that from very slow continued
growth. What they do *not* support is either extreme: not the prior's decline, and not the naive log-linear
extrapolation across the blocks (r = +0.0191/d, ×1.14/week), which ignores the deceleration.

**Cross-checks that do not use the blocks.**

*Weekly de-spiked totals, week-ending Sunday:*

```
wk end 06-28   255.5   x1.065      wk end 07-26   542.5   x1.179
wk end 07-05   320.5   x1.254      wk end 08-02   540.0   x0.995
wk end 07-12   339.0   x1.058      wk end 08-09   579.0   x1.072
wk end 07-19   460.0   x1.357      wk end 08-16   564.0   6 of 7 days
```
Note that week-ending 08-09 came in at **579** (×1.072), not the 474.8 the prior estimated by scaling a 6-day
window — the single biggest input to last week's error. The current week is right-truncated (Sunday 08-16
missing). Naive 7/6 scaling gives 658 (×1.136); a day-of-week correction is ambiguous because the Sunday mean
of single-day steps since 2026-06-20 is 73.14 (ratio 1.095 to the overall 66.78) but collapses to a ratio of
**0.849** once the 08-09 catch-up day is excluded, giving 644 (×1.112). Either way the current week is up.

*Longer-window OLS on de-spiked daily incidence* (the 7/10/14-day windows are corrupted by the hole and are
reported only to show the instability): 21-day **r = +0.0136** (se 0.0106), 28-day **+0.0087** (se 0.0068),
42-day **+0.0154** (se 0.0037). All positive, all consistent with the block reads.

*GGM (M3)* is not fitted this week: it is an ascending-phase model and the relevant question here is the size
of the deceleration, which the damped form parameterises directly. M3 is used only as the justification for
damping at all.

### 4.3 Anchor incidence level I₀

Candidates for the daily reported confirmed-case rate at 2026-08-15:

| estimate | value | comment |
|---|---|---|
| trailing-21 mean | 83.10 | includes the depressed gap period |
| trailing-14 mean | 85.50 | includes the depressed gap period |
| last 11-day block (08-04 → 08-15) | 88.36 | spans the hole cleanly |
| OLS-28 fitted level at the anchor | 88.47 | |
| damped fit with r_inf = 0 | 89.57 | |
| OLS-21 fitted level at the anchor | 90.91 | |
| free damped fit to the four blocks | 90.97 | |
| **adopted I₀** | **92.00** | |
| post-hole 6-day block (08-09 → 08-15) | 94.00 | every day observed, excludes the catch-up |
| last 4 days (08-11 → 08-15) | 94.75 | |
| trailing-7 mean | 105.14 | **inflated by the 08-09 catch-up day — not used** |

**I₀ = 92.0/day**, sitting between the trend-fitted levels (88.5–91.0) and the two clean post-hole segments
(94.0–94.8). `I₀ ~ lognormal(log 92.0, 0.11)`, whose 90% interval **[76.8, 110.3]** covers every candidate in
the table including the discarded trailing-7.

### 4.4 Reported flows all moved the same way

| indicator | reading | direction |
|---|---|---|
| **recoveries** | 776 (08-04) → 828 (08-08) → 918 (08-11) → **1,040 (08-15)**; 30.8/day over 08-10 → 08-15, against 16.8/day at the start of August | **accelerating** |
| confirmed deaths | 37.0/day (08-01 → 08-08) → **58.4/day (08-08 → 08-15)**; 49.25/day over the last 4 days | rising |
| suspected cases **in isolation** (stock) | 674 (08-04) → 595 (08-08) → 704 (08-09) → 716 (08-10) → **570 (08-11)**; no reading after 08-11 | **noisy, uninformative** |
| suspected cases **under investigation** (backlog) | 13,393 (08-04) → **14,673 (08-05)**; no reading since | large, stale |
| suspected-case daily **inflow** | ~270/day at 08-04; no reading since | stale |

Every *flow* that is still being reported (confirmations, deaths, recoveries) accelerated over the last week —
which is what distinguishes a genuine level shift from a pure reporting catch-up, since a catch-up in
confirmations alone would not lift recoveries. The two indicators the prior leaned on most (isolation stock,
backlog) have both **stopped being reported** after 08-11 and 08-05 respectively, and the isolation series was
already bouncing 595 → 704 → 716 → 570 in four days. They are given no weight this week; the backlog's last
value (**14,673 suspected under investigation against 4,945 confirmed**) is retained only as justification for
the fat right tail.

### 4.5 Deaths and CFR

De-spiked incremental CFR:

```
weekly, full weeks:   06-28 0.440   07-05 0.441   07-12 0.584   07-19 0.539
                      07-26 0.500   08-02 0.500   08-09 0.525   (08-16 partial 0.557)
11-day blocks:        0.552   0.522   0.498   0.539
trailing windows:     7 d 0.5557    14 d 0.5581    21 d 0.5272    28 d 0.5190
naive cumulative at the anchor:  2325/4945 = 0.4702   (0.455 a week ago -- rising)
CFR among RESOLVED cases:        2325/(2325+1040) = 0.6909
```

* **Lag structure, re-estimated on 12 complete weeks:** corr(log weekly deaths, log weekly cases) is highest
  at **lag 0** (**0.9674**, vs 0.9135 at 1 week and 0.8855 at 2 weeks). Pooled incremental CFR 0.444 (lag 0),
  0.516 (lag 1), 0.597 (lag 2). The resolved-case CFR of **0.6909** remains almost exactly M1's known-outcome
  70.8%, confirming that deaths are ascertained ahead of recoveries in this ledger.
* **Adopted:** deaths driven **contemporaneously** with reported cases plus a **small one-week lag
  component** — the case rate feeding deaths in window *k* is `(1−w)·rate_k + w·rate_{k−1}` with
  `w ~ Beta(2, 8)` (mean 0.20), unchanged in form from last week.
* CFR level per draw ~ **N(0.535, 0.045)**, weekly drift ~ N(0, 0.010), clipped to [0.32, 0.72]. The centre is
  raised from 0.503 because the incremental CFR has drifted up for three straight weeks
  (0.500 → 0.500 → 0.525 → 0.557 partial) and the trailing-14 read is 0.558; 0.535 sits between the trailing-21
  (0.527) and trailing-14 (0.558) and above the 4-block mean (0.528). On a near-flat curve the lag mixture
  barely moves it, giving an implied incremental CFR of **0.529–0.537** on the median path.
* Batch-dump cases convert at CFR ~ N(**0.67**, 0.08) (observed 199/296 = 0.672 inside the 07-22 step).
* **Sanity band.** Historical BDBV CFR 30–55% (M6/M7, pooled 39.4%). A *confirmed-only* ledger in which deaths
  are ascertained faster than recoveries must sit **above** the true infection CFR, so a reported incremental
  CFR near 0.53 against a naive cumulative CFR of 0.470 is what is expected.

### 4.6 Model specification (DRC)

Damped-growth daily de-spiked incidence (M3-motivated), Monte-Carlo ensemble (M4), 200,000 draws, seed
20260818:

```
r(t) = r_inf + (r0 - r_inf) * exp(-t / tau)
I(t) = I0 * exp( r_inf*t + (r0 - r_inf)*tau*(1 - exp(-t/tau)) )
```
with window totals taken as exact integrals of `I(t)` on a 0.25-day grid.

| parameter | draw | rationale |
|---|---|---|
| `I0` | lognormal(log **92.00**, **0.11**) cases/day | §4.3; 90% [76.8, 110.3] spans every level estimate |
| `r0` | N(**+0.004**, **0.014**) /d | Centre sits between the two block fits (+0.0025 forced-plateau, +0.0050 free) and below the last observed block ratio (+0.0072), i.e. it does **not** extrapolate the last block. sd from the spread across the recent estimators (+0.0025, +0.0040, +0.0050, +0.0072, +0.0087, +0.0136) combined with their sampling se: 90% span **[−0.019, +0.027]/d = ×0.88–×1.21/wk**; **39% of draws have r0 < 0**. |
| `r_inf` | N(**−0.008**, **0.022**) /d | Asymptotic growth. Centre implies ×0.946/week, a mild decline, motivated by the monotone deceleration of r (+0.0373 → +0.0143 → +0.0072) and by accelerating recoveries. 90% span [−0.044, +0.028]/d; **36% of draws have r_inf > 0** (growth persists). |
| `tau` | lognormal(log **14** d, 0.45) | fitted 9.3–12.4 d; M1's serial interval 15.3 d; 90% ≈ [6.7, 29.3] d |
| reporting staleness `L` | 0/1/2/3 d w.p. **0.857/0.071/0.048/0.024**, persistent per draw | **Measured, not assumed**: for every calendar day in the last 42, the age of the newest usable record. Mean 0.238 d. All **6** of the last 6 Sundays carry a same-day record, so this is conservative for Sunday horizons. |
| batch dump | per 7 days: Bernoulli(**0.12**) × lognormal(log 290, 0.60) cases, scaled to window length | empirical base rate 1 dump in 13.5 weeks = 0.074/wk, uplifted ~1.6× because 14,673 suspected cases remain a large reservoir; median size 290 ≈ the one observed excess (296) |
| count noise | negative binomial (gamma-Poisson) with **empirically estimated daily dispersion**: cases **k = 9.00**, deaths **k = 11.00**; a window of *n* days uses k = n·k_daily | estimated on the 21 genuinely observed consecutive-day increments in the last 28 days: var/mean 9.94 (cases) / 4.77 (deaths) ⇒ k_daily 9.71 / 12.41; the 21-day reads are 9.06 / 11.07. The **wider** of each pair is adopted. ⇒ ~13% CV on a weekly case total against a 9.95% sd of the log residual of weekly totals about a 3-week centred trend. |
| regime noise | ×lognormal(0, **0.075**) | shared multiplicative reporting-regime noise applied to cases and deaths together so they stay correlated; **raised from 0.06** after a week in which the feed lost 3 days, transposed two columns and dumped a catch-up day |
| CFR | §4.5 | deaths = NB(CFR·(lag-mixed case rate)·window + CFR_batch·batch); cumulative deaths capped at cumulative cases |

### 4.7 Scale check on the central path

29-day increment from the anchor (4,945 / 2,325) under alternative extrapolations, with the probability the
forecast's +4 cumulative-case predictive assigns to reaching that level:

| assumption | cum 2026-09-13 | P(forecast ≥ this) |
|---|---|---|
| flat at trailing-21 (83.10/day) | 7,355 | 0.717 |
| flat at trailing-14 (85.50/day) | 7,424 | 0.677 |
| **damped fit with r_inf forced to 0 (pure plateau)** | **7,592** | 0.575 |
| **posterior median reported (this forecast)** | **7,638** | 0.546 |
| flat at the post-hole 6-day block (94.0/day) | 7,671 | 0.526 |
| **free damped fit to the four 11-day blocks** | **7,761** | 0.474 |
| flat at trailing-7 (105.14/day) | 7,994 | 0.348 |
| last weekly ratio ×1.10 sustained for four weeks | 8,700 | 0.108 |

The median sits **between the two damped block fits** and just below "flat at the clean post-hole rate" — i.e.
essentially *"the curve holds its current level and bends very gently down"*. It implies the reported outbreak
grows **+54.5% in four weeks** (4,945 → 7,638), against **+98.3%** de-spiked over the preceding four weeks
(2,344 at 07-18 → 4,649 de-spiked). The gentle bend is *fitted*, not imposed: 39% of draws have r0 < 0 and
36% have r_inf > 0, and the 90% band at +4 spans 6,736 (a real turn-down, 61.8/day sustained) to 9,019
(140/day sustained).

Median 7-day-equivalent path and the daily rate it implies:

```
+1 (8 d)  743 new  =  92.9/day   7-day-equiv 650   x0.988 on the clean post-hole rate (94.0/day)
+2 (7 d)  663 new  =  94.7/day                     x1.020
+3 (7 d)  652 new  =  93.1/day                     x0.983
+4 (7 d)  635 new  =  90.7/day                     x0.974
```

The +1 7-day-equivalent (650) is **below** the raw last-week total of 736 only because 736 contains the 08-09
catch-up; measured against the clean 08-09 → 08-15 rate the +1 window is **flat (×0.988)**. The rate peaks in
window +2 and then declines ~2%/week — the damped fit's own shape, not an imposed turning point.

---

## 5. Results

`forecasts/numbers/2026-08-18_full.csv`

### DRC (anchor 2026-08-15: 4,945 cases / 2,325 deaths)

| metric | type | +1 (08-23, 8 d) | +2 (08-30) | +3 (09-06) | +4 (09-13) |
|---|---|---|---|---|---|
| cases | new | **743** [637–869] (500–1151) | **663** [560–794] (442–1093) | **652** [525–817] (385–1148) | **635** [479–842] (318–1261) |
| cases | cumulative | **5,688** [5582–5814] (5445–6096) | **6,351** [6163–6577] (5938–6998) | **7,003** [6711–7347] (6370–7948) | **7,638** [7221–8138] (6736–9019) |
| deaths | new | **393** [330–470] (252–660) | **355** [293–435] (223–631) | **350** [277–445] (198–652) | **341** [255–459] (167–706) |
| deaths | cumulative | **2,718** [2655–2795] (2577–2985) | **3,073** [2959–3213] (2827–3486) | **3,423** [3252–3630] (3052–4000) | **3,764** [3524–4052] (3244–4567) |

*(brackets = 50% interval, parentheses = 90% interval)*

Implied **cumulative** CFR on the median path: 0.4778 → 0.4839 → 0.4888 → **0.4928** (per-draw 90% interval at
+4: **0.461–0.534**). Implied **incremental** CFR: 0.529 → 0.535 → 0.537 → 0.537 (per-draw 90% at +4:
0.398–0.714). Both sit inside the data-supported band: observed weekly incremental CFR 0.500/0.500/0.525 over
the last three full weeks, 0.557 in the truncated current week, trailing-14 0.558, trailing-21 0.527, and a
naive cumulative CFR of 0.470 at the anchor that has been rising ~0.005/week.

Interval widths, all non-decreasing with horizon:

```
cases  cumulative  50%   232 -> 414 -> 636 ->  917      90%   651 -> 1060 -> 1578 -> 2283
deaths cumulative  50%   140 -> 254 -> 378 ->  528      90%   408 ->  659 ->  948 -> 1323
```
At +4 the 90% band is +18%/−12% of the median on cases and +21%/−14% on deaths. On the weekly-new predictive
the implied log-sd runs **0.253 → 0.270 → 0.332 → 0.419** — wider than last week's at every horizon.

### Uganda (anchor 2026-07-28: 20 cases / 2 deaths)

| metric | type | +1 (08-23) | +2 (08-30) | +3 (09-06) | +4 (09-13) |
|---|---|---|---|---|---|
| cases | new | **0** [0–0] (0–2) | **0** [0–0] (0–2) | **0** [0–0] (0–2) | **0** [0–0] (0–2) |
| cases | cumulative | **20** [20–20] (20–22) | **20** [20–21] (20–23) | **20** [20–21] (20–24) | **20** [20–21] (20–25) |
| deaths | new | **0** [0–0] (0–1) | **0** [0–0] (0–1) | **0** [0–0] (0–1) | **0** [0–0] (0–1) |
| deaths | cumulative | **2** [2–2] (2–3) | **2** [2–2] (2–3) | **2** [2–2] (2–3) | **2** [2–2] (2–3) |

---

## 6. R sanity check

Converting the growth reads to R with M2's gamma-GI formula and M1's 15.3 ± 9.3 d serial interval
(a = 2.707, b = 0.1769 d⁻¹):

| r (per day) | source | R |
|---|---|---|
| +0.0373 | 11-day block ratio 1 (early July) | 1.68 |
| +0.0143 | 11-day block ratio 2 (mid July) | 1.23 |
| +0.0136 | 21-day OLS | 1.22 |
| +0.0087 | 28-day OLS | 1.14 |
| +0.0072 | 11-day block ratio 3 (most recent) | **1.11** |
| **+0.004** | **adopted r0** | **1.06** |
| **−0.008** | **adopted r_inf** | **0.88** |

So the adopted central path corresponds to **R ≈ 1.06 falling toward ≈ 0.88** — a response that is bringing
transmission to the threshold but has not yet clearly crossed it. That is entirely ordinary for a controlled
but not-yet-contained EVD outbreak, and well inside the range implied by M1's country R₀ estimates (1.71–2.02)
under a partially effective response. This is a *plausibility* check on the reported-count model, not an
independent transmission estimate.

---

## 7. Uganda — evidence and arithmetic

### 7.1 State at anchor (2026-07-28) — the feed has now been frozen for three weeks

* Cumulative confirmed **20**, deaths **2**, recoveries **18**, **current admissions 0**, **active contacts
  under follow-up 0**, 821/831 contacts completed 21-day follow-up, 604 alerts (594 verified), 2,482 persons
  tested, 5,465 travellers screened.
* Last new confirmed case **2026-06-21** — **37 consecutive zero-case reporting days** to the end of the
  series, **58 days** before `forecast_date`, **84 days** by +4.
* 42-day rule (M10): 2026-06-21 + 42 d = **2026-08-02**, now 16 days past. An end-of-outbreak declaration is
  overdue and would freeze the ledger at 20 / 2 by construction.
* Realised CFR **2/20 = 0.10**, far below pooled historical BDBV 39.4% (M6) — early detection and care.

**⚠ The Uganda feed has not moved for a third consecutive week.** `numerical_data_uganda_cases.csv` still has
**66 rows ending 2026-07-28** and is byte-identical to the file used in the two previous rounds; the 07-21 and
07-28 dashboard snapshots are identical on **every** field; and the only change anywhere in
`data/processed/uganda/` since last week is `dashboard_updated_relative` rolling from "Updated 10 days ago" to
**"Updated 21 days ago"** while `dashboard_as_of_date` stayed at 2026-07-28. That is the signature of a
dashboard that has stopped being updated, not of a surveillance system reporting zeros. Two consequences,
pulling opposite ways, both applied: the importation *hazard* is not allowed to fall further on the strength
of these zeros, while the probability that a real event becomes *visible in this feed* by a horizon date is
discounted to **0.70 per window** (down from 0.75 last week, tracking the extra week of staleness).

**Median forecast: no change. 0 new cases and 0 new deaths at every horizon; cumulative stays 20 / 2.**
The entire question is the upside.

### 7.2 Importation hazard — the upper tail

Calibrated on the in-repo record, with DRC reported confirmed cases as the exposure metric:

| phase | window | DRC new confirmed | Uganda new confirmed | rate per source case |
|---|---|---|---|---|
| 1 — pre-hardening | 2026-05-14 → 06-21 | 1,040 | 20 | **0.01923** |
| 2 — hardened, PoE screening | 2026-06-21 → **08-15** | **3,897** | **0** | Jeffreys Gamma(0.5, 3897): mean **1.283e-4**, median 5.83e-5, **95th 4.95e-4** |

Phase-1's rate applied to phase-2 exposure would have predicted **74.9** importations; **0** occurred. Rule of
three (M9): 3/3,897 = **7.70e-4**, so the Jeffreys 95th (4.95e-4) is the *tighter* of the two — the tail is not
artificially inflated. Phase 2 gained 736 more zero-event source cases this week, so the posterior mean fell
from 1.582e-4 to 1.283e-4.

Model: `λ` = the Jeffreys phase-2 posterior ("controls hold") with an **absorbing control-erosion** scenario
(`λ ~ Gamma(2, mean 1.4e-3)`, ≈ 1/14 of the phase-1 rate) of cumulative probability
**0.030 / 0.055 / 0.085 / 0.115** at +1…+4. This ladder is **raised** from last week's 0.020/0.040/0.065/0.090
for one reason: last week's reduction was justified by DRC's caseload "now declining rather than plateauing",
and that premise has been retracted (§3). With DRC growing again and pushing ~2,700 simulated cases of
exposure across the four windows, cross-border pressure is higher, not lower. Exposure is the **simulated DRC
reported new cases**, correlated draw-by-draw with the DRC forecast; the +1 window additionally contains the
**1,503** DRC cases already reported 07-28 → 08-15. Cluster size per event = index + NegBin secondaries, mean
**0.35** (Uganda's own 15 imported → 5 local = 0.333) with dispersion **k = 0.40** (M8, EVD k ≈ 0.37).
New-case CFR ~ Beta(2, 6) (mean 0.25, 90% ≈ 0.06–0.52), straddling Uganda's realised 0.10 and pooled
historical BDBV 0.394.

Resulting posterior probabilities of **any** new *reported* Uganda confirmed case by horizon:
**0.185 / 0.256 / 0.310 / 0.356**; of any new death: **0.060 / 0.089 / 0.115 / 0.140**.
P(cumulative cases ≥ 22) = 0.078 / 0.128 / 0.171 / 0.212 and P(≥ 25) = 0.012 / 0.028 / 0.045 / 0.065, which is
what sets `hi90` = 22 / 23 / 24 / 25. P(cumulative deaths ≥ 3) = 0.060 / 0.089 / 0.115 / 0.140, so the
cumulative-deaths `hi90` of 3 is a **genuine q95 at every horizon** this week (last week it was the
anti-collapse floor at +1).

*Revision from last week.* These are **higher** (0.140/0.196/0.237/0.273 a week ago), for two reasons in order
of size: (i) DRC exposure over the four windows is now ~2,700 simulated cases instead of ~1,500, and (ii) the
erosion ladder was restored. Both are consequences of retracting the DRC turn call, partly offset by the
tighter Jeffreys posterior and the lower visibility factor.

---

## 8. Key assumptions, and where the data are thin

1. **The prior's turn call was wrong, and this week's model is built to be harder to fool the same way.**
   Growth is estimated on 11-day blocks each bounded by reported cumulative pairs, so the 2026-08-05…08-07
   hole cannot be mistaken for a change in incidence. Three consecutive rounds of over-reaction (0.744, 0.848,
   1.771 on the increment) say the underlying signal is weaker than one week of data implies; **the centre is
   deliberately placed below the most recent block ratio and the bands are wider at every horizon.**
2. **The reporting hole is the largest single source of uncertainty in the level.** 2026-08-04 → 08-08 is one
   reported increment over four days (59.0/day) followed by a 172-case Sunday. Whether the true rate through
   that period was ~59/day with a genuine surge afterwards, or ~82/day throughout with the 08-08 report
   incomplete, is **not identifiable from this feed** — and the two readings differ by ~40% on the current
   level. The adopted I₀ (92.0/day) implicitly takes the second view because it relies on post-hole windows;
   the `I0` prior's 90% lower bound (76.8/day) is what covers the first.
3. **The 2026-08-12/13/14 column transposition is a repair, not an observation** (§1.2). It is safe because
   both endpoints (08-11 and 08-15) are unambiguous and every read used here is endpoint-based. But it is
   direct evidence that the INSP-scraper fallback path is error-prone, and **all four of 08-12…08-15 come from
   that path rather than the GitHub mirror**, which has only caught up to 08-11. If 4,945 / 2,325 is itself
   revised, the whole forecast shifts by the revision.
4. **Reported confirmations are throughput-limited, and that is part of the target.** 14,673 suspected cases
   were under investigation against 4,945 confirmed at the last reading (2026-08-05, now 13 days stale).
   Because the target is *reported* confirmed counts, that backlog is modelled as an upside (batch term), not
   netted out. **The largest structural risk is that a throughput or reconciliation change lifts reported
   counts without any change in true incidence** — and its converse. Readers wanting true incidence must
   combine this with `forecasts/underreporting/`.
5. **The two capacity indicators the prior leaned on have gone dark.** Isolation stock stops at 2026-08-11 and
   the backlog at 2026-08-05, and the isolation series was bouncing 595 → 704 → 716 → 570 over four days
   before it stopped. They carry no weight this week. Only the recovery series still corroborates the case
   trend, and it corroborates *acceleration* (16.8 → 30.8/day).
6. **The 07-22 step is an artifact, not incidence.** Excess +296 cases / +199 deaths at a within-step CFR of
   0.671 against a naive cumulative CFR of 0.470. 24 dump-free days since. If it were real transmission, every
   DRC growth read here is biased low.
7. **2026-08-09 is treated as catch-up, not incidence — but it fails the formal outlier rule.** Ratio 2.84 to
   its local median (threshold 3), excess 112 (threshold 100). It is therefore *retained in the counts* and
   *excluded from the level estimate* by construction rather than by rule. If it were genuine incidence, I₀
   should be nearer 105/day and every DRC number here is ~10% low.
8. **Deaths are modelled contemporaneously with cases plus a 20% one-week-lag component** (§4.5). Data-driven
   (lag-0 correlation 0.967; resolved-case CFR 0.691 ≈ M1's 70.8%) but unusual for EVD, whose onset→death
   delay is ~9 days. The incremental CFR has risen for three straight weeks, which the N(0.535, 0.045) prior
   accommodates but does not extrapolate; a continued rise would put deaths in the upper half of the band.
9. **Damping is imposed; the decline is not engineered to a floor.** `r_inf` is centred at −0.008/d
   (×0.946/week), so the median path bends gently down but never truncates. There is no licensed BDBV vaccine
   (M7), so no ring-vaccination mechanism to justify a sharp cut-off — and, symmetrically, no mechanism that
   would justify assuming the plateau breaks upward either.
10. **National aggregate only.** The DRC file has no geographic breakdown, so a national plateau can conceal
    one health zone burning out while another ignites. This limits interval calibration more than the median.
11. **Uganda's upper tail is the thinnest part of this forecast.** It rests on a 58-day window of zeros whose
    last 4 weeks are a **frozen dashboard** (§7.1), so surveillance intensity after 2026-07-21 is entirely
    unobserved, and the erosion ladder is a judgement rather than an estimate. The hazard is not identified
    from 0 events: the medians (20 / 2) are as well supported as any number here; the `hi90` values are soft
    in both directions. **This is the one place where the data were too thin for a genuinely defensible
    interval**, and the numbers should be read as structured judgement.
12. **Uganda's feed may simply have ended.** The 42-day clock expired 2026-08-02 and the dashboard has not
    updated since 2026-07-28. After a declaration the reported figures freeze at 20 / 2 by construction, which
    reinforces the median but means the zeros carry no information about true risk. Modelled as the 0.70
    per-window visibility factor — a judgement, not an estimate.
13. **Suspected/probable cases and deaths are excluded throughout.** The DRC `suspected` columns behave as
    point-in-time daily counts rather than cumulatives, and `national_cumulative_suspected_deaths` has been
    missing since 2026-07-11. They are used only as inflow/capacity indicators, never added to the basis.
14. **Calibration beyond +2 is not claimed to be good.** M5 found real-time EVD forecasts well calibrated only
    one or two (at best three) weeks ahead, and M4 found that the *uncontrolled-outbreak-with-reporting-noise*
    scenario was poorly predicted by every team in the challenge. The +3/+4 bands are widened accordingly
    (90% width on cumulative cases: 651 → 1,060 → 1,578 → 2,283) but should be read as indicative rather than
    validated.

---

## 9. Self-check

Run by `scripts/numbers_forecast_selfcheck_2026-08-18.py`, which reads **only** the emitted CSV and
`data/processed/` — it does not import the generator, and it re-derives both anchors from the raw files by its
own rules ("confirmed deaths ≤ confirmed cases" rejects 2026-08-06; "both cumulative columns monotone" rejects
the transposed 08-12/13/14 deaths values). **All checks pass:**

* header exactly `forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,median,lo50,hi50,lo90,hi90`
* **32 rows total, 16 per country**; `metric` ∈ {cases, deaths}; `type` ∈ {new, cumulative}; `horizon` ∈ {+1..+4}; exactly one row per combination
* all four `horizon_date`s are **Sundays** on/after `forecast_date`, and are the next four such Sundays (08-23, 08-30, 09-06, 09-13)
* `anchor_date` per country matches the independently re-derived newest reliable in-repo record (DRC 2026-08-15 → 4,945/2,325; Uganda 2026-07-28 → 20/2); `days_from_anchor = horizon_date − anchor_date` on every row
* `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` at every row; all values non-negative integers
* 50% and 90% interval widths **non-decreasing with horizon** for every country × metric × type
* `cumulative(+k) median = anchor + Σ new(+1..+k) medians` exactly for all four series; every cumulative bound ≥ anchor
* implied DRC cumulative CFR in [0.45, 0.53] (0.4778 → 0.4928) and incremental CFR in [0.44, 0.60] (0.529–0.537) at every horizon; the CFR implied by the *corners* of the 90% boxes stays inside [0.30, 0.75]
* cumulative deaths ≤ cumulative cases on the median path
* every `new` row has `hi90 ≥ 1`, so no zero median collapses the upside
* every outbreak figure traces to `data/processed/`; every imported parameter carries a citation in §1.3

Post-processing applied, visible in the generator:

* **Cumulative medians are forced onto the running sum of the weekly-new medians**, as the schema requires,
  and the other four quantiles are shifted by the same offset. The raw unconstrained Monte-Carlo cumulative
  medians are 5,688 / 6,373 / 7,054 / **7,715** (cases) and 2,718 / 3,089 / 3,459 / **3,822** (deaths), i.e.
  the forced values sit **0.0% / −0.35% / −0.72% / −1.00%** (cases) and 0.0% / −0.52% / −1.04% / −1.52%
  (deaths) below them. The gap is structural, not noise: with a 12% weekly dump probability,
  P(at least one dump in four weeks) = 1 − 0.88⁴ = **0.40**, so the median of the four-week *sum* exceeds the
  sum of the four weekly *medians*. Readers wanting the unconstrained cumulative predictive should add ~1–1.5%
  at +3/+4.
* Upper bounds are raised where integer discreteness would otherwise let an interval width shrink with
  horizon. This binds on the DRC `new` rows at +2, where the 7-day window is shorter than the 8-day +1 window
  (the +2 90% width would otherwise be marginally below the +1 width; it is set equal at 651 / 408).
* `hi90` on any `new` row is floored at 1, and Uganda's cumulative `hi90` at anchor + 1, so a zero median
  cannot collapse the upside. To be precise about which Uganda bounds are model output and which are
  post-processing: `new` cases `hi90` = 2 is a **genuine q95** at +1, +2 and +4 (P(≥2 in the window) = 0.078 /
  0.051 / 0.054) and is carried to +3 by the width-monotonicity rule (raw q95 = 1 there); `new` deaths
  `hi90` = 1 is a **genuine q95 at +1** (P(≥1) = 0.060) and the anti-collapse **floor** at +2…+4
  (raw q95 = 0, P(≥1) = 0.041/0.040/0.044); cumulative cases `hi90` = 22/23/24/25 and cumulative deaths
  `hi90` = 3 are genuine q95 values at every horizon.
