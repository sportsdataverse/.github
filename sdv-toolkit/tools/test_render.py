"""Tests for render. Run: python -m unittest discover -s tools -p 'test_*.py'"""

import unittest

import render

CATALOG = {
    "version": "0.4.0",
    "entries": [
        {
            "name": "sdv-ship",
            "kind": "skill",
            "purpose": "Land a change.",
            "archetypes": ["sdv-py"],
        },
        {
            "name": "sdv-port",
            "kind": "skill",
            "purpose": "Port between languages.",
            "archetypes": ["sdv-py"],
        },
        {
            "name": "sdv-python-reviewer",
            "kind": "agent",
            "purpose": "Python review by lens.",
            "archetypes": ["sdv-py"],
        },
    ],
}


class RenderTest(unittest.TestCase):
    def test_readme_lists_every_entry(self):
        out = render.render_readme(CATALOG)
        for name in ("sdv-ship", "sdv-port", "sdv-python-reviewer"):
            self.assertIn(name, out)

    def test_readme_separates_skills_from_agents(self):
        out = render.render_readme(CATALOG)
        self.assertIn("## Skills", out)
        self.assertIn("## Agents", out)

    def test_plugin_description_reports_true_counts(self):
        out = render.render_plugin_description(CATALOG)
        self.assertIn("2 skills", out)
        self.assertIn("1 agent", out)

    def test_marketplace_description_is_bounded(self):
        out = render.render_marketplace_description(CATALOG)
        self.assertLessEqual(len(out), 400)

    def test_counts_track_the_catalog(self):
        smaller = {"version": "0.4.0", "entries": CATALOG["entries"][:1]}
        self.assertIn("1 skill", render.render_plugin_description(smaller))

    def test_no_loops_keeps_the_two_kind_wording(self):
        # Golden strings from before loops existed: a loop-free catalog renders as it did.
        self.assertEqual(
            render.render_plugin_description(CATALOG),
            "SportsDataverse engineering toolkit -- 2 skills and 1 agent shared across "
            "the ~40 SDV repos (Python + R). A SessionStart router detects the repo "
            "archetype and emits a routing card, so conventions load on arrival instead "
            "of being recalled. Skills: /sdv-port, /sdv-ship.",
        )
        self.assertEqual(
            render.render_marketplace_description(CATALOG),
            "SportsDataverse engineering toolkit: 2 skills and 1 agent covering the ship "
            "lifecycle, R/Python porting, the raw/data producer pipeline, model spines, "
            "provider onboarding, and documentation -- with an archetype router that "
            "loads the right conventions on session start.",
        )
        self.assertNotIn("## Loops", render.render_readme(CATALOG))

    def test_one_pass_is_singular(self):
        self.assertEqual(render._budget({"budget": {"max_iterations": 1}}), "1 pass")

    def test_loops_get_their_own_table_and_count(self):
        loop = {
            "name": "sdv-loopy",
            "kind": "loop",
            "purpose": "Repeat until clean.",
            "archetypes": ["data"],
            "contract": {
                "done_when": "OUTSIDE is 0",
                "budget": {"max_iterations": 4, "time_budget": "24h"},
            },
        }
        catalog = {"version": "0.4.0", "entries": CATALOG["entries"] + [loop]}
        readme = render.render_readme(catalog)
        loops = readme.split("## Loops", 1)[1].split("## Agents", 1)[0]
        self.assertIn(
            "| `/sdv-loopy` | Repeat until clean. | OUTSIDE is 0 | 4 passes / 24h |",
            loops,
        )
        self.assertNotIn("sdv-loopy", readme.split("## Loops", 1)[0])
        desc = render.render_plugin_description(catalog)
        self.assertIn("2 skills, 1 loop and 1 agent", desc)
        self.assertIn("Loops: /sdv-loopy.", desc)
        self.assertIn("1 loop", render.render_marketplace_description(catalog))

    def test_readme_escapes_pipe_in_purpose(self):
        catalog = {
            "version": "0.4.0",
            "entries": [
                {
                    "name": "sdv-pipey",
                    "kind": "agent",
                    "purpose": "Review by lens: polars | http | docstring.",
                    "archetypes": ["sdv-py"],
                }
            ],
        }
        out = render.render_readme(catalog)
        row = next(line for line in out.splitlines() if "sdv-pipey" in line)
        self.assertIn("polars \\| http \\| docstring.", row)
        # exactly two data cells: leading/trailing "|" plus one separator "|"
        self.assertEqual(row.count("|") - row.count("\\|"), 3)


if __name__ == "__main__":
    unittest.main()
