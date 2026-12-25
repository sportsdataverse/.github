#!/usr/bin/env python3
"""Scan the skills, agents and hooks a branch changed with NVIDIA SkillSpector, and report
only the findings the branch adds.

  python tools/scan_skills.py --base origin/main [--summary FILE] [--json DIR]
  python tools/scan_skills.py --all                  every unit, no comparison

A unit is one skills/<name> folder, agents/ or hooks/. Each changed unit is scanned as it is
at the merge base and as it is now (static rules only, no LLM and no key), and a finding is
new when the same rule matched the same text in the same file fewer times before. Line
numbers are left out of that comparison, so moving text adds nothing.

It reports and never blocks. The first full scan (2026-12-25, SkillSpector 2.14.0) gave 127
findings over 28 units and none was a real problem: it reads "never git reset --hard" as an
instruction to do it, ".env" in a .gitignore as a credential grab, and our own lock clean-up
as tool misuse. The nearest to fair were two unpinned `uvx --from polars-cli`. Do not make a
finding fail the job until a full scan is mostly right.

Exit 0 when every scan ran, 2 when one did not: "not scanned" is never reported as clean.
Stdlib only; SkillSpector itself runs through uvx.
"""

from __future__ import annotations

import argparse
import io
import json
import os
import subprocess
import sys
import tarfile
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

TOOLKIT = Path(__file__).resolve().parents[1]
REPO = TOOLKIT.parent
# The date pins SkillSpector's own dependencies too: a scanner is code we run on every PR.
SCANNER = ["uvx", "--exclude-newer", "2026-12-24", "--from", "skillspector==2.14.0", "skillspector"]
TIMEOUT_S = 300


class ScanError(RuntimeError):
    """A unit was not scanned."""


def git(*args: str) -> bytes:
    done = subprocess.run(["git", "-C", str(REPO), *args], capture_output=True)
    if done.returncode:
        raise ScanError("git %s: %s" % (args[0], done.stderr.decode("utf-8", "replace").strip()))
    return done.stdout


def unit_of(path: str) -> str | None:
    """sdv-toolkit/skills/x/SKILL.md -> skills/x; agents/ and hooks/ are one unit each."""
    parts = path.split("/")
    if parts[0] != TOOLKIT.name or len(parts) < 3:
        return None
    if parts[1] == "skills" and len(parts) > 3:
        return "/".join(parts[1:3])
    return parts[1] if parts[1] in ("agents", "hooks") else None


def all_units() -> list[str]:
    skills = sorted("skills/" + p.name for p in (TOOLKIT / "skills").iterdir() if p.is_dir())
    return skills + ["agents", "hooks"]


def export(commit: str, unit: str, dest: Path) -> Path | None:
    """The unit as it was at `commit`, or None when it did not exist yet."""
    path = "%s/%s" % (TOOLKIT.name, unit)
    if not git("ls-tree", "-d", commit, "--", path):
        return None
    with tarfile.open(fileobj=io.BytesIO(git("archive", "--format=tar", commit, path))) as tar:
        tar.extractall(dest, filter="data")
    return dest / path


def scan(folder: Path, out: Path) -> dict:
    out.unlink(missing_ok=True)
    cmd = [*SCANNER, "scan", str(folder), "--no-llm", "--format", "json", "--output", str(out)]
    try:
        done = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", timeout=TIMEOUT_S)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ScanError("%s: %s" % (folder.name, exc)) from exc
    # The exit code is 1 for a high risk score as well as for a failure, so the report decides.
    try:
        report = json.loads(out.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ScanError("%s: no report (exit %d)\n%s" % (folder.name, done.returncode, done.stderr[-800:])) from exc
    if report.get("execution_successful") is not True or not report.get("components"):
        raise ScanError("%s: the scanner says it did not finish, or saw no files" % folder.name)
    return report


def key(issue: dict) -> tuple[str, str, str]:
    return issue["id"], issue["location"]["file"], " ".join(str(issue.get("finding") or "").split())


def added(before: list[dict], now: list[dict]) -> list[dict]:
    """Findings in `now` beyond the number of identical ones in `before`."""
    left, new = Counter(map(key, before)), []
    for issue in now:
        if left[key(issue)] > 0:
            left[key(issue)] -= 1
        else:
            new.append(issue)
    return new


def cell(value: object) -> str:
    flat = " ".join(str(value or "").split())
    return (flat[:120] + "..." if len(flat) > 120 else flat).replace("|", "\\|").replace("`", "'")


def summary(rows: list[tuple[str, dict]], units: list[str], compared: bool) -> str:
    what = "new in this change" if compared else "in total"
    out = ["## Skill scan: %d findings %s, %d units scanned\n" % (len(rows), what, len(units))]
    out.append("Static rules only, and mostly false alarms so far. This is a prompt to look, not a verdict.\n")
    if rows:
        out += ["| Severity | Rule | Where | Matched text |", "|---|---|---|---|"]
        for unit, i in rows:
            where = "%s/%s:%s" % (unit, i["location"]["file"], i["location"].get("start_line") or 1)
            out.append("| %s | %s %s | `%s` | `%s` |" % (i["severity"], i["id"], cell(i.get("category")), where, cell(i.get("finding") or "-")))
    out.append("\nScanned: %s" % (", ".join("`%s`" % u for u in units) or "nothing (no skill, agent or hook changed)"))
    return "\n".join(out) + "\n"


def annotation(unit: str, issue: dict) -> str:
    def esc(value: str) -> str:  # a workflow command ends at a newline
        return value.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")

    path = "%s/%s/%s" % (TOOLKIT.name, unit, issue["location"]["file"])
    line = issue["location"].get("start_line") or 1
    message = "%s (%s): %s" % (issue["id"], issue.get("category"), cell(issue.get("finding") or issue.get("explanation")))
    return "::warning file=%s,line=%d,title=Skill scan::%s" % (esc(path), line, esc(message))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--base", help="git ref the branch is compared with")
    mode.add_argument("--all", action="store_true")
    ap.add_argument("--summary", type=Path)
    ap.add_argument("--json", type=Path, help="keep the raw reports in this folder")
    args = ap.parse_args(argv)
    try:
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            keep = args.json or tmpdir / "reports"
            keep.mkdir(parents=True, exist_ok=True)
            fork = None if args.all else git("merge-base", args.base, "HEAD").decode().strip()
            if fork is None:
                units = all_units()
            else:
                changed = git("diff", "--name-only", "-z", "--no-renames", fork, "HEAD").decode("utf-8").split("\0")
                units = sorted({u for u in map(unit_of, changed) if u and (TOOLKIT / u).is_dir()})

            def one(unit: str) -> list[tuple[str, dict]]:
                name = unit.replace("/", "__")
                now = scan(TOOLKIT / unit, keep / (name + ".json"))["issues"]
                old = export(fork, unit, tmpdir / "base" / name) if fork else None
                before = scan(old, keep / (name + ".base.json"))["issues"] if old else []
                return [(unit, issue) for issue in added(before, now)]

            with ThreadPoolExecutor(max_workers=os.cpu_count() or 2) as pool:
                rows = [row for found in pool.map(one, units) for row in found]
    except ScanError as exc:
        print("scan_skills: " + str(exc), file=sys.stderr)
        return 2
    text = summary(rows, units, compared=fork is not None)
    print(text)
    if args.summary:
        with args.summary.open("a", encoding="utf-8") as fh:
            fh.write(text)
    if os.environ.get("GITHUB_ACTIONS") == "true":
        for unit, issue in rows:
            print(annotation(unit, issue))
    return 0


if __name__ == "__main__":
    sys.exit(main())
