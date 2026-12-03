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
# Git Bash on Windows (shutil.which can return WSL's System32\bash.exe, which cannot read C:/ paths)
_GIT_BASH = Path(r"C:\Program Files\Git\bin\bash.exe")
BASH = str(_GIT_BASH) if _GIT_BASH.exists() else shutil.which("bash")


@unittest.skipUnless(BASH, "needs bash")
class _Base(unittest.TestCase):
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


@unittest.skipUnless(BASH, "needs bash")
class SeasonRunnerTest(_Base):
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


@unittest.skipUnless(BASH, "needs bash")
class SeasonRunnerGuardsTest(_Base):
    """The lock, --stop, --status, the dirty refusal and the NUL scan's reach."""

    def base(self, *extra):
        return [
            BASH,
            str(RUNNER),
            "--name",
            "t",
            "--state",
            self.state.as_posix(),
            *extra,
        ]

    def start_slow(self):
        flag = self.tmp / "started"
        cmd = f"touch '{flag.as_posix()}'; [ {{Y}} != 3 ] || sleep 25"
        p = subprocess.Popen(
            self.base(
                "--cwd",
                self.repo.as_posix(),
                "--seasons",
                "3 2 1",
                "--",
                cmd + " # {Y}",
            ),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        for _ in range(100):
            if flag.exists():
                return p
            p.poll() is None or self.fail("runner exited early")
            __import__("time").sleep(0.1)
        self.fail("season never started")

    def test_stop_flag_second_instance_and_status(self):
        p = self.start_slow()
        second = subprocess.run(
            self.base(
                "--cwd", self.repo.as_posix(), "--seasons", "3", "--", "echo {Y}"
            ),
            capture_output=True,
            text=True,
            stdin=subprocess.DEVNULL,
        )
        self.assertEqual(second.returncode, 2)
        self.assertIn("already running", second.stderr)
        status = subprocess.run(
            self.base("--status"), capture_output=True, text=True
        ).stdout
        self.assertIn("running", status)
        self.assertIn("pending: 3 2 1", status)
        stop = subprocess.run(
            self.base("--stop"), capture_output=True, text=True
        ).stdout
        self.assertIn("stops after its current season", stop)
        p.wait(timeout=60)
        log = (self.state / "t" / "run.log").read_text(encoding="utf-8")
        self.assertTrue(log.rstrip().endswith("EXIT=4"))
        self.assertTrue((self.state / "t" / "done" / "3").exists())
        self.assertFalse((self.state / "t" / "lock").exists())
        status = subprocess.run(
            self.base("--status"), capture_output=True, text=True
        ).stdout
        self.assertIn("pending: 2 1", status)

    def test_stale_lock_is_taken_over(self):
        lock = self.state / "t" / "lock"
        lock.mkdir(parents=True)
        (lock / "pid").write_text("999999")
        log = self.run_seasons("echo {Y}")
        self.assertTrue(log.rstrip().endswith("EXIT=0"))

    def test_tracked_changes_refuse_the_start(self):
        f = self.repo / "a.txt"
        f.write_text("x")
        subprocess.run(["git", "-C", str(self.repo), "add", "a.txt"], check=True)
        subprocess.run(
            [
                "git",
                "-C",
                str(self.repo),
                "-c",
                "user.name=t",
                "-c",
                "user.email=t@t",
                "commit",
                "-qm",
                "a",
            ],
            check=True,
        )
        f.write_text("y")
        log = self.run_seasons("echo {Y}")
        self.assertIn("REFUSING", log)
        self.assertTrue(log.rstrip().endswith("EXIT=1"))
        log = self.run_seasons("echo {Y}", "--allow-dirty")
        self.assertTrue(log.rstrip().endswith("EXIT=0"))

    def test_nul_in_untracked_subdir_and_tail(self):
        d = self.repo / "nfl" / "espn"
        d.mkdir(parents=True)
        (d / "m.csv").write_bytes(
            b"season,rows\n" + b"\0" * 6000
        )  # head fine, tail zeroed
        log = self.run_seasons("echo {Y}")
        self.assertIn("nfl/espn/m.csv", log)
        self.assertTrue(log.rstrip().endswith("EXIT=3"))


if __name__ == "__main__":
    unittest.main()
