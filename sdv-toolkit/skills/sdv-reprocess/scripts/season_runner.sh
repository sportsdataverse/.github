#!/usr/bin/env bash
# season_runner.sh: run one command per season, crash-safe and resumable, on Linux or Windows (Git Bash).
#
#   season_runner.sh --name NAME --cwd DIR (--seasons "2025 2024" | --from 2025 --to 2004) [options] -- CMD...
#
# CMD runs once per season in DIR through `bash -c`, with {Y} replaced by the season, e.g.
#   -- 'bash scripts/cron_daily_cfb.sh -s {Y} -e {Y}'
# CMD must commit and push its season itself (the per-season rule): the runner marks a season done only
# when CMD exits 0, so a rerun with the same --name skips it. A crashed or stopped season reruns whole.
# Without seasons and {Y}, CMD runs once as the unit "all": for a script that loops and skips finished
# seasons itself (by stamp), which still wants the detach, host-crash retry, NUL guard and status.
#
# Options
#   --detach          start in the background with its own console and return (Windows: Start-Process, so
#                     the job does not lose its console when the launching session exits; Linux: setsid nohup)
#   --retries N       reruns of a season that exits 139 or whose log matches --crash-pat (host crash, not
#                     data). Default 1
#   --crash-pat RE    default: rc=139|Segmentation fault|0xC0000142|fork: retry|handle is invalid
#   --keep-going      run the remaining seasons after a failed one (default: stop at the first failure); a
#                     failed season that left tracked changes stops the run anyway
#   --fresh           forget the done and failed seasons of this --name first
#   --allow-dirty     start even if DIR has tracked changes (default: refuse; a crashed season's partial
#                     outputs are restored with `git checkout -- <files>` before resuming)
#   --state DIR       state root. Default ${SDV_RUN_STATE:-$HOME/.sdv-runs}; the run lives in <root>/<name>
#   --status          print the run's pids and its done / failed / pending seasons, then exit
#   --stop            ask the run to stop after its current season (the unit "all" ends only when CMD
#                     does; for a hard stop see --status), then exit
#
# State (<root>/<name>/): run.log (ends EXIT=<n>), seasons/<Y>_<utc>_a<attempt>.log, done/<Y>, failed/<Y>,
# seasons.list, lock/ (the running runner's pid), lock.takeover (briefly, while a launch replaces a dead
# runner's lock), child (the current CMD's pid and run id: a season's processes inherit SDV_RUN_ID=<run id>
# unless one clears its environment, e.g. env -i or sudo), STOP (the --stop request),
# launch.sh (the full command with absolute paths: rerun it to resume after a crash, stop or reboot).
# Before starting (in the foreground, so a detached launch shows it) and after a failed season it checks
# DIR: tracked changes refuse the start, and changed or untracked files whose first or last 4 KB is all
# NUL (what a host crash leaves) stop the run with their list.
# EXIT=0 all done, 1 a season failed or DIR is dirty, 2 bad usage, 3 NUL-filled files or no git status,
# 4 stopped by --stop, 130 interrupted.
set -uo pipefail

name="" cwd="" seasons="" from="" to="" detach=0 retries=1 keep=0 fresh=0 dirty=0 action=run
pat='rc=139|Segmentation fault|0xC0000142|fork: retry|handle is invalid'
root=${SDV_RUN_STATE:-$HOME/.sdv-runs}
die() { echo "season_runner: $*" >&2; exit 2; }
need() { [ $# -ge 2 ] || die "$1 needs a value"; }
while [ $# -gt 0 ]; do
  case "$1" in
    --name|--cwd|--seasons|--from|--to|--retries|--crash-pat|--state) need "$@" ;;
  esac
  case "$1" in
    --name) name=$2; shift 2 ;;
    --cwd) cwd=$2; shift 2 ;;
    --seasons) seasons=$2; shift 2 ;;
    --from) from=$2; shift 2 ;;
    --to) to=$2; shift 2 ;;
    --detach) detach=1; shift ;;
    --retries) retries=$2; shift 2 ;;
    --crash-pat) pat=$2; shift 2 ;;
    --keep-going) keep=1; shift ;;
    --fresh) fresh=1; shift ;;
    --allow-dirty) dirty=1; shift ;;
    --state) root=$2; shift 2 ;;
    --status) action=status; shift ;;
    --stop) action=stop; shift ;;
    --) shift; break ;;
    *) die "unknown option $1 (see the header of $0)" ;;
  esac
done
cmd="$*"   # one string; several words are joined with spaces, so quote a command that has its own quoting
[ -n "$name" ] || die "--name is required"
[[ "$retries" =~ ^[0-9]+$ ]] || die "--retries wants a number"
mkdir -p "$root" && root=$(cd "$root" && pwd) || die "cannot use --state $root"
S="$root/$name"
self="$(cd "$(dirname "$0")" && pwd)/$(basename "$0")"

runner_pid() { cat "$S/lock/pid" 2>/dev/null; }
alive() {  # the lock's pid is a live season_runner (a pid reused after a reboot is not)
  local p; p=$(runner_pid) && [ -n "$p" ] && kill -0 "$p" 2>/dev/null || return 1
  [ -r "/proc/$p/cmdline" ] || return 0
  tr '\0' ' ' < "/proc/$p/cmdline" | grep -q season_runner
}
hard_stop_hint() {  # kill the runner, never the season alone: a killed season can exit 0 and be marked done
  echo "hard stop: kill $(runner_pid)   (the runner kills the current season's process tree, logs EXIT=130)"
}
# A season's processes carry the SDV_RUN_ID they inherit: it survives exec, timeout/setsid regrouping and
# the runner's death, and a pid reused by another program lacks it. (Not the start time, which an exec
# changes on MSYS, nor the process group, which timeout changes.) A stop kills every marked process; a
# resume is refused only while the season's own pid is alive and marked, since helpers a season started
# (git's credential-cache daemon, gpg-agent) carry the id too and may outlive it: those get a warning.
marked_pids() { [ -n "$1" ] || return 0; grep -lazxF "SDV_RUN_ID=$1" /proc/[0-9]*/environ 2>/dev/null | sed 's#^/proc/\([0-9]*\)/environ$#\1#'; }
child_pid() { awk '{print $1}' "$S/child" 2>/dev/null; }
child_alive() {  # the season of a runner that was hard-killed still runs (a record without a run id: pid alone)
  local c id; read -r c id < "$S/child" 2>/dev/null && [ -n "$c" ] && kill -0 "$c" 2>/dev/null || return 1
  case "$id" in *.*) grep -qazxF "SDV_RUN_ID=$id" "/proc/$c/environ" 2>/dev/null || [ ! -r "/proc/$c/environ" ] ;; esac
}

if [ "$action" = stop ]; then
  alive || { echo "$name is not running"; exit 0; }
  touch "$S/STOP"
  if grep -qx all "$S/seasons.list" 2>/dev/null; then
    echo "$name runs one unit (all): STOP takes effect only when it ends"; hard_stop_hint
  else echo "$name stops after its current season (pid $(runner_pid))"; fi
  exit 0
fi
if [ "$action" = status ]; then
  [ -d "$S" ] || { echo "$name: no state at $S"; exit 1; }
  if alive; then echo "$name: running, pid $(runner_pid), season pid $(child_pid)"; hard_stop_hint
  elif child_alive; then echo "$name: runner gone, but its season pid $(child_pid) still runs; stop it before resuming"
  else echo "$name: not running"; fi
  pend=""; for y in $(cat "$S/seasons.list" 2>/dev/null); do
    [ -e "$S/done/$y" ] || [ -e "$S/failed/$y" ] || pend="$pend $y"; done
  echo "done:   $(ls "$S/done" 2>/dev/null | sort -r | tr '\n' ' ')"
  echo "failed: $(ls "$S/failed" 2>/dev/null | sort -r | tr '\n' ' ')"
  echo "pending:$pend"
  echo "resume: bash '$S/launch.sh'"
  echo "log:    $S/run.log"; tail -n 3 "$S/run.log" 2>/dev/null; exit 0
fi

[ -n "$cwd" ] && [ -d "$cwd" ] || die "--cwd must be an existing directory"
cwd=$(cd "$cwd" && pwd)
[ -n "$cmd" ] || die "give the per-season command after --"
if [ -n "$from$to" ]; then
  [ -n "$from" ] && [ -n "$to" ] || die "give both --from and --to"
  if [ "$from" -ge "$to" ]; then seasons=$(seq "$from" -1 "$to"); else seasons=$(seq "$from" "$to"); fi
fi
case "$cmd" in
  *"{Y}"*) [ -n "$seasons" ] || die "the command has {Y}: give --seasons or --from/--to" ;;
  *) [ -z "$seasons" ] || die "the command must contain {Y}"; seasons=all ;;  # one unit: a script that resumes itself
esac
seasons=$(echo $seasons)
alive && die "$name is already running (pid $(runner_pid)); never start a second one"

log() { echo "$(date -u +%FT%TZ) $*"; }
nulscan() {  # changed + untracked files under the repo whose first or last 4 KB is all NUL; 3 if git fails
  local top f p n k
  top=$(git -C "$cwd" rev-parse --show-toplevel 2>/dev/null) || return 3
  git -C "$cwd" status --porcelain >/dev/null 2>&1 || return 3
  # piped, not captured (a bash variable cannot hold -z's NULs); one perl for every file, since a process per
  # file takes minutes on Windows. Ignored files are not scanned; .tar is skipped (it pads its tail with zeros).
  git -C "$cwd" status --porcelain -z --untracked-files=all | TOP="$top" perl -0ne '
    chomp; next unless s/^.. //; next if /\.tar$/;
    my $p = "$ENV{TOP}/$_"; next unless -f $p; my $n = -s _; next unless $n;
    open(my $f, "<:raw", $p) or next; read($f, my $h, $n < 4096 ? $n : 4096);
    my $bad = $h !~ /[^\0]/;
    if (!$bad && $n > 4096) { seek($f, -4096, 2); read($f, my $t, 4096); $bad = $t !~ /[^\0]/ }
    print "$_\n" if $bad;'
  return "${PIPESTATUS[0]}"
}
check_tree() {  # 0 ok, 1 dirty, 3 NUL-filled files or no git status; says why
  local z rc
  z=$(nulscan); rc=$?
  if [ "$rc" -ne 0 ]; then log "STOP: cannot read git status in $cwd"; return 3; fi
  if [ -n "$z" ]; then
    log "STOP: NUL-filled files in $cwd (a host crash). Restore them (git checkout -- <tracked>; untracked: from their release asset), then resume:"
    echo "$z" | sed 's/^/  /'; return 3
  fi
  if [ "$dirty" = 0 ] && [ -n "$(git -C "$cwd" status --porcelain --untracked-files=no)" ]; then
    log "REFUSING: $cwd has tracked changes. After a crashed season restore its partial outputs"
    log "  (git -C '$cwd' checkout -- <files>), or pass --allow-dirty if the command expects them."
    return 1
  fi
}

mkdir -p "$S/done" "$S/failed" "$S/seasons"
[ "$fresh" = 1 ] && rm -f "$S/done/"* "$S/failed/"*
rm -f "$S/STOP"
echo "$seasons" | tr ' ' '\n' > "$S/seasons.list"
# launch.sh: the run with absolute paths and no --detach/--fresh, so rerunning it resumes from anywhere. It
# runs a copy of this script kept with the state, so a plugin update (a new cache path) cannot break it.
[ "$self" = "$S/season_runner.sh" ] || cp "$self" "$S/season_runner.sh"
{ echo '#!/usr/bin/env bash'
  printf 'exec bash %q --name %q --state %q --cwd %q' "$S/season_runner.sh" "$name" "$root" "$cwd"
  [ "$seasons" = all ] || printf ' --seasons %q' "$seasons"
  printf ' --retries %q --crash-pat %q "$@"' "$retries" "$pat"   # bash launch.sh --detach resumes detached
  [ "$keep" = 1 ] && printf ' --keep-going'
  [ "$dirty" = 1 ] && printf ' --allow-dirty'
  printf ' -- %q </dev/null\n' "$cmd"; } > "$S/launch.sh"

if [ "$detach" = 1 ]; then
  check_tree; rc=$?; [ "$rc" -eq 0 ] || exit "$rc"   # shown here, not only in a hidden console's run.log
  : >> "$S/run.log"
  if command -v cygpath >/dev/null 2>&1; then
    gb="$(cygpath -w /)bin\\bash.exe"; [ -f "$(cygpath -u "$gb")" ] || gb=$(cygpath -w "$BASH")
    powershell.exe -NoProfile -Command "Start-Process -WindowStyle Hidden -FilePath '$gb' -ArgumentList '\"$(cygpath -m "$S/launch.sh")\"'" \
      || die "Start-Process failed"
    echo "started $name detached (own console)"
    echo "watch (pwsh): Get-Content -Path '$(cygpath -w "$S/run.log")' -Tail 5 -Wait"
  else
    setsid nohup bash "$S/launch.sh" >/dev/null 2>&1 </dev/null &
    echo "started $name detached (setsid)"
  fi
  echo "watch (bash): tail -f '$S/run.log'"
  echo "status:       bash '$S/season_runner.sh' --name $name --state '$root' --status"
  echo "stop:         bash '$S/season_runner.sh' --name $name --state '$root' --stop"
  echo "resume:       bash '$S/launch.sh'   (after a crash, stop or reboot; done seasons are skipped)"
  exit 0
fi

# the lock: mkdir is atomic, so two quick launches cannot both run; a dead runner's lock is taken over
if ! mkdir "$S/lock" 2>/dev/null; then
  alive && die "$name is already running (pid $(runner_pid)); never start a second one"
  [ -f "$S/lock/pid" ] || die "$name: another launch is taking the lock (if none is, remove $S/lock)"
  child_alive && die "$name: its runner died but its season still runs (see --status); stop it first"
  # one takeover at a time, re-checked under it: another launch may have replaced the stale lock already.
  # A takeover takes milliseconds, so a lock.takeover older than a minute was left by a killed launch.
  find "$S" -maxdepth 1 -name lock.takeover -mmin +1 -exec rmdir {} + 2>/dev/null
  mkdir "$S/lock.takeover" 2>/dev/null || die "$name: another launch is taking over the stale lock (if none is, remove $S/lock.takeover)"
  { [ -f "$S/lock/pid" ] && ! alive && ! child_alive; } && rm -rf "$S/lock"
  if ! mkdir "$S/lock" 2>/dev/null; then rmdir "$S/lock.takeover"; die "$name: another launch took the lock just now"; fi
  echo $$ > "$S/lock/pid"; rmdir "$S/lock.takeover"
fi
echo $$ > "$S/lock/pid"
stray=$(marked_pids "$(awk '{print $2}' "$S/child" 2>/dev/null)" | tr '\n' ' ')  # left by a hard-killed runner
term=0; [ -t 1 ] && term=1; exec 3>&1   # a terminal also gets each season's own output (scrapes need it live)
exec > >(tee -a "$S/run.log") 2>&1 </dev/null
teepid=$!
child="" follow=""
runid="$name.$$.$RANDOM$RANDOM"
killtree() {  # a process tree, signal $2 (default TERM); Windows: taskkill /F /T on its Windows pid
  local sig=${2:-TERM} c
  if [ -r "/proc/$1/winpid" ] && command -v taskkill >/dev/null 2>&1; then
    taskkill //F //T //PID "$(cat "/proc/$1/winpid")" >/dev/null 2>&1
  else
    for c in $(ps -o pid= --ppid "$1" 2>/dev/null); do killtree "$c" "$sig"; done; kill "-$sig" "$1" 2>/dev/null
  fi
}
left() { [ -n "$child" ] && kill -0 "$child" 2>/dev/null && echo "$child"; marked_pids "$runid"; }  # still alive
held=0
stop_child() {  # kill every process of the season and confirm they are gone before the lock is given up
  [ -n "$(left)" ] || return 0  # also between seasons: a finished season's leftovers
  local i p; for p in $(left); do killtree "$p"; done
  for i in 1 2 3 4 5 6 7 8 9 10; do [ -z "$(left)" ] && return 0; sleep 1; done
  for p in $(left); do killtree "$p" KILL; done; sleep 1; [ -z "$(left)" ] && return 0
  held=1; log "season pids $(left | tr '\n' ' ')did not stop; the lock and $S/child stay, so no resume starts over them"
}
finish() {  # close our side of tee and wait for it, so run.log is complete when we exit
  [ "$held" = 1 ] || rm -rf "$S/lock" "$S/child"; echo "EXIT=$1"; exec >&- 2>&-; wait "$teepid" 2>/dev/null; exit "$1"
}
trap '[ -n "$follow" ] && kill "$follow" 2>/dev/null; stop_child; log "interrupted"; finish 130' INT TERM

todo=""; for y in $seasons; do [ -e "$S/done/$y" ] || todo="$todo $y"; done
log "start $name pid $$ in $cwd; seasons to run:${todo:- none}; done already: $(ls "$S/done" | sort -r | tr '\n' ' ')"
log "command: $cmd"
log "resume: bash '$S/launch.sh'"
[ -z "$stray" ] || log "warning: pids $stray from the previous run still carry its run id (helpers such as a credential cache, or leftovers of a hard-killed season)"
check_tree; rc=$?; [ "$rc" -eq 0 ] || finish "$rc"

failed=""
for y in $todo; do
  [ -e "$S/STOP" ] && { log "stop requested; stopping before $y"; rm -f "$S/STOP"; finish 4; }
  c=${cmd//\{Y\}/$y}; try=0
  while :; do
    sl="$S/seasons/${y}_$(date -u +%Y%m%d_%H%M%S)_a$((try + 1)).log"
    log "$y start$([ "$try" -gt 0 ] && echo " (retry $try)") log=$sl"
    ( cd "$cwd" && export SDV_RUN_ID="$runid" && exec bash -c "$c" ) > "$sl" 2>&1 </dev/null &
    child=$!; echo "$child $runid" > "$S/child"
    follow=""; [ "$term" = 1 ] && { tail -n +1 -f "$sl" >&3 2>/dev/null & follow=$!; }
    wait "$child"; rc=$?; child=""
    lo=$(left | tr '\n' ' ')  # a background writer the attempt left behind must not overlap the next attempt or season
    if [ -n "$lo" ]; then
      log "$y left processes running (pids $lo); stopping them"; stop_child
      [ "$held" = 1 ] && { log "they would not stop; not starting another attempt"; finish 1; }
    fi
    [ -n "$follow" ] && { sleep 1; kill "$follow" 2>/dev/null; follow=""; }
    log "$y exit $rc"
    [ "$rc" -eq 0 ] && break
    if [ "$try" -lt "$retries" ] && { [ "$rc" -eq 139 ] || grep -qaE "$pat" "$sl"; }; then
      try=$((try + 1)); log "$y crashed on the host (matched --crash-pat); retry $try of $retries"
      # a dirty tree does not stop a retry: it was clean when the run started, so the changes are this
      # season's own partial output, which the retry rewrites. NUL-filled files still stop it.
      check_tree; r=$?; [ "$r" -ne 3 ] || finish 3
      continue
    fi
    break
  done
  if [ "$rc" -eq 0 ]; then touch "$S/done/$y"; rm -f "$S/failed/$y"; continue; fi
  touch "$S/failed/$y"; failed="$failed $y"
  check_tree; r=$?; [ "$r" -eq 0 ] || { log "not running more seasons on this tree (--keep-going or not)"; finish "$r"; }
  [ "$keep" = 1 ] || { log "stopped after $y failed; fix it, then resume: bash '$S/launch.sh'"; finish 1; }
done
[ -z "$failed" ] && { log "all seasons done"; finish 0; }
log "failed seasons:$failed"; finish 1
