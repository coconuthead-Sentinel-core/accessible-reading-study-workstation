"""Human date entry — GATE-08, GATE-09, GATE-10. Pure kernel, no Tk.

**The defect this file exists to prevent.** On 2026-12-04 the owner typed
`12/10/2026` into the Goals form's *Target date*. It was accepted without
complaint and stored verbatim. Every accountability feature parses ISO,
so his goal read:

    accountability(created, '12/10/2026', 35, 'active')
        -> ('• SET A DATE', 'no_date')

**He set a date and the application believed he had not.** The goal could
not go overdue, could not fall behind, could not be on track. It was
outside the system the Gates room exists to run — and nothing said so.

Two rows above it sat a *second* date field which rejected anything but
`%Y-%m-%d` with a modal error. One field took any text in silence; the
other refused everything but ISO. They are inches apart and both are
called a date (GATE-09).

**The defect is not the format. It is the silence.** A field that accepts
what it cannot use is worse than one that refuses it, because the user
leaves believing the work is done. So:

    A date the user types is read generously, normalised to one stored
    form, and ECHOED BACK in words. What cannot be read is refused out
    loud, naming what was expected. Nothing is accepted and ignored.

The echo is what makes generosity safe. `12/10/2026` is December 10th in
the United States and October 12th in most of Europe; this kernel picks
one and then *says which it picked*, so a wrong guess is visible at the
moment it is made rather than discovered weeks later.
"""
from __future__ import annotations

import datetime
import re

#: The stored form. Everything the application computes with -- overdue,
#: on-track, days remaining, calendar placement -- parses this and only
#: this.
ISO = "%Y-%m-%d"

#: Ambiguous numeric dates (both parts 1-12) are read month-first. The
#: owner is in the United States and wrote 12/10/2026 meaning December
#: 10th, confirmed against the Thursday he named. This constant exists
#: so the assumption is one named place rather than scattered logic.
MONTH_FIRST = True

_MONTHS = {m.lower(): i for i, m in enumerate(
    ("January", "February", "March", "April", "May", "June", "July",
     "August", "September", "October", "November", "December"), 1)}
for _full, _n in list(_MONTHS.items()):
    _MONTHS[_full[:3]] = _n

_NUMERIC = re.compile(r"^(\d{1,4})[/\-.](\d{1,2})[/\-.](\d{1,4})$")
_WORDY = re.compile(r"^(\d{1,2})?\s*([A-Za-z]{3,9})\.?,?\s*(\d{1,2})?,?"
                    r"\s*(\d{4})$")


def _valid(y: int, m: int, d: int):
    try:
        return datetime.date(y, m, d)
    except ValueError:
        return None


def parse(text):
    """A `datetime.date`, or None if the text cannot be read as one.

    Generous about what it accepts and exact about what it returns.
    Recognises `2026-12-10`, `12/10/2026`, `12-10-2026`, `10.12.2026`,
    `Dec 10 2026`, `10 December 2026` and `December 10, 2026`.
    """
    if text is None:
        return None
    s = str(text).strip()
    if not s:
        return None

    m = _NUMERIC.match(s)
    if m:
        a, b, c = (int(g) for g in m.groups())
        if len(m.group(1)) == 4:               # 2026-12-10, unambiguous
            return _valid(a, b, c)
        if c < 100:                            # two-digit year
            c += 2000
        if a > 12:                             # 25/12/2026 -- day first
            return _valid(c, b, a)
        if b > 12:                             # 12/25/2026 -- month first
            return _valid(c, a, b)
        # Genuinely ambiguous. Pick, and let the caller echo the choice.
        return _valid(c, a, b) if MONTH_FIRST else _valid(c, b, a)

    w = _WORDY.match(s)
    if w:
        d1, name, d2, year = w.groups()
        month = _MONTHS.get(name.lower()[:3] if len(name) > 3
                            else name.lower())
        if month is None:
            return None
        day = d1 or d2
        if day is None:
            return None
        return _valid(int(year), month, int(day))
    return None


def normalise(text) -> str:
    """The stored form, or `""` when the text cannot be read.

    An empty string is the app's existing "no date", so a field left
    blank and a field full of nonsense are NOT the same thing to the
    caller -- use `parse` to tell them apart before calling this.
    """
    got = parse(text)
    return got.strftime(ISO) if got else ""


def describe(text) -> str:
    """The date written out in words, for echoing back to the user.

    This is the half of the fix that makes a generous parser safe. The
    owner typed 12/10/2026; being shown *"Thursday, 10 December 2026"*
    confirms the reading at the moment he makes it.
    """
    got = parse(text)
    if not got:
        return ""
    return f"{got.strftime('%A')}, {got.day} {got.strftime('%B %Y')}"


def is_ambiguous(text) -> bool:
    """True when the text could be read two ways and a side was chosen.

    Only these need the echo emphasised; `2026-12-10` and `Dec 10 2026`
    mean one thing in any country.
    """
    if text is None:
        return False
    m = _NUMERIC.match(str(text).strip())
    if not m:
        return False
    a, b = int(m.group(1)), int(m.group(2))
    if len(m.group(1)) == 4:
        return False
    return a <= 12 and b <= 12 and a != b


def explain(text) -> str:
    """What to tell the user about what they typed. `""` means silence
    is correct -- the field is empty and empty is allowed.

    Never returns a bare failure. A refusal names what was expected,
    because "Bad date" tells the user they are wrong without telling
    them how to be right.
    """
    if text is None or not str(text).strip():
        return ""
    got = parse(text)
    if not got:
        return ("Not a date I can read — try 2026-12-10, 12/10/2026 "
                "or Dec 10 2026.")
    if is_ambiguous(text):
        return f"Reading that as {describe(text)} — change it if not."
    return describe(text)
