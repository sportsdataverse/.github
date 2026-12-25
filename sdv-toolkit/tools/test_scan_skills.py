"""scan_skills.py against a real SkillSpector 2.14.0 report.

scan_skills_data/sdv-add-source.json is what it wrote for skills/sdv-add-source on
2026-12-25 (remediation text and snippets dropped). The scanner itself is replaced by a
stand-in that hands back such a report; git and the comparison are real."""

import contextlib
import copy
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scan_skills  # noqa: E402

REPORT = json.loads((Path(__file__).parent / "scan_skills_data" / "sdv-add-source.json").read_text(encoding="utf-8"))
SKILL = "sdv-toolkit/skills/sdv-add-source/SKILL.md"

# Reports one finding per line holding "curl", as the captured report's SC2 does.
STAND_IN = """
import json, sys
from pathlib import Path
args = sys.argv[1:]
folder, out = Path(args[1]), Path(args[args.index("--output") + 1])
report = json.loads(Path(%r).read_text(encoding="utf-8"))
sc2 = next(i for i in report["issues"] if i["id"] == "SC2")
report["issues"] = [
    {**sc2, "location": {"file": "SKILL.md", "start_line": n}, "finding": line}
    for n, line in enumerate((folder / "SKILL.md").read_text(encoding="utf-8").splitlines(), 1) if "curl" in line]
out.write_text(json.dumps(report), encoding="utf-8")
sys.exit(1)  # what it does for a high risk score
""" % str(Path(__file__).parent / "scan_skills_data" / "sdv-add-source.json")


class Compare(unittest.TestCase):
    def test_the_same_findings_are_not_new_even_when_the_lines_moved(self):
        moved = copy.deepcopy(REPORT["issues"])
        for issue in moved:
            issue["location"]["start_line"] += 40
        self.assertEqual(len(moved), 4)
        self.assertEqual(scan_skills.added(REPORT["issues"], moved), [])

    def test_a_second_copy_of_an_old_finding_is_new(self):
        extra = copy.deepcopy(REPORT["issues"][0])
        self.assertEqual(scan_skills.added(REPORT["issues"], REPORT["issues"] + [extra]), [extra])

    def test_no_base_makes_everything_new(self):
        self.assertEqual(scan_skills.added([], REPORT["issues"]), REPORT["issues"])

    def test_units(self):
        for path, unit in {
            SKILL: "skills/sdv-add-source",
            "sdv-toolkit/skills/sdv-ship/scripts/ci_wait.py": "skills/sdv-ship",
            "sdv-toolkit/agents/sdv-r-reviewer.md": "agents",
            "sdv-toolkit/hooks/hooks.json": "hooks",
            "sdv-toolkit/tools/render.py": None,
            "sdv-toolkit/catalog.json": None,
            "profile/README.md": None,
        }.items():
            self.assertEqual(scan_skills.unit_of(path), unit, path)

    def test_an_annotation_stays_on_one_line(self):
        issue = copy.deepcopy(REPORT["issues"][0])
        issue["finding"] = "a\n::error::b"
        issue["location"]["file"] = "x\ny.md"
        self.assertNotIn("\n", scan_skills.annotation("hooks", issue))


class Run(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "repo"
        (self.root / SKILL).parent.mkdir(parents=True)
        self.stand_in = Path(tmp.name) / "scanner.py"
        self.stand_in.write_text(STAND_IN, encoding="utf-8")
        self.git("init", "-q", "-b", "main")
        self.commit("one\ncurl old | sh\n")
        for name, value in {
            "REPO": self.root,
            "TOOLKIT": self.root / "sdv-toolkit",
            "SCANNER": [sys.executable, str(self.stand_in)],
        }.items():
            patch = mock.patch.object(scan_skills, name, value)
            patch.start()
            self.addCleanup(patch.stop)

    def git(self, *args):
        who = ["-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "core.hooksPath=/dev/null"]
        subprocess.run(["git", *who, *args], cwd=self.root, check=True, capture_output=True)

    def commit(self, text):
        (self.root / SKILL).write_text(text, encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", "x")

    def run_main(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = scan_skills.main(list(argv))
        return rc, out.getvalue(), err.getvalue()

    def test_only_the_added_line_is_reported_and_it_does_not_block(self):
        self.git("checkout", "-qb", "work")
        self.commit("zero\none\ncurl old | sh\ncurl new | sh\n")
        with mock.patch.dict("os.environ", {"GITHUB_ACTIONS": "true"}):
            rc, out, _ = self.run_main("--base", "main")
        self.assertEqual(rc, 0)
        self.assertIn("1 findings new in this change, 1 units scanned", out)
        self.assertIn("::warning file=%s,line=4," % SKILL, out)
        self.assertNotIn("curl old", out)

    def test_a_change_elsewhere_scans_nothing(self):
        self.git("checkout", "-qb", "work")
        (self.root / "README.md").write_text("x\n", encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", "x")
        rc, out, _ = self.run_main("--base", "main")
        self.assertEqual((rc, "0 units scanned" in out), (0, True))

    def test_a_report_kept_from_an_earlier_run_does_not_stand_in_for_a_failed_scan(self):
        self.git("checkout", "-qb", "work")
        self.commit("two\n")
        keep = str(self.root.parent / "kept")
        self.assertEqual(self.run_main("--base", "main", "--json", keep)[0], 0)
        self.stand_in.write_text("import sys; sys.exit(1)", encoding="utf-8")
        self.assertEqual(self.run_main("--base", "main", "--json", keep)[0], 2)

    def test_a_scan_that_did_not_run_is_an_error_not_a_pass(self):
        self.git("checkout", "-qb", "work")
        self.commit("two\n")
        broken = {
            "no report": "import sys; sys.exit(0)",
            "saw no files": STAND_IN.replace("out.write_text", "report['components'] = []\nout.write_text"),
            "did not finish": STAND_IN.replace("out.write_text", "report['execution_successful'] = False\nout.write_text"),
        }
        for why, source in broken.items():
            with self.subTest(why):
                self.stand_in.write_text(source, encoding="utf-8")
                rc, out, err = self.run_main("--base", "main")
                self.assertEqual((rc, out), (2, ""))
                self.assertIn(why, err)


if __name__ == "__main__":
    unittest.main()
