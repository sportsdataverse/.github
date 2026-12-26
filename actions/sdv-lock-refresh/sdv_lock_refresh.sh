#!/usr/bin/env bash
# sdv_lock_refresh.sh: first step of a scheduled data job. Moves the repo's uv.lock pin on
# sportsdataverse-py to main's head (or, with --green, the newest main commit whose `tests` run
# passed), syncs the venv, checks that commit is installed and imports, then commits and pushes uv.lock.
#
#   sdv_lock_refresh.sh [-C DIR] [--green] [--no-push] [--strict]
#
#   -C DIR      repo to refresh (default: current directory)
#   --green     take the newest main commit whose `tests` run passed, not main's head
#   --no-push   commit locally, do not push (dry runs, tests)
#   --strict    exit non-zero on failure (default: warn, restore the old lock, exit 0,
#               so a broken bump never stops the scrape itself). A usage error (unknown
#               argument, no such dir, no uv.lock) exits 2 either way.
#
# Environment:
#   SDV_LOCK_FILE                lock shared with the repo family's other git writers
#                                (default /tmp/git_pull_sdv.lock, the sdv-data droplet's)
#   SDV_LOCK_REFRESH_SYNC_ARGS   arguments for this script's own `uv sync`, which runs only after a bump or
#                                when the venv is on another commit (default "--all-extras --all-groups":
#                                every extra and group the repo declares; empty = a plain uv sync, uv's default groups only)
#   GH_TOKEN / GITHUB_TOKEN      used for the GitHub API when `gh` is not logged in
#
# A caller that holds SDV_LOCK_FILE itself (the droplet's wrappers take it on fd 9 around their
# own pull) must release it before calling this, or it waits 10 minutes and gives up; close any
# other lock fds too (e.g. `8>&-`) so git's background gc can't inherit them.
#
# Prints `SDV_PY_SHA=<sha>` last: the commit the job will run on, for logs and stamps.
# The pin never moves backwards: the new commit must descend from the pinned one.
# A committed `.sdv-lock-hold` file (first line: why) keeps the pin where it is: a multi-season
# reprocess writes one after its single refresh, because the processing stamp embeds the
# sdv-py commit and a bump mid-run would leave seasons on different stamps.
set -uo pipefail

DIR=. PUSH=1 GREEN=0 STRICT=0
while [ $# -gt 0 ]; do
  case $1 in
    -C) DIR=${2:-}; [ -n "$DIR" ] || { echo "sdv_lock_refresh: -C needs a dir" >&2; exit 2; }; shift ;;
    --green) GREEN=1 ;;
    --no-push) PUSH=0 ;;
    --strict) STRICT=1 ;;
    *) echo "sdv_lock_refresh: unknown arg $1" >&2; exit 2 ;;
  esac
  shift
done

SDV_REPO=sportsdataverse/sportsdataverse-py
LOCKFILE=${SDV_LOCK_FILE:-/tmp/git_pull_sdv.lock}
read -r -a SYNC_ARGS <<< "${SDV_LOCK_REFRESH_SYNC_ARGS---all-extras --all-groups}"   # unset -> default, empty -> plain uv sync
log() { printf '[%s] sdv_lock_refresh: %s\n' "$(date -u +%FT%TZ)" "$*" >&2; }
pinned() { grep -A3 '^name = "sportsdataverse"$' uv.lock | sed -n 's/.*sportsdataverse-py[^#]*#\([0-9a-f]\{40\}\).*/\1/p' | head -1; }
# --inexact: never uninstall what the job's own `uv sync` flags added (extras, groups)
sync() { uv sync --frozen --inexact -q ${SYNC_ARGS[@]+"${SYNC_ARGS[@]}"} 9>&-; }   # +: bash < 4.4 and set -u
fail() {
  log "FAILED: $*; keeping the old pin"
  git checkout -q HEAD -- uv.lock 2>/dev/null   # index too: a failed commit leaves the new lock staged
  sync >/dev/null 2>&1 || true
  local got; got=$(venv_sha)
  echo "SDV_PY_SHA=${got:-$(pinned)}"   # the commit the job will actually import
  [ $STRICT = 1 ] && exit 1
  exit 0
}
# the sdv-py commit the repo's venv imports (the venv `uv sync` and `uv run` use: .venv, or
# UV_PROJECT_ENVIRONMENT), empty when it has none
venv_sha() { uv run --frozen --no-sync python -c "import json,importlib.metadata as m; print(json.loads(m.distribution('sportsdataverse').read_text('direct_url.json'))['vcs_info']['commit_id'])" 2>/dev/null; }
# Exit without a bump, on $1. Jobs run the venv's python directly (sdv-data's scripts/_venv.sh), not
# `uv run`, so a current lock is not enough: a venv on another commit is synced to the lock first.
stay() {
  local got rc=0
  got=$(venv_sha)
  if [ "$got" != "$1" ]; then
    log "venv on ${got:-nothing}, lock on ${1:0:8}: syncing the venv"
    sync && got=$(venv_sha)
    [ "$got" = "$1" ] || { log "FAILED: venv still on ${got:-nothing} after uv sync"; rc=$STRICT; }
  fi
  echo "SDV_PY_SHA=${got:-$1}"   # the commit the job will actually import
  exit $rc
}
# A hold counts on disk, or committed: a sparse checkout can leave the file out. So releasing one
# means committing its deletion. rev-parse, not cat-file: it needs no blob, which a partial clone may lack.
is_held() { [ -f .sdv-lock-hold ] || git rev-parse -q --verify HEAD:./.sdv-lock-hold >/dev/null; }
held() {
  if [ -f .sdv-lock-hold ]; then head -1 .sdv-lock-hold
  else echo "$(git show HEAD:./.sdv-lock-hold 2>/dev/null | head -1), committed in HEAD but not on disk"; fi
}
hold() { log "held by .sdv-lock-hold ($(held)); staying on ${old:0:8}"; stay "$old"; }
# GET a GitHub API path, print one field (python expression on `d`, the decoded JSON)
api() {
  local body
  if command -v gh >/dev/null && gh auth status >/dev/null 2>&1; then
    body=$(gh api "$1" 2>/dev/null)
  else
    local tok=${GH_TOKEN:-${GITHUB_TOKEN:-}}
    [ -n "$tok" ] || log "no gh login or GH_TOKEN: unauthenticated GitHub API (60 requests/hour per IP)"
    body=$(curl -fsSL --max-time 30 -H "Accept: application/vnd.github+json" \
             ${tok:+-H "Authorization: Bearer $tok"} "https://api.github.com/$1" 2>/dev/null)
  fi
  [ -n "$body" ] && printf '%s' "$body" | python3 -c "import json,sys; d=json.load(sys.stdin); print($2)" 2>/dev/null
}

cd "$DIR" || { log "no such dir $DIR"; exit 2; }
[ -f uv.lock ] || { log "no uv.lock in $(pwd)"; exit 2; }
old=$(pinned)
if ! git diff --quiet HEAD -- uv.lock; then   # someone's edit, staged or not: leave it alone, don't restore over it
  log "uv.lock has uncommitted edits; not refreshing"
  echo "SDV_PY_SHA=$old"
  [ $STRICT = 1 ] && exit 1
  exit 0
fi
[ -n "$old" ] || fail "uv.lock does not pin sportsdataverse from git"
is_held && hold
branch=$(git symbolic-ref -q --short HEAD) || fail "detached HEAD: check out the branch the job pushes to"

# Serialize with the other git writers in this repo family. Git and uv run with the lock fd
# closed (9>&-) so a daemonized child can't keep holding it after we exit.
if command -v flock >/dev/null; then
  exec 9>"$LOCKFILE"
  flock -w 600 9 || fail "timed out waiting for $LOCKFILE"
fi
git pull -q --ff-only origin "$branch" 9>&- || fail "git pull --ff-only origin $branch"
old=$(pinned)
is_held && hold   # a hold committed elsewhere arrives with the pull

if [ $GREEN = 1 ]; then
  want=$(api "repos/$SDV_REPO/actions/workflows/tests.yml/runs?branch=main&event=push&status=success&per_page=1" \
           "d['workflow_runs'][0]['head_sha']")
  [ -n "$want" ] || fail "no green tests run found on $SDV_REPO main"
else
  want=$(git ls-remote "https://github.com/$SDV_REPO" refs/heads/main 9>&- | cut -f1)
  [ -n "$want" ] || fail "could not read $SDV_REPO main"
fi
if [ "$want" = "$old" ]; then log "already on ${old:0:8}"; stay "$old"; fi
# never move backwards: the target must descend from the current pin
ahead=$(api "repos/$SDV_REPO/compare/$old...$want" "d['status']")
case $ahead in
  ahead) ;;
  # --green: the newest green run is older than a pin head mode (or a newer green run) set
  behind|identical) log "pin ${old:0:8} is already at or past ${want:0:8}"; stay "$old" ;;
  *) fail "${want:0:8} is not ahead of the pin ${old:0:8} (${ahead:-API unreachable})" ;;
esac

# Pin the exact commit: uv's `--upgrade-package pkg==` works only for registry packages, so
# rewrite the locked git rev and let `uv lock` re-resolve around it. --refresh-package makes it re-read
# the new commit's dependencies: without it uv keeps the old commit's list under the new commit.
sed -i "s|\(sportsdataverse-py[^#\"]*#\)$old|\1$want|g" uv.lock
uv lock -q --refresh-package sportsdataverse 9>&- || fail "uv lock after pinning ${want:0:8}"
new=$(pinned)
[ "$new" = "$want" ] || fail "lock resolved ${new:-nothing}, expected ${want:0:8}"
sync || fail "uv sync at ${new:0:8}"
got=$(venv_sha)
[ "$got" = "$new" ] || fail "venv has sportsdataverse at '${got:-?}', expected ${new:0:8}"
# a commit can install and still not import: that must not reach the job, or the other jobs through the push.
# -I: only the installed package counts, not a module of that name in the job's directory or on PYTHONPATH
uv run --frozen --no-sync python -I -c "import sportsdataverse" >/dev/null 9>&- || fail "sportsdataverse at ${new:0:8} does not import"

msg="chore(deps): bump sportsdataverse-py ${old:0:8} -> ${new:0:8} [skip ci]"
ours() { [ "$(git log -1 --format=%s)" = "$msg" ]; }
git add -- uv.lock
# `-- uv.lock`: commit only the lock, whatever else the job has staged
git commit -q -m "$msg" -- uv.lock 9>&- || fail "git commit"
if [ $PUSH = 1 ]; then
  ok=0 why="git push" base=$(git rev-parse HEAD~1)
  for _ in 1 2 3; do
    git push -q origin "HEAD:$branch" 9>&- && { ok=1; break; }
    git pull -q --rebase origin "$branch" 9>&- || { git rebase --abort 2>/dev/null; break; }
    # the rebase drops our commit when origin already has the same bump (another refresher won)
    if ! ours; then
      if [ "$(pinned)" = "$new" ] && sync; then ok=1; log "origin already has the bump to ${new:0:8}"
      else why="origin moved the lock to $(pinned | cut -c1-8)"; fi
      break
    fi
    # the lock was resolved and checked against $base: a rebase onto new dependency inputs voids that
    git diff --quiet "$base" HEAD~1 -- pyproject.toml uv.lock || { why="origin changed pyproject.toml or uv.lock; the next run re-locks"; break; }
  done
  if [ $ok = 0 ]; then
    # drop only our bump commit, if it is still on top, and only uv.lock: the job's other files
    # (and origin's commits) are not ours to touch
    if ours; then git reset -q HEAD~1; fi
    git checkout -q -- uv.lock
    fail "$why"
  fi
fi
log "bumped ${old:0:8} -> ${new:0:8}$([ $PUSH = 1 ] && echo ', pushed' || echo ', not pushed (--no-push)')"
echo "SDV_PY_SHA=$new"
