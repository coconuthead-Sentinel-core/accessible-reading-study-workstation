"""Intention card — B24.

The planner stores the same sentence the form previewed.
The time box and its label use one clock style, 24-hour HH:MM.
A time that has already passed is named on the form before save.
The button and the window share one name.

Pseudocode
    clock = the typed time read as HH:MM
    sentence = I will {what}, with {who}, at {where}, on {day} at {clock}.
    preview and planner line are that one sentence
    if the appointment is at or before now
        the form says no reminder will fire
    the What box starts as the saved primary task
    the line is filed on the date in the box
    a later day this week shares this Monday
    a day next week has the next Monday
    the warehouse lists that same sentence, marked scheduled on that day
"""
from __future__ import annotations

from datetime import datetime, timedelta

from lyceum.util import parse_clock_time

WINDOW_NAME = "Intention"
CALENDAR_LABEL = "Calendar appointment"
DEFAULT_TIME = "09:00"
TIME_LABEL = "Time (09:00)"
FORM_NOTE = "Saves this sentence on the calendar day and time below."
PAST_NOTICE = "No reminder. That time has already passed."


def card_sentence(what: str, day_iso: str, clock_raw: str,
                  who: str = "", where: str = "") -> tuple[str, str | None]:
    """The sentence both the preview and the planner card show.

    Returns (sentence, HH:MM or None when the clock cannot be read).
    """
    hhmm = parse_clock_time(clock_raw)
    shown = hhmm or ((clock_raw or "").strip() or "___")
    task = (what or "").strip() or "___"
    parts = [f"I will {task}"]
    who_s = (who or "").strip()
    where_s = (where or "").strip()
    if who_s:
        parts.append(f"with {who_s}")
    if where_s:
        parts.append(f"at {where_s}")
    day = (day_iso or "").strip() or "___"
    parts.append(f"on {day} at {shown}")
    return ", ".join(parts) + ".", hhmm


def reminder_notice(day_iso: str, hhmm: str, now: datetime) -> str:
    """What the form says before Save when the time will not be reminded."""
    try:
        when = datetime.strptime(
            f"{(day_iso or '').strip()} {(hhmm or '').strip()}",
            "%Y-%m-%d %H:%M")
    except ValueError:
        return ""
    if when <= now:
        return PAST_NOTICE
    return ""


def starting_what(primary_task: str) -> str:
    """The What box starts as this sitting's one saved task."""
    return (primary_task or "").strip()


def warehouse_fields(sentence: str, day_iso: str) -> tuple[str, str, str]:
    """(text, scheduled_day, status) the warehouse shows after Save.

    The empty warehouse line stays reserved for a list that has no idea.
    """
    return (sentence or "").strip(), planner_day(day_iso), "scheduled"


def planner_day(day_iso: str) -> str:
    """The column that receives the line is the date in the box."""
    datetime.strptime((day_iso or "").strip(), "%Y-%m-%d")
    return day_iso.strip()


def week_start(day_iso: str) -> str:
    """Monday of the week that holds this date, as YYYY-MM-DD."""
    day = datetime.strptime((day_iso or "").strip(), "%Y-%m-%d").date()
    return (day - timedelta(days=day.weekday())).isoformat()
