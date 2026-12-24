---
name: sdv-ship
description: >-
  Use when landing any change in a SportsDataverse Python repo — the full ship lifecycle, enterable at any phase. Phases: (1) regenerate codegen docs, (2) preflight — ruff, the mypy ratchet, tests scoped to changed files, and the repo's guard tests and mutation-registry dry-run when it has them, (3) commit and verify it landed, (4) push, (5) triage automated review comments from CodeRabbit, Copilot, and Sourcery in parallel with CI rather than after it — starting by PROVING a review happened at all, since six distinct green bot signals (zero unresolved threads, a `pass` check that means rate-limited, a `skipping` Sourcery budget exhaustion, a review predating the head, an empty review shell, an unreviewed draft) each read as reviewed while nothing was; the surviving test is `review.commit_id == head.sha` AND a non-empty body AND zero unresolved threads, then reading the body for the Outside-diff-range findings that never became threads, (6) confirm the codegen drift gate is green — CI-green means the codegen gate only; remote test jobs are observed and reported, never waited on, (7) merge and confirm state is MERGED before any branch cleanup, (8) retarget and rebase stacked children after a squash-merge, (9) cut a release — version bump, CHANGELOG entry, docs snapshot, GitHub Release tag. Invoke for "ship this", "preflight", "quick check before commit", "lint+type+test my changes", "open the PR", "merge the PR", "land this change", "address the coderabbit comments", "resolve the bot reviews", "handle the copilot review", "merge the stack", "land these stacked PRs", "retarget after merge", "stacked PRs", "cut a release", "release 0.0.x", "ship a new version", "publish to PyPI", "bump the version and release".
---

# Ship a change (sdv-py)

A gated checklist for the full lifecycle of landing a change in
`sportsdataverse-py` — from regenerating docs through a PyPI release. The
ordering is load-bearing: each gate caught a real failure in past sessions
(stale generated docs failing CI, a silently-aborted ruff commit, a branch
deleted before merge was confirmed). **Do not reorder, and do not skip a gate
because a step "looks clean."** Create one todo per phase step and check them
off as you go.

## Phase menu — jump to the phase that matches the ask

| Entry phrase | Start at |
|---|---|
| "preflight", "quick check before commit" | Phase 2 |
| "ship this", "open the PR", "land this change" | Phase 1 |
| "address the coderabbit comments", "resolve the bot reviews" | Phase 5 |
| "merge the stack", "retarget after merge" | Phase 8 |
| "merged main into the PR", "catch-up merge" | Phase 8, catch-up merges |
| "cut a release", "publish to PyPI" | Phase 9 |

Do NOT replay earlier phases when entering mid-flow. State which phase you
are starting at, then proceed forward from there.

## Preconditions

- Run from the repo root (any checkout; do not hard-code a path — use
  `git rev-parse --show-toplevel` if you need it).
- This repo uses **uv**. Prefix Python tooling with `uv run`.
- **Never branch-ship from `main`.** If `git branch --show-current` is `main`,
  create a feature branch first (`git switch -c <type>/<slug>`) before committing.
- Commit convention: **Conventional Commits** (`feat(nfl): ...`, `fix(cfb): ...`).
  **Never add an AI `Co-Authored-By` trailer** (Claude/Copilot/etc.) — the human
  author is the sole attributable contributor. See CLAUDE.md.

## Phase 1 — Regenerate docs

1. **Regenerate generated docs (codegen drift gate).** If the change touched any
   endpoint YAML (`tools/codegen/endpoints/*`), schemas, docstrings, loaders, or
   wrappers, the generated reference subtree is probably stale and **CI will fail
   on it**. Regenerate, then check:

   ```sh
   uv run python tools/codegen/generate.py          # regenerate wrappers + docs
   uv run python tools/codegen/generate.py --check   # must exit 0 (drift gate)
   ```

   If `--check` is non-zero, the generated tree drifted — regenerate and stage
   the result. The same gate runs in CI and the `sdv-codegen` pre-commit hook.

   **The CI job is `--check` PLUS the codegen tests.** `tests/codegen/` runs
   inside that same gate, so it travels with the regen even when Phase 2 is
   otherwise scoping tests to changed files — a hardcoded wrapper-count
   assertion in `tests/codegen/` reddened CI after a perfectly clean `--check`:

   ```sh
   uv run pytest tests/codegen/ -q
   ```

   **Branch head, not per-task.** On a multi-commit / multi-task branch, re-run
   the gate at the FINAL branch head even if it passed mid-branch — later
   commits that add exports or docstrings silently invalidate an earlier
   regeneration (per-task green does not compose; this failed a real
   whole-branch review).

   **Shadow check before regenerating.** If the branch added a new module under
   a package with generated wrappers, first confirm the filename doesn't shadow
   a wrapper function (see Phase 2's new-module check). Regenerating WITH a
   shadow in place silently DROPS the shadowed wrapper from the generated
   `parsed/` module — fix the name first, then regenerate.

2. **Update changelog / docs / tutorials (conditional — skip only if truly N/A).**
   - **User-facing change** (new function, renamed/removed surface, behavior or
     dependency change)? Write the changelog entry:
     - **The repo has a `changelog.d/` directory** (sdv-py since #735): add a
       fragment, `changelog.d/<slug>.<group>.md`, and do **not** edit
       `CHANGELOG.md`. The group is `breaking`, `added`, `changed`, `deprecated`,
       `removed`, `fixed`, `security` or `data`; the slug is lowercase letters,
       digits, `.`, `_` and `-` only (no `/`: branch `fix/espn-rankings` becomes
       `fix-espn-rankings`). The file holds one bullet per change,
       `- **<Area>:** <what changed for a user>. (#<PR>)`, with continuation
       lines indented two spaces. A change in two groups is two files. An
       `## Unreleased` section in `CHANGELOG.md` fails codegen and the tests, and
       so does a misnamed or malformed fragment. `changelog.d/README.md` has the
       format. A branch cut before the switch that edited `## Unreleased` moves
       that bullet into a fragment when it merges main.
     - **Otherwise**: add a `CHANGELOG.md` entry under the unreleased heading
       (the `sync-docs-changelog` pre-commit hook mirrors it into the docs site).
   - **New/changed public surface**? Check whether the relevant example notebook
     (`examples/notebooks/0X_<sport>_intro.ipynb`) or a hand-authored conceptual
     doc page mentions the old surface — update it. Generated reference pages are
     already handled by step 1; never hand-edit those.
   - Internal-only refactor with zero user-visible effect → note "changelog N/A"
     in the todo and move on. Don't invent an entry for noise.

## Phase 2 — Preflight

A quick, scoped sweep that mirrors what CI will check, but only over what you
changed — seconds, not a full `pytest`. Use this for fast inner-loop feedback
before a commit; Phase 3 still runs the full suite as the final gate.

**Just merged `main` into an open PR?** Skip this phase and Phase 3's full
suite. Phase 8's *Catch-up merges* rule scopes the re-test to what the merge
changed.

1. **Find changed Python files** (staged + unstaged + untracked):

   ```sh
   # all changed .py (handles renames "old -> new" and space-containing paths)
   git status --porcelain | sed 's/^...//; s/.* -> //' | grep -E '\.py$'
   ```

   **New module? Shadow check first.** If the change ADDS a new
   `sportsdataverse/**/<name>.py`, confirm the filename doesn't collide with an
   existing symbol in the target package (star-imported wrapper, generated
   function, loader). A module that shares a name with a released function
   rebinds the package attribute — existing callers get
   `TypeError: 'module' object is not callable`. This has shipped twice
   (`nba_possessions`, `nfl_standings`):

   ```sh
   grep -rn "\b<name>\b" sportsdataverse/<pkg>/__init__.py
   uv run python -c "import sportsdataverse.<pkg> as p; print(type(getattr(p, '<name>', None)))"
   ```

   If it collides, rename the module file (e.g. `<name>_calc.py`) — the public
   function inside can keep its name; only the filename collides.

2. **Ruff** — format + lint the changed files (the PostToolUse hook already
   formats on edit; this catches anything edited outside Claude):

   ```sh
   uv run ruff format <changed.py ...>
   uv run ruff check <changed.py ...>
   ```

3. **mypy ratchet** — only if a changed file is in the `[tool.mypy] files`
   ratchet in `pyproject.toml`. mypy with no args checks the curated list
   (`follow_imports = "skip"` → sub-second):

   ```sh
   uv run mypy
   ```

4. **Targeted tests** — map each changed module to its test dir and run only
   those, rather than the whole suite. For a changed
   `sportsdataverse/<sport>/<mod>.py`, run `tests/<sport>/`:

   ```sh
   uv run pytest tests/<sport>/ -q
   ```

   If the change is cross-cutting (e.g. `dl_utils.py`, `_common_espn*.py`,
   `config.py`) or the mapping is unclear, fall back to the full suite
   (`uv run pytest -q`) and say so. Live-API tests stay skipped unless
   `SDV_PY_LIVE_TESTS=1`.

   **Always also run the ID / name-matching contract** — a sub-second offline guard
   for the recurring int-vs-str / `id→Utf8` / case-sensitive-regex bug class:

   ```sh
   uv run pytest tests/test_id_conventions.py -q
   ```

5. **Repo guards, when the repo has them.** Some repos ship the same fast checks their pre-push hook
   and PR lint job run. Run each one that exists. When one is absent, skip it without an error and report it as `skipped`. In
   sportsdataverse-py, `tools/hooks/run_guards.py` runs the `guard`-marked top-level
   `tests/test_*.py` modules (about 30 s; extra arguments go to pytest), and
   `tools/run_mutants.py --dry-run` checks that every mutation-registry row's snippet and test path
   still resolve, and runs no mutant:

   ```sh
   if [ -f tools/hooks/run_guards.py ] && git ls-files --error-unmatch tools/hooks/run_guards.py >/dev/null 2>&1; then uv run --frozen python tools/hooks/run_guards.py; fi
   if [ -f tools/run_mutants.py ] && git ls-files --error-unmatch tools/run_mutants.py >/dev/null 2>&1; then uv run --frozen python tools/run_mutants.py --dry-run; fi
   ```

   Only a script that is on disk and tracked runs (`-f` and `git ls-files --error-unmatch`): an untracked copy is never executed, and a tracked one deleted from the tree is `skipped`, not a failure.
   Name the paths exactly: a glob such as `*run_mutants.py` also matches
   `tests/tools/test_run_mutants.py`, which has no `__main__`, exits 0 and always reads as a pass.

6. **Report** a one-line verdict per stage (ruff / mypy / tests / guards / mutants: pass|fail|skipped) and,
   on any failure, the specific file:line. This is a sanity sweep — surface
   problems, don't auto-fix beyond ruff's own `--fix`.

When preflight is green, proceed to Phase 3 for the full-suite gate and commit.

## Phase 3 — Commit

1. **Run the full test suite.** Not a subset — the whole thing must be green
   before declaring done, even though Phase 2 already ran a scoped pass.
   Once per PR, at its first green state: a later catch-up merge re-tests by
   Phase 8's *Catch-up merges* rule instead.

   ```sh
   uv run pytest
   ```

   Live-API tests are gated behind `SDV_PY_LIVE_TESTS=1` and skip by default;
   that's expected. A red suite is a stop-ship — fix before continuing.

2. **Commit — then VERIFY it landed.** Conventional Commits subject, scoped where
   useful. No AI co-author trailer. Split unrelated work into separate commits.
   After every `git commit`, confirm with `git log -1 --oneline` + `git status`
   that HEAD is your new commit and nothing is left half-staged. Two hooks
   silently abort commits while printing mostly-green output: the ruff-format
   hook (rewrites files) and **doctoc** (rewrites any staged README/markdown
   with a TOC). In both cases: re-`git add` the hook-modified files and
   re-commit — never `--no-verify`.

### Phase 3b — Review (mandatory, not optional)

Dispatch, by archetype:

- `sdv-python-reviewer` — always, for any changed `.py`. Pass the lens:
  `polars` for dataframe code, `http` for network code, `parser-contract`
  for an ESPN parser, `docstring` for new public callables.
- `sdv-r-reviewer` — for any changed `.R` / `man/` / `_pkgdown.yml`.
- `sdv-docs-reviewer` — when a returns table or schema changed.

Do not substitute `general-purpose`. If a reviewer reports a finding, fix or
explicitly decline it with a rationale before Phase 4.

## Phase 4 — Push

Push the feature branch and open the PR (or update it):

```sh
git push -u origin HEAD
gh pr create --fill        # or: gh pr view --web  to edit
```

The pre-push hook re-runs the codegen drift gate (~3-5 min), so a push
regularly outlives a 2-minute foreground tool timeout — run it
`run_in_background` and confirm the remote head afterwards. **A backgrounded
push's own stdout is not evidence — and neither is the mere existence of the
remote ref.** `git ls-remote` proves a ref exists, which a prior or concurrent
push also satisfies; compare its SHA against the commit you meant to push:

```sh
expected=$(git rev-parse HEAD)
remote=$(git ls-remote origin "refs/heads/<branch>" | awk 'NR==1{print $1}')
test "$remote" = "$expected" && echo "PUSHED $expected" || echo "NOT YOURS: $remote"
``` With many worktrees sharing one
`.git`, concurrent background pushes interleave stdout into each other's logs:
two 2026-09-01 push logs reported *another session's* branch name at exit 0
while the branch under push was still absent. Nothing was damaged, but the log
described someone else's fast-forward. Relatedly, a
`fatal: full write to remote helper failed: Broken pipe` can mean the push
**succeeded** server-side — check `ls-remote` before retrying, or you pay
another 5-10 min hook run and get a `reference already exists` error that
invites exactly the wrong conclusion.

**`gh pr create` / `gh pr edit --body-file` can fail on the projects-classic
GraphQL deprecation / rate limit** while REST is fine — and piping their output
through `grep` hides it, costing a silently-unapplied PR body (three times in
two days). Use REST and read the body back:

```sh
# create — build the JSON first; --rawfile keeps markdown intact
jq -n --rawfile b body.md '{title:"...",head:"...",base:"main",body:$b}' > pr.json
gh api -X POST repos/{owner}/{repo}/pulls --input pr.json --jq '{number,url:.html_url}'

# edit — same shape, then READ IT BACK; a silent no-op is the failure mode
jq -n --rawfile b body.md '{body:$b}' > patch.json
gh api -X PATCH repos/{owner}/{repo}/pulls/<N> --input patch.json >/dev/null
diff <(gh api repos/{owner}/{repo}/pulls/<N> --jq '.body') body.md && echo "body OK"
```

**"files were modified by this hook" push failures (2026-09-01, both shipped):**
the pre-push hooks run `uv run …`, so anything that makes `uv run` rewrite a
file fails the push even when the check itself passes. Two real causes:
(a) a release bumped `pyproject.toml`'s version WITHOUT committing the
re-locked `uv.lock` — every later `uv run` re-wrote the lock's own `version`
line until someone committed it; (b) a stray pull-merge polluted the branch so
the hook's regen produced drift. Diagnose by reading which hook says
"files were modified", `git diff` the file it touched, and commit the
legitimate change (a 1-line lock sync is a fix, not noise) — never bypass with
`--no-verify`. The tree must be CLEAN immediately after commit for the push to
survive the hooks.

## Phase 5 — Bot triage

CodeRabbit (login `coderabbitai` / `coderabbitai[bot]`) and Copilot
(`copilot-pull-request-reviewer[bot]`) post reviews a few minutes after a push /
CI run — **triage them in parallel with Phase 6, not after it**, so review
fixes and the remote CI run overlap instead of serializing. Fetch the
**unresolved** threads, address each, and resolve it. Run this after the PR is
open, before merge.

**Evaluate — do not auto-apply.** Both bots produce false positives, especially
against this repo's *documented* choices. A suggestion that contradicts CLAUDE.md
is a decline-with-citation, not a fix (see Guardrails).

### Step 0 — prove a review actually happened

**"Reviewed" is a claim, and every cheap signal for it lies.** On 2026-09-02 six
distinct green signals each read as reviewed while nothing had been reviewed:

| Green signal | What it actually meant |
|---|---|
| 0 unresolved review threads | CodeRabbit's **"Outside diff range comments"** live in the PR-level review *body* and create no thread — cfb-data #59 carried a MAJOR data-integrity finding there while `reviewThreads` returned 0 |
| A `pass` check from CodeRabbit | body read **"Review rate limited"** — zero reviews on the PR |
| A green Sourcery check | conclusion `skipping`: the **weekly 250,000-diff-character budget** was exhausted fleet-wide. Not red, not a pass |
| A review object exists | it **predates the head** — #59's newest review was 18:23Z against a 18:59Z head, so "0 unresolved" meant "not re-reviewed" |
| A review object exists, at head | an **empty shell** — a COMMENTED review with a zero-length body, posted next to the rate-limit notice |
| Every bot check green/neutral on a draft | CodeRabbit says **"Draft PR not reviewed"** in a collapsed comment, not in a check. Un-draft first, then expect a review |

**The one test that survives all six** — run it before triaging anything, and
again before merge:

```sh
gh pr view <N> --json headRefOid,isDraft \
  --jq '{head:.headRefOid, draft:.isDraft}'
gh api repos/{owner}/{repo}/pulls/<N>/reviews \
  --jq '.[] | select(.user.login|test("(?i)coderabbit|copilot|sourcery"))
       | {by:.user.login, state, at:.submitted_at, sha:.commit_id, body_len:(.body|length)}'
```

…and the unresolved-thread count, which those two calls do NOT return — run the
paginated `reviewThreads` query from step 2 below and count
`isResolved == false`. A PR can pass everything above with a live finding still
open.

A PR is **reviewed** only when, for at least one bot:
`review.commit_id == head.sha` **AND** `body_len > 0` **AND** unresolved
threads == 0. Anything short of all three is **unreviewed** — say so, don't let
a green board stand in for it.

**Every PR gets two self-review rounds, whatever the bots do (owner standard, 2026-12-03).**
The bots are extra reviewers. They never replace the two rounds (see "Two self-review rounds"
below), and the rounds never replace triaging a bot review that does land at head. A docs-only PR (notes,
handoffs, ledgers, READMEs with no new numbers or claims) needs the first round only (owner, 2026-12-23).

**When CodeRabbit/Sourcery won't review soon — the fallback order.** If neither has posted a
real review of the current head within **6 minutes of the push** (rate-limited, out of budget,
skipped for size, or just pending), stop waiting: the two rounds are sufficient automated
review, and the PR merges on green CI. **Copilot is the last resort.** `ci_wait.py` handles
the rate-limited case itself; when both bots are merely pending past 6 minutes, push the
rounds' fixes and wait on CI alone with `ci_wait.py <repo> --sha <head SHA>` (it doesn't read
the bots). Say in a PR comment which bot was unavailable and what stood in for it. A bot
finding is fixed, or declined with verified evidence; "keeps parity with sdv-py" is not
evidence (fix the source and port).

Then read the body of every qualifying review for the findings that never
became threads:

```sh
gh api repos/{owner}/{repo}/pulls/<N>/reviews --jq '.[].body' \
  | grep -nE 'Outside diff range|Nitpick comments|Additional comments|Duplicate comments'
```

The headline count undercounts: a 2026-09-02 review said *"Actionable comments
posted: 1"* and carried 2 — the hidden one was the Major.

**When no real review can be obtained** (both bots were down most of
2026-09-02): review the diff by hand, and **record that rationale as a PR
comment** naming what you checked. Do not merge on a green board alone; do not
block a small, tested fix indefinitely either.

1. **Resolve the PR + repo coordinates.**

   ```sh
   gh pr view --json number,url,headRefName
   gh repo view --json owner,name -q '.owner.login+"/"+.name'   # sportsdataverse/sportsdataverse-py
   ```

2. **List unresolved bot review threads** (verified query — returns thread id +
   the comment's `databaseId` for replies):

   ```sh
   gh api graphql -f query='
   query($owner:String!,$repo:String!,$pr:Int!){
     repository(owner:$owner,name:$repo){
       pullRequest(number:$pr){
         reviewThreads(first:100){ nodes{
           id isResolved isOutdated
           comments(first:10){ nodes{ databaseId author{login} body path line } }
         }}
       }
     }
   }' -F owner=sportsdataverse -F repo=sportsdataverse-py -F pr=<N> \
     --jq '.data.repository.pullRequest.reviewThreads.nodes
           | map(select(.isResolved==false and (.comments.nodes[0].author.login|test("(?i)coderabbit|copilot|sourcery"))))'
   ```

   For a PR with >100 threads, paginate: add `pageInfo{ hasNextPage endCursor }`
   to `reviewThreads` and loop with `after: <endCursor>` until `hasNextPage` is
   false (a hard-coded `first:100` silently drops the tail).

   Also read the PR-level summary review (CodeRabbit's walkthrough / Copilot's
   overview), which often holds suggestions not attached to a line:

   ```sh
   gh pr view <N> --json reviews \
     --jq '.reviews[] | select(.author.login|test("(?i)coderabbit|copilot|sourcery")) | {by:.author.login,state,body}'
   ```

3. **Enumerate the findings INSIDE each thread body before replying.** GitHub
   renders a multi-finding comment as one thread, so a single reply plus a
   resolve closes the *thread*, not every finding in it. hoopR-nba-stats-data
   #35's thread on `nba_stats_synergyplaytypes.R:68` held two Majors; the
   second stayed live in the code after the thread was resolved. **Resolving is
   a claim about the whole thread** — answer each finding explicitly.

   Two corollaries: a bot's stated *mechanism* can be wrong while its *finding*
   is right (reproduce the shape before editing — one 2026-09-02 finding named
   the wrong cause and the real one was live at five sites), and a bot's
   "verified by static analysis" block is evidence of a script it ran, not of
   its conclusion. Verify the finding against the **current head**, then grep
   for siblings that share the pattern — a refactor landing mid-review
   relocates and multiplies the defect.

4. **Triage each thread comment** into one of:
   - **Valid** → fix in code.
   - **Convention conflict / false positive** → do NOT change; reply citing the
     CLAUDE.md rule (see Guardrails).
   - **Question** → answer in a reply.
   - **Nit** → judgment call; apply if cheap and correct.

5. **Apply the valid fixes**, grouped by file, then re-run Phase 2 (ruff + mypy
   ratchet + targeted tests) so a fix doesn't introduce a regression.

6. **Commit + push.** Conventional-Commit subject, **no AI co-author trailer**
   (the `commit-msg` hook enforces both). Pushing flips the addressed threads to
   `isOutdated`.

   ```sh
   git commit -m "fix(<scope>): address review feedback on <area>"
   git push
   ```

7. **Reply to, then resolve, each thread.** Reply first; resolve only after the
   fix is pushed or the decline is justified.

   - Reply (github MCP `add_reply_to_pull_request_comment`, or REST):

     ```sh
     gh api -X POST repos/sportsdataverse/sportsdataverse-py/pulls/<N>/comments \
       -F in_reply_to=<databaseId> -f body='Fixed in <sha>.'      # or the decline rationale
     ```

   - Resolve the thread (GraphQL mutation, verified shape):

     ```sh
     gh api graphql -f query='mutation($id:ID!){ resolveReviewThread(input:{threadId:$id}){ thread{ isResolved } } }' -F id=<threadNodeId>
     ```

   - **Gotchas that cost a round trip (cfb-data #83, 2026-09-15):**
     - The per-comment REST path has NO PR number: read or edit one review
       comment at `repos/{owner}/{repo}/pulls/comments/{databaseId}`;
       `pulls/{N}/comments/{id}` 404s. Only the *create-reply* POST takes `{N}`.
     - `POST pulls/{N}/requested_reviewers` with `copilot-pull-request-reviewer[bot]`
       returns `[]` and requests nothing — use the github MCP
       `request_copilot_review` (it works; a review landed ~10 min later).
     - A reviewer's "join key dtype mismatch" is a probe, not a verdict: polars
       1.4x coerces integer keys of different widths (UInt32 vs Int64) to a
       supertype, so the raw join already scored every row. Verify with a
       3-line join before accepting it as a crash; keep the explicit cast as
       the repo's join-key discipline and say which of the two it is.
     - A numbered model shim must survive a **no-argument** run: the generic
       driver (`scripts/cfb_models.sh` and its twins) invokes every shim bare,
       so an argparse `required=True` subcommand exits 2 in production. Give it
       a harmless default (`status`: load + print the bundle, exit 0).
     - Reviewer-suggested provenance (write the training frame next to the
       artifacts) collides with `--promote`: a 1.3M-row parquet lands in the
       tracked bundle. Persist it content-addressed in the gitignored cache and
       record path + sha256 + rows in the meta instead.

   - **CodeRabbit shortcuts** (post as a top-level PR comment):
     `@coderabbitai resolve` resolves all of its own comments at once;
     `@coderabbitai review` triggers a re-review after you push fixes. Use these
     for CodeRabbit-wide actions; use the per-thread GraphQL mutation for Copilot
     or for selective resolution.

8. **Re-request review** if the changes were substantial: `@coderabbitai review`
   (comment) for CodeRabbit. Re-request Copilot (`request_copilot_review`, github MCP) only on a PR
   where it was the chosen reviewer. A PR that got the two self-review rounds never gets Copilot
   (owner rule, 2026-11-26).

9. **Report** a table: `thread | by | path:line | verdict (fixed/declined/answered) | resolved?`.
   Leave genuinely contentious threads unresolved and flag them for a human call.

### Two self-review rounds (every PR, docs-only: round 1 only; they stand in for an unavailable bot)

The rounds run on every PR (owner standard, 2026-12-03); a docs-only PR gets round 1 only. They matter most when a bot is out: CodeRabbit runs out
(about one review an hour, shared across the org) and so does Sourcery (250,000 diff characters a week). Owner rules,
2026-11-26 and 2026-12-03: once **one** of them has been rate-limited or out of budget for more than 6 minutes
(counted from the run start or the last push when only one is out) and **the other hasn't reviewed the head** (it is
limited too, still pending, or not installed), on a **package** PR (not a `-raw`/`-data` producer), `ci_wait.py`
stops with `self-review-first` and the **two rounds stand in for the bots**. Copilot is the last resort, not the next
step:

1. A fresh-context review of the whole diff (`sdv-review-pr`, or the repo's `sdv-*-reviewer`: `sdv-python-reviewer`,
   `sdv-r-reviewer`, `sdv-model-reviewer`). Fix Critical and Important findings test-first: the test fails before
   the fix.
2. An independent adversarial pass on the fix commits **and on any analysis, numbers or claims the PR makes**
   (inconsistencies, oddities, hidden assumptions), by a reviewer that gets the code, not round 1's conclusions.
   Fix what it finds the same way.

Push every fix, answer the bot threads, then wait for CI with `ci_wait.py --self-reviewed <head SHA>`. The flag names
one commit, so a later push needs its own rounds. This covers mirror PRs too. If Copilot was requested by
mistake, `gh pr edit <N> --remove-reviewer @copilot` withdraws it while it's still pending; a REST DELETE 422s on
the bot. `ci_wait.py`'s rate-limit detection reads the real notices, not the bots' green statuses.

**Copilot is the last resort, and it never counts as a self-review round.** A PR that no `sdv-*` lens fits still
gets its rounds, with the generic `sdv-review-pr` reviewer or a general code-reviewer agent as round 1. Copilot is
only for when no reviewer agent can run at all, and then the owner decides whether that PR merges. Request it only
when asked for explicitly with `ci_wait.py --copilot
auto` (or `ask`). It requests without asking if you are the owner (`saiemgilani`) or have Copilot PR review, and asks
the user otherwise. By hand:

```sh
gh api -X POST repos/<owner>/<repo>/pulls/<N>/requested_reviewers -f 'reviewers[]=copilot-pull-request-reviewer[bot]'
# The REST call can succeed without adding Copilot: check that its response lists a Copilot login. If it
# doesn't, use the one GraphQL call below, then confirm with a REST GET of pulls/<N> (requested_reviewers).
gh pr edit <N> -R <owner>/<repo> --add-reviewer @copilot
```

Copilot's threads then get the same treatment as any bot's. After you fix them and push, wait for CI with
`--copilot never`: a rerun with `--copilot auto` requests Copilot again on the new head and spends more credits.
Re-request it only if the fixes were substantial (Phase 5, step 8). Passing `--self-reviewed` rules Copilot out
under any `--copilot` mode.

**Check Copilot's credits first** (owner rule, 2026-10-11). A Copilot review spends the requester's premium
credits, and with too few left Copilot answers with a review whose body is a quota refusal ("unable to review
this pull request because the user who requested the review has reached their quota limit") -- 171 of 7,000
was refused on sportsdataverse-py #764. Read the balance before requesting:

```sh
gh api copilot_internal/user --jq '{reset: .quota_reset_date} + (.quota_snapshots.premium_interactions | {remaining, entitlement})'
```

Below `SDV_COPILOT_MIN_CREDITS` (default 500), or once Copilot has already posted the refusal on the PR, no bot
can review it: **run a self-review and push its fixes** instead. Dispatch a fresh-context reviewer (the repo's
`sdv-*-reviewer`) over the whole diff, re-grade its findings by effect, fix Critical and Important ones test-first
(the test fails before the fix), ledger or list the minors, and say on the PR that the review was a self-review.
`ci_wait.py` does the check and returns the `self-review` verdict; it also no longer reads the refusal as a review.

### Guardrails — decline suggestions that fight CLAUDE.md

When a bot suggestion contradicts a documented repo convention, **decline with a
one-line citation** instead of "fixing" into a regression. Common false positives
here:

- `pl.col(...) == True` / `== False` — intentional for polars boolean masks
  (E712 is suppressed in `pyproject.toml`); do not rewrite to `pl.col(...)` / `~`.
- Polars **1.x** idioms — don't accept reverts to 0.18 API
  (`group_by`/`with_row_index`/`pl.len()`/`how="full"`, etc.).
- Regex with the inline case toggle `(?i)...(?-i:...)` — polars/Rust has **no
  lookaround**; a "use a lookbehind" suggestion is wrong.
- ID-dtype discipline — don't accept an `id -> Utf8` "paper-over" cast.
- Packaging — no `setup.py` / `requirements*.txt` (PEP 621 + uv only).
- Don't resolve a thread you didn't actually address; don't add an AI
  co-author trailer to fix commits (hook-enforced anyway).

## Phase 6 — CI gate

Wait with `scripts/ci_wait.py` instead of `gh pr checks` loops. The script reads only the REST API: `gh pr
checks` and `gh pr view` spend the shared GraphQL quota, which ran out on 2026-10-09 while REST was untouched. It
prints every job line and encodes the owner's rules (2026-10-09; waits set 2026-12-23):

```sh
python <toolkit>/skills/sdv-ship/scripts/ci_wait.py <owner/repo> --pr <N>    # defaults: --cap 8m, no Copilot
# after the self-review rounds and their fixes are pushed: add --self-reviewed <head SHA> (it then waits for CI)
```

| Verdict (exit) | Do |
|---|---|
| `ready` (0) | Merge per the repo's merge rule. |
| `ready-capped` (0) | Nothing failed and every bot thread is answered, but some checks are still running 8 minutes after `ci_wait` first saw the current head. That is the owner's cap: merge without waiting longer. A push restarts the clock, and the cap only fires once the bot threads are answered. The still-pending jobs are listed. |
| `failed` (1) | Read the named job, fix it and loop back to Phase 1. Never merge past a failure. |
| `conflict` (2) | Merge the base branch first: a conflicting PR starts no `pull_request` workflows. |
| `main-red` (10) | The PR is otherwise `ready`/`ready-capped`, but the default branch's head commit is red. Only that head is read, and only for a PR whose base is the default branch (or under `--sha`); a stacked PR is not checked. **Counted suites:** an Actions suite counts only when its workflow run's event is `push`, `release` or `merge_group` (a release run builds and ships that commit, a merge-queue run tested exactly it; read from every page of `actions/runs?head_sha=`). Every other event is dropped: `schedule`, `workflow_dispatch`, `workflow_run`, `repository_dispatch`, and the runs that carry the default branch's head SHA while being about another PR or issue (`pull_request_target`, `issues`, `issue_comment`, `label`, `pull_request_review`, ...). That also drops CodeQL default setup (`dynamic`). Non-Actions suites stay. **Per check:** in each remaining suite, the newest run of each job (a re-run of the same workflow run replaces the earlier attempt, whatever its status); the same job in two suites is two checks, either of which can be red. **Red:** a run concluded `failure`, `timed_out` or `startup_failure`, or a commit status in `failure` or `error`. **Pending:** a run not yet completed, or one completed as `action_required` (waiting on an approval). `cancelled`, `skipped`, `neutral` and `stale` are neither. **Gating:** with R the required checks (branch protection `contexts` and `checks`, ruleset `required_status_checks`; a repo whose plan has no rulesets answers 403 "Upgrade to GitHub Pro", read as none, and any other failed rulesets read gets `error`), a check run counts when its name is in R or on the PR's head with a conclusion other than `skipped`; if that gives no name at all (a fully path-filtered PR), every remaining check run counts. A commit status counts only when it is in R: an unrequired deploy status (Vercel's production deploy) clears only with a new deploy, so it would block every PR. The red checks are listed as `MAIN RED: <branch>@<sha>: <check> (run <id>)`. Don't merge. **Exit 10 does not wait:** once the default branch is green (or you fixed it first), run `ci_wait.py` again. A flaky red run is cleared by `gh run rerun --failed <run id>` (same suite, so it replaces the red run); dispatching the workflow again adds a new suite and leaves the red one. If this PR is the fix, rerun with `--fixes-main`: the verdict is then `ready`/`ready-capped`, with the red checks still listed. A pending gating check is only a `MAIN PENDING:` note on `ready`. A token that can't read `actions/runs` (no `actions:read`), or a failed rulesets read, gets `error` (fails closed). Known limits (fail open): a `[skip ci]` or path-filtered head with no checks hides a red parent; a job renamed in the PR (a matrix bump) drops the old name; statuses and check runs share one name space; a ruleset's `integration_id` is ignored; a red CodeQL default-setup (`dynamic`) run is dropped, and so are a `pull_request` suite whose commit reached the default branch by a fast-forward push and `deployment_status`, `check_run` and `status` runs. Known limit (blocks): a `release` or tag-`push` publish run that failed for a reason other than the code (the version already exists on PyPI), when its job name gates (it is required, it is on the PR's head, or the PR is fully path-filtered), is not cleared by a rerun; it blocks until a new push to the default branch, or the PR passes `--fixes-main`. |
| `bots-unaddressed` (5) | Answer the listed bot threads (Phase 5), push, then run it again: with `--self-reviewed <new head SHA>` once the fix commits had their self-review, or with `--copilot never` just to wait for CI. Never rerun `--copilot auto` after fixing Copilot's own threads. |
| `self-review-first` (9) | A review bot is rate-limited, the other hasn't reviewed the head, and `--self-reviewed` doesn't name the current head. Run the self-review rounds above (two; one for a docs-only PR), push their fixes, and rerun with `--self-reviewed <that head SHA>`; Copilot is not requested, and the script waits for CI. |
| `self-review` (8) | Only with an explicit `--copilot auto`/`ask`: Copilot can't review (out of premium credits, or it already refused). Run the self-review above and push its fixes, then wait for CI with `--copilot never`. |
| `ask-user` (4) | Only with an explicit `--copilot auto`/`ask`: the acting login may lack Copilot review. Ask the user whether to request a Copilot review. |
| `timeout` (3), `error` (6) | Report it. Don't merge on it. |
| `merged` (0), `closed` (7) | Stop. |

Two gotchas remain:
- A check run started before a re-push reflects the OLD head. The script re-reads the head on every poll and says
  when it moved.
- After a merge, the definitive signal is **main's post-merge run** (`gh run list --branch main`), not the PR
  branch's.

If the codegen gate fails, report the failure and stop — do not silently
retry or merge past a red gate.

## Phase 7 — Merge

1. **Merge once `ci_wait.py` says `ready` or `ready-capped` (Phase 6; never on `main-red`, unless the PR fixes the base and ran with `--fixes-main`), the bot threads (Phase 5) are
   answered, the self-review rounds ran on this head (two; one for a docs-only PR), and any follow-ups the brief assigned to this PR are
   done.** Re-check unresolved threads right before the merge call. Ask the owner first for a release or
   republish, a history rewrite, a Game on Paper PR that puts a new feature live for users, or someone else's PR. GOP
   changes behind a preview flag or in the admin panel merge like any other PR, on `ready` or `ready-capped`
   (owner, 2026-12-03); `--admin` only when branch protection is the sole blocker, never over a red check. Owner rule, 2026-12-23: CI gets about 8 minutes, counted from when `ci_wait` first sees the current
   head (a push restarts it). The cap covers every job, the remote codegen gate included, and it fires only once the
   bot threads are answered. What makes merging safe without it is that Phase 1 already ran
   `generate.py --check` locally on this tree. If it didn't, run it before merging on `ready-capped`. A **failed**
   job, or a red codegen gate, still blocks: the cap never overrides a failure.

   ```sh
   gh pr merge --squash --match-head-commit <reviewed head SHA>   # or the project's preferred strategy
   # The SHA is the head that ci_wait reported ready on and that got its rounds; GitHub refuses the merge if
   # the head has moved since.
   ```

   If the human directs an early merge (`--admin`) past pending/red checks:
   only override a failure you have READ and verified as infra flake (Vercel
   preview deploy, runner DNS), never an unread one — admin merges silently
   accept red required checks (a red codegen gate rode onto main exactly this
   way) — and afterwards confirm main's post-merge run goes green.

2. **Confirm the merge landed, THEN clean up.** Verify before deleting anything:

   ```sh
   gh pr view --json state,mergedAt   # state must be MERGED
   ```

   Only once `state == MERGED`: delete the branch and `git switch main && git pull`.
   **Never delete the branch before this confirmation** — a premature cleanup
   stranded work in a past session.

3. **A merge can land between a review being requested and it arriving, and a
   squash can drop a conflict resolution.** Three of four PRs in one
   2026-09-02 batch were squash-merged mid-flight; one review with a real bug
   arrived four minutes after its merge. Two consequences:

   - **Re-check `.merged` and `.headRefOid` immediately before pushing any
     review fix.** Pushing to a branch GitHub deleted on merge silently
     *recreates* the ref and the fix goes nowhere. If you see `* [new branch]`
     for a branch you believed existed, the PR merged underneath you — branch
     off fresh `main` and open a successor PR. (A deleted base branch also
     auto-closes its stacked child, and a force-push to the child makes that
     close permanent — GitHub refuses `state=open` afterwards. Rebuild and
     cross-link; do not expect to reopen.)
   - **Re-run the suite against `origin/main` after the merge.** That is the
     only check that covers what actually shipped — a conflict resolution is a
     code change and a squash can silently drop it.

4. **Write a session note.** Capture what shipped while the context is fresh, so
   the next session (or a compaction recovery) doesn't re-derive it:
   - If the repo has an SDD ledger (`.superpowers/sdd/progress.md`), append one
     entry there: date, branch, PR # + URL, the commit range, gates passed
     (tests/mypy/drift), and any deferred follow-ups.
   - Otherwise write `dev/session-notes/YYYY-MM-DD-<slug>.md` (`dev/` is
     gitignored — working notes, not repo docs).
   - If the ship changed durable cross-session state (a program milestone, a new
     convention, a gotcha worth remembering), also update the memory topic file
     for that program.

## Phase 8 — Stack retarget

Stacked PRs (each branch based on the previous) let phased work ship
reviewably, but every landed parent invalidates its children: SDV repos
squash-merge, so a child branch still carries the parent's now-duplicate
commits and must be rebased, and the codegen drift gate must re-pass at the
child's NEW head. This phase encodes the sequence that avoids the three
failure modes that have actually happened: stale-base drift failures,
hand-merged docs conflicts, and premature branch deletion stranding work.

**Depth cap: ~4.** Beyond that, one bottom-of-stack change costs N rebases +
N drift re-checks. If the stack is deeper, land the bottom before opening
the next PR.

### 1. Map the stack

```sh
gh pr list --state open --json number,title,headRefName,baseRefName \
  --template '{{range .}}{{.number}}\t{{.baseRefName}} <- {{.headRefName}}\t{{.title}}\n{{end}}'
```

Draw the parent graph (base ← head). The **bottom** PR is the one whose base
is `main`. Everything else merges only after its parent.

### 2. Land the bottom PR

Run Phase 6 (ci-gate) then Phase 7 (merge) for the bottom PR. **Do NOT delete
the head branch until `gh pr view <n> --json state` says `MERGED`** —
premature cleanup has stranded work before.

### 3. Retarget + rebase the next child

GitHub auto-retargets children to `main` when the merged head branch is
deleted, but the child branch still CONTAINS the parent's pre-squash
commits. Rebase them away — never merge them forward:

```sh
git fetch origin
git checkout <child-branch>
git rebase --onto origin/main <old-parent-branch> <child-branch>
git push --force-with-lease origin <child-branch>
```

`--force-with-lease` only; never plain `--force`. If the PR didn't
auto-retarget, `gh pr edit <n> --base main` first.

**Conflict rule for generated files:** never hand-merge codegen output or
generated docs. Take either side, finish the rebase, then regenerate —
the regeneration in step 4 makes the tree correct regardless.

### 4. Re-verify at the new head

The drift gate passing at the old head means nothing at the new one:

```sh
uv run python tools/codegen/generate.py && uv run python tools/codegen/generate.py --check
```

Then re-test by the *Catch-up merges* rule below: only what the rebase
changed, not the full suite.

Commit any regen delta as its own `chore(docs): regenerate reference docs`
commit. Check `git status` for a silent `uv.lock` re-lock before committing.

### 5. Repeat

The child is now the bottom. Loop steps 2–4 until the stack is flat.

### Catch-up merges — re-test only what the merge changed

After merging `main` into an open PR (or rebasing a child onto it), re-test
only what the merge changed in that PR's diff. Main's own changes already
passed CI on main. The rule exists because "We can't be doing a full test
suite every time we have to deal with merge conflicts that take 25min." A
props PR lost hours repeating 25-minute local runs after each catch-up merge.

The scope is the files both sides touched. That is a superset of the textual
conflicts, and it should be: a clean auto-merge in a shared file can break
too. After the merge commit:

```sh
comm -12 <(git diff --name-only --no-renames HEAD^2...HEAD^1 | sort) \
         <(git diff --name-only --no-renames HEAD^1...HEAD^2 | sort)
```

`--no-renames` keeps a file one side renamed and the other edited in the
overlap under its old name; test its new name. Pass ruff and pytest only paths
that still exist (`[ -e "$f" ]`), since a deleted file stays in the overlap.

A rebase leaves no merge commit. Save the old tip first
(`pre=$(git rev-parse HEAD)`), then use `$pre` for `HEAD^1` and `origin/main`
for `HEAD^2`. For a stacked child, list its own files with
`git diff --name-only <old-parent-branch>..$pre` instead, so the parent's
files stay out of the scope.

Rows stack, and every catch-up runs `generate.py` + `--check`. An empty
overlap means drift check, then push.

| The overlap is in | Re-test |
|---|---|
| Generated and bookkeeping files only: generated docs, `tools/codegen/manual_column_descriptions.yaml`, the `tests/mutants/registry.yaml` tail, `changelog.d/` fragments, ledger rows | `ruff` on the changed `.py`, push. No pytest, no mutant runs, no quality scoreboard |
| Source or test files | `ruff` + the mypy ratchet on them, then only the tests that cover them: the overlapped test files plus `git grep -l -w '<module stem>' -- tests/`. Run `uv run pytest <those files> -q`; if the list is empty, skip pytest (no paths means the full suite) |
| A resolved hunk inside a mutant row's `snippet` | That row's group only: `uv run python tools/run_mutants.py --only <group>` |

- **Full suites run once per PR**, at its first green state (Phase 3). CI
  covers the rest.
- **Main churning?** Briefly freeze other merges and land this PR, instead of
  re-running suites after every new catch-up.
- **Push in the background.** The pre-push hook is slow. Confirm the push:
  `git ls-remote origin <branch>` must print `git rev-parse HEAD`.
- **Taking one side can bring back code another PR replaced.** After taking
  one side of a conflict in a file that another merged PR also fixed, re-check
  that the other PR's fix survived (`git log --oneline HEAD^1..HEAD^2 -- <file>`
  names the PRs that just arrived). Taking sdv-py #1316's side of `nba_player_props.py`
  silently brought back the All-Star filter that #1319 had replaced.

### Quick reference — the past incidents this prevents

| Incident | Guard |
|---|---|
| Drift gate red after retarget (regenerated at old head) | Step 4 always re-runs `generate.py --check` at the new head |
| Docs merge-conflict hand-resolved wrong | Step 3 conflict rule: take either side, regenerate |
| Branch deleted while PR still open → stranded work | Step 2: verify `state == MERGED` before any cleanup |
| Hours lost to a 25-minute full suite after each catch-up merge | Catch-up merges: re-test only the overlap |
| Taking one side resurrected a filter another PR had replaced | Catch-up merges: re-check the other PR's fix survived |

## Phase 9 — Release

End-to-end pre-tag sequence for a PyPI release. The actual PyPI publish is
automated by `.github/workflows/python-publish.yml` on the **GitHub Release
`published`** event — so this phase's job is everything *up to and including*
creating that release. Create one todo per numbered step; the ordering matters.

**Preconditions:** work on a branch, not `main` (`git switch -c release/0.0.x`).
The version + CHANGELOG + docs-snapshot land in one PR, then the tag is cut
after merge. Decide the new version by semver bump from the current
`pyproject.toml` `[project] version` (check it — releases have been rapid,
e.g. 0.0.66 → 0.0.69).

1. **Run Phases 1–6 first.** A release must be green: regenerate codegen
   docs (Phase 1), preflight + the full `uv run pytest` (Phases 2–3), push
   and bot-triage (Phases 4–5), and the codegen drift gate (Phase 6). Do not
   proceed on a red suite.

2. **Bump the version** in `pyproject.toml`:

   ```toml
   [project]
   version = "0.0.X"
   ```

   (There is no `setup.py` / `__version__` duplicate — `pyproject.toml` is the
   single source of truth.)

   **Then immediately `uv lock` and commit `uv.lock` WITH the bump.** The
   lockfile records the package's own version; 0.1.4 shipped without the
   re-lock, and for the next day every `uv run` rewrote `uv.lock`'s version
   line — which made every pre-push hook fail with "files were modified by
   this hook" (2026-09-01). The bump and its lock travel in one commit.

3. **Write the CHANGELOG entry.**

   **The repo has a `changelog.d/` directory** (sdv-py since #735): don't write
   the section by hand. Fold the fragments in:

   ```sh
   uv run python tools/release_changelog.py 0.0.X   # --date YYYY-MM-DD for a date other than today
   ```

   It writes `## 0.0.X Release: <Month D, YYYY>` above the newest release, with
   the groups in their fixed order and each group's bullets sorted, then
   deletes the fragments and stages both. It refuses to run when there are no
   fragments, when the version is already released, or when the result is a
   heading the docs renderer can't read (`v0.0.X`). Then write the
   `**Highlights**` paragraph under the new heading, run
   `npx --yes doctoc@2 --github CHANGELOG.md`, and regenerate with
   `uv run python tools/codegen/generate.py`. Check the list against the
   Conventional-Commit subjects since the last tag (below); a user-facing
   change with no fragment gets one now.

   **Otherwise:** add a new section at the **top** of
   `CHANGELOG.md` (immediately below the doctoc TOC comment block), matching the
   existing shape exactly:

   ```markdown
   ## 0.0.X Release: <Month DD, YYYY>

   ### <SPORT/AREA> — <short title>

   <prose summary of the change, mirroring prior entries>
   ```

   Derive the subsections from the Conventional-Commit subjects since the last
   tag:

   ```sh
   git describe --tags --abbrev=0          # last tag (note the v-prefix convention)
   git log <last-tag>..HEAD --pretty=format:'%s'
   ```

   Do **not** hand-edit the TOC — the `doctoc` pre-commit hook regenerates it,
   and the `sync-docs-changelog` local hook copies `CHANGELOG.md` →
   `docs/src/pages/CHANGELOG.md` automatically on commit.

4. **Freeze the docs snapshot.** Snapshot the live `docs/docs/` tree into a
   frozen per-release archive:

   ```sh
   (cd docs && yarn version:docs 0.0.X)    # subshell: stays at repo root after
   ```

   This writes `docs/versioned_docs/version-0.0.X/`. **Keep `lastVersion:
   'current'` in `docusaurus.config` — never bump it away from `current`**, so
   the live docs always track `main`. (Gotcha: a docs snapshot has triggered a
   **Vercel build heap-OOM** before; if the Vercel deploy fails after this,
   that's the suspect — drop/trim the snapshot rather than loosening anything.)

5. **Commit** everything in one release commit:

   ```sh
   git add pyproject.toml uv.lock CHANGELOG.md docs/   # plus changelog.d/ (the deleted fragments) where it exists
   git commit -m "chore(release): 0.0.X"
   ```

   (The `commit-msg` hook enforces the Conventional-Commit subject + no AI
   co-author trailer.)

6. **Push, open the PR, confirm the gates, merge** — i.e. finish via Phases
   4–7 (push → bot-triage → ci-gate → confirm `state == MERGED` → cleanup).

7. **Tag the GitHub Release** (this is what triggers PyPI). Match the existing
   tag convention from step 3:

   ```sh
   gh release create v0.0.X --title "0.0.X" \
     --notes "<paste the new CHANGELOG section>"
   ```

   The `publish` workflow builds the sdist+wheel with `uv build` and publishes
   via **PyPI Trusted Publishing (OIDC)** — no token needed.

8. **Verify the publish landed.**

   ```sh
   gh run watch                            # follow the `publish` workflow
   ```

   Confirm the new version appears on <https://pypi.org/project/sportsdataverse/>.
   `workflow_dispatch` is a build-only dry-run; only the Release event publishes.

9. **Downstream pins (if relevant).** If a consumer repo pins a minimum
   sportsdataverse version (e.g. the cfb-raw / nfl-data pipelines), bump the
   pin to `>=0.0.X` in a follow-up.

## Stop conditions (report, don't push through)

- Drift gate (`generate.py --check`) non-zero after regeneration (Phase 1) or
  still red in the codegen gate job (Phase 6).
- Any test failure in the full suite (Phase 3).
- PR `state` not `MERGED` at cleanup time (Phase 7).
- Vercel docs build OOM after a docs snapshot (Phase 9 step 4) — investigate
  the snapshot.
- `publish` workflow failure (Phase 9 step 8) — read the job; do not re-cut a
  tag over a partially-published version (the action's `skip-existing: true`
  protects against dup-file errors, but a wrong version is a wrong version).

In each case: stop, surface the exact output, and wait — do not delete branches,
force-push, or skip hooks (`--no-verify`) to get unstuck.
