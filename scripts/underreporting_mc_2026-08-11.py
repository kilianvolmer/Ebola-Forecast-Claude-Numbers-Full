#!/usr/bin/env python3
"""
Ascertainment (underreporting) nowcast, 2026 Bundibugyo EVD outbreak.
forecast_date 2026-08-11.  PRESENT-STATE nowcast keyed to a per-country anchor_date.

Builds ONE Monte-Carlo distribution for the reporting rate rho = reported/true per
country x metric, then emits the three coherent monotone transforms:
    reporting_rate        = rho
    underreporting_rate   = 1 - rho
    underreporting_factor = 1 / rho

Outbreak figures are READ FROM data/processed/ only (nothing hard-coded).
Benchmarks are external, each cited in reasoning/2026-08-11_underreporting-full.md.
"""

import csv
import datetime as dt
import os

import numpy as np

SEED = 20260811
N = 400_000
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_CSV = os.path.join(REPO, "forecasts", "underreporting", "2026-08-11_full.csv")
DRC_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
UG_CSV = os.path.join(REPO, "data", "processed", "uganda",
                      "numerical_data_uganda_numerical_values.csv")

FORECAST_DATE = "2026-08-11"
ANCHOR = {"DRC": "2026-08-08", "Uganda": "2026-07-28"}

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
            best = (r["date"], c, float(r["national_cumulative_confirmed_deaths"]),
                    float(r["national_cumulative_recovered_cases"] or "nan"))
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
# scripts/underreporting_cfr_deconv_2026-08-11.py at anchor 2026-08-08:
#   Nishiura (u_T = 0.935) 0.487 | back-calc free delay: full 0.492 / mature 0.512 /
#   last-5wk 0.533 | joint Poisson MLE at kappa_hat = 0.480 -> 0.487
#   (kappa 0.6/0.8/1.0 -> 0.524/0.588/0.650) | post-mortem mixture phi .2-.5 -> .470-.480
#   | slow delays 0.532 | faster delays 0.472.
#   Expanding-window cCFR has PLATEAUED: .508 (07-22) .489 (07-29) .490 (08-05) .487 (08-08)
# Centre 0.508, logit-normal sd 0.222 -> 90% ~ [0.418, 0.598].
P_OBS_MED, P_OBS_SD_LOGIT = 0.508, 0.222
p_obs = expit(logit(P_OBS_MED) + rng.normal(0, P_OBS_SD_LOGIT, N))
show("p_obs (adj CFR, asc.)", p_obs)

# --- p_bench : CFR under complete ascertainment, from the two prior BDBV outbreaks
# Uganda 2007 (Wamala EID 2010;16(7)): 39 deaths / 116 confirmed+probable = 33.6%
# DRC 2012 Isiro (Kratz PLOS One 2015): 34 deaths / 62 (36 conf + 21 prob + 5 susp) = 54.8%
# pooled (39+34)/(116+62) = 73/178 = 0.410; shaded to 0.400 because those historical
# ledgers were themselves incomplete and enriched for fatal community (probable) cases,
# so the pooled value leans high.  sd 0.065 spans CEPI's stated 30-50% range.
p_bench = beta_ms(0.400, 0.065)
show("p_bench (BDBV CFR)", p_bench)

# --- D2 : death reporting rate = (confirmed / known) x (known / true)
# confirmed/known anchors:
#   DRC 2018-20 Zaire, modern & mature: 158 probable of 2299 deaths -> 0.931
#   Uganda 2007 BDBV: 17 deaths among 43 acute-confirmed (MacNeil) of 39 confirmed+
#     probable deaths (Wamala) -> 0.436
#   DRC 2012 Isiro BDBV: ETC-confirmed 9/18 + community-confirmed 4/18 = 13 of 34 -> 0.382
#   2026 sits near the modern anchor (standing INRB/INSP lab network, daily national
#   SitReps, post-mortem swabbing, ~3.6 pending investigations per confirmed case) but
#   below it: ~66-72 confirmed cases/day vs ~5/day in 2018-20, insecure/M23-affected zones,
#   and a CONFIRMED-ONLY ledger that by the WHO case definition excludes probable
#   (unswabbed) deaths by construction.  Nudged up 0.860 -> 0.870 vs the 2026-08-04 run:
#   incidence is decelerating (65.9/d over 7 d vs 88.8/d over 21 d) and the isolation
#   pipeline is decompressing (773 on 07-25 -> 674 on 08-04 -> 595 on 08-08).
d_conf_known = beta_ms(0.870, 0.068)
# known/true: deaths that never generate ANY alert - concealed/unsafe burials, distrust,
#   insecure zones.  68% of DRC EVD deaths occur outside ETCs (WHO DON 2019-05-16) and
#   BDBV community deaths that escape testing are real deaths (Isiro probable CFR 93.8%).
#   No in-repo measurement exists -> deliberately wide.
d_known_true = beta_ms(0.855, 0.073)
rho_d_drc = np.clip(
    expit(logit(np.clip(d_conf_known * d_known_true, 1e-6, 1 - 1e-6))
          + rng.normal(0, 0.10, N)), 1e-4, 0.99)
show("rho_d DRC", rho_d_drc)

# --- D1 : cases via the CFR identity  p_obs = (rho_d/rho_c) * p_true
rho_c_d1 = np.clip(rho_d_drc * p_bench / p_obs, 1e-4, 0.98)
show("D1 rho_c (CFR route)", rho_c_d1)

# --- D4 : analogue prior on EVD case reporting rate (external epidemics)
#   Gignoux EID 2015 capture-recapture, Montserrado 2014: 227 of 876 (CI 608-1143) -> 0.26
#     (cited as 0.33 by Dalziel); Meltzer/CDC correction factor 2.5 -> 0.40;
#   Dalziel PLoS NTD 2018: districts 0.27-0.68 in Oct-2014, ALL >= 0.83 by Mar-2015;
#     Scarpino (sequence-based) 0.83; PREVAIL JID 2022: 107/623 = 17% of symptomatic
#     contacts had unrecognised EVD -> ~0.83 ceiling even inside a followed cohort;
#   PLOS NTD 2019 DRC North Kivu modelling assumption 0.68-0.96.
#   DRC 2026 is pulled UP from the West-Africa early-epidemic mass (standing surveillance,
#   daily national SitReps, a 14 673-strong investigation pipeline, and Dalziel's
#   maturation effect now that the response is ~12 weeks old and incidence is falling)
#   but DOWN from the DRC-2018-19 range (~13x the daily case load, insecure zones).
#   Nudged 0.585 -> 0.600 for the maturation/deceleration evidence.
rho_c_d4 = beta_ms(0.600, 0.132)
show("D4 rho_c (analogue)", rho_c_d4)

# non-circular cross-check: invert the CFR identity through the ANALOGUE prior
print(f"  [check] D4-implied rho_d = rho_c_D4 * p_obs/p_bench median "
      f"{np.median(np.clip(rho_c_d4 * p_obs / p_bench, 0, 1)):.3f} "
      f"vs D2 mechanistic build {np.median(rho_d_drc):.3f}")

# --- combine case signals on the logit scale + structural shock (D3/D5 widening)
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
#   the anchor and 51 days before forecast_date, i.e. past the 42-day (2 incubation
#   period) mark with no resurgence, which is positive evidence against a smouldering
#   undetected chain (~3 serial intervals have elapsed).
# Residual risk: mild/self-resolving cases never presenting; unascertained importations
# (2105 inbound / 1714 outbound travellers) from a setting whose own case ascertainment is
# only ~0.6; PREVAIL's ~0.83 ceiling; and a dashboard frozen since 2026-07-21.
rho_c_ug = beta_ms(0.875, 0.085)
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
