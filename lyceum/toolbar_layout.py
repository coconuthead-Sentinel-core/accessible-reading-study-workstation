"""Pure layout and geometry kernel for the Sentinel floating toolbar.

UI-free (no Tkinter, no Pillow). Governs the toolbar groups from the
accepted 2026-12-16 schematic plus the 2026-12-19 Batch 7 Row-2 upgrade:

    Tier 0: Dictate, Read, Voice
    Tier 1: Text, Actions, Toolbar, Focus

At 1097 px wide, Tier 0 fits on Row 1 and Tier 1 fits on Row 2.
At 760 px wide, Tier 0 wraps whole groups (Dictate + Read, then Voice)
and Tier 1 wraps cleanly whole-group without clipping. Every group in a
visual row shares the row's height so group outlines align cleanly.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Sequence


@dataclass(frozen=True)
class GroupSpec:
    """Metadata for one visual control group in the toolbar."""
    name: str
    tier: int
    controls: tuple[str, ...]


#: Canonical group order and visual tier assignment (Batch 7, Q45–Q46).
TOOLBAR_GROUPS: tuple[GroupSpec, ...] = (
    GroupSpec("Dictate", 0, ("Voice note", "Quality")),
    GroupSpec("Read", 0, ("Read", "Scope", "Highlight")),
    GroupSpec("Voice", 0, ("Voice", "Speed")),
    GroupSpec("Text", 1, ("A−", "A+", "Format")),
    GroupSpec("Actions", 1, ("Add", "Save", "Delete")),
    GroupSpec("Toolbar", 1, ("Tour", "Undock")),
    GroupSpec("Focus", 1, ("Focus",)),
)

GROUP_TIER_BY_NAME: dict[str, int] = {g.name: g.tier for g in TOOLBAR_GROUPS}


@dataclass(frozen=True)
class FocusBoxSpec:
    """DPI-scaled pixel geometry for the Row-2 Focus card inner box (Q48)."""
    width: int
    height: int
    wraplength: int
    max_lines: int = 2


def focus_box_geometry(
    linespace: int,
    char_width: int,
    lines: int = 2,
    chars_per_line: int = 43,
) -> FocusBoxSpec:
    """Compute DPI-safe Focus box width, height, and wraplength from font metrics.

    Avoids hardcoded unscaled pixel heights (like 38 px) that clip 2-line bold
    text under Windows High-DPI scaling (125%–200%).
    """
    ls = max(12, int(linespace))
    cw = max(6, int(char_width))
    n_lines = max(1, int(lines))
    cpl = max(24, int(chars_per_line))
    box_w = max(300, int(round(cw * cpl)))
    box_h = ls * n_lines + 8
    wrap_w = max(120, box_w - 12)
    return FocusBoxSpec(
        width=box_w,
        height=box_h,
        wraplength=wrap_w,
        max_lines=n_lines,
    )


def _trim_line_to_width(
    text: str,
    max_width: int,
    measure_fn: Callable[[str], int],
) -> str:
    """Trim ``text`` so ``trimmed + '…'`` fits inside ``max_width`` pixels."""
    ellipsis = "…"
    base = text.rstrip(" ,;:-")
    if base and measure_fn(base + ellipsis) <= max_width:
        return base + ellipsis
    # Drop whole trailing words first for clean readability.
    words = base.split(" ")
    while len(words) > 1:
        words.pop()
        cand = " ".join(words).rstrip(" ,;:-")
        if cand and measure_fn(cand + ellipsis) <= max_width:
            return cand + ellipsis
    # Fall back to character-level trim for a single giant token.
    lo, hi = 1, len(base)
    best = ""
    while lo <= hi:
        mid = (lo + hi) // 2
        cand = base[:mid].rstrip(" ,;:-")
        if cand and measure_fn(cand + ellipsis) <= max_width:
            best = cand + ellipsis
            lo = mid + 1
        else:
            hi = mid - 1
    return best or ellipsis


def fit_focus_lines(
    text: str,
    max_width: int,
    measure_fn: Callable[[str], int],
    max_lines: int = 2,
) -> str:
    """Wrap ``text`` onto at most ``max_lines`` lines using real pixel widths.

    Returns explicit newline-separated lines so Tk's Label height is bounded
    to ``max_lines`` and can never silently clip a 3rd line at any DPI.
    """
    clean = " ".join((text or "").split())
    if not clean:
        return ""
    limit = max(20, int(max_width))
    cap = max(1, int(max_lines))
    words = clean.split(" ")
    lines: list[str] = []
    idx = 0
    while idx < len(words) and len(lines) < cap:
        is_last = len(lines) == cap - 1
        cur = words[idx]
        idx += 1
        while idx < len(words):
            cand = f"{cur} {words[idx]}"
            if measure_fn(cand) <= limit:
                cur = cand
                idx += 1
            else:
                break
        if is_last and idx < len(words):
            cur = _trim_line_to_width(cur, limit, measure_fn)
        elif measure_fn(cur) > limit:
            cur = _trim_line_to_width(cur, limit, measure_fn)
        lines.append(cur)
    return "\n".join(lines)


def wrap_focus_full(
    text: str,
    max_width: int,
    measure_fn: Callable[[str], int],
    min_lines: int = 2,
    max_lines: int = 6,
) -> tuple[str, int]:
    """Wrap ``text`` cleanly across up to ``max_lines`` without early truncation.

    Batch 17 (#1): keeps the Focus card at its standard 2-line height for short
    tasks, and grows cleanly up to ``max_lines`` when the primary task is longer
    so the full sentence remains readable instead of cutting off with ``…``.
    Returns ``(wrapped_text, visible_line_count)``.
    """
    lo = max(1, int(min_lines))
    hi = max(lo, int(max_lines))
    clean = " ".join((text or "").split())
    if not clean:
        return "", lo
    wrapped = fit_focus_lines(clean, max_width, measure_fn, max_lines=hi)
    used = max(lo, min(hi, len(wrapped.splitlines())))
    return wrapped, used


def items_signature(
    strip_width: int,
    items: Sequence[FlowItem],
) -> tuple[int, tuple[tuple[str, int, int, int], ...]]:
    """Canonical layout signature for ``_FlowFrame`` child-settle detection (Q47).

    Tracks both strip width and every child's measured ``(key, w, h, tier)``
    so delayed geometry propagation in nested OptionMenu shells always triggers
    a re-placement even when overall bar height stays unchanged.
    """
    return (
        int(strip_width),
        tuple((it.key, int(it.width), int(it.height), int(it.tier)) for it in items),
    )


def format_focus_banner(
    task: str | None,
    active: bool,
    max_chars: int = 128,
) -> str:
    """Format the floating toolbar's Row-2 Focus card text (Q46).

    Fits cleanly inside a 2-line standard 10 pt card without growing toolbar
    height. Truncates cleanly on a word boundary when a task exceeds max_chars.
    """
    if not active:
        return "🎯 No active sitting — name your focus in Check-In"
    clean = " ".join((task or "").split())
    if not clean:
        return "🎯 Active sitting in progress"
    text = f"🎯 {clean}"
    limit = max(20, int(max_chars))
    if len(text) <= limit:
        return text
    clipped = text[: limit - 1].rsplit(" ", 1)[0].rstrip(" ,;:-")
    if len(clipped) < 12:
        clipped = text[: limit - 1].rstrip()
    return clipped + "…"


#: Toolbar chrome palette harmonized with sentinel_personal_development BG_PANEL (#1e293b).
CHROME_BG = "#1e293b"
CHROME_DIVIDER = "#334155"
GROUP_BORDER = "#5a6b84"
PICKER_BG = "#162033"
PICKER_HOVER_BG = "#1c2940"
PICKER_BORDER = "#4a5c78"
PICKER_HOVER_BORDER = "#64748b"
PILL_DARK_BG = "#26334a"
PILL_DARK_HOVER = "#31415e"
PILL_DARK_BORDER = "#526582"
PILL_ACTIVE_BG = "#334155"
PILL_ACTIVE_BORDER = "#cbd5e1"
LAMP_GREEN = "#22c55e"
LAMP_YELLOW = "#facc15"
LAMP_RED = "#ef4444"


@dataclass(frozen=True)
class FlowItem:
    """Input measurement for one wrapping group."""
    key: str
    width: int
    height: int
    tier: int = 0


@dataclass(frozen=True)
class PlacedItem:
    """Computed rectangle for one group inside the toolbar strip."""
    key: str
    x: int
    y: int
    width: int
    height: int
    row: int

    @property
    def right(self) -> int:
        return self.x + self.width

    @property
    def bottom(self) -> int:
        return self.y + self.height


@dataclass(frozen=True)
class BorderNotch:
    """Rounded group-box outline bounds and bottom-center title notch."""
    left: int
    top: int
    right: int
    bottom: int
    radius: int
    gap_left: int
    gap_right: int


def place_tiered_flow(
    items: Sequence[FlowItem],
    strip_width: int,
    hpad: int = 8,
    vpad: int = 6,
) -> tuple[list[PlacedItem], int]:
    """Lay out groups left-to-right, wrapping whole groups inside ``strip_width``.

    Rules:
    - A change in ``item.tier`` starts a new visual row so the speech/reading
      tier (Dictate, Read, Voice) stays cleanly above the Text + Actions tier.
    - Within a tier, an item wraps to a new row whenever adding it would pass
      ``strip_width - hpad``, except the first item on any row never wraps.
    - Every group on the same visual row receives that row's maximum height so
      the top and bottom group borders align across the row.

    Returns ``(placed_items, total_height)``.
    """
    if not items:
        return [], 2 * vpad

    limit = max(1, int(strip_width))
    rows: list[list[FlowItem]] = []
    current_row: list[FlowItem] = []
    cur_x = hpad
    prev_tier: int | None = None

    for item in items:
        w = max(1, int(item.width))
        tier_changed = prev_tier is not None and item.tier != prev_tier
        overflows = bool(current_row) and (cur_x + w > limit - hpad)
        if current_row and (tier_changed or overflows):
            rows.append(current_row)
            current_row = []
            cur_x = hpad
        current_row.append(item)
        cur_x += w + hpad
        prev_tier = item.tier

    if current_row:
        rows.append(current_row)

    placed: list[PlacedItem] = []
    y = vpad
    for row_idx, row_items in enumerate(rows):
        row_h = max(max(1, int(it.height)) for it in row_items)
        x = hpad
        for it in row_items:
            w = max(1, int(it.width))
            placed.append(PlacedItem(
                key=it.key,
                x=x,
                y=y,
                width=w,
                height=row_h,
                row=row_idx,
            ))
            x += w + hpad
        y += row_h + vpad

    return placed, y


def natural_tiered_size(
    items: Sequence[FlowItem],
    hpad: int = 8,
    vpad: int = 6,
) -> tuple[int, int]:
    """Return ``(width, height)`` when each tier sits on one horizontal row.

    Used when sizing an unconstrained floating Toplevel so the undocked bar
    opens in the compact two-row cockpit layout instead of one ultra-wide row.
    """
    if not items:
        return 2 * hpad, 2 * vpad

    tiers: list[list[FlowItem]] = []
    current: list[FlowItem] = []
    prev_tier: int | None = None
    for item in items:
        if current and prev_tier is not None and item.tier != prev_tier:
            tiers.append(current)
            current = []
        current.append(item)
        prev_tier = item.tier
    if current:
        tiers.append(current)

    max_w = 2 * hpad
    total_h = vpad
    for tier_items in tiers:
        tier_w = hpad + sum(max(1, int(it.width)) + hpad for it in tier_items)
        tier_h = max(max(1, int(it.height)) for it in tier_items)
        max_w = max(max_w, tier_w)
        total_h += tier_h + vpad
    return max_w, total_h


def row_keys(placed: Sequence[PlacedItem]) -> list[list[str]]:
    """Group placed item keys by visual row index, in top-to-bottom order."""
    by_row: dict[int, list[str]] = {}
    for p in placed:
        by_row.setdefault(p.row, []).append(p.key)
    return [by_row[r] for r in sorted(by_row)]


def group_border_geometry(
    box_width: int,
    box_height: int,
    label_width: int,
    label_height: int,
    radius: int = 8,
    label_pad: int = 6,
) -> BorderNotch:
    """Compute the rounded outline bounds and bottom-center title break.

    The bottom border runs horizontally through the vertical midpoint of the
    bottom title label, leaving a centered gap wide enough for the label text
    plus ``label_pad`` on each side.
    """
    w = max(8, int(box_width))
    h = max(8, int(box_height))
    left = 1
    top = 1
    right = max(left + 4, w - 2)
    half_lbl = max(4, int(label_height) // 2)
    bottom = max(top + 4, h - half_lbl - 1)
    r = max(2, min(int(radius), (right - left) // 3, (bottom - top) // 3))

    cx = w / 2.0
    half_gap = max(0, int(label_width)) / 2.0 + max(0, int(label_pad))
    min_x = left + r + 2
    max_x = right - r - 2
    if min_x >= max_x:
        gap_left = gap_right = int(round(cx))
    else:
        gap_left = max(min_x, min(max_x, int(round(cx - half_gap))))
        gap_right = max(gap_left, min(max_x, int(round(cx + half_gap))))

    return BorderNotch(
        left=left,
        top=top,
        right=right,
        bottom=bottom,
        radius=r,
        gap_left=gap_left,
        gap_right=gap_right,
    )
