"""Tests for skills/sdv-repo-audit/scripts/check_readme.py.

Run: python -m unittest discover -s tools -p 'test_*.py'

Offline: check_text() takes the backing as a ctx dict. Each archetype has one compliant
README that passes, and each rule has a change that breaks only that rule.
"""

import pathlib
import sys
import tempfile
import unittest
import urllib.error
from unittest import mock

TOOLKIT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TOOLKIT / "skills" / "sdv-repo-audit" / "scripts"))

import check_r_readme as crr  # noqa: E402
import check_readme as cr

COMMUNITY = ("License: MIT", "Contributors", "GitHub stars", "X Follow")
BADGES = {
    "python": (
        "PyPI",
        "Python",
        "Downloads",
        "Dev version",
        "tests",
        "Coverage",
        "docs",
        "Lifecycle: experimental",
    ),
    "js": (
        "npm",
        "npm downloads",
        "Node",
        "Dev version",
        "ci",
        "Coverage",
        "Lifecycle: experimental",
    ),
    "producer": ("tests", "orphan scripts"),
    "app": ("ci",),
    "service": ("ci",),
}
SECTIONS = {
    "python": ("Installation", "Quick start", "Documentation"),
    "js": ("Installation", "Quick start", "Documentation"),
    "producer": (
        "Pipeline diagrams",
        "What it produces",
        "Usage",
        "Repository layout",
        "Reports & explainers",
        "Automation & status",
        "Consumers",
        "Stage inventory",
        "Maintainer setup",
    ),
    "app": ("Features", "Stack", "Run locally", "Deploy"),
    "service": ("Architecture", "Schemas", "Run locally", "Operations", "Consumers"),
}
FOOTER = (
    "The SportsDataverse",
    "Follow the [SportsDataverse](https://x.com/SportsDataverse) on X and star this repo",
    "Our Authors",
    "Citations",
    "License",
)
BODY = {
    "Installation": "```sh\n# with pip:\npip install repox\nuv add repox\nnpm install repox\n```",
    "Pipeline diagrams": "```mermaid\ngraph LR;\n```",
    "Repository layout": "<!-- BEGIN GENERATED: layout -->\n<!-- END GENERATED: layout -->",
    "Reports & explainers": "<!-- BEGIN GENERATED: reports -->\n<!-- END GENERATED: reports -->",
    "Automation & status": "<!-- BEGIN GENERATED: status -->\n<!-- END GENERATED: status -->",
    "Our Authors": "- [Saiem Gilani](https://x.com/saiemgilani)",
}


def good(kind):
    badges = "\n".join(
        f"[![{b}](https://img.shields.io/x)](https://github.com/o/repox)"
        for b in BADGES[kind] + COMMUNITY
    )
    parts = [
        '# **repox** <a href="https://x.org"><img alt="repox logo" src="l.png"/></a>',
        f"<!-- badges: start -->\n{badges}\n<!-- badges: end -->",
    ]
    parts += [f"## **{s}**\n\n{BODY.get(s, 'Text.')}" for s in SECTIONS[kind] + FOOTER]
    return "\n\n".join(parts) + "\n"


def errors(text, kind, **ctx):
    base = {
        "archetype": kind,
        "slug": "o/repox",
        "title": "repox",
        "pkg": "repox",
        "version": "0.3.0",
        "major": 0,
        "aut": ["Gilani"],
        "registry": kind in ("python", "js"),
        "workflows": ["ci.yml", "docs-deploy.yml", "orphan_scripts.yml"]
        if kind != "js"
        else ["ci.yml"],
        "coverage": True,
        "cheatsheet": False,
        "coc": False,
        "license": True,
        "public": True,
    }
    return cr.check_text("README.md", text, {**base, **ctx})[0]


class CheckReadmeTest(unittest.TestCase):
    def test_a_compliant_readme_passes_for_every_archetype(self):
        for kind in cr.BODY:
            with self.subTest(kind):
                self.assertEqual(errors(good(kind), kind), [])

    def test_dropping_any_section_or_badge_is_reported(self):
        for kind in cr.BODY:
            for s in SECTIONS[kind] + FOOTER:
                if s in (
                    "Repository layout",
                    "Reports & explainers",
                    "Automation & status",
                ):
                    continue  # the generated markers are checked, not these headings
                with self.subTest(f"{kind}: {s}"):
                    self.assertTrue(
                        any(
                            "missing section" in e
                            for e in errors(good(kind).replace(f"## **{s}**", ""), kind)
                        )
                    )
            for b in BADGES[kind] + COMMUNITY:
                with self.subTest(f"{kind}: {b}"):
                    self.assertTrue(
                        any(
                            "missing badge" in e
                            for e in errors(
                                good(kind).replace(f"[![{b}]", "[![gone]"), kind
                            )
                        )
                    )

    def test_sections_out_of_order_fail(self):
        text = good("producer")
        text = (
            text.replace("**Usage**", "**TMP**")
            .replace("**Consumers**", "**Usage**")
            .replace("**TMP**", "**Consumers**")
        )
        self.assertTrue(any("out of order" in e for e in errors(text, "producer")))

    def test_each_generated_block_is_required(self):
        for block in cr.GENERATED:
            with self.subTest(block):
                text = good("producer").replace(f"<!-- END GENERATED: {block} -->", "")
                self.assertEqual(
                    errors(text, "producer"),
                    [f"README.md: no generated '{block}' block"],
                )

    def test_producer_needs_a_diagram(self):
        self.assertTrue(
            any(
                "mermaid" in e
                for e in errors(
                    good("producer").replace("```mermaid", "```"), "producer"
                )
            )
        )

    def test_a_badge_without_backing_fails(self):
        self.assertTrue(
            any(
                "'License' has no backing" in e
                for e in errors(good("producer"), "producer", license=False)
            )
        )
        self.assertTrue(
            any(
                "'PyPI version' has no backing" in e
                for e in errors(good("python"), "python", registry=False)
            )
        )

    def test_a_private_repo_needs_no_badge_that_cannot_render(self):
        text = good("app")
        for b in ("ci", "Contributors", "GitHub stars"):
            text = text.replace(f"[![{b}]", "[![gone]")
        self.assertEqual(errors(text, "app", public=False), [])
        self.assertEqual(len(errors(text, "app", public=True)), 3)

    def test_a_link_to_a_missing_workflow_fails(self):
        for url in (
            "https://img.shields.io/github/actions/workflow/status/o/repox/gone.yml",
            "https://github.com/o/repox/actions/workflows/gone.yml",
        ):
            self.assertTrue(
                any("gone.yml" in e for e in errors(good("app") + url, "app"))
            )
        # another repo's workflow is not ours to check
        self.assertEqual(
            errors(
                good("app") + "https://github.com/o/other/actions/workflows/gone.yml",
                "app",
            ),
            [],
        )

    def test_a_tests_badge_may_name_any_workflow_that_exists(self):
        shield = "https://img.shields.io/github/actions/workflow/status/o/repox/"
        text = good("python").replace(
            "[![tests](https://img.shields.io/x)", f"[![tests]({shield}coverage.yml)"
        )
        self.assertEqual(
            errors(text, "python", workflows=["coverage.yml", "docs-deploy.yml"]), []
        )
        # the workflow is there, but the badge does not name it
        self.assertEqual(
            errors(
                good("python"), "python", workflows=["coverage.yml", "docs-deploy.yml"]
            ),
            ["README.md: badge 'tests' has no backing - remove it"],
        )

    def test_a_monorepo_shows_each_package_and_no_version_of_its_own(self):
        text = good("js")
        for badge in ("npm", "npm downloads", "Dev version"):
            text = text.replace(
                f"[![{badge}](https://img.shields.io/x)](https://github.com/o/repox)\n",
                "",
            )
        text = text.replace("npm install repox", "npm install @o/a")
        npm = "https://img.shields.io/npm/"
        text += f"{npm}v/@o/a {npm}dm/@o/a {npm}v/@o/b {npm}dt/@o/b\n"
        members = ["@o/a", "@o/b"]
        self.assertEqual(errors(text, "js", members=members), [])
        self.assertEqual(
            errors(text.replace(f"{npm}dt/@o/b", ""), "js", members=members),
            ["README.md: no npm downloads badge for @o/b"],
        )
        self.assertEqual(
            errors(text.replace("npm install @o/a", ""), "js", members=members),
            ["README.md: no npm install line for repox"],
        )
        self.assertEqual(
            errors(text.replace("[![Node]", "[![gone]"), "js", members=members),
            ["README.md: missing badge 'Node engines'"],
        )

    def test_workspace_members_are_the_public_packages_of_a_private_root(self):
        with tempfile.TemporaryDirectory() as d:
            repo = pathlib.Path(d)
            for path, body in (
                ("package.json", '{"name": "root", "private": true}'),
                ("packages/a/package.json", '{"name": "@o/a", "version": "0.3.0"}'),
                ("packages/b/package.json", '{"name": "@o/b", "private": true}'),
            ):
                (repo / path).parent.mkdir(parents=True, exist_ok=True)
                (repo / path).write_text(body, encoding="utf-8")
            self.assertEqual(cr.workspace_members(repo), {"@o/a": "0.3.0"})
            (repo / "package.json").write_text('{"name": "one"}', encoding="utf-8")
            self.assertEqual(cr.workspace_members(repo), {})

    def test_install_lines(self):
        self.assertTrue(
            any(
                "no uv install line" in e
                for e in errors(good("python").replace("uv add repox", ""), "python")
            )
        )
        self.assertTrue(
            any(
                "no npm install line" in e
                for e in errors(good("js").replace("npm install repox", ""), "js")
            )
        )

    def test_internal_details_fail(self):
        for text in (
            "/mnt/repos/x",
            "/home/me/x",
            "C:\\Users\\me",
            "ClaudeCowork",
            "ACC-2026-0001",
            "NM-0001",
        ):
            with self.subTest(text):
                self.assertTrue(
                    any(
                        "in a README" in e
                        for e in errors(good("producer") + text, "producer")
                    )
                )

    def test_a_url_path_is_not_a_local_path(self):
        self.assertEqual(
            errors(good("producer") + "https://x.org/home/page", "producer"), []
        )

    def test_archetype_guess(self):
        with tempfile.TemporaryDirectory() as d:
            repo = pathlib.Path(d)
            self.assertIsNone(cr.guess_archetype(repo, "o/x"))
            (repo / "package.json").touch()
            self.assertEqual(cr.guess_archetype(repo, "o/x"), "js")
            (repo / "pyproject.toml").touch()
            self.assertEqual(cr.guess_archetype(repo, "o/x"), "python")
            (repo / "DESCRIPTION").touch()
            self.assertEqual(cr.guess_archetype(repo, "o/x"), "r")
            # producers carry a DESCRIPTION or pyproject too
            self.assertEqual(cr.guess_archetype(repo, "o/x-data"), "producer")


class UnknownBackingTest(unittest.TestCase):
    """A blocked host used to read as "not on CRAN", so the check asked to remove a right badge."""

    def test_unreachable_is_unknown_and_404_is_absent(self):
        gone = urllib.error.HTTPError("u", 404, "", None, None)
        for exc, want in (
            (urllib.error.URLError("blocked"), None),
            (TimeoutError(), None),
            (gone, False),
        ):
            with (
                self.subTest(repr(exc)),
                mock.patch("urllib.request.urlopen", side_effect=exc),
            ):
                self.assertIs(crr.http_ok("https://x"), want)

    def test_any_ok(self):
        for seen, want in (
            ([False, True], True),
            ([None, True], True),
            ([False, None], None),
            ([False], False),
        ):
            with (
                self.subTest(seen),
                mock.patch.object(crr, "http_ok", side_effect=seen),
            ):
                self.assertIs(crr.any_ok(seen), want)

    def test_unknown_backing_warns_and_never_fails(self):
        self.assertEqual(
            errors(good("python"), "python", registry=None, cheatsheet=None), []
        )
        errs, warns = crr.check_badges(
            "R", [], {"CRAN version": ("CRAN version", None)}
        )
        self.assertEqual((errs, len(warns)), ([], 1))


if __name__ == "__main__":
    unittest.main()
