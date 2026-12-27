"""
Manchester United plc (NYSE: MANU) — Equity Research
Module 1: Premier League season outcome simulation

Purpose
-------
Produce a probability distribution over Manchester United's final 2026/27
Premier League position. That distribution is the primary driver of the
valuation, because league position determines:

  (a) merit payments in the current season,
  (b) UEFA competition qualification for the following season, and
  (c) whether the club suffers the relegation revenue cliff.

The central modelling problem
-----------------------------
United are 20th on 0.69 points per match. They finished 3rd on 71 points
in 2025/26, and Transfermarkt values the current squad at EUR 920.8m, the
fifth-highest in the division. Any forecast must weigh 16 matches of
disastrous form against strong evidence of underlying quality.

How much weight you give the prior is the whole question, and it is what
separates the quoted probabilities in the market:

    Bookmakers (4/1, Dec 26)        ~20%
    Prediction markets (Kalshi)     ~19%
    tablepredictor.co.uk model       20.4%
    Opta model (Dec 3)              ~38-39%

We therefore do not assert a single number. We parameterise the prior
weight, report relegation probability across its full range, and invert
the model to recover the prior weight each quoted probability implies.
The valuation is then run across that range.

Method
------
Independent-Poisson goals model. Team attack and defence strengths are
posterior means of a conjugate Gamma-Poisson, blending:
  - 2026/27 goals to date,
  - 2025/26 full-season goals (promoted clubs: a promoted-club baseline),
  - the league mean (a light regulariser).

Remaining fixtures are a balanced completion of the double round-robin,
redrawn repeatedly to integrate out schedule uncertainty.

Data as at 26 December 2026.
"""

import numpy as np
import pandas as pd
from dataclasses import dataclass

RNG_SEED = 20261227
N_TEAMS = 20
MATCHES_PER_TEAM = 38
TARGET = "Manchester United"

# Externally quoted relegation probabilities, for model calibration
MARKET_QUOTES = {
    "Bookmakers (4/1, 26 Dec)": 0.200,
    "Kalshi prediction market": 0.190,
    "tablepredictor.co.uk": 0.204,
    "Opta (3 Dec)": 0.385,
}


# ----------------------------------------------------------------------
# 1. Data
# ----------------------------------------------------------------------

TABLE = pd.DataFrame(
    [
        # team,                   pos, pl,  w,  d,  l,  gf,  ga, pts
        ("Arsenal",                 1, 16, 11,  4,  1,  28,  14,  37),
        ("Brighton",                2, 17, 10,  3,  4,  33,  11,  33),
        ("Manchester City",         3, 16,  9,  4,  3,  32,  21,  31),
        ("Liverpool",               4, 16,  8,  5,  3,  23,  16,  29),
        ("Aston Villa",             5, 17,  7,  7,  3,  31,  23,  28),
        ("Leeds United",            6, 17,  7,  6,  4,  22,  14,  27),
        ("Brentford",               7, 17,  6,  8,  3,  29,  17,  26),
        ("Newcastle United",        8, 16,  7,  4,  5,  25,  21,  25),
        ("Hull City",               9, 16,  6,  6,  4,  22,  16,  24),
        ("Chelsea",                10, 16,  7,  2,  7,  30,  29,  23),
        ("Tottenham Hotspur",      11, 17,  6,  5,  6,  18,  17,  23),
        ("Bournemouth",            12, 17,  6,  5,  6,  22,  23,  23),
        ("Everton",                13, 17,  4,  7,  6,  18,  23,  19),
        ("Nottingham Forest",      14, 16,  4,  6,  6,  17,  21,  18),
        ("Coventry City",          15, 16,  5,  1, 10,  17,  34,  16),
        ("Sunderland",             16, 17,  3,  6,  8,  14,  25,  15),
        ("Fulham",                 17, 17,  2,  7,  8,  15,  24,  13),
        ("Ipswich Town",           18, 17,  3,  4, 10,  18,  35,  13),
        ("Crystal Palace",         19, 16,  3,  3, 10,  22,  38,  12),
        ("Manchester United",      20, 16,  2,  5,  9,  21,  35,  11),
    ],
    columns=["team", "pos", "pl", "w", "d", "l", "gf", "ga", "pts"],
)

# Final 2025/26 Premier League table (38 matches each)
PRIOR_SEASON = {
    "Arsenal":            (71, 27, 85),
    "Manchester City":    (77, 35, 78),
    "Manchester United":  (69, 50, 71),
    "Aston Villa":        (56, 49, 65),
    "Liverpool":          (63, 53, 60),
    "Bournemouth":        (58, 54, 57),
    "Sunderland":         (42, 48, 54),
    "Brighton":           (52, 46, 53),
    "Brentford":          (55, 52, 53),
    "Chelsea":            (58, 52, 52),
    "Fulham":             (47, 51, 52),
    "Newcastle United":   (53, 55, 49),
    "Everton":            (47, 50, 49),
    "Leeds United":       (49, 56, 47),
    "Crystal Palace":     (41, 51, 45),
    "Nottingham Forest":  (48, 51, 44),
    "Tottenham Hotspur":  (48, 57, 41),
    # Relegated 2025/26 — used to set the promoted-club baseline
    "_West Ham United":   (46, 65, 39),
    "_Burnley":           (38, 75, 22),
    "_Wolverhampton":     (27, 68, 20),
}

# Clubs promoted into 2026/27 have no Premier League prior season.
# Baseline: the mean record of the three clubs they replaced. Promoted
# clubs have historically performed close to the clubs they displace.
PROMOTED = ["Hull City", "Coventry City", "Ipswich Town"]

TEAMS = TABLE["team"].tolist()
TEAM_IDX = {t: i for i, t in enumerate(TEAMS)}


def validate_inputs(df: pd.DataFrame) -> None:
    assert len(df) == N_TEAMS, f"expected {N_TEAMS} teams, got {len(df)}"
    assert (df["w"] + df["d"] + df["l"] == df["pl"]).all(), "W+D+L != Played"
    assert (df["w"] * 3 + df["d"] == df["pts"]).all(), "points inconsistent"
    assert df["gf"].sum() == df["ga"].sum(), "league GF != GA"
    assert df["pl"].sum() % 2 == 0, "aggregate played count must be even"
    # Prior season must cover every current club
    for t in TEAMS:
        assert t in PRIOR_SEASON or t in PROMOTED, f"no prior for {t}"
    # Prior season table must itself balance
    gf_p = sum(v[0] for v in PRIOR_SEASON.values())
    ga_p = sum(v[1] for v in PRIOR_SEASON.values())
    assert gf_p == ga_p, f"prior season GF {gf_p} != GA {ga_p}"
    assert len(PRIOR_SEASON) == N_TEAMS, "prior season needs 20 clubs"


validate_inputs(TABLE)

MATCHES_PLAYED = TABLE["pl"].sum() // 2
MATCHES_REMAINING = (N_TEAMS * MATCHES_PER_TEAM // 2) - MATCHES_PLAYED


def prior_rates() -> tuple[np.ndarray, np.ndarray]:
    """Per-match scoring and conceding rates from the prior season."""
    promoted_gf = np.mean([PRIOR_SEASON[k][0] for k in PRIOR_SEASON
                           if k.startswith("_")])
    promoted_ga = np.mean([PRIOR_SEASON[k][1] for k in PRIOR_SEASON
                           if k.startswith("_")])
    gf, ga = [], []
    for t in TEAMS:
        if t in PROMOTED:
            gf.append(promoted_gf / MATCHES_PER_TEAM)
            ga.append(promoted_ga / MATCHES_PER_TEAM)
        else:
            gf.append(PRIOR_SEASON[t][0] / MATCHES_PER_TEAM)
            ga.append(PRIOR_SEASON[t][1] / MATCHES_PER_TEAM)
    return np.array(gf), np.array(ga)


PRIOR_GF_RATE, PRIOR_GA_RATE = prior_rates()


# ----------------------------------------------------------------------
# 2. Strength estimation
# ----------------------------------------------------------------------

@dataclass
class StrengthModel:
    attack: np.ndarray        # relative scoring rate, league mean = 1.0
    defence: np.ndarray       # relative conceding rate, league mean = 1.0
    league_mean_goals: float
    home_advantage: float
    w_prior: float
    w_mean: float


def estimate_strengths(df: pd.DataFrame, w_prior: float,
                       w_mean: float = 4.0,
                       home_advantage: float = 1.20) -> StrengthModel:
    """
    Posterior attack/defence strengths.

    For each team the posterior per-match rate is a precision-weighted
    blend of this season's record, last season's record, and the league
    mean:

        rate = (goals_this_season + w_prior * prior_rate
                + w_mean * league_rate) / (n_played + w_prior + w_mean)

    Parameters
    ----------
    w_prior : float
        Pseudo-matches of weight on the prior season. This is the model's
        key judgement. 0 takes the current table at face value; 17 gives
        last season roughly equal weight to this season's 16-17 matches.
        Applied identically to every club, so no team is advantaged.
    w_mean : float
        Light shrinkage toward the league mean, guarding against extreme
        estimates from small samples. Held fixed.
    home_advantage : float
        Home/away ratio of expected goals. Applied symmetrically as
        sqrt(h) to the home side and 1/sqrt(h) to the away side, so the
        ratio is h and the match total is unchanged. Applying it to the
        home side alone would inflate total goals by ~10%.
    """
    n = df["pl"].to_numpy(dtype=float)
    gf = df["gf"].to_numpy(dtype=float)
    ga = df["ga"].to_numpy(dtype=float)
    league_rate = gf.sum() / n.sum()

    denom = n + w_prior + w_mean
    attack_rate = (gf + w_prior * PRIOR_GF_RATE + w_mean * league_rate) / denom
    defence_rate = (ga + w_prior * PRIOR_GA_RATE + w_mean * league_rate) / denom

    return StrengthModel(
        attack=attack_rate / league_rate,
        defence=defence_rate / league_rate,
        league_mean_goals=league_rate,
        home_advantage=home_advantage,
        w_prior=w_prior,
        w_mean=w_mean,
    )


# ----------------------------------------------------------------------
# 3. Remaining fixtures
# ----------------------------------------------------------------------

def build_remaining_fixtures(df: pd.DataFrame, rng: np.random.Generator):
    """
    Build a valid set of remaining fixtures: a balanced completion of the
    double round-robin consistent with each club's remaining match count.
    Each ordered pair (home, away) appears at most once and home/away
    games are split as evenly as the counts allow.
    """
    remaining = MATCHES_PER_TEAM - df["pl"].to_numpy(dtype=int)

    home_quota = remaining // 2
    leftover = remaining - 2 * home_quota
    shortfall = MATCHES_REMAINING - home_quota.sum()
    odd_teams = np.flatnonzero(leftover == 1)
    assert shortfall <= len(odd_teams), "cannot balance home/away quotas"
    if shortfall > 0:
        home_quota[rng.choice(odd_teams, size=shortfall, replace=False)] += 1
    away_quota = remaining - home_quota
    assert home_quota.sum() == away_quota.sum() == MATCHES_REMAINING

    for _ in range(2000):
        h_left, a_left = home_quota.copy(), away_quota.copy()
        used = np.zeros((N_TEAMS, N_TEAMS), dtype=bool)
        fixtures, ok = [], True

        while len(fixtures) < MATCHES_REMAINING:
            cand = np.flatnonzero(h_left > 0)
            if cand.size == 0:
                ok = False
                break
            h = cand[np.argmax(h_left[cand])]
            elig = np.flatnonzero((a_left > 0) & (~used[h]))
            elig = elig[elig != h]
            if elig.size == 0:
                ok = False
                break
            w = a_left[elig].astype(float)
            a = rng.choice(elig, p=w / w.sum())
            fixtures.append((h, a))
            used[h, a] = True
            h_left[h] -= 1
            a_left[a] -= 1

        if ok and len(fixtures) == MATCHES_REMAINING:
            arr = np.array(fixtures, dtype=np.int16)
            return arr[:, 0], arr[:, 1]

    raise RuntimeError("failed to construct a valid remaining fixture list")


# ----------------------------------------------------------------------
# 4. Simulation
# ----------------------------------------------------------------------

def simulate(df, model, n_sims, n_schedules=60, seed=RNG_SEED):
    """Monte Carlo the remainder of the season. Returns points, gd, rank."""
    rng = np.random.default_rng(seed)
    base_pts = df["pts"].to_numpy(dtype=np.int32)
    base_gd = (df["gf"] - df["ga"]).to_numpy(dtype=np.int32)
    base_gf = df["gf"].to_numpy(dtype=np.int32)

    points = np.empty((n_sims, N_TEAMS), dtype=np.int32)
    gd = np.empty((n_sims, N_TEAMS), dtype=np.int32)
    gf_tot = np.empty((n_sims, N_TEAMS), dtype=np.int32)

    per = np.full(n_schedules, n_sims // n_schedules, dtype=int)
    per[: n_sims % n_schedules] += 1
    cursor = 0

    for s in range(n_schedules):
        m = int(per[s])
        if m == 0:
            continue
        home, away = build_remaining_fixtures(df, rng)
        n_fix = home.size

        ha = np.sqrt(model.home_advantage)
        lam_h = (model.league_mean_goals * ha
                 * model.attack[home] * model.defence[away])
        lam_a = (model.league_mean_goals / ha
                 * model.attack[away] * model.defence[home])

        gh = rng.poisson(lam_h, size=(m, n_fix))
        ga_ = rng.poisson(lam_a, size=(m, n_fix))

        hp = np.where(gh > ga_, 3, np.where(gh == ga_, 1, 0)).astype(np.float32)
        ap = np.where(ga_ > gh, 3, np.where(gh == ga_, 1, 0)).astype(np.float32)

        H = np.zeros((n_fix, N_TEAMS), dtype=np.float32)
        A = np.zeros((n_fix, N_TEAMS), dtype=np.float32)
        H[np.arange(n_fix), home] = 1.0
        A[np.arange(n_fix), away] = 1.0

        ghf, gaf = gh.astype(np.float32), ga_.astype(np.float32)
        pts_blk = hp @ H + ap @ A
        gf_blk = ghf @ H + gaf @ A
        ga_blk = gaf @ H + ghf @ A

        points[cursor:cursor + m] = base_pts + np.rint(pts_blk).astype(np.int32)
        gd[cursor:cursor + m] = base_gd + np.rint(gf_blk - ga_blk).astype(np.int32)
        gf_tot[cursor:cursor + m] = base_gf + np.rint(gf_blk).astype(np.int32)
        cursor += m

    # Rank on points, then goal difference, then goals scored
    key = (points.astype(np.int64) * 10_000_000
           + (gd.astype(np.int64) + 200) * 10_000
           + gf_tot.astype(np.int64))
    order = np.argsort(-key, axis=1, kind="stable")
    rank = np.empty_like(order)
    rank[np.arange(points.shape[0])[:, None], order] = \
        np.arange(1, N_TEAMS + 1)[None, :]
    return points, gd, rank.astype(np.int8)


def summarise(rank, points, team=TARGET) -> dict:
    i = TEAM_IDX[team]
    r, p = rank[:, i], points[:, i]
    return {
        "team": team,
        "n_sims": int(rank.shape[0]),
        "mean_points": float(p.mean()),
        "p5_points": float(np.percentile(p, 5)),
        "p95_points": float(np.percentile(p, 95)),
        "mean_position": float(r.mean()),
        "p_relegated": float((r >= 18).mean()),
        "p_bottom": float((r == 20).mean()),
        "p_ucl_top4": float((r <= 4).mean()),
        "p_ucl_top5": float((r <= 5).mean()),
        "p_europe_top7": float((r <= 7).mean()),
        "p_top_half": float((r <= 10).mean()),
        "position_dist": np.bincount(r, minlength=21)[1:].astype(float) / rank.shape[0],
    }


# ----------------------------------------------------------------------
# 5. Calibration against quoted probabilities
# ----------------------------------------------------------------------

def prior_weight_curve(df, w_values, n_sims=400_000) -> pd.DataFrame:
    """Relegation probability as a function of the prior weight."""
    rows = []
    for w in w_values:
        model = estimate_strengths(df, w_prior=w)
        pts, _, rank = simulate(df, model, n_sims=n_sims, n_schedules=120,
                                seed=RNG_SEED + int(w * 13) + 1)
        s = summarise(rank, pts)
        rows.append({
            "w_prior": w,
            "p_relegated": s["p_relegated"],
            "p_bottom": s["p_bottom"],
            "p_top_half": s["p_top_half"],
            "p_ucl_top5": s["p_ucl_top5"],
            "mean_points": s["mean_points"],
            "mean_position": s["mean_position"],
        })
        print(f"  w_prior={w:5.1f}  P(releg)={s['p_relegated']:6.1%}   "
              f"E[pts]={s['mean_points']:5.1f}   E[pos]={s['mean_position']:4.1f}")
    return pd.DataFrame(rows)


def implied_prior_weight(curve: pd.DataFrame, target_p: float) -> float:
    """Interpolate the prior weight implied by a quoted probability."""
    c = curve.sort_values("p_relegated")
    if target_p <= c["p_relegated"].min():
        return float("nan")
    if target_p >= c["p_relegated"].max():
        return float("nan")
    return float(np.interp(target_p, c["p_relegated"], c["w_prior"]))


if __name__ == "__main__":
    print("=" * 74)
    print("MANCHESTER UNITED plc — PREMIER LEAGUE SEASON SIMULATION")
    print("=" * 74)
    print(f"Table date        : 26 December 2026")
    print(f"Matches played    : {MATCHES_PLAYED} of 380   "
          f"(remaining: {MATCHES_REMAINING})")
    u = TABLE.loc[TABLE.team == TARGET].iloc[0]
    print(f"United            : {u.pts} pts from {u.pl} "
          f"({u.pts / u.pl:.2f} ppm), GD {u.gf - u.ga:+d}, 20th")
    print(f"United 2025/26    : 71 pts, 3rd, GF 69 GA 50")
    print()

    # --- Prior-weight curve: the core calibration ----------------------
    print("Relegation probability vs weight on last season's form")
    print("(w_prior = pseudo-matches of prior-season information)")
    W_GRID = [0, 2, 4, 6, 8, 11, 14, 17, 21, 26, 32, 38, 48, 60]
    curve = prior_weight_curve(TABLE, W_GRID, n_sims=400_000)
    print()

    print("Prior weight implied by each quoted probability:")
    implied = []
    for label, p in MARKET_QUOTES.items():
        w = implied_prior_weight(curve, p)
        implied.append({"source": label, "p_relegated": p, "implied_w_prior": w})
        shown = f"{w:.1f} matches" if np.isfinite(w) else "outside model range"
        print(f"  {label:<28} {p:5.1%}  ->  w_prior = {shown}")
    print()

    # --- Base case ------------------------------------------------------
    # Set to the prior weight implied by Opta, the most sophisticated
    # publicly quoted model, rounded. See report for justification.
    W_BASE = 17.0
    print(f"BASE CASE: w_prior = {W_BASE} (last season ~ equal weight to this)")
    model = estimate_strengths(TABLE, w_prior=W_BASE)
    i = TEAM_IDX[TARGET]
    print(f"  League scoring rate  : {model.league_mean_goals:.3f} goals/team/match")
    print(f"  United attack index  : {model.attack[i]:.3f}")
    print(f"  United defence index : {model.defence[i]:.3f}  (>1 = leaky)")
    print()

    # Identical seed and settings to the curve's w=17 point, so the
    # headline probability and the published chart agree by construction.
    pts, gdiff, rank = simulate(TABLE, model, n_sims=400_000, n_schedules=120,
                                seed=RNG_SEED + int(W_BASE * 13) + 1)
    base = summarise(rank, pts)
    print(f"  Expected final points   : {base['mean_points']:.1f} "
          f"(90% CI {base['p5_points']:.0f}-{base['p95_points']:.0f})")
    print(f"  Expected final position : {base['mean_position']:.1f}")
    print(f"  P(relegation)           : {base['p_relegated']:.1%}")
    print(f"  P(finish bottom)        : {base['p_bottom']:.1%}")
    print(f"  P(top 5 / UCL)          : {base['p_ucl_top5']:.1%}")
    print(f"  P(top 7 / Europe)       : {base['p_europe_top7']:.1%}")
    print(f"  P(top half)             : {base['p_top_half']:.1%}")
    print()

    releg = pd.DataFrame({
        "team": TEAMS,
        "points": TABLE["pts"].to_numpy(),
        "played": TABLE["pl"].to_numpy(),
        "p_relegated": (rank >= 18).mean(axis=0),
        "exp_points": pts.mean(axis=0),
        "exp_position": rank.mean(axis=0),
    }).sort_values("p_relegated", ascending=False)

    print("Relegation probability, all clubs (base case):")
    for _, r in releg.head(8).iterrows():
        print(f"  {r['team']:<22}{r['points']:>3.0f} pts  "
              f"{r['p_relegated']:>6.1%}   E[pts] {r['exp_points']:5.1f}")
    print()

    out = "/home/claude/manu_project/data"
    np.save(f"{out}/rank_base.npy", rank)
    np.save(f"{out}/points_base.npy", pts)
    curve.to_csv(f"{out}/prior_weight_curve.csv", index=False)
    pd.DataFrame(implied).to_csv(f"{out}/implied_prior_weight.csv", index=False)
    releg.to_csv(f"{out}/league_relegation_probs.csv", index=False)
    pd.DataFrame({
        "position": np.arange(1, 21),
        "probability": base["position_dist"],
    }).to_csv(f"{out}/position_distribution.csv", index=False)
    pd.DataFrame([base]).drop(columns=["position_dist"]).to_csv(
        f"{out}/base_case_summary.csv", index=False)

    print("Saved simulation outputs to data/")
