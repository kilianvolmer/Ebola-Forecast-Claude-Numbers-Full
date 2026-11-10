# 2026 Bundibugyo virus disease outbreak — DR Congo — complete forecast set

**forecast_date 2026-11-10 · information cutoff 2026-11-10T00:00Z · anchor 2026-11-07 ·
country DRC**

Five deliverables, one shared frame, one pass:
`forecasts/all/numbers/2026-11-10_full.csv` · `.../turning_points/…` · `.../spread/…` ·
`.../underreporting/…` · `.../future_underreporting/…`

---

## 0. Headline

The DRC series printed its **first clearly weaker week in six**: the anchor-aligned
Saturday week 2026-11-01 … 11-07 recorded **453 confirmed cases and 220 confirmed deaths**
against **503 / 262** the week before (−9.9% / −16.0%). This is an exact figure, not an
imputation: the weekly increment is the difference of two observed cumulative values
(10,920 − 10,467 and 5,323 − 5,103), so the one missing calendar row (2026-11-02) does not
touch it.

Three consequences run through all five files.

1. **The regime read flips sign.** The seven-estimator ĝ goes **1.0225 → 0.9838** for cases
   and **1.0316 → 0.9816** for deaths. Both now sit below the turning-point branch cut, so
   the turning-point rule switches from **branch B to branch A** — and, unlike the
   knife-edge the 2026-10-27 round warned about, the switch is **robust across both weekly
   alignments** this round (Mon–Sun gives 0.9995 and 1.0033, also below the cut).
2. **The central path does not follow ĝ down.** α = 0 is retained, and this round it is
   re-tested directly: regressing realised forward weekly growth on ln ĝ over 108 daily
   origins gives a **negative** slope (−0.47 at k=1, R² 0.04) — in this series a weak read
   has historically been followed by a rebound, not by more decline. The published median
   weekly-equivalent is therefore **465.7 cases / 233.3 deaths at +1**: +2.8% / +6.1% on
   the dipped anchor week but −1.4% / −1.2% on the blended level.
3. **Everything shifts down a little, coherently.** At the common date 2026-11-29 the
   cumulative medians move **12,632 → 12,406 cases (−1.8%)** and **6,210 → 6,072 deaths
   (−2.2%)**; the spillover exposure falls with them (ANY_NEIGHBOUR imported by +4:
   0.419 → **0.381**; Uganda 0.267 → **0.239**).

Published medians (new reported confirmed counts):

| | +1 (11-15, 8 d) | +2 (11-22) | +3 (11-29) | +4 (12-06) |
|---|---|---|---|---|
| **cases, new** | **536** | **465** | **464** | **460** |
| **cases, cumulative** | **11,456** | **11,932** | **12,406** | **12,881** |
| **deaths, new** | **268** | **234** | **234** | **231** |
| **deaths, cumulative** | **5,591** | **5,830** | **6,072** | **6,313** |

Underreporting nowcast at 2026-11-07: case reporting rate **0.620** (factor 1.61), death
reporting rate **0.745** (factor 1.34). Late reporting for the cohort week
2026-11-02 … 11-08: **90.2%** of the eventual case reports and **62.7%** of the eventual
death reports had not yet arrived by 2026-11-08.

---

## 1. Sources

### 1.1 Outbreak data — in-repo (EVERY current-outbreak count traces to these files)

| # | file | what is taken from it |
|---|---|---|
| 1 | `data/processed/DRC_numerical_data_daily.csv` | the **only** source of DRC confirmed case and death counts. Anchor row 2026-11-07: cases **10,920**, deaths **5,323**, recovered **2,940**, suspects in isolation **1,010**. Every weekly level, every growth estimator, every ratio below is computed from this file. |
| 2 | `data/processed/DRC_numerical_data_daily_metadata.json` | provenance: the 2026-11-07 row is an INSP sitrep-grid fallback from **SitRep n°177 of 2026-11-07** (`insp.cd/sitrep-n177-mve-bdbv-07-11-2026/`); the GitHub series `INRB-UMIE/BDBV2026-Data` runs to 2026-11-06 at 10,878 / 5,302 / 2,919 / 1,016. The two agree where they overlap. |
| 3 | `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda's May–July 2026 cases in this outbreak: cumulative **20**, **9** report-days carrying a new confirmed case, last new case **2026-06-21**. Drives λ_U in §8. |
| 4 | `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda dashboard, **static since 2026-07-28** (20 cumulative, 2 deaths, 15 imported / 5 local, 2,105 inbound / 1,714 outbound travellers, 5,465 screened). Used only as a corridor-volume order of magnitude and as the reason the Uganda detection picture cannot be updated. |
| 5 | `reasoning/2026-11-03_all-forecast-full.md` | the previous round (a prior, scored in §2.4, not copied). It is also the **only in-repo record of the provincial composition** (INSP SitRep n°170 of 2026-10-31 differenced against the 2026-10-24 table: Ituri +233, Nord-Kivu +228, Haut-Uélé +24, Tshopo +15, Nord-Ubangi +3 = 503), and of the carried epidemiological parameters (onset-to-death ≈ 9.3 d; generation interval 15.4 d sd 9.3; community-death share 63.7% from WHO DON622 for 2026-10-07…10-20). |
| 6 | `forecasts/all/{numbers,turning_points,spread,underreporting,future_underreporting}/2026-11-03_full.csv` | the previous round's published values, scored against what has since been observed. |

**No current-outbreak figure in this round comes from the web.** Per the run instruction,
no additional current-outbreak data was fetched; the provincial composition is therefore
**one week stale** and that staleness is priced explicitly (§3.5, §4.1).

### 1.2 Method and parameter sources from the web (accessed 2026-11-10; all published before the cutoff)

| # | source | what is used |
|---|---|---|
| 7 | CEPI, *Ebola Bundibugyo* — https://cepi.net/ebola-bundibugyo | WHO's summary band for the case-fatality rate of the two previous BDBV outbreaks, **≈30–50%** (≈30% in 2007, ≈50% in 2012). Anchors the plausibility band for the *true* CFR implied by §7. |
| 8 | CDC *Emerging Infectious Diseases* 32(10), reanalysis of the 2007 Uganda BDBV outbreak — https://wwwnc.cdc.gov/eid/article/32/10/26-1175 | after adjusting for case under-ascertainment and control measures: effective reproduction number **1.55 falling below 1** after intervention, CFR **31% declining to 25%**. Used as the external precedent that (a) BDBV outbreaks do turn, and (b) under-ascertainment materially lowers the apparent CFR — the mechanism §7 relies on. |
| 9 | Preprints.org 202606.0743v1, historical BDBV outbreak analysis — https://www.preprints.org/manuscript/202606.0743/v1 | the per-outbreak CFR point estimates (2007 Uganda 39/116 ≈ 34%, CDC tabulation 42/131 ≈ 32%; 2012 DRC 13/38 ≈ 34% confirmed, 34/62 ≈ 47% including probable/suspected). Used only as the spread of the historical band. |
| 10 | Höhle & an der Heiden (2014) right-truncation nowcasting, via the R `surveillance` package documentation — https://rdrr.io/pkg/surveillance/man/nowcast.html and https://staff.math.su.se/hoehle/blog/2016/07/19/nowCast.html | the standard formulation of a right-truncated reporting-delay nowcast: the quantity to estimate is the survival function of the delay distribution evaluated at each cohort day's age. §9 implements exactly that, with a gamma mixture in place of the generalized-Dirichlet delay PMF (no line list exists here, so the delay distribution must be assembled from mechanism rather than estimated). |
| 11 | medRxiv 2025.11.25.25340977, *Characterizing spatiotemporal patterns of case reporting backfill* (preprint, not peer reviewed) — https://www.medrxiv.org/content/10.1101/2025.11.25.25340977v1.full-text | two structural findings used qualitatively: backfill is well described by a **mixture** of a fast reporting-delay component and a slower gamma-distributed date-reassignment component, and **rural, low-density regions backfill more slowly**. Both support the three-component shape and the heavy retrospective tail in §9. |
| 12 | Gavi VaccinesWork, *Just how deadly is Ebola?* — https://www.gavi.org/vaccineswork/just-how-deadly-ebola | the caution that pooled Ebola CFR estimates are dominated by *Zaire* ebolavirus studies and may not transfer to Bundibugyo. Used as a reason to keep the BDBV band wide rather than to pick a point value. No outbreak counts are taken from it. |

### 1.3 Scripts (stdlib only, no numpy; run with `python3 -I`)

| script | what it does |
|---|---|
| `reasoning/code/all_forecast_evidence_2026-11-10.py` | evidence pass: data-quality screen, both weekly alignments, DOW profile, level estimators, **backtest of candidate blend weights over every Saturday origin**, seven growth estimators per metric, D/C AR(1), yield/isolation/resolution accounting, scoring of the 2026-11-03 round. Writes `reasoning/code/_evidence_2026-11-10.json`. |
| `reasoning/code/all_forecast_full_2026-11-10.py` | **produces all five CSVs.** Every judgment call is a named constant with a comment. Seed 20261110. |
| `reasoning/code/all_forecast_validate_2026-11-10.py` | re-reads the five published CSVs and checks every structural requirement, including re-deriving all **32** turning-point boundary probabilities from the published Numbers quantiles by linear interpolation. |
| `reasoning/code/all_forecast_trace_2026-11-10.py` | re-derives every number in §11 (coherence) from the published CSVs, plus clean one-parameter sensitivity sweeps on the spillover hazard. |

---

## 2. Shared frame (identical in every CSV that carries the field)

### 2.1 Dates

| field | value | derivation |
|---|---|---|
| `forecast_date` | **2026-11-10** | pipeline runtime contract (a Tuesday) |
| information cutoff | **2026-11-10T00:00Z** | pipeline runtime contract |
| `anchor_date` | **2026-11-07** (Saturday) | latest date ≤ cutoff on which the DRC series reports either cumulative confirmed metric |
| `horizon_date` +1…+4 | **2026-11-15 · 2026-11-22 · 2026-11-29 · 2026-12-06** | the first four Sundays strictly after `forecast_date` |
| `days_from_anchor` | **8 · 15 · 22 · 29** | 2026-11-07 → each horizon |
| `current_week_ending` | **2026-11-08** | latest Sunday ≤ `forecast_date`; cohort week **2026-11-02 … 11-08** |
| `horizon_week_ending` | = `current_week_ending` + 7k | 11-15 · 11-22 · 11-29 · 12-06, equal to `horizon_date` at the same +k ✓ |

The `+1` block is **2026-11-08 … 2026-11-15**, eight days, containing **two Sundays**.
Because the anchor is a Saturday, the trailing 7 / 14 / 28 days are exactly 1 / 2 / 4
complete Sun–Sat weeks, so every level estimator is a whole number of weeks and needs **no
day-of-week correction at all**.

Intervals throughout: median plus the central 10% … 90% intervals, `loX`/`hiX` = the
(50 − X/2)th / (50 + X/2)th percentiles, ascending everywhere.

### 2.2 Country and neighbour set

Forecast country: **DRC** only. Spillover neighbour set = DRC's nine land-border
neighbours: **Angola, Burundi, Central African Republic, Republic of the Congo, Rwanda,
South Sudan, Tanzania, Uganda, Zambia**, plus `ANY_NEIGHBOUR`. Kenya and Nigeria — which
recorded exported cases earlier in this outbreak — do **not** border DRC and are not in the
set; they enter only as calibration evidence for the export hazard (§8.1).

### 2.3 Anchors

| country | metric | anchor | source row |
|---|---|---|---|
| DRC | cases | **10,920** | `DRC_numerical_data_daily.csv`, 2026-11-07 |
| DRC | deaths | **5,323** | same row |

(Same row: recovered 2,940; suspects in isolation 1,010.) The metadata records it as an
INSP sitrep-grid fallback from SitRep n°177 of 2026-11-07; the independently downloaded
GitHub series ends one day earlier at 10,878 / 5,302 and is consistent with it. Both
cumulative series are **strictly monotone with zero violations across all 169 observed
rows**. No label repair is applied.

### 2.4 Scoring the 2026-11-03 round — and what changed as a result

The prior round's `+1` horizon was **2026-11-08** over the 8-day block 2026-11-01 … 11-08
from anchor 2026-10-31 (10,467 / 5,103). **Seven of those eight days are now observed**
(11-01 … 11-07), and because 11-01 is a Sunday and 11-07 a Saturday those seven days carry
an exposure of **exactly one week**, so scaling to the full block is just
× (published block exposure ÷ 7):

| prior `+1` | published median | observed 7 days | scaled realised block | log error | published log-sd | z | inside 90%? |
|---|---|---|---|---|---|---|---|
| cases | 580 | **453** | **521.8** | **−0.1058** | 0.190 | **−0.56** | [425, 795] ✓ |
| deaths | 299 | **220** | **254.3** | **−0.1621** | 0.252 | **−0.64** | [195, 447] ✓ |

**This is the first over-prediction in five rounds, and it matters.** The realised `+1`
cases log errors are now **+0.085, +0.142, +0.013, +0.044, −0.106** — mean **+0.036**,
RMS **0.090**, RMS(z) **0.44**. Four changes follow, and nothing else changed for its own
sake.

1. **Interval targets are WIDENED, reversing four rounds of narrowing.** RMS(z) = 0.44
   against a calibrated 1.0 still says the bands are too wide, and with n = 5 the sampling
   sd of RMS(z) is ≈ 0.32, so that is ~1.8 sd of evidence. But the newest miss is on the
   **other side** and a regime turn is in progress, which is exactly when a model's
   predictive sd should not be trimmed. Net: a uniform **+0.010** on every target —
   cases `[0.190, 0.270, 0.350, 0.430]`, deaths `[0.240, 0.325, 0.410, 0.495]`.
2. **`LEVEL_LOGSD` is raised 0.072 → 0.080.** Consecutive weekly totals of 503 and 453
   leave a genuinely wider question about where the current level is than the previous
   anchor did.
3. **The bloc mechanism is cut hard, because it is the identifiable source of the miss.**
   Last round's bloc composition implied a weekly ratio of 1.0204, blended at W_BLOC = 0.50
   to 1.0102, i.e. a predicted week of 499.09 × 1.0102 = **504.2**. The realised week was
   **453.0** — a miss of **−0.107 in log**, essentially the whole of the round's error. The
   composition has had **no in-repo update** since, so it is now one week stale as well as
   freshly wrong. The measured bloc ratios are therefore shrunk toward 1 at **0.25** rather
   than ~0.50, and `W_BLOC` is cut **0.50 → 0.35** (§3.5, §4.1).
4. **The level-blend weights move modestly toward `m7`** (§3.7), on a backtest that is
   directional and consistent even though the RMS differences are inside noise.

**Retained because it scored well, and re-tested this round:** **α = 0** — the measured ĝ
is never extrapolated. §3.6 re-runs the test on the current data and finds the slope of
realised forward growth on ln ĝ is *negative*, so extrapolating ĝ would make the forecast
worse, not better. Also retained: treating the level itself as uncertain, generous bands
beyond `+2`, the two-sided reporting-shock mixture, and deaths as
`cases × a mean-reverting reported death-to-case ratio` (§3.3).

**The deaths restructuring continues to work.** Last round forecast ρ₁ = 0.51352 for the
block; the realised 7-day reported D/C was **0.4857**, i.e. the reversion again ran
slightly *faster* than the φ = 0.35 assumption. The structure is kept unchanged.

**Scoring the other three deliverables.**
*Turning points.* The realised `+1` weekly-equivalents were **cases 453.0** against that
round's L₀ = 499.09 (c = **−0.0968**) and **deaths 220.0** against L₀ = 263.26
(c = **−0.1792**). Under that round's published branch-B rules, `peak_decline` required
c < −0.0723: **both metrics realised `peak_decline`**, which that round assigned **0.33
(cases, modal)** and **0.40 (deaths, modal)**. The modal call was correct for both metrics
— the first round in this series where that is true. That is a point in favour of the
branch machinery even though the branch has now flipped.
*Spillover.* The prior round gave ANY_NEIGHBOUR `imported_case` by 2026-11-08 = 0.153 and
Uganda 0.087. The repo records **no new confirmed BDBV case in any DRC land-border
neighbour**: Uganda's series is unchanged at 20 cumulative with its last new case on
2026-06-21. A non-event at p = 0.15 is nearly uninformative about the parameters, so
nothing is revised on it; λ_U nevertheless falls **mechanically** because 453 more DRC
cases accrued with zero events (§8.1).
*Underreporting and late reporting.* **Not directly scoreable** — no onset-dated line list,
serosurvey or capture–recapture study exists in the repo. One indirect read: the prior
round's cohort week (2026-10-26 … 11-01) was estimated from six reported days at 478.7;
its eventual Mon–Sun total is **472.0**, i.e. **−1.4%**, so the sitrep-level backfill over
one further reporting day was *negative* (a Sunday that came in below its day-of-week
expectation), not positive. That is inside the cohort noise but on the slow side of the
case-delay mixture, and it is one of the two reasons §9 slows the fast component.

---

## 3. Epidemiological read of the data

### 3.1 Data-quality screen (all from `all_forecast_evidence_2026-11-10.py`)

* **Monotonicity: clean.** Zero violations in either cumulative series across all observed
  rows.
* **Gaps.** Over the last 90 days exactly one calendar day has **no row at all**:
  **2026-11-02 (Monday)**. The 2026-11-01 → 2026-11-03 pair is therefore a two-day block
  (+136 cases, +72 deaths), allocated evenly at 68 / 36 per day. **2026-10-07 and
  2026-10-08** still carry blank cases/deaths cells. The previously blank **2026-10-30
  deaths** cell is now **filled at 5,058**, monotone against 5,026 (10-29) and 5,103
  (10-31) — the −269 register revision of SitRep n°170 has been absorbed cleanly and has
  not recurred. **No weekly total depends on any of this**: every estimator is a whole week
  and the weekly increment is a difference of two observed cumulative values.
* **Spikes: none.** No single-day increment in the last 60 days exceeds 3× its trailing-14
  median, for either metric.
* **Weekend reporting is where the week's drop is concentrated, and this is flagged.**
  Mon–Fri 10-26…10-30 totalled **354** cases; Mon–Fri 11-02…11-06 totalled **346** (−2.3%).
  The weekend pair went (Sun 96, Sat 53) = 149 → (Sun 65, Sat 42) = 107, **−28%**. So
  roughly four fifths of the week's 50-case fall sits in two days. This is a real reason
  not to read 453 as a clean new level — and it is exactly what the level blend's pull
  toward the preceding weeks, and the raised `LEVEL_LOGSD`, are for.
* **Disagreement, recorded.** The repo's own 2026-11-07 row (10,920 / 5,323, SitRep n°177)
  and the GitHub-mirrored series (10,878 / 5,302 at 2026-11-06) are consistent. No other
  current-outbreak source was consulted this round, so no disagreement can be reported
  against one; where the 2026-11-03 round recorded disagreements (Africa CDC and TASS
  carrying the un-revised 5,372 death count; ebola-tracker's attack tally;
  contact-follow-up denominators of 79.7% / 84.5% / 87%; health-zone denominators 66 vs 67
  of 178), those remain the last available readings and are used **only qualitatively**,
  and only through the prior reasoning file.

### 3.2 Weekly series

**(a) Anchor-aligned Saturday-ending weeks — the series the model uses** (non-overlapping,
whole weeks, no DOW correction, newest ends at the anchor):

| w/e (Sat) | cases | deaths | D/C | mean suspects in isolation | confirmations / isolation-day | recoveries | resolutions | death share of resolutions |
|---|---|---|---|---|---|---|---|---|
| 2026-10-03 | 477 | 213 | 0.4465 | 829.7 | 0.0821 | 159 | 372 | 0.573 |
| 2026-10-10 | 434 | 222 | 0.5115 | 953.3 | 0.0650 | 127 | 349 | 0.636 |
| 2026-10-17 | 477 | 225 | 0.4717 | 911.1 | 0.0748 | 174 | 399 | 0.564 |
| 2026-10-24 | 509 | 280 | 0.5501 | 1,036.3 | 0.0702 | 140 | 420 | 0.667 |
| 2026-10-31 | 503 | 262 | 0.5209 | 1,011.7 | 0.0710 | 154 | 416 | 0.630 |
| **2026-11-07** | **453** | **220** | **0.4857** | **1,014.8** | **0.0638** | **116** | **336** | **0.655** |

Full Sat-ending case series from the peak: 651 (w/e 08-15) · 569 · 527 · 563 · 596 · 472 ·
**395 (trough, 09-26)** · 477 · 434 · 477 · 509 · 503 · **453**.
Deaths: 365 · 317 · 269 · 264 · 300 · 224 · **202** · 213 · 222 · 225 · 280 · 262 · **220**.

**(b) Mon–Sun weeks** (comparable with every previous round; the newest complete one ends
2026-11-01): … 487 (10-04) · 463 · 486 · 508 (10-25) · **472 (11-01)**. The partial week to
11-08 holds 388 over six observed days.

**Cases: the six-week plateau has its first downward break.** The last six Sat-weeks are
477 · 434 · 477 · 509 · 503 · **453**, mean **475.5**; the anchor week is **−4.7%** on that
mean, **+14.7%** on the 09-26 trough and **−30.4%** on the 08-15 peak.
**Deaths: the late-October step has fully unwound.** 225 → 280 → 262 → **220**, and the
reported D/C is **0.4857** against a 12-week mean of **0.5010**, a 12-week ratio-of-sums of
**0.5018** and an AR(1) long run of **0.4998**.

### 3.3 The deaths ratio, now fully reverted

The AR(1) fitted to the 13 Sat-ending ln(D/C) values gives **β = 0.035, long run 0.4998,
residual log-sd 0.0691** — statistically indistinguishable from white noise around 0.500.
Three reads of the long run agree to within 0.002 (AR(1) 0.4998, 12-week mean 0.50101,
12-week ratio-of-sums 0.50176).

Corroboration from the repo: the **death share of resolutions** is 0.655 against a
four-week mean of 0.638 — slightly high, but resolutions themselves fell sharply (416 →
336) as recoveries fell 154 → 116, so the share is being driven by the denominator, not by
a widening death net. With onset-to-death ≈ 9.3 d the anchor week's 220 deaths broadly
reflect cases reported ~1.3 weeks earlier (≈ 503), giving a **lagged D/C of ≈ 0.437** —
below the long run, which is the signature of a *falling* case curve rather than of a
changed death net.

**Adopted:** `ρ_k = 0.502 + (DC_NOW − 0.502)·φ^k` with **DC_NOW = 0.49985** (the blended
level ratio, §3.7), **target 0.502 ± 0.028**, and **φ ~ N(0.35, 0.25)** clipped to [0,1].
Because DC_NOW is already within 0.002 of the target, **the deaths mechanism is effectively
a flat ratio this round**: ρ = **0.50125 / 0.50174 / 0.50191 / 0.50197**. φ barely binds;
it is kept so that the "permanently widened death net" state stays alive in the tail.

### 3.4 Confirmation yield — the one genuinely new signal, and it is ambiguous

The suspects-in-isolation census is **flat**: weekly mean 1,011.7 → **1,014.8** (and the
anchor-day value rose 980 → 1,010). Confirmations per isolation-day therefore **fell
0.0710 → 0.0638**, below the late-September trough of 0.0650. Resolutions fell 416 → 336.

Two readings, and the round does not pretend to choose between them:

* **(a) true incidence is falling.** A net of unchanged size catching fewer cases is what a
  shrinking epidemic looks like. Under (a), the dip is real and ascertainment is *improving*
  (the same detection effort now chases fewer true cases) — which is why §7 nudges the case
  reporting rate **up** by 0.5 pp.
* **(b) confirmation throughput is constrained.** Suspects are being held longer before
  confirmation, so part of the week's missing 50 cases is right-truncation that will
  backfill. Under (b) the dip is partly an artifact — which is why §9 **slows** the case
  delay mixture and why the level blend keeps 41% of its effective weight off the anchor
  week.

The forecast is built so that both readings are inside the published interval: the central
path sits **between** "repeat 453" and "revert to the six-week mean 475.5", and
`LEVEL_LOGSD` was raised to 0.080 precisely because the choice cannot be made from the data
available at this cutoff.

### 3.5 Bloc composition — carried forward, stale, and shrunk hard

The provincial decomposition available in-repo is the 2026-10-31 one (source 5): over
2026-10-25 … 10-31, **Ituri +233 (46.3%), Nord-Kivu +228 (45.3%), Haut-Uélé +24, Tshopo
+15, Nord-Ubangi +3 (together 8.4%)**, summing to the repo's national +503 to the unit.
Measured weekly bloc ratios from that window: **Ituri 0.912 · Nord-Kivu 1.170 · other
1.386**.

**No provincial update exists at this cutoff.** The composition is therefore one week old,
and the mechanism built on it missed the following week's national total by **−0.107 in
log** (§2.4). Both facts point the same way, so the shrink toward 1 is roughly doubled:

&nbsp;&nbsp;`SHRINK_MAIN = 0.25`, `SHRINK_OTHER = 0.15` →
**g_Ituri = 0.9780**, **g_NKivu = 1.0425**, **g_other = 1.0579**

(computed in the script from the measured ratios, not typed), with per-bloc innovation sds
0.080 / 0.095 / 0.150 and AR(1) memory 0.72 unchanged, and **`W_BLOC` cut 0.50 → 0.35**.
The regime-shock mixture is also made more symmetric (up 0.08 / 0.11 / 0.10 against down
0.10 / 0.09 / 0.07, from 0.06/0.13/0.11 vs 0.10/0.08/0.06): last round's upward tilt on
North Kivu rested on a one-week provincial read that the national series has since
contradicted, and with no provincial update there is no way to tell which bloc fell.

### 3.6 Why α = 0 is retained — re-tested on the current data

`bt3` (reproduced inside `all_forecast_evidence_2026-11-10.py`'s method) regresses the
**realised** forward per-week log growth on **ln ĝ** at the origin, over 108 daily origins
with whole-week aligned histories:

| k | fitted relation (cases) | R² | decline bin (ĝ<0.98) realised/wk | flat bin realised/wk | growth bin (ĝ>1.02) realised/wk |
|---|---|---|---|---|---|
| 1 | realised/wk = **+0.0128 − 0.474·ln ĝ** | 0.038 | **1.0377** | 0.9513 | 1.0168 |
| 2 | −0.0047 − 0.404·ln ĝ | 0.142 | 1.0439 | 0.9401 | 0.9743 |
| 3 | −0.0099 − 0.165·ln ĝ | 0.079 | 1.0162 | 0.9481 | 0.9859 |
| 4 | −0.0109 − 0.129·ln ĝ | 0.065 | 0.9982 | 0.9575 | 0.9895 |

The slope is **negative at every horizon**: in this series a weak growth read has been
followed by a *rebound*. Extrapolating ĝ (α > 0) would therefore have made every round
worse. **α = 0 is retained**, and the measured ĝ is used **only** as the reference regime
for the turning points (§6).

What *is* used from the phase is a different and smaller thing: the measured **bias of the
adopted level blend over post-peak Saturday origins** — how much that blend has over-read
the realised week k ahead since the 2026-08-15 peak. Computed in the forecast script:

&nbsp;&nbsp;cases **−0.0398 / −0.0554 / −0.0675 / −0.0976**; deaths −0.0542 / −0.0763 /
−0.0886 / −0.1177.

This is **halved** (`POSTPEAK_SHRINK = 0.50`) before use, because the sample is selected
with hindsight on "post-peak" — over those 12 weeks the series fell at 3.0%/week on average,
and the k=1 bias of −0.040 is close to that average by construction — and because the last
six weeks have been flat rather than declining. Adopted
**`PP_DRIFT` = −0.01991 / −0.02769 / −0.03376 / −0.04878** (cases drive the shared national
path; deaths inherit it through ρ).

### 3.7 Level estimators, adopted regime ĝ, Rt proxy

**Level.** All four blend members are whole Sun–Sat weeks (the anchor is a Saturday):

| estimator | window | cases | deaths | weight |
|---|---|---|---|---|
| `m7` | 2026-11-01…11-07 (1 week) | **453.0** | **220.0** | **0.46** |
| `prev7` | 2026-10-25…10-31 (1 week) | **503.0** | **262.0** | 0.16 |
| `m14` | 2026-10-25…11-07 ÷ 2 | **478.0** | **241.0** | 0.14 |
| `m28` | 2026-10-11…11-07 ÷ 4 | **485.5** | **246.75** | 0.24 |
| `cohort` (cross-check only) | Mon–Sat 11-02…11-07, DOW-scaled | 457.0 | 231.4 | — |
| `monsun` (cross-check only) | Mon–Sun 10-26…11-01 | 472.0 | 239.0 | — |

0.46×453.0 + 0.16×503.0 + 0.14×478.0 + 0.24×485.5 = **L0_cases = 472.30**
0.46×220.0 + 0.16×262.0 + 0.14×241.0 + 0.24×246.75 = **L0_deaths = 236.08**
**DC_NOW = 236.08 / 472.30 = 0.49985**, and `L0_deaths = L0_cases × DC_NOW` by construction.

Both cross-checks corroborate the blend: the DOW-scaled partial current week reads 457.0
and the last complete Mon–Sun week 472.0, bracketing 472.30. In **effective weights on the
four underlying weekly totals** the blend is 0.59 × 453 + 0.29 × 503 + 0.06 × 509 + 0.06 ×
477 — i.e. **59% of the weight is on the dipped anchor week** and 41% on the three weeks
before it.

**The weight change (0.40/0.20/0.15/0.25 → 0.46/0.16/0.14/0.24), and its evidence.**
Backtest over every Saturday origin, log error of the realised week k ahead (bias / RMS):

| blend | cases k=1 | k=2 | k=3 | k=4 | deaths k=1 | k=4 |
|---|---|---|---|---|---|---|
| prior 0.40/0.20/0.15/0.25 | +0.043 / 0.227 | +0.086 / 0.293 | +0.122 / 0.358 | +0.154 / 0.434 | +0.080 / 0.294 | +0.237 / 0.621 |
| **m7 only** | **+0.025** / 0.228 | **+0.068** / 0.287 | **+0.104** / 0.343 | **+0.138** / 0.415 | **+0.043** / 0.280 | **+0.199** / 0.557 |
| 0.70/0.10/0.05/0.15 | +0.034 / **0.223** | +0.076 / **0.287** | +0.113 / 0.348 | +0.146 / 0.422 | +0.061 / 0.281 | +0.217 / 0.586 |
| m28 only | +0.079 / 0.261 | +0.122 / 0.341 | +0.158 / 0.406 | +0.191 / 0.476 | +0.153 / 0.381 | +0.312 / 0.741 |

Restricted to **post-peak** origins every blend flips to a negative bias (prior blend
−0.040 / −0.056 / −0.068 / −0.098 for cases) and the ordering is the same: m7-heavier is
less biased at every k for both metrics, in both samples, while the RMS differences
(0.223 vs 0.227 at k=1) are inside Monte-Carlo noise. The move is therefore made, but kept
**small**: it shifts L0_cases by only **−0.54%** (474.87 → 472.30). The claim rests on the
**consistency of the bias ordering**, not on RMS, and that is stated plainly.

**Growth.** Seven estimators per metric, each on that metric's own non-overlapping
Sat-ending series:

| estimator | cases | deaths |
|---|---|---|
| 7-on-7 ratio | **0.9006** | **0.8397** |
| 2-week vs previous 2-week | 0.9847 | 0.9770 |
| 3-week vs previous 3-week | 1.0182 | 1.0491 |
| 4-week vs previous 4-week | 1.0223 | 1.0347 |
| post-peak average (from w/e 2026-08-15, 12 weeks) | 0.9702 | 0.9587 |
| log-linear regression, last 4 weekly levels | 0.9835 | 0.9867 |
| log-linear regression, last 6 weekly levels | 1.0072 | 1.0254 |
| **mean — adopted ĝ** | **0.98380** | **0.98160** |

* **Cases: ĝ = 0.9838/week (−1.63%).** Daily r = −0.00233. **Rt proxy** at a 15.4-day
  generation interval = 0.9838^(15.4/7) = **0.9647**. **Halving time 42.4 weeks.**
* **Deaths: ĝ = 0.9816/week (−1.86%).** Rt proxy = 0.9816^2.2 = **0.9600**; halving time
  **37.3 weeks.**
* Both reads are soft: **three of seven** case estimators and **three of seven** death
  estimators are still above 1, and dropping the two lowest gives ĝ_cases = **1.0032** and
  ĝ_deaths = **1.0146** — i.e. the declining read rests substantially on the 7-on-7 ratio
  (0.9006 / 0.8397) and the post-peak average. **These ĝ are the reference for the turning-point regimes only**; the
  Numbers central path does not extrapolate them (§3.6).
* **Alignment robustness (new, and it matters this round).** On the Mon–Sun alignment
  (complete weeks only, newest ending 2026-11-01) the same seven estimators give
  **ĝ_cases = 0.9995** and **ĝ_deaths = 1.0033**. Both alignments put both metrics **below
  the branch cut of 1.00811**, so the branch choice does not depend on the alignment —
  which is the sensitivity the 2026-10-27 and 2026-11-03 rounds flagged and could not
  always resolve.

---

## 4. Deliverable 3.1 — Numbers

`forecasts/all/numbers/2026-11-10_full.csv` — **16 rows** (2 metrics × 2 types × 4 horizons).

### 4.1 Construction (three passes, 120,000 published paths, seed 20261110)

1. **Level.** `L0_cases = 472.30` from the four whole-week estimators and weights in §3.7.
   Each path draws a shared level factor `LogNormal(0, 0.080)` (raised from 0.072, §2.4).
2. **Bloc shares.** `s_Ituri ~ N(0.463, 0.045)`, `s_other ~ N(0.084, 0.018)`, North Kivu the
   remainder, renormalised — the 2026-10-31 composition, carried forward (§3.5).
3. **Bloc growth.** Attractors 0.9780 / 1.0425 / 1.0579 (derived by shrinking the measured
   0.912 / 1.170 / 1.386 toward 1 at 0.25 / 0.25 / 0.15), AR(1) memory 0.72, per-bloc
   innovation sds 0.080 / 0.095 / 0.150.
4. **Regime shocks**, per bloc, persistent from a uniformly chosen week: up with probability
   0.08 / 0.11 / 0.10 (mean +0.28, sd 0.14), down with 0.10 / 0.09 / 0.07 (mean −0.25,
   sd 0.12) — more symmetric than last round (§3.5).
5. **Blend** toward flat persistence, geometric, `W_BLOC = 0.35`, **times the post-peak
   phase drift `exp(PP_DRIFT_k)`** of §3.6.
6. **Structural model error:** a widening random walk on the national log level, week-k step
   sd = **0.100·√k**, so the cumulative log-sd grows linearly in weeks. Symmetric in log,
   hence median-neutral.
7. **Reporting artifacts:** **15%** of blocks (was 13%) get a multiplicative shock — half a
   backlog release (×1.12–1.50), half a reporting gap (×0.68–0.92) — with 45% of the excess
   borrowed back from the next block. Raised because this week supplied two live instances
   of the mechanism: a missing publication day (2026-11-02) and a confirmation-yield dip
   against a flat isolation census.
8. **Deaths** = the path's reported cases level × the mean-reverting reported
   death-to-case ratio: per path `dc_target ~ N(0.502, 0.028)` and `φ ~ N(0.35, 0.25)`
   clipped to [0,1], with `ρ_k = dc_target + (0.49985 − dc_target)·φ^k`, times
   `LogNormal(0, 0.055)` per block, clipped to [0.25, 0.85].
9. **Observation noise:** a lognormal intensity multiplier (log-sd 0.098 cases / 0.112
   deaths), then Poisson.
10. `cumulative = anchor + cumulative sum of new` **on every path**; quantiles are read off
    the path distribution, never added.
11. **Bulk administrative death revision**, retained but reduced: probability **0.05** per
    block (was 0.07), shift **±Uniform(50, 260)**, floored at 0. The −269 of SitRep n°170
    has not recurred and the previously blank 2026-10-30 cell is now filled monotonically,
    so two further clean weeks have accrued; on a ~14-week observation window one event
    supports ≈ 0.07 and two clean weeks pull it toward 0.05. It stays **additive** (a
    register reconciliation is a fixed number of records) and **two-sided**.

**Three passes.** *Pass 1* (30,000) measures the model's natural width and sets `widen`, a
median-neutral extra lognormal log-sd: `widen_c` = **0 / 0.0917 / 0.1508 / 0.2033** and,
over and above the widening the cases carry into deaths, `widen_d` = **0 / 0.0839 / 0.1344
/ 0.1699**; 60% of the widen *variance* is a path-level draw. **At `+1` both widens are
zero** — the model's intrinsic spread (0.196 cases, 0.245 deaths) already exceeds the
targets (0.190, 0.240), so the published `+1` width is the model's own, which is the
conservative direction. *Pass 2* (50,000, widening applied) sets `align`, a pure
multiplicative shift so the published median equals the documented central mechanism path:
`align_c` = **1.0028 / 1.0023 / 0.9911 / 0.9822**, `align_d` = **1.0006 / 1.0013 / 1.0038 /
0.9997**. Both scalars are computed by the script from the pilots, not typed in.
*Pass 3* (120,000) is published.

**The documented central mechanism path, with arithmetic.**
`R_k = 0.463·0.9780^k + 0.453·1.0425^k + 0.084·1.0579^k` = **1.013930 / 1.029184 /
1.045808 / 1.063851**; blended at `W_BLOC = 0.35`, `R_k^0.35` = 1.004854 / 1.010119 /
1.015804 / 1.021898; times `exp(PP_DRIFT_k)` = 0.980287 / 0.972690 / 0.966803 / 0.952390;
times `L0_cases = 472.30`:

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| combined multiplier | 0.985045 | 0.982529 | 0.982081 | 0.973243 |
| **central weekly-equivalent cases** | **465.24** | **464.05** | **463.84** | **459.66** |
| ρ (reported D/C) | 0.50125 | 0.50174 | 0.50191 | 0.50197 |
| **central weekly-equivalent deaths** | **233.20** | **232.83** | **232.80** | **230.74** |
| DOW exposure ÷ 7 | 1.15106 / 1.14884 | 1 | 1 | 1 |
| **central NEW cases** | **535.5** | **464.1** | **463.8** | **459.7** |
| **central NEW deaths** | **267.9** | **232.8** | **232.8** | **230.7** |

### 4.2 Published medians and the arithmetic behind them

| metric | type | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|
| cases | new | **536** | **465** | **464** | **460** |
| cases | cumulative | **11,456** | **11,932** | **12,406** | **12,881** |
| deaths | new | **268** | **234** | **234** | **231** |
| deaths | cumulative | **5,591** | **5,830** | **6,072** | **6,313** |

* **Weekly-equivalent conversion.** 536 × 7/8.0574 = **465.7**; 268 × 7/8.0419 = **233.3**.
  Against `L0_cases` = 472.30 the case medians are **−1.41% / −1.55% / −1.76% / −2.60%**;
  against `L0_deaths` = 236.08 the death medians are **−1.19% / −0.88% / −0.88% / −2.15%**.
  **A flat-to-very-slightly-declining path**, ≈ −0.65%/week for cases over four weeks,
  against a measured current regime of −1.63%/week and a bloc mechanism pointing +0.4%/week.
* `+1` cumulative = 10,920 + 536 = **11,456** ✓; deaths 5,323 + 268 = **5,591** ✓.
  **The identity holds at all 19 quantiles for both metrics by construction** (cases
  lo90 10,920 + 389 = 11,309 ✓; hi90 10,920 + 741 = 11,661 ✓; deaths lo90 5,323 + 178 =
  5,501 ✓; hi90 5,323 + 399 = 5,722 ✓) — enforced in the script and re-verified by the
  validator.
* Median cumulative at `+4` = **12,881** against 10,920 + (536 + 465 + 464 + 460) = 12,845:
  the median of the sum exceeds the sum of medians by 36 cases = **1.9% of the increment**,
  as it must for a right-skewed, positively-correlated path distribution. Deaths: 6,313
  against 5,323 + 1,233 = 6,290, **+2.4%**.
* **Sanity check on the `+1` block with no model at all.** The 8 days 2026-11-08…11-15 carry
  **1.15106** cases-weeks of exposure. "Repeat the trailing week" gives
  453 × 1.15106 = **521.4**; the published median is **536**, **+2.8%** above. For deaths,
  "repeat" gives 220 × 1.14884 = **252.7** against the published **268**, **+6.1%** above.
  The gap is the level blend's mean reversion — and it is the single most consequential
  judgment in the round, so it is stated as a number rather than buried: **the forecast
  assumes about a third of this week's 50-case shortfall comes back.**
* **Cumulative robustness.** A flat 472.30/week with no drift at all gives blocks
  543.6 / 472.3 / 472.3 / 472.3 → cumulative **12,881** at `+4` — identical to the
  published median to the unit, because the mild negative drift and the right-skew of the
  path sum cancel. **The cumulative case forecast is essentially insensitive to the
  within-window shape.**
* **Reported death-to-case ratio of the published medians** (weekly-equivalent): `+1`
  0.5010, `+2` 0.5032, `+3` 0.5043, `+4` 0.5022, against the anchor week's 0.4857, the
  blended 0.49985 and the 12-week mean 0.5010 — a small reversion upward, by construction.
  The **cumulative reported CFR** moves from 0.48745 at the anchor to **0.49010** at `+4`.

### 4.3 Risks to the central path, named

* **Upward.** Three of seven growth estimators for each metric are still above 1; the
  Mon–Sun alignment reads ĝ ≈ 1.00; four fifths of the week's fall sits in two weekend days;
  the suspect-isolation census did **not** shrink with the case count (1,011.7 → 1,014.8),
  so the pipeline still holds the same volume of unresolved suspects; the phase-split
  regression says weak weeks in this series have historically rebounded (+3.8%/wk at k=1 in
  the decline bin); the North Kivu growth signal, though stale, has not been contradicted
  province-by-province because no provincial update exists.
* **Downward.** Twelve weeks past the peak with a post-peak average of 0.970/week; the
  anchor week is the lowest since 2026-09-26; deaths fell harder than cases; resolutions
  fell 416 → 336; the confirmation yield fell to 0.0638, its lowest of the series; both
  ĝ now sit below 1 on the anchor-aligned reading.
* **Ambiguous in sign.** Everything that degrades access degrades *both* transmission
  control and case ascertainment: it pushes true incidence up and reported incidence down.
  Priced as variance (bloc log-sds 0.080–0.150, the 15% two-sided reporting-shock mixture),
  never as a signed effect. The confirmation-yield dip is the cleanest current example
  (§3.4).
* **Specific to deaths.** (i) φ — whether any residual D/C excess is a permanently widened
  death net; with DC_NOW already at the long run this is now a small term; (ii) whether
  another **bulk register revision** lands inside the window — `P_DEATH_REVISION = 0.05`,
  and at 269 records the last one exceeded a whole week's deaths.

### 4.4 Interval width, and why it grows the way it does

Implied predictive log-sd of weekly-equivalent `new` (90% range ÷ 3.28971, log scale),
measured on the published ensemble, with the calibration target in brackets:

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases | **0.196** (0.190) | **0.267** (0.270) | **0.346** (0.350) | **0.428** (0.430) |
| deaths | **0.245** (0.240) | **0.329** (0.325) | **0.408** (0.410) | **0.495** (0.495) |

The targets are set from the scoring record (§2.4), **widened** by a uniform +0.010 this
round. From `+2` onward both grow **linearly in the number of weeks** (+0.080/week cases,
+0.085/week deaths), because forecast calibration degrades roughly linearly rather than as
√horizon, and because the structural uncertainty here is about *which regime the curve is
in* — a question that does not resolve by averaging. At `+1` the model's intrinsic spread
already exceeds the target for both metrics and the larger intrinsic width is published.

The `+4` 90% interval for new cases is **[228, 931]** around 460, a factor of **4.1** (last
round 4.0); for deaths **[99, 505]** around 231, a factor of **5.1** (last round 5.0). The
deaths band stays the wider of the two and visibly fat-tailed on both sides, because of the
bulk-revision mixture. **Cumulative intervals widen far less in relative terms** because the
anchor dominates: the `+4` cumulative 90% range is **12,283–13,821** for cases
(−4.6% / +7.3% around 12,881) and **5,967–6,854** for deaths (−5.5% / +8.6% around 6,313).

### 4.5 Ascertainment and intervention assumptions

**These are forecasts of *reported confirmed* counts, and ascertainment is assumed stable in
expectation over 2026-11-08 … 12-06**, with deliberately two-sided uncertainty around that.
The one place ascertainment is *not* assumed flat is the reported D/C ratio, where the model
carries a state in which the death net has permanently widened (step 8) — and §7 keeps the
death reporting rate above the case rate accordingly, which is what makes the reported
death-to-case relationship consistent with the two metrics having different ascertainment.
Reasons ascertainment could **rise**: the isolation census held its size while confirmations
fell, i.e. detection effort per true case rose; the death register has been stable for two
weeks. Reasons it could **fall**: the confirmation yield is at a series low; one publication
day was missed; the qualitative picture carried from the prior round (only ~12% of confirmed
cases found among known contacts, ECDC's "likely larger than reported", rising reports of
attacks on responders, an urban-concentrated response) has had no update and none of it has
improved. The two are priced against each other through the 15% two-sided reporting-shock
mixture; **no net trend is imposed.**

**Intervention effects assessed, not assumed.**
*Pharmaceutical — assessed as present but immaterial inside the window.* The ring-design
Phase 2/3 platform trial that dosed its first participant in Bunia in late October (in-repo
record, source 5) is, by `+4`, roughly six weeks into enrolment. There is no licensed
vaccine for Bundibugyo virus; planned enrolment is in the low thousands against ~460
confirmed cases a week nationally; and any population-level effect must pass through an
enrolment ramp, an immunity lag, the incubation period and an ~13-day onset-to-report delay
before it could touch the *reported* curve. **Median effect on all 16 published numbers:
zero.** It is one reason the lower tail is left generous rather than trimmed. (No
operational, clinical or protocol detail is used or needed for this assessment.)
*Non-pharmaceutical — yes, and mostly at the border.* The substantive measures on record are
Uganda's, South Sudan's and Rwanda's border postures; they affect §8, not §4. Inside DRC,
North Kivu's movement package was announced for one week and nothing at or before this
cutoff confirms an extension; it is priced only through the shrunk `g_NKivu = 1.0425`, not
as a step change. Movement restrictions also *reduce case-finding*, a second reason not to
treat them as an unambiguous downward force on reported counts.

---

## 5. Deliverable 3.2 — Turning points

`forecasts/all/turning_points/2026-11-10_full.csv` — **40 rows** (2 metrics × 5 events × 4
horizons).

### 5.1 Current dynamics of *new* reported counts (each metric from its own series)

* **New confirmed cases — a six-week plateau with its first downward break.**
  Anchor-aligned Sat-ending weekly levels 651 (peak, w/e 08-15) → 569 → 527 → 563 → 596 →
  472 → **395 (trough, 09-26)** → 477 → 434 → 477 → 509 → 503 → **453**. The seven
  estimators (§3.7) are 0.9006 · 0.9847 · 1.0182 · 1.0223 · 0.9702 · 0.9835 · 1.0072.
  **Adopted ĝ = 0.98380/week (−1.63%), daily r = −0.00233, Rt proxy 0.965, halving time
  42.4 weeks.** Composition (stale, 2026-10-31): Ituri ≈ 233/wk, North Kivu ≈ 228/wk,
  other ≈ 42/wk.
* **New confirmed deaths — a step that has fully unwound.** Sat-ending weekly levels 365
  (peak) → 317 → 269 → 264 → 300 → 224 → **202 (trough, 09-26)** → 213 → 222 → 225 → 280 →
  262 → **220**. Estimators: 0.8397 · 0.9770 · 1.0491 · 1.0347 · 0.9587 · 0.9867 · 1.0254.
  **Adopted ĝ = 0.98160/week (−1.86%), Rt proxy 0.960, halving time 37.3 weeks.** The
  reported D/C moved 0.5209 → 0.4857 against an AR(1) long run of 0.4998, so deaths are now
  tracking cases at essentially the historical ratio; §3.3 is the substance of the deaths
  regime read.

Both current regimes are read as **mildly declining** — the mirror image of last round,
when both read mildly growing. The regimes are assessed against that, and only against that.

### 5.2 Operationalisation

For each path and horizon k: `W_k = new_k × 7 / dowsum_k` (the weekly-equivalent level —
**not** the identity at `+1`, where the divisor is 8.0574 for cases and 8.0419 for deaths),
`c_k = ln(W_k / L₀)` the **net endpoint** change against the adopted current level, and
`m_k = k · ln ĝ` the current-regime projection. Constants, unchanged from every previous
round: `P = ln 1.075 = 0.072321` (the "net near-zero change" half-width), `b = 0.090`/week
(the margin that makes a rate "materially different"), `u = 0.040` (the fixed tolerance on
the other side of the current regime). Reference levels: **L₀_cases = 472.30** and
**L₀_deaths = 236.08** (§3.7).

**Branch A — the rule used when the current regime is flat or declining** (this round, both
metrics):

| regime | rule on `c_k` |
|---|---|
| `reacceleration` | `c_k > P` |
| `peak_decline` | not reaccel. and `c_k ≤ m_k − b·k` |
| `continued_trend` | not reaccel., not peak, and `c_k ≤ min(m_k + u, P)` |
| `plateau` | everything else |

(Branch B is its exact mirror and is not used this round.)

**Branch selection, and why it is solid this round.** The branch is chosen by whether branch
A is **non-degenerate at all four horizons** — i.e. whether its `plateau` band
`(min(m_k + u, P), P]` is non-empty for k = 1…4, which requires
`ln ĝ ≤ (P − u)/4 = 0.008080`, i.e. **ĝ ≤ 1.00811**. With **ĝ_cases = 0.98380** and
**ĝ_deaths = 0.98160**, both metrics take **branch A**. Unlike the 2026-11-03 round, the
choice is **robust to the weekly alignment**: on complete Mon–Sun weeks the two ĝ are
**0.9995 and 1.0033**, still both below the cut. The branch has nevertheless **flipped from
B to A** since last week, and §5.4 reports what that costs rather than smoothing it.

**Thresholds, expressed directly as counts on the published `new` scale** (so they can be
read straight off the Numbers CSV, including the 8-day `+1` block):

| metric | | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|
| cases | `peak_decline` if new < | **488.8** | **381.8** | **343.3** | **308.7** |
| cases | `peak_decline` / `continued_trend` → `plateau` boundary | **556.7** | **475.8** | **468.1** | **460.5** |
| cases | `plateau` / `reacceleration` boundary | **584.4** | **507.7** | **507.7** | **507.7** |
| deaths | `peak_decline` if new < | **243.3** | **190.0** | **170.5** | **152.9** |
| deaths | `continued_trend` / `plateau` boundary | **277.1** | **236.8** | **232.4** | **228.1** |
| deaths | `plateau` / `reacceleration` boundary | **291.6** | **253.8** | **253.8** | **253.8** |

### 5.3 Published probabilities, and how each follows from the Numbers distribution

Every probability is the **weight of Numbers paths falling in that regime** — the same
120,000 paths, classified one by one. No path is classified from the median.

| metric | horizon | continued_trend | any_substantial_change | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|
| cases | +1 | 0.27 | **0.73** | 0.10 | 0.31 | **0.32** |
| cases | +2 | 0.30 | 0.70 | 0.10 | 0.23 | **0.37** |
| cases | +3 | 0.32 | 0.68 | 0.09 | 0.19 | **0.40** |
| cases | +4 | 0.33 | 0.67 | 0.09 | 0.18 | **0.40** |
| deaths | +1 | 0.23 | **0.77** | 0.09 | 0.33 | **0.35** |
| deaths | +2 | 0.26 | 0.74 | 0.09 | 0.26 | **0.39** |
| deaths | +3 | 0.28 | 0.72 | 0.08 | 0.22 | **0.42** |
| deaths | +4 | 0.29 | 0.71 | 0.09 | 0.20 | **0.42** |

*(Values are path fractions rounded to 2 dp, with the largest regime absorbing the ≤0.01
rounding residual so the four sum to exactly 1 and `any_substantial_change` = plateau +
peak_decline + reacceleration exactly.)*

**Worked trace for cases at `+1`, readable straight off the Numbers CSV.** L₀ = 472.30,
exposure factor 1.15106, ĝ = 0.98380 so `m₁ = −0.016335`; branch A.
* `peak_decline` needs `c₁ ≤ m₁ − b = −0.106335`, i.e. W₁ ≤ 472.30 × 0.899124 = 424.67,
  i.e. **new₁ ≤ 488.8**. The CSV has lo40 = 486 (30th pct) and lo30 = 499 (35th), so
  F(488.8) ≈ 0.300 + 0.05 × (488.8 − 486)/(499 − 486) = **0.311** → published **0.31** ✓.
* `continued_trend`'s upper bar is `c₁ = min(m₁ + u, P) = +0.023665`, W₁ = 483.61,
  **new₁ = 556.7**. The CSV has hi10 = 549 (55th) and hi20 = 562 (60th), so F ≈ 0.580, and
  continued ≈ 0.580 − 0.311 = **0.269** → published **0.27** ✓.
* `plateau`'s upper bar is `c₁ = P = 0.072321`, W₁ = 507.72, **new₁ = 584.4**. The CSV has
  hi30 = 576 (65th) and hi40 = 591 (70th), so F ≈ 0.678, and plateau ≈ 0.678 − 0.580 =
  **0.098** → published **0.10** ✓.
* `reacceleration` = 1 − 0.678 = **0.322** → published **0.32** ✓.

**Worked trace for deaths at `+1`.** L₀ = 236.08, exposure factor 1.14884, ĝ = 0.98160 so
`m₁ = −0.018571`; branch A.
* `peak_decline` needs `c₁ ≤ −0.108571`, W₁ ≤ 211.80, **new₁ ≤ 243.3**. The CSV has
  lo40 = 238 (30th) and lo30 = 246 (35th), so F ≈ 0.333 → published **0.33** ✓.
* `continued_trend`'s upper bar is `c₁ = +0.021429`, W₁ = 241.19, **new₁ = 277.1**; the CSV
  has hi10 = 275 (55th) and hi20 = 283 (60th), so F ≈ 0.563, and continued ≈ 0.563 − 0.333
  = **0.230** → published **0.23** ✓.
* `plateau`'s upper bar is `c₁ = P`, W₁ = 253.79, **new₁ = 291.6**; the CSV has hi20 = 283
  (60th) and hi30 = 292 (65th), so F ≈ 0.648, and plateau ≈ 0.648 − 0.563 = **0.085** →
  published **0.09** ✓.
* `reacceleration` = 1 − 0.648 = **0.352** → published **0.35** ✓.

`all_forecast_validate_2026-11-10.py` re-derives **all 32** of these boundary probabilities
from the published Numbers quantiles by linear interpolation and requires each within 0.05
of the published value; **all 32 pass, largest gap 0.008**.

### 5.4 Why the shape is what it is

* **`reacceleration` is modal from `+2` onward for both metrics, and the reason is the
  branch, not a rising central path.** Under branch A `reacceleration` is a **fixed absolute
  bar** — the path ends more than 7.5% above the current level, i.e. 507.7 new cases or
  253.8 new deaths per week at every horizon — while `peak_decline` must beat a bar
  compounding at `ĝ·e^{−0.090}` ≈ −10.5%/week (cases) and −10.7%/week (deaths), falling to
  **308.7** and **152.9** per week at `+4`. The central path meanwhile sits only 1.2–2.6%
  *below* the reference. With a predictive log-sd growing to 0.43 / 0.50, roughly 40% and
  42% of the mass ends more than 7.5% above the current level, and that is `reacceleration`.
  **This is the exact mirror of last round**, where branch B made `peak_decline` the fixed
  bar and it reached 0.39 / 0.44.
* **The honest statement of the round** is therefore: *the single most likely named outcome
  for both metrics at +2…+4 is a net rise of more than 7.5% above the current level, even
  though the median path is flat to very slightly falling, because the four regimes
  partition a wide distribution asymmetrically around a declining current regime.* The
  companion statement is that `continued_trend` — the epidemic going on shrinking at about
  1.6–1.9%/week — carries 0.27–0.33 and is the single most likely *directional* reading if
  one merges plateau with it.
* **`peak_decline` falls sharply with the horizon** (cases 0.31 → 0.18, deaths 0.33 → 0.20)
  because its bar compounds at −10.5%/week faster than the distribution spreads into it.
  Probabilities are point-in-time, not cumulative, and need not be monotone; this series is
  the clearest demonstration in the file.
* **`continued_trend` rises with the horizon** (cases 0.27 → 0.33, deaths 0.23 → 0.29)
  because its band `(m_k − b·k, m_k + u]` widens at 0.090/week while the distribution
  spreads at ~0.080/week.
* **`plateau` is small and stable** (0.08–0.10). It occupies the narrow band between "within
  4% above the current regime" and "+7.5% net", which is only 5–10% wide in log while the
  predictive sd is 0.20–0.50.
* **Branch sensitivity, computed and reported rather than smoothed.** Two counterfactuals
  were run against the *identical* published Numbers quantiles
  (`all_forecast_trace_2026-11-10.py` method, re-derived by interpolation):

  | cases, `+4` | peak_decline | continued_trend | plateau | reacceleration |
  |---|---|---|---|---|
  | **published** (branch A, ĝ = 0.98380) | **0.18** | **0.33** | **0.09** | **0.40** |
  | branch A at the Mon–Sun ĝ = 0.99948 | 0.22 | 0.34 | 0.03 | **0.41** |
  | branch B forced at ĝ = 0.98380 | **0.46** | 0.31 | **0.00** | 0.23 |

  The **alignment** does not change the answer: moving to the Mon–Sun ĝ shifts about four
  points from `plateau` into `peak_decline` and leaves `reacceleration` modal at 0.41. The
  **branch** does: forcing branch B on a declining ĝ makes `peak_decline` modal at 0.46 —
  but it also makes `plateau` **exactly empty** at `+2`, `+3` and `+4`, because
  `max(m_k − u, −P)` collapses onto the `peak_decline` bar. That degeneracy is precisely
  what the branch-selection criterion exists to avoid, and it is why branch A is the
  correct reading for a declining regime, not merely the chosen one. Deaths behave the same
  way (at the Mon–Sun ĝ = 1.00327 the `+4` split is 0.25 / 0.31 / 0.02 / **0.42**, still
  branch A and still `reacceleration`-modal). The difference between branches is a
  difference about *what the current regime is*, not about the Numbers distribution, which
  is identical in all three rows above.
* **Reporting artifacts can change the regime, and they do.** The 15% two-sided
  multiplicative mixture and (for deaths) the 5% bulk-revision mixture move roughly 2–4
  points of probability into the tails at `+1`: a ±260-record register revision on a
  236-death week crosses both the −10.7% and the +7.5% bars on its own. Both mixtures are
  two-sided because the mechanism is.

---

## 6. Deliverable 3.4 — Underreporting (present-state nowcast, keyed to 2026-11-07)

`forecasts/all/underreporting/2026-11-10_full.csv` — **6 rows** (3 quantities × 2 metrics).

### 6.1 The quantity

The share of **true** cases (by symptom onset) and **true** deaths (by date of death)
occurring up to 2026-11-07 that is **never** reported as confirmed. Reports that are merely
pending are *not* underreporting — they belong to §9. There are no horizons.

### 6.2 Signals triangulated

| signal | reading (all from the repo unless stated) | direction |
|---|---|---|
| **Detection effort per true case — the one NEW quantified signal** | the suspect-isolation census held its size (weekly mean **1,011.7 → 1,014.8**; anchor-day 980 → 1,010) while confirmations fell **503 → 453**. The same net is being cast over a smaller true epidemic. | **up (both metrics)** |
| **Confirmation yield at a series low** | confirmations per isolation-day **0.0821 → 0.0650 → 0.0748 → 0.0702 → 0.0710 → 0.0638**. Read (b) of §3.4 — a throughput constraint — would push *some* of the shortfall into never-reported. | down (cases), offsetting |
| **Resolution throughput fell** | recoveries 154 → 116, resolutions 416 → 336, on a flat isolation census — consistent with a slower pipeline as well as with fewer cases. | down, offsetting |
| **Reported D/C fully reverted** | 0.5209 → **0.4857**, AR(1) long run 0.4998. Last round's hypothesis of a transiently widened death net is now resolved rather than carried: confirmed deaths track confirmed cases at the historical ratio. | **up (deaths), small** |
| **Death register stable for two weeks** | the −269 revision of SitRep n°170 has not recurred and the previously blank 2026-10-30 cell is now filled monotonically at 5,058. | up (deaths), small |
| **Observed vs expected CFR** | reported cumulative CFR 5,323/10,920 = **0.48745** against a BDBV historical band of **0.30–0.50** (sources 7, 9). | pins the *ratio* r_C/r_D, not the level |
| **External calibration of the level** | the CDC EID reanalysis of the 2007 Uganda BDBV outbreak (source 8) found that correcting for under-ascertainment moved the CFR from 31% to 25% — i.e. a materially incomplete case count even in a 131-case outbreak with a concentrated response. This outbreak is ~6 months from declaration across 8 provinces. | anchors the level band |
| **Qualitative picture, carried and NOT updated** | from the in-repo 2026-11-03 round: only ~12% of confirmed cases found among previously known contacts; ECDC's explicit "likely larger than reported"; rising share of bulletins reporting attacks on responders; urban-concentrated response; 66–67 of 178 health zones across 8 provinces; community-death share 63.7% (WHO DON622, 2026-10-07…10-20). **None of this has a newer reading at this cutoff**, so none of it moves a median — it is the reason neither median moves far. | down, offsetting |
| **Suspected cases never tested** | **could not be assessed** — `national_cumulative_suspected_cases` ends 2026-08-04 and `..._under_investigation` ends 2026-07-11. | |
| **Serosurvey / capture–recapture / burial-registry comparison** | **could not be assessed** — none exists in-repo. | |
| **Province-specific reporting rates** | **could not be assessed** — no provincial denominator of suspected cases or deaths is published, and there is no provincial update at all this round. | |
| **Care-seeking and access barriers** | **could not be assessed quantitatively** — no new access or security measurement in the repo at this cutoff. | |

### 6.3 One distribution, three monotone transforms

The case reporting rate is a logit-normal, `r_C = expit(logit(0.620) + 0.610·z)` with
z ~ N(0,1); the death reporting rate is the **comonotone** transform
`r_D = expit(logit(0.620) + 0.610·z + δ)` with `δ ~ N(0.5826, 0.285)` — the *same* z, so the
two are coupled, and δ carries the evidence that deaths are better ascertained than cases
(δ_median = logit(0.745) − logit(0.620) = 1.07211 − 0.48955 = **0.58256**; the script
computes it from the two medians rather than taking it as a free parameter). `underreporting_rate = 1 − r` and `underreporting_factor = 1/r`
are monotone **decreasing** transforms of the same draw, so medians map to medians and the
interval bounds swap sides. 400,000 draws.

| metric | quantity | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| cases | reporting_rate | 0.375 | 0.519 | **0.620** | 0.711 | 0.816 |
| cases | underreporting_rate | 0.184 | 0.289 | **0.380** | 0.481 | 0.625 |
| cases | underreporting_factor | 1.23 | 1.41 | **1.61** | 1.93 | 2.67 |
| deaths | reporting_rate | 0.492 | 0.650 | **0.745** | 0.821 | 0.898 |
| deaths | underreporting_rate | 0.102 | 0.179 | **0.255** | 0.350 | 0.508 |
| deaths | underreporting_factor | 1.11 | 1.22 | **1.34** | 1.54 | 2.03 |

Transform checks: 1 − 0.816 = 0.184 ✓; 1 − 0.375 = 0.625 ✓; 1/0.816 = 1.225 → 1.23 ✓;
1/0.375 = 2.667 → 2.67 ✓; 1/0.620 = 1.613 → 1.61 ✓; deaths 1 − 0.898 = 0.102 ✓,
1 − 0.492 = 0.508 ✓, 1/0.492 = 2.033 → 2.03 ✓, 1/0.745 = 1.342 → 1.34 ✓. The validator
re-checks all **76** transform pairs against the published 3-dp rates; all pass.

**Internal consistency on the level.** `r_C/r_D = 0.620/0.745 = 0.8322`, so the implied
**true** cumulative CFR is 0.48745 × 0.8322 = **0.4057** — comfortably inside the BDBV
historical 0.30–0.50 band (sources 7, 9) and close to the 2007 Uganda adjusted figure of
0.31→0.25 at the lower end and the 2012 DRC broad-definition 0.47 at the upper. Equivalently
the medians imply true current flows of **472.30/0.620 = 762 cases/week** and
**236.08/0.745 = 317 deaths/week**, a **flow CFR of 0.416** — down from 0.438 last round and
now comfortably inside the band rather than at its top, which is the direct consequence of
the reported D/C reverting to 0.500.

**Movement from the prior.** Cases **0.615 → 0.620**; deaths **0.740 → 0.745**. Both moves
are small and deliberately so: the only *new* evidence is the flat-net-fewer-confirmations
reading, which points up for both metrics, and it is offset by a confirmation yield at a
series low and by an unchanged, unimproved qualitative picture. No signal at this cutoff is
quantified against a denominator, which is why neither median moves by more than half a
point, and why the 90% interval for cases remains 0.375–0.816.

---

## 7. Deliverable 3.5 — Late reporting (cohort week 2026-11-02 … 2026-11-08)

`forecasts/all/future_underreporting/2026-11-10_full.csv` — **18 rows** (9 per metric).

### 7.1 The quantity and the construction

The cohort is cases **by symptom onset** and deaths **by date of death** in
**2026-11-02 … 11-08**, restricted to those that **will eventually be reported as
confirmed** (so the delay CDF integrates to 1; never-reported events live in §6).
`current_week_ending` = **2026-11-08**, one day *after* `anchor_date` = 2026-11-07, because
the anchor is a Saturday. Cohort days carry ages 6 … 0 at 2026-11-08, weighted by each
metric's own trend (**−0.233%/day** for cases from ĝ = 0.98380, **−0.265%/day** for deaths
from ĝ = 0.98160 — both now *negative*, so the older cohort days carry slightly more weight
than the newer ones), giving mean cohort ages of **3.01 days** for both metrics.

Delay distributions are three-component gamma mixtures. The three-component shape, and the
heavy slow tail, follow the structure that source 11 finds empirically for reporting
backfill (a fast reporting-delay component plus a slower date-reassignment component, with
rural low-density regions backfilling more slowly); the right-truncation arithmetic is the
standard one of source 10, evaluating each cohort day's survival function at its age.

**Cases (onset → confirmed report), mean 13.31 days:**

| weight | mean | sd | what it is |
|---|---|---|---|
| **0.57** | 7.7 d | 4.3 | live case-finding: onset → alert → sample → sitrep. Weight cut 0.58 → 0.57 and mean slowed 7.5 → 7.7 d on two in-repo timeliness signals: the confirmation yield fell to a series low against a flat isolation census, and the sitrep series has no 2026-11-02 row at all. |
| **0.32** | 12.4 d | 5.5 | detection at or after death: onset → death (~9.3 d) + ~3 d to confirm and publish. Essentially unchanged: 48.7% of confirmed cases die and 63.7% of deaths are community deaths, so ≈ 0.487 × 0.637 = **31%** of confirmed cases are plausibly first detected at or after death. |
| **0.11** | 45 d | 30 | retrospective case-finding and reconciliation. Raised 0.10 → 0.11 for the same two timeliness signals. |

**Deaths (date of death → confirmed-death report), mean 5.83 days:**

| weight | mean | sd | what it is |
|---|---|---|---|
| **0.320** | 2.0 d | 1.3 | death in care of an already-confirmed case (WHO DON622: 36.3% in treatment centres); held, because the national community-death share has no newer reading. |
| **0.635** | 5.7 d | 3.4 | community death requiring post-mortem confirmation (63.7%); slowed 5.6 → 5.7 d for the publication gap. |
| **0.045** | 35 d | 25 | retrospective reconciliation. **Cut** 0.05 → 0.045: the −269 revision has not recurred and the 2026-10-30 cell is now resolved monotonically. |

**Cross-check against the generic surveillance benchmark** (50% of reports by ~6 days, 90%
by ~13): the case mixture reaches 50% at day **9.2** and 90% at day **23.0**; deaths at
**3.8** and **10.4**. Slower than the European reference for cases — the expected direction
for a rural, access-constrained, partly post-mortem detection system, and the direction
source 11 reports for low-density regions — and marginally slower for deaths than last round
(3.7 / 10.5 → 3.8 / 10.4 at the median; the tail is lighter but the body is slower).

**Uncertainty:** a shared lognormal factor on all component scales (log-sd 0.22), a
per-component factor (log-sd 0.12), and a Dirichlet (concentration 50) on the mixture
weights. **120,000 scenarios.** On **every scenario** the identities hold exactly — the
script records a maximum absolute error of **2.2 × 10⁻¹⁶**, machine epsilon:

&nbsp;&nbsp;`unreported_this_week = Σ_k late_report_+k + still_unreported_+4` and
`still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j`,

because all three are computed from the same mixture survival function
`still_+k = Σ_a w_a Σ_j w_j (1 − F_j(age_a + 7k))`. Quantiles are then taken across
scenarios, so the identities hold only approximately for the **medians**, while at every
quantile level `still_unreported` is non-increasing in k and ≤ `unreported_this_week`
(enforced in the script and verified at all 19 levels by the validator).

### 7.2 Published medians

| metric | unreported_this_week | late +1 | late +2 | late +3 | late +4 | still +1 | still +2 | still +3 | still +4 |
|---|---|---|---|---|---|---|---|---|---|
| cases | **0.902** | 0.438 | 0.270 | 0.085 | 0.027 | 0.460 | 0.184 | 0.097 | **0.068** |
| deaths | **0.627** | 0.492 | 0.084 | 0.014 | 0.006 | 0.125 | 0.039 | 0.024 | **0.018** |

Median identity check: cases 0.438 + 0.270 + 0.085 + 0.027 + 0.068 = **0.888** against 0.902
(1.4 pp apart); deaths 0.492 + 0.084 + 0.014 + 0.006 + 0.018 = **0.614** against 0.627
(1.3 pp). Both gaps are the expected difference between medians-of-sums and sums-of-medians
and are far smaller than the quantile spreads (the `+1` case late-report 90% interval alone
is 0.274–0.559).

### 7.3 Reading, and the signals that could not be assessed

* **Right-truncation is large for cases and moderate for deaths.** 90.2% of the cases with
  onset in the cohort week have not yet been confirmed; 62.7% of its deaths. The difference
  is structural: the case cohort's clock starts at *symptom onset* and must run through
  care-seeking, alerting and confirmation, whereas the death cohort's clock starts at
  *death*, by which point 32% of events belong to already-confirmed cases in care and need
  only to be recorded.
* **Delay shape: fast catch-up with a persistent tail.** 43.8% of the case cohort's eventual
  reports arrive in the first following week and a further 27.0% in the second; **6.8%
  arrives after four weeks** (up from 6.2% last round — the retrospective component was
  raised on the two timeliness signals).
* **Metric difference, stated explicitly:** deaths backfill about **3.7× faster** than cases
  at `+1` (still_+1 0.125 vs 0.460), and the gap persists at every quantile. It widened
  slightly from last round's 3.5× because the case mixture was slowed and the death
  retrospective tail cut.
* **One indirect validation, and it runs the other way this round.** The prior round's
  cohort week (2026-10-19…10-25) eventually totalled 508 Mon–Sun; the newer cohort week
  2026-10-26…11-01 was estimated from six reported days at 478.7 and its eventual Mon–Sun
  total is **472.0**, i.e. **−1.4%** over one further reporting day rather than the ~+6%
  seen the week before. Sitrep-level backfill is therefore **not** reliably positive at the
  daily scale — which is a check on the *sitrep* delay, not the *onset* delay this
  deliverable models, but it is a reason not to make the fast component faster.
* **Could not be assessed:** (i) the *trend* in the delay distribution — no line list with
  onset dates exists in the repo, and the confirmation-yield series confounds delay with
  ascertainment, which is precisely the §3.4 ambiguity; (ii) any direct onset-to-report
  distribution for this outbreak — the components are assembled from the published
  onset-to-death parameter, the ETU/community death split and a generic surveillance
  benchmark; (iii) whether bulk register revisions like the −269 are net *additions* of
  previously-unconfirmed community deaths in some weeks, in which case the death cohort's
  backfill is lumpier than a smooth gamma mixture can represent — **still the single largest
  unresolved question in this deliverable**, though two clean weeks have reduced its weight;
  (iv) whether the missing 2026-11-02 sitrep represents a one-day publication gap (already
  absorbed, since the 11-03 row carries both days) or a processing backlog that will surface
  later; (v) province-level delay differences, since no provincial update exists at this
  cutoff.

---

## 8. Deliverable 3.3 — Spillover

`forecasts/all/spread/2026-11-10_full.csv` — **80 rows** (9 neighbours + ANY_NEIGHBOUR × 2
events × 4 horizons).

### 8.1 Hazard model

Importations into neighbour *i* follow an inhomogeneous Poisson process whose intensity is
driven by **the same DRC reported-incidence paths used in Numbers**:

&nbsp;&nbsp;&nbsp;&nbsp;`Λ_imp,i(k) = λ_U · ξ · w_i · posture_i · X_k`, where `X_k` is that
path's cumulative new confirmed DRC cases through horizon k.

* `λ_U` = confirmed-importation hazard **per reported DRC case** on the Uganda corridor, the
  reference, re-estimated mechanically from the repo. Uganda recorded new confirmed cases on
  **9 distinct report days** over the first **1,048** DRC confirmed cases (to 2026-06-21,
  Uganda's last new case) and **zero** over the following **9,872** (to the anchor 10,920).
  The early regime — no border screening, outbreak not yet characterised — is down-weighted
  (×0.03) rather than discarded. Two corridor transits that produced **no confirmed Uganda
  case** are each counted as **half an event** (the Kenya index case, who crossed the Uganda
  land border by road; the Nigeria case of 2026-10-20, who flew out of Uganda).
  `λ_U ~ Gamma(a, rate b)` with `a = 0.5 + 0.03×9 + 0.5 + 0.5 = 1.77` and
  `b = 9,872 + 0.03×1,048 = 9,903.4`, mean **1.7873 × 10⁻⁴ per reported DRC case** —
  **−4.6% on last round's 1.873 × 10⁻⁴**, entirely from 453 more DRC cases accruing with
  zero events.
  **Sensitivity on Uganda's `+4` imported probability** (`all_forecast_trace_2026-11-10.py`,
  clean one-parameter sweeps against the published `+4` exposure distribution):
  `nigeria_transit_weight` **0 → 0.177 · 0.25 → 0.207 · 0.5 → 0.236 · 0.75 → 0.265 ·
  1.0 → 0.290`; `posture_Uganda` **0.70 → 0.202 · 0.85 → 0.236 · 1.00 → 0.268** (the adopted
  pair reproduces the ensemble's published **0.239** to Monte-Carlo error).
* `ξ ~ LogNormal(−½·0.35², 0.35)`, mean-preserving — a **shared** export-intensity factor.
* `posture_i` — a forward multiplier for the border measures on record: **Uganda 0.85**,
  **South Sudan 1.05**, **Rwanda 1.05**, all others 1.00. **Unchanged**, because no new
  border information exists at this cutoff. Uganda's crossing *volume* falls while
  *detection* of whoever does cross rises, so the net effect on "≥1 officially confirmed
  case reported in Uganda" is a moderate cut, not an elimination; South Sudan's and Rwanda's
  reinforced screening raise detection without materially cutting volume, so they get a
  small net rise — a screening programme makes an importation *more* likely to become a
  *confirmed reported case*, which is what the event is.

**Dependence assumption for ANY_NEIGHBOUR, stated and justified.** Neighbours are
*conditionally independent given* (a) the shared DRC reported-incidence path drawn from the
Numbers ensemble and (b) the shared export-intensity factor ξ. Both are genuine common
drivers — one national epidemic, one national export environment — so the marginals are
**positively dependent**, and ANY is read directly off the joint simulation (the fraction of
paths on which at least one neighbour records the event), never from a product formula.
After rounding, ANY is clamped into `[max_i p_i, min(1, Σ_i p_i)]` of the published
per-neighbour values so the stated bound holds on the file exactly as written; **the clamp
was not binding at any horizon for either event** (raw ANY imported 0.138 / 0.233 / 0.314 /
0.381 against bounds [0.078, 0.151] / [0.136, 0.272] / [0.189, 0.391] / [0.239, 0.502]).

### 8.2 Corridor weights, and how the DRC trajectory near each border enters

Each `w_i` combines (1) the share of **currently active** DRC transmission in provinces
adjacent to *i*, (2) movement-corridor intensity, and (3) the neighbour's ability to detect
and officially confirm a case. The incidence shares that set them are the 2026-10-31 ones
(**Ituri 46.3% · North Kivu 45.3% · Haut-Uélé 4.8% · Tshopo 3.0% · Nord-Ubangi 0.6%**) and
**no weight is moved this round**, because no provincial update exists to move it with.

| neighbour | adjacent DRC provinces (share of *current* incidence) | corridor | `w_i` | `posture` | `q_i` | imported by +4 |
|---|---|---|---|---|---|---|
| **Uganda** | Ituri (46.3%) **and** North Kivu (45.3%) — **91.6% of the entire active epidemic**; the Kasindi–Mpondwe axis carried the Kenya case from Beni | 7 PoEs, ~4,357 mean daily passengers (repo, pre-restriction), now restricted to screened essential travellers | **1.000** | **0.85** | **0.22** | **0.239** |
| **South Sudan** | Ituri's Aru/Aba northern tip; Haut-Uélé (460 cumulative) including Dungu on the border | substantial informal and displacement movement; screening at Juba and key PoEs | **0.250** | 1.05 | 0.55 | 0.087 |
| **Rwanda** | North Kivu (Goma–Rubavu, very high volume) and South Kivu | very high volume, but the active North Kivu caseload is Beni/Butembo/Mandima, ~250–350 km north of Goma | **0.170** | 1.05 | 0.26 | 0.059 |
| **Central African Republic** | Bas-Uélé, Sud-Ubangi and Nord-Ubangi (Wapinda borders CAR) | Zongo–Bangui is a major crossing | **0.130** | 1.00 | 0.55 | 0.045 |
| **Burundi** | South Kivu — Uvira–Gatumba | busy crossing, negligible adjacent incidence | **0.060** | 1.00 | 0.45 | 0.021 |
| **Republic of the Congo** | Sud-Ubangi / Nord-Ubangi / Équateur river borders | river crossings; Kinshasa–Brazzaville | **0.060** | 1.00 | 0.47 | 0.021 |
| **Tanzania** | Lake Tanganyika ferries from South Kivu / Tanganyika | low, far from active zones | **0.035** | 1.00 | 0.34 | 0.013 |
| **Zambia** | Haut-Katanga (Kasumbalesa) — no cases | very high trade volume but ~1,500 km from the epidemic | **0.028** | 1.00 | 0.36 | 0.009 |
| **Angola** | Kongo Central / Kwango / Lualaba — no cases | far | **0.022** | 1.00 | 0.38 | 0.008 |

Each weight carries a floor of ~0.02 for long-range internal mobility (a case travelling
within DRC before crossing).

**How §4 and §5 enter each neighbour's number.** The hazard is proportional to the *same*
path's cumulative reported incidence, so the spillover block inherits the Numbers
distribution exactly: the median cumulative DRC reported cases over the four blocks are
**536 / 1,012 / 1,486 / 1,961**, which is the Numbers CSV's median cumulative minus the
anchor (11,456 − 10,920 = 536; 11,932 − 10,920 = 1,012; 12,406 − 10,920 = 1,486;
12,881 − 10,920 = 1,961) **to the unit**. **The composition still points at Uganda**: Ituri
and North Kivu together are 91.6% of the last measured incidence and they are Uganda's two
border provinces. Conversely, the `reacceleration` mass in §5 is exactly what populates the
upper tail: on paths where DRC reaccelerates, four-week exposure exceeds 3,000 and Uganda's
conditional importation probability exceeds 0.35. Because the DRC trajectory fell for every
neighbour simultaneously (one national epidemic, unchanged composition), **every neighbour's
probability moves down by roughly the same proportion this round** — there is no
redistribution, unlike last round, precisely because there is no new provincial information.

### 8.3 Local transmission

Local transmission requires an importation, then `Bernoulli(q_i)`, then a full generation:
the secondary case is confirmed at
`t_import + Gamma(mean 15.4 d, sd 9.3 d) + Gamma(mean 5 d, sd 3 d)`. This is computed
exactly, not by a first-event approximation:
`Λ_loc,i(k) = λ_U ξ w_i posture_i q_i Σ_j new_j · A_{j,k}`, with `A_{j,k}` the precomputed
daily convolution of the two gammas against block j's day-of-week profile
(A = [[0.0088, 0.1454, 0.4441, 0.7103], [0, 0.0048, 0.1246, 0.4213], [0, 0, 0.0048,
0.1246], [0, 0, 0, 0.0048]]). This makes `local_transmission ≤ imported_case` true by
construction and puts essentially zero probability inside the `+1` block for every
neighbour. **All `q_i` are unchanged**, because the measures that set them are unchanged:
`q_Uganda = 0.22` remains the lowest of any neighbour (crossings limited to screened
essential travellers, transit barred for anyone with recent DRC travel, 21-day quarantine
for returning citizens), and the same measures *raise* the chance an importation itself is
confirmed, which is carried by `posture` on the importation arm — the two effects pull in
opposite directions on the two events, and the file shows it.

### 8.4 Published ANY_NEIGHBOUR and the bounds

| event | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| imported_case | **0.138** | **0.233** | **0.314** | **0.381** |
| local_transmission | **0.000** | **0.001** | **0.004** | **0.012** |

Bound check at `+4` for `imported_case`: `max_i p_i = 0.239` (Uganda) ≤ **0.381** ≤
`Σ_i p_i = 0.239 + 0.087 + 0.059 + 0.045 + 0.021 + 0.021 + 0.013 + 0.009 + 0.008 = 0.502` ✓.
For `local_transmission` at `+4`: 0.009 ≤ **0.012** ≤ 0.013 ✓. All 20 series are
non-decreasing across `+1…+4` and `local ≤ imported` at all 40 cells — checked by the
validator on the rounded, published values.

**Movement from last round.** ANY imported at `+4` **0.419 → 0.381**; Uganda **0.267 →
0.239**; South Sudan 0.101 → 0.087; Rwanda 0.072 → 0.059; CAR 0.052 → 0.045; Burundi
0.025 → 0.021; RoC 0.024 → 0.021; Tanzania 0.014 → 0.013; Zambia 0.012 → 0.009; Angola
0.009 → 0.008. ANY local at `+4` **0.015 → 0.012**. The headline is **importation risk down
about 9% across the board**, driven by two multiplicative effects of almost equal size: a
**−4.6%** fall in λ_U (453 more DRC cases, zero events) and a **−9.4%** fall in the
four-week DRC exposure (2,165 → 1,961 median cumulative new cases). **No redistribution
between neighbours**, because the composition that would redistribute them did not update.

### 8.5 Drivers I could not assess

(i) Crossing volumes for any border other than Uganda's — the repo carries PoE data only for
the seven DRC→Uganda points, and even that figure predates the restriction, so the 0.85
posture multiplier is a judgment, not a measurement. (ii) Screening *coverage* or
alert-system *performance* in any neighbour — the Uganda dashboard has been static since
2026-07-28. (iii) The current displacement picture — the repo's IDP matrices predate this
outbreak; displacement is the driver most likely to make these numbers too low. (iv) Whether
Uganda's restriction **redirects** movement to informal routes, including routes toward
Rwanda and South Sudan. (v) Whether enforcement matches announcement in any of the three
countries. (vi) Whether the Kenya or Nigeria clusters generate onward exportation to a DRC
neighbour; not modelled as a separate pulse, which if anything makes `+1` and `+2`
conservative. (vii) **New this round and the largest gap:** whether the provincial
composition has shifted in the week since 2026-10-31. If the national fall was concentrated
in Ituri, Uganda's weight is too high relative to Rwanda's; if in North Kivu, the reverse.
There is no in-repo basis to choose, so no weight moved.

---

## 9. Cross-deliverable coherence

Every number in this section is re-derived from the **published CSVs** by
`reasoning/code/all_forecast_trace_2026-11-10.py`.

### 9.1 Numbers ↔ turning points

The regime probabilities are **not** a separate model. They are the fraction of the *same*
120,000 Numbers paths whose weekly-equivalent endpoint falls in each regime band. §5.3
re-derives all 32 of them from the published Numbers quantiles by linear interpolation;
the validator requires every one within 0.05 and the **largest gap is 0.008**. Two
consequences the reader can check directly on the files:

* The `+1` cases `peak_decline` threshold of **488.8** sits between the Numbers CSV's
  lo40 = 486 and lo30 = 499, which is why the probability is 0.31 and not, say, 0.25.
* The central path of Numbers (weekly-equivalent 465.7 at `+1`) sits at
  `c₁ = ln(465.7/472.30) = −0.0141` against `m₁ = −0.0163` — i.e. **almost exactly on the
  current-regime line**. That is why `continued_trend` is close to its maximum achievable
  value given the band width, and why neither tail regime is overwhelming at `+1`.

### 9.2 Numbers ↔ underreporting

The Numbers forecast is of **reported** counts, so ascertainment enters it only through
*changes* in reporting over the window. **Stable ascertainment in expectation is assumed**
(§4.5), with the 15% two-sided reporting-shock mixture carrying the uncertainty. The
consistency test is the reported death-to-case relationship: §6's medians say cases are
reported at 0.620 and deaths at 0.745, a ratio of **0.8322**, so the reported D/C should sit
**above** the true CFR by 1/0.8322 = 1.20×. Published reported D/C of the medians moves
0.5010 → 0.5022 across the window; dividing by 1.20 gives a true flow CFR of **0.416**,
inside the BDBV band of 0.30–0.50 at every horizon. On cumulative counts the same arithmetic
gives 0.48745 × 0.8322 = **0.4057** at the anchor and 0.49010 × 0.8322 = **0.4079** at `+4`.
**The 0.002 drift in the implied true CFR over four weeks is the D/C mean reversion, not an
ascertainment trend** — exactly as intended.

### 9.3 Late reporting ↔ underreporting

The two partition the missing reports: §6 covers reports that **never** arrive, §7 the delay
among reports that **do**. Multiplying gives the share of the cohort week's *true* events
reported by `+k` (assuming the cohort's ascertainment matches §6's):

| metric | r (ceiling) | by +1 | by +2 | by +3 | by +4 |
|---|---|---|---|---|---|
| cases | 0.620 | **0.335** | **0.506** | **0.560** | **0.578** |
| deaths | 0.745 | **0.652** | **0.716** | **0.727** | **0.732** |

Both series are increasing, both are strictly below their ceiling, and both approach it
without reaching it (cases reach 93% of the ceiling by `+4`, deaths 98%). The shape is
plausible: a third of the week's true cases confirmed within eight days, just over half
within three weeks, and a long residual that will still be arriving after the forecast
window closes. For deaths the ceiling is approached far faster, which is the same structural
fact as §7.3 — the death clock starts at death, not at onset.

### 9.4 Late reporting ↔ numbers

Late reports arriving inside the horizon blocks **are** part of the reported counts in §4.
The two are kept consistent in three places.

* **The dip is read in light of §7.** The reported weekly total fell 503 → 453 (−9.9%).
  §7 says 90.2% of the cohort week's eventual case reports had not arrived by 2026-11-08, so
  the counts inside any week are dominated by onsets from *earlier* weeks; a one-week fall
  in reported counts is therefore a mixture of a fall in true incidence two to three weeks
  earlier and a change in pipeline speed. Neither can be separated at this cutoff (§3.4),
  and §4 prices both.
* **The assumed backlog arrival is explicit.** The published `+1` weekly-equivalent of
  **465.7** is **+2.8%** on the dipped anchor week and **−1.4%** on L0. That +2.8% *is* the
  assumed partial recovery of the dip — about a third of the 50-case shortfall. §7's slowed
  case mixture (mean 12.79 → 13.31 d) is the same assumption expressed on the cohort side:
  a slower pipeline means a larger share of recent onsets is still pending, which is what
  makes the recovery available.
* **No double counting.** §7's fractions are of the *cohort*, not of reported counts, and
  §4 forecasts reported counts directly. The 15% reporting-shock mixture in §4 (half backlog
  release) is the channel through which a lumpy arrival of that backlog reaches the
  published intervals; it is not added on top of the central path, which is why it is
  median-neutral by construction.

### 9.5 Spillover ↔ the rest

Same anchor (10,920 at 2026-11-07), same hotspot read, same paths. The exposure driving
every neighbour's hazard is the Numbers median cumulative minus the anchor —
**536 / 1,012 / 1,486 / 1,961** — reproduced to the unit in §8.2. The DRC trajectory near
each border enters through `w_i`, which is built from the share of *active* transmission in
that neighbour's adjacent provinces: Uganda gets `w = 1.000` because Ituri and North Kivu
together are 91.6% of the last measured incidence and both border Uganda; Zambia and Angola
get 0.028 and 0.022 because their adjacent provinces have recorded no cases and sit
~1,500 km from the epidemic. The §5 regime mass is the upper tail of the spillover
distribution: `reacceleration` paths are the ones on which four-week exposure exceeds 3,000
and Uganda's conditional importation probability exceeds 0.35. And because §4 moved down
uniformly rather than changing shape, §8 moved down uniformly too — a **−9%** parallel shift
with no redistribution, which is the correct response to "the national epidemic got smaller
and nothing was learned about where".

---

## 10. Self-check summary

| deliverable | rows | checks |
|---|---|---|
| **Numbers** | 16 ✓ | header exact ✓; all 19 quantiles ascending in all 16 rows ✓; non-negative integers ✓; cumulative ≥ anchor and non-decreasing across horizons at every quantile ✓; `+1` cumulative = anchor + `+1` new at **all 19** quantiles for both metrics ✓ |
| **Turning points** | 40 ✓ | header exact ✓; `continued_trend + any_substantial_change = 1` at all 8 metric×horizon cells ✓; `any = plateau + peak_decline + reacceleration` ✓; probabilities in [0,1] at 2 dp ✓; all 32 boundary probabilities re-derived from the published Numbers quantiles, largest gap **0.008** ✓; non-monotone across horizons, as the spec allows ✓ |
| **Spillover** | 80 ✓ | header exact ✓; neighbour set = the 9 land-border neighbours + ANY_NEIGHBOUR ✓; non-decreasing across `+1…+4` in all 20 series ✓; `local ≤ imported` at all 40 cells ✓; `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` at all 8 event×horizon cells ✓; 3 dp ✓ |
| **Underreporting** | 6 ✓ | header exact ✓ (no horizon columns); all 76 monotone-transform pairs check ✓; `reporting_rate ∈ (0,1]` ✓; rates 3 dp, factor 2 dp ✓ |
| **Late reporting** | 18 ✓ | header exact ✓; identities hold on **every scenario** to 2.2×10⁻¹⁶ ✓; `still_unreported` non-increasing in k and ≤ `unreported_this_week` at all 19 quantile levels ✓; fractions in [0,1] at 3 dp ✓; `horizon_week_ending` = `horizon_date` at every +k ✓ |

**Shared frame.** `forecast_date = 2026-11-10`, `anchor_date = 2026-11-07`,
`days_from_anchor ∈ {8, 15, 22, 29}` and `horizon_date ∈ {2026-11-15, 11-22, 11-29, 12-06}`
are byte-identical across numbers, turning_points and spread; underreporting carries the
same `forecast_date`/`anchor_date` with no horizon; late reporting carries the same two plus
`current_week_ending = 2026-11-08` and `horizon_week_ending` equal to `horizon_date`.
Verified by `all_forecast_validate_2026-11-10.py`: **ALL CHECKS PASS.**

**Traceability.** Every current-outbreak figure in this document traces to
`data/processed/DRC_numerical_data_daily.csv`, `data/processed/uganda/*`, or the in-repo
2026-11-03 reasoning file (for the 2026-10-31 provincial composition and the carried
epidemiological parameters). Every web input is a method, a historical-outbreak parameter or
a CFR band, cited with URL in §1.2, and none supplies a current-outbreak count. Every
published CSV value is produced by `reasoning/code/all_forecast_full_2026-11-10.py` from
named parameters; no forecast value is typed into a script.

### What a reader should take away

The epidemic's reported curve turned down for the first time in six weeks, but it turned
down by one week, mostly on two weekend days, with a confirmation yield that fell while the
suspect net stayed the same size — and in this series a weak week has historically been
followed by a rebound. The forecast therefore splits the difference: it keeps about two
thirds of the fall and hands back about one third, publishing a flat-to-very-slightly-
declining reported curve of roughly **460–466 cases and 231–233 deaths per week** through
2026-12-06, reaching **12,881 cumulative confirmed cases and 6,313 confirmed deaths** at the
median. The regime machinery now reads both metrics as mildly declining, which flips the
turning-point branch and makes `reacceleration` the modal named regime from `+2` — not
because the central path rises, but because a fixed +7.5% bar collects more of a wide
distribution than a bar compounding down at −10.5%/week. Underreporting is essentially
unchanged (case reporting rate 0.620, death reporting rate 0.745) because nothing
quantified arrived to move it, and spillover falls about 9% across all nine neighbours in
parallel, because the national epidemic got smaller and nothing was learned about where.
