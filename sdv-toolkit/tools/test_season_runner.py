"""Checks for skills/sdv-reprocess/scripts/season_runner.sh: resume, crash retry, NUL guard, stop."""

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

RUNNER = (
    Path(__file__).resolve().parents[1]
    / "skills"
    / "sdv-reprocess"
    / "scripts"
    / "season_runner.sh"
)
BASH = shutil.which("bash")


@unittest.skipUnless(BASH, "needs bash")
class SeasonRunnerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        subprocess.run(["git", "init", "-q", str(self.repo)], check=True)
        self.state = self.tmp / "state"

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_seasons(self, cmd, *extra):
        args = [
            BASH,
            str(RUNNER),
            "--name",
            "t",
            "--state",
            self.state.as_posix(),
            "--cwd",
            self.repo.as_posix(),
            "--seasons",
            "3 2 1",
            *extra,
            "--",
            cmd,
        ]
        subprocess.run(args, check=False, stdin=subprocess.DEVNULL)
        return (self.state / "t" / "run.log").read_text(encoding="utf-8")

    def out(self):
        return (self.tmp / "out").read_text().split()

    def test_resume_skips_done_seasons(self):
        log = self.run_seasons(
            f"echo {{Y}} >> '{self.tmp.as_posix()}/out'; [ {{Y}} != 2 ]"
        )
        self.assertTrue(log.rstrip().endswith("EXIT=1"))
        self.assertEqual(self.out(), ["3", "2"])  # stopped at the first failure
        log = self.run_seasons(f"echo {{Y}} >> '{self.tmp.as_posix()}/out'")
        self.assertTrue(log.rstrip().endswith("EXIT=0"))
        self.assertEqual(
            self.out(), ["3", "2", "2", "1"]
        )  # 3 was done, so it was skipped

    def test_host_crash_is_retried_once(self):
        m = f"{self.tmp.as_posix()}/crashed_{{Y}}"
        log = self.run_seasons(
            f"[ -e '{m}' ] || {{ touch '{m}'; echo 'rc=139'; exit 1; }}"
        )
        self.assertTrue(log.rstrip().endswith("EXIT=0"))
        self.assertEqual(log.count("retry 1 of 1"), 3)

    def test_data_failure_is_not_retried(self):
        log = self.run_seasons("echo {Y} bad data; exit 1")
        self.assertNotIn("retry", log)
        self.assertTrue(log.rstrip().endswith("EXIT=1"))

    def test_nul_filled_file_stops_the_run(self):
        (self.repo / "manifest.csv").write_bytes(b"\0" * 5000)
        log = self.run_seasons("echo {Y}")
        self.assertIn("manifest.csv", log)
        self.assertTrue(log.rstrip().endswith("EXIT=3"))

    def test_command_without_seasons_runs_once(self):
        args = [
            BASH,
            str(RUNNER),
            "--name",
            "t",
            "--state",
            self.state.as_posix(),
            "--cwd",
            self.repo.as_posix(),
            "--",
            f"echo once >> '{self.tmp.as_posix()}/out'",
        ]
        subprocess.run(args, check=False, stdin=subprocess.DEVNULL)
        log = (self.state / "t" / "run.log").read_text(encoding="utf-8")
        self.assertEqual(self.out(), ["once"])
        self.assertTrue((self.state / "t" / "done" / "all").exists())
        self.assertTrue(log.rstrip().endswith("EXIT=0"))

    def test_stop_request_ends_between_seasons(self):
        stop = (self.state / "t" / "STOP").as_posix()
        log = self.run_seasons(
            f"echo {{Y}} >> '{self.tmp.as_posix()}/out'; touch '{stop}'"
        )
        self.assertEqual(self.out(), ["3"])
        self.assertTrue(log.rstrip().endswith("EXIT=4"))


if __name__ == "__main__":
    unittest.main()
