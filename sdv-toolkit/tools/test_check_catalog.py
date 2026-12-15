"""Tests for check_catalog. Run: python -m unittest discover -s tools -p 'test_*.py'"""

import json
import pathlib
import tempfile
import unittest

import check_catalog


def build(root: pathlib.Path, skills, agents, catalog, plugin_version="1.2.3") -> None:
    """Create a fake toolkit tree plus a catalog.json and plugin.json.

    The catalog gets plugin_version unless it already names its own version.
    """
    catalog = {"version": plugin_version, **catalog}
    (root / ".claude-plugin").mkdir(parents=True, exist_ok=True)
    (root / ".claude-plugin" / "plugin.json").write_text(
        json.dumps({"name": "sdv-toolkit", "version": plugin_version}),
        encoding="utf-8",
    )
    for name in skills:
        d = root / "skills" / name
        d.mkdir(parents=True)
        (d / "SKILL.md").write_text(
            "---\nname: %s\ndescription: Use when testing.\n---\n" % name,
            encoding="utf-8",
        )
    (root / "agents").mkdir(parents=True, exist_ok=True)
    for name in agents:
        (root / "agents" / (name + ".md")).write_text(
            "---\nname: %s\ndescription: Use when testing.\n---\n" % name,
            encoding="utf-8",
        )
    (root / "catalog.json").write_text(json.dumps(catalog), encoding="utf-8")


def entry(name, kind):
    return {"name": name, "kind": kind, "purpose": "p", "archetypes": ["sdv-py"]}


class CatalogVersionTest(unittest.TestCase):
    """catalog.json's version follows .claude-plugin/plugin.json's."""

    def problems(self, catalog, plugin_version="1.2.3", plugin_json=True):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            build(root, [], [], catalog, plugin_version)
            if not plugin_json:
                (root / ".claude-plugin" / "plugin.json").unlink()
            return check_catalog.check(root)

    def test_matching_versions_pass(self):
        self.assertEqual(self.problems({"entries": []}), [])

    def test_lagging_catalog_version_fails(self):
        problems = self.problems({"version": "0.11.0", "entries": []}, "0.31.1")
        self.assertTrue(
            any("'0.11.0'" in p and "'0.31.1'" in p for p in problems), problems
        )

    def test_plugin_json_that_is_not_an_object_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            build(root, [], [], {"entries": []})
            (root / ".claude-plugin" / "plugin.json").write_text("[]", encoding="utf-8")
            problems = check_catalog.check(root)
        self.assertTrue(
            any("plugin.json version None" in p for p in problems), problems
        )

    def test_null_catalog_version_fails(self):
        problems = self.problems({"version": None, "entries": []})
        self.assertTrue(
            any("catalog.json version None" in p for p in problems), problems
        )

    def test_neither_file_naming_a_version_fails(self):
        problems = self.problems({"version": None, "entries": []}, plugin_version=None)
        self.assertTrue(any("version None" in p for p in problems), problems)

    def test_equal_versions_that_are_not_x_y_z_fail(self):
        for bad in ("latest", "1.2", "v1.2.3", "1.2.3-rc1", 123):
            problems = self.problems({"entries": []}, plugin_version=bad)
            self.assertTrue(any("is not X.Y.Z" in p for p in problems), (bad, problems))

    def test_plugin_json_that_is_not_utf8_is_a_problem_not_a_crash(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            build(root, [], [], {"entries": []})
            (root / ".claude-plugin" / "plugin.json").write_bytes(
                b'{"version": "\xff"}'
            )
            problems = check_catalog.check(root)
        self.assertTrue(
            any("cannot read the plugin version" in p for p in problems), problems
        )

    def test_catalog_json_that_is_not_utf8_is_a_problem_not_a_crash(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            build(root, [], [], {"entries": []})
            (root / "catalog.json").write_bytes(b'{"version": "\xff"}')
            problems = check_catalog.check(root)
        self.assertTrue(
            any("cannot read catalog.json as UTF-8 JSON" in p for p in problems),
            problems,
        )

    def test_catalog_json_that_is_not_an_object_is_a_problem_not_a_crash(self):
        for doc in ("[]", '"x"', "1"):
            with tempfile.TemporaryDirectory() as tmp:
                root = pathlib.Path(tmp)
                build(root, [], [], {"entries": []})
                (root / "catalog.json").write_text(doc, encoding="utf-8")
                problems = check_catalog.check(root)
            self.assertEqual(problems, ["catalog.json is not a JSON object"], doc)

    def test_malformed_entries_are_problems_not_crashes(self):
        cases = [
            (None, 'catalog.json "entries" is not a list'),
            (5, 'catalog.json "entries" is not a list'),
            ({"a": 1}, 'catalog.json "entries" is not a list'),
            (["x"], "entry 0 is not a JSON object"),
            ([{"name": ["a"], "kind": "skill"}], "entry 0: name ['a'] is not a string"),
        ]
        for entries, expected in cases:
            problems = self.problems({"entries": entries})
            self.assertIn(expected, problems, entries)

    def test_a_bad_name_still_gets_its_field_checks(self):
        for name in (["a"], {"a": 1}, 5):
            problems = self.problems({"entries": [{"name": name, "kind": "loop"}]})
            self.assertIn("entry 0: name %r is not a string" % (name,), problems)
            self.assertTrue(any("missing required field 'purpose'" in p for p in problems), problems)

    def test_a_null_name_is_a_missing_field_not_a_type_error(self):
        problems = self.problems({"entries": [{"name": None, "kind": "skill"}]})
        self.assertTrue(any("missing required field 'name'" in p for p in problems), problems)
        self.assertFalse(any("is not a string" in p for p in problems), problems)

    def test_unreadable_catalog_json_is_a_problem_not_a_crash(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            build(root, [], [], {"entries": []})
            (root / "catalog.json").unlink()
            (root / "catalog.json").mkdir()
            problems = check_catalog.check(root)
        self.assertTrue(
            any("cannot read catalog.json" in p for p in problems), problems
        )

    def test_non_ascii_digits_are_not_x_y_z(self):
        problems = self.problems({"entries": []}, plugin_version="١.٢.٣")
        self.assertTrue(any("is not X.Y.Z" in p for p in problems), problems)

    def test_missing_plugin_json_fails(self):
        problems = self.problems({"entries": []}, plugin_json=False)
        self.assertTrue(any("plugin.json" in p for p in problems), problems)

    def test_the_shipped_tree_is_in_step(self):
        root = pathlib.Path(__file__).resolve().parent.parent
        catalog = json.loads((root / "catalog.json").read_text(encoding="utf-8"))
        plugin = json.loads(
            (root / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")
        )
        self.assertEqual(catalog["version"], plugin["version"])


class CheckCatalogTest(unittest.TestCase):
    def test_matching_tree_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            build(
                root,
                ["sdv-ship"],
                ["sdv-python-reviewer"],
                {
                    "entries": [
                        entry("sdv-ship", "skill"),
                        entry("sdv-python-reviewer", "agent"),
                    ]
                },
            )
            self.assertEqual(check_catalog.check(root), [])

    def test_skill_on_disk_missing_from_catalog_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            build(
                root,
                ["sdv-ship", "sdv-port"],
                [],
                {"entries": [entry("sdv-ship", "skill")]},
            )
            problems = check_catalog.check(root)
            self.assertTrue(any("sdv-port" in p for p in problems), problems)

    def test_catalog_row_with_no_directory_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            build(
                root,
                ["sdv-ship"],
                [],
                {"entries": [entry("sdv-ship", "skill"), entry("sdv-ghost", "skill")]},
            )
            problems = check_catalog.check(root)
            self.assertTrue(any("sdv-ghost" in p for p in problems), problems)

    def test_entry_missing_required_field_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            build(
                root,
                ["sdv-ship"],
                [],
                {"entries": [{"name": "sdv-ship", "kind": "skill"}]},
            )
            problems = check_catalog.check(root)
            self.assertTrue(any("purpose" in p for p in problems), problems)

    def test_agent_mismatch_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            build(root, [], ["sdv-python-reviewer"], {"entries": []})
            problems = check_catalog.check(root)
            self.assertTrue(any("sdv-python-reviewer" in p for p in problems), problems)


GOOD = {
    "plain": "---\nname: s\ndescription: Use when testing.\n---\nbody\n",
    "folded": "---\nname: s\ndescription: >-\n  Phases: (1) one, #2 two\n---\n",
    "quoted": '---\nname: s\ndescription: "Phases: (1) one"\n---\n',
    "nested": "---\nname: s\ndescription: d\nmetadata:\n  author: x\nallowed-tools:\n  - Read\n---\n",
    "url": "---\nname: s\ndescription: see https://example.com/a\n---\n",
    "bom": chr(0xFEFF) + "---\nname: s\ndescription: d\n---\n",
    "comment-line": "---\n# a comment\nname: s\ndescription: d\n---\n",
    "crlf": "---\r\nname: s\r\ndescription: d\r\n---\r\n",
    # block-scalar lines that open with '#' are content, not comments
    "folded-hash-line": "---\nname: s\ndescription: >-\n  #1 rule\n  text\n---\n",
    "literal-heading": "---\nname: s\ndescription: |\n  # Heading\n  text\n---\n",
    "folded-blank-first": "---\nname: s\ndescription: >-\n\n  text\n---\n",
    "multiline-plain": "---\nname: s\ndescription: first line\n  second line\n---\n",
    "quoted-then-comment": '---\nname: s\ndescription: "d" # c\n---\n',
}
# label: (text, needle on the stdlib path, needle on the PyYAML path)
BAD = {
    "colon": (
        "---\nname: s\ndescription: Phases: (1) one\n---\n",
        "unquoted",
        "not valid YAML",
    ),
    "hash": ("---\nname: s\ndescription: Use it #now\n---\n", "' #'", "' #'"),
    "continuation-hash": (
        "---\nname: s\ndescription: first\n  second #x\n---\n",
        "' #'",
        "' #'",
    ),
    "continuation-colon": (
        "---\nname: s\ndescription: first line\n  second: line\n---\n",
        "': '",
        "not valid YAML",
    ),
    "tab-indent": ("---\nname: s\ndescription: a\n\tb\n---\n", "tab", "not valid YAML"),
    "tab-after-colon": (
        "---\nname: s\ndescription:\td\n---\n",
        "space after ':'",
        "not valid YAML",
    ),
    "no-space": (
        "---\nname: s\ndescription:value\n---\n",
        "space after ':'",
        "not valid YAML",
    ),
    "no-fm": ("name: s\n", "does not open", "does not open"),
    "unclosed": ("---\nname: s\ndescription: d\n", "no closing", "no closing"),
    "wrong-name": (
        "---\nname: t\ndescription: d\n---\n",
        "does not match",
        "does not match",
    ),
    "no-desc": ("---\nname: s\n---\n", "no description", "no description"),
}
# YAML errors the stdlib subset misses (documented in _subset_values); PyYAML must catch them.
SUBSET_GAPS = {
    "trailing-colon": "---\nname: s\ndescription: Use when this:\n---\n",
    "star": "---\nname: s\ndescription: *bold* text\n---\n",
    "at": "---\nname: s\ndescription: @user text\n---\n",
    "backtick": "---\nname: s\ndescription: `code` text\n---\n",
    "quoted-then-text": '---\nname: s\ndescription: "a" b\n---\n',
}


def _yaml():
    try:
        import yaml

        return yaml
    except ImportError:
        return None


def _paths():
    """Both code paths: the stdlib subset always, PyYAML when installed (CI)."""
    return [False] + ([True] if _yaml() else [])


def _independent_ok(yaml, name, text):
    """Oracle written apart from check_catalog: a closed --- block that PyYAML
    parses, with the right name and a description, where every plain string value
    reads back whole (a value cut at ' #' reads back shorter than its raw text)."""
    norm = text.lstrip(chr(0xFEFF)).replace("\r\n", "\n")
    if not norm.startswith("---\n") or "\n---" not in norm[3:]:
        return False
    fm = norm[4:].split("\n---", 1)[0]
    try:
        data = yaml.safe_load(fm)
    except yaml.YAMLError:
        return False
    if not (
        isinstance(data, dict) and data.get("name") == name and data.get("description")
    ):
        return False
    lines = fm.splitlines()
    for i, line in enumerate(lines):
        key, sep, raw = line.partition(": ")
        opener = raw[:1] in ("|", ">", "'", '"', "[", "{")
        top = sep and line[:1] not in (" ", "#", "-")
        if not top or opener or not isinstance(data.get(key), str):
            continue
        # a plain value, maybe continued on indented lines: YAML joins the lines
        # with single spaces, so the parsed value must equal the joined raw text
        parts = [raw.strip()]
        for nxt in lines[i + 1 :]:
            if not nxt.startswith(" "):
                break
            parts.append(nxt.strip())
        if data[key] != " ".join(parts):
            return False
    return True


class FrontmatterTest(unittest.TestCase):
    def test_good_front_matter_passes(self):
        for use_yaml in _paths():
            for label, text in GOOD.items():
                with self.subTest(label, use_yaml=use_yaml):
                    self.assertEqual(
                        check_catalog.frontmatter_problems(
                            "s", text, use_yaml=use_yaml
                        ),
                        [],
                    )

    def test_bad_front_matter_is_named(self):
        for use_yaml in _paths():
            for label, (text, subset_needle, yaml_needle) in BAD.items():
                needle = yaml_needle if use_yaml else subset_needle
                with self.subTest(label, use_yaml=use_yaml):
                    problems = check_catalog.frontmatter_problems(
                        "s", text, use_yaml=use_yaml
                    )
                    self.assertTrue(any(needle in p for p in problems), problems)

    def test_pyyaml_path_rejects_subset_gaps(self):
        if not _yaml():
            self.skipTest("PyYAML not installed")
        for label, text in SUBSET_GAPS.items():
            with self.subTest(label):
                problems = check_catalog.frontmatter_problems("s", text, use_yaml=True)
                self.assertTrue(any("not valid YAML" in p for p in problems), problems)

    def test_check_reports_a_broken_skill(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            build(root, ["sdv-ship"], [], {"entries": [entry("sdv-ship", "skill")]})
            (root / "skills" / "sdv-ship" / "SKILL.md").write_text(
                "---\nname: sdv-ship\ndescription: Phases: (1) x\n---\n",
                encoding="utf-8",
            )
            problems = check_catalog.check(root)
            self.assertTrue(
                any(p.startswith("skill 'sdv-ship':") for p in problems), problems
            )

    def test_check_reports_a_broken_agent(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            build(
                root,
                [],
                ["sdv-r-reviewer"],
                {"entries": [entry("sdv-r-reviewer", "agent")]},
            )
            (root / "agents" / "sdv-r-reviewer.md").write_text(
                "---\nname: sdv-r-reviewer\ndescription: Lenses: roxygen\n---\n",
                encoding="utf-8",
            )
            problems = check_catalog.check(root)
            self.assertTrue(
                any(p.startswith("agent 'sdv-r-reviewer':") for p in problems), problems
            )

    def test_both_paths_agree_with_independent_oracle(self):
        """Both paths reach the oracle's verdict on every GOOD/BAD case and every real
        skill and agent, so a bare-python run (release.py) matches CI. CI installs
        PyYAML, so this is not skipped there."""
        yaml = _yaml()
        if not yaml:
            self.skipTest("PyYAML not installed")
        root = pathlib.Path(__file__).resolve().parent.parent
        real = {
            f.parent.name: f.read_text(encoding="utf-8")
            for f in root.glob("skills/*/SKILL.md")
        }
        real.update(
            {f.stem: f.read_text(encoding="utf-8") for f in root.glob("agents/*.md")}
        )
        self.assertGreaterEqual(len(real), 35)
        cases = [("s", t) for t in GOOD.values()] + [("s", v[0]) for v in BAD.values()]
        for name, text in cases + list(real.items()):
            want = _independent_ok(yaml, name, text)
            for use_yaml in (False, True):
                with self.subTest(name, use_yaml=use_yaml, text=text[:40]):
                    got = (
                        check_catalog.frontmatter_problems(
                            name, text, use_yaml=use_yaml
                        )
                        == []
                    )
                    self.assertEqual(got, want)


CONTRACT = {
    "done_when": "the gate prints OUTSIDE findings: 0",
    "evidence": ["gate table", "verify table"],
    "budget": {"max_iterations": 4, "time_budget": "24h"},
    "halt_when": ["any OUTSIDE finding"],
    "hand_back": "pass number, table, next step",
    "state": "<notes-repo>/ledgers/<slug>/progress.md",
}
LOOP_SECTION = (
    "## Completion contract\n\n"
    "- **done_when**: gate clean\n"
    "- **evidence**: tables\n"
    "- **budget**: 4 passes or 24h\n"
    "- **halt_when**: OUTSIDE\n"
    "- **hand_back**: the table\n"
    "- **state**: `<notes-repo>/ledgers/x/progress.md`\n\n"
    "## Next\n"
)


class LoopContractTest(unittest.TestCase):
    def run_check(self, contract=CONTRACT, section=LOOP_SECTION, kind="loop"):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            row = entry("sdv-loopy", kind)
            if contract is not None:
                row["contract"] = contract
            build(root, ["sdv-loopy"], [], {"entries": [row]})
            md = root / "skills" / "sdv-loopy" / "SKILL.md"
            md.write_text(md.read_text(encoding="utf-8") + section, encoding="utf-8")
            return check_catalog.check(root)

    def with_(self, **changes):
        c = json.loads(json.dumps(CONTRACT))
        c.update(changes)
        return c

    def test_valid_loop_passes(self):
        self.assertEqual(self.run_check(), [])

    def test_the_shipped_loop_passes(self):
        # The real tree, so the example loop and its docs stay bound to the check.
        root = pathlib.Path(__file__).resolve().parent.parent
        loops = [
            e
            for e in json.loads((root / "catalog.json").read_text(encoding="utf-8"))[
                "entries"
            ]
            if e["kind"] == "loop"
        ]
        self.assertTrue(loops)
        for e in loops:
            text = (root / "skills" / e["name"] / "SKILL.md").read_text(
                encoding="utf-8"
            )
            self.assertEqual(check_catalog.contract_problems(e, text), [], e["name"])

    def test_loop_dir_needs_a_row_like_a_skill(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            build(
                root,
                [],
                [],
                {"entries": [dict(entry("sdv-gone", "loop"), contract=CONTRACT)]},
            )
            problems = check_catalog.check(root)
            self.assertTrue(any("sdv-gone" in p and "SKILL.md" in p for p in problems))

    def test_missing_contract_fails(self):
        problems = self.run_check(contract=None)
        self.assertTrue(any("no 'contract'" in p for p in problems), problems)

    def test_each_missing_field_is_named(self):
        for field in check_catalog.CONTRACT_FIELDS:
            with self.subTest(field=field):
                c = json.loads(json.dumps(CONTRACT))
                del c[field]
                problems = self.run_check(contract=c)
                want = (
                    "contract.budget needs max_iterations or time_budget"
                    if field == "budget"
                    else "contract.%s must be" % field
                )
                self.assertEqual(len(problems), 1, problems)
                self.assertIn(want, problems[0])

    def test_empty_lists_and_strings_fail(self):
        for field, value in (("evidence", []), ("halt_when", [""]), ("done_when", " ")):
            with self.subTest(field=field):
                problems = self.run_check(contract=self.with_(**{field: value}))
                self.assertTrue(any("contract.%s" % field in p for p in problems))

    def test_unbounded_budget_fails(self):
        problems = self.run_check(contract=self.with_(budget={}))
        self.assertTrue(any("unbounded" in p for p in problems), problems)

    def test_one_bound_is_enough(self):
        section = LOOP_SECTION.replace("4 passes or 24h", "24h")
        problems = self.run_check(
            contract=self.with_(budget={"time_budget": "24h"}), section=section
        )
        self.assertEqual(problems, [])

    def test_malformed_budget_keys_fail(self):
        for budget, want in (
            ({"max_iterations": 0, "time_budget": "24h"}, "max_iterations must be"),
            ({"max_iterations": True}, "max_iterations must be"),
            ({"max_iterations": "4"}, "max_iterations must be"),
            ({"max_iterations": 4, "time_budget": "a day"}, "time_budget must look"),
            ({"max_iterations": 4, "time_budget": "0h"}, "time_budget must look"),
            ({"max_iterations": None, "time_budget": "24h"}, "max_iterations must be"),
            ({"max_iterations": 4, "time_budget": None}, "time_budget must look"),
        ):
            with self.subTest(budget=budget):
                problems = self.run_check(contract=self.with_(budget=budget))
                self.assertTrue(any(want in p for p in problems), problems)

    def test_non_dict_inputs_report_instead_of_crashing(self):
        for contract in ("x", ["done"], self.with_(budget="4"), self.with_(state=7)):
            with self.subTest(contract=contract):
                self.assertTrue(self.run_check(contract=contract))

    def test_state_must_be_a_ledger(self):
        for state in ("in my head", "notes-repo ledgers/x/progress.md", "ledgers/x"):
            with self.subTest(state=state):
                problems = self.run_check(contract=self.with_(state=state))
                self.assertTrue(any("<notes-repo>/ledgers/" in p for p in problems))

    def test_empty_budget_bullet_fails(self):
        section = LOOP_SECTION.replace("- **budget**: 4 passes or 24h", "- **budget**:")
        problems = self.run_check(section=section)
        self.assertTrue(any("budget bullet does not say" in p for p in problems))

    def test_skill_md_without_the_section_fails(self):
        problems = self.run_check(section="## Steps\n")
        self.assertTrue(any("no '## Completion contract'" in p for p in problems))

    def test_section_missing_a_field_fails(self):
        section = LOOP_SECTION.replace("- **hand_back**: the table\n", "")
        problems = self.run_check(section=section)
        self.assertTrue(any("**hand_back**" in p for p in problems), problems)

    def test_field_after_the_section_does_not_count(self):
        section = LOOP_SECTION.replace(
            "- **state**: `<notes-repo>/ledgers/x/progress.md`\n", ""
        )
        section += "- **state**: elsewhere\n"
        problems = self.run_check(section=section)
        self.assertTrue(any("**state**" in p for p in problems), problems)

    def test_budget_drift_between_row_and_skill_md_fails(self):
        for old, new, want in (
            ("4 passes", "40 passes", "'4 pass(es)'"),
            ("4 passes or 24h", "24h", "'4 pass(es)'"),  # the clock's 4 is not a count
            ("24h", "48h", "'24h'"),
            ("24h", "24hours", "'24h'"),
        ):
            with self.subTest(new=new):
                problems = self.run_check(section=LOOP_SECTION.replace(old, new))
                self.assertTrue(any(want in p for p in problems), problems)

    def test_iteration_count_needs_its_unit(self):
        contract = self.with_(budget={"max_iterations": 4, "time_budget": "4h"})
        section = LOOP_SECTION.replace("4 passes or 24h", "4h")
        problems = self.run_check(contract=contract, section=section)
        self.assertTrue(any("'4 pass(es)'" in p for p in problems), problems)

    def test_budget_bullet_may_wrap(self):
        section = LOOP_SECTION.replace(
            "4 passes or 24h\n", "4 passes, or a\n  24h wall clock\n"
        )
        self.assertEqual(self.run_check(section=section), [])
        split = LOOP_SECTION.replace("4 passes or 24h\n", "4\n  passes or 24h\n")
        self.assertEqual(self.run_check(section=split), [])

    def test_fenced_example_is_not_the_section(self):
        fence = "```markdown\n" + LOOP_SECTION.replace("## Next\n", "") + "```\n"
        problems = self.run_check(section="## Steps\n\n" + fence)
        self.assertTrue(any("no '## Completion contract'" in p for p in problems))
        heading_in_fence = LOOP_SECTION.replace(
            "## Next\n", "```\n## not a heading\n```\n## Next\n"
        )
        self.assertEqual(self.run_check(section=heading_in_fence), [])
        # a ``` line inside a ~~~ fence does not close it
        tilde = "~~~\n```\n" + LOOP_SECTION.replace("## Next\n", "") + "~~~\n"
        problems = self.run_check(section="## Steps\n\n" + tilde)
        self.assertTrue(any("no '## Completion contract'" in p for p in problems))

    def test_contract_on_a_plain_skill_fails(self):
        problems = self.run_check(kind="skill")
        self.assertTrue(any("only a loop" in p for p in problems), problems)


if __name__ == "__main__":
    unittest.main()
