# Metrics and gates — how do I know this model works?

Distilled from the NBA model-validation-harness spec/plan (the only source
that designs a validation harness from first principles), the shipped
`sdv-model-reviewer` agent (the authoritative statement of the gate/leakage/
metric-fit rules — this file expands it, never contradicts it), and real
gate tests + fixture READMEs already committed in `sdv-py`. Every rule below
cites the file it came from; an uncited claim here should be treated as
invented. Metric names, thresholds, and code identifiers are quoted
verbatim from source — do not take a paraphrase over the cited line.

Shorthand used in citations:

| Shorthand | Source (repo path, or an internal note) |
|---|---|
| `reviewer.md` | `sportsdataverse-org/sdv-toolkit/agents/sdv-model-reviewer.md` |
| `harness-design.md` | the maintainers' NBA model validation harness design (internal, 2026-07-01) |
| `harness-plan.md` | the maintainers' NBA model validation harness plan (internal, 2026-07-01) |
| `metrics.py` | `sdv-py/sportsdataverse/_common/metrics.py` |
| `cfb-ratings-oracle.py` | `sdv-py/tests/cfb/test_cfb_ratings_oracle.py` |
| `cfb-prediction-backtest.py` | `sdv-py/tests/cfb/test_cfb_prediction_backtest.py` |
| `cfb-season-odds-calibration.py` | `sdv-py/tests/cfb/test_cfb_season_odds_calibration.py` |
| `cfb-ratings-parity-ship.md` | `sdv-py/dev/session-notes/2026-07-28-cfb-ratings-parity-ship.md` |
| `mbb-prediction-backtest.py` | `sdv-py/tests/mbb/test_mbb_prediction_backtest.py` |
| `mbb_prediction/README.md` | `sdv-py/tests/fixtures/mbb_prediction/README.md` |
| `nhl_player_impact/README.md` | `sdv-py/tests/fixtures/nhl_player_impact/README.md` |
| `cfb_prediction/README.md` | `sdv-py/tests/fixtures/cfb_prediction/README.md` |
| `ncaa-crosswalk-test.py` | `sdv-py/tests/mbb/test_ncaa_espn_team_crosswalk.py` |
| `player-value-oracle.py` | `sdv-py/tests/mbb/test_mbb_player_value_oracle.py` |

`data-sources.md` §4 in this same skill already catalogs the oracle
fixtures and several of their gate values — this file is about *how* gates
work, not a second copy of that catalog; cross-reference it rather than
re-deriving numbers it already states.

---

## 1. Metric selection by model type

`reviewer.md` §3 (`metric-fit` lens) is the authoritative statement:
probabilities get Brier and/or log-loss **plus** a calibration table (a good
Brier score can hide miscalibration), with **in-game WP specifically
requiring per-time-bucket calibration**; point predictions (spread/total)
get MAE vs the closing market line with the sign convention handled
explicitly; ratings get Spearman rank correlation plus MAE vs the external
oracle; simulators get retrospective calibration (advancement at
~predicted rates, slope band) with seeded RNG. Flag a metric that doesn't
match the model's output type — RMSE alone on a probability column, or no
calibration check on anything that outputs a probability (`reviewer.md`
§3, "in-game WP → per-time-bucket calibration").

The shared implementation every per-sport `*_prediction_constants` /
`*_projection_constants` module re-exports lives in exactly one place —
`metrics.py` — six functions: `brier_score(y_true, p_pred)`,
`log_loss_score(y_true, p_pred, eps=1e-15)`, `spearman_corr(a, b)`,
`mae(a, b)`, `calibration_table(y_true, p_pred, n_bins=10)` (returns a
`polars.DataFrame` with `bin_mid, mean_pred, mean_actual, n`), and
`as_of_ratings_split(results, cutoff_date)` — extracted because these six
were duplicated verbatim across every league before consolidation
(`metrics.py:1-8, 23-163`).

### First compare with three simple baselines, on the same held-out rows

A metric means nothing alone. A Brier of 0.21 is good where a constant scores 0.25 and
poor where home field alone already scores 0.21. Score all of these on exactly the rows the
model is scored on, each fitted only on earlier data:

| Baseline | What it is | What losing to it means |
|---|---|---|
| Constant | the training base rate (probability) or mean (margin, total, rate) | the model has no signal, or a sign or join is wrong |
| Home field | the constant plus one home-edge term | the features add nothing to knowing who hosts |
| Elo | §"Paired comparisons" in `methods.md`, constants fitted on the training seasons | the model is not worth its features |

Report the paired difference with an interval that resamples whole games (weeks or
slates where games share a date), not two scores side by side. Where a row does not
apply, use the nearest equivalent and say so: no home field at a neutral-site event;
for a player model, the league mean and the player's last value shrunk to it.

**When a leak check finds something, stop.** Fix it, throw away every score computed before
the fix, and score the baselines and the model again. Do not tune, compare or publish in
between. A result well past the closing line or the published oracle counts as a hit until
it is traced.

### Probabilities → Brier + calibration table

`brier_score` is mean squared error between predicted probability and the
binary outcome; `calibration_table` buckets predictions into `n_bins`
equal-width bins and reports `mean_pred` vs `mean_actual` per bin
(`metrics.py:23-40, 107-143`). A win-probability gate is not just a Brier
floor — `mbb-prediction-backtest.py` gates the win-prob **calibration
slope** on neutral courts to `0.9 <= slope <= 1.1`
(`mbb-prediction-backtest.py:185-202`), and the NBA in-game WP gate does the
same at `[0.85, 1.15]` (`sdv-py/tests/nba/test_nba_in_game_wp.py:120-124`) —
both are the calibration-table idea collapsed to one number via a
regression-slope statistic, not a replacement for the binned table. Neither
exemplar is the agent's **per-time-bucket** in-game-WP calibration above:
both bin on predicted-*probability*, not on time/clock-bucket, so treat
them as calibration-slope instances, not as evidence the per-time-bucket
rule is already satisfied.

#### Score one perspective per game, and report that side's residual

A team-game panel holds each game twice, as `(p, y)` for home and `(1 − p, 1 − y)`
for away. Scoring both rows looks harmless, because Brier and log loss come out
identical. It still does two kinds of damage:

- **The calibration table turns symmetric, and can hide a home bias.** Bin b of
  the pooled table mirrors bin 1 − b, and the pooled mean residual is exactly 0
  for any model, so neither can show a side bias. Inside a bin, the away rows
  that land there can offset the home rows. In 20,000 simulated games, a model
  that overrates home teams by 5 points showed 0.650 predicted vs 0.608 actual
  in the 0.6 bin on home rows; pooled with the away rows, the same bin read
  0.650 vs 0.654. How much cancels depends on how the bias spreads across bins.
- **n doubles without new information.** A row-based SE on a statistic both
  rows feed (Brier, log loss, a mean residual) treats 2n mirrored rows as
  independent, roughly √2 too narrow. The factor is not universal (a mirror row
  can land in another calibration bin), so take intervals from a game-clustered
  resample rather than rescaling.

Gate on one perspective per game: home, or a fixed side for neutral sites; for
in-game WP, one per game and time point, so the per-time-bucket table survives.
Then report the mean residual `mean(y − p)` on that scored side, split home-site
from neutral-site games when both occur. A value away from 0 is the bias the
pooled table hid; the away residual on the same games is its negative, so it
needs no rows of its own.

The same rule holds outside calibration:
- **Home advantage** fitted on both rows estimates a symmetric coefficient from
  doubled data.
- **A standard error** on the doubled panel is too small.
- **A season simulator** fed both rows plays each game twice.

So run `assert_one_row_per_game` before any of them, not only before the
calibration table.

```python
def assert_one_row_per_game(ev: pl.DataFrame, key=("game_id",)) -> None:
    """key=("game_id", "play_id") for in-game WP: one perspective per game and time point."""
    dup = ev.group_by(*key).len().filter(pl.col("len") > 1)
    assert dup.height == 0, f"{dup.height} {key} groups scored from both sides"
```

It checks duplicates only. That the evaluation frame still holds every game is
the match-rate floor's job (`assert_join_m1` and the oracle-join checks).


#### Brier alone hides which half is broken

A Brier score is a sum of three terms (Murphy 1973), and reporting only the
scalar throws away the part that says *what to fix*:

```
Brier = reliability - resolution + uncertainty
        (lower better) (higher better) (fixed by the data)
```

- **Reliability** — are predicted 0.7s actually 70% winners? This is what
  recalibration fixes, cheaply, without retraining.
- **Resolution** — does the model separate outcomes at all, or does it predict
  the base rate every time? A model that always answers "0.52" has *perfect*
  reliability and zero resolution, and its Brier looks respectable.
- **Uncertainty** — the base rate's own variance. Not a property of the model,
  so it must not move between a champion and a challenger evaluated on the same
  holdout; if it does, the holdouts differ and the comparison is invalid.

The failure this catches: a WP model that degrades to near-base-rate still
posts a passable Brier, and a Brier-only gate lets it through. Gate reliability
and resolution separately, or gate Brier *and* a separation statistic.

**Brier plus a calibration table is still not enough when two models differ
only in resolution.** Both can be well calibrated and the table looks the same
for each; only the split says what the gap is made of, and therefore whether
recalibration can close it. hoopsq (2026-09-17), open model vs the vendor
benchmark it trailed by 0.023 log loss: reliability **0.0018 vs 0.0021**
(both calibrated; the vendor slightly less so, over-predicting ~20 makes,
z −1.20), resolution **0.0254 vs 0.0339**, uncertainty 0.2439 (same holdout).
The benchmark's edge is resolution, so no recalibration of the open model
closes it. **Report the three terms for every model in a comparison**, not
just the one being gated.

```python
def murphy_split(y, p, n_bins=10):
    """Brier = reliability - resolution + uncertainty, on quantile bins of p."""
    import numpy as np
    y, p = np.asarray(y, float), np.asarray(p, float)
    edges = np.quantile(p, np.linspace(0, 1, n_bins + 1))
    b = np.clip(np.searchsorted(edges, p, side="right") - 1, 0, n_bins - 1)
    ybar = y.mean()
    rel = res = 0.0
    for k in range(n_bins):
        m = b == k
        if m.any():
            rel += m.mean() * (p[m].mean() - y[m].mean()) ** 2
            res += m.mean() * (y[m].mean() - ybar) ** 2
    unc = ybar * (1 - ybar)
    return {"reliability": rel, "resolution": res, "uncertainty": unc,
            "brier": float(np.mean((p - y) ** 2))}
```

#### Expected calibration error — the scalar to pair with the table

The calibration table (`metrics.py:107-143`) is the honest artifact; ECE is its
one-number summary, useful as a gate threshold where a table cannot be:

```python
import numpy as np


def expected_calibration_error(y_true, y_prob, n_bins=10, strategy="quantile"):
    """Weighted mean |accuracy - confidence| across probability bins.

    Args:
        y_true: Binary outcomes, 0/1.
        y_prob: Predicted probability of the positive class.
        n_bins: Number of bins.
        strategy: "quantile" for equal-count bins (default -- equal-WIDTH bins
            leave the extreme bins nearly empty on a WP model, where most mass
            sits near 0 and 1, and a bin of 3 plays dominates the average),
            or "uniform" for equal-width.

    Returns:
        ECE in probability units, comparable across models on the same holdout.
    """
    y_true, y_prob = np.asarray(y_true), np.asarray(y_prob)
    if strategy == "quantile":
        edges = np.quantile(y_prob, np.linspace(0, 1, n_bins + 1))
        edges = np.unique(edges)
    else:
        edges = np.linspace(0, 1, n_bins + 1)
    idx = np.clip(np.digitize(y_prob, edges[1:-1]), 0, len(edges) - 2)
    ece = 0.0
    for b in range(len(edges) - 1):
        m = idx == b
        if not m.any():
            continue
        ece += m.mean() * abs(y_true[m].mean() - y_prob[m].mean())
    return float(ece)
```

**Use quantile bins.** Equal-width binning on an in-game WP model puts almost
every play in the first and last bin and computes the middle eight from a
handful of rows — the resulting ECE is dominated by noise and moves between
runs on the same model.

**Report ECE next to the table, never instead of it.** ECE is a mean of
absolute deviations, so a model that is 10 points over-confident at the top and
10 points under-confident at the bottom scores the same as one that is
uniformly 10 points off — and only the table shows which.

**ECE reads 0.000 for a model that predicts the base rate every play.** Measured
on the function above: 20,000 rows, a constant 0.5 prediction against a 50%
base rate, quantile binning — `ECE = 0.0000`, a perfect score for a model with
no resolution whatsoever. Quantile edges on a near-constant predictor collapse
to a single bin, and one bin is trivially well-calibrated. This is the same hole
as the Brier decomposition above, and it is why **ECE can never be the only
probability gate**. Pair it with a resolution or separation statistic (AUC, the
calibration-table row count actually populated, or the variance of the
predictions), and assert that the bin count did not degenerate:

```python
assert len(np.unique(np.quantile(y_prob, np.linspace(0, 1, n_bins + 1)))) > 3, (
    "predictions too concentrated to bin -- ECE is meaningless here"
)
```

#### Multiclass targets — EP is seven classes, not one

Every calibration note above is binary-framed, but `ep_model` emits a 7-class
softprob vector (TD, FG, safety, and the defensive mirrors, plus no-score) and
`ep` is the dot product of that vector with `_EP_POINT_VALUES`
(`sdv-py/sportsdataverse/nfl/model_vars.py`). Two consequences:

- **Score the vector, not just the derived scalar.** A multiclass Brier
  (`sum over classes of (p_k - y_k)^2`, averaged) or the multinomial log loss
  catches a model whose class *mix* is wrong in a way that cancels in the
  point-value dot product. Two probability vectors with very different shapes
  can produce the same `ep`.
- **Calibrate per class, one-vs-rest.** A single reliability curve on `ep`
  cannot tell you that the safety class is systematically over-predicted; a
  per-class curve can, and safety is exactly the low-frequency class where a
  boosted model drifts.

Gate the scalar `ep` against the oracle **and** the class mix against the
empirical class frequencies on the holdout. The oracle correlation for `ep`
is 0.996 (`sdv-py/CLAUDE.md`, NFL section) and that number is compatible with
a materially wrong class mix.

#### Intervals — conformal prediction for ratings and projections

Ratings, projections, and pregame margins publish as point estimates with no
interval anywhere in the ecosystem. Split conformal is the cheapest honest fix:
it is distribution-free, wraps any fitted estimator, and needs only a held-out
calibration split.

```python
import numpy as np


def split_conformal_interval(residuals_cal, alpha=0.1):
    """Half-width of a (1 - alpha) prediction interval from calibration residuals.

    Args:
        residuals_cal: |y - yhat| on a calibration split the model never saw.
            For a season model this MUST be a later-season split, not a random
            one -- a random split reuses carried state and reports an interval
            that is too narrow.
        alpha: Miscoverage rate; 0.1 gives a 90% interval.

    Returns:
        The half-width q. The interval is yhat +/- q, with finite-sample
        coverage at least 1 - alpha under exchangeability.
    """
    n = len(residuals_cal)
    # The (1-alpha)(n+1)/n quantile, not the (1-alpha) quantile -- the finite-
    # sample correction is what makes the coverage guarantee hold at small n,
    # and a season's worth of teams IS small n.
    q_level = min(1.0, np.ceil((n + 1) * (1 - alpha)) / n)
    return float(np.quantile(residuals_cal, q_level, method="higher"))
```

**The exchangeability caveat is the whole game for us.** Conformal guarantees
coverage when calibration and test points are exchangeable. Across a season
they are not — teams improve, rosters turn over, the rule set changes. Use a
*late-season* calibration split and validate coverage on the following season
before quoting the interval; if realized coverage on a held-out season is far
below `1 - alpha`, the non-exchangeability is real and the interval is
decoration. `mapie` implements this and its cross-conformal variants against
the sklearn API if you want more than the split method above.


### Spreads/totals → MAE vs the closing market line

> Market *probabilities* rather than lines — removing the vig, comparing a model
> to the market on identical games, which line existed at decision time,
> placeholder odds, closing-line value and staking — are in `betting-markets.md`.

`mae(a, b)` is the shared helper (`metrics.py:87-104`). Sign convention must
be handled explicitly, not assumed: `cfb_prediction/README.md` documents
`close_spread_home` as the sportsbook **home** spread (negative = home
favored), so the market-implied home margin is `-close_spread_home`, and
records the observed correlation `corr(predicted_margin, -close_spread_home)
= -0.95` as the check that the sign wasn't silently flipped
(`cfb_prediction/README.md:39-40`). `cfb-prediction-backtest.py` distinguishes
**agreement with the closing line** from **accuracy against actual
outcomes** as two different questions that must not be conflated — a
previous gate version reported "spread MAE 4.06" (agreement) while the real
error against actual margins was ~15, because the metric answered a
different question than its name implied (`cfb-prediction-backtest.py:1-22`).

### Ratings → Spearman + MAE vs the external oracle

`spearman_corr(a, b)` ranks both arrays via `scipy.stats.rankdata` then
correlates the ranks (`metrics.py:66-84`). `cfb-ratings-oracle.py` gates
opponent-adjusted net EPA against three published oracles by Spearman with
the floor set below the value observed at gate time (`adj_net` vs FPI:
floor `>= 0.90`, observed `0.928`, `cfb-ratings-oracle.py:30-35`). §6 below
covers why Spearman alone is not sufficient for a ratings gate.

### Simulators → retrospective calibration + seeded RNG

`cfb-season-odds-calibration.py` is the concrete instance: a season Monte
Carlo re-simulated on the full FBS slate, seeded (`seed=0`), asserting three
sim-*aggregation* properties distinct from the per-game predictor's own
Brier gate — win totals conserved (`mean(exp_wins) == mean(actual_wins)`),
win totals rank-calibrated (`spearman(exp_wins, actual) >= 0.90`), and the
elite teams' simulated playoff probability separates from the field median
(`cfb-season-odds-calibration.py:1-16`). The harness design's Oracle ④
(interval calibration) is the credible-interval analogue for player-rating
posteriors: form credible intervals per player rating and measure empirical
coverage at 50/80/90/95% (a calibration curve), returning `n/a` for
point-estimate models rather than fabricating a number (`harness-design.md`
§4 Oracle ④, "for models with a `posterior` ... Plain RAPM has no posterior
→ this oracle returns `n/a` for it"). The design leaves the exact holdout
mechanism unspecified at Oracle ④ itself — "held-out half" is Oracle ②'s
(split-half reliability) construction, not Oracle ④'s; don't conflate them
(`harness-design.md` §4 Oracle ②, "Randomly halve the season's games ... ";
Oracle ④, "For models with a `posterior`, form credible intervals per
player rating and measure empirical coverage").

---


#### Simulator hygiene — three cheap things we do none of

**Common random numbers.** Two scenarios compared with independent RNG streams
differ by sampling noise as well as by the change you made. Seed each scenario
identically so the *same* draws drive both, and the difference is the effect.
Nearly free, and it is what makes "playoff odds moved 3 points" a claim rather
than a coincidence.

```python
base = simulate(season, rng=np.random.default_rng(20260828))
alt  = simulate(season_with_injury, rng=np.random.default_rng(20260828))  # SAME seed
```

**A shared seed pairs the draws only while both runs consume randomness in the
same order.** If the alternative scenario branches differently or draws a
different number of values, everything after that point is misaligned and the
comparison silently reverts to independent streams. Make the pairing structural —
pre-generate a draw per game and index into it, so a scenario change cannot shift
the stream:

```python
draws = np.random.default_rng(20260828).random((n_sims, n_games))   # fixed grid
```

**Antithetic variates.** Pair each draw `u` with `1-u`. For a monotone response
this guarantees non-positive covariance between the paired estimates, so it
**can** reduce variance — sometimes substantially, sometimes barely. "Halves the
variance" is a shorthand, not a guarantee, and a playoff-odds sum is not monotone
in every underlying draw. Measure the reduction on your own simulator.

**CRPS, not just calibration slope.** A calibration slope says the probabilities
are honest; it says nothing about whether the *shape* of the simulated
distribution is right. CRPS is the proper scoring rule for a full predictive
distribution and reduces to MAE for a point forecast. Verified: a correct
ensemble scored 0.5804, the same ensemble shifted by 1.0 scored 0.8055.

```python
import properscoring as ps
ps.crps_ensemble(observed, draws)      # (n,) observed vs (n, m) simulated
```

Full treatment of distributional targets and their scoring:
`count-survival-ordinal.md`.

---

## 1b. Choosing the evaluation itself

Merged from the retired `sdv-evaluating-ml-models` skill on 2026-08-28 and
rewritten against this ecosystem's shapes. The generic advice ("use
`cross_val_score`, tune with Optuna, log to MLflow") is correct and mostly
irrelevant here, because our constraint is never the tuner — it is that the
rows are not exchangeable and the ground truth is an external oracle.

### Pick the splitter from the feature memory, not from habit

| model shape | splitter | why |
|---|---|---|
| within-play, memoryless (EP, CP, xG on same-snap state) | `GroupKFold(groups=game_id)` | rows correlate within a game, nothing carries across games |
| in-game WP | `GroupKFold(groups=game_id)` | same, but gate calibration per time bucket, not just overall |
| pregame WP, ratings, projections | **purged + embargoed** time split | features carry season-to-date state; see `sklearn-xgboost.md` §A2 |
| anything reported per season | `TimeSeriesSplit` on season, or leave-one-season-out | a season is the unit a consumer trusts |
| player-level impact (RAPM, EPM shape) | leave-one-season-out | within-season folds share the same stint design |

The single question that picks the row: **does any feature look backwards past
the current game?** If yes, `GroupKFold` is not enough.

### Hyperparameter search: bound it by the gate, not by the budget

Tune on a validation split; report on a holdout the tuner never saw; gate on
the oracle. Three rules that are specific to us:

- **The oracle is not a validation set.** Tuning against the Torvik/FPI/market
  comparison until the correlation clears the floor is fitting the gate. The
  oracle is the acceptance test, used once per candidate.
- **A tuning run that improves the metric by less than its own noise has found
  nothing — and the noise is the PAIRED spread, not the fold spread.** An
  earlier version of this bullet said "fold-to-fold spread". Fold spread is the
  spread of a *level* across folds and mostly reflects how the folds differ
  from each other; two models scored on the same folds share that, and it
  cancels in their difference. hoopsq (2026-09-17): the winner's per-game log
  loss had sd **0.0262** across 10 games, while the paired winner-minus-reference
  delta had sd **0.0054** — a real −0.0028 gain would be "inside the fold
  spread" by a factor of ten and is in fact 9/10 games. Compare paired per-fold
  deltas (`resampling.md` §1), report *their* spread and the seed spread
  (`competition.md` §6), and let a re-run with a different seed "beat" nothing.
- **Tooling.** `optuna` (TPE, pruning) is the practical default and `sklearn`'s
  `HalvingRandomSearchCV` needs no extra dependency. Whichever you use, pass the
  **group-aware splitter** into the search's `cv=` — a tuner with a shuffled
  split optimizes the leak, which is worse than not tuning at all.
- **Search the feature set before the hyperparameters.** CFB pregame went
  15.14 → 12.97 MAE against a 12.27 market ceiling, and the finding was that
  60 features beat 244 — the substrate is roughly one-dimensional
  (`prior-art.md`, CFB higher-order models). No hyperparameter search recovers
  that.

### Choosing among many entries: the winner is a family, not a row

A leaderboard of dozens of CV entries picks its winner with the same noise it
scores. Three checks, all measured on hoopsq's 56 eligible entries
(2026-09-17):

- **Nest the selection.** Choose the winner on G − 1 groups and score it on
  the held-out group, for each group. If the same entry wins every fold, the
  selection optimism is zero (hoopsq: 10 of 10 folds, nested 0.62917 = reported
  0.62917). If it does not, the nested score is the honest one.
- **Report a model confidence set, not a single name.** Against the top five,
  Holm-adjusted p ≥ 0.35 and max-T p ≥ 0.24; a game-bootstrap put the named
  winner at rank 1 only **52%** of the time (24% and 15% for two siblings) and
  the top-5 at rank 1 98.6% of the time. The two best entries differed by
  0.0006, below the seed sd of 0.0008. The result is "mirror-augmented depth-2
  boosted trees", not one row. With few groups, Holm cannot resolve anything
  (two-sided floor 2/2^G, `resampling.md` §1b) — use max-T or the confidence set.
- **Seed variance is part of the entry, not the run.** Score every stochastic
  entry on 3–5 seeds and pin threads (`competition.md` §6); hoopsq's committed
  seed 0 was the winner's worst of six.
- **The selection criterion must be the model's use.** A shrinkage constant
  chosen on a 10-game residual and reused for a season aggregate (k = 10 at the
  grid edge; k = 50–100 up to 0.0007 better) was tuned for a different quantity.

```python
def nested_selection_optimism(scores_by_entry_group):
    """scores_by_entry_group: {entry: array of per-group losses (lower better)}.
    Returns (nested_mean, naive_best_mean): choose on G-1 groups, score on the held-out."""
    import numpy as np
    names = list(scores_by_entry_group)
    M = np.vstack([scores_by_entry_group[n] for n in names])       # entries x groups
    G = M.shape[1]
    held = []
    for g in range(G):
        others = np.delete(M, g, axis=1).mean(axis=1)
        held.append(M[int(np.argmin(others)), g])
    return float(np.mean(held)), float(M.mean(axis=1).min())
```

### Intervals on "actual − expected" must be predictive, not posterior-only

A player-level residual — points above expectation, makes above xFG — is a
difference between an *outcome* and a *model*. An interval that holds the
outcomes fixed and draws only from the model's posterior answers "how sure is
the model of its own expectation", not "could this residual be noise". hoopsq
(2026-09-17): posterior-only intervals for 13 shooters with ≥ 15 attempts had a
median SE of **0.123** against a sampling SE of **0.274** — **2.1× too narrow** —
and the report's caption said few intervals excluded zero when **10 of 13** did
(1 of 13 with the sampling SE). Two more traps in the same figure: the units
mismatched (free-throw-inclusive points against field-goal-only expectation,
shifting every player by +0.130 per shot), and the shooter's own random effect
sat inside the expectation, absorbing the skill being measured.

- Draw `y_rep ~ Bernoulli(p)` (or the model's likelihood) per posterior draw and
  form the interval on `mean(y_rep − p)`; that is the null band a real residual
  must clear.
- Match the units of the outcome and the expectation exactly, and assert the
  pooled residual is ≈ 0 (hoopsq: −0.0004 per shot FG-only, +0.130 mixed).
- Exclude the entity's own effect from its expectation, or the residual is
  shrunk toward zero by construction.

```python
def predictive_residual_interval(p_draws, n_rep=1, q=(0.025, 0.975), seed=0):
    """p_draws: (n_draws, n_events) posterior make probabilities for ONE entity.
    Returns the interval on mean(y_rep - p) -- what a residual must clear to be
    called skill. Posterior-only intervals (outcomes held fixed) are too narrow."""
    import numpy as np
    rng = np.random.default_rng(seed)
    resid = np.concatenate([
        ((rng.random(p_draws.shape) < p_draws) - p_draws).mean(axis=1)
        for _ in range(int(n_rep))          # n_rep replicate sets per posterior draw
    ])
    return tuple(np.quantile(resid, q))


def assert_outcome_units(outcome, allowed_values):
    """Validate the unit DIRECTLY: every outcome value must lie in the set the
    expectation is built from (field-goal points: {0, 2, 3}; makes: {0, 1}).
    hoopsq's +0.130-per-shot shift came from outcomes that included free throws
    while the expectation was p x {2, 3}; the value set catches that, a bias
    check cannot."""
    import numpy as np
    bad = set(np.unique(np.asarray(outcome)).tolist()) - set(allowed_values)
    assert not bad, f"outcome carries values {sorted(bad)} outside the expectation's unit {sorted(allowed_values)}"


def pooled_residual_bias(outcome, expectation):
    """Calibration-in-the-large diagnostic, NOT a unit check: a unit-matched
    model can have non-zero bias and a unit offset can be cancelled by model
    bias. Report it; interpret it only after `assert_outcome_units` passes."""
    import numpy as np
    return float(np.mean(np.asarray(outcome, float) - np.asarray(expectation, float)))
```

### Stabilization: how much play before a rate means something

Ask this before ranking players or teams on any rate, and before setting a "minimum N".

**Method** (`tools/fit_rate_gates.py`, reused by `tools/fit_football_hockey_stabilization.py`):

1. Put each player-season's games in date order and split them odd against even. Cut both halves at
   the first `n` units of the rate's **real denominator**: attempts, dropbacks, rebound
   chances. Use games or minutes only when the rate is per game or per minute.
2. Subtract each season's mean from each half, or league-wide drift counts as reliability and `M`
   comes out too small. Then correlate the halves across players at several `n` and fit `r(n) = n / (n + M)`. `M` is the
   sample at which the rate is half signal (`r = 0.5`). `r = 0.7` needs `2.33 * M`.
3. An `M` past twice the largest sample seen is "never settles in one season". Publish no rank
   (`math.inf` in `rate_gates.py`), not a big guessed number.
4. Fit `M` on training seasons and check it on later ones. The football and hockey study called a
   minimum good when reliability at it, on seasons the fit never saw, was at least 0.40, weak from
   1/3 to 0.40, and failed below that.
5. Resample player-seasons for a range on `M`.

**Rules that came out of it:**

- **Fit each population alone.** Pooling positions inflates reliability, because the halves agree on
  who is a forward, not on who is good.
- **`M` moves between eras.** NFL EPA per dropback needed about 480 dropbacks on 2010-2019 and about
  210 on 2020-2025.
- **Volume settles fast and finishing does not.** NHL skaters' shots settled in 2 to 3 hours of ice
  time; no shooting or save percentage held up on later seasons.
- **`n / (n + M)` is also the shrinkage weight on the observed rate**; the population mean gets the
  rest, `M / (n + M)`. A published rate can carry the same number as its gate.
- **A rating with a prior needs a prior per half.** When both halves shrink toward one prior built
  from the whole season, each has seen the other's games. That added 0.07 to 0.10 for the NBA's
  box-prior rating and 0.08 to 0.19 for the WNBA's. Pass `prior_for` to
  `nba_model_validation.reliability`.
- **A half-season correlation is not a full-season one.** Spearman-Brown, `2r / (1 + r)`, steps it
  up. Say which one is quoted.

What is measured: basketball team, on/off and per-game player box rates, with lineups borrowing the
team gate (sportsdataverse-py #1126, constants in `sportsdataverse/_common/rate_gates.py`) and 72 football and NHL rates (sportsdataverse-py #1768,
report `tools/validation/reports/2026-12-22-football-hockey-stabilization.md`). Of those 72, 47 have
a minimum that held on later seasons, 6 have one that did not, and 19 never settle inside a season on the
training seasons.

### Error analysis by segment is where the real defects surface

An aggregate metric is the last place a sports-model bug shows up, because the
bug usually lives in a stratum. Slice every candidate at least by: season, week
(early vs late), conference or division tier, home/away/neutral, favorite vs
underdog, and score-margin bucket. Real examples this would have caught faster:

- Special-teams EPA overstated 18x, invisible in the pooled number
  (`prior-art.md`, CFB).
- A WBB quarters model silently emptying six pre-2016 seasons that are played
  in halves — 0 rows read as "no data", not as an error
  (`failure-modes.md`).
- Pre-2005 WNBA team logs that were garbage in aggregate but fine per player.

### Experiment tracking: our stack is not MLflow

The retired `sdv-ml-pipeline` skill's MLflow/Kubeflow/Feast templates do not
map onto this ecosystem and were dropped rather than carried over. The
equivalents here:

| generic MLOps concept | what we actually use |
|---|---|
| experiment tracking | `models/ledger.jsonl` -> `models/LEDGER.md`, one row per stage run |
| model registry | `models/REGISTRY.md` in the owning `-data` repo |
| artifact store | the release tag on `sportsdataverse/sportsdataverse-data` |
| run reproducibility | stage fingerprints (code subtree + input digests + feature set + hparams) |
| deployment | the loader in `sdv-py` that reads the published parquet |

All five are specified in `sdv-data-pipeline` ("Models are pipelines too").
Reach for that skill for the operational half; this file covers only whether
the model is *correct*.


## 2. The never-lower gate rule

Stated in `reviewer.md` §1: gate floors/ceilings must be **derived from
observed values** and documented in the test docstring with the observed
number, and the never-lower rule itself must be stated in the gate test's
docstring — a lowered floor without a documented re-derivation is
merge-blocking.

`cfb-ratings-oracle.py`'s module docstring states the rationale, not just
the rule: "Floors are set from the value observed at gate time and
documented here, per the binding 'never lower a gate to make it pass --
debug the model' rule: the fixture + engine are proven correct, so a floor
below the observed value guards against regression without inviting a
silently-degraded model" (`cfb-ratings-oracle.py:8-11`). This is the
mechanism, not just the slogan: the floor's job is regression detection,
which only works if it sits strictly below (never at, never above) the
value the current, trusted implementation actually produces.

`cfb-prediction-backtest.py` shows the pattern applied across five gates in
one file, each floor commented with its measured value:

```python
_MIN_GAMES = 500              # measured 557
_MARGIN_MAE_FLOOR = 14.65     # measured 13.32 (superseded constants: 14.49)
_BRIER_FLOOR = 0.2298         # measured 0.2090
_ACCURACY_FLOOR = 0.6089      # measured 0.6409
_SPREAD_AGREEMENT_FLOOR = 6.41  # measured 5.83 -- AGREEMENT, not accuracy
```

(`cfb-prediction-backtest.py:51-57`) — the comment records what moved,
so a future change can see exactly what the floor was set relative to.

**The rule cuts both ways — it also forbids *widening a passing band* to
match an observed defect.** `cfb-season-odds-calibration.py` documents a
case where the sim's win-total dispersion slope is observed at ~1.55
against a would-be target of ~1.0, root-caused to ridge-shrunk ratings
under-estimating team-quality magnitude (a Phase-1 property, not a Phase-4
sampler bug) — and states explicitly "widening a slope band to 1.55 would
only enshrine the shrinkage," leaving it an open follow-up instead of
loosening the gate (`cfb-season-odds-calibration.py:18-25`).

A gate that asserts on a trivially small comparison set passes vacuously —
`reviewer.md` §1 requires a minimum-size assert on the joined frame
(`assert j.height >= N`). Real instances: `assert joined.height >= 2000`
guarding an oracle join from silently collapsing (`player-value-oracle.py:80`)
and `assert rows.height > 300, f"{league} {season} looks truncated"` guarding
a per-season match-rate check from running on a truncated frame
(`ncaa-crosswalk-test.py:93`).

---

## 2b. A test that cannot fail on the regression it guards

A gate's floor being correctly derived (§2) says nothing about whether the test
around it can *observe* a regression. Five shapes, all found in one 2026-09-01/02
campaign, all of which passed green over a live defect:

| Shape | The incident | What observes it |
|---|---|---|
| **The fixture contains only the rows the function reads** | An NFL OT overlay's fixture sampled only overtime rows. `enrich_nfl_pbp` does game-scoped work first (feature substitution, non-play fill, a per-game `First_Drive`), so the fixture MAE was 0.1204 where production gives 0.0209 | A fixture is **whole units of the pipeline's grouping key**, and the test calls the *pipeline*, not the step |
| **A dead branch with no per-branch count asserted** | The same overlay's One-FG branch was unreachable (`First_Drive` scoped game-wide ⇒ `drive_diff == 0` never fired). Every gate passed, because dead-One-FG *is* the behaviour that matches the oracle | Assert the **branch selection counts** (`one_fg_rows == 0`), not just the aggregate error. When a function has mutually exclusive branches, count how often each fires on real data before believing the metric |
| **`raising=False` / a hand-written stand-in for an upstream shape** | `monkeypatch.setattr(..., raising=False)` silently creates the attribute when the real target has been renamed; two `_publish` tests invented the key `"<tag>/injuries_2026"` where `build()` emits `"<tag>/injuries_2026.parquet"` — both green while the real handoff uploaded nothing | Drop `raising=False`. At any A→B handoff, at least one test feeds **A's real return value** into B |
| **The gate is re-implemented rather than imported** | MBB/WBB `ratings.qmd` re-ran a one-column `is_nan()` version of the publisher's four-column `is_null() \| ~is_finite()` gate, and checked the applicability floor before finiteness — so the doc could print `pass` on a frame the publisher refuses | **Import the gate.** If a doc must re-implement it, the branch order has to match |
| **A "did it change?" assertion passing by coincidence** | A silent-no-op test used plausible placeholders (`wp = 0.5 / vegas_wp = 0.42`); the branch under test happened to return ~0.4233, so one row moved 0.003 | Placeholders in no-op tests are **deliberately impossible** values (0.999 / 0.001), never plausible ones |

**The rule that covers all five: before trusting a test, prove it fails without
the fix.** Mutate the fix out and watch it go red.

And **verify the mutant is what you think it is.** A `str.index`-based mutation
matched an earlier function's line, cut the wrong span, and produced a mangled
file that still raised — reading as "the test passes without the fix", i.e. as a
weak test, when the mutation was the broken thing. If a mutation does not fail
the test, check the mutant before concluding anything about the test.

Related, and the reason this section sits next to §2: a green gate on a REAL
fixture proves the *output matches*, not that the code does what its docstring
says. Those are different claims and both need checking.

---

## 3. The as-of-date leakage boundary

`reviewer.md` §2 states the rule: every predictive backtest must rate event
G using only data strictly before G — an as-of split (`date < cutoff`,
never `<=`) — and a split helper existing is not enough; the backtest must
actually route through it.

The shared implementation is `as_of_ratings_split(results, cutoff_date)`:
`results.filter(pl.col("date") < cutoff_date)` — strict `<`, not `<=`
(`metrics.py:146-163`).

`cfb-prediction-backtest.py` shows what testing the *actual join* rather
than a proxy for it looks like — and names the failure mode explicitly. Its
docstring states why the `+1` offset exists at all: "`through_week == W`
INCLUDES week W, so joining a week-W game to the W snapshot would let it
see its own result" (`cfb-prediction-backtest.py:103-104`) — treating
`through_week` as inclusive of its own boundary, exactly the failure
`reviewer.md` §2 names, is precisely why the join must offset by one week
rather than join same-week. An earlier gate version re-derived the same
`through_week + 1` offset the join uses and asserted it was `>= 2`, which is
a property of the fixture, not of the join: had the join itself been
changed to use same-week or future ratings, that earlier test would still
have passed, because it never touched a predicted row. The current test
instead checks the snapshot each *prediction* actually landed on, per side,
and asserts the week-vs-snapshot offset is exactly `[1]` for every row. Its
own docstring names the general failure mode: "Testing a proxy for the
thing is how leakage survives a green suite"
(`cfb-prediction-backtest.py:100-118`).

Window/lag features must be grouped (`.over("game_id")` / per-season); an
ungrouped `shift`/`cum_sum` leaks across game boundaries when frames
concatenate, and `through_week`/`through_date`/`as_of` cutoff arguments
must be treated as EXCLUSIVE — a real production bug in this ecosystem was
`through_week` implemented as `<=` instead of `<`, leaking the target week
into training (`reviewer.md` §2). This file does not have a second,
independent instance of that specific bug to add beyond what `reviewer.md`
already records — an honest gap, not a re-derivation.

---

## 4. Oracle-join integrity

`reviewer.md` §7 states the two load-bearing checks: dtype agreement
asserted before every oracle/crosswalk join
(`left.schema[k] == right.schema[k]`, ids `Utf8` cast from the raw integer,
never from a float), and a documented, non-systematic match-rate floor on
inner joins against a name-crosswalked oracle.

**Dtype agreement is asserted inline at the join site, not just documented.**
Real instances in `sdv-py`'s CFB modules:

```python
assert games.schema["team_id"] == pl.Utf8
assert netted.schema["team_id"] == pl.Utf8
```
(`sdv-py/sportsdataverse/cfb/cfb_ratings.py:297-298`)

```python
assert talent.schema["team_id"] == returning.schema["team_id"] == pl.Utf8
```
(`sdv-py/sportsdataverse/cfb/cfb_recruiting_projection.py:139`)

```python
assert prod_prev.schema["player_id"] == roster_curr.schema["player_id"] == pl.Utf8
```
(`sdv-py/sportsdataverse/cfb/cfb_returning_production.py:138`)

Also asserted at the oracle-test level, joining the ratings engine's output
directly against a fixture: `assert e.schema["team_id"] == _FPI.schema["team_id"]
== pl.Utf8` before computing the Spearman gate (`cfb-ratings-oracle.py:33`).
`data-sources.md` §4's opening paragraph documents the ecosystem-wide
version of this bug class in concrete numbers: the NHL MoneyPuck/
EvolvingHockey fixtures are `Int64`-keyed while the ESPN-derived
basketball/football fixtures are `Utf8` — joining one straight into the
other is exactly the silent-zero-match dtype bug.

**Match-rate floors are documented numbers, not vibes**, and a floor test
enforces them the same way a gate test enforces a metric floor:

```python
RECENT_FLOOR = 0.97
OVERALL_FLOOR = 0.95
...
rate = rows.filter(pl.col("espn_team_id").is_not_null()).height / rows.height
assert rate >= RECENT_FLOOR, f"{league} {season} match rate {rate:.3%} < {RECENT_FLOOR:.0%}"
```
(`ncaa-crosswalk-test.py:24-25, 94-95`)

Fixture-README-documented match rates (verify against `data-sources.md` §4
rather than re-deriving): Torvik ratings 350/362 teams (96.7%) matched to an
ESPN `team_id`, with the 12 unmatched named as one-off small-school naming
irregularities rather than a systematic class
(`mbb_prediction/README.md:36-42`); MoneyPuck per-shot xGoal 265/273 shots
(97%) matched by `(game_id, shooter_id, game_seconds)`
(`nhl_player_impact/README.md:76`). `reviewer.md` §7's structural point —
verify the *dropped* entities are one-off irregulars, not a systematic
class (e.g. dropping every "St." school would bias a rating gate) — is
exactly what the Torvik README's unmatched list demonstrates satisfying.

**A small n changes what a Spearman value means, and the fixture README
must say so.** `nhl_player_impact/README.md` gates three concurrent-validity
checks against EvolvingHockey/MoneyPuck at three different evidentiary
weights from the same n=6/n=72 samples: GSAx vs MoneyPuck Spearman `0.771`
(n=6 goalies) gated at floor `0.65` is labeled "a small-sample **sanity**
check ... not a powered validity certification"; skater RAPM vs EH EV
Spearman `0.406` (n=72) gated at floor `0.30` is labeled "a powered
magnitude gate" because n=72 clears the Spearman significance threshold;
WAR vs EH WAR Spearman `0.132` (n=72) is *inside* the noise band at that n
(below the ~0.23 two-sided significance threshold), so its gate is a
directional sign check (`corr > 0`) rather than a magnitude floor
(`nhl_player_impact/README.md:112-122`). The lesson for any new oracle-join
gate: state whether n clears the correlation's own significance threshold
before treating the observed value as a magnitude floor.

---

## 5. What a fixture provenance README must contain

`reviewer.md` §7: every fixture directory the tests read must have a
provenance README (source, capture date, row counts, id dtypes, known
gaps); a missing README is an IMPORTANT finding, and gate tests must be
runnable offline against committed fixtures with live variants gated
behind the repo's live-test env flag.

Three committed READMEs satisfy this in practice and are the pattern to
follow for a new one:

- **Source + capture date + regeneration command up front.**
  `mbb_prediction/README.md` opens with "Captured **2026-07-07** for the
  **2024** season ... Regenerate with `uv run python
  dev/mbb_prediction/capture_oracle.py`" before any table
  (`mbb_prediction/README.md:11-17`).
- **ID convention stated once, not per-file.** "every team / game id is
  `Utf8` (cast from the raw ESPN integer via
  `pl.col(id).cast(pl.Int64).cast(pl.Utf8)`)" (`mbb_prediction/README.md:19-21`).
- **A per-file table: rows, source wrapper/URL, and notes** — every fixture
  in `nhl_player_impact/README.md`'s Contents table carries `Rows` and a
  `Notes` column stating exact dtypes per column
  (`nhl_player_impact/README.md:20-28`).
- **Known gaps named, not hidden.** `cfb_prediction/README.md` documents
  that three `close_total` values are `null` and are `drop_nulls`'d by the
  MAE gate, and that the predictor/odds sample is a down-selection of only
  the completed games ESPN published a line for
  (`cfb_prediction/README.md:32-37`); `mbb_prediction/README.md` documents
  that `adj_tempo` is null because the tempo-bearing barttorvik endpoint is
  bot-blocked, and states explicitly that no gate depends on that column
  (`mbb_prediction/README.md:50-54`).
- **Auth/paywall provenance for external oracles**, when applicable:
  `nhl_player_impact/README.md` documents the EvolvingHockey capture needs
  `EVOLVING_HOCKEY_USER`/`EVOLVING_HOCKEY_PASS` read from `~/.Renviron` at
  call time, never hardcoded or committed (`nhl_player_impact/README.md:79-82`).
- **A "sanity anchors" section** — a handful of real, human-checkable
  values asserted directly in the oracle tests, e.g. "SP+ (`sp_overall`):
  Michigan 31.3 (#1), Georgia 31.2 (#2)" — catches a gross join/sign
  regression that a correlation-only gate could miss
  (`cfb_prediction/README.md:52-56`).

---

## 6. The trap: Spearman is scale-blind

A ratings gate that only checks rank correlation can pass a model whose
*scale* is wrong, because Spearman is invariant to any monotone
**rescaling** of one side — multiplying, shifting, or otherwise stretching
the values along a monotone curve never changes the rank correlation, even
if the rescaled values are off by a large constant factor. (Reordering the
values is the one operation that *would* move Spearman — a rescale, by
definition, does not reorder anything.)

This is not a hypothetical — it happened in this ecosystem's CFB ratings
work and shipped before being caught. From the session notes: "User flagged
adj_net magnitudes (0.63 top) vs expected <0.46 → diagnosed: published stat
was ridge coefficient+intercept (competitive-only), NOT the R adjust_epa
netted average (gameonpaper 2024 max 0.366). Spearman gates are
scale-blind → shipped unseen." (`cfb-ratings-parity-ship.md:45-47`). The
Spearman-only ratings gate (§1 above, `cfb-ratings-oracle.py`) had been
green the entire time the magnitude was wrong, because rescaling the wrong
magnitude onto the right rank order doesn't move the rank correlation at all.

The fix that followed in the same session was a **magnitude gate** added
alongside the existing rank gate, plus a full rescale (netted `adj_*`
values, refit constants) — not a Spearman-floor change. The same cited fix
also **re-derived two existing floors downward** (SP+ off 0.82, exp-wins
0.885) and raised one, "all in-test documented"
(`cfb-ratings-parity-ship.md:53-55`, "netted adj_*, true-EPA ST, refit
constants ... magnitude gate ... 2 floors re-derived down ... + 1 raised —
all in-test documented") — exactly the re-derivation-after-a-rescale case §2
licenses: a floor can move when the underlying quantity's *definition*
changes, as long as the new floor is documented against a newly-observed
value, not loosened to paper over a regression in the old definition. The
general rule this instance backs: **a ratings gate needs a scale check
(MAE/RMSE vs the oracle, or a magnitude-band assert) in addition to
Spearman — never Spearman alone**, which is exactly what `reviewer.md` §3
already states ("Ratings → rank correlation (Spearman) + MAE vs the
external oracle").

**Second confirmed instance — MLB expected stats (2026-09-01).** The
`mlb_hitting_models` publish gates were rank-based (Spearman against Savant
leaderboards) and stayed green while the PUBLISHED league-mean "xwOBA" sat at
.44–.73 in several seasons (the wOBA scale is ≈ .310–.330): the builder
counted raw pitch rows as PA/AB, and older Statcast cache vintages carried null
`woba_denom` columns (`sportsdataverse-py#421`; `failure-modes.md` §21). The fix
paired the rank gate with an absolute **league-mean band on the qualified
population** — `pa >= 100`, `n >= 50`, xwOBA in `[.26, .38]`, xBA in
`[.18, .30]` — publish-blocking in `baseballr-data
python/mlb_model_publish/computes.py`. General rule, now with two instances:
**every published rate or rating needs a level check on a population whose
true level is known, beside whatever rank gate it has.** Set the band from the
observed league distribution (wide enough for real seasons, tight enough that a
2x scale error fails), and state the observation that set it.

---

## 6b. A reproduced holdout is a *near*-holdout unless the partition was persisted

A writeup that re-splits the corpus at render time to evaluate a COMMITTED
booster is not measuring the holdout the model was gated on: the corpus has
grown since the fit, seasons the booster trained on can land in the "test"
side, and the number drifts every render. Three rules, all enforced in the
2026-09-01 writeup campaign (`sdv-data-pipeline` Step 9c):

- **Label it.** Call a render-time re-split a *near-holdout* in the section
  title and the table caption, and quote the FROZEN train-time gate from the
  model's meta sidecar beside it. An unlabelled "holdout" is a reviewer finding.
- **Persist the partition at fit time.** The trainer writes the train/test
  game-id partition and a meta sidecar (ordered feature names, hyperparameters,
  seasons, train-time metrics, fitted constants) next to the artifact and
  commits them (`tracking.md` §2.1). With those, the writeup reproduces the
  EXACT test set forever; without them it cannot — the NHL xG model committed
  only the R-era `.rds` meta and its writeup is stuck at near-holdout.
- **Re-run the honest gate as seasons land.** A season the booster never saw
  is the one clean holdout a grown corpus offers; render it as its own
  calibration panel rather than blending it into the contaminated split.

---

## 7. Honest gaps

- **This file does not have a second, independently-sourced instance of
  the `through_week`-as-inclusive-leak bug** beyond the one `reviewer.md`
  §2 already records in its failure table; the CFB backtest gate's own
  `through_week` handling (§3 above) is a different mechanism (a published
  weekly-snapshot offset, verified empirically to be a strict one-week-prior
  join) and is cited there as a positive instance of testing the actual
  join, not as a second occurrence of the bug.
- **Neither `harness-design.md` nor `harness-plan.md` scores probabilities
  with Brier/log-loss at all** — the NBA validation harness is entirely
  regression-shaped (game-margin RMSE/correlation, split-half reliability,
  cross-season rating correlation, interval coverage), because RAPM-family
  models predict points, not win probability. The Brier/calibration-table
  grounding in §1 above comes from the CFB/MBB/NBA win-probability gates
  instead, not from the harness sources named in this task's brief.
