#!/usr/bin/env python3
"""Assert catalog.json matches the skills/ and agents/ directories on disk.

The whole point of the catalog is that it cannot drift from the tree. This
runs in CI; a skill added without a catalog row fails the build.
"""

import json
import pathlib
import re
import sys

REQUIRED_FIELDS = ("name", "kind", "purpose", "archetypes")
VALID_KINDS = ("skill", "loop", "agent", "hook")
SKILL_KINDS = ("skill", "loop")  # both live at skills/<name>/SKILL.md
# A loop's completion contract: skills/sdv-learn/references/loop-components.md.
CONTRACT_FIELDS = ("done_when", "evidence", "budget", "halt_when", "hand_back", "state")
CONTRACT_HEADING = "## Completion contract"
_TIME_BUDGET = re.compile(r"[1-9][0-9]*[mhd]")
_LEDGER = re.compile(r"<notes-repo>/ledgers/[^/\s]+/")


def discover(root: pathlib.Path) -> tuple[set, set]:
    """Return (skill names, agent names) actually present on disk."""
    skills_dir = root / "skills"
    agents_dir = root / "agents"
    skills = (
        {
            d.name
            for d in skills_dir.iterdir()
            if d.is_dir() and (d / "SKILL.md").exists()
        }
        if skills_dir.is_dir()
        else set()
    )
    agents = {f.stem for f in agents_dir.glob("*.md")} if agents_dir.is_dir() else set()
    return skills, agents


def _scalars(node):
    """Every value scalar under a composed PyYAML node (mapping keys skipped)."""
    if hasattr(node, "value") and isinstance(node.value, list):
        for item in node.value:
            yield from _scalars(item[1] if isinstance(item, tuple) else item)
    elif node is not None:
        yield node


def _yaml_values(yaml, who: str, body: list) -> tuple:
    """Parse the front matter with PyYAML: exact, used whenever it is installed (CI)."""
    src = "\n".join(body)
    try:
        root, data = yaml.compose(src), yaml.safe_load(src)
    except yaml.YAMLError as exc:
        mark = getattr(exc, "problem_mark", None)
        what = getattr(exc, "problem", None) or str(exc).splitlines()[0]
        at = " at line %d" % (mark.line + 2) if mark else ""
        return [
            "%s: front matter is not valid YAML (%s%s); quote the value or use '>-'"
            % (who, what, at)
        ], None
    if not isinstance(data, dict):
        return ["%s: front matter is not a key: value mapping" % who], None
    problems = []
    for node in _scalars(root):
        # A '#' after a plain value on the same line starts a comment: YAML keeps
        # only the text before it. Block (| >) and quoted scalars are not affected.
        line, col = node.end_mark.line, node.end_mark.column
        if (
            node.style is None
            and line < len(body)
            and body[line][col:].lstrip().startswith("#")
        ):
            problems.append(
                "%s: line %d: ' #' after an unquoted value starts a comment, so YAML "
                "drops the rest; quote it or use '>-'" % (who, line + 2)
            )
    return problems, {k: "" if v is None else str(v) for k, v in data.items()}


def _subset_values(who: str, body: list) -> tuple:
    """Stdlib fallback: top-level scalars only."""
    # ponytail: subset, not a YAML parser, so release.py still runs on a bare python.
    # It misses e.g. a trailing ':', a value opening with * @ ` % !, and text after a
    # closing quote; CI installs PyYAML and takes the exact path instead.
    problems, values, plain = [], {}, None

    def bad(n, msg):
        problems.append("%s: line %d: %s; quote it or use '>-'" % (who, n + 2, msg))

    for i, line in enumerate(body):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line[0] in " \t":
            if line[0] == "\t":
                bad(i, "indented with a tab, which YAML does not allow")
            elif plain and (": " in line or " #" in line):
                bad(
                    i,
                    "continues unquoted %s and contains %r"
                    % (plain, ": " if ": " in line else " #"),
                )
            continue  # continuation, nested block or block-scalar content
        plain = None
        if line[0] == "-":
            continue
        key, sep, value = line.partition(":")
        key = key.strip()
        if not sep:
            problems.append(
                "%s: front-matter line %r is not 'key: value'" % (who, line[:60])
            )
            continue
        if value[:1] not in ("", " "):
            bad(i, "%s needs one space after ':', not %r" % (key, value[:1]))
            continue
        value = value.strip()
        if value[:1] in ("|", ">"):
            nxt = next((l for l in body[i + 1 :] if l.strip()), "")
            value = nxt.strip() if nxt[:1] == " " else ""
        elif value[:1] not in ("'", '"', "[", "{"):
            plain = key if value else None
            if ": " in value or " #" in value:
                bad(
                    i,
                    "%s is an unquoted value containing %r"
                    % (key, ": " if ": " in value else " #"),
                )
        values[key] = value.strip("'\"")
    return problems, values


def frontmatter_problems(
    name: str, text: str, kind: str = "skill", use_yaml=None
) -> list:
    """Problems with one SKILL.md's (or agents/<name>.md's) front matter.

    `claude plugin validate` (2.1.326) does not check skills and tolerates these
    agent errors, but a plain value holding ': ' is a YAML error ("mapping values
    are not allowed here") that other loaders reject, and a ' #' after a plain value
    silently cuts it there. use_yaml: None = PyYAML if installed, else the subset.
    """
    who = "%s %r" % (kind, name)
    lines = text.lstrip(chr(0xFEFF)).splitlines()
    if not lines or lines[0].strip() != "---":
        return ["%s: does not open with a --- front-matter block" % who]
    end = next((i for i, l in enumerate(lines[1:], 1) if l.strip() == "---"), None)
    if end is None:
        return ["%s: front matter has no closing ---" % who]
    body = lines[1:end]
    yaml = None
    if use_yaml is not False:
        try:
            import yaml
        except ImportError:
            if use_yaml:
                raise
    problems, values = (
        _yaml_values(yaml, who, body) if yaml else _subset_values(who, body)
    )
    if values is None:
        return problems
    if values.get("name", "") != name:
        problems.append(
            "%s: front-matter name %r does not match its path"
            % (who, values.get("name"))
        )
    if not values.get("description", "").strip():
        problems.append("%s: front matter has no description" % who)
    return problems


def contract_problems(entry: dict, skill_text: str) -> list:
    """Problems with a loop's completion contract: its catalog row and its SKILL.md.

    A loop without a checkable stop is the failure the kind exists to prevent, so a
    missing or empty field is an error, not a warning.
    """
    who = "loop %r" % entry.get("name")
    contract = entry.get("contract")
    if not isinstance(contract, dict):
        return ["%s: catalog row has no 'contract' object" % who]
    problems = []
    for field in CONTRACT_FIELDS:
        value = contract.get(field)
        if field == "budget":
            continue
        if field in ("evidence", "halt_when"):
            ok = (
                isinstance(value, list)
                and value
                and all(isinstance(v, str) and v.strip() for v in value)
            )
            kind = "a non-empty list of strings"
        else:
            ok = isinstance(value, str) and value.strip()
            kind = "a non-empty string"
        if not ok:
            problems.append("%s: contract.%s must be %s" % (who, field, kind))
    budget = contract.get("budget")
    budget = budget if isinstance(budget, dict) else {}
    iters, clock = budget.get("max_iterations"), budget.get("time_budget")
    iters_ok = isinstance(iters, int) and not isinstance(iters, bool) and iters >= 1
    clock_ok = isinstance(clock, str) and bool(_TIME_BUDGET.fullmatch(clock))
    if "max_iterations" in budget and not iters_ok:
        problems.append("%s: contract.budget.max_iterations must be an int >= 1" % who)
    if "time_budget" in budget and not clock_ok:
        problems.append(
            "%s: contract.budget.time_budget must look like 90m, 6h or 2d" % who
        )
    if not (iters_ok or clock_ok):
        problems.append(
            "%s: contract.budget needs max_iterations or time_budget (an unbounded "
            "loop is not a loop)" % who
        )
    state = contract.get("state")
    if isinstance(state, str) and not _LEDGER.search(state):
        problems.append(
            "%s: contract.state must name a <notes-repo>/ledgers/<slug>/ path" % who
        )

    # The SKILL.md must carry the contract where the agent running it reads it: all
    # six labels, and a budget bullet with the row's numbers. The other fields' text is
    # prose and is not compared with the row.
    lines, fenced, opener = skill_text.splitlines(), set(), None
    for i, ln in enumerate(lines):  # a fenced example is not the section
        mark = re.match(r"\s*(`{3,}|~{3,})", ln)
        if opener is None and mark:
            opener = mark.group(1)
            fenced.add(i)
        elif opener is not None:
            fenced.add(i)
            # only the same character, at least as long, closes it
            if (
                mark
                and mark.group(1)[0] == opener[0]
                and len(mark.group(1)) >= len(opener)
            ):
                opener = None
    body = [(i, ln) for i, ln in enumerate(lines) if i not in fenced]
    start = next(
        (k for k, (_, ln) in enumerate(body) if ln.strip() == CONTRACT_HEADING), None
    )
    if start is None:
        return problems + ["%s: SKILL.md has no '%s' section" % (who, CONTRACT_HEADING)]
    end = next(
        (k for k in range(start + 1, len(body)) if body[k][1].startswith("## ")),
        len(body),
    )
    section = [ln for _, ln in body[start + 1 : end]]
    for field in CONTRACT_FIELDS:
        if not any("**%s**" % field in ln for ln in section):
            problems.append(
                "%s: SKILL.md '%s' does not state **%s**"
                % (who, CONTRACT_HEADING, field)
            )
    bullet = []  # the budget bullet, including its wrapped continuation lines
    for ln in section:
        if bullet and (not ln.strip() or ln.lstrip().startswith("- ")):
            break
        if bullet or "**budget**" in ln:
            bullet.append(ln)
    bullet = " ".join(bullet)
    wanted = []
    if iters_ok:
        wanted.append(
            ("%d pass(es)" % iters, r"(?<![0-9])%d\s+(passes|pass)\b" % iters)
        )
    if clock_ok:
        wanted.append((clock, r"(?<![0-9A-Za-z])%s(?![0-9A-Za-z])" % clock))
    for label, pattern in wanted:
        if bullet and not re.search(pattern, bullet):
            problems.append(
                "%s: SKILL.md budget bullet does not say %r, as the catalog does"
                % (who, label)
            )
    return problems


_RELEASE_VERSION = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+")


def check(root: pathlib.Path) -> list:
    """Return a list of problem strings. Empty list means the catalog is bound."""
    problems = []
    catalog_path = root / "catalog.json"
    if not catalog_path.exists():
        return ["catalog.json is missing at %s" % catalog_path]

    try:
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, UnicodeDecodeError) as exc:
        return ["cannot read catalog.json as UTF-8 JSON: %s" % exc]
    if not isinstance(catalog, dict):
        return ["catalog.json is not a JSON object"]

    # catalog.json's "version" is the plugin release it describes, so it must equal
    # plugin.json's; release.py bump rewrites both.
    plugin_path = root / ".claude-plugin" / "plugin.json"
    try:
        plugin = json.loads(plugin_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, UnicodeDecodeError) as exc:
        problems.append(
            "cannot read the plugin version from %s: %s" % (plugin_path, exc)
        )
    else:
        plugin_version = plugin.get("version") if isinstance(plugin, dict) else None
        if plugin_version is None or catalog.get("version") != plugin_version:
            problems.append(
                "catalog.json version %r != .claude-plugin/plugin.json version %r "
                "(release.py bump sets both)" % (catalog.get("version"), plugin_version)
            )
        elif not (
            isinstance(plugin_version, str)
            and _RELEASE_VERSION.fullmatch(plugin_version)
        ):
            problems.append(
                "plugin.json and catalog.json version %r is not X.Y.Z "
                "(the only form release.py bump accepts)" % (plugin_version,)
            )

    raw_entries = catalog.get("entries", [])
    if not isinstance(raw_entries, list):
        return problems + ['catalog.json "entries" is not a list']
    indexed = []
    for i, entry in enumerate(raw_entries):
        if not isinstance(entry, dict):
            problems.append("entry %d is not a JSON object" % i)
        else:
            if entry.get("name") is not None and not isinstance(entry["name"], str):
                problems.append(
                    "entry %d: name %r is not a string" % (i, entry["name"])
                )
            indexed.append((i, entry))
    entries = [entry for _, entry in indexed]
    for i, entry in indexed:
        for field in REQUIRED_FIELDS:
            if not entry.get(field):
                problems.append(
                    "entry %d (%s): missing required field %r"
                    % (i, entry.get("name", "<unnamed>"), field)
                )
        kind = entry.get("kind")
        if kind and kind not in VALID_KINDS:
            problems.append(
                "entry %s: kind %r is not one of %s"
                % (entry.get("name"), kind, VALID_KINDS)
            )

    catalog_skills = {
        e["name"]
        for e in entries
        if e.get("kind") in SKILL_KINDS and isinstance(e.get("name"), str) and e["name"]
    }
    catalog_agents = {
        e["name"]
        for e in entries
        if e.get("kind") == "agent" and isinstance(e.get("name"), str) and e["name"]
    }
    disk_skills, disk_agents = discover(root)

    for name in sorted(disk_skills - catalog_skills):
        problems.append("skill %r exists on disk but has no catalog.json row" % name)
    for name in sorted(catalog_skills - disk_skills):
        problems.append(
            "catalog.json lists skill %r but skills/%s/SKILL.md does not exist"
            % (name, name)
        )
    for name in sorted(disk_skills):
        text = (root / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
        problems.extend(frontmatter_problems(name, text))
    for e in entries:
        if (
            e.get("kind") == "loop"
            and isinstance(e.get("name"), str)
            and e["name"] in disk_skills
        ):
            text = (root / "skills" / e["name"] / "SKILL.md").read_text(
                encoding="utf-8"
            )
            problems.extend(contract_problems(e, text))
        elif e.get("kind") != "loop" and "contract" in e:
            problems.append(
                "entry %s: only a loop carries a 'contract' (kind is %r)"
                % (e.get("name"), e.get("kind"))
            )
    for name in sorted(disk_agents):
        text = (root / "agents" / (name + ".md")).read_text(encoding="utf-8")
        problems.extend(frontmatter_problems(name, text, kind="agent"))
    for name in sorted(disk_agents - catalog_agents):
        problems.append("agent %r exists on disk but has no catalog.json row" % name)
    for name in sorted(catalog_agents - disk_agents):
        problems.append(
            "catalog.json lists agent %r but agents/%s.md does not exist" % (name, name)
        )

    return problems


def main(argv) -> int:
    root = (
        pathlib.Path(argv[1])
        if len(argv) > 1
        else pathlib.Path(__file__).resolve().parent.parent
    )
    problems = check(root)
    if problems:
        sys.stderr.write("catalog check FAILED (%d problem(s)):\n" % len(problems))
        for p in problems:
            sys.stderr.write("  - %s\n" % p)
        return 1
    try:
        import yaml  # noqa: F401
    except ImportError:
        # Not silent: a bare-python pass is partial; CI (PyYAML installed) is exact.
        sys.stderr.write(
            "NOTE: PyYAML not installed, so front matter was checked with the stdlib "
            "subset only (it misses e.g. a trailing ':'). CI runs the exact check; for "
            "it here: uv run --with pyyaml python tools/check_catalog.py .\n"
        )
    sys.stdout.write("catalog check OK\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
