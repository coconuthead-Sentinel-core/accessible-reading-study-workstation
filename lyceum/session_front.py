"""Begin Session puts the one saved task in front.

Older Do Now lines stay after it. The same line is not copied.
This sitting's notes are not written into the box.

Pseudocode
    if there is no saved task, the box is unchanged
    drop a second copy of any open line
    drop open lines that are that same task
    put one unchecked line of that task first
"""
from __future__ import annotations

import re

PLANNING_NEXT = "Planning is next. Open Ideas."

#: Canonical left-to-right room bar order (Batch 5, Q40, 2026-12-19):
#: AI Chat -> Check-In -> City Gates -> Goals -> Plan -> Treasury -> Track -> Study.
NAV_DOOR_ORDER: tuple[str, ...] = (
    "ai_chat",
    "start",
    "wheel",
    "goals",
    "planning",
    "treasury",
    "track",
    "study",
)

#: Owner-approved Main Dashboard room bar labels (Batch 5, Q40).
NAV_TAB_LABELS: tuple[str, ...] = (
    "🤖 AI Chat",
    "Check-In",
    "🏰 City Gates",
    "🎯 Goals",
    "📋 Plan",
    "💰 Treasury",
    "📊 Track",
    "📓 Study",
)

#: Shared 7 dark Study navigation tabs (single source of truth for Study & Library, Q49).
STUDY_DARK_TABS: tuple[tuple[str, str], ...] = (
    ("ai_chat",     "🤖 AI Chat"),
    ("study_notes", "📝 Study Notes"),
    ("journal",     "📅 Journal"),
    ("topics",      "📌 Topics"),
    ("glossary",    "📒 Glossary"),
    ("commentary",  "📑 Commentary"),
    ("grid",        "🗂 Card Grid"),
)

#: Owner-approved Study Workspace left-to-right bar order (Batch 10, Q50):
#: 7 dark Study tabs -> 3 colored pop-out tools (Library, Review, Prompts).
#: 📂 Open retired so floating toolbar 🟢 Add is the single go-to add entry.
STUDY_BAR_ORDER: tuple[str, ...] = tuple(label for _, label in STUDY_DARK_TABS) + (
    "📚 Library",
    "🧠 Review",
    "🗒 Prompts",
)

#: Colored Library action buttons placed right behind Study tabs on Library's top bar (Q50).
#: ➕ Add files… retired so floating toolbar 🟢 Add (+ drag-and-drop) is the single go-to.
LIBRARY_TOOLS: tuple[tuple[str, str], ...] = (
    ("harvest",   "🧠 Harvest terms"),
    ("ambience",  "🌧 Ambience"),
)

#: Canonical Library unified top-bar order (Batch 10, Q50):
#: 7 dark Study tabs (matching Study 1-for-1) -> 2 colored Library tools.
LIBRARY_BAR_ORDER: tuple[str, ...] = (
    tuple(label for _, label in STUDY_DARK_TABS)
    + tuple(label for _, label in LIBRARY_TOOLS)
)

#: Matched top-right window controls shared by Main Dashboard, Study, & Library bars (Q38/Q41/Q51).
WINDOW_END_LABEL = "⏹ End"
WINDOW_MIN_LABEL = "— Minimize"
WINDOW_CTRL_WIDTH = 9

#: Shared registry of matched top-right End buttons synced by _refresh_session_end_button (Q51).
SESSION_END_BUTTON_ATTRS: tuple[tuple[str, int], ...] = (
    ("_session_end_button", 3),
    ("_study_session_end_btn", 0),
    ("_library_session_end_btn", 0),
)


def ensure_session_started(
    state: dict | None,
    now_iso: str,
    today_iso: str,
    primary: str = "",
    notes: str = "",
) -> dict:
    """Auto-open a sitting when the owner writes a primary task or note (Q28).

    Removes the need for a separate green Begin Session button while keeping
    End session handoff tracking intact. Preserves an already-open session's
    original ``session_start_iso``.
    """
    from lyceum.flow_carry import session_needs_handoff

    out = dict(state) if isinstance(state, dict) else {}
    p = (primary or "").strip()
    n = (notes or "").strip()
    out["session_primary_task"] = p
    out["session_notes"] = n
    if (p or n) and not session_needs_handoff(out):
        out["session_start_iso"] = now_iso
        out["session_start_date"] = today_iso
        out.pop("session_end_iso", None)
    return out


def loaded_primary_task(state: dict | None) -> str:
    """The primary task loaded into Session setup on open.

    Preserves the edited ``session_primary_task`` across restarts and falls
    back to ``next_session_primary_task`` from the previous handoff when no
    draft task is saved yet.
    """
    if not isinstance(state, dict):
        return ""
    cur = (state.get("session_primary_task") or "").strip()
    if cur:
        return cur
    return (state.get("next_session_primary_task") or "").strip()


def is_writable_mic_target(widget_state: str | None) -> bool:
    """False for disabled/readonly widgets so dictation never drops words silently."""
    st = ("" if widget_state is None else str(widget_state)).strip().lower()
    return st not in ("disabled", "readonly")


def opening_task(primary: str) -> str:
    """The one sentence a person can point to as today's task."""
    text = (primary or "").strip()
    if text:
        return text
    return "Name one task for this sitting."


def leftover_line(open_tasks: int, do_lines: int) -> str:
    """The two old counts, named as leftover. Empty when both are zero."""
    if open_tasks <= 0 and do_lines <= 0:
        return ""
    task_word = "task" if open_tasks == 1 else "tasks"
    line_word = "line" if do_lines == 1 else "lines"
    return (f"Leftover, not today's task: {open_tasks} open planner "
            f"{task_word}, {do_lines} Do Now {line_word}.")


def do_now_count_label(line_count: int) -> str:
    """The number beside the Do Now lines. It counts those lines."""
    n = max(0, int(line_count))
    word = "line" if n == 1 else "lines"
    return f"{n} {word}"


def treasury_is_peer(ideas_opened: bool) -> bool:
    """Treasury is a peer button only after Ideas has been opened."""
    return bool(ideas_opened)


def _item_text(line: str) -> str:
    s = (line or "").strip()
    if s.startswith("[ ]") or s.startswith("[x]") or s.startswith("[X]"):
        s = s[3:]
    elif s.startswith("•"):
        s = s[1:]
    return " ".join(s.lower().split())


def _contains_primary(item: str, key: str) -> bool:
    """True when normalized open-line text equals ``key``, repeats ``key``
    (even glued without spaces), or contains ``key`` as a whole phrase.

    Word-boundary guards protect unrelated words that merely share letters
    (e.g. primary 'Read' must never drop '[ ] Bread from the store').
    """
    if not key or not item:
        return False
    if item == key:
        return True
    if item.startswith(key) and key in item[len(key):]:
        return True
    prefix_guard = r"(?<!\w)" if (key[0].isalnum() or key[0] == "_") else ""
    suffix_guard = r"(?!\w)" if (key[-1].isalnum() or key[-1] == "_") else ""
    return re.search(prefix_guard + re.escape(key) + suffix_guard, item) is not None


def front_do_now(body: str, primary: str) -> str:
    """The Do Now body after Begin Session or Priority Table open/refocus."""
    text = body or ""
    primary = (primary or "").strip()
    if not primary:
        return text.rstrip("\n")
    key = " ".join(primary.lower().split())
    kept: list[str] = []
    seen: set[str] = set()
    for ln in text.splitlines():
        s = ln.strip()
        if s.startswith("[ ]") or s.startswith("•"):
            item = _item_text(ln)
            if _contains_primary(item, key) or item in seen:
                continue
            seen.add(item)
        kept.append(ln)
    while kept and not kept[0].strip():
        kept.pop(0)
    front = f"[ ] {primary}"
    if not kept:
        return front
    return front + "\n" + "\n".join(kept).rstrip("\n")


def matrix_ticker(block_n: int, today_n: int, best_n: int,
                  running: bool) -> str:
    """Words for the three matrix counts. Each number says what it counts."""
    state = "Running" if running else "Not running"
    return (f"{state}. Finished this block: {block_n}. "
            f"Finished today: {today_n}. "
            f"Most finished in one day: {best_n}.")
