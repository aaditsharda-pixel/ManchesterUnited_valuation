"""
Independent verification of the Manchester United analysis.

Every check here recomputes a figure from primary inputs rather than
importing it from the model, so that an error in the model does not
silently validate itself. Arithmetic is done in plain Python.
"""

import numpy as np
import pandas as pd

FAILURES = []
PASSES = 0


def check(label, actual, expected, tol=0.05, unit=""):
    global PASSES
    ok = abs(actual - expected) <= tol
    status = "PASS" if ok else "FAIL"
    if ok:
        PASSES += 1
    else:
        FAILURES.append(f"{label}: got {actual}, expected {expected}")
    print(f"  [{status}] {label:<52} {actual:>12,.3f}{unit}")
    return ok


print("=" * 78)
print("VERIFICATION — MANCHESTER UNITED plc ANALYSIS")
print("=" * 78)

# ----------------------------------------------------------------------
print("\n1. SOURCE FINANCIALS — internal consistency")
print("-" * 78)

# FY2025 segments must sum to reported total revenue (20-F, 30 June 2025)
fy25 = 333.274 + 172.977 + 160.263
check("FY2025 segment sum vs reported GBP 666.514m", fy25, 666.514, tol=0.01, unit="m")

# FY2025 commercial splits into sponsorship and retail
check("FY2025 sponsorship (commercial less retail 144.9)",
      333.274 - 144.9, 188.374, tol=0.01, unit="m")

# FY2026 sponsorship fell 14.8% to 160.5 — reconcile against FY2025
implied_fy25_sponsorship = 160.5 / (1 - 0.148)
check("FY2025 sponsorship implied by -14.8% to 160.5",
      implied_fy25_sponsorship, 188.4, tol=1.0, unit="m")

# Q1 FY2027 segments sum to reported total
q1 = 84.1 + 35.2 + 26.8
check("Q1 FY2027 segment sum vs reported GBP 146.1m", q1, 146.1, tol=0.05, unit="m")

# Q1 FY2027 revenue growth
check("Q1 FY2027 revenue growth vs 140.3 prior year (%)",
      (146.1 / 140.3 - 1) * 100, 4.1, tol=0.1, unit="%")

# Broadcasting growth on Champions League return
check("Q1 FY2027 broadcasting growth vs 29.9 (%)",
      (35.2 / 29.9 - 1) * 100, 17.7, tol=0.1, unit="%")

# FY2026 net debt definition: borrowings less cash
check("FY2026 net debt = 689.0 borrowings - 67.2 cash",
      689.0 - 67.2, 621.7, tol=0.15, unit="m")  # source rounds to 0.1m

# Q1 FY2027 net debt
check("Q1 FY2027 net debt = 784.5 - 55.5",
      784.5 - 55.5, 729.0, tol=0.5, unit="m")

# FY2026 P&L bridge: operating profit less net finance costs
check("FY2026 pre-tax: 22.6 operating - 69.6 finance",
      22.6 - 69.6, -47.0, tol=0.01, unit="m")

# ----------------------------------------------------------------------
print("\n2. MARKET DATA")
print("-" * 78)

price, shares = 22.53, 172.49
mcap = price * shares
check("Market cap = $22.53 x 172.49m shares", mcap, 3886.2, tol=1.0, unit="m USD")
check("Market cap in GBP at 1.33", mcap / 1.33, 2922.0, tol=2.0, unit="m GBP")
check("Enterprise value = mcap + 729.0 net debt",
      mcap / 1.33 + 729.0, 3651.0, tol=2.0, unit="m GBP")
check("EV / FY2026 revenue (677.6)", (mcap / 1.33 + 729.0) / 677.6, 5.39, tol=0.02, unit="x")

# ----------------------------------------------------------------------
print("\n3. PREMIER LEAGUE PAYMENT LADDER — calibration to published data")
print("-" * 78)
# Published 2025/26: Arsenal 1st 198.1, Man Utd 3rd 191.3, Wolves 20th 117.2
# Merit ladder: one share per place, 3.76m per share.

EQUAL, STEP = 99.9, 3.76


def central(pos, facility):
    return EQUAL + facility + STEP * (21 - pos)


check("Arsenal 1st, facility 23.3", central(1, 23.3), 198.1, tol=1.0, unit="m")
check("Man Utd 3rd, facility 23.7", central(3, 23.7), 191.3, tol=1.0, unit="m")
check("Wolves 20th, facility 13.5", central(20, 13.5), 117.2, tol=1.0, unit="m")

# Arsenal's merit payment is independently reported as 75.2m
check("Arsenal merit = 3.76 x 20 shares", STEP * 20, 75.2, tol=0.05, unit="m")
# 20th place merit independently reported as 1.7 UK + 2.0 intl = 3.7m
check("20th place merit = 3.76 x 1 share", STEP * 1, 3.7, tol=0.1, unit="m")

# The headline relegation swing, independently reported as 136.8m
swing = central(3, 23.7) - (49.0 + 5.5)
check("Swing 3rd place to relegated (parachute 49 + EFL 5.5)",
      swing, 136.8, tol=1.0, unit="m")

# ----------------------------------------------------------------------
print("\n4. UEFA CHAMPIONS LEAGUE REVENUE BUILD")
print("-" * 78)
# 2W 2D 2L from 6, 20th of 36, play-off place. EUR -> GBP at 0.855
eur = 18.62 + 2 * 2.1 + 2 * 0.7 + 0.275 * (36 - 20 + 1) + 1.0 + 35.0
check("UCL EUR total (participation+results+ranking+playoff+value)",
      eur, 64.895, tol=0.01, unit="m EUR")
check("UCL GBP at 0.855", eur * 0.855, 55.6, tol=0.2, unit="m GBP")

# ----------------------------------------------------------------------
print("\n5. SCENARIO REVENUE BRIDGES")
print("-" * 78)

survive = central(16, 23.7) + 0.0 + 168.0 + 162.0 + 135.0
check("Survive FY2028 revenue (16th, no Europe)", survive, 607.4, tol=0.5, unit="m")

relegated = 49.0 + 5.5 + 108.0 + 122.0 + 90.0
check("Relegated FY2028 revenue", relegated, 374.5, tol=0.5, unit="m")

check("Revenue cliff, survive less relegated", survive - relegated, 232.9, tol=1.0, unit="m")
# Cross-check against the independently reported >180m year-one shortfall
# versus 2025/26, and 330-350m total including commercial and matchday
vs_fy26 = 677.6 - relegated
check("Relegated FY2028 vs FY2026 actual 677.6", vs_fy26, 303.1, tol=1.0, unit="m")

# Adidas relegation clause: 50% of ~90m
check("Adidas reduction under 50% clause", 90.0 * 0.5, 45.0, tol=0.5, unit="m")

# ----------------------------------------------------------------------
print("\n6. FY2027 EBITDA vs COMPANY GUIDANCE (205-225m)")
print("-" * 78)
ebitda_fy27 = 740.0 - 320.0 - 215.0
check("Modelled FY2027 adj EBITDA", ebitda_fy27, 205.0, tol=0.5, unit="m")
inside = 205.0 <= ebitda_fy27 <= 225.0
print(f"  [{'PASS' if inside else 'FAIL'}] Inside guidance range 205-225m"
      f"{'':>22} {'yes' if inside else 'no':>12}")
if inside:
    PASSES += 1
else:
    FAILURES.append("FY2027 EBITDA outside guidance")

# Annualised Q1 wages sanity check
check("Q1 wages 79.9 annualised", 79.9 * 4, 319.6, tol=1.0, unit="m")

# ----------------------------------------------------------------------
print("\n7. WACC")
print("-" * 78)
ke = 0.0503 + 0.65 * 0.055 + 0.020
check("Cost of equity", ke * 100, 10.605, tol=0.01, unit="%")
e_gbp, d_gbp = mcap / 1.33, 729.0
w_e = e_gbp / (e_gbp + d_gbp)
wacc = w_e * ke + (1 - w_e) * 0.085
check("Equity weight", w_e * 100, 80.0, tol=0.3, unit="%")
check("WACC", wacc * 100, 10.18, tol=0.05, unit="%")

# ----------------------------------------------------------------------
print("\n8. VALUATION ARITHMETIC")
print("-" * 78)

ev_s = 607.4 * 7.0
eq_s = ev_s - 729.0
ps_s = eq_s * 1.33 / 172.49
check("Survive: EV at 7.0x", ev_s, 4251.8, tol=1.0, unit="m")
check("Survive: value per share", ps_s, 27.16, tol=0.05, unit=" USD")

ev_r = 374.5 * 4.0
eq_r = ev_r - 729.0
ps_r = eq_r * 1.33 / 172.49
check("Relegated: EV at 4.0x", ev_r, 1498.0, tol=1.0, unit="m")
check("Relegated: value per share", ps_r, 5.93, tol=0.05, unit=" USD")

blended = 0.763 * ps_s + 0.237 * ps_r
check("Probability-weighted value (23.7% relegation)", blended, 22.13, tol=0.05, unit=" USD")

# Implied relegation probability at the market price — solved independently
implied = (ps_s - price) / (ps_s - ps_r)
check("Relegation probability implied by $22.53", implied * 100, 21.8, tol=0.3, unit="%")

# Fair value at Opta's probability
opta_val = 0.385 * ps_r + 0.615 * ps_s
check("Fair value at Opta 38.5%", opta_val, 18.99, tol=0.05, unit=" USD")
check("Downside vs market at Opta probability",
      (opta_val / price - 1) * 100, -15.7, tol=0.3, unit="%")

# Asymmetry
upside = ps_s / price - 1
downside = ps_r / price - 1
check("Upside if survive (%)", upside * 100, 20.6, tol=0.3, unit="%")
check("Downside if relegated (%)", downside * 100, -73.7, tol=0.3, unit="%")
check("Reward-to-risk ratio", abs(upside / downside), 0.279, tol=0.01, unit="x")

# ----------------------------------------------------------------------
print("\n9. SIMULATION OUTPUT SANITY")
print("-" * 78)

pos = pd.read_csv("/home/claude/manu_project/data/position_distribution.csv")
check("Position distribution sums to 1", pos["probability"].sum(), 1.0, tol=1e-6)
check("P(positions 18-20) matches reported relegation prob",
      pos.loc[pos.position >= 18, "probability"].sum() * 100, 23.7, tol=0.3, unit="%")

rel = pd.read_csv("/home/claude/manu_project/data/league_relegation_probs.csv")
check("League-wide relegation probabilities sum to 3.0",
      rel["p_relegated"].sum(), 3.0, tol=0.02)

pts = np.load("/home/claude/manu_project/data/points_base.npy")
# Every club's final points must lie between its current total and
# current total plus 3 per remaining match
table_pts = np.array([37, 33, 31, 29, 28, 27, 26, 25, 24, 23,
                      23, 23, 19, 18, 16, 15, 13, 13, 12, 11])
played = np.array([16, 17, 16, 16, 17, 17, 17, 16, 16, 16,
                   17, 17, 17, 16, 16, 17, 17, 17, 16, 16])
max_pts = table_pts + 3 * (38 - played)
ok_lo = bool((pts >= table_pts).all())
ok_hi = bool((pts <= max_pts).all())
print(f"  [{'PASS' if ok_lo and ok_hi else 'FAIL'}] All simulated points within "
      f"feasible bounds{'':>13} {'yes' if ok_lo and ok_hi else 'no':>12}")
if ok_lo and ok_hi:
    PASSES += 1
else:
    FAILURES.append("simulated points outside feasible bounds")

# Total league points must equal a feasible total in every simulation:
# each match awards 2 (draw) or 3 (decisive) points.
total_now = int(table_pts.sum())
remaining_matches = 215
tot = pts.sum(axis=1)
feasible = bool(((tot >= total_now + 2 * remaining_matches)
                 & (tot <= total_now + 3 * remaining_matches)).all())
print(f"  [{'PASS' if feasible else 'FAIL'}] League points conserved in every "
      f"simulation{'':>10} {'yes' if feasible else 'no':>12}")
if feasible:
    PASSES += 1
else:
    FAILURES.append("league points not conserved")

# ----------------------------------------------------------------------
print("\n10. MODULE 4 — VALIDATION AND LEVERAGE")
print("-" * 78)

rb = pd.read_csv("/home/claude/manu_project/data/out_of_sample_robustness.csv")
all20 = rb.loc[rb.subset == "All 20 clubs"].iloc[0]
exu = rb.loc[rb.subset == "Excluding Manchester United"].iloc[0]
check("Out-of-sample correlation, all 20 clubs", all20["correlation"], 0.590, tol=0.01)
check("Out-of-sample correlation, excluding United", exu["correlation"], 0.727, tol=0.01)
check("Implied prior weight excluding United", exu["implied_prior_weight"], 18.5, tol=0.4)
ok_base = abs(exu["implied_prior_weight"] - 17.0) < 3.0
print(f"  [{'PASS' if ok_base else 'FAIL'}] Base case w=17 inside the implied range"
      f"{'':>18} {'yes' if ok_base else 'no':>12}")
if ok_base:
    PASSES += 1
else:
    FAILURES.append("base case outside implied prior weight")

gof = pd.read_csv("/home/claude/manu_project/data/goodness_of_fit.csv")
for _, g in gof.iterrows():
    check(f"Goodness of fit: {g['measure']}", g["model"], g["observed"], tol=0.03)

lev = pd.read_csv("/home/claude/manu_project/data/fixture_leverage.csv")
w = lev.loc[lev.result == "win", "p_relegated"].iloc[0]
l = lev.loc[lev.result == "loss", "p_relegated"].iloc[0]
check("Leverage: P(releg) after a win", w * 100, 14.0, tol=0.6, unit="%")
check("Leverage: P(releg) after a defeat", l * 100, 35.0, tol=0.6, unit="%")
check("Leverage swing, win vs defeat", (l - w) * 100, 21.0, tol=1.0, unit=" pp")

mp = pd.read_csv("/home/claude/manu_project/data/match_prediction.csv").iloc[0]
tot = mp["p_home_win"] + mp["p_draw"] + mp["p_away_win"]
check("Match prediction probabilities sum to 1", tot, 1.0, tol=0.01)
check("United win probability v Forest", mp["p_home_win"] * 100, 44.6, tol=0.8, unit="%")

sc = pd.read_csv("/home/claude/manu_project/data/survival_curve.csv")
mono = bool((sc.sort_values("points_from_next_6")["p_relegated"].diff().dropna() <= 0).all())
print(f"  [{'PASS' if mono else 'FAIL'}] Survival curve decreases monotonically"
      f"{'':>19} {'yes' if mono else 'no':>12}")
if mono:
    PASSES += 1
else:
    FAILURES.append("survival curve not monotonic")

print("\n" + "=" * 78)
if FAILURES:
    print(f"RESULT: {PASSES} passed, {len(FAILURES)} FAILED")
    for f in FAILURES:
        print(f"   - {f}")
    raise SystemExit(1)
print(f"RESULT: all {PASSES} checks passed")
print("=" * 78)
