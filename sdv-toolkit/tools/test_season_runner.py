"""Checks for skills/sdv-reprocess/scripts/season_runner.sh: resume, crash retry, NUL guard, stop."""

import shutil
import subprocess
import tempfile
import time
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

    @staticmethod
    def _reap(p):
        """Stop a runner a test left behind, so it cannot outlive the test's temp folder."""
        if p.poll() is None:
            p.kill()
        p.wait(timeout=60)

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
        self.addCleanup(self._reap, p)
        for _ in range(600):  # up to 60 s: a loaded box (a rebuild alongside) starts seasons slowly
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


@unittest.skipUnless(BASH, "needs bash")
class SeasonRunnerFlagsTest(_Base):
    """Flags and paths a single-line mutation of the runner must not break silently."""

    def log(self):
        return (self.state / "t" / "run.log").read_text(encoding="utf-8")

    def test_segfault_exit_is_retried(self):
        # exec: the crashing process is the season itself, so nothing prints "Segmentation fault"
        m = f"{self.tmp.as_posix()}/segv_{{Y}}"
        log = self.run_seasons(
            f"[ -e '{m}' ] && exit 0; touch '{m}'; exec sh -c 'kill -SEGV $$'"
        )
        seasons = (self.state / "t" / "seasons").glob("*_a1.log")
        self.assertFalse(any("Segmentation" in f.read_text() for f in seasons))
        self.assertEqual(log.count("retry 1 of 1"), 3)
        self.assertTrue(log.rstrip().endswith("EXIT=0"))

    def test_retries_count_is_honoured(self):
        c = f"{self.tmp.as_posix()}/n_{{Y}}"
        cmd = (
            f"echo x >> '{c}'; [ $(wc -l < '{c}') -ge 3 ] || {{ echo rc=139; exit 1; }}"
        )
        log = self.run_seasons(cmd, "--retries", "2")
        self.assertIn("retry 2 of 2", log)
        self.assertTrue(log.rstrip().endswith("EXIT=0"))

    def test_keep_going_on_a_clean_tree(self):
        out = f"{self.tmp.as_posix()}/out"
        log = self.run_seasons(f"echo {{Y}} >> '{out}'; [ {{Y}} != 2 ]", "--keep-going")
        self.assertEqual(self.out(), ["3", "2", "1"])
        self.assertTrue((self.state / "t" / "failed" / "2").exists())
        self.assertTrue(log.rstrip().endswith("EXIT=1"))

    def test_keep_going_stops_on_a_dirty_tree(self):
        f = self.repo / "s.csv"
        f.write_text("a\n")
        subprocess.run(["git", "-C", str(self.repo), "add", "s.csv"], check=True)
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
        out = f"{self.tmp.as_posix()}/out"
        log = self.run_seasons(
            f"echo {{Y}} >> '{out}'; echo partial >> s.csv; exit 1", "--keep-going"
        )
        self.assertEqual(self.out(), ["3"])
        self.assertTrue(log.rstrip().endswith("EXIT=1"))

    def test_fresh_and_resume_via_launch_sh(self):
        ok = (self.tmp / "ok").as_posix()
        out = f"{self.tmp.as_posix()}/out"
        cmd = (
            f"echo \"{{Y}} $HOME-free 'q'\" >> '{out}'; [ {{Y}} != 2 ] || [ -e '{ok}' ]"
        )
        log = self.run_seasons(cmd)
        self.assertTrue(log.rstrip().endswith("EXIT=1"))
        Path(ok).touch()
        subprocess.run(
            [BASH, (self.state / "t" / "launch.sh").as_posix()],
            stdin=subprocess.DEVNULL,
            check=False,
        )
        self.assertTrue(self.log().rstrip().endswith("EXIT=0"))
        lines = (self.tmp / "out").read_text().splitlines()
        self.assertEqual([ln.split()[0] for ln in lines], ["3", "2", "2", "1"])
        self.assertTrue(
            all(ln.endswith("-free 'q'") for ln in lines)
        )  # quoting survived launch.sh
        self.assertFalse((self.state / "t" / "failed" / "2").exists())
        self.run_seasons(cmd, "--fresh")
        lines = (self.tmp / "out").read_text().splitlines()
        self.assertEqual(len(lines), 7)  # --fresh reran all three

    def test_from_to_order_and_stale_stop(self):
        (self.state / "t").mkdir(parents=True)
        (
            self.state / "t" / "STOP"
        ).touch()  # left over from an earlier run: must not stop this one
        out = f"{self.tmp.as_posix()}/out"
        subprocess.run(
            [
                BASH,
                str(RUNNER),
                "--name",
                "t",
                "--state",
                self.state.as_posix(),
                "--cwd",
                self.repo.as_posix(),
                "--from",
                "1",
                "--to",
                "3",
                "--",
                f"echo {{Y}} >> '{out}'",
            ],
            stdin=subprocess.DEVNULL,
            check=False,
        )
        self.assertEqual(self.out(), ["1", "2", "3"])

    @staticmethod
    def _alive(pid):
        return (
            subprocess.run([BASH, "-c", f"kill -0 {pid}"], check=False).returncode == 0
        )

    def _kill_later(self, pid):
        self.addCleanup(subprocess.run, [BASH, "-c", f"kill -9 {pid}"], check=False)

    def _start_one_season(self, cmd):
        """Run season 3 of CMD in the background; return the runner process once CMD has written 'started'."""
        started = self.tmp / "started"
        p = subprocess.Popen(
            [
                BASH,
                str(RUNNER),
                "--name",
                "t",
                "--state",
                self.state.as_posix(),
                "--cwd",
                self.repo.as_posix(),
                "--seasons",
                "3",
                "--",
                f"touch '{started.as_posix()}'; {cmd} # {{Y}}",
            ],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        self.addCleanup(self._reap, p)
        for _ in range(600):  # up to 60 s: a loaded box (a rebuild alongside) starts seasons slowly
            child = self.state / "t" / "child"
            if started.exists() and child.exists() and child.read_text().strip():
                return p
            time.sleep(0.1)
        self.fail("season never started")

    def test_hard_stop_kills_the_season_and_does_not_mark_it_done(self):
        after = (self.tmp / "after").as_posix()
        spid = self.tmp / "sleeppid"
        p = self._start_one_season(
            f"sleep 20 & echo $! > '{spid.as_posix()}'; wait; touch '{after}'"
        )
        for _ in range(600):  # up to 60 s: a loaded box (a rebuild alongside) starts seasons slowly
            if spid.exists() and spid.read_text().strip():
                break
            time.sleep(0.1)
        child = (self.state / "t" / "child").read_text().split()[0]
        sleeper = spid.read_text().strip()
        self._kill_later(child)
        self._kill_later(sleeper)
        pid = (self.state / "t" / "lock" / "pid").read_text().strip()
        subprocess.run([BASH, "-c", f"kill {pid}"], check=False)
        p.wait(timeout=60)
        for _ in range(600):  # up to 60 s: a loaded box (a rebuild alongside) starts seasons slowly  # the season's whole tree is gone, not just the runner
            if not self._alive(child) and not self._alive(sleeper):
                break
            time.sleep(0.2)
        self.assertFalse(self._alive(child))
        self.assertFalse(self._alive(sleeper))
        self.assertTrue(self.log().rstrip().endswith("EXIT=130"), self.log()[-600:])
        self.assertFalse((self.state / "t" / "done" / "3").exists())
        self.assertFalse(Path(after).exists())

    def test_season_that_exec_d_blocks_takeover_after_runner_is_killed(self):
        # the season pid now runs timeout, which also leaves the runner's process group
        p = self._start_one_season("exec timeout 30 sleep 30")
        child = (self.state / "t" / "child").read_text().split()[0]
        self._kill_later(child)
        pid = (self.state / "t" / "lock" / "pid").read_text().strip()
        subprocess.run([BASH, "-c", f"kill -9 {pid}"], check=False)  # no trap runs
        p.wait(timeout=60)
        self.assertTrue(self._alive(child))
        r = subprocess.run(
            [
                BASH,
                str(RUNNER),
                "--name",
                "t",
                "--state",
                self.state.as_posix(),
                "--cwd",
                self.repo.as_posix(),
                "--seasons",
                "3",
                "--",
                "true # {Y}",
            ],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("still runs", r.stderr + r.stdout)
        self.assertFalse((self.state / "t" / "done" / "3").exists())

    def test_hard_stop_kills_a_season_that_ignores_term(self):
        spid = self.tmp / "sleeppid"
        p = self._start_one_season(
            f"trap '' TERM; sleep 40 & echo $! > '{spid.as_posix()}'; wait"
        )  # the ignored TERM is inherited by sleep too: only KILL ends them
        for _ in range(600):  # up to 60 s: a loaded box (a rebuild alongside) starts seasons slowly
            if spid.exists() and spid.read_text().strip():
                break
            time.sleep(0.1)
        child = (self.state / "t" / "child").read_text().split()[0]
        sleeper = spid.read_text().strip()
        self._kill_later(child)
        self._kill_later(sleeper)
        pid = (self.state / "t" / "lock" / "pid").read_text().strip()
        subprocess.run([BASH, "-c", f"kill {pid}"], check=False)
        p.wait(timeout=60)
        self.assertFalse(self._alive(child))
        self.assertFalse(self._alive(sleeper))
        self.assertTrue(self.log().rstrip().endswith("EXIT=130"), self.log()[-600:])
        self.assertFalse((self.state / "t" / "lock").exists())


    @unittest.skipUnless(shutil.which("setsid"), "needs setsid (Linux)")
    def test_hard_stop_kills_a_process_that_left_the_tree(self):
        spid = self.tmp / "sleeppid"
        # a double fork reparents the sleeper away from the season, so only its run id still finds it
        p = self._start_one_season(f"( setsid sleep 40 & echo $! > '{spid.as_posix()}' ); sleep 40")
        for _ in range(600):  # up to 60 s: a loaded box (a rebuild alongside) starts seasons slowly
            if spid.exists() and spid.read_text().strip():
                break
            time.sleep(0.1)
        sleeper = spid.read_text().strip()
        self._kill_later(sleeper)
        pid = (self.state / "t" / "lock" / "pid").read_text().strip()
        subprocess.run([BASH, "-c", f"kill {pid}"], check=False)
        p.wait(timeout=60)
        self.assertFalse(self._alive(sleeper))
        self.assertTrue(self.log().rstrip().endswith("EXIT=130"), self.log()[-600:])


    def test_a_failed_attempts_background_writer_is_stopped_before_the_retry(self):
        t = self.tmp.as_posix()
        log = self.run_seasons(
            f"if [ -e '{t}/m_{{Y}}' ]; then w=$(cat '{t}/w_{{Y}}'); kill -0 $w 2>/dev/null && ! grep -q ') Z' /proc/$w/stat && touch '{t}/overlap_{{Y}}'; exit 0; "
            f"else touch '{t}/m_{{Y}}'; ( sleep 30 & echo $! > '{t}/w_{{Y}}' ); exit 139; fi"
        )
        self.assertTrue(log.rstrip().endswith("EXIT=0"), log[-600:])
        self.assertIn("left processes running", log)
        self.assertEqual(sorted(x.name for x in self.tmp.glob("overlap_*")), [])


if __name__ == "__main__":
    unittest.main()
