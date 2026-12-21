# Work Order — Batch 13 (`Q53`): Friendly Companion Memory Review (Option A — Docked Toolbar, Plain-English Timer Buttons, Safe Retire & Glossary Sync)

- **Timestamp:** Sunday, December 20, 2026 · 10:38 PM (America/Chicago)
- **Status:** **IMPLEMENTED & VERIFIED (Batch 13)** — `scripts/ci_test_gate.py` passed (`ran 1440 | failures 0 | errors 0 | skipped 0`) plus live Windows 175% High-DPI `PrintWindow` verification confirming docked toolbar, scrollable `tk.Text` flashcard, plain-English timed buttons (`1 Still learning (1 min)` · `2 Tough (~6 mins)` · `3 Got it! (~10 mins)` · `4 Know it cold (8 days)`), 1-line helper, and persistent save confirmation banner.
- **Co-Created & Signed By:**
  - **Owner / Product Lead:** Falcon One
  - **Lead Coding Assistant:** Antigravity — call sign **Falcon**
  - **Visual Blueprint Diagram:** **Nano Banana** (Google Imaging Assistant)
- **Branch:** `antigravity/qa-batch13-memory-review-companion-2026-12-20`
- **Owner Authorization:** Explicit owner selection of **Option A** (2026-12-20): dock the Floating Toolbar to `Memory Review` (`▶ Read`, `A−/A+`, `Format`, and `🔴 Delete` to retire unwanted cards), replace confusing Anki jargon (`1 Again / 2 Hard / 3 Good / 4 Easy`) with plain-English companion labels showing real comeback timing plus a 1-line helper explaining it is a memory timer (not a test), fix the vanishing feedback line, and sync Glossary deletions so retired terms never haunt the deck.

---

## Visual Blueprint (Nano Banana Schematic)

![Sentinel Forge — Companion Memory Review Option A (Q53 · Batch 13)](memory-review-companion-2026-12-20.jpg)

---

## Why We Are Making These Changes Together (4-Sentence Rationale)

`Memory Review` previously used unexplained Anki button labels (`1 Again · 2 Hard · 3 Good · 4 Easy`) that read like difficulty choices instead of spaced-repetition memory timers, offered zero way to retire unwanted cards (even after deleting a term from Glossary), lacked Floating Toolbar docking for read-aloud (`▶ Read`) and `A−/A+` legibility, and wiped its own `"comes back in X days"` confirmation banner inside `_next_card()` before the owner could read it. Extracting pure formatting, FSRS interval previewing (`preview_rating_intervals`), and source-retirement (`retire_by_source`, `retire_missing_sources`) helpers into `lyceum/srs.py` turns the four buttons into self-explanatory companion timers (`1 Still learning`, `2 Tough`, `3 Got it!`, `4 Know it cold`) with live comeback timing and keeps Glossary deletions synchronized with the review queue. Switching the card surface to a read-only `tk.Text` widget enrolled in `_apply_study_legibility()`, `_mic_target`, and `_floating_toolbar_dock_to("srs_review")` unlocks all five offline voices, highlight-as-you-listen, live `A−/A+` / `OpenDyslexic` formatting, and one-click `🔴 Delete` card retirement (archiving via `suspend_card`, never destroying history). This pseudocode and Nano Banana schematic are committed and pushed to GitHub before code so every engineering partner shares the exact design contract.

---

## Scope Statement (`scope-first`)

### In Scope (`Q53` — Option A)
1. **Pure kernel (`lyceum/srs.py`):**
   - `REVIEW_RATING_CHOICES`: canonical 4-tuple of `(rating, plain_label, slug)`:
     - `(1, "1  Still learning", "again")`
     - `(2, "2  Tough", "hard")`
     - `(3, "3  Got it!", "good")`
     - `(4, "4  Know it cold", "easy")`
   - `format_interval_short(interval_days: float) -> str`: human-friendly comeback timing (`"a few mins"`, `"~2 hrs"`, `"1 day"`, `"4 days"`, `"~1 month"`, `"~2 months"`).
   - `format_rating_button_text(rating: int, interval_days: float | None = None) -> str`: two-line button label combining the plain label and live FSRS comeback timing (e.g. `"3  Got it!\n(3 days)"`).
   - `format_review_feedback(term: str, interval_days: float) -> str`: warm, concise confirmation banner naming the card and comeback wait.
   - `SRSService.preview_rating_intervals(card_id, *, now=None) -> dict[int, float]`: non-mutating FSRS simulation returning predicted `interval_days` for ratings `1..4`.
   - `SRSService.retire_by_source(source_kind: str, source_ref: str) -> int`: atomically marks matching unsuspended cards `suspended=1`.
   - `SRSService.retire_missing_sources(source_kind: str, active_refs: set[str] | list[str]) -> int`: atomically retires unsuspended cards of `source_kind` whose `source_ref` no longer exists in `active_refs` (preserving manual cards and never hard-deleting).
2. **UI wiring (`sentinel_personal_development.py`):**
   - **Floating Toolbar registration:**
     - Add `"srs_review": getattr(self, "_srs_review_win", None)` in `_floating_toolbar_dock_to()`.
     - Add `"Memory Review": "_srs_review_win"` → `"srs_review"` in `_floating_toolbar_toggle()` (`⇲ Dock ▼` menu).
     - Add `_srs_review_remove_from_toolbar()` in `_ftb_action_remove()` so **`🔴 Delete`** safely retires the current card (confirming first, setting `suspended=1`, updating feedback + badge, advancing to next card, and speaking clearly when already caught up).
     - Update Toolbar Tour copy for `🗑 Delete` to include Memory Review card retirement.
   - **Rebuilt `open_srs_review()` surface:**
     - Dock the Floating Toolbar (`_floating_toolbar_dock_to("srs_review")`) on open and return it cleanly to `"main"` on close if docked here.
     - Replace `front_lbl` / `back_lbl` with one scrollable, read-only `tk.Text` widget (`self._srs_card_text`, `wrap=tk.WORD`, `"term"` bold tag + `"answer"` teal tag + `"reading"` highlight tag) enrolled in `_apply_study_legibility()` (live `A−/A+` + `Format` presets!) and wired to `self._mic_target` / `self._ftb_last_focus_target` (live **`▶ Read`** with all 5 offline voices + highlight!).
     - Keep `btnrow` packed `side=tk.BOTTOM` first so `A+` zoom can never clip buttons.
     - Add a calm 1-line helper above the buttons:
       - Before reveal: `"Try to recall the answer for a second, then press Show answer — or press ▶ Read above to listen."`
       - After reveal: `"How well did you remember this? (Not a test — just tells Sentinel when to bring it back.)"`
     - Populate the 4 rating buttons dynamically via `preview_rating_intervals()` + `format_rating_button_text()` on every card reveal (`1 Still learning`, `2 Tough`, `3 Got it!`, `4 Know it cold` with live comeback timing).
     - Fix vanishing feedback: `_next_card(clear_feedback=True)` preserves the previous card's comeback/retirement confirmation banner when called with `clear_feedback=False` from `_rate()` and `_retire_current()`, clearing only when the user reveals the next card or starts fresh.
     - Call `svc.retire_missing_sources("glossary", active_terms)` right alongside `sync_from_glossary()` on open so terms previously deleted from Glossary are retired cleanly.
     - Keep keyboard shortcuts (`Space` reveals; `1`/`2`/`3`/`4` rate) working smoothly even while `_srs_card_text` holds focus.
   - **Glossary delete synchronization (`_delete_glossary_selected()`):**
     - After `DELETE FROM glossary WHERE id=?`, call `svc.retire_by_source("glossary", term)`, refresh `self._srs_update_review_badge()`, and notify any open Memory Review window to refresh its queue immediately.
3. **Tests & Visual Proof:**
   - Headless kernel tests in `tests/test_srs.py` covering `format_interval_short`, `format_rating_button_text`, `format_review_feedback`, `preview_rating_intervals` (non-mutating!), `retire_by_source`, and `retire_missing_sources`.
   - Real-Tk suite `tests/test_qa_batch13_memory_review_companion_2026_12_20.py` proving:
     - Floating Toolbar docks cleanly to `"srs_review"`, registers `_srs_card_text` for `▶ Read`, scales live under `A+` (`28 pt`) without clipping buttons, and restores dock to `"main"` on close.
     - Plain-English labels + live FSRS comeback timing appear on all 4 buttons alongside the 1-line companion helper.
     - Rating a card keeps the feedback banner visible on the next card (no instant wipe!).
     - Traffic Light `🔴 Delete` retires the current card (`suspended=1`, never hard-deleted), advances to the next card, and updates the badge.
     - Deleting a term in Glossary retires its `memory_cards` row immediately and updates the review badge.
   - Live Windows 175% High-DPI `PrintWindow` verification capture of `Memory Review`.
   - Full `scripts/ci_test_gate.py` (`0` failures, `0` errors, `0` skips), permanent shop records, GitHub push, and OneDrive + Desktop station sync.

### Explicitly Out of Scope
- Companion `"Ask Sentinel to explain this"` AI Chat button (Option B — deferred unless requested later).
- Changes to FSRS core scheduling weights or review log schema.

---

## Pseudocode (Written Before Code — `classroom-code` & `sentinel-fix-log`)

```text
# 1. Pure Kernel (lyceum/srs.py)
REVIEW_RATING_CHOICES = (
    (1, "1  Still learning", "again"),
    (2, "2  Tough",          "hard"),
    (3, "3  Got it!",        "good"),
    (4, "4  Know it cold",   "easy"),
)

function format_interval_short(interval_days: float) -> str:
    total_mins = max(0.0, interval_days) * 1440.0
    if total_mins < 1.5: return "1 min"
    if total_mins < 59.5: return f"~{round(total_mins)} mins"
    if interval_days < 1.0:
        hrs = max(1, round(interval_days * 24))
        return "~1 hr" if hrs == 1 else f"~{hrs} hrs"
    if interval_days < 1.5: return "1 day"
    if interval_days < 30.0: return f"{round(interval_days)} days"
    months = max(1, round(interval_days / 30.0))
    return "~1 month" if months == 1 else f"~{months} months"

function format_rating_button_text(rating: int, interval_days: float | None) -> str:
    label = lookup label in REVIEW_RATING_CHOICES for rating
    if interval_days is None: return label
    return f"{label}\n({format_interval_short(interval_days)})"

function format_review_feedback(term: str, interval_days: float) -> str:
    short = truncate term to 36 chars cleanly
    return f"✅ Saved '{short}' — Sentinel will bring it back in {format_interval_short(interval_days)}."

method SRSService.preview_rating_intervals(card_id, now=None) -> dict[int, float]:
    load fsrs_card_json for card_id (read-only query; ZERO DB writes)
    out = {}
    for rating in (1, 2, 3, 4):
        copy_card = fsrs.Card.from_dict(json.loads(payload))
        next_card, _ = scheduler.review_card(copy_card, Rating(rating), now_dt)
        out[rating] = max(0.0, (next_card.due - now_dt).total_seconds() / 86400.0)
    return out

method SRSService.retire_by_source(source_kind, source_ref) -> int:
    in one transaction:
        UPDATE memory_cards SET suspended=1
         WHERE source_kind=? AND source_ref=? AND suspended=0
        return rowcount

method SRSService.retire_missing_sources(source_kind, active_refs) -> int:
    normalize active_set = {strip(r) for r in active_refs if strip(r)}
    in one transaction:
        select card_id, source_ref from memory_cards where source_kind=? and suspended=0
        suspend every card_id whose strip(source_ref) not in active_set
        return count retired


# 2. UI Wiring (sentinel_personal_development.py)
in _floating_toolbar_dock_to():
    add "srs_review": getattr(self, "_srs_review_win", None) to window_map

in _floating_toolbar_toggle():
    add "Memory Review": "_srs_review_win" -> target_key="srs_review"

in _apply_study_legibility():
    include "_srs_card_text" in reading surfaces (update font, spacing1, spacing3, wrap=WORD)
    keep _srs_card_text's "term" tag synced to (spec["family"], spec["size"] + 2, "bold")

in _ftb_action_remove():
    if self._srs_review_remove_from_toolbar(): return

in _srs_review_remove_from_toolbar() -> bool:
    if not _ftb_should_act_on(_srs_review_win, "srs_review"): return False
    invoke _srs_review_hooks["retire"]()
    return True

in open_srs_review():
    sync active glossary terms AND call svc.retire_missing_sources("glossary", active_terms)
    build window with header ("🧠 Memory Review" + live stats)
    pack bottom area FIRST (side=BOTTOM):
        helper_lbl (1-line calm guidance above buttons)
        btnrow (Show answer button OR 4 plain-English companion rating buttons)
        feedback_lbl (persistent confirmation banner — never wiped immediately!)
    pack scrollable read-only tk.Text card surface (self._srs_card_text):
        tags: "term" (bold white), "answer" (teal), "reading" (active highlight color)
        bind Space -> _show_answer + "break"; bind 1..4 -> _rate(r) + "break"
    dock Floating Toolbar to "srs_review"
    apply _apply_study_legibility()
    on _next_card(clear_feedback=True):
        if clear_feedback: feedback_var.set("")
        load card -> render front in _srs_card_text -> pin INSERT="1.0"
        set _mic_target = _srs_card_text and _ftb_last_focus_target = _srs_card_text
        update helper to pre-reveal prompt
    on _show_answer():
        append back text to _srs_card_text (keep INSERT="1.0" so ▶ Read reads full card)
        previews = svc.preview_rating_intervals(card.card_id)
        update all 4 buttons with format_rating_button_text(r, previews.get(r))
        update helper to: "How well did you remember this? (Not a test — just tells Sentinel when to bring it back.)"
        clear old feedback so attention focuses cleanly on current answer
    on _rate(rating):
        out = svc.review_card(card.card_id, rating)
        feedback_var.set(format_review_feedback(card.front, out.interval_days))
        mark scoreboard, refresh stats + review badge
        _next_card(clear_feedback=False)      # KEEP feedback visible!
    on _retire_current():
        if current card is None: speak honestly ("No active card to retire — you're all caught up.")
        confirm archive/retire with messagebox.askyesno
        svc.suspend_card(card.card_id, True)
        feedback_var.set(f"🗃 Retired '{short}' from Memory Review.")
        refresh stats + review badge
        _next_card(clear_feedback=False)      # KEEP confirmation visible!
    on _close():
        clear _srs_review_win, _srs_card_text, _srs_review_hooks
        if _ftb_dock_target == "srs_review": _floating_toolbar_dock_to("main")

in _delete_glossary_selected():
    delete row from glossary table
    svc = self._srs_service()
    if svc is not None: svc.retire_by_source("glossary", term)
    self._srs_update_review_badge()
    if open Memory Review has refresh hook: refresh its queue
```
