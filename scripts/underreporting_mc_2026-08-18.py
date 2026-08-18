#!/usr/bin/env python3
"""
Ascertainment (underreporting) nowcast, 2026 Bundibugyo EVD outbreak.
forecast_date 2026-08-18.  PRESENT-STATE nowcast keyed to a per-country anchor_date.

Builds ONE Monte-Carlo distribution for the reporting rate rho = reported/true per
country x metric, then emits the three coherent monotone transforms:
    reporting_rate        = rho
    underreporting_rate   = 1 - rho
    underreporting_factor = 1 / rho

Outbreak figures are READ FROM data/processed/ only (nothing hard-coded).
Benchmarks are external, each cited in reasoning/2026-08-18_underreporting-full.md.
"""

import csv
import datetime as dt
import os

import numpy as np

SEED = 20260818
N = 400_000
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_CSV = os.path.join(REPO, "forecasts", "underreporting", "2026-08-18_full.csv")
DRC_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
UG_CSV = os.path.join(REPO, "data", "processed", "uganda",
                      "numerical_data_uganda_numerical_values.csv")

FORECAST_DATE = "2026-08-18"
ANCHOR = {"DRC": "2026-08-15", "Uganda": "2026-07-28"}

# SitRep-grid scrape transposed the deaths and recovered columns on these dates
# (n90/n91/n92); see underreporting_cfr_deconv_2026-08-18.py docstring note (b).
SWAPPED_DR = {"2026-08-12", "2026-08-13", "2026-08-14"}

rng = np.random.default_rng(SEED)


# --------------------------------------------------------------- read anchor values
def drc_anchor():
    """Latest monotone-valid cumulative confirmed cases/deaths/recoveries <= anchor."""
    best, run_max = None, 0.0
    with open(DRC_CSV) as fh:
        for r in csv.DictReader(fh):
            if not r.get("date") or not r["national_cumulative_confirmed_cases"]:
                continue
            if dt.date.fromisoformat(r["date"]) > dt.date.fromisoformat(ANCHOR["DRC"]):
                continue
            c = float(r["national_cumulative_confirmed_cases"])
            if c < 0.95 * run_max:            # 2026-08-06 SitRep-grid parse artefact
                continue
            run_max = max(run_max, c)
            D = float(r["national_cumulative_confirmed_deaths"] or "nan")
            R = float(r["national_cumulative_recovered_cases"] or "nan")
            if r["date"] in SWAPPED_DR:       # deaths/recovered transposed -> repair
                D, R = R, float("nan")
            best = (r["date"], c, D, R)
    return best


def ug_anchor():
    row = None
    with open(UG_CSV) as fh:
        for r in csv.DictReader(fh):
            if r["date"] <= ANCHOR["Uganda"]:
                row = r
    return row


d_date, DRC_C, DRC_D, DRC_R = drc_anchor()
ug = ug_anchor()
UG_C, UG_D = float(ug["cumulative_confirmed_cases"]), float(ug["cumulative_deaths"])
assert d_date == ANCHOR["DRC"], d_date
assert ug["date"] == ANCHOR["Uganda"], ug["date"]
print(f"DRC anchor  {d_date}: C={DRC_C:.0f} D={DRC_D:.0f} R={DRC_R:.0f} "
      f"(crude CFR {DRC_D / DRC_C:.4f})")
print(f"UGA anchor  {ug['date']}: C={UG_C:.0f} D={UG_D:.0f} "
      f"recoveries={ug['recoveries']} tested={ug['total_persons_tested']} "
      f"active_contacts={ug['active_contacts_under_follow_up']}")


# ------------------------------------------------------------------------- helpers
def beta_ms(mean, sd, n=N):
    v = sd**2
    assert v < mean * (1 - mean), "sd too large for this mean"
    k = mean * (1 - mean) / v - 1.0
    return rng.beta(mean * k, (1 - mean) * k, n)


def logit(p):
    return np.log(p / (1 - p))


def expit(x):
    return 1.0 / (1.0 + np.exp(-x))


def q(x):
    return {k: float(np.quantile(x, p))
            for k, p in (("lo90", .05), ("lo50", .25), ("median", .50),
                         ("hi50", .75), ("hi90", .95))}


def show(name, x):
    s = q(x)
    print(f"  {name:28s} med {s['median']:.3f}  50% [{s['lo50']:.3f},{s['hi50']:.3f}]"
          f"  90% [{s['lo90']:.3f},{s['hi90']:.3f}]")
    return s


# ================================================================== DRC
print("\nDRC")

# --- p_obs : delay-adjusted CFR among ASCERTAINED cases.
# scripts/underreporting_cfr_deconv_2026-08-18.py at anchor 2026-08-15 (C=4945 D=2325):
#   crude 0.4702 | Nishiura (u_T = 0.9296) 0.5058 | back-calc free delay: full 0.505 /
#   mature 0.522 / last-5wk 0.538 / last-3wk 0.531 | joint Poisson MLE at kappa_hat=0.535
#   -> 0.5058 (kappa 0.6/0.8/1.0 -> 0.525/0.586/0.646) | post-mortem mixture phi .2-.5 ->
#   .487-.498 | slow delays 0.558 | faster delays 0.490 | deaths-only LS 0.585.
#   Expanding-window cCFR: .508 (07-22) .489 (07-29) .490 (08-05) .505 (08-12) .506 (08-15)
#   -> plateau held for four weeks but the last two readings tick UP.
#   Raw incremental CFR is now TIGHT and HIGH across all windows: .556 (7d) .558 (14d)
#   .527 (21d) .536 (28d) -- last run these were .562/.506/.529/.532 (noisy).  The
#   cumulative cCFR (0.506) is the right centre for a CUMULATIVE undercount; the recent
#   incremental value (~0.54) pulls up.  Centre 0.515, logit-normal sd 0.222
#   -> 90% ~ [0.424, 0.605].
P_OBS_MED, P_OBS_SD_LOGIT = 0.515, 0.222
p_obs = expit(logit(P_OBS_MED) + rng.normal(0, P_OBS_SD_LOGIT, N))
show("p_obs (adj CFR, asc.)", p_obs)

# --- p_bench : CFR under complete ascertainment, from the two prior BDBV outbreaks
# Uganda 2007 (Wamala EID 2010;16(7)): 39 deaths / 116 confirmed+probable = 33.6%
# DRC 2012 Isiro (Kratz PLOS One 2015): 34 deaths / 62 (36 conf + 21 prob + 5 susp) = 54.8%
# pooled (39+34)/(116+62) = 73/178 = 0.410; shaded to 0.400 because those historical
# ledgers were themselves incomplete and enriched for fatal community (probable) cases,
# so the pooled value leans high.  sd 0.065 spans CEPI's stated 30-50% range.
# Both primary sources RE-VERIFIED this run.
p_bench = beta_ms(0.400, 0.065)
show("p_bench (BDBV CFR)", p_bench)

# --- D2 : death reporting rate = (confirmed / known) x (known / true)
# confirmed/known anchors:
#   DRC 2018-20 Zaire, modern & mature: 158 probable of 2299 deaths -> 0.931
#   Uganda 2007 BDBV: 17 deaths among 43 acute-confirmed (MacNeil) of 39 confirmed+
#     probable deaths (Wamala) -> 0.436
#   DRC 2012 Isiro BDBV: ETC-confirmed 9/18 + community-confirmed 4/18 = 13 of 34 -> 0.382
#   2026 sits near the modern anchor (standing INRB/INSP lab network, daily national
#   SitReps, post-mortem swabbing) but below it: a CONFIRMED-ONLY ledger that by the WHO
#   case definition excludes probable (unswabbed) deaths by construction, insecure/
#   M23-affected zones, and now the HIGHEST SUSTAINED CASE LOAD of the outbreak.
#   REVISED DOWN 0.870 -> 0.863 vs the 2026-08-11 run: last week's nudge up was justified
#   by "incidence decelerating (65.9/d) and isolation pipeline decompressing".  Both have
#   been falsified by the new rows -- the ledger now runs at 105.1 cases/day (7 d),
#   85.5/day (14 d), 83.1/day (21 d), i.e. re-accelerating, and the isolation /
#   investigation columns have gone dark after 08-11 / 08-05 so the decompression can no
#   longer be observed.  Not reverted in full to 0.860 because two genuine data-quality
#   improvements survive: recovery-column completeness kappa_hat rose 0.480 -> 0.535 and
#   the outcome-resolved share (D+R)/C rose 0.652 -> 0.680.
d_conf_known = beta_ms(0.863, 0.068)
# known/true: deaths that never generate ANY alert - concealed/unsafe burials, distrust,
#   insecure zones.  68% of DRC EVD deaths occur outside ETCs (WHO DON 2019-05-16) and
#   BDBV community deaths that escape testing are real deaths (Isiro probable CFR 93.8%).
#   No in-repo measurement exists -> deliberately wide.  Shaded 0.855 -> 0.850 and widened
#   0.073 -> 0.075: ~58 deaths/day into community burial/alert capacity is the heaviest
#   load yet, and the pipeline columns that would show strain have gone dark.
d_known_true = beta_ms(0.850, 0.075)
rho_d_drc = np.clip(
    expit(logit(np.clip(d_conf_known * d_known_true, 1e-6, 1 - 1e-6))
          + rng.normal(0, 0.10, N)), 1e-4, 0.99)
show("rho_d DRC", rho_d_drc)

# --- D1 : cases via the CFR identity  p_obs = (rho_d/rho_c) * p_true
# (Russell BMC Med 2020 uses the special case rho_d = 1: ascertainment = baseline/dCFR.)
rho_c_d1 = np.clip(rho_d_drc * p_bench / p_obs, 1e-4, 0.98)
show("D1 rho_c (CFR route)", rho_c_d1)

# --- D4 : analogue prior on EVD case reporting rate (external epidemics)
#   Gignoux EID 2015 capture-recapture, Montserrado 2014: 227 of 876 (CI 608-1143) -> 0.26
#     (cited as 0.33 by Dalziel); Meltzer/CDC correction factor 2.5 -> 0.40;
#   Dalziel PLoS NTD 2018: districts 0.27-0.68 in Oct-2014, ALL >= 0.83 by Mar-2015;
#     Scarpino (sequence-based) 0.83; PREVAIL JID 2022: 107/623 = 17% of symptomatic
#     contacts had unrecognised EVD -> ~0.83 ceiling even inside a followed cohort;
#   PLOS NTD 2019 DRC North Kivu modelling assumption 0.68-0.96.
#   HELD at 0.600 (not nudged further up).  Dalziel's maturation credit was already banked
#   last run and the response is now ~13 weeks old, but the co-justification -- falling
#   incidence -- has reversed, and Dalziel observed maturation alongside a DECLINING
#   epidemic.  sd widened 0.132 -> 0.135 for the loss of pipeline visibility.
rho_c_d4 = beta_ms(0.600, 0.135)
show("D4 rho_c (analogue)", rho_c_d4)

# non-circular cross-check: invert the CFR identity through the ANALOGUE prior
print(f"  [check] D4-implied rho_d = rho_c_D4 * p_obs/p_bench median "
      f"{np.median(np.clip(rho_c_d4 * p_obs / p_bench, 0, 1)):.3f} "
      f"vs D2 mechanistic build {np.median(rho_d_drc):.3f}")

# --- combine case signals on the logit scale + structural shock (D3 widening)
w1, w2 = 0.60, 0.40
lc = w1 * logit(np.clip(rho_c_d1, 1e-4, 0.98)) + w2 * logit(np.clip(rho_c_d4, 1e-4, 0.98))
rho_c_drc = np.clip(expit(lc + rng.normal(0, 0.18, N)), 1e-4, 0.97)
show("rho_c DRC (combined)", rho_c_drc)

print(f"  implied true cases  {DRC_C / np.median(rho_c_drc):7.0f} "
      f"(90% {DRC_C / np.quantile(rho_c_drc, .95):.0f}-{DRC_C / np.quantile(rho_c_drc, .05):.0f})"
      f"  vs {DRC_C:.0f} reported")
print(f"  implied true deaths {DRC_D / np.median(rho_d_drc):7.0f} "
      f"(90% {DRC_D / np.quantile(rho_d_drc, .95):.0f}-{DRC_D / np.quantile(rho_d_drc, .05):.0f})"
      f"  vs {DRC_D:.0f} reported")
print(f"  implied true crude CFR "
      f"{np.median((DRC_D / rho_d_drc) / (DRC_C / rho_c_drc)):.3f} "
      f"(reported crude {DRC_D / DRC_C:.3f})")

# ================================================================== Uganda
print("\nUganda")
# The CFR route gives NO evidence of case under-ascertainment: all 20 outcomes are
# resolved (18 recoveries + 2 deaths) so p_obs = 2/20 = 0.100, far BELOW p_bench 0.400.
# The estimate rests on surveillance-performance metrics, all in-repo:
#   594/604 alerts verified (98.3%); 821/831 contacts completed 21-day follow-up (98.8%);
#   0 active contacts; 0 current admissions; 2482 persons tested = 124 per confirmed case;
#   5465 travellers screened; and no new confirmed case since 2026-06-21 - 37 days before
#   the anchor and now 58 days before forecast_date.
# HELD essentially FLAT vs the 2026-08-11 run (0.875 -> 0.876 mean), with tails widened
# 0.085 -> 0.087.  Rationale for stopping the weekly ratchet: Uganda's undercount is a
# PERMANENT, MAY-JUNE-PHASE quantity (mild cases that never presented while transmission
# was live).  Elapsed time since the last case only bounds the probability of a large
# ONGOING undetected chain, and that was already largely bounded at the 42-day mark passed
# last run; 51 -> 58 days adds very little.  Against that small gain sit two new negatives:
# the dashboard has now been static for 21 days (metadata dashboard_updated_relative
# "Updated 21 days ago", up from "10 days ago"), so "no new cases" and "no new updates" are
# indistinguishable; and DRC-side importation pressure is at its highest yet (105 cases/day
# across a border with 2105 recorded inbound travellers).
rho_c_ug = beta_ms(0.876, 0.087)
show("rho_c Uganda", rho_c_ug)

# Deaths: outcome recording among KNOWN cases is complete, so missed deaths can only come
# from entirely missed cases, which are selected towards mild illness.
missed_cases = UG_C * (1.0 / np.clip(rho_c_ug, 1e-3, 1) - 1.0)
cfr_missed = beta_ms(0.20, 0.08)   # below the 0.40 BDBV benchmark: fatal cases alert
p_found = beta_ms(0.55, 0.15)      # post-mortem detection in a declared-outbreak district
missed_deaths = missed_cases * cfr_missed * (1.0 - p_found)
rho_d_ug = np.clip(UG_D / (UG_D + missed_deaths), 1e-4, 0.995)
show("rho_d Uganda", rho_d_ug)

print(f"  implied true cases  {UG_C / np.median(rho_c_ug):5.1f} "
      f"(90% {UG_C / np.quantile(rho_c_ug, .95):.1f}-{UG_C / np.quantile(rho_c_ug, .05):.1f})"
      f"  vs {UG_C:.0f} reported")
print(f"  implied true deaths {UG_D / np.median(rho_d_ug):5.1f} "
      f"(90% {UG_D / np.quantile(rho_d_ug, .95):.1f}-{UG_D / np.quantile(rho_d_ug, .05):.1f})"
      f"  vs {UG_D:.0f} reported")

# ================================================================== write CSV
rows = []
for country, metric, draws in (("DRC", "cases", rho_c_drc),
                               ("DRC", "deaths", rho_d_drc),
                               ("Uganda", "cases", rho_c_ug),
                               ("Uganda", "deaths", rho_d_ug)):
    s = q(draws)
    # round reporting_rate FIRST, then derive the other two from the ROUNDED values with
    # the tails flipped, so the three rows agree exactly at the printed precision.
    r = {k: round(v, 3) for k, v in s.items()}
    a = ANCHOR[country]
    rows.append([FORECAST_DATE, a, country, metric, "reporting_rate",
                 f"{r['median']:.3f}", f"{r['lo50']:.3f}", f"{r['hi50']:.3f}",
                 f"{r['lo90']:.3f}", f"{r['hi90']:.3f}"])
    rows.append([FORECAST_DATE, a, country, metric, "underreporting_rate",
                 f"{1 - r['median']:.3f}", f"{1 - r['hi50']:.3f}", f"{1 - r['lo50']:.3f}",
                 f"{1 - r['hi90']:.3f}", f"{1 - r['lo90']:.3f}"])
    rows.append([FORECAST_DATE, a, country, metric, "underreporting_factor",
                 f"{1 / r['median']:.2f}", f"{1 / r['hi50']:.2f}", f"{1 / r['lo50']:.2f}",
                 f"{1 / r['hi90']:.2f}", f"{1 / r['lo90']:.2f}"])

os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
with open(OUT_CSV, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["forecast_date", "anchor_date", "country", "metric", "quantity",
                "median", "lo50", "hi50", "lo90", "hi90"])
    w.writerows(rows)
print(f"\nwrote {OUT_CSV}  ({len(rows)} rows)")

# ------------------------------------------------------- sensitivity grid (reasoning)
print("\nsensitivity: combined DRC rho_c under alternative p_bench / p_obs / D4 means")
base_lc_d4 = logit(np.clip(rho_c_d4, 1e-4, 0.98))
shock = rng.normal(0, 0.18, N)
for pb in (0.30, 0.35, 0.40, 0.45, 0.50):
    d1 = np.clip(rho_d_drc * pb / p_obs, 1e-4, 0.98)
    v = np.clip(expit(w1 * logit(d1) + w2 * base_lc_d4 + shock), 1e-4, 0.97)
    print(f"  p_bench={pb:.2f} -> rho_c {np.median(v):.3f}  (D1 alone {np.median(d1):.3f})")
for po in (0.47, 0.515, 0.55, 0.60):
    pv = expit(logit(po) + rng.normal(0, P_OBS_SD_LOGIT, N))
    d1 = np.clip(rho_d_drc * p_bench / pv, 1e-4, 0.98)
    v = np.clip(expit(w1 * logit(d1) + w2 * base_lc_d4 + shock), 1e-4, 0.97)
    print(f"  p_obs={po:.3f}  -> rho_c {np.median(v):.3f}")
for m4 in (0.50, 0.60, 0.70):
    alt = beta_ms(m4, 0.135)
    v = np.clip(expit(w1 * logit(np.clip(rho_c_d1, 1e-4, .98))
                      + w2 * logit(np.clip(alt, 1e-4, .98)) + shock), 1e-4, 0.97)
    print(f"  D4 mean={m4:.2f} -> rho_c {np.median(v):.3f}")
