#!/usr/bin/env python3
"""Check a Python, JS, producer, web-app or service README against the SDV README standard
(skills/sdv-conventions/references/readme.md). R packages: check_r_readme.py.

Usage:
    python check_readme.py --repo-dir <clone> --slug owner/repo [--archetype producer]

The archetype is guessed from the checkout when it is not given: a `*-raw` / `*-data` name is a
producer, pyproject.toml is python, package.json is js; app and service must be named.
Backing (PyPI, npm, workflow files, cheat sheet, CoC) decides which badges are required. A host
that cannot be reached gives a WARN, never an ERROR. Exit 1 on any ERROR.
check_text() is pure given a ctx dict, so tools/test_check_readme.py tests it offline.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import tomllib
from pathlib import Path

from check_r_readme import (
    COMMUNITY_BADGES,
    any_ok,
    badge_alts,
    check_authors,
    check_badges,
    check_headings,
    check_lifecycle,
    check_links,
    check_order,
    h2_titles,
    has_coc,
    headings,
    http_ok,
)

FOOTER = [
    ("The SportsDataverse", r"the sportsdataverse"),
    ("Follow", r"follow .*sportsdataverse"),
    ("Our Authors", r"our authors"),
    ("Cheat sheet", r"cheat ?sheet"),
    ("Code of Conduct", r"code of conduct"),
    ("Citations", r"citations?"),
    ("License", r"license"),
]
DOCUMENTATION = ("Documentation", r"documentation|examples and tutorials")

# Body sections per archetype, in order, from "Body per archetype" in the standard.
BODY = {
    "python": [
        ("Installation", r"installation"),
        ("Quick start", r"quick ?start|usage"),
        DOCUMENTATION,
    ],
    "js": [
        ("Installation", r"installation"),
        ("Quick start", r"quick ?start|usage"),
        DOCUMENTATION,
    ],
    "producer": [
        ("Pipeline diagram", r".*(pipeline|workflow) diagrams?"),
        ("What it produces", r"what it produces|.*data releases|datasets"),
        ("Usage", r"usage"),
        ("Consumers", r"consumers"),
        ("Stage inventory", r"stage inventory"),
        ("Maintainer setup", r"maintainer setup"),
    ],
    "app": [
        ("Features", r"features"),
        ("Stack", r"stack"),
        ("Run locally", r"run locally|local development"),
        ("Deploy", r"deploy(ment)?"),
    ],
    "service": [
        ("Architecture", r"architecture"),
        ("Schemas", r"(schemas?|catalog|schemas? .*)"),
        ("Run locally", r"run locally|local development"),
        ("Operations", r"operations"),
        ("Consumers", r"consumers"),
    ],
}
# The generated blocks of tools/render_readme_{layout,status}.py and render_reports_explainers.py
GENERATED = ("layout", "reports", "status")
# "Never in a README": local paths, private notes and ledger row ids
INTERNAL = {
    "local path": r"(?<![\w.])/(mnt|home)/\w+|\b[A-Z]:\\(Users|mnt)\b",
    "private notes": r"\bClaudeCowork\b",
    "ledger row id": r"\b(ACC-\d{4}-\d{3,}|NM-\d{4})\b",
}


def workflow_refs(text: str, slug: str) -> set[str]:
    """Workflow files of this repo that the README links or shows a badge for."""
    repo = re.escape(slug)
    return set(
        re.findall(rf"actions/workflow/status/{repo}/([\w.-]+\.ya?ml)", text)
        + re.findall(rf"github\.com/{repo}/actions/workflows/([\w.-]+\.ya?ml)", text)
    )


def check_text(name: str, text: str, ctx: dict) -> tuple[list[str], list[str]]:
    kind, slug = ctx["archetype"], ctx["slug"]
    heads = headings(text)
    h2 = h2_titles(heads)
    errs, warns = check_headings(name, ctx["title"], heads)

    skip = {
        label
        for label, there in (
            ("Cheat sheet", ctx["cheatsheet"]),
            ("Code of Conduct", ctx["coc"]),
        )
        if not there
    }
    errs += check_order(name, h2, [s for s in BODY[kind] + FOOTER if s[0] not in skip])
    if ctx["cheatsheet"] is False and any(re.fullmatch(r"cheat ?sheet", h) for h in h2):
        errs.append(f"{name}: Cheat sheet section but no live PDF for {slug}")
    if ctx["cheatsheet"] is None:
        warns.append(f"{name}: could not check for a cheat sheet")

    e, alts = badge_alts(name, text)
    errs += e
    wf = ctx["workflows"]
    # a tests badge may name any workflow file that exists (sportypy's is package-coverage.yml)
    shown = re.findall(
        rf"\[!\[(?:tests?|ci|build)\b[^\]]*\]\([^)]*actions/workflow/status/{re.escape(slug)}/([\w.-]+)",
        text,
        flags=re.I,
    )
    tests = any(re.fullmatch(r"(tests?|ci)\.ya?ml", w) or w in shown for w in wf)
    docs = any(re.match(r"docs?[-_]?deploy|pkgdown", w) for w in wf)
    expect: dict[str, tuple[str, bool | None]] = {
        "tests": (r"^(tests?|ci|build)\b", tests),
        **COMMUNITY_BADGES,
        "License": ("License", ctx["license"]),
    }
    if kind in ("python", "js"):
        expect["Dev version"] = (r"^(dev version|version-number)", True)
        expect["Coverage"] = (r"coverage|codecov", ctx["coverage"])
        # a js site can deploy from Vercel with no workflow, so its docs badge needs no file
        if docs or kind == "python":
            expect["docs"] = (r"^docs\b", docs)
        errs += check_lifecycle(name, alts, ctx["version"], ctx["major"])
    if kind == "python":
        expect["PyPI version"] = (r"^pypi", ctx["registry"])
        expect["Python versions"] = (r"^python", ctx["registry"])
        expect["Downloads"] = (r"downloads", ctx["registry"])
    members = ctx.get("members") or []
    if members:  # a monorepo has no version of its own: each package shows its own
        del expect["Dev version"]
        expect["Node engines"] = (r"^node", ctx["registry"])
        for pkg in members if ctx["registry"] else ():
            for what, path in (("version", "v"), ("downloads", r"d[a-z]")):
                if not re.search(rf"shields\.io/npm/{path}/{re.escape(pkg)}\b", text):
                    errs.append(f"{name}: no npm {what} badge for {pkg}")
    elif kind == "js":
        expect["npm version"] = (r"^npm( version)?$", ctx["registry"])
        expect["npm downloads"] = (r"downloads", ctx["registry"])
        expect["Node engines"] = (r"^node", ctx["registry"])
    if kind == "producer":
        orphan = any(re.match(r"orphan[-_]scripts", w) for w in wf)
        expect["orphan scripts"] = (r"orphan", orphan)
    if ctx["public"] is False:  # shields.io cannot read a private repo
        for badge in ("tests", "orphan scripts", "Contributors", "GitHub stars"):
            expect.pop(badge, None)
    e, w = check_badges(name, alts, expect)
    errs += e
    warns += w
    for ref in sorted(workflow_refs(text, slug) - set(wf)):
        errs.append(f"{name}: links workflow {ref}, which is not in .github/workflows")

    if kind == "producer":
        if "```mermaid" not in text:
            errs.append(f"{name}: no mermaid pipeline diagram")
        for block in GENERATED:
            i = text.find(f"<!-- BEGIN GENERATED: {block} -->")
            j = text.find(f"<!-- END GENERATED: {block} -->")
            if i < 0 or j < i:
                errs.append(f"{name}: no generated '{block}' block")
    if kind in ("python", "js") and ctx["registry"]:
        pkg = "|".join(re.escape(p) for p in members or [ctx["pkg"]])
        tools = {
            "python": {"pip": rf"pip install \S*({pkg})", "uv": rf"uv add \S*({pkg})"},
            "js": {"npm": rf"npm (install|i|add) \S*({pkg})"},
        }[kind]
        for tool, rx in tools.items():
            if not re.search(rx, text):
                errs.append(f"{name}: no {tool} install line for {ctx['pkg']}")

    errs += check_links(name, text)
    for what, rx in INTERNAL.items():
        for hit in sorted({m.group(0) for m in re.finditer(rx, text)}):
            errs.append(f"{name}: {what} in a README: {hit}")
    warns += check_authors(name, text, ctx["aut"], "package metadata")
    return errs, warns


def guess_archetype(repo: Path, slug: str) -> str | None:
    if re.search(r"-(raw|data)$", slug):
        return "producer"
    if (repo / "DESCRIPTION").exists():
        return "r"
    if (repo / "pyproject.toml").exists():
        return "python"
    if (repo / "package.json").exists():
        return "js"
    return None


def metadata(repo: Path, kind: str) -> tuple[str | None, str, list[str]]:
    """(package name, version, author family names) from pyproject.toml / package.json."""
    if kind == "python":
        proj = tomllib.loads((repo / "pyproject.toml").read_text(encoding="utf-8"))
        proj = proj.get("project", {})
        names = [a["name"] for a in proj.get("authors", []) if a.get("name")]
        return proj["name"], proj.get("version", "0"), [n.split()[-1] for n in names]
    if kind == "js":
        pkg = json.loads((repo / "package.json").read_text(encoding="utf-8"))
        author = pkg.get("author") or ""
        author = author.get("name", "") if isinstance(author, dict) else author
        author = re.sub(r"\s*[<(].*", "", author)
        return pkg["name"], pkg.get("version", "0"), author.split()[-1:]
    return None, "0", []


def workspace_members(repo: Path) -> dict[str, str]:
    """{package name: version} of the public packages/* of a private workspace root."""
    root = json.loads((repo / "package.json").read_text(encoding="utf-8"))
    if not root.get("private"):
        return {}
    pkgs = [
        json.loads(f.read_text(encoding="utf-8"))
        for f in sorted(repo.glob("packages/*/package.json"))
    ]
    return {p["name"]: p.get("version", "0") for p in pkgs if not p.get("private")}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo-dir", required=True, type=Path)
    ap.add_argument("--slug", required=True)
    ap.add_argument("--archetype", choices=sorted(BODY))
    ap.add_argument("--title", help="H1 name; default: the repo name")
    a = ap.parse_args()
    kind = a.archetype or guess_archetype(a.repo_dir, a.slug)
    if kind == "r":
        ap.error("this is an R package: use check_r_readme.py")
    if kind is None:
        ap.error("cannot tell the archetype: pass --archetype")
    repo_name = a.slug.split("/")[1]
    pkg, version, aut = metadata(a.repo_dir, kind)
    members = workspace_members(a.repo_dir) if kind == "js" else {}
    if members:  # the least mature package sets the lifecycle
        version = min(members.values(), key=lambda v: int(v.split(".")[0]))
    folder = a.repo_dir / ".github" / "workflows"
    files = sorted(folder.glob("*.y*ml")) if folder.exists() else []
    registry = {
        "python": f"https://pypi.org/pypi/{pkg}/json",
        "js": f"https://registry.npmjs.org/{pkg}",
    }.get(kind)
    ctx = {
        "archetype": kind,
        "slug": a.slug,
        "title": a.title or (pkg if kind == "js" else repo_name),
        "pkg": pkg,
        "version": version,
        "major": int((re.match(r"\d+", version) or [0])[0]),
        "aut": aut,
        "members": list(members),
        "registry": any_ok(f"https://registry.npmjs.org/{m}" for m in members)
        if members
        else http_ok(registry)
        if registry
        else False,
        "workflows": [f.name for f in files],
        "coverage": any(
            re.search(r"codecov|coverage", f.read_text(encoding="utf-8"), re.I)
            for f in files
        ),
        "cheatsheet": any_ok(
            f"https://sportsdataverse.org/cheatsheets/{n}.pdf"
            for n in sorted({repo_name, *([pkg] if pkg else [])})
        ),
        "coc": has_coc(a.repo_dir),
        "public": http_ok(f"https://github.com/{a.slug}"),
        "license": any(a.repo_dir.glob("LICEN[CS]E*")),
    }
    print("backing:", ctx)
    readme = a.repo_dir / "README.md"
    if not readme.exists():
        print("ERROR README.md: missing\nFAIL (1 errors)")
        return 1
    errs, warns = check_text("README.md", readme.read_text(encoding="utf-8"), ctx)
    for w in warns:
        print("WARN ", w)
    for e in errs:
        print("ERROR", e)
    print("PASS" if not errs else f"FAIL ({len(errs)} errors)")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
