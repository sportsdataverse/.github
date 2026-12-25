#!/usr/bin/env python3
"""Nightly org-wide status snapshot for the SportsDataverse ecosystem.

Writes, under status/:
  ecosystem.json   full machine snapshot (PRs, issues, workflows, releases)
  ecosystem.md     the same as tables, with a doctoc TOC
  summary.json     compact, page-ready view (release tags, producers, packages)
  badges/<repo>/   shields.io endpoint JSON (updated / through / status / wf-*)

Consumed by the chief-of-staff routines (which cannot reach api.github.com),
by sportsdataverse.org/status, and by every README badge in the ecosystem.

Uses `gh api` (GITHUB_TOKEN on Actions; your login locally). Public repos only:
private repos are dropped explicitly, because a local run can see them.
status/producers.json (hand-curated) maps sportsdataverse-data release tags to
the repos that publish them.

A failed API call never becomes committed output (R-SV-13): errors are typed, a
repo that fails is carried forward from the last committed snapshot, and the run
exits non-zero without writing when the hub or more than 10% of repos fail.
"""

from __future__ import annotations

import base64
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path, PurePosixPath

ORG = "sportsdataverse"
EXTRA_REPOS = ["saiemgilani/game-on-paper-app", "BillPetti/baseballr"]
HUB = f"{ORG}/sportsdataverse-data"
STALE_DAYS = 7
MAX_FAILED_SHARE = 0.10
CALL_BUDGET = 800
OUT = Path(os.environ.get("STATUS_DIR", "status"))
NOW = datetime.now(timezone.utc)
CALLS = 0  # every `gh api` invocation, printed at the end (Actions budget ~800)
WARNINGS: list = []  # surfaced in summary.json warnings[] and ecosystem.md

# A season year in an asset file name, never part of a longer digit run
# (20260929, 120255). A span 2025-26 / 2025_26 reads as its END year (2026).
SEASON_RE = re.compile(r"(?<!\d)(19[5-9]\d|20[0-4]\d)(?:[-_](\d\d))?(?!\d)")
FAILING = {"failure", "timed_out", "startup_failure"}
# One-off copies taken before a rebuild (espn_nba_pbp_pre_order_2026-12,
# nfl_model_pbp_backup_rev7_20261027): never updated again, so never stale.
SNAPSHOT_TAG_RE = re.compile(r"_(pre_order|backup)_")
# The sdv-py validation harness keeps one open issue under this label and posts
# each recurrence as a comment, one heading per dataset: "## `cfb_model_pbp` — 16 ERROR
# finding(s)", and since 2026-12-15 "— 5 gating finding(s) (ERROR, or a gated WARN)".
HARNESS_LABEL = "validation:drift"
HARNESS_HEAD_RE = re.compile(r"^##\s+`[^`]+`", re.M)
HARNESS_RE = re.compile(r"^##\s+`([^`]+)`\s+\S+\s+(\d+)\s+(?:ERROR|gating) finding", re.M)
# `- cron: '0 6 * * *'` lines of a workflow file; a commented-out line starts with #
CRON_RE = re.compile(r"^[ \t]*-?[ \t]*cron:[ \t]*[\"']?([^\"'#\n]+?)[\"']?[ \t]*(?:#.*)?$", re.M)
CRON_PARSER_V = 1  # bump when cron_lines changes, so cached files are parsed again
CRON_DOW = {n: i for i, n in enumerate(("SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"))}
CRON_MON = {n: i + 1 for i, n in enumerate("JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split())}
# what the public-only coverage check cannot see; printed with every status line
BLIND_SPOTS = (
    "droplet (sdv-orch) crons and repository_dispatch chains are not read",
    "season rollover (sdv-orch season_expr past season_max) is not checked",
    "sdv-orch schedule_active flags are not checked",
)
COLORS = {
    "passing": "brightgreen",
    "fresh": "brightgreen",
    "idle": "blue",
    "stale": "orange",
    "failing": "red",
    "cancelled": "yellow",
    "unknown": "lightgrey",
    "no runs": "lightgrey",
    "disabled": "lightgrey",
}
TOC_START = "<!-- START doctoc generated TOC please keep comment here to allow auto update -->"
TOC_END = "<!-- END doctoc generated TOC please keep comment here to allow auto update -->"
RELEASE_TAGS_HEADING = "## sportsdataverse-data release tags — freshness"
# All-time CRAN downloads (RStudio mirror) per package; one invalid package name
# makes cranlogs reject the whole query, so only valid R names are sent.
CRANLOGS = "https://cranlogs.r-pkg.org/downloads/total/2012-10-01:last-day/"
R_PKG_RE = re.compile(r"^[A-Za-z][A-Za-z0-9.]*[A-Za-z0-9]$")
CRAN_BADGE = "ecosystem/cran-downloads.json"
# sdv-orch's nightly registry coverage report (sdv_orch.coverage, 08:45 UTC on the droplet),
# served by the Data API: the droplet crons, season rollover and schedule_active this page
# cannot read from GitHub. Older than ORCH_FRESH_H it is not used, and its problems are held.
ORCH_FEED = "https://data.sportsdataverse.org/status/orch-coverage.json"
ORCH_FRESH_H = 36
# sdv-orch's row states, worst first (sdv_orch.coverage.STATES). rollover_gap is advisory
# there: runs follow season_expr and fall back to season_max only when it fails.
ORCH_STATES = ("unknown", "inactive_in_season", "cron_drift", "rollover_gap", "unscored", "on_github", "ok")
# row state -> problem key prefix. orch_cron_drift, not cron_drift: the held rule in
# build_summary reads what follows cron_drift: as a repo name. rollover_gap:<pipeline>
# comes from the row's rollover_gap flag instead (a worse state hides it in `state`).
ORCH_PROBLEMS = {"inactive_in_season": "inactive", "cron_drift": "orch_cron_drift"}
ORCH_KEYS = ("rollover_gap:", "inactive:", "orch_cron_drift:")
ORCH_NAME_RE = re.compile(r"[A-Za-z0-9_.-]{1,64}")  # fullmatch: $ would pass a trailing newline
ORCH_ROW = ("pipeline", "state", "season_now", "season_max", "rollover_gap", "schedule_active", "running", "max_gap_days", "window")
# states the season window decides; the page re-decides them for a pipeline that
# producers.json gives its own window (orch_windows). The rest never read the window.
ORCH_WINDOWED = ("inactive_in_season", "cron_drift", "rollover_gap", "ok")


def warn(msg: str) -> None:
    if msg not in WARNINGS:
        WARNINGS.append(msg)
        print(f"WARN {msg}", file=sys.stderr)


# --- GitHub ------------------------------------------------------------------


class GhError(RuntimeError):
    """An API call that failed (rate limit, 5xx, network, a later page): the answer
    is UNKNOWN, so it must never be written down as 'nothing there'."""


def classify_gh_failure(stderr: str) -> str:
    """'absent' for a genuine 404 / 410, or a 403 that is not a rate limit
    (private, disabled, forbidden); 'error' for everything else."""
    m = re.search(r"HTTP (\d{3})", stderr)
    code = int(m.group(1)) if m else None
    if code in (404, 410):
        return "absent"
    if code == 403 and "rate limit" not in stderr.lower():
        return "absent"
    return "error"


def _gh_once(path: str):
    global CALLS
    CALLS += 1
    cmd = ["gh", "api", "-H", "Accept: application/vnd.github+json", path]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        if classify_gh_failure(r.stderr) == "absent":
            return None
        raise GhError(f"gh api {path}: {r.stderr.strip()[:200]}")
    return json.loads(r.stdout or "null")


# The hub passed 500 releases in December 2026 and the oldest tags (the ESPN play-by-play
# ones) fell off the end of a 5-page read. GitHub serves at most 10,000 releases.
RELEASE_PAGES = 100


def gh(path: str, paginate: bool = False, pages_cap: int = 5):
    """Call `gh api`; None only when the resource is absent (404/410/non-rate-limit
    403); GhError otherwise. Manual pagination (old gh has no --slurp), capped at
    pages_cap pages of 100 with a warning when the cap is hit."""
    if not paginate:
        return _gh_once(path)
    flat: list = []
    sep = "&" if "?" in path else "?"
    for page in range(1, pages_cap + 1):
        data = _gh_once(f"{path}{sep}page={page}")
        if not isinstance(data, list):
            if page == 1 and data is None:
                return None
            raise GhError(f"gh api {path}: page {page} failed after {len(flat)} items")
        flat.extend(data)
        if len(data) < 100:
            return flat
    warn(f"pagination cap reached ({pages_cap} pages) for {path.split('?')[0]}; later items not read")
    return flat


# --- small pure helpers (unit-tested) ---------------------------------------


def iso(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")) if s else None


def age_days(s, now: datetime | None = None):
    d = iso(s)
    return max(0.0, round(((now or NOW) - d).total_seconds() / 86400, 1)) if d else None


def _seasons(names) -> list:
    years = []
    for n in names:
        for m in SEASON_RE.finditer(n):
            y = int(m.group(1))
            if m.group(2) and int(m.group(2)) == (y + 1) % 100:
                y += 1
            years.append(y)
    return years


def max_season(names) -> int | None:
    """Max season year across asset file names (spans read as their end year)."""
    return max(_seasons(names), default=None)


def min_season(names) -> int | None:
    """Min season year across asset file names (spans read as their end year)."""
    return min(_seasons(names), default=None)


def harness_errors(text: str) -> dict:
    """{dataset: gating finding count} from one validation-harness report (issue body or comment).

    Empty when any dataset heading carries no readable count: the harness changed its
    wording, and a partial sum would pass for the whole one."""
    counts = {m.group(1): int(m.group(2)) for m in HARNESS_RE.finditer(text or "")}
    return counts if len(counts) == len(HARNESS_HEAD_RE.findall(text or "")) else {}


def _md(s: str) -> tuple:
    return tuple(int(x) for x in s.split("-"))


def in_season(season: dict, today: date) -> bool:
    """`start`/`end` are inclusive MM-DD; a window with start > end wraps the year."""
    md, start, end = (today.month, today.day), _md(season["start"]), _md(season["end"])
    if start <= end:
        return start <= md <= end
    return md >= start or md <= end


def days_since_season_start(season: dict, today: date) -> int:
    """Days since the most recent occurrence of the window's start date."""
    m, d = _md(season["start"])
    start = date(today.year, m, d)
    if start > today:
        start = date(today.year - 1, m, d)
    return (today - start).days


def cron_lines(text: str) -> list:
    """The schedule crons of one workflow file (no YAML parser: the stdlib has none)."""
    text = (text or "").lstrip("\ufeff").replace("\r\n", "\n")
    return [c.strip() for c in CRON_RE.findall(text)]


def _cron_field(f: str, lo: int, hi: int, names: dict | None = None) -> set | None:
    """Values one cron field allows; None for a bare * (unrestricted)."""
    if f == "*":
        return None
    out: set = set()
    for part in f.split(","):
        rng, _, step = part.partition("/")
        if rng == "*":
            a, b = lo, hi
        else:
            a_s, _, b_s = rng.partition("-")
            names = names or {}
            a = int(names.get(a_s.upper(), a_s))
            b = int(names.get(b_s.upper(), b_s)) if b_s else (hi if step else a)
        if not (lo <= a <= b <= hi):
            raise ValueError(f"cron field {f!r} outside {lo}-{hi}")
        out.update(range(a, b + 1, int(step or 1)))
    return out


def cron_fires_on(expr: str, day: date) -> bool:
    """Does a 5-field cron fire on this (UTC) day? Vixie rule: when day-of-month and
    day-of-week are both restricted (neither starts with *), either may match."""
    f = expr.split()
    if len(f) != 5:
        raise ValueError(f"cron {expr!r} needs 5 fields")
    _cron_field(f[0], 0, 59), _cron_field(f[1], 0, 23)  # time fields: validated, not scored
    months = _cron_field(f[3], 1, 12, CRON_MON)
    dom = _cron_field(f[2], 1, 31)
    dow = _cron_field(f[4], 0, 7, CRON_DOW)
    if months is not None and day.month not in months:
        return False
    dom_ok = dom is None or day.day in dom
    dow_ok = dow is None or (day.weekday() + 1) % 7 in {d % 7 for d in dow}
    if not f[2].startswith("*") and not f[4].startswith("*"):
        return dom_ok or dow_ok
    return dom_ok and dow_ok


def cron_gap(crons: list, season: dict, today: date) -> dict:
    """Longest stretch of the current (or last) season window with no scheduled run:
    season start to first run, run to run, last run to season end -- the age the data
    reaches before the next run can refresh it."""
    start = today - timedelta(days_since_season_start(season, today))
    m, d = _md(season["end"])
    end = date(start.year, m, d)
    if end < start:
        end = date(start.year + 1, m, d)
    days = [start + timedelta(i) for i in range((end - start).days + 1)]
    fires = [x for x in days if any(cron_fires_on(c, x) for c in crons)]
    marks = [start] + fires + [end]
    spans = [((y - x).days, x, y) for x, y in zip(marks, marks[1:])]
    if fires:  # the clock starts at the season start: the eve of the first run is day first - start - 1
        spans[0] = (max(spans[0][0] - 1, 0), spans[0][1], spans[0][2])
    gap, a, b = max(spans)
    return {"max_gap_days": gap, "gap_from": a.isoformat(), "gap_to": b.isoformat(), "run_days": len(fires)}


def producer_cron_window(p: dict, repos: dict, today: date) -> dict:
    """ok | drift | no_public_cron | off_github | unknown, from the public schedule crons
    of the producer's update workflows (a disabled workflow does not fire), scored over
    `public_window` when producers.json gives one, else over the season. drift = a
    stretch of that window longer than stale_after_days with no scheduled run.

    A producer with an `off_github` reason (droplet cron, sdv-orch, a dispatch from its
    raw repo, manual) and no `public_window` reads off_github: its public crons are not
    the whole story, so this check vouches for nothing. Its public gap is still reported
    beside the label, never instead of it. With a `public_window` the public crons are
    held to that part of the season, and a gap there is drift like any other."""
    d = repos.get(p["repo"])
    window = p.get("public_window") or p["season"]
    out = {"state": "unknown", "workflows": [], "off_github": p.get("off_github"), "window": window}
    if d is None or "crons" not in d:  # never read: unknown, never ok
        return out
    off = {w["file"] for w in d["workflows"].values() if is_disabled(w)}
    crons, sources = [], set()
    for path, x in sorted(d["crons"].items()):
        name = PurePosixPath(path).name
        if path in off or name not in p["update_workflows"]:
            continue
        for c in x["crons"]:
            try:
                cron_fires_on(c, today)
            except ValueError as e:
                warn(f"{p['repo']}/{name}: unreadable cron, skipped ({e})")
                continue
            crons.append(c)
            sources.add(name)
    out["workflows"] = sorted(sources)
    if crons:
        out.update(cron_gap(crons, window, today))
    if p.get("off_github") and not p.get("public_window"):
        out["state"] = "off_github"
    elif not crons:
        out["state"] = "no_public_cron"
    else:
        out["state"] = "ok" if out["max_gap_days"] <= p["stale_after_days"] else "drift"
    return out


def drop_private(repos: list) -> list:
    """Nothing private may reach status/: a local run with a user login sees them."""
    return [r for r in repos if not r.get("private") and not r.get("archived") and not r.get("disabled")]


def badge_dirs(full_names) -> dict:
    """{full name: badge directory}. The bare repo name, except that a repo sharing
    it with another gets `<owner>__<name>` unless it is the org's own."""
    names = list(full_names)
    count: dict = {}
    for full in names:
        count[full.split("/")[1]] = count.get(full.split("/")[1], 0) + 1
    out = {}
    for full in names:
        owner, bare = full.split("/")
        if count[bare] > 1 and owner != ORG:
            out[full] = f"{owner}__{bare}"
            warn(f"badge directory collision on '{bare}': {full} uses {out[full]}/")
        else:
            out[full] = bare
    return out


def is_dynamic(path: str | None) -> bool:
    """Dependabot / Copilot 'dynamic' workflows have no file under .github/workflows."""
    return not (path or "").startswith(".github/workflows/")


def is_own_default_run(run: dict, full: str) -> bool:
    """`?branch=main` matches head_branch, so a fork PR from its own main passes it:
    keep only non-PR runs whose head repository is this repo."""
    if run.get("event") in ("pull_request", "pull_request_target"):
        return False
    head = (run.get("head_repository") or {}).get("full_name") or ""
    return head.lower() == full.lower()


def is_disabled(w: dict) -> bool:
    return (w.get("state") or "").startswith("disabled")


def wf_stem(path: str) -> str:
    return PurePosixPath(path).stem


def load_producers(path: Path) -> dict:
    cfg = json.loads(path.read_text(encoding="utf-8"))
    rules = cfg["rules"]
    for i, r in enumerate(rules):
        for earlier in rules[:i]:
            if r["prefix"].startswith(earlier["prefix"]):
                raise SystemExit(
                    f"producers.json: rule '{r['prefix']}' is shadowed by earlier "
                    f"rule '{earlier['prefix']}' (put the more specific prefix first)"
                )
    producer_repos = {p["repo"] for p in cfg["producers"]}
    for r in rules:
        if r["repo"] is not None and r["repo"] not in producer_repos:
            raise SystemExit(f"producers.json: rule '{r['prefix']}' names {r['repo']}, which is not a producer")
    bare_pkgs = {p.split("/")[1] for p in cfg["package_repos"]}
    for p in cfg["producers"]:
        missing = set(p["packages"]) - bare_pkgs
        if missing:
            raise SystemExit(f"producers.json: {p['repo']} packages not in package_repos: {missing}")
        reason = p.get("off_github", "set")
        if not isinstance(reason, str) or not reason.strip():
            raise SystemExit(f"producers.json: {p['repo']} off_github must name what drives it (a non-empty string)")
        pw = p.get("public_window")
        if pw is not None:
            try:
                for k in ("start", "end"):  # a real calendar day (2000 is a leap year)
                    if not isinstance(pw[k], str) or len(pw[k].split("-")) != 2:
                        raise ValueError(pw[k])
                    date(2000, *_md(pw[k]))
            except (TypeError, KeyError, ValueError):
                raise SystemExit(f"producers.json: {p['repo']} public_window needs start and end as MM-DD") from None
        ows = p.get("orch_windows", {})
        if not isinstance(ows, dict):
            raise SystemExit(f"producers.json: {p['repo']} orch_windows must be an object")
        for name, ow in ows.items():
            where = f"producers.json: {p['repo']} orch_windows '{name}'"
            if not ORCH_NAME_RE.fullmatch(name) or not isinstance(ow, dict):
                raise SystemExit(f"{where} must map an sdv-orch pipeline name to an object")
            try:
                for k in ("start", "end"):
                    if not isinstance(ow["season"][k], str) or len(ow["season"][k].split("-")) != 2:
                        raise ValueError(ow["season"][k])
                    date(2001, *_md(ow["season"][k]))  # not a leap year: no 02-29
            except (TypeError, KeyError, ValueError):
                raise SystemExit(f"{where} season needs start and end as MM-DD") from None
            sad = ow.get("stale_after_days")
            if not isinstance(sad, int) or isinstance(sad, bool) or sad < 1:
                raise SystemExit(f"{where} stale_after_days must be a positive integer")
        windows = p.get("tag_windows", [])
        if not isinstance(windows, list):
            raise SystemExit(f"producers.json: {p['repo']} tag_windows must be a list")
        for i, w in enumerate(windows):
            if not isinstance(w, dict):
                raise SystemExit(f"producers.json: {p['repo']} tag_windows entries must be objects")
            where = f"producers.json: {p['repo']} tag_windows '{w.get('prefix')}'"
            if not isinstance(w.get("prefix"), str) or "stale_after_days" not in w:
                raise SystemExit(f"{where} needs a prefix and stale_after_days (a number, or null)")
            days = w["stale_after_days"]
            if days is not None and (isinstance(days, bool) or not isinstance(days, int) or days < 1):
                raise SystemExit(f"{where}: stale_after_days must be a positive integer or null")
            if not isinstance(w.get("current_season", True), bool):
                raise SystemExit(f"{where}: current_season must be true or false")
            if not isinstance(w.get("label", ""), str):
                raise SystemExit(f"{where}: label must be text")
            if "season" in w:
                try:
                    for k in ("start", "end"):
                        if not isinstance(w["season"][k], str) or len(w["season"][k].split("-")) != 2:
                            raise ValueError(w["season"][k])
                        date(2001, *_md(w["season"][k]))  # not a leap year: no 02-29
                except (TypeError, KeyError, ValueError):
                    raise SystemExit(f"{where}: season needs start and end as MM-DD") from None
            owner = match_rule(w["prefix"], rules) if w["prefix"] else {"repo": p["repo"]}
            if (owner or {}).get("repo") != p["repo"]:
                raise SystemExit(f"{where} routes to {(owner or {}).get('repo')}, not to this producer")
            for earlier in windows[:i]:
                if w["prefix"].startswith(earlier["prefix"]):
                    raise SystemExit(f"{where} is shadowed by '{earlier['prefix']}'")
    return cfg


def match_rule(tag: str, rules: list) -> dict | None:
    """First matching prefix wins (load_producers guarantees no shadowing)."""
    for r in rules:
        if tag.startswith(r["prefix"]):
            return r
    return None


def tag_calendar(tag: str, p: dict) -> str:
    """The tag_windows prefix whose own season a tag follows, or "" for the producer's.

    Two leagues in one producer reach a new season on different days: college baseball
    opens in February, MLB in March, so neither can say the other is behind."""
    for w in p.get("tag_windows", []):
        if tag.startswith(w["prefix"]):
            return w["prefix"] if "season" in w else ""
    return ""


def tag_window(tag: str, p: dict) -> dict:
    """{stale_after_days, current_season, season} for one of a producer's tags: the
    first matching tag_windows prefix (an empty prefix covers every tag), else the
    producer's own window. A tag window's optional season (a league with its own calendar
    inside the producer, e.g. college baseball in baseballr-data) replaces the producer's."""
    for w in p.get("tag_windows", []):
        if tag.startswith(w["prefix"]):
            # a null window (annual / on-retrain output) does not track the current season
            current = w.get("current_season", w["stale_after_days"] is not None)
            return {"stale_after_days": w["stale_after_days"], "current_season": current,
                    "season": w.get("season", p["season"])}
    return {"stale_after_days": p["stale_after_days"], "current_season": True, "season": p["season"]}


def league_rows(play: dict, p: dict, today: date, now: datetime) -> list:
    """One row per calendar among a producer's play-level tags, when there are several.

    `play` maps each play-level tag to its hub release (or None). A producer with two
    leagues is stale when either is, so neither can hide behind the other's fresh files.
    Empty for a producer whose play-level tags share one calendar."""
    groups: dict = {}
    for t in play:
        groups.setdefault(tag_calendar(t, p), []).append(t)
    if len(groups) < 2:
        return []
    out = []
    for prefix, tags in groups.items():
        w = next((w for w in p["tag_windows"] if w["prefix"] == prefix), {}) if prefix else {}
        season = w.get("season", p["season"])
        rels = [play[t] for t in tags if play[t]]
        updated_at = max((x["newest_asset_at"] for x in rels if x.get("newest_asset_at")), default=None)
        stale_after = w.get("stale_after_days") or p["stale_after_days"]
        state, age = data_state(updated_at, season, stale_after, today, now)
        out.append({
            "label": w.get("label") or prefix.rstrip("_") or p["label"],
            "tags": tags,
            "season": season,
            "in_season": in_season(season, today),
            "through_season": max((x["max_season"] for x in rels if x.get("max_season")), default=None),
            "updated_at": updated_at,
            "age_days": age,
            "data_state": state,
        })
    return out


def through_text(p: dict) -> str:
    """"2026 season", or "MLB 2026, college 2027" once a producer's leagues differ; "" when unknown."""
    leagues = p.get("leagues") or []
    if len({x["through_season"] for x in leagues}) > 1:
        return ", ".join(f"{x['label']} {x['through_season'] or 'unknown'}" for x in leagues)
    return f"{p['through_season']} season" if p["through_season"] else ""


def tag_state(t: dict, rule: dict | None, p: dict | None, today: date, now: datetime) -> str:
    """empty | snapshot | unwatched | idle | stale | fresh, for one hub tag.

    data_state on the owning producer's season window with the tag's own window:
    the clock starts at the later of the tag's newest asset and the season start, so
    a tag that has not published since the season opened turns stale once its window
    has passed, never on opening day. Unwatched: no producer, no asset date, a null
    window (annual or on-retrain outputs), or a freshness-false tag (another league's
    snapshot on this producer's calendar) without its own tag_windows entry."""
    if not t["assets"]:
        return "empty"
    if SNAPSHOT_TAG_RE.search(t["tag"]):
        return "snapshot"
    if p is None or not t["newest_asset_at"]:
        return "unwatched"
    explicit = any(t["tag"].startswith(w["prefix"]) for w in p.get("tag_windows", []))
    if not (rule or {}).get("freshness", True) and not explicit:
        return "unwatched"
    tw = tag_window(t["tag"], p)
    if tw["stale_after_days"] is None:
        return "unwatched"
    return data_state(t["newest_asset_at"], tw["season"], tw["stale_after_days"], today, now)[0]


def harness_issue(full: str, issue: dict, fetch=None) -> dict:
    """An open validation-harness issue with the gating finding counts of its latest report.

    The harness posts the full report on every recurrence and closes the issue on
    the first clean run, so the newest comment carrying a report is current: the
    last page of comments is read, and the page before it if that holds no report
    (at most two calls). A newest report whose counts can't be read is unreadable; an
    older report never stands in for it. The body counts only when every comment was
    read and none is a report. errors is None when no report can be read, a failed
    call included: never zero, and a failure here never fails the repo."""
    fetch = fetch or gh
    n = issue.get("comments") or 0
    last = (n + 99) // 100
    errors, settled = None, False
    for page in range(last, max(0, last - 2), -1):
        try:
            got = fetch(f"repos/{full}/issues/{issue['number']}/comments?per_page=100&page={page}")
        except (GhError, ValueError) as e:
            got = None
            warn(f"{full}#{issue['number']}: harness comments not read ({str(e)[:120]})")
        if not isinstance(got, list) or not all(isinstance(c, dict) for c in got):
            if got is not None:
                warn(f"{full}#{issue['number']}: harness comments page {page} is not a list of comments")
            settled = True
            break
        # the harness posts as a bot: a person's comment is never the report, whatever it quotes
        posted = [c.get("body") or "" for c in got if (c.get("user") or {}).get("type") != "User"]
        report = next((b for b in reversed(posted) if HARNESS_HEAD_RE.search(b)), None)
        if report is not None:
            errors, settled = harness_errors(report) or None, True
            break
    if not settled and last <= 2:
        errors = harness_errors(issue.get("body")) or None
    return {
        "number": issue["number"],
        "title": issue["title"],
        "url": issue["html_url"],
        "updated_at": issue["updated_at"],
        "errors": errors,
    }


def data_state(updated_at, season: dict, stale_after_days: int, today: date, now: datetime):
    """(state, age_days) for the data alone: fresh | idle | stale | unknown.

    The staleness clock starts at the later of the newest asset and the season's
    start, so opening day does not read stale before the first game has landed."""
    if not updated_at:
        return "unknown", None
    age = age_days(updated_at, now)
    if not in_season(season, today):
        return "idle", age
    if min(age, days_since_season_start(season, today)) > stale_after_days:
        return "stale", age
    return "fresh", age


def producer_state(dstate: str, workflows, updated_at) -> str:
    """failing beats stale beats idle beats fresh (R-SV-8, R-SV-14).

    failing = an update workflow's latest run failed AND that run COMPLETED after
    the newest counted asset. If data landed after the failure, the pipeline is
    evidently delivering, so the data state stands (the workflow's own badge and
    red_workflows still show the failure). A disabled workflow never counts."""
    last_data = iso(updated_at)
    for w in workflows:
        if w.get("conclusion") in FAILING and not is_disabled(w):
            done = iso(w.get("completed_at") or w.get("created_at"))
            if last_data is None or done is None or done > last_data:
                return "failing"
    return dstate


def badge(label: str, message: str, color: str) -> dict:
    return {
        "schemaVersion": 1,
        "label": label,
        "message": message,
        "color": color,
        "namedLogo": "github",
    }


def human_count(n: int) -> str:
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    return f"{n // 1000}k" if n >= 1000 else str(n)


def fetch_json(url: str, headers: dict):
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
        return json.load(r)


def cran_downloads_badge(package_repos, fetch=None) -> dict | None:
    """Combined all-time CRAN downloads of the package repos (repo name = package
    name; non-R names such as sportsdataverse-py are skipped). None when cranlogs
    can't be read, so a failed fetch never publishes a zero."""
    pkgs = sorted({r.split("/")[-1] for r in package_repos if R_PKG_RE.match(r.split("/")[-1])})
    # cranlogs answers 403 to urllib's default "Python-urllib" User-Agent
    ua = {"User-Agent": "sportsdataverse-ecosystem-status (+https://sportsdataverse.org/status)"}
    fetch = fetch or (lambda url: fetch_json(url, ua))
    try:
        total = sum(int(row.get("downloads") or 0) for row in fetch(CRANLOGS + ",".join(pkgs)))
    except Exception as e:  # best-effort: nothing it can raise may abort the page
        warn(f"cranlogs downloads not read: {e}")
        return None
    return {**badge("CRAN downloads", human_count(total), "blue"), "namedLogo": "r"}


def orch_coverage(fetch=None) -> dict | None:
    """sdv-orch's orch-coverage.json, or None (with a warning) when it can't be read or is
    not the schema this reads: the page then keeps the droplet blind spots. Freshness is
    build_summary's call."""
    ua = {"User-Agent": "sportsdataverse-ecosystem-status (+https://sportsdataverse.org/status)"}
    fetch = fetch or (lambda url: fetch_json(url, ua))
    try:
        feed = fetch(ORCH_FEED)
        if feed.get("schema") != 1 or not isinstance(feed.get("pipelines"), list):
            raise ValueError(f"schema {feed.get('schema')!r}")
        # names and states reach the status line and the markdown table: plain tokens only
        if not all(
            isinstance(r, dict)
            and isinstance(r.get("pipeline"), str)
            and ORCH_NAME_RE.fullmatch(r["pipeline"])
            and (r.get("state") is None or isinstance(r["state"], str) and ORCH_NAME_RE.fullmatch(r["state"]))
            for r in feed["pipelines"]
        ):
            raise ValueError("a pipeline row without a plain name or state")
        json.dumps(feed, allow_nan=False)  # NaN/Infinity parse, but would break summary.json readers
        if iso(feed["generated_at"]).tzinfo is None:
            raise ValueError("generated_at without a time zone")
    except Exception as e:  # best-effort: nothing it can raise may abort the page
        warn(f"orch-coverage feed not read: {e}")
        return None
    return feed


def orch_rejudge(row: dict, ow: dict, today: date) -> dict:
    """A feed row re-scored against the pipeline's own window from producers.json
    `orch_windows` (sdv-orch scores every pipeline of a producer on the producer's season):
    the same crons sdv-orch scored (the Prefect crons when the schedule is active, plus the
    droplet crontab's), the same cron_gap and the same state order as sdv_orch.coverage.score.
    `today` is the day sdv-orch scored the feed. States the window does not decide are kept;
    so is a row whose `crons` or `crontab_crons` is missing or not a list of strings (a broken
    feed is the feed's problem: never this page's crash, and never a made-up gap)."""
    if row.get("state") not in ORCH_WINDOWED:
        return row
    prefect, crontab = row.get("crons"), row.get("crontab_crons")
    if not isinstance(prefect, list) or not isinstance(crontab, list):
        return row
    crons = [*(prefect if row.get("schedule_active") else []), *crontab]
    if not all(isinstance(c, str) for c in crons):
        return row
    scored = []
    for c in crons:
        try:
            cron_fires_on(c, today)
            scored.append(c)
        except ValueError:
            pass  # unreadable: sdv-orch counts it as running, not scored
    gap = cron_gap(scored, ow["season"], today)
    r = {**row, "in_season": in_season(ow["season"], today), "window": ow["season"]}
    r.update({k: gap[k] for k in ("max_gap_days", "gap_from", "gap_to")})
    if r["in_season"] and not r.get("running"):
        r["state"] = "inactive_in_season"
    elif r["max_gap_days"] > ow["stale_after_days"]:
        r["state"] = "cron_drift"
    elif r.get("rollover_gap") and r.get("running"):
        r["state"] = "rollover_gap"
    else:
        r["state"] = "ok"
    return r


def wf_badge(wf: dict) -> dict:
    c, when = wf.get("conclusion"), (wf.get("created_at") or "")[:10]
    if is_disabled(wf):
        return badge(wf["name"], f"disabled · {when}" if when else "disabled", COLORS["disabled"])
    if not c:
        return badge(wf["name"], "no runs", COLORS["no runs"])
    if c == "success":
        word = "passing"
    elif c in FAILING:
        word = "failing"
    else:
        word = c  # cancelled / skipped / neutral / action_required / stale
    return badge(wf["name"], f"{word} · {when}", COLORS.get(word, "lightgrey"))


def producer_badges(p: dict) -> dict:
    """{key: badge} for updated / through / status of one summary producer."""
    ds = p["data_state"]
    updated = (
        badge("data updated", p["updated_at"][:10], COLORS[ds])
        if p["updated_at"]
        else badge("data updated", "unknown", COLORS["unknown"])
    )
    through = (
        badge("through", through_text(p), "blue")
        if p["through_season"]
        else badge("through", "unknown", COLORS["unknown"])
    )
    late = [x for x in p.get("leagues") or [] if x["data_state"] == "stale"]
    stale = (
        ", ".join(f"{x['label']} stale {int(x['age_days'] or 0)}d" for x in late)
        or f"stale {int(p['age_days'] or 0)}d"
    )
    msg = {
        "fresh": "fresh",
        "idle": "idle (off-season)",
        "stale": stale,
        "failing": "failing",
        "unknown": "unknown",
    }[p["state"]]
    return {
        "updated": updated,
        "through": through,
        "status": badge("pipeline", msg, COLORS[p["state"]]),
    }


# --- snapshot -----------------------------------------------------------------


def list_repos() -> list:
    repos = gh(f"orgs/{ORG}/repos?per_page=100&type=all", paginate=True, pages_cap=3) or []
    for full in EXTRA_REPOS:
        r = gh(f"repos/{full}")
        if r:
            repos.append(r)
    return drop_private(repos)


def _run_entry(run: dict, name: str | None = None) -> dict:
    return {
        "name": name or run["name"],
        "file": run["path"],
        "run_id": run.get("id"),
        "conclusion": run["conclusion"],
        "created_at": run["created_at"],
        "completed_at": run.get("updated_at"),
        "age_days": age_days(run["created_at"]),
        "url": run["html_url"],
        "event": run.get("event"),
    }


def snapshot_workflows(full: str, default: str, backfill: bool) -> dict:
    """{display key: workflow} for every non-dynamic workflow of the repo.

    Latest completed default-branch run per workflow FILE from a 100-run window;
    for producer / raw / package repos, a workflow with no run in the window gets
    one extra call for its own latest runs."""
    runs = gh(f"repos/{full}/actions/runs?branch={default}&per_page=100") or {}
    by_file: dict = {}
    for run in runs.get("workflow_runs", []):  # newest-first
        if run.get("status") != "completed" or is_dynamic(run.get("path")) or not is_own_default_run(run, full):
            continue
        by_file.setdefault(run["path"], _run_entry(run))
    listed = gh(f"repos/{full}/actions/workflows?per_page=100")
    if listed is None:  # Actions disabled / absent: what the runs show is all we know
        wfs = [{"path": p, "name": e["name"], "state": None} for p, e in by_file.items()]
    else:
        wfs = [w for w in listed.get("workflows", []) if w.get("state") != "deleted"]
    out: dict = {}
    for w in sorted(wfs, key=lambda w: w["path"]):
        path = w["path"]
        if is_dynamic(path):
            continue
        entry = by_file.get(path)
        if entry:
            entry = {**entry, "name": w["name"]}
        elif backfill and w.get("id") and wf_stem(path) != "orphan_scripts":
            # No status= filter: GitHub serves it from a stale index (daily_wbb.yml's
            # newest "completed" run came back from April while September runs existed).
            one = gh(f"repos/{full}/actions/workflows/{w['id']}/runs?branch={default}&per_page=10") or {}
            got = [
                x
                for x in one.get("workflow_runs") or []
                if x.get("status") == "completed" and is_own_default_run(x, full)
            ]
            entry = _run_entry(got[0], w["name"]) if got else None
        if entry is None:
            entry = {
                "name": w["name"],
                "file": path,
                "run_id": None,
                "conclusion": None,
                "created_at": None,
                "completed_at": None,
                "age_days": None,
                "url": f"https://github.com/{full}/actions/workflows/{PurePosixPath(path).name}",
                "event": None,
            }
        entry["state"] = w.get("state")
        key = entry["name"] if entry["name"] not in out else path
        out[key] = entry
    return out


RUN_ID_RE = re.compile(r"/actions/runs/(\d+)")


def keep_latest_runs(full: str, workflows: dict, prev_workflows: dict, fetch_run=None) -> dict:
    """Never let a workflow's latest run move backwards versus the last snapshot.

    GitHub's runs listing intermittently serves a stale replica (observed: the same
    call returned 375 runs ending 08-24, then 513 ending 09-30), which would flip a
    badge to an old conclusion for a night. Matched by workflow file; the earlier
    run is pinned only if it still exists (one actions/runs/{id} call)."""
    fetch_run = fetch_run or (lambda rid: gh(f"repos/{full}/actions/runs/{rid}"))
    prev_by_file = {w.get("file"): w for w in prev_workflows.values() if w.get("file")}
    out = {}
    for key, w in workflows.items():
        old = prev_by_file.get(w["file"])
        if old and old.get("created_at") and old["created_at"] > (w.get("created_at") or ""):
            rid = old.get("run_id")
            if rid is None:
                m = RUN_ID_RE.search(old.get("url") or "")
                rid = int(m.group(1)) if m else None
            run = fetch_run(rid) if rid else None
            if run and run.get("status") == "completed":
                w = {**_run_entry(run, w["name"]), "state": w.get("state")}
        out[key] = w
    return out


def snapshot_repo(r: dict, backfill: bool = False, prev: dict | None = None) -> dict:
    full, default = r["full_name"], r.get("default_branch", "main")
    out: dict = {
        "full_name": full,
        "private": r.get("private", False),
        "default_branch": default,
        "pushed_at": r.get("pushed_at"),
        "pushed_age_days": age_days(r.get("pushed_at")),
        "open_prs": [],
        "open_issues": 0,
        "stale_unassigned_issues": [],
        "workflows": {},
        "red_workflows": [],
        "releases": {},
    }
    for p in gh(f"repos/{full}/pulls?state=open&per_page=100") or []:
        out["open_prs"].append(
            {
                "number": p["number"],
                "title": p["title"],
                "author": p["user"]["login"],
                "draft": p.get("draft", False),
                "updated_at": p["updated_at"],
                "age_days": age_days(p["created_at"]),
                "idle_days": age_days(p["updated_at"]),
                "url": p["html_url"],
            }
        )
    issues = [
        i
        for i in (gh(f"repos/{full}/issues?state=open&per_page=100", paginate=True, pages_cap=3) or [])
        if "pull_request" not in i
    ]
    out["open_issues"] = len(issues)
    labeled = [i for i in issues if HARNESS_LABEL in {lb.get("name") for lb in i.get("labels") or []}]
    labeled.sort(key=lambda i: i.get("created_at") or "", reverse=True)
    if len(labeled) > 1:  # the harness reports on the newest; older ones are frozen
        warn(f"{full}: {len(labeled)} open {HARNESS_LABEL} issues; counting only #{labeled[0]['number']}")
    out["harness_issues"] = [harness_issue(full, i) for i in labeled[:1]]
    cutoff = NOW - timedelta(days=STALE_DAYS)
    out["stale_unassigned_issues"] = [
        {
            "number": i["number"],
            "title": i["title"],
            "idle_days": age_days(i["updated_at"]),
            "url": i["html_url"],
        }
        for i in issues
        if not i.get("assignees") and iso(i["updated_at"]) < cutoff
    ][:25]
    out["workflows"] = keep_latest_runs(
        full, snapshot_workflows(full, default, backfill), (prev or {}).get("workflows", {})
    )
    out["red_workflows"] = [
        n
        for n, w in out["workflows"].items()
        if w["conclusion"] not in ("success", "skipped", None) and not is_disabled(w)
    ]
    rels = [
        rel
        for rel in gh(f"repos/{full}/releases?per_page=100", paginate=True, pages_cap=RELEASE_PAGES) or []
        if not rel.get("draft")  # a local run with the owner's token sees drafts
    ]
    newest_asset = None
    for rel in rels:
        assets = rel.get("assets", [])
        mx = max((a["updated_at"] for a in assets), default=None)
        if mx and (newest_asset is None or mx > newest_asset):
            newest_asset = mx
        out["releases"][rel["tag_name"]] = {
            "published_at": rel.get("published_at"),
            "assets": len(assets),
            "asset_bytes": sum(a.get("size", 0) for a in assets),
            "newest_asset_at": mx,
            "max_season": max_season(a["name"] for a in assets),
            "min_season": min_season(a["name"] for a in assets),
        }
    out["latest_release_tag"] = rels[0]["tag_name"] if rels else None
    out["newest_asset_at"] = newest_asset
    out["newest_asset_age_days"] = age_days(newest_asset)
    return out


def collect(repos: list, backfill: set, prev: dict, snapshot=None) -> tuple:
    """({full: snapshot}, [failed full names]). A repo that fails is carried forward
    from the last committed snapshot, so its badges are rebuilt from the last good
    data instead of being deleted; without a previous entry it is left out."""
    snapshot = snapshot or snapshot_repo
    out: dict = {}
    failed: list = []
    for r in repos:
        full = r["full_name"]
        try:
            out[full] = snapshot(r, full in backfill, prev.get(full))
            print(f"  ok {full} ({CALLS} calls)", file=sys.stderr)
        except Exception as e:  # one bad repo must not kill the snapshot
            failed.append(full)
            reason = f"{type(e).__name__}: {str(e)[:160]}"
            old = prev.get(full)
            if old and all(w.get("file") for w in old.get("workflows", {}).values()):
                out[full] = {**old, "carried_forward": True, "carried_forward_reason": reason}
                warn(f"{full} carried forward from the previous snapshot ({reason})")
            else:
                warn(f"{full} failed and has no previous snapshot to carry forward ({reason})")
    return out, failed


def snapshot_crons(full: str, default: str, prev: dict | None, fetch=None, expect: bool = False) -> dict:
    """{workflow path: {sha, crons}} for one repo. One listing call; a file is read
    again only when its blob sha moved, so a quiet night costs one call per repo."""
    fetch = fetch or gh
    listing = fetch(f"repos/{full}/contents/.github/workflows?ref={default}")
    if not isinstance(listing, list):
        if expect:  # the repo has workflows (or had crons): a missing folder is a failed read
            raise GhError(f"repos/{full}/contents/.github/workflows: no listing")
        return {}
    prev = prev or {}
    out = {}
    for x in listing:
        if not x.get("name", "").endswith((".yml", ".yaml")):
            continue
        old = prev.get(x["path"])
        if old and old.get("sha") == x["sha"] and old.get("v") == CRON_PARSER_V:
            out[x["path"]] = old
            continue
        body = fetch(f"repos/{full}/contents/{x['path']}?ref={default}")
        if not isinstance(body, dict) or "content" not in body or body.get("encoding", "base64") != "base64":
            raise GhError(f"repos/{full}/contents/{x['path']}: unreadable file")  # never cached as no crons
        text = base64.b64decode(body["content"] or "").decode("utf-8", "replace")
        out[x["path"]] = {"sha": x["sha"], "v": CRON_PARSER_V, "crons": cron_lines(text)}
    return out


def collect_crons(snap: dict, cfg: dict, prev: dict, fetch=None) -> None:
    """Add `crons` to every producer repo in the snapshot (R-SV-13: a failed
    read keeps last night's crons with a warning; with none, the key stays absent and
    the producer's cron window reads unknown, never ok)."""
    for full in sorted(p["repo"] for p in cfg["producers"]):
        d = snap["repos"].get(full)
        if d is None or d.get("carried_forward"):  # a carried-forward repo keeps its old crons
            continue
        old = (prev.get(full) or {}).get("crons")
        try:
            expect = bool(d.get("workflows"))  # the Actions API says workflows exist
            d["crons"] = snapshot_crons(full, d.get("default_branch", "main"), old, fetch, expect)
        except Exception as e:  # noqa: BLE001 -- one repo must not kill the snapshot
            reason = f"{type(e).__name__}: {str(e)[:160]}"
            if old is not None:
                d["crons"] = old
                warn(f"{full}: workflow crons carried forward ({reason})")
            else:
                warn(f"{full}: workflow crons unreadable ({reason})")


def should_abort(failed: list, total: int) -> str | None:
    """Reason to exit without writing anything, or None."""
    if HUB in failed:
        return f"the hub {HUB} failed"
    if total and len(failed) > MAX_FAILED_SHARE * total:
        return f"{len(failed)} of {total} repos failed (limit {MAX_FAILED_SHARE:.0%})"
    return None


# --- summary --------------------------------------------------------------------

WF_PUBLIC = ("name", "file", "conclusion", "created_at", "completed_at", "event", "url", "state")


def workflow_badge_paths(snap: dict, dirs: dict) -> dict:
    """{(repo, workflow file): path under badges/}. A second workflow of the same
    repo with the same file stem falls back to its full file name."""
    paths: dict = {}
    for full, d in snap["repos"].items():
        taken: set = set()
        for w in sorted(d["workflows"].values(), key=lambda w: w["file"]):
            name = f"wf-{wf_stem(w['file'])}.json"
            if name in taken:
                name = f"wf-{PurePosixPath(w['file']).name}.json"
                warn(f"{full}: two workflows share the stem of {w['file']}; its badge is {name}")
            taken.add(name)
            paths[(full, w["file"])] = f"{dirs[full]}/{name}"
    return paths


def build_summary(
    snap: dict,
    cfg: dict,
    now: datetime,
    dirs: dict | None = None,
    prev_summary: dict | None = None,
    orch: dict | None = None,
) -> dict:
    repos = snap["repos"]
    dirs = dirs or badge_dirs(repos)
    paths = workflow_badge_paths(snap, dirs)
    today = now.date()

    def pub(full: str, w: dict) -> dict:
        return {**{k: w.get(k) for k in WF_PUBLIC}, "badge": paths.get((full, w["file"]))}

    hub = repos.get(HUB, {}).get("releases", {})
    owner = {t: match_rule(t, cfg["rules"]) for t in hub}
    prod_cfg = {p["repo"]: p for p in cfg["producers"]}

    def tag_row(t: str, x: dict) -> dict:
        p = prod_cfg.get((owner[t] or {}).get("repo"))
        row = {
            "tag": t,
            "producer": (owner[t] or {}).get("repo"),
            "assets": x["assets"],
            "newest_asset_at": x["newest_asset_at"],
            "max_season": x.get("max_season"),
            "min_season": x.get("min_season"),
            "age_days": age_days(x["newest_asset_at"], now),
            "stale_after_days": tag_window(t, p)["stale_after_days"] if p else None,
            "current_season": None,  # set per producer below: None = not checked
        }
        row["state"] = tag_state(row, owner[t], p, today, now)
        if row["state"] in ("unwatched", "snapshot"):
            row["stale_after_days"] = None
        return row

    release_tags = sorted(
        (tag_row(t, x) for t, x in hub.items()),
        # R-SV-10: stalest first; empty tags (no assets) are not "stale", so they go last
        key=lambda d: (d["newest_asset_at"] is None, d["newest_asset_at"] or "", d["tag"]),
    )
    rows = {r["tag"]: r for r in release_tags}
    harness = []
    no_baseline: set = set()  # tags whose calendar has no play-level season to compare with
    harness_unreadable = 0  # issues (or carried-forward repos) whose finding counts are unknown
    for full, d in sorted(repos.items()):
        if d.get("carried_forward") and "harness_issues" not in d:
            warn(f"{full}: carried forward from a snapshot without harness issues; its harness findings are unknown")
            harness_unreadable += 1
        for h in d.get("harness_issues", []):
            if not h["errors"]:
                warn(f"{full}#{h['number']}: open {HARNESS_LABEL} issue with no readable finding counts")
                harness_unreadable += 1
            for ds, n in sorted((h["errors"] or {}).items()) or [(None, None)]:
                harness.append(
                    {
                        "repo": full,
                        "issue": h["number"],
                        "url": h["url"],
                        "updated_at": h["updated_at"],
                        "dataset": ds,
                        "errors": n,
                        "producer": (match_rule(ds, cfg["rules"]) or {}).get("repo") if ds else None,
                        "carried_forward": bool(d.get("carried_forward")),  # last good snapshot's counts
                    }
                )
    producers = []
    for p in cfg["producers"]:
        d = repos.get(p["repo"])
        if d is None:  # private, archived or gone: public producers only
            warn(f"producer {p['repo']} is not in the public snapshot")
            continue
        tags = sorted(t for t, r in owner.items() if r and r["repo"] == p["repo"])
        counted = [t for t in tags if owner[t].get("freshness", True)]
        # R-SV-9 / R-SV-12: the play-level tags decide through AND freshness
        play = p.get("through_tags") or counted
        for t in sorted(set(play) - set(tags)):
            warn(f"{p['repo']}: through tag {t} is not one of its release tags")

        def newest(ts):
            return max(
                (hub[t]["newest_asset_at"] for t in ts if (hub.get(t) or {}).get("newest_asset_at")), default=None
            )

        updated_at = newest(play)
        play_seasons = {t: hub[t]["max_season"] for t in play if (hub.get(t) or {}).get("max_season")}
        by_file = {PurePosixPath(w["file"]).name: w for w in d["workflows"].values()}
        wfs = []
        for f in p["update_workflows"]:
            w = by_file.get(f)
            if w is None:
                warn(f"{p['repo']}: update workflow {f} does not exist")
                continue
            wfs.append(pub(p["repo"], w))
        ds, age = data_state(updated_at, p["season"], p["stale_after_days"], today, now)
        leagues = league_rows({t: hub.get(t) for t in play}, p, today, now)
        if leagues:  # the worst league speaks for the producer
            ds = min((x["data_state"] for x in leagues), key=("stale", "fresh", "idle", "unknown").index)
        through = max(play_seasons.values(), default=None)
        reached: dict = {}  # calendar -> the season its own play-level tags have reached
        for t, season in play_seasons.items():
            reached[tag_calendar(t, p)] = max(season, reached.get(tag_calendar(t, p), 0))
        mine = [rows[t] for t in tags]
        for w in p.get("tag_windows", []):
            if not any(t.startswith(w["prefix"]) for t in tags):
                warn(f"{p['repo']}: tag_windows prefix '{w['prefix']}' matches none of its tags")
        # a tag that lacks the season the play-level tags on its own calendar have reached;
        # not checked when that calendar has none, or for freshness-false tags (other
        # leagues' snapshots keep their own seasons)
        for r in mine:
            tag_through = reached.get(tag_calendar(r["tag"], p))
            if (
                r["max_season"]
                and r["state"] not in ("empty", "snapshot")
                and owner[r["tag"]].get("freshness", True)
                and tag_window(r["tag"], p)["current_season"]
            ):
                if tag_through:
                    r["current_season"] = r["max_season"] >= tag_through
                else:
                    no_baseline.add(r["tag"])
        producers.append(
            {
                "repo": p["repo"],
                "label": p["label"],
                "sport": p["sport"],
                "packages": p["packages"],
                "raw_repo": p.get("raw_repo"),
                "schedule": p["schedule"],
                "season": p["season"],
                "stale_after_days": p["stale_after_days"],
                "in_season": in_season(p["season"], today),
                "updated_at": updated_at,
                "any_updated_at": newest(tags),
                "age_days": age,
                "through_season": through,
                "through_tags": p.get("through_tags"),
                # each named play-level tag's own season: mlb_pbp and ncaa_baseball_pbp differ in spring
                "through_by_tag": {t: play_seasons.get(t) for t in p.get("through_tags") or []},
                # one row per calendar when those tags follow more than one, else []
                "leagues": leagues,
                "data_state": ds,
                "state": producer_state(ds, wfs, updated_at),
                "tags": len(tags),
                "tag_names": tags,
                "badge_dir": dirs[p["repo"]],
                "carried_forward": bool(d.get("carried_forward")),
                "workflows": wfs,
                # tag-level problems sit beside state; they never change it
                "stale_tags": [r["tag"] for r in mine if r["state"] == "stale"],
                "empty_tags": [r["tag"] for r in mine if r["state"] == "empty"],
                "season_gap_tags": [r["tag"] for r in mine if r["current_season"] is False],
                "harness_errors": sum(h["errors"] or 0 for h in harness if h["producer"] == p["repo"]),
                "cron_window": producer_cron_window(p, repos, today),
            }
        )
    # sdv-orch's report, when fresh: the droplet side of each producer, beside (never in)
    # cron_window.state, which stays the public-cron check it always was
    orch_age = (now - iso(orch["generated_at"])).total_seconds() if orch else None
    fresh = orch_age is not None and -3600 <= orch_age < ORCH_FRESH_H * 3600  # an hour of clock skew
    rows = orch["pipelines"] if fresh else []
    # a pipeline producers.json gives its own window is re-scored on it, as of the day
    # sdv-orch scored the feed (it is used for up to ORCH_FRESH_H after that)
    own = {(p["repo"], k): w for p in cfg["producers"] for k, w in p.get("orch_windows", {}).items()}
    key = lambda r: (f"{ORG}/{r.get('producer_repo')}", r["pipeline"])  # noqa: E731
    scored_on = iso(orch["generated_at"]).date() if rows else today
    rows = [{**r, "window": None} for r in rows]  # the page's own field, never the feed's
    rows = [orch_rejudge(r, own[key(r)], scored_on) if key(r) in own else r for r in rows]
    for repo, name in sorted(set(own) - {key(r) for r in rows} if rows else ()):
        warn(f"producers.json: {repo} orch_windows '{name}' matches no pipeline in the sdv-orch feed")
    if orch and not fresh:
        warn(
            f"orch-coverage feed generated {orch['generated_at']} is "
            + ("in the future" if orch_age < 0 else f"over {ORCH_FRESH_H} h old")
            + ": not used"
        )
    for p in producers:
        pipes = [r for r in rows if f"{ORG}/{r.get('producer_repo')}" == p["repo"]]
        if pipes:
            p["cron_window"]["orch"] = {
                "state": min((r.get("state") for r in pipes), key=lambda s: ORCH_STATES.index(s) if s in ORCH_STATES else -1),
                "pipelines": [{k: r.get(k) for k in ORCH_ROW} for r in pipes],
            }
    orch_unknown = {r["pipeline"] for r in rows if r.get("state") not in ORCH_STATES or r.get("state") == "unknown"}
    # no season_expr result for a pipeline the droplet's season applies to (not on_github)
    unchecked = sorted(r["pipeline"] for r in rows if r.get("rollover_gap") is None and r.get("state") != "on_github")
    # sdv-orch's advisory rollover: past season_max, running here (sdv_orch.coverage.score)
    rollover = sorted(
        r["pipeline"] for r in rows
        if r.get("rollover_gap") is True and r.get("running") is True and r.get("state") not in ("on_github", "unknown")
    )
    # off-GitHub producers no sdv-orch pipeline publishes: the report says nothing of them
    no_orch = sorted(
        p["repo"].split("/")[-1] for p in producers if p["cron_window"].get("off_github") and "orch" not in p["cron_window"]
    )
    packages = []
    for full in cfg["package_repos"]:
        d = repos.get(full)
        if d is None:
            continue
        tag = d.get("latest_release_tag")
        packages.append(
            {
                "repo": full,
                "latest_release_tag": tag,
                "published_at": d["releases"][tag]["published_at"] if tag else None,
                "badge_dir": dirs[full],
                "workflows": [pub(full, w) for w in d["workflows"].values()],
            }
        )
    red = [{"repo": n, **pub(n, d["workflows"][w])} for n, d in sorted(repos.items()) for w in d["red_workflows"]]
    unmapped = [t["tag"] for t in release_tags if not t["producer"]]
    states: dict = {}
    for p in producers:
        states[p["state"]] = states.get(p["state"], 0) + 1
    cron = {k: [p["repo"] for p in producers if p["cron_window"]["state"] == k] for k in ("drift", "no_public_cron", "off_github", "unknown")}
    problems = sorted(
        [f"stale:{r['tag']}" for r in release_tags if r["state"] == "stale"]
        + [f"empty:{r['tag']}" for r in release_tags if r["state"] == "empty"]
        + [f"season_gap:{r['tag']}" for r in release_tags if r["current_season"] is False]
        + [f"cron_drift:{full}" for full in cron["drift"]]
        + [f"harness:{h['repo']}:{h['dataset']}" for h in harness if h["errors"]]
        + [f"{ORCH_PROBLEMS[r['state']]}:{r['pipeline']}" for r in rows if r.get("state") in ORCH_PROBLEMS]
        + [f"rollover_gap:{x}" for x in rollover]
    )
    declared = [p["repo"] for p in producers if p["cron_window"].get("off_github")]
    before = ((prev_summary or {}).get("coverage") or {}).get("problems")
    # a problem whose source can't be read tonight stays listed: unknown is not cleared
    harness_unknown = {h["repo"] for h in harness if h["errors"] is None} | {
        full for full, d in repos.items() if d.get("carried_forward") and "harness_issues" not in d
    }
    held = [
        k
        for k in before or []
        # a repo missing from tonight's snapshot (failed, nothing to carry forward) is unknown too
        if (k.startswith(("cron_drift:", "harness:")) and k.split(":")[1] not in repos)
        or (k.startswith("cron_drift:") and k.split(":", 1)[1] in cron["unknown"])
        or (k.startswith("harness:") and k.split(":")[1] in harness_unknown)
        # its calendar's play-by-play shows no season tonight, so nothing says the tag caught up
        or (k.startswith("season_gap:") and k.split(":", 1)[1] in no_baseline)
        # no fresh orch report tonight, or a pipeline whose season_expr failed: not cleared
        or (k.startswith(ORCH_KEYS) and (not fresh or k.split(":", 1)[1] in orch_unknown))
    ]
    problems = sorted(set(problems) | set(held))
    new = [] if before is None else sorted(set(problems) - set(before))
    cleared = [] if before is None else sorted(set(before) - set(problems))
    n = {k.split(":")[0]: sum(x.startswith(k.split(":")[0] + ":") for x in problems) for k in ("stale:", "empty:", "season_gap:")}
    if fresh:
        oc = {s: sum(r.get("state") == s for r in rows) for s in ORCH_STATES}
        orch_note = (
            f" · droplet (sdv-orch {orch['generated_at'][:10]}): {len(rollover)} rollover "
            f"gap{'' if len(rollover) == 1 else 's'} · {oc['inactive_in_season']} inactive in season · "
            f"{oc['cron_drift']} droplet cron gap{'' if oc['cron_drift'] == 1 else 's'} · "
            f"{len(orch_unknown)} unknown · not checked: repository_dispatch chains"
            + (f", droplet crons for {', '.join(no_orch)}" if no_orch else "")
            + (f", season rollover for {', '.join(unchecked)}" if unchecked else "")
        )
        blind = (
            ["repository_dispatch chains are not read"]
            + ([f"no sdv-orch pipeline publishes {', '.join(no_orch)}: its off-GitHub runs are not read"] if no_orch else [])
        ) + (
            [f"season rollover is not checked for {', '.join(unchecked)} (no season_expr result)"] if unchecked else []
        )
    else:
        orch_note = " · not checked: droplet crons, season rollover, schedule_active"
        blind = list(BLIND_SPOTS)
    status_line = (
        f"{sum(p['in_season'] for p in producers)}/{len(producers)} producers in season · "
        f"{n['stale']} stale tags · {n['empty']} empty tags · {n['season_gap']} behind the season · "
        f"{len(cron['drift'])} cron gaps · {len(cron['no_public_cron'])} with no public cron · "
        f"{len(declared)} publishing partly or fully off GitHub (not checked) · "
        f"{len(cron['unknown'])} cron windows unknown · "
        f"{sum(h['errors'] or 0 for h in harness)}{'+' if harness_unreadable else ''} harness findings · "
        + (f"{len(new)} new, {len(cleared)} cleared since the last run" if before is not None else "first run, no diff yet")
        + orch_note
    )
    coverage = {
        "status_line": status_line,
        "problems": problems,
        "held_unknown": held,
        "new": new,
        "cleared": cleared,
        "baseline": before is None,
        "cron_drift": cron["drift"],
        "no_public_cron": cron["no_public_cron"],
        "off_github": declared,
        "cron_unknown": cron["unknown"],
        "blind_spots": blind,
        "orch": {"fresh": fresh, "generated_at": (orch or {}).get("generated_at"), "unknown": sorted(orch_unknown)},
    }
    return {
        "generated_at": snap["generated_at"],
        "totals": {
            **snap["totals"],
            "release_tags": len(release_tags),
            "unmapped_tags": len(unmapped),
            "producers": states,
            "stale_tags": len([r for r in release_tags if r["state"] == "stale"]),
            "empty_tags": len([r for r in release_tags if r["state"] == "empty"]),
            "season_gap_tags": len([r for r in release_tags if r["current_season"] is False]),
            "harness_errors": sum(h["errors"] or 0 for h in harness),
            "harness_unreadable": harness_unreadable,
            "cron_drift": len(cron["drift"]),
            "no_public_cron": len(cron["no_public_cron"]),
            "off_github": len(declared),
        },
        "release_tags": release_tags,
        "harness_errors": harness,
        "producers": producers,
        "packages": packages,
        "red_workflows": red,
        "unmapped_tags": unmapped,
        "coverage": coverage,
        "warnings": list(WARNINGS),
    }


# --- badges ---------------------------------------------------------------------


def badge_files(snap: dict, summary: dict, dirs: dict | None = None) -> dict:
    """{relative path under badges/: badge} -- every non-dynamic workflow of every
    repo, plus updated / through / status per producer."""
    dirs = dirs or badge_dirs(snap["repos"])
    paths = workflow_badge_paths(snap, dirs)
    files: dict = {}
    for full, d in snap["repos"].items():
        for w in d["workflows"].values():
            files[paths[(full, w["file"])]] = wf_badge(w)
    for p in summary["producers"]:
        for k, b in producer_badges(p).items():
            files[f"{dirs[p['repo']]}/{k}.json"] = b
    return files


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(obj, indent=1, sort_keys=True, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )


# --- markdown -------------------------------------------------------------------


def _cell(s) -> str:
    return " ".join(str(s if s is not None else "").split()).replace("|", "\\|")


def render_md(snap: dict, summary: dict) -> str:
    repos = snap["repos"]
    bare = lambda full: (full or "").split("/")[-1]  # noqa: E731
    L = [
        "# SportsDataverse ecosystem status",
        "",
        f"_{len(repos)} public repos · generated {snap['generated_at'][:16]}Z by "
        "`.github/workflows/ecosystem-status.yml` · machine-readable twins: "
        "`ecosystem.json`, `summary.json` · badges: `badges/`._",
        "",
        f"**Coverage:** {_cell((summary.get('coverage') or {}).get('status_line'))}",
        "",
        TOC_START,
        TOC_END,
        "",
    ]
    rt = summary["release_tags"]
    L += [
        RELEASE_TAGS_HEADING,
        "",
        f"{len(rt)} tags on `{HUB}`, stalest first (tags with no assets last). "
        "`producer` comes from "
        "`producers.json`; `first season` / `through season` are the oldest / newest season "
        "year in the tag's asset names (SDV end-year convention). `state` is per tag, on the "
        "producer's season window and the tag's `window (d)`: stale (including a tag with nothing "
        "since the season opened, once its window has passed), empty, idle (off-season), snapshot "
        "(a one-off pre-rebuild copy) or unwatched (no producer, a window of null for annual and "
        "on-retrain outputs, or another league's snapshot). "
        "`current season` is no when the tag lacks the season its producer's play-by-play has reached.",
        "",
        "| tag | producer | state | assets | newest asset | age (d) | window (d) | first season | through season | current season |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for t in rt:
        cur = {True: "yes", False: "**no**"}.get(t.get("current_season"), "")
        L.append(
            f"| {t['tag']} | {bare(t['producer'])} | {_cell(t.get('state'))} | {t['assets']} | "
            f"{(t['newest_asset_at'] or 'empty')[:16]} | {_cell(t.get('age_days'))} | "
            f"{_cell(t.get('stale_after_days'))} | {_cell(t.get('min_season'))} | {_cell(t['max_season'])} | {cur} |"
        )
    L += [
        "",
        "## Producers",
        "",
        "One row per repo that publishes to `sportsdataverse-data` (config: "
        "`producers.json`). `data updated` and `through season` follow the play-by-play "
        "tags; `any tag updated` is the newest asset across all of the producer's tags. "
        "`idle` = out of season, never an alarm. The last four columns count tag-level "
        "problems (detail under Tag problems); they sit beside `state` and never change it.",
        "",
        "| repo | state | in season | data updated | any tag updated | through season | update workflows "
        "| stale tags | empty tags | season gaps | harness findings |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for p in summary["producers"]:
        wfs = "<br>".join(
            f"`{w['file'].rsplit('/', 1)[-1]}` "
            + ("disabled" if is_disabled(w) else (w["conclusion"] or "no runs"))
            + f" {(w['created_at'] or '')[:10]}".rstrip()
            for w in p["workflows"]
        )
        L.append(
            f"| [{bare(p['repo'])}](https://github.com/{p['repo']}) | {p['state']} | "
            f"{'yes' if p['in_season'] else 'no'} | {(p['updated_at'] or '')[:10]} | "
            f"{(p['any_updated_at'] or '')[:10]} | {_cell(through_text(p).removesuffix(' season') or None)} | {wfs or '—'} | "
            f"{len(p.get('stale_tags', []))} | {len(p.get('empty_tags', []))} | "
            f"{len(p.get('season_gap_tags', []))} | {p.get('harness_errors', 0)} |"
        )
    problems = [
        (what, t)
        for t in rt
        for what in (
            ["stale"] * (t.get("state") == "stale")
            + ["empty"] * (t.get("state") == "empty")
            + ["behind the current season"] * (t.get("current_season") is False)
        )
    ]
    L += [
        "",
        "## Tag problems",
        "",
        "Stale, empty and behind-the-current-season tags on the hub, and the open "
        f"validation-harness gating findings (`{HARNESS_LABEL}` issues). A fresh producer can hide any of them.",
        "",
        "| problem | tag | producer | newest asset | age (d) | window (d) | through season |",
        "|---|---|---|---|---|---|---|",
    ]
    for what, t in problems:
        L.append(
            f"| {what} | {t['tag']} | {bare(t['producer'])} | {(t['newest_asset_at'] or '')[:10]} | "
            f"{_cell(t.get('age_days'))} | {_cell(t.get('stale_after_days'))} | {_cell(t['max_season'])} |"
        )
    if not problems:
        L.append("| — | none | | | | | |")
    hz = summary.get("harness_errors", [])
    L += [
        "",
        "| harness issue | dataset | findings | producer | updated |",
        "|---|---|---|---|---|",
    ]
    for h in hz:
        L.append(
            f"| [{bare(h['repo'])}#{h['issue']}]({h['url']}) | {_cell(h['dataset'] or 'unreadable')} | "
            f"{_cell('?' if h['errors'] is None else h['errors'])} | {bare(h['producer'])} | "
            f"{(h['updated_at'] or '')[:10]}{' (carried forward)' if h.get('carried_forward') else ''} |"
        )
    if not hz:
        L.append("| — | no open harness issue | | | |")
    if summary["totals"].get("harness_unreadable"):
        L += ["", f"**{summary['totals']['harness_unreadable']} harness report(s) unreadable**: "
              "the finding counts above are a floor, not a total."]
    cov = summary.get("coverage") or {}
    L += [
        "",
        "## Coverage: cron windows vs season",
        "",
        "Public `schedule:` crons of each producer's update workflows, checked over the "
        "current (or last) season window: `longest gap` is the most days the season goes "
        "without a scheduled run. `drift` = a gap longer than the producer's window, so data "
        "cannot stay fresh on schedule alone; `no_public_cron` = nothing scheduled in public; "
        "`off_github` = publishing is driven partly or fully from outside public crons (reason "
        "shown), so this check vouches for nothing there; the public gap is still shown. A "
        "producer whose public crons are held to part of the season has its window shown. "
        "`unknown` = the workflows could not be read. `droplet:` = the worst state in sdv-orch's "
        "nightly report of the pipelines that publish the repo (`inactive_in_season`: nothing runs in "
        "season; `rollover_gap`, advisory: the season is past the registry's `season_max`, so a run "
        "whose `season_expr` fails would fall back to the old season); a pipeline producers.json "
        "gives its own season (`orch_windows`) is re-scored on it here and shows that window. "
        "Blind spots, so green does not overclaim: " + "; ".join(cov.get("blind_spots", [])) + ".",
        "",
        "| producer | in season | cron window | window (d) | longest gap (d) | gap | crons from |",
        "|---|---|---|---|---|---|---|",
    ]
    for p in summary["producers"]:
        cw = p.get("cron_window") or {}
        gap = f"{cw['gap_from']} → {cw['gap_to']}" if cw.get("gap_from") else ""
        scoped = cw.get("window") and cw["window"] != p["season"]
        judged = "".join(
            f" ({_cell(r['pipeline'])} judged {_cell(r['window']['start'])}–{_cell(r['window']['end'])})"
            for r in (cw.get("orch") or {}).get("pipelines", [])
            if r.get("window")
        )
        L.append(
            f"| {bare(p['repo'])} | {'yes' if p['in_season'] else 'no'} | {_cell(cw.get('state'))}"
            f"{' (public ' + cw['window']['start'] + '–' + cw['window']['end'] + ')' if scoped else ''}"
            f"{'<br>droplet: ' + _cell(cw['orch']['state']) + judged if cw.get('orch') else ''} | "
            f"{p['stale_after_days']} | {_cell(cw.get('max_gap_days'))} | {gap} | "
            f"{'<br>'.join(cw.get('workflows', [])) or '—'}"
            f"{'<br>off GitHub: ' + _cell(cw['off_github']) if cw.get('off_github') else ''} |"
        )
    if cov.get("baseline"):
        L += ["", "First run of the coverage diff: no previous problem list to compare with."]
    else:
        L += ["", f"New since the last run: {', '.join(cov.get('new', [])) or 'none'}.",
              "", f"Cleared since the last run: {', '.join(cov.get('cleared', [])) or 'none'}."]
    red = sorted((n, w) for n, d in repos.items() for w in d["red_workflows"])
    L += [
        "",
        "## Red default-branch workflows",
        "",
        "| repo | workflow | conclusion | last run | age (d) |",
        "|---|---|---|---|---|",
    ]
    for n, w in red:
        x = repos[n]["workflows"][w]
        L.append(f"| {n} | {w} | {x['conclusion']} | [run]({x['url']}) | {x['age_days']} |")
    if not red:
        L.append("| — | none red | | | |")
    L += [
        "",
        "## Open PRs (most idle first)",
        "",
        "| repo | PR | author | age (d) | idle (d) | draft |",
        "|---|---|---|---|---|---|",
    ]
    prs = [(n, p) for n, d in repos.items() for p in d["open_prs"]]
    for n, p in sorted(prs, key=lambda t: -(t[1]["idle_days"] or 0)):
        title = p["title"][:70].replace("|", "\\|")
        L.append(
            f"| {n} | [#{p['number']}]({p['url']}) {title} | {p['author']} | {p['age_days']} | {p['idle_days']} | {'y' if p['draft'] else ''} |"
        )
    if not prs:
        L.append("| — | none open | | | | |")
    L += [
        "",
        "## Open issues",
        "",
        f"Stale = unassigned with no update for at least {STALE_DAYS} days.",
        "",
        "| repo | open issues | stale unassigned |",
        "|---|---|---|",
    ]
    for n, d in sorted(repos.items(), key=lambda t: -len(t[1]["stale_unassigned_issues"])):
        if d["open_issues"]:
            L.append(f"| {n} | {d['open_issues']} | {len(d['stale_unassigned_issues'])} |")
    data_repos = {
        n: d
        for n, d in repos.items()
        if d["releases"] and (n.endswith(("-data", "-raw")) or "sportsdataverse-data" in n)
    }
    L += [
        "",
        "## Release-asset freshness (data producers)",
        "",
        "| repo | latest tag | releases | newest asset | age (d) | last push (d) |",
        "|---|---|---|---|---|---|",
    ]
    for n, d in sorted(data_repos.items(), key=lambda t: t[1]["newest_asset_age_days"] or 9e9):
        L.append(
            f"| {n} | {d['latest_release_tag']} | {len(d['releases'])} | {(d['newest_asset_at'] or '')[:16]} | {d['newest_asset_age_days']} | {d['pushed_age_days']} |"
        )
    L += [
        "",
        "## Package repos — latest release",
        "",
        "| repo | latest tag | published | last push (d) |",
        "|---|---|---|---|",
    ]
    for n, d in sorted(repos.items()):
        if d["releases"] and n not in data_repos:
            pub = d["releases"][d["latest_release_tag"]]["published_at"] or ""
            L.append(f"| {n} | {d['latest_release_tag']} | {pub[:10]} | {d['pushed_age_days']} |")
    un = summary["unmapped_tags"]
    L += [
        "",
        "## Unmapped release tags",
        "",
        f"{len(un)} `{HUB}` tags have no producer in `producers.json` (unattributed "
        "on purpose until the publishing code is found; never guessed).",
        "",
    ]
    L += [f"- `{t}`" for t in un] or ["- none"]
    L += ["", "## Warnings", "", "Config and collection problems found by this run.", ""]
    L += [f"- {_cell(w)}" for w in summary.get("warnings", [])] or ["- none"]
    return "\n".join(L) + "\n"


# --- main -----------------------------------------------------------------------


def main() -> int:
    cfg = load_producers(OUT / "producers.json")
    try:  # last committed snapshot: carry-forward source and the floor under runs
        prev = json.loads((OUT / "ecosystem.json").read_text(encoding="utf-8"))["repos"]
    except (OSError, ValueError, KeyError):
        prev = {}
    try:  # last night's problem list: the coverage diff compares against it
        prev_summary = json.loads((OUT / "summary.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        prev_summary = None
    repos = list_repos()  # a GhError here aborts before anything is written
    # producer, raw and package repos: consumer pages link their wf-* badges, and a
    # busy raw repo pushes a weekly workflow out of the 100-run window
    backfill = (
        {p["repo"] for p in cfg["producers"]}
        | {p["raw_repo"] for p in cfg["producers"] if p.get("raw_repo")}
        | set(cfg["package_repos"])
    )
    print(f"{len(repos)} public repos", file=sys.stderr)
    snap = {
        "generated_at": NOW.isoformat(),
        "org": ORG,
        "stale_days": STALE_DAYS,
        "repos": {},
    }
    snap["repos"], failed = collect(repos, backfill, prev)
    reason = should_abort(failed, len(repos))
    if reason:
        print(f"ABORT, nothing written: {reason}; failed: {failed}", file=sys.stderr)
        return 2
    collect_crons(snap, cfg, prev)
    snap["totals"] = {
        "repos": len(snap["repos"]),
        "carried_forward": len([f for f in failed if f in snap["repos"]]),
        "open_prs": sum(len(d["open_prs"]) for d in snap["repos"].values()),
        "red_workflows": sum(len(d["red_workflows"]) for d in snap["repos"].values()),
        "stale_unassigned_issues": sum(len(d["stale_unassigned_issues"]) for d in snap["repos"].values()),
    }
    if CALLS > CALL_BUDGET:
        warn(f"{CALLS} gh api calls exceed the {CALL_BUDGET}-call budget")
    dirs = badge_dirs(snap["repos"])
    summary = build_summary(snap, cfg, NOW, dirs, prev_summary, orch=orch_coverage())
    files = badge_files(snap, summary, dirs)
    cran = cran_downloads_badge(cfg["package_repos"])
    if cran is None:  # badges/ is wiped below: carry last night's number forward
        try:
            cran = json.loads((OUT / "badges" / CRAN_BADGE).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            pass
    if cran:
        files[CRAN_BADGE] = cran
    OUT.mkdir(parents=True, exist_ok=True)
    write_json(OUT / "ecosystem.json", snap)
    write_json(OUT / "summary.json", summary)
    (OUT / "ecosystem.md").write_text(render_md(snap, summary), encoding="utf-8", newline="\n")
    shutil.rmtree(OUT / "badges", ignore_errors=True)  # workflows that vanished lose their badge
    for rel, b in files.items():
        write_json(OUT / "badges" / rel, b)
    print(json.dumps(summary["totals"]), file=sys.stderr)
    print(f"gh api calls: {CALLS}; badge files: {len(files)}; warnings: {len(WARNINGS)}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
