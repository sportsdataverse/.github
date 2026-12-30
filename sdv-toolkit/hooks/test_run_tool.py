"""run_tool's time limit: what it kills. Run: python -m unittest discover -s hooks -p 'test_*.py'"""

import os
import pathlib
import shlex
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import run_tool  # noqa: E402


class Stop(unittest.TestCase):
    def order(self, name, **run):
        """What _stop does on that os, in order."""
        calls = []
        p = mock.Mock(pid=4321, kill=lambda: calls.append("kill"))
        with (
            mock.patch.object(run_tool.os, "name", name),
            mock.patch.dict(os.environ, SystemRoot=r"C:\Windows"),
            mock.patch.object(
                run_tool.subprocess,
                "run",
                side_effect=lambda argv, **kw: calls.append(argv) or run.get("then", mock.Mock())(),
            ),
        ):
            run_tool._stop(p)
        return calls

    def test_windows_kills_the_tree_while_its_root_is_alive(self):
        tree, root = self.order("nt")
        self.assertTrue(os.path.basename(tree[0]) == "taskkill.exe" and "System32" in tree[0])
        self.assertEqual(tree[1:], ["/T", "/F", "/PID", "4321"])
        self.assertEqual(root, "kill")

    def test_elsewhere_only_the_process(self):
        self.assertEqual(self.order("posix"), ["kill"])

    def test_a_taskkill_that_hangs_still_kills_the_process(self):
        def hang():
            raise subprocess.TimeoutExpired("taskkill", 5)

        self.assertEqual(self.order("nt", then=hang)[-1], "kill")


    def test_a_process_already_going_is_no_error(self):
        with mock.patch.object(run_tool.os, "name", "posix"):
            run_tool._stop(mock.Mock(pid=1, kill=mock.Mock(side_effect=PermissionError)))

    def test_git_takes_no_optional_lock(self):
        show = [sys.executable, "-c", "import os; print(os.environ['GIT_OPTIONAL_LOCKS'])"]
        self.assertEqual(run_tool.run(show)[1].strip(), b"0")
        self.assertEqual(run_tool.run(show, env=dict(os.environ))[1].strip(), b"0")


@unittest.skipUnless(os.name == "nt", "a process tree only on Windows")
class Windows(unittest.TestCase):
    def test_the_real_git_behind_the_launcher_is_gone(self):
        """git.exe starts git, which starts sh for an alias: the shell stops writing the file."""
        with tempfile.TemporaryDirectory() as folder:
            beat = pathlib.Path(folder, "beat")
            alias = "!while :; do date +%%s%%N > %s; sleep 0.1; done" % shlex.quote(beat.as_posix())
            argv = run_tool.command("git") + ["-c", "alias.beat=" + alias, "beat"]
            with mock.patch.object(run_tool, "TIMEOUT", 2):
                with self.assertRaises(subprocess.TimeoutExpired):
                    run_tool.run(argv)
            self.assertTrue(beat.exists())
            time.sleep(0.5)
            last = beat.read_bytes()
            time.sleep(1)
            self.assertEqual(beat.read_bytes(), last)


if __name__ == "__main__":
    unittest.main()
