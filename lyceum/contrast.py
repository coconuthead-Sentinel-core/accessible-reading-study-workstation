"""WCAG 2.1 contrast arithmetic — QA-20, pure kernel.

**The finding.** Ten of sixteen accent colours failed WCAG 1.4.3
Contrast (Minimum) at the size actually shipped. The owner raised it
himself, asking whether the similar blues were a defect and whether
button colour and size met what Britain, Scotland and Germany publish
for dyslexia, ADHD, dysgraphia and autism. He called it "maybe cosmetic".
It was not: `ACCENT_MIC` at 2.77:1 against white failed even the relaxed
large-text floor.

**Why the fix is the INK and not the fills.** The obvious repair is to
darken the failing colours until white labels pass. That trades one
failure for another — the page is already near-black, so every step
darker pushes the button toward 1.4.11 Non-text Contrast failure against
its own background. The board recorded the trap precisely: *"Raising one
ratio lowers the other, so a fix must satisfy both at once or it will
merely move the failure."*

Measuring both directions showed a better answer. Nine of the ten
failures are BRIGHT colours, and a bright fill carrying a NEAR-BLACK
label passes 1.4.3 comfortably **and** passes 1.4.11 against the dark
page, because brightness is exactly what the page lacks. So the hues stay
— every colour-coded meaning the owner assigned survives — and the label
ink is chosen by measurement instead of habit.

**Why this is a kernel.** The shell had `fg="white"` written at 175 call
sites. A rule applied 175 times by hand is 175 chances to get it wrong;
applied once in a function it is a rule. And because it is computed from
the WCAG formula rather than from a hand-written table, a colour added
later cannot quietly ship below the line.
"""
from __future__ import annotations

#: WCAG 1.4.3 Contrast (Minimum), AA. 4.5:1 for normal text; 3:1 only
#: for LARGE text, which the spec defines as >= 18pt regular or >= 14pt
#: bold. This shell's buttons are 11pt bold and its tab bar 9pt bold —
#: both BELOW the large-text threshold, so 4.5:1 is the applicable
#: figure here and 3:1 is not available as a shortcut.
AA_TEXT = 4.5

#: WCAG 1.4.3 for large text, kept for the rare oversized heading.
AA_LARGE_TEXT = 3.0

#: WCAG 1.4.11 Non-text Contrast, AA — a control's own visual boundary
#: against what is behind it.
AA_NON_TEXT = 3.0

#: The point at which bold text counts as "large" for 1.4.3.
LARGE_BOLD_PT = 14

#: The point at which regular text counts as "large" for 1.4.3.
LARGE_REGULAR_PT = 18


def _channel(value: int) -> float:
    """One sRGB channel, linearised. WCAG 2.1 relative-luminance step."""
    c = value / 255.0
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def rgb(color: str) -> tuple[int, int, int]:
    """'#rrggbb' (or 'rrggbb', or '#rgb') -> (r, g, b)."""
    h = str(color).strip().lstrip("#")
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    if len(h) != 6:
        raise ValueError(f"not a hex colour: {color!r}")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))  # type: ignore


def relative_luminance(color: str) -> float:
    """WCAG 2.1 relative luminance, 0.0 (black) to 1.0 (white)."""
    r, g, b = (_channel(v) for v in rgb(color))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(a: str, b: str) -> float:
    """Contrast ratio between two colours, 1.0 to 21.0. Order-free."""
    la, lb = relative_luminance(a), relative_luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def required_ratio(point_size: float, bold: bool = False) -> float:
    """The 1.4.3 AA figure that applies at a given type size.

    Written as a function so no call site has to remember whether 11pt
    bold counts as large. It does not.
    """
    threshold = LARGE_BOLD_PT if bold else LARGE_REGULAR_PT
    return AA_LARGE_TEXT if point_size >= threshold else AA_TEXT


def ink_for(background: str, light: str = "#ffffff",
            dark: str = "#0f172a",
            fallback: str | None = None) -> str:
    """The label colour that reads best on `background`.

    Returns whichever of `light` / `dark` has the higher contrast ratio.
    `dark` defaults to the shell's own BG_DARK rather than pure black, so
    a dark label still belongs to the palette instead of looking like a
    hole in it.

    This is the whole QA-20 fix in one function: the ink follows the
    measurement, not the habit.

    **Why there is a fallback.** This runs at over two hundred call
    sites, and a dozen of them are handed a colour that came from a
    data table rather than from the palette. Tk also accepts names
    like ``"red"``, which this module cannot measure. A helper applied
    that widely must not be able to take the window down over a
    colour, so an unmeasurable background returns `fallback`
    (default: `light` -- the ink every one of those sites used before
    QA-20). That is a graceful default, not a silent decline: the ink
    is no worse than what shipped, and nothing is concealed, because
    `audit` still reports an unmeasurable colour to the gate.
    """
    try:
        lit = ratio(background, light)
        drk = ratio(background, dark)
    except (ValueError, TypeError, AttributeError):
        return light if fallback is None else fallback
    return light if lit >= drk else dark


def passes_text(background: str, foreground: str,
                point_size: float = 11, bold: bool = True) -> bool:
    """Does this label clear 1.4.3 AA at the size it is actually drawn?"""
    return ratio(background, foreground) >= required_ratio(point_size, bold)


def passes_non_text(fill: str, behind: str) -> bool:
    """Does this control clear 1.4.11 AA against what is behind it?"""
    return ratio(fill, behind) >= AA_NON_TEXT


def audit(palette: dict, behind: str = "#1e293b",
          point_size: float = 11, bold: bool = True) -> dict:
    """Measure a whole palette at once.

    ``palette``: ``{name: hex}``. Returns ``{name: {...}}`` carrying the
    best available ink, both ratios, and whether each criterion passes.
    Used by the regression gate so the palette is re-measured from the
    formula on every run rather than trusted to a table somebody typed.
    """
    out = {}
    for name, hexv in palette.items():
        chosen = ink_for(hexv)
        try:
            text_ratio = ratio(hexv, chosen)
            non_text_ratio = ratio(hexv, behind)
        except (ValueError, TypeError, AttributeError):
            # `ink_for` degrades quietly so a stray colour cannot crash a
            # window. An audit must do the opposite and SAY so, or the
            # gate would read a colour it could not measure as a pass.
            out[name] = {
                "hex": hexv,
                "ink": chosen,
                "measurable": False,
                "text_ratio": None,
                "non_text_ratio": None,
                "passes_text": False,
                "passes_non_text": False,
            }
            continue
        out[name] = {
            "hex": hexv,
            "ink": chosen,
            "measurable": True,
            "text_ratio": text_ratio,
            "non_text_ratio": non_text_ratio,
            "passes_text": passes_text(hexv, chosen, point_size, bold),
            "passes_non_text": passes_non_text(hexv, behind),
        }
    return out

def readable_on(colour: str, background: str, target: float = AA_TEXT,
                fallback: str = "#ffffff") -> str:
    """`colour` lightened or darkened until it is READABLE as text on
    `background`, keeping its hue so the colour code still reads.

    GATE-02. The seven gate colours are chosen to work as FILLS, with
    measured ink on top. Printing them as TEXT on the near-black panel
    is a different question entirely, and every one of them failed:

        mental 3.33  spiritual 2.51  physical 3.56  family 3.45
        financial 3.63  career 1.91  social 2.96        (AA needs 4.5)

    Career at 1.91:1 was close to invisible. A colour code that cannot
    be read is not a colour code, so each gate gets a text-weight
    variant of its own hue rather than a different hue or a flat
    override -- the F1 law is that an area wears ONE colour everywhere,
    and this keeps that true while making it legible.

    Walks lightness in small steps away from the background and returns
    the first value that clears `target`. Falls back to white (or
    `fallback`) if the hue cannot reach it at any lightness, which is
    better than silently returning something unreadable.
    """
    import colorsys
    try:
        r, g, b = rgb(colour)
        bg_lum = relative_luminance(background)
    except (ValueError, TypeError, AttributeError):
        return fallback
    h, l, sat = colorsys.rgb_to_hls(r / 255.0, g / 255.0, b / 255.0)
    # Move AWAY from the background: lighter on a dark page, darker on
    # a light one.
    lighten = bg_lum < 0.5
    steps = 100
    best = None
    for i in range(steps + 1):
        trial_l = (l + (1.0 - l) * (i / steps)) if lighten             else (l * (1 - i / steps))
        rr, gg, bb = colorsys.hls_to_rgb(h, trial_l, sat)
        candidate = "#%02x%02x%02x" % (round(rr * 255), round(gg * 255),
                                       round(bb * 255))
        try:
            if ratio(candidate, background) >= target:
                best = candidate
                break
        except (ValueError, TypeError):
            continue
    return best or fallback
