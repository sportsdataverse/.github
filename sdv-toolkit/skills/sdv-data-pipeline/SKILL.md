---
name: sdv-data-pipeline
description: Use for the full producer lifecycle in an SDV -raw / -data / -db repo. Phases — (1) standardize the repo onto the template (root pyproject/uv.lock, python/ + tests/ split, bash-only scripts/, CI, R-chain retirement), (2) decide placement BEFORE creating any script — the placement-decides-lifecycle rules, canonical NN_ stage numbering (numbers are intended build order, not run order), idempotency contract, and model-registry requirements, (3) set up a scraping or backfill job expected to run more than ~3 minutes with a user-executable runbook, unbuffered timestamped logging, a live watch command, resumable checkpoints, and env-only rate tuning, (4) build — fetch individual game JSON from the sibling -raw repo over HTTP with a read-through cache (never clone/checkout it on CI) and write tidy parquet, (5) validate, (6) publish via git commit plus per-file gh release upload. Also owns two cross-cutting contracts — the README contract (two mermaid diagrams, a generated automation-status block rendered by tools/render_readme_status.py, and a Reports & explainers section linking model reports out of docs/), and model-pipeline OPERABILITY -- the models/REGISTRY.md location, stage fingerprints for restart-from-any-step, one-model-one-CI-job, and the experiment ledger with in_published_data. Building and gating a model correctly belongs to sdv-model-build; this skill covers registering, operating and publishing it. Invoke for "standardize this repo", "bring this repo onto the template", "where does this script go", "add a script to the raw repo", "new pipeline stage", "one-off driver", "set up a scrape", "backfill season X", "long scraping job", "scraper runbook", "build the dataset", "add a data-repo builder", "publish to the release", "reshape raw to data", "daily processor", "standardize this README", "add the status block", "add the diagrams", "link the model reports", "refactor the model pipeline", "make the models restartable", "one job per model", "add a model registry row", "the model ledger", "feature set registry", "add a feature", "why did the metric move", "what retrains when this dataset changes", or "stand up feature tracking".
---

# Data pipeline — the producer lifecycle for `-raw` / `-data` / `-db` repos

SDV splits producer repos: `-raw` repos scrape and commit raw JSON
(scraping-only — never reintroduce ML/model deps there); `-data` repos own
reshaping, modeling, reports, and publishing. This skill covers the whole
lifecycle across both: standardizing a repo onto the template, deciding
where a new script lives, running a long scrape, building a dataset,
validating it, and publishing it.

## Phase menu — jump to the phase that matches the ask

| Entry phrase | Start at |
|---|---|
| "standardize this repo", "bring this onto the template" | Phase 1 |
| "where does this script go", "new pipeline stage" | Phase 2 |
| "set up a scrape", "backfill season X" | Phase 3 |
| "build the dataset", "reshape raw to data" | Phase 4 |
| "publish to the release" | Phase 6 |
| "standardize this README", "add the status block", "link the model reports" | Phase 1, Step 9b |
| "add the repository layout tree", "render the layout block", "stage inventory" | Phase 1, Step 9b, question 3 |
| "model writeup", "reproducible report", "qmd for this model", "model card with SHAP" | Phase 1, Step 9c |
| "refactor the model pipeline", "make the models restartable", "one job per model" | Phase 1, "Models are pipelines too" |
| "add a feature", "feature set registry", "what retrains when this dataset changes" | Phase 1, "Models are pipelines too" -> the feature-set registry step |

### Review (mandatory, before Phase 6)

- `sdv-python-reviewer` with lens `polars` for any dataframe code, `http`
  for any fetch/retry code.
- `sdv-harness-triage` for **any** validation WARN, passing `finding_type`
  as one of `sweep | extraction | leakage_lint | boundary_leakage | numeric_parity`.

Do not substitute `general-purpose`.

---

## Phase 1 — Standardize the repo onto the template

Authoritative spec: the maintainers' raw-repo standardization design (internal, 2026-08-01)
(decisions D1–D43 + lessons §12.5–12.7). This phase is the executed ORDER with
the traps inlined, from pilots 1–10 (wehoop-wbb pair, hoopR-nba-stats pair,
wehoop-wnba-stats pair, the NCAA campaign pilots) plus the ESPN `-data`
fan-out. A multi-repo standardization needs an **execution ledger** — one
roadmap doc listing every repo × every decision with its verified state;
the maintainers' standardization completion roadmap (internal, 2026-08-07) is
the worked example. Work on `main` via small verified commits (or PRs per
repo protection); the pilots proved 20-file PRs get real bot reviews and
2,000-file ones get silently skipped — split accordingly.

### Sequence (each step = one commit, verified before the next)

1. **Survey first, trust nothing written.** `git status` (other sessions leave
   WIP — never clobber; fold in only self-consistent 2-line cleanups, with
   attribution in the message). Diff `CLAUDE.md`/`copilot-instructions.md`
   claims against `ls` — pilots found files calling live repos "empty
   placeholders" and instructing agents to revert the standardization.
   Correcting actively-false directives belongs in the FIRST commit.
2. **Packaging to root**: `pyproject.toml` + `uv.lock` at root (merge any
   nested `python/pyproject.toml`); package-dir stays `python/`; `tests/` to
   root; kill `requirements.txt`; pinned ruff rule set (`E4 E7 E9 F I`,
   ignore `E712`); pytest `testpaths`/`pythonpath` + an `archive` marker;
   `sportsdataverse` pinned to git main via `[tool.uv.sources]` — **and know
   that this pin resolves at LOCK time, not build time**: the lock freezes one
   commit, and nothing refreshes it when sdv-py's main moves. baseballr-data
   published MLB models for months from a v0.0.75 lock while sdv-py was at
   0.1.4 (discovered 2026-09-01; a plausible source of the per-season vintage
   heterogeneity in its published assets). After any sdv-py merge that a
   consumer repo depends on, `uv lock --upgrade-package sportsdataverse` +
   commit in that repo — and consider a CI staleness warning that compares the
   locked sha's age against sdv-py main.

   **Prove the pin BEHAVIOURALLY after any bump — never from the lock text,
   and never from a sibling PR's green CI.** Because these pins resolve at lock
   time, a merged-green PR proves only that the OLD engine passed. Both NCAA
   producers merged on 2026-09-02 with `uv.lock` still pinning an sdv-py commit
   predating the engine fix their new default depended on. Run something whose
   answer DIFFERS pre/post fix: MBB 2013's pooled σ̂² reads 12,647.0 on the fixed
   engine and ~7,373 on a stale one (`mean(decay) = 0.583`). Two related traps —
   a verification run fired mid-`uv sync` fails with the exact
   `ModuleNotFoundError` signature of a stale pin, so confirm the sync has
   EXITED first; and prefer `direct_url.json` plus a behavioural assert over a
   bare import as the check itself.

   Also: `.Rproj`
   beside `DESCRIPTION`; template gitignore block (bare AND `**/` nested).
   Annotate any deliberately-tracked dir that looks like build output
   (`.bundles/`) IN the gitignore, or someone will "fix" it.
3. **Moves**: `scripts/*.py` → `python/`; tests out of `scripts/`; update every
   reference (`grep -rn "scripts/[a-z_]*\.py"` over sh/yml/md). Interpreter
   resolution via a sourced `scripts/_venv.sh` (this repo's `.venv`, env
   override, loud failure) — pilots found three scripts hardcoding a SIBLING
   repo's venv. Never `uv run` inside long-running scrape entry points (it
   re-syncs mid-sweep); reserve it for tests/lint.
4. **Gates**: `uv lock && uv sync --dev`, full pytest, `ruff check --fix`,
   `bash -n scripts/*.sh`. Wiring pytest for the first time WILL surface dead
   tests and stale paths — fix them here, they are why this step exists.
5. **CI** (`tests.yml`): sparse checkout (`python tests scripts pyproject.toml
   uv.lock` — a 500k-file archive checkout never finishes), `uv sync --frozen`,
   `pytest -m "not archive"`, ruff, `bash -n`. ~30s on a 490k-file repo.
6. **Purges** (own commit, HEAD-only, never rewrite history): committed raw
   JSON superseded by the `-raw` sibling — but "superseded" is a PER-FILE
   claim: diff game-id sets first and copy anything only-here into the raw
   store (pilot 4 found 85 preseason games per family that the sweep's
   season-type scope never captures). When the claim is "already published",
   resolve the tag from **`publish.py:PUBLISH_REPOS`**, not from the repo you are
   standing in: cfb-data's own `espn_cfb_*` tags carry 0 assets and are
   vestigial, while the real assets live on `sportsdataverse-data`. Checking the
   wrong repo — and a wrong tag name (`espn_cfb_team_boxscores` vs
   `espn_cfb_team_box`) — read as "unpublished, do not delete" for a tree that
   was fully published. `.qs` + `.csv.gz` per D30.
7. **R/Python dual-pipeline parity** (`-data`) — **DO NOT retire the R chain.**
   Python is the PRIMARY pipeline and gets the work; R is maintained
   alongside it as a methodological/language equivalent. Two R chains were
   retired on 2026-08-02 under the old rule and had to be restored
   (`hoopR-nba-stats-data` 645 lines, `nfl-data` 251) — if a repo has no R
   twin, that is a gap to fill, not a state to preserve. See Phase 5 for the
   full dataset-level parity policy (what counts as parity, who's
   authoritative, and why `cfb-data` is no longer the exception it used to be)
   — this step is only about NOT deleting the R side while standardizing. Workflows may still be
   Python-only — restoring the twin preserves the METHOD in a second
   language, it does not re-schedule R. When rewriting a workflow: uv, raw
   store over `raw.githubusercontent.com`, season default computed in bash
   (NBA rolls over in OCTOBER; WNBA is calendar-year — never copy one
   league's rule to the other). Keep an annual job if the daily cron windows
   miss an event (WNBA draft is mid-April; daily runs May–Oct).
8. **Docs/close-out**: update the repo's own agent-facing docs to the new
   layout; record lessons in the spec (§12.x); memory topic update.

### Traps that cost real time in pilots (verify, don't assume)

- **Verification must name the ref it verifies.** `ahead=$(git rev-list
  origin/main..main)` says nothing while on a feature branch — this masked an
  unmerged fix TWICE. Print `HEAD=$(rev-parse --short HEAD)
  origin/main=$(rev-parse --short origin/main)` instead. Same rule for a
  brief's "known broken" claim: check it against git BEFORE fixing it — one
  fan-out repo's CI fix was already landed and a stale brief nearly caused
  duplicate work.
- **Check `git status` AFTER committing.** A failed pathspec inside
  `git add -A -- a b c` silently drops the rest; a pilot shipped a workflow
  invoking a script deleted in the same "commit".
- **Pre-commit hooks mutate**: ruff-format strips not-yet-used imports (add
  imports in the same edit as first use); a hook-modified file aborts the
  commit — re-add and re-commit; ALWAYS confirm with `git log -1`.
- **Run lint and format inside the repo tree.** ruff takes its config from the
  file's own folder and up, so a script checked from a scratch copy (`/tmp`, another
  repo's checkout) gets default rules and line length, passes there, then fails
  that repo's CI or is reformatted by its hook. Copy the file into the repo first,
  then run that repo's own `uv run ruff check` and `uv run ruff format --check`.
- **Windows process checks lie**: `pgrep -f` cannot see native `python.exe`
  command lines, and a `CommandLine -match` filter matches the checking shell
  itself. Judge liveness by log growth or an explicit watched PID
  (`commit_loop.sh <pid>` pattern), never by process-name counts.
- **GATE-0 quiescence is TWO-channel** (before standardizing a repo another
  session may be capturing into): a process filter on the COMMAND LINE, AND
  capture-tree mtimes compared across two snapshots ~30s apart. Either channel
  alone reports a busy repo idle.
- **Read `docs/SCRAPING_NOTES.md` in full before touching a stats.ncaa repo** —
  it is normative for that family (transport, pacing, solve-proof), not
  background reading.
- **A guard's refusal rc MUST be distinguishable from a capture-failure rc.**
  A stale `MAX_SEASON=2025` refused season 2026 with rc=2, the range driver
  read that as a capture hard-stop, and an entire WBB pbp campaign captured
  ZERO bundles while discovery looked healthy. Bump the season guard in the
  same commit as the crosswalk-season bump.
- **Census by rows, not by counts.** A full-tree deep parse (99,240 bundles:
  0 corrupt, 0 bm-verify artifacts persisted as captures) is the only honest
  completion claim; the residual 797 contests vs discovery resolved to
  documented skips + pageless games, which a count-only check would have
  reported as loss.
- **Diff-port byte-sibling twins** (MBB→WBB) instead of re-deriving the change
  — see Phase 2's twin-repo rule. **Port the shape; re-probe the endpoint.**
  Four `-raw` siblings' `player_stats`/`team_stats`/`player_core` stages ported
  in hours and carried two hard-won facts forward — but the basketball
  `team_stats` endpoint **404s for college football**, and the CFB
  player-boxscores release the MBB stage reads **does not exist**. A sibling
  proves the stage's structure, never its inputs: probe every endpoint and every
  upstream release asset for YOUR league before wiring it in. (Same rule as
  `-data`'s measured join keys, `sdv-conventions/references/data.md`.)
- **A cross-repo rename (D33) goes reader-side-WITH-FALLBACK first** when the
  writer lives in another repo: accept both names on read now, land the writer
  rename + fallback drop as a tracked follow-up.
- **A package move is not done when the imports compile.** Rewriting import
  STATEMENTS in `.py` files leaves Python embedded in shell and YAML strings
  pointing at the old path, and nothing type-checks or imports those. Moving
  cfb-raw's utils into a package (2026-08-27) left three
  `python -c "... from _cfb_raw_utils import ..."` one-liners behind — two in
  drivers and one in `.github/workflows/*.yml` that computed the DAILY SCRAPE's
  season default. It would have raised `ModuleNotFoundError` on the next
  scheduled run, two days before week 1. After ANY module move, grep the old
  name across `*.sh` + `*.yml` + `*.R`, not just `*.py`, and RUN one of the
  one-liners. **And grep the SIBLING repos that check this repo out**: cfb-data's
  `cfb_model_pipeline.yml` sparse-checkouts cfb-raw as `_raw` and invoked its QBR
  scraper by path — packaging the module (2026-09-01) broke the cross-repo caller
  silently (a `::warning`-and-skip, not a failure). The callers to grep live in
  every workflow that names this repo in a `checkout` step.
- **Rename only import CONTEXTS, never bare words.** In the same move, a
  quoted-dotted pattern meant for monkeypatch targets rewrote the DATA string
  `"rb_eval.md"` — a generated report filename — into
  `"cfb_model_build.rb_eval.md"`. Package names are frequently also column names
  (`cpoe` and `rb_eval` both are), so anchor every pattern to `from X`,
  `import X`, `-m X`. Two more shapes a naive regex misses: subprocess list form
  `["-m", "rb_eval"]` keeps the module in its own literal, and `import X` ->
  `import pkg.X` REBINDS the local name to `pkg`, so every later `X.foo` is a
  NameError unless you add `as X`.
- **`bash -n` has two blind spots, both of which shipped.** CRLF line endings
  in `.sh` fail GitHub runners' syntax gate while Git Bash's `bash -n` passes —
  one repo's tests were red on `main` for days from this alone. And an edit that
  collapses a line-continuation into the two literal characters `\` + `n` also
  passes `-n`, then runs `n` as a command at runtime. Neither is a syntax error.
  The only check that catches both is dry-running the invocation with the
  payload stubbed (`PY=echo bash -c '…'`) and READING what it prints.
- **`uv sync --frozen` in CI, and nothing after it that re-resolves** — an
  `--upgrade-package` step defeats the lock the gate exists to enforce.
- **Kill by CIM + command-line filter, never by process name** — blanket
  `Stop-Process python` would have killed another session's 25-worker
  campaign.
- **Backfills must commit as they run**: launcher starts
  `scripts/commit_loop.sh $$` and flushes once at exit; presence-based resume
  makes stranded-uncommitted work invisible.
- **Bot review economics**: CodeRabbit skips >100 files, Sourcery >300 and
  has a weekly diff budget a purge PR can exhaust for the whole org. Put the
  reviewable logic in the small PR; note the skip in the bulk one.
- **A rate-limited review bot reports a GREEN check while performing no
  review.** CodeRabbit ("Review rate limited" / "you've reached your PR review
  limit") and Sourcery ("weekly rate limit of 500000 diff characters") both did
  this repeatedly on 2026-08-13; several PRs merged bot-unreviewed behind a
  passing tick. Read the check's status DESCRIPTION, not its conclusion.
- For `-raw` capture semantics (write guards, zero-row vs `{}`, floors,
  measure domains, poisoned defaults), defer to
  `sdv-internal-refs/nba/API_NOTES.md` + `ENDPOINT_DECISIONS.md` — those are
  provider-specific and normative there.

### Step 9 — the fan-out phase (docs, schemas, models)

Numbered thin builders, `docs.py` + column-description stores, pydantic
models, schedule-master artifacts (D34). Still **don't scope-creep these into
step 2** — they are gated on a tested build package existing. Executed
2026-08-07 across the ESPN `-data` fan-out; the dominant bug class was
**drift gates that pass locally and would red every PR**.

- **Verify a docs `--check` drift gate with the data payload ABSENT** —
  physically move the payload dir aside to simulate CI's sparse checkout,
  then run the gate. Two repos shipped gates that would have reddened every
  PR: one's sparse checkout omitted `docs`/`README.md`/`CLAUDE.md` so the
  generated files did not exist on the runner; the other's coverage tables
  derive from `*_in_data_repo.csv` manifests deliberately outside the
  checkout, so a CI-side regen always diverged. Fix = add the doc paths to
  the sparse checkout AND exclude payload-derived sections (seasons-built
  line, coverage table) from the drift comparison.
- **When the sparse checkout genuinely cannot see the data the docs derive
  from, do NOT wire `--check` into CI** — document why in the module
  docstring. A permanently-red gate is worse than no gate.
- **The sections `--check` excludes are the ones an offline regen destroys.**
  A `--no-live` docs regen blanked 14 real "Last published" dates to em dashes,
  and because the status block is deliberately outside the drift comparison the
  gate would have passed over the wipe. Offline regen is a read-only debugging
  mode: `git diff` the excluded sections and restore them before staging, or
  don't commit an offline run at all.
- **Column descriptions: leave EMPTY when no description store exists.** An
  empty cell is an honest TODO; an invented or cross-league-borrowed sentence
  is a defect. (Never borrow by column name across leagues.)
- **Preserve each file's existing line-ending convention** when regenerating
  marker blocks — a naive LF rewrite turned a ~20-line diff into 144.
- **Pydantic dataset models are generated from the LATEST PUBLISHED or
  COMMITTED parquet** — never invented, never borrowed from the twin league.
  An unpublished release tag gets NO model until first publish.
- **Loader-schema cross-check fixtures are VENDORED** into the repo with a
  documented refresh command; never read a sibling checkout at CI time.
### Step 9a — `-raw` data must be reachable without a clone

A `-raw` repo is not standardized until its sibling can read it from a runner
that cannot check it out. For the normal case this costs the raw side NOTHING:
per-game JSON is already committed, and `raw.githubusercontent.com` already
serves it per file. There is no publish step to add and no prerequisite to wait
on.

What the raw side DOES owe the consumer:

- **Stable, predictable per-game paths.** `cfb/json/final/{game_id}.json`,
  `nfl/raw/{season}/{game_id}.json`. A consumer builds the URL from the schedule;
  renaming a path silently breaks every downstream build.
- **A schedule/manifest readable on its own** (`cfb_schedule_master.parquet`) so
  the consumer can enumerate game ids without listing a directory it cannot
  clone.

**Season bundles are the EXCEPTION, not the rule.** `hoopR-nba-stats-raw`'s
`nba-stats-raw-json` tag (31 tarballs, 5-37 MB each) exists because that store is
whole-season sweeps of a stats API rather than per-game files. Add bundles only
when a consumer genuinely needs the entire season at once; do not make every raw
repo publish them, and never let a missing bundle block a per-file consumer.

### Step 9b — the README contract (diagrams, reports, automation status)

Measured 2026-08-28 across all 43 `*-raw`/`*-data` repos, then rolled out
through 2026-09-01: the automation-status block, the two-diagram convention AND
the reports section now ship from renderers (31/34 in-scope repos done; the
maintainers' standardization-status ledger (internal) tracks
the remainder). A standardized repo is not done until its README answers four
questions a newcomer actually asks.

**1. Which repo writes what?** Two mermaid diagrams, the
`fastRhockey-nhl-data` / `hoopR-nba-data` convention:

- `graph LR` -- upstream `-raw` -> this repo -> each release tag.
- `flowchart TB` with one subgraph per repo, naming **real script paths**
  (`R/espn_nba_01_pbp_creation.R`), so a reader goes from picture to file
  without asking. A diagram naming only datasets is decoration; one naming
  scripts is documentation.

**2. Where are the models explained?** A `## Reports & explainers` table
linking to model reports, cards, dataset docs and validation output — generated
between `BEGIN/END GENERATED: reports` markers by
`sdv-toolkit/tools/render_reports_explainers.py` (one collapsed row per
generated `docs/{models,datasets,validation}` family, an itemized row per
hand-written top-level `docs/*.md` and `models/REGISTRY.md`; its `--check`
verifies markers only, because the listing derives from docs trees a sparse
checkout may omit). Link OUT,
do not inline: `fastRhockey-nhl-data` embeds a full xG write-up, ~875 lines of a
1,039-line README -- excellent content, unfindable from any other repo, and it
buries the operational sections. `cfbfastR-cfb-data` is the opposite failure:
`cfb_model_reports` generates `docs/models/` on every run and NOTHING links to
it.

**3. Where do I look?** A `## Repository layout` section -- a two-level
directory tree between `BEGIN/END GENERATED: layout` markers, rendered by
`sdv-toolkit/tools/render_readme_layout.py`. Code directories (`python/`, `R/`,
`scripts/`, `tools/`, `src/`, `tests/`, `ops/`) list their stage FILES, because
the numbered scripts are the documentation; every other directory lists only its
child directories, since a season tree's files are thousands of per-game
payloads. A shared glossary annotates the common names so `logs/` reads the same
in all 34 repos. Like the reports block, `--check` verifies markers only -- a
sparse or blobless checkout legitimately omits directories, and a gate that
failed on that would redden every partial clone. The section replaced three
competing shapes found in the fleet (`## Layout` + a path table, `## Structure` +
an ASCII tree, `## Repository layout` + an indented tree) across three different
headings; one heading, one form, one renderer.

Two further sections are on all 27 standardized repos as of 2026-09-01 but
HAND-maintained: `## Consumers` (the R package + docs site and the Python
module + py.sportsdataverse.org that read this repo's releases) and
`## Stage inventory` (the numbered `python/*_NN_*.py` stages plus the model
tags from the manifest). Treat both as part of the contract. The open
follow-up is folding `Stage inventory` into `render_readme_layout.py` (whose
code-directory listing already carries the stage files) so it stops being
typed. And before ANY README edit: a README rendered from `README.Rmd`
(`README_files/figure-gfm/` present) is generated output — edit the Rmd and
knit, never the md.

**4. Is the automation actually running?** An `## Automation & status` block --
the section this template was missing entirely:

| column | source | why |
|---|---|---|
| workflow badge | `https://github.com/<org>/<repo>/actions/workflows/<file>/badge.svg` | red badge = the pipeline is down, visible without opening Actions |
| schedule | the `cron:` in each workflow, rendered in words | "daily 09:00 UTC in-season" beats `0 9 * 8 *` |
| last run | Actions API `workflow_runs[0].updated_at` | a green badge on a workflow that has not fired in three months is still a dead pipeline |
| release tag + last publish | Releases API, the NEWEST **asset** timestamp -- NOT `published_at` | `published_at` is when the TAG was created, and these tags are rolling: assets are replaced in place. `espn_cfb_pbp` reads 2023-05-04 by that field while its assets were re-uploaded 2026-08-03. With zero assets emit an em dash -- nothing was published, whatever the release says |
| assets / size | Releases API asset count + bytes | catches a publish that "succeeded" and uploaded nothing |

Generate it between BEGIN/END markers like the datasets table, from the Actions
and Releases APIs plus the workflow `cron:` lines -- release tags, publish dates,
script order and sibling links are all derivable. Only the one-line summary,
coverage span and report links need authoring.

**Traps, from the pilots and the 2026-08-28 survey:**

- **A status block is live data and MUST sit outside the `--check` drift
  comparison** -- otherwise every run that publishes reddens the gate. But that
  exclusion is exactly what makes the next rule load-bearing.
- **An offline regen must PRESERVE the live block or REFUSE to write it -- never
  emit placeholders.** The two rules above combine into a trap: because the gate
  deliberately ignores the status block, a regen run without Actions/Releases API
  access blanks real dates to em dashes, `--check` passes, and the damaged README
  commits clean. This already happened once: an offline docs regen wiped 14 real
  "Last published" dates and the gate passed over it. Implement one of:
  re-read the committed block and carry it forward when the APIs are unreachable,
  or fail with "cannot refresh status offline". A generator that silently
  substitutes `—` for live data is worse than one that errors, because the gate
  designed to catch drift is blind to precisely this field.
- **A badge proves the workflow ran, not that it published.** Pair it with last
  publish + asset count; the "GREEN job that published nothing" failure mode is
  documented in `daily_cfb_processor.sh` and is exactly what a badge alone hides.
- **Converting a hand-written section to a generated one must PRESERVE its
  prose.** These sections are not only their artifact: `nfl-raw`'s `## Layout`
  carried a "Two stages, not one" explanation under the table that exists
  nowhere else. Replacing the whole section — heading to next `##` — silently
  deleted it. Swap ONLY the structural artifact (the first fenced block or
  markdown table) and leave every other line alone; where the section is prose
  with no artifact, put the generated block ABOVE the prose and keep it. Diff
  size is the tell: a section insert that reports 178 insertions / 168
  deletions did not insert a section.
- **Preserve the file's line endings when writing a block.** Reading with
  universal newlines and writing back with `newline=""` rewrites a CRLF README
  end-to-end, turning a one-section edit into a whole-file diff nobody can
  review. Detect the file's own convention (`"\r\n" if "\r\n" in raw`) and
  restore it on write. Note `Path.read_text()` only grew a `newline=` parameter
  in **3.13** and the workflow runs 3.12 — go through `Path.open()`, which has
  always accepted it. A 3.13 dev box will not reproduce that failure.
- **A test file that CI collects is not a test file CI runs.** The catalog
  workflow invokes `python -m unittest`, which collects ONLY `TestCase`
  subclasses. A pytest-style module of bare functions taking `tmp_path` /
  `monkeypatch` is discovered, skipped in silence, and contributes a green.
  `test_render_reports_explainers.py` sat in exactly that state: nine tests for
  the renderer rolled out to 29 repos, executed zero times. Verify the RUN
  COUNT changes when you add a suite, not just that the job is green.
- **Do not hand-write 29 READMEs.** They will drift into 29 shapes within a
  quarter. One renderer + a `--check` gate, same shape as sdv-py's codegen drift
  gate. `hoopR-nba-stats-data` already proves the marker pattern works
  (`python/nba_data_build/docs.py`).
- **An archived repo says so in the first line.** `hoopR-data` (11 lines) and
  `wehoop-data` (17) are archives; a thin README that does not say "archived"
  reads as neglect rather than intent.

- **A repo with no dataset registry skips D40/D43** — state the reason in the
  ledger rather than inventing a registry to satisfy the decision.

### Step 9c — reproducible model writeups (Quarto → committed GFM)

Every model in a `-data` repo gets a COMPILED writeup: `docs/models/{model}.qmd`
(Quarto, jupyter engine) rendered to a committed `{model}.md` + `{model}_files/`
figures by `scripts/render_model_docs.sh`. Rolled out 2026-09-01 across all 11
model-bearing repos (31 writeups); the per-repo pattern:

- **Driver**: `QUARTO_PYTHON` pinned to the repo `.venv`; `QUARTO_BIN` fallback
  `$LOCALAPPDATA/Programs/Quarto/bin/quarto.cmd`. **If `docs/models/` carries a
  `_quarto.yml` website project, a bare render hijacks output into `_site/` AND
  deletes the committed sibling md** — render with `--output-dir .`.
- **Deps** live in a `docs` dependency-group: plotnine, great-tables, ipykernel,
  nbformat, nbclient (`uv add --group docs …`). SHAP needs NO extra dep:
  xgboost `predict(pred_contribs=True)` is exact TreeSHAP (3-D for multiclass —
  aggregate |contribution| across class margins and say so); for a logistic
  model `coef × (x − mean)` is the exact linear Shapley.
- **Section contract**: ≥ ~600 words of substantive analysis BEFORE the
  Provenance and "Avenues for improvement & open issues" closers; trained-on
  seasons/data stated explicitly; EDA; feature importance; train/test/eval
  metrics; SHAP; calibration/eval visuals; player/team results as great_tables
  with human-readable names + headshots/logos (`fmt_markdown` on prebuilt
  `<img>` columns survives GitHub's style-stripping).
- **Honest eval labeling**: a committed booster + a corpus that grew since the
  fit ⇒ a reproduced split is a *near*-holdout — label it and quote the frozen
  train-time gates separately. Corollary for trainers: persist the split ids +
  a meta sidecar so the exact test set stays reproducible.
- **Anomaly-reproduced-live**: a flagged data defect gets RECOMPUTED in the qmd
  every render (with an out-of-band flag column) so it cannot silently go
  stale — and the page proves the fix when the republish lands.
- **Scale gates**: rank-based oracle gates (Spearman) are SCALE-BLIND — the
  2026-09 MLB incident shipped seasons with league-mean xwOBA of .44–.73 past
  a 0.95 Spearman gate. Every published rate surface needs an absolute
  league-mean band gate beside the rank gate.
- **Release caches**: qmds needing release data cache to `docs/models/.cache/`
  (gitignored) with an exists-check — incremental, offline-after-first-run.
  Analysis code obeys the same join-key dtype discipline as pipelines.
- **Headshot/logo CDNs**: PWHL `assets.leaguestat.com/pwhl/240x240/{id}.jpg`;
  NHL `assets.nhle.com/mugs/nhl/latest/{id}.png`; NBA
  `cdn.nba.com/headshots/nba/latest/260x190/{id}.png`; WNBA
  `cdn.wnba.com/headshots/wnba/latest/1040x760/{id}.png`; MLB
  `img.mlbstatic.com/mlb-photos/image/upload/w_180,q_100/v1/people/{id}/headshot/67/current`
  (names via one batched `statsapi.mlb.com/api/v1/people?personIds=` call);
  ESPN `a.espncdn.com/i/headshots/{sport-slug}/players/full/{id}.png`, team
  logos `a.espncdn.com/i/teamlogos/{ncaa|nfl}/500/{id-or-abbr}.png`; NFL
  headshots come from the `nfl_rosters` release (`headshot_url` + gsis/espn ids).
- **Generator-owned cards coexist**: where a reports generator owns the
  per-model stems (cfb-data), keep it as the compiler and add a Quarto
  `deepdive.qmd` companion under a stem it does not own — never fight the
  generator for its files. A README rendered from README.Rmd
  (`README_files/figure-gfm/` present) must never be hand-edited either.
- Do NOT wire a CI drift gate on renders needing network/data — document the
  manual rebuild command in the doc's Provenance section instead.

---

## Phase 2 — Placement: where scripts live and what they must promise

Read this BEFORE creating any new script. Distilled from the 2026-08-02
30-repo audit (a maintainers' internal note):
703 scripts, 85 orphans, ~55% of recent adds twin-repo copy-paste. The
disease is **indistinguishability** — load-bearing stages that look like
one-offs, and one-offs that live forever beside package code. Placement +
naming carry the lifecycle so a reader (or CI) can tell without archaeology.
This is also the section Task 15's `sdv-conventions` `raw`/`data` archetype
packs reference.

### Placement decides lifecycle (the load-bearing rule)

| Location | Meaning | Contract |
|---|---|---|
| `python/<pkg>/`, `R/` | durable stage logic | importable, tested, invoked by numbered shims / `python -m` |
| `scripts/` | drivers + launchers ONLY | **every file referenced by README run-order, a workflow, or another driver** — the orphan test (CI gate: `sportsdataverse/.github` reusable workflow `orphan-scripts.yml`) |
| `ops/` | recurring operational tools that aren't stages (autocommit, publish bundles, supervise, backup) | one README line each |
| `ops/init/` | one-time bootstraps (the old `0000_`/`0001_` release-init scripts) | 3-line README; never in the stage-numbered namespace |
| `ops/oneoff/` | dated one-shots that must be repo-resident: `YYYYMMDD_<what>.py` | delete or header-mark `DONE` after the run; date = run date |
| gitignored `dev/` or session scratchpad | experiments, probes, session drivers | the DEFAULT birthplace of every new script |

**A script is born in `dev/`/scratchpad; it earns `scripts/` only by being
wired into the runbook/driver/workflow in the same commit.** If a one-off is
actively driving real repo work, commit it to `ops/oneoff/` — never leave it
untracked (the highest-value incident tooling repeatedly had the weakest
provenance).

Hard bans: session-phase names (`fanout_p2.py`, `p7_drop_csvgz.py` — plan-phase
numbers are meaningless outside the session); new siblings for incident recovery
(add a mode/flag to the existing stage script at the chokepoint instead — the
cfb `72b835e0a` hardcoded-True bug was a one-off edit to a durable pipeline);
experiments inside shipped packages.

**The `-raw`/`-data` boundary is one-way**: data repos read raw trees; raw
repos never import from data repos and never grow modeling deps.

### Canonical stage numbering

`-raw` (ESPN family, identical across nba/mbb/wnba/wbb):
`espn_{lg}_NN_{name}_scrape.py` — 01 schedules, 02 pbp, 03 standings,
04 game_rosters, 05 draft, 06 player_stats, 07 team_stats, 08 team_rosters,
09 player_core; 10+ league extras; 99 master. **A missing dataset leaves a
HOLE — never compact.** Cross-repo number semantics beat dense numbering.
`-data`: `espn_{lg}_NN_*_creation` / `{lg}_NN_*` stage files as thin shims over
the tested build package ("the directory listing IS the pipeline"); the daily
driver's ordered array is the single source of sequence truth. Cadence in the
name when not daily: `annual_*`, `weekly_*`. The sh driver is the `00` role.

**The `NN_` numbers are intended build order, not run order** — a stage's
number reflects where it sits in the pipeline's dependency chain, not the
order the daily driver happens to invoke stages in (drivers may parallelize
or reorder independent stages).

### Idempotency contract (every stage)

1. Season/date as CLI args (`-s/-e`), defaults derived (`most_recent_*_season()`).
2. Resume = skip-already-captured **with a validity check** (non-empty,
   parseable) — bare `path.exists` let 3,347 empty `{}` payloads block
   refetch. Presence is not validity: a "captured" flag or file existing on
   disk must still be rejected if it's empty/unparseable. Never persist an
   empty payload. **Validity is not completeness either**: a summary fetched
   before kickoff is large, well-formed and parseable with zero plays. A
   full-history reprocess run during PRESEASON banked one for all 946 unplayed
   2026 CFB games; the existence-only resume then skipped every one, and the
   season would have scraped ZERO play-by-play while every run reported green
   (fixed 2026-08-27). Refuse to bank a final while the provider still reports
   the game as pre-game, and make the resume test "no rows AND still pre-game" —
   NOT "no rows", or a finished game that legitimately has no play-by-play gets
   re-scraped every day forever. **And completeness is not finality.** A payload
   can be non-empty, well-formed and complete *as of the fetch* while the thing
   it describes is still open: ESPN serves CURRENT cumulative standings, so a
   mid-season fetch is a snapshot that freezes the season if banked; a
   career-stats payload GROWS while the athlete keeps playing; a recruiting
   class keeps signing, and 247's 2027 class froze at 4,779 rows against
   5,678–5,952 for signed classes because the resume test was "a
   `_manifest.json` exists" (2026-08-29). **The finality test is DERIVED FROM
   THE DATA — a stated `count`, an `active`/status flag, a signing or
   completion date — never from a marker your own scraper wrote, which records
   only that a fetch happened.** And count ROWS, not scaffolding: a team-stats
   body can ship every category with an empty `stats` list, which a
   category-count check scores as success. (This applies to scrape checkpoints in Phase 3 too — same
   rule, same failure mode.)

   **Before tightening a resume rule, count what it would REJECT on disk.** A
   stricter test carried from a new producer to an old one (`rows == expected`)
   would have invalidated all 26 banked recruit classes — their manifests carry
   `expected: null`, a field that postdates them. Reading the actual manifests
   first turned a 26-class re-scrape into a 1-class refresh. A guard is a schema
   change to the corpus it guards; run it against the banked data before shipping it.
3. Atomic writes (tmp+rename); never overwrite a complete artifact with a
   partial; masters upsert by game_id, never wholesale clobber.
4. Boolean flags: the tolerant house `str2bool` (unknown → False, never raises —
   a cron typo must not trigger a full re-scrape). `argparse type=bool` is a
   BUG (truthy-string, `bool('false') is True`), and thread the parsed flag
   all the way to dispatch — a one-off hardcoded `True` in a dispatch tuple
   severed `-r` for months (cfb `72b835e0a`). Same rule applies to scraper
   CLI flags in Phase 3.
5. Rate/pace env-only, ONE naming convention per repo family — see Phase 3
   for the concrete env-var names and per-site tuning.
6. Publish: `--dry-run`/`--publish` mutually exclusive; per-file `--clobber`;
   `.done_<season>` sentinels written only on rc 0.
7. Wholesale re-runs always safe; drivers log per-stage elapsed seconds into the
   run summary (pipelines are benchmarkable run-over-run).
8. Driver failure ledger: one dead stage doesn't stop siblings, partials still
   commit, the run exits RED at the end.

### Models are pipelines too

> This section covers OPERATING a model: registering it, retraining it, and
> shipping it. **Building and validating one is `sdv-model-build`** -- oracle
> capture, the never-lower gate rule, leakage splits, metric fit. Reach for that
> skill before writing model code; reach for this one once the model exists and
> has to run on a schedule.

#### Who owns which step

The stage order below (`ingest -> features -> train -> evaluate/gate -> package
-> publish -> integrate`) is the *shape of the pipeline*, not a claim that this
skill owns every step. Two skills touch it and the split is by **first vs
recurring**:

| Step | First time it is built | Every scheduled run after |
|---|---|---|
| choose the method, the features, the metric | `sdv-modeling` | unchanged |
| ingest, features | `sdv-model-build` | this skill (a fingerprinted stage) |
| train | `sdv-model-build` | this skill (a fingerprinted stage) |
| evaluate / gate | **`sdv-model-build` owns the gate DEFINITION** -- what it measures and the floor, set below the value observed at gate time | this skill RUNS that gate unchanged and fails the job on it; it never redefines or relaxes it |
| package | `sdv-model-build` | this skill |
| **registry row** | `sdv-model-build` writes the first row when it publishes | this skill updates `last retrain` and the gate values on every run |
| **publish** | `sdv-model-build` for the initial release | this skill thereafter |
| **retrain wiring** | this skill, always -- a model that ships without a scheduled retrain is the `retrain_xg_models.R` stranding failure | this skill |
| `in_published_data` ledger field | neither, until a reprocess ships it | this skill, when the reprocess runs |

The one rule that resolves any remaining ambiguity: **`sdv-model-build` decides
what "correct" means; this skill keeps it running and never changes that
definition.** If a scheduled run wants a lower gate, that is a model change and
belongs back in `sdv-model-build`, not a threshold edit in a workflow file.

Stage order: ingest → features → train → evaluate/gate → package → publish →
integrate. Every published artifact gets a **Model registry row** in
`models/REGISTRY.md` (model | artifact(s) | release tag | training data |
fitting script | gates at publish | last retrain | cadence — `frozen` is valid
but must be explicit; unknown cells are `TODO`, never fabricated). A retrain
recipe referenced by nothing is the `retrain_xg_models.R` stranding failure.
Gates sit upstream of publish and are never lowered; `feature_names` verified at
package AND consume time. Training experiments are born in `dev/` like any other
one-off.

**The registry lives in `models/REGISTRY.md`, not CLAUDE.md** (moved
2026-08-28, cfbfastR-cfb-data#51). A table a test parses is repository data, not
agent instructions. Do NOT put it in `docs/models/` — report generators
regenerate that directory and overwrite its `README.md`, so a hand-maintained
file there is silently clobbered.

#### Operability: numbered per-model pipelines (directive 2026-09-01)

**Every model gets its OWN numbered pipeline script** —
`python/<lg>_model_NN_<model>.py` — FLAT in the top-level `python/` dir (directive 2026-09-01), beside the numbered data stages; shared helpers (`_stage.py`, `fingerprint.py`) live in the existing library package — plus a bash driver
(`scripts/<lg>_models.sh`) that runs any subset by number or model name.
Numbering is intended build order. The stages are THIN: training logic stays in
the shared trainer package (one implementation); each stage owns only its
model's operability — argparse, fingerprint skip/`--force`, gate rc, ledger
append. Data pipelines get the same treatment as a sibling family
(flat `python/<lg>_data_NN_<stage>.py` + `scripts/<lg>_data.sh`,
thin passthroughs to the library CLIs) so the repo's lifecycle is enumerable
from the tree — "Option A, numbered domain packages": library packages stay
put, no import strings move. Worked exemplar: `nfl-data`
(`nfl_model_01_ep` … `nfl_model_11_punt` over `model_training`, plus
`nfl_data_01_ingest` … `nfl_data_05_ratings_weekly`; commits b3499f2 +
1e1dd87).

- **Fingerprints are the highest-value single change (models only).** Each model
  stage writes `hash(code subtree, config)` beside its output
  (`.fingerprints.json`) and skips when unchanged unless `--force` — feature
  lists and hyperparams live in the code subtree, so they are inside the digest
  for free. DATA stages do NOT fingerprint-skip: they are refresh jobs whose
  inputs change upstream without a code change, and a skip there is silent
  staleness.
- **One model = one CI job.** The workflow matrix enumerates the stage scripts;
  a `stages` dispatch input selects a subset (match number/name in env-passed
  bash — never `${{ }}`-interpolated into the script body, that is a
  shell-injection surface).
- **The stage list has ONE home: `models/manifest.yaml`** (both families). A
  per-row guard test keeps manifest ↔ `REGISTRY.md` rows ↔ stage files ↔
  publish routing maps in lockstep, bidirectionally; artifacts trained
  elsewhere sit in an explicit `EXTERNAL_ARTIFACTS` exclusion, never silently.
- **Ledger: `models/ledger.jsonl`** appends one line per trained model
  (fingerprint, config, gates, `delta_vs_champion`, `in_published_data: false`
  until a reprocess actually ships the scores). When the retrain workflow is
  `contents: read`, CI ledger lines travel in the uploaded run artifact and
  local retrains commit theirs.
- **Know what a guard actually guarantees.** `cfbfastR-cfb-data`'s old test
  matched on PACKAGE names, not per-model rows: deleting the `ep` row still
  passed. Verify by deleting a row (and reordering two feature columns) before
  trusting any of these gates.

#### Step: stand up the feature-set registry (do this before any modeling refactor)

**Trigger.** Any of: "add a feature", "why did the metric move", "this dataset was
republished, what retrains", "refactor the model pipeline", or a first pass through
this section on a repo that trains models.

**Precondition.** The repo has `models/REGISTRY.md`. If it does not, that comes
first — the feature sets key off its rows.

**Check whether it already exists** before writing anything:

```sh
ls features/*.yaml 2>/dev/null || echo "no feature-set registry in this repo"
grep -rn "FEATURES\s*=\|_SOURCE\s*=" python/ --include=*.py | grep -v ".venv" | head
```

The second command is the important one: **it prints the feature lists that
already exist in code.** Those are what the registry describes. Do not invent a
list beside them.

**Then follow `sdv-modeling/references/tracking.md` §3**, which carries the YAML
shape and the three-step migration. The short version, and the order is
load-bearing:

1. **Generate** one `features/<model>_v1.yaml` per registry row, from the
   constants the grep found. v1 must reproduce today's lists exactly — it is a
   description of what ships, not a redesign.
2. **Gate the equality** with a test per model: the YAML's *ordered* `columns`
   equals the code's list. The registry is redundant at this point, which is
   correct — it earns trust before it earns authority.
3. **Invert the dependency**: the training code reads the YAML, the constant is
   deleted, and the gate becomes a check against the shipped booster.

**Verify the gate bites before trusting it.** Reorder two columns in a YAML and
confirm the test goes red. This repo already has a registry↔stage test that
matches on *package* names rather than per-model rows — deleting a model row
still passed it. A correspondence test that cannot fail is decorative.

**Do not do this as a side effect of another task.** It touches every training
entry point; it is its own PR.

#### The ledger field nobody tracks: did the feature reach published data?

A feature can be trained, gated, promoted, committed and released, and still not
be in the published dataset — reaching it requires the reprocess (20,698 games
for CFB). Record `in_published_data` (null until a reprocess ships it, then that
run's id) per ledger row, alongside `delta_vs_champion` and a **required note on
promotion**. The scientific unit is the delta against the incumbent, not the raw
metric. A promoted-but-never-shipped backlog is invisible without this column.

#### Committing model artifacts

Commit **promoted models only**, never sweep output, and only after the ledger
exists — otherwise binaries land with no card, no fingerprint and no reason. CFB's
full artifact set is 27.5 MB across 22 assets, which is affordable against a 1.4 GB
repo a few times a year and ruinous nightly; git keeps every version forever.
Check the outlier first (`fd_model.ubj` alone is 15.2 MB) before it becomes
permanent history. Releases stay the archive for superseded versions.

### Twin repos

NBA↔WNBA stats-raw and MBB↔WBB share near-identical stacks. Until the shared
league-parameterized engine package lands: a fix in one twin ports to the other
**in the same session, verified** — drifted twins have already shipped a crash
one side didn't have.

---

## Phase 3 — Scrape: a user-executable runbook for long jobs

Any scrape/backfill expected to run more than ~3 minutes (ESPN,
stats.nba.com/wnba.com, stats.ncaa.org, Savant) must be **runnable and
watchable by the user directly**, not babysat through the assistant: the
user copy-pastes one command, sees real-time timestamped output, can Ctrl-C
safely, and can resume from a checkpoint. The assistant may additionally
watch in the background, but the user never waits on the assistant to learn
a job's status.

### Step 0 — find the owning `-raw` repo (before writing anything)

Scraped output belongs in the SDV `-raw` repo for that provider family, in
its **canonical committed tree** — raw per-game JSON is committed directly
to git (the chosen pattern, at scale; do NOT warn about repo bloat and do
NOT stage output in scratch/`dev/` dirs). If a `-raw` repo exists for the
family, the job runs THERE, extending its existing scraper — not as a new
standalone script elsewhere.

| Family | Repo | Data tree | Scraper entry |
|---|---|---|---|
| NFL | `nflverse-dev/nfl-raw` | `nfl/raw/{season}/{game_id}.json` | `python/scrape_nfl_json.py -s/-e` |
| CFB | `cfbfastR-dev/cfbfastR-cfb-raw` | `cfb/{json,game_rosters,play_participants,schedules,betting,power_index,qbr}/…` | `python/scrape_cfb_json.py` (+ per-dataset `scrape_cfb_*.py`) |
| MBB | `hoopR-dev/hoopR-mbb-raw` | `mbb/{json,game_rosters,schedules,standings,team_rosters,team_stats,player_season_stats}/…` | `python/` scrapers + `scripts/daily_mbb_scraper.sh` |
| NBA / NBA-stats | `hoopR-dev/hoopR-nba-raw`, `hoopR-nba-stats-raw` | mirrors the mbb shape | family scrapers |
| WBB / WNBA | `wehoop-dev/wehoop-{wbb,wnba,wnba-stats}-raw` | mirrors the mbb shape | family scrapers |
| NHL / PWHL | `hockey-dev/fastRhockey-{nhl,pwhl}-raw` | `nhl/…` | `python/` + `scripts/` |

Before writing: `ls <family-dir>/` + read the repo's `CLAUDE.md` — the
existing tree IS the spec (per-dataset subdir names, season partitioning,
id scheme e.g. nflverse ids for NFL). New dataset for the family → new
sibling subdir following the same shape, never a new top-level layout.

**Repo placement conventions:**

- Launcher script → the repo's `scripts/` (next to `daily_*_scraper.sh` /
  `backfill_*.sh`); logs → the repo's `logs/`. Follow Phase 2's placement
  rules (stage-numbered scrapers, `ops/oneoff/` for dated one-shots, the
  orphan test on `scripts/`).
- **Inventory/checkpoint**: most families keep a
  `*_schedule_master.parquet` with per-game boolean flags for which
  artifacts exist. Upsert flags after a run; on first run of a NEW flag
  column, the master's schema predates it — add the column with a default
  before joining, and mind polars join-suffix naming on the upsert (see
  Phase 4's gotchas for the fuller version of this failure — it has hit
  both scrape checkpoints and build joins).
- **Commit cadence**: batch (per-day or per-season chunk), not per-game;
  conventional message e.g. `feat(raw): 2025 wk14 games`.
- Wire the job into the repo's daily cron script if it should recur.

### Deliverables (all three, every time)

1. **A launcher script** (`scripts/run_<job>.sh` in the owning repo — or
   `dev/` only when no `-raw` repo owns the family) the user runs in their
   own terminal.
2. **A live watch command** handed back verbatim, e.g.
   `tail -f <log>` or
   `powershell -Command "Get-Content -Path <log> -Tail 5 -Wait"`.
3. **A resume story**: the job skips already-captured work on restart, so
   Ctrl-C + rerun is always safe.

### Launcher script requirements

```sh
#!/usr/bin/env bash
export PYTHONUNBUFFERED=1        # real-time lines, no 4KB buffering lag
export PYTHONIOENCODING=utf-8    # cp1252 chokes on unicode/emoji in piped output
LOG=logs/<job>_$(date +%Y%m%d_%H%M%S).log   # the owning repo's logs/ dir
mkdir -p logs
python <scraper>.py "$@" 2>&1 | tee -a "$LOG"   # append (>>-style), never truncate
echo "EXIT=$?" | tee -a "$LOG"   # grep-able completion marker; do NOT trust a
                                 # 'COMPLETED' print the script may emit early
```

- **Timestamps on every log line** (scraper-side `logging` format with
  `%(asctime)s`) so hangs are visible as a stalled clock, not a mystery.
- **Rate limits are env-only — never hardcoded.** Expose
  `STATS_RATE_HITS` / `STATS_RATE_MAX` / `STATS_RATE_WINDOW` (or the job's
  equivalents) so the user can re-tune pace without a code change or a
  round-trip through the assistant.
- **Graceful Ctrl-C**: catch `KeyboardInterrupt`, flush the checkpoint,
  exit non-zero.
- **Resumable checkpoint**: derive done-ness from what's on disk
  (per-game JSON present ⇒ skip) rather than a separate state file when
  possible — the data IS the checkpoint. Apply Phase 2's idempotency-contract
  validity check (item 2): presence is not validity, reject
  empty/unparseable payloads too.
- **Boolean CLI flags**: apply Phase 2's idempotency-contract rule (item 4)
  — tolerant `str2bool`, never `argparse type=bool`, flag threaded all the
  way to dispatch.
- **Season-scoped sentinels** (multi-season campaigns): write
  `.done_<season>` only on exit 0, never on an output file's existence.
- **Per-stage timing**: the driver logs elapsed seconds per stage into the
  run summary so pace regressions are visible run-over-run.

### Per-site gotchas (check before writing the script)

| Site | Constraint |
|---|---|
| `stats.nba.com` / `stats.wnba.com` | TLS/JA3-blocks plain `requests` (silent HANG, not an error) → `curl_cffi` `impersonate="chrome"`. Datacenter/cloud IPs also hang — run from a residential IP only. Gate live tests with `SDV_PY_NBA_STATS_LIVE=1`, not the generic live gate. |
| `stats.ncaa.org` | Unfriendly to direct traffic — route through the proven proxy client; keep parallelism at 1–2. |
| ESPN Core v2 | 403s under aggressive parallelism; Site v2 is more forgiving. Keep workers low and never re-scrape already-captured games. |
| ESPN Site v2 | **Soft-throttles as HTTP 200 with the payload array absent** — no exception, so a per-item `except` logs nothing and the run reports success. An instrumented sweep returned 239/362 rosters empty with zero errors; paced, 0. Assert the expected array is PRESENT per response, count the misses, and treat a nonzero count as throttling — not as a roster gap. |
| All | Bound ATTEMPTS, not saves — an id-walk without an attempt cap can 404-flood (the CBS incident: 8,400+ wasted requests). |

### Assistant-side conduct while the job runs

- Launch **the user's script, not an inline command**, and hand back the
  watch command in the same message.
- If also monitoring: use a background task and report on completion — no
  foreground sleep-polling, and never paste the log into the reply
  (summarize + give `cat <log>`).

---

## Phase 4 — Build: read raw, write tidy parquet

| Data repo | Reads from | Package layout | Publishes to |
|---|---|---|---|
| `nflverse-dev/nfl-data` | `nfl-raw` `nfl/raw/{season}/{game_id}.json` | `python/{nfl_data_ingest, native_pbp, nfl_model_publish, model_training}` | `sportsdataverse-data` releases (`nfl_model_pbp`, `nfl_model_artifacts`, `nfl_4th_down_models`) |
| `cfbfastR-dev/cfbfastR-cfb-data` | `cfbfastR-cfb-raw` `cfb/{json,…}` | `python/{cfb_data_ingest, cfb_data_build, cfb_model_build/*}` + the retained R twin | `espn_cfb_*` tags on **`sportsdataverse-data`** (NOT the repo's own tags — those are vestigial, 0 assets; `publish.py:PUBLISH_REPOS` is the truth). **Python is the released producer** (2026-08-27) |
| `hoopR-dev/hoopR-nba-stats-data` | `hoopR-nba-stats-raw` | `python/nba_data_build` | git commit + `sportsdataverse-data` release tags (e.g. `nba_stats_pbp`, `nba_stats_possessions`, `nba_stats_game_lineups`) |
| `hoopR-dev/hoopR-{mbb,nba}-data`, `wehoop-dev/wehoop-*-data`, `hockey-dev/fastRhockey-*-data` | family `-raw` mirror | family-shaped | family releases |

Cron entry point: `scripts/daily_<family>_processor.sh` (data side) mirrors
the raw side's `daily_<family>_scraper.sh`. The target repo's `CLAUDE.md` +
existing package layout govern over this table — read them first.

1. **Ingest** — read the sibling `-raw` data; never re-scrape it, and **on CI
   never clone or check it out.** A `-data` job fetches **individual game JSON
   files over HTTP** — that is the normal shape, not a fallback.

   Why it is a hard rule: cfb-raw is **17.4 GB** on the API (71 GB on disk);
   `daily_cfb.yml` records that even `--filter=blob:none --depth 1` did not
   finish inside 10 minutes while downloading the one needed file took ~2s; and
   on 2026-08-27 an `actions/checkout` of the 1.4 GB `cfb-data` repo sat **45
   minutes** before being cancelled. A clone that works today is a timeout
   waiting for the season that adds enough games.

   **The canonical implementation already exists** —
   `cfb_data_ingest/fetch.py::fetch_final`. Copy its shape rather than inventing
   one; every element earns its place:

   - **URL per game from the schedule**: `{RAW_BASE}/json/final/{game_id}.json`,
     with ids from `season_game_ids()` reading the schedule master over the same
     HTTP base. Never list a remote directory.
   - **Read-through disk cache** keyed `cache_dir/{game_id}.json`, so a re-run
     or a resumed build refetches nothing. This is what makes a 20,698-game
     season tolerable.
   - **Corrupt-cache guard**: `json.loads` the cached file before trusting it and
     re-fetch once on failure. A half-written cache entry from an interrupted run
     is otherwise indistinguishable from a good one, and poisons every later run.
   - **Fail-soft per game** with fetched/skipped/missing counters. One missing
     game must never abort the season; the counters are what make "we got 19,900
     of 20,698" visible instead of silent.
   - **Fetch through `dl_utils.download`** for the pooled session and
     retry/backoff — and bound it in CI with `SDV_PY_HTTP_RETRIES` /
     `SDV_PY_HTTP_TIMEOUT`, because at 20k requests the default 15 retries x 30s
     is a hang, not resilience.
   - **Injectable `downloader=`** so tests run fully offline.

   Bundles (whole-season tarballs) are the exception — see Step 9a. Unpacking one
   on a Windows path needs `tar --force-local`. Either way the base comes from
   config/env (`SDV_VALIDATION_*_DATA_ROOT`, `CFB_RAW_ROOT`, a raw-store URL
   root), never a hardcoded absolute path, and reading logic lives in
   `<x>_data_ingest/`.

2. **Build** — a builder module per dataset in `<x>_data_build/` (mirror the
   existing builders' signature/CLI), following Phase 2's stage-numbering and
   idempotency contract. polars 1.x/2.x; snake_case columns; one canonical dtype
   per id at the boundary; empty frames carry the documented schema;
   partition output like the released dataset (per-season parquet is the
   norm).

Validation is Phase 5; publishing is Phase 6 — don't skip either on the way
from a built frame to a release.

### Publish exactly what THIS run produced — never a directory glob

A publisher must upload the explicit set of assets the run just wrote, keyed by
what the build returned. Do **not** glob the staging directory.

The failure is not hypothetical and it is not rare — CodeRabbit found it in two
independently written producers on the same day (2026-09-02):

* `hoopR-nba-stats-data#35` — the staging dir could hand `upload_artifacts` an
  asset left by an earlier run.
* `cfbfastR-cfb-data#58` — `_publish` globbed the tag dir while
  `sportsdataverse_upload` defaults to `overwrite=True`, so a stale local
  parquet would **replace a good release asset**.

Why it keeps happening: an empty-frame guard stops you **writing** a bad asset,
and everyone stops there. It does nothing about **uploading** an old one, so the
guard reads as complete while the back door is open. A season the build skipped
this time — because the payload is now empty, or unreadable — still has last
week's file sitting in the staging directory.

Two acceptable shapes:

1. Upload the recorded paths (`written` keyed `"<tag>/<asset>"`), or
2. Clear the staging dir for the seasons being rebuilt, **once per build**, so
   the directory and the run's output are the same set.

If you take (2), hoist the clear ABOVE the endpoint loop. A tag can carry
several endpoints (NBA matchups two, draft combine five) and clearing per
endpoint deletes the previous endpoint's freshly written assets, leaving only
the last — a bug introduced while fixing this very issue.

Pin it with a test: a stale file in the tag directory must not be uploaded.

### Gotchas

- **Raw/data boundary is one-way** — see Phase 2; data repos read raw trees,
  raw repos never import from data repos.
- **Loader handoff**: if sdv-py (or an R package) should load the new
  dataset, that's a separate consumer-side PR (cached loader + returns
  schema) — note it as follow-up, don't bundle it into the producer change.
- **New master-flag columns**: upserting a new boolean flag into a
  `*_schedule_master.parquet` whose schema predates it crashes on first
  run — add the column with a default before the join. This is the same
  master-parquet file Phase 3's scrape checkpoints upsert into, so the fix
  applies on both the scrape and the build side.

---

## Phase 5 — Validate before publish

Run the validation-harness checks the repo wires (constant-column,
extraction coverage, parity vs the PRIOR release for overlapping seasons).
The harness has caught real producer bugs — do not skip.

**R/Python parity (standing policy, 2026-08-03):** `-data` repos carry BOTH
pipelines — Python primary, R maintained as the methodological equivalent,
both moving together (Phase 1 covers not retiring the R chain while
standardizing; this is the ongoing gate). Parity is keyed on the DATASET,
not the file: R is dataset-per-file (`espn_{lg}_NN_{dataset}_creation.R`),
Python is layer-per-module (`{lg}_data_build/{ingest,reshapers,build,
publish}.py`) with datasets as `config.REGISTRY` rows. Before publishing a
dataset, confirm the other language still produces it; a dataset that
exists on only one side is a parity gap to close, not a simplification.
**Neither side is automatically authoritative** — a divergence is a review
item, decided on which is methodologically right.

`cfb-data` USED to be a codified exception where R was the released producer
and python had to parity-match. **That is no longer true (verified
2026-08-27):** `scripts/daily_cfb_processor.sh` is itself the port of
`espn_cfb_01..15`, its header records that the last R producer
(`team_summaries`) was retired, and `daily_cfb.yml` runs the PYTHON processor —
only `run_summary.R` still executes. Python is the producer; the R chain is
retained under D20 as the unscheduled methodological twin, which is the normal
state, not an exception. Do not resolve a CFB parity dispute in R's favour on
the strength of the old rule.

Dispatch the mandatory Review agents (top of this file) before moving to
Phase 6 — `sdv-python-reviewer` on any dataframe/HTTP code touched during
the build, `sdv-harness-triage` on any WARN the validation run surfaces.

---

## Phase 6 — Publish

> **Before running ANY R stage, read the publish + manifest rules in
> `sdv-conventions` → `references/data.md`.** Two things there are
> incident-grade, not style: an `R/espn_<lg>_*_creation.R` stage publishes to
> the LIVE release with no dry-run gate (running one locally overwrote three
> WNBA tags on 2026-08-07), and the in-tree manifests are append LOGS that
> `publish` collapses — deduplicating them destroys intended history.

Two mirrors, both required when the repo uses both:

- **git commit** of the data tree (batch, conventional message);
- **release assets**: `gh release upload <tag> <one-file> --clobber` —
  **per-file loop, never a multi-file glob** (multi-asset uploads
  silently drop large files). Respect the repo's release map — e.g.
  nfl `nfl_model_publish` has `DECISION_MODELS_RELEASE_MAP` (fd →
  `nfl_4th_down_models`, rest → `nfl_model_artifacts`) that the generic
  subcommand ignores; check where each artifact belongs before uploading.
- **Piggyback releases**: several families publish onto an EXISTING release
  tag (`espn_cfb_*`, `sportsdataverse-data`) rather than cutting new ones —
  find the tag the released dataset already lives under.

**Wire the cron** — add/extend `scripts/daily_<family>_processor.sh` so the
daily run picks the new dataset up; log to `logs/` with Phase 3's scrape-job
logging conventions (unbuffered, timestamped, `EXIT=$?`).

**Loader handoff** — if sdv-py (or an R package) should load the new
dataset, that's a separate consumer-side PR (cached loader + returns
schema); note it as follow-up rather than bundling it into the producer
change.

### Gotchas

- **Publishing the data and publishing the artifact that DESCRIBES the data
  are separate steps — usually only the first is wired.** Three instances in
  one night (2026-08-13): per-tag release `README.md` assets stayed stale after
  the docs PR merged (needed a cutover re-run); sdv-db's API surface is
  generated from a committed DB snapshot, so it lags its catalog; and per-tag
  `<tag>_in_data_repo.csv` manifests were never written by the Python publish
  path at all — the R→Python port dropped the step, leaving manifests declaring
  1 season while 30 were published. The fix that worked: a read-only `check`
  that compares the tag's ACTUAL asset seasons against the manifest and exits
  non-zero on disagreement — **compare the SET, not the count** (a count-only
  check passes while the seasons are wrong).
- **Don't cut a parallel `_v3`-style tag — widen the production one.** A
  parallel tag accumulates consumers and becomes hard to retire.
  `nba_stats_pbpv3` / `possessions_v3` / `lineups_v3` ran beside production
  until the pipeline was widened to admit every NBA season type, which made
  them a strict subset (`v3_not_in_prod = 0`); they were deleted 2026-08-13,
  but only after a consumer-repoint sweep. If a parallel tag is unavoidable,
  name its retirement condition when you cut it.

Hand off to `/sdv-ship` for the PR/merge flow once the dataset is committed
and published.
