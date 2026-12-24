"""Tests for skills/sdv-ship/scripts/ci_wait.py.

Run: python -m unittest discover -s tools -p 'test_*.py'

Fully offline: a fake `gh` runner serves REST fixtures by path and records
every POST, and a fake clock replaces time.time/time.sleep.
"""

import calendar
import contextlib
import io
import json
import pathlib
import sys
import unittest

sys.path.insert(
    0,
    str(
        pathlib.Path(__file__).resolve().parent.parent
        / "skills"
        / "sdv-ship"
        / "scripts"
    ),
)

import ci_wait as cw  # noqa: E402

SHA = "abc123"
MAIN_SHA = "def456"  # the base branch's head
T0_ISO = "2026-10-09T08:00:00Z"
T0 = calendar.timegm((2026, 10, 9, 8, 0, 0))
CR = "coderabbitai[bot]"
SOURCERY = "sourcery-ai[bot]"
COPILOT_BOT = "copilot-pull-request-reviewer[bot]"

# Real notice text (hoopR-mbb-data#25, sportsdataverse-py#736), trimmed.
CR_LIMITED = (
    "<!-- This is an auto-generated comment: rate limited by coderabbit.ai -->\n\n"
    "> [!WARNING]\n> ## Review limit reached\n> \n"
    "> **Next included review available in 15 minutes.**"
)
SOURCERY_BUDGET = (
    "Sorry @saiemgilani, you've used your own review budget of 250,000 diff "
    "characters for the last 7 days."
)


def iso(epoch):
    import time

    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(epoch))


def pr(state="clean", sha=SHA, requested=()):
    return {
        "head": {"sha": sha},
        "base": {"ref": "main"},
        "mergeable": None if state == "unknown" else state != "dirty",
        "mergeable_state": state,
        "user": {"login": "saiemgilani"},
        "requested_reviewers": [{"login": r} for r in requested],
    }


def run_(name, conclusion="success", status="completed", id=1, suite=1):
    return {
        "id": id,
        "name": name,
        "status": status,
        "conclusion": conclusion if status == "completed" else None,
        "check_suite": {"id": suite},
    }


def checks(*runs):
    return {"total_count": len(runs), "check_runs": list(runs)}


def status(*pairs):
    return {
        "statuses": [{"context": c, "state": s, "description": ""} for c, s in pairs]
    }


def comment(login, body, at=T0_ISO):
    return {"user": {"login": login}, "body": body, "created_at": at, "updated_at": at}


def inline(id, login, body="Consider X", path="a.py", line=3, reply_to=None):
    return {
        "id": id,
        "in_reply_to_id": reply_to,
        "user": {"login": login},
        "path": path,
        "line": line,
        "original_line": line,
        "body": body,
        "created_at": T0_ISO,
    }


def review(login, at=T0_ISO, body="**Actionable comments posted: 1**", commit_id=None):
    r = {
        "user": {"login": login},
        "state": "COMMENTED",
        "submitted_at": at,
        "body": body,
    }
    if commit_id:
        r["commit_id"] = commit_id
    return r


def routes(
    repo,
    n=7,
    pr_=None,
    checks_=None,
    status_=None,
    comments=(),
    inline_=(),
    reviews=(),
    user="saiemgilani",
    reset=None,
    main_checks=None,
    main_status=None,
    protection=None,
    rules=(),
    main_events=(),
):
    """Map each REST path to a fixture; a list value is served one item per call."""
    base = "repos/%s" % repo
    return {
        "%s/pulls/%d" % (base, n): pr_ if pr_ is not None else pr(),
        "%s/commits/%s/check-runs?per_page=100" % (base, SHA): checks_ or checks(),
        "%s/commits/%s/status?per_page=100" % (base, SHA): status_ or status(),
        "%s/issues/%d/comments?per_page=100" % (base, n): list(comments),
        "%s/pulls/%d/comments?per_page=100" % (base, n): list(inline_),
        "%s/pulls/%d/reviews?per_page=100" % (base, n): list(reviews),
        "%s/issues/%d/timeline?per_page=100" % (base, n): [],
        "user": {"login": user},
        "rate_limit": {"resources": {"core": {"reset": reset or 0}}},
        # the base branch (main): green unless a test says otherwise
        base: {"default_branch": "main"},
        "%s/branches/main" % base: {
            "commit": {"sha": MAIN_SHA},
            **({"protection": protection} if protection else {}),
        },
        "%s/rules/branches/main?per_page=100" % base: list(rules),
        "%s/commits/%s/check-runs?per_page=100" % (base, MAIN_SHA): main_checks
        or checks(run_("tests", id=90)),
        "%s/commits/%s/status?per_page=100" % (base, MAIN_SHA): main_status or status(),
        # workflow runs on main's head: (check suite id, event)
        "%s/actions/runs?head_sha=%s&per_page=100" % (base, MAIN_SHA): {
            "total_count": len(main_events),
            "workflow_runs": [{"id": 1000 + c, "check_suite_id": c, "event": e} for c, e in main_events],
        },
    }


def add_head(table, repo, sha, checks_, status_=None):
    """Serve check-runs and status for a second head SHA (a push mid-wait)."""
    base = "repos/%s/commits/%s" % (repo, sha)
    table[base + "/check-runs?per_page=100"] = checks_
    table[base + "/status?per_page=100"] = status_ or status()
    return table


# REST POST requested_reviewers reply that really added Copilot.
COPILOT_ADDED = {"requested_reviewers": [{"login": "Copilot"}]}
# REST 200 that silently added nobody (the CodeRabbit finding on PR #50).
NOBODY_ADDED = (0, json.dumps({"requested_reviewers": []}), "")


TIMELINE = "repos/%s/issues/7/timeline?per_page=100"


def requested_event(at, who="Copilot"):
    return {"event": "review_requested", "created_at": at, "requested_reviewer": {"login": who}}


class Seq:
    """A fixture served differently on each call (last one sticks)."""

    def __init__(self, *items):
        self.items = list(items)

    def next(self):
        return self.items.pop(0) if len(self.items) > 1 else self.items[0]


class FakeGh:
    def __init__(self, table, post_ok=True):
        self.table = table
        self.post_ok = post_ok
        self.gets = []
        self.posts = []
        self.post_times = []
        self.clock = None

    def __call__(self, argv):
        if argv[0] == "pr" or "-X" in argv:
            self.posts.append(argv)
            self.post_times.append(self.clock.t if self.clock else None)
            # Override with table["POST"] (REST) / table["EDIT"] (gh pr edit).
            if argv[0] == "pr":
                ok, key = (0, "", ""), "EDIT"
                bad = (1, "", "GraphQL: Could not add reviewer")
            else:
                ok, key = (0, json.dumps(COPILOT_ADDED), ""), "POST"
                bad = (1, "", "HTTP 422")
            return self.table.get(key, ok if self.post_ok else bad)
        path = argv[1]
        self.gets.append(path)
        value = self.table[path]
        if isinstance(value, Seq):
            value = value.next()
        if isinstance(value, BaseException):
            raise value
        if isinstance(value, tuple):  # (returncode, stdout, stderr) raw reply
            return value
        return (0, json.dumps(value), "")


class Clock:
    def __init__(self, t):
        self.t = t
        self.sleeps = []

    def now(self):
        return self.t

    def sleep(self, s):
        self.sleeps.append(s)
        self.t += s


def go(repo, table, *args, start=T0, env=None, post_ok=True):
    fake = FakeGh(table, post_ok=post_ok)
    clock = Clock(start)
    fake.clock = clock
    out = io.StringIO()
    argv = [repo, "--pr", "7", "--interval", "60s", *args]
    gh = cw.Gh(fake, now=clock.now, sleep=clock.sleep)
    rc = cw.run(argv, gh=gh, now=clock.now, sleep=clock.sleep, env=env or {}, out=out)
    return rc, out.getvalue(), fake, clock


def go_cp(repo, table, *args, **kw):
    """go() with --copilot auto passed explicitly: the Copilot fallback, for a PR with no self-review."""
    return go(repo, table, "--copilot", "auto", *args, **kw)


PY = "sportsdataverse/sportsdataverse-py"
DATA = "sportsdataverse/cfbfastR-cfb-data"
GREEN = checks(run_("ruff + mypy", id=1), run_("pytest", id=2))


class Durations(unittest.TestCase):
    def test_units(self):
        self.assertEqual(cw.duration("90s"), 90)
        self.assertEqual(cw.duration("15m"), 900)
        self.assertEqual(cw.duration("1h"), 3600)
        self.assertEqual(cw.duration("45"), 45)
        with self.assertRaises(Exception):
            cw.duration("soon")


class Verdicts(unittest.TestCase):
    def test_failed_matrix_job_named(self):
        table = routes(
            PY,
            checks_=checks(
                run_("test (3.10)", id=1),
                run_("test (3.11)", "failure", id=2),
                run_("test (3.12)", id=3),
                run_("lint", id=4),
            ),
        )
        rc, out, _, _ = go(PY, table)
        self.assertEqual(rc, 1)
        self.assertIn("failure\ttest (3.11)", out)
        self.assertIn("FAILED: test (3.11)", out)
        self.assertNotIn("FAILED: test (3.10)", out)
        self.assertTrue(out.rstrip().endswith("VERDICT: failed"))

    def test_rerun_supersedes_failure(self):
        table = routes(
            PY,
            checks_=checks(
                run_("pytest", "failure", id=1), run_("pytest", "success", id=2)
            ),
        )
        rc, out, _, _ = go(PY, table)
        self.assertEqual(rc, 0, out)

    def test_failed_commit_status(self):
        table = routes(PY, checks_=GREEN, status_=status(("ci/legacy", "error")))
        rc, out, _, _ = go(PY, table)
        self.assertEqual(rc, 1)
        self.assertIn("FAILED: ci/legacy", out)

    def test_failed_status_on_page_two_is_not_missed(self):
        # The combined-status endpoint pages `statuses` (30 by default).
        page1 = status(*[("ci/ctx-%03d" % i, "success") for i in range(100)])
        page1["total_count"] = 101
        table = routes(PY, checks_=GREEN, status_=page1)
        table["repos/%s/commits/%s/status?per_page=100&page=2" % (PY, SHA)] = status(
            ("ci/late", "failure")
        )
        rc, out, _, _ = go(PY, table)
        self.assertEqual(rc, 1, out)
        self.assertIn("FAILED: ci/late", out)

    def test_all_green_ready(self):
        table = routes(
            PY,
            checks_=GREEN,
            status_=status(("CodeRabbit", "success")),
            reviews=[review(CR)],
        )
        rc, out, _, _ = go(PY, table)
        self.assertEqual(rc, 0)
        self.assertIn("success\truff + mypy", out)
        self.assertIn("success\tCodeRabbit", out)
        self.assertTrue(out.rstrip().endswith("VERDICT: ready"))

    def test_a_stale_check_run_is_a_failure_not_green(self):
        # Copilot on #50: a completed run with conclusion `stale` never succeeded.
        table = routes(PY, checks_=checks(run_("tests", conclusion="stale"), run_("lint", id=2)))
        rc, out, _, _ = go(PY, table, "--bots-grace", "0s")
        self.assertEqual(rc, 1)
        self.assertIn("tests", out)
        self.assertTrue(out.rstrip().endswith("VERDICT: failed"))

    def test_merged_pr_stops_at_once_even_with_a_stuck_bot(self):
        # PR 736 merged mid-review: CodeRabbit's status stayed pending and the wait ran to --timeout.
        merged = {**pr(), "state": "closed", "merged": True}
        table = routes(
            PY, pr_=merged, checks_=checks(run_("tests", status="in_progress"))
        )
        rc, out, _, clock = go(PY, table)
        self.assertEqual(rc, 0)
        self.assertTrue(out.rstrip().endswith("VERDICT: merged"))
        self.assertEqual(clock.sleeps, [])

    def test_closed_unmerged_pr_stops_at_once(self):
        closed = {**pr(), "state": "closed", "merged": False}
        table = routes(
            PY, pr_=closed, checks_=checks(run_("tests", status="in_progress"))
        )
        rc, out, _, clock = go(PY, table)
        self.assertEqual(rc, 7)
        self.assertTrue(out.rstrip().endswith("VERDICT: closed"))
        self.assertEqual(clock.sleeps, [])

    def test_a_usage_error_is_exit_6_not_conflicts_2(self):
        with (
            self.assertRaises(SystemExit) as cm,
            contextlib.redirect_stderr(io.StringIO()),
        ):
            cw.run(["sportsdataverse/sportsdataverse-py"])  # neither --pr nor --sha
        self.assertEqual(cm.exception.code, 6)

    def test_sha_mode_without_a_pr_reaches_a_verdict(self):
        # --sha reads no PR, so bot_states is {}: it once raised KeyError 'Copilot' on its first poll.
        # Only the ready case reaches that lookup; the failed case returns before it.
        for checks_, rc_want, verdict in ((GREEN, 0, "ready"), (checks(run_("pytest", conclusion="failure")), 1, "failed")):
            with self.subTest(verdict):
                table = routes(PY, checks_=checks_)
                clock, out, fake = Clock(T0), io.StringIO(), FakeGh(table)
                gh = cw.Gh(fake, now=clock.now, sleep=clock.sleep)
                rc = cw.run([PY, "--sha", SHA, "--interval", "60s"], gh=gh, now=clock.now, sleep=clock.sleep, env={}, out=out)
                self.assertEqual(rc, rc_want, out.getvalue())
                self.assertIn("bots: n/a", out.getvalue())
                self.assertTrue(out.getvalue().rstrip().endswith("VERDICT: " + verdict))
                self.assertEqual([g for g in fake.gets if "/pulls/" in g or "/issues/" in g], [])  # no PR reads

    def test_conflict_with_zero_check_runs(self):
        table = routes(PY, pr_=pr("dirty"), checks_=checks())
        rc, out, _, _ = go(PY, table)
        self.assertEqual(rc, 2)
        self.assertIn("no pull_request workflows will start", out)
        self.assertIn("merge the base branch first", out)
        self.assertTrue(out.rstrip().endswith("VERDICT: conflict"))

    def test_unknown_mergeability_is_waited_on_and_the_cap_does_not_skip_it(self):
        # Copilot on #50: GitHub returns mergeable null / "unknown" while it recomputes after a push.
        table = routes(PY, pr_=pr("unknown"), checks_=checks(run_("lint")), reviews=[review(CR)])
        rc, out, _, _ = go(PY, table, "--cap", "15m", "--timeout", "30m")
        self.assertEqual(rc, 3)
        self.assertIn("WAITING ON: mergeability", out)
        self.assertNotIn("VERDICT: ready", out)

    def test_ready_capped_lists_pending(self):
        table = routes(
            PY,
            checks_=checks(
                run_("lint", id=1), run_("docs build", status="in_progress", id=2)
            ),
            reviews=[review(CR)],
            inline_=[inline(10, CR), inline(11, "saiemgilani", "Fixed", reply_to=10)],
        )
        rc, out, _, clock = go(PY, table, "--cap", "15m", "--timeout", "60m")
        self.assertEqual(rc, 0)
        self.assertGreaterEqual(clock.t - T0, 900)
        self.assertLess(clock.t - T0, 3600)
        self.assertIn("PENDING: docs build", out)
        self.assertTrue(out.rstrip().endswith("VERDICT: ready-capped"))

    def test_the_default_cap_is_eight_minutes(self):
        # owner rule 2026-12-23: 6 minutes for the bots, 8 for CI
        table = routes(
            PY, checks_=checks(run_("slow", status="in_progress")), reviews=[review(CR), review(SOURCERY)]
        )
        rc, out, _, clock = go(PY, table)
        self.assertEqual((rc, clock.t - T0), (0, 8 * 60))
        self.assertTrue(out.rstrip().endswith("VERDICT: ready-capped"))
        a = cw.parse_args([PY, "--pr", "7"])
        self.assertEqual((a.cap, a.bots_limited_after, a.bots_grace), (8 * 60, 6 * 60, 6 * 60))

    def test_the_documented_waits_match_the_defaults(self):
        a = cw.parse_args([PY, "--pr", "7"])
        cap, limited, grace = (s // 60 for s in (a.cap, a.bots_limited_after, a.bots_grace))
        for flag, value in (("--cap", cap), ("--bots-limited-after", limited), ("--bots-grace", grace)):
            self.assertIn("[%s %dm]" % (flag, value), cw.__doc__)
        skill = (pathlib.Path(cw.__file__).resolve().parents[1] / "SKILL.md").read_text(encoding="utf-8")
        for text in (
            "defaults: --cap %dm" % cap,
            "still running %d minutes after" % cap,
            "CI gets about %d minutes" % cap,
            "within **%d minutes of the push**" % grace,
            "merely pending past %d minutes" % grace,
            "out of budget for more than %d minutes" % limited,
        ):
            self.assertIn(text, skill)

    def test_cap_does_not_apply_while_bot_threads_open(self):
        table = routes(
            PY,
            checks_=checks(run_("docs build", status="in_progress")),
            reviews=[review(CR)],
            inline_=[inline(10, CR)],
        )
        rc, out, _, _ = go(PY, table, "--cap", "1m", "--timeout", "5m")
        self.assertEqual(rc, 3)
        self.assertTrue(out.rstrip().endswith("VERDICT: timeout"))

    def test_zero_checks_is_not_instant_ready(self):
        table = routes(PY, checks_=checks())
        rc, out, _, clock = go(PY, table, "--cap", "5m")
        self.assertEqual(rc, 0)
        self.assertGreaterEqual(clock.t - T0, 300)
        self.assertTrue(out.rstrip().endswith("VERDICT: ready-capped"))

    def test_bots_unaddressed(self):
        table = routes(
            PY,
            checks_=GREEN,
            reviews=[review(CR)],
            inline_=[
                inline(
                    10,
                    CR,
                    "Guard the empty frame " + "x" * 200,
                    path="src/a.py",
                    line=42,
                ),
                inline(11, CR, "bot self-reply does not count", reply_to=10),
                inline(20, "Copilot", "Rename this", path="b.py", line=7),
                inline(21, "saiemgilani", "Done", reply_to=20),
                inline(30, "saiemgilani", "human thread, not a bot's"),
            ],
        )
        rc, out, _, _ = go(PY, table)
        self.assertEqual(rc, 5)
        self.assertIn("src/a.py:42", out)
        self.assertNotIn("b.py:7", out)
        self.assertNotIn("x" * 101, out)
        self.assertTrue(out.rstrip().endswith("VERDICT: bots-unaddressed"))

    def test_timeout(self):
        table = routes(
            PY,
            checks_=checks(run_("slow", status="queued")),
            status_=status(("CodeRabbit", "pending")),
        )
        rc, out, _, _ = go(PY, table, "--timeout", "3m")
        self.assertEqual(rc, 3)
        self.assertTrue(out.rstrip().endswith("VERDICT: timeout"))


class BotStates(unittest.TestCase):
    def snap(self, comments=(), reviews=(), statuses=(), inline_=(), requested=()):
        return {
            "pr": pr(requested=requested),
            "comments": list(comments),
            "reviews": list(reviews),
            "inline": list(inline_),
            "statuses": [{"context": c, "state": s} for c, s in statuses],
        }

    def test_coderabbit_success_status_but_rate_limited_comment(self):
        st = cw.bot_states(
            self.snap(
                comments=[comment(CR, CR_LIMITED)], statuses=[("CodeRabbit", "success")]
            )
        )
        self.assertEqual(st["CodeRabbit"][0], "rate-limited")
        self.assertEqual(st["CodeRabbit"][1], T0)
        for heading in ("> ## Review limit reached", "> ## Rate limit exceeded"):
            st = cw.bot_states(self.snap(comments=[comment(CR, heading)]))
            self.assertEqual(st["CodeRabbit"][0], "rate-limited", heading)

    def test_review_after_limit_notice_is_reviewed(self):
        later = iso(T0 + 600)
        st = cw.bot_states(
            self.snap(comments=[comment(CR, CR_LIMITED)], reviews=[review(CR, later)])
        )
        self.assertEqual(st["CodeRabbit"][0], "reviewed")

    def test_limit_notice_after_review_is_rate_limited(self):
        st = cw.bot_states(
            self.snap(
                comments=[comment(CR, CR_LIMITED, iso(T0 + 600))],
                reviews=[review(CR, T0_ISO)],
            )
        )
        self.assertEqual(st["CodeRabbit"][0], "rate-limited")

    def test_thread_reply_after_limit_notice_is_not_a_review(self):
        # A bot's in-thread reply shows up as an empty-body review plus an
        # inline reply (sportsdataverse-py#736); neither means it re-reviewed.
        later = iso(T0 + 600)
        reply = inline(12, CR, "Thanks for fixing", reply_to=10)
        reply["created_at"] = later
        st = cw.bot_states(
            self.snap(
                comments=[comment(CR, CR_LIMITED)],
                reviews=[review(CR, later, body="")],
                inline_=[reply],
            )
        )
        self.assertEqual(st["CodeRabbit"][0], "rate-limited")

    def test_walkthrough_mentioning_rate_limits_is_not_a_limit(self):
        body = "<!-- summarize by coderabbit.ai -->\nAdds rate limit handling to the scraper."
        guide = "<!-- Generated by sourcery-ai[bot]: start review_guide -->\nAdds rate limit backoff."
        st = cw.bot_states(
            self.snap(comments=[comment(CR, body), comment(SOURCERY, guide)])
        )
        self.assertEqual(st["CodeRabbit"][0], "reviewed")
        self.assertEqual(st["Sourcery"][0], "reviewed")

    def test_sourcery_budget_then_guide_stays_limited(self):
        guide = "<!-- Generated by sourcery-ai[bot]: start review_guide -->\nReviewer's Guide"
        st = cw.bot_states(
            self.snap(
                comments=[
                    comment(SOURCERY, SOURCERY_BUDGET),
                    comment(SOURCERY, guide, iso(T0 + 7)),
                ]
            )
        )
        self.assertEqual(st["Sourcery"][0], "rate-limited")

    def test_pending_signals(self):
        st = cw.bot_states(self.snap(statuses=[("CodeRabbit", "pending")]))
        self.assertEqual(st["CodeRabbit"][0], "pending")
        st = cw.bot_states(
            self.snap(
                comments=[comment(CR, "Currently processing new changes in this PR.")]
            )
        )
        self.assertEqual(st["CodeRabbit"][0], "pending")

    def test_absent_and_copilot(self):
        st = cw.bot_states(self.snap())
        self.assertEqual(st["CodeRabbit"][0], "absent")
        self.assertEqual(st["Copilot"][0], "absent")
        st = cw.bot_states(self.snap(requested=["Copilot"]))
        self.assertEqual(st["Copilot"][0], "pending")
        # GitHub drops a reviewer from requested_reviewers once they review,
        # so "still requested" means a (re-)review is outstanding.
        st = cw.bot_states(
            self.snap(reviews=[review(COPILOT_BOT)], requested=["Copilot"])
        )
        self.assertEqual(st["Copilot"][0], "pending")
        st = cw.bot_states(self.snap(reviews=[review(COPILOT_BOT)]))
        self.assertEqual(st["Copilot"][0], "reviewed")


class CopilotRule(unittest.TestCase):
    def limited(self, repo, **kw):
        return routes(
            repo,
            checks_=GREEN,
            status_=status(("CodeRabbit", "success")),
            comments=[comment(CR, CR_LIMITED), comment(SOURCERY, SOURCERY_BUDGET)],
            **kw,
        )

    def test_allowed_actor_requests_once_and_keeps_waiting(self):
        table = self.limited(PY)
        table["repos/%s/pulls/7" % PY] = Seq(pr(), pr(requested=["Copilot"]), pr())
        table["repos/%s/pulls/7/reviews?per_page=100" % PY] = Seq(
            [], [], [review(COPILOT_BOT)]
        )
        rc, out, fake, _ = go_cp(PY, table, start=T0 + 420)
        self.assertEqual(len(fake.posts), 1)
        self.assertIn("requested_reviewers", fake.posts[0][3])
        self.assertIn("reviewers[]=copilot-pull-request-reviewer[bot]", fake.posts[0])
        self.assertIn("ACTION: requested Copilot review (", out)
        self.assertEqual(rc, 0)
        self.assertTrue(out.rstrip().endswith("VERDICT: ready"))

    @staticmethod
    def kinds(fake):
        return [p[0] for p in fake.posts]  # "api" = REST POST, "pr" = gh pr edit

    def test_rest_reply_listing_copilot_needs_no_fallback(self):
        rc, out, fake, _ = go_cp(PY, self.limited(PY), "--timeout", "2m", start=T0 + 420)
        self.assertEqual(self.kinds(fake), ["api"])
        self.assertNotIn(TIMELINE % PY, fake.gets)  # (a) is enough: no re-read
        self.assertIn("ACTION: requested Copilot review (REST", out)

    def test_rest_reply_without_copilot_but_timeline_event_needs_no_fallback(self):
        # saiemgilani/dotfiles#27: the REST POST did add Copilot; only the
        # timeline (review_requested Copilot) shows it.
        table = self.limited(PY)
        table["POST"] = NOBODY_ADDED
        table[TIMELINE % PY] = [requested_event(iso(T0 + 421))]
        rc, out, fake, _ = go_cp(PY, table, "--timeout", "2m", start=T0 + 420)
        self.assertEqual(self.kinds(fake), ["api"])
        self.assertIn("ACTION: requested Copilot review (REST", out)

    def test_a_request_removed_afterwards_is_not_confirmed(self):
        # CodeRabbit on #50: review_requested then review_request_removed must not count.
        table = self.limited(PY)
        table["POST"] = NOBODY_ADDED
        removed = {**requested_event(iso(T0 + 422)), "event": "review_request_removed"}
        table[TIMELINE % PY] = [requested_event(iso(T0 + 421)), removed]
        rc, out, fake, _ = go_cp(PY, table, "--timeout", "2m", start=T0 + 420)
        self.assertIn("pr", self.kinds(fake))  # not confirmed: the one GraphQL fallback ran

    def test_rest_reply_without_copilot_but_requested_on_reread_needs_no_fallback(self):
        table = self.limited(PY)
        table["POST"] = NOBODY_ADDED
        table["repos/%s/pulls/7" % PY] = Seq(pr(), pr(requested=["Copilot"]), pr())
        rc, out, fake, _ = go_cp(PY, table, "--timeout", "2m", start=T0 + 420)
        self.assertEqual(self.kinds(fake), ["api"])

    def test_unconfirmed_rest_falls_back_once_then_reverifies(self):
        table = self.limited(PY)
        table["POST"] = NOBODY_ADDED
        # A Copilot request from BEFORE this run's POST, or a human's request
        # after it, must not count.
        table[TIMELINE % PY] = [
            requested_event(T0_ISO),
            requested_event(iso(T0 + 421), who="alice"),
        ]
        # poll 1, re-read after REST, re-read after gh pr edit, poll 2, then gone.
        table["repos/%s/pulls/7" % PY] = Seq(
            pr(), pr(), pr(requested=["Copilot"]), pr(requested=["Copilot"]), pr()
        )
        rc, out, fake, _ = go_cp(PY, table, start=T0 + 420)
        self.assertEqual(self.kinds(fake), ["api", "pr"])
        self.assertEqual(fake.posts[1][:2], ["pr", "edit"])
        self.assertIn("--add-reviewer", fake.posts[1])
        self.assertIn("ACTION: requested Copilot review (gh pr edit", out)
        self.assertEqual(rc, 0)

    def test_fallback_runs_at_most_once_per_head(self):
        table = self.limited(PY)
        table["POST"] = NOBODY_ADDED
        table["repos/%s/commits/%s/check-runs?per_page=100" % (PY, SHA)] = checks(
            run_("slow", status="in_progress")
        )
        table["repos/%s/pulls/7" % PY] = Seq(
            pr(), pr(), pr(requested=["Copilot"]), pr()
        )
        rc, out, fake, clock = go_cp(PY, table, start=T0 + 420)  # runs to --cap
        self.assertTrue(out.rstrip().endswith("VERDICT: ready-capped"))
        self.assertGreaterEqual(clock.t - T0 - 420, 480)
        self.assertEqual(self.kinds(fake).count("pr"), 1)

    def test_both_paths_unverified_asks_user(self):
        table = self.limited(PY)
        table["POST"] = NOBODY_ADDED  # and the re-read shows no Copilot either
        rc, out, fake, _ = go_cp(PY, table, start=T0 + 420)
        self.assertEqual(self.kinds(fake), ["api", "pr"])
        action = [line for line in out.splitlines() if line.startswith("ACTION: Copilot")]
        self.assertEqual(len(action), 1, out)
        self.assertIn("REST:", action[0])
        self.assertIn("gh pr edit:", action[0])
        self.assertEqual(rc, 4)
        self.assertTrue(out.rstrip().endswith("VERDICT: ask-user"))

    def test_both_paths_error_asks_user_with_both_errors(self):
        rc, out, fake, _ = go_cp(PY, self.limited(PY), start=T0 + 420, post_ok=False)
        self.assertEqual(self.kinds(fake), ["api", "pr"])
        action = [line for line in out.splitlines() if line.startswith("ACTION: Copilot")]
        self.assertEqual(len(action), 1, out)
        self.assertIn("HTTP 422", action[0])
        self.assertIn("Could not add reviewer", action[0])
        self.assertEqual(rc, 4)

    def test_requested_copilot_that_never_appears_is_let_go_after_grace(self):
        # POST succeeded but Copilot never shows in requested_reviewers or reviews.
        rc, out, fake, clock = go_cp(PY, self.limited(PY), start=T0 + 420)
        self.assertEqual(len(fake.posts), 1)
        self.assertEqual(rc, 0)
        self.assertTrue(out.rstrip().endswith("VERDICT: ready"))
        self.assertEqual(clock.t, T0 + 420 + 360)  # waited the 6m grace, not --timeout

    def test_env_listed_actor_is_allowed(self):
        table = self.limited(PY, user="helper")
        rc, out, fake, _ = go_cp(
            PY,
            table,
            "--timeout",
            "2m",
            start=T0 + 420,
            env={"SDV_COPILOT_REVIEWERS": "alice, helper"},
        )
        self.assertEqual(len(fake.posts), 1)

    def test_not_allowed_actor_asks(self):
        table = self.limited(PY, user="someone")
        rc, out, fake, _ = go_cp(PY, table, start=T0 + 420)
        self.assertEqual(rc, 4)
        self.assertEqual(fake.posts, [])
        self.assertIn(
            "ACTION: ask the user whether to request a GitHub Copilot review on %s#7"
            % PY,
            out,
        )
        self.assertTrue(out.rstrip().endswith("VERDICT: ask-user"))

    def test_copilot_ask_mode_asks(self):
        rc, _, fake, _ = go_cp(PY, self.limited(PY), "--copilot", "ask", start=T0 + 420)
        self.assertEqual(rc, 4)
        self.assertEqual(fake.posts, [])

    def test_data_repo_never_posts_or_asks(self):
        rc, out, fake, _ = go_cp(DATA, self.limited(DATA), start=T0 + 420)
        self.assertEqual(fake.posts, [])
        self.assertNotIn("ACTION:", out)
        self.assertEqual(rc, 0)

    def test_never_mode(self):
        rc, out, fake, _ = go_cp(
            PY, self.limited(PY), "--copilot", "never", start=T0 + 420
        )
        self.assertEqual(fake.posts, [])
        self.assertEqual(rc, 0)

    def test_under_threshold_waits_then_fires(self):
        table = self.limited(PY, user="someone")
        rc, out, _, clock = go_cp(PY, table, start=T0 + 60)
        self.assertEqual(rc, 4)
        self.assertGreater(clock.t - T0, 360)


NEW = "def456"


class HeadChanges(unittest.TestCase):
    def test_push_mid_wait_restarts_the_cap_clock(self):
        # Push at minute 14; at minute 15 the new head's checks have run 1 minute.
        table = routes(
            PY, checks_=checks(run_("slow", status="in_progress")), reviews=[review(CR)]
        )
        table["repos/%s/pulls/7" % PY] = Seq(*([pr()] * 14), pr(sha=NEW))
        add_head(table, PY, NEW, checks(run_("slow", status="in_progress")))
        rc, out, _, clock = go(PY, table, "--cap", "15m")
        self.assertIn("head moved abc123 -> def456", out)
        self.assertEqual(rc, 0)
        self.assertTrue(out.rstrip().endswith("VERDICT: ready-capped"))
        self.assertEqual(clock.t - T0, 14 * 60 + 15 * 60)

    def test_push_mid_wait_rearms_the_copilot_rule(self):
        # Copilot reviewed the OLD head; after the push both bots are still
        # limited, so the rule must fire again, 6m after the push (not at once).
        limited = [comment(CR, CR_LIMITED), comment(SOURCERY, SOURCERY_BUDGET)]
        table = routes(PY, checks_=GREEN, comments=limited)
        table["repos/%s/pulls/7" % PY] = Seq(
            pr(), pr(requested=["Copilot"]), pr(sha=NEW)
        )
        table["repos/%s/pulls/7/reviews?per_page=100" % PY] = Seq(
            [], [], [review(COPILOT_BOT, iso(T0 + 460), commit_id=SHA)]
        )
        add_head(table, PY, NEW, GREEN, status(("CodeRabbit", "success")))
        rc, out, fake, _ = go_cp(PY, table, "--timeout", "30m", start=T0 + 420)
        self.assertEqual(fake.post_times, [T0 + 420, T0 + 540 + 420])


class Staleness(unittest.TestCase):
    def test_review_of_an_older_commit_waits_out_the_grace(self):
        # Sourcery has no commit status: its review of the previous commit must
        # not count as a review of this head.
        table = routes(
            PY,
            checks_=GREEN,
            status_=status(("CodeRabbit", "success")),
            reviews=[review(CR, commit_id=SHA), review(SOURCERY, commit_id="0ld0ld")],
        )
        rc, out, _, clock = go(PY, table)
        self.assertEqual(rc, 0)
        self.assertTrue(out.rstrip().endswith("VERDICT: ready"))
        self.assertEqual(clock.t - T0, 360)

    def test_bots_grace_flag(self):
        table = routes(PY, checks_=GREEN, reviews=[review(CR)])
        rc, out, _, clock = go(PY, table, "--bots-grace", "0s")
        self.assertEqual((rc, clock.t), (0, T0))
        rc, out, _, clock = go(PY, table, "--bots-grace", "2m")
        self.assertEqual((rc, clock.t - T0), (0, 120))

    def test_an_inline_comment_written_on_an_older_head_is_not_a_review_of_this_one(self):
        # Copilot on dotfiles #28. GitHub moves commit_id forward to the new head;
        # original_commit_id keeps the commit the bot actually commented on.
        def st(**ids):
            snap = {
                "pr": pr(),
                "sha": SHA,
                "comments": [],
                "inline": [dict(inline(1, COPILOT_BOT), **ids)],
                "reviews": [],
                "statuses": [],
            }
            return cw.bot_states(snap)["Copilot"][0]

        self.assertEqual(st(commit_id=SHA, original_commit_id="0ld0ld"), "absent")
        self.assertEqual(st(commit_id=SHA, original_commit_id=SHA), "reviewed")
        self.assertEqual(st(), "reviewed")  # no commit ids: trust it

    def test_bot_states_marks_a_stale_review_absent(self):
        def st(*reviews):
            snap = {
                "pr": pr(),
                "sha": SHA,
                "comments": [],
                "inline": [],
                "reviews": list(reviews),
                "statuses": [],
            }
            return cw.bot_states(snap)["Sourcery"][0]

        self.assertEqual(st(review(SOURCERY, commit_id="0ld0ld")), "absent")
        self.assertEqual(st(review(SOURCERY, commit_id=SHA)), "reviewed")
        self.assertEqual(st(review(SOURCERY)), "reviewed")  # no commit_id: trust it
        self.assertEqual(
            st(
                review(SOURCERY, commit_id=SHA),
                review(SOURCERY, iso(T0 + 60), commit_id="0ld0ld"),
            ),
            "absent",
        )


class UnexpectedErrors(unittest.TestCase):
    def test_bad_payloads_end_in_error_not_a_traceback(self):
        cases = {
            "pr without head": ("repos/%s/pulls/7" % PY, {}),
            "bad json": ("repos/%s/pulls/7" % PY, (0, "<html>not json", "")),
            "bad timestamp": (
                "repos/%s/issues/7/comments?per_page=100" % PY,
                [comment(CR, CR_LIMITED, at="yesterday")],
            ),
        }
        for name, (path, value) in cases.items():
            with self.subTest(name):
                table = routes(PY, checks_=GREEN)
                table[path] = value
                rc, out, _, _ = go(PY, table)
                self.assertEqual(rc, 6)
                errors = [line for line in out.splitlines() if line.startswith("ERROR:")]
                self.assertEqual(len(errors), 1, out)
                self.assertTrue(out.rstrip().endswith("VERDICT: error"))

    def test_keyboard_interrupt_still_propagates(self):
        table = routes(PY)
        table["repos/%s/pulls/7" % PY] = KeyboardInterrupt()
        with self.assertRaises(KeyboardInterrupt):
            go(PY, table)


class GhRetries(unittest.TestCase):
    def test_rate_limit_sleeps_until_reset_capped_and_retries(self):
        table = routes(PY, checks_=GREEN, reviews=[review(CR)], reset=T0 + 1000)
        key = "repos/%s/pulls/7" % PY
        table[key] = Seq(
            (1, "", "gh: API rate limit exceeded for user (HTTP 403)"), pr()
        )
        rc, out, fake, clock = go(PY, table, "--bots-grace", "5m")  # spent by the backoff sleep
        self.assertEqual(clock.sleeps[0], 300)
        self.assertIn("rate_limit", fake.gets)
        self.assertEqual(fake.gets.count(key), 2)
        self.assertEqual(rc, 0)

    def test_rate_limit_backoff_never_sleeps_past_the_timeout(self):
        # Copilot on dotfiles #28: 12 x 300s of backoff must not outlive --timeout 3m.
        table = routes(PY, checks_=GREEN, reviews=[review(CR)], reset=T0 + 1000)
        table["repos/%s/pulls/7" % PY] = (1, "", "gh: API rate limit exceeded (HTTP 403)")
        rc, out, _, clock = go(PY, table, "--timeout", "3m")
        self.assertEqual(rc, 6)
        self.assertIn("--timeout", out)
        self.assertLessEqual(clock.t - T0, 180)

    def test_persistent_error_gives_error_verdict(self):
        table = routes(PY)
        table["repos/%s/pulls/7" % PY] = (1, "", "HTTP 404: Not Found")
        rc, out, _, _ = go(PY, table)
        self.assertEqual(rc, 6)
        self.assertTrue(out.rstrip().endswith("VERDICT: error"))

    def test_gh_output_decodes_as_utf8_not_the_windows_locale(self):
        # sportsdataverse/.github#79 on Windows: a PR body's U+201D (0x9d byte)
        # under the cp1252 locale default raised in the reader -> VERDICT: error.
        raw = '{"body": "\u201cquoted\u201d"}'.encode("utf-8")

        def fake_run(argv, **kw):  # decodes the way subprocess does on Windows
            enc = kw.get("encoding") or "cp1252"
            out = raw.decode(enc, kw.get("errors") or "strict")
            return cw.subprocess.CompletedProcess(argv, 0, out, "")

        real, cw.subprocess.run = cw.subprocess.run, fake_run
        try:
            rc, out, _ = cw._gh(["api", "x"])
        finally:
            cw.subprocess.run = real
        self.assertEqual((rc, json.loads(out)["body"]), (0, "\u201cquoted\u201d"))

    def test_emoji_bot_thread_on_a_cp1252_console_is_not_an_error(self):
        # A cp1252 stdout (Windows without PYTHONUTF8/PYTHONIOENCODING) cannot
        # encode CodeRabbit's emoji: printing the THREAD line raised
        # UnicodeEncodeError and the verdict became `error` instead of
        # bots-unaddressed.
        table = routes(
            PY,
            checks_=GREEN,
            reviews=[review(CR)],
            inline_=[inline(10, CR, "\u26a0\ufe0f Potential issue \U0001f6e0", path="a.py", line=4)],
        )
        fake, clock = FakeGh(table), Clock(T0)
        fake.clock = clock
        buf = io.BytesIO()
        out = io.TextIOWrapper(buf, encoding="cp1252", write_through=True)
        gh = cw.Gh(fake, now=clock.now, sleep=clock.sleep)
        argv = [PY, "--pr", "7", "--interval", "60s"]
        rc = cw.run(argv, gh=gh, now=clock.now, sleep=clock.sleep, env={}, out=out)
        text = buf.getvalue().decode("cp1252")
        self.assertEqual(rc, 5, text)
        self.assertIn("a.py:4", text)



COPILOT_NO_QUOTA = (
    "Copilot was unable to review this pull request because the user who requested the review has "
    "reached their quota limit."
)


def credits(remaining, entitlement=7000, unlimited=False):
    return {
        "quota_reset_date": "2026-11-01",
        "quota_snapshots": {
            "premium_interactions": {
                "remaining": remaining,
                "entitlement": entitlement,
                "unlimited": unlimited,
                "percent_remaining": 100.0 * remaining / entitlement,
            }
        },
    }


class SelfReviewFirst(unittest.TestCase):
    """Owner rule, 2026-11-26: two self-review rounds replace Copilot. By default the fallback asks
    for them (exit 9); --self-reviewed <head> then never requests Copilot. Only an explicit
    --copilot auto|ask, for a PR that gets no self-review, requests it."""

    def limited(self, repo, **kw):
        return CopilotRule.limited(self, repo, **kw)

    def test_without_the_flag_no_request_and_no_credit_read(self):
        table = self.limited(PY)
        table["copilot_internal/user"] = credits(5000)
        rc, out, fake, _ = go(PY, table, start=T0 + 420)
        self.assertEqual(fake.posts, [])
        self.assertNotIn("copilot_internal/user", fake.gets)
        self.assertEqual(rc, 9)
        self.assertIn("--self-reviewed <the pushed head SHA>: Copilot is not requested", out)
        self.assertTrue(out.rstrip().endswith("VERDICT: self-review-first"))

    def test_the_flag_wins_over_an_explicit_copilot_mode(self):
        for mode in ("auto", "ask"):
            rc, out, fake, _ = go(PY, self.limited(PY), "--copilot", mode, "--self-reviewed", SHA, start=T0 + 420)
            self.assertEqual((rc, fake.posts), (0, []), mode)
            self.assertNotIn("ACTION: ask the user", out, mode)

    def test_the_flag_on_the_head_never_requests_copilot(self):
        table = self.limited(PY)
        table["copilot_internal/user"] = credits(5000)
        rc, out, fake, _ = go(PY, table, "--self-reviewed", "ABC12", start=T0 + 420)  # a prefix, any case
        self.assertEqual((rc, fake.posts), (0, []))
        self.assertNotIn("copilot_internal/user", fake.gets)
        self.assertIn("self-reviewed head abc123: no Copilot review", out)
        self.assertTrue(out.rstrip().endswith("VERDICT: ready"))

    def test_the_flag_on_another_head_does_not(self):
        rc, out, fake, _ = go(PY, self.limited(PY), "--self-reviewed", NEW, start=T0 + 420)
        self.assertEqual((rc, fake.posts), (9, []))
        self.assertIn("--self-reviewed def456 is not the head abc123", out)

    # owner rule 2026-12-03: one bot out is enough when the other hasn't reviewed the head
    def one_limited(self, sourcery_reviews=()):
        return routes(
            PY,
            checks_=GREEN,
            status_=status(("CodeRabbit", "success")),
            comments=[comment(CR, CR_LIMITED)],
            reviews=sourcery_reviews,
        )

    def test_one_bot_limited_and_the_other_silent_asks_for_self_review(self):
        rc, out, fake, _ = go(PY, self.one_limited(), start=T0 + 420)
        self.assertEqual((rc, fake.posts), (9, []))
        self.assertIn("CodeRabbit rate-limited", out)
        self.assertTrue(out.rstrip().endswith("VERDICT: self-review-first"))

    def test_an_old_notice_does_not_skip_the_wait_for_the_other_bot(self):
        # a days-old budget notice and a fresh run: the window starts at script start, not the notice
        table = routes(
            PY,
            checks_=GREEN,
            status_=status(("CodeRabbit", "pending")),
            comments=[comment(SOURCERY, SOURCERY_BUDGET, at="2026-10-05T08:00:00Z")],
        )
        rc, out, fake, _ = go(PY, table, "--timeout", "2m", start=T0 + 420)
        self.assertNotEqual(rc, 9)
        self.assertIn("review bots have not reviewed the head", out)  # the rule engaged and waited

    def test_both_limited_then_one_pending_still_waits_from_the_run_start(self):
        s = T0 + 3600
        both = [comment(CR, CR_LIMITED, iso(s - 350)), comment(SOURCERY, SOURCERY_BUDGET, iso(s - 350))]
        cr_back = [comment(CR, "Review in progress", iso(s + 30)), both[1]]
        table = routes(
            PY,
            checks_=GREEN,
            status_=Seq(status(("CodeRabbit", "success")), status(("CodeRabbit", "pending"))),
        )
        table["repos/%s/issues/7/comments?per_page=100" % PY] = Seq(both, cr_back)
        rc, out, fake, clock = go(PY, table, start=s)
        self.assertEqual(rc, 9)
        self.assertGreaterEqual(clock.t - s, 360)  # not at run+60s off the old both-limited start

    def test_one_bot_limited_and_the_other_pending_falls_back_after_the_window(self):
        table = routes(
            PY,
            checks_=GREEN,
            status_=status(("CodeRabbit", "pending")),
            comments=[comment(SOURCERY, SOURCERY_BUDGET)],
        )
        rc, out, fake, _ = go(PY, table, "--bots-limited-after", "1m", start=T0 + 420)
        self.assertEqual((rc, fake.posts), (9, []))
        self.assertIn("CodeRabbit pending, Sourcery rate-limited", out)

    def test_one_bot_limited_and_the_other_reviewed_the_head_needs_no_fallback(self):
        table = self.one_limited([review(SOURCERY, body="Looks good", commit_id=SHA)])
        rc, out, fake, _ = go(PY, table, start=T0 + 420)
        self.assertEqual((rc, fake.posts), (0, []))
        self.assertNotIn("self-review", out)

    def test_a_malformed_flag_is_a_usage_error(self):
        with (
            self.assertRaises(SystemExit) as cm,
            contextlib.redirect_stderr(io.StringIO()),
        ):
            go(PY, self.limited(PY), "--self-reviewed", "HEAD", start=T0 + 420)
        self.assertEqual(cm.exception.code, 6)

    def test_never_mode_needs_no_flag(self):
        rc, out, fake, _ = go(PY, self.limited(PY), "--copilot", "never", start=T0 + 420)
        self.assertEqual((rc, fake.posts), (0, []))
        self.assertTrue(out.rstrip().endswith("VERDICT: ready"))

    def test_copilot_reviewed_this_head_needs_no_flag(self):
        table = self.limited(PY, reviews=[review(COPILOT_BOT)])
        rc, out, fake, _ = go(PY, table, start=T0 + 420)
        self.assertEqual((rc, fake.posts), (0, []))
        self.assertTrue(out.rstrip().endswith("VERDICT: ready"))

    def test_bots_not_limited_needs_no_flag(self):
        rc, out, fake, _ = go(PY, routes(PY, checks_=GREEN, reviews=[review(CR)]))
        self.assertEqual((rc, fake.posts), (0, []))
        self.assertTrue(out.rstrip().endswith("VERDICT: ready"))

    def test_data_repo_needs_no_flag(self):
        rc, out, fake, _ = go(DATA, self.limited(DATA), start=T0 + 420)
        self.assertEqual((rc, fake.posts), (0, []))
        self.assertTrue(out.rstrip().endswith("VERDICT: ready"))

    def test_a_refusal_on_the_head_still_means_the_self_review(self):
        table = self.limited(PY, reviews=[review(COPILOT_BOT, body=COPILOT_NO_QUOTA)])
        rc, out, fake, _ = go(PY, table, start=T0 + 420)
        self.assertEqual((rc, fake.posts), (9, []))

    def test_a_push_after_the_self_review_needs_a_new_one(self):
        table = self.limited(PY)
        table["repos/%s/commits/%s/check-runs?per_page=100" % (PY, SHA)] = checks(
            run_("slow", status="in_progress")
        )
        table["repos/%s/pulls/7" % PY] = Seq(pr(), pr(), pr(sha=NEW))  # two polls on the reviewed head
        add_head(table, PY, NEW, GREEN, status(("CodeRabbit", "success")))
        rc, out, fake, _ = go(PY, table, "--self-reviewed", SHA, "--timeout", "30m", start=T0 + 420)
        self.assertEqual((rc, fake.posts), (9, []))
        self.assertIn("--self-reviewed abc123 is not the head def456", out)
        self.assertEqual(out.count("self-reviewed head abc123: no Copilot review"), 1)  # once per head

    def test_a_stale_flag_rules_copilot_out_even_with_an_explicit_mode(self):
        # Round 2 on #74: `--copilot auto --self-reviewed <old head>` (the #73 documented line) fell
        # through to the Copilot request after a push. Any --self-reviewed means the PR gets the rounds.
        table = self.limited(PY)
        table["repos/%s/commits/%s/check-runs?per_page=100" % (PY, SHA)] = checks(
            run_("slow", status="in_progress")
        )
        table["repos/%s/pulls/7" % PY] = Seq(pr(), pr(sha=NEW))
        add_head(table, PY, NEW, GREEN, status(("CodeRabbit", "success")))
        rc, out, fake, _ = go(PY, table, "--copilot", "auto", "--self-reviewed", SHA, "--timeout", "30m", start=T0 + 420)
        self.assertEqual((rc, fake.posts), (9, []))
        self.assertIn("--self-reviewed abc123 is not the head def456", out)

    def test_under_the_limit_still_waits_without_the_flag(self):
        rc, _, _, clock = go(PY, self.limited(PY), start=T0 + 60)
        self.assertEqual(rc, 9)
        self.assertGreater(clock.t - T0, 360)


class CopilotCredits(unittest.TestCase):
    """sportsdataverse-py #764 (2026-10-11): Copilot was requested with 171 of 7,000 premium
    credits left and answered with a quota refusal -- which bot_states read as a review."""

    def limited(self, repo, **kw):
        return CopilotRule.limited(self, repo, **kw)

    def test_quota_refusal_is_not_a_review(self):
        snap = BotStates.snap(BotStates(), reviews=[review(COPILOT_BOT, body=COPILOT_NO_QUOTA)])
        self.assertEqual(cw.bot_states(snap)["Copilot"][0], "no-credits")

    def test_low_credits_mean_self_review_not_a_request(self):
        table = self.limited(PY)
        table["copilot_internal/user"] = credits(171)
        rc, out, fake, _ = go_cp(PY, table, start=T0 + 420)
        self.assertEqual(fake.posts, [])
        self.assertEqual(rc, 8)
        self.assertIn("171 of 7000", out)
        self.assertIn("ACTION: run a self-review", out)
        self.assertIn("to wait for CI only, rerun with --copilot never", out)  # not a loop
        self.assertTrue(out.rstrip().endswith("VERDICT: self-review"))

    def test_refusal_already_on_the_head_means_self_review(self):
        table = self.limited(PY, reviews=[review(COPILOT_BOT, body=COPILOT_NO_QUOTA)])
        rc, out, fake, _ = go_cp(PY, table, start=T0 + 420)
        self.assertEqual(fake.posts, [])
        self.assertEqual(rc, 8)
        self.assertIn("quota", out)

    def test_enough_credits_still_requests(self):
        table = self.limited(PY)
        table["copilot_internal/user"] = credits(5000)
        rc, out, fake, _ = go_cp(PY, table, "--timeout", "2m", start=T0 + 420)
        self.assertEqual(len(fake.posts), 1)
        self.assertIn("ACTION: requested Copilot review (", out)

    def test_threshold_is_configurable(self):
        table = self.limited(PY)
        table["copilot_internal/user"] = credits(5000)
        rc, out, fake, _ = go_cp(PY, table, start=T0 + 420, env={"SDV_COPILOT_MIN_CREDITS": "6000"})
        self.assertEqual(fake.posts, [])
        self.assertEqual(rc, 8)

    def test_refusal_after_our_request_is_not_ready(self):
        """Copilot was requested, then answered with a refusal: that is no review (Sourcery on #52)."""
        table = self.limited(PY)
        table["copilot_internal/user"] = credits(5000)
        table["repos/%s/pulls/7" % PY] = Seq(pr(), pr(requested=["Copilot"]), pr())
        table["repos/%s/pulls/7/reviews?per_page=100" % PY] = Seq(
            [], [], [review(COPILOT_BOT, at="2026-10-09T08:20:00Z", body=COPILOT_NO_QUOTA)]
        )
        rc, out, fake, _ = go_cp(PY, table, start=T0 + 420)
        self.assertEqual(len(fake.posts), 1)
        self.assertEqual(rc, 8)
        self.assertTrue(out.rstrip().endswith("VERDICT: self-review"))

    def test_bad_credit_floor_falls_back_to_the_default(self):
        for bad in ("lots", "nan"):
            table = self.limited(PY)
            table["copilot_internal/user"] = credits(171)
            rc, out, fake, _ = go_cp(PY, table, start=T0 + 420, env={"SDV_COPILOT_MIN_CREDITS": bad})
            self.assertEqual(rc, 8, bad)
            self.assertEqual(fake.posts, [], bad)


class CatchUpMergeRule(unittest.TestCase):
    """SKILL.md: catch-up merges re-test only the overlap; Phase 2 points there."""

    def test_rule_in_phase_8_and_pointer_in_phase_2(self):
        sk = (
            pathlib.Path(__file__).resolve().parent.parent
            / "skills"
            / "sdv-ship"
            / "SKILL.md"
        ).read_text(encoding="utf-8")
        p2, p3 = sk.index("\n## Phase 2"), sk.index("\n## Phase 3")
        p8, p9 = sk.index("\n## Phase 8"), sk.index("\n## Phase 9")
        rule = sk.index("\n### Catch-up merges")
        self.assertTrue(p8 < rule < p9)
        self.assertIn("*Catch-up merges*", sk[p2:p3])
        body = sk[rule:p9]
        for needle in (
            "comm -12",
            "--no-renames HEAD^2...HEAD^1",
            "pre=$(git rev-parse HEAD)",
            "--only <group>",
            "No pytest",
            "skip pytest",
            "once per PR",
            "#1319",
        ):
            self.assertIn(needle, body)
        # step 4 no longer re-runs the full suite after a rebase
        self.assertNotIn("uv run pytest", sk[sk.index("\n### 4. Re-verify") : rule])


class MainRed(unittest.TestCase):
    """Owner rule 4: never merge onto a red default branch, unless the PR fixes it (--fixes-main)."""

    RULES = "repos/%s/rules/branches/main?per_page=100" % PY
    MAIN_RUNS = "repos/%s/commits/%s/check-runs?per_page=100" % (PY, MAIN_SHA)
    # `pytest` also runs on the PR (GREEN), so it gates it; `lint` does not
    RED = checks(run_("pytest", "failure", id=90), run_("lint", id=91))

    def ready_table(self, **kw):
        return routes(PY, checks_=GREEN, status_=status(("CodeRabbit", "success")), reviews=[review(CR)], **kw)

    def test_red_main_stops_with_main_red(self):
        rc, out, _, _ = go(PY, self.ready_table(main_checks=self.RED))
        self.assertEqual(rc, 10, out)
        self.assertIn("MAIN RED: main@def456: pytest", out)
        self.assertNotIn("MAIN RED: main@def456: lint", out)
        self.assertIn("rerun ci_wait.py", out)
        self.assertIn("--fixes-main", out)
        self.assertTrue(out.rstrip().endswith("VERDICT: main-red"))

    def test_fixes_main_keeps_ready_and_lists_the_red_checks(self):
        rc, out, _, _ = go(PY, self.ready_table(main_checks=self.RED), "--fixes-main")
        self.assertEqual(rc, 0, out)
        self.assertIn("MAIN RED: main@def456: pytest", out)
        self.assertTrue(out.rstrip().endswith("VERDICT: ready"))

    def test_fixes_main_also_lists_pending_checks(self):
        main = checks(run_("pytest", "failure", id=90), run_("ruff + mypy", status="in_progress", id=93))
        rc, out, _, _ = go(PY, self.ready_table(main_checks=main), "--fixes-main")
        self.assertEqual(rc, 0, out)
        self.assertIn("MAIN RED: main@def456: pytest", out)
        self.assertIn("MAIN PENDING: main@def456: ruff + mypy", out)

    def test_green_main_is_ready_and_reads_the_base_head(self):
        rc, out, fake, _ = go(PY, self.ready_table())
        self.assertEqual(rc, 0, out)
        self.assertNotIn("MAIN RED", out)
        self.assertIn(self.MAIN_RUNS, fake.gets)

    def test_a_red_cron_only_check_on_main_does_not_block(self):
        # sdv-py: no required checks. The cron suite's red `pytest` shares its name with a PR check
        # (GREEN), so only the event filter keeps it out, not the name filter.
        cron = checks(
            run_("pytest", id=92, suite=20),
            run_("pytest", "failure", id=90, suite=30),
            run_("pytest --live (ubuntu / py3.13.2)", "failure", id=91, suite=30),
        )
        rc, out, _, _ = go(PY, self.ready_table(main_checks=cron, main_events=[(20, "push"), (30, "schedule")]))
        self.assertEqual(rc, 0, out)
        self.assertNotIn("MAIN RED", out)
        self.assertTrue(out.rstrip().endswith("VERDICT: ready"))

    def test_cancelled_skipped_neutral_action_required_stale_on_main_are_not_red(self):
        for conclusion in ("cancelled", "skipped", "neutral", "action_required", "stale"):
            with self.subTest(conclusion):
                main = checks(run_("pytest", conclusion, id=90))
                rc, out, _, _ = go(PY, self.ready_table(main_checks=main))
                self.assertEqual(rc, 0, out)

    def test_startup_failure_on_main_is_red(self):
        rc, out, _, _ = go(PY, self.ready_table(main_checks=checks(run_("pytest", "startup_failure", id=90))))
        self.assertEqual(rc, 10, out)
        self.assertIn("MAIN RED: main@def456: pytest", out)

    def test_a_completed_action_required_run_on_main_is_pending(self):
        # waiting on an approval: not red, but it must not vanish either
        rc, out, _, _ = go(PY, self.ready_table(main_checks=checks(run_("pytest", "action_required", id=90))))
        self.assertEqual(rc, 0, out)
        self.assertIn("MAIN PENDING: main@def456: pytest", out)
        self.assertTrue(out.rstrip().endswith("VERDICT: ready"))

    def test_timed_out_on_main_is_red(self):
        rc, out, _, _ = go(PY, self.ready_table(main_checks=checks(run_("pytest", "timed_out", id=90))))
        self.assertEqual(rc, 10, out)

    def test_a_required_red_commit_status_on_main(self):
        prot = {"required_status_checks": {"contexts": ["ci/legacy"], "checks": []}}
        table = self.ready_table(main_status=status(("ci/legacy", "error")), protection=prot)
        rc, out, _, _ = go(PY, table)
        self.assertEqual(rc, 10, out)
        self.assertIn("MAIN RED: main@def456: ci/legacy", out)

    def test_an_unrequired_red_deploy_status_on_main_does_not_block(self):
        # R packages: Vercel posts a preview status on PRs and the production deploy on main. A failed
        # production deploy clears only with a new deploy (a merge): counting it would block every PR.
        table = routes(
            PY,
            checks_=checks(run_("R-CMD-check", id=1)),
            status_=status(("CodeRabbit", "success"), ("Vercel", "success")),
            reviews=[review(CR)],
            main_checks=checks(run_("R-CMD-check", id=90, suite=20)),
            main_status=status(("Vercel", "failure")),
            main_events=[(20, "push")],
        )
        rc, out, _, _ = go(PY, table)
        self.assertEqual(rc, 0, out)
        self.assertNotIn("MAIN RED", out)

    def test_newest_run_wins_on_main_and_pending_is_a_note(self):
        # a failed run then an in-progress re-run of the same job: not red, but pending
        main = checks(run_("pytest", "failure", id=90), run_("pytest", status="in_progress", id=92))
        rc, out, _, _ = go(PY, self.ready_table(main_checks=main))
        self.assertEqual(rc, 0, out)
        self.assertIn("MAIN PENDING: main@def456: pytest", out)
        self.assertTrue(out.rstrip().endswith("VERDICT: ready"))
        rerun = checks(run_("pytest", status="in_progress", id=90), run_("pytest", "failure", id=92))
        rc, out, _, _ = go(PY, self.ready_table(main_checks=rerun))
        self.assertEqual(rc, 10, out)

    def test_red_names_are_listed_once(self):
        main = checks(run_("pytest", "failure", id=90, suite=1), run_("pytest", "failure", id=91, suite=2))
        rc, out, _, _ = go(PY, self.ready_table(main_checks=main))
        self.assertEqual(rc, 10, out)
        self.assertEqual(out.count("MAIN RED: main@def456: pytest"), 1)

    RED_LINT = checks(run_("pytest", id=90), run_("lint", "failure", id=91))  # the PR never runs `lint`

    def test_classic_protection_contexts_count(self):
        prot = {"required_status_checks": {"contexts": ["lint"], "checks": []}}
        rc, out, _, _ = go(PY, self.ready_table(main_checks=self.RED_LINT, protection=prot))
        self.assertEqual(rc, 10, out)

    def test_classic_protection_checks_count(self):
        prot = {"required_status_checks": {"contexts": [], "checks": [{"context": "lint", "app_id": 15368}]}}
        rc, out, _, _ = go(PY, self.ready_table(main_checks=self.RED_LINT, protection=prot))
        self.assertEqual(rc, 10, out)

    def test_ruleset_required_checks_count(self):
        rules = [{"type": "required_status_checks", "parameters": {"required_status_checks": [{"context": "lint"}]}}]
        rc, out, _, _ = go(PY, self.ready_table(main_checks=self.RED_LINT, rules=rules))
        self.assertEqual(rc, 10, out)
        rc, out, _, _ = go(PY, self.ready_table(main_checks=self.RED_LINT))
        self.assertEqual(rc, 0, out)  # not required and not on the PR: ignored

    def test_required_checks_add_to_the_pr_checks_not_replace_them(self):
        # required checks are often PR-only jobs; a red push `pytest` on main still blocks
        prot = {"required_status_checks": {"contexts": ["pr-lint"], "checks": []}}
        rc, out, _, _ = go(PY, self.ready_table(main_checks=self.RED, protection=prot))
        self.assertEqual(rc, 10, out)
        self.assertIn("MAIN RED: main@def456: pytest", out)

    def test_an_unreadable_ruleset_endpoint_falls_back_to_the_pr_checks(self):
        table = self.ready_table(main_checks=self.RED)
        table[self.RULES] = (1, "", "HTTP 403: Upgrade to GitHub Pro")
        rc, out, fake, _ = go(PY, table)
        self.assertEqual(rc, 10, out)
        self.assertEqual(fake.gets.count(self.RULES), 1)  # one try, no retry

    def test_a_failed_branch_read_is_an_error(self):
        table = self.ready_table()
        table["repos/%s/branches/main" % PY] = (1, "", "HTTP 404: Branch not found")
        rc, out, _, _ = go(PY, table)
        self.assertEqual(rc, 6, out)
        self.assertTrue(out.rstrip().endswith("VERDICT: error"))

    def test_more_than_100_check_runs_on_main_paginate(self):
        page1 = checks(*[run_("job-%03d" % k, id=100 + k) for k in range(100)])
        table = self.ready_table(main_checks=page1)
        table[self.MAIN_RUNS + "&page=2"] = checks(run_("pytest", "failure", id=500))
        rc, out, _, _ = go(PY, table)
        self.assertEqual(rc, 10, out)
        self.assertIn("MAIN RED: main@def456: pytest", out)

    def test_a_failing_pr_check_wins_over_main_red(self):
        table = routes(PY, checks_=checks(run_("pytest", "failure")), main_checks=self.RED)
        rc, out, _, _ = go(PY, table)
        self.assertEqual(rc, 1, out)
        self.assertNotIn("MAIN RED", out)

    def test_ready_capped_is_gated_too(self):
        table = self.ready_table(main_checks=self.RED)
        table["repos/%s/commits/%s/check-runs?per_page=100" % (PY, SHA)] = checks(
            run_("pytest", status="in_progress")
        )
        rc, out, _, _ = go(PY, table, "--cap", "1m")
        self.assertEqual(rc, 10, out)
        self.assertIn("PENDING: pytest", out)

    def test_a_stacked_pr_is_not_checked(self):
        # a child PR on a feature branch: that branch's head is the parent PR's, failures and all
        stacked = {**pr(), "base": {"ref": "feat/parent", "repo": {"default_branch": "main"}}}
        rc, out, fake, _ = go(PY, self.ready_table(pr_=stacked, main_checks=self.RED))
        self.assertEqual(rc, 0, out)
        self.assertFalse([g for g in fake.gets if "/branches/" in g])

    def test_the_default_branch_comes_from_the_pr_payload(self):
        pr_ = {**pr(), "base": {"ref": "main", "repo": {"default_branch": "main"}}}
        rc, out, fake, _ = go(PY, self.ready_table(pr_=pr_, main_checks=self.RED))
        self.assertEqual(rc, 10, out)
        self.assertNotIn("repos/%s" % PY, fake.gets)  # no extra repo read

    def test_sdv_py_shape_nightly_suite_and_skipped_pr_jobs_do_not_block(self):
        # sportsdataverse-py: the PR carries quality.yml's nightly-only jobs as skipped; main's head has the
        # push suites (green) plus a schedule suite whose `coverage delta` failed
        pr_checks = checks(
            run_("ruff + mypy", id=1, suite=10),
            run_("coverage delta (offline suite)", "skipped", id=2, suite=10),
            run_("publish coverage badge (main only)", "skipped", id=3, suite=10),
            run_("pytest (offline, parallel)", id=4, suite=11),
        )
        main = checks(
            run_("ruff + mypy", id=90, suite=20),
            run_("coverage delta (offline suite)", "skipped", id=91, suite=20),
            run_("pytest (offline, parallel)", id=92, suite=21),
            run_("ruff + mypy", "failure", id=95, suite=30),  # a PR check's name: only the event filter drops it
            run_("coverage delta (offline suite)", "failure", id=96, suite=30),
        )
        events = [(20, "push"), (21, "push"), (30, "schedule")]
        table = routes(PY, checks_=pr_checks, status_=status(("CodeRabbit", "success")), reviews=[review(CR)],
                       main_checks=main, main_events=events)
        rc, out, _, _ = go(PY, table)
        self.assertEqual(rc, 0, out)
        self.assertNotIn("MAIN RED", out)
        self.assertTrue(out.rstrip().endswith("VERDICT: ready"))

    def test_a_skipped_pr_job_is_not_a_gating_name(self):
        # same name failed in a PUSH suite on main: only the PR's skip keeps it out
        pr_checks = checks(run_("pytest", id=1), run_("coverage delta (offline suite)", "skipped", id=2))
        main = checks(run_("pytest", id=90), run_("coverage delta (offline suite)", "failure", id=91))
        table = routes(PY, checks_=pr_checks, status_=status(("CodeRabbit", "success")), reviews=[review(CR)],
                       main_checks=main, main_events=[(1, "push")])
        rc, out, _, _ = go(PY, table)
        self.assertEqual(rc, 0, out)

    def test_cfbfastr_shape_green_push_and_red_schedule_of_one_job(self):
        # cfbfastR: weekly url-check / R-CMD-check schedule runs land on main's head next to the push runs
        for events in ([(20, "push"), (30, "schedule")], [(20, "push"), (30, "workflow_dispatch")]):
            with self.subTest(events[1][1]):
                main = checks(run_("url-check", id=90, suite=20), run_("url-check", "failure", id=95, suite=30))
                table = routes(PY, checks_=checks(run_("url-check", id=1)), status_=status(("CodeRabbit", "success")),
                               reviews=[review(CR)], main_checks=main, main_events=events)
                rc, out, _, _ = go(PY, table)
                self.assertEqual(rc, 0, out)
        # the same pair with both suites from push: the red one is a real red
        table = routes(PY, checks_=checks(run_("url-check", id=1)), status_=status(("CodeRabbit", "success")),
                       reviews=[review(CR)], main_checks=main, main_events=[(20, "push"), (30, "push")])
        rc, out, _, _ = go(PY, table)
        self.assertEqual(rc, 10, out)

    def test_a_non_actions_suite_is_kept(self):
        # a suite missing from actions/runs belongs to another app (e.g. a hosted CI): it still counts
        main = checks(run_("pytest", "failure", id=90, suite=40))
        rc, out, _, _ = go(PY, self.ready_table(main_checks=main, main_events=[(20, "push")]))
        self.assertEqual(rc, 10, out)

    def test_a_pr_with_no_gating_checks_falls_back_to_every_push_check(self):
        # every workflow path-filtered: the PR reaches ready-capped with no checks of its own
        main = checks(run_("pytest", "failure", id=90, suite=20), run_("nightly", "failure", id=91, suite=30))
        table = routes(PY, checks_=checks(), status_=status(("CodeRabbit", "success")), reviews=[review(CR)],
                       main_checks=main, main_events=[(20, "push"), (30, "schedule")])
        rc, out, _, _ = go(PY, table, "--cap", "1m")
        self.assertEqual(rc, 10, out)
        self.assertIn("MAIN RED: main@def456: pytest", out)
        self.assertNotIn("nightly", out)

    def test_a_default_branch_with_a_slash_is_url_encoded(self):
        pr_ = {**pr(), "base": {"ref": "release/v1", "repo": {"default_branch": "release/v1"}}}
        table = self.ready_table(pr_=pr_, main_checks=self.RED)
        table["repos/%s/branches/release%%2Fv1" % PY] = table.pop("repos/%s/branches/main" % PY)
        table["repos/%s/rules/branches/release%%2Fv1?per_page=100" % PY] = table.pop(self.RULES)
        rc, out, _, _ = go(PY, table)
        self.assertEqual(rc, 10, out)
        self.assertIn("MAIN RED: release/v1@def456: pytest", out)

    def pr_table(self, pr_checks, main, events, **kw):
        return routes(PY, checks_=pr_checks, status_=status(("CodeRabbit", "success")), reviews=[review(CR)],
                      main_checks=main, main_events=events, **kw)

    def test_off_pr_events_do_not_block_but_release_does(self):
        # game-on-paper-app: flag-evidence.yml runs on workflow_run with job `evidence`, like pr-evidence.yml's
        main = checks(run_("pytest", id=90, suite=20), run_("evidence", "failure", id=91, suite=30))
        pr_checks = checks(run_("evidence", id=1), run_("pytest", id=2))
        events = ("schedule", "workflow_dispatch", "workflow_run", "repository_dispatch", "watch", "dynamic")
        events += ("pull_request_target", "issues", "issue_comment", "label", "pull_request_review")
        for event, rc_want in [(e, 0) for e in events] + [("release", 10), ("push", 10), ("merge_group", 10)]:
            with self.subTest(event):
                rc, out, _, _ = go(PY, self.pr_table(pr_checks, main, [(20, "push"), (30, event)]))
                self.assertEqual(rc, rc_want, out)

    def test_runs_about_another_pr_or_issue_do_not_block(self):
        # pull_request_target / issue_comment runs carry the default branch's head SHA, but their
        # failures are about another PR or issue; a PR check of the same name must not pull them in
        main = checks(run_("pytest", id=90, suite=20), run_("pytest", "failure", id=91, suite=30))
        for event in ("pull_request_target", "issue_comment"):
            with self.subTest(event):
                rc, out, _, _ = go(PY, self.pr_table(GREEN, main, [(20, "push"), (30, event)]))
                self.assertEqual(rc, 0, out)
        rc, out, _, _ = go(PY, self.pr_table(GREEN, main, [(20, "push"), (30, "release")]))
        self.assertEqual(rc, 10, out)

    def test_a_red_merge_queue_suite_on_main_blocks(self):
        # a merge_group run tested exactly the commit that landed on main
        main = checks(run_("pytest", id=90, suite=20), run_("pytest", "failure", id=91, suite=30))
        rc, out, _, _ = go(PY, self.pr_table(GREEN, main, [(20, "push"), (30, "merge_group")]))
        self.assertEqual(rc, 10, out)
        self.assertIn("MAIN RED: main@def456: pytest (run 1030)", out)

    def test_a_green_rulesets_read_is_one_call(self):
        rc, out, fake, _ = go(PY, self.ready_table())
        self.assertEqual(rc, 0, out)
        self.assertEqual(fake.gets.count(self.RULES), 1)

    def test_a_garbled_rulesets_reply_is_read_again_not_dropped(self):
        # a 200 with a garbled body must not read as "no rulesets" (fail open): get() reads it again
        rules = [{"type": "required_status_checks", "parameters": {"required_status_checks": [{"context": "lint"}]}}]
        table = self.ready_table(main_checks=self.RED_LINT)
        table[self.RULES] = Seq((0, "{not json", ""), (0, json.dumps(rules), ""))
        rc, out, fake, _ = go(PY, table)
        self.assertEqual(rc, 10, out)
        self.assertIn("MAIN RED: main@def456: lint", out)
        self.assertEqual(fake.gets.count(self.RULES), 2)

    def test_a_failed_rulesets_read_fails_closed(self):
        # only the no-rulesets-on-this-plan 403 reads as "none"; anything else is an error
        table = self.ready_table()
        table[self.RULES] = (1, "", "HTTP 502: Bad Gateway")
        rc, out, _, _ = go(PY, table)
        self.assertEqual(rc, 6, out)
        self.assertTrue(out.rstrip().endswith("VERDICT: error"))

    def test_a_dispatched_green_retry_does_not_clear_a_red_push_run(self):
        main = checks(run_("pytest", "failure", id=90, suite=20), run_("pytest", id=99, suite=30))
        rc, out, _, _ = go(PY, self.pr_table(checks(run_("pytest", id=1)), main, [(20, "push"), (30, "workflow_dispatch")]))
        self.assertEqual(rc, 10, out)

    def test_two_push_suites_older_red(self):
        # the key is (suite, name): a newer green run of the same job in another push suite does not hide the red
        main = checks(run_("url-check", "failure", id=90, suite=20), run_("url-check", id=95, suite=30))
        rc, out, _, _ = go(PY, self.pr_table(checks(run_("url-check", id=1)), main, [(20, "push"), (30, "push")]))
        self.assertEqual(rc, 10, out)

    def test_the_red_run_id_is_printed_for_a_rerun(self):
        main = checks(run_("pytest", "failure", id=90, suite=20))
        rc, out, _, _ = go(PY, self.pr_table(GREEN, main, [(20, "push")]))
        self.assertEqual(rc, 10, out)
        self.assertIn("MAIN RED: main@def456: pytest (run 1020)", out)
        self.assertIn("gh run rerun --failed", out)
        # not in actions/runs (another app): the id comes from details_url when it has one
        other = {**run_("pytest", "failure", id=90, suite=40), "details_url": "https://github.com/o/r/actions/runs/555/job/1"}
        rc, out, _, _ = go(PY, self.pr_table(GREEN, checks(other), [(20, "push")]))
        self.assertIn("MAIN RED: main@def456: pytest (run 555)", out)

    def test_workflow_runs_on_main_paginate(self):
        # the schedule suite is on page 2: an unpaged read would keep its red run
        table = self.pr_table(GREEN, checks(run_("pytest", id=90, suite=20), run_("pytest", "failure", id=95, suite=30)),
                              [(100 + k, "push") for k in range(100)])
        table["repos/%s/actions/runs?head_sha=%s&per_page=100&page=2" % (PY, MAIN_SHA)] = {
            "total_count": 101, "workflow_runs": [{"id": 1030, "check_suite_id": 30, "event": "schedule"}]
        }
        rc, out, _, _ = go(PY, table)
        self.assertEqual(rc, 0, out)

    def test_an_unreadable_actions_runs_fails_closed(self):
        table = self.ready_table()
        table["repos/%s/actions/runs?head_sha=%s&per_page=100" % (PY, MAIN_SHA)] = (1, "", "HTTP 403: Resource not accessible")
        rc, out, _, _ = go(PY, table)
        self.assertEqual(rc, 6, out)

    def test_the_empty_set_fallback_does_not_count_unrequired_statuses(self):
        table = routes(PY, checks_=checks(), status_=status(("CodeRabbit", "success")), reviews=[review(CR)],
                       main_checks=checks(run_("pytest", id=90, suite=20)), main_status=status(("codecov/project", "failure")),
                       main_events=[(20, "push")])
        rc, out, _, _ = go(PY, table, "--cap", "1m")
        self.assertEqual(rc, 0, out)
        self.assertTrue(out.rstrip().endswith("VERDICT: ready-capped"))

    def sha_run(self, table, sha):
        clock, out, fake = Clock(T0), io.StringIO(), FakeGh(table)
        gh = cw.Gh(fake, now=clock.now, sleep=clock.sleep)
        rc = cw.run([PY, "--sha", sha, "--interval", "60s"], gh=gh, now=clock.now, sleep=clock.sleep, env={}, out=out)
        return rc, out.getvalue(), fake

    def test_sha_mode_checks_the_default_branch(self):
        rc, out, fake = self.sha_run(routes(PY, checks_=GREEN, main_checks=self.RED), SHA)
        self.assertEqual(rc, 10, out)
        self.assertIn("repos/%s" % PY, fake.gets)  # the default branch lookup

    def test_sha_mode_on_the_base_head_itself_is_not_main_red(self):
        # waiting on main's own head: its own checks give the verdict
        table = add_head(routes(PY), PY, MAIN_SHA, GREEN)
        rc, out, fake = self.sha_run(table, MAIN_SHA)
        self.assertEqual(rc, 0, out)
        self.assertNotIn(self.RULES, fake.gets)


if __name__ == "__main__":
    unittest.main()
