"""Habit-calendar day states — and why "unmarked" is not "failed".

Why this module exists
----------------------
The Streak Tracker calendar had two states for the past: marked (green) or
not marked (red). Measured against the live table on 2026-12-05, **1,872 of
1,954 cells rendered red — 96%** — across twelve habits, several of them
abandoned in June and none of them removable.

That is not a cosmetic complaint. `habit_marks` records *completions and
nothing else*. A day with no row means **nobody clicked**. It does not mean
the owner failed. Rendering silence as failure is Law 5 — no display may
render the absence of a record as a negative result — and it was doing so in
the one room whose entire stated purpose is to protect motivation, on top of
a kernel (`lyceum/streaks.py`) that cites self-compassion research by name.
The instrument reported 96% failure regardless of behaviour.

The same conflation fed `classify_lapse()`, so the red "you have lapsed
twice, start fresh" banner fired on days the owner had worked. A display bug
and an accusation share one root.

Four facts, four states
-----------------------
A day before the habit existed, a day after it was retired, a day with no
entry, and a day the owner actively marked as missed are four different
facts:

- ``NONE``        outside the habit's life — not tracked, never scored
- ``DONE``        a completion is recorded
- ``MISSED``      the owner said he missed it; **only this is ever red**
- ``PENDING``     today, still open
- ``UNRECORDED``  a past day with no record — neutral, and honest

Pure: no Tk, no database, no I/O. Dates in, state out.
"""

from __future__ import annotations

from datetime import date
from typing import Iterable, Mapping, Optional

NONE = "none"
DONE = "done"
MISSED = "missed"
PENDING = "pending"
UNRECORDED = "unrecorded"

#: Only MISSED is red, and only the owner can put a day there.
RED_STATES = (MISSED,)


def _as_date(v) -> Optional[date]:
    if isinstance(v, date):
        return v
    if isinstance(v, str) and v.strip():
        try:
            y, m, d = (int(p) for p in v.strip()[:10].split("-"))
            return date(y, m, d)
        except (ValueError, TypeError):
            return None
    return None


def day_state(d, today, created, marks: Mapping[str, str],
              retired_on=None) -> str:
    """The state of one calendar cell.

    ``marks`` maps ``YYYY-MM-DD`` to a status string — ``"done"`` or
    ``"missed"``. A plain set of completed dates also works: any date
    present with a falsy or unrecognised status is read as ``DONE``, which
    keeps every row written before the status column existed meaning what
    it meant when it was written.
    """
    d = _as_date(d)
    today = _as_date(today)
    created = _as_date(created)
    retired = _as_date(retired_on)
    if d is None or today is None:
        return NONE

    if d > today:
        return NONE
    if created is not None and d < created:
        return NONE
    if retired is not None and d > retired:
        return NONE

    key = d.isoformat()
    if key in marks:
        status = marks[key] if isinstance(marks, Mapping) else DONE
        return MISSED if status == MISSED else DONE

    if d == today:
        return PENDING
    return UNRECORDED


def next_status(current: str) -> Optional[str]:
    """What one click on a past cell does: unrecorded → done → missed →
    unrecorded. Returns None to mean "delete the row".

    The cycle exists so that red is something the owner *says*, not
    something the app assumes. A day he never answered for stays neutral.
    """
    if current == DONE:
        return MISSED
    if current == MISSED:
        return None
    return DONE


def counts(states: Iterable[str]) -> dict:
    """Tally states for a caption. Separate keys, no catch-all (Law 6)."""
    out = {NONE: 0, DONE: 0, MISSED: 0, PENDING: 0, UNRECORDED: 0}
    for s in states:
        if s not in out:
            raise ValueError("unknown day state: %r" % (s,))
        out[s] += 1
    return out


def honesty_caption(tally: Mapping[str, int]) -> str:
    """One line under the calendar that says what the colours mean, naming
    the unrecorded days rather than letting them read as failures."""
    done = tally.get(DONE, 0)
    missed = tally.get(MISSED, 0)
    unrec = tally.get(UNRECORDED, 0)
    bits = ["%d done" % done]
    if missed:
        bits.append("%d marked missed" % missed)
    if unrec:
        bits.append("%d with no entry (not a miss - click to answer for one)"
                    % unrec)
    return "  \u00b7  ".join(bits)


def rate(tally: Mapping[str, int]) -> Optional[float]:
    """Completion rate over **answered** days only — done ÷ (done + missed).

    Returns None when nothing has been answered. A rate computed over
    unrecorded days would be wrong in exactly the direction the red dots
    were wrong (GATE-23 S5): it would score silence as failure.
    """
    done = int(tally.get(DONE, 0))
    missed = int(tally.get(MISSED, 0))
    answered = done + missed
    if answered <= 0:
        return None
    return done / float(answered)


def month_bounds(created, today, retired_on=None):
    """(first_month, last_month) as (year, month) tuples the ◀ ▶ buttons may
    reach. Paging to 1970 or to 2099 makes the arrows feel broken; there is
    nothing to see outside the habit's own life."""
    created = _as_date(created)
    today = _as_date(today) or date.today()
    retired = _as_date(retired_on)
    first = created or today
    last = retired if (retired is not None and retired < today) else today
    if last < first:
        last = first
    return ((first.year, first.month), (last.year, last.month))


def clamp_month(year: int, month: int, created, today, retired_on=None):
    """Hold (year, month) inside month_bounds."""
    lo, hi = month_bounds(created, today, retired_on)
    cur = (int(year), int(month))
    if cur < lo:
        return lo
    if cur > hi:
        return hi
    return cur
