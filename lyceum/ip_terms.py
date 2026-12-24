"""Pure functional core for the `modern-hci-ux` §2.5 clean-IP gate.

§2.5 bans living-author trademarks and branded coaching phrases from UI
strings and default data. Batch 16 scrubbed several of them by hand,
shipped, and left two behind in the main file — which is exactly what
the standing law for the red-plum *cross-cutting affordance missed*
class predicts: hand-applied sweeps always miss one, and every sweep
must end with a static gate. This module is that gate's core.

Zero Tkinter, zero SQLite, zero I/O — 100% headless unit-testable.

Why AST and not a regular expression
------------------------------------
A regex over raw lines cannot tell a string from a comment, and it trips
over `"#0d9488"` because the `#` is inside a string literal. The first
hand-rolled scan of this repository produced exactly those two false
positives. Python's own parser already knows the difference, so the scan
asks the parser instead of guessing.

Pseudocode
    parse the source into a syntax tree
    for every call that puts text on screen -- .title(), a messagebox,
        a Door() display field -- and every text= keyword
        collect the literal strings it ships (f-strings: their parts)
        a banned term inside one of those is a violation

What is deliberately NOT scanned
--------------------------------
Comments, identifiers, function names and database column names. The
additive-only law in `SCOPE.md` says internal names stay put; renaming a
column is a migration, and a migration is not an IP fix. `Door()` arg 0
is the stored `treasury_doors.door` PRIMARY KEY and is skipped for the
same reason -- see `docs/foreman/BATCH17_INTAKE_AUDIT_2026-12-24.md`.
If Batch 17's approved scope decides stored keys DO change, widen
`_DOOR_DISPLAY_ARGS` and migrate the table in the same commit.
"""
from __future__ import annotations

import ast
import re
from typing import NamedTuple

#: Terms banned from shipped strings by `modern-hci-ux` §2.5, each with
#: the source it is traceable to. The note is documentation, not law --
#: the law is the skill file. Keep this list in step with §2.5.
BANNED_TERMS: tuple[tuple[str, str], ...] = (
    ("Pomodoro",              "Francesco Cirillo, registered mark"),
    ("Lead Measure",          "4DX / Franklin Covey"),
    ("Lag Measure",           "4DX / Franklin Covey"),
    ("Quadrant II",           "Franklin Covey"),
    ("Back-From-The-Future",  "branded coaching phrase"),
    ("Blue-Sky",              "branded coaching phrase"),
    ("Habit Stacker",         "James Clear / S.J. Scott"),
    ("Never Miss Twice",      "James Clear"),
    ("Latte Factor",          "David Bach, registered mark"),
    ("All Seasons",           "Tony Robbins, Money: Master the Game"),
    ("Save More Tomorrow",    "Thaler & Benartzi"),
    ("Dream Bucket",          "Tony Robbins, Money: Master the Game"),
    ("Critical Mass",         "Tony Robbins, Money: Master the Game"),
    ("Core Four",             "Tony Robbins, Money: Master the Game"),
    ("PAW",                   "Stanley & Danko, The Millionaire Next Door"),
    ("UAW",                   "Stanley & Danko, The Millionaire Next Door"),
)

#: Calls whose string arguments reach the screen.
_MESSAGEBOX_CALLS = frozenset({
    "showinfo", "showwarning", "showerror",
    "askyesno", "askokcancel", "askquestion", "askretrycancel",
})

#: `Door(key, name, group, opens)` -- indices that are DISPLAY text.
#: Index 0 is the stored primary key and is intentionally excluded.
_DOOR_DISPLAY_ARGS = (1, 3)

#: Keyword arguments whose value is shown to the user.
_TEXT_KEYWORDS = frozenset({"text", "title", "label", "message"})


def _matcher(term: str) -> re.Pattern[str]:
    """How one term is matched inside a shipped string.

    Two rules, because one rule cannot serve both kinds of term:

    * **Short acronyms** (``PAW``, ``UAW``) match case-SENSITIVELY with a
      word boundary on both sides. A case-folded substring ``paw`` also
      lives inside "spawn" and "paws", and a gate that cries wolf is a
      gate that gets switched off.
    * **Everything else** matches case-insensitively with a boundary at
      the START only, so a suffix still counts -- the app ships "Dream
      Bucket**s**", and that is the same trademark wearing a plural.
    """
    if term.isupper() and len(term) <= 4:
        return re.compile(rf"\b{re.escape(term)}\b")
    return re.compile(rf"\b{re.escape(term)}", re.IGNORECASE)


#: Compiled once; the scan runs over a 28k-line file.
_MATCHERS: tuple[tuple[str, re.Pattern[str]], ...] = tuple(
    (term, _matcher(term)) for term, _source in BANNED_TERMS
)


class Violation(NamedTuple):
    """One banned term in one shipped string."""
    filename: str
    lineno: int
    term: str
    text: str

    def describe(self) -> str:
        shown = self.text if len(self.text) <= 60 else self.text[:57] + "..."
        return f"{self.filename}:{self.lineno}  {self.term!r} in {shown!r}"


def _literal_parts(node: ast.AST) -> list[str]:
    """Every literal string this expression ships, f-strings included.

    A plain ``"Latte Factor"`` yields one part. An f-string such as
    ``f"OK Core Four -- {total}"`` yields its constant pieces, which is
    where a banned term would sit; the interpolated values are runtime
    data and cannot be checked statically.
    """
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return [node.value]
    if isinstance(node, ast.JoinedStr):
        parts: list[str] = []
        for piece in node.values:
            parts.extend(_literal_parts(piece))
        return parts
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        # "a" + "b" string concatenation
        return _literal_parts(node.left) + _literal_parts(node.right)
    return []


def _called_name(func: ast.AST) -> str:
    """The bare name of whatever is being called."""
    if isinstance(func, ast.Attribute):
        return func.attr
    if isinstance(func, ast.Name):
        return func.id
    return ""


def shipped_strings(tree: ast.AST) -> list[tuple[int, str]]:
    """Collect ``(lineno, text)`` for every string that reaches a screen."""
    found: list[tuple[int, str]] = []

    def take(node: ast.AST, lineno: int) -> None:
        for part in _literal_parts(node):
            if part.strip():
                found.append((lineno, part))

    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        name = _called_name(node.func)

        if name == "title" and isinstance(node.func, ast.Attribute):
            for arg in node.args:
                take(arg, node.lineno)
        elif name in _MESSAGEBOX_CALLS:
            for arg in node.args:
                take(arg, node.lineno)
        elif name == "Door":
            for idx in _DOOR_DISPLAY_ARGS:
                if idx < len(node.args):
                    take(node.args[idx], node.lineno)

        for kw in node.keywords:
            if kw.arg in _TEXT_KEYWORDS:
                take(kw.value, kw.lineno if hasattr(kw, "lineno") else node.lineno)

    return found


def scan_source(text: str, filename: str = "<source>") -> tuple[Violation, ...]:
    """Every §2.5 banned term in a string this source ships to the screen.

    ``text`` is Python source. Raises ``SyntaxError`` if it does not
    parse -- a gate that silently passes an unparseable file is the
    "green over thirteen skips" failure in a new costume.
    """
    tree = ast.parse(text, filename=filename)
    violations: list[Violation] = []
    for lineno, shipped in shipped_strings(tree):
        for term, pattern in _MATCHERS:
            if pattern.search(shipped):
                violations.append(Violation(filename, lineno, term, shipped))
                break          # one violation per string, named by first hit
    return tuple(violations)


def tally(violations: tuple[Violation, ...]) -> dict[tuple[str, str], int]:
    """Violations counted per ``(filename, term)`` -- the ratchet's unit."""
    counts: dict[tuple[str, str], int] = {}
    for v in violations:
        key = (v.filename, v.term)
        counts[key] = counts.get(key, 0) + 1
    return counts
