# Loop components

A **loop** is a skill for work that repeats until a checkable condition holds: rebuild
until the diff is clean, push until CI is green, merge a queue of PRs until it is empty,
backfill until every season is in. It lives at `skills/<name>/SKILL.md` like any skill and
is invoked the same way (`/<name>`). Two things set it apart, and `tools/check_catalog.py`
checks both:

- its `catalog.json` row has `"kind": "loop"` and a `contract` object;
- its `SKILL.md` has a `## Completion contract` section that states the same contract
  (the check confirms all six labels are there and the budget numbers agree; keeping
  the prose of the other five in step with the row is the author's job).

The contract matters because loops fail in two ways: they stop early ("looks done") or they
never stop (retrying past a decision that belongs to a human). The contract names the
stop for each case before the first pass runs.

## When to make a loop, and when not to

| The work is | Make it |
|---|---|
| a pass that repeats until a test passes, and the pass count is not known up front | a loop |
| a fixed sequence of phases that runs once | a skill (`"kind": "skill"`) |
| the same job at a fixed time (nightly snapshot, daily scrape) | a scheduled job (cron/Actions), not a toolkit component |
| one review over a diff | an agent lens |

## The contract: six fields

| Field | Catalog type | What it says |
|---|---|---|
| `done_when` | string | The done condition, written as a check anyone can rerun and get yes or no: an exit code, a count that must be 0, two hashes that must match. "Looks clean" is not a done condition. |
| `evidence` | list of strings | What must exist, and be cited in the hand-back, before the loop may say done: file paths, run ids, shas. Done without its evidence is not done. |
| `budget` | `{"max_iterations": int, "time_budget": "90m" \| "6h" \| "2d"}` | The ceiling, with at least one of the two keys. Reaching it stops the loop and triggers the hand-back. It is never a reason to lower the done condition. |
| `halt_when` | list of strings | Conditions that stop the loop before it is done and hand the decision to a human: a change nobody approved, the same failure twice in a row, a lock held by someone else's job. After a halt the loop does not retry; it waits for the decision. |
| `hand_back` | string | What an early stop (halt or budget) returns: the pass number, the evidence so far, what is blocking, the exact next step, and the question if there is one. |
| `state` | string | Where progress persists so a restart resumes instead of redoing: a ledger in the maintainers' notes repo, `<notes-repo>/ledgers/<slug>/progress.md`, with one line per pass and a DO-NOT-REDO list. |

## The pass

Every pass has the same six steps, whatever the loop does:

1. **Resume.** Read the `state` ledger. Skip units it marks finished; never redo a
   DO-NOT-REDO item. Append `pass N started · <time>` before any work, so a pass that
   crashes still counts against the budget.
2. **Work.** Do one unit (one rebuild, one push, one merge).
3. **Measure.** Evaluate `done_when` on fresh evidence from this pass, not on a remembered
   result from an earlier one.
4. **Record.** Append `pass N · <time> · <result> · <evidence path>` to the ledger before
   anything else happens, so a crash after this step loses nothing.
5. **Decide.** Done: write the evidence list and stop. A `halt_when` condition fired: hand
   back and wait. Budget spent: hand back. Otherwise go to the next pass.
6. **Never widen the gate to finish.** If the loop can only finish by changing
   `done_when` or by accepting a change outside what was approved, that is a halt.

## Writing one

Catalog row (append it; don't reformat the file):

```json
{
  "name": "sdv-<name>",
  "kind": "loop",
  "purpose": "<one line>",
  "archetypes": ["data"],
  "contract": {
    "done_when": "<a check with a yes/no answer>",
    "evidence": ["<artifact>", "<artifact>"],
    "budget": {"max_iterations": 4, "time_budget": "24h"},
    "halt_when": ["<condition>", "<condition>"],
    "hand_back": "<what an early stop returns>",
    "state": "<notes-repo>/ledgers/<slug>/progress.md"
  }
}
```

`SKILL.md` section, with each field label in bold (the check looks for `**<field>**`). The
budget bullet, which may wrap, must say `<N> passes` (or `1 pass`) for `max_iterations`
and the exact `time_budget` string. A fenced example like the one below does not count as
the section:

```markdown
## Completion contract

- **done_when**: <the same condition>
- **evidence**: <the same artifacts>
- **budget**: 4 passes or 24h, whichever comes first
- **halt_when**: <the same conditions>
- **hand_back**: <the same hand-back>
- **state**: `<notes-repo>/ledgers/<slug>/progress.md`
```

Then `uv run --with pyyaml python tools/check_catalog.py .` and `python tools/release.py render`.

## What the check enforces

- `kind` may be `loop`; a loop row needs `skills/<name>/SKILL.md`, like a skill.
- A loop row has a `contract` with all six fields. `evidence` and `halt_when` are non-empty
  lists of strings, `done_when` and `hand_back` are non-empty strings.
- `budget` has `max_iterations` (an int of at least 1) or `time_budget` (`<N>m`, `<N>h` or
  `<N>d`), or both. A malformed key, `null` included, is an error even when the other one
  is valid.
- `state` names a `<notes-repo>/ledgers/<slug>/` path (the maintainers' notes repo).
- The `SKILL.md` has a `## Completion contract` section (outside any ``` or ~~~ fence) that
  labels all six fields, and its budget bullet says `<N> passes` and the `time_budget`
  string from the row, so the budget cannot drift between the two. The other fields'
  prose is not compared.
- Only a loop row may carry a `contract`.

The README lists loops in their own table with the done condition and the budget, and the
SessionStart router lists them with the skills.
