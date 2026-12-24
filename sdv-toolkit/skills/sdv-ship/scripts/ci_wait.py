#!/usr/bin/env python3
"""Wait on a PR's CI and review bots, then print one verdict.

Owner rules:
  1. Stop waiting on CI --cap after start once every bot review is addressed and
     no job has failed. Any failure ends the wait at once (never capped).
  2. On a package PR (repo not ending -raw/-data), once CodeRabbit or Sourcery
     is rate-limited (or out of budget) and the other has not reviewed the head,
     for more than --bots-limited-after (counted from the run start or the last
     push when only one is limited), two self-review rounds replace them
     (owner rules, 2026-11-26 and 2026-12-03). By default the script stops
     with verdict `self-review-first`. Run the rounds, push their fixes, and rerun
     with --self-reviewed <that head SHA>: Copilot is then never requested, and the
     script waits for CI. A later push needs a new SHA (exit 9 again). --copilot
     never skips the rule and just waits for CI. Only an explicit
     --copilot auto|ask (a PR that gets no self-review) requests a GitHub Copilot
     review when the actor is allowed (saiemgilani, or a login in
     SDV_COPILOT_REVIEWERS), or asks the user otherwise.
  3. Copilot reviews spend the actor's premium credits. Before requesting, read
     them (`copilot_internal/user`); below SDV_COPILOT_MIN_CREDITS (default 500)
     -- or when Copilot already answered this PR with a quota refusal -- stop with
     verdict `self-review`: run a fresh-context self-review and push its fixes.

  4. Never merge onto a red default branch. Before `ready` / `ready-capped` on a PR
     whose base is the default branch (or under --sha), read only that branch's head
     commit. A stacked PR (its base is another branch) is not checked.
     - Counted Actions suites: only those whose workflow run's event is `push`,
       `release` or `merge_group` (from actions/runs?head_sha=, every page): a release
       run builds and ships this very commit, and a merge-queue run tests exactly the
       commit that lands. Every other event is dropped: `schedule`,
       `workflow_dispatch`, `workflow_run`, `repository_dispatch`, and the events whose
       runs land on the default branch's head while being about another PR or issue
       (`pull_request_target`, `issues`, `issue_comment`, `label`,
       `pull_request_review`, ...). That also drops CodeQL default setup (`dynamic`).
       Non-Actions suites (no actions/runs entry) stay.
     - Per check: in each remaining suite, the newest run of each job (a re-run of the
       same workflow run replaces the earlier attempt, whatever its status). The same
       job name in two suites is two checks, and either one can be red.
     - Red: a check run concluded `failure`, `timed_out` or `startup_failure`, or a
       commit status in `failure` or `error`. Pending: a run not completed, or one
       completed as `action_required` (waiting on an approval). Neither: `cancelled`,
       `skipped`, `neutral`, `stale` (retired by GitHub).
     - Gating: let R be the required checks (branch protection `contexts` and
       `checks`, ruleset `required_status_checks`; a repo whose plan has no rulesets
       answers 403 "Upgrade to GitHub Pro", read as none, and any other failed
       rulesets read ends in `error`). A check run counts when its name
       is in R or on this PR's head with a conclusion other than `skipped`; when that
       gives no name at all (a fully path-filtered PR), every remaining check run
       counts. A commit status counts only when it is in R: an unrequired deploy
       status (Vercel's production deploy on main) clears only with a new deploy,
       which needs a merge, so counting it would block every PR.
     - A red one ends in verdict `main-red` (exit 10). It does not wait: rerun once the
       branch is green. A flaky red run is cleared by `gh run rerun --failed <run id>`
       (same suite, so it replaces the red run; the ids are printed); dispatching the
       workflow again adds a new suite and leaves the red one. A pending one is a
       `MAIN PENDING:` note on `ready`. A PR that fixes the red branch passes
       --fixes-main: the verdict stays `ready` / `ready-capped`, with the red checks
       listed as notes.
     - An unreadable actions/runs (a token without actions:read) or rulesets read
       ends in `error`: fail closed.
     - Known limits (fail open): only the head commit is read, so a `[skip ci]` or
       path-filtered head with no checks hides a red parent; a job renamed in the PR
       (a matrix bump) drops the old name; statuses and check runs share one name
       space; a ruleset's `integration_id` is ignored; a red CodeQL default-setup
       (`dynamic`) run on the default branch is dropped with the other events that
       are not `push`, `release` or `merge_group`, and so are a `pull_request` suite
       whose commit reached the default branch by a fast-forward push and
       `deployment_status`, `check_run` and `status` runs.
     - Known limit (blocks): a `release` or tag-`push` publish run that failed for a
       reason other than the code (the version already exists on PyPI), when its job
       name gates (it is required, it is on the PR's head, or the PR is fully
       path-filtered), is not cleared by a rerun; it blocks until a new push to the
       default branch, or the PR passes --fixes-main.

REST only (`gh api`), except this one call, made at most once per head:
`gh pr edit --add-reviewer @copilot` (GraphQL), when the REST Copilot request did
not take. `gh pr checks` / `gh pr view` would burn the shared GraphQL quota.

Usage:
    python3 ci_wait.py owner/repo (--pr N | --sha SHA) [--interval 60s] [--cap 8m]
        [--timeout 60m] [--bots-limited-after 6m] [--bots-grace 6m]
        [--self-reviewed SHA] [--copilot auto|ask|never] [--package | --no-package]
        [--fixes-main]

A push restarts --cap and --bots-grace (CodeRabbit/Sourcery with no review of the
current head count as pending for --bots-grace); --timeout never restarts.

Exit: 0 ready / ready-capped / merged, 1 failed, 2 conflict, 3 timeout, 4 ask-user,
      5 bots-unaddressed, 6 error (including usage errors), 7 closed without merging,
      8 self-review (--copilot auto|ask, but Copilot can't review: run a self-review
        and push its fixes; to wait for CI only, rerun with --copilot never),
      9 self-review-first (run the two self-review rounds, push, rerun with
        --self-reviewed <head SHA>; Copilot is not requested),
      10 main-red (the PR is otherwise ready, but the default branch's head is red;
        don't merge: rerun once it is green, or with --fixes-main if this PR fixes it).
"""

from __future__ import annotations

import argparse
import calendar
import json
import os
import re
import subprocess
import sys
import time
from collections import Counter
from urllib.parse import quote

OWNER = "saiemgilani"
COPILOT_REVIEWER = "copilot-pull-request-reviewer[bot]"
COPILOT_LOGINS = {COPILOT_REVIEWER, "Copilot", "copilot-pull-request-reviewer"}
BOTS = {
    "CodeRabbit": {"coderabbitai[bot]"},
    "Sourcery": {"sourcery-ai[bot]"},
    "Copilot": COPILOT_LOGINS,
}
# CodeRabbit's notice carries a hidden marker + heading. A bare "rate limit"
# would also match its walkthrough of any PR that is ABOUT rate limits.
LIMITED = {
    "CodeRabbit": re.compile(
        r"rate limited by coderabbit|##\s*(rate limit exceeded|review limit reached)"
        r"|review rate limited",
        re.I,
    ),
    "Sourcery": re.compile(r"review budget|rate limit", re.I),
}
# Copilot answers a request it cannot pay for with a REVIEW whose body is this notice.
# It has a body, so without this it read as "reviewed".
COPILOT_NO_QUOTA = re.compile(r"unable to review this pull request because .{0,80}quota limit", re.I)
#: A Copilot review spends premium credits; below this many left, do not ask.
#: 171 of 7,000 was refused (sportsdataverse-py #764, 2026-10-11).
COPILOT_MIN_CREDITS = 500
PENDING = {"CodeRabbit": re.compile(r"currently processing|review in progress", re.I)}
GUIDE = "start review_guide"  # Sourcery's reviewer's guide summarises the PR text
# stale: GitHub retired the check without it ever succeeding
FAILED = {
    "failure",
    "timed_out",
    "cancelled",
    "action_required",
    "startup_failure",
    "stale",
}
#: Workflow-run events whose suites on the default branch's head are about that commit: a push,
#: a release that builds and ships it, a merge-queue run that tested exactly it. Any other
#: event's run (a cron, a dispatch, and pull_request_target / issue_comment / label / ... runs
#: about another PR or issue) is dropped.
BASE_EVENTS = {"push", "release", "merge_group"}
#: Red on the default branch's head. A cancelled, skipped or neutral run, or one GitHub retired
#: (stale), says nothing about the code there; action_required is waiting on an approval (pending).
BASE_RED = {"failure", "timed_out", "startup_failure"}
#: A ruleset read on a plan without rulesets (a private repo on a free plan): there are none.
NO_RULESETS = re.compile(r"Upgrade to GitHub Pro|make this repository public", re.I)
EXIT = {
    "ready": 0,
    "ready-capped": 0,
    "failed": 1,
    "conflict": 2,
    "timeout": 3,
    "ask-user": 4,
    "bots-unaddressed": 5,
    "error": 6,
    "merged": 0,
    "closed": 7,
    "self-review": 8,
    "self-review-first": 9,
    "main-red": 10,
}


class GhError(RuntimeError):
    pass


def _gh(argv):
    try:
        p = subprocess.run(
            ["gh", *argv],
            capture_output=True,
            text=True,
            encoding="utf-8",  # not the locale default (cp1252 on Windows)
            errors="replace",
            timeout=120,
        )
    except (OSError, subprocess.TimeoutExpired) as e:
        return 1, "", str(e)
    return p.returncode, p.stdout, p.stderr


class Gh:
    """`gh` subprocess layer; `runner(argv) -> (rc, stdout, stderr)` is injectable."""

    def __init__(self, runner=_gh, now=time.time, sleep=time.sleep):
        self.runner, self.now, self.sleep = runner, now, sleep
        self.deadline = None  # run() sets it to the --timeout deadline

    def get(self, path):
        failures = limited = 0
        while True:
            rc, out, err = self.runner(["api", path])
            if rc == 0:
                return json.loads(out) if out.strip() else None
            if re.search(r"rate limit|HTTP 429", err, re.I) and limited < 12:
                limited += 1
                wait = self._reset_wait()
                if self.deadline is not None and self.now() + wait > self.deadline:
                    raise GhError(
                        "gh api %s: rate-limited for %ds, past the --timeout deadline"
                        % (path, wait)
                    )
                print("gh rate-limited; sleeping %ds" % wait, file=sys.stderr)
                self.sleep(wait)
            elif failures < 3:
                failures += 1
                self.sleep(5 * failures)
            else:
                raise GhError("gh api %s: %s" % (path, err.strip()[:300]))

    def get_rules(self, path):
        """Rulesets for a branch, in one call when it succeeds or answers the plan-has-no-rulesets
        403 (read as []). Any other failure goes on through get(), which retries (rate limits
        included) and then raises GhError: fail closed."""
        rc, out, err = self.runner(["api", path])
        if rc == 0:
            try:
                return json.loads(out) if out.strip() else None
            except ValueError:
                pass  # a garbled reply: let get() read it again
        elif NO_RULESETS.search(err + out):
            return []
        return self.get(path)

    def _reset_wait(self):
        rc, out, _ = self.runner(["api", "rate_limit"])
        try:
            reset = json.loads(out)["resources"]["core"]["reset"] if rc == 0 else 0
        except (ValueError, KeyError, TypeError):
            reset = 0
        wait = int(reset - self.now())
        return min(wait if wait > 0 else 60, 300)

    def get_list(self, path):
        """Page a per_page=100 list (or check-runs / status object) to a short page."""
        items, page = [], 1
        while True:
            chunk = self.get(path if page == 1 else "%s&page=%d" % (path, page))
            if isinstance(chunk, dict):  # check-runs / combined status wrap the list
                rows = chunk.get("check_runs", chunk.get("statuses", chunk.get("workflow_runs"))) or []
            else:
                rows = chunk or []
            items.extend(rows)
            if len(rows) < 100:
                return items
            page += 1

    def copilot_landed(self, repo, n, since):
        """REST re-read: Copilot in requested_reviewers, or a review_requested
        event for it no older than `since` (60 s of clock-skew slack)."""
        base = "repos/%s/" % repo
        if copilot_requested(self.get(base + "pulls/%d" % n)):
            return True
        # The LATEST Copilot request/removal event since the request decides: a removal cancels it.
        events = [
            e
            for e in self.get_list(base + "issues/%d/timeline?per_page=100" % n)
            if e.get("event") in ("review_requested", "review_request_removed")
            and (e.get("requested_reviewer") or {}).get("login") in COPILOT_LOGINS
            and (ts(e.get("created_at")) or 0) >= since - 60
        ]
        if not events:
            return False
        return (
            max(events, key=lambda e: ts(e.get("created_at")) or 0)["event"]
            == "review_requested"
        )

    def copilot_credits(self):
        """(remaining, entitlement, reset_date) of the actor's premium credits, or None
        when unknown or unlimited. Unknown never blocks a request: the endpoint is
        GitHub-internal, and a refusal on the PR is caught by bot_states anyway."""
        try:
            info = self.get("copilot_internal/user") or {}
            q = (info.get("quota_snapshots") or {}).get("premium_interactions") or {}
            if q.get("unlimited") or q.get("remaining") is None:
                return None
            return q["remaining"], q.get("entitlement"), info.get("quota_reset_date")
        except Exception:
            return None

    def request_copilot(self, repo, n):
        """Return (ok, detail): (a) the REST reply lists Copilot; else (b) a REST
        re-read shows it; else (c) `gh pr edit --add-reviewer @copilot` -- GraphQL,
        the one exception to REST-only, at most once per head (the caller) --
        re-verified with (b); else (d) not ok, with both errors."""
        asked = self.now()
        rc, out, err = self.runner(
            [
                "api",
                "-X",
                "POST",
                "repos/%s/pulls/%d/requested_reviewers" % (repo, n),
                "-f",
                "reviewers[]=" + COPILOT_REVIEWER,
            ]
        )
        if rc == 0:
            try:
                if copilot_requested(json.loads(out or "{}")):
                    return True, "REST requested_reviewers"
            except ValueError:
                pass
            rest = "200 but the reply lists no Copilot"
        else:
            rest = one_line(err, 120)
        if self.copilot_landed(repo, n, asked):
            return True, "REST requested_reviewers, confirmed by re-read"
        rc, _, err = self.runner(
            ["pr", "edit", str(n), "-R", repo, "--add-reviewer", "@copilot"]
        )
        if rc != 0:
            return False, "REST: %s; gh pr edit: %s" % (rest, one_line(err, 120))
        if self.copilot_landed(repo, n, asked):
            return True, "gh pr edit --add-reviewer @copilot; REST: %s" % rest
        return False, (
            "REST: %s; gh pr edit: ran, but Copilot is in neither"
            " requested_reviewers nor the timeline" % rest
        )


def duration(text):
    m = re.fullmatch(r"(\d+)([smh]?)", str(text).strip())
    if not m:
        raise argparse.ArgumentTypeError("bad duration %r (use 90s, 15m, 1h)" % text)
    return int(m.group(1)) * {"": 1, "s": 1, "m": 60, "h": 3600}[m.group(2)]


def one_line(text, limit=200):
    return " ".join(str(text).split())[:limit]


def copilot_requested(pr):
    users = pr.get("requested_reviewers") if isinstance(pr, dict) else None
    return any(
        isinstance(u, dict) and u.get("login") in COPILOT_LOGINS for u in users or []
    )


def ts(s):
    return calendar.timegm(time.strptime(s, "%Y-%m-%dT%H:%M:%SZ")) if s else None


def login(obj):
    return (obj.get("user") or {}).get("login") or ""


def is_bot(name):
    return name.endswith("[bot]") or name == "Copilot"


def latest_runs(runs):
    latest = {}  # a re-run supersedes the earlier run of the same job
    for r in runs:
        key = ((r.get("check_suite") or {}).get("id"), r["name"])
        if key not in latest or r["id"] > latest[key]["id"]:
            latest[key] = r
    return sorted(latest.values(), key=lambda r: r["name"])


def red_checks(runs, statuses):
    """Names of failed completed check runs and failed commit statuses (CodeRabbit's excluded)."""
    failed = [
        r["name"]
        for r in runs
        if r["status"] == "completed" and r.get("conclusion") in FAILED
    ]
    failed += [
        s["context"]
        for s in statuses
        if s["context"] != "CodeRabbit" and s["state"] in ("failure", "error")
    ]
    return failed


def base_state(gh, repo, snap):
    """(branch, head SHA, [red], [pending]) for the default branch's head, over the checks that
    gate a PR (rule 4); None when there is nothing separate to check: a stacked PR, or the
    waited-on SHA is that head."""
    base = (snap.get("pr") or {}).get("base") or {}
    default = (base.get("repo") or {}).get("default_branch")
    if not default:  # --sha has no PR payload to read it from
        default = (gh.get("repos/%s" % repo) or {}).get("default_branch") or "main"
    ref = base.get("ref") or default
    if ref != default:
        return None
    path = quote(ref, safe="")
    branch = gh.get("repos/%s/branches/%s" % (repo, path))
    head = branch["commit"]["sha"]
    if head == snap["sha"]:
        return None
    checks = (branch.get("protection") or {}).get("required_status_checks") or {}
    gating = set(checks.get("contexts") or [])
    gating |= {c.get("context") for c in checks.get("checks") or []}
    rules = gh.get_rules("repos/%s/rules/branches/%s?per_page=100" % (repo, path))
    for rule in rules if isinstance(rules, list) else []:
        if isinstance(rule, dict) and rule.get("type") == "required_status_checks":
            params = rule.get("parameters") or {}
            gating |= {c.get("context") for c in params.get("required_status_checks") or []}
    required = gating - {None}
    # check runs also gate by the PR head's own names: required checks are often PR-only jobs
    names = required | {r["name"] for r in snap["runs"] if r.get("conclusion") != "skipped"}
    wf_runs = gh.get_list("repos/%s/actions/runs?head_sha=%s&per_page=100" % (repo, head))
    run_of = {w.get("check_suite_id"): w.get("id") for w in wf_runs}  # suite -> workflow run id
    off_pr = {w.get("check_suite_id") for w in wf_runs if w.get("event") not in BASE_EVENTS}
    runs = [
        r
        for r in latest_runs(
            gh.get_list("repos/%s/commits/%s/check-runs?per_page=100" % (repo, head))
        )
        if (r.get("check_suite") or {}).get("id") not in off_pr
    ]
    if names:  # no name at all: every workflow of the PR was path-filtered, so every run counts
        runs = [r for r in runs if r["name"] in names]
    statuses = [  # only required statuses: an unrequired deploy status can't be cleared by a rerun
        s
        for s in gh.get_list("repos/%s/commits/%s/status?per_page=100" % (repo, head))
        if s["context"] in required - {"CodeRabbit"}
    ]

    def label(r):
        m = re.search(r"/actions/runs/(\d+)", r.get("details_url") or "")
        rid = run_of.get((r.get("check_suite") or {}).get("id")) or (m and m.group(1))
        return "%s (run %s)" % (r["name"], rid) if rid else r["name"]

    red = [label(r) for r in runs if r["status"] == "completed" and r.get("conclusion") in BASE_RED]
    red += [s["context"] for s in statuses if s["state"] in ("failure", "error")]
    pending = [
        r["name"] for r in runs if r["status"] != "completed" or r.get("conclusion") == "action_required"
    ]
    pending += [s["context"] for s in statuses if s["state"] == "pending"]
    return ref, head, list(dict.fromkeys(red)), list(dict.fromkeys(pending))


def snapshot(gh, repo, n, sha):
    snap = {"pr": None, "comments": [], "inline": [], "reviews": []}
    if n:
        base = "repos/%s/" % repo
        snap["pr"] = gh.get(base + "pulls/%d" % n)
        sha = snap["pr"]["head"]["sha"]
        snap["comments"] = gh.get_list(base + "issues/%d/comments?per_page=100" % n)
        snap["inline"] = gh.get_list(base + "pulls/%d/comments?per_page=100" % n)
        snap["reviews"] = gh.get_list(base + "pulls/%d/reviews?per_page=100" % n)
    snap["sha"] = sha
    snap["runs"] = latest_runs(
        gh.get_list("repos/%s/commits/%s/check-runs?per_page=100" % (repo, sha))
    )
    # combined status: latest per context, but `statuses` is paged (30 by default)
    snap["statuses"] = gh.get_list(
        "repos/%s/commits/%s/status?per_page=100" % (repo, sha)
    )
    return snap


def bot_states(snap):
    """{bot: (state, rate_limited_since_epoch_or_None)}."""
    pr = snap.get("pr") or {}
    requested = {u.get("login") for u in pr.get("requested_reviewers") or []}
    cr_status = next(
        (s["state"] for s in snap["statuses"] if s["context"] == "CodeRabbit"), None
    )
    states = {}
    for bot, logins in BOTS.items():
        wrote = [c for c in snap["comments"] if login(c) in logins]
        said = [c for c in wrote if GUIDE not in (c.get("body") or "")]
        # An in-thread reply is an empty-body review + an inline reply: not a review.
        real = [
            r
            for r in snap["reviews"]
            if login(r) in logins and (r.get("body") or "").strip()
        ]
        latest = max(real, key=lambda r: ts(r.get("submitted_at")) or 0, default=None)
        head = snap.get("sha")
        stale = bool(
            head and latest and latest.get("commit_id") not in (None, "", head)
        )
        done = [ts(r.get("submitted_at")) for r in real]
        # GitHub moves an inline comment's commit_id forward on a push;
        # original_commit_id is the commit the bot actually commented on.
        done += [
            ts(c.get("created_at"))
            for c in snap["inline"]
            if login(c) in logins
            and not c.get("in_reply_to_id")
            and (c.get("original_commit_id") or c.get("commit_id") or head)
            in (None, head)
        ]
        last_review = max((t for t in done if t), default=None)

        def newest(rx):
            hits = [
                ts(c.get("updated_at") or c.get("created_at"))
                for c in said
                if rx and rx.search(c.get("body") or "")
            ]
            hit = max((t for t in hits if t), default=None)
            return hit if hit and (last_review is None or hit > last_review) else None

        status = cr_status if bot == "CodeRabbit" else None
        limited = newest(LIMITED.get(bot))
        if bot == "Copilot" and latest and not stale and COPILOT_NO_QUOTA.search(latest.get("body") or ""):
            states[bot] = ("no-credits", ts(latest.get("submitted_at")))
        elif limited:
            states[bot] = ("rate-limited", limited)
        elif status == "pending" or newest(PENDING.get(bot)) or requested & logins:
            states[bot] = ("pending", None)
        elif status == "success" or (not stale and (last_review or wrote)):
            # status is per-commit; a review of an older commit is not one of this head
            states[bot] = ("reviewed", None)
        else:
            states[bot] = ("absent", None)
    return states


def unaddressed(inline):
    human_replied = {c.get("in_reply_to_id") for c in inline if not is_bot(login(c))}
    return [
        c
        for c in inline
        if not c.get("in_reply_to_id")
        and is_bot(login(c))
        and c["id"] not in human_replied
    ]


class _Parser(argparse.ArgumentParser):
    """Usage errors exit 6 (`error`): argparse's own 2 would read as `conflict`."""

    def error(self, message):
        self.print_usage(sys.stderr)
        self.exit(EXIT["error"], "%s: error: %s\n" % (self.prog, message))


def sha_prefix(text):
    if not re.fullmatch(r"[0-9a-fA-F]{4,40}", text):
        raise argparse.ArgumentTypeError("not a commit SHA: %r" % text)
    return text.lower()


def parse_args(argv):
    p = _Parser(description=__doc__.split("\n")[0])
    p.add_argument("repo", help="owner/repo")
    target = p.add_mutually_exclusive_group(required=True)
    target.add_argument("--pr", type=int)
    target.add_argument("--sha")
    p.add_argument("--interval", type=duration, default=60)
    p.add_argument("--cap", type=duration, default=8 * 60)
    p.add_argument("--timeout", type=duration, default=60 * 60)
    p.add_argument("--bots-limited-after", type=duration, default=6 * 60)
    p.add_argument("--bots-grace", type=duration, default=6 * 60)
    # default None: self-review is the path; auto/ask request Copilot only when passed explicitly
    p.add_argument("--copilot", choices=("auto", "ask", "never"), default=None)
    # the two self-review rounds ran on this head (a 4-40 hex SHA prefix): Copilot is never requested
    p.add_argument("--self-reviewed", metavar="SHA", type=sha_prefix)
    p.add_argument("--package", dest="package", action="store_true")
    p.add_argument("--no-package", dest="package", action="store_false")
    p.set_defaults(package=None)
    # this PR fixes the red base branch: a red base is reported, not a `main-red` stop
    p.add_argument("--fixes-main", action="store_true")
    return p.parse_args(argv)


def run(
    argv=None, gh=None, now=time.time, sleep=time.sleep, env=os.environ, out=sys.stdout
):
    a = parse_args(argv)
    try:  # a cp1252 console must not turn a bot's emoji into VERDICT: error
        out.reconfigure(errors="backslashreplace")
    except (AttributeError, ValueError):  # StringIO has no reconfigure; a closed stream
        pass
    gh = gh or Gh(now=now, sleep=sleep)
    gh.deadline = now() + a.timeout  # API backoff must not outlive --timeout
    package = (
        a.package if a.package is not None else not re.search(r"-(raw|data)$", a.repo)
    )
    ask = "ACTION: ask the user whether to request a GitHub Copilot review on %s#%s" % (
        a.repo,
        a.pr,
    )
    try:
        min_credits = float(env.get("SDV_COPILOT_MIN_CREDITS") or COPILOT_MIN_CREDITS)
    except ValueError:
        min_credits = float("nan")
    if not min_credits == min_credits or min_credits < 0:  # nonnumeric or nan: use the default
        print("SDV_COPILOT_MIN_CREDITS is not a number; using %d" % COPILOT_MIN_CREDITS, file=sys.stderr)
        min_credits = float(COPILOT_MIN_CREDITS)
    self_review = (
        "ACTION: run a self-review -- a fresh-context reviewer (the repo's sdv-*-reviewer) over the "
        "whole diff -- fix Critical/Important findings test-first, push, and reply on the PR; "
        "to wait for CI only, rerun with --copilot never"
    )
    self_review_first = (
        "ACTION: run the two self-review rounds (sdv-ship: a fresh-context review of the whole diff, then "
        "an independent adversarial pass on the fix commits; a docs-only PR needs the first only), push their fixes, then rerun with "
        "--self-reviewed <the pushed head SHA>: Copilot is not requested and ci_wait waits for CI"
    )
    allowed = {OWNER} | {
        x.strip() for x in env.get("SDV_COPILOT_REVIEWERS", "").split(",") if x.strip()
    }

    def say(line):
        print(line, file=out, flush=True)

    def finish(verdict, snap, notes, threads=()):
        for r in (snap or {}).get("runs", []):
            say("%s\t%s" % (r.get("conclusion") or r.get("status"), r["name"]))
        for s in (snap or {}).get("statuses", []):
            say("%s\t%s" % (s["state"], s["context"]))
        for c in threads:
            say(
                "THREAD %s:%s  %s"
                % (
                    c.get("path"),
                    c.get("line") or c.get("original_line"),
                    " ".join((c.get("body") or "").split())[:100],
                )
            )
        for note in notes:
            say(note)
        say("VERDICT: " + verdict)
        return EXIT[verdict]

    def mergeable(verdict, notes, threads=()):
        """`ready` / `ready-capped`, unless the default branch's head is red (owner rule 4)."""
        state = base_state(gh, a.repo, snap)
        if state:
            ref, head, red, pending = state
            if red:
                notes = notes + ["MAIN RED: %s@%s: %s" % (ref, head[:7], n) for n in red]
                if not a.fixes_main:
                    return finish(
                        "main-red",
                        snap,
                        notes
                        + [
                            "ACTION: don't merge onto a red %s. This verdict does not wait: once %s is green "
                            "(or fixed first), rerun ci_wait.py. A flaky red run: `gh run rerun --failed <run id>` "
                            "(same suite, so it replaces the red run); dispatching the workflow again does not. "
                            "If this PR is the fix, rerun with --fixes-main" % (ref, ref)
                        ],
                        threads,
                    )
                notes.append("--fixes-main: this PR fixes the red %s" % ref)
            notes = notes + ["MAIN PENDING: %s@%s: %s" % (ref, head[:7], n) for n in pending]
        return finish(verdict, snap, notes, threads)

    t0 = now()  # --timeout clock: never restarts
    cap_start = head_seen = t0  # --cap and bot-grace clocks: restart on a push
    head_moved_at = last_sha = both_since = actor = copilot_asked_at = snap = None
    copilot_tried = False
    while True:
        try:
            snap = snapshot(gh, a.repo, a.pr, a.sha)
            elapsed = now() - t0
            if last_sha and snap["sha"] != last_sha:
                say(
                    "head moved %s -> %s: --cap, bot grace and the Copilot rule restart"
                    % (last_sha[:7], snap["sha"][:7])
                )
                cap_start = head_seen = head_moved_at = now()
                both_since, copilot_tried, copilot_asked_at = None, False, None
            last_sha = snap["sha"]
            state = (snap["pr"] or {}).get("state")
            if (
                a.pr and state == "closed"
            ):  # merged mid-wait (PR 736): a stuck bot status would hold it to --timeout
                merged = bool((snap["pr"] or {}).get("merged"))
                return finish(
                    "merged" if merged else "closed",
                    snap,
                    [
                        "PR is merged: nothing left to wait for"
                        if merged
                        else "PR was closed without merging"
                    ],
                )
            runs = snap["runs"]
            ci = [s for s in snap["statuses"] if s["context"] != "CodeRabbit"]
            failed = red_checks(runs, ci)
            pending = [r["name"] for r in runs if r["status"] != "completed"]
            pending += [s["context"] for s in ci if s["state"] == "pending"]
            if not runs and not ci:  # just pushed: checks not registered yet
                pending = ["(no checks registered yet)"]
            threads = unaddressed(snap["inline"])
            bots = bot_states(snap) if a.pr else {}
            pr = snap["pr"] or {}

            counts = Counter(r.get("conclusion") or r["status"] for r in runs)
            say(
                "[%dm%02ds] %s | checks: %s | statuses: %s | %s | open bot threads: %d"
                % (
                    int(elapsed) // 60,
                    int(elapsed) % 60,
                    snap["sha"][:7],
                    ", ".join("%d %s" % (v, k) for k, v in sorted(counts.items()))
                    or "none",
                    ", ".join(
                        "%d %s" % (v, k)
                        for k, v in sorted(Counter(s["state"] for s in ci).items())
                    )
                    or "none",
                    " ".join("%s=%s" % (b, st[0]) for b, st in bots.items())
                    or "bots: n/a",
                    len(threads),
                )
            )

            if failed:
                return finish("failed", snap, ["FAILED: " + n for n in failed], threads)
            if pr.get("mergeable_state") == "dirty":
                return finish(
                    "conflict",
                    snap,
                    [
                        "PR conflicts with base: no pull_request workflows will start; "
                        "merge the base branch first"
                    ],
                    threads,
                )

            waiting = [b for b, st in bots.items() if st[0] == "pending"]
            # GitHub returns mergeable null / "unknown" while it recomputes after a push;
            # until then a conflict is undecided, so neither ready nor the cap may pass it.
            if pr and (
                pr.get("mergeable") is None or pr.get("mergeable_state") == "unknown"
            ):
                waiting.append("mergeability (GitHub is computing it)")
            # An auto-reviewer with no review of THIS head may still be coming;
            # once the grace is over, absent means "not installed".
            if now() - head_seen < a.bots_grace:
                waiting += [
                    b
                    for b in ("CodeRabbit", "Sourcery")
                    if bots.get(b, ("",))[0] == "absent"
                ]
            if (  # we requested Copilot but it never showed up: stop after the grace
                copilot_asked_at is not None
                and bots["Copilot"][0] == "absent"
                and now() - copilot_asked_at < a.bots_grace
            ):
                waiting.append("Copilot")
            if bots.get("Copilot", ("",))[0] == "no-credits" and copilot_asked_at is not None:  # {} under --sha
                # we asked, and Copilot answered with a quota refusal: no review is coming
                return finish(
                    "self-review",
                    snap,
                    ["Copilot answered the review request with a quota refusal", self_review],
                    threads,
                )
            cr, so = bots.get("CodeRabbit", ("",))[0], bots.get("Sourcery", ("",))[0]
            limited = "review bots have not reviewed the head (CodeRabbit %s, Sourcery %s)" % (cr or "-", so or "-")
            # owner rule 2026-12-03: one bot rate-limited and the other not reviewing this head is enough
            if "rate-limited" in (cr, so) and {cr, so} <= {"rate-limited", "pending", "absent"}:
                # after a push the 6m window starts at the push, not at old notices
                seen = max(
                    bots["CodeRabbit"][1] or 0, bots["Sourcery"][1] or 0, head_moved_at or 0
                )
                both_since = seen if both_since is None else min(both_since, seen)
                if cr != so:  # the other bot may still review this head: its window starts no earlier than this run
                    both_since = max(both_since, head_seen)
            else:
                both_since = None
            if (
                both_since is not None
                and package
                and a.copilot != "never"
                and bots["Copilot"][0] in ("absent", "no-credits")
                and not copilot_tried
            ):
                if now() - both_since <= a.bots_limited_after:
                    waiting.append(limited)
                elif a.self_reviewed and snap["sha"].lower().startswith(a.self_reviewed):
                    # owner rule 2026-11-26: two self-review rounds replace Copilot -- never request it
                    copilot_tried = True  # decided for this head; a push re-arms the rule
                    say("self-reviewed head %s: no Copilot review (owner rule); waiting for CI" % snap["sha"][:7])
                elif a.copilot is None or a.self_reviewed:  # default, or a stale --self-reviewed under any mode
                    return finish(
                        "self-review-first",
                        snap,
                        [
                            limited
                            + (
                                " (--self-reviewed %s is not the head %s)"
                                % (a.self_reviewed, snap["sha"][:7])
                                if a.self_reviewed
                                else ""
                            ),
                            self_review_first,
                        ],
                        threads,
                    )
                else:  # --copilot auto|ask, passed explicitly for a PR that gets no self-review
                    if a.copilot == "auto" and actor is None:
                        actor = (gh.get("user") or {}).get("login", "")
                    if bots["Copilot"][0] == "no-credits":
                        return finish(
                            "self-review",
                            snap,
                            [limited + "; Copilot answered with a quota refusal",
                             self_review],
                            threads,
                        )
                    if a.copilot == "ask" or actor not in allowed:
                        return finish(
                            "ask-user",
                            snap,
                            [
                                "%s > %ds" % (limited, a.bots_limited_after),
                                ask,
                            ],
                            threads,
                        )
                    left = gh.copilot_credits()
                    if left is not None and left[0] < min_credits:
                        return finish(
                            "self-review",
                            snap,
                            [
                                limited + "; Copilot has %g of %s premium "
                                "credits left (need %g, resets %s)" % (left[0], left[1], min_credits, left[2]),
                                self_review,
                            ],
                            threads,
                        )
                    copilot_tried = True
                    ok, how = gh.request_copilot(a.repo, a.pr)
                    if not ok:
                        return finish(
                            "ask-user",
                            snap,
                            [
                                "ACTION: Copilot review request failed (%s)" % how,
                                ask,
                            ],
                            threads,
                        )
                    say("ACTION: requested Copilot review (%s)" % how)
                    copilot_asked_at = now()
                    waiting.append("Copilot")

            if not waiting and not pending:
                if threads:
                    return finish(
                        "bots-unaddressed",
                        snap,
                        [
                            "UNADDRESSED: %d bot thread(s) without a human reply"
                            % len(threads)
                        ],
                        threads,
                    )
                return mergeable("ready", [], threads)
            if not waiting and not threads and now() - cap_start >= a.cap:
                return mergeable("ready-capped", ["PENDING: " + n for n in pending])
            if elapsed >= a.timeout:
                return finish(
                    "timeout",
                    snap,
                    ["PENDING: " + n for n in pending]
                    + ["WAITING ON: " + b for b in waiting],
                    threads,
                )
        except GhError as e:
            return finish("error", snap, ["ERROR: " + one_line(e, 300)])
        # A bad payload must not traceback: exit 1 would read as "CI failed".
        except Exception as e:
            return finish(
                "error",
                None,
                ["ERROR: unexpected %s: %s" % (type(e).__name__, one_line(e))],
            )
        sleep(a.interval)


if __name__ == "__main__":
    sys.exit(run())
