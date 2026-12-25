"""Offline tests for ecosystem_status.py (stdlib unittest, no network).

Run: python -m unittest discover -s .github/scripts/tests

Ruling map (each has at least one test that goes red when the rule is broken):
  R-SV-4  idle never red, season windows ........ SeasonWindow, StateMachine.test_idle_is_never_red
  R-SV-8  failing = failure newer than the data . StateMachine.*failing*, Summary.test_non_update_workflow_*
  R-SV-9  through from play-level tags .......... Summary.test_through_tags_limit_through_season
  R-SV-10 empty tags last ....................... Summary.test_release_tags_stalest_first_empty_last
  R-SV-11 producers[].tags is a count ........... Summary.test_tags_is_a_count_with_names_beside_it
  R-SV-12 freshness from play-level tags ........ Summary.test_freshness_follows_play_level_tags
  R-SV-13 API errors never become output ........ GhErrors, Collect
  R-SV-14 completion time, disabled, forks, drafts StateMachine.test_compares_completion_*, Snapshot*
  R-SV-16 per-tag state never changes producer state TagLevel.test_stalled_tag_inside_fresh_producer
  R-SV-17 schema is additive (sdv-db #416, sdv-web) . TagLevel.test_existing_fields_unchanged
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import unittest
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import ecosystem_status as es  # noqa: E402

PRODUCERS = HERE.parents[2] / "status" / "producers.json"
NOW = datetime(2026, 9, 30, 12, tzinfo=timezone.utc)
REPO = "sportsdataverse/r"


def wf(name, file, conclusion=None, created_at=None, completed_at=None, state="active"):
    return {
        "name": name,
        "file": f".github/workflows/{file}",
        "run_id": None,
        "conclusion": conclusion,
        "created_at": created_at,
        "completed_at": completed_at or created_at,
        "age_days": None,
        "url": f"https://github.com/x/actions/workflows/{file}",
        "event": "schedule" if conclusion else None,
        "state": state,
    }


def api_run(rid, file, conclusion, created, completed=None, *, status="completed", event="schedule", head=REPO):
    return {
        "id": rid,
        "name": file,
        "path": f".github/workflows/{file}",
        "status": status,
        "conclusion": conclusion,
        "created_at": created,
        "updated_at": completed or created,
        "html_url": f"https://github.com/{REPO}/actions/runs/{rid}",
        "event": event,
        "head_repository": {"full_name": head} if head else None,
    }


class FakeGh:
    """Stands in for es.gh: first route whose prefix matches wins; errors raise."""

    def __init__(self, routes, errors=()):
        self.routes, self.errors, self.calls = routes, errors, []

    def __call__(self, path, paginate=False, pages_cap=5):
        self.calls.append(path)
        for prefix in self.errors:
            if path.startswith(prefix):
                raise es.GhError(path)
        for prefix, payload in self.routes:
            if path.startswith(prefix):
                return payload
        return None


def rel(newest, season, n=1):
    return {
        "published_at": "2025-01-01T00:00:00Z",
        "assets": n,
        "asset_bytes": 1,
        "newest_asset_at": newest,
        "max_season": season,
    }


def repo(full, wfs, releases=None):
    return {
        "full_name": full,
        "private": False,
        "open_prs": [],
        "open_issues": 0,
        "stale_unassigned_issues": [],
        "workflows": {w["name"]: w for w in wfs},
        "red_workflows": [w["name"] for w in wfs if w["conclusion"] == "failure"],
        "releases": releases or {},
        "latest_release_tag": next(iter(releases or {}), None),
        "newest_asset_at": None,
        "newest_asset_age_days": None,
        "pushed_age_days": 1.0,
    }


def fake_snap():
    """Three producers, one package, a hub with mapped / unmapped / snapshot tags."""
    return {
        "generated_at": NOW.isoformat(),
        "totals": {"repos": 5},
        "repos": {
            "sportsdataverse/sportsdataverse-data": repo(
                "sportsdataverse/sportsdataverse-data",
                [],
                {
                    "espn_wnba_pbp": rel("2026-09-29T00:00:00Z", 2026),
                    "espn_wnba_schedules": rel("2026-09-28T00:00:00Z", 2027),  # pre-season file
                    "espn_wnba_injuries": rel("2026-09-30T00:00:00Z", 2027),
                    "espn_nba_pbp": rel("2026-06-20T00:00:00Z", 2026),
                    "mlb_pbp": rel("2026-09-10T00:00:00Z", 2026),  # stalled play-by-play
                    "mlb_models": rel("2026-09-29T00:00:00Z", 2026),  # unrelated daily output
                    "phf_pbp": rel("2023-03-01T00:00:00Z", 2023),
                    "zzz_new": rel(None, None, 0),
                },
            ),
            "sportsdataverse/wehoop-wnba-data": repo(
                "sportsdataverse/wehoop-wnba-data",
                [
                    wf("Update WNBA Data", "daily_wnba.yml", "success", "2026-09-29T07:00:00Z"),
                    # a red workflow that is NOT an update workflow must not turn the producer red
                    wf("tests", "tests.yml", "failure", "2026-09-30T08:00:00Z"),
                ],
            ),
            "sportsdataverse/cfbfastR-cfb-data": repo(
                "sportsdataverse/cfbfastR-cfb-data",
                [wf("ESPN Daily Snapshots", "espn_daily_snapshots.yml", "success", "2026-09-30T13:00:00Z")],
            ),
            "sportsdataverse/baseballr-data": repo(
                "sportsdataverse/baseballr-data",
                [wf("MLB Models", "mlb_models_cron.yml", "success", "2026-09-29T10:00:00Z")],
            ),
            "sportsdataverse/hoopR": repo(
                "sportsdataverse/hoopR",
                [
                    wf("R-CMD-check", "R-CMD-check.yaml", "failure", "2026-09-20T00:00:00Z"),
                    wf("pkgdown", "pkgdown.yaml"),
                ],
                {"v3.0.0": rel(None, None, 0)},
            ),
        },
    }


def producer(repo_, season, stale, update, through=None, **kw):
    p = {
        "repo": repo_,
        "label": repo_,
        "sport": "x",
        "packages": [],
        "raw_repo": None,
        "schedule": "Daily",
        "season": season,
        "stale_after_days": stale,
        "update_workflows": update,
        **kw,
    }
    if through is not None:
        p["through_tags"] = through
    return p


def fake_cfg():
    return {
        "package_repos": ["sportsdataverse/hoopR"],
        "rules": [
            {"prefix": "espn_wnba_injuries", "repo": "sportsdataverse/cfbfastR-cfb-data", "freshness": False},
            {"prefix": "phf_", "repo": None},
            {"prefix": "espn_wnba_", "repo": "sportsdataverse/wehoop-wnba-data"},
            {"prefix": "mlb_", "repo": "sportsdataverse/baseballr-data"},
        ],
        "producers": [
            producer(
                "sportsdataverse/wehoop-wnba-data",
                {"start": "05-08", "end": "10-20"},
                7,
                ["daily_wnba.yml"],
                ["espn_wnba_pbp"],
                packages=["hoopR"],
            ),
            producer(
                "sportsdataverse/cfbfastR-cfb-data",
                {"start": "08-27", "end": "01-22"},
                12,
                ["espn_daily_snapshots.yml"],
            ),
            producer(
                "sportsdataverse/baseballr-data",
                {"start": "02-13", "end": "11-02"},
                7,
                ["mlb_models_cron.yml"],
                ["mlb_pbp"],
            ),
        ],
    }


def find(summary, suffix):
    return next(p for p in summary["producers"] if p["repo"].endswith(suffix))


class Base(unittest.TestCase):
    def setUp(self):
        es.WARNINGS.clear()


class SeasonWindow(Base):
    WRAP = {"start": "11-03", "end": "04-08"}
    PLAIN = {"start": "05-08", "end": "10-20"}

    def test_wrapping_window_both_boundaries(self):
        f = lambda m, d: es.in_season(self.WRAP, date(2026, m, d))  # noqa: E731
        self.assertFalse(f(11, 2))
        self.assertTrue(f(11, 3))
        self.assertTrue(f(12, 31))
        self.assertTrue(f(1, 1))
        self.assertTrue(f(4, 8))
        self.assertFalse(f(4, 9))
        self.assertFalse(f(7, 1))

    def test_plain_window_both_boundaries(self):
        f = lambda m, d: es.in_season(self.PLAIN, date(2026, m, d))  # noqa: E731
        self.assertFalse(f(5, 7))
        self.assertTrue(f(5, 8))
        self.assertTrue(f(10, 20))
        self.assertFalse(f(10, 21))

    def test_full_year_and_leap_day(self):
        self.assertTrue(es.in_season({"start": "01-01", "end": "12-31"}, date(2028, 2, 29)))
        self.assertTrue(es.in_season({"start": "02-13", "end": "11-02"}, date(2028, 2, 29)))

    def test_days_since_season_start_wraps(self):
        self.assertEqual(es.days_since_season_start(self.WRAP, date(2027, 1, 3)), 61)
        self.assertEqual(es.days_since_season_start(self.WRAP, date(2026, 11, 3)), 0)


class MaxSeason(Base):
    def test_accepts_standalone_year(self):
        self.assertEqual(es.max_season(["play_by_play_2026.parquet"]), 2026)
        self.assertEqual(es.max_season(["a_2019.rds", "b_2025.csv.gz", "timestamp.json"]), 2025)

    def test_rejects_dates_and_long_digit_runs(self):
        self.assertIsNone(es.max_season(["pbp_20260929.parquet"]))
        self.assertIsNone(es.max_season(["game_120255.json", "id_401520281.parquet"]))
        self.assertIsNone(es.max_season(["x_1066.rds", "y_2099.rds"]))  # outside 1950-2049
        self.assertIsNone(es.max_season([]))

    def test_spans_read_as_their_end_year(self):
        self.assertEqual(es.max_season(["shots_2025-26.csv"]), 2026)
        self.assertEqual(es.max_season(["shots_2025_26.parquet"]), 2026)
        self.assertEqual(es.max_season(["x_1999-00.rds"]), 2000)
        self.assertEqual(es.max_season(["snapshot_2026-09-29.json"]), 2026)  # a dashed date is not a span
        self.assertEqual(es.max_season(["nhl_pbp2024.rds", "shots_2023-24.csv"]), 2024)


class Ages(Base):
    def test_age_is_clamped_at_zero(self):
        clamped = es.age_days("2026-09-30T18:00:00Z", NOW)  # uploaded during the run
        self.assertEqual((clamped, str(clamped)), (0.0, "0.0"))
        self.assertEqual(es.age_days("2026-09-29T12:00:00Z", NOW), 1.0)
        self.assertIsNone(es.age_days(None, NOW))


class Rules(Base):
    cfg = es.load_producers(PRODUCERS)

    def owner(self, tag):
        r = es.match_rule(tag, self.cfg["rules"])
        return r and r["repo"]

    def test_specific_prefix_wins(self):
        self.assertEqual(self.owner("nba_stats_pbp"), "sportsdataverse/hoopR-nba-stats-data")
        self.assertEqual(self.owner("nba_player_impact"), "sportsdataverse/hoopR-nba-stats-data")
        self.assertEqual(self.owner("nba_crosswalk"), "sportsdataverse/hoopR-nba-data")
        self.assertEqual(self.owner("cfbfastR_cfb_pbp"), "sportsdataverse/cfbfastR-data")
        self.assertEqual(self.owner("cfb_ratings"), "sportsdataverse/cfbfastR-cfb-data")
        self.assertEqual(self.owner("cfb_groups"), "sportsdataverse/sdv-reference-data")
        self.assertEqual(self.owner("espn_nba_injuries"), "sportsdataverse/cfbfastR-cfb-data")
        self.assertEqual(self.owner("espn_nba_pbp"), "sportsdataverse/hoopR-nba-data")
        self.assertEqual(self.owner("nfl_ngs_passing"), "sportsdataverse/nfl-ngs-data")
        self.assertEqual(self.owner("nfl_pbp"), "sportsdataverse/nfl-data")
        self.assertEqual(self.owner("wnba_stats_pbp"), "sportsdataverse/wehoop-wnba-stats-data")
        self.assertEqual(self.owner("wnba_crosswalk"), "sportsdataverse/wehoop-wnba-data")

    def test_unattributed_and_unknown_stay_unmapped(self):
        self.assertIsNone(self.owner("phf_pbp"))
        self.assertIsNone(self.owner("nhl_xg_models"))
        self.assertIsNone(self.owner("brand_new_family_2027"))

    def _refused(self, cfg):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "producers.json"
            p.write_text(json.dumps(cfg), encoding="utf-8")
            with self.assertRaises(SystemExit):
                es.load_producers(p)

    def test_shadowed_rule_is_refused(self):
        self._refused(
            {
                "package_repos": [],
                "rules": [{"prefix": "nba_", "repo": None}, {"prefix": "nba_stats_", "repo": None}],
                "producers": [],
            }
        )

    def test_rule_repo_typo_is_refused(self):
        cfg = fake_cfg()
        cfg["rules"][2]["repo"] = "sportsdataverse/wehoop-wnba-dat"
        self._refused(cfg)

    def test_through_tags_belong_to_their_producer(self):
        for p in self.cfg["producers"]:
            for t in p.get("through_tags", []):
                self.assertEqual(self.owner(t), p["repo"], t)

    def test_every_producer_entry_is_complete(self):
        keys = {"repo", "label", "sport", "packages", "raw_repo", "schedule", "season", "stale_after_days"}
        for p in self.cfg["producers"]:
            self.assertLessEqual(keys | {"update_workflows"}, set(p), p["repo"])
            for k in ("start", "end"):
                self.assertRegex(p["season"][k], r"^\d\d-\d\d$")


class StateMachine(Base):
    season = {"start": "05-08", "end": "10-20"}
    DATA = "2026-09-20T00:00:00Z"  # newest counted asset

    def ds(self, updated_at, today, season=None, stale=5):
        return es.data_state(updated_at, season or self.season, stale, today, NOW)[0]

    @staticmethod
    def wf_run(conclusion, completed="2026-09-25T00:00:00Z", created=None, state="active"):
        return {"conclusion": conclusion, "created_at": created or completed, "completed_at": completed, "state": state}

    def test_data_states(self):
        self.assertEqual(self.ds("2026-09-29T00:00:00Z", date(2026, 9, 30)), "fresh")
        self.assertEqual(self.ds("2026-09-01T00:00:00Z", date(2026, 9, 30)), "stale")
        self.assertEqual(self.ds("2026-09-01T00:00:00Z", date(2026, 12, 1)), "idle")
        self.assertEqual(self.ds(None, date(2026, 9, 30)), "unknown")

    def test_staleness_clock_starts_at_season_start(self):
        wrap = {"start": "11-03", "end": "04-08"}
        april = "2026-04-07T00:00:00Z"
        self.assertEqual(self.ds(april, date(2026, 11, 5), wrap, 7), "fresh")  # 2 days into the season
        self.assertEqual(self.ds(april, date(2026, 11, 11), wrap, 7), "stale")  # 8 days in, nothing landed

    def test_failing_beats_stale_beats_idle(self):
        r = self.wf_run
        self.assertEqual(es.producer_state("stale", [r("success"), r("failure")], self.DATA), "failing")
        self.assertEqual(es.producer_state("stale", [r("success"), r(None, None), r("cancelled")], self.DATA), "stale")
        self.assertEqual(es.producer_state("idle", [r("success")], self.DATA), "idle")
        self.assertEqual(es.producer_state("unknown", [], None), "unknown")

    def test_failure_older_than_last_data_is_not_failing(self):
        old = self.wf_run("failure", "2026-08-05T00:00:00Z")
        self.assertEqual(es.producer_state("fresh", [old], self.DATA), "fresh")
        self.assertEqual(es.producer_state("stale", [old], self.DATA), "stale")

    def test_failure_newer_than_last_data_is_failing_even_off_season(self):
        self.assertEqual(es.producer_state("idle", [self.wf_run("timed_out")], self.DATA), "failing")
        self.assertEqual(es.producer_state("fresh", [self.wf_run("startup_failure")], self.DATA), "failing")

    def test_failed_run_and_no_data_is_failing(self):
        self.assertEqual(es.producer_state("unknown", [self.wf_run("failure")], None), "failing")

    def test_boundary_failure_at_the_same_instant_as_the_data_is_not_failing(self):
        self.assertEqual(es.producer_state("fresh", [self.wf_run("failure", self.DATA)], self.DATA), "fresh")

    def test_compares_completion_not_start(self):
        # started before the schedules upload, failed on play-by-play after it
        run = self.wf_run("failure", completed="2026-09-20T00:30:00Z", created="2026-09-19T23:50:00Z")
        self.assertEqual(es.producer_state("fresh", [run], self.DATA), "failing")

    def test_cancelled_and_disabled_are_never_failing(self):
        self.assertEqual(es.producer_state("fresh", [self.wf_run("cancelled")], self.DATA), "fresh")
        off = self.wf_run("failure", state="disabled_manually")
        self.assertEqual(es.producer_state("fresh", [off], self.DATA), "fresh")

    def test_idle_is_never_red(self):
        p = {
            "state": "idle",
            "data_state": "idle",
            "updated_at": "2026-06-01T00:00:00Z",
            "age_days": 120.0,
            "through_season": 2026,
        }
        for b in es.producer_badges(p).values():
            self.assertNotEqual(b["color"], "red")
        self.assertEqual(es.producer_badges(p)["status"]["message"], "idle (off-season)")
        self.assertEqual(es.producer_badges(p)["status"]["color"], "blue")


class Badges(Base):
    SHAPE = {"schemaVersion", "label", "message", "color", "namedLogo"}

    def check(self, b, label, message, color):
        self.assertEqual(set(b), self.SHAPE)
        self.assertEqual(b["schemaVersion"], 1)
        self.assertEqual(b["namedLogo"], "github")
        self.assertEqual((b["label"], b["message"], b["color"]), (label, message, color))

    def test_workflow_badges(self):
        ok = wf("Update WBB Data", "daily_wbb.yml", "success", "2026-09-09T07:00:00Z")
        self.check(es.wf_badge(ok), "Update WBB Data", "passing · 2026-09-09", "brightgreen")
        bad = wf("R-CMD-check", "R-CMD-check.yaml", "failure", "2026-09-20T00:00:00Z")
        self.check(es.wf_badge(bad), "R-CMD-check", "failing · 2026-09-20", "red")
        cx = wf("x", "x.yml", "cancelled", "2026-09-21T00:00:00Z")
        self.check(es.wf_badge(cx), "x", "cancelled · 2026-09-21", "yellow")
        self.check(es.wf_badge(wf("pkgdown", "pkgdown.yaml")), "pkgdown", "no runs", "lightgrey")

    def test_disabled_workflow_is_never_passing(self):
        off = wf("NBA Stats", "daily_nba_stats.yml", "success", "2026-07-12T07:00:00Z", state="disabled_manually")
        self.check(es.wf_badge(off), "NBA Stats", "disabled · 2026-07-12", "lightgrey")
        never = wf("x", "x.yml", state="disabled_inactivity")
        self.check(es.wf_badge(never), "x", "disabled", "lightgrey")

    def test_producer_badges(self):
        p = {
            "state": "stale",
            "data_state": "stale",
            "updated_at": "2026-09-01T10:00:00Z",
            "age_days": 29.1,
            "through_season": 2026,
        }
        b = es.producer_badges(p)
        self.check(b["updated"], "data updated", "2026-09-01", "orange")
        self.check(b["through"], "through", "2026 season", "blue")
        self.check(b["status"], "pipeline", "stale 29d", "orange")
        p = {
            "state": "failing",
            "data_state": "fresh",
            "updated_at": "2026-09-29T10:00:00Z",
            "age_days": 1.0,
            "through_season": None,
        }
        b = es.producer_badges(p)
        self.check(b["updated"], "data updated", "2026-09-29", "brightgreen")
        self.check(b["through"], "through", "unknown", "lightgrey")
        self.check(b["status"], "pipeline", "failing", "red")
        p = {"state": "unknown", "data_state": "unknown", "updated_at": None, "age_days": None, "through_season": None}
        self.check(es.producer_badges(p)["status"], "pipeline", "unknown", "lightgrey")

    def test_write_json_is_utf8_lf_sorted(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "b" / "x.json"
            es.write_json(p, {"b": "passing · 2026-09-09", "a": 1})
            raw = p.read_bytes()
        self.assertIn("·".encode("utf-8"), raw)
        self.assertNotIn(b"\r\n", raw)
        self.assertTrue(raw.endswith(b"}\n"))
        self.assertLess(raw.index(b'"a"'), raw.index(b'"b"'))

    def test_badge_files_cover_every_workflow_and_producer(self):
        snap = fake_snap()
        files = es.badge_files(snap, es.build_summary(snap, fake_cfg(), NOW))
        for key in (
            "hoopR/wf-R-CMD-check.json",
            "hoopR/wf-pkgdown.json",
            "wehoop-wnba-data/wf-daily_wnba.json",
            "wehoop-wnba-data/updated.json",
            "wehoop-wnba-data/through.json",
            "wehoop-wnba-data/status.json",
            "cfbfastR-cfb-data/status.json",
        ):
            self.assertIn(key, files)
        self.assertEqual(files["hoopR/wf-pkgdown.json"]["message"], "no runs")

    def test_duplicate_workflow_stem_falls_back_to_file_name(self):
        snap = fake_snap()
        wfs = snap["repos"]["sportsdataverse/hoopR"]["workflows"]
        wfs["dup"] = {**wfs["pkgdown"], "name": "dup", "file": ".github/workflows/pkgdown.yml"}
        summary = es.build_summary(snap, fake_cfg(), NOW)
        files = es.badge_files(snap, summary)
        self.assertEqual(files["hoopR/wf-pkgdown.json"]["label"], "pkgdown")  # .yaml sorts first
        self.assertEqual(files["hoopR/wf-pkgdown.yml.json"]["label"], "dup")
        pkg = summary["packages"][0]["workflows"]
        self.assertIn("hoopR/wf-pkgdown.yml.json", [w["badge"] for w in pkg])
        self.assertTrue(any("share the stem" in w for w in summary["warnings"]))

    def test_repo_name_collision_uses_owner_prefix(self):
        dirs = es.badge_dirs(["sportsdataverse/baseballr", "BillPetti/baseballr", "sportsdataverse/hoopR"])
        self.assertEqual(
            dirs,
            {
                "sportsdataverse/baseballr": "baseballr",
                "BillPetti/baseballr": "BillPetti__baseballr",
                "sportsdataverse/hoopR": "hoopR",
            },
        )


class GhErrors(Base):
    def test_classification(self):
        absent = [
            "gh: Not Found (HTTP 404)",
            "gh: Gone (HTTP 410)",
            "gh: Resource not accessible by integration (HTTP 403)",
        ]
        errors = [
            "gh: API rate limit exceeded for installation ID 1. (HTTP 403)",
            "gh: You have exceeded a secondary rate limit. (HTTP 403)",
            "gh: Server Error (HTTP 502)",
            "gh: Too Many Requests (HTTP 429)",
            "error connecting to api.github.com: dial tcp: i/o timeout",
        ]
        for s in absent:
            self.assertEqual(es.classify_gh_failure(s), "absent", s)
        for s in errors:
            self.assertEqual(es.classify_gh_failure(s), "error", s)

    def _fake_run(self, stderr):
        return lambda *a, **k: subprocess.CompletedProcess(a, 1, stdout="", stderr=stderr)

    def test_rate_limit_raises_and_404_is_absent(self):
        with mock.patch.object(es.subprocess, "run", self._fake_run("gh: API rate limit exceeded (HTTP 403)")):
            with self.assertRaises(es.GhError):
                es._gh_once("repos/x/y")
        with mock.patch.object(es.subprocess, "run", self._fake_run("gh: Not Found (HTTP 404)")):
            self.assertIsNone(es._gh_once("repos/x/y"))

    def test_failed_later_page_raises(self):
        pages = {1: [{}] * 100, 2: None}
        with mock.patch.object(es, "_gh_once", lambda p: pages[int(p.rsplit("=", 1)[1])]):
            with self.assertRaises(es.GhError):
                es.gh("repos/x/y/issues?per_page=100", paginate=True)

    def test_first_page_404_is_absent_and_cap_warns(self):
        with mock.patch.object(es, "_gh_once", lambda p: None):
            self.assertIsNone(es.gh("repos/x/y/releases?per_page=100", paginate=True))
        with mock.patch.object(es, "_gh_once", lambda p: [{}] * 100):
            got = es.gh("repos/x/y/releases?per_page=100", paginate=True, pages_cap=2)
        self.assertEqual(len(got), 200)
        self.assertTrue(any("pagination cap" in w for w in es.WARNINGS))

    def test_a_releases_read_goes_past_500(self):
        # the hub had 530 releases on 2026-12-25: a 5-page read lost espn_nba_pbp and 29 more
        pages = [[{"n": i}] * 100 for i in range(5)] + [[{"n": 5}] * 30]
        with mock.patch.object(es, "_gh_once", lambda p: pages[int(p.rsplit("=", 1)[1]) - 1]):
            got = es.gh("repos/x/y/releases?per_page=100", paginate=True, pages_cap=es.RELEASE_PAGES)
        self.assertEqual(len(got), 530)
        self.assertFalse(any("pagination cap" in w for w in es.WARNINGS))


class Snapshots(Base):
    def test_snapshot_workflows_filters_and_backfills(self):
        runs = {
            "workflow_runs": [
                api_run(9, "a.yml", None, "2026-09-30T01:00:00Z", status="in_progress"),
                api_run(8, "a.yml", "failure", "2026-09-29T00:00:00Z", event="pull_request", head="fork/r"),
                # a pull_request run is never a default-branch run, even from this repo
                api_run(10, "a.yml", "failure", "2026-09-29T06:00:00Z", event="pull_request_target"),
                api_run(7, "a.yml", "failure", "2026-09-28T00:00:00Z", event="push", head="someone/r"),
                {**api_run(6, "x", "success", "2026-09-27T00:00:00Z"), "path": "dynamic/dependabot/dependabot-updates"},
                api_run(5, "a.yml", "success", "2026-09-20T00:00:00Z", "2026-09-20T00:20:00Z"),
            ]
        }
        workflows = {
            "workflows": [
                {"id": 1, "path": ".github/workflows/a.yml", "name": "A", "state": "active"},
                {"id": 2, "path": ".github/workflows/b.yml", "name": "B", "state": "active"},
                {"id": 3, "path": ".github/workflows/c.yml", "name": "C", "state": "disabled_manually"},
                {"id": 4, "path": ".github/workflows/orphan_scripts.yml", "name": "orphan", "state": "active"},
                {"id": 5, "path": "dynamic/copilot-swe-agent/copilot", "name": "Copilot", "state": "active"},
                {"id": 6, "path": ".github/workflows/gone.yml", "name": "Gone", "state": "deleted"},
            ]
        }
        b_runs = {
            "workflow_runs": [
                api_run(21, "b.yml", None, "2026-09-30T00:00:00Z", status="queued"),
                api_run(20, "b.yml", "success", "2026-09-29T00:00:00Z", event="pull_request_target", head="fork/r"),
                api_run(19, "b.yml", "failure", "2026-08-01T00:00:00Z"),
            ]
        }
        c_runs = {"workflow_runs": [api_run(30, "c.yml", "success", "2026-07-12T07:00:00Z")]}
        fake = FakeGh(
            [
                (f"repos/{REPO}/actions/workflows/2/runs", b_runs),
                (f"repos/{REPO}/actions/workflows/3/runs", c_runs),
                (f"repos/{REPO}/actions/workflows?", workflows),
                (f"repos/{REPO}/actions/runs?", runs),
            ]
        )
        with mock.patch.object(es, "gh", fake):
            got = {w["file"].rsplit("/", 1)[-1]: w for w in es.snapshot_workflows(REPO, "main", True).values()}
        self.assertEqual(set(got), {"a.yml", "b.yml", "c.yml", "orphan_scripts.yml"})
        self.assertEqual((got["a.yml"]["conclusion"], got["a.yml"]["run_id"]), ("success", 5))
        self.assertEqual(got["a.yml"]["completed_at"], "2026-09-20T00:20:00Z")
        self.assertEqual((got["b.yml"]["conclusion"], got["b.yml"]["run_id"]), ("failure", 19))
        self.assertEqual(es.wf_badge(got["c.yml"])["message"], "disabled · 2026-07-12")
        self.assertIsNone(got["orphan_scripts.yml"]["conclusion"])
        self.assertFalse(any("workflows/4/runs" in c for c in fake.calls))

    def test_list_repos_drops_private_extra_repos(self):
        fake = FakeGh(
            [
                (
                    "orgs/sportsdataverse/repos",
                    [
                        {"full_name": "sportsdataverse/a", "private": False},
                        {"full_name": "sportsdataverse/secret", "private": True},
                        {"full_name": "sportsdataverse/old", "private": False, "archived": True},
                    ],
                ),
                ("repos/saiemgilani/game-on-paper-app", {"full_name": "saiemgilani/game-on-paper-app"}),
                ("repos/BillPetti/baseballr", {"full_name": "BillPetti/baseballr", "private": True}),
            ]
        )
        with mock.patch.object(es, "gh", fake):
            names = [r["full_name"] for r in es.list_repos()]
        self.assertEqual(names, ["sportsdataverse/a", "saiemgilani/game-on-paper-app"])

    def test_snapshot_repo_skips_drafts(self):
        asset = lambda n: {"name": n, "updated_at": "2026-09-01T00:00:00Z", "size": 1}  # noqa: E731
        releases = [
            {"tag_name": "v9-draft", "draft": True, "published_at": None, "assets": [asset("pbp_2027.parquet")]},
            {
                "tag_name": "v1",
                "draft": False,
                "published_at": "2026-09-01T00:00:00Z",
                "assets": [asset("pbp_2026.parquet")],
            },
        ]
        fake = FakeGh(
            [
                (f"repos/{REPO}/releases", releases),
                (f"repos/{REPO}/actions/runs?", {"workflow_runs": []}),
                (f"repos/{REPO}/actions/workflows?", {"workflows": []}),
                (f"repos/{REPO}/pulls", []),
                (f"repos/{REPO}/issues", []),
            ]
        )
        with mock.patch.object(es, "gh", fake):
            snap = es.snapshot_repo({"full_name": REPO, "default_branch": "main"})
        self.assertEqual(list(snap["releases"]), ["v1"])
        self.assertEqual(snap["latest_release_tag"], "v1")


class KeepLatestRuns(Base):
    PREV = {
        "Update WBB Data": {
            **wf("Update WBB Data", "daily_wbb.yml", "success", "2026-09-09T05:21:38Z"),
            "url": f"https://github.com/{REPO}/actions/runs/555",
        }
    }

    def test_stale_read_is_pinned_when_the_run_still_exists(self):
        seen = []

        def fetch(rid):
            seen.append(rid)
            return api_run(rid, "daily_wbb.yml", "success", "2026-09-09T05:21:38Z", "2026-09-09T06:00:00Z")

        stale = {"Update WBB Data": wf("Update WBB Data", "daily_wbb.yml", "failure", "2026-07-12T20:34:32Z")}
        got = es.keep_latest_runs(REPO, stale, self.PREV, fetch)["Update WBB Data"]
        self.assertEqual(
            (got["conclusion"], got["created_at"], got["run_id"]), ("success", "2026-09-09T05:21:38Z", 555)
        )
        self.assertEqual(seen, [555])  # run id recovered from the old snapshot's url

    def test_a_run_that_no_longer_exists_is_not_pinned(self):
        stale = {"Update WBB Data": wf("Update WBB Data", "daily_wbb.yml", "failure", "2026-07-12T20:34:32Z")}
        got = es.keep_latest_runs(REPO, stale, self.PREV, lambda rid: None)["Update WBB Data"]
        self.assertEqual(got["conclusion"], "failure")

    def test_newer_run_and_new_workflow_pass_through_without_calls(self):
        prev = {"x": wf("x", "x.yml", "success", "2026-09-01T00:00:00Z")}
        new = {
            "x": wf("x", "x.yml", "failure", "2026-09-02T00:00:00Z"),
            "y": wf("y", "y.yml", "success", "2026-09-03T00:00:00Z"),
        }
        calls = []
        got = es.keep_latest_runs(REPO, new, prev, lambda rid: calls.append(rid))
        self.assertEqual(got, new)
        self.assertEqual(calls, [])


class Collect(Base):
    PREV = {
        "sportsdataverse/b": {
            **repo("sportsdataverse/b", [wf("CI", "ci.yml", "success", "2026-09-01T00:00:00Z")]),
        }
    }

    def snapshot(self, r, backfill, prev):
        if r["full_name"] == "sportsdataverse/a":
            return repo("sportsdataverse/a", [])
        raise es.GhError(f"gh api repos/{r['full_name']}: API rate limit exceeded (HTTP 403)")

    def test_failed_repo_is_carried_forward_or_left_out(self):
        repos = [{"full_name": f"sportsdataverse/{n}"} for n in "abc"]
        out, failed = es.collect(repos, set(), self.PREV, self.snapshot)
        self.assertEqual(failed, ["sportsdataverse/b", "sportsdataverse/c"])
        self.assertNotIn("carried_forward", out["sportsdataverse/a"])
        b = out["sportsdataverse/b"]
        self.assertTrue(b["carried_forward"])
        self.assertIn("GhError", b["carried_forward_reason"])
        self.assertEqual(b["workflows"]["CI"]["conclusion"], "success")  # badges rebuilt from last good data
        self.assertNotIn("sportsdataverse/c", out)
        self.assertEqual(len([w for w in es.WARNINGS if "carried forward" in w or "no previous" in w]), 2)

    def test_abort_on_hub_or_more_than_a_tenth(self):
        self.assertIsNotNone(es.should_abort([es.HUB], 80))
        self.assertIsNone(es.should_abort([f"o/r{i}" for i in range(8)], 80))  # exactly 10%
        self.assertIsNotNone(es.should_abort([f"o/r{i}" for i in range(9)], 80))
        self.assertIsNone(es.should_abort([], 80))


class Main(Base):
    def test_hub_failure_exits_nonzero_and_writes_nothing(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d)
            (out / "producers.json").write_text(PRODUCERS.read_text(encoding="utf-8"), encoding="utf-8")
            (out / "ecosystem.json").write_text('{"repos": {}}', encoding="utf-8")
            before = {p.name: p.read_bytes() for p in out.iterdir()}
            with (
                mock.patch.object(es, "OUT", out),
                mock.patch.object(es, "list_repos", lambda: [{"full_name": es.HUB}]),
                mock.patch.object(es, "collect", lambda *a, **k: ({}, [es.HUB])),
            ):
                self.assertEqual(es.main(), 2)
            self.assertEqual({p.name: p.read_bytes() for p in out.iterdir()}, before)


class Summary(Base):
    def setUp(self):
        super().setUp()
        self.snap = fake_snap()
        self.summary = es.build_summary(self.snap, fake_cfg(), NOW)

    def test_release_tags_stalest_first_empty_last(self):
        rt = self.summary["release_tags"]
        self.assertEqual(
            [t["tag"] for t in rt],
            [
                "phf_pbp",
                "espn_nba_pbp",
                "mlb_pbp",
                "espn_wnba_schedules",
                "espn_wnba_pbp",
                "mlb_models",
                "espn_wnba_injuries",
                "zzz_new",
            ],
        )
        self.assertTrue(
            {"tag", "producer", "assets", "newest_asset_at", "max_season"} <= set(rt[0])
        )  # additive: consumers read these five
        self.assertIsNone(rt[0]["producer"])
        self.assertEqual(rt[4]["producer"], "sportsdataverse/wehoop-wnba-data")
        self.assertEqual(rt[3]["max_season"], 2027)  # per-tag max_season stays raw
        self.assertEqual(self.summary["unmapped_tags"], ["phf_pbp", "espn_nba_pbp", "zzz_new"])

    def test_through_tags_limit_through_season(self):
        self.assertEqual(find(self.summary, "wehoop-wnba-data")["through_season"], 2026)  # not the 2027 schedule
        cfg = fake_cfg()
        del cfg["producers"][0]["through_tags"]
        s = es.build_summary(fake_snap(), cfg, NOW)
        self.assertEqual(find(s, "wehoop-wnba-data")["through_season"], 2027)  # default: every counted tag

    def test_freshness_follows_play_level_tags(self):
        mlb = find(self.summary, "baseballr-data")
        self.assertEqual(mlb["updated_at"], "2026-09-10T00:00:00Z")
        self.assertEqual(mlb["any_updated_at"], "2026-09-29T00:00:00Z")
        self.assertEqual(mlb["state"], "stale")  # models landing yesterday do not hide 20-day-old pbp

    def test_tags_is_a_count_with_names_beside_it(self):
        wnba = find(self.summary, "wehoop-wnba-data")
        self.assertEqual(wnba["tags"], 2)
        self.assertEqual(wnba["tag_names"], ["espn_wnba_pbp", "espn_wnba_schedules"])

    def test_freshness_false_tags_do_not_count(self):
        cfb = find(self.summary, "cfbfastR-cfb-data")
        self.assertEqual(cfb["tag_names"], ["espn_wnba_injuries"])
        self.assertIsNone(cfb["updated_at"])
        self.assertEqual(cfb["any_updated_at"], "2026-09-30T00:00:00Z")
        self.assertEqual(cfb["state"], "unknown")

    def test_non_update_workflow_failure_does_not_make_the_producer_failing(self):
        wnba = find(self.summary, "wehoop-wnba-data")
        self.assertEqual(wnba["state"], "fresh")
        self.assertEqual([w["file"] for w in wnba["workflows"]], [".github/workflows/daily_wnba.yml"])
        self.assertIn(".github/workflows/tests.yml", [r["file"] for r in self.summary["red_workflows"]])

    def test_workflow_entries_keep_the_page_contract(self):
        w = find(self.summary, "wehoop-wnba-data")["workflows"][0]
        for k in ("name", "file", "conclusion", "created_at", "event", "url", "completed_at", "state", "badge"):
            self.assertIn(k, w)
        self.assertEqual(w["badge"], "wehoop-wnba-data/wf-daily_wnba.json")

    def test_config_warnings_are_surfaced(self):
        cfg = fake_cfg()
        cfg["producers"][0]["through_tags"] = ["espn_wnba_pbpp"]
        cfg["producers"][0]["update_workflows"] = ["daily_wnbaa.yml"]
        es.WARNINGS.clear()
        s = es.build_summary(fake_snap(), cfg, NOW)
        self.assertTrue(any("espn_wnba_pbpp" in w for w in s["warnings"]))
        self.assertTrue(any("daily_wnbaa.yml" in w for w in s["warnings"]))
        self.assertIn("espn_wnba_pbpp", es.render_md(fake_snap(), s).split("## Warnings")[1])


class Markdown(Base):
    def setUp(self):
        super().setUp()
        snap = fake_snap()
        self.md = es.render_md(snap, es.build_summary(snap, fake_cfg(), NOW))

    def test_empty_tags_print_empty_and_sort_last(self):
        rows = [l for l in self.md.splitlines() if l.startswith("| ") and "|---" not in l]
        tag_rows = rows[1:9]  # header, then the eight release tags
        self.assertTrue(tag_rows[-1].startswith("| zzz_new |"))
        self.assertIn("| empty |", tag_rows[-1])

    def test_doctoc_markers_exactly_once(self):
        self.assertEqual(self.md.count(es.TOC_START), 1)
        self.assertEqual(self.md.count(es.TOC_END), 1)
        self.assertLess(self.md.index(es.TOC_START), self.md.index("\n## "))

    def test_section_order(self):
        heads = [l for l in self.md.splitlines() if l.startswith("## ")]
        self.assertEqual(heads[0], es.RELEASE_TAGS_HEADING)
        self.assertEqual(heads[1], "## Producers")
        self.assertEqual(heads[-2:], ["## Unmapped release tags", "## Warnings"])

    def test_headings_hold_no_counts_or_dates(self):
        for l in self.md.splitlines():
            if l.startswith("#"):
                self.assertIsNone(re.search(r"\d", l), l)


class CranDownloads(Base):
    def test_sums_valid_r_package_names_only(self):
        seen = []

        def fetch(url):
            seen.append(url)
            return [{"package": "hoopR", "downloads": 1_200_000}, {"package": "wehoop", "downloads": 34_567}]

        b = es.cran_downloads_badge(
            ["sportsdataverse/hoopR", "sportsdataverse/wehoop", "sportsdataverse/sportsdataverse-py"], fetch
        )
        self.assertEqual(seen, [es.CRANLOGS + "hoopR,wehoop"])  # a hyphenated name 404s the whole query
        self.assertEqual((b["label"], b["message"], b["namedLogo"]), ("CRAN downloads", "1.2M", "r"))

    def test_failed_fetch_is_none_never_zero(self):
        def down(url):
            raise OSError("cranlogs down")

        self.assertIsNone(es.cran_downloads_badge(["sportsdataverse/hoopR"], down))
        # cranlogs answers a bad query with an error object, not a list
        self.assertIsNone(es.cran_downloads_badge(["sportsdataverse/hoopR"], lambda url: {"error": "Invalid query"}))
        self.assertTrue(any("cranlogs" in w for w in es.WARNINGS))

    def test_human_count(self):
        self.assertEqual([es.human_count(n) for n in (999, 287_487, 1_234_567)], ["999", "287k", "1.2M"])


def stalled_tag_snap():
    """A fresh WNBA producer hiding one stalled tag, plus every other tag state."""
    snap = fake_snap()
    snap["repos"]["sportsdataverse/sportsdataverse-data"]["releases"] = {
        "espn_wnba_pbp": rel("2026-09-29T00:00:00Z", 2026),  # keeps the producer fresh
        "espn_wnba_player_impact": rel("2026-09-15T00:00:00Z", 2026),  # stalled 15 d, window 7
        "espn_wnba_team_impact": rel("2026-09-15T00:00:00Z", 2026),  # same age, window 30
        "espn_wnba_rosters": rel("2026-04-30T00:00:00Z", 2026),  # nothing since 05-08
        "espn_wnba_draft": rel("2026-05-20T00:00:00Z", 2026),  # annual: window null
        "espn_wnba_pbp_pre_order_2026-09": rel("2026-09-01T00:00:00Z", 2026),  # one-off copy
        "espn_wnba_standings": rel("2026-09-29T00:00:00Z", 2025),  # fresh but a season behind
        "espn_wnba_officials": rel(None, None, 0),  # no assets
        "espn_wnba_injuries": rel("2026-09-30T00:00:00Z", 2025),  # freshness false: own season
        "mlb_pbp": rel("2026-09-29T00:00:00Z", 2026),
    }
    snap["repos"]["sportsdataverse/sportsdataverse-py"] = {
        **repo("sportsdataverse/sportsdataverse-py", []),
        "harness_issues": [
            {
                "number": 415,
                "title": "validation drift detected (2026-08-31)",
                "url": "https://github.com/sportsdataverse/sportsdataverse-py/issues/415",
                "updated_at": "2026-09-28T00:56:18Z",
                "errors": {"espn_wnba_pbp": 3, "mlb_pbp": 1},
            }
        ],
    }
    return snap


def stalled_tag_cfg():
    cfg = fake_cfg()
    cfg["producers"][0]["tag_windows"] = [
        {"prefix": "espn_wnba_team_impact", "stale_after_days": 30},
        {"prefix": "espn_wnba_draft", "stale_after_days": None, "note": "annual"},
    ]
    return cfg


class TagLevel(Base):
    def setUp(self):
        super().setUp()
        self.summary = es.build_summary(stalled_tag_snap(), stalled_tag_cfg(), NOW)
        self.tags = {t["tag"]: t for t in self.summary["release_tags"]}

    def test_stalled_tag_inside_fresh_producer(self):
        wnba = find(self.summary, "wehoop-wnba-data")
        self.assertEqual(wnba["state"], "fresh")
        self.assertEqual(wnba["data_state"], "fresh")
        self.assertEqual(wnba["stale_tags"], ["espn_wnba_player_impact", "espn_wnba_rosters"])
        self.assertEqual(self.tags["espn_wnba_player_impact"]["state"], "stale")
        self.assertEqual(self.tags["espn_wnba_player_impact"]["stale_after_days"], 7)

    def test_every_tag_state(self):
        got = {t: self.tags[t]["state"] for t in self.tags}
        self.assertEqual(got["espn_wnba_pbp"], "fresh")
        self.assertEqual(got["espn_wnba_team_impact"], "fresh")  # its own 30-day window
        self.assertEqual(got["espn_wnba_rosters"], "stale")  # nothing since 05-08, window long passed
        self.assertEqual(got["espn_wnba_injuries"], "unwatched")  # freshness false: another league's calendar
        self.assertEqual(got["espn_wnba_draft"], "unwatched")
        self.assertEqual(got["espn_wnba_pbp_pre_order_2026-09"], "snapshot")
        self.assertEqual(got["espn_wnba_officials"], "empty")
        self.assertEqual(self.tags["espn_wnba_draft"]["stale_after_days"], None)

    def test_unwatched_and_snapshot_tags_have_no_window(self):
        for t in ("espn_wnba_injuries", "espn_wnba_pbp_pre_order_2026-09"):
            self.assertIsNone(self.tags[t]["stale_after_days"], t)
        self.assertEqual(self.tags["espn_wnba_officials"]["stale_after_days"], 7)  # empty keeps its window

    def test_null_window_is_not_checked_for_the_current_season(self):
        snap = stalled_tag_snap()
        snap["repos"]["sportsdataverse/sportsdataverse-data"]["releases"]["espn_wnba_draft"] = rel(
            "2026-05-20T00:00:00Z", 2025
        )
        tags = {t["tag"]: t for t in es.build_summary(snap, stalled_tag_cfg(), NOW)["release_tags"]}
        self.assertIsNone(tags["espn_wnba_draft"]["current_season"])
        cfg = stalled_tag_cfg()
        cfg["producers"][0]["tag_windows"][1]["current_season"] = True  # explicit opt-in still checks
        tags = {t["tag"]: t for t in es.build_summary(snap, cfg, NOW)["release_tags"]}
        self.assertIs(tags["espn_wnba_draft"]["current_season"], False)

    def test_freshness_false_tag_with_its_own_window_is_watched(self):
        cfg = stalled_tag_cfg()
        cfg["producers"][1]["tag_windows"] = [{"prefix": "espn_wnba_injuries", "stale_after_days": 3}]
        tags = {t["tag"]: t for t in es.build_summary(stalled_tag_snap(), cfg, NOW)["release_tags"]}
        self.assertEqual(tags["espn_wnba_injuries"]["state"], "fresh")
        self.assertEqual(tags["espn_wnba_injuries"]["stale_after_days"], 3)
        self.assertIsNone(tags["espn_wnba_injuries"]["current_season"])  # still another league's season

    def test_current_season_gap(self):
        wnba = find(self.summary, "wehoop-wnba-data")
        self.assertEqual(wnba["season_gap_tags"], ["espn_wnba_standings"])
        self.assertIs(self.tags["espn_wnba_standings"]["current_season"], False)
        self.assertIs(self.tags["espn_wnba_pbp"]["current_season"], True)
        # another league's snapshot (freshness false) keeps its own season: not checked
        self.assertIsNone(self.tags["espn_wnba_injuries"]["current_season"])
        cfg = stalled_tag_cfg()
        cfg["producers"][0]["tag_windows"].append(
            {"prefix": "espn_wnba_standings", "stale_after_days": 7, "current_season": False}
        )
        s = es.build_summary(stalled_tag_snap(), cfg, NOW)
        self.assertEqual(find(s, "wehoop-wnba-data")["season_gap_tags"], [])

    def test_empty_tags_and_totals(self):
        wnba = find(self.summary, "wehoop-wnba-data")
        self.assertEqual(wnba["empty_tags"], ["espn_wnba_officials"])
        t = self.summary["totals"]
        self.assertEqual((t["stale_tags"], t["empty_tags"], t["season_gap_tags"], t["harness_errors"]), (2, 1, 1, 4))

    def test_harness_errors_attributed_by_rules(self):
        rows = self.summary["harness_errors"]
        self.assertEqual([(r["dataset"], r["errors"], r["producer"]) for r in rows], [
            ("espn_wnba_pbp", 3, "sportsdataverse/wehoop-wnba-data"),
            ("mlb_pbp", 1, "sportsdataverse/baseballr-data"),
        ])
        self.assertEqual(find(self.summary, "wehoop-wnba-data")["harness_errors"], 3)
        self.assertEqual(find(self.summary, "cfbfastR-cfb-data")["harness_errors"], 0)

    def test_unreadable_harness_issue_is_listed_not_zeroed(self):
        snap = stalled_tag_snap()
        snap["repos"]["sportsdataverse/sportsdataverse-py"]["harness_issues"][0]["errors"] = {}
        s = es.build_summary(snap, stalled_tag_cfg(), NOW)
        self.assertEqual([(r["dataset"], r["errors"]) for r in s["harness_errors"]], [(None, None)])
        self.assertTrue(any("no readable finding counts" in w for w in es.WARNINGS))

    def test_off_season_tags_are_idle(self):
        s = es.build_summary(stalled_tag_snap(), stalled_tag_cfg(), datetime(2026, 12, 14, tzinfo=timezone.utc))
        tags = {t["tag"]: t["state"] for t in s["release_tags"]}
        self.assertEqual(tags["espn_wnba_player_impact"], "idle")
        self.assertEqual(find(s, "wehoop-wnba-data")["stale_tags"], [])

    def test_tag_windows_never_change_producer_fields(self):
        base = es.build_summary(stalled_tag_snap(), fake_cfg(), NOW)
        keys = ("state", "data_state", "updated_at", "any_updated_at", "age_days", "through_season", "tags", "in_season")
        for a, b in zip(base["producers"], self.summary["producers"]):
            self.assertEqual({k: a[k] for k in keys}, {k: b[k] for k in keys})
        legacy = ("tag", "producer", "assets", "newest_asset_at", "max_season")
        self.assertEqual(
            [{k: r[k] for k in legacy} for r in base["release_tags"]],
            [{k: r[k] for k in legacy} for r in self.summary["release_tags"]],
        )

    def test_window_boundary_and_opening_grace(self):
        p = {"season": {"start": "05-08", "end": "10-20"}, "stale_after_days": 7}
        rule = {"repo": "x"}

        def st(newest, now):
            return es.tag_state({"tag": "t", "assets": 1, "newest_asset_at": newest}, rule, p, now.date(), now)

        self.assertEqual(st("2026-09-23T12:00:00Z", NOW), "fresh")  # exactly 7.0 days
        self.assertEqual(st("2026-09-23T09:00:00Z", NOW), "stale")  # 7.1 days
        opening = datetime(2026, 5, 10, 12, tzinfo=timezone.utc)
        self.assertEqual(st("2026-04-01T00:00:00Z", opening), "fresh")  # 2 days into the season
        self.assertEqual(st("2026-04-01T00:00:00Z", datetime(2026, 5, 16, 12, tzinfo=timezone.utc)), "stale")

    def test_wrapping_season_window(self):
        p = {"season": {"start": "08-27", "end": "01-22"}, "stale_after_days": 12}
        now = datetime(2027, 1, 10, 12, tzinfo=timezone.utc)

        def st(newest):
            return es.tag_state({"tag": "t", "assets": 1, "newest_asset_at": newest}, {}, p, now.date(), now)

        self.assertEqual(st("2026-12-20T00:00:00Z"), "stale")
        self.assertEqual(st("2027-01-05T00:00:00Z"), "fresh")
        later = datetime(2027, 2, 1, tzinfo=timezone.utc)
        self.assertEqual(
            es.tag_state({"tag": "t", "assets": 1, "newest_asset_at": "2026-12-20T00:00:00Z"}, {}, p, later.date(), later),
            "idle",
        )

    def test_carried_forward_repo_without_harness_key_warns(self):
        snap = stalled_tag_snap()
        py = snap["repos"]["sportsdataverse/sportsdataverse-py"]
        del py["harness_issues"]
        py["carried_forward"] = True
        es.build_summary(snap, stalled_tag_cfg(), NOW)
        self.assertTrue(any("harness findings are unknown" in w for w in es.WARNINGS))

    def test_existing_fields_unchanged(self):
        # what sdv-db's staleness alert (#416) and sportsdataverse.org/status parse
        wnba = find(self.summary, "wehoop-wnba-data")
        for k in ("repo", "label", "season", "updated_at", "age_days", "stale_after_days", "schedule",
                  "data_state", "state", "in_season", "any_updated_at", "through_season", "tags", "workflows"):
            self.assertIn(k, wnba)
        self.assertIn(wnba["state"], {"fresh", "idle", "stale", "failing", "unknown"})
        self.assertIsInstance(wnba["tags"], int)
        for k in ("generated_at", "producers", "packages", "red_workflows", "unmapped_tags", "release_tags", "warnings"):
            self.assertIn(k, self.summary)

    def test_markdown_shows_tag_problems(self):
        md = es.render_md(stalled_tag_snap(), self.summary)
        self.assertIn("## Tag problems", md)
        self.assertIn("| stale | espn_wnba_player_impact | wehoop-wnba-data |", md)
        self.assertIn("| empty | espn_wnba_officials |", md)
        self.assertIn("| behind the current season | espn_wnba_standings |", md)
        self.assertIn("| espn_wnba_pbp | 3 | wehoop-wnba-data |", md)
        self.assertIn("| stale tags | empty tags | season gaps | harness findings |", md)

    def test_window_prefix_that_matches_no_tag_warns(self):
        cfg = stalled_tag_cfg()
        cfg["producers"][0]["tag_windows"].append({"prefix": "espn_wnba_gone", "stale_after_days": 7})
        es.build_summary(stalled_tag_snap(), cfg, NOW)
        self.assertTrue(any("espn_wnba_gone" in w for w in es.WARNINGS))


class TagWindowConfig(Base):
    def _load(self, windows):
        cfg = stalled_tag_cfg()
        cfg["producers"][0]["tag_windows"] = windows
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "producers.json"
            p.write_text(json.dumps(cfg), encoding="utf-8")
            return es.load_producers(p)

    def test_valid_windows_load(self):
        self._load([{"prefix": "espn_wnba_draft", "stale_after_days": None}, {"prefix": "", "stale_after_days": 9}])

    def test_rejects_bad_windows(self):
        bad = [
            [{"prefix": "mlb_pbp", "stale_after_days": 7}],  # another producer's tag
            [{"prefix": "espn_wnba_", "stale_after_days": 7}, {"prefix": "espn_wnba_draft", "stale_after_days": None}],
            [{"prefix": "espn_wnba_draft", "stale_after_days": 0}],
            [{"prefix": "espn_wnba_draft", "stale_after_days": "7"}],
            [{"prefix": "espn_wnba_draft"}],
            [{"prefix": "espn_wnba_draft", "stale_after_days": 7, "current_season": "no"}],
            [{"prefix": "espn_wnba_draft", "stale_after_days": True}],
            [{"prefix": "espn_wnba_draft", "stale_after_days": -3}],
            ["espn_wnba_draft"],
            None,  # "tag_windows": null
        ]
        for windows in bad:
            with self.subTest(windows=windows), self.assertRaises(SystemExit):
                self._load(windows)


class Harness(Base):
    REPORT = "Run: x\n\n## `cfb_model_pbp` — 16 ERROR finding(s)\n\n| a |\n\n## `nfl_model_pbp` — 1 ERROR finding(s)\n"

    def issue(self, comments):
        return {
            "number": 415,
            "title": "validation drift detected (2026-08-31)",
            "html_url": "https://github.com/sportsdataverse/sportsdataverse-py/issues/415",
            "updated_at": "2026-12-08T00:56:18Z",
            "body": "## `cfb_model_pbp` — 1 ERROR finding(s)\n",
            "comments": comments,
        }

    def test_parse(self):
        self.assertEqual(es.harness_errors(self.REPORT), {"cfb_model_pbp": 16, "nfl_model_pbp": 1})
        self.assertEqual(es.harness_errors(None), {})

    # The headings of the 2026-12-21T20:39:51Z comment on sportsdataverse-py#415.
    GATING = (
        "Re-occurred on 2026-12-21.\n\nValidation drift detected on **2026-12-21**.\n\n"
        "## `cfb_model_pbp` — 5 gating finding(s) (ERROR, or a gated WARN)\n\n| check | message |\n\n"
        "## `nfl_model_pbp` — 36 gating finding(s) (ERROR, or a gated WARN)\n\n| check | message |\n\n"
        "## `nfl_espn_adv_team` — 4 gating finding(s) (ERROR, or a gated WARN)\n"
    )

    def test_the_gating_wording_is_read_and_beats_an_older_report(self):
        want = {"cfb_model_pbp": 5, "nfl_model_pbp": 36, "nfl_espn_adv_team": 4}
        self.assertEqual(es.harness_errors(self.GATING), want)
        h = es.harness_issue("o/r", self.issue(2), lambda path: [{"body": self.REPORT}, {"body": self.GATING}])
        self.assertEqual(h["errors"], want)

    def test_a_newest_report_in_unknown_words_is_unreadable_never_the_older_one(self):
        odd = "## `cfb_model_pbp` — 5 problems\n\n## `nfl_model_pbp` — 36 gating finding(s)\n"
        self.assertEqual(es.harness_errors(odd), {}, "a partial sum would pass for the whole one")
        h = es.harness_issue("o/r", self.issue(2), lambda path: [{"body": self.REPORT}, {"body": odd}])
        self.assertIsNone(h["errors"])

    def test_a_person_quoting_a_dataset_heading_is_not_the_report(self):
        bot, person = {"type": "Bot"}, {"type": "User"}
        comments = [{"user": bot, "body": self.GATING}, {"user": person, "body": "## `cfb_model_pbp`\n\nRepro steps"}]
        h = es.harness_issue("o/r", self.issue(2), lambda path: comments)
        self.assertEqual(h["errors"]["cfb_model_pbp"], 5)

    def test_latest_report_wins_and_human_comment_is_skipped(self):
        calls = []

        def fetch(path):
            calls.append(path)
            return [{"body": "older"}, {"body": self.REPORT}, {"body": "looking into it"}]

        h = es.harness_issue("sportsdataverse/sportsdataverse-py", self.issue(103), fetch)
        self.assertEqual(h["errors"], {"cfb_model_pbp": 16, "nfl_model_pbp": 1})
        self.assertEqual(calls, ["repos/sportsdataverse/sportsdataverse-py/issues/415/comments?per_page=100&page=2"])

    def test_report_on_the_page_before_a_human_only_last_page(self):
        pages = {2: [{"body": "looking into it"}], 1: [{"body": self.REPORT}] + [{"body": "x"}] * 99}

        def fetch(path):
            return pages[int(path.rsplit("=", 1)[1])]

        h = es.harness_issue("o/r", self.issue(101), fetch)
        self.assertEqual(h["errors"], {"cfb_model_pbp": 16, "nfl_model_pbp": 1})

    def test_failed_comments_call_is_unreadable_not_the_body(self):
        def boom(path):
            raise es.GhError("rate limit")

        h = es.harness_issue("o/r", self.issue(3), boom)
        self.assertIsNone(h["errors"])
        self.assertIsNone(es.harness_issue("o/r", self.issue(3), lambda path: None)["errors"])
        self.assertTrue(any("harness comments not read" in w for w in es.WARNINGS))

    def test_no_report_anywhere_is_none(self):
        issue = {**self.issue(1), "body": "no report here"}
        self.assertIsNone(es.harness_issue("o/r", issue, lambda path: [{"body": "hi"}])["errors"])

    def test_no_comments_reads_the_body_without_a_call(self):
        h = es.harness_issue("o/r", self.issue(0), lambda path: self.fail("no call expected"))
        self.assertEqual(h["errors"], {"cfb_model_pbp": 1})

    def test_snapshot_attaches_labelled_issues_only(self):
        issues = [
            {**self.issue(0), "labels": [{"name": es.HARNESS_LABEL}], "assignees": []},
            {**self.issue(0), "number": 9, "labels": [{"name": "bug"}], "assignees": []},
        ]
        fake = FakeGh([("repos/o/r/issues?", issues)])
        with mock.patch.object(es, "gh", fake):
            snap = es.snapshot_repo({"full_name": "o/r", "default_branch": "main"})
        self.assertEqual([h["number"] for h in snap["harness_issues"]], [415])

    def test_only_the_newest_open_harness_issue_counts(self):
        lab = [{"name": es.HARNESS_LABEL}]
        issues = [
            {**self.issue(0), "number": 300, "created_at": "2026-10-01T00:00:00Z", "labels": lab, "assignees": []},
            {**self.issue(0), "created_at": "2026-12-01T00:00:00Z", "labels": lab, "assignees": []},
        ]
        with mock.patch.object(es, "gh", FakeGh([("repos/o/r/issues?", issues)])):
            snap = es.snapshot_repo({"full_name": "o/r", "default_branch": "main"})
        self.assertEqual([h["number"] for h in snap["harness_issues"]], [415])
        self.assertTrue(any("2 open validation:drift issues; counting only #415" in w for w in es.WARNINGS))

    def test_malformed_comments_page_is_unreadable(self):
        self.assertIsNone(es.harness_issue("o/r", self.issue(3), lambda path: {"message": "odd"})["errors"])
        self.assertIsNone(es.harness_issue("o/r", self.issue(3), lambda path: ["not a comment"])["errors"])
        self.assertTrue(any("is not a list of comments" in w for w in es.WARNINGS))

    def test_unreadable_counts_are_a_floor_not_zero(self):
        snap = stalled_tag_snap()
        snap["repos"]["sportsdataverse/sportsdataverse-py"]["harness_issues"][0]["errors"] = None
        s = es.build_summary(snap, stalled_tag_cfg(), NOW)
        self.assertEqual((s["totals"]["harness_errors"], s["totals"]["harness_unreadable"]), (0, 1))
        md = es.render_md(snap, s)
        self.assertIn("| unreadable | ? |", md)
        self.assertIn("**1 harness report(s) unreadable**", md)

    def test_carried_forward_repo_counts(self):
        snap = stalled_tag_snap()
        py = snap["repos"]["sportsdataverse/sportsdataverse-py"]
        py["carried_forward"] = True
        s = es.build_summary(snap, stalled_tag_cfg(), NOW)
        self.assertTrue(all(h["carried_forward"] for h in s["harness_errors"]))
        self.assertEqual(s["totals"]["harness_unreadable"], 0)
        self.assertIn("(carried forward)", es.render_md(snap, s))
        del py["harness_issues"]
        s = es.build_summary(snap, stalled_tag_cfg(), NOW)
        self.assertEqual((s["totals"]["harness_errors"], s["totals"]["harness_unreadable"]), (0, 1))


class MinSeason(Base):
    def test_min_season(self):
        self.assertEqual(es.min_season(["x_2024.parquet", "x_2010.parquet", "x_2025-26.parquet"]), 2010)
        self.assertEqual(es.min_season(["x_2025-26.parquet"]), 2026)  # end-year convention
        self.assertIsNone(es.min_season(["models.zip"]))



# --- coverage: cron windows vs season, problem diff, status line ---------------


def with_crons(snap, crons):
    """crons: {repo: {file: [cron, ...]}}; a repo left out has no `crons` key (unread)."""
    for full, files in crons.items():
        snap["repos"][full]["crons"] = {
            f".github/workflows/{name}": {"sha": name, "crons": cs} for name, cs in files.items()
        }
    return snap


class CronParsing(Base):
    def test_cron_lines_skip_comments(self):
        text = (
            "on:\n  schedule:\n    - cron: '0 6 * * *'  # daily\n    - cron: \"15 3 * 1-4 *\"\n"
            "    # - cron: '0 0 * * *'\n    cron: 0 9 * * 1\n"
        )
        self.assertEqual(es.cron_lines(text), ["0 6 * * *", "15 3 * 1-4 *", "0 9 * * 1"])
        crlf = "\ufeff" + text.replace("\n", "\r\n")
        self.assertEqual(es.cron_lines(crlf), ["0 6 * * *", "15 3 * 1-4 *", "0 9 * * 1"])

    def test_fields(self):
        fires = es.cron_fires_on
        tue, wed, mon, sun = date(2026, 9, 29), date(2026, 9, 30), date(2026, 9, 28), date(2026, 9, 27)
        self.assertTrue(fires("0 6 * * 2", tue))
        self.assertFalse(fires("0 6 * * 2", wed))
        self.assertTrue(fires("0 0 * * 7", sun))  # 7 is Sunday too
        self.assertTrue(fires("0 0 * * MON", mon))
        self.assertTrue(fires("0 0 * * 0", sun))
        self.assertTrue(fires("0 0 */2 * *", tue))  # 29 is odd: 1, 3, ..., 29
        self.assertFalse(fires("0 0 */2 * *", wed))
        self.assertTrue(fires("0 0 * 9-12 MON-FRI", wed))
        self.assertFalse(fires("0 0 * 9-12 MON-FRI", date(2026, 10, 3)))  # Saturday
        self.assertFalse(fires("0 0 * 9-12 MON-FRI", date(2026, 8, 31)))  # August
        self.assertTrue(fires("0 0 * SEP *", wed))

    def test_restricted_day_of_month_and_week_is_or(self):
        self.assertTrue(es.cron_fires_on("0 0 1 * 1", date(2026, 9, 28)))  # a Monday
        self.assertTrue(es.cron_fires_on("0 0 1 * 1", date(2026, 10, 1)))  # the 1st, a Thursday
        self.assertFalse(es.cron_fires_on("0 0 1 * 1", date(2026, 9, 30)))
        self.assertFalse(es.cron_fires_on("0 0 */2 * 1", date(2026, 9, 28)))  # */2 counts as *: AND

    def test_bad_crons_raise(self):
        for bad in ("0 0 * *", "0 0 32 * *", "0 0 * 13 *", "0 0 * * 9", "0 0 5-1 * *", "0 0 * * JAN", "0 0 * SUN *",
                    "99 99 * * *", "0 24 * * *", "60 0 * * *"):
            with self.assertRaises(ValueError, msg=bad):
                es.cron_fires_on(bad, date(2026, 9, 30))


class CronGap(Base):
    SEASON = {"start": "08-27", "end": "01-22"}

    def test_daily_cron_has_one_day_gaps(self):
        g = es.cron_gap(["0 6 * * *"], self.SEASON, NOW.date())
        self.assertEqual(g["max_gap_days"], 1)

    def test_weekly_cron_gap_is_seven(self):
        self.assertEqual(es.cron_gap(["0 6 * * 2"], self.SEASON, NOW.date())["max_gap_days"], 7)

    def test_cron_that_stops_before_the_season_ends(self):
        g = es.cron_gap(["0 13 * 9-12 *"], self.SEASON, NOW.date())
        self.assertEqual((g["max_gap_days"], g["gap_from"], g["gap_to"]), (22, "2026-12-31", "2027-01-22"))

    def test_cron_that_starts_after_the_season_opens(self):
        g = es.cron_gap(["0 13 * 10-12 *"], {"start": "08-27", "end": "12-31"}, NOW.date())
        # the eve of the first run is day 34 of the season on the producer clock
        self.assertEqual((g["max_gap_days"], g["gap_from"], g["gap_to"]), (34, "2026-08-27", "2026-10-01"))

    def test_off_season_today_uses_the_last_season(self):
        g = es.cron_gap(["0 6 * * *"], {"start": "05-08", "end": "06-30"}, NOW.date())
        self.assertEqual(g["run_days"], 54)


class CronWindow(Base):
    def summary(self, crons, cfg=None, **kw):
        return es.build_summary(with_crons(fake_snap(), crons), cfg or fake_cfg(), NOW, **kw)

    def test_states(self):
        s = self.summary(
            {
                "sportsdataverse/wehoop-wnba-data": {"daily_wnba.yml": ["0 7 * * *"], "tests.yml": ["0 0 * * *"]},
                "sportsdataverse/cfbfastR-cfb-data": {"espn_daily_snapshots.yml": ["0 13 * 9-12 *"]},
            }
        )
        wnba, cfb, mlb = find(s, "wnba-data"), find(s, "cfb-data"), find(s, "baseballr-data")
        self.assertEqual(wnba["cron_window"]["state"], "ok")
        self.assertEqual(wnba["cron_window"]["workflows"], ["daily_wnba.yml"])  # tests.yml is no update workflow
        self.assertEqual(cfb["cron_window"]["state"], "drift")
        self.assertEqual(cfb["cron_window"]["max_gap_days"], 22)
        self.assertEqual(mlb["cron_window"]["state"], "unknown")  # never read: not ok
        self.assertEqual(s["coverage"]["cron_drift"], ["sportsdataverse/cfbfastR-cfb-data"])
        self.assertEqual(s["totals"]["cron_drift"], 1)
        self.assertIn("cron_drift:sportsdataverse/cfbfastR-cfb-data", s["coverage"]["problems"])

    def test_no_public_cron_and_disabled_workflows(self):
        snap = with_crons(
            fake_snap(),
            {"sportsdataverse/wehoop-wnba-data": {"daily_wnba.yml": ["0 7 * * *"]}, "sportsdataverse/baseballr-data": {}},
        )
        snap["repos"]["sportsdataverse/wehoop-wnba-data"]["workflows"]["Update WNBA Data"]["state"] = "disabled_manually"
        s = es.build_summary(snap, fake_cfg(), NOW)
        self.assertEqual(find(s, "wnba-data")["cron_window"]["state"], "no_public_cron")
        self.assertEqual(find(s, "baseballr-data")["cron_window"]["state"], "no_public_cron")
        self.assertEqual(s["totals"]["no_public_cron"], 2)

    def test_off_github_vouches_for_nothing_but_keeps_the_public_gap(self):
        cfg = fake_cfg()
        cfg["producers"][0]["off_github"] = "dispatch"  # even a daily public cron reads off_github
        cfg["producers"][1]["off_github"] = "droplet cron"
        crons = {
            "sportsdataverse/cfbfastR-cfb-data": {"espn_daily_snapshots.yml": ["0 13 * 9-12 *"]},
            "sportsdataverse/baseballr-data": {},
            "sportsdataverse/wehoop-wnba-data": {"daily_wnba.yml": ["0 7 * * *"]},
        }
        s = self.summary(crons, cfg)
        wnba, cfb, mlb = (find(s, x)["cron_window"] for x in ("wnba-data", "cfb-data", "baseballr-data"))
        self.assertEqual([wnba["state"], cfb["state"], mlb["state"]], ["off_github", "off_github", "no_public_cron"])
        self.assertEqual((cfb["max_gap_days"], cfb["off_github"]), (22, "droplet cron"))  # gap beside the label
        self.assertEqual(s["coverage"]["off_github"], ["sportsdataverse/wehoop-wnba-data", "sportsdataverse/cfbfastR-cfb-data"])
        self.assertEqual(s["totals"]["off_github"], 2)
        self.assertEqual(s["coverage"]["no_public_cron"], ["sportsdataverse/baseballr-data"])
        self.assertIn("2 publishing partly or fully off GitHub (not checked)", s["coverage"]["status_line"])
        md = es.render_md(with_crons(fake_snap(), crons), s)
        self.assertIn("off GitHub: droplet cron", md)

    def test_public_window_holds_the_public_crons_to_their_part(self):
        cfg = fake_cfg()
        cfg["producers"][1]["off_github"] = "droplet cron"
        cfg["producers"][1]["public_window"] = {"start": "09-01", "end": "12-31"}
        crons = {"sportsdataverse/cfbfastR-cfb-data": {"espn_daily_snapshots.yml": ["0 13 * 9-11 *"]}}
        cw = find(self.summary(crons, cfg), "cfb-data")["cron_window"]
        self.assertEqual((cw["state"], cw["max_gap_days"], cw["gap_from"]), ("drift", 31, "2026-11-30"))
        crons["sportsdataverse/cfbfastR-cfb-data"]["espn_daily_snapshots.yml"] = ["0 13 * 9-12 *"]
        s = self.summary(crons, cfg)
        self.assertEqual(find(s, "cfb-data")["cron_window"]["state"], "ok")
        self.assertIn("ok (public 09-01–12-31)", es.render_md(with_crons(fake_snap(), crons), s))

    def test_bad_public_window_is_refused(self):
        for bad in ({"start": "09-01"}, {"start": "9/1", "end": "12-31"}, "09-01",
                    {"start": "13-01", "end": "12-31"}, {"start": "09-01-02", "end": "12-31"},
                    {"start": "02-30", "end": "12-31"}, {"start": 901, "end": "12-31"}):
            cfg = fake_cfg()
            cfg["producers"][0]["public_window"] = bad
            with tempfile.TemporaryDirectory() as d, self.subTest(bad=bad), self.assertRaises(SystemExit):
                p = Path(d) / "producers.json"
                p.write_text(json.dumps(cfg), encoding="utf-8")
                es.load_producers(p)

    def test_raw_repo_crons_are_not_read(self):
        snap = fake_snap()
        snap["repos"]["sportsdataverse/raw"] = repo("sportsdataverse/raw", [])
        cfg = fake_cfg()
        cfg["producers"][1]["raw_repo"] = "sportsdataverse/raw"
        es.collect_crons(snap, cfg, {}, FakeGh([]))
        self.assertNotIn("crons", snap["repos"]["sportsdataverse/raw"])

    def test_off_github_must_be_a_reason(self):
        for bad in ("", "  ", True, None):
            cfg = fake_cfg()
            cfg["producers"][0]["off_github"] = bad
            with tempfile.TemporaryDirectory() as d, self.subTest(bad=bad), self.assertRaises(SystemExit):
                p = Path(d) / "producers.json"
                p.write_text(json.dumps(cfg), encoding="utf-8")
                es.load_producers(p)

    def test_unreadable_cron_is_skipped_with_a_warning(self):
        s = self.summary({"sportsdataverse/wehoop-wnba-data": {"daily_wnba.yml": ["@daily", "0 7 * * *"]}})
        self.assertEqual(find(s, "wnba-data")["cron_window"]["state"], "ok")
        self.assertTrue(any("unreadable cron" in w for w in s["warnings"]))

    def test_cron_window_never_changes_producer_fields(self):
        plain = es.build_summary(fake_snap(), fake_cfg(), NOW)
        drift = self.summary({"sportsdataverse/cfbfastR-cfb-data": {"espn_daily_snapshots.yml": ["0 13 * 9-12 *"]}})
        for a, b in zip(plain["producers"], drift["producers"]):
            self.assertEqual({k: v for k, v in a.items() if k != "cron_window"}, {k: v for k, v in b.items() if k != "cron_window"})


class CronSnapshot(Base):
    LISTING = [
        {"name": "a.yml", "path": ".github/workflows/a.yml", "sha": "s2"},
        {"name": "README.md", "path": ".github/workflows/README.md", "sha": "r"},
    ]
    BODY = {"content": __import__("base64").b64encode(b"on:\n  schedule:\n    - cron: '0 6 * * *'\n").decode()}

    def test_reads_a_file_only_when_its_sha_moved(self):
        fake = FakeGh([("repos/o/r/contents/.github/workflows?", self.LISTING), ("repos/o/r/contents/.github/workflows/a.yml", self.BODY)])
        kept = {".github/workflows/a.yml": {"sha": "s2", "v": es.CRON_PARSER_V, "crons": ["kept"]}}
        out = es.snapshot_crons("o/r", "main", kept, fake)
        self.assertEqual(out, kept)
        self.assertEqual(len(fake.calls), 1)
        out = es.snapshot_crons("o/r", "main", {".github/workflows/a.yml": {"sha": "s1", "crons": ["old"]}}, fake)
        self.assertEqual(out[".github/workflows/a.yml"], {"sha": "s2", "v": es.CRON_PARSER_V, "crons": ["0 6 * * *"]})
        # an entry from an older parser is read again even when the sha is the same
        out = es.snapshot_crons("o/r", "main", {".github/workflows/a.yml": {"sha": "s2", "crons": ["old"]}}, fake)
        self.assertEqual(out[".github/workflows/a.yml"]["crons"], ["0 6 * * *"])

    def test_deleted_workflows_folder_is_not_carried_forward(self):
        snap, cfg = fake_snap(), fake_cfg()
        snap["repos"]["sportsdataverse/wehoop-wnba-data"]["workflows"] = {}
        snap["repos"]["sportsdataverse/wehoop-wnba-data"]["red_workflows"] = []
        old = {".github/workflows/daily_wnba.yml": {"sha": "x", "v": 1, "crons": ["0 7 * * *"]}}
        es.collect_crons(snap, cfg, {"sportsdataverse/wehoop-wnba-data": {"crons": old}}, FakeGh([]))
        self.assertEqual(snap["repos"]["sportsdataverse/wehoop-wnba-data"]["crons"], {})
        s = es.build_summary(snap, cfg, NOW)
        self.assertEqual(find(s, "wnba-data")["cron_window"]["state"], "no_public_cron")

    def test_no_workflows_folder_is_empty(self):
        self.assertEqual(es.snapshot_crons("o/r", "main", None, FakeGh([])), {})

    def test_missing_listing_or_file_raises_never_no_crons(self):
        with self.assertRaises(es.GhError):  # the repo has workflows: absent listing is a failure
            es.snapshot_crons("o/r", "main", None, FakeGh([]), expect=True)
        for body in (None, {"message": "x"}, {"content": "x", "encoding": "none"}):
            fake = FakeGh([("repos/o/r/contents/.github/workflows?", self.LISTING), ("repos/o/r/contents/.github/workflows/a.yml", body)])
            with self.subTest(body=body), self.assertRaises(es.GhError):
                es.snapshot_crons("o/r", "main", {}, fake)

    def test_failed_file_read_carries_last_nights_crons(self):
        snap, cfg = fake_snap(), fake_cfg()
        listing = [{"name": "daily_wnba.yml", "path": ".github/workflows/daily_wnba.yml", "sha": "new"}]
        fake = FakeGh([("repos/sportsdataverse/wehoop-wnba-data/contents/.github/workflows?", listing)])
        old = {".github/workflows/daily_wnba.yml": {"sha": "old", "crons": ["0 7 * * *"]}}
        es.collect_crons(snap, cfg, {"sportsdataverse/wehoop-wnba-data": {"crons": old}}, fake)
        self.assertEqual(snap["repos"]["sportsdataverse/wehoop-wnba-data"]["crons"], old)
        self.assertNotIn("crons", snap["repos"]["sportsdataverse/cfbfastR-cfb-data"])  # has workflows, no listing

    def test_failed_read_carries_forward_or_stays_unknown(self):
        snap, cfg = fake_snap(), fake_cfg()
        fake = FakeGh([], errors=("repos/sportsdataverse/",))
        old = {".github/workflows/daily_wnba.yml": {"sha": "x", "crons": ["0 7 * * *"]}}
        es.collect_crons(snap, cfg, {"sportsdataverse/wehoop-wnba-data": {"crons": old}}, fake)
        self.assertEqual(snap["repos"]["sportsdataverse/wehoop-wnba-data"]["crons"], old)
        self.assertNotIn("crons", snap["repos"]["sportsdataverse/baseballr-data"])
        self.assertTrue(any("crons carried forward" in w for w in es.WARNINGS))
        self.assertTrue(any("crons unreadable" in w for w in es.WARNINGS))
        s = es.build_summary(snap, cfg, NOW)
        self.assertEqual(find(s, "wnba-data")["cron_window"]["state"], "ok")
        self.assertEqual(find(s, "baseballr-data")["cron_window"]["state"], "unknown")


class CoverageDiff(Base):
    def test_first_run_is_a_baseline(self):
        s = es.build_summary(fake_snap(), fake_cfg(), NOW)
        cov = s["coverage"]
        self.assertTrue(cov["baseline"])
        self.assertEqual((cov["new"], cov["cleared"]), ([], []))
        self.assertIn("first run, no diff yet", cov["status_line"])
        self.assertIn("not checked: droplet crons, season rollover, schedule_active", cov["status_line"])
        self.assertIn(" 4 harness findings", es.build_summary(stalled_tag_snap(), stalled_tag_cfg(), NOW)["coverage"]["status_line"])
        self.assertEqual(cov["blind_spots"], list(es.BLIND_SPOTS))

    def test_new_and_cleared(self):
        snap, cfg = stalled_tag_snap(), stalled_tag_cfg()
        now_problems = es.build_summary(snap, cfg, NOW)["coverage"]["problems"]
        self.assertIn("stale:espn_wnba_player_impact", now_problems)
        self.assertIn("harness:sportsdataverse/sportsdataverse-py:espn_wnba_pbp", now_problems)
        prev = {"coverage": {"problems": ["stale:gone_tag", *now_problems[1:]]}}
        cov = es.build_summary(snap, cfg, NOW, prev_summary=prev)["coverage"]
        self.assertFalse(cov["baseline"])
        self.assertEqual(cov["new"], now_problems[:1])
        self.assertEqual(cov["cleared"], ["stale:gone_tag"])
        self.assertIn("1 new, 1 cleared since the last run", cov["status_line"])

    def test_unknown_tonight_is_held_not_cleared(self):
        snap, cfg = stalled_tag_snap(), stalled_tag_cfg()
        snap["repos"]["sportsdataverse/sportsdataverse-py"]["harness_issues"][0]["errors"] = None
        prev = {"coverage": {"problems": [
            "harness:sportsdataverse/sportsdataverse-py:espn_wnba_pbp",
            "cron_drift:sportsdataverse/baseballr-data",  # crons never read tonight: unknown
            "stale:gone_tag",
        ]}}
        cov = es.build_summary(snap, cfg, NOW, prev_summary=prev)["coverage"]
        self.assertEqual(cov["cleared"], ["stale:gone_tag"])
        self.assertEqual(sorted(cov["held_unknown"]), sorted(prev["coverage"]["problems"][:2]))
        self.assertTrue(set(cov["held_unknown"]) <= set(cov["problems"]))

    def test_repo_missing_from_the_snapshot_is_held(self):
        snap, cfg = stalled_tag_snap(), stalled_tag_cfg()
        del snap["repos"]["sportsdataverse/sportsdataverse-py"]
        del snap["repos"]["sportsdataverse/baseballr-data"]
        prev = {"coverage": {"problems": [
            "harness:sportsdataverse/sportsdataverse-py:espn_wnba_pbp",
            "cron_drift:sportsdataverse/baseballr-data",
        ]}}
        cov = es.build_summary(snap, cfg, NOW, prev_summary=prev)["coverage"]
        self.assertEqual(cov["cleared"], [])
        self.assertEqual(sorted(cov["held_unknown"]), sorted(prev["coverage"]["problems"]))

    def test_old_summary_without_coverage_is_a_baseline(self):
        s = es.build_summary(fake_snap(), fake_cfg(), NOW, prev_summary={"totals": {}})
        self.assertTrue(s["coverage"]["baseline"])

    def test_markdown_carries_the_status_line_and_blind_spots(self):
        snap = with_crons(fake_snap(), {"sportsdataverse/cfbfastR-cfb-data": {"espn_daily_snapshots.yml": ["0 13 * 9-12 *"]}})
        s = es.build_summary(snap, fake_cfg(), NOW)
        md = es.render_md(snap, s)
        self.assertIn("**Coverage:** " + s["coverage"]["status_line"].replace("|", "\\|"), md)
        sec = md.split("## Coverage: cron windows vs season")[1].split("## Red default-branch")[0]
        self.assertIn(es.BLIND_SPOTS[0], sec)
        self.assertIn("| cfbfastR-cfb-data | yes | drift | 12 | 22 | 2026-12-31 → 2027-01-22 |", sec)


def orch_feed(hours_old=2, rows=None):
    """An orch-coverage.json as sdv_orch.coverage writes it (schema 1)."""
    gen = (NOW - timedelta(hours=hours_old)).strftime("%Y-%m-%dT%H:%M:%SZ")
    row = lambda pipeline, repo, state, gap=False, **kw: {  # noqa: E731
        "pipeline": pipeline,
        "producer_repo": repo,
        "state": state,
        "rollover_gap": gap,
        "season_now": 2026,
        "season_max": 2025 if gap else 2026,
        "schedule_active": True,
        "running": True,
        "max_gap_days": 1,
        "crons": ["0 7 * * *"],
        **kw,
    }
    return {
        "schema": 1,
        "generated_at": gen,
        "status_line": "x",
        "pipelines": rows
        if rows is not None
        else [
            row("wnba", "wehoop-wnba-data", "rollover_gap", True),
            row("wnba_stats", "wehoop-wnba-data", "ok"),
            row("cfb", "cfbfastR-cfb-data", "cron_drift"),
            row("nba", "hoopR-nba-data", "inactive_in_season"),
            row("mbb", "hoopR-mbb-data", "unknown", None, season_now=None),
        ],
    }


class OrchFeed(Base):
    """sdv-orch's orch-coverage.json: the droplet side, additive to the public cron check."""

    def test_a_feed_that_cannot_be_read_is_none_with_a_warning(self):
        def down(url):
            raise OSError("HTTP Error 404")

        self.assertIsNone(es.orch_coverage(down))
        self.assertIsNone(es.orch_coverage(lambda url: {"schema": 2, "pipelines": []}))
        self.assertIsNone(es.orch_coverage(lambda url: [1]))
        self.assertIsNone(
            es.orch_coverage(
                lambda url: {**orch_feed(), "generated_at": "2026-09-30T10:00:00"}
            )
        )
        self.assertIsNone(
            es.orch_coverage(
                lambda url: {**orch_feed(), "pipelines": [{"state": "ok"}]}
            )
        )
        self.assertTrue(all("orch-coverage feed not read" in w for w in es.WARNINGS))
        feed = orch_feed()
        self.assertIs(es.orch_coverage(lambda url: feed), feed)

    def test_a_fresh_feed_adds_the_droplet_side_and_narrows_the_blind_spots(self):
        plain = es.build_summary(fake_snap(), fake_cfg(), NOW)
        s = es.build_summary(fake_snap(), fake_cfg(), NOW, orch=orch_feed())
        wnba, cfb, mlb = (
            find(s, "wnba-data"),
            find(s, "cfb-data"),
            find(s, "baseballr-data"),
        )
        self.assertEqual(
            wnba["cron_window"]["orch"]["state"], "rollover_gap"
        )  # worst of its two pipelines
        self.assertEqual(
            [r["pipeline"] for r in wnba["cron_window"]["orch"]["pipelines"]],
            ["wnba", "wnba_stats"],
        )
        self.assertEqual(cfb["cron_window"]["orch"]["state"], "cron_drift")
        self.assertNotIn("orch", mlb["cron_window"])  # no pipeline publishes it
        for p in plain["producers"]:  # the public check itself is unchanged
            self.assertEqual(
                find(s, p["repo"])["cron_window"]["state"], p["cron_window"]["state"]
            )
        cov = s["coverage"]
        for k in ("rollover_gap:wnba", "orch_cron_drift:cfb", "inactive:nba"):
            self.assertIn(k, cov["problems"])
        self.assertNotIn("cron_drift:cfb", cov["problems"])
        self.assertTrue(cov["orch"]["fresh"])
        self.assertEqual(cov["orch"]["unknown"], ["mbb"])
        line = cov["status_line"]
        self.assertNotIn("not checked: droplet crons", line)
        self.assertIn(
            "droplet (sdv-orch 2026-09-30): 1 rollover gap · 1 inactive in season · 1 droplet cron gap",
            line,
        )
        self.assertIn(
            "not checked: repository_dispatch chains, season rollover for mbb", line
        )
        self.assertEqual(
            cov["blind_spots"],
            [
                "repository_dispatch chains are not read",
                "season rollover is not checked for mbb (no season_expr result)",
            ],
        )

    def test_a_hostile_or_broken_feed_is_none_never_a_crash(self):
        import http.client

        def truncated(url):
            raise http.client.IncompleteRead(b"{")

        def nested(url):
            raise RecursionError("maximum recursion depth exceeded")

        for fetch in (truncated, nested):
            self.assertIsNone(es.orch_coverage(fetch))
            self.assertIsNone(es.cran_downloads_badge(["sportsdataverse/hoopR"], fetch))
        for bad in (
            {"state": ["x"]},
            {"state": {"a": 1}},
            {"pipeline": "a|b\n## x"},
            {"state": "ok\n## x"},
            {"pipeline": "wnba\n"},
            {"state": "ok\n"},
            {"max_gap_days": float("nan")},
        ):
            feed = orch_feed()
            feed["pipelines"][0].update(bad)
            self.assertIsNone(es.orch_coverage(lambda url, feed=feed: feed), bad)
        self.assertEqual(es._cell("a\nb|c"), "a b\\|c")

    def test_cron_drift_outranks_rollover_and_a_hidden_rollover_stays_a_problem(self):
        """A worse state hides rollover_gap in sdv-orch's `state`; its key follows the flag."""
        feed = orch_feed()
        wnba = next(r for r in feed["pipelines"] if r["pipeline"] == "wnba")
        wnba["state"] = "cron_drift"  # rollover_gap stays True
        next(r for r in feed["pipelines"] if r["pipeline"] == "wnba_stats")["state"] = "rollover_gap"
        prev = {"coverage": {"problems": ["rollover_gap:wnba"]}}
        s = es.build_summary(fake_snap(), fake_cfg(), NOW, prev_summary=prev, orch=feed)
        self.assertEqual(find(s, "wnba-data")["cron_window"]["orch"]["state"], "cron_drift")
        self.assertIn("rollover_gap:wnba", s["coverage"]["problems"])
        self.assertIn("orch_cron_drift:wnba", s["coverage"]["problems"])
        self.assertEqual(s["coverage"]["cleared"], [])
        # not running here, or on GitHub: the droplet's season_max is not its season
        wnba.update(state="on_github", running=False)
        s = es.build_summary(fake_snap(), fake_cfg(), NOW, orch=feed)
        self.assertNotIn("rollover_gap:wnba", s["coverage"]["problems"])

    def test_off_github_producers_without_a_pipeline_stay_unread(self):
        cfg = fake_cfg()
        mlb = next(p for p in cfg["producers"] if p["repo"].endswith("baseballr-data"))
        mlb["off_github"] = "manual: scripts/run.sh"
        cov = es.build_summary(fake_snap(), cfg, NOW, orch=orch_feed())["coverage"]
        self.assertIn("not checked: repository_dispatch chains, droplet crons for baseballr-data", cov["status_line"])
        self.assertIn("no sdv-orch pipeline publishes baseballr-data: its off-GitHub runs are not read", cov["blind_spots"])

    def test_freshness_is_under_36_hours_and_never_from_the_future(self):
        fresh = lambda feed: es.build_summary(fake_snap(), fake_cfg(), NOW, orch=feed)["coverage"]["orch"]["fresh"]  # noqa: E731
        self.assertTrue(fresh(orch_feed(hours_old=35)))
        self.assertFalse(fresh(orch_feed(hours_old=36)))
        self.assertTrue(fresh(orch_feed(hours_old=-0.5)))  # clock skew
        self.assertFalse(fresh(orch_feed(hours_old=-24 * 400)))

    def test_a_producers_droplet_state_is_its_worst_pipeline_in_sdv_orch_order(self):
        """rollover_gap is advisory in sdv-orch: a pipeline that does not run outranks it."""
        feed = orch_feed()
        for r in feed["pipelines"]:
            if r["pipeline"] == "wnba_stats":
                r["state"] = "inactive_in_season"
        s = es.build_summary(fake_snap(), fake_cfg(), NOW, orch=feed)
        self.assertEqual(find(s, "wnba-data")["cron_window"]["orch"]["state"], "inactive_in_season")
        self.assertEqual(es.ORCH_STATES[0], "unknown")
        self.assertEqual(es.ORCH_STATES[-1], "ok")

    def test_a_stale_or_missing_feed_keeps_the_blind_spots_and_holds_last_nights_keys(
        self,
    ):
        prev = {
            "coverage": {
                "problems": ["rollover_gap:wnba", "inactive:nba", "orch_cron_drift:cfb"]
            }
        }
        for orch in (None, orch_feed(hours_old=40)):
            es.WARNINGS.clear()
            s = es.build_summary(
                fake_snap(), fake_cfg(), NOW, prev_summary=prev, orch=orch
            )
            cov = s["coverage"]
            self.assertTrue(
                cov["status_line"].endswith(
                    " · not checked: droplet crons, season rollover, schedule_active"
                )
            )
            self.assertEqual(cov["blind_spots"], list(es.BLIND_SPOTS))
            self.assertEqual(
                sorted(cov["held_unknown"]), sorted(prev["coverage"]["problems"])
            )
            self.assertEqual(cov["cleared"], [])
            self.assertFalse(cov["orch"]["fresh"])
            self.assertTrue(all("orch" not in p["cron_window"] for p in s["producers"]))
            self.assertEqual(bool(orch), any("over 36 h old" in w for w in es.WARNINGS))

    def test_an_unknown_pipeline_holds_its_keys_and_a_recovered_one_clears(self):
        prev = {
            "coverage": {
                "problems": [
                    "inactive:mbb",
                    "orch_cron_drift:wnba_stats",
                    "rollover_gap:gone",
                ]
            }
        }
        cov = es.build_summary(
            fake_snap(), fake_cfg(), NOW, prev_summary=prev, orch=orch_feed()
        )["coverage"]
        self.assertEqual(
            cov["held_unknown"], ["inactive:mbb"]
        )  # mbb's season_expr failed tonight
        self.assertEqual(
            cov["cleared"], ["orch_cron_drift:wnba_stats", "rollover_gap:gone"]
        )

    def test_markdown_shows_the_droplet_state_beside_the_public_one(self):
        snap = fake_snap()
        md = es.render_md(
            snap, es.build_summary(snap, fake_cfg(), NOW, orch=orch_feed())
        )
        sec = md.split("## Coverage: cron windows vs season")[1].split(
            "## Red default-branch"
        )[0]
        self.assertIn(
            "| wehoop-wnba-data | yes | unknown<br>droplet: rollover_gap |", sec
        )
        self.assertIn("droplet (sdv-orch 2026-09-30)", md)


class OrchWindows(Base):
    """producers.json orch_windows: an sdv-orch pipeline judged on its own season window."""

    LIVE = HERE / "fixtures" / "orch-coverage-2026-12-15.json"  # the served feed, 09:56Z

    @staticmethod
    def _baseball(state="cron_drift"):
        # sdv-orch's 2026-12-15 row: daily Feb-Jun plus the 1st of Jan and Jul-Dec
        return {
            "pipeline": "ncaa_baseball", "producer_repo": "baseballr-data", "state": state,
            "rollover_gap": False, "season_now": 2026, "season_max": 2026,
            "schedule_active": False, "running": True, "max_gap_days": 31,
            "crons": ["0 11 * 2-6 *", "0 11 1 1,7-12 *"],
            "crontab_crons": ["30 9 * 2-6 *", "30 9 1 1,7-12 *"],
        }

    @staticmethod
    def _cfg(ow):
        cfg = fake_cfg()
        bb = next(p for p in cfg["producers"] if p["repo"].endswith("baseballr-data"))
        bb["orch_windows"] = ow
        return cfg

    COLLEGE = {"ncaa_baseball": {"season": {"start": "02-13", "end": "06-30"}, "stale_after_days": 7}}

    def test_a_pipeline_with_its_own_window_is_judged_on_it(self):
        feed = orch_feed(rows=[self._baseball()])
        s = es.build_summary(fake_snap(), self._cfg(self.COLLEGE), NOW, orch=feed)
        row = find(s, "baseballr-data")["cron_window"]["orch"]["pipelines"][0]
        self.assertEqual(row["state"], "ok")
        self.assertEqual(row["window"], {"start": "02-13", "end": "06-30"})
        self.assertLessEqual(row["max_gap_days"], 7)
        self.assertNotIn("orch_cron_drift:ncaa_baseball", s["coverage"]["problems"])
        # without the entry the producer's MLB window stands, as sdv-orch scored it
        s = es.build_summary(fake_snap(), fake_cfg(), NOW, orch=orch_feed(rows=[self._baseball()]))
        row = find(s, "baseballr-data")["cron_window"]["orch"]["pipelines"][0]
        self.assertEqual((row["state"], row["window"]), ("cron_drift", None))
        self.assertIn("orch_cron_drift:ncaa_baseball", s["coverage"]["problems"])

    def test_its_own_window_still_finds_a_gap_and_a_stopped_pipeline(self):
        row = self._baseball()
        row["crontab_crons"] = ["30 9 * 2-4 *"]  # stops in April: May-June unscraped
        s = es.build_summary(fake_snap(), self._cfg(self.COLLEGE), NOW, orch=orch_feed(rows=[row]))
        got = find(s, "baseballr-data")["cron_window"]["orch"]["pipelines"][0]
        self.assertEqual(got["state"], "cron_drift")
        self.assertGreater(got["max_gap_days"], 7)
        stopped = {**self._baseball(), "running": False, "crontab_crons": []}
        spring = NOW.replace(month=4, day=1)
        feed = orch_feed(rows=[stopped])
        feed["generated_at"] = spring.strftime("%Y-%m-%dT%H:%M:%SZ")
        s = es.build_summary(fake_snap(), self._cfg(self.COLLEGE), spring, orch=feed)
        self.assertIn("inactive:ncaa_baseball", s["coverage"]["problems"])

    def test_states_the_window_does_not_decide_and_broken_crons_are_kept(self):
        ow, day = self.COLLEGE["ncaa_baseball"], NOW.date()
        for state in ("unknown", "unscored", "on_github"):
            row = self._baseball(state)
            self.assertIs(es.orch_rejudge(row, ow, day), row)
        for field in ("crons", "crontab_crons"):
            for bad in ([7], 5, True, "30 9 * 2-6 *", {"a": 1}, None):
                row = {**self._baseball(), "schedule_active": True, field: bad}
                with self.subTest(field=field, bad=bad):
                    self.assertIs(es.orch_rejudge(row, ow, day), row)
            row = self._baseball()
            del row[field]
            self.assertIs(es.orch_rejudge(row, ow, day), row)
        # a hostile feed never stops the page
        feed = orch_feed(rows=[{**self._baseball(), "crons": 5}])
        s = es.build_summary(fake_snap(), self._cfg(self.COLLEGE), NOW, orch=feed)
        self.assertIn("orch_cron_drift:ncaa_baseball", s["coverage"]["problems"])

    def test_each_state_in_sdv_orchs_order(self):
        """sdv_orch.coverage.score, branch by branch: inactive beats drift; drift is a gap past
        stale_after_days (a gap of exactly that is fine); rollover_gap only when running."""
        ow = {"season": {"start": "02-13", "end": "06-30"}, "stale_after_days": 7}
        day = date(2026, 4, 1)  # in season
        base = {**self._baseball("ok"), "crons": [], "crontab_crons": ["0 9 * 2-6 *"]}

        def judge(**kw):
            return es.orch_rejudge({**base, **kw}, ow, day)

        self.assertEqual(judge()["state"], "ok")
        self.assertEqual(judge(running=False)["state"], "inactive_in_season")
        self.assertEqual(judge(running=False, crontab_crons=[])["state"], "inactive_in_season")
        self.assertEqual(judge(rollover_gap=True)["state"], "rollover_gap")
        self.assertEqual(judge(rollover_gap=True, running=False, state="rollover_gap")["state"], "inactive_in_season")
        # out of season and not running: a season past season_max is not a rollover gap
        idle = es.orch_rejudge({**base, "rollover_gap": True, "running": False}, ow, date(2026, 9, 1))
        self.assertEqual(idle["state"], "ok")
        # a March-only window: runs every 7 days leave a 7-day gap (ok, the rule is a strict
        # >), every 8 days an 8-day gap (drift, which also outranks rollover_gap)
        march = {"season": {"start": "03-01", "end": "03-31"}, "stale_after_days": 7}
        g7 = es.orch_rejudge({**base, "crontab_crons": ["0 9 1,8,15,22,29 3 *"]}, march, date(2026, 3, 20))
        self.assertEqual((g7["max_gap_days"], g7["state"]), (7, "ok"))
        g8 = es.orch_rejudge({**base, "crontab_crons": ["0 9 1,9,17,25 3 *"]}, march, date(2026, 3, 20))
        self.assertEqual((g8["max_gap_days"], g8["state"]), (8, "cron_drift"))
        g8r = es.orch_rejudge({**base, "rollover_gap": True, "crontab_crons": ["0 9 1,9,17,25 3 *"]}, march, date(2026, 3, 20))
        self.assertEqual(g8r["state"], "cron_drift")
        # Prefect crons count only when the schedule is active
        off = judge(crons=["0 9 * 2-6 *"], crontab_crons=[], schedule_active=False)
        on = judge(crons=["0 9 * 2-6 *"], crontab_crons=[], schedule_active=True)
        self.assertEqual((off["state"], on["state"]), ("cron_drift", "ok"))

    def test_rejudging_on_the_producers_own_window_reproduces_sdv_orch(self):
        """The page's re-score is sdv_orch.coverage.score's: every live row it may re-decide,
        scored on its producer's own season, comes out as sdv-orch wrote it."""
        feed = json.loads(self.LIVE.read_text(encoding="utf-8"))
        today = es.iso(feed["generated_at"]).date()
        prods = {p["repo"]: p for p in es.load_producers(PRODUCERS)["producers"]}
        n = 0
        for row in feed["pipelines"]:
            p = prods.get(f"sportsdataverse/{row['producer_repo']}")
            if p is None or row["state"] not in es.ORCH_WINDOWED:
                continue
            got = es.orch_rejudge(row, {"season": p["season"], "stale_after_days": p["stale_after_days"]}, today)
            with self.subTest(pipeline=row["pipeline"]):
                keys = ("state", "max_gap_days", "gap_from", "gap_to", "in_season")
                self.assertEqual([got[k] for k in keys], [row[k] for k in keys])
            n += 1
        self.assertGreaterEqual(n, 10)

    def test_the_live_feed_judges_college_baseball_on_its_own_calendar(self):
        feed = json.loads(self.LIVE.read_text(encoding="utf-8"))
        bb = next(p for p in es.load_producers(PRODUCERS)["producers"] if p["repo"].endswith("baseballr-data"))
        row = next(r for r in feed["pipelines"] if r["pipeline"] == "ncaa_baseball")
        self.assertEqual(row["state"], "cron_drift")  # sdv-orch, on the MLB window
        got = es.orch_rejudge(row, bb["orch_windows"]["ncaa_baseball"], es.iso(feed["generated_at"]).date())
        self.assertEqual(got["state"], "ok")

    def test_scored_on_the_feeds_day_and_a_dead_entry_is_named(self):
        # a stopped pipeline in a feed scored on 06-30 (the season's last day) and read the
        # next day: on sdv-orch's day it is inactive in season; on the page's day it would be
        # out of season, so judged only as a whole-season gap
        stopped = {**self._baseball("ok"), "running": False, "crontab_crons": []}
        feed = orch_feed(rows=[stopped])
        feed["generated_at"] = "2026-06-30T09:00:00Z"
        now = datetime(2026, 7, 1, 12, tzinfo=timezone.utc)
        s = es.build_summary(fake_snap(), self._cfg(self.COLLEGE), now, orch=feed)
        self.assertIn("inactive:ncaa_baseball", s["coverage"]["problems"])
        self.assertNotIn("orch_cron_drift:ncaa_baseball", s["coverage"]["problems"])
        es.WARNINGS.clear()
        cfg = self._cfg({**self.COLLEGE, "ncaa_softball": self.COLLEGE["ncaa_baseball"]})
        es.build_summary(fake_snap(), cfg, NOW, orch=orch_feed(rows=[self._baseball()]))
        self.assertTrue(any("orch_windows 'ncaa_softball' matches no pipeline" in w for w in es.WARNINGS))

    def test_an_unreadable_cron_is_skipped_as_sdv_orch_skips_it(self):
        ow, day = self.COLLEGE["ncaa_baseball"], date(2026, 4, 1)
        good = {**self._baseball("ok"), "crontab_crons": ["30 9 * 2-6 *"]}
        bad = {**good, "crontab_crons": ["0 9 * 13 *", "@reboot", "30 9 * 2-6 *"]}
        keys = ("state", "max_gap_days", "gap_from", "gap_to", "in_season")
        self.assertEqual([es.orch_rejudge(bad, ow, day)[k] for k in keys],
                         [es.orch_rejudge(good, ow, day)[k] for k in keys])

    def test_window_is_the_pages_own_field_and_the_markdown_names_it(self):
        other = {**self._baseball("unknown"), "pipeline": "mlb", "window": {"start": "x", "end": "y"}}
        feed = orch_feed(rows=[self._baseball(), other])
        s = es.build_summary(fake_snap(), self._cfg(self.COLLEGE), NOW, orch=feed)
        rows = {r["pipeline"]: r for r in find(s, "baseballr-data")["cron_window"]["orch"]["pipelines"]}
        self.assertIsNone(rows["mlb"]["window"])  # the feed's value is never published
        self.assertEqual(rows["ncaa_baseball"]["window"], {"start": "02-13", "end": "06-30"})
        md = es.render_md(fake_snap(), s)
        self.assertIn("(ncaa_baseball judged 02-13–06-30)", md)
        self.assertIn("`orch_windows`", md)

    def test_a_tag_window_season_judges_those_tags_on_their_own_calendar(self):
        bb = {"season": {"start": "02-13", "end": "11-02"}, "stale_after_days": 7}
        college = {**bb, "tag_windows": [{"prefix": "ncaa_baseball_", "stale_after_days": 7,
                                          "season": {"start": "02-13", "end": "06-30"}}]}
        now = datetime(2026, 8, 15, 12, tzinfo=timezone.utc)  # MLB in season, college not

        def st(tag, p):
            t = {"tag": tag, "assets": 1, "newest_asset_at": "2026-07-01T09:00:00Z"}
            return es.tag_state(t, {"repo": "x"}, p, now.date(), now)

        self.assertEqual(st("ncaa_baseball_pbp", bb), "stale")
        self.assertNotEqual(st("ncaa_baseball_pbp", college), "stale")
        self.assertEqual(st("mlb_pbp", college), "stale")  # other tags keep the producer's season
        self.assertEqual(es.tag_window("mlb_pbp", college)["season"], bb["season"])

    def _two_leagues(self, mlb_at, college_at, now):
        """baseballr-data as producers.json has it, with these two play-by-play releases."""
        cfg = es.load_producers(PRODUCERS)
        snap = fake_snap()
        snap["repos"][es.HUB]["releases"] = {
            tag: {"assets": 1, "newest_asset_at": at, "max_season": season}
            for tag, at, season in (("mlb_pbp", mlb_at, 2027), ("ncaa_baseball_pbp", college_at, 2027)) if at}
        return find(es.build_summary(snap, cfg, now), "baseballr-data")

    def test_one_league_cannot_hide_behind_the_other(self):
        fresh, old = "2027-05-09T09:00:00Z", "2027-04-20T09:00:00Z"
        may = datetime(2027, 5, 10, 12, tzinfo=timezone.utc)  # both leagues in season
        states = lambda row: {x["label"]: x["data_state"] for x in row["leagues"]}  # noqa: E731
        for mlb, college, late in ((old, fresh, "MLB"), (fresh, old, "college")):
            row = self._two_leagues(mlb, college, may)
            self.assertEqual(row["updated_at"], fresh)
            self.assertEqual(row["data_state"], "stale")
            self.assertEqual(states(row)[late], "stale")
            self.assertEqual(es.producer_badges({**row, "state": "stale"})["status"]["message"], f"{late} stale 20d")
        both = self._two_leagues(fresh, fresh, may)
        self.assertEqual((both["data_state"], states(both)), ("fresh", {"MLB": "fresh", "college": "fresh"}))
        self.assertEqual(es.producer_badges(both)["through"]["message"], "2027 season")

    def test_each_league_is_judged_on_its_own_calendar(self):
        last_fall, day = "2026-12-22T09:00:00Z", "2027-03-09T09:00:00Z"
        march = self._two_leagues(last_fall, day, datetime(2027, 3, 10, 12, tzinfo=timezone.utc))
        self.assertEqual([x["data_state"] for x in march["leagues"]], ["idle", "fresh"])  # MLB opens March 26
        self.assertEqual(march["data_state"], "fresh")
        self.assertNotIn("mlb_pbp", march["stale_tags"])
        august = self._two_leagues("2027-08-09T09:00:00Z", "2027-07-01T09:00:00Z",
                                   datetime(2027, 8, 10, 12, tzinfo=timezone.utc))
        self.assertEqual([x["data_state"] for x in august["leagues"]], ["fresh", "idle"])
        self.assertEqual(august["data_state"], "fresh")
        missing = self._two_leagues(day, None, datetime(2027, 4, 1, 12, tzinfo=timezone.utc))
        self.assertEqual(missing["leagues"][1]["data_state"], "unknown")

    def test_a_producer_with_one_calendar_has_no_league_rows(self):
        s = es.build_summary(fake_snap(), fake_cfg(), NOW)
        self.assertEqual({p["repo"]: p["leagues"] for p in s["producers"] if p["leagues"]}, {})

    def test_a_league_is_behind_only_its_own_play_by_play(self):
        # February: college baseball has opened 2027 and MLB has not. Judged on one shared
        # season, every mlb_ tag read "behind" until late March.
        cfg = fake_cfg()
        cfg["rules"].append({"prefix": "ncaa_baseball_", "repo": "sportsdataverse/baseballr-data"})
        bb = next(p for p in cfg["producers"] if p["repo"].endswith("baseballr-data"))
        bb["through_tags"] = ["mlb_pbp", "ncaa_baseball_pbp"]
        bb["tag_windows"] = [{"prefix": "ncaa_baseball_", "stale_after_days": 7,
                              "season": {"start": "02-13", "end": "06-30"}}]
        snap = fake_snap()
        for tag, season in (("mlb_pbp", 2026), ("mlb_rosters", 2026), ("mlb_teams", 2025),
                            ("ncaa_baseball_pbp", 2027), ("ncaa_baseball_rosters", 2026)):
            snap["repos"][es.HUB]["releases"][tag] = {
                "assets": 1, "newest_asset_at": "2027-02-20T09:00:00Z", "max_season": season}
        now = datetime(2027, 2, 21, 12, tzinfo=timezone.utc)
        s = es.build_summary(snap, cfg, now)
        row = find(s, "baseballr-data")
        self.assertEqual(sorted(row["season_gap_tags"]), ["mlb_teams", "ncaa_baseball_rosters"])
        self.assertEqual(row["through_season"], 2027)  # the producer's own stays the newest
        self.assertEqual(row["through_by_tag"], {"mlb_pbp": 2026, "ncaa_baseball_pbp": 2027})
        self.assertEqual(es.producer_badges(row)["through"]["message"], f"{bb['label']} 2026, ncaa_baseball 2027")
        # a calendar with no play-level season yet has nothing to be behind
        del snap["repos"][es.HUB]["releases"]["ncaa_baseball_pbp"]
        later = es.build_summary(snap, cfg, now, prev_summary=s)
        self.assertEqual(find(later, "baseballr-data")["season_gap_tags"], ["mlb_teams"])
        # which is not the same as having caught up: a listed gap is held, never cleared
        self.assertIn("season_gap:ncaa_baseball_rosters", later["coverage"]["held_unknown"])
        self.assertNotIn("season_gap:ncaa_baseball_rosters", later["coverage"]["cleared"])

    def test_bad_tag_window_season_and_feb_29_are_refused(self):
        cfg = fake_cfg()
        bb = next(p for p in cfg["producers"] if p["repo"].endswith("baseballr-data"))
        for bad in ({"start": "02-13"}, "02-13", {"start": "02-30", "end": "06-30"}, {"start": "02-29", "end": "06-30"}):
            bb["tag_windows"] = [{"prefix": "mlb_", "stale_after_days": 7, "season": bad}]
            with tempfile.TemporaryDirectory() as d, self.subTest(bad=bad), self.assertRaises(SystemExit):
                p = Path(d) / "producers.json"
                p.write_text(json.dumps(cfg), encoding="utf-8")
                es.load_producers(p)
        leap = {"ncaa_baseball": {"season": {"start": "02-29", "end": "06-30"}, "stale_after_days": 3}}
        with tempfile.TemporaryDirectory() as d, self.assertRaises(SystemExit):
            p = Path(d) / "producers.json"
            p.write_text(json.dumps(self._cfg(leap)), encoding="utf-8")
            es.load_producers(p)

    def test_bad_orch_windows_are_refused(self):
        good = {"season": {"start": "02-13", "end": "06-30"}, "stale_after_days": 7}
        for bad in ([], {"bad name!": good}, {"ncaa_baseball": []},
                    {"ncaa_baseball": {**good, "season": {"start": "02-13"}}},
                    {"ncaa_baseball": {**good, "season": {"start": "02-30", "end": "06-30"}}},
                    {"ncaa_baseball": {**good, "stale_after_days": 0}},
                    {"ncaa_baseball": {**good, "stale_after_days": True}},
                    {"ncaa_baseball": {"season": good["season"]}}):
            with tempfile.TemporaryDirectory() as d, self.subTest(bad=bad), self.assertRaises(SystemExit):
                p = Path(d) / "producers.json"
                p.write_text(json.dumps(self._cfg(bad)), encoding="utf-8")
                es.load_producers(p)


if __name__ == "__main__":
    unittest.main()
