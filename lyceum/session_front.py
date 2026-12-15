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

PLANNING_NEXT = "Planning is next. Open Ideas."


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


def front_do_now(body: str, primary: str) -> str:
    """The Do Now body after Begin Session."""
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
            if item == key or item in seen:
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
