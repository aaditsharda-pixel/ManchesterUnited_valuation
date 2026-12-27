"""
Manchester United plc (NYSE: MANU) — Equity Research
Module 2: Revenue build, scenario tree and valuation

Structure
---------
1.  Historical financials (FY2024-FY2026 actual, Q1 FY2027 actual)
2.  Premier League central payment mechanics, modelled from the published
    2025/26 distribution
3.  Revenue build by segment under three states of the world
4.  Scenario-weighted DCF
5.  Comparable company and precedent transaction analysis
6.  Probability-weighted equity value and implied price per share

Valuation philosophy
--------------------
A DCF is not the primary methodology for a football club and we do not
present it as one. United have generated a loss for the year in seven
consecutive years and the asset trades on scarcity and control value, not
discounted cash flow. We therefore lead on EV/Revenue against listed and
transacted comparables, use the DCF as a cross-check on fundamental value,
and anchor on the Ratcliffe precedent ($33.00/share) — which matters
directly because a contractual obligation on any buyer to match that price
runs until February 2027.

All currency in GBP millions unless stated. FY = year to 30 June.
Market data as at 24 December 2026 close.
"""

import numpy as np
import pandas as pd

GBP_USD = 1.33          # assumption; USD-denominated debt makes this material
SHARES_OUT_M = 172.49   # Class A + Class B, per Q1 FY2027 release
PRICE_USD = 22.53       # close, 24 December 2026


# ======================================================================
# 1. HISTORICAL FINANCIALS
# ======================================================================

HISTORICALS = pd.DataFrame({
    "metric": [
        "Commercial revenue", "Broadcasting revenue", "Matchday revenue",
        "Total revenue", "Operating profit/(loss)", "Net finance costs",
        "Profit/(loss) before tax", "Profit/(loss) for the year",
        "Net debt (period end)", "Cash", "Gross borrowings",
    ],
    "FY2024": [302.9, 221.8, 137.1, 661.8, np.nan, np.nan, np.nan, np.nan,
               np.nan, 86.1, np.nan],
    "FY2025": [333.3, 172.9, 160.3, 666.5, np.nan, 21.2, np.nan, -33.0,
               551.0, 86.1, 637.1],
    "FY2026": [np.nan, np.nan, np.nan, 677.6, 22.6, 69.6, -47.0, -43.0,
               621.7, 67.2, 689.0],
})

# Known FY2026 detail: sponsorship revenue fell 14.8% to GBP 160.5m
FY2026_SPONSORSHIP = 160.5

# Q1 FY2027 (quarter to 30 September 2026) — actual
Q1_FY27 = {
    "commercial": 84.1, "broadcasting": 35.2, "matchday": 26.8,
    "total_revenue": 146.1, "adj_ebitda": 27.5, "operating_loss": -3.0,
    "loss_for_period": -18.1, "wages": 79.9, "amortisation": 46.6,
    "cash": 55.5, "net_debt": 729.0, "gross_borrowings": 784.5,
}

# Company guidance for FY2027, reiterated 19 November 2026
GUIDANCE_FY27 = {"revenue_low": 740.0, "revenue_high": 760.0,
                 "adj_ebitda_low": 205.0, "adj_ebitda_high": 225.0}

# Balance sheet items that persist through relegation
UNAMORTISED_REGISTRATIONS = 452.0   # at 30 June 2026
FY27_AMORTISATION_SCHEDULED = 156.0


# ======================================================================
# 2. PREMIER LEAGUE CENTRAL PAYMENT MECHANICS
# ======================================================================
# Calibrated to the published 2025/26 distribution (total GBP 3.14bn):
#   Arsenal   1st  GBP 198.1m
#   Man Utd   3rd  GBP 191.3m
#   Wolves   20th  GBP 117.2m
# Merit is a linear ladder: one share per place, GBP 3.76m per share,
# 20 shares for 1st down to 1 share for 20th.

PL_EQUAL_SHARE = 99.9          # identical for all 20 clubs
PL_MERIT_PER_PLACE = 3.76      # per-place step, UK + international combined
PL_FACILITY_UNITED = 23.7      # United's facility fees; they are shown live
                               # often regardless of position


def pl_central_payment(position: int,
                       facility: float = PL_FACILITY_UNITED) -> float:
    """Premier League central payment for a given finishing position."""
    assert 1 <= position <= 20, "position must be 1-20"
    merit_shares = 21 - position              # 20 for 1st, 1 for 20th
    return PL_EQUAL_SHARE + facility + PL_MERIT_PER_PLACE * merit_shares


def _calibration_check() -> None:
    """Verify the payment model reproduces published figures."""
    arsenal = pl_central_payment(1, facility=23.3)
    united = pl_central_payment(3, facility=23.7)
    wolves = pl_central_payment(20, facility=13.5)
    assert abs(arsenal - 198.1) < 2.0, f"Arsenal check failed: {arsenal:.1f}"
    assert abs(united - 191.3) < 2.0, f"United check failed: {united:.1f}"
    assert abs(wolves - 117.2) < 2.0, f"Wolves check failed: {wolves:.1f}"


_calibration_check()

# Relegation: parachute payment plus EFL central distribution
PARACHUTE_Y1, PARACHUTE_Y2, PARACHUTE_Y3 = 49.0, 40.0, 18.0
EFL_CENTRAL = 5.5


# ======================================================================
# 3. UEFA REVENUE
# ======================================================================
# 2026/27 Champions League: provisional EUR 2.437bn from the league phase
# onwards. Participation EUR 18.62m; EUR 2.1m per win; EUR 0.7m per draw;
# ranking pot split into 666 shares at ~EUR 0.275m; knockout play-off
# EUR 1.0m. The value pillar (35% of the pot) is allocated on broadcast
# market size and 10-year coefficient and is the largest single component
# for an English club.

EUR_GBP = 0.855

def ucl_revenue_gbp(wins: int, draws: int, league_phase_rank: int,
                    reach_playoff: bool = True,
                    value_pillar_eur: float = 35.0) -> float:
    """Champions League distribution for a club, in GBP millions."""
    eur = 18.62                                    # participation
    eur += 2.1 * wins + 0.7 * draws                # match results
    eur += 0.275 * (36 - league_phase_rank + 1)    # ranking shares
    if reach_playoff:
        eur += 1.0
    eur += value_pillar_eur                        # market/coefficient pool
    return eur * EUR_GBP


# United's 2026/27 league phase position as at 26 December 2026:
# 6 matches, 2W 2D 2L, 8 points, 20th of 36, two matches remaining.
UCL_FY27_ESTIMATE = ucl_revenue_gbp(wins=2, draws=2, league_phase_rank=20)


# ======================================================================
# 4. SCENARIO DEFINITIONS
# ======================================================================
# Relegation probability from Module 1 (base case w_prior = 17): 24.1%.
# Conditional on survival, P(European qualification) is approximately zero
# via the league (model: P(top 7) = 0.2%); the only live routes are winning
# the Champions League this season or the FA Cup. We set the survival case
# to no European football in FY2028, which is the material point.

P_RELEGATION = 0.237  # corrected home-advantage spec; 400k sims, 120 schedules
P_SURVIVAL = 1.0 - P_RELEGATION
EXPECTED_FINISH_IF_SURVIVE = 15.7


class Scenario:
    """A five-year revenue and cost path."""

    def __init__(self, name, probability, revenue, wages, amortisation,
                 other_opex, capex, description):
        self.name = name
        self.probability = probability
        self.revenue = np.array(revenue, dtype=float)
        self.wages = np.array(wages, dtype=float)
        self.amortisation = np.array(amortisation, dtype=float)
        self.other_opex = np.array(other_opex, dtype=float)
        self.capex = np.array(capex, dtype=float)
        self.description = description
        n = len(revenue)
        for arr, label in [(self.wages, "wages"),
                           (self.amortisation, "amortisation"),
                           (self.other_opex, "other_opex"),
                           (self.capex, "capex")]:
            assert len(arr) == n, f"{label} length mismatch in {name}"

    @property
    def ebitda(self):
        """EBITDA before player registration amortisation."""
        return self.revenue - self.wages - self.other_opex

    @property
    def ebit(self):
        return self.ebitda - self.amortisation

    def unlevered_fcf(self, tax_rate: float):
        """
        Unlevered free cash flow.

        Player registration amortisation is a non-cash charge, but it is
        the accounting recognition of transfer spending that IS cash.
        Treating it as a pure add-back would materially overstate cash
        generation, so we add back amortisation and charge the cash cost
        of squad investment through capex instead.
        """
        taxable = np.maximum(self.ebit, 0.0)
        tax = taxable * tax_rate
        return self.ebitda - tax - self.capex


# ---- Scenario A: survival, no European football -----------------------
# FY2027 at the low end of guidance (a 20th-to-16th finish produces a far
# smaller merit payment than the 3rd place that drove FY2026).
# FY2028 loses all UEFA revenue and the merit payment of a bottom-six
# finish. Commercial holds because no relegation trigger fires, but
# performance bonuses and retail soften. Recovery is gradual thereafter.

SURVIVE = Scenario(
    name="Survive, no Europe",
    probability=P_SURVIVAL,
    #        FY27   FY28   FY29   FY30   FY31
    revenue=[740.0, 607.4, 642.0, 688.0, 722.0],  # FY28 = segment bridge
    wages=[320.0, 300.0, 296.0, 305.0, 315.0],
    amortisation=[156.0, 168.0, 172.0, 175.0, 178.0],
    other_opex=[215.0, 215.0, 218.0, 226.0, 234.0],
    capex=[195.0, 150.0, 165.0, 180.0, 190.0],
    description=("Avoids relegation, finishes ~16th. No UEFA revenue in "
                 "FY2028. Merit payment collapses to a bottom-six share. "
                 "Commercial contracts hold; no relegation clause triggers. "
                 "Gradual sporting and revenue recovery from FY2029."),
)

# ---- Scenario B: relegation -------------------------------------------
# Broadcasting falls to parachute plus EFL central distribution. Adidas
# exercises the 50% reduction (GBP ~90m to ~45m). Other commercial partners
# re-rate; Qualcomm (c.GBP 60m p.a.) is the key unquantified exposure.
# Matchday holds better than peers because Old Trafford fills, but ticket
# yields and corporate hospitality fall sharply. Wages fall on relegation
# clauses and forced sales; amortisation continues almost unchanged, which
# is what makes relegation so damaging to the P&L.

RELEGATED = Scenario(
    name="Relegated",
    probability=P_RELEGATION,
    #        FY27   FY28   FY29   FY30   FY31
    revenue=[740.0, 374.5, 404.0, 548.0, 612.0],  # FY28 = segment bridge
    wages=[320.0, 232.0, 214.0, 268.0, 285.0],
    amortisation=[156.0, 158.0, 140.0, 142.0, 150.0],
    other_opex=[215.0, 182.0, 178.0, 205.0, 218.0],
    capex=[195.0, 60.0, 95.0, 160.0, 175.0],
    description=("Relegation to the Championship. Broadcasting falls to "
                 "GBP 54.5m (parachute GBP 49m + EFL GBP 5.5m). Adidas "
                 "halved under the relegation clause. Wages cut c.30% via "
                 "relegation clauses and sales; amortisation continues. "
                 "Promotion assumed at the second attempt (FY2030)."),
)

SCENARIOS = [SURVIVE, RELEGATED]


def revenue_bridge_fy28() -> pd.DataFrame:
    """Segment-level FY2028 revenue under each scenario."""
    survive_pl = pl_central_payment(int(round(EXPECTED_FINISH_IF_SURVIVE)))
    rows = [
        ["Broadcasting — PL central / parachute", survive_pl, PARACHUTE_Y1 + EFL_CENTRAL],
        ["Broadcasting — UEFA", 0.0, 0.0],
        ["Commercial — sponsorship", 168.0, 108.0],
        ["Commercial — retail & licensing", 162.0, 122.0],
        ["Matchday", 135.0, 90.0],
    ]
    df = pd.DataFrame(rows, columns=["Segment", "Survive", "Relegated"])
    total = pd.DataFrame([["Total revenue", df["Survive"].sum(),
                           df["Relegated"].sum()]], columns=df.columns)
    return pd.concat([df, total], ignore_index=True)


# ======================================================================
# 5. DISCOUNT RATE
# ======================================================================

RISK_FREE = 0.0503          # UK 10-year gilt, 21 December 2026
EQUITY_RISK_PREMIUM = 0.055
BETA = 0.65                 # reported range 0.58-0.70
IDIOSYNCRATIC_PREMIUM = 0.020   # relegation/liquidity; beta understates risk
COST_OF_DEBT = 0.085        # post-June 2026 refinancing into $550m notes
TAX_RATE = 0.25             # UK corporation tax; cash tax near zero on losses


def build_wacc(net_debt: float, equity_value_gbp: float) -> dict:
    ke = RISK_FREE + BETA * EQUITY_RISK_PREMIUM + IDIOSYNCRATIC_PREMIUM
    # No tax shield credited: the club is loss-making and carries forward losses
    kd = COST_OF_DEBT
    total = net_debt + equity_value_gbp
    we, wd = equity_value_gbp / total, net_debt / total
    return {"cost_of_equity": ke, "cost_of_debt": kd,
            "weight_equity": we, "weight_debt": wd,
            "wacc": we * ke + wd * kd}


# ======================================================================
# 6. DCF
# ======================================================================

def dcf(scenario: Scenario, wacc: float, terminal_growth: float = 0.02,
        tax_rate: float = TAX_RATE) -> dict:
    fcf = scenario.unlevered_fcf(tax_rate)
    years = np.arange(1, len(fcf) + 1)
    discount = 1.0 / (1.0 + wacc) ** years
    pv_explicit = float((fcf * discount).sum())

    terminal_fcf = fcf[-1] * (1.0 + terminal_growth)
    assert wacc > terminal_growth, "WACC must exceed terminal growth"
    tv = terminal_fcf / (wacc - terminal_growth)
    pv_tv = float(tv * discount[-1])

    return {"scenario": scenario.name, "fcf": fcf,
            "pv_explicit": pv_explicit, "terminal_value": float(tv),
            "pv_terminal": pv_tv, "enterprise_value": pv_explicit + pv_tv}


# ======================================================================
# 7. COMPARABLES
# ======================================================================
# Forbes, 29 May 2026: enterprise values (equity plus net debt).
# Forbes values the top five Premier League clubs at 6.0x-8.3x trailing
# revenue and most other clubs below 4x.

COMPS = pd.DataFrame([
    ("Real Madrid",      9.50, 1265, "La Liga"),
    ("Barcelona",        7.60, 1060, "La Liga"),
    ("Manchester United", 7.20,  865, "Premier League"),
    ("Liverpool",        6.20,  911, "Premier League"),
    ("Manchester City",  5.50,  900, "Premier League"),
    ("Arsenal",          5.40,  895, "Premier League"),
    ("Chelsea",          4.20,  637, "Premier League"),
], columns=["club", "ev_usd_bn", "revenue_usd_m", "league"])
COMPS["ev_revenue"] = COMPS["ev_usd_bn"] * 1000 / COMPS["revenue_usd_m"]

PL_MEDIAN_MULTIPLE = float(
    COMPS.loc[COMPS.league == "Premier League", "ev_revenue"].median())

PRECEDENT_RATCLIFFE_USD = 33.00   # INEOS/Trawlers, Feb 2024, both share classes
MATCHING_CLAUSE_EXPIRY = "February 2027"

# Multiples applied to each state of the world. Survival keeps United
# inside the premium Premier League cohort but below the current Forbes
# mark, because a bottom-six finish with no European football does not
# support 8.3x. Relegation re-rates the asset to the sub-4x cohort that
# Forbes applies to most clubs outside the top five.
MULT_SURVIVE = 7.0
MULT_RELEGATED = 4.0


def ordinal(n: int) -> str:
    """1 -> 1st, 2 -> 2nd, 3 -> 3rd, 11 -> 11th, 20 -> 20th."""
    if 10 <= n % 100 <= 20:
        suffix = "th"
    else:
        suffix = {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suffix}"


def value_at_relegation_prob(p_releg: float, net_debt: float) -> float:
    """Value per share as a function of the relegation probability."""
    ev_s = SURVIVE.revenue[1] * MULT_SURVIVE
    ev_r = RELEGATED.revenue[1] * MULT_RELEGATED
    eq = (1 - p_releg) * (ev_s - net_debt) + p_releg * (ev_r - net_debt)
    return eq * GBP_USD / SHARES_OUT_M


def implied_relegation_prob(price_usd: float, net_debt: float) -> float:
    """
    Reverse-engineer the relegation probability embedded in the share
    price, holding the scenario multiples fixed. This is the single most
    useful output of the model: it states what the equity market believes
    and makes it directly comparable to the betting and modelling markets.
    """
    v_survive = value_at_relegation_prob(0.0, net_debt)
    v_releg = value_at_relegation_prob(1.0, net_debt)
    if v_survive == v_releg:
        return float("nan")
    return (v_survive - price_usd) / (v_survive - v_releg)


def comps_valuation(revenue_gbp: float, multiples: dict,
                    net_debt_gbp: float) -> pd.DataFrame:
    rows = []
    for label, m in multiples.items():
        ev = revenue_gbp * m
        eq = ev - net_debt_gbp
        rows.append({
            "basis": label, "ev_revenue": m,
            "enterprise_value_gbp_m": ev,
            "equity_value_gbp_m": eq,
            "value_per_share_usd": eq * GBP_USD / SHARES_OUT_M,
        })
    return pd.DataFrame(rows)


# ======================================================================
# 8. ASSEMBLY
# ======================================================================

def run() -> dict:
    net_debt = Q1_FY27["net_debt"]
    market_cap_usd = PRICE_USD * SHARES_OUT_M
    market_cap_gbp = market_cap_usd / GBP_USD
    ev_current_gbp = market_cap_gbp + net_debt

    wacc_parts = build_wacc(net_debt, market_cap_gbp)
    wacc = wacc_parts["wacc"]

    # --- DCF by scenario ------------------------------------------------
    dcf_results, weighted_ev = [], 0.0
    for sc in SCENARIOS:
        r = dcf(sc, wacc)
        r["probability"] = sc.probability
        dcf_results.append(r)
        weighted_ev += sc.probability * r["enterprise_value"]
    dcf_equity = weighted_ev - net_debt
    dcf_per_share = dcf_equity * GBP_USD / SHARES_OUT_M

    # --- Comparables, applied to scenario-weighted FY2028 revenue -------
    rev_fy28 = sum(sc.probability * sc.revenue[1] for sc in SCENARIOS)
    comps_tbl = comps_valuation(
        rev_fy28,
        {"Trough multiple (4.0x)": 4.0,
         f"PL peer median ({PL_MEDIAN_MULTIPLE:.1f}x)": PL_MEDIAN_MULTIPLE,
         "Current Forbes mark (8.3x)": 8.3},
        net_debt,
    )

    # --- Scenario-specific comps (the key exhibit) -----------------------
    scenario_comps = []
    for sc, mult in [(SURVIVE, MULT_SURVIVE), (RELEGATED, MULT_RELEGATED)]:
        ev = sc.revenue[1] * mult
        eq = ev - net_debt
        scenario_comps.append({
            "scenario": sc.name,
            "probability": sc.probability,
            "fy28_revenue": sc.revenue[1],
            "ev_revenue_multiple": mult,
            "enterprise_value": ev,
            "equity_value": eq,
            "value_per_share_usd": eq * GBP_USD / SHARES_OUT_M,
        })
    sc_df = pd.DataFrame(scenario_comps)
    blended_ps = float((sc_df["probability"] * sc_df["value_per_share_usd"]).sum())

    # What relegation probability does the market price?
    implied_p = implied_relegation_prob(PRICE_USD, net_debt)
    prob_grid = pd.DataFrame({
        "p_relegation": [0.00, 0.10, 0.19, 0.20, 0.237, 0.30, 0.385, 0.50, 0.579],
    })
    prob_grid["source"] = [
        "Certain survival", "", "Kalshi 19.0%", "Bookmakers 20.0%",
        "Our base case 23.7%", "", "Opta 38.5%", "",
        "Current form, no prior 57.9%",
    ]
    prob_grid["value_per_share_usd"] = [
        value_at_relegation_prob(p, net_debt) for p in prob_grid["p_relegation"]
    ]
    prob_grid["upside_vs_market"] = (
        prob_grid["value_per_share_usd"] / PRICE_USD - 1.0)

    return {
        "market": {
            "price_usd": PRICE_USD, "shares_m": SHARES_OUT_M,
            "market_cap_usd_m": market_cap_usd,
            "market_cap_gbp_m": market_cap_gbp,
            "net_debt_gbp_m": net_debt,
            "enterprise_value_gbp_m": ev_current_gbp,
            "ev_revenue_on_fy26": ev_current_gbp / 677.6,
            "ev_revenue_on_fy28_weighted": ev_current_gbp / rev_fy28,
        },
        "wacc": wacc_parts,
        "dcf": dcf_results,
        "dcf_equity_gbp_m": dcf_equity,
        "dcf_per_share_usd": dcf_per_share,
        "weighted_fy28_revenue": rev_fy28,
        "comps_table": comps_tbl,
        "scenario_comps": sc_df,
        "blended_per_share_usd": blended_ps,
        "implied_relegation_prob": implied_p,
        "prob_grid": prob_grid,
        "revenue_bridge": revenue_bridge_fy28(),
    }


if __name__ == "__main__":
    pd.set_option("display.float_format", lambda x: f"{x:,.1f}")
    res = run()
    m = res["market"]

    print("=" * 74)
    print("MANCHESTER UNITED plc — VALUATION")
    print("=" * 74)
    print(f"Share price (24 Dec 2026)   : ${m['price_usd']:.2f}")
    print(f"Shares outstanding          : {m['shares_m']:.2f}m")
    print(f"Market capitalisation       : ${m['market_cap_usd_m']:,.0f}m "
          f"(GBP {m['market_cap_gbp_m']:,.0f}m)")
    print(f"Net debt (30 Sep 2026)      : GBP {m['net_debt_gbp_m']:,.1f}m")
    print(f"Enterprise value            : GBP {m['enterprise_value_gbp_m']:,.0f}m")
    print(f"EV / FY2026 revenue         : {m['ev_revenue_on_fy26']:.2f}x")
    print(f"EV / wtd FY2028 revenue     : {m['ev_revenue_on_fy28_weighted']:.2f}x")
    print()

    print("-" * 74)
    print("PREMIER LEAGUE CENTRAL PAYMENT LADDER (2025/26 basis)")
    print("-" * 74)
    for pos in (1, 3, 8, 12, 16, 17, 20):
        print(f"  {ordinal(pos):>5} place : GBP {pl_central_payment(pos):>6.1f}m")
    print(f"  Relegated  : GBP {PARACHUTE_Y1 + EFL_CENTRAL:>6.1f}m  "
          f"(parachute {PARACHUTE_Y1:.0f} + EFL {EFL_CENTRAL:.1f})")
    print(f"  Swing, 3rd to relegated   : GBP "
          f"{pl_central_payment(3) - PARACHUTE_Y1 - EFL_CENTRAL:,.1f}m")
    print()

    print(f"Estimated FY2027 UCL revenue : GBP {UCL_FY27_ESTIMATE:.1f}m")
    print(f"  (2W 2D, 20th of 36 in the league phase, play-off place)")
    print()

    print("-" * 74)
    print("FY2028 REVENUE BRIDGE BY SCENARIO (GBP m)")
    print("-" * 74)
    print(res["revenue_bridge"].to_string(index=False))
    print()

    print("-" * 74)
    print("DISCOUNT RATE")
    print("-" * 74)
    w = res["wacc"]
    print(f"  Risk-free (10y gilt, 21 Dec 26) : {RISK_FREE:.2%}")
    print(f"  Beta                            : {BETA:.2f}")
    print(f"  Equity risk premium             : {EQUITY_RISK_PREMIUM:.2%}")
    print(f"  Idiosyncratic premium           : {IDIOSYNCRATIC_PREMIUM:.2%}")
    print(f"  Cost of equity                  : {w['cost_of_equity']:.2%}")
    print(f"  Cost of debt                    : {w['cost_of_debt']:.2%}")
    print(f"  Weights (E / D)                 : {w['weight_equity']:.1%} / "
          f"{w['weight_debt']:.1%}")
    print(f"  WACC                            : {w['wacc']:.2%}")
    print()

    print("-" * 74)
    print("SCENARIO-WEIGHTED DCF (cross-check)")
    print("-" * 74)
    for d in res["dcf"]:
        print(f"  {d['scenario']:<22} p={d['probability']:.1%}   "
              f"EV = GBP {d['enterprise_value']:>8,.0f}m")
        print(f"      uFCF path (FY27-31): "
              f"{', '.join(f'{x:,.0f}' for x in d['fcf'])}")
    print(f"  Probability-weighted equity : GBP {res['dcf_equity_gbp_m']:,.0f}m")
    print(f"  Implied value per share     : ${res['dcf_per_share_usd']:.2f}")
    print()

    print("-" * 74)
    print("COMPARABLE COMPANY ANALYSIS (Forbes, 29 May 2026)")
    print("-" * 74)
    print(COMPS[["club", "ev_usd_bn", "revenue_usd_m", "ev_revenue"]]
          .to_string(index=False))
    print()
    print(f"Applied to probability-weighted FY2028 revenue of "
          f"GBP {res['weighted_fy28_revenue']:,.0f}m:")
    print(res["comps_table"].to_string(index=False))
    print()

    print("-" * 74)
    print("PRIMARY VALUATION — SCENARIO-SPECIFIC MULTIPLES")
    print("-" * 74)
    print(res["scenario_comps"].to_string(index=False))
    print()
    print(f"  Probability-weighted value   : "
          f"${res['blended_per_share_usd']:.2f} per share")
    print(f"  Current price                : ${PRICE_USD:.2f}")
    up = res['blended_per_share_usd'] / PRICE_USD - 1.0
    print(f"  Implied upside/(downside)    : {up:+.1%}")
    print()
    print(f"  Ratcliffe precedent          : ${PRECEDENT_RATCLIFFE_USD:.2f} "
          f"(matching clause to {MATCHING_CLAUSE_EXPIRY})")
    print()

    print("-" * 74)
    print("WHAT THE MARKET IS PRICING")
    print("-" * 74)
    print(f"  Relegation probability implied by $"
          f"{PRICE_USD:.2f} : {res['implied_relegation_prob']:.1%}")
    print()
    print("  Fair value across the range of quoted probabilities:")
    g = res["prob_grid"]
    for _, r in g.iterrows():
        tag = f"  <- {r['source']}" if r["source"] else ""
        print(f"    P(releg)={r['p_relegation']:6.1%}  -> "
              f"${r['value_per_share_usd']:6.2f}  "
              f"({r['upside_vs_market']:+6.1%}){tag}")
    print()

    out = "/home/claude/manu_project/data"
    res["revenue_bridge"].to_csv(f"{out}/revenue_bridge.csv", index=False)
    res["comps_table"].to_csv(f"{out}/comps_valuation.csv", index=False)
    res["scenario_comps"].to_csv(f"{out}/scenario_valuation.csv", index=False)
    res["prob_grid"].to_csv(f"{out}/implied_probability_grid.csv", index=False)
    COMPS.to_csv(f"{out}/comps_universe.csv", index=False)
    pd.DataFrame([{
        "price_usd": PRICE_USD,
        "blended_value_usd": res["blended_per_share_usd"],
        "dcf_value_usd": res["dcf_per_share_usd"],
        "ratcliffe_precedent_usd": PRECEDENT_RATCLIFFE_USD,
        "wacc": res["wacc"]["wacc"],
        "p_relegation": P_RELEGATION,
        "weighted_fy28_revenue_gbp_m": res["weighted_fy28_revenue"],
        "ev_gbp_m": m["enterprise_value_gbp_m"],
        "implied_relegation_prob": res["implied_relegation_prob"],
        "value_if_survive_usd": value_at_relegation_prob(0.0, m["net_debt_gbp_m"]),
        "value_if_relegated_usd": value_at_relegation_prob(1.0, m["net_debt_gbp_m"]),
    }]).to_csv(f"{out}/valuation_summary.csv", index=False)
    print("Saved valuation outputs to data/")
