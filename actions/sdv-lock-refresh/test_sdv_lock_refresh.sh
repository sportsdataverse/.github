#!/usr/bin/env bash
# Self-check for sdv_lock_refresh.sh against a throwaway repo whose origin is a local bare repo.
# Nothing is written to GitHub: it only reads (ls-remote, the API, uv's git fetch of sdv-py).
#   bash test_sdv_lock_refresh.sh [OLD_SDV_PY_SHA]
set -u
R=$(cd "$(dirname "$0")" && pwd)/sdv_lock_refresh.sh
OLD=${1:-c648d6e54fcddc242d43091d92b41521b843462b}   # an old sdv-py main commit
# squash-merged branch head of sportsdataverse-py#1476: not an ancestor of main
DIVERGED=fa1dd956f5f4ffe85d68156c652f4b241c764bd7
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
export UV_CACHE_DIR="$T/uv-cache"   # private cache: a shared one can be held by another uv (os error 32 on Windows)
export SDV_LOCK_FILE="$T/lock"
pass=0; failn=0
check() { if eval "$2"; then echo "ok   $1"; pass=$((pass+1)); else echo "FAIL $1"; failn=$((failn+1)); fi; }
pin() { grep -A3 '^name = "sportsdataverse"$' uv.lock | grep -o '#[0-9a-f]\{40\}' | head -1 | tr -d '#'; }
set_pin() { sed -i "s|\(sportsdataverse-py[^#\"]*#\)$(pin)|\1$1|g" uv.lock; }
at_origin() { [ "$(git rev-parse HEAD)" = "$(git -C "$T/origin.git" rev-parse main)" ]; }
reset_to() { git reset -q --hard "$1" && git push -qf origin HEAD:main 2>/dev/null; }
main_head() { git ls-remote https://github.com/sportsdataverse/sportsdataverse-py refs/heads/main | cut -f1; }

git init -q --bare -b main "$T/origin.git" && git clone -q "$T/origin.git" "$T/w" 2>/dev/null && cd "$T/w" || exit 1
git checkout -q -b main
git config user.email t@t; git config user.name t
cat > pyproject.toml <<'EOF'
[project]
name = "lr-test"
version = "0"
requires-python = ">=3.11"
dependencies = ["sportsdataverse"]
[tool.uv.sources]
sportsdataverse = { git = "https://github.com/sportsdataverse/sportsdataverse-py", branch = "main" }
[tool.uv]
package = false
EOF
uv lock -q && set_pin "$OLD" && uv lock -q
check "a rewritten git pin survives uv lock" '[ "$(pin)" = "$OLD" ]'
git add pyproject.toml uv.lock && git commit -qm init && git push -q -u origin main 2>/dev/null
INIT=$(git rev-parse HEAD)

# default: main's head
out=$(bash "$R" 2>"$T/run1.err"); new=$(pin); cat "$T/run1.err" >&2
check "moves the pin to main's head" '[ "$new" != "$OLD" ] && [ "$new" = "$(main_head)" ]'
check "prints the new pin" '[ "$out" = "SDV_PY_SHA=$new" ]'
check "pushes the bump commit" 'at_origin'
check "commit touches only uv.lock" '[ "$(git show --name-only --format= HEAD)" = "uv.lock" ]'
check "the venv imports the new pin" '[ "$(uv run --frozen --no-sync python -c "import json,importlib.metadata as m; print(json.loads(m.distribution(\"sportsdataverse\").read_text(\"direct_url.json\"))[\"vcs_info\"][\"commit_id\"])")" = "$new" ]'
check "second run is a no-op" '[ "$(bash "$R" 2>/dev/null)" = "SDV_PY_SHA=$new" ] && at_origin'

echo "# hand edit" >> uv.lock
bash "$R" --strict >/dev/null 2>&1; rc=$?
check "dirty uv.lock: --strict fails and keeps the edit" '[ $rc = 1 ] && tail -1 uv.lock | grep -q "hand edit"'
git checkout -q -- uv.lock

# --green: the newest main commit whose tests run passed
reset_to "$INIT"
green=$(gh api "repos/sportsdataverse/sportsdataverse-py/actions/workflows/tests.yml/runs?branch=main&event=push&status=success&per_page=1" --jq '.workflow_runs[0].head_sha' 2>/dev/null)
bash "$R" --green --no-push >/dev/null 2>&1
check "--green pins the newest green main commit" '[ -n "$green" ] && [ "$(pin)" = "$green" ]'

# never backwards: a pin the target does not descend from stays put
reset_to "$INIT"; set_pin "$DIVERGED"; git commit -qam diverged; git push -q origin HEAD:main 2>/dev/null
head0=$(git rev-parse HEAD)
bash "$R" >/dev/null 2>&1; rc=$?
check "a pin main does not descend from is kept" '[ $rc = 0 ] && [ "$(pin)" = "$DIVERGED" ] && [ "$(git rev-parse HEAD)" = "$head0" ]'

reset_to "$INIT"
echo "reprocess 2026-12" > .sdv-lock-hold
check "hold file pins the lock" '[ "$(bash "$R" 2>/dev/null)" = "SDV_PY_SHA=$OLD" ] && git diff --quiet'
rm .sdv-lock-hold

git checkout -q --detach
bash "$R" --strict >/dev/null 2>&1; rc=$?
check "detached HEAD: --strict fails, pin kept" '[ $rc = 1 ] && [ "$(pin)" = "$OLD" ]'
git checkout -q main

printf '#!/bin/sh\nexit 1\n' > "$T/origin.git/hooks/pre-receive"; chmod +x "$T/origin.git/hooks/pre-receive"
echo data > scraped.json
bash "$R" >/dev/null 2>&1; rc=$?
check "rejected push: exit 0, bump commit dropped, old pin, other files kept" \
  '[ $rc = 0 ] && [ "$(git rev-parse HEAD)" = "$INIT" ] && [ "$(pin)" = "$OLD" ] && [ -f scraped.json ] && git diff --quiet -- uv.lock'
rm -f "$T/origin.git/hooks/pre-receive" scraped.json

echo "$pass passed, $failn failed"
[ $failn = 0 ]
