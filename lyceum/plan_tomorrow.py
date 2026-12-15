"""Plan tomorrow — B25.

The schedule day moves forward one day from the date in the box.
If that date and the computer's date differ, the message names both
before the box changes.

Pseudocode
    next = the date in the box plus one day
    if the box date is not today
        say the box date, today, and the next date
    else
        say the next date
    if no task is filed on the next date, say the day is empty
"""
from __future__ import annotations

from datetime import date, datetime, timedelta


def _long(day: date) -> str:
    return f"{day.strftime('%A')}, {day.strftime('%B')} {day.day}, {day.year}"


def advance_schedule_day(box_iso: str, today: date) -> tuple[str, str]:
    """Return (new YYYY-MM-DD, message). One day forward from the box."""
    try:
        box = datetime.strptime((box_iso or "").strip(), "%Y-%m-%d").date()
    except ValueError:
        box = today
    nxt = box + timedelta(days=1)
    if box != today:
        message = (f"Schedule day was {_long(box)}. Today is {_long(today)}. "
                   f"The next schedule day is {_long(nxt)}.")
    else:
        message = f"Planning tomorrow. The next schedule day is {_long(nxt)}."
    return nxt.isoformat(), message


def empty_day_sentence(task_count: int) -> str:
    if task_count <= 0:
        return " That day has no tasks filed yet."
    return ""
