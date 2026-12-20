# Work Order — Batch 12 (`Q52`): Prompt Library Pure Traffic Light (Option A — Zero Bottom Clutter)

- **Timestamp:** Sunday, December 20, 2026 · 10:07 AM (America/Chicago)
- **Status:** **IMPLEMENTED & VERIFIED (Batch 12)** — `scripts/ci_test_gate.py` passed (`ran 1432 | failures 0 | errors 0 | skipped 0`) plus live Windows 175% High-DPI `PrintWindow` verification confirming zero bottom clutter (`LEGACY_BTNS=[]`), roomy 50/50 Prompt (`214 px`) & Response (`204 px`) boxes, and unified Traffic Light actions.
- **Co-Created & Signed By:**
  - **Owner / Product Lead:** Falcon One
  - **Lead Coding Assistant:** Antigravity — call sign **Falcon**
  - **Visual Blueprint Diagram:** **Nano Banana** (Google Imaging Assistant)
- **Branch:** `antigravity/qa-batch12-prompt-library-traffic-light-2026-12-20`
- **Owner Authorization:** Explicit owner selection of **Option A** (2026-12-20): remove all three bottom buttons (`➕ Add`, `+ New`, `📋 Paste → Response`) from Prompt Library and wire the docked Floating Toolbar Traffic Light (`🟢 Add · 🟡 Save · 🔴 Delete`) cleanly to match Study Notes and Journal, keeping right-click Paste and `Ctrl+V` inside the text boxes.

---

## Visual Blueprint (Nano Banana Schematic)

![Sentinel Forge — Prompt Library Pure Traffic Light Option A (Q52 · Batch 12)](prompt-library-traffic-light-2026-12-20.jpg)

---

## Why We Are Making These Changes Together (4-Sentence Rationale)

Prompt Library carried three legacy buttons at the bottom of the right pane (`➕ Add`, `+ New`, and `📋 Paste → Response`) even though the docked Floating Toolbar already sits directly overhead with the universal Traffic Light (`🟢 Add · 🟡 Save · 🔴 Delete`) and every text box already supports right-click Paste and `Ctrl+V`. Worse, the Prompt Library Traffic Light was wired backward compared to Study Notes and Journal: `🟡 Save` refused brand-new entries and told the owner to click `➕ Add`, while starting a fresh entry required the extra bottom `+ New` button. Moving Prompt Library to one pure-kernel decision rule (`classify_prompt_add` and `classify_prompt_save` in `lyceum/prompt_archive.py`) makes `🟢 Add` start a fresh blank prompt (auto-saving edits first, or safely recording a completed new draft without wiping text), makes `🟡 Save` record both brand-new and edited prompts, keeps `🔴 Delete` safely archiving to Markdown + DB, and retires all three bottom buttons so the Prompt and Response editors gain clean breathing room. Writing and pushing this pseudocode and schematic ahead of code ensures every engineering partner can verify the exact contract before implementation begins.

---

## Scope Statement (`scope-first`)

### In Scope (`Q52` — Option A)
1. **Pure kernel (`lyceum/prompt_archive.py`):**
   - Add `PROMPT_FIELDS`, `missing_prompt_fields(title, prompt, response)`, `classify_prompt_add(current_id, title, prompt, response)`, and `classify_prompt_save(current_id, title, prompt, response)`.
   - Zero Tkinter, zero I/O, deterministic decision table covering every form state without ever silently dropping text.
2. **UI wiring (`sentinel_personal_development.py`):**
   - In `open_prompt_library()`:
     - Remove the bottom button bar (`br`) and all three legacy buttons (`➕ Add`, `+ New`, `📋 Paste → Response`), plus remove dead `_prompt_lib_paste_response()`.
     - Keep `Title`, `Prompt`, and `Response` with `_attach_clipboard_menu` (right-click Copy/Cut/Paste/Select All), `Ctrl+V`, and `_set_mic_target` intact, allowing the 50/50 gridded `Prompt` / `Response` editors to expand cleanly to the bottom edge.
     - Focus `_prompt_lib_title_entry` and record `self._ftb_last_focus_target` on both first open and re-lift so Click #1 on the Traffic Light routes to Prompt Library immediately whether docked or undocked.
   - Wire Traffic Light handlers using the pure kernel:
     - `_prompt_lib_add_from_toolbar()` (`🟢 Add`):
       - `"save_and_new"` → auto-save edits to current entry, clear form for a fresh prompt, focus `Title`.
       - `"record_new"` → record completed new draft safely (never wipe typed work!).
       - `"keep_editing_draft"` → preserve partial draft intact and tell the user which boxes still need text before pressing `🟡 Save`.
       - `"ready_blank"` → focus `Title` and show calm ready status.
     - `_prompt_lib_save_from_toolbar()` (`🟡 Save`):
       - `"update_existing"` → update selected entry in DB with visible confirmation.
       - `"insert_new"` → record brand-new entry in DB (duplicate-safe) with visible confirmation.
       - `"missing_fields"` → display clear missing-box checklist pointing to `🟡 Save`.
     - `_prompt_lib_remove_from_toolbar()` (`🔴 Delete`): unchanged — confirms and archives to Markdown (`Prompt Archive`) + sets `archived_at` in DB.
   - Update Toolbar Tour copy for `➕ Add` and `💾 Save` to match the unified Prompt Library Traffic Light contract.
3. **Tests & Visual Proof:**
   - Headless kernel tests in `tests/test_prompt_archive.py` covering every branch of `missing_prompt_fields`, `classify_prompt_add`, and `classify_prompt_save`.
   - Real-Tk Prompt Library tests in `tests/test_qa_batch12_prompt_library_traffic_light_2026_12_20.py` verifying:
     - Zero bottom buttons (`➕ Add`, `+ New`, `📋 Paste → Response` all absent).
     - `🟡 Save` records a brand-new prompt AND saves edits to an existing prompt.
     - `🟢 Add` auto-saves edits & opens a fresh blank form, safely records a completed draft without wiping, and preserves a partial draft with visible guidance.
     - `🔴 Delete` archives safely via existing archive contract.
     - Prompt & Response boxes stay 50/50 visible even under large `A+` font scaling, with right-click Paste menus attached.
     - Click #1 Traffic Light routing works both docked and undocked.
   - Live High-DPI `PrintWindow` verification screenshot of Prompt Library.
   - Full `scripts/ci_test_gate.py` (`0` failures, `0` errors, `0` skips), permanent shop records, GitHub push, and OneDrive + Desktop station sync.

### Explicitly Out of Scope
- No new Prompt Library top navigation bar or `[⏹ End]` / `[— Minimize]` header changes (not requested in Option A).
- No changes to the archive Markdown format or database schema.

---

## Pseudocode (Written Before Code — `classroom-code` & `sentinel-fix-log`)

```text
# 1. Pure Kernel (lyceum/prompt_archive.py)
PROMPT_FIELDS = (
    ("title",    "Title"),
    ("prompt",   "Prompt  (your message)"),
    ("response", "Response  (the reply)"),
)

function missing_prompt_fields(title, prompt, response) -> list[str]:
    return [label for (key, label) in PROMPT_FIELDS if strip(value[key]) == ""]

function classify_prompt_add(current_id, title, prompt, response) -> str:
    if current_id is not None:
        return "save_and_new"          # editing an existing entry -> save edits & start blank
    if all three fields non-empty:
        return "record_new"            # completed unsaved draft -> record safely, never wipe
    if any field non-empty:
        return "keep_editing_draft"    # partial unsaved draft -> keep text, guide user to finish + Save
    return "ready_blank"               # already blank -> focus Title, show ready message

function classify_prompt_save(current_id, title, prompt, response) -> str:
    if current_id is not None:
        return "update_existing"       # existing entry selected -> UPDATE row
    if missing_prompt_fields(title, prompt, response) is empty:
        return "insert_new"            # new complete draft -> INSERT row
    return "missing_fields"            # incomplete draft -> show checklist of blank boxes


# 2. UI Wiring (sentinel_personal_development.py)
in open_prompt_library(select_id):
    on re-lift (window already exists):
        lift(), focus_force(), refresh(select_id)
        focus _prompt_lib_title_entry and set _ftb_last_focus_target = _prompt_lib_title_entry
        return

    build header ("🗒 Prompt Library")
    build left pane (Listbox + scrollbar + right-click New / Archive menu)
    build right pane:
        # REMOVED (Q52 Option A): bottom button row (➕ Add, + New, 📋 Paste → Response)
        pack Title label + Entry (_set_mic_target + _attach_clipboard_menu)
        pack 50/50 uniform-grid boxes frame (Prompt Text + Response Text,
            both with _set_mic_target + _attach_clipboard_menu + Ctrl+V)
    dock floating toolbar to "prompt_library"
    apply study legibility
    focus _prompt_lib_title_entry and set _ftb_last_focus_target = _prompt_lib_title_entry

in _prompt_lib_add_from_toolbar() -> bool:     # 🟢 Add
    if not _prompt_lib_toolbar_should_act():
        return False
    action = classify_prompt_add(current_id, title, prompt, response)
    if action == "save_and_new":
        _prompt_lib_new()                      # auto-saves old edits, clears boxes, focuses Title
    elif action == "record_new":
        _prompt_lib_record_entry()             # records completed draft cleanly (no lost text)
    elif action == "keep_editing_draft":
        missing = missing_prompt_fields(title, prompt, response)
        set_status("Finish " + ", ".join(missing) + " — then press 🟡 Save.")
    else:  # "ready_blank"
        focus _prompt_lib_title_entry
        set_status("🗒 Ready for a new prompt — fill in Title, Prompt, and Response, then press 🟡 Save.")
    return True

in _prompt_lib_save_from_toolbar() -> bool:    # 🟡 Save
    if not _prompt_lib_toolbar_should_act():
        return False
    action = classify_prompt_save(current_id, title, prompt, response)
    if action == "update_existing":
        _prompt_lib_save_current()             # UPDATE existing row + status confirmation
    elif action == "insert_new":
        _prompt_lib_record_entry()             # INSERT new row (deduped) + select + status confirmation
    else:  # "missing_fields"
        _prompt_lib_record_entry()             # displays clear missing-box checklist pointing to 🟡 Save
    return True

in _prompt_lib_remove_from_toolbar() -> bool:  # 🔴 Delete
    unchanged -> confirms & archives to Prompt Archive Markdown + DB archived_at

# 3. Verification Proof (tests/test_qa_batch12_prompt_library_traffic_light_2026_12_20.py)
- Assert zero tk.Button widgets with "➕ Add", "+ New", or "Paste → Response" exist in _prompt_lib_win
- Assert 🟡 Save inserts a brand-new complete prompt AND updates an existing prompt
- Assert 🟢 Add auto-saves edits & opens blank form, safely records a complete draft, and preserves a partial draft
- Assert 🔴 Delete still routes to _prompt_lib_archive_current
- Assert Prompt & Response boxes both have visible height under 28pt A+ scaling
- Assert undocked Click #1 Traffic Light routing works immediately on open and re-lift
```
