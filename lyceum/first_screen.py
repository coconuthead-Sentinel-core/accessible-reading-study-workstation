"""First-screen words — B3, B4, B6, B20, B21.

The sitting opens on one purpose. The scoreboard counts finished
activities. It does not greet the person with a contest.

Pseudocode
    purpose heading is one job: state your purpose
    the edit prompt does not demand a date
    score line is "{done} of {total} done"
    the measures button is named for the window it opens
    a chip shows the whole activity
    an open chip says "Mark done"; a finished chip says "Done today"
"""
from __future__ import annotations


def purpose_heading() -> str:
    return "STATE YOUR PURPOSE"


def purpose_prompt() -> str:
    return ("State your overarching North Star — your big aim for this "
            "season (today's sitting lives in Focus). Then enter.")


def purpose_placeholder() -> str:
    return "State your purpose. Then enter."


def purpose_saved_status() -> str:
    return "Purpose saved."


def score_line(done: int, total: int) -> str:
    """A finished count. An empty board asks for activities."""
    if total <= 0:
        return "Add daily actions"
    done_n = max(0, int(done))
    total_n = max(0, int(total))
    return f"{done_n} of {total_n} done"


def measures_button() -> str:
    return "Daily actions"


def chip_text(text: str) -> str:
    """The activity sentence, uncut. A blank stays blank."""
    return (text or "").strip()


def chip_action(is_done: bool) -> str:
    if is_done:
        return "Done today"
    return "Mark done"
