"""Find `<(tail -f /dev/null)`, the "wait without sleep" idiom, in code that would run.

`read -t N < <(tail -f /dev/null)` leaves one process behind on every use on Windows
Git Bash: the tail never writes, so it never learns that its reader is gone. Text that
only mentions the idiom (a quoted grep pattern, a commit message, a comment, a heredoc
that feeds a document) is not a finding.

Imported by guards.py. A heuristic, not a shell parser; it misses the idiom rather than
stop a command it cannot read.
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
REDIRECT = re.compile(r"\d*>+\s*(?:&\s*)?\S+")
PREFIX = re.compile(  # what may stand before `tail`: timeout -k 5 10, nohup, VAR=x, {
    r"(?:\S*/)?(?:timeout|nohup|exec|command|env|nice|stdbuf)(?:\.exe)?"
    r"|\{|-\S*|[A-Z\d.]+[smhd]?|\w+=\S*"
)
FOLLOW = re.compile(r"-[a-zA-Z\d]*[fF][a-zA-Z\d]*|--follow(?:=\w+)?")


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


def in_python(text):
    """A string literal holds the idiom, docstrings aside."""
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            nodes = list(ast.walk(ast.parse(textwrap.dedent(text))))
    except (SyntaxError, ValueError):  # an Edit fragment: every line but the comments
        return has_idle_tail(re.sub(r"(?m)(?:^|(?<=\s))#.*", "", text))
    docs = {id(n.value) for n in nodes if isinstance(n, ast.Expr)}
    return any(
        in_shell(n.value)
        for n in nodes
        if isinstance(n, ast.Constant)
        and isinstance(n.value, str)
        and id(n) not in docs
    )


def in_file(path, text):
    """Text written to path. Only shell and Python scripts count."""
    ext = os.path.splitext(path)[1].lower()
    first = text.split("\n", 1)[0] if not ext and text.startswith("#!") else ""
    if ext in (".sh", ".bash", ".zsh", ".ksh") or SHELL.search(first):
        return in_shell(text)
    if ext in (".py", ".pyw") or PYTHON.search(first):
        return in_python(text)
    return False
