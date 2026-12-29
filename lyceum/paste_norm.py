"""Pure functional core for single-line paste normalization & wrap sizing.

Zero Tkinter, zero SQLite, zero I/O — 100% headless unit-testable.
Fixes Batch 17 Defect #1 where pasting multi-line text into a single-line
Tkinter Entry dropped newlines without inserting spaces (gluing words like
``"fieldand"`` and ``"usingpseudocode"``).

Pseudocode
    function normalize_single_line_paste(raw):
        if raw is None: return ""
        replace CR+LF, CR, LF, TAB, U+2028, U+2029 with a space
        collapse runs of whitespace into a single space
        return stripped text

    function single_line_wrap_rows(text, chars_per_line=58, min_rows=2, max_rows=4):
        clean = normalize_single_line_paste(text)
        if not clean: return min_rows
        estimate wrapped line count from ceil(len(clean) / max(12, chars_per_line))
        clamp to [min_rows, max_rows]
"""
from __future__ import annotations

import math
import re

_BREAK_RE = re.compile(r"[\r\n\t\u2028\u2029\v\f]+")
_SPACE_RE = re.compile(r"\s+")


def normalize_single_line_paste(raw: str | None) -> str:
    """Convert multi-line pasted text into clean single-space-separated text.

    Preserves word boundaries across ``\\r\\n``, ``\\n``, ``\\r``, tabs, and
    Unicode line/paragraph separators so words never glue together when pasted
    into a primary task or single-line field.
    """
    if not raw:
        return ""
    spaced = _BREAK_RE.sub(" ", str(raw))
    return _SPACE_RE.sub(" ", spaced).strip()


def single_line_wrap_rows(
    text: str | None,
    chars_per_line: int = 58,
    min_rows: int = 2,
    max_rows: int = 4,
) -> int:
    """Compute a comfortable visible row count for a wrapping single-line field."""
    lo = max(1, int(min_rows))
    hi = max(lo, int(max_rows))
    clean = normalize_single_line_paste(text)
    if not clean:
        return lo
    cpl = max(12, int(chars_per_line))
    est = int(math.ceil(len(clean) / float(cpl)))
    return max(lo, min(hi, est))
