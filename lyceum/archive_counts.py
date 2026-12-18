"""Archive the two first-screen counts.

Today's march is the open planner rows for today.
Do Now is the open lines in that quadrant.
Those lines are copied onto an archive record and leave the active
count. Nothing is deleted.

Pseudocode
    open Do Now lines leave the body
    every other line stays
    open planner ids are marked archived
    both counts are read again from what remains
"""
from __future__ import annotations

ARCHIVE_BUTTON = "Archive leftover work"
VIEW_ARCHIVE_BUTTON = "🗃 View archive"


def has_leftover_work(open_tasks: int, do_lines: int) -> bool:
    """True when at least one leftover planner task or Do Now line exists."""
    return max(0, int(open_tasks)) > 0 or max(0, int(do_lines)) > 0


def format_archive_row(source: str, body: str, archived_at: str) -> str:
    """One scannable line for the Archive viewer listbox."""
    src = (source or "").strip().lower()
    tag = "Do Now" if src == "do_now" else ("Planner" if src == "planner" else (src or "Item"))
    day = (archived_at or "").strip()[:10] or "undated"
    snippet = " ".join((body or "").split())
    if len(snippet) > 96:
        snippet = snippet[:93].rstrip() + "..."
    if not snippet:
        snippet = "(empty)"
    return f"[{tag}]  {day}  —  {snippet}"


def _norm_do_text(line: str) -> str:
    s = (line or "").strip()
    if s.startswith("[ ]") or s.startswith("[x]") or s.startswith("[X]"):
        s = s[3:]
    elif s.startswith("•"):
        s = s[1:]
    return " ".join(s.lower().split())


def restore_do_now_line(existing_body: str, archived_line: str) -> tuple[str, bool]:
    """Restore an archived Do Now line cleanly without duplicating an existing open line.

    Returns ``(updated_body, added)``. Empty archived lines return unchanged with ``False``.
    """
    raw = (archived_line or "").strip()
    if not raw:
        return (existing_body or "").rstrip("\n"), False
    line = raw if is_open_do_line(raw) else f"[ ] {raw}"
    key = _norm_do_text(line)
    existing_lines = [ln for ln in (existing_body or "").splitlines()]
    while existing_lines and not existing_lines[0].strip():
        existing_lines.pop(0)
    while existing_lines and not existing_lines[-1].strip():
        existing_lines.pop()
    for ln in existing_lines:
        if is_open_do_line(ln) and _norm_do_text(ln) == key:
            return "\n".join(existing_lines), False
    existing_lines.append(line)
    return "\n".join(existing_lines), True


def archive_viewer_summary(count: int) -> str:
    """Header count line for the Archive viewer dialog."""
    n = max(0, int(count))
    if n == 0:
        return "Archive is empty."
    word = "item" if n == 1 else "items"
    return f"{n} archived {word} saved inside Sentinel. Select one to restore or delete."


def is_open_do_line(line: str) -> bool:
    s = (line or "").strip()
    return s.startswith("•") or s.startswith("[ ]")


def split_do_now(body: str) -> tuple[str, list[str]]:
    """Return (body that stays, open lines that leave the count)."""
    stay: list[str] = []
    gone: list[str] = []
    for ln in (body or "").splitlines():
        if is_open_do_line(ln):
            gone.append(ln.strip())
        else:
            stay.append(ln)
    while stay and not stay[0].strip():
        stay.pop(0)
    while stay and not stay[-1].strip():
        stay.pop()
    return "\n".join(stay), gone


def open_planner_ids(rows) -> list[int]:
    """rows are (id, done). Done rows stay on the day."""
    ids: list[int] = []
    for row in rows:
        if row[1]:
            continue
        ids.append(int(row[0]))
    return ids


def archive_status(do_lines: int, planner_rows: int) -> str:
    """The sentence after the counts have been read again."""
    if do_lines <= 0 and planner_rows <= 0:
        return ("Nothing to archive. Today's march is 0 open tasks. "
                "Do Now holds 0 items.")
    d = "line" if do_lines == 1 else "lines"
    p = "task" if planner_rows == 1 else "tasks"
    return (f"Archived {do_lines} Do Now {d} and "
            f"{planner_rows} open planner {p}. "
            "Today's march is 0 open tasks. Do Now holds 0 items.")
