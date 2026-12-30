"""Pure functional core for Journal & Study Notes draft-until-Save contract.

Zero Tkinter, zero SQLite, zero I/O — 100% headless unit-testable.
Enforces the owner's explicit 2026-12-29 rule for BOTH Journal and Study Notes:
  - Green Add opens a fresh blank draft without writing to SQLite.
  - Typing stays an unsaved draft (no silent background autosave).
  - Yellow Save inserts a brand-new row (supporting multiple entries per day!)
    or updates an open saved row, and visibly refuses blank/stamp-only drafts.
  - Bumping Green Add while holding unsaved typed text protects the draft with
    a visible status warning instead of silently wiping or silently inserting.

Pseudocode
    function is_study_note_blank(title, body, auto_stamp=""):
        if body.strip() != "": return False
        cleaned_title = clean_title(title)
        cleaned_stamp = clean_title(auto_stamp)
        if cleaned_title == "": return True
        if cleaned_stamp != "" and cleaned_title == cleaned_stamp: return True
        return False

    function plan_add_action(current_id, is_dirty, is_blank):
        if is_dirty and not is_blank: return "warn_unsaved"
        return "open_blank_draft"

    function plan_save_action(current_id, is_blank):
        if current_id is None and is_blank: return "refuse_empty"
        if current_id is None: return "insert"
        return "update"
"""
from __future__ import annotations

from lyceum import labels as _labels


def is_journal_blank(body: str | None) -> bool:
    """True when a journal editor holds no meaningful text."""
    return not (body or "").strip()


def is_study_note_blank(
    title: str | None,
    body: str | None,
    auto_stamp: str | None = "",
) -> bool:
    """True when a study note has no body and no user-typed title beyond its stamp."""
    if (body or "").strip():
        return False
    cleaned_title = _labels.clean_title(title or "")
    if not cleaned_title:
        return True
    cleaned_stamp = _labels.clean_title(auto_stamp or "")
    if cleaned_stamp and cleaned_title == cleaned_stamp:
        return True
    return False


def plan_add_action(
    current_id: int | None,
    is_dirty: bool,
    is_blank: bool,
) -> str:
    """Decide what Green Add should do without silent saves or silent wipes.

    Returns:
      - ``"warn_unsaved"`` when the user has typed unsaved edits that have not
        yet been committed via Yellow Save.
      - ``"open_blank_draft"`` otherwise (fresh blank draft, zero SQLite write).
    """
    if is_dirty and not is_blank:
        return "warn_unsaved"
    return "open_blank_draft"


def plan_save_action(
    current_id: int | None,
    is_blank: bool,
) -> str:
    """Decide what Yellow Save should do for a Journal or Study Note draft.

    Returns:
      - ``"refuse_empty"`` when saving an unsaved blank/stamp-only draft.
      - ``"insert"`` when saving a brand-new draft (supports multiple per day).
      - ``"update"`` when saving an already-stored entry.
    """
    if current_id is None and is_blank:
        return "refuse_empty"
    if current_id is None:
        return "insert"
    return "update"
