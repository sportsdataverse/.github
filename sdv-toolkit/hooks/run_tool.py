"""Start git or ruff for a hook: never one from the current folder, never without a limit."""

import os
import subprocess

TIMEOUT = 10  # seconds


def command(name):
    """[path] of name on PATH. CreateProcess and shutil.which also look in the current
    folder on Windows, where a repo could hold its own git.exe or ruff.bat."""
    exe = name + ".exe" if os.name == "nt" else name
    for folder in os.environ.get("PATH", "").split(os.pathsep):
        path = os.path.join(folder, exe)
        if os.path.isabs(folder) and os.path.isfile(path) and os.access(path, os.X_OK):
            return [path]
    raise FileNotFoundError(name)


def _stop(p):
    """Kill p and, on Windows, what it started: Git's git.exe is a launcher, and killing it alone
    leaves the real git running (with a repo's index.lock, if it held one)."""
    if os.name == "nt":  # /T walks the tree from p, so before p is gone
        taskkill = os.path.join(
            os.environ.get("SystemRoot", r"C:\Windows"), "System32", "taskkill.exe"
        )
        try:
            subprocess.run(
                [taskkill, "/T", "/F", "/PID", str(p.pid)],
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=5,
            )
        except (OSError, subprocess.SubprocessError):
            pass
    try:
        p.kill()
    except OSError:  # taskkill already ended it, and it is still shutting down
        pass


def run(argv, **kwargs):
    """(exit code, stdout bytes), or TimeoutExpired.

    Not subprocess.run(timeout=): on Windows it kills the child, then waits for the pipe,
    which a grandchild can hold (Git's git.exe is a launcher for the real one).
    Git takes no optional lock here: a `git status` stopped at the limit would leave its
    index.lock behind, and the next `git add` would fail on it.
    """
    kwargs["env"] = {**(kwargs.get("env") or os.environ), "GIT_OPTIONAL_LOCKS": "0"}
    p = subprocess.Popen(
        argv,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        **kwargs,
    )
    try:
        out = p.communicate(timeout=TIMEOUT)[0]
    except subprocess.TimeoutExpired:
        _stop(p)
        raise
    return p.returncode, out
