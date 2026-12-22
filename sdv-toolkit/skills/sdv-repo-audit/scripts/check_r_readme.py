#!/usr/bin/env python3
"""Check an R package checkout's README.Rmd / README.md against the SDV README standard
(skills/sdv-conventions/references/readme.md).

Usage:
    python check_r_readme.py --repo-dir <clone> --slug owner/repo [--pending-coverage]

Backing (CRAN, R-universe, workflows, cheat sheet, CoC) is resolved live, so a badge is
required exactly when what it reports on exists. Exit 1 on any ERROR; WARN lines don't fail.
check_file() is pure given a ctx dict, so tools/test_check_r_readme.py tests it offline.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path


def http_ok(url: str) -> bool | None:
    """True on 200, False when the server says it is not there, None when we could not tell.

    A blocked host or a timeout must not read as "no backing", or the check asks for a
    correct badge to be removed.
    """
    try:
        req = urllib.request.Request(
            url, method="HEAD", headers={"User-Agent": "sdv-readme-check"}
        )
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status == 200
    except urllib.error.HTTPError as e:
        return False if e.code in (404, 410) else None
    except Exception:
        return None


def any_ok(urls) -> bool | None:
    """http_ok over several candidates: one hit wins, and unknown beats "not there"."""
    seen = [http_ok(u) for u in urls]
    return True if True in seen else None if None in seen else False


COMBINED_SHEETS = [
    "cfbplotR-cfb4th-cfbseedR"
]  # ponytail: hand list; scrape the index if it grows


def combined_sheets(pkg: str) -> list[str]:
    return [n for n in COMBINED_SHEETS if pkg in n.split("-")]


def has_coc(repo: Path) -> bool:
    return any(
        (repo / d / f).exists()
        for d in (".", ".github")
        for f in ("CODE_OF_CONDUCT.md", "CODE-OF-CONDUCT.md")
    )


def in_runiverse(pkg: str) -> bool | None:
    url = "https://sportsdataverse.r-universe.dev/api/packages"
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            return pkg in {p["Package"] for p in json.load(r)}
    except OSError:
        return None


def description(repo: Path) -> dict[str, str]:
    fields: dict[str, str] = {}
    key = None
    for line in (repo / "DESCRIPTION").read_text(encoding="utf-8").splitlines():
        if line[:1].isspace() and key:
            fields[key] += "\n" + line
        elif ":" in line:
            key, val = line.split(":", 1)
            fields[key] = val.strip()
    return fields


def aut_families(authors_r: str) -> list[str]:
    fams = []
    for call in re.findall(r"person\((.*?)\)\s*[,)]", authors_r, flags=re.S):
        if '"aut"' not in call and "'aut'" not in call:
            continue
        # family = "X", else the second positional string: person("Given", "Family", ...)
        m = re.search(r"""family\s*=\s*["']([^"']+)["']""", call)
        strs = re.findall(r"""["']([^"']*)["']""", call)
        m_val = (
            m.group(1)
            if m
            else (strs[1] if len(strs) > 1 and "@" not in strs[1] else None)
        )
        if m_val:
            fams.append(m_val)
    return fams


REQUIRED_ORDER = [
    ("Installation", r"installation"),
    ("Quick start", r"quick ?start|usage"),
    ("Documentation", r"documentation"),
    ("Companion packages", r"companion packages|plotting and related packages"),
    ("The SportsDataverse", r"the sportsdataverse"),
    ("Follow", r"follow .*sportsdataverse"),
    ("Our Authors", r"our authors"),
    ("Cheat sheet", r"cheat ?sheet"),
    ("Code of Conduct", r"code of conduct"),
    ("Citations", r"citations?"),
    ("License", r"license"),
]


COMMUNITY_BADGES = {
    "License": ("License", True),
    "Contributors": ("Contributors", True),
    "GitHub stars": ("GitHub stars", True),
    "X Follow": (r"x follow|twitter follow", True),
}


def headings(text: str) -> list[tuple[int, str]]:
    """(level, text) of every # and ## heading outside code fences."""
    in_fence = False
    heads: list[tuple[int, str]] = []
    for ln in text.splitlines():
        if ln.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = re.match(r"^(#{1,2}) (.*)$", ln)
        if m:
            heads.append((len(m.group(1)), m.group(2).strip()))
    return heads


def check_headings(
    name: str, title: str, heads: list[tuple[int, str]]
) -> tuple[list[str], list[str]]:
    """H1 title and logo, and every heading bold."""
    errs: list[str] = []
    warns: list[str] = []
    if not heads or heads[0][0] != 1 or not heads[0][1].startswith(f"**{title}**"):
        errs.append(f"{name}: first heading must be '# **{title}**'")
    elif "<img" not in heads[0][1]:
        warns.append(f"{name}: H1 has no logo image")
    elif not re.search(r"<img[^>]*\balt=", heads[0][1]):
        errs.append(
            f"{name}: H1 logo <img> has no alt text (the link has no other name)"
        )
    for lvl, h in heads:
        if not h.startswith("**"):
            errs.append(f"{name}: heading not bold: {'#' * lvl} {h[:60]}")
    return errs, warns


def h2_titles(heads: list[tuple[int, str]]) -> list[str]:
    return [
        re.sub(r"[*`]|\[([^\]]*)\]\([^)]*\)", r"\1", h).strip().lower()
        for lvl, h in heads
        if lvl == 2
    ]


def check_order(name: str, h2: list[str], want: list[tuple[str, str]]) -> list[str]:
    """Every wanted section exists, and they come in this order."""
    errs: list[str] = []
    pos = []
    for label, rx in want:
        idx = next(
            (
                i
                for i, h in enumerate(h2)
                if re.fullmatch(rx, h) or (label == "Follow" and re.match(rx, h))
            ),
            None,
        )
        if idx is None:
            errs.append(f"{name}: missing section '## **{label}**'")
        else:
            pos.append((idx, label))
    found = [label for _, label in pos]
    ordered = [label for _, label in sorted(pos)]
    if found != ordered:
        errs.append(f"{name}: sections out of order: {ordered} (want {found})")
    return errs


def badge_alts(name: str, text: str) -> tuple[list[str], list[str]]:
    """(errors, alt text of each badge in the badges block)."""
    m = re.search(r"<!-- badges: start -->(.*?)<!-- badges: end -->", text, flags=re.S)
    if not m:
        return [f"{name}: no <!-- badges: start/end --> block"], []
    block = re.sub(r"<!--.*?-->", "", m.group(1), flags=re.S)
    return [], [re.sub(r"\s+", " ", a) for a in re.findall(r"\[!\[([^\]]*)\]", block)]


def check_badges(
    name: str, alts: list[str], expect: dict[str, tuple[str, bool | None]]
) -> tuple[list[str], list[str]]:
    """`expect` maps a badge to (alt-text regex, is its backing there); None = could not tell."""
    errs: list[str] = []
    warns: list[str] = []
    for badge, (rx, needed) in expect.items():
        has = any(re.search(rx, a, flags=re.I) for a in alts)
        if needed is None:
            warns.append(f"{name}: could not check what backs the '{badge}' badge")
        elif needed and not has:
            errs.append(f"{name}: missing badge '{badge}'")
        elif not needed and has:
            errs.append(f"{name}: badge '{badge}' has no backing - remove it")
    return errs, warns


def check_lifecycle(name: str, alts: list[str], version: str, major: int) -> list[str]:
    stage = "stable" if major >= 1 else "experimental"
    if any(re.search(rf"lifecycle:? ?{stage}", a, flags=re.I) for a in alts):
        return []
    return [f"{name}: missing badge 'Lifecycle: {stage}' (version {version})"]


def check_links(name: str, text: str) -> list[str]:
    errs: list[str] = []
    if re.search(r"https?://(www\.)?twitter\.com", text):
        errs.append(f"{name}: twitter.com link(s) - use x.com")
    if re.search(r"\bon Twitter\b", text):
        errs.append(f"{name}: 'on Twitter' - use 'on X'")
    if re.search(r"github\.com/[^/\s)\"']+/[^/\s)\"']+/stargazers", text):
        errs.append(
            f"{name}: /stargazers link - link the repo root (stargazers 404s logged out)"
        )
    return errs


def check_authors(name: str, text: str, families: list[str], source: str) -> list[str]:
    auth = re.search(
        r"^## \*\*Our Authors\*\*(.*?)(?=^## |\Z)", text, flags=re.S | re.M
    )
    if not auth:
        return []
    return [
        f"{name}: {source} author '{fam}' not in Our Authors"
        for fam in families
        if fam.lower() not in auth.group(1).lower()
    ]


def check_file(path: Path, ctx: dict) -> tuple[list[str], list[str], list[str]]:
    text = path.read_text(encoding="utf-8")
    name = path.name
    pkg = ctx["pkg"]
    heads = headings(text)
    errs, warns = check_headings(name, pkg, heads)

    # section order (## only)
    h2 = h2_titles(heads)
    errs += check_order(
        name,
        h2,
        [
            (label, rx)
            for label, rx in REQUIRED_ORDER
            if not (label == "Cheat sheet" and not ctx["cheatsheet"])
            and not (label == "Code of Conduct" and not ctx["coc"])
        ],
    )
    if ctx["cheatsheet"] is False and any(re.fullmatch(r"cheat ?sheet", h) for h in h2):
        errs.append(
            f"{name}: Cheat sheet section but sportsdataverse.org/cheatsheets/{pkg}.pdf is not live"
        )
    if ctx["cheatsheet"] is None:
        warns.append(f"{name}: could not check for a cheat sheet")

    # badges
    e, alts = badge_alts(name, text)
    errs += e
    e, w = check_badges(
        name,
        alts,
        {
            "CRAN version": ("CRAN version", ctx["cran"]),
            "CRAN downloads": ("CRAN downloads", ctx["cran"]),
            "R-universe": (r"R\-universe", ctx["runiverse"]),
            "Version-Number": (r"Version\-Number", True),
            "R-CMD-check": (r"R\-CMD\-check", ctx["wf_check"]),
            # self-hosted shields endpoint badge where Codecov can't be set up (baseballr)
            "Codecov": (r"^(codecov|coverage)$", ctx["wf_cov"]),
            "pkgdown": ("pkgdown", ctx["wf_pkgdown"]),
            **COMMUNITY_BADGES,
        },
    )
    errs += e
    warns += w
    errs += check_lifecycle(name, alts, ctx["version"], ctx["major"])

    errs += check_links(name, text)

    # installation
    inst = re.search(r"^## \*\*Installation\*\*(.*?)(?=^## )", text, flags=re.S | re.M)
    if inst:
        body = inst.group(1)
        if "pak::pak(" not in body:
            errs.append(f"{name}: Installation has no pak::pak() dev install")
        if ctx["cran"] and f'install.packages("{pkg}")' not in body.replace("'", '"'):
            errs.append(f"{name}: Installation has no CRAN install line")
        if ctx["runiverse"] and "sportsdataverse.r-universe.dev" not in body:
            errs.append(f"{name}: Installation has no R-universe install line")
        if (
            "remotes::install_github(" in body
            and 'install.packages("remotes")' not in body
        ):
            errs.append(
                f"{name}: remotes::install_github() fallback without installing remotes first"
            )

    warns += check_authors(name, text, ctx["aut"], "DESCRIPTION")

    return errs, warns, [f"{'#' * l} {h}" for l, h in heads]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo-dir", required=True, type=Path)
    ap.add_argument("--slug", required=True)
    ap.add_argument(
        "--pending-coverage",
        action="store_true",
        help="test-coverage.yaml is in an open PR, so the Codecov badge is expected",
    )
    a = ap.parse_args()
    repo = a.repo_dir
    desc = description(repo)
    pkg = desc["Package"]
    version = desc.get("Version", "0")
    wf = repo / ".github" / "workflows"
    names = {p.name for p in wf.glob("*")} if wf.exists() else set()
    ctx = {
        "pkg": pkg,
        "slug": a.slug,
        "version": version,
        "major": int(re.match(r"\d+", version).group()),
        "cran": http_ok(f"https://crandb.r-pkg.org/{pkg}"),
        "runiverse": in_runiverse(pkg),
        "wf_check": bool({"R-CMD-check.yaml", "R-CMD-check.yml"} & names),
        "wf_cov": bool({"test-coverage.yaml", "test-coverage.yml"} & names)
        or a.pending_coverage,
        "wf_pkgdown": bool({"pkgdown.yaml", "pkgdown.yml"} & names),
        # the PDF may be named after the package, the repo (sportsdataverse-R.pdf), or be a
        # combined sheet naming the package (cfbplotR-cfb4th-cfbseedR.pdf)
        "cheatsheet": any_ok(
            f"https://sportsdataverse.org/cheatsheets/{n}.pdf"
            for n in {pkg, a.slug.split("/")[1], *combined_sheets(pkg)}
        ),
        "coc": has_coc(repo),
        "aut": aut_families(desc.get("Authors@R", "")),
    }
    print(
        "backing:",
        {k: v for k, v in ctx.items() if k not in ("aut",)},
        "aut:",
        ctx["aut"],
    )
    all_errs: list[str] = []
    heads_by_file = {}
    for fname in ("README.Rmd", "README.md"):
        p = repo / fname
        if not p.exists():
            all_errs.append(f"{fname}: missing")
            continue
        errs, warns, heads = check_file(p, ctx)
        heads_by_file[fname] = heads
        all_errs += errs
        for w in warns:
            print("WARN ", w)
    if (
        len(heads_by_file) == 2
        and heads_by_file["README.Rmd"] != heads_by_file["README.md"]
    ):
        all_errs.append("README.Rmd and README.md headings differ")
    for e in all_errs:
        print("ERROR", e)
    print("PASS" if not all_errs else f"FAIL ({len(all_errs)} errors)")
    return 1 if all_errs else 0


if __name__ == "__main__":
    sys.exit(main())
