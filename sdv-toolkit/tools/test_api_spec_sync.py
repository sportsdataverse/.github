"""Run the shell steps of .github/workflows/api-spec-sync.yml with gh and curl answered from captures.

The 404 is what `gh api repos/CFBD/cbb-api/releases/latest` printed in hoopR run 50957984550
(2026-12-22); the PyPI body is https://pypi.org/pypi/cbbd/json the same day, cut to the version.
"""

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

try:
    import yaml
except ImportError:  # CI installs it
    yaml = None

WORKFLOW = Path(__file__).resolve().parents[2] / ".github/workflows/api-spec-sync.yml"
NOT_FOUND = "gh: Not Found (HTTP 404)"
PYPI = '{"info": {"name": "cbbd", "version": "1.35.0"}}'


@unittest.skipUnless(yaml and WORKFLOW.exists(), "needs PyYAML and the .github checkout (not the dotfiles mirror)")
class UpstreamVersion(unittest.TestCase):
    def step(self, name, gh=("", "", 0), curl=("", 0), **env):
        """Run one step as Actions does (bash -e); returns (exit code, outputs, stdout, folder)."""
        steps = yaml.safe_load(WORKFLOW.read_text())["jobs"]["sync"]["steps"]
        script = next(s["run"] for s in steps if s.get("name") == name)
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(subprocess.run, ["rm", "-rf", str(tmp)])
        for tool, (out, err, code) in {"gh": gh, "curl": (curl[0], "", curl[1])}.items():
            (tmp / f"{tool}.out").write_text(out)
            (tmp / f"{tool}.err").write_text(err)
            (tmp / tool).write_text(
                f'#!/bin/sh\necho "$@" >> {tmp}/{tool}.calls\ncat {tmp}/{tool}.out\ncat {tmp}/{tool}.err >&2\nexit {code}\n'
            )
            (tmp / tool).chmod(0o755)
        output = tmp / "github_output"
        output.touch()
        run = subprocess.run(
            ["bash", "-e", "-c", script],
            cwd=tmp,
            env={
                "PATH": f"{tmp}:{os.environ['PATH']}",
                "GITHUB_OUTPUT": str(output),
                "UPSTREAM": "CFBD/cbb-api",
                "PREFIX": "cbbd",
                **env,
            },
            capture_output=True,
            text=True,
            check=False,
        )
        outputs = dict(line.split("=", 1) for line in output.read_text().splitlines())
        return run.returncode, outputs, run.stdout, tmp

    def test_a_release_is_used_when_there_is_one(self):
        code, out, _, tmp = self.step("Latest upstream version", gh=("v1.34.0\n", "", 0))
        self.assertEqual(code, 0)
        self.assertEqual((out["tag"], out["version"], out["releases"]), ("v1.34.0", "1.34.0", "true"))
        self.assertIn("https://github.com/CFBD/cbb-api/releases/tag/v1.34.0", out["link"])
        self.assertIn("api repos/CFBD/cbb-api/releases/latest", (tmp / "gh.calls").read_text())
        self.assertFalse((tmp / "curl.calls").exists())

    def test_hidden_releases_fall_back_to_the_official_client(self):
        code, out, stdout, tmp = self.step(
            "Latest upstream version", gh=('{"message":"Not Found"}', NOT_FOUND, 1), curl=(PYPI, 0)
        )
        self.assertEqual(code, 0)
        self.assertEqual((out["tag"], out["version"], out["releases"]), ("v1.35.0", "1.35.0", "false"))
        self.assertEqual(out["link"], "[cbbd 1.35.0 on PyPI](https://pypi.org/project/cbbd/1.35.0/)")
        self.assertIn("https://pypi.org/pypi/cbbd/json", (tmp / "curl.calls").read_text())
        self.assertIn("::notice::", stdout)

    def test_any_other_failure_still_fails_the_run(self):
        cases = {
            "GitHub is down": (("", "gh: HTTP 503", 1), (PYPI, 0)),
            "rate limited": (("", "gh: API rate limit exceeded (HTTP 403)", 1), (PYPI, 0)),
            "PyPI is down too": (("", NOT_FOUND, 1), ("", 22)),
            "PyPI sent no version": (("", NOT_FOUND, 1), ('{"message": "Not Found"}', 0)),
        }
        for name, (gh, curl) in cases.items():
            with self.subTest(name):
                code, out, _, _ = self.step("Latest upstream version", gh=gh, curl=curl)
                self.assertNotEqual(code, 0)
                self.assertEqual(out, {})

    def test_changelog_says_why_it_is_empty(self):
        code, _, _, tmp = self.step(
            "Upstream changelog slice", gh=("", NOT_FOUND, 1), RELEASES="false", LAST_SEEN="1.33.0", LATEST="1.35.0"
        )
        self.assertEqual(code, 0)
        text = (tmp / "changelog.md").read_text()
        self.assertIn("### Upstream changes since 1.33.0", text)
        self.assertIn("CFBD/cbb-api does not show its releases", text)


if __name__ == "__main__":
    unittest.main()
