#!/usr/bin/env python3
"""Render the ``## Automation & status`` block of an SDV data-repo README.

WHY THIS EXISTS
---------------
A 2026-08-28 survey of all 42 ``*-raw``/``*-data`` repos found that NOT ONE shows
whether its automation is alive. The only generated block anywhere is a datasets
table. A reader cannot tell, from any README in the org, whether the pipeline ran
last night or died in March.

Everything in this block is derivable -- workflow schedules from the ``cron:``
lines, last-run from the Actions API, release tags and publish dates and asset
counts from the Releases API. Hand-maintaining it across 20 repos guarantees it
goes stale; that is what this script prevents.

THE TWO RULES THIS SCRIPT ENFORCES
----------------------------------
1. **The status block is LIVE DATA and must stay outside the ``--check`` drift
   comparison.** Every successful publish changes it. A repo that gates on it
   reddens CI on its own success. ``--check`` here therefore verifies only that
   the MARKERS exist and the block parses -- never that its contents match.

2. **An offline run must preserve the committed block or refuse -- never blank
   it.** Because of rule 1, a wipe is invisible to the drift gate: a regen
   without API access would replace real dates with em dashes, ``--check`` would
   pass, and the damaged README would commit clean. This already happened once in
   this org (an offline docs regen blanked 14 real "Last published" dates). So
   when the API is unreachable this script exits non-zero with an explanation and
   writes nothing, unless ``--keep-on-offline`` is passed, which carries the
   committed block forward verbatim.

USAGE
-----
    python render_readme_status.py --repo sportsdataverse/nfl-raw          # stdout
    python render_readme_status.py --repo <r> --readme README.md --write   # in place
    python render_readme_status.py --repo <r> --readme README.md --check   # markers only

VENDORING
---------
Source of truth is ``sdv-toolkit/tools/`` in the ``sportsdataverse/.github``
repo. Vendor it per repo (never read a sibling checkout at CI time) and record
the refresh command in the repo's CLAUDE.md, matching the convention already used
for loader-schema fixtures.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

BEGIN = "<!-- BEGIN GENERATED: status -->"
END = "<!-- END GENERATED: status -->"

#: Day-of-week numbers for rendering a cron dow field in words. Cron accepts
#: both 0 and 7 for Sunday.
_DOW = {0: "Sun", 1: "Mon", 2: "Tue", 3: "Wed", 4: "Thu", 5: "Fri", 6: "Sat", 7: "Sun"}

#: Cron also accepts three-letter day names, and GitHub Actions documents them.
_DOW_NAMES = {"sun": 0, "mon": 1, "tue": 2, "wed": 3, "thu": 4, "fri": 5, "sat": 6}

#: Full names, used when a single day is named -- "Saturdays" reads; "Sats" does not.
_DOW_FULL = {
    0: "Sunday", 1: "Monday", 2: "Tuesday", 3: "Wednesday",
    4: "Thursday", 5: "Friday", 6: "Saturday", 7: "Sunday",
}

#: Month numbers for rendering a cron month field in words.
_MONTHS = {
    1: "Jan",
    2: "Feb",
    3: "Mar",
    4: "Apr",
    5: "May",
    6: "Jun",
    7: "Jul",
    8: "Aug",
    9: "Sep",
    10: "Oct",
    11: "Nov",
    12: "Dec",
}


class OfflineError(RuntimeError):
    """The GitHub API was unreachable, so live fields cannot be refreshed."""


def gh_api(path: str) -> Any:
    """Call the GitHub REST API via the ``gh`` CLI.

    REST deliberately, not GraphQL: the GraphQL quota is metered separately and
    is routinely exhausted in this org, which takes `gh pr`/`gh release` down
    while REST still works.

    Args:
        path: API path, e.g. ``repos/<owner>/<name>/releases``.

    Returns:
        The decoded JSON body.

    Raises:
        OfflineError: When the call fails for any reason. The caller decides
            whether that is fatal; this function never fabricates a result.
    """
    proc = subprocess.run(
        ["gh", "api", path],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if proc.returncode != 0:
        raise OfflineError(f"gh api {path} failed: {proc.stderr.strip()[:200]}")
    try:
        # No --paginate anywhere here: every endpoint used returns a SINGLE
        # object (`releases/tags/<t>`, `workflows/<f>/runs?per_page=1`).
        # --paginate concatenates responses, which for objects yields `}{` --
        # unparseable, and it surfaced as a misleading "offline" error.
        return json.loads(proc.stdout.strip())
    except json.JSONDecodeError as exc:  # pragma: no cover - defensive
        raise OfflineError(f"gh api {path} returned unparseable JSON: {exc}") from exc


def describe_cron(expr: str) -> str:
    """Render a cron expression in words.

    ``0 9 * 8 *`` reads as "daily 09:00 UTC in Aug" -- which is the point. A
    schedule nobody can read is a schedule nobody audits, and the month field is
    exactly where season windows hide (a December range that stops on the 20th
    silently drops the bowls).

    Args:
        expr: A five-field cron expression.

    Returns:
        A human-readable description, or the raw expression if it does not parse.
    """
    parts = expr.split()
    if len(parts) != 5:
        return f"`{expr}`"
    minute, hour, dom, month, dow = parts

    when = f"{int(hour):02d}:{int(minute):02d} UTC" if hour.isdigit() and minute.isdigit() else f"`{expr}`"

    if month == "*":
        months = "year-round"
    else:
        nums: list[int] = []
        for piece in month.split(","):
            # Cron permits step values (`1-12/2`, `*/6`); ignoring the step
            # silently rendered "Jan-Dec" for a schedule that fires every other
            # month, which is a worse lie than printing the raw expression.
            step = 1
            if "/" in piece:
                piece, _, raw_step = piece.partition("/")
                step = int(raw_step) if raw_step.isdigit() and int(raw_step) > 0 else 1
            # int() on a malformed range (`1-foo`) raises, and this runs over
            # every workflow in the repo -- one bad schedule would abort the whole
            # render. The docstring promises the raw expression as the fallback;
            # honour it.
            try:
                if piece == "*":
                    nums.extend(range(1, 13)[::step])
                elif "-" in piece:
                    lo, hi = piece.split("-")
                    nums.extend(range(int(lo), int(hi) + 1)[::step])
                elif piece.isdigit():
                    nums.append(int(piece))
                else:
                    return f"`{expr}`"
            except (ValueError, KeyError):
                return f"`{expr}`"
        if not nums:
            return f"`{expr}`"
        # Only abbreviate to a RANGE when the set is actually contiguous. A
        # stepped schedule (`1-12/2`) rendered as "Jan-Nov" reads as every month
        # from January to November when it really fires six times, every other
        # month -- a readable lie, which is worse than the raw expression.
        nums = sorted(set(nums))
        contiguous = len(nums) > 1 and nums == list(range(nums[0], nums[-1] + 1))
        if len(nums) == 1:
            months = _MONTHS.get(nums[0], month)
        elif contiguous:
            months = f"{_MONTHS[nums[0]]}-{_MONTHS[nums[-1]]}"
        else:
            months = ", ".join(_MONTHS[n] for n in nums)

    # A dow restriction is NOT decoration: `0 14 * 9-11 6` fires on Saturdays
    # only, and rendering it "daily ... dow 6" states the opposite of the truth
    # for six of every seven days. When dom is unrestricted the dow field IS the
    # day description, so it replaces "daily" rather than trailing after it.
    dow_words = _describe_dow(dow)

    if dom != "*":
        days = f"days {dom}" if "-" in dom or "," in dom else f"day {dom}"
        # POSIX cron ORs a restricted day-of-month with a restricted day-of-week
        # -- `0 1 5 * 1-5` fires on the 5th AND on every weekday, not only on a
        # 5th that falls on a weekday. Rendering it as a comma-joined qualifier
        # read as an intersection, which understates how often the job runs.
        if dow_words is not None:
            days = f"{days} or {dow_words}"
        tail = ""
    else:
        days = "daily" if dow_words is None else dow_words
        tail = ""
    where = "" if months == "year-round" else f" in {months}"
    return f"{days} {when}{where}{tail}"


def _describe_dow(dow: str) -> str | None:
    """Render a cron day-of-week field in words, or ``None`` when unrestricted.

    Args:
        dow: The fifth cron field.

    Returns:
        A phrase such as ``"Saturdays"`` or ``"weekdays"``, ``None`` when the
        field is ``*`` (no restriction), or ``"dow <raw>"`` when it does not
        parse -- never a guess.
    """
    if dow in ("*", "?"):
        return None

    nums: list[int] = []
    for piece in dow.split(","):
        step = 1
        if "/" in piece:
            piece, _, raw_step = piece.partition("/")
            if not (raw_step.isdigit() and int(raw_step) > 0):
                return f"dow {dow}"
            step = int(raw_step)
        piece = piece.strip().lower()
        try:
            if piece in ("*", ""):
                lo, hi = 0, 6
            elif "-" in piece:
                raw_lo, _, raw_hi = piece.partition("-")
                lo, hi = _dow_num(raw_lo), _dow_num(raw_hi)
            else:
                lo = hi = _dow_num(piece)
        except KeyError:
            return f"dow {dow}"
        if lo > hi:
            # A wrapping range (`fri-mon`) is legal in some crons but ambiguous
            # to render; the raw field is honest and short.
            return f"dow {dow}"
        nums.extend(range(lo, hi + 1)[::step])

    # Every value must be in range BEFORE any lookup. Filtering invalid values
    # while still indexing the unfiltered first one turned `8,6` into a KeyError
    # instead of the documented fallback. 7 and 0 both mean Sunday, so fold
    # before comparing and `6,7` and `6,0` become the same set.
    if not nums or any(n not in _DOW for n in nums):
        return f"dow {dow}"
    days = sorted({0 if n == 7 else n for n in nums})

    if days == [1, 2, 3, 4, 5]:
        return "weekdays"
    if days == [0, 6]:
        return "weekends"
    if len(days) == 1:
        return f"{_DOW_FULL[days[0]]}s"  # "Saturdays", not "Sats"
    if len(days) == 7:
        return None
    return "/".join(_DOW[n] for n in days)


def _dow_num(token: str) -> int:
    """Resolve one day-of-week token (``"6"`` or ``"sat"``) to its number.

    Args:
        token: A single cron day-of-week value.

    Returns:
        The day number, 0-7.

    Raises:
        KeyError: When the token is neither a number nor a known day name. The
            caller turns that into the raw-field fallback.
    """
    token = token.strip().lower()
    if token.isdigit():
        return int(token)
    return _DOW_NAMES[token[:3]]


def _describe_triggers(text: str) -> str:
    """Name the triggers a workflow actually declares.

    This used to return a hardcoded ``"on push / PR / dispatch"`` for every
    cron-less workflow, which asserted three triggers regardless of what the file
    said. Several repos have push-only workflows that the README then documented
    as PR-triggered -- a reader debugging "why didn't this run on my PR" was sent
    the wrong way by generated text.

    Args:
        text: Raw workflow YAML.

    Returns:
        A phrase such as ``"on push / dispatch"``, or a bare ``"on demand"`` when
        no recognised trigger is declared.
    """
    labels = {
        "push": "push",
        "pull_request": "PR",
        "pull_request_target": "PR target",
        "workflow_dispatch": "dispatch",
        "repository_dispatch": "repo dispatch",
        "workflow_call": "call",
        "release": "release",
        "issues": "issues",
        "issue_comment": "issue comment",
        "schedule": "schedule",
    }
    # An unrecognised event is still a real trigger; naming it beats dropping it
    # and reporting a workflow as narrower than it is.
    found = [labels.get(e, e.replace("_", " ")) for e in _on_events(text)]
    return "on " + " / ".join(found) if found else "on demand"


def _on_events(text: str) -> list[str]:
    """Enumerate the events declared by a workflow's top-level ``on``.

    Scoping to the ``on`` block matters in both directions: a job named ``push``
    would otherwise be counted as a push trigger, and a workflow written
    ``on: [push, fork]`` or ``on: push`` would report no triggers at all.

    ``on`` is quoted in some repos because YAML 1.1 reads a bare ``on`` as the
    boolean true, so both spellings are accepted.

    Args:
        text: Raw workflow YAML.

    Returns:
        Event names in declaration order.
    """
    quotes = "'\""
    m = re.search(r"^['\"]?on['\"]?:(.*)$", text, re.M)
    if not m:
        return []
    inline = m.group(1).split("#", 1)[0].strip()
    if inline.startswith("[") and inline.endswith("]"):
        return [e.strip().strip(quotes) for e in inline[1:-1].split(",") if e.strip()]
    if inline:
        return [inline.strip(quotes)]

    # Block form. Take the indent from the first child line rather than assuming
    # two spaces, then stop at the first line indented less than that.
    events: list[str] = []
    indent = None
    for line in text[m.end() :].splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        cur = len(line) - len(line.lstrip())
        if indent is None:
            if cur == 0:
                break
            indent = cur
        if cur < indent:
            break
        if cur > indent:
            continue  # a nested key such as `paths:` under `push:`
        token = line.strip().lstrip("- ").split(":", 1)[0].strip().strip(quotes)
        if token:
            events.append(token)
    return events


def workflow_rows(repo: str, wf_dir: Path) -> list[str]:
    """One table row per workflow: badge, schedule in words, last run.

    Reads schedules from the local workflow files rather than the API, because
    the ``cron:`` line is the authority on intent; the API only knows what fired.

    Args:
        repo: ``owner/name``.
        wf_dir: Path to ``.github/workflows``.

    Returns:
        Rendered markdown table rows.
    """
    rows: list[str] = []
    for wf in sorted(wf_dir.glob("*.yml")) + sorted(wf_dir.glob("*.yaml")):
        text = wf.read_text(encoding="utf-8")
        crons = re.findall(r"^\s*-\s*cron:\s*['\"]?([^'\"#\n]+)", text, re.M)
        schedule = "; ".join(describe_cron(c.strip()) for c in crons) if crons else _describe_triggers(text)

        badge = f"[![{wf.name}](https://github.com/{repo}/actions/workflows/{wf.name}/badge.svg)](https://github.com/{repo}/actions/workflows/{wf.name})"
        try:
            runs = gh_api(f"repos/{repo}/actions/workflows/{wf.name}/runs?per_page=1")
            items = runs.get("workflow_runs", []) if isinstance(runs, dict) else []
            last = items[0]["updated_at"][:10] if items else "never run"
        except OfflineError:
            raise
        rows.append(f"| {badge} | {schedule} | {last} |")
    return rows


def release_rows(release_repo: str, tags: list[str]) -> list[str]:
    """One row per release tag: asset count, total size, last publish.

    Asset count is not decoration. A badge proves a workflow RAN; only the asset
    count proves it PUBLISHED. The "GREEN job that published nothing" failure
    mode is precisely what a badge alone hides.

    Args:
        release_repo: ``owner/name`` hosting the releases.
        tags: Release tags this repo is responsible for.

    Returns:
        Rendered markdown table rows.
    """
    rows: list[str] = []
    for tag in tags:
        try:
            rel = gh_api(f"repos/{release_repo}/releases/tags/{tag}")
        except OfflineError as exc:
            # A tag that does not exist is a FACT about this repo, not an outage.
            # Treating it as one made a single typo abort the whole render and
            # report "offline", which is both wrong and unactionable.
            if "404" in str(exc) or "Not Found" in str(exc):
                url = f"https://github.com/{release_repo}/releases/tag/{tag}"
                rows.append(f"| [`{tag}`]({url}) | **no release** | — | — |")
                continue
            raise
        assets = rel.get("assets", []) if isinstance(rel, dict) else []
        size_mb = sum(a.get("size", 0) for a in assets) / 1048576
        # The newest ASSET timestamp, not the release's `published_at`. These tags
        # are long-lived and rolling: assets are replaced in place, so
        # `published_at` reports when the tag was first created and is wildly
        # misleading. `espn_cfb_pbp` reads 2023-05-04 by that field while its
        # assets were re-uploaded 2026-08-03 -- a three-year error on exactly the
        # number this table exists to show.
        stamps = [a.get("updated_at") or a.get("created_at") or "" for a in assets]
        newest = max((t for t in stamps if t), default="")
        # No assets means nothing was published, whatever the release says. Falling
        # back to `published_at` here would print a confident date for a tag that
        # shipped nothing -- the "GREEN job that published nothing" mode this table
        # exists to expose.
        published = newest[:10] if newest else "—"
        url = f"https://github.com/{release_repo}/releases/tag/{tag}"
        rows.append(f"| [`{tag}`]({url}) | {len(assets)} | {size_mb:,.1f} MB | {published} |")
    return rows


def render(repo: str, wf_dir: Path, release_repo: str, tags: list[str]) -> str:
    """Render the full marker-delimited status block."""
    out = [BEGIN, "", "| workflow | schedule | last run |", "|---|---|---|"]
    out += workflow_rows(repo, wf_dir) or ["| _none_ | — | — |"]
    if tags:
        out += ["", "| release tag | assets | size | last publish |", "|---|---:|---:|---|"]
        out += release_rows(release_repo, tags)
    out += ["", END]
    return "\n".join(out)


class MalformedMarkersError(RuntimeError):
    """The README carries one status marker but not its pair."""


def splice(readme: str, block: str) -> str:
    """Replace the marker block, or append it when BOTH markers are absent.

    Raises:
        MalformedMarkersError: When exactly one marker is present. Appending a
            second block there would leave an orphan marker behind, and every
            later ``committed_block`` / ``--check`` would parse the wrong span --
            corruption that compounds silently.
    """
    if (BEGIN in readme) != (END in readme):
        present, missing = (BEGIN, END) if BEGIN in readme else (END, BEGIN)
        raise MalformedMarkersError(
            f"README has {present} but not {missing}. Refusing to append a second "
            "block; fix the markers by hand first."
        )
    if BEGIN in readme and END in readme:
        head = readme[: readme.index(BEGIN)]
        tail = readme[readme.index(END) + len(END) :]
        return head + block + tail
    sep = "" if readme.endswith("\n\n") else ("\n" if readme.endswith("\n") else "\n\n")
    return f"{readme}{sep}## **Automation & status**\n\n{block}\n"


def committed_block(readme: str) -> str | None:
    """The block currently in the file, or ``None`` when the markers are absent."""
    if BEGIN in readme and END in readme:
        return readme[readme.index(BEGIN) : readme.index(END) + len(END)]
    return None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--repo", required=True, help="owner/name of the repo being documented")
    ap.add_argument("--readme", type=Path, help="README to update (omit to print to stdout)")
    ap.add_argument("--workflows", type=Path, default=Path(".github/workflows"))
    ap.add_argument("--release-repo", default="sportsdataverse/sportsdataverse-data")
    ap.add_argument("--tags", nargs="*", default=[], help="release tags this repo publishes")
    ap.add_argument("--write", action="store_true", help="write the block back into --readme")
    ap.add_argument(
        "--check",
        action="store_true",
        help="verify the markers exist and the block parses. Deliberately does NOT "
        "compare contents: this block is live data and every publish changes it.",
    )
    ap.add_argument(
        "--keep-on-offline",
        action="store_true",
        help="when the API is unreachable, carry the committed block forward instead "
        "of failing. Without this the script refuses rather than blanking it.",
    )
    args = ap.parse_args(argv)

    if args.check:
        if not args.readme:
            print("--check needs --readme", file=sys.stderr)
            return 2
        text = args.readme.read_text(encoding="utf-8")
        block = committed_block(text)
        if block is None:
            print(f"{args.readme}: missing {BEGIN} / {END} markers", file=sys.stderr)
            return 1
        # Structure, not just "contains a pipe": a block holding `| arbitrary |`
        # would otherwise pass and the gate would certify a table that is not one.
        if "| workflow | schedule | last run |" not in block:
            print(
                f"{args.readme}: status block is missing the workflow table header "
                "(| workflow | schedule | last run |)",
                file=sys.stderr,
            )
            return 1
        if "|---|" not in block.replace(" ", ""):
            print(f"{args.readme}: status block has no table delimiter row", file=sys.stderr)
            return 1
        # Only a row whose FIRST cell is an em dash indicates a wipe. The renderer
        # legitimately emits `| _none_ | — | — |` (no workflows) and
        # `| **no release** | — | — |` (tag not published yet); an "adjacent em
        # dashes" test flagged both, so --check rejected blocks this very script
        # had just produced.
        if re.search(r"^\|\s*—\s*\|", block, re.M):
            print(
                f"{args.readme}: status block looks BLANKED (em-dash placeholders). "
                "An offline regen probably wiped live values; restore from git.",
                file=sys.stderr,
            )
            return 1
        print(f"{args.readme}: status block present and parseable")
        return 0

    try:
        block = render(args.repo, args.workflows, args.release_repo, args.tags)
    except OfflineError as exc:
        if not (args.keep_on_offline and args.readme and args.readme.exists()):
            print(
                f"cannot refresh status offline: {exc}\n"
                "Refusing to write placeholders -- the drift gate excludes this block "
                "by design, so a blanked table would commit clean. Re-run with API "
                "access, or pass --keep-on-offline to carry the committed block forward.",
                file=sys.stderr,
            )
            return 1
        kept = committed_block(args.readme.read_text(encoding="utf-8"))
        if kept is None:
            print(f"--keep-on-offline: no committed block in {args.readme} to keep", file=sys.stderr)
            return 1
        print(f"offline: kept the committed status block in {args.readme}", file=sys.stderr)
        return 0

    if args.write and args.readme:
        original = args.readme.read_text(encoding="utf-8") if args.readme.exists() else ""
        try:
            spliced = splice(original, block)
        except MalformedMarkersError as exc:
            # splice() refuses a half-marked README rather than guessing where
            # the block belongs; without this the CLI answered with a traceback.
            print(f"error: {exc}", file=sys.stderr)
            return 2
        args.readme.write_text(spliced, encoding="utf-8", newline="\n")
        print(f"wrote status block to {args.readme}")
    else:
        print(block)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
