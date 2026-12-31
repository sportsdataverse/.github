# Prior art in the public packages

Use this historical index to locate earlier work. Verify each module against
the target revision before relying on a method, dependency or data source.
The PR numbers in the first section refer to sportsdataverse-py.

The module notes summarize a July 2026 survey (survey-reports.md). Treat historical absence
claims as prompts to verify against public sources. The APM citations
refer to the research report and code catalog used in that survey.

## 1. Built and shipped

### NBA APM / projection zoo — lives in `sdv-py` main today

Merged as of the 2026-07-02 gap-analysis snapshot, one module per system,
league-agnostic so WNBA/G-League inherit the same code:

| Module | PR | Mimics | Fidelity |
|---|---|---|---|
| `nba_rapm` | #139 | plain RAPM | single/pooled-season ridge on the possession stint matrix |
| `nba_adj_rapm` | #156 | xRAPM / EPM *skeleton* | Bayesian ridge toward a prior mean (residualized ridge + RTO posterior for credible intervals); priors from SPM or BPM |
| `nba_spm` | #154 | SPM (box→RAPM) | ridge on box-only per-100 features, separate O/D regressions |
| `nba_bpm` | #155 | B-Ref BPM 2.0 | published coefficients, position/role regression, team adjustment, LeBron 2016-17 anchor |
| `nba_darko` | #157 | DARKO *reduced form* | per-player Kalman on a **season-level composite** rating + delta-method aging curve; deliberately not the real DARKO's daily per-stat state-space (see section 2) |
| `nba_model_validation` + `nba_season_compile` | #153 | the field's own validation | 4 oracles: holdout game-margin retrodiction, split-half reliability, cross-season predictivity, interval calibration |

(`model-zoo-v2-gap-analysis.md` §1 table.) Real external oracle CSVs already on
disk for these (Ryan Davis RAPM, Dunks&Threes EPM, DARKO DPM, LEBRON) are
listed in the same document §1 — used to score, not to re-derive, the mimicry.

### Shot value, tracking value and shot quality — also `sdv-py` main

Three shipped modules that any new basketball shot model must name before
claiming novelty (the hoopsq re-audit of 2026-09-17 found a project planning to
"graduate into sdv-py" that never mentioned them):

| Module | What it is | Fitted constant |
|---|---|---|
| `nba/nba_shot_value.py` | Five league-agnostic models (`league_id` 00/10/20) off the `shotchartdetail` FG%-by-zone table: `score_shot_xpoints` (per-shot expected points), `make_prob_by_context` / `make_prob_joint` (FG% by defender-distance and shot-clock buckets — the only form the public API exposes), `shooter_talent` (regressed make-above-expected per shooter), `shot_selection_quality`, `zone_value_map`. Everything downstream consumes the one scored frame. | `TALENT_SHRINKAGE_K = {"00": 70.1, "20": 70.1, "10": 60.0}` pseudo-attempts, **fitted split-half** on the 2022-23 fixture (`nba_shot_value_constants.py:122-126`); `split_half_reliability` + `points_calibration_error` back the oracle gates |
| `nba/nba_tracking_value.py` | Six SportVU over-expected residual models — rebound chances, passes, drives, shot diet, touches, rim protection — `residual = realized − opportunities × league rate` within role buckets; baselines recomputed per call, no artifact | none |
| `mbb/mbb_shot_quality.py` | Compute-on-demand empirical-Bayes make-rate table over zone × type, each cell shrunk `n / (n + k)` toward its parent zone, plus the per-shot scorer | `k` chosen per call |

None of these reads raw coordinates — the public stats API ships aggregate
buckets only — so a per-shot tracking xFG (hoopsq's shape) is complementary,
not a duplicate, provided its shooter term is stated in the same terms:
hoopsq's `k = 10` shrinks a 10-game residual, sdv-py's `k = 70.1` shrinks a
season make-above-expected; they are not the same constant and should not be
"reconciled". The recipe is in `methods.md` ("xG / shot quality").

### Validation harness, calibration primitives, season sims — also `sdv-py` main

- **Validation harness** `tools/validation/`: six check families wired in
  `cli.py` (`schema_contract`, `extraction`, `numeric_parity`, `sweep`,
  `boundary_leakage`, `constant_column`) plus Python/R leakage lint and
  Tier-2 triage subagents; `NflfastrOracle` (corr floors 0.99) and
  `CfbSelfOracle`. (`survey-reports.md` Report 4 §1.)
- **Calibration/baseline metrics**: `sportsdataverse/_common/metrics.py` ships
  `brier_score`, `calibration_table(y_true, p_pred, n_bins=10)`,
  `log_loss_score`, `spearman_corr`, `mae`, re-exported into every spine's
  `*_prediction_constants` / `*_projection_constants`. No shared
  beat-the-baseline comparator existed at this snapshot — baseline
  comparison was inline per-model. (`survey-reports.md` Report 4 §2.)
- **Season/tournament Monte Carlo**: `nfl_simulations.py` (nflseedR v2 port),
  `cfb_simulations.py` (week-loop Elo), `mbb_season_sim.py` +
  `mbb_bracketology.py`, `wbb_season_sim.py` + `wbb_bracketology.py`. No
  possession-level generative sim existed under `nba/` at this snapshot —
  `nba_play_context.py` was labeling, not a simulator. (`survey-reports.md`
  Report 4 §6.)
- **sdv-db Dataset catalog**: `sdv_db/catalog.py` `Dataset` dataclass is an
  ingest declaration only (league/name/source/loader/module/partition_col/
  asset_url) — no schema/dtype contract, no expected row ranges, no
  freshness field at this snapshot. (`survey-reports.md` Report 4 §3.)

## 2. Method and source checks

### Lasso (L1) regularization — no recorded rejection rationale

`methods.md`'s RAPM catalog lists five different Ridge implementations
(sklearn `RidgeCV`, `glmnet`, hand-specified alpha grids) and zero Lasso
implementations across every corpus document read for either file.

### Dead, moved, or hallucination-risk artifacts

Several heavily-cited player-impact systems do not exist as clonable public
code — worth recording explicitly so nobody (human or agent) confidently
cites source that isn't there:

- **DARKO (Kostya Medvedovsky)** — no public GitHub repository. The
  methodology (exponential decay, Kalman state-space updating) is published;
  the implementation is proprietary to Medvedovsky and his API.
- **PIPM (Jacob Goldstein)** — public updates and open-source code ceased
  after Goldstein was hired by the Washington Wizards. His luck-adjustment
  methodology (replacing 3P%/FT% outcomes with expected values) must be
  reconstructed from BBall-Index and Nylon Calculus blog posts, not code.
- **Deshpande & Jensen (2016)** win-probability APM — the authors never
  released a GitHub repository for their exact MCMC implementation. The
  `cmu_score_preprints` and `nick3703` repositories provide PyMC3/Stan
  architectures that can replicate the *approach*, not the original code.
- **Squared2020 (Ryan Davis) historical RAPM** (1984-1996 reconstructions) —
  data is shared via Google Sheets/Pastebin, not a centralized GitHub ETL
  repo; `tonyelhabr/nba-rapm` ships a `squared2020-setup.R` helper that
  references this work without containing it.
- **"hwchase17 basketball RAPM"** — does not exist as a distinct repository.
  Harrison Chase (`hwchase17`) has authored unrelated sports-AI/RAG code
  (RAPTOR-adjacent implementations); searches conflating that with an actual
  statistical APM solver are a pure hallucination risk.

(All five: `apm-research/code-catalog.md` §4 "Dead, Moved, or
Hallucination-Risk Artifacts".)

### The *prism* academic lineage

The Ridge-regression RAPM family every SDV implementation is built on traces
to five papers (`apm-research/deep-research-report.md` §5):

- **Sill, J. (2010)**, "Improved NBA adjusted +/- using regularization and
  out-of-sample testing" — introduced Ridge Regression (RAPM) itself,
  validated via out-of-sample cross-validation against future game outcomes.
  This is the origin of every Ridge implementation in `methods.md`'s catalog.
- **Engelmann, J.** (various / ESPN) — pioneered fusing box-score-derived
  Statistical Plus-Minus priors with RAPM to shorten the burn-in period
  before RAPM becomes predictive. Direct ancestor of `methods.md`'s
  "prior-informed / Bayesian RAPM" family (xRAPM, EPM, sdv-py's
  `nba_adj_rapm.py`).
- **Omidiran, D. (2011)**, "A new look at adjusted plus/minus for basketball
  analysis" — introduced L1/Lasso regularized APM.
- **Deshpande, S.K. & Jensen, S.T. (2016)** model player impact with win
  probability as the response variable.
- **Franks, A.M. et al. (2016)** compare metrics on discrimination,
  stability and independence.

## 3. External reference implementations to clone

A curated "clone these first" list for a unified NBA + WNBA + college APM
stack, verified against the GitHub API (25/25 claimed repos confirmed to
exist — no hallucinated repos in this specific list).
(`apm-research/code-catalog.md` §3 "Top 10 Repositories to Clone First";
verification in the "Verification Addendum" section of the same file.)

1. `dblackrun/pbpstats` (Python) — NBA/WNBA pbp parsing; handles the
   out-of-order substitution edge cases; the gold-standard reference
   `methods.md` also names for possession parsing.
2. `nkal22/ncaa_hoops_pbp` (R) — originally attributed as hoop-explorer's
   backend. **That attribution is corrected later in the same source
   document** (see below) — this repo is still real and useful for NCAA pbp
   lineup parsing on its own, just not the hoop-explorer SPA's code.
3. `tonyelhabr/nba-rapm` (R) — cleanest `glmnet` Ridge-CV RAPM
   implementation; good reference for the stint-matrix pivot.
4. `dteuscher1/Adjusted-Plus-Minus` (R) — cross-references ESPN pbp with
   Basketball-Reference to fix WNBA substitution errors before running RAPM.
5. `sportsdataverse/wehoop` (R) — WNBA + women's NCAA ESPN data.
6. `sportsdataverse/hoopR` (R) — the NBA + men's NCAA equivalent of wehoop.
7. `nick3703/Code-For-A-Bayesian-Adjusted-Plus-Minus-Analysis-for-the-Esport-Dota2`
   (R/Stan) — esports domain, but the most mathematically complete public
   Bayesian Hierarchical APM via MCMC (Stan); the model transfers.
8. `jflancer/bigballR` (R) — NCAA lineup generation (`get_lineups`) for
   parsing complex NCAA substitution sequences.
9. `shufinskiy/nba-on-court` (Python) — lightweight, fast alternative to
   `pbpstats` focused solely on the 10-on-court-players problem.
10. `keithtyser/hoops-elo` (Python) — Elo/KenPom-style schedule adjustment,
    without which raw college APM is meaningless given disparate schedules.

**Correction on entry 2:** the report originally attributed hoop-explorer.com's
backend to `nkal22/ncaa_hoops_pbp`. A later section of the *same* source
document corrects this after a GitHub code-search for hoop-explorer.com
self-references: the actual hoop-explorer codebase is
`Alex-At-Home/cbb-on-off-analyzer` (TypeScript/HTML — the SPA itself,
including the on/off + luck-adjustment + RAPM leaderboard computation) plus
`Alex-At-Home/cbb-explorer` (Scala — the ingestion/parsing side) and
`Alex-At-Home/ncaawhoopR` (R — the NCAA women's variant, directly relevant to
a WBB pipeline). Low star counts on these three do not indicate low value —
this is the production code of the most complete public college RAPM system,
maintained through 2026. (`apm-research/code-catalog.md` "Correction: the
real hoop-explorer stack".)
