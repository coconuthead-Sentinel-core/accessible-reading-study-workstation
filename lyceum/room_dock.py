"""Pure functional core for Batch 16: Universal Follow-Me Floating Toolbar,
smart Focus Block fallback, habit prefix normalization, goal row formatting,
City Gates grammar, Daily 10 Goals check-off archiving, and Time Log sorted
horizontal bars (Stephen Few clarity).

Zero Tkinter, zero SQLite, zero I/O — 100% headless unit-testable.
"""
from __future__ import annotations

from collections import defaultdict
import re

# Calm distraction-free windows that intentionally do NOT summon the docked
# Floating Toolbar when opened or focused (Q66, Q67, Q75).
NON_DOCKABLE_ROOMS = frozenset({"focus_mode", "vision_slideshow"})

# Standard City Gates icons for quick visual scanning in Goals (Q61).
AREA_ICONS = {
    "Financial": "💰",
    "Career": "💼",
    "Physical Environment": "🏠",
    "Family": "👨‍👩‍👧",
    "Mental": "🧠",
    "Spiritual": "🙏",
    "Physical": "💪",
    "Social": "🤝",
}


def should_auto_dock(room_key: str,
                     user_undocked: bool,
                     current_dock_key: str | None) -> bool:
    """Return True when activating ``room_key`` should move the Floating Toolbar.

    Respects an explicit user ``Undock`` choice, skips calm non-dockable rooms
    (Focus Block, Vision slideshow), and avoids redundant re-docks to the same
    key.
    """
    key = (room_key or "").strip()
    if user_undocked or not key or key in NON_DOCKABLE_ROOMS:
        return False
    return key != (current_dock_key or "").strip()


def resolve_traffic_light_owner(dock_key: str | None,
                                registered_keys: set[str] | frozenset[str],
                                study_visible: bool,
                                dashboard_visible: bool) -> str:
    """Decide which room owns Traffic Light Add / Save / Delete clicks (Q62).

    Contract (Shop Defect Law 4): an explicitly registered room that is
    currently the docked target ALWAYS owns the click — a background Study
    Notes window can never steal it.
    """
    key = (dock_key or "").strip()
    if key and key in registered_keys:
        return key
    if key == "study" and study_visible:
        return "study"
    if key == "dashboard" and dashboard_visible:
        return "dashboard"
    if dashboard_visible and not study_visible:
        return "dashboard"
    if study_visible:
        return "study"
    if dashboard_visible:
        return "dashboard"
    return "none"


def pick_focus_task(idea_tasks: list[str] | tuple[str, ...],
                    do_now_tasks: list[str] | tuple[str, ...],
                    session_primary_task: str = "") -> tuple[str, str]:
    """Choose the single #1 task for Focus Block using a 3-tier fallback (Q67).

    Order:
    1. First non-blank open item from Idea Vault (``master_tasks``)
    2. First non-blank item from Priority Table -> Do Now (``eisenhower`` Q1)
    3. Active sitting ``One primary task`` from Check-In
    Returns ``(task_text, source_label)`` or ``("", "")`` when all are empty.
    """
    for item in (idea_tasks or ()):
        clean = (item or "").strip()
        if clean:
            return clean, "Idea Vault"
    for item in (do_now_tasks or ()):
        clean = (item or "").strip()
        if clean:
            return clean, "Priority Table (Do Now)"
    clean_primary = (session_primary_task or "").strip()
    if clean_primary:
        return clean_primary, "Check-In primary task"
    return "", ""


_CUE_PREFIX_RE = re.compile(r"^(?:after\s+i\s+|after\s+)", re.IGNORECASE)
_BEH_PREFIX_RE = re.compile(r"^(?:i\s+will\s+|will\s+)", re.IGNORECASE)


def normalize_habit_inputs(cue: str, behavior: str) -> tuple[str, str]:
    """Strip redundant leading 'After I' / 'After' and 'I will' prefixes (Q73).

    Prevents doubled sentences such as
    ``'After I After I make coffee, I will I will stretch.'`` while preserving
    regular cues like ``'I pour coffee'`` untouched.
    """
    c = (cue or "").strip().rstrip(".")
    while True:
        nxt = _CUE_PREFIX_RE.sub("", c).strip()
        if nxt == c:
            break
        c = nxt

    b = (behavior or "").strip().rstrip(".")
    while True:
        nxt = _BEH_PREFIX_RE.sub("", b).strip()
        if nxt == b:
            break
        b = nxt

    return c, b


def format_goal_row_label(area: str, title: str,
                          status_dot: str = "●") -> str:
    """Format a compact, high-contrast Goals list row with Gate icon + crisp dot."""
    icon = AREA_ICONS.get((area or "").strip(), "🎯")
    dot = (status_dot or "●").strip() or "●"
    clean_title = (title or "").strip() or "(Untitled goal)"
    return f"{icon} {dot} {clean_title}"


def sort_time_log_bars(rows: list[tuple[str, float]] | tuple[tuple[str, float], ...],
                       max_bars: int = 8) -> list[dict]:
    """Aggregate Time Log entries by category and sort descending by minutes (Q77).

    Follows Stephen Few (*Information Dashboard Design*): horizontal bars sorted
    from largest to smallest with percentage share and normalized 0..1 bar width.
    """
    totals: dict[str, float] = defaultdict(float)
    for cat, mins in (rows or ()):
        label = (cat or "").strip() or "Uncategorized"
        try:
            val = max(0.0, float(mins))
        except (TypeError, ValueError):
            val = 0.0
        if val > 0:
            totals[label] += val

    grand_total = sum(totals.values())
    if grand_total <= 0:
        return []

    ranked = sorted(totals.items(), key=lambda kv: (-kv[1], kv[0].lower()))
    if max_bars > 0 and len(ranked) > max_bars:
        head = ranked[:max_bars - 1]
        other_sum = sum(v for _, v in ranked[max_bars - 1:])
        ranked = head + [("Other", other_sum)]

    top_val = ranked[0][1] if ranked else 1.0
    out = []
    for label, mins in ranked:
        out.append({
            "category": label,
            "minutes": round(mins, 1),
            "pct": round((mins / grand_total) * 100.0, 1),
            "ratio": min(1.0, max(0.0, mins / top_val)) if top_val > 0 else 0.0,
        })
    return out


def format_city_gates_lowest_prefix(lowest_names: list[str] | tuple[str, ...],
                                    lowest_score: int) -> str:
    """Return natural-English prefix for 1, 2, or N lowest City Gates (Q58)."""
    names = [n.strip() for n in (lowest_names or ()) if (n or "").strip()]
    score = int(lowest_score)
    if not names:
        return ""
    if len(names) == 1:
        return f"Lowest gate: {names[0]} ({score}/10)"
    if len(names) == 2:
        return f"Tied lowest gates (at {score}/10): {names[0]} & {names[1]}"
    return f"Tied lowest gates (at {score}/10): {', '.join(names)}"


def build_goal_checkoff_record(goal_text: str, slot_num: int,
                               date_str: str) -> dict | None:
    """Build a non-destructive archive record when checking off a Daily 10 Goal (Q69).

    Returns None for blank lines so nothing spurious is archived.
    """
    clean = (goal_text or "").strip()
    if not clean:
        return None
    return {
        "slot": int(slot_num),
        "date": (date_str or "").strip(),
        "goal_text": clean,
        "archive_note": f"Completed Daily 10 Goal #{int(slot_num)}: {clean}",
    }
