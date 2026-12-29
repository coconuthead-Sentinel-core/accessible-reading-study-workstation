"""Daily 10 Goals — the saved lines are the reference.

The heading counts lines that are saved. It does not call a gap a
streak, and one line does not mark the day finished. A new day shows
the last saved list so the person edits it.

Pseudocode
    if today has saved text, show that
    else show the previous saved text
    heading = how many lines are filled
"""
from __future__ import annotations

GOALS_INSTRUCTION = (
    "These are your goals for today. They carry over from yesterday "
    "so you can edit them. Pick up to 10 small steps that move your "
    "goal forward. A blank line can stay blank."
)


def reference_text(today_text: str, previous_text: str) -> str:
    """Today's save wins. Otherwise the last saved list is the reference."""
    today = (today_text or "").strip()
    if today:
        return today_text or ""
    return previous_text or ""


def filled_line_count(text: str) -> int:
    return sum(1 for ln in (text or "").splitlines() if ln.strip())


def goals_heading(line_count: int) -> str:
    n = max(0, int(line_count))
    if n == 0:
        return "No lines saved yet."
    if n == 1:
        return "1 line saved."
    return f"{n} lines saved."
