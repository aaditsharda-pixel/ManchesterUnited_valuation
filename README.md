# Manchester United plc — relegation risk and equity valuation

Two-state equity valuation of Manchester United plc (NYSE: MANU), with a Monte Carlo
season model to estimate the probability that drives it.

Data as at **26 December 2026**. Market price $22.53 (24 December close).

---

## The question

United are bottom of the Premier League at Christmas. Thirty of the thirty-four clubs
who have ever been in that position went down.

Published relegation forecasts ranged from **20%** (bookmakers) to **38.5%** (Opta) —
a gap too wide to split, and large enough to move the equity by about 20%.

## Headline results

| | |
| --- | --- |
| Probability of relegation | **23.7%** |
| Expected final position | 15.6 |
| Expected final points | 39.6 (90% interval: 30–50) |
| Fair value per share | **$22.13** |
| Market price | $22.53 |
| Value if they survive | $27.16 (+20.6%) |
| Value if relegated | $5.93 (−73.7%) |
| Reward-to-risk | **0.28x** |
| Market-implied relegation probability | 21.8% |

The conclusion is not that the stock is mispriced. It is that it is **fairly priced and
badly shaped** — the equity market has converged on the betting market, and you are not
paid for the uncertainty.

---

## The method, and why the disagreement reduces to one number

Goals are independent Poisson draws with club attack and defence strength indices and a
symmetric home-advantage factor (×√h home, ÷√h away, so the factor redistributes goals
rather than creating them).

Strengths use conjugate Gamma-Poisson shrinkage: the posterior rate blends this season,
last season and the league mean, weighted in **pseudo-matches**. That single parameter —
how much last season is worth — is what separates every published forecast.

![Calibration curve](social/2_calibration.png)

| Weight on last season | Implied relegation probability |
| --- | --- |
| 6.8 matches | 38.5% — reproduces Opta |
| **17 matches** | **23.7% — base case** |
| 23.1 matches | 20.0% — reproduces the bookmakers |

Seasons are simulated **400,000 times** across **120 independently redrawn
degree-constrained fixture completions**, so schedule luck is integrated out rather than
held fixed. Simulation is vectorised through incidence-matrix matmuls.

## Validating the parameter out of sample

The base case of 17 was chosen by judgement. It was then tested: predict each club's
2026/27 points per match from 2025/26 goal rates alone, using no current-season data.

![Out-of-sample test](social/1_out_of_sample.png)

| Sample | Clubs | Correlation | R² | Implied weight |
| --- | --- | --- | --- | --- |
| All clubs | 20 | +0.590 | 0.348 | 8.8 |
| Excluding promoted clubs | 17 | +0.613 | 0.376 | 10.0 |
| **Excluding Manchester United** | 19 | **+0.727** | 0.528 | **18.5** |
| Excluding both | 16 | +0.777 | 0.603 | 25.2 |

Manchester United alone drag the league-wide correlation from 0.73 to 0.59. They sit
**16 points below prediction**, the largest shortfall in the division.

Excluding the subject is the correct choice when calibrating a prior you will then apply
to that subject, and it implies **18.5 matches** — within one and a half of the 17 chosen
beforehand.

The honest caveat cuts the other way: the same test says United are the biggest anomaly
in the league. If that reflects something structurally broken rather than variance, the
weight applied to them specifically should be lower, moving the estimate toward Opta.

## Does the engine reproduce the league?

| Measure | Model | Observed |
| --- | --- | --- |
| Goals per match | 2.790 | 2.770 |
| Home win rate | 42.9% | 43.2% |
| Draw rate | 25.2% | 25.3% |
| Away win rate | 31.9% | 31.5% |

This check caught a real error on its first run: home advantage had been applied to the
home side only, which created goals rather than redistributing them and inflated scoring
by 10%. Fixing it moved the headline from 24.2% to 23.7%.

## Valuation

A DCF is the wrong tool — unlevered free cash flow is negative in every projected year of
both scenarios. The £3.9bn market capitalisation is scarcity and control value, so the
model underwrites it on EV/Revenue against a comparable set, with a DCF as cross-check.

![Market-implied probability](social/3_market_implied.png)

Because there are two states, value is linear in the probability, so the relationship
inverts: the $22.53 market price implies a 21.8% chance of the drop.

## What a single match is worth

![Survival curve](social/4_survival_curve.png)

Re-running the simulation from the table as it would stand after each result gives a
**21 percentage point** swing in survival probability between a win and a defeat — about
$780m of equity value on one afternoon.

---

## Repository layout

```
analysis/
  season_simulation.py        Monte Carlo season model
  valuation_model.py          two-state valuation, PL payments, comps, WACC
  fan_case_analysis.py        base rates, xG diagnosis, January, takeover option
  validation_and_leverage.py  out-of-sample test, goodness of fit, fixture leverage
  verify.py                   62 checks recomputing every figure from primary inputs
  build_workbook.py           writes the 15-tab Excel model
data/                         all outputs as CSV
model/                        15-tab Excel valuation model, 507 formulas
social/                       charts
```

## Running it

Python 3.11+ · `numpy`, `pandas`, `scipy`, `openpyxl`

```bash
python analysis/season_simulation.py
python analysis/valuation_model.py
python analysis/fan_case_analysis.py
python analysis/validation_and_leverage.py
python analysis/verify.py            # expect: all 62 checks passed
python analysis/build_workbook.py
```

`verify.py` recomputes each published figure from primary inputs rather than importing it
from the models, so it fails if a model changes and a stated number does not.

## Sources

Premier League tables and results; club annual report and quarterly filings for revenue,
net debt and EBITDA guidance; published broadcast payment data for the central payment
ladder; Forbes club valuations for the comparable set; Opta and public betting markets for
the benchmark probabilities.

## Caveats

Points-based relegation forecasting cannot see injuries, managerial change, or transfer
activity. The January window is modelled as a scenario, not a prediction. The takeover
option is valued only within the survival branch. Figures are as at 26 December 2026 and
will move.
