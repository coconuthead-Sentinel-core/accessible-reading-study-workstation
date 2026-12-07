"""Pure goal-accountability logic, extracted from the BookReader God Object (Q3).

The "cold honest status" decision tree for a goal, plus the list summary — no
Tkinter, no DB. Fully unit-testable across every branch (inject ``today`` for
determinism). The GUI maps the returned semantic ``level`` to a colour, keeping
presentation out of the logic.
"""
from __future__ import annotations

from datetime import date, datetime
from typing import NamedTuple

LEVELS = ("done", "parked", "no_date", "overdue", "behind", "on_track")


class GoalCounts(NamedTuple):
    """One bucket per outcome. GATE-29, Law 6: no catch-all.

    ``summarize`` previously returned ``(n_behind, n_ok, n_done)`` and swept
    everything that was not behind and not done into ``n_ok``, which the GUI
    renders as "on track". A goal with no target date and a parked goal both
    landed there. The owner's screen read "2 on track" while one of the two
    displayed "SET A DATE" beside it.

    Neither is a healthy state and neither is BEHIND, so neither may be folded
    into either existing bucket -- they need buckets of their own. ``sum()`` of
    this tuple always equals the number of rows classified; the Law 6 static
    gate checks exactly that.
    """
    behind: int = 0
    on_track: int = 0
    done: int = 0
    no_date: int = 0
    parked: int = 0


def _parse_date(s):
    try:
        return datetime.strptime((s or "")[:10], "%Y-%m-%d").date()
    except Exception:
        return None


def accountability(created_at, target_date, progress, status, today=None):
    """Return (badge, level, is_behind) for a goal.

    Pace = actual progress vs the share of time elapsed toward the target date;
    falling >10 points behind that pace is BEHIND, a passed date is OVERDUE.
    ``level`` is one of LEVELS. Pure — pass a ``today`` date for deterministic
    tests; defaults to date.today().
    """
    today = today or date.today()
    prog = int(progress or 0)
    st = (status or "active").lower()
    if st == "done" or prog >= 100:
        return ("✅ DONE", "done", False)
    if st == "parked":
        return ("⏸ PARKED", "parked", False)
    tgt = _parse_date(target_date)
    started = _parse_date(created_at) or today
    if tgt is None:
        return ("• SET A DATE", "no_date", False)
    if tgt < today:
        return (f"⛔ OVERDUE {(today - tgt).days}d", "overdue", True)
    span = max(1, (tgt - started).days)
    elapsed = max(0, (today - started).days)
    expected = min(100, int(100 * elapsed / span))
    if prog < expected - 10:
        return (f"🔻 BEHIND {prog}/{expected}%", "behind", True)
    return (f"🟢 ON TRACK {(tgt - today).days}d", "on_track", False)


def summarize(rows, today=None):
    """Classify many goals at once.

    ``rows``: iterable of (created_at, target_date, progress, status). Returns
    ``(per, counts)`` where per[i] = (badge, level, is_behind) aligned with the
    input order, and ``counts`` is a :class:`GoalCounts`. Pure.

    GATE-29: the classification below is a total function over ``LEVELS`` --
    every level is named explicitly and an unrecognised one raises rather than
    being absorbed. That is the point: the defect this replaces existed because
    an ``else`` branch quietly accepted whatever did not match.
    """
    today = today or date.today()
    per = []
    tally = {k: 0 for k in ("behind", "on_track", "done", "no_date", "parked")}
    for created, target, prog, status in rows:
        badge, level, behind = accountability(created, target, prog, status, today)
        per.append((badge, level, behind))
        if level in ("behind", "overdue"):
            tally["behind"] += 1
        elif level in tally:
            tally[level] += 1
        else:                                   # pragma: no cover - Law 6 guard
            raise ValueError("unclassified goal level: %r" % (level,))
    return per, GoalCounts(**tally)


# ---------------------------------------------------------------------------
# Area filtering — baseline: docs/SCOPE_GOALS_AREA_FILTER.md (2026-11-28),
# blueprint: docs/BLUEPRINT_GOALS_AREA_FILTER.md (ALGORITHM GoalsListQuery,
# ALGORITHM EmptyStateLine). Pure: no Tkinter, no DB handle, no I/O.
# ---------------------------------------------------------------------------

#: The EIGHT life areas, in wheel order. The GUI's ``_WHEEL_AREAS`` keys must
#: match this tuple exactly; ``tests/test_goals_area_filter.py`` gates it so the
#: two cannot drift apart silently.
#:
#: REQ-HOME-01 added ``environment`` (2026-12-05, owner's approval). The seven
#: had no home for the physical place he lives in -- broken plumbing, a dead
#: breaker, a shower to replace -- which is real work with dates and costs.
AREA_KEYS = ("mental", "spiritual", "physical", "family",
             "financial", "career", "social", "environment")

_LIST_COLUMNS = "id, title, progress, status, target_date, created_at, life_area"
_LIST_ORDER = "ORDER BY (status='done'), id DESC"


def list_query(area=None):
    """Return ``(sql, params)`` for the goals list, filtered to one life area.

    ``area`` is a key from :data:`AREA_KEYS`, or ``None`` for every area. The
    key is always BOUND as a parameter, never interpolated into the SQL text.

    Raises ``ValueError`` on an unknown key: a typo must fail loudly rather
    than quietly render an empty room, which is the defect this function
    exists to answer (every gate showed the same unfiltered list).
    """
    if area is None:
        return ("SELECT %s FROM goals %s" % (_LIST_COLUMNS, _LIST_ORDER), ())
    if area not in AREA_KEYS:
        raise ValueError("unknown life area: %r" % (area,))
    return ("SELECT %s FROM goals WHERE life_area = ? %s"
            % (_LIST_COLUMNS, _LIST_ORDER), (area,))


def empty_state_line(area_label=None):
    """The sentence that stands where the list would be when it is empty.

    ``area_label`` is the gate's display label (e.g. "physical"), or ``None``
    when every area is in view. An empty box is a mystery; a sentence is not.
    """
    if not area_label:
        return "No goals yet. Name one above, then Save."
    return ("No goals behind the %s gate yet. Name one above, then Save."
            % (area_label,))
