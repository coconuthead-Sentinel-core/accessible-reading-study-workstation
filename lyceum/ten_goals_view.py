"""Today's Goals — per-goal daily 10-step lists with carry-over reference.

The heading counts lines that are saved. It does not call a gap a
streak, and one line does not mark the day finished. A new day shows
the last saved list for the selected goal so the person edits it.

Pseudocode
    active_goal_id = resolve_active_goal_id(saved_id, available_ids)
    banner = format_goal_context_label(active_goal_title)
    if today has saved text for active_goal_id, show that
    else show the previous saved text for active_goal_id
    heading = how many lines are filled
"""
from __future__ import annotations

from typing import Iterable, Sequence

GENERAL_GOAL_ID = 0
GENERAL_GOAL_LABEL = "General / All Goals"

GOALS_INSTRUCTION = (
    "These are your small daily steps for today. Pick the goal you are "
    "working on above — each goal keeps its own 10-step list and carries "
    "over from yesterday so you can edit it. A blank line can stay blank."
)


def reference_text(today_text: str, previous_text: str) -> str:
    """Today's save wins. Otherwise the last saved list is the reference."""
    today = (today_text or "").strip()
    if today:
        return today_text or ""
    return previous_text or ""


def filled_line_count(text: str) -> int:
    return sum(1 for ln in (text or "").splitlines() if ln.strip())


def goals_heading(line_count: int) -> str:
    n = max(0, int(line_count))
    if n == 0:
        return "No lines saved yet."
    if n == 1:
        return "1 line saved."
    return f"{n} lines saved."


def format_goal_context_label(goal_title: str | None) -> str:
    """Build the persistent top goal-context cue for Today's Goals (#8 Phase 1)."""
    clean = " ".join((goal_title or "").split())
    if not clean:
        clean = GENERAL_GOAL_LABEL
    return f"🎯 Working on: {clean}"


def build_goal_picker_choices(
    goals_rows: Sequence[tuple[int, str]],
) -> list[tuple[int, str]]:
    """Build ordered ``(goal_id, display_label)`` choices with General first."""
    choices: list[tuple[int, str]] = [(GENERAL_GOAL_ID, GENERAL_GOAL_LABEL)]
    seen_labels: dict[str, int] = {GENERAL_GOAL_LABEL: 1}
    for raw_id, raw_title in goals_rows:
        gid = int(raw_id)
        if gid <= 0:
            continue
        first_line = ""
        for ln in (raw_title or "").splitlines():
            if ln.strip():
                first_line = " ".join(ln.split())
                break
        base = first_line[:52] if first_line else f"Goal #{gid}"
        if len(first_line) > 52:
            base = base.rstrip() + "…"
        label = base
        if label in seen_labels:
            label = f"{base} (#{gid})"
        seen_labels[label] = 1
        choices.append((gid, label))
    return choices


def resolve_active_goal_id(
    saved_id: object,
    available_ids: Iterable[int],
) -> int:
    """Return ``saved_id`` if still valid in ``available_ids``, else General (0)."""
    valid = {int(i) for i in available_ids}
    try:
        cand = int(saved_id)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return GENERAL_GOAL_ID
    return cand if cand in valid else GENERAL_GOAL_ID


def format_today_goal_archive_note(
    step_text: str,
    slot_num: int,
    day_iso: str,
    goal_title: str | None = None,
) -> str:
    """Build a plain-English Archive note naming the goal context when set."""
    clean_step = " ".join((step_text or "").split())
    clean_goal = " ".join((goal_title or "").split())
    if clean_goal and clean_goal != GENERAL_GOAL_LABEL:
        return f"Completed Today's Goal #{int(slot_num)} ({clean_goal}, {day_iso}): {clean_step}"
    return f"Completed Today's Goal #{int(slot_num)} ({day_iso}): {clean_step}"
