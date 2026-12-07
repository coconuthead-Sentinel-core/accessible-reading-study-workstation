"""When the After-Action Review may write to the database.

Why this module exists
----------------------
Three defects in the 🪞 Review room shared one cause: the save was
unconditional, and it was called from every navigation path.

``_review_save()`` issued an ``INSERT ... ON CONFLICT DO UPDATE`` with no
emptiness guard, and ``_save(silent=True)`` ran on close, on **every click in
the Past-reviews list**, and on "go to today". So:

1. **The app manufactured the owner's "empty" reviews.** Merely opening the
   room filed a blank reflection for whatever day was on screen. 16 of 23
   rows were blank — an artifact of save-on-navigate, not a record of days he
   skipped. He was about to delete clutter the app was generating faster than
   he could remove it. Row 23 proves it: ``created_at`` is the second he
   opened the window, and he had typed nothing.

2. **Browsing the archive rewrote the archive.** Six rows carry an
   ``updated_at`` from the three minutes he spent clicking through the list.
   A reflection written on 20 July claimed it was last edited in December.
   The docstring promises "past reviews are history"; the code honoured
   "never deleted" and quietly broke "never changed".

3. **A failed read could overwrite a real reflection.** ``_review_load()``
   returned ``("", "", 0)`` on *any* exception. Blank boxes plus an
   unconditional upsert equals silent loss of the owner's own writing, which
   is the only path to that on the whole board.

Three rules, in order of severity
---------------------------------
- A load that failed must **never** be saved back. Blanks that came from an
  exception are not content.
- No content and no existing row means **no row**. Opening a window is not
  authoring a reflection.
- An unchanged day is not written. Reading is not editing, so ``updated_at``
  keeps answering the question it exists to answer.

Pure: no Tk, no database.
"""

from __future__ import annotations

from typing import NamedTuple, Optional

SKIP_LOAD_FAILED = "load_failed"
SKIP_EMPTY_NO_ROW = "empty_no_row"
SKIP_UNCHANGED = "unchanged"
WRITE = "write"


class Snapshot(NamedTuple):
    """What a day looked like when it was loaded."""
    did_right: str = ""
    do_differently: str = ""
    rating: int = 0
    row_exists: bool = False
    load_ok: bool = True

    def matches(self, did_right: str, do_differently: str,
                rating: int) -> bool:
        return ((did_right or "").strip() == (self.did_right or "").strip()
                and (do_differently or "").strip()
                == (self.do_differently or "").strip()
                and int(rating or 0) == int(self.rating or 0))


class Decision(NamedTuple):
    write: bool
    reason: str
    message: Optional[str] = None


def is_blank(did_right: str, do_differently: str, rating: int) -> bool:
    """A reflection with no words is blank even if it carries a star rating:
    a rating alone is what an accidental menu click leaves behind."""
    return not ((did_right or "").strip() or (do_differently or "").strip())


def decide(loaded: Snapshot, did_right: str, do_differently: str,
           rating: int, explicit: bool = False) -> Decision:
    """Should this save go through?

    ``explicit`` marks a save the owner asked for by pressing a button. It
    overrides the unchanged check — pressing Save and being told nothing
    happened is its own defect — but it does **not** override a failed load,
    because no button press authorises overwriting a reflection with blanks
    the app invented.
    """
    if not loaded.load_ok:
        return Decision(
            False, SKIP_LOAD_FAILED,
            "This day could not be read, so it will not be written. "
            "Nothing was changed. Close and reopen the room before typing "
            "here - saving now would put empty boxes over a real entry.")

    blank = is_blank(did_right, do_differently, rating)
    if blank and not loaded.row_exists:
        return Decision(False, SKIP_EMPTY_NO_ROW, None)

    if loaded.matches(did_right, do_differently, rating) and not explicit:
        return Decision(False, SKIP_UNCHANGED, None)

    return Decision(True, WRITE, None)


def saved_message(day: str, is_today: bool) -> str:
    if is_today:
        return "\U0001f4be Saved today's review (%s)." % day
    return "\U0001f4be Saved the review for %s." % day


def nothing_to_save_message(reason: str) -> str:
    if reason == SKIP_EMPTY_NO_ROW:
        return ("Nothing to save yet - both boxes are empty. Type a line and "
                "the Save button will file it.")
    if reason == SKIP_UNCHANGED:
        return "Already saved - nothing has changed since it was loaded."
    return "Not saved."
