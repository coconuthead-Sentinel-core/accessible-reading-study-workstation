"""Small pure helpers extracted from the BookReader God Object (Q3 maintainability).

No Tkinter, no DB, no I/O — zone thresholds, time formatting, habit phrasing, and
date-window / back-scheduling math. Each is unit-testable in isolation, which is
the whole point of lifting it out of the 590-method GUI class.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta


def zone_for_load(load) -> str:
    """Cognitive-load (1-10) -> LIGHT/MEDIUM/HEAVY reading tier.

    QA-19 (2026-12-03). This function used to return GREEN for load
    7-10, i.e. GREEN meant the HARDEST material -- while the Priority
    Matrix in the same app uses GREEN for *Do Now* and RED for
    *Delegate*. Green meant "go" on one tab and "hardest" on another.
    These three lines were the collision.

    The rules now live in lyceum/zones.py so there is one definition of
    a tier; this stays as the name every existing caller already uses.
    """
    from lyceum import zones
    return zones.for_load(load)


def fmt_hm(minutes) -> str:
    """Minutes -> 'Hh Mm' (or 'Mm' under an hour). Clamps negatives to 0."""
    minutes = max(0, int(minutes))
    h, m = divmod(minutes, 60)
    return f"{h}h {m}m" if h else f"{m}m"


def habit_formula(cue, new) -> str:
    """Implementation-intention habit cue: 'After I [cue], I will [new].' Empty -> ''."""
    from lyceum import room_dock
    cue, new = room_dock.normalize_habit_inputs(cue, new)
    if not cue and not new:
        return ""
    return f"After I {cue or '…'}, I will {new or '…'}."


def period_start(period, today):
    """Start date for a reporting window relative to ``today``."""
    if period == "This month":
        return today.replace(day=1)
    if period == "Last 30 days":
        return today - timedelta(days=30)
    if period == "This year":
        return today.replace(month=1, day=1)
    return date(1970, 1, 1)   # All time


def parse_clock_time(s):
    """Lenient clock-time -> 'HH:MM' (24h), or None. Accepts '14:30', '2:30 PM',
    '2:30pm', '2 PM', '2pm', '14'."""
    s = (s or "").strip().upper().replace(".", "")
    for fmt in ("%H:%M", "%I:%M %p", "%I:%M%p", "%I %p", "%I%p", "%H"):
        try:
            return datetime.strptime(s, fmt).strftime("%H:%M")
        except ValueError:
            continue
    return None


def pert_schedule(target_date, steps):
    """Back-from-the-future PERT scheduling.

    ``steps``: list of (name, weeks) in chronological order (first..last).
    Schedules BACKWARD from ``target_date``; returns a chronological list of
    {name, weeks, start, end}. Pure.
    """
    end = target_date
    out = []
    for name, weeks in reversed(steps):
        try:
            wk = float(weeks)
        except (TypeError, ValueError):
            wk = 0.0
        start = end - timedelta(weeks=wk)
        out.append({"name": name, "weeks": wk, "start": start, "end": end})
        end = start
    out.reverse()
    return out
