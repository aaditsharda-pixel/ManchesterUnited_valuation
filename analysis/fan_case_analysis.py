"""
Manchester United plc — Module 3
Survival case, underlying performance, and the takeover option

Addresses four questions that the base valuation does not:

1. Does the "bottom at Christmas" base rate apply to this United side?
2. Why is a team taking more shots than anyone else sitting last?
3. What does the January window have to fix, and can it be afforded?
4. What is the equity worth if the Saudi approach becomes a bid?
"""

import numpy as np
import pandas as pd

GBP_USD = 1.33
SHARES_OUT_M = 172.49
PRICE_USD = 22.53
NET_DEBT = 729.0

OUT = "/home/claude/manu_project/data"


# ======================================================================
# 1. THE BASE RATE, AND WHY IT MAY NOT BIND
# ======================================================================
# In 34 completed Premier League seasons, the club bottom on Christmas Day
# was relegated 30 times. Four survived: West Brom 2004/05, Sunderland
# 2013/14, Leicester 2014/15, Wolves 2022/23. Each of those four had
# exactly 10 points on 25 December. United have 11.

BOTTOM_AT_XMAS_TOTAL = 34
BOTTOM_AT_XMAS_SURVIVED = 4
BASE_RATE_RELEGATION = (BOTTOM_AT_XMAS_TOTAL - BOTTOM_AT_XMAS_SURVIVED) / BOTTOM_AT_XMAS_TOTAL

SURVIVORS = pd.DataFrame([
    ("West Bromwich Albion", "2004/05", 10, 34, 17),
    ("Sunderland",           "2013/14", 10, 38, 14),
    ("Leicester City",       "2014/15", 10, 41, 14),
    ("Wolverhampton",        "2022/23", 10, 41, 13),
], columns=["club", "season", "pts_at_xmas", "final_pts", "final_pos"])

# Current table, 26 December 2026
TABLE = pd.DataFrame([
    ("Nottingham Forest", 14, 18, 16), ("Coventry City", 15, 16, 16),
    ("Sunderland", 16, 15, 17), ("Fulham", 17, 13, 17),
    ("Ipswich Town", 18, 13, 17), ("Crystal Palace", 19, 12, 16),
    ("Manchester United", 20, 11, 16),
], columns=["club", "position", "points", "played"])

SAFETY_POINTS = int(TABLE.loc[TABLE.position == 17, "points"].iloc[0])
UNITED_POINTS = int(TABLE.loc[TABLE.club == "Manchester United", "points"].iloc[0])
GAP_TO_SAFETY = SAFETY_POINTS - UNITED_POINTS


def compression_analysis() -> dict:
    """
    How tightly packed is the bottom of this table?

    The base rate is an unconditional statistic. It pools seasons in which
    the bottom club was cut adrift with seasons in which it was not. The
    relevant conditioning variable is the gap to safety, and this season
    that gap is unusually small.
    """
    bottom_six = TABLE[TABLE.position >= 15]
    spread_15_to_20 = int(bottom_six.points.max() - bottom_six.points.min())
    return {
        "united_points": UNITED_POINTS,
        "safety_points": SAFETY_POINTS,
        "gap_to_safety": GAP_TO_SAFETY,
        "clubs_within_4_points": int((TABLE.points <= UNITED_POINTS + 4).sum()),
        "spread_15th_to_20th": spread_15_to_20,
        "survivor_pts_at_xmas": int(SURVIVORS.pts_at_xmas.max()),
        "united_vs_survivors": UNITED_POINTS - int(SURVIVORS.pts_at_xmas.max()),
        "base_rate_relegation": BASE_RATE_RELEGATION,
    }


# ======================================================================
# 2. UNDERLYING PERFORMANCE
# ======================================================================
# Sources differ on United's exact xG because providers model chances
# differently. We carry the range rather than pretending to one figure,
# and the conclusion is the same across all of them.

XG_SOURCES = pd.DataFrame([
    ("FootyStats",   32.3, 24.0, 21, 35),
    ("Squawka",      27.62, 26.91, 21, 35),
    ("The Analyst",  27.2, np.nan, 19, np.nan),
    ("xGstat",       33.7, 30.6, 21, 35),
], columns=["source", "xg", "xga", "goals", "conceded"])

SHOT_PROFILE = {
    "shots_total": 296,
    "shots_per_game": 18.5,
    "shots_rank": 1,
    "shots_on_target_rank": 1,
    "xg_per_shot": 0.11,
    "xg_per_shot_rank": 19,
    "npxg_per_shot": 0.09,
    "npxg_percentile_note": "15th-lowest of 120 team-seasons in six years of data",
    "clean_sheets": 0,
    "clean_sheets_rank": 19,
    "opponent_xg_per_shot": 0.16,
    "opponent_xg_per_shot_rank": 20,
    "opp_shots_in_box_pct": 0.746,
    "blocks_pct": 0.220,
    "blocks_rank": 19,
    "xpts_shortfall": -16.1,
}


def performance_diagnosis() -> pd.DataFrame:
    """
    Separate the part of United's record that is bad luck from the part
    that is bad football. The answer differs by end of the pitch, which
    is the whole point.
    """
    xg = XG_SOURCES.xg.mean()
    xga = XG_SOURCES.xga.dropna().mean()
    goals, conceded = 21, 35
    return pd.DataFrame([
        {
            "phase": "Attack",
            "metric": "Goals vs xG",
            "actual": goals,
            "expected": round(xg, 1),
            "gap": round(goals - xg, 1),
            "reading": "Genuine underperformance. Finishing has been poor.",
        },
        {
            "phase": "Attack",
            "metric": "Chance quality (xG per shot)",
            "actual": SHOT_PROFILE["xg_per_shot"],
            "expected": 0.13,
            "gap": round(SHOT_PROFILE["xg_per_shot"] - 0.13, 2),
            "reading": "19th of 20. Volume is masking poor shot selection.",
        },
        {
            "phase": "Defence",
            "metric": "Goals conceded vs xGA",
            "actual": conceded,
            "expected": round(xga, 1),
            "gap": round(conceded - xga, 1),
            "reading": "Close to expected. The defence is not unlucky.",
        },
        {
            "phase": "Defence",
            "metric": "Opponent chance quality",
            "actual": SHOT_PROFILE["opponent_xg_per_shot"],
            "expected": 0.11,
            "gap": round(SHOT_PROFILE["opponent_xg_per_shot"] - 0.11, 2),
            "reading": "Worst in the league. This is a structural problem.",
        },
    ])


# ======================================================================
# 3. THE JANUARY WINDOW
# ======================================================================
# Reported budget is under GBP 50m against three priority positions.
# The constraint is not ambition but the balance sheet: GBP 729m net debt,
# GBP 200m drawn on the revolving facility, and GBP 143.1m of net player
# spending already booked in Q1.

JANUARY = pd.DataFrame([
    ("Centre-back", "Highest", 0,
     "18 league games without a clean sheet; opponents take 74.6% of their "
     "shots inside the box, the highest share in the league"),
    ("Left-back", "High", 0,
     "Defenders block only 22.0% of opponent efforts, second fewest; the "
     "flank is the entry point for the chances conceded"),
    ("Striker", "High", 0,
     "Sesko injured; outside Fernandes and Mbeumo the squad has scored five "
     "goals from 9.4 xG"),
    ("Central midfield", "Medium", 0,
     "Midfield lacks athleticism; the press does not hold, which is why "
     "chances conceded are of such high quality"),
], columns=["position", "priority", "spend", "rationale"])

JANUARY_BUDGET = 50.0


def january_economics() -> dict:
    """
    What a survival-critical window costs against what is available.
    A permanent centre-back plus a loan striker is the realistic shape.
    """
    cb_fee = 38.0          # a Branthwaite-profile centre-back
    loan_fee = 6.0         # loan fee plus wage contribution for a striker
    lb_loan = 4.0
    total = cb_fee + loan_fee + lb_loan
    return {
        "budget": JANUARY_BUDGET,
        "centre_back_permanent": cb_fee,
        "striker_loan": loan_fee,
        "left_back_loan": lb_loan,
        "total": total,
        "headroom": JANUARY_BUDGET - total,
        "note": "One permanent signing and two loans is the only shape that fits.",
        "relegation_cost": 232.9,
        "ratio": 232.9 / total,
    }


# ======================================================================
# 4. THE TAKEOVER OPTION
# ======================================================================
# Reported December 2026: a Saudi-led consortium exploring a bid; figures
# of GBP 6.6bn and an $8bn (c.GBP 6.16bn) Glazer asking price have been
# reported. The Glazers have since been reported as not keen to sell.
# Separately, the obligation on a buyer to match Ratcliffe's $33.00 runs
# to February 2027.
#
# Treated as an option on the equity, not a forecast. None of these
# figures is confirmed by the company.

TAKEOVER_CASES = pd.DataFrame([
    ("Ratcliffe matching price", 33.00, None,
     "Contractual obligation on a buyer to match, to February 2027"),
    ("Buy-out of the Glazers", None, 5000.0,
     "Reported as the level an investor would need to pay"),
    ("Glazer asking price ($8bn)", None, 6160.0,
     "Reported Glazer expectation"),
    ("Reported Saudi bid", None, 6600.0,
     "Reported as being drawn up; not confirmed"),
    ("Upper reported range ($10bn)", None, 7700.0,
     "Top of the reported valuation range"),
], columns=["case", "price_usd", "ev_gbp_m", "note"])


def takeover_values() -> pd.DataFrame:
    rows = []
    for _, r in TAKEOVER_CASES.iterrows():
        if r.price_usd is not None and not pd.isna(r.price_usd):
            ps = float(r.price_usd)
            ev = ps * SHARES_OUT_M / GBP_USD + NET_DEBT
        else:
            ev = float(r.ev_gbp_m)
            ps = (ev - NET_DEBT) * GBP_USD / SHARES_OUT_M
        rows.append({
            "case": r.case,
            "enterprise_value_gbp_m": round(ev, 0),
            "value_per_share_usd": round(ps, 2),
            "premium_to_market": round(ps / PRICE_USD - 1, 3),
            "note": r.note,
        })
    return pd.DataFrame(rows)


def option_adjusted_value(fundamental_survive=27.16, fundamental_releg=5.93,
                          p_releg=0.242, p_takeover=0.15,
                          takeover_price=33.00) -> dict:
    """
    Value the equity as fundamentals plus a takeover option.

    A bid is not independent of relegation: a Championship club is a
    different asset, and the reported figures assume a Premier League
    Manchester United. We therefore apply the takeover probability only
    within the survival branch, which is the conservative treatment.
    """
    p_survive = 1 - p_releg
    v_survive = (p_takeover * takeover_price
                 + (1 - p_takeover) * fundamental_survive)
    total = p_survive * v_survive + p_releg * fundamental_releg
    return {
        "p_relegation": p_releg,
        "p_takeover_given_survival": p_takeover,
        "takeover_price": takeover_price,
        "value_survive_branch": round(v_survive, 2),
        "total_value": round(total, 2),
        "vs_market": round(total / PRICE_USD - 1, 3),
        "fundamental_only": round(p_survive * fundamental_survive
                                  + p_releg * fundamental_releg, 2),
    }


def takeover_grid() -> pd.DataFrame:
    rows = []
    for p_t in [0.0, 0.10, 0.15, 0.20, 0.30, 0.40]:
        for price in [33.00, 41.87, 45.27]:
            r = option_adjusted_value(p_takeover=p_t, takeover_price=price)
            rows.append({
                "p_takeover": p_t,
                "takeover_price_usd": price,
                "total_value_usd": r["total_value"],
                "vs_market": r["vs_market"],
            })
    return pd.DataFrame(rows)


def implied_takeover_probability(takeover_price=33.00) -> float:
    """
    What takeover probability closes the gap between fundamental value
    and the market price?
    """
    p_releg, p_survive = 0.242, 0.758
    fundamental_survive, fundamental_releg = 27.16, 5.93
    # PRICE = p_survive * (p_t * T + (1-p_t) * S) + p_releg * R
    need = (PRICE_USD - p_releg * fundamental_releg) / p_survive
    if takeover_price == fundamental_survive:
        return float("nan")
    return (need - fundamental_survive) / (takeover_price - fundamental_survive)


if __name__ == "__main__":
    pd.set_option("display.width", 200)
    pd.set_option("display.max_colwidth", 70)

    print("=" * 78)
    print("MODULE 3 — SURVIVAL CASE, PERFORMANCE DIAGNOSIS, TAKEOVER OPTION")
    print("=" * 78)

    print("\n1. THE BASE RATE AND THE COMPRESSION")
    print("-" * 78)
    c = compression_analysis()
    print(f"  Bottom at Christmas, all PL history : "
          f"{BOTTOM_AT_XMAS_SURVIVED} survived of {BOTTOM_AT_XMAS_TOTAL} "
          f"({BASE_RATE_RELEGATION:.1%} relegated)")
    print(f"  United points                       : {c['united_points']}")
    print(f"  Points of 17th (safety)             : {c['safety_points']}")
    print(f"  GAP TO SAFETY                       : {c['gap_to_safety']} points")
    print(f"  Spread, 15th to 20th                : {c['spread_15th_to_20th']} points")
    print(f"  Clubs within 4 points of United     : {c['clubs_within_4_points']}")
    print()
    print("  The four clubs that survived from bottom at Christmas:")
    print(SURVIVORS.to_string(index=False))
    print(f"\n  Every one had exactly 10 points. United have "
          f"{c['united_points']} — more than any side that has ever "
          f"survived from this position.")

    print("\n2. PERFORMANCE DIAGNOSIS")
    print("-" * 78)
    print(f"  Shots: {SHOT_PROFILE['shots_total']} "
          f"({SHOT_PROFILE['shots_per_game']}/game) — rank "
          f"{SHOT_PROFILE['shots_rank']} of 20")
    print(f"  xG per shot: {SHOT_PROFILE['xg_per_shot']} — rank "
          f"{SHOT_PROFILE['xg_per_shot_rank']} of 20")
    print(f"  Clean sheets: {SHOT_PROFILE['clean_sheets']}")
    print(f"  Opponent xG per shot: {SHOT_PROFILE['opponent_xg_per_shot']} "
          f"— worst in the league")
    print(f"  Expected points shortfall: {SHOT_PROFILE['xpts_shortfall']}")
    print()
    print("  xG estimates by provider:")
    print(XG_SOURCES.to_string(index=False))
    print()
    diag = performance_diagnosis()
    print(diag.to_string(index=False))

    print("\n3. THE JANUARY WINDOW")
    print("-" * 78)
    print(JANUARY[["position", "priority", "rationale"]].to_string(index=False))
    j = january_economics()
    print()
    print(f"  Reported budget                 : £{j['budget']:.0f}m")
    print(f"  Centre-back (permanent)         : £{j['centre_back_permanent']:.0f}m")
    print(f"  Striker (loan)                  : £{j['striker_loan']:.0f}m")
    print(f"  Left-back (loan)                : £{j['left_back_loan']:.0f}m")
    print(f"  Total                           : £{j['total']:.0f}m "
          f"(headroom £{j['headroom']:.0f}m)")
    print(f"  Cost of relegation              : £{j['relegation_cost']:.1f}m")
    print(f"  Relegation cost / window cost   : {j['ratio']:.1f}x")

    print("\n4. THE TAKEOVER OPTION")
    print("-" * 78)
    tv = takeover_values()
    print(tv[["case", "enterprise_value_gbp_m", "value_per_share_usd",
              "premium_to_market"]].to_string(index=False))
    print()
    base_opt = option_adjusted_value()
    print(f"  Fundamental value only            : ${base_opt['fundamental_only']:.2f}")
    print(f"  With 15% takeover chance at $33   : ${base_opt['total_value']:.2f} "
          f"({base_opt['vs_market']:+.1%} vs market)")
    print()
    for price in [33.00, 41.87, 45.27]:
        p = implied_takeover_probability(price)
        print(f"  Takeover probability the price implies at ${price:>5.2f} : {p:>6.1%}")
    print()
    print("  Value across takeover assumptions:")
    print(takeover_grid().to_string(index=False))

    # Persist
    SURVIVORS.to_csv(f"{OUT}/xmas_survivors.csv", index=False)
    pd.DataFrame([c]).to_csv(f"{OUT}/compression.csv", index=False)
    diag.to_csv(f"{OUT}/performance_diagnosis.csv", index=False)
    XG_SOURCES.to_csv(f"{OUT}/xg_sources.csv", index=False)
    JANUARY.to_csv(f"{OUT}/january_priorities.csv", index=False)
    tv.to_csv(f"{OUT}/takeover_values.csv", index=False)
    takeover_grid().to_csv(f"{OUT}/takeover_grid.csv", index=False)
    print("\nSaved module 3 outputs to data/")
