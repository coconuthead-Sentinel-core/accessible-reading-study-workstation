"""Pure logic for the Not-To-Do site block (GATE-26 N1/N2/N3/N7).

No Tkinter, no filesystem, no subprocess: every function here takes text and
returns text or a decision, so the whole thing is unit-testable without
touching the real Windows hosts file.

Why this module exists
----------------------
The app writes a delimited section into the Windows hosts file to redirect
distracting domains to 127.0.0.1. The panel promises, in print:

    "Closing this app lifts any block."

That promise was kept in exactly ONE place -- a clean-shutdown handler. It did
not run on a crash, a Task Manager kill, a forced close at a Windows update
reboot, or a power cut. Nothing at startup reconciled the file. So a hard stop
during a block left every listed domain redirected system-wide, for every
browser and every user account, permanently -- recoverable only by hand-editing
a protected system file with administrator rights. The owner would have had no
reason to connect "the internet is broken" to an app he closed days earlier.

Two design decisions follow from that, and both are deliberate:

1. **The expiry lives in the hosts file itself**, as a comment inside the
   marked section. The block is then self-describing: whatever killed the app,
   the next start can read the file and know what it is looking at. A
   timestamp kept in the database would be a second source of truth that can
   disagree with the first, and the disagreement would be invisible.

2. **An indefinite block ("Until I stop") is CLEARED at startup, never
   re-armed.** It has no end time, so re-arming it could leave the machine
   blocked forever after a crash -- exactly the defect being fixed. The
   printed promise is the specification: closing the app lifts the block.
   Anything unparseable, missing or expired is also cleared. Every uncertain
   case resolves toward "unblock the user's machine".
"""
from __future__ import annotations

from datetime import datetime, timedelta

MARK_START = "# >>> Sentinel Forge focus block >>>"
MARK_END = "# <<< Sentinel Forge focus block <<<"
_UNTIL_PREFIX = "# until "
_INDEFINITE = "never"

#: GATE-26 N2/N3 -- ONE ordered source of truth for the durations.
#: The menu labels and the minute values used to be two hard-coded lists that
#: had to agree: a label added to the OptionMenu but missed in the lookup dict
#: fell through ``.get(..., 60)``, so picking "15 min" silently produced a
#: 60-minute block while the confirmation dialog cheerfully said "15 min".
#: Building the menu from this mapping makes that class of bug unrepresentable.
#: 15 and 25 are present because the owner's working rhythm is the 15-minute
#: cycle and the app's own Time Check defaults to it -- the blocker could not
#: be set to match the cadence the rest of the app teaches.
DURATIONS = (
    ("15 min", 15),
    ("25 min", 25),
    ("30 min", 30),
    ("60 min", 60),
    ("90 min", 90),
    ("Until I stop", 0),
)

DURATION_LABELS = tuple(label for label, _m in DURATIONS)
_DURATION_MINUTES = dict(DURATIONS)


def duration_minutes(label):
    """Minutes for a menu label. Raises on an unknown label -- never guesses.

    A silent default is what made N3 invisible; an unknown label is a
    programming error and must fail loudly rather than quietly become 60.
    """
    try:
        return _DURATION_MINUTES[label]
    except KeyError:
        raise ValueError("unknown block duration: %r" % (label,)) from None


def strip_block(text):
    """Return ``text`` with any Sentinel Forge section removed, rest untouched."""
    if MARK_START in text and MARK_END in text:
        pre = text.split(MARK_START)[0]
        post = text.split(MARK_END, 1)[1]
        return pre.rstrip("\n") + "\n" + post.lstrip("\n")
    return text


def compose(base, domains, until=None):
    """Append a delimited block redirecting each domain to localhost.

    ``until`` is a ``datetime`` for a timed block, or ``None`` for an
    indefinite one. It is written as a comment line so the file explains
    itself to whatever starts next.
    """
    body = [MARK_START,
            _UNTIL_PREFIX + (until.isoformat(timespec="seconds")
                             if until else _INDEFINITE)]
    for d in domains:
        body.append("127.0.0.1 %s" % (d,))
        body.append("127.0.0.1 www.%s" % (d,))
    body.append(MARK_END)
    return base.rstrip("\n") + "\n\n" + "\n".join(body) + "\n"


def read_until(text):
    """What the hosts file says about an existing block.

    Returns ``None`` when no block is present, the string ``"indefinite"``
    when one is present with no end time (including a block written by a
    version before this column existed, or one whose stamp will not parse),
    or a ``datetime``.
    """
    if MARK_START not in text or MARK_END not in text:
        return None
    section = text.split(MARK_START, 1)[1].split(MARK_END, 1)[0]
    for line in section.splitlines():
        line = line.strip()
        if not line.startswith(_UNTIL_PREFIX):
            continue
        stamp = line[len(_UNTIL_PREFIX):].strip()
        if stamp == _INDEFINITE:
            return "indefinite"
        try:
            return datetime.fromisoformat(stamp)
        except ValueError:
            return "indefinite"      # unreadable -> treat as having no end
    return "indefinite"              # block with no stamp at all


def startup_action(text, now=None):
    """Decide what a starting app must do about the hosts file.

    Returns ``("none", 0)`` when there is nothing to do, ``("clear", 0)`` when
    the block must be removed, or ``("rearm", seconds)`` when a timed block is
    still legitimately running and should be re-armed for ``seconds`` more.

    Every uncertain case clears. A block is a side effect on the user's whole
    operating system; leaving one standing because the app was unsure is not a
    defensible default.
    """
    now = now or datetime.now()
    until = read_until(text)
    if until is None:
        return ("none", 0)
    if until == "indefinite":
        return ("clear", 0)
    remaining = (until - now).total_seconds()
    if remaining <= 0:
        return ("clear", 0)
    return ("rearm", int(remaining))


def remaining_label(until, now=None):
    """Human end time for the status strip, e.g. '22:30'. Empty if indefinite."""
    if not isinstance(until, datetime):
        return ""
    return until.strftime("%H:%M")


def end_time(minutes, now=None):
    """The datetime a block of ``minutes`` ends, or None when indefinite."""
    now = now or datetime.now()
    return (now + timedelta(minutes=minutes)) if minutes else None
