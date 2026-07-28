# 2026 Bundibugyo EVD outbreak (DR Congo + Uganda) — complete forecast set

**forecast_date: 2026-07-28** · single combined pass · all five deliverables generated from ONE
shared Monte-Carlo frame so that they are mutually coherent by construction.

Generator script (200,000 draws, seed 20260728):
`/tmp/claude-0/-home-user-Ebola-Forecast-Claude-Numbers-Full/30e3d7e4-1ea2-50a3-a8fa-d2d096baa5cd/scratchpad/all_forecast_full.py`
Validator: `.../scratchpad/validate.py` (all checks pass, 0 failures). Scripts kept out of the
repository because this run was scoped to `forecasts/all/` + this file only; the full method is
reproduced below in enough detail to rebuild it.

Outputs:

| deliverable | path |
|---|---|
| numbers | `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/all/numbers/2026-07-28_full.csv` |
| turning points | `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/all/turning_points/2026-07-28_full.csv` |
| spillover | `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/all/spread/2026-07-28_full.csv` |
| underreporting | `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/all/underreporting/2026-07-28_full.csv` |
| late reporting | `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/all/future_underreporting/2026-07-28_full.csv` |

---

## 1. Sources

### 1.1 Outbreak data — in-repo only (all figures below trace to these files)

| file | content used | latest row |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC national cumulative **confirmed** cases / confirmed deaths / recovered / suspected-in-isolation / suspected-under-investigation, daily (INSP-DRC sitrep series; `data/processed/outdated_INSP_reports.csv` shows the upstream source is `insp.cd` sitreps) | **2026-07-25**: 3,200 confirmed cases, 1,405 confirmed deaths, 571 recovered, 773 suspected in isolation, 12,010 under investigation |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new / cumulative **confirmed** cases | **2026-07-21**: 0 new, 20 cumulative |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda response indicators | **2026-07-21**: 20 cumulative confirmed, 2 deaths, 18 recoveries, 15 imported / 5 local, 0 active contacts under follow-up, 0 current admissions, 831 contacts listed, 821 completed 21-day follow-up, 604 alerts / 594 verified, 2,482 persons tested, 5,465 travellers screened |

No prior `reasoning/*_all-forecast-full.md` exists — this is the first run of the combined pass, so
there is no prior to update. (Two same-day files from other, single-deliverable agents exist in
`reasoning/`; they were not read or copied.)

**Basis of the forecast: reported *confirmed* cases and reported *confirmed* deaths.** Suspected
cases/deaths are used only as diagnostics.

### 1.2 Method & parameter sources from the web (nothing about current counts taken from these)

1. **Bundibugyo virulence & countermeasures** — CEPI, *Ebola Bundibugyo*, https://cepi.net/ebola-bundibugyo
   (accessed 2026-07-28): "Previous Bundibugyo outbreaks in 2007 and 2012 have had case fatality
   rates of 30 percent and 50 percent respectively"; **"There are no licensed vaccines for
   Bundibugyo virus."** → the no-pharmaceutical-decline assumption in the task brief is confirmed
   by an external source, not merely assumed.
2. **BDBV historical CFR detail** — Wamala et al., *Emerg Infect Dis*, https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3294552/ ;
   MacNeil et al., https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3532309/ (2007–08 Uganda; reported
   CFRs vary 25–40% by case definition). Lancet 2026 note that the 2026 DRC/Uganda BDBV is a *new
   variant*: https://www.thelancet.com/journals/lancet/article/PIIS0140-6736(26)01079-2/fulltext
   → intrinsic CFR is genuinely uncertain; used to widen, not to set, the CFR band.
3. **Serial interval / generation time** — systematic review, *Lancet Infect Dis* 2024,
   https://pubmed.ncbi.nlm.nih.gov/39127058/ : EVD serial interval **15.4 d (95% CI 13.2–17.5)**;
   West Africa mean generation time 15.3 ± 9.3 d (WHO ERT, NEJM 2014). Used for the Rt proxy only.
4. **Reporting-delay magnitude in a DRC EVD outbreak** — Ebola in North Kivu 2018–19,
   https://www.sciencedirect.com/science/article/pii/S1755436519300234 : **mean reporting delay
   11.6 days, SD falling 8.5 → 6.0** as the response matured. Used as the prior for the
   onset→confirmation delay in the late-reporting nowcast (shortened, see §7).
5. **Short-term EVD forecasting model choice** — RAPIDD Ebola forecasting challenge synthesis,
   https://www.sciencedirect.com/science/article/pii/S1755436517301275 : *"top performing models
   for short-term weekly incidence were reactive models with few parameters, fitted to a short and
   recent part of the outbreak"*, and a moving average of recent reproduction numbers outperformed
   mechanistic alternatives. → justifies the deliberately simple damped-exponential fitted to the
   last 2–4 weeks rather than a full compartmental model.
6. **Right-truncation / nowcasting formalism** — *Nowcast-It*, https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/
   (survival/reverse-time-hazard treatment of reporting delay, after Taylor 1985 / Lawless 1994).
   The late-reporting deliverable is the same construction in closed form: reported share by time
   *t* = ρ · E_onset[F_delay(t − onset)].
7. **Underreporting magnitude in an African EVD epidemic** — Dalziel et al., *PLOS NTD* 2018,
   https://journals.plos.org/plosntds/article?id=10.1371%2Fjournal.pntd.0006161 : Sierra Leone
   district reporting rates on 2014-10-20 of **0.68 (Western Area Urban), 0.55, 0.33, 0.27**,
   rising to **≈0.83+ in all districts by 2015-03-30**. Primary external calibration for §6.
8. **Outcome-based CFR benchmark** — WHO Ebola Response Team, *NEJM* 2014,
   https://www.nejm.org/doi/full/10.1056/NEJMoa1411100 : CFR **70.8% (95% CI 69–73)** among cases
   with a definitive outcome. Explains why an observed resolved-outcome CFR of 0.71 is *not*, on
   its own, proof of extreme case under-ascertainment.
9. **Historical analogue for scale/duration** — North Kivu/Ituri 2018–20, WHO,
   https://www.who.int/emergencies/situations/Ebola-2019-drc- and CDC,
   https://www.cdc.gov/ebola/outbreaks/index.html : 3,481 cases (3,323 confirmed), 2,299 deaths
   (naive CFR 66%) over ~22 months; exported to exactly **one** country (Uganda). Used to calibrate
   the spillover base rate and to sanity-check the CFR band.
10. **Cross-border risk structure** — Tanzania qualitative risk assessment (2022),
    https://pmc.ncbi.nlm.nih.gov/articles/PMC9620938/ : land border crossings, including unofficial
    ones, are the most likely EVD introduction pathway; overall likelihood assessed "high".
    Epistorm BDBV-2026 international dissemination assessment,
    https://epistorm.github.io/EBV2026/report_03_international.html , and
    https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(26)00320-8/fulltext (spillover
    from **Ituri Province**) — used *only* for the relative ranking of corridors (Rwanda, Tanzania,
    Kenya as principal African destinations; eastern-DRC ↔ Uganda ↔ South Sudan as the densest
    informal-movement corridor). Absolute probabilities were re-calibrated to my own anchors.

---

## 2. Shared frame (identical in every CSV that carries the field)

* `forecast_date` = **2026-07-28** (Tuesday, from run context).
* **Affected countries = DRC and Uganda.** DRC has intense active transmission. Uganda's chain is
  *contained but not closed*: last new confirmed case 2026-06-21, 30 consecutive zero days to
  2026-07-21, 0 active contacts, 0 admissions, all 20 cases resolved — but only ~37 days since the
  last case at forecast_date, short of the WHO 42-day rule. It therefore still counts. No
  medevac-only country qualifies.
* `anchor_date` = **2026-07-25** (latest reliable DRC sitrep row in repo).
  * DRC anchor: **3,200 confirmed cases / 1,405 confirmed deaths**.
  * Uganda anchor: **20 confirmed cases / 2 deaths**, last reported 2026-07-21 and carried forward
    4 days. Justified: 30 consecutive zero-case days, 0 active contacts, 0 admissions. Carrying
    forward keeps a single `anchor_date` across all five CSVs as required.
* **Week-ending is Sunday — verified.** 2026-08-02 / 08-09 / 08-16 / 08-23 are all Sundays, as is
  2026-07-26. DRC reports daily; I aggregate to Sunday week-endings (the WHO/AFRO convention).
* Horizons: `+1` 2026-08-02 (`days_from_anchor` 8), `+2` 2026-08-09 (15), `+3` 2026-08-16 (22),
  `+4` 2026-08-23 (29). `+0` = anchor_date, so cumulative = anchor + running sum of weekly-new.
  **Note the `+1` step spans 8 days** (2026-07-26 → 08-02) because the anchor falls mid-week; `+2..+4`
  span 7 days each. This is why DRC new cases at `+2` (763) sit fractionally below `+1` (768)
  despite a rising daily rate — it is a window-length artifact, not a projected dip.
* `current_week_ending` (late reporting) = **2026-07-26** — the most recent reporting week, which
  ended two days before forecast_date and is observed only through 2026-07-25 (6 of 7 days).
* Neighbour set (DRC ∪ Uganda land borders, minus the affected set): **Republic of the Congo,
  Central African Republic, South Sudan, Rwanda, Burundi, Tanzania, Zambia, Angola, Kenya** (9).
* Intervals: 50% = 25th/75th, 90% = 5th/95th, ascending everywhere.

---

## 3. Epidemiological read of the data

### 3.1 The 2026-07-22 batch must be removed before any trend is estimated

Daily new confirmed, 2026-07-20 → 07-25: **50, 63, 369, 68, 102, 125**; deaths **32, 34, 236, 40,
45, 51**. The 07-22 value is 5–7× its neighbours on both metrics simultaneously, and its implied
batch CFR is 236/369 = 0.64 — the signature of a retrospective reclassification of community
deaths, not a transmission event. Taking the neighbour-day baseline (75 cases / 35 deaths) as the
counterfactual, the batch carried an excess of **+294 confirmed cases and +201 confirmed deaths**
(9.2% and 14.3% of the anchor cumulative totals; 11.6% and 19.5% of the pre-batch totals of 2,536 and 1,033) delivered in a single sitrep. All growth
estimation below uses the de-spiked series; the batch itself is retained as evidence for §6 and §7
and as the empirical basis for the "future backlog dump" term in the numbers simulation.

### 3.2 Weekly de-spiked series (week-ending Sunday, 7-day-equivalent)

| week ending | obs days | new confirmed cases | new confirmed deaths | wk/wk case ratio | deaths ÷ same-week cases |
|---|---|---|---|---|---|
| 2026-06-21 | 7 | 240 | 75 | 0.93 | 0.313 |
| 2026-06-28 | 7 | 256 | 113 | 1.07 | 0.441 |
| 2026-07-05 | 7 | 320 | 141 | 1.25 | 0.441 |
| 2026-07-12 | 7 | 339 | 198 | 1.06 | 0.584 |
| 2026-07-19 | 7 | 460 | 248 | 1.36 | 0.539 |
| 2026-07-26 | 6 | 483 → **563.5** (7-d eq.) | 237 → **276.5** | 1.22 | 0.491 |

* 4-week geometric weekly growth = (563.5/256)^¼ = **1.218** (doubling time 24.6 d)
* 6-week geometric weekly growth = (563.5/240)^⅙ = **1.139**
* Log-linear fit to the last 14 days of the de-spiked 7-day mean: r = **0.0455 /day** → weekly
  1.375, doubling 15.2 d (i.e. recent *acceleration*)
* Current daily level at the anchor: fitted 79.4 /day, trailing 7-day de-spiked mean 80.3 /day,
  last-3-day mean 98.3 /day → **λ₀ = 86 /day adopted** (the last-3-day figure is discounted because
  part of it is plausibly continued clearance of the 07-22 backlog — see the late-reporting link in §8).
* **Rt proxy** via the Wallinga–Lipsitch gamma relation Rt = (1 + rθ)^k with the reviewed EVD
  generation time (mean 15.4 d, SD 9.3 d → k = 2.742, θ = 5.616 d):
  r = ln(1.16)/7 = 0.0212 → **Rt ≈ 1.36**; r = ln(1.218)/7 = 0.0281 → **Rt ≈ 1.50**.
  There is no sign of a turn: **Rt is comfortably above 1 on every window examined**, and with no
  licensed BDBV vaccine (CEPI) there is no pharmaceutical mechanism that could bend the curve
  inside a 4-week window.
* **Scale context.** 3,200 confirmed in ~10 weeks already approaches the *entire* North Kivu
  2018–20 total (3,323 confirmed over 22 months). This is a far faster epidemic than the closest
  DRC analogue, which is the main reason the central path is aggressive.

### 3.3 CFR diagnostics (all from the repo)

| estimator | value |
|---|---|
| naive cumulative, 1405/3200 | **0.439** |
| lag-adjusted, deaths(t)/cases(t−5 d) = 1405/2473 | 0.568 |
| lag-adjusted, deaths(t)/cases(t−7 d) = 1405/2344 | 0.599 |
| resolved outcome, D/(D+R) = 1405/1976 | 0.711 |
| weekly deaths ÷ same-week cases, mean of last 4 weeks | **0.514** |

Naive cumulative CFR has climbed monotonically 0.18 → 0.44 over eight weeks. The resolved-outcome
value of 0.711 is almost exactly the WHO Ebola Response Team's 70.8% for West Africa, so it is *not*
by itself evidence of catastrophic case under-ascertainment; but it does sit far above the
historical BDBV range of 30–50% (CEPI), which is the main quantitative lever in §6.

### 3.4 Uganda

20 confirmed, 2 deaths, 18 recoveries — **every case resolved**. 15 of 20 were importations and 5
locally acquired, i.e. the DRC→Uganda corridor delivered many independent introductions early, then
stopped: five consecutive zero weeks while DRC incidence more than doubled. Contact tracing is
essentially complete (821 of 831 listed contacts finished 21-day follow-up; 0 active), alert
verification is 594/604, and 5,465 travellers were screened. Read: importation pressure is now
strongly suppressed by border/screening measures, but not to zero, and DRC's rising incidence pushes
the residual hazard back up.

---

## 4. Deliverable 3.1 — Numbers

**Model.** Damped-exponential reactive model (per RAPIDD lesson 5), fitted to the last 2–4 weeks:

```
gk   = 1 + (g1 − 1)·d^(k−1),  g1 ~ LN(log 1.16, 0.125),  d ~ U(0.55, 1.05)
turn: with prob 0.20 a control-driven turn starts in a uniformly chosen week k*,
      after which gk = min(gk, U(0.72, 0.96))
λ(t) = λ0·exp(r·t),   λ0 ~ LN(log 86, 0.130),  r = ln(gk)/7
expected new_k = ∫ λ  over the step (8, 7, 7, 7 days)
observation:  NegBin(size 22) around expected·A_k, A_k = ascertainment random walk (see §8)
backlog:      + 1{U<0.20}·Gamma(2, 115)  cases  (mean ≈ 230) — calibrated on the 07-22 batch
deaths_k:     φ_k·(0.65·cases_k + 0.35·cases_{k−1}),  φ_k ~ N(0.520 − 0.010k, 0.055) clipped [0.25,0.80]
              + an analogous death-batch term; NegBin(26) observation noise
```

φ is estimated from the data (0.514 mean over the last four weeks) with a mild downward drift to
reflect improving case ascertainment (testing volume rose from 8,382 to 12,010 investigations
between 07-13 and 07-25). No turning point was imposed — §5 shows the evidence does not support one
inside the window; the 20% "turn" branch is *uncertainty*, not a central assumption.

**Central path (medians, DRC):** new cases 768 / 763 / 827 / 869; new deaths 390 / 390 / 420 / 436;
cumulative cases 3,968 → 4,731 → 5,558 → **6,427**; cumulative deaths 1,795 → 2,185 → 2,605 → **3,041**.
Arithmetic check: 3200+768=3968, +763=4731, +827=5558, +869=6427 ✓; 1405+390=1795, +390=2185,
+420=2605, +436=3041 ✓. Implied cumulative CFR drifts 0.439 → 0.452 → 0.462 → 0.469 → **0.473** —
above the historical BDBV band, below both the North Kivu naive 0.66 and the observed resolved-outcome
0.711, i.e. in band and consistent with §3.3.

**Bands** are taken on the *cumulative increment* (so cumulative ≥ anchor everywhere) and re-centred
so the median cumulative equals anchor + Σ median weekly-new exactly. 90% width on new cases widens
790 → 982 → 1,316 → 1,715 with horizon.

**Uganda.** Weekly importation hazard `−ln(1−0.100)·(I_DRC,k / I_DRC,anchor)^0.55`, i.e. a 10%
baseline weekly probability of ≥1 new confirmed case, scaled by the *simulated* DRC incidence so the
two countries' forecasts move together. Post-seeding onward transmission is heavily damped
(offspring rate 0.33, chain persistence 0.18) by Uganda's demonstrated containment. Medians are 0
new cases and 0 new deaths at every horizon (cumulative stays at 20 / 2), but upper bounds are not
collapsed to zero: hi90 new cases 1/2/2/2, hi90 cumulative cases 21/23/24/25, hi90 cumulative deaths
3/3/4/5. 4-week P(≥1 new confirmed case in Uganda) ≈ 0.40.

---

## 5. Deliverable 3.2 — Turning points

**Crucial design choice: regimes are classified on the *latent* transmission path, not on the noisy
simulated report counts.** Classifying on observed weekly counts made a single noisy week (or a
backlog batch) look like a peak-and-decline and produced an absurd P(peak_decline at +1) ≈ 0.26.
Using the latent path is exactly the "separate reporting artifacts from real turns" requirement.

Let `a_k` = realised geometric **weekly** growth of latent incidence from the anchor to horizon k
(`a_k = (Λ_k/Λ_0)^(7/days_from_anchor)`, so the 8-day first step is handled correctly). Current
regime ĝ ≈ 1.16 /week. Endpoint classification, mutually exclusive:

| regime | rule |
|---|---|
| `reacceleration` | `a_k ≥ 1.30` (net upward beyond the current trend) |
| `continued_trend` | `1.06 ≤ a_k < 1.30` (the current growth regime persists) |
| `peak_decline` | `a_k < 0.93` **and** incidence falling at the endpoint (net peak then sustained decline) |
| `plateau` | everything else — net near-zero change, including up-then-flat and up-then-down |

Empirical support for the band edges: of the eight completed de-spiked weeks, two had wk/wk ratios
below 1.06 and one exceeded 1.30, so ~23% / ~18% tail masses are historically calibrated rather than
invented.

**DRC cases:** continued_trend 0.55 / 0.56 / 0.55 / 0.53; reacceleration 0.17 / 0.12 / 0.09 / 0.06;
plateau 0.20 / 0.23 / 0.26 / 0.30; peak_decline 0.08 / 0.09 / 0.10 / 0.11;
any_substantial_change 0.45 / 0.44 / 0.45 / 0.47. Growth remains the modal outcome at every horizon
(continued + reacceleration = 0.72 → 0.59), peak_decline stays small and rises only slowly with time —
exactly what a rising median in §4 requires. The profile is deliberately **not monotone** (0.45,
0.44, 0.45, 0.47): at +1 the spread of the one-week growth ratio dominates, at +4 the damping term
dominates.

**DRC deaths:** any_substantial_change 0.38 / 0.42 / 0.42 / 0.45 — **below the case value at every
horizon**, as required, and mechanically so: the death path is a lagged 0.65/0.35 blend of the case
path, which mutes near-term change (hence higher plateau, lower reacceleration).

**Uganda** (baseline regime = zero transmission): `continued_trend` = no new confirmed case at all
through +k; `reacceleration` = ≥2 cases in the endpoint week; `peak_decline` = a resurgence that
peaked (max ≥3) and has more than halved by the endpoint; `plateau` = a contained blip (up-then-down
→ plateau, per the brief). Cases: continued_trend 0.88 / 0.78 / 0.69 / 0.60. Deaths:
0.93 / 0.86 / 0.78 / 0.72 — again ≤ cases at each horizon. All 40 rows per country sum correctly
(continued_trend + any_substantial_change = 1.00; plateau + peak_decline + reacceleration =
any_substantial_change) and every value is interior (min 0.01, max 0.93).

---

## 6. Deliverable 3.4 — Underreporting (present-state nowcast, keyed to 2026-07-25)

**Interpretation note.** The brief's constraint "Uganda ≤ DRC" is applied to **underreporting**
(Uganda's underreporting_rate ≤ DRC's, equivalently Uganda's reporting_rate ≥ DRC's). The opposite
literal reading — Uganda's *reporting rate* below DRC's — would contradict every indicator in the
repo (Uganda: 98.8% of listed contacts completed 21-day follow-up, 98.3% of alerts verified, all 20
cases with a resolved outcome; DRC: 3.75 investigations per confirmed case and a 294-case
retrospective batch on 07-22). Flagged here so the choice is auditable.

**Triangulation for DRC cases.** With reported deaths ÷ reported cases ≈ 0.57 on a 5–7-day lag, and
writing that ratio as (ρ_deaths · CFR_true)/ρ_cases:

| assumed CFR_true | assumed ρ_deaths | implied ρ_cases |
|---|---|---|
| 0.45 | 0.70 | 0.553 |
| 0.50 | 0.70 | 0.614 |
| 0.55 | 0.75 | 0.724 |

CFR_true is bounded below by the BDBV historical 0.30–0.50 (CEPI) and above by the West Africa
outcome-based 0.708 (WHO ERT); the "new variant" finding (Lancet 2026) widens rather than shifts it.
Supporting signals: (a) the 07-22 batch = 11.6% of the pre-batch cumulative case count arriving
retrospectively in one sitrep; (b) 12,010 suspects under investigation for 3,200 confirmed = **3.75 per case**
versus Uganda's 831 contacts listed for 20 cases = **41.6 per case** (different indicators, so a
soft comparison, but an order-of-magnitude gap in surveillance intensity); (c) 1,224 of 3,200
confirmed cases still have no recorded outcome. External calibration: PLOS NTD 2018 found Sierra
Leone district reporting rates of 0.27–0.68 mid-epidemic, rising to ≥0.83 late.

**Adopted (Beta distributions, comonotone across country×metric so the transforms stay coherent):**

| country | metric | reporting_rate median [50%] (90%) | underreporting_rate | factor |
|---|---|---|---|---|
| DRC | cases | 0.624 [0.538–0.705] (0.412–0.807) | 0.376 | 1.60 (1.24–2.43) |
| DRC | deaths | 0.705 [0.621–0.781] (0.491–0.870) | 0.295 | 1.42 (1.15–2.04) |
| Uganda | cases | 0.859 [0.790–0.912] (0.670–0.963) | 0.141 | 1.16 (1.04–1.49) |
| Uganda | deaths | 0.906 [0.848–0.948] (0.737–0.985) | 0.094 | 1.10 (1.02–1.36) |

Deaths are placed above cases in both countries: EVD deaths are found by post-mortem swabbing and
safe-burial teams even when the illness was never seen by the system — and the 07-22 batch, which
was death-heavy (batch CFR 0.64), is direct evidence that this stream does eventually land.
No reporting_rate reaches 1.0 (max hi90 = 0.983, Uganda deaths). Transforms verified numerically:
underreporting_rate quantiles = 1 − reversed reporting_rate quantiles; factor = 1/reversed.

---

## 7. Deliverable 3.5 — Late reporting (w/e 2026-07-26 cohort)

**Cohort definition (stated because it drives the magnitudes):** the true cases (resp. deaths)
*occurring* — illness onset / date of death — in 2026-07-20…2026-07-26. `unreported_this_week` is
the share of that cohort not yet in the reported confirmed count **as of the anchor, 2026-07-25** —
i.e. before the week has even finished. High values are structural, not alarmist.

**Construction** (closed-form version of the *Nowcast-It* right-truncation formalism):

```
reported share by time t  =  ρ · (1/7) Σ_{onset o in the week} F_Gamma(t − o ; μ, CV·μ)
unreported_this_week      =  1 − R(anchor)
late_report_+k            =  R(h_k) − R(h_{k−1})
still_unreported_+k       =  1 − R(h_k)
```

ρ is drawn from the **same** §6 posterior (this is what ties the two deliverables together). Delay
priors: DRC cases μ ~ N(9, 2.5) d, CV 0.72 — shortened from the North Kivu 11.6 d mean because this
response runs a daily national sitrep with 773 suspects already in isolation awaiting confirmation;
DRC deaths μ ~ N(6, 2.0), CV 0.85 (in-facility deaths report within a day or two, community deaths
need a post-mortem swab — hence the fatter tail); Uganda cases μ ~ N(7, 2.5) CV 0.65, deaths
μ ~ N(5, 2.0) CV 0.80. Uganda's figures are conditional on ≥1 true case occurring in the week (its
point forecast for the week is zero).

Headline medians:

| country / metric | unreported now | late +1 | +2 | +3 | +4 | still unreported +4 |
|---|---|---|---|---|---|---|
| DRC cases | 0.931 | 0.322 | 0.148 | 0.054 | 0.019 | **0.387** |
| DRC deaths | 0.840 | 0.402 | 0.103 | 0.029 | 0.009 | **0.297** |
| Uganda cases | 0.884 | 0.525 | 0.162 | 0.041 | 0.011 | **0.145** |
| Uganda deaths | 0.769 | 0.543 | 0.101 | 0.023 | 0.006 | **0.097** |

The identities hold **exactly per draw** (they are algebraically the same random variable:
Σ late + still₊₄ = (R₄ − R₀) + (1 − R₄) = 1 − R₀). Because the median of a sum is not the sum of
medians, the published `late_report_fraction` medians are re-set from the (u, still₊ₖ) ladder —
`late₊ₖ = still₊(k−1) − still₊k`, with `still₊0 ≡ u` — and their 50/90% limits rescaled by the same
factor, so the printed medians also satisfy every identity to 3 dp. Check for DRC cases:
0.322+0.148+0.054+0.019 = 0.543 and 0.931 − 0.387 = 0.544 ✓; 0.931 − 0.322 = 0.609 = still₊₁ ✓.

---

## 8. Deliverable 3.3 — Spillover

**Hazard model.** For neighbour *i*, P(imported by +k) = E_draws[1 − exp(−c_i · E_k)], where
E_k = Σ_j I_j·φ(k+1−j) / 1000 accumulates **the simulated DRC weekly incidence from §4** (so a
faster-growing DRC epidemic automatically raises every neighbour's probability), and φ =
[0.15, 0.55, 0.85, 1.00] is a travel + incubation (~9 d) + confirmation lag kernel. Local
transmission uses c_i·q_i with a kernel shifted by one generation time (~15 d):
φ' = [0.01, 0.12, 0.42, 0.78, 1.00]. q_i = P(≥1 onward generation | importation).

**Connectivity weights w_i (relative, South Sudan = 1.00) and q_i.** Structural prior, evidence-based
where possible: the active zone is in eastern DRC (Ituri, per the Lancet ID 2026 spillover study),
which borders Uganda and South Sudan; informal daily cross-border movement for trade, health care
and family visits is documented on the eastern-DRC / Uganda / South Sudan corridor; Rwanda,
Tanzania and Kenya are identified as the principal African destinations of conditional international
risk (Epistorm); land crossings — including unofficial ones — are the dominant EVD introduction
pathway (Tanzania QRA 2022). q_i is lower where preparedness is stronger (Rwanda 0.25, Kenya 0.22,
Tanzania 0.28) and higher where health systems are weakest (South Sudan 0.45, CAR 0.45).

| neighbour | w | q | imported +4 | local +4 |
|---|---|---|---|---|
| South Sudan | 1.00 | 0.45 | **0.1065** | 0.0304 |
| Rwanda | 0.77 | 0.25 | 0.0831 | 0.0131 |
| Tanzania | 0.50 | 0.28 | 0.0548 | 0.0096 |
| Kenya | 0.45 | 0.22 | 0.0495 | 0.0068 |
| Burundi | 0.34 | 0.35 | 0.0376 | 0.0081 |
| Central African Republic | 0.32 | 0.45 | 0.0355 | 0.0098 |
| Republic of the Congo | 0.20 | 0.35 | 0.0223 | 0.0048 |
| Zambia | 0.16 | 0.28 | 0.0179 | 0.0031 |
| Angola | 0.135 | 0.30 | 0.0151 | 0.0028 |
| **ANY_NEIGHBOUR** | | | **0.3539** | **0.0854** |

**Absolute calibration (c_ref = 0.0435).** Anchored on realized base rates, not intuition: North
Kivu 2018–20 produced 3,481 cases over ~22 months and exported to exactly one country; the present
outbreak has produced 3,200 confirmed and exported to exactly one country (Uganda — 15 imported
cases in the repo). Over the next four weeks the model adds a further ~3,200 confirmed cases at the
median, i.e. roughly *doubling* cumulative exportation pressure in a single month, with the
epicentre adjacent to Uganda and South Sudan. That supports P(ANY non-affected neighbour records an
importation by +4) ≈ 0.35 — meaningful but still less likely than not, because eight non-affected
neighbours have gone ten weeks and 3,200 cases with zero importations, and several have imposed
screening measures. Uganda is excluded from the neighbour set (it is a source, not a neighbour).

Coherence checks at +4: max_i = 0.1065 ≤ ANY 0.3539 ≤ Σ_i = 0.4223 ✓ (local: 0.0304 ≤ 0.0854 ≤
0.0885 ✓); every series non-decreasing in k; local ≤ imported at every neighbour × horizon; all
values interior (min 0.0005, max 0.3539). ANY is computed from the **published, rounded**
per-neighbour values so the bound is exact as printed.

---

## 9. Cross-deliverable coherence (the point of the combined pass)

Everything below is enforced by construction — the five deliverables read the same anchors and, for
four of the five, the same 200,000 simulated paths.

1. **Numbers ↔ turning points.** Both come from the *same* simulated paths: the numbers CSV reports
   quantiles of the observed counts, the turning-point CSV reports the regime frequencies of the
   latent paths behind those same counts. A growing median (DRC cumulative 3,200 → 6,427) therefore
   *cannot* coexist with a high peak_decline: continued_trend + reacceleration = 0.72 at +1 and 0.59
   at +4, peak_decline only 0.08 → 0.11. The gentle rise of plateau (0.20 → 0.30) matches the
   damping term that flattens the median new-case path late in the window (827 → 869 rather than
   continued 16%/week). Uganda's flat median (0 new) matches continued_trend 0.88 → 0.60, and its
   4-week P(≥1 case) of 0.40 is literally 1 − continued_trend(+4) from the same draws.
2. **Numbers ↔ underreporting.** The §6 posterior is not a bolt-on: its coefficient of variation
   drives the ascertainment random walk `A_k` inside the numbers simulation
   (σ_step = 0.5·CV(ρ_DRC,cases) = 0.097), so a wider underreporting distribution mechanically widens
   the numbers intervals. The projected cumulative CFR path (0.439 → 0.473) is the case-vs-death
   ascertainment gap made explicit: deaths are assumed better reported than cases
   (ρ 0.705 vs 0.624, ratio 1.13), which is precisely why the reported death:case ratio (0.51) can
   sit above the plausible true BDBV CFR without the model implying an implausible true CFR.
3. **Late reporting ↔ underreporting.** They share the ρ draws. `still_unreported_+4` is
   `1 − ρ·F_delay(≈31 d)`, so it converges on — and stays just above — `underreporting_rate` by
   construction: DRC cases 0.387 vs 0.376; DRC deaths 0.297 vs 0.295; Uganda cases 0.145 vs 0.141;
   Uganda deaths 0.097 vs 0.094. Backfill is therefore never double-counted as permanent undercount:
   the recoverable part is exactly Σ late_report (DRC cases 0.543 of the cohort), the permanent part
   is the residual.
4. **Late reporting ↔ numbers.** `unreported_this_week` of 0.93 for DRC cases is why (a) the +1 90%
   interval is deliberately wide (465–1,255, a 2.7× ratio) and (b) λ₀ was set to 86/day rather than
   the 98/day suggested by the last three observed days: with a 294-case batch four days before the
   anchor, the recent run-up is partly backlog clearance and must not be extrapolated as
   transmission. The same evidence supplies the 20%-per-week future-batch term that inflates the
   upper tail (new cases hi90 1,255 → 2,044) without moving the median.
5. **Spillover ↔ the rest.** Same affected set (DRC; Uganda), same anchor, same hotspot read. The
   importation hazard integrates the *simulated* DRC weekly incidence path, so the draws in which
   §5 records reacceleration are the same draws that produce the highest neighbour probabilities;
   Uganda's own importation hazard in §4 uses the identical incidence-scaling. Uganda's realized 15
   importations are the anchor for the corridor being real, and its five subsequent zero weeks (with
   0 active contacts) are the reason all nine neighbour probabilities stay low in absolute terms.
   Neighbours adjacent to the epicentre (South Sudan, Rwanda) top the ranking; distant DRC borders
   (Angola, Zambia, Republic of the Congo) sit an order of magnitude lower.

## 10. Self-check summary

* Interval ordering `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` — verified on all 32 numbers, 12
  underreporting and 36 late-reporting rows.
* Numbers: 16 rows/country; cumulative ≥ anchor and = anchor + Σ median weekly-new exactly; new-case
  90% width monotonically widening; hi90 never 0 where the median is 0; projected cumulative CFR
  0.452–0.473, inside the evidence band.
* Turning points: 40 rows/country; continued_trend + any_substantial_change = 1.00 and
  plateau + peak_decline + reacceleration = any_substantial_change to 2 dp everywhere; deaths'
  any_substantial_change ≤ cases' at all 8 country×horizon pairs; profiles non-monotone where the
  dynamics warrant; all values interior.
* Spillover: 8 rows per neighbour × 9 + 8 ANY_NEIGHBOUR = 80 rows; non-decreasing in k; local ≤
  imported everywhere; max ≤ ANY ≤ Σ for both events at all four horizons; all interior.
* Underreporting: 6 rows/country; transforms exact; Uganda underreporting < DRC for both metrics;
  no reporting_rate hi90 = 1.0.
* Late reporting: 18 rows/country; all three identities hold on the published medians to 3 dp;
  still_unreported non-increasing; all fractions in [0, 1]; still_unreported_+4 ≥ underreporting_rate
  and within the same order of magnitude for all four country×metric pairs.
