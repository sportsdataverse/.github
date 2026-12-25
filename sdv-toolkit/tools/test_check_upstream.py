"""check_upstream.py: the pins match the catalog, and a rename upstream is not "no change"."""

import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_upstream  # noqa: E402

TOOLKIT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((TOOLKIT / "catalog.json").read_text(encoding="utf-8"))
PINS = json.loads((TOOLKIT / "upstream-skills.json").read_text(encoding="utf-8"))


class Pins(unittest.TestCase):
    def test_every_route_is_pinned_and_every_pin_is_a_route(self):
        self.assertEqual(check_upstream.pin_problems(CATALOG, PINS), [])

    def test_every_route_is_named_in_its_agent(self):
        for entry in CATALOG["entries"]:
            routes = [p for p in entry.get("pulls", []) if ":" in p]
            if routes:
                body = (TOOLKIT / "agents" / (entry["name"] + ".md")).read_text(encoding="utf-8")
                self.assertEqual([r for r in routes if "`%s`" % r not in body], [])

    def test_drift_either_way_and_a_short_sha_are_problems(self):
        pins = json.loads(json.dumps(PINS))
        skills = pins["marketplaces"]["r-lib"]["skills"]
        skills["testing-r-packages"] = skills.pop("r-testthat")
        pins["marketplaces"]["r-lib"]["commit"] = "2cacc66"
        problems = check_upstream.pin_problems(CATALOG, pins)
        self.assertEqual(len(problems), 3, problems)


class Compare(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.up = self.tmp / "up"
        self.up.mkdir()
        self.git("init", "-q", "-b", "main")
        for skill in ("kept", "edited", "old-name"):
            (self.up / "s" / skill).mkdir(parents=True)
            (self.up / "s" / skill / "SKILL.md").write_text(skill, encoding="utf-8")
        self.pin = self.commit("start")
        self.git("mv", "s/old-name", "s/new-name")
        self.commit("rename for @everyone `x`")
        (self.up / "s" / "edited" / "SKILL.md").write_text("new", encoding="utf-8")
        self.commit("edit")

    def git(self, *args):
        who = ["-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "core.hooksPath=/dev/null"]
        done = subprocess.run(["git", *who, *args], cwd=self.up, check=True, capture_output=True, text=True)
        return done.stdout.strip()

    def commit(self, subject):
        self.git("add", "-A")
        self.git("commit", "-qm", subject)
        return self.git("rev-parse", "HEAD")

    def report(self, commit, **skills):
        names = {k.replace("_", "-"): "s/" + v for k, v in skills.items()}
        market = {"repo": self.up.as_uri(), "commit": commit, "checked": "2026-12-25", "skills": names}
        entries = [{"name": "a", "pulls": ["m:" + n for n in names]}]
        (self.tmp / "upstream-skills.json").write_text(json.dumps({"marketplaces": {"m": market}}), encoding="utf-8")
        (self.tmp / "catalog.json").write_text(json.dumps({"entries": entries}), encoding="utf-8")
        out, err = io.StringIO(), io.StringIO()
        dest = self.tmp / "report.md"
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = check_upstream.main(["--toolkit", str(self.tmp), "--report", str(dest)])
        return rc, out.getvalue().strip(), dest.read_text(encoding="utf-8") if dest.exists() else err.getvalue()

    def test_an_edit_and_a_rename_are_reported_and_an_untouched_skill_is_not(self):
        rc, last, body = self.report(self.pin, kept="kept", edited="edited", old_name="old-name")
        self.assertEqual((rc, last), (0, "changed=2"))
        self.assertIn("- `m:edited` changed", body)
        self.assertIn("- `m:old-name` **moved, renamed or removed", body)
        self.assertNotIn("m:kept", body)
        self.assertIn("`rename for @everyone 'x'`", body)  # inside code marks, so nobody is notified

    def test_current_pins_change_nothing(self):
        rc, last, body = self.report(self.git("rev-parse", "HEAD"), kept="kept", edited="edited")
        self.assertEqual((rc, last), (0, "changed=0"))
        self.assertIn("No change in the 2 skills", body)

    def test_what_cannot_be_compared_is_an_error_not_no_change(self):
        for commit, skills in ((self.pin, {"typo": "typo"}), ("0" * 40, {"kept": "kept"})):
            rc, last, err = self.report(commit, **skills)
            self.assertEqual((rc, last), (2, ""), err)


if __name__ == "__main__":
    unittest.main()
