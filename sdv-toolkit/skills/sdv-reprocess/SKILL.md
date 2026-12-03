---
name: sdv-reprocess
description: Use when a -raw corpus has to be rebuilt because sportsdataverse-py changed what it produces — after an sdv-py fix to play types, EPA/WPA or end states lands, on a SCHEMA_REV bump, or for "rev-N reprocess", "rebuild the finals", "bump the lock and reprocess", "re-run the corpus after the sdv-py fix". Phases — (0) ask how to run it (detached or in the user's terminal, stop or keep going on a failed season, host-crash retries, publish gating) and launch through `scripts/season_runner.sh`, which resumes after a crash, stop or reboot by skipping finished seasons, retries host crashes and stops on NUL-filled files, (1) gather every sdv-py PR the run must carry BEFORE bumping, because the processing stamp embeds the sdv-py commit and a later bump re-stales the whole corpus, (2) lock + SCHEMA_REV bump PRs in the -raw and -data repos under the shared locks, venv sync, stamp check, (3) clear the runway — the daily scrape/build chain, the :40 git_pull sweep, other sessions' rebuild jobs on the same locks, (4) launch `scripts/reprocess_chain.sh --data` detached and hand over watch commands, (5) the failure modes and their fixes (a season timing out on /tmp/git_pull_sdv.lock, a daemonized `git gc` or `credential-cache--daemon` holding it, git 2.25 ignoring GIT_CONFIG_COUNT, stopping by PID, a new sdv-py fix mid-run), (6) close-out. Also the three rules every -raw/-data repo keeps, in any sport — commit + push per season, a lock holder runs git with the lock fd closed (`9>&-` / `flock -o`), and a manual -data build never overlaps the daily build (in cfbfastR-cfb-data it holds that repo's build lock). cfbfastR-cfb-raw / cfbfastR-cfb-data is the worked example.
---

# Reprocess a -raw corpus after an sdv-py change

A -raw repo's finals are stamped `<sdv-py version>+<sdv-py commit>.<SCHEMA_REV>`
(cfbfastR-cfb-raw: `PROCESSING_VERSION`, `python/cfb_raw_scrape/_cfb_raw_utils.py`). Moving
the lock re-stales every final; the reprocess rebuilds them season by season, then the -data
repo recompiles and republishes every dataset from them. A full CFB run is ~23 seasons at
~25-30 min each for the raw side, then hours per season for -data. Every step below cost a
restart on 2026-10-01 (rev 13); the incidents are in the ClaudeCowork ledger
`ledgers/2026-09-30-cfbd-return-docs/LEDGER.md`.

## Three rules for every -raw / -data repo

Not CFB rules: every sport's drivers keep them, and a new driver, backfill or chain must too.
Rule 3 is for -data repos; its lock file exists only in cfbfastR-cfb-data.

- **Commit and push per season.** A mass change (backfill, reprocess, re-parse, rename)
  commits AND pushes one season at a time, subject `<Sport> … (Start: Y End: Y)` (the
  dispatch parses that year; the format is load-bearing). Never `git add` a multi-season
  tree into one commit. The daily drivers already loop `for i in $(seq START END)` and call
  `sdv_commit_push` per season; copy that shape.
- **A lock holder never lends its fd to git.** `exec 9>L; flock 9`, `( flock 9; cmd ) 9>L` and
  `flock L cmd` all pass the lock fd to every child, and git daemonizes two children that
  outlive the job: `gc --auto` (after commit, fetch, merge) and `credential-cache--daemon`
  (~15 min after an https fetch/push; the droplet runs `credential.helper=cache`). Either keeps
  the lock held after the job exits, so `flock -n` sweeps skip and `flock -w` waiters time out.
  Run git-touching children with the fd closed, `cmd 9>&-` (or `flock -o L cmd`), while the
  shell keeps the lock. `gc.auto=0` alone misses the credential daemon. Applied 2026-10-01 to
  `bin/git_pull_cron.sh`, cfb-data `cron_daily_cfb.sh`, cfb-raw `reprocess_chain.sh` and the
  `run_autocommit.sh` loops (ncaa-{mbb,wbb}-hoops-raw, pff-{cfb,nfl}-raw).
- **A manual -data build never overlaps the daily build.** Two builds from different sdv-py
  commits race: the later push conflicts on binary parquet (git cannot merge it), `main` is
  left diverged, and every later cron fails its `pull --ff-only`. Incident 2026-11-26: a
  2004-2026 republish ran outside the lock during the daily cfb-data build, which had pulled
  5 min before a lock bump merged and built 2026 on the old sdv-py.
  - cfbfastR-cfb-data (the only -data repo with a build lock today): `cron_daily_cfb.sh`
    holds `/tmp/cfbfastR-cfb-data-build.lock` for its whole pull → build → push, and any
    other build that writes the repo's outputs (a republish, a model refit, a season rerun,
    a lock bump's `uv sync` of `.venv`) holds it too. Its entry points take it themselves:
    `cron_daily_cfb.sh -s Y -e Y` (a season), `cron_alt_fill.sh` (the players crosswalk
    only), cfb-raw's `reprocess_chain.sh --data`. Never wrap one in `flock`: the inner
    `flock -w` waits on the outer one for 3 h, then fails. They refuse any branch but `main`,
    so a build in a worktree or clone wraps its own command, with `-o` so no git child
    inherits the fd (rule 2): `flock -o -w 10800 /tmp/cfbfastR-cfb-data-build.lock bash …`.
  - One season per lock hold. A `-s 2004 -e 2026` run holds the lock for the whole range,
    and each daily cron behind it gives up after 3 h without building the current season.
    Loop per season, as `reprocess_chain.sh --data` does.
  - A lock in `/tmp` does not reach GitHub Actions: don't dispatch `daily_cfb.yml` or a
    model workflow that pushes to the repo while a droplet build runs.
  - A -data repo with no build lock: `ps` for its daily build, wait for it to exit, and check
    `crontab -l` for the next fire; if the build would overlap it, ask before holding that
    entry.

## Phase 0 — ask how to run it

A reprocess runs for hours to days, so how it runs is the owner's call. Ask once, before Phase 1, in
one AskUserQuestion, with a line of context per question and the default first. Take the seasons,
the order (newest first unless told, or unless a season reads earlier seasons' published output: NFL `reprocess_espn_nfl.sh` rolling windows read 2002..Y from disk, so it runs oldest first) and resume-or-fresh from the request; ask only what it leaves open.

| Question | Options (default first) | Runner flag |
|---|---|---|
| Launch | detached, own console / foreground in the user's terminal (stats.nba.com, stats.wnba.com, stats.ncaa.org scrapes) | `--detach` / none |
| On a failed season | stop and wait for a fix / keep going and list failures at the end | none / `--keep-going` |
| Host-crash retries | 1 / 0 / 2 (a crash is rc=139, 0xC0000142, `fork: retry`, an invalid handle: the machine, not the data) | `--retries N` |
| Publish | per season as it builds / held for `/sdv-diff-and-hold` | the driver's own flag (`--data` or not) |

Also settle, without asking unless the request bears on it:
- Alongside another chain on the same machine: a Windows box short of processes crashes steps at
  CreateProcess. Say what else is running; the user decides.
- Session watcher: events plus a 30-min heartbeat while the session lives. The user always gets the
  watch command too.
- Reboots: resume by hand by rerunning the run's `launch.sh`. A scheduled task (Task Scheduler,
  `@reboot` cron) is a system change and needs the owner's OK.

## Phase 1 — gather before you bump

- Not every sdv-py change needs a reprocess: a change to processed output (play types,
  EP/WP, end states, dropped or added rows) does; docs, loaders and codegen do not.
- **But the stamp carries the commit.** If the lock moves to include a docs-only PR after the
  run, every final goes stale again. List the open sdv-py PRs and ask which ones the run should
  carry ("wait for #650 to land too"). If one is red and idle, ask whether to take it over or
  keep waiting; do not decide for its owner.
- If an R sibling ports the same logic (cfbfastR's v2 engine ports sdv-py's relabels), its
  port is a separate PR and does not gate the reprocess.

## Phase 2 — bump, under the locks

- -raw: `uv lock --upgrade-package sportsdataverse`, and bump `SCHEMA_REV` with a comment that
  names the PRs and "every <old stamp> final must rebuild". A docs-only re-lock keeps the
  SCHEMA_REV (the commit already moves the stamp).
- -data: the same lock bump.
- Branch IN PLACE in the main checkout (never `git worktree add` cfbfastR-cfb-raw: a 4 GB
  checkout), holding the locks for the whole branch → PR → merge → switch-back cycle:
  `flock -o -w 600 /tmp/git_pull_sdv.lock bash -c '...'` (-data also holds
  `/tmp/cfbfastR-cfb-data-build.lock`). When the main checkout is busy (a chain runs in it),
  a script fix still gets a branch without the 4 GB checkout:
  `git worktree add --no-checkout -b <br> <scratch>/wt origin/main && git -C <scratch>/wt reset -q && git -C <scratch>/wt checkout -- <file>`,
  then edit, commit that path, push, PR, `git worktree remove --force <scratch>/wt`.
  Then `uv sync` both (the -data one under the build lock: a sync mid-build gives later
  datasets the new sdv-py and earlier ones the old), and check the stamp:
  `.venv/bin/python -c 'import sys; sys.path.insert(0, "python"); from cfb_raw_scrape._cfb_raw_utils import PROCESSING_VERSION; print(PROCESSING_VERSION)'`

## Phase 3 — clear the runway

- `fuser -v /tmp/git_pull_sdv.lock /tmp/cfbfastR-cfb-data-build.lock` and `ps` for the daily
  chain (`daily_cfb_scraper.sh` → `cron_daily_cfb.sh` → `daily_cfb_processor.sh`, launched 04:05
  ET; a 2026 daily build runs ~4.5 h) and for other sessions' jobs (`/mnt/sdv_repos/tmp/*/run.sh`).
- The daily chain: if the user cancels it ("no games last night"), kill its process tree BY
  PID, then restore the partial outputs it left (`git checkout -- <the season's parquets>`),
  or `cron_daily_cfb.sh` refuses the dirty tree later.
- Another session's job: leave it alone. A job launched through the repo's scripts takes the
  same locks and the chain waits for it. An ad-hoc one may not (rule 3), and `fuser` cannot
  see a job that skipped the lock: look for builders by process and cwd too,
  `ps -eo pid,lstart,args | grep -E 'daily_cfb_processor|cfb-data' | grep -v grep` and
  `ls -l /proc/[0-9]*/cwd 2>/dev/null | grep cfb-data`.
  Tell the user if the two overlap (a -data rebuild of every dataset supersedes a narrower
  republish) and let them decide.

## Phase 4 — launch

```bash
cd /mnt/sdv_repos/cfbfastR-cfb-raw
setsid nohup bash scripts/reprocess_chain.sh --data >/dev/null 2>&1 </dev/null &
```

On the droplet the chain resumes itself (per-season stamps), so Phase 0's crash and retry answers
do not apply to it. Its launch answer does: detached is the command above; for the foreground, run
`bash scripts/reprocess_chain.sh --data` inside `tmux`, so a dropped ssh session does not kill it.

`--data` republishes each -data season as it builds, so it cannot be gated after the fact.
When the owner wants the republish gated (only approved change classes may move), run the
raw side without `--data`, build the -data side in a worktree without uploading, and let
the `/sdv-diff-and-hold` loop diff, hold or publish tag by tag.

Another sport has no `reprocess_chain.sh` yet: copy cfb-raw's and point it at that repo's
per-season driver, keeping the per-season lock, the `9>&-` and the per-season commits.

**Anywhere else, and on a Windows workstation always, launch through `scripts/season_runner.sh`**
(this skill's folder), with the Phase 0 answers as flags:

```bash
bash <skill>/scripts/season_runner.sh --name nfl-espn-rev15 --cwd <repo> --from 2021 --to 2025 \
  --detach --retries 1 -- 'bash scripts/reprocess_espn_nfl.sh -s {Y} -e {Y}'
```

- **Resume.** A season is marked done when its command exits 0 (the command commits and pushes it).
  After a crash, stop or reboot, rerun the `launch.sh` it prints: done seasons are skipped.
  `launch.sh` holds absolute paths and runs a copy of the runner kept with the run's state, so a resume works from any
  directory and after a plugin update. `bash launch.sh --detach` resumes detached, which on Windows is the safe way.
- **Retry.** A season that exits 139 (a segfault) or whose log shows a host crash is rerun up to `--retries` times.
- **Tree check.** Before starting (in the foreground, so a detached launch shows the refusal) and after a failure:
  - Tracked changes refuse the start. After a crashed season, restore its partial outputs with `git checkout -- <files>`,
    or pass `--allow-dirty`.
  - Changed or untracked files whose first or last 4 KB is all NUL (what a host crash leaves) stop the run, with their list.
    Gitignored files are not scanned, and `.tar` files are skipped (tar pads its tail with zeros).
  - A failed season that left tracked changes stops the run even with `--keep-going`, so the next season cannot
    commit its partial files.
- **Single instance.** An atomic lock (`lock/`) refuses a second run with the same `--name`. A lock left by a
  dead runner, after a crash or a reboot, is taken over.
- **Status and stop.** `--status` lists done, failed and pending seasons and the hard-stop command: `kill <runner pid>`.
  That kills the current season's process tree and logs `EXIT=130`, and the season is not marked done. Never kill the
  season's own process instead: it can exit 0 and be recorded as finished. `--stop` ends the run after its current
  season. If the runner itself was hard-killed, a resume refuses to start while its last season still runs.
- **Foreground.** Started in a terminal without `--detach`, the runner also streams each season's own output there,
  as the stats.nba.com, stats.wnba.com and stats.ncaa.org scrapes need.
- **Self-resuming scripts.** A script that loops over seasons and skips finished ones itself (by stamp) goes in
  without `{Y}` or seasons. It then runs once, as the unit `all`, and keeps the rest. `--stop` cannot end
  that unit early: use the hard stop.
- **End of run.** The runner's `run.log` ends with `all seasons done` (or the failed seasons), then `EXIT=<n>`:
  - 0 all done
  - 1 a season failed, or the tree is dirty
  - 2 bad usage
  - 3 NUL-filled files, or no git status
  - 4 stopped by `--stop`
- **Windows detach.** `--detach` uses `Start-Process`, so the job gets its own console. Never detach a
  job from the Bash tool with `&` or `nohup`: when that session exits its console goes with it, and
  every later console child (`gh` above all) fails with an empty stderr.

`reprocess_chain.sh` prints its log path and a watch command and ends with `chain done` / `EXIT=`. Check the
first season's log for `target processing_version : <new stamp>` and `to rebuild : <all>`.
Give the user the watch commands. A background watcher caps at 2 h: re-arm it at most once —
the chain drives itself, and `--data` starts the -data side when the raw side is clean.

## Phase 5 — when it goes wrong

| Symptom | Cause | Fix |
|---|---|---|
| `season Y exit 1`, "no lock after Ns, held by:" | the :40 git_pull sweep, the daily chain, another job | the chain waits 3 h by default; rerun the listed seasons: `SEASONS="2011 2010" bash scripts/reprocess_chain.sh --data` |
| the lock held by `git gc --auto` / `git repack` / `git credential-cache--daemon` | a git daemon inherited the lock's fd (a repack held it 45 min; the credential daemon lives ~15 min after an https push) | the holder must run git children with `9>&-` (see rule 2 above); for a stray one now: killing a gc is safe while no `.tmp-*` pack exists, and `git credential-cache exit` ends the credential daemon |
| `GIT_CONFIG_COUNT=…` had no effect | git 2.25 on the droplet; that variable is 2.31+ | `export GIT_CONFIG_PARAMETERS="'gc.auto=0'"`; check with `git config --get gc.auto` |
| need to stop the chain | — | kill BY PID: `ps -eo pid,args \| awk '$3=="scripts/reprocess_chain.sh"'`. Never `pkill -f` a pattern your own shell's command line contains (exit 144, self-kill); never edit a running bash script — stop and relaunch |
| a new sdv-py fix lands mid-run | — | stop between seasons, bump again (Phase 2), relaunch; finals already at the new stamp are skipped, so nothing finished is redone |
| the daily -data log says `cannot rebase onto origin/main`; `main` is ahead N, behind M | two builds raced (rule 3); the loser built on an older base or sdv-py | (1) `git log --format='%h %s' origin/main..main`: every commit must be a `… Data Updated` / `log update (Start: Y End: Y)` from the loser's run; anything else, stop and ask. (2) Superseded: the loser's pin is `git show $(git merge-base main origin/main):uv.lock \| grep -m1 'sportsdataverse-py?branch'` (not its venv, which the next sync rewrites); in a fetched sdv-py, `git merge-base --is-ancestor <loser> <winner>` must exit 0 with the two commits different (exit 128 = unknown commit, fetch first). Loser newer: don't reset, ask. An older sdv-py does not mean the winner rebuilt the same outputs: with `b=$(git merge-base main origin/main)`, `comm -23 <(git diff --name-only $b main \| sort) <(git diff --name-only $b origin/main \| sort)` lists files only the loser changed (main lacks them until step 5). (3) Into `/mnt/sdv_repos/tmp/<repo>_<date>/` (not the session scratchpad): `git bundle create … origin/main..main && git bundle verify …`, plus copies of the loser's logs, because the reset replaces the tracked season logs (`logs/cfbfastR_cfb_data_logfile_<Y>.log`). (4) Ask, then hold both locks and reset only a clean tree (a bundle keeps commits, not uncommitted edits): `flock -o -n /tmp/cfbfastR-cfb-data-build.lock flock -o -w 3600 /tmp/git_pull_sdv.lock sh -c '[ -z "$(git -C <repo> status --porcelain -uno)" ] && git -C <repo> reset --hard origin/main'`. (5) The reset does not touch releases. Rerun `cron_daily_cfb.sh -s Y -e Y` for every season the loser's commit subjects name (the next daily cron covers the current one); its sha-diff publish replaces what differs. Then, in the saved logs, `grep -aE -e 'INFO +uploaded ' -e '[1-9][0-9]* uploaded$'` for assets a rerun does not rebuild (the roster crosswalk builds only on a Sunday, for the last season) and rebuild those under the build lock |
| a -data season `EXIT=1` on `gh release upload` | GitHub 500 on an asset | rerun that season's `cron_daily_cfb.sh -s Y -e Y` |
| every upload of a season fails, `cannot read main's uv.lock via gh:` with nothing after it, while `gh` works from your shell | Windows: the job was started from a session's Bash tool and lost its console when that session exited; console children such as `gh` then die before printing anything | stop it by PID, relaunch with `season_runner.sh --detach`. The builds were fine: the rerun skips assets that did not change |
| a restart fails at once; manifests or parquets are all zero bytes inside | a host crash (a Windows bugcheck or power loss) zero-filled files that were being written | `season_runner.sh` stops on them. Restore tracked files with `git checkout -- <files>` and untracked `*_in_data_repo.csv` from their release assets (`gh release download <tag> -p <file> -D <its folder> --clobber`, since without `--clobber` the damaged copy stays), then resume |

## Phase 6 — close out

- The raw log ends `chain done` / `EXIT=0`; the -raw checkout is not ahead of origin.
- Each -data season log ends `EXIT=0`; a release asset's `updated_at` moved.
- The DB does not re-ingest back seasons nightly (only current + prior): note it in the
  ledger, or re-run the ingest for the rebuilt seasons.
- Ledger entry with the stamp, the PRs carried, and any season reruns.
