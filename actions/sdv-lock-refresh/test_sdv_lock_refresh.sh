#!/usr/bin/env bash
# Self-check for sdv_lock_refresh.sh against a throwaway repo whose origin is a local bare repo.
# Nothing is written to GitHub: it only reads (ls-remote, the API, uv's git fetch of sdv-py).
# Every check also asserts the reason the script logged, so a run that failed early for another
# reason (an API blip, say) can't pass a check meant for a different path.
#   bash test_sdv_lock_refresh.sh [OLD_SDV_PY_SHA]
# check() evals its single-quoted assertions, so their $vars expand at check time, not here:
# shellcheck disable=SC2016,SC2034
set -u
R=$(cd "$(dirname "$0")" && pwd)/sdv_lock_refresh.sh
# an sdv-py main commit from before #752 dropped two runtime dependencies: a bump from it must change
# the locked dependency list, not just the commit
OLD=${1:-8c8d169370711718755249e309229185ed196829}
# squash-merged branch head of sportsdataverse-py#1476: not an ancestor of main
DIVERGED=fa1dd956f5f4ffe85d68156c652f4b241c764bd7
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
export UV_CACHE_DIR="$T/uv-cache"   # private cache: a shared one can be held by another uv (os error 32 on Windows)
export SDV_LOCK_FILE="$T/lock"
unset SDV_LOCK_REFRESH_SYNC_ARGS   # the default-flag checks below need the script's own default
pass=0; failn=0
check() { if eval "$2"; then echo "ok   $1"; pass=$((pass+1)); else echo "FAIL $1"; sed 's/^/     | /' "$T/err" 2>/dev/null; failn=$((failn+1)); fi; }
pin() { grep -A3 '^name = "sportsdataverse"$' uv.lock | grep -o '#[0-9a-f]\{40\}' | head -1 | tr -d '#'; }
deps() { awk '/^name = "sportsdataverse"$/{f=1} f&&/^dependencies = \[/{d=1;next} f&&d&&/^\]/{exit} f&&d{print}' uv.lock | tr -d ' ' | sort | tr '\n' ' '; }
set_pin_raw() { sed -i "s|\(sportsdataverse-py[^#\"]*#\)$(pin)|\1$1|g" uv.lock; }
set_pin() { set_pin_raw "$1" && uv lock -q --refresh-package sportsdataverse; }
at_origin() { [ "$(git rev-parse HEAD)" = "$(git -C "$T/origin.git" rev-parse main)" ]; }
reset_to() { git reset -q --hard "$1" && git push -qf origin HEAD:main 2>/dev/null; }
main_head() { git ls-remote https://github.com/sportsdataverse/sportsdataverse-py refs/heads/main | cut -f1; }
run() { bash "$R" "$@" 2>"$T/err"; }   # stdout to the caller; the log stays in $T/err
said() { grep -q -- "$1" "$T/err"; }

git init -q --bare -b main "$T/origin.git" && git clone -q "$T/origin.git" "$T/w" 2>/dev/null && cd "$T/w" || exit 1
git checkout -q -b main
git config user.email t@t; git config user.name t
cat > pyproject.toml <<'EOF'
[project]
name = "lr-test"
version = "0"
requires-python = ">=3.11"
dependencies = ["sportsdataverse"]
[project.optional-dependencies]
x = ["iniconfig"]
[dependency-groups]
g = ["tomli-w"]
[tool.uv.sources]
sportsdataverse = { git = "https://github.com/sportsdataverse/sportsdataverse-py", branch = "main" }
[tool.uv]
package = false
EOF
uv lock -q && MAIN_DEPS=$(deps) && set_pin "$OLD"
check "a rewritten git pin survives uv lock, with that commit's dependencies" '[ "$(pin)" = "$OLD" ] && [ "$(deps)" != "$MAIN_DEPS" ]'
git add pyproject.toml uv.lock && git commit -qm init && git push -q -u origin main 2>/dev/null
INIT=$(git rev-parse HEAD)

# default: main's head
want0=$(main_head)
out=$(run); new=$(pin); BUMPED=$(git rev-parse HEAD)
check "moves the pin to main's head" '[ "$new" != "$OLD" ] && { [ "$new" = "$want0" ] || [ "$new" = "$(main_head)" ]; } && said "bumped"'
check "the bump re-reads the new commit's dependencies" '[ "$(deps)" = "$MAIN_DEPS" ]'
check "prints the new pin" '[ "$out" = "SDV_PY_SHA=$new" ]'
check "the default sync installs the extra" 'uv run --frozen --no-sync python -c "import iniconfig"'
check "the default sync installs the group" 'uv run --frozen --no-sync python -c "import tomli_w"'
check "pushes the bump commit" 'at_origin'
check "commit touches only uv.lock" '[ "$(git show --name-only --format= HEAD)" = "uv.lock" ]'
check "the venv imports the new pin" '[ "$(uv run --frozen --no-sync python -c "import json,importlib.metadata as m; print(json.loads(m.distribution(\"sportsdataverse\").read_text(\"direct_url.json\"))[\"vcs_info\"][\"commit_id\"])")" = "$new" ]'
# sdv-py main can move mid-test: then the second run bumps again, which is also right
want1=$(main_head); out=$(run)
check "second run is a no-op (or a bump, if main moved)"   '{ { [ "$out" = "SDV_PY_SHA=$new" ] && said "already on"; } || { [ "$want1" != "$new" ] && said "bumped"; }; } && at_origin'
new=$(pin); BUMPED=$(git rev-parse HEAD)

# the lock is current but the venv the job runs is not (synced from an older lock): sync it, commit nothing
git show "$INIT:uv.lock" > uv.lock && uv sync --frozen -q && git checkout -q HEAD -- uv.lock
venv_old=$(uv run --frozen --no-sync python -c "import json,importlib.metadata as m; print(json.loads(m.distribution(\"sportsdataverse\").read_text(\"direct_url.json\"))[\"vcs_info\"][\"commit_id\"])")
out=$(run)
check "current lock, stale venv: the venv is synced to the lock, no commit" \
  '[ "$venv_old" = "$OLD" ] && [ "$out" = "SDV_PY_SHA=$new" ] && said "syncing the venv" && [ "$(git rev-parse HEAD)" = "$BUMPED" ] && [ "$(uv run --frozen --no-sync python -c "import json,importlib.metadata as m; print(json.loads(m.distribution(\"sportsdataverse\").read_text(\"direct_url.json\"))[\"vcs_info\"][\"commit_id\"])")" = "$new" ]'
# the exact `uv sync --frozen` above removed the extra and the group; the script's default re-sync restores them
check "the re-sync restores the extra and group" 'uv run --frozen --no-sync python -c "import iniconfig, tomli_w"'

# an empty SDV_LOCK_REFRESH_SYNC_ARGS opts out of the default: a fresh venv gets neither the extra nor the group
rm -rf .venv
SDV_LOCK_REFRESH_SYNC_ARGS='' bash "$R" >/dev/null 2>"$T/err"
check "empty sync args: no extra, no group" 'said "syncing the venv" && uv run --frozen --no-sync python -c "import sportsdataverse" && ! uv run --frozen --no-sync python -c "import iniconfig" 2>/dev/null && ! uv run --frozen --no-sync python -c "import tomli_w" 2>/dev/null'

echo "# hand edit" >> uv.lock
run --strict >/dev/null; rc=$?
check "dirty uv.lock: --strict fails and keeps the edit" '[ $rc = 1 ] && tail -1 uv.lock | grep -q "hand edit" && said "uncommitted edits"'
git add uv.lock
run >/dev/null; rc=$?
check "staged uv.lock edit: exit 0, the edit kept" '[ $rc = 0 ] && git show :uv.lock | tail -1 | grep -q "hand edit" && said "uncommitted edits"'
git checkout -q HEAD -- uv.lock

# --green: the newest main commit whose tests run passed
reset_to "$INIT"
green=$(gh api "repos/sportsdataverse/sportsdataverse-py/actions/workflows/tests.yml/runs?branch=main&event=push&status=success&per_page=1" --jq '.workflow_runs[0].head_sha' 2>/dev/null)
run --green --no-push >/dev/null
check "--green pins the newest green main commit" '[ -n "$green" ] && [ "$(pin)" = "$green" ] && said "bumped"'
# a pin already past the newest green commit (head mode set it) is left alone, even with --strict
reset_to "$BUMPED"
run --green --strict >/dev/null; rc=$?
if [ "$green" = "$new" ]; then reason="already on"; else reason="already at or past"; fi
check "--green with the pin past the newest green run: no-op, exit 0" '[ $rc = 0 ] && [ "$(pin)" = "$new" ] && said "$reason"'

# never backwards: a pin the target does not descend from stays put
reset_to "$INIT"; set_pin_raw "$DIVERGED"; git commit -qam diverged; git push -q origin HEAD:main 2>/dev/null
head0=$(git rev-parse HEAD)
run >/dev/null; rc=$?
check "a pin main does not descend from is kept" '[ $rc = 0 ] && [ "$(pin)" = "$DIVERGED" ] && [ "$(git rev-parse HEAD)" = "$head0" ] && said "not ahead" && said "diverged"'

reset_to "$INIT"
echo "reprocess 2026-12" > .sdv-lock-hold
check "hold file pins the lock" '[ "$(run)" = "SDV_PY_SHA=$OLD" ] && git diff --quiet && said "held by"'
rm .sdv-lock-hold

# a hold committed from another checkout arrives with the pull and still holds
git clone -q "$T/origin.git" "$T/w2" 2>/dev/null
( cd "$T/w2" && git config user.email t@t && git config user.name t && echo "reprocess elsewhere" > .sdv-lock-hold \
  && git add .sdv-lock-hold && git commit -qm hold && git push -q origin HEAD:main 2>/dev/null )
check "a hold pulled from origin pins the lock" '[ "$(run)" = "SDV_PY_SHA=$OLD" ] && [ -f .sdv-lock-hold ] && said "held by"'
# a sparse checkout that leaves the hold file out still sees the committed hold
git pull -q --ff-only origin main 2>/dev/null || git reset -q --hard origin/main
git sparse-checkout set --no-cone /pyproject.toml /uv.lock
check "a hold outside the sparse checkout pins the lock" '[ ! -f .sdv-lock-hold ] && [ "$(run)" = "SDV_PY_SHA=$OLD" ] && said "held by .sdv-lock-hold (reprocess elsewhere, committed in HEAD"'
git sparse-checkout disable
reset_to "$INIT"

# a commit that installs but does not import: this uv breaks the package once, right after the first sync.
# The job's own healthy module of that name must not hide it.
mkdir "$T/bin"
cat > "$T/bin/uv" <<EOF
#!/usr/bin/env bash
"$(command -v uv)" "\$@" || exit
[ "\$1" = sync ] && [ ! -f "$T/broke-once" ] || exit 0
touch "$T/broke-once"
for f in .venv/lib/python*/site-packages/sportsdataverse/__init__.py; do
  rm "\$f" && echo 'raise ImportError("broken")' > "\$f"   # rm first: uv hard-links files from its cache
done
EOF
chmod +x "$T/bin/uv"
echo > sportsdataverse.py
PATH="$T/bin:$PATH" run >/dev/null; rc=$?
check "a bump that does not import: exit 0, old pin, nothing committed" \
  '[ -f "$T/broke-once" ] && [ $rc = 0 ] && [ "$(pin)" = "$OLD" ] && git diff --quiet HEAD -- uv.lock && [ "$(git rev-parse HEAD)" = "$INIT" ] && at_origin && said "does not import"'
check "the job is left with the old commit, importable" 'uv run --frozen --no-sync python -I -c "import sportsdataverse"'
# a broken module of that name in the job's directory is not the package's fault: the bump goes through
echo 'raise ImportError("not the package")' > sportsdataverse.py
run --no-push >/dev/null; rc=$?
check "a broken local module does not block a good bump" '[ $rc = 0 ] && [ "$(pin)" != "$OLD" ] && said "bumped"'
rm -rf sportsdataverse.py __pycache__; reset_to "$INIT"

git checkout -q --detach
run --strict >/dev/null; rc=$?
check "detached HEAD: --strict fails, pin kept" '[ $rc = 1 ] && [ "$(pin)" = "$OLD" ] && said "detached HEAD"'
git checkout -q main

# a failed commit (here a hook) must not leave the new lock staged
printf '#!/bin/sh\nexit 1\n' > .git/hooks/commit-msg; chmod +x .git/hooks/commit-msg
run --no-push >/dev/null; rc=$?
check "failed commit: exit 0, old pin in index and worktree" '[ $rc = 0 ] && [ "$(pin)" = "$OLD" ] && git diff --quiet HEAD -- uv.lock && [ "$(git rev-parse HEAD)" = "$INIT" ] && said "git commit"'
rm -f .git/hooks/commit-msg

# whatever else the job staged stays out of the bump commit
echo data > staged.json; git add staged.json
run --no-push >/dev/null
check "commits only uv.lock when other files are staged" '[ "$(git show --name-only --format= HEAD)" = "uv.lock" ] && [ "$(git diff --cached --name-only)" = "staged.json" ] && said "bumped"'
git rm -q --cached staged.json; rm -f staged.json; reset_to "$INIT"

# origin changes pyproject.toml while the bump is pushed: the rebased lock was never checked, so drop it
cat > .git/hooks/pre-push <<EOF
#!/bin/sh
[ -f "$T/pushed-once" ] && exit 0
touch "$T/pushed-once"
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE
cd "$T/w2" && git fetch -q origin && git reset -q --hard origin/main && echo "# touched" >> pyproject.toml \
  && git commit -qam "dep input" && git push -q origin HEAD:main
exit 1
EOF
chmod +x .git/hooks/pre-push
run >/dev/null; rc=$?
check "origin changes pyproject.toml mid-push: exit 0, bump dropped, origin's lock kept" \
  '[ $rc = 0 ] && [ "$(git rev-parse HEAD)" = "$(git -C "$T/origin.git" rev-parse main)" ] && [ "$(git log -1 --format=%s)" = "dep input" ] && [ "$(pin)" = "$OLD" ] && git diff --quiet HEAD -- uv.lock && said "origin changed pyproject.toml"'
rm -f .git/hooks/pre-push; reset_to "$INIT"

# another refresher pushes the same bump (plus a data commit) while ours is in flight: the rebase
# drops our identical commit, and the recovery must keep origin's commits, not reset one away
cat > .git/hooks/pre-push <<EOF
#!/bin/sh
[ -f "$T/raced-once" ] && exit 0
touch "$T/raced-once"
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE
cd "$T/w2" && git fetch -q origin && git reset -q --hard origin/main \
  && SDV_LOCK_FILE="$T/lock2" bash "$R" --no-push >/dev/null 2>&1 \
  && echo data > data.txt && git add data.txt && git commit -qm data && git push -q origin HEAD:main
exit 1
EOF
chmod +x .git/hooks/pre-push
run >/dev/null; rc=$?
w2pin=$(cd "$T/w2" && pin)
check "origin already has the same bump: exit 0, origin's commits kept, tree clean" \
  '[ $rc = 0 ] && [ "$(git rev-parse HEAD)" = "$(git -C "$T/origin.git" rev-parse main)" ] && [ "$(git log -1 --format=%s)" = data ] && [ -f data.txt ] && [ -z "$(git status --porcelain)" ] && [ "$(pin)" = "$w2pin" ] && said "origin already has the bump"'
rm -f .git/hooks/pre-push; reset_to "$INIT"

printf '#!/bin/sh\nexit 1\n' > "$T/origin.git/hooks/pre-receive"; chmod +x "$T/origin.git/hooks/pre-receive"
echo data > scraped.json
echo "# job edit" >> pyproject.toml   # a tracked file the job changed: a --hard reset would lose it
run >/dev/null; rc=$?
check "rejected push: exit 0, bump commit dropped, old pin, other files kept" \
  '[ $rc = 0 ] && [ "$(git rev-parse HEAD)" = "$INIT" ] && [ "$(pin)" = "$OLD" ] && [ -f scraped.json ] && tail -1 pyproject.toml | grep -q "job edit" && git diff --quiet HEAD -- uv.lock && said "FAILED: git push"'
rm -f "$T/origin.git/hooks/pre-receive" scraped.json; git checkout -q -- pyproject.toml

echo "$pass passed, $failn failed"
[ $failn = 0 ]
