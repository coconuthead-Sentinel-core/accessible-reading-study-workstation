"""Cognitive-load tiers — QA-19, pure kernel.

**The collision this file exists to end.** Before 2026-12-03 the reading
tiers were named ``GREEN`` / ``YELLOW`` / ``RED``, and ``GREEN`` meant the
HARDEST material (load 7-10). The Priority Matrix, in the same
application, uses GREEN for *Do Now* and RED for *Delegate*. So green
meant "go" on one tab and "hardest" on another, and red meant "hand it
off" on one and "easiest" on the other.

It was found because the owner asked whether the Card Grid should have a
SCHEDULE zone. Answering that required reading ``zone_for_load``, and the
inversion fell out. His A1 card — *"Riemann hypothesis, most famous
problem in all of math"* — was filed ``green``.

**The repair is to stop sharing the vocabulary, not to swap the colours.**
Aligning the two palettes would leave two unrelated systems speaking one
language and waiting to drift again. Load tiers are now ``LIGHT`` /
``MEDIUM`` / ``HEAVY``, which say what they measure. Colour remains as a
visual cue, but the WORD carries the meaning — the lesson of QA-22, where
colour alone was the whole signal.

Legacy tokens are accepted forever on read. A sidecar ``.meta.json`` next
to a book on disk may say ``GREEN`` for years, and a tier the app cannot
read is a book it cannot file.
"""
from __future__ import annotations

#: Canonical tiers, lightest first. Order is the display order.
TIERS = ("LIGHT", "MEDIUM", "HEAVY")

#: Inclusive cognitive-load range (1-10) for each tier.
RANGES = {"LIGHT": (1, 3), "MEDIUM": (4, 6), "HEAVY": (7, 10)}

#: The load a tier means when no number was given — the midpoint-ish
#: value the old code used, carried over unchanged so nothing re-tiers
#: itself on upgrade.
DEFAULT_LOAD = {"LIGHT": 2, "MEDIUM": 5, "HEAVY": 8}

#: What the old names meant, which is the whole point of the rename:
#: GREEN was the HARDEST tier, not the easiest.
LEGACY = {"GREEN": "HEAVY", "YELLOW": "MEDIUM", "RED": "LIGHT"}

#: Short human label. States the tier AND its load band, so the meaning
#: does not depend on remembering a scale.
LABEL = {
    "LIGHT":  "Light (load 1-3)",
    "MEDIUM": "Medium (load 4-6)",
    "HEAVY":  "Heavy (load 7-10)",
}

#: Visual cue only. Deliberately NOT green/yellow/red: reusing those
#: hues is what made one vocabulary read as two. Each is >= 4.5:1
#: against white, so a label on this swatch clears WCAG 1.4.3 AA.
COLOR = {
    "LIGHT":  "#0f766e",   # teal-700   —  5.47:1 vs white
    "MEDIUM": "#b45309",   # amber-700  —  5.02:1 vs white
    "HEAVY":  "#9f1239",   # rose-800   —  8.02:1 vs white
}

#: A glyph that is not a coloured dot, so the tier survives greyscale
#: and a screen reader (QA-22's lesson applied here on purpose).
EMOJI = {"LIGHT": "▁", "MEDIUM": "▄", "HEAVY": "█"}

#: The tier a brand-new item gets when nothing says otherwise.
#:
#: NOTE, recorded rather than changed: the old default was ``GREEN``,
#: i.e. HEAVY — every card and book defaulted to the HARDEST tier, with
#: a default load of 8. That is almost certainly not what anyone
#: intended; it simply read as innocuous while it was spelled "GREEN".
#: It is preserved here so this rename changes NOTHING about behaviour,
#: and flagged on the sweep board for the owner, because changing a
#: default changes how everything he files from now on is tiered, and
#: that is his call and not a rename's business.
DEFAULT = "HEAVY"


def normalize(zone, default: str = DEFAULT) -> str:
    """Any spelling of a tier -> a canonical tier.

    Accepts the canonical names, the legacy colour names, either case,
    and surrounding whitespace. Anything unrecognised returns `default`
    rather than raising, because this runs on data read from disk —
    a sidecar JSON file a user could have edited by hand.
    """
    key = str(zone or "").strip().upper()
    if key in TIERS:
        return key
    if key in LEGACY:
        return LEGACY[key]
    return default


def is_legacy(zone) -> bool:
    """True for an old colour-name tier. Used by the migration guard."""
    return str(zone or "").strip().upper() in LEGACY


def for_load(load) -> str:
    """Cognitive load (1-10) -> tier.

    Reads as plainly as it should have all along: the heaviest band is
    HEAVY. The old version returned GREEN here, and that single line is
    what made two tabs disagree about what green means.
    """
    try:
        n = int(load)
    except (TypeError, ValueError):
        return DEFAULT
    if n >= RANGES["HEAVY"][0]:
        return "HEAVY"
    if n >= RANGES["MEDIUM"][0]:
        return "MEDIUM"
    return "LIGHT"


def label(zone) -> str:
    """Display text for a tier, legacy spellings included."""
    return LABEL[normalize(zone)]


def sql_case(column: str = "zone") -> str:
    """A SQL CASE expression mapping legacy tokens to canonical ones.

    Used by the one-time migration. Built here so the mapping has
    exactly one definition — a second copy in a migration script is the
    copy that drifts.
    """
    whens = " ".join(f"WHEN '{old}' THEN '{new}'"
                     for old, new in LEGACY.items())
    valid = ",".join(f"'{t}'" for t in TIERS)
    return (f"CASE UPPER(TRIM({column})) {whens} "
            f"ELSE (CASE WHEN UPPER(TRIM({column})) IN ({valid}) "
            f"THEN UPPER(TRIM({column})) ELSE '{DEFAULT}' END) END")
