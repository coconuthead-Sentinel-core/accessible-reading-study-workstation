"""Scroll-region fitting — GATE-12. Pure kernel, no Tk.

**The defect this file exists to prevent.** On 2026-12-04 the owner
reported that the City Gates board clipped its lower gates: Career and
Social could not be seen or operated, and *dragging the scrollbar to the
bottom did not reveal them.* The scrollbar was not broken. The
scrollregion was, and the bar was faithfully reporting it.

The mechanism is a trap specific to a frame inside a canvas window item:

    An item given an explicit height can no longer grow to its children.
    So when the content grows, the frame does NOT resize, its <Configure>
    never fires, and anything that recomputes the scrollregion from that
    event never runs.

The old code pinned a height on every canvas resize. Fired while the
dashboard was still short, it pinned the viewport height — and from then
on the dashboard was frozen at that size no matter what was built into
it. Reproduced headlessly at 955 px of content against a 598 px region:
357 px unreachable at full scroll.

**This was the second time.** The identical defect was found and fixed in
the Money hub on 2026-08-03 — *"the SPEND group sits below the fold…the
owner reported the audit unreachable."* That fix was applied to the one
canvas that failed and never became a rule. Under the shop's defect laws
a heuristic that misses twice becomes a contract, so the decision lives
here, is unit-tested, and is called rather than remembered.

    A scrolling region is sized by the CONTENT when the content is
    taller, and by the VIEWPORT when the viewport is taller — and it is
    recomputed whenever either one changes, not only when a frame
    happens to resize.
"""
from __future__ import annotations

#: What a canvas window item's `height` of zero means to Tk: *use the
#: window's own requested size.* This is the value that lets the frame
#: grow to its children, and the single most important number here.
NATURAL = 0


def pin_height(viewport_height: int, content_height: int,
               min_height: int = 0) -> int:
    """The height to set on the canvas window item.

    The frame should end up as tall as the tallest of three things: the
    viewport, the content, and any floor the panel insists on. The rule
    that matters is **which one wins**:

    - the CONTENT wins → return `NATURAL` (0), so the frame keeps its own
      requested size, grows with its children, and `bbox("all")` reports
      the truth. Pinning a number here is the GATE-12 freeze.
    - anything else wins → pin that number, so the frame stretches to
      fill. This preserves `expand=True` layout on a large window and was
      the only case the original code got right.

    `min_height` is the floor five Study panels were enforcing by hand as
    ``height=max(720, event.height)``. Written that way it silently
    becomes a CEILING on the content: a panel needing 900 px was pinned
    at 720 and the last 180 px could not be reached at any scroll
    position. Passing the floor here keeps the minimum and drops the
    ceiling.
    """
    try:
        view = int(viewport_height)
        content = int(content_height)
        floor = int(min_height)
    except (TypeError, ValueError):
        return NATURAL
    if view <= 0 or content <= 0:
        # Unmapped or mid-teardown: never pin a guess.
        return NATURAL
    floor = max(0, floor)
    target = max(view, content, floor)
    # Only the content case must stay unpinned -- that is the one where
    # the frame has to be free to grow.
    return NATURAL if target == content else target


def needs_update(current: int | None, wanted: int) -> bool:
    """True when the item's height must actually be changed.

    The caller re-enters on `<Configure>`, so writing an unchanged value
    would let a resize trigger a resize. Comparing first is what keeps
    the refresh from ping-ponging.
    """
    try:
        cur = NATURAL if current is None else int(float(current))
    except (TypeError, ValueError):
        return True
    return cur != wanted


def is_reachable(viewport_height: int, content_height: int,
                 region_height: int) -> bool:
    """Whether every pixel of the content can be scrolled to.

    The question the owner actually asked — *can I get to the Career
    Gate?* A region shorter than the content means some of it cannot be
    reached at any scroll position, which is the clipped-gates defect.
    """
    try:
        content = int(content_height)
        region = int(region_height)
        view = int(viewport_height)
    except (TypeError, ValueError):
        return False
    if content <= view:
        return True            # it all fits; no scrolling required
    return region >= content


def shortfall(content_height: int, region_height: int) -> int:
    """How many pixels of content are unreachable; 0 when none are.

    Used by the regression gate so a failure reports *357 px of gates*
    rather than a bare False.
    """
    try:
        gap = int(content_height) - int(region_height)
    except (TypeError, ValueError):
        return 0
    return max(0, gap)
