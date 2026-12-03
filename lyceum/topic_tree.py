"""Topic hierarchy rules — QA-06, pure kernel.

The owner described the Topics list as "the main topic and a subtopic".
The table had no parent, so every row was a sibling and nothing expressed
containment. He ruled on 2026-12-03 that topics nest, and `topics` grew a
nullable `parent_id`.

The ORDER and INDENT of that list is pure logic, so it lives here and is
unit-tested without a display. The Tk shell only calls `order_for_display`
and draws what it returns.

**One level only.** He asked for a topic and a subtopic, not an outline.
A grandchild is clamped to depth 1 rather than refused, because a row the
list will not draw is a row he cannot find or fix.
"""
from __future__ import annotations

#: The deepest indent the list will draw. depth 0 = top level.
MAX_DEPTH = 1


def _clean(title) -> str:
    return " ".join((title or "").split())


def order_for_display(rows) -> list[tuple]:
    """Flatten topics into display order.

    ``rows``: iterable of ``(id, title, entry_count, parent_id)``.
    Returns ``[(id, title, entry_count, depth), …]`` — parents in
    alphabetical order, each followed by its children in alphabetical
    order.

    Four things are deliberate:

    * **An orphan is shown at top level.** If `parent_id` points at a
      topic that no longer exists, the row is drawn as a parent rather
      than hidden. A topic the list silently drops is a topic he cannot
      recover — and `ON DELETE SET NULL` means this should not happen,
      so if it ever does, the display must not be the thing that hides
      it.
    * **A cycle cannot hang the list.** A → B → A is broken by treating
      a row already placed as finished. The list renders; it does not
      spin.
    * **Self-parenting is ignored**, which is the one-row cycle.
    * **Depth is clamped to MAX_DEPTH**, so a grandchild appears beside
      its parent's children instead of vanishing.
    """
    items = []
    for r in rows:
        rid, title, count, parent = (list(r) + [None] * 4)[:4]
        items.append((rid, _clean(title), count, parent))

    by_id = {rid: (rid, t, c, p) for rid, t, c, p in items}

    def effective_parent(rid, parent):
        """The parent this row actually attaches to, or None for top level.

        Depth is NOT decided here -- `emit` clamps it to MAX_DEPTH. A
        grandchild therefore still appears under its own parent, just
        drawn at the same indent as its parent rather than one further
        in. That keeps the containment the user set while refusing to
        draw an outline deeper than he asked for.
        """
        if parent is None:
            return None
        if parent == rid:
            return None                    # self-parent: not a parent
        if parent not in by_id:
            return None                    # orphan: show at top level
        return parent

    children: dict[int, list] = {}
    tops = []
    for rid, title, count, parent in items:
        eff = effective_parent(rid, parent)
        if eff is None:
            tops.append((rid, title, count))
        else:
            children.setdefault(eff, []).append((rid, title, count))

    def alpha(seq):
        return sorted(seq, key=lambda x: (x[1].lower(), x[0]))

    out: list[tuple] = []
    placed: set = set()

    def emit(rid, title, count, depth):
        if rid in placed:                  # cycle guard
            return
        placed.add(rid)
        out.append((rid, title, count, min(depth, MAX_DEPTH)))
        for cid, ctitle, ccount in alpha(children.get(rid, [])):
            emit(cid, ctitle, ccount, depth + 1)

    for rid, title, count in alpha(tops):
        emit(rid, title, count, 0)

    # Anything a cycle kept out of the walk still gets drawn, at top
    # level. The list shows every row it was given, always.
    for rid, title, count, _p in items:
        if rid not in placed:
            placed.add(rid)
            out.append((rid, title, count, 0))
    return out


def indent_label(title: str, count, depth: int) -> str:
    """The list line for one topic.

    A child is marked with `└` as well as indented. Indentation alone
    conveys the relationship by position only, which is the same mistake
    as conveying state by colour alone (QA-22) — the marker is readable
    text, so the structure survives a screen reader and a narrow pane.
    """
    if depth <= 0:
        return f" {title}  ({count})"
    return f"     └ {title}  ({count})"


def eligible_parents(rows, topic_id) -> list[tuple]:
    """Topics that `topic_id` may be filed under — ``[(id, title), …]``.

    Excludes itself, and excludes any topic that already has a parent,
    because the hierarchy is one level deep. Returning a short honest
    list is better than offering a choice the schema will not honour.
    """
    out = []
    for r in rows:
        rid, title, _count, parent = (list(r) + [None] * 4)[:4]
        if rid == topic_id:
            continue
        if parent is not None and parent != rid:
            continue                       # already a child; cannot nest
        out.append((rid, _clean(title)))
    return sorted(out, key=lambda x: (x[1].lower(), x[0]))


def would_orphan_children(rows, topic_id) -> list[tuple]:
    """Children of `topic_id` — ``[(id, title), …]``.

    The caller SAYS what a delete will do to them before doing it. The
    schema's `ON DELETE SET NULL` promotes them to top level rather than
    deleting them, which is the safe behaviour, but it is not the
    behaviour a user assumes, so it has to be stated.
    """
    out = []
    for r in rows:
        rid, title, _count, parent = (list(r) + [None] * 4)[:4]
        if parent == topic_id and rid != topic_id:
            out.append((rid, _clean(title)))
    return sorted(out, key=lambda x: (x[1].lower(), x[0]))
