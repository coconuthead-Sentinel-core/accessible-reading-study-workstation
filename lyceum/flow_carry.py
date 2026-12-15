"""Flow carry rules — Blueprint §12 Phase B, pure kernel.

The guided flow's law is NO RE-ENTRY: what the user wrote at one
station travels to the next. This module holds the pure carry rules;
the Tk shell only calls them. First rule shipped: goal → Matrix.
"""
from __future__ import annotations

from datetime import datetime


def session_needs_handoff(state: dict | None) -> bool:
    """Check whether a saved start is waiting for its end-of-session handoff."""
    if not isinstance(state, dict):
        return False
    try:
        started = datetime.fromisoformat(state.get("session_start_iso"))
        ended = state.get("session_end_iso")
        if ended is None or ended == "":
            return True
        # Older versions can leave a previous session's end in the record.
        return started > datetime.fromisoformat(ended)
    except (TypeError, ValueError):
        return False


def ended_handoff_text(data: dict | None) -> str:
    """The record written when a session ends.

    Finished work leads. Session notes fill that line only when no
    completed-work sentence was saved. The next task is the one named
    for the next sitting, then this sitting's primary task.
    """
    data = data if isinstance(data, dict) else {}
    last = (data.get("tasks_completed") or data.get("session_notes")
            or "").strip() or "(no notes)"
    nxt = (data.get("next_session_primary_task")
           or data.get("session_primary_task") or "").strip() or "(none specified)"
    blk = (data.get("blockers") or "").strip() or "no"
    return f"Last session: {last}\nNext task: {nxt}\nBlocker: {blk}"


def last_session_display(data: dict | None) -> str:
    """What Session setup shows. A saved handoff stays until the next end."""
    data = data if isinstance(data, dict) else {}
    saved = (data.get("handoff_message") or "").strip()
    if saved:
        return saved
    return ended_handoff_text(data)


def next_action(title: str, action_plan: str = "") -> tuple[str, bool]:
    """What a freshly saved goal carries into the Do-Now quadrant.

    The action plan's FIRST non-blank line wins (leading bullet
    characters stripped); the goal title stands in when no plan was
    written. Returns (text, used_step). ("", False) when both are
    blank — the caller must SAY so (silent declines are defects,
    shop law 3).
    """
    for line in (action_plan or "").splitlines():
        s = line.strip().strip("•-*·[] ").strip()
        if s:
            return s, True
    return (title or "").strip(), False


def planner_task_title(carry: str, title: str, used_step: bool) -> str:
    """§12 Phase C: the line the flow carries onto TODAY's planner.

    Mirrors the Goals panel's calendar idiom (``🎯 goal: step``) so the
    two paths read identically in the day list. Returns "" when there
    is nothing to carry (caller says so — law 3).
    """
    c = (carry or "").strip()
    t = (title or "").strip()
    if not c:
        return ""
    if used_step and t:
        return f"🎯 {t}: {c}"
    return f"🎯 {c}"


def count_do_items(body: str) -> int:
    """§12 Phase D: open items in a Do-Now quadrant body — the bullet
    lines ('•' or unchecked '[ ]'), never source/timestamp lines and
    never checked-off '[x]' lines."""
    n = 0
    for ln in (body or "").splitlines():
        s = ln.strip()
        if s.startswith("•") or s.startswith("[ ]"):
            n += 1
    return n


def session_briefing(tasks, do_count: int = 0) -> str:
    """The session setup summary of today's planner and Do Now.

    ``tasks``: iterable of (title, done) for today, in list order.
    Returns the briefing text; an empty plan SPEAKS (law 3) instead of
    rendering blank.
    """
    items = [((t or "").strip(), bool(d)) for t, d in tasks
             if (t or "").strip()]
    if not items and do_count <= 0:
        return ("🛡 The plan is empty. Enter a primary task below or choose "
                "Goals to make a plan.")
    open_n = sum(1 for _t, d in items if not d)
    lines = [f"⚔ Today's march — {open_n} open task"
             f"{'' if open_n == 1 else 's'}"
             + (f" (of {len(items)})" if len(items) != open_n else "")
             + ":"]
    for t, d in items[:6]:
        lines.append(f"   {'✔' if d else '▫'} {t}")
    if len(items) > 6:
        lines.append(f"   … and {len(items) - 6} more")
    if do_count > 0:
        lines.append(f"🎯 Do Now holds {do_count} item"
                     f"{'' if do_count == 1 else 's'}.")
    lines.append("🛡 The Sentinel walks with you — Begin when ready.")
    return "\n".join(lines)


def is_duplicate_task(existing_titles, candidate: str) -> bool:
    """Case- and whitespace-insensitive dedupe against a day's task
    list — the carry must never double a day by re-saving. An empty
    candidate counts as a duplicate (there is nothing to add)."""
    key = " ".join((candidate or "").lower().split())
    if not key:
        return True
    return any(" ".join((t or "").lower().split()) == key
               for t in existing_titles)

# ── Eisenhower routing — GATE-11 ────────────────────────────────────────
#
# The owner, 2026-12-04: *"When you click log check-in, it puts it in the
# Do Now on the Eisenhower matrix… Would it be better to put it in the
# scheduled area? If you change the date for a future date, would it need
# to go to the schedule section? That may be a little bit nitpicky."*
#
# It is not nitpicky, it is the textbook definition. Eisenhower's second
# quadrant is *Important, Not Urgent → Schedule*, and a goal dated six
# days out is important and not urgent by construction.
#
# This matters more than an ordinary mislabel because his Do Now box is
# REAL: it holds rent, the oil cap and the lot-rent plan. A goal with a
# target a week away sitting beside those dilutes the one box whose
# entire value depends on everything in it being genuinely today.

#: The quadrant keys this shell uses. Renamed `eliminate` -> `later` on
#: 2026-12-03 (e5450c6), so these are settled vocabulary.
DO, SCHEDULE = "do", "schedule"


def quadrant_for(target_date: str, today: str) -> str:
    """`DO` or `SCHEDULE` for a goal with this target date.

    Today, overdue, or no date at all -> **Do Now**. A date with no
    deadline attached is not evidence that something can wait, and
    filing an undated goal under Schedule would hide it.

    A date in the future -> **Schedule**. That is Eisenhower's own
    second quadrant, and it keeps Do Now meaning today.

    Both arguments are ISO (`YYYY-MM-DD`). An unparseable target is
    treated as no date, because guessing a routing from text the app
    could not read is how GATE-08 did its damage.
    """
    if not target_date or not today:
        return DO
    try:
        target = str(target_date).strip()[:10]
        now = str(today).strip()[:10]
    except (TypeError, AttributeError):
        return DO
    if len(target) != 10 or len(now) != 10:
        return DO
    # ISO dates compare correctly as strings, which is the whole reason
    # the app stores them this way.
    return SCHEDULE if target > now else DO


def carry_day(target_date: str, today: str) -> str:
    """The day the carried step should land on the planner.

    GATE-10's sibling. The planner insert was hard-coded to today while
    the goal's own target date sat in the same form -- so a goal due on
    the 10th put its first step on the 4th, and the 10th stayed empty.
    """
    target = (str(target_date).strip()[:10] if target_date else "")
    if len(target) == 10 and today and target > str(today).strip()[:10]:
        return target
    return today
