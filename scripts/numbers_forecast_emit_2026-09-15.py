#!/usr/bin/env python3
"""Emit forecasts/numbers/2026-09-15_full.csv from the simulation in sim.pkl.

Conventions
-----------
* cumulative rows: q05/q25/q50/q75/q95 straight from the Monte-Carlo marginals.
* new rows: q05/q25/q75/q95 from the marginals, but the MEDIAN is the successive
  difference of the median cumulative path, so that
  cumulative(+h) = anchor + sum_{j<=h} new(+j) holds exactly on the medians
  (medians of right-skewed increments do not sum to the median of their sum).
* Uganda floors (documented in the reasoning file, §7.3): weekly-new hi90 for
  cases and deaths, and cumulative-deaths hi90 at +1, are raised to the next
  integer above the anchor where the raw q95 equals the anchor, so no row
  presents zero upside.  Their exact exceedance probabilities are printed.
"""
import csv, math, os, pickle, datetime as dt

ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Full"
SCR = "/tmp/claude-0/-home-user-Ebola-Forecast-Claude-Numbers-Full/536c837f-0427-5a88-bcc7-3d642fab9a13/scratchpad/sim.pkl"
S = pickle.load(open(SCR, "rb"))
FD = "2026-09-15"
HORIZ = ["2026-09-20", "2026-09-27", "2026-10-04", "2026-10-11"]
D = lambda s: dt.date.fromisoformat(s)

def q(v, p):
    v = sorted(v); i = p * (len(v) - 1)
    lo, hi = int(math.floor(i)), int(math.ceil(i))
    return v[lo] + (v[hi] - v[lo]) * (i - lo)
def pge(v, x): return sum(1 for y in v if y >= x) / len(v)
R = lambda x: int(round(x))

rows = []
def emit(anchor, dfa, country, metric, typ, h, hd, med, lo50, hi50, lo90, hi90):
    v = [R(med), R(lo50), R(hi50), R(lo90), R(hi90)]
    v = [max(0, x) for x in v]
    assert v[3] <= v[1] <= v[0] <= v[2] <= v[4], (country, metric, typ, h, v)
    rows.append([FD, anchor, dfa, country, metric, typ, h, hd] + v)

# ------------------------------------------------------------------- DRC ----
A = S["A_DRC"]; C0, D0 = S["C0"], S["D0"]
cumC_med = [R(q(S["cumC"][i], .5)) for i in range(4)]
cumD_med = [R(q(S["cumD"][i], .5)) for i in range(4)]
newC_med = [cumC_med[0] - C0] + [cumC_med[i] - cumC_med[i - 1] for i in range(1, 4)]
newD_med = [cumD_med[0] - D0] + [cumD_med[i] - cumD_med[i - 1] for i in range(1, 4)]
print("DRC new medians (additive):", newC_med, newD_med)
print("DRC cum medians:", cumC_med, cumD_med)
for i in range(4):
    dfa = (D(HORIZ[i]) - D(A)).days
    hh = f"+{i+1}"
    emit(A, dfa, "DRC", "cases", "new", hh, HORIZ[i], newC_med[i],
         q(S["newC"][i], .25), q(S["newC"][i], .75), q(S["newC"][i], .05), q(S["newC"][i], .95))
    emit(A, dfa, "DRC", "cases", "cumulative", hh, HORIZ[i], cumC_med[i],
         q(S["cumC"][i], .25), q(S["cumC"][i], .75), q(S["cumC"][i], .05), q(S["cumC"][i], .95))
    emit(A, dfa, "DRC", "deaths", "new", hh, HORIZ[i], newD_med[i],
         q(S["newD"][i], .25), q(S["newD"][i], .75), q(S["newD"][i], .05), q(S["newD"][i], .95))
    emit(A, dfa, "DRC", "deaths", "cumulative", hh, HORIZ[i], cumD_med[i],
         q(S["cumD"][i], .25), q(S["cumD"][i], .75), q(S["cumD"][i], .05), q(S["cumD"][i], .95))

# ---------------------------------------------------------------- Uganda ----
AU = S["A_UG"]; UC0, UD0 = S["UC0"], S["UD0"]
print("\nUganda exceedance probabilities used to set the bounds:")
for i in range(4):
    print(f"  +{i+1}: P(new case>=1)={pge(S['unewC'][i],1):.4f} P(new death>=1)={pge(S['unewD'][i],1):.4f} "
          f"P(cum cases>=21)={pge(S['ucumC'][i],21):.4f} P(>=22)={pge(S['ucumC'][i],22):.4f} "
          f"P(>=23)={pge(S['ucumC'][i],23):.4f} P(>=24)={pge(S['ucumC'][i],24):.4f} "
          f"P(cum deaths>=3)={pge(S['ucumD'][i],3):.4f} P(>=4)={pge(S['ucumD'][i],4):.4f}")
for i in range(4):
    dfa = (D(HORIZ[i]) - D(AU)).days
    hh = f"+{i+1}"
    # cases
    nc_hi90 = max(1, R(q(S["unewC"][i], .95)))                       # floor 1
    emit(AU, dfa, "Uganda", "cases", "new", hh, HORIZ[i],
         q(S["unewC"][i], .5), q(S["unewC"][i], .25), q(S["unewC"][i], .75), q(S["unewC"][i], .05), nc_hi90)
    emit(AU, dfa, "Uganda", "cases", "cumulative", hh, HORIZ[i],
         q(S["ucumC"][i], .5), q(S["ucumC"][i], .25), q(S["ucumC"][i], .75),
         q(S["ucumC"][i], .05), q(S["ucumC"][i], .95))
    # deaths
    nd_hi90 = max(1, R(q(S["unewD"][i], .95)))                       # floor 1
    cd_hi90 = max(UD0 + 1, R(q(S["ucumD"][i], .95)))                 # floor anchor+1
    emit(AU, dfa, "Uganda", "deaths", "new", hh, HORIZ[i],
         q(S["unewD"][i], .5), q(S["unewD"][i], .25), q(S["unewD"][i], .75), q(S["unewD"][i], .05), nd_hi90)
    emit(AU, dfa, "Uganda", "deaths", "cumulative", hh, HORIZ[i],
         q(S["ucumD"][i], .5), q(S["ucumD"][i], .25), q(S["ucumD"][i], .75),
         q(S["ucumD"][i], .05), cd_hi90)

# ------------------------------------------------------------------ write ---
out = os.path.join(ROOT, "forecasts/numbers", f"{FD}_full.csv")
base = out
n = 1
while os.path.exists(out):
    n += 1
    out = base.replace("_full.csv", f"_full_v{n}.csv")
os.makedirs(os.path.dirname(out), exist_ok=True)
HDR = ["forecast_date","anchor_date","days_from_anchor","country","metric","type",
       "horizon","horizon_date","median","lo50","hi50","lo90","hi90"]
# keep the row order of the 2026-09-08 file: country, then metric, then type, then horizon
order = {("DRC","cases","new"):0, ("DRC","cases","cumulative"):1,
         ("DRC","deaths","new"):2, ("DRC","deaths","cumulative"):3,
         ("Uganda","cases","new"):4, ("Uganda","cases","cumulative"):5,
         ("Uganda","deaths","new"):6, ("Uganda","deaths","cumulative"):7}
rows.sort(key=lambda r: (order[(r[3], r[4], r[5])], r[6]))
with open(out, "w", newline="") as f:
    w = csv.writer(f); w.writerow(HDR); w.writerows(rows)
print(f"\nwrote {out}  ({len(rows)} rows)")
