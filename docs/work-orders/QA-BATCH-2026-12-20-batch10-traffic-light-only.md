# Work Order — Batch 10 (`Q50`): Pure Traffic-Light Book Management (Remove `📂 Open` & `➕ Add files…`)

- **Timestamp:** Sunday, December 20, 2026 · 6:00 AM (America/Chicago)
- **Status:** **IMPLEMENTED & VERIFIED (Batch 10)** — `scripts/ci_test_gate.py` passed (`ran 1424 | failures 0 | errors 0 | skipped 0`) plus live High-DPI `PrintWindow` verification across Study and Library.
- **Co-Created & Signed By:**
  - **Owner / Product Lead:** Falcon One
  - **Lead Coding Assistant:** Antigravity — call sign **Falcon**
  - **Visual Blueprint Diagram:** **Nano Banana** (Google Imaging Assistant)
- **Branch:** `antigravity/qa-batch10-traffic-light-only-2026-12-20`
- **Owner Authorization:** Explicit owner decision (2026-12-20): *"I want only the traffic light and save/delete. I would like to remove Open. And I would like to remove the Add button. That way you can add from the toolbar, you can save from the toolbar, and you can delete from the toolbar — your toolbar is your go-to place."*

---

## Visual Blueprint (Nano Banana Schematic)

![Sentinel Forge — Pure Traffic-Light Study & Library Top Bars (Q50 · Batch 10)](traffic-light-only-bars-2026-12-20.jpg)

---

## Why We Are Making These Changes Together (4-Sentence Rationale)

Having both `📂 Open` on the Study bar and `➕ Add files…` on the Library bar duplicated the floating toolbar's universal green **🟢 Add** lamp (which already invokes `_library_add_files()` when Library is active or docked, alongside drag-and-drop import). Removing `📂 Open` from Study Workspace and removing `➕ Add files…` from Library makes the floating toolbar traffic light (**🟢 Add** · **🟡 Save** · **🔴 Delete**) the single predictable go-to control across every room with zero guesswork and even cleaner, roomier top bars. Focusing Library's search input both when opening and when re-raising an already-open Library window guarantees that clicking **🟢 Add** or **🔴 Delete** on the floating toolbar immediately targets Library on the very first click — even when the toolbar is docked on Study or Main. This work order, pseudocode, and Nano Banana schematic are pushed to GitHub ahead of the code commit so every engineer can trace the exact design contract.

---

## Scope Statement (`scope-first`)

### In Scope (`Q50`)
1. **Pure kernel (`lyceum/session_front.py`):**
   - Update `STUDY_BAR_ORDER` to remove `"📂 Open"` → 7 dark Study tabs (`🤖 AI Chat` .. `🗂 Card Grid`) + 3 colored pop-out tools (`📚 Library`, `🧠 Review`, `🗒 Prompts`).
   - Update `LIBRARY_TOOLS` to remove `("add_files", "➕ Add files…")` → 2 colored Library tools (`🧠 Harvest terms`, `🌧 Ambience`), updating `LIBRARY_BAR_ORDER` automatically to 9 buttons.
2. **UI wiring (`sentinel_personal_development.py`):**
   - In `open_study_workspace()`: remove the `📂 Open` button from `tabbar` (keeping `open_file()` and `ACCENT_FILE` intact for internal/test callers).
   - In `open_library()`:
     - Remove the `➕ Add files…` button from `lib_bar` (keeping `_library_add_files()` wired to the floating toolbar's **🟢 Add** lamp via `_library_add_from_toolbar()` and keeping Explorer drag-and-drop intact).
     - Save `self._library_search_entry = search_entry` and focus it both on initial open AND when lifting an already-open Library window (`self._ftb_last_focus_target = entry; entry.focus_set()`), so **🟢 Add** and **🔴 Delete** on the floating toolbar immediately claim Library even when the toolbar isn't docked to Library.
3. **Tests & Verification:**
   - Update headless contracts in `tests/test_session_front.py`.
   - Update real-Tk bar assertions in `tests/test_qa_batch5_2026_12_19.py` (Study bar: 10 buttons, no `📂 Open`) and `tests/test_qa_batch9_library_bar_2026_12_20.py` (Library bar: 9 buttons, no `➕ Add files…`, PLUS real-Tk proof that opening/raising Library and invoking the floating toolbar's **🟢 Add** calls `_library_add_files()`!).
   - Capture live High-DPI `PrintWindow` screenshots of Study and Library confirming crisp single-row layout.
   - Run full `scripts/ci_test_gate.py` (`0` failures, `0` errors, `0` skips), log in permanent shop records, push to GitHub, and sync OneDrive live install + Desktop checkout.

### Out of Scope
- Deleting `open_file()`, `_ensure_book_in_library()`, `_library_add_files()`, or `ACCENT_FILE` (additive/compatibility law preserves existing internal helpers).
- Bypassing `.git/hooks/pre-push` (pushes go to `antigravity/*` branch with a 1-click GitHub PR URL to integrate into `main`).

---

## Pseudocode (Written Before Code — `classroom-code` & `sentinel-fix-log`)

```text
# 1. Pure Kernel (lyceum/session_front.py)
STUDY_DARK_TABS = (
    ("ai_chat",     "🤖 AI Chat"),
    ("study_notes", "📝 Study Notes"),
    ("journal",     "📅 Journal"),
    ("topics",      "📌 Topics"),
    ("glossary",    "📒 Glossary"),
    ("commentary",  "📑 Commentary"),
    ("grid",        "🗂 Card Grid"),
)

STUDY_BAR_ORDER = tuple(label for _, label in STUDY_DARK_TABS) + (
    "📚 Library",
    "🧠 Review",
    "🗒 Prompts",
)   # 📂 Open removed — floating toolbar 🟢 Add is the single add entry

LIBRARY_TOOLS = (
    ("harvest",  "🧠 Harvest terms"),
    ("ambience", "🌧 Ambience"),
)   # ➕ Add files… removed — floating toolbar 🟢 Add + drag-and-drop add books

LIBRARY_BAR_ORDER = tuple(label for _, label in STUDY_DARK_TABS)
                  + tuple(label for _, label in LIBRARY_TOOLS)

# 2. UI Wiring (sentinel_personal_development.py)
in open_study_workspace():
    omit "📂 Open" button from tabbar
    keep 7 dark Study tabs -> 3 colored tools (📚 Library, 🧠 Review, 🗒 Prompts) -> [⏹ End] [— Minimize]

in open_library():
    if _library_win already exists:
        lift + focus_force + focus _library_search_entry (and set _ftb_last_focus_target)
        return
    omit "➕ Add files…" button from lib_bar
    keep 7 dark Study tabs -> 2 colored tools (🧠 Harvest terms, 🌧 Ambience) -> [— Minimize]
    save self._library_search_entry = search_entry
    on finish: set _ftb_last_focus_target = search_entry and search_entry.focus_set()

# 3. Verification Proof (tests/test_qa_batch9_library_bar_2026_12_20.py + batch5 + session_front)
- Assert "📂 Open" is absent from STUDY_BAR_ORDER and Study Workspace tabbar (10 buttons, 1 row)
- Assert "➕ Add files…" is absent from LIBRARY_BAR_ORDER and Library top bar (9 buttons, 1 row)
- Open Library (toolbar docked on Main/Study), invoke floating toolbar 🟢 Add:
    assert _library_add_files() is triggered cleanly on the very first click
```
