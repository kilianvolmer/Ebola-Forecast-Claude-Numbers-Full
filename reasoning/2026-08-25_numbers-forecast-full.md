# Four-week-ahead count forecast — 2026 Bundibugyo EVD outbreak (DRC + Uganda)

**forecast_date:** 2026-08-25 (Tuesday)
**Output CSV:** `forecasts/numbers/2026-08-25_full.csv` — 32 rows = 2 countries × 2 metrics × 2 types × 4 horizons
**Scripts:**
- `scripts/numbers_forecast_diagnostics_2026-08-25.py` — data-quality screen and metadata-anchored ledger repair, de-spiking, weekly aggregation, interval-censored growth regression, CFR/lag/dispersion reads, staleness measurement, back-test of the 2026-08-18 forecast
- `scripts/numbers_forecast_2026-08-25.py` — the 200,000-draw Monte-Carlo forecast and CSV emission (seed 20260825)
- `scripts/numbers_forecast_selfcheck_2026-08-25.py` — an **independent** validator that re-derives both anchors and the reported floors from `data/processed/` by its own rules and re-checks every constraint against the emitted CSV alone

**Target.** *Reported* **confirmed** cumulative cases and deaths, and the weekly increments, as they will
stand in the national reporting feeds at each horizon date. This is a forecast of **reported counts only**.
It is not a forecast of curve-shape change (`forecasts/turning_points/`), of cross-border spillover
(`forecasts/spread/`), or of true burden net of under-ascertainment (`forecasts/underreporting/`).

**Prior.** `reasoning/2026-08-18_numbers-forecast-full.md` + `forecasts/numbers/2026-08-18_full.csv` were read
as a prior and back-tested (§3). **The prior verified well** — its +1 cumulative medians were 1.0% (cases) and
1.1% (deaths) above the nowcast actual, both inside the 50% interval — so its architecture (damped growth +
Monte-Carlo ensemble; Jeffreys importation hazard for Uganda) is retained essentially unchanged. What moves
this week is the *evidence*: the incidence level has come down from ~94 to ~86 confirmed cases/day and the
growth read has crossed zero. Nothing was copied.

---

## 1. Sources

### 1.1 Outbreak figures — repository only

| Item | File | Provenance |
|---|---|---|
| DRC daily cumulative confirmed cases / deaths / recovered / suspected / isolation / under-investigation, 2026-05-14 → **2026-08-22** | `data/processed/DRC_numerical_data_daily.csv` | INSP RDC daily SitReps. `DRC_numerical_data_daily_metadata.json` records the authoritative GitHub mirror `https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/` — latest **2026-08-20 → 5,375 cases / 2,557 deaths / 1,167 recovered / 737 in isolation** — plus 13 dates served by an INSP-website scraper fallback (e.g. SitRep #99 `https://insp.cd/sitrep-n099-mvebdb-21-08-2026/`, #100 `https://insp.cd/sitrep-n0100-mvebdb-22-08-2026/`) |
| Uganda daily new/cumulative confirmed cases, 2026-05-15 → **2026-07-28** (66 rows, byte-identical for a fourth week: md5 `9a836659afc9253d71abd0bc4ca76fe6`) | `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda MoH dashboard |
| Uganda snapshot (deaths, recoveries, admissions, contacts, imported/local split, testing, screening) at **2026-07-21 and 2026-07-28** | `data/processed/uganda/numerical_data_uganda_numerical_values.csv`, `numerical_data_uganda_metadata.json` | Uganda MoH dashboard |
| Evidence that INSP SitReps get revised/superseded | `data/processed/outdated_INSP_reports.csv` (3 supersessions) | — |

Both feeds are **national-authority** sources (INSP RDC; Uganda MoH), so no WHO-vs-aggregator reconciliation
was required and none was performed. Anchors are kept **per country** and never mixed.
**No current-outbreak figure in this document or in the CSV comes from the web.**

*Revision check.* `git diff 37c5bae~1 37c5bae -- data/processed/` shows **seven appended DRC rows
(2026-08-16 … 08-22) and no back-revision of any existing DRC value**; the 2026-08-15 row additionally gained
its isolation figure (730) as the mirror caught up, **confirming the scraper values 4,945 / 2,325 / 1,040 that
last week's forecast anchored on**. Uganda: one genuine back-revision — `total_persons_tested` at as-of
2026-07-28 was revised **2,482 → 3,525 (+1,043, +42%)** — with every other field, including cumulative cases
(20) and deaths (2), unchanged, and `dashboard_as_of_date` still 2026-07-28 while
`dashboard_updated_relative` rolled to "Updated 28 days ago". §7.1 draws the consequence.

### 1.2 Data-quality screen — the scraper mislabels tiles; the repair is now rule-based off the metadata

The combined DRC file is fed by **two paths**: the GitHub mirror of the INSP SitRep tables (authoritative,
labels correct) and an INSP-website *grid* scraper used only for dates the mirror lacks. The metadata block
names exactly which dates went through the scraper — **13 of 92 rows**: 2026-07-12, 07-14, 07-21, 07-24,
08-05, 08-06, 08-12, 08-13, 08-14, 08-16, 08-18, 08-21, 08-22. The scraper assigns the dashboard tiles to
indicator names **by position**, and the position order is not stable, so on those rows the *values* are
trustworthy but the *labels* are not.

The repair rule (in the diagnostics module, applied **only** to those 13 dates, never to a mirror row):
the three cumulative confirmed series C(ases)/D(eaths)/R(ecovered) are non-decreasing and satisfy C ≥ D and
C ≥ R; take the row's reported values as an unordered multiset and assign them to slots so as to minimise
distance to the value each slot would have by interpolation between its nearest bracketing **mirror**
observations (extrapolation at the trailing rate past the end of the mirror), subject to those hard
constraints. Values fitting no slot are dropped; slots with no value stay missing. What it does:

```
   date        stored as                              repaired to                     mirror?
   2026-08-06  C=5  D=53  R=3                         all three DROPPED (row void)     scraper
   2026-08-12  C=4665  D=634   R=2184                 C=4665  D=2184   (634 dropped)   scraper
   2026-08-13  C=4727  D=749   R=2214                 C=4727  D=2214   (749 dropped)   scraper
   2026-08-14  C=4843  D=777   R=2272                 C=4843  D=2272   (777 dropped)   scraper
   2026-08-16  C=5021         R=1061                  C=5021  R=1061   (no repair)     scraper
   2026-08-18  C=5208         R=2476                  C=5208  D=2476                   scraper
   2026-08-21  C=2606         R=5458                  C=5458  D=2606                   scraper
   2026-08-22  C=2642         R=1200                  D=2642  R=1200                   scraper
```

Six of the 13 scraper rows (07-12, 07-14, 07-21, 07-24, 08-05, 08-16) need **no** repair, which is the
control that the rule is not over-firing. The repaired C/D/R series have **zero monotonicity violations** over
89/89/74 observations. The rule reproduces last week's hand-diagnosed 08-12/13/14 transposition from a
general principle, and the fact that the mirror has since confirmed the 08-15 values that repair bracketed is
direct evidence the approach works.

**2026-08-06 is rejected for the third week.** It is still the only row where confirmed deaths exceed
confirmed cases (`5 cases / 53 deaths` between 3,973 and 4,209); the metadata shows the scraper produced it
(report #84, `downloaded_report: false`). With the empty 2026-08-05 and the missing 08-07 this leaves the
**2026-08-04 → 08-08 reporting hole**, which is now 16 days behind the anchor and no longer drives the level.

**Outlier scan** (step > 3× the ±4-day local median rate **and** excess > 100), run on the repaired series:
exactly one flag in the whole record, **2026-07-22** (+369 cases / +236 deaths against local medians 77.0 /
37.0; excess **+292 / +199**, within-step CFR 0.640). It is kept in the anchor — the anchor is the *reported*
figure — and removed from every growth and CFR estimate. **31 dump-free days** have now passed.

### 1.3 Method / parameter sources — web only, no outbreak counts taken

Re-verified this week (accessed 2026-08-25):

| # | Source | What is used |
|---|---|---|
| M1 | WHO Ebola Response Team, *Ebola Virus Disease in West Africa — The First 9 Months of the Epidemic and Forward Projections*, **NEJM 2014;371:1481–95**. <https://www.nejm.org/doi/full/10.1056/NEJMoa1411100> · <https://pubmed.ncbi.nlm.nih.gov/25244186/> | Re-verified: **serial interval 15.3 days**; **CFR 70.8% (95% CI 69–73) among persons with known clinical outcome**. SI used as the generation interval (damping timescale §4.4, R check §6); 70.8% benchmarks the resolved-case CFR read in §4.5. |
| M5 | Funk S. *et al.*, *Assessing the performance of real-time epidemic forecasts: a case study of Ebola in the Western Area region of Sierra Leone, 2014-15*, **PLOS Comput Biol 2019;15(2):e1006785**. <https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1006785> · <https://pubmed.ncbi.nlm.nih.gov/30742608/> | Re-verified: "good probabilistic calibration was achievable at short time horizons of one or two weeks ahead but model predictions were increasingly unreliable at longer forecasting horizons". Supports the strong widening at +3/+4 and the caveat in §8.13. |
| M6 | **CDC, *History of Ebola Outbreaks*.** <https://www.cdc.gov/ebola/outbreaks/index.html> | Re-verified: prior Bundibugyo-virus outbreaks **Uganda 2007 — 131 cases / 42 deaths (32%)** and **DRC 2012 — 62 cases / 34 deaths (55%)**; pooled 76/193 = **39.4%**; CDC states BDBV "causes death in about 30% of people who contract it". Outer CFR sanity band only. *(The page carries a 2026 row for DRC/Uganda with no figures; no current-outbreak number was taken from it.)* |
| M8 | Lau M.S.Y. *et al.*, *Spatial and temporal dynamics of superspreading events in the 2014–2015 West Africa Ebola epidemic*, **PNAS 2017;114(9):2337–42**. <https://www.pnas.org/doi/10.1073/pnas.1614595114> · <https://pubmed.ncbi.nlm.nih.gov/28193880/> | Re-verified citation and finding that the epidemic "was largely driven and sustained by superspreading". NB offspring distribution with EVD k ≈ 0.37 ⇒ the Uganda importation-cluster dispersion k = 0.40 (§7.2). |
| M10 | WHO recommended criteria for declaring the end of an EVD outbreak. <https://www.who.int/docs/default-source/inaugural-who-partners-forum/who-recommended-criteria-for-declaring-the-end-of-the-ebola-virus-disease-outbreak.pdf> · <https://reliefweb.int/report/democratic-republic-congo/who-recommended-criteria-declaring-end-ebola-virus-disease-outbreak> | Re-verified: an outbreak is interrupted when **no confirmed or probable case is detected for 42 days — twice the 21-day maximum incubation period** — since the last potential exposure. Dates Uganda's end-of-outbreak clock (§7.1). |
| **M12** *(new)* | Liyanage Y.R., Chowell G., Pogudin G., Tuncer N., *Structural and Practical Identifiability of Phenomenological Growth Models for Epidemic Forecasting*, **Viruses 2025;17(4):496**, doi:10.3390/v17040496. <https://pmc.ncbi.nlm.nih.gov/articles/PMC12031297/> | Practical-identifiability analysis of GGM / GLM / Richards / generalized Richards. Their practical-identifiability work rests on datasets with **complete ascending *and* plateau phases**, and they quantify uncertainty by **parametric bootstrap**. Used as the justification for *not* fitting a Richards/GLM final-size model to this feed (§4.3): the plateau is one week old, so K and the deceleration parameter are not yet practically identifiable and a fitted final size would be an artifact of the prior. |
| **M13** *(new)* | Chowell G. *et al.*, *Using phenomenological models for forecasting the 2015 Ebola challenge*, **Epidemics 2018;22:62–70**. <https://pubmed.ncbi.nlm.nih.gov/27913131/> · <https://www.sciencedirect.com/science/article/pii/S1755436516300433> · and Hsieh Y.-H., *Richards Model: A Simple Procedure for Real-time Prediction of Outbreak Severity*. <https://www.worldscientific.com/doi/abs/10.1142/9789814261265_0009> | The generalized Richards model "captures a range of early epidemic growth profiles ranging from sub-exponential to exponential growth" and outperformed the logistic in final-size estimation; in the Richards family the turning point t_c is the inflection from increasing to decreasing rate of **cumulative** cases. Read as: a *decelerating* parameterisation is the right default for EVD, but the turning point is a fitted quantity, not something to impose. |

Carried forward from the 2026-08-18 round, not re-fetched this week (each was verified then; nothing about
this week's data changes what is taken from them):

| # | Source | What is used |
|---|---|---|
| M2 | Wallinga J. & Lipsitch M., **Proc R Soc B 2007;274:599–604**. <https://pubmed.ncbi.nlm.nih.gov/17476782/> | Gamma-GI form **R = (1 + r/b)^a**, a = (μ/σ)² = 2.707, b = μ/σ² = 0.1769 d⁻¹ from M1's 15.3 ± 9.3 d. Plausibility check on r only (§6). |
| M3 | Viboud C., Simonsen L., Chowell G., **Epidemics 2016**. <https://pubmed.ncbi.nlm.nih.gov/27266847/> | GGM `C′(t) = r·C(t)^p`; for the largest West-African EVD district outbreaks **mean p = 0.59, range 0.14–0.97** — sub-exponential growth is the norm. Justifies damping rather than constant-r extrapolation. |
| M4 | Viboud C. *et al.*, *The RAPIDD ebola forecasting challenge: synthesis and lessons learnt*, **Epidemics 2018**. <https://www.sciencedirect.com/science/article/pii/S1755436517301275> | Ensembles beat individual models; **no relationship between model complexity and accuracy**; the best short-term models were **reactive models with few parameters fitted to a short and recent part of the outbreak**; the *uncontrolled outbreak with substantial reporting noise* scenario was poorly predicted by every team. |
| M7 | CEPI, *Bundibugyo virus — what it is and what it is not*. <https://cepi.net/bundibugyo-virus-what-it-and-what-it-not> | Historical BDBV CFR "between 30 percent and 50 percent"; **no licensed vaccine** ⇒ no ring-vaccination brake ⇒ **no sharp truncation is engineered into the path**. |
| M9 | Hanley J.A. & Lippman-Hand A., **JAMA 1983;249:1743–5**. <https://jhanley.biostat.mcgill.ca/c607/ch08/zero_numerator.pdf> | Rule of three: 0 events in n ⇒ 95% upper bound 3/n. Cross-checks the Jeffreys posterior (§7.2). |
| M11 | Nowcasting / right-truncation: *Nowcast-It* <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/>; McGough S.F. *et al.*, NobBS, PLOS Comput Biol 2020 <https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7162546/> | Reporting delays "distort accurate disease forecasting during epidemics". Motivates estimating growth on **interval-censored increments** rather than on a gap-interpolated daily series (§4.2). |

---

## 2. Framing

**Affected countries (both included): DRC and Uganda.**

* **DRC** — active transmission, **now plateauing**. Included.
* **Uganda** — included as a **contained-but-not-closed** chain, not an excluded medevac/imported-only record:
  the MoH snapshot shows **15 imported and 5 locally acquired** among 20 confirmed, i.e. genuine autochthonous
  transmission occurred, with 2 deaths. Transmission is interrupted (last new confirmed case **2026-06-21**;
  0 current admissions; 0 active contacts; 821/831 contacts completed 21-day follow-up). The 42-day clock
  (M10) expired **2026-08-02**; at `forecast_date` it is **65 days** since the last case and **91 days** by +4.
  The repository contains no end-of-outbreak field, so the chain is treated as open but forecast at its
  frozen level.
* **Excluded:** none. `data/processed/` contains no other country.

**Anchors.** The repaired ledger runs to 2026-08-21 for cases and 2026-08-22 for deaths, but those two rows
are *scraper* rows whose labels had to be repaired and which the mirror has not yet confirmed. The anchor is
therefore the newest date on which **both** metrics come from the authoritative mirror at their stored
labels:

| Country | anchor_date | cumulative confirmed cases | cumulative confirmed deaths | naive cumulative CFR |
|---|---|---|---|---|
| DRC | **2026-08-20** (Thursday) | **5,375** | **2,557** | 0.4757 |
| Uganda | **2026-07-28** (Tuesday) | **20** | **2** | 0.10 |

The already-reported post-anchor figures — **5,458 cases (2026-08-21)** and **2,642 deaths (2026-08-22)** —
are *not* discarded. They enter twice: as evidence on the current incidence level (§4.3), and as **hard
lower floors on every DRC cumulative bound**, since a forecast may not fall below a figure already published.
Neither floor binds (the tightest lower bound, +1 `lo90`, is 6,011 / 2,898).

**Horizons.** Week-ending day verified as **Sunday** in both scripts (WHO epi-week convention; also the
convention every prior round in `forecasts/numbers/` used). `forecast_date` 2026-08-25 is a Tuesday, so the
prior round's +1 (2026-08-23) has passed and the first horizon is 2026-08-30.

| horizon | horizon_date | weekday | days_from_anchor (DRC) | days_from_anchor (Uganda) |
|---|---|---|---|---|
| +1 | 2026-08-30 | Sunday | **10** | **33** |
| +2 | 2026-09-06 | Sunday | 17 | 40 |
| +3 | 2026-09-13 | Sunday | 24 | 47 |
| +4 | 2026-09-20 | Sunday | 31 | 54 |

`+0` = anchor_date, so `cumulative(+k) = anchor + Σ new(+1..+k)`. The DRC anchor is a **Thursday**, so the
DRC `+1` window is **10 days** (2026-08-21 … 08-30) and +2/+3/+4 are clean 7-day weeks — the +1 `new` row is
therefore not directly comparable with the others. Uganda's anchor is 28 days old, so its +1 window is 33
days and already contains **1,933 DRC confirmed cases reported 2026-07-28 → 08-20** as fixed, known
importation exposure (DRC cumulative at 07-28 interpolated as 3,441.7 between 07-27 = 3,360 and 07-30 = 3,605).

---

## 3. Back-test of the 2026-08-18 forecast — the prior verified

The prior anchored on 2026-08-15 (4,945 / 2,325) and its +1 was **2026-08-23**, one/two days past the end of
the current feed. Observed 2026-08-21 = 5,458 cases; observed 2026-08-22 = 2,642 deaths. Nowcasting forward at
the clean trailing rates (85.50 cases/day over 08-15→08-21; 45.29 deaths/day over 08-15→08-22):

| DRC, cumulative @ 2026-08-23 | forecast median | 50% | 90% | est. actual | error | inside? |
|---|---|---|---|---|---|---|
| confirmed cases | 5,688 | 5,582–5,814 | 5,445–6,096 | **≈5,629** | **−59 (−1.0%)** | **50% ✓, 90% ✓** |
| confirmed deaths | 2,718 | 2,655–2,795 | 2,577–2,985 | **≈2,687** | **−31 (−1.1%)** | **50% ✓, 90% ✓** |

On the increment — what the model actually forecast — the +1 window's implied daily rate was 92.88 cases/day
and 49.12 deaths/day against realised **85.50** and **45.29**: realised/forecast = **0.921 / 0.922**.

**Error history on the weekly-new case increment: 0.744 (2026-07-28 round), 0.848 (08-04), 1.771 (08-11),
0.921 (08-18).** The sign still oscillates and the mean is near 1, so there is no persistent bias to correct.
The 08-11 blow-out is explained (a reporting hole read as a turn) and the structural fixes made last week held
up. The response this week is therefore **not** another architecture change: the model is kept and the
parameters are re-estimated on the new data. Consistent with M4 — reactive, few-parameter models fitted to a
short and recent window are what work at these horizons — and with M12/M13 — a decelerating parameterisation
is right, but the turning point is fitted, never imposed.

---

## 4. DRC — evidence and arithmetic

### 4.1 What the feed actually did

```
   date        cum cases   cum deaths   daily step (cases / deaths)     source
   2026-08-04     3973        1801                                      mirror
   2026-08-05..07  ---         ---       reporting hole (3 days)
   2026-08-08     4209        1916       +236 / +115 over 4 d           mirror
   2026-08-09     4381        2011       +172 / +95   <- catch-up day   mirror
   2026-08-10     4449        2061       + 68 / +50                     mirror
   2026-08-11     4566        2128       +117 / +67                     mirror
   2026-08-12     4665       (2184)      + 99 / +56                     scraper (repaired)
   2026-08-13     4727       (2214)      + 62 / +30                     scraper (repaired)
   2026-08-14     4843       (2272)      +116 / +58                     scraper (repaired)
   2026-08-15     4945        2325       +102 / +53                     mirror
   2026-08-16     5021         ---       + 76                           scraper
   2026-08-17     5105        2420       + 84 / +95 over 2 d            mirror
   2026-08-18     5208       (2476)      +103 / +56                     scraper (repaired)
   2026-08-19     5290        2516       + 82 / +40                     mirror
   2026-08-20     5375        2557       + 85 / +41   <- ANCHOR         mirror
   2026-08-21    (5458)      (2606)      + 83 / +49                     scraper (repaired)
   2026-08-22      ---       (2642)             / +36                   scraper (repaired)
```

**14 of the 15 days from 08-08 to 08-22 carry a usable cases or deaths figure, with no hole and no dump.**
This is the cleanest stretch of the whole record and it is what the level and trend are read from.

### 4.2 Growth: interval-censored regression, plus block and weekly cross-checks

The gaps and the unequal reporting intervals are handled by fitting `i(t) = exp(a + b·t)` directly to the
**observed increments**, each treated as a Poisson/quasi-Poisson count with mean equal to the integral of
`i` over its own interval (M11 — no interpolation, no gap-filling). De-spiked for 2026-07-22.

| window ending 2026-08-20 | cases: level@anchor, r (se), ×/wk | deaths: level@anchor, r (se), ×/wk |
|---|---|---|
| last 10 d *(all post-hole)* | **81.62/d, r = −0.0208 (0.0170), ×0.864** | **41.53/d, r = −0.0296 (0.0169), ×0.813** |
| last 14 d | 95.83/d, +0.0111 (0.0195), ×1.081 | 48.94/d, +0.0059 (0.0198), ×1.042 |
| last 18 d | 94.68/d, +0.0088 (0.0154), ×1.064 | 48.53/d, +0.0042 (0.0156), ×1.030 |
| last 21 d | 97.80/d, +0.0139 (0.0118), ×1.102 | 49.58/d, +0.0075 (0.0119), ×1.054 |
| last 28 d | 88.87/d, +0.0025 (0.0075), ×1.018 | 49.43/d, +0.0078 (0.0075), ×1.056 |
| last 35 d | 92.59/d, +0.0066 (0.0048), ×1.047 | 50.45/d, +0.0099 (0.0048), ×1.071 |
| last 42 d | 98.78/d, +0.0117 (0.0039), ×1.086 | 51.62/d, +0.0117 (0.0037), ×1.086 |

The month-scale reads are still **positive** (+0.003 to +0.012/d); only the 10-day read is negative, and its
se is large. **The identifiable statement is that r has crossed from clearly positive to approximately zero,
not that a decline is established.**

**Cross-check 1 — matched clean blocks.** The two 6-day halves of the post-hole stretch, each bounded by
reported cumulative values, each dump-free:

```
 2026-08-09 -> 08-15   cases 94.00/d   deaths 52.33/d   incremental CFR 0.5567
 2026-08-15 -> 08-21   cases 85.50/d   deaths 46.83/d   incremental CFR 0.5478
 ratio                       0.910           0.895
 implied r                 -0.0157/d       -0.0186/d      (x0.897 / x0.878 per week)
```

Cases and deaths agree to within 1.5 percentage points on the ratio — that is the signature of a real change
in level rather than a reporting artifact in one column.

**Cross-check 2 — weekly de-spiked totals, week ending Sunday.**

```
wk end 06-28   255.5  x1.065      wk end 08-02   540.0  x0.987
wk end 07-05   320.5  x1.254      wk end 08-09   579.0  x1.072
wk end 07-12   339.0  x1.058      wk end 08-16   640.0  x1.105   <- highest week of the outbreak
wk end 07-19   460.0  x1.357      wk end 08-23   437.0  (5 of 7 days = 87.4/d, 7-d equiv 612, x0.956)
wk end 07-26   547.0  x1.189
```

This is the **most conservative** read available and it is the reason the median is not pushed harder down:
the last *complete* week was the largest of the outbreak, and only the truncated current week is below it,
by ~4%. The 6-day-block read (−10%/wk) and the weekly read (−4%/wk) bracket the truth.

**Cross-check 3 — the other reported flows all moved the same way.**

| indicator | reading | direction |
|---|---|---|
| **recoveries** | 28.50/d (08-09→08-15) → 25.40/d (08-15→08-20) → 16.5/d (08-20→08-22) | **decelerating** |
| confirmed deaths | 52.33/d → 46.83/d over the two matched 6-day blocks | decelerating |
| suspected in isolation (stock) | 730 (08-15) → 782 (08-17) → **837 (08-19, series high)** → 737 (08-20) | **noisy, uninformative** |
| suspected under investigation (backlog) | 13,393 (08-04) / 14,673 (08-05); **no reading in 20 days** | large, stale |

Recoveries corroborate. The isolation stock is the one indicator pointing the other way — it hit a series
high of 837 on 08-19 — but it has bounced 570 → 730 → 782 → 837 → 737 inside a week and carries no weight;
it is noted in §8 as an upside risk, not used in the centre.

### 4.3 Anchor incidence level I₀ — and why no final-size model is fitted

Candidates for the daily reported confirmed-case rate at 2026-08-20:

| estimate | value | comment |
|---|---|---|
| interval-censored 10-day fit, level @ anchor | 81.62 | fits a steep negative r, so its level is pulled down |
| 08-15 → 08-21 (6 d, includes the post-anchor day) | 85.50 | cleanest recent block |
| 08-15 → 08-20 (5 d) | 86.00 | |
| **adopted I₀** | **87.00** | |
| 08-14 → 08-21 (7 d) | 87.86 | |
| 08-17 → 08-21 (4 d) | 88.25 | |
| interval-censored 28-day fit, level @ anchor | 88.87 | |
| 08-09 → 08-20 (11 d, all post-hole) | 90.36 | |
| 08-13 → 08-20 (7 d) | 92.57 | |
| interval-censored 21-day fit, level @ anchor | 97.80 | window straddles the hole |
| 08-08 → 08-15 (7 d) | 105.14 | inflated by the 08-09 catch-up — not used |

**I₀ = 87.0/day**, the centre of the four clean short-window reads (85.5, 86.0, 87.9, 88.3) and 3.8% below
the 11-day post-hole block. `I₀ ~ lognormal(log 87.0, 0.11)`, 90% interval **[72.6, 104.3]**, which covers
every candidate in the table except the discarded catch-up-inflated 105.14. Last week's adopted I₀ was 92.0
and realised ≈85.5–87.9, so this is a deliberate 5.4% step down onto the observed level.

*Why not a Richards / generalized-logistic final-size fit.* Because M12's practical-identifiability results
are established on series with a **complete ascending and plateau phase**, and here the plateau is one week
old. Fitting K to a curve that has only just flattened would return a final size determined by the
parameterisation rather than the data. The damped-growth form used below is deliberately *local* — it
extrapolates a decaying growth rate, and has no carrying capacity to over-identify.

### 4.4 Model specification (DRC)

Damped-growth daily de-spiked incidence (M3/M13-motivated), Monte-Carlo ensemble (M4), 200,000 draws,
seed 20260825. Window totals are exact integrals of `I(t)` on a 0.25-day grid.

```
r(t) = r_inf + (r0 - r_inf) * exp(-t / tau)
I(t) = I0 * exp( r_inf*t + (r0 - r_inf)*tau*(1 - exp(-t/tau)) )
```

| parameter | draw | rationale |
|---|---|---|
| `I0` | lognormal(log **87.00**, **0.11**) cases/day | §4.3; 90% [72.6, 104.3] |
| `r0` | N(**−0.005**, **0.013**) /d | Centre sits between the weekly read (ln 0.956 / 7 = −0.0064/d) and the 28-day fit (+0.0025/d), i.e. it does **not** extrapolate the −0.0208 of the 10-day fit nor the −0.0157 of the 6-day blocks. sd from the spread across the recent estimators (−0.0208, −0.0157, −0.0064, +0.0025, +0.0088, +0.0139) combined with their sampling se. 90% span **[−0.026, +0.016]/d = ×0.83–×1.12/wk**; **35% of draws have r0 > 0.** |
| `r_inf` | N(**−0.011**, **0.021**) /d | Asymptotic growth, ×0.926/week. Motivated by the monotone deceleration of r across the record (+0.037 → +0.014 → +0.007 → ≈0 → now negative) and by decelerating deaths and recoveries. 90% span [−0.046, +0.024]/d; **30% of draws have r_inf > 0** (growth resumes). |
| `tau` | lognormal(log **14** d, 0.45) | 90% ≈ [6.7, 29.3] d, centred on M1's 15.3-day serial interval |
| reporting staleness `L` | 0/1/2/3 d w.p. **0.833/0.095/0.048/0.024**, persistent per draw | **Measured, not assumed**: for each of the last 42 covered calendar days, the age of the newest usable record. Mean 0.262 d. All **7** Sundays since 2026-07-01 carry a same-day cases record, so this is conservative for Sunday horizons. |
| batch dump | per 7 days: Bernoulli(**0.11**) × lognormal(log 290, 0.60) cases, scaled to window length | empirical base rate 1 dump in the 100-day (14.3-week) series = 0.070/wk, uplifted ~1.6× because ~14,000 suspected cases were still under investigation at the last reading; median size 290 ≈ the one observed excess (292) |
| count noise | negative binomial with **empirically estimated daily dispersion**: cases **k = 10.0**, deaths **k = 12.0**; a window of *n* days uses k = n·k_daily | estimated on genuinely observed consecutive-day steps: cases var/mean 8.22 (21 d) / 7.71 (28 d) ⇒ k_daily 12.44 / 13.57; deaths 4.68 / 4.15 ⇒ k_daily 13.50 / 15.48. The adopted values are **wider than every point estimate**, deliberately, per M4/M5. |
| regime noise | ×lognormal(0, **0.070**) | shared multiplicative reporting-regime noise applied to cases and deaths together so they stay correlated; **reduced from 0.075** because the feed lost no days this week and every scraper defect was repairable |
| CFR | §4.5 | deaths = NB(CFR·(lag-mixed case rate)·window + CFR_batch·batch), cumulative deaths capped at cumulative cases |

### 4.5 Deaths and CFR

De-spiked incremental CFR over clean, endpoint-bounded windows:

```
 08-15 -> 08-20  0.5395     08-13 -> 08-20  0.5293     08-09 -> 08-15  0.5567
 08-15 -> 08-21  0.5478     08-14 -> 08-21  0.5431     08-09 -> 08-20  0.5493
 08-17 -> 08-21  0.5269     08-10 -> 08-20  0.5356     08-08 -> 08-20  0.5497
 mean of those nine reads 0.540
 weekly, full weeks:  07-26 0.495  08-02 0.500  08-09 0.525  08-16 0.565  (08-23 partial 0.617)
 naive cumulative @ anchor:  2557/5375 = 0.4757  (0.4702 a week ago -- still rising ~0.005/wk)
 CFR among RESOLVED cases @ anchor:  2557/(2557+1167) = 0.6866
```

* **Lag structure, re-estimated on 13 complete weeks:** corr(log weekly deaths, log weekly cases) is highest
  at **lag 0** (**0.9679**, vs 0.9263 at 1 week and 0.9048 at 2 weeks). Pooled incremental CFR 0.460 (lag 0),
  0.531 (lag 1), 0.608 (lag 2). The resolved-case CFR of **0.6866** remains almost exactly M1's known-outcome
  70.8%, confirming that deaths are ascertained ahead of recoveries in this ledger.
* **Adopted:** deaths driven **contemporaneously** with reported cases plus a **one-week lag component** —
  the case rate feeding deaths in window *k* is `(1−w)·rate_k + w·rate_{k−1}` with `w ~ Beta(2, 8)`
  (mean 0.20); `rate_0` = the observed 92.60/day over 2026-08-10 → 08-20, the 10 days matching window +1.
  On a *declining* curve this lag term raises the incremental CFR slightly, which is exactly what the
  weekly series has been doing (0.500 → 0.525 → 0.565).
* CFR level per draw ~ **N(0.532, 0.045)**, weekly drift ~ N(0, 0.010), clipped to [0.32, 0.72]. The centre
  is **lowered** from last week's 0.535 to sit just below the mean of the nine direct endpoint reads (0.540),
  so that after the lag uplift the *implied* incremental CFR lands at **0.538–0.543** — on the data rather
  than above it. (Last week's 0.535 + lag implied 0.529–0.537 against a then-realised 0.5395–0.5478.)
* Batch-dump cases convert at CFR ~ N(**0.67**, 0.08) (observed within the 07-22 step).
* **Sanity band.** Historical BDBV CFR 30–55% (M6/M7, pooled 39.4%). A *confirmed-only* ledger in which
  deaths are ascertained faster than recoveries must sit **above** the true infection CFR, so a reported
  incremental CFR near 0.54 against a naive cumulative CFR of 0.476 is what is expected.

### 4.6 Scale check on the central path

31-day increment from the anchor (5,375 / 2,557) under alternative extrapolations, with the probability the
forecast's +4 cumulative-case predictive assigns to reaching that level:

| assumption | cum 2026-09-20 | P(forecast ≥ this) |
|---|---|---|
| ×0.90/week sustained | 7,530 | 0.769 |
| **posterior median reported (this forecast)** | **7,858** | **0.500** |
| ×0.95/week sustained | 7,788 | 0.602 |
| flat at 08-15→08-21 (85.50/day) | 8,026 | 0.446 |
| flat at the adopted I₀ (87.00/day) = ×1.00/week | 8,072 | 0.418 |
| flat at 08-09→08-20 (90.36/day) | 8,176 | 0.358 |
| flat at 08-13→08-20 (92.57/day) | 8,245 | 0.321 |
| ×1.05/week sustained | 8,386 | 0.254 |
| flat at trailing-7 to 08-15 (105.14/day) | 8,634 | 0.162 |

The median corresponds to roughly **×0.96/week** — between the two live readings of the turn (weekly ×0.956,
matched 6-day blocks ×0.897) and well short of the 10-day fit's ×0.864. It still assigns **42%** probability
to a path at least as high as *flat forever*, and 25% to continued ×1.05/week growth: the bend is **fitted,
not imposed**, and the model is far from committing to a decline.

Median 7-day-equivalent path and the implied daily rate:

```
+1 (10 d)  870 new  =  87.0/day   x1.000 on the adopted I0 (x1.018 on the clean 08-15->08-21 rate)
+2  (7 d)  569 new  =  81.3/day   x0.934
+3  (7 d)  537 new  =  76.7/day   x0.944
+4  (7 d)  507 new  =  72.4/day   x0.944
```

The +1 window is essentially **flat** at the current level; the decline only builds from +2. Over the whole
31 days the reported outbreak grows **+46.2%** (5,375 → 7,858), against **+105.5%** de-spiked over the
preceding 31 days (2,473 at 2026-07-20 → 5,375 at the anchor, less the 292-case 07-22 dump). Most of that
halving is arithmetic — the same absolute increment is a smaller *proportional* rise on a larger base — but
not all of it: the absolute increment also falls, from +2,610 de-spiked to +2,483 forecast.

---

## 5. Results

`forecasts/numbers/2026-08-25_full.csv`

### DRC (anchor 2026-08-20: 5,375 cases / 2,557 deaths)

| metric | type | +1 (08-30, 10 d) | +2 (09-06) | +3 (09-13) | +4 (09-20) |
|---|---|---|---|---|---|
| cases | new | **870** [763–1002] (636–1306) | **569** [478–717] (376–1046) | **537** [430–678] (314–986) | **507** [381–680] (251–1051) |
| cases | cumulative | **6,245** [6138–6377] (6011–6681) | **6,814** [6631–7035] (6413–7464) | **7,351** [7076–7676] (6755–8269) | **7,858** [7478–8311] (7036–9137) |
| deaths | new | **472** [412–548] (341–746) | **306** [257–393] (200–605) | **290** [232–368] (169–574) | **274** [206–367] (137–581) |
| deaths | cumulative | **3,029** [2969–3105] (2898–3303) | **3,335** [3231–3465] (3108–3738) | **3,625** [3470–3814] (3288–4167) | **3,899** [3685–4156] (3439–4624) |

*(brackets = 50% interval, parentheses = 90% interval)*

Implied **cumulative** CFR on the median path: 0.4850 → 0.4894 → 0.4931 → **0.4962** (per-draw 90% interval at
+4: **0.465–0.537**). Implied **incremental** CFR: 0.543 → 0.538 → 0.540 → 0.540. Both sit inside the
data-supported band: nine direct endpoint reads averaging 0.540, weekly 0.495/0.500/0.525/0.565, and a naive
cumulative CFR of 0.4757 at the anchor rising ~0.005/week.

Interval widths, all non-decreasing with horizon:

```
cases  cumulative  50%   239 -> 404 -> 600 ->  833      90%   670 -> 1051 -> 1514 -> 2101
deaths cumulative  50%   136 -> 234 -> 344 ->  471      90%   405 ->  630 ->  879 -> 1185
```
At +4 the 90% band is +16%/−10% of the median on cases and +19%/−12% on deaths — **tighter than last week's
+18%/−12% and +21%/−14%**, which is the one deliberate sharpening this round: the feed produced 14 clean
days with no hole, the dispersion estimates fell (cases var/mean 9.94 → 8.22; deaths 4.77 → 4.68), and the
prior's +1 landed within 1% of its median.

### Uganda (anchor 2026-07-28: 20 cases / 2 deaths)

| metric | type | +1 (08-30) | +2 (09-06) | +3 (09-13) | +4 (09-20) |
|---|---|---|---|---|---|
| cases | new | **0** [0–0] (0–3) | **0** [0–0] (0–3) | **0** [0–0] (0–3) | **0** [0–0] (0–3) |
| cases | cumulative | **20** [20–20] (20–23) | **20** [20–20] (20–23) | **20** [20–20] (20–24) | **20** [20–21] (20–24) |
| deaths | new | **0** [0–0] (0–1) | **0** [0–0] (0–1) | **0** [0–0] (0–1) | **0** [0–0] (0–1) |
| deaths | cumulative | **2** [2–2] (2–3) | **2** [2–2] (2–3) | **2** [2–2] (2–3) | **2** [2–2] (2–3) |

---

## 6. R sanity check

Converting the growth reads to R with M2's gamma-GI formula and M1's 15.3 ± 9.3 d serial interval
(a = 2.707, b = 0.1769 d⁻¹):

| r (per day) | source | R |
|---|---|---|
| +0.0373 | 11-day block ratio, early July | 1.68 |
| +0.0139 | 21-day interval-censored fit | 1.23 |
| +0.0025 | 28-day interval-censored fit | 1.04 |
| **−0.005** | **adopted r0** | **0.93** |
| −0.011 | **adopted r_inf** | 0.84 |
| −0.0157 | matched 6-day blocks | 0.78 |
| −0.0208 | 10-day interval-censored fit | 0.71 |

The adopted central path corresponds to **R ≈ 0.93 falling toward ≈ 0.84** — transmission just below the
threshold, which is the ordinary reading of a controlled-but-not-contained EVD outbreak whose reported curve
has flattened. Note that with a 15.3-day generation interval, R = 0.93 is only a **7% per generation**
decline: the flattening seen in the counts is entirely compatible with R barely below 1, which is precisely
why the intervals still cover substantial upside. This is a *plausibility* check on the reported-count model,
not an independent transmission estimate.

---

## 7. Uganda — evidence and arithmetic

### 7.1 State at anchor (2026-07-28) — frozen ledger, but a live dashboard

* Cumulative confirmed **20**, deaths **2**, recoveries **18**, **current admissions 0**, **active contacts
  under follow-up 0**, 821/831 contacts completed 21-day follow-up, 604 alerts (594 verified),
  **3,525 persons tested**, 5,465 travellers screened.
* Last new confirmed case **2026-06-21** — 37 consecutive zero-case reporting days to the end of the series,
  **65 days** before `forecast_date`, **91 days** by +4.
* 42-day rule (M10): 2026-06-21 + 42 d = **2026-08-02**, now 23 days past. An end-of-outbreak declaration is
  overdue and would freeze the ledger at 20 / 2 by construction.
* Realised CFR **2/20 = 0.10**, far below pooled historical BDBV 39.4% (M6) — early detection and care.

**The one new piece of Uganda information this week is a back-revision, not a new row.**
`numerical_data_uganda_cases.csv` is byte-identical for a fourth week (66 rows, ending 2026-07-28), and
`dashboard_as_of_date` is still 2026-07-28. But `total_persons_tested` at that same as-of date was revised
**2,482 → 3,525 (+1,043)**, while cumulative cases stayed at 20, admissions at 0 and active contacts at 0.
Read carefully, that cuts **against** last week's "the dashboard has stopped being updated" conclusion: the
backend does still change between scrapes, and what it reported is **42% more testing with no additional
confirmations**. Two adjustments follow, both modest and both pulling the tail down:

* the per-window **visibility factor** — P(a real event becomes visible in this feed by the horizon) — is
  raised from 0.70 to **0.74** (evidence of a live backend, but the case series itself has not advanced, so
  the rise is small);
* the **control-erosion ladder** is lowered from 0.030/0.055/0.085/0.115 to **0.025/0.045/0.070/0.095**,
  reflecting 65 case-free days, the extra testing, and a DRC epidemic that is plateauing rather than growing.

**Median forecast: no change. 0 new cases and 0 new deaths at every horizon; cumulative stays 20 / 2.**
The entire question is the upside.

### 7.2 Importation hazard — the upper tail

Calibrated on the in-repo record, with DRC reported confirmed cases as the exposure metric:

| phase | window | DRC new confirmed | Uganda new confirmed | rate per source case |
|---|---|---|---|---|
| 1 — pre-hardening | 2026-05-14 → 06-21 | 1,040 | 20 | **0.01923** |
| 2 — hardened, PoE screening | 2026-06-21 → **08-20** | **4,327** | **0** | Jeffreys Gamma(0.5, 4327): mean **1.156e-4**, median 5.26e-5, **95th 4.44e-4** |

Phase-1's rate applied to phase-2 exposure would have predicted **83.2** importations; **0** occurred. Rule of
three (M9): 3/4,327 = **6.93e-4**, so the Jeffreys 95th (4.44e-4) is the *tighter* of the two — the tail is
not artificially inflated. Phase 2 gained 430 more zero-event source cases this week, so the posterior mean
fell from 1.283e-4 to 1.156e-4.

Model: `λ` = the Jeffreys phase-2 posterior ("controls hold") with an **absorbing control-erosion** scenario
(`λ ~ Gamma(2, mean 1.4e-3)`, ≈ 1/14 of the phase-1 rate) at the cumulative probabilities above. Exposure is
the **simulated DRC reported new cases**, correlated draw-by-draw with the DRC forecast; the +1 window
additionally contains the **1,933** DRC cases already reported 2026-07-28 → 08-20, which is why the +1 window
carries ~5× the exposure of any later window. Cluster size per event = index + NegBin secondaries, mean
**0.35** (Uganda's own 15 imported → 5 local = 0.333) with dispersion **k = 0.40** (M8, EVD k ≈ 0.37).
New-case CFR ~ Beta(2, 6) (mean 0.25, 90% ≈ 0.06–0.52), straddling Uganda's realised 0.10 and pooled
historical BDBV 0.394.

Resulting posterior probabilities of **any** new *reported* Uganda confirmed case by horizon:
**0.176 / 0.213 / 0.248 / 0.281** (last week 0.185 / 0.256 / 0.310 / 0.356); of any new death:
**0.069 / 0.086 / 0.104 / 0.122**. P(cumulative cases ≥ 22) = 0.088 / 0.109 / 0.132 / 0.156 and
P(≥ 24) = 0.030 / 0.039 / 0.050 / 0.064, which is what sets `hi90` = 23 / 23 / 24 / 24.
P(cumulative deaths ≥ 3) = 0.069 / 0.086 / 0.104 / 0.122, so the cumulative-deaths `hi90` of 3 is a
**genuine q95 at every horizon**.

*Revision from last week.* Lower at +2/+3/+4, essentially unchanged at +1. The +1 hazard is held up by the
1,933 cases of already-realised exposure in its 33-day window; the later windows fall because DRC's simulated
new cases are now ~570/week rather than ~660, the Jeffreys posterior tightened, and the erosion ladder was
lowered on the strength of the extra testing.

---

## 8. Key assumptions, and where the data are thin

1. **The turn is read, not imposed — and it is read cautiously.** Three independent reads of the last two
   weeks give ×0.956/wk (weekly totals, the conservative one), ×0.897/wk (matched clean 6-day blocks) and
   ×0.864/wk (10-day interval-censored fit). The adopted median is **×0.96/wk**, at the shallowest end of
   that range, and 42% of the predictive mass sits above a permanently flat path. This is the same
   discipline that last week's retraction demanded, applied in the opposite direction.
2. **The largest single risk is that this is the 08-11 mistake in mirror image.** Last week's forecast was
   fooled into calling a turn by a reporting hole. The defence this time: the window in question
   (2026-08-08 → 08-22) has **no hole and no dump** — 14 of 15 days report — and **deaths and recoveries move
   with cases** (×0.895 and decelerating, against cases ×0.910), which a confirmations-only reporting
   slowdown would not produce. If it is nonetheless an artifact, every DRC number here is low, and the +4
   `hi90` of 9,137 (≈121 cases/day sustained) is what covers that.
3. **The isolation stock points the other way and is not in the centre.** Suspected cases in isolation hit a
   series high of **837 on 2026-08-19** before falling to 737 on 08-20. If that reflects a confirmation
   throughput bottleneck rather than noise, confirmations would rebound. The series has bounced
   570 → 730 → 782 → 837 → 737 within a week, so it is treated as uninformative; it is a named reason the
   upper tail is not narrowed further.
4. **The anchor deliberately trails the newest data by two days.** 2026-08-21 (5,458) and 2026-08-22 (2,642)
   are repaired *scraper* rows the mirror has not confirmed, so they are used as evidence and as hard floors,
   not as the anchor. If the mirror later contradicts them, the floors — not the medians — are what move.
5. **The label repair is a repair, not an observation.** Six of the 13 scraper rows needed relabelling and
   three values were discarded outright (§1.2). It is safe here because every read used is endpoint-based and
   because bracketing mirror values pin the assignment. But it is direct evidence that the fallback path is
   error-prone, and **4 of the last 7 days come from it**.
6. **Reported confirmations are throughput-limited, and that is part of the target.** ~14,000 suspected cases
   were under investigation at the last reading (2026-08-05, now **20 days stale**). Because the target is
   *reported* confirmed counts, that backlog is modelled as an upside (batch term), not netted out. The
   largest structural risk remains that a throughput or reconciliation change moves reported counts without
   any change in true incidence. Readers wanting true incidence must combine this with
   `forecasts/underreporting/`.
7. **The 07-22 step is an artifact, not incidence.** Excess +292 cases / +199 deaths against local medians of
   77.0 / 37.0. 31 dump-free days since. If it were real transmission, every DRC growth read here is biased
   low.
8. **2026-08-09 remains treated as catch-up.** It fails the formal outlier rule (ratio 2.84 < 3) and so is
   retained in the counts, but no window that starts before it defines the current level. It is now 11 days
   behind the anchor and no longer materially affects I₀.
9. **Deaths are modelled contemporaneously with cases plus a 20% one-week-lag component** (§4.5).
   Data-driven (lag-0 correlation 0.968; resolved-case CFR 0.687 ≈ M1's 70.8%) but unusual for EVD, whose
   onset→death delay is ~9 days. On a turning curve this matters: if the true lag is longer than modelled,
   deaths will overshoot the median at +1/+2 and undershoot at +4. The N(0.532, 0.045) CFR prior and the
   [0.32, 0.72] clip are what absorb that.
10. **Damping is imposed; the decline is not engineered to a floor.** `r_inf` is centred at −0.011/d
    (×0.926/week), so the median path bends gently but never truncates and never reaches zero within the
    horizon. There is no licensed BDBV vaccine (M7), so no ring-vaccination mechanism would justify a sharp
    cut-off — and, symmetrically, none that would justify assuming the plateau breaks upward.
11. **No final-size or peak-timing claim is made.** Per M12, the deceleration parameter and carrying capacity
    of a Richards/GLM fit are not practically identifiable from a curve that has only just flattened, so no
    such model is fitted and this document says nothing about the eventual size of the outbreak.
12. **National aggregate only.** The DRC file has no geographic breakdown, so a national plateau can conceal
    one health zone burning out while another ignites. This limits interval calibration more than the median.
13. **Calibration beyond +2 is not claimed to be good.** M5 found real-time EVD forecasts well calibrated only
    one or two (at best three) weeks ahead, and M4 found the *uncontrolled-outbreak-with-reporting-noise*
    scenario poorly predicted by every team in the challenge. The +3/+4 bands are widened accordingly
    (90% width on cumulative cases 670 → 1,051 → 1,514 → 2,101) but should be read as indicative rather than
    validated.
14. **Uganda's upper tail is the thinnest part of this forecast — this is the place where the data were too
    thin for a genuinely defensible interval.** It rests on a 65-day window of zeros whose last four weeks
    come from a case series that has not advanced, so surveillance intensity after 2026-07-21 is observed
    only through a single revised testing total. The hazard is not identified from 0 events: the medians
    (20 / 2) are as well supported as any number here; the `hi90` values are structured judgement, soft in
    both directions. The erosion ladder and the 0.74 visibility factor are judgements, not estimates.
15. **Uganda's feed may simply have ended.** The 42-day clock expired 2026-08-02 and `dashboard_as_of_date`
    has not moved since 2026-07-28. After a declaration the reported figures freeze at 20 / 2 by
    construction, which reinforces the median but means the zeros carry no information about true risk.
16. **Suspected/probable cases and deaths are excluded throughout.** The DRC `suspected` columns behave as
    point-in-time daily counts rather than cumulatives, and `national_cumulative_suspected_deaths` has been
    missing since 2026-07-11. They are used only as inflow/capacity indicators, never added to the basis.

---

## 9. Self-check

Run by `scripts/numbers_forecast_selfcheck_2026-08-25.py`, which reads **only** the emitted CSV and
`data/processed/`. It does not import the generator or the diagnostics module, and it re-derives both anchors
by its own rules — "both cumulative confirmed columns populated at their stored labels", "confirmed deaths ≤
confirmed cases", "both columns non-decreasing against the newest accepted row" (which alone rejects
2026-08-06 and the mislabelled 08-12/13/14 death cells), then "newest such row that is not one of the
metadata's scraper-fallback dates". It lands on **DRC 2026-08-20 → 5,375 / 2,557** and **Uganda 2026-07-28 →
20 / 2**, and re-derives the floors 5,458 / 2,642 independently. **All checks pass:**

* header exactly `forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,median,lo50,hi50,lo90,hi90`
* **32 rows total, 16 per country**; `metric` ∈ {cases, deaths}; `type` ∈ {new, cumulative}; `horizon` ∈ {+1..+4}; exactly one row per combination
* all four `horizon_date`s are **Sundays** on/after `forecast_date`, and are the next four such Sundays (08-30, 09-06, 09-13, 09-20)
* `anchor_date` per country matches the independently re-derived anchor; `days_from_anchor = horizon_date − anchor_date` on every row
* `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` at every row; all values non-negative integers
* 50% and 90% interval widths **non-decreasing with horizon** for every country × metric × type
* `cumulative(+k) median = anchor + Σ new(+1..+k) medians` exactly for all four series; every cumulative bound ≥ anchor; every DRC cumulative `lo90` ≥ the already-reported 2026-08-21/22 figures
* implied DRC cumulative CFR in [0.45, 0.53] (0.4850 → 0.4962) and incremental CFR in [0.44, 0.60] (0.538–0.543); the CFR implied by the *corners* of the 90% boxes stays in [0.30, 0.75] (0.376–0.657)
* cumulative deaths ≤ cumulative cases on the median path
* every `new` row has `hi90 ≥ 1` and every cumulative `hi90` is strictly above its anchor, so no zero median collapses the upside
* every outbreak figure traces to `data/processed/`; every imported parameter carries a citation in §1.3

Post-processing applied, visible in the generator, stated precisely so raw and reported numbers can be told
apart:

* **Cumulative medians are forced onto the running sum of the weekly-new medians**, as the schema requires,
  and the other four quantiles are shifted by the same offset. The raw unconstrained Monte-Carlo cumulative
  medians are 6,245 / 6,838 / 7,405 / **7,941** (cases) and 3,029 / 3,352 / 3,662 / **3,957** (deaths), i.e.
  the forced values sit **0.0% / −0.35% / −0.73% / −1.05%** (cases) and 0.0% / −0.51% / −1.01% / −1.47%
  (deaths) below them. The gap is structural, not noise: with an 11% weekly dump probability,
  P(at least one dump in the 31 days) ≈ 0.40, so the median of the four-window *sum* exceeds the sum of the
  four window *medians*. Readers wanting the unconstrained cumulative predictive should add ~1–1.5% at +3/+4.
* **Upper bounds raised by the width-monotonicity rule** (the DRC +1 window is 10 days, so its raw width
  exceeds that of the 7-day windows that follow):
  * DRC cases `new` +2: `hi50` 682 → 717, `hi90` 947 → 1,046. +3 and +4 are unforced.
  * DRC deaths `new` +2: `hi50` 370 → 393, `hi90` 538 → 605. +3: `hi50` 367 → 368, `hi90` 553 → 574.
    +4 is unforced.
  * All DRC cumulative rows are unforced; their widths grow naturally.
* **Uganda**, distinguishing model output from post-processing: `new` cases `hi90` = 3 is a **genuine q95 at
  +1** (P(≥3 in the window) = 0.050) and is carried to +2/+3/+4 by the width-monotonicity rule (raw q95 = 1
  there, P(≥3) = 0.010/0.012/0.015). `new` deaths `hi90` = 1 is a **genuine q95 at +1** (P(≥1) = 0.069) and
  the anti-collapse floor at +2…+4 (raw q95 = 0; P(≥1) = 0.021/0.024/0.026). Cumulative cases `hi90` =
  23/23/24/24 and cumulative deaths `hi90` = 3 are **genuine q95 values at every horizon**, and cumulative
  cases `hi50` = 21 at +4 is a **genuine q75** (P(≥21) = 0.281 > 0.25).
