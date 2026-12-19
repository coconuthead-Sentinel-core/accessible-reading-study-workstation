"""Label and preview fitting — QA-03, QA-11, QA-16. Pure kernel.

**The convention this file exists to enforce.** Six findings in the
December 2026 sweep are one defect wearing six coats: *the interface says
more than it can show, or more than it means.*

- QA-03: the microphone button renders `Voice not` — the control was
  sized for "Voice" and later told to say "Voice note".
- QA-03: the voice picker overflows into the control beside it on a long
  SAPI name like "Windows: Microsoft David Desktop".
- QA-11: an auto-stamped title reads `Mon Nov 16, 2026 · 21:23 —`. The
  template appends a separator expecting a title after it; none was
  typed and the dash was left hanging.
- QA-16: the Journal list computes a 36-character preview and displays
  about twenty of them, in a pane that cannot be widened.

Each was filed as cosmetic. Together they are a rule the shell did not
have, so the board's instruction was to fix them as **one convention and
not six patches**:

    A label is shown at a width it can be READ at, a cut is shown as a
    cut, and a separator is drawn only when both of its sides exist.

Three small functions, so the rule is applied by the program rather than
remembered by whoever edits the next line.
"""
from __future__ import annotations

#: Shown where a string was cut, so truncation is visible rather than
#: silent. A preview that just stops is indistinguishable from an entry
#: that is genuinely that short -- which is how QA-16 read on screen.
ELLIPSIS = "…"

#: Characters a template may leave dangling when the part after them was
#: never typed. Em dash, en dash, hyphen, the middle dot this shell uses
#: between a date and a time, colon, comma, semicolon, slash, pipe.
SEPARATORS = "—–-·:,;/|"


def fit(text: str, width: int, ellipsis: str = ELLIPSIS) -> str:
    """`text` shortened to at most `width` characters, cut marked.

    The ellipsis is counted INSIDE the budget, so the result never
    exceeds `width`. A control sized for 20 characters that is handed a
    21-character string shows 19 and a mark, not 21 characters with the
    last two painted over the widget beside it.
    """
    s = "" if text is None else str(text)
    if width is None or width <= 0:
        return ""
    if len(s) <= width:
        return s
    keep = width - len(ellipsis)
    if keep <= 0:
        # No room for even the mark: give back as much text as fits,
        # since a bare ellipsis says less than one letter would.
        return s[:width]
    return s[:keep].rstrip() + ellipsis


def widest(labels) -> int:
    """The longest label a control will ever be asked to show.

    QA-03's mechanism exactly: `mic_btn` was created saying "🎤  Voice"
    and later reconfigured to "🎤  Voice note" and "■  Stop mic". Inside
    a PanedWindow the pane keeps the width it was given, so the longest
    state is the one that clips. Sizing from this function instead of
    from the first label means a state added later cannot clip either.
    """
    return max((len(str(x)) for x in labels if x is not None), default=0)


def display_width(text: str) -> int:
    """Approximate display cell width for Tk controls holding wide emojis (Q35).

    Tk OptionMenu `width` counts average ASCII character cells, whereas emoji
    pictographs (🐢, 🐇, etc.) occupy ~2 cells in Segoe UI. Counting codepoints
    >= U+2600 as 2 cells (and ignoring zero-width joiners/variation selectors)
    prevents Speed labels like '🐢 Slowest' and '🐇 Faster' from clipping their
    final letter under the dropdown chevron.
    """
    total = 0
    for ch in "" if text is None else str(text):
        if ch in ("\ufe0e", "\ufe0f", "\u200d"):
            continue
        total += 2 if ord(ch) >= 0x2600 else 1
    return total


def widest_display(labels) -> int:
    """Maximum emoji-aware display width across all labels a control shows."""
    return max((display_width(x) for x in labels if x is not None), default=0)


def clean_title(title: str) -> str:
    """A title with no dangling separator and no doubled spacing.

    QA-11. The stamp has to END in a separator -- it is prefilled into an
    entry box and the user types after it, so there is nowhere else to
    put one. The repair therefore belongs at SAVE, not at prefill: if
    nothing was typed, the separator had nothing to separate and comes
    off. If something was typed, it stays.

    Leading separators are left alone. A title the user deliberately
    began with a dash is their business.
    """
    s = "" if title is None else str(title)
    s = " ".join(s.split())
    while s and s[-1] in SEPARATORS:
        s = s[:-1].rstrip()
    return s


def preview(body: str, width: int) -> str:
    """One line of `body`, fitted to a list that is `width` wide.

    QA-16. Newlines and runs of whitespace collapse first, so a note
    that starts with a blank line previews as its first real words
    rather than as nothing -- then the result is fitted, with the cut
    marked.
    """
    return fit(" ".join(("" if body is None else str(body)).split()), width)

def wrap(text: str, width: int) -> list:
    """`text` broken into lines of at most `width` characters.

    GATE-06. A `tk.Listbox` row cannot wrap, so a sentence longer than
    the box simply stops: the owner's goals pane read *"No goals behind
    the 💰 Financ"*. `fit` would make that cut honest — but an
    INSTRUCTION that has been cut is still useless, and this sentence
    exists to tell him what to do next. So it is broken across rows
    instead of shortened.

    Words longer than `width` are split rather than allowed to overflow,
    because a row that overflows is the defect this prevents.
    """
    words = ("" if text is None else str(text)).split()
    if width is None or width <= 0:
        return []
    lines, cur = [], ""
    for word in words:
        while len(word) > width:
            if cur:
                lines.append(cur)
                cur = ""
            lines.append(word[:width])
            word = word[width:]
        if not cur:
            cur = word
        elif len(cur) + 1 + len(word) <= width:
            cur += " " + word
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines
