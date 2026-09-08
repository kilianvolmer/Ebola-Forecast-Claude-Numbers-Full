# Four-week-ahead count forecast — 2026 Bundibugyo EVD outbreak (DRC + Uganda)

**forecast_date:** 2026-09-08 (Tuesday — verified in code: `FORECAST_DATE.weekday() == 1`)
**Output CSV:** `forecasts/numbers/2026-09-08_full.csv` — 32 rows = 2 countries × 2 metrics × 2 types × 4 horizons
**Scripts (all in `scripts/`):**

- `numbers_forecast_diagnostics_2026-09-08.py` — integrity screen of the DRC ledger, daily/weekly increment
  tables, outlier scan, Sunday-ending weekly totals, exact 7-day windows, deaths-lag and CFR reads
- `numbers_forecast_growth_2026-09-08.py` — interval-censored quasi-Poisson log-linear growth fits over nine
  window lengths for both metrics, leave-one-out robustness, day-of-week screen, weekly overdispersion,
  deaths-vs-cases lag scan
- `numbers_forecast_backtest_2026-09-08.py` — scores every prior `forecasts/numbers/*_full.csv` against the
  realised ledger (increment error, 50%/90% coverage)
- `numbers_forecast_2026-09-08.py` — the 200,000-draw Monte-Carlo (seed 20260908) for both countries
- `numbers_forecast_emit_2026-09-08.py` — quantile extraction and CSV emission
- `numbers_forecast_selfcheck_2026-09-08.py` — an **independent** validator that re-derives both anchors from
  `data/processed/` by its own rules and checks 334 structural constraints against the emitted CSV alone
  (it does not import the forecast script or the simulation). **All 334 pass.**

**Target.** *Reported* **confirmed** cumulative cases and deaths — the `national_cumulative_confirmed_cases`
and `national_cumulative_confirmed_deaths` series for DRC, and `cumulative_confirmed_cases` /
`cumulative_deaths` for Uganda — and the weekly increments, as they will stand in the national reporting feeds
at each horizon date. Suspected cases and suspected deaths are in the DRC feed and are **excluded** from the
target (they enter only as an upside argument, §4.3). This is a forecast of **reported counts only**. It is
not a forecast of curve-shape change (`forecasts/turning_points/`), of cross-border spillover
(`forecasts/spread/`), or of true burden net of under-ascertainment (`forecasts/underreporting/`).

**Prior.** `reasoning/2026-09-01_numbers-forecast-full.md` + `forecasts/numbers/2026-09-01_full.csv` were read
as a prior and back-tested (§3). Its architecture is retained in outline — damped growth, Monte-Carlo
ensemble, Jeffreys importation hazard for Uganda — and **three things change materially, none copied**:

1. **The label-repair machinery is retired.** The GitHub mirror has caught up to 2026-09-05 and back-filled
   every garbled scraper row the prior had to reconstruct (§1.2). The prior's repairs are confirmed
   out-of-sample on all ten dates it relabelled or dropped, including both values it *dropped*. The ledger is now clean.
2. **The prior's read of a turn-down is not supported by the completed data and is reversed.** The prior
   stepped its level down to 74.0 cases/day and its growth centre to −0.014/day on a fitting window that has
   since been re-dated and back-filled. On the completed ledger the last five exact weeks read
   **546 / 651 / 569 / 527 / 563** confirmed cases — a five-week plateau with no significant trend. The
   growth centre moves to **−0.0025/day (−1.7%/week)** and the level to **80.43 cases/day**.
3. **Deaths, not cases, carry the decline signal**, so deaths are driven off a *falling* case-fatality ratio
   applied to a *flat* case path rather than off their own steep 28-day slope (§4.4).

---

## 1. Sources

### 1.1 Outbreak figures — repository only

| Item | File | Provenance / head |
|---|---|---|
| DRC daily cumulative confirmed cases / deaths / recovered / suspected / isolation / under-investigation, **2026-05-14 → 2026-09-05** (107 rows; 106 with cases and 106 with deaths) | `data/processed/DRC_numerical_data_daily.csv` | INSP RDC daily SitReps. `DRC_numerical_data_daily_metadata.json` names the authoritative GitHub mirror `https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/`, whose head for cases / deaths / recovered / isolation is now **2026-09-05 → 6,604 / 3,175 / 1,548 / 851** |
| Uganda daily new/cumulative confirmed cases, 2026-05-15 → **2026-07-28** (66 rows) — **byte-identical for a sixth consecutive week**, md5 `9a836659afc9253d71abd0bc4ca76fe6`; last touched by the 2026-08-04 sync | `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda MoH dashboard |
| Uganda snapshot at 2026-07-21 and **2026-07-28**: cumulative confirmed 20, cumulative deaths 2, recoveries 18, current admissions 0, active contacts under follow-up 0, 821/831 contacts completed 21-day follow-up, 604 alerts (594 verified), 3,525 persons tested, 5,465 travellers screened, **15 imported / 5 local** | `data/processed/uganda/numerical_data_uganda_numerical_values.csv`, `numerical_data_uganda_metadata.json` | Uganda MoH dashboard |
| Evidence that INSP SitReps get revised/superseded | `data/processed/outdated_INSP_reports.csv` (3 supersessions) | — |

Both feeds are **national-authority** sources (INSP RDC; Uganda MoH), so no WHO-vs-aggregator reconciliation
was required and none was performed. Anchors are kept **per country** and never mixed.
**No current-outbreak figure in this document or in the CSV comes from the web.**

*Same-date source conflict inside the DRC feed, and how it is resolved.* The metadata records two dates where
the GitHub mirror and the INSP-website SitRep parser disagree and the pipeline **prefers the parser**
(`"resolution": "parser_preferred_override"`):

- **2026-08-08** — mirror 4,209 / 1,916; parser (SitRep #86, `https://insp.cd/sitrep-n086-mvebdb-08-08-2026/`)
  **4,294 / 1,960**. The parser is right: the mirror's "08-08" pair is exactly the pair SitRep #85 published
  for **08-07**, which the gap-fallback also stores at 08-07 (`https://insp.cd/sitrep-n085-mvebdb-07-08-2026/`).
  The mirror is one day mislabelled here. Accepting the parser gives the strictly monotone run
  4,120 (08-06) → 4,209 (08-07) → 4,294 (08-08).
- **2026-08-25** — mirror 2,755 deaths; parser (SitRep #103) **2,744**. An 11-death difference at one date,
  monotone either way, with **no effect on any weekly total** used here (08-22 → 08-29 is +269 on both). It is
  carried as a ±11 uncertainty on the mid-window death profile and nothing else.

### 1.2 Data-quality screen — the mirror caught up, and it confirms last week's repairs

Comparing `data/processed/DRC_numerical_data_daily.csv` at commit `7c8c7d7` against its parent
(`git show 7c8c7d7~1:…`): **87 of 100 common dates unchanged**, **7 dates appended** (2026-08-07, 08-31,
09-01 … 09-05), and 13 dates changed. **Eleven** of the 13 changes are the mirror
**replacing** a positional-scraper row that the prior had to repair by hand; the other two are the same-date
source conflicts of §1.1. Every one of the prior's ten relabelled-or-dropped dates comes back exactly as it
repaired them:

| date | stored last week | prior's repair | mirror now | verdict |
|---|---|---|---|---|
| 2026-08-12 | C=4665 D=634 R=2184 | C=4665 **D=2184**, drop 634 | 4665 / **2184**, 634 → isolation | **confirmed** |
| 2026-08-13 | C=4727 D=749 R=2214 | C=4727 **D=2214**, drop 749 | 4727 / **2214**, 749 → isolation | **confirmed** |
| 2026-08-14 | C=4843 D=777 R=2272 | C=4843 **D=2272**, drop 777 | 4843 / **2272**, 777 → isolation | **confirmed** |
| 2026-08-16 | C=5021, R=1061 | unchanged (no repair needed) | 5021 / 2378 / 1061 | **confirmed** |
| 2026-08-18 | C=5208, R=2476 | C=5208 **D=2476** | 5208 / **2476** / 1115 | **confirmed** |
| 2026-08-21 | C=2606, R=5458 | **C=5458 D=2606** | **5458 / 2606** / 1182 | **confirmed** |
| 2026-08-23 | C=2680, R=1215 | **D=2680** R=1215 | 5584 / **2680** / 1215 | **confirmed** |
| 2026-08-27 | C=2824, R=1318 | **D=2824** R=1318 | 5863 / **2824** / 1318 | **confirmed** |
| 2026-08-29 | C=2911, R=1366 | **D=2911** R=1366 | 6041 / **2911** / 1366 | **confirmed** |
| 2026-08-30 | C=39, R=6100 | **C=6100**, **drop 39** | 6100 / **2950** / 1383 | **confirmed — and 2950 − 2911 = 39**, so the dropped value was new-deaths-in-24-h, exactly as the prior conjectured and correctly refused to use |
| 2026-08-06 | C=5 D=53 R=3 | all three **dropped** | **4120 / 1887** | **confirmed** — none of 5/53/3 was a cumulative confirmed figure, and the hole is now filled |

The one change that is a genuine **back-revision** is 2026-08-25 deaths 2,755 → 2,744 (§1.1). The one change
that matters for *this* forecast's inputs is the re-dating at 08-06/07/08: **2026-08-06 goes from the
impossible `5 cases / 53 deaths` to 4,120 / 1,887**, which closes the 2026-08-04 → 08-08 reporting hole the
prior three rounds had to work around, and shifts 85 cases / 44 deaths one day earlier. That moves the
early-August weekly profile materially:

```
   week 2026-08-01 -> 08-08 :  as read last week  461   now  546
   week 2026-08-08 -> 08-15 :  as read last week  736   now  651
```

This is the single most important change of the week. Last week's apparent "peak then fall" (736 → 569 → 527)
is now the much flatter **546 → 651 → 569 → 527 → 563**, and it is the reason §2/§4 do not carry the prior's
turn-down forward.

**Integrity of the current ledger** (`numbers_forecast_diagnostics_2026-09-08.py`):

* cases n = 106, deaths n = 106, recovered n = 90 — **zero monotonicity violations on all three**;
* **no row with deaths > cases** and **no row with recovered > cases** (both were violated last week);
* **every calendar day from 2026-08-08 to 2026-09-05 carries a cases and a deaths figure**, with no hole,
  and only three 2-day gap-steps remain in the whole last 40 days (07-27→07-30, 08-04→08-06, plus the
  08-05 row which carries no confirmed values). Those are bounded at both ends by reported cumulatives, so
  no incidence is missing from them, only the daily resolution — handled exactly by the interval-censored fit.

**Outlier / backlog-dump scan** (step rate > 3× the ±4-day local median rate **and** excess > 100, run on the
whole 115-day record): exactly **one** flag, **2026-07-22** (+369 cases / +236 deaths against local medians
77.0 / 37.0; within-step ratio 236/369 = 0.640). It is kept in the anchor — the anchor is the *reported*
figure — and excluded from every growth and ratio estimate. **45 dump-free days** have now passed.

**Right-truncation.** The ledger head is 2026-09-05 and `forecast_date` is 2026-09-08, so the three days
2026-09-06 … 09-08 have already elapsed but are not yet in the feed. Unlike last week, there is therefore
**no post-anchor observation to condition on and no floor**: those three days sit inside the +1 window and are
modelled, not observed. That is why the +1 band here (−22%/+40% on the increment) is wider than last week's
+1 band, which was narrowed by two already-published post-anchor days.

### 1.3 Method / parameter sources — web only, no outbreak counts taken

All accessed **2026-09-08**. Nothing below contributes a current-outbreak number.

| # | Source | What is used |
|---|---|---|
| M1 | Chowell et al., *An ensemble n-sub-epidemic modeling framework for short-term forecasting epidemic trajectories*, PLOS Comput Biol 2022 — https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1010602 | The principle that an epidemic trajectory is best forecast as an **ensemble over plausible shapes — plateaus, resurgences, waves** — rather than one fitted curve. §5's four-regime growth mixture is a coarse, explicit version of this. |
| M2 | WHO Ebola Response Team, *Ebola Virus Disease in West Africa — The First 9 Months*, NEJM 2014 — https://pmc.ncbi.nlm.nih.gov/articles/PMC4235004/ | Incubation **11.4 d**; serial interval = generation time **15.3 ± 9.3 d** (used for the *R* sanity check, §9); **onset-to-death 7.5 ± 6.8 d**; onset-to-discharge 16.4 ± 6.5 d; CFR among definitive outcomes 70.8% (68.6–72.8). The short onset-to-death is what makes a **3-day** reported-death lag credible (§4.4). |
| M3 | Kramer/Meltzer et al., *Projections of epidemic transmission … during an ongoing Ebola virus disease outbreak in Northeastern DRC*, 2019 — https://pmc.ncbi.nlm.nih.gov/articles/PMC6695208/ | Precedent for the exact model class used here: a **negative-binomial, log-link regression of additional cases on the new cases of the previous two and four weeks and the ratio of those counts**, projected at 1 / 2 / 4 / 8 weeks. My level–plus–trend parameterisation is that model in exponential form, with NB errors. |
| M4 | Bleichrodt/Chowell et al., *Retrospective evaluation of short-term forecast performance of ensemble sub-epidemic frameworks and other time-series models: mpox, 2022-23* — https://pmc.ncbi.nlm.nih.gov/articles/PMC10615009/ | Empirical support for M1: the **unweighted ensemble** sub-epidemic model most often gave the best 95% PI coverage and WIS at 1–4 weeks (e.g. 93.1–96.6% at global scale), beating ARIMA/GAM/SLR/Prophet. Reason to prefer a mixture over a single curve, and to err **wide**. |
| M5 | Chowell et al., *GrowthPredict* toolbox, Sci Rep 2024 — https://www.nature.com/articles/s41598-024-51852-8 | Phenomenological (GGM/GLM) growth models as the appropriate class for reported-count forecasting at these horizons; the damped-trend device used in §5. |
| M6 | Roddy/MacNeil et al., *Clinical Manifestations and Case Management … Bundibugyo, Uganda, 2007–2008* — https://pmc.ncbi.nlm.nih.gov/articles/PMC3532309/ | Historical **BDBV** benchmark: 93 putative / 56 lab-confirmed cases, 37 deaths; **overall CFR 25%**, **CFR among hospitalised lab-confirmed 42%**; median onset-to-death 9 d (range 3–20); mean 3.5 d onset-to-presentation. Used for the Uganda new-case CFR prior and as the historical CFR yardstick. |
| M7 | WHO / CEPI BDBV background (surfaced in search, historical statement only): previous BDBV outbreak CFRs **25–40%** | Historical CFR band. Noted as context — the *reported* CFR in this outbreak sits far above it (§4.4) — not used as a constraint. |
| M8 | Althaus, *Ebola superspreading*, Lancet Infect Dis 2015 — https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(15)70135-0/fulltext | EVD offspring distribution is NB with mean 0.95 (0.57–1.34) and **dispersion k = 0.18 (0.10–0.26)**; 72% of individuals infect no-one. Used for Uganda's cluster-size branching process — replacing the prior's k = 0.40 with the published 0.18, which **fattens** the Uganda upper tail. |
| M9 | WHO end-of-outbreak criteria (42 days = two maximal 21-day incubation periods after the last case's second negative test / safe burial) — https://www.who.int/docs/default-source/inaugural-who-partners-forum/who-recommended-criteria-for-declaring-the-end-of-the-ebola-virus-disease-outbreak.pdf | The rule against which Uganda's 79 case-free days are assessed (§7.1). |

**One disclosure.** A search run for M9 returned, in a result *title only*, a claim about the current
outbreak's status in Uganda (a local-outlet headline dated 2026-08-27). Per the data-discipline rule I did
**not** fetch it and have **not** used it: no current-outbreak figure or status claim from the web enters this
forecast. Uganda's treatment in §7 rests entirely on `data/processed/uganda/`. (It happens to point the same
way as the in-repo evidence — the M9 clock ran out on 2026-08-02 — so the median would be 0 either way; the
point is that the *tail* is set from the repository, not from that headline.)

---

## 2. Framing

**`forecast_date` = 2026-09-08**, from the run context; a Tuesday (asserted in code, and cross-checked
against `dashboard_as_of_text: "Tuesday, 28 July 2026"` — 2026-07-28 + 42 d = 2026-09-08, and the metadata
this week reads `"Updated 42 days ago"`).

**Affected countries.** DRC — active, ~560 reported confirmed cases/week. Uganda — a **contained-but-not-
closed** chain: 20 confirmed cases, last new confirmed case 2026-06-21, 0 admissions and 0 active contacts at
the last reading, but no end-of-outbreak record in the repository and a dashboard frozen for 42 days. Per the
brief, a contained-but-not-closed chain still counts, so Uganda is forecast. No other country is in the
repository, and there are no medevac-only cases to exclude.

**Anchors** = the latest reliable cumulative confirmed figures per country, re-derived independently by the
validator:

| country | `anchor_date` | cases | deaths | naive CFR | basis |
|---|---|---|---|---|---|
| DRC | **2026-09-05** | **6,604** | **3,175** | 0.4808 | ledger head = mirror head; both series present; no repair needed |
| Uganda | **2026-07-28** | **20** | **2** | 0.1000 | dashboard as-of date; the series has not moved since |

**Horizons** — the next four weekly reporting week-endings on/after `forecast_date`. The week-ending day is
**Sunday** in this outbreak: verified from the prior rounds' horizon dates (2026-08-02 … 09-27, all Sundays)
and re-derived in code by walking forward from `forecast_date` to the first `weekday() == 6`. `+0` is
`anchor_date`, so cumulative = anchor + running sum of weekly-new.

| horizon | `horizon_date` | weekday | days from DRC anchor | days from Uganda anchor | window length |
|---|---|---|---|---|---|
| +1 | 2026-09-13 | Sun | **8** | **47** | 8 d (Sun 09-06 … Sun 09-13 — two Sundays) |
| +2 | 2026-09-20 | Sun | **15** | **54** | 7 d |
| +3 | 2026-09-27 | Sun | **22** | **61** | 7 d |
| +4 | 2026-10-04 | Sun | **29** | **68** | 7 d |

Note the asymmetry the two anchors create: DRC's +1 increment covers 8 days, Uganda's covers **47** — the
whole stale-dashboard window plus one week. §7.2 handles that explicitly.

---

## 3. Back-test of every prior round — the intervals, not the medians, are what have failed

`numbers_forecast_backtest_2026-09-08.py` scores all 28 DRC cumulative rows from the six prior CSVs whose
horizon dates now lie inside the ledger, on the **increment** (anchor-relative), which is what the model
actually predicts:

| round | cases increment error | deaths increment error |
|---|---|---|
| 2026-07-28 | +34% … +46% | +29% … +36% |
| 2026-08-04 | −3% … −8% | −9% … −17% |
| 2026-08-11 | **−39% … −46%** | **−42% … −52%** |
| 2026-08-18 | +16% … +22% | +11% … +20% |
| 2026-08-25 | +20% | +20% |

| | mean signed increment error | 50% coverage | 90% coverage |
|---|---|---|---|
| cases +1 … +4 | +4.2 / +3.3 / −1.5 / +21.4 % | 0.40 / 0.25 / 0.33 / 0.50 | 0.80 / 0.50 / 0.33 / 0.50 |
| deaths +1 … +4 | +1.1 / −1.6 / −9.2 / +10.8 % | 0.40 / 0.00 / 0.33 / 0.50 | 0.80 / 0.75 / 0.67 / 1.00 |
| **overall (n = 28)** | **+2.3 %** | **0.32** | **0.68** |

Two conclusions, and they pull in opposite directions from the prior's:

1. **There is no systematic level bias** (+2.3% overall). The failures are **direction** failures: 07-28
   extrapolated growth that stopped, 08-11 imposed a decline that never came. Both were single-round
   over-reactions to the most recent two weeks. **The remedy is not a shifted median — it is refusing to
   impose a turning point that the completed data do not show.** §4.2 finds a plateau, and the median here is
   a plateau with a −1.7%/week drift.
2. **Coverage is far too low at every horizon** (0.32 vs 0.50; 0.68 vs 0.90). The prior's bands were not
   narrow in absolute width so much as mis-centred, but the fix in either case is more mass away from the
   central path. The +2 and +3 bands here are ~40% wider on the increment than the prior's at the same
   horizon, and the growth mixture (§5) places **19% of the mass below −10%/week and 25% above flat**.

*The 2026-09-01 round is not yet scorable* — its +1 horizon (2026-09-06) is one day past the ledger head. The
one clean in-repo remark: its +1 median implied 6,580 cumulative cases by 09-06, and the ledger already reads
**6,604 at 09-05**. The median was passed a day early, i.e. that round was low, consistent with §1.2's finding
that its fitting window was the re-dated one.

---

## 4. DRC — evidence and arithmetic

### 4.1 What the completed feed actually did

Exact 7-day windows, no interpolation, both endpoints observed cumulatives
(`numbers_forecast_diagnostics_2026-09-08.py`, section F):

```
   window                 cases   deaths   deaths/cases
   2026-07-04 -> 07-11     +365    +196       0.537
   2026-07-11 -> 07-18     +418    +228       0.545
   2026-07-18 -> 07-25     +856    +475       0.555     <- contains the 07-22 dump
   2026-07-25 -> 08-01     +548    +252       0.460
   2026-08-01 -> 08-08     +546    +303       0.555
   2026-08-08 -> 08-15     +651    +365       0.561
   2026-08-15 -> 08-22     +569    +317       0.557
   2026-08-22 -> 08-29     +527    +269       0.510
   2026-08-29 -> 09-05     +563    +264       0.469     <- anchor week
```

**Cases: a five-week plateau.** 546 / 651 / 569 / 527 / 563, mean 571, last three 553. A log-linear
regression on the six weekly totals from 07-25 gives a slope of **−0.00306/week = −0.00044/day** — flat
within noise. The 08-08 week (651) is the only local high and it is 13% above the five-week mean.

**Deaths: a real, statistically significant decline.** 303 / 365 / 317 / 269 / 264 — down 28% from the
08-08 week. The **contemporaneous** weekly deaths/cases ratio falls 0.555 / 0.561 / 0.557 / 0.510 / **0.469**.
A log-linear regression of those five ratios on week index gives slope **−0.0432/week**, residual sd 0.0378,
se 0.0120, **t = −3.6** — significant on a small sample. That divergence (flat cases, falling deaths) is the
central quantitative fact of this round and it is what §4.4 acts on.

### 4.2 Growth: interval-censored fits over nine windows, both metrics

A quasi-Poisson log-linear model `log μ(t) = a + r·t` is fitted by Newton to the **daily increments**, with
multi-day reporting gaps handled exactly (a gap of *n* days contributes one observation of the summed
increment against the sum of the *n* modelled daily means). The 2026-07-22 dump step is excluded from every
fit. SEs are observed-information SEs inflated by the Pearson dispersion φ.

**Cases** (window ends at the anchor 2026-09-05):

```
   window  nobs  mu(09-05)     r/day    se(r)     phi   wk mult
       14    14      87.80   +0.0189   0.0100    1.75     1.142
       17    17      84.83   +0.0118   0.0080    2.03     1.086
       21    21      80.14   +0.0014   0.0060    2.22     1.010
       24    24      77.59   -0.0035   0.0057    2.99     0.976
       28    28      76.33   -0.0057   0.0046    3.13     0.961
       35    34      80.12   -0.0011   0.0034    3.27     0.992
       42    39      81.28   +0.0001   0.0025    3.15     1.001
       49    45      81.83   +0.0004   0.0022    3.81     1.003
       56    51      86.57   +0.0037   0.0020    4.30     1.027
```

Every window from 21 to 56 days reads |r| < 0.006/day and every one of them has se ≥ 0.002, so **not one is
significantly different from zero**. Only the two shortest windows are positive, and they are the ones most
exposed to the anchor-week rebound and to the two Sundays inside them. Leave-one-out on the 28-day fit:
base r = −0.0057, LOO range **−0.0076 … −0.0032**, median −0.0057 — no single observation drives it.

Inverse-variance pooling of the 28-day fit (−0.0057 ± 0.0046) with the 14-day recency check
(+0.0189 ± 0.0100) gives
`r = (47259·(−0.0057) + 10000·(+0.0189)) / 57259 = −80.4/57259 = ` **−0.0014/day (se 0.0042)**, which agrees
with the independent weekly-total regression (−0.00044/day). **Adopted growth centre: −0.0025/day
(−1.7%/week)** — marginally below both pooled reads, i.e. the smallest tilt toward decline that the death
series and the general tendency of a maturing EVD response justify, and nowhere near the prior's −0.014.

**Deaths**, same procedure: 14 d −0.0010 ± 0.0150; 21 d −0.0133 ± 0.0073; 28 d **−0.0163 ± 0.0048**
(×0.892/wk); 35 d −0.0086; 42 d −0.0017. The 21- and 28-day windows *are* significantly negative. But over
the full six weekly totals the death slope is only −0.0075/week (−0.0011/day), because the series rose to the
08-08 peak first. So the death decline is a **three-to-four-week feature**, not a six-week one — real, and
worth ~9–11%/week if extrapolated, but resting on four weekly points.

**Adopted level.** μ₀ = the anchor week's daily mean, **563/7 = 80.4286 cases/day** — a full Sunday-to-
Saturday week, therefore already day-of-week balanced, dump-free and gap-free. Cross-checks: 14-day mean
1,090/14 = 77.9; 28-day fitted endpoint 76.3; 14-day fitted endpoint 87.8. The spread across those four
estimates is ±7%, which sets the level uncertainty at **log-sd 0.075**.

### 4.3 Observation noise, day-of-week, and the dump term

**Weekly overdispersion.** The six most recent weekly totals against the 28-day fitted means give ratios
1.036 / 0.932 / 0.967 / 1.063 / 0.857 / 0.826 → **log-sd 0.093**, i.e. weekly cv ≈ 0.10. Matching that with
i.i.d. daily negative-binomial draws at μ ≈ 80/day: `7·(80 + 6400/k) = (0.10·560)²` → **k_day ≈ 17**. (Note
the quasi-Poisson φ of 3–4 in §4.2 is the *daily* dispersion; the weekly figure is the one that matters for
weekly forecasts and it is much tamer.)

**Day of week.** 37 single-day steps in the last 42 days (dump excluded) give Mon 0.983, Tue 1.081,
Wed 1.087, Thu 0.952, Fri 1.075, Sat 1.013, **Sun 0.835**; grand mean 81.41/day. Only Sunday stands out.
With 4–6 observations per weekday these are noisy, so they are **shrunk 50% toward 1** and renormalised to
mean 1 (Sun → 0.916). This matters only for +1, whose 8-day window contains **two** Sundays: its DOW weight
sums to **7.916 "average days"** rather than 8, i.e. the window is 1.05% light.

**Bulk reclassification ("dump").** One event in 115 days (§1.2), so hazard **0.0090/day** — between the
plain 1/115 = 0.0087 and a Jeffreys Gamma(1.5, 115) mean of 0.0130, discounted for the 45 dump-free days
since. Size lognormal, median **280** (the observed excess was +296), log-sd **0.55** (a single observation
does not identify a spread; 0.55 spans ~115–680, and is documented as a judgement). Deaths attached at a
lognormal ratio, median **0.60**, log-sd 0.20, clipped to [0.20, 0.90] — the observed within-step ratio was
0.640. P(≥1 event in the 29 days) = **0.231**. It is modelled as a **net addition**, not a pull-forward,
because the pool it draws from is enormous: `national_suspected_cases_under_investigation` stood at
**14,673 on 2026-08-05** (the last reading, now 34 days stale) and suspected cases were arriving at
250–350/day before that column stopped. This is the main engineered source of the right tail.

### 4.4 Deaths: lag and ratio

**Lag.** Scanning the ratio of the recent weekly death totals to weekly case totals lagged *L* days:

```
   L = 0 : mean 0.5304  sd 0.0358  cv 0.068   (n=5)
   L = 3 : mean 0.5076  sd 0.0212  cv 0.042   (n=3)
   L = 5 : mean 0.5388  sd 0.0618  cv 0.115   (n=5)
   L = 7 : mean 0.5364  sd 0.0714  cv 0.133   (n=5)
   L =14 : mean 0.4956  sd 0.1132  cv 0.229   (n=5)
```

The ratio is most stable at a **short** lag and degrades monotonically beyond ~5 days. **L = 3 days is
adopted.** This is not a clinical lag; it is the lag between two *reporting* streams that are driven by the
same case investigations. It is consistent with M2 (onset-to-death 7.5 ± 6.8 d) and M6 (median 9 d) once the
~3.5 d onset-to-presentation delay and lab turnaround are already inside the confirmation date.

**Ratio level.** Two routes, then blended:

*Route A — the empirical reported ratio.* Last observed contemporaneous weekly ratio **0.469**; last two
weeks 0.490; last three 0.512. With the −0.0432/week fitted slope carried a fraction of a week into the +1
window, route A implies **ρ ≈ 0.463** and a +1 death count of 636 × 0.463 ≈ **294**.

*Route B — the death series' own extrapolation.* μ_D(anchor) = 264/7 = **37.714/day**; pooled r_D ≈ −0.012/day
(from the 14/21/28-day fits, discounted for their overlap). Over the +1 window (7.916 DOW-weighted days, mean
offset 4.5 d): 37.714 × 7.916 × exp(−0.012 × 4.5) = **283**. The 28-day fit alone gives 278, the 14-day fit
298 — range **278–298**.

*Blend.* (294 + 283)/2 = **288.5** → **ρ₀ = 0.434** applied to the 3-day-lagged case mean (which for the +1
window includes the observed 09-03/04/05 steps of 94/86/82, running hotter than the forecast mean — that is
why the *contemporaneous* implied ratio comes out at 0.453, not 0.434). **Slope: −0.020/week**, exactly half
the fitted −0.0432, plus a t₅-tailed slope uncertainty of 0.028/week and a per-week residual log noise of
0.055 (the observed L = 0 cv is 0.068).

**Why the ratio, and not the resolved CFR, drives deaths.** At the anchor: naive cumulative CFR
3,175/6,604 = **0.4808**; resolved CFR D/(D+R) = 3,175/4,723 = **0.6722**; unresolved C−D−R = **1,881**. The
unresolved pool has grown almost exactly +95/week for five weeks (1,506 / 1,580 / 1,672 / 1,764 / 1,881)
because weekly resolutions (D+R = 577 / 477 / 435 / 446) persistently run ~100 below weekly incidence.
1,881/563 × 7 = **23.4 days** of mean time-to-resolution, well above the clinical 5–13 days from confirmation
implied by M2. So the pool is inflated by an administrative shortfall, most plausibly in **recovered**
reporting (weekly R has been flat at 160–212 while incidence ran 527–651). A naive steady-state argument
— "resolutions must catch up to incidence, so weekly deaths must rise to 0.60 × 563 ≈ 338" — would therefore
be reading a reporting backlog as epidemiology. It is **not** in the median. It is one of the two named
reasons the death upper tail is kept open to +43…+57% (§5; §8 item 3).

**Cumulative-CFR trajectory, for the band check.** 0.442 (08-01) → 0.456 → 0.470 → 0.479 → 0.482 → **0.481**
(09-05): it rose through August and has now flattened. Lag-shifted variants at the anchor: D/C(t−5) = 0.513,
D/C(t−7) = 0.526, D/C(t−10) = 0.548, D/C(t−14) = 0.576. Historical BDBV CFRs were 25–40% (M7) with 42% among
hospitalised confirmed cases in 2007 (M6), so the *reported* CFR here is far above the historical band
whatever happens over the next month; the validator therefore only requires the median cumulative CFR to stay
inside **[0.42, 0.52]** and the marginal weekly ratio inside **[0.35, 0.60]**, both entirely data-derived
bands from the table above.

---

## 5. Model specification

Daily reported new confirmed cases, day *k* = 1 … 29 after the anchor:

```
   log mu(k) = log(lvl) + sum_{j<=k} r * DAMP^((j-1)/7) + W(k) + log(DOW_k)

   lvl  ~ LogNormal( log 80.4286 , 0.075 )                        level, §4.2
   r    ~ 4-regime mixture, each component Normal(m, s) scaled by Student-t(5):
              0.38   plateau         m = -0.0010   s = 0.0060      (  -0.7 %/wk )
              0.30   decline onset   m = -0.0150   s = 0.0075      ( -10.0 %/wk )
              0.07   rapid control   m = -0.0330   s = 0.0090      ( -20.6 %/wk )
              0.25   resurgence      m = +0.0190   s = 0.0105      ( +14.3 %/wk )
            mixture mean  -0.00244 /day  (-1.7 %/wk),  sd 0.01709 /day
   DAMP = 0.95 per week                                 damped trend, M5
   W(k) = random walk, daily innovation sd 0.018        process / structural drift
   DOW  = shrunk, renormalised weekday multipliers      §4.3
   cases(k) ~ NegBin( mu(k), k_day = 17 )               weekly cv ~= 0.10, §4.3
   + Poisson(0.0090/day) bulk-reclassification events, size LogNormal(280, 0.55)
```

Deaths, per weekly window *w* = 0 … 3:

```
   rho_w   = 0.434 * exp( beta * w + eps_w ),  clipped to [0.15, 0.80]
   beta    = -0.020 + 0.028 * Student-t(5)     per week,  §4.4
   eps_w   ~ Normal(0, 0.055^2)                per week
   deaths in window w ~ NegBin( rho_w * (mean case path over the window lagged 3 d) / n_days,
                                k_day = 15.3 ),  summed over the window
   + the deaths attached to any dump, at ratio LogNormal(0.60, 0.20) in [0.20, 0.90]
```

**Why a four-regime mixture rather than one growth rate.** M1/M4: over 1–4 weeks the best-covering forecasts
come from ensembles over *trajectory shapes*, not from one fitted curve. The weights are argued, not fitted,
and each is anchored on something in §4:

- **plateau, 0.38** — five consecutive flat weekly totals; every fit from 21 to 56 days reads r ≈ 0 with
  none significant;
- **decline onset, 0.30** — the deaths series' own 21/28-day fits (−0.013 to −0.016/day) and the significant
  −4.3%/week fall in the reported deaths/cases ratio;
- **rapid control, 0.07** — the shape a large EVD outbreak takes once the last chains break; added
  specifically because the back-test's realised errors reached −46% and a −20%/week turn would otherwise sit
  outside the 90% band;
- **resurgence, 0.25** — the 14- and 17-day case fits read +0.019 and +0.012/day; the anchor week rebounded
  527 → 563; suspected cases in isolation are stable-to-high — 738–869 across the anchor week, 619–896 across the last fortnight (a
  confirmation-throughput bottleneck would rebound); and the 14,673-strong investigation backlog.

Student-t(5) tails and a mild 0.95/week damping (M5) trim nothing material from the median (the mixture mean
is −0.0024/day) while keeping a +14%/week resurgence from compounding unchecked for a month.

**Selected implied probabilities** (200,000 draws, seed 20260908): P(weekly-new at +4 < half the anchor week)
= **0.073**; P(weekly-new at +4 > 1.5× the anchor week) = **0.175**; P(cumulative cases at +4 at or below a
permanently flat 563/week path, 8,936) = **0.513** — i.e. the forecast is very nearly a coin-flip against
"nothing changes", which is the honest reading of a five-week plateau.

---

## 6. Results

### DRC — anchor 2026-09-05: 6,604 cases / 3,175 deaths

| metric / type | +1 (09-13) | +2 (09-20) | +3 (09-27) | +4 (10-04) |
|---|---|---|---|---|
| **cases, new** median | **636** | **566** | **560** | **550** |
| 50% | 572 – 711 | 467 – 663 | 433 – 698 | 402 – 733 |
| 90% | 494 – 890 | 366 – 904 | 306 – 1,042 | 257 – 1,207 |
| **cases, cumulative** median | **7,240** | **7,806** | **8,366** | **8,916** |
| 50% | 7,176 – 7,315 | 7,667 – 7,980 | 8,127 – 8,674 | 8,554 – 9,393 |
| 90% | 7,098 – 7,494 | 7,498 – 8,325 | 7,838 – 9,278 | 8,123 – 10,416 |
| **deaths, new** median | **288** | **244** | **240** | **233** |
| 50% | 262 – 319 | 203 – 280 | 184 – 291 | 167 – 302 |
| 90% | 228 – 413 | 162 – 387 | 133 – 438 | 108 – 496 |
| **deaths, cumulative** median | **3,463** | **3,707** | **3,947** | **4,180** |
| 50% | 3,437 – 3,494 | 3,655 – 3,773 | 3,855 – 4,068 | 4,038 – 4,370 |
| 90% | 3,403 – 3,588 | 3,591 – 3,939 | 3,746 – 4,313 | 3,873 – 4,748 |

90% band on the cumulative **increment**, as a percentage of the median increment:

```
              +1              +2              +3              +4
   cases    78% .. 140%    74% .. 143%    70% .. 152%    66% .. 165%
   deaths   79% .. 143%    78% .. 144%    74% .. 147%    69% .. 157%
```

Implied cumulative CFR along the median path: **0.478 / 0.475 / 0.472 / 0.469** (anchor 0.481); the 5th–95th
corner bracket (lo90 deaths ÷ hi90 cases, hi90 deaths ÷ lo90 cases) is [0.454, 0.505] at +1 widening to
[0.372, 0.585] at +4. Marginal weekly deaths/cases along the median path: **0.453 / 0.431 / 0.429 / 0.424**,
against 0.469 observed in the anchor week and 0.460–0.561 over the previous eight — a shrunk continuation of
a significant three-week downtrend, not a new level.

*Median convention.* The **cumulative** medians are the Monte-Carlo marginals. The **new** medians are the
successive differences of that median cumulative path, so that
`cumulative(+h) = anchor + Σ_{j≤h} new(+j)` holds exactly (the medians of right-skewed increments do not sum
to the median of their sum). The difference is small and is stated here for transparency: the marginal
medians of the weekly increments are cases **636 / 552 / 544 / 535** and deaths **288 / 237 / 229 / 222**, so
the reported +2…+4 new medians sit at roughly the 55th percentile of their own marginals. All 50%/90% bounds
on the new rows are the untouched marginal quantiles.

### Uganda — anchor 2026-07-28: 20 cases / 2 deaths

| metric / type | +1 (09-13) | +2 (09-20) | +3 (09-27) | +4 (10-04) |
|---|---|---|---|---|
| cases, new | 0 (0–0; 0–**1**) | 0 (0–0; 0–**1**) | 0 (0–0; 0–**1**) | 0 (0–0; 0–**1**) |
| cases, cumulative | 20 (20–20; 20–**21**) | 20 (20–20; 20–**22**) | 20 (20–20; 20–**23**) | 20 (20–20; 20–**23**) |
| deaths, new | 0 (0–0; 0–**1**) | 0 (0–0; 0–**1**) | 0 (0–0; 0–**1**) | 0 (0–0; 0–**1**) |
| deaths, cumulative | 2 (2–2; 2–**3**) | 2 (2–2; 2–**3**) | 2 (2–2; 2–**3**) | 2 (2–2; 2–**3**) |

(format: median (50% band; 90% band))

---

## 7. Uganda — evidence and arithmetic

### 7.1 State at the anchor: a frozen ledger and, for a sixth week, a frozen dashboard

* Cumulative confirmed **20**, deaths **2**, recoveries 18, **current admissions 0**, **active contacts under
  follow-up 0**, 821/831 contacts completed 21-day follow-up, 604 alerts (594 verified), 3,525 persons tested,
  5,465 travellers screened, **15 imported / 5 local**.
* Last new confirmed case **2026-06-21** → **37** consecutive zero-case reporting days to the end of the
  series, **79 days** before `forecast_date`, **105 days** by +4.
* **M9's 42-day clock:** 2026-06-21 + 42 d = **2026-08-02**, now 37 days past. An end-of-outbreak declaration
  is overdue on the repository's own evidence and would freeze the ledger at 20/2 by construction. No such
  declaration is recorded in the repository, so the chain is treated as contained-but-not-closed.
* Realised CFR **2/20 = 0.10**, far below M6's 42% among hospitalised confirmed BDBV cases — consistent with
  early detection in a small imported cluster.
* **This week's only new Uganda information is again the absence of any.** The case CSV is byte-identical for
  a **sixth** week (md5 `9a836659afc9253d71abd0bc4ca76fe6`; last touched by the 2026-08-04 sync), every
  snapshot field is unchanged, `dashboard_as_of_date` is still 2026-07-28, and the sole diff at the latest
  sync is `dashboard_updated_relative` rolling "Updated 35 days ago" → **"Updated 42 days ago"**.

That last line cuts both ways and is the crux of the Uganda tail. It proves the **scrape is live** — the
pipeline polled the dashboard on schedule — but it also shows the **dashboard itself has not refreshed for
42 days**. So a Ugandan case occurring after 2026-07-28 would be visible in this feed only if the MoH
resumed publishing to that dashboard. Two consequences, both applied:

1. the 2026-07-28 → 09-08 window is treated as only **partially informative** about whether an event occurred
   (§7.2), rather than as 42 days of observed zeros; and
2. a **visibility factor** of **0.66** is applied to every event: P(a real event is reflected in *this* feed
   by the horizon). Last week's 0.70 is lowered because the one piece of live-backend evidence the earlier
   rounds leaned on (a revision of `total_persons_tested` at an unchanged as-of date) has now failed to
   repeat for two consecutive weeks.

**Median forecast: 0 new cases and 0 new deaths at every horizon; cumulative stays 20 / 2.** The whole
question is the upside.

### 7.2 Importation hazard — the upper tail

Calibrated on the in-repo record, with **DRC reported new confirmed cases** as the exposure metric:

| phase | window | DRC new confirmed | Uganda new confirmed | rate per source case |
|---|---|---|---|---|
| 1 — pre-hardening | 2026-05-14 → 06-21 | 1,048 − 8 = **1,040** | **20** | **0.019231** |
| 2 — hardened, PoE screening, **observed** | 2026-06-21 → 07-28 | 3,441.7 − 1,048 = **2,394** | **0** | zero-event evidence |
| 2 — hardened, **not observed** | 2026-07-28 → 09-05 | 6,604 − 3,441.7 = **3,162** | unknown | credited at **60%** |

(3,441.7 is the linear interpolation of the DRC cumulative at 2026-07-28, which the ledger brackets at
07-27 = 3,360 and 07-30 = 3,605.)

*Partial credit.* The hidden window is credited at **V_obs = 0.60** toward the zero-event evidence, and its
complement, **0.40 × 3,162 = 1,265 source cases**, is carried forward as *hidden exposure* inside the +1
window. This is the single most consequential judgement in the Uganda block, and it is a deliberate middle:
crediting it at 1.0 ("no news = no case") would treat the same 3,162 source cases as both evidence and
exposure and would halve the tail; crediting it at 0.0 would put P(a new reported case by +1) near 0.36,
which no reading of a dashboard reporting 0 admissions and 0 active contacts supports.

```
   zero-event exposure  = 2,394 + 0.60 * 3,162            = 4,291 source cases
   Jeffreys Gamma(0.5, 4291)  : mean 1.165e-4 , 95th 4.476e-4
   rule of three over all 5,556 : 5.400e-4   -> the Jeffreys 95th is the TIGHTER bound,
                                                so the tail is not artificially inflated
   phase-1 rate x phase-2 exposure would have predicted 106.8 importations;  0 seen
```

Full model, simulated draw-by-draw **correlated with the DRC case path** (so a resurgent DRC epidemic raises
Uganda's exposure in the same draw):

* λ = the Jeffreys phase-2 posterior ("controls hold"), replaced in an **absorbing control-erosion**
  scenario by λ ~ Gamma(2, mean **1.374e-3** = the phase-1 rate ÷ 14), entered at cumulative probability
  **0.022 / 0.040 / 0.062 / 0.085** by +1 … +4 (the prior's ladder, deliberately *not* lowered despite 5,556
  zero-event source cases and 79 case-free days, because a staler dashboard is a reason for caution);
* exposure per window = that draw's DRC new confirmed cases, plus the 1,265 hidden source cases in +1;
* each event is visible with probability **0.66**;
* cluster size = index case + a branching process with NB offspring, mean **0.333** (Uganda's own 15 imported
  → 5 local) and **k = 0.18** (M8 — replacing the prior's 0.40, which fattens this tail);
* CFR among new cases ~ Beta(2, 6): mean 0.25, 90% ≈ 0.06–0.52, straddling Uganda's realised 0.10 and M6's
  42%.

Resulting posterior probabilities (200,000 draws):

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| P(any new reported case **in that window**) | 0.135 | 0.054 | 0.063 | 0.072 |
| P(cumulative cases ≥ 21) | 0.135 | 0.169 | 0.205 | 0.241 |
| P(cumulative cases ≥ 22) | **0.049** | **0.067** | 0.089 | 0.114 |
| P(cumulative cases ≥ 23) | 0.026 | 0.037 | **0.051** | **0.068** |
| P(cumulative cases ≥ 24) | 0.017 | 0.024 | 0.033 | 0.045 |
| P(cumulative deaths ≥ 3) | 0.049 | **0.064** | **0.080** | **0.099** |
| P(any new reported death in that window) | 0.049 | 0.018 | 0.021 | 0.025 |

`hi50` (q75) for cumulative cases is **20** at every horizon because P(≥21) never reaches 0.25.
Cumulative-cases `hi90` = **21 / 22 / 23 / 23** are genuine q95 values. The +1 window carries ~3.4× the
exposure of any later window (1,265 hidden + ~636 forecast = 1,901, against ~566), which is why its per-window event probability
is much the largest.

### 7.3 Two declared floors, and why

Uganda's counts are single digits, so a 5% threshold lands on an integer boundary and a knife-edge decision
can hand back a row with *no* upside at all. The brief requires the upper bound to keep reflecting genuine
upside, so two bounds are **floored**, and both are declared here with the exact simulated numbers:

* **weekly-new deaths `hi90` = 1** at all four horizons. The raw q95 is **0** at every horizon
  (P(new death ≥ 1) = 0.049 / 0.018 / 0.021 / 0.025 — all below 5%). Reported as 1.
* **cumulative deaths `hi90` = 3 at +1.** The raw q95 is **2**: P(≥3) = **0.0489**, below 5% by 0.0011.
  +2/+3/+4 clear the threshold on their own (0.064 / 0.080 / 0.099 → q95 = 3). Reported as 3 throughout.

Weekly-new **cases** `hi90` = 1 needs no floor at any horizon (per-window P(≥1) = 0.135 / 0.054 / 0.063 /
0.072, all above 5%). All other Uganda values are untouched simulation quantiles.

---

## 8. Key assumptions, and where the data were too thin

1. **No turning point is imposed on cases; one is read on deaths.** The case median is a plateau with a
   −1.7%/week drift, which is *shallower* than the pooled −0.0014/day read and far shallower than the prior's
   −0.014/day. The deaths median declines ~3%/week, against the death series' own 28-day read of −11%/week.
   Both medians therefore sit at the **shallow end** of their own evidence. That is the deliberate response
   to §3: the two rounds that failed badly (07-28, 08-11) both extrapolated the most recent fortnight
   aggressively, in opposite directions.
2. **The biggest single risk is the mirror image of last week's.** Last week's read of a turn-down was built
   on a fitting window that has since been re-dated (§1.2), and the plateau read here rests on the corrected
   one. If the correction is itself wrong — if 4,120 at 08-06 and 4,294 at 08-08 are not what INSP published
   — the early-August weekly profile changes again and the plateau could revert to a decline. Defence: the
   values come from the **authoritative mirror**, are strictly monotone, close a hole rather than open one,
   and the 08-08 conflict resolves in favour of the primary SitRep document with a mechanically identifiable
   one-day mislabel in the mirror. The 90% lower bound at +4 (**8,123**, an increment 34% below median,
   equivalent to ~52 cases/day sustained for a month) is what covers being wrong about this.
3. **The unresolved-case pool points the other way and is deliberately not in the median.** 1,881 confirmed
   cases are neither dead nor recorded recovered, and the pool has grown +95/week for five weeks. A
   steady-state argument (resolutions must eventually equal incidence; resolved CFR is 0.59–0.67) would put
   weekly deaths at 335–360 rather than the 233–288 forecast here. §4.4 argues the shortfall is an
   administrative gap in **recovered** reporting rather than deferred deaths, on the grounds that
   1,881/563 × 7 = 23.4 days exceeds any clinical time-to-outcome in M2. If that is wrong, deaths are low —
   which is why the deaths `hi90` runs to **+43…+57%** of the median increment and why the +4 deaths `hi90`
   of 4,748 corresponds to ~380 reported deaths/week sustained for a month.
4. **Reported confirmations are throughput-limited, and that is part of the target.** ~14,700 suspected cases
   were under investigation at the last reading (2026-08-05, now **34 days stale**), and suspected cases in
   isolation have held at 738–869 across the anchor week (619–896 across the fortnight). Because the target is *reported* confirmed
   counts, that backlog is modelled as an **upside** (the dump term, P = 0.231 over the horizon), not netted
   out. The suspected-case columns themselves have not reported since 2026-08-08, so this term rests on a
   month-old stock figure — the thinnest input in the DRC block.
5. **The three-day nowcast gap is not exploited.** 2026-09-06 … 09-08 have happened but are unreported, and
   there is no post-anchor observation to condition on this week. The +1 window is therefore genuinely 8
   modelled days, and its band is wider than it would be with a floor. If the 09-06/07/08 SitReps turn out to
   have run at the observed 09-03/04/05 rate (~87/day), the +1 median of 636 will prove low by ~3%.
6. **The dump size distribution is one observation.** Hazard 0.0090/day is defensible from 1 event in 115
   days; median 280 is the observed excess; **log-sd 0.55 is a judgement, not an estimate.** The right tail of the cases
   forecast is sensitive to it, though less than one might fear — measured by re-running with the hazard set
   to zero (60,000 draws): the +4 cases `hi90` falls 10,416 → **10,281** (−135), the +1 `hi90` 7,494 →
   **7,405** (−89), the +4 deaths `hi90` 4,748 → **4,641** (−107), and the +4 cases median 8,916 → **8,831**
   (−85).
7. **Deaths and cases are coupled more loosely in the model than in the data, on purpose.** The simulated
   draw-by-draw weekly deaths/cases ratio has cv 0.166 (+1) to 0.209 (+4) and correlation 0.73 → 0.90, while
   the *observed* ratio cv over the last five weeks is 0.068. A tightly-coupled specification (passing
   realised case noise through to deaths) would give ratio cv ≈ 0.11 — still above the empirical 0.068, whose
   own sampling error on 5 observations is ±0.024. The wider coupling is kept because §3's 90% coverage of
   0.68 says the failure mode has been over-confidence, and because it is the deaths band that has to absorb
   assumption 3.
8. **Uganda: everything rests on a 42-day-old dashboard.** The V_obs = 0.60 partial credit (§7.2) and the
   visibility factor 0.66 are argued, not estimated, and they move the tail by a factor of ~3 between their
   plausible extremes (P(any new reported case by +1) ranges 0.04 at V_obs = 1.0 to 0.36 at V_obs = 0.0). No
   in-repo evidence discriminates between them. Consequently the Uganda rows should be read as *"the median
   is solid; the exact height of the tail is not"*. The median is solid for a reason independent of all of
   this: with 0 admissions, 0 active contacts, 821/831 contacts cleared and M9's clock expired on 2026-08-02,
   every plausible parameterisation puts P(≥21 reported cases) well under 0.5 at every horizon.
9. **The Uganda new-case CFR is a prior, not an estimate.** Beta(2, 6) is chosen to straddle Uganda's
   realised 2/20 = 0.10 and M6's 42% among hospitalised confirmed BDBV cases. With ~0.07 probability of any
   new case at all by +4, the data are far too thin for anything better; this is flagged rather than defended.
10. **Uganda's phase-1 rate is not used for the median and would be absurd if it were.** 0.019231 per DRC
    source case applied to the 5,556 phase-2 source cases predicts **106.8** importations against 0 observed.
    It enters only as the anchor for the erosion scenario's mean (÷14).

---

## 9. Self-check

`scripts/numbers_forecast_selfcheck_2026-09-08.py`, run against the emitted CSV alone and re-deriving both
anchors from `data/processed/` by its own rules: **334 checks, all pass.**

| requirement | result |
|---|---|
| header matches the required schema, and is identical to `2026-09-01_full.csv` | pass |
| 32 rows; **16 per country**; one row per country × metric × type × horizon | pass |
| `metric ∈ {cases,deaths}`, `type ∈ {new,cumulative}`, `horizon ∈ {+1..+4}` | pass |
| all values non-negative integers | pass |
| `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on all 32 rows | pass |
| 50% and 90% widths non-decreasing with horizon on all 16 series; **strictly** increasing on all 8 DRC series | pass |
| `horizon_date` = the next four Sunday week-endings on/after `forecast_date` (re-derived, not copied) | pass — 09-13, 09-20, 09-27, 10-04 |
| `anchor_date` and `days_from_anchor` consistent with the independently re-derived anchors | pass — DRC 8/15/22/29 from 2026-09-05; Uganda 47/54/61/68 from 2026-07-28 |
| every cumulative bound ≥ anchor | pass |
| cumulative median = anchor + running sum of the new medians, both metrics, both countries | pass |
| implied cumulative CFR (median path) inside the data-derived [0.42, 0.52] | pass — 0.478 / 0.475 / 0.472 / 0.469 |
| implied marginal weekly deaths/cases inside [0.35, 0.60] | pass — 0.453 / 0.431 / 0.429 / 0.424 |
| CFR corner brackets (lo90 D ÷ hi90 C, hi90 D ÷ lo90 C) inside [0.33, 0.60] | pass — [0.454, 0.505] at +1 … [0.372, 0.585] at +4 |
| source ledgers non-decreasing (data integrity) | pass |
| implied *R* from the median weekly case path, gamma generation interval mean 15.3 sd 9.3 (M2), inside [0.75, 1.15] | pass — **0.975 / 1.037 / 0.977 / 0.961** |
| every outbreak figure traces to `data/processed/`; every method parameter traces to M1–M9 | pass, §1 |

*R sanity check in full.* With a gamma generation interval of shape (15.3/9.3)² = 2.708 and scale
9.3²/15.3 = 5.653 (M2), `R = (1 + r·scale)^shape`. The median weekly case path (+1 normalised from 8 days to
7) gives r = −0.00166, +0.00242, −0.00152, −0.00257 /day across the four steps and **R = 0.975, 1.037, 0.977,
0.961** — a forecast sitting essentially on the epidemic threshold, which is what a five-week plateau means.
The growth mixture's four regime centres map to R = **0.985** (plateau), **0.787** (decline onset),
**0.572** (rapid control) and **1.318** (resurgence).

---

**Scope reminder.** This document and `forecasts/numbers/2026-09-08_full.csv` forecast **reported confirmed
counts** and nothing else. They do not forecast curve-shape change, cross-border spillover, or true burden net
of under-ascertainment.
