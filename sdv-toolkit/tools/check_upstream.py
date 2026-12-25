#!/usr/bin/env python3
"""Have the upstream skills this toolkit routes to moved on since we last read them?

catalog.json's `pulls` lists skills owned by other people's marketplaces, and
upstream-skills.json pins the commit each was last checked at. A rename upstream leaves
a dead route with no error: posit-dev renamed every r-lib skill on 2026-10-06 and
sdv-r-reviewer kept naming two that no longer existed.

  python tools/check_upstream.py --pins             offline: every `marketplace:skill` in `pulls`
                                                    has a pin and the reverse (exit 1 if not)
  python tools/check_upstream.py --report FILE      compare each pin with upstream's default
                                                    branch, write a Markdown report

--report exits 0 when the comparison ran, whether or not something changed; the last stdout
line is `changed=<n>`. It exits 2 when a repo could not be read: that is not "no change".
Stdlib only; needs git and network for --report.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

TOOLKIT = Path(__file__).resolve().parents[1]
MAX_COMMITS = 10


class UpstreamError(RuntimeError):
    """An upstream repo could not be cloned or read."""


def pin_problems(catalog: dict, pins: dict) -> list[str]:
    # `marketplace:skill` is someone else's; a bare name is one of ours (check_catalog.py's job).
    routed = {p for e in catalog["entries"] for p in e.get("pulls", []) if ":" in p}
    pinned = {"%s:%s" % (m, s) for m, spec in pins["marketplaces"].items() for s in spec["skills"]}
    problems = ["%s is in catalog.json `pulls` but not in upstream-skills.json" % p for p in sorted(routed - pinned)]
    problems += ["%s is in upstream-skills.json but no catalog entry pulls it" % p for p in sorted(pinned - routed)]
    for name, spec in sorted(pins["marketplaces"].items()):
        commit = spec.get("commit", "")
        if len(commit) != 40 or any(c not in "0123456789abcdef" for c in commit):
            problems.append("%s: commit must be a full 40-character sha, not %r" % (name, commit))
    return problems


def git(repo: Path, *args: str) -> str:
    done = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8")
    if done.returncode:
        raise UpstreamError("git %s: %s" % (args[0], done.stderr.strip()))
    return done.stdout.strip()


def clone(url: str, dest: Path) -> Path:
    # History and trees only: no file from the upstream repo is checked out or run.
    cmd = ["git", "clone", "--quiet", "--bare", "--filter=blob:none", url, str(dest)]
    done = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    if done.returncode:
        raise UpstreamError("cannot clone %s: %s" % (url, done.stderr.strip()))
    return dest


def tree(repo: Path, commit: str, path: str) -> str | None:
    """The tree sha of `path` at `commit`, or None when it is not there. A commit that is
    gone (history rewritten upstream) raises: it must not read as "no change"."""
    line = git(repo, "ls-tree", "-d", commit, "--", path)
    return line.split()[2] if line else None


def log(repo: Path, span: str, path: str) -> list[list[str]]:
    out = git(repo, "log", "--format=%H%x09%cs%x09%s", span, "--", path)
    return [line.split("\t", 2) for line in out.splitlines()]


def compare(repo: Path, spec: dict) -> list[dict]:
    """One row per skill whose folder differs from the pinned commit."""
    pin, rows = spec["commit"], []
    for skill, path in sorted(spec["skills"].items()):
        before, now = tree(repo, pin, path), tree(repo, "HEAD", path)
        if before is None:
            raise UpstreamError("%s is not at %s in the pinned commit %s" % (skill, path, pin[:7]))
        if now != before:
            rows.append({"skill": skill, "gone": now is None, "commits": log(repo, pin + "..HEAD", path)})
    return rows


def text(value: str) -> str:
    """Upstream commit subjects are other people's words: no mentions, links or markup."""
    return "`%s`" % value.replace("`", "'")


def render(results: list[tuple[str, dict, str, list[dict]]]) -> str:
    out = []
    for name, spec, head, rows in results:
        out.append("### %s ([%s](%s))\n" % (name, spec["repo"].split("github.com/")[-1], spec["repo"]))
        if not rows:
            out.append("No change in the %d skills we use since %s.\n" % (len(spec["skills"]), spec["checked"]))
            continue
        out.append("[Everything since %s](%s/compare/%s...%s)\n" % (spec["checked"], spec["repo"], spec["commit"], head))
        for row in rows:
            state = "**moved, renamed or removed: our route is dead**" if row["gone"] else "changed"
            out.append("- `%s:%s` %s" % (name, row["skill"], state))
            for sha, day, subject in row["commits"][:MAX_COMMITS]:
                out.append("  - %s [%s](%s/commit/%s) %s" % (day, sha[:7], spec["repo"], sha, text(subject)))
            if len(row["commits"]) > MAX_COMMITS:
                out.append("  - and %d more" % (len(row["commits"]) - MAX_COMMITS))
        out.append("")
    return "\n".join(out).rstrip() + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--pins", action="store_true")
    mode.add_argument("--report", type=Path)
    ap.add_argument("--toolkit", type=Path, default=TOOLKIT)
    args = ap.parse_args(argv)
    pins = json.loads((args.toolkit / "upstream-skills.json").read_text(encoding="utf-8"))
    catalog = json.loads((args.toolkit / "catalog.json").read_text(encoding="utf-8"))
    problems = pin_problems(catalog, pins)
    for p in problems:
        print("upstream-skills: " + p, file=sys.stderr)
    if problems or args.pins:
        return 1 if problems else 0

    results = []
    with tempfile.TemporaryDirectory() as tmp:
        for name, spec in sorted(pins["marketplaces"].items()):
            try:
                repo = clone(spec["repo"], Path(tmp) / name)
                results.append((name, spec, git(repo, "rev-parse", "HEAD"), compare(repo, spec)))
            except UpstreamError as exc:
                print("%s: %s" % (name, exc), file=sys.stderr)
                return 2
    args.report.write_text(render(results), encoding="utf-8", newline="\n")
    print("changed=%d" % sum(len(rows) for *_, rows in results))
    return 0


if __name__ == "__main__":
    sys.exit(main())
