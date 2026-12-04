"""Goal check-in integrity — GATE-07. Pure kernel, no database.

**The defect this file exists to prevent.** On 2026-12-04 the owner
created one goal ("get my Certified Nurses Assistant Certification
renewed"), logged exactly one check-in against it, and was shown a
progress graph with a dozen points running back to June. The application
was not failing to state something true; it was **stating something
false, as his own history.**

Three links, all confirmed in the live database:

1. `goal_checkins` declared no `FOREIGN KEY` and no `ON DELETE CASCADE`,
   so deleting a goal left its check-ins behind.
2. `id INTEGER PRIMARY KEY` is the SQLite rowid, and the rowid is
   **reused** when the highest row is deleted — so a new goal can be
   born holding a dead goal's number.
3. Nothing checked whether rows already existed for that id, so the new
   goal adopted them, and the graph, the progress figure and the
   accountability maths all read a stranger's data.

At the time of the repair the live database held 49 check-ins: **25
orphaned** and **23 adopted across BOTH surviving goals** — twelve on
"Keep the home where it sits" and eleven on the CNA goal. Exactly one of
the 49 was real.

**Why a kernel.** The classification decides what gets deleted from the
owner's own records, so it is written where it can be tested exhaustively
rather than trusted inside a migration that runs once.

    A check-in belongs to a goal only if that goal still exists AND the
    goal already existed when the check-in was logged. Anything else is
    evidence about a goal that is gone, and is reported, exported and
    removed — never silently shown as his.
"""
from __future__ import annotations

#: The row references a goal id that no longer exists. Unambiguous: the
#: goal was deleted and the cascade that should have taken these rows
#: with it was never declared.
ORPHAN = "orphan"

#: The row is attached to a goal that EXISTS but was created after the
#: row was logged. This is the one that reaches the screen, because the
#: goal is live and the graph draws it.
ADOPTED = "adopted"

#: The row is genuinely this goal's own history.
SOUND = "sound"


def _date(stamp) -> str:
    """The YYYY-MM-DD part of a timestamp, however it was written.

    The two columns disagree about format — `created_at` is a full ISO
    timestamp (`2026-12-04T02:44:51.514141`) while `logged_at` is often
    just a date. Comparing the raw strings would read `2026-12-04` as
    EARLIER than `2026-12-04T02:44:51`, and would silently classify a
    goal's own first check-in as adopted.
    """
    if stamp is None:
        return ""
    s = str(stamp).strip()
    if not s:
        return ""
    for sep in ("T", " "):
        if sep in s:
            s = s.split(sep, 1)[0]
            break
    return s[:10]


def classify(goal_id, logged_at, goals: dict) -> str:
    """One of ORPHAN / ADOPTED / SOUND for a single check-in.

    `goals` maps existing goal id -> its `created_at`.
    """
    if goal_id not in goals:
        return ORPHAN
    born = _date(goals[goal_id])
    seen = _date(logged_at)
    if not born or not seen:
        # Cannot establish the order, so do not accuse the row. A false
        # ADOPTED deletes real history; a false SOUND merely leaves a
        # row that the foreign key will police from now on.
        return SOUND
    return ADOPTED if seen < born else SOUND


def audit(checkins, goals: dict) -> dict:
    """Split `checkins` into the three classes.

    `checkins` is an iterable of (id, goal_id, value, logged_at).
    Returns {ORPHAN: [...], ADOPTED: [...], SOUND: [...]}.
    """
    out = {ORPHAN: [], ADOPTED: [], SOUND: []}
    for row in checkins:
        # A str is indexable and has a length, so `row[1]` on "junk"
        # quietly yields "u" instead of raising -- a malformed row would
        # be classified rather than skipped. Check the SHAPE, not the
        # success of an index.
        if isinstance(row, (str, bytes)) or not isinstance(row, (tuple, list)):
            continue
        if len(row) < 4:
            continue
        goal_id, logged_at = row[1], row[3]
        out[classify(goal_id, logged_at, goals)].append(tuple(row[:4]))
    return out


def removable(checkins, goals: dict) -> list:
    """Every row that must not be shown as this owner's history.

    Orphans and adopted rows together, in id order — the exact set the
    migration deletes, and the exact set the export must contain first.
    """
    found = audit(checkins, goals)
    return sorted(found[ORPHAN] + found[ADOPTED], key=lambda r: r[0])


def export_lines(checkins, goals: dict) -> list:
    """The export, as lines, written BEFORE anything is deleted.

    Per shop law a confirmation names what goes. This is that naming, in
    a form the owner can read and keep: every removed row with its class,
    its original goal id, its value and its date.
    """
    found = audit(checkins, goals)
    gone = sorted(found[ORPHAN] + found[ADOPTED], key=lambda r: r[0])
    lines = [
        "# Goal check-ins removed by the GATE-07 repair",
        "",
        "These rows were displayed as your own progress and were not.",
        "They are listed here in full before deletion so nothing is lost.",
        "",
        f"- orphaned (their goal was deleted): {len(found[ORPHAN])}",
        f"- adopted (shown under a goal created later): {len(found[ADOPTED])}",
        f"- kept as genuine history: {len(found[SOUND])}",
        "",
        "| row id | goal id | class | value | logged |",
        "|---|---|---|---|---|",
    ]
    for rid, gid, value, logged in gone:
        cls = classify(gid, logged, goals)
        lines.append(f"| {rid} | {gid} | {cls} | {value} | {_date(logged)} |")
    if not gone:
        lines.append("| — | — | nothing to remove | — | — |")
    return lines
