---
name: sdv-diff-and-hold
description: >-
  Use before republishing rebuilt release assets in a -raw or -data repo (after an
  /sdv-reprocess rebuild, a lock bump, or a parser fix) to gate the publish. A loop that
  repeats rebuild, diff against what is published, classify every moved column into a
  change class the owner approved, and HOLD on anything outside those classes, until
  every season of every tag in scope diffs clean, then publishes tag by tag and verifies
  the upload. Invoke for "diff it against what's published", "hold if anything else
  moved", "publish tag by tag on a clean diff", "gate the republish", or "only the
  approved classes may change".
---

# Diff and hold: gate a republish until the diff is clean

A rebuild changes more than the fix it was run for: an earlier lock bump that never
reached the assets, a sibling fix that rode along, a cross-OS float difference. This loop
publishes only what the owner approved. Each pass rebuilds, diffs every season against
what is published, and sorts every difference into an approved class or into OUTSIDE.
OUTSIDE greater than 0 stops the loop until the owner decides. The rebuild itself
belongs to `/sdv-reprocess` (or the repo's own builder); this loop runs around it.

The loop shape and the contract fields are in
`skills/sdv-learn/references/loop-components.md`.

## Completion contract

- **done_when**: the gate prints `OUTSIDE findings: 0` for every season of every tag in
  scope, AND after the publish every uploaded asset's sha256 equals the local build and the
  loader's row count equals the local row count.
- **evidence**: the gate table for the final pass (tag, season, class, rows moved, OUTSIDE
  count) saved under the ledger; the publish log ending `EXIT=0`; the verify table (asset,
  sha256 local and remote, loader rows and local rows).
- **budget**: 4 passes or 24h, whichever comes first. A pass is one rebuild plus its gate
  run; rerunning the gate on the same build after the owner approves a class is part of
  that pass, not a new one.
- **halt_when**: any OUTSIDE finding (a column outside every approved class, a row-count
  change, an added or dropped column, a key mismatch, a class's columns moving on rows
  outside its scope); the same OUTSIDE finding a second time with no decision recorded;
  a new upstream fix landing mid-pass (the stamp would move); a lock or build held by
  another job; widening an approved class, or adding one, which only the owner does.
- **hand_back**: the pass number, the gate table, each OUTSIDE finding with counts and two
  or three real example rows, the options (A publish the full rebuild, B fix or narrow it
  and rebuild, C hold), the stamp built, and the exact command that resumes the loop.
- **state**: `ClaudeCowork/ledgers/<slug>/progress.md`, one line per pass (pass, time,
  stamp, OUTSIDE count, gate table path) plus the approved classes with the decision that
  approved each, and a DO-NOT-REDO list of tags already published.

## Before the first pass

1. **Scope.** Name the tags and seasons. Read the tag list from the repo's registry and the
   live releases, not from memory.
2. **Base.** For every season the base is the published asset. For the current season, use
   the live release asset, never the tracked file: the daily cron keeps appending rows to
   the release, so a diff against the tracked file shows rows the rebuild did not add.
3. **Approved classes.** Write them in the ledger, each with the PR that causes it and the
   owner's decision: a set of columns, plus a row scope when the change only applies to
   some rows (for example a lateral-credit fix may move player columns on lateral plays
   only). A class's columns moving on rows outside its scope is OUTSIDE.
4. **A gate script** that exits 1 on any OUTSIDE finding and prints a per-season,
   per-class table. Rows identical (same count, same keys) comes first; then added and
   dropped columns; then per-column moved-row counts, each assigned to a class.

## Each pass

1. **Resume.** Read the ledger. Skip tags already published (DO-NOT-REDO). Note the
   stamp the last pass built.
2. **Rebuild** at one stamp for the whole scope. Two build streams over different seasons
   are fine, but they must not both write the same manifest: regenerate the manifests from
   the parquet metadata before the publish.
3. **Gate** every season against the base. Diff every season in scope, not a sample: a
   fix's PR table may cover fewer seasons than the corpus, and old feeds word things
   differently (a regex tuned on 2006-25 text can drop a value on 2002-04 rows).
4. **Record** the pass line and the gate table path in the ledger before deciding anything.
5. **Decide.**
   - OUTSIDE 0: publish (below), then verify. Done when the verify table matches.
   - OUTSIDE greater than 0: HOLD. Send the hand-back. Don't publish any part of that tag.
     When the owner approves the class, record it in the ledger and rerun the gate on the
     same build (no rebuild needed). When a fix is needed, land it, bump the lock, and the
     next pass rebuilds.
   - A difference that is real but only noise (float32 differences of about 1e-6 between a
     Linux build and a Windows build of the same model) is still OUTSIDE until the owner
     approves it as a class with a stated tolerance.

## Publish, then verify

- Tag by tag, season by season, with one commit and push per season (the `/sdv-reprocess`
  rules: commit per season, a lock holder never lends its fd to git, a manual build never
  overlaps the daily one). Check that no daily cron run is in progress first.
- Merge each season into the tag's published manifest; never replace the manifest with the
  local one, or the seasons you did not rebuild vanish from it.
- Verify every uploaded asset: download, sha256 equals the local file, the package loader
  reads it and its row count equals the local row count. Save the table under the ledger.

## Guardrails

- Never publish on a held tag, even the seasons that diffed clean, unless the owner says
  to publish those seasons alone.
- Never edit the gate's classes to make a pass finish. A new class is the owner's
  decision, recorded in the ledger with its date.
- Stop a running build by PID, between seasons. Never edit a script while it runs.
