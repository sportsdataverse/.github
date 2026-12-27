"""Tests for guards.py. Run: python -m unittest discover -s hooks -p 'test_*.py'

The checks that came from inline shell are compared with the shell itself: the command in
testdata/hooks-0.34.1.json (the last release that had it) and the entry in hooks.json get
the same stdin in the same directory, and stdout, stderr and exit code must be equal bytes.
Both run through bash, so `python` is found on PATH as it is for Claude Code.
"""

import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

HOOKS = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HOOKS))

import block_idle_tail  # noqa: E402
import guards  # noqa: E402

OLD = json.loads((HOOKS / "testdata/hooks-0.34.1.json").read_text("utf-8"))["hooks"]
NEW = json.loads((HOOKS / "hooks.json").read_text("utf-8"))["hooks"]
EDIT = "Edit|MultiEdit|Write"
# In pieces: this repo's sessions run the hooks under test on what they write.
TRAILER = "Co-Authored" + "-By: Claude <x@example.com>"
IDLE = "<(" + "tail -f /dev/null)"
WAIT = "read -t 5 < " + IDLE


def find_bash():
    if os.name == "nt":  # the first bash on PATH can be WSL's
        core = subprocess.run(["git", "--exec-path"], capture_output=True, text=True)
        return str(pathlib.Path(core.stdout.strip()).parents[2] / "bin/bash.exe")
    return shutil.which("bash")


BASH = find_bash()
ENV = {
    **os.environ,
    "CLAUDE_PLUGIN_ROOT": HOOKS.parent.as_posix(),
    "PATH": os.path.dirname(sys.executable) + os.pathsep + os.environ["PATH"],
    "PYTHONIOENCODING": "utf-8",
}
ENV.pop("NODEFAULTCURRENTDIRECTORYINEXEPATH", None)  # it would hide a ruff.bat


def entries(hooks, event, matcher):
    return [h for g in hooks[event] if g.get("matcher") == matcher for h in g["hooks"]]


def run(argv, payload, cwd, **env):
    raw = payload
    if not isinstance(raw, bytes):
        raw = json.dumps(
            payload, ensure_ascii=False
        ).encode()  # as Claude Code sends it
    r = subprocess.run(
        argv, input=raw, capture_output=True, cwd=str(cwd), env={**ENV, **env}
    )
    return r.returncode, r.stdout, r.stderr


def old(event, matcher, markers, payload, cwd, **env):
    """The old hooks whose text holds a marker (None: all), added up in their order.

    When some block, only theirs: Claude Code shows Claude no stderr of a hook that exits 0.
    """
    got = []
    for h in entries(OLD, event, matcher):
        if markers is None or any(m in h["command"] for m in markers):
            c, o, e = run([BASH, "-c", h["command"]], payload, cwd, **env)
            # GNU tr's complaint about the old `tr '\\'` is not a message of ours.
            e = re.sub(rb"tr: warning: .*\n", b"", e)
            got.append((c, o, e))
    code = max(c for c, _, _ in got)
    got = [g for g in got if g[0] == code]
    return code, b"".join(g[1] for g in got), b"".join(g[2] for g in got)


def new(event, matcher, payload, cwd, **env):
    (h,) = entries(NEW, event, matcher)
    return run([BASH, "-c", h["command"]], payload, cwd, **env)


def git(repo, *args):
    subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
        cwd=str(repo),
        check=True,
        capture_output=True,
    )


def write(repo, *names, text="x\n"):
    for name in names:
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


class Parity(unittest.TestCase):
    event, matcher, key = "PreToolUse", "Bash", "command"

    def setUp(self):
        tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(tmp.cleanup)
        self.dir = pathlib.Path(tmp.name).resolve()

    def repo(self, branch="feat", remote="https://example.com/other.git"):
        git(self.dir, "init", "-q", "-b", branch)
        git(self.dir, "remote", "add", "origin", remote)
        git(self.dir, "commit", "-q", "--allow-empty", "--no-verify", "-m", "init")
        return self.dir

    def same(self, value, markers, fires, code=0, **env):
        payload = {"cwd": str(self.dir), "tool_input": {self.key: value}}
        want = old(self.event, self.matcher, markers, payload, self.dir, **env)
        got = new(self.event, self.matcher, payload, self.dir, **env)
        self.assertEqual(got, want, value)
        self.assertEqual(got[0], code, value)
        self.assertEqual(bool(got[2]), fires, (value, got[2]))
        return got[2]


class BashText(Parity):
    def test_ai_trailer(self):
        mark = ["AI co-author"]
        self.same("git log -m 'x\n\n%s'" % TRAILER, mark, True, 2)
        self.same("echo 'Generated " + "with [Claude Code]'", mark, True, 2)
        self.same("echo 'Co-Authored-By:\nClaude'", mark, False)  # grep reads by line
        self.same("echo 'Co-Authored-By: Pat <pat@example.com>'", mark, False)

    def test_input_is_utf8_whatever_the_locale(self):
        # Changed on purpose: a byte cp1252 lacks (from a curly quote) disabled the old one.
        mark, env = ["AI co-author"], {"PYTHONIOENCODING": "cp1252", "PYTHONUTF8": "0"}
        self.same("echo 'caf\u00e9 %s'" % TRAILER, mark, True, 2, **env)
        payload = {"tool_input": {"command": "echo '\u201d %s'" % TRAILER}}
        self.assertEqual(old("PreToolUse", "Bash", mark, payload, HOOKS, **env)[0], 0)
        self.assertEqual(new("PreToolUse", "Bash", payload, HOOKS, **env)[0], 2)
        raw = json.dumps(payload).encode().replace(b"echo", b"\xff")  # not UTF-8 at all
        self.assertEqual(new("PreToolUse", "Bash", raw, HOOKS, **env)[0], 2)

    def test_unbounded_crawl(self):
        mark = ["attempt bound"]
        self.same("python crawl.py", mark, True)
        self.same("FOR x IN a teams; do", mark, True)
        self.same("python crawl.py --max 5", mark, False)
        self.same("for x in a b; do echo $x; done", mark, False)

    def test_shared_stash(self):
        repo = self.repo()
        mark = ["block_shared_stash"]
        self.same("git stash", mark, False)
        git(repo, "worktree", "add", "-q", str(repo / "wt"), "-b", "wt")
        self.same("git stash", mark, True, 2)
        self.same("git stash list", mark, False)
        both = {"tool_input": {"command": "git stash; echo '%s'" % TRAILER}}
        err = new("PreToolUse", "Bash", both, repo)[2]
        self.assertEqual(err.count(b"BLOCKED:"), 2)
        alone = [sys.executable, str(HOOKS / "block_shared_stash.py")]
        for code, _, err in (
            run(alone, both, repo, PYTHONSAFEPATH="1"),
            new("PreToolUse", "Bash", both, repo, PYTHONSAFEPATH="1"),
        ):
            self.assertEqual(code, 2)
            self.assertIn(b"worktrees", err)


class BashGit(Parity):
    def test_lock_without_pyproject(self):
        mark = ["uv.lock is staged"]
        repo = self.repo()
        write(repo, "uv.lock", "pyproject.toml")
        git(repo, "add", "uv.lock")
        self.same("git commit -m x", mark, True)
        self.same("git status", mark, False)
        git(repo, "add", "pyproject.toml")
        self.same("git commit -m x", mark, False)

    def test_pyproject_without_recipe(self):
        mark = ["recipe/meta.yaml is not"]
        repo = self.repo()
        write(repo, "pyproject.toml")
        git(repo, "add", "pyproject.toml")
        self.same("git commit -m x", mark, False)
        write(repo, "recipe/meta.yaml")
        self.same("git commit -m x", mark, True)
        git(repo, "add", "recipe/meta.yaml")
        self.same("git commit -m x", mark, False)

    def test_push_without_codegen(self):
        mark = ["push range"]
        repo = self.repo()
        git(repo, "update-ref", "refs/remotes/origin/main", "HEAD")
        write(repo, "sportsdataverse/a.py")
        git(repo, "add", ".")
        git(repo, "commit", "-q", "--no-verify", "-m", "a")
        self.same("git push", mark, False)  # not a codegen repo
        write(repo, "tools/codegen/generate.py")
        self.same("git push", mark, True)  # no upstream: origin/main...HEAD
        git(repo, "branch", "up")
        git(repo, "branch", "-q", "--set-upstream-to=up")
        self.same("git push", mark, False)  # upstream: nothing to push
        write(repo, "docs/docs/a.md", "sportsdataverse/b.yaml")
        git(repo, "add", "sportsdataverse")
        git(repo, "commit", "-q", "--no-verify", "-m", "b")
        self.same("git push", mark, True)
        git(repo, "add", "docs")
        git(repo, "commit", "-q", "--no-verify", "-m", "c")
        self.same("git push", mark, False)

    def test_fixture_without_readme(self):
        mark = ["fixture(s) added"]
        repo = self.repo()
        write(repo, "tests/fixtures/v1.0/a.json", "tests/fixtures/v1.0/b c.csv")
        git(repo, "add", ".")
        self.assertIn(b"v1.0 with", self.same("git commit -m x", mark, True))
        write(repo, "tests/fixtures/v1.0/README.md", "tests/fixtures/README.md")
        # A name with a space is still two words: `c.csv` asks for ./README.md.
        self.assertIn(b"under . with", self.same("git commit -m x", mark, True))
        write(repo, "README.md")
        self.same("git commit -m x", mark, False)
        git(repo, "add", ".")
        (repo / "tests/fixtures/v1.0/README.md").unlink()
        self.same("git commit -m x", mark, False)  # staged is enough

    def test_commit_on_main(self):
        mark = ["directly on main"]
        repo = self.repo("main", "https://github.com/SportsDataverse/x.git")
        self.same("git commit -m x", mark, True)
        git(repo, "switch", "-q", "-c", "feat")
        self.same("git commit -m x", mark, False)
        git(repo, "switch", "-q", "main")
        git(repo, "remote", "set-url", "origin", "https://example.com/other.git")
        self.same("git commit -m x", mark, False)

    def test_all_messages_and_a_block(self):
        repo = self.repo("main", "https://github.com/sportsdataverse/x.git")
        write(repo, "uv.lock", "tests/fixtures/a/x.json")
        git(repo, "add", ".")
        err = self.same("python crawl.py && git commit -m x", None, True)
        self.assertEqual(err.count(b"NOTE:"), 4)
        err = self.same("git commit -m '%s'" % TRAILER, None, True, 2)
        self.assertEqual((err.count(b"NOTE:"), err.count(b"BLOCKED:")), (0, 1))

    def test_ordinary_command_matches_the_whole_old_set(self):
        self.repo()
        self.same("ls -la", None, False)


class BashAfter(Parity):
    event = "PostToolUse"

    def test_verify_commit(self):
        repo = self.repo()
        write(repo, "a", "b", "untracked")
        git(repo, "add", "a", "b")
        err = self.same("git commit -m x", None, True)
        self.assertIn(b"init]; tracked files still modified/staged: 2.", err)
        self.same("git status", None, False)

    def test_outside_a_repository(self):
        env = {"GIT_CEILING_DIRECTORIES": str(self.dir.parent)}
        self.assertIn(b"HEAD = []", self.same("git commit -m x", None, True, **env))


class EditBefore(Parity):
    matcher, key = EDIT, "file_path"

    def test_codegen_output(self):
        mark = ["codegen output"]
        for path in (
            "a_espn_ext.py",
            "C:\\r\\a_espn_ext.py",
            "/r/tools/codegen/_generated/a/b.py",
            "/r/docs/docs/nfl/reference/x.md",
        ):
            self.same(path, mark, True, 2)
        # Known hole, kept: folder patterns want forward slashes.
        self.same("C:\\r\\tools\\codegen\\_generated\\b.py", mark, False)
        self.same("/r/a_espn.py", mark, False)

    def test_flat_sdd_task(self):
        mark = ["flat SDD"]
        self.same("C:\\r\\.superpowers\\sdd\\task-1-x.md", mark, True, 2)
        self.same("/r/.superpowers/sdd/plan/task-1-x.md", mark, False)

    def test_trycatch_warning(self):
        text = "tryCatch(f(), warning = function(w) NULL)"
        for path, fires in (("C:\\p\\R\\a.R", True), ("C:\\p\\tests\\a.R", False)):
            payload = {"tool_input": {"file_path": path, "new_string": text}}
            want = old(self.event, EDIT, ["note_trycatch"], payload, self.dir)
            self.assertEqual(new(self.event, EDIT, payload, self.dir), want)
            self.assertEqual(bool(want[2]), fires)


class EditAfter(Parity):
    event, matcher, key = "PostToolUse", EDIT, "file_path"

    @unittest.skipUnless(shutil.which("ruff"), "needs ruff on PATH")
    def test_ruff_format(self):
        ugly = b"x = {  'a':1 }\n"
        path = self.dir / "a.py"
        (self.dir / "a.txt").write_bytes(ugly)
        # Neither may be chosen: a ruff.bat here, and on Windows a venv made in WSL.
        write(self.dir, "ruff.bat", "ruff")
        if os.name == "nt":
            write(self.dir, ".venv/bin/ruff", text="\x7fELF")
        forms = [str(path), "a.py", "a.txt"]
        if os.name == "nt":
            forms.append("/" + path.drive[0].lower() + path.as_posix()[2:])
        for form in forms:
            payload = {"tool_input": {"file_path": form}}
            files = self.dir / ("a.txt" if form == "a.txt" else "a.py")
            files.write_bytes(ugly)
            want = old(self.event, EDIT, ["ruff"], payload, self.dir)
            formatted = files.read_bytes()
            files.write_bytes(ugly)
            self.assertEqual(new(self.event, EDIT, payload, self.dir), want)
            self.assertEqual(files.read_bytes(), formatted, form)
            self.assertEqual(formatted == ugly, form == "a.txt", form)

    def test_codegen_source(self):
        mark = ["codegen source changed"]
        self.same("/r/tools/codegen/endpoints/a.yaml", mark, True)
        self.same("tools/codegen/spec.py", mark, True)
        self.same("/r/tools/codegen/other.py", mark, False)

    def test_parser_without_schema(self):
        mark = ["codegen source changed", "declares parser:"]
        name = "tools/codegen/endpoints/a.yaml"
        path = (self.dir / name).as_posix()
        write(self.dir, name, text="parser: p\n")
        self.assertIn(b"no returns_schema", self.same(path, mark, True))
        write(self.dir, name, text="parser: p\nreturns_schema: s\n")
        self.assertNotIn(b"no returns_schema", self.same(path, mark, True))
        self.same("/nowhere/" + name, mark, True)  # no such file: only the first

    def test_r_source(self):
        mark = ["REMINDER (R)"]
        self.same("/p/R/a.R", mark, True)
        self.same("C:\\p\\R\\a.R", mark, False)  # known hole, kept
        self.same("/p/tests/a.R", mark, False)


class IdleTail(unittest.TestCase):
    BLOCKED = [
        WAIT,
        "while ! test -f x; do read -t 5 <> %s || true; done" % IDLE,
        "exec 3< <( tail  -f   /dev/null )",
        "read -t 1 < <(" + "tail /dev/null -f)",
        "read -t 1 < <(" + "tail --follow /dev/null 2>&1)",
        "read -t 1 < <(" + "tail --follow=name -n 0 '/dev/null')",
        "read -t 1 < <(" + "/usr/bin/tail.exe -f /dev/null)",
        "read -t 1 < <("
        + "timeout -k 5 10 /usr/bin/tail -n0 -F /dev/null 2>/dev/null)",
        "timeout 60 " + "bash -c 'read -t 5 < %s'" % IDLE,
        'bash -lc "read -t 5 < %s"' % IDLE,
        'x="$(read -t 5 < %s; date)"' % IDLE,
        "bash <<'EOF'\n%s\nEOF" % WAIT,
        "cat > wait.sh <<EOF\n%s\nEOF" % WAIT,
        "cat <<EOF | tee -a run/wait.bash\n%s\nEOF" % WAIT,
        "cat <<EOF | bash\n%s\nEOF" % WAIT,
        "python - <<'EOF'\nrun(['bash', '-c', '%s'])\nEOF" % WAIT,
        "python - <<'EOF'\nos.system('cat %s')\nEOF" % IDLE,
        "echo it\\'s; " + WAIT,
        "# don't\n" + WAIT,
    ]
    ALLOWED = [
        "grep -rn 'read -t 5 < %s' ." % IDLE,
        'rg "%s" hooks' % IDLE,
        "rg -F '%s' wait.sh" % IDLE,
        "rg \\<\\(tail\\ -f\\ /dev/null",
        'git commit -m "fix: stop using %s"' % IDLE,
        "git commit -m \"$(cat <<'EOF'\nfix: don't use %s\nEOF\n)\"" % IDLE,
        "git commit -F - <<'EOF'\nfix: `%s`\nEOF" % WAIT,
        "cat > notes.md <<'EOF'\n%s\nEOF" % WAIT,
        "python - <<'EOF'\nopen('a.md', 'w').write(\"\"\"\n```\n%s\n```\n\"\"\")\nEOF"
        % WAIT,
        "python - <<'EOF'\nprint('never use %s')\nEOF" % IDLE,
        "python post.py --body - <<'EOF'\nDon't use %s\nEOF" % WAIT,
        "ls  # not %s" % IDLE,
        "docker run -d img tail -f /dev/null",
        "docker run -d img tail -f /dev/null; diff <(ls a) <(ls b)",
        "grep x <(" + "tail -f app.log 2> /dev/null)",
        "grep x <(" + "tail -n 5 /dev/null)",
        "cat <(" + "echo tail -f /dev/null)",
    ]

    def test_commands(self):
        for command in self.BLOCKED:
            self.assertTrue(block_idle_tail.in_shell(command), command)
        for command in self.ALLOWED:
            self.assertFalse(block_idle_tail.in_shell(command), command)

    def test_files(self):
        run_it = "subprocess.run(['bash', '-c', '%s'])\n" % WAIT
        for path, text, want in (
            ("C:\\r\\wait.sh", WAIT, True),
            ("/r/wait", "#!/usr/bin/env bash\n" + WAIT, True),
            ("/r/wait.sh", "# never %s\nls\n" % IDLE, False),
            ("/r/a.py", run_it, True),
            ("/r/a.py", "    if x:\n        " + run_it, True),
            ("/r/a.py", "else:\n    " + run_it, False),  # known miss: does not parse
            ("/r/a.py", "os.popen(f'read -t {n} < %s')\n" % IDLE, True),
            ("/r/a.py", "IDIOM = '%s'\n" % WAIT, False),
            ("/r/a.py", "IDIOM = f'read -t {n} < %s'\n" % IDLE, False),
            ("/r/a.py", "subprocess.run('cat %s', shell=True)\n" % IDLE, True),
            ("/r/a.py", "create_subprocess_exec('bash', '-c', '%s')\n" % WAIT, True),
            ("/r/a.py", "asyncio.create_subprocess_exec('rg', '%s')\n" % WAIT, False),
            ("/r/a.py", "import subprocess as s\ns.call('%s')\n" % WAIT, True),
            ("/r/a.py", "from os import system as r\nr('%s')\n" % WAIT, True),
            ("/r/a.py", "from subprocess import run\nrun('%s')\n" % WAIT, True),
            (
                "/r/a.py",
                "from subprocess import run\nclass A:\n    def run(self): pass\nrun('%s')\n"
                % WAIT,
                True,
            ),
            (
                "/r/a.py",
                "def f():\n    from rich import run\nfrom subprocess import run\nrun('%s')\n"
                % WAIT,
                True,
            ),
            (
                "/r/a.py",
                "class A:\n    def run(self): pass\nrun('%s')\n" % WAIT,
                True,
            ),
            (
                "/r/a.py",
                "def run(c):\n    subprocess.run(c, shell=True)\nrun('%s')\n" % WAIT,
                True,
            ),
            (
                "/r/a.py",
                "from asyncio.subprocess import create_subprocess_shell as c\nc('%s')\n"
                % WAIT,
                True,
            ),
            ("/r/a.py", "from .subprocess import run\nrun('%s')\n" % WAIT, False),
            ("/r/a.py", "import sh as sp\nsp.run('%s')\n" % WAIT, False),
            ("/r/a.py", "from rich import run\nrun('%s')\n" % WAIT, False),
            ("/r/a.py", "def run(x):\n    print(x)\nrun('%s')\n" % WAIT, False),
            ("/r/a.py", "run('%s')\n" % WAIT, True),  # an Edit without the imports
            ("/r/a.py", "MESSAGE = 'never use %s'\n" % IDLE, False),
            ("/r/a.py", "MESSAGE = 'Do not `%s`.'\n" % WAIT, False),
            ("/r/a.py", "subprocess.run(['rg', '%s'])\n" % WAIT, False),
            (
                "/r/a.py",
                "subprocess.run(['git', 'commit', '-m', '%s'])\n" % IDLE,
                False,
            ),
            ("/r/a.py", '"""Never %s."""\n# nor %s\n' % (IDLE, IDLE), False),
            ("/r/a.py", "else:\n    pass  # not %s\n" % IDLE, False),
            ("/r/notes.md", WAIT, False),
            ("/r/notes", WAIT, False),
        ):
            self.assertEqual(block_idle_tail.in_file(path, text), want, (path, text))

    def test_long_digit_run_is_fast(self):
        began = time.monotonic()
        block_idle_tail.in_shell("<(" + "tail " + "1" * 50000 + " /dev/null)")
        self.assertLess(time.monotonic() - began, 2)

    def test_through_the_hooks(self):
        def check(matcher, tool_input, code):
            got = new("PreToolUse", matcher, {"tool_input": tool_input}, HOOKS)
            self.assertEqual(got[:2], (code, b""), tool_input)
            self.assertEqual(b"Monitor tool" in got[2], code == 2, tool_input)

        check("Bash", {"command": WAIT}, 2)
        check("Bash", {"command": self.ALLOWED[0]}, 0)
        path = {"file_path": "/r/wait.sh"}
        check(EDIT, {**path, "content": WAIT}, 2)
        check(EDIT, {**path, "old_string": WAIT, "new_string": "wait"}, 0)
        check(EDIT, {**path, "old_string": "wait", "new_string": WAIT}, 2)
        check(EDIT, {**path, "edits": [{"new_string": "a"}, {"new_string": WAIT}]}, 2)


class Robust(unittest.TestCase):
    INPUTS = (
        b"",
        b"not json{",
        b"[]",
        b"null",
        b"\xff\xfe",
        b"{}",
        b'{"tool_input": null}',
        b'{"tool_input": [1]}',
        b'{"tool_input": {"command": 5, "file_path": 5, "edits": 5}}',
        b'{"tool_input": {"command": "git stash \\"open", "file_path": "\\ud800.py"}}',
    )

    def test_unexpected_input_is_quiet(self):
        for event in ("PreToolUse", "PostToolUse"):
            for matcher in ("Bash", EDIT):
                for raw in self.INPUTS:
                    got = new(event, matcher, raw, HOOKS)
                    self.assertEqual(got, (0, b"", b""), (event, matcher, raw))

    def test_a_missing_script_does_not_block(self):
        payload = {"tool_input": {"command": TRAILER, "file_path": "/r/a_espn_ext.py"}}
        for event in ("PreToolUse", "PostToolUse"):
            for matcher in ("Bash", EDIT):
                got = new(event, matcher, payload, HOOKS, CLAUDE_PLUGIN_ROOT="/nowhere")
                self.assertEqual(got, (0, b"", b""), (event, matcher))
                want = 2 if event == "PreToolUse" else 0
                self.assertEqual(new(event, matcher, payload, HOOKS)[0], want)

    def test_no_git(self):
        for command, code in (
            ("git stash; git commit", 0),
            ("git commit " + TRAILER, 2),
        ):
            payload = {"tool_input": {"command": command}}
            argv = [sys.executable, str(HOOKS / "guards.py"), "pre-bash"]
            got = run(argv, payload, HOOKS, PATH="")
            self.assertEqual(got[0], code, got)
            self.assertEqual(got[2].count(b"\n"), code // 2, got)

    def test_a_crashed_check_does_not_hide_a_block(self):
        code = (
            "import sys; sys.path.insert(0, sys.argv[1]); import guards\n"
            "def bad(data, text): raise RuntimeError\n"
            "guards.EVENTS['pre-bash'] = ((bad, guards.ai_trailer, bad), ())\n"
            "sys.exit(guards.main('pre-bash'))"
        )
        payload = {"tool_input": {"command": TRAILER}}
        got = run([sys.executable, "-c", code, str(HOOKS)], payload, HOOKS)
        self.assertEqual(got[0], 2)
        self.assertIn(b"BLOCKED", got[2])


class HangingGit(unittest.TestCase):
    # Like Git for Windows, git.exe starts the real one, which keeps the pipe open.
    SLEEP = "import time; time.sleep(8)"
    FAKE = "import subprocess, sys; subprocess.run([sys.executable, '-c', %r])" % SLEEP
    RUN = (
        "import sys; sys.path.insert(0, sys.argv[1]); import guards, run_tool\n"
        "run_tool.TIMEOUT = 0.5\n"
        "starts = []\n"
        "run_tool.command = lambda name: starts.append(name) or [sys.executable, '-c', %r]\n"
        "code = guards.main('pre-bash')\n"
        "print(len(starts), end='')\n"
        "sys.exit(code)" % FAKE
    )

    def ask(self, command):
        payload = {"tool_input": {"command": command}}
        began = time.monotonic()
        got = run([sys.executable, "-c", self.RUN, str(HOOKS)], payload, HOOKS)
        self.assertLess(time.monotonic() - began, 6)  # it did not wait for the sleeper
        return got

    def test_a_trailer_still_blocks(self):
        code, _, err = self.ask("git stash; git commit -m '%s'" % TRAILER)
        self.assertEqual((code, err.count(b"BLOCKED")), (2, 1))

    def test_notes_give_up_after_one_wait(self):
        self.assertEqual(self.ask("git commit -m x && git push"), (0, b"1", b""))
        # a stash check that hung counts too
        self.assertEqual(self.ask("git stash && git commit -m x"), (0, b"1", b""))


class Processes(unittest.TestCase):
    AUDIT = (
        "import runpy, sys\n"
        "started = []\n"
        "names = ('subprocess.Popen', 'os.system', 'os.exec', 'os.posix_spawn',\n"
        "         'os.spawn', 'os.fork', 'os.startfile')\n"
        "sys.addaudithook(lambda e, a: e in names and started.append(str(a[1:2])))\n"
        "sys.argv = sys.argv[1:]\n"
        "sys.path.insert(0, sys.argv.pop())\n"
        "try:\n"
        "    runpy.run_path(sys.argv[0], run_name='__main__')\n"
        "except SystemExit:\n"
        "    pass\n"
        "print('\\n'.join(started))\n"
    )

    def started(self, event, command, cwd=HOOKS):
        argv = [sys.executable, "-c", self.AUDIT, str(HOOKS / "guards.py"), event]
        payload = {"tool_input": {"command": command, "file_path": command}}
        code, out, err = run([*argv, str(HOOKS)], payload, cwd)
        self.assertEqual(code, 0, err)
        return out.decode().split("\n")[:-1] if out.strip() else []

    def test_an_ordinary_call_starts_nothing(self):
        for command in ("ls -la", "git status", "cat <(ls)", "echo stash"):
            self.assertEqual(self.started("pre-bash", command), [], command)
            self.assertEqual(self.started("post-bash", command), [], command)
        self.assertEqual(self.started("pre-edit", "/r/notes.md"), [])
        self.assertEqual(self.started("post-edit", "/r/notes.md"), [])

    def test_git_is_asked_once_per_question(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            repo = pathlib.Path(tmp)
            git(repo, "init", "-q")
            write(repo, "uv.lock")  # staged alone: two checks read the same list
            git(repo, "add", "uv.lock")
            asked = self.started("pre-bash", "git commit -m x", repo)
        self.assertGreater(len(asked), 1)
        self.assertEqual(len(asked), len(set(asked)), asked)

    def test_one_entry_per_event(self):
        for event in ("PreToolUse", "PostToolUse"):
            for matcher in ("Bash", EDIT):
                self.assertEqual(len(entries(NEW, event, matcher)), 1)
                self.assertNotIn("args", entries(NEW, event, matcher)[0])
        self.assertEqual(set(guards.EVENTS), {self.arg(e, m) for e, m in self.pairs()})

    @staticmethod
    def pairs():
        return [(e, m) for e in ("PreToolUse", "PostToolUse") for m in ("Bash", EDIT)]

    @staticmethod
    def arg(event, matcher):
        return entries(NEW, event, matcher)[0]["command"].split()[-1]


if __name__ == "__main__":
    unittest.main()
