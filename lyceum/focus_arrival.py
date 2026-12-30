"""Focus arrival — B26 / Batch 17 (#5).

The room opens to name one carried task. The person is not yet
running the block.

Pseudocode
    if a block has been started
        offer minutes, Start, End block, Done
        Done is listed after Start
        while the clock is running, the line is "Ready when you are"
    else
        offer minutes, Start
        the greeting line is empty
    the minute choices say "min" or "hr", and the default is "30 min"
"""
from __future__ import annotations

_MINUTE_CHOICES = (
    ("5 min", 5),
    ("10 min", 10),
    ("15 min", 15),
    ("20 min", 20),
    ("25 min", 25),
    ("30 min", 30),
    ("45 min", 45),
    ("1 hr", 60),
    ("2 hr", 120),
)

_NAMING = ("minutes", "start")
_STARTED = ("minutes", "start", "end_block", "done")


def focus_minute_choices() -> tuple[tuple[str, int], ...]:
    """Labels and lengths for the focus block. The default label says minutes."""
    return _MINUTE_CHOICES


def default_focus_minutes() -> str:
    return "30 min"


def focus_controls(started: bool) -> tuple[str, ...]:
    """Controls on the Focus bar (Q67 Choice A — calm sprint room).

    Before a block has been started, the actions are Minutes and Start
    (window close uses standard X / Esc without a redundant Exit button).
    After that, End block and Done are available, and Done is not
    listed ahead of Start.
    """
    if started:
        return _STARTED
    return _NAMING


def focus_greeting(block_running: bool) -> str:
    """The steady encouragement line. It is empty while the task is only being named."""
    if block_running:
        return "Ready when you are"
    return ""
