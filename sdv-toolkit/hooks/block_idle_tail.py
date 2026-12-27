"""Find `<(tail -f /dev/null)`, the "wait without sleep" idiom, in code that would run.

`read -t N < <(tail -f /dev/null)` leaves one process behind on every use on Windows
Git Bash: the tail never writes, so it never learns that its reader is gone. Text that
only mentions the idiom (a quoted grep pattern, a commit message, a comment, a heredoc
that feeds a document) is not a finding.

Imported by guards.py. A heuristic, not a shell parser; it misses the idiom rather than
stop a command it cannot read. Known misses: `python -c "..."`, a command held in a
variable (`c='...'; eval "$c"`, or a Python name), and an Edit whose new Python text does
not parse on its own.
"""

import ast
import os
import re
import textwrap
import warnings

IDLE = "tail -f /dev/null"
MESSAGE = (
    "BLOCKED: `<(%s)` leaves a process behind on every use on Windows Git Bash (the tail "
    "never learns that its reader is gone), and thousands piled up in a day. To wait for "
    "something, start ONE background command (run_in_background) and let its exit notify "
    "you, or use the Monitor tool with an until-loop." % IDLE
)

HEREDOC = re.compile(
    r"(?<!<)<<-?[ \t]*\\?(['\"]?)([A-Za-z_]\w*)\1([^\n]*)\n(.*?)^[ \t]*\2[ \t\r]*$",
    re.M | re.S,
)
INERT = re.compile(  # an escape, a quoted string or a comment, whichever starts first
    r"""\\.|\$'(?:\\.|[^'\\])*'|'[^']*'|"(?:\\.|[^"\\])*"|(?<![^\s;&|()])\#[^\n]*""",
    re.S,
)
# What a double-quoted string still runs: $(...) up to three levels deep, and `...`.
SUBSTITUTION = re.compile(
    r"(?<!\\)\$\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\)|(?<!\\)`[^`]*`"
)
RUNS_NEXT_WORD = re.compile(r"(?:\b(?:ba|da|k|z)?sh\b[^;|&\n]*\s-\w*c|\beval)\s+$")
SHELL = re.compile(r"\b(?:ba|da|k|z)?sh\b")
PYTHON = re.compile(r"\bpython")
# A heredoc is a script when an interpreter with nothing but options reads it, when it is
# piped into a shell, or when it is written to a script file. Otherwise it is data.
READS_IT = r"%s[\d.]*(?:\.exe)?(?:\s+-\S*)*\s*$"
WRITES_IT = r"(?:>|\btee\b)[^|;&]*\.%s\b"
REDIRECT = re.compile(r"(?<!\d)\d*>+\s*(?:&\s*)?\S+")
PREFIX = re.compile(  # what may stand before `tail`: timeout -k 5 10, nohup, VAR=x, {
    r"(?:\S*/)?(?:timeout|nohup|exec|command|env|nice|stdbuf)(?:\.exe)?"
    r"|\{|-\S*|[A-Z\d.]+[smhd]?|\w+=\S*"
)
FOLLOW = re.compile(r"-[a-zA-Z\d]*[fF][a-zA-Z\d]*|--follow(?:=\w+)?")
# Python calls that run their first argument.
MODULES = ("subprocess", "sp", "os", "asyncio")
STARTERS = {
    *("run", "call", "check_call", "check_output", "getoutput", "getstatusoutput"),
    *("Popen", "system", "popen", "create_subprocess_shell", "create_subprocess_exec"),
}


def has_idle_tail(code):
    for body in re.findall(r"<\(([^()]*)", code):
        for part in re.split(r"[;&|\n]", REDIRECT.sub(" ", body)):
            words = part.split()
            names = [re.sub(r"^.*/|\.exe$", "", w) for w in words]
            if "tail" not in names:
                continue
            at = names.index("tail")
            if (
                all(PREFIX.fullmatch(w) for w in words[:at])
                and any(FOLLOW.fullmatch(w) for w in words[at:])
                and "/dev/null" in words[at:]
            ):
                return True
    return False


def in_shell(text):
    found = []

    def heredoc(m):
        rest, body = m.group(3), m.group(4)
        line = m.string[: m.start()].rsplit("\n", 1)[-1]
        reader = re.split(r"[;&|(]", line)[-1]

        def script(language, ext):
            return re.search(READS_IT % language.pattern, reader) or re.search(
                WRITES_IT % ext, reader + rest
            )

        if script(PYTHON, "py"):
            found.append(in_python(body))
        elif script(SHELL, "(?:ba|k|z)?sh") or re.search(r"\|.*?\b(?:ba)?sh\b", rest):
            found.append(in_shell(body))
        return rest + "\n"

    def inert(m):
        tok = m.group()
        if tok[0] == "\\":
            return " " if tok[1] == "\n" else "_"
        if tok[0] == "#":
            return ""
        body = tok[tok.index(tok[-1]) + 1 : -1]
        if tok[0] == '"':
            code = re.sub(r'\\(["\\$`])', r"\1", body)
        else:
            code = body
        if RUNS_NEXT_WORD.search(m.string, max(0, m.start() - 200), m.start()):
            found.append(in_shell(code))
        elif tok[0] == '"':
            for sub in SUBSTITUTION.findall(body):
                found.append(in_shell(sub.strip("`")))
        return body if re.fullmatch(r"[\w./=-]+", body) else "_"

    live = INERT.sub(inert, HEREDOC.sub(heredoc, text))
    return any(found) or has_idle_tail(live)


def literal(node):
    """The text of a string or f-string node, else None."""
    if isinstance(node, ast.JoinedStr):
        return "".join(literal(v) or "_" for v in node.values)
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    return None


def names_in(nodes):
    """(names of the modules, {name: starter}) as this text imports or defines them. A name
    it does not explain keeps its usual meaning: an Edit's new text rarely has the imports."""
    modules, starters = set(MODULES), {name: name for name in STARTERS}
    ours, others, methods = {}, set(), set()
    for n in nodes:
        if isinstance(n, ast.Import):
            for a in n.names:
                if a.asname and a.name in (*MODULES, "asyncio.subprocess"):
                    modules.add(a.asname)
                elif a.asname:  # import sh as sp
                    modules.discard(a.asname)
        elif isinstance(n, ast.ImportFrom):
            known = not n.level and n.module in (*MODULES, "asyncio.subprocess")
            for a in n.names:
                if known and a.name in STARTERS:
                    ours[a.asname or a.name] = a.name
                else:
                    others.add(a.asname or a.name)
        elif isinstance(n, ast.ClassDef):
            methods.update(n.body)
    for n in nodes:  # the text's own `run` is not subprocess.run, unless it calls it
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n not in methods:
            calls = (c for c in ast.walk(n) if isinstance(c, ast.Call))
            if not any(command_of(c, modules, starters) for c in calls):
                others.add(n.name)
    for name in others:
        starters.pop(name, None)
    return modules, {**starters, **ours}


def command_of(call, modules, starters):
    """The command node of subprocess.run(...), os.system(...) and the like, else None."""
    f = call.func
    if isinstance(f, ast.Attribute):
        known = isinstance(f.value, ast.Name) and f.value.id in modules
        name = f.attr if known and f.attr in STARTERS else None
    else:
        name = starters.get(getattr(f, "id", ""))
    if name is None:
        return None
    if name == "create_subprocess_exec":  # (program, *arguments), not one list
        return ast.List(elts=call.args)
    named = [k.value for k in call.keywords if k.arg in ("args", "cmd", "command")]
    return (call.args + named + [None])[0]


def in_python(text):
    """A string passed to something that runs it holds the idiom; other strings are text."""
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            nodes = list(ast.walk(ast.parse(textwrap.dedent(text))))
    except (SyntaxError, ValueError):
        return False
    modules, starters = names_in(nodes)
    for n in nodes:
        command = command_of(n, modules, starters) if isinstance(n, ast.Call) else None
        if isinstance(
            command, (ast.List, ast.Tuple)
        ):  # only the word after `bash -c` runs
            words = [literal(e) or "" for e in command.elts]
            for i in range(2, len(words)):
                if RUNS_NEXT_WORD.search(" ".join(words[:i]) + " "):
                    if in_shell(words[i]):
                        return True
        elif command is not None and in_shell(literal(command) or ""):
            return True
    return False


def in_file(path, text):
    """Text written to path. Only shell and Python scripts count."""
    ext = os.path.splitext(path)[1].lower()
    first = text.split("\n", 1)[0] if not ext and text.startswith("#!") else ""
    if ext in (".sh", ".bash", ".zsh", ".ksh") or SHELL.search(first):
        return in_shell(text)
    if ext in (".py", ".pyw") or PYTHON.search(first):
        return in_python(text)
    return False
