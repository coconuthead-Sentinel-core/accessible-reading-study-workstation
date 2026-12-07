"""Measured elapsed time for the Winner's Time Log (GATE-18, GATE-14, Law 10).

Pure: timestamps in, numbers and phrases out. No Tk, no DB.

Why this module exists
----------------------
The Time Log did not measure time. ``_log_time(category, minutes, note)``
wrote whatever it was handed, and every caller handed it the CURRENT INTERVAL
PREFERENCE -- the spinner value. Nothing was ever timed.

The owner proved it himself. He stopped at 03:53, slept, ate, and came back at
08:55 -- five hours and two minutes away. The log recorded **Break, 35m**: two
button presses, one filed while the spinner said 20 and one while it said 15.
He asked the right question: "So what was I doing on my break?"

Everything downstream inherited it. "This week: 16h 15m" was check-ins times a
setting. "Deep Work 82%" was a share of attributed minutes, not of his week.
Worst of all, any stretch with no check-in was invisible: his own data has row
1075 at 2026-12-04 04:21 and row 1076 at 22:24 -- eighteen hours recorded as
nothing at all. The log was a tally of button presses wearing the costume of a
timesheet, and he had been using it to decide how his days were going.

The same mistake had already been found once, in the Wheel trend graph, which
plots save-count rather than dates (GATE-14). Two features counting events and
labelling the result "time" is not two bugs:

    LAW 10 -- a duration must be MEASURED, never assumed.
    Any column, axis or percentage labelled in units of time must derive from
    two timestamps. A count of events multiplied by an expected spacing is a
    count, and must be labelled as one.

``created_at`` was in the table the whole time. Nothing read it.
"""
from __future__ import annotations

from datetime import datetime

#: A gap this much larger than the expected interval is unusual enough that
#: the app must ASK rather than file it silently. The old code's failure was
#: not only the wrong number, it was filing a wrong number without a word.
OUTLIER_FACTOR = 1.5

#: Beyond this, a "gap" is almost certainly the app being closed overnight
#: rather than a single stretch of activity. Still measured, still offered --
#: but never assumed, and never auto-filed.
MAX_SANE_MINUTES = 16 * 60


def parse(stamp):
    """Lenient ISO parse; returns None rather than raising."""
    if not stamp:
        return None
    try:
        return datetime.fromisoformat(str(stamp)[:26])
    except ValueError:
        return None


def gap_minutes(prev_stamp, now=None):
    """Whole minutes between the previous entry and ``now``.

    Returns ``None`` when there is nothing to measure from -- the first entry
    ever, or an unreadable timestamp. A missing measurement must be reported
    as missing, not silently replaced with a guess (Law 5).
    """
    prev = parse(prev_stamp)
    if prev is None:
        return None
    now = now or datetime.now()
    secs = (now - prev).total_seconds()
    if secs <= 0:
        return None
    return int(secs // 60)


def human_span(minutes):
    """'5h 2m', '47m', '1h'. Plain enough to read in a status line."""
    m = max(0, int(minutes or 0))
    h, r = divmod(m, 60)
    if h and r:
        return f"{h}h {r}m"
    if h:
        return f"{h}h"
    return f"{r}m"


def classify(prev_stamp, interval, now=None):
    """Decide what to file for this check-in.

    Returns a dict:
        minutes   int    what to record
        basis     str    "measured" | "interval"
        outlier   bool   the gap is far larger than expected -- ASK first
        gap       int|None  the real measured gap, when there was one
        phrase    str    how to describe the window to the user

    ``basis == "interval"`` means no measurement was possible (first entry).
    That is the ONLY case where the interval preference is used, and the
    phrase says "about" so the display never overstates what it knows.
    """
    gap = gap_minutes(prev_stamp, now)
    interval = max(1, int(interval or 1))
    if gap is None:
        return {"minutes": interval, "basis": "interval", "outlier": False,
                "gap": None, "phrase": f"about {interval} min"}
    outlier = gap > interval * OUTLIER_FACTOR or gap > MAX_SANE_MINUTES
    return {"minutes": gap, "basis": "measured", "outlier": outlier,
            "gap": gap, "phrase": f"the last {human_span(gap)}"}


def window_question(prev_stamp, interval, now=None):
    """The check-in prompt, telling the truth about its own window.

    The popup used to ask "What did you work on for the last ~15 min?" when
    the real gap was 5h 2m. That is not merely wrong, it INVITES a wrong
    answer: the owner was asked to describe five hours and the app filed
    fifteen minutes of it.
    """
    c = classify(prev_stamp, interval, now)
    return f"What did you work on for {c['phrase']}?"


def outlier_prompt(prev_stamp, interval, now=None):
    """Confirmation text for an unusually long gap, or None if not needed."""
    c = classify(prev_stamp, interval, now)
    if not c["outlier"]:
        return None
    since = parse(prev_stamp)
    when = since.strftime("%H:%M") if since else "the last entry"
    return (f"Nothing has been logged since {when} — that is "
            f"{human_span(c['gap'])}.\n\n"
            f"Log the whole {human_span(c['gap'])} under this category?\n\n"
            f"Choose No to record just {interval} min instead and leave the "
            "rest unaccounted.")


def coverage(rows, day_minutes=None):
    """How much of a period the log actually accounts for.

    ``rows`` is an iterable of minute values. Returns
    ``(logged, unaccounted)``. The pie chart previously showed shares of
    attributed minutes only, so a day with one check-in looked 100%
    accounted for. Naming the unaccounted remainder is the difference
    between a timesheet and a tally.
    """
    logged = sum(max(0, int(m or 0)) for m in rows)
    if day_minutes is None:
        return (logged, 0)
    return (logged, max(0, int(day_minutes) - logged))
