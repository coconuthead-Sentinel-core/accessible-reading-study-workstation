"""lyceum/prompt_archive.py — Prompt Library archive rendering (functional core).

Owner QA find (2026-07-20): the Prompt Library's red lamp hard-deleted
entries ("This can't be undone") — a direct violation of the design law
*files archive, never delete*. The repair mirrors the Library's Books
Archive workflow: an archived entry is written out as a plain Markdown
file with YAML front-matter (the same shape saved excerpts use) into a
"Prompt Archive" folder that sits on the OneDrive-synced Desktop, so the
local file IS the cloud backup — same honesty as Bill Sentinel: the app
doesn't run a cloud service, OneDrive's own sync does the carrying.

This module is the pure part: given an entry's fields, produce the
Markdown text and a filesystem-safe filename. No Tkinter, no I/O,
deterministic — the shell decides where the file goes and writes it.
"""

from __future__ import annotations

import re

# Characters Windows forbids in filenames, plus control chars.
_UNSAFE = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
_DASH_RUNS = re.compile(r"-{2,}")


def safe_slug(title: str, max_len: int = 40) -> str:
    """A filesystem-safe slug of an entry title.

    Unsafe characters and whitespace become dashes, runs collapse, and
    the result is trimmed to ``max_len``. An empty or all-unsafe title
    falls back to ``"untitled"`` so the filename never goes blank.
    """
    slug = _UNSAFE.sub("-", (title or "").strip())
    slug = re.sub(r"\s+", "-", slug)
    slug = _DASH_RUNS.sub("-", slug).strip("-")
    slug = slug[:max_len].rstrip("-")
    return slug or "untitled"


def archive_filename(entry_id: int, title: str, archived_at: str) -> str:
    """The archive file's name: id + title slug + timestamp, .md.

    The id keeps names unique even for identical titles; the timestamp
    (colons made safe) records when it left the active list.
    """
    stamp = _UNSAFE.sub("-", (archived_at or "").strip()) or "unknown-time"
    return f"PROMPTLIB-{int(entry_id):04d}_{safe_slug(title)}_{stamp}.md"


def entry_to_markdown(entry: dict) -> str:
    """Render one Prompt Library row as Markdown with YAML front-matter.

    ``entry`` carries id, title, prompt, response, source, created_at,
    archived_at (missing keys degrade to empty strings — an archive
    must never refuse to write because a field is blank).
    """
    get = lambda k: str(entry.get(k) or "").strip()
    title = get("title") or "(untitled)"
    prompt = get("prompt")
    response = get("response")
    word_count = len(prompt.split()) + len(response.split())
    lines = [
        "---",
        f"doc_id:      PROMPTLIB-{int(entry.get('id') or 0):04d}",
        f"title:       {title!r}",
        f"source:      {get('source')!r}",
        f"created_at:  {get('created_at')}",
        f"archived_at: {get('archived_at')}",
        f"word_count:  {word_count}",
        "---",
        "",
        f"# {title}",
        "",
        "## Prompt (the owner's message)",
        "",
        prompt,
        "",
        "## Response (the reply)",
        "",
        response,
        "",
    ]
    return "\n".join(lines)


# ---- Pure Traffic-Light Decision Kernel (Batch 12 · Q52 · Option A) ----

PROMPT_FIELDS: tuple[tuple[str, str], ...] = (
    ("title", "Title"),
    ("prompt", "Prompt  (your message)"),
    ("response", "Response  (the reply)"),
)


def missing_prompt_fields(title: str, prompt: str, response: str) -> list[str]:
    """Return human-readable labels for any blank required Prompt Library box."""
    values = {
        "title": (title or "").strip(),
        "prompt": (prompt or "").strip(),
        "response": (response or "").strip(),
    }
    return [label for key, label in PROMPT_FIELDS if not values[key]]


def classify_prompt_add(
    current_id: int | None,
    title: str,
    prompt: str,
    response: str,
) -> str:
    """Decide what Traffic Light green Add does in Prompt Library (Q52).

    Returns one of:
      - ``"save_and_new"``: viewing an existing entry -> auto-save any edits,
        then open a fresh blank form (matching Study Notes & Journal).
      - ``"record_new"``: on a brand-new unsaved draft with all 3 boxes filled
        -> record safely into the database so typed work is never wiped.
      - ``"keep_editing_draft"``: on a brand-new unsaved draft with partial
        text -> preserve the draft intact and guide the user to finish + Save.
      - ``"ready_blank"``: already on an empty blank form -> focus Title and
        show calm ready guidance.
    """
    if current_id is not None:
        return "save_and_new"
    t = (title or "").strip()
    p = (prompt or "").strip()
    r = (response or "").strip()
    if t and p and r:
        return "record_new"
    if t or p or r:
        return "keep_editing_draft"
    return "ready_blank"


def classify_prompt_save(
    current_id: int | None,
    title: str,
    prompt: str,
    response: str,
) -> str:
    """Decide what Traffic Light yellow Save does in Prompt Library (Q52).

    Returns one of:
      - ``"update_existing"``: existing entry selected -> UPDATE in DB.
      - ``"insert_new"``: brand-new draft with all 3 boxes filled -> INSERT.
      - ``"missing_fields"``: brand-new draft missing >=1 box -> show checklist.
    """
    if current_id is not None:
        return "update_existing"
    if not missing_prompt_fields(title, prompt, response):
        return "insert_new"
    return "missing_fields"
