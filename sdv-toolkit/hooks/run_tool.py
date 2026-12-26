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


def run(argv, **kwargs):
    """(exit code, stdout bytes), or TimeoutExpired.

    Not subprocess.run(timeout=): on Windows it kills the child, then waits for the pipe,
    which a grandchild can hold (Git's git.exe is a launcher for the real one).
    """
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
        p.kill()
        raise
    return p.returncode, out
