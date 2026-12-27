"""
Manchester United plc — Module 4
Out-of-sample validation, fixture leverage, and a dated live prediction

Three additions that the first three modules do not provide:

1.  OUT-OF-SAMPLE TEST. Modules 1-3 parameterise the disagreement between
    Opta and the market but do not adjudicate it. This module does, with
    data already in hand: how well did 2025/26 strengths predict 2026/27
    results to date? If last season predicts this season well, a high
    prior weight is justified (the market's view). If badly, a low one is
    (Opta's view). That is a test, not an assumption.

2.  FIXTURE LEVERAGE. How much does a single result move survival? Stated
    as the change in relegation probability from a win versus a defeat,
    and as a survival curve over points taken from the next six matches.

3.  A DATED, FALSIFIABLE PREDICTION. United host Nottingham Forest at
    16:30 GMT on 27 December 2026. The model's probabilities are recorded
    here before kick-off. A model that cannot be wrong is not a model.
"""

import numpy as np
import pandas as pd
from scipy.stats import poisson

import sys
sys.path.insert(0, "/home/claude/manu_project/analysis")
from season_simulation import (
    TABLE, PRIOR_SEASON, PROMOTED, TEAMS, TEAM_IDX, TARGET,
    estimate_strengths, simulate, summarise,
    MATCHES_PER_TEAM, N_TEAMS, RNG_SEED,
)

OUT = "/home/claude/manu_project/data"


# ======================================================================
# 1. OUT-OF-SAMPLE TEST
# ======================================================================
# Fit strengths on 2025/26 ONLY, with no knowledge of 2026/27, then ask
# how well they explain 2026/27 results to date. This is a genuine
# out-of-sample comparison: the predictor uses no current-season data.

def prior_only_expected_points() -> pd.DataFrame:
    """
    Expected points per match this season, predicted from last season's
    goal rates alone, against an average opponent at neutral venue.

    Each club's expected points come from the Poisson score distribution
    implied by its prior-season attack and defence rates played against
    the league-average club.
    """
    promoted_gf = np.mean([PRIOR_SEASON[k][0] for k in PRIOR_SEASON if k.startswith("_")])
    promoted_ga = np.mean([PRIOR_SEASON[k][1] for k in PRIOR_SEASON if k.startswith("_")])

    gf, ga = [], []
    for t in TEAMS:
        if t in PROMOTED:
            gf.append(promoted_gf / MATCHES_PER_TEAM)
            ga.append(promoted_ga / MATCHES_PER_TEAM)
        else:
            gf.append(PRIOR_SEASON[t][0] / MATCHES_PER_TEAM)
            ga.append(PRIOR_SEASON[t][1] / MATCHES_PER_TEAM)
    gf, ga = np.array(gf), np.array(ga)

    league = gf.mean()
    attack, defence = gf / league, ga / league

    # Expected points against the average club (attack = defence = 1)
    rows = []
    for i, t in enumerate(TEAMS):
        lam_for = league * attack[i]
        lam_against = league * defence[i]
        k = np.arange(0, 12)
        pf = poisson.pmf(k, lam_for)
        pa = poisson.pmf(k, lam_against)
        joint = np.outer(pf, pa)
        p_win = float(np.tril(joint, -1).sum())     # for > against
        p_draw = float(np.trace(joint))
        xpts = 3 * p_win + p_draw
        rows.append({"team": t, "prior_attack": attack[i],
                     "prior_defence": defence[i], "pred_ppm": xpts})
    return pd.DataFrame(rows)


def out_of_sample_test() -> tuple[pd.DataFrame, dict]:
    pred = prior_only_expected_points()
    actual = TABLE[["team", "pts", "pl"]].copy()
    actual["actual_ppm"] = actual["pts"] / actual["pl"]
    df = pred.merge(actual, on="team")
    df["residual_ppm"] = df["actual_ppm"] - df["pred_ppm"]
    df["residual_pts_16"] = df["residual_ppm"] * df["pl"]

    r = float(np.corrcoef(df["pred_ppm"], df["actual_ppm"])[0, 1])
    rmse = float(np.sqrt((df["residual_ppm"] ** 2).mean()))
    mae = float(df["residual_ppm"].abs().mean())

    # A naive benchmark: predict every club at the league average
    naive = df["actual_ppm"].mean()
    rmse_naive = float(np.sqrt(((df["actual_ppm"] - naive) ** 2).mean()))
    skill = 1 - (rmse / rmse_naive)

    # Implied optimal shrinkage. For a predictor with correlation r to the
    # truth, the variance-minimising blend puts weight r^2 on the signal.
    # Expressed in pseudo-matches against the 16-17 played this season.
    n_played = float(TABLE["pl"].mean())
    w_implied = (r ** 2) / max(1 - r ** 2, 1e-9) * n_played

    stats = {
        "subset": "all 20 clubs",
        "n": len(df),
        "correlation": r, "r_squared": r ** 2, "rmse_ppm": rmse,
        "mae_ppm": mae, "rmse_naive_ppm": rmse_naive, "skill_vs_naive": skill,
        "implied_prior_weight": w_implied, "n_played_mean": n_played,
    }
    return df.sort_values("residual_ppm"), stats


def _subset_stats(df: pd.DataFrame, label: str) -> dict:
    """Recompute the test statistics on a subset of clubs."""
    r = float(np.corrcoef(df["pred_ppm"], df["actual_ppm"])[0, 1])
    rmse = float(np.sqrt(((df["actual_ppm"] - df["pred_ppm"]) ** 2).mean()))
    naive = df["actual_ppm"].mean()
    rmse_naive = float(np.sqrt(((df["actual_ppm"] - naive) ** 2).mean()))
    n_played = float(df["pl"].mean())
    return {
        "subset": label, "n": len(df), "correlation": r, "r_squared": r ** 2,
        "rmse_ppm": rmse, "mae_ppm": float((df["actual_ppm"] - df["pred_ppm"]).abs().mean()),
        "rmse_naive_ppm": rmse_naive, "skill_vs_naive": 1 - rmse / rmse_naive,
        "implied_prior_weight": (r ** 2) / max(1 - r ** 2, 1e-9) * n_played,
        "n_played_mean": n_played,
    }


def robustness() -> pd.DataFrame:
    """
    The headline test includes two groups that weaken it:

    - the three promoted clubs, whose "prediction" is a crude baseline
      (the mean of the clubs they replaced) rather than real evidence
      about how team strength persists;
    - Manchester United, the subject of the analysis, whose residual is
      the largest in the league and would otherwise help set the very
      parameter used to forecast them.

    If the implied weight is stable across these subsets the test stands.
    If it is not, the headline number is an artefact.
    """
    full, _ = out_of_sample_test()
    rows = [_subset_stats(full, "All 20 clubs")]
    rows.append(_subset_stats(full[~full.team.isin(PROMOTED)],
                              "Excluding 3 promoted clubs"))
    rows.append(_subset_stats(full[full.team != TARGET],
                              "Excluding Manchester United"))
    rows.append(_subset_stats(
        full[(~full.team.isin(PROMOTED)) & (full.team != TARGET)],
        "Excluding both"))
    return pd.DataFrame(rows)


# ======================================================================
# 2. GOODNESS OF FIT (in-sample, stated as such)
# ======================================================================

def goodness_of_fit(n_sims: int = 40_000) -> pd.DataFrame:
    """
    Does the fitted model reproduce the league it was fitted to?

    This is in-sample and therefore weak evidence, but a model that
    cannot reproduce the observed scoring rate and result split is
    misspecified regardless of anything else.
    """
    model = estimate_strengths(TABLE, w_prior=17.0)
    rng = np.random.default_rng(99)

    ha = np.sqrt(model.home_advantage)
    lam_h = model.league_mean_goals * ha
    lam_a = model.league_mean_goals / ha
    gh = rng.poisson(lam_h, size=n_sims)
    ga = rng.poisson(lam_a, size=n_sims)

    observed_gpg = TABLE["gf"].sum() / (TABLE["pl"].sum() / 2)
    sim_gpg = float((gh + ga).mean())

    return pd.DataFrame([
        {"measure": "Goals per match", "model": round(sim_gpg, 2),
         "observed": round(observed_gpg, 2)},
        {"measure": "Home win rate", "model": round(float((gh > ga).mean()), 3),
         "observed": 0.432},
        {"measure": "Draw rate", "model": round(float((gh == ga).mean()), 3),
         "observed": 0.253},
        {"measure": "Away win rate", "model": round(float((gh < ga).mean()), 3),
         "observed": 0.315},
    ])


# ======================================================================
# 3. TODAY'S MATCH — a dated, falsifiable prediction
# ======================================================================

OPPONENT = "Nottingham Forest"
KICKOFF = "16:30 GMT, 27 December 2026, Old Trafford"


def match_prediction(home: str = TARGET, away: str = OPPONENT,
                     w_prior: float = 17.0) -> dict:
    model = estimate_strengths(TABLE, w_prior=w_prior)
    i, j = TEAM_IDX[home], TEAM_IDX[away]
    ha = np.sqrt(model.home_advantage)
    lam_h = (model.league_mean_goals * ha
             * model.attack[i] * model.defence[j])
    lam_a = model.league_mean_goals / ha * model.attack[j] * model.defence[i]

    k = np.arange(0, 11)
    joint = np.outer(poisson.pmf(k, lam_h), poisson.pmf(k, lam_a))
    p_home = float(np.tril(joint, -1).sum())
    p_draw = float(np.trace(joint))
    p_away = float(np.triu(joint, 1).sum())

    flat = [((a, b), float(joint[a, b])) for a in range(6) for b in range(6)]
    flat.sort(key=lambda x: -x[1])

    return {
        "fixture": f"{home} v {away}", "kickoff": KICKOFF,
        "lambda_home": lam_h, "lambda_away": lam_a,
        "p_home_win": p_home, "p_draw": p_draw, "p_away_win": p_away,
        "most_likely_scores": flat[:5],
        "expected_points": 3 * p_home + p_draw,
    }


# ======================================================================
# 4. FIXTURE LEVERAGE
# ======================================================================

def _table_after(result: str, opponent: str = OPPONENT) -> pd.DataFrame:
    """Return the league table as it would stand after one United result."""
    t = TABLE.copy()
    u, o = TEAM_IDX[TARGET], TEAM_IDX[opponent]
    pts = {"win": (3, 0), "draw": (1, 1), "loss": (0, 3)}[result]
    gls = {"win": (2, 0), "draw": (1, 1), "loss": (0, 2)}[result]

    for idx, p, gf, ga in ((u, pts[0], gls[0], gls[1]),
                           (o, pts[1], gls[1], gls[0])):
        t.loc[idx, "pl"] += 1
        t.loc[idx, "pts"] += p
        t.loc[idx, "gf"] += gf
        t.loc[idx, "ga"] += ga
        if p == 3:
            t.loc[idx, "w"] += 1
        elif p == 1:
            t.loc[idx, "d"] += 1
        else:
            t.loc[idx, "l"] += 1
    return t


def leverage_of_one_match(n_sims: int = 200_000) -> pd.DataFrame:
    """
    How much does a single result move the relegation probability?

    Recomputed from a modified table, so the opponent's points move too —
    a win is worth more than three points when it is taken off a rival.
    """
    import season_simulation as ss
    rows = []
    for result in ("win", "draw", "loss"):
        t = _table_after(result)
        orig_played, orig_remaining = ss.MATCHES_PLAYED, ss.MATCHES_REMAINING
        ss.MATCHES_PLAYED = int(t["pl"].sum() // 2)
        ss.MATCHES_REMAINING = (N_TEAMS * MATCHES_PER_TEAM // 2) - ss.MATCHES_PLAYED
        try:
            model = estimate_strengths(t, w_prior=17.0)
            pts, _, rank = simulate(t, model, n_sims=n_sims, n_schedules=60,
                                    seed=RNG_SEED + hash(result) % 1000)
            s = summarise(rank, pts)
        finally:
            ss.MATCHES_PLAYED, ss.MATCHES_REMAINING = orig_played, orig_remaining
        rows.append({"result": result, "p_relegated": s["p_relegated"],
                     "exp_points": s["mean_points"],
                     "exp_position": s["mean_position"]})
    df = pd.DataFrame(rows)
    base = 0.242
    df["change_vs_base_pp"] = (df["p_relegated"] - base) * 100
    return df


def survival_curve(n_sims: int = 120_000) -> pd.DataFrame:
    """
    P(relegation) as a function of points taken from the next six matches.

    Points are added to United and the matches marked played. Rivals are
    left unchanged, so this isolates United's own form rather than the
    whole run-in, and is the conservative reading.
    """
    import season_simulation as ss
    rows = []
    for got in (0, 2, 4, 6, 8, 10, 12, 18):
        t = TABLE.copy()
        u = TEAM_IDX[TARGET]
        t.loc[u, "pl"] += 6
        t.loc[u, "pts"] += got
        wins, rem = divmod(got, 3)
        t.loc[u, "w"] += wins
        t.loc[u, "d"] += rem
        t.loc[u, "l"] += 6 - wins - rem
        t.loc[u, "gf"] += got
        t.loc[u, "ga"] += max(0, 12 - got)

        orig_played, orig_remaining = ss.MATCHES_PLAYED, ss.MATCHES_REMAINING
        ss.MATCHES_PLAYED = int(np.ceil(t["pl"].sum() / 2))
        ss.MATCHES_REMAINING = (N_TEAMS * MATCHES_PER_TEAM // 2) - ss.MATCHES_PLAYED
        try:
            model = estimate_strengths(t, w_prior=17.0)
            pts, _, rank = simulate(t, model, n_sims=n_sims, n_schedules=40,
                                    seed=RNG_SEED + got * 31)
            s = summarise(rank, pts)
        finally:
            ss.MATCHES_PLAYED, ss.MATCHES_REMAINING = orig_played, orig_remaining
        rows.append({"points_from_next_6": got,
                     "p_relegated": s["p_relegated"],
                     "exp_final_points": s["mean_points"]})
    return pd.DataFrame(rows)


# ======================================================================
if __name__ == "__main__":
    pd.set_option("display.width", 200)

    print("=" * 78)
    print("MODULE 4 — VALIDATION, LEVERAGE, AND A DATED PREDICTION")
    print("=" * 78)

    print("\n1. OUT-OF-SAMPLE TEST")
    print("-" * 78)
    print("Predictor: 2025/26 goal rates only. Target: 2026/27 points to date.")
    print("No current-season information enters the prediction.\n")
    oos, stats = out_of_sample_test()
    print(f"  Correlation                    : {stats['correlation']:+.3f}")
    print(f"  R-squared                      : {stats['r_squared']:.3f}")
    print(f"  RMSE (points per match)        : {stats['rmse_ppm']:.3f}")
    print(f"  RMSE of a league-average guess : {stats['rmse_naive_ppm']:.3f}")
    print(f"  Skill versus that benchmark    : {stats['skill_vs_naive']:+.1%}")
    print(f"  Implied optimal prior weight   : {stats['implied_prior_weight']:.1f} matches")
    print()
    print("  Robustness — is that weight an artefact of who is included?")
    rb = robustness()
    for _, r in rb.iterrows():
        print(f"    {r['subset']:<30} n={int(r['n']):>2}  r={r['correlation']:+.3f}  "
              f"R2={r['r_squared']:.3f}  implied w={r['implied_prior_weight']:5.1f}")
    print()
    print("  Largest misses (actual minus predicted, points per match):")
    show = pd.concat([oos.head(4), oos.tail(3)])
    for _, r in show.iterrows():
        tag = "  <-- our subject" if r["team"] == TARGET else ""
        print(f"    {r['team']:<22} pred {r['pred_ppm']:.2f}  actual "
              f"{r['actual_ppm']:.2f}  resid {r['residual_ppm']:+.2f}"
              f"  ({r['residual_pts_16']:+.0f} pts){tag}")

    u = oos[oos.team == TARGET].iloc[0]
    print(f"\n  United: last season's strengths predicted "
          f"{u['pred_ppm'] * u['pl']:.0f} points from {u['pl']:.0f} matches. "
          f"They have {u['pts']:.0f}.")
    print(f"  That is a shortfall of {abs(u['residual_pts_16']):.0f} points — "
          f"the largest in the league.")

    print("\n2. GOODNESS OF FIT (in-sample)")
    print("-" * 78)
    print(goodness_of_fit().to_string(index=False))

    print("\n3. DATED PREDICTION — recorded before kick-off")
    print("-" * 78)
    m = match_prediction()
    print(f"  {m['fixture']}")
    print(f"  {m['kickoff']}")
    print(f"  Expected goals: United {m['lambda_home']:.2f}, "
          f"Forest {m['lambda_away']:.2f}")
    print(f"  United win : {m['p_home_win']:.1%}")
    print(f"  Draw       : {m['p_draw']:.1%}")
    print(f"  Forest win : {m['p_away_win']:.1%}")
    print(f"  United expected points: {m['expected_points']:.2f}")
    print("  Most likely scores:")
    for (a, b), p in m["most_likely_scores"]:
        print(f"    {a}-{b}  {p:.1%}")

    print("\n4. FIXTURE LEVERAGE — what today's result is worth")
    print("-" * 78)
    lev = leverage_of_one_match()
    for _, r in lev.iterrows():
        print(f"  {r['result']:<6} -> P(relegation) {r['p_relegated']:6.1%}   "
              f"({r['change_vs_base_pp']:+.1f} pp vs 24.2%)   "
              f"E[final pts] {r['exp_points']:.1f}")
    swing = (lev.loc[lev.result == "loss", "p_relegated"].iloc[0]
             - lev.loc[lev.result == "win", "p_relegated"].iloc[0]) * 100
    print(f"\n  Swing between a win and a defeat: {swing:.1f} percentage points.")

    print("\n5. SURVIVAL CURVE — points from the next six matches")
    print("-" * 78)
    sc = survival_curve()
    for _, r in sc.iterrows():
        bar = "#" * int(round(r["p_relegated"] * 50))
        print(f"  {int(r['points_from_next_6']):>2} pts -> "
              f"P(releg) {r['p_relegated']:6.1%}  {bar}")

    robustness().to_csv(f"{OUT}/out_of_sample_robustness.csv", index=False)
    oos.to_csv(f"{OUT}/out_of_sample_test.csv", index=False)
    pd.DataFrame([stats]).to_csv(f"{OUT}/out_of_sample_stats.csv", index=False)
    goodness_of_fit().to_csv(f"{OUT}/goodness_of_fit.csv", index=False)
    pd.DataFrame([{k: v for k, v in m.items() if k != "most_likely_scores"}]
                 ).to_csv(f"{OUT}/match_prediction.csv", index=False)
    lev.to_csv(f"{OUT}/fixture_leverage.csv", index=False)
    sc.to_csv(f"{OUT}/survival_curve.csv", index=False)
    print("\nSaved module 4 outputs to data/")
