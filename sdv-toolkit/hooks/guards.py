#!/usr/bin/env python3
"""Every tool-call guard, one process per event: guards.py pre-bash|post-bash|pre-edit|post-edit.

hooks.json used to start one shell plus one `python -c` (and grep, tr, git) per check: nine
hooks for one Bash call. Here a check is a function `check(data, text)` that writes its
message to stderr and returns 2 to block, or nothing. `text` is the command or the file
path. The checks that can block run first and end the event if one does, so slow git work
for a note never costs a block. A check that crashes or times out is skipped, and unreadable
input exits 0: a broken guard never stops a tool call.

Keep the ordinary case free: test the string first, start git only when a check needs it.
The checks answer as the shell versions did, oddities included; the tests compare the two
(test_guards.py, testdata/hooks-0.34.1.json). One change is deliberate: stdin is UTF-8
whatever the locale, so a curly quote no longer turns the checks off.
"""

import fnmatch
import json
import os
import re
import sys

# PYTHONSAFEPATH leaves this folder out, and a check that can't import is skipped.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# -- helpers -----------------------------------------------------------------


def say(message):
    # Bytes: a shell `echo` ended the line with \n on Windows too, and passed git's bytes on.
    sys.stderr.buffer.write((message + "\n").encode("utf-8", "surrogateescape"))
    sys.stderr.buffer.flush()


def field(data, name):
    """tool_input[name] as `$(python -c "print(...)")` gave it."""
    value = str(data.get("tool_input", {}).get(name, ""))
    return value.replace("\0", "").rstrip("\n")


_git = {}
_git_failed = []


def git(*args):
    """(exit code, stdout) in the hook's own directory; each question is asked once, and
    none after git hung or could not start."""
    if _git_failed:
        raise RuntimeError("git failed before")
    if args not in _git:
        import run_tool

        try:
            code, out = run_tool.run([*run_tool.command("git"), *args])
        except Exception:
            _git_failed.append(args)
            raise
        _git[args] = code, out.decode("utf-8", "surrogateescape")
    return _git[args]


def staged(name):
    """`git diff --cached --name-only | grep -qx name`: a dot in name matches any character."""
    names = git("diff", "--cached", "--name-only")[1]
    return re.search("(?m)^%s$" % re.escape(name).replace(r"\.", "."), names)


def matches(path, *globs):
    return any(fnmatch.fnmatchcase(path, g) for g in globs)


def local(path):
    """/c/dir as Python on Windows wants it (the shell checks took both forms)."""
    return re.sub(r"^/([A-Za-z])/", r"\1:/", path) if os.name == "nt" else path


# -- PreToolUse Bash ---------------------------------------------------------


def shared_stash(data, command):
    if "stash" in command:
        import subprocess

        import block_shared_stash

        try:
            return block_shared_stash.check(data)
        except subprocess.TimeoutExpired as e:
            _git_failed.append(e.cmd)  # the notes would wait for git again
            raise


def idle_tail(data, command):
    if "<(" in command and "tail" in command and "/dev/null" in command:
        import block_idle_tail

        if block_idle_tail.in_shell(command):
            say(block_idle_tail.MESSAGE)
            return 2


def ai_trailer(data, command):
    if re.search(
        r"co-authored-by:.*(claude|copilot|gpt|gemini|cursor)|generated with \[?claude",
        command,
        re.I,
    ):
        say(
            "BLOCKED: AI co-author/attribution trailer detected. SDV rule: the human is the "
            "sole attributable contributor -- omit all Co-Authored-By / generated-with-AI "
            "trailers on commits and PRs."
        )
        return 2


def unbounded_crawl(data, command):
    if re.search(
        r"espn_capture_league|gen_returns_doc|crawl|for [a-z_]+ in .*(scoreboard|teams|summary)",
        command,
        re.I,
    ) and not re.search(r"limit|--max|--bound|head -|range\(", command):
        say(
            "NOTE: capture/crawl without a visible attempt bound -- cap attempts (not saves) "
            "to avoid a 404 flood (the CBS recruiting incident wasted 8,400+ requests)."
        )


def lock_without_pyproject(data, command):
    if "git commit" in command and staged("uv.lock") and not staged("pyproject.toml"):
        say(
            "NOTE: uv.lock is staged WITHOUT pyproject.toml -- uv run mypy/pytest silently "
            "re-locks uv.lock. Unintentional? git restore --staged uv.lock && git checkout "
            "uv.lock. Deliberate? commit it separately as chore(deps): re-lock."
        )


def pyproject_without_recipe(data, command):
    if (
        "git commit" in command
        and os.path.isfile("recipe/meta.yaml")
        and staged("pyproject.toml")
        and not staged("recipe/meta.yaml")
    ):
        say(
            "NOTE: pyproject.toml is staged but recipe/meta.yaml is not -- if "
            "[project.dependencies] changed, mirror the dep into the recipe run requirements "
            "(a missing rapidfuzz broke conda builds twice). No dep change? ignore."
        )


def push_without_codegen(data, command):
    if "git push" not in command or not os.path.isfile("tools/codegen/generate.py"):
        return
    code, names = git("diff", "--name-only", "@{u}..HEAD")
    if code:
        names += git("diff", "--name-only", "origin/main...HEAD")[1]
    if re.search(
        r"(?m)(tools/codegen/|sportsdataverse/).*\.(py|yaml)$", names
    ) and not re.search(r"docs/docs/|sportsdataverse/parsed/", names):
        say(
            "NOTE: push range touches Python/codegen sources but contains NO regenerated "
            "outputs (docs/docs/ or sportsdataverse/parsed/) -- if any public function, "
            "docstring, or endpoint YAML changed, run the drift gate at the branch head first: "
            "uv run python tools/codegen/generate.py && uv run python "
            "tools/codegen/generate.py --check (CI fails on drift). Internal-only change? "
            "ignore."
        )


def fixture_without_readme(data, command):
    if "git commit" not in command:
        return
    added = git("diff", "--cached", "--name-only", "--diff-filter=A")[1].split("\n")
    fixtures = [
        n for n in added if re.search(r"^tests/fixtures/.*\.(parquet|json|csv)$", n)
    ]
    for word in " ".join(fixtures).split():  # the shell loop split names at spaces
        folder = os.path.dirname(word) or "."
        readme = folder + "/README.md"
        if not os.path.isfile(readme) and not staged(readme):
            say(
                "NOTE: fixture(s) added under %s with no README.md -- committed fixtures need "
                "a provenance README (source URL/wrapper, capture date, row counts, id dtypes, "
                "known gaps) per the fixtures convention." % folder
            )
            return


def commit_on_main(data, command):
    if "git commit" not in command:
        return
    code, branch = git("branch", "--show-current")
    if (
        code == 0
        and branch.rstrip("\n") in ("main", "master")
        and "sportsdataverse" in git("remote", "get-url", "origin")[1].lower()
    ):
        say(
            "NOTE: committing directly on main in a sportsdataverse repo -- the convention is "
            "branch + PR (git switch -c <type>/<slug> first). Deliberate maintainer hotfix? "
            "proceed."
        )


# -- PostToolUse Bash --------------------------------------------------------


def verify_commit(data, command):
    if "git commit" in command:
        head = git("log", "-1", "--oneline")[1].rstrip("\n")
        status = git("status", "--porcelain")[1].split("\n")
        say(
            "POST-COMMIT VERIFY: HEAD = [%s]; tracked files still modified/staged: %d. If HEAD "
            "is not the commit just made (or leftovers remain), a pre-commit hook (ruff-format "
            "/ doctoc) rewrote files and silently ABORTED it -- re-git-add the rewritten files "
            "and re-commit; never --no-verify."
            % (head, sum(1 for s in status if s and not s.startswith("??")))
        )


# -- PreToolUse Edit|MultiEdit|Write -----------------------------------------


def codegen_output(data, path):
    if matches(
        path,
        "*_espn_ext.py",
        "*/tools/codegen/_generated/*",
        "*/docs/docs/*/reference/*",
    ):
        say(
            "BLOCKED: this is codegen output (# GENERATED -- DO NOT EDIT). Edit "
            "tools/codegen/endpoints/*.yaml or tools/codegen/templates/*, then run: uv run "
            "python tools/codegen/generate.py && uv run python tools/codegen/generate.py "
            "--check"
        )
        return 2


def flat_sdd_task(data, path):
    if matches(path.replace("\\", "/"), "*/.superpowers/sdd/task-*"):
        say(
            "BLOCKED: flat SDD task artifact -- task-N-*.md names clobber across plans. "
            "Namespace it under a per-plan subdir: .superpowers/sdd/<plan-slug>/task-N-*.md "
            "(the shared progress.md ledger stays at the sdd/ root)."
        )
        return 2


def trycatch_warning(data, path):
    import note_trycatch_warning as note

    if note.should_note(data):
        print(note.NOTE, file=sys.stderr)


def idle_tail_in_script(data, path):
    from note_trycatch_warning import new_texts

    for text in new_texts(data["tool_input"]):
        if "<(" in text and "tail" in text and "/dev/null" in text:
            import block_idle_tail

            if block_idle_tail.in_file(path, text):
                say(block_idle_tail.MESSAGE)
                return 2


# -- PostToolUse Edit|MultiEdit|Write ----------------------------------------


def ruff_format(data, path):
    path = local(path.replace("\\", "/"))
    if not path.endswith(".py") or not os.path.isfile(path):
        return
    import run_tool

    # On Windows .venv/bin belongs to WSL and can't start; the shell's -x knew that.
    venv = ".venv/Scripts/ruff.exe" if os.name == "nt" else ".venv/bin/ruff"
    if os.access(venv, os.X_OK):
        ruff = [os.path.abspath(venv)]
    else:
        ruff = run_tool.command("ruff")
    run_tool.run([*ruff, "format", path])


def codegen_source(data, path):
    if matches(
        path,
        "*tools/codegen/endpoints/*.yaml",
        "*tools/codegen/templates/*",
        "*_espn_parsers.py",
        "*tools/codegen/generate.py",
        "*tools/codegen/spec.py",
    ):
        say(
            "REMINDER: codegen source changed -> regenerate + verify: uv run python "
            "tools/codegen/generate.py && uv run python tools/codegen/generate.py --check"
        )


def parser_without_schema(data, path):
    if matches(path, "*tools/codegen/endpoints/*.yaml"):
        with open(local(path), "rb") as f:
            text = f.read()
        if b"parser:" in text and b"returns_schema:" not in text:
            say(
                "REMINDER: an endpoint declares parser: but no returns_schema: -> add a "
                "tools/codegen/schemas/<name>.yaml with a col_name|type|description table "
                "(R-style types: integer/character/double/logical)."
            )


def r_source(data, path):
    if matches(path, "*/R/*.R"):
        say(
            "REMINDER (R): regenerate docs/NAMESPACE after editing R/ -> Rscript -e "
            '"devtools::document()" (and styler::style_pkg() if configured).'
        )


# -- main --------------------------------------------------------------------

# event: (checks that can block, checks that only write a note)
EVENTS = {
    "pre-bash": (
        (ai_trailer, idle_tail, shared_stash),  # only the last one starts git
        (
            unbounded_crawl,
            lock_without_pyproject,
            pyproject_without_recipe,
            push_without_codegen,
            fixture_without_readme,
            commit_on_main,
        ),
    ),
    "post-bash": ((), (verify_commit,)),
    "pre-edit": (
        (codegen_output, flat_sdd_task, idle_tail_in_script),
        (trycatch_warning,),
    ),
    "post-edit": ((), (ruff_format, codegen_source, parser_without_schema, r_source)),
}


def main(event):
    data = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace"))
    text = field(data, "command" if event.endswith("bash") else "file_path")
    code = 0
    for checks in EVENTS[event]:
        for check in checks:
            try:
                code = check(data, text) or code
            except Exception:
                pass
        if code:
            break
    return code


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1]))
    except Exception:
        sys.exit(0)
