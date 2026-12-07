"""Window geometry: remember where a room was put, and refuse to remember
a geometry that undoes the reason the room has a size at all.

Why this module exists
----------------------
Four rooms shipped the same three defects independently: each opened
dead-centre at a hard-coded size large enough to cover the workspace behind
it, and none remembered where the owner dragged it. The ⏱ Winner's Time Log
was fixed first, in place; the 🪞 Review, 🎯 Lead/Lag and 📅 Streak Tracker
rooms then turned up with byte-similar code. That is the point at which a
repeated patch becomes a shared contract.

Two rules are encoded here and they are not obvious:

1. **A saved position is clamped to the screen in use.** A geometry saved
   while a second monitor was attached will strand the window off-screen
   when that monitor is gone, with no way to drag it back.

2. **A maximized geometry is never saved.** These rooms are deliberately
   sized *not* to cover the workspace. Persisting a zoomed size silently
   undoes that design on the next open, and one maximize to read a chart is
   not a statement of preference. "Near-fullscreen" counts as zoomed, because
   a window dragged to fill the screen is the same act as pressing maximize.

Pure: no Tk, no I/O. The caller supplies the screen size and the geometry
string; this module only decides.
"""

from __future__ import annotations

import re
from typing import NamedTuple, Optional

GEOMETRY_RE = re.compile(r"(\d+)x(\d+)\+(-?\d+)\+(-?\d+)")

# A window whose width is within this many pixels of the screen (or whose
# height is within the vertical margin) is treated as maximized in practice,
# whether or not the window manager reports state() == "zoomed".
FULLSCREEN_MARGIN_W = 60
FULLSCREEN_MARGIN_H = 90


class Geometry(NamedTuple):
    w: int
    h: int
    x: int
    y: int

    def to_str(self) -> str:
        return "%dx%d+%d+%d" % (self.w, self.h, self.x, self.y)


def parse(geo: Optional[str]) -> Optional[Geometry]:
    """Parse a Tk geometry string. Returns None for anything unparseable,
    which includes None, '' and the '1x1+0+0' Tk reports before a window has
    been mapped."""
    if not isinstance(geo, str):
        return None
    m = GEOMETRY_RE.fullmatch(geo.strip())
    if not m:
        return None
    w, h, x, y = (int(g) for g in m.groups())
    if w <= 1 or h <= 1:
        return None
    return Geometry(w, h, x, y)


def clamp(geo: Geometry, screen_w: int, screen_h: int,
          min_w: int, min_h: int) -> Geometry:
    """Fit a geometry onto the screen in use, never below the content floor."""
    w = max(min_w, min(geo.w, screen_w))
    h = max(min_h, min(geo.h, screen_h))
    x = max(0, min(geo.x, max(0, screen_w - w)))
    y = max(0, min(geo.y, max(0, screen_h - h)))
    return Geometry(w, h, x, y)


def is_fullscreen(geo: Geometry, screen_w: int, screen_h: int) -> bool:
    """True when this geometry fills the screen in practice."""
    return (geo.w >= screen_w - FULLSCREEN_MARGIN_W
            or geo.h >= screen_h - FULLSCREEN_MARGIN_H)


def should_remember(geo: Optional[str], screen_w: int, screen_h: int,
                    zoomed: bool = False) -> Optional[str]:
    """What to persist for this window, or None to persist nothing.

    None is returned for an unparseable geometry, for a window the window
    manager reports as zoomed, and for one that fills the screen anyway.
    """
    g = parse(geo)
    if g is None:
        return None
    if zoomed:
        return None
    if is_fullscreen(g, screen_w, screen_h):
        return None
    return g.to_str()


def place(saved: Optional[str], screen_w: int, screen_h: int,
          default_w: int, default_h: int, min_w: int, min_h: int,
          corner: str = "center") -> Geometry:
    """Where to open this room.

    `saved` wins when it parses, clamped to the screen in use. Otherwise the
    default size is fitted to the screen and parked at `corner`:

    - "center"     — the historical behaviour, for rooms meant to be worked in
    - "lower-left" — for rooms consulted *while* reading something behind them
    """
    g = parse(saved)
    if g is not None and is_fullscreen(g, screen_w, screen_h):
        # A fullscreen geometry is REFUSED on read as well as on write.
        #
        # should_remember() stops new ones being stored, but a fix on the
        # write path is invisible to values that predate it -- the same
        # half-fix shape this sweep keeps turning up (GATE-08's unnormalised
        # dates, GATE-14's duplicate snapshots). The owner's stored
        # time_log_geometry was "1894x860+1+71", saved by the old code, so
        # honouring it would have reopened the room full-screen over the
        # workspace for ever and the guard would have looked like it worked.
        # One stale value is cleared the first time the room opens.
        g = None
    if g is not None:
        return clamp(g, screen_w, screen_h, min_w, min_h)

    w = max(min_w, min(default_w, max(min_w, screen_w - 80)))
    h = max(min_h, min(default_h, max(min_h, screen_h - 110)))
    if corner == "lower-left":
        x, y = 40, max(0, screen_h - h - 120)
    elif corner == "upper-left":
        x, y = 40, 40
    else:
        x = max(0, (screen_w - w) // 2)
        y = max(0, (screen_h - h) // 2 - 24)
    return clamp(Geometry(w, h, x, y), screen_w, screen_h, min_w, min_h)
