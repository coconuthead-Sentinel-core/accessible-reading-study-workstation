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
