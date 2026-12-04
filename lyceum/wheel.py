"""The board's opening move — GATE-01, GATE-02. Pure kernel, no Tk.

**How the game is actually played**, in the owner's own words
(2026-12-04): *"You set your board and then you go with the lowest one —
my three lowest ones — and then you pick one of those three and start
with that."*

The whole design exists because people will not talk about money, health
or family directly, so the board makes the choice for them. **Reading
off the three weakest areas is the opening move of the entire
application**, and the code could not do it:

    lo = min(v for _, v in vals)
    weak = [label for label, v in vals if v == lo]

`min` returns the single lowest value and `weak` collects only what ties
with it exactly, so a board of Financial 3, Physical 4, Social 5 and the
rest 8 answered **"Financial"** — one gate, where the game needs three.
A board scored evenly at 7 answered with all seven.

    The board offers a SHORTLIST, not a winner: the lowest `n`, plus
    anything tied with the last of them, so no gate is cut from the list
    by an arbitrary ordering of equals.

The ordering matters beyond the count. Ties are broken by the board's own
area order rather than by sorting labels, so the same scores always
produce the same list in the same sequence — a shortlist that reshuffles
between redraws is one the user cannot trust or remember.
"""
from __future__ import annotations

#: How many gates the shortlist offers. The owner's number: "my three
#: lowest ones, and then you pick one of those three."
SHORTLIST = 3


def weakest(scored, n: int = SHORTLIST) -> list:
    """The `n` lowest-scoring areas, ties included, weakest first.

    `scored` is an ordered iterable of `(key, label, score)`. Returns the
    same triples, so the caller can colour each name by its own area --
    returning labels alone is what forced the single-colour quest line
    (GATE-02).

    More than `n` come back when the boundary is tied: dropping one of
    two equal gates would mean the board had silently picked between them
    on no evidence.
    """
    rows = []
    for item in scored:
        if isinstance(item, (str, bytes)) or not isinstance(
                item, (tuple, list)) or len(item) < 3:
            continue
        key, label, score = item[0], item[1], item[2]
        try:
            rows.append((key, label, int(score)))
        except (TypeError, ValueError):
            continue
    if not rows or n is None or n <= 0:
        return []
    # Stable: equal scores keep the board's own area order, so the same
    # board always reads the same way round.
    ordered = sorted(rows, key=lambda r: r[2])
    if len(ordered) <= n:
        return ordered
    cutoff = ordered[n - 1][2]
    return [r for r in ordered if r[2] <= cutoff]


def is_level(scored) -> bool:
    """True when every area holds the same score.

    Then there is no weakest gate, and saying "the quest is at all seven"
    is noise dressed as guidance. The caller says something else.
    """
    scores = []
    for item in scored:
        try:
            scores.append(int(item[2]))
        except (TypeError, ValueError, IndexError):
            continue
    return bool(scores) and len(set(scores)) == 1


def quest_prefix(picks, level: bool = False) -> str:
    """The words before the gate names. `picks` is `weakest()`'s result.

    Separate from the names so the caller can colour each name itself --
    the single StringVar is exactly what made the quest line print
    Family, Financial and Career all in cyan, a colour belonging to the
    Mental area, in the one line whose whole job is to say where to go.
    """
    if not picks:
        return "Score the gates above to find your quest."
    if level:
        return "Every gate is level — pick the one you'd dread most:"
    lo = picks[0][2]
    if len(picks) == 1:
        return f"⚔ Your quest is at the lowest gate ({lo}):"
    return f"⚔ Start with the weakest of these ({lo} and up):"
