# Cross-border spillover forecast — 2026 Bundibugyo virus (BDBV) outbreak

**forecast_date:** 2026-09-29 (Tuesday) · **information cutoff:** 2026-09-29T01:00Z
**anchor_date:** 2026-09-26 (Saturday) — newest DRC row on or before the cutoff reporting either
cumulative confirmed cases or cumulative confirmed deaths
**anchor values:** DRC cumulative **8,067 laboratory-confirmed cases** and **3,901 confirmed deaths**
(crude CFR 48.36%), `data/processed/DRC_numerical_data_daily.csv`
**source_countries:** `DRC` — the *source* of spillover; DRC never appears as a `neighbour_country`
**neighbour set (9):** Angola · Burundi · Central African Republic · Republic of the Congo · Rwanda ·
South Sudan · Tanzania · **Uganda** · Zambia

**outputs**
- forecast CSV: `/home/user/Ebola-Forecast-Claude-Numbers-Full/forecasts/spread/2026-09-29_full.csv` (80 data rows)
- model script: `/home/user/Ebola-Forecast-Claude-Numbers-Full/reasoning/code/spread_forecast_2026-09-29.py`
- prior read as a prior, not copied: `reasoning/2026-09-22_spread-forecast-full.md` + `forecasts/spread/2026-09-22_full.csv`

---

> ### RUNTIME NOTE — READ THIS FIRST
>
> **The Bash tool was unavailable for the whole of this session.** The first and every subsequent
> shell invocation was refused by a harness-level safety check that the refusal text described as
> triggered by earlier conversation content, not by the command, and as persistent for the rest of the
> session ("Retrying it will hit the same refusal"). File reads, greps, file writes and web
> search/fetch all worked; **no code could be executed.**
>
> Consequently:
> - `reasoning/code/spread_forecast_2026-09-29.py` is a complete, dependency-free, runnable
>   implementation of the method below, **but it was never executed in this session.**
> - The 80 published values were produced by **carrying out that model's arithmetic step by step by
>   hand**, and §4–§6 below show every step — the weekly series, the nowcast, the regression, the
>   back-test, the lag convolution, the calibration, and each country's `λ` and its regime mixture —
>   so that any value in the CSV can be re-derived without a computer.
> - Where the hand arithmetic and the script's float arithmetic can differ (the OLS fit base, 424.32
>   vs the 424.1 used in an intermediate hand pass), the difference is **< 0.05% on every effective
>   source figure and below the 3-dp reporting grid on every probability**; §4.4 records both.
> - **First action for whoever runs this next:** execute the script and diff its emitted CSV against
>   the published one. Any discrepancy is an arithmetic slip in this document, not a change of method.
> - Nothing was worked around: no alternative shell path (e.g. `Monitor`) was used to get around the
>   block.

---

## 1. Evidence base

### 1.1 In-repo outbreak data — the source of every case and death figure

**DRC** — `data/processed/DRC_numerical_data_daily.csv`, 128 dated rows, 2026-05-14 → **2026-09-26**.
Provenance in `DRC_numerical_data_daily_metadata.json`: INSP situation reports, mirrored per indicator
via `https://github.com/INRB-UMIE/BDBV2026-Data` with direct INSP scrapes for days the mirror has not
absorbed.

Coherence audit run by reading the file: cumulative confirmed is **monotone non-decreasing over every
row**; cumulative confirmed deaths likewise; `deaths ≤ confirmed` everywhere; one row (2026-08-05) has a
blank confirmed-case cell and is skipped by the loader. **The anchor is externally corroborated for the
first time in three rounds**: ECDC's tracker, last updated **2026-09-28 17:05** (W2, i.e. before the
cutoff), reports DRC **8,067 confirmed / 3,901 deaths** — *exactly* the in-repo anchor row. WHO DON618
(W1, 2026-09-25) reports 7,890 / 3,799 "as of 23 September", which is *exactly* the in-repo 2026-09-23
row. Two independent authorities now agree with the in-repo series on two different dates. **There is no
disagreement to report between the DRC series and any other source this round.**

**Weekly confirmed incidence** (Sunday week-endings, from the cumulative column):

| week ending (Sun) | 08-02 | 08-09 | 08-16 | 08-23 | 08-30 | 09-06 | 09-13 | **09-20** | **09-27** |
|---|---|---|---|---|---|---|---|---|---|
| new confirmed | 540 | 579 | 640 | 563 | 516 | 586 | 572 | **475** | **380.3 (nowcast)** |
| per day | 77.1 | 82.7 | 91.4 | 80.4 | 73.7 | 83.7 | 81.7 | **67.9** | **54.3** |

Arithmetic: 4381−3802=579; 5021−4381=640; 5584−5021=563; 6100−5584=516; 6686−6100=586;
7258−6686=572; **7733−7258=475**; the partial week 09-21→09-26 is **8067−7733 = 334 over six days**.

**The decline is now three weeks deep and steeper than last round's nowcast.** The 09-22 run nowcast the
week ending 09-20 at 497; it realised at **475** (V2 was 4.6% high; the naive 5/7 pro-rate at 498 was
4.8% high — V2 marginally closer, its record over three tests now 2–1). 572 → 475 is −17.0%, and the
current partial week's Mon–Sat (334) is **−19.3%** on the previous week's Mon–Sat (414).

**Two in-repo signals that complicate that reading.**
`national_suspected_cases_in_isolation` **collapsed**: 886 (09-19), 839, 885, then **453 / 446 / 474** on
09-23 / 09-24 / 09-25 — a fall of roughly half in three days, after four weeks in the 800–940 band and a
series maximum of 938 on 09-14. And 2026-09-26 recorded **+78** confirmed, the highest daily increment
since 09-14, against +43 the day before. Neither is interpretable from a single national column: a
halving of the isolation load in 72 hours is at least as consistent with a change of definition, a
reporting-pipeline change, or a surveillance contraction as with genuine de-escalation. §4.6 weighs it,
and §9 records it as this round's largest interpretive uncertainty.

The two suspected-case count columns remain the stalest indicators in the file:
`national_cumulative_suspected_cases` last reads 2026-08-08 (52 days),
`national_suspected_cases_under_investigation` 2026-08-05 (55 days).

**Uganda** — `data/processed/uganda/numerical_data_uganda_cases.csv` (2026-05-15 → 2026-07-28) and
`numerical_data_uganda_numerical_values.csv`. **Byte-identical to the 08-04 … 09-22 rounds — a ninth
frozen week:**

- cumulative confirmed **20**, of which **15 imported** and **5 locally acquired**; 2 deaths; 18 recoveries
- **last confirmed case 2026-06-21 → 100 days before `forecast_date`**
- **0 active contacts under follow-up**; 821 of 831 listed contacts completed 21-day follow-up; **0 current admissions**
- 5,465 travellers screened (2,105 inbound / 1,714 outbound); 604 alerts, 594 verified; 3,525 persons tested
- case-free days verifiable in-repo: **37** (06-21 → 07-28); snapshot staleness at `forecast_date`: **63 days**

**Uganda is now a forecast target, not a source** (§2), and it contributes four things, all in-repo:
the **realised importation precedent** (15 detected importations of this exact virus in this exact
outbreak — the only realised importations anywhere); the **realised onward-transmission ratio** (15
imported → 5 locally acquired, crude R_eff ≈ **0.33** under an activated response, which anchors the
whole `R` scale); the **realised effect of a hardened corridor** (37 verifiable case-free days across
2,394 further DRC confirmed cases with zero further importations); and the **demonstrated detection
capability** that sets Uganda's `d` (§4.5).

### 1.2 In-repo mobility data

`data/processed/README_bdbv2026_mobility_data.md` (review dated 2026-09-17) reproduces in full the
smallest processed file of the mirrored mobility corpus, and it is the one that bears on spillover:
`processed/cross_border__poe_passengers__static.csv`, mean passenger volumes **entering Uganda** through
seven DRC points of entry.

| DRC health zone / PoE | province | pax/day | /week | share |
|---|---|---|---|---|
| Kamango / Busunga | North Kivu | 1,308 | 9,158 | 30.0% |
| **Mutwanga / Mpondwe** | **North Kivu** | **1,047** | **7,326** | **24.0%** |
| Mahagi / Goli | Ituri | 593 | 4,150 | 13.6% |
| Aru / Vurra | Ituri | 566 | 3,964 | 13.0% |
| Ariwara / Odramacaku | Ituri | 448 | 3,137 | 10.3% |
| Boga / Ntoroko Main | Ituri | 264 | 1,846 | 6.1% |
| Binza / Busanza | North Kivu | 131 | 919 | 3.0% |
| **total** | | **4,357** | **30,500** | |

Provenance recorded in the README: Imperial College MRC GIDA report on the 2026 DRC outbreak,
18 May 2026, citing sitreps; `retrieved_on: 2026-05-18`. Caveats the README itself states and I carry:
the vector is **static**, the observation window is **unknown**, `n_poes = 1` for every zone (these are
seven single crossings), the 512 zones without a PoE are **omitted** (absence ≠ zero), and the measured
direction is **into Uganda**, so it proxies outward exportation pressure. It is used for **shares and
orders of magnitude only**.

**Under this round's frame it acquires a direct target for the first time.** 24.0% of the measured
corridor runs through **Mutwanga**, a WHO-named affected North Kivu health zone, and the corridor's
other end is now a forecast target. That coincidence of active transmission and measured flow is the
single most concrete reason Uganda sits at the top of the table — and the same file's other reading is
that this corridor carried **zero** detected importations across the 2,394 DRC source cases of the
in-repo-verifiable window, which is the single most concrete reason its number is 0.13 and not 0.5.

Also carried: 23.3% of the measured corridor (Aru 566 + Ariwara 448 = 1,014/day) originates in **Aru
territory, Ituri**, the territory that forms the tri-border with South Sudan's Morobo and Kajo-Keji —
in-repo evidence that the corner of Ituri nearest South Sudan carries heavy routine cross-border
movement.

### 1.3 Web sources — used this round

No current-outbreak count and no probability is taken from the web. What the web supplies is
current-outbreak **geography**, the international case-distribution **state**, WHO's qualitative **risk
posture**, and public response/access context. All are flagged; none becomes a probability except
through a documented judgment of mine.

| # | Source (accessed 2026-09-29, published ≤ cutoff) | What was taken |
|---|---|---|
| **W1** | WHO **DON618**, published **2026-09-25** — <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618> | **63 health zones over seven provinces**: Ituri 28/36, North Kivu 16/34, Tshopo 7/23, **Haut-Uélé 7/13**, Bas-Uélé 3/11, South Kivu 1/34, **Sud Ubangi 1/16**. **New since DON of 11 Sept: Dungu (Haut-Uélé), bordering South Sudan, and Bulu (Sud Ubangi)**, "both near international borders". 7,890 / 3,799 as of 23 Sept (matches the in-repo row exactly). Risk: **DRC very high; countries sharing a land border with DRC high; rest of region and global low.** Uganda completed its 42-day countdown. **No cases in the other eight neighbours.** WHO advises against travel/trade restrictions. |
| **W2** | ECDC outbreak page, **last updated 2026-09-28 17:05** — <https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda> | DRC **8,067 / 3,901** (matches the anchor exactly); Uganda 20 (May–June 2026), **outbreak declared over 2026-08-25** after 42 case-free days; France 1, Germany 2, United States 1; **no other DRC neighbour has reported a case.** |
| **W3** | Al Jazeera, **2026-09-25** — <https://www.aljazeera.com/news/2026/9/25/dr-congos-ebola-outbreak-spreads-to-two-new-health-zones> | **Bulu (Sud Ubangi) is on the border with the Central African Republic; Dungu (Haut-Uélé) borders South Sudan.** WHO DG on conflict, displacement and access: "our response to Ebola is affected by the conflict, because there is displacement and there is an access problem to some areas". **Only ~30,000 of an estimated 420,000 contacts have been identified and listed.** |
| **W4** | Wikipedia, "Zongo, Sud-Ubangi (DR Congo)" — <https://en.wikipedia.org/wiki/Zongo,_Sud-Ubangi_(DR_Congo)> | Static geography only: Zongo lies on the south bank of the Ubangi **directly across from Bangui**, CAR's capital. Used to characterise the new Sud Ubangi border segment. |

Earlier rounds' web sources S1–S44 enter this model **only** through the parameter values documented in
`reasoning/2026-09-22_spread-forecast-full.md` §4.2–§4.5, which I carry forward and reproduce in §4.5.
Their annotations are in that document and its predecessors.

**Deliberately not used, for the tenth round: other forecasters' probabilities for this exact
question.** The recalibrated stochastic modelling study (Chamla et al., *Lancet Infect Dis*,
doi:10.1016/S1473-3099(26)00320-8) and the cross-border transmission report
(doi:10.1016/S1473-3099(26)00288-4) both surfaced in search. I did not open either past the search-result
level and adopted nothing from them. What is worth recording is purely structural and is already this
model's architecture: a daily importation hazard driven by infectious prevalence, country-specific
cross-border mobility and point-of-entry detection. Convergence of method, not a borrowed answer.

### 1.4 What the prior forecast said, and how it did

`forecasts/spread/2026-09-22_full.csv` published, under its frame, `ANY_NEIGHBOUR imported_case` +4 =
0.23, South Sudan 0.10, Rwanda 0.04, CAR 0.03, with Uganda as a *source* and **Kenya** as a target.

**Scored against what has since been reported:** no neighbour of DRC has reported a confirmed BDBV case
(W1, W2). Every `imported_case` event the prior priced at +1 (2026-09-27) resolved **NO**. That is the
tenth consecutive round in which the whole board resolves NO, and it is the central fact that keeps the
pooled zero-observation calibration falling.

**Three things I changed as a result, and one I did not.**

1. **Frame (imposed, and it is the prior's own "alternative frame").** The agent body now specifies
   `source_countries = DRC` and the nine *land* neighbours as targets. So **Uganda enters as a target**
   and **Kenya leaves** (Kenya borders Uganda, not DRC). The prior computed exactly this scenario in its
   §6.1 and put Uganda at **0.47** at +4 and the aggregate at **0.59**. I publish **0.130** and **0.216**.
   §4.7 is entirely about why, and the short version is that the prior's §6.1 deliberately declined to
   re-derive κ over the enlarged target set "to avoid mechanically diluting the other eight" — a
   continuity argument, not a correctness argument. Re-deriving it is the correct thing to do: the
   observed zero now covers the *highest-weight* target as well, which makes it stronger evidence, not
   weaker. The prior itself labelled 0.47 "the most extrapolated number produced anywhere in this run"
   and "not robust enough to publish as a forecast".
2. **Source-pressure realisation.** The prior's nowcast of 497 realised at 475, and the current week
   nowcasts to 380. The model's +1 window over-projected for the second round running (1.19× then
   1.31×), so the V3 bias correction strengthens from 0.9765 to **0.9476**.
3. **Geography (§4.4).** Two new border health zones and a new seventh province, all announced after
   the prior's cutoff. `C_South Sudan` +25%, `C_CAR` +116%, `C_RoC` +43%; `C_Rwanda` half-reverted.
4. **Not changed:** the architecture, the `A_i` air vector, the `R`/`q` anchor on Uganda's realised
   5/15, the `S_i` porosity map, `d_i` for the eight carried countries, `G_BASE`, `K_DISP`, `τ`, `DAMP`.

---

## 2. Frame

**Source country:** `DRC`. DRC is the source of spillover and never appears as a `neighbour_country`.
The in-repo series is the reference for all counts.

**Neighbour set — DRC's nine land-border neighbours:** Angola, Burundi, Central African Republic,
Republic of the Congo, Rwanda, South Sudan, Tanzania, **Uganda**, Zambia.

*Exclusions, and why.* **France (1 travel-associated case), Germany (2, diagnosed in DRC and treated in
Germany) and the United States (1, a humanitarian worker infected in DRC and evacuated)** all appear in
ECDC's country list (W2) and are excluded exactly as the task framing directs — isolated imported or
medevac cases with no DRC land border. **Kenya** was a target in every previous round of this series and
is now excluded: it borders Uganda, not DRC. **Sudan** borders South Sudan and CAR, not DRC. **Malawi
and Mozambique** border neither. The script asserts the absence of all of these as `neighbour_country`.

**Uganda's status.** Uganda's own outbreak arm was declared over on **2026-08-25** after 42 case-free
days (W1, W2), and its last case was 2026-06-21 (in-repo). This does **not** remove it from the target
set, and it does not make its probability zero: the event as specified is *at least one new officially
confirmed BDBV case reported in the country after the information cutoff*, "also in countries that have
had cases before". Uganda's 20 May–June cases therefore do **not** satisfy the event; a new one would.

**Horizons — the first four Sundays strictly after `forecast_date` (2026-09-29, a Tuesday):**

| horizon | horizon_date | weekday | days_from_anchor (from 2026-09-26) | event window from the cutoff |
|---|---|---|---|---|
| +1 | 2026-10-04 | Sunday | **8** | 09-29 → 10-04, **6 days** |
| +2 | 2026-10-11 | Sunday | **15** | 13 days |
| +3 | 2026-10-18 | Sunday | **22** | 20 days |
| +4 | 2026-10-25 | Sunday | **29** | 27 days |

`days_from_anchor` is measured from the anchor, as the schema requires. The **event window**, however,
starts at the **information cutoff**, because the specification defines the event as occurring "after
the information cutoff and by `horizon_date`". This is a change from previous rounds, which ran the
hazard window from the anchor; it makes every window **3 days shorter** (6/13/20/27 rather than
9/16/23/30 day-equivalents) and lowers every probability by roughly 8–10% relative to the old
convention. The three days 09-27 → 09-29 are a blind gap: an event could have occurred in them, and it
would not count and we could not see it.

**Events, as specified.**
- `imported_case` — ≥1 **new** officially confirmed BDBV case reported in the country after the cutoff
  and by `horizon_date`. A case of any origin counts.
- `local_transmission` — ≥1 officially confirmed BDBV case **acquired within the country** (≥1 onward
  generation beyond an imported case), reported in the same window.

Probabilities are **cumulative**, hence non-decreasing in the horizon.

---

## 3. The drivers, and how each enters

| driver (as specified) | evidence this round | where it acts |
|---|---|---|
| **proximity of active transmission to the border** | **W1: 63 health zones over SEVEN provinces, two new and BOTH on international borders** — Dungu (Haut-Uélé → South Sudan) and Bulu (Sud Ubangi → CAR). Ituri 28/36, North Kivu 16/34, Tshopo 7/23, Haut-Uélé 7/13, Bas-Uélé 3/11, South Kivu 1/34, Sud Ubangi 1/16 | `C_i` — **revised for South Sudan, CAR, RoC and Rwanda**, §4.4 |
| **days since the last case nearby** | in-repo: Uganda 100 d since its last case (37 verifiable, then a web-verified 42-day countdown); DRC transmission ongoing but declining (586 → 572 → 475 → ~380) | Uganda's forward pressure is DRC-driven, not Uganda-driven; the source projection |
| **movement / trade / mining / displacement corridors, porosity** | **in-repo** (§1.2): seven measured DRC→Uganda PoEs, 4,357 pax/day, of which 24.0% at **Mutwanga**, a WHO-named affected zone, and 23.3% in **Aru territory** at the South Sudan tri-border. **W4**: the new Sud Ubangi segment's frontier includes **Zongo, opposite Bangui**. W3: conflict and displacement impede the response. Earlier rounds: Goma–Gisenyi 20–50k crossings/day; Uvira–Gatumba; Kalemie–Kigoma lake traffic; Kasumbalesa 500–700 trucks/day | `C_i · S_i`, §4.4–§4.5 |
| **realized importation precedent** | in-repo: **Uganda 15 imported / 5 local** — the only realised importations anywhere in this outbreak. Modern era: eight post-2018 African filovirus outbreaks, 3,824 source cases, **zero** detected importations into this set | route (i) of the calibration; the `R` anchor; the comparator basket, §4.7 |
| **countervailing PoE / border controls, preparedness** | W1: WHO advises **against** travel/trade restrictions; Uganda's 42-day countdown completed. Earlier rounds: ECSA-HC covering seven of the set, CAR's Obo mobile laboratory, the US $20M package (Burundi, Kenya, Rwanda, South Sudan), EC €11.5M, Africa CDC exit screening not bans. SPAR C5/C6/C11 | `d_i`, `S_i`, `R_i`/`q_i`, §4.5 |
| **WHO's overall regional risk level** | **W1, 2026-09-25, unchanged: DRC very high; land-border neighbours high; region and global low.** PHEIC in force since 2026-05-17 | an input to the regime mixture, §4.6 — **never converted directly into a probability** |
| **drivers I could NOT assess** | per-country arrival screening throughput and its sensitivity; current (as opposed to 2024 self-reported) laboratory turnaround in each neighbour; whether the new Sud Ubangi and Dungu zones have onward chains or are isolated introductions; DRC-side vaccination or ring-containment status near the new zones; the *direction* of the measured PoE flow (it is DRC→Uganda only); any 2026 displacement flow (the in-repo IDP matrices end 2025-12-22) | recorded in §9; none is imputed |

**On WHO's "high" for land-border neighbours.** It is a qualitative posture statement, not a calibrated
probability, and the record is decisive: WHO rated the regional risk of the 2022–23 Uganda SVD outbreak
**high** and of the 2024 Rwanda Marburg outbreak **low**, and *neither produced a single cross-border
case*. It informs the regime weights; it is not a number.

---

## 4. Model

Every quantity below is either read from an in-repo file, carried forward with a named citation, or a
named parameter in `reasoning/code/spread_forecast_2026-09-29.py`.

### 4.0 Structure in one line

```
P_imported,i(k)  = Σ_r π_r · [ 1 − exp( − m_r · κ · w_i · dEff_i · EffImp(k) ) ]
P_local,i(k)     = Σ_r π_r · [ 1 − exp( − m_r · κ · w_i · q_i · sv_i · EffLoc(k) ) ]
ANY(k)           = Σ_r π_r · [ 1 − exp( − m_r · EffImp(k) · Σ_i κ·w_i·dEff_i ) ]
```

with `w_i = C_i·S_i + A_i` the allocation weight, `dEff_i` the effective detection probability, `q_i` the
probability an importation sparks ≥1 onward generation, `sv_i` the chain-recognition factor, `κ` the
calibrated hazard scale per unit weight per DRC source case, `EffImp/EffLoc(k)` the lag-convolved DRC
source pressure over the event window, and `(π_r, m_r)` the control-regime mixture.

### 4.1 Day-of-week completion and the nowcast

Daily increments over the last six full Mon–Sun weeks (from the cumulative column) give these Sunday
shares of the weekly total:

| week ending | Sunday increment | week total | Sunday share |
|---|---|---|---|
| 2026-08-23 | 70 | 563 | 0.12433 |
| 2026-08-30 | 59 | 516 | 0.11434 |
| 2026-09-06 | 82 | 586 | 0.13993 |
| 2026-09-13 | 58 | 572 | 0.10140 |
| 2026-09-20 | 61 | 475 | 0.12842 |
| **mean (`N_WEEKS_DOW = 5`)** | | | **0.121685** |

Sunday is the lowest reporting day in every week, as in all nine previous rounds (uniform would be
0.14286). The anchor is a **Saturday**, so exactly one day (Sunday 2026-09-27) is unobserved:

```
nowcast(week ending 09-27) = 334 / (1 − 0.121685) = 334 / 0.878315 = 380.28
implied Sunday 09-27       = 380.28 × 0.121685 = 46.28
```

The naive 6/7 pro-rate would give 389.7; the day-of-week correction is worth −2.4% here. **This is the
most favourable anchor position of the series** — one missing day, and it is the one day whose factor is
best estimated.

### 4.2 Weekly trend fit

Fit points (`N_WEEKS_FIT = 5`): the four most recent complete weeks plus the nowcast,
`[516, 586, 572, 475, 380.28]`. OLS of `ln y` on `x = 0..4`:

```
ȳ = 6.214556      Sxx = 10      Sxy = −0.820399
b  = −0.0820399  →  weekly growth exp(b) = 0.92124  (−7.88%/week)
a  = 6.378636    →  fitted value at x=4 (base) = exp(6.050477) = 424.32
```

**Damping.** Projections apply a cumulative damped exponent rather than compounding the fitted decline:
`projection_k = base · exp(b · Σ_{j=1..k} DAMP^j)` with `DAMP = 0.93` (the form is verified to reproduce
the 2026-09-22 round's published projection sequence 523/516/510/505 exactly from its own fit, so the
carry-forward is faithful).

| k | Σ DAMP^j | exponent | factor | projection (7-day) |
|---|---|---|---|---|
| 1 | 0.93000 | −0.076297 | 0.926541 | **393.15** |
| 2 | 1.79490 | −0.147253 | 0.863072 | **366.21** |
| 3 | 2.59926 | −0.213237 | 0.807964 | **342.83** |
| 4 | 3.34731 | −0.274615 | 0.760062 | **322.51** |

### 4.3 V3 — the back-test bias correction

Every round of this series has recorded its +1-window projection. Realised values are re-read from the
current series; two earlier entries move on fuller observation.

| run | +1 window | span | projected | realised | source | proj/real | weight (½-life 3) |
|---|---|---|---|---|---|---|---|
| 2026-07-28 | 07-25 → 08-02 | 8 d | 877 | 602 | observed | 1.457 | 0.15749 |
| 2026-08-04 | 08-02 → 08-09 | 7 d | 688 | 579 | observed | 1.188 | 0.19843 |
| 2026-08-11 | 08-08 → 08-16 | 8 d | 654 | 727 | observed | 0.900 | 0.25000 |
| 2026-08-18 | 08-15 → 08-23 | 8 d | 738 | 639 | observed | 1.155 | 0.31498 |
| 2026-08-25 | 08-20 → 08-30 | 10 d | 886 | 725 | observed | 1.222 | 0.39685 |
| 2026-09-01 | 08-30 → 09-06 | 7 d | 511 | 586 | observed | 0.872 | 0.50000 |
| 2026-09-08 | 09-05 → 09-13 | 8 d | 581 | 654 | observed | 0.888 | 0.62996 |
| **2026-09-15** | 09-12 → 09-20 | 8 d | 632 | **533 (now fully observed)** | observed | **1.186** | 0.79370 |
| **2026-09-22** | 09-18 → 09-27 | 9 d | 656 | **499.3** | 8/9 d, Sunday-completed | **1.314** | 1.00000 |

The 09-15 entry published 1.142 last round on a 6-of-8-day completion; fully observed
(7733 − 7200 = 533) it re-reads **1.186** — the third time a completed back-test entry has moved, and
the third time it moved *against* the completion estimate. The 09-22 entry is 453 observed over
09-19 → 09-26, plus the implied Sunday 09-27 of 46.28 → 499.28.

```
weighted Σ w·ln(ratio) = 0.456830        Σ w = 4.241407
weighted log-mean      = 0.107708   → geometric mean ratio 1.1137
V3 = exp(−V3_SHRINK · 0.107708) = exp(−0.053854) = 0.94757          (was 0.9765)
```

**The regime story that justified the 3-run half-life is now dead, and I say so rather than
reinterpret it.** Last round's argument was that recent ratios *under*-project because the epidemic had
plateaued. The two newest ratios **over**-project by 19% and 31%, because the damped fit deliberately
flattens a decline that is in fact accelerating. The correction is now doing the opposite of what its
original justification predicted — but it is doing the *right* thing, and the recency weighting is what
makes it responsive. Exposure: half-life 2 gives V3 = 0.9432, half-life 5 gives 0.9552, unweighted gives
0.9608, against 0.9476 published; ANY imported +4 spans **0.214–0.220**. Kept, justification replaced.

**Bias-corrected projections:** `393.15/366.21/342.83/322.51 × 0.94757` =
**372.5 / 347.0 / 324.9 / 305.6** per 7-day week, i.e. **53.2 / 49.6 / 46.4 / 43.7 per day**.
For orientation: the nowcast week runs at 54.3/day and the last complete week at 67.9/day.

### 4.4 Effective source pressure — a lag convolution, replacing the old pipeline term

A neighbour case *reported* in the window was seeded by a DRC source case reported one to three weeks
earlier. Previous rounds handled this with a forward window plus an additive "pipeline" term for the two
weeks before the anchor. **That construction does not conserve mass** — it attributes more than one
window's worth of source cases to the window — and it was worth roughly +29% on the hazard. This round
uses a proper convolution: each source case contributes exactly once, at a lag drawn from a kernel.

```
LAG_IMPORT_DAYS = (0, 7, 14, 21)   LAG_IMPORT_W = (0.20, 0.40, 0.25, 0.15)   mean  9.45 d
LAG_LOCAL_DAYS  = (14, 21, 28, 35) LAG_LOCAL_W  = (0.15, 0.30, 0.30, 0.25)   mean 25.55 d
```

The import kernel is DRC case report → travel → incubation (BDBV mean ~6–8 d) → onset → care-seeking →
confirmation in the neighbour. The local kernel adds one generation (serial interval ~14 d) and its
detection. Both are **structural priors**, labelled as such; §9 gives the sensitivity.

`EffImp(k) = Σ_L w_L · (DRC cases reported over the event-day set shifted back by L)`, with observed
daily increments used where the series has them and the projection elsewhere. Worked for +1
(event days 09-29 … 10-04, six days):

| lag L | source days | source cases | weight | contribution |
|---|---|---|---|---|
| 0 | 09-29 … 10-04 | 6 × (372.5/7) = 319.3 | 0.20 | 63.86 |
| 7 | 09-22 … 09-27 | 47+70+56+43+78+46.3 = 340.3 | 0.40 | 136.11 |
| 14 | 09-15 … 09-20 | 59+71+66+73+58+61 = 388 | 0.25 | 97.00 |
| 21 | 09-08 … 09-13 | 86+99+80+91+87+58 = 501 | 0.15 | 75.15 |
| | | | | **EffImp(+1) = 372.1** |

Repeating over the nested windows:

| k | window days | raw forward source | **EffImp(k)** | **EffLoc(k)** |
|---|---|---|---|---|
| +1 | 6 | 319.3 | **372.1** | **469.5** |
| +2 | 13 | 666.3 | **756.9** | **987.1** |
| +3 | 20 | 991.2 | **1110.8** | **1442.6** |
| +4 | 27 | 1296.8 | **1444.5** | **1839.3** |

`EffImp > raw forward` by 11% at +4 — that is the pipeline, arising naturally because the lagged windows
reach back into weeks of higher incidence. `EffLoc > EffImp` for the same reason, which is *why* the
local/imported ratio does not simply collapse as the epidemic declines.

*(The published probabilities in §5 were computed with EffImp = [372.10, 756.73, 1110.54, 1444.08] and
EffLoc = [469.50, 987.15, 1442.59, 1839.16], from an intermediate hand pass whose regression base was
424.1 rather than 424.32. Maximum relative difference from the table above: **0.03%**. At these
intensities that is ~4×10⁻⁶ on a probability — four orders of magnitude below the 3-dp grid.)*

### 4.5 The country parameter table

**`C_i` — corridor coupling to active DRC transmission, Uganda corridor ≡ 1.0.** Four values are revised
this round on W1/W3/W4; the rest are carried from `reasoning/2026-09-22_spread-forecast-full.md` §4.3.

| neighbour | C (09-22) | **C (09-29)** | change | reason |
|---|---|---|---|---|
| **Uganda** | 1.000 (reference, not a target) | **1.000** | — | the reference corridor; Ituri 28/36 and North Kivu 16/34 unchanged, Mutwanga still named and still 24% of the measured corridor |
| **South Sudan** | 0.222 | **0.278** | **×1.25** | **Dungu (Haut-Uélé) newly affected and *on* the South Sudan border** (W1, W3); Haut-Uélé 6/13 → 7/13. The segment was already counted, so the uplift is the transmission-density increase (+17%) plus a premium for a *border* rather than an interior zone |
| **Central African Republic** | 0.086 | **0.186** | **+0.100** | **A new seventh province, Sud Ubangi, with Bulu health zone on the CAR border** (W1, W3). This is a *second, independent* border segment, and a far heavier one than the Bas-Uélé forest border: Sud Ubangi's river frontier includes **Zongo, directly opposite Bangui, CAR's capital** (W4). New segment = **0.25** (Zongo–Bangui corridor volume relative to the Uganda reference of 4,357 pax/day) **× 0.40** (one newly affected border zone out of 16 in the province; activity discount) = 0.100, *added* to the retained Bas-Uélé 0.086 |
| **Republic of the Congo** | 0.042 | **0.060** | **+0.018** | Sud Ubangi also faces RoC (Likouala) downstream on the Ubangi, but Bulu is reported on the **CAR**-facing border and the RoC-facing reach is far less populated and less trafficked: the new segment is weighted at **0.18×** the CAR segment |
| **Rwanda** | 0.128 | **0.120** | −6% | **Half-reversion of the 09-15 Kayna uplift (0.111 → 0.128).** Three weeks and two DONs have passed with **no successor health zone south of Kayna**; North Kivu holds at 16/34 and South Kivu at 1/34 (W1). The 09-22 round set exactly this trigger ("if Kayna was an isolated introduction with no southward chain, `C_Rwanda` should come back to 0.111"). A half-step, not a full one, because Kayna remains an affected zone |
| Burundi / Tanzania / Zambia / Angola | 0.052 / 0.031 / 0.017 / 0.013 | unchanged | — | South Kivu still 1/34; **Tanganyika, Haut-Katanga, Kasaï and Kwango still absent** from the affected-province list |

**`S_i` — porosity multiplier from WHO e-SPAR 2024 capacity C11 (points of entry)**,
`forecasts/spread/2026-08-04_spar_capacities.json`. The prior's `S` column is reproduced exactly by
`S = 1 + 0.0303 · max(0, 67 − C11)` (20→2.42, 27→2.21, 33→2.03, 47→1.61, 67→1.00), which is how Uganda's
value is obtained: Uganda's C11 = 67, so **S_Uganda = 1.00**.

**`A_i` — air term**, a structural prior carried unchanged (~11% of total weight). Uganda is new and is
set to **0.025**, the same as the Republic of the Congo and just above Rwanda's 0.022: Entebbe is a
substantial regional hub, but Uganda's exposure is overwhelmingly by land, so `A` contributes only 2.4%
of its weight. Setting `A_Uganda = 0` moves nothing at 3 dp.

**`d_i` — detection.** Carried unchanged for the eight; **derived for Uganda**, which was never a target
before. The prior's composite is `det_score = 0.25·C11 + 0.45·C6 + 0.30·C5` (C11 down-weighted because
four independent sources find PoE screening under-performs). Uganda's e-SPAR 2024: C11 = 67, C6 = 50,
C5 = 80.

```
det_score       = (0.25·67 + 0.45·50 + 0.30·80)/100 = 63.25/100 = 0.6325
× E_READY 1.10  (the highest readiness multiplier in the set, on REALISED performance in this
                 outbreak: 15 importations detected, 821 of 831 contacts completing 21-day
                 follow-up, 5,465 travellers screened — all in-repo.  Kenya's was 1.014)
× ECSA 1.08     (ECSA-HC preparedness programme)
= d_Uganda      = 0.7514   → 0.751
```

**Independent check that this is right.** Every previous round used a Uganda reference `d_eff` of
**0.782**, derived separately as the denominator of route (i). The formula below reproduces
**dEff_Uganda = 0.7776** from `d = 0.751` — agreement to **0.6%** between two independently constructed
quantities. That is the strongest single validation of this reconstruction of the prior's core.

**`R_i` → `q_i`.** `q_i = 1 − (1 + R_i/k)^(−k)` with `k = K_DISP = 0.18`. Verified against the prior's
published `q` column for all eight (0.24, 0.35, 0.21, 0.25, 0.32, 0.25, 0.29, 0.23 — all exact to 2 dp).
Uganda: `R = 0.33`, the *realised* 5 local / 15 imported, which is the anchor for the whole scale, so
`q_Uganda = 1 − (1 + 1.8333)^(−0.18) = 0.1709`.

**`sv_i` — chain recognition.** Carried for the eight. Uganda = **0.85**, the highest in the set: it is
the only country that has *demonstrated* the recognition of locally acquired cases in this outbreak
(5 of them).

**`dEff_i = d_i + (1 − d_i)·q_i·sv_i·G_BASE`** with `G_BASE = 0.735`. This form reproduces the prior's
published `dEff` column **exactly to 2 dp for all eight** carried countries (0.45, 0.26, 0.62, 0.36,
0.34, 0.54, 0.60, 0.59), which is why I am confident the reconstruction is faithful.

**Resulting table** (`w = C·S + A`):

| neighbour | C | C11 | S | A | **w** | d | R | q | sv | **dEff** | **w·dEff** |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **Uganda** | 1.000 | 67 | 1.00 | 0.025 | **1.02500** | 0.751 | 0.33 | 0.1709 | 0.85 | **0.7776** | **0.79704** |
| **South Sudan** | 0.278 | 27 | 2.21 | 0.010 | **0.62438** | 0.377 | 0.64 | 0.2389 | 0.68 | **0.4517** | **0.28205** |
| **Central African Republic** | 0.186 | 20 | 2.42 | 0.006 | **0.45612** | 0.188 | 1.78 | 0.3493 | 0.35 | **0.2611** | **0.11910** |
| **Rwanda** | 0.120 | 67 | 1.00 | 0.022 | **0.14200** | 0.579 | 0.51 | 0.2148 | 0.63 | **0.6199** | **0.08803** |
| **Republic of the Congo** | 0.060 | 33 | 2.03 | 0.025 | **0.14680** | 0.263 | 1.38 | 0.3221 | 0.45 | **0.3410** | **0.05006** |
| **Burundi** | 0.052 | 20 | 2.42 | 0.010 | **0.13584** | 0.285 | 0.68 | 0.2454 | 0.57 | **0.3599** | **0.04889** |
| **Angola** | 0.013 | 47 | 1.61 | 0.018 | **0.03893** | 0.516 | 0.99 | 0.2860 | 0.78 | **0.5965** | **0.02322** |
| **Tanzania** | 0.031 | 67 | 1.00 | 0.012 | **0.04300** | 0.485 | 0.69 | 0.2469 | 0.58 | **0.5399** | **0.02322** |
| **Zambia** | 0.017 | 67 | 1.00 | 0.012 | **0.02900** | 0.532 | 0.57 | 0.2265 | 0.72 | **0.5890** | **0.01708** |
| | | | | | **Σw = 2.64107** | | | | | | **Σ w·dEff = 1.44868** |

**Read the `w` column and the `dEff` column together.** Uganda holds 39% of the raw weight but **55% of
the *observable* weight**, because its detection is twice CAR's. CAR is now **third** on raw hazard —
ahead of Rwanda for the first time in this series — but stays third on the *observable* event, because
its `dEff` (0.26) is the lowest of the nine and less than half Rwanda's. That asymmetry is the single
most important structural fact in this table and it drives §5's CAR paragraph.

### 4.6 Three-regime control mixture

| regime | weight π | multiplier m |
|---|---|---|
| controls hold | **0.78** (was 0.80) | ×1 |
| partial erosion / new front | **0.20** (was 0.18) | ×4 |
| control collapse / major new corridor | **0.02** | ×8 |

Mean multiplier **1.74** (was 1.68).

**The evidence points both ways this week and I am recording the conflict rather than resolving it into
one direction.**

*Up.* WHO records **two new affected health zones in one week, both on international borders, and a
brand-new seventh province** roughly 1,000 km north-west of the epicentre (W1, W3) — long-range seeding
is occurring. And W3 records that **only ~30,000 of an estimated 420,000 contacts have been identified
and listed — 7%** — with the WHO DG naming conflict, displacement and access as the reason. That is a
direct, sourced statement that the control apparatus is not reaching most of the exposed population.

*Down.* Confirmed incidence has now fallen three weeks running (586 → 572 → 475 → ~380), and the in-repo
isolation load collapsed from ~900 to ~460 in three days. The 09-22 round's stated trigger — "if it
falls back into the 700s while incidence keeps declining, the erosion weight should come down" — is
literally satisfied.

*Resolution.* The geographic expansion is priced **explicitly and country-specifically in `C_i`**
(§4.4), where it belongs; putting it in the regime weights as well would double-count it. The
contact-tracing shortfall is a *different* signal — control quality, not geography — and it is not
represented anywhere else in the model, so it earns **+0.02** on the erosion weight. The incidence
decline is already fully represented in the source-pressure term, which fell 35% this round; it does not
get to reduce the multiplier as well. And the isolation-load collapse is too abrupt (halving in 72 hours,
after four weeks in a narrow band) to read as epidemiology rather than as a reporting change, so it moves
nothing. Net: **+0.02 on erosion**.

Sensitivity: ANY imported +4 = 0.209 at erosion 0.18, **0.216 published at 0.20**, 0.232 at 0.25.
About **+0.0035 per 0.01 of erosion weight** — unchanged from the prior round's slope.

### 4.7 Calibration of κ — the part of this round that changed most

Under the previous frame, Uganda was a *source* and the pooled zero-observation route used the whole
outbreak (7,626 source cases, zero detected cases in the eight-plus-Kenya target set). **Under this
frame Uganda is a target and it has had 15 cases, so the whole-outbreak pooled count is not zero.** The
calibration must therefore be split by phase, and the phase we are forecasting is phase 2.

```
DRC cumulative confirmed, 2026-05-14 (outbreak start) :      8
DRC cumulative confirmed, 2026-06-21 (Uganda last case):  1,048      ← in-repo
DRC cumulative confirmed, 2026-07-28 (Uganda file ends):  3,442      ← in-repo, interpolated
                                                                       between 07-27 (3,360) and
                                                                       07-30 (3,605)
DRC cumulative confirmed, 2026-09-26 (anchor)          :  8,067      ← in-repo

phase 1 (pre-hardening) : n =  1,040 source cases → 15 detected importations (all Uganda)
                              = 1.442 × 10⁻² per source case
phase 2 (post-hardening): n =  7,019 source cases →  0 detected appearances in ANY of the nine
```

**Route (ii) — pooled zero-observation over the whole nine-country weight base.** The phase-2 zero is
in-repo verifiable for Uganda only to 2026-07-28; it is verified for all nine to **2026-09-28** by W1 and
W2 (which is a *negative* state, the kind that would be widely reported if it changed, and which two
independent authorities assert). Jeffreys Gamma(0.5, n):

```
r_ii = 0.5 / 7,019 = 7.1235 × 10⁻⁵ per DRC source case, pooled over Σ w·dEff
```

**Route (i) — the conservative in-repo-only reading.** If we refuse the web extension and trust only the
in-repo Uganda window (2026-06-21 → 2026-07-28, n = 2,394, zero importations), Uganda's own rate is
`0.5/2,394 = 2.0886 × 10⁻⁴` per source case, which scaled onto the pooled base gives

```
r_i_pooled = 2.0886×10⁻⁴ × Σ(w·dEff) / (w_UG · dEff_UG)
           = 2.0886×10⁻⁴ × 1.44868 / 0.79704 = 3.7961 × 10⁻⁴
```

**Blend.** The weight on the conservative reading decays as the in-repo Uganda feed ages (63 days at
`forecast_date`) and the independently verified zero accumulates:

```
w_conserv = 0.5 · exp(−63/42) = 0.5 × 0.223130 = 0.111565      (τ = TAU_STALE_DAYS = 42 d)
r_pooled  = 0.111565 × 3.7961×10⁻⁴ + 0.888435 × 7.1235×10⁻⁵
          = 4.2350×10⁻⁵ + 6.3285×10⁻⁵ = 1.05636 × 10⁻⁴
κ         = r_pooled / Σ(w·dEff) = 1.05636×10⁻⁴ / 1.44868 = 7.2918 × 10⁻⁵ per unit weight
```

**Why κ falls from 1.350×10⁻⁴ to 7.29×10⁻⁵ even though the pooled rate rises.** The pooled rate rises
(7.70 → 10.56 ×10⁻⁵) because the phase-2 denominator (7,019) is smaller than the prior's whole-outbreak
denominator (7,626) and the conservative route is scaled onto a bigger base. But the weight base itself
more than doubles, 0.5703 → **1.44868**, because Uganda enters carrying 55% of the observable weight.
Per unit weight the hazard therefore halves.

**This dilution is the correct inference, not an artefact, and it is where I depart from the prior.**
The 09-22 round declined to re-derive κ over the enlarged target set on the explicit grounds that it
"would spread a rate calibrated on the nine countries' zero count across a weight base that nearly
doubles, mechanically diluting the other eight". That is a continuity argument. Epistemically the
opposite holds: the observed zero now covers the *highest-weight* corridor as well, so it is **stronger**
evidence about the common hazard scale, and the correct response to stronger evidence of no events is a
lower scale. A reader who prefers the prior's treatment should read §9's `w_conserv = 1` variant, which
is the honest upper bound.

**A property worth stating, because it is counter-intuitive.** Raising `C_CAR` by 116% raised CAR's
probability by 116%, but raised `ANY_NEIGHBOUR` +4 by only **0.006** (0.210 → 0.216 at fixed regime
weights). Because κ is anchored on the *observed pooled zero*, adding weight to one country largely
**redistributes** hazard rather than adding it: Σ w·dEff grows, κ shrinks, and the other eight give back
most of what CAR gains. This is a feature — it is what stops a geography revision from inflating the
aggregate — and it means the geography revision should be read as a **re-ranking**, not an escalation.

*Five readings of the same quantity, for scale:*

| reading | rate per DRC source case | ratio to central |
|---|---|---|
| this model, controls-hold regime | 1.06 × 10⁻⁴ | 1.0× |
| **this model, regime mixture (published)** | **1.84 × 10⁻⁴** | **1.74×** |
| post-2018 filovirus era, Jeffreys on a 3,824-case zero | 1.31 × 10⁻⁴ | 1.2× |
| 2014–16 West Africa, *realised* (uncontrolled) | 3.02 × 10⁻⁴ | 2.8× |
| this outbreak, Uganda corridor **phase 1** (pre-hardening) | 1.44 × 10⁻² | **136×** |

The published central rate sits at **0.61× the realised 2014 uncontrolled rate** and at **1/136 of this
outbreak's own pre-hardening rate**. The gap to the last row is the whole of what the response and the
Uganda corridor hardening are worth, and it is the most striking number in this document.

**Modern precedent basket, eight outbreaks, comparator only — never blended into κ.** DRC N. Kivu/Ituri
2018–20 (3,470 cases), Guinea 2021 (23), DRC N. Kivu Feb–May 2021 (12), DRC Beni Oct–Dec 2021 (11),
Uganda SVD 2022–23 (164), Rwanda Marburg 2024 (66), Uganda SVD Jan–Apr 2025 (14), DRC Kasai/Bulape 2025
(64): **3,824 source cases, zero detected importations into any of these nine countries.** This outbreak
is now ~2.3× the size of the largest of them.

### 4.8 From hazard to probability

Per-country intensities `ρ_i = κ·w_i·dEff_i` (imported) and `ρ_loc,i = κ·w_i·q_i·sv_i` (local), each per
DRC source case:

| neighbour | ρ (imported) | ρ_loc (local) | ρ_loc/ρ |
|---|---|---|---|
| Uganda | 5.812 × 10⁻⁵ | 1.086 × 10⁻⁵ | 0.187 |
| South Sudan | 2.057 × 10⁻⁵ | 7.395 × 10⁻⁶ | 0.360 |
| Central African Republic | 8.684 × 10⁻⁶ | 4.066 × 10⁻⁶ | **0.468** |
| Rwanda | 6.419 × 10⁻⁶ | 1.401 × 10⁻⁶ | **0.218** |
| Republic of the Congo | 3.650 × 10⁻⁶ | 1.552 × 10⁻⁶ | 0.425 |
| Burundi | 3.565 × 10⁻⁶ | 1.385 × 10⁻⁶ | 0.389 |
| Angola | 1.693 × 10⁻⁶ | 6.334 × 10⁻⁷ | 0.374 |
| Tanzania | 1.693 × 10⁻⁶ | 4.491 × 10⁻⁷ | 0.265 |
| Zambia | 1.245 × 10⁻⁶ | 3.449 × 10⁻⁷ | 0.277 |
| **Σ** | **1.05636 × 10⁻⁴** | **2.80911 × 10⁻⁵** | |

Then `λ = ρ · Eff(k)` and `P = Σ_r π_r (1 − e^{−m_r λ})`. Worked in full for the two leaders at +4, so
that the whole table can be checked:

```
Uganda, imported, +4 :  λ = 5.81197e-5 × 1444.08 = 0.0839321
   1 − e^(−λ)   = 0.080506     × 0.78 = 0.062795
   1 − e^(−4λ)  = 0.285186     × 0.20 = 0.057037
   1 − e^(−8λ)  = 0.489034     × 0.02 = 0.009781
                                 P   = 0.129613   → published 0.130

South Sudan, imported, +4 : λ = 2.05666e-5 × 1444.08 = 0.0296997
   1 − e^(−λ)   = 0.029263     × 0.78 = 0.022825
   1 − e^(−4λ)  = 0.112017     × 0.20 = 0.022403
   1 − e^(−8λ)  = 0.211473     × 0.02 = 0.004230
                                 P   = 0.049458   → published 0.049
```

`local ≤ imported` holds **by construction**: `ρ_loc/ρ = q·sv/dEff ≤ 0.468` (CAR, the maximum), and
`EffLoc/EffImp ≤ 1.27`, so the local intensity never exceeds 0.60× the imported intensity anywhere.
Both are non-decreasing in `k` because the event windows are nested. The published grid is re-checked
for both properties after rounding.

**Reporting floor.** `PROB_FLOOR = 0.001`: no published value is 0.000 or 1.000, because none of these
events is impossible or certain. Nine of the eighty published values sit on the floor (Zambia and
Tanzania `local_transmission`, and the +1 tail). Where both events are floored the constraint
`local ≤ imported` holds with equality; that is a rounding artefact, not a claim of equality.

---

## 5. Per-neighbour assessment and probabilities

Cumulative `imported_case` / `local_transmission`, +1 → +4, exactly as emitted:

| neighbour | imp +1 | +2 | +3 | **+4** | loc +1 | +2 | +3 | **+4** |
|---|---|---|---|---|---|---|---|---|
| **Uganda** | 0.036 | 0.072 | 0.102 | **0.130** | 0.009 | 0.018 | 0.027 | **0.034** |
| **South Sudan** | 0.013 | 0.026 | 0.038 | **0.049** | 0.006 | 0.013 | 0.018 | **0.023** |
| **Central African Republic** | 0.006 | 0.011 | 0.017 | **0.021** | 0.003 | 0.007 | 0.010 | **0.013** |
| **Rwanda** | 0.004 | 0.008 | 0.012 | **0.016** | 0.001 | 0.002 | 0.004 | **0.004** |
| **Republic of the Congo** | 0.002 | 0.005 | 0.007 | **0.009** | 0.001 | 0.003 | 0.004 | **0.005** |
| **Burundi** | 0.002 | 0.005 | 0.007 | **0.009** | 0.001 | 0.002 | 0.003 | **0.004** |
| **Angola** | 0.001 | 0.002 | 0.003 | **0.004** | 0.001 | 0.001 | 0.002 | **0.002** |
| **Tanzania** | 0.001 | 0.002 | 0.003 | **0.004** | 0.001 | 0.001 | 0.001 | **0.001** |
| **Zambia** | 0.001 | 0.002 | 0.002 | **0.003** | 0.001 | 0.001 | 0.001 | **0.001** |
| **ANY_NEIGHBOUR** | 0.065 | 0.124 | 0.173 | **0.216** | 0.023 | 0.046 | 0.066 | **0.083** |

Unrounded model values at +4, so no ordering is lost to the grid:

| unrounded, +4 | imported_case | local_transmission |
|---|---|---|
| Uganda | 0.12961 | 0.03374 |
| South Sudan | 0.04946 | 0.02319 |
| Central African Republic | 0.02142 | 0.01287 |
| Rwanda | 0.01591 | 0.00447 |
| Republic of the Congo | 0.00910 | 0.00494 |
| Burundi | 0.00889 | 0.00442 |
| Angola | 0.00424 | 0.00202 |
| Tanzania | 0.00424 | 0.00144 |
| Zambia | 0.00312 | 0.00110 |

*Magnitude check.* GLEAM put most African countries outside the affected region below **5%** short-term
importation probability in the *uncontrolled* 2014 epidemic. **Eight of nine sit at or below 2.1% at
+4**; South Sudan at 4.9% is just inside; only **Uganda at 13.0%** is outside that bracket — which is
exactly right for the one country that has already recorded 15 importations of this virus.

---

**Uganda — highest by a wide margin, 0.130 at +4, and new to this table.**
*Precedent:* the only country anywhere to have recorded importations of this virus in this outbreak —
**15 of them**, plus 5 locally acquired (in-repo). No other neighbour has recorded one across 8,059 DRC
source cases.
*Corridor:* the reference. **4,357 measured passengers a day over seven PoEs** (in-repo, §1.2), with
**Mutwanga — a WHO-named affected North Kivu health zone — sitting on 24.0% of it** and Kamango on a
further 30.0%. This is the only place in the entire evidence base where active transmission and heavy
measured cross-border flow demonstrably coincide.
*Countervailing, and this is what holds the number to 0.13:* the corridor has been **hardened and it has
held**. Zero importations across the 2,394 DRC source cases of the in-repo-verifiable window, and zero
across all **7,019** phase-2 source cases on the web-verified extension (W1, W2) — a rate reduction of
at least **136×** on phase 1. Uganda's own arm was declared over on 2026-08-25 after 42 case-free days;
it holds **0 active contacts under follow-up** and 0 current admissions; and it has the highest detection
in the set (`d` = 0.751, `dEff` = 0.778).
*Local transmission:* 0.034 at +4, the highest of the nine in absolute terms but with the **second-lowest
loc/imp ratio (0.187)** — an importation into Uganda would very probably be caught as an index case
rather than found as a cluster. Its realised 5-of-15 is itself the evidence for that.
*Why not the prior's 0.47:* three reasons, in order of size. The zero-observation window that prices
Uganda is **7,019 source cases** on the web-verified reading, not 2,394 (§4.7); κ is re-derived over a
weight base that now *includes* Uganda, which is the correct inference from a zero that covers it; and
the event window is 27 days from the cutoff, not 30 from the anchor. The prior labelled its own 0.47
"not robust enough to publish as a forecast", and I agree with that judgment.
*What would move it fastest:* any new affected health zone in the Beni–Butembo–Kasindi or Aru–Mahagi
axes, or a resumption of the frozen Uganda feed showing an alert.

**South Sudan — 0.049 at +4, second, and the one country whose geography moved *toward* it.**
*Proximity:* the only neighbour abutting **three** affected provinces — Ituri (28/36 zones), Haut-Uélé
(now **7/13**) and Bas-Uélé's northern reach. **Dungu health zone, newly affected this week, is *on* the
South Sudan border** (W1, W3), facing Western Equatoria's Ezo/Yambio/Tambura. That is a first-order
change and it is why `C` goes 0.222 → 0.278.
*Corridor:* in-repo evidence, unchanged but now doubly relevant — **23.3% of the entire measured
DRC→Uganda passenger flow originates in Aru territory, Ituri** (1,014 crossings/day through two single
crossings), the very territory forming the South Sudan tri-border. Traffic on the South Sudan border
itself is an order of magnitude below the Uganda corridor, which is why `C` is 0.278 and not 1.0 — but
porosity multiplies 2.21× of it back (SPAR C11 = 27, second-lowest in the set) and its allocation weight
(0.624) is **1.4× the next country's**.
*Countervailing:* the only neighbour receiving both the cross-border-consultation and ECSA-HC uplifts,
so `d` = 0.377 is the highest absolute detection gain of the eight carried countries; it is also in the
US $20M package and one of two whose arrivals CDC restricts to designated US airports.
*Local transmission:* 0.023 at +4, second-highest, driven by hazard volume rather than weak control
(R = 0.64, mid-range).

**Central African Republic — 0.021 at +4, third, and the largest single move of this round (×2.1).**
*Proximity — this is the news:* a **new seventh province, Sud Ubangi**, with **Bulu health zone on the
CAR border** (W1, W3). CAR's exposure was previously the Bas-Uélé forest frontier facing
Mbomou/Haut-Mbomou — remote, thinly populated, barely roaded. It now has a **second, independent border
segment whose frontier includes Zongo, directly opposite Bangui, CAR's capital of roughly a million
people** (W4). That is a qualitatively different kind of exposure: a national capital reachable by river
crossing. `C` goes 0.086 → 0.186 and CAR's allocation weight (0.456) is now **third of the nine and
ahead of Rwanda's for the first time in this series**.
*Porosity and preparedness:* SPAR C11 = 20, tied for the weakest PoE score in the set; `S` = 2.42, the
joint-highest porosity multiplier. CAR keeps its 1.25 uplift for the Obo mobile laboratory — a deployed
asset, but at the *Bas-Uélé* corridor, not the new one. It is **outside** the ECSA-HC programme,
**outside** the US package and **outside** the EC allocation. Its `dEff` (0.26) is the lowest of the nine
and less than half Rwanda's.
*The divergence, now wider than ever:* CAR is **third on raw hazard and third on detected importation,
but first on the local-to-imported ratio (0.468)** and its `local_transmission` +4 of **0.013** is the
third-highest in the set and within a factor of two of its own `imported_case`. **An importation into
CAR is the one most likely to be found late, as a cluster rather than as an index case**, and the
preparedness map has now passed it by three times while its exposure doubled. If any single number in
this forecast is too low, it is this one.

**Rwanda — 0.016 at +4, fourth, and it has slipped a rank.**
*Proximity:* North Kivu is an affected province (16/34) but the southernmost named zone is still
**Kayna**, in Lubero territory on the RN2, ~210 road-km from Goma — **and it has been for three weeks
across two DONs with no successor** (W1). South Kivu holds at 1/34. That is genuine evidence that Kayna
was an isolated introduction rather than the leading edge of a southward wave, and `C` half-reverts
0.128 → 0.120.
*Corridor:* by raw volume still the region's largest cross-border flow (Goma–Gisenyi, 20–50k
crossings/day) — but that figure is a **2019 web-sourced static estimate**, and the in-repo mobility
corpus, which measures only the Uganda corridor, says nothing about it in either direction. This is the
sharpest evidence-quality asymmetry in the table and it is worth a reader's attention.
*Countervailing:* the strongest control posture of the nine on paper (SPAR C11 = 67, documented
cross-border MoUs, inside ECSA-HC, a US $20M recipient), `d` = 0.579.
*Precedent:* Rwanda recorded **zero** importations across the entire 2018–20 Kivu outbreak despite Goma
itself reporting cases; and in 2024 its **own** Marburg outbreak reached Rubavu, the district facing
Goma, and exported nothing into DRC. The busiest corridor in the region has failed to carry a filovirus
in *both* directions inside two years. That is why Rwanda is at 0.016 and not challenging South Sudan.
*Detection:* high, so its `loc/imp` ratio (0.218) is the second-lowest — an importation would very likely
be caught.

**Republic of the Congo — 0.009 at +4, fifth, up 43% on geography.**
*Proximity:* two segments now. **Tshopo** (7/23 zones) contains Kisangani, the head of navigation on the
Congo River toward Kinshasa–Brazzaville; and **Sud Ubangi** faces RoC's Likouala downstream on the
Ubangi. Bulu is reported on the CAR-facing side, so the new RoC segment is weighted at 0.18× the CAR
segment. It carries the joint-largest `A_i` (0.025) because 72.4% of air passengers from the eastern DRC
airports end their journey inside DRC, primarily in Kinshasa — which is how a Brazzaville exposure would
switch on.
*Porosity and preparedness:* SPAR C11 = 33, "negligible" 2018–20 preparedness funding, and the
second-weakest control index of the nine (R = 1.38 → q = 0.32), so its **loc/imp ratio (0.425) is
second-highest**. Like CAR it is outside ECSA-HC and outside the US package: the two countries the
preparedness map keeps skipping are the same two whose control indices are weakest.

**Burundi — 0.009 at +4, sixth (0.00889 against RoC's 0.00910 unrounded).**
*Corridor:* Uvira–Gatumba carries dense daily trade traffic and Bujumbura sits ~20 km from the DRC
border. *Proximity:* South Kivu is affected but with **one** of 34 zones, still unnamed, and unchanged
for four rounds — enough to hold Burundi above the far countries, not enough to lift it.
*Porosity:* SPAR C11 = 20, the weakest PoE score in the set, and WHO Priority One in 2018–20.
*Detection:* inside ECSA-HC and a US $20M recipient, `d` = 0.285 — still under half Rwanda's, so its
loc/imp ratio (0.389) is fourth-highest.

**Angola 0.004 · Tanzania 0.004 · Zambia 0.003 at +4 — all on or near the floor.**
*Corridors:* Tanzania's DRC border is Lake Tanganyika (Kalemie–Kigoma boat traffic; 12 of 20 Kigoma PoEs
are unofficial, which is why its detection sits below its self-reported capacity). **Kasumbalesa and
Sakania** (Zambia) are high-volume trucking corridors — 500–700 trucks/day at Kasumbalesa — and are the
two crossings the ECSA-HC intervention names explicitly. Angola's Kasai/Kwango borders are porous
(C11 = 47). But **none of Tanganyika, Haut-Katanga, Kasaï or Kwango appears in WHO's affected-province
list**, and after this week's expansion the outbreak's second axis runs *north-west*, away from all
three. They rest on the floor and are held above zero mainly by the air term. That ECSA-HC's named
crossings are on the least-exposed border in this set remains worth noting: the programme is built
around trade volume, and trade volume is still not where this outbreak's risk is.

---

## 6. `ANY_NEIGHBOUR` — computation and the dependence assumption

**Assumption published: conditional independence given the control regime.** Within each regime `r` the
nine countries are independent, so the union intensity is the sum of the per-country intensities; the
shared regime then induces positive correlation between them. Formally

```
ANY(k) = Σ_r π_r · [ 1 − exp( − m_r · Eff(k) · Σ_i ρ_i ) ]
```

**Justification.** Strict independence across neighbours is not credible here: a westward or northward
shift of the front, a control collapse, or a regional surge would raise several countries together — and
the model already names that mechanism (the erosion and collapse regimes). Conditioning on the regime is
the minimal way to represent it with the structure in hand, and it is conservative in the right
direction (it lowers the aggregate rather than raising it).

| event | | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|
| `imported_case` | **published (regime-correlated)** | **0.065** | **0.124** | **0.173** | **0.216** |
| | strict independence over unrounded p_i | 0.065 | 0.126 | 0.178 | 0.227 |
| | bound `[max_i p_i , Σ_i p_i]` (published grid) | [0.036, 0.066] | [0.072, 0.133] | [0.102, 0.191] | [0.130, 0.245] |
| `local_transmission` | **published (regime-correlated)** | **0.023** | **0.046** | **0.066** | **0.083** |
| | strict independence over unrounded p_i | 0.023 | 0.046 | 0.067 | 0.085 |
| | bound `[max_i p_i , Σ_i p_i]` (published grid) | [0.009, 0.024] | [0.018, 0.048] | [0.027, 0.070] | [0.034, 0.087] |

The correlation-induced reduction at +4 is **0.011** on `imported_case` (0.227 → 0.216) and 0.002 on
`local_transmission`. **A reader who prefers strict independence should read 0.227 at +4.** The
specification's bound `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` holds at every horizon for both events; the
+1 `imported_case` row is the tightest (0.065 against a Σ of 0.066), because the 0.001 floor lifts three
of the small countries.

Worked, for `imported_case` +4:
```
Σ_i ρ_i = 1.05636e-4 ;  Λ = 1.05636e-4 × 1444.08 = 0.152547
  1 − e^(−Λ)  = 0.141480  × 0.78 = 0.110354
  1 − e^(−4Λ) = 0.456751  × 0.20 = 0.091350
  1 − e^(−8Λ) = 0.704882  × 0.02 = 0.014098
                        ANY     = 0.215802  → published 0.216
```

---

## 7. Leading indicators to watch

1. **Whether the north-west arm grows.** This replaces "whether the decline is real" as the top item.
   **Sud Ubangi at 1/16 health zones is a single data point 1,000 km from the epicentre.** A second
   Sud Ubangi zone — above all **Zongo** itself, or Libenge or Gemena — would be the most consequential
   single event for this forecast: it would take `C_CAR` well past 0.3 and make CAR a genuine rival to
   South Sudan. Conversely, if Bulu produces no successor in three weeks, `C_CAR` should half-revert the
   way `C_Rwanda` just did.
2. **Whether Dungu has onward chains.** Haut-Uélé 7/13 with a border zone is South Sudan's driver. An
   eighth Haut-Uélé zone, or any zone in Bas-Uélé's Ango/Bondo reach, takes `C_SS` past 0.32.
3. **The contact-tracing ratio.** ~30,000 of ~420,000 (7%) is the most alarming single number in this
   week's evidence (W3) and the sole justification for the erosion-weight increase. If the next DON
   reports it materially improved, the erosion weight should come back to 0.18 (−0.007 on ANY +4); if it
   is still under 10%, it should go to 0.25 (+0.016).
4. **Whether the isolation-load collapse is real.** 886 → 453 in four days after four weeks at 800–940
   is not an epidemiological time constant. If 09-27 onward stays in the 400s it is a genuine (and very
   good) signal; if it snaps back to 800+ it was a reporting change and this week's incidence figures
   should be re-read with suspicion. **This is the single in-repo item most likely to change the next
   round's source pressure.**
5. **Whether the decline continues.** The week ending 09-27 nowcasts to 380 from six of seven days, with
   only the low-reporting Sunday missing, so the estimate is unusually solid. Watch the 2026-09-27 and
   10-04 Sunday cumulatives. At −8%/week, ANY imported +4 falls toward 0.19 next round; a rebound into
   the 500s returns it to ~0.26.
6. **Uganda's feed.** Frozen for **63 days = 1.5 τ**. A resumed feed, even showing nothing new, resets
   the verification discount and raises `w_conserv` back toward 0.5 — worth **+0.16** on ANY +4 at the
   extreme (§9). A **new Uganda case** would resolve the top row to 1.0 and invalidate the phase-2
   calibration outright.
7. **Any confirmed case in any neighbour.** The first detected appearance anywhere sets
   `ANY_NEIGHBOUR imported_case` to 1.0 and moves the whole question to `local_transmission`. Given
   §4.5, the country most likely to *have* one already without it being detected remains **CAR**.
8. **Per-country preparedness assessments.** ECSA-HC's baseline readiness assessments and Africa CDC's
   preparedness checklist for the 11 highest-risk member states would replace the uniform 1.08 uplift and
   the hand-set readiness vector with sourced per-country inputs — still the most valuable thing that
   could arrive for this model's weakest parameters.
9. **Border measures in both directions.** WHO explicitly advises **against** travel and trade
   restrictions (W1) and Africa CDC recommends exit screening over bans. A closure *displaces* flow to
   less-monitored routes, which raises the undetected share while lowering the detected count — the two
   move the two events in opposite directions.
10. **Whether the in-repo mobility mirror is restored.** `data/raw/bdbv2026_mobility_data/` is described
    in detail by the in-repo README but is not in this checkout. Its 467×467 April Flowminder OD matrix
    and 71-month HDX relocation series would let the nine hand-set `C_i` numbers be replaced by a
    computed effective-distance kernel. That remains the largest available upgrade to this model — and
    it is now more valuable than ever, because the Sud Ubangi arm has made `C_CAR` and `C_RoC` the two
    most load-bearing hand-set numbers in the table.

---

## 8. Material revisions vs the 2026-09-22 prior

Because the frame changed, the two CSVs are not directly comparable row for row: Uganda moves from
source to target and Kenya leaves the set. Comparing the seven countries present in both, and the
aggregate:

| | 09-22 published | 09-29 published | note |
|---|---|---|---|
| ANY imported +4 | 0.23 | **0.216** | different target set (Uganda in, Kenya out) |
| South Sudan +4 | 0.10 | **0.049** | |
| Central African Republic +4 | 0.03 | **0.021** | |
| Rwanda +4 | 0.04 | **0.016** | |
| Burundi +4 | 0.02 | **0.009** | |
| Republic of the Congo +4 | 0.02 | **0.009** | |
| Tanzania / Angola +4 | 0.01 / 0.01 | **0.004 / 0.004** | |
| Zambia +4 | 0.01 | **0.003** | |
| Uganda +4 | (source; §6.1 scenario 0.47) | **0.130** | now a published target |
| Kenya +4 | 0.02 | *(removed — no DRC land border)* | |

**Decomposition of the fall for the eight carried countries** (South Sudan, −51%, as the example; the
others move by the same factors except where `C` changed):

| factor | multiplier on the +4 probability | why |
|---|---|---|
| κ re-derived over the enlarged target set (§4.7) | **×0.55** | the observed zero now covers Uganda too; Σ w·dEff 0.570 → 1.449 |
| source pressure fell (2,151 → 1,350 forward over 4 weeks) | **×0.63** | 572 → 475 realised; nowcast 380; V3 0.9765 → 0.9476 |
| lag convolution replaces the additive pipeline (§4.4) | **×0.88** | mass-conserving; the old pipeline over-counted by ~29% |
| event window runs from the cutoff, not the anchor (§2) | **×0.91** | 27 days rather than 30 |
| regime mean multiplier 1.68 → 1.74 | **×1.04** | contact-tracing shortfall |
| `C` revision (South Sudan only) | **×1.25** | Dungu |
| **net, South Sudan** | **≈ ×0.49** | 0.0973 → 0.0495 |

**The single most important thing to understand about this round** is that roughly half the fall in the
eight carried countries is **the frame change, not new evidence** — the calibration is now anchored on a
zero that covers the corridor which carries most of the hazard, so the same evidence implies a lower
scale per unit weight. The other half is real: three weeks of falling incidence, two consecutive +1
over-projections, and a stricter event window. **The one thing that moved *up* is geography**, and it
moved the *ranking*, not the aggregate: CAR doubles and overtakes Rwanda on hazard weight, South Sudan
gains 25%, and the aggregate rises by only 0.006 because κ re-normalises.

| # | Revision | Effect on ANY imp +4 |
|---|---|---|
| **V1** | **Frame (§2, §4.7).** `source_countries = DRC`; Uganda becomes a target and Kenya leaves. κ is re-derived over the enlarged base, phase-split at Uganda's last case. This is the prior's own §6.1 scenario, done properly | the dominant change; it is why the eight carried countries roughly halve |
| **V2** | **Day-of-week completion wins its third test (§4.1).** The 09-22 nowcast of 497 realised at **475** (V2 +4.6%, naive +4.8%); record 2–1. With a Saturday anchor only Sunday is missing, so the correction is worth −2.4% and is unusually well determined | −0.002 vs the naive pro-rate |
| **V3** | **Nine back-test points; two revised on fuller observation; the justification retired (§4.3).** The 09-15 point re-reads 1.186 (was 1.142); the new 09-22 point is **1.314**. Two consecutive over-projections of a decline. Weighted log-mean 0.1077 → V3 = **0.9476** (was 0.9765) | **−0.006** vs last round's factor |
| **V4** | **Geography: two new border health zones and a new province (§4.4), W1/W3/W4.** `C_SS` ×1.25 (Dungu, on the SS border), `C_CAR` +0.100 (Bulu, Sud Ubangi, facing Bangui — a doubling), `C_RoC` +0.018, `C_Rwanda` half-reverted to 0.120 on three weeks without a successor to Kayna | **+0.006** on the aggregate; **+116%** on CAR, **+25%** on South Sudan |
| **V5** | **Lag convolution replaces the additive pipeline (§4.4).** Mass-conserving; each source case contributes exactly once at a lag | **−0.026** |
| **V6** | **Erosion regime weight 0.18 → 0.20 (§4.6).** For the contact-tracing shortfall alone (~30,000 of ~420,000 contacts listed, W3), which is a control-quality signal not represented anywhere else. Geography is priced in `C_i`, incidence decline in the source term, so neither is double-counted here | **+0.007** |
| **V7** | **Uganda's parameters derived (§4.5).** `d` = 0.751 from its e-SPAR composite × a 1.10 readiness multiplier justified by realised performance × the ECSA uplift; `sv` = 0.85; `R` = 0.33 realised. The resulting `dEff` = 0.778 reproduces the prior's independently derived reference of 0.782 to **0.6%** | sets Uganda's row |

---

## 9. Key uncertainties

- **The model could not be executed.** See the runtime note. The 80 values are hand-computed from the
  documented method and every step is shown, but they have not been machine-verified. This is the
  largest *process* risk in this round, and the remedy is one command.
- **The frame change, not new evidence, is about half of the movement (§8).** A reader comparing this
  CSV with last week's without reading §4.7 will see a halving and infer a collapse in risk. That is not
  what happened. The correct statement is: *given that the zero-observation record now covers Uganda as
  well, the hazard scale per unit corridor weight is about half what the previous frame implied.*
- **κ's dependence on the verification weight is the single biggest numerical lever, and the range is
  very wide.** ANY imported +4 reads **0.169** at τ = 21 d, **0.216** published at τ = 42 d, **0.276** at
  τ = 84 d, **0.381** with no discount (a 50/50 blend), and **0.527** at `w_conserv = 1` — i.e. if one
  refuses *all* web evidence about the zero state after 2026-07-28 and prices Uganda only off its
  in-repo-verifiable 2,394-case window. **That last figure is the honest upper bound of this forecast**,
  and it is a factor of 2.4 above the published number. It exists because the repository contains no
  neighbour-country data at all after 2026-07-28, so the most important single input — "has anyone had a
  case?" — cannot be established in-repo.
- **The isolation-load collapse is uninterpretable with the data in hand, and it cuts both ways.** 886 →
  453 in four days is either genuine de-escalation (in which case the source projection is if anything
  too high) or a reporting/definition change (in which case the confirmed-case decline may be partly a
  surveillance artefact and the projection is too low). The two suspected-case count columns that would
  disambiguate have been frozen for 52–55 days. If it is a surveillance artefact, **every number here is
  too low**, because the hazard scales with true prevalence while the projection scales with reported
  incidence.
- **`C_CAR` = 0.186 rests on one health zone and one judgment about river traffic.** The two factors
  (0.25 relative corridor volume, 0.40 activity discount) are my own, informed by the geography (W3, W4)
  and by the in-repo Uganda-corridor scale, but there is **no measured volume for Zongo–Bangui anywhere
  in the evidence base** — the in-repo PoE vector measures the Uganda corridor and nothing else. A
  reader who thinks Zongo–Bangui carries half the Uganda corridor rather than a quarter should roughly
  double CAR's numbers; one who thinks Bulu is a remote zone far from Zongo should roughly halve them.
  This is the least-evidenced number in the table and it is now the third-largest.
- **Two consecutive over-projections mean the source model is fighting the data.** The damped fit
  deliberately flattens a decline; the decline is accelerating (−17%, then −20% on Mon–Sat). V3 corrects
  for this after the fact, but it corrects the *level*, not the *shape*. If the decline continues at
  −17%/week rather than the damped −8%, the +4 window is over-projected by ~15% and every number here is
  correspondingly high.
- **The lag kernels are structural priors with no local calibration.** Mean 9.45 d (import) and 25.55 d
  (local). Lengthening the import kernel to a 14-day mean raises ANY imported +4 to about 0.225, because
  longer lags reach back into the higher pre-anchor incidence; shortening it lowers it. Nothing in the
  evidence base pins them: the one realised importation sequence (Uganda, May–June) is in the repository
  only as weekly totals.
- **`local_transmission` may still be too low.** The 2014 precedent implies ~50% of introductions
  produced onward generations, against this model's 19–47% (`loc/imp` column, §4.8). If the neighbour
  that receives an importation is one of the weak-control trio — **CAR (0.468), Republic of the Congo
  (0.425), Burundi (0.389)** — the 2014 figure is the better guide and these values are roughly half
  what they should be.
- **The three-day blind gap.** The event window starts at the cutoff, so anything that happened on
  09-27, 09-28 or 09-29 before 01:00Z neither counts nor is visible. W2 (2026-09-28 17:05) covers most
  of it and reports nothing.
- **The published source-pressure figure has no uncertainty interval this round.** Previous rounds ran a
  4,000-replicate negative-binomial bootstrap and reported a ±18% 90% interval on the four-week source
  total; without code execution I could not run one. The ±25% sensitivity in §9's table
  (**0.170 / 0.258** on ANY imported +4) is the substitute and is deliberately wider.
- **Rounding still hides ordering.** Republic of the Congo and Burundi tie at 0.009 on `imported_case`
  +4 (unrounded 0.00910 vs 0.00889); Angola and Tanzania tie at 0.004 (0.004238 vs 0.004238 — they
  differ in the sixth decimal). Nine of eighty values sit on the 0.001 floor. The unrounded table in §5
  is the usable ordering, and it is **not** the same for the two events.
- **Structural priors, labelled as such, none derived from current-outbreak data:** the `A_i` air vector;
  the two lag kernels; the exponential verification-decay form and τ = 42 d; the three regime multipliers
  (×1, ×4, ×8) and their weights; `G_BASE` = 0.735; `K_DISP` = 0.18; the `det_score` component weights
  (0.25/0.45/0.30); `E_READY_UGANDA` = 1.10 and `sv_Uganda` = 0.85; the `S_i` map; `DAMP` = 0.93; V3's
  3-run half-life and half-strength shrinkage; the 0.001 reporting floor; and the four factors behind the
  `C` revisions.

### Sensitivity summary — `ANY_NEIGHBOUR imported_case` at +4

| variant | value |
|---|---|
| **published** | **0.216** |
| strict independence instead of regime-conditional | 0.227 |
| erosion weight 0.18 (the prior's) / 0.25 | 0.209 / 0.232 |
| V3 half-life 2 / 5 / unweighted | 0.214 / 0.218 / 0.220 |
| no V3 bias correction at all | 0.225 |
| source pressure −25% / +25% | 0.170 / 0.258 |
| flat at the nowcast rate (54.3/day) rather than the declining fit | 0.230 |
| import lag kernel mean 14 d rather than 9.45 d | ≈0.225 |
| τ = 21 d / τ = 84 d / no verification discount | 0.169 / 0.276 / 0.381 |
| **`w_conserv` = 1 (in-repo Uganda evidence only; the honest upper bound)** | **0.527** |
| no `C` revision (prior geography), at the published regime weights | 0.210 |

---

## 10. Self-check

Performed by re-deriving each expectation from the specification and from `data/processed/`, and by
re-checking the emitted CSV line by line against it.

- header matches the specified column list **exactly**; **80 data rows**; **8 rows per neighbour + 8
  `ANY_NEIGHBOUR`** ✔
- horizon dates re-derived by walking forward from `forecast_date` (2026-09-29, Tuesday) to the next four
  Sundays: **2026-10-04, 10-11, 10-18, 10-25**; `days_from_anchor` = **8 / 15 / 22 / 29** from
  2026-09-26 ✔
- anchor is the newest dated row on or before the cutoff carrying cumulative confirmed cases or deaths
  (2026-09-26 = 8,067 / 3,901); it is a Saturday; it precedes `forecast_date`; the cumulative series is
  monotone throughout ✔
- `forecast_date` = 2026-09-29, `anchor_date` = 2026-09-26 and `source_countries` = `DRC` on every row;
  every probability written to exactly 3 dp ✔
- country set is exactly the nine land neighbours plus the aggregate. **DRC, Democratic Republic of the
  Congo, Kenya, France, Germany, United States, Sudan, Malawi and Mozambique are all absent** as
  `neighbour_country` ✔
- every probability ∈ [0,1] and strictly interior — **no 0.000 and no 1.000 anywhere** ✔
- **non-decreasing across +1 → +4** for every neighbour and event, aggregate included ✔
- **`local_transmission ≤ imported_case`** at every neighbour × horizon (ties only where both sit on the
  0.001 floor) ✔
- **`max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)`** for both events at all four horizons — tightest at
  `imported_case` +1 (0.036 ≤ 0.065 ≤ 0.066) ✔
- in-repo evidence re-read independently: week ending 09-06 = 586, 09-13 = 572, **09-20 = 475**, partial
  week 09-21 → 09-26 = **334 over 6 days**; anchor 8,067 / 3,901; C(2026-06-21) = 1,048; Uganda last case
  2026-06-21 (100 d), series end 2026-07-28 (63 d stale), cumulative 20 = 15 imported + 5 local ✔
- external cross-checks: ECDC (W2, 2026-09-28) reports DRC 8,067 / 3,901, **matching the anchor row
  exactly**; WHO DON618 (W1) reports 7,890 / 3,799 as of 2026-09-23, **matching that in-repo row
  exactly** ✔
- **not verified:** the script has not been executed (see the runtime note). Everything above was checked
  by hand against the written CSV.
