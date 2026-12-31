# sdv-toolkit

SportsDataverse engineering toolkit, shared across the ~40 SDV repos (Python + R).

<!-- GENERATED FROM catalog.json BY tools/render.py -- DO NOT EDIT BY HAND -->

Every skill invokes as `/<name>`. A `SessionStart` router emits a per-archetype
routing card automatically; run `/sdv-guide` for the full index.

## Skills

| Skill | When to reach for it |
|---|---|
| `/sdv-access-matrix` | Check SportsDataverse page flags, user roles and plan restrictions when a web PR changes audience rules, pricing, admin previews, entitlements or the sign-in gate. |
| `/sdv-add-source` | Add a league/sport/endpoint/provider to sdv-py: capture, catalog, returns doc, scaffold, fixtures, drift gate. |
| `/sdv-api-sync` | Turn an open api-sync issue (opened daily by the reusable api-spec-sync workflow) into a PR adding the upstream API's missing endpoints as in-style wrappers (CFBD to cfbfastR, CBBD to hoopR) plus drifted query params; never deletes, never closes the issue, never merges. |
| `/sdv-assuring-data-pipelines` | Data quality validation and observability for pipelines via Great Expectations/Pandera plus OpenTelemetry/Prometheus monitoring. |
| `/sdv-building-data-pipelines` | Production batch data pipelines with Polars, DuckDB, and PyArrow -- ETL patterns, medallion architecture, and partitioning. |
| `/sdv-conventions` | Archetype convention packs plus universal rules (facts come from lookups, validate the instrument, shared checkouts, Windows rewrites); the router points here. |
| `/sdv-data-pipeline` | Producer lifecycle for -raw/-data repos: standardize, placement, scrape, build, validate, publish. |
| `/sdv-dataset-lifecycle` | Drive a new or updated release tag through all 12 downstream surfaces across five repos; record deliberate skips. |
| `/sdv-document` | Produce documentation surface: Python returns schema, roxygen @return table, notebook, pkgdown theming. |
| `/sdv-export-parity` | Verify SportsDataverse CSV exports, sdvplot charts, accessible tables and summaries against the same filtered records when reviewing analytics or data tools. |
| `/sdv-guide` | Callable index: what the toolkit has, when to use each part, and the rename map. |
| `/sdv-learn` | Promote a durable session finding into the right toolkit surface, with its detection test. |
| `/sdv-metric-parity` | Check that a metric means the same thing at every layer that shows or ranks it (sdv-py box, -data ladder, sdv-db, GOP): mean-shown, side-asymmetry and split-sum checks on real data, plus the six defect classes. |
| `/sdv-model-build` | Runs an oracle-gated model build to completion: capture the oracle, worktree, harness, per-task TDD, the never-lower gates, league-shim parity, close-out. Renamed from sdv-model-spine in 0.8.0. |
| `/sdv-modeling` | The single modeling reference, 8.4k lines across 22 reference files plus 7 per-sport inventories: which method fits, what data feeds it, what was tried, how to write the fit, which learner to pick, how to explain it, how to put an honest interval on it, how to pool across entities, what the literature says, how to play a Kaggle-style leaderboard with clean leak-free inputs, how to work with tracking data and computer vision, how to model against betting markets, and how to transform, combine, generate and stack features so more real signal reaches the model. |
| `/sdv-polars` | High-performance polars DataFrame patterns for ETL and analytics -- lazy queries, streaming, and Arrow interop; code runs on every polars its lock resolves (sdv-py: 2.0 and 2.2). |
| `/sdv-port` | Port logic between R, Python, and pandas/polars (1.x and 2.x), parity-test-first against real fixtures. |
| `/sdv-python-performance-optimization` | Profile and optimize Python code with cProfile and memory profilers to find and fix performance bottlenecks. |
| `/sdv-r-coverage` | Raise an SDV R package's test coverage: rank zero-coverage families from the CI log, record httr2 responses once and replay them offline, triage empty wrappers into upstream-empty / dead route / parser bug, and set up the Codecov or self-hosted coverage badge. |
| `/sdv-regen-docs` | Regenerate sdv-py reference docs, verify the Docusaurus build, and snapshot a versioned archive at release. |
| `/sdv-repo-audit` | Read-only whole-repo audit at one commit, for R, Python and JS/TS libraries, producers, DB/API services and web apps (mixed repos load every matching checklist): five parallel lenses (contributor docs vs code, companions, front-page coverage vs registries, release/deps/OSV/CI currency, public polish) plus an opt-in claims lens, mechanical probes, a verdict table and cleanup in PR-sized batches; every fix batch needs confirmation. |
| `/sdv-reprocess` | Rebuild a -raw corpus after an sdv-py change: ask how to run it, gather the PRs, lock + SCHEMA_REV bump, clear the runway, launch the reprocess chain (crash-safe, resumable and detached through season_runner.sh), recover, close out. |
| `/sdv-research-paper` | Runs a research paper or abstract (SSAC, CMSAC, JQAS, preprint) as a gated scientific process: design freeze with a prior-access ledger, number provenance including the abstract, a claim-to-evidence audit of every abstract and conclusion sentence, inference on the shared-state cluster unit with bounded nulls, benchmark-integrity, reproducibility, figure, citation and venue checks, then lens review. Includes a verdict table on the installed research-writing skills, personas and plugins, scored blind against a known-defect benchmark. |
| `/sdv-review-pr` | Review one pull request in any SDV or saiemgilani repo: failure-path, test and environment ledgers first, then contracts, security and domain depth; verified findings with failure scenarios; posting needs confirmation. |
| `/sdv-ship` | Land a change: regen docs, preflight, commit, push, bot-triage, codegen gate, merge, stack retarget, release. |
| `/sdv-triage` | Sweep open issues and PRs across the org, classify each, act on tiers 0-1, propose tiers 2-4. |
| `/sdv-web-release` | Verify a sportsdataverse-web PR before and after merge, including the tested commit, review threads, evidence checks, deployment and route content. |
| `/sdv-working-in-notebooks` | Reproducible Jupyter/JupyterLab/marimo/Colab notebook workflows for exploration, analysis, documentation, and teaching. |

## Loops

A loop is a skill that repeats until its completion contract holds; see
`skills/sdv-learn/references/loop-components.md`.

| Loop | When to reach for it | Done when | Budget |
|---|---|---|---|
| `/sdv-diff-and-hold` | Gate a republish of rebuilt release assets: rebuild, diff every season against what is published, classify each moved column into an owner-approved change class, hold on anything outside, then publish tag by tag and verify. | The gate prints OUTSIDE findings: 0 for every season of every tag in scope, and the verify table holds every in-scope tag-season asset, each with remote sha256 and loader row count equal to the local build. | 4 passes / 24h |

## Agents

| Agent | What it reviews |
|---|---|
| `sdv-dataset-coverage-auditor` | Read-only: report which of the 12 dataset propagation surfaces are missing, per dataset or across the inventory. |
| `sdv-docs-reviewer` | Audit or produce the three-column returns table, Python or R, and check that documented names, columns, parameters and paths resolve; map a provider payload into documentation. |
| `sdv-harness-triage` | Triage a validation-harness WARN by finding_type and emit a Verdict. |
| `sdv-issue-triage` | Classify one open issue or PR into one of six verdicts, read-only, with evidence. |
| `sdv-model-reviewer` | Audit new model/validation code: gates, leakage boundary, metric fit, silent no-op, sklearn contract, lineage, oracle joins. |
| `sdv-paper-reviewer` | Hostile-referee review of a paper or abstract against its own code, numbers and history: holdout prior access, claim-to-evidence, cluster-consistent inference, benchmark integrity, reproducibility from a clean clone, figures, citations verified against sources, venue rules. |
| `sdv-parity-reviewer` | Audit a cross-language port for ID-dtype, regex, indexing, null-semantics, and numeric-fidelity bug classes. |
| `sdv-python-reviewer` | Python review by lens: polars (1.x, 2.0 and 2.1/2.2 hazards; requested-column filters) \| http \| parser-contract \| docstring. |
| `sdv-r-reviewer` | R review by lens; owns roxygen/pkgdown/parity, the conditions lens (tryCatch(warning =) that silently empties results) and the cran lens's checks (testthat WARN 0, examples that open a browser, DESCRIPTION spelling), routes general R concerns upstream. |
| `sdv-repo-auditor` | Run one repo-audit lens (contributor-docs \| companions \| coverage \| currency \| polish \| claims) for one archetype or a mixed set (sdv-py, producer, r-package, js-package, web-app, db-service, python-package) at a pinned commit, read-only, and write its ranked, evidence-backed report. |
