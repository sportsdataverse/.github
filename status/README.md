# status/

Nightly machine + human snapshot of the whole ecosystem, written by
`.github/workflows/ecosystem-status.yml` (script: `.github/scripts/ecosystem_status.py`).
Public repositories only: the generator drops private repos explicitly.

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

- [Files](#files)
- [Badges](#badges)
- [producers.json](#producersjson)
- [Regenerating](#regenerating)

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Files

- `ecosystem.json` — per repo: open PRs (age/idle), open + stale-unassigned issues,
  latest completed default-branch run per workflow (with its `file`), releases with
  asset counts, newest-asset timestamp, `max_season` and `min_season`, last push, and the
  open validation-harness issues (`harness_issues[]`: `number`, `title`, `url`, `updated_at`,
  `errors` = `{dataset: gating finding count}` from the latest report). `totals` at the top.
- `ecosystem.md` — the same as tables, with a doctoc table of contents. Sections, in
  order: sportsdataverse-data release tags (freshness, producer, per-tag state and window,
  first / through season, current season), producers (with tag-problem counts), tag problems
  (stale, empty and behind-the-current-season tags, and harness findings), red workflows, open PRs, open issues, release-asset freshness for
  producer repos, package repos, unmapped release tags, warnings.
- `summary.json` — compact and page-ready (read by sportsdataverse.org/status):
  - `release_tags[]` — one entry per `sportsdataverse-data` tag, **stalest first**,
    tags with no assets last: `tag`, `producer` (repo full name, or `null` when
    unmapped), `assets`, `newest_asset_at`, `max_season` (raw, per tag), `min_season`,
    `age_days`, `state` (per tag, see below), `stale_after_days` (the tag's window, `null`
    when the tag is unwatched or a snapshot) and `current_season` (`true`/`false`; `null`
    when not checked).
  - `producers[]` — `repo`, `label`, `sport`, `packages[]`, `raw_repo`, `schedule`,
    `season`, `stale_after_days`, `in_season`, `updated_at` (newest play-level
    asset), `any_updated_at` (newest asset across all its tags), `age_days`,
    `through_season`, `through_tags`, `through_by_tag` (each of those tags' own season),
    `leagues[]` (one row per calendar when those tags follow more than one, as MLB and
    college baseball do: `label`, `tags`, `season`, `in_season`, `through_season`,
    `updated_at`, `age_days`, `data_state`; `[]` for every other producer, and the
    producer's own `data_state` is the worst of them),
    `data_state`, `state`
    (`fresh|idle|stale|failing|unknown`), `tags` (a count), `tag_names[]`,
    `badge_dir`, `carried_forward`, `workflows[]`, and the tag-level problems, which sit
    beside `state` and never change it: `stale_tags[]`, `empty_tags[]`, `season_gap_tags[]`
    (tag names) and `harness_errors` (a count).
  - `packages[]` — `repo`, `latest_release_tag`, `published_at`, `badge_dir`,
    `workflows[]`.
  - Every workflow entry: `name`, `file`, `conclusion`, `created_at` (run start,
    shown on badges), `completed_at` (what `failing` compares), `event`, `url`,
    `state` (`active`, `disabled_manually`, …) and `badge` (its file under `badges/`).
  - `red_workflows[]` (same fields plus `repo`; disabled workflows excluded),
    `unmapped_tags[]`, `warnings[]` (config and collection problems as strings),
    `generated_at`, `totals` (adds `stale_tags`, `empty_tags`, `season_gap_tags`,
    `harness_errors` counts, and `harness_unreadable`: open harness issues, or
    carried-forward repos, whose counts are unknown, so `harness_errors` is a floor
    whenever it is above zero).
  - `harness_errors[]` — one row per dataset of each open `validation:drift` issue:
    `repo`, `issue`, `url`, `updated_at`, `dataset`, `errors`, `producer` (by the tag
    rules), `carried_forward` (the counts are the last good snapshot's). Only the
    newest open issue of a repo counts (the harness reports on that one; a warning names
    any others). An issue whose report can't be read is listed with `dataset` and
    `errors` `null`, a warning and a `harness_unreadable` count, never as zero.
  - `coverage` — the nightly coverage check (public-only v1): `status_line` (the one line
    printed at the top of `ecosystem.md`), `problems[]` (`stale:<tag>`, `empty:<tag>`,
    `season_gap:<tag>`, `cron_drift:<repo>`, `harness:<repo>:<dataset>`, and from sdv-orch's
    report `rollover_gap:<pipeline>`, `inactive:<pipeline>`, `orch_cron_drift:<pipeline>`), `new[]` /
    `cleared[]` against the previous run's `problems` (`baseline: true` when there is none;
    a problem whose source can't be read tonight stays listed and is named in
    `held_unknown[]`, so a failed read never shows as cleared; a season gap is held while its
    calendar's play-by-play shows no season to compare with),
    `cron_drift[]`, `no_public_cron[]`, `off_github[]` (every producer with an `off_github`
    reason), `cron_unknown[]` (producer repos) and
    `blind_spots[]`: without a fresh sdv-orch report, droplet (sdv-orch) crons and
    repository_dispatch chains are not read and sdv-orch's season rollover and
    `schedule_active` are not checked, so a quiet line is not proof that those producers
    are covered; with one, what is still unread is named (repository_dispatch chains,
    off-GitHub producers no sdv-orch pipeline publishes, pipelines without a season check).
    `orch`: `fresh`, `generated_at` and `unknown[]` of sdv-orch's report
    (`https://data.sportsdataverse.org/status/orch-coverage.json`, used when under 36 h old;
    otherwise last night's sdv-orch keys are held, as are an unknown pipeline's).
    Each producer also gets `cron_window`:
    `state` (`ok|drift|no_public_cron|off_github|unknown`), `workflows[]`, `off_github`,
    `window` (the window scored: `public_window` or the season), and
    when it has crons `max_gap_days`, `gap_from`, `gap_to`, `run_days`, and with a fresh
    sdv-orch report `orch` (`state`: the worst of its pipelines' states, `pipelines[]`;
    a pipeline's `window` is the season the page re-scored it on from `orch_windows`, null
    when it was not re-scored), beside `state`, which stays the public-cron check; totals add
    `cron_drift`, `no_public_cron`, `off_github`.
  - The schema only grows: fields are added, never renamed or removed (sdv-db's
    hourly staleness alert and sportsdataverse.org/status parse it).
- `producers.json` — **hand-curated config, not generated** (see below).
- `badges/<repo-name>/<key>.json` — shields.io endpoint badges (see below). The
  whole `badges/` tree is rebuilt every run, so a deleted workflow loses its badge.

## Badges

Every file follows the shields endpoint schema: `schemaVersion: 1`, `label`,
`message`, `color`, `namedLogo: "github"`.

| key | label | message |
|---|---|---|
| `updated.json` | `data updated` | `YYYY-MM-DD` — newest release asset among the producer's play-level tags (`through_tags`), else all its counted tags |
| `through.json` | `through` | `YYYY season` — newest season year in the asset names of those same tags (a span `2025-26` reads as 2026); `MLB 2026, college 2027` while a producer's leagues differ |
| `status.json` | `pipeline` | `fresh`, `idle (off-season)`, `stale Nd` (`MLB stale Nd` when the producer has more than one league), `failing`, `unknown` |
| `wf-<workflow-file-stem>.json` | the workflow's name | `passing · YYYY-MM-DD`, `failing · …`, `cancelled · …`, `disabled · …`, `no runs` |
| `ecosystem/cran-downloads.json` | `CRAN downloads` | all-time CRAN downloads (RStudio mirror, via cranlogs) summed over `package_repos` with valid R package names, e.g. `252k`; `namedLogo: "r"`; a failed cranlogs read carries the previous number forward |

`updated`, `through` and `status` exist for every producer in `producers.json`;
`wf-*` exists for every non-dynamic workflow of every public repo in the snapshot
(e.g. `badges/hoopR/wf-R-CMD-check.json`), including workflows with no completed
default-branch run (`no runs`). A disabled workflow reads `disabled`, never
`passing`. Runs of fork or pull-request events are ignored. Colors: passing/fresh
`brightgreen`, idle `blue`, stale `orange`, failing `red`, cancelled `yellow`,
unknown / no runs / disabled `lightgrey`.

The directory is the bare repo name; if two repos share it, the one outside the
org uses `<owner>__<name>`. If two workflows of one repo share a file stem, the
second badge uses the full file name (`wf-pkgdown.yml.json`). `summary.json`
gives each workflow's exact `badge` path, so pages need not guess.

Embed a badge with the URL-encoded raw file:

```text
https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fsportsdataverse%2F.github%2Fmain%2Fstatus%2Fbadges%2F<repo-name>%2F<key>.json
```

For example, markdown for the WBB pipeline badge:

```markdown
[![pipeline](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fsportsdataverse%2F.github%2Fmain%2Fstatus%2Fbadges%2Fwehoop-wbb-data%2Fstatus.json)](https://sportsdataverse.org/status)
```

Append `&label=<text>` to override the label (shields query parameter).

## producers.json

- `rules` — ordered tag-prefix rules; the **first** match wins, and the generator
  refuses a rule that an earlier, shorter prefix would shadow (so `nba_stats_` must
  precede `nba_`). `repo: null` marks a tag family deliberately left unattributed;
  those tags, and tags no rule matches, are reported in `unmapped_tags` — never
  guessed. `freshness: false` keeps a tag out of its producer's `updated`,
  `through` and staleness (the cross-league ESPN injury and depth-chart snapshots
  published daily by cfbfastR-cfb-data would otherwise mask a stalled pipeline).
- `producers` — `repo`, `label`, `sport`, `packages` (loader packages that read its
  tags, bare repo names from `package_repos`), `raw_repo`, `schedule` (free text),
  `season` (`start`/`end` as inclusive `MM-DD`, starting at the first games; may
  wrap the year), `stale_after_days` (sized to the league's normal in-season gaps:
  all-star breaks, bye weeks), `update_workflows` (workflow file names; a disabled
  one is kept only while it is still the documented update path), and optional
  `through_tags` — the play-level tags that decide `through_season`, `updated_at`,
  staleness and the `failing` comparison, so a pre-season schedule file cannot
  claim the next season and an unrelated daily output cannot hide stalled
  play-by-play. Optional `tag_windows` — `[{prefix, stale_after_days, current_season?,
  season?, label?, note}]`, first matching prefix wins (an empty prefix covers every tag; a prefix must
  route to this producer and may not be shadowed by an earlier one): a tag's own
  staleness window, `null` for annual or on-retrain outputs (unwatched, and by default
  not checked for the current season either), and `current_season: false` for a tag
  that is not expected to carry the producer's current season, and `season` (`start`/`end`
  MM-DD) for tags on their own calendar inside the producer (baseballr-data's
  `mlb_` and `ncaa_baseball_` tags); `label` names that league on the badges and the page. Tags without an entry use the producer's `stale_after_days`.
  Optional `off_github` — a short reason (droplet cron, sdv-orch, dispatch from the raw
  repo, manual) when publishing is driven partly or fully from outside the producer's
  public crons: the cron check then reads `off_github` (vouching for nothing; the public
  gap is still reported), unless `public_window` (`start`/`end` MM-DD) holds the public
  crons to the part of the season they own, which is then checked like any producer
  (baseballr-data: MLB on public crons, college baseball on sdv-orch).
  Optional `orch_windows` — `{<sdv-orch pipeline>: {season: {start, end} MM-DD,
  stale_after_days, note}}` for a pipeline whose calendar is not the producer's: sdv-orch
  scores every pipeline of a producer on the producer's season, so the page re-scores that
  pipeline's row on its own window with the same crons, gap and state order (states the
  window does not decide, such as `unknown` or `on_github`, are kept). baseballr-data's
  `ncaa_baseball` runs on the college calendar (02-13..06-30), not the producer's
  02-13..11-02, which runs to the World Series.
- `package_repos` — package repositories listed in `summary.json` `packages[]`.
  Their workflows, and those of every producer and `raw_repo`, are backfilled: an
  active workflow with no completed default-branch run among the latest 100 gets
  its own latest run, so its `wf-*` badge never says `no runs` wrongly.

State: `failing` if an active update workflow's latest run failed (failure, timed
out or startup failure; never cancelled or disabled) **and** that run COMPLETED
after the producer's newest play-level asset — if data landed after the failure the
pipeline is delivering, though the workflow's own `wf-*` badge and `red_workflows`
still show it; else `stale` if in season and the newest play-level asset is older
than `stale_after_days` (the clock starts at the later of that asset and the season
start, so opening day is not an alarm); else `idle` if out of season (never red);
else `fresh`; `unknown` without data. Every mapping was verified against the
producer's own code; add a rule only with that evidence.

Tag state (`release_tags[].state`): `empty` (no assets); `snapshot` (a one-off
`_pre_order_` / `_backup_` copy); `unwatched` (no producer, no asset date, a `null`
window, or a `freshness: false` tag without its own `tag_windows` entry, since those
are other leagues' snapshots on this producer's calendar); otherwise the producer
state rule above, on the producer's `season` with the tag's window: `idle` off-season,
`stale` once the later of the tag's newest asset and the season start is older than
its window (so a tag that has not published since the season opened turns stale when
its window has passed), else `fresh`. `current_season` is `false` when the tag's newest
season is behind the season its own calendar's play-level tags have reached: a tag whose
`tag_windows` entry has its own `season` is compared with the `through_tags` under that
entry, every other tag with the rest, so college baseball opening in February never makes
an MLB tag look behind. It is checked only when that calendar has a play-level season, the
tag is counted (not `freshness: false`), is not empty or a
snapshot, has a season in its asset names and its window does not set
`current_season: false`; otherwise it is `null`. A harness issue whose comments can't
be read is listed with `errors: null`, never as zero, and never fails its repo.

API failures never become output: only a genuine 404/410 (or a 403 that is not a
rate limit) reads as "absent"; a rate limit, a 5xx or a failed later page raises.
A repo that fails is carried forward from the previous committed snapshot
(`carried_forward: true` plus the reason, and a warning) so its badges survive; the
run exits non-zero and writes nothing when `sportsdataverse-data` fails or more than
10% of repos fail. A stale run listing cannot move a workflow's latest run backwards:
the previous run is kept if it still exists.

## Regenerating

The cloud sandbox of the chief-of-staff routines cannot reach api.github.com, which
is why they read these files. To regenerate locally (uses your `gh` login; the
private-repo filter keeps the output public):

```sh
python .github/scripts/ecosystem_status.py        # prints its gh api call count
npm_config_ignore_scripts=true npx --yes doctoc@2.5.0 status/ecosystem.md status/README.md --github
python -m unittest discover -s .github/scripts/tests
```
