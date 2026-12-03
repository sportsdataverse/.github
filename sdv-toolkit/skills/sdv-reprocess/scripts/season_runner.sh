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
#   --retries N       reruns of a season whose log matches --crash-pat (host crash, not data). Default 1
#   --crash-pat RE    default: rc=139|Segmentation fault|0xC0000142|fork: retry|handle is invalid
#   --keep-going      run the remaining seasons after a failed one (default: stop at the first failure)
#   --fresh           forget the done seasons of this --name first
#   --allow-dirty     start even if DIR has tracked changes (default: refuse)
#   --state DIR       state root. Default ${SDV_RUN_STATE:-$HOME/.sdv-runs}; the run lives in <root>/<name>
#   --status          print done / failed / pending seasons and whether the run is alive, then exit
#   --stop            ask the run to stop after its current season, then exit
#
# State (<root>/<name>/): run.log (ends EXIT=<n>), seasons/<Y>_<utc>.log, done/<Y>, failed/<Y>, pid,
# launch.sh (the exact command, rerun it to resume), STOP (the --stop request).
# Before the first season and after a failed one it scans DIR's changed and untracked files for a head or
# tail of NUL bytes (what a host crash leaves); if any, it stops and lists them instead of building on them.
# EXIT=0 all done, 1 a season failed (or DIR dirty), 3 NUL-filled files, 4 stopped by --stop, 130 interrupted.
set -uo pipefail

name="" cwd="" seasons="" from="" to="" detach=0 retries=1 keep=0 fresh=0 dirty=0 action=run
pat='rc=139|Segmentation fault|0xC0000142|fork: retry|handle is invalid'
root=${SDV_RUN_STATE:-$HOME/.sdv-runs}
argv=("$@")
die() { echo "season_runner: $*" >&2; exit 2; }
while [ $# -gt 0 ]; do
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
cmd="$*"
[ -n "$name" ] || die "--name is required"
S="$root/$name"
alive() { [ -f "$S/pid" ] && kill -0 "$(cat "$S/pid")" 2>/dev/null; }

if [ "$action" = stop ]; then
  alive || { echo "$name is not running"; exit 0; }
  touch "$S/STOP"; echo "$name stops after its current season (pid $(cat "$S/pid"))"; exit 0
fi
if [ "$action" = status ]; then
  [ -d "$S" ] || { echo "$name: no state at $S"; exit 1; }
  if alive; then echo "$name: running, pid $(cat "$S/pid")"; else echo "$name: not running"; fi
  echo "done:   $(ls "$S/done" 2>/dev/null | sort -r | tr '\n' ' ')"
  echo "failed: $(ls "$S/failed" 2>/dev/null | sort -r | tr '\n' ' ')"
  echo "log:    $S/run.log"; tail -n 3 "$S/run.log" 2>/dev/null; exit 0
fi

[ -n "$cwd" ] && [ -d "$cwd" ] || die "--cwd must be an existing directory"
[ -n "$cmd" ] || die "give the per-season command after --"
if [ -n "$from$to" ]; then
  [ -n "$from" ] && [ -n "$to" ] || die "give both --from and --to"
  if [ "$from" -ge "$to" ]; then seasons=$(seq "$from" -1 "$to"); else seasons=$(seq "$from" "$to"); fi
fi
case "$cmd" in
  *"{Y}"*) [ -n "$seasons" ] || die "the command has {Y}: give --seasons or --from/--to" ;;
  *) [ -z "$seasons" ] || die "the command must contain {Y}"; seasons=all ;;  # one unit: a script that resumes itself
esac
alive && die "$name is already running (pid $(cat "$S/pid")); never start a second one"
mkdir -p "$S/done" "$S/failed" "$S/seasons"
[ "$fresh" = 1 ] && rm -f "$S/done/"* "$S/failed/"*
rm -f "$S/STOP"

if [ "$detach" = 1 ]; then
  # launch.sh holds the exact command without --detach/--fresh: rerunning it resumes the run. It runs a
  # copy of this script kept with the state, so a plugin update (a new cache path) cannot break a resume.
  cp "$0" "$S/season_runner.sh"
  keepargs=(); for a in "${argv[@]}"; do case "$a" in --detach|--fresh) ;; *) keepargs+=("$a") ;; esac; done
  { echo '#!/usr/bin/env bash'; printf 'exec bash %q' "$S/season_runner.sh"
    printf ' %q' "${keepargs[@]}"; echo ' </dev/null'; } > "$S/launch.sh"
  : >> "$S/run.log"
  if command -v cygpath >/dev/null 2>&1; then
    gb="$(cygpath -w /)bin\\bash.exe"; [ -f "$(cygpath -u "$gb")" ] || gb=$(cygpath -w "$(command -v bash)")
    powershell.exe -NoProfile -Command "Start-Process -WindowStyle Hidden -FilePath '$gb' -ArgumentList '\"$(cygpath -m "$S/launch.sh")\"'" \
      || die "Start-Process failed"
    wl=$(cygpath -w "$S/run.log")
    echo "started $name detached (own console)"
    echo "watch (pwsh): Get-Content -Path '$wl' -Tail 5 -Wait"
  else
    setsid nohup bash "$S/launch.sh" >/dev/null 2>&1 </dev/null &
    echo "started $name detached (setsid)"
  fi
  echo "watch (bash): tail -f '$S/run.log'"
  echo "status:       bash $0 --name $name --state '$root' --status"
  echo "stop:         bash $0 --name $name --state '$root' --stop"
  echo "resume:       bash '$S/launch.sh'   (after a crash or reboot; done seasons are skipped)"
  exit 0
fi

echo $$ > "$S/pid"
exec >> "$S/run.log" 2>&1 </dev/null
log() { echo "$(date -u +%FT%TZ) $*"; }
finish() { rm -f "$S/pid"; echo "EXIT=$1"; exit "$1"; }
trap 'log "interrupted"; finish 130' INT TERM

nulscan() {  # changed + untracked files in $cwd whose first or last 4 KB is all NUL
  git -C "$cwd" status --porcelain -z 2>/dev/null | tr '\0' '\n' | sed -n 's/^.. //p' | while read -r f; do
    p="$cwd/$f"; [ -f "$p" ] && [ -s "$p" ] || continue
    n=$(wc -c < "$p"); k=$(( n < 4096 ? n : 4096 ))
    if [ -z "$(head -c "$k" "$p" | tr -d '\0')" ] || { [ "$n" -gt 8192 ] && [ -z "$(tail -c 4096 "$p" | tr -d '\0')" ]; }; then
      echo "$f"
    fi
  done
}
guard() {
  local z; z=$(nulscan)
  [ -z "$z" ] && return 0
  log "STOP: NUL-filled files in $cwd (a host crash). Restore them (git checkout -- <tracked>; untracked: from their release asset), then resume:"
  echo "$z" | sed 's/^/  /'; finish 3
}

todo=""; for y in $seasons; do [ -e "$S/done/$y" ] || todo="$todo $y"; done
log "start $name pid $$ in $cwd; seasons to run:${todo:- none}; done already: $(ls "$S/done" | sort -r | tr '\n' ' ')"
log "command: $cmd"
if [ "$dirty" = 0 ] && [ -n "$(git -C "$cwd" status --porcelain --untracked-files=no 2>/dev/null)" ]; then
  log "REFUSING: $cwd has tracked changes (pass --allow-dirty if the command expects them)"; guard; finish 1
fi
guard

failed=""
for y in $todo; do
  [ -e "$S/STOP" ] && { log "stop requested; stopping before $y"; rm -f "$S/STOP"; finish 4; }
  c=${cmd//\{Y\}/$y}; try=0
  while :; do
    sl="$S/seasons/${y}_$(date -u +%Y%m%d_%H%M%S).log"
    log "$y start$([ "$try" -gt 0 ] && echo " (retry $try)") log=$sl"
    ( cd "$cwd" && bash -c "$c" ) > "$sl" 2>&1 </dev/null
    rc=$?; log "$y exit $rc"
    [ "$rc" -eq 0 ] && break
    if [ "$try" -lt "$retries" ] && grep -qaE "$pat" "$sl"; then
      try=$((try + 1)); log "$y crashed on the host (matched --crash-pat); retry $try of $retries"; guard; continue
    fi
    break
  done
  if [ "$rc" -eq 0 ]; then touch "$S/done/$y"; rm -f "$S/failed/$y"; continue; fi
  touch "$S/failed/$y"; failed="$failed $y"; guard
  [ "$keep" = 1 ] || { log "stopped after $y failed; fix it, then resume (done seasons are skipped)"; finish 1; }
done
[ -z "$failed" ] && { log "all seasons done"; finish 0; }
log "failed seasons:$failed"; finish 1
